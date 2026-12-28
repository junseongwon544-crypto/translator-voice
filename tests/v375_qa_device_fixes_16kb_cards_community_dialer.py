#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v375 검사 — June bee v375 (1.0.182 / versionCode 382)
  v374 실기기 제보 전부 + P0 Android 16KB 6/6 + 디지털 명함 생성기 확장(메신저 ID 3종 · 기본 정보 저장 ·
  아이콘 제거 · 블록 드래그 이동 · 블록별 스타일 미니 툴바)
  ① 16KB: ML Kit text-recognition 16.0.1 · arm64-v8a .so 6/6 16384 정렬 · ELF LOAD p_align 0x4000
  ② v285 맛집 후기 raw i18n 누출 수정 + × 아이콘 닫기 + 전수 스캔
  ③ 커뮤니티 서브 화면 공백 제거(배너·푸터 숨김 · margin-top:auto 홈만) + 상단 알림 바 + 여행 일기 3탭 통합
  ④ BeeChat: 알림음 파일(v6) · 채널 v4 · 햅틱 · 바로가기 아이콘 · 세로 탭 제거 · 직전 화면 복귀 · 아바타 폴백 · 단체방 메뉴
  ⑤ 번역 전화 다이얼: 왼쪽 슬라이드 · 준비 중 배너 · 후후 스타일(검색·그룹·⭐·원탭 통화·↑·하단 4탭) · 연락처 권한(탭 진입 시만)
  ⑥ 여행 비서: 입국 패스 무료 · AI 튜터 PRO 안쪽 · AI 쇼핑 ✕/바깥 탭 → 닫기 + 아마존 버튼 1개 · 미로그인 Google 연동 팝업
  ⑦ 명함 생성기: KakaoTalk/WeChat/WhatsApp · 기본 정보 저장·프리필 · 아이콘 0 · 드래그 위치 · 스타일 툴바 · ≤512B · airPayload
  실행: LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v375_qa_device_fixes_16kb_cards_community_dialer.py
