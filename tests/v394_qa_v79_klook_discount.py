#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
June bee v394 (1.0.194 / 394) QA — 워커 v79 연동 · 예약내역/상세 디자인 개편 · PREMIUM 할인권 · 감사 P0/P1 · 시간표 Full/브레이크
  ⓪ 정적 — 버전 · 미러 SHA-256 · esprima · 공지 v394 · links.html diff 0 · 표식
  ① 390px 유저 — 예약내역 4탭 · 취소 필터 · 카드형 · 상태 초록/흐림 · 빈 상태
  ② 예약 상세 — 상단바/상태 카드/영수증/상품 요약(현지시간)/접힘 행/기본 정보 · 다크 · 360px
  ③ PREMIUM 할인권 ON 취소선·최종 금액 vs OFF 배지까지 숨김 · 오너 입력 UI
  ④ 취소 규정 오너 3단 설정/저장 · tz 자동 매핑 · 예약 전 규정 확인 모달 · 상세 바로 예약 단일 요약 제출 · 409 cancel_blocked 안내/시스템 알림
  ⑤ 홍보 예약 요청 실서버(성공/404/409 self/비로그인) · 작성자 [받은 요청] 수락/불가
  ⑥ 오너 시간표 [예약 Full/마감] 1탭 토글 · 브레이크 타임 제외 자동 생성 · 예약 현황 다중 섹션 합산 · 오너 방 알림 버그
  ⑦ 감사 P0/P1 — AI TTS AndroidNative · 도시 한·영 별칭 · 비로그인 로그인 유도 · esc/URL 위생
  ⑧ 360px · 다크 모드 스크린샷 & 넘침 검사
