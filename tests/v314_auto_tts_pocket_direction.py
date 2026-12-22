# -*- coding: utf-8 -*-
"""v314 검사 — June bee v314 (1.0.115 / versionCode 315)
   🔊 자동모드 TTS 보호 · 👖 주머니 모드 격리 · ⇄ 자동모드 방향 라벨 통일 · ⚡ 자동모드 즉시 연결 & 실시간 글자

  ① 버전 314 / 1.0.115 · v314 공지 7개 국어 맨 위 · 자산 SHA · esprima · index 4.29MB 이하
  ② Q1 🔊 자동모드 TTS 보호
     · modules/v314-voice.js — reading 잠금: 읽는 동안 dialogStart 지연 · flipListen/switchTurnNow/dialogHandle ·
       중간 stopSpeak/v156QuietForListen/v177StopSpeakForListen/blur 끊기 차단 · ttsDone(onDone) + 잔향 간격 뒤 재개
     · index.html — stopSpeak(force) · Native.stopSpeech(force) → stopSpeakingForce · ⏹ stopAndReset·v157MuteSpeech 강제
     · MainActivity.kt — autoTtsActive · stopSpeaking() 이 autoQuiet&&ttsBusy&&autoTtsActive 면 무시 · stopSpeakingForce()
       · endTtsSession/stopSpeakingNow 초기화 · beginListen ttsBusy 재시도
  ③ Q2 👖 주머니 모드 격리
     · v239BtMicOn/v256MicMode — 핸즈프리 ON + 블루투스 이어폰 실제 연결일 때만 pocket
     · 거부 토스트(핸즈프리 OFF / BT 미연결) · 연결 끊김·핸즈프리 OFF 시 자동 📱 복귀
     · MainActivity — btHeadphonesConnected() · setEarphoneBtMic 거부 · acquireBluetoothMic 가드 · setEarphoneMode 리셋
     · DeepgramSpeech — useBluetoothInput 은 earphoneMode 일 때만 SCO
  ④ Q3 ⇄ 자동모드 방향 라벨 통일
     · 위 버튼 · 입력 힌트 · 본문 방향 라벨 · 결과 카드 언어 라벨 → 현재 듣는 차례(listenLang → 상대)
     · flipListen 마다 지난 턴 글씨 비우고 새 방향으로 · v310DirectionTick 자동모드 위임
  ⑤ Q4 ⚡ 자동모드 딥그램 0초 즉시 연결 · 실시간 중간 글자
     · MainActivity manualTurn = !earphoneMode && !keepListenActive && !tutorListenActive (!autoQuiet 제거)
     · DeepgramSpeech s.manual 즉시 연결 경로 + interim onPartial → srPartial → dialog onresult 입력창 즉시 반영
  ⑥ quickjs 실동작 시뮬레이션 — Q1 잠금·재개 · Q2 격리·복귀·거부 토스트 · Q3 라벨 통일·턴 비움
  ⑦ 회귀 앵커 — 기존 기능 유지

  python3 tests/v314_auto_tts_pocket_direction.py
"""
import hashlib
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


def mod(name):
    return open(os.path.join(MOD_DIR, name), encoding='utf-8').read()


V314 = mod('v314-voice.js')
V310 = mod('v310-polish.js')
NOTICES = mod('notices.js')
V160 = mod('v160-i18n.js')
LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]')

checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-72s %s' % (name[:72], detail))
    else:
        fails.append(name)
        print('  FAIL %-72s %s' % (name[:72], detail))


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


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
print('\n[① 버전 314 / 1.0.115 · v314 공지 7개 국어 맨 위 · 자산 SHA · esprima · 4.29MB]')
# ======================================================================
check('build.gradle.kts versionCode 315 · versionName "1.0.115"',
      re.search(r'versionCode\s*=\s*315\b', GRADLE_TXT) is not None and 'versionName = "1.0.115"' in GRADLE_TXT)
check('index.html 버전 표기 — 1.0.115 푸터 2곳 + 상수 2곳 + V265_VERSION_CODE = 315 · 1.0.113 잔존 0',
      html.count('June bee Version 1.0.115') == 2 and html.count("'1.0.' + '115'") == 2
      and 'V265_VERSION_CODE = 315' in html and '1.0.113' not in html, str(html.count('1.0.115')))
check('v160-i18n appVersion 7개 국어 1.0.115 · 1.0.113 잔존 0',
      V160.count('June bee Version 1.0.115') == 7 and '1.0.113' not in V160)
check('v314 공지 카드 7개 국어 · v315 아래 · v313 위 (v315 맨 위)',
      NOTICES.count('✨ June bee v314 업데이트') == 7
      and all(("✨ June bee v314 업데이트</b><span class=\"ntx\">" in NOTICES) for _ in [0])
      and NOTICES.find('✨ June bee v315 업데이트') < NOTICES.find('✨ June bee v314 업데이트')
      < NOTICES.find('✨ June bee v313 업데이트'))
