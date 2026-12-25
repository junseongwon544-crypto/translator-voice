# -*- coding: utf-8 -*-
"""v194 검사 — 상하단 여백 · 플로팅 권한 · 막차 도착지(AI·지도) · QR 자동 크롭 · 숙소 사진 바둑판

준 요청(2026-12-18, 갤럭시 3버튼 내비게이션 스크린샷 · 화면 녹화 · 대화)
  ① 위·아래 여백 — 상태바·3버튼 내비게이션 바에 고정 창(#stayModal·#lastTrainModal)의 닫기 단추가 깔리던 것
     → WebView 를 바탕 틀(rootFrame)에 담고, 여백은 틀에 준다 (WebView 자체가 안전한 영역 안으로 줄어든다)
  ② 처음 앱을 설치하면 '다른 앱 위에 표시' 권한을 한 번만 물어본다 (허용하러 가기 / 나중에)
  ③ 숙소 막차 — 무료 지도(Nominatim)가 숙소를 못 찾으면 AI(Gemini)가 주소·좌표를 추정 · ✏️ 도착지 변경 · 🗺️ 구글 지도로 보기
  ④ 전자입국신고 QR — 저장한 서류(사진·PDF)에서 QR 을 찾아 정사각형으로 잘라 한 장 더 저장 (ML Kit Barcode Scanning)
  ⑤ 오늘의 숙소 — 저장된 숙소를 3~4칸 사진 타일로 (오늘의 숙소는 파란 테두리 · 이름은 한 줄 … )
     타일을 짧게 누르면 주소 복사·택시·지도·막차·사진 바꾸기, 꾹 누르면 오늘의 숙소로

  python3 tests/v194_insets_overlay_lasttrain_qr.py [index.html 경로]
  ※ v195 에서 ⑥ 의 '듣는 동안 음량 0' 은 없앴다 (음량 무변경) — 그 자리는 v195 검사가 이어받는다.
"""
import json
import os
import re
import sys

import esprima
import quickjs

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
DEFAULT = os.path.join(ROOT, 'index.html')
path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT
html = open(path, encoding='utf-8').read()
try:
    import v290_testlib as _v290tl
    html = _v290tl.inline_modules(html)
except Exception:
    pass
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets', 'index.html')
GRADLE = os.path.join(ROOT, 'android', 'app', 'build.gradle.kts')
GRADLE_TXT = open(GRADLE, encoding='utf-8').read() if os.path.exists(GRADLE) else ''
KT = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice', 'MainActivity.kt')
KT_TXT = open(KT, encoding='utf-8').read() if os.path.exists(KT) else ''
STRINGS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'res', 'values', 'strings.xml')
STR_TXT = open(STRINGS, encoding='utf-8').read() if os.path.exists(STRINGS) else ''

fails = []
checks = [0]

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-56s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-56s %s' % (name, detail))


def func_src(src, name):
    """function 이름(...){ ... } 를 중괄호 짝으로 잘라 온다"""
    return _brace_src(src, 'function ' + name + '(', name)


def fun_src(src, name):
    """Kotlin 의 fun 이름(...){ ... } 를 중괄호 짝으로 잘라 온다"""
    return _brace_src(src, 'fun ' + name + '(', name)


def _brace_src(src, needle, name):
    i = src.find(needle)
    if i < 0:
        return ''
    j = src.find('{', i)
    depth, k, in_str = 0, j, None
    while k < len(src):
        c = src[k]
        if in_str:
            if c == '\\':
                k += 2
                continue
            if c == in_str:
                in_str = None
        elif c in '\'"`':
            in_str = c
        elif c == '{':
            depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0:
                return src[i:k + 1]
        k += 1
    return ''


def block(a, b, src=None, start=0):
    src = html if src is None else src
    i = src.find(a, start)
    if i < 0:
        return ''
    j = src.find(b, i)
    return src[i:] if j < 0 else src[i:j + len(b)]


LT_MK = block('<div id="lastTrainModal"', '<!-- ==== /v168 🚇 숙소 막차 ==== -->')
STAY_MK = block('<div id="stayModal"', '<!-- ==== /v174 🏨 숙소 · 항공권 ==== -->')
CSS194 = block('/* ==== v194 css', '/* ==== /v194 css ==== */')

print('v194 검사 —', path)

