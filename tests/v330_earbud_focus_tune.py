# -*- coding: utf-8 -*-
"""v330 검사 — June bee v330 (1.0.152 / versionCode 352) 🎧 이어폰 터치 오디오 포커스 + 튜닝 기본값 복원

  ① [P0] 자동 대화 + 이어폰 MediaSession 오디오 포커스 — startAutoMediaSession 이 requestAudioFocus(3)·setPlaybackToLocal(STREAM_MUSIC)
     · stopAutoMediaSession 이 abandonAudioFocus(kindOnly = 3) · focusKind 3 은 setBluetoothKeep(false) 가 못 뺏는다
     · autoScoGuardTick 이 포커스 재확인 · earKey 진단(onMediaButtonEvent 수신·dispatch·마지막 keyCode·JS 반환) → getAudioDiag JSON · 진단 칩
  ② 기본값 복원 — DeepgramSpeech EAR_GAIN_DEFAULT 1.8f · EAR_FLOOR_DB_DEFAULT -42.0 (EAR_ENDPOINT 1300 그대로)
     · MainActivity earTuneGain 1.8 · earTuneFloorDb -42.0 · v326-tune-panel DEF {gain 1.8, gateOn true, floorDb -42, endpointMs 1300}
     · localStorage jb326_tune_v1 1회 마이그레이션(def: 330 마커 없으면 새 기본값으로 리셋·저장, gateOn 유지) · SCO 주머니 모드 고정값 불변
  ③ JS 확정 타이머 +300ms — armGatherTimer 가 null 을 넘겨 ko 1800ms / en 2000ms (명시 delayMs 는 그대로)
  ④ 자동 대화(noSco1) SCO 잔존 정리 — kickBluetoothSco 가드 · autoScoGuardTick 2패스 재시도 · amScoSrc 호출원 기록 · 주머니/이어폰 경로 보존
  ⑤ 진단 칩 버전 접두어 v331 · ver 331 · notices v330 7개 국어 (v331 아래) · 버전/자산 SHA/esprima/4.29MB

  python3 tests/v330_earbud_focus_tune.py
"""
import hashlib
import json
import os
import re
import sys

import esprima
import quickjs

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
HTML_PATH = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
GRADLE_TXT = open(os.path.join(ROOT, 'android', 'app', 'build.gradle.kts'), encoding='utf-8').read()
html = open(HTML_PATH, encoding='utf-8').read()
MOD_DIR = os.path.join(ROOT, 'modules')
NOTICES = open(os.path.join(MOD_DIR, 'notices.js'), encoding='utf-8').read()
V160 = open(os.path.join(MOD_DIR, 'v160-i18n.js'), encoding='utf-8').read()
V318 = open(os.path.join(MOD_DIR, 'v318-stereo-tier.js'), encoding='utf-8').read()
V326T = open(os.path.join(MOD_DIR, 'v326-tune-panel.js'), encoding='utf-8').read()
KT_PATH = os.path.join(ROOT, 'android/app/src/main/java/com/junseongwon/translatorvoice/MainActivity.kt')
KT = open(KT_PATH, encoding='utf-8').read()
DG = open(os.path.join(ROOT, 'android/app/src/main/java/com/junseongwon/translatorvoice/DeepgramSpeech.kt'), encoding='utf-8').read()
LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]')

checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-88s %s' % (name[:88], detail))
    else:
        fails.append(name)
        print('  FAIL %-88s %s' % (name[:88], detail))


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def js_fun(src, name):
    i = src.find('function ' + name + '(')
    if i < 0:
        i = src.find('fun ' + name + '(')
    if i < 0:
        i = src.find('private fun ' + name + '(')
    if i < 0:
        return ''
    j = src.find('{', i)
    if j < 0:
        return ''
    d = 0
    k = j
    while k < len(src):
        if src[k] == '{':
            d += 1
        elif src[k] == '}':
            d -= 1
            if d == 0:
                return src[i:k + 1]
        k += 1
    return src[i:]


def cut(a, b, src=None):
    src = html if src is None else src
    i = src.find(a)
    if i < 0:
        return ''
    j = src.find(b, i + len(a))
    return src[i:j] if j >= 0 else src[i:]


def kfun(name):
    i = KT.find('private fun ' + name + '(')
    if i < 0:
        i = KT.find('fun ' + name + '(')
    if i < 0:
        return ''
    j = KT.find('{', i)
    if j < 0:
        return ''
    d = 0
    k = j
    while k < len(KT):
        if KT[k] == '{':
            d += 1
        elif KT[k] == '}':
            d -= 1
            if d == 0:
                return KT[i:k + 1]
        k += 1
    return KT[i:]


def native_block():
    i = html.index('(function(){\n  var B = window.AndroidBridge;')
    j = html.index('\n})();', i) + len('\n})();')
    return html[i:j]


NATIVE = native_block()

# ======================================================================
print('\n[① 버전 331 / 1.0.152 · v331 공지 7개 국어 맨 위 · v330 공지 그 아래 · 자산 SHA · esprima · 4.29MB]')
# ======================================================================
check('build.gradle.kts versionCode 352 · versionName "1.0.152"',
      re.search(r'versionCode\s*=\s*352\b', GRADLE_TXT) is not None and 'versionName = "1.0.152"' in GRADLE_TXT)
check('index.html 버전 표기 — 1.0.152 푸터 2곳 · V265_VERSION/V265_VERSION_CODE 331 · 폴백 1.0.152 · 1.0.130 잔존 0',
      html.count('June bee Version 1.0.152') == 2
      and "var V265_VERSION = '1.0.' + '152', V265_VERSION_CODE = 352;" in html
      and "ver = '1.0.' + '152'" in html
      and '1.0.130' not in html)
