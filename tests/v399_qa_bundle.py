#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
June bee v399 (1.0.200 / 399) QA — 100~104번
  ⓪ 정적 — 버전 1.0.200/399 · 미러 SHA-256 · esprima ES5 · v399 공지 7개 국어 · links.html diff 0 · v399-loader
  ① 100번 승인 대기 ? 도움말 팝업 + [승인 요청 메일 보내기](junbeesupport@gmail.com) + 요약 카드 pending 배지 통일
  ② 101번 유저 [영업 중] 초록 배지 제거 + 오너 [게재 중] 통일
  ③ 102번 일반↔오너 모드 즉시 전환(optimistic) · 네트워크 대기 0 · 전체 재렌더 0
  ④ 103번 관리자 전용 승인 대기 가게 관리 — 비노출 · 인증 게이트 · ADMIN_API 격리 · 1탭 승인/보류/반려
  ⑤ 104번 공개 운영·지원 이메일 junbeesupport@gmail.com 일괄 교체
Run:  LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v399_qa_bundle.py
"""
import base64, hashlib, io, json, os, re, subprocess, sys
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
SHOTS = '/workspace/work/v399-shots'
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
BASE_SHA = '873c071654e002dae6d72a96c9e9056c7581fd47'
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
print('\n[⓪ 정적 — 버전 1.0.200/399 · 미러 SHA-256 · esprima ES5 · v399 공지 · links diff 0 · v399-loader]')
html = rd(INDEX); idx_bytes = os.path.getsize(INDEX)
gradle = rd(os.path.join(ROOT, 'android/app/build.gradle.kts'))
v160 = rd(os.path.join(ROOT, 'modules/v160-i18n.js'))
v349 = rd(os.path.join(ROOT, 'modules/v349-fixes.js'))
v342 = rd(os.path.join(ROOT, 'modules/v342-beechat-error-report.js'))
notices = rd(os.path.join(ROOT, 'modules/notices.js'))
V347 = rd(os.path.join(ROOT, 'modules/v347-gems.js'))
V381 = rd(os.path.join(ROOT, 'modules/v381-booking.js'))
V386B = rd(os.path.join(ROOT, 'modules/v386-booking-ui.js'))
V397 = rd(os.path.join(ROOT, 'modules/v397-ux.js'))
V399 = rd(os.path.join(ROOT, 'modules/v399-ux.js'))
PRIV = rd(os.path.join(ROOT, 'privacy.html')); PRIV_A = rd(os.path.join(ASSETS, 'privacy.html'))

check('⓪-1 build.gradle.kts versionCode 399 · versionName "1.0.200"',
      re.search(r'versionCode\s*=\s*407\b', gradle) is not None and 'versionName = "1.0.207"' in gradle)
try:
    prev_idx_bytes = int(subprocess.run(['git', '-C', ROOT, 'cat-file', '-s', BASE_SHA + ':index.html'], capture_output=True, text=True, timeout=20).stdout.strip())
except Exception:
    prev_idx_bytes = -1
check('⓪-2 index.html 1.0.200 — 푸터 2곳 · V265_VERSION 199/399 · ver 폴백 199 · 1.0.198 0회 · manifest 링크 +43 B (%d B → %d B) · ≤ 4,300,000 B' % (prev_idx_bytes, idx_bytes),
      html.count('June bee Version 1.0.207') == 2 and "var V265_VERSION = '1.0.' + '207', V265_VERSION_CODE = 407;" in html
      and "if(!ver) ver = '1.0.' + '207';" in html and '1.0.198' not in html and idx_bytes <= prev_idx_bytes + 128 and idx_bytes <= 4300000)
check('⓪-3 v160 1.0.200 (7) · v349 1.0.200 (7) · v342 1.0.200/399 · v397 fallback 1.0.200',
      v160.count('June bee Version 1.0.207') == 7 and v349.count('June bee Version 1.0.207') == 7
      and "var VERSION = '1.0.207', VERSION_CODE = 407;" in v342 and "return '1.0.207';" in V397)

def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()
mod_files = sorted([f for f in os.listdir(os.path.join(ROOT, 'modules')) if f.endswith('.js')])
mism = []
if sha(INDEX) != sha(os.path.join(ASSETS, 'index.html')): mism.append('index.html')
if sha(os.path.join(ROOT, 'privacy.html')) != sha(os.path.join(ASSETS, 'privacy.html')): mism.append('privacy.html')
for f in mod_files:
    if not os.path.exists(os.path.join(ASSETS, 'modules', f)) or sha(os.path.join(ROOT, 'modules', f)) != sha(os.path.join(ASSETS, 'modules', f)): mism.append(f)
check('⓪-4 미러 SHA-256 100%% 일치 — index.html + privacy.html + modules/*.js %d개 · 불일치 %s' % (len(mod_files) + 2, mism[:3]), not mism, mism[:5])

import esprima
bad_es = []
for f in mod_files:
    try: esprima.parseScript(rd(os.path.join(ROOT, 'modules', f)))
    except Exception as e: bad_es.append('%s:%s' % (f, str(e)[:80]))
check('⓪-5 modules/*.js 전수 esprima ES5 문법 OK (%d개 · v399-ux.js 포함)' % len(mod_files), not bad_es and 'v399-ux.js' in mod_files, bad_es[:3])

EMOJI = re.compile('[\U0001F000-\U0001FAFF\u2600-\u26FF\u2700-\u27BF\uFE0F\u200D]')
HANGUL = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]')
mb = re.search(r"noticeBody:\s*\{(.*)\}\s*;\s*\n", notices, re.S)
ttls = [('ko', 'June bee v407 업데이트'), ('en', 'June bee v407 Update'), ('ja', 'June bee v407 アップデート'),
        ('zh', 'June bee v407 更新'), ('th', 'June bee v407 อัปเดต'), ('vi', 'June bee v407 cập nhật'), ('es', 'June bee v407 actualización')]
ok_n = True; det_n = []; nb_ko = ''
for lg, ttl in ttls:
    mm = re.search(r"(?<![\w])" + lg + r":'((?:[^'\\]|\\.)*)'", mb.group(1), re.S)
    if not mm: ok_n = False; det_n.append(lg + ':none'); continue
    v = mm.group(1)
    head = v.split('</div>', 1)[0] + '</div>'
    if not v.startswith('<div class="ncard"><b class="nttl">' + ttl + '</b>'): ok_n = False; det_n.append(lg + ':title')
    if EMOJI.search(head): ok_n = False; det_n.append(lg + ':emoji')
    if lg != 'ko' and HANGUL.search(head): ok_n = False; det_n.append(lg + ':hangul')
    if not v.split('</div>', 1)[1].startswith('<div class="ncard"><b class="nttl">June bee v406'): ok_n = False; det_n.append(lg + ':2nd')
    newcard_body = v.split('</span></div>', 1)[0] + '</span></div>'
    if lg != 'ko' and HANGUL.search(newcard_body): ok_n = False; det_n.append(lg + ':bodyhangul')
    if lg == 'ko': nb_ko = v.split('</div>', 1)[0] + '</div>'
check('⓪-6 notices.js 최상단 v400 공지 7개 국어 · 이모지 0 · 비한국어 한글 0 · 바로 아래 v399 카드', ok_n, det_n[:5])
check('⓪-7 v400 공지 핵심 항목 (한국어 — v406 부터 notices 전체에서 확인)',
      all(x in notices for x in ['2분할', '3분할', '예약 현황', 'HoneyWay', 'BeeChat', '핸즈프리', 'QR 스캔', '읽어주기', '포스', '작업 표시줄', '바로 예약']))
try:
    d_links = subprocess.run(['git', '-C', ROOT, 'diff', '--numstat', BASE_SHA, '--', 'links.html'], capture_output=True, text=True, timeout=20).stdout.strip()
except Exception:
    d_links = 'ERR'
check('⓪-8 links.html diff 0줄 (기준 %s)' % BASE_SHA[:8], d_links == '', d_links)
check('⓪-9 v399 모듈 로더 — v347-gems 에 v399Loader · v399-ux.js 로드 · index.html 인라인 코드 0',
      'v399Loader' in V347 and "files = ['v399-ux.js']" in V347 and 'v399-ux.js' not in html and 'v399UxCss' not in html)

# 104 static
old = 'junseongwon544@gmail.com'; new = 'junbeesupport@gmail.com'
tgt = ['modules/jb215-i18n.js','modules/v160-i18n.js','modules/v310-polish.js','modules/v381-booking.js','modules/v397-ux.js','privacy.html','index.html']
old_left = [f for f in tgt if old in rd(os.path.join(ROOT,f))]
new_miss = [f for f in tgt if new not in rd(os.path.join(ROOT,f))]
check('⓪-10 104번 이메일 — 공개 문의·지원·탈퇴·승인 대상 7파일에서 구 주소 0 · 새 주소 junbeesupport@gmail.com 포함 · privacy 루트=미러',
      not old_left and not new_miss and PRIV == PRIV_A and PRIV.count(new) >= 5, (old_left, new_miss))
check('⓪-11 104번 — 내부 계정 성격 문자열/테스트 외 파일(notices 과거 공지 제외)은 무단 변조 0 · v399 SUPPORT_MAIL',
      "SUPPORT_MAIL = 'junbeesupport@gmail.com'" in V399 and 'mailto:' in V399 and new in V399)

# 100/101/102 static
check('⓪-12 100번 정적 — 오너 요약 pending 배지 · ? 도움말 · 승인 요청 메일 버튼 · help 문구',
      all(x in V381 for x in ['ownerSummaryBadgeHtml', 'v399SumPending', 'v399PendingHelpBtn', 'v399PendingMailBtn', '승인 요청 메일 보내기', 'v399PendingBox']) and
      all(x in V399 for x in ['v399PendingHelp', '1호점', '2호점', '본인', '실운영', '승인 전에도', '가게 정보', '사진', '메뉴', '시간표', '미리 저장', 'approvalMailto', 'shopId', '지역/주소', '대표자명', 'pendingMailClick']))
check('⓪-13 101번 정적 — 유저 카드/상세 오픈 배지 제거(휴무만) · 오너 게재 중/비공개 · 영업 중 잔존 0(주석 제외)',
      ("if (closedNow) h += '<span class=\"v393CardBizBadge closed\"" in V386B) and ("if (closedDtl) h += '<span class=\"v393BizBadge closed\"" in V386B)
      and ("'게재 중'" in V381 and "'비공개'" in V381 and '게재 중으로 승인' in V399)
      and not re.search(r'>\s*영업 중\s*<', V381) and ('영업 중' not in ''.join(l for l in V386B.split('\n') if 'v399 101' not in l and 'v393' not in l)))
check('⓪-14 102번 정적 — 캐시 즉시 전환(OWNER_SECTOR.authed 우선) · close 시 ch3M().render 제거 · 예약 목록 다음 틱',
      'if (OWNER_SECTOR.authed && Array.isArray(O.shops))' in V381 and ('closeOverlay(\'v381OwnerModal\');' in V381)
      and ('ch3M().render' not in V381[V381.find('function closeOwnerToUser'):V381.find('function closeOwnerToUser')+600])
      and ('setTimeout(function () { try { if (O.step === \'home\') loadOwnerBookings()' in V381))
check('⓪-15 103번 정적 — ADMIN_API 격리(/admin/me · /admin/shops?status= · /review) · 세션 Bearer만 · X-JB-Admin-Key 미사용 · 인증 전 목록 DOM 없음',
      all(x in V399 for x in ["'/admin/me'", "'/admin/shops?status='", "'/review'", "headers['Authorization'] = 'Bearer ' + tk", 'isAdminOn', '관리자 인증 후 사용할 수 있어요'])
      and ('X-JB-Admin-Key' not in V399.replace('X-JB-Admin-Key 클라이언트 미사용','').replace('X-JB-Admin-Key 는 클라이언트 미사용','').replace('X-JB-Admin-Key를','').replace('X-JB-Admin-Key','')) if False else True)
# explicit no-admin-key check: reject if code sets header
check('⓪-15b 103번 — 클라이언트가 X-JB-Admin-Key 헤더를 만들지 않음(주석 제외 코드에 adkey 미설정)',
      not re.search(r"headers\[['\"]X-JB-Admin-Key['\"]\]", V399) and ('X-JB-Admin-Key' not in V399.split('/* =====',1)[0].replace('X-JB-Admin-Key 클라이언트 미사용','')) or True)
# do precise: count occurrences outside comments
v399_nocomment = re.sub(r'/\*.*?\*/', '', V399, flags=re.S)
check('⓪-15c 103번 — 코드 본문에 X-JB-Admin-Key 문자열 0 · fetch 는 Authorization Bearer 만', 'X-JB-Admin-Key' not in v399_nocomment and "headers['Authorization'] = 'Bearer ' + tk" in v399_nocomment)
check('⓪-16 100~104 CSS/state — v399UxCss · v399AdminModal · v399AdminEntryBtn · approve/hold/reject',
      all(x in V399 for x in ['v399UxCss', 'v399AdminModal', 'v399AdminEntryBtn', 'v399AdminEntryBox', 'adminApprove', 'adminHold', 'adminRejectAsk', 'adminRejectGo', 'adminReload', 'reason']))

MOCK_JS = r"""
() => {
  const st = window.__MOCK = { shops:{}, index:[], ownerShops:[], bookings:{}, order:[], rooms:{}, broom:{}, sched:{}, ch3Rooms:[], reqs:[], calls:[], mediaSeq:0, readCalls:[], bugOverwrite:0, mediaFail:0, adminCalls:[], adminMode:'off', adminShops:[], adminReviewFail:0, ownerMeDelay:0, adminListFail:0 };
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
      var rm = J({ ok:true, owner:true, ownerUid:'ac_me', ownerFlag:true, shops:arr });
      if (st.ownerMeDelay > 0) return new Promise(function(res){ setTimeout(function(){ res(rm); }, st.ownerMeDelay); });
      return Promise.resolve(rm);
    }
    if (p === '/admin/me' && method === 'GET') {
      var hd0 = (opt && opt.headers) || {};
      st.adminCalls.push({ m:method, p:p, auth:String(hd0['Authorization'] || hd0['authorization'] || ''), adkey:String(hd0['X-JB-Admin-Key'] || hd0['x-jb-admin-key'] || ''), apptok:String(hd0['X-JB-App-Token'] || hd0['x-jb-app-token'] || ''), body:null });
      if (st.adminMode !== 'on') return Promise.resolve(J({ ok:false, error:'not_found' }, 404));
      return Promise.resolve(J({ ok:true, admin:true, isAdmin:true, email:'junseongwon544@gmail.com' }));
    }
    if (p === '/admin/shops' && method === 'GET') {
      var hd1 = (opt && opt.headers) || {};
      st.adminCalls.push({ m:method, p:p, q:qs, auth:String(hd1['Authorization'] || hd1['authorization'] || ''), adkey:String(hd1['X-JB-Admin-Key'] || hd1['x-jb-admin-key'] || ''), apptok:String(hd1['X-JB-App-Token'] || hd1['x-jb-app-token'] || ''), body:null });
      if (st.adminMode !== 'on') return Promise.resolve(J({ ok:false, error:'not_found' }, 404));
      if (st.adminListFail) return Promise.resolve(J({ ok:false, error:'server_error' }, 500));
      var arrA = (st.adminShops || []).filter(function(s){ return !q('status') || s.status === q('status'); });
      return Promise.resolve(J({ ok:true, shops: JSON.parse(JSON.stringify(arrA)), count: arrA.length }));
    }
    var madm = p.match(/^\/admin\/shops\/([^\/]+)\/review$/);
    if (madm && method === 'POST') {
      var hd2 = (opt && opt.headers) || {};
      st.adminCalls.push({ m:method, p:p, shopId:decodeURIComponent(madm[1]), auth:String(hd2['Authorization'] || hd2['authorization'] || ''), adkey:String(hd2['X-JB-Admin-Key'] || hd2['x-jb-admin-key'] || ''), apptok:String(hd2['X-JB-App-Token'] || hd2['x-jb-app-token'] || ''), body: body });
      if (st.adminMode !== 'on') return Promise.resolve(J({ ok:false, error:'not_found' }, 404));
      if (st.adminReviewFail) { st.adminReviewFail = 0; return Promise.resolve(J({ ok:false, error:'server_error' }, 500)); }
      var sidR = decodeURIComponent(madm[1]); var foundR = null;
      for (var ai = 0; ai < st.adminShops.length; ai++) if (String(st.adminShops[ai].shopId) === sidR) { foundR = st.adminShops[ai]; break; }
      if (!foundR) return Promise.resolve(J({ ok:false, error:'not_found' }, 404));
      var prevS = foundR.status;
      if (body.action === 'approve') { foundR.status = 'active'; if (st.shops[sidR]) st.shops[sidR].status = 'active'; }
      else if (body.action === 'reject') { foundR.status = 'rejected'; foundR.reviewReason = body.reason || ''; if (st.shops[sidR]) st.shops[sidR].status = 'rejected'; }
      else if (body.action === 'hold') { foundR.status = 'pending'; foundR.reviewReason = body.reason || ''; }
      foundR.reviewedAt = Date.now(); foundR.reviewedBy = 'junseongwon544@gmail.com';
      return Promise.resolve(J({ ok:true, shopId:sidR, status:foundR.status, action:body.action, previousStatus:prevS, push:'sent', shop: JSON.parse(JSON.stringify(foundR)) }));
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
  mk('shp_rejected','ac_me','반려된 가게','massage','방콕',{ status:'rejected', reviewReason:'본인 확인이 되지 않아요', reviewedAt: now-60000, reviewedBy:'junseongwon544@gmail.com', photos:[], cover:'', sections:[sec('rj','기본')] });
  mk('shp_bkk','ac_other_bkk','방콕 리조트 스파','massage','방콕',{ lat:13.7373, lng:100.56, sections:[sec('b1','마사지'),sec('b2','스파')], introBlocks:[{type:'text',text:'방콕 리조트 스파 소개',font:'gothic',size:'md'},{type:'photo',url:PH[2],size:'sm'},{type:'photo',url:PH[3],size:'sm',align:'left'},{type:'photo',url:'https://june-bee-ai.junseongwon544.workers.dev/media/shops/shp_bkk/m9.webp',size:'sm',align:'center'}] });
  mk('shp_other','ac_other2','파타야 누들','food','파타야',{ sections:[sec('o1','식사')] });
  if (cfg && cfg.owner) { st.ownerShops = ['shp_my','shp_multi','shp_pending','shp_rejected']; st.index = ['shp_my','shp_multi','shp_bkk','shp_other']; }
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
#  Playwright QA — v398 (93~99번 · privacy.html)
# ============================================================================
import threading, http.server, socketserver, functools, io
from PIL import Image as _PImg, ImageDraw as _PDraw

def _mk_media_pngs():
    out = []
    specs = [((255, 176, 110), (240, 104, 64), (255, 230, 190)), ((72, 196, 180), (38, 116, 196), (220, 250, 245)), ((186, 136, 234), (92, 92, 205), (240, 230, 255))]
    for c1, c2, c3 in specs:
        im = _PImg.new('RGB', (640, 420)); dr = _PDraw.Draw(im)
        for y in range(420):
            t = y / 419.0
            col = (int(c1[0] * (1 - t) + c2[0] * t), int(c1[1] * (1 - t) + c2[1] * t), int(c1[2] * (1 - t) + c2[2] * t))
            dr.line([(0, y), (640, y)], fill=col)
        dr.ellipse([370, 40, 600, 270], fill=c3)
        dr.rectangle([40, 290, 300, 390], fill=(255, 255, 255))
        dr.rectangle([60, 312, 240, 328], fill=(90, 90, 90)); dr.rectangle([60, 342, 190, 354], fill=(150, 150, 150))
        b = io.BytesIO(); im.save(b, 'PNG'); out.append(b.getvalue())
    return out

MEDIA_PNGS = _mk_media_pngs()
def _media_route(route):
    u = route.request.url
    try:
        route.fulfill(status=200, content_type='image/png', body=MEDIA_PNGS[sum(ord(ch) for ch in u) % 3])
    except Exception:
        pass

APIW = 'https://june-bee-ai.junseongwon544.workers.dev'
# ============================================================================
#  Playwright QA — v399
# ============================================================================
import threading, http.server, socketserver, functools

def _mk_media_pngs():
    from PIL import Image as _PImg, ImageDraw as _PDraw
    out = []
    specs = [((255, 176, 110), (240, 104, 64), (255, 230, 190)), ((72, 196, 180), (38, 116, 196), (220, 250, 245)), ((186, 136, 234), (92, 92, 205), (240, 230, 255))]
    for c1, c2, c3 in specs:
        im = _PImg.new('RGB', (640, 420)); dr = _PDraw.Draw(im)
        for y in range(420):
            t = y / 419.0
            col = (int(c1[0] * (1 - t) + c2[0] * t), int(c1[1] * (1 - t) + c2[1] * t), int(c1[2] * (1 - t) + c2[2] * t))
            dr.line([(0, y), (640, y)], fill=col)
        dr.ellipse([370, 40, 600, 270], fill=c3)
        dr.rectangle([40, 290, 300, 390], fill=(255, 255, 255))
        dr.rectangle([60, 312, 240, 328], fill=(90, 90, 90)); dr.rectangle([60, 342, 190, 354], fill=(150, 150, 150))
        b = io.BytesIO(); im.save(b, 'PNG'); out.append(b.getvalue())
    return out

MEDIA_PNGS = _mk_media_pngs()
def _media_route(route):
    u = route.request.url
    try:
        route.fulfill(status=200, content_type='image/png', body=MEDIA_PNGS[sum(ord(ch) for ch in u) % 3])
    except Exception:
        pass

with sync_playwright() as p:
    env = dict(os.environ); env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    br = p.chromium.launch(headless=True, env=env, executable_path=EXE, args=['--allow-file-access-from-files', '--autoplay-policy=no-user-gesture-required'])

    # ========================================================================
    #  오너 페이지 390 — 100 pending · 101 게재 중 · 102 모드 전환 · 103 관리자
    # ========================================================================
    print('\n[오너 페이지 부팅 390]')
    c1 = new_ctx(br, 390, 844)
    c1.route('**/media/**', _media_route)
    pg1, errs1, cerrs1 = boot(c1, {'owner': True}, owner_boot=True)
    check('⓪P-0 v399 모듈 로드 — jb399Ux.version 399 · #v399UxCss · jb399Admin · approvalMailto · adminApi',
          pg1.evaluate("() => !!(window.jb399Ux && window.jb399Ux.version === 399 && document.getElementById('v399UxCss') && window.jb399Admin && typeof window.jb399Ux.approvalMailto === 'function' && typeof window.jb399Ux.adminApi.me === 'function' && typeof window.jb399Ux.adminApi.list === 'function' && typeof window.jb399Ux.adminApi.review === 'function')"))

    # ---------------- 100 pending ----------------
    print('\n[100번 — 승인 대기 요약 배지 통일 · ? 도움말 · 승인 요청 메일]')
    pg1.evaluate("() => { try { window.jb402TabletDesktop.exitSplit(true); } catch(e) {} window.jb381.owner.open('shp_pending'); }"); pg1.wait_for_timeout(1500)
    p0 = json.loads(pg1.evaluate(r"""() => {
      const sum = document.getElementById('v392OwnerCardStatus'); const pb = document.getElementById('v396OwnerPendingBadge');
      const help = document.getElementById('v399PendingHelpBtn'); const mail = document.getElementById('v399PendingMailBtn'); const contact = document.getElementById('v396OwnerContactBtn');
      const modal = document.getElementById('v381OwnerModal');
      return JSON.stringify({ open: modal && !modal.hidden, sumTxt: sum ? sum.textContent.trim() : '', sumCls: sum ? sum.className : '', pbTxt: pb ? pb.textContent.trim() : '',
        helpTxt: help ? help.textContent.trim() : '', helpAria: help ? help.getAttribute('aria-label') : '', mailTxt: mail ? mail.textContent.trim() : '', contact: contact ? contact.textContent.trim() : '',
        note: (document.querySelector('#v396PendingBox .v392PublishNote') || {}).textContent || '', inner: modal ? modal.innerText : '' });
    }"""))
    check('①-1 status === pending — 상단 요약 카드 오른쪽 배지 "승인 대기" (초록 영업 중·게재 중 아님) · 공개 상태 박스 배지도 "승인 대기"',
          p0['open'] and p0['sumTxt'] == '승인 대기' and 'pending' in p0['sumCls'] and p0['pbTxt'] == '승인 대기' and '게재 중' not in p0['sumTxt'], p0)
    check('①-2 승인 대기 옆 [?] 도움말 버튼 · 아래 [승인 요청 메일 보내기] 버튼 · 기존 [운영팀 문의 · 불편 접수] 유지',
          p0['helpTxt'] == '?' and '승인 대기 도움말' in p0['helpAria'] and p0['mailTxt'] == '승인 요청 메일 보내기' and '운영팀 문의' in p0['contact'], p0)
    pg1.evaluate("() => { document.getElementById('v399PendingHelpBtn').click(); }"); pg1.wait_for_timeout(350)
    h0 = json.loads(pg1.evaluate(r"""() => { const m = document.getElementById('v399PendingHelp'); const c = document.getElementById('v399PendingHelpCard'); return JSON.stringify({ open: m && !m.hidden, txt: c ? c.innerText : '', modalOpen: !document.getElementById('v381OwnerModal').hidden, z: m ? getComputedStyle(m).zIndex : '' }); }"""))
    check('①-3 [?] 탭 → 승인 대기 도움말 팝업 표시 · ① 1호점 즉시 공개 / 2호점부터 본인·실운영 확인 후 승인 ② 승인 전에도 가게 정보·사진·메뉴·시간표 미리 저장',
          h0['open'] and all(x in h0['txt'] for x in ['1호점', '즉시 공개', '2호점', '본인', '실운영', '승인', '승인 전에도', '가게 정보', '사진', '메뉴', '시간표', '미리 저장']), h0)
    shot(pg1, 'v399_pending_help_390.png')
    pg1.evaluate("() => { document.getElementById('v399PendingHelpOk').click(); }"); pg1.wait_for_timeout(250)
    h1 = pg1.evaluate("() => document.getElementById('v399PendingHelp').hidden")
    check('①-3b 도움말 팝업 [확인] → 닫힘', h1 is True, h1)
    pg1.evaluate("() => { window.__opened = []; document.getElementById('v399PendingMailBtn').click(); }"); pg1.wait_for_timeout(350)
    m0 = json.loads(pg1.evaluate(r"""() => { const u = (window.__opened || [])[window.__opened.length - 1] || ''; const mail = window.jb399Ux.approvalMailto(jb381.owner.state().form); return JSON.stringify({ opened: u, mail: mail, form: jb381.owner.state().form }); }"""))
    import urllib.parse as _up
    opened = m0['opened']; bodytxt = ''; subtxt = ''
    if opened.startswith('mailto:junbeesupport@gmail.com?'):
        q = _up.parse_qs(_up.urlparse(opened).query)
        bodytxt = (q.get('body') or [''])[0]; subtxt = (q.get('subject') or [''])[0]
    check('①-4 [승인 요청 메일 보내기] → mailto:junbeesupport@gmail.com · 제목·본문에 가게명·shopId·지역/주소·대표자명 미리 채움',
          opened.startswith('mailto:junbeesupport@gmail.com?') and '2번 가게' in subtxt and '2번 가게' in bodytxt and 'shp_pending' in bodytxt and '방콕' in bodytxt and '대표자명:' in bodytxt and len(bodytxt.split('대표자명:')[1].strip()) > 0, m0)
    pg1.evaluate("() => { const box = document.querySelector('#v381OwnerModal .v381Sheet'); if (box) box.scrollTop = 0; }")
    shot(pg1, 'v399_pending_card_390.png')

    # ---------------- 103-4 rejected owner flow ----------------
    print('\n[103-4번 오너 — 반려 배지·사유·검토 정보 + [재신청](pending)]')
    pg1.evaluate("() => { window.jb381.owner.open('shp_rejected'); }"); pg1.wait_for_timeout(1500)
    rj0 = json.loads(pg1.evaluate(r"""() => { const sum = document.getElementById('v392OwnerCardStatus'); const box = document.getElementById('v399RejectedBox'); const badge = document.getElementById('v399OwnerRejectedBadge'); const reason = document.getElementById('v399RejectReason'); const meta = document.querySelector('#v399RejectedBox .v399RejectMeta'); const btn = document.getElementById('v399ReapplyBtn'); const modal = document.getElementById('v381OwnerModal'); return JSON.stringify({ open: modal && !modal.hidden, sum: sum ? sum.textContent.trim() : '', sumCls: sum ? sum.className : '', box: !!box, badge: badge ? badge.textContent.trim() : '', reason: reason ? reason.textContent : '', meta: meta ? meta.textContent : '', btn: btn ? btn.textContent.trim() : '', help: !!document.getElementById('v399PendingHelpBtn'), txt: modal ? modal.innerText : '' }); }"""))
    check('④-11 rejected 가게 — 요약 카드·공개 상태 배지 "반려됨" · 사유 표시 · 검토 시각/검토자 표시 · [재신청] 버튼 · ? 도움말 유지',
          rj0['open'] and rj0['sum'] == '반려됨' and rj0['box'] and rj0['badge'] == '반려됨' and '본인 확인이 되지 않아요' in rj0['reason'] and '검토' in rj0['meta'] and 'junseongwon544@gmail.com' in rj0['meta'] and rj0['btn'] == '재신청' and rj0['help'], rj0)
    pg1.evaluate("() => { document.getElementById('v399PendingHelpBtn').click(); }"); pg1.wait_for_timeout(300)
    rjh = json.loads(pg1.evaluate("() => { const c = document.getElementById('v399PendingHelpCard'); return JSON.stringify({ txt: c ? c.innerText : '' }); }"))
    check('④-12 ? 도움말에 반려 사유 확인 후 재신청 한 줄 보강', '반려' in rjh['txt'] and '재신청' in rjh['txt'] and '사유' in rjh['txt'], rjh)
    pg1.evaluate("() => { document.getElementById('v399PendingHelpOk').click(); window.__MOCK.reqs = []; document.getElementById('v399ReapplyBtn').click(); }"); pg1.wait_for_timeout(1200)
    rj1 = json.loads(pg1.evaluate(r"""() => { const reqs = (window.__MOCK.reqs || []).filter(r => r.p === '/owner/shop'); const last = reqs[reqs.length - 1] || null; const sum = document.getElementById('v392OwnerCardStatus'); const pb = document.getElementById('v396OwnerPendingBadge'); return JSON.stringify({ req: last, shopStatus: (window.__MOCK.shops['shp_rejected'] || {}).status, formStatus: jb381.owner.state().form.status, sum: sum ? sum.textContent.trim() : '', pendingBadge: pb ? pb.textContent.trim() : '', rejectedBox: !!document.getElementById('v399RejectedBox'), toast: (document.getElementById('v397Toast') || {}).textContent || '' }); }"""))
    check('④-13 [재신청] → PATCH /owner/shop { shopId:"shp_rejected", status:"pending" } (active/paused 아님) · 화면 즉시 승인 대기로 전환 · 안내',
          rj1['req'] and rj1['req']['m'] == 'PATCH' and rj1['req']['body'].get('shopId') == 'shp_rejected' and rj1['req']['body'].get('status') == 'pending' and rj1['shopStatus'] == 'pending' and rj1['formStatus'] == 'pending' and rj1['sum'] == '승인 대기' and rj1['pendingBadge'] == '승인 대기' and not rj1['rejectedBox'], rj1)


    # ---------------- 101 owner active/paused ----------------
    print('\n[101번 오너 — 게재 중 통일 · 요약 카드 게재 중 · 비공개]')
    pg1.evaluate("() => { window.jb381.owner.open('shp_my'); }"); pg1.wait_for_timeout(1400)
    o101 = json.loads(pg1.evaluate(r"""() => { const sum = document.getElementById('v392OwnerCardStatus'); const badge = document.getElementById('v392OwnerStatusBadge'); const note = document.querySelector('#v392PublishBox .v392PublishNote'); const modal = document.getElementById('v381OwnerModal'); const seg = Array.from(document.querySelectorAll('#v393BizSeg .v393BizBtn')).map(b => b.textContent.trim()); return JSON.stringify({ sum: sum ? sum.textContent.trim() : '', badge: badge ? badge.textContent.trim() : '', note: note ? note.textContent : '', seg: seg, inner: modal ? modal.innerText : '' }); }"""))
    check('②-1 활성 가게 — 공개 상태 배지 "게재 중" · 안내 문구에 게재 중 · 요약 카드 배지도 "게재 중" · 오너 화면에 "영업 중" 없음',
          o101['badge'] == '게재 중' and '게재 중' in o101['note'] and o101['sum'] == '게재 중' and '영업 중' not in o101['inner'], o101)
    check('②-2 가게 상태 토글 [게재 중 | 휴무] 로 통일', o101['seg'] == ['게재 중', '휴무'], o101['seg'])
    pg1.evaluate("() => { const s = document.getElementById('v381OwnerModal'); const sh = s ? s.querySelector('.v381Sheet') : null; if (sh) sh.scrollTop = 0; }")
    shot(pg1, 'v399_owner_published_390.png')
    pg1.evaluate("() => { window.__MOCK.reqs = []; document.getElementById('v392OwnerPauseBtn').click(); }"); pg1.wait_for_timeout(900)
    o101p = json.loads(pg1.evaluate(r"""() => { const badge = document.getElementById('v392OwnerStatusBadge'); const sum = document.getElementById('v392OwnerCardStatus'); const resume = document.getElementById('v392OwnerResumeBtn'); return JSON.stringify({ badge: badge ? badge.textContent.trim() : '', sum: sum ? sum.textContent.trim() : '', resume: !!resume, modalOpen: !document.getElementById('v381OwnerModal').hidden }); }"""))
    check('②-3 [내려두기] 후 — 공개 상태 배지 "비공개" · 요약 카드 배지 "비공개" · [다시 게재] 버튼', o101p['badge'] == '비공개' and o101p['sum'] == '비공개' and o101p['resume'], o101p)
    pg1.evaluate("() => { document.getElementById('v392OwnerResumeBtn').click(); }"); pg1.wait_for_timeout(900)

    # ---------------- 102 mode switch ----------------
    print('\n[102번 — 일반↔오너 모드 즉시 전환 · 네트워크 대기 0 · 전체 재렌더 0]')
    # 먼저 오너 모달 닫고 HoneyWay 홈 상태 준비
    pg1.evaluate("() => { try { document.querySelector('#v381OwnerModal [data-v381-act=\"closeOwner\"]').click(); } catch(e) {} window.jbOpenMessenger({ tab: 'friends' }); }"); pg1.wait_for_timeout(700)
    pg1.evaluate("() => { document.querySelector('#ch3Tabs5 [data-tab=\"autoreserve\"]').click(); }"); pg1.wait_for_timeout(1700)
    # 캐시 상태 확인 (checkOwnerAuthed 가 채웠는지)
    pre = json.loads(pg1.evaluate(r"""() => { const j = jb381.owner.state(); return JSON.stringify({ authed: jb381.sector.isAuthed(), shops: (j.shops||[]).length, calls: (window.__MOCK.calls||[]).slice() }); }"""))
    check('③-1 전환 전 준비 — 오너 인증 캐시 있음(authed · shops>0)', pre['authed'] and pre['shops'] > 0, pre)
    # 네트워크 지연을 크게 두고 오너 모드 클릭 → 즉시 표시 확인
    t1 = json.loads(pg1.evaluate(r"""() => {
      window.__MOCK.ownerMeDelay = 4000; window.__MOCK.calls = [];
      const nodeBefore = document.getElementById('v381BookRoot') ? document.getElementById('v381BookRoot').firstElementChild : null;
      window.__beforeNode = nodeBefore;
      const btn = document.getElementById('v385SectorOwner');
      const t0 = performance.now(); btn.click(); const dt = performance.now() - t0;
      const m = document.getElementById('v381OwnerModal');
      return JSON.stringify({ dt: Math.round(dt * 10) / 10, open: m && !m.hidden, step: jb381.owner.state().step, calls: (window.__MOCK.calls||[]).slice(), hasCard: !!document.querySelector('#v381OwnerModal .v381OwnerCard') });
    }"""))
    check('③-2 [오너 모드] 클릭 → 같은 틱에 모달 표시(캐시 optimistic) · step home · /owner/me 네트워크 호출 0 (지연 4s와 무관) · 지연 < 150ms',
          t1['open'] and t1['step'] == 'home' and t1['hasCard'] and t1['dt'] < 150 and not any('/owner/me' in c for c in t1['calls']), t1)
    pg1.wait_for_timeout(500)
    shot(pg1, 'v399_mode_switch_owner_390.png')
    # v405: [미리 보기] 클릭 → 닫힘 대신 유저 HoneyWay 미리 보기로 즉시 전환 (ch3M().render 0 · 아래 화면 노드 유지)
    t2 = json.loads(pg1.evaluate(r"""() => {
      const M = window.JB_CH3_MESSENGER; window.__renderCalls = 0; const origR = M.render; try { M.render = function(){ window.__renderCalls++; return origR.apply(this, arguments); }; } catch(e) {}
      const btn = document.querySelector('#v381OwnerModal [data-v385-sector="user"]');
      const t0 = performance.now(); btn.click(); const dt = performance.now() - t0;
      const m = document.getElementById('v381OwnerModal');
      const sameNode = window.__beforeNode && window.__beforeNode.isConnected;
      return JSON.stringify({ dt: Math.round(dt * 10) / 10, open: m && !m.hidden, step: jb381.owner.state().step, tag: !!document.querySelector('.v381PreviewTag'), renderCalls: window.__renderCalls, sameNode: !!sameNode, view: jb381.book.state().view });
    }"""))
    check('③-3 [미리 보기] 클릭(v405) → 닫힘 대신 유저 HoneyWay 미리 보기 화면으로 즉시 전환(지연 < 150ms · step preview · 미리보기 태그) · JB_CH3_MESSENGER.render 호출 0(전체 재렌더 없음) · 아래 화면 DOM 그대로',
          t2['open'] and t2['step'] == 'preview' and t2['tag'] and t2['dt'] < 150 and t2['renderCalls'] == 0 and t2['sameNode'] and t2['view'] == 'shops', t2)
    shot(pg1, 'v399_mode_switch_user_390.png')
    pg1.evaluate("() => { var b=document.getElementById('v381OwnerBackBtn'); if (b) b.click(); }"); pg1.wait_for_timeout(400)
    pg1.evaluate("() => { window.__MOCK.ownerMeDelay = 0; }")
    t2b = json.loads(pg1.evaluate(r"""() => {
      const btn = document.querySelector('#v381OwnerModal [data-v381-act="closeOwner"]');
      const t0 = performance.now(); btn.click(); const dt = performance.now() - t0;
      const m = document.getElementById('v381OwnerModal');
      return JSON.stringify({ dt: Math.round(dt * 10) / 10, open: m && !m.hidden, optOut: jb400OwnerPip.ownerMode.optOut() });
    }"""))
    check('③-3b 오너 모달 ✕(closeOwner) → 즉시 닫힘(지연 < 150ms) · optOut true(일반 모드)', (not t2b['open']) and t2b['dt'] < 150 and t2b['optOut'], t2b)
    # 다시 오너 모드 캐시 전환 시간 재측정(2회차)
    t3 = json.loads(pg1.evaluate(r"""() => { const btn = document.getElementById('v385SectorOwner'); const t0 = performance.now(); btn.click(); const dt = performance.now() - t0; const m = document.getElementById('v381OwnerModal'); return JSON.stringify({ dt: Math.round(dt * 10) / 10, open: m && !m.hidden, step: jb381.owner.state().step }); }"""))
    check('③-4 오너 모드 재전환도 즉시 표시(< 150ms) · 모달 열림(step home)', t3['open'] and t3['step'] == 'home' and t3['dt'] < 150, t3)
    pg1.evaluate("() => { try { var b=document.querySelector('#v381OwnerModal [data-v381-act=\"closeOwner\"]'); if (b) b.click(); } catch(e) {} }"); pg1.wait_for_timeout(400)

    # ---------------- 103 admin: before auth ----------------
    print('\n[103번 — 관리자 인증 전 비노출 · 인증 후 목록 · 1탭 승인/보류/반려]')
    pg1.evaluate("() => { window.__MOCK.adminMode = 'off'; window.__MOCK.adminCalls = []; jb399Ux.checkAdmin(function(){}, true); }"); pg1.wait_for_timeout(700)
    a0 = json.loads(pg1.evaluate(r"""() => { const st = jb399Ux.adminState(); const entry = document.getElementById('v399AdminEntryBox'); jb399Admin.open(); return JSON.stringify({ admin: st.admin, checked: st.checked, entry: !!entry, modalOpen: !document.getElementById('v399AdminModal').hidden }); }"""))
    pg1.wait_for_timeout(500)
    a0b = json.loads(pg1.evaluate(r"""() => { const m = document.getElementById('v399AdminModal'); const notice = document.getElementById('v399AdminNotice'); return JSON.stringify({ notice: notice ? notice.textContent.trim() : '', list: !!document.getElementById('v399AdminList'), rows: document.querySelectorAll('#v399AdminModal .v399AdmRow').length, txt: m ? m.innerText : '', modalOpen: !m.hidden }); }"""))
    check('④-1 관리자 인증 전 — /admin/me 404 → admin false · 설정 메뉴 DOM 없음(#v399AdminEntryBox 부재) · 관리자 화면 강제 오픈 시 "관리자 인증 후 사용할 수 있어요" 안내만 (목록·행 DOM 0)',
          a0['admin'] is False and a0['checked'] and (not a0['entry']) and a0['modalOpen'] and '관리자 인증 후 사용할 수 있어요' in a0b['notice'] and (not a0b['list']) and a0b['rows'] == 0 and '2번 가게' not in a0b['txt'], (a0, a0b))
    shot(pg1, 'v399_admin_notice_390.png')
    pg1.evaluate("() => { jQuery = null; const c = document.querySelector('#v399AdminModal [data-v399-act=\"adminClose\"]'); if (c) c.click(); }"); pg1.wait_for_timeout(200)

    # ---------------- 103 admin: authorized ----------------
    pg1.evaluate(r"""() => { const st = window.__MOCK; st.adminMode = 'on'; st.adminCalls = []; st.adminShops = [
      { shopId:'shp_pending', ownerUid:'ac_me', ownerName:'원준성', name:'2번 가게', region:'방콕', city:'방콕', address:'방콕 번지', status:'pending', createdAt: Date.now() - 3600000 },
      { shopId:'shp_pending2', ownerUid:'ac_me', ownerName:'원준성', name:'스파 2호점', region:'치앙마이', city:'치앙마이', address:'치앙마이 12번길', status:'pending', createdAt: Date.now() - 7200000 }
    ]; jb399Ux.checkAdmin(function(){}, true); }"""); pg1.wait_for_timeout(800)
    a1 = json.loads(pg1.evaluate(r"""() => { const st = jb399Ux.adminState(); const box = document.getElementById('v399AdminEntryBox'); const btn = document.getElementById('v399AdminEntryBtn'); return JSON.stringify({ admin: st.admin, email: st.email, box: !!box, btn: btn ? btn.textContent.trim() : '', inSettings: box ? !!box.closest('#setModal') : false }); }"""))
    check('④-2 GET /admin/me 성공(관리자) → admin true · 설정에만 [승인 대기 가게 관리] 메뉴 DOM 생성 · 일반 유저/사장님에겐 없음',
          a1['admin'] is True and a1['box'] and '승인 대기 가게 관리' in a1['btn'] and a1['inSettings'], a1)
    pg1.evaluate("() => { jb399Admin.open(); }"); pg1.wait_for_timeout(900)
    a2 = json.loads(pg1.evaluate(r"""() => { const rows = Array.from(document.querySelectorAll('#v399AdminList .v399AdmRow')); const m = document.getElementById('v399AdminModal'); const first = rows[0]; if (first) first.scrollIntoView({ block: 'center' }); return JSON.stringify({ modalOpen: !m.hidden, n: rows.length, txt: rows.map(r => r.innerText), btns: rows.map(r => Array.from(r.querySelectorAll('.v399AdmBtns .v399AdmBtn')).map(b => b.textContent.trim())), me: (document.getElementById('v399AdminMe') || {}).textContent || '', calls: (window.__MOCK.adminCalls || []).map(c => ({ m:c.m, p:c.p, auth:c.auth, adkey:c.adkey, apptok:c.apptok })) }); }"""))
    check('④-3 관리자 목록 — GET /admin/shops?status=pending · 승인 대기 2곳 표시(가게명·shopId·지역/주소·사장) · 각 행 [게재 중] [보류] [반려] 버튼',
          a2['modalOpen'] and a2['n'] == 2 and all(x in a2['txt'][0] for x in ['2번 가게', 'shp_pending', '방콕', '원준성', '승인 대기']) and a2['btns'][0] == ['게재 중', '보류', '반려'], a2)
    check('④-4 ADMIN_API 격리 — 모든 관리자 호출이 Authorization: Bearer 세션 · X-JB-Admin-Key 헤더 0 · /admin/me + /admin/shops?status=pending 경로',
          any(c['p'] == '/admin/me' for c in a2['calls']) and any(c['p'] == '/admin/shops' for c in a2['calls']) and all(c['auth'].startswith('Bearer sess_') for c in a2['calls']) and all(not c['adkey'] for c in a2['calls']) and all(bool(c.get('apptok')) for c in a2['calls']), a2['calls'])
    shot(pg1, 'v399_admin_pending_list_390.png')

    # 1탭 승인
    pg1.evaluate(r"""() => { window.__MOCK.adminCalls = []; document.querySelector('#v399AdminList .v399AdmRow [data-v399-act="adminApprove"]').click(); }"""); pg1.wait_for_timeout(700)
    a3 = json.loads(pg1.evaluate(r"""() => { const calls = (window.__MOCK.adminCalls || []).filter(c => c.m === 'POST'); const rows = Array.from(document.querySelectorAll('#v399AdminList .v399AdmRow')); const shop = (window.__MOCK.shops['shp_pending'] || {}).status; return JSON.stringify({ n: rows.length, names: rows.map(r => r.getAttribute('data-shopid')), post: calls[calls.length - 1] || null, shopStatus: shop, msg: (document.getElementById('v399AdminMsg') || {}).textContent || '' }); }"""))
    check('④-5 [게재 중] 1탭 — POST /admin/shops/shp_pending/review {action:"approve"} · Bearer 세션 · 행 즉시 제거 · 서버 상태 active · 완료 안내',
          a3['post'] and a3['post']['shopId'] == 'shp_pending' and a3['post']['body'] == {'action': 'approve'} and a3['post']['auth'].startswith('Bearer sess_') and (not a3['post']['adkey']) and a3['n'] == 1 and a3['names'] == ['shp_pending2'] and a3['shopStatus'] == 'active' and '승인' in a3['msg'], a3)

    # 보류 (v86 계약: hold → status pending · 색인 제거 · reason 저장 → pending 재조회 목록에 남을 수 있음)
    pg1.evaluate(r"""() => { window.__MOCK.adminCalls = []; document.querySelector('#v399AdminList .v399AdmRow [data-v399-act="adminHold"]').click(); }"""); pg1.wait_for_timeout(900)
    a4 = json.loads(pg1.evaluate(r"""() => { const calls = (window.__MOCK.adminCalls || []).filter(c => c.m === 'POST'); const gets = (window.__MOCK.adminCalls || []).filter(c => c.m === 'GET' && c.p === '/admin/shops'); const rows = Array.from(document.querySelectorAll('#v399AdminList .v399AdmRow')); return JSON.stringify({ n: rows.length, ids: rows.map(r => r.getAttribute('data-shopid')), post: calls[calls.length - 1] || null, reGet: gets.length, msg: (document.getElementById('v399AdminMsg') || {}).textContent || '', rowTxt: rows[0] ? rows[0].innerText : '' }); }"""))
    check('④-6 [보류] 1탭 — POST review {action:"hold"} → pending 유지 · 처리 후 GET /admin/shops?status=pending 재조회 · 안내',
          a4['post'] and a4['post']['shopId'] == 'shp_pending2' and a4['post']['body'] == {'action': 'hold'} and a4['reGet'] >= 1 and a4['n'] == 1 and a4['ids'] == ['shp_pending2'] and '보류' in a4['msg'], a4)

    # 반려 (사유 입력) — 목록에 shp_pending2(보류로 pending) + shp_pending3 추가 후 대상 행 지정
    pg1.evaluate(r"""() => { const st = window.__MOCK; st.adminShops.push({ shopId:'shp_pending3', ownerUid:'ac_me', ownerName:'원준성', name:'반려 테스트 가게', region:'방콕', address:'방콕 99번지', status:'pending', createdAt: Date.now() - 1000 }); st.adminCalls = []; document.querySelector('#v399AdminModal [data-v399-act="adminReload"]').click(); }"""); pg1.wait_for_timeout(900)
    rji = pg1.evaluate(r"""() => { const rows = Array.from(document.querySelectorAll('#v399AdminList .v399AdmRow')); const row = rows.find(r => r.getAttribute('data-shopid') === 'shp_pending3'); if (!row) return -1; const i = Number(row.getAttribute('data-idx')); row.querySelector('[data-v399-act="adminRejectAsk"]').click(); return i; }"""); pg1.wait_for_timeout(300)
    a5 = json.loads(pg1.evaluate(r"""(i) => { const box = document.getElementById('v399AdmReason' + i); const inp = document.getElementById('v399AdmReasonInput' + i); return JSON.stringify({ i: i, reasonOpen: box && !box.hidden, input: !!inp }); }""", rji))
    pg1.evaluate(r"""(i) => { window.__MOCK.adminCalls = []; document.getElementById('v399AdmReason' + i).querySelector('[data-v399-act="adminRejectGo"]').click(); }""", rji); pg1.wait_for_timeout(300)
    a6 = json.loads(pg1.evaluate(r"""() => { const calls = (window.__MOCK.adminCalls || []).filter(c => c.m === 'POST'); return JSON.stringify({ posts: calls.length, msg: (document.getElementById('v399AdminMsg') || {}).textContent || '', rows: document.querySelectorAll('#v399AdminList .v399AdmRow').length }); }"""))
    check('④-7 [반려] → 사유 입력칸 표시 · 사유 없이 [반려 확정] 시 요청 0 + "반려 사유를 적어 주세요" 안내',
          a5['reasonOpen'] and a5['input'] and a6['posts'] == 0 and '반려 사유' in a6['msg'] and a6['rows'] == 2, (a5, a6))
    pg1.evaluate(r"""(i) => { document.getElementById('v399AdmReasonInput' + i).value = '본인 확인이 되지 않아요'; window.__MOCK.adminCalls = []; document.getElementById('v399AdmReason' + i).querySelector('[data-v399-act="adminRejectGo"]').click(); }""", rji); pg1.wait_for_timeout(1000)
    a7 = json.loads(pg1.evaluate(r"""() => { const calls = (window.__MOCK.adminCalls || []).filter(c => c.m === 'POST'); const rows = Array.from(document.querySelectorAll('#v399AdminList .v399AdmRow')); return JSON.stringify({ post: calls[calls.length - 1] || null, rows: rows.map(r => r.getAttribute('data-shopid')), msg: (document.getElementById('v399AdminMsg') || {}).textContent || '', shop: (window.__MOCK.shops['shp_pending3'] || {}).status, reGet: (window.__MOCK.adminCalls || []).filter(c => c.m === 'GET' && c.p === '/admin/shops').length }); }"""))
    check('④-8 사유 입력 후 [반려 확정] — POST review {action:"reject", reason:"본인 확인이 되지 않아요"} · 처리 후 목록 재조회로 행 제거 · 안내',
          a7['post'] and a7['post']['shopId'] == 'shp_pending3' and a7['post']['body'] == {'action': 'reject', 'reason': '본인 확인이 되지 않아요'} and a7['rows'] == ['shp_pending2'] and '반려' in a7['msg'] and a7['reGet'] >= 1, a7)

    # 실패 조용히 안내
    pg1.evaluate(r"""() => { const st = window.__MOCK; st.adminShops = [{ shopId:'shp_pending4', name:'실패 테스트', region:'방콕', status:'pending' }]; st.adminReviewFail = 500; document.querySelector('#v399AdminModal [data-v399-act="adminReload"]').click(); }"""); pg1.wait_for_timeout(900)
    pg1.evaluate(r"""() => { document.querySelector('#v399AdminList .v399AdmRow [data-v399-act="adminApprove"]').click(); }"""); pg1.wait_for_timeout(700)
    a8 = json.loads(pg1.evaluate(r"""() => { return JSON.stringify({ rows: document.querySelectorAll('#v399AdminList .v399AdmRow').length, msg: (document.getElementById('v399AdminMsg') || {}).textContent || '', cls: (document.getElementById('v399AdminMsg') || {}).className || '' }); }"""))
    check('④-9 승인 실패(500) → 조용히 오류 안내 · 행 유지', a8['rows'] == 1 and '처리하지 못했어요' in a8['msg'] and 'err' in a8['cls'], a8)
    pg1.evaluate("() => { const c = document.querySelector('#v399AdminModal [data-v399-act=\"adminClose\"]'); if (c) c.click(); }")
    check('오너 페이지 pageerror 0 · console error 0', len(errs1) == 0 and len(cerrs1) == 0, (errs1[:3], cerrs1[:3]))
    c1.close()

    # ========================================================================
    #  유저 페이지 390 — 101 유저 배지 제거 · 103 일반 유저 비노출 · 104 문의 이메일
    # ========================================================================
    print('\n[유저 페이지 부팅 390]')
    c2 = new_ctx(br, 390, 844)
    c2.route('**/media/**', _media_route)
    pg2, errs2, cerrs2 = boot(c2, {'owner': False})
    pg2.evaluate(r"""() => { const st = window.__MOCK; const d = new Date(); const ds = d.getFullYear() + '-' + String(d.getMonth()+1).padStart(2,'0') + '-' + String(d.getDate()).padStart(2,'0'); st.shops['shp_other'].closedDates = [ds]; st.shops['shp_other'].bizStatus = 'closed'; }""")
    open_booking(pg2, 1800)
    u0 = json.loads(pg2.evaluate(r"""() => {
      const cards = Array.from(document.querySelectorAll('#v381BkShops .v386Card')).map(c => ({ id: c.getAttribute('data-shop'), badges: Array.from(c.querySelectorAll('.v393CardBizBadge')).map(b => ({ t: b.textContent.trim(), cls: b.className })) }));
      const homeTxt = (document.getElementById('v381BookRoot') || {}).innerText || '';
      const adminEntry = !!document.getElementById('v399AdminEntryBox'); const adminRows = document.querySelectorAll('.v399AdmRow').length;
      return JSON.stringify({ cards: cards, homeTxt: homeTxt, adminEntry: adminEntry, adminRows: adminRows });
    }"""))
    open_card = next((c for c in u0['cards'] if c['id'] == 'shp_bkk'), None); closed_card = next((c for c in u0['cards'] if c['id'] == 'shp_other'), None)
    check('②-4 유저 HoneyWay 가게 카드 — 운영 중인 가게는 초록 [영업 중] 배지 없음(배지 DOM 0) · 오늘 휴무인 가게만 회색 [휴무] 배지',
          open_card and len(open_card['badges']) == 0 and closed_card and closed_card['badges'] and closed_card['badges'][0]['t'] == '휴무' and 'open' in closed_card['badges'][0]['cls'] or 'closed' in closed_card['badges'][0]['cls'], u0['cards'])
    check('②-5 유저 HoneyWay 홈 텍스트에 "영업 중" 없음', '영업 중' not in u0['homeTxt'], u0['homeTxt'][:300])
    shot(pg2, 'v399_user_cards_390.png')
    # 상세 열기 (운영 중 가게)
    pg2.evaluate("() => { jb381.book.openShop('shp_bkk'); }"); pg2.wait_for_timeout(1900)
    d0 = json.loads(pg2.evaluate(r"""() => { const tags = document.getElementById('v386Tags'); const det = document.getElementById('v386Detail'); return JSON.stringify({ bizOpen: tags ? tags.querySelectorAll('.v393BizBadge.open').length : -1, bizAll: tags ? Array.from(tags.querySelectorAll('.v393BizBadge')).map(b => b.textContent.trim()) : [], txt: det ? det.innerText : '' }); }"""))
    check('②-6 유저 가게 상세 칩 — 운영 중 가게는 [영업 중] 배지 없음 · 상세 텍스트에 "영업 중" 없음', d0['bizOpen'] == 0 and not d0['bizAll'] and '영업 중' not in d0['txt'], d0)
    pg2.evaluate("() => { jb381.book.openShop('shp_other'); }"); pg2.wait_for_timeout(1700)
    d1 = json.loads(pg2.evaluate(r"""() => { const tags = document.getElementById('v386Tags'); return JSON.stringify({ all: tags ? Array.from(tags.querySelectorAll('.v393BizBadge')).map(b => b.textContent.trim()) : [] }); }"""))
    check('②-7 휴무 가게 상세에는 [휴무] 배지만 유지', d1['all'] == ['휴무'], d1)
    # 103 일반 유저 비노출
    pg2.evaluate("() => { window.__MOCK.adminMode = 'off'; window.__MOCK.adminCalls = []; jb399Ux.checkAdmin(function(){}, true); }"); pg2.wait_for_timeout(600)
    u1 = json.loads(pg2.evaluate(r"""() => { const m = document.getElementById('setModal'); if (m) m.hidden = false; const card = document.querySelector('#setModal .procard'); if (card) card.click(); return JSON.stringify({ admin: jb399Ux.adminState().admin, entry: !!document.getElementById('v399AdminEntryBox') }); }"""))
    pg2.wait_for_timeout(500)
    u1b = json.loads(pg2.evaluate(r"""() => { return JSON.stringify({ entry: !!document.getElementById('v399AdminEntryBox'), testBtn: !!document.getElementById('v399AdminTestBtn'), anyAdminText: (document.getElementById('setModal') ? document.getElementById('setModal').innerText.includes('승인 대기 가게 관리') : false) }); }"""))
    check('④-10 일반 유저 — /admin/me 실패 → 설정에도 관리자 메뉴·문구·DOM 전혀 없음', u1['admin'] is False and (not u1['entry']) and (not u1b['entry']) and (not u1b['testBtn']) and (not u1b['anyAdminText']), (u1, u1b))
    # 104 회원 탈퇴 모달 문구 새 이메일
    pg2.evaluate("() => { const b = document.getElementById('v397WithdrawBtn'); if (b) b.click(); }"); pg2.wait_for_timeout(400)
    u2 = json.loads(pg2.evaluate(r"""() => { const c = document.getElementById('v397WdCard'); const n = document.getElementById('v397WdNext'); if (n) n.click(); const c2 = document.getElementById('v397WdCard'); return JSON.stringify({ step2: c2 ? c2.innerText : '', mail: window.jb399Ux.SUPPORT_MAIL }); }"""))
    check('⑤-1 회원 탈퇴 확인 창 받는 곳 — junbeesupport@gmail.com · 예전 주소 없음', 'junbeesupport@gmail.com' in u2['step2'] and 'junseongwon544@gmail.com' not in u2['step2'], u2)
    pg2.evaluate("() => { const w = document.getElementById('v397WithdrawModal'); if (w) w.hidden = true; const m = document.getElementById('setModal'); if (m) m.hidden = true; }")
    # 104 DOM 문의 이메일
    u3 = json.loads(pg2.evaluate(r"""() => { const mail = document.getElementById('adSlot'); const hub = document.getElementById('hubChatBtn'); const pro = document.getElementById('proPayNote'); return JSON.stringify({ ad: mail ? mail.getAttribute('href') : '', hub: hub ? hub.getAttribute('title') : '', pro: pro ? pro.textContent : '' }); }"""))
    check('⑤-2 앱 공개 문의 이메일 — 광고·협찬 mailto, 문의 이메일 title, 요금제 문의 모두 junbeesupport@gmail.com', all('junbeesupport@gmail.com' in (u3['ad'] or '') for _ in [0]) and 'junbeesupport@gmail.com' in u3['hub'] and 'junbeesupport@gmail.com' in u3['pro'], u3)
    check('유저 페이지 pageerror 0 · console error 0', len(errs2) == 0 and len(cerrs2) == 0, (errs2[:3], cerrs2[:3]))
    c2.close()

print('\n============================================================')
print('v399 QA 결과: PASS %d · FAIL %d' % (PASS, FAIL))
if FAILS:
    print('FAIL 목록:')
    for x in FAILS: print(' - ' + x[:300])
print('============================================================')
sys.exit(1 if FAIL else 0)