cards = re.findall(r'✨ June bee v314 업데이트</b><span class="ntx">([^<]*)</span>', NOTICES)
check('v314 공지 — 비한국어 6개 국어 한글 0건 · 한국어에 자동모드·주머니·핸즈프리·블루투스·방향·즉시',
      len(cards) == 7
      and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)]
      and all(k in cards[0] for k in ['자동모드', '주머니', '핸즈프리', '블루투스', '방향', '즉시', '실시간']),
      str(len(cards)))
size_b = os.path.getsize(HTML_PATH)
check('index.html 4,290,000 B 이하 (상한 유지)', size_b <= 4290000, '%d B (여유 %d B)' % (size_b, 4290000 - size_b))
check('index.html v314 스크립트 훅 — v313-perf 다음 마지막',
      html.find('<script src="modules/v313-perf.js"></script>') >= 0
      and html.find('<script src="modules/v313-perf.js"></script>') < html.find('<script src="modules/v314-voice.js"></script>'))
mods = sorted(f for f in os.listdir(MOD_DIR) if f.endswith('.js'))
missing = [f for f in mods if not os.path.exists(os.path.join(ASSETS, 'modules', f))]
diff = [f for f in mods if f not in missing and sha(os.path.join(MOD_DIR, f)) != sha(os.path.join(ASSETS, 'modules', f))]
check('modules/*.js 전부(%d개) assets 동일 SHA-256' % len(mods), not missing and not diff, str(missing + diff))
check('index.html ↔ assets/index.html 동일 SHA-256',
      sha(HTML_PATH) == sha(os.path.join(ASSETS, 'index.html')))
bad_m = []
for f in mods:
    if f == 'notices.js':
        continue
    try:
        esprima.parseScript(mod(f))
    except Exception as exc:  # noqa: BLE001
        bad_m.append((f, str(exc)[:60]))
check('esprima — notices.js 외 %d개 모듈 문법 통과' % (len(mods) - 1), not bad_m, str(bad_m))
check('v314-voice.js — ES5 문법(=> · const · let 없음)', '=>' not in V314 and 'const ' not in V314 and 'let ' not in V314)

# ======================================================================
print('\n[② Q1 🔊 자동모드 TTS 보호 — 모듈 · index · MainActivity]')
# ======================================================================
check('v314-voice.js 구조 — reading/audioBlocked/잔향간격/deferDialogStart',
      all(k in V314 for k in ['function readingAlive()', 'function audioBlocked()', 'function deferDialogStart(keepText)',
                              'var GAP_MS = 1100', 'var GAP_BT_MS = 1400', 'var READ_MAX_MS = 30000', 'var DEFER_MS = 120']))
check('speakText 래퍼 — 자동모드 읽기 시작 시 reading=true · onDone 에서 읽기 끝 + 잔향 tailUntil 설정',
      'window.speakText = function(text, code, onDone, opts){' in V314
      and 'reading = true; readingAt = nowMs(); tailUntil = 0;' in V314
      and 'reading = false;\n        var gap = (btOn() || earOn()) ? GAP_BT_MS : GAP_MS;\n        tailUntil = nowMs() + gap;' in V314
      and 'if(auto && readingAlive()){\n        if(!replay) return false;' in V314)
check('dialogStart 래퍼 — 읽는 중이거나 잔향 대기·번역 중이면 지연(deferDialogStart 120ms 재확인), 마이크를 열지 않는다',
      'window.dialogStart = function(keepText){\n      if(isAuto() && (audioBlocked() || isTranslating())){\n        deferDialogStart(keepText);' in V314
      and '}, DEFER_MS);' in V314)
check('dialogHandle 래퍼 — 읽는 중 새 문장 확정이 끼어들면 버리고 dialogFinalizing 해제',
      'window.dialogHandle = function(q){\n      if(isAuto() && readingAlive()){' in V314
      and 'window.dialogFinalizing = false;' in V314)
check('stopSpeak 래퍼 — 자동모드 읽는 중이면 force 없이는 끊지 않는다 · force 정지만 허용',
      'window.stopSpeak = function(force){\n        if(isAuto() && readingAlive() && !force) return false;' in V314
      and 'if(force) v314ClearTtsLock();' in V314)
check('v156QuietForListen · v177StopSpeakForListen 래퍼 — 자동모드 읽는 중에는 읽기를 끊고 듣지 않는다',
      'window.v156QuietForListen = function(){\n        if(isAuto() && readingAlive()) return false;' in V314
      and 'window.v177StopSpeakForListen = function(){\n        if(isAuto() && readingAlive()) return false;' in V314)
check('v157MuteSpeech 래퍼 — 자동모드 읽는 중 blur 로는 끊지 않는다(hidden·pagehide 는 강제)',
      "window.v157MuteSpeech = function(why){\n        if(isAuto() && readingAlive() && String(why || '').indexOf('blur') >= 0) return false;" in V314)
check('stopDialog 래퍼 — 자동모드 끄면 읽던 TTS 도 강제 정지(stopSpeak(true)) · 잠금 해제',
      'window.stopDialog = function(){\n        var was = isAuto();\n        v314ClearTtsLock();' in V314
      and "if(was){ try{ if(typeof window.stopSpeak === 'function') window.stopSpeak(true); }catch(e){} }" in V314)
