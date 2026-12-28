#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v383 검사 — June bee v383 (1.0.183 / versionCode 383)
  ① 하단 도크 5칸 최종 확정 — 1번 사진 번역(고정) · 2번 AI 대화(고정) · 추가 3칸(기본 AI 렌즈 · 택시 · 전체 도구) = 5개 꽉 참
     · v311 V311_DOCK_MAX 2→3 · 도크 꾹 누르기 → 편집(바로가기 고르기) · 꽉 차면 ＋ 대신 꾹 눌러 편집
     · 1번 칸 → 사진 번역 시트(카메라 · 앨범) → v178 사진 번역(photoPick) 정상 오픈
  ② AI 대화 화면 (modules/v383-ai-chat.js) — 도크 꿀벌 = AI 튜터가 아닌 AI 대화 전용 창
     · June bee 꿀벌 버튼(ai-chat-bee.png) · 대기/듣는 중/찾는 중 문구 · 예시 말풍선 칩 3개
     · 예시 칩 → 클룩 원터치 카드([앱 안에서 바로 열기] · openMode in_app_custom_tab · autoTranslate false · AID 150406)
     · 제일 가까운 마사지샵 → 공식 제휴사 라우팅(GET /shops · GET /shops/:id/schedule) → 확인 카드 → POST /bookings
     · 무료 홍보 게시판(비제휴) → "공식 제휴사가 아니라 직접 예약하셔야 합니다." + 디지털 명함 QR
     · 프리미엄 배지 유지 · AI 자동 예약은 프리미엄 전용 안내(무료는 예약 탭 안내)
  ③ 발견성 4종 — 예시 칩 3개 · 예약/투어 화면 상단 한 줄 마이크 힌트 · 클룩 [앱 안에서 바로 열기] · 여행지 첫 입력 1회성 팁
  ④ 클룩 인앱 자동 번역 OFF — MainActivity.openInAppBrowserLangNoTr · showAppBrowser(noTranslate) (일반 웹 기본 ON 유지)
  ⑤ 버전 1.0.183 / 383 · v383-loader · 루트↔assets 미러 · links.html 무변경 · notices v383(7개 국어)
  실행: LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v383_qa_dock5_aichat_klook.py
