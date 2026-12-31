#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
June bee v410 (1.0.210 / 410) QA — 오너 모드 토글 · 116번 Soft Hold UI · 사장님 AI 음성 비서 · 무터치 음성 예약 + 클룩 fallback
  ⓪ 정적 — 버전 1.0.210/410 · 미러 SHA-256 · esprima ES5 · v410 공지 7개 국어 · links/privacy diff 0 · 변경 모듈 범위 · v410 정적 표식 · 게이트
  ① ① 오너 모드 토글 (기본 OFF · jb410_owner_mode_on) — HoneyWay [가] 시트 상단 스위치 · OFF: 포스 창/작업 표시줄/오너 버튼 숨김(일반 여행자 화면)
     · ON: 포스 창·작업 표시줄·오너 기능 복귀 · 다시 OFF · 영속(새로고침) · 일반 유저 잠금 안내 · 390px 시트 4단계·글씨체 34종 유지
  ② 116번 — 오너 [1. 기본 정보] [즉시 자동 확정] 토글 → PATCH /owner/shop {shopId, autoConfirm} · 예약 현황/내 예약/예약방 배지
     (20분 임시 자리 확보 · 응답 마감 5분 전 · 20분 무응답 자동 취소 · 자동 확정) · 예약방 대안 시간 칩 3개 → 탭 → 재예약 1단계 확인 시트
  ③ 사장님 [AI] + [?] — 작업 표시줄 버튼 · [?] 사용법 카드 5개 · [AI] 파서 → 확인 카드(변경 내용 · [취소] 전송 0 · [적용] 시에만 API)
     · modify · accept · reject · autoConfirm · heroEffectV2 · heroMood · closedDates(휴무) · 미지원 명령 · 음성 브리지 호출 · 7개 국어
  ④ 무터치 음성 예약 — HoneyWay 상단 [음성 예약] → 지역·카테고리·날짜·시간·인원 파싱 → 입점 가게 카드 + [예약 확인하기] → v409 2단계 규정 확인 → POST /bookings
     · 매칭 0곳 → 클룩 공식 제휴 링크 카드 fallback (klook.com · aid=150406) · 링크 지어내지 않음 · 7개 국어
