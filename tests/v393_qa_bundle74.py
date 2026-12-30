#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
June bee v393 QA — 74번 묶음 11건
  1 취소/노쇼 중복 카드 제거
  2 안내 1줄 3버튼 + 국가별 택시 부르기 바텀시트
  3 구글 지도 핀 우선(현재 위치만 뜨던 버그) · 단축 링크 확장 · 주소 폴백
  4 다중 지점 오너 모드 상단 지점 탭 바 + [+] 새 가게
  5 내 가게 상세 하단 균등 2버튼 + 내 가게 관리 시트(1·2·3번 가게) + 예약 현황 창 토글
  6 2색 배지(빨강/파랑) · 0건 숨김
  7 오너 모드 탭 1줄 균등 3버튼(기본 정보·시간표·섹션·품목)
  8 영업 상태 2종(영업 중/휴무) + [이날 휴무] 토글 → 달력 휴무·예약 마감·카드 배지
  9 시간표 시간 입력 10:00 잘림 수정
 10 예약 N석 배지 → 손님 디지털 명함 카드 팝업(1:1 대화방·수락·거절)
 11 예약 1:1 대화방 BeeChat 스타일 + 읽음 숫자 1 + 실제 프로필 · 채팅 탭 목록 통일
Run:  LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v393_qa_bundle74.py
"""
import base64, hashlib, io, json, os, re, subprocess, sys, time
from playwright.sync_api import sync_playwright
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
SHOTS = '/workspace/work/v393-shots'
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
#  ⓪ 정적 — 버전 · 미러 · esprima · 공지 · links.html diff 0 · 표식
# ============================================================================
print('\n[⓪ 버전 · 미러 SHA-256 · esprima ES5 · 공지 v393 · links.html diff 0 · 표식]')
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
V392 = rd(os.path.join(ROOT, 'modules/v392-honeyway.js'))
V393 = rd(os.path.join(ROOT, 'modules/v393-booking.js'))
V347 = rd(os.path.join(ROOT, 'modules/v347-gems.js'))
CH3 = rd(os.path.join(ROOT, 'modules/ch3-messenger.js'))

check('⓪-1 build.gradle.kts versionCode 395 · versionName "1.0.195" (v397 기준 갱신)',
      re.search(r'versionCode\s*=\s*407\b', gradle) is not None and 'versionName = "1.0.207"' in gradle)
check('⓪-2 index.html 1.0.195 — 푸터 2곳 · V265_VERSION 195/395 · ver 폴백 195 · 1.0.192 0회 · ≤ 4,300,000 B (%d B)' % idx_bytes,
      html.count('June bee Version 1.0.207') == 2 and "var V265_VERSION = '1.0.' + '207', V265_VERSION_CODE = 407;" in html
      and "if(!ver) ver = '1.0.' + '207';" in html and '1.0.192' not in html and idx_bytes <= 4300000)
check('⓪-3 v160 1.0.195 (7) · v349 1.0.195 (7) · v342 1.0.195/395 (v397 기준 갱신)',
      v160.count('June bee Version 1.0.207') == 7 and v349.count('June bee Version 1.0.207') == 7
      and "var VERSION = '1.0.207', VERSION_CODE = 407;" in v342)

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
check('⓪-5 modules/*.js 전수 esprima ES5 문법 OK (%d개 · v393-booking.js 포함)' % len(mod_files), not bad_es and 'v393-booking.js' in mod_files, bad_es[:3])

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
    if lg == 'ko': nb_ko = v.split('</div>', 1)[1]
check('⓪-6 notices.js 최상단 v400 공지 7개 국어 · 이모지 0 · 비한국어 한글 0 · 바로 아래 v399 카드 (v397 기준 갱신)', ok_n, det_n[:5])
check('⓪-7 공지 핵심 항목 (74번 11건 키워드)',
      all(x in nb_ko for x in ['취소·노쇼', '3버튼', '택시 부르기', 'Grab', 'Bolt', 'Xanh SM', '카카오 T', 'GO', '핀', '단축 링크', '지점 탭', '새 가게', '내 가게 관리', '예약 현황 창', '1번 가게', '2번 가게', '3번 가게', '빨강', '파랑', '기본 정보', '시간표', '섹션·품목', '영업 중', '휴무', '이날 휴무', '10:00', '디지털 명함', '1:1 예약 대화방', '수락·거절', 'BeeChat', '읽음 숫자 1']))
try:
    d_links = subprocess.run(['git', '-C', ROOT, 'diff', '--numstat', BASE_SHA, '--', 'links.html'], capture_output=True, text=True, timeout=20).stdout.strip()
except Exception:
    d_links = 'ERR'
check('⓪-8 links.html diff 0줄 (기준 %s)' % BASE_SHA[:8], d_links == '', d_links)
check('⓪-9 v393 모듈 로더 — v347-gems 에 v393-loader · v393-booking.js 로드 · index.html 인라인 코드 0',
      'v393Loader' in V347 and "files = ['v393-booking.js']" in V347 and 'v393-booking.js' not in html and 'v393Css' not in html)
check('⓪-10 정적 — 74번 구현 표식 (v381 · v385 · v386 · v389 · ch3 · v393)',
      all(x in VB for x in ['openTaxiSheet', 'taxiOptionsFor', 'TAXI_BY_COUNTRY', 'googleMapDirUrl', 'v393BranchTabs', 'ownerSwitchShop', 'ownerShopCreate', 'v393ManageSheet', 'v393BizSeg', 'ownerSetDayOff', 'v393DayOff', 'ownerSlotGuests', 'v393GuestCardsModal', 'roomUnreadFor', 'peerProfileNow', 'v393RoomSheet'])
      and all(x in V385 for x in ['expandShortMapLink', 'isShortMapLink', 'shortlink'])
      and all(x in V386B for x in ['v393Guide3', 'taxiSheet', 'v393MineCta', 'manageReserveWin', 'v393CardBizBadge']) and 'v381BkPolicy' not in V386B
      and all(x in V389 for x in ['paintDualBadge', 'v393BPill', 'setShop', 'chatBookingRows', 'v393BkRoomRow', 'noteRoomSeen', 'noteRoomLast', 'v393ChatChip']) and 'main.insertBefore(box' not in V389
      and 'chatRooms.rows' in CH3 and 'v393BkRoomRow' in V389
      and all(x in V393 for x in ['.v393BranchTabs', '.v393OwnerTabs', '.v393BizBadge.open', '.v393DayOffToggle', 'v381SlotTime', '.v393Guide3', '.v393MineCta', '.v393GuestCard', '.v393RoomBubble', '.v393RoomUnread']))

# ============================================================================
#  공통 하네스 (v392 과 동일 · 멀티 지점/예약/채팅 mock 확장)
# ============================================================================
src381 = rd(os.path.join(ROOT, 'tests/v381_qa_real_server_owner_booking.py'))
MOCK_JS = src381.split('MOCK_JS = r"""', 1)[1].split('"""', 1)[0]
MOCK_JS = MOCK_JS.replace("var out = { shopId: s.shopId, name: s.name,",
                          "var out = { shopId: s.shopId, ownerUid: s.ownerUid || '', name: s.name,")
MOCK_JS = MOCK_JS.replace("couponText: s.couponText, status: s.status",
                          "couponText: s.couponText, hours: s.hours || '', promoBenefitText: s.promoBenefitText || '', introBlocks: s.introBlocks || [], promoVideo: s.promoVideo || '', promoVideoLink: s.promoVideoLink || '', promoVideoKind: s.promoVideoKind || '', bizStatus: s.bizStatus || 'open', closedDates: s.closedDates || [], categoryLabel: s.categoryLabel || '', status: s.status")
MOCK_JS = MOCK_JS.replace("tier: s.tier, ratingAvg: 0, ratingCount: 0",
                          "tier: s.tier, ratingAvg: s.ratingAvg || 0, ratingCount: s.ratingCount || 0, reviews: s.reviews || []")
MOCK_JS = MOCK_JS.replace("if (mode === 'owner' || mode === 'detail') out.photos = (s.photos || []).slice(); else out.cover = (s.photos || [])[0] || '';",
                          "out.cover = s.cover || (s.photos || [])[0] || ''; if (mode === 'owner' || mode === 'detail') out.photos = (s.photos || []).slice();")
CH3_STUB = r"""
      if (p === '/ch3/rooms' && method === 'POST') { (window.__MOCK.calls = window.__MOCK.calls || []).push('POST ' + p); return Promise.resolve(J({ ok: true, room: { roomId: 'dm_ch3_x', type: 'dm', name: '사장님', peer: { userId: String(body.userId||''), nickname: '사장님' }, state: 'accepted', seq: 0, messages: [], lastAt: now(), lastMessage: null, unread: 0, members: ['ac_me','x'] } })); }
      if (p === '/ch3/rooms' && method === 'GET') { return Promise.resolve(J({ ok: true, items: [], counts: { requests: 0, unread: 0, rooms: 0 } })); }
      if (/^\/ch3\/rooms\/[^\/]+\/messages$/.test(p)) return Promise.resolve(J({ ok: true, roomId: 'x', room: { seq: 0, messages: [] }, items: [], seq: 0, hasMore: false, roomState: 'accepted' }));
      if (/^\/ch3\/rooms\/[^\/]+\/read$/.test(p)) return Promise.resolve(J({ ok: true, lastReadSeq: 1, unread: 0 }));
      if (p === '/ch3/profile' && method === 'GET') return Promise.resolve(J({ ok: true, profile: { userId: 'ac_me', nickname: '준', country: 'KR' } }));
      if (p === '/ch3/friends' && method === 'GET') return Promise.resolve(J({ ok: true, items: [] }));
      if (p === '/ch3/friends/requests' && method === 'GET') return Promise.resolve(J({ ok: true, items: [] }));