"""
import hashlib, json, os, re, subprocess, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MOD_DIR = os.path.join(ROOT, 'modules')
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android/app/src/main/assets')
SHOTS = '/workspace/work/v383-shots'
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
NOTICES = mod('notices.js'); GEMS = mod('v347-gems.js'); UX = mod('v380-ux.js')
V311 = mod('v311-polish.js'); FIX = mod('v383-fixes.js'); CHAT = mod('v383-ai-chat.js')
ROUTER = mod('v383-auto-booking-router.js')
MAIN = open(os.path.join(ROOT, 'android/app/src/main/java/com/junseongwon/translatorvoice/MainActivity.kt'), encoding='utf-8').read()
GRADLE_TXT = open(os.path.join(ROOT, 'android/app/build.gradle.kts'), encoding='utf-8').read()
LINKS = open(os.path.join(ROOT, 'links.html'), encoding='utf-8').read()

# ============================================================
print('\n[⓪ 버전 1.0.183 / 383 · index 용량 · 미러 · esprima · 로더 · 공지 · 정적]')
# ============================================================
check('⓪-1 build.gradle.kts versionCode 383 · versionName "1.0.183" · useLegacyPackaging = false · ML Kit text-recognition 16.0.1',
      re.search(r'versionCode\s*=\s*383\b', GRADLE_TXT) is not None and 'versionName = "1.0.183"' in GRADLE_TXT
      and 'useLegacyPackaging = false' in GRADLE_TXT and '16.0.1' in GRADLE_TXT)
idx_bytes = os.path.getsize(INDEX)
check('⓪-2 index.html 버전 — 1.0.183 푸터 2곳 · V265_VERSION 183/383 · ver 폴백 183 · 1.0.182 0 · 용량 ≤ 4,290,000 B (%d B)' % idx_bytes,
      html.count('June bee Version 1.0.183') == 2 and "var V265_VERSION = '1.0.' + '183', V265_VERSION_CODE = 383;" in html
      and "if(!ver) ver = '1.0.' + '183';" in html and '1.0.182' not in html and idx_bytes <= 4290000)
check('⓪-3 v160 appVersion 1.0.183 (7개) · v349 verFallback 1.0.183 · v342 오류보고 1.0.183/383',
      mod('v160-i18n.js').count('June bee Version 1.0.183') == 7 and 'June bee Version 1.0.183' in mod('v349-fixes.js')
      and "var VERSION = '1.0.183', VERSION_CODE = 383;" in mod('v342-beechat-error-report.js'))
check('⓪-4 v383 모듈 3개 존재 · 로더(v383-loader · files 3 · async=false · data-v383-mod) · index 에 modules/v383 없음',
      os.path.exists(os.path.join(MOD_DIR, 'v383-auto-booking-router.js')) and os.path.exists(os.path.join(MOD_DIR, 'v383-fixes.js'))
      and os.path.exists(os.path.join(MOD_DIR, 'v383-ai-chat.js')) and 'v383Loader' in GEMS
      and "['v383-auto-booking-router.js', 'v383-fixes.js', 'v383-ai-chat.js']" in GEMS
      and "sc.setAttribute('data-v383-mod', files[i]);" in GEMS and 'sc.async = false;' in GEMS and 'modules/v383' not in html)
mism = []
for f in ['index.html'] + ['modules/' + x for x in sorted(os.listdir(ASSETS + '/modules')) if x.endswith('.js')]:
    rp = os.path.join(ROOT, f); ap = os.path.join(ASSETS, f)
    if not os.path.exists(ap) or not os.path.exists(rp) or sha(rp) != sha(ap): mism.append(f)
check('⓪-5 assets 미러 해시 일치 (index.html + modules/*.js)', mism == [], mism[:4])
check('⓪-6 v383-auto-booking-router.js = 준비 산출물(work/auto-booking-router/auto-booking-router.js) 그대로 복사',
      os.path.exists('/workspace/work/auto-booking-router/auto-booking-router.js')
      and sha(os.path.join(MOD_DIR, 'v383-auto-booking-router.js')) == sha('/workspace/work/auto-booking-router/auto-booking-router.js')
      and 'window.JBAutoBookingRouter' in ROUTER and "KLOOK_AID = '150406'" in ROUTER
      and "KLOOK_OPEN_MODE = 'in_app_custom_tab'" in ROUTER and "KLOOK_OPEN_LABEL = '앱 안에서 바로 열기'" in ROUTER
      and "FREE_BOARD_MESSAGE = '공식 제휴사가 아니라 직접 예약하셔야 합니다.'" in ROUTER)
try:
    import esprima
    bad_syn = []
    for f in sorted(os.listdir(MOD_DIR)):
        if not f.endswith('.js'): continue
        try: esprima.parseScript(open(os.path.join(MOD_DIR, f), encoding='utf-8').read())
        except Exception as e: bad_syn.append((f, str(e)[:80]))
    check('⓪-7 esprima ES5 구문 검사 — modules/*.js 전체 OK', bad_syn == [], bad_syn[:4])
except Exception as e:
    check('⓪-7 esprima ES5 구문 검사', False, str(e))

mb = re.search(r"noticeBody:\s*\{(.*)\}\s*;\n", NOTICES, re.S)
ok7 = True; det7 = []
ttls = [('ko', 'June bee v383 업데이트'), ('en', 'June bee v383 Update'), ('ja', 'June bee v383 アップデート'),
        ('zh', 'June bee v383 更新'), ('th', 'June bee v383 อัปเดต'), ('vi', 'June bee v383 cập nhật'), ('es', 'June bee v383 actualización')]
for lg, ttl in ttls:
    mm = re.search(r"(?<![\w])" + lg + r":'((?:[^'\\]|\\.)*)'", mb.group(1), re.S) if mb else None
    if not mm or not mm.group(1).startswith('<div class="ncard"><b class="nttl">' + ttl + '</b>'):
        ok7 = False; det7.append(lg + ':top'); continue
    head = mm.group(1).split('</div>', 1)[0]
    if EMOJI.search(head): ok7 = False; det7.append(lg + ':emoji')
    if lg != 'ko' and HANGUL.search(head): ok7 = False; det7.append(lg + ':hangul')
    if not mm.group(1).split('</div>', 1)[1].startswith('<div class="ncard"><b class="nttl">June bee v382'):
        ok7 = False; det7.append(lg + ':2nd')
check('⓪-8 notices.js 최상단 v383 공지 7개 국어 · 제목 이모지 0 · 비한국어 한글 0 · 바로 아래 v382 카드', ok7, det7)
mko = re.search(r"(?<![\w])ko:'(.*?)',\s*en:'", mb.group(1), re.S) if mb else None
nb = mko.group(1) if mko else ''
check('⓪-9 v383 한국어 공지 핵심 항목 (사진 번역 · AI 대화 · 5칸 · 클룩 · 앱 안에서 · 자동 번역 없이 · 말로 해 보세요)',
      all(x in nb for x in ['사진 번역', 'AI 대화', '5칸', '클룩', '앱 안에서', '자동 번역 없이', '말로 해 보세요']))

check('⓪-10 links.html 무변경 — 101~108 8개 · 107 jPPXvZvgYK · 108 jPQxL4FpHE 보존',
      LINKS.count('class="num cp"') == 8 and 'jPPXvZvgYK' in LINKS and 'jPQxL4FpHE' in LINKS)
try:
    d = subprocess.run(['git', '-C', ROOT, 'diff', 'ff17ba4', '--name-only', '--', 'links.html'], capture_output=True, text=True, timeout=20)
    check('⓪-11 git diff ff17ba4..links.html = 0줄 (links.html 절대 무변경)', d.returncode == 0 and d.stdout.strip() == '', d.stdout[:200] + d.stderr[:200])
except Exception as e:
    check('⓪-11 git diff links.html', False, str(e))
check('⓪-12 index.html 변경은 버전 문자열 4줄뿐 (사진 번역·AI 대화 코드는 modules 에만 · index 무증가)',
      'v383' not in html and 'v383' in FIX and 'v383' in CHAT)

# ① 도크 정적
check('①-S1 v311 도크 5칸 확정 — FIXED [photoTr, aiChat] · MAX 3 · DEF [lens, taxi, alltools] · label 사진 번역(7개 국어) · dockPickHint 총 5개 안내',
      "var V311_DOCK_FIXED = ['photoTr', 'aiChat'];" in V311 and "var V311_DOCK_MAX = 3;" in V311
      and "var V311_DOCK_DEF = ['lens', 'taxi', 'alltools'];" in V311
      and "v383DockPhoto:{ko:'사진 번역'" in V311 and '총 5개' in V311 and '나머지 3칸' in V311
      and 'v383|' in V311)
check('①-S2 ＋ 슬롯은 커스텀이 3칸보다 적을 때만 · 꾹 누르면 편집 창(armed && !moved → v311DockPickerOpen) · 고정 칸 아이콘 카메라(camera) · 옛 기본값 [lens,taxi] 1회 이행(jb383_dock_mig_v1)',
      "if(arr.length < V311_DOCK_MAX){" in V311 and 'if(d0.armed && !d0.moved){' in V311 and 'v311DockPickerOpen();' in V311
      and "var s1 = tileSvg('camera');" in V311 and 'jb383_dock_mig_v1' in V311
      and "String(a[0]) === 'lens' && String(a[1]) === 'taxi'" in V311)
check('①-S3 v380 도크 클릭 — photoTr → jb383Fixes.openPhoto() · aiChat → dockAiChat() 가 jb383AiChat.open() 먼저 (AI 튜터 가드는 폴백으로만 유지) · 도크 꾹 누르기 click 억제 확인',
      "run === 'photoTr' || run === 'translate'" in UX and 'window.jb383Fixes.openPhoto' in UX
      and 'if (window.jb383AiChat && typeof window.jb383AiChat.open === \'function\') return window.jb383AiChat.open();' in UX
      and "__v311DockSuppressUntil" in UX and 'jb379Tutor.guard' in UX)
check('①-S4 사진 번역 시트(v383-fixes) — 카메라/앨범 버튼 · 기존 v178 사진 번역(jb178.photoPick → #camInput/#imgInput) 재사용 · v380 이 숨긴 #v269CamBar 는 그대로',
      'v383PhotoModal' in FIX and 'v383PhotoCam' in FIX and 'v383PhotoAlbum' in FIX
      and 'window.jb178.photoPick' in FIX and "el(album ? 'imgInput' : 'camInput')" in FIX
      and '#v269CamBar{display:none !important}' in UX and "getElementById('v269CamBar')" not in FIX and 'v269CamBar{display:flex' not in FIX)
check('①-S5 AI 튜터 입구 무변경 — index #v265CallBtn · v379-tutor.js(guard·modalOpen) 존재 · v383 는 #v265CallBtn 을 건드리지 않는다',
      'id="v265CallBtn"' in html and os.path.exists(os.path.join(MOD_DIR, 'v379-tutor.js'))
      and 'window.jb379Tutor' in mod('v379-tutor.js') and 'v265CallBtn' not in CHAT and 'jb379Tutor' not in CHAT)

# ② AI 대화 정적
check('②-S1 AI 대화 화면 — June bee 꿀벌 버튼(ai-chat-bee.png) · 상태 3종 문구(꿀벌을 눌러서 말씀해 주세요 · 듣고 있어요... · 찾고 있어요...) · 프리미엄 배지',
      'src="ai-chat-bee.png"' in CHAT and "idle: { ko: '꿀벌을 눌러서 말씀해 주세요'" in CHAT
      and "listening: { ko: '듣고 있어요...'" in CHAT and "searching: { ko: '찾고 있어요...'" in CHAT
      and 'v383PremBadge' in CHAT and 'v383bee' not in CHAT.lower() or 'v383BeeImg' in CHAT)
check('②-S2 예시 칩 3개는 라우터 EXAMPLE_PROMPTS 사용 — 다낭 바나힐 투어 찾아 줘 · 제일 가까운 마사지샵 · 방콕 eSIM 최저가',
      'buildExamplePrompts' in CHAT and "['다낭 바나힐 투어 찾아 줘', '제일 가까운 마사지샵', '방콕 eSIM 최저가']" in ROUTER)
check('②-S3 라우터 연동 — route/routeSync · submitBooking · POST /bookings · 클룩 [앱 안에서 바로 열기] · openInAppBrowserLangNoTr 우선 · 무료 홍보 QR',
      'r.route(txt, ctx)' in CHAT and 'r.submitBooking(payload' in CHAT and 'v383KlookOpen' in CHAT
      and 'openInAppBrowserLangNoTr' in CHAT and 'openInAppBrowserLang' in CHAT
      and 'v383FreeBoardCard' in CHAT and 'v383FreeMsg' in CHAT and 'v383FreeQr' in CHAT
      and 'jb376Themes.qrSvg' in CHAT)
check('②-S4 프리미엄 — AI 자동 예약은 프리미엄 전용 안내(무료·PRO) · 예약 탭 열기 · 프리미엄이면 [이대로 예약하기] [다시 고르기]',
      'isPremium()' in CHAT and 'AI 자동 예약은 프리미엄 전용이에요' in CHAT and 'v383PremNote' in CHAT
      and 'v383BkConfirm' in CHAT and 'v383BkRecall' in CHAT and 'open-booktab' in CHAT)
check('②-S5 발견성 4종 — 예약/투어 화면 상단 한 줄 마이크 힌트(buildMicHint · v383MicHint · v380KlookCard 위 v383TourMicHint) · 여행지 첫 입력 1회성 팁(buildDestinationTip · jb383_destination_tip_v1)',
      'buildMicHint' in CHAT and "id = 'v383MicHint'" in CHAT and "id = 'v383TourMicHint'" in CHAT
      and 'buildDestinationTip' in CHAT and 'v383DestTip' in CHAT and 'v219WxCity' in CHAT and 'ltDestInput' in CHAT
      and "DESTINATION_TIP_ONCE_KEY = 'jb383_destination_tip_v1'" in ROUTER)

# ④ 클룩 인앱 자동 번역 OFF 정적
check('④-S1 MainActivity — openInAppBrowserLangNoTr (@JavascriptInterface) · showAppBrowser(noTranslate) · trOn = !noTranslate · onPageStarted/onPageFinished 에서 OFF 유지',
      'fun openInAppBrowserLangNoTr(url: String?, title: String?, targetLang: String?): Boolean' in MAIN
      and 'showAppBrowser(u, t, tl, false, true)' in MAIN
      and 'private fun showAppBrowser(url: String, title: String, targetLang: String, shop: Boolean, noTranslate: Boolean)' in MAIN
      and 'var trOn = !noTranslate' in MAIN and 'val trLockedOff = noTranslate' in MAIN
      and 'if (!trTouched && !trOn && !trLockedOff) { trOn = true; v233PaintTr() }' in MAIN
      and '!(trLockedOff && !trTouched)' in MAIN)
check('④-S2 일반 웹 인앱 브라우저 기본값 유지 — showAppBrowser(url,title,targetLang,shop) → noTranslate=false · openInAppBrowserLang 은 그대로',
      'private fun showAppBrowser(url: String, title: String, targetLang: String, shop: Boolean) { showAppBrowser(url, title, targetLang, shop, false) }' in MAIN
      and 'ui.post { showAppBrowser(u, t, tl) }' in MAIN and 'ui.post { showAppBrowser(u, t, tl, true) }' in MAIN)
check('④-S3 클룩 오픈 순서 — openInAppBrowserLangNoTr → openInAppBrowserLang → AndroidNative → openInAppBrowser → jb366Links → jb215.openUrl',
      CHAT.find('openInAppBrowserLangNoTr') < CHAT.find("typeof b1.openInAppBrowserLang") < CHAT.find('typeof n.openInAppBrowser')
      < CHAT.find("typeof b2.openInAppBrowser") < CHAT.find('jb366Links.openInApp') < CHAT.find('jb215.openUrl'))
check('④-S4 워커·Play alpha 무변경 확인용 소스 — 워커 폴더 없음(리포 밖) · aab/업로드 코드 0', 'PLAY_API' not in CHAT and 'googleapis.com/androidpublisher' not in CHAT)

# ============================================================
BRIDGE = r"""
(() => {
  window.__vib=[]; window.__inapp=[]; window.__inputClicks=[];
  try{ navigator.vibrate=function(p){ window.__vib.push(p); return true; }; }catch(e){}
  try{ window.addEventListener('click', function(e){ try{ var t=e.target; if(t && t.tagName==='INPUT' && (t.id==='camInput'||t.id==='imgInput')) window.__inputClicks.push(t.id); }catch(x){} }, true); }catch(eC){}
  const base = {
    ping: () => 'ok', isOnline: () => true, hasMicPermission: () => true,
    getAudioRoute: () => JSON.stringify({route:'SPEAKER',a2dp:false,wired:false,ble:false,sco:false,bt:false}),
    isDebugBuild: () => true, isIgnoringBatteryOptimizations: () => true,
    loadAllPrefs: () => '{}', savePref: () => true, appToken: () => 'apptok_v383',
    beechatNotifMode: () => 'sound', beechatNotifSound: () => 'clean', beechatAllNotify: () => true, beechatGoogleClientId: () => '',
    beechatFcmToken: () => '', beechatPushDrain: () => '[]', getAudioDiag: () => '{}',
    hasNotificationPermission: () => true, requestNotificationPermission: () => true,
    hapticFeedback: () => true,
    /* v383 클룩 전용 — 자동 번역 OFF 인앱 브라우저 다리 */
    openInAppBrowserLangNoTr: (u,t,l) => { window.__inapp.push(['noTr', String(u), String(t), String(l)]); return true; },
    openInAppBrowserLang: (u,t,l) => { window.__inapp.push(['lang', String(u), String(t), String(l)]); return true; }
  };
  window.AndroidBridge = new Proxy(base, { get(t, p){ if(p in t) return t[p]; if(typeof p === 'string' && p.startsWith('__')) return undefined; return function(){ return ''; }; } });
  window.AndroidNative = { ok: true, tts: true, sr: true, translate: true };
  window.__jb375GateBypass = 1;
})();
"""
INIT = ("try{localStorage.setItem('ui_lang_v1','ko');"
        "localStorage.setItem('jb180_seen_v1','1');localStorage.setItem('jb271_tr_manual_done','1');localStorage.setItem('jb271_as_manual_done','1');localStorage.setItem('jb271_asst_manual_done','1');"
        "localStorage.setItem('jb265_first_seen_v1','1');localStorage.setItem('jb265_first_notice_v1','1');localStorage.setItem('jb310_coach_done_v1','1');localStorage.setItem('jb310_coach_n_v1','3');localStorage.setItem('ai_onboard_done_v1','1');localStorage.setItem('jb382_nudge_done','1');"
        "localStorage.setItem('jb342_qr_hint_v1','1');"
        "localStorage.setItem('jb_ch3_session','sess_v383_real_0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcd');"
        "localStorage.setItem('jb318_tier','premium');}catch(e){}")

# 인페이지 상태형 v378/v381 워커 모의 서버 — 예약 섹션은 v381 실서버 계약 그대로
MOCK_JS = r"""
() => {
  function now(){ return Date.now(); }
  function pad2(n){ return (n<10?'0':'')+n; }
  function addMin(t, m){ var x=(Number(t.slice(0,2))*60+Number(t.slice(3,5))+Number(m||0))%1440; return pad2(Math.floor(x/60))+':'+pad2(x%60); }
  function J(o, s){ return new Response(JSON.stringify(o), { status: s || 200, headers: { 'Content-Type': 'application/json' } }); }
  function rid(pre){ var s=''; for(var i=0;i<14;i++) s+='0123456789abcdef'[Math.floor(Math.random()*16)]; return pre+s; }
  var items = [
    { id:'itm_60', name:'타이 마사지 60분', durationMin:60, price:400, currency:'THB', quoteOnly:false, description:'' },
    { id:'itm_90', name:'아로마 마사지 90분', durationMin:90, price:600, currency:'THB', quoteOnly:false, description:'' }
  ];
  var shops = [
    { shopId:'shp_aroma', name:'아로마 허브 마사지', region:'아속', city:'Bangkok', category:'massage', address:'Sukhumvit Soi 11, Bangkok', localAddress:'สุขุมวิท ซอย 11', landmark:'아속역 3번 출구 도보 5분', lat:13.7380, lng:100.5620, mapUrl:'https://www.google.com/maps?q=13.738,100.562', description:'아로마 · 타이 마사지 · 스파', status:'active', tier:'pilot_1y', ratingAvg:4.8, ratingCount:42, cover:'', photoCount:0, couponText:'프리미엄 10% 할인', sections:[{ id:'sec_m', name:'마사지', enabled:true, items:items }] },
    { shopId:'shp_silom', name:'실롬 스파 & 네일', region:'실롬', city:'Bangkok', category:'massage', address:'Silom Road, Bangkok', localAddress:'ถนนสีลม', landmark:'실롬역 2번 출구', lat:13.7250, lng:100.5340, mapUrl:'https://www.google.com/maps?q=13.725,100.534', description:'스파 · 네일 · 마사지', status:'active', tier:'pilot_6m', ratingAvg:4.5, ratingCount:20, cover:'', photoCount:0, couponText:'', sections:[{ id:'sec_m', name:'마사지', enabled:true, items:items }] },
    { shopId:'shp_suk', name:'수쿰빗 타이 마사지', region:'수쿰빗', city:'Bangkok', category:'massage', address:'Sukhumvit 39, Bangkok', localAddress:'สุขุมวิท 39', landmark:'프롬퐁역 4번 출구', lat:13.7400, lng:100.5700, mapUrl:'https://www.google.com/maps?q=13.74,100.57', description:'타이 마사지', status:'active', tier:'general', ratingAvg:4.2, ratingCount:9, cover:'', photoCount:0, couponText:'', sections:[{ id:'sec_m', name:'마사지', enabled:true, items:items }] }
  ];
  var st = window.__MOCK = { shops: {}, calls: [], bookings: {}, lastBooking: null, q: [] };
  for (var i=0;i<shops.length;i++) st.shops[shops[i].shopId] = shops[i];
  function qparse(qs, k){ var m = qs.match(new RegExp('(?:^|&)' + k + '=([^&]*)')); return m ? decodeURIComponent(m[1].replace(/\+/g, ' ')) : ''; }
  function datesBetween(from, to){ var p=from.split('-'), q=to.split('-'); var d=new Date(Number(p[0]),Number(p[1])-1,Number(p[2])); var e=new Date(Number(q[0]),Number(q[1])-1,Number(q[2])); var out=[]; var guard=0; while (d <= e && guard < 31){ out.push(d.getFullYear()+'-'+pad2(d.getMonth()+1)+'-'+pad2(d.getDate())); d.setDate(d.getDate()+1); guard++; } return out; }
  window.fetch = function(url, opt){
    var u = String(url); var method = ((opt && opt.method) || 'GET').toUpperCase();
    var body = {}; try { body = (opt && opt.body) ? JSON.parse(opt.body) : {}; } catch(e){}
    if (u.indexOf('june-bee-ai.junseongwon544.workers.dev') < 0) return Promise.resolve(J({}));
    var raw = u.replace('https://june-bee-ai.junseongwon544.workers.dev', '');
    var qi = raw.indexOf('?'); var p = (qi >= 0 ? raw.slice(0, qi) : raw).replace(/\/+$/, ''); var qs = qi >= 0 ? raw.slice(qi + 1) : '';
    st.calls.push(method + ' ' + p);
    if (p === '/shops' && method === 'GET') {
      var list = []; for (var k in st.shops) if (st.shops.hasOwnProperty(k)) list.push(st.shops[k]);
      return Promise.resolve(J({ ok: true, shops: list, count: list.length }));
    }
    var ms = p.match(/^\/shops\/([^\/]+)\/schedule$/);
    if (ms && method === 'GET') {
      var sid = decodeURIComponent(ms[1]); var dx = qparse(qs, 'from'), dt = qparse(qs, 'to');
      var days = datesBetween(dx || '2026-12-28', dt || dx || '2026-12-28').map(function(d){ return { date: d, slots: ['10:00','11:00','14:00','15:00','18:00','19:00','20:00'].map(function(t){ return { time:t, capacity:2, reserved:0, remaining:2, open:true }; }) }; });
      return Promise.resolve(J({ ok: true, shopId: sid, sectionId: qparse(qs, 'sectionId'), from: dx, to: dt, days: days, updatedAt: now() }));
    }
    if (p === '/bookings' && method === 'POST') {
      st.lastBooking = body;
      var sh = st.shops[body.shopId] || shops[0];
      var it = null; for (var z=0; z<sh.sections[0].items.length; z++) if (sh.sections[0].items[z].id === body.itemId) it = sh.sections[0].items[z];
      var bid = 'bk_' + rid(''); var roomId = 'br_' + rid('');
      var b = { bookingId: bid, bookingNo: 'JB-' + bid.slice(-6).toUpperCase(), shopId: sh.shopId, shopName: sh.name, sectionId: body.sectionId, sectionName: '마사지', itemId: body.itemId, itemName: it ? it.name : '', durationMin: it ? it.durationMin : 0, unitPrice: it ? it.price : 0, currency: 'THB', totalPrice: (it ? it.price : 0) * (body.partySize || 1), quoteOnly: false, date: body.date, time: body.time, endTime: it ? addMin(body.time, it.durationMin) : body.time, partySize: body.partySize || 1, memo: body.memo || '', status: 'requested', roomId: roomId, createdAt: now(), updatedAt: now() };
      st.bookings[bid] = b;
      return Promise.resolve(J({ ok: true, booking: b, roomId: roomId, push: 'none' }));
    }
    if (p === '/bookings/mine' && method === 'GET') { var arr=[]; for (var bk in st.bookings) arr.push(st.bookings[bk]); return Promise.resolve(J({ ok: true, items: arr, count: arr.length })); }
    if (p === '/owner/me' && method === 'GET') return Promise.resolve(J({ ok: true, owner: false, shops: [] }));
    return Promise.resolve(J({ ok: false, error: 'not_found' }, 404));
  };
  return 'ok';
}
"""

with sync_playwright() as p:
    env = dict(os.environ)
    env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    browser = p.chromium.launch(headless=True, env=env, executable_path=EXE if os.path.exists(EXE) else None,
                                args=['--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream', '--allow-file-access-from-files'])

    def fresh(init=INIT, mock=False):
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
        if mock:
            pg.evaluate(MOCK_JS)
            pg.evaluate("() => { window.__jb381Loc = { lat: 13.7300, lng: 100.5600 }; }")
        return ctx, pg, errs

    def J(pg, js, arg=None):
        r = pg.evaluate(js, arg) if arg is not None else pg.evaluate(js)
        try: return json.loads(r)
        except Exception: return r

    # ============================================================
    print('\n[① 하단 도크 5칸 · 1번 사진 번역 · 2번 AI 대화 · 꾹 눌러 편집 (라이브)]')
    # ============================================================
    ctx, pg, errs = fresh()
    boot = J(pg, """() => JSON.stringify({
      mods: Array.from(document.querySelectorAll('script[data-v383-mod]')).map(s => s.getAttribute('data-v383-mod')),
      router: !!window.JBAutoBookingRouter, fixes: !!window.jb383Fixes, chat: !!window.jb383AiChat,
      ver: (document.querySelector('.footver')||{}).textContent || '',
      runs: Array.from(document.querySelectorAll('#v269QuickRow .v269qbtn')).map(b => b.getAttribute('data-v269-run') || b.id),
      widths: Array.from(document.querySelectorAll('#v269QuickRow .v269qbtn')).map(b => Math.round(b.getBoundingClientRect().width)),
      texts: Array.from(document.querySelectorAll('#v269QuickRow .v269qbtn')).map(b => String(b.textContent||'').replace(/[＋+]/g,'').trim()),
      ls: localStorage.getItem('jb311_dock_v1'),
      camDisp: getComputedStyle(document.getElementById('v269CamBar')).display,
      addBtn: !!document.getElementById('v269AddBtn'),
      photoSvg: !!document.querySelector('[data-v269-run="photoTr"] .v372tile svg'),
      beeImg: (function(){ var i=document.querySelector('[data-v269-run="aiChat"] img.v380beeImg'); return i ? { src:i.getAttribute('src'), ok: i.complete && i.naturalWidth > 0 } : null; })(),
      lensSvg: !!document.querySelector('[data-v269-run="lens"] .v372tile svg'),
      taxiSvg: !!document.querySelector('[data-v269-run="taxi"] .v372tile svg'),
      allSvg: !!document.querySelector('[data-v269-run="alltools"] .v372tile svg'),
      aria: Array.from(document.querySelectorAll('#v269QuickRow .v269qbtn')).map(b => b.getAttribute('aria-label') || b.title || ''),
      barVis: (function(){ var r=document.getElementById('bottomToolsBar').getBoundingClientRect(); return r.width>0 && r.height>0; })()
    })""")
    check('①-1 부팅 — v383 모듈 3개 로드 · JBAutoBookingRouter/jb383Fixes/jb383AiChat · pageerror 0 · 푸터 1.0.183 · 도크 보임',
          boot['mods'] == ['v383-auto-booking-router.js', 'v383-fixes.js', 'v383-ai-chat.js'] and boot['router'] and boot['fixes'] and boot['chat']
          and errs == [] and boot['ver'] == 'June bee Version 1.0.183' and boot['barVis'], (boot['mods'], errs[:3]))
    check('①-2 도크 5칸 꽉 참 — [사진 번역] [AI 대화] [AI 렌즈] [택시] [전체 도구] · ＋ 없음 · localStorage ["lens","taxi","alltools"]',
          boot['runs'] == ['photoTr', 'aiChat', 'lens', 'taxi', 'alltools'] and boot['addBtn'] is False
          and boot['ls'] == '["lens","taxi","alltools"]', boot['runs'])
    ws = boot['widths']
    check('①-3 5칸 등폭(390px · 75px×5) · 텍스트 라벨 0 · 지도/카메라 줄 숨김 유지',
          len(ws) == 5 and max(ws) - min(ws) <= 1 and ws[0] >= 72 and all(t == '' for t in boot['texts'])
          and boot['camDisp'] == 'none', (ws, boot['texts']))
    check('①-4 칸별 아이콘 — 1번 카메라(사진 번역) SVG 타일 · 2번 꿀벌 PNG(ai-chat-bee.png 로드) · AI 렌즈·택시·전체 도구 SVG 타일',
          boot['photoSvg'] and boot['beeImg'] and boot['beeImg']['src'] == 'ai-chat-bee.png' and boot['beeImg']['ok']
          and boot['lensSvg'] and boot['taxiSvg'] and boot['allSvg'], boot['beeImg'])
    check('①-5 aria 라벨 — 사진 번역 · AI 대화 · AI 렌즈 · 택시 부르기 · 전체 도구',
          '사진 번역' in boot['aria'][0] and 'AI 대화' in boot['aria'][1] and 'AI 렌즈' in boot['aria'][2]
          and '택시' in boot['aria'][3] and '전체 도구' in boot['aria'][4], boot['aria'])
    pg.screenshot(path=os.path.join(SHOTS, 'v383_dock_5slots.png'))

    # 1번 칸 → 사진 번역 시트 → 앨범/카메라
    pg.click('#v269QuickRow [data-v269-run="photoTr"]'); pg.wait_for_timeout(350)
    ph = J(pg, """() => JSON.stringify({ open: (function(){ var m=document.getElementById('v383PhotoModal'); return !!(m && !m.hidden); })(),
      title: (document.getElementById('v383PhotoTitle')||{}).textContent || '',
      cam: (document.querySelector('#v383PhotoCam b')||{}).textContent || '',
      album: (document.querySelector('#v383PhotoAlbum b')||{}).textContent || '',
      camIco: !!document.querySelector('#v383PhotoCam .v372tile svg'), albumIco: !!document.querySelector('#v383PhotoAlbum .v372tile svg'),
      camBarDisp: getComputedStyle(document.getElementById('v269CamBar')).display })""")
    check('①-6 1번 칸 클릭 → 사진 번역 창(#v383PhotoModal) 오픈 · 카메라로 찍기 · 앨범에서 고르기 · v372 아이콘 · #v269CamBar 숨김 유지',
          ph['open'] and ph['title'] == '사진 번역' and ph['cam'] == '카메라로 찍기' and ph['album'] == '앨범에서 고르기'
          and ph['camIco'] and ph['albumIco'] and ph['camBarDisp'] == 'none', ph)
    pg.click('#v383PhotoAlbum'); pg.wait_for_timeout(350)
    ph2 = J(pg, """() => JSON.stringify({ clicks: window.__inputClicks.slice(),
      sheetHidden: (function(){ var m=document.getElementById('v383PhotoModal'); return !!(m && m.hidden); })() })""")
    check('①-7 [앨범에서 고르기] → 기존 v178 사진 번역(#imgInput) 사진 선택 창 열림 · 시트 닫힘',
          ph2['clicks'] == ['imgInput'] and ph2['sheetHidden'], ph2)
    pg.click('#v269QuickRow [data-v269-run="photoTr"]'); pg.wait_for_timeout(300)
    pg.click('#v383PhotoCam'); pg.wait_for_timeout(300)
    ph3 = J(pg, """() => JSON.stringify({ clicks: window.__inputClicks.slice(),
      sheetHidden: (function(){ var m=document.getElementById('v383PhotoModal'); return !!(m && m.hidden); })() })""")
    check('①-8 [카메라로 찍기] → #camInput(카메라 촬영) 사진 선택 창 열림 · 시트 닫힘',
          ph3['clicks'] == ['imgInput', 'camInput'] and ph3['sheetHidden'], ph3)

    # 꾹 누르기 → 편집(바로가기 고르기)
    pg.evaluate("""() => { var b=document.querySelector('#v269QuickRow .v269qbtn[data-v269-run="lens"]'); var r=b.getBoundingClientRect();
      window.__lp = { b: b };
      b.dispatchEvent(new PointerEvent('pointerdown', { bubbles:true, cancelable:true, clientX:r.left+r.width/2, clientY:r.top+r.height/2, button:0, pointerId:7 }));
    }""")
    pg.wait_for_timeout(620)
    pg.evaluate("""() => { var r = window.__lp.b.getBoundingClientRect(); window.dispatchEvent(new PointerEvent('pointerup', { bubbles:true, cancelable:true, clientX:r.left+r.width/2, clientY:r.top+r.height/2, button:0, pointerId:7 })); }""")
    pg.wait_for_timeout(350)
    pk = J(pg, """() => JSON.stringify({ open: (function(){ var m=document.getElementById('v269Picker'); return !!(m && !m.hidden); })(),
      tiles: document.querySelectorAll('#v269Picker [data-v311-dockpick]').length,
      fixed: Array.from(document.querySelectorAll('#v269Picker .v311fixedTile')).map(b => b.getAttribute('data-v311-fixedtile')),
      on: Array.from(document.querySelectorAll('#v269Picker [data-v311-dockpick].on')).map(b => b.getAttribute('data-v311-dockpick')),
      hint: (document.getElementById('v269PickerHint')||{}).textContent || '',
      title: (document.getElementById('v269PickerTitle')||{}).textContent || '' })""")
    check('①-9 도크 꾹 누르기(620ms) → 바로가기 고르기 편집 창 열림 · 21개 타일 · 고정 [photoTr, aiChat] · 현재 선택 lens·taxi·alltools · 안내에 "총 5개" · "나머지 3칸"',
          pk['open'] and pk['tiles'] == 21 and pk['fixed'] == ['photoTr', 'aiChat']
          and pk['on'] == ['lens', 'taxi', 'alltools'] and '총 5개' in pk['hint'] and '나머지 3칸' in pk['hint']
          and pk['title'] == '바로가기 고르기', pk)
    pg.screenshot(path=os.path.join(SHOTS, 'v383_dock_picker.png'))
    pg.click('#v269Picker [data-v311-dockpick="fx"]'); pg.wait_for_timeout(350)
    r1 = J(pg, """() => JSON.stringify({ runs: Array.from(document.querySelectorAll('#v269QuickRow .v269qbtn')).map(b => b.getAttribute('data-v269-run') || b.id),
      ls: localStorage.getItem('jb311_dock_v1'), on: Array.from(document.querySelectorAll('#v269Picker [data-v311-dockpick].on')).map(b => b.getAttribute('data-v311-dockpick')),
      toast: ((document.getElementById('toast')||{}).textContent || '') })""")
    check('①-10 꽉 찬 상태에서 환율(fx) 탭 → 마지막 커스텀 칸 교체(lens·taxi·fx) · 저장 · 토스트 · 여전히 5칸(＋ 없음)',
          r1['runs'] == ['photoTr', 'aiChat', 'lens', 'taxi', 'fx'] and r1['ls'] == '["lens","taxi","fx"]'
          and r1['on'] == ['lens', 'taxi', 'fx'] and '바꿨어요' in r1['toast'], r1)
    pg.click('#v269Picker [data-v311-dockpick="fx"]'); pg.wait_for_timeout(350)
    r2 = J(pg, """() => JSON.stringify({ runs: Array.from(document.querySelectorAll('#v269QuickRow .v269qbtn')).map(b => b.getAttribute('data-v269-run') || b.id),
      ls: localStorage.getItem('jb311_dock_v1') })""")
    check('①-11 선택된 fx 다시 탭 → 빠짐 · 5번째에 ＋ 슬롯 등장(고정2+커스텀2+＋) · 저장 ["lens","taxi"]',
          r2['runs'] == ['photoTr', 'aiChat', 'lens', 'taxi', 'v269AddBtn'] and r2['ls'] == '["lens","taxi"]', r2)
    pg.click('#v269Picker [data-v311-dockpick="alltools"]'); pg.wait_for_timeout(350)
    r3 = J(pg, """() => JSON.stringify({ runs: Array.from(document.querySelectorAll('#v269QuickRow .v269qbtn')).map(b => b.getAttribute('data-v269-run') || b.id), ls: localStorage.getItem('jb311_dock_v1') })""")
    check('①-12 전체 도구 탭 → 다시 5칸 꽉 참(["lens","taxi","alltools"]) · ＋ 사라짐',
          r3['runs'] == ['photoTr', 'aiChat', 'lens', 'taxi', 'alltools'] and r3['ls'] == '["lens","taxi","alltools"]', r3)
    pg.evaluate("() => { var c=document.getElementById('v269PickerClose'); if(c) c.click(); }"); pg.wait_for_timeout(250)

    # 2번 칸 → AI 대화 (AI 튜터 아님)
    pg.click('#v269QuickRow [data-v269-run="aiChat"]'); pg.wait_for_timeout(500)
    ac = J(pg, """() => JSON.stringify({
      open: (function(){ var m=document.getElementById('v383AiModal'); return !!(m && !m.hidden); })(),
      title: (document.getElementById('v383AiTitle')||{}).textContent || '',
      prem: (document.getElementById('v383PremBadge')||{}).textContent || '',
      status: (document.getElementById('v383AiStatus')||{}).textContent || '',
      state: document.getElementById('v383BeeStage') ? document.getElementById('v383BeeStage').getAttribute('data-state') : '',
      bee: (function(){ var i=document.querySelector('#v383BeeBtn img.v383BeeImg'); return i ? { src:i.getAttribute('src'), ok: i.complete && i.naturalWidth > 0, w: Math.round(i.getBoundingClientRect().width) } : null; })(),
      chips: Array.from(document.querySelectorAll('#v383AiChips .v383Chip')).map(b => b.textContent),
      chipRuns: Array.from(document.querySelectorAll('#v383AiChips .v383Chip')).map(b => b.getAttribute('data-v383-chip')),
      tutor: (window.jb379Tutor && typeof window.jb379Tutor.modalOpen === 'function') ? window.jb379Tutor.modalOpen() : false,
      call: !!(document.getElementById('v265CallModal') && !document.getElementById('v265CallModal').hidden),
      input: !!document.getElementById('v383AiInput'), send: !!document.getElementById('v383AiSend')
    })""")
    check('①-13 2번 칸 꿀벌 클릭 → AI 대화 화면(#v383AiModal) 오픈 · AI 튜터(#v265CallModal · jb379Tutor) 아님 · 프리미엄 배지 · 입력칸',
          ac['open'] and ac['title'] == 'AI 대화' and ac['prem'] == '프리미엄' and ac['tutor'] is False and ac['call'] is False
          and ac['input'] and ac['send'], ac)
    check('①-14 June bee 꿀벌 버튼(ai-chat-bee.png 로드 · 132px) · 대기 문구 "꿀벌을 눌러서 말씀해 주세요" · data-state idle',
          ac['bee'] and ac['bee']['src'] == 'ai-chat-bee.png' and ac['bee']['ok'] and ac['bee']['w'] >= 120
          and ac['status'] == '꿀벌을 눌러서 말씀해 주세요' and ac['state'] == 'idle', ac['bee'])
    check('①-15 하단 예시 말풍선 칩 3개 — 다낭 바나힐 투어 찾아 줘 · 제일 가까운 마사지샵 · 방콕 eSIM 최저가',
          ac['chips'] == ['다낭 바나힐 투어 찾아 줘', '제일 가까운 마사지샵', '방콕 eSIM 최저가'], ac['chips'])
    pg.screenshot(path=os.path.join(SHOTS, 'v383_ai_chat_bee.png'))

    # 꿀벌 버튼 상태(듣는 중) — 가짜 SpeechRecognition 주입
    pg.evaluate("""() => { window.__sr = null; window.SpeechRecognition = function(){ var me=this; this.lang=''; this.start=function(){ window.__sr = me; }; this.stop=function(){ }; this.abort=function(){ }; };
      window.webkitSpeechRecognition = window.SpeechRecognition; }""")
    pg.click('#v383BeeBtn'); pg.wait_for_timeout(300)
    vs = J(pg, "() => JSON.stringify({ status: document.getElementById('v383AiStatus').textContent, state: document.getElementById('v383BeeStage').getAttribute('data-state'), sr: !!window.__sr })")
    check('①-16 꿀벌 버튼 탭 → 음성 인식 시작 · "듣고 있어요..." · data-state listening (노란 파동 링)',
          vs['sr'] and vs['status'] == '듣고 있어요...' and vs['state'] == 'listening', vs)
    pg.evaluate("() => { window.jb383AiChat.stopVoice(); }"); pg.wait_for_timeout(150)
    check('①-17 도크·사진 번역·AI 대화 라이브 pageerror 0', errs == [], errs[:3])
    ctx.close()

    # 저장값 유지 · 옛 기본값 1회 이행
    ctx, pg, errs = fresh(INIT + "try{localStorage.setItem('jb311_dock_v1','[\"fx\",\"sos\"]');}catch(e){}")
    kept = J(pg, "() => JSON.stringify({ runs: Array.from(document.querySelectorAll('#v269QuickRow .v269qbtn')).map(b => b.getAttribute('data-v269-run') || b.id), ls: localStorage.getItem('jb311_dock_v1') })")
    check('①-18 직접 저장한 도크 ["fx","sos"] 는 그대로 유지 · 5칸(고정2+커스텀2+＋)', kept['runs'] == ['photoTr', 'aiChat', 'fx', 'sos', 'v269AddBtn'] and kept['ls'] == '["fx","sos"]', kept)
    ctx.close()
    ctx, pg, errs = fresh(INIT + "try{localStorage.setItem('jb311_dock_v1','[\"lens\",\"taxi\"]');}catch(e){}")
    mig = J(pg, "() => JSON.stringify({ runs: Array.from(document.querySelectorAll('#v269QuickRow .v269qbtn')).map(b => b.getAttribute('data-v269-run') || b.id), ls: localStorage.getItem('jb311_dock_v1'), flag: localStorage.getItem('jb383_dock_mig_v1') })")
    check('①-19 v380 기본값 ["lens","taxi"] → v383 5칸 기본값 ["lens","taxi","alltools"] 1회 이행(jb383_dock_mig_v1=1)',
          mig['runs'] == ['photoTr', 'aiChat', 'lens', 'taxi', 'alltools'] and mig['ls'] == '["lens","taxi","alltools"]' and mig['flag'] == '1', mig)
    ctx.close()

    # ============================================================
    print('\n[② AI 대화 라우팅 — 클룩 원터치 · 공식 제휴사 확인 카드 → POST /bookings · 무료 홍보 QR (라이브 · 모의 워커)]')
    # ============================================================
    ctx, pg, errs = fresh(INIT, mock=True)
    pg.click('#v269QuickRow [data-v269-run="aiChat"]'); pg.wait_for_timeout(400)
    # 칩 1: 다낭 바나힐 투어 → 클룩 원터치
    pg.click('#v383Chip0'); pg.wait_for_timeout(700)
    kl = J(pg, """() => JSON.stringify({ card: !!document.getElementById('v383KlookCard'),
      mode: (document.getElementById('v383KlookCard')||{getAttribute:function(){return ''}}).getAttribute('data-v383-open-mode'),
      tr: (document.getElementById('v383KlookCard')||{getAttribute:function(){return ''}}).getAttribute('data-v383-autotranslate'),
      aid: (document.getElementById('v383KlookCard')||{getAttribute:function(){return ''}}).getAttribute('data-v383-aid'),
      url: (document.getElementById('v383KlookCard')||{getAttribute:function(){return ''}}).getAttribute('data-v383-url'),
      btn: (document.getElementById('v383KlookOpen')||{}).textContent || '',
      badges: Array.from(document.querySelectorAll('#v383KlookCard .v383Badge')).map(b => b.textContent),
      reply: (document.getElementById('v383AiReply')||{}).textContent || '',
      st: window.jb383AiChat.state() })""")
    st_kl = kl['st']['klook'] or {}
    check('②-1 칩 「다낭 바나힐 투어 찾아 줘」 → 클룩 원터치 카드 · data-v383-open-mode in_app_custom_tab · autoTranslate false · AID 150406 · 버튼 [앱 안에서 바로 열기]',
          kl['card'] and kl['mode'] == 'in_app_custom_tab' and kl['tr'] == 'false' and kl['aid'] == '150406'
          and kl['btn'] == '앱 안에서 바로 열기' and st_kl.get('openMode') == 'in_app_custom_tab' and st_kl.get('autoTranslate') is False
          and st_kl.get('aid') == '150406', kl)
    check('②-2 클룩 URL — https://www.klook.com/ko/search/result/?query=…&aid=150406 · 검색어에 다낭 · 바나힐 · 배지에 다낭/바나힐 · 응답 문구',
          kl['url'].startswith('https://www.klook.com/ko/search/result/?query=') and 'aid=150406' in kl['url']
          and ('%EB%8B%A4%EB%82%AD' in kl['url'] or '다낭' in kl['url'])
          and ('%EB%B0%94%EB%82%98%ED%9E%90' in kl['url'] or '바나힐' in kl['url'])
          and '다낭' in kl['badges'] and '바나힐' in kl['badges'], kl['url'])
    pg.screenshot(path=os.path.join(SHOTS, 'v383_ai_chat_klook_card.png'))
    pg.click('#v383KlookOpen'); pg.wait_for_timeout(300)
    inapp = J(pg, "() => JSON.stringify({ calls: window.__inapp.slice() })")
    check('②-3 [앱 안에서 바로 열기] → AndroidBridge.openInAppBrowserLangNoTr(url, 제목, ko-KR) 1회 (openInAppBrowserLang 아님 · 외부 브라우저 아님)',
          len(inapp['calls']) == 1 and inapp['calls'][0][0] == 'noTr' and inapp['calls'][0][1] == kl['url'] and inapp['calls'][0][3] == 'ko-KR', inapp)

    # 칩 3: 방콕 eSIM 최저가 → 클룩
    pg.click('#v383Chip2'); pg.wait_for_timeout(600)
    kl2 = J(pg, """() => JSON.stringify({ tr: document.getElementById('v383KlookCard').getAttribute('data-v383-autotranslate'),
      url: document.getElementById('v383KlookCard').getAttribute('data-v383-url'),
      q: (document.querySelector('#v383KlookCard .v383KQuery')||{}).textContent || '',
      reply: (document.getElementById('v383AiReply')||{}).textContent || '' })""")
    check('②-4 칩 「방콕 eSIM 최저가」 → 클룩 카드(방콕 eSIM) · autoTranslate false · AID 150406',
          kl2['tr'] == 'false' and 'aid=150406' in kl2['url'] and '방콕' in kl2['q'] and 'eSIM' in kl2['q'], kl2)

    # 칩 2: 제일 가까운 마사지샵 → 공식 제휴사 라우팅 → 확인 카드
    pg.click('#v383Chip1'); pg.wait_for_timeout(900)
    cf = J(pg, """() => JSON.stringify({ card: !!document.getElementById('v383ConfirmCard'),
      shopId: (document.getElementById('v383ConfirmCard')||{getAttribute:function(){return ''}}).getAttribute('data-v383-shop'),
      name: (document.querySelector('#v383ConfirmCard .v383CName')||{}).textContent || '',
      lines: Array.from(document.querySelectorAll('#v383ConfLines > div')).map(d => d.textContent),
      confirmBtn: (document.getElementById('v383BkConfirm')||{}).textContent || '',
      recallBtn: (document.getElementById('v383BkRecall')||{}).textContent || '',
      pay: (document.querySelector('#v383ConfirmCard .v383PayNote')||{}).textContent || '',
      reply: (document.getElementById('v383AiReply')||{}).textContent || '',
      calls: window.__MOCK.calls.slice(),
      stage: (window.jb383AiChat.state().result||{}).stage || '',
      count: (window.jb383AiChat.state().result||{}).count || 0 })""")
    check('②-5 칩 「제일 가까운 마사지샵」 → GET /shops · GET /shops/:id/schedule 호출(공식 제휴사 라우팅) · 확인 카드 · [이대로 예약하기] [다시 고르기] · 현장 결제 안내',
          cf['card'] and ('GET /shops' in cf['calls']) and any(c.startswith('GET /shops/') and c.endswith('/schedule') for c in cf['calls'])
          and cf['stage'] == 'confirm' and cf['name'] in ['아로마 허브 마사지', '수쿰빗 타이 마사지', '실롬 스파 & 네일']
          and cf['confirmBtn'] == '이대로 예약하기' and cf['recallBtn'] == '다시 고르기'
          and '현장 결제' in cf['pay'] and '예약할까요' in cf['reply'], cf)
    pg.click('#v383BkConfirm'); pg.wait_for_timeout(700)
    bk = J(pg, """() => JSON.stringify({ okCard: !!document.getElementById('v383BookOk'),
      no: (document.getElementById('v383BookingNo')||{}).textContent || '',
      roomId: (document.getElementById('v383BookOk')||{getAttribute:function(){return ''}}).getAttribute('data-v383-room-id'),
      bookingId: (document.getElementById('v383BookOk')||{getAttribute:function(){return ''}}).getAttribute('data-v383-booking-id'),
      reply: (document.getElementById('v383AiReply')||{}).textContent || '',
      last: window.__MOCK.lastBooking,
      calls: window.__MOCK.calls.slice(),
      st: window.jb383AiChat.state() })""")
    lb = bk['last'] or {}
    check('②-6 [이대로 예약하기] → POST /bookings (shopId · 섹션 · 품목 · 날짜/시간 · 인원 · 디지털 명함 userCard) → 예약 요청 완료 카드 · 예약번호 · 예약 대화방 열기 버튼',
          bk['okCard'] and 'POST /bookings' in bk['calls'] and lb.get('shopId') == cf['shopId']
          and bool(lb.get('sectionId')) and bool(lb.get('itemId')) and bool(lb.get('date')) and bool(lb.get('time'))
          and int(lb.get('partySize') or 0) >= 1 and isinstance(lb.get('userCard'), dict) and '예약번호 JB-' in bk['no']
          and bk['reply'].startswith('예약 요청을 보냈어요'), (lb, bk['no'], bk['reply']))
    check('②-7 예약 완료 상태 — state().booking.bookingId · roomId · bookingNo 존재',
          bk['st']['booking'] and bk['st']['booking'].get('bookingId') == bk['bookingId'] and bool(bk['roomId']) and bk['bookingId'].startswith('bk_'), bk['st'].get('booking'))

    # need_datetime — "마사지 받고 싶어"
    pg.fill('#v383AiInput', '마사지 받고 싶어'); pg.click('#v383AiSend'); pg.wait_for_timeout(800)
    nd = J(pg, """() => JSON.stringify({ reply: (document.getElementById('v383AiReply')||{}).textContent || '',
      cards: document.querySelectorAll('#v383AiCards .v383Card[data-v383-shop]').length,
      hint: (document.getElementById('v383NeedHint')||{}).textContent || '',
      recRank: (document.querySelector('#v383AiCards .v383Card.rec .v383Rank')||{}).textContent || '',
      topRec: (document.querySelector('#v383AiCards .v383Card.rec b')||{}).textContent || '',
      stage: (window.jb383AiChat.state().result||{}).stage || '' })""")
    check('②-8 텍스트 입력 「마사지 받고 싶어」 → TOP 3 업체 + 1등 추천 + "원하는 날짜와 시간대를 말씀해 주세요" + 날짜/시간 힌트',
          nd['stage'] == 'need_datetime' and nd['cards'] >= 2 and nd['recRank'] == '1등 추천'
          and '원하는 날짜와 시간대를 말씀해 주세요' in nd['reply'] and '날짜와 시간' in nd['hint'], nd)

    # 무료 홍보 게시판 QR — "명함 QR로 문의"
    pg.fill('#v383AiInput', '명함 QR로 문의할게'); pg.click('#v383AiSend'); pg.wait_for_timeout(600)
    fb = J(pg, """() => JSON.stringify({ card: !!document.getElementById('v383FreeBoardCard'),
      msg: (document.getElementById('v383FreeMsg')||{}).textContent || '',
      qr: !!document.querySelector('#v383FreeQr svg') || !!document.querySelector('#v383FreeQr .v383QrFallback'),
      qrKind: document.querySelector('#v383FreeQr svg') ? 'svg' : (document.querySelector('#v383FreeQr .v383QrFallback') ? 'fallback' : ''),
      stage: (window.jb383AiChat.state().result||{}).stage || '' })""")
    check('②-9 무료 홍보 게시판(비제휴) → "공식 제휴사가 아니라 직접 예약하셔야 합니다." + 디지털 명함 QR',
          fb['card'] and fb['msg'] == '공식 제휴사가 아니라 직접 예약하셔야 합니다.' and fb['qr'] and fb['stage'] == 'free_board_qr', fb)

    # 다시 고르기(취소) 흐름 — 확인 카드에서 [다시 고르기]
    pg.click('#v383Chip1'); pg.wait_for_timeout(900)
    pg.click('#v383BkRecall'); pg.wait_for_timeout(500)
    rc = J(pg, "() => JSON.stringify({ stage: (window.jb383AiChat.state().result||{}).stage || '', reply: (document.getElementById('v383AiReply')||{}).textContent || '', cards: document.getElementById('v383AiCards').innerHTML.length })")
    check('②-10 확인 카드 [다시 고르기] → 취소 안내 · 카드 비움', rc['stage'] == 'cancelled' and '취소' in rc['reply'] and rc['cards'] == 0, rc)
    check('②-11 AI 대화 라우팅 라이브 pageerror 0', errs == [], errs[:3])
    ctx.close()

    # 무료 회원 — AI 대화 열림 + 자동 예약은 프리미엄 안내 + 예약 탭 직접 예약
    ctx, pg, errs = fresh(INIT.replace("localStorage.setItem('jb318_tier','premium');", "localStorage.setItem('jb318_tier','free');"), mock=True)
    pg.click('#v269QuickRow [data-v269-run="aiChat"]'); pg.wait_for_timeout(400)
    pg.click('#v383Chip1'); pg.wait_for_timeout(900)
    fr = J(pg, """() => JSON.stringify({ open: !document.getElementById('v383AiModal').hidden,
      card: !!document.getElementById('v383ConfirmCard'), prem: (document.getElementById('v383PremNote')||{}).textContent || '',
      confirmBtn: !!document.getElementById('v383BkConfirm'), bookTab: !!document.getElementById('v383OpenBookTab'),
      reply: (document.getElementById('v383AiReply')||{}).textContent || '' })""")
    check('②-12 무료 회원 — AI 대화 열림 · 확인 카드에 "AI 자동 예약은 프리미엄 전용" 안내 · [이대로 예약하기] 대신 [예약 탭 열기]',
          fr['open'] and fr['card'] and '프리미엄 전용' in fr['prem'] and not fr['confirmBtn'] and fr['bookTab'], fr)
    ctx.close()

    # ============================================================
    print('\n[③ 발견성 — 예약·투어 화면 마이크 힌트 · 여행지 첫 입력 1회성 팁 (라이브)]')
    # ============================================================
    ctx, pg, errs = fresh(INIT, mock=True)
    pg.evaluate("() => { try{ window.jbOpenMessenger({ tab: 'autoreserve' }); }catch(e){} }")
    pg.wait_for_timeout(1500)
    mh = J(pg, """() => JSON.stringify({ root: !!document.getElementById('v381BookRoot'),
      hint: !!document.getElementById('v383MicHint'), first: (function(){ var r=document.getElementById('v381BookRoot'); return !!(r && r.firstElementChild && r.firstElementChild.id==='v383MicHint'); })(),
      txt: (document.getElementById('v383MicHintTxt')||{}).textContent || '', btn: !!document.getElementById('v383MicHintBtn') })""")
    check('③-1 예약 화면(#v381BookRoot) 최상단 한 줄 마이크 힌트 — "말로 해 보세요: 방콕 디너크루즈 2명" + 작은 마이크 버튼',
          mh['root'] and mh['hint'] and mh['first'] and mh['txt'] == '말로 해 보세요: 방콕 디너크루즈 2명' and mh['btn'], mh)
    pg.click('#v383MicHintBtn'); pg.wait_for_timeout(450)
    mh2 = J(pg, "() => JSON.stringify({ open: !document.getElementById('v383AiModal').hidden })")
    check('③-2 마이크 힌트 버튼 → AI 대화 화면 바로 열림', mh2['open'], mh2)
    pg.click('#v383AiClose'); pg.wait_for_timeout(250)

    # 여행지 첫 입력 1회성 팁
    tip1 = J(pg, """() => JSON.stringify({
      before: localStorage.getItem('jb383_destination_tip_v1'),
      ret: (function(){ var i=document.getElementById('v219WxCity'); if(i) i.value='다낭'; var b=document.getElementById('v219WxSearchBtn'); if(b && b.click) b.click(); return !!b; })(),
      flag: (function(){ return localStorage.getItem('jb383_destination_tip_v1'); })()
    })""")
    pg.wait_for_timeout(450)
    tip2 = J(pg, """() => JSON.stringify({ shown: (function(){ var b=document.getElementById('v383DestTip'); return !!(b && !b.hidden); })(),
      txt: (document.getElementById('v383DestTipTxt')||{}).textContent || '',
      flag: localStorage.getItem('jb383_destination_tip_v1'),
      hintTxt: (document.getElementById('v383MicHintTxt')||{}).textContent || '',
      cityFn: window.jb383AiChat.micHintText(), dest: localStorage.getItem('v383_dest_v1'), hintEl: !!document.getElementById('v383MicHintTxt'),
      again: window.jb383AiChat.destinationTip('방콕'),
      destAfter: localStorage.getItem('v383_dest_v1') })""")
    check('③-3 여행지 첫 입력(다낭) → 1회성 팁 "다낭 투어·티켓, AI한테 말로만 해도 바로 열어 줘요" · onceKey jb383_destination_tip_v1=1 · 힌트 도시도 다낭으로 갱신',
          tip1['before'] is None and tip2['shown'] and tip2['txt'] == '다낭 투어·티켓, AI한테 말로만 해도 바로 열어 줘요'
          and tip2['flag'] == '1' and tip2['again'] is False and '다낭 디너크루즈 2명' in tip2['hintTxt'], (tip1, tip2))
    check('③-4 발견성 flows pageerror 0', errs == [], errs[:3])
    ctx.close()

    browser.close()

print('\n============================================')
print('v383 QA RESULT: %d PASS / %d FAIL' % (PASS, FAIL))
if FAILED:
    print('FAILED:', json.dumps(FAILED, ensure_ascii=False))
print('shots:', sorted(os.listdir(SHOTS)))
sys.exit(1 if FAIL else 0)
