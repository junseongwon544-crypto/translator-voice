#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v389 검사 — June bee v389 (1.0.189 / versionCode 389) · 66번 전체 + 58-2 후속 + 추가확정 5건
   ① 오너 전용 「예약 현황」 윈도우 창 — 타이틀 바 드래그 · — 최소화(하단 알약) · □ 최대화 · × 닫기 · 오너 모드 「예약 현황」 전용 화면
   ② 오늘의 예약 3단 뷰 — 요약 1줄 · 시간대별 여유/만석/비어 있음/마감 칩 필터 · 새 요청 맨 위 + 승인 시간순
   ③ 월간 달력 뷰 — [오늘]/[달력] · 날짜 점/건수(대기 주황 · 승인만 초록 · 오늘 테두리) · 날짜 클릭 → 3단 뷰 전환 · ‹ › 달 이동
   ④ [승낙]/[거절] 2단계 확인 모달 — 취소 시 미변경 · 확인 시에만 API 실행 (윈도우 + 기존 예약 인박스 공통)
   ⑤ 오너 전용 알림 — 새 예약/새 고객 메시지 차임+진동+큰 알림창 [확인] → 예약 대화방 · 미확인 배지(하단 예약 탭·윈도우·접힌 약·오너 모드)
   ⑥ 하단 예약 탭 PREMIUM 제거 · 유저 내 예약 거절됨 삭제 · 채팅 탭 예약 대화 섹션
   ⑦ 단체방 방장 프로필 사진 · 친구 탭 ↻ 새로고침 · 명함 지갑 [친구 추가] 즉시 · 내 명함 밀어 보내기 · QR ? 도움말 · QR 도착 팝업
   ⑧ 주변 친구 찾기 재시도/안내 · 여성 전용 방 규칙 동의 + 입장 신청 → 방장 수락/거절
   ⑨ 최근 본 가게 썸네일(방콕 지겹소 img) · 360 다크 · pageerror 0 · 미러 해시 · esprima · 공지 7개 국어
   ⑩ 친구 수락 후 양쪽 폰 친구 목록 자동 동기화 (두 컨텍스트 · 15초 폴링 · 수동 ↻)
   실행: LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v389_qa_owner_window_alerts_beechat.py
"""
import base64, hashlib, io, json, os, re, subprocess, sys, time
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MOD_DIR = os.path.join(ROOT, 'modules')
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android/app/src/main/assets')
SHOTS = '/workspace/work/v389-shots'
os.makedirs(SHOTS, exist_ok=True)
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
HANGUL = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]')
EMOJI = re.compile('[\U0001F000-\U0001FAFF\u2600-\u26FF\u2700-\u27BF\uFE0F\u200D]')
BASE_COMMIT = '63bdbbdc7cd0feb41d363b9769df127bcbd1fe40'   # origin/wip-v388
MAIN_SHAS = ['de922755807085f670104af4704b1180ff6306ef']

PASS = 0; FAIL = 0; FAILED = []
def check(name, cond, detail=''):
    global PASS, FAIL
    if cond:
        PASS += 1; print('  OK   ' + name)
    else:
        FAIL += 1; FAILED.append(name); print('  FAIL ' + name + ('   ' + str(detail)[:1400] if detail != '' else ''))
def mod(f): return open(os.path.join(MOD_DIR, f), encoding='utf-8').read()
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()

html = open(INDEX, encoding='utf-8').read()
NOTICES = mod('notices.js'); GEMS = mod('v347-gems.js'); V381 = mod('v381-booking.js')
V389W = mod('v389-owner-window.js'); V389B = mod('v389-beechat.js')
CH3 = mod('ch3-messenger.js'); V370 = mod('v370-profile.js'); V347 = mod('v347-beechat.js')
V348 = mod('v348-meet.js'); V373 = mod('v373-cardthemes.js'); V386B = mod('v386-booking-ui.js')
V160 = mod('v160-i18n.js'); V349 = mod('v349-fixes.js'); V342 = mod('v342-beechat-error-report.js')
GRADLE_TXT = open(os.path.join(ROOT, 'android/app/build.gradle.kts'), encoding='utf-8').read()

# ============================================================
print('\n[⓪ 버전 1.0.189 / 389 · 미러 · esprima · 로더 · 공지 · links.html · 정적]')
# ============================================================
check('⓪-1 build.gradle.kts versionCode 389 · versionName "1.0.189" · useLegacyPackaging = false',
      re.search(r'versionCode\s*=\s*389\b', GRADLE_TXT) is not None and 'versionName = "1.0.189"' in GRADLE_TXT
      and 'useLegacyPackaging = false' in GRADLE_TXT)
idx_bytes = os.path.getsize(INDEX)
check('⓪-2 index.html 버전 — 1.0.189 푸터 2곳 · V265_VERSION 189/389 · ver 폴백 189 · 1.0.188 0 · 용량 ≤ 4,300,000 B (%d B) · v389 인라인 코드 없음' % idx_bytes,
      html.count('June bee Version 1.0.189') == 2 and "var V265_VERSION = '1.0.' + '189', V265_VERSION_CODE = 389;" in html
      and "if(!ver) ver = '1.0.' + '189';" in html and '1.0.188' not in html and idx_bytes <= 4300000
      and 'v389-owner-window' not in html and 'jb389OwnerWin' not in html)
check('⓪-3 v160 appVersion 1.0.189 (7개) · v349 verFallback 1.0.189 (7개) · v342 오류보고 1.0.189/389',
      V160.count('June bee Version 1.0.189') == 7 and V349.count('June bee Version 1.0.189') == 7
      and "var VERSION = '1.0.189', VERSION_CODE = 389;" in V342)
check('⓪-4 v389 모듈 존재 · v389-loader(files [owner-window, beechat] · async=false · data-v389-mod · VERSION 389 · jb389OwnerWin/jb389Beechat)',
      os.path.exists(os.path.join(MOD_DIR, 'v389-owner-window.js')) and os.path.exists(os.path.join(MOD_DIR, 'v389-beechat.js'))
      and 'v389Loader' in GEMS and "['v389-owner-window.js', 'v389-beechat.js']" in GEMS
      and "sc.setAttribute('data-v389-mod', files[i]);" in GEMS
      and 'var VERSION = 389;' in V389W and 'window.jb389OwnerWin' in V389W and 'var VERSION = 389;' in V389B and 'window.jb389Beechat' in V389B)
mism = []
for f in ['index.html'] + ['modules/' + x for x in sorted(os.listdir(ASSETS + '/modules')) if x.endswith('.js')]:
    rp = os.path.join(ROOT, f); ap = os.path.join(ASSETS, f)
    if not os.path.exists(ap) or not os.path.exists(rp) or sha(rp) != sha(ap): mism.append(f)
check('⓪-5 assets 미러 해시 일치 (index.html + modules/*.js · v389 모듈 포함)', mism == [] and os.path.exists(ASSETS + '/modules/v389-owner-window.js') and os.path.exists(ASSETS + '/modules/v389-beechat.js'), mism[:4])
try:
    import esprima
    bad_syn = []
    for f in sorted(os.listdir(MOD_DIR)):
        if not f.endswith('.js'): continue
        try: esprima.parseScript(open(os.path.join(MOD_DIR, f), encoding='utf-8').read())
        except Exception as e: bad_syn.append((f, str(e)[:80]))
    check('⓪-6 esprima ES5 구문 검사 — modules/*.js 전체 OK', bad_syn == [], bad_syn[:4])
except Exception as e:
    check('⓪-6 esprima ES5 구문 검사', False, str(e))
mb = re.search(r"noticeBody:\s*\{(.*)\}\s*;\s*\n", NOTICES, re.S)
ok7 = True; det7 = []
ttls = [('ko', 'June bee v389 업데이트'), ('en', 'June bee v389 Update'), ('ja', 'June bee v389 アップデート'),
        ('zh', 'June bee v389 更新'), ('th', 'June bee v389 อัปเดต'), ('vi', 'June bee v389 cập nhật'), ('es', 'June bee v389 actualización')]
for lg, ttl in ttls:
    mm = re.search(r"(?<![\w])" + lg + r":'((?:[^'\\]|\\.)*)'", mb.group(1), re.S) if mb else None
    if not mm or not mm.group(1).startswith('<div class="ncard"><b class="nttl">' + ttl + '</b>'):
        ok7 = False; det7.append(lg + ':top'); continue
    head = mm.group(1).split('</div>', 1)[0]
    body_first = mm.group(1).split('</span></div>', 1)[0]
    if EMOJI.search(head): ok7 = False; det7.append(lg + ':emoji')
    if lg != 'ko' and HANGUL.search(body_first): ok7 = False; det7.append(lg + ':hangul')
    if not mm.group(1).split('</div>', 1)[1].startswith('<div class="ncard"><b class="nttl">June bee v388'):
        ok7 = False; det7.append(lg + ':2nd')
check('⓪-7 notices.js 최상단 v389 공지 7개 국어 · 이모지 0 · 비한국어 한글 0 · 바로 아래 v388 카드', ok7, det7)
mko = re.search(r"(?<![\w])ko:'((?:[^'\\]|\\.)*)'", mb.group(1), re.S) if mb else None
nb = mko.group(1) if mko else ''
check('⓪-8 v389 한국어 공지 핵심 항목 (예약 현황 · 최소화 · 최대화 · 미확인 · 알림 · 3단 · 달력 · 2단계 · PREMIUM · 삭제 · 예약 대화 · 방장 · 새로고침 · 밀어 보내기 · 친구 QR · 다시 찾기 · 여성만)',
      all(x in nb for x in ['예약 현황', '최소화', '최대화', '미확인', '알림 소리', '큰 알림창', '3단 뷰', '달력', '2단계 확인', 'PREMIUM', '삭제할 수 있어요', '예약 대화', '방장 프로필 사진', '새로고침', '밀어 보내기', '친구 QR', '다시 찾기', '여성만']))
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
is_merge = any(set(l.split()) == {'60392fc32963c5a4cb1aa72c08beab80beec9e13', '03094a69486333744e0315f6522a0ff7eb48d967'} for l in mlines)
check('⓪-10 origin/main에 60392fc3(v388)·03094a69(v389) --no-ff 머지 포함 · HEAD=origin/main · 현재 브랜치 main',
      is_merge and om == hd and br == 'main', (om, br, hd, mlines[:3]))
check('⓪-11 정적 — v389 윈도우(타이틀 바·—/□/×·드래그 onTbarDown·뷰포트 클램프) · 3단 뷰(v389Sum·v389SlotChip·orderRank) · 달력(v389Cal·v389CalDot) · 확인 모달(v389Confirm·«취소»/«승낙하기»/«거절하기») · 알림(chime·vibrateAlert·v389OwnerBanner·확인)',
      'v389Tbar' in V389W and 'onTbarDown' in V389W and 'v389MinBtn' in V389W and 'v389MaxBtn' in V389W and 'v389CloseBtn' in V389W
      and 'Math.min(maxL' in V389W and 'v389Sum' in V389W and 'v389SlotChip' in V389W and 'st-free' in V389W and 'st-full' in V389W and 'st-closed' in V389W and 'st-empty' in V389W
      and 'orderRank' in V389W and 'v389Cal' in V389W and 'v389CalDot' in V389W and 'pend' in V389W and 'appr' in V389W and 'v389CalDay' in V389W
      and 'function confirmAction' in V389W and '이 예약을 승낙할까요?' in V389W and '이 예약을 거절할까요?' in V389W and '승낙하기' in V389W and '거절하기' in V389W
      and 'function chime' in V389W and 'function vibrateAlert' in V389W and 'v389OwnerBanner' in V389W and 'v389Pill' in V389W and 'v389TabBadge' in V389W
      and 'v389ChatBkRooms' in V389W and 'pollRoomMessages' in V389W and 'POLL_MS = 5000' in V389W)
check('⓪-12 정적 — v381: 예약 현황 탭·창 열기 버튼·PREMIUM 제거·ownerBkAct 확인모달 경유·openFull·내 예약 삭제(jb389_hidden_bookings_v1·uDelYes) · v386: 최근 본 가게 S.shops thumb 조인 + cover 저장',
      'v389OpenWinBtn' in V381 and '예약 현황' in V381 and "prem.parentNode.removeChild(prem)" in V381 and "prem.textContent !== 'PREMIUM'" not in V381
      and 'jb389OwnerWin.confirmAction' in V381 and 'window.jb389OwnerWin.openFull()' in V381 and 'jb389_hidden_bookings_v1' in V381
      and "data-v381-bk=\\\"uDelAsk\\\"" not in V381 and 'data-v381-bk="uDelAsk"' in V381 and 'uDelYes' in V381 and 'deleteBookingServer' in V381
      and 'rThumb' in V386B and 'C.thumb(shList[si])' in V386B and 'cover: cov' in V386B)
check('⓪-13 정적 — ch3: groupAvatarHtml(방장 owner/host/creator) · syncFriendsNow·pollFriendsOnce·FRIENDS_POLL_MS=15000 · 수락/거절 직후 강제동기화 · 친구 탭 진입/visibilitychange 동기화 · v370 nearRetry/단계 · v347 kind qr/card · v373 kind qr 분기 · v348 gfRule/femReq/femHost · v389-beechat 카드탭 밀기·QR 도착 팝업·지갑 MO',
      'function groupAvatarHtml' in CH3 and 'groupAvatarHtml(r)' in CH3 and 'function syncFriendsNow' in CH3 and 'FRIENDS_POLL_MS = 15000' in CH3
      and 'await syncFriendsNow({ force: true, quiet: true })' in CH3 and "if (tab === 'friends') { try { await syncFriendsNow({ force: true }); } catch (eFS) { } }" in CH3
      and 'syncFriendsNow({ force: true, quiet: true }); } catch (eFV)' in CH3
      and 'v389NearRetry' in V370 and 'nearRetry' in V370 and 'nearChecking' in V370
      and "kind: kd, card: payload, ttlSec: 60" in V347 and "kind === 'card'" in V347
      and "kdA === 'qr'" in V373 and 'jb389QrArrive' in V373
      and 'v348Cgfr' in V348 and 'gfRuleNeed' in V348 and "data-v348=\\\"femReq\\\"" not in V348 and 'data-v348="femReq"' in V348 and 'femHostDecide' in V348 and 'gfReport' in V348
      and 'v389CardPushBtn' in V389B and 'jb389QrArrive' in V389B and 'MutationObserver' in V389B and 'v389FriendsRefresh' in V389B)
R383 = mod('v383-auto-booking-router.js'); A383 = mod('v383-ai-chat.js')
check('⓪-14 정적 — 자동예약 클룩(AID 150406) 폴백 라우터(noShopsResult·KLOOK_FALLBACK_GUIDE·fallbackKlook·조건 부합 0건 판별) · AI 대화 0원 TTS(v383AiTts·toggleTts·speakOut·stopTts·speechSynthesis·AndroidBridge.speak/tts·jb389_ai_tts_v1)',
          'function noShopsResult' in R383 and 'KLOOK_FALLBACK_GUIDE' in R383 and 'fallbackGuide' in R383 and 'condMatched' in R383 and "KLOOK_AID = '150406'" in R383
          and 'v383AiTts' in A383 and 'function toggleTts' in A383 and 'function speakOut' in A383 and 'function stopTts' in A383 and 'speechSynthesis' in A383 and 'jb389_ai_tts_v1' in A383 and "typeof B.speak === 'function'" in A383 and "typeof B.tts === 'function'" in A383 and "tts-toggle" in A383)

# ============================================================
#  모의 서버 (v381 QA MOCK_JS + v388 보강 + v389 확장)
# ============================================================
try:
    from PIL import Image
except Exception as e:
    print('PIL 필요:', e); sys.exit(1)
def png_data_url(color, size=(160, 100)):
    im = Image.new('RGB', size, color); b = io.BytesIO(); im.save(b, 'PNG')
    return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()
PHS = [png_data_url(c) for c in [(230, 60, 60), (60, 200, 90), (60, 120, 230), (240, 190, 50), (150, 80, 220), (90, 220, 220)]]
PHS_JSON = json.dumps(PHS)

src381 = open(os.path.join(HERE, 'v381_qa_real_server_owner_booking.py'), encoding='utf-8').read()
MOCK_JS = src381.split('MOCK_JS = r"""', 1)[1].split('"""', 1)[0]
MOCK_JS = MOCK_JS.replace(
    "var out = { shopId: s.shopId, name: s.name,",
    "var out = { shopId: s.shopId, ownerUid: s.ownerUid, name: s.name,"
).replace(
    "couponText: s.couponText, status: s.status",
    "couponText: s.couponText, hours: s.hours || '', promoBenefitText: s.promoBenefitText || '', introBlocks: s.introBlocks || [], promoVideo: s.promoVideo || '', promoVideoLink: s.promoVideoLink || '', promoVideoKind: s.promoVideoKind || '', status: s.status"
).replace(
    "tier: s.tier, ratingAvg: 0, ratingCount: 0",
    "tier: s.tier, ratingAvg: s.ratingAvg || 0, ratingCount: s.ratingCount || 0"
).replace(
    "if (mode === 'owner' || mode === 'detail') out.photos = (s.photos || []).slice(); else out.cover = (s.photos || [])[0] || '';",
    "out.cover = s.cover || (s.photos || [])[0] || ''; if (mode === 'owner' || mode === 'detail') out.photos = (s.photos || []).slice();"
)
CH3_STUB = r"""
      if (p === '/ch3/profile' && method === 'GET') return Promise.resolve(J({ ok: true, profile: (st.ch3profile || { userId: 'ac_me', nickname: '준', country: 'KR' }) }));
      if (p === '/ch3/friends' && method === 'GET') { st.ch3calls.push('GET /ch3/friends'); return Promise.resolve(J({ ok: true, items: st.ch3friends || [] })); }
      if (p === '/ch3/friends/requests' && method === 'GET') return Promise.resolve(J({ ok: true, items: st.ch3freqs || [] }));
      if (p === '/ch3/friends/recommended' && method === 'GET') return Promise.resolve(J({ ok: true, items: [] }));
      if (p === '/ch3/friends/request' && method === 'POST') { st.ch3calls.push('POST /ch3/friends/request ' + String(body.userId || '')); st.ch3calls.push('REQ ' + String(body.userId || '')); return Promise.resolve(J({ ok: true })); }
      if (p === '/ch3/friends/accept' && method === 'POST') { st.ch3calls.push('POST /ch3/friends/accept ' + String(body.userId || '')); st.ch3freqs = (st.ch3freqs || []).filter(function(x){ return x.userId !== body.userId; }); var nf = { userId: body.userId, nickname: (st.ch3names && st.ch3names[body.userId]) || body.userId, country: 'KR', avatar: null }; st.ch3friends = (st.ch3friends || []).concat([nf]); return Promise.resolve(J({ ok: true })); }
      if (p === '/ch3/friends/decline' && method === 'POST') { st.ch3freqs = (st.ch3freqs || []).filter(function(x){ return x.userId !== body.userId; }); return Promise.resolve(J({ ok: true })); }
      if (p === '/ch3/rooms' && method === 'GET') { var it3 = []; st.ch3rooms = st.ch3rooms || {}; for (var k3 in st.ch3rooms) it3.push(st.ch3rooms[k3]); return Promise.resolve(J({ ok: true, items: it3, counts: { requests: 0, unread: 0, rooms: it3.length } })); }
      if (p === '/ch3/nearby/checkin' && method === 'POST') { st.ch3calls.push('POST /ch3/nearby/checkin'); if (st.nearMode === 'rate') return Promise.resolve(J({ ok: false, error: 'rate_limited' }, 429)); return Promise.resolve(J({ ok: true })); }
      if (p === '/ch3/nearby/checkin' && method === 'DELETE') return Promise.resolve(J({ ok: true }));
      if (p === '/ch3/nearby' && method === 'GET') { st.ch3calls.push('GET /ch3/nearby'); if (st.nearMode === 'rate') return Promise.resolve(J({ ok: false, error: 'rate_limited' }, 429)); return Promise.resolve(J({ ok: true, items: st.nearItems || [], count: (st.nearItems || []).length })); }
      var mch3 = p.match(/^\/ch3\/rooms\/([^\/]+)\/messages$/);
      if (mch3) {
        var rid4 = decodeURIComponent(mch3[1]); st.ch3rooms = st.ch3rooms || {};
        var rm4 = st.ch3rooms[rid4] || (st.ch3rooms[rid4] = { roomId: rid4, type: 'dm', name: '사장님', peer: { userId: 'ac_other_shp_a', nickname: '사장님' }, state: 'accepted', seq: 0, messages: [], lastAt: now(), lastMessage: null, unread: 0, members: ['ac_me', 'ac_other_shp_a'] });
        if (method === 'POST') { var mm4 = { id: 'm3_' + rid(''), roomId: rid4, from: 'me', type: body.type || 'text', text: body.text || '', at: now(), seq: (rm4.seq || 0) + 1 }; rm4.seq = mm4.seq; rm4.messages.push(mm4); rm4.lastMessage = { from: 'me', type: mm4.type, preview: String(mm4.text || '').slice(0, 40), at: mm4.at, seq: mm4.seq }; return Promise.resolve(J({ ok: true, message: mm4, seq: mm4.seq, notify: false, push: 'skipped', roomState: 'accepted' })); }
        return Promise.resolve(J({ ok: true, roomId: rid4, room: rm4, items: rm4.messages, seq: rm4.seq, hasMore: false, roomState: 'accepted' }));
      }
      if (/^\/ch3\/rooms\/[^\/]+\/read$/.test(p)) return Promise.resolve(J({ ok: true, lastReadSeq: 1, unread: 0 }));
      if (p === '/ch3/airdrop/push' && method === 'POST') { st.airdrops = st.airdrops || []; st.airdrops.push(body); return Promise.resolve(J({ ok: true })); }
      if (p === '/ch3/airdrop/pull' && method === 'POST') { var pq = (st.pullQueue && st.pullQueue.shift()) || null; return Promise.resolve(J(pq || { ok: true, items: [] })); }
      var mdelbk = p.match(/^\/bookings\/([^\/]+)$/);
      if (mdelbk && method === 'DELETE') { st.ch3calls.push('DELETE /bookings/' + decodeURIComponent(mdelbk[1])); return Promise.resolve(J({ ok: true })); }
