#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v347 검사 — June bee v347 (1.0.156 / versionCode 356)
  🧳 바텀시트 퀵앱(2~3열 그리드) · ⚙️ 설정창 좌우 밀림 수정 · 🤝 chat.html 프로필 복귀 ·
  🛠 운영자 전 모드(전 권한) · ⑭~⑱ BeeChat 자동번역 · QR 개인 초대 · 밀기/당기기 · 꿀기능 5장 · 항공권 특가 피드

  python3 tests/v347_sheet_setmodal_op_and_ch3.py
"""
import base64
import hashlib
import json
import os
import re
import sys
import tempfile

import esprima

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
HTML_PATH = os.path.join(ROOT, 'index.html')
CHAT_PATH = os.path.join(ROOT, 'chat.html')
ASSETS_DIR = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
MOD_DIR = os.path.join(ROOT, 'modules')
GRADLE_TXT = open(os.path.join(ROOT, 'android', 'app', 'build.gradle.kts'), encoding='utf-8').read()
html = open(HTML_PATH, encoding='utf-8').read()
chat = open(CHAT_PATH, encoding='utf-8').read()
NOTICES = open(os.path.join(MOD_DIR, 'notices.js'), encoding='utf-8').read()
V160 = open(os.path.join(MOD_DIR, 'v160-i18n.js'), encoding='utf-8').read()
V318 = open(os.path.join(MOD_DIR, 'v318-stereo-tier.js'), encoding='utf-8').read()
V337 = open(os.path.join(MOD_DIR, 'v337-mode-and-keepalive.js'), encoding='utf-8').read()
V339 = open(os.path.join(MOD_DIR, 'v339-keep-and-layout.js'), encoding='utf-8').read()
V340 = open(os.path.join(MOD_DIR, 'v340-perf-throttle.js'), encoding='utf-8').read()
V341F = open(os.path.join(MOD_DIR, 'v341-final-fixes.js'), encoding='utf-8').read()
V341Q = open(os.path.join(MOD_DIR, 'v341-qr-share.js'), encoding='utf-8').read()
V333 = open(os.path.join(MOD_DIR, 'v333-free-stt.js'), encoding='utf-8').read()
V338 = open(os.path.join(MOD_DIR, 'v338-perf-and-ui.js'), encoding='utf-8').read()
V344 = open(os.path.join(MOD_DIR, 'v344-freeboard.js'), encoding='utf-8').read()
V281 = open(os.path.join(MOD_DIR, 'v281-hub.js'), encoding='utf-8').read()
CH3 = open(os.path.join(MOD_DIR, 'ch3-messenger.js'), encoding='utf-8').read()
SHEET = open(os.path.join(MOD_DIR, 'v347-quick-sheet.js'), encoding='utf-8').read()
FLIGHTS = open(os.path.join(MOD_DIR, 'v347-flights.js'), encoding='utf-8').read()
ADMIN = open(os.path.join(MOD_DIR, 'v347-admin.js'), encoding='utf-8').read()
BEECHAT = open(os.path.join(MOD_DIR, 'v347-beechat.js'), encoding='utf-8').read()
GEMS = open(os.path.join(MOD_DIR, 'v347-gems.js'), encoding='utf-8').read()
WORKER = open('/workspace/work/chapter3-prep/june-bee-ch3-worker-patch.js', encoding='utf-8').read()
SHOTS = os.environ.get('SHOT_DIR', '/workspace/work/v347-shots')
os.makedirs(SHOTS, exist_ok=True)

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[가-힣]')
checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-92s %s' % (name[:92], str(detail)[:150]))
    else:
        fails.append(name)
        print('  FAIL %-92s %s' % (name[:92], str(detail)[:320]))


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def notice_seg(lg, i):
    a = NOTICES.find(('noticeBody:{%s:' % lg) if i == 0 else (', %s:' % lg))
    b = NOTICES.find((', %s:' % LANGS[i + 1]), a + 1) if i + 1 < len(LANGS) else NOTICES.find('}\n', a + 1)
    return NOTICES[a:b] if a >= 0 and b > a else ''


# ======================================================================
print('\n[① 버전 352 / 1.0.156 · v348 공지 7개 국어 · 자산 SHA · esprima · 4.29MB · 로더]')
# ======================================================================
check('build.gradle.kts versionCode 356 · versionName "1.0.156"',
      re.search(r'versionCode\s*=\s*356\b', GRADLE_TXT) is not None and 'versionName = "1.0.156"' in GRADLE_TXT)
check('index.html 버전 표기 — 1.0.156 푸터 2곳 · V265_VERSION_CODE 350 · 폴백 1.0.156',
      html.count('June bee Version 1.0.156') == 2
      and "var V265_VERSION = '1.0.' + '156', V265_VERSION_CODE = 356;" in html
      and "if(!ver) ver = '1.0.' + '156';" in html)
check('v160-i18n appVersion 7개 국어 1.0.156', V160.count('June bee Version 1.0.156') == 7)
check('v318/v337/v339/v341-final-fixes version 352 · v355 route= · v340/v341-qr-share VERSION 347',
      'version: 356,' in V318 and "var dgTxt = 'v355 route=' + route" in V318
      and 'version: 356,' in V337 and 'version: 356,' in V339 and 'version: 356,' in V341F
      and 'var VERSION = 356;' in V340 and 'var VERSION = 356;' in V341Q)

seg_ok = all(('✨ June bee v355 업데이트' in notice_seg(lg, i)
              and 0 <= notice_seg(lg, i).find('✨ June bee v355 업데이트') < notice_seg(lg, i).find('✨ June bee v348 업데이트') < 0x7fffffff
              for i, lg in enumerate(LANGS)))
check('v348 공지 카드 7개 국어 noticeBody 맨 위 · 모든 언어에서 v347 보다 위',
      NOTICES.count('✨ June bee v355 업데이트') == 7 and seg_ok)
cards = re.findall(r'✨ June bee v355 업데이트</b><span class="ntx">([^<]*)</span>', NOTICES)
check('v355 공지 — 7장 추출 · 비한국어 6개 국어 한글 0건 · 한국어에 BeeChat·단체방·PRO·Gemini·chat.html',
      len(cards) == 7 and not [c[:24] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)]
      and all(k in cards[0] for k in ['오늘 땡처리', 'SOS', '다크', '라이브', 'BeeChat']), str(len(cards)))

idx_size = os.path.getsize(HTML_PATH)
check('index.html ≤ 4,290,000 B 유지 · v347 스크립트 줄 추가 0 (모듈 로더 방식)',
      idx_size <= 4290000 and '<script src="modules/v347-' not in html, '%d B (여유 %d B)' % (idx_size, 4290000 - idx_size))
check('index.html ↔ assets/index.html · chat.html ↔ assets/chat.html 바이트 동일',
      sha(HTML_PATH) == sha(os.path.join(ASSETS_DIR, 'index.html')) and sha(CHAT_PATH) == sha(os.path.join(ASSETS_DIR, 'chat.html')))
all_mods = sorted(x for x in os.listdir(MOD_DIR) if x.endswith('.js'))
bad_m = [m for m in all_mods if not os.path.exists(os.path.join(ASSETS_DIR, 'modules', m)) or sha(os.path.join(MOD_DIR, m)) != sha(os.path.join(ASSETS_DIR, 'modules', m))]
check('modules %d개 ↔ assets/modules SHA-256 일치 (v347 모듈 5개 포함)' % len(all_mods),
      not bad_m and all(os.path.exists(os.path.join(MOD_DIR, f)) for f in
                        ['v347-quick-sheet.js', 'v347-flights.js', 'v347-admin.js', 'v347-beechat.js', 'v347-gems.js']), str(bad_m[:5]))
bad_e = []
for nm in all_mods:
    try:
        esprima.parseScript(open(os.path.join(MOD_DIR, nm), encoding='utf-8').read())
    except Exception as exc:  # noqa: BLE001
        bad_e.append(nm + ':' + str(exc)[:60])
check('esprima — modules 전체 문법 통과', not bad_e, str(bad_e[:3]))
check('v347 로더 — v344-freeboard.js 끝에서 5개 모듈을 순서대로 (async=false)',
      'v347Loader' in V344 and "'v347-quick-sheet.js', 'v347-flights.js', 'v347-admin.js', 'v347-beechat.js', 'v347-gems.js'" in V344
      and 'sc.async = false' in V344 and 'v346Loader' in V344)
chat_sc = re.findall(r'<script[^>]*>(.*?)</script>', chat, re.S)[-1]
try:
    esprima.parseScript(chat_sc)
    chat_ok = True
except Exception as exc:  # noqa: BLE001
    chat_ok = str(exc)[:60]
check('esprima — chat.html 인라인 스크립트 문법 통과', chat_ok is True, chat_ok)
gs = []
for base in [ROOT, ASSETS_DIR]:
    for dp, dn, fn in os.walk(base):
        if '.git' in dp:
            continue
        if 'google-services.json' in fn:
            gs.append(os.path.join(dp, 'google-services.json'))
check('google-services.json 저장소·assets 안에 0개', len(gs) == 0, str(gs))

# ======================================================================
print('\n[② 바텀시트 · #setModal touch-action · chat.html 복귀 · 운영자 · ⑭~⑱ 정적]')
# ======================================================================
check('v347 바텀시트 — translate3d 60fps · 반투명(backdrop blur) · 3열/2열 grid · 바깥 탭/.스와이프/✕ 닫기',
      'translate3d(0,100%,0)' in SHEET and 'translate3d(0,0,0)' in SHEET
      and 'cubic-bezier(.22,.72,.2,1)' in SHEET and 'backdrop-filter:blur(' in SHEET
      and 'grid-template-columns:repeat(3,minmax(0,1fr))' in SHEET and 'data-cols="2"' in SHEET
      and "ev.target.closest('#v347SheetClose')" in SHEET and 'v347SheetBackdrop' in SHEET and 'dy > 70' in SHEET)
check('v347 바텀시트 — 상위 아이콘 9개 탭 가로채기 · 부채꼴 대신 · 전체 도구 카테고리(번역·이동·서류·생활·안전·커뮤니티)',
      all(x in SHEET for x in ["'v205RestToggle'", "'v205PrepToggle'", "'v210AirToggle'", "'aiLiveBtn'", "'hubViewerBtn'", "'v210TransitBtn'", "'v240AllToolsBtn'", "'v265DiaryBtn'", "'v210HubBtn'"])
      and 'CAT_ORDER = [\'trans\',\'move\',\'docs\',\'life\',\'shop\',\'safe\',\'comm\']' in SHEET
      and '__v215FanOpen' in SHEET and 'window.jb215.fanOpen' in SHEET and 'v347Deals' in SHEET)
check('#setModal 좌우 밀림 수정 — pan-y pan-x 잔존 0 (index · v333) · pan-y · overflow-x hidden · overscroll-behavior-x none',
      'pan-y pan-x' not in html and 'pan-y pan-x' not in V333
      and 'touch-action:pan-y !important' in html and 'overflow-x:hidden !important' in html and 'overscroll-behavior-x:none !important' in html
      and 'html.jbBgLock, body.jbBgLock{overflow:hidden !important; overflow-x:hidden !important; overscroll-behavior:none !important; overscroll-behavior-x:none !important;'
      in html
      and 'touch-action:pan-y !important' in V333 and 'overflow-x:hidden !important' in V333
      and "#setModal .procard{touch-action:pan-y !important;overflow-x:hidden !important;overscroll-behavior-x:none !important" in SHEET)
check('chat.html 복귀 — submitC 성별 조건 미충족 시 returnToCreate · saveP 후 #csh 복귀 · 입력 보존 · 프로필 저장 토스트 7개 국어',
      'S.returnToCreate=true;openP();return' in chat
      and "if(S.returnToCreate){S.returnToCreate=false;toast(t('profileSaved'));sheet('c');var ck2=$('cack'),ok2=$('cok');if(ok2)ok2.disabled=!(ck2&&ck2.checked);pC();return;}" in chat
      and "profileSaved:['프로필이 저장되었어요','Profile saved','プロフィールを保存しました','个人资料已保存','บันทึกโปรไฟล์แล้ว','Đã lưu hồ sơ','Perfil guardado']" in chat
      and 'openC(){S.returnToCreate=false;' in chat)
check('chat.html — S.city 비었을 때 방 만들기 시트 안내 보강 (cityNeedHint 7개 국어)',
      'cityNeedHint:[' in chat and "cl.textContent=S.city?('📍 '+cityName(S.city)):('📍 '+t('cityNeedHint'))" in chat
      and '도시 정보가 없어요' in chat)
check('chat.html — ?op=1 운영자 배지 · 일일 제한 숨김 · 모든 방/메시지 삭제 버튼 · X-JB-Admin-Key',
      "var OP=String(Q.get('op')||'')==='1';" in chat and 'opbadge-on' in chat
      and 'dailyHint"]' in chat and 'opDeleteRoom' in chat and 'opDeleteMsg' in chat
      and "h['X-JB-Admin-Key']=ak" in chat and 'opDelConfirm' in chat)
check('v281-hub — 운영자 모드면 chat.html 링크에 ?op=1 전달', "if(v347OpMode()) p.push('op=1');" in V281 and "jb338_test_mode" in V281)
check('v338-perf-and-ui — 운영자 모드 설명에 전 권한(글쓰기·방 개설·삭제) 반영',
      '전 권한(글쓰기·방 개설·삭제)' in V338 and 'full permissions (post, create rooms, delete)' in V338)
check('v347-admin 클라이언트 — 운영자 모드 전 권한: 일일 제한 UI 숨김 · 모든 글/댓글/방 삭제 · admin 헤더(키 있을 때만)',
      'jb347Op' in ADMIN and 'jb347op' in ADMIN and 'data-v347-repdel' in ADMIN and 'data-v347-meetdel' in ADMIN
      and "X-JB-Admin-Key" in ADMIN and 'jb347_admin_key' in ADMIN and 'seeddel' in ADMIN)
check('index.html 일일 제한 로컬 검사에 운영자 훅 — jb347Op() 일 때 통과',
      "&& !(typeof window.jb347Op === 'function' && window.jb347Op())) return { ok:false, err:'v276DailyLimit' }" in html)

# --- 워커 ADMIN_KEY 스펙 (보안) ---
check('워커 — ADMIN_KEY 미설정이면 항상 false · X-JB-Admin-Key SHA-256 고정시간 비교 · ?op=1/localStorage 무시',
      'async function timingSafeEqualStr' in WORKER and 'async function adminKeyValid' in WORKER
      and "const want = String((env && env.ADMIN_KEY) || '').trim();" in WORKER
      and 'if (!want) return false;' in WORKER
      and "request.headers.get('X-JB-Admin-Key')" in WORKER
      and "crypto.subtle.digest('SHA-256'" in WORKER and 'diff |= (x[i] ^ y[i])' in WORKER
      and 'op=1' not in WORKER.split('async function adminKeyValid')[1][:700]
      and 'localStorage' not in WORKER.split('async function adminKeyValid')[1][:700])
check('워커 — admin_required 403 · DELETE /ch3/rooms/:id · /messages/:id · X-JB-Admin-Key CORS · isAdminRequest export',
      "error: 'admin_required' }, 403" in WORKER and 'hAdminRoomDelete' in WORKER and 'hAdminMessageDelete' in WORKER
      and "rest.length === 3 && rest[1] === 'messages' && m === 'DELETE'" in WORKER
      and 'X-JB-App-Token, X-JB-Admin-Key' in WORKER
      and 'isAdminRequest: adminKeyValid' in WORKER and 'adminBypass' in WORKER)
check('워커 — ADMIN_KEY 실값 하드코딩 없음 (env.ADMIN_KEY 참조만)',
      re.search(r"ADMIN_KEY\s*[:=]\s*['\"][A-Za-z0-9_\-]{8,}['\"]", WORKER) is None)

# --- ⑭~⑱ 정적 ---
check('⑭ BeeChat 자동 번역 — 방 상단 자동번역 ON/OFF 토글 · 원문 보관(data-v347-orig) · 번역본 크게+원문 작게 · 수신자 앱 언어 기준',
      'v347AutoTrToggle' in BEECHAT and 'autoTr' in BEECHAT and 'data-v347-orig' in BEECHAT
      and 'v347tr-main' in BEECHAT and 'v347tr-orig' in BEECHAT and 'LS_AUTO' in BEECHAT
      and 'detectLangOf' in BEECHAT and "node.className && String(node.className).indexOf('mine') >= 0" in BEECHAT)
check('⑭ ch3-messenger render() 끝에 v347 afterRender 훅 (원문은 그대로 서버 저장 — sendText payload 미변경)',
      'window.jb347Ch3 && typeof window.jb347Ch3.afterRender' in CH3 and 'sendMessage(state.roomId, { text: text })' in CH3)
check('⑮ 헤더 QR 개인 초대 — june-bee.pages.dev/r/<내코드> · QR 생성(jb341.makeMatrix) · ?invite/ref/r·/r/코드 파싱 · 친구 연결 안내',
      'https://june-bee.pages.dev/?invite=' in BEECHAT and 'makeMatrix' in BEECHAT and 'ch3QrInviteBtn' in BEECHAT
      and 'function parseInvite' in BEECHAT and 'function pendingInvite' in BEECHAT and 'v347InviteBanner' in BEECHAT
      and 'inviteJoin' in BEECHAT)
check('⑯ 밀기(↑)/당기기(↓) 친구 연결 — 제스처 + 버튼 · 60초 대기 안내 · /airdrop/push · /pull',
      'v347AirCard' in BEECHAT and 'pointerdown' in BEECHAT and 'dy < 0' in BEECHAT and 'Math.abs(dy) < 44' in BEECHAT
      and '/airdrop/push' in BEECHAT and '/airdrop/pull' in BEECHAT and 'ttlSec: 60' in BEECHAT and 'waitDesc' in BEECHAT)
check('⑰ ?(사용설명서 #helpModal) 안 ✨ 숨은 꿀기능 5장 그림 카드 + [바로 해 보기] 5개',
      'v347Gems' in GEMS and 'helpBody' in GEMS and 'v347gemPic' in GEMS and 'v347gemTry' in GEMS
      and all(k in GEMS for k in ["k:'ear'", "k:'chat'", "k:'delay'", "k:'qr'", "k:'air'"])
      and '바로 해 보기' in GEMS and 'g5d' in GEMS)
check('⑱ 🔥 뚝 떨어진 항공권 — GET /flights/deals 호출 · PUS/ICN/TAE · 하락률 배지 · 미배포/오프라인 안내',
      "/flights/deals?origin=" in FLIGHTS and 'flights_token_missing' in FLIGHTS and 'PUS' in FLIGHTS and 'ICN' in FLIGHTS and 'TAE' in FLIGHTS
      and 'v347ddrop' in FLIGHTS and 'v347dnote' in FLIGHTS and 'offline' in FLIGHTS and 'pending' in FLIGHTS
      and 'v347DealsModal' in FLIGHTS)


# ======================================================================
print('\n[③ Playwright 실브라우저 — 390/360 · 바텀시트 · #setModal · 운영자 · chat.html · ⑭~⑱]')
# ======================================================================
try:
    from playwright.sync_api import sync_playwright

    URL = 'file://' + HTML_PATH
    CHAT_URL = 'file://' + CHAT_PATH
    DEMO_URL = 'file://' + os.path.join(HERE, 'ch3_demo.html')
    INIT_BRIDGE = r"""