# ======================================================================
# ① 위·아래 여백 — 여백은 바탕 틀(rootFrame)에, WebView 는 그 안쪽으로
# ======================================================================
print('\n[① 상태바 · 3버튼 내비게이션 바 여백]')
check('kotlin: rootFrame 선언', 'private lateinit var rootFrame: FrameLayout' in KT_TXT)
check('kotlin: WebView 를 rootFrame 에 담는다', 'rootFrame.addView(' in KT_TXT and 'webView,\n            FrameLayout.LayoutParams(' in KT_TXT)
check('kotlin: 화면 전체 = rootFrame', re.search(r'setContentView\(\s*rootFrame,', KT_TXT) is not None)
check('kotlin: 틀은 여백만큼 잘라 그린다 (clipToPadding)', 'rootFrame.clipToPadding = true' in KT_TXT)

INS = fun_src(KT_TXT, 'applyEdgeToEdgeInsets')
check('kotlin: applyEdgeToEdgeInsets — 틀에 리스너', 'rootFrame.isInitialized' in INS and 'host.setOnApplyWindowInsetsListener' in INS)
check('kotlin: 여백은 webView 가 아니라 틀에 준다', 'v.setPadding(left, top, right, bottom)' in INS
      and 'webView.setPadding' not in INS)
check('kotlin: API 30+ systemBars + displayCutout', 'WindowInsets.Type.systemBars() or WindowInsets.Type.displayCutout()' in INS)
check('kotlin: 키보드(ime) 도 바닥에 넣는다', 'WindowInsets.Type.ime()' in INS and 'ime.bottom > bars.bottom' in INS)
check('kotlin: API 30 미만도 systemWindowInset 으로', all(x in INS for x in
      ['systemWindowInsetLeft', 'systemWindowInsetTop', 'systemWindowInsetRight', 'systemWindowInsetBottom']))
check('kotlin: 음수 여백은 0 으로', 'if (left < 0) left = 0' in INS)
check('kotlin: 예전 webView padding 방식은 남기지 않았다', INS.find('setPadding(left, top, right, bottom)') > INS.find('host.setOnApplyWindowInsetsListener'))


# ======================================================================
# ② 처음 한 번 '다른 앱 위에 표시' 권한
# ======================================================================
print('\n[② 첫 실행 — 다른 앱 위에 표시 권한]')
ASK = fun_src(KT_TXT, 'maybeAskOverlayPermission')
check('kotlin: 권한 안내 함수', ASK != '')
check('kotlin: 한 번만 (overlay_prompted_v194)', 'KEY_OVERLAY_PROMPTED = "overlay_prompted_v194"' in KT_TXT
      and 'KEY_OVERLAY_PROMPTED' in ASK)
check('kotlin: 이미 허용됐으면 묻지 않는다', 'FloatingBubbleService.canDraw(this)' in ASK)
check('kotlin: 허용 여부를 먼저 적어 두고 묻는다', ASK.find('putBoolean(KEY_OVERLAY_PROMPTED, true)') < ASK.find('AlertDialog.Builder(this)'))
check('kotlin: 앱 안 대화상자 (AlertDialog)', 'AlertDialog.Builder(this)' in ASK)
check('kotlin: 허용하러 가기 → 설정 화면', 'R.string.overlay_go' in ASK and 'openOverlayPermissionSettings()' in ASK)
check('kotlin: 나중에 버튼', 'R.string.overlay_later' in ASK)
SET = fun_src(KT_TXT, 'openOverlayPermissionSettings')
check('kotlin: ACTION_MANAGE_OVERLAY_PERMISSION (package:)', 'Settings.ACTION_MANAGE_OVERLAY_PERMISSION' in SET
      and 'package:$packageName' in SET)
check('kotlin: v357 첫 화면 자동 권한 안내 제거 — maybeAskOverlayPermission 정의만 남고 자동 호출 0', 'maybeAskOverlayPermission()' in KT_TXT
      and KT_TXT.count('maybeAskOverlayPermission()') == 1)
check('문구: 제목·안내·버튼 (strings.xml)', all(('<string name="%s">' % k) in STR_TXT for k in
      ['overlay_title', 'overlay_msg', 'overlay_go', 'overlay_later']))
check('문구: 다른 앱 위에 표시', '다른 앱 위에 표시' in STR_TXT)


# ======================================================================
# ③ 숙소 막차 — AI 주소 추정 · 도착지 변경 · 구글 지도
# ======================================================================
print('\n[③ 숙소 막차 — 도착지 검색 · AI · 구글 지도]')
check('mk: 도착지 검색칸', 'id="ltDestInput"' in LT_MK and 'id="ltDestSearchBtn"' in LT_MK)
check('mk: 도착지 변경 · 오늘의 숙소 단추', 'id="ltDestPickBtn"' in LT_MK and 'id="ltDestAutoBtn"' in LT_MK)
check('mk: 구글 지도로 보기', 'id="ltMapBtn"' in LT_MK and '🗺️ 구글 지도로 보기' in LT_MK)
check('mk: 자동/직접 지정 배지', 'id="ltDestTag"' in LT_MK)

