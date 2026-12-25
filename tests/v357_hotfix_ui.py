#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v357 검사 — June bee v357 핫픽스 (1.0.157 / versionCode 357)
  ① 커뮤니티 라벨 이모지 깜빡임 제거 (paintLabels 감싸기 — 동기 tidyLabels)
  ② 홈 기본 9개 3×3 복귀 + 🌤️ 날씨는 여행 비서 헤더 오른쪽 작은 아이콘(#v357WxBtn)
  ③ 📔 여행 일기 · 일기·코스 공유 아이콘 → 3D 책자 PNG(diary-3d.png)
  ④ 🤖 AI 대화 엣지 탭 모서리 14px 0 0 14px
  ⑤ AI 대화 탭 아이콘 → 3D 청록 말풍선 PNG(ai-chat-3d.png)
  ⑥⑦ 엣지 탭 3종 28px 슬림 · 커뮤니티·비서 위(300px) / AI 대화 아래(392px)
  ⑧ 버전 1.0.157 / 357 · 공지 v357 7개 국어
  ⑨ BeeChat 단체방 유지 기간 안내 → 대화방 맨 위 닫는 알림(#v357GroupNotice · jb357_groupNoticeClosed_v1)
  ⑩ 번역기 맨 아래 바로가기 5칸 — 원형 → 둥근 사각형(13px)
  ⑪ 🐝 PRO 플로팅 기본 꺼짐 · 자동 권한 안내 0 · 클릭 시에만 안내
  ⑫ BeeChat 단체방 배지 → 👑 PRO 만
  ⑬ 바텀시트 골드 「본 기능 열기」(#v347SheetTopAct)를 모든 topAction 시트의 첫 그리드 카드로
  ⑭ 화면 모드 2개(💬 BeeChat 모드 | 🌏 커뮤니티 모드) · 작은 아이콘으로 두 화면 순환
  ⑮ 엣지 탭 3개 ↔ 주황 번역 카드(#outBubble) 겹침 0 (390/360)

  LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v357_hotfix_ui.py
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
KT_DIR = os.path.join(ANDROID, 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice')
MA_KTS = open(os.path.join(KT_DIR, 'MainActivity.kt'), encoding='utf-8').read()
FBS_KTS = open(os.path.join(KT_DIR, 'FloatingBubbleService.kt'), encoding='utf-8').read()
FBR_KTS = open(os.path.join(KT_DIR, 'FloatingBubbleRestoreReceiver.kt'), encoding='utf-8').read()


def mod(f):
    return open(os.path.join(MOD_DIR, f), encoding='utf-8').read()


V357 = mod('v357-hotfix.js')
FRONT = mod('v356-front.js')
COMM = mod('v356-community.js')
CH = mod('v356-beechat.js')
CH3 = mod('ch3-messenger.js')
GEMS = mod('v347-gems.js')
V347Q = mod('v347-quick-sheet.js')
V346 = mod('v346-polish.js')
NOTICES = mod('notices.js')
V160 = mod('v160-i18n.js')
V349F = mod('v349-fixes.js')
V342B = mod('v342-beechat-error-report.js')
SHOTS = os.environ.get('SHOT_DIR', '/workspace/work/v357-shots')
os.makedirs(SHOTS, exist_ok=True)

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[가-힣]')
EMOJI_LEAD = re.compile(r'^(?:[\U0001F300-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF\uFE0F\u200D]+\s*)')
checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-100s %s' % (name, str(detail)[:150]))
    else:
        fails.append(name)
        print('  FAIL %-100s %s' % (name, str(detail)[:300]))


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def row7(text, key):
    m = re.search(r"(?:^|[{,\s])" + re.escape(key) + r"\s*:\s*\{([^{}]*)\}", text)
    if not m:
        return None
    body = m.group(1)
    row = {}
    for k, v in re.findall(r"(ko|en|ja|zh|th|vi|es)\s*:\s*'((?:\\.|[^'\\])*)'", body):
        row[k] = v.replace(chr(92) + chr(39), chr(39))
    return row if len(row) == 7 else None


# ======================================================================
print('\n[① 버전 357 / 1.0.157 · index ≤ 4,290,000 B · assets 미러 · esprima · 금지 권한 0]')
# ======================================================================
check('build.gradle.kts versionCode 357 · versionName "1.0.157"',
      re.search(r'versionCode\s*=\s*357\b', GRADLE_TXT) is not None and 'versionName = "1.0.157"' in GRADLE_TXT)
check('index.html 버전 — 1.0.157 푸터 2곳 · V265_VERSION 157 · V265_VERSION_CODE 357 · 1.0.156 잔존 0',
      html.count('June bee Version 1.0.157') == 2
      and "var V265_VERSION = '1.0.' + '157', V265_VERSION_CODE = 357;" in html
      and "ver = '1.0.' + '157'" in html and '1.0.156' not in html)
idx_b = os.path.getsize(path)
check('index.html 크기 ≤ 4,290,000 B', idx_b <= 4290000, '%d B (여유 %d B)' % (idx_b, 4290000 - idx_b))
check('assets/index.html 미러 일치 · assets/modules 전체 동기화 · 3D PNG 미러(diary-3d · ai-chat-3d)',
      os.path.exists(ASSETS) and sha(ASSETS) == sha(path)
      and all(sha(os.path.join(MOD_DIR, f)) == sha(os.path.join(ASSETS_DIR, 'modules', f)) for f in os.listdir(MOD_DIR) if f.endswith('.js'))
      and os.path.exists(os.path.join(ASSETS_DIR, 'diary-3d.png')) and sha(os.path.join(ASSETS_DIR, 'diary-3d.png')) == sha(os.path.join(ROOT, 'diary-3d.png'))
      and os.path.exists(os.path.join(ASSETS_DIR, 'ai-chat-3d.png')) and sha(os.path.join(ASSETS_DIR, 'ai-chat-3d.png')) == sha(os.path.join(ROOT, 'ai-chat-3d.png')))
check('v160 appVersion 1.0.157 (7개) · v349 verFallback 1.0.157 · v342 오류보고 VERSION 1.0.157 / 357',
      V160.count('June bee Version 1.0.157') == 7 and '1.0.156' not in V160
      and 'June bee Version 1.0.157' in V349F and "var VERSION = '1.0.157', VERSION_CODE = 357;" in V342B)
bad_syn = []
for f in sorted(os.listdir(MOD_DIR)):
    if not f.endswith('.js'):
        continue
    try:
        esprima.parseScript(mod(f))
    except Exception as exc:  # noqa: BLE001
        bad_syn.append((f, str(exc)[:60]))
check('esprima 구문 검사 — modules/*.js 전체 OK', bad_syn == [], str(bad_syn)[:200])
check('v357 로더 — v347-gems.js 의 v356-loader 목록에 v357-hotfix.js 추가 · index 스크립트 태그 추가 0',
      "['v356-front.js', 'v356-community.js', 'v356-beechat.js', 'v356-pricing.js', 'v357-hotfix.js']" in GEMS
      and 'v357-hotfix.js' not in html and 'modules/v357-hotfix' not in html)
check('모듈 버전 357 — v318/v337/v339/v341F/v347Q/v349/v354F/v354Q · v340/v341Q/v353/v356-* VERSION 357',
      'version: 357,' in mod('v318-stereo-tier.js') and 'version: 357,' in mod('v337-mode-and-keepalive.js')
      and 'version: 357,' in mod('v339-keep-and-layout.js') and 'version: 357,' in mod('v341-final-fixes.js')
      and 'version: 357,' in V347Q and 'version: 357, T: V349_T' in V349F
      and 'version: 357, T: V354_T' in mod('v354-freeboard-fix.js') and 'version: 357, T: V354Q_T' in mod('v354-quick-translate.js')
      and 'var VERSION = 357;' in mod('v340-perf-throttle.js') and 'var VERSION = 357;' in mod('v353-ux-cleanup.js')
      and 'var VERSION = 357;' in FRONT and 'var VERSION = 357;' in COMM and 'var VERSION = 357;' in CH and 'var VERSION = 357;' in V357)
check('금지 권한/API 0건 — MEDIA_PROJECTION · YoutubeAudioCaptureService · CALL_PHONE',
      re.search(r'uses-permission[^>]*CALL_PHONE', MANIFEST) is None and 'YoutubeAudioCaptureService' not in MANIFEST and 'MEDIA_PROJECTION' not in MANIFEST
      and 'MEDIA_PROJECTION' not in V357 + FRONT + COMM + CH + CH3 and 'CALL_PHONE' not in V357 + FRONT + COMM + CH + CH3)
check('3D PNG 자산 — diary-3d.png 256×192 · ai-chat-3d.png 128×112 (투명 RGBA PNG)',
      open(os.path.join(ROOT, 'diary-3d.png'), 'rb').read(24)[:8] == b'\x89PNG\r\n\x1a\n'
      and open(os.path.join(ROOT, 'ai-chat-3d.png'), 'rb').read(24)[:8] == b'\x89PNG\r\n\x1a\n'
      and int.from_bytes(open(os.path.join(ROOT, 'diary-3d.png'), 'rb').read(24)[16:20], 'big') == 256
      and int.from_bytes(open(os.path.join(ROOT, 'diary-3d.png'), 'rb').read(24)[20:24], 'big') == 192
      and int.from_bytes(open(os.path.join(ROOT, 'ai-chat-3d.png'), 'rb').read(24)[16:20], 'big') == 128
      and int.from_bytes(open(os.path.join(ROOT, 'ai-chat-3d.png'), 'rb').read(24)[20:24], 'big') == 112)

# ======================================================================
print('\n[② 정적 — ①~⑮ 코드 확인]')
# ======================================================================
check('① v356-community: paintLabels 감싸기(wrapPaintLabels · __v357tidy) — 원본 직후 tidyLabels 동기 실행 · init+틱에서 재확인',
      'function wrapPaintLabels()' in COMM and '__v357tidy' in COMM and 'orig.apply(this, arguments); try{ tidyLabels(); }catch(e){}' in COMM
      and 'try{ wrapPaintLabels(); }catch(eW0){}' in COMM and 'try{ wrapPaintLabels(); }catch(eW1){}' in COMM)
check('② 홈에서 날씨 숨김 CSS · v356-front countHomeCells 가 v210HubBtn 을 세지 않음 · 헤더 버튼 + 클릭 → openWeatherMain',
      "#v214IconGrid #aiTripRow3.v210fork > #v210HubBtn.v352wxcell{display:none !important}" in V357
      and "if(s.id === 'v210HubBtn') continue;" in FRONT
      and "b.id = 'v357WxBtn'" in V357 and 'function ensureWxBtn()' in V357 and 'openWeatherMain' in V357
      and "head.insertBefore(b, pro)" in V357)
check('③ 여행 일기 아이콘 = <img src="diary-3d.png"> · .v356diaryIco img 64% · font-size:0 유지',
      '<img src="diary-3d.png" alt="" draggable="false">' in COMM and '.v356diaryIco img{width:64%' in COMM
      and "ico.style.fontSize = '0'" in COMM)
check('④ AI 대화 탭 모서리 — v357 CSS: #swipeHintLeft 를 오른쪽 그룹(14px 0 0 14px)으로',
      '#swipeHintRight,#v283CommTab,#v291CommTrTab,#swipeHintLeft{border-radius:14px 0 0 14px !important}' in V357
      and '#v291TrCommTab,#v344AiLeftTab,.v283commtab.left{border-radius:0 14px 14px 0 !important}' in V357)
check('⑤ AI 대화 탭 아이콘 — content:"" + url("ai-chat-3d.png") background (🤖 content 덮어씀)',
      '#swipeHintLeft .shcircle::before{content:"" !important' in V357 and 'url("ai-chat-3d.png")' in V357)
check('⑥⑦⑮ 엣지 탭 28px · 아이콘 13px · 라벨 8.5px · top 300px(커뮤니티·비서) / 392px(AI 대화) · jbAsstMode 74% 유지',
      'width:28px !important;min-width:28px !important;max-width:28px !important' in V357
      and '.v283commtabIco{font-size:13px !important' in V357 and 'font-size:8.5px !important' in V357
      and 'top:300px !important' in V357 and '#swipeHintLeft{top:392px !important}' in V357
      and 'html.jbAsstMode #v291TrCommTab,html.jbAsstMode #v344AiLeftTab,html.jbAsstMode #swipeHintRight,html.jbAsstMode #v283CommTab{top:74% !important}' in V357)
check('⑨ v356-beechat: LS jb357_groupNoticeClosed_v1 · #v357GroupNotice · 친구 탭에선 제거 · 방(.ch3-roommain)에만 · 닫기 버튼 · 종류 강조',
      "LS_GROUP_NOTICE = 'jb357_groupNoticeClosed_v1'" in CH and "d.id = 'v357GroupNotice'" in CH
      and "if(!inRoomView() || groupNoticeClosed())" in CH and "class=\"v357gnX\"" in CH
      and "classList.toggle('v357glOn'" in CH and "room.type !== 'group'" in CH
      and 'function ensureGroupLegend()' in CH and 'function roomKindOf' in CH)
check('⑨ ch3-messenger render() 끝에서 ensureGroupLegend 즉시 호출 (다시 그려도 깜빡임 없음)',
      "window.jb356Ch3.ensureGroupLegend(); } catch (eGL)" in CH3)
check('⑩ 바로가기 5칸 둥근 사각형 — #bottomToolsBar .v269qico 13px · .v269ptile 10px · ≤330px 11px',
      '#bottomToolsBar .v269qbtn .v269qico,#bottomToolsBar .v269qico[class*="v273i-"],#v269QuickRow .v269qico{border-radius:13px !important}' in V357
      and '.v269ptile .v269qico,.v269ptile .v269qico[class*="v273i-"]{border-radius:10px !important}' in V357)
check('⑪ Kotlin 플로팅 기본값 꺼짐 — MainActivity 2곳 · RestoreReceiver 1곳 false · syncFloatingBubble/isFloatingBubbleEnabled(KEY_FLOATING_BUBBLE, false)',
      MA_KTS.count('aiPrefs.getBoolean(KEY_FLOATING_BUBBLE, false)') == 2
      and 'prefs.getBoolean("floating_bubble_enabled", false)' in FBR_KTS
      and 'getBoolean(KEY_FLOATING_BUBBLE, true)' not in MA_KTS and 'floating_bubble_enabled", true' not in FBR_KTS)
check('⑪ JS 플로팅 기본 꺼짐 — v178FloatWanted 폴백 false · .on 은 wanted && perm · pref&&!perm → 권한 설정으로 · 자동 안내(v178_float_perm_hint) 제거 · overlay 자동 호출 0',
      "var on = avail && v178FloatWanted() && v178FloatPerm();" in html
      and "    }catch(e2){}\n    return false;\n  }" in html
      and 'if(v178FloatWanted() && !v178FloatPerm()){' in html
      and 'v178_float_perm_hint' not in html and 'v178FloatPermHint' not in html
      and MA_KTS.count('maybeAskOverlayPermission()') == 1)
check('⑫ ch3 groupBadge = 👑 PRO (7개 국어, 괄호 안내 없음)',
      "groupBadge: { ko: '👑 PRO', en: '👑 PRO', ja: '👑 PRO', zh: '👑 PRO', th: '👑 PRO', vi: '👑 PRO', es: '👑 PRO' }" in CH3
      and '오픈 무료' not in [l for l in CH3.splitlines() if l.strip().startswith('groupBadge:')][0])
check('⑬ 바텀시트 topAction → 첫 그리드 카드 (모든 시트 · TOP_ICONS 6종 · v357prepCard 골드 CSS · 데이터 열 수 재계산)',
      "var TOP_ICONS = { openMenu:'🍽️', openPrep:'📋', openAirport:'🛫', openTransit:'🚇', openDiary:'📸', openWeather:'🌤️' };" in V357
      and "top.classList.add('v347qcard', 'v357prepCard')" in V357 and 'grid.insertBefore(top, grid.firstChild)' in V357
      and '#v347SheetTopAct.v357prepCard' in V357 and 'linear-gradient(140deg' in V357
      and "grid.setAttribute('data-cols', String(cols))" in V357 and 'MutationObserver' in V357)
check('⑭ 화면 모드 2개 — modeCommunity 7개 국어 · v310ModeCm · LS community · 번역기/비서 버튼 제거 · 순환(양방향) · startupMode 커뮤니티',
      row7(CH, 'modeCommunity') is not None and 'function isCommunityMode()' in CH and 'function isModeCycle()' in CH
      and "c.id = 'v310ModeCm'" in CH and "lsSet(LS_SCREENMODE, 'community')" in CH
      and "wrap.removeChild(tr0)" in CH and "wrap.removeChild(as0)" in CH
      and 'repeat(2,minmax(0,1fr))' in CH and 'function hookLauncherReason()' in CH
      and "isModeCycle()) return ''" in CH and 'else if(isCommunityMode())' in CH)
check('⑰ v341-final-fixes 가 window.jb341 를 덮지 않고 합침(Object.assign) — jb341.makeMatrix 보존(QR 글자 폴백 원인 수정)',
      'window.jb341 = Object.assign(window.jb341 || {}, {' in mod('v341-final-fixes.js') and 'window.jb341 = {' not in mod('v341-final-fixes.js')
      and 'makeMatrix: makeMatrix, draw: drawQr, render: drawQr,' in mod('v341-qr-share.js'))
check('⑱ QR 초대 모달 — 📷 QR 찍기 버튼(qrScan 7개 국어) · 2×2 그리드(.v347mbtns repeat(2) · .v347mbtn 동일 폭/높이) · primary 는 링크 복사만 · 스캔→초대 처리 재사용',
      row7(mod('v347-beechat.js'), 'qrScan') is not None and row7(mod('v347-beechat.js'), 'qrNotInvite') is not None
      and "'.v347mbtns{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}'" in mod('v347-beechat.js')
      and 'id=\"v347QrScan\"' in mod('v347-beechat.js') and "class=\"v347mbtn pri\" id=\"v347QrCopy\"" in mod('v347-beechat.js')
      and "class=\"v347mbtn\" id=\"v347QrScan\"" in mod('v347-beechat.js') and "class=\"v347mbtn\" id=\"v347QrShare\"" in mod('v347-beechat.js')
      and "class=\"v347mbtn\" id=\"v347QrClose\"" in mod('v347-beechat.js')
      and 'function scanInviteQr()' in mod('v347-beechat.js') and 'BarcodeDetector' in mod('v347-beechat.js')
      and 'function applyScannedInvite(txt)' in mod('v347-beechat.js') and 'function parseInviteCodeFromText(txt)' in mod('v347-beechat.js'))
check('⑯ 번역기 화면 런처 클릭 = 언제나 BeeChat — openBeechat 은 순환 모드에서 직접 API · 재진입 가드 __v356Busy · startup 650ms',
      'if(isModeCycle()) return openBeechatDirect();' in CH and '__v356Busy' in CH and '}, 650);' in CH and '}, 1800);' not in CH)
check('⑭ 순환 모드에서 BeeChat 화면 위에도 런처 유지 — ch3-messenger 숨김 3곳 제외 · v346 launcherHiddenReason 예외',
      CH3.count('__v357cyc') >= 4 and '__v357cyc' in V346 and "return 'ch3App';" in V346
      and '#ch3Launcher.v357lcm{gap:4px;z-index:99995 !important}' in CH)

# ⑧ 공지 v357 7개 국어 맨 위 + 비한국어 한글 0
nb = None
m = re.search(r"noticeBody:\{ko:'(.*?)', en:'", NOTICES, flags=re.S)
if m:
    nb = m.group(1)
check('⑧ notices.js v357 공지 — 한국어 맨 위 ncard (핫픽스 문구 포함)',
      nb is not None and nb.startswith('<div class="ncard"><b class="nttl">✨ June bee v357 핫픽스</b>')
      and '엣지 탭 3종을 슬림하게(28px)' in nb and '날씨는 여행 비서 맨 위 오른쪽 작은 아이콘' in nb)
ok_notice = True
det_notice = []
for lg in LANGS:
    mm = re.search(r"(?:noticeBody:\{|, )" + lg + r":'(.*?)'(?=, (?:en|ja|zh|th|vi|es):'|\})", NOTICES, flags=re.S)
    if not mm or not mm.group(1).startswith('<div class="ncard"><b class="nttl">✨ June bee v357'):
        ok_notice = False; det_notice.append(lg)
        continue
    card = mm.group(1).split('</div>')[0]
    if lg != 'ko' and HANGUL.search(card):
        ok_notice = False; det_notice.append(lg + ':hangul')
check('⑧ 공지 v357 7개 국어 모두 맨 위 · 비한국어 v357 공지 카드에 한글 0', ok_notice, str(det_notice))

# ======================================================================
print('\n[③ Playwright 390·360 실브라우저 검증]')
# ======================================================================
try:
    from playwright.sync_api import sync_playwright  # noqa: E402
    URL = 'file://' + os.path.join(ROOT, 'index.html')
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
    savePref: () => true, loadAllPrefs: () => '{}', removePref: () => true, pinMessengerShortcut: () => 'ok', savePngToGallery: () => 'ok',
    setFloatingBubbleEnabled: (v) => { (window.__floatCalls = window.__floatCalls || []).push(v); return true; }
  };
  window.AndroidBridge = new Proxy(base, { get(t, p){ if(p in t) return t[p]; if(typeof p === 'string' && p.startsWith('__')) return undefined; return function(){ return ''; }; } });
})();
"""
    EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
    RECT_JS = """(id) => { var e=document.getElementById(id); if(!e) return null; var r=e.getBoundingClientRect(); var c=getComputedStyle(e); if(c.display==='none'||c.visibility==='hidden'||r.width===0) return null; return {l:Math.round(r.left),t:Math.round(r.top),r:Math.round(r.right),b:Math.round(r.bottom),w:Math.round(r.width),h:Math.round(r.height)}; }"""

    def inter(a, b):
        if not a or not b:
            return 0
        return max(0, min(a['r'], b['r']) - max(a['l'], b['l'])) * max(0, min(a['b'], b['b']) - max(a['t'], b['t']))

    with sync_playwright() as p:
        env = dict(os.environ)
        env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
        browser = p.chromium.launch(headless=True, env=env, executable_path=EXE if os.path.exists(EXE) else None)

        def fresh(w=390, lang='ko', theme='dark', geo='TH', qs='', pre_extra=''):
            ctx = browser.new_context(viewport={'width': w, 'height': 800}, timezone_id='Asia/Seoul')
            ctx.route(re.compile(r'^https://june-bee-ai\.junseongwon544\.workers\.dev/'),
                      lambda route: route.fulfill(status=200, content_type='application/json', body='{"ok":true}'))
            pg = ctx.new_page()
            errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
            pg.add_init_script(BRIDGE)
            pre = ("localStorage.setItem('ui_lang_v1','%s');" % lang) + ("localStorage.setItem('theme_v1','%s');" % theme)
            pre += ("localStorage.setItem('jb318_tier','free');"
                    "localStorage.setItem('jb271_tr_manual_done','1'); localStorage.setItem('jb271_asst_manual_done','1');"
                    "localStorage.setItem('jb310_coach_done_v1','1'); localStorage.setItem('jb310_coach_n_v1','3');"
                    "localStorage.setItem('ai_onboard_done_v1','1'); localStorage.setItem('ai_onboard_shown_at', String(Date.now()));"
                    "var __d=new Date(); var __t=__d.getFullYear()+'-'+('0'+(__d.getMonth()+1)).slice(-2)+'-'+('0'+__d.getDate()).slice(-2);"
                    "localStorage.setItem('jb268_notice_sched_v1', JSON.stringify({first:__t, day:__t, n:1, last:Date.now()}));")
            if geo:
                pre += "localStorage.setItem('transit_geo_v1', JSON.stringify({cc:'%s', ts:Date.now()}));" % geo
            pre += pre_extra
            pg.add_init_script("try{ %s }catch(e){}" % pre)
            pg.goto(URL + qs, wait_until='load')
            pg.wait_for_timeout(3200)
            try:
                pg.wait_for_function("() => { var s = document.getElementById('jbSplash'); if(!s) return true; var c = getComputedStyle(s); return s.hidden || c.display === 'none' || Number(c.opacity) < 0.05 || s.hasAttribute('data-gone'); }", timeout=6000)
                pg.wait_for_timeout(300)
            except Exception:  # noqa: BLE001
                pass
            pg.evaluate("() => { ['v265First','aiConnectModal'].forEach(function(id){ var e=document.getElementById(id); if(e) e.hidden=true; }); }")
            return ctx, pg, errs

        # ---------- A. ② 홈 9개 3×3 + 헤더 🌤️ (390 다크 / 360 라이트) ----------
        for w, theme in ((390, 'dark'), (360, 'light')):
            ctx, pg, errs = fresh(w, 'ko', theme, 'TH')
            pg.evaluate("() => { try{ window.jb285 && jb285.modeToggle && jb285.modeToggle(); }catch(e){} }")
            pg.wait_for_timeout(1500)
            pg.evaluate("() => { ['v265First','aiConnectModal'].forEach(function(id){ var e=document.getElementById(id); if(e) e.hidden=true; }); }")
            H = json.loads(pg.evaluate(r"""() => {
              var g = document.getElementById('v214IconGrid');
              var out = [];
              g.querySelectorAll('.v214cell').forEach(function(e){ var r = e.getBoundingClientRect(); var c = getComputedStyle(e); if(c.display==='none' || r.width<=0) return; out.push({id: e.id || e.getAttribute('data-v356-added') || '', l: Math.round(r.left), t: Math.round(r.top)}); });
              out.sort(function(a,b){ return a.t - b.t || a.l - b.l; });
              var rows = {}; out.forEach(function(c){ rows[c.t] = (rows[c.t]||0)+1; });
              var wx = document.getElementById('v357WxBtn'), hub = document.getElementById('v210HubBtn');
              var R = function(e){ if(!e) return null; var r = e.getBoundingClientRect(); return {l:Math.round(r.left), t:Math.round(r.top), r:Math.round(r.right), b:Math.round(r.bottom), w:Math.round(r.width), h:Math.round(r.height)}; };
              var hr = R(hub);
              return JSON.stringify({ cls: g.className, cnt: g.getAttribute('data-v356-count'), cols: g.getAttribute('data-v356-cols'),
                rows: Object.keys(rows).map(function(k){ return rows[k]; }), order: out.map(function(c){ return c.id; }),
                hubVis: !!(hr && hr.w > 0), wx: R(wx), pro: R(document.getElementById('v240AiProLink')), gear: R(document.getElementById('aiSettingsBtn')),
                h3: R(document.getElementById('aiModalTitle')), wxTxt: wx ? wx.textContent : '', wxAria: wx ? wx.getAttribute('aria-label') : '',
                wxInHead: !!(wx && wx.parentNode && wx.parentNode.classList.contains('aihead')),
                overflow: document.documentElement.scrollWidth > window.innerWidth });
            }"""))
            check('PW %d %s ② 홈 기본 9개 3×3 — 🌤️ 홈에서 숨김(hubVis False) · v356grid3 · data-cols=3 · 줄 3/3/3 · 순서 유지' % (w, theme),
                  'v356grid3' in H['cls'] and 'v356grid4' not in H['cls'] and H['cnt'] == '9' and H['cols'] == '3'
                  and H['rows'] == [3, 3, 3] and H['hubVis'] is False and H['overflow'] is False
                  and H['order'][:3] == ['v205PrepFolder', 'v210AirFolder', 'v356TripFolder'], json.dumps(H, ensure_ascii=False)[:220])
            check('PW %d %s ② 헤더 🌤️ 작은 아이콘 — .aihead 안 · Pro 왼쪽 · ⚙️·Pro·제목과 겹침 0 · 30~32px' % (w, theme),
                  H['wxInHead'] is True and H['wxTxt'] == '🌤️' and H['wxAria'] == '🌤️ 오늘 날씨 열기'
                  and H['wx'] and 28 <= H['wx']['w'] <= 34 and H['wx']['r'] <= H['pro']['l']
                  and inter(H['wx'], H['pro']) == 0 and inter(H['wx'], H['gear']) == 0 and inter(H['wx'], H['h3']) == 0, json.dumps(H['wx']))
            pg.screenshot(path=os.path.join(SHOTS, 'v357_%d_%s_assistant_header_weather.png' % (w, theme)))
            pg.click('#v357WxBtn')
            pg.wait_for_timeout(600)
            WX = json.loads(pg.evaluate("() => { var m = document.getElementById('weatherModal'); return JSON.stringify({open: !!(m && !m.hidden) && getComputedStyle(m).display !== 'none'}); }"))
            check('PW %d %s ② 헤더 🌤️ 탭 → 오늘 날씨 모달(#weatherModal) 열림' % (w, theme), WX['open'] is True, WX)
            pg.evaluate("() => { var m=document.getElementById('weatherModal'); if(m) m.hidden=true; }")
            # 날씨 i18n 7개 국어 (wxAria 재사용)
            i18n_ok = pg.evaluate("() => { var T = window.jb347Sheet && window.jb347Sheet.T; if(!T || !T.wxAria) return false; return ['ko','en','ja','zh','th','vi','es'].every(function(l){ return T.wxAria[l] && T.wxAria[l].length > 3; }); }")
            # 영어로 바꾸면 헤더 버튼 라벨도 영어
            en_lab = pg.evaluate("() => { localStorage.setItem('ui_lang_v1','en'); try{ jb357.ensureWxBtn(); }catch(e){} var b=document.getElementById('v357WxBtn'); var s=b?b.getAttribute('aria-label'):''; localStorage.setItem('ui_lang_v1','ko'); try{ jb357.ensureWxBtn(); }catch(e2){} return s; }")
            check('PW %d %s ② 헤더 🌤️ 라벨 7개 국어(wxAria) · 언어 변경 시 영문 라벨' % (w, theme), i18n_ok is True and 'weather' in en_lab.lower(), en_lab)
            check('PW %d %s ② pageerror 0' % (w, theme), len(errs) == 0, str(errs[:2]))
            ctx.close()

        # ---------- B. ④⑤⑥⑦⑮ 번역기 화면 엣지 탭 (390 다크 / 360 라이트) ----------
        for w, theme in ((390, 'dark'), (360, 'light')):
            ctx, pg, errs = fresh(w, 'ko', theme, 'TH')
            T = json.loads(pg.evaluate(r"""() => {
              var R = function(id){ var e=document.getElementById(id); if(!e) return null; var r=e.getBoundingClientRect(); var c=getComputedStyle(e); if(c.display==='none'||r.width===0) return null; return {l:Math.round(r.left),t:Math.round(r.top),r:Math.round(r.right),b:Math.round(r.bottom),w:Math.round(r.width),h:Math.round(r.height)}; };
              var ids = ['v291TrCommTab','swipeHintRight','swipeHintLeft','outBubble','bottomToolsBar','v334TapSrc','v354QuickTransBtn','v338QuickLastBtn'];
              var o = {}; ids.forEach(function(id){ o[id] = R(id); });
              var csL = getComputedStyle(document.getElementById('swipeHintLeft'));
              var csR = getComputedStyle(document.getElementById('swipeHintRight'));
              var csC = getComputedStyle(document.getElementById('v291TrCommTab'));
              var before = getComputedStyle(document.querySelector('#swipeHintLeft .shcircle'), '::before');
              var lab = getComputedStyle(document.querySelector('#swipeHintLeft .shlabel'));
              var ic = getComputedStyle(document.querySelector('#v291TrCommTab .v283commtabIco'));
              return JSON.stringify({ o: o, radL: csL.borderRadius, radR: csR.borderRadius, radC: csC.borderRadius,
                beforeContent: before.content, beforeW: before.width, beforeH: before.height, beforeBg: before.backgroundImage,
                labFs: lab.fontSize, icoFs: ic.fontSize, w: innerWidth, overflow: document.documentElement.scrollWidth > innerWidth });
            }"""))
            o = T['o']
            check('PW %d %s ④ AI 대화 탭 모서리 = 14px 0 0 14px · 비서 = 14px 0 0 14px · 커뮤니티(왼쪽) = 0 14px 14px 0' % (w, theme),
                  T['radL'] == '14px 0px 0px 14px' and T['radR'] == '14px 0px 0px 14px' and T['radC'] == '0px 14px 14px 0px',
                  [T['radL'], T['radR'], T['radC']])
            check('PW %d %s ⑤ AI 대화 탭 아이콘 — ::before content "" · 22×19px · background ai-chat-3d.png' % (w, theme),
                  T['beforeContent'] in ('""', '') and T['beforeW'] == '22px' and T['beforeH'] == '19px' and 'ai-chat-3d.png' in T['beforeBg'], T['beforeBg'])
            check('PW %d %s ⑦ 엣지 탭 3종 폭 28px · 높이 86 · 아이콘 13px · 세로 라벨 8.5px' % (w, theme),
                  o['v291TrCommTab']['w'] == 28 and o['swipeHintRight']['w'] == 28 and o['swipeHintLeft']['w'] == 28
                  and o['v291TrCommTab']['h'] == 86 and o['swipeHintRight']['h'] == 86 and o['swipeHintLeft']['h'] == 86
                  and T['icoFs'] == '13px' and T['labFs'] == '8.5px', [o['swipeHintLeft'], T['icoFs'], T['labFs']])
            check('PW %d %s ⑥⑮ 커뮤니티·비서는 같은 높이 위(300px) · AI 대화는 그 아래(392px) · 서로 겹침 0' % (w, theme),
                  o['v291TrCommTab']['t'] == o['swipeHintRight']['t'] == 257 and o['swipeHintLeft']['t'] == 349
                  and inter(o['swipeHintRight'], o['swipeHintLeft']) == 0 and o['swipeHintRight']['b'] <= o['swipeHintLeft']['t'], [o['swipeHintRight'], o['swipeHintLeft']])
            check('PW %d %s ⑮ 엣지 탭 3개 ↔ 주황 번역 카드(#outBubble) 겹침 0 · 도크·원터치·빠른 번역과도 겹침 0' % (w, theme),
                  inter(o['v291TrCommTab'], o['outBubble']) == 0 and inter(o['swipeHintRight'], o['outBubble']) == 0 and inter(o['swipeHintLeft'], o['outBubble']) == 0
                  and inter(o['swipeHintLeft'], o['bottomToolsBar']) == 0 and inter(o['swipeHintLeft'], o['v334TapSrc']) == 0
                  and inter(o['swipeHintLeft'], o['v354QuickTransBtn']) == 0 and inter(o['swipeHintRight'], o['v338QuickLastBtn']) == 0,
                  {'outBubble': o['outBubble'], 'left': o['swipeHintLeft'], 'right': o['swipeHintRight']})
            check('PW %d %s ⑦ 가로 넘침 0' % (w, theme), T['overflow'] is False, T['w'])
            pg.screenshot(path=os.path.join(SHOTS, 'v357_%d_%s_translator_edge_tabs.png' % (w, theme)))
            # 비서 모드(jbAsstMode) — 왼쪽 커뮤니티·오른쪽 번역기 탭이 그리드와 겹치지 않고 같은 높이
            pg.evaluate("() => { try{ window.jb285.modeToggle(); }catch(e){} }")
            pg.wait_for_timeout(1400)
            A = json.loads(pg.evaluate(r"""() => {
              var R = function(id){ var e=document.getElementById(id); var r=e.getBoundingClientRect(); var c=getComputedStyle(e); if(c.display==='none'||r.width===0) return null; return {l:Math.round(r.left),t:Math.round(r.top),r:Math.round(r.right),b:Math.round(r.bottom),w:Math.round(r.width)}; };
              var tab = document.getElementById('v344AiLeftTab'); var tr = tab.getBoundingClientRect(); var hits = [];
              document.querySelectorAll('#v214IconGrid *').forEach(function(e){ if(e.closest('#v214IconPanels')) return; var r=e.getBoundingClientRect(); if(r.width<=0) return; var x=Math.max(0,Math.min(r.right,tr.right)-Math.max(r.left,tr.left)); var y=Math.max(0,Math.min(r.bottom,tr.bottom)-Math.max(r.top,tr.top)); if(x*y>0) hits.push(e.id||e.className); });
              return JSON.stringify({ left: R('v344AiLeftTab'), right: R('v283CommTab'), hits: hits.slice(0,5) });
            }"""))
            check('PW %d %s 비서 모드 — 왼쪽 커뮤니티·오른쪽 번역기 탭 같은 높이(74%%) · 폭 28 · 홈 그리드와 겹침 0' % (w, theme),
                  A['left'] and A['right'] and A['left']['t'] == A['right']['t'] and A['left']['w'] == 28 and A['right']['w'] == 28 and A['hits'] == [], A)
            check('PW %d %s pageerror 0' % (w, theme), len(errs) == 0, str(errs[:2]))
            ctx.close()

        # ---------- C. ① 라벨 깜빡임 + ③ 여행 일기 3D 아이콘 (390 다크) ----------
        ctx, pg, errs = fresh(390, 'ko', 'dark', 'TH')
        pg.evaluate("() => { try{ window.jb285 && jb285.openCommunityFromTranslator && jb285.openCommunityFromTranslator(); }catch(e){} }")
        pg.wait_for_timeout(1400)
        L1 = json.loads(pg.evaluate(r"""() => {
          try{ window.jb276.paintLabels(); }catch(e){}   /* 원본 paintLabels 를 직접 불러도 같은 틱에 이모지가 지워져야 한다 */
          var ids = ['v276LabBook','v276LabBoard','v276LabQa','v276LabMeet','v276LabBest','v276LabDeals','v276LabFood'];
          var out = {}; ids.forEach(function(id){ var e = document.getElementById(id); out[id] = e ? e.textContent : null; });
          return JSON.stringify(out);
        }"""))
        pg.wait_for_timeout(3300)
        L2 = json.loads(pg.evaluate(r"""() => {
          var ids = ['v276LabBook','v276LabBoard','v276LabQa','v276LabMeet','v276LabBest','v276LabDeals','v276LabFood'];
          var out = {}; ids.forEach(function(id){ var e = document.getElementById(id); out[id] = e ? e.textContent : null; });
          var imgs = Array.from(document.querySelectorAll('#v276IcoBook img, #v265DiaryBtn img')).map(function(i){ var r=i.getBoundingClientRect(); var p=i.parentNode.getBoundingClientRect(); return {src:i.getAttribute('src'), ok:i.complete && i.naturalWidth===256, w:Math.round(r.width), h:Math.round(r.height), pw:Math.round(p.width), ph:Math.round(p.height)}; });
          return JSON.stringify({labels: out, imgs: imgs});
        }"""))
        def has_no_lead(lbls):
            return all(v is not None and EMOJI_LEAD.match(v) is None and ('🗣' not in v and '📙' not in v and '💬' not in v[:1]) for v in lbls.values()) and lbls.get('v276LabBoard') == '자유게시판'
        check('PW 390 ① paintLabels 호출 직후 — 7개 라벨 모두 선행 이모지 0 (자유게시판·현지 Q&A·동행·번개·일기·코스 공유·베스트 여행기·제휴 특가·맛집 후기)',
              has_no_lead(L1) and L1.get('v276LabBook') == '일기·코스 공유' and L1.get('v276LabFood') == '맛집 후기', json.dumps(L1, ensure_ascii=False)[:200])
        check('PW 390 ① 3.3초 지난 뒤(2.5초 틱 두 번)에도 라벨 깨끗 — 이모지 0', has_no_lead(L2['labels']), json.dumps(L2['labels'], ensure_ascii=False)[:200])
        check('PW 390 ③ 여행 일기 아이콘 — diary-3d.png(256px) 로드 · 구슬의 약 64%% 크기 · 홈 그리드 + 커뮤니티 아이콘 양쪽',
              len(L2['imgs']) >= 1 and all(i['src'] == 'diary-3d.png' and i['ok'] for i in L2['imgs'])
              and any(abs(i['w'] / i['pw'] - 0.64) < 0.08 for i in L2['imgs'] if i['pw'] > 0), json.dumps(L2['imgs'], ensure_ascii=False)[:200])
        pg.screenshot(path=os.path.join(SHOTS, 'v357_390_community_labels_3d_diary.png'))
        check('PW 390 커뮤니티: pageerror 0', len(errs) == 0, str(errs[:2]))
        ctx.close()

        # ---------- D. ⑩ 바로가기 둥근 사각형 + ⑬ 바텀시트 골드 카드 (다크) ----------
        ctx, pg, errs = fresh(390, 'ko', 'dark', 'TH')
        D = json.loads(pg.evaluate(r"""() => {
          var items = Array.from(document.querySelectorAll('#bottomToolsBar .v269qico'));
          return JSON.stringify(items.map(function(e){ var c=getComputedStyle(e); var r=e.getBoundingClientRect(); return {rad:c.borderRadius, w:Math.round(r.width), t:Math.round(r.top), l:Math.round(r.left)}; }));
        }"""))
        check('PW 390 ⑩ 번역기 맨 아래 바로가기 5칸 — .v269qico border-radius 13px(둥근 사각형 · 50% 아님) · 52px · 한 줄',
              len(D) == 5 and all(x['rad'] == '13px' and x['w'] == 52 for x in D) and len(set(x['t'] for x in D)) == 1, json.dumps(D)[:200])
        pg.screenshot(path=os.path.join(SHOTS, 'v357_390_dock_rounded_square_dark.png'))
        pg.evaluate("() => { window.jb285.modeToggle(); }")
        pg.wait_for_timeout(1400)
        SHEETS = [('v205PrepFolder', 'openPrep', 'pretrip', 'v238PreTripModal'),
                  ('v210AirFolder', 'openAirport', 'airport', 'airportModal'),
                  ('v210TransitBtn', 'openTransit', 'transit', 'transitModal'),
                  ('v205RestFolder', 'openMenu', 'menu', 'menuFullModal'),
                  ('v265DiaryBtn', 'openDiary', 'diary', 'v265DiaryModal'),
                  ('v210HubBtn', 'openWeather', 'weather', 'weatherModal')]
        sheet_ok = True
        sheet_det = []
        for sid, labelk, modal_key, modal_id in SHEETS:
            pg.evaluate("(id) => { try{ window.jb347Sheet.closeAll(); window.jb347Sheet.open(id); }catch(e){} }", sid)
            pg.wait_for_timeout(500)
            S = json.loads(pg.evaluate(r"""() => {
              var top = document.getElementById('v347SheetTopAct'), grid = document.getElementById('v347SheetGrid');
              var cards = grid ? Array.from(grid.querySelectorAll('.v347qcard[data-v347-item]')) : [];
              var tr = top ? top.getBoundingClientRect() : null, cr = cards[0] ? cards[0].getBoundingClientRect() : null, gr = grid ? grid.getBoundingClientRect() : null;
              var cs = top ? getComputedStyle(top) : null;
              return JSON.stringify({ first: grid && grid.firstChild && grid.firstChild.id, parent: top && top.parentNode && top.parentNode.id, cols: grid && grid.getAttribute('data-cols'),
                tw: tr && Math.round(tr.width), th: tr && Math.round(tr.height), cw: cr && Math.round(cr.width), ch: cr && Math.round(cr.height),
                tTop: tr && Math.round(tr.top), cTop: cr && Math.round(cr.top), tLeft: tr && Math.round(tr.left), cLeft: cr && Math.round(cr.left),
                bg: cs && cs.backgroundImage.slice(0, 40), pos: cs && cs.position, cls: top && top.className, txt: top ? top.textContent : '', n: cards.length,
                overflow: tr && gr ? (tr.right > innerWidth || tr.left < 0) : null });
            }"""))
            ok = (S['first'] == 'v347SheetTopAct' and S['parent'] == 'v347SheetGrid' and S['tw'] == S['cw'] and S['th'] == S['ch']
                  and S['tTop'] == S['cTop'] and 'linear-gradient' in (S['bg'] or '') and 'v357prepCard' in (S['cls'] or '')
                  and S['cols'] in ('2', '3') and S['overflow'] is False)
            if not ok:
                sheet_ok = False
            sheet_det.append((sid, S['cols'], S['n'], S['tw'], S['th'], S['cw'], S['ch'], S['txt'][:24]))
            pg.screenshot(path=os.path.join(SHOTS, 'v357_390_sheet_%s_gold_card_dark.png' % sid))
            # 클릭 → 본 기능 열림 (일기·날씨는 닫힘/딜레이 고려해 900ms)
            pg.click('#v347SheetTopAct')
            pg.wait_for_timeout(900)
            opened = pg.evaluate("(id) => { var m = document.getElementById(id); return !!(m && !m.hidden) && getComputedStyle(m).display !== 'none'; }", modal_id)
            sheet_closed = pg.evaluate("() => { var r=document.getElementById('v347SheetRoot'); return !(r && r.classList.contains('show')); }")
            if not (opened and sheet_closed):
                sheet_ok = False
                sheet_det.append(('click-fail', sid, opened, sheet_closed))
            pg.evaluate("() => { ['v238PreTripModal','airportModal','transitModal','menuFullModal','v265DiaryModal','weatherModal'].forEach(function(id){ var e=document.getElementById(id); if(e) e.hidden=true; }); document.documentElement.classList.remove('jbBgLock','v356diaryopen'); try{ window.jb347Sheet.closeAll(); }catch(e){} }")
            pg.wait_for_timeout(300)
        check('PW 390 ⑬ 6개 시트(레스토랑·출국 준비·공항·대중교통·여행 일기·날씨) — #v347SheetTopAct 가 그리드 첫 칸 · 일반 카드와 같은 폭/높이 · 골드 그라데이션 카드 · 클릭 시 본 기능 그대로 열림',
              sheet_ok, json.dumps(sheet_det, ensure_ascii=False)[:300])
        # 라이트 모드 대표 1개(출국 준비)
        pg.evaluate("() => { document.documentElement.setAttribute('data-theme','light'); window.jb347Sheet.closeAll(); window.jb347Sheet.open('v205PrepFolder'); }")
        pg.wait_for_timeout(600)
        pg.screenshot(path=os.path.join(SHOTS, 'v357_390_sheet_v205PrepFolder_gold_card_light.png'))
        pg.evaluate("() => { try{ window.jb347Sheet.closeAll(); }catch(e){} }")
        check('PW 390 시트·도크: pageerror 0', len(errs) == 0, str(errs[:2]))
        ctx.close()

        # ---------- E. ⑨ BeeChat 단체방 알림 + ⑫ 배지 (view=messenger) ----------
        ctx, pg, errs = fresh(390, 'ko', 'dark', 'TH', qs='?view=messenger')
        pg.wait_for_timeout(1200)
        B1 = json.loads(pg.evaluate("() => JSON.stringify({ view: window.JB_CH3_MESSENGER.getState().view, old: !!document.getElementById('v356GroupLegend'), neu: !!document.getElementById('v357GroupNotice') })"))
        check('PW 390 ⑨ BeeChat 친구 탭(메인) — #v356GroupLegend 없음 · #v357GroupNotice 없음', B1['view'] == 'tabs' and B1['old'] is False and B1['neu'] is False, B1)
        pg.screenshot(path=os.path.join(SHOTS, 'v357_390_beechat_friends_no_legend.png'))
        pg.click('.ch3-tab[data-tab="groups"]')
        pg.wait_for_timeout(700)
        B2 = json.loads(pg.evaluate("() => JSON.stringify({ badge: (document.getElementById('ch3GroupsBadge')||{}).textContent||'', neu: !!document.getElementById('v357GroupNotice') })"))
        check('PW 390 ⑫ 단체방 탭 배지 = "👑 PRO" ((오픈 무료) 없음) · 목록에서는 알림 없음', B2['badge'] == '👑 PRO' and B2['neu'] is False, B2)
        pg.click('.ch3-room[data-rid="rm_bkk"]')
        pg.wait_for_timeout(1000)
        B3 = json.loads(pg.evaluate(r"""() => {
          var d = document.getElementById('v357GroupNotice'); if(!d) return JSON.stringify({none: true});
          var r = d.getBoundingClientRect(); var x = d.querySelector('.v357gnX'); var on = d.querySelector('.v357glOn');
          var main = document.getElementById('ch3Main'); var msgs = document.getElementById('ch3Msgs');
          return JSON.stringify({ kind: d.getAttribute('data-kind'), on: on ? on.textContent : '', txt: d.textContent, top: Math.round(r.top), w: Math.round(r.width),
            xw: x ? Math.round(x.getBoundingClientRect().width) : 0, xr: x ? Math.round(x.getBoundingClientRect().right) : 0,
            parent: d.parentNode.id, beforeMsgs: !!(msgs && d.compareDocumentPosition(msgs) & 4), headBelow: document.querySelector('.ch3-roomhead').getBoundingClientRect().bottom <= r.top });
        }"""))
        check('PW 390 ⑨ 대화방 열면 맨 위(방 머리 아래·메시지 위) 알림 1개 — 종류별 강조(friend) · 닫기 ✕ 24px · 7개 국어 문구',
              B3.get('none') is not True and B3['kind'] == 'friend' and '일반 친구 단체방' in B3['on']
              and '단체방 유지 기간' in B3['txt'] and B3['parent'] == 'ch3Main' and B3['beforeMsgs'] is True and B3['headBelow'] is True and B3['xw'] == 24, B3)
        pg.screenshot(path=os.path.join(SHOTS, 'v357_390_beechat_room_group_notice.png'))
        K = json.loads(pg.evaluate("() => { var st = window.JB_CH3_MESSENGER.getState(); st.room.kind = 'flash'; try{ window.jb356Ch3.ensureGroupLegend(); }catch(e){} var d=document.getElementById('v357GroupNotice'); var on=d?d.querySelector('.v357glOn'):null; return JSON.stringify({kind: d?d.getAttribute('data-kind'):'', on: on?on.textContent:''}); }"))
        check('PW 390 ⑨ 방 종류(번개방)에 맞는 문구 강조 — ⚡ 번개방 24시간', K['kind'] == 'flash' and '번개방' in K['on'], K)
        pg.click('#v357GroupNotice .v357gnX')
        pg.wait_for_timeout(400)
        B4 = json.loads(pg.evaluate("() => JSON.stringify({ gone: !document.getElementById('v357GroupNotice'), ls: localStorage.getItem('jb357_groupNoticeClosed_v1') })"))
        check('PW 390 ⑨ ✕ 닫기 → 알림 사라짐 · localStorage jb357_groupNoticeClosed_v1 = 1', B4['gone'] is True and B4['ls'] == '1', B4)
        pg.click('.ch3-roomhead [data-act="roomBack"]')
        pg.wait_for_timeout(600)
        pg.click('.ch3-room[data-rid="rm_bkk"]')
        pg.wait_for_timeout(1000)
        B5 = json.loads(pg.evaluate("() => JSON.stringify({ again: !!document.getElementById('v357GroupNotice'), view: window.JB_CH3_MESSENGER.getState().view })"))
        check('PW 390 ⑨ 방을 나갔다 다시 들어와도 닫은 뒤엔 안 뜬다', B5['view'] == 'room' and B5['again'] is False, B5)
        check('PW 390 BeeChat: pageerror 0', len(errs) == 0, str(errs[:2]))
        ctx.close()

        # ---------- F. ⑪ 플로팅 기본 꺼짐 · 자동 안내 0 · 클릭 시에만 권한 안내 ----------
        ctx, pg, errs = fresh(390, 'ko', 'dark', 'TH', pre_extra="")
        pg.evaluate(r"""() => { window.AndroidNative = { ok:true, isFloatingBubbleEnabled: () => true, hasFloatingBubblePermission: () => false,
          setFloatingBubbleEnabled: (v) => { (window.__floatCalls = window.__floatCalls || []).push(v); return true; }, hasFloatingBubbleRunning: () => false }; try{ window.v178FloatPaint(); }catch(e){} }""")
        pg.wait_for_timeout(300)
        F0 = json.loads(pg.evaluate("""() => { var b=document.getElementById('v178FloatBtn'); var t=document.getElementById('toast'); return JSON.stringify({ cls: b?b.className:'', ap: b?b.getAttribute('aria-pressed'):'', toastOn: t?t.classList.contains('on'):false, toastTxt: t?t.textContent:'' }); }"""))
        check('PW 390 ⑪ 초기 — 플로팅 관련 자동 안내 토스트 0 · (pref true 라도 권한 없으면) #v178FloatBtn .on 없음/aria-pressed=false',
              F0['toastOn'] is False and ('on' not in F0['cls'].split()) and F0['ap'] == 'false', F0)
        pg.evaluate("() => { try{ window.jb178.floatPaint(); }catch(e){} }")
        pg.wait_for_timeout(200)
        F1 = json.loads(pg.evaluate("""() => { var b=document.getElementById('v178FloatBtn'); return JSON.stringify({ cls: b?b.className:'', ap: b?b.getAttribute('aria-pressed'):'' }); }"""))
        check('PW 390 ⑪ 권한 없는 상태에서 다시 칠해도 눌림(.on) 0 · aria-pressed=false', ('on' not in F1['cls'].split()) and F1['ap'] == 'false', F1)
        pg.evaluate("() => { window.__floatCalls = []; var b=document.getElementById('v178FloatBtn'); if(b) b.click(); }")
        pg.wait_for_timeout(500)
        F2 = json.loads(pg.evaluate("""() => { var b=document.getElementById('v178FloatBtn'); var t=document.getElementById('toast'); return JSON.stringify({ cls: b?b.className:'', ap: b?b.getAttribute('aria-pressed'):'', toastOn: t?t.classList.contains('on'):false, toastTxt: t?t.textContent:'', calls: window.__floatCalls||[] }); }"""))
        check('PW 390 ⑪ #v178FloatBtn 클릭 시에만 — 권한 설정 호출(true) + 권한 안내 토스트 · 버튼은 여전히 눌림 아님(꺼짐 모양)',
              F2['calls'] == [True] and F2['toastOn'] is True and '권한' in F2['toastTxt'] and ('on' not in F2['cls'].split()) and F2['ap'] == 'false', F2)
        pg.screenshot(path=os.path.join(SHOTS, 'v357_390_floating_off_tap_permission.png'))
        check('PW 390 ⑪ pageerror 0', len(errs) == 0, str(errs[:2]))
        ctx.close()

        # ---------- G. ⑭ 화면 모드 2개 · 작은 아이콘 순환 ----------
        def load_mode(mode):
            return fresh(390, 'ko', 'dark', 'TH', pre_extra="localStorage.setItem('jb356_screenmode_v1','%s'); localStorage.setItem('jb355_deals_pop_v1', String(Date.now()));" % mode)

        MJS = """() => { var c=document.getElementById('v276CommModal'); var a=document.getElementById('ch3App'); var l=document.getElementById('ch3Launcher'); var r=l?l.getBoundingClientRect():null;
          return JSON.stringify({ comm: !!(c && !c.hidden), ch3: !!(a && !a.hidden), hidden: l?l.hidden:null, txt: l?(l.textContent||'').replace(/\\s+/g,' ').trim():'', mode: l?l.getAttribute('data-v356-mode'):'', w: r?Math.round(r.width):0, h: r?Math.round(r.height):0, sm: localStorage.getItem('jb356_screenmode_v1') }); }"""
        ctx, pg, errs = load_mode('beechat')
        pg.wait_for_timeout(1800)
        MB0 = json.loads(pg.evaluate(MJS))
        pg.screenshot(path=os.path.join(SHOTS, 'v357_390_mode_beechat_start.png'))
        check('PW 390 ⑭ BeeChat 모드 — 앱을 열면 BeeChat 큰 화면(ch3 True · comm False) · 작은 아이콘 🌏 여행자 커뮤니티 보임',
              MB0['ch3'] is True and MB0['comm'] is False and MB0['hidden'] is False and '여행자 커뮤니티' in MB0['txt'] and '🌏' in MB0['txt'], MB0)
        pg.click('#ch3Launcher')
        pg.wait_for_timeout(1000)
        MB1 = json.loads(pg.evaluate(MJS))
        check('PW 390 ⑭ BeeChat 모드 — 🌏 작은 아이콘 클릭 → 여행자 커뮤니티 열림(comm True · ch3 False) · 아이콘 💬 BeeChat 으로 바뀜',
              MB1['comm'] is True and MB1['ch3'] is False and 'BeeChat' in MB1['txt'] and '💬' in MB1['txt'] and MB1['mode'] != MB0['mode'], MB1)
        pg.screenshot(path=os.path.join(SHOTS, 'v357_390_mode_beechat_to_community.png'))
        pg.click('#ch3Launcher')
        pg.wait_for_timeout(1000)
        MB2 = json.loads(pg.evaluate(MJS))
        check('PW 390 ⑭ BeeChat 모드 — 💬 다시 클릭 → BeeChat으로 순환 복귀 · 아이콘 🌏 로 복귀',
              MB2['ch3'] is True and MB2['comm'] is False and '여행자 커뮤니티' in MB2['txt'] and MB2['mode'] == MB0['mode'], MB2)
        check('PW 390 ⑭ BeeChat 모드 순환: pageerror 0', len(errs) == 0, str(errs[:2]))
        ctx.close()

        ctx, pg, errs = load_mode('community')
        pg.wait_for_timeout(1800)
        MC0 = json.loads(pg.evaluate(MJS))
        pg.screenshot(path=os.path.join(SHOTS, 'v357_390_mode_community_start.png'))
        check('PW 390 ⑭ 커뮤니티 모드 — 앱을 열면 여행자 커뮤니티 큰 화면(comm True · ch3 False) · 작은 아이콘 💬 BeeChat',
              MC0['comm'] is True and MC0['ch3'] is False and MC0['hidden'] is False and 'BeeChat' in MC0['txt'] and '💬' in MC0['txt'], MC0)
        pg.click('#ch3Launcher')
        pg.wait_for_timeout(1000)
        MC1 = json.loads(pg.evaluate(MJS))
        check('PW 390 ⑭ 커뮤니티 모드 — 💬 클릭 → BeeChat 열림(ch3 True · comm False) · 아이콘 🌏 여행자 커뮤니티로 바뀜',
              MC1['ch3'] is True and MC1['comm'] is False and '여행자 커뮤니티' in MC1['txt'] and MC1['mode'] != MC0['mode'], MC1)
        pg.click('#ch3Launcher')
        pg.wait_for_timeout(1000)
        MC2 = json.loads(pg.evaluate(MJS))
        check('PW 390 ⑭ 커뮤니티 모드 — 🌏 다시 클릭 → 커뮤니티로 순환 복귀 · 아이콘 💬 로 복귀',
              MC2['comm'] is True and MC2['ch3'] is False and 'BeeChat' in MC2['txt'] and MC2['mode'] == MC0['mode'], MC2)
        check('PW 390 ⑭ 커뮤니티 모드 순환: pageerror 0', len(errs) == 0, str(errs[:2]))
        ctx.close()

        # 설정의 화면 모드 버튼 2개
        ctx, pg, errs = fresh(390, 'ko', 'dark', 'TH')
        pg.evaluate("() => { try{ window.jb285 && jb285.openCommunityFromTranslator && jb285.openCommunityFromTranslator(); }catch(e){} }")
        pg.wait_for_timeout(1300)
        pg.evaluate("() => { var s=document.getElementById('v276CommSetBtn'); if(s) s.click(); }")
        pg.wait_for_timeout(900)
        MS = json.loads(pg.evaluate(r"""() => {
          var w = document.querySelector('#v310CommSet .v310csMode');
          var btns = w ? Array.from(w.querySelectorAll('button')) : [];
          return JSON.stringify({ n: btns.length, ids: btns.map(function(b){ return b.id; }), txts: btns.map(function(b){ return b.textContent; }),
            on: btns.filter(function(b){ return b.classList.contains('on'); }).map(function(b){ return b.id; }),
            cols: w ? getComputedStyle(w).gridTemplateColumns.split(' ').length : 0,
            hasTrAs: !!(document.getElementById('v310ModeTr') || document.getElementById('v310ModeAs')) });
        }"""))
        check('PW 390 ⑭ 커뮤니티 설정 화면 모드 — 버튼 2개뿐(💬 BeeChat 모드 | 🌏 커뮤니티 모드) · 2열 · 번역기/비서 모드 버튼 없음',
              MS['n'] == 2 and MS['ids'] == ['v310ModeCh', 'v310ModeCm'] and MS['txts'] == ['💬 BeeChat 모드', '🌏 커뮤니티 모드']
              and MS['cols'] == 2 and MS['hasTrAs'] is False, MS)
        pg.screenshot(path=os.path.join(SHOTS, 'v357_390_community_settings_2_modes.png'))
        pg.evaluate("() => { var b=document.getElementById('v310ModeCm'); if(b) b.click(); }")
        pg.wait_for_timeout(600)
        MS2 = json.loads(pg.evaluate("() => JSON.stringify({ sm: localStorage.getItem('jb356_screenmode_v1'), on: Array.from(document.querySelectorAll('#v310CommSet .v310csMode button.on')).map(function(b){ return b.id; }) })"))
        check('PW 390 ⑭ 🌏 커뮤니티 모드 선택 → LS community · .on 정확히 1개(v310ModeCm)', MS2['sm'] == 'community' and MS2['on'] == ['v310ModeCm'], MS2)
        pg.evaluate("() => { var b=document.getElementById('v310ModeCh'); if(b) b.click(); }")
        pg.wait_for_timeout(1200)
        MS3 = json.loads(pg.evaluate("() => JSON.stringify({ sm: localStorage.getItem('jb356_screenmode_v1'), on: Array.from(document.querySelectorAll('#v310CommSet .v310csMode button.on')).map(function(b){ return b.id; }), ch3: !document.getElementById('ch3App').hidden })"))
        check('PW 390 ⑭ 💬 BeeChat 모드 선택 → LS beechat · .on 정확히 1개(v310ModeCh) · BeeChat 열림', MS3['sm'] == 'beechat' and MS3['on'] == ['v310ModeCh'] and MS3['ch3'] is True, MS3)
        check('PW 390 모드 설정: pageerror 0', len(errs) == 0, str(errs[:2]))
        ctx.close()

        # ---------- H. ⑯ 번역기 화면에서 #ch3Launcher = 언제나 BeeChat ----------
        ctx, pg, errs = fresh(390, 'ko', 'dark', 'TH')
        LJS = "() => { var a=document.getElementById('ch3App'); var c=document.getElementById('v276CommModal'); return JSON.stringify({ ch3: !!(a && !a.hidden), comm: !!(c && !c.hidden) }); }"
        L0 = json.loads(pg.evaluate(LJS))
        pg.click('#ch3Launcher')
        pg.wait_for_timeout(900)
        L1 = json.loads(pg.evaluate(LJS))
        check('PW 390 ⑯ (a) 번역기 화면(normal) → #ch3Launcher 클릭 → BeeChat(#ch3App) 열림 · 커뮤니티 아님',
              L0['ch3'] is False and L0['comm'] is False and L1['ch3'] is True and L1['comm'] is False, L1)
        pg.evaluate("() => { var b=document.querySelector('#ch3App .ch3-header [data-act=\"close\"]'); if(b) b.click(); }")
        pg.wait_for_timeout(900)
        L2 = json.loads(pg.evaluate(LJS))
        pg.click('#ch3Launcher')
        pg.wait_for_timeout(900)
        L3 = json.loads(pg.evaluate(LJS))
        check('PW 390 ⑯ (b) BeeChat 닫기 → 번역기 → #ch3Launcher 다시 클릭 → 다시 BeeChat (가로채기 재귀 없음)',
              L2['ch3'] is False and L3['ch3'] is True and L3['comm'] is False, [L2, L3])
        ctx.close()

        ctx, pg, errs = load_mode('beechat')
        pg.wait_for_timeout(1400)
        LB0 = json.loads(pg.evaluate(LJS))
        pg.evaluate("() => { var b=document.querySelector('#ch3App .ch3-header [data-act=\"close\"]'); if(b) b.click(); }")
        pg.wait_for_timeout(900)
        LB1 = json.loads(pg.evaluate(LJS))
        pg.click('#ch3Launcher')
        pg.wait_for_timeout(900)
        LB2 = json.loads(pg.evaluate(LJS))
        check('PW 390 ⑯ BeeChat 모드에서도 — BeeChat 닫아 번역기 화면으로 온 뒤 #ch3Launcher 클릭 → 커뮤니티가 아니라 BeeChat 다시 열림',
              LB0['ch3'] is True and LB1['ch3'] is False and LB1['comm'] is False and LB2['ch3'] is True and LB2['comm'] is False, [LB0, LB1, LB2])
        check('PW 390 ⑯ pageerror 0', len(errs) == 0, str(errs[:2]))
        ctx.close()

        # ---------- I. ⑰⑱ BeeChat QR 초대 — 실제 QR 그림 · 2×2 버튼 · 📷 QR 찍기 ----------
        ctx, pg, errs = fresh(390, 'ko', 'dark', 'TH', qs='?view=messenger')
        pg.wait_for_timeout(800)
        pg.evaluate("() => { try{ window.jb347Ch3.openQrInvite(); }catch(e){} }")
        pg.wait_for_timeout(600)
        Q = json.loads(pg.evaluate(r"""() => {
          var cv = document.getElementById('v347QrCv'); var mk = !!(window.jb341 && typeof window.jb341.makeMatrix === 'function');
          var dark = 0, url = '';
          if(cv){ var d = cv.getContext('2d').getImageData(0, 0, cv.width, cv.height).data; for(var i = 0; i < d.length; i += 4){ if(d[i] < 80 && d[i+1] < 80 && d[i+2] < 80) dark++; } url = cv.toDataURL('image/png'); }
          var btns = Array.from(document.querySelectorAll('#v347ModalBtns button')).map(function(b){ var r = b.getBoundingClientRect(); return { id: b.id, txt: b.textContent, cls: b.className, x: Math.round(r.left), y: Math.round(r.top), w: Math.round(r.width), h: Math.round(r.height), clip: b.scrollWidth > b.clientWidth + 1 }; });
          return JSON.stringify({ mk: mk, dark: dark, url: url, btns: btns, link: (document.getElementById('v347QrLink')||{}).textContent || '', code: window.jb347Ch3.inviteCode(), open: !document.getElementById('v347Modal').hidden });
        }"""))
        check('PW 390 ⑰ ▦ QR 개인 초대 — jb341.makeMatrix 복구 · canvas 에 QR 모듈이 실제로 그려짐(어두운 픽셀 1000+) · 글자 폴백 아님',
              Q['mk'] is True and Q['dark'] > 1000 and Q['open'] is True and Q['link'] == 'https://june-bee.pages.dev/?invite=' + Q['code'], Q['dark'])
        dec = ''
        try:
            import base64
            import cv2  # noqa: F401
            import numpy as np
            png = os.path.join(SHOTS, '_v357_qr_canvas.png')
            open(png, 'wb').write(base64.b64decode(Q['url'].split(',')[1]))
            dec, _pts, _ = cv2.QRCodeDetector().detectAndDecode(cv2.imread(png))
            os.remove(png)
        except Exception as exc:  # noqa: BLE001
            dec = 'nodecode:' + str(exc)[:40]
        check('PW 390 ⑰ 그린 QR 을 디코드하면 내 초대 링크(?invite=코드)로 읽힘', dec == Q['link'], dec)
        B = Q['btns']
        grid_ok = (len(B) == 4 and [b['id'] for b in B] == ['v347QrCopy', 'v347QrScan', 'v347QrShare', 'v347QrClose']
                   and [b['txt'] for b in B] == ['📋 링크 복사', '📷 QR 찍기', '📤 공유하기', '닫기']
                   and 'pri' in B[0]['cls'].split() and all('pri' not in b['cls'].split() for b in B[1:])
                   and B[0]['x'] == B[2]['x'] and B[1]['x'] == B[3]['x'] and B[0]['x'] < B[1]['x']
                   and B[0]['y'] == B[1]['y'] and B[2]['y'] == B[3]['y'] and B[0]['y'] < B[2]['y']
                   and len(set(b['w'] for b in B)) == 1 and len(set(b['h'] for b in B)) == 1 and B[0]['h'] >= 40
                   and all(not b['clip'] for b in B) and B[3]['h'] == B[0]['h'])
        check('PW 390 ⑱ 버튼 줄 = 같은 폭·같은 높이 2×2 그리드 (📋 링크 복사[골드 primary] · 📷 QR 찍기 · 📤 공유하기 · 닫기) · 글자 넘침 0',
              grid_ok, json.dumps(B, ensure_ascii=False)[:260])
        pg.screenshot(path=os.path.join(SHOTS, 'v357_390_beechat_qr_invite_modal_dark.png'))
        pg.set_viewport_size({'width': 360, 'height': 780})
        pg.wait_for_timeout(500)
        B6 = json.loads(pg.evaluate("() => JSON.stringify(Array.from(document.querySelectorAll('#v347ModalBtns button')).map(function(b){ var r=b.getBoundingClientRect(); return {w:Math.round(r.width), h:Math.round(r.height), x:Math.round(r.left), y:Math.round(r.top), clip: b.scrollWidth > b.clientWidth + 1}; }))"))
        check('PW 360 ⑱ 좁은 화면에서도 2열 유지 · 같은 폭/높이 · 글자 넘침 0',
              len(B6) == 4 and len(set(b['w'] for b in B6)) == 1 and len(set(b['h'] for b in B6)) == 1
              and B6[0]['y'] == B6[1]['y'] and B6[2]['y'] == B6[3]['y'] and B6[0]['x'] < B6[1]['x'] and all(not b['clip'] for b in B6), B6)
        pg.screenshot(path=os.path.join(SHOTS, 'v357_360_beechat_qr_invite_modal_dark.png'))
        pg.set_viewport_size({'width': 390, 'height': 800})
        pg.wait_for_timeout(300)
        # 초대 코드 파싱 · 다른 QR 안내 · 웹 QR 찍기 안내
        P1 = pg.evaluate("() => [jb347Ch3.parseInviteCodeFromText('https://june-bee.pages.dev/?invite=AN68YN'), jb347Ch3.parseInviteCodeFromText('https://june-bee.pages.dev/r/AB12CD'), jb347Ch3.parseInviteCodeFromText('https://example.com/hello'), jb347Ch3.parseInviteCodeFromText('junk')].join('|')")
        check('PW 390 ⑱ 초대 코드 파싱 — ?invite=AN68YN → AN68YN · /r/AB12CD → AB12CD · 남의 QR/쓰레기 → 빈 값', P1 == 'AN68YN|AB12CD||', P1)
        pg.evaluate("() => { try{ jb347Ch3.applyScannedInvite('https://example.com/hello'); }catch(e){} }")
        pg.wait_for_timeout(300)
        T1 = pg.evaluate("() => { var t=document.getElementById('ch3Toast'); var g=document.getElementById('toast'); var txt = (t && t.classList.contains('show')) ? t.textContent : ((g && g.classList.contains('on')) ? g.textContent : ''); return txt; }")
        check('PW 390 ⑱ June bee 초대 QR이 아니면 → "June bee 초대 QR이 아니에요" 안내', 'June bee 초대 QR이 아니에요' in (T1 or ''), T1)
        pg.evaluate("() => { try{ jb347Ch3.openQrInvite(); }catch(e){} }")
        pg.wait_for_timeout(400)
        SC = pg.evaluate("() => { var r = jb347Ch3.scanInviteQr(); var t=document.getElementById('ch3Toast'); var g=document.getElementById('toast'); var txt = (t && t.classList.contains('show')) ? t.textContent : ((g && g.classList.contains('on')) ? g.textContent : ''); return JSON.stringify({ ret: r, txt: txt, overlay: !!document.getElementById('v357QrScan') }); }")
        SC = json.loads(SC)
        check('PW 390 ⑱ 웹(Android·BarcodeDetector 없음)에서 📷 QR 찍기 → 카메라 있는 앱·브라우저 안내 토스트', '카메라' in SC['txt'], SC)
        # 스캔 성공 흐름: 초대 링크를 찍은 것과 같은 값 전달 → 초대 배너 + 친구 연결하기
        pg.evaluate("() => { try{ jb347Ch3.applyScannedInvite('https://june-bee.pages.dev/?invite=AN68YN'); }catch(e){} }")
        pg.wait_for_timeout(1200)
        ok_scan = pg.evaluate(r"""() => { var bn = document.getElementById('v347InviteBanner'); var btn = document.getElementById('v347InviteJoin'); return JSON.stringify({ modalClosed: document.getElementById('v347Modal').hidden, pending: localStorage.getItem('jb347_pending_invite'), banner: !!bn, txt: bn ? bn.textContent : '', join: btn ? btn.textContent : '' }); }""")
        ok_scan = json.loads(ok_scan)
        check('PW 390 ⑱ 초대 QR 값 인식 → 기존 초대 처리 — 모달 닫힘 · 대기 코드 AN68YN · "🎉 초대장을 받았어요" 배너 + 친구 연결하기',
              ok_scan['modalClosed'] is True and ok_scan['pending'] == 'AN68YN' and ok_scan['banner'] is True
              and 'AN68YN' in ok_scan['txt'] and ok_scan['join'] == '친구 연결하기', ok_scan)
        pg.screenshot(path=os.path.join(SHOTS, 'v357_390_beechat_qr_scan_invite_banner.png'))
        pg.click('#v347InviteJoin')
        pg.wait_for_timeout(400)
        ok_join = pg.evaluate("() => JSON.stringify({ claimed: localStorage.getItem('jb347_invite_claimed_v1'), banner: !!document.getElementById('v347InviteBanner') })")
        ok_join = json.loads(ok_join)
        check('PW 390 ⑱ 친구 연결하기 누르면 초대 처리 완료(청구 코드 저장 · 배너 제거)', ok_join['claimed'] == 'AN68YN' and ok_join['banner'] is False, ok_join)
        # 번역기 헤더 QR(v341) 도 makeMatrix 복구 후 정상 그림
        q341 = pg.evaluate("() => { try{ jb341.openQr(); var cv=document.getElementById('v341QrCanvas'); var m=jb341.makeMatrix('https://june-bee.pages.dev/?invite=AN68YN','M'); var ones=0; if(m){ for(var r=0;r<m.n;r++){ for(var c=0;c<m.n;c++){ if(m.rows[r].charAt(c)==='1') ones++; } } } return JSON.stringify({ ok: !!(cv && cv.width>0), n: m?m.n:0, ones: ones }); }catch(e){ return JSON.stringify({ err: String(e) }); } }")
        q341 = json.loads(q341)
        check('PW 390 ⑰ 번역기 헤더 QR(v341QrCanvas 열림 · 공용 makeMatrix 29×29 모듈 생성)도 같은 생성기 정상 동작', q341.get('ok') is True and q341.get('n') == 29 and q341.get('ones', 0) > 200, q341)
        check('PW 390 ⑰⑱ BeeChat QR: pageerror 0', len(errs) == 0, str(errs[:2]))
        ctx.close()

        browser.close()
except ImportError as exc:  # noqa: BLE001
    print('  (Playwright 없음 — 실브라우저 검증 생략: %s)' % exc)

print('\n=== v357 checks: %d개 · PASS %d · FAIL %d ===' % (checks[0], checks[0] - len(fails), len(fails)))
if fails:
    print('FAIL 목록: ' + ', '.join(fails))
print('SHOTS: ' + SHOTS)
sys.exit(1 if fails else 0)