check('flipListen · switchTurnNow 래퍼 — 읽는 중(또는 번역 중) 턴 전환을 막는다',
      'window.flipListen = function(){\n      if(isAuto() && readingAlive()) return false;' in V314
      and 'window.switchTurnNow = function(){\n      if(isAuto() && (readingAlive() || isTranslating())) return false;' in V314)
check('index.html stopSpeak(force) — AND.stopSpeech(!!force) · 강제 정지 자리(⏹ stopAndReset · v157MuteSpeech) stopSpeak(true)',
      'function stopSpeak(force){\n    try{ if(AND && typeof AND.stopSpeech === \'function\') AND.stopSpeech(!!force); }catch(e){}\n    try{ if(window.AndroidBridge && window.AndroidBridge.stopSpeaking) window.AndroidBridge.stopSpeaking(); }catch(e){}' in html
      and "gatherTxt = ''; interimBuf = '';\n    stopSpeak(true);\n    try{ stopRecog(); }catch(e){}" in html
      and "v157SpeakGen = v157SpeakGen + 1;\n    try{ stopSpeak(true); }catch(e){}" in html)
check('Native.stopSpeech(force) → B.stopSpeakingForce()(강제) / B.stopSpeaking()(보호)',
      'Native.stopSpeech = function(force){ try { if(force && B.stopSpeakingForce) B.stopSpeakingForce(); else if(B.stopSpeaking) B.stopSpeaking(); } catch(e){} };' in html)
check('MainActivity — autoTtsActive 필드 · speak/speakStereo 가 autoQuiet 일 때 켜고 endTtsSession/stopSpeakingNow 가 끈다',
      '@Volatile private var autoTtsActive = false' in KT
      and KT.count('autoTtsActive = autoQuiet') >= 2
      and 'private fun endTtsSession() {\n        ttsBusy = false\n        autoTtsActive = false' in KT
      and 'private fun stopSpeakingNow() {\n            speakStopSeq.incrementAndGet()\n            ttsBusy = false\n            autoTtsActive = false' in KT)
check('MainActivity — stopSpeaking(): autoQuiet && ttsBusy && autoTtsActive 면 중간 끊기를 무시 · stopSpeakingForce() 는 바로 끊는다',
      'if (autoQuiet && ttsBusy && autoTtsActive) {\n                Log.i(TAG, "v314 자동모드 TTS 보호 — 재생 중 중간 stopSpeaking 무시")\n                return\n            }\n            stopSpeakingNow()' in kt_fun(KT, 'stopSpeaking')
      and 'fun stopSpeakingForce() {\n            stopSpeakingNow()\n        }' in KT)
check('MainActivity beginListen — ttsBusy 동안 250ms 재시도(최대 40) · 잔향 간격(TTS_MIC_GAP_MS 1500) 뒤에만 마이크를 연다 (v314 주석)',
      'v314 🔊 자동모드 TTS 보호' in kt_fun(KT, 'beginListen')
      and 'const val TTS_MIC_GAP_MS = 1500L' in KT
      and 'if (ttsBusy) {' in kt_fun(KT, 'beginListen') and 'if (tries >= 40) return' in kt_fun(KT, 'beginListen'))

# ======================================================================
print('\n[③ Q2 👖 주머니 모드 격리 — 모듈 · MainActivity · DeepgramSpeech]')
# ======================================================================
check('v314-voice.js — pocketAllowed = earOn() && btOn() · btOn 은 AND.isBluetoothHeadphoneOn() · earOn 은 v221EarOn/jb221.earOn',
      'function pocketAllowed(){ return earOn() && btOn(); }' in V314
      and "if(A && typeof A.isBluetoothHeadphoneOn === 'function') return !!A.isBluetoothHeadphoneOn();" in V314
      and 'if(window.v221EarOn) return true;' in V314)
check('v314BtMicOn — 저장값이 1 이어도 조건(핸즈프리 ON + BT 이어폰)일 때만 true · 전역 v239BtMicOn·jb239.btMicOn 교체',
      'function v314BtMicOn(){\n    var raw = false;\n    try{ raw = origBtMicOn ? !!origBtMicOn() : false; }catch(e){ raw = false; }\n    return raw && pocketAllowed();\n  }' in V314
      and 'window.v239BtMicOn = v314BtMicOn;' in V314
      and 'window.jb239.btMicOn = v314BtMicOn;' in V314)
check('v314SetBtMic — 조건이 아니면 거부(origSetBtMic(false)) + 안내 토스트 · 전역 v239SetBtMic·jb239.setBtMic 교체',
      'if(on && !pocketAllowed()){' in V314
      and 'window.v239SetBtMic = v314SetBtMic;' in V314
      and 'window.jb239.setBtMic = v314SetBtMic;' in V314
      and 'v314Toast(noBt ? v314T(\'noBt\') : v314T(\'noEar\'));' in V314)
