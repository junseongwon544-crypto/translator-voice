#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
June bee v401 (1.0.209 / 401) QA — 106번 직원 다중 사용 · 56번 직원별 권한 ON/OFF
  ⓪ 정적 — 버전 1.0.209/401 · 미러 SHA-256 · esprima ES5 · v401 공지 7개 국어 · links.html diff 0 · v401-loader
  ① 오너 390 — 직원 관리 입구 · 목록 · @handle/이메일 등록 · 오류 매핑 6종 · 권한 토글 4종(키 1개씩 PATCH) · 1탭 삭제(확인) · 10명 한도
  ② 직원 A(bookings·schedule ON) — 직원 화면 · 잠긴 탭 패널 · 시간표 편집(PUT /owner/schedule · PATCH closedDates) · 예약 현황/예약 대화(role owner) · permission_denied 토스트
  ③ 직원 B(bookings OFF · info ON) — 예약 현황/예약 대화 차단 · 기본 정보 편집 → PATCH /owner/shop(info 필드만) · PUT /owner/shop 0회
  ④ 직원 C(menu ON · schedule OFF) — 섹션·품목 편집 → PATCH /owner/shop(sections 만) · permission_denied/owner_required 토스트 · putSchedule 클라이언트 차단
  ⑤ 일반 유저 390 — v401 아무것도 노출되지 않음 · v400 PIP 없음