DS = func_src(html, 'ltDestSearch')
check('js: 도착지 검색 = 무료 지도 먼저', 'jbTaxiGeocode(q, function(g)' in DS)
check('js: 못 찾으면 AI 에게 묻는다', 'ltAiGeocode(q, function(a)' in DS
      and DS.find('jbTaxiGeocode(q,') < DS.find('ltAiGeocode(q,'))
check('js: AI 좌표를 도착지로 쓴다', 'use({ lat:a.lat, lon:a.lon' in DS)
AG = func_src(html, 'ltAiGeocode')
check('js: AI 호출은 aiReady + callAiProvider', 'aiReady()' in AG and 'callAiProvider(ltAiGeoPrompt(q)' in AG)
check('js: AI 없거나 실패하면 조용히 null', 'fin(null)' in AG)
PR = func_src(html, 'ltAiGeoPrompt')
check('js: AI 프롬프트 — JSON 만', '"address"' in PR and '"lat"' in PR and '"lon"' in PR and 'ONLY this compact JSON' in PR)
PA = func_src(html, 'ltParseAiGeocode')
check('js: AI 답 파싱 — ``` 울타리 벗김', "replace(/^```" in PA)
check('js: AI 답 파싱 — 설명 글 속 JSON 도', "s.indexOf('{')" in PA and 'JSON.parse(' in PA)
check('js: 좌표 범위 검사', 'lat >= -90' in PA and 'lon >= -180' in PA)

RES = func_src(html, 'ltResolve')
check('js: ltResolve — 못 찾으면 AI 로 한 번 더', 'ltAiGeocode(place, function(a)' in RES
      and RES.find('jbTaxiGeocode(place,') < RES.find('ltAiGeocode(place,'))
check('js: AI 가 찾은 좌표는 저장하지 않는다', 'v169HotelSave({ id:h.id, lat:a.lat' not in RES)
check('js: 직접 고른 도착지가 먼저', "ltDestMode === 'manual' && ltManualDest" in RES)
check('js: AI 주소는 안내 줄에 남긴다', 'ltAiAddrNote(' in RES and 'ltAiDestNote' in RES)
check('js: 열 때마다 자동(오늘의 숙소)으로', 'ltDestMode = \'auto\'; ltManualDest = null;' in func_src(html, 'ltOpen'))
MAP = func_src(html, 'ltMapUrl')
check('js: 지도 링크 — 좌표', 'https://www.google.com/maps/search/?api=1&query=' in MAP and 'toFixed(5)' in MAP)
check('js: 지도 링크 — 주소 글자', 'encodeURIComponent(q)' in MAP)
check('js: 지도 열기 = v163Open/taxiWeb', 'v163Open(url)' in func_src(html, 'ltOpenMapHere'))
check('wire: 도착지 검색 · 지도 단추', "v168El('ltDestSearchBtn')" in html and "v168El('ltMapBtn')" in html
      and "v168El('ltDestAutoBtn')" in html)
check('i18n: 도착지 문구 7개 국어', all(("v194MapBtn:{ko:" in html) for _ in [0])
      and html.count("v194DestSearching:{ko:") == 1 and "th:'" in block("v194DestSearching:{", "\n", html))
I18N194 = block("    v194DestAuto:{", "    v194MapBtn:{", html)
check('i18n: v194 도착지 키 = 7개 국어', all((' %s:' % k) in I18N194 for k in LANGS) or all(('%s:' % k) in I18N194 for k in LANGS))


# ======================================================================
# ④ QR 자동 크롭
# ======================================================================
print('\n[④ 입국서류 QR 자동 크롭]')
check('gradle: barcode-scanning 17.3.0', 'com.google.mlkit:barcode-scanning:17.3.0' in GRADLE_TXT)
check('kotlin: QR 포맷만', 'Barcode.FORMAT_QR_CODE' in KT_TXT and 'BarcodeScannerOptions.Builder()' in KT_TXT)
check('kotlin: 저장할 때마다 QR 확인', 'maybeCropEntryQr(d, nm)' in fun_src(KT_TXT, 'entryDeliverFile'))
CROP = fun_src(KT_TXT, 'maybeCropEntryQr')
check('kotlin: 사진·PDF 모두', 'PdfRenderer' in fun_src(KT_TXT, 'renderPdfPages') and 'BitmapFactory.decodeByteArray' in CROP)
check('kotlin: 이미 QR 만 있는 파일은 건너뛴다', '자동 크롭' in CROP and 'qrNeedsCrop(bmp, b)' in CROP)
check('kotlin: QR 만 정사각형으로 자른다', 'qrSquareCrop(bmp, b)' in CROP)
SQ = fun_src(KT_TXT, 'qrSquareCrop')
check('kotlin: 조용한 여백(quiet zone) 12%', '* 0.12f' in SQ and 'coerceIn(10, 60)' in SQ)
check('kotlin: 흰 바탕 정사각형', 'Color.WHITE' in SQ and 'Bitmap.createBitmap(outSide, outSide' in SQ)
check('kotlin: 잘라 낸 QR 을 따로 보낸다', 'postEntryFile("data:image/png;base64,$b64", qrName' in CROP
      and '전자입국신고 QR (자동 크롭)' in CROP)