"""
MOCK_JS = MOCK_JS.replace("      return Promise.resolve(J({ ok: false, error: 'not_found' }, 404));\n    } catch (e)",
                          CH3_STUB + "      return Promise.resolve(J({ ok: false, error: 'not_found' }, 404));\n    } catch (e)")

EXTRA_ROUTES = r"""
() => {
  var __of = window.fetch;
  window.fetch = function(url, opt){
    var u=String(url), method=((opt&&opt.method)||'GET').toUpperCase();
    if (/^https:\/\/maps\.app\.goo\.gl\//.test(u)) {
      window.__mapShortCalls = window.__mapShortCalls || []; window.__mapShortCalls.push(u);
      var fin = window.__mapShortResolve || 'https://www.google.com/maps/place/Spa/@13.7563,100.5018,17z';
      return Promise.resolve({ url: fin, text: function(){ return Promise.resolve('<html>' + fin + '</html>'); } });
    }
    var body={}; try{body=JSON.parse((opt&&opt.body)||'{}');}catch(e){}
    var hdr={}; try{ hdr = opt && opt.headers ? opt.headers : {}; }catch(e){}
    var raw=u.replace('https://june-bee-ai.junseongwon544.workers.dev',''); var qi=raw.indexOf('?'); var p=(qi>=0?raw.slice(0,qi):raw).replace(/\/+$/,''); var qs=qi>=0?raw.slice(qi+1):'';
    var st=window.__MOCK; st.reqs = st.reqs || []; st.calls = st.calls || [];
    function J(o,s){return new Response(JSON.stringify(o),{status:s||200,headers:{'Content-Type':'application/json'}});}
    function q(k){ var m2=qs.match(new RegExp('(?:^|&)' + k + '=([^&]*)')); return m2 ? decodeURIComponent(m2[1].replace(/\+/g,' ')) : ''; }
    if (p==='/owner/shop' || p==='/owner/me' || p==='/owner/bookings' || p==='/owner/schedule' || p.indexOf('/booking-rooms/')===0) {
      st.reqs.push({ m:method, p:p, qs:qs, body:body, auth: hdr.Authorization || hdr.authorization || '' });
    }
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
      ['status','bizStatus','closedDates'].forEach(function(k){ if (k in body) s[k] = body[k]; });
      return Promise.resolve(J({ ok:true, id:s.shopId, status:s.status || 'active', bizStatus:s.bizStatus || 'open', closedDates:s.closedDates || [], shop: ownerView(s) }));
    }
    if (p==='/owner/shop' && method==='PUT') {
      var sid = body.shopId; var sp = st.shops[sid]; if (!sp) return Promise.resolve(J({ ok:false, error:'not_found' }, 404));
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
    if (p==='/ch3/rooms' && method==='GET') {
      return Promise.resolve(J({ ok:true, items: JSON.parse(JSON.stringify(st.ch3Rooms || [])), counts:{ requests:0, unread:2, rooms:(st.ch3Rooms||[]).length } }));
    }
    if (p==='/shops' && method==='GET') {
      st.calls.push('GET /shops?' + qs);
    }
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
    return __of(url,opt);
  };
  return 'ok';
}
"""

BRIDGE = r"""
(() => {
  window.__vib=[]; window.__opened=[];
  try{ navigator.vibrate=function(p){ window.__vib.push(p); return true; }; }catch(e){}
  const base = { ping:()=>'ok', isOnline:()=>true, hasMicPermission:()=>true, getAudioRoute:()=>JSON.stringify({route:'SPEAKER'}), isDebugBuild:()=>true, isIgnoringBatteryOptimizations:()=>true, loadAllPrefs:()=>'{}', savePref:()=>true, appToken:()=>'apptok_v393', beechatNotifMode:()=>'sound', beechatNotifSound:()=>'clean', beechatAllNotify:()=>true, beechatGoogleClientId:()=>'', beechatFcmToken:()=>'', beechatPushDrain:()=>'[]', getAudioDiag:()=>'{}', hasNotificationPermission:()=>true, requestNotificationPermission:()=>true, hapticFeedback:()=>{ window.__vib.push('native'); return true; }, openExternal:(u)=>{ window.__opened.push(String(u)); return true; }, openInAppBrowser:(u,t)=>{ window.__opened.push(String(u)); return true; }, openInAppBrowserLang:(u,t,l)=>{ window.__opened.push(String(u)); return true; } };
  window.AndroidBridge = new Proxy(base, { get(t,p){ if(p in t) return t[p]; if(typeof p==='string' && p.startsWith('__')) return undefined; return function(){ return ''; }; } });
  window.AndroidNative = { ok:true, tts:true, sr:true, translate:true, openInAppBrowser:(u)=>{window.__opened.push(String(u));return true;}, openInAppBrowserLang:(u)=>{window.__opened.push(String(u));return true;}, openExternalUrl:(u)=>{window.__opened.push(String(u));return true;} };
  window.__jb375GateBypass = 1;
})();
"""
INIT_JS = ("try{localStorage.setItem('ui_lang_v1','ko');localStorage.setItem('jb_ch3_session','sess_v393_0123456789abcdef');"
           "localStorage.setItem('jb318_tier','premium');localStorage.setItem('jb180_seen_v1','1');localStorage.setItem('jb271_tr_manual_done','1');"
           "localStorage.setItem('jb271_as_manual_done','1');localStorage.setItem('jb271_asst_manual_done','1');localStorage.setItem('jb265_first_seen_v1','1');"
           "localStorage.setItem('jb265_first_notice_v1','1');localStorage.setItem('jb310_coach_done_v1','1');localStorage.setItem('jb310_coach_n_v1','3');"
           "localStorage.setItem('ai_onboard_done_v1','1');localStorage.setItem('jb342_qr_hint_v1','1');localStorage.setItem('jb381_promo_v2','{\"posts\":[]}');"
           "localStorage.setItem('jb382_nudge_done','1');localStorage.setItem('jb389_owner_win_pref_v1', JSON.stringify({closed:false}));}catch(e){}")

SEED_FN = r"""(cfg) => {
  const st = window.__MOCK; const now = Date.now(); const PH = __PH__;
  function pd(n){ var d=new Date(); d.setDate(d.getDate()+n); return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0'); }
  function mk(id, owner, name, cat, region, extra){
    var s = { shopId:id, ownerUid:owner, name:name, category:cat, region:region, city:region, address:region+' 번지', localAddress:'', landmark:region+' 중심', lat:null, lng:null, mapUrl:'', hours:'매일 10:00-22:00', description:region+' 가게', photos:PH.slice(0,3), cover:PH[0], avgReplyMinutes:20, cancelPolicy:'취소 적음', noShowNotice:'노쇼 주의', couponText:'', promoBenefitText:'10% 할인', introBlocks:[], ratingAvg:0, ratingCount:0, reviews:[], sections:[], status:'active', bizStatus:'open', closedDates:[], tier:'pilot_1y', createdAt:now, updatedAt:now };
    if (extra) for (var k in extra) s[k] = extra[k];
    st.shops[id] = s; return s;
  }
  function sec(prefix, name){ return { id:'sec_'+prefix, name:name || '마사지', enabled:true, items:[{ id:'itm_'+prefix+'1', name:'타이 마사지 60분', durationMin:60, price:400, currency:'THB', quoteOnly:false, description:'시원한 타이 마사지' }, { id:'itm_'+prefix+'2', name:'아로마 마사지 90분', durationMin:90, price:600, currency:'THB', quoteOnly:false, description:'' }] }; }
  function bk(id, roomId, o){
    var b = Object.assign({ bookingId:id, bookingNo:'JB-' + id.replace('bk_','').toUpperCase(), shopId:'shp_my', shopName:'방콕 지겹소', ownerUid:'ac_me', userUid:'ac_guest1', sectionId:'sec_my', sectionName:'마사지', itemId:'itm_my1', itemName:'타이 마사지 60분', durationMin:60, unitPrice:400, currency:'THB', totalPrice:800, quoteOnly:false, date:pd(0), time:'10:00', endTime:'11:00', partySize:2, memo:'', userCard:{ name:'박손님' }, status:'requested', roomId:roomId, proposedDate:'', proposedTime:'', proposedNote:'', createdAt:now-90000, updatedAt:now-80000, decidedAt:0, closedAt:0, shopAddress:'방콕 번지', localAddress:'방콕 현지주소', shopMapUrl:'', shopLat:13.7300, shopLng:100.5600, shopLandmark:'방콕 중심' }, o || {});
    st.bookings[id] = b; st.order.unshift(id);
    st.rooms[roomId] = { roomId:roomId, bookingId:id, shopId:b.shopId, shopName:b.shopName, ownerUid:b.ownerUid, userUid:b.userUid, status:b.status, createdAt:b.createdAt, closedAt:b.closedAt || 0 };
    return b;
  }
  st.isOwner = !!(cfg && cfg.owner); st.ownerShops = [];
  mk('shp_bkk','ac_other_bkk','방콕 지겹소','massage','방콕',{ lat:13.7373, lng:100.56, mapUrl:'https://maps.app.goo.gl/abc123', address:'방콕시', localAddress:'88 Sukhumvit Soi 3', photos:PH, cover:PH[0],
      sections:[sec('bkk')], reviews:[{name:'민수',rating:5,text:'정말 시원하고 좋았어요',photos:[PH[0],PH[1],PH[2]]}] });
  mk('shp_short','ac_other_short','수쿰빗 스파','massage','방콕',{ lat:null, lng:null, mapUrl:'https://maps.app.goo.gl/shortXYZ', address:'', localAddress:'123 Sukhumvit Soi 11', photos:[PH[2]], cover:PH[2], sections:[sec('short')] });
  mk('shp_off','ac_other_off','오늘 쉬는 집','massage','방콕',{ lat:13.75, lng:100.57, photos:[PH[3]], cover:PH[3], bizStatus:'open', closedDates:[pd(0)], sections:[sec('off')] });
  mk('shp_other','ac_other2','파타야 누들','food','파타야',{ lat:12.92, lng:100.88, photos:[PH[4]], cover:PH[4], introBlocks:[], sections:[] });
  mk('shp_hotel','ac_other_hotel','방콕 리버 호텔','hotel','방콕',{ lat:13.72, lng:100.51, mapsLocal:'', photos:[PH[1]], cover:PH[1], localAddress:'1 Riverside Bangkok', sections:[sec('hotel')] });
  mk('shp_custom','ac_other_custom','방콕 렌터카','etc','방콕',{ lat:13.74, lng:100.55, photos:[PH[4]], cover:PH[4], categoryLabel:'렌터카', localAddress:'50 Sukhumvit Bangkok', sections:[sec('custom')] });
  if (cfg && cfg.owner) {
    mk('shp_my','ac_me','방콕 지겹소','massage','방콕',{ lat:13.7300, lng:100.5600, photos:PH, cover:PH[0], sections:[sec('my')], reviews:[{name:'손님',rating:5,text:'좋아요',photos:[PH[0],PH[1],PH[2]]}], introBlocks:[{type:'text',text:'내 가게 소개 글입니다.',font:'gothic',size:'md'},{type:'photo',url:PH[1],size:'md',align:'center'}] });
    mk('shp_my2','ac_me','2번 가게','massage','방콕',{ lat:13.7310, lng:100.5610, photos:[PH[1]], cover:PH[1], sections:[sec('my2')] });
    mk('shp_my3','ac_me','3번 가게','massage','방콕',{ lat:13.7320, lng:100.5620, photos:[PH[2]], cover:PH[2], sections:[sec('my3')] });
    st.ownerShops = ['shp_my','shp_my2','shp_my3'];
    st.index = ['shp_my','shp_my2','shp_my3','shp_bkk','shp_short','shp_off','shp_other','shp_hotel','shp_custom'];
  } else {
    st.index = ['shp_bkk','shp_short','shp_off','shp_other','shp_hotel','shp_custom'];
  }
  st.sched = st.sched || {};
  for (var k=0;k<8;k++){
    st.sched['shp_bkk|sec_bkk|'+pd(k)] = { shopId:'shp_bkk', sectionId:'sec_bkk', date:pd(k), slots:[{time:'10:00',capacity:5,reserved:0,open:true}], updatedAt:now };
    st.sched['shp_my2|sec_my2|'+pd(k)] = { shopId:'shp_my2', sectionId:'sec_my2', date:pd(k), slots:[{time:'10:00',capacity:5,reserved:0,open:true}], updatedAt:now };
    st.sched['shp_my3|sec_my3|'+pd(k)] = { shopId:'shp_my3', sectionId:'sec_my3', date:pd(k), slots:[{time:'10:00',capacity:5,reserved:0,open:true}], updatedAt:now };
    st.sched['shp_my|sec_my|'+pd(k)] = { shopId:'shp_my', sectionId:'sec_my', date:pd(k), slots: k===0 ? [{time:'10:00',capacity:5,reserved:1,open:true},{time:'11:00',capacity:5,reserved:2,open:true},{time:'12:00',capacity:5,reserved:0,open:true}] : [{time:'10:00',capacity:5,reserved:0,open:true}], updatedAt:now };
  }
  /* 예약 대화 — 오너 지점: 요청(10:00) · 요청 2명(11:00) · 승인(내일) */
  if (cfg && cfg.owner) {
    bk('bk_req1','br_req1',{ userUid:'ac_guest1', userCard:{ name:'박손님', tagline:'방콕 여행 중', city:'서울', country:'KR', contacts:[{label:'연락', value:'카톡 guest1'}] }, status:'requested', time:'10:00', partySize:2 });
    bk('bk_req2a','br_req2a',{ shopId:'shp_my', shopName:'방콕 지겹소', userUid:'ac_guest_kim', userCard:{ name:'김손님', tagline:'친구와 여행' }, status:'requested', time:'11:00', partySize:2 });
    bk('bk_req2b','br_req2b',{ shopId:'shp_my', shopName:'방콕 지겹소', userUid:'ac_guest_lee', userName:'카드없는손님', userCard:null, status:'requested', time:'11:00', partySize:1 });
    bk('bk_appr','br_appr',{ shopId:'shp_my', shopName:'방콕 지겹소', userUid:'ac_guest2', userCard:{ name:'이승인' }, status:'approved', date:pd(1), time:'10:00', partySize:2 });
    st.broom['br_req1'] = { seq:2, messages:[ {id:'bm_r1',seq:1,at:now-5000,from:'ac_guest1',role:'user',type:'text',text:'안녕하세요 예약 문의드려요'}, {id:'bm_r2',seq:2,at:now-4000,from:'ac_guest1',role:'user',type:'text',text:'2명 가능할까요?'} ] };
    st.broom['br_req2a'] = { seq:5, messages:[ {id:'bm_k1',seq:1,at:now-90000,from:'ac_guest_kim',role:'user',type:'text',text:'11시에 두 명 예약하고 싶어요'}, {id:'bm_k2',seq:2,at:now-80000,from:'ac_me',role:'owner',type:'text',text:'네 확인해 볼게요'}, {id:'bm_k3',seq:3,at:now-70000,from:'ac_guest_kim',role:'user',type:'text',text:'감사합니다'}, {id:'bm_k4',seq:4,at:now-60000,from:'ac_me',role:'owner',type:'text',text:'11시 가능합니다'}, {id:'bm_k5',seq:5,at:now-50000,from:'ac_guest_kim',role:'user',type:'text',text:'좋아요'} ] };
    st.broom['br_req2b'] = { seq:0, messages:[] };
    st.broom['br_appr'] = { seq:1, messages:[ {id:'bm_a1',seq:1,at:now-20000,from:'ac_me',role:'owner',type:'booking_confirm',card:{bookingId:'bk_appr',bookingNo:'JB-APPR',shopName:'방콕 지겹소',sectionName:'마사지',itemName:'타이 마사지 60분',date:pd(1),time:'10:00',partySize:2,totalPrice:800,currency:'THB',addressMain:'방콕 번지'}} ] };
  }
  /* 유저(ac_me)의 방콕 지겹소 예약 1건 — 유저 화면 예약 대화방·목록 검증용 */
  bk('bk_user1','br_user1',{ shopId:'shp_bkk', shopName:'방콕 지겹소', ownerUid:'ac_other_bkk', userUid:'ac_me', userCard:{name:'준'}, status:'approved', time:'14:00', date:pd(0), partySize:2 });
  st.broom['br_user1'] = { seq:5, messages:[
    {id:'bm_u1',seq:1,at:now-50000,from:'ac_other_bkk',role:'owner',type:'booking_confirm',card:{bookingId:'bk_user1',bookingNo:'JB-USER1',shopName:'방콕 지겹소',sectionName:'마사지',itemName:'타이 마사지 60분',date:pd(0),time:'14:00',partySize:2,totalPrice:800,currency:'THB',addressMain:'방콕시'}},
    {id:'bm_u2',seq:2,at:now-40000,from:'ac_other_bkk',role:'owner',type:'text',text:'예약 확정됐어요'},
    {id:'bm_u3',seq:3,at:now-30000,from:'ac_me',role:'user',type:'text',text:'감사합니다'},
    {id:'bm_u4',seq:4,at:now-20000,from:'ac_other_bkk',role:'owner',type:'text',text:'내일 뵙겠습니다'},
    {id:'bm_u5',seq:5,at:now-10000,from:'ac_me',role:'user',type:'text',text:'네 알겠습니다'}
  ] };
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

def shot(pg, name):
    dismiss_nudge(pg)
    pg.screenshot(path=os.path.join(SHOTS, name))

with sync_playwright() as p:
    env = dict(os.environ); env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    br = p.chromium.launch(headless=True, env=env, executable_path=EXE, args=['--allow-file-access-from-files', '--autoplay-policy=no-user-gesture-required'])

    # ========================================================================
    #  ① 390px 유저 — 1 중복 카드 제거 · 2 안내 3버튼+택시 시트 · 3 지도 핀 우선
    # ========================================================================
    print('\n[① 390px 유저 — 74-1 중복 카드 제거 · 74-2 안내 3버튼/택시 · 74-3 지도 핀 우선]')
    c1 = new_ctx(br, 390, 844)
    pg1, errs1 = boot(c1, {'owner': False})
    open_booking(pg1)
    h1 = pg1.evaluate(r"""() => {
      const cards = Array.from(document.querySelectorAll('#v381BkShops .v386Card'));
      const info = {}; for (const c of cards) { const b = c.querySelector('.v393CardBizBadge'); info[c.getAttribute('data-shop')] = b ? { t: b.textContent, cls: b.className, bg: getComputedStyle(b).backgroundColor } : null; }
      const fav = document.querySelector('.v392FavBadge');
      return { badges: info, favHidden: fav ? fav.hidden : null, favDisp: fav ? getComputedStyle(fav).display : '', title: (document.getElementById('v392HomeTitle')||{}).textContent, docW: document.documentElement.scrollWidth };
    }""")
    check('①-1 홈 카드 상단 배지(v399 101번) — 운영 중인 가게는 영업 중 배지 없음(null) · 오늘 휴무일(closedDates=오늘) 가게만 "휴무"(회색) · 관심 배지 0 숨김 유지',
          h1['badges'].get('shp_bkk') is None
          and h1['badges'].get('shp_off') and h1['badges']['shp_off']['t'] == '휴무' and 'closed' in h1['badges']['shp_off']['cls']
          and h1['favHidden'] is True and h1['favDisp'] == 'none' and h1['docW'] <= 390 and h1['title'] == 'HoneyWay', h1)
    shot(pg1, 'v393_home_card_status_390.png')
    pg1.evaluate("() => { document.querySelector('#v381BkShops .v386Card[data-shop=\"shp_bkk\"]').click(); }"); pg1.wait_for_timeout(1700)
    d1 = pg1.evaluate(r"""() => {
      const g = document.getElementById('v393GuideBtns') || document.querySelector('.v386GuideBtns');
      const gb = g ? Array.from(g.querySelectorAll('button')).map(b => { const r=b.getBoundingClientRect(); return { t:b.textContent.trim(), x:Math.round(r.left), y:Math.round(r.top), w:Math.round(r.width), h:Math.round(r.height) }; }) : [];
      const acc = document.getElementById('v386Acc');
      return { gb, gcols: g ? getComputedStyle(g).gridTemplateColumns : '', policy: !!document.getElementById('v381BkPolicy'), accTxt: acc ? acc.textContent : '',
        guideTxt: (document.getElementById('v386SecGuide')||{}).innerText || '', docW: document.documentElement.scrollWidth, cta: !!document.getElementById('v386CtaBar') };
    }""")
    gb = d1['gb']
    check('①-2 안내 버튼 = 1줄 균등 3버튼 [구글 지도·길찾기] [현지어 주소 복사] [택시 부르기] (같은 행 · 같은 너비 · 390px 넘침 0)',
          len(gb) == 3 and [b['t'] for b in gb] == ['구글 지도·길찾기', '현지어 주소 복사', '택시 부르기']
          and len(set(b['y'] for b in gb)) == 1 and len(set(b['w'] for b in gb)) == 1 and len(set(b['h'] for b in gb)) == 1
          and d1['docW'] <= 390 and d1['cta'], d1)
    check('①-3 맨 아래 취소/노쇼 중복 카드(#v381BkPolicy) 제거 · 예약 전 확인사항 아코디언에 취소·노쇼 내용 유지',
          (not d1['policy']) and '예약 전 확인사항' in d1['accTxt'] and '취소 규정 · 취소 제한 없음' in d1['accTxt'] and '취소 적음' in d1['accTxt'] and '노쇼 · 노쇼 주의' in d1['accTxt'], (d1['policy'], d1['accTxt'][:160], d1['guideTxt'][:200]))
    pg1.evaluate("() => { document.getElementById('v386SecGuide').scrollIntoView({block:'start'}); }"); pg1.wait_for_timeout(350)
    shot(pg1, 'v393_detail_guide3_390.png')
    # 택시 바텀시트 (태국)
    pg1.evaluate("() => { document.querySelector('#v393GuideBtns [data-v381-bk=\"taxiSheet\"]').click(); }"); pg1.wait_for_timeout(450)
    tx1 = pg1.evaluate(r"""() => { const sh = document.getElementById('v393TaxiSheet'); const list = document.getElementById('v393TaxiList'); return { open: !!(sh && !sh.hidden), country: list ? list.getAttribute('data-country') : '', opts: Array.from(document.querySelectorAll('#v393TaxiList .v393TaxiOpt')).map(b => ({ p: b.getAttribute('data-provider'), t: b.querySelector('b').textContent, dis: b.disabled })), head: (sh||{}).innerText || '' }; }""")
    check('①-4 [택시 부르기] 탭 → 국가(태국) 바텀시트 #v393TaxiSheet · Grab · Bolt 2개 활성',
          tx1['open'] and tx1['country'] == 'th' and [o['t'] for o in tx1['opts']] == ['Grab', 'Bolt'] and all(not o['dis'] for o in tx1['opts']), tx1)
    shot(pg1, 'v393_taxi_sheet_390.png')
    pg1.evaluate("() => { window.__opened = []; document.querySelector('#v393TaxiList [data-provider=\"grab\"]').click(); }"); pg1.wait_for_timeout(1500)
    tx2 = pg1.evaluate("() => ({ last: window.__v393TaxiLast, opened: window.__opened.slice(), sheetHidden: document.getElementById('v393TaxiSheet').hidden })")
    check('①-5 Grab 탭 → grab:// 딥링크(목적지 좌표·주소) → 1.2초 뒤 웹(https://ride.grab.com/) 폴백 · 시트 닫힘',
          tx2['sheetHidden'] and tx2['last'] and tx2['last']['provider'] == 'grab' and tx2['last']['deep'].startswith('grab://open?screenType=BOOKING')
          and 'dropoffLatitude=13.7373' in tx2['last']['deep'] and 'dropoffLongitude=100.56' in tx2['last']['deep'] and 'dropoffAddress=88%20Sukhumvit%20Soi%203' in tx2['last']['deep']
          and any(x.startswith('grab://') for x in tx2['opened']) and 'https://ride.grab.com/' in tx2['opened'], tx2)
    tx3 = pg1.evaluate(r"""() => { const U = window.jb381.util;
      const c = (s) => U.taxiOptionsFor(s).list.map(x => x[1]);
      return { th: c({city:'방콕'}), vn: c({city:'다낭'}), kr: c({city:'서울'}), jp: c({city:'도쿄'}), etc: c({city:'발리'}), countryFirst: c({country:'VN', city:'방콕'}), countryJp: c({country:'JP', city:'방콕'}),
        uber: U.taxiLinksFor('uber', {lat:13.7,lng:100.5,name:'Spa'}), uberAddr: U.taxiLinksFor('uber', {address:'123 Sukhumvit', name:'Spa'}), kakao: U.taxiLinksFor('kakaot', {lat:37.5,lng:127.0,name:'서울샵'}), xanh: U.taxiLinksFor('xanhsm', {lat:16.0,lng:108.2}), go: U.taxiLinksFor('go', {lat:35.6,lng:139.7}), bolt: U.taxiLinksFor('bolt', {lat:13.7,lng:100.5,address:'방콕 주소'}) }; }""")
    check('①-6 국가별 택시 목록 — 태국 Grab·Bolt / 베트남 Grab·Xanh SM / 한국 카카오 T·Uber / 일본 GO·Uber / 기타 Uber · country 필드 우선',
          tx3['th'] == ['Grab', 'Bolt'] and tx3['vn'] == ['Grab', 'Xanh SM'] and tx3['kr'] == ['카카오 T', 'Uber'] and tx3['jp'] == ['GO', 'Uber'] and tx3['etc'] == ['Uber']
          and tx3['countryFirst'] == ['Grab', 'Xanh SM'] and tx3['countryJp'] == ['GO', 'Uber'], tx3)
    check('①-7 택시 링크 형식 — Uber 좌표(m.uber.com/ul … dropoff[latitude])·주소 폴백 · 카카오 T kakaot:// · Xanh SM / GO 공식 웹 · Bolt 좌표',
          tx3['uber']['web'].startswith('https://m.uber.com/ul/?action=setPickup&pickup=my_location') and 'dropoff[latitude]=13.7' in tx3['uber']['web'] and 'dropoff[longitude]=100.5' in tx3['uber']['web'] and 'dropoff[nickname]=Spa' in tx3['uber']['web']
          and 'dropoff[formatted_address]=123%20Sukhumvit' in tx3['uberAddr']['web']
          and tx3['kakao']['deep'].startswith('kakaot://route?ep=37.5%2C127') and tx3['xanh']['web'] == 'https://www.xanhsm.com/' and tx3['go']['web'] == 'https://go.mobile/'
          and tx3['bolt']['web'].startswith('https://bolt.eu/?dropoff[latitude]=13.7'), tx3)
    nod = pg1.evaluate(r"""() => { window.__v393TaxiLast = null; window.jb381.util.openTaxiSheet({ shopId:'shp_x', name:'무주소 가게', city:'방콕', region:'방콕' }); const bs = Array.from(document.querySelectorAll('#v393TaxiList .v393TaxiOpt')); const tx = (document.getElementById('ch3Toast')||{}).textContent || ''; const open = !document.getElementById('v393TaxiSheet').hidden; document.querySelector('#v393TaxiSheet [data-v381-act="closeTaxiSheet"]').click(); return { open, dis: bs.map(b=>b.disabled), tx }; }""")
    check('①-8 좌표·주소 둘 다 없는 가게 → 택시 버튼 비활성 + 토스트 안내', nod['open'] and all(nod['dis']) and len(nod['dis']) == 2 and '주소' in nod['tx'], nod)
    # 지도 핀 우선
    pg1.evaluate("() => { window.__opened = []; document.querySelector('#v393GuideBtns [data-v381-bk=\"mapOpen\"]').click(); }"); pg1.wait_for_timeout(400)
    mp1 = pg1.evaluate("() => ({ last: window.__v393MapLast, opened: window.__opened.slice() })")
    check('①-9 구글 지도·길찾기 → 좌표 있으면 핀 우선 /maps/search/?api=1&query=13.7373%2C100.56 로 열기 · dir_action=navigate 미사용',
          mp1['last'] and mp1['last']['url'] == 'https://www.google.com/maps/search/?api=1&query=13.7373%2C100.56'
          and 'dir_action=navigate' not in json.dumps(mp1['opened']) and any('/maps/search/?api=1&query=13.7373%2C100.56' in x for x in mp1['opened'])
          and mp1['last']['dir'] == 'https://www.google.com/maps/dir/?api=1&destination=13.7373%2C100.56', mp1)
    # 좌표 없음 + 단축 링크 + 주소 → 주소 폴백(단축 링크 그대로 열지 않음)
    pg1.evaluate("() => { document.querySelector('#v386Detail [data-v381-bk=\"backShops\"]').click(); }"); pg1.wait_for_timeout(650)
    pg1.evaluate("() => { document.querySelector('#v381BkShops .v386Card[data-shop=\"shp_short\"]').click(); }"); pg1.wait_for_timeout(1700)
    pg1.evaluate("() => { window.__opened = []; document.querySelector('#v393GuideBtns [data-v381-bk=\"mapOpen\"]').click(); }"); pg1.wait_for_timeout(400)
    mp2 = pg1.evaluate("() => ({ last: window.__v393MapLast, opened: window.__opened.slice(), dirNone: window.jb381.util.googleMapDirUrl({ lat:null, lng:null, address:'123 Sukhumvit', name:'수쿰빗' }), mb: window.__mapShortCalls || [] })")
    check('①-10 좌표 없는 가게 + maps.app.goo.gl 단축 링크 → 주소 폴백 핀(/maps/search?query=123%20Sukhumvit%20Soi%2011) · 단축 링크 그대로 열지 않음 · 좌표 없으면 길찾기 URL 빈 값',
          mp2['last'] and mp2['last']['url'] == 'https://www.google.com/maps/search/?api=1&query=123%20Sukhumvit%20Soi%2011' and mp2['last']['coords'] is None
          and not any('maps.app.goo.gl' in x for x in mp2['opened']) and mp2['dirNone'] == '', mp2)
    check('①-11 390px 유저 흐름 pageerror 0', len(errs1) == 0, errs1[:3])
    c1.close()

    # ========================================================================
    #  ② 360px 다크 — 안내 3버튼 잘림 없음 · 카드 배지
    # ========================================================================
    print('\n[② 360px 다크 — 74-2 안내 3버튼 잘림 0 · 74-8 카드 배지]')
    c2 = new_ctx(br, 360, 800, dark=True)
    pg2, errs2 = boot(c2, {'owner': False})
    open_booking(pg2)
    shot(pg2, 'v393_home_dark_360.png')
    pg2.evaluate("() => { document.querySelector('#v381BkShops .v386Card[data-shop=\"shp_bkk\"]').click(); }"); pg2.wait_for_timeout(1700)
    d2 = pg2.evaluate(r"""() => { document.getElementById('v386SecGuide').scrollIntoView({block:'start'});
      const g = document.querySelector('#v393GuideBtns'); const gb = g ? Array.from(g.querySelectorAll('button')).map(b => { const r=b.getBoundingClientRect(); return { t:b.textContent.trim(), x:Math.round(r.left), y:Math.round(r.top), w:Math.round(r.width), h:Math.round(r.height), sw:b.scrollWidth, cw:b.clientWidth }; }) : [];
      const badge = document.querySelector('#v386Detail .v393BizBadge');
      return { gb, docW: document.documentElement.scrollWidth, innerW: window.innerWidth, badge: badge ? { t: badge.textContent, cls: badge.className } : null }; }""")
    gb2 = d2['gb']
    check('②-1 360px 다크 안내 3버튼 — 같은 행·동일 너비·버튼 안 텍스트 넘침 0 · 문서 가로 넘침 0',
          len(gb2) == 3 and len(set(b['y'] for b in gb2)) == 1 and len(set(b['w'] for b in gb2)) == 1 and all(b['sw'] <= b['cw'] + 1 for b in gb2) and d2['docW'] <= 360, d2)
    check('②-2 360px 상세 상단 — 운영 중인 가게는 영업 중 배지 없음(v399 101번) + pageerror 0', d2['badge'] is None and len(errs2) == 0, (d2['badge'], errs2[:2]))
    shot(pg2, 'v393_detail_guide3_360_dark.png')
    c2.close()

    # ========================================================================
    #  ③ 390px 오너 — 4 지점 탭/추가 · 5 하단 2버튼/관리 시트/예약 창 토글
    #               · 6 2색 배지 · 7 탭 3버튼 · 8 영업 상태/이날 휴무 · 9 시간 입력 · 10 손님 명함
    # ========================================================================
    print('\n[③ 390px 오너 — 74-4·5·6·7·8·9·10]')
    c3 = new_ctx(br, 390, 844)
    pg3, errs3 = boot(c3, {'owner': True}, owner_boot=True)
    pg3.evaluate("() => { window.__MOCK.bookings['bk_user1'].unread = 2; }")
    open_booking(pg3)
    own_home = pg3.evaluate("() => ({ owner: window.jb389OwnerWin.state().owner, win: window.jb389OwnerWin.state().win, cards: Array.from(document.querySelectorAll('#v381BkShops .v386Card')).map(c=>c.getAttribute('data-shop')) })")
    # 내 가게(shp_my) 상세 → 하단 2버튼
    pg3.evaluate("() => { document.querySelector('#v381BkShops .v386Card[data-shop=\"shp_my\"]').click(); }"); pg3.wait_for_timeout(1800)
    cta0 = pg3.evaluate(r"""() => { const bar = document.getElementById('v386CtaBar'); const bs = Array.from(bar.querySelectorAll('button')).map(b => { const r=b.getBoundingClientRect(); return { id:b.id, t:b.textContent.trim(), w:Math.round(r.width), y:Math.round(r.top), x:Math.round(r.left) }; });
      return { barTxt: bar.innerText, price: !!document.getElementById('v386CtaPrice'), bs, detail: !!document.getElementById('v386Detail'), docW: document.documentElement.scrollWidth }; }""")
    check('③-1 내 가게 상세 하단 바 — "내 가게는 예약할 수 없어요"·가게 이름 제거 · [내 가게 관리] | [예약 현황 창] 균등 2버튼(같은 행·같은 너비)',
          (not cta0['price']) and '내 가게는 예약할 수 없어요' not in cta0['barTxt'] and [b['t'] for b in cta0['bs']] == ['내 가게 관리', '예약 현황 창']
          and len(cta0['bs']) == 2 and cta0['bs'][0]['y'] == cta0['bs'][1]['y'] and cta0['bs'][0]['w'] == cta0['bs'][1]['w'] and '방콕 지겹소' not in cta0['barTxt'] and cta0['detail'], cta0)
    shot(pg3, 'v393_myshop_cta_2btn_390.png')
    # [내 가게 관리] 시트 — 1/2/3번 가게 동기화 · 새 가게 추가 없음
    pg3.evaluate("() => { document.getElementById('v386CtaManage').click(); }"); pg3.wait_for_timeout(900)
    mg = pg3.evaluate(r"""() => { const sh = document.getElementById('v393ManageSheet'); const rows = Array.from(document.querySelectorAll('#v393ManageList .v393ManageRow')); const txt = sh ? sh.innerText : '';
      return { open: !!(sh && !sh.hidden), rows: rows.map(r => ({ t: r.innerText.replace(/\n/g,' '), id: r.getAttribute('data-id') })), txt, hasAdd: /새 가게 추가|＋ 새 가게|\\+ 새 가게/.test(txt) }; }""")
    check('③-2 [내 가게 관리] → 하위 시트에 1번·2번·3번 가게 자동 동기화 목록 · [+ 새 가게 추가] 버튼 없음',
          mg['open'] and len(mg['rows']) == 3 and all(('%d번 가게' % (i+1)) in mg['rows'][i]['t'] for i in range(3))
          and mg['rows'][0]['t'].find('1번 가게') >= 0 and mg['rows'][1]['id'] == 'shp_my2' and mg['rows'][2]['id'] == 'shp_my3' and not mg['hasAdd'], mg)
    shot(pg3, 'v393_manage_sheet_390.png')
    pg3.evaluate("() => { document.querySelector('#v393ManageList .v393ManageRow[data-id=\"shp_my2\"]').click(); }"); pg3.wait_for_timeout(1300)
    mg2 = pg3.evaluate(r"""() => { const O = window.jb381.owner.state(); const W = window.jb389OwnerWin.state(); const tabs = Array.from(document.querySelectorAll('#v393BranchTabs .v393BranchTab')).map(b => ({ t:b.textContent.trim(), on:b.classList.contains('on'), id:b.getAttribute('data-id') }));
      return { manageHidden: document.getElementById('v393ManageSheet').hidden, ownerOpen: !document.getElementById('v381OwnerModal').hidden, shopId: O.form && O.form.shopId, wShopId: W.shopId, tabs, card: (document.querySelector('#v381OwnerModal .v381OwnerCard b')||{}).textContent, calls: window.__MOCK.calls.slice(-8) }; }""")
    check('③-3 시트에서 2번 가게 선택 → 시트 닫힘 · 오너 모드 전환 · 오너 폼 shopId=shp_my2 · 예약 현황 창 데이터 shopId=shp_my2 동시 전환',
          mg2['manageHidden'] and mg2['ownerOpen'] and mg2['shopId'] == 'shp_my2' and mg2['wShopId'] == 'shp_my2' and mg2['card'] == '2. 2번 가게'
          and any(t['t'] == '2. 2번 가게' and t['on'] for t in mg2['tabs']) and any('shopId=shp_my2' in c for c in mg2['calls']), mg2)
    # 닫고 [예약 현황 창] 여닫기 토글
    pg3.evaluate("() => { document.querySelector('#v381OwnerModal [data-v381-act=\"closeOwner\"]').click(); }"); pg3.wait_for_timeout(400)
    tw = pg3.evaluate(r"""() => { const w = window.jb389OwnerWin; const before = w.state().win; document.getElementById('v386CtaWin').click(); const mid = w.state().win; document.getElementById('v386CtaWin').click(); const after = w.state().win; return { before, mid, after, detailStill: !!document.getElementById('v386Detail') }; }""")
    check('③-4 [예약 현황 창] 버튼 = 여닫기 토글 (열림↔닫힘 상태가 버튼 탭마다 반전)', tw['detailStill'] and tw['before'] in ('open', 'max') and tw['mid'] == 'closed' and tw['after'] in ('open', 'max'), tw)
    # 오너 모드 다시 열기 (shp_my)
    pg3.evaluate("() => { window.jb381.owner.open('shp_my'); }"); pg3.wait_for_timeout(1300)
    ow1 = pg3.evaluate(r"""() => { const om = document.getElementById('v381OwnerModal'); const head = om.querySelector('.v381Head'); const tabs = Array.from(document.querySelectorAll('#v393BranchTabs .v393BranchTab')).map(b => ({ t:b.textContent.trim(), on:b.classList.contains('on'), id:b.getAttribute('data-id') }));
      const add = document.getElementById('v393BranchAdd'); const bt = document.getElementById('v393BranchTabs');
      const ot = Array.from(document.querySelectorAll('#v393OwnerTabs .v381Tab')).map(b => { const r=b.getBoundingClientRect(); return { t:b.textContent.trim(), tab:b.getAttribute('data-tab'), y:Math.round(r.top), w:Math.round(r.width), x:Math.round(r.left) }; });
      const badge = document.getElementById('v392OwnerCardStatus'); const barBtn = document.getElementById('v389OpenWinBtn'); const ob = document.getElementById('v389OpenWinBadge');
      const seg = Array.from(document.querySelectorAll('#v393BizSeg .v393BizBtn')).map(b => b.textContent.trim());
      return { open: !om.hidden, headTxt: head ? head.innerText : '', tabs, add: !!add, addTxt: add ? add.textContent : '', scrollX: bt ? getComputedStyle(bt).overflowX : '', ot, hasInboxTab: !!document.querySelector('#v381OwnerModal .v381Tab[data-tab="inbox"]'), barBtnTxt: barBtn ? barBtn.textContent : '', dual: !!(ob && ob.classList.contains('v393Dual')),
        badge: badge ? { t: badge.textContent, cls: badge.className, bg: getComputedStyle(badge).backgroundColor } : null, seg, segW: Array.from(document.querySelectorAll('#v393BizSeg .v393BizBtn')).map(b => Math.round(b.getBoundingClientRect().width)), publishBox: !!document.getElementById('v392PublishBox') }; }""")
    check('③-5 오너 모드 상단 — "오너 모드 · 방콕 지겹소" 문구 삭제 · [방콕 지겹소] · [2번 가게] · [3번 가게] 가로 스크롤 탭 바 + [+]',
          ow1['open'] and ('오너 모드 ·' not in ow1['headTxt']) and [t['t'] for t in ow1['tabs']] == ['1. 방콕 지겹소', '2. 2번 가게', '3. 3번 가게']
          and ow1['tabs'][0]['on'] and ow1['add'] and ow1['addTxt'].strip() in ('+', '+ 가게 추가') and ow1['scrollX'] == 'auto', ow1)
    check('③-6 오너 모드 탭 1줄 균등 3버튼 [1. 기본 정보] [2. 섹션·품목] [3. 시간표] (v396 번호·순서) · 예약 현황 탭 삭제 · 상단 예약 현황 창 열기 버튼 + 2색 배지 컨테이너',
          [b['t'] for b in ow1['ot']] == ['1. 기본 정보', '2. 섹션·품목', '3. 시간표'] and len(set(b['y'] for b in ow1['ot'])) == 1 and len(set(b['w'] for b in ow1['ot'])) == 1
          and not ow1['hasInboxTab'] and '예약 현황 창 열기' in ow1['barBtnTxt'] and ow1['dual'], ow1)
    check('③-7 가게 상태 2종 토글 [게재 중|휴무] · 상단 카드 배지 "게재 중"(초록 v393BizBadge.open) · 공개 상태 박스 유지',
          ow1['seg'] == ['게재 중', '휴무'] and len(set(ow1['segW'])) == 1 and ow1['badge'] and ow1['badge']['t'] == '게재 중' and 'v393BizBadge' in ow1['badge']['cls'] and 'open' in ow1['badge']['cls'] and ow1['publishBox'], ow1)
    shot(pg3, 'v393_owner_branch_tabs_390.png')
    # 영업 상태 휴무 → PATCH → 영업 중 복귀
    pg3.evaluate("() => { window.__MOCK.reqs = []; document.querySelector('#v393BizSeg [data-v=\"closed\"]').click(); }"); pg3.wait_for_timeout(1000)
    bs1 = pg3.evaluate("() => { const r = (window.__MOCK.reqs||[]).filter(x => x.m==='PATCH' && x.p==='/owner/shop'); const b = document.getElementById('v392OwnerCardStatus'); return { reqs: r.map(x=>x.body), badge: b ? { t:b.textContent, cls:b.className } : null, shopBiz: window.__MOCK.shops['shp_my'].bizStatus, segClosedOn: document.querySelector('#v393BizSeg [data-v=\"closed\"]').classList.contains('on') }; }")
    check('③-8 [휴무] 탭 → PATCH /owner/shop {shopId, bizStatus:"closed"} · 카드 배지 "휴무"(회색) 전환',
          bs1['badge'] and bs1['badge']['t'] == '휴무' and 'closed' in bs1['badge']['cls'] and bs1['shopBiz'] == 'closed' and bs1['segClosedOn']
          and len(bs1['reqs']) == 1 and bs1['reqs'][0].get('shopId') == 'shp_my' and bs1['reqs'][0].get('bizStatus') == 'closed', bs1)
    pg3.evaluate("() => { window.__MOCK.reqs = []; document.querySelector('#v393BizSeg [data-v=\"open\"]').click(); }"); pg3.wait_for_timeout(1000)
    bs2 = pg3.evaluate("() => { const r = (window.__MOCK.reqs||[]).filter(x => x.m==='PATCH' && x.p==='/owner/shop'); const b = document.getElementById('v392OwnerCardStatus'); return { reqs: r.map(x=>x.body), badge: b ? { t:b.textContent, cls:b.className } : null, shopBiz: window.__MOCK.shops['shp_my'].bizStatus }; }")
    check('③-9 [게재 중] 탭 → PATCH {bizStatus:"open"} · 배지 "게재 중"(초록) 복귀',
          bs2['badge'] and bs2['badge']['t'] == '게재 중' and 'open' in bs2['badge']['cls'] and bs2['shopBiz'] == 'open'
          and len(bs2['reqs']) == 1 and bs2['reqs'][0].get('bizStatus') == 'open', bs2)
    # 지점 탭 전환 (3번 가게 → 다시 1번)
    pg3.evaluate("() => { window.__MOCK.calls = []; document.querySelector('#v393BranchTabs .v393BranchTab[data-id=\"shp_my3\"]').click(); }"); pg3.wait_for_timeout(900)
    sw = pg3.evaluate("() => ({ shopId: window.jb381.owner.state().form.shopId, wShopId: window.jb389OwnerWin.state().shopId, card: (document.querySelector('#v381OwnerModal .v381OwnerCard b')||{}).textContent, active: (document.querySelector('#v393BranchTabs .v393BranchTab.on')||{}).textContent, calls: window.__MOCK.calls.slice(-10) })")
    check('③-10 지점 탭 [3번 가게] 클릭 → 오너 폼·예약 현황 창 데이터가 shp_my3 로 즉시 전환 · 활성 탭 강조',
          sw['shopId'] == 'shp_my3' and sw['wShopId'] == 'shp_my3' and sw['card'] == '3. 3번 가게' and sw['active'] == '3. 3번 가게' and any('shopId=shp_my3' in c for c in sw['calls']), sw)
    pg3.evaluate("() => { document.querySelector('#v393BranchTabs .v393BranchTab[data-id=\"shp_my\"]').click(); }"); pg3.wait_for_timeout(900)
    # [+] 새 가게 추가
    pg3.evaluate("() => { window.__MOCK.calls = []; document.getElementById('v393BranchAdd').click(); }"); pg3.wait_for_timeout(450)
    addm = pg3.evaluate("() => ({ open: !document.getElementById('v393AddShopModal').hidden, hasInput: !!document.getElementById('v393NewShopName'), go: !!document.getElementById('v393AddShopGo') })")
    pg3.evaluate("() => { document.getElementById('v393NewShopName').value = '신규 지점'; document.getElementById('v393AddShopGo').click(); }"); pg3.wait_for_timeout(1300)
    add2 = pg3.evaluate(r"""() => { const O = window.jb381.owner.state(); const tabs = Array.from(document.querySelectorAll('#v393BranchTabs .v393BranchTab')).map(b => ({ t:b.textContent.trim(), on:b.classList.contains('on'), id:b.getAttribute('data-id') })); return { open: !document.getElementById('v393AddShopModal').hidden, n: (O.shops||[]).length, tabs, active: (document.querySelector('#v393BranchTabs .v393BranchTab.on')||{}).textContent, shopId: O.form && O.form.shopId, wShopId: window.jb389OwnerWin.state().shopId, calls: window.__MOCK.calls.slice(-8) }; }""")
    check('③-11 오너 모드 상단 [+] → 새 가게 이름 입력 → 로컬 초안 추가(첫 저장 시 createNew · v396 P0 덮어쓰기 해제) · 지점 목록에 추가되고 새 가게로 전환',
          addm['open'] and addm['hasInput'] and addm['go'] and (not add2['open']) and add2['n'] == 4 and len(add2['tabs']) == 4 and add2['active'] == '4. 신규 지점'
          and (add2['shopId'] == '' or (add2['shopId'] and add2['shopId'].startswith('shp_new_'))) and add2['tabs'][-1]['id'] and add2['tabs'][-1]['id'].startswith('draft_'), (addm, add2))
    # 다시 1번 가게로
    pg3.evaluate("() => { document.querySelector('#v393BranchTabs .v393BranchTab[data-id=\"shp_my\"]').click(); }"); pg3.wait_for_timeout(900)
    # 단축 링크 저장 확장 (ownerBasicSave)
    pg3.evaluate("() => { window.__MOCK.reqs = []; window.__mapShortCalls = []; document.getElementById('v381OBMapUrl').value = 'https://maps.app.goo.gl/saveXYZ'; document.getElementById('v381OBBasicSave').click(); }")
    pg3.wait_for_timeout(1800)
    sv = pg3.evaluate("() => { const r = (window.__MOCK.reqs||[]).filter(x => x.m==='PUT' && x.p==='/owner/shop'); const f = window.jb381.owner.state().form; return { reqs: r.map(x=>x.body), lat: f.lat, lng: f.lng, shortCalls: window.__mapShortCalls.slice(), shopLat: window.__MOCK.shops['shp_my'].lat }; }")
    check('③-12 오너 저장 시 maps.app.goo.gl 단축 링크 확장 시도 → 좌표(13.7563, 100.5018) 추출·저장(PUT /owner/shop)',
          len(sv['shortCalls']) >= 1 and abs((sv['lat'] or 0) - 13.7563) < 0.0001 and abs((sv['lng'] or 0) - 100.5018) < 0.0001
          and len(sv['reqs']) >= 1 and abs((sv['reqs'][-1].get('lat') or 0) - 13.7563) < 0.0001, sv)
    # 시간표 탭
    pg3.evaluate("() => { document.querySelector('#v393OwnerTabs .v381Tab[data-tab=\"schedule\"]').click(); }"); pg3.wait_for_timeout(1500)
    sch = pg3.evaluate(r"""() => { const ti = Array.from(document.querySelectorAll('.v381SlotRow .v381SlotTime')).map(i => { const c = getComputedStyle(i); const r = i.getBoundingClientRect(); return { v:i.value, w:Math.round(r.width), cw:i.clientWidth, sw:i.scrollWidth, fs:c.fontSize, pad:c.padding }; });
      const rb = Array.from(document.querySelectorAll('.v381SlotRow .v393SlotResBtn')).map(b => ({ t:b.textContent.trim(), time:b.getAttribute('data-time'), cls:b.className, tag:b.tagName }));
      const today = new Date(); const ds = today.getFullYear()+'-'+String(today.getMonth()+1).padStart(2,'0')+'-'+String(today.getDate()).padStart(2,'0');
      const cell = document.querySelector('.v381CalDay[data-day="'+ds+'"]'); const off = document.getElementById('v393DayOff');
      return { ti, rb, date: window.jb381.owner.state().date, today: ds, cellTxt: cell ? cell.textContent : '', cellOff: cell ? cell.classList.contains('off') : null, offExists: !!off, offChecked: off ? off.checked : null, offLabel: (document.getElementById('v393DayOffLabel')||{}).textContent || '', docW: document.documentElement.scrollWidth }; }""")
    check('③-13 시간표 시간 입력 10:00 잘림 수정 — 입력 칸 너비 ≥ 110px · 내부 넘침 0 (clientWidth ≥ scrollWidth)',
          len(sch['ti']) == 3 and all(x['v'] in ('10:00', '11:00', '12:00') for x in sch['ti']) and all(x['w'] >= 110 and x['cw'] >= 108 and x['sw'] <= x['cw'] + 1 for x in sch['ti']) and sch['docW'] <= 390, sch)
    check('③-14 시간표 [예약 N석] 배지가 버튼 — 예약 1석/2석(has) · 0석(empty) · 달력 아래 [이날 휴무] 토글 존재(오늘 미체크)',
          [b['t'] for b in sch['rb']] == ['예약 1석', '예약 2석', '예약 0석'] and all(b['tag'] == 'BUTTON' for b in sch['rb'])
          and 'has' in sch['rb'][0]['cls'] and 'has' in sch['rb'][1]['cls'] and 'empty' in sch['rb'][2]['cls']
          and sch['offExists'] and sch['offChecked'] is False and '이날 휴무' in sch['offLabel'] and sch['date'] == sch['today'] and not sch['cellOff'], sch)
    shot(pg3, 'v393_owner_schedule_390.png')
    pg3.evaluate("() => { const l=document.getElementById('v393DayOffLabel'); if (l) l.scrollIntoView({block:'start'}); }"); pg3.wait_for_timeout(350)
    shot(pg3, 'v393_owner_schedule_slots_390.png')
    # 0석 클릭 → 토스트 · 모달 없음
    pg3.evaluate("() => { document.querySelector('.v393SlotResBtn[data-time=\"12:00\"]').click(); }"); pg3.wait_for_timeout(350)
    z0 = pg3.evaluate("() => ({ toast: (document.getElementById('ch3Toast')||{}).textContent || '', modal: !!(document.getElementById('v393GuestCardsModal') && !document.getElementById('v393GuestCardsModal').hidden) })")
    check('③-15 예약 0석 배지 클릭 → 모달 없이 "아직 예약이 없어요" 토스트', (not z0['modal']) and '아직 예약이 없어요' in z0['toast'], z0)
    # [이날 휴무] 체크
    pg3.evaluate("() => { window.__MOCK.reqs = []; const el = document.getElementById('v393DayOff'); el.checked = true; el.dispatchEvent(new Event('change', {bubbles:true})); }"); pg3.wait_for_timeout(1800)
    hd = pg3.evaluate(r"""() => { const st = window.__MOCK; const patch = (st.reqs||[]).filter(x => x.m==='PATCH' && x.p==='/owner/shop'); const put = (st.reqs||[]).filter(x => x.m==='PUT' && x.p==='/owner/schedule');
      const ds = window.jb381.owner.state().date; const cell = document.querySelector('.v381CalDay[data-day="'+ds+'"]'); const badge = document.getElementById('v392OwnerCardStatus'); const O = window.jb381.owner.state();
      return { patch: patch.map(x=>x.body), put: put.map(x=>x.body), cellTxt: cell ? cell.textContent : '', cellOff: cell ? cell.classList.contains('off') : null, banner: !!document.getElementById('v393OffBanner'), badge: badge ? { t:badge.textContent, cls:badge.className } : null, closedDates: O.form.closedDates, shopClosed: st.shops['shp_my'].closedDates, slots: (O.slots||[]).map(s=>({t:s.time, open:s.open})) }; }""")
    check('③-16 [이날 휴무] 체크 → PATCH /owner/shop closedDates:오늘 · 달력 칸 "휴무" 표시 · 그날 슬롯 전부 open=false(PUT /owner/schedule) · 오늘 카드 배지 "휴무"',
          len(hd['patch']) == 1 and hd['closedDates'] and len(hd['closedDates']) == 1 and hd['patch'][0].get('closedDates') == hd['closedDates']
          and len(hd['put']) == 1 and hd['put'][0].get('dates') and hd['put'][0]['dates'][0].get('date') == hd['closedDates'][0]
          and all(s.get('open') is False for s in hd['put'][0]['dates'][0].get('slots', []))
          and '휴무' in (hd['cellTxt'] or '') and hd['cellOff'] and hd['banner'] and hd['badge'] and hd['badge']['t'] == '휴무' and 'closed' in hd['badge']['cls']
          and all(s['open'] is False for s in hd['slots']), hd)
    shot(pg3, 'v393_owner_holiday_390.png')
    # 유저 홈 카드에서도 오늘 휴무 자동 전환 확인 (오너 모드 닫고 홈 새로고침)
    pg3.evaluate("() => { document.querySelector('#v381OwnerModal [data-v381-act=\"closeOwner\"]').click(); }"); pg3.wait_for_timeout(400)
    pg3.evaluate("() => { var b=document.querySelector('#v386Detail [data-v381-bk=\"backShops\"]'); if (b) b.click(); try { window.jb381.book.refresh(); } catch(e){} }"); pg3.wait_for_timeout(1300)
    if not pg3.evaluate("() => !!document.querySelector('#v381BkShops .v386Card[data-shop=\"shp_my\"]')"):
        pg3.evaluate("() => { try { window.jb381.book.paint(); } catch(e){} }"); pg3.wait_for_timeout(600)
    uc = pg3.evaluate("() => { const c = document.querySelector('#v381BkShops .v386Card[data-shop=\"shp_my\"]'); if (!c) return { card:false }; const b = c.querySelector('.v393CardBizBadge'); return { card:true, t:b?b.textContent:'', cls:b?b.className:'' }; }")
    check('③-17 오늘이 휴무일 때만 유저 홈 가게 카드 상단 배지도 "휴무"로 자동 전환',
          uc.get('card') and uc.get('t') == '휴무' and 'closed' in (uc.get('cls') or ''), uc)
    # 다시 오너 모드 → 시간표 → 이날 휴무 해제
    pg3.evaluate("() => { window.jb381.owner.open('shp_my'); }"); pg3.wait_for_timeout(1100)
    pg3.evaluate("() => { document.querySelector('#v393OwnerTabs .v381Tab[data-tab=\"schedule\"]').click(); }"); pg3.wait_for_timeout(1500)
    pg3.evaluate("() => { window.__MOCK.reqs = []; const el = document.getElementById('v393DayOff'); el.checked = false; el.dispatchEvent(new Event('change', {bubbles:true})); }"); pg3.wait_for_timeout(1800)
    hu = pg3.evaluate("() => { const st = window.__MOCK; const O = window.jb381.owner.state(); const ds = O.date; const cell = document.querySelector('.v381CalDay[data-day=\"'+ds+'\"]'); const badge = document.getElementById('v392OwnerCardStatus'); const patch = (st.reqs||[]).filter(x=>x.m==='PATCH'&&x.p==='/owner/shop'); return { closedDates: O.form.closedDates, shopClosed: st.shops['shp_my'].closedDates, cellTxt: cell?cell.textContent:'', cellOff: cell?cell.classList.contains('off'):null, badge: badge?badge.textContent:'', opens:(O.slots||[]).map(s=>s.open), patch: patch.map(x=>x.body) }; }")
    check('③-18 [이날 휴무] 해제 → closedDates 빈 배열 · 달력 휴무 표시 제거 · 슬롯 open 복원 · 카드 배지 "게재 중"',
          hu['closedDates'] == [] and hu['shopClosed'] == [] and '휴무' not in (hu['cellTxt'] or '') and not hu['cellOff'] and hu['badge'] == '게재 중'
          and all(op is True for op in hu['opens']) and len(hu['patch']) == 1 and hu['patch'][0].get('closedDates') == [], hu)
    # [예약 N석] → 손님 디지털 명함 팝업 (10:00 1명)
    pg3.evaluate("() => { document.querySelector('.v393SlotResBtn[data-time=\"10:00\"]').click(); }"); pg3.wait_for_timeout(500)
    gc1 = pg3.evaluate(r"""() => { const m = document.getElementById('v393GuestCardsModal'); const cards = Array.from(document.querySelectorAll('#v393GuestSwipe .v393GuestCard')); const c = cards[0]; return { open: !!(m && !m.hidden), n: cards.length, txt: c ? c.innerText : '', acts: c ? Array.from(c.querySelectorAll('.v393GuestActs button')).map(b => b.textContent.trim()) : [], hasCard: c ? c.getAttribute('data-has-card') : '', swipeSnap: getComputedStyle(document.getElementById('v393GuestSwipe')).scrollSnapType }; }""")
    check('③-19 [예약 1석] 클릭 → 손님 디지털 명함 팝업(박손님·2명·JB-REQ1·타이 마사지 60분·요청됨 + 연락처) + [1:1 예약 대화방] [수락] [거절]',
          gc1['open'] and gc1['n'] == 1 and all(x in gc1['txt'] for x in ['박손님', '2명', 'JB-REQ1', '타이 마사지 60분', '요청됨', '카톡 guest1'])
          and gc1['acts'] == ['1:1 예약 대화방', '수락', '거절'] and gc1['hasCard'] == '1' and gc1['swipeSnap'].startswith('x'), gc1)
    shot(pg3, 'v393_guest_cards_390.png')
    # 1:1 예약 대화방 바로가기
    pg3.evaluate("() => { document.querySelector('#v393GuestSwipe [data-v381-act=\"guestCardChat\"]').click(); }"); pg3.wait_for_timeout(1100)
    gc2 = pg3.evaluate("() => ({ cardsHidden: document.getElementById('v393GuestCardsModal').hidden, roomOpen: !window.document.getElementById('v381RoomModal').hidden, roomTxt: (document.getElementById('v381RoomModal')||{}).innerText || '', rid: window.jb381.room.state().roomId, title: (document.getElementById('v393RoomTitle')||{}).textContent })")
    check('③-20 명함 팝업 [1:1 예약 대화방] → 팝업 닫히고 해당 방(br_req1) 열림 · 박손님 메시지 표시',
          gc2['cardsHidden'] and gc2['roomOpen'] and gc2['rid'] == 'br_req1' and gc2['title'] == '박손님' and '안녕하세요 예약 문의드려요' in gc2['roomTxt'], gc2)
    pg3.evaluate("() => { document.querySelector('#v381RoomModal [data-v381-act=\"closeRoom\"]').click(); }"); pg3.wait_for_timeout(350)
    # 11:00 2명 → 스와이프 카드 2장 · 명함 없는 손님 기본 카드
    pg3.evaluate("() => { document.querySelector('.v393SlotResBtn[data-time=\"11:00\"]').click(); }"); pg3.wait_for_timeout(450)
    gc3 = pg3.evaluate(r"""() => { const sw = document.getElementById('v393GuestSwipe'); const cards = Array.from(document.querySelectorAll('#v393GuestSwipe .v393GuestCard')); return { n: cards.length, dataN: sw.getAttribute('data-n'), overflow: sw.scrollWidth > sw.clientWidth, snap: getComputedStyle(sw).scrollSnapType, c0: cards[0] ? cards[0].innerText : '', c1: cards[1] ? cards[1].innerText : '', hc0: cards[0] ? cards[0].getAttribute('data-has-card') : '', hc1: cards[1] ? cards[1].getAttribute('data-has-card') : '', acts1: cards[1] ? Array.from(cards[1].querySelectorAll('.v393GuestActs button')).map(b=>b.textContent.trim()) : [] }; }""")
    check('③-21 같은 시간 예약 2명 → 스와이프 카드 2장(가로 스크롤·scroll-snap) · 명함 없는 손님은 이름·인원·예약번호 기본 카드 + [1:1 예약 대화방]',
          gc3['n'] == 2 and gc3['dataN'] == '2' and gc3['overflow'] and gc3['snap'].startswith('x') and sorted([gc3['hc0'], gc3['hc1']]) == ['0', '1']
          and any(all(x in c for x in ['카드없는손님', '1명', 'JB-REQ2B', '1:1 예약 대화방']) for c in [gc3['c0'], gc3['c1']])
          and any(all(x in c for x in ['김손님', '2명', 'JB-REQ2A', '친구와 여행']) for c in [gc3['c0'], gc3['c1']]), gc3)
    shot(pg3, 'v393_guest_cards_multi_390.png')
    pg3.evaluate("() => { document.querySelector('#v393GuestCardsModal [data-v381-act=\"closeGuestCards\"]').click(); }"); pg3.wait_for_timeout(300)
    # 수락·거절 바로가기 → 확인 모달
    pg3.evaluate("() => { document.querySelector('.v393SlotResBtn[data-time=\"10:00\"]').click(); }"); pg3.wait_for_timeout(500)
    pg3.evaluate("() => { document.querySelector('#v393GuestSwipe [data-v381-act=\"guestCardAccept\"]').click(); }"); pg3.wait_for_timeout(500)
    gc4 = pg3.evaluate("() => ({ cfOpen: !document.getElementById('v389Confirm').hidden, cfTxt: (document.getElementById('v389Confirm')||{}).innerText || '', guestHidden: document.getElementById('v393GuestCardsModal').hidden })")
    check('③-22 명함 팝업 [수락] 바로가기 → 2단계 확인 모달(박손님·예약 일시·승낙하기) 연결',
          gc4['cfOpen'] and '박손님' in gc4['cfTxt'] and '승낙하기' in gc4['cfTxt'] and gc4['guestHidden'], gc4)
    pg3.evaluate("() => { var b=document.getElementById('v389CfCancel'); if (b) b.click(); }"); pg3.wait_for_timeout(300)
    # 2색 배지 — 초기 poll로 seen 시드 후 새 메시지 추가 → 빨강 1 + 파랑 3
    pg3.evaluate("() => { window.jb389OwnerWin.pollNow(); }"); pg3.wait_for_timeout(1300)
    b0 = pg3.evaluate("() => { const w=window.jb389OwnerWin; const st=w.state(); const ob=document.getElementById('v389OpenWinBadge'); const tb=document.getElementById('v389TabBadge'); return { pending:w.badges.pending(), unseen:w.badges.unseen(), ob:ob?ob.innerText:'' , tb:tb?tb.innerText:'' }; }")
    pg3.evaluate("() => { var st=window.__MOCK; var r=st.broom['br_req1']; r.seq=3; r.messages.push({id:'bm_r3',seq:3,at:Date.now(),from:'ac_guest1',role:'user',type:'text',text:'오늘 갈 수 있을까요?'}); window.jb389OwnerWin.pollNow(); }"); pg3.wait_for_timeout(1500)
    bd = pg3.evaluate(r"""() => { const ob = document.getElementById('v389OpenWinBadge'); const tb = document.getElementById('v389TabBadge'); const win = document.getElementById('v389WinBadge');
      const info = (e) => e ? { hidden: !!e.hidden, txt: e.innerText, blue: (e.querySelector('.v393BPill.blue')||{}).textContent || '', red: (e.querySelector('.v393BPill.red')||{}).textContent || '', colors: Array.from(e.querySelectorAll('.v393BPill')).map(x => ({ k:x.className, bg:getComputedStyle(x).backgroundColor })), inTab: (function(){ var tab=document.querySelector('#ch3Tabs5 .ch3-tabAuto'); if(!tab||!e.getBoundingClientRect) return null; var a=e.getBoundingClientRect(), b=tab.getBoundingClientRect(); return a.left >= b.left - 1 && a.right <= b.right + 1; })() } : null;
      const tab = document.querySelector('#ch3Tabs5 .ch3-tabAuto'), nav = document.getElementById('ch3Tabs5');
      return { ob: info(ob), tb: info(tb), win: win ? { txt: win.textContent, hidden: win.hidden } : null, pending: window.jb389OwnerWin.badges.pending(), unseen: window.jb389OwnerWin.badges.unseen(), navOver: nav ? nav.scrollWidth - nav.clientWidth : 0 }; }""")
    check('③-23 2색 배지 — 빨강(새 메시지 1) + 파랑(예약받은 현황 3) 나란히 표시 · 상단 [예약 현황 창 열기]와 하단 HoneyWay 탭 모두 적용 · 0건은 숨김',
          bd['ob'] and not bd['ob']['hidden'] and bd['ob']['red'] == '1' and bd['ob']['blue'] == '3' and bd['ob']['colors'][0]['bg'] == 'rgb(37, 99, 235)' and bd['ob']['colors'][1]['bg'] == 'rgb(217, 45, 32)'
          and bd['tb'] and not bd['tb']['hidden'] and bd['tb']['red'] == '1' and bd['tb']['blue'] == '3' and bd['tb']['inTab'] is True and bd['navOver'] <= 1
          and bd['win'] and bd['win']['txt'] == '4' and not bd['win']['hidden'] and bd['pending'] == 3 and bd['unseen'] == 1, (b0, bd))
    shot(pg3, 'v393_badges_two_color_390.png')
    pg3.evaluate("() => { const om=document.getElementById('v381OwnerModal'); if (om) om.style.visibility='hidden'; }"); pg3.wait_for_timeout(250)
    shot(pg3, 'v393_badges_bottom_tab_390.png')
    pg3.evaluate("() => { const om=document.getElementById('v381OwnerModal'); if (om) om.style.visibility=''; }"); pg3.wait_for_timeout(150)
    pg3.evaluate("() => { window.jb389OwnerWin.noteRoomSeen('br_req1'); }"); pg3.wait_for_timeout(400)
    bd2 = pg3.evaluate("() => { const ob = document.getElementById('v389OpenWinBadge'); return { red: ob.querySelector('.v393BPill.red') ? ob.querySelector('.v393BPill.red').textContent : '', blue: (ob.querySelector('.v393BPill.blue')||{}).textContent || '', hidden: ob.hidden }; }")
    check('③-24 대화방 열어 읽으면 빨강 배지 사라지고 파랑(3)만 남음', bd2['red'] == '' and bd2['blue'] == '3' and not bd2['hidden'], bd2)
    check('③-25 390px 오너 흐름 pageerror 0', len(errs3) == 0, errs3[:3])
    c3.close()

    # ========================================================================
    #  ④ 390px 예약 1:1 대화방 · 채팅 탭 목록 — 74-11
    # ========================================================================
    print('\n[④ 390px 예약 대화방·채팅 목록 — 74-11 BeeChat 스타일 · 읽음 1 · 실제 프로필]')
    c4 = new_ctx(br, 390, 844)
    pg4, errs4 = boot(c4, {'owner': False})
    pg4.evaluate("() => { window.__MOCK.bookings['bk_user1'].unread = 2; window.jb381.room.open('br_user1'); }"); pg4.wait_for_timeout(1400)
    ru = pg4.evaluate(r"""(ph0) => { const m = document.getElementById('v381RoomModal'); const sheet = m.querySelector('.v381Sheet'); const head = m.querySelector('.v393RoomHead'); const himg = head ? head.querySelector('.ch3-av img') : null;
      const msgs = Array.from(m.querySelectorAll('.v393RoomMsg')).map(x => ({ mid:x.getAttribute('data-mid'), mine:x.classList.contains('mine'), txt:(x.querySelector('.v393RoomBubble')||{}).textContent || '', sender:(x.querySelector('.v393RoomSender')||{}).textContent || '', unread:(x.querySelector('.v393RoomUnread')||{}).textContent || '', time:(x.querySelector('.v393RoomTime')||{}).textContent || '', bg:getComputedStyle(x.querySelector('.v393RoomBubble')).backgroundColor, br:getComputedStyle(x.querySelector('.v393RoomBubble')).borderRadius }));
      const txt = m.innerText; return { open: !m.hidden, sheetCls: sheet ? sheet.className : '', sheetH: Math.round(sheet.getBoundingClientRect().height), title: (document.getElementById('v393RoomTitle')||{}).textContent, sub: (document.getElementById('v393RoomSub')||{}).textContent, avSrc: himg ? himg.src : '', phMatch: himg ? himg.src === ph0 : false, msgs, hasFixedLabel: txt.indexOf('사장님 ·') >= 0 || txt.indexOf('손님 ·') >= 0, txt }; }""", PH[0])
    mm = {m['mid']: m for m in ru['msgs']}
    check('④-1 손님 화면 예약 대화방 헤더 — 가게 이름 "방콕 지겹소" + 가게 대표 사진(프로필 사진 자리) · BeeChat 스타일 시트',
          ru['open'] and ru['title'] == '방콕 지겹소' and ru['phMatch'] and 'v393RoomSheet' in ru['sheetCls'] and ru['sheetH'] >= 700 and 'approval' not in ru['sub'], ru)
    check('④-2 상대 메시지 — 고정 라벨 "사장님 · 18:10" 제거 · 실제 상대(가게) 이름 + 말풍선 시간 · 상대 말풍선 흰색/BeeChat 둥근 스타일',
          (not ru['hasFixedLabel']) and mm.get('bm_u2') and mm['bm_u2']['sender'] == '방콕 지겹소' and mm['bm_u2']['time'] != '' and mm['bm_u2']['bg'] == 'rgb(255, 255, 255)' and mm['bm_u2']['br'] == '16px'
          and mm.get('bm_u4') and mm['bm_u4']['sender'] == '방콕 지겹소', ru)
    check('④-3 읽음 숫자 1 — 내가 보낸 말풍선 중 상대가 읽은 것(상대 답장 bm_u4 뒤의 bm_u3)은 0, 아직 안 읽은 마지막 말풍선 bm_u5만 "1" 표시 · 내 말풍선 노란색',
          mm.get('bm_u3') and mm['bm_u3']['mine'] and mm['bm_u3']['unread'] == '' and mm.get('bm_u5') and mm['bm_u5']['mine'] and mm['bm_u5']['unread'] == '1'
          and mm['bm_u5']['bg'] == 'rgb(255, 228, 92)', mm)
    shot(pg4, 'v393_room_user_390.png')
    # 메시지 전송 → 새 내 말풍선 읽음 1
    pg4.evaluate("() => { const i=document.getElementById('v381RoomText'); i.value='도착했습니다'; i.dispatchEvent(new Event('input',{bubbles:true})); document.getElementById('v381RoomSend').click(); }"); pg4.wait_for_timeout(1400)
    sd = pg4.evaluate(r"""() => { const r=window.__MOCK.broom['br_user1']; const last=r.messages[r.messages.length-1]; const msgs=Array.from(document.querySelectorAll('#v381RoomModal .v393RoomMsg.mine')).map(x=>({ txt:(x.querySelector('.v393RoomBubble')||{}).textContent||'', unread:(x.querySelector('.v393RoomUnread')||{}).textContent||'' })); return { last:{ role:last.role, text:last.text, seq:last.seq }, msgs }; }""")
    check('④-4 대화방에서 메시지 전송 → POST /booking-rooms/br_user1/messages · 새로 그린 내 말풍선에 읽음 숫자 1',
          sd['last']['text'] == '도착했습니다' and sd['last']['role'] == 'user' and any(m['txt'] == '도착했습니다' and m['unread'] == '1' for m in sd['msgs']), sd)
    pg4.evaluate("() => { document.querySelector('#v381RoomModal [data-v381-act=\"closeRoom\"]').click(); }"); pg4.wait_for_timeout(350)
    # 채팅 탭 목록 통일
    pg4.evaluate("() => { try { window.jbOpenMessenger({ tab: 'friends' }); } catch(e) {} }"); pg4.wait_for_timeout(900)
    pg4.evaluate("() => { var t=document.querySelector('#ch3Tabs5 .ch3-tab[data-tab=\"chats\"]') || Array.from(document.querySelectorAll('#ch3Tabs5 .ch3-tab')).find(b=>/채팅/.test(b.textContent)); if(t) t.click(); }"); pg4.wait_for_timeout(1800)
    cl = pg4.evaluate(r"""(ph0) => { const main = document.getElementById('ch3Main'); const norm = main ? main.querySelector('.ch3-room[data-rid="dm_friend1"]') : null; const bk = main ? main.querySelector('.v393BkRoomRow[data-v393-bkroom="br_user1"]') : null;
      const img = bk ? bk.querySelector('.ch3-av img') : null; const un = bk ? bk.querySelector('.ch3-unread') : null; const chip = bk ? bk.querySelector('.v393ChatChip') : null;
      const kids = main ? Array.from(main.children).map(x => x.className) : [];
      return { norm: !!norm, normTxt: norm ? norm.innerText : '', bk: !!bk, cls: bk ? bk.className : '', txt: bk ? bk.innerText : '', imgMatch: img ? img.src === ph0 : false, unread: un ? un.textContent : '', chip: chip ? { t:chip.textContent, cls:chip.className } : null,
        time: bk ? ((bk.querySelector('.ch3-time')||{}).textContent || '') : '', sub: bk ? ((bk.querySelector('.ch3-roomsub')||{}).textContent || '') : '', oldBox: !!document.getElementById('v389ChatBkRooms'), oldCls: document.querySelectorAll('.v389Cbr').length, kids, mainCls: main ? main.className : '' }; }""", PH[0])
    check('④-5 채팅 탭 목록 — 노란 테두리 예약 대화 박스 제거 · 일반 BeeChat 방(민지)과 예약 대화방(br_user1)이 같은 .ch3-room 행으로 한 목록에 섞임',
          cl['norm'] and cl['bk'] and 'ch3-room' in cl['cls'] and (not cl['oldBox']) and cl['oldCls'] == 0 and len(cl['kids']) >= 2
          and '민지' in cl['normTxt'] and '방콕 지겹소' in cl['txt'], cl)
    check('④-6 손님 화면 목록 행 — 가게 대표 사진 + 가게 이름 + 마지막 메시지·시간 + 안 읽음 빨간 배지 2 + 작은 상태 칩 "승인됨"',
          cl['imgMatch'] and cl['chip'] and cl['chip']['t'] == '승인됨' and 'approved' in cl['chip']['cls'] and cl['unread'] == '2' and cl['time'] != '' and cl['sub'] != '', cl)
    shot(pg4, 'v393_chat_list_unified_390.png')
    pg4.evaluate("() => { document.querySelector('#ch3Main .v393BkRoomRow[data-v393-bkroom=\"br_user1\"]').click(); }"); pg4.wait_for_timeout(1200)
    cl2 = pg4.evaluate("() => ({ roomOpen: !document.getElementById('v381RoomModal').hidden, rid: window.jb381.room.state().roomId, title: (document.getElementById('v393RoomTitle')||{}).textContent })")
    check('④-7 목록의 예약 대화방 행 탭 → 예약 1:1 대화방 열림(br_user1 · 방콕 지겹소)', cl2['roomOpen'] and cl2['rid'] == 'br_user1' and cl2['title'] == '방콕 지겹소', cl2)
    check('④-8 390px 유저 예약 대화 흐름 pageerror 0', len(errs4) == 0, errs4[:3])
    c4.close()

    # ========================================================================
    #  ⑤ 390px 오너 시점 — 예약 대화방(손님 실제 BeeChat 프로필) · 오너 채팅 목록 · 배지 0 숨김
    # ========================================================================
    print('\n[⑤ 390px 오너 시점 — 손님 실제 프로필 · 읽음 1 · 오너 채팅 목록 · 0건 배지 숨김]')
    c6 = new_ctx(br, 390, 844)
    pg6, errs6 = boot(c6, {'owner': True}, owner_boot=True)
    # v405: 폰 2분할은 예약 대화 칸(#v400ChatWin)이 대화방을 먼저 열어 둔다 → 분할을 풀고 그 대화방을 닫은 뒤 br_req2a 를 직접 연다
    pg6.evaluate("() => { try { if (jb402TabletDesktop.isSplit()) jb402TabletDesktop.exitSplit(true); } catch(e){} try { var rm=document.getElementById('v381RoomModal'); if (rm) { var x=rm.querySelector('[data-v381-act=\"closeRoom\"]'); if (x) x.click(); } } catch(e){} try { document.getElementById('v400ChatCloseBtn').click(); } catch(e){} }")
    pg6.wait_for_timeout(700)
    pg6.evaluate("() => { const s=window.JB_CH3_MESSENGER.getState(); s.profileCache['ac_guest_kim']={ userId:'ac_guest_kim', nickname:'김손님', avatar:{ type:'photo', fileId:'av_kim' } }; s.profileCache['ac_guest1']={ userId:'ac_guest1', nickname:'박손님', avatar:{ type:'character', character:'baseball' } }; window.jb381.room.open('br_req2a'); }"); pg6.wait_for_timeout(1400)
    ro = pg6.evaluate(r"""() => { const m = document.getElementById('v381RoomModal'); const head = m.querySelector('.v393RoomHead'); const himg = head ? head.querySelector('.ch3-av img') : null;
      const msgs = Array.from(m.querySelectorAll('.v393RoomMsg')).map(x => ({ mid:x.getAttribute('data-mid'), mine:x.classList.contains('mine'), sender:(x.querySelector('.v393RoomSender')||{}).textContent || '', unread:(x.querySelector('.v393RoomUnread')||{}).textContent || '', txt:(x.querySelector('.v393RoomBubble')||{}).textContent || '' }));
      return { open: !m.hidden, title: (document.getElementById('v393RoomTitle')||{}).textContent, avSrc: himg ? himg.src : '', avIsImg: !!himg, msgs, txt: m.innerText }; }""")
    check('⑤-1 사장님 화면 예약 대화방 — 헤더 프로필 사진 = 손님 실제 BeeChat 프로필(av_kim) · 이름 = 김손님 (고정 "손님" 라벨 아님)',
          ro['open'] and ro['title'] == '김손님' and ro['avIsImg'] and ('av_kim' in ro['avSrc'] or 'ch3/avatars' in ro['avSrc'])
          and any(x['sender'] == '김손님' for x in ro['msgs']), ro)
    ro_mm = {x['mid']: x for x in ro['msgs']}
    check('⑤-2 사장님 화면 읽음 숫자 1 — 손님이 답장(bm_k5)한 뒤의 내 말풍선 bm_k4는 읽음(0) · 마지막 내 말풍선 bm_k2도 뒤에 손님 답장이 있어 0',
          ro_mm.get('bm_k4') and ro_mm['bm_k4']['mine'] and ro_mm['bm_k4']['unread'] == '' and ro_mm.get('bm_k2') and ro_mm['bm_k2']['mine'] and ro_mm['bm_k2']['unread'] == '', ro['msgs'])
    pg6.evaluate("() => { const i=document.getElementById('v381RoomText'); i.value='한 자리 더 준비할게요'; i.dispatchEvent(new Event('input',{bubbles:true})); document.getElementById('v381RoomSend').click(); }"); pg6.wait_for_timeout(1400)
    ro2 = pg6.evaluate(r"""() => { const msgs=Array.from(document.querySelectorAll('#v381RoomModal .v393RoomMsg.mine')).map(x=>({ txt:(x.querySelector('.v393RoomBubble')||{}).textContent||'', unread:(x.querySelector('.v393RoomUnread')||{}).textContent||'' })); return { msgs }; }""")
    check('⑤-3 사장님 화면에서 메시지 전송 → 새 내 말풍선에 읽음 숫자 1 표시', any(m['txt'] == '한 자리 더 준비할게요' and m['unread'] == '1' for m in ro2['msgs']), ro2)
    shot(pg6, 'v393_room_owner_390.png')
    pg6.evaluate("() => { document.querySelector('#v381RoomModal [data-v381-act=\"closeRoom\"]').click(); }"); pg6.wait_for_timeout(350)
    # 오너 채팅 목록
    pg6.evaluate("() => { try { window.jbOpenMessenger({ tab: 'friends' }); } catch(e) {} }"); pg6.wait_for_timeout(900)
    pg6.evaluate("() => { var t=document.querySelector('#ch3Tabs5 .ch3-tab[data-tab=\"chats\"]') || Array.from(document.querySelectorAll('#ch3Tabs5 .ch3-tab')).find(b=>/채팅/.test(b.textContent)); if(t) t.click(); }"); pg6.wait_for_timeout(1500)
    # v406: 오너/포스 모드에서는 예약/문의 방이 [가게] 탭으로 분리 — [채팅] 탭에는 개인 채팅만 (예약 방 0개)
    clo_chats = pg6.evaluate("() => ({ bkRows: document.querySelectorAll('#ch3Main .v393BkRoomRow').length, personal: document.querySelectorAll('#ch3Main .ch3-room[data-rid]').length, shopTabAdded: !!document.querySelector('#ch3Tabs5 [data-v406-tab=\"shop\"]') })")
    check('⑤-4a (v406) 사장님 [채팅] 탭 = 개인 채팅만 — 예약/문의 방(.v393BkRoomRow) 0개 · 하단에 [가게] 탭 추가됨(친구|채팅|가게|단체방)',
          clo_chats['bkRows'] == 0 and clo_chats['personal'] >= 1 and clo_chats['shopTabAdded'] is True, clo_chats)
    pg6.evaluate("() => { var t=document.querySelector('#ch3Tabs5 [data-v406-tab=\"shop\"]'); if(t) t.click(); }"); pg6.wait_for_timeout(1300)
    clo = pg6.evaluate(r"""() => { const rows = Array.from(document.querySelectorAll('#ch3Main .v393BkRoomRow')).map(r => ({ rid:r.getAttribute('data-v393-bkroom'), txt:r.innerText.replace(/\n/g,' '), name:(r.querySelector('.ch3-roomtop b')||{}).textContent || '', chip:(r.querySelector('.v393ChatChip')||{}).textContent || '', chipCls:(r.querySelector('.v393ChatChip')||{}).className || '', avImg:!!r.querySelector('.ch3-av img'), avSrc:(r.querySelector('.ch3-av img')||{}).src || '', unread:(r.querySelector('.ch3-unread')||{}).textContent || '' })); return { rows, norm: !!document.querySelector('#ch3Main .ch3-room[data-rid="dm_friend1"]'), oldBox: !!document.getElementById('v389ChatBkRooms'), pending: window.jb389OwnerWin.badges.pending(), unseen: window.jb389OwnerWin.badges.unseen() }; }""")
    rk = {r['rid']: r for r in clo['rows']}
    check('⑤-4 (v406) 사장님 [가게] 탭 목록 — 손님 실제 프로필 사진·이름(김손님 등) · 승인됨/거절됨만 작은 칩 · 예약/문의 방만 모아 표시',
          (not clo['oldBox']) and len(clo['rows']) >= 3 and rk.get('br_req2a') and rk['br_req2a']['name'] == '김손님' and rk['br_req2a']['avImg'] and ('av_kim' in rk['br_req2a']['avSrc'] or 'ch3/avatars' in rk['br_req2a']['avSrc'])
          and rk.get('br_appr') and rk['br_appr']['chip'] == '승인됨' and rk.get('br_req2a')['chip'] == '' and rk.get('br_req1')['chip'] == '', rk)
    shot(pg6, 'v393_chat_list_owner_390.png')
    # 0건 배지 숨김 (W 비우고 sync)
    zero = pg6.evaluate("() => { const w=window.jb389OwnerWin; const st=w.state(); const bk=st.bookings.slice(); const un=Object.assign({}, st.msgUnseen); st.bookings=[]; st.msgUnseen={}; w.badges.sync(); const ob=document.getElementById('v389OpenWinBadge'), tb=document.getElementById('v389TabBadge'), win=document.getElementById('v389WinBadge'); const r={ obHidden:ob?ob.hidden:true, obHtml:ob?ob.innerHTML:'', tbHidden:tb?tb.hidden:true, tbHtml:tb?tb.innerHTML:'', winHidden:win?win.hidden:true }; st.bookings=bk; st.msgUnseen=un; w.badges.sync(); return r; }")
    check('⑤-5 2색 배지 둘 다 0건 → 상단·하단 배지 컨테이너 hidden + 내용 비움 (0 숨김)',
          zero['obHidden'] and zero['obHtml'] == '' and zero['tbHidden'] and zero['tbHtml'] == '' and zero['winHidden'], zero)
    check('⑤-6 390px 오너 대화·목록 흐름 pageerror 0', len(errs6) == 0, errs6[:3])
    c6.close()

    # ========================================================================
    #  ⑥ 360px 다크 오너 — 시간표 시간 입력 · 지점 탭 · 탭 3버튼
    # ========================================================================
    print('\n[⑥ 360px 다크 오너 — 시간표 10:00 잘림 0 · 상단 지점 탭 · 탭 3버튼]')
    c5 = new_ctx(br, 360, 800, dark=True)
    pg5, errs5 = boot(c5, {'owner': True}, owner_boot=True)
    pg5.evaluate("() => { window.jb381.owner.open('shp_my'); }"); pg5.wait_for_timeout(1300)
    pg5.evaluate("() => { document.querySelector('#v393OwnerTabs .v381Tab[data-tab=\"schedule\"]').click(); }"); pg5.wait_for_timeout(1500)
    o360 = pg5.evaluate(r"""() => { const ti = Array.from(document.querySelectorAll('.v381SlotRow .v381SlotTime')).map(i => { const r=i.getBoundingClientRect(); return { v:i.value, w:Math.round(r.width), cw:i.clientWidth, sw:i.scrollWidth }; });
      const bt = document.getElementById('v393BranchTabs'); const tabs = Array.from(document.querySelectorAll('#v393BranchTabs .v393BranchTab')).map(b => Math.round(b.getBoundingClientRect().height));
      const ot = Array.from(document.querySelectorAll('#v393OwnerTabs .v381Tab')).map(b => { const r=b.getBoundingClientRect(); return { t:b.textContent.trim(), y:Math.round(r.top), w:Math.round(r.width) }; });
      return { ti, docW: document.documentElement.scrollWidth, innerW: window.innerWidth, branchOver: bt.scrollWidth - bt.clientWidth, tabs, ot }; }""")
    check('⑥-1 360px 다크 오너 시간표 — 10:00 입력 칸 너비 ≥ 110px · 내부 넘침 0 · 문서 가로 넘침 0 · 탭 3버튼 같은 행 같은 너비',
          len(o360['ti']) == 3 and all(x['w'] >= 110 and x['sw'] <= x['cw'] + 1 for x in o360['ti']) and o360['docW'] <= 360
          and len(o360['ot']) == 3 and len(set(b['y'] for b in o360['ot'])) == 1 and len(set(b['w'] for b in o360['ot'])) == 1, o360)
    pg5.evaluate("() => { const l=document.getElementById('v393DayOffLabel'); if (l) l.scrollIntoView({block:'start'}); }"); pg5.wait_for_timeout(350)
    shot(pg5, 'v393_owner_schedule_360_dark.png')
    check('⑥-2 360px 다크 오너 pageerror 0', len(errs5) == 0, errs5[:2])
    c5.close()

    # ========================================================================
    #  ⑦ 추가 범위 — 호텔 · 숙박(hotel) · 기타(etc) 직접 입력(categoryLabel) · 홍보 게시판 업종
    # ========================================================================
    print('\n[⑦ 추가 범위 — 호텔·숙박 카테고리 · 기타 업종 직접 입력 · 홍보 게시판 업종]')
    check('⑦-1 정적 — v386 CATS 에 hotel(호텔 · 숙박) · catGroup hotel 분류 · v381 catOptions hotel · v160 7개 국어 호텔 라벨',
          "{ k: 'hotel', label: '호텔 · 숙박' }" in V386B and "return 'hotel';" in V386B and "CAT_KEYS = ['massage', 'hotel', 'tour', 'food', 'beauty', 'tattoo', 'suit', 'activity', 'etc']" in VB
          and all(x in v160 for x in ["'호텔 · 숙박':{ko:'호텔 · 숙박', en:'Hotel · stay', ja:'ホテル・宿泊', zh:'酒店 · 住宿', th:'โรงแรม · ที่พัก', vi:'Khách sạn · lưu trú', es:'Hotel · alojamiento'}", "'업종'"])
          and "function promoCatOf" in VB and 'categoryLabel' in VB and 'categoryLabel' in V385)
    c7 = new_ctx(br, 390, 844)
    pg7, errs7 = boot(c7, {'owner': False})
    open_booking(pg7)
    cat_home = pg7.evaluate(r"""() => { const tab = document.querySelector('#v381BkShops, #v386Home') ? document.querySelector('.v386CatTab[data-cat="hotel"]') : null; const tabs = Array.from(document.querySelectorAll('.v386CatTab')).map(b => ({ k:b.getAttribute('data-cat'), t:b.textContent.trim() })); return { tabs, hasHotel: !!tab, label: tab ? tab.textContent.trim() : '' }; }""")
    pg7.evaluate("() => { window.__MOCK.calls = []; document.querySelector('.v386CatTab[data-cat=\"hotel\"]').click(); }"); pg7.wait_for_timeout(900)
    ch1 = pg7.evaluate(r"""() => ({ cards: Array.from(document.querySelectorAll('#v381BkShops .v386Card')).map(c => c.getAttribute('data-shop')), names: Array.from(document.querySelectorAll('#v381BkShops .v386Card .v386CardName')).map(x=>x.textContent), calls: window.__MOCK.calls.filter(x => x.indexOf('/shops') >= 0), now: Array.from(document.querySelectorAll('.v386CatTab.on')).map(b=>b.getAttribute('data-cat')) })""")
    check('⑦-2 HoneyWay 상단 카테고리 탭에 [호텔 · 숙박] 추가 · 탭 클릭 시 GET /shops?city=&category=hotel 자동 분류 요청 · 호텔 가게만 표시',
          cat_home['hasHotel'] and cat_home['label'] == '호텔 · 숙박' and any(t['k'] == 'hotel' for t in cat_home['tabs'])
          and any('category=hotel' in c for c in ch1['calls']) and ch1['cards'] == ['shp_hotel'] and '방콕 리버 호텔' in ch1['names'] and ch1['now'] == ['hotel'], (cat_home, ch1))
    pg7.evaluate("() => { window.__MOCK.calls = []; document.querySelector('.v386CatTab[data-cat=\"all\"]').click(); }"); pg7.wait_for_timeout(900)
    ch2 = pg7.evaluate(r"""() => { const c = document.querySelector('#v381BkShops .v386Card[data-shop="shp_custom"]'); const lab = c ? c.querySelector('.v393CardCat') : null; return { cards: Array.from(document.querySelectorAll('#v381BkShops .v386Card')).map(x=>x.getAttribute('data-shop')), calls: window.__MOCK.calls.filter(x => x.indexOf('/shops') >= 0), labTxt: lab ? lab.textContent : '', labDisp: lab ? getComputedStyle(lab).fontSize : '', docW: document.documentElement.scrollWidth }; }""")
    check('⑦-3 전체 탭 복귀 → category 빈 값으로 재요청 · 기타(etc)+categoryLabel 가게 카드에 업종명 "렌터카" 표시',
          any(c.endswith('category=') for c in ch2['calls']) and 'shp_custom' in ch2['cards'] and ch2['labTxt'] == '렌터카' and float(str(ch2['labDisp'] or '0').replace('px', '')) >= 12 and ch2['docW'] <= 390, ch2)
    pg7.evaluate("() => { document.querySelector('#v381BkShops .v386Card[data-shop=\"shp_custom\"]').click(); }"); pg7.wait_for_timeout(1600)
    ch3 = pg7.evaluate(r"""() => { const tag = document.querySelector('#v386Detail .v393CatTag'); const r = window.jb381.util; return { tag: tag ? tag.textContent : '', cat: tag ? tag.getAttribute('data-cat') : '', hotel: r.catLabelOf({category:'hotel'}), etc: r.catLabelOf({category:'etc',categoryLabel:'렌터카'}), etcEmpty: r.catLabelOf({category:'etc'}), title: (document.getElementById('v386ShopTitle')||{}).textContent }; }""")
    check('⑦-4 상세 메타 상단 태그에 사용자가 적은 업종명 "렌터카" 표시 · 호텔 라벨 "호텔 · 숙박" · 기타 빈 라벨은 "기타"',
          ch3['tag'] == '렌터카' and ch3['cat'] == 'etc' and ch3['hotel'] == '호텔 · 숙박' and ch3['etc'] == '렌터카' and ch3['etcEmpty'] == '기타' and ch3['title'] == '방콕 렌터카', ch3)
    shot(pg7, 'v393_category_etc_detail_390.png')
    check('⑦-5 390px 유저 카테고리 흐름 pageerror 0', len(errs7) == 0, errs7[:2])
    c7.close()

    # 오너 — 카테고리 드롭다운 hotel 추가 + 기타 선택 시 직접 입력 → categoryLabel 저장
    c7o = new_ctx(br, 390, 844)
    pg7o, errs7o = boot(c7o, {'owner': True}, owner_boot=True)
    pg7o.evaluate("() => { window.jb381.owner.open('shp_my'); }"); pg7o.wait_for_timeout(1300)
    oc1 = pg7o.evaluate(r"""() => { const sel = document.getElementById('v381OBCategory'); const opts = Array.from(sel.options).map(o => ({ v:o.value, t:o.textContent })); const wrap = document.getElementById('v393CatLabelWrap'); const inp = document.getElementById('v381OBCategoryLabel'); return { opts, hasHotel: opts.some(o => o.v === 'hotel' && o.t === '호텔 · 숙박'), wrapHidden: wrap ? wrap.hidden : null, val: sel.value, inpMax: inp ? inp.getAttribute('maxlength') : '' }; }""")
    check('⑦-6 오너 기본 정보 카테고리 드롭다운에 호텔 · 숙박(hotel) 추가 · 기본(마사지) 선택 시 업종 이름 입력 칸 숨김',
          oc1['hasHotel'] and oc1['val'] == 'massage' and oc1['wrapHidden'] is True and oc1['inpMax'] == '30', oc1)
    pg7o.evaluate("() => { const s=document.getElementById('v381OBCategory'); s.value='etc'; s.dispatchEvent(new Event('change',{bubbles:true})); }"); pg7o.wait_for_timeout(300)
    oc2 = pg7o.evaluate("() => { const w=document.getElementById('v393CatLabelWrap'); const h=document.getElementById('v381OBCategory'); h.value='hotel'; h.dispatchEvent(new Event('change',{bubbles:true})); const wH=document.getElementById('v393CatLabelWrap').hidden; h.value='etc'; h.dispatchEvent(new Event('change',{bubbles:true})); const wE=document.getElementById('v393CatLabelWrap').hidden; document.getElementById('v381OBCategoryLabel').value='다이빙'; return { wEtcHidden:wE, wHotelHidden:wH, fieldVisible: !!(w && !w.hidden) }; }")
    pg7o.evaluate("() => { window.__MOCK.reqs = []; document.getElementById('v381OBBasicSave').click(); }"); pg7o.wait_for_timeout(1400)
    oc3 = pg7o.evaluate(r"""() => { const st = window.__MOCK; const put = (st.reqs||[]).filter(x => x.m === 'PUT' && x.p === '/owner/shop'); const O = window.jb381.owner.state(); return { body: put[0] ? put[0].body : null, cat: O.form.category, lab: O.form.categoryLabel, cardSmall: (document.querySelector('#v381OwnerModal .v381OwnerCard small')||{}).textContent || '', shopLab: st.shops['shp_my'].categoryLabel, storedCat: st.shops['shp_my'].category }; }""")
    check('⑦-7 [기타] 선택 시 입력 칸 노출(호텔 선택 시 숨김) · "다이빙" 입력 후 저장 → PUT /owner/shop {category:"etc", categoryLabel:"다이빙"} · 오너 카드에 "다이빙" 표시',
          oc2['wEtcHidden'] is False and oc2['wHotelHidden'] is True and oc3['body'] and oc3['body'].get('category') == 'etc' and oc3['body'].get('categoryLabel') == '다이빙'
          and oc3['cat'] == 'etc' and oc3['lab'] == '다이빙' and '다이빙' in oc3['cardSmall'] and oc3['shopLab'] == '다이빙' and oc3['storedCat'] == 'etc', (oc2, oc3))
    shot(pg7o, 'v393_owner_cat_etc_390.png')
    # 홍보 게시판 글쓰기 업종 선택 + 기타 직접 입력
    pg7o.evaluate("() => { window.jb381.promo.open(); }"); pg7o.wait_for_timeout(1200)
    pg7o.evaluate("() => { window.jb381.promo.formOpen(); }"); pg7o.wait_for_timeout(500)
    pf1 = pg7o.evaluate(r"""() => { const sel = document.getElementById('v381PfCategory'); const opts = sel ? Array.from(sel.options).map(o => ({ v:o.value, t:o.textContent })) : []; const wrap = document.getElementById('v393PfCatLabelWrap'); return { open: !document.getElementById('v381PromoForm').hidden, opts, hasHotel: opts.some(o=>o.v==='hotel' && o.t==='호텔 · 숙박'), val: sel ? sel.value : '', wrapHidden: wrap ? wrap.hidden : null, hasLabelInput: !!document.getElementById('v381PfCategoryLabel') }; }""")
    pg7o.select_option('#v381PfCategory', 'hotel'); pg7o.wait_for_timeout(250)
    pf_h = pg7o.evaluate("() => ({ hotelHidden: document.getElementById('v393PfCatLabelWrap').hidden })")
    pg7o.select_option('#v381PfCategory', 'etc'); pg7o.wait_for_timeout(250)
    pg7o.evaluate("() => { document.getElementById('v381PfName').value='방콕 렌터카'; document.getElementById('v381PfCity').value='방콕'; document.getElementById('v381PfBody').value='렌터카 대여 좋은 곳입니다'; document.getElementById('v381PfPriceText').value='1000 THB~'; document.getElementById('v381PfPrice').value='1000'; document.getElementById('v381PfCategoryLabel').value='렌터카'; window.jb381.promo.state().formPhotos = [window.__PH0 || '']; }")
    pg7o.evaluate("(ph) => { window.jb381.promo.state().formPhotos = [ph]; }", PH[0])
    pf2 = {"hotelHidden": pf_h.get('hotelHidden'), "etcHidden": pg7o.evaluate("() => document.getElementById('v393PfCatLabelWrap').hidden")}
    shot(pg7o, 'v393_promo_form_category_390.png')
    pg7o.evaluate("() => { window.__MOCK.reqs = []; document.getElementById('v381PfSubmit').click(); }"); pg7o.wait_for_timeout(1600)
    pf3 = pg7o.evaluate(r"""() => { const st = window.__MOCK; const r = (st.reqs || []).filter(x => x.m === 'POST' && x.p === '/promo-posts'); const body = r[0] ? r[0].body : {}; const grid = document.getElementById('v392PromoGrid'); const cards = grid ? Array.from(grid.querySelectorAll('.v392PromoCard')).map(c => ({ txt:c.innerText, cat:(c.querySelector('.v393PromoCat')||{}).textContent || '' })) : []; return { n:r.length, cat:body.category, lab:body.categoryLabel, keys:Object.keys(body), cards, formHidden: document.getElementById('v381PromoForm').hidden }; }""")
    check('⑦-8 홍보 글쓰기 폼에 업종 선택(호텔 · 숙박 포함) + 기타 선택 시 직접 입력 · POST /promo-posts {category:"etc", categoryLabel:"렌터카"} · 목록 카드에 업종 라벨 "렌터카"',
          pf1['open'] and pf1['hasHotel'] and pf1['val'] == 'etc' and pf1['wrapHidden'] is False and pf1['hasLabelInput'] and pf2['hotelHidden'] is True and pf2['etcHidden'] is False
          and pf3['n'] == 1 and pf3['cat'] == 'etc' and pf3['lab'] == '렌터카' and pf3['formHidden'] and any(c['cat'] == '렌터카' and '방콕 렌터카' in c['txt'] for c in pf3['cards']), (pf1, pf2, pf3))
    pg7o.evaluate("() => { var c = Array.from(document.querySelectorAll('#v392PromoGrid .v392PromoCard')).find(x => /방콕 렌터카/.test(x.innerText)); if (c) c.click(); }"); pg7o.wait_for_timeout(800)
    pf4 = pg7o.evaluate("() => { const d=document.getElementById('v392PromoDetail'); const cat=d?d.querySelector('.v393PromoCat'):null; return { open: !!(d && !d.hidden), cat: cat?cat.textContent:'', name:(document.getElementById('v392PromoDName')||{}).textContent }; }")
    check('⑦-9 홍보 글 상세에도 업종 라벨 "렌터카" 표시 (지역 배지 옆)', pf4['open'] and pf4['cat'] == '렌터카' and pf4['name'] == '방콕 렌터카', pf4)
    shot(pg7o, 'v393_promo_detail_category_390.png')
    check('⑦-10 추가 범위 390px 오너·홍보 흐름 pageerror 0', len(errs7o) == 0, errs7o[:2])
    c7o.close()
    br.close()

# ============================================================================
print('\n============================================')
print('v393 QA 결과: PASS %d · FAIL %d' % (PASS, FAIL))
if FAILS:
    print('FAIL 목록:')
    for f in FAILS: print('  - ' + f)
print('스크린샷:', SHOTS, '·', len([f for f in os.listdir(SHOTS) if f.endswith('.png')]), '장')
sys.exit(0 if FAIL == 0 else 1)