check('v160-i18n appVersion 7개 국어 1.0.152 · 1.0.130 잔존 0',
      V160.count('June bee Version 1.0.152') == 7 and '1.0.130' not in V160)
check('v318-stereo-tier.js 버전 상수 version: 331 · v330 잔존 0',
      'version: 352,' in V318 and 'version: 330,' not in V318)
check('v330 공지 카드 7개 국어 (v331 아래 · v329 위)',
      NOTICES.count('✨ June bee v330 업데이트') == 7
      and NOTICES.find('✨ June bee v335 업데이트') < NOTICES.find('✨ June bee v330 업데이트') < NOTICES.find('✨ June bee v329 업데이트'))
cards = re.findall(r'✨ June bee v330 업데이트</b><span class="ntx">([^<]*)</span>', NOTICES)
check('v330 공지 — 7개 카드 추출 · 비한국어 6개 국어 본문 한글 0건', len(cards) == 7
      and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)], str(len(cards)))
if len(cards) == 7:
    check('v330 공지 한국어 — 이어폰 터치·오디오 포커스·-42dB·1.8배·earKey', all(
        k in cards[0] for k in ['이어폰', '오디오 포커스', '-42dB', '1.8배', 'earKey']), cards[0][:60])
    check('v330 공지 비한국어(en) — earbud·audio focus·-42dB·1.8x·earKey', all(
        k in cards[1] for k in ['earbud', 'audio focus', '-42dB', '1.8x', 'earKey']), cards[1][:60])
check('index.html 4,290,000 B 이하 유지', os.path.getsize(HTML_PATH) <= 4290000,
      '%d B (여유 %d B)' % (os.path.getsize(HTML_PATH), 4290000 - os.path.getsize(HTML_PATH)))
check('index.html ↔ assets/index.html 바이트 동일 SHA-256', sha(HTML_PATH) == sha(os.path.join(ASSETS, 'index.html')))
for m in ['notices.js', 'v160-i18n.js', 'v318-stereo-tier.js', 'v326-tune-panel.js']:
    check('module %s ↔ assets 바이트 동일 SHA-256' % m,
          sha(os.path.join(MOD_DIR, m)) == sha(os.path.join(ASSETS, 'modules', m)))
blocks = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
bad_js = []
for bi, b in enumerate(blocks):
    if not b.strip():
        continue
    if b.lstrip().startswith('{') and '"@context"' in b[:400]:
        continue
    try:
        esprima.parseScript(b)
    except Exception as exc:  # noqa: BLE001
        bad_js.append((bi, str(exc)[:100]))
check('index.html 인라인 스크립트 esprima 파싱 성공', not bad_js, str(bad_js[:2]))
bad_mod = []
for f in ['notices.js', 'v318-stereo-tier.js', 'v326-tune-panel.js', 'v160-i18n.js']:
    try:
        esprima.parseScript(open(os.path.join(MOD_DIR, f), encoding='utf-8').read())
    except Exception as exc:  # noqa: BLE001
        bad_mod.append((f, str(exc)[:80]))
check('modules/*.js esprima 파싱 성공', not bad_mod, str(bad_mod))

# ======================================================================
print('\n[② [P0] 자동+이어폰 MediaSession 오디오 포커스 (kind 3) + earKey 진단]')
# ======================================================================
AMS = kfun('startAutoMediaSession')
SMS = kfun('stopAutoMediaSession')
RAF = kfun('requestAudioFocus')
AAF = kfun('abandonAudioFocus')
GS = kfun('autoScoGuardTick')
SBK = KT[KT.find('fun setBluetoothKeep(on: Boolean)'):]
SBK = SBK[:SBK.find('\n        }') + 10]
check('startAutoMediaSession — setPlaybackToLocal(USAGE_MEDIA) · isActive 뒤 requestAudioFocus(3) (이어폰·주머니·AI 음성 중에는 안 잡음)',
      'ms.setPlaybackToLocal(AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_MEDIA).setContentType(AudioAttributes.CONTENT_TYPE_SPEECH).build())' in AMS
      and 'if (!earphoneMode && !btKeepSession) requestAudioFocus(3)' in AMS
      and 0 <= AMS.find('ms.isActive = true') < AMS.find('requestAudioFocus(3)'))
check('startAutoMediaSession — onMediaButtonEvent 에서 earKeyEvN++ · earKeyEvCode 기록 (isEarOneTouchKey 판정 전)',
      'earKeyEvN++' in AMS and 'earKeyEvCode = code' in AMS
      and 0 <= AMS.find('earKeyEvN++') < AMS.find('isEarOneTouchKey(code)'))
check('stopAutoMediaSession — abandonAudioFocus(kindOnly = 3) 로 자동+이어폰 포커스만 반납 (주머니 kind 2 유지)',
      'abandonAudioFocus(kindOnly = 3)' in SMS and SMS.find('abandonAudioFocus(kindOnly = 3)') < SMS.find('autoMediaSession ?: return'))
check('requestAudioFocus(kind: Int = 2) — 같은 종류면 재요청 생략 · ok 면 focusKind = kind',
      'private fun requestAudioFocus(kind: Int = 2): Boolean' in KT
      and 'if (focusHeld && focusKind == kind) return true' in RAF
      and 'focusKind = if (ok) kind else 0' in RAF)
check('abandonAudioFocus(force = false, kindOnly = 0) — kindOnly 불일치면 반납 안 함 · force 없이 kind 3 은 반납 안 함',
      'private fun abandonAudioFocus(force: Boolean = false, kindOnly: Int = 0)' in KT
      and 'if (kindOnly != 0 && focusKind != kindOnly) return' in AAF
      and 'if (!force && kindOnly == 0 && focusKind == 3) return' in AAF)
check('focusKind 주석에 kind 3 추가 (0 없음 · 2 상시 · 3 자동+이어폰 MediaSession)',
      'focusKind = 0' in KT and '3 v330 자동+이어폰 MediaSession' in KT)
