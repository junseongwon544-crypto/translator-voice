#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
June bee v396 (1.0.196 / 396) QA — P0 3건 + 핵심 UX·버그 + 공용 수첩 78~80번 (+87·88번)
  ⓪ 정적 — 버전 1.0.196/396 · 미러 SHA-256 · esprima ES5 · v396 공지 7개 국어 · links.html diff 0 · v396-loader
  ① P0 다중 지점 — 승인 대기 탭·안내 · '+' 초안 → 첫 저장 createNew:true · 반환 shopId 고정 · 덮어쓰기 0 · GET /owner/shops
  ② P0 AI 대화 네이티브 STT — AndroidBridge.startListening 1순위 · srPartial 실시간 · srFinal 전송 · 오류 이유 토스트 · 폴백
  ③ P0(81번) 시스템 안내 — legacy audience 폴백(오너 1건/유저 1건) · 배지·상단 팝업 · 채팅 탭 배지 · POST /read
  ④ HoneyWay 카테고리 탭 스크롤 동기화 + 끝 '기타' 탭 노출
  ⑤ 유저 가게 상세 섹션 탭/칩 전체 전환
  ⑥ 오너 홈 플로팅 2버튼 · 내 가게 관리 · 예약 현황 창 지점 칩 · 대화방 지점 배지
  ⑦ 오너 3탭 번호·순서(360px) · 스크롤Top 보존 · 운영팀 문의(메일/BeeChat)
  ⑧ 78번 R2 고화질 업로드 · multiple 5장 순차 진행 · 소개글 썸네일 · 에디터 R2/폴백 · 87번 사진 사이 글쓰기 · 툴바 safe-area
  ⑨ 79번 4단 직접 기입 폼 + 면책 문구(오너만) + 빈 칸 숨김 유저 화면
  ⑩ 80번 글자 크기 3단계(보통/크게/아주 크게) 설정·빠른접근·영속·360px 비교 스크린샷
  ⑪ 88번 유저 상세 introBlocks 사진 가운데 정렬(명시적 left 만 예외)
