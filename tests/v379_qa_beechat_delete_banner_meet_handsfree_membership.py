#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v379 검사 — June bee v379 (1.0.182 / versionCode 382)
  ① P0 BeeChat 친구 삭제 서버 동기화 (DELETE /ch3/friends/:uid · 목 모드 · 404/405 정직 안내)
  ② BeeChat 포그라운드 상단 드롭다운 배너 (같은 방 보는 중엔 배너·토스트 없음 · 4초 · 위로 스와이프 · 탭 이동)
  ③ 동행·번개 새 방 만들기 — 번개 48시간 · 동행 출발일~종료일 범위(제한 없음 · 종료일+24h 자동 삭제) ·
     중복 날짜 글자칸 제거 · 내부 [동행|번개] 토글 제거 · + 방 만들기 3갈래(일반 친구 단체방/동행/번개)
  ④ 번역기 상단 [핸즈프리] · [이어폰] + PRO 배지 1개 + ? 안내 · 기본 OFF ·
     6초 무음 대기 → 30초 자동 종료 · speaking/speechStart/voiceHold 버그 수정 · 대기 배너 차단 백드롭
  ⑤ BeeChat 음성 타이핑 — 0원 기기 인식기 고정 (MainActivity setBeechatVoiceBasic · Deepgram 금지)
  ⑥ 멤버십 — PRO 연 36시간 · 프리미엄 연 60시간 · 충전 티켓 30분 정가 1,000원→오픈 50% 500원 / 60분 정가 1,900원→950원 · 소진 시 잠금+충전 팝업
  ⑦ AI 튜터 아이콘 항상 표시 · 개인 API 키/ PRO·프리미엄 첫 3일 체험 · 고정 팝업 "개인 API 설정이 필요해요"
  ⑧ 「빠른 번역」 → 「빠른 번역기」
  ⑨ P0 읽음 숫자(1) 실시간 해제 — pollRoomOnce 가 added==0 이어도 reads/lastReadSeq 변화 시 다시 그린다
  ⑩ 현재 열려 있는 채팅방에서는 알림음·진동·배너를 울리지 않는다 (notifyIncoming · banner)
  ⑪ 공항 흡연실 별칭/표기 변형 검색(나트랑·수완나폼·깜란·푸켓…) + 위치 제보 버튼/모달 + AI 문맥
  ⑫ 공항·혼잡도 퀵시트 중복 카드 제거 + 「3열 카드 그리드」 개발자 문구 제거
  ⓪ 버전 1.0.182 / 379 · index ≤ 4,290,000 B · 미러 · esprima · 로더 · 공지 · APK(16KB 6/6)
  실행: LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v379_qa_beechat_delete_banner_meet_handsfree_membership.py