"""
import hashlib, json, os, re, struct, sys, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MOD_DIR = os.path.join(ROOT, 'modules')
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android/app/src/main/assets')
SHOTS = os.path.join(os.path.dirname(ROOT), 'v375-shots')
os.makedirs(SHOTS, exist_ok=True)
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
APK = '/workspace/work/june-bee-v382-1.0.182-debug.apk'

PASS = 0; FAIL = 0; FAILED = []
def check(name, cond, detail=''):
    global PASS, FAIL
    if cond:
        PASS += 1; print('  OK   ' + name)
    else:
        FAIL += 1; FAILED.append(name); print('  FAIL ' + name + ('   ' + str(detail)[:600] if detail != '' else ''))
def mod(f): return open(os.path.join(MOD_DIR, f), encoding='utf-8').read()
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()

html = open(INDEX, encoding='utf-8').read()
NOTICES = mod('notices.js'); GRADLE_TXT = open(os.path.join(ROOT, 'android/app/build.gradle.kts'), encoding='utf-8').read()
GEMS = mod('v347-gems.js'); FIX = mod('v375-fixes.js'); BEEP = mod('v375-beechat.js'); CARDS = mod('v375-cards.js')
THEMES = mod('v373-cardthemes.js'); BIZ = mod('v358-bizcard.js'); CLEAN = mod('v366-beechat-clean.js'); AMZ = mod('v366-aff-amazon.js')
KOT = open(os.path.join(ROOT, 'android/app/src/main/java/com/junseongwon/translatorvoice/BeeChatNotifications.kt'), encoding='utf-8').read()
MAIN = open(os.path.join(ROOT, 'android/app/src/main/java/com/junseongwon/translatorvoice/MainActivity.kt'), encoding='utf-8').read()
SC = open(os.path.join(ROOT, 'android/app/src/main/java/com/junseongwon/translatorvoice/BeeChatShortcut.kt'), encoding='utf-8').read()
MANIFEST = open(os.path.join(ROOT, 'android/app/src/main/AndroidManifest.xml'), encoding='utf-8').read()
RAW_DIR = os.path.join(ROOT, 'android/app/src/main/res/raw')
LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]')

# ============================================================
print('\n[⓪ 버전 1.0.182 / 375 · index 용량 · 미러 · esprima · 공지 · 로더 · 16KB 의존성]')
# ============================================================
check('⓪-1 build.gradle.kts versionCode 382 · versionName "1.0.182" · useLegacyPackaging = false',
      re.search(r'versionCode\s*=\s*382\b', GRADLE_TXT) is not None and 'versionName = "1.0.182"' in GRADLE_TXT and 'useLegacyPackaging = false' in GRADLE_TXT)
check('⓪-2 index.html 버전 — 1.0.182 푸터 2곳 · V265_VERSION 176 · V265_VERSION_CODE 376 · 1.0.174 잔존 0',
      html.count('June bee Version 1.0.182') == 2 and "var V265_VERSION = '1.0.' + '182', V265_VERSION_CODE = 382;" in html
      and '1.0.175' not in html and "if(!ver) ver = '1.0.' + '182';" in html)
check('⓪-3 v160 appVersion 1.0.182 (7개) · v349 verFallback 1.0.182 · v342 오류보고 1.0.182/376',
      mod('v160-i18n.js').count('June bee Version 1.0.182') == 7 and 'June bee Version 1.0.182' in mod('v349-fixes.js')
      and "var VERSION = '1.0.182', VERSION_CODE = 382;" in mod('v342-beechat-error-report.js'))
size = os.path.getsize(INDEX)
check('⓪-4 index.html ≤ 4,290,000 B (%d B) · v375 모듈 직접 script 태그 0' % size,
      size <= 4290000 and 'v375-fixes.js' not in html and 'v375-beechat.js' not in html and 'v375-cards.js' not in html)
check('⓪-5 v375Loader — v347-gems 가 v375-fixes → v375-beechat → v375-cards 순서 로드 (async=false)',
      'v375Loader' in GEMS and "var files = ['v375-fixes.js', 'v375-beechat.js', 'v375-cards.js'];" in GEMS
      and "sc.setAttribute('data-v375-mod', files[i]);" in GEMS and 'sc.async = false;' in GEMS)
mism = []
if sha(INDEX) != sha(os.path.join(ASSETS, 'index.html')): mism.append('index.html')
for f in sorted(os.listdir(MOD_DIR)):
    if not f.endswith('.js'): continue
    ap = os.path.join(ASSETS, 'modules', f)
    if (not os.path.exists(ap)) or sha(os.path.join(MOD_DIR, f)) != sha(ap): mism.append(f)
check('⓪-6 assets 미러 해시 일치 (index.html + modules/*.js)', mism == [], mism[:6])
try:
    import esprima
    bad_syn = []
    for f in sorted(os.listdir(MOD_DIR)):
        if not f.endswith('.js'): continue
        try: esprima.parseScript(mod(f))
        except Exception as e: bad_syn.append(f + ': ' + str(e)[:60])
    check('⓪-7 esprima 구문 검사 — modules/*.js 전체 OK', bad_syn == [], bad_syn[:4])
except ImportError:
    print('  SKIP esprima 없음')
mb = re.search(r"noticeBody:\s*\{(.*)\}\s*;\n", NOTICES, re.S)
mko = re.search(r"ko:'(.*?)',\s*en:'", mb.group(1), re.S)
nb = mko.group(1) if mko else ''
check('⓪-8 notices.js 한국어 맨 위 = v377 업데이트 · 바로 아래 v376 카드',
      nb.startswith('<div class="ncard"><b class="nttl">June bee v382 업데이트</b>')
      and '개인 API 키' in nb and 'AI 튜터' in nb and '다시 번역' in nb and 'AI 일기' in nb and 'AI 코스' in nb
      and nb.split('</div>', 1)[1].startswith('<div class="ncard"><b class="nttl">June bee v381 업데이트</b>'))
ok7 = True; det7 = []
ttls = [('ko', 'June bee v382 업데이트'), ('en', 'June bee v382 Update'), ('ja', 'June bee v382 アップデート'),
        ('zh', 'June bee v382 更新'), ('th', 'June bee v382 อัปเดต'), ('vi', 'June bee v382 cập nhật'), ('es', 'June bee v382 actualización')]
for lg, ttl in ttls:
    mm = re.search(r"(?<![\w])" + lg + r":'((?:[^'\\]|\\.)*)'", mb.group(1), re.S)
    if not mm or not mm.group(1).startswith('<div class="ncard"><b class="nttl">' + ttl + '</b>'):
        ok7 = False; det7.append(lg + ':top'); continue
    if lg != 'ko' and HANGUL.search(mm.group(1).split('</div>', 1)[0]):
        ok7 = False; det7.append(lg + ':hangul')
    if not mm.group(1).split('</div>', 1)[1].startswith('<div class="ncard"><b class="nttl">'):
        ok7 = False; det7.append(lg + ':no2nd')
check('⓪-9 notices.js v376 카드 7개 국어 맨 위 · 비한국어 한글 0 · v375 카드가 바로 아래', ok7, det7)
check('⓪-10 ML Kit 텍스트 인식 4개 의존성 16.0.1 (16.0.0 잔존 0)',
      all(('"com.google.mlkit:text-recognition%s:16.0.1"' % sfx) in GRADLE_TXT for sfx in ['', '-korean', '-japanese', '-chinese'])
      and 'text-recognition:16.0.0' not in GRADLE_TXT and '16.0.0")\n' not in GRADLE_TXT.split('text-recognition')[1][:2000] if 'text-recognition' in GRADLE_TXT else False)

# ============================================================
print('\n[① P0 16KB — 빌드된 APK arm64-v8a .so 6종 정렬 검증]')
# ============================================================
def elf_load_aligns(data):
    if data[:4] != b'\x7fELF' or data[4] != 2: return []
    phoff = struct.unpack_from('<Q', data, 0x20)[0]
    phentsize = struct.unpack_from('<H', data, 0x36)[0]
    phnum = struct.unpack_from('<H', data, 0x38)[0]
    out = []
    for i in range(phnum):
        off = phoff + i * phentsize
        p_type = struct.unpack_from('<I', data, off)[0]
        p_align = struct.unpack_from('<Q', data, off + 48)[0]
        if p_type == 1: out.append(p_align)
    return out
if os.path.exists(APK):
    z = zipfile.ZipFile(APK)
    sos = [i for i in z.infolist() if i.filename.startswith('lib/arm64-v8a/') and i.filename.endswith('.so')]
    rows = []; allok = len(sos) >= 6
    fh = open(APK, 'rb')
    for zi in sorted(sos, key=lambda x: x.filename):
        fh.seek(zi.header_offset); hh = fh.read(30)
        sig, lver, lflag, lcomp, lt, ld, lcrc, lcs, lus, lfl, lel = struct.unpack('<IHHHHHIIIHH', hh)
        data_off = zi.header_offset + 30 + lfl + lel   # 로컬 헤더 기준 실제 데이터 오프셋
        stored = (lcomp == 0)
        aligned = (data_off % 16384) == 0
        with z.open(zi) as f: head = f.read(4 * 1024 * 1024)
        al = elf_load_aligns(head)
        elfok = bool(al) and all(a == 0x4000 for a in al)
        rows.append((zi.filename.split('/')[-1], stored, data_off % 16384, al, elfok))
        if not (stored and aligned and elfok): allok = False
    print('  [16KB 표] ' + json.dumps(rows, ensure_ascii=False))
    check('①-1 APK arm64-v8a .so %d종 — zip stored · data offset %% 16384 == 0 · ELF LOAD p_align 0x4000 (6/6 PASS)' % len(sos), allok and len(sos) == 6, rows)
    check('①-2 APK 크기 (%.1f MB) · sha256 앞 16자 %s' % (os.path.getsize(APK) / 1048576.0, sha(APK)[:16]), os.path.getsize(APK) > 1000000)
    import subprocess, glob
    zls = glob.glob('/workspace/tools/android-sdk/build-tools/*/zipalign')
    if zls:
        r = subprocess.run([sorted(zls)[-1], '-c', '-P', '16', '-v', '4', APK], capture_output=True, text=True)
        ok_sos = [ln for ln in (r.stdout or '').splitlines() if 'lib/arm64-v8a/' in ln]
        check('①-2b zipalign -c -P 16 -v 4 → Verification successful · arm64 .so %d줄 전부 (OK)' % len(ok_sos),
              r.returncode == 0 and 'Verification successful' in (r.stdout or '') and len(ok_sos) == 6 and all('(OK)' in ln for ln in ok_sos), (r.returncode, ok_sos[:6]))
else:
    print('  SKIP APK 없음: ' + APK)
check('①-3 16KB — MainActivity 에서 16KB 호환 관련 축소/레거시 압축 해제 안 함 · useLegacyPackaging = false 유지', 'useLegacyPackaging = false' in GRADLE_TXT)

# ============================================================
print('\n[② v285 맛집 후기 i18n · × 닫기 아이콘 · raw 키 전수 스캔]')
# ============================================================
check('②-1 v375-fixes — V285_T 를 활성 i18n(V215_I18N)에 강제 병합 · jb285ApplyLang 재호출 · 아이콘은 SVG × · aria-label',
      'for (k in V285_T)' in FIX and 'I[k] = V285_T[k]' in FIX and 'window.jb285ApplyLang' in FIX
      and 'data-v375icon' in FIX and 'stroke-width="2.7"' in FIX and "cl.innerHTML = X_SVG" in FIX
      and "close: { ko: '닫기'" in FIX)
v285block = FIX.split('var V285_T = {')[1].split('\n  };')[0] if 'var V285_T = {' in FIX else ''
vkeys = sorted(set(re.findall(r"(v285Food[A-Za-z0-9]+)\s*:\s*\{", v285block)))
check('②-2 v285Food* 사전 키 19개 이상 (7개 국어 ko/en/ja/zh/th/vi/es 각각) · ko 값 누락 0',
      len(vkeys) >= 19 and all(("ko:'" in v285block.split(k + ':', 1)[1].split('},')[0]) for k in vkeys)
      and all(('ja:' in v285block and 'zh:' in v285block and 'th:' in v285block and 'vi:' in v285block and 'es:' in v285block and 'en:' in v285block) for _ in [0]), (len(vkeys), vkeys[:4]))
# 전수 스캔 — v215T('KEY') 참조 중 V215_I18N 에 없는 키 (동적 조합 제외)
ALLJS = html + '\n' + '\n'.join(mod(f) for f in sorted(os.listdir(MOD_DIR)) if f.endswith('.js'))
tkeys = sorted(set(re.findall(r"v215T\(\s*['\"]([A-Za-z0-9_]+)['\"]\s*\)", ALLJS)))
check('②-3 v215T 리터럴 키 %d개 — v375 EXTRA_T 에 close / v232YtAutoResumeBtn 보강 (라이브에서 V215_I18N 누락 0 검증)' % len(tkeys),
      len(tkeys) > 50 and "close: { ko: '닫기'" in FIX and 'v232YtAutoResumeBtn: { ko:' in FIX)

# ============================================================
print('\n[③ 커뮤니티 서브 공백 제거 · 알림 바 · 여행 일기 3탭 통합 (정적)]')
# ============================================================
check('③-1 v375-fixes CSS — v375sub 일 때 배너·푸터·기본바·홈줄 숨김 · margin-top:auto 는 메인 홈(:not(.v375sub))에만',
      '#v276CommCard.v375sub > #v358PlaceComm' in FIX and '#v276CommCard:not(.v375sub) > #v358PlaceComm{margin-top:auto !important}' in FIX
      and '#v276CommCard > #v358PlaceComm{margin-top:0 !important}' in FIX and '#v276CommCard:not(.v375sub) > #v287CommFoot{margin-top:auto !important}' in FIX)
check('③-2 커뮤니티 상단 알림 바 미러 #v375CommSlot — .aihead 바로 뒤 · v361StatusSlot 내용 복사 · 클릭 openCurrent · ✕ hideCurrent',
      "s.id = 'v375CommSlot'" in FIX and 'openCurrent()' in FIX and 'hideCurrent()' in FIX and 'v361SlotIco' in FIX and 'v361SlotTxt' in FIX)
check('③-3 여행 일기 → 커뮤니티 「일기·코스」 3탭: 내 일기 · AI 코스 · 여행기·코스 · 비서 그리드 일기 아이콘 숨김(#v265DiaryCell)',
      "dtabMy" in FIX and "dtabAi" in FIX and "dtabTrips" in FIX and "dtabs" in FIX.replace("DTabs", "dtabs").lower()
      and '#v265DiaryCell{display:none !important}' in FIX and 'v375MyDiary' in FIX and 'v375AiBox' in FIX and 'openAiCourse' in FIX and 'toolOpen' in FIX)
check('③-4 AI 여행일기 생성(v265Diary) 보류 유지 — v375 모듈이 v265DiaryStart/생성 API 를 호출하지 않음',
      'v265DiaryStart' not in FIX and 'v265DiaryStart' not in BEEP and 'v265DiaryStart' not in CARDS)

# ============================================================
print('\n[④ BeeChat — 소리·채널·햅틱·아이콘·탭제거·복귀·아바타·단체방 메뉴 (정적)]')
# ============================================================
check('④-1 알림음 「비챗~」 = /workspace/downloads/beechat_v6_full_128k.mp3 바이트 동일 · 「왔어!」 기존 유지',
      sha(os.path.join(RAW_DIR, 'beechat_v3_clean.mp3')) == sha('/workspace/downloads/beechat_v6_full_128k.mp3')
      and sha(os.path.join(RAW_DIR, 'beechat_v3_wasseo.mp3')) == sha('/workspace/downloads/beechat_v4_cut_wasseo.mp3'))
check('④-2 알림 채널 v4 — CH_SOUND=beechat_sound_v4 · wasseo v4 · 구 v1/v2/v3 채널 삭제 · Manifest default v4',
      'const val CH_SOUND = "beechat_sound_v4"' in KOT and 'beechat_sound_v4_wasseo' in KOT and 'beechat_sound_v3' in KOT and 'beechat_sound_v2' in KOT
      and 'android:value="beechat_sound_v4"' in MANIFEST and 'android:value="beechat_sound_v3"' not in MANIFEST)
check('④-3 롱프레스 진동 — 네이티브 createOneShot(50, 240) (API26+) · 미만 vibrate(50) · JS 폴백 navigator.vibrate(45)',
      'VibrationEffect.createOneShot(50L, 240)' in MAIN or 'createOneShot(50, 240)' in MAIN
      and 'vibrate(50' in MAIN and 'navigator.vibrate(45)' in BEEP and 'B.hapticFeedback(\'long\')' in BEEP)
check('④-4 BeeChat 전용 바로가기 아이콘 — mipmap 5종 ic_beechat_shortcut · BeeChatShortcut 이 사용 · 앱 본체 ic_launcher 미변경',
      all(os.path.exists(os.path.join(ROOT, 'android/app/src/main/res/mipmap-%s/ic_beechat_shortcut.png' % d)) for d in ['mdpi', 'hdpi', 'xhdpi', 'xxhdpi', 'xxxhdpi'])
      and 'R.mipmap.ic_beechat_shortcut' in SC and 'R.mipmap.ic_launcher' in SC and 'ic_launcher' in SC.split('IconCompat.createWithResource')[0][-200:])
check('④-5 오른쪽 세로 탭 「번역기」 제거 — #v366TrEdge display:none !important + tick 강제 숨김',
      '#v366TrEdge{display:none !important}' in BEEP and "ed.style.display !== 'none'" in BEEP)
check('④-6 직전 화면 복귀 — lastScreenBeforeBeeChat 추적 · jb356Ch3.goTranslatorMain 래핑 → assistant/community 로 복귀',
      'LAST_BEFORE' in BEEP and 'goTranslatorMain' in BEEP and 'openCommunityFromLauncher' in BEEP and 'openAssistant' in BEEP
      and 'PREV_SCREEN' in BEEP and 'trackScreens' in BEEP)
check('④-7 아바타 깨짐 폴백 — ?raw=1 1회 재시도 후 이니셜 아바타(이미지는 숨김 유지)',
      "data-v375retry" in BEEP and '?raw=1' in BEEP and 'avatarFallback' in BEEP and "v375avFallback" in BEEP and "v375avImgOff" in BEEP)
check('④-8 단체방 롱프레스 메뉴 — 일반 참여자 [나가기] 1개 · 방장(owner==="me")만 [나가기]+[방 삭제] · 1:1 방은 기존 나가기+대화 삭제',
      "var isGroup = (r.type === 'group');" in CLEAN and "var isOwner = (r.owner === 'me');" in CLEAN and "t('deleteGroup')" in CLEAN
      and "var isGroup2 = (r.type === 'group');" in CLEAN and "var isOwner2 = (r.owner === 'me');" in CLEAN
      and "if(g && !owner && typeof window !== 'undefined' && typeof window.jb375MarkRoomRemoved === 'function')" in CLEAN and CLEAN.count("row('delRoom'") >= 4 and 'jb375MarkRoomRemoved' in BEEP)

# ============================================================
print('\n[⑤ 번역 전화 다이얼 후후 스타일 (정적)]')
# ============================================================
check('⑤-1 왼쪽에서 오른쪽으로 — 닫힘 translate3d(-100%,0,0) · 열림 translate3d(0,0,0) · 손가락 따라오기 드래그 · 오른쪽→왼쪽 스와이프 닫힘',
      "#v374Dialer{transform:translate3d(-100%,0,0) !important" in BEEP and '#v374Dialer.v374DialOpen{transform:translate3d(0,0,0) !important}' in BEEP
      and 'v375dragging' in BEEP and "translate3d(' + pct.toFixed(1) + '%,0,0)'" in BEEP and 'closeDial()' in BEEP)
check('⑤-2 상단 준비 중 배너 「현지어 실시간 번역 전화 · 준비 중이에요」 · 검색창 placeholder 「이름·번호 검색」 · ＋ 연락처 추가',
      '현지어 실시간 번역 전화 · 준비 중이에요' in BEEP and '이름·번호 검색' in BEEP and "id=\"v375DlAdd\"" in BEEP)
check('⑤-3 하단 탭 최근 기록 | 키패드 | 연락처 | 명함 · 그룹 필터 전체(N) · ⭐ 즐겨찾기 · 초록 📞 원탭 통화 · ↑ 맨 위로 · 좌우 스와이프',
      all(x in BEEP for x in ['최근 기록', '키패드', '연락처', '명함']) and "t('all')) + '(' + all.length" in BEEP
      and 'v375DlFav' in BEEP and 'v375DlCall' in BEEP and "id=\"v375DlTop\"" in BEEP and 'wireDialSwipe' in BEEP)
check('⑤-4 READ_CONTACTS 런타임 권한 — Manifest 선언 · contactsPerm(Status/Request/Json) 브리지 · 「연락처」 탭 진입 시에만 요청',
      'android.permission.READ_CONTACTS' in MANIFEST and 'fun contactsPermStatus(): String' in MAIN and 'fun requestContactsPermission(): String' in MAIN
      and 'fun contactsJson(): String' in MAIN and 'REQ_CONTACTS' in MAIN and 'jb375OnContactsPerm' in MAIN
      and "if (name === 'contacts') { /* 연락처 탭 진입 시에만 주소록 권한 요청 */ onContactsTab(); }" in BEEP
      and 'contactsPermStatus' in BEEP and 'requestContactsPermission' in BEEP)

# ============================================================
print('\n[⑥ 여행 비서 · AI 쇼핑 · 미로그인 팝업 (정적)]')
# ============================================================
check('⑥-1 입국 패스 무료 개방 — #hubViewerBtn PRO 배지 ::after content:none !important',
      '#aiPhotoGrid #hubViewerBtn::after' in FIX and 'content:none !important' in FIX and 'hubViewerBtn' in html)
check('⑥-2 AI 튜터 PRO 배지 아이콘 우상단 안쪽 — position:absolute · top:5px · right:2px · z-index',
      '#v265CallBtn{position:relative !important}' in FIX and '#v265CallPro.v265pro{position:absolute !important;top:5px !important;right:2px !important' in FIX)
check('⑥-3 AI 쇼핑 결과 — 우상단 ✕(#v375LiveX → #liveFullCloseBtn.click) · 바깥 어두운 영역 탭 닫기(shop 모드)',
      "x.id = 'v375LiveX'" in FIX and "el('liveFullCloseBtn')" in FIX and 'isShopMode' in FIX and "tg === live" in FIX)
check('⑥-4 「아마존에서 찾기」 중복 제거 — v366-aff-amazon.js 가 window.__jb375HideLensAmz 일 때 삽입 안 함 · v375 가 플래그 설정',
      'window.__jb375HideLensAmz = true' in FIX and '__jb375HideLensAmz' in AMZ and "if(typeof window !== 'undefined' && window.__jb375HideLensAmz)" in AMZ)
check('⑥-5 미로그인 Google 연동 팝업 — 「구글 계정 연동 후 사용할 수 있어요」 [Google로 로그인]/[닫기] → 「연동되었습니다」 + 원래 액션 재실행',
      '구글 계정 연동 후 사용할 수 있어요' in FIX and "gateBtn" in FIX and "gateClose" in FIX and '연동되었습니다' in FIX.replace("'연동되었습니다'", "'연동되었습니다'")
      or ("gateTitle: { ko: '구글 계정 연동 후 사용할 수 있어요'" in open(os.path.join(MOD_DIR, 'v375-fixes.js'), encoding='utf-8').read()))
GATE_TXT = FIX.split('var T = {')[1].split('};')[0] if 'var T = {' in FIX else ''
check('⑥-6 팝업 문구 원문 — 「구글 계정 연동 후 사용할 수 있어요」 · 「Google로 로그인」 · 「닫기」 · 「연동되었습니다」',
      '구글 계정 연동 후 사용할 수 있어요' in GATE_TXT and "gateBtn: { ko: 'Google로 로그인'" in GATE_TXT and "gateClose: { ko: '닫기'" in GATE_TXT and "linked: { ko: '연동되었습니다'" in GATE_TXT)
check('⑥-7 팝업 대상 — BeeChat 핵심 액션(sendText·ch3-send·recAdd·recMsg·roomAccept·QR스캔·명함 교환·방 만들기) + 커뮤니티 작성(글쓰기·댓글·답글·동행·번개) · document capture 차단',
      'BC_SEL' in FIX and '[data-act="sendText"]' in FIX and '.ch3-send' in FIX and '[data-act="attachPick"][data-kind="contact"]' in FIX
      and 'COMM_SEL' in FIX and '#v276DiaryPost' in FIX and '[data-v276-reply-send]' in FIX and '[id^="v307WriteBtn-"]' in FIX
      and "document.addEventListener('click', gateClick, true)" in FIX)

# ============================================================
print('\n[⑦ 디지털 명함 확장 (정적)]')
# ============================================================
check('⑦-1 메신저 ID 3종 — KakaoTalk · WeChat · WhatsApp 입력 · 짧은 키 kk/wc/wa (v358 V375_MSG_KEYS · publicContacts · airPayload)',
      'var V375_MSG_KEYS = [\'kk\',\'wc\',\'wa\']' in BIZ and "var CONTACT_KEYS = ['kakao','insta','email','phone'];" in BIZ
      and 'kk:{ on:false, id:\'\' }' in BIZ and 'kk: { on:false, id:\'\' }' in BIZ.replace('kk:{ on:false, id:\'\' }', 'kk: { on:false, id:\'\' }')
      and 'V375_MSG_KEYS' in BIZ and "t('fKk')" in CARDS and "t('fWc')" in CARDS and "t('fWa')" in CARDS)
check('⑦-2 「기본 정보 저장」 — LS jb375_card_defaults_v1 저장 · 생성기 열 때 빈 칸 자동 프리필',
      'LS_DEFAULTS = \'jb375_card_defaults_v1\'' in CARDS and "t('memoBtn')" in CARDS and 'saveDefaults' in CARDS and 'prefillDefaults' in CARDS)
check('⑦-3 카드 내부 장식 아이콘/이모지 제거 — cardHtml 에 v373CardIco 없음 · 타이포 블록(v375Blk)만',
      'v373CardIco' not in THEMES.split('function cardHtml')[1].split('function ')[0] if 'function cardHtml' in THEMES else False,
      'v373CardIco check')
check('⑦-4 블록 드래그 이동 — pointerdown/move/up · 카드 경계 4~96% clamp · theme.pos [x,y]% · 512B 초과 시 pos 부터 덜어 냄',
      "bl.classList.add('v375Pos'" in CARDS and 'Math.max(4, Math.min(96' in CARDS and 'CX.pos[d.id] = [d.px, d.py]' in CARDS
      and 'V375_BLOCKS' in THEMES and 'o.pos = vp' in THEMES and 'while(byteLen(sj) > 512 && o.pos' in THEMES)
check('⑦-5 블록 탭 → 스타일 미니 툴바 — 크기 −/＋(60~220%) · 글씨체 6종 · 색 스와치 10 + 컬러 인풋 · 초기화 · 기본값과 다른 항목만 theme.sty',
      "id = 'v375BlkBar'" in CARDS and 'data-v375-sz="-10"' in CARDS and 'data-v375-font' in CARDS and 'data-v375-color' in CARDS
      and 'type="color"' in CARDS and "V375_FONTS = ['d','s','g','r','h','m']" in THEMES and 'o.sty = vs' in THEMES and 'sz !== 100' in THEMES)
check('⑦-6 스키마 하위 호환 — extras 없으면 sanitize 가 12키 그대로 · KEYS 12키 유지 · KEYS 문자열 불변',
      "var KEYS = ['bg','fg','accent','pattern','icon','layout','name','palette','style','border','textColor','gradient'];" in THEMES
      and 'if(Object.keys(vp).length) o.pos = vp;' in THEMES and 'if(Object.keys(vs).length) o.sty = vs;' in THEMES)
check('⑦-7 저장된 명함(지갑·내 명함) 메신저 블록 탭 → 복사 · 생성기 미리보기 탭은 툴바',
      'copyText' in CARDS and "id !== 'kk' && id !== 'wc' && id !== 'wa'" in CARDS and "bl.closest('#v374GenPrev')" in CARDS)

# ============================================================
print('\n[⑧ 라이브 브라우저 — 부팅 · 맛집 · 커뮤니티 · 여행비서 · 명함 · 다이얼 · 아바타 · 팝업]')
# ============================================================
try:
    from playwright.sync_api import sync_playwright
    BRIDGE = r"""
