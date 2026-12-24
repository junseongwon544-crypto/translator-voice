# -*- coding: utf-8 -*-
"""v250 검사 — 🎧 블루투스 껐다 켜기 상태 리셋 + ⚡ 실시간 중간 번역 (실시간 부분 번역 미리보기)

준 제보 (2026-12-20 ~02:05)
  · "이어폰모드가 갑자기 안돼" → "블루투스 껐는데도" → "폰마이크도 안되는거 같아" → "아 프로그램 껐다캬니 된다"
  · "글씨 받아쓰는 걸 실시간 수준으로 수정할 수 있어?" → v250 에서 함께 반영

A) 블루투스 상태 리셋 — 원인
  ① ACTION_STATE_CHANGED 리시버가 onResume 에서 등록·onPause 에서 해제됐다 → 이어폰 모드로 화면이 꺼진(onPause) 동안
     블루투스를 껐다 켜면 아무 일도 일어나지 않았다.
  ② 리시버는 JS 아이콘(__onBtState)만 갱신했고, 네이티브 SCO 상태(btSessionActive · WhisperSpeech.bluetoothMic ·
     scoBlockedUntil(2분 폴백) · AudioManager MODE_IN_COMMUNICATION · DeepgramSpeech.earphoneBtMic · earphonePausedByCall)를
     초기화하지 않았다.
  ③ 블루투스가 꺼지면 earScoKeep() 이 false 가 되는데 mode==MODE_IN_COMMUNICATION 이 남아 isCallActiveNow() 가
     통화로 오인(ownScoKept=false) → pauseEarphoneForCall → 이어폰 루프 정지. 앱을 다시 켜기 전까지 풀리지 않았다.

v250 고침
  ① MainActivity.onCreate 에서 registerBtReceiver() (onDestroy 에서 해제 · onPause 해제 제거)
  ② BroadcastReceiver: STATE_TURNING_OFF/OFF → resetBluetoothAudioState("off", false) + emit("btState","on" to false) + emitBtState()
                   STATE_ON → resetBluetoothAudioState("on", true) + emit("btState","on" to true) + emitBtState()
  ③ resetBluetoothAudioState(): scoBlockedUntil=0 · btColdStart=false · bluetoothMic=false · btSessionActive=false ·
     setEarphoneBtMic(false) · clearCommunicationDevice() · stopBluetoothSco() · isBluetoothScoOn=false · MODE_NORMAL ·
     earphonePausedByCall=false · emit micSource none · Log.i "v250 BT … → state reset"
  ④ 토글 경로: setEarphoneBtMic(OFF→ON 이면 깨끗이 풀고 · OFF 면 scoBlockedUntil/btColdStart 초기화) ·
     setEarphoneBtOnly(scoBlockedUntil/btColdStart 초기화) · setEarphoneMode(false)(scoBlockedUntil/btColdStart/통화 일시정지 초기화) ·
     setBluetoothPreferred(false)(scoBlockedUntil/btColdStart 초기화)
  ⑤ isCallActiveNow(): btSessionActive && !bluetoothEnabled() 면 우리 잔재(ownStaleNoBt)로 보고 통화로 오인하지 않는다
  ⑥ JS v250OnBtState(btState on/off): 통화 일시정지 해제 · 미리 번역 초기화 · 이어폰 루프면 인식기 정리 후 v221EarKick(300)

B) ⚡ 실시간 중간 번역 (partial pre-translation)
  · 자동 대화 모드 · 🎧 이어폰 모드 · 🔒 켜놓기 조각(interim)이 바뀔 때 translateQ(t, from, to, true) 로 미리 번역
  · 최소 800ms 간격(꼬리 타이머) · 글자 차이 2자 미만 무시 · 진행 중이면 건너뜀 · 정식 번역 진행 중(busy)이면 안 함
  · #out 에 `.v250preview`(기울임·흐림) + ' …' 로 미리보기 — last·pushRecent·TTS·showEnglish 는 건드리지 않는다
  · 문장 확정(FinalStart) 때 토큰을 올려 늦게 온 미리 번역이 정식 번역을 덮지 못하게 한다 · 오류는 조용히 무시

  python3 tests/v250_bt_reset_realtime_translation.py [index.html 경로]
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
JAVA = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice')
MAIN_KT = open(os.path.join(JAVA, 'MainActivity.kt'), encoding='utf-8').read()
DG_KT = open(os.path.join(JAVA, 'DeepgramSpeech.kt'), encoding='utf-8').read()

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[가-힣]')
checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-96s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-96s %s' % (name, detail))


def cut(a, b, src):
    i = src.find(a)
    if i < 0:
        return ''
    j = src.find(b, i + len(a))
    return src[i:j] if j >= 0 else src[i:]


def brace_from(src, i):
    if i < 0:
        return ''
    j = src.find('{', i)
    if j < 0:
        return ''
    depth, k, in_str, in_line, in_blk = 0, j, None, False, False
    while k < len(src):
        c = src[k]
        n = src[k + 1] if k + 1 < len(src) else ''
        if in_line:
            if c == '\n':
                in_line = False
            k += 1
            continue
        if in_blk:
            if c == '*' and n == '/':
                in_blk = False
                k += 2
                continue
            k += 1
            continue
        if in_str:
            if c == '\\':
                k += 2
                continue
            if c == in_str:
                in_str = None
            k += 1
            continue
        if c == '/' and n == '/':
            in_line = True
            k += 2
            continue
        if c == '/' and n == '*':
            in_blk = True
            k += 2
            continue
        if c in '\'"`':
            in_str = c
        elif c == '{':
            depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0:
                return src[i:k + 1]
        k += 1
    return ''


def kt_fun(src, name):
    i = src.find('fun ' + name + '(')
    return brace_from(src, i) if i >= 0 else ''


def js_fun(src, name):
    i = src.find('function ' + name + '(')
    return brace_from(src, i) if i >= 0 else ''


print('v250 검사 — 🎧 블루투스 상태 리셋 + ⚡ 실시간 중간 번역 —', path)

# ======================================================================
print('\n[① 버전 · 공지 · i18n · esprima · assets]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 346', vc is not None and int(vc.group(1)) == 346, vc.group(1) if vc else '')
check('gradle versionName 1.0.146', vn is not None and vn.group(1) == '1.0.146', vn.group(1) if vn else '')
check('푸터 1.0.146', '<div class="footver">June bee Version 1.0.146</div>' in html)
check('여행비서 버전 표기 1.0.146', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.146<', html) is not None)
check('appVersion 7개 국어 = 1.0.146 · 1.0.146 정확히 9군데',
      re.search(r"appVersion:\{ko:'June bee Version 1\.0\.146'[^}]*es:'June bee Version 1\.0\.146'\}", html) is not None
      and html.count('1.0.146') == 9, str(html.count('1.0.146')))
cards = re.findall(r'✨ June bee v250 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v250 공지 카드 7개 국어 · 비한국어 6장 한글 0건',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)], str(len(cards)))
check('v250 공지가 각 언어에 있고 v249 카드보다 앞 (v251 카드가 그 위에 붙는다 · lang:\'<div class="ncard">…v251)',
      html.count('✨ June bee v250 ') == 7
      and html.find('✨ June bee v250 ') < html.find('✨ June bee v249 ')
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v346 " % lg) in html for lg in LANGS))
ko_card = cards[0] if cards else ''
check('v250 공지 한국어 — 블루투스 껐다 켜도 · 이어폰 모드 · 상태 리셋 · SCO · 0.8초 · 실시간 중간 번역 · 기울임 · 자동 대화 · 이어폰 모드 · 켜놓기',
      all(k in ko_card for k in ['블루투스 껐다 켜도', '이어폰 모드', '상태 리셋', 'SCO', '0.8초', '실시간 중간 번역', '기울임', '자동 대화', '이어폰 모드', '켜놓기']),
      ko_card[:70])
en_card = cards[1] if len(cards) > 1 else ''
check('v250 공지 영어 — Bluetooth · earphone mode · SCO · interim translation · 0.8',
      all(k.lower() in en_card.lower() for k in ['Bluetooth', 'earphone mode', 'SCO', 'interim translation', '0.8']), en_card[:60])
blocks_js = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js, err = True, ''
for bi, b in enumerate(blocks_js):
    try:
        esprima.parseScript(b)
    except Exception as e:
        ok_js, err = False, 'block %d: %s' % (bi, str(e)[:140])
        break
check('esprima — 모든 <script>', ok_js, err or ('%d블록' % len(blocks_js)))
check('assets/index.html 과 바이트 동일', os.path.exists(ASSETS) and open(ASSETS, 'rb').read() == open(path, 'rb').read())

# ======================================================================
print('\n[② MainActivity.kt — 블루투스 리시버가 네이티브 상태를 초기화]')
# ======================================================================
check('리시버 등록 — onCreate 에서 registerBtReceiver() · onResume 유지 · onPause 해제 제거 · onDestroy 는 유지',
      'initTts()\n        askMicIfNeeded()\n\n        /* v250 🎧 블루투스 상태 리시버' in MAIN_KT
      and 'registerBtReceiver()' in cut('/* v250 🎧 블루투스 상태 리시버', 'loadPageWhenReady()', MAIN_KT)
      and 'registerBtReceiver()' in cut('override fun onResume()', 'override fun syncFloatingBubble()', MAIN_KT)
      and 'unregisterBtReceiver()' not in cut('override fun onPause()', 'override fun onDestroy()', MAIN_KT)
      and 'unregisterBtReceiver()' in cut('override fun onDestroy()', '/* v133', MAIN_KT))
recv = cut('val r = object : android.content.BroadcastReceiver()', 'try {\n            if (Build.VERSION.SDK_INT >= 33)', MAIN_KT)
check('리시버 — ACTION_STATE_CHANGED · EXTRA_STATE 읽어 STATE_TURNING_OFF/STATE_OFF → reset("off", false) + emit btState false · STATE_ON → reset("on", true) + emit btState true · emitBtState()',
      'ACTION_STATE_CHANGED' in recv and 'EXTRA_STATE' in recv
      and 'STATE_TURNING_OFF' in recv and 'STATE_OFF' in recv and 'STATE_ON' in recv
      and 'resetBluetoothAudioState("off", false)' in recv
      and 'emit("btState", "on" to false)' in recv
      and 'resetBluetoothAudioState("on", true)' in recv
      and 'emit("btState", "on" to true)' in recv
      and 'emitBtState()' in recv)
rst = kt_fun(MAIN_KT, 'resetBluetoothAudioState')
check('resetBluetoothAudioState — scoBlockedUntil=0 · btColdStart=false · bluetoothMic=false · btSessionActive=false · setEarphoneBtMic(false)',
      'scoBlockedUntil = 0L' in rst and 'btColdStart = false' in rst
      and 'WhisperSpeech.bluetoothMic = false' in rst and 'btSessionActive = false' in rst
      and 'deepgramSpeech?.setEarphoneBtMic(false)' in rst)
check('resetBluetoothAudioState — clearCommunicationDevice(API31+) · stopBluetoothSco · isBluetoothScoOn=false · mode=MODE_NORMAL · earphonePausedByCall=false · emit micSource none',
      'am.clearCommunicationDevice()' in rst and 'am.stopBluetoothSco()' in rst
      and 'am.isBluetoothScoOn = false' in rst and 'am.mode = AudioManager.MODE_NORMAL' in rst
      and 'earphonePausedByCall = false' in rst and 'earCallStableSince = 0L' in rst
      and 'emit("micSource", "src" to "none")' in rst and 'v250 BT $reason → state reset' in rst)
check('리시버 등록 — v250 주석 · RECEIVER_NOT_EXPORTED(API33+) 그대로 · 블루투스 상태 변경 시에만',
      'v250 🎧 블루투스 상태 리시버' in MAIN_KT and 'Context.RECEIVER_NOT_EXPORTED' in MAIN_KT)

btm = kt_fun(MAIN_KT, 'setEarphoneBtMic')
check('setEarphoneBtMic — OFF→ON 전환(was=false)이면 btColdStart·btSessionActive·bluetoothMic·earphoneBtMic·라우팅 force 초기화 · 켜져 있는데 다시 부르면 끊지 않는다',
      'val was = earphoneBtMicTest' in btm and 'if (!was) {' in btm
      and 'btColdStart = false' in btm and 'btSessionActive = false' in btm
      and 'WhisperSpeech.bluetoothMic = false' in btm
      and 'releaseBluetoothMic(force = true)' in btm
      and 'if (on) {\n                    scoBlockedUntil = 0L' in btm)
check('setEarphoneBtMic — 끌 때(OFF) scoBlockedUntil=0 · btColdStart=false · release force',
      btm.find('if (!on) {') > 0 and 'scoBlockedUntil = 0L' in cut('if (!on) {', 'Log.i(TAG, "setEarphoneBtMicTest', btm)
      and 'btColdStart = false' in cut('if (!on) {', 'Log.i(TAG, "setEarphoneBtMicTest', btm))
bto = kt_fun(MAIN_KT, 'setEarphoneBtOnly')
check('setEarphoneBtOnly — scoBlockedUntil=0 · btColdStart=false 초기화 후 deepgramSpeech?.setEarphoneBtOnly(on)',
      'scoBlockedUntil = 0L' in bto and 'btColdStart = false' in bto and 'deepgramSpeech?.setEarphoneBtOnly(on)' in bto)
epm = kt_fun(MAIN_KT, 'setEarphoneMode')
check('setEarphoneMode(false) — scoBlockedUntil=0 · btColdStart=false · earphonePausedByCall=false · release force',
      'if (!on) {\n                    scoBlockedUntil = 0L' in epm
      and 'earphonePausedByCall = false' in epm and 'releaseBluetoothMic(force = true)' in epm)
pref = kt_fun(MAIN_KT, 'setBluetoothPreferred')
check('setBluetoothPreferred(false) — scoBlockedUntil=0 · btColdStart=false',
      'scoBlockedUntil = 0L' in pref and 'btColdStart = false' in pref)
call_now = kt_fun(MAIN_KT, 'isCallActiveNow')
check('isCallActiveNow — ownStaleNoBt = btSessionActive && !bluetoothEnabled() · MODE_IN_COMMUNICATION && !ownScoKept && !ownStaleNoBt 일 때만 통화',
      'val ownStaleNoBt = btSessionActive && !bluetoothEnabled()' in call_now
      and 'mode == AudioManager.MODE_IN_COMMUNICATION && !ownScoKept && !ownStaleNoBt' in call_now)
check('DeepgramSpeech.earphoneBtMic 플래그는 setEarphoneBtMic(false) 로 즉시 꺼진다',
      'fun setEarphoneBtMic(on: Boolean) {\n        earphoneBtMic = on\n    }' in DG_KT)

# ======================================================================
print('\n[②-b DeepgramSpeech.streamUrl — 한국어는 smart_format=false]')
# ======================================================================
SU = kt_fun(DG_KT, 'streamUrl')
check('streamUrl — smartFormat = ko 로 시작하면 false · 그 외 true · punctuate=true 유지 · smart_format=$smartFormat',
      'val smartFormat = if (dgLang.trim().lowercase().startsWith("ko")) "false" else "true"' in SU
      and '&punctuate=true&smart_format=$smartFormat&endpointing=$ep&vad_events=true' in SU
      and '&smart_format=true' not in SU)
def _sim_sf(lang):
    return 'false' if lang.strip().lower().startswith('ko') else 'true'
check('smart_format 판정 — ko/ko-KR → false · en/th/ja/zh-CN/multi → true',
      all(_sim_sf(x) == 'false' for x in ['ko', 'ko-KR', 'KO']) and all(_sim_sf(x) == 'true' for x in ['en', 'th', 'ja', 'zh-CN', 'multi']))
check('v250 주석 — 한국어 「구조」→숫자 버그 · punctuate 유지', 'v250 🐛 한국어는 smart_format 을 끈다' in DG_KT and '구조' in DG_KT)

# ======================================================================
print('\n[②-c 기기 번역 → 구글 번역 업그레이드 (raceSlowDevice onUpgrade)]')
# ======================================================================
race = js_fun(html, 'raceSlowDevice')
check('raceSlowDevice(webP, deviceFactory, onUpgrade) — device 가 이긴 뒤 웹이 늦게 오면(settled && winner==="device") 다르고 비어있지 않을 때만 onUpgrade(웹 번역)',
      'function raceSlowDevice(webP, deviceFactory, onUpgrade){' in html or 'function raceSlowDevice(webP, deviceFactory, onUpgrade){' in race
      or ('raceSlowDevice(webP, deviceFactory, onUpgrade)' in html and 'if(settled && winner === \'device\'){' in race))
check('raceSlowDevice — winner 기록 · deviceWinText 기억 · win(t, \'device\') · 웹이 먼저 오면 업그레이드 없음',
      'winner = src || \'web\';' in race and 'deviceWinText = t;' in race and "win(t, 'device');" in race
      and 'if(settled && winner === \'device\'){' in race
      and 'if(wt && wt !== deviceWinText && typeof onUpgrade === \'function\'){' in race)
check('translateQ(q, from, to, allowAi, onUpgrade) — web() 가 raceSlowDevice(webP, deviceTranslate, onUpgrade)',
      'function translateQ(q, from, to, allowAi, onUpgrade){' in html
      and 'raceSlowDevice(webTranslateQ(q, from, to), deviceTranslate, onUpgrade)' in html)
check('화면 연결 — runTranslate/dialog runTurn/v221EarCommit 는 v250UpgradeOut · 아래 마이크 turnToTop 은 v250UpgradeInput',
      "v250UpgradeOut(shownText, upTxt)" in html and "v250UpgradeOut(shownSay, upTxt)" in html
      and "v250UpgradeOut(shownTx, upTxt)" in html and "v250UpgradeInput(shownTop, upTxt)" in html)
upo = js_fun(html, 'v250UpgradeOut')
upi = js_fun(html, 'v250UpgradeInput')
check('v250UpgradeOut — 지금 보이는 글이 그 기기 번역이 아니면 무시 · last.text 도 함께 · 소리(pushRecent/speakText)를 다시 하지 않는다',
      'if(!out || out.textContent !== oldText) return false;' in upo and 'last.text === oldText' in upo
      and all(x not in upo for x in ['speakText', 'pushRecent', 'showEnglish']))
check('v250UpgradeInput — 입력칸이 그 번역일 때만 바꾼다 (사용자가 고치거나 새 문장이면 무시)',
      'if(!input || input.value !== oldText) return false;' in upi and 'input.value = up;' in upi)
check('v250 공지에 두 수정 포함 — 한국어: 기기 번역이 먼저 떠도 구글 번역이 오면 더 나은 번역 / 한국어 smart_format 끔',
      '기기 번역' in ko_card and '구글 번역' in ko_card and 'smart_format' in ko_card and '구조' in ko_card)

# ======================================================================
print('\n[③ index.html — v250 실시간 중간 번역 · btState 이벤트]')
# ======================================================================
check('상수 — V250_PARTIAL_MIN_MS = 800 · V250_PARTIAL_MIN_DIFF = 2',
      'var V250_PARTIAL_MIN_MS = 800;' in html and 'var V250_PARTIAL_MIN_DIFF = 2;' in html)
feed = js_fun(html, 'v250PartialFeed')
send = js_fun(html, 'v250PartialSend')
check('v250PartialFeed — 정리(clean) · 2자 미만/from==to/busy/pending/차이 2자 미만 건너뜀 · 800ms 꼬리 타이머 · 최신 텍스트 v250PartialNext',
      'v250PartialClean(text)' in feed and 'if(v250PartialBusy) return false;' in feed
      and 'if(!v250PartialDiffOk(v250PartialLastSrc, t)) return false;' in feed
      and 'v250PartialNext = { text: t, from: from, to: to };' in feed
      and 'var wait = V250_PARTIAL_MIN_MS - (now - v250PartialLastAt);' in feed
      and 'if(v250PartialPending) return false;' in feed
      and 'setTimeout(function(){' in feed)
check('v250PartialSend — translateQ(t, from, to, true) 재사용 · 진행 중/busy 가드 · 최소 간격 시각 기록 · 요청 번호(req) · 문장 토큰(tok) 검사',
      'p = translateQ(t, from, to, true);' in send and 'v250PartialPending = true;' in send
      and 'v250PartialLastAt = v250PartialNow();' in send and 'v250PartialLastSrc = t;' in send
      and 'var tok = v250PartialToken, req = ++v250PartialReq;' in send
      and 'if(tok !== v250PartialToken) return;' in send and 'if(req !== v250PartialReq) return;' in send
      and 'if(v250PartialBusy) return;' in send and 'v250PartialShow(tx);' in send)
check('v250PartialSend 오류는 조용히 무시 (pending 해제만) — 최종 번역 경로가 오류를 처리',
      'if(req === v250PartialReq) v250PartialPending = false;   // 오류는 조용히 무시' in send)
show = js_fun(html, 'v250PartialShow')
check('v250PartialShow — out 에 v250preview 클래스 + \"번역 …\" 미리보기 · pushRecent/last/speakText/showEnglish 를 부르지 않는다',
      "el.classList.add('v250preview')" in show and "v250PartialPreview = tr + ' …';" in show
      and all(x not in show for x in ['pushRecent', 'speakText', 'showEnglish', 'last.']))
check('CSS — .out.v250preview 기울임 + 흐림', '.out.v250preview{opacity:.62;font-style:italic;font-weight:700}' in html)
check('v250PartialFinalStart — busy=true · Cancel(토큰+1·타이머 정리·미리보기 제거) · FinalDone — busy=false',
      'v250PartialBusy = true;\n    v250PartialLastAt = 0;\n    v250PartialCancel();' in js_fun(html, 'v250PartialFinalStart')
      and 'v250PartialBusy = false;\n    v250PartialLastSrc = \'\';' in js_fun(html, 'v250PartialFinalDone'))
stoprec = js_fun(html, 'stopRecog')
check('stopRecog — 인식기를 끊으면 v250PartialCancel()', 'v250PartialCancel()' in stoprec)
tr_fn = js_fun(html, 'translate')
check('translate() — 정식 번역 시작 때 v250PartialFinalStart() · 빈 입력이면 Reset',
      'v250PartialFinalStart()' in tr_fn and 'v250PartialReset(\'empty\')' in tr_fn
      and tr_fn.find('v250PartialFinalStart') < tr_fn.find("if(!rawQ)"))
rt_fn = js_fun(html, 'runTranslate')
check('runTranslate — then/catch 마다 v250PartialFinalDone()', rt_fn.count('v250PartialFinalDone') >= 2)
sl = js_fun(html, 'startListen')
check('startListen onresult — 🔒 켜놓기(isLocked) && interim.trim() 일 때만 v250PartialFeed(curTxt, pFrom250, pTo250) · tgt 방향은 finishListenTranslation 과 같은 규칙',
      'if(isLocked && interim.trim() && curTxt){' in sl and 'v250PartialFeed(curTxt, pFrom250, pTo250);' in sl
      and "pFrom250 = bottomLang();" in sl and 'pTo250 = resolvedTarget(pFrom250);' in sl)
flt = js_fun(html, 'finishListenTranslation')
check('finishListenTranslation — 시작 때 v250PartialCancel · tgt 경로는 polishSpeech 전에 FinalStart · turnToTop then/catch 에 FinalDone',
      flt.find('v250PartialCancel()') > 0 and flt.find('v250PartialCancel()') < flt.find('if(w === \'tgt\')')
      and 'v250PartialFinalStart()' in flt and flt.count('v250PartialFinalDone()') >= 2)
dg = cut('function dialogStart(keepText){', 'function dialogHandle(q){', html)
check('dialogStart onresult — 조각(interim)이 오고 최종이 아닐 때 v250PartialFeed(input.value, listenLang, dialogOther(listenLang))',
      'if(interim.trim() && !finalTxt.trim()) v250PartialFeed(input.value, listenLang, dialogOther(listenLang));' in dg)
dh = cut('function dialogHandle(q){', 'function stopDialog(){', html)
check('dialogHandle runTurn — 정식 번역 전 FinalStart · then/catch FinalDone · 에코/반복 폐기 시 Cancel',
      'translateQ(say, from, to, true, function(upTxt){' in dh
      and dh.find('v250PartialFinalStart()') < dh.find('translateQ(say, from, to, true')
      and dh.count('v250PartialFinalDone()') >= 2 and dh.count('v250PartialCancel()') >= 2)
check('stopDialog — v250PartialReset',
      'v250PartialReset(\'dialog-stop\')' in cut('function stopDialog(){', 'dialogBtn.addEventListener', html))
ear = js_fun(html, 'v221EarListen')
check('v221EarListen — 새 턴마다 Reset · finalTxt 오면 Cancel · interim 조각마다 v251EarDir(v221Pair) 로 from/to 정해 v250PartialFeed',
      'v250PartialReset(\'ear-turn\')' in ear and 'if(typeof v250PartialCancel === \'function\') v250PartialCancel();' in ear
      and 'var pPair250 = v221Pair(), pDir250 = v251EarDir(pTxt250, pPair250);' in ear
      and 'v250PartialFeed(pTxt250, pDir250.from, pDir250.to);' in ear)
ec = js_fun(html, 'v221EarCommit')
check('v221EarCommit — 정식 translateQ 전에 FinalStart · then/reject/throw 모두 FinalDone',
      ec.find('v250PartialFinalStart()') > 0 and ec.find('v250PartialFinalStart()') < ec.find('p = trFn ? trFn()')
      and ec.count('v250PartialFinalDone()') >= 3)
check('v221EarStop — v250PartialReset', 'v250PartialReset(\'ear-stop\')' in js_fun(html, 'v221EarStop'))
bt_js = js_fun(html, 'v250OnBtState')
check('v250OnBtState — 통화 일시정지 해제 · 미리 번역 reset · 이어폰 모드면 타이머/인식기 정리 · v248EarTouch · v221EarKick(300) · OFF 면 false',
      'v237EarPausedByCall = false' in bt_js and 'v250PartialReset(\'bt\')' in bt_js
      and 'if(typeof v221EarOn === \'undefined\' || !v221EarOn) return false;' in bt_js
      and 'v221EarStopTimers()' in bt_js and 'v221EarStopRecog()' in bt_js
      and 'v248EarTouch()' in bt_js and 'v221EarKick(300)' in bt_js)
check('btState 이벤트 배선 — window.__jbOn(\'btState\', v250OnBtState) + android:btState 폴백',
      "window.__jbOn('btState', v250OnBtState)" in html and "addEventListener('android:btState'" in html)
check('window.jb250 공개 훅 — feed/send/cancel/finalStart/finalDone/onBtState 등',
      'window.jb250 = {' in html and 'onBtState:v250OnBtState };' in html and 'window.jb250OnBtState = v250OnBtState;' in html)

# ======================================================================
print('\n[④ quickjs — 실시간 중간 번역 쓰로틀·최신만·최종이 미리보기를 덮는다 · btState]')
# ======================================================================
V250_FNS = ['v250PartialNow', 'v250PartialClean', 'v250PartialOut', 'v250PartialClearPreview',
            'v250PartialCancel', 'v250PartialReset', 'v250PartialFinalStart', 'v250PartialFinalDone',
            'v250PartialShow', 'v250PartialDiffOk', 'v250PartialFeed', 'v250PartialSend', 'v250OnBtState']
V250_JS = '\n'.join(js_fun(html, fn) for fn in V250_FNS) + '\n'
V250_VARS = '''var V250_PARTIAL_MIN_MS = 800;
var V250_PARTIAL_MIN_DIFF = 2;
var v250PartialToken = 0, v250PartialReq = 0, v250PartialPending = false, v250PartialLastAt = 0;
var v250PartialLastSrc = '', v250PartialTimer = null, v250PartialNext = null, v250PartialBusy = false, v250PartialPreview = '';
var v221EarOn = false, v237EarPausedByCall = false;
var __calls = [];
var v221EarStopTimers = function(){ __calls.push('timers'); };
var v221EarStopRecog = function(){ __calls.push('stoprecog'); };
var v221EarKick = function(ms){ __calls.push('kick:' + ms); return true; };
var v248EarTouch = function(){ __calls.push('touch'); };
'''
HARNESS = r'''
var __now = 9000000;
var Date = { now: function(){ return __now; } };
var __timers = [], __tid = 0;
function setTimeout(fn, ms){ var id = ++__tid; __timers.push({ id:id, at:__now + (ms || 0), fn:fn }); return id; }
function clearTimeout(id){ for(var i = 0; i < __timers.length; i++){ if(__timers[i].id === id){ __timers.splice(i, 1); return; } } }
function __advance(ms){
  __now += ms;
  var guard = 0;
  while(guard++ < 20){
    var pick = -1;
    for(var i = 0; i < __timers.length; i++){ if(__timers[i].at <= __now){ if(pick < 0 || __timers[i].at < __timers[pick].at) pick = i; } }
    if(pick < 0) break;
    var t = __timers.splice(pick, 1)[0];
    t.fn();
  }
}
var __outClasses = {};
var out = { textContent:'', classList: {
  add: function(c){ __outClasses[c] = 1; },
  remove: function(c){ delete __outClasses[c]; },
  contains: function(c){ return !!__outClasses[c]; } } };
var __reqs = [];
function translateQ(text, from, to, allowAi){
  var r = { text:text, from:from, to:to, ai:allowAi, ok:null, bad:null };
  r.then = function(ok, bad){ r.ok = ok; r.bad = bad; return r; };
  __reqs.push(r);
  return r;
}
var __logs = [];
var console = { log: function(s){ __logs.push(String(s)); } };
var __resetCalls = [];
function __reqCount(){ return __reqs.length; }
'''
TESTS = r'''
var o = {};
o.cleanSpaces = v250PartialClean('  hello   world \n ');
o.diffSame = v250PartialDiffOk('hello', 'hello');
o.diff1 = v250PartialDiffOk('hello', 'hello!');
o.diff2 = v250PartialDiffOk('hello', 'hello!!');
o.diffEmpty = v250PartialDiffOk('', 'hi');

/* 1) 첫 요청 — 바로 나간다 */
o.feed1 = v250PartialFeed('Hello there', 'en', 'ko');
o.req1 = __reqCount();
o.outBefore = out.textContent;
__reqs[0].ok('안녕하세요');
o.outAfter = out.textContent;
o.clsAfter = out.classList.contains('v250preview');
o.previewVal = v250PartialPreview;

/* 2) 같은 글자 — 건너뛴다 */
o.same = v250PartialFeed('Hello there', 'en', 'ko');
o.reqSame = __reqCount();

/* 3) 1자 차이 — 건너뛴다 (2자 미만) */
o.oneChar = v250PartialFeed('Hello theres', 'en', 'ko');
o.reqOne = __reqCount();

/* 4) 2자 이상 바뀜 · 800ms 전 → 꼬리 타이머 예약, 바로 보내지 않는다 */
o.throttled = v250PartialFeed('Hello there!!', 'en', 'ko');
o.reqThrottledNow = __reqCount();
o.timerPending = (v250PartialTimer != null);
/* 그사이 더 새 글자가 오면 최신만 남긴다 */
o.throttled2 = v250PartialFeed('Hello there friend', 'en', 'ko');
o.reqStill = __reqCount();
__advance(799);
o.reqAt799 = __reqCount();
__advance(1);
o.reqAt800 = __reqCount();
o.req2Text = (__reqs.length > 1) ? __reqs[1].text : '';
o.req2Ai = (__reqs.length > 1) ? __reqs[1].ai : null;
/* 진행 중(pending)에 또 들어오면 건너뛴다 */
__advance(900);
o.whilePending = v250PartialFeed('Hello there friend again', 'en', 'ko');
o.reqWhilePending = __reqCount();
/* 최신만 — req2 해결 → 미리보기 갱신 */
__reqs[1].ok('안녕하세요 친구');
o.out2 = out.textContent;
o.pendingAfter = v250PartialPending;

/* 5) 문장 확정(FinalStart) — 미리보기 제거 · 늦게 온 미리 번역은 버려진다 */
__advance(900);
o.feed3 = v250PartialFeed('Hello there friend again!!', 'en', 'ko');
o.req3 = __reqCount();
o.previewBeforeFinal = out.textContent + '|' + out.classList.contains('v250preview');
v250PartialFinalStart();
o.busy = v250PartialBusy;
o.previewAfterFinal = out.textContent;
o.clsAfterFinal = out.classList.contains('v250preview');
__reqs[2].ok('늦게 온 미리 번역');
o.outAfterLate = out.textContent;
o.clsAfterLate = out.classList.contains('v250preview');
/* 정식 번역 진행 중(busy)에는 미리 번역을 보내지 않는다 */
o.feedBusy = v250PartialFeed('Another sentence', 'en', 'ko');
o.reqBusy = __reqCount();
v250PartialFinalDone();
o.busyAfterDone = v250PartialBusy;

/* 6) 확정 뒤 새 문장 — 다시 된다 · 오류는 조용히 */
__now += 1000;
o.feed4 = v250PartialFeed('Good morning', 'en', 'ko');
o.req4 = __reqCount();
__reqs[3].bad(new Error('x'));
o.pendingAfterErr = v250PartialPending;
o.outAfterErr = out.textContent;

/* 7) btState 이벤트 */
v221EarOn = false;
o.btOffNoEar = v250OnBtState({ on:false });
o.callsNoEar = __calls.slice();
v221EarOn = true; v237EarPausedByCall = true;
o.btOnEar = v250OnBtState({ on:true });
o.callsEar = __calls.slice();
o.pausedCleared = (v237EarPausedByCall === false);

JSON.stringify(o);
'''
try:
    ctx = quickjs.Context()
    ctx.eval(HARNESS)
    ctx.eval(V250_VARS)
    ctx.eval(V250_JS)
    o = json.loads(ctx.eval(TESTS))
    check('quickjs: clean(공백 정리) · diffOk — 같으면 false · 1자 차이 false · 2자 차이 true · 빈 이전이면 true',
          o.get('cleanSpaces') == 'hello world' and o.get('diffSame') is False and o.get('diff1') is False
          and o.get('diff2') is True and o.get('diffEmpty') is True,
          str([o.get('cleanSpaces'), o.get('diffSame'), o.get('diff1'), o.get('diff2')]))
    check('quickjs: 첫 조각 → translateQ 1번 · 응답 전에는 out 그대로 · 응답 오면 out=\"안녕하세요 …\" + v250preview',
          o.get('feed1') is True and o.get('req1') == 1 and o.get('outBefore') == ''
          and o.get('outAfter') == '안녕하세요 …' and o.get('clsAfter') is True and o.get('previewVal') == '안녕하세요 …',
          str([o.get('outAfter'), o.get('clsAfter')]))
    check('quickjs: 같은 글자·1자 차이는 건너뜀 (요청 수 그대로)',
          o.get('same') is False and o.get('reqSame') == 1 and o.get('oneChar') is False and o.get('reqOne') == 1)
    check('quickjs: 800ms 쓰로틀 — 바로 안 보내고 꼬리 타이머 · 그사이 최신 글자만 기억 · 799ms엔 0 · 800ms에 1번(최신 텍스트 · allowAi=true)',
          o.get('throttled') is False and o.get('reqThrottledNow') == 1 and o.get('timerPending') is True
          and o.get('reqStill') == 1 and o.get('reqAt799') == 1 and o.get('reqAt800') == 2
          and o.get('req2Text') == 'Hello there friend' and o.get('req2Ai') is True,
          str([o.get('reqAt799'), o.get('reqAt800'), o.get('req2Text')]))
    check('quickjs: 요청 진행 중(pending)이면 새 미리 번역을 보내지 않는다', o.get('whilePending') is False and o.get('reqWhilePending') == 2)
    check('quickjs: 최신 응답만 반영 — out=\"안녕하세요 친구 …\" · pending 해제',
          o.get('out2') == '안녕하세요 친구 …' and o.get('pendingAfter') is False, str(o.get('out2')))
    check('quickjs: 정식 번역 시작(FinalStart) — busy=true · v250preview 제거 · … 제거 · 늦게 온 미리 번역 응답은 out 을 덮지 못한다',
          o.get('feed3') is True and o.get('req3') == 3 and o.get('busy') is True
          and '…|true' in o.get('previewBeforeFinal', '')
          and o.get('clsAfterFinal') is False and o.get('previewAfterFinal') == '안녕하세요 친구'
          and '늦게 온' not in o.get('outAfterLate', '') and o.get('outAfterLate') == '안녕하세요 친구'
          and o.get('clsAfterLate') is False,
          str([o.get('previewBeforeFinal'), '->', o.get('previewAfterFinal'), o.get('outAfterLate')]))
    check('quickjs: 정식 번역 진행 중(busy)에는 미리 번역 안 함 · FinalDone 뒤 busy=false',
          o.get('feedBusy') is False and o.get('reqBusy') == 3 and o.get('busyAfterDone') is False)
    check('quickjs: 확정 뒤 새 문장은 다시 미리 번역 · 오류(reject)는 조용히 무시하고 pending 해제',
          o.get('feed4') is True and o.get('req4') == 4 and o.get('pendingAfterErr') is False)
    check('quickjs: btState — 이어폰 모드가 꺼져 있으면 리셋만(null 아님) · 켜져 있으면 pausedByCall 해제 + timers/stoprecog/touch/kick:300',
          o.get('btOffNoEar') is False and o.get('btOnEar') is True and o.get('pausedCleared') is True
          and o.get('callsEar')[-4:] == ['timers', 'stoprecog', 'touch', 'kick:300'],
          str(o.get('callsEar')))
except Exception as e:
    check('quickjs: 실시간 중간 번역 · btState 실행', False, str(e)[:300])

# v250 업그레이드 헬퍼 quickjs
try:
    c3 = quickjs.Context()
    c3.eval('''
var __lc = {}, __last = { q:'a', text:'기기 번역', to:'ko' };
var out = { textContent:'기기 번역', classList:{ add:function(c){__lc[c]=1;}, remove:function(c){delete __lc[c];} } };
var input = { value:'기기 번역2' };
var __grows = 0;
function autoGrow(){ __grows++; }
var last = __last;
''')
    c3.eval(js_fun(html, 'v250UpgradeOut'))
    c3.eval(js_fun(html, 'v250UpgradeInput'))
    c3.eval('''
var __o = {};
__o.same = v250UpgradeOut('기기 번역', '기기 번역');
__o.diff = v250UpgradeOut('기기 번역', '구글 번역');
__o.outNow = out.textContent;
__o.lastNow = last.text;
__o.stale = v250UpgradeOut('기기 번역', '더 늦은 번역');
__o.outAfterStale = out.textContent;
__o.empty = v250UpgradeOut('구글 번역', '   ');
__o.inStale = v250UpgradeInput('다른 글', '새 번역');
__o.inputNow = input.value;
__o.inOk = v250UpgradeInput('기기 번역2', '구글 번역2');
__o.inputAfter = input.value;
__o.grows = __grows;
JSON.stringify(__o);
''')
    o3 = json.loads(c3.eval('JSON.stringify(__o)'))
    check('quickjs: v250UpgradeOut — 같은 번역은 false · 다른 번역이면 out·last.text 바꿈 · 이미 바뀐 뒤 늦은 업그레이드는 무시 · 빈 값 무시',
          o3.get('same') is False and o3.get('diff') is True and o3.get('outNow') == '구글 번역'
          and o3.get('lastNow') == '구글 번역' and o3.get('stale') is False and o3.get('outAfterStale') == '구글 번역'
          and o3.get('empty') is False, str(o3))
    check('quickjs: v250UpgradeInput — 입력칸이 다르면 무시 · 같으면 바꾸고 autoGrow',
          o3.get('inStale') is False and o3.get('inputNow') == '기기 번역2' and o3.get('inOk') is True
          and o3.get('inputAfter') == '구글 번역2' and o3.get('grows') == 1, str(o3))
except Exception as e:
    check('quickjs: v250UpgradeOut/Input 실행', False, str(e)[:300])

# ======================================================================
print('\n결과: %d개 검사 중 %d개 실패' % (checks[0], len(fails)))
if fails:
    print('FAILED: ' + ', '.join(fails))
    sys.exit(1)
print('ALL PASS')