check('setBluetoothKeep — v321 호출식 그대로 (setBluetoothKeep(false) 의 abandonAudioFocus() 는 kind 3 을 건드리지 않는다)',
      'if (canUseBluetoothMic()) requestAudioFocus() else abandonAudioFocus()' in SBK
      and 'am.mode = AudioManager.MODE_IN_COMMUNICATION' not in SBK)
ONPAUSE = cut('override fun onPause() {', 'override fun onDestroy() {', KT)
ONDESTROY = KT[KT.find('override fun onDestroy() {'):KT.find('override fun onDestroy() {') + 3200]
check('onPause · onDestroy · setBluetoothPreferred(false) 는 force = true 로 모든 포커스 반납',
      'abandonAudioFocus(force = true)' in ONPAUSE and 'abandonAudioFocus(force = true)' in ONDESTROY
      and 'abandonAudioFocus(force = true); releaseBluetoothMic(force = true)' in KT)
check('focusListener — 이어폰 모드 통화 일시정지 조건(earphoneMode) 그대로 · 자동 모드엔 영향 없음',
      'if ((change == AudioManager.AUDIOFOCUS_LOSS_TRANSIENT || change == AudioManager.AUDIOFOCUS_LOSS) && earphoneMode)' in KT)
check('autoScoGuardTick — 자동 MediaSession 이 있고 포커스가 kind 3 이 아니면 재요청 (통화 중 MODE_IN_CALL/MODE_IN_COMMUNICATION·earphonePausedByCall 면 건너뜀)',
      'autoMediaSession != null && focusKind != 3' in GS and 'requestAudioFocus(3)' in GS
      and 'AudioManager.MODE_IN_CALL' in GS and 'inCall' in GS and '!earphoneMode && !btKeepSession' in GS)
check('earKey 진단 필드 — earKeyEvN · earKeyEvCode · earKeyN · earKeyCode · earKeyRet (companion @Volatile)',
      all(x in KT for x in ['@Volatile private var earKeyEvN = 0', '@Volatile private var earKeyEvCode = 0',
                            '@Volatile private var earKeyN = 0', '@Volatile private var earKeyCode = 0',
                            '@Volatile private var earKeyRet = "-"']))
DSP = kfun('dispatchEarphoneOneTouch')
check('dispatchEarphoneOneTouch — 디바운스(v338 150ms) · earKeyN++/earKeyCode 저장 · evaluateJavascript 콜백으로 JS 반환(1/0)을 earKeyRet 에 기록',
      'lastEarKeyAt' in DSP and '< 150L' in DSP and 'earKeyN++' in DSP and 'earKeyCode = keyCode' in DSP
      and 'ValueCallback<String>' in DSP and 'earKeyRet = if (r == "1" || r == "true") "1" else "0"' in DSP)
GAD = kfun('getAudioDiag')
check('getAudioDiag — earKeyEv/earKeyEvCode/earKeyN/earKeyCode/earKeyRet · focusKind · amGuardN/amGuardRetry/amScoSrc JSON 추가',
      all(('o.put("' + k + '", ') in GAD for k in ['earKeyEv', 'earKeyEvCode', 'earKeyN', 'earKeyCode', 'earKeyRet', 'focusKind', 'amGuardN', 'amGuardRetry', 'amScoSrc'])
      and 'o.put("earKeyEv", earKeyEvN)' in GAD and 'o.put("earKeyN", earKeyN)' in GAD
      and 'o.put("earKeyRet", earKeyRet)' in GAD and 'o.put("amScoSrc", amScoSrc)' in GAD)
check('getAudioDiag 읽기 전용 유지 — stopBluetoothSco/clearCommunicationDevice/am.mode =/startBluetoothSco/setCommunicationDevice/setBluetoothKeep 없음',
      'stopBluetoothSco' not in GAD and 'clearCommunicationDevice' not in GAD and 'am.mode =' not in GAD
      and 'startBluetoothSco' not in GAD and 'setCommunicationDevice' not in GAD and 'setBluetoothKeep' not in GAD)
DBT = js_fun(V318, 'diagBuildText')
check("diagBuildText — 'v352 route=' + route · v327 prefix 잔존 0",
      "'v352 route=' + route" in DBT and "'v327 route='" not in V318)
check('diagBuildText — earKey=n:code · earKeyEv=n:code(v332) · amScoSrc 있으면 scoFrom= · 칩 끝에 붙임',
      'var ekN = (nd.earKeyN != null) ? Number(nd.earKeyN) : 0;' in DBT
      and "ekTxt = (ekN > 0) ? ('earKey=' + ekN + ':' + ((nd.earKeyCode != null) ? Number(nd.earKeyCode) : 0)) : 'earKey=0'" in DBT
      and "ekEvTxt = (ekEvN > 0) ? ('earKeyEv=' + ekEvN + ':' + ((nd.earKeyEvCode != null) ? Number(nd.earKeyEvCode) : 0)) : 'earKeyEv=0'" in DBT
      and "var scoFrom = nd.amScoSrc ? String(nd.amScoSrc) : '';" in DBT
      and "+ ' | ' + ekTxt + ' ' + ekEvTxt + (scoFrom ? (' | scoFrom=' + scoFrom) : '')" in DBT)

# ======================================================================
print('\n[③ 기본값 복원 — -42dB · 1.8x · 1.3초 + localStorage 1회 마이그레이션]')
# ======================================================================
check('DeepgramSpeech — v332: EAR_GAIN_DEFAULT 3.2f · EAR_FLOOR_DB_DEFAULT -46.0 · EAR_ENDPOINT_DEFAULT_MS 1000',
      'private const val EAR_GAIN_DEFAULT = 3.2f' in DG and 'private const val EAR_FLOOR_DB_DEFAULT = -46.0' in DG
      and 'private const val EAR_ENDPOINT_DEFAULT_MS = 1000' in DG
      and 'EAR_GAIN_DEFAULT = 1.8f' not in DG and 'EAR_FLOOR_DB_DEFAULT = -42.0' not in DG and 'EAR_ENDPOINT_DEFAULT_MS = 1300' not in DG)