check('v314PocketWatch — 저장된 👖 가 무효(핸즈프리 OFF · BT 끊김)면 자동 복귀 · BT 끊김만 안내 토스트 · 900ms 폴링(숨은 화면 skip)',
      'function v314PocketWatch(){\n    if(_inPocketWatch) return false;\n    _inPocketWatch = true;\n    try{\n      var e = earOn(), b = btOn();' in V314
      and 'var notify = !!(pocketPrev.ear && e && !b);' in V314
      and '}, 900);' in V314 and 'v313Hidden(\'v314VoicePoll\')' in V314)
check('안내 문구 7개 국어 — noEar · noBt (한국어 외 6개 국어 한글 0건)',
      all(lg + ': ' in V314 for lg in LANGS)
      and not [lg for lg in LANGS if lg != 'ko' and HANGUL.search(V314.split("noEar: {")[1].split("noBt: {")[0].split(lg + ": '")[1].split("'")[0])]
      and not [lg for lg in LANGS if lg != 'ko' and HANGUL.search(V314.split("noBt: {")[1].split(lg + ": '")[1].split("'")[0])])
check('MainActivity — btHeadphonesConnected(): 블루투스 꺼짐·미연결이면 false (A2DP/SCO/BLE 출력·통신장치) · isBluetoothHeadphoneOn 이 그대로 사용',
      'private fun btHeadphonesConnected(): Boolean {' in KT
      and 'fun isBluetoothHeadphoneOn(): Boolean {\n            return btHeadphonesConnected()\n        }' in KT
      and 'AudioDeviceInfo.TYPE_BLUETOOTH_A2DP' in kt_fun(KT, 'btHeadphonesConnected'))
check('MainActivity setEarphoneBtMic(on) — earphoneMode OFF 또는 BT 미연결이면 거부(false) · 기존 앵커(earphoneBtMicTest = on · setEarphoneBtMicTest(on)) 유지',
      'if (on && (!earphoneMode || !btHeadphonesConnected())) {' in kt_fun(KT, 'setEarphoneBtMic')
      and 'earphoneBtMicTest = on' in KT and 'deepgramSpeech?.setEarphoneBtMicTest(on)' in KT)
check('MainActivity setEarphoneMode — 끄면 earphoneBtMicTest=false · 켤 때 BT 없으면 주머니 토글도 false',
      'if (!on) earphoneBtMicTest = false\n                if (on && !btHeadphonesConnected()) {\n                    earphoneBtMicTest = false' in kt_fun(KT, 'setEarphoneMode'))
acq = kt_fun(KT, 'acquireBluetoothMic')
check('MainActivity acquireBluetoothMic — 토글 가지(earphoneMode && earphoneBtMicTest) 안에서 BT 미연결이면 SCO 포기(false) · 기존 앵커 유지',
      'if (earphoneMode && earphoneBtMicTest) {' in acq
      and 'if (!btHeadphonesConnected()) {\n                earphoneBtMicTest = false\n                WhisperSpeech.bluetoothMic = false' in acq
      and acq.find('if (earphoneMode && earphoneBtMicTest) {') < acq.find('if (!btHeadphonesConnected())') < acq.find('am.setCommunicationDevice(dev)'))
ub = kt_fun(DG_KT, 'useBluetoothInput')
check('DeepgramSpeech useBluetoothInput — 핸즈프리 모드(earphoneMode)일 때만 SCO · 자동·수동·켜놓기는 폰 마이크',
      'if (!(s.earphone && earBtMicTestOn)) return false' in ub
      and 'if (!earphoneMode) return false' in ub
      and 'fun setEarphoneBtMic(on: Boolean)' in DG_KT)

# ======================================================================
print('\n[④ Q3 ⇄ 자동모드 방향 라벨 통일]')
# ======================================================================
check('v314-voice.js — dirNow() · v314AutoDirPaint() · v314ClearStaleTurn() · window.v314AutoDirPaint 노출',
      'function dirNow(){' in V314 and 'function v314AutoDirPaint(){' in V314
      and 'function v314ClearStaleTurn(){' in V314
      and 'window.v314AutoDirPaint = v314AutoDirPaint;' in V314)
check('v314AutoDirPaint — srcLabel/tgtLabel/detectTag/outLang 을 현재 듣는 차례(from → to)로 맞춘다 (번역 중… 은 보존)',
      "if(s && String(s.textContent || '') !== d.fromName) s.textContent = d.fromName;" in V314
      and "if(t && String(t.textContent || '') !== d.toName) t.textContent = d.toName;" in V314
      and "if(tag && !isTranslating() && String(tag.textContent || '') !== want && String(tag.textContent || '').indexOf(' · ') < 0) tag.textContent = want;" in V314
      and "if(ol && String(ol.textContent || '') !== d.toName) ol.textContent = d.toName;" in V314)
check('wrapFlipListen — 턴이 넘어가면 v314ClearStaleTurn() (입력·결과 비우고 새 방향으로 다시 칠하기) · 읽는 중에는 막힘',
      'if(isAuto() && readingAlive()) return false;       // 읽는 중 턴 전환 금지' in V314
      and 'if(isAuto()) v314ClearStaleTurn();' in V314
      and "try{ if(typeof window.showEmpty === 'function') window.showEmpty((typeof window.uiT === 'function') ? window.uiT('outEmpty') : '번역이 여기에 나와요'); }catch(e1){}" in V314)
