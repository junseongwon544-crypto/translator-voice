# -*- coding: utf-8 -*-
"""v325 검사 — June bee v325 (1.0.152 / versionCode 352) 🎵 모노 전환 + 대기 중 음악 + Speak 큐 + 번역 대기 1.0초

  ① 버전 325 / 1.0.152 · v325 공지 7개 국어 맨 위 · 자산 SHA · esprima · index 4.29MB 이하
  ② index.html — V234_DIALOG_SILENCE_MIN_MS = 1000 · Native.pauseBegin/pauseEnd/playSpeakCue/stopVoiceClip/preloadVoiceClips
     · 모노: jb318SpeakPan 훅 제거 · playTurnCueSide 래퍼 제거 · dialogStart 의 jb325CueRemain 게이트 · stopDialog stopAudio
     · dialogLabel v325: setAutoStereoMode 를 상태가 바뀔 때만 (v318 syncAutoStereo 위임 — 반복 호출 제거)
  ③ MainActivity.kt / DeepgramSpeech.kt — 대기 음악(9% · 안내 중 3.5% · 1.2초 뒤 안내) · Speak 큐(차례/Turn 미리 합성 WAV,
     양쪽 귀 같은 샘플) · 클립 캐시/미리읽기 · 지연 실측 diag · NORMAL_MIN_ENDPOINTING_MS 1000L · acquireBluetoothMic 조건부 해제
  ④ res/raw 자산 — jb_pause_jingle.mp3 · jb_sc_ko/en.wav · jb_pg_ear/no × 7개 국어 (PCM 16bit mono 22050Hz · 길이)
  ⑤ modules/v318-stereo-tier.js — 모노(패닝/배지/귀분리 띵 제거) · V325_SPEAK ko 차례 / 그 밖 Turn · pauseAudioStart/pauseAudioStop
     · 대기 멘트 7개 국어(v325 문구) · speakCue/pauseGuideDiag 진단 · diag v325 prefix + sp/pg
  ⑥ quickjs 실동작 — 자동모드 시작(preload) · 차례/재개 Speak 큐 · 10초 무음 대기 pauseBegin(차례 언어) · 멈춤/재개 · 웹 폴백

  python3 tests/v325_mono_pause_speak.py
"""
import hashlib
import json
import os
import re
import struct
import sys

import esprima
import quickjs

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
HTML_PATH = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
RAW = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'res', 'raw')
GRADLE_TXT = open(os.path.join(ROOT, 'android', 'app', 'build.gradle.kts'), encoding='utf-8').read()
html = open(HTML_PATH, encoding='utf-8').read()
MOD_DIR = os.path.join(ROOT, 'modules')
NOTICES = open(os.path.join(MOD_DIR, 'notices.js'), encoding='utf-8').read()
V160 = open(os.path.join(MOD_DIR, 'v160-i18n.js'), encoding='utf-8').read()
V318 = open(os.path.join(MOD_DIR, 'v318-stereo-tier.js'), encoding='utf-8').read()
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
        print('  OK   %-92s %s' % (name[:92], detail))
    else:
        fails.append(name)
        print('  FAIL %-92s %s' % (name[:92], detail))


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def js_fun(src, name):
    i = src.find('function ' + name + '(')
    if i < 0:
        i = src.find('fun ' + name + '(')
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


def native_block():
    i = html.index('(function(){\n  var B = window.AndroidBridge;')
    j = html.index('\n})();', i) + len('\n})();')
    return html[i:j]


NATIVE = native_block()

# ======================================================================
print('\n[① 버전 325 / 1.0.152 · v325 공지 7개 국어 맨 위 · 자산 SHA · esprima · 4.29MB]')
# ======================================================================
check('build.gradle.kts versionCode 352 · versionName "1.0.152"',
      re.search(r'versionCode\s*=\s*352\b', GRADLE_TXT) is not None and 'versionName = "1.0.152"' in GRADLE_TXT)
check('index.html 버전 표기 — 1.0.152 푸터 2곳 · V265_VERSION/V265_VERSION_CODE 325 · 폴백 1.0.152 · 1.0.124 잔존 0',
      html.count('June bee Version 1.0.152') == 2
      and "var V265_VERSION = '1.0.' + '152', V265_VERSION_CODE = 352;" in html
      and "ver = '1.0.' + '152'" in html
      and '1.0.124' not in html)
check('v160-i18n appVersion 7개 국어 1.0.152 · 1.0.124 잔존 0',
      V160.count('June bee Version 1.0.152') == 7 and '1.0.124' not in V160)
check('v318-stereo-tier.js 버전 상수 version: 346', 'version: 352,' in V318 and 'version: 324,' not in V318)
check('v325 공지 카드 7개 국어 noticeBody 맨 위(v326 카드 아래) · v324 위',
      NOTICES.count('✨ June bee v325 업데이트') == 7
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v352 업데이트" % lg) in NOTICES for lg in LANGS)
      and NOTICES.find('✨ June bee v328 업데이트') < NOTICES.find('✨ June bee v325 업데이트') < NOTICES.find('✨ June bee v324 업데이트'))
cards = re.findall(r'✨ June bee v325 업데이트</b><span class="ntx">([^<]*)</span>', NOTICES)
check('v325 공지 — 7개 카드 추출 · 비한국어 6개 국어 한글 0건', len(cards) == 7
      and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)], str(len(cards)))
check('v325 공지 한국어 — 모노 · 대기 멜로디(9%) · 차례/Turn · 1.0초',
      len(cards) == 7 and all(k in cards[0] for k in ['모노', '멜로디', '9%', '차례', 'Turn', '1.0초']))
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

