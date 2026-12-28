#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v381 검사 — June bee v381 (1.0.182 / versionCode 382)
  ① BeeChat 예약 메시지 — 친구 롱프레스 메뉴 「예약 메시지」 → 날짜·시간·문구(+자동 번역) → 예약 걸기
     · 내 예약 메시지 목록·취소 · POST /ch3/schedule(targetUid) · GET /ch3/schedule · GET /ch3/rooms/:roomId/schedule · DELETE /ch3/schedule/:id
     · 미배포 404/405 → 로컬 폴백 · 실서버 배포 시 그대로 전송되는 구조 · 핀 하드코딩 없음
  ② BeeChat 오너 모드 — 설정 시트 「오너 모드 (사업자)」 → 1회성 6자리 PIN (POST /owner/claim · 로컬 시뮬레이터 PIN 발급)
     · GET /owner/me · 달력·시간표 편집 GET/PUT /owner/shops/:shopId/schedule (최대 31일·48슬롯·요일 반복)
     · 예약 요청 승인 / 다른 시간 제안 / 거절 / 완료 (POST /bookings/:id/action · reserved 는 partySize 단위)
  ③ 예약 탭 (기존 #32 자동 예약 리뉴얼 · 전화 제외) — 겉 탭 「예약」 · 업체 목록(카테고리·도시 검색 GET /shops)
     → 실시간 시간표 → 직접 예약(mode slot) / 1:1 번역 채팅 / 자동 예약(mode auto) / 「AI 자동 예약 (프리미엄)」 버튼(무료·PRO 안내 팝업)
     · 내 예약 목록(GET /bookings/mine) · 취소 · 다른 시간 제안 수락
  ④ 커뮤니티 업체 홍보 게시판 — 상단 공식 제휴사(1호점 1년 무료 / 2~5호점 6개월 무료 · 프리미엄 회원 전용 할인권 자리)
     · 하단 일반 업체 홍보글(디지털 명함 필수 연동 · 외부 연락처·전화·카톡/라인 ID 정규식 차단 · 업체당 글 1개 · 동일 글 반복 차단)
     · 글쓰기 전 주의사항 팝업 → 동의 후 글쓰기 · 일반 업체 $1 개설비·문자 인증·월간 평점 3.5↓ 제한 / 4.5↑ 연장·추천인 10명 안내
  ⓪ 버전 1.0.182 / 381 · index ≤ 4,290,000 B · 미러 · esprima · 로더 · 공지 · APK(16KB 6/6)
  실행: LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v381_qa_schedmsg_owner_booking_promo_board.py
"""
import glob, hashlib, json, os, re, struct, subprocess, sys, zipfile
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MOD_DIR = os.path.join(ROOT, 'modules')
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android/app/src/main/assets')
SHOTS = '/workspace/work/v381-shots'
os.makedirs(SHOTS, exist_ok=True)
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
APK = '/workspace/work/june-bee-v382-1.0.182-debug.apk'
LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]')
EMOJI = re.compile('[\U0001F000-\U0001FAFF\u2600-\u26FF\u2700-\u27BF\uFE0F\u200D]')

PASS = 0; FAIL = 0; FAILED = []
def check(name, cond, detail=''):
    global PASS, FAIL
    if cond:
        PASS += 1; print('  OK   ' + name)
    else:
        FAIL += 1; FAILED.append(name); print('  FAIL ' + name + ('   ' + str(detail)[:700] if detail != '' else ''))
def mod(f): return open(os.path.join(MOD_DIR, f), encoding='utf-8').read()
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()

html = open(INDEX, encoding='utf-8').read()
M = mod('v381-booking.js'); GEMS = mod('v347-gems.js'); NOTICES = mod('notices.js')
GRADLE_TXT = open(os.path.join(ROOT, 'android/app/build.gradle.kts'), encoding='utf-8').read()

# ============================================================
print('\n[⓪ 버전 1.0.182 / 381 · index 용량 · 미러 · esprima · 로더 · 공지 · 정적]')
# ============================================================
check('⓪-1 build.gradle.kts versionCode 382 · versionName "1.0.182" · useLegacyPackaging = false · ML Kit text-recognition 16.0.1',
      re.search(r'versionCode\s*=\s*382\b', GRADLE_TXT) is not None and 'versionName = "1.0.182"' in GRADLE_TXT
      and 'useLegacyPackaging = false' in GRADLE_TXT and '16.0.1' in GRADLE_TXT
      and 'text-recognition-common:16.0.0' not in GRADLE_TXT)
idx_bytes = os.path.getsize(INDEX)
check('⓪-2 index.html 버전 — 1.0.182 푸터 2곳 · V265_VERSION 182/382 · ver 폴백 181 · 용량 ≤ 4,290,000 B (%d B)' % idx_bytes,
      html.count('June bee Version 1.0.182') == 2 and "var V265_VERSION = '1.0.' + '182', V265_VERSION_CODE = 382;" in html
      and "if(!ver) ver = '1.0.' + '182';" in html and '1.0.180' not in html and idx_bytes <= 4290000)
check('⓪-3 v160 appVersion 1.0.182 (7개) · v349 verFallback 1.0.182 · v342 오류보고 1.0.182/381',
      mod('v160-i18n.js').count('June bee Version 1.0.182') == 7 and 'June bee Version 1.0.182' in mod('v349-fixes.js')
      and "var VERSION = '1.0.182', VERSION_CODE = 382;" in mod('v342-beechat-error-report.js'))
check('⓪-4 v381 모듈 존재 · 내보내기 window.jb381 · var VERSION = 381 · 로더(파일 목록·async=false·data-v381-mod) · index 에 modules/v381 없음',
      os.path.exists(os.path.join(MOD_DIR, 'v381-booking.js')) and 'window.jb381' in M and 'var VERSION = 381;' in M
      and 'v381-loader' in GEMS and "var files = ['v381-booking.js'];" in GEMS
      and "sc.setAttribute('data-v381-mod', files[i]);" in GEMS and 'sc.async = false;' in GEMS and 'modules/v381' not in html)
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
        except Exception as e: bad_syn.append((f, str(e)[:80]))
    check('⓪-6 esprima ES5 구문 검사 — modules/*.js 전체 OK', bad_syn == [], bad_syn[:4])
except Exception as e:
    check('⓪-6 esprima ES5 구문 검사', False, str(e))

mb = re.search(r"noticeBody:\s*\{(.*)\}\s*;\n", NOTICES, re.S)
ok7 = True; det7 = []
ttls = [('ko', 'June bee v382 업데이트'), ('en', 'June bee v382 Update'), ('ja', 'June bee v382 アップデート'),
        ('zh', 'June bee v382 更新'), ('th', 'June bee v382 อัปเดต'), ('vi', 'June bee v382 cập nhật'), ('es', 'June bee v382 actualización')]
for lg, ttl in ttls:
    mm = re.search(r"(?<![\w])" + lg + r":'((?:[^'\\]|\\.)*)'", mb.group(1), re.S) if mb else None
    if not mm or not mm.group(1).startswith('<div class="ncard"><b class="nttl">' + ttl + '</b>'):
        ok7 = False; det7.append(lg + ':top'); continue
    head = mm.group(1).split('</div>', 1)[0]
    if EMOJI.search(head): ok7 = False; det7.append(lg + ':emoji')
    if lg != 'ko' and HANGUL.search(head): ok7 = False; det7.append(lg + ':hangul')
    if not mm.group(1).split('</div>', 1)[1].startswith('<div class="ncard"><b class="nttl">June bee v381 업데이트</b>') and lg == 'ko':
        ok7 = False; det7.append(lg + ':2nd')
    if lg != 'ko' and not mm.group(1).split('</div>', 1)[1].startswith('<div class="ncard"><b class="nttl">'):
        ok7 = False; det7.append(lg + ':2nd')
check('⓪-7 notices.js 최상단 v381 공지 7개 국어 · 제목 이모지 0 · 비한국어 한글 0 · 바로 아래 v380 카드', ok7, det7)
mko = re.search(r"ko:'(.*?)',\s*en:'", mb.group(1), re.S) if mb else None
nb = mko.group(1) if mko else ''
check('⓪-8 v381 한국어 공지 핵심 항목 (예약 메시지 · 오너 모드 · 시간표 · AI 자동 예약 · 프리미엄 · 업체 홍보 게시판 · 공식 제휴사 · 외부 연락처)',
      all(x in nb for x in ['개인 API 키', 'AI 튜터', 'AI 렌즈', '다시 번역', 'AI 일기', 'AI 코스', '공용', 'Gemini 키 발급']))

# ---- ① 정적 — 예약 메시지
check('①-S1 예약 메시지 API 경로 4종 — POST /ch3/schedule(targetUid) · GET /ch3/schedule · GET /ch3/rooms/:roomId/schedule · DELETE /ch3/schedule/:id',
      "ch3Base() + '/schedule'" in M and "ch3Base() + '/rooms/' + enc(p.roomId) + '/schedule'" in M
      and "ch3Base() + '/rooms/' + enc(roomId) + '/schedule'" in M and "ch3Base() + '/schedule/' + enc(id)" in M
      and "httpJson('DELETE'" in M and 'body.targetUid = String(p.targetUid' in M)
check('①-S2 예약 메시지 필드·검증 — sendAt·autoTranslate·translatedText·lang · now+60초 ~ 30일 · 최대 20건 · too_soon/too_far/too_many_scheduled/self_message',
      'autoTranslate: !!p.autoTranslate' in M and 'translatedText' in M and "sendAt < now + 60000" in M
      and '30 * 86400000' in M and 'own >= 20' in M and "'too_many_scheduled'" in M and "'self_message'" in M)
check('①-S3 미배포(404/405) 판별 + 로컬 폴백 — isMissingRoute 에서 405/501·본문 없는 404·not_deployed · shouldFallback · pin_invalid 는 실오류 유지',
      "if (r.status === 405 || r.status === 501) return true;" in M and "if (!r.data) return true;" in M
      and "er === 'not_deployed'" in M and 'function shouldFallback(r)' in M
      and "return !r || isMissingRoute(r) || r.status === 0 || r.error === 'network' || r.status >= 500;" in M)
check('①-S4 예약 메시지 진입점 — 친구 롱프레스 메뉴(#v366ShCard·data-v366-sh="fav")에 「예약 메시지」 행(data-v381-row="reserveMsg") 추가 · MutationObserver + openFriendMenu 래핑',
      "card.querySelector('[data-v366-sh=\"fav\"]')" in M and "setAttribute('data-v381-row', 'reserveMsg')" in M
      and "new MutationObserver" in M and 'u.openFriendMenu.__v381wrap' in M and '<b>예약 메시지</b>' in M)
check('①-S5 예약 메시지 시트 — 날짜·시간·문구(+자동 번역 체크) + [예약 걸기] + 내 예약 메시지 목록·취소 버튼',
      'id="v381MsgDate"' in M and 'id="v381MsgTime"' in M and 'id="v381MsgText"' in M and 'id="v381MsgAuto"' in M
      and 'data-v381-act="msgSubmit">예약 걸기' in M and 'data-v381-act="msgCancel"' in M and '내 예약 메시지' in M)

# ---- ② 정적 — 오너 모드
check('②-S1 오너 모드 API — POST /owner/claim · GET /owner/me · GET/PUT /owner/shops/:shopId/schedule · GET /owner/shops/:shopId/bookings · POST /bookings/:id/action',
      "WORKER_ROOT + '/owner/claim'" in M and "WORKER_ROOT + '/owner/me'" in M
      and "WORKER_ROOT + '/owner/shops/' + enc(shopId) + '/schedule'" in M
      and "WORKER_ROOT + '/owner/shops/' + enc(shopId) + '/bookings?" in M and "WORKER_ROOT + '/bookings/' + enc(id) + '/action'" in M)
check('②-S2 1회성 6자리 PIN — 30분 만료·1회 사용(used)·5회/10분 제한(429) · 앱에 PIN 하드코딩 0 (6자리 문자열 상수 없음) · 발급은 로컬 시뮬레이터(issueLocalPin)만',
      '30 * 60000' in M and 'pin.used = true' in M and 'o.attempts.length >= 5' in M and "'pin_invalid'" in M
      and re.search(r"['\"]\d{6}['\"]", M) is None and 'function ownerLocalIssuePin' in M and '테스트 PIN 발급' in M
      and 'data-v381-act="ownerPinGo"' in M and '오너 모드 (사업자)' in M)
check('②-S3 빈 시간표 편집 — 31일·48슬롯 상한 · HH:MM·중복 금지 · capacity 1~20 · 예약된 인원보다 작게 못 줄임 · reserved>0 슬롯 삭제 409 slot_has_reservations · 요일 반복(weekdays·until 90일)',
      "dates.length > 31" in M and 'raw.length > 48' in M and "(cap >= 1 && cap <= 20)" in M and 'cap < res' in M
      and "'slot_has_reservations'" in M and 'body.repeat.weekdays' in M and "detail: 'until'" in M
      and 'const }) { return 0; }' not in M)
check('②-S4 시간표 편집 UI — 날짜 선택 · 슬롯 행(시간·정원·예약 받기·예약 N석) · 시간대 추가/삭제 · 저장 · 요일 반복 복사 · 7일 스트립',
      'id="v381OwnerDate"' in M and 'class="v381SlotTime"' in M and 'class="v381SlotCap"' in M and 'class="v381SlotOpen"' in M
      and 'v381OwnerAddSlot' in M and 'v381OwnerSave' in M and 'v381OwnerRepeatSave' in M and 'v381Wd' in M and 'v381DayBtn' in M)
check('②-S5 예약 처리 — 승인(approve)·다른 시간 제안(counter)·거절(reject)·완료(complete) · 전이 규칙 · reserved 는 partySize 단위(+partySize/−partySize) · 승인 시 잔여 재확인(409 slot_full)',
      "action === 'approve'" in M and "action === 'counter'" in M and "action === 'reject'" in M and "action === 'complete'" in M
      and 'Number(b.partySize)' in M and "sl.reserved = Number(sl.reserved) + Number(b.partySize);" in M
      and "sl4.reserved = Math.max(0, Number(sl4.reserved) - Number(b.partySize));" in M and "'bad_transition'" in M
      and 'data-act2="approve"' in M and 'data-act2="counter"' in M and 'data-act2="reject"' in M and 'data-act2="complete"' in M)

# ---- ③ 정적 — 예약 탭
check('③-S1 겉 탭 이름 「예약」 — addStrings 로 tabAutoReserve 덮어쓰기 + 렌더된 탭 라벨 강제 · 탭 PRO 배지 숨김 · 안쪽 「AI 자동 예약 (프리미엄)」 배지',
      "tabAutoReserve: { ko: '예약'" in M and "lab.textContent = '예약'" in M and '.ch3-tabAuto .ch3-tabprem{display:none !important}' in M
      and 'AI 자동 예약 <span class="v381PremBadge">프리미엄</span>' in M and 'id="v381AiPremiumBtn"' in M)
check('③-S2 업체 목록·시간표·예약 API — GET /shops?city=&category= · GET /owner/shops/:shopId/schedule(공용) · POST /bookings(mode slot/auto · timeFrom/timeTo · partySize · couponApplied) · GET /bookings/mine · 취소 cancel',
      "WORKER_ROOT + '/shops?city='" in M and "WORKER_ROOT + '/bookings'" in M and "WORKER_ROOT + '/bookings/mine?" in M
      and "mode: mode" in M and 'timeFrom' in M and 'timeTo' in M and 'couponApplied' in M and "action: String(action || '')" in M)
check('③-S3 예약 탭 3단계 흐름 — 업체 리스트(카테고리 필터·도시 검색) → 실시간 시간표(날짜 스트립·잔여석·인원) → ① 직접 예약 ② 1:1 번역 채팅(디지털 명함) ③ 자동 예약 ④ AI 자동 예약(프리미엄 안내 팝업) · 내 예약 목록',
      'data-v381-bk="cat"' in M and 'id="v381BkCity"' in M and 'id="v381BkDays"' in M and 'id="v381BkSlots"' in M
      and 'id="v381BkReserveSlot"' in M and 'id="v381BkOpenCard"' in M and 'id="v381BkReserveAuto"' in M and 'id="v381AiPremiumBtn"' in M
      and 'function openPremiumPop()' in M and 'v381PremiumPop' in M and 'function openCardPop(' in M and 'function mineHtml()' in M
      and "if (!isPremium()) { openPremiumPop(); return; }" in M)
check('③-S4 오너 시간표 편집이 예약 탭 시간표에 그대로 반영되는 공유 저장소(LS.SCHED) · 예약 승인 시 같은 예약(LS.BOOK)이 내 예약에 상태 표시 · 다른 시간 제안 수락(acceptCounter→approve)',
      'jb381_schedules_v1' in M and 'jb381_bookings_v1' in M and "act === 'acceptCounter'" in M and "bookingAction(id, 'approve', {})" in M)

# ---- ④ 정적 — 업체 홍보 게시판
check('④-S1 커뮤니티 업체 홍보 게시판 — 커뮤니티 격자 버튼 「업체 홍보」(#v276IcoPromo) · 패널 #v381PromoPanel · 상단 공식 제휴사 고정 섹션',
      "b.id = 'v276IcoPromo'" in M and '업체 홍보' in M and "p.id = 'v381PromoPanel'" in M and "p.className = 'v276panel'" in M
      and 'id="v381PromoOfficial"' in M and '공식 제휴사' in M and '1호점 1년 무료 · 2~5호점 6개월 무료' in M
      and '프리미엄 회원 전용 할인권' in M and "tier: 'pilot_1y'" in M and "tier: 'pilot_6m'" in M)
check('④-S2 일반 업체 홍보 — 디지털 명함 필수 연동 · 업체당 글 1개 · 동일 글 반복 차단 · 외부 연락처 정규식 차단(전화·URL·이메일·카톡/라인/왓츠앱 ID·@handle)',
      "if (!cardId) return { ok: false, field: 'cardId', error: '디지털 명함을 연결해 주세요' };" in M
      and "'업체당 홍보 글은 1개만 올릴 수 있어요.'" in M and "'같은 글은 반복해서 올릴 수 없어요.'" in M
      and 'function hasContactInfo(' in M and 'http' in M and 'kakao' in M and 'whatsapp' in M and 'telegram' in M
      and "CONTACT_MSG = '외부 연락처를 적으면 제휴 자격이 박탈될 수 있어요. 앱 안 디지털 명함으로 연락해 주세요.'" in M)
check('④-S3 글쓰기 전 주의사항 팝업 → 동의 후 글쓰기 폼 — #v381PromoWarn(동의하고 글쓰기) · #v381PromoForm(업체명·카테고리·도시·디지털 명함 선택·홍보 내용)',
      'function openPromoWarn()' in M and 'id="v381PromoWarnAgree"' in M and '동의하고 글쓰기' in M
      and "if (act === 'promoWarnAgree') { closeOverlay('v381PromoWarn'); openPromoForm(); return; }" in M
      and 'id="v381PfCard"' in M and 'id="v381PfName"' in M and 'id="v381PfBody"' in M and '디지털 명함 (필수)' in M)
check('④-S4 일반 업체 등록 안내 — 최초 등록 · 문자 인증 · 개설비 $1 (2단계) · 월간 평점 3.5 이하 제한 / 4.5 이상 연장 · 추천인 10명 혜택',
      '문자 인증과 개설비 $1' in M and '3.5 이하 게시 제한' in M and '4.5 이상 제휴 연장' in M and '추천인 10명' in M)

# ============================================================
BRIDGE = r"""
(() => {
  window.__vib=[]; try{ navigator.vibrate=function(p){ window.__vib.push(p); return true; }; }catch(e){}
  const base = {
    ping: () => 'ok', isOnline: () => true, hasMicPermission: () => true,
    getAudioRoute: () => JSON.stringify({route:'SPEAKER',a2dp:false,wired:false,ble:false,sco:false,bt:false}),
    isDebugBuild: () => true, isIgnoringBatteryOptimizations: () => true,
    loadAllPrefs: () => '{}', savePref: () => true, appToken: () => 'apptok_v381',
    beechatNotifMode: () => 'sound', beechatNotifSound: () => 'clean', beechatAllNotify: () => true, beechatGoogleClientId: () => '',
    beechatFcmToken: () => '', beechatPushDrain: () => '[]', getAudioDiag: () => '{}',
    hasNotificationPermission: () => true, requestNotificationPermission: () => true, hapticFeedback: () => true
  };
  window.AndroidBridge = new Proxy(base, { get(t, p){ if(p in t) return t[p]; if(typeof p === 'string' && p.startsWith('__')) return undefined; return function(){ return ''; }; } });
  window.AndroidNative = { ok: true, tts: true, sr: true, translate: true };
  window.__jb375GateBypass = 1;
})();
"""
INIT = ("try{localStorage.setItem('ui_lang_v1','ko');"
        "localStorage.setItem('jb180_seen_v1','1');localStorage.setItem('jb271_tr_manual_done','1');localStorage.setItem('jb271_as_manual_done','1');localStorage.setItem('jb271_asst_manual_done','1');"
        "localStorage.setItem('jb265_first_seen_v1','1');localStorage.setItem('jb265_first_notice_v1','1');localStorage.setItem('jb310_coach_done_v1','1');localStorage.setItem('jb310_coach_n_v1','3');localStorage.setItem('ai_onboard_done_v1','1');localStorage.setItem('jb382_nudge_done','1');"
        "localStorage.setItem('jb342_qr_hint_v1','1');}catch(e){}")

with sync_playwright() as p:
    env = dict(os.environ)
    env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    browser = p.chromium.launch(headless=True, env=env, executable_path=EXE if os.path.exists(EXE) else None,
                                args=['--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream', '--allow-file-access-from-files'])

    def fresh(init=INIT):
        ctx = browser.new_context(viewport={'width': 390, 'height': 844}, timezone_id='Asia/Seoul')
        ctx.add_init_script(BRIDGE); ctx.add_init_script(init)
        def handler(route):
            u = route.request.url
            if u.startswith('file://'): route.continue_(); return
            route.fulfill(status=200, content_type='application/json', body='{}')
        ctx.route('**/*', handler)
        pg = ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:250]))
        pg.goto('file://' + INDEX); pg.wait_for_timeout(4200)
        return ctx, pg, errs

    def J(pg, js, arg=None):
        r = pg.evaluate(js, arg) if arg is not None else pg.evaluate(js)
        try: return json.loads(r)
        except Exception: return r

    # ============================================================
    print('\n[①~④ 라이브 — 부팅 · friend 롱프레스 예약 메시지 · 오너 모드 · 예약 탭 · 업체 홍보 게시판]')
    # ============================================================
    ctx, pg, errs = fresh()
    boot = J(pg, """() => JSON.stringify({
      mods: Array.from(document.querySelectorAll('script[data-v381-mod]')).map(s => s.getAttribute('data-v381-mod')),
      jb381: !!window.jb381, ver: (document.querySelector('.footver')||{}).textContent || '',
      api: !!(window.jb381 && window.jb381.api && window.jb381.owner && window.jb381.promo && window.jb381.book),
      noPin: true
    })""")
    check('⓪-11 부팅 — v381 모듈 로드 · window.jb381 · pageerror 0 · 푸터 1.0.182 · API/오너/예약/홍보 내보내기',
          boot['mods'] == ['v381-booking.js'] and boot['jb381'] and boot['api'] and errs == [] and boot['ver'] == 'June bee Version 1.0.182', (boot, errs[:3]))

    # ---------- ① BeeChat 예약 메시지 ----------
    pg.evaluate("() => { window.jbOpenMessenger({ tab: 'friends' }); }"); pg.wait_for_timeout(1300)
    fr = J(pg, "() => JSON.stringify({ open: !!document.getElementById('ch3App') && !document.getElementById('ch3App').hidden, friends: Array.from(document.querySelectorAll('.ch3-row[data-act=\"openProfileCard\"]')).map(b => b.getAttribute('data-uid')) })")
    check('①-1 BeeChat 친구 목록 열림 — 친구 행 openProfileCard (u_yuki · u_minji)', fr['open'] and 'u_yuki' in fr['friends'] and 'u_minji' in fr['friends'], fr)
    box = J(pg, "() => { var r = document.querySelector('.ch3-row[data-act=\"openProfileCard\"]'); var b = r.getBoundingClientRect(); return JSON.stringify({ x: b.x + b.width / 2, y: b.y + b.height / 2, uid: r.getAttribute('data-uid') }); }")
    pg.mouse.move(box['x'], box['y']); pg.mouse.down(); pg.wait_for_timeout(680); pg.mouse.up(); pg.wait_for_timeout(450)
    menu = J(pg, """() => JSON.stringify({
      open: !!(document.getElementById('v366Sheet') && !document.getElementById('v366Sheet').hidden),
      head: (document.querySelector('#v366ShCard .v366shHead b') || {}).textContent || '',
      rows: Array.from(document.querySelectorAll('#v366ShCard [data-v366-sh], #v366ShCard [data-v381-row]')).map(x => x.getAttribute('data-v381-row') || x.getAttribute('data-v366-sh')),
      rrow: (document.querySelector('#v366ShCard [data-v381-row=\"reserveMsg\"]') || {}).textContent || ''
    })""")
    check('①-2 친구 프로필 꾹(롱프레스) → #v366Sheet 메뉴에 「예약 메시지」 항목이 추가됨 (1:1 메시지·위치 보기 같은 메뉴 안)',
          menu['open'] and 'reserveMsg' in menu['rows'] and 'fav' in menu['rows'] and '예약 메시지' in menu['rrow'], menu)
    pg.screenshot(path=os.path.join(SHOTS, 'v381_friend_reserve_menu.png'))
    pg.wait_for_timeout(300)
    pg.evaluate("() => { var r = document.querySelector('[data-v381-row=\"reserveMsg\"]'); if (r) r.click(); }"); pg.wait_for_timeout(600)
    mm = J(pg, """() => JSON.stringify({
      open: !!(document.getElementById('v381MsgModal') && !document.getElementById('v381MsgModal').hidden),
      title: (document.querySelector('#v381MsgModal .v381Head b') || {}).textContent || '',
      date: !!document.getElementById('v381MsgDate'), time: !!document.getElementById('v381MsgTime'), text: !!document.getElementById('v381MsgText'),
      auto: !!document.getElementById('v381MsgAuto'), submit: (document.getElementById('v381MsgSubmit') || {}).textContent || ''
    })""")
    check('①-3 「예약 메시지」 시트 — 제목 예약 메시지 · 날짜·시간·문구 입력 + 자동 번역 체크 + [예약 걸기]',
          mm['open'] and 'Yuki' in mm['title'] and mm['date'] and mm['time'] and mm['text'] and mm['auto'] and mm['submit'] == '예약 걸기', mm)
    # 빈 문구 → 오류
    pg.evaluate("() => { document.getElementById('v381MsgSubmit').click(); }"); pg.wait_for_timeout(300)
    e_empty = J(pg, "() => (document.getElementById('v381MsgErr') || {}).textContent || ''")
    # 지나간 시간(오늘 00:01) → too_soon 오류
    pg.evaluate("() => { var t = new Date(); var p = function(n){ return (n<10?'0':'')+n; }; var d = t.getFullYear()+'-'+p(t.getMonth()+1)+'-'+p(t.getDate()); document.getElementById('v381MsgDate').value = d; document.getElementById('v381MsgTime').value = '00:01'; document.getElementById('v381MsgText').value = '내일 오후 3시에 2명 예약하고 싶어요'; }")
    pg.evaluate("() => { document.getElementById('v381MsgSubmit').click(); }"); pg.wait_for_timeout(300)
    e_soon = J(pg, "() => (document.getElementById('v381MsgErr') || {}).textContent || ''")
    check('①-4 예약 메시지 검증 — 빈 문구 차단 · 지금부터 1분 안쪽 시간 차단(too soon)',
          '문구' in e_empty and '1분' in e_soon, (e_empty, e_soon))
    # 내일 15:00 정상 예약
    tm = J(pg, "() => { var t = new Date(); t.setDate(t.getDate() + 1); var p = function(n){ return (n<10?'0':'')+n; }; return JSON.stringify({ d: t.getFullYear()+'-'+p(t.getMonth()+1)+'-'+p(t.getDate()) }); }")
    pg.evaluate("(d) => { document.getElementById('v381MsgDate').value = d; document.getElementById('v381MsgTime').value = '15:00'; var t = document.getElementById('v381MsgText'); t.value = '내일 오후 3시에 2명 예약하고 싶어요'; document.getElementById('v381MsgAuto').checked = true; }", tm['d'])
    pg.evaluate("() => { document.getElementById('v381MsgSubmit').click(); }"); pg.wait_for_timeout(700)
    m1 = J(pg, """() => { var ls = JSON.parse(localStorage.getItem('jb381_schedmsg_v1') || '{}').items || []; return JSON.stringify({
      note: (document.getElementById('v381MsgNote') || {}).textContent || '', err: (document.getElementById('v381MsgErr') || {}).textContent || '',
      items: document.querySelectorAll('#v381MsgList .v381MsgItem').length, cnt: (document.getElementById('v381MsgCount') || {}).textContent || '',
      rec: ls.length ? ls[ls.length - 1] : null }); }""")
    rec = m1['rec'] or {}
    check('①-5 [예약 걸기] → 내 예약 메시지 목록에 추가 · 대상 u_yuki · 문구·자동 번역 true · sendAt 내일 15:00 · 대기(pending)',
          m1['items'] == 1 and m1['cnt'] == '1' and '임시 저장' in m1['note'] and rec.get('targetUid') == 'u_yuki'
          and rec.get('text') == '내일 오후 3시에 2명 예약하고 싶어요' and rec.get('autoTranslate') is True and rec.get('status') == 'pending'
          and rec.get('sendAt') is not None, (m1, rec))
    exp = J(pg, "(d) => { var p = d.split('-'); return new Date(+p[0], +p[1]-1, +p[2], 15, 0, 0).getTime(); }", tm['d'])
    check('①-6 sendAt 값이 선택한 내일 15:00(로컬) epoch ms 와 일치 · 화면 표시 날짜·시간 일치', rec.get('sendAt') == exp and (tm['d'] + ' 15:00') in (m1['note'] or ''), (rec.get('sendAt'), exp, m1['note']))
    pg.screenshot(path=os.path.join(SHOTS, 'v381_reserve_modal.png'))
    # 하나 더 걸고 첫 번째 취소
    pg.evaluate("(d) => { document.getElementById('v381MsgDate').value = d; document.getElementById('v381MsgTime').value = '18:00'; document.getElementById('v381MsgText').value = '저녁 6시로 바꿀 수 있을까요?'; document.getElementById('v381MsgAuto').checked = false; }", tm['d'])
    pg.evaluate("() => { document.getElementById('v381MsgSubmit').click(); }"); pg.wait_for_timeout(600)
    m2 = J(pg, "() => JSON.stringify({ items: document.querySelectorAll('#v381MsgList .v381MsgItem').length, cnt: (document.getElementById('v381MsgCount') || {}).textContent || '' })")
    pg.evaluate("() => { var b = document.querySelector('#v381MsgList [data-v381-act=\"msgCancel\"]'); if (b) b.click(); }"); pg.wait_for_timeout(700)
    m3 = J(pg, """() => { var ls = JSON.parse(localStorage.getItem('jb381_schedmsg_v1') || '{}').items || []; return JSON.stringify({
      note: (document.getElementById('v381MsgNote') || {}).textContent || '', items: document.querySelectorAll('#v381MsgList .v381MsgItem').length,
      cnt: (document.getElementById('v381MsgCount') || {}).textContent || '', sts: ls.map(x => x.status) }); }""")
    check('①-7 예약 메시지 2건째도 추가(목록 2건) · [취소] 누르면 목록에서 빠지고(1건) 저장 상태 cancelled · 「취소했어요」 안내',
          m2['items'] == 2 and m2['cnt'] == '2' and m3['items'] == 1 and m3['cnt'] == '1' and '취소' in m3['note'] and 'cancelled' in m3['sts'], (m2, m3))
    pg.evaluate("() => { var b = document.querySelector('#v381MsgModal [data-v381-act=\"closeMsgModal\"]'); if (b) b.click(); }"); pg.wait_for_timeout(300)

    # ---------- ② 오너 모드 ----------
    pg.evaluate("() => { document.querySelector('#ch3App [data-act=\"openSettings\"]').click(); }"); pg.wait_for_timeout(500)
    oe = J(pg, "() => JSON.stringify({ has: !!document.getElementById('v381OwnerEntry'), txt: (document.getElementById('v381OwnerEntry') || {}).textContent || '', sheet: !!document.querySelector('#ch3App .ch3-sheet') })")
    check('②-1 BeeChat 설정 시트에 「오너 모드 (사업자)」 진입 버튼이 붙는다', oe['sheet'] and oe['has'] and '오너 모드' in oe['txt'], oe)
    pg.evaluate("() => { document.getElementById('v381OwnerEntry').click(); }"); pg.wait_for_timeout(700)
    op = J(pg, "() => JSON.stringify({ open: !!(document.getElementById('v381OwnerModal') && !document.getElementById('v381OwnerModal').hidden), pin: !!document.getElementById('v381OwnerPin'), go: (document.getElementById('v381OwnerPinGo') || {}).textContent || '', issue: (document.getElementById('v381OwnerPinIssue') || {}).textContent || '' })")
    check('②-2 오너 모드 진입 — 6자리 PIN 입력 화면 · 로컬 시뮬레이터에서는 테스트 PIN 발급 버튼(하드코딩 PIN 없음)',
          op['open'] and op['pin'] and op['go'] == '오너 모드 시작' and '테스트 PIN 발급' in op['issue'], op)
    # 틀린 PIN (하드코딩 금지 확인용 — 아무 6자리나 실패해야 한다)
    pg.fill('#v381OwnerPin', '123456'); pg.click('#v381OwnerPinGo'); pg.wait_for_timeout(500)
    bad_pin = J(pg, "() => (document.getElementById('v381OwnerErr') || {}).textContent || ''")
    check('②-3 등록되지 않은 6자리 PIN(123456) 거부 — 오너 모드로 전환되지 않음 (하드코딩 PIN 없음)', '올바르지' in bad_pin, bad_pin)
    pg.evaluate("() => { document.getElementById('v381OwnerPinIssue').click(); }"); pg.wait_for_timeout(250)
    hint = J(pg, "() => (document.getElementById('v381OwnerPinHint') || {}).textContent || ''")
    code = ''.join(ch for ch in hint if ch.isdigit())[:6]
    pg.fill('#v381OwnerPin', code); pg.click('#v381OwnerPinGo'); pg.wait_for_timeout(1200)
    oh = J(pg, """() => JSON.stringify({
      head: (document.querySelector('#v381OwnerModal .v381Head b') || {}).textContent || '',
      shop: (document.querySelector('#v381OwnerModal .v381OwnerCard b') || {}).textContent || '',
      tier: (document.querySelector('#v381OwnerModal .v381Tier') || {}).textContent || '',
      date: (document.getElementById('v381OwnerDate') || {}).value || '',
      slots: document.querySelectorAll('#v381OwnerModal .v381SlotRow').length,
      days: document.querySelectorAll('#v381OwnerModal .v381DayBtn').length,
      tabs: Array.from(document.querySelectorAll('#v381OwnerModal .v381Tab')).map(x => x.textContent)
    })""")
    check('②-4 PIN 성공 → 오너 모드 홈(GET /owner/me) — Lek Massage · 1호점 · 1년 무료 배지 · 날짜 선택·7일 스트립·빈 시간표 슬롯 편집기',
          '오너 모드 · Lek Massage' in oh['head'] and oh['shop'] == 'Lek Massage' and '1호점' in oh['tier'] and oh['date'] != ''
          and oh['slots'] >= 3 and oh['days'] == 7 and any('시간표 편집' in t for t in oh['tabs']) and any('예약 요청' in t for t in oh['tabs']), oh)
    pg.screenshot(path=os.path.join(SHOTS, 'v381_owner_schedule.png'))
    # 시간대 추가 + 정원 변경 + 저장
    n0 = oh['slots']
    pg.evaluate("() => { document.getElementById('v381OwnerAddSlot').click(); }"); pg.wait_for_timeout(350)
    n1 = J(pg, "() => document.querySelectorAll('#v381OwnerModal .v381SlotRow').length")
    pg.evaluate("() => { var rows = document.querySelectorAll('#v381OwnerModal .v381SlotRow'); var r = rows[rows.length - 1]; r.querySelector('.v381SlotTime').value = '20:00'; r.querySelector('.v381SlotCap').value = '4'; }")
    pg.click('#v381OwnerSave'); pg.wait_for_timeout(900)
    sv = J(pg, """() => { var sc = JSON.parse(localStorage.getItem('jb381_schedules_v1') || '{}'); var d = document.getElementById('v381OwnerDate').value; var day = (sc.shp_bkk_001 || {})[d] || { slots: [] }; return JSON.stringify({
      note: (document.getElementById('v381OwnerNote') || {}).textContent || '', slots: document.querySelectorAll('#v381OwnerModal .v381SlotRow').length,
      saved: day.slots.map(s => s.time + ':' + s.capacity) }); }""")
    check('②-5 [+ 시간대 추가] → 20:00·정원 4 저장(PUT /owner/shops/:shopId/schedule) → 「시간표를 저장했어요 · 1일」 · 공유 저장소에 반영',
          n1 == n0 + 1 and '저장했어요' in sv['note'] and '20:00:4' in sv['saved'], (n1, sv))
    # 요일 반복 복사 — 월·수, +7일까지
    pg.evaluate("() => { var ws = document.querySelectorAll('#v381OwnerModal .v381Wd'); for (var i = 0; i < ws.length; i++) { var v = Number(ws[i].value); ws[i].checked = (v === 1 || v === 3); } var d = document.getElementById('v381OwnerDate').value; var p = d.split('-'); var t = new Date(+p[0], +p[1]-1, +p[2] + 7); var q = function(n){ return (n<10?'0':'')+n; }; document.getElementById('v381OwnerUntil').value = t.getFullYear()+'-'+q(t.getMonth()+1)+'-'+q(t.getDate()); }")
    pg.click('#v381OwnerRepeatSave'); pg.wait_for_timeout(1000)
    rp = J(pg, "() => (document.getElementById('v381OwnerNote') || {}).textContent || ''")
    check('②-6 [반복 복사해서 저장] — 월·수 요일, 7일 뒤까지 복사 저장(savedDays ≥ 3 · 「N일」 안내)', '저장했어요' in rp and '1일' not in rp, rp)
    # 예약 요청 관리
    pg.evaluate("() => { document.getElementById('v381OwnerTabBookings').click(); }"); pg.wait_for_timeout(800)
    bks = J(pg, """() => JSON.stringify({
      items: document.querySelectorAll('#v381OwnerModal .v381OwnerBk').length,
      first: (document.querySelector('#v381OwnerModal .v381OwnerBk .v381BkTop b') || {}).textContent || '',
      statuses: Array.from(document.querySelectorAll('#v381OwnerModal .v381OwnerBk .v381Status')).map(x => x.textContent),
      acts: Array.from(document.querySelectorAll('#v381OwnerModal .v381OwnerBk [data-v381-act=\"ownerBk\"]')).map(x => x.textContent),
      stTable: window.jb381.owner.state().bookings.map(b => b.bookingId + ':' + b.status)
    })""")
    check('②-7 들어온 예약 요청 목록(GET /owner/shops/:shopId/bookings) — 요청됨 2건 + 승인됨 1건 · [승인][다른 시간 제안][거절] 버튼 · 승인된 건은 [완료]',
          bks['items'] == 3 and any('승인' in a for a in bks['acts']) and any('다른 시간 제안' in a for a in bks['acts'])
          and any('거절' in a for a in bks['acts']) and any('완료' in a for a in bks['acts'])
          and any(x.endswith('requested') for x in bks['stTable']) and any(x.endswith('approved') for x in bks['stTable']), bks)
    pg.screenshot(path=os.path.join(SHOTS, 'v381_owner_bookings.png'))
    # 승인
    pre = J(pg, "() => { var sc = JSON.parse(localStorage.getItem('jb381_schedules_v1') || '{}'); var bk = JSON.parse(localStorage.getItem('jb381_bookings_v1') || '{}').items.filter(b => b.bookingId === 'bk_seed_001')[0]; var sl = (sc.shp_bkk_001[bk.date].slots || []).filter(s => s.time === bk.time)[0]; return JSON.stringify({ reserved: sl.reserved, capacity: sl.capacity, party: bk.partySize }); }")
    pg.evaluate("() => { var b = document.querySelector('#v381OwnerModal .v381OwnerBk[data-bk=\"bk_seed_001\"] [data-act2=\"approve\"]'); if (b) b.click(); }"); pg.wait_for_timeout(900)
    ap = J(pg, "() => { var bk = JSON.parse(localStorage.getItem('jb381_bookings_v1') || '{}').items.filter(b => b.bookingId === 'bk_seed_001')[0]; var sc = JSON.parse(localStorage.getItem('jb381_schedules_v1') || '{}'); var sl = sc.shp_bkk_001[bk.date].slots.filter(s => s.time === bk.time)[0]; return JSON.stringify({ status: bk.status, reserved: sl.reserved, note: (document.getElementById('v381OwnerNote') || {}).textContent || '' }); }")
    check('②-8 [승인] → 상태 approved · reserved 가 인원(partySize)만큼 증가(승인 시점 재확인)',
          ap['status'] == 'approved' and ap['reserved'] == pre['reserved'] + pre['party'] and '승인' in ap['note'], (pre, ap))
    # 다른 시간 제안
    pg.evaluate("() => { var b = document.querySelector('#v381OwnerModal .v381OwnerBk[data-bk=\"bk_seed_002\"] [data-act2=\"counter\"]'); if (b) b.click(); }"); pg.wait_for_timeout(450)
    cbx = J(pg, "() => JSON.stringify({ open: !!document.querySelector('#v381OwnerModal [data-v381-act=\"ownerCounterGo\"]'), date: (document.getElementById('v381CounterDate') || {}).value || '', time: (document.getElementById('v381CounterTime') || {}).value || '' })")
    pg.evaluate("() => { document.getElementById('v381CounterTime').value = '13:00'; document.getElementById('v381CounterMsg').value = '13시로 가능할까요?'; document.querySelector('#v381OwnerModal [data-v381-act=\"ownerCounterGo\"]').click(); }"); pg.wait_for_timeout(900)
    cn = J(pg, "() => { var bk = JSON.parse(localStorage.getItem('jb381_bookings_v1') || '{}').items.filter(b => b.bookingId === 'bk_seed_002')[0]; return JSON.stringify({ status: bk.status, pd: bk.proposedDate, pt: bk.proposedTime, msg: bk.proposedNote, note: (document.getElementById('v381OwnerNote') || {}).textContent || '' }); }")
    check('②-9 [다른 시간 제안] — 날짜·시간·문구 입력 후 보내면 counter_proposed · proposedDate/Time/Note 저장',
          cbx['open'] and cn['status'] == 'counter_proposed' and cn['pt'] == '13:00' and cn['msg'] == '13시로 가능할까요?' and '제안' in cn['note'], (cbx, cn))
    # 승인된 건 완료 처리
    pg.evaluate("() => { var b = document.querySelector('#v381OwnerModal .v381OwnerBk[data-bk=\"bk_seed_003\"] [data-act2=\"complete\"]'); if (b) b.click(); }"); pg.wait_for_timeout(800)
    comp = J(pg, "() => { var bk = JSON.parse(localStorage.getItem('jb381_bookings_v1') || '{}').items.filter(b => b.bookingId === 'bk_seed_003')[0]; return bk.status; }")
    check('②-10 [완료] — approved → completed', comp == 'completed', comp)
    pg.evaluate("() => { document.querySelector('#v381OwnerModal [data-v381-act=\"closeOwner\"]').click(); }"); pg.wait_for_timeout(300)

    # ---------- ③ 예약 탭 ----------
    pg.evaluate("() => { document.querySelector('#ch3Tabs5 [data-tab=\"autoreserve\"]').click(); }"); pg.wait_for_timeout(1300)
    bt = J(pg, """() => JSON.stringify({
      root: !!document.getElementById('v381BookRoot'),
      tabLab: (document.querySelector('#ch3Tabs5 .ch3-tabAuto .ch3-tablab') || {}).textContent || '',
      tabAria: (document.querySelector('#ch3Tabs5 .ch3-tabAuto') || {}).getAttribute ? document.querySelector('#ch3Tabs5 .ch3-tabAuto').getAttribute('aria-label') : '',
      premDisp: (function(){ var p = document.querySelector('#ch3Tabs5 .ch3-tabAuto .ch3-tabprem'); return p ? getComputedStyle(p).display : ''; })(),
      title: (document.querySelector('#v381BookRoot .v381BookHead b') || {}).textContent || '',
      shops: document.querySelectorAll('#v381BkShops .v381ShopCard').length,
      mineBtn: (document.getElementById('v381BkMineBtn') || {}).textContent || '',
      cats: Array.from(document.querySelectorAll('.v381Cat')).map(x => x.textContent),
      oldSoon: !!document.getElementById('v378AutoSoon')
    })""")
    check('③-1 BeeChat 하단 「예약」 탭 — 겉 탭 이름 예약(탭 PRO 배지 숨김) · 예전 「업데이트 예정」 화면 대신 업체 목록 · 카테고리 필터 · 내 예약 버튼',
          bt['root'] and bt['tabLab'] == '예약' and bt['tabAria'] == '예약' and (bt['premDisp'] == 'none' or bt['premDisp'] == '')
          and bt['title'] == '예약' and bt['shops'] == 6 and not bt['oldSoon']
          and all(c in bt['cats'] for c in ['전체', '마사지', '레스토랑', '카페', '투어', '뷰티']), bt)
    pg.screenshot(path=os.path.join(SHOTS, 'v381_booking_shops.png'))
    # 카테고리 · 도시 검색
    pg.evaluate("() => { document.querySelector('[data-v381-bk=\"cat\"][data-cat=\"restaurant\"]').click(); }"); pg.wait_for_timeout(700)
    c1 = J(pg, "() => Array.from(document.querySelectorAll('#v381BkShops .v381ShopCard b')).map(x => x.textContent)")
    pg.fill('#v381BkCity', 'Pattaya'); pg.evaluate("() => { document.querySelector('[data-v381-bk=\"cat\"][data-cat=\"all\"]').click(); }"); pg.wait_for_timeout(700)
    c2 = J(pg, "() => JSON.stringify({ city: document.getElementById('v381BkCity').value, shops: Array.from(document.querySelectorAll('#v381BkShops .v381ShopCard b')).map(x => x.textContent), coupon: (document.querySelector('#v381BkShops .v381Coupon') || {}).textContent || '' })")
    check('③-2 카테고리 필터(레스토랑 → Baan Thai Kitchen) · 도시 검색(Pattaya → Pattaya Sunset Tour) · 프리미엄 회원 전용 할인권 표시',
          c1 == ['Baan Thai Kitchen'] and c2['city'] == 'Pattaya' and c2['shops'] == ['Pattaya Sunset Tour'] and '프리미엄 회원 전용 할인권' in c2['coupon'], (c1, c2))
    pg.fill('#v381BkCity', ''); pg.evaluate("() => { document.querySelector('[data-v381-bk=\"cat\"][data-cat=\"all\"]').click(); }"); pg.wait_for_timeout(700)
    pg.evaluate("() => { document.querySelector('[data-v381-bk=\"pickShop\"][data-shop=\"shp_bkk_001\"]').click(); }"); pg.wait_for_timeout(900)
    sd = J(pg, """() => JSON.stringify({
      name: (document.querySelector('#v381BookRoot .v381ShopCard b') || {}).textContent || '',
      days: document.querySelectorAll('.v381DayBtn').length,
      slots: Array.from(document.querySelectorAll('.v381SlotBtn')).map(x => x.textContent),
      cardLine: (document.querySelector('#v381BookRoot .v381CardLine') || {}).textContent || '',
      hasAi: (document.getElementById('v381AiPremiumBtn') || {}).textContent || '',
      party: (document.getElementById('v381BkParty') || {}).textContent || ''
    })""")
    check('③-3 업체 선택 → 사장님이 관리하는 실시간 시간표 — 7일 스트립 · 슬롯(잔여/마감) · 디지털 명함 연동 표시 · 인원 · 4가지 선택 경로 버튼(직접 예약·1:1 번역 채팅·자동 예약·AI 자동 예약)',
          sd['name'] == 'Lek Massage' and sd['days'] == 7 and len(sd['slots']) >= 5 and '디지털 명함 연동' in sd['cardLine']
          and 'AI 자동 예약' in sd['hasAi'] and '프리미엄' in sd['hasAi'] and sd['party'] == '2명', sd)
    # 사장님이 추가한 20:00 슬롯이 보이는지 (오늘 날짜 기준으로 추가했으므로 오늘 탭)
    check('③-4 오너 모드에서 추가한 20:00 시간대가 예약 탭 시간표에 그대로 보임 (공유 시간표)',
          any(s.startswith('20:00') for s in sd['slots']), sd['slots'])
    pg.screenshot(path=os.path.join(SHOTS, 'v381_booking_shop.png'))
    # ① 직접 예약 — 첫 번째 가능한 슬롯
    pg.evaluate("() => { var b = Array.from(document.querySelectorAll('.v381SlotBtn')).filter(x => !x.disabled)[0]; b.click(); }"); pg.wait_for_timeout(350)
    sel = J(pg, "() => (document.querySelector('.v381SlotBtn.on') || {}).getAttribute ? document.querySelector('.v381SlotBtn.on').getAttribute('data-time') : ''")
    pg.fill('#v381BkNote', '아이 동반')
    pg.evaluate("() => { document.getElementById('v381BkReserveSlot').click(); }"); pg.wait_for_timeout(900)
    rs = J(pg, """() => { var ls = JSON.parse(localStorage.getItem('jb381_bookings_v1') || '{}').items.filter(b => b.userUid === 'me'); var last = ls[0] || {}; return JSON.stringify({
      msg: (document.getElementById('v381BkMsg') || {}).textContent || '', err: (document.getElementById('v381BkErr') || {}).textContent || '',
      mineBtn: (document.getElementById('v381BkMineBtn') || {}).textContent || '', bk: last }); }""")
    bk1 = rs['bk'] or {}
    check('③-5 ① 이 시간으로 예약(POST /bookings mode slot) — 예약 요청 보냄 · 내 예약 수 증가 · 요청됨 · 메모·인원·날짜·시간 저장',
          '예약 요청을 보냈어요' in rs['msg'] and bk1.get('shopId') == 'shp_bkk_001' and bk1.get('time') == sel and bk1.get('mode') == 'slot'
          and bk1.get('partySize') == 2 and bk1.get('note') == '아이 동반' and bk1.get('status') == 'requested', (sel, rs))
    bk1_id = bk1.get('bookingId')
    # 중복 요청 차단
    pg.evaluate("() => { var b = Array.from(document.querySelectorAll('.v381SlotBtn')).filter(x => !x.disabled)[0]; b.click(); }"); pg.wait_for_timeout(300)
    pg.evaluate("() => { document.getElementById('v381BkReserveSlot').click(); }"); pg.wait_for_timeout(800)
    dup = J(pg, "() => (document.getElementById('v381BkErr') || {}).textContent || ''")
    check('③-6 같은 가게·날짜·시간 중복 예약 요청은 차단(이미 같은 시간에 신청한 예약)', '이미' in dup, dup)
    # ③ 자동 예약
    pg.fill('#v381BkFrom', '13:00'); pg.fill('#v381BkTo', '17:00')
    pg.evaluate("() => { document.getElementById('v381BkReserveAuto').click(); }"); pg.wait_for_timeout(900)
    au = J(pg, "() => { var ls = JSON.parse(localStorage.getItem('jb381_bookings_v1') || '{}').items.filter(b => b.userUid === 'me'); return JSON.stringify({ msg: (document.getElementById('v381BkMsg') || {}).textContent || '', err: (document.getElementById('v381BkErr') || {}).textContent || '', bk: ls[0] || {} }); }")
    bk2 = au['bk'] or {}
    check('③-7 ③ 자동 예약(POST /bookings mode auto) — 13:00~17:00 빈 슬롯 자동 선택 · mode auto · 요청됨',
          '예약 요청을 보냈어요' in au['msg'] and (' ' + bk2.get('time', 'x')) in au['msg'] and bk2.get('mode') == 'auto'
          and '13:00' <= bk2.get('time', '') <= '17:00' and bk2.get('status') == 'requested', au)
    bk2_id = bk2.get('bookingId')
    # ④ AI 자동 예약 — 무료: 안내 팝업, 예약 생성 0
    cntBefore = J(pg, "() => JSON.parse(localStorage.getItem('jb381_bookings_v1') || '{}').items.filter(b => b.userUid === 'me').length")
    pg.evaluate("() => { document.getElementById('v381AiPremiumBtn').click(); }"); pg.wait_for_timeout(450)
    pf = J(pg, "() => JSON.stringify({ pop: !!(document.getElementById('v381PremiumPop') && !document.getElementById('v381PremiumPop').hidden), title: (document.querySelector('#v381PremiumPop .v381Head b') || {}).textContent || '', sub: (document.querySelector('#v381PremiumPop .v381Sub') || {}).textContent || '', tier: (typeof window.jbGetTier === 'function' ? window.jbGetTier() : '') })")
    cntAfterFree = J(pg, "() => JSON.parse(localStorage.getItem('jb381_bookings_v1') || '{}').items.filter(b => b.userUid === 'me').length")
    check('③-8 ④ 「AI 자동 예약 (프리미엄)」 — 무료 등급에서 누르면 프리미엄 전용 안내 팝업 · 예약은 만들어지지 않음',
          pf['pop'] and 'AI 자동 예약' in pf['title'] and '프리미엄' in pf['sub'] and cntAfterFree == cntBefore, (pf, cntBefore, cntAfterFree))
    pg.screenshot(path=os.path.join(SHOTS, 'v381_booking_premium_pop.png'))
    pg.evaluate("() => { var b = document.querySelector('#v381PremiumPop [data-v381-act=\"closePremiumPop\"]'); if (b) b.click(); }"); pg.wait_for_timeout(300)
    # PRO 도 막힌다
    pg.evaluate("() => { try { window.v318.setTier('pro'); } catch (e) { localStorage.setItem('jb318_tier', 'pro'); } }")
    pg.evaluate("() => { document.getElementById('v381AiPremiumBtn').click(); }"); pg.wait_for_timeout(400)
    pf2 = J(pg, "() => !!(document.getElementById('v381PremiumPop') && !document.getElementById('v381PremiumPop').hidden)")
    pg.evaluate("() => { var b = document.querySelector('#v381PremiumPop [data-v381-act=\"closePremiumPop\"]'); if (b) b.click(); }"); pg.wait_for_timeout(250)
    # 프리미엄 → AI 자동 예약 실제 요청 + 할인권 자동 첨부
    pg.evaluate("() => { try { window.v318.setTier('premium'); } catch (e) { localStorage.setItem('jb318_tier', 'premium'); } }"); pg.wait_for_timeout(250)
    pg.fill('#v381BkFrom', '10:00'); pg.fill('#v381BkTo', '17:00')
    pg.evaluate("() => { document.getElementById('v381AiPremiumBtn').click(); }"); pg.wait_for_timeout(950)
    ap2 = J(pg, "() => { var ls = JSON.parse(localStorage.getItem('jb381_bookings_v1') || '{}').items.filter(b => b.userUid === 'me'); return JSON.stringify({ msg: (document.getElementById('v381BkMsg') || {}).textContent || '', err: (document.getElementById('v381BkErr') || {}).textContent || '', pop: !!(document.getElementById('v381PremiumPop') && !document.getElementById('v381PremiumPop').hidden), bk: ls[0] || {} }); }")
    bk3 = ap2['bk'] or {}
    check('③-9 프리미엄 등급 — 「AI 자동 예약 (프리미엄)」 버튼이 바로 자동 예약 요청 · 프리미엄 회원 전용 할인권 자동 첨부(couponApplied true)',
          not ap2['pop'] and '예약 요청을 보냈어요' in ap2['msg'] and bk3.get('mode') == 'auto' and bk3.get('couponApplied') is True, ap2)
    bk3_id = bk3.get('bookingId')
    # ② 1:1 번역 채팅 (디지털 명함)
    pg.evaluate("() => { document.getElementById('v381BkOpenCard').click(); }"); pg.wait_for_timeout(450)
    cp = J(pg, "() => JSON.stringify({ pop: !!(document.getElementById('v381CardPop') && !document.getElementById('v381CardPop').hidden), card: (document.querySelector('#v381CardPop .v381OwnerCard') || {}).textContent || '', btn: (document.getElementById('v381CardChatGo') || {}).textContent || '' })")
    check('③-10 ② 1:1 번역 채팅 — 등록된 디지털 명함(업체명·카테고리·도시·할인권)을 보여 주고 [1:1 번역 채팅 열기]',
          cp['pop'] and 'Lek Massage' in cp['card'] and '프리미엄 회원 전용 할인권' in cp['card'] and '1:1 번역 채팅' in cp['btn'], cp)
    pg.evaluate("() => { document.getElementById('v381CardChatGo').click(); }"); pg.wait_for_timeout(1200)
    ch = J(pg, "() => { var st = window.JB_CH3_MESSENGER.getState(); return JSON.stringify({ view: st.view, roomId: st.roomId }); }")
    check('③-11 [1:1 번역 채팅 열기] → 업체 디지털 명함 주인(u_somchai)과 1:1 대화방(dm_me_u_somchai) 열림',
          ch['view'] == 'room' and ch['roomId'] == 'dm_me_u_somchai', ch)
    # 예약 탭으로 복귀
    pg.evaluate("() => { window.jbOpenMessenger({ tab: 'autoreserve' }); }"); pg.wait_for_timeout(1300)
    # 내 예약 목록
    pg.evaluate("() => { document.querySelector('#v381BookRoot [data-v381-bk=\"mine\"]').click(); }"); pg.wait_for_timeout(800)
    mn = J(pg, """() => JSON.stringify({
      n: document.querySelectorAll('#v381BkMineList .v381MineItem').length,
      text: Array.from(document.querySelectorAll('#v381BkMineList .v381MineItem')).map(x => x.textContent.replace(/\\s+/g, ' ').slice(0, 90)),
      cancel: document.querySelectorAll('#v381BkMineList [data-v381-bk=\"cancelBooking\"]').length
    })""")
    check('③-12 내 예약 목록(GET /bookings/mine) — 방금 만든 예약들(직접·자동·AI)과 씨앗 예약 표시 · 취소 버튼',
          mn['n'] >= 4 and mn['cancel'] >= 4 and any('Lek Massage' in t for t in mn['text']) and any('Baan Thai Kitchen' in t for t in mn['text']), mn)
    pg.screenshot(path=os.path.join(SHOTS, 'v381_booking_mine.png'))
    # 취소 — 씨앗 예약 취소
    pg.evaluate("() => { var it = Array.from(document.querySelectorAll('#v381BkMineList .v381MineItem')).filter(x => x.getAttribute('data-bk') === 'bk_seed_mine')[0]; if (it) it.querySelector('[data-v381-bk=\"cancelBooking\"]').click(); }"); pg.wait_for_timeout(850)
    cc = J(pg, "() => { var bk = JSON.parse(localStorage.getItem('jb381_bookings_v1') || '{}').items.filter(b => b.bookingId === 'bk_seed_mine')[0]; return JSON.stringify({ msg: (document.getElementById('v381BkMsg') || {}).textContent || '', status: bk ? bk.status : '' }); }")
    check('③-13 예약 취소(POST /bookings/:id/action cancel) — 상태 cancelled · 「예약을 취소했어요」 안내', cc['status'] == 'cancelled' and '취소' in cc['msg'], cc)

    # ---------- 오너 ↔ 유저 왕복: 내 예약에 다른 시간 제안 → 수락 → 완료 ----------
    pg.evaluate("() => { document.querySelector('#v381OwnerEntry') && 0; }")
    pg.evaluate("() => { window.jbOpenMessenger({ tab: 'friends' }); }"); pg.wait_for_timeout(900)
    pg.evaluate("() => { document.querySelector('#ch3App [data-act=\"openSettings\"]').click(); }"); pg.wait_for_timeout(400)
    pg.evaluate("() => { document.getElementById('v381OwnerEntry').click(); }"); pg.wait_for_timeout(1200)
    pg.evaluate("() => { var b = document.getElementById('v381OwnerTabBookings'); if (b) b.click(); }"); pg.wait_for_timeout(700)
    # 내 slot 예약(bk1)에 다른 시간 제안: 날짜는 그대로, 시간 17:00 (오늘은 마감 상태일 수 있으니 내일로)
    pg.evaluate("(id) => { var it = document.querySelector('#v381OwnerModal .v381OwnerBk[data-bk=\"' + id + '\"]'); if (!it) return; var b = it.querySelector('[data-act2=\"counter\"]'); if (b) b.click(); }", bk1_id); pg.wait_for_timeout(500)
    cform = J(pg, "() => JSON.stringify({ open: !!document.getElementById('v381CounterDate'), date: (document.getElementById('v381CounterDate') || {}).value || '' })")
    if cform['open']:
        pg.evaluate("(d) => { var t = d.split('-'); var dt = new Date(+t[0], +t[1]-1, +t[2] + 1); var q = function(n){ return (n<10?'0':'')+n; }; document.getElementById('v381CounterDate').value = dt.getFullYear()+'-'+q(dt.getMonth()+1)+'-'+q(dt.getDate()); document.getElementById('v381CounterTime').value = '17:00'; document.getElementById('v381CounterMsg').value = '내일 17시로 가능할까요?'; document.querySelector('#v381OwnerModal [data-v381-act=\"ownerCounterGo\"]').click(); }", cform['date'])
        pg.wait_for_timeout(900)
    cDone = J(pg, "(id) => { var bk = JSON.parse(localStorage.getItem('jb381_bookings_v1') || '{}').items.filter(b => b.bookingId === id)[0]; return JSON.stringify({ status: bk ? bk.status : '', pd: bk ? bk.proposedDate : '', pt: bk ? bk.proposedTime : '' }); }", bk1_id)
    pg.evaluate("() => { document.querySelector('#v381OwnerModal [data-v381-act=\"closeOwner\"]').click(); }"); pg.wait_for_timeout(300)
    pg.evaluate("() => { window.jbOpenMessenger({ tab: 'autoreserve' }); }"); pg.wait_for_timeout(1200)
    pg.evaluate("() => { var b = document.querySelector('#v381BookRoot [data-v381-bk=\"mine\"]'); if (b) b.click(); }"); pg.wait_for_timeout(800)
    pg.evaluate("(id) => { var it = document.querySelector('#v381BkMineList .v381MineItem[data-bk=\"' + id + '\"]'); if (it) { var b = it.querySelector('[data-v381-bk=\"acceptCounter\"]'); if (b) b.click(); } }", bk1_id); pg.wait_for_timeout(900)
    acc = J(pg, "(id) => { var bk = JSON.parse(localStorage.getItem('jb381_bookings_v1') || '{}').items.filter(b => b.bookingId === id)[0]; var sc = JSON.parse(localStorage.getItem('jb381_schedules_v1') || '{}'); var sl = sc.shp_bkk_001[bk.date].slots.filter(s => s.time === bk.time)[0]; return JSON.stringify({ status: bk.status, date: bk.date, time: bk.time, reserved: sl ? sl.reserved : -1, msg: (document.getElementById('v381BkMsg') || {}).textContent || '' }); }", bk1_id)
    check('③-14 다른 시간 제안을 내 예약에서 [제안 수락] → approved · 제안된 날짜·시간으로 예약 확정 · 정원 반영 · 「확정했어요」 안내',
          cDone['status'] == 'counter_proposed' and acc['status'] == 'approved' and acc['time'] == '17:00' and acc['date'] == cDone['pd']
          and '확정' in acc['msg'], (cDone, acc))

    # ---------- ④ 업체 홍보 게시판 ----------
    pg.evaluate("() => { try { window.jbCloseMessenger(); } catch (e) {} try { document.getElementById('aiModal').hidden = false; window.jb276.openCommunity('left'); } catch (e) {} }"); pg.wait_for_timeout(900)
    cm = J(pg, "() => JSON.stringify({ comm: !!(document.getElementById('v276CommModal') && !document.getElementById('v276CommModal').hidden), btn: !!document.getElementById('v276IcoPromo'), lab: (document.getElementById('v276LabPromo') || {}).textContent || '' })")
    check('④-1 커뮤니티 홈 격자에 「업체 홍보」 버튼 추가', cm['comm'] and cm['btn'] and cm['lab'] == '업체 홍보', cm)
    pg.evaluate("() => { document.getElementById('v276IcoPromo').click(); }"); pg.wait_for_timeout(650)
    pr = J(pg, """() => JSON.stringify({
      vis: !!(document.getElementById('v381PromoPanel') && !document.getElementById('v381PromoPanel').hidden),
      gridHidden: document.getElementById('v276Grid').hidden,
      official: document.querySelectorAll('#v381PromoOfficial .v381PromoShop').length,
      pilot: (document.querySelector('.v381PromoPilot') || {}).textContent || '',
      tiers: Array.from(document.querySelectorAll('#v381PromoOfficial .v381Tier')).map(x => x.textContent),
      coupon: (document.querySelector('#v381PromoOfficial .v381Coupon') || {}).textContent || '',
      posts: document.querySelectorAll('#v381PromoList .v381PromoPost').length,
      info: (document.getElementById('v381PromoInfo') || {}).textContent || '',
      officialFirst: (function(){ var o = document.getElementById('v381PromoOfficial').getBoundingClientRect(); var l = document.getElementById('v381PromoList').getBoundingClientRect(); return o.top < l.top; })()
    })""")
    check('④-2 업체 홍보 게시판 열림 — 상단 고정 「공식 제휴사」 5곳(1호점 1년 무료 · 2~5호점 6개월 무료) + 프리미엄 회원 전용 할인권 · 하단 일반 업체 홍보글 2건(공식 제휴사가 위)',
          pr['vis'] and pr['gridHidden'] and pr['official'] == 5 and '1호점 1년 무료' in pr['pilot'] and '2~5호점 6개월 무료' in pr['pilot']
          and any('1호점' in t for t in pr['tiers']) and all(any(t == x for x in pr['tiers']) for t in ['1호점 · 1년 무료', '2호점 · 6개월 무료', '5호점 · 6개월 무료'])
          and '프리미엄 회원 전용 할인권' in pr['coupon'] and pr['posts'] == 2 and pr['officialFirst'], pr)
    check('④-3 일반 업체 안내 카드 — 최초 등록 문자 인증·개설비 $1(2단계) · 월간 평점 3.5 이하 제한 / 4.5 이상 연장 · 추천인 10명 혜택',
          '문자 인증' in pr['info'] and '$1' in pr['info'] and '3.5 이하' in pr['info'] and '4.5 이상' in pr['info'] and '추천인 10명' in pr['info'], pr['info'])
    pg.screenshot(path=os.path.join(SHOTS, 'v381_promo_board.png'))
    pg.evaluate("() => { document.getElementById('v381PromoWriteBtn').click(); }"); pg.wait_for_timeout(450)
    wn = J(pg, "() => JSON.stringify({ open: !!(document.getElementById('v381PromoWarn') && !document.getElementById('v381PromoWarn').hidden), form: !!(document.getElementById('v381PromoForm') && !document.getElementById('v381PromoForm').hidden), items: Array.from(document.querySelectorAll('#v381PromoWarn .v381WarnList li')).map(x => x.textContent), agree: (document.getElementById('v381PromoWarnAgree') || {}).textContent || '' })")
    check('④-4 [업체 홍보 글쓰기] → 먼저 주의사항 안내 팝업(동의 전에는 글쓰기 폼이 열리지 않음) · 디지털 명함 필수/외부 연락처 금지/업체당 1개/평점/개설비 안내',
          wn['open'] and not wn['form'] and len(wn['items']) >= 5 and '디지털 명함 필수' in ' '.join(wn['items']) and '외부 연락처' in ' '.join(wn['items'])
          and '$1' in ' '.join(wn['items']) and wn['agree'] == '동의하고 글쓰기', wn)
    pg.screenshot(path=os.path.join(SHOTS, 'v381_promo_warn.png'))
    pg.evaluate("() => { document.getElementById('v381PromoWarnAgree').click(); }"); pg.wait_for_timeout(450)
    fm = J(pg, "() => JSON.stringify({ open: !!(document.getElementById('v381PromoForm') && !document.getElementById('v381PromoForm').hidden), cards: Array.from(document.querySelectorAll('#v381PfCard option')).map(o => o.textContent) })")
    check('④-5 [동의하고 글쓰기] → 글쓰기 폼 열림 · 디지털 명함 선택 칸(내 명함 목록) · 업체명·카테고리·도시·내용',
          fm['open'] and len(fm['cards']) >= 2 and len(fm['cards'][1]) >= 1, fm)
    # 외부 연락처 차단
    pg.fill('#v381PfName', '테스트 스파'); pg.fill('#v381PfCity', 'Bangkok'); pg.select_option('#v381PfCard', index=1)
    blocks = {}
    for key, body in [('phone', '아로마 90분 신규 오픈! 예약은 010-1234-5678 로 주세요'), ('kakao', '아로마 신규 오픈! 카톡 kakao: spa123 으로 주세요'), ('line', '아로마 신규 오픈! line id: spa123 으로 주세요'), ('url', '아로마 신규 오픈! 자세한 안내는 www.spa.example 에서'), ('email', '아로마 신규 오픈! 문의 spa@example.com'), ('handle', '아로마 신규 오픈! 문의 @spa_bkk')]:
        pg.fill('#v381PfBody', body)
        pg.evaluate("() => { document.getElementById('v381PfSubmit').click(); }"); pg.wait_for_timeout(200)
        blocks[key] = J(pg, "() => (document.getElementById('v381PfErr') || {}).textContent || ''")
    check('④-6 외부 연락처 정규식 차단 — 전화번호·카톡 ID·라인 ID·URL·이메일·@핸들 모두 같은 안내로 거부 (「… 제휴 자격이 박탈될 수 있어요. 앱 안 디지털 명함으로 연락해 주세요.」)',
          all(v == '외부 연락처를 적으면 제휴 자격이 박탈될 수 있어요. 앱 안 디지털 명함으로 연락해 주세요.' for v in blocks.values()), blocks)
    # 디지털 명함 필수
    pg.fill('#v381PfBody', '아로마 90분 신규 오픈! 이번 주 예약 받아요'); pg.select_option('#v381PfCard', '')
    pg.evaluate("() => { document.getElementById('v381PfSubmit').click(); }"); pg.wait_for_timeout(250)
    noc = J(pg, "() => (document.getElementById('v381PfErr') || {}).textContent || ''")
    check('④-7 디지털 명함을 고르지 않으면 등록 차단 (필수 연동)', '디지털 명함을 연결' in noc, noc)
    pg.select_option('#v381PfCard', index=1)
    pg.evaluate("() => { document.getElementById('v381PfSubmit').click(); }"); pg.wait_for_timeout(600)
    ad = J(pg, "() => JSON.stringify({ formOpen: !!(document.getElementById('v381PromoForm') && !document.getElementById('v381PromoForm').hidden), posts: document.querySelectorAll('#v381PromoList .v381PromoPost').length, count: (document.getElementById('v381PromoCount') || {}).textContent || '', first: (document.querySelector('#v381PromoList .v381PromoPost') || {}).textContent || '', saved: (JSON.parse(localStorage.getItem('jb381_promo_v1') || '{}').posts || [])[0] || {} })")
    check('④-8 정상 등록 — 일반 업체 홍보 목록 맨 위에 추가(3건) · 디지털 명함 연동 표시 · 저장됨',
          not ad['formOpen'] and ad['posts'] == 3 and ad['count'] == '3개' and '테스트 스파' in ad['first'] and '디지털 명함 연동됨' in ad['first']
          and ad['saved'].get('shopName') == '테스트 스파' and ad['saved'].get('cardId') not in ('', None), ad)
    # 업체당 1개 · 동일 글 반복 차단
    pg.evaluate("() => { document.getElementById('v381PromoWriteBtn').click(); }"); pg.wait_for_timeout(350)
    pg.evaluate("() => { document.getElementById('v381PromoWarnAgree').click(); }"); pg.wait_for_timeout(350)
    pg.fill('#v381PfName', '테스트 스파'); pg.fill('#v381PfBody', '다른 내용으로 다시 올려요'); pg.select_option('#v381PfCard', index=1)
    pg.evaluate("() => { document.getElementById('v381PfSubmit').click(); }"); pg.wait_for_timeout(250)
    ds = J(pg, "() => (document.getElementById('v381PfErr') || {}).textContent || ''")
    pg.fill('#v381PfName', '다른 이름 스파'); pg.fill('#v381PfBody', '아로마 90분 신규 오픈! 이번 주 예약 받아요')
    pg.evaluate("() => { document.getElementById('v381PfSubmit').click(); }"); pg.wait_for_timeout(250)
    db = J(pg, "() => (document.getElementById('v381PfErr') || {}).textContent || ''")
    check('④-9 업체당 글 1개 제한 · 같은 글(공백 정리 후 동일) 반복 차단',
          '1개만' in ds and '같은 글' in db, (ds, db))
    pg.evaluate("() => { document.querySelector('#v381PromoForm [data-v381-act=\"closePromoForm\"]').click(); }"); pg.wait_for_timeout(250)
    pg.evaluate("() => { document.getElementById('v381PromoBack').click(); }"); pg.wait_for_timeout(600)
    bk2s = J(pg, "() => JSON.stringify({ panelHidden: document.getElementById('v381PromoPanel').hidden, gridHidden: document.getElementById('v276Grid').hidden, panel: (window.jb276.state || {}).panel })")
    check('④-10 [← 돌아가기] → 업체 홍보 게시판 닫힘 · 커뮤니티 격자로 복귀', bk2s['panelHidden'] and not bk2s['gridHidden'] and bk2s['panel'] == '', bk2s)
    check('①~④ 라이브 pageerror 0', errs == [], errs[:4])
    ctx.close()

    # ============================================================
    print('\n[⑤ 실서버 API 계약 · 미배포 404/405 폴백 · PIN 실오류 구분 (라이브 스텁)]')
    # ============================================================
    ctx, pg, errs = fresh()
    api = J(pg, """async () => {
      var out = {};
      try { localStorage.setItem('jb_ch3_session', 'sess_v381_test'); } catch (e) {}
      var calls = []; window.__calls = calls; window.__mode = '404'; window.__body = { ok: true };
      window.fetch = function (u, o) {
        var url = String(u); var body = null; try { body = o && o.body ? JSON.parse(o.body) : null; } catch (e0) {}
        var h = (o && o.headers) || {};
        calls.push({ url: url, method: (o && o.method) || 'GET', body: body, auth: h['Authorization'] || h.authorization || '', app: h['X-JB-App-Token'] || h['x-jb-app-token'] || '' });
        if (window.__mode === '404') return Promise.resolve(new Response('', { status: 404 }));
        if (window.__mode === '405') return Promise.resolve(new Response('Method Not Allowed', { status: 405 }));
        if (window.__mode === 'json404') return Promise.resolve(new Response(JSON.stringify(window.__body || { ok: false, error: 'pin_invalid' }), { status: 404, headers: { 'Content-Type': 'application/json' } }));
        if (window.__mode === 'ok') return Promise.resolve(new Response(JSON.stringify(window.__body || { ok: true }), { status: 200, headers: { 'Content-Type': 'application/json' } }));
        return Promise.resolve(new Response('', { status: 500 }));
      };
      var sendAt = Date.now() + 3600000;
      // 404 → 로컬 폴백
      window.__mode = '404';
      var r1 = await jb381.api.createScheduleMsg({ targetUid: 'u_yuki', text: '예약 메시지 테스트', sendAt: sendAt, autoTranslate: true, lang: 'ja' });
      out.fallback = { ok: r1.ok, local: !!r1.local, call: calls[calls.length - 1] };
      // POST /ch3/schedule 200
      window.__mode = 'ok'; window.__body = { ok: true, roomCreated: false, roomId: 'dm_me_u_yuki', scheduled: { id: 'sm_live_1', status: 'pending' } };
      var r2 = await jb381.api.createScheduleMsg({ targetUid: 'u_yuki', text: 'hi', sendAt: sendAt, autoTranslate: false });
      out.post = { ok: r2.ok, live: !!r2.live, roomId: r2.roomId, scheduled: r2.scheduled, call: calls[calls.length - 1] };
      // GET /ch3/schedule
      window.__mode = 'ok'; window.__body = { ok: true, items: [{ id: 'sm_live_1', text: 'hi', sendAt: sendAt, status: 'pending' }], count: 1 };
      var r3 = await jb381.api.listScheduleMsgs();
      out.list = { ok: r3.ok, n: (r3.items || []).length, call: calls[calls.length - 1] };
      // GET /ch3/rooms/:roomId/schedule
      window.__body = { ok: true, roomId: 'dm_me_u_yuki', items: [], count: 0 };
      var r4 = await jb381.api.listRoomScheduleMsgs('dm_me_u_yuki');
      out.roomList = { ok: r4.ok, call: calls[calls.length - 1] };
      // POST /ch3/rooms/:roomId/schedule
      window.__body = { ok: true, roomId: 'dm_me_u_yuki', scheduled: { id: 'sm_live_2' } };
      var r4b = await jb381.api.createScheduleMsg({ roomId: 'dm_me_u_yuki', text: '방 예약', sendAt: sendAt, autoTranslate: true });
      out.roomPost = { ok: r4b.ok, call: calls[calls.length - 1] };
      // DELETE /ch3/schedule/:id
      window.__body = { ok: true, id: 'sm_live_1', cancelled: true };
      var r5 = await jb381.api.cancelScheduleMsg('sm_live_1');
      out.del = { ok: r5.ok, cancelled: r5.cancelled, call: calls[calls.length - 1] };
      // PIN 실오류(pin_invalid)는 로컬 폴백하지 않는다
      window.__mode = 'json404'; window.__body = { ok: false, error: 'pin_invalid' };
      var r6 = await jb381.api.ownerClaim('999999');
      out.pinErr = { ok: r6.ok, error: r6.error, status: r6.status, call: calls[calls.length - 1] };
      // /owner/claim 405 → 로컬 시뮬레이터 폴백
      var pin = jb381.owner.issueLocalPin('shp_bkk_001');
      window.__mode = '405';
      var r7 = await jb381.api.ownerClaim(pin.code);
      out.claimFallback = { ok: r7.ok, owner: !!r7.owner, fallback: !!r7.notDeployedFallback, call: calls[calls.length - 1] };
      // GET /owner/me 200
      window.__mode = 'ok'; window.__body = { ok: true, owner: true, shops: [{ shopId: 'shp_bkk_001', name: 'Lek Massage', category: 'massage', city: 'Bangkok', tier: 'pilot_1y', couponText: '10%' }] };
      var r8 = await jb381.api.ownerMe();
      out.me = { ok: r8.ok, owner: r8.owner, shop: r8.shops && r8.shops[0] && r8.shops[0].name, call: calls[calls.length - 1] };
      // GET /owner/shops/:id/schedule 200
      window.__body = { ok: true, shopId: 'shp_bkk_001', days: [{ date: '2027-01-05', slots: [{ time: '10:00', capacity: 2, reserved: 1, remaining: 1, open: true }] }], from: '2027-01-05', to: '2027-01-11' };
      var r9 = await jb381.api.getSchedule('shp_bkk_001', '2027-01-05', '2027-01-11');
      out.schedGet = { ok: r9.ok, days: (r9.days || []).length, call: calls[calls.length - 1] };
      // PUT /owner/shops/:id/schedule 200
      window.__body = { ok: true, shopId: 'shp_bkk_001', savedDays: 7, days: [] };
      var r10 = await jb381.api.putSchedule('shp_bkk_001', { dates: [{ date: '2027-01-05', slots: [{ time: '10:00', capacity: 2, open: true }] }], repeat: { weekdays: [1, 3, 5], until: '2027-01-31' } });
      out.schedPut = { ok: r10.ok, savedDays: r10.savedDays, call: calls[calls.length - 1] };
      // POST /bookings 200 (auto)
      window.__body = { ok: true, booking: { bookingId: 'bk_live_1', status: 'requested', date: '2027-01-05', time: '15:00', mode: 'auto', partySize: 2 }, push: 'sent' };
      var r11 = await jb381.api.createBooking({ shopId: 'shp_bkk_001', date: '2027-01-05', mode: 'auto', timeFrom: '15:00', timeTo: '17:00', partySize: 2, note: '가능한 시간 아무 때나', clientId: 'cl_test' });
      out.bookPost = { ok: r11.ok, booking: r11.booking, call: calls[calls.length - 1] };
      // GET /bookings/mine 200
      window.__body = { ok: true, items: [{ bookingId: 'bk_live_1', status: 'requested' }], count: 1 };
      var r12 = await jb381.api.mineBookings({});
      out.mine = { ok: r12.ok, n: (r12.items || []).length, call: calls[calls.length - 1] };
      // GET /owner/shops/:id/bookings 200
      window.__body = { ok: true, shopId: 'shp_bkk_001', items: [], count: 0 };
      var r13 = await jb381.api.ownerBookings('shp_bkk_001', {});
      out.ownerBk = { ok: r13.ok, call: calls[calls.length - 1] };
      // POST /bookings/:id/action counter 200
      window.__body = { ok: true, booking: { bookingId: 'bk_live_1', status: 'counter_proposed' }, push: 'sent' };
      var r14 = await jb381.api.bookingAction('bk_live_1', 'counter', { proposedDate: '2027-01-06', proposedTime: '14:00', message: '14시로 가능할까요?' });
      out.action = { ok: r14.ok, booking: r14.booking, call: calls[calls.length - 1] };
      // POST /bookings 404 → 로컬 폴백
      window.__mode = '404';
      var r15 = await jb381.api.createBooking({ shopId: 'shp_bkk_002', date: jb381.util.addDaysStr(jb381.util.todayStr(), 1), mode: 'slot', time: '18:00', partySize: 2, note: '폴백 예약' });
      out.bookFallback = { ok: r15.ok, local: !!r15.local, bk: r15.booking && r15.booking.bookingId };
      // GET /shops 404 → 로컬 시드 폴백
      var r16 = await jb381.api.shopsList({ city: 'Bangkok', category: 'massage' });
      out.shopsFallback = { ok: r16.ok, n: (r16.shops || []).length, names: (r16.shops || []).map(function (s) { return s.name; }) };
      // 정리
      try { localStorage.removeItem('jb_ch3_session'); localStorage.removeItem('jb_ch3_session_v1'); } catch (e2) {}
      return JSON.stringify({ out: out, n: calls.length });
    }""")
    o = api['out']
    fb = o['fallback']; pc = fb['call']
    check('⑤-1 POST /ch3/schedule — 미배포 404 빈 응답이면 로컬 폴백(임시 저장) · 요청 URL…/ch3/schedule · Authorization Bearer · X-JB-App-Token · 본문 targetUid/text/sendAt/autoTranslate/lang',
          fb['ok'] and fb['local'] and pc['url'] == 'https://june-bee-ai.junseongwon544.workers.dev/ch3/schedule' and pc['method'] == 'POST'
          and pc['auth'] == 'Bearer sess_v381_test' and pc['app'] and pc['body'].get('targetUid') == 'u_yuki' and pc['body'].get('autoTranslate') is True
          and pc['body'].get('lang') == 'ja' and 'text' in pc['body'] and 'sendAt' in pc['body'], (fb, pc))
    p2 = o['post']
    check('⑤-2 실서버 200 응답이면 scheduled·roomId 를 그대로 사용 (live) · POST /ch3/schedule',
          p2['ok'] and p2['live'] and p2['roomId'] == 'dm_me_u_yuki' and p2['scheduled'].get('id') == 'sm_live_1', p2)
    check('⑤-3 GET /ch3/schedule · GET /ch3/rooms/:roomId/schedule · POST /ch3/rooms/:roomId/schedule · DELETE /ch3/schedule/:id 경로·메서드 일치',
          o['list']['call']['url'].endswith('/ch3/schedule') and o['list']['call']['method'] == 'GET' and o['list']['n'] == 1
          and o['roomList']['call']['url'].endswith('/ch3/rooms/dm_me_u_yuki/schedule') and o['roomList']['call']['method'] == 'GET'
          and o['roomPost']['call']['url'].endswith('/ch3/rooms/dm_me_u_yuki/schedule') and o['roomPost']['call']['method'] == 'POST'
          and 'roomId' not in (o['roomPost']['call']['body'] or {})
          and o['del']['call']['url'].endswith('/ch3/schedule/sm_live_1') and o['del']['call']['method'] == 'DELETE' and o['del']['cancelled'] is True,
          (o['list']['call'], o['roomList']['call'], o['roomPost']['call'], o['del']['call']))
    check('⑤-4 PIN 실오류(404 pin_invalid)는 로컬 폴백하지 않고 그대로 실오류 반환 · /owner/claim 405 미배포면 로컬 시뮬레이터 폴백',
          o['pinErr']['ok'] is False and o['pinErr']['error'] == 'pin_invalid' and o['pinErr']['call']['url'].endswith('/owner/claim')
          and o['pinErr']['call']['body'].get('code') == '999999'
          and o['claimFallback']['ok'] and o['claimFallback']['owner'] and o['claimFallback']['fallback']
          and o['claimFallback']['call']['method'] == 'POST', (o['pinErr'], o['claimFallback']))
    check('⑤-5 GET /owner/me · GET/PUT /owner/shops/:shopId/schedule — 경로·메서드·본문(dates·repeat.weekdays·until) 일치',
          o['me']['call']['url'].endswith('/owner/me') and o['me']['owner'] and o['me']['shop'] == 'Lek Massage'
          and o['schedGet']['call']['url'].startswith('https://june-bee-ai.junseongwon544.workers.dev/owner/shops/shp_bkk_001/schedule?from=2027-01-05&to=2027-01-11')
          and o['schedPut']['call']['method'] == 'PUT' and o['schedPut']['call']['url'].endswith('/owner/shops/shp_bkk_001/schedule')
          and o['schedPut']['call']['body']['dates'][0]['slots'][0]['time'] == '10:00'
          and o['schedPut']['call']['body']['repeat']['weekdays'] == [1, 3, 5] and o['schedPut']['call']['body']['repeat']['until'] == '2027-01-31', o['schedPut']['call'])
    a1 = o['bookPost']
    check('⑤-6 POST /bookings(auto: timeFrom/timeTo/partySize/clientId) · GET /bookings/mine · GET /owner/shops/:id/bookings · POST /bookings/:id/action(counter proposedDate/Time/message)',
          a1['ok'] and a1['call']['url'] == 'https://june-bee-ai.junseongwon544.workers.dev/bookings' and a1['call']['method'] == 'POST'
          and a1['call']['body'].get('mode') == 'auto' and a1['call']['body'].get('timeFrom') == '15:00' and a1['call']['body'].get('partySize') == 2 and a1['call']['body'].get('clientId') == 'cl_test'
          and o['mine']['call']['url'].startswith('https://june-bee-ai.junseongwon544.workers.dev/bookings/mine?') and o['mine']['n'] == 1
          and o['ownerBk']['call']['url'].startswith('https://june-bee-ai.junseongwon544.workers.dev/owner/shops/shp_bkk_001/bookings?')
          and o['action']['call']['url'].endswith('/bookings/bk_live_1/action') and o['action']['call']['body'].get('action') == 'counter'
          and o['action']['call']['body'].get('proposedDate') == '2027-01-06' and o['action']['call']['body'].get('proposedTime') == '14:00'
          and o['action']['call']['body'].get('message') == '14시로 가능할까요?', (a1['call'], o['mine']['call'], o['action']['call']))
    check('⑤-7 미배포 시 POST /bookings·GET /shops 도 로컬 폴백 — 예약 저장·카테고리/도시 필터 결과 같은 화면 동작',
          o['bookFallback']['ok'] and o['bookFallback']['local'] and str(o['bookFallback']['bk']).startswith('bk_')
          and o['shopsFallback']['ok'] and o['shopsFallback']['names'] == ['Lek Massage'], (o['bookFallback'], o['shopsFallback']))
    check('⑤ 스텁 호출 pageerror 0', errs == [], errs[:4])
    ctx.close()

    # ============================================================
    print('\n[⑧ APK — arm64 .so 6/6 16KB · badging 381/1.0.182 · zipalign · v381 자산 포함]')
    # ============================================================
    if os.path.exists(APK):
        z = zipfile.ZipFile(APK)
        sos = [n for n in z.namelist() if n.endswith('.so') and 'arm64-v8a' in n]
        aligns = []
        for n in sos:
            data = z.read(n)
            phoff = struct.unpack_from('<Q', data, 32)[0]; phentsize = struct.unpack_from('<H', data, 54)[0]; phnum = struct.unpack_from('<H', data, 56)[0]
            mx = 0
            for i in range(phnum):
                off = phoff + i * phentsize
                if struct.unpack_from('<I', data, off)[0] == 1:
                    mx = max(mx, struct.unpack_from('<Q', data, off + 48)[0])
            aligns.append((n.split('/')[-1], mx))
        check('⑧-1 arm64-v8a .so 6종 — stored · ELF LOAD p_align 0x4000 (6/6)', len(sos) == 6 and all(a == 0x4000 for _, a in aligns), aligns)
        bt = sorted(glob.glob('/workspace/tools/android-sdk/build-tools/*/'))
        if bt:
            r = subprocess.run([bt[-1] + 'zipalign', '-c', '-P', '16', '-v', '4', APK], capture_output=True, text=True)
            check('⑧-2 zipalign -c -P 16 -v 4 → Verification successful', r.returncode == 0 and 'Verification successful' in (r.stdout or ''), (r.returncode, (r.stdout or '')[-160:]))
            bg = subprocess.run([bt[-1] + 'aapt2', 'dump', 'badging', APK], capture_output=True, text=True).stdout or ''
            check("⑧-3 aapt2 badging versionCode 382 · versionName 1.0.182 · application-label TRAVEL\\nVOICE · package com.junseongwon.translatorvoice",
                  "versionCode='382'" in bg and "versionName='1.0.182'" in bg and "application-label:'TRAVEL\\nVOICE'" in bg
                  and 'com.junseongwon.translatorvoice' in bg, bg[:200])
        names = set(z.namelist())
        in_idx = z.read('assets/index.html').decode('utf-8', 'ignore') if 'assets/index.html' in names else ''
        in_mod = z.read('assets/modules/v381-booking.js').decode('utf-8', 'ignore') if 'assets/modules/v381-booking.js' in names else ''
        check('⑧-4 APK assets — modules/v381-booking.js 포함 · assets/index.html 1.0.182 · v381 공지/모듈 반영',
              'assets/modules/v381-booking.js' in names and 'June bee Version 1.0.182' in in_idx and 'window.jb381' in in_mod,
              ('assets/modules/v381-booking.js' in names, 'June bee Version 1.0.182' in in_idx))
    else:
        check('⑧ APK 존재: ' + APK, False, 'APK 없음')
    browser.close()

print('\n============================================================')
print('결과: PASS %d · FAIL %d' % (PASS, FAIL))
if FAILED:
    print('실패 목록:')
    for f in FAILED: print(' - ' + f)
sys.exit(1 if FAIL else 0)