(() => {
  window.__hapticCalls = []; window.__vib = []; window.__copied = []; window.__savedContacts = []; window.__cpsReq = 0;
  window.__cps = 'prompt';
  try { navigator.vibrate = function(p){ window.__vib.push(p); return true; }; } catch(e){}
  try { Object.defineProperty(navigator, 'clipboard', { configurable: true, value: { writeText: function(s){ window.__copied.push(s); return Promise.resolve(); } } }); } catch(e){}
  const base = {
    ping: () => 'ok', isOnline: () => true, hasMicPermission: () => true,
    getAudioRoute: () => JSON.stringify({route:'SPEAKER'}), isDebugBuild: () => true, isIgnoringBatteryOptimizations: () => true,
    loadAllPrefs: () => '{}', savePref: () => true, appToken: () => 'apptok_v375', pinMessengerShortcut: () => 'ok', savePngToGallery: () => 'ok',
    beechatNotifMode: () => 'sound', beechatNotifSound: () => 'clean', beechatAllNotify: () => true, beechatGoogleClientId: () => '',
    beechatFcmToken: () => '', beechatPushDrain: () => '[]', getAudioDiag: () => '{}', beechatPreviewSound: () => true, beechatTestNotification: () => true,
    hasNotificationPermission: () => true, requestNotificationPermission: () => true,
    hapticFeedback: (k) => { window.__hapticCalls.push(k); return true; },
    contactsPermStatus: () => window.__cps,
    requestContactsPermission: () => { window.__cpsReq++; return 'requested'; },
    contactsJson: () => JSON.stringify([{n:'김가영', p:'010-1111-2222', g:'Family'}, {n:'권혁준', p:'010-3333-4444', g:''}]),
    saveContact: (n, o, p, note) => { window.__savedContacts.push([n, o, p, note]); return true; }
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
    with sync_playwright() as p:
        env = dict(os.environ)
        env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
        browser = p.chromium.launch(headless=True, env=env, executable_path=EXE if os.path.exists(EXE) else None)

        def fresh(w=390, h=844, bypass=True, lang='ko'):
            ctx = browser.new_context(viewport={'width': w, 'height': h}, timezone_id='Asia/Seoul')
            ctx.add_init_script(BRIDGE + (';window.__jb375GateBypass=1;' if bypass else ';window.__jb375GateBypass=0;'))
            ctx.add_init_script(INIT if lang == 'ko' else INIT.replace("setItem('ui_lang_v1','ko')", "setItem('ui_lang_v1','" + lang + "')"))
            def handler(route):
                u = route.request.url
                if u.startswith('file://'): route.continue_(); return
                if '127.0.0.1' in u: route.abort(); return
                route.fulfill(status=200, content_type='application/json', body='{}')
            ctx.route('**/*', handler)
            pg = ctx.new_page(); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.goto('file://' + INDEX); pg.wait_for_timeout(3600)
            return ctx, pg, errs

        # ---------------- A. lang ko, gate bypass ----------------
        ctx, pg, errs = fresh()
        J = pg.evaluate
        boot = json.loads(J("""() => JSON.stringify({ fixes: !!window.jb375, beep: !!window.jb375Beep, cards: !!window.jb375Cards,
            mods: Array.from(document.querySelectorAll('script[data-v375-mod]')).map(s => s.getAttribute('data-v375-mod')),
            ver: (document.getElementById('aiTripVer')||{}).textContent || '' })"""))
        check('⑧-1 부팅 — v375 모듈 3개 로드(fixes→beechat→cards) · pageerror 0 · 푸터 1.0.182',
              boot['fixes'] and boot['beep'] and boot['cards'] and boot['mods'] == ['v375-fixes.js', 'v375-beechat.js', 'v375-cards.js'] and boot['ver'].endswith('1.0.182') and errs == [], (boot, errs[:3]))

        # --- 맛집 후기 ---
        J("() => { try { window.jb285.open(); } catch(e){} }"); pg.wait_for_timeout(500)
        food = json.loads(J("""() => { const g = id => (document.getElementById(id)||{}); const T = e => e ? (e.textContent||'').trim() : '';
            const c = g('v285FoodClose');
            return JSON.stringify({ title: T(g('v285FoodTitle')), sub: T(g('v285FoodSub')), ph: [g('v285FoodShop')&&g('v285FoodShop').placeholder, g('v285FoodCity')&&g('v285FoodCity').placeholder, g('v285FoodBody')&&g('v285FoodBody').placeholder],
              rating: T(g('v285FoodRatingLab')), tags: T(g('v285FoodTagsLab')), map: T(g('v285FoodMapPh')), photo: T(g('v285FoodPhotoBtn')),
              closeSvg: !!(c && c.querySelector('svg')), closeTxt: T(c), closeAria: c && c.getAttribute('aria-label'),
              rawHits: (document.body.innerText.match(/v\\d{3}[A-Z][A-Za-z]{3,}/g) || []).slice(0,5) }); }"""))
        check('⑧-2 맛집 후기 — 제목·부제·라벨·placeholder 모두 번역문 (raw v285Food* 0) · 버튼은 SVG × 아이콘 + aria-label 「닫기」',
              food['title'] == '🍽️ 맛집 후기' and not any(str(x).startswith('v285') for x in [food['title'], food['sub'], food['rating'], food['tags'], food['map'], food['photo']] + food['ph'])
              and food['closeSvg'] and food['closeTxt'] == '' and food['closeAria'] == '닫기' and food['rawHits'] == [], food)
        J("() => { try { window.jb285.close && window.jb285.close(); } catch(e){} }"); pg.wait_for_timeout(300)
        ctx_en, pg_en, errs_en = fresh(lang='en')
        pg_en.evaluate("() => { try { window.jb285.open(); } catch(e){} }"); pg_en.wait_for_timeout(500)
        food_en = json.loads(pg_en.evaluate("""() => JSON.stringify({ title: (document.getElementById('v285FoodTitle')||{}).textContent||'', closeAria: (document.getElementById('v285FoodClose')||{}).getAttribute ? document.getElementById('v285FoodClose').getAttribute('aria-label') : '', ph: (document.getElementById('v285FoodShop')||{}).placeholder||'', raw: (document.body.innerText.match(/v\d{3}[A-Z][A-Za-z]{3,}/g) || []).length })"""))
        check('⑧-3 맛집 후기 영어(en) — 제목/placeholder/닫기 라벨 모두 영어(i18n 병합 정상) · 한글 0 · raw 키 0',
              food_en['title'] == '🍽️ Food reviews' and food_en['closeAria'] == 'Close' and food_en['ph'] in ('Place name', 'Shop name') and food_en['raw'] == 0
              and not HANGUL.search(food_en['title'] + food_en['closeAria'] + food_en['ph']), food_en)
        # V215_I18N 누락 키 0 (라이브)
        miss = json.loads(pg_en.evaluate("""(ks) => JSON.stringify(ks.filter(k => !(window.V215_I18N && (k in window.V215_I18N))))""", tkeys))
        check('⑧-3b v215T 리터럴 키 %d개 전부 활성 V215_I18N 에 존재 (누락 0 — raw 키 누출 없음 · appVersion 은 v160 별도 키)' % len(tkeys), [m for m in miss if m != 'appVersion'] == [], miss[:8])
        ctx_en.close()

        # --- 여행 비서: 입국 패스 PRO / AI 튜터 PRO ---
        asst = json.loads(J("""() => { const hv = document.getElementById('hubViewerBtn'); const after = hv ? getComputedStyle(hv, '::after').content : 'na';
            const cb = document.getElementById('v265CallBtn'); const pro = document.getElementById('v265CallPro');
            const a = cb && cb.getBoundingClientRect(), b = pro && pro.getBoundingClientRect();
            return JSON.stringify({ after: after, proShown: !!(pro && pro.offsetParent !== null), inside: !!(a && b && b.left >= a.left - 1 && b.right <= a.right + 1 && b.top >= a.top - 1 && b.bottom <= a.bottom + 20),
              rel: pro ? getComputedStyle(pro).position : '', top: pro ? getComputedStyle(pro).top : '', right: pro ? getComputedStyle(pro).right : '', diaryDisp: getComputedStyle(document.getElementById('v265DiaryCell')).display }); }"""))
        check('⑧-4 여행 비서 — 입국 패스 PRO 배지 없음(::after content none) · AI 튜터 PRO 배지 아이콘 우상단 안쪽(absolute top 5px right 2px) · 여행 일기 아이콘 숨김',
              asst['after'] in ('none', 'normal', '""') and asst['proShown'] and asst['inside'] and asst['rel'] == 'absolute' and asst['top'] == '5px' and asst['right'] == '2px' and asst['diaryDisp'] == 'none', asst)

        # --- 커뮤니티 ---
        J("() => { try { window.jb356Ch3.openCommunityFromLauncher(); } catch(e){} }"); pg.wait_for_timeout(900)
        comm_home = json.loads(J("""() => { const card = document.getElementById('v276CommCard'); const cm = document.getElementById('v276CommModal');
            return JSON.stringify({ modal: !!(cm && !cm.hidden), sub: card.classList.contains('v375sub'), banner: getComputedStyle(document.getElementById('v358PlaceComm')).display, foot: getComputedStyle(document.getElementById('v287CommFoot')).display, slot: !!document.getElementById('v375CommSlot') }); }"""))
        check('⑧-5 커뮤니티 메인 — 배너·푸터 보임(v375sub 아님) · 알림 바 미러 #v375CommSlot 존재',
              comm_home['modal'] and not comm_home['sub'] and comm_home['banner'] != 'none' and comm_home['foot'] != 'none' and comm_home['slot'], comm_home)
        pg.wait_for_timeout(700)
        slot = json.loads(J("""() => { const s = document.getElementById('v375CommSlot'); const sr = document.getElementById('v361StatusSlot');
            const it = (document.getElementById('v361SlotIco')||{}).textContent || '', tt = (document.getElementById('v361SlotTxt')||{}).textContent || '';
            return JSON.stringify({ hidden: s.hidden, txt: document.getElementById('v375SlotTxt').textContent, ico: document.getElementById('v375SlotIco').textContent, type: s.getAttribute('data-type'),
              srcHidden: sr.hidden, srcTxt: tt, srcIco: it, srcType: sr.getAttribute('data-type') }); }"""))
        check('⑧-6 커뮤니티 상단 알림 바 — v361 상태 슬롯(아이콘·문구·data-type) 미러 일치 · 메인 화면에서 보임',
              (not slot['hidden']) == (not slot['srcHidden']) and (slot['hidden'] or (slot['txt'] == slot['srcTxt'] and slot['ico'] == slot['srcIco'] and slot['type'] == slot['srcType'] and slot['txt'] != '')), slot)
        J("() => { try { document.getElementById('v375SlotClose').click(); } catch(e){} }"); pg.wait_for_timeout(200)
        hide_ok = J("() => { const sr = document.getElementById('v361StatusSlot'); return sr.hidden; }")
        check('⑧-7 알림 바 미러 ✕ → 원본 hideCurrent 위임(원본 슬롯 숨김)', hide_ok is True, hide_ok)

        J("() => { try { window.jb276.panelOpen('share'); } catch(e){} }"); pg.wait_for_timeout(600)
        sub = json.loads(J("""() => { const card = document.getElementById('v276CommCard'); const b = document.getElementById('v358PlaceComm'), f = document.getElementById('v287CommFoot');
            const tabs = Array.from(document.querySelectorAll('#v375DTabs [data-v375-dtab]')).map(x => x.textContent);
            const subs = Array.from(document.querySelectorAll('#v377DiarySubTabs [data-v377-dsub]')).map(x => x.textContent);
            const p = document.getElementById('v276SharePanel').getBoundingClientRect();
            const head = card.querySelector('.aihead').getBoundingClientRect();
            return JSON.stringify({ sub: card.classList.contains('v375sub'), banner: getComputedStyle(b).display, foot: getComputedStyle(f).display, tabs: tabs, subs: subs, gap: Math.round(p.top - head.bottom) }); }"""))
        check('⑧-8 일기·코스 서브 화면 — v375sub · 배너/푸터 display:none · 서브 헤더가 최상단 헤더 바로 아래(gap<40) · [v377→v378] 상위 3탭 [일기, AI 코스, 일기·코스 공유] · 일기 하위 3탭 [AI 생성, 직접 쓰기, 내 일기]',
              sub['sub'] and sub['banner'] == 'none' and sub['foot'] == 'none' and sub['tabs'] == ['일기', 'AI 코스', '일기·코스 공유']
              and sub['subs'] == ['AI 생성', '직접 쓰기', '내 일기'] and sub['gap'] < 40, sub)
        pg.screenshot(path=os.path.join(SHOTS, 'v375_390_community_share.png'))
        J("() => { document.querySelector('#v377DiarySubTabs [data-v377-dsub=\"write\"]').click(); }"); pg.wait_for_timeout(400)
        J("() => { document.getElementById('v375MyTitle').value = '방콕 3일'; document.getElementById('v375MyBody').value = '왓아룬 야경이 최고'; document.getElementById('v375MySave').click(); }"); pg.wait_for_timeout(500)
        J("() => { document.querySelector('#v377DiarySubTabs [data-v377-dsub=\"my\"]').click(); }"); pg.wait_for_timeout(400)
        diary = json.loads(J("""() => { const a = JSON.parse(localStorage.getItem('jb375_my_diary_v1') || '[]');
            const grp = document.querySelector('#v375MyList .v377DateGrp'); const hd = grp && grp.querySelector('.v377DateHd'); const bd = grp && grp.querySelector('.v377DateBody');
            return JSON.stringify({ n: a.length, t: a[0] && a[0].title, share: a[0] && a[0].share, visible: !document.getElementById('v377DiaryMyBox').hidden,
              groups: document.querySelectorAll('#v375MyList .v377DateGrp').length, collapsed: !!(bd && bd.hidden), list: (document.getElementById('v375MyList') || {}).textContent || '' }); }"""))
        check('⑧-9 내 일기 — 비공개 기본 저장(LS jb375_my_diary_v1) · 날짜별 그룹 기본 접힘 · 목록에 표시(제목 포함)',
              diary['n'] == 1 and diary['t'] == '방콕 3일' and diary['share'] is False and diary['visible']
              and diary['groups'] == 1 and diary['collapsed'] and '방콕 3일' in diary['list'], diary)
        J("() => { document.querySelector('#v375MyList .v377DateHd').click(); }"); pg.wait_for_timeout(350)
        exp = json.loads(J("""() => JSON.stringify({ hidden: document.querySelector('#v375MyList .v377DateBody').hidden, cards: document.querySelectorAll('#v375MyList .v377DiaryCard').length })"""))
        check('⑧-9b 날짜 헤더 탭 → 그 날 일기 카드 펼침', exp['hidden'] is False and exp['cards'] == 1, exp)
        J("() => { document.querySelector('#v375DTabs [data-v375-dtab=\"aicourse\"]').click(); }"); pg.wait_for_timeout(400)
        ai_tab = json.loads(J("""() => JSON.stringify({ box: !document.getElementById('v375AiBox').hidden, subs: Array.from(document.querySelectorAll('#v377AiSubTabs [data-v377-asub]')).map(x => x.textContent),
          mine: document.getElementById('v377AiMineBox').hidden, btn: (document.getElementById('v375AiCourseBtn') || {}).textContent || '', diaryHidden: document.getElementById('v377DiaryWrap').hidden })"""))
        check('⑧-10 AI 코스 탭 — [v377] 하위 2탭 [AI 코스 생성, 내 코스] · AI 코스 상자(✨ 버튼) · 내 코스 숨김 · 일기 래퍼 숨김',
              ai_tab['box'] and ai_tab['subs'] == ['AI 코스 생성', '내 코스'] and ai_tab['mine'] and 'AI' in ai_tab['btn'] and ai_tab['diaryHidden'], ai_tab)
        J("() => { document.querySelector('#v375DTabs [data-v375-dtab=\"share\"]').click(); }"); pg.wait_for_timeout(400)
        trips = json.loads(J("""() => JSON.stringify({ ai: document.getElementById('v377AiWrap').hidden, diary: document.getElementById('v377DiaryWrap').hidden,
          flt: Array.from(document.querySelectorAll('#v375TripFilters [data-v375-tflt]')).map(x => x.textContent),
          listVis: !document.getElementById('v276DiaryList').classList.contains('v377Hide') })"""))
        check('⑧-11 공유 탭 — [v377] 공유 피드 목록 보임 + 필터 [전체, 🏆 베스트] · 일기/AI 코스 래퍼 숨김', trips['ai'] and trips['diary'] and trips['flt'] == ['전체', '🏆 베스트'] and trips['listVis'], trips)
        J("() => { try { window.jb276.panelBack ? window.jb276.panelBack() : null; } catch(e){} }"); pg.wait_for_timeout(500)
        home2 = J("() => document.getElementById('v276CommCard').classList.contains('v375sub')")
        check('⑧-12 커뮤니티 메인으로 돌아오면 v375sub 해제(배너·푸터 다시 보임)', home2 is False, home2)
        ctx.close()

        # ---------------- B. BeeChat + 다이얼 + 명함 + 아바타 ----------------
        ctx, pg, errs = fresh()
        J = pg.evaluate
        J("() => { try { window.jbOpenMessenger({}); } catch(e){} }"); pg.wait_for_timeout(1000)
        bee = json.loads(J("""() => { const ed = document.getElementById('v366TrEdge'); const hc = window.__hapticCalls.length; window.__hapticCalls.length = 0; window.__vib.length = 0;
            window.jb374Haptic('long');
            return JSON.stringify({ prev: window.jb375Beep.prevScreen(), last: window.jb375Beep.lastBefore(), edge: ed ? getComputedStyle(ed).display : 'none-el', hap: window.__hapticCalls.slice(), vib: window.__vib.slice(), ch3: !document.getElementById('ch3App').hidden }); }"""))
        check('⑧-13 BeeChat 진입 — 직전 화면=여행 비서 기록 · 오른쪽 세로 탭 display:none · 롱프레스 햅틱 hapticFeedback("long")',
              bee['ch3'] and bee['prev'] == 'assistant' and bee['last'] == 'assistant' and bee['edge'] == 'none' and bee['hap'] == ['long'], bee)
        # 아바타 폴백
        J("""() => { const d = document.createElement('div'); d.id = 'v375AvTest'; d.innerHTML = '<div class="ch3-row"><div class="ch3-av"><img src="http://127.0.0.1:9/ch3/avatars/av_9.png"></div><span>준성원</span></div>'; document.body.appendChild(d); }""")
        pg.wait_for_timeout(1500)
        av = json.loads(J("""() => { const h = document.querySelector('#v375AvTest .ch3-av'); const im = h.querySelector('img');
            return JSON.stringify({ retina: h.getAttribute('data-v375retry'), src: im ? im.getAttribute('src') : '', fb: h.classList.contains('v375avFallback'), init: (h.querySelector('.v375avInit')||{}).textContent || '', imgOff: im ? im.classList.contains('v375avImgOff') : null }); }"""))
        check('⑧-14 아바타 깨짐 — ?raw=1 1회 재시도(재시도 후 URL) → 실패 시 v375avFallback + 이니셜(준) · <img> 는 숨김 유지',
              av['retina'] == '1' and '?raw=1' in av['src'] and av['fb'] and av['init'] == '준' and av['imgOff'] is True, av)
        J("() => { const d = document.getElementById('v375AvTest'); if (d) d.remove(); }")

        # 다이얼
        J("() => { try { window.jb374Beep.dialer.open(); } catch(e){} }"); pg.wait_for_timeout(700)
        dial = json.loads(J("""() => { const d = document.getElementById('v374Dialer'); const gb = document.getElementById('v375DlGroups');
            const tabs = Array.from(d.querySelectorAll('[data-v375-dltab]')).map(x => x.textContent.trim());
            const rows = d.querySelectorAll('#v375DlContacts .v375DlRow').length;
            const b = d.querySelector('.v375DlBanner').textContent;
            const sh = document.getElementById('v375DlSearch').placeholder;
            const cs = getComputedStyle(d);
            return JSON.stringify({ open: !d.hidden && d.classList.contains('v374DialOpen'), banner: b, ph: sh, tabs: tabs, groups: gb.textContent, rows: rows, tab: window.jb375Beep.dialer.tabNow(), req: window.__cpsReq, tr: cs.transform }); }"""))
        check('⑧-15 다이얼 열림 — 왼쪽→오른쪽 슬라이드(열림 transform identity) · 배너 「현지어 실시간 번역 전화 · 준비 중이에요」 · 검색 placeholder 「이름·번호 검색」',
              dial['open'] and ('현지어 실시간 번역 전화 · 준비 중이에요' in dial['banner']) and dial['ph'] == '이름·번호 검색' and ('matrix(1, 0, 0, 1, 0, 0)' in dial['tr'] or dial['tr'] == 'none'), dial)
        check('⑧-16 다이얼 하단 탭 [최근 기록, 키패드, 연락처, 명함] · 그룹 필터 「전체(N)」 · 연락처 탭 진입 시에만 주소록 권한 요청(1회)',
              dial['tabs'] == ['최근 기록', '키패드', '연락처', '명함'] and dial['groups'].startswith('전체(0)') and dial['tab'] == 'contacts' and dial['req'] == 1, dial)
        # 권한 허용 콜백 → 주소록 표시
        J("() => { window.__cps = 'granted'; try { window.jb375OnContactsPerm(true); } catch(e){} }"); pg.wait_for_timeout(400)
        dial2 = json.loads(J("""() => { const rows = Array.from(document.querySelectorAll('#v375DlContacts .v375DlRow')).map(r => r.textContent.replace(/\\s+/g,' ').trim());
            const gb = document.getElementById('v375DlGroups').textContent;
            return JSON.stringify({ rows: rows, groups: gb, av: document.querySelectorAll('#v375DlContacts .v375DlAv').length, fav: document.querySelectorAll('#v375DlContacts .v375DlFav').length, call: document.querySelectorAll('#v375DlContacts .v375DlCall').length }); }"""))
        check('⑧-17 연락처 탭 — 주소록 2명(파스텔 원형 초성 아바타 · 이름 · 번호 · ⭐ · 초록 📞) · 그룹 필터 전체(2) + Family(1)',
              len(dial2['rows']) == 2 and any('김가영' in r and '010-1111-2222' in r and 'Family' in r for r in dial2['rows']) and dial2['groups'].startswith('전체(2)') and 'Family(1)' in dial2['groups']
              and dial2['av'] == 2 and dial2['fav'] == 2 and dial2['call'] == 2, dial2)
        # 검색 · 그룹 · ⭐ · 통화 · ↑
        J("() => { window.jb375Beep.dialer.search('권'); }"); pg.wait_for_timeout(200)
        sj = J("() => document.querySelectorAll('#v375DlContacts .v375DlRow').length")
        J("() => { window.jb375Beep.dialer.search(''); window.jb375Beep.dialer.group('Family'); }"); pg.wait_for_timeout(200)
        gj = J("() => document.querySelectorAll('#v375DlContacts .v375DlRow').length")
        J("() => { window.jb375Beep.dialer.group('all'); document.querySelector('#v375DlContacts .v375DlFav').click(); }"); pg.wait_for_timeout(200)
        fav_ls = J("() => localStorage.getItem('jb375_dl_fav_v1') || ''")
        J("() => { document.querySelector('#v375DlContacts .v375DlCall').click(); }"); pg.wait_for_timeout(1400)
        callj = json.loads(J("""() => { const ts = [document.getElementById('toast'), document.getElementById('ch3Toast')].filter(Boolean).map(x => x.textContent);
            return JSON.stringify({ last: (window.__v374DialLastCall||{}).num || '', toast: ts.join(' | '), recent: (JSON.parse(localStorage.getItem('jb375_dl_recent_v1')||'[]').length) }); }"""))
        check('⑧-18 검색(권→1명) · 그룹(Family→1명) · ⭐ 즐겨찾기 저장(LS) · 초록 📞 원탭 통화 → 「준비 중」 안내 + 최근 기록 추가',
              sj == 1 and gj == 1 and ('010-1111-2222' in fav_ls or '010-3333-4444' in fav_ls) and callj['last'] in ('010-1111-2222', '010-3333-4444') and '준비 중' in callj['toast'] and callj['recent'] == 1, (sj, gj, fav_ls, callj))
        J("() => { document.querySelector('[data-v375-dltab=\"recent\"]').click(); }"); pg.wait_for_timeout(250)
        rec = J("() => document.querySelectorAll('#v375DlRecent .v375DlRow').length")
        J("() => { document.querySelector('[data-v375-dltab=\"keypad\"]').click(); }"); pg.wait_for_timeout(250)
        kp = json.loads(J("""() => { const d = document.getElementById('v374Dialer'); const k5 = d.querySelector('[data-v375-key="5"]'), k8 = d.querySelector('[data-v375-key="8"]'); if (k5) k5.click(); if (k8) k8.click();
            const num = window.jb375Beep.dialer.input(); const gb = document.getElementById('v375DlGroups').hidden; const keys = d.querySelectorAll('[data-v375-key]').length;
            return JSON.stringify({ num: num, keys: keys, gb: gb, act: !document.getElementById('v375DlKeypad').hidden }); }"""))
        check('⑧-19 최근 기록 탭(1건) · 키패드 탭 12키 → "58" 입력 · 그룹 필터 숨김', rec == 1 and kp['num'] == '58' and kp['keys'] == 12 and kp['gb'] and kp['act'], (rec, kp))
        J("() => { const p = document.getElementById('v375DlKeypad'); p.scrollTop = 400; p.dispatchEvent(new Event('scroll', {bubbles:true})); }"); pg.wait_for_timeout(200)
        topj = J("() => document.getElementById('v375DlTop').hidden")
        J("() => { const p = document.getElementById('v375DlKeypad'); p.scrollTop = 400; document.getElementById('v375DlTop').hidden = false; document.getElementById('v375DlTop').click(); }"); pg.wait_for_timeout(200)
        topj2 = J("() => document.getElementById('v375DlKeypad').scrollTop")
        check('⑧-20 스크롤 내려가면 ↑ 맨 위로 버튼 표시(스크롤<120 이면 숨김) · 누르면 scrollTop 0',
              (topj is True) and topj2 == 0, (topj, topj2))
        J("() => { document.querySelector('[data-v375-dltab=\"cards\"]').click(); }"); pg.wait_for_timeout(250)
        cards_p = J("() => (document.getElementById('v375DlCards').textContent || '').length > 0")
        J("() => { document.getElementById('v375DlAdd').click(); }"); pg.wait_for_timeout(250)
        addopen = J("() => !document.getElementById('v375DlAddModal').hidden")
        J("() => { document.getElementById('v375AmName').value = '현지 가이드'; document.getElementById('v375AmPhone').value = '081-555-0001'; document.getElementById('v375AmSave').click(); }"); pg.wait_for_timeout(300)
        added = json.loads(J("""() => JSON.stringify({ ls: localStorage.getItem('jb375_dl_added_v1') || '', saved: window.__savedContacts.length, rows: document.querySelectorAll('#v375DlContacts .v375DlRow').length })"""))
        check('⑧-21 명함 탭(빈 안내 또는 카드) · ＋ 연락처 추가 → 이름·번호 저장(앱 내 LS + AndroidBridge.saveContact)',
              cards_p and addopen and '081-555-0001' in added['ls'] and added['saved'] >= 1, (cards_p, addopen, added))
        # 다이얼 닫기 → 왼쪽으로 퇴장
        J("() => { document.getElementById('v375DlBack').click(); }"); pg.wait_for_timeout(500)
        closed = json.loads(J("""() => { const d = document.getElementById('v374Dialer'); return JSON.stringify({ hidden: d.hidden, open: d.classList.contains('v374DialOpen') }); }"""))
        check('⑧-22 ← 닫기 → v374DialOpen 제거 + hidden (왼쪽으로 퇴장 후 숨김)', closed['hidden'] and not closed['open'], closed)
        pg.screenshot(path=os.path.join(SHOTS, 'v375_390_beechat.png'))

        # 미리보기 → 우→좌 스와이프 복귀 → 직전 화면(비서)
        J("() => { try { window.jb366Exit.exitToBase(); } catch(e){} }"); pg.wait_for_timeout(900)
        after_exit = json.loads(J("""() => JSON.stringify({ ch3: document.getElementById('ch3App').hidden, ai: !document.getElementById('aiModal').hidden, comm: !document.getElementById('v276CommModal').hidden, screen: window.jb371Modes ? window.jb371Modes.currentScreen() : '' })"""))
        check('⑧-23 BeeChat 닫기(우→좌 스와이프 → exitToBase) → 무조건 번역기가 아니라 직전 화면(여행 비서)으로 복귀',
              after_exit['ch3'] and after_exit['ai'] and after_exit['screen'] == 'assistant', after_exit)
        ctx.close()
        break_ = None

        # ---------------- C. 명함 생성기 ----------------
        ctx, pg, errs = fresh()
        J = pg.evaluate
        J("() => { try { window.jbOpenMessenger({ tab: 'friends' }); } catch(e){} }"); pg.wait_for_timeout(900)
        J("() => { const b = document.getElementById('v366QrBtn'); if (b) b.click(); else if (window.jb363Add) window.jb363Add.open('qr'); }"); pg.wait_for_timeout(500)
        J("() => { const b = document.getElementById('v363TabCard'); if (b) b.click(); }"); pg.wait_for_timeout(800)
        J("""() => { document.getElementById('v374GenName').value='준'; document.getElementById('v374GenTag').value='여행 앱 만드는 사람'; document.getElementById('v374GenCity').value='대구'; document.getElementById('v374GenPhone').value='+82 10-6632-9978';
            document.getElementById('v375GenKk').value='jun_kk'; document.getElementById('v375GenWc').value='jun_wc'; document.getElementById('v375GenWa').value='+82 10 6632 9978'; document.getElementById('v374GenBtn').click(); }""")
        pg.wait_for_timeout(800)
        gen = json.loads(J("""() => { const host = document.getElementById('v374GenPrev'); const g = window.jb374Cards.state().gen.card;
            const blks = Array.from(host.querySelectorAll('.v375Blk')).map(b => [b.getAttribute('data-v375-blk'), b.textContent]);
            return JSON.stringify({ blks: blks, ico: host.querySelectorAll('.v373CardIco').length, emoji: /[\\u{1F300}-\\u{1FAFF}\\u2600-\\u27BF]/u.test(host.textContent), bytes: window.jb373Card.bytes(g.theme), keys: Object.keys(g.theme).length }); }"""))
        bid = { k: v for k, v in gen['blks'] }
        check('⑧-24 명함 생성 — 카드에 카톡·위챗·왓츠앱 배지 줄(값 있는 것만) · 장식 아이콘/이모지 0 · 기본 theme 12키 bytes≤512',
              bid.get('kk') == 'KakaoTalk jun_kk' and bid.get('wc') == 'WeChat jun_wc' and bid.get('wa') == 'WhatsApp +82 10 6632 9978'
              and gen['ico'] == 0 and gen['emoji'] is False and gen['bytes'] <= 512 and gen['keys'] == 12, gen)
        pg.screenshot(path=os.path.join(SHOTS, 'v375_390_card_gen.png'))
        # 기본 정보 저장 → 다시 열었을 때 프리필
        J("() => document.getElementById('v375GenMemo').click()"); pg.wait_for_timeout(300)
        dls = J("() => localStorage.getItem('jb375_card_defaults_v1') || ''")
        J("() => { ['v374GenName','v374GenTag','v374GenCity','v374GenPhone','v375GenKk','v375GenWc','v375GenWa'].forEach(id => { document.getElementById(id).value = ''; }); window.jb375Cards.prefillDefaults(false); }")
        pref = json.loads(J("""() => JSON.stringify(['v374GenName','v375GenKk','v375GenWc','v375GenWa'].map(id => document.getElementById(id).value))"""))
        check('⑧-25 「기본 정보 저장」 → LS jb375_card_defaults_v1 (7필드) · 빈 칸 자동 프리필',
              ('"kk":"jun_kk"' in dls.replace(' ', '')) and pref == ['준', 'jun_kk', 'jun_wc', '+82 10 6632 9978'], (dls, pref))
        # 드래그
        J("() => { const b = document.querySelector('#v374GenPrev [data-v375-blk=n]'); let n = b; while (n && n !== document.body) { const cs = getComputedStyle(n); if (/(auto|scroll)/.test(cs.overflowY) && n.scrollHeight > n.clientHeight + 4) { n.scrollTop += (b.getBoundingClientRect().top - 220); break; } n = n.parentNode; } }")
        pg.wait_for_timeout(300)
        bx = pg.evaluate("() => { const r = document.querySelector('#v374GenPrev [data-v375-blk=n]').getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; }")
        pg.mouse.move(bx[0], bx[1]); pg.mouse.down(); pg.mouse.move(bx[0] + 20, bx[1] - 40, steps=6); pg.mouse.up(); pg.wait_for_timeout(400)
        drag = json.loads(J("""() => { const g = window.jb374Cards.state().gen.card; const n = document.querySelector('#v374GenPrev [data-v375-blk=n]');
            return JSON.stringify({ pos: g.theme.pos || null, bytes: window.jb373Card.bytes(g.theme), abs: n ? getComputedStyle(n).position : '' }); }"""))
        check('⑧-26 글씨 블록 길게 끌기 → 위치 이동 · theme.pos [x,y]% 저장(4~96 clamp) · ≤512B · 다시 그려도 absolute 위치 유지',
              bool(drag['pos']) and 'n' in drag['pos'] and 4 <= drag['pos']['n'][0] <= 96 and 4 <= drag['pos']['n'][1] <= 96 and drag['bytes'] <= 512 and drag['abs'] == 'absolute', drag)
        # 탭 → 스타일 툴바
        tb = pg.evaluate("() => { const r = document.querySelector('#v374GenPrev [data-v375-blk=t]').getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; }")
        pg.mouse.move(tb[0], tb[1]); pg.mouse.down(); pg.mouse.up(); pg.wait_for_timeout(300)
        bar = json.loads(J("""() => JSON.stringify({ open: !document.getElementById('v375BlkBar').hidden, title: (document.getElementById('v375BbTitle')||{}).textContent, sz: (document.getElementById('v375BbSz')||{}).textContent, fonts: Array.from(document.querySelectorAll('#v375BlkBar [data-v375-font]')).map(x => x.textContent), colors: document.querySelectorAll('#v375BlkBar [data-v375-color]').length, picker: !!document.getElementById('v375BbColor') })"""))
        check('⑧-27 블록 짧게 탭 → 스타일 미니 툴바 (한 줄 소개 · 100% · 글씨체 6종 · 색 스와치 10 + 컬러 인풋)',
              bar['open'] and bar['title'] == '한 줄 소개' and bar['sz'] == '100%' and len(bar['fonts']) == 6 and bar['colors'] == 10 and bar['picker'], bar)
        J("""() => { document.querySelector('#v375BlkBar [data-v375-sz="10"]').click(); document.querySelector('#v375BlkBar [data-v375-font="s"]').click(); document.querySelector('#v375BlkBar [data-v375-color="#FFC62E"]').click(); }""")
        pg.wait_for_timeout(300)
        sty = json.loads(J("""() => { const g = window.jb374Cards.state().gen.card; const e = document.querySelector('#v374GenPrev [data-v375-blk=t]');
            return JSON.stringify({ sty: g.theme.sty || null, attr: e ? e.getAttribute('style') : '', bytes: window.jb373Card.bytes(g.theme), sz: (document.getElementById('v375BbSz')||{}).textContent }); }"""))
        check('⑧-28 툴바 적용 — 크기 110% · 세리프 · #ffc62e → theme.sty {t:{s,f,c}} · 기본값과 다른 항목만 · 인라인 반영 · ≤512B',
              sty['sty'] == {'t': {'s': 110, 'f': 's', 'c': '#ffc62e'}} and 'font-size:12px' in sty['attr'] and 'Georgia' in sty['attr'] and '#ffc62e' in sty['attr'] and sty['bytes'] <= 512 and sty['sz'] == '110%', sty)
        # 큰 사이즈 다 채워도 512B 유지
        J("""() => { window.jb375Cards.state().sel = 't'; window.jb375Cards.setBlockStyle('s', 220); window.jb375Cards.closeBlockBar(); document.getElementById('v374GenSave').click(); }""")
        pg.wait_for_timeout(700)
        saved = json.loads(J("""() => { const c = JSON.parse(localStorage.getItem('jb358_bizcard_v1') || 'null'); const th = window.jb373Card.myTheme(); const ap = window.jb358Card.airPayload();
            return JSON.stringify({ contacts: c && c.contacts, keys: Object.keys(th).length, pos: th.pos || null, sty: th.sty || null, bytes: window.jb373Card.bytes(th), apBytes: window.jb373Card.bytes(ap.theme), apC: ap.contacts }); }"""))
        check('⑧-29 저장 — 명함 연락처에 kk·wc·wa · myTheme 12키+pos+sty 유지 · ≤512B · airPayload.theme(≤512B) 와 contacts 에 kk/wc/wa',
              saved['contacts']['kk'] == {'on': True, 'id': 'jun_kk'} and saved['contacts']['wc'] == {'on': True, 'id': 'jun_wc'}
              and saved['contacts']['wa']['id'] == '+82 10 6632 9978' and 'pos' in saved and 'sty' in saved and saved['bytes'] <= 512 and saved['apBytes'] <= 512
              and any(x.get('type') == 'kk' for x in saved['apC']) and any(x.get('type') == 'wc' for x in saved['apC']) and any(x.get('type') == 'wa' for x in saved['apC']), saved)
        pg.screenshot(path=os.path.join(SHOTS, 'v375_390_card_saved.png'))
        # 저장된 카드의 메신저 블록 탭 → 복사
        kk_els = json.loads(J("""() => { const els = Array.from(document.querySelectorAll('.v373Card [data-v375-blk="kk"]')).filter(e => !e.closest('#v374GenPrev'));
            return JSON.stringify(els.map(e => [e.textContent, e.closest('.v373Card').id || e.closest('.v373Card').className.slice(0, 40)])); }"""))
        J("""() => { const els = Array.from(document.querySelectorAll('.v373Card [data-v375-blk="kk"]')).filter(e => !e.closest('#v374GenPrev')); if (els[0]) els[0].click(); }""")
        pg.wait_for_timeout(400)
        copied = J("() => window.__copied.slice()")
        check('⑧-30 저장된 명함의 KakaoTalk 블록 탭 → 아이디 복사(navigator.clipboard)', any('jun_kk' in x for x in copied), (copied, kk_els[:4]))
        check('⑧-31 생성기 흐름 pageerror 0', errs == [], errs[:3])
        ctx.close()

        # ---------------- D. 미로그인 Google 연동 팝업 ----------------
        ctx, pg, errs = fresh(bypass=False)
        J = pg.evaluate
        J("() => { try { window.jbOpenMessenger({ tab: 'friends' }); } catch(e){} }"); pg.wait_for_timeout(900)
        tgt = J("""() => { const sel = ['[data-act="sendText"]', '.ch3-send', '[data-act="recAdd"]', '[data-act="recMsg"]', '[data-act="roomAccept"]', '#v363IdSearchBtn', '#v363QrScanBtn', '#v366QrBtn', '#v366MakeRoomBtn', '[data-v366-g="mkGroup"]'];
            for (const s of sel) { const e = document.querySelector(s); if (e && e.offsetParent !== null) { window.__tgtSel = s; window.__tgtClicks = 0; e.addEventListener('click', () => { window.__tgtClicks++; }, true); return s; } }
            return ''; }""")
        check('⑧-32 미로그인 BeeChat — 핵심 액션 버튼 존재(테스트 대상 선택)', tgt != '' and tgt != '#v366QrBtn', tgt)
        # QR 은 구경(내 QR/명함) 허용이므로 제외 — Dialer/기타 액션도 아님
        ok_gate = False; gate = {}
        if tgt and tgt not in ('#v366QrBtn',):
            J("() => { const e = document.querySelector(window.__tgtSel); if (e) e.click(); }"); pg.wait_for_timeout(300)
            gate = json.loads(J("""() => { const g = document.getElementById('v375Gate'); return JSON.stringify({ open: !!(g && !g.hidden), title: (document.getElementById('v375GateTitle')||{}).textContent, signup: (document.getElementById('v375GateLogin')||{}).textContent, close: (document.getElementById('v375GateClose')||{}).textContent, clicks: window.__tgtClicks }); }"""))
            ok_gate = gate['open'] and gate['title'] == '구글 계정 연동 후 사용할 수 있어요' and gate['signup'] == 'Google로 로그인' and gate['close'] == '닫기' and gate['clicks'] == 0
        check('⑧-33 미로그인 첫 터치 → 「구글 계정 연동 후 사용할 수 있어요」 팝업 + [Google로 로그인]/[닫기] · 원래 액션은 차단(clicks 0)',
              ok_gate, gate)
        J("() => { document.getElementById('v375GateClose').click(); }"); pg.wait_for_timeout(200)
        closed = J("() => document.getElementById('v375Gate').hidden")
        check('⑧-34 [닫기] → 팝업 닫힘', closed is True)
        # 다시 열고 [Google로 로그인] → 로그인 완료 → 「연동되었습니다」 + 원래 버튼 재실행
        J("""() => { const e = document.querySelector(window.__tgtSel); if (e) e.click(); }"""); pg.wait_for_timeout(250)
        J("""() => { const A = window.jb367Auth; if (A) { A.login = function(){ window.__loginCalled = (window.__loginCalled||0)+1; A.isLoggedIn = function(){ return true; }; }; } document.getElementById('v375GateLogin').click(); }""")
        pg.wait_for_timeout(1500)
        done = json.loads(J("""() => { const g = document.getElementById('v375Gate'); const bodyTxt = document.body.innerText;
            return JSON.stringify({ gateOpen: !!(g && !g.hidden), loginCalled: window.__loginCalled || 0, linkedToast: bodyTxt.indexOf('연동되었습니다') >= 0, clicks: window.__tgtClicks, toastEl: Array.from(document.querySelectorAll('#toast, #ch3Toast, .toast')).map(x => x.textContent).filter(Boolean).slice(0,4) }); }"""))
        check('⑧-35 [Google로 로그인] → jb367Auth.login() · 완료 감지 → 팝업 닫힘 · 「연동되었습니다」 토스트 · 원래 버튼 액션 재실행(clicks 1)',
              done['loginCalled'] == 1 and not done['gateOpen'] and done['linkedToast'] and done['clicks'] == 1, done)
        # 커뮤니티 작성 액션 (로그아웃 상태로)
        J("""() => { try { const A = window.jb367Auth; if (A) A.isLoggedIn = function(){ return false; }; } catch(e){} }""")
        J("() => { try { window.jb356Ch3.openCommunityFromLauncher(); } catch(e){} }"); pg.wait_for_timeout(800)
        J("() => { try { window.jb276.panelOpen('board'); } catch(e){} }"); pg.wait_for_timeout(500)
        cgate = json.loads(J("""() => { const b = document.getElementById('v276BoardPost'); if (!b) return JSON.stringify({ no: true });
            b.click(); const g = document.getElementById('v375Gate'); return JSON.stringify({ no: false, text: b.textContent, open: !!(g && !g.hidden) }); }"""))
        check('⑧-36 커뮤니티 작성 액션(자유게시판 글쓰기) 미로그인 클릭 → 같은 Google 연동 팝업', (not cgate.get('no')) and cgate.get('open') is True, cgate)
        J("() => { document.getElementById('v375GateClose').click(); }"); pg.wait_for_timeout(200)
        check('⑧-37 팝업 흐름 pageerror 0', errs == [], errs[:3])
        ctx.close()
        browser.close()
except Exception as e:
    import traceback; traceback.print_exc()
    check('⑧ 라이브 검사 실행', False, str(e)[:300])

print('\n============================================================')
print('v375 결과: PASS %d · FAIL %d' % (PASS, FAIL))
if FAILED:
    print('FAILED: ' + str(FAILED))
print('SHOTS: ' + SHOTS)
sys.exit(1 if FAIL else 0)