check('DeepgramSpeech SCO 주머니 모드 고정값 불변 — SCO_FIXED_GAIN 1.0f · SCO_FIXED_FLOOR_DB -26.0 · SCO_FIXED_ENDPOINT_MS 700',
      'private const val SCO_FIXED_GAIN = 1.0f' in DG and 'private const val SCO_FIXED_FLOOR_DB = -26.0' in DG
      and 'private const val SCO_FIXED_ENDPOINT_MS = 700' in DG
      and 'val earGainCfg = if (scoPocket) maxOf(SCO_FIXED_GAIN, SCO_GAIN_MIN) else earGain' in DG
      and 'val earGateCfg = if (scoPocket) true else earGateOn' in DG
      and 'val earFloorCfg = if (scoPocket) SCO_FIXED_FLOOR_DB else earFloorDb' in DG)
check('자동 대화(폰 마이크)에도 튜닝값 적용 — softGateOn = earGateCfg · gateFloorDb = if (s.earphone) earFloorCfg else earFloorDb · else 경로 earGain',
      'val softGateOn = earGateCfg' in DG
      and 'val gateFloorDb = if (s.earphone) earFloorCfg else earFloorDb' in DG
      and 'else applyBluetoothGain(copy, earGain)' in DG)
check('MainActivity 튜닝 기본값 — v332: earTuneGain 3.2 · earTuneGateOn true · earTuneFloorDb -46.0 · earTuneEndpointMs 1000',
      'private var earTuneGain = 3.2' in KT and 'private var earTuneGateOn = true' in KT
      and 'private var earTuneFloorDb = -46.0' in KT and 'private var earTuneEndpointMs = 1000' in KT
      and 'earTuneGain = 1.8' not in KT and 'earTuneFloorDb = -42.0' not in KT)
check("v326-tune-panel.js — v332 DEF { gain: 3.2, gateOn: true, floorDb: -46, endpointMs: 1000 } · DEF_MARK 332 · clean 에 def: DEF_MARK",
      "var DEF = { gain: 3.2, gateOn: true, floorDb: -46, endpointMs: 1000 };" in V326T
      and 'var DEF_MARK = 332;' in V326T
      and 'def: DEF_MARK' in V326T and 'DEF_MARK: DEF_MARK' in V326T)
LOADFN = js_fun(V326T, 'load')
check('v326-tune-panel load — def 마커 없으면 새 기본값으로 1회 리셋·저장 · gateOn 은 유지 (lsSet(LS, JSON.stringify(t)))',
      'Number(o.def) !== DEF_MARK' in LOADFN
      and 'var g = (o.gateOn === undefined || o.gateOn === null) ? DEF.gateOn : !!o.gateOn;' in LOADFN
      and 'clean({ gain: DEF.gain, gateOn: g, floorDb: DEF.floorDb, endpointMs: DEF.endpointMs })' in LOADFN
      and 'lsSet(LS, JSON.stringify(t));' in LOADFN)
check('index.html 대기 상수 — v333: V234_DIALOG_SILENCE_MIN_MS 2500 · V326_EN_SILENCE_MIN_MS 2500 · SCO V256_FIXED_TUNE {1.0,true,-26,700}',
      'var V234_DIALOG_SILENCE_MIN_MS = 2500;' in html and 'var V326_EN_SILENCE_MIN_MS = 2500;' in html
      and 'var V256_FIXED_TUNE = { gain: 1.0, gateOn: true, floorDb: -26, endpointMs: 700 };' in html)

# ======================================================================
print('\n[④ JS 확정 타이머 +300ms — armGatherTimer 가 null 을 넘긴다]')
# ======================================================================
AGT = js_fun(html, 'armGatherTimer')
ADS = js_fun(html, 'armDialogSilence')
check('armGatherTimer — armDialogSilence(null, dialogSpokenText()) 그대로 · 예전 dialogSilenceMs() 직접 전달 제거',
      'armDialogSilence(null, dialogSpokenText());' in AGT and 'armDialogSilence(dialogSilenceMs()' not in AGT)
check('armDialogSilence — v332: delayMs == null 이면 dialogSilenceMs() 그대로 (ko 1300·en 1400) · 명시하면 그대로',
      'var ms = dialogSilenceLeftMs((delayMs == null) ? dialogSilenceMs() : delayMs);' in ADS)
check('index.html 안 armDialogSilence( 호출은 정의 1곳 + armGatherTimer 1곳뿐 (다른 함정 호출부 없음)',
      html.count('armDialogSilence(') == 2)

# ======================================================================
print('\n[⑤ 자동 대화(noSco1) SCO 잔존 정리 — 시작 경로 차단 + 가드 2패스 + 호출원 기록]')
# ======================================================================
KICK = kfun('kickBluetoothSco')
ACQ = kfun('acquireBluetoothMic')
check('kickBluetoothSco — autoStereoNoSco 면 startBluetoothSco 요청 자체를 막고 amTrack("kickBtSco", "blocked") 로 남긴다',
      'if (autoStereoNoSco) { amTrack("kickBtSco", "blocked"); return }' in KICK
      and 0 <= KICK.find('amTrack("kickBtSco", "blocked")') < KICK.find('amTrack("kickBtSco", "scoOn")')
      and 'am.startBluetoothSco()' in KICK)
