#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v387 검사 — June bee v387 (1.0.187 / versionCode 387) · 55번 + 58번 QA 14장
  ① 55번  — 예시/더미 데이터 제거(빈 BeeChat · 빈 추천 · 빈 대화방 · 빈 검색 · 빈 예약)
  ② 58-4  — BeeChat 친구 목록 「즐겨찾기 친구」 섹션 · 행/카드 ☆★ 토글 · 0명 숨김
  ③ 58-1  — AI 대화 안내 문구 · 일반 질문 칩 혼합(좌측 잘림 0)
  ④ 58-2/3 — 동행·번개 성별 2종(누구나/여성만 · 남성만 제거 · 다크에서도 선택 표시) · 탭별 + 방 만들기 분리
  ⑤ 58-5  — 친구 검색 QR/명함 버튼 · 받은/보낸 친구 요청 복구 · 주변 친구 찾기 타임아웃/권한(무한 대기 0)
  ⑥ 58-6  — 명함 지갑 타인 명함만 · [친구 추가] 1탭 · 내 명함 삭제 · 미니 QR 항상 ON(토글 제거)
  ⑦ 58-7  — BeeChat 설정 알림 방식 · 스위치 3종 상태/색상(라이트·다크)
  ⑧ 58-8  — 프로필 사진 label+화면 밖 input · 사진 선택/재선택
  ⑨ 버전 1.0.187 · 공지 7개 국어 · 미러 해시 · esprima · links.html 0줄 · 360px · 다크 · pageerror 0
  실행: LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v387_qa_clean_beechat_card_profile.py
"""
import base64, hashlib, json, os, re, subprocess, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MOD_DIR = os.path.join(ROOT, 'modules')
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android/app/src/main/assets')
SHOTS = '/workspace/work/v387-shots'
os.makedirs(SHOTS, exist_ok=True)
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]')
EMOJI = re.compile('[\U0001F000-\U0001FAFF\u2600-\u26FF\u2700-\u27BF\uFE0F\u200D]')
BASE_COMMIT = '8816a9d273f3e31dc88e9f7811593aa7c8b7c9dd'

PASS = 0; FAIL = 0; FAILED = []
def check(name, cond, detail=''):
    global PASS, FAIL
    if cond:
        PASS += 1; print('  OK   ' + name)
    else:
        FAIL += 1; FAILED.append(name); print('  FAIL ' + name + ('   ' + str(detail)[:1200] if detail != '' else ''))
def mod(f): return open(os.path.join(MOD_DIR, f), encoding='utf-8').read()
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()

html = open(INDEX, encoding='utf-8').read()
NOTICES = mod('notices.js'); CH3 = mod('ch3-messenger.js'); CH3ID = mod('v361-beechat-id.js')
V348 = mod('v348-meet.js'); V366G = mod('v366-groups.js'); V370P = mod('v370-profile.js')
V374C = mod('v374-cards.js'); V375C = mod('v375-cards.js'); V376C = mod('v376-card.js')
V383 = mod('v383-ai-chat.js'); V387 = mod('v387-fixes.js'); GEMS = mod('v347-gems.js')
V160 = mod('v160-i18n.js'); V349 = mod('v349-fixes.js'); V342 = mod('v342-beechat-error-report.js')
GRADLE_TXT = open(os.path.join(ROOT, 'android/app/build.gradle.kts'), encoding='utf-8').read()
MAIN_KT = open(os.path.join(ROOT, 'android/app/src/main/java/com/junseongwon/translatorvoice/MainActivity.kt'), encoding='utf-8').read()

# ============================================================
print('\n[⓪ 버전 1.0.187 / 387 · 미러 · esprima · 로더 · 공지 · links.html · 정적]')
# ============================================================
check('⓪-1 build.gradle.kts versionCode 387 · versionName "1.0.187" · useLegacyPackaging = false',
      re.search(r'versionCode\s*=\s*387\b', GRADLE_TXT) is not None and 'versionName = "1.0.187"' in GRADLE_TXT
      and 'useLegacyPackaging = false' in GRADLE_TXT)
idx_bytes = os.path.getsize(INDEX)
check('⓪-2 index.html 버전 — 1.0.187 푸터 2곳 · V265_VERSION 187/387 · ver 폴백 187 · 1.0.186 0 · 용량 ≤ 4,300,000 B (%d B) · v387 인라인 코드 없음' % idx_bytes,
      html.count('June bee Version 1.0.187') == 2 and "var V265_VERSION = '1.0.' + '187', V265_VERSION_CODE = 387;" in html
      and "if(!ver) ver = '1.0.' + '187';" in html and '1.0.186' not in html and idx_bytes <= 4300000
      and 'v387-fixes' not in html and 'v387Fixes' not in html)
check('⓪-3 v160 appVersion 1.0.187 (7개) · v349 verFallback 1.0.187 (7개) · v342 오류보고 1.0.187/387',
      V160.count('June bee Version 1.0.187') == 7 and V349.count('June bee Version 1.0.187') == 7
      and "var VERSION = '1.0.187', VERSION_CODE = 387;" in V342)
check('⓪-4 v387 모듈 존재 · v387-loader(v347-gems · files [\'v387-fixes.js\'] · async=false · data-v387-mod · version 387)',
      os.path.exists(os.path.join(MOD_DIR, 'v387-fixes.js')) and 'v387Loader' in GEMS and "['v387-fixes.js']" in GEMS
      and "sc.setAttribute('data-v387-mod', files[i]);" in GEMS and 'var VERSION = 387;' in V387 and 'window.jb387Fixes' in V387)
mism = []
for f in ['index.html'] + ['modules/' + x for x in sorted(os.listdir(ASSETS + '/modules')) if x.endswith('.js')]:
    rp = os.path.join(ROOT, f); ap = os.path.join(ASSETS, f)
    if not os.path.exists(ap) or not os.path.exists(rp) or sha(rp) != sha(ap): mism.append(f)
check('⓪-5 assets 미러 해시 일치 (index.html + modules/*.js · v387-fixes.js 포함)', mism == [] and os.path.exists(ASSETS + '/modules/v387-fixes.js'), mism[:4])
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
ttls = [('ko', 'June bee v387 업데이트'), ('en', 'June bee v387 Update'), ('ja', 'June bee v387 アップデート'),
        ('zh', 'June bee v387 更新'), ('th', 'June bee v387 อัปเดต'), ('vi', 'June bee v387 cập nhật'), ('es', 'June bee v387 actualización')]
for lg, ttl in ttls:
    mm = re.search(r"(?<![\w])" + lg + r":'((?:[^'\\]|\\.)*)'", mb.group(1), re.S) if mb else None
    if not mm or not mm.group(1).startswith('<div class="ncard"><b class="nttl">' + ttl + '</b>'):
        ok7 = False; det7.append(lg + ':top'); continue
    head = mm.group(1).split('</div>', 1)[0]
    if EMOJI.search(head): ok7 = False; det7.append(lg + ':emoji')
    if lg != 'ko' and HANGUL.search(head): ok7 = False; det7.append(lg + ':hangul')
    if not mm.group(1).split('</div>', 1)[1].startswith('<div class="ncard"><b class="nttl">June bee v386'):
        ok7 = False; det7.append(lg + ':2nd')
check('⓪-7 notices.js 최상단 v387 공지 7개 국어 · 제목 이모지 0 · 비한국어 한글 0 · 바로 아래 v386 카드', ok7, det7)
mko = re.search(r"(?<![\w])ko:'((?:[^'\\]|\\.)*)'", mb.group(1), re.S) if mb else None
nb = mko.group(1) if mko else ''
check('⓪-8 v387 한국어 공지 핵심 항목 (예시·친구·추천·샘플 대화방 · AI 대화 · 성별 · 방 만들기 · 즐겨찾기 · QR·명함 · 친구 요청 · 주변 친구 · 명함 지갑 · 친구 추가 · 삭제 · 미니 QR · 알림 방식 · 다크 · 프로필 사진)',
      all(x in nb for x in ['예시 친구', '추천 친구', '샘플 대화방', '여행 질문 · 맛집 추천 · 자동 예약까지', '누구나·여성만', '방 만들기', '즐겨찾기 친구', 'QR·명함으로 찾기', '받은·보낸 친구 요청', '주변 친구 찾기', '명함 지갑', '친구 추가', '내 명함은 삭제', '미니 QR', '알림 방식', '프로필 사진']))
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
is_merge = any(set(l.split()) == {BASE_COMMIT, '1e5dd4462098f0ec0e3e5c8ed9dd1de656317149'} for l in mlines)
check('⓪-10 origin/main = 8816a9d2·1e5dd446(v387) --no-ff 머지 포함 · HEAD=origin/main · 현재 브랜치 main',
      is_merge and om == hd and br == 'main', (om, br, hd, mlines[:3]))
# 55번 정적
check('⓪-11 55번 정적 — seedMock 빈 상태(profiles:{} friendships:{} rooms:[]) · seedDemoMock 은 QA 전용 · v387.seedDemo 노출 · SAMPLE_DIR 비움 · 설정에서 데모 안내/초기화 제거',
      re.search(r"function seedMock\(\) \{\s*return \{\s*v: 1,", CH3) is not None and 'profiles: {}, friendships: {}, incoming: {}, outgoing: {}, declined: {}, blocked: [], rooms: []' in CH3
      and 'function seedDemoMock()' in CH3 and 'seedDemo: function ()' in CH3 and 'clearDemo: function ()' in CH3
      and 'var SAMPLE_DIR = [];' in CH3ID and 'u_demo_travelkr' not in CH3ID
      and "if (isMock()) h += '<div class=\"ch3-reportnote\">' + esc(t('demoNote'))" not in CH3 and 'data-act="resetMock"' not in CH3)
# 58-1 정적
check('⓪-12 58-1 정적 — AI 대화 guide 문구 7개 국어("여행 질문 · 맛집 추천 · 자동 예약까지 뭐든 물어보세요") · GENERAL_CHIPS 3개 7개국어 · v383AiGuide · 칩 좌측 여백(first-child margin-left)',
      "여행 질문 · 맛집 추천 · 자동 예약까지 뭐든 물어보세요" in V383 and 'v383AiGuide' in V383 and 'GENERAL_CHIPS' in V383
      and all(x in V383 for x in ['공항 흡연실 어디?', '오늘 환율 얼마야?', '태국 기본 인사말'])
      and '.v383Chip:first-child{margin-left:12px}' in V383 and 'for (var i = 0; i < n; i++) { if (i < book.length) out.push(book[i]); if (i < gen.length) out.push(gen[i]); }' in V383
      and V383.count('guide: { ko:') == 1 and V383.count('GENERAL_CHIPS = [') == 1)
gs = re.search(r"guide: \{([^\n]*)\}", V383).group(1)
check('⓪-13 58-1 guide 7개 국어 모두 채움 (ko·en·ja·zh·th·vi·es)',
      all((lg + ':') in gs for lg in LANGS) and gs.count("ko: '") == 1)
# 58-2 / 58-3 정적
gchk = V348.split('v387 58-2: 성별 옵션은')[1][:600] if 'v387 58-2: 성별 옵션은' in V348 else ''
check('⓪-14 58-2 정적 — 성별 칩은 「누구나(all) / 여성만(female)」 2개만 · 남성만 버튼(data-gf="male") 없음 · male 초안은 all 로 정규화 · aria-pressed',
      'data-gf="all"' in gchk and 'data-gf="female"' in gchk and 'data-gf="male"' not in gchk.replace('「남성만」 버튼 제거', '')
      and "if (d.gf === 'male') d.gf = 'all';" in V348 and "gf: (d.gf === 'female' ? 'female' : 'all')" in V348
      and 'aria-pressed' in gchk)
check('⓪-15 58-3 정적 — v366-groups openMakeSheet 가 현재 탭(curTab)에 따라 comm=mkComm·mkGroup / meet=mkMeet·mkFlash 만 표시 · makeRows() 노출',
      "if (tab === 'meet') {\n      rows = makeRow('mkMeet', t('makeMeetKind'), t('makeMeetKindDesc')) +\n        makeRow('mkFlash', t('makeFlashKind'), t('makeFlashKindDesc'));" in V366G
      and "rows = makeRow('mkComm', t('makeComm'), t('makeCommDesc')) +\n        makeRow('mkGroup', t('makeGroup'), t('makeGroupDesc'));" in V366G
      and "makeRows: function(){ return curTab() === 'meet' ? ['mkMeet', 'mkFlash'] : ['mkComm', 'mkGroup']; }" in V366G)
# 58-4 정적
check('⓪-16 58-4 정적 — friendsHtml 즐겨찾기 섹션(v387FavSec · v387FavList) · 행 ☆★ 버튼(v387StarBtn · data-act=toggleFavFriend) · 0명 숨김 · 카드 시트 토글(v387FavBtn) · toggleFavFriend · LS_V366_FAV 재사용',
      'id="v387FavSec"' in CH3 and 'id="v387FavList"' in CH3 and 'v387StarBtn' in CH3 and 'data-act="toggleFavFriend"' in CH3
      and 'function toggleFavFriend(uid)' in CH3 and "v366MapSet(LS_V366_FAV, m);" in CH3 and 'v387FavBtn' in CH3
      and 'if (favs.length) {' in CH3 and "if (rest.length || !favs.length) {" in CH3)
# 58-5 정적
check('⓪-17 58-5 정적 — v370-profile 권한 게이트(locPermState·requestLocPerm·v372PermStatus/v372PermRequest) · nearGeo 7초 워치독 · apiFetch 9초 타임아웃 · 전체 워치독 18초(NEAR_WATCH)',
      'function locPermState()' in V370P and 'function requestLocPerm()' in V370P and 'v372PermStatus' in V370P and "B.v372PermRequest('loc')" in V370P
      and '}, 7000);' in V370P and 'timeout: 6000' in V370P and '}, 9000);' in V370P and 'NEAR_WATCH = setTimeout' in V370P and '}, 18000);' in V370P)
check('⓪-18 58-5 정적 — MainActivity 지오로케이션 권한 재시도(locRequestInFlight · REQ_LOC 후 locAsked 리셋 · REQ_V372_PERM 에서 대기 요청 해제 · 요청 실패 시 즉시 거절 응답)',
      'locRequestInFlight' in MAIN_KT and 'locAsked = false' in MAIN_KT and 'resolvePendingGeo()' in MAIN_KT
      and 'if (hasLocation()) { locDenied = false; locAsked = false; locRequestInFlight = false; resolvePendingGeo() }' in MAIN_KT
      and 'if (!locRequestInFlight) {' in MAIN_KT)
check('⓪-19 58-5 정적 — v387-fixes: 친구 검색 화면 QR/명함 버튼(v387QrFindBtn · data-v387-qr) · 받은/보낸 요청 섹션(v387ReqSec · data-v387-req accept/decline · 이 모듈이 #v363PaneId 위/아래에 주입)',
      'id="v387QrFindBtn" data-v387-qr="1"' in V387 and 'v387ReqSec' in V387 and 'data-v387-req="accept"' in V387 and 'data-v387-req="decline"' in V387
      and 'pane.insertBefore(box, pane.firstChild);' in V387 and 'pane.appendChild(sec);' in V387
      and "m.acceptFriend" in V387 and "m.declineFriend" in V387 and 'function sentList(st)' in V387)
# 58-6 정적
check('⓪-20 58-6 정적 — v374-cards 지갑 서브탭에서 내 명함(#v363CardHost 등) 숨김 유지(subNow===\'wallet\') · v387-fixes 지갑 [친구 추가](data-v387-fadd · "BeeChat에 등록된 ID가 없는 명함이에요")',
      "if (subNow === 'wallet')" in V374C and 'if (host) host.hidden = true;' in V374C and 'themeBar.hidden = true;' in V374C
      and "data-v387-fadd" in V387 and 'BeeChat에 등록된 ID가 없는 명함이에요' in V387 and 'function walletFriendAdd(id)' in V387)
check('⓪-21 58-6 정적 — 내 명함 삭제(v376MyDel · data-v376-mydel · myDelConfirm · openMyDelete/confirmMyDelete · LS_CLEARED 0장 허용) · 미니 QR 항상 ON(CX.qr = 1 · th.qr = 1 · 제너레이터 qr:1) · 토글 버튼 제거(#v376MineTools/#v376GenQrRow 에 .v376QrToggle 없음)',
      'class="v376MyDel"' in V376C and 'data-v376-mydel' in V376C and 'function confirmMyDelete()' in V376C and 'LS_CLEARED' in V376C
      and 'CX.qr = 1;' in V375C and 'th.qr = 1; th.q = (CX.q && CX.q.length === 2)' in V375C and 'qr: 1, q: [85, 76]' in V374C
      and "tools.innerHTML = '<button type=\"button\" id=\"v376NewCard\" class=\"v376ToolBtn\">' + esc(t('toolsNew')) + '</button>';" in V376C
      and "row.innerHTML = '<button type=\"button\" id=\"v376GenCancel\"" in V376C)
# 58-7 정적
check('⓪-22 58-7 정적 — v387 CSS: 다크에서도 ON 노란색(html[data-theme="dark"] #ch3App .ch3-switch.on / .ch3-segbtn.on / #v348SheetCard .v348shChip.on) · 라이트 OFF 트랙 어둡게(#BFC6D2)',
      'html[data-theme="dark"] #ch3App .ch3-switch.on{background:#FFD43B;border-color:#FFE066}' in V387
      and 'html[data-theme="dark"] #ch3App .ch3-segbtn.on{background:#FFD43B;border-color:#FFE066;color:#171200;box-shadow:none}' in V387
      and 'html[data-theme="dark"] #v348SheetCard .v348shChip.on{background:#FFD43B;border-color:#FFE066;color:#171200}' in V387
      and '#ch3App .ch3-switch{background:#BFC6D2;border:1.5px solid #98A1B0}' in V387)
# 58-8 정적
check('⓪-23 58-8 정적 — #v370AvPick 은 <label for="v370AvFile"> · input hidden 제거 후 화면 밖 투명(left:-9999px · 1px · opacity:0) · pickAvatar 는 preventDefault 없이 value 초기화 · onRootChange value=\'\' 유지',
      '<label class="ch3-btn v370avbtn" id="v370AvPick" data-act="pickAvatar" for="v370AvFile"' in CH3
      and '<input type="file" id="v370AvFile" accept="image/*" tabindex="-1" aria-hidden="true" style="position:absolute;left:-9999px;top:0;width:1px;height:1px;opacity:0">' in CH3
      and "if (act === 'pickAvatar') { try { var avInp0 = $('v370AvFile'); if (avInp0) avInp0.value = ''; } catch (eAv0) {} return; }" in CH3
      and "if (act === 'pickAvatar') { ev.preventDefault(); pickAvatarFile(); return; }" not in CH3
      and "try { tg.value = ''; } catch (eAf) {}" in CH3)

# ============================================================
BRIDGE = r"""
(() => {
  window.__vib=[]; window.__opened=[];
  try{ navigator.vibrate=function(p){ window.__vib.push(p); return true; }; }catch(e){}
  const base = {
    ping: () => 'ok', isOnline: () => true, hasMicPermission: () => true,
    getAudioRoute: () => JSON.stringify({route:'SPEAKER',a2dp:false,wired:false,ble:false,sco:false,bt:false}),
    isDebugBuild: () => true, isIgnoringBatteryOptimizations: () => true,
    loadAllPrefs: () => '{}', savePref: () => true, appToken: () => 'apptok_v387',
    beechatNotifMode: () => 'sound', beechatNotifSound: () => 'clean', beechatAllNotify: () => true, beechatGoogleClientId: () => '',
    beechatFcmToken: () => '', beechatPushDrain: () => '[]', getAudioDiag: () => '{}',
    hasNotificationPermission: () => true, requestNotificationPermission: () => true,
    hapticFeedback: () => { window.__vib.push('native'); return true; },
    openExternal: (u) => { window.__opened.push(String(u)); return true; }
  };
  window.AndroidBridge = new Proxy(base, { get(t, p){ if(p in t) return t[p]; if(typeof p === 'string' && p.startsWith('__')) return undefined; return function(){ return ''; }; } });
  window.AndroidNative = { ok: true, tts: true, sr: true, translate: true };
  window.__jb375GateBypass = 1;
})();
"""
def INIT(mode='offline'):
    return ("try{localStorage.setItem('ui_lang_v1','ko');"
            + ("localStorage.setItem('jb_ch3_session','sess_v387_0123456789abcdef');localStorage.setItem('jb318_tier','premium');" if mode == 'live' else "localStorage.setItem('jb318_tier','free');")
            + "localStorage.setItem('jb180_seen_v1','1');localStorage.setItem('jb271_tr_manual_done','1');localStorage.setItem('jb271_as_manual_done','1');localStorage.setItem('jb271_asst_manual_done','1');"
            + "localStorage.setItem('jb265_first_seen_v1','1');localStorage.setItem('jb265_first_notice_v1','1');localStorage.setItem('jb310_coach_done_v1','1');localStorage.setItem('jb310_coach_n_v1','3');localStorage.setItem('ai_onboard_done_v1','1');localStorage.setItem('jb382_nudge_done','1');"
            + "localStorage.setItem('jb342_qr_hint_v1','1');}catch(e){}")

# live(실서버 모의) 용 — v381/v386 검사와 같은 fetch 모의 + /ch3 최소 스텁
src381 = open(os.path.join(HERE, 'v381_qa_real_server_owner_booking.py'), encoding='utf-8').read()
MOCK_JS = src381.split('MOCK_JS = r"""', 1)[1].split('"""', 1)[0]
CH3_STUB = r"""
      if (p === '/ch3/rooms' && method === 'GET') return Promise.resolve(J({ ok: true, items: [], counts: { requests: 0, unread: 0, rooms: 0 } }));
      if (p === '/ch3/profile' && method === 'GET') return Promise.resolve(J({ ok: true, profile: { userId: 'ac_me', nickname: '준', country: 'KR', city: 'Daegu' } }));
      if (p === '/ch3/friends' && method === 'GET') return Promise.resolve(J({ ok: true, items: [] }));
      if (p === '/ch3/friends/requests' && method === 'GET') return Promise.resolve(J({ ok: true, items: [] }));
      if (p === '/ch3/users/search') return Promise.resolve(J({ ok: true, users: [] }));