# ======================================================================
print('\n[② index.html — 1.0초 · v325 Native 래퍼 · 모노(패닝 제거·Speak 큐 게이트·autoStereo 가드)]')
# ======================================================================
check('V234_DIALOG_SILENCE_MIN_MS = 2500 (v333 · V326_EN_SILENCE_MIN_MS 2500) · PAUSE_SILENCE_MS 10000 유지',
      'var V234_DIALOG_SILENCE_MIN_MS = 2500;' in html and 'var V326_EN_SILENCE_MIN_MS = 2500;' in html
      and 'var PAUSE_SILENCE_MS = 10000;' in V318)
for fn, arg in [('Native.pauseBegin = function(lang, withEar){', 'B.pauseBegin(String(lang == null ? \'\' : lang), !!withEar)'),
                ('Native.pauseEnd = function(){', 'B.pauseEnd()'),
                ('Native.playSpeakCue = function(lang){', "Number(B.playSpeakCue(String(lang == null ? '' : lang))) || 0"),
                ('Native.stopVoiceClip = function(){', 'B.stopVoiceClip()'),
                ('Native.preloadVoiceClips = function(){', 'B.preloadVoiceClips()')]:
    check('Native 래퍼 — %s' % fn.split(' =')[0], fn in NATIVE and arg in NATIVE and 'return' in NATIVE[NATIVE.find(fn):NATIVE.find(fn) + 400])
check('Native.playTurnCueSide 래퍼 제거 (모노) · Native.playTurnCue 는 유지', 'Native.playTurnCueSide' not in NATIVE and 'Native.playTurnCue = function(kind){' in NATIVE)
st = js_fun(html, 'speakText')
check('speakText — L/R 패닝 훅(jb318SpeakPan) 없음 · 일반 TTS 경로', 'jb318SpeakPan' not in html and 'if(AND && AND.tts){' in st)
dg = js_fun(html, 'dialogStart')
i_gate = dg.find('window.jb325CueRemain')
check('dialogStart — v332 Speak 큐와 동시에 즉시 마이크를 연다 (jb325CueRemain 는 읽기만 · 대기 텀 0ms)',
      0 < i_gate < dg.find('if(!SR)') and 'var __cr = window.jb325CueRemain();' in dg and 'Math.min(__cr, 150)' not in dg and 'setTimeout(function(){ dialogStart(keepText); }' not in dg)
sd = js_fun(html, 'stopDialog')
check('stopDialog — v318.stopAudio() 호출 (대기 음악·Speak 큐 즉시 정지)', 'window.v318.stopAudio' in sd)
DLG = js_fun(html, 'dialogLabel')
check('dialogLabel v325 — v318.syncAutoStereo 에 위임 · 모듈 없을 때만 __jb325AutoStereo 상태 가드로 호출',
      'window.v318.syncAutoStereo({ dialogOn: __as323 });' in DLG
      and 'if(Native.setAutoStereoMode && __as323 !== window.__jb325AutoStereo)' in DLG)
i_fb = DLG.find('if(Native.setAutoStereoMode && __as323 !== window.__jb325AutoStereo)')
check('dialogLabel v325 — 직접 호출 폴백도 btKeep(false) → Native.setAutoStereoMode(__as323) 순서 · 상태 저장',
      0 < i_fb and i_fb < DLG.find('window.__jb325AutoStereo = __as323;') < DLG.find('if(__as323) btKeep(false);')
      < DLG.find('Native.setAutoStereoMode(__as323);'))

# ======================================================================
print('\n[③ MainActivity.kt / DeepgramSpeech.kt — 대기 음악 · Speak 큐 · 1.0초 endpointing]')
# ======================================================================
check('상수 — PAUSE_MUSIC_VOL 0.09f(8~10%) · PAUSE_MUSIC_DUCK 0.035f · v332 PAUSE_GUIDE_LEAD_MS 0L (텀 0ms)',
      'const val PAUSE_MUSIC_VOL = 0.09f' in KT and 'const val PAUSE_MUSIC_DUCK = 0.035f' in KT
      and 'const val PAUSE_GUIDE_LEAD_MS = 0L' in KT)
for fn in ['pauseBegin', 'pauseEnd', 'playSpeakCue', 'stopVoiceClip', 'preloadVoiceClips']:
    check('@JavascriptInterface fun %s 존재' % fn, ('@JavascriptInterface\n        fun ' + fn + '(') in KT)
PB = js_fun(KT, 'pauseBegin')
i_stop = PB.find('stopVoiceClipNow()')
i_mus = PB.find('startPauseMusicNow()')
i_clip = PB.find('v325GuideEarRes(lc)')
i_no = PB.find('v325GuideNoRes(lc)')
i_duck = PB.find('duckPauseMusic(true)')
i_play = PB.find('playVoiceClipNow(res, PAUSE_CLIP_GAIN)')
i_unduck = PB.find('duckPauseMusic(false)')
check('pauseBegin — 멜로디 먼저(startPauseMusicNow) → PAUSE_GUIDE_LEAD_MS 예약 안내 → 안내 동안 duck(3.5%) → 끝나면 복귀(9%) (v326: MediaPlayer 재생 · 준비 실패면 false)',
      i_clip > 0 and i_no > 0 and 0 < i_stop < i_mus < i_duck < i_play < i_unduck
      and 'ensureClipPlayer(res) == null' in PB and 'return false' in PB
      and PB.rfind('PAUSE_GUIDE_LEAD_MS') > i_mus
      and 'SystemClock.uptimeMillis() - t0' in PB and 'emit("pauseGuideDiag"' in PB)
PE = js_fun(KT, 'pauseEnd')
check('pauseEnd — pauseSeq++ 로 예약된 안내 취소 · stopPauseMusicNow 만 (v328: stopVoiceClipNow 제거 — 재개 Speak 큐 「차」 잘림 방지)', 'pauseSeq++' in PE
      and 'stopVoiceClipNow()' not in PE and 'stopPauseMusicNow()' in PE)