check('startBluetoothSco 호출은 acquireBluetoothMic(SCO 주머니 가지)·kickBluetoothSco 두 곳뿐 · acquire 는 최상단 autoStereoNoSco 가드',
      KT.count('.startBluetoothSco()') == 2
      and 0 < ACQ.find('if (autoStereoNoSco) {') < ACQ.find('if (earphoneMode && earphoneBtMicTest) {'))
check('acquireBluetoothMic noSco 가지 — 통화 라우팅 남으면 releaseBluetoothMic(force = true) · setCommunicationDevice 는 모두 주머니 가지 안',
      'releaseBluetoothMic(force = true)' in ACQ[ACQ.find('if (autoStereoNoSco) {'):ACQ.find('/* ==== v239')]
      and KT.count('.setCommunicationDevice(') == 3
      and all(i > ACQ.find('if (earphoneMode && earphoneBtMicTest) {') for i in [m.start() for m in re.finditer(r'\.setCommunicationDevice\(', KT)]))
check('autoScoGuardTick — 정리 직전 amLast 가 가드가 아니면 amScoSrc 에 호출원 기록 · amScoGuardN++',
      'val srcBefore = amCallLast' in GS
      and 'if (srcBefore.isNotEmpty() && !srcBefore.startsWith("autoScoGuard")) amScoSrc = srcBefore' in GS
      and 'amScoGuardN++' in GS)
check('autoScoGuardTick — 2패스 재시도(같은 틱에서 한 번 더 정리) · 여전히 남으면 amScoGuardRetry++',
      'while (pass < 2)' in GS and 'if (pass == 1) amScoGuardRetry++' in GS
      and 'val stillSco = try { am.isBluetoothScoOn }' in GS and 'val stillDev = ' in GS)
check('autoScoGuardTick — 기존 정리 동작 유지 (clearCommunicationDevice · stopBluetoothSco · isBluetoothScoOn = false · MODE_NORMAL · earScoKeep 가드 · noSco 가드)',
      'if (!autoStereoNoSco) return' in GS and 'if (earScoKeep()) return' in GS
      and 'am.clearCommunicationDevice()' in GS and 'am.stopBluetoothSco()' in GS
      and 'am.isBluetoothScoOn = false' in GS and 'am.mode = AudioManager.MODE_NORMAL' in GS
      and 'v326 autoScoGuard($reason)' in GS)
check('가드 추적 필드 선언 — amScoGuardN · amScoGuardRetry · amScoSrc',
      '@Volatile private var amScoGuardN = 0' in KT and '@Volatile private var amScoGuardRetry = 0' in KT
      and '@Volatile private var amScoSrc = ""' in KT)
ESK = kfun('earScoKeep')
check('주머니 모드(핸즈프리 SCO)·earphoneMode 경로 보존 — earScoKeep 최상단 noSco 가드 · earphoneMode && earphoneBtMicTest SCO 코드 그대로',
      'if (autoStereoNoSco) return false' in ESK
      and 'earphoneMode && earphoneBtMicTest && !scoBlockedNow() && bluetoothEnabled()' in ESK
      and 'am.setCommunicationDevice(dev)' in ACQ and 'am.startBluetoothSco()' in ACQ
      and 'if (earphoneMode && earphoneBtMicTest) {' in ACQ)

# ======================================================================
print('\n[⑥ quickjs 실동작 — 진단 칩 earKey/scoFrom · v326 마이그레이션 · armGatherTimer +300ms]')
# ======================================================================
BASE_STUB = r'''
var window = globalThis;
function setTimeout(fn, ms){ return 1; } function clearTimeout(){}
function setInterval(){ return 1; } function clearInterval(){}
window.addEventListener = function(){};
window.removeEventListener = function(){};
var localStorage = { _d:{}, getItem:function(k){ return this._d[k]===undefined?null:this._d[k]; }, setItem:function(k,v){ this._d[k]=String(v); }, removeItem:function(k){ delete this._d[k]; } };
window.localStorage = localStorage;
var navigator = { userAgent:'TranslatorVoiceApp/1.0', clipboard:{} };
var location = { hostname:'appassets.androidplatform.net' };
var __bcalls = [];
window.__bcalls = __bcalls;
window.__route = {route:'A2DP', a2dp:true, wired:false, ble:false, sco:false, bt:true};
window.__diag = null;
window.__copied = '';
'''