check('kotlin: 원본은 그대로 + 안내', 'postEntryFile(d, nm, "🛂 입국심사 서류에 저장했어요")' in fun_src(KT_TXT, 'entryDeliverFile')
      and 'entry_qr_cropped' in CROP)
check('kotlin: 페이지 다리는 그대로 jb176EntryFileSaved', 'window.jb176EntryFileSaved' in KT_TXT)
check('kotlin: 스캐너는 쓰고 닫는다', 'scanner.close()' in CROP)
check('kotlin: PDF 는 첫 2쪽까지', 'renderPdfPages(bytes, 2)' in CROP)


# ======================================================================
# ⑤ 오늘의 숙소 — 3~4칸 사진 바둑판 · 파란 테두리 · 꾹 누르기
# ======================================================================
print('\n[⑤ 오늘의 숙소 사진 바둑판]')
check('css: 3칸 (좁은 화면)', 'grid-template-columns:repeat(3,minmax(0,1fr))' in CSS194)
check('css: 4칸 (넓은 화면)', 'repeat(4,minmax(0,1fr))' in CSS194 and '@media (min-width:420px)' in CSS194)
check('css: 호텔 이름 한 줄 …', re.search(r'\.v194tileName\{[^}]*white-space:nowrap[^}]*overflow:hidden[^}]*text-overflow:ellipsis', CSS194) is not None
      or ('white-space:nowrap;overflow:hidden;text-overflow:ellipsis' in CSS194 and '.v194tileName' in CSS194))
check('css: 오늘의 숙소 = 파란 테두리', '.v194tile.on{border:2.5px solid #2563eb' in CSS194 and 'rgba(37,99,235' in CSS194)
check('css: 사진은 채워 자르기', 'object-fit:cover' in CSS194 and 'aspect-ratio:1 / 1' in CSS194)
check('css: 꾹 누르기 글자 선택 막기', '-webkit-touch-callout:none' in CSS194 and 'user-select:none' in CSS194)

TILE = func_src(html, 'v194TileHtml')
check('js: 타일 = 일차 배지 + 이름', 'v194tileDay' in TILE and 'v194tileName' in TILE)
check('js: 오늘 타일 표시', "class=\"v194tile' + (on ? ' on' : '')" in TILE and 'v194tileBadge' in TILE)
check('js: 타일 누르기 = data-v194tile', 'data-v194tile="' in TILE)
DET = func_src(html, 'v194StayDetailHtml')
for act in ['copy', 'taxi', 'map', 'train', 'photo']:
    check('js: 카드 기능 %s' % act, 'data-v194act="%s"' % act in DET)
check('js: 영문주소 복사 · 택시 · 지도 · 막차 · 사진 바꾸기 글자', all(x in DET for x in
      ['v169CopyAddr', 'v169Taxi', 'v169Map', 'v169LastTrain', 'v194PhotoSwap']))
BOARD = func_src(html, 'v194StayBoardHtml')
check('js: 바둑판 + 카드', 'v194StayGrid' in BOARD and 'v194StayDetail' in BOARD)
check('js: 숙소 없으면 vaultTodayEmpty', 'id="vaultTodayEmpty"' in BOARD)
check('js: v169VaultPaint 가 바둑판을 그린다', 'v194StayBoardHtml' in func_src(html, 'v169VaultPaint')
      and 'v194PaintThumbs' in func_src(html, 'v169VaultPaint'))
check('js: 꾹 누르기 520ms', 'V194_LONGPRESS_MS = 520' in html)
check('js: 꾹 누르면 오늘의 숙소로', 'v169Pin(h.id, msg)' in func_src(html, 'v194SetToday'))
check('js: 꾹 누른 뒤 click 은 한 번 무시', "v194LpFired && (v194Now() - v194LpFired) < 900" in html)
check('wire: pointerdown·touchstart·mousedown + contextmenu 막기',
      all(x in html for x in ["tb.addEventListener('pointerdown', v194LpStart)",
                              "tb.addEventListener('touchstart', v194LpStart)",
                              "tb.addEventListener('mousedown', v194LpStart)",
                              "tb.addEventListener('contextmenu', v194NoMenu)"]))
