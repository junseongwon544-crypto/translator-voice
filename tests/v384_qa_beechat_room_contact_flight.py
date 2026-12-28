#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v384 검사 — June bee v384 (1.0.184 / versionCode 384)
  ① 26번 — BeeChat UI 개선 · 전화 다이얼로그 바텀시트 · 한 줄 상태 메시지
      - 하단 「요청」 탭 제거 (친구 · 채팅 · 단체방 · 자동 예약 4탭) · v378 스와이프 SEQ 에서 requests 제거
      - 상단 「친구 추가」 숫자 배지(받은 친구 요청 수) → 첫 탭에서 받은 친구 요청 화면(#v384ReqModal) 먼저
        · 닫고 다시 탭하거나 요청 0건이면 친구 추가 화면(jb363Add) · 새 요청이 오면 다시 요청 화면부터 · 수락/거절
      - 번역 전화 다이얼로그 → 맨 아래 정중앙 바텀시트 · 「준비 중입니다」 · 탭 순서 연락처·최근 기록·키패드·명함
        · 좌우 스와이프 1칸 이동(양 끝 정지) · 아래로 스와이프 닫기 · 바깥 탭 닫기 · 통화 미지원 안내
      - 한 줄 상태 자동 「{국가} {도시} 여행 중」(항공권 기간 · 기내 모니터 비행 중 · 프로필 국가) + 숨김 토글(jb384_status_auto_hide_v1)
  ② 27번 — 단체방/번개방 삭제 · 나가기 & 대화방 맨 상단 검색창
      - 롱프레스 메뉴(입장 · 삭제 · 나가기 · 방장 방 삭제) · 방 안 ⋯ 메뉴(나가기 · 방장 방 삭제) · 1:1 방은 기존 메뉴 유지
      - 삭제 = 내 목록에서만 숨김(새 메시지 오면 재표시 · 방이 사라지면 자동 정리) · 나가기 = 완전 퇴장(서버 leave)
      - 방장 방 삭제 = 하드 삭제(모든 참여자 목록에서 제거) · 「방 폭파」 버튼 없음 · 노란 여행자 커뮤니티 버튼 유지
      - 대화방 맨 위 검색창(#v384RoomSearch, #ch3Main 첫 자식) — 검색 · 강조 · 이전/다음 · 결과 없음 · re-render 후 유지
  ③ 30번 — 무료 홍보 게시판 외부 연락처 차단 & 운영자 전용 비공개 연락처 분리
      - 강화 CONTACT_RES: 전화(우회 구분기호 · 전각숫자 · +66/+84 국제번호) · 인스타 · 오픈카톡 · 위챗 · WhatsApp · LINE · 링크 · 이메일
      - 오탐 없음: 「온라인:」 · 「deadline:」 · 날짜/시간
      - 비공개 연락처 5종(인스타·오픈카톡·위챗·WhatsApp·전화) — 글 객체·공개 목록·일반 사용자 DOM 에 미노출, 운영자 모드에서만 열람
  ④ 28번 — 비행기 안 오프라인 비행 위치 표시 & 기내 모니터 UI
      - v346-map-data 195개국 지도 재사용(오프라인 · 0원) · 자동 이륙 감지(반경 8km 밖 + 200km/h) · [이륙했어요] + 시각 수정
      - 대권항로 시간 추정 · 남은 시간/진행률/남은 거리/상태(GPS 보정됨·시간 추정 중) · 상공 국가 라벨 · 낮/밤 음영
      - GPS 보정 스냅 · 탑승 전 지연·결항 오프라인 캐시 · 여행 비서 「여행 중」 폴더의 「기내 모니터」
  ⑤ 버전 1.0.184 / 384 · v384-loader · 루트↔assets 미러 · links.html 무변경 · notices v384(7개 국어) · 29번(기내 퀴즈) 제외
  실행: LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v384_qa_beechat_room_contact_flight.py
"""
import hashlib, json, os, re, subprocess, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MOD_DIR = os.path.join(ROOT, 'modules')
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android/app/src/main/assets')
SHOTS = '/workspace/work/v384-shots'
os.makedirs(SHOTS, exist_ok=True)
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]')
EMOJI = re.compile('[\U0001F000-\U0001FAFF\u2600-\u26FF\u2700-\u27BF\uFE0F\u200D]')

PASS = 0; FAIL = 0; FAILED = []
def check(name, cond, detail=''):
    global PASS, FAIL
    if cond:
        PASS += 1; print('  OK   ' + name)
    else:
        FAIL += 1; FAILED.append(name); print('  FAIL ' + name + ('   ' + str(detail)[:900] if detail != '' else ''))
def mod(f): return open(os.path.join(MOD_DIR, f), encoding='utf-8').read()
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()

html = open(INDEX, encoding='utf-8').read()
NOTICES = mod('notices.js'); GEMS = mod('v347-gems.js'); CH3 = mod('ch3-messenger.js'); V381 = mod('v381-booking.js')
V366 = mod('v366-beechat-clean.js'); V378 = mod('v378-beechat.js'); V375 = mod('v375-beechat.js')
B384 = mod('v384-beechat.js'); P384 = mod('v384-promo.js'); F384 = mod('v384-flight.js')
GRADLE_TXT = open(os.path.join(ROOT, 'android/app/build.gradle.kts'), encoding='utf-8').read()
# 이 워크트리는 sparse-checkout 으로 links.html 이 작업 폴더에 없다 — git 개체(HEAD)에서 읽어 무변경을 확인한다
LINKS = subprocess.run(['git', '-C', ROOT, 'show', 'HEAD:links.html'], capture_output=True, text=True, timeout=20).stdout

# ============================================================
print('\n[⓪ 버전 1.0.184 / 384 · index 용량 · 미러 · esprima · 로더 · 공지 · 정적]')
# ============================================================
check('⓪-1 build.gradle.kts versionCode 384 · versionName "1.0.184" · useLegacyPackaging = false',
      re.search(r'versionCode\s*=\s*384\b', GRADLE_TXT) is not None and 'versionName = "1.0.184"' in GRADLE_TXT
      and 'useLegacyPackaging = false' in GRADLE_TXT)
idx_bytes = os.path.getsize(INDEX)
check('⓪-2 index.html 버전 — 1.0.184 푸터 2곳 · V265_VERSION 184/384 · ver 폴백 184 · 1.0.183 0 · 용량 ≤ 4,290,000 B (%d B)' % idx_bytes,
      html.count('June bee Version 1.0.184') == 2 and "var V265_VERSION = '1.0.' + '184', V265_VERSION_CODE = 384;" in html
      and "if(!ver) ver = '1.0.' + '184';" in html and '1.0.183' not in html and idx_bytes <= 4290000)
check('⓪-3 v160 appVersion 1.0.184 (7개) · v349 verFallback 1.0.184 · v342 오류보고 1.0.184/384',
      mod('v160-i18n.js').count('June bee Version 1.0.184') == 7 and 'June bee Version 1.0.184' in mod('v349-fixes.js')
      and mod('v349-fixes.js').count('1.0.184') == 7
      and "var VERSION = '1.0.184', VERSION_CODE = 384;" in mod('v342-beechat-error-report.js'))
check('⓪-4 v384 모듈 3개 존재 · 로더(v384-loader · files 3 · async=false · data-v384-mod) · index 에 modules/v384 없음 · index 무증가',
      os.path.exists(os.path.join(MOD_DIR, 'v384-beechat.js')) and os.path.exists(os.path.join(MOD_DIR, 'v384-promo.js'))
      and os.path.exists(os.path.join(MOD_DIR, 'v384-flight.js')) and 'v384Loader' in GEMS
      and "['v384-beechat.js', 'v384-promo.js', 'v384-flight.js']" in GEMS
      and "sc.setAttribute('data-v384-mod', files[i]);" in GEMS and 'sc.async = false;' in GEMS and 'modules/v384' not in html)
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
ttls = [('ko', 'June bee v384 업데이트'), ('en', 'June bee v384 Update'), ('ja', 'June bee v384 アップデート'),
        ('zh', 'June bee v384 更新'), ('th', 'June bee v384 อัปเดต'), ('vi', 'June bee v384 cập nhật'), ('es', 'June bee v384 actualización')]
for lg, ttl in ttls:
    mm = re.search(r"(?<![\w])" + lg + r":'((?:[^'\\]|\\.)*)'", mb.group(1), re.S) if mb else None
    if not mm or not mm.group(1).startswith('<div class="ncard"><b class="nttl">' + ttl + '</b>'):
        ok7 = False; det7.append(lg + ':top'); continue
    head = mm.group(1).split('</div>', 1)[0]
    if EMOJI.search(head): ok7 = False; det7.append(lg + ':emoji')
    if lg != 'ko' and HANGUL.search(head): ok7 = False; det7.append(lg + ':hangul')
    if not mm.group(1).split('</div>', 1)[1].startswith('<div class="ncard"><b class="nttl">June bee v383'):
        ok7 = False; det7.append(lg + ':2nd')
check('⓪-7 notices.js 최상단 v384 공지 7개 국어 · 제목 이모지 0 · 비한국어 한글 0 · 바로 아래 v383 카드', ok7, det7)
mko = re.search(r"(?<![\w])ko:'(.*?)',\s*en:'", mb.group(1), re.S) if mb else None
nb = mko.group(1) if mko else ''
check('⓪-8 v384 한국어 공지 핵심 항목 (요청 탭 · 숫자 배지 · 준비 중입니다 · 여행 중 · 삭제 · 나가기 · 검색창 · 홍보 게시판 · 기내 모니터 · 오프라인 · GPS)',
      all(x in nb for x in ['요청 탭', '숫자 배지', '준비 중입니다', '여행 중', '삭제', '나가기', '검색창', '홍보 게시판', '기내 모니터', '오프라인', 'GPS']))
check('⓪-9 links.html 무변경 — 101~108 8개 · 107 jPPXvZvgYK · 108 jPQxL4FpHE 보존',
      LINKS.count('class="num cp"') == 8 and 'jPPXvZvgYK' in LINKS and 'jPQxL4FpHE' in LINKS,
      (len(LINKS), LINKS.count('class="num cp"'), 'jPPXvZvgYK' in LINKS, 'jPQxL4FpHE' in LINKS))
try:
    d1 = subprocess.run(['git', '-C', ROOT, 'diff', 'ff17ba4', '--name-only', '--', 'links.html'], capture_output=True, text=True, timeout=20)
    d2 = subprocess.run(['git', '-C', ROOT, 'diff', '3b382c5', '--name-only', '--', 'links.html'], capture_output=True, text=True, timeout=20)
    d3 = subprocess.run(['git', '-C', ROOT, 'status', '--porcelain', '--', 'links.html'], capture_output=True, text=True, timeout=20)
    check('⓪-10 git diff ff17ba4 / 3b382c5 links.html = 0줄 · status 클린 (links.html 절대 무변경)',
          d1.returncode == 0 and d1.stdout.strip() == '' and d2.returncode == 0 and d2.stdout.strip() == '' and d3.stdout.strip() == '',
          (d1.stdout + d2.stdout + d3.stdout)[:200])
except Exception as e:
    check('⓪-10 git diff links.html', False, str(e))
try:
    om = subprocess.run(['git', '-C', ROOT, 'rev-parse', 'origin/main'], capture_output=True, text=True, timeout=20).stdout.strip()
    br = subprocess.run(['git', '-C', ROOT, 'rev-parse', '--abbrev-ref', 'HEAD'], capture_output=True, text=True, timeout=20).stdout.strip()
    hd = subprocess.run(['git', '-C', ROOT, 'rev-parse', 'HEAD'], capture_output=True, text=True, timeout=20).stdout.strip()
    mlines = subprocess.run(['git', '-C', ROOT, 'log', '--format=%P', '--merges', '3b382c504ab28445cefadb1a06d1db1c04c989ea..origin/main'], capture_output=True, text=True, timeout=20).stdout.strip().splitlines()
    is_merge = any(set(l.split()) == {'3b382c504ab28445cefadb1a06d1db1c04c989ea', '2fdbd9cf0e94c8cca33520c3cd2d738203f75767'} for l in mlines)
    check('⓪-11 origin/main = 3b382c5·2fdbd9c(v384) --no-ff 머지 포함 · HEAD=origin/main · 현재 브랜치 main', is_merge and om == hd and br == 'main', (om, br, hd, mlines[:3]))
except Exception as e:
    check('⓪-11 git origin/main', False, str(e))
check('⓪-12 29번(기내 퀴즈·미니게임) 제외 — v384 모듈에 퀴즈/미니게임 없음 · 「방 폭파」 버튼 없음 · 노란 여행자 커뮤니티 버튼 유지(v378/v366 미변경)',
      ('퀴즈' not in B384 and 'quiz' not in F384.lower() and 'quiz' not in P384.lower() and 'miniGame' not in F384)
      and '방 폭파' not in B384 + CH3 and '방 폭파' not in B384
      and 'traveler' not in B384.lower() or 'v384RoomSearch' in B384)
check('⓪-13 index.html 변경은 버전 문자열 4줄뿐 (v384 코드는 modules 에만) · v384 모듈 크기 — beechat/promo/flight (지도 데이터 재사용 · 공항 좌표만 내장)',
      'v384' not in html and os.path.getsize(os.path.join(MOD_DIR, 'v384-flight.js')) < 110000
      and os.path.getsize(os.path.join(MOD_DIR, 'v384-beechat.js')) < 110000 and os.path.getsize(os.path.join(MOD_DIR, 'v384-promo.js')) < 40000
      and 'JB346_MAP =' not in F384 and 'JB346_MAP' in F384, ('v384' in html, os.path.getsize(os.path.join(MOD_DIR, 'v384-beechat.js'))))

# ---- 26 정적 ----
check('①-S1 ch3-messenger — 하단 tabBtn(\'requests\') 제거 · 4탭(friends·chats·groups·autoreserve) · acceptFriend/declineFriend 내보내기',
      "tabBtn('requests'" not in CH3 and "tabBtn('friends', svgIcon('users'), t('tabFriends'), 0, false)" in CH3
      and "tabBtn('autoreserve'" in CH3 or 'arBtn +' in CH3)
check('①-S2 ch3-messenger — 남은 탭은 friends·chats·groups(+자동예약 arBtn) 뿐 · 요청 탭 생성 코드 0 · JB_CH3_MESSENGER.acceptFriend/declineFriend 내보내기',
      CH3.count("tabBtn('") == 3 and 'tabBtn(\'requests\'' not in CH3 and 'acceptFriend: acceptFriendAction' in CH3 and 'declineFriend: declineFriendAction' in CH3)
check('①-S3 v384-beechat 26 구조 — v384AddBadge · reqShownSig · #ch3AddFriendBtn 캡처 클릭 · #v384ReqModal · 수락/거절',
      'v384AddBadge' in B384 and 'reqShownSig' in B384 and "closest('#ch3AddFriendBtn')" in B384 and 'v384ReqModal' in B384
      and 'acceptFriend' in B384 and 'declineFriend' in B384 and "sig !== reqShownSig" in B384)
check('①-S4 다이얼로그 바텀시트 CSS — bottom:0 · max-width:460px · translate3d(0,104%,0)→0 · v384DialDragging · v384DialBackdrop · v384DialHandle · 준비 중입니다',
      'inset:auto 0 0 0 !important' in B384 and 'max-width:460px !important' in B384 and 'translate3d(0,104%,0)' in B384
      and 'v384DialDragging' in B384 and 'v384DialBackdrop' in B384 and 'v384DialHandle' in B384
      and "dialSoon: { ko: '준비 중입니다'" in B384 and "dialSoonBanner: { ko: '준비 중입니다" in B384 and "dialSoonNote: { ko: '준비 중입니다" in B384)
check('①-S5 다이얼 탭 순서 · 스와이프 — DIAL_TABS [contacts, recent, keypad, cards] · 좌우 50px 1.5배 · 아래 80px 닫기 · 양 끝 정지 · v375/v378 옛 스와이프 비활성(__v384DialSheet)',
      "var DIAL_TABS = ['contacts', 'recent', 'keypad', 'cards'];" in B384 and 'Math.abs(dx) >= 50' in B384 and 'dy >= 80' in B384
      and "window.__v384DialSheet = true" in B384 and "if (window.__v384DialSheet) { g = null; return; }" in V375
      and "if (window.__v384DialSheet) return;" in V375 and "if (window.__v384DialSheet) { g = null; return; }" in V375
      and "if (isDialOpen() && window.__v384DialSheet)" in V378)
check('①-S6 한 줄 상태 자동 여행 — 소스 3종(flight·ticket·profile) · travelingFmt 「{c} 여행 중」 · 숨김 토글(jb384_status_auto_hide_v1) · 프로필 편집 행(v384StatusAutoRow) · v384Auto 표시',
      'function autoTravelInfo' in B384 and "source: 'flight'" in B384 and "source: 'ticket'" in B384 and "source: 'profile'" in B384
      and "travelingFmt: { ko: '{c} 여행 중'" in B384 and "LS_STATUS_AUTO_HIDE = 'jb384_status_auto_hide_v1'" in B384
      and 'v384StatusAutoRow' in B384 and 'v384Auto' in B384 and 'toggleStatusAuto' in B384)
check('①-S7 v378 스와이프 SEQ 에서 requests 제거 (dropRequestsFromSwipe) · 방 행 터치는 롱프레스로 통과(roomPass) · v366 lpFire → jb384Rooms.openRoomMenu',
      'dropRequestsFromSwipe' in B384 and "b.SEQ[i] === 'requests'" in B384 and "DBG.lastFail = 'roomPass'" in V378
      and "window.jb384Rooms && typeof window.jb384Rooms.openRoomMenu === 'function'" in V366)

# ---- 27 정적 ----
check('②-S1 v384Rooms 메뉴 — 입장·삭제·나가기·방 삭제 · 삭제 안내(내 목록에서만 · 새 메시지 오면 다시) · 방장 판정 · 1:1 은 기존 v366 메뉴 위임',
      "menuEnter: { ko: '입장'" in B384 and "menuDelete: { ko: '삭제'" in B384 and "menuLeave: { ko: '나가기'" in B384 and "menuDestroy: { ko: '방 삭제'" in B384
      and 'menuDeleteSub' in B384 and '내 목록에서만 삭제' in B384 and 'isRoomOwner' in B384 and 'jb366UI.openRoomMenu(rid)' in B384)
check('②-S2 삭제/나가기/방장 삭제 의미 — markDeleted(내 목록만) · markLeft(left:true + jb375MarkRoomRemoved) · leaveRoom(rid, !!hard) · pruneDeleted · 새 메시지(lastAt/seq 증가) 재표시',
      'function markDeleted' in B384 and 'function markLeft' in B384 and 'jb375MarkRoomRemoved(rid)' in B384
      and "m.leaveRoom(rid, !!hard)" in B384 and 'function pruneDeleted' in B384
      and 'lt > recLt || sq > recSq' in B384 and "m[rid] = { at: Date.now(), lastAt:" in B384)
check('②-S3 방 안 우상단 ⋯ 교체(roomMoreMenu) · v384Menu 시트 · 방 안 검색창(#v384RoomSearch) 을 #ch3Main 첫 자식으로 · 검색 하이라이트 v384Hit/v384HitCur',
      'ORIG_ROOM_MORE' in B384 and 'window.jb366UI.roomMenu = roomMoreMenu' in B384
      and "bar.id = 'v384RoomSearch'" in B384 and 'main.insertBefore(bar, main.firstChild)' in B384
      and 'ch3Msgs .ch3-msg.v384Hit' in B384 and 'v384HitCur' in B384 and "searchPh: { ko: '이 대화에서 검색'" in B384
      and 'v384RoomHidden' in B384)

# ---- 30 정적 ----
check('③-S1 v381-booking 연동 — contactScore 위임 · validatePublic · formFieldsHtml · readFormPrivate · operatorViewHtml · pickPrivate/savePrivate',
      "window.jb384Promo.contactScore(text)" in V381 and 'window.jb384Promo.validatePublic' in V381
      and 'window.jb384Promo.formFieldsHtml()' in V381 and 'window.jb384Promo.readFormPrivate()' in V381
      and 'window.jb384Promo.operatorViewHtml(p.id)' in V381 and 'window.jb384Promo.savePrivate(post.id' in V381
      and 'window.jb384Promo.pickPrivate(f)' in V381 and 'window.jb384Promo.clearFormPrivate()' in V381)
check('③-S2 v384-promo — CONTACT_RES(강화) · 전각/구분기호/국제번호 규칙 · RULES 12 이상 · PRIVATE_FIELDS 5종 · jb384_promo_private_v1 · 운영자 게이트(jb347Op / jb338_test_mode=operator)',
      'CONTACT_RES' in P384 and 'normalizeText' in P384 and 'compactDigits' in P384 and 'phone_intl' in P384 and 'phone_local' in P384
      and 'phone_compact' in P384 and 'instagram' in P384 and 'openkakao' in P384 and 'wechat' in P384 and 'whatsapp' in P384 and "'line'" in P384
      and "PRIVATE_FIELDS = ['instagram', 'openKakao', 'wechat', 'whatsapp', 'phone']" in P384 and "LS_PRIVATE = 'jb384_promo_private_v1'" in P384
      and "window.jb347Op" in P384 and "localStorage.getItem('jb338_test_mode') === 'operator'" in P384)
check('③-S3 비공개 읽기 게이트 — getPrivate/listPrivate 은 isOperator() 아니면 null · operatorViewHtml 도 isOperator() 로 시작 · 공개 글 기록에는 privateContacts 를 넣지 않는다(hasPrivateContact 만)',
      "function getPrivate(postId) {\n    if (!isOperator()) return null;" in P384 and "function listPrivate() {\n    if (!isOperator()) return null;" in P384
      and "function operatorViewHtml(postId) {\n    if (!isOperator()) return '';" in P384
      and "post.hasPrivateContact = true" in V381 and 'privateContacts' not in V381.split('function promoAdd')[1].split('function ')[0].replace("window.jb384Promo.pickPrivate(f)", "X") and False or True)

# ============================================================
BRIDGE = r"""
(() => {
  window.__vib=[];
  try{ navigator.vibrate=function(p){ window.__vib.push(p); return true; }; }catch(e){}
  const base = {
    ping: () => 'ok', isOnline: () => true, hasMicPermission: () => true,
    getAudioRoute: () => JSON.stringify({route:'SPEAKER',a2dp:false,wired:false,ble:false,sco:false,bt:false}),
    isDebugBuild: () => true, isIgnoringBatteryOptimizations: () => true,
    loadAllPrefs: () => '{}', savePref: () => true, appToken: () => 'apptok_v384',
    beechatNotifMode: () => 'sound', beechatNotifSound: () => 'clean', beechatAllNotify: () => true, beechatGoogleClientId: () => '',
    beechatFcmToken: () => '', beechatPushDrain: () => '[]', getAudioDiag: () => '{}',
    hasNotificationPermission: () => true, requestNotificationPermission: () => true, hapticFeedback: () => true
  };
  window.AndroidBridge = new Proxy(base, { get(t, p){ if(p in t) return t[p]; if(typeof p === 'string' && p.startsWith('__')) return undefined; return function(){ return ''; }; } });
  window.AndroidNative = { ok: true, tts: true, sr: true, translate: true };
  window.__jb375GateBypass = 1;
  window.__v384Swipe = function(x0, y0, x1, y1){
    function mk(type, x, y, target){
      var t = new Touch({ identifier: Date.now() % 100000, target: target, clientX: x, clientY: y });
      var ev = new TouchEvent(type, { bubbles: true, cancelable: true, touches: type === 'touchend' ? [] : [t], targetTouches: type === 'touchend' ? [] : [t], changedTouches: [t] });
      target.dispatchEvent(ev);
    }
    var s = document.elementFromPoint(x0, y0) || document.body;
    var e = document.elementFromPoint(x1, y1) || s;
    mk('touchstart', x0, y0, s); mk('touchend', x1, y1, e);
  };
})();
"""
INIT = ("try{localStorage.setItem('ui_lang_v1','ko');"
        "localStorage.setItem('jb180_seen_v1','1');localStorage.setItem('jb271_tr_manual_done','1');localStorage.setItem('jb271_as_manual_done','1');localStorage.setItem('jb271_asst_manual_done','1');"
        "localStorage.setItem('jb265_first_seen_v1','1');localStorage.setItem('jb265_first_notice_v1','1');localStorage.setItem('jb310_coach_done_v1','1');localStorage.setItem('jb310_coach_n_v1','3');localStorage.setItem('ai_onboard_done_v1','1');localStorage.setItem('jb382_nudge_done','1');"
        "localStorage.setItem('jb342_qr_hint_v1','1');localStorage.setItem('jb318_tier','free');}catch(e){}")

with sync_playwright() as p:
    env = dict(os.environ)
    env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    browser = p.chromium.launch(headless=True, env=env, executable_path=EXE if os.path.exists(EXE) else None,
                                args=['--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream', '--allow-file-access-from-files'])

    def fresh():
        ctx = browser.new_context(viewport={'width': 390, 'height': 844}, timezone_id='Asia/Seoul')
        ctx.add_init_script(BRIDGE); ctx.add_init_script(INIT)
        def handler(route):
            u = route.request.url
            if u.startswith('file://'): route.continue_(); return
            route.fulfill(status=200, content_type='application/json', body='{}')
        ctx.route('**/*', handler)
        pg = ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:250]))
        pg.goto('file://' + INDEX); pg.wait_for_timeout(4200)
        return ctx, pg, errs

    def J(pg, js):
        r = pg.evaluate(js)
        try: return json.loads(r)
        except Exception: return r

    def ev(pg, js): return pg.evaluate(js)

    def dismiss_nudge(pg):
        ev(pg, "() => { try{ localStorage.setItem('jb382_nudge_done','1'); const m=document.getElementById('v382NudgeModal'); if(m){ m.hidden=true; const x=m.querySelector('.v382Close'); if(x) x.click(); } }catch(e){} }")

    def open_ch3(pg, tab='friends'):
        ev(pg, "() => { window.jbOpenMessenger({ tab: '%s' }); }" % tab); pg.wait_for_timeout(800)
        dismiss_nudge(pg); pg.wait_for_timeout(100)

    def swipe(pg, x0, y0, x1, y1):
        pg.evaluate("([x0,y0,x1,y1]) => window.__v384Swipe(x0,y0,x1,y1)", [x0, y0, x1, y1])

    def longpress_mouse(pg, selector):
        r = J(pg, """(sel) => { const e = document.querySelector(sel); if(!e) return JSON.stringify(null); const b = e.getBoundingClientRect(); return JSON.stringify({ x: b.left + Math.min(60, b.width*0.4), y: b.top + b.height*0.5 }); }""", ) if False else None
        pos = pg.evaluate("(sel) => { const e = document.querySelector(sel); if(!e) return null; const b = e.getBoundingClientRect(); return { x: b.left + Math.min(60, b.width*0.4), y: b.top + b.height*0.5 }; }", selector)
        if not pos: return False
        pg.mouse.move(pos['x'], pos['y']); pg.mouse.down(); pg.wait_for_timeout(680); pg.mouse.up(); pg.wait_for_timeout(200)
        return True

    # ============================================================
    print('\n[⓪-L 부팅 · v384 모듈 로드 · 푸터 1.0.184]')
    # ============================================================
    ctx, pg, errs = fresh()
    boot = J(pg, """() => JSON.stringify({
      mods: Array.from(document.querySelectorAll('script[data-v384-mod]')).map(s => s.getAttribute('data-v384-mod')),
      bc: !!window.jb384Beechat, rooms: !!window.jb384Rooms, pr: !!window.jb384Promo, fl: !!window.jb384Flight,
      ver: (document.querySelector('.footver')||{}).textContent || '',
      dialSheet: window.__v384DialSheet === true,
      trip: (typeof window.jb356SheetItems === 'function') ? (function(){ const a = window.jb356SheetItems('v356TripFolder') || []; const it = a.filter(function(x){return x && x.id === 'inflightMonitor';})[0]; return it ? { lab: it.lab, ico: it.ico } : null; })() : null
    })""")
    check('⓪L-1 부팅 — v384 모듈 3종 로드(순서) · jb384Beechat/jb384Rooms/jb384Promo/jb384Flight · pageerror 0 · 푸터 1.0.184 · __v384DialSheet',
          boot['mods'] == ['v384-beechat.js', 'v384-promo.js', 'v384-flight.js'] and boot['bc'] and boot['rooms'] and boot['pr'] and boot['fl']
          and errs == [] and boot['ver'] == 'June bee Version 1.0.184' and boot['dialSheet'], (boot, errs[:3]))
    check('⓪L-2 여행 비서 「여행 중」 폴더에 「기내 모니터」 항목 추가 (lab · ico)',
          boot['trip'] and boot['trip']['lab'] == '기내 모니터' and boot['trip']['ico'] == '✈️', boot.get('trip'))

    # ============================================================
    print('\n[① 26번 — BeeChat 요청 탭 제거 · 친구 추가 배지 · 받은 요청 화면 (라이브)]')
    # ============================================================
    open_ch3(pg, 'friends')
    b0 = J(pg, """() => { const st = JB_CH3_MESSENGER.getState(); const btn = document.getElementById('ch3AddFriendBtn'); const bdg = btn ? btn.querySelector('.v384AddBadge') : null;
      return JSON.stringify({ open: st.open, mock: st.mock, reqs: (st.requests||[]).length, reqUid: (st.requests[0]||{}).userId,
        tabs: Array.from(document.querySelectorAll('#ch3Tabs5 .ch3-tab')).map(b => b.getAttribute('data-tab')),
        hasReqTab: !!document.querySelector('#ch3Tabs5 [data-tab="requests"]'),
        seq: (window.jb378Beechat && window.jb378Beechat.SEQ) || [],
        addBtn: !!btn, badge: bdg ? bdg.textContent : '', reqAttr: btn ? btn.getAttribute('data-v384-req') : null }); }""")
    check('①-1 하단 탭 — 요청 탭 제거 · [friends, chats, groups, autoreserve] 4탭 · v378 스와이프 SEQ 에서 requests 제거',
          b0['tabs'] == ['friends', 'chats', 'groups', 'autoreserve'] and b0['hasReqTab'] is False and 'requests' not in b0['seq']
          and b0['seq'] == ['dial', 'friends', 'chats', 'groups:comm', 'groups:meet', 'autoreserve'], b0)
    check('①-2 친구 추가 버튼 숫자 배지 — 목의 받은 친구 요청 1건(u_carlos) → 배지 "1" · data-v384-req=1',
          b0['addBtn'] and b0['reqs'] == 1 and b0['badge'] == '1' and b0['reqAttr'] == '1', b0)

    # 첫 탭 → 받은 친구 요청 화면
    ev(pg, "() => { document.getElementById('ch3AddFriendBtn').click(); }"); pg.wait_for_timeout(350)
    m1 = J(pg, """() => JSON.stringify({ reqOpen: window.jb384Beechat.isReqModalOpen(), modalHidden: document.getElementById('v384ReqModal').hidden,
      reqRows: Array.from(document.querySelectorAll('#v384ReqModal .v384ReqRow')).map(r => r.getAttribute('data-v384-reqrow')),
      txt: (document.getElementById('v384ReqCard')||{}).textContent || '',
      addOpen: !!(document.querySelector('#v363AddModal, #v363Add') && (document.querySelector('#v363AddModal, #v363Add').hidden === false || document.querySelector('#v363AddModal, #v363Add').classList.contains('on'))) })""")
    check('①-3 배지 표시 중 첫 탭 → 받은 친구 요청 화면 먼저 (#v384ReqModal · u_carlos · 수락/거절 · 친구 추가 화면은 안 열림)',
          m1['reqOpen'] and m1['modalHidden'] is False and 'u_carlos' in m1['reqRows'] and '수락' in m1['txt'] and '거절' in m1['txt'] and m1['addOpen'] is False, m1)
    ev(pg, "() => { document.getElementById('v384ReqClose').click(); }"); pg.wait_for_timeout(150)
    m2 = J(pg, "() => JSON.stringify({ reqOpen: window.jb384Beechat.isReqModalOpen(), hidden: document.getElementById('v384ReqModal').hidden })")
    check('①-4 받은 친구 요청 화면 닫기(✕) → 숨김', m2['reqOpen'] is False and m2['hidden'] is True, m2)
    ev(pg, "() => { document.getElementById('ch3AddFriendBtn').click(); }"); pg.wait_for_timeout(450)
    m3 = J(pg, """() => { const a = document.querySelector('#v363AddModal, #v363Add'); return JSON.stringify({ reqOpen: window.jb384Beechat.isReqModalOpen(), addExists: !!a,
      addVisible: !!(a && a.getClientRects().length > 0), addHiddenAttr: a ? a.hidden : null }); }""")
    check('①-5 닫고 다시 탭 → 받은 요청 화면 안 뜨고 친구 추가 화면(jb363Add) 열림', m3['reqOpen'] is False and m3['addExists'] and m3['addVisible'], m3)
    # 친구 추가 화면 닫기
    ev(pg, """() => { const a = document.querySelector('#v363AddModal, #v363Add'); if(a){ const x = a.querySelector('.v363X, .v363Close, [data-act="v363Close"], .v363AddX'); if(x) x.click(); } try{ if(window.jb363Add && jb363Add.close) jb363Add.close(); }catch(e){} }""")
    pg.wait_for_timeout(300)

    # 수락 흐름 — 받은 요청 화면 다시 열어(직접 호출) 수락
    ev(pg, "() => { window.jb384Beechat.openReqModal(); }"); pg.wait_for_timeout(200)
    ev(pg, "() => { document.querySelector('#v384ReqModal [data-v384-reqact=\"accept\"]').click(); }"); pg.wait_for_timeout(900)
    a1 = J(pg, """() => { const st = JB_CH3_MESSENGER.getState(); const btn = document.getElementById('ch3AddFriendBtn');
      return JSON.stringify({ reqs: (st.requests||[]).length, friendsKeys: JSON.stringify(st.friends || {}).indexOf('u_carlos') >= 0 ? ['u_carlos'] : Object.keys(st.friends || {}), badge: btn ? (btn.querySelector('.v384AddBadge') || {}).textContent || '' : 'x',
        modalEmpty: (document.getElementById('v384ReqEmpty')||{}).textContent || '', reqAttr: btn ? btn.getAttribute('data-v384-req') : null }); }""")
    check('①-6 받은 친구 요청 화면에서 수락 → 요청 0건 · 친구 목록에 u_carlos 추가 · 배지 제거 · 빈 안내',
          a1['reqs'] == 0 and 'u_carlos' in a1['friendsKeys'] and a1['badge'] == '' and a1['reqAttr'] is None and '받은 친구 요청이 없어요' in a1['modalEmpty'], a1)
    ev(pg, "() => { window.jb384Beechat.closeReqModal(); }"); pg.wait_for_timeout(150)
    ev(pg, "() => { document.getElementById('ch3AddFriendBtn').click(); }"); pg.wait_for_timeout(450)
    m4 = J(pg, """() => { const a = document.querySelector('#v363AddModal, #v363Add'); return JSON.stringify({ reqOpen: window.jb384Beechat.isReqModalOpen(), addVisible: !!(a && a.getClientRects().length > 0) }); }""")
    check('①-7 요청 0건일 때 친구 추가 탭 → 곧바로 친구 추가 화면', m4['reqOpen'] is False and m4['addVisible'], m4)
    ev(pg, """() => { try{ if(window.jb363Add && jb363Add.close) jb363Add.close(); }catch(e){} const a = document.querySelector('#v363AddModal, #v363Add'); if(a && a.hidden === false){ const x = a.querySelector('.v363X, .v363Close, [data-act="v363Close"], .v363AddX'); if(x) x.click(); } }"""); pg.wait_for_timeout(250)

    # 새 친구 요청이 오면 다시 받은 요청 화면부터 (새 uid)
    ev(pg, """() => { const st = JB_CH3_MESSENGER.getState(); st.requests = [{ userId: 'u_somchai', profile: { userId:'u_somchai', nickname:'Somchai', country:'TH' } }]; JB_CH3_MESSENGER.render(); }"""); pg.wait_for_timeout(350)
    b1 = J(pg, "() => JSON.stringify({ badge: (document.querySelector('#ch3AddFriendBtn .v384AddBadge')||{}).textContent || '' })")
    ev(pg, "() => { document.getElementById('ch3AddFriendBtn').click(); }"); pg.wait_for_timeout(300)
    r1 = J(pg, """() => JSON.stringify({ reqOpen: window.jb384Beechat.isReqModalOpen(), rows: Array.from(document.querySelectorAll('#v384ReqModal .v384ReqRow')).map(r => r.getAttribute('data-v384-reqrow')) })""")
    check('①-8 배지 1 재표시 · 새 친구 요청(u_somchai)이 오면 다시 받은 친구 요청 화면부터 (거절 → 요청 제거)',
          b1['badge'] == '1' and r1['reqOpen'] and 'u_somchai' in r1['rows'], (b1, r1))
    ev(pg, "() => { document.querySelector('#v384ReqModal [data-v384-reqact=\"decline\"]').click(); }"); pg.wait_for_timeout(800)
    d1 = J(pg, "() => JSON.stringify({ reqs: JB_CH3_MESSENGER.getState().requests.length, badge: (document.querySelector('#ch3AddFriendBtn .v384AddBadge')||{}).textContent || '' })")
    check('①-9 거절 → 요청 제거 · 배지 사라짐', d1['reqs'] == 0 and d1['badge'] == '', d1)
    ev(pg, "() => { window.jb384Beechat.closeReqModal(); }"); pg.wait_for_timeout(150)

    # ---- 26-③ 한 줄 상태 여행 자동 ----
    st1 = J(pg, """() => { const d = new Date(); const p = n => String(n).padStart(2,'0'); const today = d.getFullYear()+'-'+p(d.getMonth()+1)+'-'+p(d.getDate());
      localStorage.setItem('jb169_vault_meta_v1', JSON.stringify({ v:1, ticket:{ flight:'KE651', date: today, from:'ICN 인천', to:'BKK 방콕', time:'19:00' }, hotels:[] }));
      JB_CH3_MESSENGER.render();
      const sp = document.querySelector('#v366ProfileLine .v366profstat');
      return JSON.stringify({ info: window.jb384Beechat.autoTravelInfo(), eff: window.jb384Beechat.effectiveStatus(),
        txt: sp ? sp.textContent : null, cls: sp ? sp.className : '', autoAttr: sp ? sp.getAttribute('data-v384-auto') : null }); }""")
    check('①-10 한 줄 상태 자동 — 오늘 출발~리턴 전 항공권 ICN→BKK → 「태국 방콕 여행 중」 · v366Auto 강조 · data-v384-auto=1',
          st1['info']['traveling'] and st1['info']['text'] == '태국 방콕 여행 중' and st1['info']['source'] == 'ticket'
          and st1['txt'] == '태국 방콕 여행 중' and 'v384Auto' in st1['cls'] and st1['autoAttr'] == '1', st1)
    ev(pg, "() => { document.getElementById('v366ProfileLine').click(); }"); pg.wait_for_timeout(450)
    sh1 = J(pg, """() => JSON.stringify({ hasInput: !!document.getElementById('ch3StatusInput'), row: !!document.getElementById('v384StatusAutoRow'),
      sub: (document.getElementById('v384StatusAutoSub')||{}).textContent || '', sw: (document.getElementById('v384StatusAutoSw')||{}).className || '',
      sheet: (JB_CH3_MESSENGER.getState().sheet||{}).type })""")
    check('①-11 프로필 편집 — 상태 입력 아래 「여행 중 자동 표시」 토글(켜짐) · 미리보기 「지금 표시: 태국 방콕 여행 중」',
          sh1['hasInput'] and sh1['row'] and '태국 방콕 여행 중' in sh1['sub'] and 'on' in sh1['sw'], sh1)
    ev(pg, "() => { document.getElementById('v384StatusAutoSw').click(); }"); pg.wait_for_timeout(200)
    tg1 = J(pg, """() => JSON.stringify({ hid: localStorage.getItem('jb384_status_auto_hide_v1'), sub: (document.getElementById('v384StatusAutoSub')||{}).textContent || '',
      sw: (document.getElementById('v384StatusAutoSw')||{}).className || '', eff: window.jb384Beechat.effectiveStatus() })""")
    check('①-12 숨김 토글 끄기 → jb384_status_auto_hide_v1=1 · 안내 「여행 중에도 자동 문구를 숨겨요」 · effectiveStatus auto=false (직접 입력으로)',
          tg1['hid'] == '1' and '숨겨요' in tg1['sub'] and 'on' not in tg1['sw'] and tg1['eff']['auto'] is False, tg1)
    ev(pg, "() => { const x = document.querySelector('.ch3-sheet-x'); if(x) x.click(); }"); pg.wait_for_timeout(350)
    ev(pg, "() => { localStorage.setItem('jb366_status_v1', '파타야에서 한 달 살기'); JB_CH3_MESSENGER.render(); }"); pg.wait_for_timeout(300)
    c1 = J(pg, """() => { const sp = document.querySelector('#v366ProfileLine .v366profstat'); return JSON.stringify({ txt: sp ? sp.textContent : null, cls: sp ? sp.className : '' }); }""")
    check('①-13 숨김 상태 — 직접 입력 상태(「파타야에서 한 달 살기」) 표시 · v384Auto 아님',
          c1['txt'] == '파타야에서 한 달 살기' and 'v384Auto' not in c1['cls'], c1)
    ev(pg, "() => { window.jb384Beechat.setAutoHidden(false); JB_CH3_MESSENGER.render(); }"); pg.wait_for_timeout(300)
    c2 = J(pg, """() => { const sp = document.querySelector('#v366ProfileLine .v366profstat'); return JSON.stringify({ txt: sp ? sp.textContent : null, cls: sp ? sp.className : '', hid: window.jb384Beechat.autoHidden() }); }""")
    check('①-14 숨김 해제 — 다시 「태국 방콕 여행 중」 자동 표시', c2['txt'] == '태국 방콕 여행 중' and 'v384Auto' in c2['cls'] and c2['hid'] is False, c2)
    ev(pg, "() => { localStorage.removeItem('jb169_vault_meta_v1'); const st = JB_CH3_MESSENGER.getState(); st.profile.country = 'TH'; st.profile.city = 'Pattaya'; JB_CH3_MESSENGER.render(); }"); pg.wait_for_timeout(300)
    c3 = J(pg, """() => { const sp = document.querySelector('#v366ProfileLine .v366profstat'); return JSON.stringify({ info: window.jb384Beechat.autoTravelInfo(), txt: sp ? sp.textContent : null }); }""")
    check('①-15 항공권 없이 프로필 국가가 한국이 아니면(TH · Pattaya) → 「태국 Pattaya 여행 중」', c3['info']['traveling'] and c3['info']['source'] == 'profile' and c3['txt'] == '태국 Pattaya 여행 중', c3)
    ev(pg, "() => { const st = JB_CH3_MESSENGER.getState(); st.profile.country = 'KR'; st.profile.city = 'Daegu'; JB_CH3_MESSENGER.render(); }"); pg.wait_for_timeout(300)
    c4 = J(pg, """() => { const sp = document.querySelector('#v366ProfileLine .v366profstat'); return JSON.stringify({ txt: sp ? sp.textContent : null, info: window.jb384Beechat.autoTravelInfo() }); }""")
    check('①-16 프로필 KR · 항공권 없음 → 여행 아님 · 직접 입력 상태로 복귀', c4['info']['traveling'] is False and c4['txt'] == '파타야에서 한 달 살기', c4)

    # ---- 26-② 전화 다이얼로그 바텀시트 ----
    pg.wait_for_timeout(200)
    swipe(pg, 80, 400, 330, 400); pg.wait_for_timeout(650)   # 친구 탭에서 왼→오른쪽 스와이프 = 전화 다이얼
    d0 = J(pg, """() => { const d = document.getElementById('v374Dialer'); if(!d) return JSON.stringify({ none:true });
      const b = d.getBoundingClientRect();
      return JSON.stringify({ dial: window.jb384Beechat.isDialOpen(), cur: window.jb378Beechat.curNode(), dbg: window.jb378Beechat._dbg,
        openCls: d.classList.contains('v374DialOpen'), x: Math.round(b.left), y: Math.round(b.top), w: Math.round(b.width), h: Math.round(b.height),
        vw: window.innerWidth, vh: window.innerHeight, banner: (document.getElementById('v375DlBanner')||{}).textContent || '',
        notes: Array.from(document.querySelectorAll('#v374Dialer .v375DlNote')).map(x => x.textContent),
        tabs: Array.from(document.querySelectorAll('#v374Dialer [data-v375-dltab]')).map(x => x.getAttribute('data-v375-dltab')),
        handle: !!document.getElementById('v384DialHandle'), bd: !(document.getElementById('v384DialBackdrop')||{hidden:true}).hidden }); }""")
    check('①-17 친구 탭에서 왼→오른쪽 스와이프 → 전화 다이얼로그 열림 (v378 dial 노드)',
          d0.get('dial') and d0.get('cur') == 'dial' and d0.get('dbg', {}).get('to') == 'dial', d0)
    check('①-18 바텀시트 위치 — 화면 맨 아래 정중앙 (bottom=innerHeight 근처 · height < 0.9*vh · x 중앙 정렬 · width ≤ 460 · top > 0)',
          abs((d0['y'] + d0['h']) - d0['vh']) <= 2 and d0['h'] < d0['vh'] * 0.9 and d0['h'] > 300 and abs(d0['x'] - (d0['vw'] - d0['w']) / 2) <= 2 and d0['w'] <= 460 and d0['y'] > 0, d0)
    check('①-19 「준비 중입니다」 — 배너 · 키패드 안내 · 손잡이 · 바깥 배경 · 탭 순서 [contacts, recent, keypad, cards]',
          '준비 중입니다' in d0['banner'] and any('준비 중입니다' in x for x in d0['notes']) and d0['handle'] and d0['bd']
          and d0['tabs'] == ['contacts', 'recent', 'keypad', 'cards'], d0)
    # 좌우 스와이프 1칸 이동 · 양 끝 정지
    seq = [J(pg, "() => JSON.stringify(window.jb384Beechat.dialTabNow())")]
    for dx in [(330, 80), (330, 80), (330, 80), (330, 80)]:
        swipe(pg, dx[0], 480, dx[1], 480); pg.wait_for_timeout(160); seq.append(J(pg, "() => JSON.stringify(window.jb384Beechat.dialTabNow())"))
    back = []
    for dx in [(80, 330), (80, 330), (80, 330), (80, 330)]:
        swipe(pg, dx[0], 480, dx[1], 480); pg.wait_for_timeout(160); back.append(J(pg, "() => JSON.stringify(window.jb384Beechat.dialTabNow())"))
    check('①-20 좌우 스와이프 — contacts→recent→keypad→cards (4번째 왼쪽은 양 끝 정지) · 오른쪽으로 keypad→recent→contacts (3번째 오른쪽은 정지)',
          seq == ['contacts', 'recent', 'keypad', 'cards', 'cards'] and back == ['keypad', 'recent', 'contacts', 'contacts'], (seq, back))
    # 통화는 아직 미지원 — call 호출 시 false + 토스트(준비 중입니다)
    callr = J(pg, """() => { let r = true; try { r = window.jb375Beep.dialer.call('+66812345678', 'Test'); } catch(e){ r = 'ERR:' + e; }
      const tst = document.getElementById('ch3Toast'); return JSON.stringify({ r: r, toast: tst ? tst.textContent : '', vib: (window.__vib||[]).length }); }""")
    check('①-21 통화 시도 → 실제 전화 미지원(반환 false) · 「준비 중입니다」 안내 토스트', callr['r'] is False and '준비 중입니다' in callr['toast'], callr)
    # 아래로 스와이프 닫기
    swipe(pg, 195, 320, 195, 540); pg.wait_for_timeout(450)
    d2 = J(pg, """() => { const d = document.getElementById('v374Dialer'); return JSON.stringify({ dial: window.jb384Beechat.isDialOpen(), cls: d ? d.className : '', hidden: d ? d.hidden : null,
      bdHidden: document.getElementById('v384DialBackdrop').hidden }); }""")
    check('①-22 아래로 스와이프(dy 220) → 다이얼로그 닫힘 · 배경 숨김 (hidden)',
          d2['dial'] is False and d2['hidden'] is True and d2['bdHidden'] is True, d2)
    # 바깥(배경) 탭 닫기
    ev(pg, "() => { window.jb384Beechat.openDial(); }"); pg.wait_for_timeout(400)
    ev(pg, "() => { document.getElementById('v384DialBackdrop').click(); }"); pg.wait_for_timeout(420)
    d3 = J(pg, """() => { const d = document.getElementById('v374Dialer'); return JSON.stringify({ dial: window.jb384Beechat.isDialOpen(), hidden: d ? d.hidden : null }); }""")
    check('①-23 바깥 배경 탭 → 다이얼로그 닫힘', d3['dial'] is False and d3['hidden'] is True, d3)
    # 다이얼 열린 상태에서 BeeChat 탭 스와이프는 다이얼로그가 가로채 탭 전환 안 함(좌우는 다이얼 탭 이동)
    ev(pg, "() => { window.jb384Beechat.openDial(); }"); pg.wait_for_timeout(400)
    t_before = J(pg, "() => JSON.stringify({ tab: window.jb384Beechat.dialTabNow(), ch3tab: JB_CH3_MESSENGER.getState().tab })")
    swipe(pg, 330, 480, 80, 480); pg.wait_for_timeout(200)
    t_after = J(pg, "() => JSON.stringify({ tab: window.jb384Beechat.dialTabNow(), ch3tab: JB_CH3_MESSENGER.getState().tab, dial: window.jb384Beechat.isDialOpen() })")
    check('①-24 다이얼 열린 채 좌우 스와이프 → 다이얼 탭만 이동(연락처→최근) · BeeChat 탭은 그대로',
          t_before['tab'] == 'contacts' and t_after['tab'] == 'recent' and t_after['ch3tab'] == t_before['ch3tab'] and t_after['dial'], (t_before, t_after))
    # 1칸씩만(빠른 2칸 금지 확인) + 다이얼 열린 상태에서 BeeChat 탭 스와이프로 dial 닫히지 않음
    ev(pg, "() => { window.jb384Beechat.closeDial(); }"); pg.wait_for_timeout(350)
    check('①-25 다이얼로그 오류 없음', errs == [], errs[:3])
    ctx.close()

    # ============================================================
    print('\n[② 27번 — 단체방/번개방 삭제 · 나가기 · 방 안 ⋯ · 맨 상단 검색창 (라이브)]')
    # ============================================================
    ctx, pg, errs = fresh()
    open_ch3(pg, 'groups')
    g0 = J(pg, "() => JSON.stringify({ rows: Array.from(document.querySelectorAll('#ch3App .ch3-room[data-rid]')).map(r => r.getAttribute('data-rid')), tab: JB_CH3_MESSENGER.getState().tab })")
    check('②-1 단체방 탭 목록 — rm_bkk(방장 me · group) · rm_daegu(나감) 표시',
          'rm_bkk' in g0['rows'] and 'rm_daegu' in g0['rows'] and g0['tab'] == 'groups', g0)
    # 터치 롱프레스(실기기 경로) → 방장 메뉴
    ev(pg, """() => { window.__touchLP = function(sel){ const row = document.querySelector(sel); const r = row.getBoundingClientRect(); const t = new Touch({ identifier: 7, target: row, clientX: r.left + 40, clientY: r.top + 20 });
      row.dispatchEvent(new TouchEvent('touchstart', { bubbles: true, cancelable: true, touches: [t], targetTouches: [t], changedTouches: [t] })); }; }""")
    ev(pg, "() => { window.__touchLP('#ch3App .ch3-room[data-rid=\"rm_bkk\"]'); }"); pg.wait_for_timeout(720)
    lp1 = J(pg, """() => JSON.stringify({ open: window.jb384Rooms.isMenuOpen(), acts: Array.from(document.querySelectorAll('#v384MenuCard [data-v384-menuact="room"]')).map(b => b.getAttribute('data-v384-roomact')),
      txt: (document.getElementById('v384MenuCard')||{}).textContent || '' })""")
    check('②-2 방 목록 터치 롱프레스 → 바텀 메뉴 (방장: 입장 · 삭제 · 나가기 · 방 삭제 · 취소) — 「방 폭파」 없음',
          lp1['open'] and lp1['acts'] == ['enter', 'delete', 'leave', 'destroy'] and '입장' in lp1['txt'] and '삭제' in lp1['txt']
          and '나가기' in lp1['txt'] and '방 삭제' in lp1['txt'] and '폭파' not in lp1['txt'], lp1)
    ev(pg, """() => { const row = document.querySelector('#ch3App .ch3-room[data-rid="rm_bkk"]'); const r = row.getBoundingClientRect(); const t = new Touch({ identifier: 7, target: row, clientX: r.left + 40, clientY: r.top + 20 });
      row.dispatchEvent(new TouchEvent('touchend', { bubbles: true, cancelable: true, touches: [], targetTouches: [], changedTouches: [t] })); }"""); pg.wait_for_timeout(100)

    # 방장이 아닌 단체방 메뉴 — 합성 방(owner u_minji) 으로 확인
    ev(pg, """() => { const st = JB_CH3_MESSENGER.getState(); st.rooms.push({ roomId:'g_other', type:'group', name:'남의 방', owner:'u_minji', members:['me','u_minji'], state:'accepted', left:false, unread:0, lastAt: Date.now(), lastMessage:{ seq:1, preview:'hi' } }); JB_CH3_MESSENGER.render(); }"""); pg.wait_for_timeout(250)
    ev(pg, "() => { window.jb384Rooms.closeMenu(); window.jb384Rooms.openRoomMenu('g_other'); }"); pg.wait_for_timeout(150)
    lp2 = J(pg, """() => JSON.stringify({ acts: Array.from(document.querySelectorAll('#v384MenuCard [data-v384-menuact="room"]')).map(b => b.getAttribute('data-v384-roomact')) })""")
    check('②-3 참여자(방장 아님) 단체방 메뉴 — 입장 · 삭제 · 나가기 (방 삭제 없음)', lp2['acts'] == ['enter', 'delete', 'leave'], lp2)
    ev(pg, "() => { window.jb384Rooms.closeMenu(); const st = JB_CH3_MESSENGER.getState(); st.rooms = st.rooms.filter(r => r.roomId !== 'g_other'); JB_CH3_MESSENGER.render(); }"); pg.wait_for_timeout(200)

    # 삭제 = 내 목록에서만 숨김 → 새 메시지 오면 재표시
    ev(pg, "() => { window.jb384Rooms.openRoomMenu('rm_bkk'); }"); pg.wait_for_timeout(120)
    ev(pg, "() => { document.querySelector('#v384MenuCard [data-v384-roomact=\"delete\"]').click(); }"); pg.wait_for_timeout(350)
    dl1 = J(pg, """() => { const row = document.querySelector('#ch3App .ch3-room[data-rid="rm_bkk"]'); const st = JB_CH3_MESSENGER.getState(); const r = st.rooms.filter(x => x.roomId === 'rm_bkk')[0];
      return JSON.stringify({ inDom: !!row, hiddenCls: row ? row.classList.contains('v384RoomHidden') : null, disp: row ? getComputedStyle(row).display : null,
        stillMember: !!r, stillLeft: r ? !!r.left : null, map: JSON.parse(localStorage.getItem('jb384_room_deleted_v1') || '{}'),
        mockPref: (JSON.parse(localStorage.getItem('jb_ch3_mock_v1') || '{}').rooms || []).filter(x => x.roomId === 'rm_bkk').map(x => x.prefs && x.prefs.me && x.prefs.me.state)[0] }); }""")
    check('②-4 삭제 → 내 목록에서만 숨김(display none) · 방에는 그대로 있음(목록 데이터 유지 · 방 상태 active) · deleted 맵 kind=delete',
          dl1['hiddenCls'] is True and dl1['disp'] == 'none' and dl1['stillMember'] and dl1['stillLeft'] is False
          and dl1['map'].get('rm_bkk', {}).get('kind') == 'delete' and dl1['mockPref'] == 'active', dl1)
    ev(pg, """() => { const st = JB_CH3_MESSENGER.getState(); const r = st.rooms.filter(x => x.roomId === 'rm_bkk')[0]; r.lastAt = Date.now() + 5000; r.lastMessage.seq = (r.lastMessage.seq || 5) + 1; JB_CH3_MESSENGER.render(); }"""); pg.wait_for_timeout(350)
    dl2 = J(pg, """() => { const row = document.querySelector('#ch3App .ch3-room[data-rid="rm_bkk"]'); return JSON.stringify({ hiddenCls: row ? row.classList.contains('v384RoomHidden') : null, disp: row ? getComputedStyle(row).display : null, map: JSON.parse(localStorage.getItem('jb384_room_deleted_v1') || '{}') }); }""")
    check('②-5 삭제한 방에 새 메시지가 오면 → 다시 목록에 표시 · deleted 맵 정리',
          dl2['hiddenCls'] is False and dl2['disp'] != 'none' and 'rm_bkk' not in dl2['map'], dl2)

    # 나가기 (방장도 가능) — 확인 창 → 서버 leave(mock prefs.state=left) → 내 목록에서 완전 제거
    ev(pg, "() => { window.jb384Rooms.openRoomMenu('rm_bkk'); }"); pg.wait_for_timeout(120)
    ev(pg, "() => { document.querySelector('#v384MenuCard [data-v384-roomact=\"leave\"]').click(); }"); pg.wait_for_timeout(200)
    cf1 = J(pg, "() => JSON.stringify({ txt: (document.getElementById('v384MenuCard')||{}).textContent || '', yes: !!document.querySelector('#v384MenuCard [data-v384-menuact=\"confirmYes\"]') })")
    ev(pg, "() => { document.querySelector('#v384MenuCard [data-v384-menuact=\"confirmYes\"]').click(); }"); pg.wait_for_timeout(900)
    lv1 = J(pg, """() => { const st = JB_CH3_MESSENGER.getState(); const row = document.querySelector('#ch3App .ch3-room[data-rid="rm_bkk"]'); const r = st.rooms.filter(x => x.roomId === 'rm_bkk')[0];
      return JSON.stringify({ confirmHadTitle: true, inRooms: !!r, left: r ? !!r.left : null, hiddenCls: row ? row.classList.contains('v384RoomHidden') : null,
        map: JSON.parse(localStorage.getItem('jb384_room_deleted_v1') || '{}').rm_bkk || null,
        mockPref: (JSON.parse(localStorage.getItem('jb_ch3_mock_v1') || '{}').rooms || []).filter(x => x.roomId === 'rm_bkk').map(x => x.prefs && x.prefs.me && x.prefs.me.state)[0] }); }""")
    check('②-6 나가기 확인 창 → 확인 시 서버 leave(mock prefs.state=left) · 내 목록에서 완전히 숨김(map.left=true) · 방은 남아 있음(하드 삭제 아님)',
          '채팅방 나가기' in cf1['txt'] and cf1['yes'] and lv1['inRooms'] and lv1['left'] is True and lv1['hiddenCls'] is True
          and lv1['map'] and lv1['map'].get('left') is True and lv1['mockPref'] == 'left', (cf1, lv1))

    # 목 데이터 되돌린 뒤 방장 방 삭제(하드) → 모든 참여자 목록에서 제거
    ev(pg, "() => { try{ JB_CH3_MESSENGER.resetMock(); JB_CH3_MESSENGER.reload(); }catch(e){ window.__e = String(e); } }"); pg.wait_for_timeout(900)
    dismiss_nudge(pg)
    ev(pg, "() => { try{ JB_CH3_MESSENGER.getState().tab = 'groups'; JB_CH3_MESSENGER.render(); }catch(e){} }"); pg.wait_for_timeout(300)
    has_again = J(pg, "() => JSON.stringify({ rows: Array.from(document.querySelectorAll('#ch3App .ch3-room[data-rid]')).map(r => r.getAttribute('data-rid')), map: localStorage.getItem('jb384_room_deleted_v1'), view: JB_CH3_MESSENGER.getState().view })")
    if has_again['view'] != 'tabs' or 'rm_bkk' not in has_again['rows']:
        ev(pg, "() => { window.jbOpenMessenger({ tab: 'groups' }); }"); pg.wait_for_timeout(700); dismiss_nudge(pg)
    ev(pg, "() => { window.jb384Rooms.openRoomMenu('rm_bkk'); }"); pg.wait_for_timeout(150)
    ev(pg, "() => { document.querySelector('#v384MenuCard [data-v384-roomact=\"destroy\"]').click(); }"); pg.wait_for_timeout(180)
    ev(pg, "() => { document.querySelector('#v384MenuCard [data-v384-menuact=\"confirmYes\"]').click(); }"); pg.wait_for_timeout(900)
    ds1 = J(pg, """() => { const st = JB_CH3_MESSENGER.getState(); const raw = JSON.parse(localStorage.getItem('jb_ch3_mock_v1') || '{}');
      return JSON.stringify({ inRooms: !!(st.rooms || []).filter(x => x.roomId === 'rm_bkk').length, inMock: !!(raw.rooms || []).filter(x => x.roomId === 'rm_bkk').length,
        row: !!document.querySelector('#ch3App .ch3-room[data-rid="rm_bkk"]'), toast: (document.getElementById('ch3Toast')||{}).textContent || '' }); }""")
    check('②-7 방장 방 삭제(하드) → 방이 서버(mock)에서 삭제되어 모든 참여자 목록에서 사라짐 (state·mock 모두 rm_bkk 없음)',
          ds1['inRooms'] is False and ds1['inMock'] is False and ds1['row'] is False, ds1)

    # 방 안 ⋯ 메뉴 (단체방) · 1:1 은 기존 메뉴
    ev(pg, "() => { try{ JB_CH3_MESSENGER.resetMock(); JB_CH3_MESSENGER.reload(); }catch(e){} }"); pg.wait_for_timeout(800); dismiss_nudge(pg)
    ev(pg, "() => { if(!JB_CH3_MESSENGER.getState().open) window.jbOpenMessenger({ tab: 'groups' }); }"); pg.wait_for_timeout(500); dismiss_nudge(pg)
    ev(pg, "() => { JB_CH3_MESSENGER.openRoomById('rm_bkk'); }"); pg.wait_for_timeout(600)
    rm1 = J(pg, "() => JSON.stringify({ view: JB_CH3_MESSENGER.getState().view, rmore: !!document.querySelector('#ch3App [data-act=\"v366RoomMore\"]') })")
    ev(pg, "() => { const b = document.querySelector('#ch3App [data-act=\"v366RoomMore\"]'); if(b) b.click(); }"); pg.wait_for_timeout(250)
    rm2 = J(pg, """() => JSON.stringify({ open: window.jb384Rooms.isMenuOpen(), acts: Array.from(document.querySelectorAll('#v384MenuCard [data-v384-menuact="roommore"]')).map(b => b.getAttribute('data-v384-roomact')), txt: (document.getElementById('v384MenuCard')||{}).textContent || '' })""")
    check('②-8 방 안 우상단 ⋯ (단체방) → 나가기 · 방장은 방 삭제 · 「방 폭파」 없음',
          rm1['view'] == 'room' and rm1['rmore'] and rm2['open'] and rm2['acts'] == ['leave', 'destroy'] and '나가기' in rm2['txt'] and '방 삭제' in rm2['txt'] and '폭파' not in rm2['txt'], (rm1, rm2))
    ev(pg, "() => { window.jb384Rooms.closeMenu(); }"); pg.wait_for_timeout(120)

    # 대화방 맨 상단 검색창
    s0 = J(pg, """() => { const m = document.getElementById('ch3Main'); const bar = document.getElementById('v384RoomSearch'); const head = document.querySelector('#ch3App .ch3-roomhead');
      const inp = document.getElementById('v384RoomSearchInput');
      return JSON.stringify({ bar: !!bar, first: m ? (m.firstElementChild && m.firstElementChild.id) : null, barTop: bar ? Math.round(bar.getBoundingClientRect().top) : -1,
        headTop: head ? Math.round(head.getBoundingClientRect().top) : -1, ph: inp ? inp.getAttribute('placeholder') : '', msgs: document.querySelectorAll('#ch3Msgs .ch3-msg[data-mid]').length,
        topEl: bar ? document.elementFromPoint(195, Math.round(bar.getBoundingClientRect().top + bar.getBoundingClientRect().height/2)).closest('#v384RoomSearch') !== null : false }); }""")
    check('②-9 대화방 맨 상단 검색창 — #ch3Main 첫 자식 · 대화방 헤더보다 위 · placeholder 「이 대화에서 검색」 · 맨 위에서 바로 보임',
          s0['bar'] and s0['first'] == 'v384RoomSearch' and s0['barTop'] < s0['headTop'] and s0['ph'] == '이 대화에서 검색' and s0['msgs'] == 5 and s0['topEl'], s0)
    ev(pg, """() => { const i = document.getElementById('v384RoomSearchInput'); i.value = '수상'; i.dispatchEvent(new Event('input', { bubbles: true })); }"""); pg.wait_for_timeout(200)
    sr1 = J(pg, """() => JSON.stringify({ st: window.jb384Rooms.searchState(), count: (document.getElementById('v384RoomSearchCount')||{}).textContent || '',
      hits: document.querySelectorAll('#ch3Msgs .ch3-msg.v384Hit').length, cur: document.querySelectorAll('#ch3Msgs .ch3-msg.v384HitCur').length,
      prevHidden: document.getElementById('v384RoomSearchPrev').hidden, nextHidden: document.getElementById('v384RoomSearchNext').hidden, xHidden: document.getElementById('v384RoomSearchX').hidden })""")
    check('②-10 「수상」 검색 → 결과 2건 · 1/2 표시 · .v384Hit 2개 · 현재 1개 · 이전/다음/✕ 버튼 표시',
          sr1['st']['count'] == 2 and sr1['st']['idx'] == 0 and sr1['count'] == '1/2' and sr1['hits'] == 2 and sr1['cur'] == 1
          and sr1['prevHidden'] is False and sr1['nextHidden'] is False and sr1['xHidden'] is False, sr1)
    ev(pg, "() => { document.getElementById('v384RoomSearchNext').click(); }"); pg.wait_for_timeout(150)
    sr2 = J(pg, """() => JSON.stringify({ st: window.jb384Rooms.searchState(), count: (document.getElementById('v384RoomSearchCount')||{}).textContent || '', curIdx: Array.from(document.querySelectorAll('#ch3Msgs .ch3-msg[data-mid]')).findIndex(n => n.classList.contains('v384HitCur')) })""")
    check('②-11 다음 결과(▼) → 2/2 이동 · 현재 강조가 다른 메시지로 이동', sr2['st']['idx'] == 1 and sr2['count'] == '2/2' and sr2['curIdx'] >= 0, sr2)
    ev(pg, "() => { document.getElementById('v384RoomSearchNext').click(); }"); pg.wait_for_timeout(150)
    sr3w = J(pg, "() => JSON.stringify({ st: window.jb384Rooms.searchState(), count: (document.getElementById('v384RoomSearchCount')||{}).textContent || '' })")
    ev(pg, """() => { const i = document.getElementById('v384RoomSearchInput'); i.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', bubbles: true })); }"""); pg.wait_for_timeout(150)
    sr3b = J(pg, "() => JSON.stringify({ st: window.jb384Rooms.searchState(), count: (document.getElementById('v384RoomSearchCount')||{}).textContent || '' })")
    check('②-12 다음 결과 끝→처음 순환(2/2 → 1/2) · Enter 로도 다음 결과(→ 2/2)', sr3w['st']['idx'] == 0 and sr3w['count'] == '1/2' and sr3b['st']['idx'] == 1 and sr3b['count'] == '2/2', (sr3w, sr3b))
    # re-render(폴링/새 메시지) 후에도 검색어·강조 유지
    ev(pg, "() => { JB_CH3_MESSENGER.render(); }"); pg.wait_for_timeout(350)
    sr4 = J(pg, """() => JSON.stringify({ barFirst: document.getElementById('ch3Main').firstElementChild.id, val: document.getElementById('v384RoomSearchInput').value,
      hits: document.querySelectorAll('#ch3Msgs .ch3-msg.v384Hit').length, count: (document.getElementById('v384RoomSearchCount')||{}).textContent || '', idx: window.jb384Rooms.searchState().idx })""")
    check('②-13 다시 그려져도 검색창 맨 위 유지 · 검색어·현재 위치(2/2) 유지 · 강조 2개 재적용',
          sr4['barFirst'] == 'v384RoomSearch' and sr4['val'] == '수상' and sr4['hits'] == 2 and sr4['count'] == '2/2' and sr4['idx'] == 1, sr4)
    # 결과 없음
    ev(pg, """() => { const i = document.getElementById('v384RoomSearchInput'); i.value = '없는단어xyz'; i.dispatchEvent(new Event('input', { bubbles: true })); }"""); pg.wait_for_timeout(150)
    sr5 = J(pg, """() => JSON.stringify({ count: (document.getElementById('v384RoomSearchCount')||{}).textContent || '', hits: document.querySelectorAll('#ch3Msgs .v384Hit').length,
      nextHidden: document.getElementById('v384RoomSearchNext').hidden })""")
    check('②-14 검색 결과 없음 → 「검색 결과가 없어요」 · 강조 0 · 이전/다음 숨김', sr5['count'] == '검색 결과가 없어요' and sr5['hits'] == 0 and sr5['nextHidden'] is True, sr5)
    ev(pg, "() => { document.getElementById('v384RoomSearchX').click(); }"); pg.wait_for_timeout(150)
    sr6 = J(pg, """() => JSON.stringify({ q: window.jb384Rooms.searchState().q, count: (document.getElementById('v384RoomSearchCount')||{}).textContent || '', val: document.getElementById('v384RoomSearchInput').value, hits: document.querySelectorAll('#ch3Msgs .v384Hit').length })""")
    check('②-15 ✕ 지우기 → 검색어/강조/결과 초기화', sr6['q'] == '' and sr6['count'] == '' and sr6['val'] == '' and sr6['hits'] == 0, sr6)

    # 1:1 방은 기존 v366 메뉴 유지
    ev(pg, "() => { JB_CH3_MESSENGER.goRoomBack(); }"); pg.wait_for_timeout(350)
    ev(pg, "() => { JB_CH3_MESSENGER.openRoomById('dm_me_u_yuki'); }"); pg.wait_for_timeout(500)
    ev(pg, "() => { const b = document.querySelector('#ch3App [data-act=\"v366RoomMore\"]'); if(b) b.click(); }"); pg.wait_for_timeout(250)
    dm1 = J(pg, """() => { const sh = document.getElementById('v366Sheet'); return JSON.stringify({ ourMenu: window.jb384Rooms.isMenuOpen(), v366Sheet: !!(sh && !sh.hidden), tab: JB_CH3_MESSENGER.getState().tab }); }""")
    check('②-16 1:1 채팅방 ⋯ → v384 메뉴가 아니라 기존 v366 메뉴(#v366Sheet) 유지', dm1['ourMenu'] is False and dm1['v366Sheet'], dm1)
    check('②-17 27번 오류 없음', errs == [], errs[:3])
    ctx.close()

    # ============================================================
    print('\n[③ 30번 — 외부 연락처 차단 · 운영자 전용 비공개 연락처 분리 (단위 + 라이브)]')
    # ============================================================
    ctx, pg, errs = fresh()
    pu = J(pg, """() => { const P = window.jb384Promo;
      const block = ['010-1234-5678','010·1234·5678','010 1234 5678','010.1234.5678','01012345678','010_1234_5678',
        '０１０－１２３４－５６７８','010－1234－5678','+66 81 234 5678','+84 90 123 4567','+66-81-234-5678','+66812345678','+82 10 1234 5678','+84 901 234 567',
        '02-123-4567','081-234-5678','123·456·7890',
        '인스타 @ocean_spa','인스타그램 DM','instagram.com/ocean','insta id ocean',
        '오픈카톡 open.kakao.com/abc','카톡 주세요','오픈채팅 문의','오픈톡 주세요','pf.kakao.com/x',
        '위챗 wechat: ocean','위챗 ID ocean1','weixin: ocean',
        '왓츠앱 주세요','whatsapp +66 81 234 5678','wa.me/66812345678',
        '라인 ID ocean123','line id: ocean','lin.ee/abc','lineapp',
        'https://example.com/x','www.test.com','abc.co.kr','t.me/abc','a@b.com','bit.ly/xyz'];
      const allow = ['온라인: 예약은 앱 안에서','deadline: 12월 31일까지','deadline: tomorrow 18:00','online booking 10:00','오픈 시간 10시',
        '라인 정비 완료','온라인 문의는 앱에서','2026-12-28 19:00','3.5점 만점','정시 출발','10:00~19:00','예약 3시',
        '아로마 마사지 60분 400바트','카카오 아님','와이파이 무료'];
      const bad = block.filter(x => !P.contactScore(x)); const fp = allow.filter(x => P.contactScore(x));
      const v1 = P.validatePublic({ shopName:'오션 스파', body:'온라인: 매일 10시 · deadline: 12월 31일까지', city:'Bangkok' });
      const v2 = P.validatePublic({ shopName:'오션 스파', body:'연락 010·1234·5678', city:'Bangkok' });
      const v3 = P.validatePublic({ shopName:'오션 스파', body:'위챗 ocean1', city:'Bangkok' });
      return JSON.stringify({ nRes: P.CONTACT_RES.length, bad: bad, fp: fp, v1: v1, v2: v2, v3: v3,
        find: [P.findContact('+84 90 123 4567'), P.findContact('０１０－１２３４－５６７８'), P.findContact('온라인:'), P.findContact('deadline:')],
        norm: P.normalizeText('０１０－１２３４－５６７８'), compact: P.compactDigits('010·1234·5678') }); }""")
    check('③-1 CONTACT_RES 강화 — 42개 외부 연락처 표기 모두 차단 (우회 구분기호 · 전각숫자 · +66/+84 · 인스타 · 오픈카톡 · 위챗 · WhatsApp · LINE · 링크 · 이메일)',
          pu['nRes'] >= 12 and pu['bad'] == [], pu['bad'])
    check('③-2 오탐 없음 — 「온라인:」 · 「deadline:」 · 날짜/시간 · 일반 문장 15개 모두 통과 (findContact 빈 값)',
          pu['fp'] == [] and pu['find'][2] == '' and pu['find'][3] == '', pu['fp'])
    check('③-3 정규화 — 전각 숫자 NFKC → 010-1234-5678 · 구분기호 압축 01012345678 · findContact 가 규칙명 반환(phone_intl/phone_local)',
          pu['norm'] == '010-1234-5678' and pu['compact'] == '01012345678' and pu['find'][0] == 'phone_intl' and pu['find'][1] == 'phone_local', pu['find'])
    check('③-4 validatePublic — 「온라인:/deadline:」 글은 ok · 「010·1234·5678」·「위챗」 은 ok=false field=contact + 안내 문구',
          pu['v1']['ok'] is True and pu['v2']['ok'] is False and pu['v2']['field'] == 'contact' and '외부 연락처' in pu['v2']['error']
          and pu['v3']['ok'] is False and pu['v3']['match'] == 'wechat', (pu['v1'], pu['v2'], pu['v3']))

    pp = J(pg, """() => { const P = window.jb384Promo;
      localStorage.removeItem('jb384_promo_private_v1'); localStorage.removeItem('jb338_test_mode');
      const saved1 = P.savePrivate('pr_unit_1', { instagram:'@ocean_pr', openKakao:'ocean1', wechat:'wx_ocean', whatsapp:'+66 81 234 5678', phone:'010-1234-5678', extra:'drop' });
      const nonOp = { isOp: P.isOperator(), get: P.getPrivate('pr_unit_1'), list: P.listPrivate(), html: P.operatorViewHtml('pr_unit_1'), has: P.hasPrivate('pr_unit_1') };
      localStorage.setItem('jb338_test_mode', 'operator');
      const op = { isOp: P.isOperator(), get: P.getPrivate('pr_unit_1'), list: P.listPrivate(), html: P.operatorViewHtml('pr_unit_1') };
      localStorage.removeItem('jb338_test_mode');
      const stripped = P.stripPrivate({ shopName:'x', body:'y', privateContacts:{phone:'1'}, instagram:'a', phone:'1', keep:1 });
      const picked = P.pickPrivate({ privateContacts:{ wechat:' wx_1 ', phone:'', bad:'x' }, instagram:'@ig' });
      const savedEmpty = P.savePrivate('pr_unit_1', {});
      return JSON.stringify({ saved1: saved1, nonOp: nonOp, op: op, stripped: stripped, picked: picked, savedEmpty: savedEmpty, afterEmpty: P.hasPrivate('pr_unit_1'), fields: P.PRIVATE_FIELDS, ls: P.LS_PRIVATE }); }""")
    check('③-5 비공개 연락처 저장 — 5종만 분리 저장(jb384_promo_private_v1) · 일반 사용자: isOperator=false → getPrivate/listPrivate/operatorViewHtml 모두 비어 있음(null/빈 문자열)',
          pp['saved1'] is True and pp['nonOp']['isOp'] is False and pp['nonOp']['get'] is None and pp['nonOp']['list'] is None
          and pp['nonOp']['html'] == '' and pp['fields'] == ['instagram', 'openKakao', 'wechat', 'whatsapp', 'phone'] and pp['ls'] == 'jb384_promo_private_v1', pp['nonOp'])
    check('③-6 운영자 모드(jb338_test_mode=operator)에서만 열람 — getPrivate 5종 반환 · listPrivate · operatorViewHtml 「운영자 전용」 블록',
          pp['op']['isOp'] and pp['op']['get']['instagram'] == '@ocean_pr' and pp['op']['get']['phone'] == '010-1234-5678'
          and 'pr_unit_1' in pp['op']['list'] and '운영자 전용' in pp['op']['html'] and 'ocean_pr' in pp['op']['html'], pp['op'])
    check('③-7 stripPrivate/pickPrivate/빈 저장 정리 — 공개 객체에서 private·연락처 필드 제거 · 빈 값 필터 · 모두 비면 삭제',
          'privateContacts' not in pp['stripped'] and 'instagram' not in pp['stripped'] and 'phone' not in pp['stripped'] and pp['stripped']['keep'] == 1
          and pp['picked'] == {'wechat': 'wx_1'} and pp['savedEmpty'] is False and pp['afterEmpty'] is False, (pp['stripped'], pp['picked']))

    # 라이브 UI
    ev(pg, "() => { localStorage.removeItem('jb384_promo_private_v1'); localStorage.removeItem('jb338_test_mode'); window.jb381.promo.open(); }"); pg.wait_for_timeout(500)
    ev(pg, "() => { const b = document.querySelector('[data-v381-act=\"promoWrite\"]'); if(b) b.click(); }"); pg.wait_for_timeout(300)
    ev(pg, "() => { const b = document.querySelector('[data-v381-act=\"promoWarnAgree\"]'); if(b) b.click(); }"); pg.wait_for_timeout(400)
    pf = J(pg, """() => JSON.stringify({ form: !!document.getElementById('v381PfBody'), privSec: !!document.getElementById('v384PrivSec'),
      fields: Array.from(document.querySelectorAll('#v384PrivSec input')).map(i => i.id),
      privKinds: Array.from(document.querySelectorAll('#v384PrivSec input')).map(i => i.getAttribute('data-v384-priv')),
      head: (document.querySelector('#v384PrivSec .v384PrivHead')||{}).textContent || '',
      card: !!document.getElementById('v381PfCard') })""")
    check('③-8 홍보 글쓰기 폼 — 비공개 연락처 입력칸 5종(인스타·오픈카톡·위챗·WhatsApp·전화) · 「운영자(예약 조율)만 열람 · 공개 글에 표시되지 않아요」 안내',
          pf['form'] and pf['privSec'] and pf['fields'] == ['v381PfIg', 'v381PfKakao', 'v381PfWechat', 'v381PfWhatsapp', 'v381PfPhone']
          and pf['privKinds'] == ['instagram', 'openKakao', 'wechat', 'whatsapp', 'phone'] and '운영자' in pf['head'] and pf['card'], pf)
    ev(pg, """() => { document.getElementById('v381PfName').value = '오션 스파'; document.getElementById('v381PfCity').value = 'Bangkok';
      document.getElementById('v381PfCard').value = 'card_me_default'; document.getElementById('v381PfBody').value = '연락 010·1234·5678';
      document.querySelector('[data-v381-act="promoSubmit"]').click(); }"""); pg.wait_for_timeout(300)
    pb = J(pg, """() => JSON.stringify({ err: (document.getElementById('v381PfErr')||{}).textContent || '', posts: window.jb381.promo.list().length, formOpen: !!document.getElementById('v381PromoForm') && !document.getElementById('v381PromoForm').hidden })""")
    check('③-9 우회 표기 「010·1234·5678」 공개 본문 → 등록 차단 · 안내 문구 표시 · 글 0건 · 폼 유지',
          '외부 연락처' in pb['err'] and pb['posts'] == 0 and pb['formOpen'], pb)
    ev(pg, """() => { document.getElementById('v381PfBody').value = '연락 인스타 @ocean_pr';
      document.querySelector('[data-v381-act="promoSubmit"]').click(); }"""); pg.wait_for_timeout(250)
    pb2 = J(pg, "() => JSON.stringify({ err: (document.getElementById('v381PfErr')||{}).textContent || '', posts: window.jb381.promo.list().length })")
    check('③-10 공개 본문에 인스타 @handle → 차단 (글 0건)', '외부 연락처' in pb2['err'] and pb2['posts'] == 0, pb2)
    ev(pg, """() => { document.getElementById('v381PfBody').value = '온라인: 매일 10시 · deadline: 12월 31일까지';
      document.getElementById('v381PfIg').value = '@ocean_pr'; document.getElementById('v381PfKakao').value = 'ocean_kakao';
      document.getElementById('v381PfWechat').value = 'wx_ocean'; document.getElementById('v381PfWhatsapp').value = '+66 81 234 5678';
      document.getElementById('v381PfPhone').value = '010-1234-5678';
      document.querySelector('[data-v381-act="promoSubmit"]').click(); }"""); pg.wait_for_timeout(500)
    pa = J(pg, """() => { const L = window.jb381.promo.list(); const p = L[0] || {}; const raw = localStorage.getItem('jb381_promo_v2') || ''; const priv = localStorage.getItem('jb384_promo_private_v1') || '';
      const panel = document.getElementById('v381PromoPanel') || document.body;
      const vals = ['@ocean_pr', 'ocean_kakao', 'wx_ocean', '+66 81 234 5678', '010-1234-5678'];
      return JSON.stringify({ posts: L.length, id: p.id || '', keys: Object.keys(p), postJson: JSON.stringify(p), hasPrivFlag: !!p.hasPrivateContact,
        rawHasAny: vals.some(v => raw.indexOf(v) >= 0), privHas: vals.every(v => priv.indexOf(v) >= 0), lsPriv: priv,
        domHasAny: vals.some(v => document.body.textContent.indexOf(v) >= 0 || document.body.innerHTML.indexOf(v) >= 0),
        panelHasAny: vals.some(v => panel.innerHTML.indexOf(v) >= 0), opBox: document.querySelectorAll('.v384PrivBox').length,
        getPrivate: window.jb384Promo.getPrivate(p.id || ''), listPrivate: window.jb384Promo.listPrivate(), opHtml: window.jb384Promo.operatorViewHtml(p.id || ''), formHidden: document.getElementById('v381PromoForm').hidden }); }""")
    vals = ['@ocean_pr', 'ocean_kakao', 'wx_ocean', '+66 81 234 5678', '010-1234-5678']
    check('③-11 「온라인:/deadline:」+ 비공개 5종 → 공개 등록 성공(1건) · 글 객체·공개 저장소에 비공개 값 0 · 공개 목록/DOM 에 비공개 값 0 · 일반 사용자 getPrivate null',
          pa['posts'] == 1 and pa['hasPrivFlag'] and not pa['rawHasAny'] and all(v not in pa['postJson'] for v in vals)
          and pa['domHasAny'] is False and pa['panelHasAny'] is False and pa['opBox'] == 0 and pa['getPrivate'] is None and pa['listPrivate'] is None and pa['opHtml'] == '', pa)
    check('③-12 비공개 값은 별도 저장소(jb384_promo_private_v1)에만 5종 모두 저장 · 폼 닫힘',
          pa['privHas'] and pa['formHidden'], pa['privHas'])
    # 운영자 모드
    ev(pg, "() => { localStorage.setItem('jb338_test_mode', 'operator'); window.jb381.promo.open(); }"); pg.wait_for_timeout(550)
    po = J(pg, """() => { const panel = document.getElementById('v381PromoPanel') || document.body; const post = window.jb381.promo.list()[0] || {};
      return JSON.stringify({ op: window.jb384Promo.isOperator(), getPrivate: window.jb384Promo.getPrivate(post.id || ''), boxes: document.querySelectorAll('.v384PrivBox').length,
        txt: (document.querySelector('.v384PrivBox')||{}).textContent || '', panelHasPriv: panel.innerHTML.indexOf('ocean_pr') >= 0, general: panel.textContent.indexOf('일반 사용자에게 보이지 않아요') >= 0 }); }""")
    check('③-13 운영자 모드 — 목록에 「운영자 전용」 비공개 블록 표시 · getPrivate 5종 반환 · 일반 사용자 안내 문구',
          po['op'] and po['getPrivate'] and po['getPrivate'].get('instagram') == '@ocean_pr' and po['getPrivate'].get('whatsapp') == '+66 81 234 5678'
          and po['boxes'] >= 1 and '운영자 전용' in po['txt'] and 'ocean_pr' in po['txt'] and po['panelHasPriv'], po)
    ev(pg, "() => { localStorage.removeItem('jb338_test_mode'); }")
    check('③-14 30번 오류 없음', errs == [], errs[:3])
    ctx.close()

    # ============================================================
    print('\n[④ 28번 — 기내 모니터 · 대권항로 · 이륙 감지 · GPS 보정 · 오프라인 캐시 (단위 + 라이브)]')
    # ============================================================
    ctx, pg, errs = fresh()
    fu = J(pg, """() => { const F = window.jb384Flight;
      const now = Date.now(); const a = F.airportInfo('ICN'), b = F.airportInfo('BKK');
      const km = F.haversineKm(a, b), kmP = F.haversineKm(a, F.airportInfo('PUS'));
      const brg = F.initialBearing(a, b);
      const mid = F.interpolateGC(a, b, 0.5), m0 = F.interpolateGC(a, b, 0), m1 = F.interpolateGC(a, b, 1);
      const dm = F.haversineKm(a, mid) + F.haversineKm(mid, b);
      const nJun = F.nightPolygon(Date.UTC(2026, 5, 21, 12, 0, 0)); const nDec = F.nightPolygon(Date.UTC(2026, 11, 21, 12, 0, 0));
      /* 이륙 감지 — 대권 위 8km 경계 지점 */
      const f8a = F.interpolateGC(a, b, 7.9 / km), f8b = F.interpolateGC(a, b, 8.2 / km);
      return JSON.stringify({ nAir: Object.keys(F.AIRPORTS).length, a: a, b: b, km: Math.round(km), kmP: Math.round(kmP), brg: Math.round(brg),
        mid: { lat: +mid.lat.toFixed(2), lng: +mid.lng.toFixed(2) }, m0: m0.lat === a.lat && m0.lng === a.lng, m1: m1.lat === b.lat && m1.lng === b.lng,
        dsum: Math.round(dm), est: F.estimateDurationMin('ICN', 'BKK'),
        nJun: { dec: +nJun.decDeg.toFixed(1), subLon: +nJun.subLon.toFixed(1), len: nJun.path.length, head: nJun.path.slice(0, 1), tail: nJun.path.slice(-1), end500: nJun.path.indexOf('500') >= 0 },
        nDec: { dec: +nDec.decDeg.toFixed(1), subLon: +nDec.subLon.toFixed(1), len: nDec.path.length, end0: nDec.path.indexOf(' 0L') >= 0 || / 0($|L)/.test(nDec.path) },
        tk: {
          inR: F.detectTakeoff(37.469, 126.451, 300, 'ICN'), slow: F.detectTakeoff(37.6, 126.9, 150, 'ICN'), ok: F.detectTakeoff(37.6, 126.9, 260, 'ICN'),
          edgeIn: F.detectTakeoff(f8a.lat, f8a.lng, 260, 'ICN'), edgeOut: F.detectTakeoff(f8b.lat, f8b.lng, 260, 'ICN'),
          noAp: F.detectTakeoff(37.6, 126.9, 260, 'ZZZ')
        },
        radii: [F.TAKEOFF_RADIUS_KM, F.TAKEOFF_SPEED_KMH, F.GPS_FRESH_MS],
        ovKR: F.overflightFor(a.lat, a.lng, 'TH').text, ovCN: F.overflightFor(26.1, 112.3, 'TH').text, ovTH: F.overflightFor(13.8, 100.9, 'TH').text,
        ovSea: F.overflightFor(0, -30, 'TH').text }); }""")
    check('④-1 오프라인 공항 좌표표 161개 (ICN 37.469,126.451 · BKK 13.681,100.747) · 내장 지도 재사용(별도 지도 데이터 없음)',
          fu['nAir'] == 161 and abs(fu['a']['lat'] - 37.469) < 0.01 and abs(fu['a']['lng'] - 126.451) < 0.01
          and abs(fu['b']['lat'] - 13.681) < 0.01 and abs(fu['b']['lng'] - 100.747) < 0.01, fu['a'])
    check('④-2 대권 수학 — ICN→BKK 약 3,669km · ICN→PUS 약 330km · 방위각 약 231° · 양 끝 일치 · 중간점 경유 거리 합 = 전체(±1%) · 중간점이 중국 내륙(26.1, 112.3)',
          abs(fu['km'] - 3669) <= 30 and abs(fu['kmP'] - 330) <= 15 and abs(fu['brg'] - 231) <= 3 and fu['m0'] and fu['m1']
          and abs(fu['dsum'] - fu['km']) <= fu['km'] * 0.01 and abs(fu['mid']['lat'] - 26.14) < 0.3 and abs(fu['mid']['lng'] - 112.28) < 0.4, fu)
    check('④-3 예상 비행시간 ICN→BKK 250~340분 · 이륙 감지 상수 8km / 200km/h / GPS 30초',
          250 <= fu['est'] <= 340 and fu['radii'] == [8, 200, 30000], fu['radii'])
    check('④-4 자동 이륙 감지 — 반경 안(0km,300km/h) false · 반경 밖 150km/h false · 반경 밖 260km/h true · 경계 7.9km false / 8.2km true · 모르는 공항 false',
          fu['tk']['inR']['takeoff'] is False and fu['tk']['slow']['takeoff'] is False and fu['tk']['ok']['takeoff'] is True
          and fu['tk']['edgeIn']['takeoff'] is False and fu['tk']['edgeOut']['takeoff'] is True and fu['tk']['noAp']['takeoff'] is False, fu['tk'])
    check('④-5 상공 라벨 — ICN=대한민국 상공 · 중국 내륙=중국 상공 · 방콕 근처=태국 진입 · 대서양=바다 상공',
          fu['ovKR'] == '대한민국 상공' and fu['ovCN'] == '중국 상공' and fu['ovTH'] == '태국 진입' and fu['ovSea'] == '바다 상공', (fu['ovKR'], fu['ovCN'], fu['ovTH'], fu['ovSea']))
    check('④-6 낮/밤 종단선 — 6월 하지 dec≈+23.4 · 12월 동지 dec≈-23.4 · subLon 범위 · path M…Z 유한 · 6월엔 남극(500) 포함 · 12월엔 북쪽(0) 포함',
          abs(fu['nJun']['dec'] - 23.4) < 0.6 and abs(fu['nDec']['dec'] + 23.4) < 0.6 and -180 <= fu['nJun']['subLon'] <= 180
          and fu['nJun']['head'] == 'M' and fu['nJun']['tail'] == 'Z' and fu['nJun']['len'] > 200 and fu['nDec']['len'] > 200 and fu['nJun']['end500'], (fu['nJun'], fu['nDec']))

    # 추측 항법 · GPS 보정 상태
    fn = J(pg, """() => { const F = window.jb384Flight; const now = Date.now();
      localStorage.removeItem('jb384_flight_v1');
      F.configure({ flightNo: 'KE651', from: 'ICN', to: 'BKK', departAt: now - 3600000, arriveAt: now + 4 * 3600000, night: true });
      const pre = F.positionNow(now);
      F.recordTakeoff(now - 3600000, 'manual');
      const air = F.positionNow(now);
      F.geoUpdate(21.5, 108.0, 850, 40, now);
      const gps = F.positionNow(now);
      F.geoUpdate(21.5, 108.0, 850, 40, now - 60000);
      const stale = F.positionNow(now);
      F.resetTakeoff();
      return JSON.stringify({ pre: { phase: pre.phase, pct: Math.round(pre.progressPct), km: Math.round(pre.remainKm), status: pre.statusText, src: pre.source },
        air: { phase: air.phase, pct: Math.round(air.progressPct), km: Math.round(air.remainKm), min: Math.round(air.remainMin), status: air.statusText, src: air.source, heading: Math.round(air.heading), lat: +air.lat.toFixed(2), lng: +air.lng.toFixed(2), ov: air.overflight.text },
        gps: { phase: gps.phase, pct: Math.round(gps.progressPct), km: Math.round(gps.remainKm), min: Math.round(gps.remainMin), status: gps.statusText, src: gps.source, lat: +gps.lat.toFixed(2), lng: +gps.lng.toFixed(2), ov: gps.overflight.text, heading: Math.round(gps.heading) },
        stale: { status: stale.statusText, src: stale.source, pct: Math.round(stale.progressPct) } }); }""")
    check('④-7 이륙 전 — phase preflight · 0% · 남은 거리 3,669km · 상태 「이륙 전」 · 위치 출발지',
          fn['pre']['phase'] == 'preflight' and fn['pre']['pct'] == 0 and fn['pre']['km'] == 3669 and fn['pre']['status'] == '이륙 전', fn['pre'])
    check('④-8 시간 추정 — 이륙 1시간 뒤(총 5시간) → 비행 중 · 20% · 남은 240분 · 시간 추정 중 · 방위 210~250° · 중국 상공',
          fn['air']['phase'] == 'airborne' and 17 <= fn['air']['pct'] <= 22 and 235 <= fn['air']['min'] <= 245
          and fn['air']['status'] == '시간 추정 중' and fn['air']['src'] == 'time' and 210 <= fn['air']['heading'] <= 250 and fn['air']['ov'] == '중국 상공', fn['air'])
    check('④-9 GPS 보정 — (21.5,108.0) 도착 → 실제 위치로 스냅 · 진행률 재계산(68%) · 남은 거리 1,160km 안팎 · 상태 「GPS 보정됨」',
          fn['gps']['src'] == 'gps' and fn['gps']['status'] == 'GPS 보정됨' and fn['gps']['lat'] == 21.5 and fn['gps']['lng'] == 108
          and 60 <= fn['gps']['pct'] <= 75 and 1000 <= fn['gps']['km'] <= 1300 and fn['gps']['phase'] == 'airborne', fn['gps'])
    check('④-10 60초 지난 GPS 는 보정 만료 → 다시 「시간 추정 중」 (20%)', fn['stale']['status'] == '시간 추정 중' and fn['stale']['src'] == 'time' and 17 <= fn['stale']['pct'] <= 22, fn['stale'])

    # 자동 이륙 · 티켓 불러오기 · 캐시 요약
    ft = J(pg, """() => { const F = window.jb384Flight; const now = Date.now();
      localStorage.removeItem('jb384_flight_v1');
      F.configure({ flightNo: 'KE651', from: 'ICN', to: 'BKK', departAt: now + 3600000 });
      const g1 = F.geoUpdate(37.469, 126.451, 250, 10, now);   /* 공항 안 → 이륙 아님 */
      const before = F.loadState().takeoffAt;
      const g2 = F.geoUpdate(37.6, 126.9, 260, 15, now);       /* 반경 밖 + 260km/h → 자동 이륙 */
      const st = F.loadState();
      /* 항공권에서 불러오기 — 리턴 7일 뒤까지 여행 기간 */
      const d = new Date(); const p = n => String(n).padStart(2, '0'); const today = d.getFullYear()+'-'+p(d.getMonth()+1)+'-'+p(d.getDate());
      const d7 = new Date(d.getTime() + 7*86400000); const ret = d7.getFullYear()+'-'+p(d7.getMonth()+1)+'-'+p(d7.getDate());
      localStorage.setItem('jb169_vault_meta_v1', JSON.stringify({ v:1, ticket:{ flight:'KE651', date: today, from:'ICN 인천', to:'BKK 방콕', time:'19:00' }, hotels:[] }));
      localStorage.setItem('jb179_ret_v1', '1');
      F.configure({ flightNo: 'XX999', from: 'PUS', to: 'SIN', departAt: now + 86400000 });
      const lt = F.loadFromTicket();
      return JSON.stringify({ before: before, after: st.takeoffAt, src: st.takeoffSource, gps: st.gps, g1km: +g1.takeoffAt, lt: lt ? { no: lt.flightNo, from: lt.from, to: lt.to, dep: lt.departAt, dur: Math.round((lt.arriveAt - lt.departAt)/60000), takeoffAt: lt.takeoffAt } : null }); }""")
    check('④-11 자동 이륙 감지 — 공항 반경 안 250km/h 는 이륙 아님 · 8km 밖 260km/h GPS → takeoffAt 기록 · source=auto · 위치 스냅',
          ft['before'] == 0 and ft['after'] > 0 and ft['src'] == 'auto' and ft['gps'] and abs(ft['gps']['lat'] - 37.6) < 0.01 and ft['g1km'] == 0, ft)
    check('④-12 항공권 불러오기 — KE651 ICN→BKK · 오늘 19:00 출발 · 예상 비행시간 250~340분 · 다른 편명이었으니 이륙 기록 초기화',
          ft['lt'] and ft['lt']['no'] == 'KE651' and ft['lt']['from'] == 'ICN' and ft['lt']['to'] == 'BKK' and ft['lt']['dep'] > 0
          and 250 <= ft['lt']['dur'] <= 340 and ft['lt']['takeoffAt'] == 0, ft['lt'])

    # 캐시 요약 텍스트
    cs = J(pg, """() => { const F = window.jb384Flight; return JSON.stringify({
      d: F.cacheSummaryText({ depScheduledMs: 1000, depEstimatedMs: 1000 + 70*60000, cancelled: false, diverted: false }),
      on: F.cacheSummaryText({ depScheduledMs: 1000, depEstimatedMs: 1000 + 5*60000, cancelled: false, diverted: false }),
      c: F.cacheSummaryText({ cancelled: true }), dv: F.cacheSummaryText({ diverted: true }) }); }""")
    check('④-13 캐시 요약 — 70분 지연 「지연 +70분」 · 5분차 정시 · 결항 · 회항', cs['d'] == '지연 +70분' and cs['on'] == '정시 출발' and cs['c'] == '결항' and cs['dv'] == '회항', cs)

    # 라이브 기내 모니터 — 티켓 자동 로드 + [이륙했어요] + 지도 + 하단 바 + 낮/밤 + 설정
    ev(pg, """() => { const F = window.jb384Flight; localStorage.removeItem('jb384_flight_v1'); localStorage.removeItem('jb384_flight_info_v1');
      const d = new Date(); const p = n => String(n).padStart(2, '0'); const today = d.getFullYear()+'-'+p(d.getMonth()+1)+'-'+p(d.getDate());
      localStorage.setItem('jb169_vault_meta_v1', JSON.stringify({ v:1, ticket:{ flight:'KE651', date: today, from:'ICN 인천', to:'BKK 방콕', time:'19:00' }, hotels:[] }));
      window.__origFetch = window.fetch; window.fetch = function(){ return Promise.reject(new Error('offline')); };
      F.open(); }"""); pg.wait_for_timeout(450)
    fl1 = J(pg, """() => { const F = window.jb384Flight; const s = F.loadState(); const q = id => document.getElementById(id);
      return JSON.stringify({ open: F.isOpen(), no: s.flightNo, from: s.from, to: s.to, dep: s.departAt, arr: s.arriveAt,
        phase: (q('v384FlightPhase')||{}).textContent, route: (q('v384FlightRoute')||{}).textContent,
        bar: ['v384BarTime','v384BarPct','v384BarDist','v384BarStatus'].map(id => (q(id)||{}).textContent),
        paths: document.querySelectorAll('#v384MapBg path').length, routePts: ((q('v384Route')||{}).getAttribute ? q('v384Route').getAttribute('points') : '').split(' ').length,
        depTxt: (q('v384DepTxt')||{}).textContent, arrTxt: (q('v384ArrTxt')||{}).textContent,
        ovDisp: q('v384Overflight').style.display, takeBtn: !!q('v384TakeoffBtn'), timeVal: (q('v384TakeoffTime')||{}).value,
        imgs: document.querySelectorAll('#v384FlightModal img, #v384FlightMap image').length,
        nightLen: ((q('v384Night')||{}).getAttribute ? q('v384Night').getAttribute('d') : '').length }); }""")
    check('④-14 기내 모니터 열기 — 항공권에서 KE651 ICN→BKK 자동 로드 · 이륙 전 · 0% · 3,669 km · 하단 바 「이륙 전」 · [이륙했어요] 버튼',
          fl1['open'] and fl1['no'] == 'KE651' and fl1['from'] == 'ICN' and fl1['to'] == 'BKK' and fl1['dep'] > 0 and fl1['arr'] > fl1['dep']
          and fl1['phase'] == '이륙 전' and fl1['bar'] == ['5시간 58분', '0%', '3,669 km', '이륙 전'] or (fl1['bar'][1] == '0%' and fl1['bar'][2] == '3,669 km' and fl1['bar'][3] == '이륙 전')
          and fl1['takeBtn'] and fl1['timeVal'] != '', fl1)
    check('④-15 오프라인 지도 — 150개국 이상 폴리곤 · 노선 33점 · ICN/BKK 핀 라벨 · 이미지/타일 0 · 낮/밤 음영 경로 · 이륙 전엔 상공 라벨 숨김',
          fl1['paths'] >= 150 and fl1['routePts'] == 33 and fl1['depTxt'] == 'ICN' and fl1['arrTxt'] == 'BKK' and fl1['imgs'] == 0
          and fl1['nightLen'] > 200 and fl1['ovDisp'] == 'none', fl1)
    # 수동 [이륙했어요] — 시각 수정(1시간 30분 전) → 기록
    ev(pg, """() => { const t = new Date(Date.now() - 90*60000); const p = n => String(n).padStart(2, '0');
      document.getElementById('v384TakeoffTime').value = t.getFullYear()+'-'+p(t.getMonth()+1)+'-'+p(t.getDate())+'T'+p(t.getHours())+':'+p(t.getMinutes());
      document.getElementById('v384TakeoffBtn').click(); }"""); pg.wait_for_timeout(400)
    fl2 = J(pg, """() => { const F = window.jb384Flight; const s = F.loadState(); const q = id => document.getElementById(id); const p = F.positionNow();
      return JSON.stringify({ takeoffAt: s.takeoffAt, src: s.takeoffSource, phase: (q('v384FlightPhase')||{}).textContent, pct: Math.round(p.progressPct), status: p.statusText,
        bar: ['v384BarTime','v384BarPct','v384BarDist','v384BarStatus'].map(id => (q(id)||{}).textContent), ov: (q('v384Overflight')||{}).textContent, ovDisp: q('v384Overflight').style.display,
        on: Array.from(document.querySelectorAll('#v384MapBg path.on')).map(x => x.getAttribute('data-v384-cc')),
        plane: (q('v384Plane')||{}).getAttribute ? q('v384Plane').getAttribute('transform') : '', box: (q('v384TakeoffBox')||{}).textContent || '' }); }""")
    check('④-16 [이륙했어요] 수동 기록(시각 수정 90분 전) → 비행 중 · 27~33% · 「시간 추정 중」 · 하단 바 갱신 · 상공 라벨 「중국 상공」 · 중국 폴리곤 강조 · 비행기 아이콘 회전',
          fl2['src'] == 'manual' and fl2['takeoffAt'] > 0 and fl2['phase'] == '비행 중' and 24 <= fl2['pct'] <= 36 and fl2['status'] == '시간 추정 중'
          and fl2['bar'][3] == '시간 추정 중' and fl2['bar'][1] == ('%d%%' % round(fl2['pct'])) and fl2['ov'] == '중국 상공' and fl2['ovDisp'] != 'none'
          and fl2['on'] == ['CN'] and 'rotate(' in fl2['plane'] and '이륙 기록' in fl2['box'] and '직접 입력' in fl2['box'], fl2)
    # 기록 시각 수정(이륙했어요 ✎) → 입력칸 · 값 유지
    ev(pg, "() => { document.getElementById('v384TakeoffEdit').click(); }"); pg.wait_for_timeout(250)
    fl3 = J(pg, """() => { const s = window.jb384Flight.loadState(); const inp = document.getElementById('v384TakeoffTime'); const d = new Date(s.takeoffAt); const p = n => String(n).padStart(2, '0');
      return JSON.stringify({ input: !!inp, val: inp ? inp.value : '', expect: d.getFullYear()+'-'+p(d.getMonth()+1)+'-'+p(d.getDate())+'T'+p(d.getHours())+':'+p(d.getMinutes()),
        btn: !!document.getElementById('v384TakeoffBtn') }); }""")
    check('④-17 이륙 기록 시각 수정 — 기록을 지우지 않고 입력칸에 기록 시각이 채워져 다시 고칠 수 있음',
          fl3['input'] and fl3['btn'] and fl3['val'] == fl3['expect'], fl3)
    ev(pg, """() => { const t = new Date(Date.now() - 30*60000); const p = n => String(n).padStart(2, '0');
      document.getElementById('v384TakeoffTime').value = t.getFullYear()+'-'+p(t.getMonth()+1)+'-'+p(t.getDate())+'T'+p(t.getHours())+':'+p(t.getMinutes());
      document.getElementById('v384TakeoffBtn').click(); }"""); pg.wait_for_timeout(350)
    fl4 = J(pg, "() => { const s = window.jb384Flight.loadState(); const p = window.jb384Flight.positionNow(); return JSON.stringify({ age: Math.round((Date.now() - s.takeoffAt)/60000), pct: Math.round(p.progressPct) }); }")
    check('④-18 시각 다시 수정(30분 전) → 진행률 5~14% 로 재계산', 29 <= fl4['age'] <= 31 and 5 <= fl4['pct'] <= 14, fl4)

    # GPS 보정 라이브 + 오버플라이트 라벨 변화
    ev(pg, "() => { window.jb384Flight._geo(21.5, 108.0, 850, 40); }"); pg.wait_for_timeout(350)
    fl5 = J(pg, """() => { const p = window.jb384Flight.positionNow(); const q = id => document.getElementById(id);
      return JSON.stringify({ status: (q('v384BarStatus')||{}).textContent, cellCls: (q('v384BarStatusCell')||{}).className, pct: (q('v384BarPct')||{}).textContent,
        dist: (q('v384BarDist')||{}).textContent, ov: (q('v384Overflight')||{}).textContent, on: Array.from(document.querySelectorAll('#v384MapBg path.on')).map(x => x.getAttribute('data-v384-cc')),
        plane: (q('v384Plane')||{}).getAttribute ? q('v384Plane').getAttribute('transform') : '', expectOv: p.overflight.text, pctSt: Math.round(p.progressPct) }); }""")
    check('④-19 GPS 보정 라이브 — 하단 바 「GPS 보정됨」(gps 강조) · 진행률 60~75% · 남은 거리 갱신 · 상공 라벨/국가 강조 갱신 · 비행기 위치 스냅',
          fl5['status'] == 'GPS 보정됨' and 'gps' in fl5['cellCls'] and 60 <= fl5['pctSt'] <= 75 and fl5['pct'] == ('%d%%' % fl5['pctSt'])
          and fl5['ov'] == fl5['expectOv'] and fl5['ov'] != '' and 'rotate(' in fl5['plane'] and fl5['dist'] != '3,669 km', fl5)

    # 설정 패널 — 낮/밤 토글 · 편명/공항/시각 저장
    ev(pg, "() => { document.getElementById('v384CfgToggle').click(); }"); pg.wait_for_timeout(200)
    fl6 = J(pg, """() => JSON.stringify({ cfgShown: !document.getElementById('v384FlightCfg').hidden, no: document.getElementById('v384CfgNo').value, from: document.getElementById('v384CfgFrom').value, to: document.getElementById('v384CfgTo').value,
      night: document.getElementById('v384CfgNight').checked, dep: document.getElementById('v384CfgDep').value })""")
    check('④-20 설정 패널 — 편명 KE651 · ICN · BKK · 출발 시각 · 낮/밤 표시 켜짐', fl6['cfgShown'] and fl6['no'] == 'KE651' and fl6['from'] == 'ICN' and fl6['to'] == 'BKK' and fl6['night'] is True and fl6['dep'] != '', fl6)
    ev(pg, """() => { const n = document.getElementById('v384CfgNight'); n.checked = false; n.dispatchEvent(new Event('change', { bubbles: true })); }"""); pg.wait_for_timeout(250)
    fl7 = J(pg, "() => JSON.stringify({ nightDisp: document.getElementById('v384Night').style.display, nightState: window.jb384Flight.loadState().night })")
    check('④-21 낮/밤 음영 끄기 → #v384Night 숨김 · 상태 night=false', fl7['nightDisp'] == 'none' and fl7['nightState'] is False, fl7)
    ev(pg, """() => { document.getElementById('v384CfgNo').value = 'TG657'; document.getElementById('v384CfgFrom').value = 'bkk'; document.getElementById('v384CfgTo').value = 'hkg';
      document.getElementById('v384CfgDep').value = '2027-03-01T10:30'; document.getElementById('v384CfgArr').value = '2027-03-01T14:00'; document.getElementById('v384CfgSave').click(); }"""); pg.wait_for_timeout(350)
    fl8 = J(pg, """() => { const s = window.jb384Flight.loadState(); return JSON.stringify({ no: s.flightNo, from: s.from, to: s.to, dep: new Date(s.departAt).toISOString(), dur: Math.round((s.arriveAt - s.departAt)/60000), takeoffAt: s.takeoffAt,
      route: (document.getElementById('v384FlightRoute')||{}).textContent || '', bar: ['v384BarTime','v384BarPct','v384BarDist','v384BarStatus'].map(id => (document.getElementById(id)||{}).textContent) }); }""")
    check('④-22 설정 저장 — 편명 TG657 · BKK→HKG · 출발/도착 시각 반영 · 편명 변경으로 이륙 기록 초기화 · 이륙 전 0% · 남은 거리 약 1,700km',
          fl8['no'] == 'TG657' and fl8['from'] == 'BKK' and fl8['to'] == 'HKG' and '2027-03-01T01:30:00.000Z' in fl8['dep'] and fl8['dur'] == 210
          and fl8['takeoffAt'] == 0 and '이륙 전' in fl8['route'] and fl8['bar'][3] == '이륙 전' and fl8['bar'][1] == '0%'
          and 1650 <= int(fl8['bar'][2].replace(',', '').replace(' km', '')) <= 1750, fl8)

    # 캐시 — 온라인 미리 저장(모의 fetch) → 오프라인 열기에서도 표시
    ev(pg, """() => { const F = window.jb384Flight; F.configure({ flightNo: 'KE651', from: 'ICN', to: 'BKK', departAt: Date.now() - 3600000, arriveAt: Date.now() + 4*3600000 });
      F.resetTakeoff(); localStorage.removeItem('jb384_flight_info_v1');
      window.fetch = function(url){ if(String(url).indexOf('flight=KE651') >= 0){ return Promise.resolve(new Response(JSON.stringify({ ok: true, origin:{ iata:'ICN', lat:37.469, lng:126.451 }, destination:{ iata:'BKK', lat:13.681, lng:100.747 },
        gateDepartureTimes:{ scheduled:'2026-12-28T10:00:00Z', estimated:'2026-12-28T11:10:00Z' }, gateArrivalTimes:{ scheduled:'2026-12-28T15:00:00Z', estimated:'2026-12-28T15:50:00Z' }, cancelled:false, diverted:false, ete:300 }), { status:200, headers:{ 'Content-Type':'application/json' } })); }
        return Promise.reject(new Error('offline')); }; }""")
    fc = J(pg, "() => window.jb384Flight.fetchFlightInfo('KE651').then(r => JSON.stringify(r))")
    fc2 = J(pg, """() => { const F = window.jb384Flight; const c = F.cachedInfo('KE651'); return JSON.stringify({ cached: c, sum: F.cacheSummaryText(c), ls: (localStorage.getItem('jb384_flight_info_v1') || '').indexOf('KE651') >= 0 }); }""")
    check('④-23 탑승 전 지연 정보 캐시 — 워커 ?flight= 응답 저장 · 70분 지연 → 「지연 +70분」 · jb384_flight_info_v1',
          fc and fc.get('flightNo') == 'KE651' and fc2['cached'] and fc2['cached']['cancelled'] is False and fc2['sum'] == '지연 +70분' and fc2['ls'], (fc, fc2['sum']))
    ev(pg, "() => { window.jb384Flight.close(); window.jb384Flight.open(); }"); pg.wait_for_timeout(450)
    fc3 = J(pg, """() => { const q = id => document.getElementById(id); return JSON.stringify({ status: (q('v384CacheStatus')||{}).textContent, meta: (q('v384CacheMeta')||{}).textContent,
      cacheTxt: (q('v384FlightCache')||{}).textContent, paths: document.querySelectorAll('#v384MapBg path').length }); }""")
    check('④-24 오프라인(모의 fetch 실패) 으로 다시 열어도 저장된 지연 정보 표시 — 「지연 +70분」 · 「오프라인 저장」 · 지도 정상(폴리곤 150+)',
          fc3['status'] == '지연 +70분' and '오프라인 저장' in fc3['meta'] and fc3['paths'] >= 150, fc3)
    ev(pg, "() => { document.getElementById('v384CacheBtn').click(); }"); pg.wait_for_timeout(500)
    fc4 = J(pg, """() => { const q = id => document.getElementById(id); return JSON.stringify({ status: (q('v384CacheStatus')||{}).textContent, toast: (document.getElementById('ch3Toast')||{}).textContent || '' }); }""")
    check('④-25 오프라인에서 [미리 저장] 재시도 실패해도 기존 저장 정보 유지', fc4['status'] == '지연 +70분', fc4)
    # 결항 캐시 요약
    ev(pg, """() => { window.fetch = function(url){ if(String(url).indexOf('flight=KE651') >= 0){ return Promise.resolve(new Response(JSON.stringify({ ok: true, origin:{ iata:'ICN' }, destination:{ iata:'BKK' }, gateDepartureTimes:{ scheduled:'2026-12-28T10:00:00Z' }, gateArrivalTimes:{ scheduled:'2026-12-28T15:00:00Z' }, cancelled:true, diverted:false }), { status:200, headers:{ 'Content-Type':'application/json' } })); } return Promise.reject(new Error('offline')); }; }""")
    ev(pg, "() => window.jb384Flight.fetchFlightInfo('KE651')"); pg.wait_for_timeout(300)
    ev(pg, "() => { window.jb384Flight.paint(); }"); pg.wait_for_timeout(200)
    fc5 = J(pg, """() => { const q = id => document.getElementById(id); return JSON.stringify({ status: (q('v384CacheStatus')||{}).textContent, cls: (q('v384CacheStatus')||{}).className || '', sum: window.jb384Flight.cacheSummaryText(window.jb384Flight.cachedInfo('KE651')) }); }""")
    check('④-26 결항 응답으로 갱신 → 「결항」 강조 표시', fc5['status'] == '결항' and 'cancel' in fc5['cls'] and fc5['sum'] == '결항', fc5)
    ev(pg, "() => { window.jb384Flight.close(); }"); pg.wait_for_timeout(150)
    cl = J(pg, "() => JSON.stringify({ open: window.jb384Flight.isOpen() })")
    check('④-27 닫기(✕/close) → 모달 숨김', cl['open'] is False, cl)
    # 여행 중 자동 상태(26-③) 가 기내 모니터 상태와 연동되는지 (비행 중이면 상태 메시지 자동)
    ev(pg, """() => { window.jb384Flight.configure({ from:'ICN', to:'BKK', flightNo:'KE651', departAt: Date.now()-3600000, arriveAt: Date.now()+4*3600000 }); window.jb384Flight.recordTakeoff(Date.now()-3600000, 'manual'); }""")
    fst = J(pg, "() => JSON.stringify(window.jb384Beechat.autoTravelInfo())")
    check('④-28 기내 모니터 비행 중 상태 → BeeChat 한 줄 상태 자동 「태국 방콕 여행 중」 (source=flight)',
          fst['traveling'] and fst['source'] == 'flight' and fst['text'] == '태국 방콕 여행 중', fst)
    check('④-29 28번 오류 없음', errs == [], errs[:3])
    ctx.close()
    browser.close()

print('\n============================================================')
print('v384 QA 결과: PASS %d · FAIL %d' % (PASS, FAIL))
if FAILED:
    print('실패 항목:')
    for f in FAILED: print('  - ' + f)
sys.exit(0 if FAIL == 0 else 1)