check('dialogLabel 래퍼 — 자동모드면 칠한 뒤 v314AutoDirPaint 재확인',
      'window.dialogLabel = function(){\n      var r = od.apply(this, arguments);\n      if(isAuto()) v314AutoDirPaint();\n      return r;\n    };' in V314)
check('v310-polish.js v310DirectionTick — 자동모드에서는 글씨 체계 보정 대신 v314AutoDirPaint 에 맡긴다',
      "if(typeof window.dialogOn !== 'undefined' && window.dialogOn && typeof window.v314AutoDirPaint === 'function'){\n        return !!window.v314AutoDirPaint();\n      }" in V310)
check('기존 앵커 유지 — dialogLabel 은 listenLang→dialogOther · updateMicLangHint 는 listenLang · dialogHandle detectTag from→to',
      'var toCode = dialogOther(listenLang);\n    var from = langLabel(listenLang);' in html
      and "var code = (typeof dialogOn !== 'undefined' && dialogOn) ? listenLang : ((sl === 'auto') ? 'ko' : sl);" in html
      and "detectTag.textContent = langInfo(from).name + ' → ' + langInfo(to).name;" in html)

# ======================================================================
print('\n[⑤ Q4 ⚡ 자동모드 딥그램 0초 즉시 연결 · 실시간 중간 글자]')
# ======================================================================
sd = KT[KT.find('private fun startDeepgram(gen: Int, langTag: String)'):KT.find('private fun listenWithRecognizer(')]
check('MainActivity manualTurn — v314: !autoQuiet 제거(자동 대화도 즉시 연결) · 켜놓기·AI 튜터·핸즈프리는 지연 연결 유지',
      'val manualTurn = !earphoneMode && !keepListenActive && !tutorListenActive' in sd
      and '!autoQuiet' not in sd.split('ds.start(key, langTag')[0].split('val manualTurn')[1].split('\n')[0])
check('ds.start(... manualTurn) 호출부 유지 — DeepgramSpeech s.manual 즉시 연결 경로(세션 시작 직후 openStreamsNow)',
      '}, silenceMs, DeepgramSpeech.DEFAULT_MAX_MS, manualTurn)' in KT
      and 'val manual: Boolean = false' in DG_KT
      and 'if (s.manual) {\n            streamsOpened = true\n            connectStarted = System.currentTimeMillis()\n            connectHoldUntilMs = CONNECT_FULL_PCM_MS\n            val created = openStreamsNow()' in DG_KT)
check('DeepgramSpeech 주석 — v314 자동 대화도 manual=true 로 0초 즉시 연결', 'v314 ⚡ 자동 대화(autoQuiet)도 manual=true' in DG_KT)
check('실시간 중간 글자 — Deepgram onPartial(!is_final) → srPartial → NSR onresult → 자동 대화 input.value = dialogSpokenText()',
      's.callback.onPartial(p)' in DG_KT
      and "on('srPartial', function(d){ var s = live(); if(s && s.onresult) s.onresult(result(false, d.text)); });" in html
      and 'input.value = dialogSpokenText();' in html
      and "interimBuf = interim.trim();" in html)
check('interim 중복 제거는 텍스트가 바뀔 때만 · busy 중에는 v250PartialFeed 가 별도로 막지 않음 (기존 유지)',
      'if (bestText.isNotBlank() && bestText != s.lastPartial) {' in DG_KT
      and 'try{ if(interim.trim() && !finalTxt.trim()) v250PartialFeed(input.value, listenLang, dialogOther(listenLang)); }' in html)