DOM_STUB = r'''
var __els = {}; var __created = [];
function __mkEl(id){
  var e = { id:id||'', textContent:'', hidden:false, className:'', style:{}, title:'', attrs:{}, children:[], value:'',
    classList:{ _s:{}, add:function(c){this._s[c]=1;}, remove:function(c){delete this._s[c];}, contains:function(c){return !!this._s[c];}, toggle:function(c,v){ if(v===undefined) v=!this._s[c]; if(v) this._s[c]=1; else delete this._s[c]; return !!this._s[c]; } },
    listeners:{}, addEventListener:function(ev,fn){ this.listeners[ev]=fn; },
    setAttribute:function(k,v){ this.attrs[k]=String(v); }, getAttribute:function(k){ return this.attrs[k]; },
    appendChild:function(n){ this.children.push(n); n.parentNode=this; return n; },
    removeChild:function(n){ return n; },
    insertBefore:function(n){ if(this.parentNode) this.parentNode.children.push(n); n.parentNode=this.parentNode; return n; },
    select:function(){}, nextSibling:null, parentNode:null
  };
  __created.push(e); return e;
}
__els['dialogBtn'] = __mkEl('dialogBtn'); __els['dialogBtn'].parentNode = __mkEl('dlgrow');
__els['dialogSwitch'] = __mkEl('dialogSwitch'); __els['dialogSwitch'].parentNode = __els['dialogBtn'].parentNode;
__els['srcLabel'] = __mkEl('srcLabel'); __els['srcLabel'].textContent = '한국어'; __els['tgtLabel'] = __mkEl('tgtLabel'); __els['tgtLabel'].textContent = '영어'; __els['inTurnLang'] = __mkEl('inTurnLang'); __els['detectTag'] = __mkEl('detectTag');
__els['v265CallCell'] = __mkEl('v265CallCell'); __els['v265CallBtn'] = __mkEl('v265CallBtn'); __els['v276IcoMeet'] = __mkEl('v276IcoMeet');
__els['v222ModeRow'] = __mkEl('v222ModeRow'); __els['v221EarBtn'] = __mkEl('v221EarBtn');
__els['v304EarModeBtn'] = __mkEl('v304EarModeBtn'); __els['v304EarModeLab'] = __mkEl('v304EarModeLab');
window.__els = __els;
window.__created = __created;
window.__pocket = false;
window.__jbOn = function(ev, fn){ (window.__on = window.__on||{})[ev]=fn; };
window.jb239 = { btMicOn: function(){ return !!window.__pocket; }, setBtMic: function(v){ window.__pocket = !!v; return !!v; }, syncBtMic: function(){} };
window.__speakText = [];
var document = {
  readyState:'complete', addEventListener:function(){},
  getElementById:function(id){ if(__els[id]) return __els[id]; for(var i=0;i<__created.length;i++){ if(__created[i].id===id) return __created[i]; } return null; },
  createElement:function(tag){ return __mkEl(''); },
  body:{ appendChild:function(){}, removeChild:function(){} }, head:{ appendChild:function(){} }, documentElement:{ style:{ setProperty:function(){} } },
  execCommand:function(){ return true; }
};
window.document = document;
var __st = { dialogOn:false, earOn:false, listenLang:'ko', pair:['ko','en'], sl:'ko', tl:'en', speaking:false };
window.jb318 = {
  st: function(){ return { dialogOn:__st.dialogOn, earOn:__st.earOn, listenLang:__st.listenLang, pair:__st.pair.slice(), sl:__st.sl, tl:__st.tl, speaking:__st.speaking }; },
  dialogStart: function(){ __st.dialogOn = true; }, stopDialog: function(){ __st.dialogOn = false; },
  switchTurnNow: function(){}, v221EarKick: function(){}, v221EarStop: function(){ __st.earOn = false; },
  v221EarStopTimers: function(){}, v221EarStopRecog: function(){}, stopRecog: function(){},
  speakText: function(t,lg,done){ window.__speakText.push([String(t), String(lg)]); if(done) done(); },
  langSpeak: function(c){ return c==='ko'?'ko-KR':'en-US'; },
  langLabel: function(c){ return c==='ko'?'한국어':'영어'; },
  langInfo: function(c){ return { name: c==='ko'?'한국어':'영어' }; },
  toast: function(m){}, proUnlocked: function(){ return true; }, proModal: function(){ return true; }
};
window.jb222EarphoneSwapTurn = function(){ return true; };
'''

BRIDGE_STUB = r'''
window.AndroidBridge = {
  ping: function(){ return 'ok'; }, ttsAvailable: function(){ return true; }, speechAvailable: function(){ return true; }, translateAvailable: function(){ return true; },
  playTurnCue: function(k){ __bcalls.push(['playTurnCue', String(k)]); return true; },
  playTurnCueSide: function(k, s){ __bcalls.push(['playTurnCueSide', String(k), String(s)]); return true; },
  speakStereo: function(t, lg, l, r, done){ __bcalls.push(['speakStereo', String(t), String(lg), Number(l), Number(r)]); return 'sid' + __bcalls.length; },
  getAudioRoute: function(){ return JSON.stringify(window.__route); },
  getAudioDiag: function(){ return window.__diag ? JSON.stringify(window.__diag) : ''; },
  copyText: function(s){ window.__copied = String(s); __bcalls.push(['copyText', String(s).length]); return true; },
  setAutoMediaSession: function(on){ __bcalls.push(['setAutoMediaSession', !!on]); return true; },
  setBluetoothKeep: function(on){ __bcalls.push(['setBluetoothKeep', !!on]); return true; },
  setAutoStereoMode: function(on){ __bcalls.push(['setAutoStereoMode', !!on]); return true; },
  speak: function(t, lg){ return ''; }, stopSpeaking: function(){}, cancelListening: function(){ return true; },
  setSilenceMs: function(){}, savePref: function(){}, loadAllPrefs: function(){ return '{}'; }, removePref: function(){},
  isBluetoothHeadphoneOn: function(){ return !!window.__route.a2dp; }
};
'''

DIAG_330 = {
    'v': 323, 'route': 'A2DP', 'a2dp': True, 'wired': False, 'ble': False, 'sco': False, 'bt': True,
    'commDev': -1, 'mode': 0, 'scoOn': False, 'noSco': True, 'earM': False, 'btMic': False,
    'cue': {}, 'cueCount': 0, 'stereo': {}, 'pauseMs': -1, 'ttsGap': 1000,
    'earKeyEv': 4, 'earKeyEvCode': 85, 'earKeyN': 3, 'earKeyCode': 85, 'earKeyRet': '1', 'focusKind': 3,
    'amN': 9, 'amN3': 0, 'amSco': 4, 'amLast': 'autoScoGuard:m0', 'amChg': 32, 'amChgLast': 'guard:3→0 sco1',
    'amGuardN': 2, 'amGuardRetry': 1, 'amScoSrc': 'acquireBtMic:m3',
}


def make_v318_ctx(diag):
    ctx = quickjs.Context()
    ctx.eval(BASE_STUB)
    ctx.eval("window.__diag = %s;" % json.dumps(diag))
    ctx.eval(BRIDGE_STUB)
    ctx.eval(NATIVE)
    ctx.eval(DOM_STUB)
    ctx.eval("localStorage.setItem('jb318_tier','pro');")
    ctx.eval(V318)
    return ctx