check('js: 사진 영역(photoBox) 잘라 보기', 'photoBox' in html and 'function v194PhotoBoxStyle(' in html)
check('js: 약속 캐처에서 호텔 사진 영역을 AI 에게 묻는다', '"photo":{"x":0,"y":0,"w":0,"h":0}' in html
      and 'v194NormBox(o.photo)' in html)
check('js: 숙소 기록에 영역 저장·지우기', 'v194NormBox(src.photoBox)' in func_src(html, 'v169HotelSave'))
check('js: 사진을 바꾸면 예전 영역은 지운다', 'photoBox:null' in html)
check('js: AI 읽은 영역을 숙소에 넣는다', 'info.photoBox' in func_src(html, 'v171DayAutoSave'))
check('js: 사진 바꾸기 = 바우처 사진 갈아 넣기', "v169PickFile('vaultHVoucherInput', String(h.id))" in func_src(html, 'v194StayAct'))


# ======================================================================
# ⑥ v195: 음량을 아예 건드리지 않는다 (v194 의 '듣는 동안 계속 0' 은 준 제보로 없앴다)
# ======================================================================
print('\n[⑥ 음량 무변경 — 미디어·알림·벨소리 어느 스트림도 건드리지 않는다]')
QUIET = fun_src(KT_TXT, 'quietRecognizerBeep')
check('kt: quietRecognizerBeep 은 no-op', QUIET != '' and 'setStreamVolume' not in QUIET
      and 'getStreamVolume' not in QUIET and 'isMusicActive' not in QUIET)
check('kt: 어디서도 음량을 내리거나 읽지 않는다',
      'setStreamVolume' not in KT_TXT and 'getStreamVolume' not in KT_TXT)
check('kt: 되돌리기 함수·상태가 없다',
      'restoreBeepVolumes' not in KT_TXT and 'beepMuted' not in KT_TXT and 'restoreMutedMusic' not in KT_TXT
      and 'musicMutedForAuto' not in KT_TXT and 'savedMusicVolume' not in KT_TXT)
check('kt: 스트림 목록·억제 시간 상수도 없다',
      'BEEP_STREAMS' not in KT_TXT and 'BEEP_MUTE_MS' not in KT_TXT)
SPEAK = fun_src(KT_TXT, 'doSpeak')
check('kt: doSpeak 은 음량을 먼저 되돌리지 않는다', 'restoreBeepVolumes' not in SPEAK)
check('kt: 인식기 거는 자리마다 no-op 을 그대로 부른다', KT_TXT.count('quietRecognizerBeep()') >= 4,
      '%d회' % KT_TXT.count('quietRecognizerBeep()'))


# ======================================================================
# ⑦ 에코 강화 — 단어가 겹치는 발음 차이도 버린다 (영상 1000031959)
# ======================================================================
print('\n[⑦ TTS 에코 — 단어 겹치면 에코]')
check('kt: 에코 창 6초', 'const val TTS_ECHO_WINDOW_MS = 6000L' in KT_TXT)
check('kt: 읽던 중 손누름 1.1초', 'const val TTS_MANUAL_GAP_MS = 1100L' in KT_TXT)
check('kt: 낱말 목록 · ttsEchoWords', 'private fun ttsEchoWordList(' in KT_TXT
      and 'ttsEchoWords = ttsEchoWordList(text)' in KT_TXT)
ECHO_KT = fun_src(KT_TXT, 'ttsEchoCheck')
check('kt: 단어 3개 이상 겹치면 에코', 'hit >= 3 && ratio >= 0.5' in ECHO_KT)
check('kt: 단어 비교를 판정에 넣었다', 'ttsEchoWordList(text)' in ECHO_KT and 'saidWords.contains(w)' in ECHO_KT)
check('js: 에코 창 6초', 'var V180_ECHO_MS = 6000;' in html)
check('js: 읽던 중 잔향 대기 1.1초', 'var V177_STOP_GAP_MS = 1100;' in html)
check('js: 낱말 겹침 함수', 'function v194EchoWords(' in html and 'function v194WordOverlap(' in html)
CHECK_JS = func_src(html, 'v180IsTtsEcho')
check('js: v180IsTtsEcho 가 단어 겹침을 본다', 'v194WordOverlap(q, v177SpokeText)' in CHECK_JS
      and 'ov.hits >= 3 && ov.ratio >= 0.5' in CHECK_JS)


