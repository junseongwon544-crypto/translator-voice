#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v363 검사 — June bee v363 (1.0.165 / versionCode 363) — 👥 Bee 친구 추가 · 명함 QR 카드 · Bee ID

  ① BeeChat 친구 탭 메인 정리 — 밀기·당기기(명함 건네기) 카드는 메인 친구 탭에서 숨김
  ② 헤더 [📲 홈 화면에 추가] · [👤+ 친구 추가] · [⚙️ 설정] 순서(▦ QR 버튼은 친구 추가 안으로 통합)
     → 👤+ 클릭 → 「Bee 친구 추가」 열림 · 상단 2칸(QR·명함[기본] · Bee ID) · 추천친구 탭 없음
  ③ QR·명함 탭 — 카톡 스타일 크림/노랑 명함 카드(닉네임 · @ID · 내 꿀벌 아바타 · 실제 QR)
     · 공유/내보내기(Android 공유 · navigator.share · 복사 폴백) · 📷 QR 찍기 · 📋 링크 복사 · 🪪 디지털 명함 편집
  ④ 같은 탭의 ↑ 위로 밀어 보내기 / ↓ 아래로 당겨 받기 — 접지 않고 바로 보이는 2버튼 행 · /ch3/airdrop 동작 유지
  ⑤ Bee ID 탭 — v361 검색·친구 신청 UI 통합(내 ID 미발급 → ID 만들기 → 프로필 편집) · 연락처 자동 매칭 0건
  ⑥ 다크/라이트 · 390/360 겹침·잘림 없음 + 스크린샷(/workspace/work/v363-shots/)
  ⑦ 7개 국어(비한국어 한글 0) · 버전 1.0.165 / 363 · notices v363 · index ≤ 4,289,940 B · assets 미러 · esprima · 금지 권한 0

  LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v363_beechat_add_friend.py