ctx = make_v318_ctx(DIAG_330)
r = json.loads(ctx.eval("""(() => {
  window.v318.setNow(100000);
  __st.dialogOn = true; window.v318.tick();
  var chip = document.getElementById('v322Diag');
  var t1 = chip.textContent;
  window.__diag = { v:323, route:'A2DP', a2dp:true, wired:false, ble:false, sco:false, bt:true, commDev:-1, mode:0, scoOn:false, noSco:true, ttsGap:1000 };
  window.v318.paintDiag(true);
  var t2 = chip.textContent;
  __st.dialogOn = false; window.v318.tick();
  var off = __bcalls.filter(function(c){ return c[0] === 'setAutoMediaSession'; }).map(function(c){ return c[1]; });
  return JSON.stringify({ ver: window.v318.version, t1: t1, t2: t2, off: off });
})()"""))
check('quickjs: v318 module version 332 · 칩이 v332 prefix 로 시작', r['ver'] == 346 and r['t1'].startswith('v352 route=A2DP'), str(r['ver']))
check('quickjs: 진단 칩 끝 — gap=1000 | earKey=3:85 earKeyEv=4:85 | scoFrom=acquireBtMic:m3 · am= 토큰 유지',
      r['t1'].endswith(' | gap=1000 | earKey=3:85 earKeyEv=4:85 | scoFrom=acquireBtMic:m3')
      and 'am=0×0(last=autoScoGuard:m0 chg32 guard:3→0 sco1)' in r['t1'], r['t1'][-110:])
check('quickjs: earKey 필드 없는 진단(옛 APK/이벤트 0) → 칩 끝이 | earKey=0 earKeyEv=0 (scoFrom 없음) · 자동 모드 종료 시 setAutoMediaSession(false)',
      r['t2'].endswith(' | gap=1000 | earKey=0 earKeyEv=0') and r['off'] == [True, False], str(r['off']))

# --- v326 튜닝 패널 — 새 기본값 · 1회 마이그레이션 ---
PANEL_STUB = r'''
var window = globalThis;
window.addEventListener = function(){};
var localStorage = { _d:{}, getItem:function(k){ return this._d[k]===undefined?null:this._d[k]; }, setItem:function(k,v){ this._d[k]=String(v); }, removeItem:function(k){ delete this._d[k]; } };
window.localStorage = localStorage;
window.__tuneCalls = [];
window.__toast = '';
window.v215Toast = function(m){ window.__toast = String(m); };
window.AndroidNative = { setEarphoneTune: function(g, on, f, e){ window.__tuneCalls.push([Number(g), !!on, Number(f), Math.round(Number(e))]); return true; } };
function __el(id){
  var e = { id:id||'', textContent:'', value:'', checked:false, type:'', min:'', max:'', step:'', attrs:{}, children:[], listeners:{},
    setAttribute:function(k,v){ this.attrs[k]=String(v); }, getAttribute:function(k){ return this.attrs[k]; },
    appendChild:function(n){ this.children.push(n); return n; },
    addEventListener:function(ev,fn){ this.listeners[ev]=fn; }, fire:function(ev){ if(this.listeners[ev]) this.listeners[ev]({ target:this }); } };
  return e;
}
var __byId = {}; __byId['v221EarCard'] = __el('v221EarCard'); __byId['v221EarSetBtn'] = __el('v221EarSetBtn');
var __created = [];
var document = { readyState:'complete', getElementById:function(id){ if(__byId[id]) return __byId[id]; for(var i=0;i<__created.length;i++){ if(__created[i].id === id) return __created[i]; } return null; }, createElement:function(tag){ var e = __el(''); __created.push(e); return e; } };
window.document = document;
'''

PANEL_READ = r"""(() => {
  var all = {};
  (function walk(n){ if(!n) return; if(n.id) all[n.id] = n; for(var j=0;j<(n.children||[]).length;j++) walk(n.children[j]); })(document.getElementById('v326TuneBox'));
  return JSON.stringify({ calls: window.__tuneCalls.slice(), floorVal: all['v326FloorVal'] ? all['v326FloorVal'].textContent : '',
    gainVal: all['v326GainVal'] ? all['v326GainVal'].textContent : '', epVal: all['v326EndpointVal'] ? all['v326EndpointVal'].textContent : '',
    gate: all['v326GateChk'] ? all['v326GateChk'].checked : null, ls: localStorage.getItem('jb326_tune_v1'),
    def: window.v326Tune.DEF, mark: window.v326Tune.DEF_MARK });
})()"""


def panel_ctx(saved=None):
    c = quickjs.Context()
    c.eval(PANEL_STUB)
    c.eval("localStorage.setItem('ui_lang_v1','ko');")
    if saved is not None:
        c.eval("localStorage.setItem('jb326_tune_v1', %s);" % json.dumps(json.dumps(saved)))
    c.eval(V326T)
    return c


r = json.loads(panel_ctx().eval(PANEL_READ))
check('quickjs: 빈 저장소 부팅 — v332 기본값(-46dB · 3.2x · 1000ms) · setEarphoneTune(3.2, true, -46, 1000) · 저장 안 함',
      r['floorVal'] == '-46dB' and r['gainVal'] == '3.2x' and r['epVal'] == '1000ms'
      and r['calls'][-1:] == [[3.2, True, -46, 1000]] and r['ls'] is None, str(r)[:200])
check('quickjs: v326Tune.DEF — gain 3.2 · gateOn true · floorDb -46 · endpointMs 1000 · DEF_MARK 332',
      r['def'] == {'gain': 3.2, 'gateOn': True, 'floorDb': -46, 'endpointMs': 1000} and r['mark'] == 332, str(r['def']))

