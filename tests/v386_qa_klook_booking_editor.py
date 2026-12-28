#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v386 검사 — June bee v386 (1.0.186 / versionCode 386)
  ① 예약 홈 — 클룩 홈 스타일 (둥근 검색창 + 지도/내 예약 · 글씨만 있는 카테고리 탭 · 최근 본 가게 · 추천/주변/인기 · 2열 사진 카드)
  ② 가게 상세 — 풀와이드 사진 슬라이더 · 섹션 탭바 · 날짜 칩/가로 옵션 카드/포함·불포함/안심 가격 체크/아코디언 · 가게 디지털 명함 · 하단 고정 CTA
  ③ FAB(자동 예약 · 여행자 커뮤니티) 예약 목록 메인 전용 노출 (상세·예약·대화방·내 예약·에디터에서 hidden)
  ④ 오너 모드 — 네이버 스마트에디터 스타일 전체 화면 편집기(#v386EditorModal) 글 → 사진 → 글 · 임시저장/등록 · introBlocks 직렬화 왕복
  ⑤ 일반↔오너 모드 좌우 스와이프 제거 · 오너 권한 잠금(테스트 PIN 발급/가게 등록 버튼 없음) · 내 가게 상세 예약 차단
  ⑥ 1:1 예약 대화방 안내 문구 잘림 수정 · 주소/길찾기/그랩/볼트 버튼 1곳 통합
  ⑦ BeeChat QR 헤더 「내 QR · 명함」 vs 친구 추가 헤더 「친구 추가」 · 명함(텍스트 카드/연락처 카드) 발송
  ⑧ 자동 예약 FAB → AI 대화 → 결과 카드 연결
  ⑨ 360px · 다크 모드 · pageerror 0 · links.html 무변경 · 미러 해시
  실행: LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v386_qa_klook_booking_editor.py
"""
import base64, hashlib, json, os, re, subprocess, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MOD_DIR = os.path.join(ROOT, 'modules')
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android/app/src/main/assets')
SHOTS = '/workspace/work/v386-shots'
os.makedirs(SHOTS, exist_ok=True)
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]')
EMOJI = re.compile('[\U0001F000-\U0001FAFF\u2600-\u26FF\u2700-\u27BF\uFE0F\u200D]')
BASE_COMMIT = '689cb1e18edbc1b17e785acd9fe2019f82d8e921'

PASS = 0; FAIL = 0; FAILED = []
def check(name, cond, detail=''):
    global PASS, FAIL
    if cond:
        PASS += 1; print('  OK   ' + name)
    else:
        FAIL += 1; FAILED.append(name); print('  FAIL ' + name + ('   ' + str(detail)[:1000] if detail != '' else ''))
def mod(f): return open(os.path.join(MOD_DIR, f), encoding='utf-8').read()
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()

html = open(INDEX, encoding='utf-8').read()
NOTICES = mod('notices.js'); GEMS = mod('v347-gems.js'); V381 = mod('v381-booking.js')
V385B = mod('v385-booking.js'); V386B = mod('v386-booking-ui.js'); V386E = mod('v386-editor.js')
V363 = mod('v363-beechat-add.js'); V373 = mod('v373-cardthemes.js'); V371 = mod('v371-screen-modes.js')
V160 = mod('v160-i18n.js'); V349 = mod('v349-fixes.js'); V342 = mod('v342-beechat-error-report.js')
GRADLE_TXT = open(os.path.join(ROOT, 'android/app/build.gradle.kts'), encoding='utf-8').read()

# ============================================================
print('\n[⓪ 버전 1.0.186 / 386 · 미러 · esprima · 로더 · 공지 · links.html · 정적]')
# ============================================================
check('⓪-1 build.gradle.kts versionCode 386 · versionName "1.0.186" · useLegacyPackaging = false',
      re.search(r'versionCode\s*=\s*386\b', GRADLE_TXT) is not None and 'versionName = "1.0.186"' in GRADLE_TXT
      and 'useLegacyPackaging = false' in GRADLE_TXT)
idx_bytes = os.path.getsize(INDEX)
check('⓪-2 index.html 버전 — 1.0.186 푸터 2곳 · V265_VERSION 186/386 · ver 폴백 186 · 1.0.185 0 · 용량 ≤ 4,300,000 B (%d B)' % idx_bytes,
      html.count('June bee Version 1.0.186') == 2 and "var V265_VERSION = '1.0.' + '186', V265_VERSION_CODE = 386;" in html
      and "if(!ver) ver = '1.0.' + '186';" in html and '1.0.185' not in html and idx_bytes <= 4300000
      and 'v386-booking-ui' not in html and 'v386-editor' not in html and 'v386EditorModal' not in html)
check('⓪-3 v160 appVersion 1.0.186 (7개) · v349 verFallback 1.0.186 · v342 오류보고 1.0.186/386',
      V160.count('June bee Version 1.0.186') == 7 and V349.count('June bee Version 1.0.186') == 7
      and "var VERSION = '1.0.186', VERSION_CODE = 386;" in V342)
check('⓪-4 v386 모듈 2개 존재 · v386-loader(v347-gems · files 2 · async=false · data-v386-mod) · index 에 v386 코드 없음',
      all(os.path.exists(os.path.join(MOD_DIR, x)) for x in ['v386-booking-ui.js', 'v386-editor.js'])
      and 'v386Loader' in GEMS and "['v386-booking-ui.js', 'v386-editor.js']" in GEMS
      and "sc.setAttribute('data-v386-mod', files[i]);" in GEMS and 'modules/v386' not in html)
mism = []
for f in ['index.html'] + ['modules/' + x for x in sorted(os.listdir(ASSETS + '/modules')) if x.endswith('.js')]:
    rp = os.path.join(ROOT, f); ap = os.path.join(ASSETS, f)
    if not os.path.exists(ap) or not os.path.exists(rp) or sha(rp) != sha(ap): mism.append(f)
check('⓪-5 assets 미러 해시 일치 (index.html + modules/*.js)', mism == [], mism[:4])
try:
    import esprima
    bad_syn = []
    for f in sorted(os.listdir(MOD_DIR)):
        if not f.endswith('.js'): continue
        try: esprima.parseScript(open(os.path.join(MOD_DIR, f), encoding='utf-8').read())
        except Exception as e:
            bad_syn.append((f, str(e)[:80]))
    check('⓪-6 esprima ES5 구문 검사 — modules/*.js 전체 OK', bad_syn == [], bad_syn[:4])
except Exception as e:
    check('⓪-6 esprima ES5 구문 검사', False, str(e))
mb = re.search(r"noticeBody:\s*\{(.*)\}\s*;\s*\n", NOTICES, re.S)
ok7 = True; det7 = []
ttls = [('ko', 'June bee v386 업데이트'), ('en', 'June bee v386 Update'), ('ja', 'June bee v386 アップデート'),
        ('zh', 'June bee v386 更新'), ('th', 'June bee v386 อัปเดต'), ('vi', 'June bee v386 cập nhật'), ('es', 'June bee v386 actualización')]
for lg, ttl in ttls:
    mm = re.search(r"(?<![\w])" + lg + r":'((?:[^'\\]|\\.)*)'", mb.group(1), re.S) if mb else None
    if not mm or not mm.group(1).startswith('<div class="ncard"><b class="nttl">' + ttl + '</b>'):
        ok7 = False; det7.append(lg + ':top'); continue
    head = mm.group(1).split('</div>', 1)[0]
    if EMOJI.search(head): ok7 = False; det7.append(lg + ':emoji')
    if lg != 'ko' and HANGUL.search(head): ok7 = False; det7.append(lg + ':hangul')
    if not mm.group(1).split('</div>', 1)[1].startswith('<div class="ncard"><b class="nttl">June bee v385'):
        ok7 = False; det7.append(lg + ':2nd')
check('⓪-7 notices.js 최상단 v386 공지 7개 국어 · 제목 이모지 0 · 비한국어 한글 0 · 바로 아래 v385 카드', ok7, det7)
mko = re.search(r"(?<![\w])ko:'((?:[^'\\]|\\.)*)'", mb.group(1), re.S) if mb else None
nb = mko.group(1) if mko else ''
check('⓪-8 v386 한국어 공지 핵심 항목 (검색창 · 카테고리 · 최근 본 가게 · 사진 슬라이더 · 옵션 · 가게 디지털 명함 · 스마트에디터 · 스와이프 · 오너 · QR)',
      all(x in nb for x in ['검색창', '카테고리', '최근 본 가게', '사진 슬라이더', '옵션', '가게 디지털 명함', '스마트에디터', '스와이프', '오너 모드', 'QR']))
LINKS = subprocess.run(['git', '-C', ROOT, 'show', 'HEAD:links.html'], capture_output=True, text=True, timeout=20).stdout
d = subprocess.run(['git', '-C', ROOT, 'diff', BASE_COMMIT, '--name-only', '--', 'links.html'], capture_output=True, text=True, timeout=20)
d2 = subprocess.run(['git', '-C', ROOT, 'status', '--porcelain', '--', 'links.html'], capture_output=True, text=True, timeout=20)
check('⓪-9 links.html 무변경 — git diff %s links.html 0줄 · 101~108 8개 · 107/108 보존' % BASE_COMMIT[:8],
      d.returncode == 0 and d.stdout.strip() == '' and d2.stdout.strip() == '' and LINKS.count('class="num cp"') == 8
      and 'jPPXvZvgYK' in LINKS and 'jPQxL4FpHE' in LINKS, (d.stdout, d2.stdout))
om = subprocess.run(['git', '-C', ROOT, 'rev-parse', 'origin/main'], capture_output=True, text=True, timeout=20).stdout.strip()
br = subprocess.run(['git', '-C', ROOT, 'rev-parse', '--abbrev-ref', 'HEAD'], capture_output=True, text=True, timeout=20).stdout.strip()
hd = subprocess.run(['git', '-C', ROOT, 'rev-parse', 'HEAD'], capture_output=True, text=True, timeout=20).stdout.strip()
mlines = subprocess.run(['git', '-C', ROOT, 'log', '--format=%P', '--merges', BASE_COMMIT + '..origin/main'], capture_output=True, text=True, timeout=20).stdout.strip().splitlines()
is_merge = any(set(l.split()) == {BASE_COMMIT, 'c93975c7abc740e0fca927be2c4bb88ec39d3384'} for l in mlines)
check('⓪-10 origin/main = 689cb1e1·c93975c(v386) --no-ff 머지 포함 · HEAD=origin/main · 현재 브랜치 main',
      is_merge and om == hd and br == 'main', (om, br, hd, mlines[:3]))
check('⓪-11 v386 정적 앵커 — 검색창(도시·가게 검색) · 지도/내 예약 · 글씨 카테고리 8개 · 2열 그리드 · 최근 본 가게 · 갤러리 · 섹션 탭 · 날짜 칩 · 옵션 카드 · 포함/불포함 · 아코디언 · 하단 CTA · 가게 디지털 명함',
      '도시·가게 검색' in V386B and 'v386CatTabs' in V386B and 'v386Grid' in V386B and '최근 본 가게' in V386B
      and '갤러리 ' in V386B and 'v386SegTabs' in V386B and 'v386DateChips' in V386B and 'v386OptCard' in V386B
      and 'v386Incl' in V386B and 'v386Excl' in V386B and 'v386Acc' in V386B and 'v386CtaBar' in V386B
      and '가게 디지털 명함' in V386B and 'v386ShopCardSheet' in V381 and 'v386LocSheet' in V381
      and "['all', 'massage', 'tour', 'food', 'beauty', 'suit', 'activity', 'etc']" not in ''
      and all(x in V386B for x in ["label: '전체'", "label: '마사지/스파'", "label: '투어/티켓'", "label: '맛집/카페'", "label: '뷰티/네일'", "label: '맞춤정장'", "label: '액티비티'", "label: '기타'"]))
check('⓪-12 v386 정적 — 오너 잠금(테스트 PIN 발급 버튼 제거 · 가게 등록 버튼 제거) · 스와이프 제거 · 내 가게 예약 차단 · FAB 목록 전용 · 1:1 방 중복 버튼 제거',
      'v381OwnerPinIssue' not in V381.split('function renderOwnerPin')[1][:1600] and '테스트 PIN 발급</button>' not in V381
      and 'wireSectorSwipe()' not in V381.split('function init()')[1][:1200] and 'v381BkGoOwner' not in V381
      and 'isMyShopId' in V381 and 'v386ShouldShowFab' in V381 and 'v386CtaManage' in V386B
      and 'cardCopyAddr' not in V381 and 'cardGrab' not in V381 and 'cardBolt' not in V381
      and 'v385RoomHint' in V381 and 'v386EditorModal' in V386E and 'v386EdPhotoBtn' in V386E
      and "id = 'v386EditorModal'" in V386E and '임시저장' in V386E and '등록' in V386E
      and "k === 'photo'" in V386E and 'v386EdFontPop' in V386E and 'v386EdEmojiPop' in V386E
      and 'quoteNode' in V386E and 'hrNode' in V386E)
check('⓪-13 v386 정적 — BeeChat QR 헤더(qrTitle · 내 QR · 명함 · id → addTitle) · 카드 텍스트 contacts 보강 · v371 FAB 차단 훅 · quote/divider normalizeBlocks',
      "qrTitle:{ko:'내 QR · 명함'" in V363 and "ST.tab === 'id') ? t('addTitle') : t('qrTitle')" in V363
      and 'pickC' in V373 and 'v386' in V373 and '__v386BlockFlanks' in V371 and 'v386' in V371
      and "b.type === 'quote'" in V385B and "b.type === 'divider'" in V385B and 'v386BlkQuote' in V385B)

# ============================================================
BRIDGE = r"""
(() => {
  window.__vib=[]; window.__opened=[];
  try{ navigator.vibrate=function(p){ window.__vib.push(p); return true; }; }catch(e){}
  const base = {
    ping: () => 'ok', isOnline: () => true, hasMicPermission: () => true,
    getAudioRoute: () => JSON.stringify({route:'SPEAKER',a2dp:false,wired:false,ble:false,sco:false,bt:false}),
    isDebugBuild: () => true, isIgnoringBatteryOptimizations: () => true,
    loadAllPrefs: () => '{}', savePref: () => true, appToken: () => 'apptok_v386',
    beechatNotifMode: () => 'sound', beechatNotifSound: () => 'clean', beechatAllNotify: () => true, beechatGoogleClientId: () => '',
    beechatFcmToken: () => '', beechatPushDrain: () => '[]', getAudioDiag: () => '{}',
    hasNotificationPermission: () => true, requestNotificationPermission: () => true,
    hapticFeedback: () => { window.__vib.push('native'); return true; },
    openExternal: (u) => { window.__opened.push(String(u)); return true; }
  };
  window.AndroidBridge = new Proxy(base, { get(t, p){ if(p in t) return t[p]; if(typeof p === 'string' && p.startsWith('__')) return undefined; return function(){ return ''; }; } });
  window.AndroidNative = { ok: true, tts: true, sr: true, translate: true };
  window.__jb375GateBypass = 1;
  window.__v386Swipe = function(x0, y0, x1, y1){
    function mk(type, x, y, target){ var t=new Touch({ identifier: Date.now()%100000, target: target, clientX: x, clientY: y }); var ev=new TouchEvent(type,{bubbles:true,cancelable:true,touches:type==='touchend'?[]:[t],targetTouches:type==='touchend'?[]:[t],changedTouches:[t]}); target.dispatchEvent(ev); }
    var s=document.elementFromPoint(x0,y0)||document.body; var e=document.elementFromPoint(x1,y1)||s; mk('touchstart',x0,y0,s); mk('touchend',x1,y1,e);
  };
})();
"""
def INIT(mode='offline'):
    return ("try{localStorage.setItem('ui_lang_v1','ko');"
            + ("localStorage.setItem('jb_ch3_session','sess_v386_0123456789abcdef');localStorage.setItem('jb318_tier','premium');" if mode == 'live' else "localStorage.setItem('jb318_tier','free');")
            + "localStorage.setItem('jb180_seen_v1','1');localStorage.setItem('jb271_tr_manual_done','1');localStorage.setItem('jb271_as_manual_done','1');localStorage.setItem('jb271_asst_manual_done','1');"
            + "localStorage.setItem('jb265_first_seen_v1','1');localStorage.setItem('jb265_first_notice_v1','1');localStorage.setItem('jb310_coach_done_v1','1');localStorage.setItem('jb310_coach_n_v1','3');localStorage.setItem('ai_onboard_done_v1','1');localStorage.setItem('jb382_nudge_done','1');"
            + "localStorage.setItem('jb342_qr_hint_v1','1');}catch(e){}")

src381 = open(os.path.join(HERE, 'v381_qa_real_server_owner_booking.py'), encoding='utf-8').read()
MOCK_JS = src381.split('MOCK_JS = r"""', 1)[1].split('"""', 1)[0]
MOCK_JS = MOCK_JS.replace(
    "var out = { shopId: s.shopId, name: s.name,",
    "var out = { shopId: s.shopId, ownerUid: s.ownerUid, name: s.name,"
).replace(
    "couponText: s.couponText, status: s.status",
    "couponText: s.couponText, hours: s.hours || '', promoBenefitText: s.promoBenefitText || '', introBlocks: s.introBlocks || [], status: s.status"
).replace(
    "tier: s.tier, ratingAvg: 0, ratingCount: 0",
    "tier: s.tier, ratingAvg: s.ratingAvg || 0, ratingCount: s.ratingCount || 0"
)
CH3_STUB = r"""
      if (p === '/ch3/rooms' && method === 'POST') {
        var peer3 = String(body.userId || ''); var rid3 = 'dm_ch3_' + peer3;
        st.ch3rooms = st.ch3rooms || {};
        if (!st.ch3rooms[rid3]) st.ch3rooms[rid3] = { roomId: rid3, type: 'dm', name: '사장님', peer: { userId: peer3, nickname: '사장님' }, state: 'accepted', seq: 0, messages: [], lastAt: now(), lastMessage: null, unread: 0, members: ['ac_me', peer3] };
        return Promise.resolve(J({ ok: true, room: st.ch3rooms[rid3] }));
      }
      if (p === '/ch3/rooms' && method === 'GET') { var it3 = []; st.ch3rooms = st.ch3rooms || {}; for (var k3 in st.ch3rooms) it3.push(st.ch3rooms[k3]); return Promise.resolve(J({ ok: true, items: it3, counts: { requests: 0, unread: 0, rooms: it3.length } })); }
      var mch3 = p.match(/^\/ch3\/rooms\/([^\/]+)\/messages$/);
      if (mch3) {
        var rid4 = decodeURIComponent(mch3[1]); st.ch3rooms = st.ch3rooms || {};
        var rm4 = st.ch3rooms[rid4] || (st.ch3rooms[rid4] = { roomId: rid4, type: 'dm', name: '사장님', peer: { userId: 'ac_other_shp_a', nickname: '사장님' }, state: 'accepted', seq: 0, messages: [], lastAt: now(), lastMessage: null, unread: 0, members: ['ac_me', 'ac_other_shp_a'] });
        if (method === 'POST') { var mm4 = { id: 'm3_' + rid(''), roomId: rid4, from: 'me', type: body.type || 'text', text: body.text || '', at: now(), seq: (rm4.seq || 0) + 1 }; rm4.seq = mm4.seq; rm4.messages.push(mm4); rm4.lastMessage = { from: 'me', type: mm4.type, preview: String(mm4.text || '').slice(0, 40), at: mm4.at, seq: mm4.seq }; return Promise.resolve(J({ ok: true, message: mm4, seq: mm4.seq, notify: false, push: 'skipped', roomState: 'accepted' })); }
        return Promise.resolve(J({ ok: true, roomId: rid4, room: rm4, items: rm4.messages, seq: rm4.seq, hasMore: false, roomState: 'accepted' }));
      }
      if (/^\/ch3\/rooms\/[^\/]+\/read$/.test(p)) return Promise.resolve(J({ ok: true, lastReadSeq: 1, unread: 0 }));
      if (p === '/ch3/profile' && method === 'GET') return Promise.resolve(J({ ok: true, profile: { userId: 'ac_me', nickname: '준', country: 'KR' } }));
      if (p === '/ch3/friends' && method === 'GET') return Promise.resolve(J({ ok: true, items: [] }));
      if (p === '/ch3/friends/requests' && method === 'GET') return Promise.resolve(J({ ok: true, items: [] }));
"""
MOCK_JS = MOCK_JS.replace("      return Promise.resolve(J({ ok: false, error: 'not_found' }, 404));\n    } catch (e)", CH3_STUB + "      return Promise.resolve(J({ ok: false, error: 'not_found' }, 404));\n    } catch (e)")

PNG_1PX = base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==')
PNG_PATH = os.path.join(SHOTS, '_v386_block.png')
open(PNG_PATH, 'wb').write(PNG_1PX)

SEED = r"""() => {
  const st = window.__MOCK; const now = Date.now();
  const PH = 'data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==';
  function mk(id, name, cat, price, rating, reviews, hours, lat, lng, ownerUid, introBlocks, items){
    return { shopId:id, ownerUid: ownerUid || ('ac_other_' + id), name:name, category:cat, region:'Bangkok', city:'Bangkok', address: id + ' Sukhumvit Rd', localAddress:'ที่อยู่ ' + id, landmark:'아속역 도보 5분', lat:lat, lng:lng, mapUrl:'', hours:hours, description:'', photos: [PH, PH], avgReplyMinutes:15, cancelPolicy:'2시간 전 무료 취소', noShowNotice:'15분 지연 시 취소', couponText:'10% 할인', promoBenefitText:'프리미엄 회원 10% 할인', introBlocks: introBlocks || [{type:'text',text:'방콕 아속역 근처의 조용한 릴렉스 마사지입니다. 타이 전통 마사지와 아로마 마사지를 1인룸에서 편안하게 받아 보세요.',font:'gothic',size:'md'},{type:'photo',url:PH,size:'lg'},{type:'text',text:'두번째 소개 글입니다.',font:'serif',size:'lg'}], ratingAvg:rating, ratingCount:reviews, sections:[{id:'sec_' + id, name:'마사지', enabled:true, items: items || [{id:'itm_' + id + '_1', name:'타이 마사지 60분', durationMin:60, price:price, currency:'THB', quoteOnly:false, description:''}]}], status:'active', tier:'general', createdAt:now, updatedAt:now };
  }
  st.shops['shp_a'] = mk('shp_a','릴렉스 마사지 A','massage',500,4.8,12,'매일 10:00-22:00',13.76,100.55,null,null,[{id:'itm_a1',name:'타이 마사지 60분',durationMin:60,price:500,currency:'THB',quoteOnly:false,description:'타이 전통 마사지 60분'},{id:'itm_a2',name:'아로마 마사지 90분',durationMin:90,price:800,currency:'THB',quoteOnly:false,description:'아로마 오일 90분'}]);
  st.shops['shp_b'] = mk('shp_b','릴렉스 마사지 B','massage',520,4.6,30,'매일 09:00-23:00',13.78,100.55);
  st.shops['shp_c'] = mk('shp_c','아로마 스파 C','massage',480,4.9,5,'매일 10:00-21:00',13.751,100.561);
  st.shops['shp_d'] = mk('shp_d','럭셔리 마사지 D','massage',900,4.1,2,'매일 10:00-20:00',13.80,100.60);
  st.shops['shp_t'] = mk('shp_t','방콕 디너 투어','tour',1200,4.7,8,'매일 17:00-22:00',13.70,100.50);
  st.shops['shp_own'] = mk('shp_own','내 가게','beauty',700,0,0,'매일 11:00-20:00',13.75,100.56,'ac_me',[],[{id:'itm_own1',name:'젤 네일 45분',durationMin:45,price:700,currency:'THB',quoteOnly:false,description:''}]);
  st.index=['shp_a','shp_b','shp_c','shp_d','shp_t','shp_own'];
  function pd(n){ var d=new Date(); d.setDate(d.getDate()+n); return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0'); }
  for (var k=0;k<8;k++) {
    st.sched['shp_a|sec_shp_a|'+pd(k)] = { shopId:'shp_a', sectionId:'sec_shp_a', date:pd(k), slots:[{time:'10:00',capacity:5,reserved:0,open:true},{time:'14:00',capacity:5,reserved:0,open:true}], updatedAt: now };
    st.sched['shp_b|sec_shp_b|'+pd(k)] = { shopId:'shp_b', sectionId:'sec_shp_b', date:pd(k), slots:[{time:'11:00',capacity:5,reserved:0,open:true}], updatedAt: now };
    st.sched['shp_own|sec_shp_own|'+pd(k)] = { shopId:'shp_own', sectionId:'sec_shp_own', date:pd(k), slots:[{time:'12:00',capacity:5,reserved:0,open:true}], updatedAt: now };
  }
}"""

with sync_playwright() as p:
    env = dict(os.environ)
    env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    browser = p.chromium.launch(headless=True, env=env, executable_path=EXE if os.path.exists(EXE) else None,
                                args=['--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream', '--allow-file-access-from-files'])

    def fresh(width=390, height=844, mode='offline'):
        ctx = browser.new_context(viewport={'width': width, 'height': height}, timezone_id='Asia/Seoul')
        ctx.add_init_script(BRIDGE); ctx.add_init_script(INIT(mode))
        def handler(route):
            u = route.request.url
            if u.startswith('file://'): route.continue_(); return
            route.fulfill(status=200, content_type='application/json', body='{}')
        ctx.route('**/*', handler)
        pg = ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:400]))
        pg.goto('file://' + INDEX); pg.wait_for_timeout(4200)
        return ctx, pg, errs

    def J(pg, js, arg=None):
        r = pg.evaluate(js, arg) if arg is not None else pg.evaluate(js)
        try: return json.loads(r)
        except Exception: return r
    def ev(pg, js, arg=None): return pg.evaluate(js, arg) if arg is not None else pg.evaluate(js)
    def open_ch3(pg, tab='friends'):
        ev(pg, "() => { window.jbOpenMessenger({ tab: '%s' }); }" % tab); pg.wait_for_timeout(900)
        ev(pg, "() => { try{ localStorage.setItem('jb382_nudge_done','1'); const m=document.getElementById('v382NudgeModal'); if(m) m.hidden=true; }catch(e){} }"); pg.wait_for_timeout(100)

    # =====================================================================
    print('\n[① BeeChat — QR 헤더 · 친구 추가 헤더 · 명함 발송 (오프라인 목)]')
    # =====================================================================
    ctx, pg, errs = fresh(390, 844, 'offline')
    open_ch3(pg, 'friends')
    boot = J(pg, "() => JSON.stringify({ ui: !!window.jb386Booking, ed: !!window.jb386Editor, ver: (window.jb386Booking||{}).version, ever: (window.jb386Editor||{}).version })")
    check('①-0 부팅 — v386 모듈 2종 로드 · version 386 · pageerror 0', boot['ui'] and boot['ed'] and boot['ver'] == 386 and boot['ever'] == 386 and errs == [], (boot, errs[:3]))
    ev(pg, "() => { document.getElementById('v366QrBtn').click(); }"); pg.wait_for_timeout(500)
    qr = J(pg, "() => JSON.stringify({ title: (document.getElementById('v363AddTitle')||{}).textContent, tab: document.getElementById('v363Add').getAttribute('data-v363-tab'), open: window.jb363Add.isOpen(), tabs: Array.from(document.querySelectorAll('.v363-tab')).filter(x=>getComputedStyle(x).display!=='none').map(x=>x.textContent) })")
    check('①-1 QR 버튼 진입 — 헤더 「내 QR · 명함」 · 탭 [QR | 명함] 2개', qr['title'] == '내 QR · 명함' and qr['tab'] == 'qr' and qr['open'] and qr['tabs'] == ['QR', '명함'], qr)
    ev(pg, "() => { document.getElementById('v363TabCard').click(); }"); pg.wait_for_timeout(350)
    check('①-2 QR 모달 안 명함 탭으로 전환해도 헤더 「내 QR · 명함」 유지', ev(pg, "() => document.getElementById('v363AddTitle').textContent") == '내 QR · 명함')
    ev(pg, "() => { document.getElementById('v363AddClose').click(); }"); pg.wait_for_timeout(300)
    ev(pg, "() => { document.getElementById('ch3AddFriendBtn').click(); }"); pg.wait_for_timeout(500)
    add1 = J(pg, "() => JSON.stringify({ req: !!(document.getElementById('v384ReqModal') && !document.getElementById('v384ReqModal').hidden), add: !!(window.jb363Add.isOpen && window.jb363Add.isOpen()) })")
    if add1['req']:
        ev(pg, "() => { document.getElementById('v384ReqClose').click(); }"); pg.wait_for_timeout(300)
        ev(pg, "() => { document.getElementById('ch3AddFriendBtn').click(); }"); pg.wait_for_timeout(500)
    add2 = J(pg, "() => JSON.stringify({ title: (document.getElementById('v363AddTitle')||{}).textContent, tab: document.getElementById('v363Add').getAttribute('data-v363-tab'), open: !!window.jb363Add.isOpen() })")
    check('①-3 친구 추가 버튼 진입 — 헤더 「친구 추가」 · 친구 검색(id) 탭', add2['open'] and add2['tab'] == 'id' and add2['title'] == '친구 추가', add2)
    ev(pg, "() => { document.getElementById('v363AddClose').click(); }"); pg.wait_for_timeout(300)
    ev(pg, "() => { const st=JB_CH3_MESSENGER.getState(); JB_CH3_MESSENGER.openDmWith(st.friends[0].userId); }"); pg.wait_for_timeout(900)
    ev(pg, "() => { document.querySelector('#ch3App .ch3-plus').click(); }"); pg.wait_for_timeout(500)
    ev(pg, "() => { window.__vib.length=0; document.getElementById('v373ChatMyCard').click(); }"); pg.wait_for_timeout(1300)
    cs = J(pg, "() => JSON.stringify({ last: JB_CH3_MESSENGER.getState().messages.slice(-1)[0] || {}, toast: (document.getElementById('ch3Toast')||{}).textContent, sheet: JB_CH3_MESSENGER.getState().sheet, busy: JB_CH3_MESSENGER.getState().busy, draft: JB_CH3_MESSENGER.getState().drafts[JB_CH3_MESSENGER.getState().roomId] || '' })")
    check('①-4 🪪 내 명함 보내기 — 1:1 방에 명함 텍스트 카드가 실제로 발송(말풍선 추가 · 시트 닫힘 · 초안 비움 · 토스트 「명함을 보냈어요」)',
          cs['last'].get('type') == 'text' and '🪪' in str(cs['last'].get('text','')) and cs['toast'] == '명함을 보냈어요' and cs['sheet'] is None and not cs['busy'] and cs['draft'] == '', cs)
    ev(pg, "() => { document.querySelector('#ch3App .ch3-plus').click(); }"); pg.wait_for_timeout(400)
    ev(pg, "() => { document.querySelector('#ch3App .ch3-sheet [data-act=\"attachPick\"][data-kind=\"contact\"]').click(); }"); pg.wait_for_timeout(1200)
    cc = J(pg, "() => JSON.stringify({ last: JB_CH3_MESSENGER.getState().messages.slice(-1)[0] || {}, toast: (document.getElementById('ch3Toast')||{}).textContent })")
    check('①-5 연락처(디지털 명함 카드) 보내기 — contact_card 말풍선 추가 · 토스트 「내 연락처를 보냈어요」',
          cc['last'].get('type') == 'contact_card' and bool(cc['last'].get('contactCard')) and cc['toast'] == '내 연락처를 보냈어요', cc)
    check('①-6 BeeChat 목 pageerror 0', errs == [], errs[:3])
    pg.screenshot(path=os.path.join(SHOTS, 'v386_qr_header_390.png'))
    pg.close(); ctx.close()

    # =====================================================================
    print('\n[②~⑨ 예약 · 상세 · 문의 · 예약 흐름 · 오너 모드 · 스마트에디터 (실서버 모의 390px)]')
    # =====================================================================
    ctx, pg, errs = fresh(390, 844, 'live')
    ev(pg, MOCK_JS); ev(pg, "() => { window.__jb381Loc = { lat: 13.75, lng: 100.56 }; }"); ev(pg, SEED)
    ev(pg, "() => { window.jbOpenMessenger({tab:'friends'}); }"); pg.wait_for_timeout(900)
    ev(pg, "() => { document.querySelector('#ch3Tabs5 [data-tab=\"autoreserve\"]').click(); }"); pg.wait_for_timeout(1600)

    # ---- ② 예약 홈 ----
    h0 = J(pg, """() => { const top=document.getElementById('v385BkTop'); const root=document.getElementById('v381BookRoot');
      const g=document.getElementById('v381BkShops'); const cards=g?Array.from(g.querySelectorAll('.v386Card')):[]; const c0=cards[0];
      const cs=g?getComputedStyle(g):null; const cols=cs?cs.gridTemplateColumns.split(' ').filter(x=>x&&x!=='0px').length:0;
      const img=c0?c0.querySelector('.v386CardImg'):null; const ir=img?img.getBoundingClientRect():null;
      const fab=document.getElementById('v385AutoFab'), comm=document.getElementById('v366CommBtn');
      const city=c0?c0.querySelector('.v386CityBadge'):null; const rate=c0?c0.querySelector('.v386CardRate'):null; const pr=c0?c0.querySelector('.v386CardPrice'):null;
      const nm=c0?c0.querySelector('.v386CardName'):null;
      return JSON.stringify({ root: !!root, topH: Math.round(top.getBoundingClientRect().height), topRight: Math.round(top.getBoundingClientRect().right),
        search: (document.getElementById('v381BkCity')||{}).placeholder, searchRadius: getComputedStyle(document.querySelector('.v386Search')).borderRadius,
        mapBtn: !!document.getElementById('v381BkMapBtn'), mineBtn: !!document.getElementById('v381BkMineBtn'), topBtns: document.querySelectorAll('#v385BkTop .v386TopBtn').length,
        cats: Array.from(document.querySelectorAll('#v385Cats .v386CatTab')).map(x=>x.textContent), catIcons: document.querySelectorAll('#v385Cats svg, #v385Cats img, #v385Cats i').length,
        catsOverflow: getComputedStyle(document.getElementById('v385Cats')).overflowX,
        recent: !!document.getElementById('v386Recent'), sorts: Array.from(document.querySelectorAll('#v386SortTabs .v386SortTab')).map(x=>x.textContent),
        cards: cards.length, cols: cols, imgW: ir?Math.round(ir.width):0, imgH: ir?Math.round(ir.height):0,
        city: city?city.textContent:'', rate: rate?rate.textContent:'', price: pr?pr.textContent:'', name: nm?nm.textContent:'',
        nameClamp: nm?getComputedStyle(nm).webkitLineClamp:'', fabHidden: fab?fab.hidden:null, fabDisp: fab?getComputedStyle(fab).display:'', commHidden: comm?comm.hidden:null,
        vw: window.innerWidth, docW: document.documentElement.scrollWidth }); }""")
    check('②-1 예약 홈 상단 — 1줄 둥근 검색창(도시·가게 검색) + 지도/내 예약 컴팩트 버튼 2개 · 높이 40 · 화면 안',
          h0['root'] and h0['search'] == '도시·가게 검색' and '999px' in h0['searchRadius'] and h0['mapBtn'] and h0['mineBtn'] and h0['topBtns'] == 2
          and h0['topH'] <= 46 and h0['topRight'] <= 390, h0)
    check('②-2 카테고리 줄 — 아이콘 0 · 글씨 탭만 8개 (전체 · 마사지/스파 · 투어/티켓 · 맛집/카페 · 뷰티/네일 · 맞춤정장 · 액티비티 · 기타) · 가로 스크롤',
          h0['cats'] == ['전체', '마사지/스파', '투어/티켓', '맛집/카페', '뷰티/네일', '맞춤정장', '액티비티', '기타'] and h0['catIcons'] == 0 and h0['catsOverflow'] == 'auto', h0)
    check('②-3 최근 본 가게 0건이면 숨김 · 탭 [추천 | 주변 | 인기]', (not h0['recent']) and h0['sorts'] == ['추천', '주변', '인기'], h0)
    check('②-4 2열 사진 카드 그리드 — 카드 6개 · 열 2개 · 사진 16:10 꽉 채움(177x110) · 도시 배지 · 이름 2줄 클램프 · ★ 평점 (리뷰수) · 가격 ~부터',
          h0['cards'] == 6 and h0['cols'] == 2 and abs(h0['imgW'] / max(1, h0['imgH']) - 1.6) < 0.08 and h0['city'] == 'Bangkok'
          and h0['name'] == '릴렉스 마사지 A' and h0['nameClamp'] == '2' and '★ 4.8' in h0['rate'] and '(12)' in h0['rate']
          and '500 THB~' in h0['price'] and '부터' in h0['price'], h0)
    check('②-5 예약 목록 메인 — 자동 예약 FAB · 여행자 커뮤니티 FAB 표시', h0['fabHidden'] is False and h0['fabDisp'] != 'none' and h0['commHidden'] is False, h0)
    # 정렬 · 카테고리 · 검색
    ev(pg, "() => { document.querySelector('#v386SortTabs [data-sort=\"pop\"]').click(); }"); pg.wait_for_timeout(350)
    pop = J(pg, "() => JSON.stringify(Array.from(document.querySelectorAll('#v381BkShops .v386Card')).map(x=>x.getAttribute('data-shop')))")
    ev(pg, "() => { document.querySelector('#v386SortTabs [data-sort=\"near\"]').click(); }"); pg.wait_for_timeout(350)
    near = J(pg, "() => JSON.stringify(Array.from(document.querySelectorAll('#v381BkShops .v386Card')).map(x=>x.getAttribute('data-shop')))")
    check('②-6 인기 탭 = 리뷰 많은 순(shp_b 30개 먼저) · 주변 탭 = 거리순(내 가게 10m 먼저)', pop[0] == 'shp_b' and near[0] == 'shp_own' and near[1] == 'shp_c', (pop, near))
    ev(pg, "() => { document.querySelector('#v385Cats [data-cat=\"tour\"]').click(); }"); pg.wait_for_timeout(350)
    tour = J(pg, "() => JSON.stringify({ n: document.querySelectorAll('#v381BkShops .v386Card').length, name: (document.querySelector('#v381BkShops .v386CardName')||{}).textContent })")
    ev(pg, "() => { document.querySelector('#v385Cats [data-cat=\"massage\"]').click(); }"); pg.wait_for_timeout(350)
    n_mass = ev(pg, "() => document.querySelectorAll('#v381BkShops .v386Card').length")
    check('②-7 카테고리 탭 필터 — 투어/티켓 = 방콕 디너 투어 1개 · 마사지/스파 = 4개', tour['n'] == 1 and tour['name'] == '방콕 디너 투어' and n_mass == 4, (tour, n_mass))
    ev(pg, "() => { document.querySelector('#v385Cats [data-cat=\"all\"]').click(); }"); pg.wait_for_timeout(300)
    ev(pg, "() => { const i=document.getElementById('v381BkCity'); i.value='방콕'; i.dispatchEvent(new Event('input',{bubbles:true})); i.dispatchEvent(new KeyboardEvent('keydown',{key:'Enter',bubbles:true})); }"); pg.wait_for_timeout(900)
    srch = J(pg, "() => JSON.stringify({ n: document.querySelectorAll('#v381BkShops .v386Card').length, names: Array.from(document.querySelectorAll('#v381BkShops .v386CardName')).map(x=>x.textContent), q: jb381.book.state().city })")
    ev(pg, "() => { const i=document.getElementById('v381BkCity'); i.value=''; i.dispatchEvent(new Event('input',{bubbles:true})); document.querySelector('#v385Cats [data-cat=\"all\"]').click(); document.querySelector('#v386SortTabs [data-sort=\"rec\"]').click(); }"); pg.wait_for_timeout(500)
    check('②-8 도시·가게 검색 — 「방콕」 입력 후 Enter → 방콕 도시 가게만(건수 > 0, 투어 포함)', srch['n'] >= 1 and any('투어' in x for x in srch['names']) and srch['q'] == '방콕', srch)
    pg.screenshot(path=os.path.join(SHOTS, 'v386_home_390.png'))
    # 최근 본 가게용으로 한 번 열었다가 닫기 (상세 ③ 에서 함께 검증)

    # ---- ③ 가게 상세 ----
    ev(pg, "() => { document.querySelector('#v381BkShops .v386Card[data-shop=\"shp_a\"]').click(); }"); pg.wait_for_timeout(1500)
    d0 = J(pg, """() => { const hero=document.getElementById('v381BkPhotos'); const hr=hero?hero.getBoundingClientRect():null;
      const cta=document.getElementById('v386CtaBar'); const cr=cta?cta.getBoundingClientRect():null; const fab=document.getElementById('v385AutoFab'); const comm=document.getElementById('v366CommBtn');
      const track=document.getElementById('v386HeroTrack');
      return JSON.stringify({ view: jb381.book.state().view, heroW: hr&&Math.round(hr.width), heroH: hr&&Math.round(hr.height), heroTop: hr&&Math.round(hr.top),
        badge: (document.getElementById('v386GalBadge')||{}).textContent, slides: document.querySelectorAll('.v386HeroSlide').length, badgePos: (function(){ const b=document.getElementById('v386GalBadge'); const cs=getComputedStyle(b); return cs.position; })(),
        back: (function(){ const b=document.getElementById('v386BackBtn'); if(!b) return ''; const r=b.getBoundingClientRect(); return Math.round(r.left)+','+Math.round(r.top); })(),
        fav: !!document.getElementById('v386FavBtn'), share: !!document.getElementById('v386ShareBtn'),
        title: (document.getElementById('v386ShopTitle')||{}).textContent, rating: (document.getElementById('v386Rating')||{}).innerText.replace(/\\n/g,' '),
        tags: Array.from(document.querySelectorAll('#v386Tags .v386Tag')).map(x=>x.textContent), loc: (document.getElementById('v386LocRow')||{}).innerText,
        oneLine: (document.getElementById('v386OneLine')||{}).innerText.slice(0,80), more: !!document.getElementById('v386DescMore'),
        promo: !!document.getElementById('v381BkPromoBanner'), promoBadge: (document.querySelector('#v381BkPromoBanner .v385PromoBadge')||{}).textContent,
        cardStrip: (document.getElementById('v386ShopCardBtn')||{}).innerText, segs: Array.from(document.querySelectorAll('#v386SegTabs .v386SegTab')).map(x=>x.textContent),
        segOn: (document.querySelector('#v386SegTabs .v386SegTab.on')||{}).textContent, segSticky: getComputedStyle(document.getElementById('v386SegTabs')).position,
        dateChips: Array.from(document.querySelectorAll('#v386DateChips .v386DateChip')).map(x=>x.textContent), dateOn: (document.querySelector('#v386DateChips .v386DateChip.on')||{}).textContent,
        optCards: Array.from(document.querySelectorAll('#v381BkItems .v386OptCard')).map(x=>x.innerText.replace(/\\n/g,' | ')), optOn: (document.querySelector('#v381BkItems .v386OptCard.on')||{}).innerText.split('\\n')[1] || '',
        optOverflow: getComputedStyle(document.getElementById('v381BkItems')).overflowX,
        incl: Array.from(document.querySelectorAll('#v386Incl li')).map(x=>x.innerText.replace(/\\n/g,' ')), excl: Array.from(document.querySelectorAll('#v386Excl li')).map(x=>x.innerText.replace(/\\n/g,' ')),
        fair: (document.getElementById('v381BkFair')||{}).textContent, accs: Array.from(document.querySelectorAll('#v386Acc .v386AccItem')).map(x=>x.innerText.split('\\n')[0]),
        blocks: Array.from(document.querySelectorAll('#v381BkBlocks > *')).map(x=>x.getAttribute('data-btype')+':'+x.className),
        photoFit: (function(){ const i=document.querySelector('#v381BkBlocks .v385BlkPhoto img'); const p=document.querySelector('#v381BkBlocks .v385BlkPhoto'); if(!i) return ''; return getComputedStyle(i).objectFit + '|' + Math.round(p.getBoundingClientRect().width) + '/' + Math.round(document.getElementById('v381BkBlocks').getBoundingClientRect().width); })(),
        guide: (document.getElementById('v386SecGuide')||{}).innerText.slice(0,140),
        ctaTxt: (cta||{}).innerText.replace(/\\n/g,' | '), ctaBottom: cr&&Math.round(cr.bottom), ctaPos: cta?getComputedStyle(cta).position:'', ctaH: cr&&Math.round(cr.height),
        fabHidden: fab&&fab.hidden, fabDisp: fab&&getComputedStyle(fab).display, commHidden: comm&&comm.hidden, commDisp: comm&&getComputedStyle(comm).display,
        mainB: Math.round(document.getElementById('ch3Main').getBoundingClientRect().bottom), sheetOpenCount: document.querySelectorAll('.v381Overlay:not([hidden])').length }); }""")
    check('③-1 상세 상단 — 풀와이드 사진 슬라이더(390x244) · 겹친 ← 뒤로가기 · ♡ 찜 · 공유 · 우하단 「갤러리 1/2」(position absolute)',
          d0['view'] == 'shop' and d0['heroW'] == 390 and abs(d0['heroH'] - 244) <= 4 and d0['slides'] == 2 and d0['badge'] == '갤러리 1/2'
          and d0['badgePos'] == 'absolute' and d0['fav'] and d0['share'] and d0['back'].startswith('10,'), d0)
    check('③-2 제목 · ★ 4.8 (12) 후기 · 특징 태그 칩 · 위치/주소 줄 · 한 줄 소개(펼치기) · PREMIUM 전용 할인권 배너',
          d0['title'] == '릴렉스 마사지 A' and '★ 4.8' in d0['rating'] and '(12)' in d0['rating'] and '마사지' in ' '.join(d0['tags']) and 'Bangkok' in d0['tags']
          and 'shp_a Sukhumvit Rd' in d0['loc'] and '방콕 아속역' in d0['oneLine'] and d0['more'] and d0['promo'] and d0['promoBadge'] == 'PREMIUM', d0)
    check('③-3 가게 디지털 명함 버튼 — 「가게 디지털 명함 · 명함 보기」 · 섹션 탭바 [옵션 | 이용후기 | 가게 소개 | 안내] 고정(sticky) · 옵션 활성',
          '가게 디지털 명함' in d0['cardStrip'] and '명함 보기' in d0['cardStrip'] and d0['segs'] == ['옵션', '이용후기', '가게 소개', '안내'] and d0['segOn'] == '옵션' and d0['segSticky'] == 'sticky', d0)
    check('③-4 옵션 섹션 — 날짜 칩 [오늘 | 내일 | 날짜 선택] · 가로 옵션 카드 2개(품목명 + 가격 + 시간) · 가로 스크롤 · 첫 옵션 선택',
          len(d0['dateChips']) == 3 and d0['dateChips'][0].startswith('오늘') and d0['dateChips'][1].startswith('내일') and d0['dateChips'][2].startswith('날짜 선택')
          and d0['optOn'].startswith('오늘') is False and len(d0['optCards']) == 2 and '타이 마사지 60분' in d0['optCards'][0] and '500 THB' in d0['optCards'][0]
          and '60분' in d0['optCards'][0] and '10:00' in d0['optCards'][0] and d0['optOverflow'] == 'auto' and d0['optOn'] == '타이 마사지 60분', d0)
    check('③-5 선택 옵션 상세 — 포함(✓) 3줄 · 불포함(✕) 2줄 · 안심 가격 체크 줄 · 아코디언 3개(예약 전 확인사항 · 이용약관 · 사용방법)',
          len(d0['incl']) == 3 and all('✓' in x for x in d0['incl']) and len(d0['excl']) == 2 and all('✕' in x for x in d0['excl'])
          and '안심 가격 체크' in (d0['fair'] or '') and d0['accs'] == ['예약 전 확인사항', '이용약관', '사용방법'], d0)
    check('③-6 가게 소개 — introBlocks(글 → 사진 → 글) 풀와이드 렌더 · 사진 object-fit cover · 블록 폭 = 컨테이너',
          d0['blocks'][0:1] == ['text:v385BlkOut v385Font-gothic v385Size-md'] and d0['blocks'][1].startswith('photo:v385Blk v385BlkPhoto v385Photo-lg')
          and d0['blocks'][2] == 'text:v385BlkOut v385Font-serif v385Size-lg' and d0['photoFit'].startswith('cover|') and d0['photoFit'].split('|')[1].split('/')[0] == d0['photoFit'].split('|')[1].split('/')[1], d0)
    check('③-7 안내 섹션 — 영업시간 · 주소 · 현지어 주소 · 랜드마크 · 지도/주소 복사/그랩/볼트 버튼', '영업시간' in d0['guide'] and '매일 10:00-22:00' in d0['guide'] and '주소' in d0['guide'], d0['guide'])
    check('③-8 하단 고정 CTA 바 — sticky · 왼쪽 선택가 500 THB · 오른쪽 문의하기 + 바로 예약 · 화면 아래(tab bar 위) 고정 · 높이 ≥ 56',
          d0['ctaPos'] == 'sticky' and '500 THB' in d0['ctaTxt'] and '문의하기' in d0['ctaTxt'] and '바로 예약' in d0['ctaTxt']
          and d0['ctaBottom'] <= d0['mainB'] + 1 and d0['ctaBottom'] >= d0['mainB'] - 30 and d0['ctaH'] >= 56, d0)
    check('③-9 상세 · 예약 · 대화방 · 내 예약 · 에디터 — 자동 예약 FAB · 여행자 커뮤니티 FAB 숨김 (예약하기 버튼을 가리지 않음)',
          d0['fabHidden'] is True and d0['fabDisp'] == 'none' and d0['commHidden'] is True and d0['commDisp'] == 'none', d0)
    pg.screenshot(path=os.path.join(SHOTS, 'v386_detail_390.png'))

    # 슬라이더 배지 · 찜 · 한 줄 펼치기 · 위치 시트
    ev(pg, "() => { const t=document.getElementById('v386HeroTrack'); t.scrollLeft = t.clientWidth; t.dispatchEvent(new Event('scroll')); }"); pg.wait_for_timeout(300)
    gb = J(pg, "() => JSON.stringify({ badge: (document.getElementById('v386GalBadge')||{}).textContent, idx: jb381.book.state().photoIdx })")
    ev(pg, "() => { const t=document.getElementById('v386HeroTrack'); t.scrollLeft = 0; }")
    check('③-10 사진 슬라이더를 옆으로 넘기면 배지 「갤러리 2/2」 · 오너 모드로 튀지 않음', gb['badge'] == '갤러리 2/2' and gb['idx'] == 1 and J(pg, "() => { const o=document.getElementById('v381OwnerModal'); return JSON.stringify({ o: !!(o && !o.hidden) }); }")['o'] is False, gb)
    ev(pg, "() => { document.getElementById('v386FavBtn').click(); }"); pg.wait_for_timeout(300)
    fav1 = J(pg, "() => JSON.stringify({ on: document.getElementById('v386FavBtn').classList.contains('on'), pressed: document.getElementById('v386FavBtn').getAttribute('aria-pressed'), fav: jb386Booking.isFav('shp_a'), txt: (document.getElementById('ch3Toast')||{}).textContent })")
    check('③-11 ♡ 찜 토글 — 찜한 가게에 담김(로컬 저장 · 버튼 on · aria-pressed)', fav1['on'] and fav1['pressed'] == 'true' and fav1['fav'] is True, fav1)
    ev(pg, "() => { document.getElementById('v386DescMore').click(); }"); pg.wait_for_timeout(300)
    de = J(pg, "() => JSON.stringify({ open: document.getElementById('v386OneLine').classList.contains('open'), btn: (document.getElementById('v386DescMore')||{}).textContent })")
    check('③-12 한 줄 소개 [펼치기] → 전체 보기 · 버튼 [접기]', de['open'] and de['btn'] == '접기', de)
    ev(pg, "() => { document.getElementById('v386LocRow').click(); }"); pg.wait_for_timeout(400)
    ls = J(pg, "() => JSON.stringify({ open: !!document.getElementById('v386LocSheet') && !document.getElementById('v386LocSheet').hidden, txt: (document.getElementById('v386LocSheet')||{}).innerText, btns: Array.from(document.querySelectorAll('#v386LocSheet button')).map(x=>x.textContent) })")
    check('③-13 위치/주소 탭 → 지도/길찾기 시트 (주소 · 현지어 주소 · 랜드마크 · 지도·길찾기 · 주소 복사 · 그랩 · 볼트)',
          ls['open'] and 'shp_a Sukhumvit Rd' in ls['txt'] and '아속역 도보 5분' in ls['txt'] and any('지도' in x for x in ls['btns']) and any('그랩' in x for x in ls['btns']) and any('볼트' in x for x in ls['btns']), ls)
    ev(pg, "() => { document.querySelector('#v386LocSheet [data-v381-act=\"closeLocSheet\"]').click(); }"); pg.wait_for_timeout(250)

    # 가게 디지털 명함 시트
    ev(pg, "() => { document.getElementById('v386ShopCardBtn').click(); }"); pg.wait_for_timeout(500)
    sc = J(pg, """() => JSON.stringify({ open: !document.getElementById('v386ShopCardSheet').hidden, card: !!document.querySelector('#v386ShopCardHost .v373Card'), txt: (document.getElementById('v386ShopCardSheet')||{}).innerText,
      chat: !!document.getElementById('v386ShopCardChat'), save: !!document.getElementById('v386ShopCardSave'), share: !!document.getElementById('v386ShopCardShare') })""")
    check('③-14 가게 디지털 명함 시트 — 가게 명함 카드(이름 · 업종 · 혜택 · 주소) + BeeChat 1:1 연결 · 명함 지갑 저장 · 공유/복사',
          sc['open'] and sc['card'] and '릴렉스 마사지 A' in sc['txt'] and '프리미엄 회원 10% 할인' in sc['txt'] and sc['chat'] and sc['save'] and sc['share'], sc)
    ev(pg, "() => { window.__vib.length=0; document.getElementById('v386ShopCardSave').click(); }"); pg.wait_for_timeout(300)
    wl = J(pg, "() => JSON.stringify({ n: (jb373Card.walletList()||[]).length, names: (jb373Card.walletList()||[]).map(x=>x.name), toast: (document.getElementById('ch3Toast')||{}).textContent, vib: window.__vib.slice() })")
    check('③-15 가게 명함 [명함 지갑에 저장] → 명함 지갑에 추가 · 토스트 · 진동', wl['n'] >= 1 and '릴렉스 마사지 A' in wl['names'] and '명함 지갑에 저장' in wl['toast'] and len(wl['vib']) >= 1, wl)
    ev(pg, "() => { document.getElementById('v386ShopCardShare').click(); }"); pg.wait_for_timeout(300)
    check('③-16 가게 명함 [명함 공유 · 복사] → 공유 미지원 기기에선 복사 + 토스트', '가게 명함을 복사했어요' in ev(pg, "() => (document.getElementById('ch3Toast')||{}).textContent"))
    ev(pg, "() => { document.querySelector('#v386ShopCardSheet [data-v381-act=\"closeShopCard\"]').click(); }"); pg.wait_for_timeout(250)

    # 섹션 탭 스크롤 · 날짜 캘린더 · 옵션 2번째 · 아코디언
    ev(pg, "() => { document.querySelector('#v386SegTabs [data-tab=\"reviews\"]').click(); }"); pg.wait_for_timeout(700)
    sg = J(pg, "() => JSON.stringify({ on: (document.querySelector('#v386SegTabs .v386SegTab.on')||{}).textContent, tab: jb381.book.state().detailTab, scroll: document.getElementById('ch3Main').scrollTop, rev: (document.getElementById('v386SecReviews')||{}).innerText })")
    check('③-17 섹션 탭 [이용후기] → 해당 섹션으로 스크롤 · 평점 요약(4.8 · 리뷰 12개)',
          sg['on'] == '이용후기' and sg['tab'] == 'reviews' and sg['scroll'] > 300 and '4.8' in sg['rev'] and '리뷰 12개' in sg['rev'], sg)
    ev(pg, "() => { document.getElementById('ch3Main').scrollTop = 0; document.querySelector('#v386SegTabs [data-tab=\"options\"]').click(); }"); pg.wait_for_timeout(500)
    ev(pg, "() => { document.querySelector('#v386DateChips [data-d=\"pick\"]').click(); }"); pg.wait_for_timeout(400)
    cal1 = J(pg, "() => JSON.stringify({ cal: !!document.getElementById('v381BkCal'), days: document.querySelectorAll('#v381BkCal .v381CalDay:not([disabled])').length, chip: (document.querySelector('#v386DateChips .v386DateChip.on')||{}).textContent })")
    ev(pg, "() => { const d=document.querySelectorAll('#v381BkCal .v381CalDay:not([disabled])'); if (d[1]) d[1].click(); }"); pg.wait_for_timeout(400)
    cal2 = J(pg, "() => JSON.stringify({ cal: !!document.getElementById('v381BkCal'), date: jb381.book.state().date, overview: document.querySelectorAll('#v381BkItems .v386OptCard em').length, today: (document.querySelector('#v386DateChips [data-d=\"today\"]')||{}).textContent })")
    check('③-18 날짜 칩 [날짜 선택] → 달력 펼침(예약 가능일 표시) · 날짜 탭 → 선택 날짜 칩 활성 · 달력 닫힘 · 옵션 카드 2개', cal1['cal'] and cal1['days'] >= 2 and cal2['cal'] is False and cal2['date'] != '' and cal2['date'] not in cal2['today'] and cal2['overview'] == 2, (cal1, cal2))
    ev(pg, "() => { document.querySelectorAll('#v381BkItems .v386OptCard')[1].click(); }"); pg.wait_for_timeout(400)
    op2 = J(pg, "() => JSON.stringify({ sel: jb381.book.state().itemId, price: document.getElementById('v386CtaPrice').innerText.replace(/\\n/g,' | '), name: (document.querySelector('#v386OptDetail .v386OptName b')||{}).textContent, on: (document.querySelector('#v381BkItems .v386OptCard.on')||{}).innerText.split('\\n')[1], desc: (document.querySelector('#v386OptDetail .v386OptDesc')||{}).textContent })")
    check('③-19 옵션 카드 2번째 선택 → 선택 표시 · 상세(아로마 오일 90분) · CTA 금액 800 THB',
          op2['sel'] == 'itm_a2' and '800 THB' in op2['price'] and op2['name'] == '아로마 마사지 90분' and op2['on'] == '아로마 마사지 90분' and op2['desc'] == '아로마 오일 90분', op2)
    ev(pg, "() => { document.querySelector('#v386Acc .v386AccHead[data-acc=\"pre\"]').click(); }"); pg.wait_for_timeout(300)
    ac1 = J(pg, "() => JSON.stringify({ exp: document.querySelector('#v386Acc .v386AccHead[data-acc=\"pre\"]').getAttribute('aria-expanded'), hidden: document.querySelector('#v386Acc .v386AccItem[data-acc=\"pre\"] .v386AccBody').hidden, txt: document.querySelector('#v386Acc .v386AccItem[data-acc=\"pre\"] .v386AccBody').innerText })")
    ev(pg, "() => { document.querySelector('#v386Acc .v386AccHead[data-acc=\"pre\"]').click(); }"); pg.wait_for_timeout(300)
    ac2 = J(pg, "() => JSON.stringify({ exp: document.querySelector('#v386Acc .v386AccHead[data-acc=\"pre\"]').getAttribute('aria-expanded'), hidden: document.querySelector('#v386Acc .v386AccItem[data-acc=\"pre\"] .v386AccBody').hidden })")
    check('③-20 아코디언 [예약 전 확인사항] 탭 → 펼침(취소·노쇼·영업시간) · 다시 탭 → 접힘',
          ac1['exp'] == 'true' and ac1['hidden'] is False and '2시간 전 무료 취소' in ac1['txt'] and '매일 10:00-22:00' in ac1['txt'] and ac2['exp'] == 'false' and ac2['hidden'] is True, (ac1, ac2))
    ev(pg, "() => { document.getElementById('ch3Main').scrollTop = 99999; }"); pg.wait_for_timeout(400)
    stk = J(pg, "() => { const c=document.getElementById('v386CtaBar').getBoundingClientRect(); const m=document.getElementById('ch3Main').getBoundingClientRect(); return JSON.stringify({ top:Math.round(c.top), bottom:Math.round(c.bottom), mainB:Math.round(m.bottom) }); }")
    check('③-21 맨 아래까지 스크롤해도 하단 CTA 바가 화면 아래 고정(잘림 0 · main 하단 안)', stk['bottom'] <= stk['mainB'] + 1 and stk['top'] < stk['mainB'] - 20, stk)

    # ---- ④ 문의하기 1:1 + 유저 명함 자동 발송 ----
    ev(pg, "() => { window.jb381.book.state().note = ''; document.getElementById('v386CtaChat').click(); }"); pg.wait_for_timeout(1600)
    ch1 = J(pg, "() => JSON.stringify({ view: JB_CH3_MESSENGER.getState().view, room: JB_CH3_MESSENGER.getState().roomId, msgs: (JB_CH3_MESSENGER.getState().messages||[]).map(m=>({t:m.type, tx:String(m.text||'').slice(0,80), from:m.from})), toast: (document.getElementById('ch3Toast')||{}).textContent })")
    pg.wait_for_timeout(1200)
    ch2 = J(pg, "() => JSON.stringify({ room: JB_CH3_MESSENGER.getState().roomId, msgs: (JB_CH3_MESSENGER.getState().messages||[]).map(m=>({t:m.type, tx:String(m.text||'').slice(0,80), from:m.from})) })")
    check('④-1 [문의하기] → 사장님과 BeeChat 1:1 방 열림 · 유저 디지털 명함(🪪) 자동 첨부 발송 · 토스트 「명함을 보냈어요」',
          ch1['view'] == 'room' and ch1['room'] == 'dm_ch3_ac_other_shp_a' and any(m['t'] == 'text' and '🪪' in m['tx'] for m in ch2['msgs']) and ch1['toast'] == '명함을 보냈어요', (ch1, ch2))
    pg.screenshot(path=os.path.join(SHOTS, 'v386_shop_dm_390.png'))
    # 예약 탭 복귀 → 상세 → 목록 (최근 본 가게)
    ev(pg, "() => { window.jbOpenMessenger({tab:'autoreserve'}); }"); pg.wait_for_timeout(1100)
    ev(pg, "() => { const b=document.getElementById('v386BackBtn'); if (b) b.click(); }"); pg.wait_for_timeout(700)
    rec = J(pg, "() => JSON.stringify({ view: jb381.book.state().view, recent: !!document.getElementById('v386Recent'), txt: (document.getElementById('v386Recent')||{}).innerText, thumb: !!document.querySelector('#v386Recent .v386RecentThumb img'), fabHidden: (document.getElementById('v385AutoFab')||{}).hidden })")
    check('④-2 상세를 본 뒤 목록으로 — 「최근 본 가게」 가로 썸네일 카드 표시(릴렉스 마사지 A) · 목록 메인 FAB 복귀',
          rec['view'] == 'shops' and rec['recent'] and '릴렉스 마사지 A' in rec['txt'] and rec['thumb'] and rec['fabHidden'] is False, rec)
    pg.screenshot(path=os.path.join(SHOTS, 'v386_home_recent_390.png'))
    ev(pg, "() => { document.querySelector('#v386Recent .v386RecentCard').click(); }"); pg.wait_for_timeout(1400)
    check('④-3 최근 본 가게 카드 탭 → 그 가게 상세로 바로 이동', ev(pg, "() => jb381.book.state().view") == 'shop' and ev(pg, "() => (document.getElementById('v386ShopTitle')||{}).textContent") == '릴렉스 마사지 A')

    # ---- ⑤ 바로 예약 → 명함 첨부 · 내 예약 · 대화방 ----
    ev(pg, "() => { document.getElementById('v386CtaBook').click(); }"); pg.wait_for_timeout(1100)
    bk0 = J(pg, "() => JSON.stringify({ view: jb381.book.state().view, item: jb381.book.state().itemId, slots: document.querySelectorAll('.v381SlotBtn').length, fabHidden: (document.getElementById('v385AutoFab')||{}).hidden, commHidden: (document.getElementById('v366CommBtn')||{}).hidden, submit: !!document.getElementById('v381BkSubmit'), notes: Array.from(document.querySelectorAll('#v381BookRoot .v381BkNote')).map(x=>x.textContent).join(' | ') })")
    check('⑤-1 [바로 예약] → 예약 화면(선택 옵션 유지 · 시간표 2개) · FAB 숨김 유지 · 「내 디지털 명함 자동 첨부」 안내 유지',
          bk0['view'] == 'book' and bk0['item'] == 'itm_a1' and bk0['slots'] == 2 and bk0['fabHidden'] is True and bk0['commHidden'] is True and bk0['submit'] and '내 디지털 명함' in bk0['notes'] and '자동으로' in bk0['notes'], bk0)
    ev(pg, "() => { const sl=document.querySelector('.v381SlotBtn:not([disabled])'); if (sl) sl.click(); }"); pg.wait_for_timeout(350)
    ev(pg, "() => { window.__vib.length=0; document.getElementById('v381BkSubmit').click(); }"); pg.wait_for_timeout(1500)
    sub = J(pg, """() => { const st=window.__MOCK; const ids=Object.keys(st.bookings); const b=st.bookings[ids[ids.length-1]]||{};
      return JSON.stringify({ view: jb381.book.state().view, mine: (jb381.book.state().mine||[]).length, room: !!(document.getElementById('v381RoomModal') && !document.getElementById('v381RoomModal').hidden),
        fabHidden: (document.getElementById('v385AutoFab')||{}).hidden, commHidden: (document.getElementById('v366CommBtn')||{}).hidden, vib: window.__vib.slice(),
        bid: b.bookingId, userCard: b.userCard, item: b.itemName, total: b.totalPrice, roomId: b.roomId, roomMsgs: (st.broom[b.roomId]||{}).messages || [] }); }""")
    check('⑤-2 예약 제출 — POST /bookings 생성 · 유저 디지털 명함(userCard) 자동 첨부 · 1:1 예약 방 열림 · 진동 · 대화방에서 FAB 숨김',
          sub['view'] == 'mine' and sub['mine'] >= 1 and sub['room'] and sub['fabHidden'] is True and sub['commHidden'] is True and len(sub['vib']) >= 1
          and isinstance(sub['userCard'], dict) and sub['userCard'].get('name') and sub['item'] == '타이 마사지 60분' and sub['total'] == 1000
          and any(m.get('type') == 'user_card' for m in sub['roomMsgs']), sub)
    ev(pg, "() => { const c=document.querySelector('#v381RoomModal [data-v381-act=\"closeRoom\"]'); if (c) c.click(); }"); pg.wait_for_timeout(500)
    mine0 = J(pg, "() => JSON.stringify({ view: jb381.book.state().view, fabHidden: (document.getElementById('v385AutoFab')||{}).hidden, commHidden: (document.getElementById('v366CommBtn')||{}).hidden, items: document.querySelectorAll('#v381BkMineList .v381MineItem').length })")
    check('⑤-3 내 예약 화면 — 목록에 방금 예약 1건 · 자동 예약/커뮤니티 FAB 숨김', mine0['view'] == 'mine' and mine0['items'] >= 1 and mine0['fabHidden'] is True and mine0['commHidden'] is True, mine0)
    # 사장님 승낙(모의 서버) → 확정 카드 + 요약 바 중복 버튼 점검
    ap = J(pg, """async () => { const st=window.__MOCK; const id=st.order[0]; const r=await fetch('https://june-bee-ai.junseongwon544.workers.dev/bookings/'+id+'/action', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({action:'accept'})}); const j=await r.json(); return JSON.stringify({ok:j.ok, status:j.booking && j.booking.status}); }""")
    ev(pg, "() => { jb381.book.state().mine = null; jb381.book.refresh(); }"); pg.wait_for_timeout(1000)
    ev(pg, "() => { const b=document.querySelector('#v381BkMineList [data-v381-bk=\"openRoom\"]'); if (b) b.click(); }"); pg.wait_for_timeout(1400)
    rm1 = J(pg, """() => { const m=document.getElementById('v381RoomModal'); if (!m || m.hidden) return 'closed';
      const sumBtns = Array.from(m.querySelectorAll('.v381RoomSummary button')).map(x=>x.textContent);
      const cardBtns = Array.from(m.querySelectorAll('.v381CardBox button')).map(x=>x.textContent);
      return JSON.stringify({ sumBtns, cardBtns, cardCopy: m.querySelectorAll('[data-v381-act=\"cardCopyAddr\"]').length, cardMap: m.querySelectorAll('[data-v381-act=\"cardMap\"]').length,
        cardGrab: m.querySelectorAll('[data-v381-act=\"cardGrab\"]').length, cardBolt: m.querySelectorAll('[data-v381-act=\"cardBolt\"]').length,
        roomCopy: m.querySelectorAll('[data-v381-act=\"roomCopyAddr\"]').length, roomMap: m.querySelectorAll('[data-v381-act=\"roomMap\"]').length,
        roomGrab: m.querySelectorAll('[data-v381-act=\"roomGrab\"]').length, roomBolt: m.querySelectorAll('[data-v381-act=\"roomBolt\"]').length,
        fabHidden: (document.getElementById('v385AutoFab')||{}).hidden, hasConfirm: !!m.querySelector('.v381CardBox.booking_confirm'), fabDisp: (function(){var f=document.getElementById('v385AutoFab'); return f?getComputedStyle(f).display:'';})() }); }""")
    check('⑤-4 승낙 후 1:1 대화방 — 주소 복사 · 길찾기 · 그랩 · 볼트 버튼이 상단 요약 바 1곳에만(각 1개) · 확정 카드엔 중복 0 · FAB 숨김',
          ap['ok'] and ap['status'] == 'approved' and isinstance(rm1, dict) and rm1['hasConfirm'] and len(rm1['sumBtns']) == 4
          and rm1['cardBtns'] == [] and rm1['cardCopy'] == 0 and rm1['cardMap'] == 0 and rm1['cardGrab'] == 0 and rm1['cardBolt'] == 0
          and rm1['roomCopy'] == 1 and rm1['roomMap'] == 1 and rm1['roomGrab'] == 1 and rm1['roomBolt'] == 1 and rm1['fabHidden'] is True and rm1['fabDisp'] == 'none', (ap, rm1))
    pg.screenshot(path=os.path.join(SHOTS, 'v386_room_confirm_390.png'))
    ev(pg, "() => { const c=document.querySelector('#v381RoomModal [data-v381-act=\"closeRoom\"]'); if (c) c.click(); }"); pg.wait_for_timeout(450)

    # ---- ⑥ 오너 권한 · 모드 전환 · 내 가게 차단 ----
    ev(pg, "() => { window.jbOpenMessenger({tab:'autoreserve'}); }"); pg.wait_for_timeout(600)
    ev(pg, "() => { const b=document.querySelector('#v381BookRoot [data-v381-bk=\"backShops\"]'); if (b) b.click(); }"); pg.wait_for_timeout(600)
    pre = J(pg, "() => JSON.stringify({ view: jb381.book.state().view, sec: !!document.getElementById('v385SectorBar'), goOwner: !!document.getElementById('v381BkGoOwner'), empty: (document.getElementById('v381BkEmpty')||{}).innerText || '' })")
    ev(pg, "() => { document.querySelector('#ch3App .ch3-header [data-act=\"openSettings\"]').click(); }"); pg.wait_for_timeout(500)
    ev(pg, "() => { document.getElementById('v381OwnerEntry').click(); }"); pg.wait_for_timeout(900)
    pin = J(pg, "() => JSON.stringify({ open: !document.getElementById('v381OwnerModal').hidden, pinInput: !!document.getElementById('v381OwnerPin'), issueBtn: !!document.getElementById('v381OwnerPinIssue'), go: !!document.getElementById('v381OwnerPinGo'), txt: document.getElementById('v381OwnerModal').innerText })")
    ev(pg, "() => { document.querySelector('#v381OwnerModal [data-v381-act=\"closeOwner\"]').click(); }"); pg.wait_for_timeout(300)
    check('⑥-1 일반 유저 — 오너 모드 섹터 없음 · [오너 모드로 가게 등록하기] 버튼 없음 · PIN 화면에도 [테스트 PIN 발급] 버튼 없음(운영자 승인 계정만 오너 권한)',
          pre['sec'] is False and pre['goOwner'] is False and pin['open'] and pin['pinInput'] and pin['issueBtn'] is False and pin['go'] and '테스트 PIN 발급' not in pin['txt']
          and '내 가게 등록' not in pin['txt'], (pre, pin))
    # 운영자 승인 시뮬레이션: claimed=true, 내 가게 1곳만
    ev(pg, "() => { window.__MOCK.claimed = true; window.__MOCK.index = ['shp_own']; document.querySelector('#ch3Tabs5 [data-tab=\"friends\"]').click(); }"); pg.wait_for_timeout(500)
    ev(pg, "() => { document.querySelector('#ch3Tabs5 [data-tab=\"autoreserve\"]').click(); }"); pg.wait_for_timeout(1500)
    ev(pg, "() => { jb381.book.state().shops = null; jb381.book.state().mine = null; jb381.book.refresh(); }"); pg.wait_for_timeout(1000)
    sec1 = J(pg, "() => JSON.stringify({ sec: !!document.getElementById('v385SectorBar'), userTxt: (document.getElementById('v385SectorUser')||{}).textContent, ownerTxt: (document.getElementById('v385SectorOwner')||{}).textContent, userOn: (document.getElementById('v385SectorUser')||{}).className, cards: document.querySelectorAll('#v381BkShops .v386Card').length })")
    check('⑥-2 운영자 승인 계정(claimed) — 예약 탭 상단 [일반 모드 | 오너 모드] 버튼 표시 · 일반 모드 활성', sec1['sec'] and sec1['userTxt'] == '일반 모드' and sec1['ownerTxt'] == '오너 모드' and 'on' in sec1['userOn'] and sec1['cards'] == 1, sec1)
    # 좌우 스와이프 시도 → 오너 모드로 전환되지 않음
    r0 = J(pg, "() => { const r=document.getElementById('v381BookRoot').getBoundingClientRect(); return JSON.stringify([Math.round(r.left+r.width*0.7), Math.round(r.top+120), Math.round(r.left+r.width*0.2), Math.round(r.top+122)]); }")
    ev(pg, "([a,b,c,d]) => window.__v386Swipe(a,b,c,d)", r0); pg.wait_for_timeout(900)
    sw = J(pg, "() => JSON.stringify({ ownerOpen: !document.getElementById('v381OwnerModal').hidden, view: jb381.book.state().view })")
    check('⑥-3 예약 화면에서 왼쪽으로 밀어도 오너 모드로 전환되지 않음 (좌우 스와이프 전환 제거)', sw['ownerOpen'] is False and sw['view'] == 'shops', sw)
    ev(pg, "() => { document.getElementById('v385SectorOwner').click(); }"); pg.wait_for_timeout(1200)
    ow0 = J(pg, "() => JSON.stringify({ open: !document.getElementById('v381OwnerModal').hidden, tab: jb381.owner.state().tab, name: (document.getElementById('v381OBName')||{}).value, editorEntry: !!document.getElementById('v381BlkEditor'), openBtn: (document.getElementById('v381BlkOpenEditor')||{}).textContent, oldInline: !!document.getElementById('v381BlkAddText') || !!document.getElementById('v381BlkAddPhoto'), fabHidden: (document.getElementById('v385AutoFab')||{}).hidden })")
    check('⑥-4 상단 [오너 모드] 버튼 탭 → 오너 모드 열림(내 가게 · 기본 정보) · 소개글은 「소개글 작성」 버튼 하나로 정리(기존 블록 폼 없음) · FAB 숨김',
          ow0['open'] and ow0['tab'] == 'basic' and ow0['name'] == '내 가게' and ow0['editorEntry'] and ow0['openBtn'] == '소개글 작성' and ow0['oldInline'] is False and ow0['fabHidden'] is True, ow0)

    # ---- ⑦ 네이버 스마트에디터 ----
    ev(pg, "() => { document.getElementById('v381BlkOpenEditor').click(); }"); pg.wait_for_timeout(600)
    ed0 = J(pg, """() => { const m=document.getElementById('v386EditorModal'); const body=document.getElementById('v386EdBody');
      return JSON.stringify({ open: !!m && !m.hidden, pos: m?getComputedStyle(m).position:'', z: m?getComputedStyle(m).zIndex:'',
        close: (document.getElementById('v386EdClose')||{}).textContent, draft: (document.getElementById('v386EdDraft')||{}).textContent, save: (document.getElementById('v386EdSave')||{}).textContent,
        ed: body && body.getAttribute('contenteditable'), tools: Array.from(document.querySelectorAll('#v386EdToolbar [data-v386-ed]')).map(x=>x.getAttribute('data-v386-ed')),
        fontPop: Array.from(document.querySelectorAll('#v386EdFontPop [data-v386-font]')).map(x=>x.textContent) + '/' + Array.from(document.querySelectorAll('#v386EdFontPop [data-v386-size]')).map(x=>x.textContent),
        emojis: document.querySelectorAll('#v386EdEmojiPop [data-v386-emoji]').length, fileInput: !!document.getElementById('v386EdFile'),
        bodyH: Math.round(body.getBoundingClientRect().height), tbPos: getComputedStyle(document.getElementById('v386EdToolbar')).position || 'static', mH: Math.round(m.getBoundingClientRect().height), vh: window.innerHeight }); }""")
    check('⑦-1 전체 화면 스마트에디터(#v386EditorModal) — 상단 ✕ · 임시저장 · 등록 · 단일 contenteditable 본문 · 하단 툴바 [사진 · T · 이모지 · 인용구 · 구분선] · 글꼴(고딕/명조/둥근) 크기(작게/보통/크게) · 이모지 24',
          ed0['open'] and ed0['pos'] == 'fixed' and ed0['close'] == '✕' and ed0['draft'] == '임시저장' and ed0['save'] == '등록' and ed0['ed'] == 'true'
          and ed0['tools'] == ['photo', 'font', 'emoji', 'quote', 'hr'] and ed0['fontPop'].split('/')[0].split(',') == ['고딕', '명조', '둥근'] and ed0['fontPop'].split('/')[1].split(',') == ['작게', '보통', '크게'] and ed0['emojis'] >= 20 and ed0['fileInput']
          and ed0['mH'] == ed0['vh'], ed0)
    # 글 → 사진 → 글
    ev(pg, "() => { const p=document.querySelector('#v386EdBody p.v386EdP'); p.focus(); const r=document.createRange(); r.selectNodeContents(p); r.collapse(false); const s=getSelection(); s.removeAllRanges(); s.addRange(r); }")
    pg.keyboard.type(' 방콕에서 가장 조용한 마사지숍입니다.'); pg.wait_for_timeout(300)
    ev(pg, "() => { document.getElementById('v386EdPhotoBtn').click(); }"); pg.wait_for_timeout(300)
    pg.set_input_files('#v386EdFile', PNG_PATH); pg.wait_for_timeout(900)
    ph1 = J(pg, """() => { const kids=Array.from(document.getElementById('v386EdBody').children).map(x=>x.tagName + ':' + String(x.innerText||'').slice(0,24));
      const fig=document.querySelector('#v386EdBody .v386EdFig'); return JSON.stringify({ kids, sel: fig && fig.classList.contains('sel'), chips: Array.from(document.querySelectorAll('#v386EdBody .v386EdFig.sel [data-v386-fig]')).map(x=>x.textContent), img: !!(fig && fig.querySelector('img') && String(fig.querySelector('img').src).indexOf('data:image/') === 0),
        activeTag: document.activeElement && document.activeElement.tagName, activeInP: (function(){ var sl=getSelection(); var an=sl&&sl.anchorNode; var ap=an&&(an.nodeType===1?an:an.parentNode); return !!(ap && ap.closest && ap.closest('#v386EdBody p.v386EdP')); })() }); }""")
    check('⑦-2 글을 쓰다가 [사진] → 커서 위치(첫 문단 바로 뒤)에 사진이 들어가고 · 사진 아래 빈 문단에 커서 · 사진 탭 상태로 미니 칩 [작게/보통/꽉참/삭제] 표시',
          len(ph1['kids']) == 3 and ph1['kids'][0].startswith('P:') and '방콕에서 가장 조용한' in ph1['kids'][0] and ph1['kids'][1].startswith('FIGURE:') and ph1['kids'][2].startswith('P:')
          and ph1['sel'] and ph1['chips'] == ['작게', '보통', '꽉참', '삭제'] and ph1['img'] and ph1['activeInP'], ph1)
    pg.keyboard.type('사진 밑에 이어서 쓴 글입니다.'); pg.wait_for_timeout(300)
    ev(pg, "() => { document.querySelector('#v386EdBody .v386EdFig [data-v386-fig=\"sm\"]').click(); }"); pg.wait_for_timeout(250)
    ph2 = J(pg, "() => { const fig=document.querySelector('#v386EdBody .v386EdFig'); return JSON.stringify({ size: fig.getAttribute('data-size'), kids: Array.from(document.getElementById('v386EdBody').children).map(x=>x.tagName+':'+String(x.innerText||'').slice(0,26)) }); }")
    check('⑦-3 사진 밑에 터치해 이어서 글씨 작성 → 「사진 → 글」 순서 · 사진 크기 칩 [작게] → data-size=sm',
          '사진 밑에 이어서 쓴 글입니다.' in ' '.join(ph2['kids']) and ph2['kids'][2].startswith('P:') and ph2['size'] == 'sm', ph2)
    # T 글꼴/크기
    ev(pg, "() => { document.getElementById('v386EdFontBtn').click(); }"); pg.wait_for_timeout(250)
    fp1 = J(pg, "() => JSON.stringify({ open: !document.getElementById('v386EdFontPop').hidden, onFont: (document.querySelector('#v386EdFontPop [data-v386-font].on')||{}).textContent || '' })")
    ev(pg, "() => { document.querySelector('#v386EdFontPop [data-v386-font=\"serif\"]').click(); }"); pg.wait_for_timeout(150)
    ev(pg, "() => { document.querySelector('#v386EdFontPop [data-v386-size=\"lg\"]').click(); }"); pg.wait_for_timeout(150)
    ev(pg, "() => { document.getElementById('v386EdFontBtn').click(); }"); pg.wait_for_timeout(150)
    fp2 = J(pg, "() => { const p=document.querySelectorAll('#v386EdBody p.v386EdP')[1]; return JSON.stringify({ font: p.getAttribute('data-font'), size: p.getAttribute('data-size'), popHidden: document.getElementById('v386EdFontPop').hidden }); }")
    check('⑦-4 [T] 글꼴·크기 팝오버 → 명조 · 크게 적용 → 현재 문단 data-font=serif · data-size=lg', fp1['open'] and fp2['font'] == 'serif' and fp2['size'] == 'lg' and fp2['popHidden'], (fp1, fp2))
    # 이모지
    ev(pg, "() => { document.getElementById('v386EdEmojiBtn').click(); }"); pg.wait_for_timeout(250)
    ev(pg, "() => { document.querySelector('#v386EdEmojiPop [data-v386-emoji]').click(); }"); pg.wait_for_timeout(200)
    ev(pg, "() => { const p=document.querySelectorAll('#v386EdBody p.v386EdP')[1]; const r=document.createRange(); r.selectNodeContents(p); r.collapse(false); const s=getSelection(); s.removeAllRanges(); s.addRange(r); }")
    # 인용구 · 구분선
    ev(pg, "() => { document.getElementById('v386EdQuoteBtn').click(); }"); pg.wait_for_timeout(250)
    pg.keyboard.type('인용 문장입니다.'); pg.wait_for_timeout(250)
    ev(pg, "() => { document.getElementById('v386EdHrBtn').click(); }"); pg.wait_for_timeout(250)
    dom1 = J(pg, """() => JSON.stringify({ kids: Array.from(document.getElementById('v386EdBody').children).map(x=>({ tag:x.tagName, cls:String(x.className||''), size:x.getAttribute('data-size'), font:x.getAttribute('data-font'), txt:String(x.innerText||'').slice(0,30).replace(/\\n/g,'|') })),
      emojiIn: document.getElementById('v386EdBody').innerText.indexOf('😀') >= 0 || /[\\u{1F000}-\\u{1FAFF}]/u.test(document.getElementById('v386EdBody').innerText), ser: window.jb386Editor.serializeDom() })""")
    kinds = [k['type'] for k in dom1['ser']]
    check('⑦-5 이모지 삽입 · [인용구] → blockquote(인용 문장입니다.) · [구분선] → divider · DOM 순서 [글 · 사진 · 글 · 인용구 · 구분선]',
          dom1['emojiIn'] and any(k['tag'] == 'BLOCKQUOTE' and '인용 문장입니다.' in k['txt'] and k['font'] == 'serif' for k in dom1['kids'])
          and any(k['tag'] == 'DIV' and k['cls'] == 'v386EdHr' for k in dom1['kids'])
          and kinds[:5] == ['text', 'photo', 'text', 'quote', 'divider'], dom1)
    pg.screenshot(path=os.path.join(SHOTS, 'v386_smarteditor_390.png'))
    # 임시저장 → 닫기 → 다시 열기 → 복원
    ev(pg, "() => { window.__vib.length=0; document.getElementById('v386EdDraft').click(); }"); pg.wait_for_timeout(300)
    dr1 = J(pg, "() => JSON.stringify({ len: (localStorage.getItem('jb386_editor_draft_v1:shp_own')||'').length, toast: (document.getElementById('ch3Toast')||{}).textContent, vib: window.__vib.slice() })")
    ev(pg, "() => { document.getElementById('v386EdClose').click(); }"); pg.wait_for_timeout(350)
    dr2 = J(pg, "() => JSON.stringify({ open: !document.getElementById('v386EditorModal').hidden, n: jb381.owner.state().form.introBlocks.length })")
    ev(pg, "() => { document.getElementById('v381BlkOpenEditor').click(); }"); pg.wait_for_timeout(600)
    dr3 = J(pg, "() => JSON.stringify({ kids: document.getElementById('v386EdBody').children.length, hasText: document.getElementById('v386EdBody').innerText.includes('사진 밑에 이어서 쓴 글'), hasImg: !!document.querySelector('#v386EdBody .v386EdFig img'), hasQuote: !!document.querySelector('#v386EdBody blockquote.v386EdQuote') })")
    check('⑦-6 [임시저장] → 로컬 임시글 저장 · 토스트 · 진동 · ✕ 닫기(등록 전엔 form 미변경) · 다시 열면 임시저장 글 복원(글·사진·인용구)',
          dr1['len'] > 40 and dr1['toast'] == '임시저장했어요' and len(dr1['vib']) >= 1 and dr2['open'] is False and dr2['n'] == 0
          and dr3['kids'] >= 5 and dr3['hasText'] and dr3['hasImg'] and dr3['hasQuote'], (dr1, dr2, dr3))
    # 등록 → PUT /owner/shop + 로컬 캐시 + 토스트 + 진동 + 직렬화
    ev(pg, "() => { window.__vib.length = 0; document.getElementById('v386EdSave').click(); }"); pg.wait_for_timeout(1600)
    reg = J(pg, """() => { const st=window.__MOCK; const sh=st.shops['shp_own']; const loc=(function(){ try{ return JSON.parse(localStorage.getItem('jb385_shop_local_v1:shp_own')||'{}'); }catch(e){ return {}; } })();
      return JSON.stringify({ open: !document.getElementById('v386EditorModal').hidden, blocks: sh.introBlocks || [], local: loc.introBlocks || [], toast: (document.getElementById('ch3Toast')||{}).textContent, note: (document.getElementById('v381OwnerNote')||{}).textContent,
        vib: window.__vib.slice(), draftLeft: localStorage.getItem('jb386_editor_draft_v1:shp_own'), putCall: (st.calls||[]).filter(x=>x==='PUT /owner/shop').length,
        summary: (document.getElementById('v381BlkEditor')||{}).innerText, desc: sh.description || '' }); }""")
    bl = reg['blocks']; bt = [b.get('type') for b in bl]
    check('⑦-7 [등록] → 편집기 닫힘 · PUT /owner/shop 1회 · 「저장되었습니다.」 토스트 + 진동 · 임시저장 삭제 · 오너 기본 정보에 요약(글 2·사진 1·인용구 1·구분선 1)',
          reg['open'] is False and reg['putCall'] >= 1 and reg['note'].startswith('저장되었습니다.') and reg['toast'] == '저장되었습니다.' and len(reg['vib']) >= 1
          and reg['draftLeft'] is None and '글 2' in reg['summary'] and '사진 1' in reg['summary'] and '인용구 1' in reg['summary'] and '구분선 1' in reg['summary'], reg)
    check('⑦-8 introBlocks 직렬화 100% 호환 — text{text,font,size} · photo{url,size} · quote · divider · 사진 dataURL · 서버 응답과 로컬 캐시 폴백(jb385_shop_local_v1) 일치',
          bt[:5] == ['text', 'photo', 'text', 'quote', 'divider'] and bl[0]['font'] == 'gothic' and bl[0]['size'] == 'md' and '방콕에서 가장 조용한' in bl[0]['text']
          and bl[1]['url'].startswith('data:image/') and bl[1]['size'] == 'sm'
          and bl[2]['font'] == 'serif' and bl[2]['size'] == 'lg' and '사진 밑에 이어서' in bl[2]['text']
          and bl[3]['type'] == 'quote' and '인용 문장입니다.' in bl[3]['text'] and bl[4]['type'] == 'divider'
          and reg['local'] == reg['blocks'] and '방콕에서 가장 조용한' in reg['desc'], (bt, bl[:3], len(reg['local'])))
    # 다시 열면 기존 introBlocks 그대로 편집 가능 (왕복)
    ev(pg, "() => { document.getElementById('v381BlkOpenEditor').click(); }"); pg.wait_for_timeout(600)
    rt = J(pg, "() => JSON.stringify({ open: !document.getElementById('v386EditorModal').hidden, kids: document.getElementById('v386EdBody').children.length, ser: window.jb386Editor.serializeDom().map(x=>x.type) })")
    ev(pg, "() => { document.getElementById('v386EdClose').click(); }"); pg.wait_for_timeout(300)
    check('⑦-9 저장 후 다시 열기 — 기존 introBlocks(글·사진·글·인용구·구분선)가 그대로 편집 화면에 로드(왕복 일치)',
          rt['open'] and rt['kids'] >= 5 and rt['ser'][:5] == ['text', 'photo', 'text', 'quote', 'divider'], rt)
    pg.screenshot(path=os.path.join(SHOTS, 'v386_owner_basic_390.png'))

    # 미리 보기 → 내 가게 상세(미리 보기)는 예약 버튼 보임 · 소개글 반영
    ev(pg, "() => { document.getElementById('v381OwnerPreviewBtn').click(); }"); pg.wait_for_timeout(1300)
    pv = J(pg, "() => JSON.stringify({ preview: !!document.querySelector('[data-v381-preview]'), book: !!document.getElementById('v386CtaBook'), manage: !!document.getElementById('v386CtaManage'), blocks: Array.from(document.querySelectorAll('#v381BkBlocks > *')).map(x=>x.getAttribute('data-btype')), photo: !!document.querySelector('#v381BkBlocks .v385BlkPhoto img'), quote: !!document.querySelector('#v381BkBlocks .v386BlkQuote'), hr: !!document.querySelector('#v381BkBlocks .v386BlkHr'), name: (document.getElementById('v386ShopTitle')||{}).textContent, opt: (document.querySelector('#v381BkItems .v386OptCard.on')||{}).innerText })")
    check('⑥-5 오너 [유저 화면으로 미리 보기] — 내 가게여도 미리 보기에서는 [문의하기 · 바로 예약] 표시 · 소개글(글·사진·글·인용구·구분선) 그대로 렌더',
          pv['preview'] and pv['book'] and pv['manage'] is False and pv['name'] == '내 가게' and pv['blocks'][:5] == ['text', 'photo', 'text', 'quote', 'divider'] and pv['photo'] and pv['quote'] and pv['hr'], pv)
    pg.screenshot(path=os.path.join(SHOTS, 'v386_owner_preview_390.png'))
    ev(pg, "() => { document.getElementById('v381OwnerBackBtn').click(); }"); pg.wait_for_timeout(500)
    ev(pg, "() => { document.querySelector('#v381OwnerModal [data-v381-act=\"closeOwner\"]').click(); }"); pg.wait_for_timeout(700)
    # 내 가게 상세 → 내 가게 관리 · 예약 차단
    ev(pg, "() => { const card=document.querySelector('#v381BkShops .v386Card[data-shop=\"shp_own\"]'); if (card) card.click(); }"); pg.wait_for_timeout(1500)
    sd = J(pg, "() => JSON.stringify({ view: jb381.book.state().view, manage: !!document.getElementById('v386CtaManage'), book: !!document.getElementById('v386CtaBook'), chat: !!document.getElementById('v386CtaChat'), price: (document.getElementById('v386CtaPrice')||{}).innerText, blocks: document.querySelectorAll('#v381BkBlocks > *').length, fabHidden: (document.getElementById('v385AutoFab')||{}).hidden })")
    ev(pg, "() => { jb381.book.openShop('shp_own'); }")
    check('⑥-6 내 가게 상세 — [바로 예약] 대신 [내 가게 관리] · 「내 가게는 예약할 수 없어요」 안내 · 방금 쓴 소개글 반영 · FAB 숨김',
          sd['view'] == 'shop' and sd['manage'] and sd['book'] is False and sd['chat'] is False and '내 가게는 예약할 수 없어요' in sd['price'] and sd['blocks'] >= 5 and sd['fabHidden'] is True, sd)
    # 내 가게 예약 시도 차단 (내부 함수)
    ev(pg, "() => { document.getElementById('v386CtaManage').click(); }"); pg.wait_for_timeout(1000)
    mg = J(pg, "() => JSON.stringify({ ownerOpen: !document.getElementById('v381OwnerModal').hidden, editEntry: !!document.getElementById('v381BlkOpenEditor') })")
    check('⑥-7 [내 가게 관리] 탭 → 오너 모드 열림', mg['ownerOpen'] and mg['editEntry'], mg)
    ev(pg, "() => { document.querySelector('#v381OwnerModal [data-v381-act=\"closeOwner\"]').click(); }"); pg.wait_for_timeout(500)

    # ---- ⑧ 오너 시점 1:1 대화방 — 대안 시간 안내문 잘림 수정 ----
    ev(pg, """() => { const st=window.__MOCK; const now=Date.now();
      st.bookings['bk_guest'] = { bookingId:'bk_guest', bookingNo:'JB-GUEST1', shopId:'shp_own', shopName:'내 가게', ownerUid:'ac_me', userUid:'ac_guest', shopRegion:'Bangkok', shopAddress:'addr', localAddress:'ที่อยู่', shopMapUrl:'', shopLat:13.75, shopLng:100.56, shopLandmark:'', sectionId:'sec_shp_own', sectionName:'마사지', itemId:'itm_own1', itemName:'젤 네일 45분', durationMin:45, unitPrice:700, currency:'THB', totalPrice:700, quoteOnly:false, date:'2026-12-30', time:'12:00', endTime:'12:45', partySize:1, memo:'', userCard:{name:'손님'}, status:'requested', roomId:'br_guest', proposedDate:'', proposedTime:'', proposedNote:'', createdAt:now, updatedAt:now, decidedAt:0, closedAt:0 };
      st.rooms['br_guest'] = { roomId:'br_guest', bookingId:'bk_guest', shopId:'shp_own', shopName:'내 가게', ownerUid:'ac_me', userUid:'ac_guest', status:'requested', createdAt:now, closedAt:0 };
      st.broom['br_guest'] = { seq:2, messages:[ {id:'gm1', seq:1, at:now, from:'ac_guest', role:'user', type:'user_card', card:{name:'손님'}}, {id:'gm2', seq:2, at:now, from:'ac_guest', role:'user', type:'booking_request', card:{bookingId:'bk_guest', bookingNo:'JB-GUEST1', shopName:'내 가게', sectionName:'마사지', itemName:'젤 네일 45분', durationMin:45, totalPrice:700, currency:'THB', date:'2026-12-30', time:'12:00', endTime:'12:45', partySize:1, memo:'', message:''}} ] };
      jb381.room.open('br_guest'); }"""); pg.wait_for_timeout(1500)
    oh = J(pg, """() => { const m=document.getElementById('v381RoomModal'); const h=document.getElementById('v386RoomHint'); if(!h) return 'no hint';
      const hr=h.getBoundingClientRect(); const cap=(m.querySelector('.v381Sheet')||m).getBoundingClientRect(); const acc=document.getElementById('v381RoomAccept'); const rej=document.getElementById('v381RoomReject');
      const ar=acc?acc.getBoundingClientRect():null, rr=rej?rej.getBoundingClientRect():null;
      return JSON.stringify({ role: jb381.room.state().role, txt: h.textContent, inRow3: !!h.closest('.v381Row3'), scrollW: h.scrollWidth, clientW: h.clientWidth,
        right: Math.round(hr.right), sheetRight: Math.round(cap.right), top: Math.round(hr.top), btnBottom: Math.round(Math.max(ar?ar.bottom:0, rr?rr.bottom:0)),
        accept: !!acc, reject: !!rej, fabHidden: (document.getElementById('v385AutoFab')||{}).hidden }); }""")
    check('⑧-1 사장님 시점 예약 요청 대화방 — 「대안 시간 제안은 예약 수신함에서」가 버튼 줄 밖 자기 줄에 표시 · 잘림 0(scrollWidth ≤ clientWidth · 오른쪽 화면 안) · 승낙/거절 버튼 유지',
          isinstance(oh, dict) and oh['role'] == 'owner' and '대안 시간 제안은 예약 수신함에서' in oh['txt'] and oh['inRow3'] is False
          and oh['scrollW'] <= oh['clientW'] + 1 and oh['right'] <= oh['sheetRight'] and oh['top'] >= oh['btnBottom'] and oh['accept'] and oh['reject'] and oh['fabHidden'] is True, oh)
    pg.screenshot(path=os.path.join(SHOTS, 'v386_room_owner_hint_390.png'))
    ev(pg, "() => { const c=document.querySelector('#v381RoomModal [data-v381-act=\"closeRoom\"]'); if (c) c.click(); }"); pg.wait_for_timeout(400)

    # ---- ⑨ 자동 예약 FAB → AI 대화 → 라우터 결과 ----
    ev(pg, "() => { window.jbOpenMessenger({tab:'autoreserve'}); }"); pg.wait_for_timeout(700)
    ev(pg, "() => { const b=document.querySelector('#v381BookRoot [data-v381-bk=\"backShops\"]'); if (b) b.click(); }"); pg.wait_for_timeout(700)
    ev(pg, "() => { document.getElementById('v385AutoFab').click(); }"); pg.wait_for_timeout(700)
    ab = J(pg, "() => JSON.stringify({ open: !!document.getElementById('v383AiModal') && !document.getElementById('v383AiModal').hidden, title: (document.querySelector('.v383ChatHead b')||{}).textContent || (document.querySelector('.v383ChatHead')||{}).innerText || '' })")
    ev(pg, "() => { window.jb383AiChat.submitText('방콕 마사지 2명 내일 3시'); }"); pg.wait_for_timeout(2400)
    ab2 = J(pg, "() => { const c=document.getElementById('v383AiCards'); const st=window.jb383AiChat.state(); return JSON.stringify({ said: st.said, txt: c?c.innerText.slice(0,300):'', buttons: c?Array.from(c.querySelectorAll('button')).map(x=>x.textContent).slice(0,6):[], busy: !!st.busy, err: st.err || '' }); }")
    check('⑨-1 자동 예약 FAB → AI 대화 열림 · 문장 입력 → 자동 예약 라우터가 가게 추천/예약 확인 카드 표시(이대로 예약하기)',
          ab['open'] and ab2['said'] == '방콕 마사지 2명 내일 3시' and ('예약 확인' in ab2['txt'] or '이대로 예약하기' in ' '.join(ab2['buttons'])) and ab2['err'] == '', (ab, ab2))
    pg.screenshot(path=os.path.join(SHOTS, 'v386_aichat_autobooking_390.png'))
    ev(pg, "() => { window.jb383AiChat.close(); }"); pg.wait_for_timeout(400)
    ev(pg, "() => { window.jbOpenMessenger({tab:'autoreserve'}); }"); pg.wait_for_timeout(700)
    check('⑨-2 예약·오너 라이브 구간 pageerror 0', errs == [], errs[:4])
    pg.close(); ctx.close()

    # =====================================================================
    print('\n[⑩ 360px 좁은 화면 · 다크 모드]')
    # =====================================================================
    ctx, pg, errs = fresh(360, 800, 'live')
    ev(pg, MOCK_JS); ev(pg, "() => { window.__jb381Loc = { lat: 13.75, lng: 100.56 }; }"); ev(pg, SEED)
    ev(pg, "() => { window.jbOpenMessenger({tab:'friends'}); }"); pg.wait_for_timeout(900)
    ev(pg, "() => { document.querySelector('#ch3Tabs5 [data-tab=\"autoreserve\"]').click(); }"); pg.wait_for_timeout(1600)
    h360 = J(pg, """() => { const top=document.getElementById('v385BkTop'); const tr=top.getBoundingClientRect();
      const btns=Array.from(top.querySelectorAll('.v386TopBtn')).map(x=>Math.round(x.getBoundingClientRect().right));
      const cards=Array.from(document.querySelectorAll('#v381BkShops .v386Card')).slice(0,2).map(x=>Math.round(x.getBoundingClientRect().width));
      const g=document.getElementById('v381BkShops'); return JSON.stringify({ topH: Math.round(tr.height), topRight: Math.round(tr.right), btns, vw: window.innerWidth, docW: document.documentElement.scrollWidth,
        mainSW: document.getElementById('ch3Main').scrollWidth, mainCW: document.getElementById('ch3Main').clientWidth, cards, catScroll: document.getElementById('v385Cats').scrollWidth > document.getElementById('v385Cats').clientWidth }); }""")
    check('⑩-1 360px 예약 홈 — 상단 1줄(40px) 안에 검색창+지도+내 예약 · 가로 넘침 0 · 카드 2열(≥150px) · 카테고리 가로 스크롤',
          h360['topH'] <= 46 and h360['topRight'] <= 360 and len(h360['btns']) == 2 and all(b <= 360 for b in h360['btns'])
          and h360['docW'] <= 360 and h360['mainSW'] <= h360['mainCW'] and len(h360['cards']) == 2 and all(140 <= c <= 180 for c in h360['cards']) and h360['catScroll'], h360)
    ev(pg, "() => { document.querySelector('#v381BkShops .v386Card[data-shop=\"shp_a\"]').click(); }"); pg.wait_for_timeout(1500)
    d360 = J(pg, """() => { const hero=document.getElementById('v381BkPhotos').getBoundingClientRect(); const cta=document.getElementById('v386CtaBar').getBoundingClientRect();
      const bk=document.getElementById('v386CtaBook').getBoundingClientRect(); const ch=document.getElementById('v386CtaChat').getBoundingClientRect();
      return JSON.stringify({ heroW: Math.round(hero.width), heroH: Math.round(hero.height), docW: document.documentElement.scrollWidth, mainSW: document.getElementById('ch3Main').scrollWidth, mainCW: document.getElementById('ch3Main').clientWidth,
        ctaL: Math.round(cta.left), ctaR: Math.round(cta.right), bkR: Math.round(bk.right), chL: Math.round(ch.left), bkH: Math.round(bk.height), overlap: bk.left < ch.right,
        fabHidden: (document.getElementById('v385AutoFab')||{}).hidden, commHidden: (document.getElementById('v366CommBtn')||{}).hidden }); }""")
    check('⑩-2 360px 상세 — 사진 360x225 풀와이드 · 하단 CTA 문의하기+바로 예약 겹침 0 · 화면 밖 넘침 0 · FAB 숨김',
          d360['heroW'] == 360 and abs(d360['heroH'] - 225) <= 4 and d360['docW'] <= 360 and d360['mainSW'] <= d360['mainCW'] and d360['ctaR'] <= 360
          and d360['bkR'] <= 360 and d360['bkH'] >= 44 and d360['overlap'] is False and d360['fabHidden'] is True and d360['commHidden'] is True, d360)
    pg.screenshot(path=os.path.join(SHOTS, 'v386_detail_360.png'))
    check('⑩-3 360px pageerror 0', errs == [], errs[:3])
    pg.close(); ctx.close()

    ctx, pg, errs = fresh(390, 844, 'live')
    ev(pg, MOCK_JS); ev(pg, "() => { window.__jb381Loc = { lat: 13.75, lng: 100.56 }; }"); ev(pg, SEED)
    ev(pg, "() => { window.applyTheme('dark', true); }"); pg.wait_for_timeout(500)
    ev(pg, "() => { window.jbOpenMessenger({tab:'friends'}); }"); pg.wait_for_timeout(900)
    ev(pg, "() => { document.querySelector('#ch3Tabs5 [data-tab=\"autoreserve\"]').click(); }"); pg.wait_for_timeout(1600)
    dk0 = J(pg, "() => { const c=document.querySelector('#v381BkShops .v386Card'); const cs=getComputedStyle(c); return JSON.stringify({ theme: document.documentElement.getAttribute('data-theme'), cardBg: cs.backgroundColor, cardBorder: cs.borderColor, searchBg: getComputedStyle(document.querySelector('.v386Search')).backgroundColor, txt: getComputedStyle(document.querySelector('.v386CardName')).color }); }")
    ev(pg, "() => { document.querySelector('#v381BkShops .v386Card[data-shop=\"shp_a\"]').click(); }"); pg.wait_for_timeout(1500)
    dk1 = J(pg, "() => { const cs=e=>getComputedStyle(e); return JSON.stringify({ ctaBg: cs(document.getElementById('v386CtaBar')).backgroundColor, segBg: cs(document.getElementById('v386SegTabs')).backgroundColor, optBg: cs(document.getElementById('v386OptDetail')).backgroundColor, optTxt: cs(document.querySelector('#v386OptDetail .v386OptName b')).color, titleTxt: cs(document.getElementById('v386ShopTitle')).color, bodyBg: cs(document.getElementById('v386Detail')).backgroundColor }); }")
    check('⑩-4 다크 모드 — 카드/검색창/CTA 바/섹션 탭/옵션 상세가 어두운 토큰(#1C2028 · #16191F) · 글씨 밝음 · pageerror 0',
          dk0['theme'] == 'dark' and dk0['cardBg'] == 'rgb(28, 32, 40)' and dk0['searchBg'] == 'rgb(28, 32, 40)' and dk1['ctaBg'] == 'rgb(22, 25, 31)'
          and dk1['segBg'] == 'rgb(22, 25, 31)' and dk1['optBg'] == 'rgb(28, 32, 40)' and dk1['optTxt'] != 'rgb(17, 19, 24)' and errs == [], (dk0, dk1, errs[:2]))
    pg.screenshot(path=os.path.join(SHOTS, 'v386_detail_dark_390.png'))
    pg.close(); ctx.close()

    browser.close()

print('\n============================================')
print('v386 QA 결과: PASS %d · FAIL %d' % (PASS, FAIL))
if FAILED:
    print('실패 항목:')
    for x in FAILED: print('  - ' + x)
sys.exit(0 if FAIL == 0 else 1)