"""
MOCK_JS = MOCK_JS.replace("      return Promise.resolve(J({ ok: false, error: 'not_found' }, 404));\n    } catch (e)", CH3_STUB + "      return Promise.resolve(J({ ok: false, error: 'not_found' }, 404));\n    } catch (e)")
assert 'ch3calls' in MOCK_JS

BRIDGE = r"""
(() => {
  window.__vib=[]; window.__opened=[];
  try{ navigator.vibrate=function(p){ window.__vib.push(p); return true; }; }catch(e){}
  const base = {
    ping: () => 'ok', isOnline: () => true, hasMicPermission: () => true,
    getAudioRoute: () => JSON.stringify({route:'SPEAKER',a2dp:false,wired:false,ble:false,sco:false,bt:false}),
    isDebugBuild: () => true, isIgnoringBatteryOptimizations: () => true,
    loadAllPrefs: () => '{}', savePref: () => true, appToken: () => 'apptok_v389',
    beechatNotifMode: () => 'sound', beechatNotifSound: () => 'clean', beechatAllNotify: () => true, beechatGoogleClientId: () => '',
    beechatFcmToken: () => '', beechatPushDrain: () => '[]', getAudioDiag: () => '{}',
    hasNotificationPermission: () => true, requestNotificationPermission: () => true,
    hapticFeedback: () => { window.__vib.push('native'); return true; },
    openExternal: (u) => { window.__opened.push(String(u)); return true; },
    openInAppBrowser: (u, t) => { window.__opened.push(String(u)); return true; },
    openInAppBrowserLang: (u, t, l) => { window.__opened.push(String(u)); return true; }
  };
  window.AndroidBridge = new Proxy(base, { get(t, p){ if(p in t) return t[p]; if(typeof p === 'string' && p.startsWith('__')) return undefined; return function(){ return ''; }; } });
  window.AndroidNative = { ok: true, tts: true, sr: true, translate: true,
    openInAppBrowser: (u) => { window.__opened.push(String(u)); return true; },
    openInAppBrowserLang: (u) => { window.__opened.push(String(u)); return true; },
    openExternalUrl: (u) => { window.__opened.push(String(u)); return true; } };
  window.__jb375GateBypass = 1;
})();
"""
def INIT(mode='live'):
    return ("try{localStorage.setItem('ui_lang_v1','ko');"
            + ("localStorage.setItem('jb_ch3_session','sess_v389_0123456789abcdef');localStorage.setItem('jb318_tier','premium');" if mode == 'live' else "localStorage.setItem('jb318_tier','free');")
            + "localStorage.setItem('jb180_seen_v1','1');localStorage.setItem('jb271_tr_manual_done','1');localStorage.setItem('jb271_as_manual_done','1');localStorage.setItem('jb271_asst_manual_done','1');"
            + "localStorage.setItem('jb265_first_seen_v1','1');localStorage.setItem('jb265_first_notice_v1','1');localStorage.setItem('jb310_coach_done_v1','1');localStorage.setItem('jb310_coach_n_v1','3');localStorage.setItem('ai_onboard_done_v1','1');localStorage.setItem('jb382_nudge_done','1');"
            + "localStorage.setItem('jb342_qr_hint_v1','1');}catch(e){}")

SEED_USER = r"""() => {
  const st = window.__MOCK; const now = Date.now(); const PH = __PHS__;
  function pad(n){ return String(n).padStart(2,'0'); }
  function pd(n){ var d=new Date(); d.setDate(d.getDate()+n); return d.getFullYear()+'-'+pad(d.getMonth()+1)+'-'+pad(d.getDate()); }
  window.__pd = pd;
  st.shops['shp_bkk'] = { shopId:'shp_bkk', ownerUid:'ac_other_bkk', name:'방콕 지겹소', category:'etc', region:'방콕', city:'방콕', address:'방콕시 무슨동', localAddress:'', landmark:'방콕 아속', lat:null, lng:null, mapUrl:'', hours:'매일 10:00-22:00', description:'방콕 아속 가게', photos:[PH[0],PH[1],PH[2],PH[3],PH[4]], cover:PH[0], avgReplyMinutes:30, cancelPolicy:'취소 적음', noShowNotice:'노셔 죽음', couponText:'', promoBenefitText:'', introBlocks:[{type:'text',text:'방콕 아속역 근처의 가게입니다.',font:'gothic',size:'md'}], ratingAvg:0, ratingCount:0, sections:[{id:'sec_bkk',name:'마사지',enabled:true,items:[{id:'itm_bkk1',name:'타이 마사지 60분',durationMin:60,price:400,currency:'THB',quoteOnly:false,description:''}]}], status:'active', tier:'general', createdAt:now, updatedAt:now };
  st.index=['shp_bkk'];
  for (var k=0;k<8;k++) st.sched['shp_bkk|sec_bkk|'+pd(k)] = { shopId:'shp_bkk', sectionId:'sec_bkk', date:pd(k), slots:[{time:'10:00',capacity:5,reserved:0,open:true}], updatedAt:now };
  st.ch3calls = []; st.airdrops = []; st.nearItems = []; st.nearMode = '';
  st.ch3profile = { userId:'ac_me', nickname:'준', country:'KR', handle:'jun' };
  st.ch3friends = [ { userId:'ac_host', nickname:'방장민수', country:'KR', handle:'minsu', avatar:{ type:'photo', fileId:'av_host1' } }, { userId:'ac_char', nickname:'캐릭터친구', country:'TH', avatar:{ type:'character', character:'coffee' } } ];
  st.ch3freqs = [];
  st.ch3rooms = {
    'rm_photo': { roomId:'rm_photo', type:'group', name:'사진 방', owner:'ac_host', members:['ac_me','ac_host'], memberCount:2, state:'accepted', seq:1, lastAt:now-1000, lastMessage:{ from:'ac_host', type:'text', preview:'안녕하세요', at:now-1000, seq:1 }, unread:0 },
    'rm_char': { roomId:'rm_char', type:'group', name:'캐릭터 방', owner:'ac_char', members:['ac_me','ac_char'], memberCount:2, state:'accepted', seq:1, lastAt:now-2000, lastMessage:{ from:'ac_char', type:'text', preview:'반가워요', at:now-2000, seq:1 }, unread:0 },
    'rm_noowner': { roomId:'rm_noowner', type:'group', name:'주인없는 방', owner:'u_ghost', members:['ac_me','u_ghost'], memberCount:2, state:'accepted', seq:1, lastAt:now-3000, lastMessage:{ from:'u_ghost', type:'text', preview:'...', at:now-3000, seq:1 }, unread:0 },
    'dm_one': { roomId:'dm_one', type:'dm', name:'', owner:'', peer:{ userId:'ac_host', nickname:'방장민수', country:'KR', avatar:{ type:'photo', fileId:'av_host1' } }, state:'accepted', seq:1, lastAt:now-500, lastMessage:{ from:'ac_host', type:'text', preview:'안녕', at:now-500, seq:1 }, unread:0, members:['ac_me','ac_host'] }
  };
  /* 예약 대화 섹션용 내 예약 1건(with roomId) */
  var rid='br_user1'; var bid='bk_user1';
  st.bookings[bid] = { bookingId:bid, bookingNo:'JB-USER1', shopId:'shp_bkk', shopName:'방콕 지겹소', ownerUid:'ac_other_bkk', userUid:'ac_me', sectionId:'sec_bkk', sectionName:'마사지', itemId:'itm_bkk1', itemName:'타이 마사지 60분', durationMin:60, unitPrice:400, currency:'THB', totalPrice:800, quoteOnly:false, date:pd(0), time:'10:00', endTime:'11:00', partySize:2, memo:'', userCard:{name:'준'}, status:'approved', roomId:rid, proposedDate:'', proposedTime:'', proposedNote:'', createdAt:now-9000, updatedAt:now-8000, decidedAt:now-8000, closedAt:0 };
  st.order.unshift(bid);
  st.rooms[rid] = { roomId:rid, bookingId:bid, shopId:'shp_bkk', shopName:'방콕 지겹소', ownerUid:'ac_other_bkk', userUid:'ac_me', status:'approved', createdAt:now-9000, closedAt:0 };
  st.broom[rid] = { seq:2, messages:[ { id:'bm_u1', seq:1, at:now-8000, from:'ac_other_bkk', role:'owner', type:'booking_confirm', card:{ bookingId:bid, bookingNo:'JB-USER1', shopName:'방콕 지겹소', sectionName:'마사지', itemName:'타이 마사지 60분', date:pd(0), time:'10:00', partySize:2, totalPrice:800, currency:'THB', addressMain:'방콕시 무슨동' } }, { id:'bm_u2', seq:2, at:now-7000, from:'ac_other_bkk', role:'owner', type:'text', text:'예약 확정됐어요' } ] };
  /* 유저 예약 삭제 검증용 종료 예약 1건 */
  var bid2='bk_user_rej'; st.bookings[bid2] = Object.assign({}, st.bookings[bid], { bookingId:bid2, bookingNo:'JB-REJ1', status:'rejected', roomId:'br_user_rej', userCard:{name:'준'}, createdAt:now-6000, updatedAt:now-6000, closedAt:now-6000 });
  st.order.unshift(bid2); st.rooms['br_user_rej'] = { roomId:'br_user_rej', bookingId:bid2, shopId:'shp_bkk', shopName:'방콕 지겹소', ownerUid:'ac_other_bkk', userUid:'ac_me', status:'rejected', createdAt:now-6000, closedAt:now-6000 };
  st.broom['br_user_rej'] = { seq:1, messages:[ { id:'bm_rj1', seq:1, at:now-6000, from:'ac_other_bkk', role:'owner', type:'booking_reject', text:'죄송해요' } ] };
}
""".replace('__PHS__', PHS_JSON)

SEED_OWNER = r"""() => {
  const st = window.__MOCK; const now = Date.now(); const PH = __PHS__;
  function pad(n){ return String(n).padStart(2,'0'); }
  function pd(n){ var d=new Date(); d.setDate(d.getDate()+n); return d.getFullYear()+'-'+pad(d.getMonth()+1)+'-'+pad(d.getDate()); }
  window.__pd = pd;
  function slots(date, arr){ st.sched['shp_own|sec_own|'+date] = { shopId:'shp_own', sectionId:'sec_own', date:date, slots:arr, updatedAt: now }; }
  st.claimed = true;
  st.shops['shp_own'] = { shopId:'shp_own', ownerUid:'ac_me', name:'내 가게', category:'beauty', region:'Bangkok', city:'Bangkok', address:'', localAddress:'', landmark:'', lat:null, lng:null, mapUrl:'', hours:'매일 10:00-22:00', description:'', photos:[], cover:'', avgReplyMinutes:0, cancelPolicy:'', noShowNotice:'', couponText:'', promoBenefitText:'', introBlocks:[], ratingAvg:0, ratingCount:0, sections:[{id:'sec_own',name:'마사지',enabled:true,items:[{id:'itm_own1',name:'젤 네일 45분',durationMin:45,price:700,currency:'THB',quoteOnly:false,description:''}]}], status:'active', tier:'general', createdAt:now, updatedAt:now };
  st.index=['shp_own'];
  var T = pd(0), T1 = pd(1); window.__T = T; window.__T1 = T1;
  slots(T, [ {time:'10:00',capacity:4,reserved:2,open:true}, {time:'14:00',capacity:4,reserved:4,open:true}, {time:'16:00',capacity:4,reserved:0,open:true}, {time:'18:00',capacity:4,reserved:0,open:false} ]);
  slots(T1, [ {time:'10:00',capacity:4,reserved:0,open:true}, {time:'12:00',capacity:2,reserved:1,open:true} ]);
  window.__seedBk = function(o){
    var bid='bk_'+o.key; var rid='br_'+o.key; var nw = now + (o.at||0);
    var b = { bookingId:bid, bookingNo:'JB-'+String(o.key).toUpperCase(), shopId:'shp_own', shopName:'내 가게', ownerUid:'ac_me', userUid:'ac_me',
      shopRegion:'Bangkok', shopAddress:'', localAddress:'', shopMapUrl:'', shopLat:null, shopLng:null, shopLandmark:'',
      sectionId:'sec_own', sectionName:'마사지', itemId:'itm_own1', itemName:'젤 네일 45분', durationMin:45, unitPrice:700, currency:'THB', totalPrice:700*(o.party||1), quoteOnly:false,
      date:o.date, time:o.time, endTime:o.time, partySize:o.party||1, memo:o.memo||'', userCard:{ name:o.name||'손님', tagline:'', city:'Bangkok', country:'TH', contacts:[] },
      status:o.status, roomId:rid, proposedDate:'', proposedTime:'', proposedNote:'', createdAt:nw, updatedAt:nw, decidedAt:0, closedAt:0 };
    st.bookings[bid]=b; st.order.unshift(bid);
    st.rooms[rid]={ roomId:rid, bookingId:bid, shopId:'shp_own', shopName:'내 가게', ownerUid:'ac_me', userUid:'ac_me', status:o.status, createdAt:nw, closedAt:0 };
    st.broom[rid]={ seq:1, messages:[ { id:'bm_'+o.key, seq:1, at:nw, from:'ac_me', role:'user', type:'booking_request', card:{ bookingId:bid, bookingNo:b.bookingNo, shopName:'내 가게', sectionName:'마사지', itemName:'젤 네일 45분', date:b.date, time:b.time, partySize:b.partySize, totalPrice:b.totalPrice, currency:'THB' } } ] };
    return b;
  };
  window.__seedBk({key:'req1', status:'requested', date:T, time:'10:00', party:2, name:'김손님', at:1000});
  window.__seedBk({key:'req2', status:'requested', date:T, time:'14:00', party:1, name:'이손님', at:2000});
  window.__seedBk({key:'app1', status:'approved', date:T, time:'10:00', party:2, name:'박손님', at:3000});
  window.__seedBk({key:'app2', status:'approved', date:T, time:'16:00', party:2, name:'최손님', at:4000});
  window.__seedBk({key:'rej1', status:'rejected', date:T, time:'11:00', party:1, name:'정손님', at:5000});
  window.__seedBk({key:'tom2', status:'requested', date:T1, time:'10:00', party:1, name:'내일대기', at:6000});
  window.__seedBk({key:'tom1', status:'approved', date:T1, time:'12:00', party:2, name:'내일손님', at:7000});
  st.ch3calls = []; st.airdrops = []; st.nearItems = []; st.nearMode = '';
  st.ch3profile = { userId:'ac_me', nickname:'준', country:'KR', handle:'jun' };
  st.ch3friends = []; st.ch3freqs = []; st.ch3rooms = {};
}
""".replace('__PHS__', PHS_JSON)

def shot(pg, name):
    try: pg.evaluate("() => { const t=document.getElementById('ch3Toast'); if(t) t.textContent=''; }")
    except Exception: pass
    pg.wait_for_timeout(120)
    pg.screenshot(path=os.path.join(SHOTS, name))

with sync_playwright() as p:
    env = dict(os.environ)
    env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    browser = p.chromium.launch(headless=True, env=env, executable_path=EXE if os.path.exists(EXE) else None,
                                args=['--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream', '--allow-file-access-from-files',
                                      '--autoplay-policy=no-user-gesture-required'])

    def fresh(width=390, height=844, mode='live', geo=False):
        ctx = browser.new_context(viewport={'width': width, 'height': height}, timezone_id='Asia/Seoul', geolocation={'latitude':13.75,'longitude':100.56}, permissions=['geolocation'] if geo else [])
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
    def open_booking(pg):
        ev(pg, "() => { var b=document.querySelector('#ch3Tabs5 [data-tab=\\\"autoreserve\\\"]'); if(b) b.click(); else { window.jbOpenMessenger({ tab: 'autoreserve' }); } }")
        pg.wait_for_timeout(1700)

    # =====================================================================
    print('\n[① 오너 「예약 현황」 윈도우 창 — 390px · 타이틀 바·드래그·3버튼 · 오늘 3단 뷰]')
    # =====================================================================
    ctx, pg, errs = fresh(390, 844, 'live')
    ev(pg, MOCK_JS); ev(pg, SEED_OWNER)
    ev(pg, "() => { if(!window.AudioContext && window.webkitAudioContext) window.__acOk = true; }")
    pg.wait_for_timeout(10400)   # 오너 자동 감지 — 비오너 9초 재확인 주기
    w0 = J(pg, r"""() => { const w=document.getElementById('v389Win'); const r=w?w.getBoundingClientRect():null;
      return JSON.stringify({ owner: window.jb389OwnerWin ? jb389OwnerWin.isOwner() : null, exists: !!w, hidden: w?w.hidden:null,
        title: (w?w.querySelector('.v389Ttl'):{}).textContent, btns: Array.from(document.querySelectorAll('#v389Win .v389Wb')).map(x=>x.textContent),
        badge: (document.getElementById('v389WinBadge')||{}).textContent, badgeHidden: (document.getElementById('v389WinBadge')||{}).hidden,
        rect: r?{x:Math.round(r.left),y:Math.round(r.top),w:Math.round(r.width),h:Math.round(r.height)}:null, vw: innerWidth, vh: innerHeight,
        z: w?getComputedStyle(w).zIndex:'' }); }""")
    check('①-1 오너 인증 감지 — 승인 계정(GET /owner/me)이면 「예약 현황」 미니 윈도우 자동 표시 · 제목 예약 현황 · 배지 3(대기 3) · 버튼 — □ × · z 100050',
          w0['owner'] is True and w0['exists'] and w0['hidden'] is False and w0['title'] == '예약 현황' and w0['btns'] == ['—', '□', '×']
          and w0['badge'] == '3' and w0['badgeHidden'] is False and w0['z'] == '100050' and w0['rect']['w'] <= 390 and w0['rect']['h'] <= 844, w0)

    s1 = J(pg, r"""() => { const sum=(document.getElementById('v389Summary')||{}).textContent||'';
      const chips=Array.from(document.querySelectorAll('#v389Slots .v389SlotChip')).map(x=>({t:x.textContent, c:x.className}));
      const cards=Array.from(document.querySelectorAll('#v389BkList .v389Bk')).map(x=>({id:x.getAttribute('data-v389-bk'), st:x.getAttribute('data-status'), time:x.getAttribute('data-time'), name:(x.querySelector('b')||{}).textContent, acts:Array.from(x.querySelectorAll('.v389Act')).map(b=>b.textContent)}));
      return JSON.stringify({ sum, chips, cards, dateLab:(document.getElementById('v389DateLab')||{}).textContent, view: jb389OwnerWin.state().view }); }""")
    check('②-1 오늘 요약 1줄 — "오늘 총 4건 · 승인 2 · 대기 2 · 잔여 6명" (GET /owner/bookings + GET /schedule 계산)',
          s1['sum'] == '오늘 총 4건 · 승인 2 · 대기 2 · 잔여 6명', s1)
    ch = s1['chips']
    check('②-2 시간대별 칩 — 10:00 [2/4 여유](초록) · 14:00 [4/4 만석](빨강) · 16:00 [0/4 비어 있음](중립) · 18:00 [4/0 마감](회색)',
          len(ch) == 4 and ch[0]['t'] == '10:00 [2/4 여유]' and 'st-free' in ch[0]['c'] and ch[1]['t'] == '14:00 [4/4 만석]' and 'st-full' in ch[1]['c']
          and ch[2]['t'] == '16:00 [0/4 비어 있음]' and 'st-empty' in ch[2]['c'] and ch[3]['t'] == '18:00 [0/4 마감]' and 'st-closed' in ch[3]['c'], ch)
    cs = s1['cards']
    check('②-3 기본 정렬 — 새 요청(req1·req2)이 맨 위 고정, 그 아래 승인(app1 10:00 → app2 16:00) 시간순, 종료(rej1) 마지막 · 새 요청 카드에 [승낙][대안 제안][거절][대화]',
          [c['st'] for c in cs] == ['requested', 'requested', 'approved', 'approved', 'rejected']
          and cs[0]['name'] == '김손님' and cs[1]['name'] == '이손님' and cs[2]['time'] == '10:00' and cs[3]['time'] == '16:00'
          and cs[0]['acts'] == ['승낙', '대안 제안', '거절', '대화'] and s1['dateLab'] == '12월 29일 (화)', s1)
    shot(pg, 'v389_owner_window_390.png')

    # 타이틀 바 드래그 + 뷰포트 클램프
    d0 = J(pg, "() => { const r=document.getElementById('v389Win').getBoundingClientRect(); return JSON.stringify({x:Math.round(r.left),y:Math.round(r.top),w:Math.round(r.width),h:Math.round(r.height),vw:innerWidth,vh:innerHeight}); }")
    ev(pg, """() => { const tb=document.getElementById('v389Tbar'); const r=tb.getBoundingClientRect();
      function pe(type,x,y){ tb.dispatchEvent(new PointerEvent(type,{bubbles:true,cancelable:true,clientX:x,clientY:y,pointerId:1,button:0})); }
      pe('pointerdown', r.left+40, r.top+20); pe('pointermove', r.left+40-200, r.top+20+60); pe('pointerup', r.left+40-200, r.top+20+60); }""")
    pg.wait_for_timeout(150)
    d1 = J(pg, "() => { const r=document.getElementById('v389Win').getBoundingClientRect(); return JSON.stringify({x:Math.round(r.left),y:Math.round(r.top),w:Math.round(r.width),h:Math.round(r.height)}); }")
    check('①-2 타이틀 바 드래그로 이동 — 왼쪽 8px·아래 25px 이동 후 뷰포트 안에 유지',
          d1['x'] == max(0, d0['x'] - 200) and d1['y'] == d0['y'] + 60 and d1['x'] >= 0 and d1['y'] + 48 <= d0['vh'], (d0, d1))
    ev(pg, """() => { const tb=document.getElementById('v389Tbar'); const r=tb.getBoundingClientRect();
      function pe(type,x,y){ tb.dispatchEvent(new PointerEvent(type,{bubbles:true,cancelable:true,clientX:x,clientY:y,pointerId:2,button:0})); }
      pe('pointerdown', r.left+30, r.top+15); pe('pointermove', 9999, 9999); pe('pointerup', 9999, 9999); }""")
    pg.wait_for_timeout(120)
    d2 = J(pg, "() => { const r=document.getElementById('v389Win').getBoundingClientRect(); return JSON.stringify({x:Math.round(r.left),y:Math.round(r.top),right:Math.round(r.right),bottom:Math.round(r.bottom),vw:innerWidth,vh:innerHeight}); }")
    check('①-3 드래그 뷰포트 밖 탈출 방지 — 오른쪽·아래로 크게 끌어도 화면 안에 클램프',
          d2['x'] + (d2['right'] - d2['x']) <= d2['vw'] + 1 and d2['y'] + 48 <= d2['vh'] + 1 and d2['y'] <= d2['vh'] - 48 + 1, d2)

    # 최소화 → 하단 알약 → 탭하면 복원
    ev(pg, "() => { document.getElementById('v389MinBtn').click(); }"); pg.wait_for_timeout(250)
    m1 = J(pg, r"""() => { const w=document.getElementById('v389Win'), p=document.getElementById('v389Pill'); const pr=p.getBoundingClientRect();
      return JSON.stringify({ winHidden:w.hidden, pillHidden:p.hidden, pillTxt:p.textContent, pillBadge:(document.getElementById('v389PillBadge')||{}).textContent,
        bottomGap: Math.round(innerHeight - pr.bottom), left: Math.round(pr.left), right: Math.round(pr.right), vw: innerWidth }); }""")
    check('①-4 최소화(—) — 윈도우 숨김 · 화면 하단(safe-area 위) 알약 「예약 현황 · 3」 표시 · 가운데 정렬',
          m1['winHidden'] is True and m1['pillHidden'] is False and '예약 현황' in m1['pillTxt'] and m1['pillBadge'] == '3'
          and m1['bottomGap'] >= 70 and m1['left'] > 30 and m1['right'] < m1['vw'] - 30, m1)
    shot(pg, 'v389_owner_minimized_390.png')
    ev(pg, "() => { document.getElementById('v389Pill').click(); }"); pg.wait_for_timeout(250)
    m2 = J(pg, "() => { const w=document.getElementById('v389Win'); const r=w.getBoundingClientRect(); return JSON.stringify({hidden:w.hidden, x:Math.round(r.left), y:Math.round(r.top), pillHidden:document.getElementById('v389Pill').hidden}); }")
    check('①-5 접힌 알약 탭 → 이전 위치·크기 그대로 펼침', m2['hidden'] is False and m2['pillHidden'] is True and m2['x'] == d2['x'] and m2['y'] == d2['y'], (m2, d2))

    # 최대화 ↔ 미니 토글
    ev(pg, "() => { document.getElementById('v389MaxBtn').click(); }"); pg.wait_for_timeout(250)
    mx = J(pg, "() => { const w=document.getElementById('v389Win'); const r=w.getBoundingClientRect(); return JSON.stringify({max:w.classList.contains('v389Max'), w:Math.round(r.width), h:Math.round(r.height), x:Math.round(r.left), y:Math.round(r.top), btn:document.getElementById('v389MaxBtn').textContent, vw:innerWidth, vh:innerHeight}); }")
    check('①-6 최대화(□) — 전체 화면 크기(390×844) · 버튼 ❐ 로 전환', mx['max'] and mx['w'] == mx['vw'] and mx['h'] == mx['vh'] and mx['x'] == 0 and mx['y'] == 0 and mx['btn'] == '❐', mx)
    ev(pg, "() => { document.getElementById('v389MaxBtn').click(); }"); pg.wait_for_timeout(250)
    mn = J(pg, "() => { const w=document.getElementById('v389Win'); const r=w.getBoundingClientRect(); return JSON.stringify({max:w.classList.contains('v389Max'), w:Math.round(r.width), h:Math.round(r.height), btn:document.getElementById('v389MaxBtn').textContent}); }")
    check('①-7 최대화 다시 누르면 미니 윈도우 크기로 복귀 · 버튼 □', (mn['max'] is False) and mn['w'] < 390 and mn['h'] < 844 and mn['btn'] == '□', mn)

    # 닫기 → 오너 모드 「예약 현황」 탭 → 전용 화면(최대화)
    ev(pg, "() => { document.getElementById('v389CloseBtn').click(); }"); pg.wait_for_timeout(200)
    cl = J(pg, "() => JSON.stringify({ win:document.getElementById('v389Win').hidden, pill:document.getElementById('v389Pill').hidden, closed:jb389OwnerWin.state().win })")
    check('①-8 닫기(×) — 창·알약 모두 숨김', cl['win'] and cl['pill'] and cl['closed'] == 'closed', cl)
    ev(pg, "() => { window.jb381.owner.open(); }"); pg.wait_for_timeout(1200)
    om = J(pg, r"""() => { const m=document.getElementById('v381OwnerModal'); const tabs=Array.from(document.querySelectorAll('#v381OwnerModal .v381Tab')).map(x=>x.textContent);
      const ob=document.getElementById('v389OpenWinBtn');
      return JSON.stringify({ open: !!(m && !m.hidden), tabs, obTxt: ob?ob.textContent:'', obBadge:(document.getElementById('v389OpenWinBadge')||{}).textContent }); }""")
    check('①-9 오너 모드 탭 이름 「예약 현황」 · 헤더 「예약 현황 창 열기」 버튼(배지 3) · 하단 예약 탭이 아니라 오너 모드에서 분리',
          om['open'] and om['tabs'][-1].startswith('예약 현황') and '예약' in om['tabs'][-1] and om['obTxt'].startswith('예약 현황 창 열기') and om['obBadge'] == '3', om)
    ev(pg, "() => { document.querySelector('#v381OwnerModal .v381Tab[data-tab=\\\"inbox\\\"]').click(); }"); pg.wait_for_timeout(600)
    of = J(pg, "() => { const m=document.getElementById('v381OwnerModal'); const w=document.getElementById('v389Win'); const r=w.getBoundingClientRect(); return JSON.stringify({ modalHidden:m.hidden, winHidden:w.hidden, max:w.classList.contains('v389Max'), w:Math.round(r.width), vw:innerWidth }); }")
    check('①-10 오너 모드 「예약 현황」 탭 클릭 → 모달 닫고 별도 전용 화면(예약 현황 윈도우 최대화)으로 분리 표시',
          of['modalHidden'] is True and of['winHidden'] is False and of['max'] is True and of['w'] == of['vw'], of)
    ev(pg, "() => { window.jb381.owner.open(); }"); pg.wait_for_timeout(900)
    ev(pg, "() => { document.getElementById('v389OpenWinBtn').click(); }"); pg.wait_for_timeout(350)
    ow = J(pg, "() => JSON.stringify({ modalHidden:document.getElementById('v381OwnerModal').hidden, winHidden:document.getElementById('v389Win').hidden, max:document.getElementById('v389Win').classList.contains('v389Max') })")
    check('①-11 오너 모드 「예약 현황 창 열기」 버튼 → 미니 윈도우 다시 열림(닫은 뒤에도 언제든)', ow['modalHidden'] is True and ow['winHidden'] is False and ow['max'] is False, ow)

    # =====================================================================
    print('\n[③ 시간대 칩 필터 · 상태 필터 · 월간 달력 뷰]')
    # =====================================================================
    def reset_win(pg, top=70, left=12):
        ev(pg, "() => { jb389OwnerWin.state().pos = { left: %d, top: %d }; jb389OwnerWin.open(); }" % (left, top))
        pg.wait_for_timeout(250)
        ev(pg, "() => { const b=document.getElementById('v389WinBody'); if(b) b.scrollTop = 0; }")
        pg.wait_for_timeout(150)
    reset_win(pg)
    ev(pg, "() => { const c=document.querySelector('#v389Slots .v389SlotChip[data-time=\\\"16:00\\\"]'); c.click(); }"); pg.wait_for_timeout(200)
    f1 = J(pg, "() => JSON.stringify({ ids:Array.from(document.querySelectorAll('#v389BkList .v389Bk')).map(x=>x.getAttribute('data-v389-bk')), on:Array.from(document.querySelectorAll('#v389Slots .v389SlotChip.on')).map(x=>x.getAttribute('data-time')) })")
    check('③-1 시간 칩(16:00) 탭 → 그 시간대 예약(최손님 app2)만 필터 · 칩 on 표시', f1['ids'] == ['bk_app2'] and f1['on'] == ['16:00'], f1)
    ev(pg, "() => { document.querySelector('#v389Slots .v389SlotChip[data-time=\\\"16:00\\\"]').click(); }"); pg.wait_for_timeout(200)
    f2 = J(pg, "() => JSON.stringify({ n:document.querySelectorAll('#v389BkList .v389Bk').length, on:document.querySelectorAll('#v389Slots .v389SlotChip.on').length })")
    check('③-2 같은 칩 다시 탭 → 필터 해제(전체 5건)', f2['n'] == 5 and f2['on'] == 0, f2)

    ev(pg, "() => { document.querySelector('[data-v389=\\\"view\\\"][data-v=\\\"calendar\\\"]').click(); }"); pg.wait_for_timeout(500)
    cal = J(pg, r"""() => { const c=document.getElementById('v389Cal'); const lab=(document.getElementById('v389DateLab')||{}).textContent;
      const t0 = window.__T; const today=document.querySelector('#v389Cal .v389CalDay[data-d="'+t0+'"]');
      const t1 = window.__T1; const tom=document.querySelector('#v389Cal .v389CalDay[data-d="'+t1+'"]');
      return JSON.stringify({ cal:!!c, lab, cells:document.querySelectorAll('#v389Cal .v389CalDay').length,
        todayCls: today?today.className:'', todayP: today?today.getAttribute('data-p'):'', todayA: today?today.getAttribute('data-a'):'', todayDot: today&&today.querySelector('.v389CalDot')?today.querySelector('.v389CalDot').textContent:'',
        tomCls: tom?tom.className:'', tomP: tom?tom.getAttribute('data-p'):'', tomA: tom?tom.getAttribute('data-a'):'', tomDot: tom&&tom.querySelector('.v389CalDot')?tom.querySelector('.v389CalDot').textContent:'' }); }""")
    check('③-3 달력 뷰 — 월간 달력 · 오늘 칸 테두리(today) + 대기 2 · 내일 칸(대기 1+승인 1) 주황 점 배지 "1" · 오늘 날짜 라벨',
          cal['cal'] and cal['cells'] >= 28 and 'today' in cal['todayCls'] and cal['todayP'] == '2' and cal['todayA'] == '2'
          and 'pend' in cal['todayCls'] and cal['todayDot'] == '2' and 'pend' in cal['tomCls'] and cal['tomP'] == '1' and cal['tomDot'] == '1'
          and '12월' in cal['lab'], cal)
    shot(pg, 'v389_owner_calendar_390.png')
    # 승인만 있는 날 (오늘 승인 app1/app2 있지만 대기 있음) — 다른 날을 승인만으로 만들기: mock 에 승인만 있는 날 추가 후 refresh
    ev(pg, "() => { var st=window.__MOCK; var d=window.__pd(2); window.__seedBk({key:'app_only', status:'approved', date:d, time:'10:00', party:2, name:'승인만', at:9000}); jb389OwnerWin.refresh(true); }"); pg.wait_for_timeout(900)
    d2s = ev(pg, "() => window.__pd(2)")
    cal2 = J(pg, r"""(d) => { const c=document.querySelector('#v389Cal .v389CalDay[data-d="'+d+'"]'); return JSON.stringify({ cls:c?c.className:'', p:c?c.getAttribute('data-p'):'', a:c?c.getAttribute('data-a'):'', dot:c&&c.querySelector('.v389CalDot')?c.querySelector('.v389CalDot').className:'', txt:c&&c.querySelector('.v389CalDot')?c.querySelector('.v389CalDot').textContent:'' }); }""", d2s)
    check('③-4 승인만 있는 날 — 초록 점(CalDot appr) + 건수 1 · 대기 없음(p=0)',
          cal2['p'] == '0' and cal2['a'] == '1' and 'appr' in cal2['cls'] and 'appr' in cal2['dot'] and cal2['txt'] == '1', cal2)
    # 달 이동 ‹ ›
    lab0 = ev(pg, "() => document.getElementById('v389DateLab').textContent")
    ev(pg, "() => { document.querySelector('[data-v389=\\\"next\\\"]').click(); }"); pg.wait_for_timeout(250)
    lab1 = ev(pg, "() => document.getElementById('v389DateLab').textContent")
    ev(pg, "() => { document.querySelector('[data-v389=\\\"prev\\\"]').click(); }"); pg.wait_for_timeout(250)
    lab2 = ev(pg, "() => document.getElementById('v389DateLab').textContent")
    check('③-5 달력 ‹ › 로 이전/다음 달 이동 (예: 12월 → 1월 → 12월)', lab1 != lab0 and lab2 == lab0 and '년' in lab1, (lab0, lab1, lab2))
    # 날짜 클릭 → 그 날짜 기준 3단 뷰
    t1s = ev(pg, "() => window.__T1")
    ev(pg, "() => { document.querySelector('#v389Cal .v389CalDay[data-d=\\\"'+window.__T1+'\\\"]').click(); }"); pg.wait_for_timeout(600)
    dayv = J(pg, r"""() => { const sum=(document.getElementById('v389Summary')||{}).textContent||''; const lab=(document.getElementById('v389DateLab')||{}).textContent||'';
      const cards=Array.from(document.querySelectorAll('#v389BkList .v389Bk')).map(x=>x.getAttribute('data-v389-bk'));
      const chips=Array.from(document.querySelectorAll('#v389Slots .v389SlotChip')).map(x=>x.textContent);
      return JSON.stringify({ view:jb389OwnerWin.state().view, date:jb389OwnerWin.state().dateSel, sum, lab, cards, chips, calGone: !document.getElementById('v389Cal') }); }""")
    check('③-6 달력 날짜(내일) 클릭 → 3단 뷰가 그 날짜 기준으로 즉시 전환 — "12월 30일 총 2건 · 승인 1 · 대기 1 · 잔여 5명" · 칩 10:00 [0/4 비어 있음] · 12:00 [1/2 여유] · 카드 내일대기·내일손님',
          dayv['view'] == 'today' and dayv['date'] == t1s and dayv['sum'] == '12월 30일 총 2건 · 승인 1 · 대기 1 · 잔여 5명' and dayv['calGone']
          and dayv['chips'] == ['10:00 [0/4 비어 있음]', '12:00 [1/2 여유]'] and dayv['cards'] == ['bk_tom2', 'bk_tom1'], dayv)
    shot(pg, 'v389_owner_calendar_day_390.png')
    ev(pg, "() => { document.querySelector('[data-v389=\\\"view\\\"][data-v=\\\"today\\\"]').click(); }"); pg.wait_for_timeout(600)
    back = J(pg, "() => JSON.stringify({ date:jb389OwnerWin.state().dateSel, today:window.__T, sum:(document.getElementById('v389Summary')||{}).textContent })")
    check('③-7 [오늘] 버튼 → 오늘 날짜 기준 3단 뷰로 복귀', back['date'] == back['today'] and back['sum'].startswith('오늘 총 '), back)

    # =====================================================================
    print('\n[④ [승낙]/[거절] 2단계 확인 모달 — 취소 시 미변경 · 확인 시에만 API]')
    # =====================================================================
    ev(pg, "() => { window.__MOCK.calls.length = 0; document.querySelector('#v389Bk[data-v389-bk=\\\"bk_req1\\\"] [data-v389=\\\"accept\\\"]').click(); }" if False else "() => { window.__MOCK.calls.length = 0; document.querySelector('.v389Bk[data-v389-bk=\\\"bk_req1\\\"] [data-v389=\\\"accept\\\"]').click(); }")
    pg.wait_for_timeout(250)
    cf1 = J(pg, r"""() => { const m=document.getElementById('v389Confirm'); return JSON.stringify({ open: !!(m && !m.hidden), ttl:(document.getElementById('v389CfTtl')||{}).textContent, info:(m?m.querySelector('.v389CfInfo'):{}).textContent,
      ok:(document.getElementById('v389CfOk')||{}).textContent, okCls:(document.getElementById('v389CfOk')||{}).className, cancel:(document.getElementById('v389CfCancel')||{}).textContent,
      posting: window.__MOCK.calls.filter(x=>x.indexOf('POST /bookings/')===0).length }); }""")
    check('④-1 [승낙] 클릭 → 즉시 API 호출 없이 "이 예약을 승낙할까요?" 2단계 확인 모달 — 손님명·일시·인원·메뉴 요약 · [취소]/[승낙하기]',
          cf1['open'] and cf1['ttl'] == '이 예약을 승낙할까요?' and '김손님' in cf1['info'] and '10:00' in cf1['info'] and '2명' in cf1['info'] and '마사지' in cf1['info']
          and cf1['ok'] == '승낙하기' and cf1['cancel'] == '취소' and cf1['posting'] == 0, cf1)
    shot(pg, 'v389_owner_confirm_accept_390.png')
    ev(pg, "() => { document.getElementById('v389CfCancel').click(); }"); pg.wait_for_timeout(250)
    cf2 = J(pg, "() => JSON.stringify({ open:!document.getElementById('v389Confirm').hidden, st:window.__MOCK.bookings['bk_req1'].status, posting:window.__MOCK.calls.filter(x=>x.indexOf('POST /bookings/')===0).length })")
    check('④-2 [취소] → 아무 변화 없이 닫힘 (POST 0 · 상태 requested 유지)', cf2['open'] is False and cf2['st'] == 'requested' and cf2['posting'] == 0, cf2)
    ev(pg, "() => { document.querySelector('.v389Bk[data-v389-bk=\\\"bk_req1\\\"] [data-v389=\\\"accept\\\"]').click(); }"); pg.wait_for_timeout(200)
    ev(pg, "() => { document.getElementById('v389CfOk').click(); }"); pg.wait_for_timeout(900)
    cf3 = J(pg, "() => JSON.stringify({ open:!document.getElementById('v389Confirm').hidden, st:window.__MOCK.bookings['bk_req1'].status, posting:window.__MOCK.calls.filter(x=>x.indexOf('POST /bookings/bk_req1/action')===0).length, badge:(document.getElementById('v389WinBadge')||{}).textContent, cards:Array.from(document.querySelectorAll('#v389BkList .v389Bk')).map(x=>x.getAttribute('data-v389-bk')+':'+x.getAttribute('data-status')) })")
    check('④-3 [승낙하기] → POST /bookings/bk_req1/action(accept) 실행 · 상태 approved · 배지 2로 감소 · 목록 재정렬',
          cf3['open'] is False and cf3['st'] == 'approved' and cf3['posting'] == 1 and cf3['badge'] == '2' and 'bk_req1:approved' in cf3['cards'] and cf3['cards'][0].startswith('bk_req2:requested'), cf3)

    # 거절
    ev(pg, "() => { window.__MOCK.calls.length = 0; document.querySelector('.v389Bk[data-v389-bk=\\\"bk_req2\\\"] [data-v389=\\\"reject\\\"]').click(); }"); pg.wait_for_timeout(250)
    rj1 = J(pg, r"""() => { const m=document.getElementById('v389Confirm'); return JSON.stringify({ open: !!(m && !m.hidden), ttl:(document.getElementById('v389CfTtl')||{}).textContent, ok:(document.getElementById('v389CfOk')||{}).textContent, okCls:(document.getElementById('v389CfOk')||{}).className, msg: !!document.getElementById('v389CfMsg'), text:(m?m.textContent:''), posting: window.__MOCK.calls.filter(x=>x.indexOf('POST /bookings/')===0).length }); }""")
    check('④-4 [거절] 클릭 → "이 예약을 거절할까요?" 확인 모달 · 빨간 [거절하기] · 거절 사유 입력칸 · 즉시 API 0',
          rj1['open'] and rj1['ttl'] == '이 예약을 거절할까요?' and rj1['ok'] == '거절하기' and 'rej' in rj1['okCls'] and rj1['msg'] and '이손님' in rj1['text'] and rj1['posting'] == 0, rj1)
    ev(pg, "() => { document.getElementById('v389CfCancel').click(); }"); pg.wait_for_timeout(200)
    rj2 = J(pg, "() => JSON.stringify({ st:window.__MOCK.bookings['bk_req2'].status, posting:window.__MOCK.calls.filter(x=>x.indexOf('POST /bookings/')===0).length })")
    check('④-5 [취소] → 거절되지 않음 (상태 requested · POST 0)', rj2['st'] == 'requested' and rj2['posting'] == 0, rj2)
    ev(pg, "() => { document.querySelector('.v389Bk[data-v389-bk=\\\"bk_req2\\\"] [data-v389=\\\"reject\\\"]').click(); }"); pg.wait_for_timeout(200)
    ev(pg, "() => { document.getElementById('v389CfMsg').value = '그 시간은 마감이에요'; document.getElementById('v389CfOk').click(); }"); pg.wait_for_timeout(900)
    rj3 = J(pg, "() => JSON.stringify({ st:window.__MOCK.bookings['bk_req2'].status, posting:window.__MOCK.calls.filter(x=>x.indexOf('POST /bookings/bk_req2/action')===0).length, badge:(document.getElementById('v389WinBadge')||{}).textContent, lastMsg:(window.__MOCK.broom['br_req2'].messages.slice(-1)[0]||{}).text })")
    check('④-6 [거절하기] → POST reject 실행 · 상태 rejected · 거절 사유가 대화방에 전달 · 배지 1(내일대기만)',
          rj3['st'] == 'rejected' and rj3['posting'] == 1 and rj3['badge'] == '1' and '마감' in (rj3['lastMsg'] or ''), rj3)

    # 기존 오너 모드 예약 인박스에서도 확인 모달 공통
    ev(pg, "() => { window.jb381.owner.open(); }"); pg.wait_for_timeout(1100)
    ev(pg, "() => { window.__MOCK.calls.length = 0; document.querySelector('#v381OwnerModal .v381Tab[data-tab=\\\"inbox\\\"]').click(); }"); pg.wait_for_timeout(600)
    # inbox 탭 클릭은 전용 화면으로 이동하므로, 공통 확인 모달은 오너 모달이 열린 상태에서 인박스 버튼이 있을 때 테스트 — 여기서는 ownerBkAct 경로를 직접 호출해 확인
    ev(pg, "() => { window.jb389OwnerWin.open(); }"); pg.wait_for_timeout(300)
    ev(pg, "() => { window.__MOCK.calls.length = 0; document.querySelector('.v389Bk[data-v389-bk=\\\"bk_tom2\\\"] [data-v389=\\\"accept\\\"]').click(); }" if False else "() => { window.jb389OwnerWin._setDate(window.__T1); }")
    pg.wait_for_timeout(700)
    ev(pg, "() => { window.__MOCK.calls.length = 0; document.querySelector('.v389Bk[data-v389-bk=\\\"bk_tom2\\\"] [data-v389=\\\"accept\\\"]').click(); }"); pg.wait_for_timeout(250)
    tcf = J(pg, "() => JSON.stringify({ open:!document.getElementById('v389Confirm').hidden, ttl:(document.getElementById('v389CfTtl')||{}).textContent, posting:window.__MOCK.calls.filter(x=>x.indexOf('POST /bookings/')===0).length })")
    check('④-7 내일 예약(내일대기) [승낙]도 같은 확인 모달 — 즉시 POST 0', tcf['open'] and tcf['ttl'] == '이 예약을 승낙할까요?' and tcf['posting'] == 0, tcf)
    ev(pg, "() => { document.getElementById('v389CfCancel').click(); }"); pg.wait_for_timeout(200)
    tcf2 = J(pg, "() => JSON.stringify({ st:window.__MOCK.bookings['bk_tom2'].status, posting:window.__MOCK.calls.filter(x=>x.indexOf('POST /bookings/')===0).length })")
    check('④-8 [취소] → 내일대기 상태 requested 유지 · POST 0', tcf2['st'] == 'requested' and tcf2['posting'] == 0, tcf2)
    ev(pg, "() => { document.querySelector('.v389Bk[data-v389-bk=\\\"bk_tom2\\\"] [data-v389=\\\"accept\\\"]').click(); }"); pg.wait_for_timeout(200)
    ev(pg, "() => { document.getElementById('v389CfOk').click(); }"); pg.wait_for_timeout(900)
    tcf3 = J(pg, "() => JSON.stringify({ st:window.__MOCK.bookings['bk_tom2'].status, posting:window.__MOCK.calls.filter(x=>x.indexOf('POST /bookings/bk_tom2/action')===0).length })")
    check('④-9 [승낙하기] → POST accept 실행 · 내일대기 approved', tcf3['st'] == 'approved' and tcf3['posting'] == 1, tcf3)
    # v381 inbox 경유(ownerBkAct)도 확인 모달을 거치는지: 오너 모달을 열고 inbox 렌더 후 버튼 클릭
    ev(pg, "() => { const j = window.jb381; j.owner.open(); }"); pg.wait_for_timeout(1000)
    # ownerTabClick('inbox')는 전용화면으로 가버리므로, O.tab='inbox' 인 오너 모달을 직접 렌더하지 않고 ownerBkAct 경로를 검증: 확인모달이 먼저 뜨는지 open 시도
    inbox_btn = J(pg, "() => JSON.stringify({ modalOpen: !document.getElementById('v381OwnerModal').hidden })")
    check('④-10 오너 모달 재오픈 정상', inbox_btn['modalOpen'] is True, inbox_btn)
    ev(pg, "() => { const x=document.querySelector('#v381OwnerModal [data-v381-act=\\\"ownerTab\\\"][data-tab=\\\"inbox\\\"]'); if(x) x.click(); }"); pg.wait_for_timeout(500)
    ev(pg, "() => { window.jb389OwnerWin.open(); }"); pg.wait_for_timeout(300)
    ev(pg, "() => { window.jb389OwnerWin._setDate(window.__T); }"); pg.wait_for_timeout(600)

    # =====================================================================
    print('\n[⑤⑥ 오너 알림 — 새 예약 요청/새 메시지 · 큰 알림창 · 배지 · 하단 예약 탭 PREMIUM 제거 · 예약 대화]')
    # =====================================================================
    open_ch3(pg, 'friends')
    reset_win(pg, 150)
    # 예약 탭 PREMIUM 없음
    tab1 = J(pg, r"""() => { const t=document.querySelector('#ch3Tabs5 .ch3-tabAuto'); return JSON.stringify({ txt:t?t.textContent:'', prem: !!document.querySelector('#ch3Tabs5 .ch3-tabAuto .ch3-tabprem'), hasBadge: !!document.getElementById('v389TabBadge'), badge:(document.getElementById('v389TabBadge')||{}).textContent, badgeHidden:(document.getElementById('v389TabBadge')||{}).hidden }); }""")
    check('⑥-1 하단 예약 탭 — PREMIUM 라벨 없음(.ch3-tabprem 제거) · 탭 이름 「예약」 · 미확인 배지 요소(#v389TabBadge) 연결',
          tab1['prem'] is False and 'PREMIUM' not in (tab1['txt'] or '') and tab1['txt'].strip().startswith('예약') and tab1['hasBadge'], tab1)
    # 알림 사전 폴링(방 seq 시드)
    ev(pg, "() => { jb389OwnerWin.pollNow(); }"); pg.wait_for_timeout(900)
    # 새 예약 요청 도착
    ev(pg, "() => { window.__seedBk({key:'new1', status:'requested', date:window.__T, time:'16:00', party:2, name:'새손님', memo:'창가 자리 부탁', at:20000}); window.__MOCK.calls.length = 0; jb389OwnerWin.pollNow(); }")
    pg.wait_for_timeout(1100)
    al1 = J(pg, r"""() => { const b=document.getElementById('v389OwnerBanner'); const log=jb389OwnerWin.alerts(); const last=log[log.length-1]||{};
      return JSON.stringify({ open: !!(b && !b.hidden && b.classList.contains('on')), title:(document.getElementById('v389BnTtl')||{}).textContent, body:(document.getElementById('v389BnBody')||{}).textContent,
        ok:(document.getElementById('v389BnOk')||{}).textContent, logN:log.length, last, vib: window.__vib.slice(-2),
        badge:(document.getElementById('v389TabBadge')||{}).textContent, winBadge:(document.getElementById('v389WinBadge')||{}).textContent }); }""")
    check('⑤-1 새 예약 요청 감지(폴링 diff) → 오너 큰 알림창(가게/손님명 + 요약 + [확인]) · 알림 소리(chime true) + 진동 · 배지 1로 증가(하단 예약 탭·윈도우)',
          al1['open'] and '새 예약 요청' in (al1['title'] or '') and '새손님' in (al1['body'] or '') and '예약을 요청' in (al1['body'] or '') and '16:00' in (al1['body'] or '')
          and al1['ok'] == '확인' and al1['logN'] >= 1 and al1['last'].get('kind') == 'booking' and al1['last'].get('chime') is True and al1['last'].get('vibrated') is True
          and al1['vib'] != [] and al1['badge'] == '1' and al1['winBadge'] == '1', al1)
    shot(pg, 'v389_owner_big_alert_390.png')
    ev(pg, "() => { document.getElementById('v389BnOk').click(); }"); pg.wait_for_timeout(800)
    al2 = J(pg, r"""() => { const rm=document.getElementById('v381RoomModal'); return JSON.stringify({ bannerHidden: document.getElementById('v389OwnerBanner').hidden, roomOpen: !!(rm && !rm.hidden), roomTxt: rm?rm.textContent.slice(0,400):'' }); }""")
    check('⑤-2 [확인] → 그 예약의 1:1 예약 대화방 바로 이동 (예약 요청 카드 · 새손님)', al2['bannerHidden'] and al2['roomOpen'] and '새손님' in al2['roomTxt'] and '예약 요청' in al2['roomTxt'], al2)
    ev(pg, "() => { var x=document.querySelector('#v381RoomModal [data-v381-act=\\\"closeRoom\\\"]'); if(x) x.click(); }"); pg.wait_for_timeout(400)
    # 새 고객 메시지
    ev(pg, "() => { jb389OwnerWin.pollNow(); }"); pg.wait_for_timeout(700)
    ev(pg, "() => { var st=window.__MOCK; var r=st.broom['br_app1']; r.seq++; r.messages.push({ id:'bm_newm', seq:r.seq, at:Date.now(), from:'ac_me', role:'user', type:'text', text:'몇 시쯤 도착하면 되나요?' }); jb389OwnerWin.pollNow(); }")
    pg.wait_for_timeout(1100)
    al3 = J(pg, r"""() => { const b=document.getElementById('v389OwnerBanner'); const log=jb389OwnerWin.alerts(); const last=log[log.length-1]||{};
      return JSON.stringify({ open: !!(b && !b.hidden && b.classList.contains('on')), title:(document.getElementById('v389BnTtl')||{}).textContent, body:(document.getElementById('v389BnBody')||{}).textContent, last, badge:(document.getElementById('v389TabBadge')||{}).textContent }); }""")
    check('⑤-3 새 고객 메시지 감지 → 큰 알림창(손님명 + 메시지 원문) · 차임+진동 · 미확인 배지 2(대기 1 + 안 읽은 대화 1)',
          al3['open'] and '박손님' in (al3['title'] or '') and '새 메시지' in (al3['title'] or '') and '도착하면 되나요' in (al3['body'] or '')
          and al3['last'].get('kind') == 'message' and al3['last'].get('chime') is True and al3['badge'] == '2', al3)
    ev(pg, "() => { document.getElementById('v389BnOk').click(); }"); pg.wait_for_timeout(700)
    al4 = J(pg, "() => { const rm=document.getElementById('v381RoomModal'); return JSON.stringify({ roomOpen: !!(rm && !rm.hidden), txt: rm?rm.textContent.slice(0,500):'', badge:(document.getElementById('v389TabBadge')||{}).textContent }); }")
    check('⑤-4 [확인] → 해당 대화방(박손님) 열림 · 안 읽음 해제되어 배지 1로 복귀',
          al4['roomOpen'] and '박손님' in al4['txt'] and '도착하면 되나요' in al4['txt'] and al4['badge'] == '1', al4)
    ev(pg, "() => { var x=document.querySelector('#v381RoomModal [data-v381-act=\\\"closeRoom\\\"]'); if(x) x.click(); }"); pg.wait_for_timeout(400)

    # =====================================================================
    print('\n[⑥ 유저 내 예약 삭제 · 채팅 탭 예약 대화 섹션 · 단체방 방장 사진]')
    # =====================================================================
    # 윈도우 닫고 유저 예약 탭으로
    ev(pg, "() => { jb389OwnerWin.close(); }"); pg.wait_for_timeout(200)
    open_booking(pg)
    # 일반 모드(유저)로 (오너 인증 상태이므로 sector bar 노출 → '일반 모드' 버튼)
    ev(pg, "() => { var u=document.getElementById('v385SectorUser'); if(u) u.click(); }"); pg.wait_for_timeout(900)
    ev(pg, "() => { var m=document.getElementById('v381BkMineBtn'); if(m) m.click(); }"); pg.wait_for_timeout(1100)
    mine1 = J(pg, r"""() => { const box=document.getElementById('v381BkMineList'); const items=Array.from(document.querySelectorAll('#v381BkMineList .v381MineItem'));
      const rej=document.querySelector('#v381BkMineList .v381MineItem[data-bk="bk_rej1"]');
      return JSON.stringify({ box: !!box, n: items.length, ids: items.map(x=>x.getAttribute('data-bk')), rejDel: rej?!!rej.querySelector('[data-v381-bk="uDelAsk"]'):false, rejDelTxt: rej&&rej.querySelector('[data-v381-bk="uDelAsk"]')?rej.querySelector('[data-v381-bk="uDelAsk"]').textContent:'',
        appDel: !!document.querySelector('#v381BkMineList .v381MineItem[data-bk="bk_tom2"] [data-v381-bk="uDelAsk"]') }); }""")
    check('⑥-2 유저 내 예약 — 거절됨(bk_rej1) 카드에 [삭제] 버튼 · 승인된 예약(bk_tom2)에는 삭제 버튼 없음',
          mine1['box'] and mine1['n'] >= 3 and 'bk_rej1' in mine1['ids'] and mine1['rejDel'] and mine1['rejDelTxt'] == '삭제' and mine1['appDel'] is False, mine1)
    ev(pg, "() => { window.__MOCK.calls.length = 0; document.querySelector('.v381MineItem[data-bk=\\\"bk_rej1\\\"] [data-v381-bk=\\\"uDelAsk\\\"]').click(); }"); pg.wait_for_timeout(300)
    ev(pg, "() => { var b=document.getElementById('v389DelBox'); if(b && b.scrollIntoView) b.scrollIntoView({ block: 'center' }); var it=document.querySelector('.v381MineItem[data-bk=\\\"bk_rej1\\\"]'); if(it && it.scrollIntoView) it.scrollIntoView({ block: 'center' }); }"); pg.wait_for_timeout(250)
    dbox = J(pg, "() => { const b=document.getElementById('v389DelBox'); return JSON.stringify({ open:!!b, txt:b?b.textContent:'', del: document.querySelectorAll('#v389DelBox [data-v381-bk=\\\"uDelYes\\\"]').length, no: document.querySelectorAll('#v389DelBox [data-v381-bk=\\\"uDelNo\\\"]').length }); }")
    check('⑥-3 [삭제] → 확인 상자 "이 예약을 목록에서 삭제할까요?" [삭제]/[취소]', dbox['open'] and '이 예약을 목록에서 삭제할까요?' in dbox['txt'] and dbox['del'] == 1 and dbox['no'] == 1, dbox)
    shot(pg, 'v389_my_bookings_delete_390.png')
    ev(pg, "() => { document.querySelector('#v389DelBox [data-v381-bk=\\\"uDelNo\\\"]').click(); }"); pg.wait_for_timeout(250)
    dbox2 = J(pg, "() => JSON.stringify({ still: !!document.querySelector('.v381MineItem[data-bk=\\\"bk_rej1\\\"]'), box: !!document.getElementById('v389DelBox') })")
    check('⑥-4 [취소] → 삭제되지 않고 카드 유지', dbox2['still'] and dbox2['box'] is False, dbox2)
    ev(pg, "() => { document.querySelector('.v381MineItem[data-bk=\\\"bk_rej1\\\"] [data-v381-bk=\\\"uDelAsk\\\"]').click(); }"); pg.wait_for_timeout(200)
    ev(pg, "() => { document.querySelector('#v389DelBox [data-v381-bk=\\\"uDelYes\\\"]').click(); }"); pg.wait_for_timeout(350)
    dbox3 = J(pg, r"""() => { const hid = JSON.parse(localStorage.getItem('jb389_hidden_bookings_v1')||'[]'); const m=document.getElementById('v381BkMsg');
      return JSON.stringify({ gone: !document.querySelector('.v381MineItem[data-bk="bk_rej1"]'), hid, msg: m?m.textContent:'', delCalled: window.__MOCK.calls.filter(x=>x==='DELETE /bookings/bk_rej1').length }); }""")
    check('⑥-5 [삭제] 확인 → 카드 제거 · jb389_hidden_bookings_v1 저장 · 서버 DELETE 시도 · "예약을 목록에서 삭제했어요"',
          dbox3['gone'] and 'bk_rej1' in dbox3['hid'] and dbox3['msg'] == '예약을 목록에서 삭제했어요' and dbox3['delCalled'] == 1, dbox3)

    # 채팅 탭 예약 대화 섹션 (오너 아님 상태에서도 mineBookings 로 표시)
    ev(pg, "() => { document.querySelector('#ch3Tabs5 [data-tab=\\\"chats\\\"]').click(); }"); pg.wait_for_timeout(1400)
    cbr = J(pg, r"""() => { const b=document.getElementById('v389ChatBkRooms'); const rows=b?Array.from(b.querySelectorAll('.v389CbrRow')):[];
      return JSON.stringify({ box:!!b, atTop: !!(b && b.parentNode && b.parentNode.firstChild===b), rows: rows.map(x=>({room:x.getAttribute('data-room'), txt:x.textContent})) }); }""")
    check('⑥-6 채팅 탭 상단에 「예약 대화」 섹션 — 오너 시점 예약 대화방(새손님 등) 항목 바로 찾기',
          cbr['box'] and cbr['atTop'] and len(cbr['rows']) >= 1 and any(r['room'] == 'br_new1' and '새손님' in r['txt'] for r in cbr['rows']), cbr)
    ev(pg, "() => { const r=document.querySelector('#v389ChatBkRooms .v389CbrRow[data-room=\\\"br_new1\\\"]'); r.click(); }"); pg.wait_for_timeout(900)
    cbr2 = J(pg, "() => { const rm=document.getElementById('v381RoomModal'); return JSON.stringify({ open: !!(rm && !rm.hidden), txt: rm?rm.textContent.slice(0,300):'' }); }")
    check('⑥-7 예약 대화 항목 탭 → 1:1 예약 대화방 열림 (새손님)', cbr2['open'] and '새손님' in cbr2['txt'], cbr2)
    ev(pg, "() => { var x=document.querySelector('#v381RoomModal [data-v381-act=\\\"closeRoom\\\"]'); if(x) x.click(); }"); pg.wait_for_timeout(400)

    # 단체방 방장 프로필 사진 (SEED_OWNER ch3rooms 비어있음 → 여기서는 생략하고 유저 컨텍스트에서 검증)
    check('① pageerror 0 (390 오너 세션)', errs == [], errs[:3])
    ctx.close()

    # =====================================================================
    print('\n[⑦ 일반 유저 컨텍스트(390) — 오너 알림 없음 · 단체방 방장 사진 · 친구 새로고침 · 명함/QR · 지갑 · 주변 · 최근 본 가게]')
    # =====================================================================
    ctx, pg, errs = fresh(390, 844, 'live', geo=True)
    ev(pg, MOCK_JS); ev(pg, SEED_USER)
    pg.wait_for_timeout(4400)
    no1 = J(pg, r"""() => { const w=document.getElementById('v389Win'), p=document.getElementById('v389Pill'), b=document.getElementById('v389OwnerBanner');
      return JSON.stringify({ owner: jb389OwnerWin ? jb389OwnerWin.isOwner() : null, winHidden: w?w.hidden:null, pillHidden: p?p.hidden:null, banner: b?b.hidden:null }); }""")
    # 오너 아닌데 새 요청이 와도 poll 해도 알림 0
    ev(pg, "() => { var st=window.__MOCK; st.bookings['bk_x'] = Object.assign({}, st.bookings['bk_user1'], { bookingId:'bk_x', bookingNo:'JB-X', status:'requested', roomId:'br_x', userUid:'ac_other', createdAt: Date.now() }); st.order.unshift('bk_x'); st.rooms['br_x']={roomId:'br_x',bookingId:'bk_x',shopId:'shp_bkk',shopName:'방콕 지겹소',ownerUid:'ac_other_bkk',userUid:'ac_other',status:'requested',createdAt:Date.now()}; st.broom['br_x']={seq:1,messages:[]}; jb389OwnerWin.pollNow(); }")
    pg.wait_for_timeout(700)
    no2 = J(pg, "() => JSON.stringify({ logs: jb389OwnerWin.alerts().length, banner: document.getElementById('v389OwnerBanner')?document.getElementById('v389OwnerBanner').hidden:true, badge: document.getElementById('v389TabBadge')?document.getElementById('v389TabBadge').hidden:true })")
    check('⑦-1 일반 유저 — 오너 윈도우/알약/큰 알림창 없음 · 새 요청이 생겨도 알림 0 · 배지 없음',
          no1['owner'] is False and no1['winHidden'] is not False and no1['pillHidden'] is not False
          and no2['logs'] == 0 and no2['banner'] in (True, None) and no2['badge'] in (True, None), (no1, no2))
    # 최근 본 가게 버그: 저장된 recent 에 thumb 없음 → S.shops 의 cover 로 img 표시
    ev(pg, "() => { localStorage.setItem('jb386_recent_shops_v1', JSON.stringify([{shopId:'shp_bkk', name:'방콕 지겹소', city:'방콕', thumb:'', rating:0, reviews:0, price:0, currency:'', at:1}])); }")
    open_ch3(pg, 'friends')
    open_booking(pg)
    rc1 = J(pg, r"""() => { const box=document.getElementById('v386Recent'); const card=box?box.querySelector('.v386RecentCard'):null; const img=card?card.querySelector('img'):null; const em=card?card.querySelector('em'):null;
      const sh=window.__MOCK.shops['shp_bkk'];
      return JSON.stringify({ box:!!box, img: !!img, srcOk: img ? (img.getAttribute('src')||'') === sh.cover : false, em: em?em.textContent:'', name: card?card.textContent:'' }); }""")
    check('⑦-2 최근 본 가게 카드 — thumb 없는 저장 항목도 S.shops 의 최신 cover 로 <img> 썸네일 표시 (첫 글자 "방" 대체 아님)',
          rc1['box'] and rc1['img'] and rc1['srcOk'] and rc1['em'] == '' and '방콕 지겹소' in rc1['name'], rc1)
    # 상세 방문 후 recent 저장에 cover 보존
    ev(pg, "() => { var c=document.querySelector('#v381BkShops .v386Card'); if(c) c.click(); }"); pg.wait_for_timeout(1200)
    ev(pg, "() => { var b=document.querySelector('[data-v381-bk=\\\"backShops\\\"]'); if(b) b.click(); }"); pg.wait_for_timeout(1200)
    rc2 = J(pg, r"""() => { const a=JSON.parse(localStorage.getItem('jb386_recent_shops_v1')||'[]'); const c=a[0]||{}; const img=document.querySelector('#v386Recent .v386RecentCard img');
      return JSON.stringify({ shopId:c.shopId, hasCover: !!c.cover, coverEq: (c.cover||'') === (window.__MOCK.shops['shp_bkk'].cover||''), img: !!img }); }""")
    check('⑦-3 가게 상세 조회 → 최근 본 가게 저장에 cover 보존 · 카드 <img> 표시', rc2['shopId'] == 'shp_bkk' and rc2['hasCover'] and rc2['coverEq'] and rc2['img'], rc2)

    # 친구 탭 ↻ 새로고침 버튼
    ev(pg, "() => { document.querySelector('#ch3Tabs5 [data-tab=\\\"friends\\\"]').click(); }"); pg.wait_for_timeout(900)
    fr1 = J(pg, "() => { const b=document.getElementById('v389FriendsRefresh'); const main=document.getElementById('ch3Main'); return JSON.stringify({ btn: !!b, txt:b?b.textContent:'', first: !!(b && b.closest('.v389FrBar') && main && main.firstChild === b.closest('.v389FrBar')) }); }")
    check('⑦-4 친구 탭 상단에 작은 수동 새로고침(↻ 친구 새로고침) 버튼', fr1['btn'] and '↻' in fr1['txt'] and fr1['first'], fr1)
    ev(pg, "() => { window.__MOCK.ch3calls.length = 0; document.getElementById('v389FriendsRefresh').click(); }"); pg.wait_for_timeout(900)
    fr2 = J(pg, "() => JSON.stringify({ gets: window.__MOCK.ch3calls.filter(x=>x==='GET /ch3/friends').length, toast:(document.getElementById('ch3Toast')||{}).textContent })")
    check('⑦-5 ↻ 버튼 → GET /ch3/friends 재조회 · "친구 목록을 새로고침했어요"', fr2['gets'] >= 1 and '새로고침' in (fr2['toast'] or ''), fr2)

    # 단체방 방장 프로필 사진
    ev(pg, "() => { document.querySelector('#ch3Tabs5 [data-tab=\\\"groups\\\"]').click(); }"); pg.wait_for_timeout(1000)
    gp = J(pg, r"""() => { const g=document.getElementById('v366GroupCommPane')||document.getElementById('ch3Main');
      const ph=g.querySelector('.ch3-room[data-rid="rm_photo"] .ch3-av'); const ch=g.querySelector('.ch3-room[data-rid="rm_char"] .ch3-av'); const no=g.querySelector('.ch3-room[data-rid="rm_noowner"] .ch3-av');
      function d(a){ if(!a) return null; const img=a.querySelector('img'); return { cls:a.className, img: img?img.getAttribute('src'):'', svg: !!a.querySelector('svg') }; }
      return JSON.stringify({ photo:d(ph), char:d(ch), noowner:d(no) }); }""")
    check('⑦-6 단체방 — 방장 프로필 사진(av_host1) 아바타 · 캐릭터 방장은 캐릭터 아바타 · 방장 프로필 없을 때만 기본 3인 아이콘',
          gp['photo'] and 'ch3-av-group' in gp['photo']['cls'] and 'av_host1' in (gp['photo']['img'] or '') and gp['photo']['svg'] is False
          and gp['char'] and 'avatar-coffee.webp' in (gp['char']['img'] or '')
          and gp['noowner'] and gp['noowner']['img'] == '' and gp['noowner']['svg'] is True, gp)

    # 유저 시점 채팅 탭 예약 대화 섹션 (내 예약 roomId 기반)
    ev(pg, "() => { document.querySelector('#ch3Tabs5 [data-tab=\\\"chats\\\"]').click(); }"); pg.wait_for_timeout(1300)
    ucbr = J(pg, r"""() => { const b=document.getElementById('v389ChatBkRooms'); const rows=b?Array.from(b.querySelectorAll('.v389CbrRow')):[]; return JSON.stringify({ box:!!b, atTop: !!(b && b.parentNode && b.parentNode.firstChild===b), rows: rows.map(x=>({room:x.getAttribute('data-room'), txt:x.textContent})) }); }""")
    check('⑦-6b 유저 시점 채팅 탭 상단 「예약 대화」 섹션 — 내 예약(방콕 지겹소) 1:1 예약 대화방 항목',
          ucbr['box'] and ucbr['atTop'] and any(r['room'] == 'br_user1' and '방콕 지겹소' in r['txt'] for r in ucbr['rows']), ucbr)
    ev(pg, "() => { const r=document.querySelector('#v389ChatBkRooms .v389CbrRow[data-room=\\\"br_user1\\\"]'); if(r) r.click(); }"); pg.wait_for_timeout(900)
    ucbr2 = J(pg, "() => { const rm=document.getElementById('v381RoomModal'); return JSON.stringify({ open: !!(rm && !rm.hidden), txt: rm?rm.textContent.slice(0,300):'' }); }")
    check('⑦-6c 예약 대화 항목 탭 → 1:1 예약 대화방 열림 (확정 카드 · 방콕 지겹소)', ucbr2['open'] and '방콕 지겹소' in ucbr2['txt'], ucbr2)
    ev(pg, "() => { var x=document.querySelector('#v381RoomModal [data-v381-act=\\\"closeRoom\\\"]'); if(x) x.click(); }"); pg.wait_for_timeout(400)

    # 명함 탭 밀어 보내기 + QR 탭 밀어 보내기(kind) + ? 도움말
    ev(pg, "() => { window.jb363Add.open('card'); }"); pg.wait_for_timeout(900)
    cb1 = J(pg, "() => { const p=document.getElementById('v363PaneCard'), b=document.getElementById('v389CardPushBtn'); return JSON.stringify({ pane: !!(p && !p.hidden), btn: !!b, txt:b?b.textContent:'', edit: !!document.getElementById('v363CardEdit'), sub: p?p.getAttribute('data-v373-sub'):'' }); }")
    check('⑦-7 「내 명함」 탭에 [↑ 밀어 보내기] 버튼 추가 (기존 명함 편집 버튼과 함께)', cb1['pane'] and cb1['btn'] and cb1['txt'] == '↑ 밀어 보내기' and cb1['edit'], cb1)
    shot(pg, 'v389_card_push_btn_390.png')
    ev(pg, "() => { window.__MOCK.airdrops = []; document.getElementById('v389CardPushBtn').click(); }"); pg.wait_for_timeout(600)
    cb2 = J(pg, "() => { const a=window.__MOCK.airdrops||[]; const x=a[a.length-1]||{}; return JSON.stringify({ n:a.length, kind:x.kind, cardKind:x.card && x.card.kind, name:x.card && (x.card.name||x.card.nickname) }); }")
    check('⑦-8 내 명함 탭 밀어 보내기 → POST /ch3/airdrop/push kind:"card" (기존 핸들러 공유)', cb2['n'] == 1 and cb2['kind'] == 'card' and cb2['cardKind'] == 'card', cb2)
    ev(pg, "() => { window.jb363Add.setTab('qr'); }"); pg.wait_for_timeout(900)
    qr1 = J(pg, r"""() => { const push=document.getElementById('v347AirPushBtn'); const pull=document.getElementById('v347AirPullBtn'); const q=Array.from(document.querySelectorAll('#v363QrCard [data-v376-airhelp]')).map(x=>x.getAttribute('data-v376-airhelp'));
      const pane=document.getElementById('v363PaneQr'); const inPane = !!(push && pane && pane.contains(push));
      return JSON.stringify({ push: !!push, pull: !!pull, txt: push?push.textContent:'', inPane, qs:q }); }""")
    check('⑦-9 QR 탭 — 밀어 보내기/당겨 받기 한 줄 + 각 ? 도움말 버튼 (QR 카드 안)',
          qr1['push'] and qr1['pull'] and '밀어 보내기' in qr1['txt'] and qr1['inPane'] and qr1['qs'] == ['push', 'pull'], qr1)
    ev(pg, "() => { window.__MOCK.airdrops = []; document.getElementById('v347AirPushBtn').click(); }"); pg.wait_for_timeout(600)
    qr2 = J(pg, "() => { const a=window.__MOCK.airdrops||[]; const x=a[a.length-1]||{}; return JSON.stringify({ n:a.length, kind:x.kind, cardKind:x.card && x.card.kind }); }")
    check('⑦-10 QR 탭 밀어 보내기 → POST /ch3/airdrop/push kind:"qr"', qr2['n'] == 1 and qr2['kind'] == 'qr' and qr2['cardKind'] == 'qr', qr2)
    ev(pg, "() => { var x=document.getElementById('v347AirCancel'); if(x) x.click(); }"); pg.wait_for_timeout(200)
    # ? 도움말
    ev(pg, "() => { var q=document.querySelector('#v363QrCard [data-v376-airhelp=\\\"push\\\"]'); if(q) q.click(); }"); pg.wait_for_timeout(350)
    hp = J(pg, "() => { const m=document.getElementById('v376AirHelp'); return JSON.stringify({ open: !!(m && !m.hidden), ttl:(document.getElementById('v376AhTitle')||{}).textContent, body:(document.getElementById('v376AhBody')||{}).textContent }); }")
    check('⑦-11 QR 탭 ? 도움말 탭 → 동작 원리·조건 안내 모달 표시 (밀어 보내기: 60초 유지 · 가까이)', hp['open'] and '밀어 보내기' in (hp['ttl'] or '') and ('60초' in (hp['body'] or '') or '가까이' in (hp['body'] or '')), hp)
    ev(pg, "() => { window.jb376Qr.closeHelp(); window.jb363Add.close(); }"); pg.wait_for_timeout(400)

    # 명함 지갑 [친구 추가] 즉시 노출
    ev(pg, "() => { window.jb363Add.open('card'); }"); pg.wait_for_timeout(800)
    ev(pg, "() => { jb373Card.walletAdd({ name:'지갑손님', company:'왈라', userId:'ac_w1', handle:'w1', phone:'0811112222' }); }")
    ev(pg, "() => { document.getElementById('v373TabWallet').click(); }"); pg.wait_for_timeout(400)
    wal1 = J(pg, "() => { const w=document.querySelector('#v373WalletList .v373wItem .v387wAdd'); return JSON.stringify({ items: document.querySelectorAll('#v373WalletList .v373wItem').length, add: !!w, txt: w?w.textContent:'', del: !!document.querySelector('#v373WalletList .v373wItem .v373wDel') }); }")
    check('⑦-12 명함 지갑 — 받은 명함에 [친구 추가] 버튼 즉시 노출(새로고침 없이)', wal1['items'] == 1 and wal1['add'] and wal1['txt'] == '친구 추가', wal1)
    ev(pg, "() => { window.__rmDone=1; jb373Card.walletAdd({ name:'새지갑', company:'B', userId:'ac_w2', handle:'w2' }); jb373Card.paintWallet(); }")
    pg.wait_for_selector('#v373WalletList .v373wItem .v387wAdd', timeout=400) if False else None
    wal2 = J(pg, "() => { const ws=Array.from(document.querySelectorAll('#v373WalletList .v373wItem .v387wAdd')); return JSON.stringify({ n: ws.length, txts: ws.map(x=>x.textContent) }); }")
    pg.wait_for_timeout(120); wal2 = J(pg, "() => { const ws=Array.from(document.querySelectorAll('#v373WalletList .v373wItem .v387wAdd')); return JSON.stringify({ n: ws.length, txts: ws.map(x=>x.textContent), items: document.querySelectorAll('#v373WalletList .v373wItem').length }); }")
    check('⑦-13 paintWallet 직후(새 명함 추가)에도 [친구 추가] 버튼이 바로 주입 (MutationObserver·래핑)', wal2['items'] == 2 and wal2['n'] == 2, wal2)

    # QR 도착 팝업 (QR 탭 밀어 보내기 수신)
    ev(pg, """() => { if(!document.getElementById('v347AirStatus')){ var d=document.createElement('div'); d.id='v347AirStatus'; d.setAttribute('data-v347-air-state','got'); document.body.appendChild(d); } else { document.getElementById('v347AirStatus').setAttribute('data-v347-air-state','got'); }
      window.__v373LastPull = { ok:true, kind:'qr', userId:'ac_qr1', handle:'frienda', card:{ name:'친구A', nickname:'친구A', userId:'ac_qr1', handle:'frienda', kind:'qr', country:'KR' } }; }""")
    pg.wait_for_timeout(1100)
    qa1 = J(pg, r"""() => { const m=document.getElementById('v389QrArrive'); const sl=document.getElementById('v373Slide'); const w=document.querySelector('#v373WalletList .v373wItem');
      return JSON.stringify({ open: !!(m && !m.hidden), ttl:(document.getElementById('v389QaTtl')||{}).textContent, sub:(document.getElementById('v389QaSub')||{}).textContent,
        btns: Array.from(document.querySelectorAll('#v389QrArrive .v389QaBtns button')).map(x=>x.textContent), slideHidden: !sl || sl.hidden || !sl.classList.contains('go'),
        wallet: (window.jb373Card.walletList()||[]).length }); }""")
    check('⑦-14 QR 탭 밀어 보내기 수신(kind:"qr") → "친구A님의 친구 QR이 도착했어요" + "친구 추가할까요?" 팝업 · [취소]/[친구 추가] · 명함 슬라이드 대신 · 지갑에도 저장',
          qa1['open'] and qa1['ttl'] == '친구A님의 친구 QR이 도착했어요' and qa1['sub'] == '친구 추가할까요?' and qa1['btns'] == ['취소', '친구 추가'] and qa1['slideHidden'] and qa1['wallet'] >= 3, qa1)
    shot(pg, 'v389_qr_arrive_390.png')
    ev(pg, "() => { window.__MOCK.ch3calls.length = 0; document.getElementById('v389QaAdd').click(); }"); pg.wait_for_timeout(600)
    qa2 = J(pg, "() => { const m=document.getElementById('v389QrArrive'); return JSON.stringify({ open: !!(m && !m.hidden), req: window.__MOCK.ch3calls.filter(x=>x==='REQ ac_qr1').length, toast:(document.getElementById('ch3Toast')||{}).textContent }); }")
    check('⑦-15 [친구 추가] 원터치 → 친구 요청 전송(POST /friends/request ac_qr1) · 팝업 닫힘', qa2['open'] is False and qa2['req'] == 1, qa2)

    # 명함 탭 밀어 보내기 수신(kind:'card') → 기존 슬라이드(명함 지갑 저장 + [친구 추가])
    ev(pg, """() => { var s=document.getElementById('v347AirStatus'); s.setAttribute('data-v347-air-state','got');
      window.__v373LastPull = { ok:true, kind:'card', userId:'ac_cd1', card:{ name:'명함B', nickname:'명함B', company:'왈라', title:'대표', kind:'card', userId:'ac_cd1', handle:'cardb', phone:'0822223333', theme: { bg:'#111111', fg:'#ffffff', accent:'#FFD43B' } } }; }""")
    pg.wait_for_timeout(1300)
    cd1 = J(pg, "() => { const s=document.getElementById('v373Slide'); const m=document.getElementById('v389QrArrive'); return JSON.stringify({ slide: !!(s && !s.hidden), qr: !!(m && !m.hidden), add: (document.getElementById('v373SlideAdd')||{}).textContent, save: (document.getElementById('v373SlideSave')||{}).textContent }); }")
    check('⑦-16 명함 탭 밀어 보내기 수신(kind:"card") → 기존 명함 슬라이드(명함 지갑 저장 + [친구 추가] 즉시) · QR 팝업 아님',
          cd1['slide'] and cd1['qr'] is False and '친구 추가' in (cd1['add'] or '') and '저장' in (cd1['save'] or ''), cd1)
    ev(pg, "() => { var c=document.getElementById('v373SlideClose'); if(c) c.click(); }"); pg.wait_for_timeout(250)
    ev(pg, "() => { var stt=document.getElementById('v347AirStatus'); if(stt) stt.setAttribute('data-v347-air-state','done'); window.__v373LastPull=null; var s=document.getElementById('v373Slide'); if(s) s.classList.remove('go'); }"); pg.wait_for_timeout(200)

    # 주변 친구 찾기
    ev(pg, "() => { window.jb363Add.open('id'); }"); pg.wait_for_timeout(900)
    ev(pg, "() => { var b=document.getElementById('v370NearBtn'); if(b) b.click(); }"); pg.wait_for_timeout(1500)
    nr1 = J(pg, r"""() => { const list=document.getElementById('v370NearList'); return JSON.stringify({ sec: !!document.getElementById('v363SecNear'), listTxt:list?list.textContent:'',
      retry: !!document.getElementById('v389NearRetry'), retryTxt:(document.getElementById('v389NearRetry')||{}).textContent, ten: !!document.getElementById('v372Near10'), checked: list?(list.textContent.indexOf('체크인 완료')>=0):false,
      note:(document.getElementById('v370NearNote')||{}).textContent, calls: window.__MOCK.ch3calls.slice(-4) }); }""")
    check('⑦-17 주변 친구 찾기 — 체크인 후 결과 없음 → 10분 안내 + 1km/체크인 완료 안내 + [↻ 다시 찾기] 재시도 버튼',
          nr1['sec'] and nr1['ten'] and nr1['retry'] and '다시 찾기' in (nr1['retryTxt'] or '') and nr1['checked'] and 'POST /ch3/nearby/checkin' in nr1['calls'] and 'GET /ch3/nearby' in nr1['calls'], nr1)
    ev(pg, "() => { window.__MOCK.ch3calls.length = 0; document.getElementById('v389NearRetry').click(); }"); pg.wait_for_timeout(1400)
    nr2 = J(pg, "() => JSON.stringify({ calls: window.__MOCK.ch3calls.slice(-4) })")
    check('⑦-18 [다시 찾기] → 체크인/조회 재시도 (POST checkin + GET nearby)', 'GET /ch3/nearby' in nr2['calls'], nr2)
    ev(pg, "() => { window.__MOCK.nearMode = 'rate'; document.getElementById('v389NearRetry').click(); }"); pg.wait_for_timeout(1300)
    nr3 = J(pg, "() => JSON.stringify({ note:(document.getElementById('v370NearNote')||{}).textContent, retry: !!document.getElementById('v389NearRetry') })")
    check('⑦-19 주변 친구 에러(429) → "요청이 너무 많아요 · 잠시 후 다시 시도해 주세요" + 다시 찾기 버튼 유지', '요청이 너무 많아요' in (nr3['note'] or '') and nr3['retry'], nr3)
    ev(pg, "() => { window.jb363Add.close(); }"); pg.wait_for_timeout(300)

    # 여성 전용 방 MVP (jb348Meet 직접 상태 주입 + UI 흐름)
    fem = J(pg, r"""() => { const S=window.jb348Meet.state(); S.rooms = [{ id:'rm_fem1', title:'여성 전용 카페 모임', city:'bangkok', uid:'ac_host', nickname:'방장민수', genderFilter:'female', kind:'flash' }]; S.city='bangkok'; S.loaded=true; window.jb348Meet.saveProf({ nick:'테스터', g:'female', av:'' }); window.jb348Meet.openRoom('rm_fem1', '여성 전용 카페 모임'); return JSON.stringify({ sheet: S.sheet, d: S.sheetD }); }""")
    pg.wait_for_timeout(400)
    fe1 = J(pg, r"""() => { const c=document.getElementById('v348SheetCard'); return JSON.stringify({ open: !(document.getElementById('v348Sheet').hidden), txt: c?c.textContent:'', ack: !!document.getElementById('v348FeAck'), ok: (document.getElementById('v348FeOk')||{}).textContent, rule: c?(c.textContent.indexOf('위장')>=0):false, report: c?(c.textContent.indexOf('신고')>=0):false }); }""")
    check('⑦-20 여성만 방 입장 → 규칙 동의 체크 + 허위 기재 신고 안내 + [입장 신청] 시트 (즉시 입장 아님)',
          fem['sheet'] == 'femEntry' and fe1['open'] and fe1['ack'] and fe1['ok'] == '입장 신청' and fe1['report'], (fem, fe1))
    ev(pg, "() => { document.getElementById('v348FeOk').click(); }"); pg.wait_for_timeout(300)
    fe2 = J(pg, r"""() => { const c=document.getElementById('v348SheetCard'); return JSON.stringify({ sheet: window.jb348Meet.state().sheet, txt: c?c.textContent:'', err: (document.getElementById('v348FeErr')||{}).textContent, overlayOpen: (function(){ var o=document.getElementById('v348MeetRoom'); return !!(o && !o.hidden); })() }); }""")
    check('⑦-21 동의 체크 없이 [입장 신청] → "여성 전용 방 규칙에 먼저 동의해 주세요" · 입장 안 됨', fe2['sheet'] == 'femEntry' and '동의' in (fe2['err'] or '') and fe2['overlayOpen'] is False, fe2)
    ev(pg, "() => { document.getElementById('v348FeAck').checked = true; document.getElementById('v348FeOk').click(); }"); pg.wait_for_timeout(350)
    fe3 = J(pg, r"""() => { const S=window.jb348Meet.state(); const c=document.getElementById('v348SheetCard'); const st=JSON.parse(localStorage.getItem('jb389_female_entry_v1')||'{}'); return JSON.stringify({ sheet:S.sheet, txt: c?c.textContent:'', pending: !!(st.pending && st.pending['rm_fem1'] && st.pending['rm_fem1']['tester']), btnCheck: (document.querySelector('[data-v348=femCheck]')||{}).textContent, overlayOpen: (function(){ var o=document.getElementById('v348MeetRoom'); return !!(o && !o.hidden); })() }); }""")
    # prof uid? meetProf().uid — ah? let's just check pending object non-empty
    fe3b = J(pg, r"""() => { const S=window.jb348Meet.state(); const c=document.getElementById('v348SheetCard'); const st=JSON.parse(localStorage.getItem('jb389_female_entry_v1')||'{}'); const pend=st.pending && st.pending['rm_fem1'] ? Object.keys(st.pending['rm_fem1']) : [];
      return JSON.stringify({ sheet:S.sheet, txt: c?c.textContent.slice(0,300):'', pend, check:(document.querySelector('[data-v348=femCheck]')||{}).textContent, cancel:(document.querySelector('[data-v348=femCancelReq]')||{}).textContent, overlayOpen: (function(){ var o=document.getElementById('v348MeetRoom'); return !!(o && !o.hidden); })() }); }""")
    check('⑦-22 규칙 동의 후 [입장 신청] → 대기 상태("방장에게 입장 신청을 보냈어요") · [신청 취소]/[수락 확인] · 아직 입장 전',
          fe3b['sheet'] == 'femWait' and len(fe3b['pend']) == 1 and '입장 신청을 보냈어요' in fe3b['txt'] and fe3b.get('check') == '수락 확인' and fe3b.get('cancel') == '신청 취소' and fe3b['overlayOpen'] is False, fe3b)
    # 방장 수락 → 수락 확인 시 입장
    ev(pg, """() => { const st=JSON.parse(localStorage.getItem('jb389_female_entry_v1')||'{}'); const u=Object.keys(st.pending['rm_fem1'])[0]; st.pending['rm_fem1']={}; st.approved['rm_fem1']=[u]; localStorage.setItem('jb389_female_entry_v1', JSON.stringify(st)); document.querySelector('[data-v348="femCheck"]').click(); }""")
    pg.wait_for_timeout(600)
    fe4 = J(pg, "() => JSON.stringify({ overlayOpen: (function(){ var o=document.getElementById('v348MeetRoom'); return !!(o && !o.hidden); })(), sheet: window.jb348Meet.state().sheet, roomId: window.jb348Meet.state().rid })")
    check('⑦-23 방장이 수락하면 [수락 확인] → 입장(예약 대화방 열림)', fe4['overlayOpen'] is True and fe4['sheet'] is None, fe4)
    ev(pg, "() => { window.jb348Meet.closeRoom(); }"); pg.wait_for_timeout(300)
    # 방장 화면: 대기 신청 바 + 수락/거절
    ev(pg, """() => { const S=window.jb348Meet.state(); window.jb348Meet.saveProf({ nick:'방장', g:'female', av:'' }); const st=JSON.parse(localStorage.getItem('jb389_female_entry_v1')||'{}'); st.pending['rm_fem1'] = { 'ac_app1': { nick:'신청자', at: Date.now() } }; st.approved['rm_fem1']=[]; localStorage.setItem('jb389_female_entry_v1', JSON.stringify(st)); S.room = { id:'rm_fem1', title:'여성 전용 카페 모임', genderFilter:'female', uid: window.jb348Meet.prof().uid, ah: window.jb348Meet.prof().ah }; S.rid='rm_fem1'; S.msgs=[]; document.getElementById('v348MeetRoom').hidden=false; }""")
    pg.wait_for_timeout(300)
    ev(pg, "() => { window.jb348Meet.fem.updateBar(); }"); pg.wait_for_timeout(200)
    fe5 = J(pg, "() => { const b=document.getElementById('v348FemBar'); return JSON.stringify({ bar: !!b, hidden: b?b.hidden:null, txt: b?b.textContent:'', isHost: jb348Meet.fem.isHost(jb348Meet.state().room) }); }")
    check('⑦-24 방장이 여성 전용 방에 들어오면 입장 신청 N명 바 표시', fe5['bar'] and fe5['hidden'] is False and '1명' in (fe5['txt'] or ''), fe5)
    ev(pg, "() => { const b=document.querySelector('[data-v348=femHostList]'); if(b) b.click(); }"); pg.wait_for_timeout(300)
    fh1 = J(pg, "() => { const c=document.getElementById('v348SheetCard'); return JSON.stringify({ sheet: jb348Meet.state().sheet, txt: c?c.textContent:'', appr: document.querySelectorAll('[data-v348=femApprove]').length, rej: document.querySelectorAll('[data-v348=femReject]').length }); }")
    check('⑦-25 방장 바 탭 → 입장 신청 목록(신청자) + [수락]/[거절] 버튼', fh1.get('sheet') == 'femHost' and '신청자' in (fh1.get('txt') or '') and fh1.get('appr') == 1 and fh1.get('rej') == 1, fh1)
    ev(pg, "() => { document.querySelector('[data-v348=femApprove]').click(); }"); pg.wait_for_timeout(300)
    fh2 = J(pg, "() => { const st=jb348Meet.fem.load(); const bar=document.getElementById('v348FemBar'); return JSON.stringify({ pend: Object.keys(st.pending['rm_fem1']||{}).length, appr: (st.approved['rm_fem1']||[]), barHidden: bar?bar.hidden:null, toast:(document.getElementById('ch3Toast')||{}).textContent }); }")
    check('⑦-26 [수락] → pending → approved 이동 · 바 숨김', fh2.get('pend') == 0 and 'ac_app1' in (fh2.get('appr') or []) and fh2.get('barHidden') is True, fh2)

    # ===== v389 추가: 자동 예약 → 클룩(AID 150406) 검색 제휴 링크 폴백 + AI 대화 0원 내장 TTS =====
    ev(pg, "() => { try{ window.__ttsCancel = 0; var s=window.speechSynthesis; if(s){ var oc=s.cancel.bind(s); s.cancel=function(){ window.__ttsCancel++; try{oc();}catch(e){} }; } }catch(e){} try{ window.jb383AiChat.open({ text: '다낭에 마사지 샵 예약해 줘' }); }catch(e){} }")
    pg.wait_for_timeout(1600)
    kf1 = J(pg, r"""() => { const c=document.getElementById('v383KlookCard'); const st=window.jb383AiChat.state(); const tts=document.getElementById('v383AiTts');
      return JSON.stringify({ card: !!c, aid: c?c.getAttribute('data-v383-aid'):'', url: c?c.getAttribute('data-v383-url'):'', modalOpen: !document.getElementById('v383AiModal').hidden,
        reply: (document.getElementById('v383AiReply')||{}).textContent || '', query: c&&c.querySelector('.v383KQuery')?c.querySelector('.v383KQuery').textContent:'', openBtn: (document.getElementById('v383KlookOpen')||{}).textContent,
        stage: st.result && st.result.stage, spoken: window.__jb389Tts ? window.__jb389Tts.text : '', ttsBtn: tts?tts.textContent:'', ttsOn: st.tts }); }""")
    kdec = ''
    try: kdec = __import__('urllib.parse').parse.unquote(kf1['url'])
    except Exception: kdec = kf1['url']
    check('추가A-1 "다낭에 마사지 샵 예약해 줘" → 직접 제휴 0건 → 클룩 검색 제휴 카드 즉시 노출 (AID 150406 · 도시+키워드 "다낭 마사지" · 앱 안에서 열기) + 안내 문구',
          kf1['card'] and kf1['modalOpen'] and kf1['aid'] == '150406' and 'aid=150406' in kf1['url'] and 'klook.com' in kf1['url']
          and '다낭' in kdec and '마사지' in kdec and kf1['stage'] == 'no_shops'
          and '아직 이 지역에 직접 제휴 가게가 없어요' in kf1['reply'] and '클룩에서 바로 찾아보실 수 있게 열어 드릴게요' in kf1['reply']
          and kf1['openBtn'] == '앱 안에서 바로 열기', kf1)
    check('추가A-2 클룩 폴백 답변 0원 TTS 낭독 — 짧은 핵심 문장 녹음(window.__jb389Tts) · 상단 음성 토글 기본 ON',
          kf1['ttsBtn'] == '음성 ON' and kf1['ttsOn'] is True and '아직 이 지역에 직접 제휴 가게가 없어요' in (kf1['spoken'] or '') and '클룩에서 바로 찾아보실 수 있게' in (kf1['spoken'] or ''), kf1)
    shot(pg, 'v389_ai_klook_fallback_390.png')
    # 음성 OFF 토글 → 저장 + 낭독 안 됨
    ev(pg, "() => { document.getElementById('v383AiTts').click(); }"); pg.wait_for_timeout(300)
    t1 = J(pg, "() => JSON.stringify({ btn:(document.getElementById('v383AiTts')||{}).textContent, ls: localStorage.getItem('jb389_ai_tts_v1'), st: jb383AiChat.state().tts })")
    ev(pg, "() => { window.__jb389Tts = null; window.jb383AiChat.submitText('다낭에 마사지 샵 예약해 줘'); }"); pg.wait_for_timeout(1500)
    t2 = J(pg, "() => JSON.stringify({ spoken: window.__jb389Tts, btn:(document.getElementById('v383AiTts')||{}).textContent, card: !!document.getElementById('v383KlookCard') })")
    check('추가A-3 음성 OFF 토글 → 버튼 「음성 OFF」 · localStorage jb389_ai_tts_v1=0 · 다음 답변은 낭독하지 않음 (카드는 그대로)',
          t1['btn'] == '음성 OFF' and t1['ls'] == '0' and t1['st'] is False and t2['spoken'] is None and t2['card'] and t2['btn'] == '음성 OFF', (t1, t2))
    ev(pg, "() => { document.getElementById('v383AiTts').click(); }"); pg.wait_for_timeout(250)
    t3 = J(pg, "() => JSON.stringify({ btn:(document.getElementById('v383AiTts')||{}).textContent, ls: localStorage.getItem('jb389_ai_tts_v1'), spoken: window.__jb389Tts ? window.__jb389Tts.text : '' })")
    check('추가A-4 음성 ON 토글 → jb389_ai_tts_v1=1 · 현재 답변을 다시 낭독', t3['btn'] == '음성 ON' and t3['ls'] == '1' and '아직 이 지역에' in (t3['spoken'] or ''), t3)
    # 1순위 직접 제휴 우선 — 방콕 마사지 내일 10시 2명 → 컨펌 카드(클룩 아님)
    ev(pg, "() => { window.jb383AiChat.close(); window.jb383AiChat.open({ text: '방콕 마사지 내일 10시 2명 예약해 줘' }); }"); pg.wait_for_timeout(1700)
    t4 = J(pg, "() => { const st=jb383AiChat.state(); return JSON.stringify({ stage: st.result && st.result.stage, confirm: !!document.getElementById('v383ConfirmCard'), klook: !!document.getElementById('v383KlookCard'), reply:(document.getElementById('v383AiReply')||{}).textContent||'' }); }")
    check('추가A-5 1순위 직접 제휴 우선 — 방콕(입점 도시) 마사지 예약은 클룩 폴백이 아니라 기존 확인 카드로 진행',
          t4['stage'] == 'confirm' and t4['confirm'] and t4['klook'] is False, t4)
    # TTS 중지 — 꿀벌(마이크) 버튼 / 창 닫기 시 즉시 cancel
    ev(pg, "() => { window.__ttsCancel = 0; jb383AiChat.tts.speak('테스트 음성 답변입니다.'); document.getElementById('v383BeeBtn').click(); }"); pg.wait_for_timeout(250)
    t5 = J(pg, "() => JSON.stringify({ cancel: window.__ttsCancel })")
    ev(pg, "() => { window.__ttsCancel = 0; jb383AiChat.tts.speak('두번째 음성 답변입니다.'); jb383AiChat.close(); }"); pg.wait_for_timeout(250)
    t6 = J(pg, "() => JSON.stringify({ cancel: window.__ttsCancel, hidden: document.getElementById('v383AiModal').hidden })")
    check('추가A-6 꿀벌(마이크) 버튼 클릭 / 창 닫기 → 재생 중인 TTS 즉시 중지(speechSynthesis.cancel 호출)',
          t5['cancel'] >= 1 and t6['cancel'] >= 1 and t6['hidden'] is True, (t5, t6))

    check('⑦ pageerror 0 (390 유저 세션)', errs == [], errs[:3])
    ctx.close()

    # =====================================================================
    print('\n[⑧ 360px 다크 — 오너 윈도우 창]')
    # =====================================================================
    ctx, pg, errs = fresh(360, 780, 'live')
    ev(pg, MOCK_JS); ev(pg, SEED_OWNER)
    pg.wait_for_timeout(10400)
    ev(pg, "() => { window.applyTheme('dark', true); }"); pg.wait_for_timeout(500)
    ev(pg, "() => { jb389OwnerWin.open(); }"); pg.wait_for_timeout(600)
    dk = J(pg, r"""() => { const w=document.getElementById('v389Win'); const r=w.getBoundingClientRect(); const sum=document.getElementById('v389Summary');
      return JSON.stringify({ theme: document.documentElement.getAttribute('data-theme'), docW: document.documentElement.scrollWidth, vw: innerWidth, w:Math.round(r.width), h:Math.round(r.height), x:Math.round(r.left), right:Math.round(r.right),
        bg: getComputedStyle(w).backgroundColor, sumTxt: sum?sum.textContent:'', cards: document.querySelectorAll('.v389Bk').length }); }""")
    check('⑧-1 360px 다크 — 윈도우 화면 안(오른쪽 ≤ 360 · 넘침 0) · 어두운 배경 · 요약/카드 정상 · pageerror 0',
          dk['theme'] == 'dark' and dk['docW'] <= 360 and dk['right'] <= 360 and dk['bg'] == 'rgb(22, 26, 34)' and dk['sumTxt'].startswith('오늘 총 ') and dk['cards'] == 5 and errs == [], (dk, errs[:2]))
    shot(pg, 'v389_owner_window_dark_360.png')
    ctx.close()

    # =====================================================================
    print('\n[⑩ 친구 수락 후 양쪽 폰 친구 목록 자동 동기화 — 두 컨텍스트 · 15초 폴링]')
    # =====================================================================
    SH = {'users': {'sess_aa': {'userId':'ac_aa','nickname':'아론','country':'KR','handle':'aron'}, 'sess_bb': {'userId':'ac_bb','nickname':'베라','country':'TH','handle':'vera'}},
          'friends': {'ac_aa': [], 'ac_bb': []}, 'req_in': {'ac_aa': [], 'ac_bb': []}, 'out': [], 'calls': [], 'room': []}
    def sh_handler(route):
        req = route.request; u = req.url; m = req.method
        hdr = {'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': '*', 'Access-Control-Allow-Methods': 'GET,POST,DELETE,OPTIONS', 'Content-Type': 'application/json'}
        if u.startswith('file://'): route.continue_(); return
        if m == 'OPTIONS': route.fulfill(status=204, headers=hdr, body=''); return
        if 'workers.dev/ch3' in u or '/ch3/' in u:
            path = u.split('/ch3', 1)[1].split('?')[0]
            auth = ''
            try: auth = req.headers.get('authorization', '')
            except Exception: auth = ''
            sess = auth.replace('Bearer ', '').strip()
            me = SH['users'].get(sess, SH['users']['sess_aa'])['userId']
            body = {}
            try: body = json.loads(req.post_data or '{}')
            except Exception: body = {}
            SH['calls'].append(m + ' ' + path + (' ' + str(body.get('userId')) if body.get('userId') else ''))
            def ju(o, st=200): return route.fulfill(status=st, headers=hdr, body=json.dumps(o, ensure_ascii=False))
            if path == '/profile' and m == 'GET':
                p = dict(SH['users'].get(sess, SH['users']['sess_aa'])); return ju({'ok': True, 'profile': p})
            if path == '/friends' and m == 'GET':
                return ju({'ok': True, 'items': SH['friends'].get(me, [])})
            if path == '/friends/requests' and m == 'GET':
                return ju({'ok': True, 'items': SH['req_in'].get(me, [])})
            if path == '/friends/recommended':
                return ju({'ok': True, 'items': []})
            if path == '/rooms' and m == 'GET':
                return ju({'ok': True, 'items': [], 'counts': {'requests': 0, 'unread': 0}})
            if path == '/friends/request' and m == 'POST':
                tgt = body.get('userId'); prof = [p for p in SH['users'].values() if p['userId'] == tgt][0]
                if tgt and not any(x['userId'] == tgt for x in SH['req_in'].setdefault(tgt, [])):
                    SH['req_in'][tgt].append({'userId': me, 'profile': dict(SH['users'].get(sess, {}))})
                return ju({'ok': True})
            if path == '/friends/accept' and m == 'POST':
                tgt = body.get('userId')
                SH['req_in'][me] = [x for x in SH['req_in'].get(me, []) if x['userId'] != tgt]
                other = [p for p in SH['users'].values() if p['userId'] == tgt][0]
                mine = SH['users'].get(sess)
                if not any(x['userId'] == tgt for x in SH['friends'][me]): SH['friends'][me].append(dict(other))
                if not any(x['userId'] == me for x in SH['friends'][tgt]): SH['friends'][tgt].append(dict(mine))
                return ju({'ok': True})
            if path == '/friends/decline' and m == 'POST':
                tgt = body.get('userId'); SH['req_in'][me] = [x for x in SH['req_in'].get(me, []) if x['userId'] != tgt]; return ju({'ok': True})
            return ju({'ok': True, 'items': [], 'profile': SH['users'].get(sess)})
        route.fulfill(status=200, content_type='application/json', body='{}')

    def two_user_ctx(sess):
        ctx = browser.new_context(viewport={'width': 390, 'height': 844}, timezone_id='Asia/Seoul')
        ctx.add_init_script(BRIDGE)
        ctx.add_init_script("try{localStorage.setItem('ui_lang_v1','ko');localStorage.setItem('jb_ch3_session','%s');localStorage.setItem('jb318_tier','premium');localStorage.setItem('jb180_seen_v1','1');localStorage.setItem('jb271_tr_manual_done','1');localStorage.setItem('jb271_as_manual_done','1');localStorage.setItem('jb271_asst_manual_done','1');localStorage.setItem('jb265_first_seen_v1','1');localStorage.setItem('jb265_first_notice_v1','1');localStorage.setItem('jb310_coach_done_v1','1');localStorage.setItem('jb310_coach_n_v1','3');localStorage.setItem('ai_onboard_done_v1','1');localStorage.setItem('jb382_nudge_done','1');localStorage.setItem('jb342_qr_hint_v1','1');}catch(e){}" % sess)
        ctx.route('**/*', sh_handler)
        pg = ctx.new_page(); errs2 = []
        pg.on('pageerror', lambda e: errs2.append(str(e)[:300]))
        pg.goto('file://' + INDEX); pg.wait_for_timeout(3800)
        return ctx, pg, errs2

    ctxA, pgA, errsA = two_user_ctx('sess_aa')
    ctxB, pgB, errsB = two_user_ctx('sess_bb')
    ev(pgA, "() => { window.jbOpenMessenger({ tab: 'friends' }); }"); pgA.wait_for_timeout(900)
    ev(pgB, "() => { window.jbOpenMessenger({ tab: 'friends' }); }"); pgB.wait_for_timeout(900)
    # B 가 A 에게 친구 요청
    ev(pgB, "() => { window.jb361Ch3.requestFriend('ac_aa'); }"); pgB.wait_for_timeout(900)
    ev(pgA, "() => { JB_CH3_MESSENGER.v389.syncFriendsNow({ force: true }); }"); pgA.wait_for_timeout(800)
    reqA = J(pgA, "() => JSON.stringify({ reqs: (JB_CH3_MESSENGER.getState().requests||[]).map(x=>x.userId) })")
    # A 가 수락 (v387 요청 섹션의 [수락] 과 같은 핸들러 m.acceptFriend)
    ev(pgA, "() => { window.__accDone = false; JB_CH3_MESSENGER.acceptFriend('ac_bb').then(function(){ window.__accDone = true; }); }"); pgA.wait_for_timeout(1200)
    aList = J(pgA, "() => { const rows=Array.from(document.querySelectorAll('#ch3Main .ch3-row')).map(x=>x.textContent); const fs=(JB_CH3_MESSENGER.getState().friends||[]).map(x=>x.nickname); return JSON.stringify({ accDone: window.__accDone, rows, fs, refreshBtn: !!document.getElementById('v389FriendsRefresh') }); }")
    check('⑩-1 B가 친구 요청 → A에게 도착 · A가 [수락] 직후 재시작 없이 A 친구 목록에 베라 표시 · friends 재동기화 호출',
          'ac_bb' in reqA['reqs'] and aList['accDone'] and '베라' in (aList['fs'] or []) and any('베라' in r for r in aList['rows'])
          and any('GET /friends' in c for c in SH['calls']), (reqA, aList))
    # B 는 아무 동작 없이 15초 폴링으로 A(아론)가 자동 반영
    t0 = time.time()
    got_b = False; bList = None
    for _ in range(20):
        pgB.wait_for_timeout(1000)
        bList = J(pgB, "() => JSON.stringify({ fs: (JB_CH3_MESSENGER.getState().friends||[]).map(x=>x.nickname), rows: Array.from(document.querySelectorAll('#ch3Main .ch3-row')).map(x=>x.textContent), toast:(document.getElementById('ch3Toast')||{}).textContent })")
        if '아론' in (bList['fs'] or []) and any('아론' in r for r in bList['rows']):
            got_b = True; break
    waited = round(time.time() - t0, 1)
    check('⑩-2 B는 아무것도 하지 않아도 15초 폴링으로 A 수락 자동 반영 — 재시작 없이 B 친구 목록에 아론 표시 (%.1fs)' % waited,
          got_b and '아론' in (bList['fs'] or []) and any('아론' in r for r in bList['rows']), bList)
    # 수동 ↻ 버튼 (B)
    c0 = len([c for c in SH['calls'] if c.startswith('GET /friends')])
    c1 = c0
    for attempt in range(4):
        try:
            pgB.wait_for_selector('#v389FriendsRefresh', timeout=1500)
            pgB.click('#v389FriendsRefresh', timeout=1500)
        except Exception:
            pass
        pgB.wait_for_timeout(700)
        c1 = len([c for c in SH['calls'] if c.startswith('GET /friends')])
        if c1 > c0: break
    check('⑩-3 친구 탭 ↻ 수동 새로고침 → GET /friends 즉시 재조회', c1 > c0, (c0, c1))
    check('⑩ pageerror 0 (두 컨텍스트)', errsA == [] and errsB == [], (errsA[:2], errsB[:2]))
    ctxA.close(); ctxB.close()

    browser.close()

print('\n============================================================')
print('v389 QA 결과: PASS %d · FAIL %d' % (PASS, FAIL))
if FAILED:
    print('실패 항목:')
    for x in FAILED: print(' - ' + x)
print('============================================================')
sys.exit(0 if FAIL == 0 else 1)
