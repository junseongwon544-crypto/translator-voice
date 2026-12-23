# -*- coding: utf-8 -*-
"""v326 검사 — June bee v326 (1.0.136 / versionCode 336) 🔇 대기 안내·Speak 큐 무음 수정 (MediaPlayer 전환)

  준 님 v325 실기기 진단: 멜로디(MediaPlayer)는 들리는데 대기 안내(playVoicePcm)는 dur=0(AudioTrack 초기화 실패),
  Speak 큐도 무음 → AudioTrack(MODE_STATIC) 재생 경로를 MediaPlayer 로 바꾼 핫픽스.
  ① 버전 326 / 1.0.136 · v327 공지 7개 국어 맨 위 · 자산 SHA · esprima · index 4.29MB 이하
  ② MainActivity.kt — 리소스별 MediaPlayer 캐시(ensureClipPlayer) · playVoiceClipNow(setVolume·완료 리스너·seekTo(0)·start)
     · stopVoiceClipLocked(pause + seekTo(0) · 재사용) · releaseVoiceClipPlayers(onDestroy) · playVoicePcm(AudioTrack) 제거
     · pauseBegin 준비 실패 → false(JS TTS 폴백) · playSpeakCue 준비 실패 → 0(JS TTS 폴백) · diag played/engine mp
  ③ modules/v318-stereo-tier.js — 진단 prefix v327 · sp/pg 에 played(p) 표시 · played<=0 이면 TTS 자동 폴백
  ④ quickjs 실동작 — played>0 이면 폴백 없음 · played<=0/반환 0/false 면 speakText(TTS) 폴백 · 진단 칩 텍스트

  python3 tests/v326_mediaplayer_voice_clips.py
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


def kt_fun(src, name):
    """Kotlin private fun / @JavascriptInterface fun 본문 (중괄호 균형으로 자른다)"""
    m = re.search(r'(?:private\s+)?fun\s+' + re.escape(name) + r'\s*\(', src)
    if not m:
        return ''
    i = m.start()
    j = src.find('{', m.end())
    if j < 0:
        return ''
    d = 0
    k = j
    while k < len(src):
        c = src[k]
        if c == '{':
            d += 1
        elif c == '}':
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
print('\n[① 버전 326 / 1.0.136 · v327 공지 7개 국어 맨 위 · 자산 SHA · esprima · 4.29MB]')
# ======================================================================
check('build.gradle.kts versionCode 336 · versionName "1.0.136"',
      re.search(r'versionCode\s*=\s*336\b', GRADLE_TXT) is not None and 'versionName = "1.0.136"' in GRADLE_TXT)
check('index.html 버전 표기 — 1.0.136 푸터 2곳 · V265_VERSION/V265_VERSION_CODE 328 · 폴백 1.0.136 · 1.0.126 잔존 0',
      html.count('June bee Version 1.0.136') == 2
      and "var V265_VERSION = '1.0.' + '136', V265_VERSION_CODE = 336;" in html
      and "ver = '1.0.' + '136'" in html
      and '1.0.126' not in html)
check('v160-i18n appVersion 7개 국어 1.0.136 · 1.0.126 잔존 0',
      V160.count('June bee Version 1.0.136') == 7 and '1.0.126' not in V160)
check('v318-stereo-tier.js 버전 상수 version: 336', 'version: 336,' in V318 and 'version: 325,' not in V318)
check('v327 공지 카드 7개 국어 noticeBody 맨 위 · v326 아래',
      NOTICES.count('✨ June bee v328 업데이트') == 7
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v336 업데이트" % lg) in NOTICES for lg in LANGS)
      and NOTICES.find('✨ June bee v328 업데이트') < NOTICES.find('✨ June bee v326 업데이트'))
cards = re.findall(r'✨ June bee v326 업데이트</b><span class="ntx">([^<]*)</span>', NOTICES)
check('v326 공지 — 7개 카드 추출 · 비한국어 6개 국어 한글 0건', len(cards) == 7
      and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)], str(len(cards)))
check('v326 공지 한국어 — MediaPlayer · 대기 안내 · 차례/Turn · TTS 폴백',
      len(cards) == 7 and all(k in cards[0] for k in ['MediaPlayer', '대기 안내', '차례', 'Turn', 'TTS']))
check('index.html 4,290,000 B 이하 유지', os.path.getsize(HTML_PATH) <= 4290000,
      '%d B (여유 %d B)' % (os.path.getsize(HTML_PATH), 4290000 - os.path.getsize(HTML_PATH)))
check('index.html ↔ assets/index.html 바이트 동일 SHA-256', sha(HTML_PATH) == sha(os.path.join(ASSETS, 'index.html')))
for m in ['notices.js', 'v160-i18n.js', 'v318-stereo-tier.js', 'v326-tune-panel.js']:
    check('module %s ↔ assets 바이트 동일 SHA-256' % m,
          sha(os.path.join(MOD_DIR, m)) == sha(os.path.join(ASSETS, 'modules', m)))
check('index.html 이 v326-tune-panel.js 모듈을 싣는다 (script src · v318 뒤)',
      '<script src="modules/v326-tune-panel.js"></script>' in html
      and html.find('modules/v318-stereo-tier.js"></script>') < html.find('modules/v326-tune-panel.js"></script>'))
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
for m, src in [('v318-stereo-tier.js', V318), ('notices.js', NOTICES), ('v160-i18n.js', V160),
               ('v326-tune-panel.js', open(os.path.join(MOD_DIR, 'v326-tune-panel.js'), encoding='utf-8').read())]:
    try:
        esprima.parseScript(src)
    except Exception as exc:  # noqa: BLE001
        bad_m.append(m + ':' + str(exc)[:80])
check('esprima — v318 module · notices · v160 문법 통과', not bad_m, str(bad_m))
for f, sz in [('jb_pause_jingle.mp3', 942080), ('jb_sc_ko.wav', 19448), ('jb_sc_en.wav', 21212)]:
    p = os.path.join(RAW, f)
    check('res/raw/%s 존재 (%d B)' % (f, sz), os.path.exists(p) and os.path.getsize(p) == sz,
          str(os.path.getsize(p) if os.path.exists(p) else 'missing'))
check('대기 안내 WAV 14개 (jb_pg_ear_* / jb_pg_no_* × 7개 국어) 유지',
      all(os.path.exists(os.path.join(RAW, 'jb_pg_ear_%s.wav' % lg)) and os.path.exists(os.path.join(RAW, 'jb_pg_no_%s.wav' % lg))
          for lg in LANGS))

# ======================================================================
print('\n[② MainActivity.kt — MediaPlayer 전환 (playVoicePcm/AudioTrack 제거 · 캐시 · 정지 · 폴백 반환값)]')
# ======================================================================
check('v326 필드 — clipPlayers(HashMap<Int, MediaPlayer>) · voiceClipPlayer · voiceClipGen · voiceClipOnEnd',
      'private val clipPlayers = HashMap<Int, MediaPlayer>()' in KT
      and 'private var voiceClipPlayer: MediaPlayer? = null' in KT
      and 'private var voiceClipGen = 0' in KT
      and 'private var voiceClipOnEnd: (() -> Unit)? = null' in KT)
check('AudioTrack 클립 재생 제거 — playVoicePcm 없음 · voiceClipTrack 없음',
      'fun playVoicePcm(' not in KT and 'voiceClipTrack' not in KT)

EC = kt_fun(KT, 'ensureClipPlayer')
check('ensureClipPlayer — 캐시 hit 반환 · MediaPlayer.create(this, resId, attrs, AUDIO_SESSION_ID_GENERATE)',
      'clipPlayers[resId]?.let { return it }' in EC
      and 'MediaPlayer.create(this, resId, attrs, AudioManager.AUDIO_SESSION_ID_GENERATE)' in EC
      and 'clipPlayers[resId] = mp' in EC)
check('ensureClipPlayer — USAGE_MEDIA + CONTENT_TYPE_MUSIC (대기 멜로디와 같은 경로) · 실패하면 null (TTS 폴백)',
      'AudioAttributes.USAGE_MEDIA' in EC and 'AudioAttributes.CONTENT_TYPE_MUSIC' in EC
      and 'CONTENT_TYPE_SPEECH' not in EC and 'return null' in EC and 'catch (t: Throwable)' in EC)
check('ensureClipPlayer — 동시 생성 대비(중복이면 release 후 기존 것 반환) · 준비 로그',
      'if (ex != null) { try { mp.release()' in EC and 'v326 클립 MediaPlayer 준비 res=$resId' in EC)

PC = kt_fun(KT, 'playVoiceClipNow')
check('playVoiceClipNow — ensureClipPlayer(resId) ?: return 0L · 앞 클립 정지(stopVoiceClipLocked) 후 세대 증가 · voiceClipPlayer/OnEnd 저장',
      'ensureClipPlayer(resId) ?: return 0L' in PC and 'stopVoiceClipLocked()' in PC and 'voiceClipGen++' in PC
      and 'voiceClipPlayer = mp' in PC and 'voiceClipOnEnd = onEnd' in PC)
check('playVoiceClipNow — setVolume(gain, gain) · setOnCompletionListener(onVoiceClipDone(gen)) · setOnErrorListener · seekTo(0) · start()',
      'mp.setVolume(gain, gain)' in PC and 'mp.setOnCompletionListener { onVoiceClipDone(gen) }' in PC
      and 'mp.setOnErrorListener' in PC and 'mp.seekTo(0)' in PC and 'mp.start()' in PC)
check('playVoiceClipNow — 길이 ms = MediaPlayer.duration 우선 · 없으면 framesDurMs(clipFor(resId)) · 시작 실패 시 상태 원복 + 0',
      'mp.duration.toLong()' in PC and 'framesDurMs(it)' in PC and 'clipFor(resId)' in PC
      and 'if (voiceClipPlayer === mp && voiceClipGen == gen)' in PC and 'return 0L' in PC)
check('playVoiceClipNow — AudioTrack 없음 (MediaPlayer 만 사용)', 'AudioTrack' not in PC and 'AudioFormat' not in PC)

OD = kt_fun(KT, 'onVoiceClipDone')
check('onVoiceClipDone — 세대(gen) 불일치면 무시 · 현재 플레이어/콜백 정리 · ui.post 로 onEnd 호출(멜로디 9% 복귀)',
      'if (gen != voiceClipGen) return' in OD and 'voiceClipPlayer = null' in OD and 'voiceClipOnEnd = null' in OD
      and 'ui.post { try { c.invoke()' in OD)

ST = kt_fun(KT, 'stopVoiceClipLocked')
check('stopVoiceClipLocked — voiceClipGen++ · voiceClipOnEnd=null · 재생 중이면 pause() · seekTo(0) (release 안 함 — 재사용)',
      'voiceClipGen++' in ST and 'voiceClipOnEnd = null' in ST and 'if (mp.isPlaying) mp.pause()' in ST
      and 'mp.seekTo(0)' in ST and 'release()' not in ST)
SV = kt_fun(KT, 'stopVoiceClipNow')
check('stopVoiceClipNow — voiceClipLock 안에서 stopVoiceClipLocked', 'synchronized(voiceClipLock) { stopVoiceClipLocked() }' in SV)
RL = kt_fun(KT, 'releaseVoiceClipPlayers')
check('releaseVoiceClipPlayers — 캐시한 MediaPlayer 전부 release + clear (앱 종료 시)',
      'for ((_, mp) in clipPlayers)' in RL and 'mp.release()' in RL and 'clipPlayers.clear()' in RL)
ODEST = KT[KT.find('override fun onDestroy()'):KT.find('override fun onDestroy()') + 2400]
check('onDestroy — stopVoiceClipNow → releaseVoiceClipPlayers → 멜로디 정리(pauseMusic?.release) 순서',
      0 < ODEST.find('stopVoiceClipNow()') < ODEST.find('releaseVoiceClipPlayers()') < ODEST.find('pauseMusic?.release()'))

PB = kt_fun(KT, 'pauseBegin')
check('pauseBegin — 언어 정규화 후 안내 리소스 선택(v325GuideEarRes/v325GuideNoRes) · ensureClipPlayer(res) 실패면 return false (JS commonGuide TTS 폴백)',
      'val res = if (withEar) v325GuideEarRes(lc) else v325GuideNoRes(lc)' in PB
      and 'if (ensureClipPlayer(res) == null)' in PB and 'return false' in PB
      and PB.find('ensureClipPlayer(res) == null') < PB.find('ui.post'))
i_mus = PB.find('startPauseMusicNow()')
i_lead = PB.find('PAUSE_GUIDE_LEAD_MS')
i_duck = PB.find('duckPauseMusic(true)')
i_play = PB.find('playVoiceClipNow(res, PAUSE_CLIP_GAIN)')
i_unduck = PB.find('duckPauseMusic(false)')
check('pauseBegin — 멜로디 시작 → 1.2초 뒤 안내: duck(3.5%) → playVoiceClipNow(res, PAUSE_CLIP_GAIN) onEnd duckPauseMusic(false)',
      'stopVoiceClipNow()' in PB and 'startPauseMusicNow()' in PB
      and 0 < i_mus < i_duck < i_play < PB.find('duckPauseMusic(false)', i_play + 60)
      and 'playVoiceClipNow(res, PAUSE_CLIP_GAIN) { if (seq == pauseSeq) duckPauseMusic(false) }' in PB
      and i_lead > i_mus and 'ui.postDelayed' in PB)
check('pauseBegin — 시작 실패(dur<=0) 시 멜로디 원복 · 완료 콜백 유실 대비 dur+500ms 뒤 음량 원복 예약',
      'if (dur <= 0L) duckPauseMusic(false)' in PB and 'dur + 500L' in PB and 'if (seq == pauseSeq) duckPauseMusic(false)' in PB)
check('pauseBegin — diag emit pauseGuideDiag 에 played(=dur) · engine mp 포함 (lang/ear/leadMs/durMs 유지)',
      'emit("pauseGuideDiag", "lang" to lc, "ear" to withEar, "leadMs" to lead, "durMs" to dur, "played" to dur, "engine" to "mp")' in PB
      and 'SystemClock.uptimeMillis() - t0' in PB)
check('pauseBegin — AudioTrack 없음 · playVoicePcm 없음', 'AudioTrack' not in PB and 'playVoicePcm' not in PB)

PE = kt_fun(KT, 'pauseEnd')
check('pauseEnd — pauseSeq++ 로 예약 취소 · v328: stopPauseMusicNow 만 (stopVoiceClipNow 제거 — 재개 Speak 큐 「차」 잘림 방지)',
      'pauseSeq++' in PE and 'stopVoiceClipNow()' not in PE and 'stopPauseMusicNow()' in PE)
SCL = kt_fun(KT, 'stopVoiceClip')
check('stopVoiceClip — ui.post stopVoiceClipNow (즉시 정지)', 'ui.post { try { stopVoiceClipNow()' in SCL)

PS = kt_fun(KT, 'playSpeakCue')
check('playSpeakCue — ko 「차례」(jb_sc_ko) · 그 밖 「Turn」(jb_sc_en) · wav 있으면 framesDurMs(wav) 로 길이 ms 산출',
      'val lc = if (v325Lang(langCode) == "ko") "ko" else "en"' in PS and 'val res = v325CueRes(lc)' in PS
      and 'val wav = clipFor(res) ?: return 0' in PS and 'val dur = framesDurMs(wav)' in PS)
check('playSpeakCue — ensureClipPlayer(res) 실패면 return 0 (JS speakCue → speakText TTS 폴백) · dur.toInt() 반환',
      'if (ensureClipPlayer(res) == null)' in PS and 'return 0' in PS and 'dur.toInt()' in PS
      and PS.find('clipFor(res)') < PS.find('ensureClipPlayer(res)') < PS.find('ui.post'))
check('playSpeakCue — ui.post 안 1500ms 지연 큐 버림 · playVoiceClipNow(res, SPEAK_CUE_GAIN, null) · speakCueDiag 에 played/engine mp · latMs 실측',
      '> 1500L' in PS and 'playVoiceClipNow(res, SPEAK_CUE_GAIN, null)' in PS
      and 'emit("speakCueDiag", "lang" to lc, "durMs" to dur, "latMs" to lat, "played" to played, "engine" to "mp")' in PS
      and 'SystemClock.uptimeMillis() - t0' in PS)
check('playSpeakCue — AudioTrack 없음 · playVoicePcm 없음', 'AudioTrack' not in PS and 'playVoicePcm' not in PS)

PRE = kt_fun(KT, 'preloadVoiceClips')
check('preloadVoiceClips — jb326-preload 백그라운드 WAV 파싱 · ui.post 에서 Speak 큐(jb_sc_ko/jb_sc_en) MediaPlayer 미리 준비 + ensurePauseMusic',
      'jb326-preload' in PRE and 'clipFor(v325CueRes(lc))' in PRE and 'clipFor(v325GuideEarRes(lc))' in PRE
      and 'clipFor(v325GuideNoRes(lc))' in PRE and 'ensureClipPlayer(R.raw.jb_sc_ko)' in PRE
      and 'ensureClipPlayer(R.raw.jb_sc_en)' in PRE and 'ensurePauseMusic()' in PRE and PRE.find('ui.post') > PRE.find('jb326-preload'))

check('볼륨 상수 그대로 — PAUSE_MUSIC_VOL 0.09f · PAUSE_MUSIC_DUCK 0.035f · v332 PAUSE_GUIDE_LEAD_MS 0L · PAUSE_CLIP_GAIN 1.0f · SPEAK_CUE_GAIN 1.0f',
      'const val PAUSE_MUSIC_VOL = 0.09f' in KT and 'const val PAUSE_MUSIC_DUCK = 0.035f' in KT
      and 'const val PAUSE_GUIDE_LEAD_MS = 0L' in KT and 'const val PAUSE_CLIP_GAIN = 1.0f' in KT
      and 'const val SPEAK_CUE_GAIN = 1.0f' in KT)
EM = kt_fun(KT, 'ensurePauseMusic')
check('ensurePauseMusic(대기 멜로디) 유지 — MediaPlayer.create(R.raw.jb_pause_jingle) · isLooping · 9% 음량',
      'MediaPlayer.create(this, R.raw.jb_pause_jingle' in EM and 'mp.isLooping = true' in EM
      and 'mp.setVolume(PAUSE_MUSIC_VOL, PAUSE_MUSIC_VOL)' in EM)
check('DeepgramSpeech 1.0초 endpointing 유지', 'const val NORMAL_MIN_ENDPOINTING_MS = 1000L' in DG)
check('v326 전환 후에도 @JavascriptInterface 5종(pauseBegin/pauseEnd/playSpeakCue/stopVoiceClip/preloadVoiceClips) 유지',
      all(('@JavascriptInterface\n        fun ' + fn + '(') in KT for fn in ['pauseBegin', 'pauseEnd', 'playSpeakCue', 'stopVoiceClip', 'preloadVoiceClips']))

# ======================================================================
print('\n[③ modules/v318-stereo-tier.js — 진단 prefix v326 · played 표시 · played<=0 TTS 폴백]')
# ======================================================================
DBT = js_fun(V318, 'diagBuildText')
check("진단 prefix — 'v336 route=' + route · v326 prefix 잔존 0",
      "'v336 route=' + route" in DBT and "'v326 route='" not in V318)
check("sp/pg 진단 — played 있으면 ' p<ms>' 붙임 (없으면 기존 형식 그대로)",
      "(sp.played != null ? ' p' + sp.played : '')" in DBT and "(pg.played != null ? ' p' + pg.played : '')" in DBT
      and "spTxt = 'sp='" in DBT and "pgTxt = 'pg='" in DBT)
check('speakCueDiag 수신 — diagSt.sp.played 저장 · played<=0 이면 speakCueText(ko/en) speakText 폴백(900ms 게이트)',
      "played:(d.played != null ? Number(d.played) : null)" in V318
      and "window.__jbOn('speakCueDiag'" in V318
      and 'if(d.played != null && Number(d.played) <= 0)' in V318
      and 'hSD.speakText(speakCueText(lcSD), lcSD' in V318 and 'cueUntil = Date.now() + 900;' in V318)
check('pauseGuideDiag 수신 — diagSt.pg.played 저장 · paused 중 played<=0 이면 commonGuide(d.lang) TTS 폴백',
      "window.__jbOn('pauseGuideDiag'" in V318
      and "if(d.played != null && Number(d.played) <= 0 && paused){ commonGuide(d.lang); }" in V318)
check('v325 JS 훅 유지 — V325_SPEAK · speakCueLang · speakCue(Native.playSpeakCue) · pauseAudioStart(Native.pauseBegin→commonGuide) · cueRemain',
      "var V325_SPEAK = { ko:'차례', en:'Turn' };" in V318
      and "function speakCueLang(langCode){ return base(langCode) === 'ko' ? 'ko' : 'en'; }" in V318
      and 'A.playSpeakCue(lc)' in V318 and 'return commonGuide(langCode);' in V318
      and 'window.jb325CueRemain = cueRemain;' in V318)

# ======================================================================
print('\n[④ quickjs 실동작 — played>0 폴백 없음 · 반환 0/false/played0 → TTS 폴백 · 진단 칩]')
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
  pauseBegin: function(l, e){ __bcalls.push(['pauseBegin', String(l), !!e]); return window.__pauseOk !== false; },
  pauseEnd: function(){ __bcalls.push(['pauseEnd']); return true; },
  playSpeakCue: function(l){ __bcalls.push(['playSpeakCue', String(l)]); return (window.__cueMs != null ? window.__cueMs : 440); },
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


def make_ctx(route_json):
    ctx = quickjs.Context()
    ctx.eval(BASE_STUB)
    ctx.eval("window.__route = %s;" % route_json)
    ctx.eval(BRIDGE_STUB)
    ctx.eval(NATIVE)
    ctx.eval(DOM_STUB)
    ctx.eval("localStorage.setItem('jb318_tier','pro');")
    ctx.eval(V318)
    return ctx


# --- 1) 정상 재생(played>0) → 폴백 없음 · 진단 칩에 p<ms> 표시 ---
ctx = make_ctx("{route:'A2DP',a2dp:true,wired:false,ble:false,sco:false,bt:true}")
r = json.loads(ctx.eval("""(() => {
  window.v318.setNow(100000); __bcalls.length = 0; window.__speakText.length = 0;
  __st.dialogOn = true; __st.listenLang = 'ko'; __st.sl = 'ko'; __st.tl = 'en'; __st.pair = ['ko','en']; __st.speaking = false;
  window.v318.tick();
  window.__on.speakCueDiag({ lang:'ko', durMs:440, latMs:27, played:440, engine:'mp' });
  window.__on.pauseGuideDiag({ lang:'ko', ear:true, leadMs:1210, durMs:3210, played:3210, engine:'mp' });
  window.v318.paintDiag(true);
  return JSON.stringify({ ver: window.v318.version, sp: window.__speakText.slice(), diag: document.getElementById('v322Diag').textContent });
})()"""))
check('quickjs: v327 module version 329 · played>0 이면 TTS 폴백 없음', r['ver'] == 336 and r['sp'] == [], str(r)[:160])
check("quickjs: 진단 칩 — v327 prefix · sp=ko d440 l27ms p440 · pg=ko+ear lead1210 d3210 p3210",
      'v336 route=A2DP' in r['diag'] and 'sp=ko d440 l27ms p440' in r['diag'] and 'pg=ko+ear lead1210 d3210 p3210' in r['diag'],
      r['diag'][-140:])

# --- 2) played=0 (시작 실패) → speakCueDiag → speakText 「차례」 폴백 / pauseGuideDiag → commonGuide(대기 멘트) 폴백 ---
r = json.loads(ctx.eval("""(() => {
  window.__speakText.length = 0;
  window.__on.speakCueDiag({ lang:'ko', durMs:440, latMs:27, played:0, engine:'mp' });
  var cueSp = window.__speakText.slice();
  var gate = window.v318.cueRemain();
  return JSON.stringify({ cueSp: cueSp, gate: gate, paused: window.v318.isPaused() });
})()"""))
check('quickjs: speakCueDiag played=0 → speakText("차례", ko) TTS 폴백 · 게이트 900ms',
      r['cueSp'] == [['차례', 'ko']] and 0 < r['gate'] <= 900, str(r))
r = json.loads(ctx.eval("""(() => {
  window.v318.resetState(); window.v318.setNow(200000); __bcalls.length = 0; window.__speakText.length = 0;
  __st.dialogOn = true; __st.listenLang = 'en'; __st.sl = 'en'; __st.tl = 'ko'; __st.pair = ['ko','en']; __st.speaking = false;
  window.v318.tick(); window.v318.setNow(210001); window.v318.tick();
  var paused = window.v318.isPaused();
  var before = window.__speakText.slice();
  window.__on.pauseGuideDiag({ lang:'en', ear:true, leadMs:1210, durMs:0, played:0, engine:'mp' });
  return JSON.stringify({ paused: paused, before: before, after: window.__speakText.slice(), calls: __bcalls.slice() });
})()"""))
check('quickjs: 대기 중 pauseGuideDiag played=0 → commonGuide(en) speakText 폴백 (played>0 이었으면 안 부름)',
      r['paused'] is True and r['before'] == [] and r['after'] == [['On standby. Touch your earbud once to start again.', 'en']]
      and ['pauseBegin', 'en', True] in r['calls'], str(r)[:240])
r = json.loads(ctx.eval("""(() => {
  window.__speakText.length = 0;
  window.__on.pauseGuideDiag({ lang:'en', ear:true, leadMs:1210, durMs:3210, played:3210, engine:'mp' });
  return JSON.stringify(window.__speakText.slice());
})()"""))
check('quickjs: pauseGuideDiag played>0 이면 추가 TTS 폴백 없음', r == [], str(r))

# --- 3) Native 반환 0(playSpeakCue 준비 실패) → speakCue → speakText 「Turn」 폴백 ---
r = json.loads(ctx.eval("""(() => {
  window.v318.resetState(); window.__speakText.length = 0; __bcalls.length = 0; window.__cueMs = 0;
  var ok = window.v318.speakCue('en');
  var out = { ok: ok, sp: window.__speakText.slice(), gate: window.v318.cueRemain(), calls: __bcalls.slice() };
  window.__cueMs = null;
  return JSON.stringify(out);
})()"""))
check('quickjs: Native.playSpeakCue → 0 (MediaPlayer 준비 실패) → speakCue 가 speakText("Turn", en) 폴백',
      r['ok'] is True and r['sp'] == [['Turn', 'en']] and 0 < r['gate'] <= 900 and ['playSpeakCue', 'en'] in r['calls'], str(r))

# --- 4) pauseBegin false(준비 실패) → pauseAudioStart → commonGuide(TTS) 폴백 · true 면 폴백 없음 ---
r = json.loads(ctx.eval("""(() => {
  window.v318.resetState(); window.__speakText.length = 0; __bcalls.length = 0; window.__pauseOk = false;
  var ok = window.v318.pauseAudioStart('ko');
  var out = { ok: ok, sp: window.__speakText.slice(), calls: __bcalls.slice() };
  window.__pauseOk = null;
  return JSON.stringify(out);
})()"""))
check('quickjs: Native.pauseBegin → false (MediaPlayer 준비 실패) → pauseAudioStart 가 commonGuide(대기 멘트) speakText 폴백',
      r['ok'] is True and r['sp'] == [['대기 중이에요. 이어폰을 한 번 터치하면 다시 시작해요.', 'ko']]
      and ['pauseBegin', 'ko', True] in r['calls'], str(r)[:240])
r = json.loads(ctx.eval("""(() => {
  window.v318.resetState(); window.__speakText.length = 0; __bcalls.length = 0;
  var ok = window.v318.pauseAudioStart('ko');
  return JSON.stringify({ ok: ok, sp: window.__speakText.slice(), calls: __bcalls.slice() });
})()"""))
check('quickjs: Native.pauseBegin → true 면 commonGuide(TTS) 폴백 없음 (pauseBegin 만 호출)',
      r['ok'] is True and r['sp'] == [] and r['calls'] == [['pauseBegin', 'ko', True]], str(r))

# --- 5) 차례 넘김(en) → playSpeakCue(en) · 재개 → pauseEnd → playSpeakCue(ko) (v325 흐름 유지) ---
r = json.loads(ctx.eval("""(() => {
  window.v318.resetState(); window.v318.setNow(300000); __bcalls.length = 0; window.__speakText.length = 0;
  __st.dialogOn = true; __st.listenLang = 'ko'; __st.sl = 'ko'; __st.tl = 'en'; __st.pair = ['ko','en']; __st.speaking = false;
  window.v318.tick(); __bcalls.length = 0;
  window.jb318OnFlip('en');
  var flip = __bcalls.slice(); __bcalls.length = 0;
  window.v318.enterPause(false, 'test');
  var pause = __bcalls.slice(); __bcalls.length = 0;
  window.jb316EarKey(126);
  var resume = __bcalls.slice();
  return JSON.stringify({ flip: flip, pause: pause, resume: resume, sp: window.__speakText.slice() });
})()"""))
check('quickjs: v325 흐름 유지 — 차례 넘김 speakCue(en) · 대기 pauseBegin · 재개 pauseEnd→speakCue(ko) · 네이티브 성공 시 TTS 폴백 0',
      ['playSpeakCue', 'en'] in r['flip'] and ['pauseBegin', 'ko', True] in r['pause']
      and r['resume'].index(['pauseEnd']) < r['resume'].index(['playSpeakCue', 'ko'])
      and r['sp'] == [], str(r)[:260])

# ======================================================================
print('\n[⑤ 자동 대화 문턱·증폭 · 테스트 튜닝 패널 단말 · 차례 언어별 대기시간(ko 1.0s / 그 밖 1.4s)]')
# ======================================================================
V326T = open(os.path.join(MOD_DIR, 'v326-tune-panel.js'), encoding='utf-8').read()
check('DeepgramSpeech 상수 — v332: 증폭 기본 3.2배 (EAR_GAIN_DEFAULT 3.2f · 1.0~3.5) · 문턱 기본 -46dB (EAR_FLOOR_DB_DEFAULT -46.0 · -56~-26)',
      'private const val EAR_GAIN_DEFAULT = 3.2f' in DG and 'private const val EAR_GAIN_MIN = 1.0f' in DG
      and 'private const val EAR_GAIN_MAX = 3.5f' in DG and 'private const val EAR_FLOOR_DB_DEFAULT = -46.0' in DG
      and 'private const val EAR_FLOOR_DB_MIN = -56.0' in DG and 'private const val EAR_FLOOR_DB_MAX = -26.0' in DG
      and 'EAR_GAIN_DEFAULT = 1.8f' not in DG and 'EAR_FLOOR_DB_DEFAULT = -42.0' not in DG)
check('DeepgramSpeech 게이트 — 자동 대화(폰 마이크)도 튜닝 게이트(earGateCfg · 기본 ON) · SCO 주머니 모드만 항상 ON 유지',
      'val softGateOn = earGateCfg' in DG and 'val earGateCfg = if (scoPocket) true else earGateOn' in DG)
check('DeepgramSpeech 문턱 — 자동 대화도 earFloorDb(기본 -42dB) 하나만 사용 · 소음 바닥+12dB 마진/절대 최소 -38dB 항 제거',
      'val gateFloorDb = if (s.earphone) earFloorCfg else earFloorDb' in DG and 'val loudNow = db > gateFloorDb' in DG
      and 'NOISE_GATE_MARGIN_DB' not in DG and 'NORMAL_FLOOR_DB' not in DG)
check('DeepgramSpeech 증폭 — 자동 대화(폰 마이크) else 경로도 tunable earGain (v330 기본 1.8배) · SCO 고정값(-26dB/700ms) 유지',
      'else applyBluetoothGain(copy, earGain)' in DG and 'private const val SCO_FIXED_FLOOR_DB = -26.0' in DG
      and 'private const val SCO_FIXED_ENDPOINT_MS = 700' in DG)
check('MainActivity 튜닝 기본값 — v332: gain 3.2 · gateOn true · floorDb -46.0 · endpointMs 1000',
      'private var earTuneGain = 3.2' in KT and 'private var earTuneGateOn = true' in KT
      and 'private var earTuneFloorDb = -46.0' in KT and 'private var earTuneEndpointMs = 1000' in KT
      and 'earTuneGain = 1.8' not in KT and 'earTuneFloorDb = -42.0' not in KT)
check('MainActivity setEarphoneTune 브리지 유지 — gain 1.0~3.5 · floorDb -56~-26 클램프 · deepgramSpeech 에 즉시 전달',
      '@JavascriptInterface\n        fun setEarphoneTune(' in KT and 'earTuneGain = gain.coerceIn(1.0, 3.5)' in KT
      and 'earTuneFloorDb = floorDb.coerceIn(-56.0, -26.0)' in KT
      and 'deepgramSpeech?.setEarphoneTune(earTuneGain, earTuneGateOn, earTuneFloorDb, earTuneEndpointMs)' in KT)
check('MainActivity startListen — 튜닝값을 이어폰 모드가 아니어도(자동 대화) 매번 DeepgramSpeech 에 전달',
      'if (earphoneMode) {\n            try { ds.setEarphoneLangs(earphoneSl, earphoneTl) } catch (t: Throwable) { }\n        }\n        /* v326 🎛️ 테스트 튜닝값' in KT
      and '/* v326 🎛️ 테스트 튜닝값(증폭·문턱·게이트) — 자동 대화(폰 마이크)에도 적용되므로 이어폰 모드가 아니어도 넘긴다 */\n        try { ds.setEarphoneTune(earTuneGain, earTuneGateOn, earTuneFloorDb, earTuneEndpointMs) } catch (t: Throwable) { }' in KT)
check('v326-tune-panel.js — v332 정의값 { gain 3.2 · gateOn true · floorDb -46 · endpointMs 1000 } · def: 332 마커 · localStorage jb326_tune_v1',
      'var LS = \'jb326_tune_v1\';' in V326T
      and 'var DEF = { gain: 3.2, gateOn: true, floorDb: -46, endpointMs: 1000 };' in V326T
      and 'var DEF_MARK = 332;' in V326T)
check('v326-tune-panel — 설정 시트 #v221EarCard 안에 #v326TuneBox 를 만든다 (index.html 에 raw HTML 추가 없음)',
      'getElementById(\'v221EarCard\')' in V326T and 'mk(\'div\', \'v326TuneBox\'' in V326T
      and 'card.appendChild(box)' in V326T)
check('v326-tune-panel — 슬라이더 3개(문턱 -56~-26 step 2 · 증폭 1.0~3.5 step 0.1 · 대기 700~2000 step 100) + 현재값 표시 + 소음 차단 체크 + 기본값 복원',
      "floorMin: -56, floorMax: -26" in V326T and "gainMin: 1.0, gainMax: 3.5" in V326T and "epMin: 700, epMax: 2000" in V326T
      and "els.floor.step = '2'" in V326T and "els.gain.step = '0.1'" in V326T and "els.ep.step = '100'" in V326T
      and "els.floorVal.textContent = q.floorDb + 'dB'" in V326T and "q.gain.toFixed(1) + 'x'" in V326T
      and "els.epVal.textContent = q.endpointMs + 'ms'" in V326T
      and "mk('input', 'v326GateChk'" in V326T and "mk('button', 'v326TuneReset'" in V326T)
check('v326-tune-panel — AndroidNative.setEarphoneTune(gain, gateOn, floorDb, endpointMs) 로 즉시 전달 (저장·그리기·싱크)',
      "A.setEarphoneTune(q.gain, !!q.gateOn, q.floorDb, q.endpointMs)" in V326T
      and 'lsSet(LS, JSON.stringify(t));\n    sync(t);\n    paint(t);' in V326T)
TBLK = V326T[V326T.find('var T = {'):V326T.find('};', V326T.find('var T = {'))]
check('v326-tune-panel 문구 7개 국어 — 비한국어 한글 0건 · 모든 키에 ko/en 존재',
      all((k + ': {') in TBLK for k in ['head', 'hint', 'floor', 'gain', 'gate', 'reset', 'resetDone'])
      and not [m for m in re.findall(r"(?:en|ja|zh|th|vi|es): '([^']*)'", TBLK) if HANGUL.search(m)])
check('index.html 대기시간 상수 — v333: V234_DIALOG_SILENCE_MIN_MS 2500 · V326_EN_SILENCE_MIN_MS 2500',
      'var V234_DIALOG_SILENCE_MIN_MS = 2500;' in html and 'var V326_EN_SILENCE_MIN_MS = 2500;' in html)
DSM = js_fun(html, 'dialogSilenceMs')
check('dialogSilenceMs — listenLang 이 ko 면 1000 · 그 밖(en 등)은 1400 · 이어폰 모드는 기존 v 반환 유지',
      "var koTurn = String(listenLang || '').toLowerCase().split(/[-_]/)[0] === 'ko';" in DSM
      and 'return Math.max(koTurn ? V234_DIALOG_SILENCE_MIN_MS : V326_EN_SILENCE_MIN_MS, v);' in DSM
      and 'if(typeof v221EarOn !== \'undefined\' && v221EarOn) return v;' in DSM)
FL = js_fun(html, 'flipListen')
check('flipListen — listenLang 바뀐 뒤 AND.setSilenceMs(dialogSilenceMs()) 로 네이티브 대기시간 갱신 유지 · dialogStart 도 동일',
      'if(typeof AND !== \'undefined\' && AND && AND.setSilenceMs) AND.setSilenceMs(dialogSilenceMs());' in FL
      and 'if(AND && AND.setSilenceMs) AND.setSilenceMs(dialogSilenceMs());' in html)
check('네이티브 클램프가 1400 허용 — DeepgramSpeech NORMAL_MIN_ENDPOINTING_MS 1000L · MAX_ENDPOINTING_MS 2500L · s.silenceMs.coerceIn(NORMAL_MIN_ENDPOINTING_MS, MAX_ENDPOINTING_MS)',
      'const val NORMAL_MIN_ENDPOINTING_MS = 1000L' in DG and 'private const val MAX_ENDPOINTING_MS = 2500L' in DG
      and 's.silenceMs.coerceIn(NORMAL_MIN_ENDPOINTING_MS, MAX_ENDPOINTING_MS)' in DG
      and 'whisperSilenceMs.toLong().coerceIn(450L, 2000L).toInt()' in KT)

dsm_ctx = quickjs.Context()
dsm_ctx.eval("var listenLang='ko', V234_DIALOG_SILENCE_MIN_MS=1000, V326_EN_SILENCE_MIN_MS=1400, GATHER_MS=700, GATHER_MS_2=700, v221EarOn=false; "
              "function getDialogPair(){ return ['ko','en']; } function dialogWaitMs(a,b,c){ return 700; }" + DSM +
              "; (function(){ var o={}; listenLang='ko'; o.ko=dialogSilenceMs(); listenLang='en'; o.en=dialogSilenceMs(); "
              "listenLang='en-US'; o.enUS=dialogSilenceMs(); listenLang='ja'; o.ja=dialogSilenceMs(); listenLang='ko'; v221EarOn=true; o.ear=dialogSilenceMs(); "
              "globalThis.__o=JSON.stringify(o); })();")
r = json.loads(dsm_ctx.eval('globalThis.__o'))
check('quickjs: dialogSilenceMs — ko=1000 · en=1400 · en-US=1400 · ja=1400 · 이어폰 모드는 v(700) 그대로',
      r == {'ko': 1000, 'en': 1400, 'enUS': 1400, 'ja': 1400, 'ear': 700}, str(r))

# ======================================================================
print('\n[⑥ quickjs — v326 테스트 튜닝 패널 (슬라이더→저장→네이티브 전달 · 기본값 복원)]')
# ======================================================================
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

pctx = quickjs.Context()
pctx.eval(PANEL_STUB)
pctx.eval("localStorage.setItem('ui_lang_v1','ko');")
pctx.eval(V326T)
r = json.loads(pctx.eval("""(() => {
  var box = document.getElementById('v326TuneBox');
  var floorEl = null, gainEl = null, gateEl = null, resetEl = null, floorVal = null, gainVal = null;
  for(var i=0;i<box.children.length;i++){ var c = box.children[i]; if(c.id==='v326Floor') floorEl = c; }
  // box 안(label children)에서 찾는다
  function walk(n, out){ if(!n) return; if(n.id) out[n.id] = n; for(var j=0;j<(n.children||[]).length;j++) walk(n.children[j], out); }
  var all = {}; walk(box, all);
  return JSON.stringify({ hasBox: !!box, cardChild: document.getElementById('v221EarCard').children.length,
    ids: Object.keys(all).sort(), calls: window.__tuneCalls.slice(), floorVal: all['v326FloorVal'] ? all['v326FloorVal'].textContent : '',
    gainVal: all['v326GainVal'] ? all['v326GainVal'].textContent : '', epVal: all['v326EndpointVal'] ? all['v326EndpointVal'].textContent : '', head: all['v326TuneHead'] ? all['v326TuneHead'].textContent : '',
    ls: localStorage.getItem('jb326_tune_v1') });
})()"""))
check('quickjs: 패널 생성 — #v221EarCard 안 #v326TuneBox · 슬라이더/값/체크/버튼 id 존재 · v332 기본값 표시(-46dB · 3.2x · 1000ms)',
      r['hasBox'] is True and r['cardChild'] >= 1
      and all(k in r['ids'] for k in ['v326Floor', 'v326FloorVal', 'v326Gain', 'v326GainVal', 'v326Endpoint', 'v326EndpointVal', 'v326GateChk', 'v326TuneReset', 'v326TuneHead'])
      and r['floorVal'] == '-46dB' and r['gainVal'] == '3.2x' and r['epVal'] == '1000ms' and r['head'] == '🎛️ 테스트 튜닝', str(r)[:220])
check('quickjs: 부팅 시 기본값을 네이티브로 전달 — setEarphoneTune(3.2, true, -46, 1000) · 저장된 값이 없으면 기본값으로 동작',
      r['calls'][-1:] == [[3.2, True, -46, 1000]] and r['ls'] is None, str(r['calls']))
r = json.loads(pctx.eval("""(() => {
  var all = {}; (function walk(n){ if(!n) return; if(n.id) all[n.id] = n; for(var j=0;j<(n.children||[]).length;j++) walk(n.children[j]); })(document.getElementById('v326TuneBox'));
  window.__tuneCalls.length = 0;
  all['v326Floor'].value = '-30'; all['v326Floor'].fire('input');
  var afterFloor = { calls: window.__tuneCalls.slice(), val: all['v326FloorVal'].textContent };
  window.__tuneCalls.length = 0;
  all['v326Gain'].value = '2.5'; all['v326Gain'].fire('change');
  var afterGain = { calls: window.__tuneCalls.slice(), val: all['v326GainVal'].textContent };
  window.__tuneCalls.length = 0;
  all['v326GateChk'].checked = false; all['v326GateChk'].fire('change');
  var afterGate = { calls: window.__tuneCalls.slice() };
  return JSON.stringify({ a: afterFloor, b: afterGain, c: afterGate, ls: localStorage.getItem('jb326_tune_v1'), api: !!window.v326Tune });
})()"""))
check('quickjs: 문턱 슬라이더 -30 → setEarphoneTune(3.2, true, -30, 1000) · 표시 "-30dB"',
      r['a']['calls'] == [[3.2, True, -30, 1000]] and r['a']['val'] == '-30dB', str(r['a']))
check('quickjs: 증폭 슬라이더 2.5 → setEarphoneTune(2.5, true, -30, 1000) · 표시 "2.5x"',
      r['b']['calls'] == [[2.5, True, -30, 1000]] and r['b']['val'] == '2.5x', str(r['b']))
check('quickjs: 소음 차단 체크 해제 → setEarphoneTune(2.5, false, -30, 1000) · localStorage 반영 · window.v326Tune API',
      r['c']["calls"] == [[2.5, False, -30, 1000]] and json.loads(r['ls'])["gateOn"] is False and r['api'] is True, str(r['c']))
r = json.loads(pctx.eval("""(() => {
  var all = {}; (function walk(n){ if(!n) return; if(n.id) all[n.id] = n; for(var j=0;j<(n.children||[]).length;j++) walk(n.children[j]); })(document.getElementById('v326TuneBox'));
  window.__tuneCalls.length = 0;
  all['v326TuneReset'].fire('click');
  return JSON.stringify({ calls: window.__tuneCalls.slice(), floorVal: all['v326FloorVal'].textContent, gainVal: all['v326GainVal'].textContent,
    gate: all['v326GateChk'].checked, ls: localStorage.getItem('jb326_tune_v1'), toast: window.__toast });
})()"""))
check('quickjs: ↺ 기본값 — setEarphoneTune(3.2, true, -46, 1000) · 표시/체크/저장 초기화 · def: 332 마커 · 토스트',
      r['calls'] == [[3.2, True, -46, 1000]] and r['floorVal'] == '-46dB' and r['gainVal'] == '3.2x'
      and r['gate'] is True and json.loads(r['ls']) == {'gain': 3.2, 'gateOn': True, 'floorDb': -46, 'endpointMs': 1000, 'def': 332}
      and r['toast'] == '튜닝값을 기본값으로 되돌렸어요', str(r)[:200])


# --- ⑥-b) 대기시간 슬라이더(700~2000ms) → setEarphoneTune(endpointMs) 전달 ---
r = json.loads(pctx.eval("""(() => {
  var all = {}; (function walk(n){ if(!n) return; if(n.id) all[n.id] = n; for(var j=0;j<(n.children||[]).length;j++) walk(n.children[j]); })(document.getElementById('v326TuneBox'));
  window.__tuneCalls.length = 0;
  all['v326Endpoint'].value = '1800'; all['v326Endpoint'].fire('input');
  return JSON.stringify({ calls: window.__tuneCalls.slice(), val: all['v326EndpointVal'].textContent, ls: localStorage.getItem('jb326_tune_v1') });
})()"""))
check('quickjs: 대기시간 슬라이더 1800 → setEarphoneTune(3.2, true, -46, 1800) · 표시 "1800ms" · 저장', 
      r['calls'] == [[3.2, True, -46, 1800]] and r['val'] == '1800ms' and json.loads(r['ls'])['endpointMs'] == 1800, str(r))
pctx.eval("window.v326Tune.reset();")

# ======================================================================
print('\n[⑦ cut 진단 — 어느 경로가 문장을 끊었는지 (칩 cut=why lang ms n · DeepgramSpeech 로그)]')
# ======================================================================
check('DeepgramSpeech — lastCutWhy / lastCutInfo 필드 · 마지막 문장 끊김 경로 기록',
      'var lastCutWhy: String = ""' in DG and 'var lastCutInfo: String = ""' in DG)
check('DeepgramSpeech — cutWhy 기록: server(allDone speech_final) · local(로컬 침묵 break) · stop · max · nospeech · idle10s',
      'cutWhy = if (s.allDone()) "server" else "fail"' in DG and 'cutWhy = "local"; break' in DG
      and 'cutWhy = if (s.stopRequested) "stop" else "cancel"; break' in DG and 'cutWhy = "max"; break' in DG
      and 'cutWhy = "nospeech"; break' in DG and 'cutWhy = "idle10s"' in DG)
check('DeepgramSpeech — 로컬 break 시 dgQuietFor 기록 · silenceBreakMs/dgQuietFor/endpointed/finalized/elapsed/voicedGap 근거 · "v326 cut why=" 로그',
      'lastDgQuietFor = dgQuietFor' in DG
      and 'silenceBreakMs=${silenceBreakMs} dgQuietFor=$lastDgQuietFor endpointed=' in DG
      and 'finalized=${try { s.streams.count { it.finalized } }' in DG
      and 'elapsed=${elapsedMs}ms voicedGap=${elapsedMs - lastVoicedMs}ms' in DG
      and 'Log.i(TAG, "v326 cut why=$lastCutWhy $cutInfo len=${text.length}")' in DG)
check('MainActivity Deepgram 콜백 — srFinal 에 why(ds.lastCutWhy) · info(ds.lastCutInfo) 를 함께 emit',
      'emit("srFinal", "text" to text, "why" to ds.lastCutWhy, "info" to ds.lastCutInfo)' in KT)
check('index.html — dialogCommit 이 window.jb326Cut(window.__jcw||\'\', t.length, listenLang, dialogLastSpeechAt) 호출 · dialogSentenceEnd __jcw=\'timer\' · dialogFinalizeNow __jcw=\'final\'',
      "if(window.jb326Cut) window.jb326Cut(window.__jcw||'', t.length, listenLang, dialogLastSpeechAt);" in html
      and "window.__jcw='timer';\n    dialogCommit(" in html
      and "window.__jcw='final';\n    clearDialogSilence();" in html)
check('v318 모듈 — diagSt.cut {w,lang,ms,n} · window.jb326Cut(srFinal:<why> / timer) · srFinal 이벤트에서 d.why 보관 · resetState 초기화',
      "cut:{ w:'', lang:'', ms:-1, n:0 }" in V318
      and 'window.jb326Cut = function(w, n, lang, lastSpeechAt){' in V318
      and "why = window.__jb326FinalWhy ? ('srFinal:' + window.__jb326FinalWhy) : 'srFinal';" in V318
      and "if(d && d.why) window.__jb326FinalWhy = String(d.why);" in V318
      and "diagSt.cut = { w:'', lang:'', ms:-1, n:0 };" in V318)
DBT2 = js_fun(V318, 'diagBuildText')
check("진단 칩 cut=… — diagBuildText 가 cutTxt = 'cut=' + (w + lang + ms + 'ms n' + n) 를 끝에 붙임",
      "var cutTxt = 'cut=' + (ct.w ? (ct.w + ' ' + (ct.lang || '-') + ' ' + (ct.ms != null ? ct.ms : -1) + 'ms n' + (ct.n || 0)) : '-');" in DBT2
      and "+ ' | ' + pgTxt + ' | ' + amTxt + ' | ' + cutTxt;" in DBT2)

r = json.loads(ctx.eval("""(() => {
  window.v318.resetState(); window.v318.setNow(0);
  var t0 = Date.now();
  window.__on.srFinal({ text:'Hello world', why:'local', info:'silenceBreakMs=1400' });
  window.jb326Cut('final', 12, 'en', t0 - 1500);
  window.v318.paintDiag(true);
  var d1 = document.getElementById('v322Diag').textContent;
  window.jb326Cut('timer', 5, 'ko', Date.now() - 400);
  window.v318.paintDiag(true);
  var d2 = document.getElementById('v322Diag').textContent;
  window.__on.srFinal({ text:'Good morning', why:'server', info:'' });
  window.jb326Cut('final', 10, 'en', Date.now() - 1200);
  window.v318.paintDiag(true);
  var d3 = document.getElementById('v322Diag').textContent;
  window.v318.resetState(); window.v318.paintDiag(true);
  var d0 = document.getElementById('v322Diag').textContent;
  return JSON.stringify({ d1: d1, d2: d2, d3: d3, d0: d0 });
})()"""))
check('quickjs: srFinal(why=local) 뒤 확정 → cut=srFinal:local en ~1500ms n12 (칩에 표시)',
      'cut=srFinal:local en ' in r['d1'] and 'ms n12' in r['d1'], r['d1'][-90:])
check('quickjs: JS 타이머 확정 → cut=timer ko ~400ms n5', 'cut=timer ko ' in r['d2'] and 'ms n5' in r['d2'], r['d2'][-90:])
check('quickjs: 서버 speech_final 확정 → cut=srFinal:server en … n10 · 초기 상태는 cut=- (v332: 칩 끝에 earKey=0 earKeyEv=0)', 
      'cut=srFinal:server en ' in r['d3'] and 'ms n10' in r['d3'] and 'cut=-' in r['d0'] and r['d0'].rstrip().endswith('earKey=0 earKeyEv=0'), (r['d3'][-60:], r['d0'][-40:]))

# ======================================================================
print('\n[⑧ noSco1 통화 라우팅 안전장치 — 모노↔스테레오 왔다갔다 방지 (1초 감시 · pause/큐/장치 변화 때 정리)]')
# ======================================================================
check('MainActivity — AUTO_SCO_GUARD_MS 400L (v328 강화) · autoScoGuardRunnable(autoStereoNoSco 일 때만 autoScoGuardTick) · autoStereoNoSco 일 때만 돔',
      'const val AUTO_SCO_GUARD_MS = 400L' in KT and 'private val autoScoGuardRunnable = object : Runnable {' in KT
      and 'if (autoStereoNoSco) autoScoGuardTick("tick")' in KT and 'ui.postDelayed(this, AUTO_SCO_GUARD_MS)' in KT)
GS = kt_fun(KT, 'autoScoGuardTick')
check('autoScoGuardTick — noSco1 아니면 탈출 · earScoKeep 이면 탈출(v328: noSco 에선 btKeepSession 도 막지 않음) · SCO/commMode/scoOn/commDev 남으면 clearCommunicationDevice·stopBluetoothSco·isBluetoothScoOn=false·MODE_NORMAL + 로그',
      'if (!autoStereoNoSco) return' in GS and 'if (earScoKeep()) return' in GS
      and 'am.clearCommunicationDevice()' in GS and 'am.stopBluetoothSco()' in GS
      and 'am.isBluetoothScoOn = false' in GS and 'am.mode = AudioManager.MODE_NORMAL' in GS
      and 'v326 autoScoGuard($reason)' in GS)
SAM = kt_fun(KT, 'setAutoStereoMode')
check('setAutoStereoMode — 켜면 autoScoGuardTick("on") + 1초 감시 시작 · 끄면 removeCallbacks(감시 중지)',
      'autoScoGuardTick("on")' in SAM and 'ui.postDelayed(autoScoGuardRunnable, AUTO_SCO_GUARD_MS)' in SAM
      and 'ui.removeCallbacks(autoScoGuardRunnable)' in SAM)
PB2 = kt_fun(KT, 'pauseBegin')
check('pauseBegin — 멜로디 시작 전 autoScoGuardTick("pauseBegin") · 안내(1.2초 뒤) 전에도 autoScoGuardTick("pauseGuide")',
      0 < PB2.find('autoScoGuardTick("pauseBegin")') < PB2.find('startPauseMusicNow()')
      and 0 < PB2.find('autoScoGuardTick("pauseGuide")') < PB2.find('duckPauseMusic(true)'))
PS2 = kt_fun(KT, 'playSpeakCue')
check('playSpeakCue — 재생 직전 autoScoGuardTick("speakCue")', 0 < PS2.find('autoScoGuardTick("speakCue")') < PS2.find('playVoiceClipNow(res, SPEAK_CUE_GAIN, null)'))
check('AudioDeviceCallback — 장치 추가/제거 때 autoScoGuardSoon · onDestroy 에서 감시 중지 · autoScoGuardSoon 정의',
      'autoScoGuardSoon("device+")' in KT and 'autoScoGuardSoon("device-")' in KT
      and 'ui.removeCallbacks(autoScoGuardRunnable)' in KT[KT.find('override fun onDestroy()'):KT.find('override fun onDestroy()') + 2600]
      and 'private fun autoScoGuardSoon(reason: String)' in KT)


# ======================================================================
print('\n[⑨ 오디오 모드·SCO 변경 추적 (am= 토큰) — 어느 호출이 통화 라우팅을 바꿨는지 칩 한 줄로]')
# ======================================================================
check('MainActivity — amTrack/amObserve 추적 필드(amCallN3·amCallN·amCallSco·amCallLast·amObsMode·amChgN·amChgLast)와 함수',
      all(x in KT for x in ['@Volatile private var amCallN3 = 0', '@Volatile private var amCallN = 0', '@Volatile private var amCallSco = 0',
                            '@Volatile private var amCallLast = ""', '@Volatile private var amObsMode = -1', '@Volatile private var amObsSco = false',
                            '@Volatile private var amChgN = 0', '@Volatile private var amChgLast = ""',
                            'private fun amTrack(name: String, what: String)', 'private fun amObserve(am: AudioManager?, src: String)']))
check('amTrack 기록 지점 — releaseBluetoothMic · clearCommAudio · resetBtAudio · autoScoGuard · acquireBtMic(m3/devSet/m3retry/m0/scoOn) · kickBtSco',
      'amTrack("releaseBluetoothMic", "devClr")' in KT and 'amTrack("releaseBluetoothMic", "scoOff")' in KT and 'amTrack("releaseBluetoothMic", "m0")' in KT
      and 'amTrack("clearCommAudio", "m0")' in KT and 'amTrack("resetBtAudio", "m0")' in KT
      and 'amTrack("autoScoGuard", "m0")' in KT and 'amTrack("acquireBtMic", "m3")' in KT and 'amTrack("acquireBtMic", "m3retry")' in KT
      and 'amTrack("acquireBtMic", "devSet")' in KT and 'amTrack("acquireBtMic", "scoOn")' in KT and 'amTrack("kickBtSco", "scoOn")' in KT)
check('amObserve — getAudioDiag · autoScoGuardTick · emitAudioRoute 에서 실제 mode/SCO 변화를 감지 (시스템·다른 앱 변경 포함)',
      'amObserve(am, "diag")' in KT and 'amObserve(am, "guard")' in KT and 'amObserve(am, "route")' in KT
      and 'amChgLast = "$src:${amObsMode}→$m"' in KT)
GD = kt_fun(KT, 'getAudioDiag')
check('getAudioDiag — amN · amN3 · amSco · amLast · amChg · amChgLast 를 JSON 에 넣는다',
      all(('o.put("' + k + '", am' in GD) for k in ['amN', 'amN3', 'amSco', 'amLast', 'amChg', 'amChgLast']))
DBT3 = js_fun(V318, 'diagBuildText')
check("진단 칩 am= 토큰 — am=모드×amN3(last=amLast chg amChg amChgLast) · cutTxt 뒤가 아니라 cut 앞에 붙임",
      "var amTxt = 'am=' + mode + '×' + amN3 + '(last=' + amLast + ' chg' + amChg + (nd.amChgLast ? (' ' + String(nd.amChgLast)) : '') + ')';" in DBT3
      and "+ ' | ' + amTxt + ' | ' + cutTxt;" in DBT3)

r = json.loads(ctx.eval("""(() => {
  window.AndroidNative.getAudioDiag = function(){ return JSON.stringify({route:'A2DP', a2dp:true, sco:true, wired:false, ble:false, scoOn:true, mode:3, noSco:true, commDev:7,
    amN3:4, amN:9, amSco:5, amLast:'releaseBluetoothMic:m0', amChg:2, amChgLast:'guard:3→0'}); };
  window.v318.paintDiag(true);
  var t = document.getElementById('v322Diag').textContent;
  window.AndroidNative.getAudioDiag = function(){ return JSON.stringify(window.__route); };
  return JSON.stringify({ t: t });
})()"""))
check('quickjs: 진단 칩 am= 토큰 — mode=3 · amN3=4 · last=releaseBluetoothMic:m0 · chg2 guard:3→0',
      'am=3×4(last=releaseBluetoothMic:m0 chg2 guard:3→0)' in r['t'], r['t'][-140:])

print('\n' + '=' * 70)
if fails:
    print('FAILED %d / %d:' % (len(fails), checks[0]))
    for f in fails:
        print('  -', f)
    print('FAILED: ' + ', '.join(fails))
    sys.exit(1)
print('v326 %d개 검사 전부 통과 ✅' % checks[0])
print('ALL_PASS')