# ======================================================================
print('\n[⑥ quickjs 실동작 — Q1 잠금·재향 재개 · Q2 격리/복귀/거부 · Q3 라벨 통일/턴 비움]')
# ======================================================================
HARNESS = r'''
var window = this;
var __clock = 1000000;
Date.now = function(){ return __clock; };
var __timers = []; var __tid = 0;
function setTimeout(fn, ms){ __tid++; __timers.push({id:__tid, at:__clock + (ms || 0), fn:fn, dead:false}); return __tid; }
function clearTimeout(id){ for(var i=0;i<__timers.length;i++){ if(__timers[i].id === id) __timers[i].dead = true; } }
function __tick(ms){
  var end = __clock + ms;
  for(var g=0; g<200; g++){
    var best = null;
    for(var i=0;i<__timers.length;i++){ var t = __timers[i]; if(!t.dead && t.at <= end && (!best || t.at < best.at)) best = t; }
    if(!best) break;
    __clock = best.at; best.dead = true;
    try{ best.fn(); }catch(e){}
  }
  __clock = end;
}
var setInterval = function(){ return 0; };
var localStorage = { _s:{}, getItem:function(k){ return this._s[k] === undefined ? null : this._s[k]; }, setItem:function(k,v){ this._s[k] = String(v); }, removeItem:function(k){ delete this._s[k]; } };
var __els = {};
function __mkEl(id){ return { id:id, textContent:'', value:'', placeholder:'', hidden:false, className:'',
  classList:{ add:function(){}, remove:function(){}, toggle:function(){}, contains:function(){ return false; } },
  setAttribute:function(){}, getAttribute:function(){ return ''; }, addEventListener:function(){}, focus:function(){} }; }
function __el(id){ if(!__els[id]) __els[id] = __mkEl(id); return __els[id]; }
var document = { hidden:false, readyState:'complete', addEventListener:function(){}, getElementById:function(id){ return __el(id); } };
var __toasts = []; var __paint = 0; var __setCalls = []; var __speakCalls = 0; var __startCalls = 0; var __handleCalls = 0;
var __flipCalls = 0; var __switchCalls = 0; var __stopSpeakCalls = []; var __quietCalls = 0; var __stopForListenCalls = 0;
var __muteCalls = []; var __stopDialogCalls = 0; var __dlCalls = 0; var __hintCalls = 0; var __lastDone = null; var __bt = false;
window.uiLang = 'ko';
window.listenLang = 'en';
window.dialogOn = false;
window.v221EarOn = false;
window.AND = { isBluetoothHeadphoneOn: function(){ return __bt; } };
window.dialogOther = function(l){ return l === 'en' ? 'ko' : 'en'; };
window.langLabel = function(c){ return c === 'en' ? '영어' : '한국어'; };
window.uiT = function(k){ return k === 'outEmpty' ? '번역이 여기에 나와요' : k; };
window.v215Toast = function(m){ __toasts.push(m); };
window.autoGrow = function(){};
window.showEmpty = function(m){ __el('out').textContent = m; };
window.updateMicLangHint = function(){ __hintCalls++; };
window.v256PaintMicMode = function(){ __paint++; };
window.v297PaintEarMode = function(){ __paint++; };
window.v239BtMicOn = function(){ return localStorage.getItem('jb239_ear_btmic_v1') === '1'; };
window.v239SetBtMic = function(on){ localStorage.setItem('jb239_ear_btmic_v1', on ? '1' : '0'); __setCalls.push(!!on); return !!on; };
window.jb239 = { btMicOn: window.v239BtMicOn, setBtMic: window.v239SetBtMic };
window.v256MicMode = function(){ return window.v239BtMicOn() ? 'pocket' : 'phone'; };
window.dialogLabel = function(){ __dlCalls++; };
window.speakText = function(text, code, onDone, opts){ __speakCalls++; window.__lastDone = onDone; return true; };
window.dialogStart = function(keep){ __startCalls++; return true; };
window.dialogHandle = function(q){ __handleCalls++; return true; };
window.flipListen = function(){ __flipCalls++; window.listenLang = (window.listenLang === 'en') ? 'ko' : 'en'; return true; };
window.switchTurnNow = function(){ __switchCalls++; return true; };
window.stopSpeak = function(force){ __stopSpeakCalls.push(!!force); return true; };
window.v156QuietForListen = function(){ __quietCalls++; return true; };
window.v177StopSpeakForListen = function(){ __stopForListenCalls++; return true; };
window.v157MuteSpeech = function(why){ __muteCalls.push(String(why)); return true; };
window.stopDialog = function(){ window.dialogOn = false; __stopDialogCalls++; return true; };
window.v307 = { T: function(){ return null; } };
window.v313Hidden = function(){ return false; };
'''
ctx = quickjs.Context()
ctx.eval(HARNESS)
ctx.eval(V314)


def J(code):
    return ctx.eval('JSON.stringify((function(){ ' + code + ' })())')


def JS(code):
    return ctx.eval(code)


# ---- Q2 주머니 격리 ----
check('q: 시작 — 핸즈프리 OFF·BT 없음 → v239BtMicOn false · v256MicMode phone',
      J("return [window.v239BtMicOn(), window.v256MicMode()];") == '[false,"phone"]')
JS("localStorage.setItem('jb239_ear_btmic_v1','1');")
check('q: 저장값 1 이 남아 있어도 핸즈프리 OFF+BT 없음이면 v239BtMicOn false · micMode phone (스크린샷 👖 오간섭 차단)',
      JS("window.v239BtMicOn()") is False and JS("window.v256MicMode()") == 'phone' and JS("window.v314.pocketAllowed()") is False)
JS("__toasts.length = 0; window.v239SetBtMic(true); __tick(200);")
check('q: 핸즈프리 OFF 인데 👖 켜기 → 거부(false) · 저장 0 · 「핸즈프리 모드를 켜고」 안내 토스트',
      JS("window.__rejR = window.v239SetBtMic(true); __tick(200); window.__rejR") is False
      and JS("localStorage.getItem('jb239_ear_btmic_v1')") == '0'
      and '핸즈프리' in JS("__toasts.join('|')"))
JS("window.v221EarOn = true; __bt = false; __toasts.length = 0;")
check('q: 핸즈프리 ON + BT 미연결 → 👖 거부(false) · 저장 0 · 「블루투스 이어폰이 연결돼 있지 않아」 토스트',
      JS("window.__rejR2 = window.v239SetBtMic(true); __tick(200); window.__rejR2") is False
      and JS("localStorage.getItem('jb239_ear_btmic_v1')") == '0'
      and '블루투스' in JS("__toasts.join('|')"))