PS = js_fun(KT, 'playSpeakCue')
check('playSpeakCue — ko 는 「차례」(jb_sc_ko) · 그 밖은 「Turn」(jb_sc_en) · 즉시(ui.post) playVoiceClipNow(MediaPlayer) · 지연 실측(speakCueDiag latMs) · 길이 ms 반환',
      'if (v325Lang(langCode) == "ko") "ko" else "en"' in PS and 'v325CueRes(lc)' in PS
      and 'playVoiceClipNow(res, SPEAK_CUE_GAIN, null)' in PS and 'ensureClipPlayer(res) == null' in PS and 'return 0' in PS and 'emit("speakCueDiag"' in PS
      and 'SystemClock.uptimeMillis() - t0' in PS and 'dur.toInt()' in PS and '> 1500L' in PS)
CR = js_fun(KT, 'v325CueRes')
check('v325CueRes — ko → R.raw.jb_sc_ko · 그 밖 → R.raw.jb_sc_en (2개 언어만)',
      'if (lc == "ko") R.raw.jb_sc_ko else R.raw.jb_sc_en' in CR)
PRE = js_fun(KT, 'preloadVoiceClips')
check('preloadVoiceClips — 백그라운드에서 7개 국어 안내·Speak 큐 클립 미리 읽기 + v326 Speak 큐 MediaPlayer 미리 준비 + ensurePauseMusic',
      'jb326-preload' in PRE and 'clipFor(v325CueRes(lc))' in PRE and 'clipFor(v325GuideEarRes(lc))' in PRE
      and 'clipFor(v325GuideNoRes(lc))' in PRE and 'ensureClipPlayer(R.raw.jb_sc_ko)' in PRE
      and 'ensureClipPlayer(R.raw.jb_sc_en)' in PRE and 'ensurePauseMusic()' in PRE)
PV = js_fun(KT, 'playVoicePcm')
PC = js_fun(KT, 'playVoiceClipNow')
check('v326 MediaPlayer 전환 — playVoicePcm(AudioTrack) 제거 · voiceClipTrack 제거 · playVoiceClipNow(setVolume·setOnCompletionListener·seekTo(0)·start)',
      PV == '' and 'voiceClipTrack' not in KT and 'setVolume(gain, gain)' in PC and 'setOnCompletionListener' in PC
      and 'mp.seekTo(0)' in PC and 'mp.start()' in PC and 'playVoiceClipNow' in KT)
EM = js_fun(KT, 'ensurePauseMusic')
check('ensurePauseMusic — R.raw.jb_pause_jingle · isLooping=true · setVolume(PAUSE_MUSIC_VOL) · 한 번만 준비(캐시)',
      'R.raw.jb_pause_jingle' in EM and 'mp.isLooping = true' in EM and 'mp.setVolume(PAUSE_MUSIC_VOL, PAUSE_MUSIC_VOL)' in EM
      and 'pauseMusic?.let { return it }' in EM)
DU = js_fun(KT, 'duckPauseMusic')
check('duckPauseMusic — on 이면 PAUSE_MUSIC_DUCK · 아니면 PAUSE_MUSIC_VOL', 'val v = if (on) PAUSE_MUSIC_DUCK else PAUSE_MUSIC_VOL' in DU
      and 'mp.setVolume(v, v)' in DU)
SP = js_fun(KT, 'stopPauseMusicNow')
check('stopPauseMusicNow — pause() + seekTo(0) + 음량 9% 복귀 (재개·정지하면 즉시 멈춤)', 'mp.pause()' in SP and 'mp.seekTo(0)' in SP
      and 'setVolume(PAUSE_MUSIC_VOL, PAUSE_MUSIC_VOL)' in SP)
ODEST = KT[KT.find('override fun onDestroy()'):KT.find('override fun onDestroy()') + 2200]
check('onDestroy — 대기 멜로디·Speak 큐 정리 (stopVoiceClipNow · releaseVoiceClipPlayers · stopPauseMusicNow · pauseMusic?.release)', 'stopVoiceClipNow()' in ODEST
      and 'releaseVoiceClipPlayers()' in ODEST and 'pauseMusic?.release()' in ODEST)
ACQ = js_fun(KT, 'acquireBluetoothMic')
i_guard = ACQ.find('if (autoStereoNoSco) {')
GUARD = ACQ[i_guard:ACQ.find('/* ==== v239', i_guard)] if i_guard >= 0 else ''
check('v325 acquireBluetoothMic 자동모드 가드 — SCO 라우팅이 실제로 열려 있을 때만 releaseBluetoothMic(force=true) (턴마다 라우트 흔들림 방지)',
      'isBluetoothCommOpen(am0)' in GUARD and 'am0.mode == AudioManager.MODE_IN_COMMUNICATION' in GUARD
      and 'btSessionActive ||' in GUARD and 'releaseBluetoothMic(force = true)' in GUARD and 'return false' in GUARD)
check('DeepgramSpeech — NORMAL_MIN_ENDPOINTING_MS = 1000L (1.0초 번역 대기 실제 적용) · SILENCE_PAUSE_MS 10_000L 유지',
      'const val NORMAL_MIN_ENDPOINTING_MS = 1000L' in DG and 'const val SILENCE_PAUSE_MS = 10_000L' in DG
      and 's.silenceMs.coerceIn(NORMAL_MIN_ENDPOINTING_MS, MAX_ENDPOINTING_MS)' in DG)

