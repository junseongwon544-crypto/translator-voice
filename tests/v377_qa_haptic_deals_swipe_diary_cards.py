#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v377 검사 — June bee v377 (1.0.182 / versionCode 382)
  ① 📳 탭 진동(햅틱) 보강 — BeeChat 하단 탭 · 비서 홈 격자 타일 · 비서 헤더(날씨·Pro·설정) · 전체 도구/전체 메뉴
      + 네이티브 tap 직접 진동 VibrationEffect.createOneShot(13ms, 진폭 190) 우선 · 실패 시 KEYBOARD_TAP 폴백
  ② 🎁 커뮤니티 「제휴 특가」 프리미엄 잠금 해제 — 무료 포함 모든 회원 열람 가능
  ③ 👆 분할 탭 화면 — 화면 아무 데서나 좌우 스와이프 전환 (QR↔명함 · 내 명함↔명함 지갑 · 일기·코스 3탭 · AI 코스 2탭 …)
  ④ 🎨 「디자인 선택」 패널 압축(납작) 버그 수정 + 내부 스크롤(overscroll-behavior:contain · flex:0 0 auto · min-height 42px)
  ⑤ 🎨 선택한 디자인 미리보기 스와치 + 최근 선택 칩(최대 4 · 현재 on)
  ⑥ 🪪 내 명함 생성기 — 기본은 이름 칸만 · 이름을 쓰면 아래 칸 펼침 · 비우면 접힘 · 미리 채워진 경우 유지
  ⑦ 🔙 친구 추가 → 프로필 편집을 닫으면 친구 추가(QR) 창으로 복귀 · 다른 경로는 BeeChat 메인 유지
  ⑧ 📔 커뮤니티 〈일기·코스〉 2단 폴더 — 상위 [일기, AI 코스, 공유] · 일기 하위 [AI 생성, 직접 쓰기, 내 일기]
      · AI 코스 하위 [AI 코스 생성, 내 코스] · 내 일기 날짜별 기본 접힘 · 공유 📥 내 일기로 저장 · 중복 안내 1회
  실행: LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v377_qa_haptic_deals_swipe_diary_cards.py