"""
MOCK_JS = MOCK_JS.replace("      return Promise.resolve(J({ ok: false, error: 'not_found' }, 404));\n    } catch (e)", CH3_STUB + "      return Promise.resolve(J({ ok: false, error: 'not_found' }, 404));\n    } catch (e)")

PNG_1PX = base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==')
PNG_PATH = os.path.join(SHOTS, '_v387_px.png')
open(PNG_PATH, 'wb').write(PNG_1PX)

SEED_DEMO = r"""() => window.JB_CH3_MESSENGER.v387.seedDemo()"""
SEED_CARDS = r"""() => {
  localStorage.setItem('jb373_card_wallet_v1', JSON.stringify([
    { id:'wc_1', name:'릴렉스 마사지 A', company:'Relax Massage', phone:'+66 89 111 2222', userId:'ac_shop_a', handle:'relax_a', source:'manual', createdAt: 1766900000000 },
    { id:'wc_2', name:'Jun Massage', company:'', phone:'', source:'paper', createdAt: 1766800000000 }
  ]));
  localStorage.setItem('jb358_bizcard_v1', JSON.stringify({ name:'JUN', tagline:'여행과 앱', city:'대구', country:'KR', avatar:'bee', contacts:{ phone:{ on:true, id:'+821066329978' } } }));
  localStorage.setItem('jb376_mycards_v1', JSON.stringify([
    { id:'mc_1', name:'Jun Massage', tagline:'마사지', city:'방콕', country:'TH', contacts:{ phone:{ on:true, id:'+66 89 111 2222' } }, theme:{ qr:1, q:[85,76] }, createdAt: 1766900000000, isDefault: true },
    { id:'mc_2', name:'MN주택공사', tagline:'', city:'대구', country:'KR', contacts:{}, theme:{}, createdAt: 1766800000000, isDefault: false }
  ]));
  localStorage.setItem('jb376_mycards_cleared_v1', '0');
}"""

with sync_playwright() as p:
    env = dict(os.environ)
    env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    browser = p.chromium.launch(headless=True, env=env, executable_path=EXE if os.path.exists(EXE) else None,
                                args=['--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream', '--allow-file-access-from-files'])

    def fresh(width=390, height=844, mode='offline', geo=False):
        ctx = browser.new_context(viewport={'width': width, 'height': height}, timezone_id='Asia/Seoul')
        ctx.add_init_script(BRIDGE); ctx.add_init_script(INIT(mode))
        if geo:
            ctx.grant_permissions(['geolocation'])
            ctx.set_geolocation({'latitude': 35.8714, 'longitude': 128.6014})
        def handler(route):
            u = route.request.url
            if u.startswith('file://'):
                route.continue_(); return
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
        ev(pg, "() => { window.jbOpenMessenger({ tab: '%s' }); }" % tab); pg.wait_for_timeout(1000)
        ev(pg, "() => { try{ localStorage.setItem('jb382_nudge_done','1'); const m=document.getElementById('v382NudgeModal'); if(m) m.hidden=true; }catch(e){} }"); pg.wait_for_timeout(100)
    def close_req_modal(pg):
        ev(pg, "() => { const m=document.getElementById('v384ReqModal'); if(m && !m.hidden){ const x=document.getElementById('v384ReqClose'); if(x) x.click(); } }"); pg.wait_for_timeout(300)
    def set_dark(pg, dark=True):
        ev(pg, "() => { window.applyTheme('%s', true); }" % ('dark' if dark else 'light')); pg.wait_for_timeout(500)

    # =====================================================================
    print('\n[① 55번 — 예시/더미 데이터 제거: 완전 빈 BeeChat (오프라인 목)]')
    # =====================================================================
    ctx, pg, errs = fresh(390, 844, 'offline')
    open_ch3(pg, 'friends')
    b0 = J(pg, "() => JSON.stringify({ mock: JB_CH3_MESSENGER.isMock(), ver: window.jb387Fixes.version, friends: JB_CH3_MESSENGER.getState().friends.length, rooms: JB_CH3_MESSENGER.getState().rooms.length, rec: JB_CH3_MESSENGER.getState().recommended.length, req: JB_CH3_MESSENGER.getState().requests.length })")
    check('①-0 부팅 — v387 모듈 로드(version 387) · 목 모드 · 친구 0 · 대화방 0 · 추천 0 · 요청 0 · pageerror 0',
          b0['mock'] and b0['ver'] == 387 and b0['friends'] == 0 and b0['rooms'] == 0 and b0['rec'] == 0 and b0['req'] == 0 and errs == [], (b0, errs[:3]))
    e0 = J(pg, "() => { const m=document.getElementById('ch3Main'); const t=m.innerText; return JSON.stringify({ yuki: t.indexOf('Yuki')>=0, minji: t.indexOf('민지')>=0, carlos: t.indexOf('Carlos')>=0, somchai: t.indexOf('Somchai')>=0, secs: Array.from(m.querySelectorAll('.ch3-section')).map(x=>x.textContent.trim()), empty: (document.getElementById('v387FriendsEmpty')||{}).innerText||'', rows: m.querySelectorAll('.ch3-row').length, raw: (localStorage.getItem('jb_ch3_mock_v1')||'') }); }")
    check('①-1 친구 탭 — 예시 친구(Yuki·민지·Carlos·Somchai) 0 · 추천 친구 섹션 숨김 · 깔끔한 빈 안내(#v387FriendsEmpty) · 목 저장소에 시드 0',
          (not e0['yuki']) and (not e0['minji']) and (not e0['carlos']) and (not e0['somchai']) and e0['rows'] == 0
          and e0['secs'] == ['친구 목록0'] and '아직 친구가 없어요' in e0['empty'] and '친구 추가 버튼' in e0['empty']
          and ('u_yuki' not in e0['raw']) and ('u_minji' not in e0['raw']) and ('dm_me_u_yuki' not in e0['raw']), e0)
    pg.screenshot(path=os.path.join(SHOTS, 'v387_clean_friends_empty_390.png'))
    ev(pg, "() => { document.querySelector('#ch3App .ch3-tab[data-tab=\"chats\"]').click(); }"); pg.wait_for_timeout(500)
    c0 = J(pg, "() => JSON.stringify({ txt: document.getElementById('ch3Main').innerText.trim(), rows: document.querySelectorAll('#ch3Main .ch3-room').length })")
    check('①-2 채팅 탭 — 샘플 대화방 0 · 빈 안내만', c0['rows'] == 0 and ('아직' in c0['txt'] or '대화' in c0['txt']) and 'Yuki' not in c0['txt'] and 'Bangkok' not in c0['txt'], c0)
    ev(pg, "() => { document.querySelector('#ch3App .ch3-tab[data-tab=\"groups\"]').click(); }"); pg.wait_for_timeout(700)
    g0 = J(pg, "() => JSON.stringify({ commHidden: document.getElementById('v366GroupCommPane').hidden, txt: document.getElementById('v366GroupCommPane').innerText.trim(), rooms: document.querySelectorAll('#v366GroupCommPane .ch3-room').length })")
    check('①-3 단체방 탭(커뮤니티) — 샘플 단체방 0 · 빈 안내(아직 단체방이 없어요)', g0['rooms'] == 0 and '아직 단체방이 없어요' in g0['txt'], g0)
    # 설정 — 데모 안내/초기화 버튼 없음
    ev(pg, "() => { document.querySelector('#ch3App .ch3-tab[data-tab=\"friends\"]').click(); }"); pg.wait_for_timeout(400)
    ev(pg, "() => { document.querySelector('#ch3App [data-act=\"openSettings\"]').click(); }"); pg.wait_for_timeout(600)
    st0 = J(pg, "() => JSON.stringify({ sheet: !!document.querySelector('#ch3App .ch3-sheet'), demoNote: (document.querySelector('#ch3App .ch3-sheet')||{}).innerText.indexOf('데모')>=0, resetBtn: !!document.querySelector('#ch3App [data-act=\"resetMock\"]') })")
    check('①-4 설정 시트 — 데모(목) 안내 문구 0 · 「데모 데이터 초기화」 버튼 0', st0['sheet'] and st0['demoNote'] is False and st0['resetBtn'] is False, st0)
    ev(pg, "() => { JB_CH3_MESSENGER.closeSheet(); }"); pg.wait_for_timeout(250)
    # 친구 검색(오프라인) — 샘플 검색 결과 0
    ev(pg, "() => { document.getElementById('ch3AddFriendBtn').click(); }"); pg.wait_for_timeout(600)
    ev(pg, "() => { window.jb363Add.setTab('id'); }"); pg.wait_for_timeout(350)
    ev(pg, "() => { const i=document.getElementById('v363IdInput'); if(i){ i.value='travel'; i.dispatchEvent(new Event('input',{bubbles:true})); document.getElementById('v363IdSearchBtn').click(); } }"); pg.wait_for_timeout(700)
    sr0 = J(pg, "() => JSON.stringify({ cards: document.querySelectorAll('#v363IdResults .v363-idcard').length, txt: (document.getElementById('v363IdResults')||{}).innerText||'' })")
    check('①-5 친구 검색(오프라인) — 예시 디렉터리(여행꾼·꿀벌 등) 결과 0 · 깔끔한 빈 결과 안내', sr0['cards'] == 0 and '여행꾼' not in sr0['txt'] and '꿀벌' not in sr0['txt'], sr0)
    ev(pg, "() => { window.jb363Add.close(); }"); pg.wait_for_timeout(300)
    check('①-6 빈 BeeChat pageerror 0', errs == [], errs[:3])
    pg.close(); ctx.close()

    # 실서버 모의(live)에서도 실제 데이터 0이면 빈 페이지 (55번 핵심)
    ctx, pg, errs = fresh(390, 844, 'live')
    ev(pg, MOCK_JS)
    open_ch3(pg, 'friends')
    l0 = J(pg, "() => { const t=document.getElementById('ch3Main').innerText; return JSON.stringify({ mock: JB_CH3_MESSENGER.isMock(), friends: JB_CH3_MESSENGER.getState().friends.length, rooms: JB_CH3_MESSENGER.getState().rooms.length, rec: JB_CH3_MESSENGER.getState().recommended.length, yuki: t.indexOf('Yuki')>=0, empty: (document.getElementById('v387FriendsEmpty')||{}).innerText||'' }); }")
    check('①-7 실서버 모의(데이터 0) — 목으로 새지 않고 빈 친구 페이지(#v387FriendsEmpty) · Yuki 0 · 추천 0 · pageerror 0',
          (l0['mock'] is False) and l0['friends'] == 0 and l0['rooms'] == 0 and l0['rec'] == 0 and (not l0['yuki']) and '아직 친구가 없어요' in l0['empty'] and errs == [], l0)
    pg.close(); ctx.close()

    # =====================================================================
    print('\n[② 58-4 — BeeChat 친구 목록 「즐겨찾기 친구」 섹션 (오프라인 목 · QA 예시 주입)]')
    # =====================================================================
    ctx, pg, errs = fresh(390, 844, 'offline')
    open_ch3(pg, 'friends')
    ev(pg, SEED_DEMO); pg.wait_for_timeout(900)
    f0 = J(pg, "() => { const m=document.getElementById('ch3Main'); return JSON.stringify({ friends: JB_CH3_MESSENGER.getState().friends.map(x=>x.userId), favSec: !!document.getElementById('v387FavSec'), rows: Array.from(m.querySelectorAll('.ch3-row')).map(x=>x.getAttribute('data-uid')), stars: Array.from(m.querySelectorAll('.v387StarBtn')).map(x=>x.textContent+':'+x.getAttribute('aria-pressed')), recHead: !!document.getElementById('v385RecToggle') }); }")
    check('②-1 QA 예시 주입 — 친구 2명(Yuki·민지) · 즐겨찾기 0명이면 섹션 숨김 · 행마다 ☆ 버튼(aria-pressed=false) · 추천 친구 접힘 헤더 유지',
          f0['friends'] == ['u_yuki', 'u_minji'] and f0['favSec'] is False and f0['rows'] == ['u_yuki', 'u_minji']
          and f0['stars'] == ['☆:false', '☆:false'] and f0['recHead'], f0)
    # 별 토글 → 즐겨찾기 섹션 등장 (추천 아래 · 친구 목록 위)
    ev(pg, "() => { document.querySelector('#ch3Main .v387StarBtn[data-uid=\"u_minji\"]').click(); }"); pg.wait_for_timeout(700)
    f1 = J(pg, """() => { const m=document.getElementById('ch3Main'); const secs=Array.from(m.querySelectorAll('.ch3-section')).map(x=>x.id||x.textContent.trim()); const kids=Array.from(m.children); const iFav=kids.indexOf(document.getElementById('v387FavSec')); const iFriend=kids.indexOf(document.getElementById('v387FriendsSec')); const iRec=kids.indexOf(document.getElementById('v385RecToggle'));
      return JSON.stringify({ favSec: !!document.getElementById('v387FavSec'), favTxt: (document.getElementById('v387FavSec')||{}).innerText||'', favRows: Array.from(document.querySelectorAll('#v387FavList .v387FRow')).map(x=>x.getAttribute('data-uid')), restRows: Array.from(document.querySelectorAll('#v387FriendList .v387FRow')).map(x=>x.getAttribute('data-uid')), stars: Array.from(document.querySelectorAll('#ch3Main .v387StarBtn')).map(x=>x.getAttribute('data-uid')+':'+x.textContent+':'+x.getAttribute('aria-pressed')),
        order: [iRec, iFav, iFriend], orderOk: iRec >= 0 && iFav > iRec && iFriend > iFav, ls: localStorage.getItem('jb366_fav_v1')||'', toast: (document.getElementById('ch3Toast')||{}).textContent }); }""")
    check('②-2 ☆ 탭 → 즐겨찾기 친구 섹션 등장(추천 친구 아래 · 친구 목록 위) · u_minji ★ · 친구 목록엔 u_yuki 만 · localStorage(jb366_fav_v1) 저장 · 토스트',
          f1['favSec'] and '즐겨찾기 친구' in f1['favTxt'] and f1['favRows'] == ['u_minji'] and f1['restRows'] == ['u_yuki']
          and 'u_minji:★:true' in f1['stars'] and 'u_yuki:☆:false' in f1['stars'] and f1['orderOk']
          and ('u_minji' in f1['ls']) and f1['toast'] == '즐겨찾기에 추가했어요', f1)
    pg.screenshot(path=os.path.join(SHOTS, 'v387_favorites_390.png'))
    # 친구 카드 시트에서 ★ 토글 해제
    ev(pg, "() => { document.querySelector('#ch3Main .ch3-row[data-uid=\"u_minji\"]').click(); }"); pg.wait_for_timeout(500)
    f2 = J(pg, "() => JSON.stringify({ sheet: JB_CH3_MESSENGER.getState().sheet && JB_CH3_MESSENGER.getState().sheet.type, btn: (document.querySelector('#ch3App .v387FavBtn')||{}).innerText||'' })")
    ev(pg, "() => { document.querySelector('#ch3App .v387FavBtn').click(); }"); pg.wait_for_timeout(600)
    f3 = J(pg, "() => JSON.stringify({ favSec: !!document.getElementById('v387FavSec'), btn: (document.querySelector('#ch3App .v387FavBtn')||{}).innerText||'', stars: Array.from(document.querySelectorAll('#ch3Main .v387StarBtn')).map(x=>x.textContent), toast: (document.getElementById('ch3Toast')||{}).textContent })")
    check('②-3 친구 카드 시트 — 「★ 즐겨찾기 해제」 버튼 → 탭하면 해제 · ♡ 0명이라 섹션 다시 숨김 · 행 별 ☆ 복귀 · 토스트',
          f2['sheet'] == 'profileCard' and f2['btn'] == '★ 즐겨찾기 해제' and (f3['favSec'] is False) and f3['btn'] == '☆ 즐겨찾기'
          and f3['stars'] == ['☆', '☆'] and f3['toast'] == '즐겨찾기에서 뺐어요', (f2, f3))
    ev(pg, "() => { JB_CH3_MESSENGER.closeSheet(); }"); pg.wait_for_timeout(300)
    # 다크 모드 · 360px
    set_dark(pg, True)
    ev(pg, "() => { document.querySelector('#ch3Main .v387StarBtn[data-uid=\"u_yuki\"]').click(); }"); pg.wait_for_timeout(600)
    fdk = J(pg, "() => { const b=document.querySelector('#v387FavList .v387StarBtn'); const cs=b?getComputedStyle(b):null; return JSON.stringify({ theme: document.documentElement.getAttribute('data-theme'), favSec: !!document.getElementById('v387FavSec'), starCls: b?b.className:'', bg: cs?cs.backgroundColor:'', color: cs?cs.color:'', docW: document.documentElement.scrollWidth, vw: window.innerWidth }); }")
    check('②-4 다크 모드 즐겨찾기 — ★ 버튼 노란 테두리/밝은 글자 · 섹션 표시 · 가로 넘침 0 · pageerror 0',
          fdk['theme'] == 'dark' and fdk['favSec'] and 'on' in fdk['starCls'] and fdk['bg'] == 'rgb(59, 52, 19)' and fdk['docW'] <= fdk['vw'] and errs == [], (fdk, errs[:2]))
    pg.close(); ctx.close()

    ctx, pg, errs = fresh(360, 800, 'offline')
    open_ch3(pg, 'friends')
    ev(pg, SEED_DEMO); pg.wait_for_timeout(900)
    ev(pg, "() => { document.querySelector('#ch3Main .v387StarBtn[data-uid=\"u_minji\"]').click(); }"); pg.wait_for_timeout(600)
    f360 = J(pg, "() => { const row=document.querySelector('#v387FavList .v387FRow'); const r=row?row.getBoundingClientRect():null; const st=document.querySelector('#v387FavList .v387StarBtn'); const sr=st?st.getBoundingClientRect():null; return JSON.stringify({ favSec: !!document.getElementById('v387FavSec'), rowRight: r?Math.round(r.right):0, starRight: sr?Math.round(sr.right):0, vw: window.innerWidth, docW: document.documentElement.scrollWidth, mainSW: document.getElementById('ch3Main').scrollWidth, mainCW: document.getElementById('ch3Main').clientWidth }); }")
    check('②-5 360px — 즐겨찾기 행·★ 버튼이 화면 안(오른쪽 ≤ 360) · 가로 넘침 0', f360['favSec'] and f360['rowRight'] <= 360 and f360['starRight'] <= 360 and f360['docW'] <= 360 and f360['mainSW'] <= f360['mainCW'], f360)
    set_dark(pg, True)
    pg.screenshot(path=os.path.join(SHOTS, 'v387_favorites_dark_360.png'))
    check('②-6 360px 다크 pageerror 0', errs == [], errs[:2])
    pg.close(); ctx.close()

    # =====================================================================
    print('\n[③ 58-1 — AI 대화 안내 문구 & 일반 질문 칩 혼합 (390 · 360 · 다크)]')
    # =====================================================================
    ctx, pg, errs = fresh(390, 844, 'offline')
    ev(pg, "() => { window.jb383AiChat.open(); }"); pg.wait_for_timeout(700)
    a0 = J(pg, """() => { const box=document.getElementById('v383AiChips'); const chips=Array.from(box.querySelectorAll('.v383Chip')); const c0=chips[0]?chips[0].getBoundingClientRect():null; const g=document.getElementById('v383AiGuide'); const gr=g?g.getBoundingClientRect():null;
      return JSON.stringify({ open: !!(document.getElementById('v383AiModal') && !document.getElementById('v383AiModal').hidden), guide: (g||{}).textContent||'', guideVis: !!(g && g.offsetParent), guideRight: gr?Math.round(gr.right):0,
        chips: chips.map(x=>x.textContent), chipLeft0: c0?Math.round(c0.left):-1, scrollW: box.scrollWidth, clientW: box.clientWidth, overflowX: getComputedStyle(box).overflowX }); }""")
    check('③-1 AI 대화 시트 — 안내 문구 「여행 질문 · 맛집 추천 · 자동 예약까지 뭐든 물어보세요」 표시 · 7개 국어 키 존재',
          a0['open'] and a0['guide'] == '여행 질문 · 맛집 추천 · 자동 예약까지 뭐든 물어보세요' and a0['guideVis'] and a0['guideRight'] <= 390
          and all((lg + ':') in re.search(r"guide: \{([^\n]*)\}", V383).group(1) for lg in LANGS), a0)
    check('③-2 하단 추천 칩 — 자동 예약 칩 3개 + 일반 질문 칩(공항 흡연실 어디? · 오늘 환율 얼마야? · 태국 기본 인사말) 번갈아 6개 · 가로 스크롤 · 첫 칩이 왼쪽에서 잘리지 않음(left ≥ 8)',
          a0['chips'] == ['다낭 바나힐 투어 찾아 줘', '공항 흡연실 어디?', '제일 가까운 마사지샵', '오늘 환율 얼마야?', '방콕 eSIM 최저가', '태국 기본 인사말']
          and a0['chipLeft0'] >= 8 and a0['scrollW'] > a0['clientW'] and a0['overflowX'] == 'auto', a0)
    pg.screenshot(path=os.path.join(SHOTS, 'v387_aichat_390.png'))
    # 일반 질문 칩 탭 → 사용자 말풍선에 그대로
    ev(pg, "() => { document.querySelectorAll('#v383AiChips .v383Chip')[3].click(); }"); pg.wait_for_timeout(400)
    a1 = J(pg, "() => JSON.stringify({ said: (document.getElementById('v383AiUser')||{}).textContent||jb383AiChat.state().said, chipClicked: true })")
    check('③-3 일반 질문 칩 「오늘 환율 얼마야?」 탭 → 사용자 말풍선에 전달(즉시 실행)', a1['said'] == '오늘 환율 얼마야?', a1)
    ev(pg, "() => { window.jb383AiChat.close(); }"); pg.wait_for_timeout(300)
    # 다크 · 360
    set_dark(pg, True)
    ev(pg, "() => { window.jb383AiChat.open(); }"); pg.wait_for_timeout(600)
    adk = J(pg, """() => { const box=document.getElementById('v383AiChips'); const g=document.getElementById('v383AiGuide'); const c0=box.querySelector('.v383Chip'); const cr=c0.getBoundingClientRect(); return JSON.stringify({ theme: document.documentElement.getAttribute('data-theme'), guide: g.textContent, guideColor: getComputedStyle(g).color, chipLeft: Math.round(cr.left), chipBg: getComputedStyle(c0).backgroundColor, docW: document.documentElement.scrollWidth, vw: window.innerWidth }); }""")
    check('③-4 다크 모드 AI 대화 — 안내 문구 밝은 색 · 칩 대비 유지 · 가로 넘침 0 · pageerror 0',
          adk['theme'] == 'dark' and adk['guideColor'] == 'rgb(186, 194, 207)' and adk['chipLeft'] >= 8 and adk['docW'] <= adk['vw'] and errs == [], (adk, errs[:2]))
    ev(pg, "() => { window.jb383AiChat.close(); }"); pg.wait_for_timeout(250)
    pg.close(); ctx.close()
    ctx, pg, errs = fresh(360, 800, 'offline')
    ev(pg, "() => { window.jb383AiChat.open(); }"); pg.wait_for_timeout(700)
    a360 = J(pg, """() => { const box=document.getElementById('v383AiChips'); const c0=box.querySelector('.v383Chip'); const cr=c0.getBoundingClientRect(); const g=document.getElementById('v383AiGuide'); const gr=g.getBoundingClientRect(); return JSON.stringify({ chips: box.querySelectorAll('.v383Chip').length, chipLeft: Math.round(cr.left), guideRight: Math.round(gr.right), guideSW: g.scrollWidth, guideCW: g.clientWidth, docW: document.documentElement.scrollWidth, vw: window.innerWidth, boxLeft: Math.round(box.getBoundingClientRect().left) }); }""")
    check('③-5 360px AI 대화 — 첫 칩 왼쪽 잘림 0 · 안내 문구 줄바꿈으로 화면 안 · 가로 넘침 0 · 칩 6개',
          a360['chips'] == 6 and a360['chipLeft'] >= 8 and a360['guideRight'] <= 360 and a360['guideSW'] <= a360['guideCW'] + 1 and a360['docW'] <= 360 and a360['boxLeft'] >= 0, a360)
    set_dark(pg, True)
    pg.screenshot(path=os.path.join(SHOTS, 'v387_aichat_dark_360.png'))
    check('③-6 360px pageerror 0', errs == [], errs[:2])
    pg.close(); ctx.close()

    # =====================================================================
    print('\n[④ 58-2 · 58-3 — 단체방 탭별 + 방 만들기 분리 & 동행·번개 성별 2종]')
    # =====================================================================
    ctx, pg, errs = fresh(390, 844, 'offline')
    open_ch3(pg, 'groups')
    g0 = J(pg, "() => JSON.stringify({ tabs: Array.from(document.querySelectorAll('.v366gtab')).map(x=>x.textContent), commHidden: document.getElementById('v366GroupCommPane').hidden, meetHidden: document.getElementById('v366GroupMeetPane').hidden })")
    ev(pg, "() => { document.getElementById('v366MakeRoomBtn').click(); }"); pg.wait_for_timeout(400)
    r_comm = J(pg, "() => JSON.stringify(Array.from(document.querySelectorAll('#v366Sheet [data-v366-g]')).map(x=>x.getAttribute('data-v366-g')).filter(x=>x!=='close'))")
    check('④-1 1.커뮤니티 탭 + 방 만들기 — [커뮤니티 공개방 · 일반 친구 단체방]만 (동행·번개 없음)',
          r_comm == ['mkComm', 'mkGroup'], r_comm)
    ev(pg, "() => { document.querySelector('#v366Sheet [data-v366-g=\"mkComm\"]').click(); }"); pg.wait_for_timeout(400)
    gc = J(pg, "() => JSON.stringify({ toast: (document.getElementById('ch3Toast')||{}).textContent, sheetHidden: document.getElementById('v366Sheet').hidden })")
    check('④-2 커뮤니티 공개방 탭 → 다음 업데이트 안내 토스트 · 시트 닫힘', gc['sheetHidden'] and '다음 업데이트' in gc['toast'], gc)
    ev(pg, "() => { document.getElementById('v366MakeRoomBtn').click(); }"); pg.wait_for_timeout(350)
    ev(pg, "() => { document.querySelector('#v366Sheet [data-v366-g=\"mkGroup\"]').click(); }"); pg.wait_for_timeout(400)
    gg = J(pg, "() => JSON.stringify({ name: !!document.getElementById('v366GrpName'), pickBox: !!document.getElementById('v366GrpPick'), picks: document.querySelectorAll('#v366GrpPick .v366shPick').length })")
    check('④-3 일반 친구 단체방 → 그룹 이름 입력 + 친구 고르기 화면', gg['name'] and gg['pickBox'], gg)
    ev(pg, "() => { document.querySelector('#v366Sheet [data-v366-g=\"close\"]').click(); }"); pg.wait_for_timeout(300)
    # 2. 동행·번개방 탭
    ev(pg, "() => { document.getElementById('v366GTabMeet').click(); }"); pg.wait_for_timeout(700)
    m0 = J(pg, "() => JSON.stringify({ commHidden: document.getElementById('v366GroupCommPane').hidden, meetHidden: document.getElementById('v366GroupMeetPane').hidden, onTab: (document.getElementById('v366GTabMeet')||{}).className })")
    ev(pg, "() => { document.getElementById('v366MakeRoomBtn').click(); }"); pg.wait_for_timeout(400)
    r_meet = J(pg, "() => JSON.stringify(Array.from(document.querySelectorAll('#v366Sheet [data-v366-g]')).map(x=>x.getAttribute('data-v366-g')).filter(x=>x!=='close'))")
    check('④-4 2.동행·번개방 탭 + 방 만들기 — [동행 · 번개]만 (일반 친구 단체방 없음)',
          m0['commHidden'] and (not m0['meetHidden']) and r_meet == ['mkMeet', 'mkFlash'], (m0, r_meet))
    ev(pg, "() => { document.querySelector('#v366Sheet [data-v366-g=\"mkMeet\"]').click(); }"); pg.wait_for_timeout(800)
    if ev(pg, "() => !!(document.getElementById('v348Sheet') && !document.getElementById('v348Sheet').hidden && document.querySelector('#v348SheetCard [data-v348=\"cityPick\"]'))"):
        ev(pg, "() => { document.querySelector('#v348SheetCard [data-v348=\"cityPick\"]').click(); }"); pg.wait_for_timeout(600)
    gen0 = J(pg, "() => JSON.stringify({ title: (document.querySelector('#v348SheetCard .v348shTitle')||{}).textContent||'', chips: Array.from(document.querySelectorAll('#v348CGf button')).map(x=>x.textContent), gfs: Array.from(document.querySelectorAll('#v348CGf button')).map(x=>x.getAttribute('data-gf')), on: (document.querySelector('#v348CGf .v348shChip.on')||{}).textContent||'' })")
    check('④-5 새 방 만들기 시트 — 성별 칩은 [누구나 · 여성만] 2개만 · 「남성만」 없음 · 기본 선택 누구나',
          gen0['chips'] == ['누구나', '👩 여성만'] and gen0['gfs'] == ['all', 'female'] and gen0['on'] == '누구나'
          and ('남성만' not in ' '.join(gen0['chips'])), gen0)
    # 여성만 탭 → 선택 표시 · aria-pressed
    ev(pg, "() => { document.querySelector('#v348CGf [data-gf=\"female\"]').click(); }"); pg.wait_for_timeout(300)
    sel1 = J(pg, "() => JSON.stringify({ on: Array.from(document.querySelectorAll('#v348CGf .v348shChip.on')).map(x=>x.getAttribute('data-gf')), pressed: Array.from(document.querySelectorAll('#v348CGf button')).map(x=>x.getAttribute('data-gf')+':'+x.getAttribute('aria-pressed')), bg: getComputedStyle(document.querySelector('#v348CGf .v348shChip.on')).backgroundColor, gf: (jb348Meet.state().sheetD||{}).gf })")
    check('④-6 [여성만] 탭 → 선택 표시(on) · aria-pressed=true · 배경 노란색 · 상태 gf=female', sel1['on'] == ['female'] and 'female:true' in sel1['pressed'] and 'all:false' in sel1['pressed'] and sel1['bg'] == 'rgb(255, 212, 59)' and sel1['gf'] == 'female', sel1)
    pg.screenshot(path=os.path.join(SHOTS, 'v387_meet_gender_390.png'))
    # 다크 모드에서 선택 표시 유지
    set_dark(pg, True); pg.wait_for_timeout(300)
    seld = J(pg, "() => { const on=document.querySelector('#v348CGf .v348shChip.on'); const off=document.querySelectorAll('#v348CGf .v348shChip:not(.on)')[0]; return JSON.stringify({ onBg: getComputedStyle(on).backgroundColor, onColor: getComputedStyle(on).color, offBg: getComputedStyle(off).backgroundColor, offColor: getComputedStyle(off).color, onGf: on.getAttribute('data-gf') }); }")
    check('④-7 다크 모드 성별 칩 — 선택(여성만) 노란 배경·어두운 글씨 / 미선택 어두운 배경 (선택이 확실히 보임)',
          seld['onGf'] == 'female' and seld['onBg'] == 'rgb(255, 212, 59)' and seld['onColor'] == 'rgb(23, 18, 0)' and seld['offBg'] == 'rgb(28, 32, 40)', seld)
    pg.screenshot(path=os.path.join(SHOTS, 'v387_meet_gender_dark_390.png'))
    # 누구나 다시
    ev(pg, "() => { document.querySelector('#v348CGf [data-gf=\"all\"]').click(); }"); pg.wait_for_timeout(250)
    sel2 = J(pg, "() => JSON.stringify({ on: Array.from(document.querySelectorAll('#v348CGf .v348shChip.on')).map(x=>x.getAttribute('data-gf')), bg: getComputedStyle(document.querySelector('#v348CGf .v348shChip.on')).backgroundColor })")
    check('④-8 [누구나] 다시 탭 → female off · all on · 다크에서도 노란 배경', sel2['on'] == ['all'] and sel2['bg'] == 'rgb(255, 212, 59)', sel2)
    check('④-9 단체방·성별 구간 pageerror 0', errs == [], errs[:3])
    pg.close(); ctx.close()

    ctx, pg, errs = fresh(360, 800, 'offline')
    open_ch3(pg, 'groups')
    ev(pg, "() => { document.getElementById('v366GTabMeet').click(); }"); pg.wait_for_timeout(600)
    ev(pg, "() => { document.getElementById('v366MakeRoomBtn').click(); }"); pg.wait_for_timeout(350)
    ev(pg, "() => { document.querySelector('#v366Sheet [data-v366-g=\"mkFlash\"]').click(); }"); pg.wait_for_timeout(800)
    if ev(pg, "() => !!(document.getElementById('v348Sheet') && !document.getElementById('v348Sheet').hidden && document.querySelector('#v348SheetCard [data-v348=\"cityPick\"]'))"):
        ev(pg, "() => { document.querySelector('#v348SheetCard [data-v348=\"cityPick\"]').click(); }"); pg.wait_for_timeout(600)
    m360 = J(pg, "() => { const sh=document.getElementById('v348SheetCard'); const cs=sh.getBoundingClientRect(); const btns=Array.from(document.querySelectorAll('#v348CGf button')).map(x=>Math.round(x.getBoundingClientRect().right)); return JSON.stringify({ flashHint: !!document.getElementById('v348Cdate'), chips: Array.from(document.querySelectorAll('#v348CGf button')).map(x=>x.textContent), right: Math.round(cs.right), btns, vw: window.innerWidth, docW: document.documentElement.scrollWidth, sw: sh.scrollWidth, cw: sh.clientWidth }); }")
    check('④-10 360px 번개 새 방 — 시트 화면 안 · 성별 칩 2개가 넘치지 않음 · 가로 넘침 0', m360['flashHint'] and len(m360['chips']) == 2 and m360['right'] <= 360 and all(b <= 360 for b in m360['btns']) and m360['docW'] <= 360 and m360['sw'] <= m360['cw'] + 1, m360)
    pg.close(); ctx.close()

    # =====================================================================
    print('\n[⑤ 58-5 — 친구 검색: QR/명함 버튼 · 친구 요청 복구 · 주변 친구 찾기 (오프라인 + 실서버 모의)]')
    # =====================================================================
    ctx, pg, errs = fresh(390, 844, 'offline')
    open_ch3(pg, 'friends')
    ev(pg, SEED_DEMO); pg.wait_for_timeout(800)
    ev(pg, "() => { document.getElementById('ch3AddFriendBtn').click(); }"); pg.wait_for_timeout(500)
    close_req_modal(pg)   # 받은 요청(Carlos) 1건 → v384 모달 먼저
    ev(pg, "() => { document.getElementById('ch3AddFriendBtn').click(); }"); pg.wait_for_timeout(600)
    d0 = J(pg, "() => JSON.stringify({ addOpen: jb363Add.isOpen(), tab: jb363Add.tab(), findBtn: (document.getElementById('v387QrFindBtn')||{}).textContent||'', findPos: (function(){ const f=document.getElementById('v387FindBox'), s=document.getElementById('v363SecId'); if(!f||!s) return ''; return (f.compareDocumentPosition(s) & Node.DOCUMENT_POSITION_FOLLOWING) ? 'before' : 'after'; })(), reqSec: !!document.getElementById('v387ReqSec'), reqAfterNear: (function(){ const r=document.getElementById('v387ReqSec'), n=document.getElementById('v363SecNear'); if(!r||!n) return false; return !!(n.compareDocumentPosition(r) & Node.DOCUMENT_POSITION_FOLLOWING); })(), recv: (document.getElementById('v387ReqRecv')||{}).innerText||'', buttons: Array.from(document.querySelectorAll('#v387ReqSec [data-v387-req]')).map(x=>x.getAttribute('data-v387-req')+':'+x.textContent), sent: (document.getElementById('v387ReqSent')||{}).innerText||'' })")
    check('⑤-1 친구 검색 화면 — 맨 위 [QR / 명함으로 찾기] 버튼 · 맨 아래 「친구 요청」 섹션(#v387ReqSec) · 받은 요청 Carlos(거절/수락 버튼) · 보낸 요청 빈 안내',
          d0['addOpen'] and d0['tab'] == 'id' and d0['findBtn'] == 'QR / 명함으로 찾기' and d0['findPos'] == 'before' and d0['reqSec'] and d0['reqAfterNear']
          and 'Carlos' in d0['recv'] and d0['buttons'] == ['decline:거절', 'accept:수락'] and '보낸 친구 요청이 없어요' in d0['sent'], d0)
    pg.screenshot(path=os.path.join(SHOTS, 'v387_idpane_390.png'))
    # 보낸 요청 표시 — 목 모드에서 친구 신청 1건
    ev(pg, "() => { window.jb361Ch3.doRequest('u_sent_test'); }"); pg.wait_for_timeout(900)
    d1 = J(pg, "() => JSON.stringify({ sent: (document.getElementById('v387ReqSent')||{}).innerText||'', sentN: (document.getElementById('v387ReqSentN')||{}).textContent||'' })")
    check('⑤-2 친구 신청을 보내면 「보낸 요청」 목록에 u_sent_test · 대기 중 · 개수 1', 'u_sent_test' in d1['sent'] and '대기 중' in d1['sent'] and d1['sentN'] == '1', d1)
    # 수락
    ev(pg, "() => { document.querySelector('#v387ReqSec [data-v387-req=\"accept\"]').click(); }"); pg.wait_for_timeout(1000)
    d2 = J(pg, "() => JSON.stringify({ friends: JB_CH3_MESSENGER.getState().friends.map(x=>x.userId), recv: (document.getElementById('v387ReqRecv')||{}).innerText||'', recvN: (document.getElementById('v387ReqRecvN')||{}).textContent||'', toast: (document.getElementById('ch3Toast')||{}).textContent||'' })")
    check('⑤-3 [수락] → Carlos 친구 추가 · 받은 요청 0건(빈 안내) · 토스트 「친구 요청을 수락했어요」',
          'u_carlos' in d2['friends'] and '받은 친구 요청이 없어요' in d2['recv'] and d2['recvN'] == '0' and d2['toast'] == '친구 요청을 수락했어요', d2)
    # QR / 명함 버튼 → QR 탭
    ev(pg, "() => { document.getElementById('v387QrFindBtn').click(); }"); pg.wait_for_timeout(500)
    d3 = J(pg, "() => JSON.stringify({ tab: jb363Add.tab(), title: (document.getElementById('v363AddTitle')||{}).textContent||'', qr: !!document.getElementById('v363QrCanvas') })")
    check('⑤-4 [QR / 명함으로 찾기] 탭 → 내 QR · 명함 화면(qr 탭)으로 이동 · 헤더 「내 QR · 명함」 · QR 캔버스', d3['tab'] == 'qr' and d3['title'] == '내 QR · 명함' and d3['qr'], d3)
    ev(pg, "() => { window.jb363Add.close(); }"); pg.wait_for_timeout(250)
    check('⑤-5 친구 검색 화면 pageerror 0', errs == [], errs[:3])
    pg.close(); ctx.close()

    # ---- ⑤-B 주변 친구 찾기: 실서버 모의 + 위치/권한/타임아웃 ----
    NEAR_STUB = r"""() => {
      window.__near = { checkins: 0, gets: 0, mode: 'ok', hang: false };
      var orig = window.fetch;
      window.fetch = function(url, opt){
        var u = String(url); var method = ((opt && opt.method) || 'GET').toUpperCase();
        if (u.indexOf('/ch3/nearby') >= 0) {
          if (window.__near.hang) return new Promise(function(){});
          if (u.indexOf('/nearby/checkin') >= 0 && method === 'POST') { window.__near.checkins++; return Promise.resolve(new Response(JSON.stringify({ ok: true }), { status: 200, headers: { 'Content-Type': 'application/json' } })); }
          if (u.indexOf('/nearby/checkin') >= 0 && method === 'DELETE') { return Promise.resolve(new Response(JSON.stringify({ ok: true }), { status: 200, headers: { 'Content-Type': 'application/json' } })); }
          if (u.indexOf('/nearby') >= 0 && method === 'GET') { window.__near.gets++; return Promise.resolve(new Response(JSON.stringify({ ok: true, items: [ { userId: 'ac_near1', nickname: '가까운친구', country: 'KR', handle: 'near_kr', cellDistance: 'same', avatar: { type: 'character', character: 'camera' } } ] }), { status: 200, headers: { 'Content-Type': 'application/json' } })); }
        }
        return orig(url, opt);
      };
    }"""
    def open_id_live(pg):
        ev(pg, "() => { document.getElementById('ch3AddFriendBtn').click(); }"); pg.wait_for_timeout(500)
        close_req_modal(pg)
        if not ev(pg, "() => jb363Add.isOpen()"):
            ev(pg, "() => { document.getElementById('ch3AddFriendBtn').click(); }"); pg.wait_for_timeout(500)
        ev(pg, "() => { if (jb363Add.tab() !== 'id') jb363Add.setTab('id'); }"); pg.wait_for_timeout(500)

    ctx, pg, errs = fresh(390, 844, 'live', geo=True)
    ev(pg, MOCK_JS); ev(pg, NEAR_STUB)
    open_ch3(pg, 'friends'); open_id_live(pg)
    n0 = J(pg, "() => JSON.stringify({ btn: (document.getElementById('v370NearBtn')||{}).textContent||'', intro: (document.getElementById('v370NearIntro')||{}).textContent||'', checkins: window.__near.checkins, gets: window.__near.gets })")
    ev(pg, "() => { document.getElementById('v370NearBtn').click(); }"); pg.wait_for_timeout(1400)
    n1 = J(pg, "() => JSON.stringify({ items: document.querySelectorAll('#v370NearList [data-v370-near]').length, txt: (document.getElementById('v370NearList')||{}).innerText||'', btn: (document.getElementById('v370NearBtn')||{}).textContent||'', offVis: !(document.getElementById('v370NearOff')||{}).hidden, busyTxt: ((document.getElementById('v370NearList')||{}).innerText||'').indexOf('위치를 확인하는 중')>=0, checkins: window.__near.checkins, gets: window.__near.gets, note: (document.getElementById('v370NearNote')||{}).textContent||'' })")
    check('⑤-6 주변 친구 찾기 정상 경로 — 위치 권한 → 체크인 POST → GET 목록 1명(가까운친구 · 같은 동네) · 🔄 다시 찾기 · 숨기기 버튼 · busy 해제',
          n0['btn'] and n1['items'] == 1 and '가까운친구' in n1['txt'] and '같은 동네' in n1['txt'] and (not n1['busyTxt']) and n1['offVis'] and n1['checkins'] >= 1 and n1['gets'] >= 1 and n1['note'] == '', (n0, n1))
    pg.screenshot(path=os.path.join(SHOTS, 'v387_nearby_ok_390.png'))
    # 숨기기 → 해제
    ev(pg, "() => { document.getElementById('v370NearOff').click(); }"); pg.wait_for_timeout(700)
    check('⑤-7 [숨기기(체크인 끄기)] → 목록 비움 · 토스트 · 숨기기 버튼 다시 숨김', '주변 친구 찾기를 껐어요' in ev(pg, "() => (document.getElementById('ch3Toast')||{}).textContent||''") and ev(pg, "() => document.getElementById('v370NearOff').hidden") is True)
    # 지오로케이션 무응답 → 7초 워치독 (무한 대기 0)
    ev(pg, "() => { navigator.geolocation.getCurrentPosition = function(){ /* never calls back */ }; }")
    ev(pg, "() => { document.getElementById('v370NearBtn').click(); }"); pg.wait_for_timeout(500)
    mid = J(pg, "() => JSON.stringify({ busyTxt: ((document.getElementById('v370NearList')||{}).innerText||'').indexOf('위치를 확인하는 중')>=0, disabled: document.getElementById('v370NearBtn').disabled })")
    pg.wait_for_timeout(7200)
    n2 = J(pg, "() => JSON.stringify({ txt: (document.getElementById('v370NearList')||{}).innerText||'', note: (document.getElementById('v370NearNote')||{}).textContent||'', btnDisabled: document.getElementById('v370NearBtn').disabled, btn: (document.getElementById('v370NearBtn')||{}).textContent||'', busy: jb370Profile.nearby.busy })")
    check('⑤-8 위치가 영원히 응답하지 않아도 7초 뒤 「위치를 확인하는 중…」 해제 · 실패 안내 · 버튼 다시 누를 수 있음 (무한 대기 0)',
          mid['busyTxt'] and n2['busy'] is False and n2['btnDisabled'] is False and '위치를 확인하는 중' not in n2['txt'] and n2['note'] == '주변 친구를 찾지 못했어요 · 잠시 후 다시 시도해 주세요', (mid, n2))
    pg.close(); ctx.close()

    # 위치 권한 거부
    ctx, pg, errs = fresh(390, 844, 'live', geo=False)
    ev(pg, MOCK_JS); ev(pg, NEAR_STUB)
    open_ch3(pg, 'friends'); open_id_live(pg)
    ev(pg, "() => { navigator.geolocation.getCurrentPosition = function(ok, err){ setTimeout(function(){ err && err({ code: 1, message: 'denied' }); }, 80); }; }")
    ev(pg, "() => { document.getElementById('v370NearBtn').click(); }"); pg.wait_for_timeout(900)
    n3 = J(pg, "() => JSON.stringify({ note: (document.getElementById('v370NearNote')||{}).textContent||'', txt: (document.getElementById('v370NearList')||{}).innerText||'', busy: jb370Profile.nearby.busy, btnDisabled: document.getElementById('v370NearBtn').disabled, toast: (document.getElementById('ch3Toast')||{}).textContent||'' })")
    check('⑤-9 위치 권한 거부 — 「위치 권한을 허용해 주세요」 안내 + 토스트 · busy 해제 · 버튼 다시 활성 (멈춤 0)',
          n3['note'] == '위치 권한을 허용해 주세요' and n3['busy'] is False and n3['btnDisabled'] is False and '위치를 확인하는 중' not in n3['txt'] and n3['toast'] == '위치 권한을 허용해 주세요', n3)
    pg.close(); ctx.close()

    # 서버 응답 없음 → apiFetch 9초 타임아웃 → busy 해제
    ctx, pg, errs = fresh(390, 844, 'live', geo=True)
    ev(pg, MOCK_JS); ev(pg, NEAR_STUB)
    ev(pg, "() => { window.__near.hang = true; }")
    open_ch3(pg, 'friends'); open_id_live(pg)
    ev(pg, "() => { document.getElementById('v370NearBtn').click(); }"); pg.wait_for_timeout(600)
    h0 = J(pg, "() => JSON.stringify({ busyTxt: ((document.getElementById('v370NearList')||{}).innerText||'').indexOf('위치를 확인하는 중')>=0, busy: jb370Profile.nearby.busy })")
    pg.wait_for_timeout(9600)
    n4 = J(pg, "() => JSON.stringify({ txt: (document.getElementById('v370NearList')||{}).innerText||'', note: (document.getElementById('v370NearNote')||{}).textContent||'', busy: jb370Profile.nearby.busy, btnDisabled: document.getElementById('v370NearBtn').disabled })")
    check('⑤-10 서버가 응답하지 않아도 9초 타임아웃 뒤 busy 해제 · 실패 안내 · 재시도 가능 (무한 대기 0)',
          h0['busyTxt'] and n4['busy'] is False and '위치를 확인하는 중' not in n4['txt'] and n4['note'] == '주변 친구를 찾지 못했어요 · 잠시 후 다시 시도해 주세요' and n4['btnDisabled'] is False, (h0, n4))
    pg.close(); ctx.close()

    # 안드로이드 위치 권한이 아직 없음(재설치 직후) → 권한 요청 → 허용되면 이어서 검색
    ctx, pg, errs = fresh(390, 844, 'live', geo=True)
    ev(pg, MOCK_JS); ev(pg, NEAR_STUB)
    ev(pg, """() => { window.__perm = { loc: false, asked: 0 }; window.AndroidBridge.v372PermStatus = function(){ return JSON.stringify({ notif: true, battery: true, mic: true, cam: true, bt: true, loc: window.__perm.loc }); }; window.AndroidBridge.v372PermRequest = function(id){ if (id === 'loc') { window.__perm.asked++; setTimeout(function(){ window.__perm.loc = true; }, 700); return 'requested'; } return 'unsupported'; }; }""")
    open_ch3(pg, 'friends'); open_id_live(pg)
    ev(pg, "() => { document.getElementById('v370NearBtn').click(); }"); pg.wait_for_timeout(300)
    p0 = J(pg, "() => JSON.stringify({ asked: window.__perm.asked, busy: jb370Profile.nearby.busy })")
    pg.wait_for_timeout(2000)
    n5 = J(pg, "() => JSON.stringify({ asked: window.__perm.asked, loc: window.__perm.loc, items: document.querySelectorAll('#v370NearList [data-v370-near]').length, txt: (document.getElementById('v370NearList')||{}).innerText||'', busy: jb370Profile.nearby.busy, note: (document.getElementById('v370NearNote')||{}).textContent||'' })")
    check('⑤-11 재설치 직후 위치 권한 없음 → v372PermRequest(loc) 요청 → 허용되면 이어서 체크인·목록 표시',
          p0['asked'] == 1 and n5['loc'] and n5['items'] == 1 and '가까운친구' in n5['txt'] and n5['busy'] is False and n5['note'] == '', (p0, n5))
    check('⑤-12 주변 친구 찾기 구간 pageerror 0', errs == [], errs[:3])
    pg.close(); ctx.close()

    # =====================================================================
    print('\n[⑥ 58-6 — 명함 지갑(타인 명함만 · 친구 추가) · 내 명함(삭제 · 미니 QR 항상 ON)]')
    # =====================================================================
    ctx, pg, errs = fresh(390, 844, 'offline')
    open_ch3(pg, 'friends')
    ev(pg, SEED_CARDS)
    ev(pg, "() => { window.jbOpenMessenger({ tab: 'friends' }); }"); pg.wait_for_timeout(500)
    ev(pg, "() => { document.getElementById('v366QrBtn').click(); }"); pg.wait_for_timeout(500)
    ev(pg, "() => { document.getElementById('v363TabCard').click(); }"); pg.wait_for_timeout(800)
    # 내 명함 먼저: 토글 없음 · QR 항상 ON · 삭제 버튼
    m0 = J(pg, "() => { const host=document.getElementById('v363CardHost'); const list=document.getElementById('v376MyList'); return JSON.stringify({ items: Array.from(list.querySelectorAll('.v376MyItem')).map(x=>x.getAttribute('data-v376-item')), del: list.querySelectorAll('.v376MyDel').length, qrToggle: document.querySelectorAll('#v363PaneCard .v376QrToggle').length, qrBox: host.querySelectorAll('.v376QrBox').length, qrSvg: host.querySelectorAll('.v376QrBox svg').length, tools: (document.getElementById('v376MineTools')||{}).innerText||'', genRowToggle: document.querySelectorAll('#v376GenQrRow .v376QrToggle').length, toolsTxt: (document.getElementById('v376MineTools')||{}).textContent||'' }); }")
    check('⑥-1 내 명함 탭 — 「미니 QR 넣기」 토글 0(도구줄·생성기 행 모두) · 내 명함 미리보기 카드에 미니 QR 항상 표시(.v376QrBox svg) · 내 명함 2장 각각 삭제 버튼 · 도구줄은 「새 명함 만들기」만',
          m0['items'] == ['mc_1', 'mc_2'] and m0['del'] == 2 and m0['qrToggle'] == 0 and m0['genRowToggle'] == 0 and m0['qrBox'] == 1 and m0['qrSvg'] == 1
          and m0['tools'].strip() == '➕ 새 명함 만들기', m0)
    pg.screenshot(path=os.path.join(SHOTS, 'v387_mine_390.png'))
    # 지갑 서브탭 → 내 명함 숨김 · 타인 명함만
    ev(pg, "() => { document.getElementById('v373TabWallet').click(); }"); pg.wait_for_timeout(1000)
    w0 = J(pg, """() => { const host=document.getElementById('v363CardHost'); const mine=document.getElementById('v373MineSec'); const pane=document.getElementById('v363PaneCard');
      return JSON.stringify({ sub: pane.getAttribute('data-v373-sub'), hostHidden: host.hidden, hostDisp: getComputedStyle(host).display, mineHidden: mine.hidden, mineDisp: getComputedStyle(mine).display,
        items: Array.from(document.querySelectorAll('#v373WalletList .v373wItem')).map(x=>x.getAttribute('data-v373-witem')), text: pane.innerText.replace(/\\n+/g,' | '), hasJun: pane.innerText.indexOf('JUN')>=0,
        addBtns: Array.from(document.querySelectorAll('#v373WalletList .v387wAdd')).map(x=>x.getAttribute('data-v387-fadd')+':'+x.textContent+':'+x.disabled), delBtns: document.querySelectorAll('#v373WalletList .v373wDel').length }); }""")
    check('⑥-2 명함 지갑 탭 — 내 명함 미리보기 카드(#v363CardHost)·내 명함 섹션 숨김(display none) · 지갑에는 타인 명함 2장만 · 내 명함 「JUN」 안 섞임 · 각 명함에 [친구 추가] 버튼',
          w0['sub'] == 'wallet' and w0['hostHidden'] and w0['hostDisp'] == 'none' and w0['mineHidden'] and w0['mineDisp'] == 'none'
          and w0['items'] == ['wc_1', 'wc_2'] and ('JUN' not in w0['text']) and w0['delBtns'] == 2
          and w0['addBtns'] == ['wc_1:친구 추가:false', 'wc_2:친구 추가:false'], w0)
    pg.screenshot(path=os.path.join(SHOTS, 'v387_wallet_390.png'))
    # ID 없는 종이 명함 → 안내 토스트
    ev(pg, "() => { document.querySelector('#v373WalletList [data-v387-fadd=\"wc_2\"]').click(); }"); pg.wait_for_timeout(600)
    w1 = J(pg, "() => JSON.stringify({ toast: (document.getElementById('ch3Toast')||{}).textContent||'', requested: JB_CH3_MESSENGER.getState().requested||{}, nReq: Object.keys(JB_CH3_MESSENGER.getState().requested||{}).length })")
    check('⑥-3 ID 없는 명함 [친구 추가] → 「BeeChat에 등록된 ID가 없는 명함이에요」 안내 토스트 · 요청 안 보냄',
          w1['toast'] == 'BeeChat에 등록된 ID가 없는 명함이에요' and w1['nReq'] == 0, w1)
    # uid 있는 명함 → 친구 요청 전송
    ev(pg, "() => { document.querySelector('#v373WalletList [data-v387-fadd=\"wc_1\"]').click(); }"); pg.wait_for_timeout(900)
    w2 = J(pg, "() => JSON.stringify({ toast: (document.getElementById('ch3Toast')||{}).textContent||'', btn: Array.from(document.querySelectorAll('#v373WalletList .v387wAdd')).map(x=>x.getAttribute('data-v387-fadd')+':'+x.textContent+':'+x.disabled), requested: JB_CH3_MESSENGER.getState().requested||{} })")
    check('⑥-4 BeeChat ID(uid) 있는 명함 [친구 추가] → 친구 요청 전송 · 토스트 「친구 요청을 보냈어요」 · 버튼 → 「요청됨」 비활성',
          w2['toast'] == '친구 요청을 보냈어요' and 'wc_1:요청됨:true' in w2['btn'] and w2['requested'].get('ac_shop_a') is True, w2)
    # 내 명함 삭제 — 취소 → 유지 · 확인 → 삭제 · 마지막 장 → 0장 빈 상태
    ev(pg, "() => { document.getElementById('v373TabMine').click(); }"); pg.wait_for_timeout(700)
    ev(pg, "() => { document.querySelector('.v376MyDel[data-v376-mydel=\"mc_2\"]').click(); }"); pg.wait_for_timeout(400)
    del1 = J(pg, "() => JSON.stringify({ open: !document.getElementById('v376MyDelModal').hidden, txt: (document.getElementById('v376MyDelText')||{}).textContent||'', yes: (document.getElementById('v376MyDelYes')||{}).textContent||'', no: (document.getElementById('v376MyDelNo')||{}).textContent||'' })")
    ev(pg, "() => { document.getElementById('v376MyDelNo').click(); }"); pg.wait_for_timeout(350)
    del_c = J(pg, "() => JSON.stringify({ open: !document.getElementById('v376MyDelModal').hidden, items: document.querySelectorAll('#v376MyList .v376MyItem').length })")
    check('⑥-5 내 명함 삭제 — 삭제 버튼 → 확인창(「MN주택공사」 명함을 지울까요? · 취소/삭제하기) → [취소]엔 그대로 2장',
          del1['open'] and 'MN주택공사' in del1['txt'] and del1['yes'] == '삭제하기' and del1['no'] == '취소' and (del_c['open'] is False) and del_c['items'] == 2, (del1, del_c))
    ev(pg, "() => { document.querySelector('.v376MyDel[data-v376-mydel=\"mc_2\"]').click(); }"); pg.wait_for_timeout(300)
    ev(pg, "() => { document.getElementById('v376MyDelYes').click(); }"); pg.wait_for_timeout(600)
    del2 = J(pg, "() => JSON.stringify({ items: Array.from(document.querySelectorAll('#v376MyList .v376MyItem')).map(x=>x.getAttribute('data-v376-item')), stored: JSON.parse(localStorage.getItem('jb376_mycards_v1')||'[]').map(x=>x.id), open: !document.getElementById('v376MyDelModal').hidden })")
    check('⑥-6 [삭제하기] → mc_2 삭제 · 1장 남음(mc_1) · 저장소 [mc_1] · 확인창 닫힘',
          del2['items'] == ['mc_1'] and del2['stored'] == ['mc_1'] and del2['open'] is False, del2)
    ev(pg, "() => { document.querySelector('.v376MyDel[data-v376-mydel=\"mc_1\"]').click(); }"); pg.wait_for_timeout(300)
    ev(pg, "() => { document.getElementById('v376MyDelYes').click(); }"); pg.wait_for_timeout(700)
    del3 = J(pg, "() => JSON.stringify({ items: document.querySelectorAll('#v376MyList .v376MyItem').length, empty: (document.getElementById('v387MyEmpty')||{}).textContent||'', stored: JSON.parse(localStorage.getItem('jb376_mycards_v1')||'[]').length, cleared: localStorage.getItem('jb376_mycards_cleared_v1'), loadMy: jb376Card.loadMy().length, legacyName: (JSON.parse(localStorage.getItem('jb358_bizcard_v1')||'{}').name||''), genOpen: !!document.getElementById('v374GenBox') && !document.getElementById('v374GenBox').hidden })")
    check('⑥-7 마지막 내 명함도 삭제 → 0장 허용 · 「저장된 내 명함이 없어요 · 새 명함으로 만들어 보세요」 빈 상태 · loadMy 0 · 레거시 이름 비움 · 생성기 열림',
          del3['items'] == 0 and '저장된 내 명함이 없어요' in del3['empty'] and del3['stored'] == 0 and del3['cleared'] == '1' and del3['loadMy'] == 0 and del3['legacyName'] == '' and del3['genOpen'], del3)
    # 0장 상태에서 새 명함 생성 → 미니 QR 포함 저장 · cleared 해제
    ev(pg, "() => { const i=document.getElementById('v374GenName'); if(i){ i.value='새 명함'; i.dispatchEvent(new Event('input',{bubbles:true})); } document.getElementById('v374GenBtn').click(); }"); pg.wait_for_timeout(700)
    gen1 = J(pg, "() => JSON.stringify({ reveal: !document.getElementById('v374GenReveal').hidden, qrBox: document.querySelectorAll('#v374GenPrev .v376QrBox').length, genQrSvg: document.querySelectorAll('#v374GenPrev .v376QrBox svg').length })")
    ev(pg, "() => { document.getElementById('v374GenSave').click(); }"); pg.wait_for_timeout(900)
    gen2 = J(pg, "() => JSON.stringify({ stored: JSON.parse(localStorage.getItem('jb376_mycards_v1')||'[]').map(x=>x.name), cleared: localStorage.getItem('jb376_mycards_cleared_v1'), loadMy: jb376Card.loadMy().length, qrInTheme: (function(){ const a=jb376Card.loadMy(); return a.length ? !!(a[0].theme && a[0].theme.qr) : false; })(), qrBox: document.querySelectorAll('#v363CardHost .v376QrBox').length })")
    check('⑥-8 0장 상태에서 새 명함 생성 — 생성기 미리보기에도 미니 QR 자동 표시(토글 없이) · 저장 후 1장 · 테마 qr:1 · 상단 카드에 QR 표시 · cleared 해제',
          gen1['reveal'] and gen1['qrBox'] >= 1 and gen1['genQrSvg'] >= 1 and len(gen2['stored']) == 1 and gen2['stored'][0] == '새 명함'
          and gen2['cleared'] == '0' and gen2['loadMy'] == 1 and gen2['qrInTheme'] and gen2['qrBox'] >= 1, (gen1, gen2))
    check('⑥-9 명함 지갑·내 명함 구간 pageerror 0', errs == [], errs[:3])
    pg.close(); ctx.close()

    # 360 · 다크 지갑
    ctx, pg, errs = fresh(360, 800, 'offline')
    open_ch3(pg, 'friends')
    ev(pg, SEED_CARDS)
    set_dark(pg, True)
    ev(pg, "() => { document.getElementById('v366QrBtn').click(); }"); pg.wait_for_timeout(500)
    ev(pg, "() => { document.getElementById('v363TabCard').click(); }"); pg.wait_for_timeout(700)
    ev(pg, "() => { document.getElementById('v373TabWallet').click(); }"); pg.wait_for_timeout(900)
    w360 = J(pg, "() => { const pane=document.getElementById('v363PaneCard'); const items=Array.from(document.querySelectorAll('#v373WalletList .v373wItem')); const add=document.querySelector('#v373WalletList .v387wAdd'); const r=add?add.getBoundingClientRect():null; return JSON.stringify({ theme: document.documentElement.getAttribute('data-theme'), hostDisp: getComputedStyle(document.getElementById('v363CardHost')).display, n: items.length, addRight: r?Math.round(r.right):0, docW: document.documentElement.scrollWidth, vw: window.innerWidth, paneSW: pane.scrollWidth, paneCW: pane.clientWidth }); }")
    check('⑥-10 360px 다크 명함 지갑 — 내 명함 숨김 유지 · 타인 명함 2장 · [친구 추가] 버튼 화면 안 · 가로 넘침 0 · pageerror 0',
          w360['theme'] == 'dark' and w360['hostDisp'] == 'none' and w360['n'] == 2 and w360['addRight'] <= 360 and w360['docW'] <= 360 and w360['paneSW'] <= w360['paneCW'] + 1 and errs == [], (w360, errs[:2]))
    pg.screenshot(path=os.path.join(SHOTS, 'v387_wallet_dark_360.png'))
    pg.close(); ctx.close()

    # =====================================================================
    print('\n[⑦ 58-7 — BeeChat 설정: 알림 방식 · 스위치 3종 (라이트 · 다크)]')
    # =====================================================================
    ctx, pg, errs = fresh(390, 844, 'offline')
    open_ch3(pg, 'friends')
    set_dark(pg, False)
    ev(pg, "() => { document.querySelector('#ch3App [data-act=\"openSettings\"]').click(); }"); pg.wait_for_timeout(700)
    s0 = J(pg, """() => { const sws=Array.from(document.querySelectorAll('#ch3App .ch3-switch')).map(x=>({id:x.id||'disc', cls:x.className, bg:getComputedStyle(x).backgroundColor, chk:x.getAttribute('aria-checked')}));
      const segs=Array.from(document.querySelectorAll('#ch3App .ch3-segbtn')).map(x=>({mode:x.getAttribute('data-mode'), cls:x.className, bg:getComputedStyle(x).backgroundColor, color:getComputedStyle(x).color}));
      return JSON.stringify({ theme: document.documentElement.getAttribute('data-theme'), n: sws.length, sws, segs, mode: JB_CH3_MESSENGER.getNotifyMode() }); }""")
    check('⑦-1 설정 시트(라이트) — 스위치 3종(추천 친구 노출·전체 알림·다크 모드) · 알림 방식 3버튼(소리·진동·무음) · 기본 소리 ON 노란색 · ON 스위치 노란색/ OFF(다크) 어두운 트랙',
          s0['n'] == 3 and [x['id'] for x in s0['sws']] == ['disc', 'v366AllNotifySw', 'v385DarkSw']
          and [x['mode'] for x in s0['segs']] == ['sound', 'vibrate', 'silent'] and s0['mode'] == 'sound'
          and s0['segs'][0]['bg'] == 'rgb(255, 212, 59)' and s0['segs'][1]['bg'] == 'rgb(255, 255, 255)'
          and s0['sws'][0]['bg'] == 'rgb(255, 212, 59)' and s0['sws'][0]['chk'] == 'true' and s0['sws'][2]['bg'] != 'rgb(255, 212, 59)' and s0['sws'][2]['chk'] == 'false', s0)
    pg.screenshot(path=os.path.join(SHOTS, 'v387_settings_light_390.png'))
    # 알림 방식 진동 탭 → 선택 반영 + 저장
    ev(pg, "() => { document.querySelector('#ch3App .ch3-segbtn[data-mode=\"vibrate\"]').click(); }"); pg.wait_for_timeout(450)
    s1 = J(pg, "() => JSON.stringify({ mode: JB_CH3_MESSENGER.getNotifyMode(), ls: localStorage.getItem('jb_ch3_notify_mode'), on: Array.from(document.querySelectorAll('#ch3App .ch3-segbtn.on')).map(x=>x.getAttribute('data-mode')), bg: getComputedStyle(document.querySelector('#ch3App .ch3-segbtn[data-mode=\"vibrate\"]')).backgroundColor, offBg: getComputedStyle(document.querySelector('#ch3App .ch3-segbtn[data-mode=\"sound\"]')).backgroundColor, toast: (document.getElementById('ch3Toast')||{}).textContent||'' })")
    check('⑦-2 [진동] 탭 → 알림 방식 vibrate · 버튼 선택 표시(노란 배경) · 소리 버튼 해제 · localStorage 저장 · 토스트',
          s1['mode'] == 'vibrate' and s1['ls'] == 'vibrate' and s1['on'] == ['vibrate'] and s1['bg'] == 'rgb(255, 212, 59)' and s1['offBg'] == 'rgb(255, 255, 255)' and '알림 방식을 바꿨어요' in s1['toast'], s1)
    # 스위치 3종 토글
    ev(pg, "() => { document.querySelector('#ch3App [data-act=\"toggleDiscoverable\"]').click(); }"); pg.wait_for_timeout(450)
    ev(pg, "() => { document.querySelector('#ch3App [data-act=\"toggleAllNotify\"]').click(); }"); pg.wait_for_timeout(450)
    s2 = J(pg, "() => { const g=id=>{ const b=document.querySelector('#ch3App .ch3-switch'+id) || document.getElementById(id); return b; }; const disc=document.querySelector('#ch3App [data-act=\"toggleDiscoverable\"]'); const all=document.getElementById('v366AllNotifySw'); return JSON.stringify({ disc: JB_CH3_MESSENGER.getState().profile.discoverable, all: JB_CH3_MESSENGER.getState().allNotify, discCls: disc.className, discBg: getComputedStyle(disc).backgroundColor, discChk: disc.getAttribute('aria-checked'), allCls: all.className, allBg: getComputedStyle(all).backgroundColor, allChk: all.getAttribute('aria-checked') }); }")
    check('⑦-3 추천 친구 노출·전체 알림 스위치 탭 → 상태 OFF 반영(aria-checked=false · 트랙 어두운 회색) · 저장',
          s2['disc'] is False and s2['all'] is False and 'on' not in s2['discCls'] and 'on' not in s2['allCls']
          and s2['discBg'] == 'rgb(191, 198, 210)' and s2['allBg'] == 'rgb(191, 198, 210)' and s2['discChk'] == 'false' and s2['allChk'] == 'false', s2)
    ev(pg, "() => { document.querySelector('#ch3App [data-act=\"toggleDiscoverable\"]').click(); }"); pg.wait_for_timeout(450)
    s3 = J(pg, "() => { const disc=document.querySelector('#ch3App [data-act=\"toggleDiscoverable\"]'); return JSON.stringify({ disc: JB_CH3_MESSENGER.getState().profile.discoverable, cls: disc.className, bg: getComputedStyle(disc).backgroundColor, chk: disc.getAttribute('aria-checked') }); }")
    check('⑦-4 추천 친구 노출 다시 탭 → ON 복귀(노란 트랙 · aria-checked=true)', s3['disc'] is True and 'on' in s3['cls'] and s3['bg'] == 'rgb(255, 212, 59)' and s3['chk'] == 'true', s3)
    # 다크 모드 토글 → 다크에서도 ON/OFF 구분
    ev(pg, "() => { document.getElementById('v385DarkSw').click(); }"); pg.wait_for_timeout(600)
    s4 = J(pg, """() => { const sws=Array.from(document.querySelectorAll('#ch3App .ch3-switch')).map(x=>({id:x.id||'disc', cls:x.className, bg:getComputedStyle(x).backgroundColor, chk:x.getAttribute('aria-checked')}));
      const segs=Array.from(document.querySelectorAll('#ch3App .ch3-segbtn')).map(x=>({mode:x.getAttribute('data-mode'), cls:x.className, bg:getComputedStyle(x).backgroundColor, color:getComputedStyle(x).color}));
      return JSON.stringify({ theme: document.documentElement.getAttribute('data-theme'), sws, segs, toast: (document.getElementById('ch3Toast')||{}).textContent||'' }); }""")
    check('⑦-5 [다크 모드] 탭 → dark 전환 · 다크에서도 ON 스위치(추천 친구 노출·다크 모드) 노란 트랙 / OFF 스위치(전체 알림) 어두운 트랙 · 선택된 [진동] 버튼 노란 배경 + 어두운 글씨 / 미선택 어두운 배경',
          s4['theme'] == 'dark' and s4['sws'][0]['bg'] == 'rgb(255, 212, 59)' and s4['sws'][0]['chk'] == 'true'
          and s4['sws'][1]['bg'] == 'rgb(57, 64, 78)' and s4['sws'][1]['chk'] == 'false'
          and s4['sws'][2]['bg'] == 'rgb(255, 212, 59)' and s4['sws'][2]['chk'] == 'true'
          and s4['segs'][1]['bg'] == 'rgb(255, 212, 59)' and s4['segs'][1]['color'] == 'rgb(23, 18, 0)'
          and s4['segs'][0]['bg'] == 'rgb(36, 41, 51)' and s4['segs'][2]['bg'] == 'rgb(36, 41, 51)'
          and '다크 모드를 켰어요' in s4['toast'], s4)
    pg.screenshot(path=os.path.join(SHOTS, 'v387_settings_dark_390.png'))
    # 무음 탭 (다크에서 선택 표시 유지)
    ev(pg, "() => { document.querySelector('#ch3App .ch3-segbtn[data-mode=\"silent\"]').click(); }"); pg.wait_for_timeout(450)
    s5 = J(pg, "() => JSON.stringify({ mode: JB_CH3_MESSENGER.getNotifyMode(), on: Array.from(document.querySelectorAll('#ch3App .ch3-segbtn.on')).map(x=>x.getAttribute('data-mode')), bg: getComputedStyle(document.querySelector('#ch3App .ch3-segbtn[data-mode=\"silent\"]')).backgroundColor })")
    check('⑦-6 다크 모드에서 [무음] 탭 → silent 선택 표시(노란 배경) · 다른 버튼 해제', s5['mode'] == 'silent' and s5['on'] == ['silent'] and s5['bg'] == 'rgb(255, 212, 59)', s5)
    # 다크 해제
    ev(pg, "() => { document.getElementById('v385DarkSw').click(); }"); pg.wait_for_timeout(500)
    check('⑦-7 설정 시트 pageerror 0 · 라이트 복귀', ev(pg, "() => document.documentElement.getAttribute('data-theme')") == 'light' and errs == [], errs[:3])
    pg.close(); ctx.close()

    ctx, pg, errs = fresh(360, 800, 'offline')
    open_ch3(pg, 'friends')
    ev(pg, "() => { document.querySelector('#ch3App [data-act=\"openSettings\"]').click(); }"); pg.wait_for_timeout(700)
    s360 = J(pg, "() => { const sh=document.querySelector('#ch3App .ch3-sheet'); const r=sh.getBoundingClientRect(); const segs=Array.from(document.querySelectorAll('#ch3App .ch3-segbtn')).map(x=>Math.round(x.getBoundingClientRect().right)); return JSON.stringify({ right: Math.round(r.right), segs, sw: document.querySelectorAll('#ch3App .ch3-switch').length, swRight: (function(){ const x=document.getElementById('v385DarkSw'); return x?Math.round(x.getBoundingClientRect().right):0; })(), docW: document.documentElement.scrollWidth, vw: window.innerWidth, swSW: sh.scrollWidth, swCW: sh.clientWidth }); }")
    check('⑦-8 360px 설정 — 스위치 3종·알림 방식 버튼 화면 안 · 가로 넘침 0 · pageerror 0', s360['sw'] == 3 and s360['right'] <= 360 and all(b <= 360 for b in s360['segs']) and s360['swRight'] <= 360 and s360['docW'] <= 360 and s360['swSW'] <= s360['swCW'] + 1 and errs == [], (s360, errs[:2]))
    pg.close(); ctx.close()

    # =====================================================================
    print('\n[⑧ 58-8 — 프로필 사진: label+화면 밖 input · 선택/재선택]')
    # =====================================================================
    ctx, pg, errs = fresh(390, 844, 'offline')
    open_ch3(pg, 'friends')
    ev(pg, "() => { const st=JB_CH3_MESSENGER.getState(); st.sheet={ type:'profileEdit' }; JB_CH3_MESSENGER.render(); }"); pg.wait_for_timeout(600)
    p0 = J(pg, """() => { const pk=document.getElementById('v370AvPick'); const inp=document.getElementById('v370AvFile'); if(!pk||!inp) return JSON.stringify({ ok:false }); const cs=getComputedStyle(inp); const c0=getComputedStyle(pk);
      return JSON.stringify({ ok:true, tag: pk.tagName, forAttr: pk.getAttribute('for'), act: pk.getAttribute('data-act'), inpId: inp.id, hiddenAttr: inp.hasAttribute('hidden'), disp: cs.display, pos: cs.position, left: cs.left, w: cs.width, h: cs.height, op: cs.opacity, accept: inp.accept, pkVis: !!pk.offsetParent, pkH: Math.round(pk.getBoundingClientRect().height) }); }""")
    check('⑧-1 프로필 편집 — 사진 고르기 #v370AvPick 은 <label for="v370AvFile"> · 입력창은 hidden 속성 없이 화면 밖 투명(position absolute · left -9999px · opacity 0 · display≠none · 아주 작은 크기) · 버튼 보임',
          p0.get('ok') and p0['tag'] == 'LABEL' and p0['forAttr'] == 'v370AvFile' and p0['act'] == 'pickAvatar' and p0['inpId'] == 'v370AvFile'
          and (p0['hiddenAttr'] is False) and p0['disp'] != 'none' and p0['pos'] == 'absolute' and p0['left'] == '-9999px'
          and int(p0['w'].replace('px', '')) <= 30 and int(p0['h'].replace('px', '')) <= 30 and p0['op'] == '0' and p0['accept'] == 'image/*' and p0['pkVis'] and p0['pkH'] >= 38, p0)
    pg.screenshot(path=os.path.join(SHOTS, 'v387_profile_edit_390.png'))
    # label 탭 → input 클릭 유도 (네이티브 label 동작)
    ev(pg, "() => { window.__inpClicks=0; const inp=document.getElementById('v370AvFile'); inp.addEventListener('click', function(ev){ window.__inpClicks++; try{ ev.preventDefault(); }catch(e){} }); document.getElementById('v370AvPick').click(); }"); pg.wait_for_timeout(300)
    p1 = J(pg, "() => JSON.stringify({ clicks: window.__inpClicks, sheet: JB_CH3_MESSENGER.getState().sheet && JB_CH3_MESSENGER.getState().sheet.type })")
    check('⑧-2 [사진 고르기] label 탭 → #v370AvFile click 유도(네이티브 label for) · preventDefault 로 가로채지 않음 · 시트 유지',
          p1['clicks'] >= 1 and p1['sheet'] == 'profileEdit', p1)
    # 파일 선택 → 미리보기 · 노트 · 지우기 버튼 · value 초기화(재선택 가능)
    pg.set_input_files('#v370AvFile', PNG_PATH); pg.wait_for_timeout(1400)
    p2 = J(pg, "() => JSON.stringify({ draft: JB_CH3_MESSENGER.getState().avatarDraft, note: (document.getElementById('v370AvNote')||{}).textContent||'', prev: (document.getElementById('v370AvPrev')||{}).innerHTML||'', clearBtn: !!document.getElementById('v370AvClear'), val: document.getElementById('v370AvFile').value, busy: JB_CH3_MESSENGER.getState().avatarBusy })")
    check('⑧-3 사진 선택 → 256px JPEG 업로드(목) → avatarDraft photo · 미리보기 갱신 · 안내 문구 · ✕ 지우기 버튼 · input value 초기화(같은 사진 재선택 가능)',
          bool(p2['draft']) and p2['draft'].get('type') == 'photo' and bool(p2['draft'].get('fileId')) and 'photo' in p2['prev']
          and p2['clearBtn'] and p2['val'] == '' and p2['busy'] is False, p2)
    # 같은 사진 다시 선택
    pg.set_input_files('#v370AvFile', PNG_PATH); pg.wait_for_timeout(1200)
    p3 = J(pg, "() => JSON.stringify({ draft: JB_CH3_MESSENGER.getState().avatarDraft, val: document.getElementById('v370AvFile').value, note: (document.getElementById('v370AvNote')||{}).textContent||'' })")
    check('⑧-4 같은 사진 다시 선택 — 재선택 정상 동작(value 초기화 덕분) · draft 유지', bool(p3['draft']) and p3['draft'].get('type') == 'photo' and p3['val'] == '' and p3['note'] != '', p3)
    # ✕ 지우기
    ev(pg, "() => { document.getElementById('v370AvClear').click(); }"); pg.wait_for_timeout(400)
    p4 = J(pg, "() => JSON.stringify({ draft: JB_CH3_MESSENGER.getState().avatarDraft, clearBtn: !!document.getElementById('v370AvClear') })")
    check('⑧-5 [✕] 고른 사진 지우기 → draft 초기화 · 지우기 버튼 사라짐', p4['draft'] is None and p4['clearBtn'] is False, p4)
    check('⑧-6 프로필 사진 구간 pageerror 0', errs == [], errs[:3])
    pg.close(); ctx.close()

    # =====================================================================
    print('\n[⑨ 390px · 360px · 다크 종합 — 버전 푸터 · pageerror 0]')
    # =====================================================================
    ctx, pg, errs = fresh(390, 844, 'offline')
    ft = J(pg, "() => JSON.stringify({ foot: Array.from(document.querySelectorAll('.footver')).map(x=>x.textContent), c387: (window.jb387Fixes||{}).version, verIn: typeof window.V265_VERSION !== 'undefined' ? window.V265_VERSION : '' })")
    check('⑨-1 버전 1.0.187/387 — 푸터 전부 1.0.187(2곳 이상) · v387 모듈 387', len(ft['foot']) >= 2 and all(x == 'June bee Version 1.0.187' for x in ft['foot']) and ft['c387'] == 387, ft)
    open_ch3(pg, 'friends')
    ev(pg, SEED_DEMO); pg.wait_for_timeout(800)
    ev(pg, "() => { document.querySelector('#ch3Main .v387StarBtn[data-uid=\"u_minji\"]').click(); }"); pg.wait_for_timeout(500)
    set_dark(pg, True)
    pg.screenshot(path=os.path.join(SHOTS, 'v387_friends_dark_390.png'))
    check('⑨-2 390px 다크 BeeChat 친구 탭(즐겨찾기 포함) pageerror 0', errs == [], errs[:3])
    pg.close(); ctx.close()

    browser.close()

print('\n============================================')
print('v387 QA 결과: PASS %d · FAIL %d' % (PASS, FAIL))
if FAILED:
    print('실패 항목:')
    for x in FAILED: print('  - ' + x)
sys.exit(0 if FAIL == 0 else 1)