JS("__bt = true; __toasts.length = 0;")
check('q: 핸즈프리 ON + BT 연결 → 👖 허용(true) · 저장 1 · v239BtMicOn true · micMode pocket',
      JS("window.v239SetBtMic(true)") is True and JS("localStorage.getItem('jb239_ear_btmic_v1')") == '1'
      and JS("window.v239BtMicOn()") is True and JS("window.v256MicMode()") == 'pocket')
JS("window.v314.pocketWatch(); __bt = false; __toasts.length = 0; __paint = 0; window.v314.pocketWatch(); __tick(50);")
check('q: 핸즈프리 유지 중 BT 연결이 끊기면 자동 📱 복귀 — 저장 0 · v239BtMicOn false · 안내 토스트 · 다시 칠하기',
      JS("localStorage.getItem('jb239_ear_btmic_v1')") == '0' and JS("window.v239BtMicOn()") is False
      and '블루투스' in JS("__toasts.join('|')") and JS("__paint") >= 1)
JS("__bt = true; window.v221EarOn = true; window.v239SetBtMic(true); window.v314.pocketWatch(); __toasts.length = 0; window.v221EarOn = false; window.v314.pocketWatch();")
check('q: 핸즈프리 모드를 끄면 저장된 👖 자동 해제(저장 0 · micMode phone) · 조용히 복귀(토스트 없음)',
      JS("localStorage.getItem('jb239_ear_btmic_v1')") == '0' and JS("window.v256MicMode()") == 'phone'
      and JS("__toasts.length") == 0)

# ---- Q1 TTS 보호 ----
JS("__bt = false; window.v221EarOn = false; window.dialogOn = true; window.listenLang = 'en'; __el('detectTag').textContent = '번역 중…'; __startCalls = 0; __tick(50);")
JS("window.dialogStart(false); __tick(300);")
check('q: 번역 중(「번역 중…」)에는 dialogStart 를 불러도 마이크를 열지 않는다 (지연 재확인)', JS("__startCalls") == 0)
JS("__el('detectTag').textContent = '한국어 → 영어';")
JS("window.speakText('For some reason.', 'en', function(){ window.__onDoneRan = (window.__onDoneRan || 0) + 1; }, null);")
check('q: 자동모드에서 speakText 시작 → reading true · audioBlocked true · 원래 speakText 1회 호출',
      JS("window.v314.reading()") is True and JS("window.v314.audioBlocked()") is True and JS("__speakCalls") == 1)
check('q: 읽는 동안 — dialogStart 지연 / flipListen·switchTurnNow·dialogHandle 차단 / 새 speakText 무시(재생 끊김 방지)',
      (JS("__startCalls = 0; window.dialogStart(false); __tick(300); var a = __startCalls; a") == 0)
      and JS("window.flipListen()") is False and JS("__flipCalls") == 0
      and JS("window.switchTurnNow()") is False and JS("__switchCalls") == 0
      and JS("window.dialogHandle('안녕')") is False and JS("__handleCalls") == 0
      and JS("window.dialogFinalizing") is False
      and JS("window.speakText('다른 말', 'ko', function(){}, null)") is False and JS("__speakCalls") == 1)
check('q: 읽는 동안 — 중간 stopSpeak()·v156QuietForListen·v177StopSpeakForListen·blur 끊기 모두 차단',
      JS("window.stopSpeak()") is False and JS("window.v156QuietForListen()") is False
      and JS("window.v177StopSpeakForListen()") is False and JS("window.v157MuteSpeech('blur')") is False
      and JS("__stopSpeakCalls.length") == 0 and JS("__quietCalls") == 0 and JS("__stopForListenCalls") == 0 and JS("__muteCalls.length") == 0)
JS("window.__lastDone();")
check('q: 읽기 끝(onDone=ttsDone) → reading false · 잔향 tailUntil 설정 · 호출자 onDone 1회 실행',
      JS("window.v314.reading()") is False and JS("window.v314.audioBlocked()") is True and JS("window.__onDoneRan") == 1)
JS("__startCalls = 0; window.dialogStart(false); __tick(500);")
check('q: 읽기 끝 뒤 잔향 간격(1100ms) 안에는 dialogStart 가 마이크를 열지 않는다', JS("__startCalls") == 0)
JS("__tick(800);")
check('q: 잔향 간격이 지나면 dialogStart 가 드디어 마이크를 연다 (ttsDone + 잔향 뒤 재개)', JS("__startCalls") >= 1)
JS("window.speakText('hello', 'en', function(){}, null); window.stopSpeak(true);")
check('q: 사용자 ⏹ 강제 정지 stopSpeak(true) 는 읽는 중에도 통과하고 잠금을 푼다',
      JS("__stopSpeakCalls[__stopSpeakCalls.length-1]") is True and JS("window.v314.reading()") is False
      and JS("window.v314.audioBlocked()") is False)