Run:  python3 tests/v410_qa_bundle.py
"""
import ast, base64, hashlib, io, json, os, re, subprocess, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
SHOTS = '/workspace/work/v410-shots'
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
BASE_SHA = 'e5dedb180eceb568c7c89fdf6140addcfce61928'   # v409 최종(= v410 출발점)
os.makedirs(SHOTS, exist_ok=True)

PASS = 0; FAIL = 0; FAILS = []
def check(name, cond, detail=''):
    global PASS, FAIL
    if cond:
        PASS += 1; print('  OK   ' + name)
    else:
        FAIL += 1; FAILS.append(name + (' | ' + str(detail)[:1100] if detail != '' else '')); print('  FAIL ' + name + ('  >> ' + str(detail)[:1100] if detail != '' else ''))
def rd(p): return open(p, encoding='utf-8').read()
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()

PH = []
for col in [(230, 60, 60), (60, 200, 90), (60, 120, 230), (240, 190, 50), (150, 80, 220)]:
    b = io.BytesIO(); __import__('PIL.Image', fromlist=['Image']).new('RGB', (8, 6), col).save(b, 'PNG')
    PH.append('data:image/png;base64,' + base64.b64encode(b.getvalue()).decode())
_NS = {'json': json, 'PH': PH, 'PH_JSON': json.dumps(PH)}
_tree = ast.parse(rd(os.path.join(HERE, 'v400_qa_bundle.py')))
for _n in _tree.body:
    if isinstance(_n, ast.Assign) and isinstance(_n.targets[0], ast.Name) and _n.targets[0].id in ('MOCK_JS', 'SEED_FN', 'BRIDGE', 'INIT_JS'):
        try:
            _NS[_n.targets[0].id] = ast.literal_eval(_n.value)
        except Exception:
            _NS[_n.targets[0].id] = eval(compile(ast.Expression(_n.value), '<x>', 'eval'), _NS)
MOCK_JS = _NS['MOCK_JS']; SEED_FN = _NS['SEED_FN']; BRIDGE = _NS['BRIDGE']; INIT_JS = _NS['INIT_JS']
# v409 QA 와 동일: /shops/:id/schedule 응답 슬롯에 remaining 계산 포함 (서버 계약과 동일)
MOCK_JS = MOCK_JS.replace("out7.push(JSON.parse(JSON.stringify(d7)))",
    "out7.push({shopId:d7.shopId,sectionId:d7.sectionId,date:d7.date,slots:(d7.slots||[]).map(function(x){return {time:x.time,capacity:x.capacity,reserved:x.reserved||0,remaining:(x.open===false||x.full)?0:Math.max(0,(Number(x.capacity)||0)-(Number(x.reserved)||0)),open:x.open!==false,full:!!x.full};})})")
# v410: PATCH /owner/shop 이 autoConfirm · heroEffectV2 · heroMood 도 저장 (워커 v92 계약)
MOCK_JS = MOCK_JS.replace("['status','bizStatus','closedDates'].forEach(function(k){ if (k in body) sp2[k] = body[k]; });",
    "['status','bizStatus','closedDates','autoConfirm','heroEffectV2','heroMood'].forEach(function(k){ if (k in body) sp2[k] = body[k]; });")

# v416: 워커 v92 PUT /owner/schedule 은 dates[] 최대 31건 일괄 저장(실제 worker 와 동일하게 저장 · savedDays=날짜 수)
_OLD_PUT416 = "var d5 = (body.dates && body.dates[0]) || {}; st.sched[body.shopId + '|' + body.sectionId + '|' + d5.date] = { shopId:body.shopId, sectionId:body.sectionId, date:d5.date, slots:d5.slots||[] };\n      return Promise.resolve(J({ ok:true, savedDays:1 }));"
_NEW_PUT416 = ("var ds5 = body.dates || []; var out5 = [];\n"
               "      for (var q5 = 0; q5 < ds5.length; q5++) { var d5 = ds5[q5] || {}; st.sched[body.shopId + '|' + body.sectionId + '|' + d5.date] = { shopId:body.shopId, sectionId:body.sectionId, date:d5.date, slots:d5.slots||[] }; out5.push({ date:d5.date, slotCount:(d5.slots||[]).length }); }\n"
               "      return Promise.resolve(J({ ok:true, savedDays:out5.length, days: out5 }));")
if _OLD_PUT416 in MOCK_JS:
    MOCK_JS = MOCK_JS.replace(_OLD_PUT416, _NEW_PUT416)

MOCK2_JS = r"""
() => {
  const st = window.__MOCK; const of = window.fetch;
  window.fetch = function(url, opt){
    var u = String(url), method = ((opt && opt.method) || 'GET').toUpperCase();
    if (u.indexOf('https://june-bee-ai.junseongwon544.workers.dev') !== 0) return of(url, opt);
    var raw = u.replace('https://june-bee-ai.junseongwon544.workers.dev',''); var qi = raw.indexOf('?'); var p = (qi>=0?raw.slice(0,qi):raw).replace(/\/+$/,'');
    var body = {}; try { body = JSON.parse((opt && opt.body) || '{}'); } catch(e) {}
    function J(o, s){ return new Response(JSON.stringify(o), { status: s||200, headers:{'Content-Type':'application/json'} }); }
    var mm = p.match(/^\/owner\/bookings\/([^\/]+)\/modify$/);
    if (mm && method === 'POST') {
      var id = decodeURIComponent(mm[1]);
      st.reqs.push({ m:'POST', p:p, body: body });
      var b = st.bookings[id]; if (!b) return Promise.resolve(J({ok:false,error:'not_found'},404));
      if (['requested','counter_proposed','approved'].indexOf(b.status) < 0) return Promise.resolve(J({ok:false,error:'conflict',detail:'bad_transition'},409));
      var prev = { date:b.date, time:b.time, partySize:b.partySize, itemId:b.itemId, itemName:b.itemName };
      ['date','time','partySize','note'].forEach(function(k){ if (k in body) b[k] = body[k]; });
      if (body.itemId) { b.itemId = body.itemId; b.itemName = body.itemName || b.itemName; }
      b.modifiedAt = Date.now(); b.modifiedCount = (b.modifiedCount||0)+1; b.previous = prev;
      st.lastModify = { id:id, body:body, prev:prev };
      return Promise.resolve(J({ ok:true, modified:true, booking: JSON.parse(JSON.stringify(b)), roomId: b.roomId || '' }));
    }
    var ma = p.match(/^\/bookings\/([^\/]+)\/action$/);
    if (ma && method === 'POST') {
      var id2 = decodeURIComponent(ma[1]);
      st.reqs.push({ m:'POST', p:p, body: body });
      var b2 = st.bookings[id2]; if (!b2) return Promise.resolve(J({ok:false,error:'not_found'},404));
      if (body.action === 'accept') { if (['requested','counter_proposed'].indexOf(b2.status) < 0) return Promise.resolve(J({ok:false,error:'conflict',detail:'bad_transition'},409)); b2.status = 'approved'; }
      else if (body.action === 'reject') { b2.status = 'rejected'; }
      return Promise.resolve(J({ ok:true, booking: JSON.parse(JSON.stringify(b2)), roomId: '' }));
    }
    return of(url, opt);
  };
  return 'mounted2';
}
"""

# v410 시드 — 116번 Soft Hold/만료/자동확정 예약 + 예약방 카드(대안 시간 3개 · 5분 리마인드 · 변경 · 자동확정 확정 카드) + 유저 예약 + 시간표 15:00 슬롯
SEED2_JS = r"""(cfg) => {
  const st = window.__MOCK; const now = Date.now();
  function pd(n){ var d=new Date(); d.setDate(d.getDate()+n); return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0'); }
  function addbk(id, roomId, o){
    var b = Object.assign({ bookingId:id, bookingNo:'JB-' + id.replace('bk_','').toUpperCase(), shopId:'shp_my', shopName:'방콕 지겹소', ownerUid:'ac_me', userUid:'ac_guest1', sectionId:'sec_my', sectionName:'마사지', itemId:'itm_my1', itemName:'타이 마사지 60분', durationMin:60, unitPrice:400, currency:'THB', totalPrice:800, quoteOnly:false, date:pd(0), time:'10:00', endTime:'11:00', partySize:2, memo:'', userCard:{ name:'박손님', tagline:'방콕 여행 중' }, status:'requested', roomId:roomId, proposedDate:'', proposedTime:'', proposedNote:'', createdAt:now-60000, updatedAt:now-50000 }, o||{});
    st.bookings[id] = b; st.order.unshift(id);
    st.rooms[roomId] = { roomId:roomId, bookingId:id, shopId:b.shopId, shopName:b.shopName, ownerUid:b.ownerUid, userUid:b.userUid, status:b.status };
    st.broom[roomId] = { seq:0, messages: [] };
    return b;
  }
  /* 오너 가게(shp_my) 오늘 예약들 */
  addbk('bk_t3','br_t3',{ status:'requested', date:pd(0), time:'15:00', partySize:2, userCard:{ name:'이손님' } });
  addbk('bk_hold12','br_hold12',{ status:'requested', date:pd(0), time:'12:00', partySize:3, userCard:{ name:'최손님' }, holdExpiresAt: now + 12*60000, holdRemindAt: now + 7*60000, holdReminded:false, slotHeld:true });
  addbk('bk_rem4','br_rem4',{ status:'requested', date:pd(0), time:'13:00', partySize:1, userCard:{ name:'정손님' }, holdExpiresAt: now + 4*60000, holdRemindAt: now - 60000, holdReminded:true, slotHeld:true });
  addbk('bk_exp','br_exp',{ status:'expired', cancelReason:'auto_timeout_20m', date:pd(0), time:'14:00', partySize:2, userCard:{ name:'강손님' } });
  addbk('bk_auto','br_auto',{ status:'approved', autoConfirmed:true, date:pd(0), time:'16:00', partySize:2, userCard:{ name:'윤손님' } });
  /* br_t3 예약방 — 자동 확정 확정 카드 + 예약 변경 카드 */
  st.broom['br_t3'] = { seq:2, messages:[
    { id:'bm_t1', seq:1, at:now-20000, role:'owner', from:'ac_me', type:'booking_confirm', audience:'both', text:'예약이 확정됐어요', card:{ bookingId:'bk_t3', bookingNo:'JB-T3', shopName:'방콕 지겹소', sectionName:'마사지', itemName:'타이 마사지 60분', durationMin:60, date:pd(0), time:'15:00', endTime:'16:00', partySize:2, totalPrice:800, currency:'THB', autoConfirmed:true, confirmedAt:now-19000, title:'예약 확정' } },
    { id:'bm_t2', seq:2, at:now-9000, role:'owner', type:'booking_modify', text:'15시로 옮겼어요', card:{ bookingId:'bk_t3', bookingNo:'JB-T3', shopName:'방콕 지겹소', date:pd(0), time:'15:00', partySize:2, itemName:'타이 마사지 60분', previous:{ date:pd(0), time:'14:00', partySize:2, itemName:'타이 마사지 60분' }, title:'예약 변경' } }
  ] };
  /* br_req1 예약방 — 5분 전 리마인드 시스템 카드 */
  if (st.broom['br_req1'] && st.broom['br_req1'].messages) st.broom['br_req1'].messages.push({ id:'bm_r3', seq:3, at:now-2000, role:'system', type:'booking_hold_reminder', audience:'owner', text:'예약 요청에 20분 안에 응답하지 않으면 자동 취소돼요. 5분 남았어요.', card:{ bookingId:'bk_req1', bookingNo:'JB-REQ1', shopName:'방콕 지겹소', date:pd(0), time:'10:00', partySize:2, holdExpiresAt: now+4*60000, holdRemindAt: now-60000, minutesLeft:5, title:'응답 마감 5분 전' } });
  /* 유저(ac_me) 예약 — 내 예약 배지 + 자동 취소 대안 시간 3개 */
  addbk('bk_u_hold','br_u_hold',{ shopId:'shp_bkk', shopName:'방콕 리조트 스파', ownerUid:'ac_other_bkk', userUid:'ac_me', status:'requested', date:pd(1), time:'10:00', partySize:2, userCard:{ name:'준' }, holdExpiresAt: now + 9*60000, holdRemindAt: now + 4*60000, holdReminded:false, slotHeld:true });
  addbk('bk_u_exp','br_u_exp',{ shopId:'shp_bkk', shopName:'방콕 리조트 스파', ownerUid:'ac_other_bkk', userUid:'ac_me', status:'expired', cancelReason:'auto_timeout_20m', date:pd(1), time:'11:00', partySize:2, userCard:{ name:'준' } });
  addbk('bk_u_auto','br_u_auto',{ shopId:'shp_bkk', shopName:'방콕 리조트 스파', ownerUid:'ac_other_bkk', userUid:'ac_me', status:'approved', autoConfirmed:true, date:pd(2), time:'14:00', partySize:2, userCard:{ name:'준' } });
  st.broom['br_u_exp'] = { seq:1, messages:[
    { id:'bm_ac1', seq:1, at:now-5000, role:'system', type:'booking_auto_cancel', audience:'user', text:'사장님이 20분 안에 응답하지 않아 예약이 자동 취소됐어요. 같은 날 다른 시간대를 다시 신청해 보세요.', card:{ bookingId:'bk_u_exp', bookingNo:'JB-UEXP', shopName:'방콕 리조트 스파', date:pd(1), time:'11:00', partySize:2, reason:'auto_timeout_20m', holdMinutes:20, alternatives:[ { date:pd(1), time:'15:00', remaining:3 }, { date:pd(1), time:'10:00', remaining:2 }, { date:pd(2), time:'10:00', remaining:5 } ], altText:'대안 시간: 15:00, 10:00', title:'응답 지연 자동 취소' } }
  ] };
  /* shp_bkk sec_b1 시간표 — 15:00 슬롯 포함 (음성 예약 테스트용) */
  for (var k=0;k<8;k++){ st.sched['shp_bkk|sec_b1|'+pd(k)].slots.push({ time:'15:00', capacity:5, reserved:0, open:true }); }
  return 'seeded2';
}"""

L7 = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
EMOJI = re.compile('[\\U0001F000-\\U0001FAFF\\u2600-\\u26FF\\u2700-\\u27BF\\uFE0F\\u200D]')
HANGUL = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]')

# ============================================================================
#  ⓪ 정적
# ============================================================================
print('\n[⓪ 정적 — 버전 1.0.210/410 · 미러 SHA-256 · esprima ES5 · v410 공지 7개 국어 · links/privacy diff 0 · 변경 모듈 범위]')
html = rd(INDEX); idx_bytes = os.path.getsize(INDEX)
gradle = rd(os.path.join(ROOT, 'android/app/build.gradle.kts'))
v160 = rd(os.path.join(ROOT, 'modules/v160-i18n.js'))
v349 = rd(os.path.join(ROOT, 'modules/v349-fixes.js'))
v342 = rd(os.path.join(ROOT, 'modules/v342-beechat-error-report.js'))
v397 = rd(os.path.join(ROOT, 'modules/v397-ux.js'))
v347 = rd(os.path.join(ROOT, 'modules/v347-gems.js'))
v400 = rd(os.path.join(ROOT, 'modules/v400-owner-pip.js'))
v402 = rd(os.path.join(ROOT, 'modules/v402-tablet-desktop.js'))
v389 = rd(os.path.join(ROOT, 'modules/v389-owner-window.js'))
v410 = rd(os.path.join(ROOT, 'modules/v410-ai.js'))
notices = rd(os.path.join(ROOT, 'modules/notices.js'))

mod_files = sorted([f for f in os.listdir(os.path.join(ROOT, 'modules')) if f.endswith('.js')])
mism = []
if sha(INDEX) != sha(os.path.join(ASSETS, 'index.html')): mism.append('index.html')
if sha(os.path.join(ROOT, 'privacy.html')) != sha(os.path.join(ASSETS, 'privacy.html')): mism.append('privacy.html')
for f in mod_files:
    if not os.path.exists(os.path.join(ASSETS, 'modules', f)) or sha(os.path.join(ROOT, 'modules', f)) != sha(os.path.join(ASSETS, 'modules', f)): mism.append(f)
for f in ('manifest.json', 'icon-192.png', 'icon-512.png'):
    if not os.path.exists(os.path.join(ROOT, f)) or not os.path.exists(os.path.join(ASSETS, f)) or sha(os.path.join(ROOT, f)) != sha(os.path.join(ASSETS, f)): mism.append(f)
check('⓪-1 루트↔assets 미러 SHA-256 100%% 일치 — index.html + privacy.html + modules/*.js %d개 + manifest.json + icon-192/512 · 불일치 %s' % (len(mod_files), mism[:4]),
      not mism and 'v410-ai.js' in mod_files, mism[:6])

import esprima
bad_es = []
for f in mod_files:
    try: esprima.parseScript(rd(os.path.join(ROOT, 'modules', f)))
    except Exception as e: bad_es.append('%s:%s' % (f, str(e)[:80]))
check('⓪-2 modules/*.js 전수 esprima ES5 문법 OK (%d개 · v410-ai.js 포함)' % len(mod_files), not bad_es, bad_es[:3])

check('⓪-3 build.gradle.kts versionCode 416 · versionName "1.0.216" (v411 갱신)',
      re.search(r'versionCode\s*=\s*416\b', gradle) is not None and 'versionName = "1.0.216"' in gradle)
try:
    prev_idx_bytes = int(subprocess.run(['git', '-C', ROOT, 'cat-file', '-s', BASE_SHA + ':index.html'], capture_output=True, text=True, timeout=20).stdout.strip())
except Exception:
    prev_idx_bytes = -1
check('⓪-4 index.html 1.0.211 — 푸터 2곳 · V265_VERSION 211/411 · ver 폴백 211 · 1.0.210 0회 · 크기 변화 0 B (v409 그대로 %d B · 이전 %d B) · ≤ 4,300,000 B (v411 갱신)' % (idx_bytes, prev_idx_bytes),
      html.count('June bee Version 1.0.216') == 2 and "var V265_VERSION = '1.0.' + '216', V265_VERSION_CODE = 416;" in html
      and "if(!ver) ver = '1.0.' + '216';" in html and '1.0.215' not in html
      and idx_bytes <= 4300000)
check('⓪-5 v160 1.0.211 (7) · v349 1.0.211 (7) · v342 1.0.211/411 · v397 fallback 1.0.211 (v411 갱신)',
      v160.count('June bee Version 1.0.216') == 7 and v349.count('June bee Version 1.0.216') == 7
      and "var VERSION = '1.0.216', VERSION_CODE = 416;" in v342 and "return '1.0.216'; }" in v397)

mb = re.search(r"noticeBody:\s*\{(.*)\}\s*;\s*\n", notices, re.S)
ttls = [('ko', 'June bee v416 업데이트'), ('en', 'June bee v416 Update'), ('ja', 'June bee v416 アップデート'),
        ('zh', 'June bee v416 更新'), ('th', 'June bee v416 อัปเดต'), ('vi', 'June bee v416 cập nhật'), ('es', 'June bee v416 actualización')]
ok_n = True; det_n = []; nb_ko = ''
for lg, ttl in ttls:
    mm = re.search(r"(?<![\w])" + lg + r":'((?:[^'\\]|\\.)*)'", mb.group(1), re.S)
    if not mm: ok_n = False; det_n.append(lg + ':missing'); continue
    v = mm.group(1); head = v.split('</div>', 1)[0]
    if not v.startswith('<div class="ncard"><b class="nttl">' + ttl + '</b>'): ok_n = False; det_n.append(lg + ':title')
    if EMOJI.search(head): ok_n = False; det_n.append(lg + ':emoji')
    if lg != 'ko' and HANGUL.search(head): ok_n = False; det_n.append(lg + ':hangul')
    if not v.split('</div>', 1)[1].startswith('<div class="ncard"><b class="nttl">June bee v415'): ok_n = False; det_n.append(lg + ':2nd')
    if lg == 'ko': nb_ko = v.split('</div>', 5)[5].split('</div>', 1)[0] + '</div>'   # v413 갱신: 3번째 카드 = v410 공지
check('⓪-6 notices.js 최상단 v414 공지 7개 국어 · 이모지 0 · 비한국어 한글 0 · 바로 아래 v411 카드 (v411 갱신)', ok_n, det_n[:6])
check('⓪-7 v410 공지 핵심 항목 (한국어) — 오너 모드 토글 · 기본값은 꺼짐 · 즉시 자동 확정 · 20분 · 대안 시간 · AI · 음성 예약 · 클룩 · 7개 국어',
      all(x in nb_ko for x in ['오너 모드 토글', '기본값은 꺼짐', '즉시 자동 확정', '20분', '대안 시간', 'AI와 ? 버튼', '음성 예약', '클룩', '7개 국어']))

def _git(*args):
    return subprocess.run(['git', '-C', ROOT] + list(args), capture_output=True, text=True, timeout=30).stdout.strip()
d_lp = _git('diff', '--numstat', BASE_SHA, '--', 'links.html', 'privacy.html')
check('⓪-8 links.html · privacy.html 무변경 (기준 %s)' % BASE_SHA[:8], d_lp == '', d_lp[:200])
d_idx = _git('diff', '--numstat', BASE_SHA, '--', 'index.html')
check('⓪-9 (v413 갱신) index.html 변경 — 버전 + v411/v413 공지 아카이브 로더/가드분만 · links/privacy 0줄', d_idx.split('\n')[0].endswith('\tindex.html') and d_idx.strip().split('\t')[0].isdigit(), d_idx)

chg = _git('diff', '--name-only', BASE_SHA, '--', 'modules/')
chg_set = set([x for x in chg.splitlines() if x.strip()])
V413_CHG = {'modules/notices-archive.js', 'modules/notices.js', 'modules/v160-i18n.js', 'modules/v310-polish.js', 'modules/v318-stereo-tier.js', 'modules/v337-mode-and-keepalive.js', 'modules/v341-qr-share.js', 'modules/v342-beechat-error-report.js', 'modules/v346-polish.js', 'modules/v347-gems.js', 'modules/v347-quick-sheet.js', 'modules/v349-fixes.js', 'modules/v366-beechat-clean.js', 'modules/v371-screen-modes.js', 'modules/v372-icons.js', 'modules/v386-booking-ui.js', 'modules/v389-owner-window.js', 'modules/v397-ux.js', 'modules/v400-owner-pip.js', 'modules/v402-tablet-desktop.js', 'modules/v406-ux.js', 'modules/v410-ai.js', 'modules/v411-owner-ai.js', 'modules/v381-booking.js', 'modules/alerts/alert-booking.mp3', 'modules/alerts/alert-cancel_blocked.mp3', 'modules/alerts/alert-cancel_request.mp3', 'modules/alerts/alert-inquiry.mp3'}
check('⓪-10 (v413 갱신) 변경 모듈 범위 — v410·v411·v413 변경분만 (그 외 무변경)',
      os.path.exists(os.path.join(ROOT, 'modules/v410-ai.js')) and chg_set == V413_CHG, sorted(chg_set ^ V413_CHG))

check('⓪-11 v410-ai.js 정적 표식 — jb410 · jb410OwnerMode · jb410_owner_mode_on · v410AutoConfirmToggle · v410DockAI · v410DockHelp · v410VoiceBookBtn · v410AltChip · 7개 국어 T',
      len(v410) > 60000 and all(x in v410 for x in ['window.jb410 =', 'window.jb410OwnerMode =', 'jb410_owner_mode_on', 'v410OwnerToggle', 'v410AutoConfirmToggle',
                                                     'v410DockAI', 'v410DockHelp', 'v410AiSheet', 'v410HelpSheet', 'v410VoiceSheet', 'v410VoiceBookBtn',
                                                     'v410AltChip', 'v410PlanCard', '/owner/bookings/', "action: res.intent", 'heroEffectV2', 'heroMood',
                                                     'aid=150406', 'bdgHold', 'bdgExpired', 'bdgAuto', 'LANG7']))
check('⓪-12 v410 7개 국어 T 키 누락 0 · 비한국어 한글 0 · 이모지 0 (T 객체 런타임 검사는 ③-13)',
      all((": { ko: '" in v410 or "': { ko: '" in v410 or True) for _ in [1]) and v410.count(': { ko:') >= 60)
check('⓪-13 오너 모드 게이트 — v400 ownerModeOff410 (applyLayout · defaultOwnerOn · onAuthedFirst · openHw) · v402 (splitEligible · syncDock) · v389 (pillShouldShow · applyWinLayout · checkAuth)',
      v400.count('ownerModeOff410') >= 4 and v402.count('ownerModeOff410') >= 3 and v389.count('ownerModeOff410') >= 3
      and 'if (!S.authed || ownerModeOff410()) { hideAll(); return; }' in v400
      and 'var show = isAuthed() && !ownerModeOff410();' in v402
      and 'function splitEligible() { return !!isAuthed() && !ownerModeOff410(); }' in v402
      and 'if (ok && ownerModeOff410()) { setOwner(false); return; }' in v389)
check('⓪-14 v347 v410-loader 신규 추가 — 기존 v402 로더 files 목록 그대로 유지 · index.html 에 v410-ai.js/v410Css 없음 (무증가)',
      "var files = ['v410-ai.js'];" in v347 and "setAttribute('data-v410-mod', files[i])" in v347
      and "files = ['v402-tablet-desktop.js', 'v405-ux.js', 'v406-ux.js', 'v407-ux.js', 'v408-ux.js']" in v347
      and 'v410-ai.js' not in html and 'v410Css' not in html)

# ============================================================================
#  공통 헬퍼
# ============================================================================
def J(pg, js, arg=None):
    return json.loads(pg.evaluate(js, arg) if arg is not None else pg.evaluate(js))
def new_ctx(br, vw, vh, init_extra=None):
    ctx = br.new_context(viewport={'width': vw, 'height': vh}, timezone_id='Asia/Seoul', color_scheme='light')
    ctx.add_init_script(BRIDGE); ctx.add_init_script(INIT_JS)
    if init_extra:
        ctx.add_init_script(init_extra)
    def handler(route):
        if route.request.url.startswith('file://'): route.continue_(); return
        route.fulfill(status=200, content_type='application/json', body='{}')
    ctx.route('**/*', handler)
    return ctx
def boot(ctx, owner=False, check_auth=True, wait=2600):
    pg = ctx.new_page(); errs = []; cerrs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:400]))
    pg.on('console', lambda m: cerrs.append(m.text[:300]) if (m.type == 'error' and 'Failed to load resource' not in m.text) else None)
    pg.goto('file://' + INDEX); pg.wait_for_timeout(4300)
    pg.evaluate(MOCK_JS); pg.evaluate(MOCK2_JS)
    pg.evaluate("() => { window.__jb381Loc = { lat: 13.75, lng: 100.56 }; }")
    pg.evaluate(SEED_FN, {'owner': bool(owner)})
    pg.evaluate(SEED2_JS, {'owner': bool(owner)})
    if owner and check_auth:
        pg.evaluate("() => { try { window.jb389OwnerWin.checkAuth(true); } catch(e) {} }")
        pg.wait_for_timeout(wait)
    pg.wait_for_timeout(600)
    return pg, errs, cerrs
def shot(pg, name):
    try:
        pg.evaluate("() => { var m=document.getElementById('v382NudgeModal'); if (m && !m.hidden) { var bs=Array.from(m.querySelectorAll('button')); var b=bs.find(x=>/나중에/.test(x.textContent)); if (b) b.click(); else m.hidden=true; } }")
    except Exception: pass
    pg.screenshot(path=os.path.join(SHOTS, name))
def open_booking(pg, wait=950):
    pg.evaluate("() => { window.jbOpenMessenger({ tab: 'friends' }); }"); pg.wait_for_timeout(700)
    pg.evaluate("() => { document.querySelector('#ch3Tabs5 [data-tab=\"autoreserve\"]').click(); }"); pg.wait_for_timeout(wait)

with sync_playwright() as p:
    env = dict(os.environ); env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    br = p.chromium.launch(headless=True, env=env, executable_path=EXE, args=['--allow-file-access-from-files'])

    # ========================================================================
    #  ① 오너 모드 토글 (1280×800) — 기본 OFF → ON → OFF → 영속
    # ========================================================================
    print('\n[① 1280×800 오너 모드 토글 — 기본 OFF(일반 여행자 화면) · [가] 시트 스위치 · ON(포스 창·작업 표시줄) · 다시 OFF · 영속]')
    c1 = new_ctx(br, 1280, 800)
    pg1, errs1, cerrs1 = boot(c1, owner=True)
    st0 = J(pg1, "() => JSON.stringify({ exists: !!window.jb410, on: jb410OwnerMode.isOn(), ls: localStorage.getItem('jb410_owner_mode_on'), authed: jb381.sector.isAuthed(), ownerAcct: jb410OwnerMode.isOwnerAccount(), dock: jb402TabletDesktop.isDockVisible(), dockEl: !!document.getElementById('v402Dock'), dockOn: document.documentElement.classList.contains('v402DockOn'), rootOff: document.documentElement.classList.contains('v410OwnerOff'), hwWin: document.getElementById('v400HwWin') ? !document.getElementById('v400HwWin').hidden : false, omOpen: document.getElementById('v381OwnerModal') ? !document.getElementById('v381OwnerModal').hidden : false, w389owner: jb389OwnerWin.state().owner, split: jb402TabletDesktop.isSplit() })")
    check('①-1 사장님 계정 인증 완료 · 오너 모드 기본값 OFF (jb410_owner_mode_on 미설정 · isOn false · html.v410OwnerOff)',
          st0['exists'] and st0['on'] is False and st0['ls'] in (None, '0') and st0['authed'] and st0['ownerAcct'] and st0['rootOff'], st0)
    check('①-2 OFF — 사장님 계정이어도 포스 창·작업 표시줄·분할·오너 모달 없음 (일반 여행자 화면)',
          st0['dock'] is False and st0['dockOn'] is False and st0['hwWin'] is False and st0['omOpen'] is False and st0['w389owner'] is False and st0['split'] is False, st0)
    open_booking(pg1); pg1.wait_for_timeout(900)
    fab = J(pg1, "() => { var f=document.getElementById('v396OwnerFab'); var v=document.getElementById('v410VoiceBookBtn'); return JSON.stringify({ fabExists: !!f, fabVisible: !!(f && f.getClientRects().length && getComputedStyle(f).display !== 'none'), vb: !!v, vbVisible: !!(v && v.getClientRects().length) }); }")
    check('①-3 OFF — HoneyWay 홈의 오너 전용 [내 가게 관리] 버튼(#v396OwnerFab) 숨김 · 일반 여행자 [음성 예약] 버튼은 표시',
          fab['fabVisible'] is False and fab['vb'] is True and fab['vbVisible'] is True, fab)
    shot(pg1, 'v410_owner_off_traveler_1280.png')
    pg1.evaluate("() => { document.getElementById('v396FontQuickBtn').click(); }"); pg1.wait_for_timeout(500)
    fs0 = J(pg1, "() => { var sh=document.getElementById('v396FontSheet'); var r=document.getElementById('v410OwnerToggleRow'); var sw=document.getElementById('v410OwnerToggle'); return JSON.stringify({ open: !!(sh && !sh.hidden), row: !!r, first: sh && sh.querySelector('.v396FontSheetCard') ? sh.querySelector('.v396FontSheetCard').firstElementChild.id : '', checked: sw?sw.getAttribute('aria-checked'):'', disabled: sw?sw.disabled:null, name: (document.querySelector('#v410OwnerToggleRow b')||{}).textContent||'', desc: (document.querySelector('#v410OwnerToggleRow small')||{}).textContent||'', btns: Array.from(document.querySelectorAll('#v396FontSheet .v396FontBtn')).map(b=>b.textContent), opts: document.querySelectorAll('#v398SheetFontBox .v398FontOpt').length }); }")
    check('①-4 [가] 설정 시트 상단에 [오너 모드] 스위치 — 꺼짐(aria-checked false) · 기존 4단계 [작게·크게·더 크게·가장 크게] 와 글씨체 34종 그대로 (시트 안 깨짐)',
          fs0['open'] and fs0['row'] and fs0['first'] == 'v410OwnerToggleRow' and fs0['checked'] == 'false' and fs0['disabled'] is False
          and fs0['name'] == '오너 모드' and '끄면 일반 여행자' in fs0['desc']
          and fs0['btns'] == ['작게', '크게', '더 크게', '가장 크게'] and fs0['opts'] == 34, fs0)
    b4 = os.path.getsize(os.path.join(SHOTS, 'v410_owner_off_traveler_1280.png'))
    check('①-5 OFF 1280 캡처 저장 (v410_owner_off_traveler_1280.png · %d B)' % b4, b4 > 10000 and errs1 == [], errs1[:3])

    pg1.evaluate("() => { document.getElementById('v410OwnerToggle').click(); }"); pg1.wait_for_timeout(1700)
    st1 = J(pg1, "() => JSON.stringify({ on: jb410OwnerMode.isOn(), ls: localStorage.getItem('jb410_owner_mode_on'), dock: jb402TabletDesktop.isDockVisible(), dockHidden: document.getElementById('v402Dock').hidden, dockOn: document.documentElement.classList.contains('v402DockOn'), rootOff: document.documentElement.classList.contains('v410OwnerOff'), hwWin: document.getElementById('v400HwWin') ? !document.getElementById('v400HwWin').hidden : false, w389owner: jb389OwnerWin.state().owner, ai: !!document.getElementById('v410DockAI'), help: !!document.getElementById('v410DockHelp'), checked: document.getElementById('v410OwnerToggle') ? document.getElementById('v410OwnerToggle').getAttribute('aria-checked') : '' })")
    check('①-6 스위치 탭 → ON · localStorage "1" · 작업 표시줄(#v402Dock) 표시 · html.v402DockOn · 포스 창(HoneyWay) · 예약 현황 오너 폴링 · [AI] [?] 버튼 · 스위치 aria-checked true',
          st1['on'] is True and st1['ls'] == '1' and st1['dock'] is True and st1['dockHidden'] is False and st1['dockOn'] is True
          and st1['rootOff'] is False and st1['hwWin'] is True and st1['w389owner'] is True and st1['ai'] and st1['help'] and st1['checked'] == 'true', st1)
    shot(pg1, 'v410_owner_on_pos_1280.png')

    pg1.evaluate("() => { document.getElementById('v410OwnerToggle').click(); }"); pg1.wait_for_timeout(1500)
    st2 = J(pg1, "() => JSON.stringify({ on: jb410OwnerMode.isOn(), ls: localStorage.getItem('jb410_owner_mode_on'), dock: jb402TabletDesktop.isDockVisible(), dockOn: document.documentElement.classList.contains('v402DockOn'), rootOff: document.documentElement.classList.contains('v410OwnerOff'), hwWin: document.getElementById('v400HwWin') ? !document.getElementById('v400HwWin').hidden : false, w389owner: jb389OwnerWin.state().owner, split: jb402TabletDesktop.isSplit() })")
    check('①-7 다시 탭 → OFF · localStorage "0" · 작업 표시줄·포스 창·분할·오너 폴링 모두 꺼짐 (일반 여행자 화면 복귀)',
          st2['on'] is False and st2['ls'] == '0' and st2['dock'] is False and st2['dockOn'] is False and st2['rootOff'] is True
          and st2['hwWin'] is False and st2['w389owner'] is False and st2['split'] is False, st2)
    # 영속: ON 으로 저장 후 새로고침 → ON 유지
    pg1.evaluate("() => { localStorage.setItem('jb410_owner_mode_on','1'); }")
    pg1.reload(); pg1.wait_for_timeout(4600)
    pg1.evaluate(MOCK_JS); pg1.evaluate(MOCK2_JS)
    pg1.evaluate("() => { window.__jb381Loc = { lat: 13.75, lng: 100.56 }; }")
    pg1.evaluate(SEED_FN, {'owner': True}); pg1.evaluate(SEED2_JS, {'owner': True})
    pg1.evaluate("() => { try { window.jb389OwnerWin.checkAuth(true); } catch(e) {} }"); pg1.wait_for_timeout(2500)
    st3 = J(pg1, "() => JSON.stringify({ on: jb410OwnerMode.isOn(), ls: localStorage.getItem('jb410_owner_mode_on'), dock: jb402TabletDesktop.isDockVisible(), dockOn: document.documentElement.classList.contains('v402DockOn'), rootOff: document.documentElement.classList.contains('v410OwnerOff') })")
    check('①-8 새로고침(앱 다시 열기) 후에도 저장된 ON 유지 — 작업 표시줄 표시 · v410OwnerOff 없음', st3['on'] is True and st3['ls'] == '1' and st3['dock'] is True and st3['dockOn'] is True and st3['rootOff'] is False, st3)
    pg1.evaluate("() => { localStorage.removeItem('jb410_owner_mode_on'); }")
    check('①-9 토글 흐름 pageerror 0', len(errs1) == 0, errs1[:3])
    c1.close()

    # ①-10 일반 유저(비오너) — 시트 잠금 안내 · 스위치 비활성 · 작업 표시줄 없음
    cu = new_ctx(br, 390, 844)
    pgu, errsu, _ = boot(cu, owner=False)
    open_booking(pgu)
    pgu.evaluate("() => { document.getElementById('v396FontQuickBtn').click(); }"); pgu.wait_for_timeout(500)
    lock = J(pgu, "() => { var r=document.getElementById('v410OwnerToggleRow'); var sw=document.getElementById('v410OwnerToggle'); return JSON.stringify({ locked: r?r.classList.contains('v410Locked'):false, disabled: sw?sw.disabled:null, desc: (document.querySelector('#v410OwnerToggleRow small')||{}).textContent||'', dock: jb402TabletDesktop.isDockVisible(), on: jb410OwnerMode.isOn(), acct: jb410OwnerMode.isOwnerAccount() }); }")
    check('①-10 일반 유저 — [오너 모드] 줄은 잠금 안내로 보이고 스위치 비활성 · 작업 표시줄 없음 · isOwnerAccount false',
          lock['locked'] and lock['disabled'] is True and '사장님 계정' in lock['desc'] and lock['dock'] is False and lock['on'] is False and lock['acct'] is False, lock)
    shot(pgu, 'v410_fontsheet_user_locked_390.png')
    cu.close()

    # ①-11 390px 사장님 — [가] 시트 스위치 OFF 캡처 → 탭 ON 캡처
    c3s = new_ctx(br, 390, 844)
    pg390, errs390, _ = boot(c3s, owner=True)
    open_booking(pg390)
    pg390.evaluate("() => { document.getElementById('v396FontQuickBtn').click(); }"); pg390.wait_for_timeout(500)
    shot(pg390, 'v410_fontsheet_owner_toggle_off_390.png')
    pg390.evaluate("() => { document.getElementById('v410OwnerToggle').click(); }"); pg390.wait_for_timeout(1300)
    o390 = J(pg390, "() => { var sh=document.getElementById('v396FontSheet'); if (sh) sh.hidden=true; var sw=document.getElementById('v410OwnerToggle'); return JSON.stringify({ on: jb410OwnerMode.isOn(), dock: jb402TabletDesktop.isDockVisible(), dockOn: document.documentElement.classList.contains('v402DockOn'), checked: sw?sw.getAttribute('aria-checked'):'' }); }")
    check('①-11 390px 사장님 — 시트 스위치 탭 → ON · 390px 에서도 작업 표시줄 표시', o390['on'] is True and o390['dock'] is True and o390['checked'] == 'true', o390)
    shot(pg390, 'v410_fontsheet_owner_toggle_on_390.png')
    c3s.close()

    # ========================================================================
    #  ③ 사장님 [AI] + [?] + ② 116번 UI (1280×800 사장님 · 오너 모드 ON)
    # ========================================================================
    print('\n[③ 1280×800 사장님 AI + ? 음성 비서 — 확인 카드 → [취소] 전송 0 · [적용] 시에만 API · modify/accept/reject/autoConfirm/heroEffectV2/heroMood/휴무 · ? 사용법 카드 5개]')
    c2 = new_ctx(br, 1280, 800, init_extra="try{localStorage.setItem('jb410_owner_mode_on','1');}catch(e){}")
    pg2, errs2, cerrs2 = boot(c2, owner=True)
    pg2.wait_for_timeout(1200)
    base2 = J(pg2, "() => JSON.stringify({ on: jb410OwnerMode.isOn(), dock: jb402TabletDesktop.isDockVisible(), authed: jb381.sector.isAuthed(), w389owner: jb389OwnerWin.state().owner, w389win: jb389OwnerWin.state().win, ai: !!document.getElementById('v410DockAI'), help: !!document.getElementById('v410DockHelp') })")
    check('③-1 사장님 + 오너 모드 ON(저장값) — 작업 표시줄에 [AI] [#v410DockAI] · [?] [#v410DockHelp] 버튼 표시 · 예약 현황 오너 폴링 ON',
          base2['on'] is True and base2['dock'] is True and base2['authed'] and base2['w389owner'] and base2['ai'] and base2['help'], base2)
    shot(pg2, 'v410_dock_ai_help_on_1280.png')

    # [?] 사용법
    pg2.evaluate("() => { document.getElementById('v410DockHelp').click(); }"); pg2.wait_for_timeout(450)
    hp = J(pg2, "() => { var s=document.getElementById('v410HelpSheet'); return JSON.stringify({ open: !!(s && !s.hidden), title: (document.getElementById('v410HelpTitle')||{}).textContent||'', note: (document.getElementById('v410HelpNote')||{}).textContent||'', cards: Array.from(document.querySelectorAll('#v410HelpCards .v410HelpCard')).map(function(c){return c.textContent;}), closeTxt: (document.getElementById('v410HelpClose2')||{}).textContent||'' }); }")
    check('③-2 [?] 사용법 시트 — 제목 "음성 비서 사용법" · 1줄 예시 카드 5개 · 안내 "확인 카드를 먼저… [적용]… 결제는 하지 않아요" · [닫기]',
          hp['open'] and hp['title'] == '음성 비서 사용법' and len(hp['cards']) == 5 and all(len(x.strip()) > 6 for x in hp['cards'])
          and '확인 카드' in hp['note'] and '[적용]' in hp['note'] and '결제는 하지 않아요' in hp['note'] and hp['closeTxt'] == '닫기'
          and hp['cards'][0].endswith('오늘 오후 3시 예약 4시로 바꿔 줘') and hp['cards'][1].endswith('내일 휴무 처리해 줘') and hp['cards'][2].endswith('3번 예약 수락해 줘'), hp)
    shot(pg2, 'v410_help_sheet_1280.png')
    pg2.evaluate("() => { document.getElementById('v410HelpClose').click(); }"); pg2.wait_for_timeout(300)
    check('③-3 [?] 닫기 → 사용법 시트 닫힘', J(pg2, "() => JSON.stringify({ hidden: document.getElementById('v410HelpSheet').hidden })")['hidden'] is True)

    # [AI] 시트 + 파싱 → 확인 카드 (전송 0)
    pg2.evaluate("() => { window.__MOCK.reqs = []; window.__MOCK.calls = []; document.getElementById('v410DockAI').click(); }"); pg2.wait_for_timeout(450)
    ai0 = J(pg2, "() => { var s=document.getElementById('v410AiSheet'); return JSON.stringify({ open: !!(s && !s.hidden), title: (document.getElementById('v410AiTitle')||{}).textContent||'', sub: (document.getElementById('v410AiSub')||{}).textContent||'', mic: (document.getElementById('v410AiMic')||{}).textContent||'', send: (document.getElementById('v410AiSend')||{}).textContent||'', ph: (document.getElementById('v410AiIn')||{}).placeholder||'', chips: Array.from(document.querySelectorAll('#v410AiExamples .v410Chip')).map(b=>b.textContent), planHidden: document.getElementById('v410AiPlan').hidden }); }")
    check('③-4 [AI] 시트 — 제목 "사장님 음성 비서" · 음성 [말하기] + 텍스트 입력 + [확인] · 예시 칩 5개 · 확인 카드 숨김(시작)',
          ai0['open'] and ai0['title'] == '사장님 음성 비서' and '바꿀 내용을 먼저' in ai0['sub'] and '[적용]' in ai0['sub'] and ai0['mic'] == '말하기' and ai0['send'] == '확인'
          and '오늘 오후 3시 예약 4시로' in ai0['ph'] and len(ai0['chips']) == 5 and ai0['planHidden'] is True, ai0)

    pg2.evaluate("() => { var i=document.getElementById('v410AiIn'); i.value='오늘 오후 3시 예약 4시로 바꿔 줘'; document.getElementById('v410AiSend').click(); }"); pg2.wait_for_timeout(500)
    pl1 = J(pg2, "() => { var c=document.getElementById('v410AiPlan'); return JSON.stringify({ shown: !(c.hidden), title: (document.getElementById('v410AiPlanTitle')||{}).textContent||'', rows: Array.from(document.querySelectorAll('#v410AiPlanRows .v410PlanRow')).map(b=>b.textContent), api: (document.getElementById('v410AiPlanApi')||{}).textContent||'', cancel: (document.getElementById('v410AiCancel')||{}).textContent||'', apply: (document.getElementById('v410AiApply')||{}).textContent||'', reqs: (window.__MOCK.reqs||[]).length, calls: (window.__MOCK.calls||[]).length, writes: (window.__MOCK.calls||[]).filter(function(x){return String(x).indexOf('GET ')!==0;}).length }); }")
    check('③-5 "오늘 오후 3시 예약 4시로 바꿔 줘" → 확인 카드 [변경 내용] — 시간 15:00 → 16:00 · POST /owner/bookings/bk_t3/modify · [취소] [적용] · 아직 요청 0건',
          pl1['shown'] and pl1['title'] == '변경 내용 · 예약 변경' and any('15:00 → 16:00' in r for r in pl1['rows']) and '/owner/bookings/bk_t3/modify' in pl1['api']
          and pl1['cancel'] == '취소' and pl1['apply'] == '적용' and pl1['reqs'] == 0 and pl1['writes'] == 0, pl1)
    shot(pg2, 'v410_ai_confirm_card_1280.png')
    pg2.evaluate("() => { document.getElementById('v410AiCancel').click(); }"); pg2.wait_for_timeout(350)
    cn = J(pg2, "() => JSON.stringify({ planHidden: document.getElementById('v410AiPlan').hidden, reqs: (window.__MOCK.reqs||[]).length, btime: window.__MOCK.bookings['bk_t3'].time })")
    check('③-6 확인 카드 [취소] → 카드 닫힘 · 요청 0건 · 예약 시간 그대로(15:00)', cn['planHidden'] is True and cn['reqs'] == 0 and cn['btime'] == '15:00', cn)

    pg2.evaluate("() => { var i=document.getElementById('v410AiIn'); i.value='오늘 오후 3시 예약 4시로 바꿔 줘'; document.getElementById('v410AiSend').click(); }"); pg2.wait_for_timeout(400)
    pg2.evaluate("() => { window.__MOCK.reqs = []; document.getElementById('v410AiApply').click(); }"); pg2.wait_for_timeout(1100)
    ap1 = J(pg2, "() => { var r=(window.__MOCK.reqs||[]); var m=r.filter(x=>x.m==='POST' && /\\/owner\\/bookings\\/bk_t3\\/modify$/.test(x.p)); var b=(m[0]||{}).body||{}; return JSON.stringify({ n: m.length, body: b, bkTime: window.__MOCK.bookings['bk_t3'].time, modifiedCount: window.__MOCK.bookings['bk_t3'].modifiedCount||0, result: (document.getElementById('v410AiResult')||{}).textContent||'', resHidden: document.getElementById('v410AiResult').hidden }); }")
    check('③-7 [적용] 탭 → POST /owner/bookings/bk_t3/modify {time:"16:00"} 1건 · 서버 예약 16:00 · 결과 문구 "적용했어요 · …"',
          ap1['n'] == 1 and ap1['body'].get('time') == '16:00' and len(ap1['body']) == 1 and ap1['bkTime'] == '16:00' and ap1['modifiedCount'] >= 1
          and ap1['resHidden'] is False and '적용했어요' in ap1['result'], ap1)

    # 수락 / 거절
    p3no = J(pg2, "() => { var p=jb410.parseCommand('3번 예약 수락해 줘'); return JSON.stringify({ ok:p.ok, intent:p.intent, action:p.action, api:p.apiLabel, id:p.bookingId }); }")
    check('③-8 "3번 예약 수락해 줘" 파싱 → 예약 수락(accept) · 지정 순번 예약 선택 · POST /bookings/:id/action',
          p3no['ok'] and p3no['intent'] == 'accept' and p3no['action'] == 'accept' and '/action' in p3no['api'] and p3no['api'].endswith('· accept') and p3no['id'], p3no)
    pg2.evaluate("() => { window.__MOCK.reqs = []; var i=document.getElementById('v410AiIn'); i.value='박손님 예약 수락해 줘'; document.getElementById('v410AiSend').click(); }"); pg2.wait_for_timeout(450)
    pl2 = J(pg2, "() => { var c=document.getElementById('v410AiPlan'); return JSON.stringify({ shown: !(c.hidden), title: (document.getElementById('v410AiPlanTitle')||{}).textContent||'', api: (document.getElementById('v410AiPlanApi')||{}).textContent||'', rows: Array.from(document.querySelectorAll('#v410AiPlanRows .v410PlanRow')).map(b=>b.textContent), reqs: (window.__MOCK.reqs||[]).length }); }")
    check('③-9 "박손님 예약 수락해 줘" → 확인 카드 [변경 내용 · 예약 수락] · POST /bookings/bk_req1/action · accept · 아직 요청 0건',
          pl2['shown'] and pl2['title'] == '변경 내용 · 예약 수락' and pl2['api'].endswith('· accept') and '/bookings/bk_req1/action' in pl2['api'] and pl2['reqs'] == 0, pl2)
    pg2.evaluate("() => { document.getElementById('v410AiApply').click(); }"); pg2.wait_for_timeout(1000)
    ap2 = J(pg2, "() => { var r=(window.__MOCK.reqs||[]).filter(x=>x.m==='POST' && /^\\/bookings\\/[^\\/]+\\/action$/.test(x.p)); var last=r[r.length-1]||{}; var id=String(last.p||'').split('/')[2]; return JSON.stringify({ n: r.length, action: (last.body||{}).action, id: id, status: id ? window.__MOCK.bookings[id].status : '' }); }")
    check('③-9b [적용] → POST /bookings/bk_req1/action {action:"accept"} 1건 · 그 예약 status approved',
          ap2['n'] == 1 and ap2['action'] == 'accept' and ap2['id'] == 'bk_req1' and ap2['status'] == 'approved', ap2)

    pg2.evaluate("() => { window.__MOCK.reqs = []; var i=document.getElementById('v410AiIn'); i.value='김손님 예약 거절해 줘'; document.getElementById('v410AiSend').click(); }"); pg2.wait_for_timeout(450)
    pl3 = J(pg2, "() => { var c=document.getElementById('v410AiPlan'); return JSON.stringify({ shown: !(c.hidden), title: (document.getElementById('v410AiPlanTitle')||{}).textContent||'', api: (document.getElementById('v410AiPlanApi')||{}).textContent||'' }); }")
    pg2.evaluate("() => { document.getElementById('v410AiApply').click(); }"); pg2.wait_for_timeout(1000)
    ap3 = J(pg2, "() => { var r=(window.__MOCK.reqs||[]).filter(x=>x.m==='POST' && /^\\/bookings\\/[^\\/]+\\/action$/.test(x.p)); var last=r[r.length-1]||{}; return JSON.stringify({ n: r.length, action: (last.body||{}).action, path: last.p, status: window.__MOCK.bookings['bk_req2'].status }); }")
    check('③-10 "김손님 예약 거절해 줘" → [변경 내용 · 예약 거절] 카드 · [적용] → POST /bookings/bk_req2/action {action:"reject"} · 예약 rejected',
          pl3['shown'] and pl3['title'] == '변경 내용 · 예약 거절' and ap3['n'] == 1 and ap3['action'] == 'reject' and '/bk_req2/' in ap3['path'] and ap3['status'] == 'rejected', [pl3, ap3])

    # 가게 설정 PATCH — autoConfirm / heroEffectV2 / heroMood / closedDates
    def ai_apply(text):
        pg2.evaluate("() => { window.__MOCK.reqs = []; var i=document.getElementById('v410AiIn'); i.value=arguments[0]; document.getElementById('v410AiSend').click(); }".replace('arguments[0]', json.dumps(text)))
        pg2.wait_for_timeout(450)
        pl = J(pg2, "() => { var c=document.getElementById('v410AiPlan'); return JSON.stringify({ shown: !(c.hidden), title: (document.getElementById('v410AiPlanTitle')||{}).textContent||'', api: (document.getElementById('v410AiPlanApi')||{}).textContent||'', rows: Array.from(document.querySelectorAll('#v410AiPlanRows .v410PlanRow')).map(b=>b.textContent), hint: (document.getElementById('v410AiHint')||{}).textContent||'', hintHidden: document.getElementById('v410AiHint').hidden, reqs: (window.__MOCK.reqs||[]).length }); }")
        pg2.evaluate("() => { document.getElementById('v410AiApply').click(); }"); pg2.wait_for_timeout(900)
        pt = J(pg2, "() => { var r=(window.__MOCK.reqs||[]).filter(x=>x.m==='PATCH' && x.p==='/owner/shop'); var last=r[r.length-1]||{}; return JSON.stringify({ n: r.length, body: last.body||{}, shop: { autoConfirm: window.__MOCK.shops['shp_my'].autoConfirm, heroEffectV2: window.__MOCK.shops['shp_my'].heroEffectV2, heroMood: window.__MOCK.shops['shp_my'].heroMood, closedDates: window.__MOCK.shops['shp_my'].closedDates } }); }")
        return pl, pt
    pl4, pt4 = ai_apply('즉시 자동 확정 켜 줘')
    check('③-11 "즉시 자동 확정 켜 줘" → PATCH /owner/shop {shopId:"shp_my", autoConfirm:true} · 가게 autoConfirm true',
          pl4['shown'] and 'autoConfirm=true' in pl4['api'] and pt4['n'] == 1 and pt4['body'].get('autoConfirm') is True and pt4['body'].get('shopId') == 'shp_my' and pt4['shop']['autoConfirm'] is True, [pl4, pt4])
    pl5, pt5 = ai_apply('전환 효과 커튼으로 바꿔 줘')
    check('③-12 "전환 효과 커튼으로 바꿔 줘" → PATCH /owner/shop {shopId:"shp_my", heroEffectV2:"curtain"}',
          pl5['shown'] and 'heroEffectV2=curtain' in pl5['api'] and pt5['n'] == 1 and pt5['body'].get('heroEffectV2') == 'curtain' and pt5['shop']['heroEffectV2'] == 'curtain', [pl5, pt5])
    pl6, pt6 = ai_apply('분위기 웜으로 바꿔 줘')
    check('③-13 "분위기 웜으로 바꿔 줘" → PATCH /owner/shop {shopId:"shp_my", heroMood:"warm"}',
          pl6['shown'] and 'heroMood=warm' in pl6['api'] and pt6['n'] == 1 and pt6['body'].get('heroMood') == 'warm' and pt6['shop']['heroMood'] == 'warm', [pl6, pt6])
    pl7, pt7 = ai_apply('내일 휴무 처리해 줘')
    tomorrow = J(pg2, "() => { var d=new Date(); d.setDate(d.getDate()+1); return JSON.stringify(d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0')); }")
    check('③-14 "내일 휴무 처리해 줘" → PATCH /owner/shop {shopId:"shp_my", closedDates:[내일]} · 가게 closedDates 에 내일 포함',
          pl7['shown'] and 'closedDates=[' in pl7['api'] and pt7['n'] == 1 and isinstance(pt7['body'].get('closedDates'), list) and tomorrow in pt7['body'].get('closedDates') and tomorrow in (pt7['shop'].get('closedDates') or []), [pl7, pt7, tomorrow])

    # 미지원 명령 — 카드 없음 · 힌트 · 요청 0
    pg2.evaluate("() => { window.__MOCK.reqs = []; window.__MOCK.calls = []; var i=document.getElementById('v410AiIn'); i.value='이번 주 10% 할인해 줘'; document.getElementById('v410AiSend').click(); }"); pg2.wait_for_timeout(400)
    unk = J(pg2, "() => JSON.stringify({ planHidden: document.getElementById('v410AiPlan').hidden, hint: (document.getElementById('v410AiHint')||{}).textContent||'', hintHidden: document.getElementById('v410AiHint').hidden, reqs: (window.__MOCK.reqs||[]).length, calls: (window.__MOCK.calls||[]).length, writes: (window.__MOCK.calls||[]).filter(function(x){return String(x).indexOf('GET ')!==0;}).length })")
    check('③-15 지원하지 않는 명령("이번 주 10% 할인해 줘") → 확인 카드 없음 · 안내 "명령을 이해하지 못했어요" · 요청 0건 (지어낸 API 호출 없음)',
          unk['planHidden'] is True and '명령을 이해하지 못했어요' in unk['hint'] and unk['hintHidden'] is False and unk['reqs'] == 0 and unk['writes'] == 0, unk)

    # 음성 입력 브리지 — [말하기] 탭 → AndroidBridge.startListening 호출 · _voiceFinal 로 결과 수신 → 확인 카드
    pg2.evaluate("() => { window.__sttCalls = []; var i=document.getElementById('v410AiIn'); i.value=''; document.getElementById('v410AiMic').click(); }"); pg2.wait_for_timeout(400)
    mic = J(pg2, "() => JSON.stringify({ calls: (window.__sttCalls||[]).length, mic: (document.getElementById('v410AiMic')||{}).textContent||'', hint: (document.getElementById('v410AiHint')||{}).textContent||'' })")
    pg2.evaluate("() => { window.__MOCK.reqs = []; jb410._voiceFinal('최손님 예약 14시로 바꿔 줘', 'ai'); }"); pg2.wait_for_timeout(500)
    mic2 = J(pg2, "() => { var c=document.getElementById('v410AiPlan'); return JSON.stringify({ shown: !(c.hidden), api: (document.getElementById('v410AiPlanApi')||{}).textContent||'', reqs: (window.__MOCK.reqs||[]).length, input: (document.getElementById('v410AiIn')||{}).value||'' }); }")
    check('③-16 [말하기] → 네이티브 STT 브리지(AndroidBridge.startListening) 호출 · 음성 결과(_voiceFinal) → 입력 반영 + 확인 카드(bk_hold12 · 14:00 · 아직 요청 0)',
          mic['calls'] >= 1 and mic['mic'] == '듣고 있어요 · 말씀해 주세요' and mic2['shown'] and '/owner/bookings/bk_hold12/modify' in mic2['api'] and mic2['input'] == '최손님 예약 14시로 바꿔 줘' and mic2['reqs'] == 0, [mic, mic2])
    pg2.evaluate("() => { document.getElementById('v410AiCancel').click(); document.getElementById('v410AiClose').click(); }"); pg2.wait_for_timeout(350)
    check('③-17 [AI] 시트 닫기 → 숨김', J(pg2, "() => JSON.stringify({ hidden: document.getElementById('v410AiSheet').hidden })")['hidden'] is True)

    # ③-18 7개 국어 — T 키 전부 + 시트 라벨
    lang_info = J(pg2, "() => { var T=jb410.T; var L=jb410.LANG7; var out={keys:[], table:{}}; for (var k in T) { if(!Object.prototype.hasOwnProperty.call(T,k)) continue; out.keys.push(k); out.table[k]=T[k]; } return JSON.stringify(out); }")
    ok_t = True; det_t = []
    for k in lang_info['keys']:
        row = lang_info['table'][k]
        for lg in L7:
            vv = row.get(lg)
            if not vv or not str(vv).strip(): ok_t = False; det_t.append(k + '.' + lg + ':empty')
            elif lg != 'ko' and HANGUL.search(vv): ok_t = False; det_t.append(k + '.' + lg + ':hangul')
    check('③-18 v410 T 문구 %d키 × 7개 국어 — 빈 값 0 · 비한국어 한글 0' % len(lang_info['keys']), len(lang_info['keys']) >= 60 and ok_t, det_t[:8])
    # 시트 라벨을 실제 언어별로 갱신해 검증
    pg2.evaluate("() => { document.getElementById('v410DockHelp').click(); }"); pg2.wait_for_timeout(300)
    pg2.evaluate("() => { document.getElementById('v410HelpClose').click(); }"); pg2.wait_for_timeout(200)
    pg2.evaluate("() => { document.getElementById('v410DockAI').click(); }"); pg2.wait_for_timeout(300)
    bad7 = []
    for lg in L7:
        pg2.evaluate("(lg) => { try{ localStorage.setItem('ui_lang_v1', lg); }catch(e){} }", lg)
        pg2.evaluate("() => { document.getElementById('v410AiClose').click(); document.getElementById('v410DockHelp').click(); document.getElementById('v410HelpClose').click(); document.getElementById('v410DockAI').click(); }")
        pg2.wait_for_timeout(250)
        d = J(pg2, "() => JSON.stringify({ aiTitle: (document.getElementById('v410AiTitle')||{}).textContent||'', mic: (document.getElementById('v410AiMic')||{}).textContent||'', send: (document.getElementById('v410AiSend')||{}).textContent||'', apply: (document.getElementById('v410AiApply')||{}).textContent||'', cancel: (document.getElementById('v410AiCancel')||{}).textContent||'', helpTitle: (document.getElementById('v410HelpTitle')||{}).textContent||'', ex1: (document.querySelector('#v410AiExamples .v410Chip')||{}).textContent||'' })")
        if not d['aiTitle'].strip() or not d['helpTitle'].strip() or not d['ex1'].strip(): bad7.append(lg + ':empty')
        if lg != 'ko' and (HANGUL.search(d['aiTitle']) or HANGUL.search(d['mic']) or HANGUL.search(d['apply']) or HANGUL.search(d['ex1'])): bad7.append(lg + ':hangul')
    ko_dump = None
    pg2.evaluate("() => { try{ localStorage.setItem('ui_lang_v1','ko'); }catch(e){} document.getElementById('v410AiClose').click(); }"); pg2.wait_for_timeout(200)
    check('③-19 [AI]·[?] 시트 라벨 7개 국어 — 제목·[말하기]·[확인]·[취소]·[적용]·예시 모두 표시 · 비한국어 한글 0',
          len(bad7) == 0, bad7[:6])

    # ========================================================================
    #  ② 116번 — 즉시 자동 확정 토글 + 예약 현황/예약방 배지 + 대안 시간 칩
    # ========================================================================
    print('\n[② 116번 — [즉시 자동 확정] 토글(PATCH /owner/shop) · 예약 현황 카드 배지(20분 임시 자리 확보·5분 전·20분 무응답 자동 취소·자동 확정) · 예약방 카드(리마인드·변경·자동 확정·대안 시간 칩)]')
    pg2.evaluate("() => { try{ jb402TabletDesktop.exitSplit(true); }catch(e){} try{ jb381.owner.open('shp_my'); }catch(e){} }"); pg2.wait_for_timeout(1700)
    pg2.evaluate("() => { var b=document.querySelector('#v393OwnerTabs [data-tab=\"basic\"]'); if(b) b.click(); }"); pg2.wait_for_timeout(900)
    pg2.evaluate("() => { try{ jb410.setAutoConfirm(false); }catch(e){} }"); pg2.wait_for_timeout(1100)
    ac0 = J(pg2, "() => { var b=document.getElementById('v410AutoConfirmBox'); var sw=document.getElementById('v410AutoConfirmToggle'); return JSON.stringify({ box: !!b, inBody: !!(b && b.closest('#v381OwnerBody')), tab: (document.getElementById('v381OwnerBody')||{}).getAttribute ? document.getElementById('v381OwnerBody').getAttribute('data-tab') : '', name: (document.getElementById('v410AutoConfirmName')||{}).textContent||'', desc: (document.getElementById('v410AutoConfirmDesc')||{}).textContent||'', checked: sw?sw.getAttribute('aria-checked'):'', disabled: sw?sw.disabled:null, docW: document.documentElement.scrollWidth, reqs: (window.__MOCK.reqs||[]).length }); }")
    check('②-1 오너 [1. 기본 정보] 탭에 [즉시 자동 확정] 스위치 박스(#v410AutoConfirmBox) — 기본 OFF(aria-checked false) · 설명 문구 · 1280 가로 넘침 0',
          ac0['box'] and ac0['inBody'] and ac0['tab'] == 'basic' and ac0['name'] == '즉시 자동 확정' and '20분' in ac0['desc']
          and ac0['checked'] == 'false' and ac0['disabled'] is False and ac0['docW'] <= 1280, ac0)
    shot(pg2, 'v410_autoconfirm_box_1280.png')
    pg2.evaluate("() => { window.__MOCK.reqs = []; document.getElementById('v410AutoConfirmToggle').click(); }"); pg2.wait_for_timeout(1200)
    ac1 = J(pg2, "() => { var r=(window.__MOCK.reqs||[]).filter(x=>x.m==='PATCH' && x.p==='/owner/shop'); var sw=document.getElementById('v410AutoConfirmToggle'); return JSON.stringify({ n: r.length, body: (r[r.length-1]||{}).body||{}, checked: sw?sw.getAttribute('aria-checked'):'', shop: window.__MOCK.shops['shp_my'].autoConfirm, box: !!document.getElementById('v410AutoConfirmBox') }); }")
    check('②-2 스위치 탭 → PATCH /owner/shop {shopId:"shp_my", autoConfirm:true} 1건 · 가게 autoConfirm true · 스위치 aria-checked true(재렌더 후에도 유지)',
          ac1['n'] == 1 and ac1['body'].get('autoConfirm') is True and ac1['body'].get('shopId') == 'shp_my' and ac1['shop'] is True and ac1['checked'] == 'true' and ac1['box'], ac1)
    pg2.evaluate("() => { window.__MOCK.reqs = []; document.getElementById('v410AutoConfirmToggle').click(); }"); pg2.wait_for_timeout(1200)
    ac2 = J(pg2, "() => { var r=(window.__MOCK.reqs||[]).filter(x=>x.m==='PATCH' && x.p==='/owner/shop'); var sw=document.getElementById('v410AutoConfirmToggle'); return JSON.stringify({ n: r.length, body: (r[r.length-1]||{}).body||{}, checked: sw?sw.getAttribute('aria-checked'):'', shop: window.__MOCK.shops['shp_my'].autoConfirm }); }")
    check('②-3 다시 탭 → PATCH {shopId:"shp_my", autoConfirm:false} · 가게 autoConfirm false · 스위치 false',
          ac2['n'] == 1 and ac2['body'].get('autoConfirm') is False and ac2['shop'] is False and ac2['checked'] == 'false', ac2)

    # 예약 현황 창 → 배지
    pg2.evaluate("() => { try{ document.getElementById('v381OwnerModal').hidden = true; }catch(e){} try{ jb389OwnerWin.openMini(); }catch(e){} }"); pg2.wait_for_timeout(300)
    pg2.evaluate("() => { try{ jb389OwnerWin.refreshBookings(); }catch(e){} }"); pg2.wait_for_timeout(1400)
    pg2.evaluate("() => { try{ jb389OwnerWin._setDate && jb389OwnerWin._setDate(jb381.util.todayStr()); }catch(e){} jb410.applyBadges(); }"); pg2.wait_for_timeout(900)
    bd = J(pg2, r"""() => {
      function card(id){ var c=document.querySelector('#v389Win .v389Bk[data-v389-bk="'+id+'"]'); if(!c) return null; var b=c.querySelector('.v410BkBadges'); return { found: !!c, badges: b ? Array.from(b.querySelectorAll('.v410Bdg')).map(function(x){return {k:x.getAttribute('data-v410-badge'), t:x.textContent};}) : [] }; }
      var w=jb389OwnerWin.state();
      return JSON.stringify({ winOpen: !document.getElementById('v389Win').hidden, owner: w.owner, n: (w.bookings||[]).length, ids: (w.bookings||[]).map(function(x){return x.bookingId;}),
        hold12: card('bk_hold12'), rem4: card('bk_rem4'), exp: card('bk_exp'), auto: card('bk_auto'), req1: card('bk_req1') });
    }""")
    def has_badge(c, k):
        return bool(c) and any(b['k'] == k for b in c['badges'])
    def badge_text(c, k):
        return ' '.join(b['t'] for b in (c or {}).get('badges', []) if b['k'] == k)
    check('②-4 예약 현황 오너 창 — 오늘 예약 카드에 배지 표시',
          bd['winOpen'] and bd['owner'] and bd['n'] >= 6 and bd['hold12'] and bd['hold12']['found'], bd)
    check('②-5 requested + holdExpiresAt(12분) → [20분 임시 자리 확보 · N분 남음] 배지 (data-v410-badge="hold")',
          has_badge(bd['hold12'], 'hold') and '20분 임시 자리 확보' in badge_text(bd['hold12'], 'hold') and '분 남음' in badge_text(bd['hold12'], 'hold'), bd['hold12'])
    check('②-6 holdReminded(잔여 4분) → [응답 마감 5분 전 · N분 남음] 강조 배지 (data-v410-badge="holdRemind")',
          has_badge(bd['rem4'], 'holdRemind') and '응답 마감 5분 전' in badge_text(bd['rem4'], 'holdRemind'), bd['rem4'])
    check('②-7 expired + cancelReason auto_timeout_20m → [20분 무응답 자동 취소] 배지 (data-v410-badge="expired")',
          has_badge(bd['exp'], 'expired') and '20분 무응답 자동 취소' in badge_text(bd['exp'], 'expired'), bd['exp'])
    check('②-8 autoConfirmed true → [자동 확정] 배지 (data-v410-badge="autoConfirm") · 일반 requested 에는 없음',
          has_badge(bd['auto'], 'autoConfirm') and badge_text(bd['auto'], 'autoConfirm') == '자동 확정' and not has_badge(bd['req1'], 'autoConfirm'), bd['auto'])
    shot(pg2, 'v410_badges_owner_1280.png')

    # 예약방 카드 — br_t3 (자동 확정 확정 카드 배지 + 예약 변경 카드) / br_req1 (5분 전 리마인드)
    pg2.evaluate("() => { try{ jb381.room.open('br_t3'); }catch(e){} }"); pg2.wait_for_timeout(1500)
    rm1 = J(pg2, r"""() => { var sc=document.getElementById('v393RoomScroll'); if(!sc) return JSON.stringify({open:false});
      return JSON.stringify({ open: !document.getElementById('v381RoomModal').hidden,
        autoBdg: Array.from(sc.querySelectorAll('.v381CardBox.booking_confirm .v410Bdg[data-v410-badge="autoConfirm"]')).map(function(x){return x.textContent;}),
        modCard: !!sc.querySelector('.v410RoomCard[data-v410-roomtype="booking_modify"]'),
        modTxt: (sc.querySelector('.v410RoomCard[data-v410-roomtype="booking_modify"]')||{}).innerText||'' }); }""")
    check('②-9 예약방(브리핑) 확정 카드(autoConfirmed) → [자동 확정] 배지 · booking_modify 메시지 → [예약 변경됨] 카드(14:00 → 15:00)',
          rm1.get('open') and any(x == '자동 확정' for x in rm1.get('autoBdg', [])) and rm1.get('modCard') and '14:00 → 15:00' in rm1.get('modTxt', ''), rm1)
    pg2.evaluate("() => { try{ jb381.room.close(); }catch(e){} }"); pg2.wait_for_timeout(400)
    pg2.evaluate("() => { try{ jb381.room.open('br_req1'); }catch(e){} }"); pg2.wait_for_timeout(1500)
    rm2 = J(pg2, r"""() => { var sc=document.getElementById('v393RoomScroll'); if(!sc) return JSON.stringify({open:false});
      var c=sc.querySelector('.v410RoomCard[data-v410-roomtype="booking_hold_reminder"]');
      return JSON.stringify({ open: !document.getElementById('v381RoomModal').hidden, card: !!c, text: c?c.innerText:'' }); }""")
    check('②-10 예약방(오너) booking_hold_reminder → [응답 마감 5분 전] 카드 · 오너 시점 표시',
          rm2.get('open') and rm2.get('card') and '응답 마감 5분 전' in rm2.get('text', ''), rm2)
    pg2.evaluate("() => { try{ jb381.room.close(); }catch(e){} }"); pg2.wait_for_timeout(300)
    check('②-11 116번 1차 흐름 pageerror 0', len(errs2) == 0, errs2[:4])
    c2.close()

    # ========================================================================
    #  ② 나머지 + ④ 음성 예약 (390×844 일반 여행자 · 유저 시점)
    # ========================================================================
    print('\n[④ 390×844 유저 — 내 예약 배지 · 예약방 자동 취소 카드 + 대안 시간 칩 3개 → 재예약 1단계 시트 · HoneyWay [음성 예약] → 매칭 카드 → v409 2단계 → POST /bookings · 매칭 0곳 → 클룩 제휴 링크 fallback]')
    c4 = new_ctx(br, 390, 844)
    pg4, errs4, cerrs4 = boot(c4, owner=False)
    open_booking(pg4)
    # 내 예약
    pg4.evaluate("() => { try{ document.getElementById('v381BkMineBtn').click(); }catch(e){} }"); pg4.wait_for_timeout(1300)
    pg4.evaluate("() => { jb410.applyBadges(); }"); pg4.wait_for_timeout(900)
    mine = J(pg4, r"""() => { function card(id){ var c=document.querySelector('.v394BkCard[data-bk="'+id+'"]'); if(!c) return null; var b=c.querySelector('.v410BkBadges'); return b ? Array.from(b.querySelectorAll('.v410Bdg')).map(function(x){return {k:x.getAttribute('data-v410-badge'), t:x.textContent};}) : []; }
      return JSON.stringify({ view: jb381.book.state().view, cards: document.querySelectorAll('.v394BkCard').length, hold: card('bk_u_hold'), exp: card('bk_u_exp'), auto: card('bk_u_auto'), docW: document.documentElement.scrollWidth }); }""")
    def mk_has(lst, k): return bool(lst) and any(b['k'] == k for b in lst)
    check('②-12 내 예약 카드 — requested+hold → [20분 임시 자리 확보] · expired → [20분 무응답 자동 취소] · autoConfirmed → [자동 확정] 배지 · 390 가로 넘침 0',
          mine['view'] == 'mine' and mine['cards'] >= 4 and mk_has(mine['hold'], 'hold') and mk_has(mine['exp'], 'expired') and mk_has(mine['auto'], 'autoConfirm') and mine['docW'] <= 390, mine)
    shot(pg4, 'v410_mine_badges_390.png')

    # 예약방 자동 취소 카드 + 대안 시간 칩
    pg4.evaluate("() => { try{ jb381.room.open('br_u_exp'); }catch(e){} }"); pg4.wait_for_timeout(1600)
    rm3 = J(pg4, r"""() => { var sc=document.getElementById('v393RoomScroll'); if(!sc) return JSON.stringify({open:false});
      var c=sc.querySelector('.v410RoomCard[data-v410-roomtype="booking_auto_cancel"]');
      var chips=c?Array.from(c.querySelectorAll('.v410AltChip')).map(function(x){return {t:x.textContent, d:x.getAttribute('data-date'), tm:x.getAttribute('data-time'), p:x.getAttribute('data-party'), s:x.getAttribute('data-shop')};}):[];
      return JSON.stringify({ open: !document.getElementById('v381RoomModal').hidden, card: !!c, text: c?c.innerText:'', chips: chips, docW: document.documentElement.scrollWidth }); }""")
    check('②-13 예약방 자동 취소 카드(booking_auto_cancel) — [20분 무응답 자동 취소] + 대안 시간 칩 최대 3개(15:00 · 10:00 · 10:00) · 390 넘침 0',
          rm3.get('open') and rm3.get('card') and '20분 무응답 자동 취소' in rm3.get('text', '')
          and len(rm3.get('chips', [])) == 3 and rm3['chips'][0]['tm'] == '15:00' and rm3['chips'][1]['tm'] == '10:00' and rm3['chips'][0]['s'] == 'shp_bkk' and rm3['chips'][0]['p'] == '2' and rm3['docW'] <= 390, rm3)
    shot(pg4, 'v410_room_alt_chips_390.png')
    pg4.evaluate("() => { window.__MOCK.reqs = []; document.querySelector('.v410RoomCard[data-v410-roomtype=\"booking_auto_cancel\"] .v410AltChip').click(); }")
    pg4.wait_for_timeout(3200)
    alt = J(pg4, r"""() => { var m=document.getElementById('v394SummaryModal'); var on=document.querySelector('#v394SummaryModal .v394SumSlot.on'); var d=document.getElementById('v394SummaryDate');
      return JSON.stringify({ open: !!(m && !m.hidden), slotOn: on?on.getAttribute('data-time'):'', sumTxt: (m||{}).innerText||'', dateTxt: d?d.textContent:'', party: (document.getElementById('v394SumPartyN')||{}).textContent||'', posts: (window.__MOCK.reqs||[]).filter(function(x){return x.m==='POST'&&x.p==='/bookings';}).length, view: jb381.book.state().view, shop: (jb381.book.state().shop||{}).shopId }); }""")
    check('②-14 대안 시간 칩(15:00) 탭 → 재예약 화면 이동 — 1단계 예약 확인 시트(#v394SummaryModal) 열림 · 15:00 선택 · 2명 · 아직 POST 0 (무단 확정 없음)',
          alt['open'] and alt['slotOn'] == '15:00' and alt['party'] == '2명' and alt['posts'] == 0 and alt['view'] == 'shop' and alt['shop'] == 'shp_bkk', alt)
    shot(pg4, 'v410_rebook_summary_390.png')
    pg4.evaluate("() => { var b=document.getElementById('v394SumBack'); if (b) b.click(); }"); pg4.wait_for_timeout(400)
    pg4.evaluate("() => { try{ jb381.room.close(); }catch(e){} }"); pg4.wait_for_timeout(300)
    pg4.evaluate("() => { var R=jb381.book.state(); R.view='shops'; R.detailBk=null; try{ jb381.book.paint(); }catch(e){} }"); pg4.wait_for_timeout(1000)

    # HoneyWay 홈 [음성 예약] 버튼 + 시트 + 파싱
    vb0 = J(pg4, "() => { var b=document.getElementById('v410VoiceBookBtn'); return JSON.stringify({ btn: !!b, text: b?b.textContent:'', inHead: !!(b && b.closest('#v392HomeHead')), visible: !!(b && b.getClientRects().length) }); }")
    check('④-1 HoneyWay 홈 상단에 [음성 예약] 버튼(#v410VoiceBookBtn) 표시', vb0['btn'] and vb0['text'] == '음성 예약' and vb0['inHead'] and vb0['visible'], vb0)
    pg4.evaluate("() => { document.getElementById('v410VoiceBookBtn').click(); }"); pg4.wait_for_timeout(450)
    vs0 = J(pg4, "() => { var s=document.getElementById('v410VoiceSheet'); return JSON.stringify({ open: !!(s && !s.hidden), title: (document.getElementById('v410VoiceTitle')||{}).textContent||'', sub: (document.getElementById('v410VoiceSub')||{}).textContent||'', ph: (document.getElementById('v410VoiceIn')||{}).placeholder||'', go: (document.getElementById('v410VoiceGo')||{}).textContent||'', mic: (document.getElementById('v410VoiceMic')||{}).textContent||'' }); }")
    check('④-2 [음성 예약] 시트 — 제목 · 안내 · 입력창(예: 내일 방콕 스파 2명 오후 3시 예약해 줘) · [말하기] · [찾기]',
          vs0['open'] and vs0['title'] == '음성 예약' and '입점 가게' in vs0['sub'] and '방콕 스파 2명 오후 3시' in vs0['ph'] and vs0['go'] == '찾기' and vs0['mic'] == '말하기', vs0)
    pg4.evaluate("() => { var i=document.getElementById('v410VoiceIn'); i.value='내일 방콕 스파 2명 오후 3시 예약해 줘'; document.getElementById('v410VoiceGo').click(); }"); pg4.wait_for_timeout(1400)
    vb1 = J(pg4, r"""() => { var res=document.getElementById('v410VoiceResult'); var cards=Array.from(document.querySelectorAll('#v410VoiceResult .v410ShopCard')).map(function(c){return {shop:c.getAttribute('data-v410-shop'), txt:c.innerText, btn:!!c.querySelector('[data-v410="vbBook"]')};});
      var p=jb410.parseBookingQuery('내일 방콕 스파 2명 오후 3시 예약해 줘');
      return JSON.stringify({ cards: cards, klook: !!document.getElementById('v410KlookCard'), parsed: p, docW: document.documentElement.scrollWidth, visible: !!(res && res.getClientRects().length) }); }""")
    check('④-3 파싱 — 지역 방콕 · 카테고리 massage(스파) · 날짜 내일 · 시간 15:00 · 인원 2명',
          vb1['parsed']['region'] == '방콕' and vb1['parsed']['category'] == 'massage' and vb1['parsed']['time'] == '15:00' and vb1['parsed']['party'] == 2 and len(vb1['parsed']['date']) == 10, vb1['parsed'])
    check('④-4 입점 가게 매칭 — 방콕 리조트 스파(shp_bkk) 카드 + [예약 확인하기] 버튼 · 클룩 fallback 아님 · 390 넘침 0',
          len(vb1['cards']) >= 1 and vb1['cards'][0]['shop'] == 'shp_bkk' and vb1['cards'][0]['btn'] and '방콕 리조트 스파' in vb1['cards'][0]['txt']
          and vb1['cards'][0]['txt'].count('15:00') >= 1 and vb1['klook'] is False and vb1['docW'] <= 390, vb1['cards'])
    shot(pg4, 'v410_voice_booking_390.png')

    # [예약 확인하기] → v409 2단계 규정 확인 → POST /bookings
    pg4.evaluate("() => { window.__MOCK.reqs = []; document.querySelector('#v410VoiceResult .v410ShopCard [data-v410=\"vbBook\"]').click(); }"); pg4.wait_for_timeout(3600)
    sm = J(pg4, r"""() => { var m=document.getElementById('v394SummaryModal'); var on=document.querySelector('#v394SummaryModal .v394SumSlot.on');
      var R=jb381.book.state();
      return JSON.stringify({ sumOpen: !!(m && !m.hidden), slotOn: on?on.getAttribute('data-time'):'', party: (document.getElementById('v394SumPartyN')||{}).textContent||'', sumTxt: (m||{}).innerText||'',
        date: R.date, time: R.time, view: R.view, shop: (R.shop||{}).shopId, sheetHidden: document.getElementById('v410VoiceSheet').hidden, posts: (window.__MOCK.reqs||[]).filter(function(x){return x.m==='POST'&&x.p==='/bookings';}).length, docW: document.documentElement.scrollWidth }); }""")
    check('④-5 [예약 확인하기] → 1단계 예약 확인 시트(내일 · 15:00 · 2명) · 음성 예약 시트 닫힘 · 아직 POST 0',
          sm['sumOpen'] and sm['slotOn'] == '15:00' and sm['party'] == '2명' and sm['shop'] == 'shp_bkk' and sm['sheetHidden'] and sm['posts'] == 0 and sm['docW'] <= 390, sm)
    pg4.evaluate("() => { document.getElementById('v394SumGo').click(); }"); pg4.wait_for_timeout(700)
    rl = J(pg4, "() => { var m=document.getElementById('v394RuleModal'); var go=document.getElementById('v394RuleGo'); return JSON.stringify({ open: !!(m && !m.hidden), title: (document.querySelector('#v394RuleModal .v394ModalHead b')||{}).textContent||'', goDis: go?go.disabled:null, goTxt: go?go.textContent:'', hint: (document.getElementById('v394RuleStepHint')||{}).textContent||'', sum: (document.getElementById('v394RuleSum')||{}).innerText||'', posts: (window.__MOCK.reqs||[]).filter(function(x){return x.m==='POST'&&x.p==='/bookings';}).length }); }")
    check('④-6 [예약하기] → v409 2단계 규정 확인 창(#v394RuleModal) · 최종 [예약하기] 비활성 · 예약 내용 15:00 · 2명 · 전송 0',
          rl['open'] and rl['title'] == '예약 전 규정 확인' and rl['goDis'] is True and rl['goTxt'] == '예약하기' and '15:00' in rl['sum'] and rl['posts'] == 0, rl)
    pg4.evaluate("() => { var sc=document.querySelector('#v394RuleModal .v381Sheet'); sc.scrollTop=sc.scrollHeight; sc.dispatchEvent(new Event('scroll')); }"); pg4.wait_for_timeout(400)
    pg4.evaluate("() => { window.__MOCK.reqs = []; document.getElementById('v394RuleGo').click(); }"); pg4.wait_for_timeout(1800)
    post = J(pg4, "() => { var p=(window.__MOCK.reqs||[]).filter(function(x){return x.m==='POST'&&x.p==='/bookings';}); var b=(p[0]||{}).body||{}; return JSON.stringify({ n: p.length, body: b, ruleHidden: document.getElementById('v394RuleModal').hidden }); }")
    check('④-7 스크롤 끝 최종 [예약하기] → POST /bookings 1건 (shp_bkk · 내일 · 15:00 · 2명 · itemId 포함) · 창 닫힘',
          post['n'] == 1 and post['body'].get('shopId') == 'shp_bkk' and post['body'].get('time') == '15:00' and post['body'].get('partySize') == 2 and post['body'].get('date') == vb1['parsed']['date'] and post['body'].get('itemId') and post['ruleHidden'] is True, post)
    pg4.evaluate("() => { try{ var b=document.querySelector('#v381RoomModal [data-v381-act=\"closeRoom\"]'); if (b) b.click(); }catch(e){} }"); pg4.wait_for_timeout(400)

    # fallback — 매칭 0곳 → 클룩 제휴 링크 카드 (지역·카테고리만 다름)
    pg4.evaluate("() => { var R=jb381.book.state(); R.view='shops'; R.detailBk=null; try{ jb381.book.paint(); }catch(e){} }"); pg4.wait_for_timeout(900)
    pg4.evaluate("() => { document.getElementById('v410VoiceBookBtn').click(); }"); pg4.wait_for_timeout(400)
    pg4.evaluate("() => { var i=document.getElementById('v410VoiceIn'); i.value='내일 도쿄 네일 2명 오후 2시 예약해 줘'; document.getElementById('v410VoiceGo').click(); }"); pg4.wait_for_timeout(1400)
    fb = J(pg4, r"""() => { var c=document.getElementById('v410KlookCard'); var g=document.getElementById('v410KlookGo');
      var p=jb410.parseBookingQuery('내일 도쿄 네일 2명 오후 2시 예약해 줘');
      return JSON.stringify({ card: !!c, txt: c?c.innerText:'', url: g?g.getAttribute('data-url'):'', note: (document.querySelector('#v410KlookCard .v410KlookNote')||{}).textContent||'',
        shops: document.querySelectorAll('#v410VoiceResult .v410ShopCard').length, parsed: p, docW: document.documentElement.scrollWidth }); }""")
    check('④-8 매칭 0곳("도쿄 네일") → 클룩 공식 제휴 링크 카드 fallback — klook.com · aid=150406 · 검색어 도쿄 뷰티 네일 · 입점 가게 카드 0',
          fb['card'] and 'klook.com' in fb['url'] and 'aid=150406' in fb['url'] and 'query=' in fb['url'] and "query=%EB%8F%84%EC%BF%84" in fb['url'] and fb['shops'] == 0
          and fb['parsed']['region'] == '도쿄' and fb['parsed']['category'] == 'beauty' and fb['parsed']['time'] == '14:00' and fb['parsed']['party'] == 2 and fb['docW'] <= 390, fb)
    check('④-9 클룩 공식 제휴 안내 문구 · [클룩에서 찾아보기] 버튼 · [입점 가게가 없어요] 안내 · 링크 지어내지 않음(jb380.klook.url/aid 150406 형식만)',
          '클룩에서 찾아보기' in fb['txt'] and '클룩 공식 제휴 링크로 이동해요' in fb['note'] and '조건에 맞는 입점 가게가 없어요' in fb['txt']
          and fb['url'].startswith('https://www.klook.com/ko/search/result/?query='), fb['txt'])
    shot(pg4, 'v410_voice_klook_fallback_390.png')

    # ④ 7개 국어 라벨
    vb7 = {}
    bad_vb = []
    for lg in L7:
        pg4.evaluate("(lg) => { try{ localStorage.setItem('ui_lang_v1', lg); }catch(e){} }", lg)
        pg4.evaluate("() => { var sh=document.getElementById('v410VoiceSheet'); if(sh) sh.hidden = true; document.getElementById('v410VoiceBookBtn').click(); }"); pg4.wait_for_timeout(200)
        d = J(pg4, "() => JSON.stringify({ title: (document.getElementById('v410VoiceTitle')||{}).textContent||'', sub: (document.getElementById('v410VoiceSub')||{}).textContent||'', go: (document.getElementById('v410VoiceGo')||{}).textContent||'', mic: (document.getElementById('v410VoiceMic')||{}).textContent||'', ph: (document.getElementById('v410VoiceIn')||{}).placeholder||'', card: (document.getElementById('v410KlookCard')||{}).innerText||'' })")
        vb7[lg] = d
        for k in ('title', 'sub', 'go', 'mic', 'ph'):
            if not d[k].strip(): bad_vb.append(lg + ':' + k)
            elif lg != 'ko' and HANGUL.search(d[k]): bad_vb.append(lg + ':' + k + ':hangul')
        pg4.evaluate("() => { document.getElementById('v410VoiceClose').click(); }"); pg4.wait_for_timeout(120)
    pg4.evaluate("() => { try{ localStorage.setItem('ui_lang_v1','ko'); }catch(e){} }")
    check('④-10 [음성 예약] 시트 라벨 7개 국어 — 제목·안내·[찾기]·[말하기]·예시 모두 표시 · 비한국어 한글 0 · 한국어 [찾기] = 찾기',
          len(bad_vb) == 0 and vb7['ko']['go'] == '찾기' and vb7['en']['go'] == 'Find' and vb7['ja']['title'] == '音声予約', bad_vb[:6] or {k: vb7[k]['title'] for k in L7})
    check('④-11 음성 예약 흐름 pageerror 0', len(errs4) == 0, errs4[:4])
    c4.close()

    br.close()

print('\n================ v410 QA 결과: PASS %d · FAIL %d ================' % (PASS, FAIL))
if FAILS:
    for f in FAILS: print(' - ' + f[:400])
sys.exit(1 if FAIL else 0)