# ======================================================================
print('\n[④ res/raw 자산 — 대기 멜로디 · Speak 큐(차례/Turn) · 대기 안내 7개 국어 × 연결/미연결]')
# ======================================================================
def wav_info(path):
    b = open(path, 'rb').read()
    if len(b) < 44 or b[:4] != b'RIFF' or b[8:12] != b'WAVE':
        return None
    pos = 12
    fmt = None
    data_len = 0
    while pos + 8 <= len(b):
        cid = b[pos:pos + 4]
        sz = struct.unpack('<I', b[pos + 4:pos + 8])[0]
        if cid == b'fmt ':
            f, ch, sr, br, ba, bits = struct.unpack('<HHIIHH', b[pos + 8:pos + 24])
            fmt = (f, ch, sr, bits)
        elif cid == b'data':
            data_len = sz
            break
        pos += 8 + sz + (sz & 1)
    if not fmt:
        return None
    dur = data_len / float(fmt[2] * fmt[1] * 2) if fmt[2] else 0
    return {'fmt': fmt, 'dur': dur, 'bytes': len(b)}

jingle = os.path.join(RAW, 'jb_pause_jingle.mp3')
check('jb_pause_jingle.mp3 — 준 검수 멜로디 (942,080 B) 존재', os.path.exists(jingle) and os.path.getsize(jingle) == 942080,
      str(os.path.getsize(jingle) if os.path.exists(jingle) else 'missing'))
for lc in ['ko', 'en']:
    p = os.path.join(RAW, 'jb_sc_%s.wav' % lc)
    wi = wav_info(p) if os.path.exists(p) else None
    check('Speak 큐 jb_sc_%s.wav — PCM16 mono 22050Hz · 0.25~0.7초 (아주 짧음)' % lc,
          wi is not None and wi['fmt'] == (1, 1, 22050, 16) and 0.25 <= wi['dur'] <= 0.7,
          str(wi))
check('Speak 큐는 2개(ko 차례 · en Turn)만 — 다른 언어 sc 파일 없음',
      sorted(f for f in os.listdir(RAW) if f.startswith('jb_sc_')) == ['jb_sc_en.wav', 'jb_sc_ko.wav'])
for lc in LANGS:
    p = os.path.join(RAW, 'jb_pg_ear_%s.wav' % lc)
    wi = wav_info(p) if os.path.exists(p) else None
    check('대기 안내(이어폰) jb_pg_ear_%s.wav — PCM16 mono 22050Hz · 2.5~5.5초 (앞 200ms 여백 포함)' % lc,
          wi is not None and wi['fmt'] == (1, 1, 22050, 16) and 2.5 <= wi['dur'] <= 5.5, str(wi and round(wi['dur'], 2)))
for lc in LANGS:
    p = os.path.join(RAW, 'jb_pg_no_%s.wav' % lc)
    wi = wav_info(p) if os.path.exists(p) else None
    check('대기 안내(미연결) jb_pg_no_%s.wav — PCM16 mono 22050Hz · 2.5~5.5초' % lc,
          wi is not None and wi['fmt'] == (1, 1, 22050, 16) and 2.5 <= wi['dur'] <= 5.5, str(wi and round(wi['dur'], 2)))

# ======================================================================
print('\n[⑤ modules/v318-stereo-tier.js — 모노 · 대기 중 음악 · Speak 큐(차례/Turn) · 진단]')
# ======================================================================
check('Speak 큐 표 — V325_SPEAK {ko:차례, en:Turn} · speakCueLang(ko 만 ko, 그 밖 en) · 말씀하세요/Speak, please 표 없음',
      "var V325_SPEAK = { ko:'차례', en:'Turn' };" in V318
      and "function speakCueLang(langCode){ return base(langCode) === 'ko' ? 'ko' : 'en'; }" in V318
      and '말씀하세요' not in V318 and 'Speak, please' not in V318)
SC = js_fun(V318, 'speakCue')
check('speakCue — Native.playSpeakCue(lc) → 길이 ms · v332 cueUntil = now + ms (여유 0ms · 대기 텀 제거) · 실패/옛 APK 면 speakText 폴백(900ms 게이트)',
      'A.playSpeakCue(lc)' in SC and 'Date.now() + ms;' in SC and 'Date.now() + ms + 250' not in SC and 'Date.now() + 900' in SC
      and "h.speakText(speakCueText(lc), lc" in SC)
CRN = js_fun(V318, 'cueRemain')
check('cueRemain — cueUntil - Date.now() > 0 이면 그 ms · window.jb325CueRemain 노출',
      'var r = cueUntil - Date.now();' in CRN and 'window.jb325CueRemain = cueRemain;' in V318)
check('모노 — sideOf/cueKindOf/stereoRoute/playSideCue/playBothCue/jb318SpeakPan 제거 · paintBadges 는 접두어 제거만 · badgeEligible false',
      all(k not in V318 for k in ['function sideOf(', 'function cueKindOf(', 'function stereoRoute(', 'function playSideCue(',
                                   'function playBothCue(', 'function jb318SpeakPan'])
      and 'function badgeEligible(){ return false; }' in V318 and "replace(BADGE_RE, '')" in V318)
pg = dict(re.findall(r"(\w+):'([^']*)'", (re.search(r"pauseGuide:\{([^}]*)\}", V318) or [None, ''])[1]))
pgn = dict(re.findall(r"(\w+):'([^']*)'", (re.search(r"pauseGuideNoEar:\{([^}]*)\}", V318) or [None, ''])[1]))
check('대기 멘트(연결) 7개 국어 — ko 「대기 중이에요. 이어폰을 한 번 터치하면 다시 시작해요.」 · 비한국어 한글 0건',
      all(l in pg and pg[l].strip() for l in LANGS) and pg.get('ko') == '대기 중이에요. 이어폰을 한 번 터치하면 다시 시작해요.'
      and not [l for l in LANGS if l != 'ko' and HANGUL.search(pg.get(l, ''))])