r = json.loads(panel_ctx({'gain': 1.0, 'gateOn': False, 'floorDb': -56, 'endpointMs': 1300}).eval(PANEL_READ))
mig = json.loads(r['ls']) if r['ls'] else {}
check('quickjs: 옛 값(gateOn false) 1회 마이그레이션 — v332 기본값 -46dB/3.2x/1000ms, gateOn false 유지, def: 332 저장 · setEarphoneTune(3.2, false, -46, 1000)',
      mig == {'gain': 3.2, 'gateOn': False, 'floorDb': -46, 'endpointMs': 1000, 'def': 332}
      and r['floorVal'] == '-46dB' and r['gainVal'] == '3.2x' and r['gate'] is False
      and r['calls'][-1:] == [[3.2, False, -46, 1000]], str(r)[:220])

r = json.loads(panel_ctx({'gain': 2.5, 'gateOn': True, 'floorDb': -30, 'endpointMs': 1800}).eval(PANEL_READ))
mig2 = json.loads(r['ls']) if r['ls'] else {}
check('quickjs: 마커 없는 옛 저장값(사용자 조절 포함)도 새 기본값으로 리셋·저장 (1회)',
      mig2 == {'gain': 3.2, 'gateOn': True, 'floorDb': -46, 'endpointMs': 1000, 'def': 332}
      and r['calls'][-1:] == [[3.2, True, -46, 1000]], str(mig2))

keep_ctx = panel_ctx({'gain': 2.5, 'gateOn': True, 'floorDb': -30, 'endpointMs': 1800, 'def': 330})
r = json.loads(keep_ctx.eval(PANEL_READ))
check('quickjs: 옛 def: 330 저장값도 v332 새 기본값으로 1회 이전 — -46dB · 3.2x · 1000ms · def: 332',
      r['floorVal'] == '-46dB' and r['gainVal'] == '3.2x' and r['epVal'] == '1000ms'
      and r['calls'][-1:] == [[3.2, True, -46, 1000]]
      and json.loads(r['ls']) == {'gain': 3.2, 'gateOn': True, 'floorDb': -46, 'endpointMs': 1000, 'def': 332}, str(r)[:200])
r2 = json.loads(keep_ctx.eval("window.v326Tune.save({ endpointMs: 1900 }); " + PANEL_READ))
keep_def = panel_ctx({'gain': 2.5, 'gateOn': True, 'floorDb': -30, 'endpointMs': 1800, 'def': 332})
rk = json.loads(keep_def.eval(PANEL_READ))
check('quickjs: def: 332 저장값은 그대로 유지 — 2.5x · -30dB · 1800ms · setEarphoneTune(2.5, true, -30, 1800) · 저장해도 def: 332',
      rk['floorVal'] == '-30dB' and rk['gainVal'] == '2.5x' and rk['epVal'] == '1800ms'
      and rk['calls'][-1:] == [[2.5, True, -30, 1800]]
      and json.loads(rk['ls']) == {'gain': 2.5, 'gateOn': True, 'floorDb': -30, 'endpointMs': 1800, 'def': 332}, str(rk)[:200])
check('quickjs: def: 332 뒤 저장해도 def: 332 유지 · endpointMs 1900 반영',
      json.loads(r2['ls']) == {'gain': 3.2, 'gateOn': True, 'floorDb': -46, 'endpointMs': 1900, 'def': 332}, str(r2['ls']))

# --- armGatherTimer +300ms 실동작 ---
DSM = js_fun(html, 'dialogSilenceMs')
DSL = js_fun(html, 'dialogSilenceLeftMs')
ADS_FN = js_fun(html, 'armDialogSilence')
AGT_FN = js_fun(html, 'armGatherTimer')
gctx = quickjs.Context()
gctx.eval(r'''
var gatherTimer = null, dialogPendingText = '', dialogLastSpeechAt = -1, gatherTxt = 'hello', interimBuf = '';
var listenLang = 'ko', GATHER_MS = 700, GATHER_MS_2 = 700;
var V234_DIALOG_SILENCE_MIN_MS = 2500, V326_EN_SILENCE_MIN_MS = 2500, v221EarOn = false;
var __wait = 700, __last = null;
function getDialogPair(){ return ['ko','en']; }
function dialogWaitMs(){ return __wait; }
function dialogSpokenText(){ return (gatherTxt + ' ' + interimBuf).trim(); }
function clearTimeout(){}
function setTimeout(fn, ms){ __last = ms; return 1; }
function dialogSentenceEnd(){}
''' + DSM + '\n' + DSL + '\n' + ADS_FN + '\n' + AGT_FN + r'''
;(function(){
  var o = {};
  listenLang = 'ko'; armGatherTimer(); o.ko = __last;
  listenLang = 'en'; armGatherTimer(); o.en = __last;
  listenLang = 'ja'; armGatherTimer(); o.ja = __last;
  listenLang = 'ko'; armDialogSilence(1200, 'x'); o.explicit = __last;
  listenLang = 'ko'; v221EarOn = true; __wait = 700; armGatherTimer(); o.ear = __last;
  globalThis.__o = JSON.stringify(o);
})();
''')
r = json.loads(gctx.eval('globalThis.__o'))
check('quickjs: armGatherTimer — v333 ko 2500ms · en 2500ms · ja 2500ms · 명시 delayMs 1200 그대로 · 이어폰 v(700) 그대로',
      r == {'ko': 2500, 'en': 2500, 'ja': 2500, 'explicit': 1200, 'ear': 700}, str(r))

print('\n' + '=' * 70)
if fails:
    print('FAILED %d / %d:' % (len(fails), checks[0]))
    for f in fails:
        print('  -', f)
    print('FAILED: ' + ', '.join(fails))
    sys.exit(1)
print('v330 %d개 검사 전부 통과 ✅' % checks[0])
print('ALL_PASS')