"""
import hashlib
import json
import os
import re
import sys

import esprima

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
DEFAULT = os.path.join(ROOT, 'index.html')
path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT
html = open(path, encoding='utf-8').read()
ASSETS_DIR = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
ASSETS = os.path.join(ASSETS_DIR, 'index.html')
MOD_DIR = os.path.join(ROOT, 'modules')
ANDROID = os.path.join(ROOT, 'android')
GRADLE_TXT = open(os.path.join(ANDROID, 'app', 'build.gradle.kts'), encoding='utf-8').read()
MANIFEST = open(os.path.join(ANDROID, 'app', 'src', 'main', 'AndroidManifest.xml'), encoding='utf-8').read()


def mod(f):
    return open(os.path.join(MOD_DIR, f), encoding='utf-8').read()


ADD = mod('v363-beechat-add.js')
V347B = mod('v347-beechat.js')
GEMS = mod('v347-gems.js')
CH3ID = mod('v361-beechat-id.js')
BECHAT = mod('v356-beechat.js')
V160 = mod('v160-i18n.js')
V349F = mod('v349-fixes.js')
V342B = mod('v342-beechat-error-report.js')
NOTICES = mod('notices.js')
SHOTS = os.environ.get('SHOT_DIR', '/workspace/work/v363-shots')
os.makedirs(SHOTS, exist_ok=True)

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[가-힣]')
checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-104s %s' % (name, str(detail)[:150]))
    else:
        fails.append(name)
        print('  FAIL %-104s %s' % (name, str(detail)[:300]))


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def rows(text):
    out = {}
    for m in re.finditer(r"(\w+)\s*:\s*\{\s*ko\s*:\s*'([^']*)'\s*,\s*en\s*:\s*'([^']*)'\s*,\s*ja\s*:\s*'([^']*)'\s*,\s*zh\s*:\s*'([^']*)'\s*,\s*th\s*:\s*'([^']*)'\s*,\s*vi\s*:\s*'([^']*)'\s*,\s*es\s*:\s*'([^']*)'\s*\}", text):
        out[m.group(1)] = {'ko': m.group(2), 'en': m.group(3), 'ja': m.group(4), 'zh': m.group(5), 'th': m.group(6), 'vi': m.group(7), 'es': m.group(8)}
    return out


# ======================================================================
print('\n[① 버전 363 / 1.0.165 · index ≤ 4,289,940 B · assets 미러 · esprima · 금지 권한 0 · notices v363]')
# ======================================================================
check('build.gradle.kts versionCode 372 · versionName "1.0.165"',
      re.search(r'versionCode\s*=\s*372\b', GRADLE_TXT) is not None and 'versionName = "1.0.172"' in GRADLE_TXT)
check('index.html 버전 — 1.0.165 푸터 2곳 · V265_VERSION 163 · V265_VERSION_CODE 363 · 1.0.162 잔존 0',
      html.count('June bee Version 1.0.172') == 2
      and "var V265_VERSION = '1.0.' + '172', V265_VERSION_CODE = 372;" in html
      and "if(!ver) ver = '1.0.' + '172';" in html and '1.0.162' not in html)
check('v160 appVersion 1.0.165 (7개) · v349 verFallback 1.0.165 · v342 오류보고 1.0.165/363',
      V160.count('June bee Version 1.0.172') == 7 and '1.0.162' not in V160
      and 'June bee Version 1.0.172' in V349F and "var VERSION = '1.0.172', VERSION_CODE = 372;" in V342B)
check('모듈 VERSION 363 — v356-beechat · v361-beechat-id · v363-beechat-add · v356-front · v361-status-slot · v355-deals-banner · v347-flights · v349 · v318',
      'var VERSION = 372;' in BECHAT and 'var VERSION = 372;' in CH3ID and 'var VERSION = 372;' in ADD
      and 'var VERSION = 372;' in mod('v356-front.js') and 'var VERSION = 372;' in mod('v361-status-slot.js')
      and 'var VERSION = 372;' in mod('v355-deals-banner.js')
      and 'version: 372, open: open,' in mod('v347-flights.js') and 'version: 372, T: V349_T' in V349F
      and 'version: 372,' in mod('v318-stereo-tier.js'))
all_mod_txt = '\n'.join(mod(f) for f in sorted(os.listdir(MOD_DIR)) if f.endswith('.js'))
check('모듈 전체에 1.0.162 · VERSION = 362 · version: 362 잔존 0',
      '1.0.162' not in all_mod_txt and 'VERSION = 362;' not in all_mod_txt and 'version: 362,' not in all_mod_txt and 'version: 362' not in all_mod_txt)
idx_size = os.path.getsize(path)
check('index.html ≤ 4,289,940 B · 신규 모듈 script 태그 0 (v347-gems 로더) · v363-beechat-add.js 직접 태그 없음',
      idx_size <= 4289940 and 'v363-beechat-add.js' not in html and 'v361-beechat-id.js' not in html, '%d B' % idx_size)
bad_syn = []
for f in sorted(os.listdir(MOD_DIR)):
    if not f.endswith('.js'):
        continue
    try:
        esprima.parseScript(open(os.path.join(MOD_DIR, f), encoding='utf-8').read())
    except Exception as e:  # noqa: BLE001
        bad_syn.append((f, str(e)[:100]))
check('esprima 구문 검사 — modules/*.js 전체 OK (v363-beechat-add · v347-beechat · v347-gems 포함)', bad_syn == [], bad_syn[:3])
mism = []
if not os.path.exists(ASSETS) or sha(ASSETS) != sha(path):
    mism.append('index.html')
for f in sorted(os.listdir(MOD_DIR)):
    p = os.path.join(MOD_DIR, f)
    if not os.path.isfile(p):
        continue
    q = os.path.join(ASSETS_DIR, 'modules', f)
    if not os.path.exists(q) or sha(p) != sha(q):
        mism.append(f)
check('assets 미러 — index.html · modules/*.js 해시 일치', mism == [], mism[:5])
forbidden = [p for p in ['CALL_PHONE', 'MEDIA_PROJECTION', 'USE_EXACT_ALARM', 'SCHEDULE_EXACT_ALARM'] if ('android.permission.' + p) in MANIFEST]
check('금지 권한 0건 — CALL_PHONE · MEDIA_PROJECTION · USE_EXACT_ALARM · SCHEDULE_EXACT_ALARM', forbidden == [], forbidden)

# ---------- notices v363 7개 국어 ----------
mb = re.search(r"noticeBody:\{(.*?)\}\s*\};", NOTICES, re.S)
nb = None
if mb:
    mko = re.search(r"ko:'(.*?)',\s*en:'", mb.group(1), re.S)
    nb = mko.group(1) if mko else None
check('notices.js — 한국어 맨 위 ncard = v372 업데이트 (A안 아이콘 · 필수 권한 6종 · 비 챗! · 바로가기 · QR|명함 · 1.5초 · 화면 유지) · v371 카드는 그 아래',
      nb is not None and nb.startswith('<div class="ncard"><b class="nttl">✨ June bee v372 업데이트</b>')
      and '아이콘' in nb and '필수 권한' in nb and '1.5초' in nb and '명함' in nb and '비 챗!' in nb and '바로가기' in nb
      and nb.split('</div>', 1)[1].startswith('<div class="ncard"><b class="nttl">✨ June bee v371 업데이트</b>'))
ok_notice = True
det_notice = []
for lang in LANGS:
    mm = re.search(r"(?<![\w])" + lang + r":'((?:[^'\\]|\\.)*)'", mb.group(1) if mb else '', re.S)
    if not mm or not mm.group(1).startswith('<div class="ncard"><b class="nttl">✨ June bee v372'):
        ok_notice = False
        det_notice.append(lang + ':top')
        continue
    head = mm.group(1).split('</div>', 1)[0]
    if lang != 'ko' and HANGUL.search(head):
        ok_notice = False
        det_notice.append(lang + ':hangul')
check('공지 v364 7개 국어 모두 맨 위 · 비한국어 v363 공지 카드에 한글 0', ok_notice, det_notice)

# ---------- 정적: v363 모듈 ----------
check('v363-beechat-add — 제목 Bee 친구 추가(7개 국어) · (v372) 탭 [QR]|[명함] 분리 + 친구 검색 pane · 추천친구 탭 없음',
      "addTitle:{ko:'Bee 친구 추가'" in ADD and "tabQr:{ko:'QR'" in ADD and "tabCard:{ko:'명함'" in ADD and "tabId:{ko:'친구 검색'" in ADD
      and "id=\"v363TabQr\"" in ADD and "id=\"v363TabCard\"" in ADD and "id=\"v363TabId\"" in ADD and 'v363TabRec' not in ADD and '추천친구' not in ADD)
check('v363-beechat-add — 카톡 스타일 명함(QR) 카드: 닉네임 · @ID(발급 시) · 꿀벌 아바타 · 실제 QR(jb341.makeMatrix 재사용)',
      'id="v363QrCard"' in ADD and 'id="v363QrName"' in ADD and 'id="v363QrId"' in ADD and 'id="v363QrAvatar"' in ADD
      and 'id="v363QrCanvas"' in ADD and 'window.jb341.makeMatrix(text, \'M\')' in ADD and 'drawQrTo(cv' in ADD
      and 'avatar-' in ADD and 'ch3-avatars/' in ADD)
check('v363-beechat-add — 공유/내보내기(AndroidNative.shareImage · navigator.share 파일/텍스트 · 복사 폴백) · 📷 QR 찍기(jb347Ch3.scanInviteQr) · 📋 링크 복사 · 🪪 디지털 명함(jb358Card.open)',
      'id="v363ShareBtn"' in ADD and 'AndroidNative' in ADD and 'shareImage' in ADD and 'navigator.share' in ADD
      and 'id="v363QrScanBtn"' in ADD and 'scanInviteQr' in ADD and 'id="v363CopyBtn"' in ADD and 'copyLink' in ADD
      and 'id="v363CardEdit"' in ADD and 'jb358Card.open' in ADD
      and 'renderCardPng' in ADD)
check('v363-beechat-add — 밀기·당기기: QR·명함 탭 아래 v347 카드 재사용(injectAirCard(host)) · /ch3/airdrop 호출·60초 대기 폴백은 v347-beechat 유지',
      "id=\"v363AirHost\"" in ADD and "jb347Ch3.injectAirCard(host)" in ADD
      and "apiBase() + '/airdrop/push'" in V347B and "apiBase() + '/airdrop/pull'" in V347B
      and 'function showAirWait()' in V347B and 'function airPull()' in V347B and 'function airPush()' in V347B)
ADD_CODE = re.sub(r'/\*.*?\*/', '', ADD, flags=re.S)
check('v363-beechat-add — Bee ID 탭: v361 검색·신청 통합(jb361Ch3.doSearch/doRequest) · 내 ID 미발급 → ID 만들기(프로필 편집) · 연락처 자동 매칭 0건',
      'id="v363IdInput"' in ADD and 'id="v363IdSearchBtn"' in ADD and 'jb361Ch3.doSearch' in ADD and 'doRequest' in ADD
      and 'id="v363IdMine"' in ADD and 'makeId' in ADD and 'openProfileEditFromId' in ADD
      and ('연락처' not in ADD_CODE) and ('getContact' not in ADD_CODE) and ('contacts' not in ADD_CODE.lower()))
add_rows = rows(ADD)
leak = []
for name, r in add_rows.items():
    for lg in LANGS:
        if not r.get(lg):
            leak.append('%s:%s:empty' % (name, lg))
        elif lg != 'ko' and HANGUL.search(r.get(lg, '')):
            leak.append('%s:%s:ko' % (name, lg))
check('v363 T 문구 — %d개 행 모두 7개 국어 존재 · 비한국어 한글 0' % len(add_rows), len(add_rows) >= 30 and leak == [], leak[:6])
check('v363-beechat-add — 7개 국어 헬퍼(LANGS · normLang · lang) · 라이트/다크 색 변수(data-theme="dark")',
      "var LANGS = ['ko','en','ja','zh','th','vi','es'];" in ADD and 'function normLang(v)' in ADD
      and 'ui_lang_v1' in ADD and 'html[data-theme="dark"] #v363AddCard' in ADD)

# ---------- 정적: v347-beechat / v347-gems (헤더 👤+ · 친구 탭 메인 정리) ----------
check('v347-beechat — 헤더 버튼 ch3AddFriendBtn(👤+ 사람+ SVG · aria "Bee 친구 추가") · 기존 ▦ ch3QrInviteBtn 생성 제거 · openSettings 바로 왼쪽에 삽입',
      'b.id = \'ch3AddFriendBtn\'' in V347B and "b.setAttribute('aria-label', t('addAria'))" in V347B
      and 'V347: nothing' not in V347B and 'ch3QrInviteBtn' not in V347B
      and 'M18.6 7.5v5.2M16 10.1h5.2' in V347B
      and "var ref = head.querySelector('[data-act=\"openSettings\"]');" in V347B
      and 'ref.parentNode.insertBefore(b, ref)' in V347B and 'function openQrInvite()' in V347B)
check('v347-beechat — afterRender 친구 탭에서 injectAirCard 호출 제거 · injectAirCard(container) 필수 · compact(접지 않음, 두 버튼 바로 표시)',
      "else if(st.tab === 'friends'){\n      try{ injectInviteBanner(); }catch(e4){}\n      /* v363" in V347B
      and 'function injectAirCard(container){' in V347B and 'var main = container || null; if(!main) return false;' in V347B
      and "card.setAttribute('data-v363-compact', '1')" in V347B
      and "if(card.getAttribute('data-v363-compact') === '1'){" in V347B
      and 'injectAirCard: injectAirCard,' in V347B)
check('v347-gems — v363-loader 가 modules/v363-beechat-add.js 를 불러온다 · 꿀기능 QR/밀기 항목이 새 Bee 친구 추가(QR·명함)로 연결',
      "var files = ['v363-beechat-add.js'];" in GEMS and 'data-v363-mod' in GEMS
      and "if(window.jb363Add && typeof window.jb363Add.open === 'function'){ window.jb363Add.open('qr'); return; }" in GEMS
      and "try{ if(window.jb363Add && typeof window.jb363Add.open === 'function') window.jb363Add.open('qr'); }catch(e5b){}" in GEMS)
check('기존 기능 보존 — 친구 탭(추천 친구 · 친구 목록 · 받은 친구 요청 · 하단 탭 · v361 검색창) 코드 그대로 · v362 화면 모드/ID 1회 제한 파일 유지',
      "t('recommended')" in mod('ch3-messenger.js') and "t('friendsList')" in mod('ch3-messenger.js')
      and "t('friendRequests')" in mod('ch3-messenger.js') and "tabBtn('friends'" in mod('ch3-messenger.js')
      and 'id="v361SearchBox"' in CH3ID and 'function refreshLockUi()' in CH3ID and 'function paintLauncher()' in BECHAT)

# ======================================================================
print('\n[② Playwright 390 · 실브라우저 검증 — 친구 탭 정리 · Bee 친구 추가 · QR·명함 · 밀기·당기기 · Bee ID]')
# ======================================================================
try:
    from playwright.sync_api import sync_playwright  # noqa: E402
    URL = 'file://' + os.path.join(ROOT, 'index.html')
    EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
    BRIDGE = r"""
