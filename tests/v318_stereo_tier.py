# -*- coding: utf-8 -*-
"""v318 검사 — June bee v318 기능 (현재 1.0.119 / versionCode 319)
  🎧 이어폰 모드 (L/R 스테레오) + 10초 무음 자동 대기 + 3단 등급 게이트 (무료 광고 0개)

  ① 버전 319 / 1.0.119 · v319 공지 맨 위 · v318 공지 7개 국어 · 자산 SHA · esprima · index 4.29MB 이하
  ② index.html 최소 훅 — jbRequirePro(jb318TierCheck) · 일시정지 가드 · speakText 패닝 훅 · flipListen 훅
       · v202SyncFlightAlerts 등급 훅 · v265CallOpen AI 튜터 숨김 가드 · window.jb318 내부 훅
  ③ MainActivity.kt / DeepgramSpeech.kt — AudioDeviceCallback · getAudioRoute · routeClassNow
       · playTurnCueSide(인터리브 스테레오 PCM + CHANNEL_OUT_STEREO) · 자동모드 MediaSession
       · dispatchEarphoneOneTouch → jb316EarKey + 디바운스 · onSilencePause · SILENCE_PAUSE_MS=10s
  ④ modules/v318-stereo-tier.js — 정적 앵커 (버튼·등급·플래그·L/R 매핑·오프라인팩 잠금·동행·번개 무료개방)
  ⑤ quickjs 실동작 — 등급 게이트 · 핸즈프리 20회 · 오프라인 팩 · 동행·번개 오픈 베타 · L/R 패닝 · 배지
       · 10초 무음 대기/재개 · 이어폰 버튼 · 스테레오 버튼

  python3 tests/v318_stereo_tier.py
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
JAVA = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice')
KT = open(os.path.join(JAVA, 'MainActivity.kt'), encoding='utf-8').read()
DG_KT = open(os.path.join(JAVA, 'DeepgramSpeech.kt'), encoding='utf-8').read()
html = open(HTML_PATH, encoding='utf-8').read()
MOD_DIR = os.path.join(ROOT, 'modules')
NOTICES = open(os.path.join(MOD_DIR, 'notices.js'), encoding='utf-8').read()
V160 = open(os.path.join(MOD_DIR, 'v160-i18n.js'), encoding='utf-8').read()
V318 = open(os.path.join(MOD_DIR, 'v318-stereo-tier.js'), encoding='utf-8').read()
LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]')

checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-84s %s' % (name[:84], detail))
    else:
        fails.append(name)
        print('  FAIL %-84s %s' % (name[:84], detail))


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def func_src(src, name):
    i = src.find('function ' + name + '(')
    if i < 0:
        return ''
    j = src.find('{', i)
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
    if i < 0:
        return ''
    j = src.find('{', i)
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


# ======================================================================
print('\n[① 버전 319 / 1.0.119 · v319 공지 맨 위 · v318 공지 7개 국어 · 자산 SHA · esprima · 4.29MB]')
# ======================================================================
check('build.gradle.kts versionCode 319 · versionName "1.0.119"',
      re.search(r'versionCode\s*=\s*319\b', GRADLE_TXT) is not None and 'versionName = "1.0.119"' in GRADLE_TXT)
check('index.html 버전 표기 — 1.0.119 푸터 2곳 · V265_VERSION/V265_VERSION_CODE 319 · 폴백 1.0.119 · 1.0.117 잔존 0',
      html.count('June bee Version 1.0.119') == 2
      and "var V265_VERSION = '1.0.' + '119', V265_VERSION_CODE = 319;" in html
      and "ver = '1.0.' + '119'" in html
      and '1.0.117' not in html and '1.0.114' not in html)
check('v160-i18n appVersion 7개 국어 1.0.119 · 1.0.117 잔존 0',
      V160.count('June bee Version 1.0.119') == 7 and '1.0.117' not in V160)
check('v319·v318 공지 카드 7개 국어 noticeBody 맨 위 · v317 아래',
      NOTICES.count('✨ June bee v318 업데이트') == 7
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v319 업데이트" % lg) in NOTICES for lg in LANGS)
      and NOTICES.find('✨ June bee v319 업데이트') < NOTICES.find('✨ June bee v318 업데이트') < NOTICES.find('✨ June bee v317 업데이트'))
cards = re.findall(r'✨ June bee v318 업데이트</b><span class="ntx">([^<]*)</span>', NOTICES)
check('v318 공지 — 비한국어 6개 국어 한글 0건',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)], str(len(cards)))
check('v318 공지 한국어 — L/R 스테레오 · 10초 무음 대기 · 3단 등급(무료 자동 10회·핸즈프리 20회·오프라인 팩·동행·번개 무료 개방·프리미엄)',
      all(k in cards[0] for k in ['L/R 스테레오', '10초 무음', '자동 모드 10회', '핸즈프리 20회', '오프라인 팩', '동행·번개', '프리미엄', '무료 개방', '광고 없이']))
check('index.html 4,290,000 B 이하 유지', os.path.getsize(HTML_PATH) <= 4290000,
      '%d B (여유 %d B)' % (os.path.getsize(HTML_PATH), 4290000 - os.path.getsize(HTML_PATH)))
check('index.html ↔ assets/index.html 바이트 동일 SHA-256', sha(HTML_PATH) == sha(os.path.join(ASSETS, 'index.html')))
for m in ['notices.js', 'v160-i18n.js', 'v318-stereo-tier.js']:
    check('module %s ↔ assets 바이트 동일 SHA-256' % m,
          sha(os.path.join(MOD_DIR, m)) == sha(os.path.join(ASSETS, 'modules', m)))
blocks = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
bad_js = []
for bi, b in enumerate(blocks):
    if not b.strip():
        continue
    try:
        esprima.parseScript(b)
    except Exception as exc:  # noqa: BLE001
        bad_js.append('block %d: %s' % (bi, str(exc)[:100]))
check('esprima — index.html 인라인 <script> 문법 통과 (%d블록)' % len([b for b in blocks if b.strip()]), not bad_js, str(bad_js))
bad_m = []
for m, src in [('v318-stereo-tier.js', V318), ('notices.js', NOTICES), ('v160-i18n.js', V160)]:
    try:
        esprima.parseScript(src)
    except Exception as exc:  # noqa: BLE001
        bad_m.append(m + ':' + str(exc)[:80])
check('esprima — v318 module · notices · v160 문법 통과', not bad_m, str(bad_m))
check('index.html 스크립트 훅 — v313-perf.js 다음에 modules/v318-stereo-tier.js',
      html.find('<script src="modules/v313-perf.js"></script>') < html.find('<script src="modules/v318-stereo-tier.js"></script>'))

# ======================================================================
print('\n[② index.html 최소 훅 — 등급 게이트 · 일시정지 가드 · 패닝/차례 훅 · 숨김 가드]')
# ======================================================================
jrp = func_src(html, 'jbRequirePro')
check('jbRequirePro 첫 줄 — window.jb318TierCheck(feature) 훅',
      'window.jb318TierCheck === \'function\'' in jrp and 'return window.jb318TierCheck(feature);' in jrp)
guard = "window.jb318Paused && window.jb318Paused()"
for fn, ret in [('dialogStart', 'return;'), ('flipListen', 'return;'), ('switchTurnNow', 'return;'),
                ('v221EarListen', 'return false;'), ('v221EarKick', 'return false;'), ('v230EarKick', 'return false;'),
                ('v243EarPulse', 'return false;'), ('v177WakeAuto', 'return false;'), ('v177ResumeAuto', 'return false;')]:
    src = func_src(html, fn)
    head = src[:src.find('\n') + 400] if src else ''
    check('%s — 10초 무음 대기 가드 (jb318Paused → 조기 반환)' % fn,
          guard in head and ret in head)
st = func_src(html, 'speakText')
check('speakText — 자동모드 L/R 패닝 훅 (jb318SpeakPan → beatDone, AND.tts 앞)',
      'window.jb318SpeakPan(text, code, function(){ beatDone(); }, duck)' in st
      and st.find('jb318SpeakPan') < st.find('if(AND && AND.tts){'))
fl = func_src(html, 'flipListen')
check('flipListen — 차례 전환 끝에 jb318OnFlip(next) 훅', 'window.jb318OnFlip(next)' in fl)
fa = func_src(html, 'v202SyncFlightAlerts')
check('v202SyncFlightAlerts — 무료 등급 차단 훅 (jb318FlightAllowed · setFlightAlerts([]) )',
      'window.jb318FlightAllowed' in fa and "setFlightAlerts('[]', 'out')" in fa)
co = func_src(html, 'v265CallOpen')
check('v265CallOpen 첫 줄 — AI 튜터 출시 숨김 가드 (window.JB_TUTOR_ENABLED !== true → return false)',
      'window.JB_TUTOR_ENABLED !== true' in co[:200])
check('window.jb318 내부 훅 — st · dialogStart · stopDialog · flipListen · switchTurnNow · speakText · proModal',
      'window.jb318 = {' in html
      and all(k in html for k in ['st: function(){ return { dialogOn:!!dialogOn, earOn:!!v221EarOn, listenLang:listenLang, pair:v221Pair()',
                                   'dialogStart: dialogStart, stopDialog: stopDialog, flipListen: flipListen, switchTurnNow: switchTurnNow',
                                   'speakText: speakText', 'proModal: function()']))

# ======================================================================
print('\n[③ MainActivity.kt / DeepgramSpeech.kt — AudioDeviceCallback · 스테레오 띵 · MediaSession · 10초 무음]')
# ======================================================================
check('MainActivity — onCreate 에서 registerAudioRouteCallback() · onDestroy 에서 unregisterAudioRouteCallback()',
      'registerAudioRouteCallback()' in KT and 'unregisterAudioRouteCallback()' in KT)
reg = kt_fun(KT, 'registerAudioRouteCallback')
check('registerAudioRouteCallback — android.media.AudioDeviceCallback 등록 · added/removed → emitAudioRoute',
      'android.media.AudioDeviceCallback' in reg and 'registerAudioDeviceCallback' in reg
      and 'onAudioDevicesAdded' in reg and 'onAudioDevicesRemoved' in reg and 'emitAudioRoute()' in reg)
em = kt_fun(KT, 'emitAudioRoute')
check('emitAudioRoute — emit("audioRoute", route/a2dp/wired/ble/sco/bt)',
      'emit("audioRoute"' in em and '"a2dp" to a2dp' in em and '"wired" to wired' in em and '"sco" to sco' in em)
rc = kt_fun(KT, 'routeClassNow')
check('routeClassNow — A2DP / WIRED / BLE / SCO / SPEAKER 분류',
      all(k in rc for k in ['"A2DP"', '"WIRED"', '"BLE"', '"SCO"', '"SPEAKER"', 'TYPE_BLUETOOTH_A2DP', 'TYPE_WIRED_HEADSET']))
check('getAudioRoute @JavascriptInterface — JSON 으로 경로 반환',
      'fun getAudioRoute(): String' in KT and 'org.json.JSONObject().put("route", routeClassNow())' in KT)
ptc = KT[KT.find('fun playTurnCueSide('):KT.find('fun playTurnCueSide(') + 500]
check('playTurnCueSide @JavascriptInterface — kind · side("L"|"R"|"both") → playEarCue(other, sd)',
      '@JavascriptInterface' in KT[KT.find('fun playTurnCueSide(') - 60:KT.find('fun playTurnCueSide(')]
      and '"L", "l", "left" -> "L"' in ptc and '"R", "r", "right" -> "R"' in ptc and 'playEarCue(other, sd)' in ptc)
check('playTurnCue(1인자) — 기존 호환 유지 (playEarCue(other, "both"))', 'playEarCue(other, "both")' in KT)
pec = kt_fun(KT, 'playEarCue')
check('playEarCue — 인터리브 스테레오 PCM (ShortArray(total * 2) · pcm[i * 2] / pcm[i * 2 + 1])',
      'val pcm = ShortArray(total * 2)' in pec and 'pcm[i * 2] = if (useL) v else 0' in pec
      and 'pcm[i * 2 + 1] = if (useR) v else 0' in pec and 'val useL = (side != "R")' in pec and 'val useR = (side != "L")' in pec)
check('playEarCue — AudioTrack CHANNEL_OUT_STEREO (모노 CHANNEL_OUT_MONO 제거)',
      'AudioFormat.CHANNEL_OUT_STEREO' in pec and 'AudioFormat.CHANNEL_OUT_MONO' not in pec
      and 'getMinBufferSize(rate, AudioFormat.CHANNEL_OUT_STEREO' in pec)
check('자동모드 MediaSession — setAutoMediaSession · startAutoMediaSession · stopAutoMediaSession',
      'fun setAutoMediaSession(on: Boolean)' in KT
      and 'private fun startAutoMediaSession()' in KT and 'private fun stopAutoMediaSession()' in KT)
ams = kt_fun(KT, 'startAutoMediaSession')
check('startAutoMediaSession — onMediaButtonEvent / onPlay·onPause·onSkipToNext·onSkipToPrevious·onStop → dispatchEarphoneOneTouch',
      all(k in ams for k in ['onMediaButtonEvent', 'isEarOneTouchKey(code)', 'dispatchEarphoneOneTouch(code)', 'STATE_PLAYING', 'isActive = true']))
check('JB_CHAT 무관 — 이어폰 버튼 1번 JS 진입점: window.jb316EarKey 우선 · 없으면 jb222EarphoneSwapTurn',
      "typeof window.jb316EarKey==='function'" in KT and 'window.jb316EarKey(' in KT and 'jb222EarphoneSwapTurn' in KT)
dsp = KT[KT.find('fun dispatchEarphoneOneTouch(keyCode: Int)'):KT.find('fun dispatchEarphoneOneTouch(keyCode: Int)') + 900]
check('dispatchEarphoneOneTouch — 320ms 디바운스 (lastEarKeyAt)', 'lastEarKeyAt' in dsp and '< 320L' in dsp)
sdg = KT[KT.find('private fun startDeepgram('):]
check('startDeepgram Callback — onSilencePause → emit("silencePause")',
      'override fun onSilencePause()' in sdg and 'emit("silencePause"' in sdg)
check('DeepgramSpeech — SILENCE_PAUSE_MS = 10_000L · Callback.onSilencePause() 기본 빈 구현 · Session.silencePaused',
      'const val SILENCE_PAUSE_MS = 10_000L' in DG_KT and 'fun onSilencePause() {}' in DG_KT
      and 'var silencePaused = false' in DG_KT)
check('DeepgramSpeech runSession — lastActivityWall · nowAct - lastActivityWall >= SILENCE_PAUSE_MS → silencePaused',
      'var lastActivityWall = SystemClock.uptimeMillis()' in DG_KT
      and 'nowAct - lastActivityWall >= SILENCE_PAUSE_MS' in DG_KT and 's.silencePaused = true' in DG_KT)
check('DeepgramSpeech 종료 분기 — silencePaused && !cancelled && !stopRequested → closeWebSocket · onSilencePause() · onEnd()',
      'if (s.silencePaused && !s.cancelled && !s.stopRequested)' in DG_KT
      and 'callback.onSilencePause()' in DG_KT)

# ======================================================================
print('\n[④ modules/v318-stereo-tier.js — 정적 앵커]')
# ======================================================================
check('버튼 주입 — #v318StereoBtn (dialogBtn.nextSibling) · #v316PauseBtn (dialogSwitch.nextSibling)',
      "sb.id = 'v318StereoBtn'" in V318 and "dialogBtn.parentNode.insertBefore(sb, dialogBtn.nextSibling)" in V318
      and "pb.id = 'v316PauseBtn'" in V318 and "ds.parentNode.insertBefore(pb, ds.nextSibling)" in V318)
check('10초 무음 상수 PAUSE_SILENCE_MS = 10000 · FREE_AUTO_MAX = 10 · FREE_EAR_MAX = 20',
      'var PAUSE_SILENCE_MS = 10000;' in V318 and 'var FREE_AUTO_MAX = 10;' in V318 and 'var FREE_EAR_MAX = 20;' in V318)
check('jbGetTier() — free|pro|premium · localStorage.jb318_tier · 기본은 jbProUnlocked() 이면 pro 아니면 free',
      'function jbGetTier()' in V318 and "var LS_TIER = 'jb318_tier';" in V318
      and "if(dev === 'free' || dev === 'pro' || dev === 'premium') return dev;" in V318
      and "return 'pro';" in V318 and "return 'free';" in V318
      and "window.jbGetTier = jbGetTier;" in V318)
check('등급 게이트 — free 자동 10회 / 핸즈프리 20회 / 오프라인 팩 pro+ / L/R 스테레오 pro / 듀얼 2× premium / 항공 지연·귀국 pro',
      all(k in V318 for k in ["if(tier === 'free') return freeTurns() < FREE_AUTO_MAX;",
                              'function jb318OfflineAllowed(){ return jbGetTier() !== \'free\'; }',
                              "else if(kind === 'earTurns') key = 'freeEarTurnsEnd';",
                              "else if(kind === 'handsfreeDual') key = 'premiumNeedEarDual';",
                              "function jb318FlightAllowed(){ return jbGetTier() !== 'free'; }",
                              "else if(id === 'v210RetModeBtn'){"]))
check('🤝 동행·번개 — JB_CHAT_OPEN_BETA = true 플래그 · 지금 전 등급 무료 개방 · 화면엔 👑 PREMIUM 마크',
      'window.JB_CHAT_OPEN_BETA = true' in V318
      and 'function chatMeetOpen(){ try{ return window.JB_CHAT_OPEN_BETA === true; }catch(e){ return false; } }' in V318
      and 'function chatMeetAllowed(){ return chatMeetOpen() ? true : (jbGetTier() === \'premium\'); }' in V318
      and "mk.textContent = '👑 PREMIUM'" in V318 and "mk.id = 'v318MeetPremMark'" in V318
      and "if(!chatMeetAllowed()){ block = true; if(tier === 'free') guidePro('meet'); else guidePremium('meet'); }" in V318)
check('🎓 AI 튜터 출시 숨김 유지 (JB_TUTOR_ENABLED=false · #v265CallCell/#v265CallBtn 숨김) · 광고 0개 (JB318_ADS_ENABLED=false)',
      'window.JB_TUTOR_ENABLED = false' in V318 and "el('v265CallCell')" in V318 and "el('v265CallBtn')" in V318
      and 'window.JB318_ADS_ENABLED = false' in V318)
check('L/R 매핑 — pair[0] → L · pair[1] → R · cueKindOf(R)=other / L=my',
      'function sideOf(langCode, pair)' in V318 and "if(c && base(p[0]) === c) return 'L';" in V318
      and "if(c && base(p[1]) === c) return 'R';" in V318
      and "function cueKindOf(langCode, pair){\n    return sideOf(langCode, pair) === 'R' ? 'other' : 'my';" in V318.replace('\r', ''))
check('소리 — playSideCue(playTurnCueSide → playTurnCue 폴백) · sideGuide(AndroidNative.speakStereo) · commonGuide(speakText) · playBothCue',
      "A.playTurnCueSide(String(kind), String(side))" in V318 and "A.playTurnCue(String(kind))" in V318
      and "A.speakStereo(guideTextFor(langCode), tag, lv, rv" in V318 and "h.speakText(guideTextFor(lg), lg" in V318)
check('L/R 배지 — srcLabel/tgtLabel 앞에 "L · "/"R · " · #inTurnLang "🎤 L · " · 이어폰 해제 시 복귀',
      'function paintBadges(force)' in V318 and "var wantS = sideOf(sl, pair) + ' · ' + nameSL;" in V318
      and "var wantIn = '🎤 ' + sd + ' · ' + rest;" in V318 and "replace(BADGE_RE, '')" in V318)
check('패닝 볼륨 — me(내가 말함) {left 0.3 · right 1.0} · other {left 1.0 · right 0}',
      "var left = (speaker === 'me') ? 0.3 : 1.0;" in V318 and "var right = (speaker === 'me') ? 1.0 : 0;" in V318)
check('이어폰 버튼 1번 — jb316EarKey: 대기 중이면 resume(차례 유지) 아니면 자동모드 switchTurnNow · 핸즈프리는 jb222EarphoneSwapTurn',
      'function jb316EarKey(keyCode)' in V318 and 'if(paused) return resume();' in V318
      and "if(h && typeof h.switchTurnNow === 'function') h.switchTurnNow();" in V318
      and 'window.jb222EarphoneSwapTurn(keyCode)' in V318)
check('일시정지 가드 함수 노출 — window.jb318Paused · window.jb318OnFlip · window.jb318SpeakPan · window.jb318TierCheck · window.jb316EarKey',
      all(k in V318 for k in ['window.jb318Paused = jb318Paused;', 'window.jb318OnFlip = jb318OnFlip;',
                               'window.jb318SpeakPan = jb318SpeakPan;', 'window.jb318TierCheck = jb318TierCheck;',
                               'window.jb316EarKey = jb316EarKey;']))
check('오프라인 팩 클릭 가로채기 — #offpack/#packModal · v258SetOffline · packTranslate 등 free 잠금 · downloadModel 래퍼',
      "v258SetOffline:1" in V318 and "inOfflineBox" in V318 and 'wrapOfflineNative' in V318 and "A.downloadModel = function(lang){" in V318)
check('모듈 자체 문구 7개 국어 (V318_T) — L/R 스테레오 버튼·⏸ 대기/▶ 재개·안내·등급 안내',
      all(k in V318 for k in ['stereoBtn:{ko:', 'pauseBtn:{ko:', 'resumeBtn:{ko:', 'pauseGuide:{', 'proNeedStereo:{ko:', 'premiumNeedHandsfree:{ko:', 'premiumNeedEarDual:{ko:', 'freeTurnsEnd:{ko:', 'freeEarTurnsEnd:{ko:', 'proNeedOffline:{ko:']))

# ======================================================================
print('\n[⑤ quickjs 실동작 — 등급 게이트 · L/R 패닝 · 10초 무음 대기 · 이어폰 버튼]')
# ======================================================================
STUB = r'''
var __els = {}; var __created = [];
function __mkEl(id){
  var e = { id:id||'', textContent:'', hidden:false, className:'', style:{}, title:'', attrs:{}, children:[],
    classList:{ _s:{}, add:function(c){this._s[c]=1;}, remove:function(c){delete this._s[c];}, contains:function(c){return !!this._s[c];}, toggle:function(c,v){ if(v===undefined) v=!this._s[c]; if(v) this._s[c]=1; else delete this._s[c]; return !!this._s[c]; } },
    listeners:{}, addEventListener:function(ev,fn){ this.listeners[ev]=fn; },
    setAttribute:function(k,v){ this.attrs[k]=String(v); }, getAttribute:function(k){ return this.attrs[k]; },
    appendChild:function(n){ this.children.push(n); n.parentNode=this; return n; },
    insertBefore:function(n){ if(this.parentNode) this.parentNode.children.push(n); n.parentNode=this.parentNode; return n; },
    nextSibling:null, parentNode:null
  };
  __created.push(e);
  return e;
}
__els['dialogBtn'] = __mkEl('dialogBtn'); __els['dialogBtn'].parentNode = __mkEl('dlgrow');
__els['dialogBtn'].click = function(){ __calls.dialogBtnClick++; __st.dialogOn = true; };
__els['dialogSwitch'] = __mkEl('dialogSwitch'); __els['dialogSwitch'].parentNode = __els['dialogBtn'].parentNode;
__els['srcLabel'] = __mkEl('srcLabel'); __els['tgtLabel'] = __mkEl('tgtLabel'); __els['inTurnLang'] = __mkEl('inTurnLang');
__els['v265CallCell'] = __mkEl('v265CallCell'); __els['v265CallBtn'] = __mkEl('v265CallBtn');
__els['v276IcoMeet'] = __mkEl('v276IcoMeet');
var document = { readyState:'complete', head:{appendChild:function(){}}, body:{appendChild:function(){}}, documentElement:{style:{setProperty:function(){}}},
  getElementById:function(id){ if(__els[id]) return __els[id]; for(var i=0;i<__created.length;i++){ if(__created[i].id===id) return __created[i]; } return null; },
  createElement:function(tag){ return __mkEl(''); }, addEventListener:function(){} };
var localStorage = { _d:{}, getItem:function(k){ return this._d[k]===undefined?null:this._d[k]; }, setItem:function(k,v){ this._d[k]=String(v); }, removeItem:function(k){ delete this._d[k]; } };
function setInterval(){ return 1; } function setTimeout(){ return 1; } function clearTimeout(){} function clearInterval(){}
var window = globalThis;
window.localStorage = localStorage; window.document = document;
window.addEventListener = function(ev,fn){ window.__winClick = fn; }; window.dispatchEvent = function(){};
window.__jbOn = function(ev, fn){ (window.__on = window.__on||{})[ev]=fn; };
var __calls = { cue: [], stereo: [], speak: [], swap: 0, switchTurn: 0, stopDialog: 0, dialogStart: 0, earKick: 0, cancel: 0, media: [], toast:'', dialogBtnClick:0, earStop:0, dl:0 };
window.AndroidNative = {
  getAudioRoute: function(){ return JSON.stringify(window.__route || {route:'SPEAKER',a2dp:false,wired:false,ble:false,sco:false,bt:false}); },
  playTurnCueSide: function(k,s){ __calls.cue.push([k,s]); return true; },
  playTurnCue: function(k){ __calls.cue.push([k,'both']); return true; },
  speakStereo: function(t,lang,l,r,done){ __calls.stereo.push([String(t).slice(0,12),lang,l,r]); if(done) done(); return 'id1'; },
  setAutoMediaSession: function(on){ __calls.media.push(on); return true; },
  cancelListening: function(){ __calls.cancel++; return true; },
  downloadModel: function(lang){ __calls.dl++; }
};
var __st = { dialogOn:false, earOn:false, listenLang:'ko', pair:['ko','en'], sl:'ko', tl:'en', speaking:false };
window.jb318 = {
  st: function(){ return { dialogOn:__st.dialogOn, earOn:__st.earOn, listenLang:__st.listenLang, pair:__st.pair.slice(), sl:__st.sl, tl:__st.tl, speaking:__st.speaking }; },
  dialogStart: function(){ __calls.dialogStart++; }, stopDialog: function(){ __calls.stopDialog++; __st.dialogOn = false; },
  switchTurnNow: function(){ __calls.switchTurn++; }, v221EarKick: function(){ __calls.earKick++; }, v221EarStop: function(){ __calls.earStop++; __st.earOn=false; },
  v221EarStopTimers: function(){}, v221EarStopRecog: function(){}, stopRecog: function(){},
  speakText: function(t,lg,done){ __calls.speak.push([String(t).slice(0,10), lg]); if(done) done(); },
  langSpeak: function(c){ return c==='ko'?'ko-KR':'en-US'; }, langLabel: function(c){ return c==='ko'?'한국어':'영어'; }, toast: function(m){ __calls.toast = m; },
  proUnlocked: function(){ return !!window.__proUnlocked; }, proModal: function(){ __calls.proModal=(__calls.proModal||0)+1; return true; }
};
window.jb222EarphoneSwapTurn = function(){ __calls.swap++; return true; };
'''
ctx = quickjs.Context()
ctx.eval(STUB)
ctx.eval(V318)
E = lambda js: ctx.eval(js)
J = lambda js: json.loads(ctx.eval(js))

r = J("JSON.stringify({tier:window.jbGetTier(), ver:window.v318.version})")
check('quickjs: 기본 등급 — 체험 아님 → free · window.v318.version = 319', r['tier'] == 'free' and r['ver'] == 319, str(r))
r = J("window.__proUnlocked = true; JSON.stringify({tier:window.jbGetTier()})")
check('quickjs: 기본 등급 — jbProUnlocked() (30일 체험 중) → pro (기존 체험 흐름 호환)', r['tier'] == 'pro', str(r))
r = J("window.__proUnlocked = false; window.v318.setTier('premium'); JSON.stringify({tier:window.jbGetTier()})")
check('quickjs: jb318_tier 저장값(premium) 우선', r['tier'] == 'premium', str(r))

# --- 무료 자동 모드 10회 ---
r = J("window.v318.resetState(); window.v318.setTier('free'); window.v318.freeReset(); window.v318.setNow(1000); var g=[]; for(var i=0;i<10;i++){ g.push(window.v318.tierCheck('dialog')); __st.dialogOn=true; window.jb318OnFlip('en'); } JSON.stringify({gates:g, turns:window.v318.freeTurns(), after:window.v318.tierCheck('dialog')})")
check('quickjs: free 자동 모드 — 1~10회차 허용 → 10회 후 tierCheck(\'dialog\') false',
      r['gates'] == [True] * 10 and r['turns'] == 10 and r['after'] is False, str(r))
r = J("window.v318.setTier('pro'); JSON.stringify({gate:window.v318.tierCheck('dialog')})")
check('quickjs: pro 자동 모드 무제한 허용', r['gate'] is True, str(r))
r = J("window.v318.setTier('free'); __st.dialogOn=true; window.v318.freeReset(); for(var i=0;i<10;i++){ window.jb318OnFlip('en'); } var pm0=(__calls.proModal||0); window.v318.tick(); JSON.stringify({stopped:__calls.stopDialog>0, proModal:(__calls.proModal||0)-pm0, dialogOn:__st.dialogOn})")
check('quickjs: free 자동 모드 10회 소진 → tick 이 자동모드 종료 + PRO 안내(proModal)',
      r['stopped'] is True and r['proModal'] >= 1 and r['dialogOn'] is False, str(r))

# --- 무료 핸즈프리 20회 ---
r = J("window.v318.setTier('free'); window.v318.earReset(); __st.earOn=false; window.v318.setNow(50000); var ev={target:{id:'v221EarBtn', parentNode:null}, preventDefault:function(){this.prevented=true;}}; window.v318.clickCapture(ev); var g=window.v318.tierCheck('dialog'); JSON.stringify({blocked:!!ev.prevented, gate:g})")
check('quickjs: free 핸즈프리 — 클릭 허용 + v221EarStart 내부 dialog 게이트 허용 (1회차)',
      r['blocked'] is False and r['gate'] is True, str(r))
r = J("window.v318.earReset(); for(var i=0;i<20;i++){ localStorage.setItem('jb318_free_ear_turns', String(i+1)); } __st.earOn=false; window.v318.setNow(52000); var ev={target:{id:'v221EarBtn', parentNode:null}, preventDefault:function(){this.prevented=true;}}; window.v318.clickCapture(ev); JSON.stringify({blocked:!!ev.prevented, turns:window.v318.earTurns()})")
check('quickjs: free 핸즈프리 20회 소진 → 클릭 차단 + 프리미엄 안내',
      r['blocked'] is True and r['turns'] == 20, str(r))
r = J("window.v318.setTier('free'); window.v318.earReset(); localStorage.setItem('jb318_free_ear_turns','20'); __st.earOn=true; window.v318.setNow(53000); window.v318.tick(); JSON.stringify({earStop:__calls.earStop>0, earOn:__st.earOn})")
check('quickjs: free 핸즈프리 20회째 → tick 이 핸즈프리 종료(프리미엄 안내)',
      r['earStop'] is True and r['earOn'] is False, str(r))
r = J("window.v318.setTier('pro'); window.v318.earReset(); __st.earOn=false; window.v318.setNow(54000); var ev={target:{id:'v221EarBtn', parentNode:null}, preventDefault:function(){this.prevented=true;}}; window.v318.clickCapture(ev); JSON.stringify({blocked:!!ev.prevented})")
check('quickjs: pro 핸즈프리 — 프리미엄 전용이라 차단', r['blocked'] is True, str(r))
r = J("window.v318.setTier('premium'); __st.earOn=false; window.v318.setNow(56000); var ev={target:{id:'v221EarBtn', parentNode:null}, preventDefault:function(){this.prevented=true;}}; window.v318.clickCapture(ev); JSON.stringify({blocked:!!ev.prevented, gate:window.v318.tierCheck('dialog')})")
check('quickjs: premium 핸즈프리 — 허용 + 게이트 허용', r['blocked'] is False and r['gate'] is True, str(r))
r = J("window.v318.setTier('free'); var ev={target:{id:'v304EarModeBtn', parentNode:null}, preventDefault:function(){this.prevented=true;}}; window.v318.clickCapture(ev); JSON.stringify({blocked:!!ev.prevented})")
check('quickjs: 핸즈프리 이어폰(듀얼 2× · 👖 주머니) — free 차단 (premium 전용)', r['blocked'] is True, str(r))
r = J("window.v318.setTier('premium'); var ev={target:{id:'v304EarModeBtn', parentNode:null}, preventDefault:function(){this.prevented=true;}}; window.v318.clickCapture(ev); JSON.stringify({blocked:!!ev.prevented})")
check('quickjs: 핸즈프리 이어폰(듀얼 2× · 👖 주머니) — premium 허용', r['blocked'] is False, str(r))

# --- 오프라인 팩 ---
r = J("window.v318.setTier('free'); var ev={target:{id:'v258SetOffline', parentNode:null}, preventDefault:function(){this.prevented=true;}}; window.v318.clickCapture(ev); var dl0=__calls.dl; window.AndroidNative.downloadModel('ko'); JSON.stringify({blocked:!!ev.prevented, offlineAllowed:window.v318.offlineAllowed(), dlDelta:__calls.dl-dl0})")
check('quickjs: free 오프라인 팩 — 클릭 차단 · offlineAllowed=false · downloadModel 차단',
      r['blocked'] is True and r['offlineAllowed'] is False and r['dlDelta'] == 0, str(r))
r = J("window.v318.setTier('pro'); var ev={target:{id:'v258SetOffline', parentNode:null}, preventDefault:function(){this.prevented=true;}}; window.v318.clickCapture(ev); var dl0=__calls.dl; window.AndroidNative.downloadModel('ko'); JSON.stringify({blocked:!!ev.prevented, offlineAllowed:window.v318.offlineAllowed(), dlDelta:__calls.dl-dl0})")
check('quickjs: pro 오프라인 팩 — 허용 · offlineAllowed=true · downloadModel 동작',
      r['blocked'] is False and r['offlineAllowed'] is True and r['dlDelta'] == 1, str(r))

# --- 동행·번개 오픈 베타 ---
r = J("JSON.stringify({flag:window.JB_CHAT_OPEN_BETA, free:window.v318.chatMeetAllowed()})")
r2 = J("window.v318.setTier('pro'); JSON.stringify({pro:window.v318.chatMeetAllowed()})")
r3 = J("window.v318.setTier('premium'); JSON.stringify({premium:window.v318.chatMeetAllowed()})")
check('quickjs: 🤝 동행·번개 — JB_CHAT_OPEN_BETA=true 이면 free/pro/premium 모두 허용',
      r['flag'] is True and r['free'] is True and r2['pro'] is True and r3['premium'] is True, str(r))
r = J("window.v318.setTier('free'); var ev={target:{id:'v276IcoMeet', parentNode:null}, preventDefault:function(){this.prevented=true;}}; window.v318.clickCapture(ev); JSON.stringify({blocked:!!ev.prevented})")
check('quickjs: 동행·번개 클릭 — 오픈 베타 중에는 free 도 차단되지 않음', r['blocked'] is False, str(r))
r = J("window.JB_CHAT_OPEN_BETA = false; var ev={target:{id:'v276IcoMeet', parentNode:null}, preventDefault:function(){this.prevented=true;}}; window.v318.clickCapture(ev); var f=window.v318.chatMeetAllowed(); JSON.stringify({blocked:!!ev.prevented, freeAllowed:f})")
r2 = J("window.v318.setTier('premium'); JSON.stringify({premium:window.v318.chatMeetAllowed()})")
check('quickjs: JB_CHAT_OPEN_BETA=false 스위치 하나로 premium 전용 잠금 (free 차단 · premium 허용)',
      r['blocked'] is True and r['freeAllowed'] is False and r2['premium'] is True, str(r))
E("window.JB_CHAT_OPEN_BETA = true;")
r = E("document.getElementById('v276IcoMeet').children.length ? document.getElementById('v276IcoMeet').children[0].textContent : ''")
check('quickjs: 동행·번개 버튼에 👑 PREMIUM 마크 표시 (PRO 아님)', r == '👑 PREMIUM', str(r))

# --- L/R 스테레오 · 배지 · 패닝 ---
r = J("window.v318.resetState(); window.v318.setTier('pro'); __st.dialogOn=false; __st.earOn=false; window.v318.setNow(100000); window.__route={route:'A2DP',a2dp:true}; window.v318.clearRouteOverride(); window.v318.queryRoute(); __st.listenLang='ko'; __st.sl='ko'; __st.tl='en'; __st.pair=['ko','en']; var c0=__calls.cue.length; __st.dialogOn=true; window.v318.tick(); JSON.stringify({cue:__calls.cue.slice(c0), src:document.getElementById('srcLabel').textContent, tgt:document.getElementById('tgtLabel').textContent, stereoOn:window.v318.isStereoOn(), media:__calls.media})")
check('quickjs: 자동모드 시작 + A2DP — 차례 쪽(L) 띵 · srcLabel "L · 한국어" · tgtLabel "R · 영어" · 자동모드 MediaSession 켜짐',
      r['cue'] == [['my', 'L']] and r['src'] == 'L · 한국어' and r['tgt'] == 'R · 영어' and r['stereoOn'] is True and r['media'][-1:] == [True], str(r))
r = J("__st.listenLang='en'; __st.sl='en'; __st.tl='ko'; var c0=__calls.cue.length; window.jb318OnFlip('en'); JSON.stringify({cue:__calls.cue.slice(c0), src:document.getElementById('srcLabel').textContent, tgt:document.getElementById('tgtLabel').textContent, inT:document.getElementById('inTurnLang').textContent})")
check('quickjs: 차례가 R(영어)로 넘어감 — 띵 other/R · 배지 "R · 영어" / "L · 한국어" · inTurnLang "🎤 R · "',
      r['cue'] == [['other', 'R']] and r['src'] == 'R · 영어' and r['tgt'] == 'L · 한국어' and r['inT'].startswith('🎤 R · '), str(r))
r = J("var s0=__calls.stereo.length; window.jb318SpeakPan('안녕하세요','ko',function(){},false); JSON.stringify(__calls.stereo.slice(s0))")
check('quickjs: 상대(영어)가 말함 → 번역(한국어)은 내 귀(L)에만 [ko-KR, 1, 0]', r == [['안녕하세요', 'ko-KR', 1, 0]], str(r))
r = J("__st.listenLang='ko'; __st.sl='ko'; __st.tl='en'; var s1=__calls.stereo.length; window.jb318SpeakPan('Hello','en',function(){},false); JSON.stringify(__calls.stereo.slice(s1))")
check('quickjs: 내가(한국어) 말함 → 번역(영어)은 상대 귀(R)에만 + 내 모니터 0.3 [en-US, 0.3, 1]', r == [['Hello', 'en-US', 0.3, 1]], str(r))
r = J("var ev={target:{id:'__none', parentNode:null}}; __st.dialogOn=false; window.v318.tick(); __st.dialogOn=true; __st.listenLang='ko'; __st.sl='ko'; __st.tl='en'; window.v318.tick(); window.__route={route:'SPEAKER',a2dp:false,bt:false}; window.v318.setRoute('SPEAKER',{a2dp:false,bt:false}); window.v318.tick(); JSON.stringify({src:document.getElementById('srcLabel').textContent, tgt:document.getElementById('tgtLabel').textContent, badge:window.v318.badgeEligible()})")
check('quickjs: 이어폰 해제(SPEAKER) → L/R 배지 원래 라벨로 복귀 · badgeEligible=false',
      r['badge'] is False and r['src'] == '한국어' and r['tgt'] == '영어', str(r))

# --- 10초 무음 자동 대기 · 재개 ---
r = J("window.v318.resetState(); window.v318.setTier('pro'); window.v318.setRoute('A2DP',{a2dp:true}); window.v318.setNow(200000); __st.dialogOn=false; window.v318.tick(); __st.dialogOn=true; __st.listenLang='ko'; __st.sl='ko'; __st.tl='en'; __st.pair=['ko','en']; __st.speaking=false; window.v318.tick(); window.v318.setNow(205000); window.v318.tick(); var p5=window.v318.isPaused(); window.v318.setNow(210001); var c0=__calls.cue.length; window.v318.tick(); JSON.stringify({p5:p5, paused:window.v318.isPaused(), cue:__calls.cue.slice(c0), stereo:__calls.stereo.slice(-1), pauseBtn:document.getElementById('v316PauseBtn').textContent, cancel:__calls.cancel>0})")
check('quickjs: 10초 무음 — 5초엔 아님 · 10초에 자동 대기 진입 + 차례 쪽(L) 띵 · L 귀 전용 안내 음성 + ⏸→▶ 재개',
      r['p5'] is False and r['paused'] is True and r['cue'] == [['my', 'L']]
      and r['stereo'][0][1:] == ['ko-KR', 1, 0] and r['pauseBtn'] == '▶ 재개' and r['cancel'] is True, str(r))
r = J("var ds0=__calls.dialogStart; var r1=window.jb316EarKey(126); JSON.stringify({r1:r1, paused:window.v318.isPaused(), dialogStartDelta:__calls.dialogStart-ds0, pauseBtn:document.getElementById('v316PauseBtn').textContent, inT:document.getElementById('inTurnLang').textContent})")
check('quickjs: 이어폰 버튼 1번(대기 중) → 즉시 재개(dialogStart · 차례 유지 · flip 없음) · 버튼 ⏸ 대기',
      r['r1'] is True and r['paused'] is False and r['dialogStartDelta'] == 1 and r['pauseBtn'] == '⏸ 대기', str(r))
r = J("var sw0=__calls.switchTurn; var r2=window.jb316EarKey(126); JSON.stringify({r2:r2, switchDelta:__calls.switchTurn-sw0})")
check('quickjs: 이어폰 버튼 1번(대기 아님 · 자동모드) → 차례 바꾸기(switchTurnNow)', r['r2'] is True and r['switchDelta'] == 1, str(r))
r = J("window.v318.resetState(); __st.dialogOn=false; __st.earOn=true; __st.listenLang='ko'; window.v318.setNow(300000); window.v318.tick(); window.v318.setNow(310001); var c0=__calls.cue.length; var p0=__calls.speak.length; window.v318.tick(); JSON.stringify({paused:window.v318.isPaused(), cue:__calls.cue.slice(c0), speak:__calls.speak.slice(p0)})")
check('quickjs: 핸즈프리 10초 무음 — 차례 구분 없이 양쪽 공용 신호음 1회 + 공용 안내(패닝 없음)',
      r['paused'] is True and r['cue'] == [['my', 'both']] and len(r['speak']) == 1, str(r))
r = J("window.v318.resetState(); __st.earOn=false; __st.dialogOn=true; window.v318.setRoute('SPEAKER',{a2dp:false,bt:false}); window.v318.setNow(400000); window.v318.tick(); window.v318.setNow(410001); var p0=__calls.speak.length; var c0=__calls.cue.length; window.v318.tick(); JSON.stringify({paused:window.v318.isPaused(), cueDelta:__calls.cue.length-c0, speakDelta:__calls.speak.length-p0})")
check('quickjs: 자동모드 + 이어폰 미연결 — 패닝 띵 없이 폰 스피커 공용 안내만',
      r['paused'] is True and r['cueDelta'] == 0 and r['speakDelta'] == 1, str(r))
r = J("window.v318.resetState(); __st.earOn=false; __st.dialogOn=true; window.v318.setRoute('A2DP',{a2dp:true}); window.v318.setNow(500000); window.v318.tick(); window.v318.tick(); window.__on.srFinal({}); window.v318.setNow(509000); window.v318.tick(); var pA=window.v318.isPaused(); window.v318.setNow(510500); window.v318.tick(); JSON.stringify({pA:pA, pB:window.v318.isPaused()})")
check('quickjs: 중간에 인식 결과(srFinal)가 오면 10초 무음 타이머가 그 시점부터 다시 센다',
      r['pA'] is False and r['pB'] is True, str(r))

# --- 스테레오 버튼 (§자동 모드와 별도 1탭) ---
r = J("window.v318.resetState(); window.v318.setTier('free'); __st.dialogOn=false; window.v318.setRoute('A2DP',{a2dp:true}); window.v318.setNow(600000); var r0=window.v318.onStereoClick(); JSON.stringify({r0:r0, dialogOn:__st.dialogOn, stereoOn:window.v318.isStereoOn()})")
check('quickjs: free — 🎧 이어폰 (L/R 스테레오) 버튼은 PRO 안내 후 시작 안 함', r['r0'] is False and r['dialogOn'] is False and r['stereoOn'] is False, str(r))
r = J("window.v318.setTier('pro'); __st.dialogOn=false; var r1=window.v318.onStereoClick(); JSON.stringify({r1:r1, dialogOn:__st.dialogOn, dialogBtnClick:__calls.dialogBtnClick, stereoOn:window.v318.isStereoOn()})")
check('quickjs: pro — 스테레오 버튼 1탭 → 자동 모드 시작(dialogBtn 클릭) + stereoOn',
      r['r1'] is True and r['dialogOn'] is True and r['dialogBtnClick'] >= 1 and r['stereoOn'] is True, str(r))
r = J("var r2=window.v318.onStereoClick(); JSON.stringify({r2:r2, dialogOn:__st.dialogOn, stereoOn:window.v318.isStereoOn(), stopDialog:__calls.stopDialog>0})")
check('quickjs: 스테레오 버튼 다시 1탭 → 끄기(stopDialog · stereoOn=false)', r['r2'] is True and r['dialogOn'] is False and r['stereoOn'] is False, str(r))
r = J("window.v318.setRoute('SPEAKER',{a2dp:false,bt:false}); __st.dialogOn=false; var r3=window.v318.onStereoClick(); JSON.stringify({r3:r3, dialogOn:__st.dialogOn, toast:__calls.toast})")
check('quickjs: 이어폰 미연결 — 스테레오 버튼은 이어폰 연결 안내 후 시작 안 함', r['r3'] is False and r['dialogOn'] is False and '이어폰' in r['toast'], str(r))

# --- 수동 대기 버튼 ---
r = J("window.v318.resetState(); window.v318.setTier('pro'); window.v318.setRoute('A2DP',{a2dp:true}); __st.dialogOn=true; __st.listenLang='ko'; __st.sl='ko'; __st.tl='en'; window.v318.setNow(700000); window.v318.tick(); var r1=window.v318.onPauseClick(); var p=window.v318.isPaused(); var r2=window.v318.onPauseClick(); JSON.stringify({r1:r1, p:p, r2:r2, p2:window.v318.isPaused()})")
check('quickjs: ⏸ 대기 버튼 탭 → 수동 대기 · ▶ 재개 탭 → 재개 (차례 유지)',
      r['r1'] is True and r['p'] is True and r['r2'] is True and r['p2'] is False, str(r))

print('\n' + '=' * 70)
if fails:
    print('FAILED %d / %d:' % (len(fails), checks[0]))
    for f in fails:
        print('  -', f)
    print('FAILED: ' + ', '.join(fails))
    sys.exit(1)
print('v318 %d개 검사 전부 통과 ✅' % checks[0])
print('ALL_PASS')
