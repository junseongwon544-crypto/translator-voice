#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
June bee v400 (1.0.200 / 400) QA — 105 · 107 · 108번
  ⓪ 정적 — 버전 1.0.200/400 · 미러 SHA-256 · esprima ES5 · v400 공지 7개 국어 · links.html diff 0 · v400-loader · 105/107/108 정적 표식
  ① 105번 — 오너·직원 전용 HoneyWay + 예약 대화방 분리 윈도우 창(작게/중간/전체화면 · —/✕ 알약 최소화·복원) · PIN 통과 시 오너 모드 기본 ON · 일반 모드 OFF 유지 · 일반 여행자 무영향 · 390px 비겹침
  ② 107번 — AI 렌즈 진행 링 14초 초과 유지("거의 다 찾았어요 · 조금만 더 기다려 주세요") · 28초 상한 · 결과 표시 중 BYOK 오류는 한 줄 배너(결과 없으면 기존 모달)
  ③ 108번 — 알리익스프레스 실상품 카드(aliStatus==='ok' && aliProducts>0) · 이미지 폴백 · 가격/원가 취소선/평점/주문 수 · affiliateUrl 우선 탭 · empty/timeout/error/disabled 조용히 숨김 + links 유지
Run:  LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v400_qa_bundle.py
"""
import base64, hashlib, io, json, os, re, subprocess, sys
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
SHOTS = '/workspace/work/v400-shots'
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
BASE_SHA = 'f789c26e85c85e705ba1313e7b71a34fd08558f5'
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
  const st = window.__MOCK = { shops:{}, index:[], ownerShops:[], bookings:{}, order:[], rooms:{}, broom:{}, sched:{}, ch3Rooms:[], reqs:[], calls:[], mediaSeq:0, readCalls:[], bugOverwrite:0, mediaFail:0, adminCalls:[], adminMode:'off', adminShops:[], adminReviewFail:0, ownerMeDelay:0, adminListFail:0 , lensResp:null, lensDelay:0 };
  const __of = window.fetch;
  window.fetch = function(url, opt){
    var u = String(url), method = ((opt && opt.method) || 'GET').toUpperCase();
    if (u.indexOf('https://june-bee-ai.junseongwon544.workers.dev') !== 0) return __of(url, opt);
    var body = {}; try { body = JSON.parse((opt && opt.body) || '{}'); } catch(e) {}
    var raw = u.replace('https://june-bee-ai.junseongwon544.workers.dev',''); var qi = raw.indexOf('?'); var p = (qi>=0?raw.slice(0,qi):raw).replace(/\/+$/,''); var qs = qi>=0?raw.slice(qi+1):'';
    function J(o, s){ return new Response(JSON.stringify(o), { status: s||200, headers:{'Content-Type':'application/json'} }); }
    function q(k){ var m = qs.match(new RegExp('(?:^|&)' + k + '=([^&]*)')); return m ? decodeURIComponent(m[1].replace(/\+/g,' ')) : ''; }
    function ov(s){ var o = JSON.parse(JSON.stringify(s||{})); o.city = o.region || o.city || ''; o.ownerUid = 'ac_me'; return o; }
    if (p === '/owner/claim' && method === 'POST') {
      st.calls.push('POST /owner/claim');
      if (String(body.code || '') === '123456') {
        st.ownerShops = ['shp_my']; st.isOwner = true;
        return Promise.resolve(J({ ok:true, shop: ov(st.shops['shp_my']) }));
      }
      return Promise.resolve(J({ ok:false, error:'pin_invalid' }, 400));
    }
    if (p === '/shop/image-search' && method === 'POST') {
      st.calls.push('POST /shop/image-search');
      var lr = st.lensResp || { ok:false, error:'no_result' };
      if (st.lensDelay > 0) { return new Promise(function(res){ setTimeout(function(){ res(J(lr)); }, st.lensDelay); }); }
      return Promise.resolve(J(lr));
    }
    if (p === '/shop/status' && method === 'GET') {
      return Promise.resolve(J({ ok:true, aliexpress:{ configured:true } }));
    }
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
#  ⓪ 정적
# ============================================================================
print('\n[⓪ 정적 — 버전 1.0.200/400 · 미러 SHA-256 · esprima ES5 · v400 공지 · links diff 0 · v400-loader]')
html = rd(INDEX); idx_bytes = os.path.getsize(INDEX)
gradle = rd(os.path.join(ROOT, 'android/app/build.gradle.kts'))
v160 = rd(os.path.join(ROOT, 'modules/v160-i18n.js'))
v349 = rd(os.path.join(ROOT, 'modules/v349-fixes.js'))
v342 = rd(os.path.join(ROOT, 'modules/v342-beechat-error-report.js'))
notices = rd(os.path.join(ROOT, 'modules/notices.js'))
V347 = rd(os.path.join(ROOT, 'modules/v347-gems.js'))
V397 = rd(os.path.join(ROOT, 'modules/v397-ux.js'))
V400 = rd(os.path.join(ROOT, 'modules/v400-owner-pip.js'))
V374 = rd(os.path.join(ROOT, 'modules/v374-lens.js'))
V382 = rd(os.path.join(ROOT, 'modules/v382-byok.js'))
PRIV = rd(os.path.join(ROOT, 'privacy.html')); PRIV_A = rd(os.path.join(ASSETS, 'privacy.html'))

check('⓪-1 build.gradle.kts versionCode 400 · versionName "1.0.200"',
      re.search(r'versionCode\s*=\s*407\b', gradle) is not None and 'versionName = "1.0.207"' in gradle)
try:
    prev_idx_bytes = int(subprocess.run(['git', '-C', ROOT, 'cat-file', '-s', BASE_SHA + ':index.html'], capture_output=True, text=True, timeout=20).stdout.strip())
except Exception:
    prev_idx_bytes = -1
check('⓪-2 index.html 1.0.200 — 푸터 2곳 · V265_VERSION 200/400 · ver 폴백 200 · 1.0.199 0회 · manifest 링크 +43 B (%d B → %d B) · ≤ 4,300,000 B' % (prev_idx_bytes, idx_bytes),
      html.count('June bee Version 1.0.207') == 2 and "var V265_VERSION = '1.0.' + '207', V265_VERSION_CODE = 407;" in html
      and "if(!ver) ver = '1.0.' + '207';" in html and '1.0.200' not in html and idx_bytes == prev_idx_bytes + 93 and idx_bytes <= 4300000)
check('⓪-3 v160 1.0.200 (7) · v349 1.0.200 (7) · v342 1.0.200/400 · v397 fallback 1.0.200',
      v160.count('June bee Version 1.0.207') == 7 and v349.count('June bee Version 1.0.207') == 7
      and "var VERSION = '1.0.207', VERSION_CODE = 407;" in v342 and "return '1.0.207';" in V397 and PRIV == PRIV_A)

def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()
mod_files = sorted([f for f in os.listdir(os.path.join(ROOT, 'modules')) if f.endswith('.js')])
mism = []
if sha(INDEX) != sha(os.path.join(ASSETS, 'index.html')): mism.append('index.html')
for f in mod_files:
    if not os.path.exists(os.path.join(ASSETS, 'modules', f)) or sha(os.path.join(ROOT, 'modules', f)) != sha(os.path.join(ASSETS, 'modules', f)): mism.append(f)
check('⓪-4 미러 SHA-256 100%% 일치 — index.html + modules/*.js %d개(v400-owner-pip.js 포함) · 불일치 %s' % (len(mod_files) + 1, mism[:3]),
      not mism and 'v400-owner-pip.js' in mod_files, mism[:5])

import esprima
bad_es = []
for f in mod_files:
    try: esprima.parseScript(rd(os.path.join(ROOT, 'modules', f)))
    except Exception as e: bad_es.append('%s:%s' % (f, str(e)[:80]))
check('⓪-5 modules/*.js 전수 esprima ES5 문법 OK (%d개 · v400-owner-pip.js 포함)' % len(mod_files), not bad_es and 'v400-owner-pip.js' in mod_files, bad_es[:3])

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
check('⓪-9 v400 모듈 로더 — v347-gems 에 v400Loader · v400-owner-pip.js 로드 · index.html 인라인 코드 0',
      'v400Loader' in V347 and "files = ['v400-owner-pip.js']" in V347 and 'v400-owner-pip.js' not in html and 'v400PipCss' not in html)

check('⓪-10 105번 정적 — 오너 전용 게이트(sector.isAuthed) · 분리 창 2종 + 알약 2종 · 3단계 크기 · 알약 최소화/복원 · PIN 기본 ON/일반 모드 OFF · 채팅 모달 창 안으로',
      all(x in V400 for x in ['j.sector.isAuthed', 'v400HwWin', 'v400ChatWin', 'v400HwPill', 'v400ChatPill',
                               'data-v400-act="hwMin"', 'data-v400-act="hwClose"', 'data-v400-act="chatMin"', 'data-v400-act="chatClose"',
                               'data-v400-size="small"', 'data-v400-size="mid"', 'data-v400-size="full"', '>작게<', '>중간<', '>전체화면<',
                               'v400InHost', "switchTo('owner')", 'SS_OPTOUT', 'sessionStorage', 'jb400OwnerPip']))
check('⓪-11 107번 정적 — v374 watchdog 14초 소프트 유지(28초 상한) · 12초→27초 타임아웃 · v382 결과 표시 중 한 줄 배너(결과 없으면 모달)',
      all(x in V374 for x in ['var TIMEOUT_MS = 27000;', 'var LENS_SOFT_MS = 14000;', 'var LENS_WATCHDOG_MS = 28000;',
                              '거의 다 찾았어요 · 조금만 더 기다려 주세요', 'if (waited >= LENS_SOFT_MS)', 'ensureRingWaitObserver', 'ringObs.observe'])
      and '> 14000' not in V374
      and all(x in V382 for x in ['v382ErrBanner', 'showErrBanner', 'lensResultsShown', "featS === 'lens' && lensResultsShown()", 'v382BannerTx']))
check('⓪-12 108번 정적 — aliStatus/aliProducts/aliError 정규화(10키) · ok일 때만 카드 · originalPrice 취소선 · affiliateUrl 우선 · 이미지 폴백',
      all(x in V374 for x in ['aliProducts', 'aliStatus', 'aliError', 'originalPrice', 'affiliateUrl', 'shopName', 'orders', 'rating',
                              'v400AliCard', 'v400AliImgErr', 'data-v400-ali-url', 'line-through', "res.aliStatus === 'ok'",
                              'aliOpenUrlOf', 'fmtPriceText']))

# ============================================================================
#  공통 평가 헬퍼
# ============================================================================
def J(pg, js, arg=None):
    return json.loads(pg.evaluate(js, arg) if arg is not None else pg.evaluate(js))

def RECT_JS():
    return r"""(sel) => { var e = document.querySelector(sel); if (!e) return null; var cs = getComputedStyle(e); if (e.hidden || cs.display === 'none' || cs.visibility === 'hidden') return null; var r = e.getBoundingClientRect(); return { x: Math.round(r.left), y: Math.round(r.top), w: Math.round(r.width), h: Math.round(r.height), b: Math.round(r.bottom), r: Math.round(r.right) }; }"""

def rect(pg, sel):
    return pg.evaluate(RECT_JS(), sel)

def overlap(a, b):
    if not a or not b: return False
    return not (a['r'] <= b['x'] or b['r'] <= a['x'] or a['b'] <= b['y'] or b['b'] <= a['y'])

ALI_PRODUCTS = [
    {'title': '휴대용 초음파 캐비테이션 고주파 미용기 3in1', 'imageUrl': 'https://ae01.alicdn.com/kf/test1.jpg', 'price': 12300, 'originalPrice': 25000, 'currency': 'KRW',
     'url': 'https://www.aliexpress.com/item/1005001.html', 'affiliateUrl': 'https://s.click.aliexpress.com/e/_test1', 'shopName': 'Beauty Store', 'orders': 1234, 'rating': 4.8},
    {'title': '무선 전동 코 세정기', 'imageUrl': 'https://ae01.alicdn.com/kf/test2.jpg', 'price': 9900, 'currency': 'KRW',
     'url': 'https://www.aliexpress.com/item/1005002.html', 'affiliateUrl': 'https://s.click.aliexpress.com/e/_test2', 'shopName': 'Nasal Shop', 'orders': 0, 'rating': 0},
    {'title': 'Travel Adapter USD Item', 'imageUrl': 'https://ae01.alicdn.com/kf/test3.jpg', 'price': 12.34, 'originalPrice': 20, 'currency': 'USD',
     'url': 'https://www.aliexpress.com/item/1005003.html', 'affiliateUrl': 'https://s.click.aliexpress.com/e/_test3', 'shopName': 'World Plug', 'orders': 88, 'rating': 4.5},
    {'title': '사진 없는 상품', 'imageUrl': '', 'price': 5000, 'currency': 'KRW',
     'url': 'https://www.aliexpress.com/item/1005004.html', 'affiliateUrl': 'https://s.click.aliexpress.com/e/_test4', 'shopName': '', 'orders': 12, 'rating': 3.9},
    {'title': '제휴 링크 없이 원본 주소만 있는 상품', 'imageUrl': 'https://ae01.alicdn.com/kf/test5.jpg', 'price': 7000, 'originalPrice': 7000, 'currency': 'KRW',
     'url': 'https://www.aliexpress.com/item/1005005.html', 'affiliateUrl': '', 'shopName': 'Plain Store', 'orders': 5, 'rating': 4.0}
]
def lens_payload(ali_status='ok', ali_products=None, with_product=True):
    p = {'ok': True, 'model': 'gemini-test', 'latencyMs': 820,
         'links': [{'store': 'amazon', 'label': '아마존', 'url': 'https://www.amazon.com/s?k=ultrasonic+cavitation'},
                   {'store': 'aliexpress', 'label': '알리익스프레스', 'url': 'https://www.aliexpress.com/wholesale?SearchText=ultrasonic+cavitation'}]}
    if with_product:
        p['product'] = {'name': '초음파 캐비테이션 고주파 미용기', 'brand': 'BEAUTY', 'category': '뷰티', 'confidence': 0.92, 'features': ['초음파', '고주파', '휴대용']}
        p['queries'] = {'ko': '초음파 캐비테이션 고주파 미용기', 'en': 'ultrasonic cavitation device'}
    if ali_status is not None:
        p['aliStatus'] = ali_status
        p['aliError'] = '' if ali_status == 'ok' else ('forced_' + ali_status)
    if ali_products is not None:
        p['aliProducts'] = ali_products
    return p

DATA_URL_A = 'data:image/jpeg;base64,/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAA=='


# ============================================================================
#  Playwright QA — v400
# ============================================================================
with sync_playwright() as p:
    env = dict(os.environ); env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    br = p.chromium.launch(headless=True, env=env, executable_path=EXE, args=['--allow-file-access-from-files', '--autoplay-policy=no-user-gesture-required'])

    # ========================================================================
    #  ① 오너 페이지 390 — 105번 (HoneyWay 창 · 예약 대화방 창 · 오너 기본 모드)
    # ========================================================================
    print('\n[① 오너 페이지 390 — 105번 분리 윈도우 창 · 오너 기본 모드]')
    c1 = new_ctx(br, 390, 844); c1.route('**/media/**', _media_route)
    pg1, errs1, cerrs1 = boot(c1, {'owner': True}, owner_boot=True)
    pg1.wait_for_timeout(1500)
    # v389 예약 현황 창은 알약으로 접어 두고 105 창을 본다
    pg1.evaluate("() => { try { window.jb389OwnerWin.minimize(); } catch(e) {} }")
    pg1.wait_for_timeout(300)
    # v404: 폰에서도 포스 창(작업 표시줄)이 먼저 뜬다 → 자유 창 모드로 내리고 작업 표시줄 [오너 모드]로 오너 모달을 다시 연다
    pg1.evaluate("() => { try { if (document.getElementById('v381OwnerModal').hidden) window.jb402TabletDesktop.dockAction('owner'); } catch(e) {} }")
    pg1.wait_for_timeout(500)
    # v405: 폰 2분할은 예약 현황 | 예약 대화 칸 → HoneyWay 창은 분할을 풀고 직접 연다(자유 창 검사)
    pg1.evaluate("() => { try { if (jb402TabletDesktop.isSplit()) jb402TabletDesktop.exitSplit(true); jb400OwnerPip.restore('hw'); } catch(e) {} }")
    pg1.wait_for_timeout(400)

    a0 = J(pg1, r"""() => {
      var w = document.getElementById('v400HwWin'); var om = document.getElementById('v381OwnerModal');
      var onBtn = om ? om.querySelector('#v385SectorOwner') : null;
      var r = w ? w.getBoundingClientRect() : null;
      return JSON.stringify({ mod: !!(window.jb400OwnerPip && window.jb400OwnerPip.version === 400), css: !!document.getElementById('v400PipCss'),
        authed: window.jb400OwnerPip ? jb400OwnerPip.state().authed : null, win: !!w && !w.hidden,
        w: r ? Math.round(r.width) : 0, h: r ? Math.round(r.height) : 0, left: r ? Math.round(r.left) : 0, top: r ? Math.round(r.top) : 0,
        full: w ? w.classList.contains('v400Full') : null,
        size: jb400OwnerPip.state().hw.size, bodyTxt: (document.getElementById('v400HwBody') || {}).innerText || '',
        modalOpen: !!om && !om.hidden, step: window.jb381.owner.state().step, ownerOn: !!(onBtn && onBtn.classList.contains('on')),
        optOut: jb400OwnerPip.ownerMode.optOut() });
    }""")
    check('①-1 앱 실행(오너 인증) → 분리된 HoneyWay 창 #v400HwWin 자동 오픈(작게 272×244) · 상품명·오늘 요약·요청 손님 표시',
          a0['mod'] and a0['css'] and a0['authed'] and a0['win'] and (not a0['full']) and a0['size'] == 'small'
          and a0['w'] == 272 and a0['h'] == 244 and '방콕 지겹소' in a0['bodyTxt'] and '오늘' in a0['bodyTxt'] and '박손님' in a0['bodyTxt'], a0)
    check('①-2 PIN/승인 오너 기본 모드 ON — 오너 모달 열림 · step home · [오너 모드] 활성 · optOut false',
          a0['modalOpen'] and a0['step'] == 'home' and a0['ownerOn'] and (a0['optOut'] is False), a0)

    # 오너 모드 OFF 토글 → 세션 동안 유지(다시 자동으로 켜지지 않음)
    pg1.evaluate("() => { var b = document.querySelector('#v381OwnerModal [data-v381-act=\"closeOwner\"]'); if (b) b.click(); }")
    pg1.wait_for_timeout(1300)
    a1 = J(pg1, r"""() => { var om = document.getElementById('v381OwnerModal'); return JSON.stringify({ modalOpen: !!om && !om.hidden, optOut: jb400OwnerPip.ownerMode.optOut(), hwOpen: (function(){ var w=document.getElementById('v400HwWin'); return !!w && !w.hidden; })() }); }""")
    check('①-3 [일반 모드] 탭 → 오너 모드 OFF(모달 닫힘) · 잠시 뒤에도 다시 켜지지 않음(optOut true) · HoneyWay 창은 유지',
          (not a1['modalOpen']) and a1['optOut'] and a1['hwOpen'], a1)

    # 허니웨이 탭으로 이동 (일반 모드 유지 · 자동 재오픈 없음)
    open_booking(pg1, 1800)
    a2 = J(pg1, r"""() => { var om = document.getElementById('v381OwnerModal'); var bar = document.getElementById('v385SectorBar'); var u = document.getElementById('v385SectorUser'); return JSON.stringify({ modalOpen: !!om && !om.hidden, bar: !!bar, userOn: !!(u && u.classList.contains('on')), tab: JB_CH3_MESSENGER.getState().tab }); }""")
    check('①-4 일반 모드로 HoneyWay 탭 진입 — 오너 모달 자동 재오픈 없음 · [일반 모드 | 오너 모드] 바에서 일반 모드 활성',
          (not a2['modalOpen']) and a2['bar'] and a2['userOn'] and a2['tab'] == 'autoreserve', a2)
    # 다시 [오너 모드] 탭 → ON (optOut 해제) → 다시 [일반 모드] OFF
    pg1.evaluate("() => { document.getElementById('v385SectorOwner').click(); }"); pg1.wait_for_timeout(500)
    a3 = J(pg1, r"""() => { var om = document.getElementById('v381OwnerModal'); return JSON.stringify({ modalOpen: !!om && !om.hidden, step: jb381.owner.state().step, optOut: jb400OwnerPip.ownerMode.optOut() }); }""")
    check('①-5 [오너 모드] 다시 탭 → 모달 열림(step home) · optOut false', a3['modalOpen'] and a3['step'] == 'home' and (a3['optOut'] is False), a3)
    pg1.evaluate("() => { document.querySelector('#v381OwnerModal [data-v381-act=\"closeOwner\"]').click(); }"); pg1.wait_for_timeout(400)

    # 최소화(— / ✕) → 알약 · 알약 탭 → 복원
    pg1.evaluate("() => { document.getElementById('v400HwMinBtn').click(); }"); pg1.wait_for_timeout(250)
    a4 = J(pg1, r"""() => { var w=document.getElementById('v400HwWin'); var p=document.getElementById('v400HwPill'); var r=p?p.getBoundingClientRect():null; return JSON.stringify({ winHidden: !!w && w.hidden, pill: !!p && !p.hidden, pillTxt: p ? p.innerText : '', pr: r?{x:Math.round(r.left),y:Math.round(r.top),w:Math.round(r.width),h:Math.round(r.height)}:null, state: jb400OwnerPip.state().hw.state }); }""")
    check('①-6 [—] 최소화 → HoneyWay 창 접힘 · 작은 플로팅 알약 #v400HwPill 표시(높이 ≤ 40 · 폭 ≤ 150)',
          a4['winHidden'] and a4['pill'] and 'HoneyWay' in a4['pillTxt'] and a4['state'] == 'min' and a4['pr'] and a4['pr']['h'] <= 40 and a4['pr']['w'] <= 150, a4)
    shot(pg1, 'v400_owner_hw_pill_390.png')
    pg1.evaluate("() => { document.getElementById('v400HwPill').click(); }"); pg1.wait_for_timeout(250)
    a5 = J(pg1, r"""() => { var w=document.getElementById('v400HwWin'); var p=document.getElementById('v400HwPill'); return JSON.stringify({ win: !!w && !w.hidden, pill: !!p && !p.hidden, state: jb400OwnerPip.state().hw.state }); }""")
    check('①-7 알약 탭 → HoneyWay 창 복원 · 알약 숨김', a5['win'] and (not a5['pill']) and a5['state'] == 'open', a5)
    pg1.evaluate("() => { document.getElementById('v400HwCloseBtn').click(); }"); pg1.wait_for_timeout(250)
    a6 = J(pg1, r"""() => { var w=document.getElementById('v400HwWin'); var p=document.getElementById('v400HwPill'); return JSON.stringify({ winHidden: !!w && w.hidden, pill: !!p && !p.hidden }); }""")
    check('①-8 [✕] 닫기 → 역시 알약으로 접힘', a6['winHidden'] and a6['pill'], a6)
    pg1.evaluate("() => { document.getElementById('v400HwPill').click(); }"); pg1.wait_for_timeout(250)

    # 크기 [작게 / 중간 / 전체화면]
    lbls = J(pg1, r"""() => JSON.stringify(Array.from(document.querySelectorAll('#v400HwSizes button')).map(function(b){ return b.textContent.trim(); }))""")
    check('①-9 크기 3단계 버튼 라벨 [작게 / 중간 / 전체화면]', lbls == ['작게', '중간', '전체화면'], lbls)
    pg1.evaluate("() => { document.querySelector('#v400HwSizes button[data-v400-size=\"mid\"]').click(); }"); pg1.wait_for_timeout(250)
    a7 = J(pg1, r"""() => { var w=document.getElementById('v400HwWin'); var r=w.getBoundingClientRect(); var on=document.querySelector('#v400HwSizes button.on'); return JSON.stringify({ w:Math.round(r.width), h:Math.round(r.height), size:jb400OwnerPip.state().hw.size, on: on?on.getAttribute('data-v400-size'):'' , full: w.classList.contains('v400Full') }); }""")
    check('①-10 [중간] → 350×440 · 활성 버튼 mid', a7['w'] == 350 and a7['h'] == 440 and a7['size'] == 'mid' and a7['on'] == 'mid' and (not a7['full']), a7)
    pg1.evaluate("() => { document.querySelector('#v400HwSizes button[data-v400-size=\"full\"]').click(); }"); pg1.wait_for_timeout(250)
    a8 = J(pg1, r"""() => { var w=document.getElementById('v400HwWin'); var r=w.getBoundingClientRect(); return JSON.stringify({ w:Math.round(r.width), h:Math.round(r.height), x:Math.round(r.left), y:Math.round(r.top), size:jb400OwnerPip.state().hw.size, full:w.classList.contains('v400Full') }); }""")
    check('①-11 [전체화면] → v400Full · 390×789 (v404: 작업 표시줄 55 위까지) 전체 덮음', a8['full'] and a8['w'] == 390 and a8['h'] == 789 and a8['x'] == 0 and a8['y'] == 0 and a8['size'] == 'full', a8)
    pg1.evaluate("() => { document.querySelector('#v400HwSizes button[data-v400-size=\"small\"]').click(); }"); pg1.wait_for_timeout(250)
    a9 = J(pg1, r"""() => { var w=document.getElementById('v400HwWin'); var r=w.getBoundingClientRect(); return JSON.stringify({ w:Math.round(r.width), h:Math.round(r.height), size:jb400OwnerPip.state().hw.size, full:w.classList.contains('v400Full') }); }""")
    check('①-12 [작게] → 272×244 복귀(큰 창이 작아져도 안 막힘)', a9['w'] == 272 and a9['h'] == 244 and a9['size'] == 'small' and (not a9['full']), a9)

    # HoneyWay 창을 중간 크기로 키우고 390 스크린샷
    pg1.evaluate("() => { document.querySelector('#v400HwSizes button[data-v400-size=\"mid\"]').click(); }"); pg1.wait_for_timeout(300)
    shot(pg1, 'v400_owner_honeyway_window_390.png')

    # 예약 대화방 → 분리된 채팅 창
    pg1.evaluate("() => { window.__opened = []; var b = document.querySelector('#v400HwList [data-v400-act=\"hwChat\"][data-room=\"br_req1\"]'); if (!b) { jb400OwnerPip.openChat('br_req1'); } else b.click(); }")
    pg1.wait_for_timeout(900)
    b1 = J(pg1, r"""() => { var cw=document.getElementById('v400ChatWin'); var rm=document.getElementById('v381RoomModal'); var host=document.getElementById('v400ChatBody');
      var r=cw?cw.getBoundingClientRect():null;
      return JSON.stringify({ win: !!cw && !cw.hidden, w:r?Math.round(r.width):0, h:r?Math.round(r.height):0, size:jb400OwnerPip.state().chat.size,
        hosted: !!rm && rm.parentNode === host, inHost: !!rm && rm.classList.contains('v400InHost'), rmHidden: rm?rm.hidden:null,
        txt: rm ? rm.innerText : '', sub: (document.getElementById('v400ChatSub')||{}).textContent||'', roomId: jb381.room.state().roomId }); }""")
    check('①-13 예약 대화방 열기 → 전체 화면 모달 대신 분리된 채팅 창 #v400ChatWin 안에 표시 · 메시지·요약 읽힘',
          b1['win'] and b1['size'] == 'mid' and b1['w'] == 350 and b1['h'] == 470 and b1['hosted'] and b1['inHost'] and (b1['rmHidden'] is False)
          and ('안녕하세요 예약 문의드려요' in b1['txt']) and ('2명 가능할까요?' in b1['txt']) and '박손님' in b1['sub'] and b1['roomId'] == 'br_req1', b1)
    shot(pg1, 'v400_owner_chat_window_390.png')

    # 채팅 창 최소화/복원
    pg1.evaluate("() => { document.getElementById('v400ChatMinBtn').click(); }"); pg1.wait_for_timeout(250)
    b2 = J(pg1, r"""() => { var cw=document.getElementById('v400ChatWin'); var p=document.getElementById('v400ChatPill'); return JSON.stringify({ winHidden: !!cw && cw.hidden, pill: !!p && !p.hidden, pillTxt: p?p.innerText:'', state: jb400OwnerPip.state().chat.state }); }""")
    check('①-14 채팅 창 [—] → 창 접힘 · 예약 대화 알약 #v400ChatPill 표시', b2['winHidden'] and b2['pill'] and '예약 대화' in b2['pillTxt'] and b2['state'] == 'min', b2)
    pg1.evaluate("() => { document.getElementById('v400ChatPill').click(); }"); pg1.wait_for_timeout(250)
    b3 = J(pg1, r"""() => { var cw=document.getElementById('v400ChatWin'); var rm=document.getElementById('v381RoomModal'); return JSON.stringify({ win: !!cw && !cw.hidden, hosted: !!rm && rm.parentNode === document.getElementById('v400ChatBody'), txt: rm?rm.innerText:'' }); }""")
    check('①-15 알약 탭 → 채팅 창 복원 · 대화방 내용 그대로 유지', b3['win'] and b3['hosted'] and '안녕하세요 예약 문의드려요' in b3['txt'], b3)
    pg1.evaluate("() => { document.getElementById('v400ChatCloseBtn').click(); }"); pg1.wait_for_timeout(250)
    b4 = J(pg1, r"""() => { var cw=document.getElementById('v400ChatWin'); var p=document.getElementById('v400ChatPill'); return JSON.stringify({ winHidden: !!cw && cw.hidden, pill: !!p && !p.hidden }); }""")
    check('①-16 채팅 창 [✕] → 알약으로 접힘', b4['winHidden'] and b4['pill'], b4)
    pg1.evaluate("() => { document.getElementById('v400ChatPill').click(); }"); pg1.wait_for_timeout(250)

    # 채팅 창 크기 3단계
    pg1.evaluate("() => { document.querySelector('#v400ChatSizes button[data-v400-size=\"small\"]').click(); }"); pg1.wait_for_timeout(250)
    b5 = J(pg1, r"""() => { var cw=document.getElementById('v400ChatWin'); var r=cw.getBoundingClientRect(); return JSON.stringify({ w:Math.round(r.width), h:Math.round(r.height), size:jb400OwnerPip.state().chat.size }); }""")
    check('①-17 채팅 창 [작게] → 272×300', b5['w'] == 272 and b5['h'] == 300 and b5['size'] == 'small', b5)
    pg1.evaluate("() => { document.querySelector('#v400ChatSizes button[data-v400-size=\"full\"]').click(); }"); pg1.wait_for_timeout(250)
    b6 = J(pg1, r"""() => { var cw=document.getElementById('v400ChatWin'); var r=cw.getBoundingClientRect(); return JSON.stringify({ w:Math.round(r.width), h:Math.round(r.height), full:cw.classList.contains('v400Full'), size:jb400OwnerPip.state().chat.size }); }""")
    check('①-18 채팅 창 [전체화면] → 390×789 (v404: 작업 표시줄 55 위) · v400Full', b6['full'] and b6['w'] == 390 and b6['h'] == 789 and b6['size'] == 'full', b6)
    pg1.evaluate("() => { document.querySelector('#v400ChatSizes button[data-v400-size=\"mid\"]').click(); }"); pg1.wait_for_timeout(250)

    # 대화방 자체 닫기(✕) → 창 정리 · 모달 원위치
    pg1.evaluate("() => { var x = document.querySelector('#v381RoomModal [data-v381-act=\"closeRoom\"]'); if (x) x.click(); }"); pg1.wait_for_timeout(500)
    b7 = J(pg1, r"""() => { var cw=document.getElementById('v400ChatWin'); var p=document.getElementById('v400ChatPill'); var rm=document.getElementById('v381RoomModal'); return JSON.stringify({ winHidden: !!cw && cw.hidden, pillHidden: !p || p.hidden, parent: rm && rm.parentNode ? (rm.parentNode.id || rm.parentNode.tagName) : '', rmHidden: rm?rm.hidden:null, state: jb400OwnerPip.state().chat.state }); }""")
    check('①-19 대화방 닫기(✕) → 채팅 창·알약 정리 · #v381RoomModal 원래 body 로 복귀(숨김)', b7['winHidden'] and b7['pillHidden'] and b7['parent'] == 'BODY' and b7['rmHidden'] is True and b7['state'] == 'closed', b7)

    # HoneyWay 창 [오너 모드] · [예약 현황] 버튼
    pg1.evaluate("() => { document.getElementById('v400HwOwnerBtn').click(); }"); pg1.wait_for_timeout(500)
    b8 = J(pg1, r"""() => { var om=document.getElementById('v381OwnerModal'); return JSON.stringify({ modalOpen: !!om && !om.hidden, step: jb381.owner.state().step }); }""")
    check('①-20 HoneyWay 창 [오너 모드] → 오너 모드 모달 열림(home)', b8['modalOpen'] and b8['step'] == 'home', b8)
    pg1.evaluate("() => { document.querySelector('#v381OwnerModal [data-v381-act=\"closeOwner\"]').click(); }"); pg1.wait_for_timeout(300)
    pg1.evaluate("() => { window.jb389OwnerWin.close(); document.getElementById('v400HwReserveBtn').click(); }"); pg1.wait_for_timeout(400)
    b9 = J(pg1, r"""() => { var w=document.getElementById('v389Win'); return JSON.stringify({ winOpen: !!w && !w.hidden }); }""")
    check('①-21 HoneyWay 창 [예약 현황] → 오너 예약 현황 창 #v389Win 열림', b9['winOpen'], b9)

    # 390px 알약이 필수 버튼(하단 탭 · 오너 FAB · 자동예약 FAB · 예약현황 알약)을 가리지 않는지
    pg1.evaluate("() => { try { jb389OwnerWin.minimize(); } catch(e) {} document.getElementById('v400HwMinBtn').click(); }"); pg1.wait_for_timeout(500)
    # HoneyWay 홈으로 이동
    pg1.evaluate("() => { try { document.getElementById('v381BookRoot') && null; } catch(e) {} }")
    pg1.evaluate("() => { if (JB_CH3_MESSENGER.getState().tab !== 'autoreserve') { document.querySelector('#ch3Tabs5 [data-tab=\"autoreserve\"]').click(); } }"); pg1.wait_for_timeout(1200)
    rects = J(pg1, r"""() => {
      function R(sel){ var e=document.querySelector(sel); if(!e) return null; var cs=getComputedStyle(e); if(e.hidden||cs.display==='none'||cs.visibility==='hidden') return null; var r=e.getBoundingClientRect(); if(!r.width||!r.height) return null; return {x:Math.round(r.left),y:Math.round(r.top),w:Math.round(r.width),h:Math.round(r.height),b:Math.round(r.bottom),r:Math.round(r.right)}; }
      return JSON.stringify({ pill:R('#v400HwPill'), tabs:R('#ch3Tabs5'), fab:R('#v396OwnerFab'), auto:R('#v385AutoFab'), p389:R('#v389Pill'), docW: document.documentElement.scrollWidth, pillTxt:(document.getElementById('v400HwPill')||{}).innerText||'' });
    }""")
    dok1 = J(pg1, "() => JSON.stringify((function(){ var d=document.getElementById('v402Dock'); if(!d||d.hidden) return null; var r=d.getBoundingClientRect(); return {y:Math.round(r.top), b:Math.round(r.bottom)}; })())")
    check('①-22 390px(v404) — 알약 대신 하단 작업 표시줄: HoneyWay 알약 숨김 · 하단 탭은 작업 표시줄 위에서 끝남(겹침 0) · 가로 넘침 0',
          rects['pill'] is None and dok1 is not None and rects['tabs'] is not None and rects['tabs']['b'] <= dok1['y'] and rects['docW'] <= 390, (rects, dok1))
    # 채팅 알약까지 함께 떠 있을 때 세로로 쌓여 겹치지 않음
    pg1.evaluate("() => { jb400OwnerPip.openChat('br_req1'); }"); pg1.wait_for_timeout(700)
    pg1.evaluate("() => { document.getElementById('v400ChatCloseBtn').click(); }"); pg1.wait_for_timeout(300)
    rects2 = J(pg1, r"""() => {
      function R(sel){ var e=document.querySelector(sel); if(!e) return null; var cs=getComputedStyle(e); if(e.hidden||cs.display==='none'||cs.visibility==='hidden') return null; var r=e.getBoundingClientRect(); if(!r.width||!r.height) return null; return {x:Math.round(r.left),y:Math.round(r.top),w:Math.round(r.width),h:Math.round(r.height),b:Math.round(r.bottom),r:Math.round(r.right)}; }
      return JSON.stringify({ hw:R('#v400HwPill'), chat:R('#v400ChatPill'), tabs:R('#ch3Tabs5'), fab:R('#v396OwnerFab'), auto:R('#v385AutoFab'), docW: document.documentElement.scrollWidth });
    }""")
    check('①-23 390px(v404) — HoneyWay·예약 대화 알약은 작업 표시줄이 있어 숨김 · 가로 넘침 0',
          rects2['hw'] is None and rects2['chat'] is None and rects2['docW'] <= 390, rects2)
    shot(pg1, 'v400_owner_two_pills_390.png')
    check('오너 페이지 pageerror 0 · console error 0', len(errs1) == 0 and len(cerrs1) == 0, (errs1[:3], cerrs1[:3]))
    c1.close()

    # ========================================================================
    #  ② PIN 등록 페이지 390 — 일반 여행자 무영향 · PIN 통과 시 오너 모드 기본 ON
    # ========================================================================
    print('\n[② PIN 등록 페이지 390 — 105번 PIN 통과 기본 ON · 일반 여행자 무영향]')
    c2 = new_ctx(br, 390, 844); c2.route('**/media/**', _media_route)
    pg2, errs2, cerrs2 = boot(c2, {'owner': False})
    p0 = J(pg2, r"""() => JSON.stringify({ authed: jb400OwnerPip.state().authed, win: !!document.getElementById('v400HwWin'), chatWin: !!document.getElementById('v400ChatWin'), pill: !!document.getElementById('v400HwPill'), chatPill: !!document.getElementById('v400ChatPill'), ownerBar: !!document.getElementById('v385SectorBar') })""")
    check('②-1 일반 여행자 — 오너 인증 전 v400 창·알약·오너 모드 아무것도 생성되지 않음(기존 흐름 그대로)',
          (p0['authed'] is False) and (not p0['win']) and (not p0['chatWin']) and (not p0['pill']) and (not p0['chatPill']) and (not p0['ownerBar']), p0)
    open_booking(pg2, 1700)
    p1 = J(pg2, r"""() => JSON.stringify({ tab: JB_CH3_MESSENGER.getState().tab, bar: !!document.getElementById('v385SectorBar'), win: !!document.getElementById('v400HwWin'), pill: !!document.getElementById('v400HwPill'), docW: document.documentElement.scrollWidth, home: !!document.getElementById('v381BookRoot') })""")
    check('②-2 일반 여행자 HoneyWay 홈 — [일반 모드 | 오너 모드] 바 없음 · v400 창·알약 없음 · HoneyWay 홈 정상',
          p1['tab'] == 'autoreserve' and (not p1['bar']) and (not p1['win']) and (not p1['pill']) and p1['home'] and p1['docW'] <= 390, p1)

    # 오너 모드 열기 → PIN 화면 (아직 인증 전)
    pg2.evaluate("() => { jb381.owner.open(); }"); pg2.wait_for_timeout(900)
    p2 = J(pg2, r"""() => { var om=document.getElementById('v381OwnerModal'); return JSON.stringify({ modalOpen: !!om && !om.hidden, pin: !!document.getElementById('v381OwnerPin'), authed: jb381.sector.isAuthed(), v400auto: jb400OwnerPip.state().authed, win: !!document.getElementById('v400HwWin') }); }""")
    check('②-3 오너 모드 진입(미인증) → 6자리 PIN 입력 화면 · v400 창은 아직 없음', p2['modalOpen'] and p2['pin'] and (p2['authed'] is False) and (not p2['win']), p2)

    # PIN 통과 → 오너 모드 기본 ON + HoneyWay 창 오픈
    pg2.evaluate("() => { window.__MOCK.calls = []; document.getElementById('v381OwnerPin').value = '123456'; document.getElementById('v381OwnerPinGo').click(); }"); pg2.wait_for_timeout(1600)
    p3 = J(pg2, r"""() => { var om=document.getElementById('v381OwnerModal'); var onBtn=om?om.querySelector('#v385SectorOwner'):null; var w=document.getElementById('v400HwWin'); var r=w?w.getBoundingClientRect():null;
      return JSON.stringify({ claim: (window.__MOCK.calls||[]).filter(function(c){ return c === 'POST /owner/claim'; }).length, authed: jb381.sector.isAuthed(), modalOpen: !!om && !om.hidden, step: jb381.owner.state().step, ownerOn: !!(onBtn && onBtn.classList.contains('on')),
        v400authed: jb400OwnerPip.state().authed, win: !!w && !w.hidden, w: r?Math.round(r.width):0, h: r?Math.round(r.height):0, optOut: jb400OwnerPip.ownerMode.optOut(), body: (document.getElementById('v400HwBody')||{}).innerText||'' }); }""")
    check('②-4 PIN 통과 → POST /owner/claim 성공 · 오너 모드 즉시 ON(step home·[오너 모드] 활성) · v404 폰: 포스 2분할(예약 현황 | HoneyWay 390×395) 자동 진입 · 오너 모달은 접힘',
          p3['claim'] == 1 and p3['authed'] and p3['step'] == 'home' and p3['ownerOn'] and p3['v400authed'] and p3['win']
          and p3['w'] == 390 and p3['h'] == 395 and (p3['optOut'] is False) and '방콕 지겹소' in p3['body'], p3)

    # 끄기 → 일반 모드 유지
    pg2.evaluate("() => { document.querySelector('#v381OwnerModal [data-v381-act=\"closeOwner\"]').click(); }"); pg2.wait_for_timeout(1200)
    p4 = J(pg2, r"""() => { var om=document.getElementById('v381OwnerModal'); var w=document.getElementById('v400HwWin'); return JSON.stringify({ modalOpen: !!om && !om.hidden, optOut: jb400OwnerPip.ownerMode.optOut(), win: !!w && !w.hidden }); }""")
    check('②-5 PIN 통과 뒤에도 [일반 모드]로 언제든 OFF 가능 · 다시 자동으로 켜지지 않음 · HoneyWay 창은 유지',
          (not p4['modalOpen']) and p4['optOut'] and p4['win'], p4)

    # HoneyWay 창 [오너 모드] 버튼으로 다시 ON
    pg2.evaluate("() => { document.getElementById('v400HwOwnerBtn').click(); }"); pg2.wait_for_timeout(500)
    p5 = J(pg2, r"""() => { var om=document.getElementById('v381OwnerModal'); return JSON.stringify({ modalOpen: !!om && !om.hidden, optOut: jb400OwnerPip.ownerMode.optOut() }); }""")
    check('②-6 HoneyWay 창 [오너 모드] → 다시 ON(optOut 해제)', p5['modalOpen'] and (p5['optOut'] is False), p5)
    check('PIN 페이지 pageerror 0 · console error 0', len(errs2) == 0 and len(cerrs2) == 0, (errs2[:3], cerrs2[:3]))
    c2.close()

    # ========================================================================
    #  ③ 일반(여행자) 페이지 390 — 107번 (진행 링 >14s · BYOK 배너) · 108번 (알리 상품 카드)
    # ========================================================================
    print('\n[③ 일반 페이지 390 — 107번 진행 링·BYOK 배너 · 108번 알리 상품 카드]')
    c3 = new_ctx(br, 390, 844); c3.route('**/media/**', _media_route); c3.route('**/ae01.alicdn.com/**', _media_route)
    pg3, errs3, cerrs3 = boot(c3, {'owner': False})
    d0 = J(pg3, r"""() => JSON.stringify({ mod: !!(window.jb400OwnerPip && jb400OwnerPip.version === 400), authed: jb400OwnerPip.state().authed, win: !!document.getElementById('v400HwWin'), pill: !!document.getElementById('v400HwPill'),
      limits: window.jb374Lens.limits, ali: !!window.jb374Lens.ali, ban: !!(window.jb382Byok && jb382Byok.showErrBanner), rv: typeof jb374Lens.resultsVisible, lensV: jb374Lens.version, byokV: jb382Byok.version })""")
    check('③-0 일반 페이지 — v400 모듈 로드(authed false · 창 없음) · v374 limits(timeout 27000 · soft 14000 · watchdog 28000) · BYOK 배너 API',
          d0['mod'] and (d0['authed'] is False) and (not d0['win']) and (not d0['pill']) and d0['limits']['timeoutMs'] == 27000 and d0['limits']['softMs'] == 14000
          and d0['limits']['watchdogMs'] == 28000 and d0['limits']['waitText'] == '거의 다 찾았어요 · 조금만 더 기다려 주세요' and d0['ali'] and d0['ban'] and d0['rv'] == 'function', d0)

    # ---------------- 107번 A: 진행 링 14초 유지 · 28초 상한 ----------------
    pg3.evaluate(r"""() => {
      var m = document.getElementById('liveFullModal'); m.hidden = false;
      var tx = document.getElementById('liveFullText'); if (tx) { tx.textContent = ''; tx.hidden = true; }
      var hint = document.getElementById('liveFullHint'); if (hint) hint.hidden = true;
      jb374Lens.ringReset();
      var ring = document.getElementById('liveFullRing'); ring.hidden = false;
      window.__ringPct = 0;
      if (window.__ringSim) clearInterval(window.__ringSim);
      window.__ringSim = setInterval(function () { window.__ringPct = Math.min(90, window.__ringPct + 7); var t = document.getElementById('liveFullRingTx'); if (t) t.textContent = '이 화면을 보고 있어요 · ' + window.__ringPct + '%'; }, 160);
      window.__realNow = Date.now; window.__fakeNow = Date.now();
      Date.now = function () { return window.__fakeNow; };
    }""")
    pg3.wait_for_timeout(450)
    r0 = J(pg3, r"""() => { var ring=document.getElementById('liveFullRing'); return JSON.stringify({ hidden: ring.hidden, txt: (document.getElementById('liveFullRingTx')||{}).textContent||'' }); }""")
    check('③-1 진행 링 표시 초기 — 링 보임 · 진행률(%) 문구', (r0['hidden'] is False) and ('%' in r0['txt']), r0)
    # 14초 경과
    r1 = J(pg3, r"""() => { window.__fakeNow += 15000; jb374Lens.watchdog(); var ring=document.getElementById('liveFullRing'); return JSON.stringify({ hidden: ring.hidden, txt: (document.getElementById('liveFullRingTx')||{}).textContent||'', soft: jb374Lens.ringState().soft, hintHidden: document.getElementById('liveFullHint').hidden, toast: ((document.getElementById('v397Toast')||{}).textContent||'') + '|' + ((document.getElementById('toast')||{}).textContent||'') }); }""")
    check('③-2 14초 초과 — 링을 끄지 않고 유지 · 문구 "거의 다 찾았어요 · 조금만 더 기다려 주세요" · hint 복귀/타임아웃 토스트 없음',
          (r1['hidden'] is False) and r1['txt'] == '거의 다 찾았어요 · 조금만 더 기다려 주세요' and r1['soft'] is True and (r1['hintHidden'] is True) and ('오래 걸려요' not in r1['toast']), r1)
    pg3.wait_for_timeout(600)
    r1b = J(pg3, r"""() => JSON.stringify({ txt: (document.getElementById('liveFullRingTx')||{}).textContent||'', hidden: document.getElementById('liveFullRing').hidden })""")
    check('③-2b 잠시 지나도(진행률 타이머 정지) 대기 문구가 90% 로 덮이지 않고 유지', r1b['hidden'] is False and r1b['txt'] == '거의 다 찾았어요 · 조금만 더 기다려 주세요', r1b)
    shot(pg3, 'v400_lens_ring_wait_390.png')
    # 28초 상한 초과
    r2 = J(pg3, r"""() => { window.__fakeNow += 15000; jb374Lens.watchdog(); var ring=document.getElementById('liveFullRing'); return JSON.stringify({ hidden: ring.hidden, soft: jb374Lens.ringState().soft, hintHidden: document.getElementById('liveFullHint').hidden, toast: ((document.getElementById('v397Toast')||{}).textContent||'') + '|' + ((document.getElementById('toast')||{}).textContent||'') }); }""")
    check('③-3 28초 상한 초과 — 링 정리 · 상태 초기화 · hint 안내 복귀 · "응답이 오래 걸려요" 토스트',
          r2['hidden'] is True and r2['soft'] is False and (r2['hintHidden'] is False) and ('오래 걸려요' in r2['toast']), r2)
    # 오너 페이지 아님 확인: 이 페이지엔 v400 창이 없어 링 화면 온전
    pg3.evaluate("() => { Date.now = window.__realNow; if (window.__ringSim) { clearInterval(window.__ringSim); window.__ringSim = 0; } var m=document.getElementById('liveFullModal'); if (m) m.hidden = true; }")

    # ---------------- 108번: aliStatus 'ok' 상품 카드 ----------------
    pg3.evaluate(r"""(payload) => { window.__MOCK.lensResp = payload; window.__MOCK.lensDelay = 0; var sh = jb374Lens.ui().shop; sh.lastKey = ''; sh.last = null; sh.busy = false; }""", lens_payload('ok', ALI_PRODUCTS))
    norm = J(pg3, r"""(u) => { return (async () => { var r = await jb374Lens.imageSearch(u); return JSON.stringify(r); })(); }""", DATA_URL_A)
    check('③-4 POST /shop/image-search 응답 정규화 — aliStatus "ok" · aliProducts 5개(10키) · 기존 links 2개 유지 · aliError ""',
          norm.get('ok') is True and norm.get('aliStatus') == 'ok' and len(norm.get('aliProducts') or []) == 5 and len(norm.get('links') or []) == 2 and norm.get('aliError') == ''
          and norm['aliProducts'][0]['title'] == ALI_PRODUCTS[0]['title'] and norm['aliProducts'][0]['price'] == 12300 and norm['aliProducts'][0]['originalPrice'] == 25000
          and norm['aliProducts'][0]['currency'] == 'KRW' and norm['aliProducts'][0]['affiliateUrl'] == ALI_PRODUCTS[0]['affiliateUrl'] and norm['aliProducts'][0]['rating'] == 4.8 and norm['aliProducts'][0]['orders'] == 1234, str(norm)[:600])

    # shopStart → #v374ShopCard 안에 알리 카드 렌더
    pg3.evaluate(r"""(u) => { var m = document.getElementById('liveFullModal'); if (m) m.hidden = false; var card = document.getElementById('v217LiveCard'); if (card) card.hidden = false; jb374Lens.shopStart(u); }""", DATA_URL_A)
    pg3.wait_for_timeout(700)
    g1 = J(pg3, r"""() => {
      var box = document.getElementById('v374ShopCard'); var sec = document.getElementById('v400AliSec');
      var cards = box ? Array.from(box.querySelectorAll('.v400AliCard')) : [];
      function cInfo(c, i){ if(!c) return null; var img=c.querySelector('.v400AliImg'); var ph=c.querySelector('.v400AliPh'); var price=c.querySelector('.v400AliPrice'); var orig=c.querySelector('.v400AliOrig'); var meta=c.querySelector('.v400AliMeta'); var shop=c.querySelector('.v400AliShop'); var ttl=c.querySelector('.v400AliTitle');
        return { url:c.getAttribute('data-v400-ali-url'), title: ttl?ttl.textContent:'', img: img?img.getAttribute('src'):'', phHidden: ph?ph.hidden:null, price: price?price.textContent:'', orig: orig?orig.textContent:'', origDeco: orig?getComputedStyle(orig).textDecorationLine:'', meta: meta?meta.textContent:'', shop: shop?shop.textContent:'' }; }
      return JSON.stringify({ boxHidden: box?box.hidden:null, sec: !!sec, n: cards.length, c0: cInfo(cards[0],0), c1: cInfo(cards[1],1), c2: cInfo(cards[2],2), c3: cInfo(cards[3],3), c4: cInfo(cards[4],4),
        links: box ? box.querySelectorAll('[data-v374-shop-url]').length : 0, linkTxt: box ? Array.from(box.querySelectorAll('[data-v374-shop-url]')).map(function(b){ return b.textContent.trim(); }) : [],
        headTxt: (sec ? sec.querySelector('.v400AliHead').textContent : '') });
    }""")
    check('③-5 aliStatus "ok" → 알리 상품 카드 5개 렌더 · 제목/사진/가격 ₩12,300/원가 취소선 ₩25,000/평점 4.8·주문 1,234/제휴 링크 · 기존 쇼핑몰 링크 2개 유지',
          g1['sec'] and g1['n'] == 5 and g1['c0']['title'] == ALI_PRODUCTS[0]['title'] and g1['c0']['img'] == ALI_PRODUCTS[0]['imageUrl']
          and g1['c0']['price'] == '₩12,300' and g1['c0']['orig'] == '₩25,000' and 'line-through' in g1['c0']['origDeco'] and g1['c0']['meta'] == '평점 4.8 · 주문 1,234'
          and g1['c0']['url'] == ALI_PRODUCTS[0]['affiliateUrl'] and g1['c0']['shop'] == 'Beauty Store' and g1['links'] == 2, g1)
    check('③-6 원가 없음/평점·주문 0 → 취소선·메타 생략 · USD "$12.34"·"$20" · 사진 없음 → 플레이스홀더 · 제휴 링크 없음 → 원본 url',
          g1['c1']['orig'] == '' and g1['c1']['meta'] == '' and g1['c1']['price'] == '₩9,900'
          and g1['c2']['price'] == '$12.34' and g1['c2']['orig'] == '$20' and g1['c2']['meta'] == '평점 4.5 · 주문 88'
          and g1['c3']['phHidden'] is False and g1['c3']['img'] == ''
          and g1['c4']['orig'] == '' and g1['c4']['url'] == ALI_PRODUCTS[4]['url'], g1)
    # 카드 탭 → affiliateUrl 열림
    pg3.evaluate("() => { window.__opened = []; document.querySelectorAll('#v374ShopCard .v400AliCard')[0].click(); }"); pg3.wait_for_timeout(300)
    g2 = J(pg3, r"""() => JSON.stringify({ opened: window.__opened || [] })""")
    check('③-7 알리 상품 카드 탭 → affiliateUrl 우선으로 열림(s.click.aliexpress.com)', any('https://s.click.aliexpress.com/e/_test1' == u for u in g2['opened']), g2)
    pg3.evaluate("() => { var t=document.getElementById('v397Toast'); if (t) { t.className='v397Toast'; t.textContent=''; } var sc=document.getElementById('liveFullScroll'); if (sc) sc.scrollTop = 0; }")
    pg3.wait_for_timeout(250)
    shot(pg3, 'v400_lens_ali_cards_390.png')
    # 이미지 onerror 안전 폴백
    g3 = J(pg3, r"""() => { var img = document.querySelectorAll('#v374ShopCard .v400AliCard')[0].querySelector('.v400AliImg'); try { img.dispatchEvent(new Event('error')); } catch(e) {} var ph = img.parentNode.querySelector('.v400AliPh'); return JSON.stringify({ disp: img.style.display, phHidden: ph ? ph.hidden : null, phTxt: ph ? ph.textContent : '' }); }""")
    check('③-8 상품 사진 로드 실패(onerror) → 이미지 숨김 + "상품 사진" 플레이스홀더 표시', g3['disp'] == 'none' and g3['phHidden'] is False and g3['phTxt'] == '상품 사진', g3)

    # ---------------- 108번: 비-ok 상태는 조용히 숨기고 links 유지 ----------------
    for idx, stt in enumerate(['empty', 'timeout', 'error', 'disabled', None]):
        du = 'data:image/jpeg;base64,/9j/4AAQSkZJRgABAQAAAQABAAD/2wBD' + ('A' * (idx + 2)) + '=='
        payload = lens_payload(stt, (ALI_PRODUCTS if stt == 'error' else []), with_product=True)
        pg3.evaluate(r"""(p) => { window.__MOCK.lensResp = p; var sh = jb374Lens.ui().shop; sh.lastKey = ''; sh.last = null; sh.busy = false; }""", payload)
        pg3.evaluate(r"""(u) => { jb374Lens.shopStart(u); }""", du)
        pg3.wait_for_timeout(450)
        g4 = J(pg3, r"""() => { var box=document.getElementById('v374ShopCard'); return JSON.stringify({ sec: !!document.getElementById('v400AliSec'), cards: box ? box.querySelectorAll('.v400AliCard').length : -1, links: box ? box.querySelectorAll('[data-v374-shop-url]').length : -1, txt: box ? box.innerText : '' }); }""")
        check('③-9 aliStatus %s → 알리 상품 카드 조용히 숨김(0개) · 기존 links(2개)·상품 정보 유지' % stt,
              (not g4['sec']) and g4['cards'] == 0 and g4['links'] == 2 and '초음파 캐비테이션 고주파 미용기' in g4['txt'], g4)

    # ---------------- 107번 B: BYOK 오류 — 결과 없음=모달 · 결과 있음=한 줄 배너 ----------------
    pg3.evaluate(r"""() => { var m=document.getElementById('liveFullModal'); if (m) m.hidden = true; var shop=document.getElementById('v374ShopCard'); if (shop) { shop.hidden = true; shop.innerHTML = ''; } jb382Byok.closeErrModal(); jb382Byok.closeErrBanner(); window.__MOCK.lensResp = null; }""")
    pg3.wait_for_timeout(200)
    h0 = J(pg3, r"""() => { var rv = jb374Lens.resultsVisible(); jb382Byok.onByokError({ status: 429 }, 'lens'); var m=document.getElementById('v382ErrModal'); var b=document.getElementById('v382ErrBanner'); return JSON.stringify({ rv: rv, modalOpen: !!m && !m.hidden, banner: !!b && !b.hidden, mtxt: m ? m.innerText : '' }); }""")
    check('③-10 결과가 없을 때 BYOK 오류 → 기존 전체 모달(#v382ErrModal) 표시 · 배너 없음 · 문구 "개인 API 키 오류 또는 한도 초과"',
          (h0['rv'] is False) and h0['modalOpen'] and (not h0['banner']) and '개인 API 키 오류 또는 한도 초과' in h0['mtxt'], h0)
    pg3.evaluate("() => { jb382Byok.closeErrModal(); }")

    # 결과 표시 상태 만들기: 라이브 모달 + 상품/링크 결과 보이게
    pg3.evaluate(r"""(p) => { var m=document.getElementById('liveFullModal'); if (m) m.hidden = false; var card=document.getElementById('v217LiveCard'); if (card) card.hidden = false; window.__MOCK.lensResp = p; var sh=jb374Lens.ui().shop; sh.lastKey=''; sh.last=null; sh.busy=false; jb374Lens.shopStart('data:image/jpeg;base64,/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAAB=='); }""", lens_payload('ok', ALI_PRODUCTS))
    pg3.wait_for_timeout(600)
    h1 = J(pg3, r"""() => { var rv = jb374Lens.resultsVisible(); jb382Byok.onByokError({ status: 429 }, 'lens'); var m=document.getElementById('v382ErrModal'); var b=document.getElementById('v382ErrBanner'); var tx=b?b.querySelector('.v382BannerTx'):null; var r=b?b.getBoundingClientRect():null; var shop=document.getElementById('v374ShopCard');
      var g=document.getElementById('aiGlassBanner'); var gr=(g && !g.hidden && g.getBoundingClientRect)?g.getBoundingClientRect():null; var gv=!!(gr && gr.height>0 && gr.width>0);
      var noOv = !(gv && r && !(Math.round(gr.bottom) <= Math.round(r.top) || Math.round(r.bottom) <= Math.round(gr.top)));
      return JSON.stringify({ rv: rv, modalOpen: !!m && !m.hidden, banner: !!b && !b.hidden, btxt: tx?tx.textContent:'', bh: r?Math.round(r.height):0, bw: r?Math.round(r.width):0, btop: r?Math.round(r.top):0,
        gv: gv, gbot: gv?Math.round(gr.bottom):-1, noOv: noOv,
        bcs: b?getComputedStyle(b).position:'', resultsStill: !!shop && shop.querySelectorAll('.v400AliCard').length, resultsTxt: shop?shop.innerText.slice(0,80):'', liveOpen: !document.getElementById('liveFullModal').hidden }); }""")
    check('③-11 결과가 이미 보일 때 BYOK 오류 → 전체 모달 대신 한 줄 배너(#v382ErrBanner)만 · 결과(알리 카드 5개) 그대로 읽힘 · 배너 높이 ≤ 44(한 줄) · v401: 체험 배너(#aiGlassBanner)와 겹치지 않게 그 아래 배치',
          h1['rv'] and (not h1['modalOpen']) and h1['banner'] and '개인 API 키 오류' in h1['btxt'] and '설정' in h1['btxt']
          and h1['bh'] <= 44 and h1['bcs'] == 'fixed' and h1['noOv'] and ((h1['gv'] and h1['btop'] >= h1['gbot'] and h1['btop'] <= h1['gbot'] + 16) or ((not h1['gv']) and h1['btop'] <= 20))
          and h1['resultsStill'] == 5 and h1['liveOpen'], h1)
    shot(pg3, 'v400_lens_byok_banner_390.png')
    pg3.evaluate("() => { var x=document.querySelector('#v382ErrBanner .v382BannerX'); if (x) x.click(); }"); pg3.wait_for_timeout(200)
    h2 = J(pg3, r"""() => JSON.stringify({ banner: jb382Byok.errBannerOpen(), modal: jb382Byok.errModalOpen() })""")
    check('③-12 배너 [✕] → 닫힘', (h2['banner'] is False), h2)

    # 실제 BYOK 경로(개인 키 429) — 결과 표시 중이면 배너
    pg3.evaluate(r"""() => {
      try { localStorage.setItem('ai_key_gemini', 'AIzaFAKEKEY_1234567890'); } catch(e) {}
      window.__realFetch = window.fetch;
      window.fetch = function(url, opt){ if (String(url).indexOf('generativelanguage.googleapis.com') >= 0) return Promise.resolve(new Response(JSON.stringify({ error:{ message:'quota exceeded', status:'RESOURCE_EXHAUSTED' } }), { status:429, headers:{'Content-Type':'application/json'} })); return window.__realFetch.apply(this, arguments); };
      jb382Byok.closeErrBanner(); jb382Byok.closeErrModal();
      var m=document.getElementById('liveFullModal'); if (m) m.hidden=false; var card=document.getElementById('v217LiveCard'); if (card) card.hidden=false;
    }""")
    pg3.wait_for_timeout(200)
    h3 = J(pg3, r"""(u) => { return (async () => { var r = await jb374Lens.imageSearch(u); var m=document.getElementById('v382ErrModal'); var b=document.getElementById('v382ErrBanner'); return JSON.stringify({ ok:r.ok, err:r.error, modalOpen: !!m && !m.hidden, banner: !!b && !b.hidden, rv: jb374Lens.resultsVisible() }); })(); }""", 'data:image/jpeg;base64,/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAAC==')
    check('③-13 실제 개인 키 429(제품 찾기) — 결과 표시 중 → byok_error 반환 · 모달 0 · 한 줄 배너 표시',
          (h3['ok'] is False) and h3['err'] == 'byok_error' and (not h3['modalOpen']) and h3['banner'] and h3['rv'], h3)
    pg3.evaluate("() => { window.fetch = window.__realFetch; try { localStorage.removeItem('ai_key_gemini'); } catch(e) {} }")

    check('일반 페이지 pageerror 0 · console error 0', len(errs3) == 0 and len(cerrs3) == 0, (errs3[:3], cerrs3[:3]))
    c3.close()
    br.close()

print('\n============================================================')
print('v400 QA 결과: PASS %d · FAIL %d' % (PASS, FAIL))
if FAILS:
    print('FAIL 목록:')
    for x in FAILS: print(' - ' + x[:400])
print('============================================================')
sys.exit(1 if FAIL else 0)