JS("__stopSpeakCalls.length = 0; window.speakText('hello', 'en', function(){}, null); window.stopDialog();")
check('q: 자동모드 끄기(stopDialog) → 읽던 TTS 강제 정지(stopSpeak(true)) · 잠금 해제',
      JS("__stopDialogCalls") == 1 and JS("__stopSpeakCalls.length") >= 1 and JS("__stopSpeakCalls[0]") is True
      and JS("window.dialogOn") is False and JS("window.v314.reading()") is False)
check('q: blur 는 자동모드 읽는 중 차단되지만 hidden 이탈은 원래 v157MuteSpeech 로 통과',
      JS("window.dialogOn = true; window.speakText('x','en',function(){},null); var a = window.v157MuteSpeech('blur'); var b = window.v157MuteSpeech('hidden'); window.stopSpeak(true); JSON.stringify([a,b,__muteCalls]);") == '[false,true,["hidden"]]')

# ---- Q3 방향 라벨 ----
JS("window.dialogOn = true; window.listenLang = 'en'; __el('input').value = '웬일로 의견이 하나 된.'; __el('out').textContent = 'For some reason, there was one opinion.'; __el('detectTag').textContent = '한국어 → 영어'; __el('outLang').textContent = '영어'; __el('srcLabel').textContent = '한국어'; __el('tgtLabel').textContent = '영어';")
JS("window.v314.dirPaint();")
check('q: 자동모드 방향 통일 — 위 라벨·본문 방향·결과 카드 라벨이 현재 듣는 차례(영어 → 한국어)로 모두 맞춰진다',
      JS("JSON.stringify([__el('srcLabel').textContent, __el('tgtLabel').textContent, __el('detectTag').textContent, __el('outLang').textContent])") == '["영어","한국어","영어 → 한국어","한국어"]')
JS("__el('detectTag').textContent = '번역 중…'; __el('tgtLabel').textContent = 'X'; window.v314.dirPaint();")
check('q: 번역 중… 일 때는 본문 방향 문구를 덮지 않고, 다른 라벨만 보정',
      JS("__el('detectTag').textContent") == '번역 중…' and JS("__el('tgtLabel').textContent") == '한국어')
JS("__el('detectTag').textContent = '한국어 → 영어'; __el('input').value = '웬일로 의견이 하나 된.'; __el('out').textContent = 'For some reason.'; __el('outLang').textContent = '영어'; window.flipListen();")
check('q: 턴이 넘어가면(flipListen) 지난 턴 입력·결과를 비우고 새 방향(한국어 → 영어)으로 다시 칠한다',
      JS("JSON.stringify([__el('input').value, __el('out').textContent, __el('detectTag').textContent, __el('outLang').textContent, __el('srcLabel').textContent, __el('tgtLabel').textContent])")
      == '["","번역이 여기에 나와요","한국어 → 영어","영어","한국어","영어"]')

# ======================================================================
print('\n[⑦ 회귀 앵커 — 기존 기능 유지]')
# ======================================================================
check('기존 앵커 — v313 padNeeded · v313Hidden/v313Debounce/v313Idle · v310 방향 보정 함수 · v307 알약',
      'val padNeeded = earphoneMode || hasBluetoothAudioOutput()' in KT
      and 'window.v313Hidden = v313Hidden' in mod('v313-perf.js')
      and 'function v310FixDirection(' in V310 and 'function v307CompactPill()' in mod('v307-polish.js'))
check('기존 앵커 — 자동모드 에코 필터(v156/v177/v180) · v177DialogGate · v177WakeAuto 유지',
      'function v180IsTtsEcho(q, now){' in html and 'function v177DialogGate(keepText){' in html
      and 'function v177WakeAuto(){' in html and 'function v156IsSpeakerEcho' in html or 'function v156IsSpeakerEcho(' in html)
check('기존 앵커 — 이어폰 모드·SCO 고정값(-26dB·700ms) · 자동 감도 문턱 · Deepgram 지연 연결 분기 유지',
      'SCO_FIXED_FLOOR_DB = -26.0' in DG_KT and 'SCO_FIXED_ENDPOINT_MS = 700' in DG_KT
      and 'NORMAL_FLOOR_DB = -38.0' in DG_KT and 'if (!streamsOpened) {' in DG_KT and 'LAZY_PREROLL_FRAMES = 20' in DG_KT)
check('기존 앵커 — v229/v221 이어폰 버튼·v304 알약·v239 주머니 함수 이름들 그대로',
      all(k in html for k in ['id="v221EarBtn"', 'id="v304EarModeBtn"', 'function v239BtMicOn(){', 'function v256MicMode(){',
                              'function v239SetBtMic(on){', 'function v256SetMicMode(mode){', 'function v297SetEarMode(mode){']))

print('\n' + '=' * 70)
if fails:
    print('FAILED %d / %d:' % (len(fails), checks[0]))
    for f in fails:
        print('  -', f)
    print('FAILED: ' + ', '.join(fails))
    sys.exit(1)
print('v314 %d개 검사 전부 통과 ✅' % checks[0])
print('ALL_PASS')