# ======================================================================
# ⑧ 버전 · 파일 동기화 · 공지 · 문법
# ======================================================================
print('\n[⑧ 버전 · 동기화 · 공지 · 문법]')
check('versionCode 195', re.search(r'versionCode\s*=\s*195\b', GRADLE_TXT) is not None)
check('versionName 1.9.5', 'versionName = "1.9.5"' in GRADLE_TXT)
check('화면 버전 1.9.5', 'June bee Version 1.9.5' in html and 'June bee Version 1.9.4' not in html)
if os.path.exists(ASSETS):
    same = open(ASSETS, 'rb').read() == open(path, 'rb').read()
    check('bytes_same', same, 'index.html = assets/index.html')
else:
    check('bytes_same', False, 'assets/index.html 없음')

NOTICE = block("noticeBody:{ko:", "noticeIdle:", html) or block("noticeBody:{ko:", "noticeClose:", html)
V194_CARDS = html.count('✨ June bee v194')
check('공지: v194 카드 7개 국어', V194_CARDS >= 7, '%d개' % V194_CARDS)
V195_CARDS = html.count('✨ June bee v195')
check('공지: v195 카드 7개 국어', V195_CARDS >= 7, '%d개' % V195_CARDS)
check('공지: v193 카드도 남아 있다', html.count('✨ June bee v193') >= 7, '%d개' % html.count('✨ June bee v193'))
for kw in ['다른 앱 위에 표시', 'QR', '숙소 막차', '오늘의 숙소']:
    check('공지 문구: %s' % kw, kw in html)
check('공지: 7개 국어 모두 v194', all(('✨ June bee v194 %s' % w) in html for w in
      ['업데이트', 'update', '更新', 'อัปเดต', 'cập nhật', 'actualización']))
check('공지: 7개 국어 모두 v195', all(('✨ June bee v195 %s' % w) in html for w in
      ['업데이트', 'update', '更新', 'อัปเดต', 'cập nhật', 'actualización']))

blocks = re.findall(r'<script>(.*?)</script>', html, re.S)
ok_js = True
for b in blocks:
    try:
        esprima.parseScript(b)
    except Exception as e:                      # noqa: BLE001
        ok_js = False
        print('     esprima:', e)
check('esprima', ok_js, '스크립트 %d블록 문법 통과' % len(blocks))


# ======================================================================
# ⑨ 런타임 — AI 답 파싱 · 지도 링크 · 사진 영역 · 타일 · 바둑판 · 에코
# ======================================================================
print('\n[⑨ 런타임]')
PRE = r"""
var window = {};
function v169T(k, d){ return (d == null) ? String(k) : d; }
function v169F(k, vars, d){
  var s = (d == null) ? String(k) : d;
  if(vars){ for(var x in vars){ if(Object.prototype.hasOwnProperty.call(vars, x)) s = s.split('{' + x + '}').join(String(vars[x])); } }
  return s;
}
function v169Esc(s){ return String(s == null ? '' : s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }
function v169DayLabel(h){ return (h && h.day ? Number(h.day) : 1) + '일차'; }
function v193DayLabelText(h){ return (h && h.day ? Number(h.day) : 1) + '일차'; }
var __hotels = [], __today = null;
var v194StaySel = '';
function v169Hotels(){ return __hotels; }
function v169MetaGet(){ return {}; }
function v169TodayHotel(){ return __today ? { hotel:__today, why:'today' } : null; }
var __pinned = '';
function v169Pin(id, msg){ __pinned = String(id); return { id:String(id) }; }
function v171PaintDayTabs(){ return true; }
function v169VaultPaint(){ return true; }
function v169Toast(){ return true; }
function v169Copy(t){ return String(t || ''); }
function ltT(k, d){ return (d == null) ? String(k) : d; }
function ltDestHotel(){ return null; }
function ltF(k, vars, d){
  var s = (d == null) ? String(k) : d;
  if(vars){ for(var x in vars){ if(Object.prototype.hasOwnProperty.call(vars, x)) s = s.split('{' + x + '}').join(String(vars[x])); } }
  return s;
}
"""