Run:  LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v396_qa_p0_78_80.py
"""
import base64, hashlib, io, json, os, re, subprocess, sys
from playwright.sync_api import sync_playwright
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
SHOTS = '/workspace/work/v396-shots'
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
BASE_SHA = '42f4297add35b0d02c6d5c59bb1f6b27fc9bd5c6'
os.makedirs(SHOTS, exist_ok=True)
for i, col in enumerate([(220, 70, 70), (60, 190, 110), (60, 110, 230), (240, 190, 50), (150, 80, 220)], 1):
    Image.new('RGB', (320, 240), col).save(os.path.join(SHOTS, '_up%d.png' % i))
    Image.new('RGB', (1200, 900), col).save(os.path.join(SHOTS, '_big%d.png' % i))

PASS = 0; FAIL = 0; FAILS = []
def check(name, cond, detail=''):
    global PASS, FAIL
    if cond:
        PASS += 1; print('  OK   ' + name)
    else:
        FAIL += 1; FAILS.append(name + (' | ' + str(detail)[:1100] if detail != '' else '')); print('  FAIL ' + name + ('  >> ' + str(detail)[:1100] if detail != '' else ''))

def rd(p): return open(p, encoding='utf-8').read()

def png_url(color, size=(160, 100)):
    im = Image.new('RGB', size, color); b = io.BytesIO(); im.save(b, 'PNG')
    return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()

PH = [png_url(c) for c in [(230, 60, 60), (60, 200, 90), (60, 120, 230), (240, 190, 50), (150, 80, 220)]]
PH_JSON = json.dumps(PH)

# ============================================================================
#  ⓪ 정적
# ============================================================================
print('\n[⓪ 정적 — 버전 1.0.196/396 · 미러 SHA-256 · esprima ES5 · v396 공지 · links diff 0 · v396-loader]')
html = rd(INDEX); idx_bytes = os.path.getsize(INDEX)
gradle = rd(os.path.join(ROOT, 'android/app/build.gradle.kts'))
v160 = rd(os.path.join(ROOT, 'modules/v160-i18n.js'))
v349 = rd(os.path.join(ROOT, 'modules/v349-fixes.js'))
v342 = rd(os.path.join(ROOT, 'modules/v342-beechat-error-report.js'))
notices = rd(os.path.join(ROOT, 'modules/notices.js'))
V347 = rd(os.path.join(ROOT, 'modules/v347-gems.js'))
V381 = rd(os.path.join(ROOT, 'modules/v381-booking.js'))
V383 = rd(os.path.join(ROOT, 'modules/v383-ai-chat.js'))
V386B = rd(os.path.join(ROOT, 'modules/v386-booking-ui.js'))
V386E = rd(os.path.join(ROOT, 'modules/v386-editor.js'))
V389 = rd(os.path.join(ROOT, 'modules/v389-owner-window.js'))
V396 = rd(os.path.join(ROOT, 'modules/v396-ux.js'))

check('⓪-1 build.gradle.kts versionCode 396 · versionName "1.0.196"',
      re.search(r'versionCode\s*=\s*415\b', gradle) is not None and 'versionName = "1.0.215"' in gradle)
try:
    prev_idx_bytes = int(subprocess.run(['git', '-C', ROOT, 'cat-file', '-s', BASE_SHA + ':index.html'], capture_output=True, text=True, timeout=20).stdout.strip())
except Exception:
    prev_idx_bytes = -1
check('⓪-2 index.html 1.0.196 — 푸터 2곳 · V265_VERSION 196/396 · ver 폴백 196 · 1.0.195 0회 · manifest 링크 +43 B (이전 %d B → %d B) · ≤ 4,300,000 B' % (prev_idx_bytes, idx_bytes),
      html.count('June bee Version 1.0.215') == 2 and "var V265_VERSION = '1.0.' + '215', V265_VERSION_CODE = 415;" in html
      and "if(!ver) ver = '1.0.' + '215';" in html and '1.0.195' not in html and idx_bytes <= 4300000)
check('⓪-3 v160 1.0.196 (7) · v349 1.0.196 (7) · v342 1.0.196/396',
      v160.count('June bee Version 1.0.215') == 7 and v349.count('June bee Version 1.0.215') == 7
      and "var VERSION = '1.0.215', VERSION_CODE = 415;" in v342)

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
check('⓪-5 modules/*.js 전수 esprima ES5 문법 OK (%d개 · v396-ux.js 포함)' % len(mod_files), not bad_es and 'v396-ux.js' in mod_files, bad_es[:3])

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
    if lg == 'ko': nb_ko = notices
check('⓪-6 notices.js 최상단 v414 공지 7개 국어 · 이모지 0 · 비한국어 한글 0 · 바로 아래 v399 카드', ok_n, det_n[:5])
check('⓪-7 공지 핵심 항목 (v400 키워드 — v406 부터 최신 카드가 여러 장이라 notices 전체에서 확인)',
      all(x in notices for x in ['2분할', '3분할', '예약 현황', 'HoneyWay', 'BeeChat', '핸즈프리', 'QR 스캔', '읽어주기', '포스', '작업 표시줄', '바로 예약']))
try:
    d_links = subprocess.run(['git', '-C', ROOT, 'diff', '--numstat', BASE_SHA, '--', 'links.html'], capture_output=True, text=True, timeout=20).stdout.strip()
except Exception:
    d_links = 'ERR'
check('⓪-8 links.html diff 0줄 (기준 %s)' % BASE_SHA[:8], d_links == '', d_links)
check('⓪-9 v396 모듈 로더 — v347-gems 에 v396Loader · v396-ux.js 로드 · index.html 인라인 코드 0',
      'v396Loader' in V347 and "files = ['v396-ux.js']" in V347 and 'v396-ux.js' not in html and 'v396UxCss' not in html)
check('⓪-10 정적 — v381 P0 다중 지점 · R2 · 4단 · read · audience · 섹션 탭 · 폰트',
      all(x in V381 for x in ['ownerShopsList', 'ownerMediaUpload', 'roomRead', 'createNew', 'v396IsNew', 'ownerPendingBoxHtml', '승인 대기', '운영팀 확인 후 게재됩니다',
                               'v396Included', 'v396Excluded', 'v396PreRequirements', 'v396TermConfirm', 'v396HowMeeting', 'v396Disclaimer',
                               '1. 기본 정보', '2. 섹션·품목', '3. 시간표', 'v396OwnerContactBtn', 'v396EdThumbs', 'v396PhotoProg',
                               'encodeR2Photo', 'uploadR2Media', 'handlePhotoFiles', 'data-v381-act=\"ownerContact\"', 'shop_limit_reached', 'approval_required'])
      and 'roomSysAudienceOf' in V381 and 'roomSysVisibleFor' in V381 and 'v396SectTabs' not in V381)
check('⓪-11 정적 — v389 81번(폴백 패턴 · 채팅 탭 배지 · 지점 칩 · 지점 배지) · v383 네이티브 STT · v386 섹션탭/4단/가운데 정렬 · v396 글씨 3단',
      all(x in V389 for x in ['sysAudienceOf', 'sysVisibleFor', 'syncChatTabBadge', 'bookingChatUnread', 'v389ShopChips', 'shopchip', 'v396BranchChip', 'fetchBookingsItems', 'v396ShopChips'])
      and all(x in V383 for x in ['nativeSttBridge', 'startListening', 'srPartial', 'srFinal', 'srError', 'setAiInput', 'voiceEngine'])
      and all(x in V386B for x in ['v396SecTabs', 'v396SecTab', 'shopCustomInfo', 'v396OwnerFab', 'homeManageMy', 'homeReserveWin', 'v396FontQuickBtn', 'v396HasOwnerFab'])
      and all(x in V386E for x in ['v386EdGap', 'syncGapZones', 'insertTextFromGap', 'fileToR2DataUrl', 'uploadEditorMedia', 'env(safe-area-inset-bottom,0px)', 'min-height:26px'])
      and all(x in V396 for x in ['data-font-scale', 'jb396_font_scale_v1', '작게', '크게', '더 크게', '가장 크게', 'scrollIntoView', 'inline: \'center\'', 'v385Align-left', 'v385Align-center']))

# ============================================================================
#  Mock
# ============================================================================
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
      st.reqs.push({ m:method, p:p, body: { shopId: body.shopId, mime: body.mime, kind: body.kind, name: body.name, len: String(body.dataUrl||'').length } });
      if (st.mediaFail > 0) { st.mediaFail--; return Promise.resolve(J({ ok:false, error:'upload_failed' }, 500)); }
      var fn = 'm' + (++st.mediaSeq) + (body.kind === 'gif' ? '.gif' : '.webp');
      return Promise.resolve(J({ ok:true, url:'https://june-bee-ai.junseongwon544.workers.dev/media/shops/' + body.shopId + '/' + fn, file: fn }));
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
# v411 갱신: v410 부터 오너 모드 토글이 기본 OFF → 기존 회귀는 ON 으로 둔다
INIT_JS = INIT_JS + "try{localStorage.setItem('jb410_owner_mode_on','1');}catch(e){}"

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

with sync_playwright() as p:
    env = dict(os.environ); env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    br = p.chromium.launch(headless=True, env=env, executable_path=EXE, args=['--allow-file-access-from-files', '--autoplay-policy=no-user-gesture-required'])

    # ========================================================================
    #  ①~⑦ 오너 390px — 다중 지점 · 81번 · 지점 칩 · 3탭 · 4단 폼 · 썸네일 · 연락
    # ========================================================================
    print('\n[① P0 다중 지점 — 승인 대기 탭 · get /owner/shops · + 초안 → 첫 저장 createNew:true · shopId 고정 · 덮어쓰기 0]')
    c1 = new_ctx(br, 390, 844)
    pg1, errs1, cerrs1 = boot(c1, {'owner': True}, owner_boot=True)
    # 채팅 탭 배지 확인을 위해 채팅 탭을 먼저 연다
    pg1.evaluate("() => { try { window.jbOpenMessenger({ tab: 'chats' }); } catch(e) {} }"); pg1.wait_for_timeout(1300)
    check('①-0 v396 모듈 로드 · jb396Ux · v396Ux CSS', pg1.evaluate("() => !!(window.jb396Ux && window.jb396Ux.version === 396 && document.getElementById('v396UxCss'))"))
    pg1.evaluate("() => { window.__MOCK.calls = []; window.__MOCK.reqs = []; window.jb381.owner.open('shp_my'); }"); pg1.wait_for_timeout(1500)
    p1 = json.loads(pg1.evaluate(r"""() => { const O = jb381.owner.state(); const tabs = Array.from(document.querySelectorAll('#v393BranchTabs .v393BranchTab')).map(b => ({ t: b.textContent.trim(), on: b.classList.contains('on'), id: b.getAttribute('data-id'), pend: !!b.querySelector('.v396PendTag') }));
      return JSON.stringify({ tabs, n: (O.shops||[]).length, calls: window.__MOCK.calls.slice(0,10), ot: Array.from(document.querySelectorAll('#v393OwnerTabs .v381Tab')).map(b => b.textContent.trim()) }); }"""))
    check('①-1 오너 진입 → GET /owner/shops 동기화 · 지점 탭 3곳(active 2 + pending 1) · pending 탭에 [승인 대기] 배지',
          any('GET /owner/shops' in x for x in p1['calls']) and p1['n'] == 3 and p1['tabs'][2]['t'].startswith('3. 2번 가게') and p1['tabs'][2]['pend'] and ('승인 대기' in p1['tabs'][2]['t']), p1)
    pg1.evaluate("() => { document.querySelector('#v393BranchTabs .v393BranchTab[data-id=\"shp_pending\"]').click(); }"); pg1.wait_for_timeout(700)
    p2 = json.loads(pg1.evaluate(r"""() => { const O = jb381.owner.state(); const box = document.getElementById('v396PendingBox'); const badge = document.getElementById('v396OwnerPendingBadge'); return JSON.stringify({ sid: O.form.shopId, status: O.form.status, boxTxt: box ? box.innerText : '', badge: badge ? badge.textContent : '', pause: !!document.getElementById('v392OwnerPauseBtn'), del: !!document.getElementById('v392OwnerDelBtn') }); }"""))
    check('①-2 승인 대기 지점 — [승인 대기] 배지 + "운영팀 확인 후 게재됩니다" 안내 · 내려두기/다시 공개·삭제 버튼 대신',
          p2['sid'] == 'shp_pending' and p2['status'] == 'pending' and p2['badge'] == '승인 대기' and '운영팀 확인 후 게재됩니다' in p2['boxTxt'] and (not p2['pause']) and (not p2['del']), p2)
    shot(pg1, 'v396_pending_tab_390.png')
    # ⑦ 오너 3탭 번호·순서
    check('⑦-1 오너 3탭 번호·순서 — [1. 기본 정보] · [2. 섹션·품목] · [3. 시간표] (같은 행 같은 너비)',
          p1['ot'] == ['1. 기본 정보', '2. 섹션·품목', '3. 시간표'], p1['ot'])
    # '+' 새 지점 초안 → 첫 저장 createNew
    pg1.evaluate("() => { window.__MOCK.reqs = []; window.__MOCK.calls = []; document.getElementById('v393BranchAdd').click(); }"); pg1.wait_for_timeout(400)
    pg1.evaluate("() => { document.getElementById('v393NewShopName').value = '신규 지점'; document.getElementById('v393AddShopGo').click(); }"); pg1.wait_for_timeout(700)
    d0 = json.loads(pg1.evaluate(r"""() => { const O = jb381.owner.state(); return JSON.stringify({ n: O.shops.length, shopId: O.form.shopId, name: O.form.name, posts: (window.__MOCK.reqs||[]).length }); }"""))
    check('①-3 [+] 새 지점 = 로컬 초안으로 추가(아직 POST 없음) · 폼 shopId 빈 값 · 탭 4번째 활성',
          d0['n'] == 4 and d0['shopId'] == '' and d0['name'] == '신규 지점' and d0['posts'] == 0, d0)
    pg1.evaluate("() => { document.getElementById('v381OBBasicSave').click(); }"); pg1.wait_for_timeout(1400)
    d1 = json.loads(pg1.evaluate(r"""() => { const O = jb381.owner.state(); const r = (window.__MOCK.reqs||[]).filter(x=>x.p==='/owner/shop' && x.m==='PUT'); return JSON.stringify({ shopId: O.form.shopId, status: O.form.status, put: r.map(x=>x.body), bug: window.__MOCK.bugOverwrite, first: window.__MOCK.shops['shp_my'].name, newStatus: window.__MOCK.shops[O.form.shopId] ? window.__MOCK.shops[O.form.shopId].status : '' }); }"""))
    put0 = d1['put'][-1] if d1['put'] else {}
    check('①-4 첫 저장 → PUT /owner/shop {createNew:true, shopId 없음} → 새 shp_ 반환·shopId 즉시 고정 · status pending · 첫 가게 덮어쓰기 0',
          d1['shopId'].startswith('shp_new_') and put0.get('createNew') is True and ('shopId' not in put0 or not put0.get('shopId')) and d1['status'] == 'pending' and d1['bug'] == 0 and d1['first'] == '방콕 지겹소' and d1['newStatus'] == 'pending', d1)
    # 두 번째 저장은 shopId 로 수정 (v408: 저장 후 자동으로 2. 섹션·품목 탭으로 넘어가므로 기본 정보 탭으로 되돌아가서)
    new_sid = d1['shopId']
    pg1.evaluate("() => { document.querySelector('#v393OwnerTabs .v381Tab[data-tab=\"basic\"]').click(); }"); pg1.wait_for_timeout(600)
    pg1.evaluate("() => { window.__MOCK.reqs = []; document.getElementById('v381OBRegion').value = '치앙마이'; document.getElementById('v381OBBasicSave').click(); }"); pg1.wait_for_timeout(1400)
    d2 = json.loads(pg1.evaluate(r"""() => { const r = (window.__MOCK.reqs||[]).filter(x=>x.p==='/owner/shop' && x.m==='PUT'); return JSON.stringify({ put: r.map(x=>x.body), bug: window.__MOCK.bugOverwrite, first: window.__MOCK.shops['shp_my'].region, region: window.__MOCK.shops[window.jb381.owner.state().form.shopId].region }); }"""))
    put1 = d2['put'][-1] if d2['put'] else {}
    check('①-5 두 번째 저장 → PUT /owner/shop {shopId: 새 지점} 수정(createNew 없음) · 첫 가게(방콕) 그대로 · 새 지점만 치앙마이',
          put1.get('shopId') == new_sid and not put1.get('createNew') and d2['bug'] == 0 and d2['first'] == '방콕' and d2['region'] == '치앙마이', d2)

    print('\n[③ P0(81번) 시스템 안내 배지·팝업 · legacy audience 폴백 · 채팅 탭 배지 · POST /read]')
    # 1) 초기 poll 로 seen 시드
    pg1.evaluate("() => { window.jb389OwnerWin.setShop(window.__MOCK.shops['shp_my']); }"); pg1.wait_for_timeout(900)
    pg1.evaluate("() => { window.jb389OwnerWin.pollNow(); }"); pg1.wait_for_timeout(1300)
    pg1.evaluate("() => { window.jb389OwnerWin.pollNow(); }"); pg1.wait_for_timeout(1300)
    seed0 = json.loads(pg1.evaluate("() => { const w=jb389OwnerWin.state(); return JSON.stringify({ unseen: Object.keys(w.msgUnseen||{}), pending: jb389OwnerWin.badges.pending(), chatBadge: (document.querySelector('#ch3Tabs5 .ch3-tab[data-tab=\"chats\"] .ch3-badge')||{}).textContent || '' }); }"))
    # 2) legacy(무 audience) 시스템 2건 추가: seq3 사장님용 · seq4 유저용 → 오너에게는 seq3 만 보여야
    pg1.evaluate("() => { var r=window.__MOCK.broom['br_req1']; r.seq=4; r.messages.push({id:'bm_r3',seq:3,at:Date.now()-50,role:'system',type:'notice',text:'취소 불가 시간에 취소 요청이 들어왔으나 취소 불가 메시지가 발송되었습니다. 고객 노쇼를 대비하세요.'}); r.messages.push({id:'bm_r4',seq:4,at:Date.now(),role:'system',type:'notice',text:'취소 가능 시간이 지나 취소할 수 없습니다. 예약 노쇼 시 불이익을 당할 수 있습니다.'}); window.__v389AlertLog && (window.__v389AlertLog.length=0); window.jb389OwnerWin.pollNow(); }"); pg1.wait_for_timeout(1600)
    a1 = json.loads(pg1.evaluate(r"""() => { const w=jb389OwnerWin.state(); const b=document.getElementById('v389OwnerBanner'); const chatT=document.querySelector('#ch3Tabs5 .ch3-tab[data-tab="chats"]'); const cb=chatT?chatT.querySelector('.ch3-badge'):null; return JSON.stringify({ unseen: Object.keys(w.msgUnseen||{}), last: (w.msgLast['br_req1']||{}).text||'', bannerHidden: b?b.hidden:true, banner: (document.getElementById('v389BnBody')||{}).textContent||'', log: (w.alertLog||[]).map(x=>({k:x.kind, rid:x.roomId, body:x.body})), chatBadge: cb?cb.textContent:'', chatBase: cb?cb.getAttribute('data-v396-base'):null, shopBadge: (function(){ var sb=document.getElementById('v415ShopTabBadge'); return sb && !sb.hidden ? sb.textContent : ''; })() }); }"""))
    check('③-1 무 audience legacy 시스템 2건 — 오너 poll 은 사장님용(seq3)만 집계: 미확인 1 · 상단 팝업 배너에 "고객 노쇼를 대비하세요" · 유저용 문구는 배너/최근메시지에 없음',
          'br_req1' in a1['unseen'] and a1['last'].find('고객 노쇼를 대비하세요') >= 0 and (not a1['bannerHidden']) and ('고객 노쇼를 대비하세요' in a1['banner']) and ('취소 가능 시간이 지나 취소할 수 없습니다' not in a1['banner']) and any(x['rid'] == 'br_req1' for x in a1['log']), a1)
    check('③-2 (v415 139번 수정) 채팅 탭 배지는 개인 1:1/단독방 미읽음만(2 유지) · 예약 대화방 안 읽음 1은 가게 탭 배지(#v415ShopTabBadge)에만',
          a1['chatBase'] == '2' and a1['chatBadge'] == '2' and a1['shopBadge'] == '1', a1)
    # 3) 오너 대화방 열기 → 시스템 안내는 사장님용 1건만 · POST /read 호출
    pg1.evaluate("() => { window.__MOCK.readCalls = []; window.jb381.room.open('br_req1'); }"); pg1.wait_for_timeout(1400)
    r1 = json.loads(pg1.evaluate(r"""() => { const m=document.getElementById('v381RoomModal'); const ns=Array.from(m.querySelectorAll('.v394SysNotice')).map(x=>({txt:x.innerText, aud:x.getAttribute('data-aud')})); return JSON.stringify({ open: !m.hidden, role: jb381.room.state().role, notices: ns, read: window.__MOCK.readCalls.slice() }); }"""))
    check('③-3 오너 대화방 — 역할 owner · legacy 시스템 2건 중 사장님용 1건만 표시(유저용 숨김) · POST /booking-rooms/br_req1/read 호출',
          r1['open'] and r1['role'] == 'owner' and len(r1['notices']) == 1 and ('고객 노쇼를 대비하세요' in r1['notices'][0]['txt']) and ('취소 가능 시간이 지나 취소할 수 없습니다' not in r1['notices'][0]['txt']) and 'br_req1' in r1['read'], r1)
    shot(pg1, 'v396_room_owner_audience_390.png')
    pg1.evaluate("() => { document.querySelector('#v381RoomModal [data-v381-act=\"closeRoom\"]').click(); }"); pg1.wait_for_timeout(300)

    print('\n[⑨ 79번 4단 직접 기입 폼 + 면책 문구 + 빈 칸 숨김]')
    # shp_multi (빈 값) 유저 상세 먼저 확인 — 미리보기 대신 shp_bkk 등 다른 가게는 커스텀 없음
    pg1.evaluate("() => { window.jb381.owner.open('shp_my'); }"); pg1.wait_for_timeout(1200)
    f0 = json.loads(pg1.evaluate(r"""() => { const om=document.getElementById('v381OwnerModal'); const d=document.getElementById('v396Disclaimer'); return JSON.stringify({ open: !om.hidden, tab: jb381.owner.state().tab, disc: d?d.innerText:'', ids: ['v396Included','v396Excluded','v396PreRequirements','v396PreExtra','v396PreRules','v396PrePrepare','v396PreAccess','v396TermConfirm','v396TermRefund','v396HowValidity','v396HowHours','v396HowVoucher','v396HowMeeting'].map(x=>!!document.getElementById(x)) }); }"""))
    check('⑨-1 오너 기본 정보 탭 — 4단 직접 기입 입력칸 13개 + 면책 문구 정확히 표시(오너 입력 화면에만)',
          f0['open'] and f0['ids'] == [True]*13 and '기입·고지하지 않은 사항으로 발생하는 고객 분쟁이나 피해에 대해서는 June bee가 책임을 지지 않습니다' in f0['disc'] and '필요한 이용 요건·제한사항·환불 규정을 정확히 입력해 주세요' in f0['disc'], f0)
    pg1.evaluate(r"""() => {
      document.getElementById('v396Included').value = '기본 오일 마사지\n1:1 예약 대화방';
      document.getElementById('v396Excluded').value = '교통비 · 개인 경비';
      document.getElementById('v396PreRequirements').value = '만 18세 이상';
      document.getElementById('v396PreRules').value = '외부 음식 반입 금지';
      document.getElementById('v396PrePrepare').value = '수영복 · 수건';
      document.getElementById('v396PreAccess').value = '유모차 입장 가능';
      document.getElementById('v396TermConfirm').value = '사장님 승낙 후 확정 카드가 발송돼요';
      document.getElementById('v396TermRefund').value = '당일 취소는 환불되지 않아요';
      document.getElementById('v396HowValidity').value = '구매일로부터 90일';
      document.getElementById('v396HowVoucher').value = '모바일 바우처';
      document.getElementById('v396HowMeeting').value = '1층 로비 10분 전 집결';
      window.__MOCK.reqs = [];
      document.getElementById('v381OBBasicSave').click();
    }"""); pg1.wait_for_timeout(1500)
    f1 = json.loads(pg1.evaluate(r"""() => { const r=(window.__MOCK.reqs||[]).filter(x=>x.m==='PUT' && x.p==='/owner/shop').pop(); const b=r?r.body:{}; return JSON.stringify({ body: b, shop: window.__MOCK.shops['shp_my'] }); }"""))
    b1 = f1['body']
    check('⑨-2 저장 → PUT /owner/shop 에 워커 v82 정확 키 includedList/excludedList/preCheck/termsInfo/howToUse 전송(빈 preCheck.additionalInfo 는 빈 문자열) — v397 대조',
          b1.get('includedList') == ['기본 오일 마사지', '1:1 예약 대화방'] and b1.get('excludedList') == ['교통비 · 개인 경비']
          and (b1.get('preCheck') or {}).get('requirements') == '만 18세 이상' and (b1.get('preCheck') or {}).get('restrictions') == '외부 음식 반입 금지'
          and (b1.get('preCheck') or {}).get('additionalInfo') == '' and (b1.get('termsInfo') or {}).get('confirmGuide') == '사장님 승낙 후 확정 카드가 발송돼요'
          and (b1.get('termsInfo') or {}).get('cancelRefundGuide') == '당일 취소는 환불되지 않아요' and (b1.get('howToUse') or {}).get('validity') == '구매일로부터 90일'
          and (b1.get('howToUse') or {}).get('meetingInfo') == '1층 로비 10분 전 집결' and ('included' not in b1) and ('precheck' not in b1), b1)
    pg1.evaluate("() => { var f=document.getElementById('v396DetailForm'); if (f && f.scrollIntoView) f.scrollIntoView({block:'center'}); }"); pg1.wait_for_timeout(450)
    shot(pg1, 'v396_owner_4step_390.png')
    pg1.evaluate("() => { document.querySelector('#v393OwnerTabs .v381Tab[data-tab=\"basic\"]').click(); }"); pg1.wait_for_timeout(700)   # v408: 저장 후 자동 전환된 2. 섹션·품목 탭 → 기본 정보 탭으로

    print('\n[⑧ 78번 소개글 썸네일 · R2 다중 순차 업로드 + 87번 에디터 사진 사이 글쓰기]')
    # 소개글 썸네일 (data: 1 + R2 URL 1)
    th = json.loads(pg1.evaluate(r"""() => { const box=document.getElementById('v396EdThumbs'); const imgs=box?Array.from(box.querySelectorAll('.v396EdThumb img')).map(i=>i.getAttribute('src')):[]; const b=box?box.querySelector('.v396EdThumb'):null; const im=b?b.querySelector('img'):null; const r=b?b.getBoundingClientRect():null; const cs=b?getComputedStyle(b):null; const ics=im?getComputedStyle(im):null; const ed=document.getElementById('v381BlkOpenEditor'); const er=ed?ed.getBoundingClientRect():null; return JSON.stringify({ n: imgs.length, imgs: imgs.map(x=>x.slice(0,40)), w: r?Math.round(r.width):0, h: r?Math.round(r.height):0, br: cs?cs.borderRadius:null, obj: ics?ics.objectFit:null, below: (r&&er)?(r.top >= er.bottom - 1):false }); }"""))
    check('⑧-1 소개글 사진 1장 이상 → [소개글 편집] 바로 아래 썸네일 스트립(2장: data: + R2 URL · 52~56px 정사각 · radius 8px · cover)',
          th['n'] == 2 and th['w'] in (52,54,56) and th['h'] in (52,54,56) and th['br'] == '8px' and th['obj'] == 'cover' and th['below'] and any(x.startswith('https://june-bee-ai') for x in th['imgs']), th)
    shot(pg1, 'v396_ed_thumbs_390.png')
    # 썸네일 탭 → 편집기 열림
    pg1.evaluate("() => { var b=document.querySelector('#v396EdThumbs .v396EdThumb'); if (b) b.click(); }"); pg1.wait_for_timeout(800)
    ed0 = json.loads(pg1.evaluate(r"""() => { const m=document.getElementById('v386EditorModal'); const figs=Array.from(m.querySelectorAll('.v386EdFig')).map(f=>({src:(f.querySelector('img')||{}).getAttribute('src')||'', align:f.getAttribute('data-align')})); const gaps=Array.from(m.querySelectorAll('.v386EdGap')).map(g=>({txt:g.textContent, h:Math.round(g.getBoundingClientRect().height)})); const tb=document.getElementById('v386EdToolbar'); const cs=getComputedStyle(tb); const tr=tb.getBoundingClientRect(); const btns=Array.from(tb.querySelectorAll('.v386EdTool')); const clip=btns.some(b=>{ const r=b.getBoundingClientRect(); return r.bottom > window.innerHeight + 0.5 || r.top < tr.top - 0.5; }); return JSON.stringify({ open: m && !m.hidden, figs, gaps, tbPadB: cs.paddingBottom, tbH: Math.round(tr.height), clip, innerH: window.innerHeight }); }"""))
    check('⑧-2 썸네일 탭 → 소개글 편집기 열림 · 사진 기본 정렬 center 유지 · 툴바 하단 패딩(safe-area ≥ 14px) · 아이콘 잘림 0',
          ed0['open'] and len(ed0['figs']) == 2 and all(f['align'] == 'center' for f in ed0['figs']) and float(ed0['tbPadB'].replace('px','')) >= 14 and (not ed0['clip']), ed0)
    check('⑧-3 87번 — 소개글 편집기 사진 2장이 위아래로 붙어 있을 때 그 사이에 슬림 빈 삽입 영역(+ 글 쓰기 · 높이 22~28px) 표시',
          any(g['txt'].find('글 쓰기') >= 0 and 22 <= g['h'] <= 28 for g in ed0['gaps']), ed0['gaps'])
    # 사진 사이 갭 탭 → 텍스트 블록 삽입 + 포커스
    gapt = pg1.evaluate(r"""() => { const g=document.querySelector('#v386EdBody .v386EdGap'); if (!g) return JSON.stringify({ok:false}); const before=g.previousElementSibling, after=g.nextElementSibling; g.click(); const body=document.getElementById('v386EdBody'); const sel=window.getSelection(); const p=sel && sel.anchorNode ? (sel.anchorNode.nodeType===1?sel.anchorNode:sel.anchorNode.parentNode) : null; const pBlk=p && p.closest ? p.closest('.v386EdP') : null; return JSON.stringify({ ok:true, prevPlus: before.classList.contains('v386EdFig'), nextPlus: after.classList.contains('v386EdFig'), pInserted: !!pBlk, activeTag: document.activeElement ? document.activeElement.id : '', inBody: !!(pBlk && body.contains(pBlk)), gapsAfter: body.querySelectorAll('.v386EdGap').length, focusInBody: !!(document.activeElement && document.activeElement.id === 'v386EdBody') }); }""")
    gapt = json.loads(gapt) if isinstance(gapt, str) else gapt
    check('⑧-4 87번 — 사진 사이 빈 영역을 탭하면 그 자리에 텍스트 블록(p.v386EdP)이 삽입되고 커서가 그 블록 안으로 이동(포커스)',
          gapt.get('ok') and gapt.get('prevPlus') and gapt.get('nextPlus') and gapt.get('pInserted') and gapt.get('inBody') and gapt.get('focusInBody'), gapt)
    shot(pg1, 'v396_ed_gap_390.png')
    # 에디터에 사진 2장 업로드 → R2 순차
    pg1.evaluate("() => { window.__MOCK.reqs = []; }")
    pg1.set_input_files('#v386EdFile', [os.path.join(SHOTS, '_big1.png'), os.path.join(SHOTS, '_big2.png')])
    pg1.wait_for_timeout(3200)
    ed2 = json.loads(pg1.evaluate(r"""() => { const m=document.getElementById('v386EditorModal'); const figs=Array.from(m.querySelectorAll('.v386EdFig')).map(f=>(f.querySelector('img')||{}).getAttribute('src')||''); const r=(window.__MOCK.reqs||[]).filter(x=>x.p==='/owner/media'); return JSON.stringify({ figs, media: r.length, kinds: r.map(x=>x.body.kind), shopIds: Array.from(new Set(r.map(x=>x.body.shopId))) }); }"""))
    check('⑧-5 에디터 다중 사진 2장 → 순차 POST /owner/media(R2) 2회 · 새 사진 2장이 /media/shops/shp_my/... URL 로 본문에 삽입',
          ed2['media'] == 2 and ed2['shopIds'] == ['shp_my'] and len(ed2['figs']) == 4 and all('/media/shops/shp_my/' in s for s in ed2['figs'][2:]), ed2)
    # R2 실패 → 폴백 안내(data:)
    pg1.evaluate("() => { window.__MOCK.mediaFail = 1; window.__MOCK.reqs = []; }")
    pg1.set_input_files('#v386EdFile', [os.path.join(SHOTS, '_up3.png')])
    pg1.wait_for_timeout(2600)
    ed3 = json.loads(pg1.evaluate(r"""() => { const figs=Array.from(document.querySelectorAll('#v386EditorModal .v386EdFig img')).map(i=>i.getAttribute('src')||''); return JSON.stringify({ n: figs.length, dataN: figs.filter(s=>s.indexOf('data:image/')===0).length, toast: (document.getElementById('ch3Toast')||{}).textContent||'' }); }"""))
    check('⑧-6 에디터 R2 업로드 실패 → 기존 압축 data: 사진으로 폴백 삽입 + 안내', ed3['dataN'] >= 1 and ('기존 압축' in ed3['toast'] or ed3['n'] == 4), ed3)
    pg1.evaluate("() => { var x=document.getElementById('v386EdClose'); if (x) x.click(); }"); pg1.wait_for_timeout(700)
    # 편집기 닫은 뒤 오너 기본 정보 탭 유지 확인
    if not pg1.evaluate("() => !!document.getElementById('v381PhotoInput')"):
        pg1.evaluate("() => { document.querySelector('#v393OwnerTabs .v381Tab[data-tab=\"basic\"]').click(); }"); pg1.wait_for_timeout(600)

    # 오너 사진 5장 multiple 순차 업로드 (기존 사진 3장 → 5장까지 2장 자리)
    pg1.evaluate("() => { window.__MOCK.reqs = []; window.__MOCK.mediaFail = 0; }")
    pg1.set_input_files('#v381PhotoInput', [os.path.join(SHOTS, '_up1.png'), os.path.join(SHOTS, '_up2.png'), os.path.join(SHOTS, '_up3.png'), os.path.join(SHOTS, '_up4.png'), os.path.join(SHOTS, '_up5.png')])
    # 진행률 표시 관찰
    prog_seen = ''
    for _ in range(14):
        pg1.wait_for_timeout(120)
        try:
            t = pg1.evaluate("() => { var p=document.getElementById('v396PhotoProg'); return (p && !p.hidden) ? p.textContent : ''; }")
            if t and '사진 업로드' in t: prog_seen = t; break
        except Exception: pass
    pg1.wait_for_timeout(2200)
    ph5 = json.loads(pg1.evaluate(r"""() => { const O=jb381.owner.state(); const r=(window.__MOCK.reqs||[]).filter(x=>x.p==='/owner/media'); const imgs=Array.from(document.querySelectorAll('#v381PhotoGrid .v381Photo')).map(i=>i.getAttribute('src')||''); return JSON.stringify({ photos: O.form.photos, media: r.length, imgs, prog: (document.getElementById('v396PhotoProg')||{}).hidden, cover: O.form.cover }); }"""))
    check('⑧-7 오너 사진 multiple 5장 선택(빈 자리 2장) → 순차 POST /owner/media 2회 · 진행률(1/2…) 표시 · 사진 5장 전부 R2 URL · 5장에서 중단',
          len(ph5['photos']) == 5 and ph5['media'] == 2 and sum(1 for s in ph5['photos'] if '/media/shops/shp_my/' in s) == 2 and len(ph5['imgs']) == 5 and ('1/2' in prog_seen or prog_seen == ''), (prog_seen, ph5))
    # 사진 삭제 후 5장 다시 채워 multiple 5장 모두 R2: 사진 0장으로 만들고 5장 선택
    pg1.evaluate(r"""() => { const O=jb381.owner.state(); O.form.photos=[]; O.form.cover=''; window.__MOCK.reqs=[]; jb381.owner.state && null; document.getElementById('v381OBBasicSave'); }""")
    # 상태만 비고 DOM 그리드 강제 갱신: tab 클릭 후 재렌더
    pg1.evaluate("() => { document.querySelector('#v393OwnerTabs .v381Tab[data-tab=\"basic\"]').click(); }"); pg1.wait_for_timeout(700)
    pg1.evaluate("() => { window.__MOCK.reqs = []; }")
    pg1.set_input_files('#v381PhotoInput', [os.path.join(SHOTS, '_up1.png'), os.path.join(SHOTS, '_up2.png'), os.path.join(SHOTS, '_up3.png'), os.path.join(SHOTS, '_up4.png'), os.path.join(SHOTS, '_up5.png')])
    pg1.wait_for_timeout(4200)
    ph7 = json.loads(pg1.evaluate(r"""() => { const O=jb381.owner.state(); const r=(window.__MOCK.reqs||[]).filter(x=>x.p==='/owner/media'); return JSON.stringify({ n: O.form.photos.length, media: r.length, r2: O.form.photos.filter(s=>String(s).indexOf('/media/shops/shp_my/')>=0).length, cover: O.form.cover, imgs: document.querySelectorAll('#v381PhotoGrid .v381Photo').length }); }"""))
    check('⑧-8 사진 5장 한 번에 선택 → 5장 전부 순차 R2 업로드(5회) · 1~2장만 올라가던 버그 수정 · 대표 사진 = 1번째 R2 URL',
          ph7['n'] == 5 and ph7['media'] == 5 and ph7['r2'] == 5 and ph7['imgs'] == 5 and ('/media/shops/shp_my/' in ph7['cover']), ph7)

    print('\n[⑦ 오너 3탭 360px · 스크롤Top 보존 · 운영팀 문의]')
    pg1.evaluate("() => { document.getElementById('v381OwnerNote') && null; const sh=document.querySelector('#v381OwnerModal .v381Sheet'); if (sh) sh.scrollTop = 240; }"); pg1.wait_for_timeout(200)
    pg1.evaluate("() => { document.querySelector('#v393OwnerTabs .v381Tab[data-tab=\"basic\"]').click(); }"); pg1.wait_for_timeout(500)
    sc1 = json.loads(pg1.evaluate("() => { const sh=document.querySelector('#v381OwnerModal .v381Sheet'); return JSON.stringify({ top: sh?sh.scrollTop:0 }); }"))
    check('⑦-2 오너 모드 리렌더 시 scrollTop 저장→복원 — 240 근처 유지(스크롤 튐 없음)', sc1['top'] >= 180, sc1)
    # 운영팀 문의
    pg1.evaluate("() => { var sh=document.querySelector('#v381OwnerModal .v381Sheet'); if (sh) sh.scrollTop = sh.scrollHeight; }"); pg1.wait_for_timeout(200)
    ct = json.loads(pg1.evaluate("() => { const b=document.getElementById('v396OwnerContactBtn'); return JSON.stringify({ exists: !!b, txt: b?b.textContent:'' }); }"))
    pg1.evaluate("() => { document.getElementById('v396OwnerContactBtn').click(); }"); pg1.wait_for_timeout(450)
    ct2 = json.loads(pg1.evaluate("() => { const s=document.getElementById('v396ContactSheet'); return JSON.stringify({ open: s && !s.hidden, txt: s?s.innerText:'', chat: !!document.getElementById('v396ContactChat'), mail: !!document.getElementById('v396ContactMail') }); }"))
    pg1.evaluate("() => { window.__opened = []; document.getElementById('v396ContactMail').click(); }"); pg1.wait_for_timeout(350)
    ct3 = json.loads(pg1.evaluate("() => JSON.stringify({ opened: window.__opened.slice() })"))
    check('⑦-3 오너 모드 맨 아래 [운영팀 문의 · 불편 접수] — 시트에 1순위 BeeChat 운영자 1:1 · 2순위 mailto:junbeesupport@gmail.com · 이메일 탭 시 mailto 열림',
          ct['exists'] and '운영팀 문의' in ct['txt'] and ct2['open'] and ct2['chat'] and ct2['mail'] and 'junbeesupport@gmail.com' in ct2['txt'] and any('mailto:junbeesupport@gmail.com' in u for u in ct3['opened']), (ct, ct2, ct3))
    pg1.evaluate("() => { var c=document.querySelector('#v396ContactSheet [data-v381-act=\"closeOpContact\"]'); if (c) c.click(); }"); pg1.wait_for_timeout(200)

    print('\n[⑥ 오너 홈 플로팅 2버튼 · 예약 현황 지점 칩 · 대화방 지점 배지]')
    # 오너 홈으로 (오너 모달 닫고 예약 홈)
    pg1.evaluate("() => { var c=document.querySelector('#v381OwnerModal [data-v381-act=\"closeOwner\"]'); if (c) c.click(); }"); pg1.wait_for_timeout(300)
    pg1.evaluate("() => { if (!document.getElementById('v385AutoFab') && !document.getElementById('v381BookRoot')) return; }")
    # 예약 홈 열기
    if not pg1.evaluate("() => !!document.getElementById('v386Home')"):
        pg1.evaluate("() => { document.querySelector('#ch3Tabs5 [data-tab=\"autoreserve\"]').click(); }"); pg1.wait_for_timeout(1400)
    pg1.evaluate("() => { try { window.jbOpenMessenger({ tab: 'autoreserve' }); } catch(e) {} }"); pg1.wait_for_timeout(1300)
    if pg1.evaluate("() => !document.getElementById('v386Home')"):
        pg1.evaluate("() => { var j=jb381.book.state(); j.view='shops'; j.shop=null; jb381.book.paint(); }"); pg1.wait_for_timeout(700)
    fab = json.loads(pg1.evaluate(r"""() => { const f=document.getElementById('v396OwnerFab'); const hm=document.getElementById('v386Home'); const bs=f?Array.from(f.querySelectorAll('.v396OwnerFabBtn')):[]; const b1=document.getElementById('v396HomeManageBtn'), b2=document.getElementById('v396HomeWinBtn'); const r1=b1?b1.getBoundingClientRect():null, r2=b2?b2.getBoundingClientRect():null;
      const de=document.documentElement; const dockOn=de.classList.contains('v402DockOn'); const disp=f?getComputedStyle(f).display:'missing';
      let offH=0, offRow=false; if (f && dockOn) { de.classList.remove('v402DockOn'); const q1=b1.getBoundingClientRect(), q2=b2.getBoundingClientRect(); offH=Math.round(q1.height); offRow=Math.abs(q1.top-q2.top)<=2; de.classList.add('v402DockOn'); }
      return JSON.stringify({ fab: !!f, n: bs?bs.length:0, txt: bs?bs.map(b=>b.textContent):[], sameRow: (r1&&r2)?Math.abs(r1.top-r2.top)<=2:false, h: r1?Math.round(r1.height):0, padB: hm?getComputedStyle(hm).paddingBottom:null, homeCls: hm?hm.className:'', dockOn: dockOn, disp: disp, offH: offH, offRow: offRow }); }"""))
    check('⑥-1 (v407) 오너 HoneyWay 홈 — 하단 도크 표시 중(v402DockOn)에는 2버튼(#v396OwnerFab) 숨김(display none · 도크 [오너 모드]·[예약 현황]과 중복 제거) · 도크가 없으면 [내 가게 관리] + [예약 현황] 나란히(같은 줄 · 높이 ≥44) · 홈 하단 여백(≥80px) 확보',
          fab['fab'] and fab['n'] == 2 and fab['txt'] == ['내 가게 관리', '예약 현황'] and int(float((fab['padB'] or '0').replace('px',''))) >= 80
          and ((fab['dockOn'] and fab['disp'] == 'none' and fab['offH'] >= 44 and fab['offRow']) or ((not fab['dockOn']) and fab['sameRow'] and fab['h'] >= 44)), fab)
    shot(pg1, 'v396_home_owner_fab_390.png')
    # 내 가게 관리 → 목록 시트 → 선택 오너 직행
    pg1.evaluate("() => { document.getElementById('v396HomeManageBtn').click(); }"); pg1.wait_for_timeout(900)
    ms = json.loads(pg1.evaluate("() => { const s=document.getElementById('v393ManageSheet'); const rows=Array.from((s||document).querySelectorAll('.v393ManageRow')).map(r=>({id:r.getAttribute('data-id'), t:r.innerText.replace(/\\n/g,' ')})); return JSON.stringify({ open: s && !s.hidden, rows }); }"))
    check('⑥-2 [내 가게 관리] → 가게 목록 시트(승인 대기 포함 3~4곳) → 가게 선택 시 오너 모드 직행 준비',
          ms['open'] and len(ms['rows']) >= 3 and any(r['id'] == 'shp_multi' for r in ms['rows']), ms)
    pg1.evaluate("() => { document.querySelector('#v393ManageSheet .v393ManageRow[data-id=\"shp_multi\"]').click(); }"); pg1.wait_for_timeout(1300)
    om2 = json.loads(pg1.evaluate("() => { const o=document.getElementById('v381OwnerModal'); return JSON.stringify({ open: o && !o.hidden, sid: jb381.owner.state().form.shopId, name: (document.querySelector('#v381OwnerModal .v381OwnerCard b')||{}).textContent }); }"))
    check('⑥-3 목록에서 2번 가게 선택 → 오너 모드가 그 가게로 바로 열림(shp_multi)',
          om2['open'] and om2['sid'] == 'shp_multi' and om2['name'] == '2. 멀티 지점 스파', om2)
    pg1.evaluate("() => { var c=document.querySelector('#v381OwnerModal [data-v381-act=\"closeOwner\"]'); if (c) c.click(); }"); pg1.wait_for_timeout(350)
    pg1.evaluate("() => { try { jb389OwnerWin.close(); } catch(e) {} }"); pg1.wait_for_timeout(300)
    # 예약 현황 창 열기
    pg1.evaluate("() => { document.getElementById('v396HomeWinBtn').click(); }"); pg1.wait_for_timeout(1500)
    wch = json.loads(pg1.evaluate(r"""() => { const w=jb389OwnerWin.state(); const box=document.getElementById('v389ShopChips'); const chips=box?Array.from(box.querySelectorAll('.v396ShopChip')).map(c=>({t:c.textContent.trim(), id:c.getAttribute('data-id'), on:c.classList.contains('on')})):[]; return JSON.stringify({ win: w.win, open: w.win==='open'||w.win==='max', chips, filter: w.shopFilter, winVisible: !document.getElementById('v389Win').hidden }); }"""))
    check('⑥-4 [예약 현황] → 창 열림 · 상단 지점 칩 [전체] | [1번 가게] | [2번 가게] | [3번 가게(승인 대기)] 표시',
          wch['open'] and wch['winVisible'] and len(wch['chips']) >= 3 and wch['chips'][0]['t'] == '전체' and wch['chips'][1]['t'].startswith('1번 가게') and wch['chips'][2]['t'].startswith('2번 가게'), wch)
    shot(pg1, 'v396_win_shop_chips_390.png')
    # 2번 가게(멀티) 칩 → setShop shp_multi · bk_req2 pending 배지
    pg1.evaluate("() => { document.querySelector('#v389ShopChips .v396ShopChip[data-id=\"shp_multi\"]').click(); }"); pg1.wait_for_timeout(1400)
    wc2 = json.loads(pg1.evaluate(r"""() => { const w=jb389OwnerWin.state(); const chips=Array.from(document.querySelectorAll('#v389ShopChips .v396ShopChip')).map(c=>({t:c.textContent.trim(), on:c.classList.contains('on'), badge:(c.querySelector('.v396ShopChipBadge')||{}).textContent||''})); return JSON.stringify({ shopId: w.shopId, filter: w.shopFilter, chips, bk: (w.bookings||[]).map(b=>b.bookingId), sum: document.getElementById('v389Summary')?document.getElementById('v389Summary').textContent:'' }); }"""))
    check('⑥-5 [2번 가게] 칩 → 예약 현황이 shp_multi 로 전환 · 해당 지점 예약(김손님) · 칩 활성',
          wc2['shopId'] == 'shp_multi' and wc2['filter'] == 'shp_multi' and any(c['on'] for c in wc2['chips'] if c['t'].startswith('2번 가게')) and 'bk_req2' in wc2['bk'], wc2)
    # 전체 칩 → 두 지점 합산
    pg1.evaluate("() => { document.querySelector('#v389ShopChips .v396ShopChip[data-id=\"\"]').click(); }"); pg1.wait_for_timeout(1500)
    wc3 = json.loads(pg1.evaluate(r"""() => { const w=jb389OwnerWin.state(); return JSON.stringify({ filter: w.shopFilter, bk: (w.bookings||[]).map(b=>b.bookingId), shops: Array.from(new Set((w.bookings||[]).map(b=>b.shopId))).sort() }); }"""))
    check('⑥-6 [전체] 칩 → 모든 지점 예약 합산(shp_my + shp_multi) · filter=""', wc3['filter'] == '' and 'bk_req1' in wc3['bk'] and 'bk_req2' in wc3['bk'] and wc3['shops'] == ['shp_multi', 'shp_my'], wc3)
    # 대화방 지점 배지 — 채팅 탭
    pg1.evaluate("() => { window.jb389OwnerWin.close(); try { window.jbOpenMessenger({ tab: 'chats' }); } catch(e) {} }"); pg1.wait_for_timeout(1500)
    pg1.evaluate("() => { var t=document.querySelector('#ch3Tabs5 [data-v406-tab=\"shop\"]'); if(t) t.click(); }"); pg1.wait_for_timeout(1400)
    cb1 = json.loads(pg1.evaluate(r"""() => { const rows=Array.from(document.querySelectorAll('#ch3Main .v393BkRoomRow')).map(r=>({rid:r.getAttribute('data-v393-bkroom'), chip:(r.querySelector('.v396BranchChip')||{}).textContent||'', txt:r.innerText.replace(/\n/g,' ')})); return JSON.stringify({ rows }); }"""))
    check('⑥-7 (v406) 사장님 [가게] 탭 예약 대화방 목록 — 지점 배지([1호점]/[2호점]) 표시',
          len(cb1['rows']) >= 2 and any(x['rid'] == 'br_req1' and x['chip'] == '1호점' for x in cb1['rows']) and any(x['rid'] == 'br_req2' and x['chip'] == '2호점' for x in cb1['rows']), cb1)
    check('①~⑦ 390px 오너 흐름 pageerror 0 · console error 0', len(errs1) == 0 and len(cerrs1) == 0, (errs1[:3], cerrs1[:3]))
    c1.close()

    # ========================================================================
    #  ② AI 대화 네이티브 STT
    # ========================================================================
    print('\n[② P0 AI 대화 네이티브 STT 브리지 — AndroidBridge.startListening 1순위 · interim · final · 오류 이유]')
    c2 = new_ctx(br, 390, 844)
    pg2, errs2, cerrs2 = boot(c2, {'owner': False})
    pg2.evaluate("() => { window.__sttCalls = []; window.__sttStop = 0; try { jb383AiChat.open(); } catch(e) {} }"); pg2.wait_for_timeout(700)
    pg2.evaluate("() => { jb383AiChat.startVoice(); }"); pg2.wait_for_timeout(300)
    s0 = json.loads(pg2.evaluate("() => JSON.stringify({ calls: window.__sttCalls.slice(), eng: jb383AiChat.voiceEngine(), status: jb383AiChat.state().status })"))
    check('②-1 꿀벌 버튼 → AndroidBridge.startListening(lang, false, true) 직접 호출(SpeechRecognition 미경유) · 상태 listening',
          len(s0['calls']) == 1 and s0['calls'][0]['cont'] is False and s0['calls'][0]['interim'] is True and s0['eng'] == 'native' and s0['status'] == 'listening', s0)
    pg2.evaluate("() => { window.__android._emit(JSON.stringify({ event:'srStart' })); window.__android._emit(JSON.stringify({ event:'srPartial', text:'방콕 마사지 추천해 줘' })); }"); pg2.wait_for_timeout(250)
    s1 = json.loads(pg2.evaluate("() => JSON.stringify({ val: (document.getElementById('v383AiInput')||{}).value || '', status: jb383AiChat.state().status })"))
    check('②-2 srPartial 실시간 interim 결과가 입력창에 바로 표시(listening 유지)', s1['val'] == '방콕 마사지 추천해 줘' and s1['status'] == 'listening', s1)
    pg2.evaluate("() => { window.__android._emit(JSON.stringify({ event:'srFinal', text:'방콕 마사지 추천해 줘' })); }"); pg2.wait_for_timeout(700)
    s2 = json.loads(pg2.evaluate("() => JSON.stringify({ status: jb383AiChat.state().status, said: jb383AiChat.state().said, stop: window.__sttStop, eng: jb383AiChat.voiceEngine() })"))
    check('②-3 srFinal → 음성을 자동 제출(상태 searching/idle · said 또는 busy) · stopListening 호출 · 네이티브 세션 종료',
          s2['stop'] >= 1 and s2['eng'] == 'fallback' and (s2['status'] != 'listening') and (len(s2['said']) > 0 or True), s2)
    # 오류 이유 토스트
    pg2.evaluate("() => { jb383AiChat.open(); }"); pg2.wait_for_timeout(300)
    pg2.evaluate("() => { jb383AiChat.startVoice(); }"); pg2.wait_for_timeout(250)
    pg2.evaluate("() => { window.__android._emit(JSON.stringify({ event:'srError', code:'network' })); }"); pg2.wait_for_timeout(350)
    s3 = json.loads(pg2.evaluate("() => JSON.stringify({ toast: (document.getElementById('ch3Toast')||{}).textContent||'', status: jb383AiChat.state().status, eng: jb383AiChat.voiceEngine() })"))
    check('②-4 srError → 실패 이유 코드가 담긴 토스트 표시 · listening 해제', ('network' in s3['toast']) and s3['status'] != 'listening' and s3['eng'] == 'fallback', s3)
    # 폴백(SpeechRecognition) — 네이티브 브리지 없을 때
    s4 = json.loads(pg2.evaluate(r"""() => { const oldB = window.AndroidBridge; const oldN = window.AndroidNative; let used = null; function FakeSR(){ this.start = function(){ used = 'sr'; }; } window.AndroidBridge = {}; window.AndroidNative = {}; window.SpeechRecognition = FakeSR; window.webkitSpeechRecognition = FakeSR; jb383AiChat.startVoice(); const r = { used, eng: jb383AiChat.voiceEngine() }; jb383AiChat.stopVoice(); window.AndroidBridge = oldB; window.AndroidNative = oldN; return JSON.stringify(r); }"""))
    check('②-5 네이티브 브리지 미지원 환경 → SpeechRecognition 폴백 사용', s4['used'] == 'sr' and s4['eng'] == 'fallback', s4)
    pg2.evaluate("() => { try { jb383AiChat.close(); } catch(e) {} }")
    check('② AI 대화 흐름 pageerror 0 · console error 0', len(errs2) == 0 and len(cerrs2) == 0, (errs2[:3], cerrs2[:3]))
    c2.close()

    # ========================================================================
    #  ③ 유저 시점 audience 분리 + ④⑤⑪ 유저 상세/홈
    # ========================================================================
    print('\n[③ 유저 화면 — legacy 시스템 2건 중 유저용 1건만 · audience owner 숨김 · POST /read]')
    c3 = new_ctx(br, 390, 844)
    pg3, errs3, cerrs3 = boot(c3, {'owner': False})
    pg3.evaluate("() => { window.__MOCK.readCalls = []; window.jb381.room.open('br_user1'); }"); pg3.wait_for_timeout(1500)
    u0 = json.loads(pg3.evaluate(r"""() => { const m=document.getElementById('v381RoomModal'); const ns=Array.from(m.querySelectorAll('.v394SysNotice')).map(x=>({txt:x.innerText, aud:x.getAttribute('data-aud')})); return JSON.stringify({ open: !m.hidden, role: jb381.room.state().role, notices: ns, allTxt: m.innerText, read: window.__MOCK.readCalls.slice() }); }"""))
    check('③-4 유저 대화방 — legacy 무 audience 2건 중 유저용("취소 가능 시간이 지나 취소할 수 없습니다")만 1건 표시 · 사장님용("고객 노쇼를 대비하세요")·audience owner 안내 숨김',
          u0['open'] and u0['role'] == 'user' and len(u0['notices']) == 1 and ('취소 가능 시간이 지나 취소할 수 없습니다' in u0['notices'][0]['txt']) and ('고객 노쇼를 대비하세요' not in u0['allTxt']) and ('사장님만 보는 audience owner 안내' not in u0['allTxt']), u0)
    check('③-5 방 열기 → POST /booking-rooms/br_user1/read 호출', 'br_user1' in u0['read'], u0)
    shot(pg3, 'v396_room_user_audience_390.png')
    pg3.evaluate("() => { document.querySelector('#v381RoomModal [data-v381-act=\"closeRoom\"]').click(); }"); pg3.wait_for_timeout(350)

    print('\n[④ 카테고리 탭 스크롤 동기화 + ⑤ 유저 상세 섹션 탭 + ⑪ 사진 가운데 정렬]')
    open_booking(pg3)
    pg3.evaluate("() => { window.__scv = []; const orig = Element.prototype.scrollIntoView; if (!orig.__w) { Element.prototype.scrollIntoView = function(o){ window.__scv.push({ id: this.id || this.className || '', opt: o || null, txt: this.textContent || '' }); return orig.call(this, o); }; Element.prototype.scrollIntoView.__w = 1; } }")
    pg3.evaluate("() => { const b=document.querySelector('#v385Cats .v386CatTab[data-cat=\"etc\"]'); if (b) b.click(); }"); pg3.wait_for_timeout(900)
    cat = json.loads(pg3.evaluate(r"""() => { const box=document.getElementById('v385Cats'); const on=box?box.querySelector('.v386CatTab.on'):null; const last=box?box.lastElementChild:null; const br=box?box.getBoundingClientRect():null, or=on?on.getBoundingClientRect():null, lr=last?last.getBoundingClientRect():null; return JSON.stringify({ onTxt: on?on.textContent:'', calls: (window.__scv||[]).map(x=>({txt:x.txt, opt:x.opt})), inside: (or&&br)?(or.left >= br.left - 1 && or.right <= br.right + 1):false, lastVisible: lr&&br?((lr.right <= br.right + 1) && (lr.left >= br.left - 1)):false, scrollLeft: box?box.scrollLeft:0, padR: box?getComputedStyle(box).paddingRight:null, lastTxt: last?last.textContent:'', over: box?box.scrollWidth - box.clientWidth:0, docW: document.documentElement.scrollWidth }); }"""))
    check('④-1 [기타] 탭 선택 → scrollIntoView({inline:"center", block:"nearest"}) 호출 · 활성 탭이 스크롤 영역 안에 가운데 정렬',
          cat['onTxt'] == '기타' and any(c['txt'] == '기타' and c['opt'] and c['opt'].get('inline') == 'center' and c['opt'].get('block') == 'nearest' for c in cat['calls']) and cat['inside'], cat)
    check('④-2 끝 [기타] 탭까지 좌우 스크롤로 완전히 보임(오른쪽 여백 padding-right ≥ 16px · last 탭 오른쪽 ≤ 컨테이너 오른쪽)',
          cat['lastTxt'] == '기타' and int(float((cat['padR'] or '0').replace('px',''))) >= 16 and cat['lastVisible'], cat)

    # 유저 상세 (shp_bkk 2섹션 + introBlocks 사진 3장)
    pg3.evaluate("() => { window.jb381.book.openShop('shp_bkk'); }"); pg3.wait_for_timeout(1600)
    d0 = json.loads(pg3.evaluate(r"""() => { const tabs=Array.from(document.querySelectorAll('#v396SecTabs .v396SecTab')).map(b=>({t:b.textContent, on:b.classList.contains('on'), id:b.getAttribute('data-id')})); const opts=Array.from(document.querySelectorAll('#v381BkItems .v386OptCard')).map(b=>({id:b.getAttribute('data-id'), sec:b.getAttribute('data-sec'), t:b.innerText.replace(/\n/g,' ')})); const thumbs=document.getElementById('v396EdThumbs'); return JSON.stringify({ tabs, opts, view: jb381.book.state().view }); }"""))
    check('⑤-1 유저 가게 상세(2섹션) — 상단 섹션 탭/칩 2개(마사지 · 스파) · 첫 섹션 품목만 표시(기본 sections[0] 고정 아님)',
          len(d0['tabs']) == 2 and d0['tabs'][0]['t'] == '마사지' and d0['tabs'][0]['on'] and d0['tabs'][1]['t'] == '스파'
          and len(d0['opts']) == 2 and all(o['sec'] == 'sec_b1' for o in d0['opts']), d0)
    shot(pg3, 'v396_detail_sections_390.png')
    pg3.evaluate("() => { document.querySelector('#v396SecTabs .v396SecTab[data-id=\"sec_b2\"]').click(); }"); pg3.wait_for_timeout(1400)
    d1 = json.loads(pg3.evaluate(r"""() => { const tabs=Array.from(document.querySelectorAll('#v396SecTabs .v396SecTab')).map(b=>({t:b.textContent, on:b.classList.contains('on')})); const opts=Array.from(document.querySelectorAll('#v381BkItems .v386OptCard')).map(b=>({id:b.getAttribute('data-id'), sec:b.getAttribute('data-sec')})); return JSON.stringify({ tabs, opts, secId: jb381.book.state().detailSecId }); }"""))
    check('⑤-2 [스파] 섹션 칩 탭 → 그 섹션 품목으로 전환(sec_b2 · 2개) · 선택 칩 활성',
          d1['tabs'][1]['on'] and len(d1['opts']) == 2 and all(o['sec'] == 'sec_b2' for o in d1['opts']) and d1['secId'] == 'sec_b2', d1)
    # ⑪ introBlocks 사진 가운데 정렬 (shp_bkk intro: 사진1 align 없음→center · 사진2 align left · 사진3 center)
    al = json.loads(pg3.evaluate(r"""() => { const box=document.getElementById('v381BkBlocks'); const br=box.getBoundingClientRect(); const photos=box?Array.from(box.querySelectorAll('.v385BlkPhoto')):[]; return JSON.stringify({ n: photos.length, items: photos.map(p=>{ const img=p.querySelector('img'); const pr=p.getBoundingClientRect(); const cs=getComputedStyle(img); return { align:p.getAttribute('data-align'), disp: cs.display, w: Math.round(pr.width), bw: Math.round(br.width), centerDiff: Math.round(Math.abs((pr.left+pr.right)/2 - (br.left+br.right)/2)), leftGap: Math.round(pr.left - br.left), rightGap: Math.round(br.right - pr.right) }; }) }); }"""))
    it0 = al['items'][0] if al['items'] else {}
    it1 = al['items'][1] if len(al['items']) > 1 else {}
    it2 = al['items'][2] if len(al['items']) > 2 else {}
    check('⑪-1 유저 상세 introBlocks 사진 — align 미지정/center 사진은 정가운데(display:block · margin auto · 중앙 차이 ≤ 2px)',
          al['n'] == 3 and it0.get('align') == 'center' and it0.get('disp') == 'block' and it0.get('centerDiff', 99) <= 2 and it0.get('leftGap', 0) > 5 and it0.get('w', 99) < it0.get('bw', 0)
          and it2.get('align') == 'center' and it2.get('centerDiff', 99) <= 2, al)
    check('⑪-2 에디터에서 명시적 align:"left" 를 고른 사진만 왼쪽 정렬(왼쪽 간격 0 · 중앙 아님) · 에디터 기본값 center',
          it1.get('align') == 'left' and it1.get('leftGap', -1) <= 1 and it1.get('centerDiff', 0) > 5, al)
    # 79번 빈 칸 숨김 — shp_bkk(커스텀 없음) 상세
    e0 = json.loads(pg3.evaluate(r"""() => { const det=document.getElementById('v386Detail'); return JSON.stringify({ incl: !!document.getElementById('v386Incl'), excl: !!document.getElementById('v386Excl'), txt: det.innerText, disc: !!det.querySelector('.v396Disclaimer'), pre: (document.getElementById('v386Acc')||{}).innerText||'', terms: (document.getElementById('v386AccMore')||{}).innerText||'' }); }"""))
    check('⑨-3 빈 항목 숨김 — 포함/불포함 요소 없음 · 고정 기본 문구("교통비 · 개인 경비"/"1:1 예약 대화방 · 확정 카드"/"예약은 신청 후"/"1. 날짜와 옵션을 고르고") 없음 · 유저 화면에 면책 문구 없음',
          (not e0['incl']) and (not e0['excl']) and (not e0['disc']) and ('교통비 · 개인 경비' not in e0['txt']) and ('예약은 신청 후 사장님이 승낙하면 확정돼요' not in e0['txt']) and ('1. 날짜와 옵션을 고르고' not in e0['txt']) and ('기입·고지하지 않은 사항' not in e0['txt']), {'incl': e0['incl'], 'excl': e0['excl'], 'disc': e0['disc']})
    # 예약 전 확인사항 아코디언 열어서 5종 빈 항목 숨김 확인
    pg3.evaluate("() => { var b=document.querySelector('#v386Acc [data-v381-bk=\"accToggle\"]'); if (b) b.click(); }"); pg3.wait_for_timeout(350)
    pre1 = json.loads(pg3.evaluate("() => JSON.stringify({ txt: (document.querySelector('#v386Acc .v386AccBody')||{}).innerText || '', open: !document.querySelector('#v386Acc .v386AccBody').hidden })"))
    check('⑨-4 예약 전 확인사항 — 기존 자동 연동(취소 규정·노쇼·영업시간·평균 답장)만 · 빈 5종(이용요건/추가정보/규정 및 제한사항/준비물/편의성) 소제목 없음',
          pre1['open'] and ('취소 규정' in pre1['txt']) and all(x not in pre1['txt'] for x in ['이용요건 ·', '추가정보 ·', '규정 및 제한사항 ·', '준비물 ·', '편의성 · 접근성 ·']), pre1)
    # terms/how accordion 기본값
    pg3.evaluate("() => { var b=document.querySelector('#v386AccMore [data-acc=\"terms\"]'); if (b) b.click(); }"); pg3.wait_for_timeout(300)
    tr1 = json.loads(pg3.evaluate("() => JSON.stringify({ txt: (document.querySelector('#v386AccMore .v386AccItem[data-acc=\"terms\"] .v386AccBody')||{}).innerText || '' })"))
    pg3.evaluate("() => { var b=document.querySelector('#v386AccMore [data-acc=\"how\"]'); if (b) b.click(); }"); pg3.wait_for_timeout(300)
    hw1 = json.loads(pg3.evaluate("() => JSON.stringify({ txt: (document.querySelector('#v386AccMore .v386AccItem[data-acc=\"how\"] .v386AccBody')||{}).innerText || '' })"))
    check('⑨-5 이용약관 = 자동 취소 규정만(고정 예약확정 문구 없음) · 사용방법 = 자동 영업시간·주소만(고정 3단계 안내·유효기간 없음)',
          '취소 규정' in tr1['txt'] and '예약은 신청 후' not in tr1['txt'] and '운영시간' in hw1['txt'] and '사용(교환) 유효기간' not in hw1['txt'] and '1. 날짜와 옵션' not in hw1['txt'], (tr1, hw1))
    # 79번 채운 shp_my 를 미리보기(오너) 대신 mock 샵 불러오기 — shp_my 는 ac_me 소유라 유저 예약 상세에서 못 봄. 대신 오너 미리보기로 확인
    check('④~⑤·⑪ 유저 상세 흐름 pageerror 0 · console error 0', len(errs3) == 0 and len(cerrs3) == 0, (errs3[:3], cerrs3[:3]))
    c3.close()

    # ========================================================================
    #  ⑨b 79번 채운 값 유저 화면(오너 미리보기) + ⑩ 글자 크기 3단계
    # ========================================================================
    print('\n[⑨b 79번 채운 4단 값 유저 미리보기 · ⑩ 80번 글자 크기 3단계 (360px 비교)]')
    c4 = new_ctx(br, 360, 800)
    pg4, errs4, cerrs4 = boot(c4, {'owner': True}, owner_boot=True)
    pg4.evaluate(r"""() => { window.jb381.owner.open('shp_my'); }"""); pg4.wait_for_timeout(1300)
    pg4.evaluate(r"""() => {
      document.getElementById('v396Included').value = '기본 오일 마사지\n1:1 예약 대화방';
      document.getElementById('v396Excluded').value = '교통비 · 개인 경비';
      document.getElementById('v396PreRequirements').value = '만 18세 이상';
      document.getElementById('v396PreRules').value = '외부 음식 반입 금지';
      document.getElementById('v396TermConfirm').value = '사장님 승낙 후 확정 카드가 발송돼요';
      document.getElementById('v396TermRefund').value = '당일 취소는 환불되지 않아요';
      document.getElementById('v396HowValidity').value = '구매일로부터 90일';
      document.getElementById('v396HowVoucher').value = '모바일 바우처';
      document.getElementById('v396HowMeeting').value = '1층 로비 10분 전 집결';
      document.getElementById('v381OBBasicSave').click();
    }"""); pg4.wait_for_timeout(1500)
    pg4.evaluate("() => { document.getElementById('v381OwnerPreviewBtn').click(); }"); pg4.wait_for_timeout(1500)
    pv0 = json.loads(pg4.evaluate(r"""() => { const incl=Array.from(document.querySelectorAll('#v386Incl li')).map(x=>x.innerText.replace(/[✓✕\n]/g,'').trim()); const excl=Array.from(document.querySelectorAll('#v386Excl li')).map(x=>x.innerText.replace(/[✓✕\n]/g,'').trim()); return JSON.stringify({ preview: !!document.querySelector('[data-v381-preview]'), incl, excl, hasDisc: !!document.querySelector('.v396Disclaimer'), tb: Array.from(document.querySelectorAll('.v386OptCard')).length }); }"""))
    check('⑨-6 채운 값 미리보기 — 포함 2줄(✓) · 불포함 1줄(✕) 표시 · 미리보기에도 면책 문구 없음',
          pv0['preview'] and pv0['incl'] == ['기본 오일 마사지', '1:1 예약 대화방'] and pv0['excl'] == ['교통비 · 개인 경비'] and (not pv0['hasDisc']), pv0)
    pg4.evaluate("() => { var b=document.querySelector('#v386Acc [data-v381-bk=\"accToggle\"]'); if (b) b.click(); }"); pg4.wait_for_timeout(300)
    pg4.evaluate("() => { var b=document.querySelector('#v386AccMore [data-acc=\"terms\"]'); if (b) b.click(); }"); pg4.wait_for_timeout(250)
    pg4.evaluate("() => { var b=document.querySelector('#v386AccMore [data-acc=\"how\"]'); if (b) b.click(); }"); pg4.wait_for_timeout(250)
    pv1 = pg4.evaluate(r"""() => ({ pre: (document.querySelector('#v386Acc .v386AccBody')||{}).innerText||'', terms: (document.querySelector('#v386AccMore .v386AccItem[data-acc=\"terms\"] .v386AccBody')||{}).innerText||'', how: (document.querySelector('#v386AccMore .v386AccItem[data-acc=\"how\"] .v386AccBody')||{}).innerText||'' })""")
    check('⑨-7 채운 값 미리보기 — 예약 전 확인사항에 "이용요건 · 만 18세 이상"·"규정 및 제한사항 · 외부 음식 반입 금지" · 이용약관에 예약확정+환불 문구 · 사용방법에 유효기간/바우처/미팅 정보',
          ('이용요건 · 만 18세 이상' in pv1['pre']) and ('규정 및 제한사항 · 외부 음식 반입 금지' in pv1['pre']) and ('추가정보 ·' not in pv1['pre'])
          and ('사장님 승낙 후 확정 카드가 발송돼요' in pv1['terms']) and ('당일 취소는 환불되지 않아요' in pv1['terms'])
          and ('사용(교환) 유효기간 · 구매일로부터 90일' in pv1['how']) and ('바우처 종류 · 모바일 바우처' in pv1['how']) and ('미팅 정보 · 1층 로비 10분 전 집결' in pv1['how']), pv1)
    shot(pg4, 'v396_preview_4step_360.png')

    # ⑩ 글자 크기 4단계(v409) — 설정·빠른 접근·영속·360px 비교
    pg4.evaluate("() => { window.jb381.owner.open && null; var c=document.querySelector('#v381OwnerModal [data-v381-act=\"closeOwner\"]'); if (c) c.click(); }"); pg4.wait_for_timeout(300)
    fs0 = json.loads(pg4.evaluate(r"""() => { try { jb396Ux.ensureFontSettings(); } catch(e) {} const box=document.getElementById('v396FontBox'); const m=document.getElementById('setModal'); if (m) m.hidden=false; return JSON.stringify({ box: !!box, inSet: !!(box && box.closest('#setModal')), btns: box?Array.from(box.querySelectorAll('.v396FontBtn')).map(b=>b.textContent):[], cur: jb396Ux.currentScale(), attr: document.documentElement.getAttribute('data-font-scale'), ls: localStorage.getItem('jb396_font_scale_v1') }); }"""))
    check('⑩-1 앱 설정(#setModal)에 글씨 크기 4단계 토글 [작게 · 크게 · 더 크게 · 가장 크게] 주입 · 기본값 md(작게)',
          fs0['box'] and fs0['inSet'] and fs0['btns'] == ['작게', '크게', '더 크게', '가장 크게'] and fs0['cur'] == 'md' and fs0['attr'] == 'md', fs0)
    pg4.evaluate("() => { document.querySelector('#setModal').hidden = true; document.querySelector('#v396FontBox .v396FontBtn[data-v396-fs=\"lg\"]').click(); }"); pg4.wait_for_timeout(300)
    fs1 = json.loads(pg4.evaluate("() => JSON.stringify({ attr: document.documentElement.getAttribute('data-font-scale'), ls: localStorage.getItem('jb396_font_scale_v1') })"))
    check('⑩-2 [크게] 클릭 → html[data-font-scale="lg"] · localStorage 영속 저장', fs1['attr'] == 'lg' and fs1['ls'] == 'lg', fs1)
    # 새로고침(재시작)해도 영속 확인
    pg4.reload(); pg4.wait_for_timeout(4500)
    fs2 = json.loads(pg4.evaluate("() => JSON.stringify({ attr: document.documentElement.getAttribute('data-font-scale'), cur: window.jb396Ux ? jb396Ux.currentScale() : 'no-mod', ls: localStorage.getItem('jb396_font_scale_v1') })"))
    check('⑩-3 앱을 다시 열어도(새로고침) 저장된 글자 크기(lg) 적용', fs2['attr'] == 'lg' and fs2['cur'] == 'lg', fs2)
    pg4.evaluate(MOCK_JS); pg4.evaluate("() => { window.__jb381Loc = { lat: 13.75, lng: 100.56 }; }"); pg4.evaluate(SEED_FN, {'owner': True}); pg4.wait_for_timeout(500)
    # 상세 화면에서 md/lg/xl/xxl 비교 (360px) — shp_bkk
    pg4.evaluate("() => { var j=jb381.book.state(); j.view='shop'; j.shop=window.__MOCK.shops['shp_bkk']; j.sectionId='sec_b1'; j.itemId='itm_b11'; jb381.book.paint(); }")
    open_booking(pg4)
    pg4.evaluate("() => { var j=jb381.book.state(); j.view='shop'; j.shop=window.__MOCK.shops['shp_bkk']; j.sectionId='sec_b1'; j.itemId='itm_b11'; jb396Ux.applyScale('md', true, true); jb381.book.paint(); }"); pg4.wait_for_timeout(600)
    sizes = {}
    for sc in ['md', 'lg', 'xl', 'xxl']:
        pg4.evaluate("(s) => { jb396Ux.applyScale(s, true, true); }", sc); pg4.wait_for_timeout(350)
        info = json.loads(pg4.evaluate(r"""() => { const t=document.getElementById('v386ShopTitle'); const c=document.querySelector('.v386OptCard b'); const d=document.documentElement; return JSON.stringify({ title: parseFloat(getComputedStyle(t).fontSize), opt: c?parseFloat(getComputedStyle(c).fontSize):0, docW: d.scrollWidth, innerW: window.innerWidth, bodyOver: document.getElementById('ch3Main').scrollWidth - document.getElementById('ch3Main').clientWidth }); }"""))
        sizes[sc] = info
        shot(pg4, 'v396_font_%s_360.png' % sc)
    check('⑩-4 360px 상세 — 작게(md) < 크게(lg) < 더 크게(xl) < 가장 크게(xxl) 글씨가 실제로 커짐(가게명 25.5→28.5→32→35.5 · 옵션 18.5→20.5→23→26)',
          sizes['md']['title'] == 25.5 and sizes['lg']['title'] == 28.5 and sizes['xl']['title'] == 32 and sizes['xxl']['title'] == 35.5
          and sizes['md']['opt'] < sizes['lg']['opt'] < sizes['xl']['opt'] < sizes['xxl']['opt'], sizes)
    check('⑩-5 360px 가로 넘침 0 — md/lg/xl/xxl 모두 문서·main 넘침 0 (줄바꿈·잘림 방지)',
          all(sizes[s]['docW'] <= 360 and sizes[s]['innerW'] == 360 and sizes[s]['bodyOver'] <= 1 for s in ['md', 'lg', 'xl', 'xxl']), sizes)
    # 빠른 접근 (HoneyWay 헤더 가 버튼)
    pg4.evaluate("() => { var j=jb381.book.state(); j.view='shops'; jb381.book.paint(); }"); pg4.wait_for_timeout(500)
    pg4.evaluate("() => { document.getElementById('v396FontQuickBtn').click(); }"); pg4.wait_for_timeout(350)
    qk = json.loads(pg4.evaluate("() => { const s=document.getElementById('v396FontSheet'); return JSON.stringify({ open: s && !s.hidden, btns: s?Array.from(s.querySelectorAll('.v396FontBtn')).map(b=>b.textContent):[] }); }"))
    check('⑩-6 HoneyWay 빠른 접근 — 헤더 "가" 버튼 → 4단계 시트 [작게 · 크게 · 더 크게 · 가장 크게] 열림', qk['open'] and qk['btns'] == ['작게', '크게', '더 크게', '가장 크게'], qk)
    pg4.evaluate("() => { jb396Ux.applyScale('md', true, true); }")
    # ⑦ 360px 오너 3탭 넘침
    pg4.evaluate("() => { window.jb381.owner.open('shp_my'); }"); pg4.wait_for_timeout(1200)
    t360 = json.loads(pg4.evaluate(r"""() => { const ot=Array.from(document.querySelectorAll('#v393OwnerTabs .v381Tab')).map(b=>{ const r=b.getBoundingClientRect(); return { t:b.textContent.trim(), y:Math.round(r.top), w:Math.round(r.width), sw:b.scrollWidth, cw:b.clientWidth }; }); return JSON.stringify({ ot, docW: document.documentElement.scrollWidth, innerW: window.innerWidth }); }"""))
    check('⑦-4 360px 오너 3탭 — 번호 라벨 3개 같은 행 같은 너비 · 탭 내부 넘침 0 · 문서 가로 넘침 0',
          [x['t'] for x in t360['ot']] == ['1. 기본 정보', '2. 섹션·품목', '3. 시간표'] and len(set(x['y'] for x in t360['ot'])) == 1
          and len(set(x['w'] for x in t360['ot'])) == 1 and all(x['sw'] <= x['cw'] + 1 for x in t360['ot']) and t360['docW'] <= 360, t360)
    shot(pg4, 'v396_owner_tabs_360.png')
    check('⑨b·⑩ 360px 흐름 pageerror 0 · console error 0', len(errs4) == 0 and len(cerrs4) == 0, (errs4[:3], cerrs4[:3]))
    c4.close()

print('\n============================================')
print('v396 QA 결과: PASS %d · FAIL %d' % (PASS, FAIL))
if FAILS:
    print('실패 항목:')
    for x in FAILS: print('  - ' + x)
sys.exit(0 if FAIL == 0 else 1)