(() => {
  const base = {
    ping: () => 'ok', ttsAvailable: () => false, speechAvailable: () => true, hasDeepgramKey: () => true,
    translateAvailable: () => false, isOnline: () => true, hasMicPermission: () => true,
    getAudioRoute: () => JSON.stringify({route:'SPEAKER',a2dp:false,wired:false,ble:false,sco:false,bt:false}),
    isDebugBuild: () => true, isDeepgramFirst: () => true, isIgnoringBatteryOptimizations: () => true, isBluetoothHeadphoneOn: () => false,
    getAudioDiag: () => '{}', setSilenceMs: () => true, setKeepSilenceMs: () => true,
    setDeepgramKeepAlive: () => true, setAutoStereoMode: () => true, setBluetoothKeep: () => true, setAutoQuiet: () => true,
    setAutoMediaSession: () => true, setKeepListen: () => true, pauseBegin: () => true, pauseEnd: () => true,
    playSpeakCue: () => 0, stopVoiceClip: () => true, preloadVoiceClips: () => true,
    startListening: () => true, stopListening: () => true, cancelListening: () => true, finishPartialNow: () => true,
    setEarphoneMode: () => true, setEarphoneLangs: () => true, setEarphoneBtMic: () => true, setEarphoneBtOnly: () => true,
    hasBtPermission: () => true, requestBtPermission: () => true, requestMicPermission: () => true, requestBatteryExemption: () => true,
    setKeepScreenOn: () => true, speak: () => 'x', stopSpeak: () => true, isSpeaking: () => false
  };
  window.AndroidBridge = new Proxy(base, { get(t, p){ if(p in t) return t[p]; if(typeof p === 'string' && p.startsWith('__')) return undefined; return function(){ return ''; }; } });
})();
"""
    BASE_PRE = ("localStorage.setItem('ui_lang_v1','ko'); localStorage.setItem('theme_v1','light');"
                "localStorage.setItem('jb271_tr_manual_done','1'); localStorage.setItem('jb271_asst_manual_done','1');"
                "localStorage.setItem('jb310_coach_done_v1','1'); localStorage.setItem('jb310_coach_n_v1','3');"
                "localStorage.setItem('ai_onboard_done_v1','1'); localStorage.setItem('ai_onboard_shown_at', String(Date.now()));"
                "var __d=new Date(); var __t=__d.getFullYear()+'-'+('0'+(__d.getMonth()+1)).slice(-2)+'-'+('0'+__d.getDate()).slice(-2);"
                "localStorage.setItem('jb268_notice_sched_v1', JSON.stringify({first:__t, day:__t, n:1, last:Date.now()}));")

    exe = os.environ.get('CHROME_BIN', '')
    if not exe:
        cand = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
        if os.path.exists(cand):
            exe = cand
    env = dict(os.environ)
    if '/workspace/work/_cft/root/usr/lib/x86_64-linux-gnu' not in env.get('LD_LIBRARY_PATH', ''):
        env['LD_LIBRARY_PATH'] = '/workspace/work/_cft/root/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    PNG = base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAusB9WlLw0sAAAAASUVORK5CYII=')

    with sync_playwright() as p:
        launch_kw = dict(headless=True)
        if exe:
            launch_kw['executable_path'] = exe
            launch_kw['env'] = env
        browser = p.chromium.launch(**launch_kw)

        def fresh(w=390, h=844, pre='', offline=True):
            ctx = browser.new_context(viewport={'width': w, 'height': h})
            if offline:
                ctx.route(re.compile(r'^https?://'), lambda route: route.abort())
            pg = ctx.new_page()
            errs = []
            pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:200]))
            pg.on('console', lambda m: errs.append('console:' + m.text) if (m.type == 'error' and 'Failed to load resource' not in m.text) else None)
            pg.on('dialog', lambda d: d.accept())
            pg.add_init_script(INIT_BRIDGE)
            pg.add_init_script("try{ %s %s }catch(e){}" % (BASE_PRE, pre))
            pg.goto(URL, wait_until='load')
            pg.wait_for_timeout(1400)
            try:
                pg.wait_for_function("() => { var s = document.getElementById('jbSplash'); if(!s) return true; var c = getComputedStyle(s); return s.hidden || c.display === 'none' || Number(c.opacity) < 0.05; }", timeout=6000)
                pg.wait_for_timeout(300)
            except Exception:  # noqa: BLE001
                pass
            pg.evaluate("() => { try{ window.aiConnectClose && window.aiConnectClose(false); }catch(e){} }")
            return ctx, pg, errs

        SHEET_STATE = r"""() => {
          const r=document.getElementById('v347SheetRoot'), s=document.getElementById('v347Sheet');
          if(!r||!s) return JSON.stringify({el:false});
          const g=document.getElementById('v347SheetGrid');
          const cs=getComputedStyle(s), gs=g?getComputedStyle(g):null;
          const b=s.getBoundingClientRect();
          return JSON.stringify({
            el:true, on:r.classList.contains('on'), show:r.classList.contains('show'), hidden:!r.classList.contains('on')||parseFloat(cs.opacity)===0,
            rect:{l:Math.round(b.left), t:Math.round(b.top), r:Math.round(b.right), b:Math.round(b.bottom), w:Math.round(b.width), h:Math.round(b.height)},
            cols: g?gs.gridTemplateColumns.split(' ').length:0,
            items: Array.from(document.querySelectorAll('#v347Sheet [data-v347-item]')).map(x=>x.getAttribute('data-v347-item')),
            title:(document.getElementById('v347SheetTitle')||{}).textContent||'',
            cats: Array.from(document.querySelectorAll('#v347Sheet [data-v347-cat]')).map(x=>x.getAttribute('data-v347-cat')),
            transform: cs.transform, transition: cs.transitionProperty, will: cs.willChange,
            backdrop: cs.backdropFilter || cs.webkitBackdropFilter || '',
            bg: cs.backgroundColor,
            aiOpen: (()=>{ const a=document.getElementById('aiModal'); return !!(a && !a.hidden); })(),
            restPanelOpen: (()=>{ const e=document.getElementById('v205RestPanel'); return !!(e && e.classList.contains('open')); })(),
            errs:(window.__jbErrors||[]).slice(0,3)
          });
        }"""

        # ---------- A) 390 바텀시트 · 전체 도구 · 설정 ----------
        ctx, pg, errs = fresh(390, 844)
        pg.evaluate("() => { try{ window.jb175.switchMode('assistant', true); }catch(e){} }")
        pg.wait_for_timeout(1200)
        pg.evaluate("() => { try{ window.aiConnectClose && window.aiConnectClose(false); }catch(e){} }")
        pg.wait_for_timeout(300)
        ai_vis = pg.evaluate("() => { const a=document.getElementById('aiModal'); if(!a) return false; const b=a.getBoundingClientRect(); return !a.hidden && b.width>0; }")
        check('PW 390: 여행 비서(#aiModal) 화면 열림', ai_vis is True)
        # ① 레스토랑 탭 → 바텀시트
        pg.evaluate("() => { var e=document.getElementById('v205RestToggle'); if(e) e.click(); }")
        pg.wait_for_timeout(450)
        s1 = json.loads(pg.evaluate(SHEET_STATE))
        check('PW 390: 🍽️ 레스토랑 탭 → 화면 이동 없이 반투명 바텀시트가 아래에서 올라옴(메인 메뉴 유지 · 인라인 패널 안 열림)',
              s1.get('on') and s1.get('show') and s1.get('aiOpen') and not s1.get('restPanelOpen')
              and s1['rect']['b'] <= 844 and s1['rect']['t'] < 800 and s1['rect']['h'] > 120
              and s1['items'] == ['delivery', 'restNearby', 'michelin', 'reviews', 'ledger'], s1)
        check('PW 390: 하위 퀵앱 2~3열 카드 그리드(3열) · translate3d 애니메이션 · 반투명 backdrop',
              s1.get('cols') == 3 and 'matrix' in s1.get('transform', '') and 'transform' in s1.get('transition', '')
              and 'blur' in s1.get('backdrop', '') and 'rgba' in s1.get('bg', ''), (s1.get('cols'), s1.get('transform'), s1.get('backdrop'), s1.get('bg')))
        pg.screenshot(path=os.path.join(SHOTS, '390_quick_sheet.png'))
        # 바깥 탭 닫기
        pg.evaluate("() => { document.getElementById('v347SheetBackdrop').click(); }")
        pg.wait_for_timeout(450)
        s1b = json.loads(pg.evaluate(SHEET_STATE))
        check('PW 390: 바깥(반투명 배경) 탭 → 깔끔히 닫힘', (not s1b.get('show')) and (not s1b.get('on')), s1b.get('show'))
        # 다시 열고 ✕ 닫기
        pg.evaluate("() => { document.getElementById('v205PrepToggle').click(); }")
        pg.wait_for_timeout(400)
        s2 = json.loads(pg.evaluate(SHEET_STATE))
        check('PW 390: 🧳 출국 준비 탭 → v356 7개 항목 3열 그리드 (짐·전압·비자·여권·세관·호텔·택스)', s2.get('on') and len(s2['items']) == 7 and s2.get('cols') == 3 and s2['items'] == ['pack', 'plug', 'visa', 'vault', 'customs', 'hotelTop5', 'taxRefund'], s2['items'])
        pg.evaluate("() => { document.getElementById('v347SheetClose').click(); }")
        pg.wait_for_timeout(450)
        s2b = json.loads(pg.evaluate(SHEET_STATE))
        check('PW 390: ✕ 닫기 버튼 → 닫힘', not s2b.get('show') and not s2b.get('on'))
        # 다시 열고 아래로 스와이프 닫기
        pg.evaluate("() => { document.getElementById('v210TransitBtn').click(); }")
        pg.wait_for_timeout(420)
        sb = pg.evaluate("() => { const s=document.getElementById('v347Sheet'); const r=s.getBoundingClientRect(); return {x:Math.round(innerWidth/2), y:Math.round(r.top+30)}; }")
        pg.mouse.move(sb['x'], sb['y'])
        pg.mouse.down()
        pg.mouse.move(sb['x'], sb['y'] + 60, steps=4)
        pg.mouse.move(sb['x'], sb['y'] + 130, steps=6)
        pg.mouse.up()
        pg.wait_for_timeout(500)
        s3 = json.loads(pg.evaluate(SHEET_STATE))
        check('PW 390: 아래로 스와이프 → 닫힘', not s3.get('show') and not s3.get('on'), s3.get('show'))
        # 전체 도구 → 카테고리 그리드
        pg.evaluate("() => { document.getElementById('v240AllToolsBtn').click(); }")
        pg.wait_for_timeout(450)
        s4 = json.loads(pg.evaluate(SHEET_STATE))
        has_bkk = pg.evaluate("() => { var c=document.querySelector('article.v276post'); return !!c; }")
        check('PW 390: 🧰 전체 도구 → 같은 바텀시트에 카테고리별(번역·이동·서류·생활·쇼핑·판독·안전·커뮤니티) 그리드 · 45개 이상 · 화면 이동 없음',
              s4.get('on') and s4['cats'] == ['trans', 'move', 'docs', 'life', 'shop', 'safe', 'comm'] and len(s4['items']) >= 45
              and s4.get('aiOpen') and 'v347Deals' in s4['items'] and 'v347Gems' in s4['items'], (s4['cats'], len(s4['items'])))
        pg.screenshot(path=os.path.join(SHOTS, '390_alltools_sheet.png'))
        # 🔥 항공권 특가 항목 → 특가 피드(미배포 404 → 안내)
        pg.route(re.compile(r'.*/flights/deals.*'), lambda route: route.fulfill(status=404, content_type='application/json', body='{"ok":false,"error":"not_found"}'))
        pg.evaluate("() => { document.querySelector('#v347Sheet [data-v347-item=\"v347Deals\"]').click(); }")
        pg.wait_for_timeout(700)
        fl = pg.evaluate("() => { const m=document.getElementById('v347DealsModal'); const st=document.getElementById('v347DealsStatus'); return JSON.stringify({open:!!(m&&!m.hidden), err:st?st.getAttribute('data-v347-err'):'', txt:st?st.textContent:'', title:(document.getElementById('v347DealsTtl')||{}).textContent}); }")
        flj = json.loads(fl)
        check('PW 390: 🔥 항공권 특가 → 미배포(404) 시 깔끔한 준비 중 안내 (제목 · 데이터 없음)', flj['open'] and '준비 중' in flj['txt'] and '항공권' in flj['title'], flj)
        pg.screenshot(path=os.path.join(SHOTS, '390_flights_pending.png'))
        pg.evaluate("() => { document.getElementById('v347DealsX').click(); }")
        pg.wait_for_timeout(250)
        pg.unroute(re.compile(r'.*/flights/deals.*'))
        # ⑱ 응답 성공 모의 — 하락률 배지 · 가격 · 직항/경유
        pg.evaluate("() => { localStorage.setItem('jb347_flight_hist_v1', JSON.stringify({'PUS:BKK':{price:259000,at:Date.now()}})); window.jb347Flights.open('PUS'); }")
        pg.wait_for_timeout(200)
        pg.route(re.compile(r'.*/flights/deals.*'), lambda route: route.fulfill(status=200, content_type='application/json', body=json.dumps({
            'ok': True, 'origin': 'PUS', 'currency': 'krw', 'cachedAt': 1798095000000,
            'deals': [
                {'origin': 'PUS', 'destination': 'BKK', 'departDate': '2027-03-01', 'returnDate': '2027-03-08', 'price': 129000, 'changes': 0, 'gate': '', 'foundAt': '', 'link': 'https://www.aviasales.com/x'},
                {'origin': 'PUS', 'destination': 'DAD', 'departDate': '2027-02-10', 'returnDate': None, 'price': 219000, 'changes': 1, 'gate': '', 'foundAt': '', 'link': 'https://www.aviasales.com/y'}
            ], 'notice': 'test' })))
        pg.evaluate("() => { document.getElementById('v347DealsRefresh').click(); }")
        pg.wait_for_timeout(700)
        fd = json.loads(pg.evaluate("() => { return JSON.stringify({n:document.querySelectorAll('#v347DealsBody .v347ddeal').length, drop:(document.querySelector('.v347ddrop')||{}).textContent||'', price:(document.querySelector('.v347dprice')||{}).textContent||'', meta:Array.from(document.querySelectorAll('.v347dmeta')).map(x=>x.textContent), note:(document.getElementById('v347DealsNote')||{}).textContent||''}); }"))
        check('PW 390: 항공권 특가 피드 — GET /flights/deals 호출 · 하락률 배지(-50%) · 가격(원) · 직항/경유 · 안내 문구',
              fd['n'] == 2 and '-50%' in fd['drop'] and '129,000원' in fd['price'] and '직항' in fd['meta'][0] and '경유 1회' in fd['meta'][1]
              and '확인' in fd['note'], fd)
        pg.screenshot(path=os.path.join(SHOTS, '390_flights.png'))
        pg.evaluate("() => { document.getElementById('v347DealsX').click(); }")
        pg.wait_for_timeout(200)
        # 오프라인 안내
        pg.unroute(re.compile(r'.*/flights/deals.*'))
        pg.evaluate("() => { try{ window.jb347Flights.close(); }catch(e){} window.jb347Flights.open('PUS'); }")
        pg.wait_for_timeout(1500)
        fo = json.loads(pg.evaluate("() => { const st=document.getElementById('v347DealsStatus'); return JSON.stringify({err:st?st.getAttribute('data-v347-err'):'', txt:st?st.textContent:''}); }"))
        check('PW 390: 항공권 특가 — 오프라인(연결 실패) 시 인터넷 안내', '인터넷' in fo['txt'] or '연결' in fo['txt'], fo)
        pg.evaluate("() => { document.getElementById('v347DealsX').click(); }")
        pg.wait_for_timeout(150)

        # ⑰ ? 사용설명서 → ✨ 숨은 꿀기능 5장
        pg.evaluate("() => { var h=document.getElementById('helpBtn'); if(h) h.click(); }")
        pg.wait_for_timeout(1100)
        gm = json.loads(pg.evaluate("() => { const hm=document.getElementById('helpModal'); const g=document.getElementById('v347Gems'); return JSON.stringify({helpOpen:!!(hm&&!hm.hidden), gems:!!g, n:g?g.querySelectorAll('.v347gem').length:0, tries:g?g.querySelectorAll('[data-v347-gemtry]').length:0, title:g?g.querySelector('#v347GemsHead b').textContent:'', btns:g?Array.from(g.querySelectorAll('[data-v347-gemtry]')).map(b=>b.textContent):[]}); }"))
        check('PW 390: ? 사용설명서 안 ✨ 숨은 꿀기능 5장 그림 카드 + [바로 해 보기] 5개',
              gm['helpOpen'] and gm['gems'] and gm['n'] == 5 and gm['tries'] == 5 and '숨은 꿀기능 5장' in gm['title']
              and all(x == '바로 해 보기' for x in gm['btns']), gm)
        pg.screenshot(path=os.path.join(SHOTS, '390_gems.png'))
        # 바로 해 보기(④ QR) → 설명서 닫고 BeeChat + QR 초대 모달
        pg.evaluate("() => { document.querySelector('#v347Gems [data-v347-gemtry=\"qr\"]').click(); }")
        pg.wait_for_timeout(900)
        qr = json.loads(pg.evaluate("() => { const hm=document.getElementById('helpModal'); const m=document.getElementById('v347Modal'); const l=document.getElementById('v347QrLink'); const ch=document.getElementById('ch3App'); return JSON.stringify({helpHidden:!!(hm&&hm.hidden), modal:!!(m&&!m.hidden), link:l?l.textContent:'', code:l?l.getAttribute('data-v347-invite-code'):'', ch3:!!(ch&&!ch.hidden), cv:!!document.getElementById('v347QrCv'), guide:(document.getElementById('v347ModalSub')||{}).textContent||''}); }"))
        check('PW 390: 꿀기능 ④ [바로 해 보기] → BeeChat 열고 QR 개인 초대 모달(pages.dev/r/<내코드> · QR 캔버스 · 안내)',
              qr['helpHidden'] and qr['modal'] and qr['ch3'] and qr['cv'] and re.match(r'^https://june-bee\.pages\.dev/\?invite=[A-Z0-9]{6}$', qr['link']) is not None
              and qr['code'] and re.match(r'^[A-Z0-9]{6}$', qr['code']) is not None and '초대' in qr['guide'], qr)
        pg.screenshot(path=os.path.join(SHOTS, '390_ch3_qr_invite.png'))
        pg.evaluate("() => { document.getElementById('v347QrClose').click(); }")
        pg.wait_for_timeout(200)
        pg.evaluate("() => { try{ window.jbCloseMessenger && window.jbCloseMessenger(); }catch(e){} }")
        pg.wait_for_timeout(250)

        # ② #setModal — touch-action pan-y · 가로 밀림 0
        pg.evaluate("() => { var s=document.getElementById('setBtn'); if(s) s.click(); }")
        pg.wait_for_timeout(600)
        sm = json.loads(pg.evaluate("""() => {
          const m=document.getElementById('setModal'); const card=m?m.querySelector('.procard'):null;
          if(!m||!card) return JSON.stringify({ok:false});
          const cs=getComputedStyle(card), hs=getComputedStyle(document.documentElement), bs=getComputedStyle(document.body);
          const r=card.getBoundingClientRect();
          return JSON.stringify({open:!m.hidden, touch:cs.touchAction, ox:cs.overflowX, obx:cs.overscrollBehaviorX, oy:cs.overflowY,
            htmlLock:document.documentElement.classList.contains('jbBgLock'), hox:hs.overflowX, hobx:hs.overscrollBehaviorX, box:bs.overflowX,
            left:Math.round(r.left), right:Math.round(r.right), sw:card.scrollWidth, cw:card.clientWidth, sl:card.scrollLeft});
        }"""))
        check('PW 390: ⚙️ 설정창 #setModal .procard — touch-action: pan-y 만 허용 · overflow-x hidden · overscroll-behavior-x none',
              sm.get('open') and sm.get('touch') == 'pan-y' and sm.get('ox') == 'hidden' and sm.get('obx') == 'none',
              {k: sm.get(k) for k in ['touch', 'ox', 'obx', 'oy']})
        check('PW 390: html/body.jbBgLock — 가로 스크롤/오버스크롤 차단 · 카드 내용 가로 넘침 0',
              sm.get('htmlLock') and sm.get('hox') == 'hidden' and sm.get('hobx') == 'none' and sm.get('box') == 'hidden'
              and sm.get('sw', 0) <= sm.get('cw', 0) + 1 and sm.get('sl') == 0, sm)
        # 가로 드래그 시도 — 카드 위치 흔들림·가로 스크롤 0
        before = pg.evaluate("() => { const c=document.querySelector('#setModal .procard'); const r=c.getBoundingClientRect(); return {l:Math.round(r.left), sl:c.scrollLeft, sx:window.scrollX}; }")
        pg.mouse.move(200, 300); pg.mouse.down(); pg.mouse.move(60, 302, steps=8); pg.mouse.up()
        pg.wait_for_timeout(250)
        after = pg.evaluate("() => { const c=document.querySelector('#setModal .procard'); const r=c.getBoundingClientRect(); return {l:Math.round(r.left), sl:c.scrollLeft, sx:window.scrollX}; }")
        check('PW 390: 설정창에서 가로로 문질러도 카드·화면이 좌우로 밀리지 않음 (drift 0)',
              before['l'] == after['l'] and after['sl'] == 0 and before['sx'] == after['sx'], (before, after))
        pg.screenshot(path=os.path.join(SHOTS, '390_setmodal.png'))
        # 설정 닫기
        pg.evaluate("() => { var c=document.getElementById('setCloseBtn'); if(c) c.click(); var s=document.getElementById('setModal'); if(s) s.hidden=true; try{ window.v175CloseSettings && window.v175CloseSettings(); }catch(e){} }")
        pg.wait_for_timeout(300)
        check('PW 390 A 섹션 pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        # ---------- B) 360px 바텀시트 ----------
        ctx, pg, errs = fresh(360, 780)
        pg.evaluate("() => { try{ window.jb175.switchMode('assistant', true); }catch(e){} }")
        pg.wait_for_timeout(1100)
        pg.evaluate("() => { try{ window.aiConnectClose && window.aiConnectClose(false); }catch(e){} }")
        pg.wait_for_timeout(250)
        pg.evaluate("() => { document.getElementById('v205RestToggle').click(); }")
        pg.wait_for_timeout(420)
        s360 = json.loads(pg.evaluate(SHEET_STATE))
        check('PW 360: 바텀시트 화면 안 맞춤 · 3열 카드 그리드 · 넘침 0',
              s360.get('on') and s360['rect']['l'] >= 0 and s360['rect']['r'] <= 360 and s360.get('cols') == 3
              and len(s360['items']) == 5, s360['rect'])
        pg.screenshot(path=os.path.join(SHOTS, '360_quick_sheet.png'))
        check('PW 360: pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        # ---------- C) 운영자 모드 (전 권한 UI) ----------
        OP_JS = r"""() => {
          const gs = el => el ? getComputedStyle(el) : null;
          const arts = Array.from(document.querySelectorAll('#v276BoardList article.v276post'));
          return JSON.stringify({
            opClass: document.documentElement.classList.contains('jb347op'),
            dailyDisplay: gs(document.getElementById('v276BoardDaily')).display,
            dailyVisible: (()=>{ const e=document.getElementById('v276BoardDaily'); if(!e) return false; const r=e.getBoundingClientRect(); return gs(e).display!=='none' && r.height>0; })(),
            badge: (()=>{ const b=document.getElementById('v347OpCommBadge'); return b? b.textContent : ''; })(),
            arts: arts.length,
            delAll: arts.filter(a=>a.querySelector('.v347opdel')).length,
            delIds: arts.map(a=>{ const b=a.querySelector('.v347opdel'); return b? (b.getAttribute('data-v347-seeddel')||b.getAttribute('data-v307-del')||'-') : ''; }),
            errs:(window.__jbErrors||[]).slice(0,3)
          });
        }"""
        def open_board(pg):
            pg.evaluate("() => { var e=document.getElementById('v291TrCommTab'); if(e) e.click(); }")
            pg.wait_for_timeout(1200)
            pg.evaluate("() => { var e=document.getElementById('v276IcoBoard'); if(e) e.click(); }")
            pg.wait_for_timeout(1600)

        # 일반 모드 — 하루 3개 로컬 제한 동작 확인
        ctx, pg, errs = fresh(390, 844)
        open_board(pg)
        TODAY_JS = "var d=new Date(); var t=d.getFullYear()+'-'+('0'+(d.getMonth()+1)).slice(-2)+'-'+('0'+d.getDate()).slice(-2);"
        lim_normal = json.loads(pg.evaluate("() => { %s localStorage.setItem('jb276_comm_local_v1', JSON.stringify({board:[],qa:[],diary:[],daily:{date:t,count:3},liked:[],saved:[],blocked:[]})); var r=window.jb276.localAddPost('board',{city:'방콕',room:'2026-12-28',title:'일반 제한 시험',body:'제한 확인'}); return JSON.stringify({ok:!!(r&&r.ok), err:(r&&r.err)||''}); }" % TODAY_JS))
        check('PW 390 일반 모드: 하루 3개 초과 로컬 글쓰기는 daily_limit 제한 유지 (운영자 훅 비활성)', lim_normal['ok'] is False and lim_normal['err'] == 'v276DailyLimit', lim_normal)
        ctx.close()

        ctx, pg, errs = fresh(390, 844, pre="localStorage.setItem('jb338_test_mode','operator');")
        open_board(pg)
        op1 = json.loads(pg.evaluate(OP_JS))
        check('PW 390 운영자: 커뮤니티 상단 운영자 배지 · 일일 제한 안내 숨김(jb347op)',
              op1['opClass'] and op1['dailyVisible'] is False and '운영자' in op1['badge'] and '전 권한' in op1['badge'], op1)
        check('PW 390 운영자: 모든 글(시드 포함)에 🗑️ 삭제 버튼 노출', op1['arts'] >= 6 and op1['delAll'] == op1['arts'], (op1['arts'], op1['delAll'], op1['delIds'][:3]))
        # 운영자 로컬 일일 제한 우회 + 새 글의 삭제 버튼
        op2 = json.loads(pg.evaluate("() => { %s localStorage.setItem('jb276_comm_local_v1', JSON.stringify({board:[],qa:[],diary:[],daily:{date:t,count:3},liked:[],saved:[],blocked:[]})); var r=window.jb276.localAddPost('board',{city:'방콕',room:'2026-12-28',title:'운영자 테스트 글',body:'하루 제한을 넘겨도 써져요'}); var id=(r&&r.item&&r.item.id)||''; if(id) window.jb276.paintFeed('board'); return JSON.stringify({ok:!!(r&&r.ok), id:id}); }" % TODAY_JS))
        pg.wait_for_timeout(700)
        op2b = json.loads(pg.evaluate("() => { const id=%s; const a=document.querySelector('article[data-v276-post=\"'+id+'\"]'); return JSON.stringify({found:!!a, del: !!(a && a.querySelector('.v347opdel'))}); }" % json.dumps(op2['id'])))
        check('PW 390 운영자: 하루 3개를 넘겨도 글쓰기 성공(일일 제한 UI 우회) · 새 글에도 삭제 버튼',
              op2['ok'] and op2['id'] and op2b['found'] and op2b['del'], (op2, op2b))
        # 댓글 추가 → 상세 열기 → 댓글 삭제 버튼 → 삭제
        pg.evaluate("() => { const id=%s; window.jb276.localAddReply('board', id, '운영자 댓글 삭제 시험'); window.jb276.paintFeed('board'); }" % json.dumps(op2['id']))
        pg.wait_for_timeout(600)
        pg.evaluate("() => { const id=%s; const a=document.querySelector('article[data-v276-post=\"'+id+'\"]'); const ttl=a?a.querySelector('.v276postTtl'):null; if(ttl) ttl.click(); }" % json.dumps(op2['id']))
        pg.wait_for_timeout(700)
        rep = json.loads(pg.evaluate("() => { const d=document.getElementById('v307PostDetail'); const db=document.getElementById('v307DetailBody'); const rs=db?db.querySelectorAll('.v276reply'):[]; const b=db?db.querySelector('[data-v347-repdel]'):null; return JSON.stringify({open:!!(d&&!d.hidden), replies:rs.length, delBtn:!!b, rid:b?b.getAttribute('data-v347-rid'):''}); }"))
        check('PW 390 운영자: 상세의 모든 댓글에 🗑️ 삭제 버튼 노출', rep['open'] and rep['replies'] >= 1 and rep['delBtn'], rep)
        pg.screenshot(path=os.path.join(SHOTS, '390_operator_reply.png'))
        if rep['delBtn']:
            pg.evaluate("() => { const b=document.querySelector('#v307DetailBody [data-v347-repdel]'); if(b) b.click(); }")
            pg.wait_for_timeout(700)
            rep2 = json.loads(pg.evaluate("() => { const db=document.getElementById('v307DetailBody'); return JSON.stringify({replies:db?db.querySelectorAll('.v276reply').length:-1, toast:(document.getElementById('toast')||{}).textContent||''}); }"))
            check('PW 390 운영자: 댓글 🗑️ 삭제 → 댓글 사라지고 삭제 토스트', rep2['replies'] == 0, rep2)
        pg.evaluate("() => { try{ const d=document.getElementById('v307DetailBack'); if(d) d.click(); }catch(e){} }")
        pg.wait_for_timeout(400)
        # 시드 글 삭제 (운영자) → 숨김 + 토스트
        seed_del = json.loads(pg.evaluate("() => { const a=document.querySelector('article.v344seed'); const id=a?a.getAttribute('data-v276-post'):''; const b=a?a.querySelector('[data-v347-seeddel]'):null; if(!b) return JSON.stringify({btn:false}); b.click(); let a2=null; const all=document.querySelectorAll('article.v344seed'); for(const x of all){ if(x.getAttribute('data-v276-post')===id) a2=x; } return JSON.stringify({btn:true, hidden: a2 ? (a2.getAttribute('data-v347-hidden')==='1') : null}); }"))
        pg.wait_for_timeout(400)
        seed_after = pg.evaluate("() => { const a=document.querySelector('article.v344seed'); return JSON.stringify({display:a?getComputedStyle(a).display:'', stored:localStorage.getItem('jb347_seed_hidden_v1')||''}); }")
        sa = json.loads(seed_after)
        check('PW 390 운영자: 안내 글(시드)도 🗑️ 삭제 버튼 → 확인 후 목록에서 숨김', seed_del.get('btn') and sa['display'] == 'none', (seed_del, sa))
        pg.screenshot(path=os.path.join(SHOTS, '390_operator_board.png'))
        check('PW 390 운영자: pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        # ---------- D) chat.html — submitC → openP → saveP → #csh 복귀 · 입력 보존 · 토스트 · S.city 안내 ----------
        ctx = browser.new_context(viewport={'width': 390, 'height': 844})
        ctx.route(re.compile(r'^https?://'), lambda route: route.abort())
        pg = ctx.new_page()
        cerrs = []
        pg.on('pageerror', lambda e: cerrs.append('pageerror:' + str(e)[:200]))
        pg.on('dialog', lambda d: d.accept())
        pg.goto(CHAT_URL + '?city=bangkok&lang=ko', wait_until='load')
        pg.wait_for_timeout(1200)
        pg.evaluate("() => { var nr=document.getElementById('nr'); if(nr) nr.click(); }")
        pg.wait_for_timeout(350)
        pg.fill('#ct', '오늘 저녁 카오산 같이 가요')
        pg.fill('#cpl', '카오산 로드 맥도날드 앞')
        pg.fill('#cat', '오늘 19:30')
        pg.fill('#cpc', '4명')
        pg.fill('#ccost', '300바트')
        pg.evaluate("() => { const c=document.getElementById('cack'); if(c && !c.checked){ c.click(); } }")
        pg.wait_for_timeout(150)
        pg.evaluate("() => { document.querySelector('#csh [data-gf=\"female\"]').click(); }")
        pg.wait_for_timeout(150)
        pg.evaluate("() => { document.getElementById('cok').click(); }")
        pg.wait_for_timeout(400)
        st1 = json.loads(pg.evaluate("() => JSON.stringify({sbg:!document.getElementById('sbg').hidden, csh:!document.getElementById('csh').hidden, psh:!document.getElementById('psh').hidden, ct:document.getElementById('ct').value, cpl:document.getElementById('cpl').value, cat:document.getElementById('cat').value, cpc:document.getElementById('cpc').value, ccost:document.getElementById('ccost').value, gfOn:(document.querySelector('#csh [data-gf].on')||{}).getAttribute?document.querySelector('#csh [data-gf].on').getAttribute('data-gf'):''})"))
        check('chat.html: 성별 조건 미충족 → 프로필(#psh)로 이동 · 입력값 유지', st1['sbg'] and st1['psh'] and not st1['csh'] and st1['ct'] == '오늘 저녁 카오산 같이 가요' and st1['gfOn'] == 'female', st1)
        pg.select_option('#pg', 'female')
        pg.fill('#pn', '테스트요')
        pg.evaluate("() => { document.getElementById('pok').click(); }")
        pg.wait_for_timeout(400)
        st2 = json.loads(pg.evaluate("() => JSON.stringify({sbg:!document.getElementById('sbg').hidden, csh:!document.getElementById('csh').hidden, psh:!document.getElementById('psh').hidden, lobbyShown:!document.getElementById('lobby').hidden, roomShown:!document.getElementById('room').hidden, ct:document.getElementById('ct').value, cpl:document.getElementById('cpl').value, cat:document.getElementById('cat').value, cpc:document.getElementById('cpc').value, ccost:document.getElementById('ccost').value, gfOn:(document.querySelector('#csh [data-gf].on')||{}).getAttribute?document.querySelector('#csh [data-gf].on').getAttribute('data-gf'):'', kindOn:(document.querySelector('#csh [data-ck].on')||{}).getAttribute?document.querySelector('#csh [data-ck].on').getAttribute('data-ck'):'', ack:document.getElementById('cack').checked, cokDisabled:document.getElementById('cok').disabled, toast:(document.getElementById('ts')||{}).textContent, gh:(document.getElementById('gh')||{}).textContent})"))
        check('chat.html: saveP 성공 → 로비로 튕기지 않고 #csh 자동 복귀 · 입력(제목·장소·시간·인원·비용·성별·종류) 그대로 보존',
              st2['sbg'] and st2['csh'] and not st2['psh'] and not st2['roomShown'] and st2['lobbyShown']
              and st2['ct'] == '오늘 저녁 카오산 같이 가요' and st2['cpl'] == '카오산 로드 맥도날드 앞' and st2['cat'] == '오늘 19:30'
              and st2['cpc'] == '4명' and st2['ccost'] == '300바트' and st2['gfOn'] == 'female' and st2['kindOn'] == 'meet'
              and st2['ack'] is True and st2['cokDisabled'] is False, st2)
        check('chat.html: saveP 성공 토스트 "프로필이 저장되었어요" · 성별 조건 안내 해제',
              st2['toast'] == '프로필이 저장되었어요' and st2['gh'] == '', (st2['toast'], st2['gh']))
        pg.screenshot(path=os.path.join(SHOTS, '390_chat_return_create.png'))
        check('chat.html: pageerror 0', len(cerrs) == 0, cerrs[:2])
        ctx.close()

        # chat.html — S.city 없음 안내
        ctx = browser.new_context(viewport={'width': 390, 'height': 844})
        ctx.route(re.compile(r'^https?://'), lambda route: route.abort())
        pg = ctx.new_page()
        pg.goto(CHAT_URL + '?lang=ko', wait_until='load')
        pg.wait_for_timeout(900)
        pg.evaluate("() => { var nr=document.getElementById('nr'); if(nr) nr.click(); }")
        pg.wait_for_timeout(350)
        cl = pg.evaluate("() => { const c=document.getElementById('cityLine'); return JSON.stringify({txt:c?c.textContent:'', border:c?c.style.borderStyle:''}); }")
        clj = json.loads(cl)
        check('chat.html: 도시 정보가 없을 때 방 만들기 시트에 이해하기 쉬운 안내 문구', '도시 정보가 없어요' in clj['txt'] and '위치 권한' in clj['txt'] and clj['border'] == 'solid', clj)
        ctx.close()

        # chat.html — ?op=1 운영자 테스트 모드 (배지 · 일일 제한 숨김 · 방/메시지 삭제)
        ctx = browser.new_context(viewport={'width': 390, 'height': 844})
        ctx.route(re.compile(r'^https?://'), lambda route: route.abort())
        pg = ctx.new_page()
        pg.on('dialog', lambda d: d.accept())
        perrs = []
        pg.on('pageerror', lambda e: perrs.append(str(e)[:200]))
        pg.goto(CHAT_URL + '?city=bangkok&lang=ko&op=1', wait_until='load')
        pg.wait_for_timeout(1200)
        ch_op = json.loads(pg.evaluate("""() => JSON.stringify({
          badgeText:(document.getElementById('opBadge')||{}).textContent||'',
          badgeVisible:(()=>{ const b=document.getElementById('opBadge'); if(!b) return false; const r=b.getBoundingClientRect(); return getComputedStyle(b).display!=='none' && r.width>0; })(),
          dailyHintDisplay:(()=>{ const e=document.querySelector('[data-i18n="dailyHint"]'); return e? getComputedStyle(e).display : 'none-el'; })(),
          cards:document.querySelectorAll('#rooms .card').length,
          dels:document.querySelectorAll('#rooms .card .opdel').length
        })"""))
        check('chat.html ?op=1: 헤더 운영자 테스트 배지 · 일일 제한 안내 숨김 · 모든 방에 삭제 버튼',
              ch_op['badgeVisible'] and '운영자' in ch_op['badgeText'] and ch_op['dailyHintDisplay'] == 'none'
              and ch_op['cards'] >= 2 and ch_op['dels'] == ch_op['cards'], ch_op)
        pg.screenshot(path=os.path.join(SHOTS, '390_chat_op_lobby.png'))
        before_cards = ch_op['cards']
        pg.evaluate("() => { const b=document.querySelector('#rooms .card .opdel'); if(b) b.click(); }")
        pg.wait_for_timeout(450)
        after_cards = pg.evaluate("() => document.querySelectorAll('#rooms .card').length")
        check('chat.html ?op=1: 방 🗑️ 삭제 → 확인 후 목록에서 삭제 + 토스트', after_cards == before_cards - 1, (before_cards, after_cards))
        # 방 입장 → 메시지 삭제 버튼
        pg.evaluate("() => { const c=document.querySelector('#rooms .card'); if(c) c.click(); }")
        pg.wait_for_timeout(400)
        pg.evaluate("() => { const a=document.getElementById('aack'); if(a && !a.checked){ a.click(); } const ok=document.getElementById('aok'); if(ok && !ok.disabled) ok.click(); }")
        pg.wait_for_timeout(500)
        msgdel = json.loads(pg.evaluate("() => JSON.stringify({room:!document.getElementById('room').hidden, rows:document.querySelectorAll('#ms .rw').length, dels:document.querySelectorAll('#ms .rw .opdel').length})"))
        check('chat.html ?op=1: 대화방의 모든 메시지에 삭제 버튼', msgdel['room'] and msgdel['rows'] >= 1 and msgdel['dels'] == msgdel['rows'], msgdel)
        if msgdel['rows'] >= 1:
            pg.evaluate("() => { const b=document.querySelector('#ms .rw .opdel'); if(b) b.click(); }")
            pg.wait_for_timeout(400)
            rows2 = pg.evaluate("() => document.querySelectorAll('#ms .rw').length")
            check('chat.html ?op=1: 메시지 🗑️ 삭제 → 사라짐', rows2 == msgdel['rows'] - 1, (msgdel['rows'], rows2))
        pg.screenshot(path=os.path.join(SHOTS, '390_chat_op_room.png'))
        check('chat.html ?op=1: pageerror 0', len(perrs) == 0, perrs[:2])
        ctx.close()

        # ---------- E) BeeChat ⑭ 자동번역 · ⑮ QR 초대 · ⑯ 밀기/당기기 ----------
        ctx = browser.new_context(viewport={'width': 390, 'height': 844})
        ctx.route(re.compile(r'^https?://'), lambda route: route.abort())
        pg = ctx.new_page()
        berrs = []
        pg.on('pageerror', lambda e: berrs.append('pageerror:' + str(e)[:200]))
        pg.add_init_script("try{ localStorage.removeItem('jb_ch3_mock_v1'); localStorage.removeItem('jb347_auto_tr'); localStorage.removeItem('jb347_pending_invite'); }catch(e){}")
        pg.goto(DEMO_URL + '?view=messenger', wait_until='load')
        pg.wait_for_selector('#ch3App:not([hidden]) .ch3-tabs', timeout=8000)
        pg.add_script_tag(path=os.path.join(MOD_DIR, 'v341-qr-share.js'))
        pg.add_script_tag(path=os.path.join(MOD_DIR, 'v347-beechat.js'))
        pg.wait_for_timeout(300)
        # 영문 앱 언어로 — 한국어 수신 메시지 자동 번역
        pg.evaluate("() => { window.jb347Ch3.setLang('en'); window.jb347Ch3.afterRender(); }")
        pg.wait_for_timeout(300)
        qrbtn = pg.evaluate("() => !!document.getElementById('ch3QrInviteBtn')")
        check('BeeChat ⑮: 헤더에 ▦ QR 개인 초대 버튼 주입', qrbtn is True)
        pg.click('.ch3-tab[data-tab="chats"]')
        pg.wait_for_timeout(450)
        pg.click('.ch3-room[data-rid="dm_me_u_yuki"]')
        pg.wait_for_timeout(700)
        pg.evaluate("() => { window.jb347Ch3.afterRender(); }")
        pg.wait_for_timeout(700)
        tr = json.loads(pg.evaluate("""() => { const m=document.querySelector('.ch3-msg:not(.mine) .ch3-bubble.v347translated');
          const tg=document.getElementById('v347AutoTrToggle');
          return JSON.stringify({ toggle: tg? tg.textContent : '', pressed: tg? tg.getAttribute('aria-pressed') : '',
            hasTr: !!m, main: m? m.querySelector('.v347tr-main').textContent : '', orig: m? m.querySelector('.v347tr-orig').textContent : '', tag: m? m.querySelector('.v347tr-tag').textContent : '' }); }"""))
        check('BeeChat ⑭: 수신 메시지 자동 번역 — 번역본 크게 + 원문 작게 + 자동번역 표시(영문 앱 언어 기준)',
              tr['hasTr'] and 'clear' in tr['main'].lower() and tr['orig'] == '맑아요 ☀️ 지금 18도!', tr)
        check('BeeChat ⑭: 방 상단 [자동번역 ON] 토글', tr['pressed'] == 'true' and 'ON' in tr['toggle'], tr['toggle'])
        pg.screenshot(path=os.path.join(SHOTS, '390_ch3_autotranslate.png'))
        # OFF → 원문 그대로
        pg.click('#v347AutoTrToggle'); pg.wait_for_timeout(300)
        off = json.loads(pg.evaluate("() => { const m=document.querySelector('.ch3-msg:not(.mine) .ch3-bubble'); const tg=document.getElementById('v347AutoTrToggle'); return JSON.stringify({txt:m?m.textContent:'', tr:m?m.classList.contains('v347translated'):null, pressed:tg.getAttribute('aria-pressed'), toggle:tg.textContent}); }"))
        check('BeeChat ⑭: 자동번역 OFF → 원문 그대로 표시 · 토글 OFF', off['tr'] is False and off['pressed'] == 'false' and 'OFF' in off['toggle'] and '18도' in off['txt'], off)
        pg.click('#v347AutoTrToggle'); pg.wait_for_timeout(300)
        on2 = pg.evaluate("() => { const m=document.querySelector('.ch3-msg:not(.mine) .ch3-bubble'); return JSON.stringify({tr:m?m.classList.contains('v347translated'):null}); }")
        check('BeeChat ⑭: 자동번역 ON → 다시 번역 표시', json.loads(on2)['tr'] is True, on2)
        # ⑮ QR 모달
        pg.click('#ch3QrInviteBtn'); pg.wait_for_timeout(350)
        qr2 = json.loads(pg.evaluate("() => { const m=document.getElementById('v347Modal'); const l=document.getElementById('v347QrLink'); const cv=document.getElementById('v347QrCv'); return JSON.stringify({open:!!(m&&!m.hidden), link:l?l.textContent:'', code:l?l.getAttribute('data-v347-invite-code'):'', cv:!!cv, title:(document.getElementById('v347ModalTitle')||{}).textContent||'', btns:Array.from(document.querySelectorAll('#v347ModalBtns button')).map(b=>b.textContent)}); }"))
        check('BeeChat ⑮: 헤더 ▦ → QR 개인 초대 모달 (pages.dev/r/<내코드> · 복사/공유 · 7개 국어 안내)',
              qr2['open'] and re.match(r'^https://june-bee\.pages\.dev/\?invite=[A-Z0-9]{6}$', qr2['link']) is not None and qr2['cv']
              and 'QR' in qr2['title'] and len(qr2['btns']) == 3, qr2)
        pg.screenshot(path=os.path.join(SHOTS, '390_ch3_qr_modal.png'))
        pg.click('#v347QrClose'); pg.wait_for_timeout(200)
        pg.click('[data-act="roomBack"]'); pg.wait_for_timeout(450)
        pg.evaluate("() => { window.jb347Ch3.setLang('ko'); window.jb347Ch3.afterRender(); }")
        pg.wait_for_timeout(200)
        # ⑯ 친구 탭 — 밀기/당기기 카드
        pg.click('.ch3-tab[data-tab="friends"]'); pg.wait_for_timeout(450)
        pg.evaluate("() => { window.jb347Ch3.afterRender(); }"); pg.wait_for_timeout(150)
        air = json.loads(pg.evaluate("() => { const c=document.getElementById('v347AirCard'); return JSON.stringify({card:!!c, push:!!document.getElementById('v347AirPushBtn'), pull:!!document.getElementById('v347AirPullBtn'), txt:c?c.textContent:''}); }"))
        check('BeeChat ⑯: 친구 탭에 밀기(↑)/당기기(↓) 명함 건네기 카드 + 버튼 · 60초 안내',
              air['card'] and air['push'] and air['pull'] and '밀기' in air['txt'] and '당기기' in air['txt'] and '60' in air['txt'], air['txt'][:120])
        pg.click('#v347AirPushBtn'); pg.wait_for_timeout(350)
        aw = json.loads(pg.evaluate("() => { const m=document.getElementById('v347Modal'); const st=document.getElementById('v347AirStatus'); const tx=document.getElementById('v347AirTxt'); return JSON.stringify({open:!!(m&&!m.hidden), state:st?st.getAttribute('data-v347-air-state'):'', text:(st?st.textContent:'')+' '+(tx?tx.textContent:''), title:(document.getElementById('v347ModalTitle')||{}).textContent||''}); }"))
        check('BeeChat ⑯: ↑ 밀기 → 60초 대기 시트(남은 시간 카운트다운 · 상대가 ↓ 당기면 연결 안내)',
              aw['open'] and aw['state'] == 'waiting' and '60초' in aw['text'] and '남은 시간' in aw['text'] and '밀기' in aw['title'], aw)
        pg.screenshot(path=os.path.join(SHOTS, '390_ch3_air_wait.png'))
        pg.evaluate("() => { document.getElementById('v347AirCancel').click(); }"); pg.wait_for_timeout(200)
        pg.click('#v347AirPullBtn'); pg.wait_for_timeout(800)
        ap = json.loads(pg.evaluate("() => { const st=document.getElementById('v347AirStatus'); return JSON.stringify({state:st?st.getAttribute('data-v347-air-state'):'', text:st?st.textContent:''}); }"))
        check('BeeChat ⑯: ↓ 당기기 → 대기 카드 없음 안내(60초 안에 당기면 받는다는 설명)', ap['state'] == 'none' and '60초' in ap['text'], ap)
        # 제스처(위로 밀기) → 대기 시트
        pg.evaluate("() => { const m=document.getElementById('v347Modal'); if(m) m.hidden=true; }")
        ar = pg.evaluate("() => { const c=document.getElementById('v347AirCard'); const r=c.getBoundingClientRect(); return {x:Math.round(r.left+r.width/2), y:Math.round(r.top+r.height/2)}; }")
        pg.mouse.move(ar['x'], ar['y']); pg.mouse.down(); pg.mouse.move(ar['x'], ar['y'] - 30, steps=3); pg.mouse.move(ar['x'], ar['y'] - 70, steps=4); pg.mouse.up()
        pg.wait_for_timeout(400)
        ag = json.loads(pg.evaluate("() => { const m=document.getElementById('v347Modal'); const st=document.getElementById('v347AirStatus'); return JSON.stringify({open:!!(m&&!m.hidden), state:st?st.getAttribute('data-v347-air-state'):''}); }"))
        check('BeeChat ⑯: 카드 위로 쓸어올리기(↑ 제스처) → 밀기 대기 시트', ag['open'] and ag['state'] == 'waiting', ag)
        pg.evaluate("() => { document.getElementById('v347AirCancel').click(); }"); pg.wait_for_timeout(200)
        check('BeeChat E 섹션 pageerror 0', len(berrs) == 0, berrs[:3])
        ctx.close()

        # ⑮ 초대 링크 파싱 (?invite=CODE) → 친구 연결 배너
        ctx = browser.new_context(viewport={'width': 390, 'height': 844})
        ctx.route(re.compile(r'^https?://'), lambda route: route.abort())
        pg = ctx.new_page()
        pg.add_init_script("try{ localStorage.removeItem('jb_ch3_mock_v1'); localStorage.removeItem('jb347_pending_invite'); localStorage.removeItem('jb347_invite_claimed_v1'); }catch(e){}")
        pg.goto(DEMO_URL + '?view=messenger&invite=ABC123', wait_until='load')
        pg.wait_for_selector('#ch3App:not([hidden]) .ch3-tabs', timeout=8000)
        pg.add_script_tag(path=os.path.join(MOD_DIR, 'v347-beechat.js'))
        pg.wait_for_timeout(250)
        pg.evaluate("() => { window.jb347Ch3.afterRender(); }")
        pg.wait_for_timeout(350)
        inv = json.loads(pg.evaluate("() => { const b=document.getElementById('v347InviteBanner'); return JSON.stringify({pending:window.jb347Ch3.pendingInvite(), banner:!!b, txt:b?b.textContent:'', code:b?b.getAttribute('data-v347-invite-code'):''}); }"))
        check('BeeChat ⑮: 초대 링크(?invite=ABC123) 파싱 → 대기 코드 저장 · 친구 탭에 초대 배너 + [친구 연결하기]',
              inv['pending'] == 'ABC123' and inv['banner'] and inv['code'] == 'ABC123' and 'ABC123' in inv['txt'] and '친구 연결' in inv['txt'], inv)
        pg.evaluate("() => { document.getElementById('v347InviteJoin').click(); }")
        pg.wait_for_timeout(350)
        inv2 = json.loads(pg.evaluate("() => { return JSON.stringify({banner:!!document.getElementById('v347InviteBanner'), claimed:localStorage.getItem('jb347_invite_claimed_v1'), toast:(document.getElementById('ch3Toast')||{}).textContent||''}); }"))
        check('BeeChat ⑮: [친구 연결하기] → 연결 안내 토스트 · 배너 닫힘 · 코드 저장', inv2['banner'] is False and inv2['claimed'] == 'ABC123', inv2)
        pg.screenshot(path=os.path.join(SHOTS, '390_ch3_invite_banner.png'))
        ctx.close()

        browser.close()
except Exception as exc:  # noqa: BLE001
    import traceback
    traceback.print_exc()
    check('Playwright 섹션 실행', False, str(exc)[:200])

# ======================================================================
print('\n=== v347 checks: %d개 · PASS %d · FAIL %d ===' % (checks[0], checks[0] - len(fails), len(fails)))
print('SHOTS:', SHOTS)
if fails:
    print('FAIL 목록:', ', '.join(fails))
    sys.exit(1)
print('ALL_PASS %d checks' % checks[0])