JS = PRE + func_src(html, 'ltParseAiGeocode') + func_src(html, 'ltAiGeoPrompt') + \
    func_src(html, 'ltMapUrl') + func_src(html, 'ltAiAddrNote') + \
    func_src(html, 'v194NormBox') + func_src(html, 'v194PhotoBoxStyle') + func_src(html, 'v194DayBadge') + \
    func_src(html, 'v194TodayId') + func_src(html, 'v194HotelById') + func_src(html, 'v194HotelList') + \
    func_src(html, 'v194TileHtml') + func_src(html, 'v194StayDetailHtml') + \
    func_src(html, 'v194StayBoardHtml') + func_src(html, 'v194SetToday') + r"""
var r = {};
r.plain = ltParseAiGeocode('{"address":"99 Moo 4, Ayothaya, Phra Nakhon Si Ayutthaya","city":"Ayutthaya","country":"Thailand","lat":14.3531,"lon":100.5681,"confident":true}');
r.fence = ltParseAiGeocode('```json\n{"address":"Sunday Ayothaya Hotel, Ayutthaya","lat":"14.35","lon":"100.56","confident":false}\n```');
r.chatty = ltParseAiGeocode('Sure! Here it is:\n{"address":"1 Sukhumvit Rd, Bangkok","lat":13.73,"lon":100.57}\nHope it helps.');
r.nocoord = ltParseAiGeocode('{"address":"Somewhere in Ayutthaya","city":"Ayutthaya","lat":"","lon":""}');
r.badlat = ltParseAiGeocode('{"address":"X","lat":999,"lon":100}');
r.junk = ltParseAiGeocode('I do not know');
r.empty = ltParseAiGeocode('');
r.prompt = ltAiGeoPrompt('  Sunday   Ayothaya Hotel ');
r.mapCoord = ltMapUrl({ lat:14.35312, lon:100.56811 });
r.mapName = ltMapUrl({ addr:'99 Moo 4 Ayothaya' });
r.mapNone = ltMapUrl(null);
r.box = v194PhotoBoxStyle({ x:0.1, y:0.2, w:0.5, h:0.25 });
r.boxBad = v194PhotoBoxStyle({ x:0.9, y:0, w:1.4, h:0.3 });
r.boxNone = v194PhotoBoxStyle(null);
r.norm = v194NormBox({ x:0.1, y:0.2, w:0.5, h:0.25 });
r.normSmall = v194NormBox({ x:0, y:0, w:0.01, h:0.5 });
r.normOver = v194NormBox({ x:0.8, y:0, w:0.5, h:0.3 });
r.normJunk = v194NormBox('nope');
__hotels = [
  { id:'h1', day:1, name:'Sunday Ayothaya Hotel', addr:'99 Moo 4, Ayothaya', phone:'+66 35 111 111', photoBox:{ x:0.1, y:0.2, w:0.5, h:0.25 } },
  { id:'h2', day:2, name:'Grande Centre Point Sukhumvit 55 Bangkok Thailand', addr:'300 Sukhumvit Rd, Bangkok' }
];
__today = __hotels[0];
r.tileOn = v194TileHtml(__hotels[0], true);
r.tileOff = v194TileHtml(__hotels[1], false);
r.board = v194StayBoardHtml(Date.now());
__hotels = []; __today = null;
r.boardEmpty = v194StayBoardHtml(Date.now());
__hotels = [ { id:'h1', day:1, name:'A' }, { id:'h2', day:2, name:'B' }, { id:'h3', day:3, name:'C' } ];
__today = __hotels[0];
v194SetToday('h2');
r.pinned = __pinned;
JSON.stringify(r);
"""
res = json.loads(quickjs.Context().eval(JS))

check('run: AI JSON 그대로', res['plain']['lat'] == 14.3531 and res['plain']['addr'].startswith('99 Moo 4'), res['plain']['addr'])
check('run: ```json 울타리', res['fence']['lat'] == 14.35 and res['fence']['lon'] == 100.56)
check('run: 앞뒤 설명 글', res['chatty']['lat'] == 13.73 and 'Sukhumvit' in res['chatty']['addr'])
check('run: 좌표 없으면 주소만', res['nocoord'] is not None and res['nocoord']['lat'] is None
      and 'Ayutthaya' in res['nocoord']['addr'], repr(res['nocoord']))