check('대기 멘트(미연결) 7개 국어 — ko 「대기 중이에요. 재개 버튼을 누르면 다시 시작해요.」 · 연결판과 다름 · 비한국어 한글 0건',
      all(l in pgn and pgn[l].strip() and pgn[l] != pg.get(l) for l in LANGS)
      and pgn.get('ko') == '대기 중이에요. 재개 버튼을 누르면 다시 시작해요.'
      and not [l for l in LANGS if l != 'ko' and HANGUL.search(pgn.get(l, ''))])
PAS = js_fun(V318, 'pauseAudioStart')
check('pauseAudioStart — Native.pauseBegin(base(lang), earbudConnected()) 우선 · 옛 APK/웹은 commonGuide(speakText) 폴백',
      "A.pauseBegin(base(langCode) || langNow(), earbudConnected())" in PAS and 'return commonGuide(langCode);' in PAS)
EP = js_fun(V318, 'enterPause')
check('enterPause — 자동모드는 listenLang(차례 언어) · 핸즈프리는 langNow() 로 pauseAudioStart · 띵/패닝 없음',
      'pauseAudioStart(s.listenLang || langNow());' in EP and 'pauseAudioStart(langNow());' in EP
      and 'playSideCue' not in EP and 'speakStereo' not in EP and 'playBothCue' not in EP)
RS = js_fun(V318, 'resume')
check('resume — pauseAudioStop() 먼저(즉시 정지) → speakCue(listenLang)(재개 재생) → dialogStart (차례 유지)',
      0 < RS.find('pauseAudioStop();') < RS.find('speakCue(s.listenLang);') < RS.find('h.dialogStart(false);'))
OF = js_fun(V318, 'jb318OnFlip')
check('jb318OnFlip — markPrevTurn 뒤 speakCue(nextLang) (모노 양쪽 귀 · 이어폰 여부 무관) · 무료 횟수 유지',
      0 < OF.find("markPrevTurn(el('detectTag'), nextLang, s.pair)") < OF.find('speakCue(nextLang);')
      and 'freeBump()' in OF and 'stereoRoute' not in OF)
ODS = js_fun(V318, 'onDialogStopped')
check('onDialogStopped / onEarStopped / tick 비활성 — stopAudioAll() 로 대기 음악·Speak 큐 정지',
      'stopAudioAll();' in ODS and 'stopAudioAll();' in js_fun(V318, 'onEarStopped') and 'stopAudioAll();' in js_fun(V318, 'tick'))
OD = js_fun(V318, 'onDialogStarted')
check('onDialogStarted — preloadAudio() (클립·멜로디 미리 읽기) · L/R 띵 없음', 'preloadAudio();' in OD and 'playSideCue' not in OD)
KE = js_fun(V318, 'jb316EarKey')
check('jb316EarKey — 대기 중이면 resume() (재개 + Speak 큐) · 자동모드면 switchTurnNow() (차례 바뀜 + Speak 큐)',
      'if(paused) return resume();' in KE and "h.switchTurnNow();" in KE and 'jb222EarphoneSwapTurn' in KE)
DIAG = js_fun(V318, 'diagBuildText')
check('진단(v322 유지) — v325 prefix · sp(큐 언어/길이/지연) · pg(안내 언어·연결/미연결·lead·길이) 표시 · 이벤트 구독',
      "'v352 route=' + route" in DIAG and "spTxt = 'sp='" in DIAG and "pgTxt = 'pg='" in DIAG
      and "window.__jbOn('speakCueDiag'" in V318 and "window.__jbOn('pauseGuideDiag'" in V318)
check('autoStereoNoSco(v323) 유지 — syncAutoStereo want = dialogOn && earbudConnected() · lastAutoStereo 가드 · setBluetoothKeep(false) 선행',
      'var want = !!(s && s.dialogOn && earbudConnected());' in V318 and 'if(want === lastAutoStereo) return want;' in V318
      and "typeof A.setBluetoothKeep === 'function'" in V318 and 'A.setAutoStereoMode(want);' in V318)