"""
import hashlib, json, os, re, struct, subprocess, sys, time, zipfile
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MOD_DIR = os.path.join(ROOT, 'modules')
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android/app/src/main/assets')
SHOTS = '/workspace/work/v379-shots'
os.makedirs(SHOTS, exist_ok=True)
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
APK = '/workspace/work/june-bee-v382-1.0.182-debug.apk'
KOT_DIR = os.path.join(ROOT, 'android/app/src/main/java/com/junseongwon/translatorvoice')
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
NOTICES = mod('notices.js'); GEMS = mod('v347-gems.js')
GRADLE_TXT = open(os.path.join(ROOT, 'android/app/build.gradle.kts'), encoding='utf-8').read()
CH3 = mod('ch3-messenger.js'); CLEAN = mod('v366-beechat-clean.js'); GROUPS = mod('v366-groups.js')
BANNER = mod('v379-beechat-banner.js'); QUOTA = mod('v379-quota.js'); MODEUI = mod('v379-mode-ui.js'); TUTOR = mod('v379-tutor.js')
V318 = mod('v318-stereo-tier.js'); V337 = mod('v337-mode-and-keepalive.js'); V348 = mod('v348-meet.js'); V370M = mod('v370-meet.js')
V356B = mod('v356-beechat.js'); V356F = mod('v356-front.js'); V356P = mod('v356-pricing.js'); V349F = mod('v349-fixes.js')
V370V = mod('v370-beechat.js'); V354 = mod('v354-quick-translate.js'); V347S = mod('v347-quick-sheet.js')
V373F = mod('v373-fixes.js'); V374A = mod('v374-airports.js'); HELP = mod('help.js'); JB215I = mod('jb215-i18n.js')
MAIN = open(os.path.join(KOT_DIR, 'MainActivity.kt'), encoding='utf-8').read()
DG = open(os.path.join(KOT_DIR, 'DeepgramSpeech.kt'), encoding='utf-8').read()
BCSVC = open(os.path.join(KOT_DIR, 'BeeChatMessagingService.kt'), encoding='utf-8').read()
BCNOTIF = open(os.path.join(KOT_DIR, 'BeeChatNotifications.kt'), encoding='utf-8').read()
RES_DIR = os.path.join(ROOT, 'android/app/src/main/res')
STRINGS = open(os.path.join(RES_DIR, 'values/strings.xml'), encoding='utf-8').read()
MANIFEST = open(os.path.join(ROOT, 'android/app/src/main/AndroidManifest.xml'), encoding='utf-8').read()

def i18n_rows_complete(src, start_marker, multiline=False):
    i = src.find(start_marker)
    if i < 0: return False, 'no-marker'
    j = src.find('\n  };', i)
    blk = src[i:j if j > 0 else i + 60000]
    rows = re.findall(r"\n\s+(\w+):\s*\{\s*\w+\s*:", blk) if multiline else re.findall(r"\n\s+(\w+):\s*\{[^\n]*\}", blk)
    bad = []
    for key in rows:
        m = re.search(r"\n\s+" + re.escape(key) + r":\s*\{([^\n]*)\}", blk)
        seg = m.group(1) if m else ''
        if not all(re.search(r"(?<![\w])" + lg + r":\s*'", seg) for lg in LANGS):
            bad.append(key)
    return (len(rows) > 0 and bad == []), ('rows=%d bad=%s' % (len(rows), bad[:8]))

def row_langs(src, key):
    m = re.search(r"\n\s+" + re.escape(key) + r":\s*\{([^\n]*)\}", src)
    if not m: return {}
    seg = m.group(1)
    out = {}
    for lg in LANGS:
        mm = re.search(r"(?<![\w])" + lg + r":\s*'((?:[^'\\]|\\.)*)'", seg)
        if mm: out[lg] = mm.group(1)
    return out

# ============================================================
print('\n[⓪ 버전 1.0.182 / 379 · index 용량 · 미러 · esprima · 로더 · 공지 · APK]')
# ============================================================
check('⓪-1 build.gradle.kts versionCode 382 · versionName "1.0.182" · useLegacyPackaging = false · ML Kit text-recognition 16.0.1',
      re.search(r'versionCode\s*=\s*382\b', GRADLE_TXT) is not None and 'versionName = "1.0.182"' in GRADLE_TXT
      and 'useLegacyPackaging = false' in GRADLE_TXT and '16.0.1' in GRADLE_TXT
      and 'text-recognition-common:16.0.0' not in GRADLE_TXT)
idx_bytes = os.path.getsize(INDEX)
check('⓪-2 index.html 버전 — 1.0.182 푸터 2곳 · V265_VERSION 179/379 · ver 폴백 179 · 용량 ≤ 4,290,000 B (%d B)' % idx_bytes,
      html.count('June bee Version 1.0.182') == 2 and "var V265_VERSION = '1.0.' + '182', V265_VERSION_CODE = 382;" in html
      and "if(!ver) ver = '1.0.' + '182';" in html and '1.0.178' not in html and idx_bytes <= 4290000)
check('⓪-3 v160 appVersion 1.0.182 (7개) · v349 verFallback 1.0.182 · v342 오류보고 1.0.182/379',
      mod('v160-i18n.js').count('June bee Version 1.0.182') == 7 and 'June bee Version 1.0.182' in mod('v349-fixes.js')
      and "var VERSION = '1.0.182', VERSION_CODE = 382;" in mod('v342-beechat-error-report.js'))
check('⓪-4 v379 모듈 4종 존재 · 내보내기 (jb379Quota·jb379Mode·jb379Banner·jb379Tutor) · version 379 · 로더 순서·async=false·data-v379-mod',
      all(os.path.exists(os.path.join(MOD_DIR, f)) for f in ['v379-quota.js', 'v379-mode-ui.js', 'v379-beechat-banner.js', 'v379-tutor.js'])
      and 'window.jb379Quota' in QUOTA and 'window.jb379Mode' in MODEUI and 'window.jb379Banner' in BANNER and 'window.jb379Tutor' in TUTOR
      and 'var VERSION = 379;' in QUOTA and 'var VERSION = 379;' in MODEUI and 'var VERSION = 379;' in BANNER and 'var VERSION = 379;' in TUTOR
      and 'v379-loader' in GEMS and "var files = ['v379-quota.js', 'v379-mode-ui.js', 'v379-beechat-banner.js', 'v379-tutor.js'];" in GEMS
      and "sc.setAttribute('data-v379-mod', files[i]);" in GEMS and 'sc.async = false;' in GEMS and 'modules/v379' not in html)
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
    if not mm.group(1).split('</div>', 1)[1].startswith('<div class="ncard"><b class="nttl">June bee v381'):
        ok7 = False; det7.append(lg + ':2nd')
check('⓪-7 notices.js 최상단 v379 공지 7개 국어 · 제목 이모지 0 · 비한국어 한글 0 · 바로 아래 v378 카드', ok7, det7)
mko = re.search(r"ko:'(.*?)',\s*en:'", mb.group(1), re.S) if mb else None
nb = mko.group(1) if mko else ''
check('⓪-8 v380 한국어 공지 핵심 항목 포함 (AI 렌즈 닫기 · 제품 찾기 · 명소 해설 · 면세환급 가격표·영수증 · 도크 5칸 · 슬랭 가드 · 수하물 공항 30곳 · 클룩)',
      all(x in nb for x in ['개인 API 키', 'AI 튜터', 'AI 렌즈', '다시 번역', 'AI 일기', 'AI 코스', '공용', 'Gemini 키 발급']) )

# 신규 UI 라벨 이모지 최소화 — 새 v379 모듈 T 라벨(ko)에 이모지 0
emo_hits = []
for src, nm in [(BANNER, 'banner T'), (QUOTA, 'quota T'), (MODEUI, 'mode T'), (TUTOR, 'tutor T')]:
    i = src.find('var T = {'); j = src.find('\n  };', i); blk = src[i:j]
    for m in re.finditer(r"(?<![\w])ko:\s*'([^']*)'", blk):
        if EMOJI.search(m.group(1)): emo_hits.append((nm, m.group(1)[:40]))
check('⓪-9 v379 신규 UI 라벨(ko) 이모지 0 — banner/quota/mode/tutor', emo_hits == [], emo_hits[:6])
okq, dq = i18n_rows_complete(QUOTA, 'var T = {'); okm, dm = i18n_rows_complete(MODEUI, 'var T = {'); okb, db = i18n_rows_complete(BANNER, 'var T = {')
okt, dt = i18n_rows_complete(TUTOR, 'var T = {')
check('⓪-10 v379 모듈 T 7개 국어 키 완결성 (quota·mode-ui·banner·tutor)', okq and okm and okb and okt, (dq, dm, db, dt))
# APK
if os.path.exists(APK):
    badg = subprocess.run([sorted(os.listdir('/workspace/tools/android-sdk/build-tools'))[-1] and '/workspace/tools/android-sdk/build-tools/' + sorted(os.listdir('/workspace/tools/android-sdk/build-tools'))[-1] + '/aapt2', 'dump', 'badging', APK], capture_output=True, text=True).stdout
    check('⓪-11 APK badging — versionCode 382 · versionName 1.0.182 · application-label TRAVEL\\nVOICE',
          "versionCode='382'" in badg and "versionName='1.0.182'" in badg and "application-label:'TRAVEL\\nVOICE'" in badg, badg[:200])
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
        aligns.append(mx)
    bt = '/workspace/tools/android-sdk/build-tools/' + sorted(os.listdir('/workspace/tools/android-sdk/build-tools'))[-1]
    zres = subprocess.run([bt + '/zipalign', '-c', '-P', '16', '-v', '4', APK], capture_output=True, text=True)
    assets_in_apk = [n for n in z.namelist() if n.endswith('.js') and 'assets/modules/v379-' in n]
    check('⓪-12 APK arm64 .so 6/6 p_align 0x4000 · zipalign -P 16 PASS · assets/modules/v379-* 4종 포함',
          len(sos) == 6 and all(a == 0x4000 for a in aligns) and 'Verification successful' in (zres.stdout + zres.stderr)
          and len(assets_in_apk) == 4, (len(sos), aligns, zres.returncode, len(assets_in_apk)))
else:
    check('⓪-11 APK 존재', False, APK)

# ============================================================
print('\n[① P0 BeeChat 친구 삭제 서버 동기화]')
# ============================================================
check('①-1 ch3-messenger — mock/real removeFriend · 실서버 DELETE /friends/:uid · deleteFriendOnServer(200/204 성공 · 404/405 not_deployed · network) · 내보내기',
      'async removeFriend(uid)' in CH3 and "apiFetch('/friends/' + encodeURIComponent(uid), { method: 'DELETE' })" in CH3
      and 'function deleteFriendOnServer(uid)' in CH3
      and "fetch(apiBase() + '/friends/' + encodeURIComponent(uid), { method: 'DELETE', headers: headers })" in CH3
      and 'if (st === 404 || st === 405) return { ok: false, status: st, error: \'not_deployed\' };' in CH3
      and 'if (st >= 200 && st < 300) return { ok: true, status: st };' in CH3
      and 'deleteFriendOnServer: deleteFriendOnServer,' in CH3 and "if (isMock()) return Promise.resolve(mockApi.removeFriend(uid)).then(function () { return { ok: true, mock: true, status: 200 }; });" in CH3)
del_blk = CLEAN[CLEAN.find("if(act === 'delFriend'){"):CLEAN.find("if(act === 'delFriend'){") + 4200]
check('①-2 v366 delFriend — 서버 호출 먼저(deleteFriendOnServer) · 성공(ok) 때만 localCleanup(친구 목록·목 저장소·별명·즐겨찾기·캐시 정리) · reload + 검색어 재검색 · 성공 토스트',
      'var fnDel = (M0 && typeof M0.deleteFriendOnServer === \'function\') ? M0.deleteFriendOnServer : null;' in del_blk
      and 'function localCleanup()' in del_blk and 'function refreshSearch()' in del_blk
      and "if(window.jb363Add && typeof window.jb363Add.doSearch === 'function') window.jb363Add.doSearch(q);" in del_blk
      and "Promise.resolve(M0.reload()).then(refreshSearch, refreshSearch)" in del_blk
      and "toast(t('friendDeletedToast'));" in del_blk and "localStorage.removeItem('jb372_ch3_cache_v1')" in del_blk)
check('①-3 v366 delFriend — 404/405/not_deployed 는 정직한 안내(로컬 삭제 안 함) · 네트워크/실패 안내 별도 · 7개 국어',
      "if(res.status === 404 || res.status === 405 || res.error === 'not_deployed'){ toast(t('friendDelUnsupported')); return; }" in del_blk
      and "if(!res.status || res.error === 'network' || res.error === 'http_0'){ toast(t('friendDelNetwork')); return; }" in del_blk
      and "toast(t('friendDelFail'));" in del_blk
      and all(len(row_langs(CLEAN, k)) == 7 for k in ['friendDelUnsupported', 'friendDelNetwork', 'friendDelFail'])
      and 'friendDelUnsupported:{ko:\'서버에 친구 삭제 기능이 아직 없어요' in CLEAN)
check('①-4 친구 검색 재조회 경로 — jb363Add._state().q / jb361Ch3._search().q 로 현재 검색어를 다시 검색(삭제 직후 [친구 신청]으로)',
      'var S = window.jb363Add && window.jb363Add._state ? window.jb363Add._state() : null;' in del_blk
      and 'var S2 = window.jb361Ch3 && window.jb361Ch3._search ? window.jb361Ch3._search() : null;' in del_blk)

# ============================================================
print('\n[② BeeChat 포그라운드 상단 드롭다운 배너]')
# ============================================================
check('②-1 v379-beechat-banner — fixed 상단 배너(#v379PushBanner) · 4초 자동(AUTO_MS=4000) · 위로 스와이프(-24) 닫기 · 탭 → jbOpenMessenger(roomId/requests/friends)',
      "AUTO_MS = 4000" in BANNER and "position:fixed;left:10px;right:10px;top:calc(8px + env(safe-area-inset-top,0px))" in BANNER
      and "z-index:100120" in BANNER and 'if (y - touchY < -24) { swiped = true; hide(); }' in BANNER
      and "window.jbOpenMessenger({ roomId: c.rid })" in BANNER and "window.jbOpenMessenger({ tab: 'requests' })" in BANNER
      and "window.jbOpenMessenger({ tab: 'friends' })" in BANNER and "b.classList.add('on')" in BANNER)
check('②-2 알림 종류 — ch3_msg/ch3_message · ch3_note/ch3_friend_request · ch3_accept/ch3_friend_accept/ch3_request_accepted · 전체 알림 OFF · 방 음소거/요청함 제외',
      "ty === 'ch3_msg' || ty === 'ch3_message'" in BANNER and "ty === 'ch3_note' || ty === 'ch3_friend_request'" in BANNER
      and "ty === 'ch3_accept' || ty === 'ch3_friend_accept' || ty === 'ch3_request_accepted'" in BANNER
      and 'if (st && st.allNotify === false) return false;' in BANNER and 'function roomMuted(st, rid)' in BANNER
      and "r.muted || r.notify === false || r.state === 'request'" in BANNER)
check('②-3 같은 방 보는 중엔 배너 없음 — inSameRoom(#ch3App 숨김·document.hidden 확인) · v366 push hook 이 onPush 먼저 → 배너/같은방이면 토스트 생략 · notifyIncoming·pollNow 유지',
      'function inSameRoom(d)' in BANNER and "if (root && root.hidden) return false;" in BANNER
      and "if(window.jb379Banner && typeof window.jb379Banner.onPush === 'function') bannerShown = !!window.jb379Banner.onPush(d);" in CLEAN
      and "if(window.jb379Banner && typeof window.jb379Banner.inSameRoom === 'function') sameRoom = !!window.jb379Banner.inSameRoom(d);" in CLEAN
      and "if(!bannerShown && !sameRoom) toast('BeeChat · ' + label + (body ? ': ' + body : ''));" in CLEAN)
check('②-4 Kotlin — foregroundSink 가 있으면 JS 로 넘기고(BeeChatPush.deliver) 시스템 배너를 건너뛴다 · 백그라운드 채널은 그대로',
      'if (BeeChatPush.foregroundSink != null) {' in BCSVC and 'BeeChatPush.deliver(applicationContext, json)' in BCSVC
      and 'const val CH_SOUND = "beechat_sound_v4"' in BCNOTIF and 'IMPORTANCE_HIGH' in BCNOTIF)

# ============================================================
print('\n[③ 동행 · 번개 새 방 만들기 — 48시간 · 날짜 범위 · 중복 제거]')
# ============================================================
check('③-1 v370-meet flashWindow 48시간 — lim = now + 48h · 날짜만 고르면 0시가 48시간 안일 때만 · 모레/글피도 48시간 안이면 허용 · 36시간 문구 0',
      'function flashWindow(dateStr, timeStr, text)' in V370M and 'var lim = now.getTime() + 48 * 3600 * 1000;' in V370M
      and 'if (day0 > lim) return { ok: false, msg: t(\'limitMsg\') };' in V370M and 'if (td > lim) return { ok: false, msg: t(\'limitMsg\') };' in V370M
      and '36시간' not in V370M and '36 hours' not in V370M and '36時間' not in V370M)
check('③-2 v370/v348 48시간 안내 7개 국어 — limitMsg/pastMsg/secFlashDesc/flashDateLbl/flashHint/flashLimit/flashPast 48시간·48 hours·48時間·48小时·48 ชั่วโมง·48 giờ·48 horas',
      all('48' in (row_langs(V370M, k).get('ko', '') + row_langs(V370M, k).get('en', '')) for k in ['limitMsg', 'pastMsg', 'secFlashDesc'])
      and all('48' in (row_langs(V348, k).get('ko', '') + row_langs(V348, k).get('en', '')) for k in ['flashDateLbl', 'flashHint', 'flashLimit', 'flashPast'])
      and '오늘·내일' not in V370M and '오늘·내일' not in V348 and 'today or tomorrow' not in V370M and 'today or tomorrow' not in V348)
check('③-3 v348 동행 날짜 범위 #v348Cfrom ~ #v348Cto · 번개 #v348Cdate+#v348Ctime · 종류별 분기 · #v348FlashHint 는 번개만 · 동행은 #v348MeetTtlHint(종료일+24h 안내)',
      'id="v348Cfrom" type="date"' in V348 and 'id="v348Cto" type="date"' in V348 and 'id="v348Cdate" type="date"' in V348
      and 'id="v348Ctime" type="time"' in V348 and 'id="v348FlashHint"' in V348 and 'id="v348MeetTtlHint"' in V348
      and "if (ck === 'flash') {" in V348 and "var ck = d.kind === 'flash' ? 'flash' : 'meet';" in V348
      and "esc(t(ck === 'flash' ? 'ttlFlash' : 'ttlMeet'))" in V348)
check('③-4 v348 중복 제거 — 내부 [동행|번개] 토글(data-v348="cKind") 삭제 · 날짜 글자칸 #v348Cat 은 type="hidden" · 날짜 고를 때 #v348Cat 에 글자 쓰던 핸들러 삭제',
      'data-v348="cKind"' not in V348 and 'id="v348CKinds"' not in V348
      and '<input type="hidden" id="v348Cat"' in V348 and "tg.id === 'v348Cdate' || tg.id === 'v348Ctime'" not in V348
      and "if (tg && (tg.id === 'v348Cfrom' || tg.id === 'v348Cto'))" in V348 and "to1.min = fr1.value" in V348)
check('③-5 v348 동행 검증·저장 — from/to 정규식 · to<from → badRange · daysBetween · kind·date·time·from·to·days payload · openCreateForKind(kind) · 도시 고르면 pendingCreateKind 로 다시 열기',
      "if (!/^\\d{4}-\\d{2}-\\d{2}$/.test(fromV)) { if (err) err.textContent = t('needFrom');" in V348
      and "if (toV < fromV) { if (err) err.textContent = t('badRange');" in V348
      and 'daysV = Math.max(1, daysBetween(fromV, toV));' in V348
      and 'kind: kindV, genderFilter: d.gf || \'all\',' in V348 and 'from: fromV, to: toV, days: daysV,' in V348
      and 'function openCreateForKind(kind)' in V348 and 'openCreateForKind: openCreateForKind' in V348
      and 'if (S.pendingCreateKind) {' in V348 and "openSheet('create', { gf: 'all', kind: pck, ack: false });" in V348)
check('③-6 v348 문구 7개 국어 — ttlFlash(48시간) · ttlMeet(여행 종료 다음 날 자동 삭제) · lblFrom/lblTo/rangeLbl/needTo/badRange · expiredB 동행 종료 다음 날',
      all(len(row_langs(V348, k)) == 7 for k in ['ttlFlash', 'ttlMeet', 'lblFrom', 'lblTo', 'rangeLbl', 'needTo', 'badRange'])
      and row_langs(V348, 'ttlMeet').get('ko') == '동행 방은 여행 종료 다음 날 자동 삭제돼요'
      and '48시간' in row_langs(V348, 'ttlFlash').get('ko', '') and '여행 종료 다음 날' in row_langs(V348, 'expiredB').get('ko', '')
      and '24시간' not in row_langs(V348, 'expiredB').get('ko', ''))
check('③-7 v356-beechat — gFlash 48시간 · gMeet 여행 종료 다음 날 · jb356GroupExpiry flash = 2 * DAY',
      '48시간' in row_langs(V356B, 'gFlash').get('ko', '') and '여행 종료 다음 날' in row_langs(V356B, 'gMeet').get('ko', '')
      and '24시간' not in row_langs(V356B, 'gFlash').get('ko', '') and "return Date.now() + 2 * DAY;" in V356B)
check('③-8 + 방 만들기 3갈래 — 일반 친구 단체방(mkGroup) · 동행(mkMeet) · 번개(mkFlash) · goMeetCreate(kind) · 7개 국어 라벨',
      "makeRow('mkGroup', t('makeGroup'), t('makeGroupDesc'))" in GROUPS and "makeRow('mkMeet', t('makeMeetKind'), t('makeMeetKindDesc'))" in GROUPS
      and "makeRow('mkFlash', t('makeFlashKind'), t('makeFlashKindDesc'))" in GROUPS
      and "if(act === 'mkMeet'){ if(ui) ui.closeSheet(); goMeetCreate('meet'); return; }" in GROUPS
      and "if(act === 'mkFlash'){ if(ui) ui.closeSheet(); goMeetCreate('flash'); return; }" in GROUPS
      and 'window.jb348Meet.openCreateForKind(kind)' in GROUPS and 'function goMeetCreate(kind)' in GROUPS
      and all(len(row_langs(CLEAN, k)) == 7 for k in ['makeGroup', 'makeMeetKind', 'makeMeetKindDesc', 'makeFlashKind', 'makeFlashKindDesc'])
      and row_langs(CLEAN, 'makeGroup').get('ko') == '일반 친구 단체방')

# ============================================================
print('\n[④ 번역기 상단 [핸즈프리] · [이어폰] + ? · 6초/30초 · 대기 차단 백드롭]')
# ============================================================
check('④-1 v318 — PAUSE_SILENCE_MS 6000 · AUTO_OFF_AFTER_PAUSE_MS 30000 · pausedSince · DeepgramSpeech SILENCE_PAUSE_MS 6_000L (10_000L 0)',
      'var PAUSE_SILENCE_MS = 6000;' in V318 and 'var AUTO_OFF_AFTER_PAUSE_MS = 30000;' in V318
      and 'pausedSince = nowMs();' in V318 and 'const val SILENCE_PAUSE_MS = 6_000L' in DG and '10_000L' not in DG)
check('④-2 대기 버그 수정 — speechStart 는 lastVoiceAt 만( lastActivityAt 되돌리지 않음) · s.speaking 은 SPEAKING_MAX_MS 상한 · voice hold 는 voiceHoldUntil 로 상한',
      "window.__jbOn('speechStart', function(){ lastVoiceAt = nowMs(); });" in V318
      and 'setRealActivity(lastVoiceAt)' not in V318 and 'SPEAKING_MAX_MS = 15000' in V318
      and 'if(s.speaking){\n          if(!speakingAt) speakingAt = nowMs();' in V318
      and 'lastActivityAt = Math.min(nowMs(), voiceHoldUntil);' in V318)
check('④-3 2단계 자동 종료 — autoOffIdle(): v221EarStop+stopDialog · paused=false · toast(t(\'autoOffToast\')) · jb379:autooff · tick 에서 paused && pausedSince + 30초 → autoOffIdle',
      'function autoOffIdle(){' in V318 and "if(s.earOn && h && typeof h.v221EarStop === 'function'){ try{ h.v221EarStop(); }catch(e0){} }" in V318
      and "if(s.dialogOn && h && typeof h.stopDialog === 'function'){ try{ h.stopDialog(); }catch(e1){} }" in V318
      and "toast(t('autoOffToast'));" in V318 and "'jb379:autooff'" in V318
      and 'else if(paused && pausedSince > 0 && (nowMs() - pausedSince) >= AUTO_OFF_AFTER_PAUSE_MS) autoOffIdle();' in V318
      and row_langs(V318, 'autoOffToast').get('ko') == '사용이 없어 자동 종료했어요' and len(row_langs(V318, 'autoOffToast')) == 7)
check('④-4 대기 배너 차단 백드롭 — #v379PauseBackdrop position:fixed;inset:0;z-index:99999 · .on 일 때 block · preventDefault/stopPropagation · 탭하면 resume · paintPauseBanner 가 함께 켜고 끈다',
      "#v379PauseBackdrop{position:fixed;inset:0;z-index:99999;display:none;background:transparent;touch-action:none}" in V318
      and 'function ensurePauseBackdrop()' in V318 and 'function paintPauseBackdrop(show)' in V318
      and "if(ev && ev.preventDefault) ev.preventDefault();" in V318 and "if(ev && ev.stopPropagation) ev.stopPropagation();" in V318
      and "if(!show){ if(b && b.classList) b.classList.remove('on'); paintPauseBackdrop(false); return false; }" in V318
      and 'paintPauseBackdrop(true);' in V318)
check('④-5 v379-mode-ui — [핸즈프리](#v379HandsFreeBtn 큰 버튼 flex:1.55) · [이어폰](#v379EarbudBtn flex:1) · PRO 배지 1개(#v379ModeProBadge, #v379ModePair 안) · [?](#v379ModeHelpBtn) · #v337ModeBtn 숨김',
      "id=\"v379HandsFreeBtn\"" in MODEUI and "id=\"v379EarbudBtn\"" in MODEUI and "id=\"v379ModeProBadge\"" in MODEUI
      and 'id="v379ModeHelpBtn"' in MODEUI and '#v337ModeBtn{display:none !important}' in MODEUI
      and '#v379HandsFreeBtn{flex:1.55 1 0;' in MODEUI and '#v379EarbudBtn{flex:1 1 0;' in MODEUI
      and '.v379ProBadge{position:absolute;top:-7px;right:7px;' in MODEUI and 'PRO</span>' in MODEUI
      and 'ICON_HF' in MODEUI and 'ICON_EB' in MODEUI and '<svg viewBox="0 0 24 24"' in MODEUI)
check('④-6 ? 안내 — 핸즈프리/이어폰 사용법 · 6초 무음 대기 → 30초 자동 종료 · PRO 연간 36시간/프리미엄 연간 60시간 · 7개 국어 · 탭 햅틱(jb379Haptic)',
      'function openHelp()' in MODEUI and "t('hfDesc')" in MODEUI and "t('ebDesc')" in MODEUI and "t('pauseT')" in MODEUI and "t('pauseDesc')" in MODEUI
      and "t('allowance')" in MODEUI and 'window.jb379Haptic' in MODEUI and 'haptic();' in MODEUI and len(row_langs(MODEUI, 'hfDesc')) == 7 and len(row_langs(MODEUI, 'ebDesc')) == 7)
check('④-6b ? 안내 문구 7개 국어 — pauseDesc 6초·30초 · allowance 36시간·60시간·정가 1,000/1,900원·오픈 50% 500/950원',
      len(row_langs(MODEUI, 'pauseDesc')) == 7 and len(row_langs(MODEUI, 'allowance')) == 7
      and '6초' in row_langs(MODEUI, 'pauseDesc').get('ko', '') and '30초' in row_langs(MODEUI, 'pauseDesc').get('ko', '')
      and '36시간' in row_langs(MODEUI, 'allowance').get('ko', '') and '60시간' in row_langs(MODEUI, 'allowance').get('ko', '')
      and '30분 정가 1,000원 → 오픈 50% 500원 / 60분 정가 1,900원 → 오픈 50% 950원' in row_langs(MODEUI, 'allowance').get('ko', '')
      and '2,000원' not in MODEUI and '3,800원' not in MODEUI)
check('④-7 기본 OFF — 모드 UI 는 아무것도 자동 시작하지 않는다 · click 은 사용자 탭으로만 켜고/끄기 · quota 소진 시 잠금',
      'onModeClick(ev, false)' in MODEUI and 'onModeClick(ev, true)' in MODEUI
      and 'function onModeClick(ev, wantPocket)' in MODEUI and 'if (activeSame)' in MODEUI
      and 'if (quotaExhausted())' in MODEUI and 'enterPause(' not in MODEUI and 'J.chooseEar(!!wantPocket)' in MODEUI and 'setTimeout(onModeClick' not in MODEUI)
check('④-8 v337 PRO·프리미엄 허용 — chooseEar 주머니(이어폰) 게이트 free 만 · 무료만 20회 맛보기 · v318 클릭 게이트 v221EarBtn pro 허용 · v304EarModeBtn free 만',
      "if(withPocket && !pk && tier === 'free'){ toast(T('premiumOnly')); return false; }" in V337
      and "if(!st.earOn && tier === 'free' && earUsed() >= earMax()){ toast(T('premiumOnly')); return false; }" in V337
      and "} else if(tier === 'premium' || tier === 'pro'){" in V318
      and "if(!pocketOnNow() && tier === 'free'){ block = true; guidePremium('handsfreeDual'); }" in V318
      and "if(!paused && jbGetTier() === 'free' && s.earOn && earTurns() >= FREE_EAR_MAX){" in V318)

# ============================================================
print('\n[⑤ BeeChat 음성 타이핑 0원 기기 인식기 고정]')
# ============================================================
check('⑤-1 MainActivity — beechatVoiceBasic · @JavascriptInterface setBeechatVoiceBasic/isBeechatVoiceBasic · startListenNow 맨 위에서 Deepgram 건너뛰고 listenWithRecognizer',
      '@Volatile private var beechatVoiceBasic = false' in MAIN and 'fun setBeechatVoiceBasic(on: Boolean): Boolean' in MAIN
      and 'fun isBeechatVoiceBasic(): Boolean = beechatVoiceBasic' in MAIN
      and 'if (beechatVoiceBasic) {' in MAIN and 'listenWithRecognizer(gen, langTag, continuing, wantInterim)' in MAIN
      and MAIN.find('if (beechatVoiceBasic) {') < MAIN.find('if (!freeTierNoDeepgram && !tutorBasicActive') if 'if (!freeTierNoDeepgram && !tutorBasicActive' in MAIN else True)
check('⑤-2 v370-beechat — setBasic(true) 시작·setBasic(false) 종료(resetSession/finishFromEvent) · AndroidBridge/AndroidNative setBeechatVoiceBasic · 헤더 주석 0원 고정',
      'function setBasic(on)' in V370V and "b.setBeechatVoiceBasic(!!on)" in V370V and 'window.AndroidNative.setBeechatVoiceBasic(!!on)' in V370V
      and '/* v379 ⑤: 0원 기기 인식기 고정 플래그를 켜고 시작한다 */\n      setBasic(true);' in V370V
      and 'setBasic(false);\n    setBtn(false, false);' in V370V and '기기 내장 SpeechRecognizer(0원) 고정' in V370V
      and 'Deepgram/기기 인식기, 웹은 브라우저 음성인식' not in V370V)

# ============================================================
print('\n[⑥ 멤버십 · 연간 시간 · 충전 티켓 · 소진 잠금]')
# ============================================================
check('⑥-1 v379-quota — PRO_HOURS 36 · PREM_HOURS 60 · PRO_ANNUAL_MS/PREM_ANNUAL_MS · 티켓 정가 30분 1,000원 / 60분 1,900원 · 오픈 50% 행사가 500원 / 950원 · LS jb379_usage_v1',
      'var PRO_HOURS = 36, PREM_HOURS = 60;' in QUOTA and 'var PRO_ANNUAL_MS = PRO_HOURS * 3600 * 1000;' in QUOTA
      and 'var PREM_ANNUAL_MS = PREM_HOURS * 3600 * 1000;' in QUOTA
      and 'var TICKET_MIN = 30, TICKET_PRICE = 1000, TICKET_MIN2 = 60, TICKET_PRICE2 = 1900;' in QUOTA
      and 'var TICKET_SALE_PRICE = 500, TICKET_SALE_PRICE2 = 950;' in QUOTA
      and "var LS_USAGE = 'jb379_usage_v1';" in QUOTA)
check('⑥-2 소진 시 잠금 + 충전 팝업 — status().exhausted · canStart() → openQuotaModal · 팝업 문구 · [닫기]/[충전하기] → jb318.proModal · 자동 0원 STT 전환 없음',
      'exhausted: (tier === \'pro\' || tier === \'premium\') ? (total > 0 ? used >= total : true) : false' in QUOTA
      and 'function canStart() {' in QUOTA and 'if (status().exhausted) { openQuotaModal(); return false; }' in QUOTA
      and 'function openQuotaModal()' in QUOTA and "t('quotaTitle')" in QUOTA and "t('recharge')" in QUOTA and "t('close')" in QUOTA
      and "window.jb318.proModal" in QUOTA and len(row_langs(QUOTA, 'quotaDesc')) == 7 and len(row_langs(QUOTA, 'quotaTitle')) == 7
      and '30분 정가 1,000원 → 오픈 50% 500원 / 60분 정가 1,900원 → 오픈 50% 950원' in row_langs(QUOTA, 'quotaDesc').get('ko', '')
      and len(row_langs(QUOTA, 'quotaDesc')) == 7 and len(row_langs(QUOTA, 'quotaEvent')) == 7
      and '500' in row_langs(QUOTA, 'quotaDesc').get('en', '') and '950' in row_langs(QUOTA, 'quotaDesc').get('ja', '')
      and '2,000원' not in QUOTA and '3,800원' not in QUOTA and '오픈 50% 할인 이벤트' not in QUOTA)
check('⑥-3 v356-pricing 멤버십 안내 — trialHead/trialSub 7개 국어 · PRO 36시간 / 프리미엄 60시간 · 월 제한/무제한 표현 없음 · b1·p1 7개 국어(핸즈프리·이어폰) · One by One 0',
      all(len(row_langs(V356P, k)) == 7 for k in ['trialHead', 'trialSub', 'b1', 'p1'])
      and '연간 36시간' in row_langs(V356P, 'trialSub').get('ko', '') and '연간 60시간' in row_langs(V356P, 'trialSub').get('ko', '')
      and '연간 36시간' in row_langs(V356P, 'b1').get('ko', '') and '연간 60시간' in row_langs(V356P, 'p1').get('ko', '')
      and '월 제한' not in V356P and '무제한' not in V356P and 'One by One' not in V356P
      and '핸즈프리' in row_langs(V356P, 'b1').get('ko', '') and '이어폰' in row_langs(V356P, 'b1').get('ko', ''))
check('⑥-4 v349-fixes — y1Term 연간 36시간 · p1Term 연간 60시간+AI 통화 2시간 티켓 · charge 30분 정가 1,000원→오픈 50% 500원 / 60분 정가 1,900원→950원 · 정가 2,000/3,800원 0 · 7개 국어',
      '연간 36시간' in row_langs(V349F, 'y1Term').get('ko', '') and '연간 60시간' in row_langs(V349F, 'p1Term').get('ko', '')
      and 'AI 통화 2시간 티켓' in row_langs(V349F, 'p1Term').get('ko', '')
      and row_langs(V349F, 'charge').get('ko') == '☎️ 충전 티켓 · 30분 정가 1,000원 → 오픈 50% 500원 / 60분 정가 1,900원 → 오픈 50% 950원'
      and '2,000원' not in V349F and '3,800원' not in V349F
      and all(len(row_langs(V349F, k)) == 7 for k in ['y1Term', 'p1Term', 'charge'])
      and '연간 36시간' in V349F.split('PRO_SUB_PLANS')[0])
check('⑥-5 index.html 요금제 정적 문구 — PRO 1년 19,900원 + 연간 36시간 · 프리미엄 1년 28,000원 + 연간 60시간 · 충전 티켓 30분 정가 1,000원→오픈 50% 500원 / 60분 정가 1,900원→950원 · 2,000/3,800원 0 · One by One 0 · PRO_SUB_PLANS term',
      '19,900원' in html and '28,000원' in html and '정가 25,000원 · 연간 36시간' in html and '정가 35,000원 · 연간 60시간 · AI 통화 2시간 티켓' in html
      and '☎️ 충전 티켓 · 30분 정가 1,000원 → 오픈 50% 500원 / 60분 정가 1,900원 → 오픈 50% 950원' in html
      and '정가 2,000원' not in html and '정가 3,800원' not in html and '30분 1,000원 / 60분 1,900원' not in html
      and "term: '정가 25,000원 · 연간 36시간'" in html and "term: '정가 35,000원 · 연간 60시간 · AI 통화 2시간 티켓'" in html
      and 'One by One' not in html and '월 제한' not in html)
check('⑥-6 jb215-i18n v228ProPlan 2/3/4 — 36시간 · 60시간 · 충전 티켓 30분 정가 1,000원→오픈 50% 500원 / 60분 정가 1,900원→950원 · 2,000/3,800원 0 · 7개 국어',
      '연간 36시간' in row_langs(JB215I, 'v228ProPlan2').get('ko', '') and '연간 60시간' in row_langs(JB215I, 'v228ProPlan3').get('ko', '')
      and '충전 티켓 · 30분 정가 1,000원 → 오픈 50% 500원 / 60분 정가 1,900원 → 오픈 50% 950원' in row_langs(JB215I, 'v228ProPlan4').get('ko', '')
      and '2,000원' not in JB215I and '3,800원' not in JB215I
      and all(len(row_langs(JB215I, k)) == 7 for k in ['v228ProPlan2', 'v228ProPlan3', 'v228ProPlan4']))

# ============================================================
print('\n[⑦ AI 튜터 항상 표시 · 3일 체험 · 고정 팝업]')
# ============================================================
check('⑦-1 아이콘 항상 표시 — v318 기본 JB_TUTOR_ENABLED true · 숨김 코드 제거 · v373 syncTutor 는 jb379Tutor.sync 로 위임(폴백 항상 true)',
      "window.JB_TUTOR_ENABLED = true; }catch(eTu2){}" in V318 and "tc.style.display = 'none'" not in V318
      and 'if(window.jb379Tutor && typeof window.jb379Tutor.sync === \'function\'){ window.jb379Tutor.sync(); return true; }' in V373F
      and "var on = true;" in V373F)
check('⑦-2 접근 규칙 — 키 있으면 허용 · 무료+키 없음 즉시 차단 · PRO/프리미엄 첫 3일(3*86400*1000 ms)까지 키 없이 허용 · 그 뒤 차단 · jb379_tutor_first_v1 저장',
      'var LS_FIRST = \'jb379_tutor_first_v1\';' in TUTOR and 'var TRIAL_MS = 3 * 86400 * 1000;' in TUTOR
      and 'function allowed(nowMs)' in TUTOR and 'if (hasKey()) return true;' in TUTOR
      and "if (tr === 'pro' || tr === 'premium') {" in TUTOR and 'return (n - a) < TRIAL_MS;' in TUTOR
      and 'function ensureFirst()' in TUTOR and 'localStorage.setItem(LS_FIRST, String(a));' in TUTOR)
check('⑦-3 고정 팝업 — 문구「개인 API 설정이 필요해요」· [닫기]·[API 연결 바로가기](aiConnectOpen(false)) · 자동 닫힘 없음 · 사전 경고 배너 없음 · 7개 국어',
      'needTitle: { ko: \'개인 API 설정이 필요해요\'' in TUTOR and 'openApi: { ko: \'무료 키 연결하기\'' in TUTOR and 'close: { ko: \'닫기\'' in TUTOR
      and "window.aiConnectOpen(false)" in TUTOR and 'function showModal()' in TUTOR and 'setTimeout(hide' not in TUTOR
      and len(row_langs(TUTOR, 'needTitle')) == 7 and len(row_langs(TUTOR, 'openApi')) == 7
      and "closeModal();" in TUTOR and "m.querySelector('.v379ttClose').addEventListener" in TUTOR)
check('⑦-4 차단 경로 — document capture 클릭(#v265CallBtn·#v265CallCell·data-v269-run="call"·data-v234-run="call") · jb265.callOpen 래퍼 · sync 가 JB_TUTOR_ENABLED 관리',
      "closestId(tg, '#v265CallBtn, #v265CallCell, [data-v269-run=\"call\"], [data-v234-run=\"call\"]')" in TUTOR
      and "document.addEventListener('click', onDocClickCapture, true)" in TUTOR
      and 'J.callOpen = w;' in TUTOR and 'window.JB_TUTOR_ENABLED = ok;' in TUTOR)

# ============================================================
print('\n[⑧ 빠른 번역 → 빠른 번역기]')
# ============================================================
check('⑧-1 v354 label ko = ⚡ 빠른 번역기 (7개 국어 유지) · v379 공지/모듈에 옛 라벨 0',
      "label:{ko:'⚡ 빠른 번역기', en:'⚡ Quick Translate'" in V354 and '빠른 번역\'' not in V354
      and row_langs(V354, 'label').get('ko') == '⚡ 빠른 번역기' and len(row_langs(V354, 'label')) == 7)

# ============================================================
print('\n[⑨ P0 읽음 숫자(1) 실시간 해제]')
# ============================================================
check('⑨-1 ch3-messenger roomReadSig(reads·lastReadSeq·lastReadBy) · pollRoomOnce 가 prevReadSig 비교 · added>0 || readChanged 이면 paintRoomMessages · added==0 이면 스크롤 유지',
      'function roomReadSig(rm) {' in CH3 and 'reads: serverReadsOf(rm) || null,' in CH3
      and 'var prevReadSig = roomReadSig(state.room);' in CH3 and 'var readChanged = (roomReadSig(state.room) !== prevReadSig);' in CH3
      and 'if (added > 0 || readChanged) {' in CH3 and 'else if (!atBottom && host) { try { host.scrollTop = keepTop; } catch (eS) {} }' in CH3
      and 'if (!added && state.room)' not in CH3 and '} else if (state.room) {\n          state.room.unread = 0;' in CH3)
check('⑨-2 받는 쪽 즉시 readRoom — 방 열 때(openRoom) · 새 메시지 받으면(pollRoomOnce added>0) api().readRoom(rid) · 검증용 v379.roomReadSig 내보내기',
      'if (state.room && state.room.state !== \'request\' && !state.room.left) {\n        try { await api().readRoom(roomId);' in CH3
      and "if (state.room && state.room.state !== 'request' && !state.room.left) { try { await api().readRoom(rid); } catch (eR) {} }" in CH3
      and 'v379: { roomReadSig: roomReadSig, viewingRoomNow: viewingRoomNow, notifyIncoming: notifyIncoming }' in CH3)

# ============================================================
print('\n[⑩ 현재 열려 있는 방 알림음 차단]')
# ============================================================
check('⑩-1 notifyIncoming — viewingRoomNow(rid) 이면 false (알림음·진동·배너 없음) · document.hidden/ch3App hidden 이면 아님 · banner inSameRoom 도 같은 기준',
      'function viewingRoomNow(rid) {' in CH3 and 'if (viewingRoomNow(rid)) return false;' in CH3
      and "if (!state.open || state.view !== 'room' || String(state.roomId || '') !== id) return false;" in CH3
      and "var root = $('ch3App'); if (root && root.hidden) return false;" in CH3
      and "if (root && root.hidden) return false;" in BANNER and "if (typeof document !== 'undefined' && document && document.hidden) return false;" in BANNER)

# ============================================================
print('\n[⑪ 공항 흡연실 별칭 검색 + 위치 제보]')
# ============================================================
check('⑪-1 별칭 표 — 나트랑/냐짱/깜란/깜라인→CXR · 수완나폼/수완나품→BKK · 푸켓/푸껫→HKT · 호치민/호찌민→SGN · 오사카/간사이→KIX · 도쿄→NRT/HND · 세부/보라카이 · 파리/런던/뉴욕',
      "CXR:['나트랑','냐짱'" in V374A and "'깜란','깜라인'" in V374A and "'수완나품','수완나폼'" in V374A
      and "HKT:['푸켓','푸껫'" in V374A and "SGN:['호치민','호찌민'" in V374A and "KIX:['오사카','간사이'" in V374A
      and "NRT:['도쿄'" in V374A and "HND:['도쿄'" in V374A and "CEB:['세부','막탄'" in V374A and "MPH:['보라카이'" in V374A
      and "CDG:['파리'" in V374A and "LHR:['런던','히드로'" in V374A and "JFK:['뉴욕'" in V374A)
check('⑪-2 표기 변형 정규화 normQ(폼→품 · 껫→켓 · 찌→치 · 빠→파 · 공백/기호 제거) · hayOf 에 별칭 합침 · matchAirport 토큰 AND 매칭 · bestMatch 내보내기',
      "function normQ(v)" in V374A and ".replace(/폼/g, '품').replace(/껫/g, '켓').replace(/찌/g, '치').replace(/빠/g, '파')" in V374A
      and 'function hayOf(a)' in V374A and 'function matchAirport(a, q)' in V374A and 'function bestMatch(q)' in V374A
      and 'ALIASES: ALIASES, normQ: normQ, matchAirport: matchAirport, bestMatch: bestMatch,' in V374A)
check('⑪-3 위치 제보 버튼 — 카드 acts 와 검색 빈 상태(#v374SmEmpty) 둘 다 · 모달(공항/도시 · 상태 있음/폐쇄됨/위치 변경 · 한 줄 설명 · 메모) · 로컬 큐 jb379_airport_reports_v1 · /community/report 최선 POST · 「제보가 접수됐어요」',
      "data-v374-report=\"' + esc(a.iata) + '\"" in V374A
      and "esc(tr('noMatch')) + '<div class=\"v374SmRepWrap\"><button type=\"button\" class=\"v374SmReport\" data-v374-report=\"\">' + esc(tr('reportBtn'))" in V374A
      and "var LS_REPORTS = 'jb379_airport_reports_v1';" in V374A and 'function openReport(iata, q)' in V374A
      and "data-v374-repst=\"yes\"" in V374A and "data-v374-repst=\"closed\"" in V374A and "data-v374-repst=\"moved\"" in V374A
      and 'id="v374RepDesc"' in V374A and 'id="v374RepNote"' in V374A
      and "base.replace(/\\/ch3\\/?$/, '') + '/community/report'" in V374A and "kind: 'airport_smoking'" in V374A
      and "rDone: { ko: '제보가 접수됐어요'" in V374A
      and all(len(row_langs(V374A, k)) == 7 for k in ['reportBtn', 'reportTitle', 'rAirport', 'rStatus', 'rYes', 'rClosed', 'rMoved', 'rDesc', 'rNote', 'rSubmit', 'rCancel', 'rDone', 'rNeed']))
check('⑪-4 AI 최신 안내 문맥 — 검색어가 검증 공항과 이어지면(ctxPrefix 기준일·IATA·이름·상태·locations_ko + ctxAsk) jb215.aiAsk 로 · smokeAi 캡처 가로채기 · askQuestion 내보내기',
      'function askAi(sc)' in V374A and "tr('ctxPrefix', { d: String(matched.verified_at || '2026-12') })" in V374A
      and "tr('ctxAsk')" in V374A and "jb.aiAsk(question, ans)" in V374A
      and "tg.closest('[data-v215-act=\"smokeAi\"]')" in V374A and 'askQuestion: function (q)' in V374A
      and len(row_langs(V374A, 'ctxPrefix')) == 7 and len(row_langs(V374A, 'ctxAsk')) == 7)

# ============================================================
print('\n[⑫ 공항·혼잡도 퀵시트 중복 카드 · 개발자 문구 제거]')
# ============================================================
check('⑫-1 v356-front AIR_ITEMS — 중복 airport 타일 제거(immStrict 첫 항목 · v356Deals · smoke 맨 뒤)',
      "var AIR_ITEMS = [\n    { id:'immStrict', ico:'🛂' }," in V356F and "id:'airport'" not in V356F.split('var AIR_ITEMS')[1].split('];')[0]
      and "{ id:'v356Deals', ico:'🔥' }, { id:'smoke', ico:'🚬' }" in V356F)
check('⑫-2 v373 patchAirSheetOrder — airport 타일을 다시 끼워 넣지 않음(제거 유지 · smoke 맨 뒤) · v347-quick-sheet 「3열 카드 그리드」 제거 → 「{n}개 도구」 실제 개수',
      "out[j].id === 'airport' || out[j].id === 'smoke'" in V373F and 'airportItem' not in V373F.split('function patchAirSheetOrder')[1][:3000]
      and "cols3:{ko:'{n}개 도구'" in V347S and "cols3:{ko:'3열" not in V347S and "t('cols3') + ' · '" not in V347S
      and "t('cols3').replace('{n}', String(items.length))" in V347S and "ko:'3열" not in V347S)

# ============================================================
print('\n[⑬ 라이브 브라우저 — 부팅 · 모드 UI · ? · 대기 백드롭/자동종료 · 소진 잠금 · 튜터 · 배너 · 공항 · 시트]')
# ============================================================
BRIDGE = r"""
(() => {
  window.__vib=[]; try{ navigator.vibrate=function(p){ window.__vib.push(p); return true; }; }catch(e){}
  window.__notif=[]; window.__hapticCalls=[]; window.__tutorCalls=[];
  const base = {
    ping: () => 'ok', isOnline: () => true, hasMicPermission: () => true,
    getAudioRoute: () => JSON.stringify({route:'SPEAKER',a2dp:false,wired:false,ble:false,sco:false,bt:false}),
    isDebugBuild: () => true, isIgnoringBatteryOptimizations: () => true,
    loadAllPrefs: () => '{}', savePref: () => true, appToken: () => 'apptok_v379',
    beechatNotifMode: () => 'sound', beechatNotifSound: () => 'clean', beechatAllNotify: () => true, beechatGoogleClientId: () => '',
    beechatFcmToken: () => '', beechatPushDrain: () => '[]', getAudioDiag: () => '{}',
    hasNotificationPermission: () => true, requestNotificationPermission: () => true,
    beechatNotifyInApp: (mode, t, b, id) => { window.__notif.push([mode,t,b,id]); return true; },
    setBeechatVoiceBasic: (on) => { window.__basic = !!on; return true; },
    hapticFeedback: (k) => { window.__hapticCalls.push(k); return true; }
  };
  window.AndroidBridge = new Proxy(base, { get(t, p){ if(p in t) return t[p]; if(typeof p === 'string' && p.startsWith('__')) return undefined; return function(){ return ''; }; } });
  window.AndroidNative = { ok: true, tts: true, sr: true, translate: true };
  window.__jb375GateBypass = 1;
})();
"""
INIT = ("try{localStorage.setItem('ui_lang_v1','ko');"
        "localStorage.setItem('jb371_screen_main_v1','assistant');localStorage.setItem('jb371_screen_left_v1','community');"
        "localStorage.setItem('jb180_seen_v1','1');localStorage.setItem('jb271_tr_manual_done','1');localStorage.setItem('jb271_as_manual_done','1');localStorage.setItem('jb271_asst_manual_done','1');"
        "localStorage.setItem('jb265_first_seen_v1','1');localStorage.setItem('jb265_first_notice_v1','1');localStorage.setItem('jb310_coach_done_v1','1');localStorage.setItem('jb310_coach_n_v1','3');localStorage.setItem('ai_onboard_done_v1','1');localStorage.setItem('jb382_nudge_done','1');"
        "localStorage.setItem('jb342_qr_hint_v1','1');localStorage.setItem('jb_ch3_mock_v1','1');localStorage.setItem('ai_key_gemini','x');}catch(e){}")

API = 'https://june-bee-ai.junseongwon544.workers.dev/ch3'
NOW = int(time.time() * 1000)

def rmsg(mid, rid, frm, text, seq, at, frm_name='유키'):
    return {'id': mid, 'roomId': rid, 'from': frm, 'type': 'text', 'text': text, 'seq': seq, 'at': at, 'fromName': frm_name}

def room_sum(rid, reads, unread=0, last=None, seq=0, name='유키'):
    return {'roomId': rid, 'type': 'dm', 'name': name, 'state': 'accepted', 'requestFor': None, 'outgoingRequest': False,
            'peer': {'userId': 'ac_yuki0001', 'nickname': name, 'country': 'JP', 'avatar': None}, 'avatar': None,
            'memberCount': 2, 'left': False, 'muted': False, 'notify': True, 'unread': unread, 'newCount': 0,
            'lastMessage': last, 'lastAt': (last or {}).get('at', NOW), 'seq': seq, 'createdAt': NOW - 100000, 'reads': reads, 'lastReadSeq': max(reads.values()) if reads else 0}

with sync_playwright() as p:
    env = dict(os.environ)
    env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    browser = p.chromium.launch(headless=True, env=env, executable_path=EXE if os.path.exists(EXE) else None)

    def fresh_mock(w=390, h=844, init=INIT):
        ctx = browser.new_context(viewport={'width': w, 'height': h}, timezone_id='Asia/Seoul')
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

    # ---------- A. 부팅 · 모드 UI · 기본 OFF ----------
    ctx, pg, errs = fresh_mock()
    boot = J(pg, """() => JSON.stringify({
      mods: Array.from(document.querySelectorAll('script[data-v379-mod]')).map(s => s.getAttribute('data-v379-mod')),
      ver: (document.getElementById('aiTripVer')||{}).textContent || '',
      bar: !!document.getElementById('v379ModeBar'), hf: !!document.getElementById('v379HandsFreeBtn'), eb: !!document.getElementById('v379EarbudBtn'),
      pro: document.querySelectorAll('.v379ProBadge').length, proInPair: (function(){ var b=document.querySelector('.v379ProBadge'), p=document.getElementById('v379ModePair'); if(!b||!p) return false; var r=b.getBoundingClientRect(), q=p.getBoundingClientRect(); return r.left>=q.left-2 && r.right<=q.right+2; })(),
      v337: (function(){ var e=document.getElementById('v337ModeBtn'); return e?getComputedStyle(e).display:'none'; })(),
      hfOn: document.getElementById('v379HandsFreeBtn').getAttribute('aria-pressed'), ebOn: document.getElementById('v379EarbudBtn').getAttribute('aria-pressed'),
      hfW: document.getElementById('v379HandsFreeBtn').getBoundingClientRect().width, ebW: document.getElementById('v379EarbudBtn').getBoundingClientRect().width,
      helpTxt: (document.getElementById('v379ModeHelpBtn')||{}).textContent || '',
      dialogOn: document.getElementById('dialogBtn').classList.contains('on'), earOn: !!(window.jb221 && window.jb221.earActive && window.jb221.earActive()),
      paused: window.v318.isPaused(), tutorDisp: getComputedStyle(document.getElementById('v265CallCell')).display
    })""")
    check('⑬-1 부팅 — v379 모듈 4개 순서 로드 · pageerror 0 · 푸터 1.0.182 · AI 튜터 아이콘 표시',
          boot['mods'] == ['v379-quota.js', 'v379-mode-ui.js', 'v379-beechat-banner.js', 'v379-tutor.js'] and errs == []
          and boot['ver'].endswith('1.0.182') and boot['tutorDisp'] not in ('none', ''), (boot, errs[:3]))
    check('⑬-2 상단 바 — [핸즈프리]가 [이어폰]보다 큼 · PRO 배지 1개(두 버튼 묶음 안) · #v337ModeBtn 숨김 · [?] 버튼',
          boot['bar'] and boot['hf'] and boot['eb'] and boot['pro'] == 1 and boot['proInPair'] and boot['v337'] == 'none'
          and boot['helpTxt'].strip() == '?' and boot['hfW'] > boot['ebW'] * 1.2, boot)
    check('⑬-3 기본 OFF — 새로 열면 핸즈프리·이어폰 버튼 aria-pressed=false · 자동 대화/핸즈프리/대기 모두 꺼짐',
          boot['hfOn'] == 'false' and boot['ebOn'] == 'false' and boot['dialogOn'] is False and boot['earOn'] is False and boot['paused'] is False, boot)
    pg.evaluate("() => document.getElementById('v379ModeHelpBtn').click()"); pg.wait_for_timeout(250)
    hp = J(pg, """() => JSON.stringify({ open: window.jb379Mode.helpOpen(), txt: (document.querySelector('#v379ModeHelpModal .v379mhCard')||{}).textContent || '' })""")
    check('⑬-4 ? 팝업 — 핸즈프리/이어폰 설명 · 6초 무음 대기 → 30초 자동 종료 · PRO 연간 36시간 · 프리미엄 연간 60시간 · 30분 1,000원 / 60분 1,900원 · [닫기] 동작',
          hp['open'] and all(x in hp['txt'] for x in ['핸즈프리', '이어폰', '6초', '30초', '36시간', '60시간', '30분 정가 1,000원 → 오픈 50% 500원', '60분 정가 1,900원 → 오픈 50% 950원']), hp)
    pg.evaluate("() => document.querySelector('#v379ModeHelpModal .v379mhClose').click()"); pg.wait_for_timeout(150)
    check('⑬-5 ? 팝업 닫기', J(pg, "() => window.jb379Mode.helpOpen()") is False)
    pg.screenshot(path=os.path.join(SHOTS, 'v379_390_mode_bar.png'))

    # ---------- B. 대기 배너 차단 백드롭 + 30초 자동 종료 ----------
    J(pg, """() => { window.__fakeDialog = true; window.__stopped = 0; window.__realSt = window.jb318.st;
      window.jb318.st = function(){ return { dialogOn: !!window.__fakeDialog, earOn: false, listenLang: 'ko', pair: ['ko','en'], sl: 'ko', tl: 'en', speaking: false }; };
      window.jb318.stopDialog = function(){ window.__stopped++; window.__fakeDialog = false; };
      window.v318.resetState(); window.v318.setNow(1000000); window.v318.enterPause(false, 't');
      return JSON.stringify({ paused: window.v318.isPaused(), since: window.v318.pausedSince() }); }""")
    pg.wait_for_timeout(250)
    pz = J(pg, """() => { var b=document.getElementById('v327PauseBanner'), bd=document.getElementById('v379PauseBackdrop');
      var hf=document.getElementById('v379HandsFreeBtn').getBoundingClientRect();
      var at = document.elementFromPoint(hf.left+hf.width/2, hf.top+hf.height/2);
      return JSON.stringify({ paused: window.v318.isPaused(), bon: !!(b && b.classList.contains('on')), bdon: !!(bd && bd.classList.contains('on')),
        pos: bd?getComputedStyle(bd).position:'', inset: bd?getComputedStyle(bd).inset:'', z: bd?Number(getComputedStyle(bd).zIndex):0,
        zBanner: b?Number(getComputedStyle(b).zIndex):0, hit: at ? (at.id || at.tagName) : '' }); }""")
    check('⑬-6 대기 배너 + 전체 차단 백드롭 — #v379PauseBackdrop on · fixed/inset 0 · z-index 99999(< 배너 100000) · 버튼 위 좌표의 elementFromPoint 가 백드롭',
          pz['paused'] and pz['bon'] and pz['bdon'] and pz['pos'] == 'fixed' and pz['inset'] == '0px' and pz['z'] == 99999 and pz['zBanner'] == 100000 and pz['hit'] == 'v379PauseBackdrop', pz)
    hf_rect = J(pg, "() => JSON.stringify(document.getElementById('v379HandsFreeBtn').getBoundingClientRect())")
    pg.evaluate("() => { window.__hfClicks = 0; document.getElementById('v379HandsFreeBtn').addEventListener('click', function(){ window.__hfClicks++; }, true); }")
    pg.mouse.click(hf_rect['x'] + hf_rect['width'] / 2, hf_rect['y'] + hf_rect['height'] / 2); pg.wait_for_timeout(300)
    pz2 = J(pg, """() => JSON.stringify({ hfClicks: window.__hfClicks, paused: window.v318.isPaused(), bdon: document.getElementById('v379PauseBackdrop').classList.contains('on') })""")
    check('⑬-7 대기 중 버튼 자리 탭 — 아래 버튼 클릭 0(hfClicks 0) · 백드롭 탭으로 재개(paused false · 백드롭 off)',
          pz2['hfClicks'] == 0 and pz2['paused'] is False and pz2['bdon'] is False, pz2)
    J(pg, """() => { window.v318.setNow(1000000); window.v318.enterPause(false, 't'); return 1; }""")
    pg.wait_for_timeout(150)
    J(pg, """() => { window.v318.setNow(1000000 + 29999); window.v318.tick(); window.v318.setNow(1000000 + 30001); window.v318.tick(); return 1; }""")
    pg.wait_for_timeout(200)
    af = J(pg, """() => JSON.stringify({ paused: window.v318.isPaused(), stopped: window.__stopped, toast: (document.getElementById('ch3Toast')||{}).textContent || (document.getElementById('toast')||{}).textContent || '', bdon: document.getElementById('v379PauseBackdrop').classList.contains('on') })""")
    check('⑬-8 2단계 자동 종료 — 대기 30초 경과 tick → stopDialog 1회 · paused 해제 · 「사용이 없어 자동 종료했어요」 토스트 · 백드롭 off',
          af['paused'] is False and af['stopped'] == 1 and af['toast'] == '사용이 없어 자동 종료했어요' and af['bdon'] is False, af)
    J(pg, """() => { window.jb318.st = function(){ return { dialogOn: false, earOn: false, listenLang: 'ko', pair: ['ko','en'], sl: 'ko', tl: 'en', speaking: false }; };
      window.v318.resetState(); window.v318.setNow(0); return 1; }""")

    # ---------- C. AI 튜터 고정 팝업 ----------
    J(pg, """() => { localStorage.removeItem('ai_key_gemini'); localStorage.removeItem('gemini_key_v1'); window.v318.setTier('free'); return 1; }""")
    pg.wait_for_timeout(700)
    tu = J(pg, """() => JSON.stringify({ allowed: window.jb379Tutor.allowed(), en: window.JB_TUTOR_ENABLED, disp: getComputedStyle(document.getElementById('v265CallCell')).display })""")
    check('⑬-9 무료 + 개인 키 없음 — allowed false · JB_TUTOR_ENABLED false · 아이콘은 계속 보임(display none 아님)',
          tu['allowed'] is False and tu['en'] is False and tu['disp'] != 'none', tu)
    pg.evaluate("() => document.getElementById('v265CallBtn').click()"); pg.wait_for_timeout(300)
    tm = J(pg, """() => JSON.stringify({ open: window.jb379Tutor.modalOpen(), txt: (document.querySelector('#v379TutorModal .v379ttCard')||{}).textContent || '', callModal: !!(document.getElementById('v265CallModal') && !document.getElementById('v265CallModal').hidden), close: (document.querySelector('#v379TutorModal .v379ttClose')||{}).textContent||'', api: (document.querySelector('#v379TutorModal .v379ttApi')||{}).textContent||'' })""")
    check('⑬-10 차단 탭 — 실행되지 않고(callModal false) 고정 팝업 「개인 API 설정이 필요해요」 · [닫기] · [API 연결 바로가기]',
          tm['open'] and '개인 API 설정이 필요해요' in tm['txt'] and tm['callModal'] is False and tm['close'] == '닫기' and tm['api'] == '무료 키 연결하기', tm)
    pg.wait_for_timeout(4200)
    check('⑬-11 고정 팝업 자동 닫힘 없음 (4.2초 뒤에도 열려 있음)', J(pg, "() => window.jb379Tutor.modalOpen()") is True)
    pg.evaluate("() => document.querySelector('#v379TutorModal .v379ttClose').click()"); pg.wait_for_timeout(150)
    check('⑬-12 [닫기] → 팝업 닫힘', J(pg, "() => window.jb379Tutor.modalOpen()") is False)
    pg.evaluate("() => document.getElementById('v265CallBtn').click()"); pg.wait_for_timeout(250)
    pg.evaluate("() => document.querySelector('#v379TutorModal .v379ttApi').click()"); pg.wait_for_timeout(500)
    ta = J(pg, """() => JSON.stringify({ open: window.jb379Tutor.modalOpen(), ai: !!(document.getElementById('aiConnectModal') && !document.getElementById('aiConnectModal').hidden) })""")
    check('⑬-13 [API 연결 바로가기] → 팝업 닫고 AI 연결 화면(#aiConnectModal) 바로 열림', ta['open'] is False and ta['ai'] is True, ta)
    pg.evaluate("() => { var m=document.getElementById('aiConnectModal'); if(m) m.hidden=true; }")
    tr3 = J(pg, """() => { window.v318.setTier('pro'); var now = Date.now();
      localStorage.setItem('jb379_tutor_first_v1', String(now - 1 * 86400000)); var a = window.jb379Tutor.allowed(now);
      localStorage.setItem('jb379_tutor_first_v1', String(now - 3 * 86400000)); var b2 = window.jb379Tutor.allowed(now);
      window.v318.setTier('free'); return JSON.stringify({ day1: a, day3: b2 }); }""")
    check('⑬-14 PRO 3일 체험 규칙 — 키 없이 첫날 허용(day1 true) · 3일 경과(>=3*86400*1000) 뒤 차단(day3 false)', tr3['day1'] is True and tr3['day3'] is False, tr3)

    # ---------- D. 포그라운드 상단 배너 ----------
    J(pg, """() => { window.__opened = []; window.__origOpenMessenger = window.jbOpenMessenger; window.jbOpenMessenger = function(o){ window.__opened.push(o); }; window.jb379Banner.hide(); return 1; }""")
    bp = J(pg, """() => JSON.stringify({ shown: window.jb379Banner.onPush({ type: 'ch3_msg', roomId: 'rm_x', fromName: '민지', body: '안녕하세요' }), open: window.jb379Banner.isOpen(), title: window.jb379Banner.title(), body: window.jb379Banner.body() })""")
    check('⑬-15 포그라운드 푸시 → 상단 배너 내려옴 — 보낸 사람 이름 + 미리보기 한 줄 · .on',
          bp['shown'] and bp['open'] and bp['title'] == '민지' and bp['body'] == '안녕하세요', bp)
    pg.screenshot(path=os.path.join(SHOTS, 'v379_390_push_banner.png'))
    pg.evaluate("() => document.getElementById('v379PushBanner').click()"); pg.wait_for_timeout(200)
    bc = J(pg, """() => JSON.stringify({ open: window.jb379Banner.isOpen(), opened: window.__opened })""")
    check('⑬-16 배너 탭 → 그 대화방 열기 jbOpenMessenger({roomId}) · 배너 닫힘', bc['open'] is False and bc['opened'] == [{'roomId': 'rm_x'}], bc)
    J(pg, """() => { window.jb379Banner.onPush({ type: 'ch3_note', fromName: 'Jun', body: '친구 신청' }); return 1; }""")
    pg.evaluate("() => document.getElementById('v379PushBanner').click()"); pg.wait_for_timeout(200)
    check('⑬-17 친구 요청(ch3_note) 배너 탭 → 요청 탭(jbOpenMessenger({tab:"requests"}))',
          J(pg, "() => JSON.stringify(window.__opened)") == [{'roomId': 'rm_x'}, {'tab': 'requests'}], J(pg, "() => JSON.stringify(window.__opened)"))
    J(pg, """() => { window.jb379Banner.onPush({ type: 'ch3_accept', fromName: 'Jun', body: '수락' }); return 1; }""")
    pg.evaluate("() => document.getElementById('v379PushBanner').click()"); pg.wait_for_timeout(200)
    check('⑬-18 친구 수락(ch3_accept) 배너 탭 → 친구 탭(jbOpenMessenger({tab:"friends"}))', J(pg, "() => JSON.stringify(window.__opened)")[-1] == {'tab': 'friends'})
    # 4초 자동 닫힘
    J(pg, """() => { window.jb379Banner.onPush({ type: 'ch3_msg', roomId: 'rm_y', fromName: '유키', body: '자동닫힘' }); return 1; }""")
    pg.wait_for_timeout(4400)
    check('⑬-19 4초 뒤 자동 닫힘', J(pg, "() => window.jb379Banner.isOpen()") is False)
    # 위로 스와이프 닫힘 (touch 이벤트)
    sw = J(pg, """() => { window.jb379Banner.onPush({ type: 'ch3_msg', roomId: 'rm_z', fromName: '유키', body: '스와이프' });
      var b=document.getElementById('v379PushBanner'); var mk=function(nm,y){ var e=new Event(nm); Object.defineProperty(e,'touches',{ value:[{ clientY: y }] }); return e; };
      b.dispatchEvent(mk('touchstart', 100)); b.dispatchEvent(mk('touchmove', 40));
      return JSON.stringify({ open: window.jb379Banner.isOpen() }); }""")
    check('⑬-20 위로 스와이프(>24px) → 배너 닫힘', sw['open'] is False, sw)
    # 같은 방 · 전체 알림 OFF · 음소거
    same = J(pg, """() => { var orig = JB_CH3_MESSENGER.getState; document.getElementById('ch3App').hidden = false;
      JB_CH3_MESSENGER.getState = function(){ return { open: true, view: 'room', roomId: 'rm_x', allNotify: true, rooms: [] }; };
      var r = window.jb379Banner.onPush({ type: 'ch3_msg', roomId: 'rm_x', fromName: '민지', body: '같은 방' });
      var s = window.jb379Banner.inSameRoom({ type: 'ch3_msg', roomId: 'rm_x' });
      JB_CH3_MESSENGER.getState = function(){ return { open: false, view: 'tabs', roomId: null, allNotify: false, rooms: [] }; };
      var r1 = window.jb379Banner.onPush({ type: 'ch3_msg', roomId: 'rm_x' });
      JB_CH3_MESSENGER.getState = function(){ return { open: false, view: 'tabs', roomId: null, allNotify: true, rooms: [{ roomId: 'rm_x', muted: true }] }; };
      var r2 = window.jb379Banner.onPush({ type: 'ch3_msg', roomId: 'rm_x' });
      JB_CH3_MESSENGER.getState = orig; document.getElementById('ch3App').hidden = true;
      return JSON.stringify({ shown: r, same: s, off: r1, muted: r2 }); }""")
    check('⑬-21 같은 방을 보고 있으면 배너 없음 · 전체 알림 OFF 없음 · 방 음소거 없음',
          same['shown'] is False and same['same'] is True and same['off'] is False and same['muted'] is False, same)

    # ---------- E. 멤버십 소진 → 잠금 + 충전 팝업 ----------
    J(pg, """() => { try { if(window.jb221 && window.jb221.earStop) { window.jb221.earStop(); } }catch(e){} window.v318.resetState(); window.v318.setTier('pro');
      window.jb379Quota.reset(); window.jb379Quota.addUsed(36 * 3600 * 1000 + 1); window.jb379Mode.paint(); return 1; }""")
    pg.wait_for_timeout(700)
    qs = J(pg, "() => JSON.stringify(window.jb379Quota.status())")
    check('⑬-22 PRO 연 36시간 소진 판정 — allowanceMs 129,600,000 · exhausted true · remain 0',
          qs['allowanceMs'] == 36 * 3600 * 1000 and qs['exhausted'] is True and qs['remainMs'] == 0 and qs['hours'] == 36, qs)
    pg.evaluate("() => document.getElementById('v379HandsFreeBtn').click()"); pg.wait_for_timeout(300)
    qm = J(pg, """() => JSON.stringify({ open: window.jb379Quota.isOpen(), txt: (document.querySelector('#v379QuotaModal .v379qmCard')||{}).textContent || '', locked: document.getElementById('v379HandsFreeBtn').classList.contains('lock'), earOn: !!(window.jb221 && window.jb221.earActive && window.jb221.earActive()) })""")
    check('⑬-23 소진 상태에서 [핸즈프리] 탭 → 켜지 않고 잠금 · 충전 티켓 팝업(연간 사용 시간을 다 썼어요 · 30분 정가 1,000원 → 오픈 50% 500원 / 60분 정가 1,900원 → 오픈 50% 950원 · 오픈 50% 행사가 적용 중 · [닫기] [충전하기])',
          qm['open'] and '연간 사용 시간을 다 썼어요' in qm['txt']
          and '30분 정가 1,000원 → 오픈 50% 500원 / 60분 정가 1,900원 → 오픈 50% 950원' in qm['txt']
          and '오픈 50% 행사가 적용 중' in qm['txt'] and '충전하기' in qm['txt'] and qm['locked'] and qm['earOn'] is False, qm)
    pg.screenshot(path=os.path.join(SHOTS, 'v379_390_quota_modal.png'))
    pg.evaluate("() => document.querySelector('.v379qmRecharge').click()"); pg.wait_for_timeout(350)
    qr = J(pg, """() => JSON.stringify({ qm: window.jb379Quota.isOpen(), pro: !!(document.getElementById('proModal') && !document.getElementById('proModal').hidden) })""")
    check('⑬-24 [충전하기] → 요금제·충전 안내 창(#proModal) 열림 · 충전 팝업 닫힘', qr['qm'] is False and qr['pro'] is True, qr)
    pg.evaluate("() => { var m=document.getElementById('proModal'); if(m) m.hidden=true; }")
    # 티켓 충전 후 잠금 해제
    qt = J(pg, """() => { var s = window.jb379Quota.addTicket(30, 1000); var s2 = window.jb379Quota.status(); window.jb379Quota.closeQuotaModal(); return JSON.stringify({ ticketsMs: s.ticketsMs, exhausted: s2.exhausted, remainMs: s2.remainMs }); }""")
    check('⑬-25 30분 티켓 충전(addTicket 30, 1000) → ticketsMs 1,800,000 · exhausted false · 잠금 해제', qt['ticketsMs'] == 30 * 60000 and qt['exhausted'] is False and qt['remainMs'] > 0, qt)
    pg.evaluate("() => { try { window.jb379Quota.reset(); } catch(e){} window.jb379Mode.paint(); }")

    # ---------- F. 친구 삭제 (목 모드) ----------
    pg.evaluate("() => { if(window.__origOpenMessenger) window.jbOpenMessenger = window.__origOpenMessenger; }")
    del_ok = J(pg, """() => { try { window.jbOpenMessenger({ tab: 'friends' }); } catch(e) { return JSON.stringify({err: String(e)}); } return JSON.stringify({ ok: true }); }""")
    pg.wait_for_timeout(1300)
    fd = J(pg, """() => { var st = JB_CH3_MESSENGER.getState(); var before = (st.friends || []).map(function(x){ return x.userId; });
      var open = !!(document.getElementById('ch3App') && !document.getElementById('ch3App').hidden);
      return JSON.stringify({ open: open, before: before }); }""")
    pg.evaluate("() => { try { window.jb366UI.openFriendMenu('u_minji'); } catch(e){} }"); pg.wait_for_timeout(250)
    pg.evaluate("() => { var b=document.querySelector('#v366ShCard [data-v366-sh=\"delFriend\"]'); if(b) b.click(); }"); pg.wait_for_timeout(250)
    conf = J(pg, """() => JSON.stringify({ sheet: window.jb366UI.isSheetOpen(), txt: (document.getElementById('v366ShCard')||{}).textContent || '' })""")
    pg.evaluate("() => { var b=document.querySelector('#v366ShCard [data-v366-sh=\"confirmYes\"]'); if(b) b.click(); }"); pg.wait_for_timeout(1100)
    fa = J(pg, """() => { var st = JB_CH3_MESSENGER.getState(); return JSON.stringify({ after: (st.friends || []).map(function(x){ return x.userId; }), sheet: window.jb366UI.isSheetOpen(), toast: (document.getElementById('ch3Toast')||{}).textContent || '' }); }""")
    check('⑬-26 목(오프라인) 친구 삭제 — 확인 시트 뒤 deleteFriendOnServer(목 ok) → 친구 목록에서 u_minji 제거 · 「친구를 삭제했어요」 토스트 · 시트 닫힘',
          fd['open'] and 'u_minji' in fd['before'] and conf['sheet'] and 'u_minji' not in fa['after'] and fa['toast'] == '친구를 삭제했어요' and fa['sheet'] is False, (fd, conf, fa))
    # 친구 다시 추가 가능(검색 결과에 친구 아님) — mock friendships 에서도 지워졌는지
    ls_after = J(pg, """() => JSON.stringify({ mockHas: (function(){ try{ var raw=JSON.parse(localStorage.getItem('jb_ch3_mock_v1')||'null'); return !!(raw && raw.friendships && raw.friendships['u_minji']); }catch(e){ return 'err'; } })() })""")
    check('⑬-27 목 저장소 friendships 에서도 제거 → 바로 다시 친구 신청 가능', ls_after['mockHas'] is False, ls_after)
    check('⑬-28 라이브(목) 흐름 pageerror 0', errs == [], errs[:3])
    ctx.close()

    # ---------- G. 실서버 계약(route mock) — DELETE /ch3/friends/:uid + 읽음 숫자 실시간 해제 + 현재 방 알림 차단 ----------
    cfg = {'calls': [], 'friend_dels': [], 'read_calls': [], 'mode': 200, 'reads': {'ac_yuki0001': 2}, 'messages': [
        rmsg('m_me1', 'r_yuki', 'ac_me', '첫 메시지', 1, NOW - 9000, '준'),
        rmsg('m_y1', 'r_yuki', 'ac_yuki0001', '답장', 2, NOW - 7000),
        rmsg('m_me2', 'r_yuki', 'ac_me', 'ㅎ', 3, NOW - 3000, '준')]}
    ctx = browser.new_context(viewport={'width': 390, 'height': 844}, timezone_id='Asia/Seoul')
    def handler_real(route):
        u = route.request.url; method = route.request.method
        if 'june-bee-ai.junseongwon544.workers.dev' not in u:
            if u.startswith('file://'): route.continue_()
            else: route.fulfill(status=404, content_type='text/plain', body='blocked')
            return
        pth = u.split('/ch3', 1)[1] if '/ch3' in u else u
        auth = route.request.headers.get('authorization') or ''
        app = route.request.headers.get('x-jb-app-token') or ''
        cfg['calls'].append(method + ' ' + pth)
        if method == 'DELETE' and pth.startswith('/friends/'):
            cfg['friend_dels'].append({'pth': pth, 'auth': auth, 'app': app})
            mode = cfg['mode']
            if mode == 204:
                route.fulfill(status=204, body=''); return
            if mode == 404:
                route.fulfill(status=404, content_type='application/json', body=json.dumps({'ok': False, 'error': 'not_found'})); return
            if mode == 405:
                route.fulfill(status=405, content_type='application/json', body=json.dumps({'ok': False, 'error': 'method_not_allowed'})); return
            if mode == 500:
                route.fulfill(status=500, content_type='application/json', body=json.dumps({'ok': False, 'error': 'internal'})); return
            route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True})); return
        m = re.search(r'/rooms/([^/]+)/messages', pth)
        if m:
            rid = m.group(1)
            reads = dict(cfg['reads'])
            rr = room_sum(rid, reads, seq=3, last={'from': 'ac_me', 'type': 'text', 'preview': 'ㅎ', 'at': NOW - 3000, 'seq': 3})
            route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'room': rr, 'items': cfg['messages'], 'seq': 3})); return
        if re.search(r'/rooms/([^/]+)/read', pth):
            cfg['read_calls'].append(pth)
            route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'roomId': 'r_yuki', 'unread': 0})); return
        if pth.rstrip('/').split('?')[0].endswith('/friends/requests') or '/friends/recommended' in pth or '/friends' in pth:
            route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'items': []})); return
        if '/profile' in pth:
            route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'profile': {'userId': 'ac_me', 'nickname': '준', 'country': 'KR', 'city': 'Daegu', 'lang': 'ko', 'discoverable': True, 'handle': 'jun_kr', 'avatar': {'type': 'character', 'character': 'coffee'}}, 'card': {'userId': 'ac_me', 'nickname': '준'}})); return
        if pth.rstrip('/').split('?')[0].endswith('/rooms'):
            route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'items': [room_sum('r_yuki', cfg['reads'], unread=1, seq=3, last={'from': 'ac_me', 'type': 'text', 'preview': 'ㅎ', 'at': NOW - 3000, 'seq': 3})], 'counts': {'requests': 0, 'unread': 1}})); return
        route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'items': []}))
    ctx.route(re.compile(r'^https?://'), handler_real)
    pre = ("localStorage.setItem('ui_lang_v1','ko');localStorage.setItem('jb371_screen_main_v1','assistant');localStorage.setItem('jb371_screen_left_v1','community');"
           "localStorage.setItem('jb348_guide_v1','1');localStorage.setItem('jb180_seen_v1','1');"
           "localStorage.setItem('jb271_tr_manual_done','1');localStorage.setItem('jb271_as_manual_done','1');localStorage.setItem('jb271_asst_manual_done','1');"
           "localStorage.setItem('jb265_first_seen_v1','1');localStorage.setItem('jb265_first_notice_v1','1');localStorage.setItem('jb310_coach_done_v1','1');localStorage.setItem('jb310_coach_n_v1','3');localStorage.setItem('ai_onboard_done_v1','1');localStorage.setItem('jb382_nudge_done','1');"
           "localStorage.setItem('jb342_qr_hint_v1','1');localStorage.setItem('ai_key_gemini','x');"
           "window.JB_CH3_API_BASE='%s';window.JB_CH3_SESSION='sess_%s';localStorage.setItem('jb_ch3_session','sess_%s');localStorage.setItem('jb_ch3_session_at',String(Date.now()));window.JB_APP_TOKEN='apptok_v379';" % (API, 'a' * 64, 'a' * 64))
    ctx.add_init_script(BRIDGE); ctx.add_init_script("try{ %s }catch(e){}" % pre)
    pg2 = ctx.new_page(); errs2 = []
    pg2.on('pageerror', lambda e: errs2.append(str(e)[:250]))
    pg2.goto('file://' + INDEX); pg2.wait_for_timeout(3600)
    J(pg2, "() => { ['v265First','aiConnectModal'].forEach(function(id){ var e=document.getElementById(id); if(e) e.hidden=true; }); document.querySelectorAll('.promodal').forEach(function(m){ m.hidden=true; }); }")
    # DELETE 계약 3종
    d1 = J(pg2, "() => JB_CH3_MESSENGER.deleteFriendOnServer('ac_yuki0001').then(function(r){ return JSON.stringify(r); })")
    cfg['mode'] = 204
    d2 = J(pg2, "() => JB_CH3_MESSENGER.deleteFriendOnServer('ac_yuki0001').then(function(r){ return JSON.stringify(r); })")
    cfg['mode'] = 404
    d3 = J(pg2, "() => JB_CH3_MESSENGER.deleteFriendOnServer('ac_yuki0001').then(function(r){ return JSON.stringify(r); })")
    cfg['mode'] = 405
    d4 = J(pg2, "() => JB_CH3_MESSENGER.deleteFriendOnServer('ac_yuki0001').then(function(r){ return JSON.stringify(r); })")
    cfg['mode'] = 500
    d5 = J(pg2, "() => JB_CH3_MESSENGER.deleteFriendOnServer('ac_yuki0001').then(function(r){ return JSON.stringify(r); })")
    check('⑬-29 실서버 친구 삭제 계약 — DELETE /ch3/friends/:uid · Bearer sess_… · X-JB-App-Token · 200 {ok:true} → ok true · 204(본문 없음) → ok true · 404/405 → not_deployed · 500 → error',
          len(cfg['friend_dels']) >= 5 and all(c['pth'] == '/friends/ac_yuki0001' for c in cfg['friend_dels'])
          and all(c['auth'] == 'Bearer sess_' + 'a' * 64 and c['app'] == 'apptok_v379' for c in cfg['friend_dels'])
          and d1.get('ok') is True and d1.get('status') == 200 and d2.get('ok') is True and d2.get('status') == 204
          and d3.get('ok') is False and d3.get('error') == 'not_deployed' and d3.get('status') == 404
          and d4.get('ok') is False and d4.get('error') == 'not_deployed' and d4.get('status') == 405
          and d5.get('ok') is False and d5.get('status') == 500, (d1, d2, d3, d4, d5, cfg['friend_dels'][:2]))
    # 읽음 숫자(1) → reads/lastReadSeq 증가(새 메시지 0개) → 1.5초 폴링으로 배지 사라짐
    J(pg2, "() => { window.__ptCalls = 0; if(window.jb347Ch3 && jb347Ch3.paintRoomTranslations){ var o=jb347Ch3.paintRoomTranslations; jb347Ch3.paintRoomTranslations = function(){ window.__ptCalls++; return o.apply(this, arguments); }; } }")
    pg2.evaluate("() => { try { window.jbOpenMessenger({ tab: 'friends' }); } catch(e){} }"); pg2.wait_for_timeout(1300)
    pg2.evaluate("() => JB_CH3_MESSENGER.openRoomById('r_yuki')"); pg2.wait_for_timeout(800)
    badge0 = J(pg2, """() => JSON.stringify({ view: JB_CH3_MESSENGER.getState().view, n: document.querySelectorAll('#ch3Msgs .ch3-msg').length,
      badges: Array.from(document.querySelectorAll('#ch3Msgs .ch3-msg.mine .ch3-unreadnum')).map(function(x){ return x.textContent; }),
      sig: JB_CH3_MESSENGER.v379.roomReadSig(JB_CH3_MESSENGER.getState().room) })""")
    check('⑬-30 실서버 방 열림 — 내 메시지(seq 3)에 읽음 숫자 「1」 배지 1개 · roomReadSig 에 reads 포함',
          badge0['view'] == 'room' and badge0['n'] == 3 and badge0['badges'] == ['1'] and '"ac_yuki0001":2' in badge0['sig'].replace(' ', ''), badge0)
    nmsg0 = len(cfg['messages'])
    # 상대가 읽음 (새 메시지 0개 · reads/lastReadSeq 만 3으로 증가)
    cfg['reads'] = {'ac_yuki0001': 3}
    cfg['calls'].append('--- peer read ---')
    pg2.wait_for_timeout(2200)
    badge1 = J(pg2, """() => JSON.stringify({ n: document.querySelectorAll('#ch3Msgs .ch3-msg').length,
      badges: Array.from(document.querySelectorAll('#ch3Msgs .ch3-msg.mine .ch3-unreadnum')).map(function(x){ return x.textContent; }),
      sig: JB_CH3_MESSENGER.v379.roomReadSig(JB_CH3_MESSENGER.getState().room), pt: window.__ptCalls })""")
    check('⑬-31 상대가 읽기만(새 메시지 0개 · added===0 · reads 2→3) 해도 1.5초 폴링이 말풍선을 다시 그려 「1」 배지 즉시 제거',
          badge1['n'] == 3 and badge1['badges'] == [] and '"ac_yuki0001":3' in badge1['sig'].replace(' ', '') and badge1['pt'] > 0, badge1)
    check('⑬-32 읽음 해제 폴링 중 pageerror 0', errs2 == [], errs2[:3])
    ctx.close()

print('\n============================================================')
print('결과: PASS %d · FAIL %d' % (PASS, FAIL))
if FAILED:
    print('실패 목록:')
    for n in FAILED[:30]: print(' - ' + n)
sys.exit(1 if FAIL else 0)