"""
import glob, hashlib, json, os, re, struct, subprocess, sys, zipfile
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MOD_DIR = os.path.join(ROOT, 'modules')
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android/app/src/main/assets')
SHOTS = '/workspace/work/v377-shots'
os.makedirs(SHOTS, exist_ok=True)
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
APK = '/workspace/work/june-bee-v382-1.0.182-debug.apk'
KOT_DIR = os.path.join(ROOT, 'android/app/src/main/java/com/junseongwon/translatorvoice')
LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]')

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
MAIN = open(os.path.join(KOT_DIR, 'MainActivity.kt'), encoding='utf-8').read()
V318 = mod('v318-stereo-tier.js'); V376TH = mod('v376-themes.js'); V377H = mod('v377-haptic.js'); V377S = mod('v377-swipe.js'); V377C = mod('v377-cards.js')
V374UI = mod('v374-ui.js'); V375FIX = mod('v375-fixes.js'); V363ADD = mod('v363-beechat-add.js'); CH3 = mod('ch3-messenger.js'); V366EXIT = mod('v366-exit.js')

# ============================================================
print('\n[⓪ 버전 1.0.182 / 377 · index 용량 · 미러 · esprima · 로더 · 공지 · APK]')
# ============================================================
check('⓪-1 build.gradle.kts versionCode 382 · versionName "1.0.182" · useLegacyPackaging = false',
      re.search(r'versionCode\s*=\s*382\b', GRADLE_TXT) is not None and 'versionName = "1.0.182"' in GRADLE_TXT and 'useLegacyPackaging = false' in GRADLE_TXT)
check('⓪-2 index.html 버전 — 1.0.182 푸터 2곳 · V265_VERSION 177/377 · 1.0.176 잔존 0 · 4,290,000 B 이하 (%d B)' % os.path.getsize(INDEX),
      html.count('June bee Version 1.0.182') == 2 and "var V265_VERSION = '1.0.' + '182', V265_VERSION_CODE = 382;" in html
      and '1.0.176' not in html and os.path.getsize(INDEX) <= 4290000)
check('⓪-3 v160 appVersion 1.0.182 (7개) · v349 verFallback · v342 오류보고 1.0.182/377',
      mod('v160-i18n.js').count('June bee Version 1.0.182') == 7 and 'June bee Version 1.0.182' in mod('v349-fixes.js')
      and "var VERSION = '1.0.182', VERSION_CODE = 382;" in mod('v342-beechat-error-report.js'))
check('⓪-4 v377Loader — v347-gems 가 3개 모듈(haptic→swipe→cards) async=false · data-v377-mod · index 직접 태그 0',
      "var files = ['v377-haptic.js', 'v377-swipe.js', 'v377-cards.js'];" in GEMS and 'v377Loader' in GEMS
      and "sc.setAttribute('data-v377-mod', files[i]);" in GEMS and 'sc.async = false;' in GEMS
      and 'v377-haptic.js' not in html and 'v377-swipe.js' not in html and 'v377-cards.js' not in html)
mism = []
if sha(INDEX) != sha(os.path.join(ASSETS, 'index.html')): mism.append('index.html')
for f in sorted(os.listdir(MOD_DIR)):
    if not f.endswith('.js'): continue
    ap = os.path.join(ASSETS, 'modules', f)
    if (not os.path.exists(ap)) or sha(os.path.join(MOD_DIR, f)) != sha(ap): mism.append(f)
check('⓪-5 assets 미러 해시 일치 (index.html + modules/*.js)', mism == [], mism[:4])
try:
    import esprima
    bad = []
    for f in sorted(os.listdir(MOD_DIR)):
        if not f.endswith('.js'): continue
        try: esprima.parseScript(open(os.path.join(MOD_DIR, f), encoding='utf-8').read())
        except Exception as e: bad.append((f, str(e)[:80]))
    check('⓪-6 esprima 구문 검사 — modules/*.js 전체 OK (ES5)', bad == [], bad[:4])
except ImportError:
    print('  SKIP esprima 없음')
check('⓪-7 v377 모듈 3종 존재 · 내보내기 (jb377Haptic·jb377Swipe·jb377Cards)',
      all(x in s for s, x in [(V377H, 'window.jb377Haptic'), (V377S, 'window.jb377Swipe'), (V377C, 'window.jb377Cards')])
      and all(os.path.exists(os.path.join(MOD_DIR, f)) for f in ['v377-haptic.js', 'v377-swipe.js', 'v377-cards.js']))
ok7 = True; det7 = []
for lg, ttl in [('ko', 'June bee v382 업데이트'), ('en', 'June bee v382 Update'), ('ja', 'June bee v382 アップデート'), ('zh', 'June bee v382 更新'), ('th', 'June bee v382 อัปเดต'), ('vi', 'June bee v382 cập nhật'), ('es', 'June bee v382 actualización')]:
    i = NOTICES.find(lg + ":'<div class=\"ncard\"><b class=\"nttl\">" + ttl)
    if i < 0: ok7 = False; det7.append(lg); continue
    seg = NOTICES[i:i + 6000]; end = seg.find('</span></div>'); seg = seg[:end]
    if lg != 'ko' and HANGUL.search(seg): ok7 = False; det7.append(lg + ':hangul')
check('⓪-8 notices.js 최상단 v377 공지 7개 국어 · 비한국어 한글 0 · 바로 아래 v376 카드', ok7, det7)
check('⓪-9 notices.js v377 아래 v376·v375·v374·v373 이력 보존',
      NOTICES.find('June bee v379') < NOTICES.find('June bee v377') < NOTICES.find('June bee v376') < NOTICES.find('June bee v375') < NOTICES.find('June bee v374') < NOTICES.find('June bee v373'))

print('\n[⓪-B APK (v377) — arm64 .so 6/6 16KB · badging 377/1.0.182 · v377 모듈 포함]')
if os.path.exists(APK):
    z = zipfile.ZipFile(APK)
    fh = open(APK, 'rb')
    sos = sorted(n for n in z.namelist() if n.startswith('lib/arm64-v8a/') and n.endswith('.so'))
    rows = []; allok = len(sos) == 6
    for n in sos:
        info = z.getinfo(n)
        fh.seek(info.header_offset); lh = fh.read(30)
        fnlen = struct.unpack('<H', lh[26:28])[0]; exlen = struct.unpack('<H', lh[28:30])[0]
        doff = info.header_offset + 30 + fnlen + exlen
        fh.seek(doff); head = fh.read(64)
        e_phoff = struct.unpack('<Q', head[32:40])[0]; e_phentsize = struct.unpack('<H', head[54:56])[0]; e_phnum = struct.unpack('<H', head[56:58])[0]
        fh.seek(doff + e_phoff); aligns = []
        for _ in range(e_phnum):
            p = fh.read(e_phentsize)
            if struct.unpack('<I', p[0:4])[0] == 1: aligns.append(hex(struct.unpack('<Q', p[48:56])[0]))
        ok = (info.compress_type == 0 and doff % 16384 == 0 and aligns and all(a == '0x4000' for a in aligns))
        allok = allok and bool(ok); rows.append((n.split('/')[-1], info.compress_type, doff % 16384, aligns))
    check('APK-1 arm64-v8a .so 6종 — stored · data offset % 16384 == 0 · ELF LOAD p_align 0x4000 (6/6 PASS)', allok, rows)
    check('APK-2 크기 %.1f MB · sha256 앞 16자 %s' % (os.path.getsize(APK) / 1048576.0, sha(APK)[:16]), os.path.getsize(APK) > 1000000)
    zls = glob.glob('/workspace/tools/android-sdk/build-tools/*/zipalign'); aapts = glob.glob('/workspace/tools/android-sdk/build-tools/*/aapt2')
    if zls and aapts:
        r = subprocess.run([sorted(zls)[-1], '-c', '-P', '16', '-v', '4', APK], capture_output=True, text=True)
        check('APK-3 zipalign -c -P 16 -v 4 → Verification successful', r.returncode == 0 and 'Verification successful' in (r.stdout or ''), (r.returncode, (r.stdout or '')[-200:]))
        bg = subprocess.run([sorted(aapts)[-1], 'dump', 'badging', APK], capture_output=True, text=True).stdout or ''
        check('APK-4 aapt2 badging versionCode 382 · versionName 1.0.182 · package com.junseongwon.translatorvoice',
              "versionCode='382'" in bg and "versionName='1.0.182'" in bg and 'com.junseongwon.translatorvoice' in bg, bg[:200])
    names = set(z.namelist())
    in_apk_idx = z.read('assets/index.html').decode('utf-8', 'ignore') if 'assets/index.html' in names else ''
    check('APK-5 APK assets — modules/v377-haptic.js·v377-swipe.js·v377-cards.js 포함 · assets/index.html 1.0.182',
          'assets/modules/v377-haptic.js' in names and 'assets/modules/v377-swipe.js' in names and 'assets/modules/v377-cards.js' in names
          and 'June bee Version 1.0.182' in in_apk_idx)
else:
    check('APK 존재: ' + APK, False, 'APK 없음')

# ============================================================
print('\n[① 정적 — 탭 진동(햅틱) 보강]')
# ============================================================
tap_seg = MAIN[MAIN.find('fun hapticFeedback(kind: String): Boolean'):MAIN.find('fun hapticFeedback(kind: String): Boolean') + 3600]
check('①-1 MainActivity hapticFeedback — tap 도 VibrationEffect.createOneShot(13L, 190) 직접 진동(API 26+) 우선 · 실패 시 KEYBOARD_TAP → VIRTUAL_KEY 폴백',
      'VibrationEffect.createOneShot(13L, 190)' in tap_seg and 'val c = android.view.HapticFeedbackConstants.KEYBOARD_TAP' in tap_seg
      and 'if (!tapped)' in tap_seg and 'VibrationEffect.createOneShot(50L, 240)' in tap_seg)
check('①-2 롱프레스(50ms·진폭 240) 유지 · KEYBOARD_TAP/VIRTUAL_KEY 폴백 유지 · tap 13ms 가 long 50ms 보다 가볍다',
      tap_seg.find('createOneShot(50L, 240)') < tap_seg.find('createOneShot(13L, 190)') and 'VIRTUAL_KEY' in tap_seg)
check('①-3 v377-haptic — jb374Haptic 래퍼(__v377) · tap → hapticFeedback("tap") · 실패 시 navigator.vibrate(15) 폴백',
      "prev.__v377" in V377H and "w.__v377 = true" in V377H and "window.jb374Haptic = w" in V377H
      and "B.hapticFeedback('tap')" in V377H and 'navigator.vibrate(15)' in V377H and 'long' in V377H)
check('①-4 캡처 위임 리스너 1개(pointerdown) — BeeChat 하단 탭(.ch3-tab · [data-act="tab"]) · 비서 격자(#v214IconGrid) · 비서 헤더(.aihead button) · 전체 도구/전체 메뉴',
      V377H.count("document.addEventListener('pointerdown'") == 1 and "window.__v377HapticWire" in V377H
      and ".ch3-tab,.ch3-tabs [data-act=\"tab\"],[data-act=\"tab\"][data-tab]" in V377H and "closest('#v214IconGrid')" in V377H
      and "#aiModal .aihead button" in V377H and "#v240AllToolsBtn" in V377H and '[data-v269-run="alltools"]' in V377H)
check('①-5 중복 진동 방지 — 정밀 seq(last) 방식 · v377-swipe/v374-ui 스와이프 클릭 뒤 이미 울렸으면 hap 생략',
      'last: function () { return { kind: lastKind, at: lastAt, seq: seq }; }' in V377H and 'H.last().seq' in V377S and 'H377.last().seq' in V374UI)

# ============================================================
print('\n[② 정적 — 커뮤니티 제휴 특가 전 회원 공개]')
# ============================================================
blk = V318.split('var BLOCK_IDS = ')[1].split(';')[0]
check('②-1 v318 — BLOCK_IDS 에서 v276IcoDeals 제거 · 등급 차단 분기/guidePremium(\'deals\') 제거',
      'v276IcoDeals' not in blk and "id === 'v276IcoDeals'" not in V318 and "guidePremium('deals')" not in V318)
check('②-2 다른 등급 잠금은 유지 — meet(chatMeetAllowed) · v210RetModeBtn · v221EarBtn 등 BLOCK_IDS 그대로',
      'v276IcoMeet:1' in blk and 'v210RetModeBtn:1' in blk and 'v221EarBtn:1' in blk
      and "if(!chatMeetAllowed()){ block = true; guidePremium('meet'); }" in V318 and "id === 'v210RetModeBtn'" in V318)

# ============================================================
print('\n[③④⑤⑥⑦⑧ 정적]')
# ============================================================
check('③-1 v377-swipe — 탭바 밖(패널) 스와이프 · |dx|>=50 · |dx|>|dy|*1.5 · 800ms · 화면에 보이는 맨 위 탭 그룹(가까운 순 · 끝 칸이면 바깥 그룹 폴백)',
      'THRESH = 50, RATIO = 1.5, MAXMS = 800' in V377S and 'function findGroups' in V377S and 'nextTabOf' in V377S
      and 'elementFromPoint' in V377S and 'function inHorizScroller' in V377S and 'function v374Handles' in V377S
      and 'function switchGroup' in V377S and "closest('input,textarea,select" in V377S and '.v376FreeBlk' in V377S)
check('③-2 v377-swipe — BeeChat 메인(#ch3App)·번역 전화 다이얼(#v374Dialer)·흡연실(#v374SmWrap)은 각자 제스처에 맡기고 제외 · v374 탭바 위 시작은 건너뜀',
      "l.closest('#ch3App') || l.closest('#v374Dialer') || l.closest('#v374SmWrap')" in V377S and "ch3Tabs5" in V377S and 'v374Handles(s.tg)' in V377S)
check('③-3 v374-ui 스와이프 탭 — 기존 임계값 앵커 유지 + 클릭 핸들러가 이미 진동시켰으면 중복 hap 생략',
      "closest('.v363-tabs,[role=\"tablist\"],.v374SwipeTabs')" in V374UI and 'Math.abs(dx) < 50' in V374UI and 'Math.abs(dy) * 1.5' in V374UI and 'n377b === n377' in V374UI)
check('④-1 v376-themes CSS — #v376DesignPanel>*{flex:0 0 auto} · .v376dpCat flex:0 0 auto · .v376dpHead flex:0 0 auto · overscroll-behavior:contain · touch-action:pan-y',
      '#v376DesignPanel>*{flex:0 0 auto}' in V376TH and '.v376dpCat{border-radius:12px;border:1.5px solid var(--line,#e2e8f0);overflow:hidden;flex:0 0 auto}' in V376TH
      and 'overscroll-behavior:contain' in V376TH and 'touch-action:pan-y' in V376TH and '.v376dpHeadBtn{' in V376TH and 'min-height:42px' in V376TH)
check('⑤-1 v376-themes — 선택 디자인 미리보기 스와치(.376DbSw → .v376DbSw) + 최근 선택 칩(최대 4 · 현재 on · jb377_recent_themes_v1)',
      '.v376DbSw' in V376TH and 'jb377_recent_themes_v1' in V376TH and 'function recentPush' in V376TH and 'function paintRecentChips' in V376TH
      and '.v377DbChip.on' in V376TH and 'data-v377-recent' in V376TH and 'data-v376-designbtn="1"' in V376TH)
check('⑥-1 v377-cards — 이름만 보임(접힘 .v377NameCollapsed > .v377GenFold) · #v374GenName input 이벤트로 펼침(.v377Unfold) · 비우면 접힘',
      '#v374GenBox.v377NameCollapsed > .v377GenFold{display:none !important}' in V377C and "addEventListener('input', onChange, true)" in V377C
      and "ev.target.id === 'v374GenName'" in V377C and 'v377GenFold' in V377C and 'v377Unfold' in V377C)
check('⑦-1 프로필 편집 복귀 — v363 openProfileEditFromId 가 __v363ReturnToAdd 기억 · takeReturnTab · ch3 sheetClose/backAction/saveProfile/closeApp + v366-exit closeCh3Sheet',
      '__v363ReturnToAdd' in V363ADD and 'takeReturnTab' in V363ADD and 'returnToAddAfterProfile' in CH3 and 'returnToAdd: returnToAddAfterProfile' in CH3
      and 'window.JB_CH3_MESSENGER.returnToAdd' in V366EXIT and 'takeReturnTab' in CH3)
check('⑧-1 v375-fixes — 상위 3탭(일기·AI 코스·공유) + 일기 하위 [AI 생성, 직접 쓰기, 내 일기] + AI 코스 하위 [AI 코스 생성, 내 코스] · 날짜별 접힘 · 공유 내 일기로 저장',
      "data-v375-dtab=\"diary\"" in V375FIX and "data-v375-dtab=\"aicourse\"" in V375FIX and "data-v375-dtab=\"share\"" in V375FIX
      and "data-v377-dsub=\"ai\"" in V375FIX and "data-v377-dsub=\"write\"" in V375FIX and "data-v377-dsub=\"my\"" in V375FIX
      and "data-v377-asub=\"gen\"" in V375FIX and "data-v377-asub=\"mine\"" in V375FIX
      and V375FIX.find('data-v377-dsub="ai"') < V375FIX.find('data-v377-dsub="write"') < V375FIX.find('data-v377-dsub="my"')
      and 'data-v377-date' in V375FIX and 'data-v377-save-diary' in V375FIX and 'dtabDiary:' in V375FIX and 'dtabShare:' in V375FIX)
check('⑧-2 중복 안내 정리 — 내 일기 빈 목록 안내는 한 곳(data-v377-empty)만 · myHint 는 직접 쓰기 탭에만',
      "data-v377-empty=\"1\"" in V375FIX and V375FIX.count("esc(t('myEmpty'))") == 1 and "esc(t('myHint'))" in V375FIX)

# ============================================================
# 라이브 (Chromium headless 390x844 · AndroidBridge mock)
# ============================================================
BRIDGE = r"""
(() => {
  window.__hapticCalls = []; window.__vib = [];
  try { navigator.vibrate = function(p){ window.__vib.push(p); return true; }; } catch(e){}
  const base = {
    ping: () => 'ok', isOnline: () => true, hasMicPermission: () => true, getAudioRoute: () => JSON.stringify({route:'SPEAKER'}),
    isDebugBuild: () => true, isIgnoringBatteryOptimizations: () => true, loadAllPrefs: () => '{}', savePref: () => true, appToken: () => 'apptok_v377',
    pinMessengerShortcut: () => 'ok', savePngToGallery: () => 'ok', beechatNotifMode: () => 'sound', beechatNotifSound: () => 'clean', beechatAllNotify: () => true,
    beechatGoogleClientId: () => '', beechatFcmToken: () => '', beechatPushDrain: () => '[]', getAudioDiag: () => '{}', beechatPreviewSound: () => true,
    beechatTestNotification: () => true, hasNotificationPermission: () => true, requestNotificationPermission: () => true,
    hapticFeedback: (k) => { window.__hapticCalls.push(k); return true; },
    contactsPermStatus: () => 'granted', requestContactsPermission: () => 'requested',
    contactsJson: () => JSON.stringify([]), saveContact: () => true, shareToApp: () => 'ok', shareText: () => 'ok', copyText: () => true
  };
  window.AndroidBridge = new Proxy(base, { get(t, p){ if (p in t) return t[p]; if (typeof p === 'string' && p.startsWith('__')) return undefined; return function(){ return ''; }; } });
  window.AndroidNative = { ok: true, tts: true, sr: true, translate: true };
  window.__jb375GateBypass = 1;
  window.__v377Swipe = function(x0, y0, x1, y1){
    function mk(type, x, y, target){
      var t = new Touch({ identifier: Date.now() % 100000, target: target, clientX: x, clientY: y });
      var ev = new TouchEvent(type, { bubbles: true, cancelable: true, touches: type === 'touchend' ? [] : [t], targetTouches: type === 'touchend' ? [] : [t], changedTouches: [t] });
      target.dispatchEvent(ev);
    }
    var s = document.elementFromPoint(x0, y0) || document.body;
    var e = document.elementFromPoint(x1, y1) || s;
    mk('touchstart', x0, y0, s); mk('touchend', x1, y1, e);
  };
  window.__v377FreePoint = function(el){
    var r = el.getBoundingClientRect();
    for (var yy = r.top + 6; yy < r.bottom - 6; yy += 12) {
      for (var xx = r.left + r.width * 0.2; xx < r.left + r.width * 0.85; xx += 20) {
        var at = document.elementFromPoint(xx, yy);
        if (!at) continue;
        if (at.closest('input,textarea,select,[contenteditable]')) continue;
        if (at.closest('[role="tablist"],.v363-tabs,.v374SwipeTabs')) continue;
        return { x: xx, y: yy };
      }
    }
    return { x: r.left + r.width * 0.2, y: r.top + r.height * 0.5 };
  };
})();
"""
INIT = ("try{localStorage.setItem('ui_lang_v1','ko');localStorage.setItem('jb371_screen_main_v1','assistant');localStorage.setItem('jb371_screen_left_v1','community');"
        "localStorage.setItem('jb180_seen_v1','1');localStorage.setItem('jb271_tr_manual_done','1');localStorage.setItem('jb271_as_manual_done','1');localStorage.setItem('jb271_asst_manual_done','1');"
        "localStorage.setItem('jb265_first_seen_v1','1');localStorage.setItem('jb265_first_notice_v1','1');localStorage.setItem('jb310_coach_done_v1','1');localStorage.setItem('jb310_coach_n_v1','3');localStorage.setItem('ai_onboard_done_v1','1');localStorage.setItem('jb382_nudge_done','1');"
        "localStorage.setItem('jb342_qr_hint_v1','1');localStorage.setItem('jb323_mock_ch3','1');localStorage.setItem('jb_ch3_mock_v1','1');localStorage.setItem('ai_key_gemini','x');}catch(e){}")

def J(pg, s): return pg.evaluate(s)
def JS(pg, s):
    r = pg.evaluate(s)
    try: return json.loads(r) if isinstance(r, str) else r
    except Exception: return r

with sync_playwright() as p:
    env = dict(os.environ); env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    browser = p.chromium.launch(headless=True, env=env, executable_path=EXE if os.path.exists(EXE) else None)
    ctx = browser.new_context(viewport={'width': 390, 'height': 844}, timezone_id='Asia/Seoul')
    ctx.add_init_script(BRIDGE); ctx.add_init_script(INIT)
    ctx.route('**/*', lambda r: r.continue_() if r.request.url.startswith('file://') else r.abort())
    pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.goto('file://' + INDEX); pg.wait_for_timeout(4200)

    print('\n[라이브-0 부팅 · v377 모듈 3종 로드]')
    boot = JS(pg, """() => JSON.stringify({ h: !!window.jb377Haptic, s: !!window.jb377Swipe, c: !!window.jb377Cards,
        mods: Array.from(document.querySelectorAll('script[data-v377-mod]')).map(s => s.getAttribute('data-v377-mod')),
        order: (window.jb377Haptic && window.jb377Haptic.version) === 377 })""")
    check('L0-1 부팅 — v377 모듈 3개 data-v377-mod 로드(순서 haptic→swipe→cards) · window.jb377* · pageerror 0',
          boot['h'] and boot['s'] and boot['c'] and boot['mods'] == ['v377-haptic.js', 'v377-swipe.js', 'v377-cards.js'] and boot['order'] and len(errs) == 0, (boot, errs[:2]))

    # ---------- ① 탭 진동 ----------
    print('\n[라이브-① 탭 진동 — BeeChat 하단 탭 · 비서 홈 격자 · 헤더 · 전체 도구]')
    J(pg, "() => { window.jbOpenMessenger({ tab: 'friends' }); }"); pg.wait_for_timeout(900)
    tabhap = JS(pg, """() => { window.__hapticCalls.length = 0; const tb = document.querySelector('#ch3Tabs5 .ch3-tab');
        tb.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true, cancelable: true, button: 0, isPrimary: true, pointerType: 'touch' }));
        return JSON.stringify({ hit: window.jb377Haptic.hitTarget(tb), calls: window.__hapticCalls.slice() }); }""")
    check('L1-1 BeeChat 하단 탭 pointerdown → jb377 hit=ch3tab · hapticFeedback("tap") · haptic seq 증가',
          tabhap['hit'] == 'ch3tab' and tabhap['calls'] == ['tap'], tabhap)
    ar = JS(pg, """() => { window.__hapticCalls.length = 0; const ab = document.querySelector('.ch3-tab.ch3-tabAuto');
        ab.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true, cancelable: true, button: 0, pointerType: 'touch' }));
        return JSON.stringify({ calls: window.__hapticCalls.slice(), tab: (window.JB_CH3_MESSENGER.getState() || {}).tab || '' }); }""")
    pg.wait_for_timeout(200)
    check('L1-2 자동 예약 탭(PRO 안내 토스트)도 pointerdown 진동 — 비활성 탭에서도 tap 1회', ar['calls'] == ['tap'], ar)
    J(pg, "() => { try { window.jb175.openAssistant(); } catch(e){} }"); pg.wait_for_timeout(800)
    gh = JS(pg, """() => { window.__hapticCalls.length = 0; const ids = ['v205PrepToggle', 'v210AirToggle', 'v205RestToggle', 'aiLiveBtn', 'hubViewerBtn', 'v210TransitBtn', 'v240AllToolsBtn', 'v265CallBtn'];
        const out = {};
        ids.forEach(function(id){ const e = document.getElementById(id); if (!e) return; window.__hapticCalls.length = 0;
          e.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true, cancelable: true, button: 0, pointerType: 'touch' }));
          out[id] = { hit: window.jb377Haptic.hitTarget(e), calls: window.__hapticCalls.slice() }; });
        return JSON.stringify(out); }""")
    grid_ok = all(v['hit'] == 'grid' and v['calls'] == ['tap'] for v in gh.values()) and len(gh) >= 8
    check('L1-3 비서 홈 격자 타일 %d개(출국 준비·공항·레스토랑·AI 렌즈·입국 패스·대중교통·전체 도구·AI 튜터) — 모두 hit=grid · tap 1회' % len(gh), grid_ok, gh)
    hd = JS(pg, """() => { window.__hapticCalls.length = 0; const ids = ['v240AiProLink', 'v265BgBtn', 'aiSettingsBtn', 'v357WxBtn'].filter(function(id){ return !!document.getElementById(id); });
        const out = {};
        ids.forEach(function(id){ const e = document.getElementById(id); window.__hapticCalls.length = 0;
          e.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true, cancelable: true, button: 0, pointerType: 'touch' }));
          out[id] = { hit: window.jb377Haptic.hitTarget(e), calls: window.__hapticCalls.slice() }; });
        return JSON.stringify(out); }""")
    check('L1-4 비서 헤더 우상단(Pro · 🎨 배경 · ⚙️ 설정 · 🌤️ 날씨) — 모두 tap 진동', bool(hd) and all(v['hit'] == 'aihead' and v['calls'] == ['tap'] for v in hd.values()), hd)
    J(pg, "() => { try { window.jb175.closeAssistant && window.jb175.closeAssistant(); } catch(e){} }"); pg.wait_for_timeout(600)
    at = JS(pg, """() => { window.__hapticCalls.length = 0; const b = document.getElementById('v234DrawerBtn');
        if (!b) return JSON.stringify({ none: true }); b.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true, cancelable: true, button: 0, pointerType: 'touch' }));
        return JSON.stringify({ hit: window.jb377Haptic.hitTarget(b), calls: window.__hapticCalls.slice() }); }""")
    check('L1-5 [v380] 번역기 하단 도크 개편 — 전체 메뉴 버튼(#v234DrawerBtn) pointerdown → hit=alltools · tap 진동', at.get('hit') == 'alltools' and at.get('calls') == ['tap'], at)
    # L1 의 pointerdown 이 실제로 연 퀵시트/백드롭을 닫아 다음 검사 화면을 가리지 않게 정리
    J(pg, "() => { const bd = document.getElementById('v347SheetBackdrop'); if (bd) { try { bd.click(); } catch(e){} } const sheets = Array.from(document.querySelectorAll('.v347sheet,.v347Sheet,.v347qsheet')).filter(x => x.offsetParent !== null); }")
    pg.wait_for_timeout(300)
    J(pg, "() => { document.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true })); }")
    pg.wait_for_timeout(300)
    bd_vis = J(pg, "() => { const bd = document.getElementById('v347SheetBackdrop'); return !bd || getComputedStyle(bd).display === 'none' || bd.hidden; }")
    if not bd_vis:
        J(pg, "() => { const bd = document.getElementById('v347SheetBackdrop'); if (bd) bd.style.display = 'none'; }")
    lg = JS(pg, """() => { window.__hapticCalls.length = 0; window.jb374Haptic('long'); const longCalls = window.__hapticCalls.slice();
        window.__hapticCalls.length = 0; window.jb374Haptic('tap'); return JSON.stringify({ long: longCalls, tap: window.__hapticCalls.slice() }); }""")
    check('L1-6 롱프레스는 기존 그대로 long · 탭은 tap (구분 유지)', lg['long'] == ['long'] and lg['tap'] == ['tap'], lg)
    shot_dir = SHOTS

    # ---------- ② 제휴 특가 무료 회원 열람 ----------
    print('\n[라이브-② 커뮤니티 제휴 특가 — 무료 등급에서 차단 없음]')
    J(pg, "() => { try { window.jb356Ch3.openCommunityFromLauncher(); } catch(e){} }"); pg.wait_for_timeout(900)
    J(pg, "() => { window.v338TierOverride = function(){ return 'free'; }; }")
    dl = JS(pg, """() => { const g = document.getElementById('v276Grid'); if (g && g.hidden) { try { window.jb276.panelBack(); } catch(e){} }
        const b = document.getElementById('v276IcoDeals'); if (!b) return JSON.stringify({ none: true });
        b.click();
        return JSON.stringify({ dealsVis: !document.getElementById('v310Deals').hidden, gridHidden: document.getElementById('v276Grid').hidden,
          title: (document.querySelector('#v310Deals .v310dHead h4') || {}).textContent || '' }); }""")
    pg.wait_for_timeout(300)
    check('L2-1 무료 회원(v338TierOverride=free)이 「제휴 특가」 탭 → #v310Deals 열림(차단/토스트 없음) · 제목 「제휴 특가」',
          dl.get('dealsVis') is True and dl.get('gridHidden') is True and '제휴 특가' in (dl.get('title') or ''), dl)
    dm = JS(pg, """() => { const d = document.getElementById('v310Deals'); return JSON.stringify({ hidden: d.hidden, rows: d.querySelectorAll('.v310dRow').length, note: (d.querySelector('.v310dNote') || {}).textContent || '' }); }""")
    check('L2-2 제휴 특가 패널 정상 렌더 — 실제 링크 행 ≥1 · 안내 문구 존재', dm['hidden'] is False and dm['rows'] >= 1, dm)
    J(pg, "() => { const b = document.getElementById('v310DealsBack'); if (b) b.click(); }"); pg.wait_for_timeout(300)

    # ---------- ③ 분할 탭 전역 스와이프 ----------
    print('\n[라이브-③ 분할 탭 아무 데서나 스와이프 — QR↔명함 · 내 명함↔명함 지갑 · 일기/AI 코스/공유]')
    J(pg, "() => { try { window.jb276.panelBack && window.jb276.panelBack(); } catch(e){} }"); pg.wait_for_timeout(300)
    J(pg, "() => { window.jbOpenMessenger({ tab: 'friends' }); }"); pg.wait_for_timeout(800)
    J(pg, "() => { window.jb363Add.open('qr'); }"); pg.wait_for_timeout(500)
    sw1 = JS(pg, """() => { const r = document.getElementById('v363Body').getBoundingClientRect();
        window.__v377Swipe(r.left + r.width * 0.8, r.top + r.height * 0.45, r.left + r.width * 0.2, r.top + r.height * 0.45);
        return JSON.stringify({ tab: window.jb363Add.tab(), active: Array.from(document.querySelectorAll('#v363Add .v363-tab.on')).map(x => x.textContent) }); }""")
    pg.wait_for_timeout(700)
    check('L3-1 친구 추가 QR — 탭바가 아닌 본문 패널에서 오른쪽→왼쪽 스와이프 → 명함 탭 전환', sw1['tab'] == 'card' and sw1['active'] == ['명함'], sw1)
    sw2 = JS(pg, """() => { const r = document.getElementById('v363Body').getBoundingClientRect(); const pt = window.__v377FreePoint(document.getElementById('v363Body'));
        window.__v377Swipe(pt.x, pt.y, pt.x + r.width * 0.5, pt.y);
        return JSON.stringify({ tab: window.jb363Add.tab(), active: Array.from(document.querySelectorAll('#v363Add .v363-tab.on')).map(x => x.textContent), pt: pt }); }""")
    pg.wait_for_timeout(600)
    check('L3-2 명함(서브탭 내 명함=첫 칸)에서 본문 왼쪽→오른쪽 스와이프 → 서브탭은 끝 칸이라 바깥 QR 탭으로 폴백 전환', sw2['tab'] == 'qr', sw2)
    J(pg, "() => document.getElementById('v363TabCard').click()"); pg.wait_for_timeout(900)
    sw3 = JS(pg, """() => { const pane = document.getElementById('v363PaneCard'); const pt = window.__v377FreePoint(pane);
        window.__v377Swipe(pt.x + 180, pt.y, pt.x, pt.y);
        return JSON.stringify({ sub: pane.getAttribute('data-v373-sub'), active: Array.from(document.querySelectorAll('#v373CardTabs button.on')).map(x => x.textContent), pt: pt }); }""")
    pg.wait_for_timeout(600)
    check('L3-3 명함 탭 패널에서 오른쪽→왼쪽 스와이프 → 서브탭 내 명함 → 명함 지갑', sw3['sub'] == 'wallet' and sw3['active'] == ['명함 지갑'], sw3)
    sw4 = JS(pg, """() => { const pane = document.getElementById('v363PaneCard'); const pt = window.__v377FreePoint(pane);
        window.__v377Swipe(pt.x, pt.y, pt.x + 180, pt.y);
        return JSON.stringify({ sub: pane.getAttribute('data-v373-sub'), active: Array.from(document.querySelectorAll('#v373CardTabs button.on')).map(x => x.textContent), pt: pt }); }""")
    pg.wait_for_timeout(600)
    check('L3-4 명함 지갑에서 왼쪽→오른쪽 스와이프 → 내 명함 복귀', sw4['sub'] == 'mine' and sw4['active'] == ['내 명함'], sw4)

    # ---------- ⑥ ⑦ 내 명함 생성기 접기 + 프로필 편집 복귀 (친구 추가 모달 안에서) ----------
    print('\n[라이브-⑥ 내 명함 생성기 이름만 → 입력하면 펼침]')
    J(pg, "() => { const i = document.getElementById('v374GenName'); i.value = ''; i.dispatchEvent(new Event('input', { bubbles: true })); }")
    pg.wait_for_timeout(350)
    f0 = JS(pg, """() => { const box = document.getElementById('v374GenBox'); const d = document.getElementById('v376GenDesign');
        const vis = function(e){ if (!e) return false; const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
        const nm = document.getElementById('v374GenName');
        return JSON.stringify({ collapsed: box.classList.contains('v377NameCollapsed'), fold: box.getAttribute('data-v377-fold'),
          nameVis: vis(nm), designVis: vis(d), btnVis: vis(document.getElementById('v374GenBtn')), foldedKids: box.querySelectorAll('.v377GenFold').length }); }""")
    check('L6-1 이름을 비우면 접힘 — .v377NameCollapsed · data-v377-fold=1 · 이름 칸만 보임 · 디자인 선택/생성 버튼 숨김 · 아래 칸 .v377GenFold',
          f0['collapsed'] and f0['fold'] == '1' and f0['nameVis'] and not f0['designVis'] and not f0['btnVis'] and f0['foldedKids'] >= 5, f0)
    J(pg, "() => { const i = document.getElementById('v374GenName'); i.value = '준'; }")  # 이벤트 없이 값만 미리 채워진 경우(저장된 기본값·프로그램 prefill)
    pg.wait_for_timeout(600)
    fp = JS(pg, """() => { const box = document.getElementById('v374GenBox'); const d = document.getElementById('v376GenDesign');
        const vis = function(e){ if (!e) return false; const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
        return JSON.stringify({ collapsed: box.classList.contains('v377NameCollapsed'), fold: box.getAttribute('data-v377-fold'), designVis: vis(d), val: document.getElementById('v374GenName').value }); }""")
    check('L6-0 이벤트 없이 값이 미리 채워진 경우(저장된 명함·prefill)도 동기화로 펼침 — .v377NameCollapsed 해제 · fold=0 · 디자인 선택 보임',
          (not fp['collapsed']) and fp['fold'] == '0' and fp['designVis'] and fp['val'] == '준', fp)
    J(pg, "() => { const i = document.getElementById('v374GenName'); i.value = '준'; i.dispatchEvent(new Event('input', { bubbles: true })); }")
    pg.wait_for_timeout(350)
    f1 = JS(pg, """() => { const box = document.getElementById('v374GenBox'); const d = document.getElementById('v376GenDesign');
        const vis = function(e){ if (!e) return false; const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
        return JSON.stringify({ collapsed: box.classList.contains('v377NameCollapsed'), fold: box.getAttribute('data-v377-fold'),
          designVis: vis(d), btnVis: vis(document.getElementById('v374GenBtn')), chip: box.querySelectorAll('.v374gf').length }); }""")
    check('L6-2 이름을 입력하면(input 이벤트) 아래 칸 펼침 — 접힘 해제 · data-v377-fold=0 · 디자인 선택/생성 버튼 보임',
          (not f1['collapsed']) and f1['fold'] == '0' and f1['designVis'] and f1['btnVis'], f1)
    f2 = JS(pg, """() => { const i = document.getElementById('v374GenName'); i.value = ''; i.dispatchEvent(new Event('input', { bubbles: true }));
        const box = document.getElementById('v374GenBox'); const r = box.classList.contains('v377NameCollapsed');
        i.value = '준'; i.dispatchEvent(new Event('input', { bubbles: true })); return JSON.stringify({ collapsedOnEmpty: r, unfoldedAgain: !box.classList.contains('v377NameCollapsed') }); }""")
    check('L6-3 비우면 다시 접힘 · 다시 쓰면 펼침', f2['collapsedOnEmpty'] and f2['unfoldedAgain'], f2)

    print('\n[라이브-④⑤ 디자인 선택 패널 — 압축 없음 · 내부 스크롤 · 선택 스와치/최근 칩]')
    J(pg, "() => { try { window.jb376Themes.closePanel(); window.jb376Themes.openPanel(); } catch(e){} }"); pg.wait_for_timeout(500)
    pn = JS(pg, """() => { const p = document.getElementById('v376DesignPanel'); const cats = Array.from(p.querySelectorAll('.v376dpCat'));
        const heads = Array.from(p.querySelectorAll('.v376dpHeadBtn')).map(b => Math.round(b.getBoundingClientRect().height));
        const cs = getComputedStyle(p);
        return JSON.stringify({ open: !p.hidden, nCats: cats.length, shrink: cats.map(c => getComputedStyle(c).flexShrink),
          headShrink: Array.from(p.querySelectorAll('.v376dpHead')).map(h => getComputedStyle(h).flexShrink),
          heads: heads, overscroll: cs.overscrollBehaviorY || cs.overscrollBehavior, touchAction: cs.touchAction || '', canScroll: p.scrollHeight > p.clientHeight,
          sh: p.scrollHeight, ch: p.clientHeight, scrollable: /(auto|scroll)/.test(cs.overflowY) }); }""")
    check('L4-1 패널 열림 · 카테고리 7개 모두 flex-shrink 0 · 헤더 .v376dpHead flex-shrink 0 · 접힌 헤더 높이 ≥42px (납작 압축 0)',
          pn['open'] and pn['nCats'] == 7 and all(s == '0' for s in pn['shrink']) and all(s == '0' for s in pn['headShrink'])
          and all(h >= 42 for h in pn['heads']), pn)
    check('L4-2 패널 내부 스크롤 — overflow-y auto · overscroll-behavior:contain · touch-action:pan-y · 내용 높이>보이는 높이',
          pn['scrollable'] and 'contain' in pn['overscroll'] and 'pan-y' in pn['touchAction'] and pn['canScroll'], pn)
    J(pg, "() => { const p = document.getElementById('v376DesignPanel'); p.scrollTop = 0; p.scrollTop = 140; }"); pg.wait_for_timeout(200)
    st = J(pg, "() => document.getElementById('v376DesignPanel').scrollTop")
    check('L4-3 패널 scrollTop 실제 스크롤 동작 (>0)', st > 0, st)
    J(pg, "() => { const it = document.querySelector('#v376DesignPanel [data-v376-theme=tokyo]'); if (it) it.click(); }"); pg.wait_for_timeout(600)
    th1 = JS(pg, """() => { const c = document.querySelector('#v374GenPrev .v373Card'); const sw = document.querySelector('#v376GenDesign .v376DbSw');
        return JSON.stringify({ prevBg: (c ? c.getAttribute('style') : '').slice(0, 400), cur: (document.querySelector('#v376GenDesign .v376DbCur') || {}).textContent || '',
          swBg: sw ? sw.style.background.slice(0, 140) : '', recent: localStorage.getItem('jb377_recent_themes_v1') || '',
          chips: Array.from(document.querySelectorAll('#v376GenDesignChips .v377DbChip')).map(x => ({ t: x.textContent, on: x.classList.contains('on'), r: x.getAttribute('data-v377-recent') })) }); }""")
    check('L5-1 「도쿄」 선택 → 버튼에 미리보기 스와치(v376-themes/tokyo.webp) + 이름(도쿄 야경) · 최근 선택 칩에 on · LS jb377_recent_themes_v1 에 tokyo',
          'tokyo.webp' in (th1.get('swBg') or '').lower() and '도쿄' in (th1.get('cur') or '')
          and 'tokyo' in (th1.get('recent') or '') and any(c['r'] == 'tokyo' and c['on'] for c in th1.get('chips', [])), th1)
    J(pg, "() => { const it = document.querySelector('#v376DesignPanel [data-v376-theme=seoul]'); if (it) it.click(); }"); pg.wait_for_timeout(500)
    th2 = JS(pg, """() => JSON.stringify({ recent: JSON.parse(localStorage.getItem('jb377_recent_themes_v1') || '[]'),
          chips: Array.from(document.querySelectorAll('#v376GenDesignChips .v377DbChip')).map(x => ({ r: x.getAttribute('data-v377-recent'), on: x.classList.contains('on') })),
          cur: (document.querySelector('#v376GenDesign .v376DbCur') || {}).textContent || '' })""")
    J(pg, "() => { const chip = document.querySelector('#v376GenDesignChips .v377DbChip[data-v377-recent=\"tokyo\"]'); if (chip) chip.click(); }"); pg.wait_for_timeout(500)
    th3 = JS(pg, """() => { const sw = document.querySelector('#v376GenDesign .v376DbSw'); return JSON.stringify({ swBg: sw ? sw.style.background.slice(0, 140) : '', cur: (document.querySelector('#v376GenDesign .v376DbCur') || {}).textContent || '' }); }""")
    check('L5-2 최근 선택 이력 칩 — 서울 선택 후 [서울, 도쿄] 최대 4개(중복 제거) · 현재(서울)만 on · 칩 탭 → 도쿄 즉시 재적용(스와치·이름 반영)',
          th2['recent'][:2] == ['seoul', 'tokyo'] and len(th2['chips']) >= 2 and [c['r'] for c in th2['chips'] if c['on']] == ['seoul']
          and 'tokyo.webp' in (th3.get('swBg') or '').lower() and '도쿄' in (th3.get('cur') or ''), (th2, th3))

    print('\n[라이브-⑦ 친구 추가 → 프로필 편집 닫기 → 친구 추가(QR) 복귀]')
    J(pg, "() => { window.jb363Add.open('qr'); }"); pg.wait_for_timeout(300)
    J(pg, "() => document.getElementById('v363ProfileEditBtn').click()"); pg.wait_for_timeout(700)
    pe0 = JS(pg, """() => JSON.stringify({ addHidden: document.getElementById('v363Add').hidden, sheet: !!document.querySelector('#ch3App .ch3-sheet'),
        flag: window.jb363Add.peekReturnTab(), nick: !!document.getElementById('ch3NickInput') })""")
    J(pg, "() => { const x = document.querySelector('#ch3App .ch3-sheet [data-act=sheetClose]'); if (x) x.click(); }"); pg.wait_for_timeout(600)
    pe1 = JS(pg, """() => JSON.stringify({ addOpen: window.jb363Add.isOpen(), tab: window.jb363Add.tab(), sheet: !!document.querySelector('#ch3App .ch3-sheet'), flag: window.jb363Add.peekReturnTab() })""")
    check('L7-1 친구 추가(QR)에서 프로필 편집 열기 → 친구 추가 닫힘 · 시트 열림 · 복귀 플래그 qr',
          pe0['addHidden'] and pe0['sheet'] and pe0['nick'] and pe0['flag'] == 'qr', pe0)
    check('L7-2 프로필 편집 ✕ 닫기 → 친구 추가 모달 다시 열림(탭 qr) · 시트 닫힘 · 플래그 소비', pe1['addOpen'] and pe1['tab'] == 'qr' and not pe1['sheet'] and pe1['flag'] == '', pe1)
    J(pg, "() => { window.jb363Add.close(); }"); pg.wait_for_timeout(300)
    J(pg, "() => { const mc = document.querySelector('#ch3App .ch3-mycard'); if (mc) mc.click(); }"); pg.wait_for_timeout(600)
    pe2 = JS(pg, "() => JSON.stringify({ sheet: !!document.querySelector('#ch3App .ch3-sheet'), flag: window.jb363Add.peekReturnTab() })")
    J(pg, "() => { const x = document.querySelector('#ch3App .ch3-sheet [data-act=sheetClose]'); if (x) x.click(); }"); pg.wait_for_timeout(500)
    pe3 = JS(pg, "() => JSON.stringify({ addOpen: window.jb363Add.isOpen(), sheet: !!document.querySelector('#ch3App .ch3-sheet') })")
    check('L7-3 BeeChat 내 명함 카드에서 직접 연 프로필 편집은 닫아도 친구 추가가 열리지 않음(기존 동작 유지)',
          pe2['sheet'] and pe2['flag'] == '' and (not pe3['addOpen']) and (not pe3['sheet']), (pe2, pe3))

    # ---------- ⑧ 커뮤니티 일기·코스 2단 폴더 ----------
    print('\n[라이브-⑧ 커뮤니티 일기·코스 — 상위 3탭 + 하위 서브탭 · 날짜별 접힘 · AI 생성 · 공유 다운로드]')
    J(pg, "() => { window.JB_CH3_SESSION = 'sess_test_1'; try { localStorage.setItem('jb_ch3_session_v1', 'sess_test_1'); localStorage.setItem('jb_ch3_session', 'sess_test_1'); } catch(e){} }")
    J(pg, "() => { try { window.jbCloseMessenger && window.jbCloseMessenger(); window.jb175.openAssistant(); } catch(e){} }"); pg.wait_for_timeout(800)
    J(pg, "() => { try { window.jb356Ch3.openCommunityFromLauncher(); } catch(e){} }"); pg.wait_for_timeout(900)
    cm0 = J(pg, "() => !document.getElementById('v276CommModal').hidden")
    J(pg, "() => { try { window.jb276.panelOpen('share'); } catch(e){} }"); pg.wait_for_timeout(700)
    d0 = JS(pg, """() => { const tabs = Array.from(document.querySelectorAll('#v375DTabs [data-v375-dtab]')).map(x => x.textContent);
        const subs = Array.from(document.querySelectorAll('#v377DiarySubTabs [data-v377-dsub]')).map(x => x.textContent);
        const asubs = Array.from(document.querySelectorAll('#v377AiSubTabs [data-v377-asub]')).map(x => x.textContent);
        return JSON.stringify({ tabs: tabs, subs: subs, asubs: asubs, top: window.jb375.diarySubNow(),
          aiBoxVis: !document.getElementById('v377DiaryAiBox').hidden, aiBtn: (document.getElementById('v377DiaryAiBtn') || {}).textContent || '' }); }""")
    check('L8-1 상위 3탭 순서 [일기, AI 코스, 일기·코스 공유] · 일기 하위 3탭 순서 [AI 생성, 직접 쓰기, 내 일기] · AI 코스 하위 [AI 코스 생성, 내 코스]',
          d0['tabs'] == ['일기', 'AI 코스', '일기·코스 공유'] and d0['subs'] == ['AI 생성', '직접 쓰기', '내 일기'] and d0['asubs'] == ['AI 코스 생성', '내 코스']
          and d0['top']['top'] == 'diary' and d0['top']['dsub'] == 'ai', d0)
    check('L8-2 일기 > AI 생성 하위 패널 — 안내 + 「📸 사진으로 AI 여행 일기」 버튼', d0['aiBoxVis'] and '📸' in d0['aiBtn'] and 'AI' in d0['aiBtn'], d0)
    J(pg, "() => document.getElementById('v377DiaryAiBtn').click()"); pg.wait_for_timeout(400)
    am = J(pg, "() => !document.getElementById('v265DiaryModal').hidden")
    check('L8-3 「📸 사진으로 AI 여행 일기」 탭 → 기존 AI 일기 생성 화면(#v265DiaryModal) 열림', am is True, am)
    J(pg, "() => { const c = document.getElementById('v265DiaryClose'); if (c) c.click(); }"); pg.wait_for_timeout(300)
    # AI 일기 모달을 열면 커뮤니티가 가려지므로 다시 비서 → 커뮤니티 → 일기·코스 공유로 돌아온다
    J(pg, "() => { try { window.jbCloseMessenger && window.jbCloseMessenger(); window.jb175.openAssistant(); } catch(e){} }"); pg.wait_for_timeout(700)
    J(pg, "() => { try { window.jb356Ch3.openCommunityFromLauncher(); } catch(e){} }"); pg.wait_for_timeout(800)
    J(pg, "() => { try { window.jb276.panelOpen('share'); } catch(e){} }"); pg.wait_for_timeout(700)
    J(pg, "() => { document.querySelector('#v377DiarySubTabs [data-v377-dsub=my]').click(); }"); pg.wait_for_timeout(400)
    e0 = JS(pg, """() => { const box = document.getElementById('v377DiaryMyBox'); const txt = box.textContent || '';
        return JSON.stringify({ emptyN: box.querySelectorAll('[data-v377-empty]').length, hasEmpty: txt.indexOf('첫 일기를') >= 0,
          hasMyHint: txt.indexOf('여행자들과 나누는 공유 일기') >= 0, myVis: !box.hidden, hintInBox: !!document.getElementById('v375MyDiary').contains(document.querySelector('.v375dHint')) }); }""")
    rect_vis = J(pg, "() => { const b = document.getElementById('v377DiaryMyBox').getBoundingClientRect(); return b.width > 100 && b.height > 20 && !document.getElementById('v276CommModal').hidden; }")
    check('L8-4 내 일기 빈 상태 — 화면에 실제로 보임 · 안내 문구는 한 번만(중복 문구 없음 · myHint 는 직접 쓰기 탭에만)',
          cm0 is True and e0['myVis'] and e0['emptyN'] == 1 and e0['hasEmpty'] and (not e0['hasMyHint']) and rect_vis is True, (cm0, e0, rect_vis))
    # 직접 쓰기 저장
    J(pg, "() => { document.querySelector('#v377DiarySubTabs [data-v377-dsub=write]').click(); }"); pg.wait_for_timeout(350)
    w0 = JS(pg, "() => JSON.stringify({ writeVis: !document.getElementById('v375MyDiary').hidden, myVis: !document.getElementById('v377DiaryMyBox').hidden, aiVis: !document.getElementById('v377DiaryAiBox').hidden })")
    check('L8-5 일기 > 직접 쓰기 탭 → 수기 일기 폼(제목·본문·공유 토글·저장) 표시 · 다른 하위 패널 숨김', w0['writeVis'] and not w0['myVis'] and not w0['aiVis'], w0)
    J(pg, "() => { document.getElementById('v375MyTitle').value = '방콕 3일'; document.getElementById('v375MyBody').value = '왓아룬 야경이 최고'; document.getElementById('v375MySave').click(); }"); pg.wait_for_timeout(450)
    J(pg, "() => { document.querySelector('#v377DiarySubTabs [data-v377-dsub=my]').click(); }"); pg.wait_for_timeout(400)
    m0 = JS(pg, """() => { const grp = document.querySelector('#v375MyList .v377DateGrp'); const hd = grp && grp.querySelector('.v377DateHd'); const bd = grp && grp.querySelector('.v377DateBody');
        const a = JSON.parse(localStorage.getItem('jb375_my_diary_v1') || '[]');
        return JSON.stringify({ n: a.length, t: a[0] && a[0].title, share: a[0] && a[0].share, groups: document.querySelectorAll('#v375MyList .v377DateGrp').length,
          collapsed: !!(bd && bd.hidden), headTxt: (hd && hd.textContent) || '', ariaExp: hd && hd.getAttribute('aria-expanded'), cards: document.querySelectorAll('#v375MyList .v377DiaryCard').length }); }""")
    check('L8-6 직접 쓰기 저장 → 내 일기에 날짜별 그룹 1개(기본 접힘 · aria-expanded=false · 헤더에 📅 날짜+요일) · 카드 1장(접힘 상태)',
          m0['n'] == 1 and m0['t'] == '방콕 3일' and m0['share'] is False and m0['groups'] == 1 and m0['collapsed'] and m0['ariaExp'] == 'false' and '📅' in m0['headTxt'] and m0['cards'] == 1, m0)
    J(pg, "() => { document.querySelector('#v375MyList .v377DateHd').click(); }"); pg.wait_for_timeout(350)
    m1 = JS(pg, """() => JSON.stringify({ hidden: document.querySelector('#v375MyList .v377DateBody').hidden, exp: document.querySelector('#v375MyList .v377DateHd').getAttribute('aria-expanded'),
        txt: document.querySelector('#v375MyList .v377DiaryCard').textContent, shareBtn: document.querySelectorAll('#v375MyList [data-v377-share-diary]').length, delBtn: document.querySelectorAll('#v375MyList [data-v377-del]').length })""")
    check('L8-7 날짜 헤더 탭 → 그 날 일기 카드 펼침(제목·본문·비공개 배지·공유/삭제 버튼)', m1['hidden'] is False and m1['exp'] == 'true' and '방콕 3일' in m1['txt'] and '왓아룬' in m1['txt'] and m1['shareBtn'] == 1 and m1['delBtn'] == 1, m1)
    # AI 일기 저장본도 내 일기에 날짜별로
    J(pg, """() => { localStorage.setItem('jb265_diaries_v1', JSON.stringify([{ id: 'ai_t1', createdAt: Date.now() - 86400000, dateRange: '2026-12-20', days: [{ date: '2026-12-20', title: '교토 첫날', diary: '사진 속 가을 단풍이 멋졌다' }] }])); window.jb375.paintDateList(); }"""); pg.wait_for_timeout(400)
    m2 = JS(pg, """() => JSON.stringify({ groups: document.querySelectorAll('#v375MyList .v377DateGrp').length, cards: document.querySelectorAll('#v375MyList .v377DiaryCard').length,
        ai: document.querySelectorAll('#v375MyList .v377DiaryCard[data-v377-kind=ai]').length, openBtn: document.querySelectorAll('#v375MyList [data-v377-open-ai]').length,
        heads: Array.from(document.querySelectorAll('#v375MyList .v377DateHd')).map(x => x.textContent) })""")
    check('L8-8 AI 일기 저장본(jb265_diaries_v1)도 내 일기에 날짜별 그룹으로 합쳐짐 — 날짜 2그룹 · AI 카드 1장 · 📖 열기 버튼 · 기본 접힘 유지',
          m2['groups'] == 2 and m2['cards'] == 2 and m2['ai'] == 1 and m2['openBtn'] == 1 and all(h for h in m2['heads']), m2)
    # 공유 탭 + 다운로드
    J(pg, "() => { document.querySelector('#v377DiarySubTabs [data-v377-dsub=write]').click(); }"); pg.wait_for_timeout(200)
    J(pg, "() => { document.getElementById('v375MyTitle').value = '공유 일기 테스트'; document.getElementById('v375MyBody').value = '공유 피드에 올라갈 본문'; document.querySelector('#v375MyDiary [data-v375-share=\"1\"]').click(); }"); pg.wait_for_timeout(200)
    J(pg, "() => document.getElementById('v375MySave').click()"); pg.wait_for_timeout(1000)
    J(pg, "() => { document.querySelector('#v375DTabs [data-v375-dtab=share]').click(); }"); pg.wait_for_timeout(900)
    s0 = JS(pg, """() => JSON.stringify({ dlVis: !document.getElementById('v276DiaryList').classList.contains('v377Hide'), fltVis: !document.getElementById('v375TripFilters').classList.contains('v377Hide'),
        flt: Array.from(document.querySelectorAll('#v375TripFilters [data-v375-tflt]')).map(x => x.textContent), codeVis: !document.getElementById('v276ShareCodeBox').classList.contains('v377Hide'),
        wrapHidden: document.getElementById('v377DiaryWrap').hidden, arts: document.querySelectorAll('#v276DiaryList article.v276post').length,
        saveBtns: document.querySelectorAll('#v276DiaryList [data-v377-save-diary]').length, titles: Array.from(document.querySelectorAll('#v276DiaryList .v276postTtl')).map(x => x.textContent) })""")
    check('L8-9 공유 탭 — 공유 피드 목록·필터[전체, 🏆 베스트]·공유 코드 박스 보임 · 일기 래퍼 숨김 · 일반 일기 글에 「📥 내 일기로 저장」 버튼',
          s0['dlVis'] and s0['fltVis'] and s0['flt'] == ['전체', '🏆 베스트'] and s0['codeVis'] and s0['wrapHidden'] and s0['arts'] >= 1 and s0['saveBtns'] >= 1, s0)
    n_before = J(pg, "() => JSON.parse(localStorage.getItem('jb375_my_diary_v1') || '[]').length")
    J(pg, "() => { const b = document.querySelector('#v276DiaryList [data-v377-save-diary]'); if (b) b.click(); }"); pg.wait_for_timeout(600)
    s1 = JS(pg, """() => JSON.stringify({ n: JSON.parse(localStorage.getItem('jb375_my_diary_v1') || '[]').length,
        btnTxt: (document.querySelector('#v276DiaryList [data-v377-save-diary]') || {}).textContent || '',
        from: (JSON.parse(localStorage.getItem('jb375_my_diary_v1') || '[]')[0] || {}).from || '' })""")
    check('L8-10 공유 글 「📥 내 일기로 저장」 클릭 → 내 일기(LS jb375_my_diary_v1)에 추가 · 버튼 ✓ 저장됨 · 중복 클릭 무시',
          s1['n'] == n_before + 1 and '✓' in s1['btnTxt'] and s1['from'] == 'share', s1)
    # AI 코스 탭 (하위 2탭)
    J(pg, "() => { document.querySelector('#v375DTabs [data-v375-dtab=aicourse]').click(); }"); pg.wait_for_timeout(400)
    a0 = JS(pg, """() => JSON.stringify({ genVis: !document.getElementById('v375AiBox').hidden, mineVis: !document.getElementById('v377AiMineBox').hidden,
        subAct: Array.from(document.querySelectorAll('#v377AiSubTabs .v377dsub.on')).map(x => x.textContent), btn: (document.getElementById('v375AiCourseBtn') || {}).textContent || '' })""")
    J(pg, "() => { document.querySelector('#v377AiSubTabs [data-v377-asub=mine]').click(); }"); pg.wait_for_timeout(350)
    a1 = JS(pg, """() => JSON.stringify({ mineVis: !document.getElementById('v377AiMineBox').hidden, genVis: !document.getElementById('v375AiBox').hidden,
        list: (document.getElementById('v377AiCourseList') || {}).textContent || '', savedLoad: !!(window.jb215 && window.jb215.v261 && window.jb215.v261.savedLoad) })""")
    check('L8-11 AI 코스 탭 — 하위 [AI 코스 생성] ✨ 버튼 · [내 코스] 탭 → 저장한 코스 목록(비면 빈 안내)', a0['genVis'] and not a0['mineVis'] and a0['subAct'] == ['AI 코스 생성'] and 'AI' in a0['btn'] and a1['mineVis'] and not a1['genVis'] and a1['savedLoad'], (a0, a1))
    # 일기 상위 탭으로 돌아와 서브탭 스와이프(일기·코스 분할 화면 아무 데서나)
    J(pg, "() => { document.querySelector('#v375DTabs [data-v375-dtab=diary]').click(); document.querySelector('#v377DiarySubTabs [data-v377-dsub=my]').click(); }"); pg.wait_for_timeout(450)
    swd = JS(pg, """() => { const box = document.getElementById('v377DiaryMyBox'); const pt = window.__v377FreePoint(box);
        window.__v377Swipe(pt.x + 180, pt.y, pt.x, pt.y);
        return JSON.stringify({ top: window.jb375.diarySubNow(), pt: pt }); }""")
    pg.wait_for_timeout(500)
    check('L8-12 일기·코스 3탭 — 서브탭이 끝 칸(내 일기)에서 본문 왼쪽→오른쪽 스와이프 → 상위 탭이 AI 코스로 폴백 전환',
          swd['top']['top'] == 'aicourse', swd)
    J(pg, "() => { document.querySelector('#v377AiSubTabs [data-v377-asub=gen]').click(); }"); pg.wait_for_timeout(400)
    swd2a = JS(pg, """() => { const pt = window.__v377FreePoint(document.getElementById('v375AiBox'));
        window.__v377Swipe(pt.x + 180, pt.y, pt.x, pt.y);
        return JSON.stringify({ after1: window.jb375.diarySubNow(), pt: pt }); }""")
    pg.wait_for_timeout(450)
    swd2b = JS(pg, """() => { const pt2 = window.__v377FreePoint(document.getElementById('v377AiMineBox'));
        window.__v377Swipe(pt2.x + 180, pt2.y, pt2.x, pt2.y);
        return JSON.stringify({ after1: window.jb375.diarySubNow(), pt2: pt2 }); }""")
    swd2 = {'after1': swd2b['after1'], 'after2': swd2b['after1'], 'pt': swd2a.get('pt'), 'pt2': swd2b.get('pt2')}
    pg.wait_for_timeout(500)
    swd2b = JS(pg, """() => JSON.stringify({ after2: window.jb375.diarySubNow() })""")
    swd2['after2'] = swd2b['after2']
    check('L8-13 AI 코스 본문 스와이프 → 하위 [AI 코스 생성 → 내 코스] · 내 코스(끝 칸)에서 한 번 더 왼쪽 스와이프 → 상위 [공유]로 폴백',
          swd2['after1']['asub'] == 'mine' and swd2['after2']['top'] == 'share', swd2)
    pg.screenshot(path=os.path.join(SHOTS, 'v377_share_feed.png'))

    check('L9 pageerror 0 (전체 라이브 흐름)', len(errs) == 0, errs[:3])
    ctx.close(); browser.close()

# ============================================================
total = PASS + FAIL
print('\n=== v377 checks: %d개 · PASS %d · FAIL %d ===' % (total, PASS, FAIL))
if FAILED:
    print('FAIL 목록: ' + ', '.join(FAILED))
sys.exit(0 if FAIL == 0 else 1)