Run:  LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v401_qa_bundle.py
"""
import base64, hashlib, io, json, os, re, subprocess, sys
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
SHOTS = '/workspace/work/v401-shots'
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
BASE_SHA = '443cda037152ad6624a00801410e96764d1aff57'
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
print('\n[⓪ 정적 — 버전 1.0.209/401 · 미러 SHA-256 · esprima ES5 · v401 공지 · links diff 0 · v401-loader]')
html = rd(INDEX); idx_bytes = os.path.getsize(INDEX)
gradle = rd(os.path.join(ROOT, 'android/app/build.gradle.kts'))
v160 = rd(os.path.join(ROOT, 'modules/v160-i18n.js'))
v349 = rd(os.path.join(ROOT, 'modules/v349-fixes.js'))
v342 = rd(os.path.join(ROOT, 'modules/v342-beechat-error-report.js'))
notices = rd(os.path.join(ROOT, 'modules/notices.js'))
V347 = rd(os.path.join(ROOT, 'modules/v347-gems.js'))
V381 = rd(os.path.join(ROOT, 'modules/v381-booking.js'))
V389 = rd(os.path.join(ROOT, 'modules/v389-owner-window.js'))
V397 = rd(os.path.join(ROOT, 'modules/v397-ux.js'))
V400 = rd(os.path.join(ROOT, 'modules/v400-owner-pip.js'))
V401 = rd(os.path.join(ROOT, 'modules/v401-staff.js'))

def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()
mod_files = sorted([f for f in os.listdir(os.path.join(ROOT, 'modules')) if f.endswith('.js')])

check('⓪-1 build.gradle.kts versionCode 402 · versionName "1.0.209"',
      re.search(r'versionCode\s*=\s*409\b', gradle) is not None and 'versionName = "1.0.209"' in gradle)
try:
    prev_idx_bytes = int(subprocess.run(['git', '-C', ROOT, 'cat-file', '-s', BASE_SHA + ':index.html'], capture_output=True, text=True, timeout=20).stdout.strip())
except Exception:
    prev_idx_bytes = -1
check('⓪-2 index.html 1.0.209 — 푸터 2곳 · V265_VERSION 202/402 · ver 폴백 202 · 1.0.200 0회 · manifest 링크 +43 B (%d B → %d B) · ≤ 4,300,000 B' % (prev_idx_bytes, idx_bytes),
      html.count('June bee Version 1.0.209') == 2 and "var V265_VERSION = '1.0.' + '209', V265_VERSION_CODE = 409;" in html
      and "if(!ver) ver = '1.0.' + '209';" in html and '1.0.200' not in html and idx_bytes == prev_idx_bytes + 93 and idx_bytes <= 4300000)
check('⓪-3 v160 1.0.209 (7) · v349 1.0.209 (7) · v342 1.0.209/401 · v397 fallback 1.0.209',
      v160.count('June bee Version 1.0.209') == 7 and v349.count('June bee Version 1.0.209') == 7
      and "var VERSION = '1.0.209', VERSION_CODE = 409;" in v342 and "return '1.0.209';" in V397)

mism = []
if sha(INDEX) != sha(os.path.join(ASSETS, 'index.html')): mism.append('index.html')
if sha(os.path.join(ROOT, 'privacy.html')) != sha(os.path.join(ASSETS, 'privacy.html')): mism.append('privacy.html')
for f in mod_files:
    if not os.path.exists(os.path.join(ASSETS, 'modules', f)) or sha(os.path.join(ROOT, 'modules', f)) != sha(os.path.join(ASSETS, 'modules', f)): mism.append(f)
check('⓪-4 미러 SHA-256 100%% 일치 — index.html + privacy.html + modules/*.js %d개(v401-staff.js 포함) · 불일치 %s' % (len(mod_files) + 2, mism[:3]),
      not mism and 'v401-staff.js' in mod_files, mism[:5])

import esprima
bad_es = []
for f in mod_files:
    try: esprima.parseScript(rd(os.path.join(ROOT, 'modules', f)))
    except Exception as e: bad_es.append('%s:%s' % (f, str(e)[:80]))
check('⓪-5 modules/*.js 전수 esprima ES5 문법 OK (%d개 · v401-staff.js 포함)' % len(mod_files), not bad_es and 'v401-staff.js' in mod_files, bad_es[:3])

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
    newcard_body = v.split('</span></div>', 1)[0] + '</span></div>'
    if lg != 'ko' and HANGUL.search(newcard_body): ok_n = False; det_n.append(lg + ':bodyhangul')
    if lg == 'ko': nb_ko = notices
check('⓪-6 notices.js 최상단 v401 공지 7개 국어 · 이모지 0 · 비한국어 한글 0 · 바로 아래 v400 카드', ok_n, det_n[:5])
check('⓪-7 v401 공지 핵심 항목 (한국어 — v406 부터 notices 전체에서 확인)',
      all(x in notices for x in ['2분할', '3분할', '예약 현황', 'HoneyWay', 'BeeChat', '핸즈프리', 'QR 스캔', '읽어주기', '포스', '작업 표시줄', '바로 예약']))
try:
    d_links = subprocess.run(['git', '-C', ROOT, 'diff', '--numstat', BASE_SHA, '--', 'links.html'], capture_output=True, text=True, timeout=20).stdout.strip()
except Exception:
    d_links = 'ERR'
check('⓪-8 links.html diff 0줄 (기준 %s)' % BASE_SHA[:8], d_links == '', d_links)
check('⓪-9 v401 모듈 로더 — v347-gems 에 v401Loader · v401-staff.js 로드 · index.html 인라인 코드 0',
      'v401Loader' in V347 and "files = ['v401-staff.js']" in V347 and 'v401-staff.js' not in html and 'v401StaffCss' not in html)

# v401-staff.js 정적 — API 경로·권한 키·에러 매핑·PATCH 전용
INFO_KEYS = ['name', 'description', 'region', 'address', 'localAddress', 'landmark', 'lat', 'lng', 'mapUrl', 'cancelPolicy', 'cancelCutoffHours', 'cancelNoRefund', 'noShowNotice', 'avgReplyMinutes', 'category', 'categoryLabel', 'couponText', 'hours', 'promoBenefitText', 'introBlocks', 'includedList', 'excludedList', 'preCheck', 'termsInfo', 'howToUse', 'promoVideo', 'promoVideoLink', 'promoVideoKind', 'heroEffect', 'heroSpeed', 'photos', 'cover', 'tz']
mi = re.search(r"var INFO_FIELDS = \[(.*?)\];", V401, re.S)
info_list = re.findall(r"'([A-Za-z]+)'", mi.group(1)) if mi else []
v401_nc = re.sub(r'/\*.*?\*/', '', V401, flags=re.S)
check('⓪-10 v401-staff.js 정적 — 직원 관리 API 4종 경로·메서드 · 권한 4키/기본값 · 에러 매핑 6종 · info 필드 33개 정확 · PUT 미사용',
      all(x in V401 for x in ["'/owner/shops/' + enc(shopId) + '/staff'", "apiFetch('GET'", "apiFetch('POST'", "apiFetch('PATCH'", "apiFetch('DELETE'",
                               "var PERM_KEYS = ['bookings', 'schedule', 'info', 'menu'];",
                               'var DEFAULT_PERMS = { bookings: true, schedule: true, info: false, menu: false };',
                               "e === 'account_not_found'", "e === 'cannot_add_owner'", "e === 'already_staff'", "e === 'staff_limit_reached'",
                               "e === 'bad_fields'", "e === 'rate_limited'", "e === 'permission_denied'", "e === 'owner_required'",
                               '등록된 계정을 찾을 수 없어요 (BeeChat ID 또는 구글 이메일 확인)', '사장님 본인은 추가할 수 없어요', '이미 등록된 직원이에요',
                               '직원은 최대 10명까지 등록할 수 있어요', '입력값을 확인해 주세요 · BeeChat ID 또는 이메일', '잠시 후 다시 시도해 주세요',
                               '권한이 꺼져 있어요', '사장님만 할 수 있어요', '직원으로 참여 중', '직원 관리'])
      and info_list == INFO_KEYS
      and "'PUT'" not in v401_nc and 'PUT' not in v401_nc)
check('⓪-11 v401-staff.js 정적 — 직원 저장은 PATCH /owner/shop 한 곳(staffSave) · 그룹 1개씩 · perm 꺼짐이면 요청 안 함 · 7개 국어 표',
      all(x in V401 for x in ["apiFetch('PATCH', '/owner/shop', payload)", 'function staffSave(body)', 'function tabPermKey', 'function permOf(key, shop)',
                               'function blocked(key)', 'function lockPanelHtml(tab)', 'function afterOwnerRender()', 'function openStaff()', 'function togglePerm(acctId, key)',
                               'function addStaff()', 'function delStaff(acctId)', 'var LANGS = [\'ko\', \'en\', \'ja\', \'zh\', \'th\', \'vi\', \'es\'];'])
      and V401.count("'permToggle'") >= 1 and V401.count('aria-checked') >= 1 and V401.count('role="switch"') >= 1)
check('⓪-12 v381 정적 — isServerStaff/tabLocked/syncOwnerRole/staffSave 훅 · 직원 헤더 배지 · 직원 공개박스 숨김 · v401 afterOwnerRender · v397 로컬직원 유지',
      all(x in V381 for x in ['function isServerStaff()', 'function staffPerm(key)', 'function tabLocked(tab)', 'function syncOwnerRole()',
                               'window.jb401Staff.staffSave(body)', '직원으로 참여 중', 'if (srvStaff) {', 'window.jb401Staff.afterOwnerRender()',
                               'function staffLockPanelHtml(tab)', 'if (tabLocked(\'basic\'))', 'if (tabLocked(\'sections\'))',
                               'if (isServerStaff() && !staffPerm(\'schedule\'))', 'function isStaffLocked() { return String(O.role || \'owner\') === \'staff\'; }']))
check('⓪-13 v389·v397 정적 — bookings 권한 꺼짐 차단(bookingsBlocked401) · applyLockUi 서버직원 제외 · v400/v399 유지',
      all(x in V389 for x in ['function bookingsBlocked401()', 'if (ok && bookingsBlocked401()) { setOwner(false); return; }', "a || !isLive() || bookingsBlocked401()"])
      and 'srvStaff401' in V397 and 'window.jb400OwnerPip' in V400 and ('v399UxCss' in rd(os.path.join(ROOT, 'modules/v399-ux.js'))))

# ============================================================================
#  공통 Mock · 시드 · 부트
# ============================================================================
MOCK_JS = r"""
() => {
  const st = window.__MOCK = { shops:{}, index:[], ownerShops:[], staffShops:[], isOwner:false, isStaff:false,
    staffPerms:{ bookings:true, schedule:true, info:false, menu:false },
    accounts:[], staff:{}, staffCalls:[], staffPosts:[], nextStaffErr:null, nextPatchErr:null, nextPutSchedErr:null,
    putCalls:0, patchCalls:[], putSchedCalls:0, schedCalls:0, bookingsCalls:0, deniedBookingsCalls:0, mixedGroups:0, permDenied:[],
    bookings:{}, order:[], rooms:{}, broom:{}, sched:{}, ch3Rooms:[], reqs:[], calls:[], mediaSeq:0, readCalls:[], actionCalls:[], roomPostCalls:[], bugOverwrite:0, mediaFail:0, forcePut:null, ownerMeDelay:0 };
  st.accounts = [
    { acctId:'ac_me', handle:'owner_me', email:'junseongwon544@gmail.com', name:'사장님' },
    { acctId:'ac_st1', handle:'staffone', email:'staff1@example.com', name:'직원하나' },
    { acctId:'ac_st2', handle:'stafftwo', email:'staff2@example.com', name:'직원둘' },
    { acctId:'ac_st3', handle:'staffthree', email:'staff3@example.com', name:'직원셋' },
    { acctId:'ac_st4', handle:'stafffour', email:'staff4@example.com', name:'직원넷' },
    { acctId:'ac_st5', handle:'stafffive', email:'staff5@example.com', name:'직원다섯' },
    { acctId:'ac_st6', handle:'staffsix', email:'staff6@example.com', name:'직원여섯' },
    { acctId:'ac_st7', handle:'staffseven', email:'staff7@example.com', name:'직원일곱' },
    { acctId:'ac_st8', handle:'staffeight', email:'staff8@example.com', name:'직원여덟' },
    { acctId:'ac_st9', handle:'staffnine', email:'staff9@example.com', name:'직원아홉' },
    { acctId:'ac_st10', handle:'stafften', email:'staff10@example.com', name:'직원열' },
    { acctId:'ac_st11', handle:'staffeleven', email:'staff11@example.com', name:'직원열하나' }
  ];
  const V401_GROUPS = {
    schedule: ['closedDates','allDayUnlimited'],
    menu: ['sections'],
    info: ['name','description','region','address','localAddress','landmark','lat','lng','mapUrl','cancelPolicy','cancelCutoffHours','cancelNoRefund','noShowNotice','avgReplyMinutes','category','categoryLabel','couponText','hours','promoBenefitText','introBlocks','includedList','excludedList','preCheck','termsInfo','howToUse','promoVideo','promoVideoLink','promoVideoKind','heroEffect','heroSpeed','photos','cover','tz']
  };
  const V401_OWNER_ONLY = ['status','ownerUid','staff','createNew','bizStatus'];
  const __of = window.fetch;
  function findAcct(idt) {
    idt = String(idt == null ? '' : idt).trim();
    if (!idt) return null;
    if (idt.charAt(0) === '@') {
      var h = idt.slice(1).toLowerCase();
      if (!/^[a-z0-9_]{4,12}$/.test(h)) return null;
      for (var i = 0; i < st.accounts.length; i++) if (st.accounts[i].handle === h) return st.accounts[i];
      return null;
    }
    if (idt.indexOf('@') > 0) {
      var e = idt.toLowerCase();
      for (var j = 0; j < st.accounts.length; j++) if (String(st.accounts[j].email || '').toLowerCase() === e) return st.accounts[j];
      return null;
    }
    var h2 = idt.toLowerCase();
    if (!/^[a-z0-9_]{4,12}$/.test(h2)) return null;
    for (var k = 0; k < st.accounts.length; k++) if (st.accounts[k].handle === h2) return st.accounts[k];
    return null;
  }
  function J(o, s){ return new Response(JSON.stringify(o), { status: s || 200, headers:{'Content-Type':'application/json'} }); }
  function staffArr(sid){ if (!st.staff[sid]) st.staff[sid] = []; return st.staff[sid]; }
  function staffListResp(sid){ var a = staffArr(sid); return { ok:true, shopId:sid, count:a.length, limit:10, staff: JSON.parse(JSON.stringify(a)) }; }
  window.fetch = function(url, opt){
    var u = String(url), method = ((opt && opt.method) || 'GET').toUpperCase();
    if (u.indexOf('https://june-bee-ai.junseongwon544.workers.dev') !== 0) return __of(url, opt);
    var body = {}; try { body = JSON.parse((opt && opt.body) || '{}'); } catch(e) {}
    var raw = u.replace('https://june-bee-ai.junseongwon544.workers.dev',''); var qi = raw.indexOf('?'); var p = (qi>=0?raw.slice(0,qi):raw).replace(/\/+$/,''); var qs = qi>=0?raw.slice(qi+1):'';
    function q(k){ var m = qs.match(new RegExp('(?:^|&)' + k + '=([^&]*)')); return m ? decodeURIComponent(m[1].replace(/\+/g,' ')) : ''; }
    function ov(s){ var o = JSON.parse(JSON.stringify(s||{})); o.city = o.region || o.city || ''; return o; }
    function ownerList(){
      var out = [];
      (st.ownerShops || []).forEach(function(id){ var s = st.shops[id]; if (!s) return; var o = ov(s); o.ownerUid = 'ac_me'; o.role = 'owner'; o.staffCount = staffArr(id).length; out.push(o); });
      return out;
    }
    function staffList(){
      var out = [];
      (st.staffShops || []).forEach(function(id){ var s = st.shops[id]; if (!s) return; var o = ov(s); o.ownerUid = 'ac_me'; o.role = 'staff'; o.perms = Object.assign({}, st.staffPerms); out.push(o); });
      return out;
    }
    function myShops(){ return ownerList().concat(staffList()); }

    /* ---------- 직원 관리 4종 ---------- */
    var mst = p.match(/^\/owner\/shops\/([^\/]+)\/staff$/);
    if (mst) {
      var sidS = decodeURIComponent(mst[1]);
      if (method === 'GET') {
        st.staffCalls.push({ m:'GET', shopId:sidS });
        if (st.isStaff || (!st.isOwner && !st.isStaff)) return Promise.resolve(J({ ok:false, error:'owner_required' }, 403));
        if (!st.shops[sidS]) return Promise.resolve(J({ ok:false, error:'not_found' }, 404));
        return Promise.resolve(J(staffListResp(sidS)));
      }
      if (method === 'POST') {
        st.staffCalls.push({ m:'POST', shopId:sidS, identifier: body.identifier });
        st.staffPosts.push({ identifier: body.identifier });
        if (st.isStaff) return Promise.resolve(J({ ok:false, error:'owner_required' }, 403));
        if (st.nextStaffErr) { var e0 = st.nextStaffErr; st.nextStaffErr = null; return Promise.resolve(J(e0.body, e0.status)); }
        var idt = String(body.identifier == null ? '' : body.identifier).trim();
        if (!idt) return Promise.resolve(J({ ok:false, error:'bad_fields', field:'identifier' }, 400));
        var acct = findAcct(idt);
        if (!acct) return Promise.resolve(J({ ok:false, error:'account_not_found' }, 404));
        if (acct.acctId === 'ac_me') return Promise.resolve(J({ ok:false, error:'cannot_add_owner' }, 400));
        var arrP = staffArr(sidS);
        for (var pi = 0; pi < arrP.length; pi++) if (arrP[pi].acctId === acct.acctId) return Promise.resolve(J({ ok:false, error:'already_staff' }, 409));
        if (arrP.length >= 10) return Promise.resolve(J({ ok:false, error:'staff_limit_reached', limit:10 }, 403));
        var mem = { acctId: acct.acctId, handle: acct.handle, email: acct.email, name: acct.name, addedAt: Date.now(), addedBy: 'ac_me', perms: { bookings:true, schedule:true, info:false, menu:false } };
        arrP.push(mem);
        var rp = staffListResp(sidS); rp.member = JSON.parse(JSON.stringify(mem));
        return Promise.resolve(J(rp));
      }
    }
    var msm = p.match(/^\/owner\/shops\/([^\/]+)\/staff\/([^\/]+)$/);
    if (msm) {
      var sidM = decodeURIComponent(msm[1]), acctM = decodeURIComponent(msm[2]);
      if (method === 'PATCH') {
        st.staffCalls.push({ m:'PATCH', shopId:sidM, acctId:acctM, perms: body.perms });
        if (st.isStaff) return Promise.resolve(J({ ok:false, error:'owner_required' }, 403));
        if (st.nextStaffErr) { var e1 = st.nextStaffErr; st.nextStaffErr = null; return Promise.resolve(J(e1.body, e1.status)); }
        var pm = body.perms;
        if (pm === undefined || pm === null || typeof pm !== 'object' || Array.isArray(pm)) return Promise.resolve(J({ ok:false, error:'bad_fields', field:'perms' }, 400));
        var keys = ['bookings','schedule','info','menu'];
        for (var ki = 0; ki < keys.length; ki++) if (keys[ki] in pm && typeof pm[keys[ki]] !== 'boolean') return Promise.resolve(J({ ok:false, error:'bad_fields', field:'perms.' + keys[ki] }, 400));
        var arrM = staffArr(sidM), foundM = null;
        for (var mi2 = 0; mi2 < arrM.length; mi2++) if (arrM[mi2].acctId === acctM) foundM = arrM[mi2];
        if (!foundM) return Promise.resolve(J({ ok:false, error:'staff_not_found' }, 404));
        for (var kj = 0; kj < keys.length; kj++) if (keys[kj] in pm) foundM.perms[keys[kj]] = !!pm[keys[kj]];
        var rpp = staffListResp(sidM); rpp.member = JSON.parse(JSON.stringify(foundM));
        return Promise.resolve(J(rpp));
      }
      if (method === 'DELETE') {
        st.staffCalls.push({ m:'DELETE', shopId:sidM, acctId:acctM });
        if (st.isStaff) return Promise.resolve(J({ ok:false, error:'owner_required' }, 403));
        if (st.nextStaffErr) { var e2 = st.nextStaffErr; st.nextStaffErr = null; return Promise.resolve(J(e2.body, e2.status)); }
        var arrD = staffArr(sidM), idxD = -1;
        for (var di = 0; di < arrD.length; di++) if (arrD[di].acctId === acctM) idxD = di;
        if (idxD < 0) return Promise.resolve(J({ ok:false, error:'staff_not_found' }, 404));
        arrD.splice(idxD, 1);
        var rd1 = staffListResp(sidM); rd1.removedAcctId = acctM;
        return Promise.resolve(J(rd1));
      }
    }

    if (p === '/owner/me' && method === 'GET') {
      st.calls.push('GET /owner/me');
      var arr = myShops();
      var rm = J({ ok:true, owner: arr.length > 0, ownerUid: st.isStaff ? 'ac_st1' : 'ac_me', shops: arr });
      if (st.ownerMeDelay > 0) return new Promise(function(res){ setTimeout(function(){ res(rm); }, st.ownerMeDelay); });
      return Promise.resolve(rm);
    }
    if (p === '/owner/shops' && method === 'GET') {
      st.calls.push('GET /owner/shops');
      var arrS = myShops();
      return Promise.resolve(J({ ok:true, shops:arrS, count:arrS.length }));
    }
    if (p === '/owner/shop' && method === 'PUT') {
      st.reqs.push({ m:method, p:p, body: body });
      if (st.isStaff) { st.putCalls++; return Promise.resolve(J({ ok:false, error:'owner_required', field:'shop' }, 403)); }
      if (st.forcePut) { var fp = st.forcePut; st.forcePut = null; return Promise.resolve(J(fp.body || { ok:false, error:'bad_fields' }, fp.status || 400)); }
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
      st.patchCalls.push({ body: JSON.parse(JSON.stringify(body)), staff: !!st.isStaff });
      var sp2 = st.shops[body.shopId]; if (!sp2) return Promise.resolve(J({ ok:false, error:'not_found' }, 404));
      if (st.nextPatchErr) { var pe = st.nextPatchErr; st.nextPatchErr = null; return Promise.resolve(J(pe.body, pe.status)); }
      if (st.isStaff) {
        var keys2 = Object.keys(body); var usedGrp = {};
        for (var k1i = 0; k1i < keys2.length; k1i++) {
          var k1 = keys2[k1i]; if (k1 === 'shopId') continue;
          if (V401_OWNER_ONLY.indexOf(k1) >= 0) return Promise.resolve(J({ ok:false, error:'owner_required', field:k1 }, 403));
          var g1 = '';
          if (V401_GROUPS.schedule.indexOf(k1) >= 0) g1 = 'schedule';
          else if (V401_GROUPS.menu.indexOf(k1) >= 0) g1 = 'menu';
          else if (V401_GROUPS.info.indexOf(k1) >= 0) g1 = 'info';
          else return Promise.resolve(J({ ok:false, error:'bad_fields', field:k1 }, 400));
          if (!st.staffPerms[g1]) { st.permDenied.push({ field:k1, perm:g1 }); return Promise.resolve(J({ ok:false, error:'permission_denied', permission:g1 }, 403)); }
          usedGrp[g1] = 1;
        }
        st.lastPatchGroups = Object.keys(usedGrp);
        if (st.lastPatchGroups.length > 1) st.mixedGroups++;
      }
      for (var k3 in body) { if (k3 !== 'shopId') sp2[k3] = body[k3]; }
      sp2.updatedAt = Date.now();
      var shOut = ov(sp2); delete shOut.role; delete shOut.perms;   /* 응답 shop 에 role/perms 가 빠져 와도 클라이언트가 유지해야 한다 */
      return Promise.resolve(J({ ok:true, id: body.shopId, status: sp2.status || 'active', cover: sp2.cover || '', closedDates: sp2.closedDates || [], shop: shOut }));
    }
    if (p === '/owner/shop' && method === 'GET') {
      var sidG = q('shopId') || (st.ownerShops[0] || st.staffShops[0] || '');
      var sg = st.shops[sidG]; if (!sg) return Promise.resolve(J({ ok:false, error:'not_found' }, 404));
      var og = ov(sg);
      if (st.isStaff) { og.role = 'staff'; og.perms = Object.assign({}, st.staffPerms); }
      return Promise.resolve(J({ ok:true, shop: og }));
    }
    if (p === '/owner/media' && method === 'POST') {
      st.reqs.push({ m:method, p:p, body: { shopId: body.shopId, dataLen: String(body.dataUrl||'').length } });
      if (st.isStaff && !st.staffPerms.info) { st.mediaDenied = (st.mediaDenied||0) + 1; return Promise.resolve(J({ ok:false, error:'permission_denied', permission:'info' }, 403)); }
      var fn = 'm' + (++st.mediaSeq) + '.webp';
      var murl = 'https://june-bee-ai.junseongwon544.workers.dev/media/shops/' + body.shopId + '/' + fn;
      return Promise.resolve(J({ ok:true, id:'m_' + st.mediaSeq, shopId: body.shopId, key: 'shops/' + body.shopId + '/' + fn, url: murl, contentType:'image/webp', size: 1234 }));
    }
    if (p === '/owner/bookings' && method === 'GET') {
      st.bookingsCalls++;
      if (st.isStaff && !st.staffPerms.bookings) { st.deniedBookingsCalls++; return Promise.resolve(J({ ok:false, error:'permission_denied', permission:'bookings' }, 403)); }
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
      st.putSchedCalls++;
      st.reqs.push({ m:method, p:p, body: body });
      if (st.isStaff && !st.staffPerms.schedule) return Promise.resolve(J({ ok:false, error:'permission_denied', permission:'schedule' }, 403));
      if (st.nextPutSchedErr) { var se = st.nextPutSchedErr; st.nextPutSchedErr = null; return Promise.resolve(J(se.body, se.status)); }
      var d5 = (body.dates && body.dates[0]) || {};
      st.sched[body.shopId + '|' + body.sectionId + '|' + d5.date] = { shopId:body.shopId, sectionId:body.sectionId, date:d5.date, slots:d5.slots||[] };
      return Promise.resolve(J({ ok:true, savedDays:1 }));
    }
    if (p === '/shops' && method === 'GET') {
      var list = st.index.map(function(id){ return st.shops[id]; }).filter(function(s){ return s && s.status === 'active' && st.staffShops.indexOf(s.shopId) < 0; }).map(function(s){ var o = ov(s); o.ownerUid = s.ownerUid || ''; o.photos = (s.photos||[]).slice(); o.cover = s.cover || (s.photos||[])[0] || ''; o.introBlocks = s.introBlocks || []; return o; });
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
      if (st.isStaff && !st.staffPerms.schedule) st.schedGetWhileOff = (st.schedGetWhileOff||0) + 1;
      var sid7 = decodeURIComponent(msch[1]), sec7 = q('sectionId'), f7 = q('from'), t7 = q('to'); var out7 = [];
      for (var k7 in st.sched) { if (k7.indexOf(sid7 + '|') === 0 && (!sec7 || k7.indexOf(sid7 + '|' + sec7 + '|') === 0)) { var d7 = st.sched[k7]; if ((!f7 || d7.date >= f7) && (!t7 || d7.date <= t7)) out7.push(JSON.parse(JSON.stringify(d7))); } }
      return Promise.resolve(J({ ok:true, shopId:sid7, sectionId:sec7, days: out7 }));
    }
    if (p === '/bookings/mine' && method === 'GET') { return Promise.resolve(J({ ok:true, items: [], count: 0 })); }
    if (p === '/ch3/rooms' && method === 'GET') { return Promise.resolve(J({ ok:true, items: [], counts:{ requests:0, unread:0, rooms:0 } })); }
    if (p === '/ch3/profile' && method === 'GET') { return Promise.resolve(J({ ok:true, profile:{ uid:'ac_me', handle:'owner_me', name:'사장님', photo:'', tagline:'' }, uid:'ac_me', handle:'owner_me', name:'사장님' })); }
    if (p === '/ch3/profile/handle' && method === 'GET') { return Promise.resolve(J({ ok:true, handle:'owner_me', uid:'ac_me' })); }
    if (p === '/ch3/friends' && method === 'GET') { return Promise.resolve(J({ ok:true, items:[], count:0 })); }
    if (p === '/ch3/friends/requests' && method === 'GET') { return Promise.resolve(J({ ok:true, items:[], count:0, incoming:[], outgoing:[] })); }
    if (p === '/ch3/friends/recommended' && method === 'GET') { return Promise.resolve(J({ ok:true, items:[], count:0 })); }
    var mrm = p.match(/^\/booking-rooms\/([^\/]+)\/messages$/);
    if (mrm && method === 'GET') {
      var rid = decodeURIComponent(mrm[1]);
      if (st.isStaff && !st.staffPerms.bookings) { st.deniedRoomCalls = (st.deniedRoomCalls||0) + 1; return Promise.resolve(J({ ok:false, error:'permission_denied', permission:'bookings' }, 403)); }
      var rmr = st.broom[rid] || { seq:0, messages:[] };
      var bk = null; for (var bi in st.rooms) { if (st.rooms[bi].roomId === rid) { bk = st.bookings[st.rooms[bi].bookingId]; break; } }
      var role = 'user';
      if (st.isStaff) role = 'owner';
      else if (bk && bk.ownerUid === 'ac_me' && st.isOwner) role = 'owner';
      else if (bk && bk.userUid === 'ac_me') role = 'user';
      return Promise.resolve(J({ ok:true, roomId:rid, role:role, messages: JSON.parse(JSON.stringify(rmr.messages)), booking: bk ? JSON.parse(JSON.stringify(bk)) : null, shopName: bk ? bk.shopName : '', shopId: bk ? bk.shopId : '', status: bk ? bk.status : '', closed: false, readOnly:false, seq: rmr.seq || 0 }));
    }
    var mrd = p.match(/^\/booking-rooms\/([^\/]+)\/read$/);
    if (mrd && method === 'POST') { st.readCalls.push(decodeURIComponent(mrd[1])); st.reqs.push({ m:method, p:p, body:body }); return Promise.resolve(J({ ok:true, read:true })); }
    if (mrm && method === 'POST') {
      var ridP = decodeURIComponent(mrm[1]);
      st.roomPostCalls.push({ rid: ridP, text: body.text });
      if (st.isStaff && !st.staffPerms.bookings) return Promise.resolve(J({ ok:false, error:'permission_denied', permission:'bookings' }, 403));
      var rmp = st.broom[ridP] || (st.broom[ridP] = { seq:0, messages:[] });
      rmp.seq = (rmp.seq || 0) + 1;
      var msgP = { id: 'bm_s' + rmp.seq, seq: rmp.seq, at: Date.now(), role: st.isStaff ? 'owner' : 'user', type:'text', text: String(body.text || '') };
      rmp.messages.push(msgP);
      return Promise.resolve(J({ ok:true, message: msgP, seq: rmp.seq }));
    }
    var mact = p.match(/^\/bookings\/([^\/]+)\/action$/);
    if (mact && method === 'POST') {
      st.actionCalls.push({ id: decodeURIComponent(mact[1]), body: body });
      if (st.isStaff && !st.staffPerms.bookings) return Promise.resolve(J({ ok:false, error:'permission_denied', permission:'bookings' }, 403));
      var bka = st.bookings[decodeURIComponent(mact[1])] || null;
      if (bka) { if (body.action === 'accept') bka.status = 'approved'; else if (body.action === 'reject') bka.status = 'rejected'; else if (body.action === 'complete') bka.status = 'completed'; else if (body.action === 'cancel') bka.status = 'cancelled'; }
      return Promise.resolve(J({ ok:true, booking: bka ? JSON.parse(JSON.stringify(bka)) : null, roomId: bka ? bka.roomId : '', push: '' }));
    }
    if (p === '/shop/image-search' && method === 'POST') {
      st.calls.push('POST /shop/image-search');
      var lr = st.lensResp || { ok:false, error:'no_result' };
      return Promise.resolve(J(lr));
    }
    if (p === '/shop/status' && method === 'GET') { return Promise.resolve(J({ ok:true, aliexpress:{ configured:true } })); }
    return Promise.resolve(J({ ok:false, error:'not_found' }, 404));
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
  st.isStaff = !!(cfg && cfg.staff);
  if (cfg && cfg.perms) st.staffPerms = Object.assign({ bookings:true, schedule:true, info:false, menu:false }, cfg.perms);
  mk('shp_my','ac_me','방콕 지겹소','massage','방콕',{ photos:PH.slice(0,3), cover:PH[0], sections:[sec('my')], introBlocks:[{type:'text',text:'내 가게 소개 글입니다.',font:'gothic',size:'md'}] });
  mk('shp_staff','ac_me','스태프 지점','massage','방콕',{ photos:[PH[1]], cover:PH[1], sections:[sec('st','마사지')], introBlocks:[{type:'text',text:'스태프 지점 소개 글입니다.',font:'gothic',size:'md'}], address:'방콕 스태프 번지' });
  mk('shp_bkk','ac_other_bkk','방콕 리조트 스파','massage','방콕',{ lat:13.7373, lng:100.56, sections:[sec('b1','마사지')] });
  if (cfg && cfg.owner) { st.ownerShops = ['shp_my']; st.index = ['shp_my','shp_bkk']; }
  else if (cfg && cfg.staff) { st.staffShops = ['shp_staff']; st.ownerShops = []; st.index = ['shp_bkk']; }
  else { st.staffShops = []; st.ownerShops = []; st.index = ['shp_bkk']; }
  if (cfg && cfg.owner) {
    st.staff['shp_my'] = [
      { acctId:'ac_st1', handle:'staffone', email:'staff1@example.com', name:'직원하나', addedAt: now-200000, addedBy:'ac_me', perms:{ bookings:true, schedule:true, info:false, menu:false } },
      { acctId:'ac_st2', handle:'stafftwo', email:'staff2@example.com', name:'직원둘', addedAt: now-150000, addedBy:'ac_me', perms:{ bookings:false, schedule:true, info:true, menu:true } }
    ];
    bk('bk_req1','br_req1',{ shopId:'shp_my', shopName:'방콕 지겹소', userUid:'ac_guest1', userCard:{ name:'박손님', tagline:'방콕 여행 중' }, status:'requested', time:'10:00', partySize:2 });
    st.broom['br_req1'] = { seq:1, messages:[ { id:'bm_r1', seq:1, at:now-5000, role:'user', type:'text', text:'안녕하세요 예약 문의드려요' } ] };
  }
  if (cfg && cfg.staff) {
    bk('bk_st1','br_st1',{ shopId:'shp_staff', shopName:'스태프 지점', ownerUid:'ac_me', userUid:'ac_guest9', userCard:{ name:'이손님', tagline:'스태프 테스트' }, status:'requested', time:'10:00', partySize:2 });
    st.broom['br_st1'] = { seq:2, messages:[
      { id:'bm_st1', seq:1, at:now-6000, role:'user', type:'text', text:'2명 예약 문의드려요' },
      { id:'bm_st2', seq:2, at:now-4000, role:'owner', type:'text', text:'네 확인해 드릴게요' }
    ] };
    st.staff['shp_staff'] = [];
  }
  for (var k=0;k<8;k++){
    st.sched['shp_bkk|sec_b1|'+pd(k)] = { shopId:'shp_bkk', sectionId:'sec_b1', date:pd(k), slots:[{time:'10:00',capacity:5,reserved:0,open:true}] };
    st.sched['shp_my|sec_my|'+pd(k)] = { shopId:'shp_my', sectionId:'sec_my', date:pd(k), slots:[{time:'10:00',capacity:5,reserved:1,open:true},{time:'11:00',capacity:5,reserved:0,open:true}] };
    st.sched['shp_staff|sec_st|'+pd(k)] = { shopId:'shp_staff', sectionId:'sec_st', date:pd(k), slots:[{time:'10:00',capacity:5,reserved:1,open:true},{time:'11:00',capacity:5,reserved:0,open:true}] };
  }
  st.calls = []; st.reqs = []; st.staffCalls = []; st.staffPosts = []; st.patchCalls = []; st.readCalls = []; st.roomPostCalls = []; st.actionCalls = [];
  st.putCalls = 0; st.putSchedCalls = 0; st.bookingsCalls = 0; st.deniedBookingsCalls = 0; st.mixedGroups = 0; st.permDenied = [];
  return 'seeded';
}
""".replace('__PH__', PH_JSON)

BRIDGE = r"""
(() => {
  window.__vib=[]; window.__opened=[]; window.__sttCalls=[]; window.__sttStop=0;
  try{ navigator.vibrate=function(p){ window.__vib.push(p); return true; }; }catch(e){}
  const base = { ping:()=>'ok', isOnline:()=>true, hasMicPermission:()=>true, getAudioRoute:()=>JSON.stringify({route:'SPEAKER'}), isDebugBuild:()=>true, isIgnoringBatteryOptimizations:()=>true, loadAllPrefs:()=>'{}', savePref:()=>true, appToken:()=>'apptok_v401', beechatNotifMode:()=>'sound', beechatNotifSound:()=>'clean', beechatAllNotify:()=>true, beechatGoogleClientId:()=>'', beechatFcmToken:()=>'', beechatPushDrain:()=>'[]', getAudioDiag:()=>'{}', hasNotificationPermission:()=>true, requestNotificationPermission:()=>true, hapticFeedback:()=>{ window.__vib.push('native'); return true; }, openExternal:(u)=>{ window.__opened.push(String(u)); return true; }, openInAppBrowser:(u,t)=>{ window.__opened.push(String(u)); return true; }, openInAppBrowserLang:(u,t,l)=>{ window.__opened.push(String(u)); return true; },
    startListening:(lang, cont, interim)=>{ window.__sttCalls.push({lang:lang, cont:cont, interim:interim}); return true; },
    stopListening:()=>{ window.__sttStop++; return true; }, cancelListening:()=>{ window.__sttStop++; return true; }, speechAvailable:()=>true, hasDeepgramKey:()=>false, setBeechatVoiceBasic:()=>true };
  window.AndroidBridge = new Proxy(base, { get(t,p){ if(p in t) return t[p]; if(typeof p==='string' && p.startsWith('__')) return undefined; return function(){ return ''; }; } });
  window.AndroidNative = { ok:true, tts:true, sr:true, translate:true, openInAppBrowser:(u)=>{window.__opened.push(String(u));return true;}, openInAppBrowserLang:(u)=>{window.__opened.push(String(u));return true;}, openExternalUrl:(u)=>{window.__opened.push(String(u));return true;} };
  window.__jb375GateBypass = 1;
})();
"""
INIT_JS = ("try{localStorage.setItem('ui_lang_v1','ko');localStorage.setItem('jb_ch3_session','sess_v401_0123456789abcdef');"
           "localStorage.setItem('jb318_tier','premium');localStorage.setItem('jb180_seen_v1','1');localStorage.setItem('jb271_tr_manual_done','1');"
           "localStorage.setItem('jb271_as_manual_done','1');localStorage.setItem('jb271_asst_manual_done','1');localStorage.setItem('jb265_first_seen_v1','1');"
           "localStorage.setItem('jb265_first_notice_v1','1');localStorage.setItem('jb310_coach_done_v1','1');localStorage.setItem('jb310_coach_n_v1','3');"
           "localStorage.setItem('ai_onboard_done_v1','1');localStorage.setItem('jb342_qr_hint_v1','1');localStorage.setItem('jb381_promo_v2','{\"posts\":[]}');"
           "localStorage.setItem('jb382_nudge_done','1');localStorage.setItem('jb389_owner_win_pref_v1', JSON.stringify({closed:false}));}catch(e){}")

APIW = 'https://june-bee-ai.junseongwon544.workers.dev'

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
        pg.wait_for_timeout(1600)
    return pg, errs, cerrs

def dismiss_nudge(pg):
    try:
        pg.evaluate("() => { var m=document.getElementById('v382NudgeModal'); if (m && !m.hidden) { var bs=Array.from(m.querySelectorAll('button')); var b=bs.find(x=>/나중에/.test(x.textContent)); if (b) b.click(); else m.hidden=true; } }")
    except Exception: pass

def shot(pg, name):
    dismiss_nudge(pg)
    pg.screenshot(path=os.path.join(SHOTS, name))

def J(pg, js, arg=None):
    return json.loads(pg.evaluate(js, arg) if arg is not None else pg.evaluate(js))

def toast_txt(pg):
    return pg.evaluate("() => { var t=document.getElementById('v397Toast'); return t ? String(t.textContent||'') : ''; }")

def overlap(a, b):
    if not a or not b: return False
    return not (a['r'] <= b['x'] or b['r'] <= a['x'] or a['b'] <= b['y'] or b['b'] <= a['y'])

ALI_PRODUCTS = [
    {'title': '휴대용 초음파 캐비테이션 고주파 미용기 3in1', 'imageUrl': 'https://ae01.alicdn.com/kf/test1.jpg', 'price': 12300, 'originalPrice': 25000, 'currency': 'KRW',
     'url': 'https://www.aliexpress.com/item/1005001.html', 'affiliateUrl': 'https://s.click.aliexpress.com/e/_test1', 'shopName': 'Beauty Store', 'orders': 1234, 'rating': 4.8},
    {'title': '무선 전동 코 세정기', 'imageUrl': 'https://ae01.alicdn.com/kf/test2.jpg', 'price': 9900, 'currency': 'KRW',
     'url': 'https://www.aliexpress.com/item/1005002.html', 'affiliateUrl': 'https://s.click.aliexpress.com/e/_test2', 'shopName': 'Nasal Shop', 'orders': 0, 'rating': 0}
]
def lens_payload(ali_status='ok', ali_products=None, with_product=True):
    p = {'ok': True, 'model': 'gemini-test', 'latencyMs': 820,
         'links': [{'store': 'amazon', 'label': '아마존', 'url': 'https://www.amazon.com/s?k=ultrasonic+cavitation'}]}
    if with_product:
        p['product'] = {'name': '초음파 캐비테이션 고주파 미용기', 'brand': 'BEAUTY', 'category': '뷰티', 'confidence': 0.92, 'features': ['초음파', '고주파', '휴대용']}
        p['queries'] = {'ko': '초음파 캐비테이션 고주파 미용기', 'en': 'ultrasonic cavitation device'}
    if ali_status is not None:
        p['aliStatus'] = ali_status
        p['aliError'] = '' if ali_status == 'ok' else ('forced_' + ali_status)
    if ali_products is not None:
        p['aliProducts'] = ali_products
    return p

# ============================================================================
#  Playwright QA — v401
# ============================================================================
with sync_playwright() as p:
    env = dict(os.environ); env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    br = p.chromium.launch(headless=True, env=env, executable_path=EXE, args=['--allow-file-access-from-files', '--autoplay-policy=no-user-gesture-required'])

    # ========================================================================
    #  ① 오너 390 — 106번 직원 관리 + 56번 권한 토글
    # ========================================================================
    print('\n[① 오너 390 — 직원 관리 입구 · 목록 · 등록 · 오류 매핑 · 권한 토글 · 삭제 · 10명 한도]')
    c1 = new_ctx(br, 390, 844)
    pg1, errs1, cerrs1 = boot(c1, {'owner': True}, owner_boot=True)
    pg1.wait_for_timeout(1200)
    # v404: 폰에서는 포스 2분할이 먼저 뜬다 → 분할을 풀고 작업 표시줄 [오너 모드]로 오너 모달을 연다
    pg1.evaluate("() => { try { window.jb402TabletDesktop.exitSplit(true); if (document.getElementById('v381OwnerModal').hidden) window.jb402TabletDesktop.dockAction('owner'); } catch(e) {} }")
    pg1.wait_for_timeout(600)

    a0 = J(pg1, r"""() => {
      var om = document.getElementById('v381OwnerModal');
      var en = document.getElementById('v401StaffEntry');
      var r = en ? en.getBoundingClientRect() : null;
      return JSON.stringify({
        modalOpen: !!om && !om.hidden, step: jb381.owner.state().step,
        entry: !!en, entryTxt: en ? en.innerText : '', entryVisible: !!(r && r.width > 0 && r.height > 0),
        cnt: (document.getElementById('v401StaffEntryCnt') || {}).textContent || '',
        staffBadge: !!document.getElementById('v401StaffBadge'), staffModeCls: document.documentElement.classList.contains('v401StaffMode'),
        pip: !!(window.jb400OwnerPip && jb400OwnerPip.state().authed), hwWin: (function(){ var w=document.getElementById('v400HwWin'); return !!w && !w.hidden; })(),
        mod: !!(window.jb401Staff && window.jb401Staff.version === 401)
      });
    }""")
    hwst1 = pg1.evaluate("() => jb400OwnerPip.state().hw.state")
    check('①-1 오너 모드 → 「직원 관리」 입구 보임(2/10) · 직원 배지/직원모드 아님 · v400 HoneyWay 창 유지(v405 폰: 예약 대화 칸이면 최소화 상태) · v401 모듈 로드',
          a0['modalOpen'] and a0['step'] == 'home' and a0['entry'] and a0['entryVisible'] and '직원 관리' in a0['entryTxt'] and '2/10' in a0['cnt']
          and (not a0['staffBadge']) and (not a0['staffModeCls']) and a0['pip'] and (a0['hwWin'] or hwst1 == 'min') and a0['mod'], (a0, hwst1))

    pg1.evaluate("() => { document.getElementById('v401StaffEntry').click(); }")
    pg1.wait_for_timeout(700)
    a1 = J(pg1, r"""() => {
      var m = document.getElementById('v401StaffModal');
      var rows = Array.from(document.querySelectorAll('#v401StaffList .v401StaffRow'));
      return JSON.stringify({
        open: !!m && !m.hidden, countTxt: (document.getElementById('v401StaffCount')||{}).textContent || '',
        rows: rows.map(function(r){
          var tg = Array.from(r.querySelectorAll('.v401PermToggle')).map(function(b){ return { perm: b.getAttribute('data-perm'), on: b.getAttribute('aria-checked') === 'true', role: b.getAttribute('role'), txt: b.textContent.trim() }; });
          return { acct: r.getAttribute('data-acct'), name: (r.querySelector('.v401StaffName')||{}).textContent, who: (r.querySelector('.v401StaffWho')||{}).textContent, tg: tg };
        }),
        addDisabled: document.getElementById('v401StaffAddBtn').disabled, limitHidden: document.getElementById('v401StaffLimitNote').hidden,
        errHidden: document.getElementById('v401StaffErr').hidden
      });
    }""")
    ok_rows = (len(a1['rows']) == 2 and a1['rows'][0]['acct'] == 'ac_st1' and a1['rows'][0]['name'] == '직원하나' and '@staffone' in a1['rows'][0]['who']
               and [t['txt'] for t in a1['rows'][0]['tg']] == ['예약 응대', '시간표', '기본 정보', '섹션·품목']
               and [t['on'] for t in a1['rows'][0]['tg']] == [True, True, False, False]
               and [t['on'] for t in a1['rows'][1]['tg']] == [False, True, True, True]
               and all(t['role'] == 'switch' for t in a1['rows'][0]['tg']))
    check('①-2 직원 관리 시트 열림 · 「등록된 직원 2 / 10」 · 2명 · 4권한 토글 라벨/초기 on·off(기본 bookings·schedule ON, info·menu OFF) · role=switch',
          a1['open'] and '2 / 10' in a1['countTxt'] and ok_rows and (not a1['addDisabled']) and a1['limitHidden'] and a1['errHidden'], a1)
    shot(pg1, 'v401_owner_staff_manage_390.png')

    # --- 권한 토글 4종: 바뀐 키 하나만 PATCH ---
    def click_toggle(pg, acct, perm):
        pg.evaluate("(a) => { var b = document.querySelector('.v401PermToggle[data-acct=\"' + a.acct + '\"][data-perm=\"' + a.perm + '\"]'); if (b) b.click(); }", {'acct': acct, 'perm': perm})
        pg.wait_for_timeout(450)

    click_toggle(pg1, 'ac_st1', 'info')      # off -> on
    click_toggle(pg1, 'ac_st1', 'bookings')  # on -> off
    click_toggle(pg1, 'ac_st1', 'schedule')  # on -> off
    click_toggle(pg1, 'ac_st1', 'menu')      # off -> on
    t1 = J(pg1, r"""() => {
      var st = window.__MOCK;
      var calls = st.staffCalls.filter(function(c){ return c.m === 'PATCH'; });
      var row = document.querySelector('#v401StaffList .v401StaffRow[data-acct="ac_st1"]');
      var tg = row ? Array.from(row.querySelectorAll('.v401PermToggle')).map(function(b){ return b.getAttribute('data-perm') + ':' + (b.getAttribute('aria-checked') === 'true' ? '1' : '0'); }) : [];
      return JSON.stringify({ calls: calls, states: tg, msg: (document.getElementById('v401StaffMsg')||{}).textContent || '', err: (document.getElementById('v401StaffErr')||{}).textContent || '', errHidden: document.getElementById('v401StaffErr').hidden });
    }""")
    expect_keys = [c['perms'] for c in t1['calls']]
    check('①-3 권한 토글 4종 → PATCH 4회 · 매번 바뀐 키 1개만({info:true},{bookings:false},{schedule:false},{menu:true}) · 행 상태 반영 · 메시지 "권한을 켰어요"',
          len(t1['calls']) == 4 and expect_keys == [{'info': True}, {'bookings': False}, {'schedule': False}, {'menu': True}]
          and all(c['shopId'] == 'shp_my' and c['acctId'] == 'ac_st1' for c in t1['calls'])
          and t1['states'] == ['bookings:0', 'schedule:0', 'info:1', 'menu:1'] and t1['msg'] == '권한을 켰어요' and t1['errHidden'], t1)
    # 토글 성공 메시지 — 켬/끔 문구가 바뀌는지 (bookings 를 다시 켜고 끈다)
    click_toggle(pg1, 'ac_st1', 'bookings')  # off -> on
    m_on = pg1.evaluate("() => (document.getElementById('v401StaffMsg')||{}).textContent || ''")
    click_toggle(pg1, 'ac_st1', 'bookings')  # on -> off
    m_off = pg1.evaluate("() => (document.getElementById('v401StaffMsg')||{}).textContent || ''")
    check('①-3b 토글 켬 → "권한을 켰어요" · 끔 → "권한을 껐어요" (키 1개씩 PATCH 유지)',
          m_on == '권한을 켰어요' and m_off == '권한을 껐어요', (m_on, m_off))

    # --- @handle 등록 ---
    pg1.fill('#v401StaffInput', '@staffthree')
    pg1.evaluate("() => { document.getElementById('v401StaffAddBtn').click(); }")
    pg1.wait_for_timeout(500)
    b1 = J(pg1, r"""() => {
      var st = window.__MOCK;
      return JSON.stringify({ posts: st.staffPosts.slice(), count: (document.getElementById('v401StaffCount')||{}).textContent || '',
        names: Array.from(document.querySelectorAll('#v401StaffList .v401StaffName')).map(function(n){ return n.textContent; }),
        msg: (document.getElementById('v401StaffMsg')||{}).textContent || '', input: document.getElementById('v401StaffInput').value,
        entry: (document.getElementById('v401StaffEntryCnt')||{}).textContent || '' });
    }""")
    check('①-4 @handle(@staffthree) 등록 → POST {identifier:"@staffthree"} · 목록 3명 · 「등록된 직원 3 / 10」 · 메시지 "직원을 등록했어요 · 직원셋" · 입력창 비움',
          len(b1['posts']) == 1 and b1['posts'][0]['identifier'] == '@staffthree' and '3 / 10' in b1['count'] and len(b1['names']) == 3
          and '직원셋' in b1['names'] and '직원을 등록했어요' in b1['msg'] and b1['input'] == '' and '3/10' in b1['entry'], b1)

    # --- 이메일(대문자) 등록 ---
    pg1.fill('#v401StaffInput', 'STAFF4@EXAMPLE.COM')
    pg1.evaluate("() => { document.getElementById('v401StaffAddBtn').click(); }")
    pg1.wait_for_timeout(500)
    b2 = J(pg1, r"""() => { var st = window.__MOCK; return JSON.stringify({ posts: st.staffPosts.slice(), count: (document.getElementById('v401StaffCount')||{}).textContent || '', names: Array.from(document.querySelectorAll('#v401StaffList .v401StaffName')).map(function(n){ return n.textContent; }) }); }""")
    check('①-5 구글 이메일 대소문자 무관 등록(STAFF4@EXAMPLE.COM) → 계정 찾아 4명 · POST 원문 그대로 전송',
          len(b2['posts']) == 2 and b2['posts'][1]['identifier'] == 'STAFF4@EXAMPLE.COM' and '4 / 10' in b2['count'] and '직원넷' in b2['names'], b2)

    # --- 오류 매핑 ---
    def try_add(pg, val, wait=450):
        pg.fill('#v401StaffInput', val)
        pg.evaluate("() => { document.getElementById('v401StaffAddBtn').click(); }")
        pg.wait_for_timeout(wait)
        return J(pg, r"""() => { var e=document.getElementById('v401StaffErr'); var m=document.getElementById('v401StaffMsg'); return JSON.stringify({ err: e && !e.hidden ? e.textContent : '', msg: m && !m.hidden ? m.textContent : '', count: (document.getElementById('v401StaffCount')||{}).textContent || '', posts: window.__MOCK.staffPosts.length }); }""")

    e1 = try_add(pg1, '@nobody99')
    check('①-6 없는 계정 → 404 account_not_found 매핑 "등록된 계정을 찾을 수 없어요 (BeeChat ID 또는 구글 이메일 확인)" · 목록 불변',
          e1['err'] == '등록된 계정을 찾을 수 없어요 (BeeChat ID 또는 구글 이메일 확인)' and '4 / 10' in e1['count'], e1)
    e2 = try_add(pg1, '@owner_me')
    check('①-7 사장님 본인(@owner_me) → 400 cannot_add_owner 매핑 "사장님 본인은 추가할 수 없어요"',
          e2['err'] == '사장님 본인은 추가할 수 없어요' and '4 / 10' in e2['count'], e2)
    shot(pg1, 'v401_owner_staff_add_error_390.png')
    e3 = try_add(pg1, '@staffone')
    check('①-8 중복(@staffone) → 409 already_staff 매핑 "이미 등록된 직원이에요"', e3['err'] == '이미 등록된 직원이에요', e3)
    posts_before_empty = pg1.evaluate("() => window.__MOCK.staffPosts.length")
    e4 = try_add(pg1, '   ')
    posts_after_empty = pg1.evaluate("() => window.__MOCK.staffPosts.length")
    check('①-9 빈 입력 → 클라이언트 차단 "입력값을 확인해 주세요 · BeeChat ID 또는 이메일" · POST 추가 0',
          e4['err'] == '입력값을 확인해 주세요 · BeeChat ID 또는 이메일' and posts_after_empty == posts_before_empty, (e4, posts_before_empty, posts_after_empty))

    pg1.evaluate("() => { window.__MOCK.nextStaffErr = { status: 403, body: { ok:false, error:'staff_limit_reached', limit: 10 } }; }")
    e5 = try_add(pg1, '@stafffive')
    check('①-10 강제 403 staff_limit_reached → "직원은 최대 10명까지 등록할 수 있어요"', e5['err'] == '직원은 최대 10명까지 등록할 수 있어요', e5)
    pg1.evaluate("() => { window.__MOCK.nextStaffErr = { status: 400, body: { ok:false, error:'bad_fields', field:'identifier' } }; }")
    e6 = try_add(pg1, 'bad id')
    check('①-11 강제 400 bad_fields → "입력값을 확인해 주세요 · BeeChat ID 또는 이메일"', e6['err'] == '입력값을 확인해 주세요 · BeeChat ID 또는 이메일', e6)
    pg1.evaluate("() => { window.__MOCK.nextStaffErr = { status: 429, body: { ok:false, error:'rate_limited' } }; }")
    e7 = try_add(pg1, '@stafffive')
    check('①-12 강제 429 rate_limited → "잠시 후 다시 시도해 주세요"', e7['err'] == '잠시 후 다시 시도해 주세요', e7)

    # --- 삭제: 1탭 → 확인 → 취소 / 확정 ---
    pg1.evaluate("() => { document.querySelector('#v401StaffList .v401StaffRow[data-acct=\"ac_st2\"] .v401DelBtn').click(); }")
    pg1.wait_for_timeout(350)
    d1 = J(pg1, r"""() => { var box = document.querySelector('#v401StaffList .v401DelConfirm'); return JSON.stringify({ box: !!box, txt: box ? box.innerText : '', dels: window.__MOCK.staffCalls.filter(function(c){ return c.m==='DELETE'; }).length, rows: document.querySelectorAll('#v401StaffList .v401StaffRow').length }); }""")
    check('①-13 삭제 1탭 → 확인 박스("정말 삭제할까요? 삭제하면 바로 권한이 회수돼요") · 아직 DELETE 0',
          d1['box'] and '정말 삭제할까요' in d1['txt'] and '권한이 회수' in d1['txt'] and d1['dels'] == 0 and d1['rows'] == 4, d1)
    pg1.evaluate("() => { document.querySelector('#v401StaffList .v401DelConfirm .v401DelNo').click(); }")
    pg1.wait_for_timeout(300)
    d2 = J(pg1, r"""() => { return JSON.stringify({ box: !!document.querySelector('#v401StaffList .v401DelConfirm'), dels: window.__MOCK.staffCalls.filter(function(c){ return c.m==='DELETE'; }).length, rows: document.querySelectorAll('#v401StaffList .v401StaffRow').length }); }""")
    check('①-14 확인 박스 [취소] → 닫힘 · DELETE 0 · 그대로 4명', (not d2['box']) and d2['dels'] == 0 and d2['rows'] == 4, d2)
    pg1.evaluate("() => { document.querySelector('#v401StaffList .v401StaffRow[data-acct=\"ac_st2\"] .v401DelBtn').click(); }")
    pg1.wait_for_timeout(300)
    pg1.evaluate("() => { document.querySelector('#v401StaffList .v401DelConfirm .v401DelYes').click(); }")
    pg1.wait_for_timeout(500)
    d3 = J(pg1, r"""() => { var st = window.__MOCK; var dl = st.staffCalls.filter(function(c){ return c.m==='DELETE'; }); var names = Array.from(document.querySelectorAll('#v401StaffList .v401StaffName')).map(function(n){ return n.textContent; });
      return JSON.stringify({ dels: dl, names: names, count: (document.getElementById('v401StaffCount')||{}).textContent || '', msg: (document.getElementById('v401StaffMsg')||{}).textContent || '', box: !!document.querySelector('#v401StaffList .v401DelConfirm'), entry: (document.getElementById('v401StaffEntryCnt')||{}).textContent || '' }); }""")
    check('①-15 확인 [삭제] → DELETE /owner/shops/shp_my/staff/ac_st2 1회 · 행 제거(3명) · 「3 / 10」 · 메시지 "직원을 삭제했어요 · 권한을 바로 회수했어요"',
          len(d3['dels']) == 1 and d3['dels'][0]['acctId'] == 'ac_st2' and len(d3['names']) == 3 and 'ac_st2' not in [x for x in ['ac_st2'] if x in []]
          and '3 / 10' in d3['count'] and '직원을 삭제했어요 · 권한을 바로 회수했어요' in d3['msg'] and (not d3['box']) and '3/10' in d3['entry'], d3)

    # --- 10명 한도: 10명 채우면 등록 비활성 + 한도 안내 ---
    pg1.evaluate(r"""() => {
      var st = window.__MOCK; var a = [];
      for (var i = 1; i <= 10; i++) a.push({ acctId: 'ac_st' + i, handle: 'staff' + (['one','two','three','four','five','six','seven','eight','nine','ten'][i-1]), email: 'staff' + i + '@example.com', name: '직원' + i, addedAt: Date.now(), addedBy: 'ac_me', perms: { bookings: i % 2 === 0, schedule: true, info: false, menu: false } });
      st.staff['shp_my'] = a;
      jb401Staff.reload();
    }""")
    pg1.wait_for_timeout(600)
    l1 = J(pg1, r"""() => { var posts = window.__MOCK.staffPosts.length; var inp = document.getElementById('v401StaffInput'); var btn = document.getElementById('v401StaffAddBtn'); var ln = document.getElementById('v401StaffLimitNote');
      var d = { count: (document.getElementById('v401StaffCount')||{}).textContent || '', rows: document.querySelectorAll('#v401StaffList .v401StaffRow').length, addDisabled: btn.disabled, inputDisabled: inp.disabled, limitHidden: ln.hidden, limitTxt: ln.textContent, posts: posts };
      try { jb401Staff.addStaff(); } catch(e) {}
      d.postsAfter = window.__MOCK.staffPosts.length;
      return JSON.stringify(d); }""")
    pg1.wait_for_timeout(250)
    l1b = J(pg1, r"""() => JSON.stringify({ posts: window.__MOCK.staffPosts.length, err: (document.getElementById('v401StaffErr')||{}).textContent || '' })""")
    check('①-16 10명 도달 → 「등록된 직원 10 / 10」 · 등록 버튼·입력창 disabled · 한도 안내 표시 · 추가 호출해도 POST 0',
          '10 / 10' in l1['count'] and l1['rows'] == 10 and l1['addDisabled'] and l1['inputDisabled'] and (not l1['limitHidden']) and '최대 10명' in l1['limitTxt']
          and l1b['posts'] == l1['posts'] and l1['postsAfter'] == l1['posts'], (l1, l1b))

    # 시트 닫기 → 오너 모달 유지
    pg1.evaluate("() => { document.getElementById('v401StaffClose').click(); }")
    pg1.wait_for_timeout(300)
    c1b = J(pg1, r"""() => JSON.stringify({ sheet: !document.getElementById('v401StaffModal').hidden, modal: !document.getElementById('v381OwnerModal').hidden, staffBadge: !!document.getElementById('v401StaffBadge'), modeCls: document.documentElement.classList.contains('v401StaffMode') })""")
    check('①-17 시트 닫힘 → 오너 모달 유지 · 직원 배지/직원 모드 없음', (not c1b['sheet']) and c1b['modal'] and (not c1b['staffBadge']) and (not c1b['modeCls']), c1b)
    check('① 페이지 pageerror 0 · console error 0', len(errs1) == 0 and len(cerrs1) == 0, (errs1[:3], cerrs1[:3]))
    c1.close()

    # ========================================================================
    #  ② 직원 A(bookings:true · schedule:true · info:false · menu:false) 390
    # ========================================================================
    print('\n[② 직원 A(bookings·schedule ON / info·menu OFF) 390 — 직원 화면 · 잠긴 탭 · 시간표 편집 · 예약 응대]')
    c2 = new_ctx(br, 390, 844)
    pg2, errs2, cerrs2 = boot(c2, {'staff': True, 'perms': {'bookings': True, 'schedule': True, 'info': False, 'menu': False}}, owner_boot=True)
    pg2.wait_for_timeout(1300)
    pg2.evaluate("() => { try { window.jb402TabletDesktop.exitSplit(true); if (document.getElementById('v381OwnerModal').hidden) window.jb402TabletDesktop.dockAction('owner'); } catch(e) {} }")
    pg2.wait_for_timeout(600)

    s0 = J(pg2, r"""() => {
      var O = jb381.owner.state(); var om = document.getElementById('v381OwnerModal');
      var tabs = Array.from(document.querySelectorAll('#v393OwnerTabs .v381Tab')).map(function(b){ var tag = b.querySelector('.v401TabTag'); return { tab: b.getAttribute('data-tab'), locked: b.classList.contains('v401TabLocked'), tag: tag ? tag.textContent : '', aria: b.getAttribute('aria-disabled') || '' }; });
      var badge = document.getElementById('v401StaffBadge');
      return JSON.stringify({ modal: !!om && !om.hidden, step: O.step, role: O.role, shopRole: O.shop && O.shop.role, tab: O.tab,
        badge: badge ? badge.textContent : '', badgeVisible: !!(badge && badge.getBoundingClientRect().width > 0),
        add: !!document.getElementById('v393BranchAdd'), roleSeg: !!document.getElementById('v397RoleSeg'), lockBtn: !!document.getElementById('v397LockBtn'), pub: !!document.getElementById('v392PublishBox'),
        entry: !!document.getElementById('v401StaffEntry'), tabs: tabs,
        openWin: !!document.getElementById('v389OpenWinBtn'), note: (document.getElementById('v401StaffNote')||{}).textContent || '',
        save: !!document.getElementById('v381OwnerSave'), slots: document.querySelectorAll('#v381OwnerSlots .v381SlotRow').length,
        staffModeCls: document.documentElement.classList.contains('v401StaffMode'), noBookingsCls: document.documentElement.classList.contains('v401NoBookings') });
    }""")
    check('②-1 직원 계정 오너 모드 → 직원 뷰 · "직원으로 참여 중" 배지 · O.role=staff · 권한 있는 3. 시간표 탭부터 시작',
          s0['modal'] and s0['step'] == 'home' and s0['role'] == 'staff' and s0['shopRole'] == 'staff' and s0['tab'] == 'schedule'
          and s0['badge'] == '직원으로 참여 중' and s0['badgeVisible'] and s0['staffModeCls'] and (not s0['noBookingsCls']), s0)
    check('②-2 사장님 전용 숨김 — + 가게 추가 · 직원|사장 역할/PIN · 공개 상태 박스(내려두기/삭제) · 직원 관리 입구 없음',
          (not s0['add']) and (not s0['roleSeg']) and (not s0['lockBtn']) and (not s0['pub']) and (not s0['entry']), s0)
    tb = {t['tab']: t for t in s0['tabs']}
    check('②-3 탭 — 1. 기본 정보 · 2. 섹션·품목 잠김(v401TabLocked + "권한 꺼짐") · 3. 시간표 허용 · 직원 안내 문구',
          tb.get('basic', {}).get('locked') and tb.get('basic', {}).get('tag') == '권한 꺼짐' and tb.get('basic', {}).get('aria') == 'true'
          and tb.get('sections', {}).get('locked') and tb.get('sections', {}).get('tag') == '권한 꺼짐'
          and (not tb.get('schedule', {}).get('locked')) and tb.get('schedule', {}).get('tag') == ''
          and '직원 권한' in s0['note'] and '시간표' in s0['note'] and s0['save'] and s0['slots'] > 0 and s0['openWin'], (tb, s0))
    shot(pg2, 'v401_staff_schedule_locked_tabs_390.png')

    # 잠긴 탭 클릭 → 권한이 꺼져 있어요 패널 (입력 없음)
    pg2.evaluate("() => { document.querySelector('#v393OwnerTabs .v381Tab[data-tab=\"basic\"]').click(); }")
    pg2.wait_for_timeout(500)
    s1 = J(pg2, r"""() => { var b = document.getElementById('v381OwnerBody'); var p = document.getElementById('v401LockPanel');
      return JSON.stringify({ tab: b ? b.getAttribute('data-tab') : '', panel: !!p, txt: p ? p.innerText : '', perm: p ? p.getAttribute('data-perm') : '',
        nameInput: !!document.getElementById('v381OBName'), inputs: b ? b.querySelectorAll('input,select,textarea,button').length : -1, save: !!document.getElementById('v381OBBasicSave'), note: !!document.getElementById('v401StaffNote') }); }""")
    check('②-4 1. 기본 정보 탭(권한 꺼짐) → 「권한이 꺼져 있어요」 잠금 패널만 · 편집 입력/저장 버튼 0 · 기본 정보 안내 문구',
          s1['tab'] == 'basic' and s1['panel'] and '권한이 꺼져 있어요' in s1['txt'] and '기본 정보' in s1['txt'] and s1['perm'] == 'info'
          and (not s1['nameInput']) and s1['inputs'] == 0 and (not s1['save']) and (not s1['note']), s1)
    shot(pg2, 'v401_staff_lock_panel_390.png')

    pg2.evaluate("() => { document.querySelector('#v393OwnerTabs .v381Tab[data-tab=\"sections\"]').click(); }")
    pg2.wait_for_timeout(450)
    s2 = J(pg2, r"""() => { var p = document.getElementById('v401LockPanel'); var b = document.getElementById('v381OwnerBody');
      return JSON.stringify({ panel: !!p, txt: p ? p.innerText : '', perm: p ? p.getAttribute('data-perm') : '', secSave: !!document.getElementById('v381OSecSave'), inputs: b ? b.querySelectorAll('input,select,textarea,button').length : -1 }); }""")
    check('②-5 2. 섹션·품목 탭(권한 꺼짐) → 잠금 패널 "권한이 꺼져 있어요 · 섹션·품목" · 입력/저장 버튼 0',
          s2['panel'] and '권한이 꺼져 있어요' in s2['txt'] and '섹션·품목' in s2['txt'] and s2['perm'] == 'menu' and (not s2['secSave']) and s2['inputs'] == 0, s2)

    # 시간표 탭으로 복귀 → 편집 가능 + 저장
    pg2.evaluate("() => { document.querySelector('#v393OwnerTabs .v381Tab[data-tab=\"schedule\"]').click(); }")
    pg2.wait_for_timeout(600)
    s3 = J(pg2, r"""() => JSON.stringify({ tab: jb381.owner.state().tab, save: !!document.getElementById('v381OwnerSave'), slots: document.querySelectorAll('#v381OwnerSlots .v381SlotRow').length, panel: !!document.getElementById('v401LockPanel'), note: (document.getElementById('v401StaffNote')||{}).textContent || '' })""")
    check('②-6 3. 시간표 탭 복귀 → 편집 가능(슬롯 rows · 시간표 저장 버튼 · 직원 안내)',
          s3['tab'] == 'schedule' and s3['save'] and s3['slots'] > 0 and (not s3['panel']) and '시간표' in s3['note'], s3)

    pg2.evaluate("() => { var c = document.querySelector('#v381OwnerSlots .v381SlotCap'); if (c) c.value = '7'; document.getElementById('v381OwnerSave').click(); }")
    pg2.wait_for_timeout(700)
    pg2.wait_for_timeout(900)
    s4 = J(pg2, r"""() => { var st = window.__MOCK; var lastReq = st.reqs.filter(function(r){ return r.m === 'PUT' && r.p === '/owner/schedule'; }).pop();
      return JSON.stringify({ putSched: st.putSchedCalls, putCalls: st.putCalls, note: (document.getElementById('v381OwnerNote')||{}).textContent || '', gtoast: (document.getElementById('v408GreenToast')||{}).textContent || '', step: jb381.owner.state().step, cap: lastReq ? (lastReq.body.dates[0].slots[0].capacity) : -1, tab: jb381.owner.state().tab }); }""")
    check('②-7 (v408) 시간표 저장 → PUT /owner/schedule 1회(capacity 7) · PUT /owner/shop 0회 · 초록 "저장되었습니다." 토스트 + 자동 미리 보기 · 시간표 탭 유지',
          s4['putSched'] == 1 and s4['putCalls'] == 0 and s4['cap'] == 7 and s4['gtoast'] == '저장되었습니다.' and s4['step'] == 'preview' and s4['tab'] == 'schedule', s4)
    # v408: 자동 미리 보기 → [← 오너 모드로 돌아가기] 로 시간표 편집 복귀
    pg2.evaluate("() => { var b = document.getElementById('v381OwnerBackBtn'); if (b) b.click(); }"); pg2.wait_for_timeout(900)
    pg2.evaluate(r'''() => { document.querySelector('#v393OwnerTabs .v381Tab[data-tab="schedule"]').click(); }'''); pg2.wait_for_timeout(1300)

    # 이날 휴무 → PATCH closedDates (schedule 그룹) 만
    pg2.evaluate("() => { var cb = document.getElementById('v393DayOff'); if (cb) { cb.checked = true; cb.dispatchEvent(new Event('change', { bubbles: true })); } }")
    pg2.wait_for_timeout(900)
    s5 = J(pg2, r"""() => { var st = window.__MOCK; var pc = st.patchCalls.slice(-1)[0] || null;
      return JSON.stringify({ patches: st.patchCalls.length, keys: pc ? Object.keys(pc.body).sort() : [], groups: st.lastPatchGroups || [], putCalls: st.putCalls, putSched: st.putSchedCalls, mixed: st.mixedGroups, denied: st.permDenied.length }); }""")
    check('②-8 이날 휴무 → PATCH /owner/shop {shopId, closedDates} 딱 스케줄 그룹만 · PUT /owner/shop 0 · 그룹 섞임 0',
          s5['patches'] >= 1 and s5['keys'] == ['closedDates', 'shopId'] and s5['groups'] == ['schedule'] and s5['putCalls'] == 0 and s5['mixed'] == 0 and s5['denied'] == 0, s5)

    # 사장님 전용 export 호출 차단 (status 변경 PATCH)
    pg2.evaluate("() => { jb381.api.ownerShopPatch({ shopId: 'shp_staff', status: 'paused' }); }")
    pg2.wait_for_timeout(350)
    s6 = J(pg2, r"""() => { var st = window.__MOCK; return JSON.stringify({ patches: st.patchCalls.length, toast: (document.getElementById('v397Toast')||{}).textContent || '', putCalls: st.putCalls }); }""")
    check('②-9 직원이 사장님 전용 status PATCH 를 불러도 요청 0 · "사장님만 할 수 있어요" 토스트',
          s6['patches'] == s5['patches'] and '사장님만 할 수 있어요' in s6['toast'] and s6['putCalls'] == 0, s6)

    # 예약 응대 (bookings ON) — 예약 현황 창 · PIP 창 · 대화방 role owner
    pg2.evaluate("() => { try { window.jb389OwnerWin.checkAuth(true); } catch(e) {} }")
    pg2.wait_for_timeout(1200)
    s7 = J(pg2, r"""() => { var W = jb389OwnerWin.state(); var hw = document.getElementById('v400HwWin');
      return JSON.stringify({ isOwner: jb389OwnerWin.isOwner(), bookings: (W.bookings || []).length, shopId: W.shopId,
        pipAuthed: jb400OwnerPip.state().authed, hwOpen: !!hw && !hw.hidden, hwSt: jb400OwnerPip.state().hw.state, hwTxt: (document.getElementById('v400HwBody')||{}).innerText || '',
        bookingsCalls: window.__MOCK.bookingsCalls, denied: window.__MOCK.deniedBookingsCalls, noBookingsCls: document.documentElement.classList.contains('v401NoBookings') }); }""")
    check('②-10 bookings ON → 예약 현황 창 열림(예약 1건 로드) · 직원도 v400 HoneyWay PIP 창 사용(v405 폰: 예약 대화 칸이면 최소화 상태 허용) · 차단 호출 0',
          s7['isOwner'] and s7['bookings'] == 1 and s7['shopId'] == 'shp_staff' and s7['pipAuthed'] and (s7['hwOpen'] or s7['hwSt'] == 'min')
          and s7['bookingsCalls'] >= 1 and s7['denied'] == 0 and (not s7['noBookingsCls']), s7)

    pg2.evaluate("() => { jb381.room.open('br_st1'); }")
    pg2.wait_for_timeout(900)
    s8 = J(pg2, r"""() => { var RM = jb381.room.state(); var rm = document.getElementById('v381RoomModal');
      return JSON.stringify({ open: !!rm && !rm.hidden, role: RM.role, msgs: (RM.messages || []).length, seq: RM.seq, rmOpen: RM.roomId,
        mine: document.querySelectorAll('#v381RoomModal .v393RoomMsg.mine').length, total: document.querySelectorAll('#v381RoomModal .v393RoomMsg').length,
        acceptBtn: !!document.getElementById('v381RoomAccept'), title: (document.getElementById('v393RoomTitle')||{}).textContent || '',
        readCalls: window.__MOCK.readCalls.slice() }); }""")
    check('②-11 직원 예약 대화방(br_st1) → role "owner" · 내 메시지 우측(.mine) 정렬 · 승낙/거절 버튼 · 읽음 처리',
          s8['open'] and s8['role'] == 'owner' and s8['msgs'] >= 2 and s8['mine'] >= 1 and s8['total'] >= 2 and s8['acceptBtn']
          and 'br_st1' in s8['readCalls'], s8)
    pg2.fill('#v381RoomText', '네 2명 가능합니다')
    pg2.evaluate("() => { document.getElementById('v381RoomSend').click(); }")
    pg2.wait_for_timeout(900)
    s9 = J(pg2, r"""() => { var RM = jb381.room.state(); var last = (RM.messages || [])[(RM.messages || []).length - 1] || {};
      return JSON.stringify({ posted: window.__MOCK.roomPostCalls.slice(), lastRole: last.role, lastText: last.text, mine: document.querySelectorAll('#v381RoomModal .v393RoomMsg.mine').length }); }""")
    check('②-12 직원 답장 전송 → 서버가 role "owner" 메시지 반환 · 대화방에 내 메시지(.mine)로 표시',
          len(s9['posted']) == 1 and s9['posted'][0]['text'] == '네 2명 가능합니다' and s9['lastRole'] == 'owner' and s9['lastText'] == '네 2명 가능합니다' and s9['mine'] >= 2, s9)
    pg2.evaluate("() => { var b = document.querySelector('#v381RoomModal [data-v381-act=\"closeRoom\"]'); if (b) b.click(); }")
    pg2.wait_for_timeout(400)

    # 서버 permission_denied 강제(시간표 PUT) → 중앙 매핑 토스트
    pg2.evaluate("() => { window.__MOCK.nextPutSchedErr = { status: 403, body: { ok:false, error:'permission_denied', permission:'schedule' } }; var c = document.querySelector('#v381OwnerSlots .v381SlotCap'); if (c) c.value = '9'; document.getElementById('v381OwnerSave').click(); }")
    pg2.wait_for_timeout(700)
    s10 = J(pg2, r"""() => JSON.stringify({ note: (document.getElementById('v381OwnerNote')||{}).textContent || '', toast: (document.getElementById('v397Toast')||{}).textContent || '', putCalls: window.__MOCK.putCalls, err: window.__MOCK.nextPutSchedErr })""")
    check('②-13 서버가 403 permission_denied(schedule) → "권한이 꺼져 있어요" 토스트·노트 · PUT /owner/shop 0',
          '권한이 꺼져 있어요' in s10['note'] and '권한이 꺼져 있어요' in s10['toast'] and s10['putCalls'] == 0 and s10['err'] is None, s10)
    check('② 페이지 pageerror 0 · console error 0', len(errs2) == 0 and len(cerrs2) == 0, (errs2[:3], cerrs2[:3]))
    c2.close()

    # ========================================================================
    #  ③ 직원 B(bookings:false · schedule:true · info:true · menu:false) 390
    # ========================================================================
    print('\n[③ 직원 B(bookings OFF · info ON) 390 — 예약 응대 차단 · 기본 정보 편집 → PATCH /owner/shop(info 만)]')
    c3 = new_ctx(br, 390, 844)
    pg3, errs3, cerrs3 = boot(c3, {'staff': True, 'perms': {'bookings': False, 'schedule': True, 'info': True, 'menu': False}}, owner_boot=True)
    pg3.wait_for_timeout(1700)

    t0 = J(pg3, r"""() => {
      var O = jb381.owner.state(); var W = jb389OwnerWin.state();
      return JSON.stringify({ noBookingsCls: document.documentElement.classList.contains('v401NoBookings'), openWin: !!document.getElementById('v389OpenWinBtn'),
        v389Owner: W.owner, isOwner: jb389OwnerWin.isOwner(), bookingsCalls: window.__MOCK.bookingsCalls, denied: window.__MOCK.deniedBookingsCalls,
        pipAuthed: jb400OwnerPip.state().authed, hwOpen: (function(){ var w=document.getElementById('v400HwWin'); return !!w && !w.hidden; })(),
        hwNote: (document.getElementById('v401HwLockNote')||{}).textContent || '',
        reserveDisp: (function(){ var b=document.getElementById('v400HwReserveBtn'); return b ? getComputedStyle(b).display : 'absent'; })(),
        chatDisp: (function(){ var b=document.getElementById('v400HwChatBtn'); return b ? getComputedStyle(b).display : 'absent'; })(),
        tab: O.tab, role: O.role, openMini: (function(){ try { return jb389OwnerWin.openMini(); } catch(e) { return 'err'; } })() });
    }""")
    check('③-1 bookings OFF 직원 → html.v401NoBookings · 예약 현황 입구 없음 · v389 owner OFF · 예약 조회 요청 0 · PIP 창은 뜨되 예약 현황/대화 버튼 숨김 + 안내',
          t0['noBookingsCls'] and (not t0['openWin']) and (not t0['v389Owner']) and (not t0['isOwner']) and t0['bookingsCalls'] == 0 and t0['denied'] == 0
          and t0['pipAuthed'] and t0['hwOpen'] and '예약 응대 권한이 꺼져 있어요' in t0['hwNote']
          and t0['reserveDisp'] == 'none' and t0['chatDisp'] == 'none' and t0['openMini'] is False, t0)

    pg3.evaluate("() => { jb381.room.open('br_st1'); }")
    pg3.wait_for_timeout(400)
    t1b = J(pg3, r"""() => { var rm = document.getElementById('v381RoomModal'); var st = window.__MOCK; return JSON.stringify({ toast: (document.getElementById('v397Toast')||{}).textContent || '', roomOpen: !!rm && !rm.hidden, deniedRoom: st.deniedRoomCalls || 0, bookingsCalls: st.bookingsCalls }); }""")
    check('③-2 차단된 예약 대화방 열기 → false · "권한이 꺼져 있어요" 토스트 · 대화방 안 열림 · 요청 0',
          '권한이 꺼져 있어요' in t1b['toast'] and (not t1b['roomOpen']) and t1b['deniedRoom'] == 0 and t1b['bookingsCalls'] == 0, t1b)

    pg3.evaluate("() => { document.querySelector('#v393OwnerTabs .v381Tab[data-tab=\"basic\"]').click(); }")
    pg3.wait_for_timeout(500)
    t2 = J(pg3, r"""() => JSON.stringify({ tab: jb381.owner.state().tab, name: !!document.getElementById('v381OBName'), photoAdd: !!document.getElementById('v381PhotoAddLabel'),
      save: !!document.getElementById('v381OBBasicSave'), panel: !!document.getElementById('v401LockPanel'), note: (document.getElementById('v401StaffNote')||{}).textContent || '' })""")
    check('③-3 1. 기본 정보 탭(info ON) → 편집 가능 — 가게 이름 입력 · 사진 추가 · 저장 버튼 · 안내 "기본 정보"',
          t2['tab'] == 'basic' and t2['name'] and t2['photoAdd'] and t2['save'] and (not t2['panel']) and '기본 정보' in t2['note'], t2)
    shot(pg3, 'v401_staff_basic_info_390.png')

    pg3.evaluate("() => { var i = document.getElementById('v381OBName'); if (i) i.value = '스태프 수정 지점'; document.getElementById('v381OBBasicSave').click(); }")
    pg3.wait_for_timeout(1400)
    t3 = J(pg3, r"""() => {
      var st = window.__MOCK; var pc = st.patchCalls.slice(-1)[0] || null; var body = pc ? pc.body : {};
      var keys = Object.keys(body).sort();
      var INFO = jb401Staff.INFO_FIELDS;
      var extra = keys.filter(function(k){ return k !== 'shopId' && INFO.indexOf(k) < 0; });
      return JSON.stringify({ patches: st.patchCalls.length, isPatch: !!(st.patchCalls.length), keys: keys, extra: extra, name: body.name,
        groups: st.lastPatchGroups || [], mixed: st.mixedGroups, putCalls: st.putCalls, note: (document.getElementById('v381OwnerNote')||{}).textContent || '',
        formName: jb381.owner.state().form.name, shopRole: jb381.owner.state().shop.role, shopPerms: jb381.owner.state().shop.perms,
        hasSections: ('sections' in body), hasStatus: ('status' in body), hasBiz: ('bizStatus' in body), hasClosed: ('closedDates' in body), hasAllDay: ('allDayUnlimited' in body), hasCity: ('city' in body),
        gtoast: (document.getElementById('v408GreenToast')||{}).textContent || '', tab: jb381.owner.state().tab, toast: (document.getElementById('v397Toast')||{}).textContent || '', errNote: document.getElementById('v381OwnerNote').className });
    }""")
    check('③-4 기본 정보 저장 → PATCH /owner/shop · 키 = shopId + info 그룹만(extra 0 · sections/status/bizStatus/closedDates/allDayUnlimited/city 없음) · PUT /owner/shop 0회 · "저장되었습니다" · 이름 반영 · 직원 신원 유지',
          t3['patches'] >= 1 and t3['extra'] == [] and t3['name'] == '스태프 수정 지점' and t3['groups'] == ['info'] and t3['mixed'] == 0 and t3['putCalls'] == 0
          and ('저장되었습니다' in t3['note'] or t3['gtoast'] == '저장되었습니다.') and t3['tab'] == 'basic' and t3['formName'] == '스태프 수정 지점'
          and (not t3['hasSections']) and (not t3['hasStatus']) and (not t3['hasBiz']) and (not t3['hasClosed']) and (not t3['hasAllDay']) and (not t3['hasCity'])
          and t3['shopRole'] == 'staff' and 'name' in t3['keys'] and 'photos' in t3['keys'], t3)

    pg3.evaluate("() => { document.querySelector('#v393OwnerTabs .v381Tab[data-tab=\"sections\"]').click(); }")
    pg3.wait_for_timeout(450)
    t4 = J(pg3, r"""() => { var p = document.getElementById('v401LockPanel'); var b = document.getElementById('v381OwnerBody'); return JSON.stringify({ panel: !!p, txt: p ? p.innerText : '', inputs: b ? b.querySelectorAll('input,select,textarea,button').length : -1, secSave: !!document.getElementById('v381OSecSave') }); }""")
    check('③-5 2. 섹션·품목 탭(menu OFF) → 잠금 패널 "권한이 꺼져 있어요 · 섹션·품목" · 입력 0',
          t4['panel'] and '권한이 꺼져 있어요' in t4['txt'] and '섹션·품목' in t4['txt'] and t4['inputs'] == 0 and (not t4['secSave']), t4)

    pg3.evaluate("() => { document.querySelector('#v393OwnerTabs .v381Tab[data-tab=\"schedule\"]').click(); }")
    pg3.wait_for_timeout(600)
    t5 = J(pg3, r"""() => JSON.stringify({ save: !!document.getElementById('v381OwnerSave'), slots: document.querySelectorAll('#v381OwnerSlots .v381SlotRow').length, panel: !!document.getElementById('v401LockPanel') })""")
    check('③-6 3. 시간표 탭(schedule ON) → 편집 가능', t5['save'] and t5['slots'] > 0 and (not t5['panel']), t5)
    check('③ 페이지 pageerror 0 · console error 0', len(errs3) == 0 and len(cerrs3) == 0, (errs3[:3], cerrs3[:3]))
    c3.close()

    # ========================================================================
    #  ④ 직원 C(bookings:true · schedule:false · info:false · menu:true) 390
    # ========================================================================
    print('\n[④ 직원 C(menu ON · schedule OFF) 390 — 섹션·품목 편집 → PATCH /owner/shop(sections) · error 토스트]')
    c4 = new_ctx(br, 390, 844)
    pg4, errs4, cerrs4 = boot(c4, {'staff': True, 'perms': {'bookings': True, 'schedule': False, 'info': False, 'menu': True}}, owner_boot=True)
    pg4.wait_for_timeout(1300)

    u0 = J(pg4, r"""() => { var O = jb381.owner.state(); return JSON.stringify({ tab: O.tab, save: !!document.getElementById('v381OSecSave'), panel: !!document.getElementById('v401LockPanel'), note: (document.getElementById('v401StaffNote')||{}).textContent || '', openWin: !!document.getElementById('v389OpenWinBtn'),
      btns: document.querySelectorAll('#v381OwnerBody .v381BtnSm,#v381OwnerBody .v381BtnPri').length }); }""")
    check('④-1 menu ON 직원 → 2. 섹션·품목 탭 자동 시작 · 편집 가능(저장 버튼) · 예약 응대 입구 있음',
          u0['tab'] == 'sections' and u0['save'] and (not u0['panel']) and '섹션·품목' in u0['note'] and u0['openWin'], u0)

    pg4.evaluate("() => { document.getElementById('v381OSecSave').click(); }")
    pg4.wait_for_timeout(800)
    u1 = J(pg4, r"""() => { var st = window.__MOCK; var pc = st.patchCalls.slice(-1)[0] || null; return JSON.stringify({ patches: st.patchCalls.length, keys: pc ? Object.keys(pc.body).sort() : [], groups: st.lastPatchGroups || [], mixed: st.mixedGroups, putCalls: st.putCalls, gtoast: (document.getElementById('v408GreenToast')||{}).textContent || '', tab: jb381.owner.state().tab, note: (document.getElementById('v381OwnerNote')||{}).textContent || '', secLen: pc ? (pc.body.sections||[]).length : -1, shopRole: jb381.owner.state().shop.role }); }""")
    check('④-2 섹션·품목 저장 → PATCH /owner/shop {shopId, sections} 만 · PUT /owner/shop 0회 · "저장되었습니다." · 직원 신원 유지',
          u1['patches'] >= 1 and u1['keys'] == ['sections', 'shopId'] and u1['groups'] == ['menu'] and u1['mixed'] == 0 and u1['putCalls'] == 0
          and ('저장되었습니다' in u1['note'] or u1['gtoast'] == '저장되었습니다.') and u1['tab'] == 'sections' and u1['secLen'] == 1 and u1['shopRole'] == 'staff', u1)

    # 서버 permission_denied 강제 (PATCH 403 permission_denied menu)
    pg4.evaluate("() => { window.__MOCK.nextPatchErr = { status: 403, body: { ok:false, error:'permission_denied', permission:'menu' } }; document.getElementById('v381OSecSave').click(); }")
    pg4.wait_for_timeout(700)
    u2 = J(pg4, r"""() => JSON.stringify({ note: (document.getElementById('v381OwnerNote')||{}).textContent || '', toast: (document.getElementById('v397Toast')||{}).textContent || '', putCalls: window.__MOCK.putCalls })""")
    check('④-3 서버 403 permission_denied(menu) → 노트·토스트 "권한이 꺼져 있어요" · PUT /owner/shop 0',
          '권한이 꺼져 있어요' in u2['note'] and '권한이 꺼져 있어요' in u2['toast'] and u2['putCalls'] == 0, u2)

    pg4.evaluate("() => { window.__MOCK.nextPatchErr = { status: 403, body: { ok:false, error:'owner_required', field:'status' } }; document.getElementById('v381OSecSave').click(); }")
    pg4.wait_for_timeout(700)
    u3 = J(pg4, r"""() => JSON.stringify({ note: (document.getElementById('v381OwnerNote')||{}).textContent || '', toast: (document.getElementById('v397Toast')||{}).textContent || '', putCalls: window.__MOCK.putCalls })""")
    check('④-4 서버 403 owner_required → 노트·토스트 "사장님만 할 수 있어요" · PUT /owner/shop 0',
          '사장님만 할 수 있어요' in u3['note'] and '사장님만 할 수 있어요' in u3['toast'] and u3['putCalls'] == 0, u3)

    pg4.evaluate("() => { document.querySelector('#v393OwnerTabs .v381Tab[data-tab=\"schedule\"]').click(); }")
    pg4.wait_for_timeout(450)
    u4 = J(pg4, r"""() => { var p = document.getElementById('v401LockPanel'); var b = document.getElementById('v381OwnerBody'); return JSON.stringify({ panel: !!p, txt: p ? p.innerText : '', save: !!document.getElementById('v381OwnerSave'), slots: document.querySelectorAll('#v381OwnerSlots .v381SlotRow').length, inputs: b ? b.querySelectorAll('input,select,textarea,button').length : -1 }); }""")
    check('④-5 3. 시간표 탭(schedule OFF) → 잠금 패널 "권한이 꺼져 있어요 · 시간표" · 저장 버튼/입력 0',
          u4['panel'] and '권한이 꺼져 있어요' in u4['txt'] and '시간표' in u4['txt'] and (not u4['save']) and u4['slots'] == 0 and u4['inputs'] == 0, u4)

    u5s = pg4.evaluate(r"""async () => { var d = new Date(); var ds = d.getFullYear() + '-' + String(d.getMonth()+1).padStart(2,'0') + '-' + String(d.getDate()).padStart(2,'0'); var before = window.__MOCK.putSchedCalls; var r = await jb381.api.putSchedule('shp_staff', 'sec_st', ds, [{ time:'10:00', capacity:5, open:true }]); return JSON.stringify({ err: r && r.error, perm: r && r.permission, calls: window.__MOCK.putSchedCalls - before, toast: (document.getElementById('v397Toast')||{}).textContent || '', putCalls: window.__MOCK.putCalls }); }""")
    u5j = json.loads(u5s)
    check('④-6 schedule OFF 직원이 putSchedule 을 직접 불러도 요청 0(클라이언트 차단) · permission_denied 반환 · "권한이 꺼져 있어요" 토스트 · PUT /owner/shop 0',
          u5j['err'] == 'permission_denied' and u5j['perm'] == 'schedule' and u5j['calls'] == 0 and '권한이 꺼져 있어요' in u5j['toast'] and u5j['putCalls'] == 0, u5j)

    pg4.evaluate("() => { document.querySelector('#v393OwnerTabs .v381Tab[data-tab=\"basic\"]').click(); }")
    pg4.wait_for_timeout(450)
    u6 = J(pg4, r"""() => { var p = document.getElementById('v401LockPanel'); return JSON.stringify({ panel: !!p, txt: p ? p.innerText : '', name: !!document.getElementById('v381OBName'), inputs: document.querySelectorAll('#v381OwnerBody input, #v381OwnerBody select, #v381OwnerBody textarea').length }); }""")
    check('④-7 1. 기본 정보 탭(info OFF) → 잠금 패널 · 입력 0', u6['panel'] and '권한이 꺼져 있어요' in u6['txt'] and (not u6['name']) and u6['inputs'] == 0, u6)
    check('④ 페이지 pageerror 0 · console error 0', len(errs4) == 0 and len(cerrs4) == 0, (errs4[:3], cerrs4[:3]))
    c4.close()

    # ========================================================================
    #  ⑤ 일반 유저 390 — v401 아무것도 노출되지 않음
    # ========================================================================
    print('\n[⑤ 일반 유저 390 — v401 무영향]')
    c5 = new_ctx(br, 390, 844)
    pg5, errs5, cerrs5 = boot(c5, {}, owner_boot=False)
    pg5.wait_for_timeout(800)
    v0 = J(pg5, r"""() => { var om = document.getElementById('v381OwnerModal'); var hw = document.getElementById('v400HwWin');
      return JSON.stringify({ mod: !!(window.jb401Staff && window.jb401Staff.version === 401), staff: jb401Staff.isServerStaff(), blocked: jb401Staff.blocked('bookings'),
        permInfo: jb401Staff.permOf('info'), authed: jb381.sector.isAuthed(), modal: !!om && !om.hidden, entry: !!document.getElementById('v401StaffEntry'),
        sheet: !!document.getElementById('v401StaffModal'), staffCls: document.documentElement.classList.contains('v401StaffMode'), noBk: document.documentElement.classList.contains('v401NoBookings'),
        pipAuthed: jb400OwnerPip.state().authed, hw: !!hw && !hw.hidden }); }""")
    check('⑤-1 일반 유저 — v401 모듈은 로드되지만 아무것도 노출/차단 없음 · 오너 모달·직원 입구·v400 PIP 창 없음',
          v0['mod'] and (not v0['staff']) and (not v0['blocked']) and v0['permInfo'] and (not v0['authed']) and (not v0['modal']) and (not v0['entry'])
          and (not v0['sheet']) and (not v0['staffCls']) and (not v0['noBk']) and (not v0['pipAuthed']) and (not v0['hw']), v0)
    check('⑤ 페이지 pageerror 0 · console error 0', len(errs5) == 0 and len(cerrs5) == 0, (errs5[:3], cerrs5[:3]))
    c5.close()

    # ========================================================================
    #  ⑥ v400 겹침 미세조정 2건 — AI 렌즈 오류 배너 ↔ 무료 AI 체험 배너 · 예약 현황 알약 ↔ 오너 버튼
    # ========================================================================
    print('\n[⑥ v400 겹침 미세조정 390 — AI 렌즈 오류 배너 ↔ 무료 AI 체험 배너 · 예약 현황 알약 ↔ 내 가게 관리/예약 현황]')
    c6 = new_ctx(br, 390, 844)
    pg6, errs6, cerrs6 = boot(c6, {'owner': True}, owner_boot=True)
    pg6.wait_for_timeout(1400)
    pg6.evaluate("() => { var om=document.getElementById('v381OwnerModal'); if (om && !om.hidden) { var b=om.querySelector('[data-v385-sector=\"user\"]'); if (b) b.click(); } }")
    pg6.wait_for_timeout(400)
    pg6.evaluate("() => { try { jb389OwnerWin.minimize(); } catch(e) {} var m=document.getElementById('v400HwMinBtn'); if (m) m.click(); }")
    pg6.wait_for_timeout(400)
    pg6.evaluate("() => { window.jbOpenMessenger({ tab: 'friends' }); }"); pg6.wait_for_timeout(900)
    pg6.evaluate("() => { var t=document.querySelector('#ch3Tabs5 [data-tab=\"autoreserve\"]'); if (t) t.click(); }")
    pg6.wait_for_timeout(1400)

    R_JS = r"""() => {
      function R(sel){ var e=document.querySelector(sel); if(!e) return null; var cs=getComputedStyle(e); if(e.hidden||cs.display==='none'||cs.visibility==='hidden') return null; var r=e.getBoundingClientRect(); if(!r.width||!r.height) return null; return {x:Math.round(r.left),y:Math.round(r.top),w:Math.round(r.width),h:Math.round(r.height),b:Math.round(r.bottom),r:Math.round(r.right)}; }
      return JSON.stringify({ p389:R('#v389Pill'), fab:R('#v396OwnerFab'), auto:R('#v385AutoFab'), hw:R('#v400HwPill'), chat:R('#v400ChatPill'), tabs:R('#ch3Tabs5'), docW: document.documentElement.scrollWidth, vh: window.innerHeight, toast: (document.getElementById('v397Toast')||{}).textContent||'', lastReqs: window.__MOCK.reqs.slice(-3) });
    }"""
    p1 = J(pg6, R_JS)
    dok6 = J(pg6, "() => JSON.stringify((function(){ var d=document.getElementById('v402Dock'); if(!d||d.hidden) return null; var r=d.getBoundingClientRect(); return {y:Math.round(r.top), b:Math.round(r.bottom)}; })())")
    check('⑥-1 390px(v404) — 알약 대신 하단 작업 표시줄: 예약 현황·HoneyWay 알약 숨김 · 하단 탭이 작업 표시줄 위(겹침 0) · 가로 넘침 0',
          p1['p389'] is None and p1['hw'] is None and dok6 is not None and p1['tabs'] is not None and p1['tabs']['b'] <= dok6['y'] and p1['docW'] <= 390, (p1, dok6))
    shot(pg6, 'v401_owner_pill_no_overlap_390.png')

    # 예약 대화 알약까지 함께 떠 있을 때도 서로·버튼과 겹치지 않음
    pg6.evaluate("() => { try { jb400OwnerPip.openChat('br_req1'); } catch(e) {} }"); pg6.wait_for_timeout(600)
    pg6.evaluate("() => { var b=document.getElementById('v400ChatCloseBtn'); if (b) b.click(); }"); pg6.wait_for_timeout(300)
    p2 = J(pg6, R_JS)
    check('⑥-2 390px(v404) — 예약 대화 알약도 작업 표시줄이 있어 숨김 · 가로 넘침 0',
          p2['chat'] is None and p2['p389'] is None and p2['docW'] <= 390, p2)

    check('⑥ 페이지 (오너) pageerror 0 · console error 0', len(errs6) == 0 and len(cerrs6) == 0, (errs6[:3], cerrs6[:3]))
    c6.close()

    # AI 렌즈 — 체험 배너(#aiGlassBanner)와 오류 배너(#v382ErrBanner) 비겹침 (v400 ③ 과 같은 일반 페이지 · shopStart → 결과 표시 → BYOK 오류)
    c7 = new_ctx(br, 390, 844)
    pg7, errs7, cerrs7 = boot(c7, {'owner': False})
    pg7.wait_for_timeout(500)
    pg7.evaluate(r"""(p) => { var m=document.getElementById('liveFullModal'); if (m) m.hidden = false; var card=document.getElementById('v217LiveCard'); if (card) card.hidden = false; window.__MOCK.lensResp = p; var sh=jb374Lens.ui().shop; sh.lastKey=''; sh.last=null; sh.busy=false; jb374Lens.shopStart('data:image/jpeg;base64,/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAAB=='); }""", lens_payload('ok', ALI_PRODUCTS))
    pg7.wait_for_timeout(800)
    ginfo = J(pg7, r"""() => { var g=document.getElementById('aiGlassBanner'); var cs=g?getComputedStyle(g):null; return JSON.stringify({ glassShown: !!(g && !g.hidden && cs && cs.display !== 'none'), txt: (document.getElementById('aiGlassBannerTx')||{}).textContent || '', rv: jb374Lens.resultsVisible() }); }""")
    pg7.evaluate("() => { jb382Byok.onByokError({ status: 429 }, 'lens'); }")
    pg7.wait_for_timeout(500)
    e1b = J(pg7, r"""() => {
      function R(sel){ var e=document.querySelector(sel); if(!e) return null; var cs=getComputedStyle(e); if(e.hidden||cs.display==='none'||cs.visibility==='hidden') return null; var r=e.getBoundingClientRect(); if(!r.width||!r.height) return null; return {x:Math.round(r.left),y:Math.round(r.top),w:Math.round(r.width),h:Math.round(r.height),b:Math.round(r.bottom),r:Math.round(r.right)}; }
      var b=document.getElementById('v382ErrBanner');
      return JSON.stringify({ banner:R('#v382ErrBanner'), glass:R('#aiGlassBanner'), txt:(b && b.querySelector('.v382BannerTx')||{}).textContent||'', pos: b?getComputedStyle(b).position:'', vw: window.innerWidth, vh: window.innerHeight });
    }""")
    check('⑥-3 AI 렌즈 — 무료 AI 체험 유리 배너(#aiGlassBanner)와 노란 오류 배너(#v382ErrBanner)가 겹치지 않음 · 배너는 체험 배너 바로 아래 · 한 줄(높이 ≤ 44) · 화면 밖 아님',
          ginfo['glassShown'] and '무료 AI 체험' in ginfo['txt'] and ginfo['rv']
          and e1b['banner'] and e1b['glass'] and e1b['pos'] == 'fixed' and e1b['banner']['h'] <= 44 and e1b['banner']['w'] <= 370
          and e1b['banner']['y'] >= e1b['glass']['b'] and e1b['banner']['y'] <= e1b['glass']['b'] + 16
          and (not overlap(e1b['banner'], e1b['glass'])) and e1b['banner']['y'] >= 0 and e1b['banner']['b'] <= e1b['vh'], (ginfo, e1b))
    shot(pg7, 'v401_lens_err_banner_below_trial_390.png')

    # 체험 배너가 없을 때는 기존처럼 맨 위(≤ 20px)
    pg7.evaluate("() => { var x=document.querySelector('#v382ErrBanner .v382BannerX'); if (x) x.click(); try { localStorage.setItem('ai_key_gemini', 'AIzaFAKEKEY_1234567890'); } catch(e) {} var g=document.getElementById('aiGlassBanner'); if (g) g.hidden=true; }")
    pg7.wait_for_timeout(400)
    pg7.evaluate("() => { jb382Byok.onByokError({ status: 429 }, 'lens'); }")
    pg7.wait_for_timeout(450)
    e2b = J(pg7, r"""() => { var b=document.getElementById('v382ErrBanner'); var r=b?b.getBoundingClientRect():null; return JSON.stringify({ banner: !!b && !b.hidden, top: r?Math.round(r.top):-1, h: r?Math.round(r.height):0 }); }""")
    check('⑥-4 체험 배너가 없을 때는 오류 배너가 상단 기본 위치(≤ 20px)에 그대로', e2b['banner'] and e2b['top'] <= 20 and e2b['top'] >= 0 and e2b['h'] <= 44, e2b)
    check('⑥ 페이지 (일반) pageerror 0 · console error 0', len(errs7) == 0 and len(cerrs7) == 0, (errs7[:3], cerrs7[:3]))
    c7.close()
    br.close()

print('\n============================================================')
print('v401 QA 결과: PASS %d · FAIL %d' % (PASS, FAIL))
if FAILS:
    print('FAIL 목록:')
    for x in FAILS: print(' - ' + x[:400])
print('============================================================')
sys.exit(1 if FAIL else 0)