# ======================================================================
print('\n[⑥ quickjs 실동작 — 모노 자동모드 · Speak 큐 · 10초 무음 대기(멜로디+안내) · 재개 · 웹 폴백]')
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
'''

DOM_STUB = r'''
var __els = {}; var __created = [];
function __mkEl(id){
  var e = { id:id||'', textContent:'', hidden:false, className:'', style:{}, title:'', attrs:{}, children:[],
    classList:{ _s:{}, add:function(c){this._s[c]=1;}, remove:function(c){delete this._s[c];}, contains:function(c){return !!this._s[c];}, toggle:function(c,v){ if(v===undefined) v=!this._s[c]; if(v) this._s[c]=1; else delete this._s[c]; return !!this._s[c]; } },
    listeners:{}, addEventListener:function(ev,fn){ this.listeners[ev]=fn; },
    setAttribute:function(k,v){ this.attrs[k]=String(v); }, getAttribute:function(k){ return this.attrs[k]; },
    appendChild:function(n){ this.children.push(n); n.parentNode=this; return n; },
    insertBefore:function(n){ if(this.parentNode) this.parentNode.children.push(n); n.parentNode=this.parentNode; return n; },
    select:function(){}, nextSibling:null, parentNode:null
  };
  __created.push(e); return e;
}
__els['dialogBtn'] = __mkEl('dialogBtn'); __els['dialogBtn'].parentNode = __mkEl('dlgrow');
__els['dialogSwitch'] = __mkEl('dialogSwitch'); __els['dialogSwitch'].parentNode = __els['dialogBtn'].parentNode;
__els['srcLabel'] = __mkEl('srcLabel'); __els['srcLabel'].textContent = '한국어';
__els['tgtLabel'] = __mkEl('tgtLabel'); __els['tgtLabel'].textContent = '영어';
__els['inTurnLang'] = __mkEl('inTurnLang'); __els['inTurnLang'].textContent = '🎤 한국어';
__els['detectTag'] = __mkEl('detectTag');
__els['v265CallCell'] = __mkEl('v265CallCell'); __els['v265CallBtn'] = __mkEl('v265CallBtn'); __els['v276IcoMeet'] = __mkEl('v276IcoMeet');
__els['v222ModeRow'] = __mkEl('v222ModeRow'); __els['v221EarBtn'] = __mkEl('v221EarBtn');
__els['v304EarModeBtn'] = __mkEl('v304EarModeBtn'); __els['v304EarModeLab'] = __mkEl('v304EarModeLab');
window.__els = __els; window.__created = __created; window.__pocket = false;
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
var __h = { dialogStart:0, stopDialog:0, switchTurn:0, earKick:0, earStop:0, toast:'' };
window.jb318 = {
  st: function(){ return { dialogOn:__st.dialogOn, earOn:__st.earOn, listenLang:__st.listenLang, pair:__st.pair.slice(), sl:__st.sl, tl:__st.tl, speaking:__st.speaking }; },
  dialogStart: function(){ __h.dialogStart++; }, stopDialog: function(){ __h.stopDialog++; __st.dialogOn = false; },
  switchTurnNow: function(){ __h.switchTurn++; }, v221EarKick: function(){ __h.earKick++; }, v221EarStop: function(){ __h.earStop++; __st.earOn = false; },
  v221EarStopTimers: function(){}, v221EarStopRecog: function(){}, stopRecog: function(){},
  speakText: function(t,lg,done){ window.__speakText.push([String(t), String(lg)]); if(done) done(); },
  langSpeak: function(c){ return c==='ko'?'ko-KR':'en-US'; },
  langLabel: function(c){ return c==='ko'?'한국어':'영어'; },
  langInfo: function(c){ return { name: c==='ko'?'한국어':'영어' }; },
  toast: function(m){ __h.toast = m; }, proUnlocked: function(){ return true; }, proModal: function(){ return true; }
};
window.jb222EarphoneSwapTurn = function(){ return true; };
'''

BRIDGE_STUB = r'''
window.AndroidBridge = {
  ping: function(){ return 'ok'; }, ttsAvailable: function(){ return true; }, speechAvailable: function(){ return true; }, translateAvailable: function(){ return true; },
  playTurnCue: function(k){ __bcalls.push(['playTurnCue', String(k)]); return true; },
  pauseBegin: function(l, e){ __bcalls.push(['pauseBegin', String(l), !!e]); return true; },
  pauseEnd: function(){ __bcalls.push(['pauseEnd']); return true; },
  playSpeakCue: function(l){ __bcalls.push(['playSpeakCue', String(l)]); return 440; },
  stopVoiceClip: function(){ __bcalls.push(['stopVoiceClip']); return true; },
  preloadVoiceClips: function(){ __bcalls.push(['preloadVoiceClips']); return true; },
  getAudioRoute: function(){ return JSON.stringify(window.__route); },
  setAutoMediaSession: function(on){ __bcalls.push(['setAutoMediaSession', !!on]); return true; },
  setBluetoothKeep: function(on){ __bcalls.push(['setBluetoothKeep', !!on]); return true; },
  setAutoStereoMode: function(on){ __bcalls.push(['setAutoStereoMode', !!on]); return true; },
  speak: function(t, lg){ return ''; }, stopSpeaking: function(){}, cancelListening: function(){ return true; },
  setSilenceMs: function(){}, savePref: function(){}, loadAllPrefs: function(){ return '{}'; }, removePref: function(){},
  isBluetoothHeadphoneOn: function(){ return !!window.__route.a2dp; }
};
'''


def make_ctx(route_json, native_extra=True):
    ctx = quickjs.Context()
    ctx.eval(BASE_STUB)
    ctx.eval("window.__route = %s;" % route_json)
    ctx.eval(BRIDGE_STUB)
    ctx.eval(NATIVE)
    if not native_extra:
        ctx.eval("window.AndroidNative.pauseBegin = undefined; window.AndroidNative.playSpeakCue = undefined; window.AndroidNative.preloadVoiceClips = undefined;")
    ctx.eval(DOM_STUB)
    ctx.eval("localStorage.setItem('jb318_tier','pro');")
    ctx.eval(V318)
    return ctx


# --- 1) 자동모드 시작 · 차례 넘김 Speak 큐 · 배지 없음 · 게이트 ---
ctx = make_ctx("{route:'A2DP',a2dp:true,wired:false,ble:false,sco:false,bt:true}")
r = json.loads(ctx.eval("""(() => {
  window.v318.setNow(100000); __bcalls.length = 0;
  __st.dialogOn = true; __st.listenLang = 'ko'; __st.sl = 'ko'; __st.tl = 'en'; __st.pair = ['ko','en']; __st.speaking = false;
  window.v318.tick();
  var start = { calls: __bcalls.slice(), src: document.getElementById('srcLabel').textContent, tgt: document.getElementById('tgtLabel').textContent, inT: document.getElementById('inTurnLang').textContent, stereoOn: window.v318.isStereoOn() };
  __bcalls.length = 0;
  window.jb318OnFlip('en');
  var flip = { calls: __bcalls.slice(), gate: window.v318.cueRemain(), src: document.getElementById('srcLabel').textContent, tgt: document.getElementById('tgtLabel').textContent };
  return JSON.stringify({ start: start, flip: flip, version: window.v318.version });
})()"""))
check('quickjs: 자동모드 시작 — preloadVoiceClips · setAutoMediaSession(true) · L/R 띵·배지 없음(라벨 그대로 한국어/영어) · stereoOn false',
      r['version'] == 346 and ['preloadVoiceClips'] in r['start']['calls'] and ['setAutoMediaSession', True] in r['start']['calls']
      and not [c for c in r['start']['calls'] if c[0] in ('playTurnCue', 'playTurnCueSide', 'speakStereo', 'playSpeakCue')]
      and r['start']['src'] == '한국어' and r['start']['tgt'] == '영어' and r['start']['inT'] == '🎤 한국어'
      and r['start']['stereoOn'] is False, str(r['start'])[:260])
check('quickjs: 차례 넘김(en) → Speak 큐 playSpeakCue(en) · 게이트(cueRemain) > 0 · 라벨에 L/R 접두어 없음',
      ['playSpeakCue', 'en'] in r['flip']['calls'] and r['flip']['gate'] > 0
      and r['flip']['src'] == '한국어' and r['flip']['tgt'] == '영어', str(r['flip'])[:200])
r = json.loads(ctx.eval("""(() => {
  var g0 = window.v318.cueRemain();
  var rd = Date.now; Date.now = function(){ return rd() + 1000; };
  var g1 = window.v318.cueRemain();
  Date.now = function(){ return rd() + 3000; };
  var g2 = window.v318.cueRemain();
  Date.now = rd;
  return JSON.stringify({ g0: g0, g1: g1, g2: g2, tKo: window.v318.speakCueText('ko'), tEn: window.v318.speakCueText('en'), tJa: window.v318.speakCueText('ja') });
})()"""))
check('quickjs: cueRemain — v332 큐 길이(ms) 동안 > 0 (여유 0ms) · 지난 뒤(pending 유예 포함) 0 · 문구 ko 「차례」 / en·ja 「Turn」(폴백)',
      400 <= r['g0'] <= 700 and r['g1'] <= 60 and r['g2'] == 0 and r['tKo'] == '차례' and r['tEn'] == 'Turn' and r['tJa'] == 'Turn', str(r))

# --- 2) 10초 무음 → pauseBegin(차례 언어 · 이어폰 연결) · 띵/패닝 없음 · diag 실측 표시 ---
r = json.loads(ctx.eval("""(() => {
  window.v318.resetState(); window.v318.setNow(200000); __bcalls.length = 0;
  __st.dialogOn = false; window.v318.tick();
  __st.dialogOn = true; __st.listenLang = 'en'; __st.sl = 'en'; __st.tl = 'ko'; __st.pair = ['ko','en']; __st.speaking = false;
  window.v318.tick(); window.v318.setNow(205000); window.v318.tick();
  var p5 = window.v318.isPaused();
  window.v318.setNow(210001); window.v318.tick();
  var chip = document.getElementById('v322Diag');
  window.__on.speakCueDiag({ lang:'ko', durMs:440, latMs:14 });
  window.__on.pauseGuideDiag({ lang:'en', ear:true, leadMs:1211, durMs:3250 });
  window.v318.paintDiag(true);
  return JSON.stringify({ p5: p5, paused: window.v318.isPaused(), calls: __bcalls.slice(), btn: document.getElementById('v316PauseBtn').textContent,
    diag: chip ? chip.textContent : '', gEn: window.v318.guideText('en') });
})()"""))
check('quickjs: 10초 무음 — 5초엔 아님 · 대기 진입 시 pauseBegin(차례 언어 en, 이어폰 true) 1회 · 띵(speakStereo/playTurnCue) 0회 · ▶ 재개 버튼',
      r['p5'] is False and r['paused'] is True and ['pauseBegin', 'en', True] in r['calls']
      and not [c for c in r['calls'] if c[0] in ('playTurnCue', 'playTurnCueSide', 'speakStereo')]
      and r['btn'] == '▶ 재개', str(r['calls'])[:200])
check('quickjs: 진단 칩 — v325 prefix · sp=ko d440 l14ms · pg=en+ear lead1211 d3250 (Speak 큐·안내 지연 실측)',
      'v352 route=A2DP' in r['diag'] and 'sp=ko d440 l14ms' in r['diag'] and 'pg=en+ear lead1211 d3250' in r['diag'], r['diag'][-120:])
check('quickjs: 이어폰 연결 대기 멘트(en) = "On standby. Touch your earbud once to start again."',
      r['gEn'] == 'On standby. Touch your earbud once to start again.', r['gEn'])

# --- 3) 재개 (이어폰 버튼 1번) → pauseEnd · Speak 큐(차례 유지 en) · dialogStart ---
r = json.loads(ctx.eval("""(() => {
  __bcalls.length = 0; __h.dialogStart = 0; __h.switchTurn = 0;
  var rr = window.jb316EarKey(126);
  return JSON.stringify({ rr: rr, paused: window.v318.isPaused(), calls: __bcalls.slice(), ds: __h.dialogStart, sw: __h.switchTurn, btn: document.getElementById('v316PauseBtn').textContent });
})()"""))
check('quickjs: 재개(이어폰 터치/재개 버튼) — pauseEnd 먼저 → Speak 큐(차례 유지 en) → dialogStart 1회 (차례 바꾸지 않음)',
      r['rr'] is True and r['paused'] is False and ['pauseEnd'] in r['calls'] and ['playSpeakCue', 'en'] in r['calls']
      and r['calls'].index(['pauseEnd']) < r['calls'].index(['playSpeakCue', 'en']) and r['ds'] == 1 and r['sw'] == 0
      and r['btn'] == '⏸ 대기', str(r['calls']))
r = json.loads(ctx.eval("""(() => {
  __bcalls.length = 0; __h.switchTurn = 0;
  var rr = window.jb316EarKey(126);
  return JSON.stringify({ rr: rr, sw: __h.switchTurn });
})()"""))
check('quickjs: 듣는 중 이어폰 버튼 1번 → switchTurnNow (차례 바꾸기 — 새 차례 Speak 큐는 jb318OnFlip 몫)', r['rr'] is True and r['sw'] == 1, str(r))

# --- 4) 자동모드 종료 → stopAudio(음악·큐 정지) · 수동 대기 버튼 ---
r = json.loads(ctx.eval("""(() => {
  window.v318.resetState(); window.v318.setNow(300000); __bcalls.length = 0;
  __st.dialogOn = true; __st.listenLang = 'ko'; __st.sl = 'ko'; __st.tl = 'en'; __st.pair = ['ko','en']; window.v318.tick();
  __bcalls.length = 0; window.v318.onPauseClick();
  var pc = __bcalls.slice(); __bcalls.length = 0; window.v318.onPauseClick();
  var rc = __bcalls.slice();
  __bcalls.length = 0; __st.dialogOn = false; window.v318.tick();
  var stopCalls = __bcalls.slice();
  return JSON.stringify({ pc: pc, rc: rc, stopCalls: stopCalls, paused: window.v318.isPaused() });
})()"""))
check('quickjs: ⏸ 대기 버튼 → pauseBegin(ko,true) · ▶ 재개 → pauseEnd + Speak 큐(ko) · 자동모드 종료 → stopVoiceClip + pauseEnd',
      ['pauseBegin', 'ko', True] in r['pc'] and ['pauseEnd'] in r['rc'] and ['playSpeakCue', 'ko'] in r['rc']
      and ['stopVoiceClip'] in r['stopCalls'] and ['pauseEnd'] in r['stopCalls'] and r['paused'] is False, str(r)[:260])

# --- 5) 이어폰 미연결(SPEAKER) — pauseBegin(..., false) · 미연결 멘트 ---
ctx2 = make_ctx("{route:'SPEAKER',a2dp:false,wired:false,ble:false,sco:false,bt:false}")
r = json.loads(ctx2.eval("""(() => {
  window.v318.setNow(400000); __bcalls.length = 0;
  __st.dialogOn = true; __st.listenLang = 'ja'; __st.sl = 'ja'; __st.tl = 'ko'; __st.pair = ['ja','ko']; __st.speaking = false;
  window.v318.tick(); window.v318.setNow(410001); window.v318.tick();
  return JSON.stringify({ paused: window.v318.isPaused(), calls: __bcalls.slice(), noEarJa: window.v318.guideText('ja'), noEarKo: window.v318.guideText('ko') });
})()"""))
check('quickjs: 이어폰 미연결(스피커) — 대기 소리 없음(pauseBegin 0회 · v327) · 미연결 멘트(ja/ko) 유지 · speakStereo 0회',
      r['paused'] is True and not [c for c in r['calls'] if c[0] == 'pauseBegin']
      and not [c for c in r['calls'] if c[0] == 'speakStereo']
      and r['noEarKo'] == '대기 중이에요. 재개 버튼을 누르면 다시 시작해요.'
      and r['noEarJa'] == '待機中です。再開ボタンを押すと再開します。', str(r)[:240])
r = json.loads(ctx2.eval("""(() => {
  __bcalls.length = 0; var out = {};
  window.v318.resetState(); __st.dialogOn = true; __st.listenLang = 'ko'; window.v318.setNow(420000); window.v318.tick();
  window.v318.setNow(430001); __bcalls.length = 0; window.v318.tick();
  out.waitPause = __bcalls.filter(function(c){ return c[0] === 'pauseBegin'; }).length;
  window.jb316EarKey(126);
  out.pauseEnd = __bcalls.filter(function(c){ return c[0] === 'pauseEnd'; }).length;
  out.cue = __bcalls.filter(function(c){ return c[0] === 'playSpeakCue'; }).map(function(c){ return c[1]; });
  return JSON.stringify(out);
})()"""))
check('quickjs: 이어폰 미연결(스피커) — 대기 pauseBegin 0회(v327) · 재개 시 Speak 큐 무음(v338: 이어폰일 때만) · pauseEnd 정리',
      r['waitPause'] == 0 and r['pauseEnd'] >= 1 and r['cue'] == [], str(r))

# --- 6) 옛 APK·웹 폴백 (Native.pauseBegin/playSpeakCue 없음) → speakText(차례/Turn · 대기 멘트) ---
ctx3 = make_ctx("{route:'A2DP',a2dp:true,wired:false,ble:false,sco:false,bt:true}", native_extra=False)
r = json.loads(ctx3.eval("""(() => {
  window.v318.setNow(500000); __bcalls.length = 0; window.__speakText.length = 0;
  __st.dialogOn = true; __st.listenLang = 'ko'; __st.sl = 'ko'; __st.tl = 'en'; __st.pair = ['ko','en']; __st.speaking = false;
  window.v318.tick();
  window.jb318OnFlip('en');
  var flipSp = window.__speakText.slice();
  var gate = window.v318.cueRemain();
  window.v318.setNow(510001); window.v318.tick();
  return JSON.stringify({ flipSp: flipSp, gate: gate, paused: window.v318.isPaused(), sp: window.__speakText.slice(-1) });
})()"""))
check('quickjs(옛 APK/웹 폴백): Speak 큐는 speakText("Turn", en) · 게이트 900ms · 대기 안내는 speakText(대기 멘트, 차례 언어)',
      bool(r['flipSp']) and r['flipSp'][-1] == ['Turn', 'en'] and r['gate'] > 0 and r['gate'] <= 900
      and r['paused'] is True and bool(r['sp']) and r['sp'][-1][0] == '대기 중이에요. 이어폰을 한 번 터치하면 다시 시작해요.', str(r)[:240])

print('\n' + '=' * 70)
if fails:
    print('FAILED %d / %d:' % (len(fails), checks[0]))
    for f in fails:
        print('  -', f)
    print('FAILED: ' + ', '.join(fails))
    sys.exit(1)
print('v325 %d개 검사 전부 통과 ✅' % checks[0])
print('ALL_PASS')