(() => {
  const base = {
    ping: () => 'ok', ttsAvailable: () => false, speechAvailable: () => true, hasDeepgramKey: () => false,
    translateAvailable: () => false, isOnline: () => true, hasMicPermission: () => true,
    getAudioRoute: () => JSON.stringify({route:'SPEAKER',a2dp:false,wired:false,ble:false,sco:false,bt:false}),
    isDebugBuild: () => true, isDeepgramFirst: () => false, isIgnoringBatteryOptimizations: () => true,
    getAudioDiag: () => '{}', setSilenceMs: () => true, setKeepSilenceMs: () => true,
    setDeepgramKeepAlive: () => true, setAutoStereoMode: () => true, setBluetoothKeep: () => true, setAutoQuiet: () => true,
    setAutoMediaSession: () => true, setKeepListen: () => true, pauseBegin: () => true, pauseEnd: () => true,
    playSpeakCue: () => 0, stopVoiceClip: () => true, preloadVoiceClips: () => true,
    startListening: () => true, stopListening: () => true, cancelListening: () => true, finishPartialNow: () => true,
    setEarphoneMode: () => true, setEarphoneLangs: () => true, setEarphoneBtMic: () => true, setEarphoneBtOnly: () => true,
    hasBtPermission: () => true, requestBtPermission: () => true, requestMicPermission: () => true, requestBatteryExemption: () => true,
    setKeepScreenOn: () => true, speak: () => 'x', stopSpeak: () => true, isSpeaking: () => false,
    savePref: () => true, loadAllPrefs: () => '{}', removePref: () => true, pinMessengerShortcut: () => 'ok',
    savePngToGallery: () => true, setFloatingBubbleEnabled: () => true,
    hasNotificationPermission: () => false, requestNotificationPermission: () => false
  };
  window.AndroidBridge = new Proxy(base, { get(t, p){ if(p in t) return t[p]; if(typeof p === 'string' && p.startsWith('__')) return undefined; return function(){ return ''; }; } });
})();
"""
    with sync_playwright() as p:
        env = dict(os.environ)
        env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
        browser = p.chromium.launch(headless=True, env=env, executable_path=EXE if os.path.exists(EXE) else None)

        def fresh(w=390, lang='ko', theme='dark', pre_extra='', api=False, wait=2800):
            cfg = {'api_calls': [], 'air': {'push': {'ok': True}, 'pull': {'ok': True, 'card': {'nickname': 'Yuki', 'userId': 'u_yuki'}}}}
            ctx = browser.new_context(viewport={'width': w, 'height': 800}, timezone_id='Asia/Seoul')

            def handler(route):
                u = route.request.url
                method = route.request.method
                if 'june-bee-ai.junseongwon544.workers.dev' in u:
                    if '/ch3/' in u:
                        cfg['api_calls'].append(method + ' ' + u)
                        pth = u.split('/ch3', 1)[1]
                        if '/airdrop/push' in pth:
                            route.fulfill(status=200, content_type='application/json', body=json.dumps(cfg['air']['push']))
                        elif '/airdrop/pull' in pth:
                            route.fulfill(status=200, content_type='application/json', body=json.dumps(cfg['air']['pull']))
                        elif '/users/search' in pth:
                            route.fulfill(status=404, content_type='text/plain', body='not deployed')
                        else:
                            route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'items': [], 'users': [], 'counts': {'requests': 0, 'unread': 0}}))
                    else:
                        route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True}))
                else:
                    route.fulfill(status=404, content_type='text/plain', body='blocked')

            ctx.route(re.compile(r'^https?://'), handler)
            pg = ctx.new_page()
            errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
            pg.add_init_script(BRIDGE)
            pre = "localStorage.setItem('ui_lang_v1','%s');localStorage.setItem('theme_v1','%s');" % (lang, theme)
            pre += ("localStorage.setItem('jb318_tier','pro');"
                    "localStorage.setItem('jb271_tr_manual_done','1'); localStorage.setItem('jb271_asst_manual_done','1');"
                    "localStorage.setItem('jb310_coach_done_v1','1'); localStorage.setItem('jb310_coach_n_v1','3');"
                    "localStorage.setItem('ai_onboard_done_v1','1'); localStorage.setItem('ai_onboard_shown_at', String(Date.now()));"
                    "var __d=new Date(); var __t=__d.getFullYear()+'-'+('0'+(__d.getMonth()+1)).slice(-2)+'-'+('0'+__d.getDate()).slice(-2);"
                    "localStorage.setItem('jb268_notice_sched_v1', JSON.stringify({first:__t, day:__t, n:1, last:Date.now()}));"
                    "localStorage.setItem('jb355_deals_pop_v1',__t); localStorage.setItem('jb355_deals_bar_v1',__t);")
            if api:
                pre += "window.JB_CH3_API_BASE='https://june-bee-ai.junseongwon544.workers.dev/ch3'; window.JB_CH3_SESSION='testtok';"
            pre += pre_extra
            pg.add_init_script("try{ %s }catch(e){}" % pre)
            pg.goto(URL, wait_until='load')
            pg.wait_for_timeout(wait)
            try:
                pg.wait_for_function("() => { var s = document.getElementById('jbSplash'); if(!s) return true; var c = getComputedStyle(s); return s.hidden || c.display === 'none' || Number(c.opacity) < 0.05 || s.hasAttribute('data-gone'); }", timeout=6000)
                pg.wait_for_timeout(250)
            except Exception:  # noqa: BLE001
                pass
            pg.evaluate("() => { ['v265First','aiConnectModal'].forEach(function(id){ var e=document.getElementById(id); if(e) e.hidden=true; }); }")
            return ctx, pg, errs, cfg

        def open_friends(pg):
            pg.evaluate("() => { try{ window.jbOpenMessenger({tab:'friends'}); }catch(e){} }")
            pg.wait_for_timeout(1500)

        def open_add(pg, tab=None):
            # v369: 👤+ 친구 추가 버튼은 이제 「친구 검색」(id) 탭을 바로 연다. QR·명함은 open('qr') 또는 탭 클릭으로 연다.
            if tab == 'id':
                pg.evaluate("() => { window.jb363Add.open('id'); }")
            else:
                pg.evaluate("() => { window.jb363Add.open('qr'); }")
            pg.wait_for_timeout(600)

        def toast_text(pg):
            return pg.evaluate("() => { var t=document.getElementById('ch3Toast'); return (t && t.classList.contains('show')) ? t.textContent : ''; }")

        # ============================================================
        # A. ① 친구 탭 메인 정리 + 헤더 + ② Bee 친구 추가 열림 · 2칸
        # ============================================================
        ctx, pg, errs, cfg = fresh(pre_extra="localStorage.setItem('jb_ch3_mock_v1','1');")
        open_friends(pg)
        A0 = json.loads(pg.evaluate(r"""() => JSON.stringify({
          ch3: !!(document.getElementById('ch3App') && !document.getElementById('ch3App').hidden),
          air: !!document.getElementById('v347AirCard'),
          airInMain: !!document.querySelector('#ch3Main #v347AirCard'),
          airBtn: !!document.getElementById('v347AirPushBtn'),
          headBtns: Array.from(document.querySelectorAll('#ch3App .ch3-header button')).map(function(b){ return b.id || b.getAttribute('data-act') || b.className; }),
          addAria: (document.getElementById('ch3AddFriendBtn')||{}).getAttribute ? document.getElementById('ch3AddFriendBtn').getAttribute('aria-label') : '',
          addSvg: !!(document.getElementById('ch3AddFriendBtn') && document.getElementById('ch3AddFriendBtn').querySelector('svg')),
          qrBtn: !!(document.getElementById('v366QrBtn') || document.getElementById('ch3QrInviteBtn')),   /* v366 (#26): 헤더 ▦ QR = v366QrBtn */
          searchBoxFirst: (document.getElementById('ch3Main') && document.getElementById('ch3Main').firstChild) ? document.getElementById('ch3Main').firstChild.id : '',
          boxInMain: !!document.querySelector('#ch3Main #v361SearchBox'),
          mainTxt: (document.getElementById('ch3Main')||{}).textContent || '',
          tabs: Array.from(document.querySelectorAll('#ch3App .ch3-tabs button')).map(function(b){ return b.textContent.replace(/\s+/g, ' ').trim(); }),
          launcher: (function(){ var l=document.getElementById('ch3Launcher'); return l ? String(l.textContent||'').replace(/\s+/g,' ').trim() : ''; })(),
          launcherHidden: !!(document.getElementById('ch3Launcher') && document.getElementById('ch3Launcher').hidden),
          pageHangul: (document.getElementById('ch3Main')||{}).textContent || ''
        })"""))
        # v366 (#26): 헤더에 🔍 검색(v366SearchBtn) · ▦ QR(v366QrBtn) 추가 — close · ch3PinShortcutBtn · 검색 · QR · 친구 추가 · 설정
        check('A0 BeeChat 친구 탭 열림 · 로그인 전 mock · 헤더 버튼 = close · ch3PinShortcutBtn · v366SearchBtn · v366QrBtn · ch3AddFriendBtn · openSettings',
              A0['ch3'] and A0['headBtns'] == ['close', 'ch3PinShortcutBtn', 'v366QrBtn', 'ch3AddFriendBtn', 'openSettings']
              and A0['addAria'] == 'Bee 친구 추가' and A0['addSvg'] and A0['qrBtn'] is True, A0['headBtns'])
        check('A1 ★ 친구 탭 메인에 밀기·당기기 카드 없음(#v347AirCard · #v347AirPushBtn 없음) — 새 친구 추가 안으로 이동',
              A0['air'] is False and A0['airInMain'] is False and A0['airBtn'] is False, (A0['air'], A0['airInMain']))
        # v366 (#32): 하단 5탭 대칭 — 친구 | 채팅 | 단체방 | 자동 예약(PRO) | 요청
        check('A2 친구 탭 기존 기능 유지 — 컴팩트 프로필 줄 · 추천 친구 · 친구 목록 · 하단 5탭(친구·채팅·단체방·자동 예약·요청) · BeeChat 런처 알약 유지',
              A0['searchBoxFirst'] in ('v366ProfileLine', 'v367AuthCard') and A0['boxInMain'] is False and '추천 친구' in A0['mainTxt'] and '친구 목록' in A0['mainTxt']
              and len(A0['tabs']) == 5 and A0['tabs'][0] == '친구' and 'BeeChat' in A0['launcher'], (A0['searchBoxFirst'], A0['tabs'], A0['launcher']))
        pg.screenshot(path=os.path.join(SHOTS, 'v363_390_dark_friends_main.png'))

        pg.evaluate("() => { document.getElementById('ch3AddFriendBtn').click(); }")
        pg.wait_for_timeout(600)
        A3 = json.loads(pg.evaluate(r"""() => {
          var m = document.getElementById('v363Add');
          return JSON.stringify({ open: !!(m && !m.hidden), role: m ? m.getAttribute('role') : '', title: (document.getElementById('v363AddTitle')||{}).textContent || '',
            tabs: Array.from(document.querySelectorAll('#v363Add .v363-tab')).map(function(b){ return b.textContent.trim(); }),
            selected: Array.from(document.querySelectorAll('#v363Add .v363-tab')).filter(function(b){ return b.classList.contains('on'); }).map(function(b){ return b.textContent.trim(); }),
            ariaSel: Array.from(document.querySelectorAll('#v363Add .v363-tab')).map(function(b){ return b.getAttribute('aria-selected'); }),
            hasRec: /추천/.test(m ? m.textContent : ''),
            paneQr: !!document.getElementById('v363PaneQr'), paneId: !!document.getElementById('v363PaneId'),
            back: (document.getElementById('v363AddBack')||{}).textContent || '', close: (document.getElementById('v363AddClose')||{}).textContent || '',
            backAria: (document.getElementById('v363AddBack')||{}).getAttribute ? document.getElementById('v363AddBack').getAttribute('aria-label') : ''
          }); }"""))
        check('B1 👤+ 클릭 → 「Bee 친구 추가」 열림 · (v372) 제목 "친구 검색" · 탭 [QR·명함·친구 검색] 중 친구 검색 활성',
              A3['open'] and A3['role'] == 'dialog' and A3['title'] == '친구 검색'
              and A3['tabs'] == ['QR', '명함', '친구 검색'] and A3['selected'] == ['친구 검색'] and A3['ariaSel'] == ['false', 'false', 'true']
              and A3['paneId'] and not A3['paneQr'], A3['tabs'])
        check('B2 추천친구 탭 없음(2칸만) · 뒤로가기 ← · 닫기 ✕ 버튼', A3['hasRec'] is False and A3['back'] == '←' and A3['close'] == '✕' and A3['backAria'] == '뒤로', (A3['back'], A3['close'], A3['ariaSel']))

        # ============================================================
        # C. ③ QR·명함 탭 — 카드 · QR 그림/디코드 · 공유 · 복사 · QR 찍기 · 디지털 명함 편집
        # ============================================================
        pg.evaluate("() => { document.getElementById('v363TabQr').click(); }")
        pg.wait_for_timeout(500)
        C0 = json.loads(pg.evaluate(r"""() => {
          var cv = document.getElementById('v363QrCanvas'); var dark = 0, url = '', info = (window.jb363Add.cardInfo ? window.jb363Add.cardInfo() : {});
          if(cv){ try{ var d = cv.getContext('2d').getImageData(0, 0, cv.width, cv.height).data; for(var i = 0; i < d.length; i += 4){ if(d[i] < 80 && d[i+1] < 80 && d[i+2] < 80) dark++; } url = cv.toDataURL('image/png'); }catch(e){} }
          var card = document.getElementById('v363QrCard');
          var cs = card ? getComputedStyle(card) : null;
          var av = document.getElementById('v363QrAvatar');
          return JSON.stringify({ mk: !!(window.jb341 && typeof window.jb341.makeMatrix === 'function'),
            dark: dark, url: url, info: info,
            card: !!card, bg: cs ? cs.backgroundImage : '', radius: cs ? cs.borderRadius : '', coord: card ? (function(){ var r = card.getBoundingClientRect(); return {w: Math.round(r.width), h: Math.round(r.height), l: Math.round(r.left), r: Math.round(r.right)}; })() : null,
            name: (document.getElementById('v363QrName')||{}).textContent || '',
            idTxt: (document.getElementById('v363QrId')||{}).textContent || '', makeIdBtn: !!document.getElementById('v363QrId') && document.getElementById('v363QrId').tagName === 'BUTTON' && document.getElementById('v363QrId').getAttribute('data-v363-makeid') === '1',
            avSrc: av ? av.getAttribute('src') : '', avLoaded: !!(av && av.complete && av.naturalWidth > 0),
            avRect: av ? (function(){ var r = av.getBoundingClientRect(); var cr = card.getBoundingClientRect(); return {w: Math.round(r.width), h: Math.round(r.height), rightGap: Math.round(cr.right - r.right), topGap: Math.round(r.top - cr.top)}; })() : null,
            canvasInCard: !!(card && card.querySelector('#v363QrCanvas')),
            qrAttr: cv ? cv.getAttribute('data-v363-qr') : '',
            share: (document.getElementById('v363ShareBtn')||{}).textContent || '',
            scan: (document.getElementById('v363QrScanBtn')||{}).textContent || '',
            copy: (document.getElementById('v363CopyBtn')||{}).textContent || '',
            edit: (document.getElementById('v363CardEdit')||{}).textContent || '',
            pe: (document.getElementById('v363ProfileEditBtn')||{}).textContent || '',
            meta: (document.getElementById('v363QrMeta')||{}).textContent || '',
            shareRect: document.getElementById('v363ShareBtn') ? (function(){ var r=document.getElementById('v363ShareBtn').getBoundingClientRect(); return {w:Math.round(r.width), h:Math.round(r.height), l:Math.round(r.left), r:Math.round(r.right), b:Math.round(r.bottom)}; })() : null,
            overflow: document.documentElement.scrollWidth > window.innerWidth
          }); }"""))
        check('C1 카톡 스타일 명함 카드 — 크림/노랑 둥근 카드(그라데이션 · radius 26px) · 내 닉네임 "준" · 내 꿀벌 아바타(오른쪽 위 · 로드됨) · 카드 안 QR 캔버스',
              C0['card'] and 'linear-gradient' in C0['bg'] and C0['radius'] == '26px' and C0['name'] == '준'
              and C0['avSrc'].endswith('avatar-coffee.webp') and C0['avLoaded'] and C0['canvasInCard']
              and C0['avRect']['w'] >= 50 and C0['avRect']['rightGap'] <= 30 and C0['avRect']['topGap'] <= 30
              and C0['coord']['w'] <= 330 and C0['coord']['r'] <= 390 and not C0['overflow'], C0['avRect'])
        check('C2 실제 QR — jb341.makeMatrix 재사용 · 캔버스에 어두운 모듈 픽셀 1000+ · 폴백 글자 아님(data-v363-qr=1)',
              C0['mk'] and C0['dark'] > 1000 and C0['qrAttr'] == '1', C0['dark'])
        dec = ''
        try:
            import base64
            import cv2
            png = os.path.join(SHOTS, '_v363_qr_canvas.png')
            open(png, 'wb').write(base64.b64decode(C0['url'].split(',')[1]))
            dec, _pts, _ = cv2.QRCodeDetector().detectAndDecode(cv2.imread(png))
            os.remove(png)
        except Exception as exc:  # noqa: BLE001
            dec = 'nodecode:' + str(exc)[:40]
        check('C3 그린 QR 을 디코드하면 내 초대 링크(?invite=코드)로 읽힘', dec == C0['info'].get('link') and 'https://june-bee.pages.dev/?invite=' in dec, dec)
        check('C4 QR 탭 카드에 @ID 미발급 → "ID 만들기" 칩 · 아래 둥근 공유 버튼 "공유 / 내보내기" · 보조 [프로필 편집 · QR 찍기 · 링크 복사] (v367 이모지 제거) · 국적/상태 줄 (v372: 디지털 명함 편집은 [명함] 탭)',
              C0['idTxt'] == 'ID 만들기' and C0['makeIdBtn'] and C0['share'] == '공유 / 내보내기' and C0['scan'] == 'QR 찍기'
              and C0['copy'] == '링크 복사' and C0['pe'] == '프로필 편집'
              and 'KR' in C0['meta']
              and C0['shareRect']['w'] <= 330 and C0['shareRect']['h'] >= 44 and C0['shareRect']['l'] >= 0 and C0['shareRect']['r'] <= 390, (C0['shareRect'], C0['meta'], C0['pe']))
        pg.screenshot(path=os.path.join(SHOTS, 'v363_390_dark_add_qr.png'))

        # 링크 복사 (clipboard 스텁)
        pg.evaluate("() => { window.__copied = ''; try{ Object.defineProperty(navigator, 'clipboard', { configurable: true, value: { writeText: function(s){ window.__copied = String(s); return Promise.resolve(); } } }); }catch(e){} }")
        pg.evaluate("() => { document.getElementById('v363CopyBtn').click(); }")
        pg.wait_for_timeout(300)
        C5 = json.loads(pg.evaluate("() => JSON.stringify({ copied: window.__copied, toast: (function(){ var t=document.getElementById('ch3Toast'); return (t && t.classList.contains('show')) ? t.textContent : ''; })() })"))
        check('C5 📋 링크 복사 → 초대 링크 클립보드 복사 + "초대 링크를 복사했어요" 안내',
              C5['copied'] == C0['info'].get('link') and '초대 링크를 복사했어요' in C5['toast'], C5)

        # 공유 (navigator.share 스텁 — canShare 없음 → 텍스트·링크 공유)
        pg.evaluate("() => { window.__shared = null; try{ Object.defineProperty(navigator, 'share', { configurable: true, value: function(d){ window.__shared = d; return Promise.resolve(); } }); Object.defineProperty(navigator, 'canShare', { configurable: true, value: null }); }catch(e){} }")
        pg.evaluate("() => { document.getElementById('v363ShareBtn').click(); }")
        pg.wait_for_timeout(400)
        C6 = json.loads(pg.evaluate("() => JSON.stringify({ shared: window.__shared, toast: (function(){ var t=document.getElementById('ch3Toast'); return (t && t.classList.contains('show')) ? t.textContent : ''; })(), pngLen: (function(){ try{ return String(window.jb363Add.renderCardPng()).length; }catch(e){ return -1; } })() })"))
        sh = C6['shared'] or {}
        check('C6 공유 / 내보내기 → navigator.share 호출(제목·텍스트에 닉네임·초대 링크) · 공유 시트 안내 · 공유용 카드 PNG 생성(10만+ data URL)',
              sh and '준' in str(sh.get('text', '')) and 'https://june-bee.pages.dev/?invite=' in str(sh.get('text', ''))
              and sh.get('url') == C0['info'].get('link') and '공유 창을 열었어요' in C6['toast'] and C6['pngLen'] > 100000, (sh.get('title'), C6['pngLen']))
        # 폴백: 공유 API 없음 → 링크 복사 + 복사 안내
        pg.evaluate("() => { try{ Object.defineProperty(navigator, 'share', { configurable: true, value: undefined }); }catch(e){} window.__copied = ''; document.getElementById('v363ShareBtn').click(); }")
        pg.wait_for_timeout(300)
        C7 = json.loads(pg.evaluate("() => JSON.stringify({ copied: window.__copied, toast: (function(){ var t=document.getElementById('ch3Toast'); return (t && t.classList.contains('show')) ? t.textContent : ''; })() })"))
        check('C7 공유 API 가 없으면 링크 복사 폴백 — 텍스트(닉네임+링크) 복사 + 안내',
              'https://june-bee.pages.dev/?invite=' in C7['copied'] and '초대 링크를 복사했어요' in C7['toast'], C7['toast'])

        # 📷 QR 찍기 — 웹(BarcodeDetector 없음) 안내 → 가짜 카메라/디코더로 스캔 성공 흐름
        pg.evaluate("() => { try{ delete window.BarcodeDetector; }catch(e){} window.jb363Add.scanQr(); }")
        pg.wait_for_timeout(300)
        C8 = json.loads(pg.evaluate("() => JSON.stringify({ toast: (function(){ var t=document.getElementById('ch3Toast'); return (t && t.classList.contains('show')) ? t.textContent : ''; })() })"))
        check('C8 📷 QR 찍기(웹 · BarcodeDetector 없음) → 카메라 있는 앱·브라우저 안내 토스트', '카메라' in C8['toast'], C8)
        # 가짜 스캐너: 상대 QR 값(초대 링크)을 바로 돌려준다
        pg.evaluate("""() => {
          window.__scanCalls = 0;
          window.BarcodeDetector = function(){ this.detect = function(){ window.__scanCalls++; return Promise.resolve([{ rawValue: 'https://june-bee.pages.dev/?invite=ZZ9YY8' }]); }; };
          try{ Object.defineProperty(navigator, 'mediaDevices', { configurable: true, value: { getUserMedia: function(){ return Promise.resolve({ getTracks: function(){ return [{ stop: function(){} }]; } }); } } }); }catch(e){}
        }""")
        pg.evaluate("() => { window.jb363Add.scanQr(); }")
        pg.wait_for_timeout(1200)
        C9 = json.loads(pg.evaluate("""() => JSON.stringify({ calls: window.__scanCalls, modalHidden: document.getElementById('v363Add').hidden,
          pending: localStorage.getItem('jb347_pending_invite'), overlay: !!document.getElementById('v357QrScan') && !document.getElementById('v357QrScan').hidden,
          toast: (function(){ var t=document.getElementById('ch3Toast'); return (t && t.classList.contains('show')) ? t.textContent : ''; })(),
          banner: (function(){ var b=document.getElementById('v347InviteBanner'); return b ? b.textContent : ''; })() })"""))
        check('C9 상대 초대 QR 인식 → 초대 코드 ZZ9YY8 저장 · 새 모달 자동 닫힘 · "🎉 초대장을 받았어요 — 코드 ZZ9YY8" 배너',
              C9['calls'] >= 1 and C9['modalHidden'] is True and C9['pending'] == 'ZZ9YY8' and 'ZZ9YY8' in C9['banner'], C9)
        # 정리(초대 코드 소비)
        pg.evaluate("() => { try{ var b=document.getElementById('v347InviteJoin'); if(b) b.click(); }catch(e){} }")
        pg.wait_for_timeout(300)
        check('C10 QR 찍기(성공)·복사·공유 흐름 pageerror 0', len(errs) == 0, errs[:3])

        # 다시 열기 → [명함] 탭에서 내 명함 카드(빈 검은 네모 수정) + 디지털 명함 편집 링크
        open_add(pg)
        pg.evaluate("() => { try{ window.jb363Add.setTab('card'); }catch(e){} }")
        pg.wait_for_timeout(500)
        C10b = json.loads(pg.evaluate("""() => JSON.stringify({ edit: (document.getElementById('v363CardEdit')||{}).textContent || '', host: !!document.getElementById('v363CardHost'), cv: !!document.getElementById('v358MyCardCanvas'), drawn: !!(document.getElementById('v358MyCardCanvas') && document.getElementById('v358MyCardCanvas').getAttribute('data-v372-drawn') === '1'), inHost: !!(document.getElementById('v363CardHost') && document.getElementById('v358MyCard') && document.getElementById('v363CardHost').contains(document.getElementById('v358MyCard'))) })"""))
        check('C10b [명함] 탭 — #v363CardHost 안에 #v358MyCardCanvas 실제 렌더(data-v372-drawn) · "디지털 명함 편집" 버튼 (v372 빈 검은 카드 버그 수정)',
              C10b['host'] and C10b['cv'] and C10b['drawn'] and C10b['inHost'] and C10b['edit'] == '디지털 명함 편집', C10b)
        pg.evaluate("() => { var e=document.getElementById('v363CardEdit'); if(e) e.scrollIntoView({block:'center'}); }")
        pg.wait_for_timeout(200)
        pg.evaluate("() => { document.getElementById('v363CardEdit').click(); }")
        pg.wait_for_timeout(600)
        C11 = json.loads(pg.evaluate("() => JSON.stringify({ open: !!(document.getElementById('v358CardModal') && !document.getElementById('v358CardModal').hidden), title: (document.getElementById('v358cmTitle')||{}).textContent || '' })"))
        check('C11 🪪 디지털 명함 편집 → v358 명함 에디터(#v358CardModal) 열림', C11['open'] and '디지털 명함' in C11['title'], C11)
        pg.evaluate("() => { var c=document.getElementById('v358cmClose'); if(c) c.click(); }")
        pg.wait_for_timeout(400)
        check('C12 디지털 명함 에디터 닫힘 후에도 Bee 친구 추가 모달 유지', pg.evaluate("() => !document.getElementById('v363Add').hidden") is True)

        # ============================================================
        # D. ④ 밀기·당기기 — QR·명함 탭 안 · 접지 않고 두 버튼 바로 보임
        # ============================================================
        pg.evaluate("() => { try{ window.jb363Add.setTab('qr'); }catch(e){} }")
        pg.wait_for_timeout(450)
        D0 = json.loads(pg.evaluate(r"""() => {
          var air = document.getElementById('v347AirCard'); var pb = document.getElementById('v347AirPushBtn'), pl = document.getElementById('v347AirPullBtn');
          if(air && air.scrollIntoView) air.scrollIntoView({ block:'center' });
          var pr = pb ? pb.getBoundingClientRect() : null, lr = pl ? pl.getBoundingClientRect() : null;
          var ar = air ? air.getBoundingClientRect() : null;
          return JSON.stringify({ air: !!air, inQrHost: !!(document.getElementById('v363AirHost') && document.getElementById('v363AirHost').contains(air)),
            cls: air ? air.className : '', state: air ? air.getAttribute('data-v358-air') : '', compact: air ? air.getAttribute('data-v363-compact') : '',
            pushTxt: pb ? pb.textContent : '', pullTxt: pl ? pl.textContent : '',
            pushVis: !!(pr && pr.width > 0 && pr.height > 0), pullVis: !!(lr && lr.width > 0 && lr.height > 0),
            sameRow: !!(pr && lr && Math.abs(pr.top - lr.top) < 2 && pr.left < lr.left), btnH: pr ? Math.round(pr.height) : 0,
            airW: ar ? Math.round(ar.width) : 0, airRight: ar ? Math.round(ar.right) : 0, airTxt: air ? air.textContent : '',
            inQrPane: !!(document.getElementById('v363PaneQr') && document.getElementById('v363PaneQr').contains(air)) }); }"""))
        check('D1 QR·명함 탭 안에 밀기·당기기 카드 — 접힘 없음(compact · 두 버튼 같은 줄 · 바로 보임) · "↑ 위로 밀어 보내기" / "↓ 아래로 당겨 받기"',
              D0['air'] and D0['inQrHost'] and D0['inQrPane'] and D0['compact'] == '1' and D0['state'] == 'open' and 'collapsed' not in D0['cls']
              and D0['pushVis'] and D0['pullVis'] and D0['sameRow'] and D0['btnH'] >= 36
              and D0['pushTxt'] == '↑ 위로 밀어 보내기' and D0['pullTxt'] == '↓ 아래로 당겨 받기'
              and D0['airW'] <= 330 and D0['airRight'] <= 390 and '60초' in D0['airTxt'], D0)
        pg.screenshot(path=os.path.join(SHOTS, 'v363_390_dark_add_qr_air.png'))
        pg.evaluate("() => { document.getElementById('v347AirPushBtn').click(); }")
        pg.wait_for_timeout(500)
        D1 = json.loads(pg.evaluate("""() => JSON.stringify({ open: !!(document.getElementById('v347Modal') && !document.getElementById('v347Modal').hidden),
          title: (document.getElementById('v347ModalTitle')||{}).textContent || '', status: (document.getElementById('v347AirStatus')||{}).textContent || '',
          txt: (document.getElementById('v347AirTxt')||{}).textContent || '' })"""))
        check('D2 ↑ 위로 밀어 보내기 → 60초 대기 안내(📡 60초 동안 기다리는 중… · 남은 시간) 모달',
              D1['open'] and '밀기' in D1['title'] and '60초' in D1['status'] and '남은 시간' in D1['txt'], D1)
        pg.evaluate("() => { var b=document.getElementById('v347AirCancel'); if(b) b.click(); }")
        pg.wait_for_timeout(300)
        D2 = json.loads(pg.evaluate("() => JSON.stringify({ modalClosed: document.getElementById('v347Modal').hidden, addStill: !document.getElementById('v363Add').hidden })"))
        check('D3 대기 취소 → 대기 모달 닫힘 · Bee 친구 추가 모달 유지', D2['modalClosed'] and D2['addStill'], D2)
        pg.evaluate("() => { window.jb347Ch3.airPull(); }")
        pg.wait_for_timeout(900)
        D3 = json.loads(pg.evaluate("() => JSON.stringify({ open: !!(document.getElementById('v347Modal') && !document.getElementById('v347Modal').hidden), status: (document.getElementById('v347AirStatus')||{}).textContent || '', state: (document.getElementById('v347AirStatus')||{}).getAttribute ? document.getElementById('v347AirStatus').getAttribute('data-v347-air-state') : '' })"))
        check('D4 ↓ 아래로 당겨 받기(서버 없음) → "근처에 대기 중인 카드가 없어요" 안내 폴백', D3['open'] and D3['state'] == 'none' and '대기 중인 카드가 없어요' in D3['status'], D3)
        pg.evaluate("() => { var b=document.getElementById('v347AirCancel'); if(b) b.click(); }")
        pg.wait_for_timeout(250)
        check('D5 밀기·당기기 흐름 pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        # ============================================================
        # D6~D8. 서버 /ch3/airdrop 연동 — push · pull 연결
        # ============================================================
        ctx, pg, errs, cfg = fresh(api=True, pre_extra="localStorage.setItem('jb_ch3_mock_v1','1');")
        open_friends(pg)
        open_add(pg)
        pg.evaluate("() => { var p=document.getElementById('v347AirPushBtn'); if(p) p.click(); }")
        pg.wait_for_timeout(500)
        push_called = [c for c in cfg['api_calls'] if '/airdrop/push' in c]
        check('D6 ↑ 밀어 보내기(서버) → POST /ch3/airdrop/push 호출 · 60초 대기 모달', len(push_called) >= 1 and pg.evaluate("() => !document.getElementById('v347Modal').hidden") is True, push_called[:2])
        pg.evaluate("() => { var b=document.getElementById('v347AirCancel'); if(b) b.click(); }")
        pg.wait_for_timeout(300)
        pg.evaluate("() => { var p=document.getElementById('v347AirPullBtn'); if(p) p.click(); }")
        pg.wait_for_timeout(900)
        pull_called = [c for c in cfg['api_calls'] if '/airdrop/pull' in c]
        D7 = json.loads(pg.evaluate("() => JSON.stringify({ status: (document.getElementById('v347AirStatus')||{}).textContent || '', state: (document.getElementById('v347AirStatus')||{}).getAttribute ? document.getElementById('v347AirStatus').getAttribute('data-v347-air-state') : '', req: (document.getElementById('v347AirReq')||{}).textContent || '' })"))
        check('D7 ↓ 당겨 받기(서버) → POST /ch3/airdrop/pull · 응답 카드 → "🎉 연결됐어요 — Yuki님의 명함 카드" + [친구 요청 보내기]',
              len(pull_called) >= 1 and D7['state'] == 'got' and 'Yuki' in D7['status'] and '연결됐어요' in D7['status'] and D7['req'] == '친구 요청 보내기', (pull_called[:1], D7))
        pg.evaluate("() => { var b=document.getElementById('v347AirReq'); if(b) b.click(); }")
        pg.wait_for_timeout(300)
        # v368: [친구 요청 보내기] → 실제 POST /friends/request {userId:card.userId} · 성공하면 「신청함」 비활성 유지(모달 유지) · 닫기는 [닫기]
        D8 = json.loads(pg.evaluate("() => JSON.stringify({ btn: (document.getElementById('v347AirReq')||{}).textContent || '', dis: !!(document.getElementById('v347AirReq')||{}).disabled, open: !!(document.getElementById('v347Modal') && !document.getElementById('v347Modal').hidden), toast: (function(){ var t=document.getElementById('ch3Toast'); return (t && t.classList.contains('show')) ? t.textContent : ''; })() })"))
        check('D8 친구 요청 보내기 → POST /friends/request {userId:u_yuki} · 토스트 "친구 신청을 보냈어요" · 버튼 「신청함」 비활성 · 모달 유지 · pageerror 0',
              any(c.startswith('POST ') and '/ch3/friends/request' in c for c in cfg['api_calls']) and D8['toast'] == '친구 신청을 보냈어요'
              and D8['btn'] == '신청함' and D8['dis'] is True and D8['open'] is True and len(errs) == 0, (cfg['api_calls'][-2:], D8, errs[:3]))
        pg.evaluate("() => { var b=document.getElementById('v347AirCancel'); if(b) b.click(); }")
        pg.wait_for_timeout(250)
        check('D8b [닫기] → 모달 닫힘', pg.evaluate("() => document.getElementById('v347Modal').hidden") is True)
        ctx.close()

        # ============================================================
        # E. ⑤ Bee ID 탭 — 검색 · 친구 신청 · 내 ID 미발급 → ID 만들기
        # ============================================================
        ctx, pg, errs, cfg = fresh(pre_extra="localStorage.setItem('jb_ch3_mock_v1','1');")
        open_friends(pg)
        open_add(pg, tab='id')
        E0 = json.loads(pg.evaluate(r"""() => JSON.stringify({
          tab: window.jb363Add.tab(), pane: !!document.getElementById('v363PaneId'), paneQr: !!document.getElementById('v363PaneQr'),
          sel: Array.from(document.querySelectorAll('#v363Add .v363-tab')).filter(function(b){ return b.classList.contains('on'); }).map(function(b){ return b.textContent.trim(); }),
          mine: (document.getElementById('v363IdMine')||{}).textContent || '', mineBtn: (document.getElementById('v363IdMine')||{}).tagName || '',
          hint: (document.getElementById('v363IdHint')||{}).textContent || '',
          ph: (document.getElementById('v363IdInput')||{}).getAttribute ? document.getElementById('v363IdInput').getAttribute('placeholder') : '',
          btn: (document.getElementById('v363IdSearchBtn')||{}).textContent || '',
          txt: (document.getElementById('v363Add')||{}).textContent || ''
        })"""))
        check('E1 Bee ID(친구 검색) 탭 클릭 → 패널 표시(활성 탭 친구 검색) · 내 Bee ID 미발급 → "ID 만들기" 버튼 · 안내 · 검색칸("@ID 또는 닉네임으로 검색") · [검색]',
              E0['tab'] == 'id' and E0['pane'] and not E0['paneQr'] and E0['sel'] == ['친구 검색']
              and E0['mine'] == 'ID 만들기' and E0['mineBtn'] == 'BUTTON' and '검색' in E0['btn']
              and E0['ph'] == '@ID 또는 닉네임으로 검색' and '친구 신청' in E0['hint'], E0)
        check('E2 Bee ID 탭에 연락처 자동 매칭 UI 없음(연락처 동기화·주소록 텍스트 0)',
              ('연락처' not in E0['txt']) and ('주소록' not in E0['txt']) and ('contacts' not in E0['txt'].lower()))
        pg.screenshot(path=os.path.join(SHOTS, 'v363_390_dark_add_id.png'))
        # 검색 (mock 로컬 목록) → travel_kr
        pg.fill('#v363IdInput', 'travel_kr')
        pg.evaluate("() => { document.getElementById('v363IdSearchBtn').click(); }")
        pg.wait_for_timeout(500)
        E3 = json.loads(pg.evaluate(r"""() => JSON.stringify({
          n: document.querySelectorAll('#v363IdResults .v363-idcard').length,
          cards: Array.from(document.querySelectorAll('#v363IdResults .v363-idcard')).map(function(c){ return c.textContent.replace(/\s+/g, ' ').trim(); }),
          usable: Array.from(document.querySelectorAll('#v363IdResults .v363-idadd')).map(function(b){ return { t: b.textContent, dis: !!b.disabled }; }),
          note: (document.getElementById('v363IdNote')||{}).textContent || '', noteHidden: (document.getElementById('v363IdNote')||{}).hidden,
          handle: document.querySelector('#v363IdResults .v363-idhandle') ? document.querySelector('#v363IdResults .v363-idhandle').textContent : '',
          avImg: !!(document.querySelector('#v363IdResults .v363-idav img')),
          overflow: document.documentElement.scrollWidth > window.innerWidth
        })"""))
        check('E3 @ID 검색(travel_kr) → 결과 카드(아바타 · 닉네임 · 국기/국가 · @travel_kr · [친구 신청]) · 로컬 폴백 안내 · 넘침 0',
              E3['n'] >= 1 and E3['handle'] == '@travel_kr' and E3['avImg'] and E3['usable'] and E3['usable'][0]['t'] == '친구 신청'
              and E3['usable'][0]['dis'] is False and E3['noteHidden'] is False and not E3['overflow'], E3)
        # 친구 신청
        pg.evaluate("() => { var b=document.querySelector('#v363IdResults .v363-idadd'); if(b) b.click(); }")
        pg.wait_for_timeout(600)
        E4 = json.loads(pg.evaluate(r"""() => JSON.stringify({
          btn: (document.querySelector('#v363IdResults .v363-idadd')||{}).textContent || '',
          dis: !!(document.querySelector('#v363IdResults .v363-idadd')||{}).disabled,
          ls: localStorage.getItem('jb361_friend_req_v1') || '',
          toast: (function(){ var t=document.getElementById('ch3Toast'); return (t && t.classList.contains('show')) ? t.textContent : ''; })(),
          v361Shows: (document.getElementById('v361SearchResults')||{}).textContent || ''
        })"""))
        req_ok = False
        try:
            req_ok = 'u_demo_travelkr' in json.loads(E4['ls'] or '{}')
        except Exception:  # noqa: BLE001
            req_ok = False
        check('E4 [친구 신청] → v361 저장(jb361_friend_req_v1)에 u_demo_travelkr 기록 · 버튼 "신청함"(disabled) · 안내 토스트',
              req_ok and E4['btn'] == '신청함' and E4['dis'] is True and ('신청' in E4['toast'] or '저장' in E4['toast']), E4)
        pg.screenshot(path=os.path.join(SHOTS, 'v363_390_dark_add_id_result.png'))
        # 검색 결과 없음
        pg.fill('#v363IdInput', 'zzzz_no_such_id')
        pg.evaluate("() => { document.getElementById('v363IdSearchBtn').click(); }")
        pg.wait_for_timeout(400)
        E5 = json.loads(pg.evaluate("() => JSON.stringify({ empty: (document.querySelector('#v363IdResults .v363-idempty')||{}).textContent || '', cards: document.querySelectorAll('#v363IdResults .v363-idcard').length })"))
        check('E5 없는 ID 검색 → "검색 결과가 없어요" · 결과 카드 0', E5['empty'] == '검색 결과가 없어요' and E5['cards'] == 0, E5)
        # 내 ID 미발급 → ID 만들기 클릭 → 프로필 편집 시트(v361 ID 칸)
        pg.evaluate("() => { document.getElementById('v363IdMine').click(); }")
        pg.wait_for_timeout(600)
        E6 = json.loads(pg.evaluate("""() => JSON.stringify({ addHidden: document.getElementById('v363Add').hidden, sheet: !!document.querySelector('.ch3-sheet'),
          field: !!document.getElementById('v361HandleField'), input: !!document.getElementById('v361HandleInput') })"""))
        check('E6 "ID 만들기" → Bee 친구 추가 닫힘 · 프로필 편집 시트 + v361 ID 입력칸(#v361HandleField) 열림',
              E6['addHidden'] and E6['sheet'] and E6['field'] and E6['input'], E6)
        check('E7 Bee ID 탭 흐름 pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        # ============================================================
        # F. @ID 발급된 사용자 — 카드에 @ID 표시 · Bee ID 탭 내 ID 칩 · 기존 ID 1회 제한 유지
        # ============================================================
        ctx, pg, errs, cfg = fresh(pre_extra="localStorage.setItem('jb_ch3_mock_v1','1');localStorage.setItem('jb361_handle_v1', JSON.stringify({handle:'jun_kr',changedCount:0,everIssued:true}));")
        open_friends(pg)
        open_add(pg)
        F0 = json.loads(pg.evaluate("""() => JSON.stringify({ id: (document.getElementById('v363QrId')||{}).textContent || '', makeBtn: !!(document.getElementById('v363QrId') && document.getElementById('v363QrId').getAttribute('data-v363-makeid') === '1'), tag: (document.getElementById('v363QrId')||{}).tagName || '' })"""))
        check('F1 @ID 발급 상태 — 명함 카드에 "@jun_kr" 표시(ID 만들기 칩 없음 · SPAN)', F0['id'] == '@jun_kr' and not F0['makeBtn'] and F0['tag'] == 'SPAN', F0)
        pg.evaluate("() => { document.getElementById('v363TabId').click(); }")
        pg.wait_for_timeout(300)
        F1 = json.loads(pg.evaluate("""() => JSON.stringify({ mine: (document.getElementById('v363IdMine')||{}).textContent || '', tag: (document.getElementById('v363IdMine')||{}).tagName || '' })"""))
        check('F2 Bee ID 탭 내 ID 칩 → "@jun_kr"(버튼 아님 · SPAN)', F1['mine'] == '@jun_kr' and F1['tag'] == 'SPAN', F1)
        pg.screenshot(path=os.path.join(SHOTS, 'v363_390_dark_add_id_myid.png'))
        pg.evaluate("() => { document.getElementById('v363AddClose').click(); }")
        pg.wait_for_timeout(400)
        F2 = json.loads(pg.evaluate("""() => JSON.stringify({ addHidden: document.getElementById('v363Add').hidden, ch3: !!(document.getElementById('ch3App') && !document.getElementById('ch3App').hidden), tab: (window.JB_CH3_MESSENGER.getState()||{}).tab || '' })"""))
        check('F3 ✕ 닫기 → 모달 닫힘 · 친구 탭 복귀 · pageerror 0', F2['addHidden'] and F2['ch3'] and F2['tab'] == 'friends' and len(errs) == 0, (F2, errs[:2]))
        # ← 뒤로가기 · Escape
        open_add(pg)
        pg.evaluate("() => { document.getElementById('v363AddBack').click(); }")
        pg.wait_for_timeout(300)
        F3 = pg.evaluate("() => document.getElementById('v363Add').hidden")
        check('F4 ← 뒤로가기 → 모달 닫힘(친구 탭)', F3 is True)
        open_add(pg)
        pg.keyboard.press('Escape')
        pg.wait_for_timeout(300)
        F4 = pg.evaluate("() => document.getElementById('v363Add').hidden")
        check('F5 Esc → 모달 닫힘', F4 is True)
        # 탭 왕복
        open_add(pg)
        pg.evaluate("() => { document.getElementById('v363TabId').click(); }")
        pg.wait_for_timeout(300)
        F5 = json.loads(pg.evaluate("() => JSON.stringify({ idPane: !!document.getElementById('v363PaneId'), tabAttr: document.getElementById('v363Add').getAttribute('data-v363-tab') })"))
        pg.evaluate("() => { document.getElementById('v363TabQr').click(); }")
        pg.wait_for_timeout(400)
        F6 = json.loads(pg.evaluate("() => JSON.stringify({ qrPane: !!document.getElementById('v363PaneQr'), canvas: !!document.getElementById('v363QrCanvas'), air: !!document.getElementById('v347AirCard'), tabAttr: document.getElementById('v363Add').getAttribute('data-v363-tab') })"))
        check('F6 탭 왕복(Bee ID ↔ QR·명함) → 패널 · QR 캔버스 · 밀기·당기기 카드 다시 그려짐 · pageerror 0',
              F5['idPane'] and F5['tabAttr'] == 'id' and F6['qrPane'] and F6['canvas'] and F6['air'] and F6['tabAttr'] == 'qr' and len(errs) == 0, (F5, F6, errs[:2]))
        ctx.close()

        # ============================================================
        # G. ⑥ 다크/라이트 · 390/360 — 겹침·잘림 없음
        # ============================================================
        for theme, w, tag in [('dark', 390, '390_dark'), ('light', 390, '390_light'), ('dark', 360, '360_dark'), ('light', 360, '360_light')]:
            ctx, pg, errs, cfg = fresh(w=w, theme=theme, pre_extra="localStorage.setItem('jb_ch3_mock_v1','1');")
            open_friends(pg)
            open_add(pg)
            G0 = json.loads(pg.evaluate(r"""() => {
              var m = document.getElementById('v363Add'), c = document.getElementById('v363AddCard');
              var cr = c.getBoundingClientRect(), mr = m.getBoundingClientRect();
              function R(id){ var e = document.getElementById(id); if(!e) return null; var r = e.getBoundingClientRect(); return { l: Math.round(r.left), r: Math.round(r.right), t: Math.round(r.top), b: Math.round(r.bottom), w: Math.round(r.width), h: Math.round(r.height), clip: e.scrollWidth > e.clientWidth + 1 }; }
              var ids = ['v363AddBack','v363AddClose','v363AddTitle','v363TabQr','v363TabCard','v363TabId','v363QrCard','v363QrName','v363QrId','v363QrCanvas','v363ShareBtn','v363QrScanBtn','v363CopyBtn','v347AirCard','v347AirPushBtn','v347AirPullBtn'];
              var out = {}; for(var i = 0; i < ids.length; i++) out[ids[i]] = R(ids[i]);
              var fr = document.querySelector('#v363QrCard .v363-qrframe'); var frR = fr ? fr.getBoundingClientRect() : null;
              var nmR = document.getElementById('v363QrName').getBoundingClientRect(), idR = document.getElementById('v363QrId').getBoundingClientRect();
              return JSON.stringify({ card: {l: Math.round(cr.left), r: Math.round(cr.right), t: Math.round(cr.top), b: Math.round(cr.bottom)},
                modal: {l: Math.round(mr.left), r: Math.round(mr.right)}, out: out,
                frameT: frR ? Math.round(frR.top) : 0, nameB: Math.round(nmR.bottom), idB: Math.round(idR.bottom),
                overflow: document.documentElement.scrollWidth > window.innerWidth,
                tabsCount: document.querySelectorAll('#v363Add .v363-tab').length,
                titleColor: getComputedStyle(document.getElementById('v363AddTitle')).color,
                cardBg: getComputedStyle(document.getElementById('v363QrCard')).backgroundImage,
                bodyBg: getComputedStyle(document.getElementById('v363AddCard')).backgroundColor,
                scrollable: (function(){ var b=document.getElementById('v363Body'); return b.scrollHeight > b.clientHeight; })()
              }); }"""))
            o = G0['out']
            within = (G0['card']['l'] >= 0 and G0['card']['r'] <= w and G0['modal']['l'] >= 0 and G0['modal']['r'] <= w)
            no_clip = all((o[k] is None) or (not o[k]['clip']) for k in ['v363TabQr', 'v363TabCard', 'v363TabId', 'v363ShareBtn', 'v363QrScanBtn', 'v363CopyBtn', 'v347AirPushBtn', 'v347AirPullBtn'])
            inside = all(o[k] is not None and o[k]['l'] >= 0 and o[k]['r'] <= w for k in ['v363QrCard', 'v363ShareBtn', 'v363QrScanBtn', 'v363CopyBtn', 'v347AirCard'])
            not_overlap = o['v363QrCard']['b'] <= o['v363ShareBtn']['t'] + 1 and o['v363ShareBtn']['b'] <= o['v363QrScanBtn']['t'] + 1
            qr_stack = G0['nameB'] <= G0['idB'] + 1 and G0['idB'] <= G0['frameT'] + 1
            check('G[%s] 모달·카드 화면 안 · 버튼 잘림 0 · 카드↔공유↔보조버튼 겹침 0 · 닉네임↔ID↔QR 겹침 0 · 가로 넘침 0 · 3탭(QR·명함·친구 검색)' % tag,
                  within and no_clip and inside and not_overlap and qr_stack and not G0['overflow'] and G0['tabsCount'] == 3,
                  (G0['card'], round(o['v363QrCard']['b']), o['v363ShareBtn']['t'], o['v363ShareBtn']['b'], o['v363QrScanBtn']['t'], G0['idB'], G0['frameT']))
            if theme == 'dark':
                dark_ok = G0['cardBg'] != 'none' and G0['bodyBg'] != 'rgb(242, 243, 245)'
                check('G[%s] 다크 — 모달 배경 어두움 · 카드(크림/노랑) 유지' % tag, dark_ok, (G0['bodyBg'], G0['titleColor']))
            else:
                light_ok = G0['bodyBg'] == 'rgb(242, 243, 245)'
                check('G[%s] 라이트 — 모달 배경 #F2F3F5 · 카드(크림/노랑) 유지' % tag, light_ok, (G0['bodyBg'], G0['cardBg'][:40]))
            pg.screenshot(path=os.path.join(SHOTS, 'v363_%s_add_qr.png' % tag))
            pg.evaluate("() => { document.getElementById('v363TabId').click(); }")
            pg.wait_for_timeout(400)
            G1 = json.loads(pg.evaluate(r"""() => {
              function R(id){ var e = document.getElementById(id); if(!e) return null; var r = e.getBoundingClientRect(); return { l: Math.round(r.left), r: Math.round(r.right), clip: e.scrollWidth > e.clientWidth + 1 }; }
              var out = {}; ['v363IdMine','v363IdInput','v363IdSearchBtn','v363IdHint','v363TabId'].forEach(function(k){ out[k] = R(k); });
              return JSON.stringify({ out: out, overflow: document.documentElement.scrollWidth > window.innerWidth });
            }"""))
            o2 = G1['out']
            ok2 = (not G1['overflow'] and all(o2[k] and o2[k]['l'] >= 0 and o2[k]['r'] <= w and not o2[k]['clip'] for k in ['v363IdMine', 'v363IdInput', 'v363IdSearchBtn']))
            check('G[%s] Bee ID 탭 — 내 ID 칩·검색칸·[검색] 화면 안 · 잘림 0 · 넘침 0' % tag, ok2, o2)
            pg.screenshot(path=os.path.join(SHOTS, 'v363_%s_add_id.png' % tag))
            check('G[%s] pageerror 0' % tag, len(errs) == 0, errs[:2])
            ctx.close()

        # ============================================================
        # H. ⑦ 7개 국어 — 비한국어 한글 0 · 버전 1.0.165
        # ============================================================
        for lang in LANGS:
            ctx, pg, errs, cfg = fresh(lang=lang, pre_extra="localStorage.setItem('jb_ch3_mock_v1','1');")
            open_friends(pg)
            open_add(pg)
            H0 = json.loads(pg.evaluate(r"""() => JSON.stringify({
              ver: (document.querySelector('.footver')||{}).textContent || '', code: String(window.jb363Add ? (window.jb363Add.version || 0) : 0), addVer: window.jb363Add ? window.jb363Add.version : 0,
              title: (document.getElementById('v363AddTitle')||{}).textContent || '',
              tabs: Array.from(document.querySelectorAll('#v363Add .v363-tab')).map(function(b){ return b.textContent.trim(); }),
              bodyTxt: (document.getElementById('v363Add')||{}).textContent || '',
              name: (document.getElementById('v363QrName')||{}).textContent || '',
              tbTxt: (document.getElementById('ch3AddFriendBtn')||{}).getAttribute ? document.getElementById('ch3AddFriendBtn').getAttribute('aria-label') : '',
              airTxt: (document.getElementById('v347AirCard')||{}).textContent || ''
            })"""))
            pg.evaluate("() => { document.getElementById('v363TabId').click(); }")
            pg.wait_for_timeout(300)
            H1 = pg.evaluate("() => (document.getElementById('v363Add')||{}).textContent || ''")
            all_txt = (H0['bodyTxt'] + ' ' + H0['title'] + ' ' + H0['tbTxt'] + ' ' + H0['airTxt'] + ' ' + H1).replace(H0.get('name') or '\u0000', '')
            ko_leak = bool(HANGUL.search(all_txt)) if lang != 'ko' else False
            if lang == 'ko':
                check('H[ko] 한국어 — 제목 "Bee 친구 추가" · (v372) 탭 [QR, 명함, 친구 검색] · 푸터 버전 · jb363Add.version 372',
                      H0['title'] == 'Bee 친구 추가' and H0['tabs'] == ['QR', '명함', '친구 검색'] and 'June bee Version 1.0.172' in H0['ver'] and H0['addVer'] == 372,
                      (H0['title'], H0['tabs'], H0['ver']))
            else:
                check('H[%s] 모달 전체 문구(제목·탭·카드·버튼·밀기·당기기·Bee ID)에 한글 0 · 제목 번역됨' % lang,
                      ko_leak is False and H0['title'] != 'Bee 친구 추가' and H0['title'] != '' and H0['tabs'][0] != 'QR·명함', H0['title'])
            if lang in ('en', 'ja'):
                pg.evaluate("() => { document.getElementById('v363TabQr').click(); }")
                pg.wait_for_timeout(300)
                pg.screenshot(path=os.path.join(SHOTS, 'v363_390_dark_add_%s.png' % lang))
            check('H[%s] pageerror 0' % lang, len(errs) == 0, errs[:2])
            ctx.close()

        browser.close()
except Exception as exc:  # noqa: BLE001
    import traceback
    traceback.print_exc()
    check('Playwright 섹션 실행', False, str(exc)[:300])

# ======================================================================
print('\n=== v363 checks: %d개 · PASS %d · FAIL %d ===' % (checks[0], checks[0] - len(fails), len(fails)))
print('SHOTS:', SHOTS)
if fails:
    print('FAIL 목록:', ', '.join(fails))
sys.exit(1 if fails else 0)
