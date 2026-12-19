# -*- coding: utf-8 -*-
"""v248 검사 — 🎧 v247 회귀 수정: 유지한 이어폰 마이크(SCO) 세션이 0프레임으로 멈춰 「— (소리가 안 들어와요)」에서 안 넘어가던 것
               + 🔒 켜놓기 전용 대기시간 (테스트) 슬라이더 · 🧰 맨 아래 4버튼 원래 크기로

준 제보 (2026-12-20 ~01:12, v247 설치 직후)
  · "소리가 안들어와" → "마이크 소리가 안들어와요 에서 변하질 않아"
  · 01:14 "아니 안되" — 🎧 이어폰 마이크로 듣기 토글 OFF→ON 해도 안 살아남
  · 01:17 맨 아래 4버튼(카메라·낙서장·녹음기·전체 도구) 빨간 동그라미 "여기도 원래되로 줄여줘"
  · 00:51 "이따가 켜놓기모드에만 조절해보게 테스트용 버튼하나 달아줄래? 확인후 나은거 픽스하자"

원인 (v247 회귀)
  · v247 은 이어폰 모드 + 이어폰 마이크로 듣기(테스트)면 턴 사이에 SCO 를 유지했다 (releaseBluetoothMic 비-force early-return).
  · 그런데 다음 턴 acquireBluetoothMic 의 「통신 장치 null 이면 이미 열려 있음」 빠른 길은 setCommunicationDevice 를 아예 다시 부르지 않았고,
    DeepgramSpeech 는 SCO 세션이 프레임 0 으로 돌아도 (n=0 → elapsedMs 0) 끝나지 않았다 — 특히 📵 이어폰 마이크만 사용 ON 이면
    폰 폴백도 없어(scoChecked=true 뒤 무한 대기) 세션이 영영 안 끝났다 → 화면 인식기는 live 로 남아 다음 듣기도 안 걸리고,
    토글 OFF/ON 은 세션을 취소하지 않으니 살아나지 않았다 → dB 줄이 「— (소리가 안 들어와요)」에서 얼어붙음.

v248 고침
  ① DeepgramSpeech.kt — SCO_STALE_MS 4,000L · Callback.onScoStale() · scoWallClockTick: btInput 경로가 4초 동안 프레임 0(scoGotFrame=false, micOnSco)이면
     onScoStale() + streamFail("sco-stale") → 세션이 onError("sco-stale")+onEnd 로 끝난다 (hang 없음 · 폰 폴백(earBtOnly OFF)은 종전 그대로)
  ② MainActivity.kt — onScoStale(): releaseBluetoothMic(force=true) (scoBlockedUntil 은 안 세움 → 다음 턴 cold start 로 SCO 를 처음부터 연다) ·
     onError("sco-stale") 는 구글 인식기(폰 마이크) 로 폴백하지 않고 srError+srFinish ·
     acquireBluetoothMic 통신 장치 null 유지 경로는 setCommunicationDevice(dev2)+kickBluetoothSco 로 라우팅을 멱등하게 다시 밀어 준다
  ③ index.html — v221EarListen r.onerror: sco-stale → 350ms 뒤 다시 듣기 · v248EarTouch/v248EarStuck: 이어폰 루프가 7초 넘게 진전이 없으면
     (v243EarPulse 가 1.5초마다 부름) 인식기를 abort 하고 150ms 뒤 다시 듣는다 (화면 쪽 안전장치)
  ④ 🔒 켜놓기 전용 대기시간 (테스트) — ⚙️ 설정 #v248KeepBox (슬라이더 500~2500 · 프리셋 0.6/0.8/1.0/1.2/1.5초 · 기본 1500ms) · localStorage jb248_keep_silence_v1
     · JS lockWaitMs → v248KeepSilenceMs() (자동 대화 dialogSilenceMs 는 그대로 1,500ms) · startListen 이 AND.setKeepListen(!!isLocked) ·
     clearMicLock/dialogStart 는 false · MainActivity setKeepListen/setKeepSilenceMs → DeepgramSpeech keepMode 세션만 500~2500ms 그대로 (1,500ms 클램프 없음)
  ⑤ 🧰 맨 아래 4버튼 .btbtn — v243 높이 고정(26px)을 풀고 v243 이전 padding(6px 11px · ≤380 6px 7px) 크기로 되돌림
  ⑥ versionCode 248 / versionName 1.0.48 (9군데) · v248 공지 7개 국어 맨 위 · assets 바이트 동일 · esprima

  python3 tests/v248_sco_keep_fix.py [index.html 경로]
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


def nocomment(s):
    s = re.sub(r'/\*.*?\*/', '', s, flags=re.S)
    return re.sub(r'//[^\n]*', '', s)


print('v248 SCO 유지 회귀 수정 · 켜놓기 전용 대기시간 테스트 · 맨 아래 4버튼 검사 —', path)

# ======================================================================
print('\n[① 버전 · 공지 · i18n · esprima · assets]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 248', vc is not None and int(vc.group(1)) == 248, vc.group(1) if vc else '')
check('gradle versionName 1.0.48', vn is not None and vn.group(1) == '1.0.48', vn.group(1) if vn else '')
check('푸터 1.0.48', '<div class="footver">June bee Version 1.0.48</div>' in html)
check('여행비서 버전 표기 1.0.48', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.48<', html) is not None)
check('appVersion 7개 국어 = 1.0.48 · 1.0.48 정확히 9군데',
      re.search(r"appVersion:\{ko:'June bee Version 1\.0\.48'[^}]*es:'June bee Version 1\.0\.48'\}", html) is not None
      and html.count('1.0.48') == 9, str(html.count('1.0.48')))
cards = re.findall(r'✨ June bee v248 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v248 공지 카드 7개 국어 · 비한국어 6장 한글 0건',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)], str(len(cards)))
check('v248 공지가 각 언어 맨 위 (v247 카드보다 앞 · lang:\'<div class="ncard">…v248)',
      html.count('✨ June bee v248 ') == 7
      and html.find('✨ June bee v248 ') < html.find('✨ June bee v247 ')
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v248 " % lg) in html for lg in LANGS))
ko_card = cards[0] if cards else ''
check('v248 공지 한국어 — SCO 멈춤 수정 · 4초 · 7초 · 켜놓기 전용 대기시간 (테스트) · 0.6 · 1.5초 · 맨 아래 4버튼 원래 크기',
      all(k in ko_card for k in ['SCO', '멈춤', '소리가 안 들어와요', '4초', '7초', '켜놓기 전용 대기시간', '0.6', '1.5초', '맨 아래 4버튼', '원래 크기']),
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
print('\n[② DeepgramSpeech.kt — stale 감시(4초 0프레임) · onScoStale · 켜놓기 keepMode]')
# ======================================================================
check('Callback.onScoStale() 기본 구현', 'fun onScoStale() {}' in DG_KT)
check('SCO_STALE_MS = 4_000L · KEEP_ENDPOINT_MIN_MS 500L · MAX 2500L · DEFAULT 1500',
      'private const val SCO_STALE_MS = 4_000L' in DG_KT
      and 'const val KEEP_ENDPOINT_MIN_MS = 500L' in DG_KT and 'const val KEEP_ENDPOINT_MAX_MS = 2500L' in DG_KT
      and 'const val KEEP_ENDPOINT_DEFAULT_MS = 1500' in DG_KT)
tick = kt_fun(DG_KT, 'scoWallClockTick')
check('scoWallClockTick — scoStaleDone && micOnSco && !scoGotFrame && wall >= SCO_STALE_MS → onScoStale() + streamFail("sco-stale")',
      'if (!scoStaleDone && micOnSco && !scoGotFrame && wall >= SCO_STALE_MS) {' in tick
      and 'callback.onScoStale()' in tick and 'streamFail(s, st, "sco-stale", "stale")' in tick
      and tick.find('SCO_STALE_MS') > tick.find('BT_SILENCE_CHECK_MS'))
rs = cut('private fun runSession(s: Session) {', 'private fun bestCandidate(', DG_KT)
check('runSession — scoGotFrame/scoStaleDone 초기화 (!btInput) · btInput 아니면 감시 안 함', 'var scoStaleDone = !btInput' in rs and 'if (!btInput) return' in tick)
check('runSession — 폰 폴백(earBtOnly OFF)은 micOnSco=false 가 되어 stale 로 끝나지 않는다 · 📵 ON 은 3초 뒤에도 micOnSco=true → 4초 stale',
      'forceRaw = true\n                micOnSco = false' in rs and 'if (earBtOnlyOn) {' in tick)
check('DeepgramSpeech — setKeepSilence(on, ms) · keepListenOn/keepSilenceMs · Session keepMode = keepListenOn && !earphoneMode',
      'fun setKeepSilence(on: Boolean, ms: Int) {' in DG_KT
      and 'keepMode = keepListenOn && !earphoneMode' in DG_KT
      and 'val keepMode: Boolean = false' in DG_KT)
ep = cut('val endpointingMs = if (s.earphone) {', 'val streams = dgLangs.map', DG_KT)
check('runSession endpointing — 이어폰 그대로 · keepMode 면 KEEP_ENDPOINT_MIN_MS..MAX 로 클램프 (1,500ms 최소값 건너뜀) · 자동 대화는 NORMAL_MIN_ENDPOINTING_MS 그대로',
      'else if (s.keepMode) {' in ep
      and 's.silenceMs.coerceIn(KEEP_ENDPOINT_MIN_MS, KEEP_ENDPOINT_MAX_MS)' in ep
      and 's.silenceMs.coerceIn(NORMAL_MIN_ENDPOINTING_MS, MAX_ENDPOINTING_MS)' in ep
      and ep.find('s.earphone') < ep.find('s.keepMode') < ep.find('NORMAL_MIN_ENDPOINTING_MS'))
check('runSession silenceBreakMs — 이어폰·keepMode 는 endpointingMs · 일반 자동 대화는 maxOf(s.silenceMs, 1500)',
      'else if (s.keepMode) endpointingMs\n            else maxOf(s.silenceMs, NORMAL_MIN_ENDPOINTING_MS)' in ep)
check('streamUrl 클램프 유지 (300~2500 · keep 500~2500 포함)', 'val ep = endpointingMs.coerceIn(MIN_ENDPOINTING_MS, MAX_ENDPOINTING_MS)' in DG_KT)
check('onError("sco-stale") 가 먼저FailCode 로 나온다 (streamFail 의 failCode="sco-stale")', 'streamFail(s, st, "sco-stale", "stale")' in tick)

# ======================================================================
print('\n[③ MainActivity.kt — onScoStale force 해제 · sco-stale 은 구글 폴백 없음 · 통신 장치 null 유지 시 라우팅 재지정]')
# ======================================================================
sd = cut('private fun startDeepgram(gen: Int, langTag: String)', 'private fun listenWithRecognizer(', MAIN_KT)
check('startDeepgram onScoStale — gen 가드 · releaseBluetoothMic(force = true) · emit("micSource","none") · scoBlockedUntil 안 세움',
      'override fun onScoStale() {' in sd
      and 'releaseBluetoothMic(force = true)' in cut('override fun onScoStale() {', 'override fun onResult(', sd)
      and 'scoBlockedUntil' not in cut('override fun onScoStale() {', 'override fun onResult(', sd))
err_blk = cut('override fun onError(code: String, message: String) {', 'override fun onEnd() {', sd)
check('startDeepgram onError — sco-stale 이면 구글 인식기 폴백 없이 emit srError(sco-stale) + srFinish',
      'if (code == "sco-stale") {' in err_blk
      and 'emit("srError", "code" to "sco-stale", "message" to message)' in err_blk
      and err_blk.find('code == "sco-stale"') < err_blk.find('listenWithRecognizer(gen, srLangTag'))
check('startDeepgram onError — sco-route(S1) 처리 그대로', 'if (code == "sco-route") {' in err_blk and 'emit("srError", "code" to "sco-route", "message" to message)' in err_blk)
acq = kt_fun(MAIN_KT, 'acquireBluetoothMic')
null_blk = cut('if (btSessionActive && WhisperSpeech.bluetoothMic && earScoKeep() && communicationDeviceNull(am)) {', 'val commDevs = am.availableCommunicationDevices', acq)
check('acquireBluetoothMic 통신 장치 null 유지 — v248: availableCommunicationDevices 에서 SCO(또는 BLE) 장치를 찾아 MODE_IN_COMMUNICATION · kickBluetoothSco · setCommunicationDevice(dev2) 로 다시 밀어 준다',
      'val dev2 = commDevs2?.firstOrNull { it.type == AudioDeviceInfo.TYPE_BLUETOOTH_SCO }' in null_blk
      and 'kickBluetoothSco(am)' in null_blk and 'am.setCommunicationDevice(dev2)' in null_blk
      and 'am.mode = AudioManager.MODE_IN_COMMUNICATION' in null_blk
      and 'v248 이어폰 마이크 유지 중(통신 장치 null) — 라우팅 다시 밀어 줌' in null_blk
      and 'return true' in null_blk)
check('acquireBluetoothMic — isBluetoothCommOpen(am) 이면 이미 열려 있음(대기 없이) 그대로 · earScoKeep/force 해제 등 v247 유지 그대로',
      'if (btSessionActive && WhisperSpeech.bluetoothMic && isBluetoothCommOpen(am)) {' in acq
      and '이어폰 마이크 이미 열려 있음 → 대기 없이 듣기' in acq)
check('MainActivity — setKeepListen(on) · setKeepSilenceMs(ms) 브리지 + keepListenActive/keepSilenceMs 기본 1500',
      'fun setKeepListen(on: Boolean): Boolean {' in MAIN_KT and 'fun setKeepSilenceMs(ms: Int): Boolean {' in MAIN_KT
      and 'keepSilenceMs = ms.coerceIn(500, 2500)' in MAIN_KT
      and '@Volatile private var keepListenActive = false' in MAIN_KT and '@Volatile private var keepSilenceMs = 1500' in MAIN_KT)
check('startDeepgram — keepListenActive && !earphoneMode 이면 ds.setKeepSilence(true, keepTestMs) · silenceMs = keepTestMs (1,500 클램프 없음) · 이어폰·블루투스·일반 가지 그대로',
      'val keepTestMs = keepSilenceMs.coerceIn(500, 2500)' in sd
      and 'ds.setKeepSilence(keepListenActive && !earphoneMode, keepTestMs)' in sd
      and 'else if (keepListenActive) {\n            // v248 🔒 켜놓기 전용 테스트 대기시간' in sd
      and '} else if (WhisperSpeech.bluetoothMic) {\n            whisperSilenceMs.toLong().coerceIn(450L, 1200L).toInt()' in sd
      and 'else {\n            whisperSilenceMs.toLong().coerceIn(450L, 2000L).toInt()' in sd)

# ======================================================================
print('\n[④ index.html — 아침(ear) 루프 정체 복구 · sco-stale · v248EarStuck]')
# ======================================================================
listen = js_fun(html, 'v221EarListen')
check('v221EarListen — 시작/onstart/onresult/onerror/onend 에서 v248EarTouch() 로 마지막 진전 시각 갱신',
      listen.count('v248EarTouch()') >= 5
      and 'try{ v248EarTouch(); }catch(e248t){}' in listen
      and 'try{ v248EarTouch(); }catch(e248t3){}' in listen
      and 'try{ v248EarTouch(); }catch(e248t4){}' in listen
      and 'try{ v248EarTouch(); }catch(e248t5){}' in listen)
check('v221EarListen onerror — sco-stale 이면 로그 + v221EarKick(350) (sco-route S1 700ms·일반 400ms 그대로)',
      "if(code === 'sco-stale'){" in listen and 'v221EarKick(350); return; }' in listen
      and "if(code === 'sco-route'){ v221EarKick(v247ScoRetryDelay()); return; }" in listen
      and listen.count('v221EarKick(400);') == 1
      and listen.find("code === 'sco-route'") < listen.find("code === 'sco-stale'") < listen.find('v221EarKick(400);'))
pulse = js_fun(html, 'v243EarPulse')
check('v243EarPulse — 맨 위에서 v248EarStuck() 을 불러 7초 정체 복구 · 기존 pending/speaking/듣는 중/v221EarListen 흐름 그대로',
      'if(typeof v248EarStuck === \'function\' && v248EarStuck()) return true;' in pulse
      and 'if(!v221EarOn) return false;' in pulse and 'if(v237EarPausedByCall) return false;' in pulse
      and 'return !!v221EarListen();' in pulse)
touch_fns = js_fun(html, 'v248EarTouch') + js_fun(html, 'v248EarStuck')
check('v248EarStuck — OFF/통화중/speaking/4초 재시도 간격 가드 · 7초(V248_EAR_STUCK_MS) 넘으면 타이머·인식기 정리 후 v221EarKick(150)',
      'var V248_EAR_STUCK_MS = 7000' in html
      and 'if(typeof v221EarOn === \'undefined\' || !v221EarOn) return false;' in js_fun(html, 'v248EarStuck')
      and 'if(typeof v237EarPausedByCall !== \'undefined\' && v237EarPausedByCall) return false;' in js_fun(html, 'v248EarStuck')
      and 'if(speakNow) return false;' in js_fun(html, 'v248EarStuck')
      and 'if(now - v248EarRecoverAt < 4000) return false;' in js_fun(html, 'v248EarStuck')
      and 'v221EarStopRecog()' in js_fun(html, 'v248EarStuck') and 'v221EarKick(150)' in js_fun(html, 'v248EarStuck'))
mic_lv = cut('(function v242WireMicLevel(){', '})();', html)
check('micLevelDb·micSource 이벤트에서도 v248EarTouch() (프레임이 들어오는 동안은 정체가 아니다)',
      'if(typeof v248EarTouch === \'function\') v248EarTouch();' in mic_lv)
check('window.jb248 공개 훅 — keepMs/setKeep/earStuck 등', 'window.jb248 = {' in html and 'earStuck:v248EarStuck };' in html)

# ======================================================================
print('\n[⑤ index.html — 🔒 켜놓기 전용 대기시간 (테스트) UI · 저장 · 네이티브 연결]')
# ======================================================================
box = cut('<div id="v248KeepBox">', '<!-- ==== v234 ⚙️ 설정 더보기', html)
check('#setModal 안에 #v248KeepBox — 라벨 · 값 · 슬라이더(500~2500 · step 100 · 기본 1500) · 프리셋 5개(0.6·0.8·1.0·1.2·1.5초) · 안내',
      'id="v248KeepLab"' in box and 'id="v248KeepVal"' in box
      and 'id="v248KeepRange" min="500" max="2500" step="100" value="1500"' in box
      and len(re.findall(r'class="v248kpreset[ "]', box)) == 5
      and all(('data-v248-ms="%d"' % m) in box for m in [600, 800, 1000, 1200, 1500])
      and 'id="v248KeepHint"' in box
      and html.find('<div id="v248KeepBox">') > html.find('<div class="promodal" id="setModal"')
      and html.find('<div id="v248KeepBox">') < html.find('<div id="v234SetMore"'))
check('CSS — #v248KeepBox 점선 상자 · #v248KeepRange · .v248kpresets 가로 5개 flex · .v248kpreset.on 강조',
      '#v248KeepBox{' in html and '#v248KeepRange{' in html and '.v248kpresets{display:flex;gap:6px}' in html
      and '.v248kpreset.on{border-color:var(--accent);background:var(--accent);color:#fff}' in html)
nat = cut('/* v248 🔒 켜놓기 전용 대기시간 (테스트) — 지금 듣기가', 'Native.isEarphoneMode', html)
check('Native.setKeepListen / setKeepSilenceMs 래퍼 — B.setKeepListen · B.setKeepSilenceMs',
      'Native.setKeepListen = function(on){' in nat and 'B.setKeepListen(!!on)' in nat
      and 'Native.setKeepSilenceMs = function(ms){' in nat and 'B.setKeepSilenceMs(Math.round(Number(ms) || 0))' in nat)
check('v248KeepSilenceMs/v248KeepClean — localStorage jb248_keep_silence_v1 · 기본 1500 · 500~2500 · 100 단위 반올림',
      "var V248_LS_KEEP_SILENCE = 'jb248_keep_silence_v1';" in html
      and 'var V248_KEEP_DEF_MS = 1500, V248_KEEP_MIN_MS = 500, V248_KEEP_MAX_MS = 2500;' in html
      and 'n = Math.round(n / 100) * 100;' in js_fun(html, 'v248KeepClean')
      and 'if(n < V248_KEEP_MIN_MS) n = V248_KEEP_MIN_MS;' in js_fun(html, 'v248KeepClean')
      and 'if(n > V248_KEEP_MAX_MS) n = V248_KEEP_MAX_MS;' in js_fun(html, 'v248KeepClean')
      and 'if(raw === null || raw === undefined || raw === \'\') return V248_KEEP_DEF_MS;' in js_fun(html, 'v248KeepSilenceMs'))
check('startListen — r.start() 직전에 AND.setKeepListen(!!isLocked) · 켜놓기면 v248SyncNativeKeep() · holdSilMs = lockWaitMs(w) 그대로',
      'AND.setKeepListen(!!isLocked)' in html
      and html.find('AND.setKeepListen(!!isLocked)') < html.find("try{ if(isLocked) v248SyncNativeKeep(); }catch(eK248b){}\n      r.start();")
      and 'var holdSilMs = isLocked ? lockWaitMs(w) : ((w === \'tgt\') ? GATHER_MS_2 : GATHER_MS);' in html)
check('lockWaitMs — v248KeepSilenceMs() 우선 (없으면 예전 V235_LOCK_WAIT_MS 폴백) · 자동 대화 dialogSilenceMs() 는 최소 1,500ms 그대로',
      'if(typeof v248KeepSilenceMs === \'function\'){ try{ return v248KeepSilenceMs(); }catch(e248){} }' in js_fun(html, 'lockWaitMs')
      and 'return Math.max(V234_DIALOG_SILENCE_MIN_MS, v);' in js_fun(html, 'dialogSilenceMs'))
check('clearMicLock — 켜놓기를 끄면 AND.setKeepListen(false) · dialogStart — 자동 대화는 setKeepListen(false)',
      'AND.setKeepListen(false); }catch(eK248){}' in js_fun(html, 'clearMicLock')
      and 'AND.setKeepListen(false); }catch(eK248d){}' in js_fun(html, 'dialogStart'))
check('v221Wire — 슬라이더 input/change + 프리셋 5개 click 배선 · 초기 v248PaintKeep()+v248SyncNativeKeep()',
      "on('v248KeepRange', 'input', v248OnKeepRangeInput);" in html
      and "on('v248KeepRange', 'change', v248OnKeepRangeInput);" in html
      and 'v248OnKeepPreset(Number(btn.getAttribute && btn.getAttribute(\'data-v248-ms\'))' in html
      and 'try{ v248PaintKeep(); v248SyncNativeKeep(); }catch(eK248w){}' in html)
i18n_keys = ['v248KeepLab', 'v248KeepHint', 'v248KeepSec', 'v248KeepToast']
ok_i18n = True
detail = ''
for k in i18n_keys:
    m = re.search(r'\b' + k + r":\{([^\n]*)\},", html)
    if not m:
        ok_i18n, detail = False, k + ' 없음'; break
    row = m.group(1)
    if not all((lg + ':') in row for lg in LANGS):
        ok_i18n, detail = False, k + ' 언어 누락'; break
    for lg in LANGS:
        mm = re.search(re.escape(lg) + r":'((?:[^'\\]|\\.)*)'", row)
        if not mm:
            ok_i18n, detail = False, k + ' ' + lg + ' 추출 실패'; break
        if lg != 'ko' and HANGUL.search(mm.group(1)):
            ok_i18n, detail = False, k + ' ' + lg + ' 한글'; break
    if not ok_i18n:
        break
check('i18n 4키 (v248KeepLab · v248KeepHint · v248KeepSec · v248KeepToast) 7개 국어 · 비한국어 한글 0', ok_i18n, detail)

# ======================================================================
print('\n[⑥ index.html — 🧰 맨 아래 4버튼 v243 이전 크기로 되돌림]')
# ======================================================================
bt = cut('  .btbtn{border:0;background:var(--soft)', '  .btbtn:active', html)
check('.btbtn — height:26px/min-height:0/padding:0 11px 제거 · v243 이전 padding:6px 11px · line-height:1 · inline-flex center',
      'padding:6px 11px;' in bt and 'height:26px' not in bt and 'min-height:0' not in bt
      and 'line-height:1;' in bt and 'align-items:center' in bt and 'gap:4px' in bt)
check('좁은 화면 — .btools .btbtn{padding:6px 8px;font-size:11px} (≤400) · {padding:6px 7px;font-size:10.5px} (≤380) · .v234drawerbtn padding 7px 12px / 6px 9px',
      '.btools .btbtn{padding:6px 8px;font-size:11px}' in html
      and '.btools .btbtn{padding:6px 7px;font-size:10.5px}' in html
      and '.btools .v234drawerbtn{background:linear-gradient(135deg,var(--accent),#ff8f4d);color:#fff;font-weight:900;border-radius:999px;padding:7px 12px;' in html
      and '.btools .v234drawerbtn{padding:6px 9px}' in html
      and 'height:24px;padding:0 7px' not in html
      and 'height:26px' not in bt and 'padding:0 11px;' not in bt
      and '.btools .v234drawerbtn{padding:0 ' not in html)
check('v248 주석 · 4버튼 class="btbtn" 구성 그대로 (카메라·낙서장·녹음기·전체 도구)',
      'v248: 맨 아래 줄 4버튼(카메라·낙서장·녹음기·전체 도구)을 v243 이전의 원래 크기로' in html
      and all(x in html for x in ['class="btbtn" id="camHandle"', 'class="btbtn" id="padHandle"', 'class="btbtn" id="recHandle"', 'class="btbtn v234drawerbtn" id="v234DrawerBtn"']))

# ======================================================================
print('\n[⑦ quickjs — 켜놓기 대기값 정리/저장/네이티브 전달 · lockWaitMs · 이어폰 루프 정체 복구]')
# ======================================================================
V248_JS = ''
for fn in ['v248KeepClean', 'v248KeepSilenceMs', 'v248KeepSecText', 'v248SyncNativeKeep', 'v248SetKeepSilence',
           'v248OnKeepRangeInput', 'v248OnKeepPreset', 'v248EarTouch', 'v248EarStuck']:
    V248_JS += js_fun(html, fn) + '\n'
# var declarations used by those functions
V248_VARS = '''var V248_LS_KEEP_SILENCE = 'jb248_keep_silence_v1';
var V248_KEEP_DEF_MS = 1500, V248_KEEP_MIN_MS = 500, V248_KEEP_MAX_MS = 2500;
var V248_KEEP_PRESETS = [600, 800, 1000, 1200, 1500];
var V248_EAR_STUCK_MS = 7000, v248EarLastTouch = 0, v248EarRecoverAt = 0;
'''
HARNESS = r'''
var __now = 9000000;
var Date = { now: function(){ return __now; } };
var __logs = [];
var console = { log: function(s){ __logs.push(String(s)); } };
var __ls = {};
function v221LsGet(k){ return Object.prototype.hasOwnProperty.call(__ls, k) ? __ls[k] : null; }
function v221LsSet(k, v){ if(v == null) delete __ls[k]; else __ls[k] = String(v); }
var __T = {
  v248KeepLab:{ko:'🔒 켜놓기 전용 대기시간 (테스트)'},
  v248KeepHint:{ko:'힌트'},
  v248KeepSec:{ko:'{s}초'},
  v248KeepToast:{ko:'🔒 켜놓기 전용 대기시간 (테스트) — {s} · 다음 듣기부터 바로 반영돼요'}
};
function v215T(k, vars){ var s = (__T[k] && __T[k].ko) || k; if(vars){ for(var p in vars){ s = s.split('{'+p+'}').join(String(vars[p])); } } return s; }
var __tx = {};
function v221SetTx(id, txt){ __tx[id] = txt; }
function v215El(id){ return null; }
var __native = { keep: null, silence: null, silenceSet: null };
var AND = {
  setKeepSilenceMs: function(ms){ __native.keep = ms; return true; },
  setSilenceMs: function(ms){ __native.silenceSet = ms; return true; }
};
var lockedListen = false;
var v221EarOn = false, v237EarPausedByCall = false, speaking = false;
var v221EarRecog = null, v221EarPending = '', v221EarTimer = null, v221EarRestartTimer = null;
var __calls = [];
function v221EarStopTimers(){ __calls.push('timers'); }
function v221EarStopRecog(){ __calls.push('stoprecog'); }
function v221EarKick(ms){ __calls.push('kick:' + ms); return true; }
var __toasts = [];
function v215Toast(m){ __toasts.push(String(m)); }
var __out = {};
'''
TESTS = r'''
__out.def = v248KeepSilenceMs();
__ls[V248_LS_KEEP_SILENCE] = '800';
__out.saved = v248KeepSilenceMs();
__out.cleanLo = v248KeepClean(100);
__out.cleanHi = v248KeepClean(9999);
__out.cleanRound = v248KeepClean(1249);
__out.cleanNaN = v248KeepClean('abc');
__out.sec15 = v248KeepSecText(1500);
__out.sec06 = v248KeepSecText(600);
__out.sec123 = v248KeepSecText(1230);
__out.sync = v248SyncNativeKeep(1200);
__out.nativeKeep = __native.keep;
__out.set = v248SetKeepSilence(1000, true);
__out.savedAfter = v221LsGet(V248_LS_KEEP_SILENCE);
__out.toast = __toasts.length ? __toasts[0] : '';
lockedListen = true;
var __prevSil = __native.silenceSet;
__out.setWhileLocked = v248SetKeepSilence(700, false);
__out.silenceWhileLocked = __native.silenceSet;
lockedListen = false;
/* 이어폰 루프 정체 복구 */
__now = 9000000;
__out.stuckOff = v248EarStuck();
v221EarOn = true;
__out.stuckFirst = v248EarStuck();
v248EarTouch();
__now += 3000;
__out.stuckRecent = v248EarStuck();
__now += 5000;
__out.stuckAfter8s = v248EarStuck();
__out.calls1 = __calls.slice();
__out.stuckAgainSoon = v248EarStuck();
__now += 10000;
__calls.length = 0;
v237EarPausedByCall = true;
__out.stuckPaused = v248EarStuck();
v237EarPausedByCall = false;
speaking = true;
__out.stuckSpeaking = v248EarStuck();
speaking = false;
__now += 10000;
__out.stuckAgain = v248EarStuck();
__out.calls2 = __calls.slice();
__out.logs = __logs.length;
JSON.stringify(__out);
'''
try:
    ctx = quickjs.Context()
    ctx.eval(HARNESS)
    ctx.eval(V248_VARS)
    ctx.eval(V248_JS)
    o = json.loads(ctx.eval(TESTS))
    check('quickjs: 기본 1500ms · 저장값 800 · 정리(500 아래→500 · 2500 위→2500 · 1249→1200 · NaN→1500)',
          o.get('def') == 1500 and o.get('saved') == 800 and o.get('cleanLo') == 500 and o.get('cleanHi') == 2500
          and o.get('cleanRound') == 1200 and o.get('cleanNaN') == 1500,
          str([o.get('def'), o.get('saved'), o.get('cleanLo'), o.get('cleanHi'), o.get('cleanRound'), o.get('cleanNaN')]))
    check('quickjs: 초 문구 — 1500→1.5초 · 600→0.6초 · 1230→1.2초',
          o.get('sec15') == '1.5초' and o.get('sec06') == '0.6초' and o.get('sec123') == '1.2초',
          str([o.get('sec15'), o.get('sec06'), o.get('sec123')]))
    check('quickjs: v248SyncNativeKeep(1200) → AND.setKeepSilenceMs(1200) · v248SetKeepSilence(1000, true) → 저장 · 토스트 · 켜놓기 중이면 AND.setSilenceMs 도 바로 700',
          o.get('sync') == 1200 and o.get('nativeKeep') == 1200
          and o.get('set') == 1000 and o.get('savedAfter') == '1000'
          and '1초' in o.get('toast', '')
          and o.get('setWhileLocked') == 700 and o.get('silenceWhileLocked') == 700,
          str([o.get('sync'), o.get('set'), o.get('savedAfter'), o.get('toast'), o.get('silenceWhileLocked')]))
    check('quickjs: v248EarStuck — OFF false · 첫 호출 false · 3초 뒤 false · 8초 정체면 true → stopTimers·stopRecog·kick:150',
          o.get('stuckOff') is False and o.get('stuckFirst') is False and o.get('stuckRecent') is False
          and o.get('stuckAfter8s') is True and o.get('calls1') == ['timers', 'stoprecog', 'kick:150'],
          str([o.get('stuckOff'), o.get('stuckFirst'), o.get('stuckRecent'), o.get('stuckAfter8s'), o.get('calls1')]))
    check('quickjs: v248EarStuck — 4초 재시도 가드 · 통화중/speaking 이면 false · 다시 7초 지나면 또 복구 · 로그 남김',
          o.get('stuckAgainSoon') is False and o.get('stuckPaused') is False and o.get('stuckSpeaking') is False
          and o.get('stuckAgain') is True and o.get('calls2') == ['timers', 'stoprecog', 'kick:150']
          and o.get('logs') == 2,
          str([o.get('stuckAgainSoon'), o.get('stuckPaused'), o.get('stuckSpeaking'), o.get('stuckAgain'), o.get('calls2'), o.get('logs')]))
except Exception as e:
    check('quickjs: v248 켜놓기 대기값 · 이어폰 정체 복구 실행', False, str(e)[:300])

# lockWaitMs quickjs — v248KeepSilenceMs 가 있으면 그 값, 없으면 1600 폴백
try:
    c2 = quickjs.Context()
    c2.eval("var V235_LOCK_WAIT_MS = 1600; var GATHER_MS = 700, GATHER_MS_2 = 700; var __o = {};")
    c2.eval(js_fun(html, 'lockWaitMs'))
    c2.eval("__o.fallback = lockWaitMs('src');")
    c2.eval("var v248KeepSilenceMs = function(){ return 900; }; __o.withKeep = lockWaitMs('src'); __o.withKeepTgt = lockWaitMs('tgt');")
    o2 = json.loads(c2.eval('JSON.stringify(__o)'))
    check('quickjs: lockWaitMs — v248KeepSilenceMs 없으면 1600 폴백(v235 그대로) · 있으면 900 를 켜놓기 양쪽 패널에 그대로',
          o2.get('fallback') == 1600 and o2.get('withKeep') == 900 and o2.get('withKeepTgt') == 900, str(o2))
except Exception as e:
    check('quickjs: lockWaitMs 실행', False, str(e)[:200])

# ======================================================================
print('\n결과: %d개 검사 중 %d개 실패' % (checks[0], len(fails)))
if fails:
    print('FAILED: ' + ', '.join(fails))
    sys.exit(1)
print('ALL PASS')