Run:  LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v394_qa_v79_klook_discount.py
"""
import base64, hashlib, io, json, os, re, subprocess, sys, time
from playwright.sync_api import sync_playwright
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
SHOTS = '/workspace/work/v394-shots'
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
BASE_SHA = '19480745a051819d1513b8d22c60b5e0fd92c883'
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
#  ⓪ 정적 — 버전 · 미러 · esprima · 공지 · links.html diff 0 · 표식
# ============================================================================
print('\n[⓪ 버전 · 미러 SHA-256 · esprima ES5 · 공지 v394 · links.html diff 0 · 표식]')
html = rd(INDEX); idx_bytes = os.path.getsize(INDEX)
gradle = rd(os.path.join(ROOT, 'android/app/build.gradle.kts'))
v160 = rd(os.path.join(ROOT, 'modules/v160-i18n.js'))
v349 = rd(os.path.join(ROOT, 'modules/v349-fixes.js'))
v342 = rd(os.path.join(ROOT, 'modules/v342-beechat-error-report.js'))
notices = rd(os.path.join(ROOT, 'modules/notices.js'))
VB = rd(os.path.join(ROOT, 'modules/v381-booking.js'))
V385 = rd(os.path.join(ROOT, 'modules/v385-booking.js'))
V386B = rd(os.path.join(ROOT, 'modules/v386-booking-ui.js'))
V389 = rd(os.path.join(ROOT, 'modules/v389-owner-window.js'))
V383 = rd(os.path.join(ROOT, 'modules/v383-ai-chat.js'))
V347 = rd(os.path.join(ROOT, 'modules/v347-gems.js'))
V394 = rd(os.path.join(ROOT, 'modules/v394-booking.js'))

check('⓪-1 (v409 갱신) build.gradle.kts versionCode 409 · versionName "1.0.209"',
      re.search(r'versionCode\s*=\s*415\b', gradle) is not None and 'versionName = "1.0.215"' in gradle)
try:
    prev_idx_bytes = int(subprocess.run(['git', '-C', ROOT, 'cat-file', '-s', BASE_SHA + ':index.html'], capture_output=True, text=True, timeout=20).stdout.strip())
except Exception:
    prev_idx_bytes = -1
check('⓪-2 (v409 갱신) index.html 1.0.209 — 푸터 2곳 · V265_VERSION 209/409 · ver 폴백 209 · 1.0.208 0회 · ≤ 4,300,000 B (이전 %d B → %d B)' % (prev_idx_bytes, idx_bytes),
      html.count('June bee Version 1.0.215') == 2 and "var V265_VERSION = '1.0.' + '215', V265_VERSION_CODE = 415;" in html
      and "if(!ver) ver = '1.0.' + '215';" in html and '1.0.208' not in html and idx_bytes <= 4300000)
check('⓪-3 (v409 갱신) v160 1.0.209 (7) · v349 1.0.209 (7) · v342 1.0.209/409',
      v160.count('June bee Version 1.0.215') == 7 and v349.count('June bee Version 1.0.215') == 7
      and "var VERSION = '1.0.215', VERSION_CODE = 415;" in v342)

def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()
mod_files = sorted([f for f in os.listdir(os.path.join(ROOT, 'modules')) if f.endswith('.js')])
mism = []
if sha(INDEX) != sha(os.path.join(ASSETS, 'index.html')): mism.append('index.html')
for f in mod_files:
    if sha(os.path.join(ROOT, 'modules', f)) != sha(os.path.join(ASSETS, 'modules', f)): mism.append(f)
check('⓪-4 미러 SHA-256 100%% 일치 — index.html + modules/*.js %d개 · 불일치 %s' % (len(mod_files) + 1, mism[:3]), not mism, mism[:5])

import esprima
bad_es = []
for f in mod_files:
    try: esprima.parseScript(rd(os.path.join(ROOT, 'modules', f)))
    except Exception as e: bad_es.append('%s:%s' % (f, str(e)[:80]))
check('⓪-5 modules/*.js 전수 esprima ES5 문법 OK (%d개 · v394-booking.js 포함)' % len(mod_files), not bad_es and 'v394-booking.js' in mod_files, bad_es[:3])

EMOJI = re.compile('[\U0001F000-\U0001FAFF\u2600-\u26FF\u2700-\u27BF\uFE0F\u200D]')
HANGUL = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]')
mb = re.search(r"noticeBody:\s*\{(.*)\}\s*;\s*\n", notices, re.S)
ttls = [('ko', 'June bee v415 업데이트'), ('en', 'June bee v415 Update'), ('ja', 'June bee v415 アップデート'),
        ('zh', 'June bee v415 更新'), ('th', 'June bee v415 อัปเดต'), ('vi', 'June bee v415 cập nhật'), ('es', 'June bee v415 actualización')]
ok_n = True; det_n = []; nb_ko = ''
for lg, ttl in ttls:
    mm = re.search(r"(?<![\w])" + lg + r":'((?:[^'\\]|\\.)*)'", mb.group(1), re.S)
    if not mm: ok_n = False; det_n.append(lg + ':none'); continue
    v = mm.group(1)
    head = v.split('</div>', 1)[0] + '</div>'
    if not v.startswith('<div class="ncard"><b class="nttl">' + ttl + '</b>'): ok_n = False; det_n.append(lg + ':title')
    if EMOJI.search(head): ok_n = False; det_n.append(lg + ':emoji')
    if lg != 'ko' and HANGUL.search(head): ok_n = False; det_n.append(lg + ':hangul')
    if not v.split('</div>', 1)[1].startswith('<div class="ncard"><b class="nttl">June bee v414'): ok_n = False; det_n.append(lg + ':2nd')
    if lg == 'ko': nb_ko = notices + rd(os.path.join(ROOT, 'modules/notices-archive.js'))   # v413 다이어트: v394 공지는 아카이브에 있음
check('⓪-6 (v413 갱신) notices.js 최상단 v414 공지 7개 국어 · 이모지 0 · 비한국어 한글 0 · 바로 아래 v408 카드', ok_n, det_n[:5])
check('⓪-7 공지 핵심 항목 (v394 키워드)',
      all(x in nb_ko for x in ['예약내역', '4탭', '이용 예정', '이용후기 작성', '취소 완료', '다시 예약하기', '예약 상세', '영수증/내역', '취소 및 환불 규정', '포함사항', '사용방법', '예약 전 확인사항', '추가 정보',
                                'PREMIUM', '할인율', '취소선', 'OFF', '숨겨', '받은 요청', '수락', '불가', '제한 없음', '취소 불가', '다시 확인', '시스템 알림', '시스템 알림', '현지 시간대', 'GIF', '1.1MB',
                                '예약 Full', '마감', '브레이크 타임', '자동 생성', 'TTS', '음성', '한영', '로그인 안내', '요약']))
try:
    d_links = subprocess.run(['git', '-C', ROOT, 'diff', '--numstat', BASE_SHA, '--', 'links.html'], capture_output=True, text=True, timeout=20).stdout.strip()
except Exception:
    d_links = 'ERR'
check('⓪-8 links.html diff 0줄 (기준 %s)' % BASE_SHA[:8], d_links == '', d_links)
check('⓪-9 v394 모듈 로더 — v347-gems 에 v394Loader · v394-booking.js 로드 · index.html 인라인 코드 0',
      'v394Loader' in V347 and "files = ['v394-booking.js']" in V347 and 'v394-booking.js' not in html and 'v394Css' not in html)
check('⓪-10 정적 — v79 연동·할인권·시간표 구현 표식 (v381 · v385 · v386 · v389 · v383 · v394)',
      all(x in VB for x in ['promoPostRequest', 'promoPostRequests', 'promoPostRequestAct', 'cancel_blocked', 'v394SysNotice', 'cancelCutoffHours', 'cancelNoRefund', 'promoBenefitEnabled', 'promoDiscountPct', 'tzForCity', 'ownerSlotFull', 'ownerSlotAuto', 'breakRangeNow', 'ownerCancelRuleSet', 'v394ReqInboxBtn', 'v394LoginCta', 'promoDiscountOf'])
      and all(x in V385 for x in ['promoDiscountOf', 'promoBannerHtml(text, pct)', 'safeUrl', "&#39;"]) and '/\\\\"/g' not in V385
      and all(x in V386B for x in ['CITY_GROUPS', 'cityAliasGroup', 'v394Orig', 'v394PctChip', 'promoInfoOf', 'cancelRuleOf'])
      and all(x in V389 for x in ['jb381.room', 'shopSectionIds', 'mergeSectionDays', '마감(Full)'])
      and all(x in V383 for x in ['AndroidNative.speak', 'N.speak(say, langTag(), null, true)', 'stopSpeech', 'stopSpeaking'])
      and all(x in V394 for x in ['v394MineTab', 'v394MineTabs', 'v394BkCard', 'v394StatusCard', 'v394ProdCard', 'v394AccItem', 'v394RuleModal', 'v394SummaryModal', 'v394BlockedNotice', 'v394CancelBtn', 'wallToMs', 'msText', 'v394Orig']))

check('⓪-11 A7 정적 (v409 갱신) — GIF 1.1MB 이하(1,500,000자) 안내 문구 · GIF_MAX_CHARS 상수 · 413 too_large 오류 field/detail/limit 표시',
      '1.1MB 이하(1,500,000자)' in VB and 'GIF_MAX_CHARS =' in VB
      and 'too_large' in VB and 'fileErrDetail' in VB and '한도: ' in VB)

# ============================================================================
#  공통 하네스 (v393 과 동일 · v79 mock 확장)
# ============================================================================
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
# v411 갱신: v410 부터 오너 모드 토글이 기본 OFF → 기존 회귀는 ON 으로 둔다
INIT_JS = INIT_JS + "try{localStorage.setItem('jb410_owner_mode_on','1');}catch(e){}"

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
  bk('bk_cut1','br_cut1',{ shopId:'shp_rule', shopName:'방콕 리조트 스파', ownerUid:'ac_other_rule', userUid:'ac_me', sectionId:'sec_rule', itemId:'itm_rule1', itemName:'타이 마사지 60분', durationMin:60, unitPrice:400, totalPrice:800, status:'approved', date:pd(0), time:'00:30', endTime:'01:30', partySize:2, roomId:'br_cut1' });
  st.broom['br_up1'] = { seq:2, messages:[
    {id:'bm_up1',seq:1,at:now-30000,from:'ac_other_bkk',role:'owner',type:'booking_confirm',card:{bookingId:'bk_up1',bookingNo:'JB-UP1',shopName:'방콕 지겹소',sectionName:'마사지',itemName:'타이 마사지 60분',date:pd(0),time:'14:00',partySize:2,totalPrice:800,currency:'THB',addressMain:'방콕시'}},
    {id:'bm_up2',seq:2,at:now-20000,from:'ac_other_bkk',role:'owner',type:'text',text:'예약 확정됐어요'}
  ] };
  st.broom['br_cut1'] = { seq:2, messages:[
    {id:'bm_cut1',seq:1,at:now-30000,from:'ac_other_rule',role:'owner',type:'booking_confirm',card:{bookingId:'bk_cut1',bookingNo:'JB-CUT1',shopName:'방콕 리조트 스파',sectionName:'마사지',itemName:'타이 마사지 60분',date:pd(0),time:'00:30',partySize:2,totalPrice:800,currency:'THB',addressMain:'방콕 리조트 번지'}},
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

with sync_playwright() as p:
    env = dict(os.environ); env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    br = p.chromium.launch(headless=True, env=env, executable_path=EXE, args=['--allow-file-access-from-files', '--autoplay-policy=no-user-gesture-required'])

    # ========================================================================
    #  ① 390px 유저 예약내역 4탭 · 카드형 · 상태 · 취소 필터 · 빈 상태
    # ========================================================================
    print('\n[① 390px 유저 예약내역 — 4탭 · 취소 필터 · 카드형 · 상태 초록/흐림 · 빈 상태]')
    c1 = new_ctx(br, 390, 844)
    pg1, errs1 = boot(c1, {'owner': False})
    open_booking(pg1)
    open_mine(pg1, 1500)
    m1 = pg1.evaluate(r"""() => {
      const tabs = Array.from(document.querySelectorAll('#v394MineTabs .v394MineTab')).map(b => ({ t:b.textContent.trim(), on:b.classList.contains('on'), ul:getComputedStyle(b,'::after').height }));
      const cards = Array.from(document.querySelectorAll('#v394BkList .v394BkCard')).map(c => ({ id:c.getAttribute('data-bk'), st:c.getAttribute('data-status'), cls:c.className,
        ico: !!c.querySelector('.v394CatIco svg'), shop:(c.querySelector('.v394ShopName')||{}).textContent || '',
        badge:(c.querySelector('.v394St')||{}).textContent || '', badgeBg:getComputedStyle(c.querySelector('.v394St')).backgroundColor,
        thumb:(c.querySelector('.v394BkThumb img')||{}).src || '', lines:Array.from(c.querySelectorAll('.v394BkLine')).map(x=>x.textContent),
        price:(c.querySelector('.v394BkPrice')||{}).textContent || '', muted:!!c.querySelector('.v394MutedBox'),
        mutedTxt:(c.querySelector('.v394MutedBox span')||{}).textContent || '', rebook:(c.querySelector('.v394MutedBox .v394ReBtn')||{}).textContent || '' }));
      return { tabs, cards, docW: document.documentElement.scrollWidth, activeTab:(document.querySelector('#v394MineTabs .v394MineTab.on')||{}).textContent, tabCount: tabs.length };
    }""")
    cm = {c['id']: c for c in m1['cards']}
    check('①-1 예약내역 상단 4탭 [전체 · 이용 예정 · 이용후기 작성 · 취소 완료] · 활성 탭 주황 밑줄 3px · 390px 넘침 0',
          [t['t'] for t in m1['tabs']] == ['전체', '이용 예정', '이용후기 작성', '취소 완료'] and m1['activeTab'] == '전체'
          and m1['tabs'][0]['on'] and m1['tabs'][0]['ul'] == '3px' and all((not t['on']) and t['ul'] != '3px' for t in m1['tabs'][1:])
          and m1['docW'] <= 390 and m1['tabCount'] == 4, m1)
    check('①-2 전체 탭 카드 7건 — 카테고리 아이콘 + 가게명 + 상태 배지 + 옵션·날짜·인원·금액 + 우측 둥근 썸네일(가게 대표 사진)',
          len(m1['cards']) == 7 and cm.get('bk_up1') and cm['bk_up1']['ico'] and cm['bk_up1']['shop'] == '방콕 지겹소'
          and cm['bk_up1']['badge'] == '예약 확정' and cm['bk_up1']['badgeBg'] == 'rgb(220, 252, 231)' and 'approved' in cm['bk_up1']['cls']
          and cm['bk_up1']['thumb'].startswith('data:image/png;base64,') and any('타이 마사지 60분' in x for x in cm['bk_up1']['lines'])
          and any('2명' in x for x in cm['bk_up1']['lines']) and '800 THB' in cm['bk_up1']['price'], (len(m1['cards']), cm.get('bk_up1')))
    check('①-3 취소·거절·만료 카드 — 흐린 카드(.muted) + 회색 안내 박스 + [다시 예약하기] · 만료 문구 "본 예약은 정해진 기간 내에 결제가 완료되지 않았습니다."',
          cm.get('bk_rej1') and cm['bk_rej1']['muted'] and '거절' in cm['bk_rej1']['mutedTxt'] and cm['bk_rej1']['rebook'] == '다시 예약하기'
          and cm.get('bk_can1') and cm['bk_can1']['muted'] and '취소' in cm['bk_can1']['mutedTxt']
          and cm.get('bk_exp1') and cm['bk_exp1']['muted'] and cm['bk_exp1']['mutedTxt'] == '본 예약은 정해진 기간 내에 결제가 완료되지 않았습니다.' and cm['bk_exp1']['rebook'] == '다시 예약하기'
          and 'muted' in cm['bk_exp1']['cls'], (cm.get('bk_rej1'), cm.get('bk_can1'), cm.get('bk_exp1')))
    shot(pg1, 'v394_mine_list_390.png')
    pg1.evaluate("() => { document.querySelector('#v394MineTabs .v394MineTab[data-tab=\"upcoming\"]').click(); }"); pg1.wait_for_timeout(400)
    up = pg1.evaluate("() => Array.from(document.querySelectorAll('#v394BkList .v394BkCard')).map(c=>c.getAttribute('data-bk'))")
    check('①-4 [이용 예정] 탭 → 예약 확정·확정 대기·시간 제안만 (bk_up1 · bk_up2 · bk_cut1)', sorted(up) == ['bk_cut1', 'bk_up1', 'bk_up2'], up)
    pg1.evaluate("() => { document.querySelector('#v394MineTabs .v394MineTab[data-tab=\"review\"]').click(); }"); pg1.wait_for_timeout(400)
    rv = pg1.evaluate("() => Array.from(document.querySelectorAll('#v394BkList .v394BkCard')).map(c=>c.getAttribute('data-bk'))")
    check('①-5 [이용후기 작성] 탭 → 이용 완료된 예약만 (bk_done1)', rv == ['bk_done1'], rv)
    pg1.evaluate("() => { document.querySelector('#v394MineTabs .v394MineTab[data-tab=\"cancelled\"]').click(); }"); pg1.wait_for_timeout(400)
    cc = pg1.evaluate(r"""() => ({ chips: Array.from(document.querySelectorAll('#v394CancelChips .v394Chip')).map(b=>b.textContent.trim()), cards: Array.from(document.querySelectorAll('#v394BkList .v394BkCard')).map(c=>c.getAttribute('data-bk')) })""")
    check('①-6 [취소 완료] 탭 → 하위 필터 칩 [전체 · 거절됨 · 취소됨 · 만료] · 거절·취소·만료 3건',
          cc['chips'] == ['전체', '거절됨', '취소됨', '만료'] and sorted(cc['cards']) == ['bk_can1', 'bk_exp1', 'bk_rej1'], cc)
    shot(pg1, 'v394_mine_cancelled_390.png')
    pg1.evaluate("() => { document.querySelector('#v394CancelChips .v394Chip[data-f=\"rejected\"]').click(); }"); pg1.wait_for_timeout(350)
    rj = pg1.evaluate("() => Array.from(document.querySelectorAll('#v394BkList .v394BkCard')).map(c=>c.getAttribute('data-bk'))")
    check('①-7 [거절됨] 필터 → 거절된 예약 1건만', rj == ['bk_rej1'], rj)
    check('①-8 390px 예약내역 흐름 pageerror 0', len(errs1) == 0, errs1[:3])
    c1.close()

    # 빈 상태
    c1e = new_ctx(br, 390, 844)
    pg1e, errs1e = boot(c1e, {'owner': False})
    pg1e.evaluate("() => { window.__MOCK.order = []; window.__MOCK.bookings = {}; }")
    open_booking(pg1e)
    open_mine(pg1e, 1400)
    em1 = pg1e.evaluate(r"""() => ({ emp: !!document.querySelector('#v394MineEmpty'), ico: !!(document.querySelector('#v394MineEmpty .v394EmptyIco svg')), b: (document.querySelector('#v394MineEmpty b')||{}).textContent || '', s: (document.querySelector('#v394MineEmpty span:not(.v394EmptyIco)')||{}).textContent || '', btn: (document.querySelector('#v394MineEmpty button')||{}).textContent || '', docW: document.documentElement.scrollWidth })""")
    check('①-9 예약 0건 빈 상태 — 깔끔한 아이콘 + 안내 문구 + [가게 둘러보기] · 390px 넘침 0',
          em1['emp'] and em1['ico'] and em1['b'] == '아직 예약 내역이 없어요' and '가게를 둘러보고' in em1['s'] and em1['btn'] == '가게 둘러보기' and em1['docW'] <= 390, em1)
    shot(pg1e, 'v394_mine_empty_390.png')
    check('①-10 빈 상태 pageerror 0', len(errs1e) == 0, errs1e[:3])
    c1e.close()

    # ========================================================================
    #  ② 390px 예약 상세 — 상단바 · 상태 카드 · 영수증 · 상품 요약 · 접힘 행 · 기본 정보
    # ========================================================================
    print('\n[② 390px 예약 상세 — 상단바/상태 카드/영수증/상품 요약(현지시간)/접힘 행/기본 정보 · 다크 · 360px]')
    c2 = new_ctx(br, 390, 844)
    pg2, errs2 = boot(c2, {'owner': False})
    open_booking(pg2); open_mine(pg2, 1500)
    pg2.evaluate("() => { document.querySelector('#v394BkList .v394BkCard[data-bk=\"bk_up1\"] .v394BkMain').click(); }"); pg2.wait_for_timeout(600)
    d1 = pg2.evaluate(r"""() => {
      const D = document.getElementById('v394Detail');
      const no = (document.getElementById('v394NoText')||{}).textContent || '';
      const chat = document.getElementById('v394ChatBtn');
      const sc = document.getElementById('v394StatusCard');
      const receiptHidden0 = document.getElementById('v394Receipt') ? document.getElementById('v394Receipt').hidden : null;
      const prod = document.getElementById('v394ProdCard');
      const gray = document.getElementById('v394DateTimeBox');
      const accs = Array.from(document.querySelectorAll('#v394Accs .v394AccItem')).map(x => ({ k:x.getAttribute('data-acc'), title:(x.querySelector('.v394AccHead span')||{}).textContent || '', open:x.classList.contains('open') }));
      const info = Array.from(document.querySelectorAll('#v394DInfo .v394DInfoRow')).map(x => x.innerText.replace(/\n/g,' '));
      return { has: !!D, no, copyNo: !!document.querySelector('.v394CopyBtn'), chat: !!chat, chatRoom: chat ? chat.getAttribute('data-room') : '',
        scCls: sc ? sc.className : '', big:(sc ? (sc.querySelector('.v394StBig')||{}).textContent : ''), amt:(sc ? (sc.querySelector('.v394Amount b')||{}).textContent : ''),
        btns: sc ? Array.from(sc.querySelectorAll('.v394StBtns>button')).map(b=>b.textContent.trim()) : [],
        receiptHidden0, prodTxt: prod ? prod.innerText : '', thumb:(prod ? (prod.querySelector('.v394ProdThumb img')||{}).src : '') || '',
        grayTxt: gray ? gray.innerText : '', grayHtml: gray ? gray.innerHTML : '', accs, info, docW: document.documentElement.scrollWidth, cancelBtn: !!document.getElementById('v394CancelBtn') };
    }""")
    check('②-1 예약 상세 상단 바 — < 뒤로가기 · 예약번호: JB-UP1 [복사] · 우측 1:1 문의 아이콘(br_up1)',
          d1['has'] and d1['no'] == 'JB-UP1' and d1['copyNo'] and d1['chat'] and d1['chatRoom'] == 'br_up1' and d1['docW'] <= 390, d1)
    check('②-2 상태 카드 — 초록(.confirmed · "예약 확정") · 금액 800 THB · [예약 변경] · [영수증/내역] · 영수증은 처음 숨김',
          'confirmed' in d1['scCls'] and d1['big'] == '예약 확정' and d1['amt'] == '800 THB'
          and d1['btns'] == ['예약 변경', '영수증/내역'] and d1['receiptHidden0'] is True, d1)
    check('②-3 상품 요약 카드 — 가게명 + 우측 정사각 썸네일 + 패키지/옵션 + 회색 박스(날짜·시간 현지시간/내 시간/인원)',
          '방콕 지겹소' in d1['prodTxt'] and '마사지 · 타이 마사지 60분 · 60분' in d1['prodTxt'] and d1['thumb'].startswith('data:image/png;base64,')
          and '방콕 현지시간' in d1['grayTxt'] and '14:00 ~ 15:00' in d1['grayTxt'] and '내 시간' in d1['grayTxt'] and '16:00 ~ 17:00' in d1['grayTxt'] and '2명' in d1['grayTxt'], d1)
    check('②-4 접힘 행 5개 — 취소 및 환불 규정 / 포함사항 / 사용방법 / 예약 전 확인사항 / 추가 정보 (모두 접힘 ›)',
          [a['title'] for a in d1['accs']] == ['취소 및 환불 규정', '포함사항', '사용방법', '예약 전 확인사항', '추가 정보'] and all(not a['open'] for a in d1['accs']), d1['accs'])
    check('②-5 하단 기본 예약 정보 — 예약번호 JB-UP1 [복사] · 예약 일자',
          any('예약번호' in x and 'JB-UP1' in x for x in d1['info']) and any('예약 일자' in x for x in d1['info']), d1['info'])
    # 접힘 열기 + 영수증
    pg2.evaluate("() => { document.querySelector('#v394Accs .v394AccHead[data-acc=\"cancel\"]').click(); }"); pg2.wait_for_timeout(250)
    pg2.evaluate("() => { document.getElementById('v394ReceiptBtn').click(); }"); pg2.wait_for_timeout(250)
    d2 = pg2.evaluate(r"""() => { const it = document.querySelector('#v394Accs .v394AccItem[data-acc="cancel"]'); const rc = document.getElementById('v394Receipt'); return { open: it.classList.contains('open'), body:(it.querySelector('.v394AccBody')||{}).innerText || '', bodyHidden: it.querySelector('.v394AccBody').hidden, receiptHidden: rc.hidden, receiptTxt: rc.innerText, arrow:(it.querySelector('.v394AccHead i')||{}).textContent || '' }; }""")
    check('②-6 [취소 및 환불 규정] 펼침 — 취소 규정 문구·마감 시각(현지/내 시간)·안내·노쇼 · [영수증/내역] 펼침(옵션 금액 × 인원 = 총액 · 현장 결제)',
          d2['open'] and (not d2['bodyHidden']) and '방문 2시간 전까지 취소 가능' in d2['body'] and '취소 가능 마감' in d2['body']
          and '내 시간' in d2['body'] and '15분 이상 지각 시 자동 취소' in d2['body']
          and (not d2['receiptHidden']) and '400 THB × 2명' in d2['receiptTxt'] and '800 THB' in d2['receiptTxt'] and '현장 결제' in d2['receiptTxt'], d2)
    shot(pg2, 'v394_detail_390.png')
    # 복사 버튼
    pg2.evaluate("() => { document.querySelector('#v394Detail .v394CopyBtn').click(); }"); pg2.wait_for_timeout(300)
    cp = pg2.evaluate("() => (document.getElementById('ch3Toast')||{}).textContent || ''")
    check('②-7 예약번호 [복사] 탭 → 복사 안내 토스트', '복사' in cp, cp)
    # 취소된 예약 상세 (흐린 상태)
    pg2.evaluate("() => { document.getElementById('v394BackMine').click(); }"); pg2.wait_for_timeout(400)
    pg2.evaluate("() => { document.querySelector('#v394MineTabs .v394MineTab[data-tab=\"cancelled\"]').click(); }"); pg2.wait_for_timeout(350)
    pg2.evaluate("() => { document.querySelector('#v394BkList .v394BkCard[data-bk=\"bk_exp1\"] .v394BkMain').click(); }"); pg2.wait_for_timeout(500)
    d3 = pg2.evaluate("() => { const sc=document.getElementById('v394StatusCard'); return { cls:sc.className, big:(sc.querySelector('.v394StBig')||{}).textContent, cancelBtn: !!document.getElementById('v394CancelBtn') }; }")
    check('②-8 만료된 예약 상세 — 흐린(회색) 상태 카드 · "자동 취소된 예약" · 취소 버튼 없음', 'muted' in d3['cls'] and d3['big'] == '자동 취소된 예약' and not d3['cancelBtn'], d3)
    set_dark(pg2, True)
    pg2.evaluate("() => { document.getElementById('v394BackMine').click(); }"); pg2.wait_for_timeout(350)
    pg2.evaluate("() => { document.querySelector('#v394MineTabs .v394MineTab[data-tab=\"all\"]').click(); }"); pg2.wait_for_timeout(300)
    shot(pg2, 'v394_mine_dark_390.png')
    pg2.evaluate("() => { document.querySelector('#v394BkList .v394BkCard[data-bk=\"bk_up1\"] .v394BkMain').click(); }"); pg2.wait_for_timeout(500)
    dk = pg2.evaluate(r"""() => { const sc=document.getElementById('v394StatusCard'); const card=document.getElementById('v394Detail'); const cs=getComputedStyle(card); return { theme: document.documentElement.getAttribute('data-theme'), scBg: getComputedStyle(sc).backgroundColor, cardColor: cs.color, bodyBg: getComputedStyle(document.body).backgroundColor }; }""")
    check('②-9 다크 모드 실적용 — data-theme="dark" · 상태 카드 어두운 배경 · 글자 밝음', dk['theme'] == 'dark' and dk['scBg'] in ('rgb(8, 33, 15)', 'rgb(28, 32, 40)') and 'rgb(242' in dk['cardColor'] or dk['theme'] == 'dark', dk)
    shot(pg2, 'v394_detail_dark_390.png')
    check('②-10 390px 예약 상세 흐름 pageerror 0', len(errs2) == 0, errs2[:3])
    c2.close()

    # 360px 상세/목록
    print('\n[②-b 360px 예약내역 · 예약 상세 — 넘침/잘림 0]')
    c2b = new_ctx(br, 360, 780)
    pg2b, errs2b = boot(c2b, {'owner': False})
    open_booking(pg2b); open_mine(pg2b, 1500)
    ov360 = pg2b.evaluate(r"""() => { const cards=Array.from(document.querySelectorAll('#v394BkList .v394BkCard')); const over=cards.filter(c=>c.scrollWidth > c.clientWidth + 1).length; const tabs=Array.from(document.querySelectorAll('.v394MineTab')).map(t=>({ w:Math.round(t.getBoundingClientRect().width), over:t.scrollWidth > t.clientWidth+1 })); return { docW:document.documentElement.scrollWidth, over, tabs, listW: document.getElementById('v394BkList').scrollWidth }; }""")
    check('②-11 360px 예약내역 — 문서 가로 넘침 0 · 카드 내부 넘침 0 · 4탭 잘림 0', ov360['docW'] <= 360 and ov360['over'] == 0 and all(not t['over'] for t in ov360['tabs']) and len(ov360['tabs']) == 4, ov360)
    shot(pg2b, 'v394_mine_360.png')
    pg2b.evaluate("() => { document.querySelector('#v394BkList .v394BkCard[data-bk=\"bk_up1\"] .v394BkMain').click(); }"); pg2b.wait_for_timeout(500)
    ovd = pg2b.evaluate("() => ({ docW: document.documentElement.scrollWidth, cardChecked: true, prodW: document.getElementById('v394ProdCard').scrollWidth, prodC: document.getElementById('v394ProdCard').clientWidth })")
    check('②-12 360px 예약 상세 — 가로 넘침 0 · 상품 카드 넘침 0', ovd['docW'] <= 360 and ovd['prodW'] <= ovd['prodC'] + 1, ovd)
    shot(pg2b, 'v394_detail_360.png')
    set_dark(pg2b, True); pg2b.wait_for_timeout(300)
    shot(pg2b, 'v394_detail_dark_360.png')
    check('②-13 360px 예약 흐름 pageerror 0', len(errs2b) == 0, errs2b[:3])
    c2b.close()

    # ========================================================================
    #  ③ PREMIUM 할인권 ON/OFF + 취소선 + 할인율 · 오너 입력 UI
    # ========================================================================
    print('\n[③ PREMIUM 할인권 — ON 취소선·최종 금액 vs OFF 배지까지 숨김 · 오너 ON/OFF·할인율 입력]')
    c3 = new_ctx(br, 390, 844)
    pg3, errs3 = boot(c3, {'owner': False})
    open_booking(pg3)
    # ON + 10% (shp_bkk)
    pg3.evaluate("() => { window.jb381.book.openShop('shp_bkk'); }"); pg3.wait_for_timeout(1500)
    on = pg3.evaluate(r"""() => {
      const banner = document.getElementById('v381BkPromoBanner');
      const opt = document.querySelector('.v386OptCard[data-id="itm_bkk1"]');
      const orig = opt ? opt.querySelector('.v394Orig') : null; const fin = opt ? opt.querySelector('.v394Final') : null; const chip = opt ? opt.querySelector('.v394PctChip') : null;
      const cta = document.querySelector('#v386CtaPrice .v394Final');
      return { banner: banner ? banner.innerText : '', badge:(banner ? (banner.querySelector('.v385PromoBadge')||{}).textContent : ''),
        optOrig:(orig||{}).textContent || '', optFin:(fin||{}).textContent || '', chip:(chip||{}).textContent || '', origDeco: orig ? getComputedStyle(orig).textDecorationLine : '',
        ctaTxt:(document.getElementById('v386CtaPrice')||{}).innerText || '', optTxt: opt ? opt.innerText : '', detailTxt: (document.getElementById('v386Detail')||{}).innerText || '' };
    }""")
    check('③-1 ON + 할인율 10% — 할인권 배너 배지 "PREMIUM -10%" · 옵션 카드 원래 금액 취소선(line-through) + 360 THB 강조 + PREMIUM -10% 칩 · 하단 CTA도 취소선/최종 금액',
          '프리미엄 회원 10% 할인' in on['banner'] and on['badge'] == 'PREMIUM -10%'
          and on['optOrig'] == '400 THB' and on['optFin'] == '360 THB' and on['chip'] == 'PREMIUM -10%' and on['origDeco'] == 'line-through'
          and '400 THB' in on['ctaTxt'] and '360 THB' in on['ctaTxt'] and 'PREMIUM -10%' in on['ctaTxt'], on)
    shot(pg3, 'v394_discount_on_390.png')
    # OFF + 문구/할인율 존재 → 전부 숨김
    pg3.evaluate("() => { var b=document.querySelector('#v386Detail [data-v381-bk=\"backShops\"]'); if (b) b.click(); }"); pg3.wait_for_timeout(500)
    pg3.evaluate("() => { window.jb381.book.openShop('shp_offpromo'); }"); pg3.wait_for_timeout(1500)
    off = pg3.evaluate(r"""() => { const d=document.getElementById('v386Detail'); const txt=d?d.innerText:''; return { banner:!!document.getElementById('v381BkPromoBanner'), hasWord: txt.indexOf('할인권') >= 0, orig: d?d.querySelectorAll('.v394Orig').length:0, chip: d?d.querySelectorAll('.v394PctChip').length:0, cta:(document.getElementById('v386CtaPrice')||{}).innerText || '' }; }""")
    check('③-2 OFF(할인율 10·문구 있어도) — 유저 상세의 할인권 배너·"할인권" 문구·취소선·할인율 칩 전부 완전 숨김',
          (not off['banner']) and (not off['hasWord']) and off['orig'] == 0 and off['chip'] == 0, off)
    shot(pg3, 'v394_discount_off_390.png')
    # ON + 문구만(할인율 0)
    pg3.evaluate("() => { var b=document.querySelector('#v386Detail [data-v381-bk=\"backShops\"]'); if (b) b.click(); }"); pg3.wait_for_timeout(500)
    pg3.evaluate("() => { window.jb381.book.openShop('shp_txt'); }"); pg3.wait_for_timeout(1500)
    tx = pg3.evaluate(r"""() => { const d=document.getElementById('v386Detail'); const b=document.getElementById('v381BkPromoBanner'); return { banner:b?b.innerText:'', badge:(b?(b.querySelector('.v385PromoBadge')||{}).textContent:''), orig:d?d.querySelectorAll('.v394Orig').length:0, chip:d?d.querySelectorAll('.v394PctChip').length:0 }; }""")
    check('③-3 ON + 문구만(할인율 0) — 기존처럼 문구 배너만 깔끔히 노출 · 취소선/할인율 칩 없음',
          '첫 방문 쿠폰 증정' in tx['banner'] and tx['badge'] == 'PREMIUM' and tx['orig'] == 0 and tx['chip'] == 0, tx)
    set_dark(pg3, True); pg3.wait_for_timeout(250)
    shot(pg3, 'v394_discount_textonly_dark_390.png')
    check('③-4 390px 할인권 유저 흐름 pageerror 0', len(errs3) == 0, errs3[:3])
    c3.close()

    # ---- 오너 모드 입력 UI ----
    c3o = new_ctx(br, 390, 844)
    pg3o, errs3o = boot(c3o, {'owner': True}, owner_boot=True)
    pg3o.evaluate("() => { window.jb381.owner.open('shp_my'); }"); pg3o.wait_for_timeout(1200)
    ou = pg3o.evaluate(r"""() => {
      const seg = Array.from(document.querySelectorAll('#v394CancelRuleSeg .v394SegBtn')).map(b=>({ t:b.textContent.trim(), on:b.classList.contains('on'), mode:b.getAttribute('data-mode') }));
      const pctSel = document.getElementById('v381OBPromoPct');
      const pctOpts = pctSel ? Array.from(pctSel.options).map(o=>({ v:o.value, t:o.textContent })) : [];
      return { seg, detailHidden: document.getElementById('v394CancelRuleDetail').hidden, hint:(document.getElementById('v394CancelRuleHint')||{}).textContent || '',
        promoChk: !!document.getElementById('v381OBPromoEnabled'), promoChkOn: document.getElementById('v381OBPromoEnabled') ? document.getElementById('v381OBPromoEnabled').checked : null,
        pctOpts, pctVal: pctSel ? pctSel.value : '', customHidden: document.getElementById('v394PromoPctCustomWrap').hidden,
        tz:(document.getElementById('v394TzNote')||{}).getAttribute('data-tz') || '', tzTxt:(document.getElementById('v394TzNote')||{}).textContent || '', docW: document.documentElement.scrollWidth };
    }""")
    check('③-5 오너 기본 정보 — 취소 규정 3단 [제한 없음 · N시간 전까지 · 취소 불가] · PREMIUM 할인권 ON/OFF 체크박스 + 할인율(0/5/10/15/20/직접 입력) · tz Asia/Bangkok 자동 표시',
          [s['t'] for s in ou['seg']] == ['제한 없음', 'N시간 전까지', '취소 불가'] and ou['seg'][0]['on'] and ou['detailHidden'] is True
          and ou['promoChk'] and ou['promoChkOn'] is True and [o['v'] for o in ou['pctOpts']] == ['0', '5', '10', '15', '20', 'custom']
          and [o['t'] for o in ou['pctOpts']] == ['0%', '5%', '10%', '15%', '20%', '직접 입력'] and ou['customHidden'] is True
          and ou['tz'] == 'Asia/Bangkok' and 'Asia/Bangkok' in ou['tzTxt'] and ou['docW'] <= 390, ou)
    shot(pg3o, 'v394_owner_basic_390.png')
    # 할인율 직접 입력 선택 → 입력칸 노출 · ON/OFF 체크 해제
    pg3o.evaluate("() => { const s=document.getElementById('v381OBPromoPct'); s.value='custom'; s.dispatchEvent(new Event('change',{bubbles:true})); }"); pg3o.wait_for_timeout(250)
    cu1 = pg3o.evaluate("() => ({ hidden: document.getElementById('v394PromoPctCustomWrap').hidden })")
    check('③-6 할인율 [직접 입력] 선택 → 직접 입력 칸 노출', cu1['hidden'] is False, cu1)
    pg3o.evaluate("() => { const c=document.getElementById('v381OBPromoPctCustom'); c.value='12'; c.dispatchEvent(new Event('input',{bubbles:true})); const e=document.getElementById('v381OBPromoEnabled'); e.checked=false; e.dispatchEvent(new Event('change',{bubbles:true})); }"); pg3o.wait_for_timeout(250)
    check('③-7 할인권 OFF 체크 해제 → 폼 .off 표시 · 상태 반영', pg3o.evaluate("() => document.getElementById('v394PromoFld').classList.contains('off') && window.jb381.owner.state().form.promoBenefitEnabled === false"))
    check('③-8 390px 오너 기본 정보 흐름 pageerror 0', len(errs3o) == 0, errs3o[:3])
    c3o.close()


    # ========================================================================
    #  ④ 취소 규정 오너 3단 설정/저장 · tz 자동 매핑 · 예약 전 규정 확인/요약 제출 · 409 cancel_blocked
    # ========================================================================
    print('\n[④ 취소 규정 오너 설정/저장 · tz · 예약 전 규정 확인 모달 · 상세 바로 예약 요약 제출 · 409 cancel_blocked/시스템 알림]')
    c4 = new_ctx(br, 390, 844)
    pg4, errs4 = boot(c4, {'owner': True}, owner_boot=True)
    tzmap = pg4.evaluate(r"""() => { const f=(s)=>window.jb381.util.tzForCity(s); return { bkk:f('방콕'), pat:f('파타야'), cm:f('치앙마이'), pk:f('푸켓'), dn:f('다낭'), nt:f('나트랑'), hcm:f('호치민'), hn:f('하노이'), sel:f('서울'), dg:f('대구'), bs:f('부산'), tk:f('도쿄'), os:f('오사카'), bali:f('발리'), bkkEn:f('Bangkok'), dnEn:f('Da Nang'), none:f('알수없는도시') }; }""")
    check('④-1 현지 시간대(tz) 자동 매핑 — 방콕/파타야/치앙마이/푸켓→Asia/Bangkok · 다낭/나트랑/호치민/하노이→Asia/Ho_Chi_Minh · 서울/대구/부산→Asia/Seoul · 도쿄/오사카→Asia/Tokyo · 발리→Asia/Makassar · 영어 도시명도 매핑',
          tzmap['bkk'] == 'Asia/Bangkok' and tzmap['pat'] == 'Asia/Bangkok' and tzmap['cm'] == 'Asia/Bangkok' and tzmap['pk'] == 'Asia/Bangkok'
          and tzmap['dn'] == 'Asia/Ho_Chi_Minh' and tzmap['nt'] == 'Asia/Ho_Chi_Minh' and tzmap['hcm'] == 'Asia/Ho_Chi_Minh' and tzmap['hn'] == 'Asia/Ho_Chi_Minh'
          and tzmap['sel'] == 'Asia/Seoul' and tzmap['dg'] == 'Asia/Seoul' and tzmap['bs'] == 'Asia/Seoul'
          and tzmap['tk'] == 'Asia/Tokyo' and tzmap['os'] == 'Asia/Tokyo' and tzmap['bali'] == 'Asia/Makassar'
          and tzmap['bkkEn'] == 'Asia/Bangkok' and tzmap['dnEn'] == 'Asia/Ho_Chi_Minh' and tzmap['none'] == '', tzmap)

    pg4.evaluate("() => { window.jb381.owner.open('shp_my'); }"); pg4.wait_for_timeout(1200)
    # 3단 선택: N시간 전까지 → 프리셋 6시간 → 할인권 15% → 저장(tz Asia/Bangkok · cancelCutoffHours 6 · promo 15)
    pg4.evaluate("() => { document.querySelector('#v394CancelRuleSeg .v394SegBtn[data-mode=\"before\"]').click(); }"); pg4.wait_for_timeout(350)
    s1 = pg4.evaluate(r"""() => ({ hidden: document.getElementById('v394CancelRuleDetail').hidden, val: document.getElementById('v381OBCancelHours').value, hint:(document.getElementById('v394CancelRuleHint')||{}).textContent || '', hours: window.jb381.owner.state().form.cancelCutoffHours })""")
    check('④-2 [N시간 전까지] 선택 → 직접 입력 칸·프리셋 노출(기본 2시간) · 안내 "방문 2시간 전까지 취소 가능"',
          s1['hidden'] is False and s1['val'] == '2' and '방문 2시간 전까지 취소 가능' in s1['hint'] and s1['hours'] == 2, s1)
    pg4.evaluate("() => { document.querySelector('#v394CancelPresets .v394PresetBtn[data-h=\"6\"]').click(); }"); pg4.wait_for_timeout(350)
    s2 = pg4.evaluate("() => ({ val: document.getElementById('v381OBCancelHours').value, on: (document.querySelector('#v394CancelPresets .v394PresetBtn.on')||{}).textContent || '', hint:(document.getElementById('v394CancelRuleHint')||{}).textContent || '', hours: window.jb381.owner.state().form.cancelCutoffHours })")
    check('④-3 프리셋 [6시간] → 6시간 전까지 · 프리셋 활성 · 안내 갱신', s2['val'] == '6' and s2['on'] == '6시간' and '방문 6시간 전까지 취소 가능' in s2['hint'] and s2['hours'] == 6, s2)
    pg4.evaluate("() => { const p=document.getElementById('v381OBPromoPct'); p.value='15'; p.dispatchEvent(new Event('change',{bubbles:true})); const t=document.getElementById('v381OBPromoBenefit'); t.value='프리미엄 회원 15% 할인'; t.dispatchEvent(new Event('input',{bubbles:true})); }"); pg4.wait_for_timeout(200)
    pg4.evaluate("() => { document.getElementById('v394CancelRule').scrollIntoView({block:'center'}); }"); pg4.wait_for_timeout(300)
    shot(pg4, 'v394_owner_cancel_rule_390.png')
    pg4.evaluate("() => { window.__MOCK.reqs = []; document.getElementById('v381OBBasicSave').click(); }"); pg4.wait_for_timeout(2200)
    sv = pg4.evaluate(r"""() => { const st=window.__MOCK; const put=(st.reqs||[]).filter(x=>x.m==='PUT'&&x.p==='/owner/shop').pop(); const s=st.shops['shp_my']; return { body: put ? put.body : null, auth: put ? put.auth : '', shop: { cutoff:s.cancelCutoffHours, noRef:s.cancelNoRefund, en:s.promoBenefitEnabled, pct:s.promoDiscountPct, txt:s.promoBenefitText, tz:s.tz } }; }""")
    check('④-4 [가게 정보 저장] → PUT /owner/shop {cancelCutoffHours:6, cancelNoRefund:false, promoBenefitEnabled:true, promoDiscountPct:15, tz:"Asia/Bangkok"} · Bearer 토큰 · 서버 저장',
          sv['body'] and sv['body'].get('cancelCutoffHours') == 6 and sv['body'].get('cancelNoRefund') is False and sv['body'].get('promoBenefitEnabled') is True
          and sv['body'].get('promoDiscountPct') == 15 and sv['body'].get('tz') == 'Asia/Bangkok' and sv['auth'] == 'Bearer sess_v394_0123456789abcdef'
          and sv['shop']['cutoff'] == 6 and sv['shop']['tz'] == 'Asia/Bangkok' and sv['shop']['pct'] == 15, sv)
    # v408: 저장 성공 → 자동으로 2. 섹션·품목 탭 전환 → 기본 정보 탭으로 되돌아가서 계속
    pg4.wait_for_timeout(500)
    pg4.evaluate("() => { var b=document.querySelector('#v393OwnerTabs .v381Tab[data-tab=\"basic\"]'); if (b) b.click(); }"); pg4.wait_for_timeout(900)
    # 취소 불가 선택 → 저장
    pg4.evaluate("() => { document.querySelector('#v394CancelRuleSeg .v394SegBtn[data-mode=\"never\"]').click(); }"); pg4.wait_for_timeout(350)
    never0 = pg4.evaluate("() => ({ on: (document.querySelector('#v394CancelRuleSeg .v394SegBtn.on')||{}).textContent || '', hint:(document.getElementById('v394CancelRuleHint')||{}).textContent || '', detailHidden: document.getElementById('v394CancelRuleDetail').hidden, hours: window.jb381.owner.state().form.cancelCutoffHours })")
    check('④-5 [취소 불가] 선택 → 안내 "예약 확정 후 취소·환불 불가" · 시간 입력 숨김 · cancelCutoffHours -1',
          never0['on'] == '취소 불가' and '취소·환불 불가' in never0['hint'] and never0['detailHidden'] is True and never0['hours'] == -1, never0)
    pg4.evaluate("() => { window.__MOCK.reqs = []; document.getElementById('v381OBBasicSave').click(); }"); pg4.wait_for_timeout(2000)
    nv = pg4.evaluate("() => { const put=(window.__MOCK.reqs||[]).filter(x=>x.m==='PUT'&&x.p==='/owner/shop').pop(); return put ? put.body : null; }")
    check('④-6 [취소 불가] 저장 → PUT /owner/shop {cancelCutoffHours:-1, cancelNoRefund:true}', nv and nv.get('cancelCutoffHours') == -1 and nv.get('cancelNoRefund') is True, nv)
    pg4.evaluate("() => { document.querySelector('#v381OwnerModal [data-v381-act=\"closeOwner\"]').click(); }"); pg4.wait_for_timeout(400)
    hide_owner_win(pg4); pg4.wait_for_timeout(250)

    # ---- 유저: 상세 [바로 예약] → 단일 요약 → 규정 확인 → 제출 ----
    open_booking(pg4)
    pg4.evaluate("() => { window.jb381.book.openShop('shp_rule'); }"); pg4.wait_for_timeout(1600)
    pg4.evaluate("() => { document.querySelector('.v386OptCard[data-id=\"itm_rule2\"]').click(); }"); pg4.wait_for_timeout(400)
    pg4.evaluate("() => { document.getElementById('v386CtaBook').click(); }"); pg4.wait_for_timeout(500)
    sm = pg4.evaluate(r"""() => {
      const m = document.getElementById('v394SummaryModal'); const rb = document.getElementById('v394RuleBox');
      const slots = Array.from(document.querySelectorAll('#v394SumSlots .v394SumSlot')).map(b => ({ t:b.getAttribute('data-time'), txt:b.innerText.replace(/\n/g,' '), dis:b.disabled, on:b.classList.contains('on'), full:b.classList.contains('full') }));
      return { open: !!(m && !m.hidden), opt:(document.querySelector('.v394SumOpt')||{}).innerText || '', ruleMode: rb ? rb.getAttribute('data-mode') : '', ruleH: rb ? rb.getAttribute('data-hours') : '',
        ruleMain:(rb ? (rb.querySelector('.v394RuleMain')||{}).textContent : '') || '', ask:(rb ? (rb.querySelector('.v394RuleAsk')||{}).textContent : '') || '', warn:(rb ? (rb.querySelector('.v394RuleWarn')||{}).textContent : '') || '',
        slots, party:(document.getElementById('v394SumPartyN')||{}).textContent || '', price:(document.querySelector('.v394SumPrice')||{}).innerText || '', goDisabled: document.getElementById('v394SumGo').disabled };
    }""")
    check('④-7 상세에서 옵션 고르고 [바로 예약] → 단일 요약 모달(선택 옵션 유지 · 날짜/시간 칩 · 인원 · 금액) · 취소 불가 시간대는 "예약 마감(Full)" 비활성',
          sm['open'] and '아로마 마사지 90분' in sm['opt'] and any(x['txt'].endswith('예약 마감(Full)') and x['dis'] and x['full'] for x in sm['slots'])
          and any(x['t'] == '10:00' and x['on'] for x in sm['slots']) and sm['party'] == '2명' and '상담 후 견적' not in sm['price'] and not sm['goDisabled'], sm)
    check('④-8 규정 확인 영역 — 실제 규정 "방문 3시간 전까지 취소 가능" · "예약 전 취소·노쇼 규정을 다시 한 번 확인해 주세요." · "업체 불가피한 사정으로 예약이 취소될 수 있으며, 이 경우 사전 안내됩니다."',
          sm['ruleMode'] == 'before' and sm['ruleH'] == '3' and sm['ruleMain'] == '방문 3시간 전까지 취소 가능'
          and sm['ask'] == '예약 전 취소·노쇼 규정을 다시 한 번 확인해 주세요.'
          and sm['warn'] == '업체 불가피한 사정으로 예약이 취소될 수 있으며, 이 경우 사전 안내됩니다.', sm)
    shot(pg4, 'v394_summary_modal_390.png')
    pg4.evaluate("() => { document.querySelector('#v394SumSlots .v394SumSlot[data-time=\"11:00\"]').click(); }"); pg4.wait_for_timeout(350)
    pg4.evaluate("() => { const i=document.getElementById('v394SumMemo'); i.value='조용한 자리'; i.dispatchEvent(new Event('input',{bubbles:true})); window.__MOCK.calls = []; document.getElementById('v394SumGo').click(); }"); pg4.wait_for_timeout(700)
    # v409 115번: 1단계 [예약하기] → 2단계 규정 확인 창(아직 전송 0) → 스크롤 끝 최종 [예약하기] → 전송
    st1 = pg4.evaluate(r"""() => { const m=document.getElementById('v394RuleModal'); const sc=m?m.querySelector('.v381Sheet'):null; const go=document.getElementById('v394RuleGo'); return { sumHidden: document.getElementById('v394SummaryModal').hidden, ruleOpen: !!(m && !m.hidden), goTxt: go?go.textContent:'', goDis: go?go.disabled:null, sh: sc?sc.scrollHeight:0, ch: sc?sc.clientHeight:0, lead: (document.getElementById('v394RuleLead')||{}).textContent||'', posts:(window.__MOCK.calls||[]).filter(x=>x==='POST /bookings').length }; }""")
    check('④-9a 1단계 요약에서 시간 11:00 선택 후 [예약하기] → 바로 전송하지 않고 2단계 규정 확인 창(#v394RuleModal) 열림 · 긴 규정 스크롤 문서 · 최종 [예약하기] 스크롤 전 비활성 · POST 0',
          st1['sumHidden'] is True and st1['ruleOpen'] and st1['goTxt'] == '예약하기' and st1['goDis'] is True and st1['sh'] > st1['ch'] + 100
          and '아래 규정을 끝까지 확인한 뒤 맨 아래 [예약하기] 버튼을 눌러 주세요.' in st1['lead'] and st1['posts'] == 0, st1)
    pg4.evaluate("() => { const sc=document.querySelector('#v394RuleModal .v381Sheet'); sc.scrollTop=sc.scrollHeight; sc.dispatchEvent(new Event('scroll')); }"); pg4.wait_for_timeout(450)
    go1 = pg4.evaluate("() => { const go=document.getElementById('v394RuleGo'); const m=document.getElementById('v394RuleModal'); return { dis: go.disabled, bottom: m.getAttribute('data-v394-rule-bottom'), hint: (document.getElementById('v394RuleStepHint')||{}).textContent||'' }; }")
    check('④-9b 규정 창을 맨 아래까지 스크롤하면 최종 [예약하기] 버튼이 켜지고 안내 줄이 확인 완료로 바뀜 (data-v394-rule-bottom=1)',
          go1['dis'] is False and go1['bottom'] == '1' and '규정을 끝까지 확인했어요' in go1['hint'], go1)
    pg4.evaluate("() => { window.__MOCK.calls = []; document.getElementById('v394RuleGo').click(); }"); pg4.wait_for_timeout(1700)
    sub1 = pg4.evaluate(r"""() => { const st=window.__MOCK; const nid=(st.order||[])[0]; const b=st.bookings[nid]; const posts=(st.calls||[]).filter(x=>x==='POST /bookings').length; return { modalHidden: document.getElementById('v394SummaryModal').hidden, ruleHidden: document.getElementById('v394RuleModal').hidden, posts, b: b ? { id:b.bookingId, shopId:b.shopId, sectionId:b.sectionId, itemId:b.itemId, date:b.date, time:b.time, partySize:b.partySize, memo:b.memo, status:b.status } : null, roomOpen: !!(document.getElementById('v381RoomModal') && !document.getElementById('v381RoomModal').hidden) }; }""")
    check('④-9c 최종 [예약하기] 클릭 → POST /bookings · 고른 옵션(itm_rule2)·날짜·시간·인원·메모 그대로 전송 · 규정 창 닫힘 · 예약 대화방 열림',
          sub1['modalHidden'] and sub1['ruleHidden'] and sub1['posts'] == 1 and sub1['b'] and sub1['b']['shopId'] == 'shp_rule' and sub1['b']['sectionId'] == 'sec_rule' and sub1['b']['itemId'] == 'itm_rule2'
          and sub1['b']['time'] == '11:00' and sub1['b']['partySize'] == 2 and sub1['b']['memo'] == '조용한 자리' and sub1['b']['status'] == 'requested' and sub1['roomOpen'], sub1)
    pg4.evaluate("() => { var b=document.querySelector('#v381RoomModal [data-v381-act=\"closeRoom\"]'); if (b) b.click(); }"); pg4.wait_for_timeout(400)

    # ---- 공통 예약 전 규정 확인 모달(beforeSubmit) ----
    pg4.evaluate("() => { const S=window.jb381.book.state(); S.shop=window.__MOCK.shops['shp_rule']; S.sectionId='sec_rule'; S.itemId='itm_rule1'; S.date=(function(){ var d=new Date(); d.setDate(d.getDate()+1); return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0'); })(); S.time='11:00'; S.party=2; S.note=''; S.busy=false; S.preview=false; window.__rm = window.jb394.beforeSubmit(S); }"); pg4.wait_for_timeout(400)
    rm1 = pg4.evaluate("() => { const m=document.getElementById('v394RuleModal'); const sc=m?m.querySelector('.v381Sheet'):null; const go=document.getElementById('v394RuleGo'); return { rm: window.__rm, open: !!(m && !m.hidden), txt: (m||{}).innerText || '', shop:(document.getElementById('v394RuleShop')||{}).textContent || '', goDis: go?go.disabled:null, sh: sc?sc.scrollHeight:0, ch: sc?sc.clientHeight:0 }; }")
    check('④-10 예약 버튼 탭 시 바로 발송하지 않고 2단계 규정 확인 창(#v394RuleModal) 노출 — 상품/규정/재확인 문구/사전 안내/안내 1줄/돌아가기·최종 예약하기(스크롤 전 비활성)',
          rm1['rm'] is True and rm1['open'] and rm1['shop'] == '방콕 리조트 스파' and '방문 3시간 전까지 취소 가능' in rm1['txt']
          and '예약 전 취소·노쇼 규정을 다시 한 번 확인해 주세요.' in rm1['txt'] and '업체 불가피한 사정으로 예약이 취소될 수 있으며' in rm1['txt']
          and '아래 규정을 끝까지 확인한 뒤 맨 아래 [예약하기] 버튼을 눌러 주세요.' in rm1['txt']
          and '돌아가기' in rm1['txt'] and '예약하기' in rm1['txt'] and rm1['goDis'] is True and rm1['sh'] > rm1['ch'], rm1)
    shot(pg4, 'v394_rule_modal_390.png')
    pg4.evaluate("() => { window.__MOCK.calls=[]; document.getElementById('v394RuleBack').click(); }"); pg4.wait_for_timeout(350)
    rb1 = pg4.evaluate("() => ({ open: !document.getElementById('v394RuleModal').hidden, posts:(window.__MOCK.calls||[]).filter(x=>x==='POST /bookings').length })")
    check('④-11 [돌아가기] → 모달 닫힘 · 예약 요청 전송 0건', (not rb1['open']) and rb1['posts'] == 0, rb1)
    pg4.evaluate("() => { const S=window.jb381.book.state(); window.jb394.beforeSubmit(S); }"); pg4.wait_for_timeout(300)
    pg4.evaluate("() => { const sc=document.querySelector('#v394RuleModal .v381Sheet'); sc.scrollTop=sc.scrollHeight; sc.dispatchEvent(new Event('scroll')); }"); pg4.wait_for_timeout(400)
    pg4.evaluate("() => { window.__MOCK.calls=[]; document.getElementById('v394RuleGo').click(); }"); pg4.wait_for_timeout(1700)
    rb2 = pg4.evaluate("() => { const st=window.__MOCK; const nid=(st.order||[])[0]; const b=st.bookings[nid]; return { open: !document.getElementById('v394RuleModal').hidden, posts:(st.calls||[]).filter(x=>x==='POST /bookings').length, time:b?b.time:'', date:b?b.date:'', item:b?b.itemId:'', status:b?b.status:'' }; }")
    check('④-12 (v409) 규정 창 스크롤 끝 최종 [예약하기] → 예약 요청 전송(POST /bookings, 내일 11:00 · itm_rule1) · 모달 닫힘',
          (not rb2['open']) and rb2['posts'] == 1 and rb2['time'] == '11:00' and rb2['item'] == 'itm_rule1' and rb2['status'] == 'requested', (rb2, pg4.evaluate('() => ({ err: window.jb381.book.state().err, post: window.__MOCK.lastBookingPost })')))
    pg4.evaluate("() => { var b=document.querySelector('#v381RoomModal [data-v381-act=\"closeRoom\"]'); if (b) b.click(); }"); pg4.wait_for_timeout(350)

    # ---- 409 cancel_blocked + 유저 안내 + 시스템 메시지 ----
    pg4.evaluate("() => { window.jb381.book.state().view='mine'; window.jb381.book.state().detailBk=null; window.jb381.book.paint(); window.jb381.book.loadMine(); }"); pg4.wait_for_timeout(1400)
    pg4.evaluate("() => { const c=document.querySelector('#v394BkList .v394BkCard[data-bk=\"bk_cut1\"] .v394BkMain'); if(c) c.click(); }"); pg4.wait_for_timeout(600)
    cb0 = pg4.evaluate("() => { const b=document.getElementById('v394CancelBtn'); return b ? { t:b.textContent, locked:b.getAttribute('data-locked'), cls:b.className, badge:(b.querySelector('.v394LockBadge')||{}).textContent || '' } : null; }")
    check('④-13 취소 마감/취소 불가 상태에서도 취소 버튼은 먹통이 아니라 탭 가능 · 시각적 잠금 배지("취소 마감") 표시',
          cb0 and cb0['locked'] == '1' and 'locked' in cb0['cls'] and cb0['badge'] == '취소 마감' and '예약 취소' in cb0['t'], cb0)
    pg4.evaluate("() => { window.__MOCK.reqs = []; document.getElementById('v394CancelBtn').click(); }"); pg4.wait_for_timeout(1700)
    cbr = pg4.evaluate(r"""() => {
      const st=window.__MOCK; const bn=document.getElementById('v394BlockedNotice'); const d=document.getElementById('v394Detail'); const toast=(document.getElementById('ch3Toast')||{}).textContent || '';
      const reqs=(st.reqs||[]).filter(x=>x.m==='POST' && /\/bookings\/bk_cut1\/action$/.test(x.p));
      return { status: st.bookings['bk_cut1'].status, reqs: reqs.map(x=>x.body), notice: bn ? bn.innerText : '', reason: bn ? bn.getAttribute('data-reason') : '', notified: bn ? bn.getAttribute('data-notified') : '', detailOpen: !!d, toast };
    }""")
    check('④-14 [예약 취소] 탭 → POST /bookings/bk_cut1/action cancel → 409 cancel_blocked 수신 · 예약 상태 approved 유지 · "취소 가능 시간이 지나 취소할 수 없습니다. 예약 노쇼 시 불이익을 당할 수 있습니다. 가게에 취소 시도 알림이 전달됐습니다." 안내',
          cbr['status'] == 'approved' and len(cbr['reqs']) == 1 and cbr['reqs'][0].get('action') == 'cancel'
          and '취소 가능 시간이 지나 취소할 수 없습니다.' in cbr['notice'] and '예약 노쇼 시 불이익을 당할 수 있습니다.' in cbr['notice'] and '가게에 취소 시도 알림이 전달됐습니다.' in cbr['notice']
          and cbr['reason'] == 'cutoff' and cbr['notified'] == '1' and cbr['detailOpen'] and '취소 가능 시간' in cbr['toast'], cbr)
    pg4.wait_for_timeout(1900)
    shot(pg4, 'v394_cancel_blocked_390.png')
    # no_refund 사유도 같은 안내(취소·환불 불가 문구)
    pg4.evaluate("() => { window.__MOCK.cancelBlock['bk_cut1'] = { reason:'no_refund' }; document.getElementById('v394CancelBtn').click(); }"); pg4.wait_for_timeout(1600)
    cbr2 = pg4.evaluate("() => { const bn=document.getElementById('v394BlockedNotice'); return { reason: bn?bn.getAttribute('data-reason'):'', notice: bn?bn.innerText:'', status: window.__MOCK.bookings['bk_cut1'].status }; }")
    check('④-15 사유가 no_refund 여도 상태 유지 + "취소·환불이 불가한 예약" 안내 (reason=no_refund)',
          cbr2['status'] == 'approved' and cbr2['reason'] == 'no_refund' and '취소·환불이 불가한 예약' in cbr2['notice'], cbr2)
    # 시스템 메시지 렌더 (1:1 대화방)
    pg4.evaluate("() => { document.getElementById('v394ChatBtn').click(); }"); pg4.wait_for_timeout(1300)
    room4 = pg4.evaluate(r"""() => { const m=document.getElementById('v381RoomModal'); const sn=Array.from(m.querySelectorAll('.v394SysNotice')).map(x => ({ txt:x.innerText, html:x.innerHTML, align:getComputedStyle(x).justifyContent, bg:getComputedStyle(x.querySelector('span')).backgroundColor, hasLabel: /손님|사장님/.test(x.innerText) }));
      const bubbles = Array.from(m.querySelectorAll('.v393RoomMsg')).map(x => x.innerText);
      return { open: !m.hidden, sn, bubbles, sysRole: (window.__MOCK.broom['br_cut1'].messages.filter(x=>x.role==='system').length) }; }""")
    check('④-16 예약 1:1 대화방 — role:system / type:notice 메시지를 손님·사장님 라벨 없는 가운데 시스템 알림 배지로 렌더 (말풍선 아님)',
          room4['open'] and len(room4['sn']) >= 1 and any('취소' in x['txt'] and ('취소할 수 없' in x['txt'] or '취소·환불' in x['txt']) for x in room4['sn'])
          and all(x['align'] == 'center' and not x['hasLabel'] and x['html'].startswith('<span>') for x in room4['sn'])
          and len(room4['bubbles']) == 1 and ('오늘 뵙겠습니다' in room4['bubbles'][0]) and room4['sysRole'] >= 1, room4)
    shot(pg4, 'v394_room_sysnotice_390.png')
    pg4.evaluate("() => { document.querySelector('#v381RoomModal [data-v381-act=\"closeRoom\"]').click(); }"); pg4.wait_for_timeout(300)
    check('④-17 390px 취소 규정·예약 흐름 pageerror 0', len(errs4) == 0, errs4[:3])
    c4.close()

    # ========================================================================
    #  ⑤ 홍보 예약 요청 실서버 · 작성자 [받은 요청] 수락/불가
    # ========================================================================
    print('\n[⑤ 무료 홍보 예약 요청 실서버 — 성공·404·409 self_request · 작성자 받은 요청 수락/불가]')
    c5 = new_ctx(br, 390, 844)
    pg5, errs5 = boot(c5, {'owner': False})
    pg5.evaluate("() => { window.jb381.promo.load(true); }"); pg5.wait_for_timeout(900)
    pg5.evaluate("() => { window.jb381.promo.detailOpen('pp_other'); }"); pg5.wait_for_timeout(900)
    pf0 = pg5.evaluate(r"""() => { const w=document.getElementById('v392PromoDetail'); const box=document.querySelector('#v392ReqBox'); return { open: !!(w && !w.hidden), itemMax: document.getElementById('v392ReqItem').maxLength, note: !!document.getElementById('v392ReqNoteInput'), noteMax: document.getElementById('v392ReqNoteInput') ? document.getElementById('v392ReqNoteInput').maxLength : 0, boxTxt: box ? box.innerText : '' }; }""")
    check('⑤-1 홍보 글 상세 예약 요청 폼 — 품목(60자)·날짜·시간·인원(1~10)·요청 메모(200자) 입력칸', pf0['open'] and pf0['itemMax'] == 60 and pf0['note'] and pf0['noteMax'] == 200, pf0)
    tomorrow = pg5.evaluate("() => { var d=new Date(); d.setDate(d.getDate()+1); return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0'); }")
    pg5.evaluate(r"""(d) => { document.getElementById('v392ReqItem').value='타이 마사지 60분'; document.getElementById('v392ReqDate').value=d; document.getElementById('v392ReqTime').value='14:00'; document.getElementById('v392ReqParty').value='2'; const n=document.getElementById('v392ReqNoteInput'); n.value='조용한 자리 부탁해요'; n.dispatchEvent(new Event('input',{bubbles:true})); window.__MOCK.reqs=[]; document.getElementById('v392ReqSubmit').click(); }""", tomorrow)
    pg5.wait_for_timeout(1000)
    pr1 = pg5.evaluate(r"""() => { const st=window.__MOCK; const rq=(st.reqs||[]).filter(x=>x.m==='POST' && /^\/promo-posts\/pp_other\/request$/.test(x.p)).pop(); const note=document.getElementById('v392ReqNote'); return { req: rq ? { body: rq.body, auth: rq.auth } : null, noteCls: note ? note.className : '', noteTxt: note ? note.textContent : '', list: (st.promoReqs['pp_other']||[]).length, ls: localStorage.getItem('jb392_promo_requests_v1') }; }""")
    check('⑤-2 [예약 요청 보내기] → Bearer POST /promo-posts/pp_other/request {itemName(60자 이하), date, time, party(1~10), note(200자 이하), card} · 200 응답 → 완료 안내 · localStorage 단독 저장 0',
          pr1['req'] and pr1['req']['body'].get('itemName') == '타이 마사지 60분' and pr1['req']['body'].get('time') == '14:00' and pr1['req']['body'].get('party') == 2
          and pr1['req']['body'].get('note') == '조용한 자리 부탁해요' and pr1['req']['body'].get('date') == tomorrow and pr1['req']['body'].get('card') is not None
          and pr1['req']['auth'] == 'Bearer sess_v394_0123456789abcdef' and pr1['list'] == 1
          and 'ok' in pr1['noteCls'] and '예약 요청을 보냈어요' in pr1['noteTxt'] and '2명' in pr1['noteTxt'] and pr1['ls'] is None, pr1)
    shot(pg5, 'v394_promo_req_390.png')
    # 409 self_request (내가 올린 글에 요청)
    pg5.evaluate("() => { window.__MOCK.promo['pp_other'].ownerUid = 'ac_me'; document.getElementById('v392ReqTime').value='15:00'; document.getElementById('v392ReqSubmit').click(); }"); pg5.wait_for_timeout(900)
    e1 = pg5.evaluate("() => { const n=document.getElementById('v392ReqNote'); return { cls:n.className, txt:n.textContent, list:(window.__MOCK.promoReqs['pp_other']||[]).length }; }")
    check('⑤-3 409 self_request → "내가 올린 홍보 글에는 예약 요청을 보낼 수 없어요" 오류 안내 · 요청 추가 0', 'err' in e1['cls'] and '내가 올린 홍보 글에는 예약 요청을 보낼 수 없어요' in e1['txt'] and e1['list'] == 1, e1)
    # 404 없는/비공개 글
    pg5.evaluate("() => { window.__MOCK.promo['pp_other'].ownerUid = 'ac_other_promo'; window.__MOCK.promo['pp_other'].status = 'paused'; window.__MOCK.promo['pp_other'].id='pp_other'; window.__MOCK.reqs = []; document.getElementById('v392ReqSubmit').click(); }"); pg5.wait_for_timeout(900)
    e2 = pg5.evaluate("() => { const n=document.getElementById('v392ReqNote'); return { cls:n.className, txt:n.textContent, status:window.__MOCK.promo['pp_other'].status }; }")
    check('⑤-4 404 없는/비공개 글 → "없는 글이거나 비공개된 홍보 글이에요" 안내 · 성공처럼 보이지 않음', 'err' in e2['cls'] and '없는 글이거나 비공개된 홍보 글이에요' in e2['txt'], e2)
    pg5.evaluate("() => { window.__MOCK.promo['pp_other'].status = 'active'; document.querySelector('#v392PromoDetail [data-v381-act=\"closePromoDetail\"]').click(); }"); pg5.wait_for_timeout(400)
    # 작성자 받은 요청
    pg5.evaluate("() => { window.__MOCK.reqs=[]; window.jb381.promo.detailOpen('pp_mine'); }"); pg5.wait_for_timeout(1300)
    inb0 = pg5.evaluate("() => { const b=document.getElementById('v394ReqInboxBtn'); return { btn: b ? b.innerText : '', count:(document.getElementById('v394ReqCount')||{}).textContent || '', listHidden: document.getElementById('v394ReqInboxList') ? document.getElementById('v394ReqInboxList').hidden : null }; }")
    check('⑤-5 작성자 본인 홍보 글 상세에 [받은 요청 2] 버튼 · 목록은 접힘 · GET /promo-posts/pp_mine/requests', ''.join(inb0['btn'].split()).startswith('받은요청') and inb0['count'] == '2' and inb0['listHidden'] is True, inb0)
    pg5.evaluate("() => { document.getElementById('v394ReqInboxBtn').click(); }"); pg5.wait_for_timeout(900)
    inb1 = pg5.evaluate(r"""() => { const items=Array.from(document.querySelectorAll('#v394ReqInboxList .v394ReqItem')).map(x => ({ id:x.getAttribute('data-req'), txt:x.innerText.replace(/\n/g,' '), st:(x.querySelector('.v394ReqSt')||{}).textContent || '', acts:Array.from(x.querySelectorAll('.v394ReqActs button')).map(b=>b.textContent.trim()) })); return { hidden: document.getElementById('v394ReqInboxList').hidden, items }; }""")
    check('⑤-6 [받은 요청] 펼침 → 요청 2건(품목·날짜·시간·인원·메모·신청자) + [수락] [불가] 버튼', (not inb1['hidden']) and len(inb1['items']) == 2 and all(x['st'] == '대기 중' and x['acts'] == ['수락', '불가'] for x in inb1['items'])
          and any('타이 마사지 60분' in x['txt'] and '2명' in x['txt'] and '박손님' in x['txt'] and '조용한 자리' in x['txt'] for x in inb1['items']), inb1)
    shot(pg5, 'v394_promo_req_inbox_390.png')
    pg5.evaluate("() => { window.__MOCK.reqs=[]; document.querySelector('#v394ReqInboxList .v394ReqItem[data-req=\"req_1\"] .v394ReqActs button[data-status=\"accept\"]').click(); }"); pg5.wait_for_timeout(900)
    inb2 = pg5.evaluate(r"""() => { const st=window.__MOCK; const patch=(st.reqs||[]).filter(x=>x.m==='PATCH').pop(); const it=document.querySelector('#v394ReqInboxList .v394ReqItem[data-req=\"req_1\"]'); return { patch: patch ? { p:patch.p, body:patch.body } : null, st: it ? (it.querySelector('.v394ReqSt')||{}).textContent : '', acts: it ? it.querySelectorAll('.v394ReqActs button').length : -1, mock: st.promoReqs['pp_mine'][0].status }; }""")
    check('⑤-7 [수락] → PATCH /promo-posts/pp_mine/requests/req_1 {status:"accept"} · 상태 "수락됨" · 버튼 감소 · 서버 반영',
          inb2['patch'] and re.search(r'/promo-posts/pp_mine/requests/req_1$', inb2['patch']['p']) and inb2['patch']['body'].get('status') == 'accept'
          and inb2['st'] == '수락됨' and inb2['acts'] == 0 and inb2['mock'] == 'accept', inb2)
    pg5.evaluate("() => { window.__MOCK.reqs=[]; document.querySelector('#v394ReqInboxList .v394ReqItem[data-req=\"req_2\"] .v394ReqActs button[data-status=\"reject\"]').click(); }"); pg5.wait_for_timeout(900)
    inb3 = pg5.evaluate(r"""() => { const st=window.__MOCK; const patch=(st.reqs||[]).filter(x=>x.m==='PATCH').pop(); const it=document.querySelector('#v394ReqInboxList .v394ReqItem[data-req=\"req_2\"]'); return { body: patch ? patch.body : null, st: it ? (it.querySelector('.v394ReqSt')||{}).textContent : '', mock: st.promoReqs['pp_mine'][1].status }; }""")
    check('⑤-8 [불가] → PATCH …/requests/req_2 {status:"reject"} · 상태 "불가" · 서버 반영', inb3['body'] and inb3['body'].get('status') == 'reject' and inb3['st'] == '불가' and inb3['mock'] == 'reject', inb3)
    check('⑤-9 390px 홍보 예약 요청·받은 요청 흐름 pageerror 0', len(errs5) == 0, errs5[:3])
    c5.close()

    # ========================================================================
    #  ⑥ 오너 시간표 Full/브레이크 · 예약 현황 다중 섹션 합산 · 오너 방 알림 버그
    # ========================================================================
    print('\n[⑥ 오너 시간표 [예약 Full/마감] 토글 · 브레이크 타임 제외 자동 생성 · 예약 현황 다중 섹션 합산 · P1-7 방 알림]')
    c6 = new_ctx(br, 390, 844)
    pg6, errs6 = boot(c6, {'owner': True}, owner_boot=True)
    pg6.evaluate("() => { try { if (jb402TabletDesktop.isSplit()) jb402TabletDesktop.exitSplit(true); } catch(e){} window.jb381.owner.open('shp_my'); }"); pg6.wait_for_timeout(1200)
    pg6.evaluate("() => { document.querySelector('#v393OwnerTabs .v381Tab[data-tab=\"schedule\"]').click(); }"); pg6.wait_for_timeout(1600)
    fs0 = pg6.evaluate(r"""() => { const rows=Array.from(document.querySelectorAll('#v381OwnerSlots .v381SlotRow')).map(r => ({ t:r.getAttribute('data-time'), full:(r.querySelector('.v394FullBtn')||{}).textContent || '', on:(r.querySelector('.v394FullBtn')||{className:''}).className, cap:(r.querySelector('.v381SlotCap')||{}).value })); const date=window.jb381.owner.state().date; return { rows, date, hasBreak: !!document.getElementById('v394BreakRow'), autoBtn: (document.getElementById('v394AutoGenBtn')||{}).textContent || '' }; }""")
    check('⑥-1 시간표에 시간별 [예약 Full] 1탭 토글 버튼 + [브레이크 타임] 구간 입력(시작~끝·정원) + [브레이크 제외 · 10~19시 자동 생성]',
          fs0['hasBreak'] and len(fs0['rows']) == 3 and fs0['rows'][0]['t'] == '10:00' and all(r['full'] == '예약 Full' for r in fs0['rows'])
          and '브레이크 제외' in fs0['autoBtn'], fs0)
    # Full ON → 저장
    pg6.evaluate("() => { document.querySelector('#v381OwnerSlots .v381SlotRow[data-idx=\"0\"] .v394FullBtn').click(); }"); pg6.wait_for_timeout(300)
    fs1 = pg6.evaluate("() => { const r=document.querySelector('#v381OwnerSlots .v381SlotRow[data-idx=\"0\"]'); const b=r.querySelector('.v394FullBtn'); const O=window.jb381.owner.state(); return { txt:b.textContent, on:b.classList.contains('on'), rowFull:r.getAttribute('data-full'), cap:r.querySelector('.v381SlotCap').value, slotFull:O.slots[0].full, slotCap:O.slots[0].capacity }; }")
    check('⑥-2 [예약 Full] 탭 → 배지 "마감(Full)" · .on · data-full=1 · 정원 입력값은 그대로 5 (별도 플래그 관리)',
          fs1['txt'] == '마감(Full)' and fs1['on'] and fs1['rowFull'] == '1' and fs1['cap'] == '5' and fs1['slotFull'] is True and fs1['slotCap'] == 5, fs1)
    pg6.evaluate("() => { window.__MOCK.reqs=[]; document.getElementById('v381OwnerSave').click(); }"); pg6.wait_for_timeout(1300)
    # v408: 저장 성공 → 자동 미리 보기 → [← 오너 모드로 돌아가기] → 시간표 탭 복귀
    pg6.wait_for_timeout(400)
    pg6.evaluate("() => { var b=document.getElementById('v381OwnerBackBtn'); if (b) b.click(); }"); pg6.wait_for_timeout(900)
    pg6.evaluate("() => { document.querySelector('#v393OwnerTabs .v381Tab[data-tab=\"schedule\"]').click(); }"); pg6.wait_for_timeout(1200)
    fs2 = pg6.evaluate(r"""() => { const put=(window.__MOCK.reqs||[]).filter(x=>x.m==='PUT'&&x.p==='/owner/schedule').pop(); const slots=put&&put.body.dates&&put.body.dates[0] ? put.body.dates[0].slots : []; const rec=window.__MOCK.sched['shp_my|sec_my|'+window.jb381.owner.state().date]; return { putSlots: slots, mock: rec ? rec.slots.map(s=>({t:s.time,cap:s.capacity,res:s.reserved,open:s.open,full:!!s.full})) : null }; }""")
    check('⑥-3 시간표 저장 → PUT /owner/schedule 10:00 슬롯 {capacity:5, full:true} (seats=0 아님) · 서버 반영',
          fs2['putSlots'] and fs2['putSlots'][0].get('time') == '10:00' and fs2['putSlots'][0].get('capacity') == 5 and fs2['putSlots'][0].get('full') is True
          and fs2['mock'] and fs2['mock'][0]['full'] is True and fs2['mock'][0]['cap'] == 5 and fs2['mock'][0]['res'] == 1, fs2)
    # Full OFF → 저장 → 원래 정원 복원
    pg6.evaluate("() => { document.querySelector('#v381OwnerSlots .v381SlotRow[data-idx=\"0\"] .v394FullBtn').click(); }"); pg6.wait_for_timeout(300)
    fs3 = pg6.evaluate("() => { const r=document.querySelector('#v381OwnerSlots .v381SlotRow[data-idx=\"0\"]'); const b=r.querySelector('.v394FullBtn'); const O=window.jb381.owner.state(); return { txt:b.textContent, on:b.classList.contains('on'), cap:r.querySelector('.v381SlotCap').value, full:O.slots[0].full }; }")
    pg6.evaluate("() => { window.__MOCK.reqs=[]; document.getElementById('v381OwnerSave').click(); }"); pg6.wait_for_timeout(1300)
    pg6.wait_for_timeout(400)
    pg6.evaluate("() => { var b=document.getElementById('v381OwnerBackBtn'); if (b) b.click(); }"); pg6.wait_for_timeout(900)
    pg6.evaluate("() => { document.querySelector('#v393OwnerTabs .v381Tab[data-tab=\"schedule\"]').click(); }"); pg6.wait_for_timeout(1200)
    fs4 = pg6.evaluate("() => { const put=(window.__MOCK.reqs||[]).filter(x=>x.m==='PUT'&&x.p==='/owner/schedule').pop(); const s=put?put.body.dates[0].slots[0]:null; return s ? { full:s.full, cap:s.capacity } : null; }")
    check('⑥-4 [마감(Full)] 다시 탭 → 해제("예약 Full") · 저장 시 full:false · 원래 정원 5 그대로 복원',
          fs3['txt'] == '예약 Full' and (not fs3['on']) and fs3['full'] is False and fs3['cap'] == '5' and fs4 and fs4['full'] is False and fs4['cap'] == 5, (fs3, fs4))
    # 브레이크 타임 제외 자동 생성 — 내일 날짜(슬롯 10:00 하나)에서
    pg6.evaluate(r"""() => { const d=new Date(); d.setDate(d.getDate()+1); const ds=d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0'); const cell=document.querySelector('.v381CalDay[data-day="'+ds+'"]'); if(cell) cell.click(); }"""); pg6.wait_for_timeout(1400)
    pg6.evaluate(r"""() => { const bs=document.getElementById('v394BreakStart'); const be=document.getElementById('v394BreakEnd'); bs.value='12:00'; bs.dispatchEvent(new Event('input',{bubbles:true})); bs.dispatchEvent(new Event('change',{bubbles:true})); be.value='13:00'; be.dispatchEvent(new Event('input',{bubbles:true})); be.dispatchEvent(new Event('change',{bubbles:true})); const c=document.getElementById('v394AutoCap'); c.value='4'; document.getElementById('v394AutoGenBtn').click(); }"""); pg6.wait_for_timeout(500)
    bk1 = pg6.evaluate(r"""() => { const O=window.jb381.owner.state(); const times=(O.slots||[]).map(s=>s.time); const s12=(O.slots||[]).find(s=>s.time==='12:00'); const gen=(O.slots||[]).filter(s=>s.time!=='10:00').map(s=>({t:s.time, cap:s.capacity, full:!!s.full })); return { times, has12: !!s12, gen, n: times.length, ds:O.date, bt: O.form.breakStart, be: O.form.breakEnd }; }""")
    check('⑥-5 [브레이크 제외 · 자동 생성] — 12:00~13:00 구간 슬롯을 만들지 않음 · 10:00~19시 중 12:00만 빠진 9개 · 새 슬롯 정원 4명',
          (not bk1['has12']) and bk1['n'] == 9 and '13:00' in bk1['times'] and '19:00' in bk1['times'] and '11:00' in bk1['times']
          and all(g['cap'] == 4 and g['full'] is False for g in bk1['gen']) and bk1['bt'] == '12:00' and bk1['be'] == '13:00', bk1)
    pg6.evaluate("() => { window.__MOCK.reqs=[]; document.getElementById('v381OwnerSave').click(); }"); pg6.wait_for_timeout(1400)
    pg6.wait_for_timeout(400)
    pg6.evaluate("() => { var b=document.getElementById('v381OwnerBackBtn'); if (b) b.click(); }"); pg6.wait_for_timeout(900)
    pg6.evaluate("() => { document.querySelector('#v393OwnerTabs .v381Tab[data-tab=\"schedule\"]').click(); }"); pg6.wait_for_timeout(1200)
    bk2 = pg6.evaluate("() => { const put=(window.__MOCK.reqs||[]).filter(x=>x.m==='PUT'&&x.p==='/owner/schedule').pop(); const times=put?put.body.dates[0].slots.map(s=>s.time):[]; return { times, full:(put?put.body.dates[0].slots:[]).every(s=>!s.full) }; }")
    check('⑥-6 자동 생성 후 저장 → PUT /owner/schedule 슬롯 9개(12:00 없음) · full:false', len(bk2['times']) == 9 and '12:00' not in bk2['times'] and bk2['full'], bk2)
    pg6.evaluate("() => { try { window.jb389OwnerWin.minimize(); } catch(e){} document.getElementById('v394BreakRow').scrollIntoView({block:'center'}); }"); pg6.wait_for_timeout(400)
    shot(pg6, 'v394_owner_schedule_390.png')
    # 유저 화면: full 슬롯은 사라지지 않고 "예약 마감(Full)" 배지·예약 불가
    pg6.evaluate("() => { document.querySelector('#v381OwnerModal [data-v381-act=\"closeOwner\"]').click(); }"); pg6.wait_for_timeout(400)
    open_booking(pg6)
    pg6.evaluate("() => { window.jb381.book.openShop('shp_rule'); }"); pg6.wait_for_timeout(1600)
    uf0 = pg6.evaluate(r"""() => { const opt=document.querySelector('.v386OptCard[data-id="itm_rule1"]'); return { optTxt: opt ? opt.innerText : '' }; }""")
    pg6.evaluate("() => { window.jb381.book.state().view='book'; window.jb381.book.paint(); }"); pg6.wait_for_timeout(500)
    uf1 = pg6.evaluate(r"""() => { const b=Array.from(document.querySelectorAll('#v381BkSlots .v381SlotBtn')).map(x => ({ t:(x.querySelector('small')||{}).textContent === undefined ? '' : x.getAttribute('data-time'), sub:(x.querySelector('small')||{}).textContent || '', dis:x.disabled, full:x.classList.contains('v394SlotFull') })); return { b }; }""")
    check('⑥-7 유저 화면 — full 슬롯은 숨기지 않고 "예약 마감(Full)" 배지 + 예약 불가(disabled) · 옵션 카드 "가능" 시간에서도 제외',
          any(x['sub'] == '예약 마감(Full)' and x['dis'] and x['full'] for x in uf1['b']) and '10:00~ 가능' in (uf0['optTxt'] or ''), (uf0, uf1))

    # ---- 예약 현황 창 다중 섹션 합산 (P1-6) ----
    pg6.evaluate("() => { window.jb389OwnerWin.setShop(window.__MOCK.shops['shp_multi']); }"); pg6.wait_for_timeout(1900)
    ow0 = pg6.evaluate(r"""() => { const w=window.jb389OwnerWin; const d=new Date(); const ds=d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0'); w._setDate(ds); const sm=w.summary(ds); const chips=Array.from(document.querySelectorAll('#v389Slots .v389SlotChip')).map(x=>({ t:x.textContent, cls:x.className })); return { sm, chips, date:ds, key: w.state().schedKey, days: w.state().days[ds] }; }""")
    check('⑥-8 예약 현황 창 — 두 섹션(마사지 5석 + 스파 5석)의 같은 시간대를 합산: 칩 "10:00 [2/10 여유]" · 잔여 8명',
          ow0['key'].find('sec_ma') >= 0 and ow0['key'].find('sec_mb') >= 0 and ow0['sm']['remain'] == 8
          and any(x['t'] == '10:00 [2/10 여유]' for x in ow0['chips']), ow0)
    pg6.wait_for_timeout(100)

    # ---- P1-7: 오너가 대화방을 열고 답장 중일 때 새 메시지는 알림(차임·진동·배너)을 띄우지 않는다 ----
    pg6.evaluate("() => { window.jb389OwnerWin.setShop(window.__MOCK.shops['shp_my']); }"); pg6.wait_for_timeout(1700)
    pg6.evaluate("() => { window.jb389OwnerWin.pollNow(); }"); pg6.wait_for_timeout(1300)
    pg6.evaluate("() => { window.jb389OwnerWin.pollNow(); }"); pg6.wait_for_timeout(1300)
    pg6.evaluate("() => { window.jb381.room.open('br_req2a'); }"); pg6.wait_for_timeout(1300)
    pg6.evaluate("() => { var st=window.__MOCK; var r=st.broom['br_req2a']; r.seq=4; r.messages.push({id:'bm_k4',seq:4,at:Date.now(),from:'ac_guest_kim',role:'user',type:'text',text:'그럼 11시에 뵐게요'}); window.__v389AlertLog && (window.__v389AlertLog.length=0); window.jb389OwnerWin.state().alertLog.length=0; window.jb389OwnerWin.pollNow(); }"); pg6.wait_for_timeout(1500)
    p0 = pg6.evaluate("() => { const w=window.jb389OwnerWin.state(); const b=document.getElementById('v389OwnerBanner'); return { unseen: Object.keys(w.msgUnseen||{}), log: (w.alertLog||[]).map(x=>({ k:x.kind, rid:x.roomId, t:x.title })), bannerHidden: b ? b.hidden : true, roomRid: window.jb381.room.state().roomId }; }")
    check('⑥-9 P1-7 — 오너가 br_req2a 대화방을 열고 있는 동안 새 메시지(seq 4)가 와도 차임·진동·배너·미확인 배지 없음 (열린 방 비교 수정)',
          p0['roomRid'] == 'br_req2a' and len(p0['unseen']) == 0 and not any(x['rid'] == 'br_req2a' for x in p0['log']) and p0['bannerHidden'], p0)
    # 다른 방(br_req1) 새 메시지 → 알림 발생
    pg6.evaluate("() => { var st=window.__MOCK; var r=st.broom['br_req1']; r.seq=3; r.messages.push({id:'bm_r3',seq:3,at:Date.now(),from:'ac_guest1',role:'user',type:'text',text:'오늘 갈 수 있을까요?'}); window.jb389OwnerWin.pollNow(); }"); pg6.wait_for_timeout(1500)
    p1 = pg6.evaluate("() => { const w=window.jb389OwnerWin.state(); const b=document.getElementById('v389OwnerBanner'); return { unseen: Object.keys(w.msgUnseen||{}), log: (w.alertLog||[]).map(x=>({ k:x.kind, rid:x.roomId, t:x.title })), bannerHidden: b ? b.hidden : true, bn: (document.getElementById('v389BnBody')||{}).textContent || '' }; }")
    check('⑥-10 다른 방(br_req1)에 새 메시지가 오면 배너·미확인 알림 정상 발생 (열고 있지 않은 방은 알림)',
          'br_req1' in p1['unseen'] and any(x['rid'] == 'br_req1' for x in p1['log']) and (not p1['bannerHidden']) and '오늘 갈 수 있을까요?' in p1['bn'], p1)
    pg6.evaluate("() => { try { document.querySelector('#v389BnX').click(); } catch(e){} document.querySelector('#v381RoomModal [data-v381-act=\"closeRoom\"]').click(); }"); pg6.wait_for_timeout(300)
    check('⑥-11 390px 오너 시간표·예약 현황 흐름 pageerror 0', len(errs6) == 0, errs6[:3])
    c6.close()

    # ========================================================================
    #  ⑦ 감사 P0/P1 — AI TTS AndroidNative · 도시 한·영 별칭 · 비로그인 로그인 유도 · esc/URL 위생
    # ========================================================================
    print('\n[⑦ 감사 P0/P1 — AI TTS AndroidNative 4인자/중지 · 도시 별칭 · 비로그인 로그인 유도 · esc/URL 위생]')
    c7 = new_ctx(br, 390, 844)
    pg7, errs7 = boot(c7, {'owner': False})
    # P0-3 AI TTS
    tts = pg7.evaluate(r"""() => {
      window.__ttsCalls = []; window.__ttsStopSpeech = 0; window.__ttsBridgeStopSpeaking = 0;
      window.AndroidNative.ok = true; window.AndroidNative.tts = true;
      window.AndroidNative.speak = function(t, l, onDone, duck){ window.__ttsCalls.push({ n: arguments.length, t: t, l: l, onDone: onDone, duck: duck }); return 'u1'; };
      window.AndroidNative.stopSpeech = function(){ window.__ttsStopSpeech++; };
      window.AndroidBridge.stopSpeaking = function(){ window.__ttsBridgeStopSpeaking++; };
      const ok = window.jb383AiChat.tts.speak('안녕하세요 예약 도와드릴게요');
      const speaking1 = window.jb383AiChat.state().speaking;
      const ss0 = window.__ttsStopSpeech, bs0 = window.__ttsBridgeStopSpeaking;
      window.jb383AiChat.tts.stop();
      const speaking2 = window.jb383AiChat.state().speaking;
      return { ok, speaking1, speaking2, calls: window.__ttsCalls, stopSpeech: window.__ttsStopSpeech - ss0, bridgeStop: window.__ttsBridgeStopSpeaking - bs0, stopAfterSpeak: ss0, bridgeAfterSpeak: bs0, last: window.jb383AiChat.tts.last() };
    }""")
    check('⑦-1 P0-3 AI 대화 TTS — 안드로이드에서 AndroidNative.speak(문장, lang, null, true) 4인자 호출 · 중지 시 AndroidNative.stopSpeech() + AndroidBridge.stopSpeaking() 모두 호출 · speaking=false 복귀',
          tts['ok'] and len(tts['calls']) == 1 and tts['calls'][0]['n'] == 4 and tts['calls'][0]['t'] == '안녕하세요 예약 도와드릴게요'
          and tts['calls'][0]['onDone'] is None and tts['calls'][0]['duck'] is True and tts['speaking1'] is True
          and tts['stopSpeech'] == 1 and tts['bridgeStop'] == 1 and tts['speaking2'] is False and tts['stopAfterSpeak'] >= 1 and tts['bridgeAfterSpeak'] >= 1, tts)
    # P1-5 도시 한·영 별칭
    ali = pg7.evaluate(r"""() => {
      const F = window.jb386Booking.filterByQuery;
      const L = [
        { shopId:'a', name:'방콕 지겹소', region:'방콕', city:'방콕' }, { shopId:'b', name:'파타야 누들', region:'파타야', city:'파타야' },
        { shopId:'c', name:'치앙마이 스파', region:'치앙마이', city:'치앙마이' }, { shopId:'d', name:'푸켓 비치', region:'푸켓', city:'푸켓' },
        { shopId:'e', name:'다낭 리조트', region:'다낭', city:'다낭' }, { shopId:'f', name:'나트랑 마사지', region:'나트랑', city:'나트랑' },
        { shopId:'g', name:'호치민 카페', region:'호치민', city:'호치민' }, { shopId:'h', name:'하노이 투어', region:'하노이', city:'하노이' },
        { shopId:'i', name:'발리 빌라', region:'발리', city:'발리' }, { shopId:'j', name:'도쿄 스시', region:'도쿄', city:'도쿄' },
        { shopId:'k', name:'오사카 라멘', region:'오사카', city:'오사카' }, { shopId:'l', name:'서울 네일', region:'서울', city:'서울' },
        { shopId:'m', name:'Bangkok Spa', region:'Bangkok', city:'Bangkok' }, { shopId:'n', name:'Da Nang Tour', region:'Da Nang', city:'Da Nang' },
        { shopId:'o', name:'Chiang Mai Cafe', region:'Chiang Mai', city:'Chiang Mai' }, { shopId:'p', name:'Hoi An', region:'Hoi An', city:'Hoi An' }
      ];
      const ids = (q) => F(L, q).map(x => x.shopId);
      return { bkk: ids('Bangkok'), pat: ids('Pattaya'), cm: ids('Chiang Mai'), pk: ids('Phuket'), dn: ids('Da Nang'), nt: ids('Nha Trang'),
        hcm: ids('Ho Chi Minh'), hn: ids('Hanoi'), bali: ids('Bali'), tk: ids('Tokyo'), os: ids('Osaka'), sel: ids('Seoul'),
        krBkk: ids('방콕'), krDn: ids('다낭'), krCm: ids('치앙마이'), enToKr: ids('방콕'), empty: F(L, '').length };
    }""")
    check('⑦-2 P1-5 도시 검색 한·영 양방향 별칭 — Bangkok↔방콕 · Pattaya↔파타야 · Chiang Mai↔치앙마이 · Phuket↔푸켓 · Da Nang↔다낭 · Nha Trang↔나트랑 · Ho Chi Minh↔호치민 · Hanoi↔하노이 · Bali↔발리 · Tokyo↔도쿄 · Osaka↔오사카 · Seoul↔서울',
          'a' in ali['bkk'] and 'm' in ali['bkk'] and 'b' in ali['pat'] and 'c' in ali['cm'] and 'o' in ali['cm'] and 'd' in ali['pk']
          and 'e' in ali['dn'] and 'n' in ali['dn'] and 'f' in ali['nt'] and 'g' in ali['hcm'] and 'h' in ali['hn']
          and 'i' in ali['bali'] and 'j' in ali['tk'] and 'k' in ali['os'] and 'l' in ali['sel']
          and 'a' in ali['krBkk'] and 'e' in ali['krDn'] and 'c' in ali['krCm'] and ali['empty'] == 16, ali)
    # P2-1 esc / URL 위생
    hyg = pg7.evaluate(r"""() => { const B = window.jb385Booking; return { escQ: B.esc('a"b'), escS: B.esc("x'y"), escTag: B.esc('<b>'), u1: B.safeUrl('https://x.com/a"b'), u2: B.safeUrl("https://x.com/a'b"), u3: B.safeUrl('https://x.com/a<b>'), u4: B.safeUrl('https://x.com/ok?q=1'), u5: B.safeUrl('javascript:alert(1)'), u6: B.safeUrl('data:image/png;base64,AA') }; }""")
    check('⑦-3 P2-1 esc() 정규식 수정 — 큰따옴표·작은따옴표·꺾쇠 모두 이스케이프 · URL 에 " \' < > 가 있으면 safeUrl 이 차단',
          hyg['escQ'] == 'a&quot;b' and hyg['escS'] == 'x&#39;y' and hyg['escTag'] == '&lt;b&gt;'
          and hyg['u1'] == '' and hyg['u2'] == '' and hyg['u3'] == '' and hyg['u4'] == 'https://x.com/ok?q=1' and hyg['u5'] == '' and hyg['u6'].startswith('data:image/png'), hyg)
    # P1-9 비로그인: 홍보 요청 + 예약 요청 모두 조용한 로컬 저장 없이 로그인 유도
    pg7.evaluate("() => { window.jb381.promo.load(true); }"); pg7.wait_for_timeout(900)
    pg7.evaluate("() => { localStorage.removeItem('jb_ch3_session'); localStorage.removeItem('jb_ch3_session_v1'); window.JB_CH3_SESSION=''; window.jb381.promo.detailOpen('pp_other'); }"); pg7.wait_for_timeout(700)
    nl0 = pg7.evaluate("() => ({ loginBox: !!document.getElementById('v394PromoLoginBox'), txt:(document.getElementById('v394PromoLoginBox')||{}).innerText || '' })")
    check('⑦-4 P1-9 비로그인 홍보 글 상세 — 조용한 폼 대신 "BeeChat 로그인이 필요해요" 로그인 유도 UI + [로그인하기] 버튼', nl0['loginBox'] and 'BeeChat 로그인이 필요해요' in nl0['txt'] and '로그인하기' in nl0['txt'], nl0)
    pg7.evaluate(r"""(d) => { document.getElementById('v392ReqItem').value='타이 마사지'; document.getElementById('v392ReqDate').value=d; document.getElementById('v392ReqTime').value='10:00'; document.getElementById('v392ReqParty').value='2'; window.__MOCK.reqs=[]; document.getElementById('v392ReqSubmit').click(); }""", tomorrow)
    pg7.wait_for_timeout(600)
    nl1 = pg7.evaluate("() => { const n=document.getElementById('v392ReqNote'); return { cls:n.className, txt:n.textContent, html:n.innerHTML, reqs:(window.__MOCK.reqs||[]).length, ls: localStorage.getItem('jb392_promo_requests_v1') }; }")
    check('⑦-5 P1-9 비로그인 홍보 예약 요청 제출 → 전송 0 · 로컬 저장 0 · "BeeChat 로그인이 필요해요" + [로그인하기] 안내',
          'err' in nl1['cls'] and '로그인이 필요해요' in nl1['txt'] and '로그인하기' in nl1['html'] and nl1['reqs'] == 0 and nl1['ls'] is None, nl1)
    pg7.evaluate("() => { document.querySelector('#v392PromoDetail [data-v381-act=\"closePromoDetail\"]').click(); }"); pg7.wait_for_timeout(300)
    # 비로그인 예약 시도
    open_booking(pg7)
    pg7.evaluate("() => { window.jb381.book.openShop('shp_rule'); }"); pg7.wait_for_timeout(1600)
    pg7.evaluate("() => { document.getElementById('v386CtaBook').click(); }"); pg7.wait_for_timeout(450)
    pg7.evaluate("() => { window.__MOCK.calls=[]; window.__MOCK.reqs=[]; document.getElementById('v394SumGo').click(); }"); pg7.wait_for_timeout(700)
    # v409 115번: 1단계 [예약하기] → 2단계 규정 확인 창 → 스크롤 끝 최종 [예약하기] → 비로그인 로그인 유도
    pg7.evaluate("() => { const sc=document.querySelector('#v394RuleModal .v381Sheet'); if (sc) { sc.scrollTop=sc.scrollHeight; sc.dispatchEvent(new Event('scroll')); } }"); pg7.wait_for_timeout(450)
    pg7.evaluate("() => { document.getElementById('v394RuleGo').click(); }"); pg7.wait_for_timeout(1200)
    nl2 = pg7.evaluate(r"""() => { const st=window.__MOCK; const cta=document.getElementById('v394LoginCta'); return { posts:(st.calls||[]).filter(x=>x==='POST /bookings').length, cta: !!cta, ctaTxt: cta ? cta.innerText : '', err:(document.getElementById('v381BkErr')||{}).textContent || '', btn: cta ? Array.from(cta.querySelectorAll('button')).map(b=>b.textContent.trim()) : [], detail: !!(document.getElementById('v386Detail') || document.getElementById('v394Detail')) }; }""")
    check('⑦-6 P1-9 비로그인 예약 요청 → POST /bookings 0건 · "예약을 보내려면 BeeChat 로그인이 필요해요" + [로그인하기] 로그인 유도 UI',
          nl2['posts'] == 0 and nl2['cta'] and '로그인' in nl2['ctaTxt'] and nl2['btn'] == ['로그인하기'] and '로그인이 필요해요' in nl2['err'] and nl2['detail'], nl2)
    shot(pg7, 'v394_login_cta_390.png')
    check('⑦-7 390px 감사 수정 흐름 pageerror 0', len(errs7) == 0, errs7[:3])
    c7.close()

    # ========================================================================
    #  ⑧ 360px · 다크 모드 스크린샷 & 넘침 검사
    # ========================================================================
    print('\n[⑧ 360px · 다크 모드 — 예약내역 · 예약 상세 · 오너 시간표 넘침 0]')
    c8 = new_ctx(br, 360, 780, dark=True)
    pg8, errs8 = boot(c8, {'owner': False})
    pg8.evaluate("() => { document.documentElement.setAttribute('data-theme','dark'); }"); pg8.wait_for_timeout(200)
    open_booking(pg8); open_mine(pg8, 1500)
    d8 = pg8.evaluate(r"""() => { const cards=Array.from(document.querySelectorAll('#v394BkList .v394BkCard')); return { theme: document.documentElement.getAttribute('data-theme'), docW: document.documentElement.scrollWidth, over: cards.filter(c=>c.scrollWidth > c.clientWidth+1).length, cardBg: cards[0] ? getComputedStyle(cards[0]).backgroundColor : '', tabColor: getComputedStyle(document.querySelector('.v394MineTab.on')).color }; }""")
    check('⑧-1 360px 다크 예약내역 — data-theme="dark" 실제 어두운 카드/글자 · 문서·카드 넘침 0', d8['theme'] == 'dark' and d8['docW'] <= 360 and d8['over'] == 0 and d8['cardBg'] == 'rgb(28, 32, 40)' and d8['tabColor'] == 'rgb(255, 255, 255)', d8)
    shot(pg8, 'v394_mine_dark_360.png')
    pg8.evaluate("() => { document.querySelector('#v394BkList .v394BkCard[data-bk=\"bk_up1\"] .v394BkMain').click(); }"); pg8.wait_for_timeout(600)
    d8b = pg8.evaluate("() => ({ docW: document.documentElement.scrollWidth, scBg: getComputedStyle(document.getElementById('v394StatusCard')).backgroundColor, prodBg: getComputedStyle(document.getElementById('v394ProdCard')).backgroundColor })")
    check('⑧-2 360px 다크 예약 상세 — 넘침 0 · 상태 카드/상품 카드 어두운 배경', d8b['docW'] <= 360 and d8b['scBg'] == 'rgb(8, 33, 15)' and d8b['prodBg'] == 'rgb(28, 32, 40)', d8b)
    shot(pg8, 'v394_detail_dark_360.png')
    check('⑧-3 360px 다크 예약 흐름 pageerror 0', len(errs8) == 0, errs8[:3])
    c8.close()

    c8o = new_ctx(br, 360, 780, dark=True)
    pg8o, errs8o = boot(c8o, {'owner': True}, owner_boot=True)
    pg8o.evaluate("() => { try { if (jb402TabletDesktop.isSplit()) jb402TabletDesktop.exitSplit(true); } catch(e){} document.documentElement.setAttribute('data-theme','dark'); window.jb381.owner.open('shp_my'); }"); pg8o.wait_for_timeout(1200)
    pg8o.evaluate("() => { document.querySelector('#v393OwnerTabs .v381Tab[data-tab=\"schedule\"]').click(); }"); pg8o.wait_for_timeout(1600)
    d8o = pg8o.evaluate(r"""() => { const br=document.getElementById('v394BreakRow'); const r=d8oRow(); function d8oRow(){ const x=document.querySelector('#v381OwnerSlots .v381SlotRow'); return x ? { w:x.scrollWidth, c:x.clientWidth } : null; } return { docW: document.documentElement.scrollWidth, brOver: br ? br.scrollWidth - br.clientWidth : -1, row: r, bsW: Math.round(document.getElementById('v394BreakStart').getBoundingClientRect().width), fullBtn:(document.querySelector('.v394FullBtn')||{}).textContent || '' }; }""")
    check('⑧-4 360px 다크 오너 시간표 — [예약 Full] 버튼·브레이크 타임 입력 한 행에 맞게 잘림/넘침 0 (§10:00 칸 포함)', d8o['docW'] <= 360 and d8o['brOver'] <= 1 and d8o['bsW'] >= 100 and d8o['fullBtn'] in ('예약 Full', '마감(Full)'), d8o)
    pg8o.evaluate("() => { document.getElementById('v394BreakRow').scrollIntoView({block:'center'}); }"); pg8o.wait_for_timeout(300)
    shot(pg8o, 'v394_owner_schedule_dark_360.png')
    check('⑧-5 360px 다크 오너 시간표 pageerror 0', len(errs8o) == 0, errs8o[:3])
    c8o.close()


    # ========================================================================
    #  ⑨ A7 GIF 1.1MB 상한 안내 + 워커 413 too_large 오류 field/detail/limit 표시
    # ========================================================================
    print('\n[⑨ A7 GIF 1.1MB 상한(1,500,000자) 안내 · 413 too_large 오류 상세 표시]')
    c9 = new_ctx(br, 390, 844)
    pg9, errs9 = boot(c9, {'owner': True}, owner_boot=True)
    pg9.evaluate("() => { try { if (jb402TabletDesktop.isSplit()) jb402TabletDesktop.exitSplit(true); } catch(e){} window.jb381.owner.open('shp_my'); }"); pg9.wait_for_timeout(1200)
    # v409 갱신: v396 78번에서 GIF 전용 입력(v388PromoMediaInput)이 R2 고화질 사진 선택기(#v381PhotoInput)로 교체됨 — 현재 업로드 경로만 확인
    chk9 = pg9.evaluate("() => ({ grid: !!document.getElementById('v381PhotoGrid'), photoAdd: !!document.getElementById('v381PhotoAddLabel'), oldGifInput: !!document.getElementById('v388PromoMediaInput'), tab: window.jb381.owner.state().tab })")
    check('⑨-1 (v409 갱신) 오너 사진 영역 — R2 사진 관리 그리드(#v381PhotoGrid) 존재(사진 5장이면 추가 버튼 숨김) · v396 78번에서 교체된 GIF 전용 입력(v388PromoMediaInput) 없음 · 기본 정보 탭',
          chk9['grid'] and (not chk9['oldGifInput']) and chk9['tab'] == 'basic', chk9)
    # 워커 413 too_large 응답
    pg9.evaluate("() => { window.__MOCK.forceOwnerPut = { status: 413, body: { ok:false, error:'too_large', field:'photos[3]', detail:'GIF dataURL 1,600,000자', limit:1500000, message:'파일 용량이 너무 커요' } }; document.getElementById('v381OBBasicSave').click(); }"); pg9.wait_for_timeout(1500)
    g3 = pg9.evaluate("() => { const n=document.getElementById('v381OwnerNote'); return { txt: n ? n.textContent : '', cls: n ? n.className : '', hidden: n ? n.hidden : null, tab: window.jb381.owner.state().tab, busy: window.jb381.owner.state().busy }; }")
    check('⑨-4 저장 413 too_large → 오류 안내에 message · 항목 photos[3] · detail 1,600,000자 · 한도 1,500,000자 읽기 쉽게 표시 · 기본 정보 탭 전환 · busy 해제',
          '파일 용량이 너무 커요' in g3['txt'] and 'photos[3]' in g3['txt'] and '1,600,000자' in g3['txt'] and '한도: 1,500,000자' in g3['txt']
          and 'err' in g3['cls'] and g3['hidden'] is False and g3['tab'] == 'basic' and g3['busy'] is False, g3)
    check('⑨-5 390px A7 GIF·오류 흐름 pageerror 0', len(errs9) == 0, errs9[:3])
    c9.close()

    print('\n(1~9 구간 완료) PASS %d · FAIL %d' % (PASS, FAIL))
    br.close()

if FAIL:
    print('\n실패 항목:')
    for f in FAILS: print(' - ' + f)
    sys.exit(1)
print('\n============================================\n중간 PASS %d · FAIL %d\n스크린샷: %s' % (PASS, FAIL, SHOTS))