check('run: 좌표가 이상하면 주소만', res['badlat'] is not None and res['badlat']['lat'] is None)
check('run: JSON 이 없으면 null', res['junk'] is None and res['empty'] is None)
check('run: 프롬프트에 호텔 이름 (공백 정리)', '"Sunday Ayothaya Hotel"' in res['prompt'], res['prompt'][:40])
check('run: 지도 링크 좌표', res['mapCoord'] == 'https://www.google.com/maps/search/?api=1&query=14.35312,100.56811', res['mapCoord'])
check('run: 지도 링크 주소', 'query=99%20Moo%204%20Ayothaya' in res['mapName'], res['mapName'])
check('run: 지도 없으면 빈 값', res['mapNone'] == '')
check('run: 사진 영역 CSS', res['box'] == 'width:200.00%;height:400.00%;left:-20.00%;top:-80.00%', res['box'])
check('run: 사진 영역 정리 (0~1)', res['norm'] == {'x': 0.1, 'y': 0.2, 'w': 0.5, 'h': 0.25}, str(res['norm']))
check('run: 너무 작은 영역은 버린다', res['normSmall'] is None)
check('run: 그림 밖으로 나가면 잘라 넣는다', res['normOver'] == {'x': 0.8, 'y': 0, 'w': 0.2, 'h': 0.3}, str(res['normOver']))
check('run: 이상한 영역 값은 버린다', res['normJunk'] is None)
check('run: 타일에 사진 영역을 싣는다', 'data-v194box' in res['tileOn'] and '0.1' in res['tileOn'])
check('run: 이상한 영역은 무시', res['boxBad'] == '' and res['boxNone'] == '')
check('run: 오늘 타일 = 파란 테두리 클래스', 'class="v194tile on"' in res['tileOn'] and 'v194tileBadge' in res['tileOn'])
check('run: 다른 날 타일은 on 아님', 'class="v194tile"' in res['tileOff'])
check('run: 타일 = 일차 + 이름', 'v194tileDay">1일차' in res['tileOn'] and 'Sunday Ayothaya Hotel' in res['tileOn'])
check('run: 긴 이름도 그대로 담는다 (css 로 …)', 'Grande Centre Point Sukhumvit 55 Bangkok Thailand' in res['tileOff'])
check('run: 바둑판 + 카드', 'v194StayGrid' in res['board'] and 'v194StayDetail' in res['board'])
check('run: 카드 기능 5개', all(('data-v194act="%s"' % a) in res['board'] for a in ['copy', 'taxi', 'map', 'train', 'photo']))
check('run: 숙소 없으면 vaultTodayEmpty', 'vaultTodayEmpty' in res['boardEmpty'])
check('run: 꾹 누르면 그 숙소가 오늘의 숙소', res['pinned'] == 'h2', res['pinned'])

# 에코 — 페이지 함수 그대로 (읽은 문장 "Write or speak here" + 3.8초 뒤 "right or speak here")
_m = re.search(r'var V180_ECHO_MS = (\d+);', html)
ECHO_MS = int(_m.group(1)) if _m else 6000
ECHO_JS = r"""
var v177SpokeText = '', v177SpokeAt = -1, v177SpokeEndAt = -1;
function v177Now(){ return 0; }
var V180_ECHO_SIM = 0.70, V180_ECHO_MIN_LEN = 4, V192_ECHO_FRAG_MS = 2000;
var V180_ECHO_MS = %d;
function cleanNorm(t){ return String(t == null ? '' : t).toLowerCase().replace(/[\s.,!?~…·'"“”‘’()\[\]{}:;\/\\\-–—_]+/g, ''); }
function cleanSim(a, b){ return (a === b) ? 1 : 0; }
""" % ECHO_MS + func_src(html, 'v194EchoWords') + func_src(html, 'v194WordOverlap') + func_src(html, 'v180IsTtsEcho') + r"""
var e = {};
v177SpokeText = 'Write or speak here';
v177SpokeEndAt = 1000;
v177SpokeAt = 500;
e.same = v180IsTtsEcho('Write or speak here', 2000);
e.phonetic = v180IsTtsEcho('right or speak here', 4800);   /* 3.8초 뒤 · 발음만 비슷 */
e.late = v180IsTtsEcho('right or speak here', 1000 + %d);
e.other = v180IsTtsEcho('where is the station', 2000);
e.ov = v194WordOverlap('right or speak here', 'Write or speak here');
e.ov2 = v194WordOverlap('여기 물 주세요', '여기 커피 주세요');
e.ov3 = v194WordOverlap('네', '오늘 날씨 좋네요');
JSON.stringify(e);
""" % (ECHO_MS + 10)
echo = json.loads(quickjs.Context().eval(ECHO_JS))
check('run: 같은 문장은 에코', echo['same'] is True)
check('run: right ↔ write 발음 차이도 에코', echo['phonetic'] is True, '3.8초 뒤 · 단어 3/4')
check('run: 6초가 지나면 통과', echo['late'] is False)
check('run: 다른 말은 통과', echo['other'] is False)
check('run: 겹침 3/4 · 75%', echo['ov']['hits'] == 3 and abs(echo['ov']['ratio'] - 0.75) < 1e-9, str(echo['ov']))
check('run: 단어 2개만 겹치면 진짜 말로', echo['ov2']['hits'] == 2, str(echo['ov2']))
check('run: 짧은 대답은 단어 없음', echo['ov3']['words'] == 0, str(echo['ov3']))

print('\n%d개 검사 · 실패 %d개' % (checks[0], len(fails)))
if fails:
    print('FAILED:', ', '.join(fails))
    sys.exit(1)
print('v194 모든 검사 통과 ✅')
