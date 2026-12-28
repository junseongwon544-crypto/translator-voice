#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v385 검사 — June bee v385 (1.0.185 / versionCode 385)
  ① 42번 BeeChat P1 — 사라진 친구 추가(#ch3AddFriendBtn) 복구 · 상단 4아이콘 순서 고정(QR→친구추가→바로가기→설정) · 360px 가시성
  ② 43번 카톡식 플랫 친구 탭 — 상단 왼쪽 내 프로필 · 받은 요청 칸 제거 · 추천 친구 접힘 · 플랫 리스트 · 친구 5명마다 슬림 배너 · 설정 번역기로 돌아가기
  ③ 44번 BeeChat 다크 모드 토큰 보강 + 설정 다크 모드 토글(전역 html[data-theme] 연동)
  ④ 41번 AI 대화 결과 표시 시 내용 위 · 꿀벌 아래(작게) · 배경 무변경
  ⑤ 35~40번 예약·오너 모드 — 2줄 헤더 · 작은 카드 · 영업시간 · 블로그 블록 · PREMIUM 배너 · 위치 자동 추출 · 저장 알림+진동 · 2섹터 스와이프 · PREMIUM 강조
  ⑥ 31번 안심 가격 체크 명칭 교체 + 지역 평균가 비교
  ⑦ 28번 후속 도착 40분 전 진동 전용 오프라인 알람(기본 ON · 끄기 토글)
  ⑧ 버전 1.0.185 / 385 · v385-loader · 미러 · notices v385(7개 국어) · links.html 무변경 · 제외 항목
  실행: LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v385_qa_beechat_booking_aichat_alarm.py
"""
import base64, hashlib, json, os, re, subprocess, sys, tempfile
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MOD_DIR = os.path.join(ROOT, 'modules')
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android/app/src/main/assets')
SHOTS = '/workspace/work/v385-shots'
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
V383 = mod('v383-ai-chat.js'); V384 = mod('v384-beechat.js'); V378 = mod('v378-beechat.js')
B385 = mod('v385-beechat.js'); K385 = mod('v385-booking.js'); F385 = mod('v385-flight.js')
V160 = mod('v160-i18n.js'); V349 = mod('v349-fixes.js'); V342 = mod('v342-beechat-error-report.js')
GRADLE_TXT = open(os.path.join(ROOT, 'android/app/build.gradle.kts'), encoding='utf-8').read()
LINKS = subprocess.run(['git', '-C', ROOT, 'show', 'HEAD:links.html'], capture_output=True, text=True, timeout=20).stdout
BASE_COMMIT = '13cff26c80a66b4650ddcf52a0e9c18ad5f374f2'

# ============================================================
print('\n[⓪ 버전 1.0.185 / 385 · index 용량 · 미러 · esprima · 로더 · 공지 · 정적]')
# ============================================================
check('⓪-1 build.gradle.kts versionCode 385 · versionName "1.0.185" · useLegacyPackaging = false',
      re.search(r'versionCode\s*=\s*385\b', GRADLE_TXT) is not None and 'versionName = "1.0.185"' in GRADLE_TXT
      and 'useLegacyPackaging = false' in GRADLE_TXT)
idx_bytes = os.path.getsize(INDEX)
check('⓪-2 index.html 버전 — 1.0.185 푸터 2곳 · V265_VERSION 185/385 · ver 폴백 185 · 1.0.184 0 · 용량 ≤ 4,300,000 B (%d B)' % idx_bytes,
      html.count('June bee Version 1.0.185') == 2 and "var V265_VERSION = '1.0.' + '185', V265_VERSION_CODE = 385;" in html
      and "if(!ver) ver = '1.0.' + '185';" in html and '1.0.184' not in html and idx_bytes <= 4300000)
check('⓪-3 v160 appVersion 1.0.185 (7개) · v349 verFallback 1.0.185 · v342 오류보고 1.0.185/385',
      V160.count('June bee Version 1.0.185') == 7 and V349.count('June bee Version 1.0.185') == 7 and V349.count('1.0.185') == 7
      and "var VERSION = '1.0.185', VERSION_CODE = 385;" in V342)
check('⓪-4 v385 모듈 3개 존재 · v385-loader(v347-gems · files 3 · async=false · data-v385-mod) · index 에 modules/v385 없음',
      all(os.path.exists(os.path.join(MOD_DIR, x)) for x in ['v385-beechat.js', 'v385-booking.js', 'v385-flight.js'])
      and 'v385Loader' in GEMS and "['v385-beechat.js', 'v385-booking.js', 'v385-flight.js']" in GEMS
      and "sc.setAttribute('data-v385-mod', files[i]);" in GEMS and 'modules/v385' not in html)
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
ttls = [('ko', 'June bee v385 업데이트'), ('en', 'June bee v385 Update'), ('ja', 'June bee v385 アップデート'),
        ('zh', 'June bee v385 更新'), ('th', 'June bee v385 อัปเดต'), ('vi', 'June bee v385 cập nhật'), ('es', 'June bee v385 actualización')]
for lg, ttl in ttls:
    mm = re.search(r"(?<![\w])" + lg + r":'((?:[^'\\]|\\.)*)'", mb.group(1), re.S) if mb else None
    if not mm or not mm.group(1).startswith('<div class="ncard"><b class="nttl">' + ttl + '</b>'):
        ok7 = False; det7.append(lg + ':top'); continue
    head = mm.group(1).split('</div>', 1)[0]
    if EMOJI.search(head): ok7 = False; det7.append(lg + ':emoji')
    if lg != 'ko' and HANGUL.search(head): ok7 = False; det7.append(lg + ':hangul')
    if not mm.group(1).split('</div>', 1)[1].startswith('<div class="ncard"><b class="nttl">June bee v384'):
        ok7 = False; det7.append(lg + ':2nd')
check('⓪-7 notices.js 최상단 v385 공지 7개 국어 · 제목 이모지 0 · 비한국어 한글 0 · 바로 아래 v384 카드', ok7, det7)
mko = re.search(r"(?<![\w])ko:'(.*?)',\s*en:'", mb.group(1), re.S) if mb else None
nb = mko.group(1) if mko else ''
check('⓪-8 v385 한국어 공지 핵심 항목 (친구 추가 · 다크 모드 · 플랫 · 내 프로필 · AI 대화 · 예약 · 블로그 · 할인권 · 안심 가격 체크 · 40분)',
      all(x in nb for x in ['친구 추가', '다크 모드', '플랫', '내 프로필', 'AI 대화', '예약', '블로그', '할인권', '안심 가격 체크', '40분']))
check('⓪-9 links.html 무변경 — 101~108 8개 · 107 jPPXvZvgYK · 108 jPQxL4FpHE 보존',
      LINKS.count('class="num cp"') == 8 and 'jPPXvZvgYK' in LINKS and 'jPQxL4FpHE' in LINKS,
      (len(LINKS), LINKS.count('class="num cp"'), 'jPPXvZvgYK' in LINKS, 'jPQxL4FpHE' in LINKS))
try:
    d = subprocess.run(['git', '-C', ROOT, 'diff', BASE_COMMIT, '--name-only', '--', 'links.html'], capture_output=True, text=True, timeout=20)
    d2 = subprocess.run(['git', '-C', ROOT, 'status', '--porcelain', '--', 'links.html'], capture_output=True, text=True, timeout=20)
    check('⓪-10 git diff %s links.html = 0줄 · status 클린' % BASE_COMMIT[:8], d.returncode == 0 and d.stdout.strip() == '' and d2.stdout.strip() == '', (d.stdout + d2.stdout)[:200])
except Exception as e:
    check('⓪-10 git diff links.html', False, str(e))
try:
    om = subprocess.run(['git', '-C', ROOT, 'rev-parse', 'origin/main'], capture_output=True, text=True, timeout=20).stdout.strip()
    br = subprocess.run(['git', '-C', ROOT, 'rev-parse', '--abbrev-ref', 'HEAD'], capture_output=True, text=True, timeout=20).stdout.strip()
    hd = subprocess.run(['git', '-C', ROOT, 'rev-parse', 'HEAD'], capture_output=True, text=True, timeout=20).stdout.strip()
    mlines = subprocess.run(['git', '-C', ROOT, 'log', '--format=%P', '--merges', BASE_COMMIT + '..origin/main'], capture_output=True, text=True, timeout=20).stdout.strip().splitlines()
    is_merge = any(set(l.split()) == {BASE_COMMIT, 'e36b03b727047f51eeb86ed7643e6142d82035a2'} for l in mlines)
    check('⓪-11 origin/main = 13cff26·e36b03b(v385) --no-ff 머지 포함 · HEAD=origin/main · 현재 브랜치 main', is_merge and om == hd and br == 'main', (om, br, hd, mlines[:3]))
except Exception as e:
    check('⓪-11 git origin/main', False, str(e))
_v385_ai_css = V383.split('v385 41번')[1].split("';")[0] if 'v385 41번' in V383 else ''
check('⓪-12 제외 항목 유지 — 41번 배경색 변경 없음(v385 41번 CSS 에 background 규칙 0) · 29번 기내 퀴즈 없음 · 오너 PIN 발급 차단 없음',
      ('v385 41번' in V383) and ('background' not in _v385_ai_css) and ('퀴즈' not in B385 + K385 + F385) and ('quiz' not in F385.lower())
      and ('pin' not in F385.lower()) and ('차단' not in V381.split('ownerIssuePinClick')[1][:600]),
      (_v385_ai_css[:80],))
# 띠고 제외 코드가 실제로 없는지: v385 모듈에 기내 퀴즈·PIN 무한 발급 차단 없음
check('⓪-13 v385 index 변경은 버전 문자열뿐 (v385 코드는 modules 에만) · 모듈 크기 (beechat/booking/flight)',
      'v385' not in html and 10000 < os.path.getsize(os.path.join(MOD_DIR, 'v385-beechat.js')) < 60000
      and 8000 < os.path.getsize(os.path.join(MOD_DIR, 'v385-booking.js')) < 50000
      and 5000 < os.path.getsize(os.path.join(MOD_DIR, 'v385-flight.js')) < 30000,
      ('v385' in html, os.path.getsize(os.path.join(MOD_DIR, 'v385-beechat.js'))))

# ---- 42 정적 ----
check('①-S1 42번 — v385-beechat 이 #ch3AddFriendBtn · #v366QrBtn · #ch3PinShortcutBtn · openSettings 보장 + 순서 고정(appendChild qr→add→pin→set)',
      "id = 'ch3AddFriendBtn'" in B385 and "id = 'v366QrBtn'" in B385 and "id = 'ch3PinShortcutBtn'" in B385
      and 'head.appendChild(qr); head.appendChild(add); head.appendChild(pin); head.appendChild(set);' in B385)
check('①-S2 42번 — 360px 미디어쿼리(32px 아이콘 · 간격 2px) · v385MeHead 클래스 · 내 프로필(원형 사진+이름+상태) v385MeBtn',
      '@media (max-width:360px)' in B385 and 'width:32px!important;height:32px!important' in B385
      and 'v385MeHead' in B385 and "id = 'v385MeBtn'" in B385 and 'data-act' in B385)
# ---- 43 정적 ----
check('②-S1 43번 — 받은 친구 요청 섹션 제거(removeRequestSection) · 추천 친구 접힘(recOpen=false · v385RecToggle · aria-expanded) · 토글',
      'function removeRequestSection' in B385 and "data-v368-reqsec" in B385 and 'var recOpen = false' in B385
      and 'v385RecToggle' in B385 and 'aria-expanded' in B385 and 'function toggleRec' in B385)
check('②-S2 43번 — 플랫 리스트(v385FlatList · 배경/테두리/그림자 제거 !important) · 친구 5명마다 슬림 배너(v385SlimBanner · j += 5) · 5명 미만 0',
      'v385FlatList' in B385 and 'background:transparent!important;border:0!important' in B385
      and 'v385SlimBanner' in B385 and 'j += 5' in B385 and 'Math.floor(rows.length / 5)' in B385)
check('②-S3 43번 — 설정 시트 번역기로 돌아가기(#v385ExitBtn · jb366Exit.exitToBase) · 상단 왼쪽 ✕/브랜드 숨김(v385Hide)',
      'v385ExitBtn' in B385 and 'exitToBase' in B385 and "t('exitToTranslator')" in B385 and "add('v385Hide')" in B385)
# ---- 44 정적 ----
check('③-S1 44번 — ch3-messenger V385_DARK_CSS + CRISP_CSS 에 붙임 · v384-beechat 다크 토큰 · v381-booking 다크 토큰',
      'V385_DARK_CSS' in CH3 and 'CRISP_CSS + V385_DARK_CSS' in CH3
      and 'html[data-theme=' in V384 and '.v384ReqAv{background:#3A3220' in V384
      and '.v381Status{background:#242933;color:#CBD5E1}' in V381 and '.v381BubbleMeta{color:#9AA4B5}' in V381)
check('③-S2 44번 — 설정 다크 토글(#v385DarkRow · #v385DarkSw · applyTheme 연동 · theme_v1)',
      'v385DarkRow' in B385 and 'v385DarkSw' in B385 and 'window.applyTheme' in B385 and "localStorage.setItem('theme_v1'" in B385)
# ---- 41 정적 ----
check('④-S1 41번 — v383-ai-chat applyLayout · v385Convo · 꿀벌 스테이지를 .v383AiInputRow 로 이동 · 빈 화면은 큰 꿀벌 유지',
      'function applyLayout' in V383 and 'v385Convo' in V383 and "row.insertBefore(stage, row.firstChild)" in V383
      and "body.insertBefore(stage, body.firstChild)" in V383 and '.v383AiInputRow #v383BeeBtn{width:46px;height:46px}' in V383)
# ---- 31/35~40 정적 ----
check('⑤-S1 35번 — 2줄 헤더(v385BkTop · v385Cats flex-nowrap overflow-x) · 상세 시간표 보기 제거 · 카드 전체 클릭(pickShop) · 작은 썸네일(v385ShopThumb)',
      'v385BkTop' in V381 and 'v385Cats' in V381 and 'overflow-x:auto' in V381
      and '상세 · 시간표 보기' not in V381 and 'class="v381ShopCard v385ShopCard" data-v381-bk="pickShop"' in V381
      and 'v385ShopThumb' in V381 and 'V385 35번' not in V381.split('function uShopsHtml')[0][-100:])
check('⑤-S2 35번 — 영업시간(hours) ownerBody 포함 · 자동예약 PREMIUM 배지(PREMIUM · v385AutoFab · 금색 그라디언트) · 우하단 FAB 자동 예약',
      'hours: String(f.hours || \'\')' in V381 and "prem.textContent !== 'PREMIUM'" in V381 and 'v385AutoFab' in V381 and 'v385FabPrem' in V381
      and 'bottom:calc(132px + env(safe-area-inset-bottom,0px))' in V381)
check('⑥-S1 36번 — 2섹터(일반 모드|오너 모드 · v385SectorBar · data-v385-sector) · PIN 인증 시에만 · 스와이프(onSecTouchStart/End) · v378 양보',
      'v385SectorBar' in V381 and 'data-v385-sector="user"' in V381 and 'data-v385-sector="owner"' in V381
      and 'OWNER_SECTOR.authed' in V381 and 'onSecTouchEnd' in V381 and '__v385SectorActive' in V378
      and 'window.__v385SectorActive' in V383)
check('⑦-S1 37번 — 블로그 블록 에디터(blkAddText/blkAddPhoto/blkUp/blkDown/blkDel/blkPhotoSize) · 글씨체/크기(blkFontSelect · blkSizeSelect) · introBlocks payload · 로컬 캐시(jb385_shop_local_v1)',
      'function ownerBlkAdd' in V381 and 'function ownerBlkMove' in V381 and 'function ownerBlkDel' in V381 and 'function ownerBlkSize' in V381
      and 'blkFontSelect' in V381 and 'blkSizeSelect' in V381 and 'introBlocks: blocks' in V381 and 'writeLocalShop' in V381 and 'readLocalShop' in V381)
check('⑧-S1 38번 — PREMIUM 전용 할인권 배너(v385PromoBanner · v385PromoBadge PREMIUM · promoBenefitText)',
      'v385PromoBanner' in V381 and 'promoBannerHtml' in K385 and 'promoBenefitText: promo' in V381 and 'PREMIUM' in K385)
check('⑨-S1 39번 — 위도·경도 입력 숨김(type hidden · v381OBLat · v381OBLng) · parseCoordsFromText(@lat,lng · ?q= · ll= · !3d!4d) · 실패 안내 · 저장 좌표 유지',
      'type="hidden" id="v381OBLat"' in V381 and 'parseCoordsFromText' in K385 and '@\\s*(-?\\d{1,2}\\.\\d{3,})' in K385
      and 'q|query|ll|sll|center|destination' in K385 and '!3d' in K385 and '저장된 좌표를 유지' in V381.replace("'", '') or '저장된 좌표를 유지' in V381)
check('⑩-S1 40번 — 저장 성공 "저장되었습니다." 토스트/알림 + 진동(b385Haptic · navigator.vibrate(25) · AndroidBridge.hapticFeedback)',
      "toast('저장되었습니다.')" in V381 and "ownerSetNote(noteOk, 'ok')" in V381 and 'function b385Haptic' in V381
      and 'navigator.vibrate(ms)' in K385 and 'hapticFeedback' in K385 and "ownerSetNote('저장되었습니다.', 'ok')" in V381)
check('⑪-S1 31번 — 안심 가격 체크 명칭 교체(v160 aiRipoff/rpTitle · 바가지 판독기 → 안심 가격 체크) · 지역 평균가 비교(checkPrice · medianOf · 비교 데이터 수집 중 · 30% 이상)',
      "aiRipoff:{ko:'안심 가격 체크'" in V160 and "rpTitle:{ko:'💸 안심 가격 체크'" in V160 and '바가지 판독기' not in V160.split('에 ')[0][:0] + V160.split('aiRipoff')[1].split('appVersion')[0]
      and 'function checkPrice' in K385 and 'ratio <= 0.95' in K385 and 'ratio >= 1.3' in K385
      and '이 지역 평균보다 약 ' in K385 and '이 지역 평균보다 조금 높아요' in K385 and '비교 데이터 수집 중' in K385
      and 'v385FairLine' in V381)
check('⑫-S1 28번 후속 — v385-flight 도착 40분 전 진동 전용(LEAD_MS 40분 · 기본 ON · LS_ON/LS_DONE · evaluateAlarm · vibrate · 도착 시간 40분 전입니다. · 화면 이동 없음)',
      'var LEAD_MS = 40 * 60000' in F385 and "lsGet(LS_ON, '1') !== '0'" in F385 and 'function evaluateAlarm' in F385
      and 'navigator.vibrate([450, 180, 450])' in F385 and "msg: { ko: '도착 시간 40분 전입니다.'" in F385
      and 'window.location' not in F385 and 'location.href' not in F385 and 'openExternal' not in F385)

# ============================================================
BRIDGE = r"""
(() => {
  window.__vib=[];
  try{ navigator.vibrate=function(p){ window.__vib.push(p); return true; }; }catch(e){}
  const base = {
    ping: () => 'ok', isOnline: () => true, hasMicPermission: () => true,
    getAudioRoute: () => JSON.stringify({route:'SPEAKER',a2dp:false,wired:false,ble:false,sco:false,bt:false}),
    isDebugBuild: () => true, isIgnoringBatteryOptimizations: () => true,
    loadAllPrefs: () => '{}', savePref: () => true, appToken: () => 'apptok_v385',
    beechatNotifMode: () => 'sound', beechatNotifSound: () => 'clean', beechatAllNotify: () => true, beechatGoogleClientId: () => '',
    beechatFcmToken: () => '', beechatPushDrain: () => '[]', getAudioDiag: () => '{}',
    hasNotificationPermission: () => true, requestNotificationPermission: () => true,
    hapticFeedback: () => { window.__vib.push('native'); return true; },
    openExternal: (u) => { try { (window.__opened = window.__opened || []).push(String(u)); } catch(e){} return true; }
  };
  window.AndroidBridge = new Proxy(base, { get(t, p){ if(p in t) return t[p]; if(typeof p === 'string' && p.startsWith('__')) return undefined; return function(){ return ''; }; } });
  window.AndroidNative = { ok: true, tts: true, sr: true, translate: true };
  window.__jb375GateBypass = 1;
  window.__v385Swipe = function(x0, y0, x1, y1){
    function mk(type, x, y, target){ var t=new Touch({ identifier: Date.now()%100000, target: target, clientX: x, clientY: y }); var ev=new TouchEvent(type,{bubbles:true,cancelable:true,touches:type==='touchend'?[]:[t],targetTouches:type==='touchend'?[]:[t],changedTouches:[t]}); target.dispatchEvent(ev); }
    var s=document.elementFromPoint(x0,y0)||document.body; var e=document.elementFromPoint(x1,y1)||s; mk('touchstart',x0,y0,s); mk('touchend',x1,y1,e);
  };
})();
"""
def INIT(mode='offline'):
    return ("try{localStorage.setItem('ui_lang_v1','ko');"
            + ("localStorage.setItem('jb_ch3_session','sess_v385_0123456789abcdef');localStorage.setItem('jb318_tier','premium');" if mode == 'live' else "localStorage.setItem('jb318_tier','free');")
            + "localStorage.setItem('jb180_seen_v1','1');localStorage.setItem('jb271_tr_manual_done','1');localStorage.setItem('jb271_as_manual_done','1');localStorage.setItem('jb271_asst_manual_done','1');"
            + "localStorage.setItem('jb265_first_seen_v1','1');localStorage.setItem('jb265_first_notice_v1','1');localStorage.setItem('jb310_coach_done_v1','1');localStorage.setItem('jb310_coach_n_v1','3');localStorage.setItem('ai_onboard_done_v1','1');localStorage.setItem('jb382_nudge_done','1');"
            + "localStorage.setItem('jb342_qr_hint_v1','1');}catch(e){}")

# v381 실서버 모의 — 원본 테스트의 MOCK_JS 를 그대로 쓰고, v385 새 필드/평점이 응답에 실려 오도록 보강
src381 = open(os.path.join(HERE, 'v381_qa_real_server_owner_booking.py'), encoding='utf-8').read()
MOCK_JS = src381.split('MOCK_JS = r"""', 1)[1].split('"""', 1)[0]
MOCK_JS_V78 = MOCK_JS   # 워커 v78 미배포(새 필드 미반환) 시나리오
MOCK_JS = MOCK_JS.replace(
    "couponText: s.couponText, status: s.status",
    "couponText: s.couponText, hours: s.hours || '', promoBenefitText: s.promoBenefitText || '', introBlocks: s.introBlocks || [], status: s.status"
).replace(
    "tier: s.tier, ratingAvg: 0, ratingCount: 0",
    "tier: s.tier, ratingAvg: s.ratingAvg || 0, ratingCount: s.ratingCount || 0"
)

PNG_1PX = base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==')
PNG_PATH = os.path.join(SHOTS, '_v385_block.png')
open(PNG_PATH, 'wb').write(PNG_1PX)

def seed_shops_js():
    return """() => {
      const st = window.__MOCK; const now = Date.now();
      function mk(id, name, price, rating, hours){ return { shopId:id, ownerUid:'ac_other_'+id, name:name, category:'massage', region:'Bangkok', city:'Bangkok', address:'addr '+id, localAddress:'', landmark:'', lat:13.75, lng:100.55, mapUrl:'', hours:hours, description:'desc '+id, photos:['data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=='], avgReplyMinutes:15, cancelPolicy:'2시간 전 무료', noShowNotice:'', couponText:'10% 할인', promoBenefitText:'프리미엄 회원 10% 할인', introBlocks:[{type:'text',text:'소개 글 '+id,font:'gothic',size:'md'},{type:'photo',url:'data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==',size:'lg'},{type:'text',text:'두번째 글 '+id,font:'serif',size:'lg'}], ratingAvg:rating, ratingCount:12, sections:[{id:'sec_'+id, name:'마사지', enabled:true, items:[{id:'itm_'+id, name:'타이 마사지 60분', durationMin:60, price:price, currency:'THB', quoteOnly:false, description:''}]}], status:'active', tier:'general', createdAt:now, updatedAt:now }; }
      st.shops['shp_a']=mk('shp_a','릴렉스 마사지 A', 500, 4.8, '매일 10:00-22:00');
      st.shops['shp_b']=mk('shp_b','릴렉스 마사지 B', 520, 4.6, '매일 09:00-23:00');
      st.shops['shp_c']=mk('shp_c','릴렉스 마사지 C', 480, 4.9, '매일 10:00-21:00');
      st.shops['shp_d']=mk('shp_d','비싼 마사지 D', 900, 4.1, '매일 10:00-20:00');
      st.index=['shp_a','shp_b','shp_c','shp_d'];
      function pd(n){ var d=new Date(); d.setDate(d.getDate()+n); return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0'); }
      for (var k=0;k<6;k++) st.sched['shp_a|sec_shp_a|'+pd(k)] = { shopId:'shp_a', sectionId:'sec_shp_a', date:pd(k), slots:[{time:'10:00',capacity:5,reserved:0,open:true},{time:'14:00',capacity:5,reserved:0,open:true}], updatedAt: now };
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
        pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        pg.goto('file://' + INDEX); pg.wait_for_timeout(4200)
        return ctx, pg, errs

    def J(pg, js, arg=None):
        r = pg.evaluate(js, arg) if arg is not None else pg.evaluate(js)
        try: return json.loads(r)
        except Exception: return r
    def ev(pg, js, arg=None): return pg.evaluate(js, arg) if arg is not None else pg.evaluate(js)
    def wait_sel(pg, sel, ms=4000):
        try: pg.wait_for_selector(sel, state='visible', timeout=ms); return True
        except Exception: return False

    def open_ch3(pg, tab='friends'):
        ev(pg, "() => { window.jbOpenMessenger({ tab: '%s' }); }" % tab); pg.wait_for_timeout(900)
        ev(pg, "() => { try{ localStorage.setItem('jb382_nudge_done','1'); const m=document.getElementById('v382NudgeModal'); if(m) m.hidden=true; }catch(e){} }"); pg.wait_for_timeout(100)

    # =====================================================================
    print('\n[① 42·43·44 BeeChat — 390px · 360px]')
    # =====================================================================
    ctx, pg, errs = fresh(390, 844)
    open_ch3(pg, 'friends')
    boot = J(pg, """() => JSON.stringify({ b: !!window.jb385Beechat, k: !!window.jb385Booking, f: !!window.jb385Flight,
      ver: (window.jb385Beechat||{}).version, err: 0 })""")
    check('①-0 부팅 — v385 모듈 3종 로드 · pageerror 0', boot['b'] and boot['k'] and boot['f'] and boot['ver'] == 385 and errs == [], (boot, errs[:3]))

    hdr = J(pg, """() => { const h = document.querySelector('#ch3App .ch3-header'); const kids = Array.from(h.children);
      const ids = kids.map(c => c.id || (c.getAttribute('data-act') ? '@' + c.getAttribute('data-act') : c.className));
      function vis(e){ if(!e) return null; const r=e.getBoundingClientRect(); const cs=getComputedStyle(e); return { w: Math.round(r.width), h: Math.round(r.height), l: Math.round(r.left), r: Math.round(r.right), d: cs.display, v: cs.visibility }; }
      return JSON.stringify({ ids, qr: vis(document.getElementById('v366QrBtn')), add: vis(document.getElementById('ch3AddFriendBtn')), pin: vis(document.getElementById('ch3PinShortcutBtn')), set: vis(h.querySelector('[data-act=\"openSettings\"]')),
        me: !!document.getElementById('v385MeBtn'), meFirst: h.firstElementChild && h.firstElementChild.id, meName: (document.getElementById('v385MeName')||{}).textContent || '', meSt: (document.getElementById('v385MeStatus')||{}).textContent || '',
        closeHidden: getComputedStyle(h.querySelector('[data-act=\"close\"]')).display, brandHidden: getComputedStyle(h.querySelector('.ch3-brand')).display,
        vw: window.innerWidth, bodyProfileHidden: (document.getElementById('v366ProfileLine')||{}).className || '' }); }""")
    check('①-1 42번 헤더 — #ch3AddFriendBtn 복구·표시 · 오른쪽 순서 [v366QrBtn → ch3AddFriendBtn → ch3PinShortcutBtn → openSettings]',
          hdr['ids'][0] == 'v385MeBtn' and hdr['ids'][-4:] == ['v366QrBtn', 'ch3AddFriendBtn', 'ch3PinShortcutBtn', '@openSettings']
          and hdr['qr']['w'] > 20 and hdr['add']['w'] > 20 and hdr['pin']['w'] > 20 and hdr['set']['w'] > 20
          and hdr['qr']['d'] != 'none' and hdr['add']['d'] != 'none' and hdr['add']['v'] == 'visible', hdr)
    check('①-2 42번 390px — 4개 아이콘 모두 화면 안(오른쪽 ≤ 390) · 겹침 없음 · 내 프로필 상단 왼쪽(첫 자식) · 이름 준 · 상태 메시지',
          all(hdr[k]['r'] <= 390 for k in ['qr', 'add', 'pin', 'set']) and hdr['qr']['r'] <= hdr['add']['l'] and hdr['add']['r'] <= hdr['pin']['l'] and hdr['pin']['r'] <= hdr['set']['l']
          and hdr['me'] and hdr['meFirst'] == 'v385MeBtn' and hdr['meName'] == '준' and len(hdr['meSt']) > 0, hdr)
    check('①-3 43번 — 상단 왼쪽 BeeChat 타이틀·✕ 숨김 · 본문 중복 프로필 숨김', hdr['closeHidden'] == 'none' and hdr['brandHidden'] == 'none' and 'v385Hide' in hdr['bodyProfileHidden'], hdr)
    # 친구 추가 클릭 → 친구 추가 화면
    ev(pg, "() => { document.getElementById('ch3AddFriendBtn').click(); }"); pg.wait_for_timeout(500)
    add1 = J(pg, "() => JSON.stringify({ modal: !!document.getElementById('v363Add') && !document.getElementById('v363Add').hidden, reqModal: !!document.getElementById('v384ReqModal') && !document.getElementById('v384ReqModal').hidden })")
    check('①-4 42번 — 친구 추가 버튼 탭 → (받은 요청 배지 있으면 요청 화면 먼저) 또는 친구 추가 화면 열림', add1['modal'] or add1['reqModal'], add1)
    ev(pg, "() => { try{ const m=document.getElementById('v363Add'); if(m) m.hidden=true; const r=document.getElementById('v384ReqModal'); if(r) r.hidden=true; }catch(e){} }")
    # P1 재현: 버튼이 사라진 뒤 다시 그려져도 복구되는가
    p1 = J(pg, """() => { const b=document.getElementById('ch3AddFriendBtn'); if(b) b.remove(); const q=document.getElementById('v366QrBtn'); if(q) q.remove();
      window.jb385Beechat.ensureHeader(JB_CH3_MESSENGER.getState());
      const h=document.querySelector('#ch3App .ch3-header');
      return JSON.stringify({ add: !!document.getElementById('ch3AddFriendBtn'), qr: !!document.getElementById('v366QrBtn'), order: Array.from(h.children).slice(-4).map(c=>c.id||c.getAttribute('data-act')) }); }""")
    check('①-5 42번 P1 — 친구 추가·QR 버튼이 지워진 뒤 ensureHeader 로도 복구 · 순서 QR→친구추가→바로가기→설정 유지',
          p1['add'] and p1['qr'] and p1['order'][0] == 'v366QrBtn' and p1['order'][1] == 'ch3AddFriendBtn' and p1['order'][2] == 'ch3PinShortcutBtn' and p1['order'][3] == 'openSettings', p1)
    ev(pg, "() => { JB_CH3_MESSENGER.render(); }"); pg.wait_for_timeout(400)
    p1b = J(pg, "() => JSON.stringify({ add: !!document.getElementById('ch3AddFriendBtn'), badge: (document.querySelector('#ch3AddFriendBtn .v384AddBadge')||{}).textContent || '' })")
    check('①-6 42번 — ch3 전체 render 후에도 친구 추가 버튼 + v384 받은 요청 숫자 배지 유지', p1b['add'], p1b)

    # 43번 본문
    fr = J(pg, """() => { const rec = document.getElementById('v385RecToggle'); const body = document.querySelector('#ch3Main .v385RecBody');
      const rows = Array.from(document.querySelectorAll('#ch3Main .v385FlatList .ch3-row'));
      const r0 = rows[0] ? getComputedStyle(rows[0]) : null;
      return JSON.stringify({ reqSec: !!document.querySelector('[data-v368-reqsec]'), noReq: !!document.getElementById('v368NoFriendReq'),
        rec: !!rec, exp: rec && rec.getAttribute('aria-expanded'), bodyHidden: body ? body.hidden : null, bodyDisp: body ? getComputedStyle(body).display : '',
        flat: !!document.querySelector('#ch3Main .v385FlatList'), rows: rows.length, bg: r0 && r0.backgroundColor, border: r0 && r0.borderTopWidth + ' ' + r0.borderBottomWidth, shadow: r0 && r0.boxShadow,
        subColor: rows[0] ? getComputedStyle(rows[0].querySelector('.ch3-rowmid small')).color : '', banners: document.querySelectorAll('#ch3Main .v385SlimBanner').length }); }""")
    check('①-7 43번 — 본문 받은 친구 요청 섹션·빈 안내 제거 · 추천 친구 기본 접힘(aria-expanded=false · 본문 hidden)',
          (not fr['reqSec']) and (not fr['noReq']) and fr['rec'] and fr['exp'] == 'false' and fr['bodyHidden'] and fr['bodyDisp'] == 'none', fr)
    check('①-8 43번 — 친구 목록 플랫(배경 transparent · 좌우 테두리 0 · 그림자 none · 연회색 상태 줄) · 친구 2명 → 배너 0',
          fr['flat'] and fr['rows'] == 2 and fr['bg'] in ('rgba(0, 0, 0, 0)', 'transparent') and fr['border'].startswith('0') and fr['shadow'] == 'none' and fr['banners'] == 0, fr)
    ev(pg, "() => { document.getElementById('v385RecToggle').click(); }"); pg.wait_for_timeout(200)
    fr2 = J(pg, "() => { const rec=document.getElementById('v385RecToggle'); const body=document.querySelector('#ch3Main .v385RecBody'); return JSON.stringify({ exp: rec.getAttribute('aria-expanded'), hidden: body.hidden, disp: getComputedStyle(body).display, open: window.jb385Beechat.recOpen(), cards: document.querySelectorAll('#ch3Main .ch3-reccard').length }); }")
    check('①-9 43번 — 추천 친구 헤더 탭 → 펼침(aria-expanded=true · 본문 표시 · 추천 카드 6)', fr2['exp'] == 'true' and fr2['hidden'] is False and fr2['disp'] != 'none' and fr2['open'] is True and fr2['cards'] == 6, fr2)
    ev(pg, "() => { document.getElementById('v385RecToggle').click(); }"); pg.wait_for_timeout(200)
    fr3 = J(pg, "() => JSON.stringify({ exp: document.getElementById('v385RecToggle').getAttribute('aria-expanded'), hidden: document.querySelector('#ch3Main .v385RecBody').hidden })")
    check('①-10 43번 — 다시 탭 → 접힘', fr3['exp'] == 'false' and fr3['hidden'] is True, fr3)

    # 친구 5명마다 배너
    ev(pg, """() => { const st = JB_CH3_MESSENGER.getState(); const base = st.friends[0];
      st.friends = []; for (let i = 1; i <= 11; i++) st.friends.push({ userId: 'u_x' + i, nickname: '친구' + i, country: 'KR', statusMsg: i === 1 ? '여행 중이에요' : '', avatar: base.avatar });
      JB_CH3_MESSENGER.render(); }"""); pg.wait_for_timeout(500)
    bn = J(pg, """() => { const rows = Array.from(document.querySelectorAll('#ch3Main .v385FlatList .ch3-row'));
      const kids = Array.from(rows[0].parentNode.children);
      const bIdx = []; kids.forEach((k, i) => { if (k.classList && k.classList.contains('v385SlimBanner')) bIdx.push(i); });
      const r0 = rows[0].getBoundingClientRect(), b0 = document.querySelector('.v385SlimBanner').getBoundingClientRect();
      return JSON.stringify({ rows: rows.length, banners: document.querySelectorAll('#ch3Main .v385SlimBanner').length, bIdx, slot: document.querySelector('.v385SlimBanner').getAttribute('data-v385-aff-slot'),
        rowH: Math.round(r0.height), bannerH: Math.round(b0.height), status1: rows[0].querySelector('.ch3-rowmid small').textContent }); }""")
    check('①-11 43번 — 친구 11명 → 5명마다 슬림 배너 2개 (인덱스 5·11) · 높이 ≈ 친구 1명 행 높이 · statusMsg 한 줄 상태 표시',
          bn['rows'] == 11 and bn['banners'] == 2 and bn['bIdx'] == [5, 11] and bn['slot'] == '1' and abs(bn['bannerH'] - bn['rowH']) <= 8 and bn['status1'] == '여행 중이에요', bn)
    pg.screenshot(path=os.path.join(SHOTS, 'v385_friends_flat_390.png'))

    # 설정 시트 — 다크 모드 · 번역기로 돌아가기
    ev(pg, """() => { document.querySelector('#ch3App .ch3-header [data-act="openSettings"]').click(); }"""); pg.wait_for_timeout(500)
    st1 = J(pg, """() => JSON.stringify({ sheet: JB_CH3_MESSENGER.getState().sheet && JB_CH3_MESSENGER.getState().sheet.type, darkRow: !!document.getElementById('v385DarkRow'), sw: !!document.getElementById('v385DarkSw'),
      exit: (document.getElementById('v385ExitBtn')||{}).textContent || '', ownerEntry: !!document.getElementById('v381OwnerEntry'), theme: document.documentElement.getAttribute('data-theme'), swOn: document.getElementById('v385DarkSw').classList.contains('on') })""")
    check('②-0 44번 설정 시트 — 다크 모드 토글 행 + 번역기로 돌아가기 버튼 + 오너 모드(사업자) 공존 · 기본 light(토글 off)',
          st1['sheet'] == 'settings' and st1['darkRow'] and st1['sw'] and st1['exit'] == '번역기로 돌아가기' and st1['ownerEntry'] and st1['theme'] == 'light' and st1['swOn'] is False, st1)
    ev(pg, "() => { document.getElementById('v385DarkSw').click(); }"); pg.wait_for_timeout(400)
    dk = J(pg, """() => { const cs = e => getComputedStyle(e); return JSON.stringify({ theme: document.documentElement.getAttribute('data-theme'), stored: localStorage.getItem('theme_v1'),
      isDark: window.jb385Beechat.isDark(), swOn: document.getElementById('v385DarkSw').classList.contains('on'), sub: (document.getElementById('v385DarkSub')||{}).textContent || '',
      sheetBg: cs(document.querySelector('#ch3App .ch3-sheet')).backgroundColor, rowBg: cs(document.querySelector('#ch3App .ch3-setrow')).backgroundColor, text: cs(document.querySelector('#ch3App .ch3-setrow b')).color,
      sheetBtnBg: cs(document.querySelector('#ch3App .ch3-sheetbtn')).backgroundColor, iconBtnBg: cs(document.querySelector('#ch3App .ch3-iconbtn')).backgroundColor,
      reqCardBg: (function(){ window.jb384Beechat.openReqModal(); const bg = cs(document.getElementById('v384ReqCard')).backgroundColor; window.jb384Beechat.closeReqModal(); return bg; })(),
      tabBg: cs(document.querySelector('#ch3App .ch3-tab:not(.on)')).color }); }""")
    check('②-1 44번 다크 모드 — html[data-theme=dark] · theme_v1=dark · 토글 on · 설정 시트/행/버튼/요청카드/탭 다크 토큰 적용',
          dk['theme'] == 'dark' and dk['stored'] == 'dark' and dk['isDark'] and dk['swOn'] and dk['sheetBg'] == 'rgb(22, 25, 31)'
          and dk['rowBg'] == 'rgb(22, 25, 31)' and dk['sheetBtnBg'] == 'rgb(22, 25, 31)' and dk['iconBtnBg'] == 'rgb(22, 25, 31)'
          and dk['reqCardBg'] == 'rgb(29, 33, 42)' and dk['text'] != 'rgb(17, 19, 24)', dk)
    pg.screenshot(path=os.path.join(SHOTS, 'v385_dark_settings_390.png'))
    ev(pg, "() => { document.getElementById('v385DarkSw').click(); }"); pg.wait_for_timeout(300)
    dk2 = J(pg, "() => JSON.stringify({ theme: document.documentElement.getAttribute('data-theme'), stored: localStorage.getItem('theme_v1'), swOn: document.getElementById('v385DarkSw').classList.contains('on') })")
    check('②-2 44번 다크 모드 끄기 → light 복귀 · 전역 theme_v1 동기화', dk2['theme'] == 'light' and dk2['stored'] == 'light' and not dk2['swOn'], dk2)
    # 외부(전역 applyTheme) 변경도 시트 토글에 반영
    ev(pg, "() => { window.applyTheme('dark', true); }"); pg.wait_for_timeout(700)
    dk3 = J(pg, "() => JSON.stringify({ theme: document.documentElement.getAttribute('data-theme'), swOn: document.getElementById('v385DarkSw').classList.contains('on') })")
    check('②-3 44번 — 전역 테마(applyTheme) 변경 → BeeChat 설정 토글 자동 동기화', dk3['theme'] == 'dark' and dk3['swOn'], dk3)
    ev(pg, "() => { window.applyTheme('light', true); }"); pg.wait_for_timeout(200)
    # 번역기로 돌아가기
    ev(pg, "() => { document.getElementById('v385ExitBtn').click(); }"); pg.wait_for_timeout(600)
    ex1 = J(pg, """() => JSON.stringify({ open: JB_CH3_MESSENGER.getState().open, hidden: document.getElementById('ch3App').hidden, sheet: JB_CH3_MESSENGER.getState().sheet })""")
    check('②-4 43번 설정 [번역기로 돌아가기] 1탭 → BeeChat 닫힘(open=false · #ch3App hidden)', ex1['open'] is False and ex1['hidden'] is True, ex1)
    pg.close(); ctx.close()

    # ---- 360px 좁은 화면 ----
    ctx, pg, errs = fresh(360, 800)
    open_ch3(pg, 'friends')
    h360 = J(pg, """() => { const h = document.querySelector('#ch3App .ch3-header'); const els = ['v385MeBtn','v366QrBtn','ch3AddFriendBtn','ch3PinShortcutBtn'].map(id => document.getElementById(id)).concat([h.querySelector('[data-act=\"openSettings\"]')]);
      const rects = els.map(e => { const r = e.getBoundingClientRect(); return { id: e.id || 'set', l: Math.round(r.left), r: Math.round(r.right), w: Math.round(r.width), h: Math.round(r.height) }; });
      const me = document.getElementById('v385MeBtn').getBoundingClientRect();
      return JSON.stringify({ rects, vw: window.innerWidth, meW: Math.round(me.width), meTxtW: Math.round(document.getElementById('v385MeName').getBoundingClientRect().width), overflow: document.getElementById('v385MeBtn').scrollWidth > document.getElementById('v385MeBtn').clientWidth + 1, hdrScroll: h.scrollWidth, hdrClient: h.clientWidth }); }""")
    rs = h360['rects']
    check('③-1 360px — 상단 내 프로필 + 4아이콘 모두 화면 안 · 잘림 없음(헤더 scrollWidth ≤ clientWidth) · 왼쪽→오른쪽 순서 유지',
          all(x['w'] >= 28 and x['l'] >= 0 and x['r'] <= 360 for x in rs) and rs[0]['id'] == 'v385MeBtn'
          and rs[1]['id'] == 'v366QrBtn' and rs[2]['id'] == 'ch3AddFriendBtn' and rs[3]['id'] == 'ch3PinShortcutBtn'
          and rs[1]['r'] <= rs[2]['l'] and rs[2]['r'] <= rs[3]['l'] and rs[3]['r'] <= rs[4]['l']
          and h360['hdrScroll'] <= h360['hdrClient'] + 1, h360)
    pg.screenshot(path=os.path.join(SHOTS, 'v385_header_360.png'))
    check('③-2 360px — pageerror 0', errs == [], errs[:3])
    pg.close(); ctx.close()

    # =====================================================================
    print('\n[④ 41번 AI 대화 — 내용 위 · 꿀벌 아래 · 배경 무변경]')
    # =====================================================================
    ctx, pg, errs = fresh(390, 844)
    ev(pg, "() => { window.jb383AiChat.open(); }"); pg.wait_for_timeout(500)
    ai0 = J(pg, """() => { const st=document.getElementById('v383BeeStage'), body=document.getElementById('v383AiScroll'), chat=document.querySelector('.v383Chat'), bb=document.getElementById('v383BeeBtn'), img=document.querySelector('.v383BeeImg');
      const rb = bb.getBoundingClientRect(); const sb = st.getBoundingClientRect(), bodyR = body.getBoundingClientRect();
      return JSON.stringify({ stageParent: st.parentNode.id, bodyFirst: body.firstElementChild.id, convo: chat.classList.contains('v385Convo'), beeW: Math.round(rb.width), imgW: Math.round(img.getBoundingClientRect().width),
        stCenterY: Math.round(sb.top + sb.height/2), bodyCenterY: Math.round(bodyR.top + bodyR.height/2), bg: getComputedStyle(chat).backgroundColor, stDisp: getComputedStyle(document.getElementById('v383AiStatus')).display }); }""")
    check('④-1 41번 빈 화면 — 큰 꿀벌 중앙(스테이지 #v383AiScroll 첫 자식 · 버튼 148px · 상태 문구 표시 · v385Convo 없음)',
          ai0['stageParent'] == 'v383AiScroll' and ai0['bodyFirst'] == 'v383BeeStage' and ai0['convo'] is False and ai0['beeW'] >= 140 and ai0['imgW'] >= 120 and ai0['stDisp'] != 'none', ai0)
    ev(pg, "() => { window.jb383AiChat.submitText('방콕 마사지'); }"); pg.wait_for_timeout(500)
    ai1 = J(pg, """() => { const st=document.getElementById('v383BeeStage'), row=document.querySelector('.v383AiInputRow'), body=document.getElementById('v383AiScroll'), chat=document.querySelector('.v383Chat'), bb=document.getElementById('v383BeeBtn'), img=document.querySelector('.v383BeeImg'), flow=document.getElementById('v383AiCards').parentNode;
      const rb=bb.getBoundingClientRect(), rr=row.getBoundingClientRect(), fr=flow.getBoundingClientRect(), hdr=document.querySelector('.v383ChatHead').getBoundingClientRect();
      return JSON.stringify({ stageParent: st.parentNode.className, rowFirst: row.firstElementChild.id, bodyFirst: body.firstElementChild.id || body.firstElementChild.className, convo: chat.classList.contains('v385Convo'),
        beeW: Math.round(rb.width), imgW: Math.round(img.getBoundingClientRect().width), beeInRow: rb.top >= rr.top - 2 && rb.bottom <= rr.bottom + 2, flowTop: Math.round(fr.top), hdrBottom: Math.round(hdr.bottom), flowGap: Math.round(fr.top - hdr.bottom),
        statusDisp: getComputedStyle(document.getElementById('v383AiStatus')).display, said: window.jb383AiChat.state().said, bg: getComputedStyle(chat).backgroundColor, flowInBody: flow.parentNode.id }); }""")
    check('④-2 41번 대화 시작 — 대화·결과 카드(#v383AiFlow)가 헤더 바로 아래 맨 위 · 꿀벌 버튼은 작게(46px) 입력창 행 안 왼쪽(엄지 자리) · 큰 여백/상태 문구 숨김',
          ai1['convo'] and ai1['rowFirst'] == 'v383BeeStage' and ai1['stageParent'] == 'v383AiInputRow' and ai1['bodyFirst'] == 'v383AiFlow'
          and ai1['beeW'] == 46 and ai1['imgW'] == 42 and ai1['beeInRow'] and ai1['statusDisp'] == 'none' and ai1['flowInBody'] == 'v383AiScroll'
          and ai1['flowGap'] <= 16 and ai1['said'] == '방콕 마사지', ai1)
    check('④-3 41번 — 배경색은 기존 그대로(변경 규칙 없음 · 빈 화면과 대화 중 배경색 동일)', ai1['bg'] == ai0['bg'], (ai0['bg'], ai1['bg']))
    pg.screenshot(path=os.path.join(SHOTS, 'v385_aichat_convo_390.png'))
    ev(pg, "() => { window.jb383AiChat.close(); }"); pg.wait_for_timeout(200)
    check('④-4 41번 pageerror 0', errs == [], errs[:3])
    pg.close(); ctx.close()

    # =====================================================================
    print('\n[⑤ 31·35~40 예약 · 오너 모드 (실서버 모의)]')
    # =====================================================================
    ctx, pg, errs = fresh(390, 844, 'live')
    ev(pg, MOCK_JS); ev(pg, "() => { window.__jb381Loc = { lat: 13.73, lng: 100.56 }; }")
    ev(pg, seed_shops_js())
    open_ch3(pg, 'friends')
    ev(pg, "() => { document.querySelector('#ch3Tabs5 [data-tab=\"autoreserve\"]').click(); }"); pg.wait_for_timeout(1500)
    b0 = J(pg, """() => { const top=document.getElementById('v385BkTop'), cats=document.getElementById('v385Cats'), root=document.getElementById('v381BookRoot');
      const tr=top?top.getBoundingClientRect():{height:0,top:0,bottom:0}, cr=cats?cats.getBoundingClientRect():{height:0,top:0,bottom:0};
      const cards=Array.from(document.querySelectorAll('#v381BkShops .v385ShopCard'));
      const c0=cards[0]; const c0r=c0?c0.getBoundingClientRect():null; const th=c0?c0.querySelector('.v385ShopThumb'):null;
      const fab=document.getElementById('v385AutoFab'), comm=document.getElementById('v366CommBtn');
      const fr=fab?fab.getBoundingClientRect():null, cr2=comm?comm.getBoundingClientRect():null;
      const tabPrem=document.querySelector('#ch3Tabs5 .ch3-tabAuto .ch3-tabprem');
      return JSON.stringify({ root: !!root, sec: !!document.getElementById('v385SectorBar'), mic: !!document.getElementById('v383MicHint'),
        topH: Math.round(tr.height), catsH: Math.round(cr.height), headBottom: Math.round(cr.bottom - root.getBoundingClientRect().top), gap: Math.round(cr.top - tr.bottom), topW: Math.round(top.getBoundingClientRect().width),
        topKids: Array.from(top.children).map(x=>x.id||x.className), catsOverflow: getComputedStyle(cats).overflowX, catsScroll: cats.scrollWidth > cats.clientWidth,
        cards: cards.length, cardTap: c0 && c0.getAttribute('data-v381-bk'), hasBtn: !!c0.querySelector('button'), noSched: !/상세.*시간표|시간표 보기/.test(document.getElementById('v381BkShops').textContent),
        thumb: th ? Math.round(th.getBoundingClientRect().width) + 'x' + Math.round(th.getBoundingClientRect().height) : '', thumbImg: !!c0.querySelector('.v385ShopThumb img'),
        cardRows: c0 ? Math.round(c0.getBoundingClientRect().height) : 0, meta: Array.from(document.querySelectorAll('.v385ShopMeta')).map(x=>x.textContent),
        fab: !!fab, fabTxt: fab ? fab.innerText : '', fabRect: fr && { h: Math.round(fr.height), b: Math.round(fr.bottom), r: Math.round(fr.right) }, commRect: cr2 && { b: Math.round(cr2.bottom), t: Math.round(cr2.top) },
        fabAboveComm: fr && cr2 ? fr.bottom <= cr2.top : false,
        tabPremTxt: tabPrem ? tabPrem.textContent : '', tabPremDisp: tabPrem ? getComputedStyle(tabPrem).display : '', tabPremBg: tabPrem ? getComputedStyle(tabPrem).backgroundImage.slice(0, 40) : '' }); }""")
    check('⑤-1 35번 유저 헤더 2줄 — 1줄 [예약 · 도시 검색 · 지도 · 내 예약](높이 ≤ 46) + 2줄 [카테고리 칩 가로 스크롤(한 줄 ≤ 46)] 합계 ≤ 92',
          b0['root'] and b0['topH'] <= 46 and b0['catsH'] <= 46 and (b0['topH'] + b0['catsH'] + b0['gap']) <= 92 and b0['gap'] <= 8 and b0['catsOverflow'] == 'auto' and b0['catsScroll']
          and b0['topKids'][0] == 'v385BkTitle' and 'v381BkCity' in b0['topKids'] and 'v381BkMapBtn' in b0['topKids'] and 'v381BkMineBtn' in b0['topKids'], b0)
    check('⑤-2 35번 카드 — 작은 썸네일(약 60px ≥ 2줄) + 가게 이름 + 영업시간·평점·금액 한 줄 · 카드 전체 클릭(pickShop) · 테두리 안 버튼/「상세 시간표 보기」 없음',
          b0['cards'] == 4 and b0['cardTap'] == 'pickShop' and (not b0['hasBtn']) and b0['noSched'] and b0['thumb'] == '60x60' and b0['thumbImg']
          and b0['meta'][0] == '매일 10:00-22:00 · ★ 4.8 · 500 THB~' and b0['cardRows'] <= 92, b0)
    check('⑤-3 35번 자동 예약 강조 — 우하단 큰 PREMIUM 자동 예약 버튼(높이 52 · 여행자 커뮤니티 버튼 바로 위) · 하단 예약 탭 PREMIUM 금색 배지 표시',
          b0['fab'] and 'PREMIUM' in b0['fabTxt'] and '자동 예약' in b0['fabTxt'] and b0['fabRect']['h'] >= 50 and b0['fabAboveComm']
          and b0['tabPremTxt'] == 'PREMIUM' and b0['tabPremDisp'] == 'block' and 'gradient' in b0['tabPremBg'], b0)
    check('⑤-4 36번 일반 유저(PIN 인증 전) — 오너 모드 섹터 미노출 · 말로 해보세요 바 유지(sector off)',
          (not b0['sec']) and b0['mic'], b0)
    # FAB 클릭 → AI 대화
    ev(pg, "() => { document.getElementById('v385AutoFab').click(); }"); pg.wait_for_timeout(400)
    fab1 = J(pg, "() => JSON.stringify({ ai: !!document.getElementById('v383AiModal') && !document.getElementById('v383AiModal').hidden })")
    check('⑤-5 자동 예약 FAB 탭 → AI 대화(자동 예약) 열림', fab1['ai'], fab1)
    ev(pg, "() => { window.jb383AiChat.close(); }"); pg.wait_for_timeout(200)

    # 카드 탭 → 상세
    ev(pg, "() => { document.querySelector('#v381BkShops .v385ShopCard').click(); }"); pg.wait_for_timeout(900)
    d0 = J(pg, """() => { const promo=document.getElementById('v381BkPromoBanner'); const blocks=Array.from(document.querySelectorAll('#v381BkBlocks > *'));
      return JSON.stringify({ view: jb381.book.state().view, promo: !!promo, promoBadge: promo ? promo.querySelector('.v385PromoBadge').textContent : '', promoTitle: promo ? promo.querySelector('b').textContent : '', promoText: promo ? promo.querySelector('small').textContent : '',
        blocks: blocks.length, order: blocks.map(x=>x.getAttribute('data-btype') + ':' + x.className), firstText: blocks[0] ? blocks[0].textContent : '', hours: (document.getElementById('v381BkHours')||{}).textContent || '',
        infoHours: /영업시간/.test((document.getElementById('v381BkLocation')||{}).textContent || ''), photoW: blocks[1] ? Math.round(blocks[1].getBoundingClientRect().width) : 0, containerW: Math.round(document.getElementById('v381BkBlocks').getBoundingClientRect().width) }); }""")
    check('⑤-6 35·37·38번 상세 — 카드 탭으로 바로 가게 글 이동 · 37번 블록 순서(글→사진→글) · 글씨체/크기 클래스 · 사진 크게(꽉 참) · 38번 PREMIUM 할인권 배너 · 영업시간',
          d0['view'] == 'shop' and d0['promo'] and d0['promoBadge'] == 'PREMIUM' and d0['promoTitle'] == '프리미엄 회원 전용 할인권' and d0['promoText'] == '프리미엄 회원 10% 할인'
          and d0['blocks'] == 3 and d0['order'][0] == 'text:v385BlkOut v385Font-gothic v385Size-md' and d0['order'][1].startswith('photo:v385Blk v385BlkPhoto v385Photo-lg') and d0['order'][2] == 'text:v385BlkOut v385Font-serif v385Size-lg'
          and d0['firstText'] == '소개 글 shp_a' and '매일 10:00-22:00' in d0['hours'] and d0['infoHours'] and d0['photoW'] >= d0['containerW'] - 4, d0)
    pg.screenshot(path=os.path.join(SHOTS, 'v385_booking_detail_390.png'))

    # 예약 화면 → 안심 가격 체크
    ev(pg, "() => { document.getElementById('v381BkStartBook').click(); }"); pg.wait_for_timeout(900)
    ev(pg, "() => { const it=document.querySelector('.v381ItemPickCard'); if(it) it.click(); }"); pg.wait_for_timeout(300)
    ev(pg, "() => { const sl=document.querySelector('.v381SlotBtn:not([disabled])'); if(sl) sl.click(); }"); pg.wait_for_timeout(300)
    fp = J(pg, "() => { const e=document.getElementById('v381BkFair'); return JSON.stringify({ txt: e ? e.textContent : '', lvl: e ? e.getAttribute('data-level') : '' }); }")
    check('⑥-1 31번 예약 화면 — 품목 선택 시 조용한 안심 가격 체크 문구(「안심 가격 체크 · 평균 수준이에요」 · 같은 도시·품목 중앙값 비교)',
          fp['txt'] == '안심 가격 체크 · 평균 수준이에요' and fp['lvl'] == 'avg', fp)
    unit = J(pg, """() => { const B=window.jb385Booking; const out={};
      out.low = B.checkPrice({city:'Bangkok', item:'타이 마사지 60분', currency:'THB', amount: 300});
      out.high = B.checkPrice({city:'Bangkok', item:'타이 마사지 60분', currency:'THB', amount: 900});
      out.none = B.checkPrice({city:'Seoul', item:'타이 마사지 60분', currency:'THB', amount: 500});
      out.none2 = B.checkPrice({city:'Bangkok', item:'아무 품목', currency:'USD', amount: 500});
      out.parsed = [B.parseCoordsFromText('https://www.google.com/maps/@13.7373,100.5600,17z'), B.parseCoordsFromText('https://maps.google.com/?q=13.7563,100.5018'), B.parseCoordsFromText('https://maps.google.com/maps?ll=13.75,100.50'), B.parseCoordsFromText('https://www.google.com/maps/place/X/data=!3m1!4b1!4m6!3d13.70!4d100.52'), B.parseCoordsFromText('평범한 주소')];
      out.med = B.medianOf([100,500,300]);
      return JSON.stringify(out); }""")
    check('⑥-2 31번 단위 — 저렴(약 N% 저렴해요) · 30% 이상 높음(조금 높아요) · 표본 부족(비교 데이터 수집 중) · 중앙값 · 좌표 추출 4패턴 + 일반 주소 null',
          '저렴해요' in unit['low']['text'] and '41%' in unit['low']['text'] and unit['low']['level'] == 'low'
          and unit['high']['text'] == '이 지역 평균보다 조금 높아요' and unit['high']['level'] == 'high'
          and unit['none']['text'] == '비교 데이터 수집 중' and unit['none']['level'] == 'none' and unit['none2']['level'] == 'none'
          and abs(unit['med'] - 300) < 0.01 and unit['parsed'][0]['lat'] == 13.7373 and unit['parsed'][1]['lng'] == 100.5018
          and unit['parsed'][2]['lat'] == 13.75 and unit['parsed'][3]['lat'] == 13.7 and unit['parsed'][4] is None, unit)
    # 예약 제출 → 진동 + 예약 생성
    ev(pg, "() => { document.getElementById('v381BkSubmit').click(); }"); pg.wait_for_timeout(1200)
    sub1 = J(pg, """() => JSON.stringify({ view: jb381.book.state().view, mine: (jb381.book.state().mine||[]).length, vib: window.__vib.slice(), roomOpen: !!document.getElementById('v381RoomModal') && !document.getElementById('v381RoomModal').hidden })""")
    check('⑥-3 31·40번 — 예약 제출 → 예약 생성·1:1 방 · 진동 피드백', sub1['mine'] >= 1 and len(sub1['vib']) >= 1, sub1)
    ev(pg, "() => { try{ document.querySelector('#v381RoomModal [data-v381-act=\"closeRoom\"]') && document.querySelector('#v381RoomModal [data-v381-act=\"closeRoom\"]').click(); }catch(e){} }"); pg.wait_for_timeout(400)

    # 오너 모드 (같은 계정: 시드 가게 4개는 다른 사장님 → 목록을 비워 내 가게를 새로 등록)
    ev(pg, "() => { window.__MOCK.index = []; const m=JB_CH3_MESSENGER.getState(); m.tab='autoreserve'; JB_CH3_MESSENGER.render(); }"); pg.wait_for_timeout(900)
    ev(pg, "() => { const b=document.getElementById('v381BkMineBtn'); }")
    # 오너 모드 열기: 설정 시트 → 오너 모드 (사업자)
    ev(pg, "() => { document.querySelector('#ch3App .ch3-header [data-act=\"openSettings\"]').click(); }"); pg.wait_for_timeout(400)
    ev(pg, "() => { document.getElementById('v381OwnerEntry').click(); }"); wait_sel(pg, '#v381OwnerPinIssue')
    ev(pg, "() => { document.getElementById('v381OwnerPinIssue').click(); }"); pg.wait_for_timeout(200)
    try: pg.wait_for_function("() => /482913/.test((document.getElementById('v381OwnerPinHint')||{}).textContent || '')", timeout=4000)
    except Exception: pass
    ev(pg, "() => { const i=document.getElementById('v381OwnerPin'); i.value='482913'; document.getElementById('v381OwnerPinGo').click(); }")
    wait_sel(pg, '#v381OBHours', 5000); pg.wait_for_timeout(200)
    ow = J(pg, """() => { const note=document.getElementById('v381OwnerNote'); const lat=document.getElementById('v381OBLat'), lng=document.getElementById('v381OBLng');
      const lr = lat ? lat.getBoundingClientRect() : null;
      return JSON.stringify({ open: !document.getElementById('v381OwnerModal').hidden, hours: !!document.getElementById('v381OBHours'), promo: !!document.getElementById('v381OBPromoBenefit'),
        latType: lat && lat.type, latVis: lr ? Math.round(lr.width) + 'x' + Math.round(lr.height) : '', lngType: lng && lng.type,
        editor: !!document.getElementById('v381BlkEditor'), addText: !!document.getElementById('v381BlkAddText'), addPhoto: !!document.getElementById('v381BlkAddPhoto'),
        descGone: !document.getElementById('v381OBDesc'), sectorOwner: !!document.querySelector('#v381OwnerModal #v385SectorBar'), ownerOn: document.querySelector('#v385SectorOwner') && document.querySelector('#v385SectorOwner').classList.contains('on'), txt: document.getElementById('v381OwnerModal').innerText.slice(0,160), err: (document.getElementById('v381OwnerErr')||{}).textContent || '', claimed: !!(window.__MOCK||{}).claimed, idx: ((window.__MOCK||{}).index||[]).length }); }""")
    check('⑤-7 39번 오너 기본 정보 — 위도·경도 숫자 입력 숨김(type=hidden · 화면 크기 0) · 지도 링크 칸 · 영업시간 · PREMIUM 혜택 문구 · 블로그 블록 에디터',
          ow['open'] and ow['hours'] and ow['promo'] and ow['latType'] == 'hidden' and ow['lngType'] == 'hidden' and ow['latVis'] == '0x0'
          and ow['editor'] and ow['addText'] and ow['addPhoto'] and ow['descGone'], ow)
    check('⑤-8 36번 PIN 인증 사장님 — 오너 모달 안 상단 2섹터(오너 모드 활성) 표시', ow['sectorOwner'] and ow['ownerOn'], ow)

    # 폼 입력 + 블록 추가/이동/삭제/사진 업로드 + 위치 자동 추출
    ev(pg, """() => { document.getElementById('v381OBName').value='릴렉스 마사지';
      document.getElementById('v381OBRegion').value='Bangkok';
      document.getElementById('v381OBHours').value='매일 10:00-22:00';
      document.getElementById('v381OBMapUrl').value='https://maps.google.com/?q=13.7373,100.5600';
      document.getElementById('v381OBMapUrl').dispatchEvent(new Event('change', {bubbles:true}));
      document.getElementById('v381OBPromoBenefit').value='프리미엄 회원 10% 할인 · 첫 방문 쿠폰';
      document.getElementById('v381OBAddress').value='123 Sukhumvit';
      document.getElementById('v381OBPromoBenefit').dispatchEvent(new Event('change', {bubbles:true})); }"""); pg.wait_for_timeout(250)
    loc1 = J(pg, "() => JSON.stringify({ note: (document.getElementById('v385LocNote')||{}).textContent || '', lat: document.getElementById('v381OBLat').value, lng: document.getElementById('v381OBLng').value })")
    check('⑤-9 39번 구글 지도 링크 → 좌표 자동 추출(13.737300, 100.560000) · 안내 문구 갱신',
          '13.737300' in loc1['note'] and '100.560000' in loc1['note'] and loc1['lat'] == '13.7373' and loc1['lng'] == '100.56', loc1)
    # 글 블록 2개 + 사진 블록 1개
    ev(pg, "() => { document.getElementById('v381BlkAddText').click(); }"); pg.wait_for_timeout(200)
    ev(pg, "() => { document.getElementById('v381BlkAddPhoto').click(); }"); pg.wait_for_timeout(200)
    ev(pg, "() => { document.getElementById('v381BlkAddText').click(); }"); pg.wait_for_timeout(200)
    ids = J(pg, """() => { const c = Array.from(document.querySelectorAll('#v381BlkEditor .v385BlkEdit'));
      return JSON.stringify({ types: c.map(x=>x.getAttribute('data-btype')), fontSel: document.querySelectorAll('#v381BlkEditor select[data-v385-bblk=\"font\"]').length, sizeSel: document.querySelectorAll('#v381BlkEditor select[data-v385-bblk=\"size\"]').length,
        photoSz: Array.from(document.querySelectorAll('#v381BlkEditor [data-v381-act=\"blkPhotoSize\"]')).map(x=>x.textContent), moves: document.querySelectorAll('#v381BlkEditor [data-v381-act=\"blkUp\"]').length }); }""")
    check('⑤-10 37번 블록 자유 추가 — 글·사진·글 3블록 · 글 블록 글씨체/크기 선택 · 사진 크기 [작게/보통/크게(꽉 참)] · 위/아래 이동·삭제 버튼',
          ids['types'] == ['text', 'photo', 'text'] and ids['fontSel'] == 2 and ids['sizeSel'] == 2 and ids['photoSz'] == ['작게', '보통', '크게(꽉 참)'] and ids['moves'] == 3, ids)
    # 텍스트·글씨체 입력 + 사진 업로드(2번째 블록)
    ev(pg, """() => { const tas=document.querySelectorAll('#v381BlkEditor .v385BlkText'); tas[0].value='방콕 아속역 근처 릴렉스 마사지입니다.'; tas[1].value='조용한 1인룸에서 편안하게 쉬어 가세요.';
      const fs=document.querySelectorAll('#v381BlkEditor select[data-v385-bblk=\"font\"]'); fs[0].value='serif'; fs[0].dispatchEvent(new Event('change',{bubbles:true}));
      const ss=document.querySelectorAll('#v381BlkEditor select[data-v385-bblk=\"size\"]'); ss[1].value='lg'; ss[1].dispatchEvent(new Event('change',{bubbles:true})); }"""); pg.wait_for_timeout(150)
    pg.set_input_files('#v381BlkEditor input[data-v385-blkphoto]', PNG_PATH); pg.wait_for_timeout(900)
    up1 = J(pg, """() => { const c = Array.from(document.querySelectorAll('#v381BlkEditor .v385BlkEdit')); const img = c[1] ? c[1].querySelector('.v385BlkImg') : null;
      const o = jb381.owner.state().form.introBlocks; return JSON.stringify({ img: !!img && img.src.indexOf('data:image/') === 0, urlLen: o[1] && (o[1].url||'').length, hiddenFile: !!document.querySelector('#v381BlkEditor input[data-v385-blkphoto]') }); }""")
    check('⑤-11 37번 사진 블록 — 파일 선택 → 자동 축소(dataURL) 후 블록에 표시 · 숨은 파일 칸 유지', up1['img'] and up1['urlLen'] > 20, up1)
    # 사진 크기 [작게] → [크게(꽉 참)] · 위/아래 이동 · 삭제(3번째 글 블록 삭제)
    ev(pg, "() => { document.querySelectorAll('#v381BlkEditor [data-v381-act=\"blkPhotoSize\"]')[0].click(); }"); pg.wait_for_timeout(250)   # 작게(sm)
    ps1 = J(pg, "() => { const img = document.querySelector('#v381BlkEditor .v385BlkImg'); return JSON.stringify({ cls: img.className, sz: jb381.owner.state().form.introBlocks[1].size }); }")
    check('⑤-12 37번 사진 크기 조절 [작게] → 블록 size=sm · 이미지 축소 클래스(v385Photo-sm)', 'v385Photo-sm' in ps1['cls'] and ps1['sz'] == 'sm', ps1)
    ev(pg, "() => { document.querySelectorAll('#v381BlkEditor [data-v381-act=\"blkPhotoSize\"]')[2].click(); }"); pg.wait_for_timeout(250)   # 크게(lg)
    ev(pg, "() => { document.querySelectorAll('#v381BlkEditor [data-v381-act=\"blkUp\"]')[2].click(); }"); pg.wait_for_timeout(250)          # 3번째(글) 위로
    mv1 = J(pg, "() => JSON.stringify({ types: Array.from(document.querySelectorAll('#v381BlkEditor .v385BlkEdit')).map(x=>x.getAttribute('data-btype')), sz: jb381.owner.state().form.introBlocks[1].size })")
    check('⑤-13 37번 위로 이동 — [글, 사진, 글] → [글, 글, 사진] · 사진 [크게(꽉 참)] size=lg',
          mv1['types'] == ['text', 'text', 'photo'] and mv1['sz'] == 'lg', mv1)
    ev(pg, "() => { document.querySelectorAll('#v381BlkEditor [data-v381-act=\"blkDel\"]')[1].click(); }"); pg.wait_for_timeout(250)       # 두번째 글 삭제
    dl1 = J(pg, "() => JSON.stringify({ types: Array.from(document.querySelectorAll('#v381BlkEditor .v385BlkEdit')).map(x=>x.getAttribute('data-btype')), n: jb381.owner.state().form.introBlocks.length })")
    check('⑤-14 37번 블록 삭제 — 2번째 글 삭제 → [글, 사진] 2블록', dl1['types'] == ['text', 'photo'] and dl1['n'] == 2, dl1)
    # 저장 → 페이로드 · 알림 · 진동
    ev(pg, "() => { window.__vib.length = 0; document.getElementById('v381OBBasicSave').click(); }"); pg.wait_for_timeout(1400)
    sv = J(pg, """() => { const st = window.__MOCK; const shop = st.shops[st.index[0]] || {};
      return JSON.stringify({ note: (document.getElementById('v381OwnerNote')||{}).textContent || '', toast: (document.getElementById('ch3Toast')||{}).textContent || '', vib: window.__vib.slice(),
        hours: shop.hours || '', promo: shop.promoBenefitText || '', blocks: shop.introBlocks || [], lat: shop.lat, lng: shop.lng, desc: shop.description || '',
        local: (function(){ try{ return JSON.parse(localStorage.getItem('jb385_shop_local_v1:' + shop.shopId) || '{}'); }catch(e){ return {}; } })(),
        putCall: (st.calls || []).filter(x => x === 'PUT /owner/shop').length }); }""")
    check('⑤-15 40번 저장 — 「저장되었습니다.」 알림·토스트 · 진동 · PUT /owner/shop 1회 · hours·promoBenefitText·introBlocks·lat/lng 페이로드 포함',
          sv['note'].startswith('저장되었습니다.') and sv['toast'] == '저장되었습니다.' and len(sv['vib']) >= 1 and sv['putCall'] >= 1
          and sv['hours'] == '매일 10:00-22:00' and '프리미엄 회원 10% 할인' in sv['promo']
          and len(sv['blocks']) == 2 and sv['blocks'][0]['type'] == 'text' and sv['blocks'][0]['font'] == 'serif' and sv['blocks'][0]['text'].startswith('방콕 아속역')
          and sv['blocks'][1]['type'] == 'photo' and sv['blocks'][1]['size'] == 'lg' and sv['blocks'][1]['url'].startswith('data:image/')
          and sv['lat'] == 13.7373 and sv['lng'] == 100.56 and sv['desc'].startswith('방콕 아속역'), sv)
    check('⑤-16 37·38·35번 로컬 캐시 — jb385_shop_local_v1:<shopId> 에 hours·introBlocks·promoBenefitText 저장 (워커 v78 이전 폴백)',
          sv['local'].get('hours') == '매일 10:00-22:00' and len(sv['local'].get('introBlocks') or []) == 2 and '프리미엄' in (sv['local'].get('promoBenefitText') or ''), sv['local'])
    # 미리 보기 → 블록·배너·영업시간
    ev(pg, "() => { document.getElementById('v381OwnerPreviewBtn').click(); }"); pg.wait_for_timeout(700)
    pv = J(pg, """() => { const blocks = Array.from(document.querySelectorAll('#v381BkBlocks > *')); return JSON.stringify({ preview: !!document.querySelector('[data-v381-preview]'), blocks: blocks.length,
      t0: blocks[0] ? blocks[0].textContent : '', t0cls: blocks[0] ? blocks[0].className : '', ph: blocks[1] ? blocks[1].className : '', promo: !!document.getElementById('v381BkPromoBanner'), hours: (document.getElementById('v381BkHours')||{}).textContent || '' }); }""")
    check('⑤-17 오너 미리 보기 — 37번 블록 순서/글씨체 그대로(serif) · 사진 꽉 참 · 38번 PREMIUM 배너 · 영업시간 표시',
          pv['preview'] and pv['blocks'] == 2 and pv['t0'].startswith('방콕 아속역') and 'v385Font-serif' in pv['t0cls'] and 'v385Photo-lg' in pv['ph'] and pv['promo'] and '매일 10:00-22:00' in pv['hours'], pv)
    pg.screenshot(path=os.path.join(SHOTS, 'v385_owner_preview_390.png'))

    # 36번 — 미리 보기에서 오너 모드로 복귀한 뒤 일반 모드로 전환(섹터 탭) → 말로 해보세요 숨김 + 2섹터 · 스와이프
    ev(pg, "() => { const b=document.getElementById('v381OwnerBackBtn'); if(b) b.click(); }"); pg.wait_for_timeout(500)
    ev(pg, "() => { const y=document.querySelector('#v381OwnerModal [data-v385-sector=\"user\"]'); if(y) y.click(); }"); pg.wait_for_timeout(900)
    sec1 = J(pg, """() => { const bar=document.getElementById('v385SectorBar'); const root=document.getElementById('v381BookRoot'); const mic=document.getElementById('v383MicHint');
      return JSON.stringify({ modal: !document.getElementById('v381OwnerModal').hidden, bar: !!bar, barAt: bar ? bar.parentNode.id : '', userOn: document.getElementById('v385SectorUser') && document.getElementById('v385SectorUser').classList.contains('on'),
        hasSec: root && root.classList.contains('v385HasSector'), mic: mic ? getComputedStyle(mic).display : 'removed', active: typeof window.__v385SectorActive === "function" ? window.__v385SectorActive() : null }); }""")
    check('⑤-18 36번 [일반 모드] 탭 → 오너 모달 닫힘 · 예약 탭 상단에 2섹터([일반 모드] 활성) · 말로 해보세요 바 숨김',
          (not sec1['modal']) and sec1['bar'] and sec1['barAt'] == 'ch3Main' and sec1['userOn'] and sec1['hasSec'] and sec1['mic'] in ('none', 'removed') and sec1['active'], sec1)
    pg.screenshot(path=os.path.join(SHOTS, 'v385_sector_user_390.png'))
    # 스와이프: 예약 화면 왼쪽으로 → 오너 모드
    r0 = J(pg, "() => { const r=document.getElementById('v381BookRoot').getBoundingClientRect(); return JSON.stringify([Math.round(r.left+r.width*0.7), Math.round(r.top+140), Math.round(r.left+r.width*0.2), Math.round(r.top+142)]); }")
    ev(pg, "([a,b,c,d]) => window.__v385Swipe(a,b,c,d)", r0); pg.wait_for_timeout(1000)
    sw1 = J(pg, "() => JSON.stringify({ modal: !document.getElementById('v381OwnerModal').hidden, ownerOn: !!(document.querySelector('#v381OwnerModal #v385SectorOwner') && document.querySelector('#v381OwnerModal #v385SectorOwner').classList.contains('on')), barInModal: !!document.querySelector('#v381OwnerModal #v385SectorBar') })")
    check('⑤-19 36번 좌우 스와이프 — 예약(일반 모드)에서 왼쪽으로 밀기 → 오너 모드(모달) 즉시 전환 · 오너 모드 섹터 활성',
          sw1['modal'] and sw1['ownerOn'] and sw1['barInModal'], sw1)
    # 스와이프: 오너 모달 오른쪽으로 → 일반 모드
    r1 = J(pg, "() => { const r=document.querySelector('#v381OwnerModal .v381Sheet').getBoundingClientRect(); return JSON.stringify([Math.round(r.left+r.width*0.25), Math.round(r.top+160), Math.round(r.left+r.width*0.8), Math.round(r.top+162)]); }")
    ev(pg, "([a,b,c,d]) => window.__v385Swipe(a,b,c,d)", r1); pg.wait_for_timeout(1000)
    sw2 = J(pg, "() => JSON.stringify({ modal: !document.getElementById('v381OwnerModal').hidden, bar: !!document.getElementById('v385SectorBar'), userOn: document.getElementById('v385SectorUser') && document.getElementById('v385SectorUser').classList.contains('on') })")
    check('⑤-20 36번 — 오너 모드에서 오른쪽으로 밀기 → 일반 모드 복귀 · 2섹터 [일반 모드] 활성',
          (not sw2['modal']) and sw2['bar'] and sw2['userOn'], sw2)
    # 터치로 [오너 모드] 탭 → 오너 모달
    ev(pg, "() => { document.getElementById('v385SectorOwner').click(); }"); pg.wait_for_timeout(1000)
    sw3 = J(pg, "() => JSON.stringify({ modal: !document.getElementById('v381OwnerModal').hidden, tab: JB_CH3_MESSENGER.getState().tab })")
    check('⑤-21 36번 — [오너 모드] 섹터 탭 → 오너 모드 열림(같은 예약 탭 유지)', sw3['modal'] and sw3['tab'] == 'autoreserve', sw3)
    # 위치 추출 실패(일반 주소) → 저장은 되고 저장된 좌표 유지 + 안내
    ev(pg, "() => { const u=document.getElementById('v381OBMapUrl'); u.value=''; u.dispatchEvent(new Event('change',{bubbles:true})); const a=document.getElementById('v381OBAddress'); a.value='Bangkok Sukhumvit Soi 11'; a.dispatchEvent(new Event('change',{bubbles:true})); }"); pg.wait_for_timeout(200)
    ev(pg, "() => { window.__vib.length = 0; document.getElementById('v381OBBasicSave').click(); }"); pg.wait_for_timeout(1800)
    lf = J(pg, """() => { const st = window.__MOCK; const shop = st.shops[st.index[0]] || {}; return JSON.stringify({ note: (document.getElementById('v381OwnerNote')||{}).textContent || '', lat: shop.lat, lng: shop.lng, toast: (document.getElementById('ch3Toast')||{}).textContent || '', vib: window.__vib.slice() }); }""")
    check('⑤-22 39번 추출 실패 — 일반 주소는 온라인 검색 실패 → 「저장되었습니다.」 + 좌표를 찾지 못해 저장된 좌표 유지 안내 · 기존 lat/lng 그대로(13.7373, 100.56)',
          lf['note'].startswith('저장되었습니다.') and ('좌표를 찾지 못해' in lf['note'] or '저장된 좌표를 유지' in lf['note']) and lf['lat'] == 13.7373 and lf['lng'] == 100.56 and lf['toast'] == '저장되었습니다.', lf)
    # 저장소(시간표) 저장도 "저장되었습니다." + 진동
    ev(pg, """() => { const st = jb381.owner.state(); const sid = st.form.shopId;
      st.form.sections = [{ id: 'sec_own', name: '마사지', enabled: true, items: [{ id: 'itm_own', name: '타이 마사지 60분', durationMin: 60, price: 500, currency: 'THB', quoteOnly: false, description: '' }] }];
      st.schedSectionId = 'sec_own'; if (window.__MOCK.shops[sid]) window.__MOCK.shops[sid].sections = st.form.sections;
      document.querySelector('#v381OwnerModal [data-v381-act="ownerTab"][data-tab="schedule"]').click(); }"""); pg.wait_for_timeout(1000)
    ev(pg, """() => { const days=Array.from(document.querySelectorAll('#v381OwnerCal .v381CalDay:not([disabled])')); if(days[0]) days[0].click(); }"""); pg.wait_for_timeout(900)
    ev(pg, "() => { const f=document.getElementById('v381OwnerAddSlot'); if(f) f.click(); }"); pg.wait_for_timeout(500)
    ev(pg, "() => { window.__vib.length = 0; const s=document.getElementById('v381OwnerSave'); if(s) s.click(); }"); pg.wait_for_timeout(1200)
    sc = J(pg, "() => JSON.stringify({ note: (document.getElementById('v381OwnerNote')||{}).textContent || '', toast: (document.getElementById('ch3Toast')||{}).textContent || '', vib: window.__vib.slice() })")
    check('⑤-23 40번 시간표 저장 — 「저장되었습니다.」 알림·토스트 + 진동', sc['note'] == '저장되었습니다.' and sc['toast'] == '저장되었습니다.' and len(sc['vib']) >= 1, sc)
    check('⑤-24 예약·오너 라이브 pageerror 0', errs == [], errs[:4])
    pg.screenshot(path=os.path.join(SHOTS, 'v385_owner_tab_390.png'))
    pg.close(); ctx.close()

    # ---- 워커 v78 미배포(새 필드 미반환) — 로컬 캐시 폴백 ----
    ctx, pg, errs = fresh(390, 844, 'live')
    ev(pg, MOCK_JS_V78); ev(pg, "() => { window.__jb381Loc = { lat: 13.73, lng: 100.56 }; }")
    open_ch3(pg, 'friends')
    ev(pg, "() => { document.querySelector('#ch3Tabs5 [data-tab=\"autoreserve\"]').click(); }"); pg.wait_for_timeout(1200)
    ev(pg, "() => { document.getElementById('v381BkGoOwner').click(); }"); wait_sel(pg, '#v381OwnerPinIssue')
    ev(pg, "() => { document.getElementById('v381OwnerPinIssue').click(); }"); pg.wait_for_timeout(200)
    try: pg.wait_for_function("() => /482913/.test((document.getElementById('v381OwnerPinHint')||{}).textContent || '')", timeout=4000)
    except Exception: pass
    ev(pg, "() => { const i=document.getElementById('v381OwnerPin'); i.value='482913'; document.getElementById('v381OwnerPinGo').click(); }")
    wait_sel(pg, '#v381OBHours', 5000); pg.wait_for_timeout(200)
    ev(pg, """() => { document.getElementById('v381OBName').value='로컬캐시 샵'; document.getElementById('v381OBRegion').value='Bangkok'; document.getElementById('v381OBHours').value='매일 09:00-21:00';
      document.getElementById('v381OBMapUrl').value='https://www.google.com/maps/@13.7450,100.5340,17z'; document.getElementById('v381OBMapUrl').dispatchEvent(new Event('change',{bubbles:true}));
      document.getElementById('v381OBPromoBenefit').value='프리미엄 15% 할인'; document.getElementById('v381BlkAddText').click(); }"""); pg.wait_for_timeout(250)
    ev(pg, "() => { const ta=document.querySelector('#v381BlkEditor .v385BlkText'); ta.value='로컬 캐시에만 있는 소개 글'; document.getElementById('v381OBBasicSave').click(); }"); pg.wait_for_timeout(1300)
    sid_v78 = J(pg, "() => JSON.stringify({ sid: window.__MOCK.index[0] || '', local: Object.keys(jb385Booking.readLocalShop(window.__MOCK.index[0] || '') || {}) })")
    # 새로고침 후: 워커 v78 미배포처럼 새 필드를 뺀 가게(같은 shopId)만 서버에 있다고 가정
    pg.reload(); pg.wait_for_timeout(4200)
    ev(pg, MOCK_JS_V78)
    ev(pg, """(sid) => { const st=window.__MOCK; const now=Date.now();
      st.shops[sid] = { shopId: sid, ownerUid: 'ac_other', name: '로컬캐시 샵', category: 'massage', region: 'Bangkok', city: 'Bangkok', address: '', localAddress: '', landmark: '', lat: 13.745, lng: 100.534, mapUrl: '', description: '', photos: [], avgReplyMinutes: 0, cancelPolicy: '', noShowNotice: '', couponText: '', sections: [], status: 'active', tier: 'general', createdAt: now, updatedAt: now };
      st.index = [sid];
      const raw = st.shops[sid]; return JSON.stringify({ srvHasHours: 'hours' in raw, srvHasBlocks: 'introBlocks' in raw, srvHasPromo: 'promoBenefitText' in raw }); }""", sid_v78['sid'])
    open_ch3(pg, 'friends')
    ev(pg, "() => { document.querySelector('#ch3Tabs5 [data-tab=\"autoreserve\"]').click(); }"); pg.wait_for_timeout(1400)
    lm_v78 = J(pg, "() => JSON.stringify({ listMeta: (document.querySelector('.v385ShopMeta')||{}).textContent || '', cards: document.querySelectorAll('#v381BkShops .v385ShopCard').length })")
    ev(pg, "() => { const c=document.querySelector('#v381BkShops .v385ShopCard'); if(c) c.click(); }"); pg.wait_for_timeout(900)
    fo = J(pg, """() => { const st=window.__MOCK; const shop=st.shops[st.index[0]]||{}; return JSON.stringify({ srvHas: ('introBlocks' in shop) || ('hours' in shop),
      desc: document.getElementById('v381BkDesc') ? document.getElementById('v381BkDesc').textContent : '', blocks: document.querySelectorAll('#v381BkBlocks > *').length,
      promo: !!document.getElementById('v381BkPromoBanner'), hours: (document.getElementById('v381BkHours')||{}).textContent || '',
      listMeta: '', local: Object.keys(jb385Booking.readLocalShop(shop.shopId) || {}) }); }""")
    fo['listMeta'] = lm_v78.get('listMeta', '')
    check('⑤-25 37·38·35번 워커 v78 미배포 폴백 — 서버 가게에 새 필드가 없어도 로컬 캐시로 상세·목록에 블록·PREMIUM 배너·영업시간 표시',
          sid_v78['sid'] and (not fo['srvHas']) and '로컬 캐시에만 있는 소개 글' in fo['desc'] and fo['blocks'] == 1 and fo['promo']
          and '매일 09:00-21:00' in fo['hours'] and '매일 09:00-21:00' in fo['listMeta'] and 'hours' in fo['local'], (sid_v78, fo))
    check('⑤-26 로컬 캐시 폴백 pageerror 0', errs == [], errs[:4])
    pg.close(); ctx.close()

    # =====================================================================
    print('\n[⑦ 28번 후속 — 도착 40분 전 진동 전용 오프라인 알람]')
    # =====================================================================
    ctx, pg, errs = fresh(390, 844)
    fl0 = J(pg, """() => { const F=window.jb384Flight, A=window.jb385Flight; const now=Date.now(); const dep=now-5*3600000;
      F.configure({flightNo:'TG657', from:'ICN', to:'BKK', departAt:dep, arriveAt:dep+5.5*3600000, night:false});
      F.recordTakeoff(now-4*3600000);
      const pos=F.positionNow(now); return JSON.stringify({ defOn: A.alarmEnabled(), enabled: A.setAlarm(true) === true, eta: pos.etaAt, leftMin: Math.round((pos.etaAt-now)/60000), phase: pos.phase }); }""")
    fl1 = J(pg, """() => { const A=window.jb385Flight, F=window.jb384Flight, now=Date.now(); const pos=F.positionNow(now); window.__vib.length = 0;
      localStorage.removeItem(A.LS_DONE);
      const early = A.evaluateAlarm(pos.etaAt - 41*60000);
      const fired = A.evaluateAlarm(pos.etaAt - 39*60000);
      const again = A.evaluateAlarm(pos.etaAt - 38*60000);
      return JSON.stringify({ early, fired, again, toast: (document.getElementById('v385AlarmToast')||{}).textContent || '', toastDisp: (document.getElementById('v385AlarmToast')||{}).hidden, vib: window.__vib.slice(), done: localStorage.getItem(A.LS_DONE) }); }""")
    check('⑦-1 28번 후속 — 기본 ON · 이륙 후 41분 남음=미동작 · 39분 남음(40분 전) 진동 알람 + 「도착 시간 40분 전입니다.」 · 재울림 없음',
          fl0['defOn'] and fl0['phase'] == 'airborne' and fl1['early']['fired'] is False and fl1['early']['reason'] == 'early'
          and fl1['fired']['fired'] is True and fl1['fired']['msg'] == '도착 시간 40분 전입니다.' and fl1['again']['fired'] is False and fl1['again']['reason'] == 'already'
          and fl1['toast'] == '도착 시간 40분 전입니다.' and fl1['toastDisp'] is False and any(v == [450, 180, 450] for v in fl1['vib']), (fl0, fl1))
    fl2 = J(pg, """() => { const A=window.jb385Flight, F=window.jb384Flight, now=Date.now(); const dep=now-4*3600000;
      F.configure({flightNo:'TG657', from:'ICN', to:'BKK', departAt:dep, arriveAt:dep+5.5*3600000}); F.recordTakeoff(now-3*3600000);
      A.setAlarm(false); const pos=F.positionNow(now); window.__vib.length = 0;
      const off = A.evaluateAlarm(pos.etaAt - 39*60000);
      return JSON.stringify({ off, enabled: A.alarmEnabled(), stored: localStorage.getItem(A.LS_ON), vib: window.__vib.slice() }); }""")
    check('⑦-2 28번 후속 — 끄기 토글 OFF → 울리지 않음 · LS_ON=0', fl2['off']['fired'] is False and fl2['off']['reason'] == 'off' and fl2['enabled'] is False and fl2['stored'] == '0' and fl2['vib'] == [], fl2)
    ev(pg, "() => { window.jb384Flight.open(); }"); pg.wait_for_timeout(300)
    ev(pg, "() => { document.getElementById('v384CfgToggle').click(); }"); pg.wait_for_timeout(1300)
    fl3 = J(pg, """() => JSON.stringify({ row: !!document.getElementById('v385AlarmRow'), sw: (document.getElementById('v385AlarmSw')||{}).checked, lbl: (document.getElementById('v385AlarmLbl')||{}).textContent || '', desc: (document.getElementById('v385AlarmDesc')||{}).textContent || '' })""")
    check('⑦-3 28번 후속 — 기내 모니터 설정 안에 「도착 40분 전 진동 알람」 끄기 토글(현재 OFF 반영)',
          fl3['row'] and fl3['sw'] is False and '도착 40분 전' in fl3['lbl'] and '꺼짐' in fl3['desc'], fl3)
    ev(pg, "() => { document.getElementById('v385AlarmSw').click(); }"); pg.wait_for_timeout(300)
    fl4 = J(pg, "() => JSON.stringify({ enabled: window.jb385Flight.alarmEnabled(), stored: localStorage.getItem(window.jb385Flight.LS_ON), sw: document.getElementById('v385AlarmSw').checked })")
    check('⑦-4 28번 후속 — 모달 토글 켜기 → 기본 ON 복귀(LS_ON=1 · 체크박스 on)', fl4['enabled'] and fl4['stored'] == '1' and fl4['sw'], fl4)
    check('⑦-5 알람 pageerror 0 · 화면 자동 이동/링크 없음 (v385-flight 에 location/외부열기 없음)', errs == [] and 'location' not in F385 and 'openExternal' not in F385, errs[:3])
    pg.close(); ctx.close()

    browser.close()

# ============================================================
print('\n[v385 QA 결과] PASS %d / FAIL %d' % (PASS, FAIL))
if FAILED:
    print('FAILED:')
    for x in FAILED: print('  - ' + x)
sys.exit(0 if FAIL == 0 else 1)
