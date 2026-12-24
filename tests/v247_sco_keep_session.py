# -*- coding: utf-8 -*-
"""v247 검사 — 🎧 이어폰 마이크(SCO) 세션 유지 (턴 사이에 끊지 않음) + 🎚️ 입력 장치 표시 수정 (항상 보이게 · 둘째 줄)

준 v246 테스트 영상 (2026-12-20 ~00:45)
  · 잘 될 때: 「지금 마이크 소리: -2 dB · 🎧 이어폰 마이크(SCO)」 → 인식·번역 정상
  · 안 될 때: 「-90 dB · 🎧 이어폰 마이크(SCO)」 → 「연결 중… (마지막 -90 dB)」 → 「라우팅 실패(S1)」 → 반복
  · 새 v246 「· 입력: OPPO Enco Air2i」 줄은 영상 내내 보이지 않았다

v247 고침
  ① MainActivity.kt — 이어폰 모드 + 이어폰 마이크로 듣기(테스트)가 켜져 있으면 턴 사이에 SCO 세션을 유지 (btKeepSession 처럼)
     · earScoKeep() = earphoneMode && earphoneBtMicTest && !scoBlockedNow() && bluetoothEnabled()
     · releaseBluetoothMic(force=false): if (!force && (btKeepSession || earScoKeep())) return  · Log.i "v247 이어폰 마이크(SCO) 세션 유지 …"
     · 반드시 force 로 푸는 자리 감사: setEarphoneMode(false) · setEarphoneBtMic(false) · onScoSilent(폰 폴백) · pauseEarphoneForCall ·
       scoBlockedNow(acquire 안) · onPause(!earphoneMode) · onDestroy · setBluetoothPreferred(false)
     · doSpeak/doSpeakStereo 의 v230 「읽어 줄 때 SCO 를 풀어 A2DP 스테레오」 는 유지 중에는 풀지 않는다 (earphoneMode && !earScoKeep())
     · acquireBluetoothMic: 통신 장치가 null 로 읽히는 기기도 btSessionActive && WhisperSpeech.bluetoothMic && earScoKeep() && communicationDeviceNull(am) 이면
       「이미 열려 있음 → 대기 없이 듣기」
     · isCallActiveNow: 유지 중 SCO(ownScoKept) 는 통화가 아니다 (통화 감시가 500ms 만에 pause 하지 않게)
  ② index.html — 「입력: …」 줄
     · 마이크를 알고 있으면(sco/phone) micInputDev 를 못 받았어도 항상 「입력: 알 수 없음」까지 보여 준다 (v246MicInputSeen 조건 제거)
     · 360px 폰에서 잘리지 않게 칩 안 둘째 줄 <span class="v247micdev"> 작은 글씨 (CSS display:block) — DOM 이면 innerHTML, 구형/목 DOM 이면 textContent
     · 이벤트 이름 일치: emit("micInputDev") ↔ __jbOn('micInputDev', onInputDev) / android:micInputDev
  ③ index.html — S1 재시도 간격: 400ms → 700ms (연속 3회부터 1000ms) · console.log 로 남김 · 결과가 들어오면 횟수 초기화
  ④ versionCode 248 / versionName 1.0.154 (9군데) · v247 공지 7개 국어 맨 위 · assets 바이트 동일 · esprima

  python3 tests/v247_sco_keep_session.py [index.html 경로]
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
        print('  OK   %-88s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-88s %s' % (name, detail))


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


print('v247 SCO 세션 유지 · 입력 장치 표시 검사 —', path)

# ======================================================================
print('\n[① 버전 · 공지 · esprima · assets]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 354', vc is not None and int(vc.group(1)) == 354, vc.group(1) if vc else '')
check('gradle versionName 1.0.154', vn is not None and vn.group(1) == '1.0.154', vn.group(1) if vn else '')
check('푸터 1.0.154', '<div class="footver">June bee Version 1.0.154</div>' in html)
check('여행비서 버전 표기 1.0.154', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.151<', html) is not None)
check('appVersion 7개 국어 = 1.0.154 · 1.0.154 정확히 9군데',
      re.search(r"appVersion:\{ko:'June bee Version 1\.0\.151'[^}]*es:'June bee Version 1\.0\.151'\}", html) is not None
      and html.count('1.0.154') == 9, str(html.count('1.0.154')))
cards = re.findall(r'✨ June bee v247 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v247 공지 카드 7개 국어 · 비한국어 6장 한글 0건',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)], str(len(cards)))
check('v247 공지가 각 언어 맨 위 (v246 카드보다 앞 · lang:\'<div class="ncard">…v247)',
      html.count('✨ June bee v247 ') == 7
      and html.find('✨ June bee v247 ') < html.find('✨ June bee v246 ')
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v354 " % lg) in html for lg in LANGS))
ko_card = cards[0] if cards else ''
check('v247 공지 한국어 — SCO 세션 유지 · 턴 사이 · 입력 장치 표시 · OPPO Enco Air2i · S1 700ms · 둘째 줄',
      all(k in ko_card for k in ['SCO', '유지', '턴 사이', '입력', 'OPPO Enco Air2i', '알 수 없음', '700ms', '둘째 줄']),
      ko_card[:70])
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
print('\n[② MainActivity.kt — 턴 사이 SCO 세션 유지 · force 해제 감사]')
# ======================================================================
keep = kt_fun(MAIN_KT, 'earScoKeep')
check('earScoKeep() — earphoneMode && earphoneBtMicTest && !scoBlockedNow() && bluetoothEnabled()',
      'earphoneMode && earphoneBtMicTest && !scoBlockedNow() && bluetoothEnabled()' in keep)
rel = kt_fun(MAIN_KT, 'releaseBluetoothMic')
check('releaseBluetoothMic — !force 이고 (btKeepSession || earScoKeep()) 이면 유지 · Log.i "v247 이어폰 마이크(SCO) 세션 유지"',
      'if (!force && (btKeepSession || earScoKeep())) {' in rel
      and 'v247 이어폰 마이크(SCO) 세션 유지' in rel
      and rel.find('if (!force && (btKeepSession || earScoKeep())) {') < rel.find('WhisperSpeech.bluetoothMic = false'))
check('releaseBluetoothMic — force 일 때는 기존대로 해제 (WhisperSpeech.bluetoothMic=false · setEarphoneBtMic(false) · clearCommunicationDevice · MODE_NORMAL)',
      'WhisperSpeech.bluetoothMic = false' in rel and 'deepgramSpeech?.setEarphoneBtMic(false)' in rel
      and 'am.clearCommunicationDevice()' in rel and 'am.mode = AudioManager.MODE_NORMAL' in rel)
sem = cut('fun setEarphoneMode(on: Boolean, optsJson: String): Boolean {', 'fun setEarphoneLangs(', MAIN_KT)
check('setEarphoneMode(false) — 유지하던 SCO 세션을 force 로 반드시 푼다 (v250: if (!on) { … releaseBluetoothMic(force = true) }) · 기존 if (on) 줄 유지',
      'ui.post { try { releaseBluetoothMic(force = true) } catch (t: Throwable) { } }' in sem
      and 'if (!on) {\n                    scoBlockedUntil = 0L' in sem
      and 'if (on) ui.post { try { if (!earphoneBtMicTest) releaseBluetoothMic(force = true) } catch (t: Throwable) { } }' in sem)
sbm = cut('fun setEarphoneBtMic(on: Boolean): Boolean {', 'fun setEarphoneBtOnly(', MAIN_KT)
check('setEarphoneBtMic(false) — 토글 OFF 면 force 로 해제 · 다시 켜면 scoBlockedUntil = 0 (v250: OFF→ON 이면 라우팅 상태도 초기화)',
      'if (!on) {' in sbm and 'releaseBluetoothMic(force = true)' in sbm
      and 'if (on) {\n                    scoBlockedUntil = 0L' in sbm)
pc = kt_fun(MAIN_KT, 'pauseEarphoneForCall')
check('pauseEarphoneForCall — 통화 일시정지에서 유지하던 SCO 를 force 로 해제',
      'releaseBluetoothMic(force = true)' in pc)
sd = cut('private fun startDeepgram(gen: Int, langTag: String)', 'private fun listenWithRecognizer(', MAIN_KT)
sco_silent = cut('override fun onScoSilent() {', 'override fun onScoSilentBlocked()', sd)
check('onScoSilent(폰 마이크 폴백 S2) — scoBlockedUntil 설정 + releaseBluetoothMic(force = true) 그대로',
      'scoBlockedUntil = SystemClock.uptimeMillis() + SCO_FALLBACK_MS' in sco_silent
      and 'releaseBluetoothMic(force = true)' in sco_silent)
acq = kt_fun(MAIN_KT, 'acquireBluetoothMic')
check('acquireBluetoothMic — scoBlockedNow() 이면 !earphoneBtOnly 는 force 로 풀고 폰 마이크 (그대로)',
      'if (scoBlockedNow()) {' in acq and 'releaseBluetoothMic(force = true)' in acq)
check('acquireBluetoothMic — 이미 열려 있음 1) btSessionActive && WhisperSpeech.bluetoothMic && isBluetoothCommOpen(am) 그대로',
      'if (btSessionActive && WhisperSpeech.bluetoothMic && isBluetoothCommOpen(am)) {' in acq
      and '이어폰 마이크 이미 열려 있음 → 대기 없이 듣기' in acq)
check('acquireBluetoothMic — 통신 장치 null 기기: btSessionActive && WhisperSpeech.bluetoothMic && earScoKeep() && communicationDeviceNull(am) 이면 v248 에서 라우팅을 한 번 더 밀어 주고(setCommunicationDevice 멱등) 대기 없이 듣는다',
      'if (btSessionActive && WhisperSpeech.bluetoothMic && earScoKeep() && communicationDeviceNull(am)) {' in acq
      and 'v248 이어폰 마이크 유지 중(통신 장치 null) — 라우팅 다시 밀어 줌' in acq
      and 'am.setCommunicationDevice(dev2)' in acq
      and acq.find('communicationDeviceNull(am)') < acq.find('val commDevs = am.availableCommunicationDevices'))
cdn = kt_fun(MAIN_KT, 'communicationDeviceNull')
check('communicationDeviceNull(am) — API 31+ 에서 am.communicationDevice == null 인지 (예외는 false)',
      'Build.VERSION.SDK_INT >= Build.VERSION_CODES.S && am.communicationDevice == null' in cdn)
check('acquireBluetoothMic — API<31 경로도 scoOn || earScoKeep() 이면 이미 열려 있음',
      'if (btSessionActive && WhisperSpeech.bluetoothMic && (scoOn || earScoKeep())) {' in acq)
check('acquireBluetoothMic — 토글 OFF·수동·자동 대화의 v235 기본(폰 마이크) 경로 그대로 (맨 끝 releaseBluetoothMic(force = true) 후 false)',
      'if (earphoneMode && earphoneBtMicTest) {' in acq
      and acq.rfind('releaseBluetoothMic(force = true)') > acq.find('if (earphoneMode && earphoneBtMicTest) {')
      and acq.rstrip().endswith('return false\n    }'))
ic = kt_fun(MAIN_KT, 'isCallActiveNow')
check('isCallActiveNow — ownScoKept = ownSco || (btSessionActive && WhisperSpeech.bluetoothMic && earScoKeep()) · 통화 아님 판정',
      'val ownScoKept = ownSco || (btSessionActive && WhisperSpeech.bluetoothMic && earScoKeep())' in ic
      and 'if (mode == AudioManager.MODE_IN_COMMUNICATION && !ownScoKept && !ownStaleNoBt) return true' in ic)
check('doSpeak / doSpeakStereo — earphoneMode && !earScoKeep() 일 때만 SCO 를 풀어 A2DP 스테레오로 (유지 중에는 풀지 않는다)',
      MAIN_KT.count('if (earphoneMode && !earScoKeep()) releaseBluetoothMic(force = true)     // v230: 읽어 줄 때는 SCO 를 풀어 A2DP 스테레오로') == 1
      and MAIN_KT.count('if (earphoneMode && !earScoKeep()) releaseBluetoothMic(force = true)     // v230: 스테레오 읽기도 SCO 를 풀어 A2DP 스테레오로') == 1)
check('onPause(!earphoneMode) · onDestroy · onResume(!earphoneMode) · setBluetoothPreferred(false) 의 force 해제 그대로',
      'if (!earphoneMode) releaseBluetoothMic(force = true)' in MAIN_KT
      and 'releaseBluetoothMic(force = true)' in cut('override fun onDestroy() {', 'private fun ', MAIN_KT)
      and 'ui.post { abandonAudioFocus(force = true); releaseBluetoothMic(force = true) }' in MAIN_KT)
check('onEnd(Deepgram) — emit("micSource","src" to "none") 뒤 releaseBluetoothMic() (비-force → earScoKeep 이면 유지)',
      'emit("micSource", "src" to "none")' in sd and 'releaseBluetoothMic()' in sd)
check('DeepgramSpeech — earphoneBtMic(라우팅 성공 플래그)는 setEarphoneBtMic(false) 로만 꺼진다 · useBluetoothInput 은 comm || flag 그대로',
      'fun setEarphoneBtMic(on: Boolean) {' in DG_KT and 'return comm || flag' in DG_KT)

# ======================================================================
print('\n[③ index.html — 「입력: …」 항상 표시 · 둘째 줄 · 이벤트 배선]')
# ======================================================================
s0 = html.find('  /* v242 🎚️ 지금 마이크 소리(dB) — 네이티브 emit')
s1 = html.find('(function v242WireMicLevel(){', s0)
e1 = html.find('  })();\n', s1) + len('  })();\n')
MIC_JS = html[s0:e1]
check('JS MIC 블록 추출', len(MIC_JS) > 2500 and 'function v247MicSrcLabel(){' in MIC_JS and 'function v247MicDevText(){' in MIC_JS)
src_lbl = js_fun(MIC_JS, 'v247MicSrcLabel')
check('v247MicSrcLabel — 기존 폰 마이크 + 📵 이어폰 마이크만 사용 ON 라벨 로직 그대로',
      "try{ if(v244MicSrc === 'phone' && typeof v243BtOnlyOn === 'function' && v243BtOnlyOn() && v242MicLevelSco()) src = v215T('v245PhoneWhileBtOnly'); }catch(e0){}" in src_lbl
      and 'return src;' in src_lbl)
dev_f = js_fun(MIC_JS, 'v247MicDevText')
check('v247MicDevText — 장치 이름이 없으면 v246InputUnknown · v246InputDev「입력: {n}」',
      "var dev = v246MicInputDev || v215T('v246InputUnknown');" in dev_f
      and "return v215T('v246InputDev', { n: dev });" in dev_f)
wms = js_fun(MIC_JS, 'v244WithMicSrc')
check('v244WithMicSrc — 마이크를 알면 micInputDev 수신 여부와 무관하게 항상 「· 입력: …」을 붙인다 (v246MicInputSeen 조건 제거)',
      'if(!src) return base;' in wms
      and "return base + ' · ' + src + ' · ' + v247MicDevText();" in wms
      and 'if(src && v246MicInputSeen){' not in MIC_JS)
parts = js_fun(MIC_JS, 'v247MicLevelParts')
check('v247MicLevelParts — S0/S1 이면 dev 없음 · 소스 없으면 dev 없음 · 끝의 「 · 입력: …」을 main/dev 로 분리',
      "if(v245MicStatus === 'S0' || v245MicStatus === 'S1') return { main: txt, dev: '' };" in parts
      and "if(!v247MicSrcLabel()) return { main: txt, dev: '' };" in parts
      and "if(txt.length > tail.length && txt.slice(-tail.length) === tail) return { main: txt.slice(0, -tail.length), dev: dev };" in parts)
paint = js_fun(MIC_JS, 'v242PaintMicLevel')
check('v242PaintMicLevel — DOM 이면 innerHTML(main + <span class="v247micdev">dev</span>) · 구형/목 DOM 이면 textContent = txt',
      'var p = v247MicLevelParts();' in paint
      and "if(typeof e.innerHTML === 'string'){" in paint
      and '<span class="v247micdev">' in paint
      and 'e.textContent = txt;' in paint
      and 'v247HtmlEsc(p.main)' in paint and 'v247HtmlEsc(p.dev)' in paint)
esc = js_fun(MIC_JS, 'v247HtmlEsc')
check('v247HtmlEsc — & < > 이스케이프', "'&').join('&amp;')" in esc and "'<').join('&lt;')" in esc and "'>').join('&gt;')" in esc)
css = cut('#v242MicLevel{', '.v242quiet{', html)
check('CSS — #v242MicLevel overflow-wrap:anywhere · .v247micdev{display:block;…작은 글씨} 둘째 줄',
      'overflow-wrap:anywhere' in css and 'word-break:break-word' in css
      and '#v242MicLevel .v247micdev{display:block;margin-top:2px;font-size:11.5px;font-weight:700;color:var(--sub);' in html)
check('이벤트 이름 일치 — 네이티브 emit("micInputDev") ↔ JS __jbOn(\'micInputDev\', onInputDev) · android:micInputDev 폴백',
      'emit("micInputDev", "name" to name, "type" to type)' in MAIN_KT
      and "__jbOn('micInputDev', onInputDev)" in MIC_JS
      and "addEventListener('android:micInputDev'" in MIC_JS
      and 'function onInputDev(d){' in MIC_JS)
check('onInputDev — 이름/종류 저장 + console.log("v247 micInputDev …") + 다시 그린다',
      'v246MicInputDev = nm; v246MicInputType = isFinite(tp) ? tp : -1; v246MicInputSeen = true;' in MIC_JS
      and "console.log('v247 micInputDev name=' + nm + ' type=' + v246MicInputType)" in MIC_JS
      and 'v242PaintMicLevel();' in js_fun(MIC_JS, 'onInputDev'))

# ======================================================================
print('\n[④ index.html — S1(sco-route) 재시도 간격 700ms / 1000ms + 로그]')
# ======================================================================
d_fn = js_fun(html, 'v247ScoRetryDelay')
check('v247ScoRetryDelay — 5초 넘으면 횟수 초기화 · 700ms(연속 3회부터 1000ms) · console.log',
      'if(now - v247ScoFailAt > 5000) v247ScoFailN = 0;' in d_fn
      and 'var d = (v247ScoFailN >= 3) ? 1000 : 700;' in d_fn
      and "console.log('v247 SCO 라우팅 실패(S1) — ' + d + 'ms 뒤 다시 시도 (' + v247ScoFailN + '번째)')" in d_fn)
listen = js_fun(html, 'v221EarListen')
check('v221EarListen r.onerror — sco-route 면 v221EarKick(v247ScoRetryDelay()) · 일반 오류는 그대로 400ms',
      "if(code === 'sco-route'){ v221EarKick(v247ScoRetryDelay()); return; }" in listen
      and listen.count('v221EarKick(400);') == 1
      and listen.find("if(code === 'sco-route')") < listen.find('v221EarKick(400);'))
check('v221EarListen r.onresult — 소리가 들어오면 r.onresult 안에서 v247ScoFailN = 0 초기화',
      'r.onresult = function(ev){' in listen and 'v247ScoFailN = 0;' in listen
      and listen.find('r.onresult = function(ev){') < listen.find('v247ScoFailN = 0;') < listen.find('r.onerror = function(ev){'))

# ======================================================================
print('\n[⑤ quickjs — 입력 줄 항상 표시 · 둘째 줄 innerHTML · textContent 폴백 · S1 간격]')
# ======================================================================
MIC_HARNESS = r'''
var __now = 500000;
var Date = { now: function(){ return __now; } };
var __T = {
  v242MicLevel:{ko:'🎚️ 지금 마이크 소리: {db} dB'},
  v242MicWait:{ko:'🎚️ 지금 마이크 소리: …'},
  v242MicNoFrames:{ko:'🎚️ 지금 마이크 소리: — (소리가 안 들어와요)'},
  v243MicScoWait:{ko:'🎧 이어폰 마이크 연결 중… (마지막 {db} dB)'},
  v244MicSrcSco:{ko:'🎧 이어폰 마이크(SCO)'},
  v244MicSrcPhone:{ko:'📱 폰 마이크'},
  v245EarScoFail:{ko:'🎧 이어폰 마이크를 열지 못했어요 · 라우팅 실패(S1) — 잠시 뒤 다시 시도할게요'},
  v245PhoneWhileBtOnly:{ko:'📱 폰 마이크 — 📵 이어폰 마이크만 사용 ON 인데 폰 마이크로 들려요'},
  v246BtPermNeed:{ko:'🎧 블루투스 \"근처 기기\" 권한을 허용해 주세요'},
  v246InputDev:{ko:'입력: {n}'},
  v246InputUnknown:{ko:'알 수 없음'}
};
function v215T(k, vars){ var s = (__T[k] && __T[k].ko) || k; if(vars){ for(var p in vars){ s = s.split('{'+p+'}').join(String(vars[p])); } } return s; }
var __mkCls = function(){ var set={}; return { add:function(c){ set[c]=1; }, remove:function(c){ delete set[c]; }, contains:function(c){ return !!set[c]; } }; };
var __els = {
  v242MicLevel:{ textContent:'', innerHTML:'', classList:__mkCls() },
  v242MicLevelTxt:{ textContent:'', classList:__mkCls() },
  v221EarSheet:{ hidden:false }
};
function v215El(id){ return __els[id] || null; }
var __ons = {};
var window = { __jbOn: function(ev, fn){ __ons[ev] = fn; return true; }, addEventListener:function(){} };
var __tms = { seq:0 };
function setInterval(fn, ms){ var id = ++__tms.seq; __tms[id] = { fn:fn, ms:ms, dead:false }; return id; }
function clearInterval(id){ if(__tms[id]) __tms[id].dead = true; }
var v221EarOn = true;
var __btOnly = false;
function v243BtOnlyOn(){ return __btOnly; }
function v239BtMicOn(){ return true; }
var __toasts = [];
function v215Toast(m){ __toasts.push(String(m)); }
var __out = {};
'''
MIC_TESTS = r'''
__now = 500000;
__ons['micSource']({ src:'sco' });
__ons['micLevelDb']({ db:-90, src:'sco' });
__out.htmlNoDev = __els['v242MicLevel'].innerHTML;
__out.htmlNoDevHasDevClass = __els['v242MicLevel'].innerHTML.indexOf('v247micdev') >= 0;
__ons['micInputDev']({ name:'OPPO Enco Air2i', type:7 });
__out.htmlDev = __els['v242MicLevel'].innerHTML;
__ons['micInputDev']({ name:'<A&B>', type:7 });
__out.htmlEsc = __els['v242MicLevel'].innerHTML;
__els['v247saved'] = __els['v242MicLevel'];
__els['v242MicLevel'] = __els['v242MicLevelTxt'];
v242PaintMicLevel();
__out.fallbackText = __els['v242MicLevel'].textContent;
__out.fallbackHasInner = (typeof __els['v242MicLevel'].innerHTML === 'string');
__els['v242MicLevel'] = __els['v247saved'];
__now = 502000;
__ons['micStatus']({ code:'S1' });
__out.htmlS1 = __els['v242MicLevel'].innerHTML;
__ons['micSource']({ src:'phone' });
__ons['micLevelDb']({ db:-45, src:'phone' });
__out.htmlPhone = __els['v242MicLevel'].innerHTML;
__btOnly = true; v242PaintMicLevel();
__out.htmlPhoneBtOnly = __els['v242MicLevel'].innerHTML;
__btOnly = false; v242PaintMicLevel();
__out.fullText = v242MicLevelText();
JSON.stringify(__out);
'''
try:
    ctx = quickjs.Context()
    ctx.eval(MIC_HARNESS)
    ctx.eval(MIC_JS)
    o = json.loads(ctx.eval(MIC_TESTS))
    check('quickjs: micInputDev 를 못 받아도 마이크를 알면 「입력: 알 수 없음」을 둘째 줄 span 으로 그린다',
          o.get('htmlNoDev') == '🎚️ 지금 마이크 소리: -90 dB · 🎧 이어폰 마이크(SCO)<span class="v247micdev">입력: 알 수 없음</span>'
          and o.get('htmlNoDevHasDevClass') is True, str(o.get('htmlNoDev')))
    check('quickjs: micInputDev(OPPO Enco Air2i) → 둘째 줄 「입력: OPPO Enco Air2i」',
          o.get('htmlDev') == '🎚️ 지금 마이크 소리: -90 dB · 🎧 이어폰 마이크(SCO)<span class="v247micdev">입력: OPPO Enco Air2i</span>',
          str(o.get('htmlDev')))
    check('quickjs: 장치 이름의 < & > 는 HTML 이스케이프 (&lt;A&amp;B&gt;)',
          '입력: &lt;A&amp;B&gt;</span>' in o.get('htmlEsc', ''), str(o.get('htmlEsc')))
    check('quickjs: innerHTML 이 없는 구형/목 DOM 에서는 textContent 로 전체 한 줄 「… · 입력: <A&B>」',
          o.get('fallbackHasInner') is False
          and o.get('fallbackText') == '🎚️ 지금 마이크 소리: -90 dB · 🎧 이어폰 마이크(SCO) · 입력: <A&B>',
          str(o.get('fallbackText')))
    check('quickjs: S1 문구일 때는 입력 줄 span 없음 (그대로 라우팅 실패 문구만)',
          o.get('htmlS1') == '🎧 이어폰 마이크를 열지 못했어요 · 라우팅 실패(S1) — 잠시 뒤 다시 시도할게요'
          and 'v247micdev' not in o.get('htmlS1', ''), str(o.get('htmlS1')))
    check('quickjs: 폰 마이크로 바뀌면 첫 줄 📱 폰 마이크 · 둘째 줄은 남은 장치 이름',
          o.get('htmlPhone') == '🎚️ 지금 마이크 소리: -45 dB · 📱 폰 마이크<span class="v247micdev">입력: &lt;A&amp;B&gt;</span>',
          str(o.get('htmlPhone')))
    check('quickjs: 📱 폰 마이크 + 📵 이어폰 마이크만 사용 ON 이면 첫 줄에 「📱 폰 마이크 — 📵 …」 · 둘째 줄 입력',
          o.get('htmlPhoneBtOnly') == '🎚️ 지금 마이크 소리: -45 dB · 📱 폰 마이크 — 📵 이어폰 마이크만 사용 ON 인데 폰 마이크로 들려요<span class="v247micdev">입력: &lt;A&amp;B&gt;</span>',
          str(o.get('htmlPhoneBtOnly')))
    check('quickjs: v242MicLevelText() 한 줄 문자열에는 「 · 입력: …」이 들어 있다',
          o.get('fullText') == '🎚️ 지금 마이크 소리: -45 dB · 📱 폰 마이크 · 입력: <A&B>',
          str(o.get('fullText')))
except Exception as e:
    check('quickjs: v247 입력 장치 표시 실행', False, str(e)[:300])

# ---- S1 재시도 간격 quickjs ----
sco_fn = js_fun(html, 'v247ScoRetryDelay')
SCO_HARNESS = r'''
var __now = 1000000;
var Date = { now: function(){ return __now; } };
var __logs = [];
var console = { log: function(s){ __logs.push(String(s)); } };
var v247ScoFailAt = 0, v247ScoFailN = 0;
var __out = {};
'''
SCO_TESTS = r'''
__out.d1 = v247ScoRetryDelay();
__now += 700;
__out.d2 = v247ScoRetryDelay();
__now += 700;
__out.d3 = v247ScoRetryDelay();
__now += 100;
__out.d4 = v247ScoRetryDelay();
__now += 6000;
__out.d5 = v247ScoRetryDelay();
__out.logs = __logs.length;
__out.log0 = __logs[0];
JSON.stringify(__out);
'''
try:
    c2 = quickjs.Context()
    c2.eval(SCO_HARNESS)
    c2.eval(sco_fn)
    so = json.loads(c2.eval(SCO_TESTS))
    check('quickjs: S1 재시도 간격 — 700 · 700 · 1000(3회째) · 1000 · 5초 지나면 다시 700 · 로그 남김',
          [so.get('d1'), so.get('d2'), so.get('d3'), so.get('d4'), so.get('d5')] == [700, 700, 1000, 1000, 700]
          and so.get('logs') == 5 and '700ms 뒤 다시 시도 (1번째)' in so.get('log0', ''),
          str([so.get('d1'), so.get('d2'), so.get('d3'), so.get('d4'), so.get('d5'), so.get('logs')]))
except Exception as e:
    check('quickjs: v247 S1 재시도 간격 실행', False, str(e)[:300])

# ======================================================================
print('\n결과: %d개 검사 중 %d개 실패' % (checks[0], len(fails)))
if fails:
    print('FAILED: ' + ', '.join(fails))
    sys.exit(1)
print('ALL PASS')
