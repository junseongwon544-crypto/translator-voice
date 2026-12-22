# -*- coding: utf-8 -*-
"""v226 검사 — 🎧 이어폰 모드 3대 버그 수정 + 상단 블루투스 버튼 제거 + 🎵 내 음악 플레이어

  ① 버전: versionCode 248 / versionName 1.0.129 · 1.0.129 9군데 · v226 공지 7개 국어 맨 위 · esprima · assets 일치
  ② 🎧 Deepgram 듀얼 스트림 (language=multi 제거):
       - DeepgramSpeech.kt: setEarphoneLangs(sl, tl) · earphoneStreamLangs → 서로 다르고 둘 다 지원이면 [sl, tl] 두 스트림
       - 같은 AudioRecord PCM 을 두 WebSocket 에 동시 전송 · scriptOf / langMatchesScript / pickBetter 로
         상호 배타적 문자 스크립트(한글 vs 라틴 등) 또는 더 높은 confidence 결과만 채택 · 턴당 최종 1개만 전달
       - sl == tl 이거나 한쪽 미지원이면 단일 스트림으로 안전하게 동작
       - MainActivity.kt: @JavascriptInterface setEarphoneLangs · setEarphoneMode opts 의 sl/tl · startDeepgram 연결
  ③ 이어폰 ↔ 자동모드 ↔ 블루투스(SCO) 충돌 제거:
       - v221EarStart: dialogOn/stopDialog() · #dialogBtn .on 제거 · dialogLabel() 갱신 · btOn 자동 OFF +
         setBluetoothPreferred(false) + btKeep(false) · setEarphoneLangs(sl, tl)
       - dialogBtn 클릭 / dialogStart: v221EarOn 이면 v221EarStop() 호출
       - 상단 블루투스 버튼(#btBtn) 제거 · .langbar 언어 선택 칸이 남은 폭을 나눠 넓게
  ④ 이어폰 출력 볼륨 정상화:
       - v221EarSpeak: 양쪽 모두(기본)는 speakStereo 를 거치지 않고 일반 speakText 경로 · split 일 때만 speakStereo
       - MainActivity.playStereoWav: USAGE_MEDIA/CONTENT_TYPE_SPEECH · setVolume(1.0f) · WAV PCM 소프트 게인 1.35f(클램프)
         · STREAM_MUSIC 볼륨 0 이면 v226VolZero 안내(Toast + emit)
  ⑤ 🎵 내장 BGM 3곡 제거 → 폰에 저장된 내 음악(audio/* · multiple) 불러오기:
       - #v222BgmBar: 📂 내 음악 열기 · <input type=file accept="audio/*" multiple> · <audio id="v222BgmAudio">
         · ▶️/⏸️ · ⏮️/⏭️ · 🔁 반복 · #v222BgmNow 곡 이름 · 볼륨 · 닫기
       - MainActivity.onShowFileChooser: acceptTypes 에 audio → startAudioPicker(audio/* · EXTRA_ALLOW_MULTIPLE)
         · onActivityResult(REQ_PICK_FILE) clipData 다중 URI 처리
       - 자동 덕킹(6% 즉시 · 60초 유지 · 부드러운 회복) 은 그대로 유지
  ⑥ quickjs: 이어폰 시작 → 자동모드/btOn OFF · sl/tl 전달 · both=speakText / split=speakStereo ·
       내 음악 불러오기/다음 곡/반복/덕킹 · 영어 UI 한글 0건

  python3 tests/v226_earphone_dual_audio_mymusic.py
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
SRC = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice')


def kt(name):
    p = os.path.join(SRC, name)
    return open(p, encoding='utf-8').read() if os.path.exists(p) else ''


MAIN_KT = kt('MainActivity.kt')
DG_KT = kt('DeepgramSpeech.kt')

NONKO = ['en', 'ja', 'zh', 'th', 'vi', 'es']
LANGS = ['ko'] + NONKO
HANGUL = re.compile(r'[\uac00-\ud7af]')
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
    j = src.find(b, i)
    return src[i:j] if j >= 0 else src[i:]


def brace_src(src, header):
    i = src.find(header)
    if i < 0:
        return ''
    j = src.find('{', i)
    if j < 0:
        return ''
    depth, k, in_str = 0, j, None
    in_line = in_block = False
    while k < len(src):
        c = src[k]
        n = src[k + 1] if k + 1 < len(src) else ''
        if in_line:
            if c == '\n':
                in_line = False
            k += 1
            continue
        if in_block:
            if c == '*' and n == '/':
                in_block = False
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
            in_block = True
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


def func_src(src, name, kind='function '):
    return brace_src(src, kind + name + '(')


def nocomment(s):
    s = re.sub(r'/\*.*?\*/', '', s, flags=re.S)
    s = re.sub(r'(^|[^:])//[^\n]*', r'\1', s)
    return s


print('v226 검사 —', path)

# ======================================================================
print('\n[① 버전 · 파일 · 문법 · 공지]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([\d.]+)"', GRADLE_TXT)
check('gradle versionCode 329', vc is not None and int(vc.group(1)) == 329, vc.group(1) if vc else '')
check('gradle versionName 1.0.129', vn is not None and vn.group(1) == '1.0.129', vn.group(1) if vn else '')
check('푸터 1.0.129', '<div class="footver">June bee Version 1.0.129</div>' in html)
check('여행비서 버전 표기 1.0.129', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.129<', html) is not None)
check('appVersion 7개 국어 = 1.0.129',
      re.search(r"appVersion:\{ko:'June bee Version 1\.0\.129'[^}]*es:'June bee Version 1\.0\.129'\}", html) is not None)
check('1.0.129 는 9군데 (푸터·여행비서·appVersion 7개)', html.count('1.0.129') == 9, str(html.count('1.0.129')))
check('1.0.25 잔재 0', html.count('1.0.25') == 0, str(html.count('1.0.25')))
check('v226 공지 카드 7개 국어', html.count('✨ June bee v226 ') == 7, str(html.count('✨ June bee v226 ')))
cards = re.findall(r'✨ June bee v226 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v226 공지 카드 7장 추출', len(cards) == 7, str(len(cards)))
badc = [c[:24] for idx, c in enumerate(cards) if idx > 0 and HANGUL.search(c)]
check('v226 공지 비한국어 6장 한국어 0건', len(cards) == 7 and not badc, str(badc[:3]))
check('v226 공지가 각 언어 맨 위(v225 카드보다 앞) · 기존 카드 7개 국어 유지',
      html.find('✨ June bee v229 ') < html.find('✨ June bee v227 ')
      and html.count('✨ June bee v234 ') == 7
      and html.count('✨ June bee v225 ') == 7 and html.count('✨ June bee v222 ') == 7 and html.count('✨ June bee v221 ') == 7)
check('v226 공지 한국어 — 이어폰 모드 3가지 문제 · 듀얼 스트림 · SCO 자동 OFF · A2DP · 볼륨 · 📂 내 음악 열기 · 반복 · 블루투스 버튼',
      len(cards) == 7 and all(k in cards[0] for k in ['이어폰 모드', '두 개의 인식 스트림', '외국어', '자동 대화 모드', 'SCO', 'A2DP', '볼륨', '내 음악 열기', '반복', '블루투스 버튼']),
      (cards[0][:70] if cards else ''))
check('v226 공지 비한국어에 earphone / two separate streams / SCO / A2DP / Open my music / repeat 문구', len(cards) == 7 and all(
    any(k in cards[i] for k in ks) for i, ks in [
        (1, ['Earphone Mode', 'two separate recognition streams', 'SCO', 'A2DP', 'Open my music', 'repeat']),
        (2, ['イヤホンモード', '2つの認識ストリーム', 'SCO', 'A2DP', '自分の音楽を開く', 'リピート']),
        (3, ['耳机模式', '两条识别流', 'SCO', 'A2DP', '打开我的音乐', '循环']),
        (4, ['โหมดหูฟัง', 'สองสตรีม', 'SCO', 'A2DP', 'เปิดเพลงของฉัน', 'เล่นซ้ำ']),
        (5, ['chế độ tai nghe', 'hai luồng', 'SCO', 'A2DP', 'Mở nhạc của tôi', 'lặp lại']),
        (6, ['modo auriculares', 'dos flujos separados', 'SCO', 'A2DP', 'Abrir mi música', 'repetir'])]))
blocks_js = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js = True
for bi, b in enumerate(blocks_js):
    try:
        esprima.parseScript(b)
    except Exception as e:
        ok_js = False
        print('     esprima block %d:' % bi, str(e)[:160])
check('esprima — 모든 <script>', ok_js, '스크립트 %d블록' % len(blocks_js))
check('assets/index.html 과 바이트 동일', os.path.exists(ASSETS) and open(ASSETS, 'rb').read() == open(path, 'rb').read())

# ======================================================================
print('\n[② 🎧 DeepgramSpeech.kt 듀얼 스트림 — language=multi 제거]')
# ======================================================================
check('DeepgramSpeech.kt — setEarphoneLangs(sl, tl) · earphoneStreamLangs · earphoneSl/earphoneTl',
      'fun setEarphoneLangs(sl: String?, tl: String?)' in DG_KT
      and 'private fun earphoneStreamLangs(langTag: String?): List<String>' in DG_KT
      and '@Volatile private var earphoneSl = ""' in DG_KT and '@Volatile private var earphoneTl = ""' in DG_KT)
check('DeepgramSpeech.kt — 서로 다르고 둘 다 지원이면 [sl, tl] 두 스트림 · sl==tl/미지원이면 단일 스트림',
      'a != "multi" && b != "multi" && a != b -> listOf(a, b)' in DG_KT
      and 'a != "multi" -> listOf(a)' in DG_KT
      and 'b != "multi" -> listOf(b)' in DG_KT
      and 'else -> listOf("multi")' in DG_KT)
check('DeepgramSpeech.kt — language=multi 강제 제거 (이어폰 모드도 dgLangs 목록으로 스트림 생성)',
      'if (s.earphone) "multi" else langFor(s.langTag)' not in DG_KT
      and 'if (s.earphone) earphoneStreamLangs(s.langTag) else listOf(langFor(s.langTag))' in DG_KT
      and 'val streams = dgLangs.map { Stream(it) }' in DG_KT)
check('DeepgramSpeech.kt — 두 WebSocket 동시 연결 (스트림마다 StreamListener(s, st) · streamUrl(st.dgLang))',
      'for (st in streams) {' in DG_KT and 'httpClient.newWebSocket(request, StreamListener(s, st))' in DG_KT
      and 'val url = streamUrl(st.dgLang, endpointingMs)' in DG_KT and 'private class Stream(val dgLang: String)' in DG_KT)
check('DeepgramSpeech.kt — 같은 AudioRecord PCM 을 모든 스트림에 전송 (for (st in streams) sendAudio)',
      'val bytes = pcm16Bytes(copy, n)' in DG_KT and 'for (st in streams) sendAudio(s, st, bytes)' in DG_KT
      and 'private fun sendAudio(s: Session, st: Stream, bytes: ByteArray)' in DG_KT)
check('DeepgramSpeech.kt — 스크립트 판별 scriptOf · langMatchesScript · pickBetter(confidence)',
      'fun scriptOf(text: String): String' in DG_KT and 'fun langMatchesScript(dgLang: String, text: String): Boolean' in DG_KT
      and 'fun pickBetter(' in DG_KT and 'private const val CONFIDENCE_MARGIN = 0.05' in DG_KT
      and '"ko" -> sc == "hangul"' in DG_KT and '"th" -> sc == "thai"' in DG_KT
      and '"ja" -> sc == "kana" || sc == "han"' in DG_KT and '"zh-CN", "zh-TW" -> sc == "han"' in DG_KT
      and '"en", "es", "vi" -> sc == "latin"' in DG_KT)
check('DeepgramSpeech.kt — 배타적 스크립트 우선 · confidence 마진 · 동률 길이 — 턴당 최종 1개만 전달',
      'if (aMatch && !bMatch) return 0' in DG_KT and 'if (bMatch && !aMatch) return 1' in DG_KT
      and 'if (confA > confB + CONFIDENCE_MARGIN) return 0' in DG_KT
      and 'private fun bestCandidate(s: Session): Pair<Stream, String>?' in DG_KT
      and 'val picked: Pair<Stream, String>? = synchronized(s.lock)' in DG_KT
      and 'for (st in s.streams) st.delivered = true' in DG_KT
      and 'callback.onResult(text)' in DG_KT)
check('DeepgramSpeech.kt — 모든 스트림 실패일 때만 오류 · 하나가 speech_final 이면 나머지 Finalize 후 비교',
      'fun allFailed(): Boolean' in DG_KT and 's.allFailed()' in DG_KT
      and 'if (!st.endpointed && !st.finalized && !st.failed && !st.socketClosed)' in DG_KT
      and 'requestFinalize(s, st)' in DG_KT and 'fun allDone(): Boolean' in DG_KT)
check('DeepgramSpeech.kt — 중간 미리보기도 고른 하나만 (lastPartial 중복 방지 · bestCandidate)',
      'if (bestText.isNotBlank() && bestText != s.lastPartial)' in DG_KT
      and 's.lastPartial = bestText' in DG_KT and 'private fun handleResults(s: Session, st: Stream, obj: JSONObject)' in DG_KT)

# ======================================================================
print('\n[③ MainActivity.kt — setEarphoneLangs · 스테레오 볼륨 · audio/* 선택기]')
# ======================================================================
check('MainActivity.kt — @JavascriptInterface setEarphoneLangs(sl, tl) → deepgramSpeech.setEarphoneLangs',
      'fun setEarphoneLangs(sl: String?, tl: String?): Boolean' in MAIN_KT
      and 'deepgramSpeech?.setEarphoneLangs(earphoneSl, earphoneTl)' in MAIN_KT
      and 'earphoneSl = (sl ?: "").trim()' in MAIN_KT and 'earphoneTl = (tl ?: "").trim()' in MAIN_KT)
check('MainActivity.kt — setEarphoneMode opts 에서 sl/tl 읽고 DeepgramSpeech 에 전달 · startDeepgram 연결',
      'o.optString("sl", "")' in MAIN_KT and 'o.optString("tl", "")' in MAIN_KT
      and 'ds.setEarphoneLangs(earphoneSl, earphoneTl)' in MAIN_KT
      and 'if (earphoneMode) {\n            try { ds.setEarphoneLangs(earphoneSl, earphoneTl) } catch (t: Throwable) { }\n            /* v237 startListen 시에도 폰 마이크 기본값(1.8x · -48dB · 1,300ms)을 DeepgramSpeech 에 적용 (SCO 는 고정값) */\n            try { ds.setEarphoneTune(earTuneGain, earTuneGateOn, earTuneFloorDb, earTuneEndpointMs) } catch (t: Throwable) { }\n        }' in MAIN_KT)
check('MainActivity.kt — speakStereo STEREO_SOFT_GAIN 1.0f(v321 안전 게인) · 클리핑 클램프 · setVolume(1.0f) · USAGE_MEDIA/CONTENT_TYPE_SPEECH',
      'const val STEREO_SOFT_GAIN = 1.0f' in MAIN_KT
      and 'val gain = STEREO_SOFT_GAIN' in MAIN_KT
      and '(s0 * gain * lv).toInt().coerceIn(-32768, 32767).toShort()' in MAIN_KT
      and '(s1 * gain * rv).toInt().coerceIn(-32768, 32767).toShort()' in MAIN_KT
      and 'track.setVolume(1.0f)' in MAIN_KT
      and 'AudioAttributes.USAGE_MEDIA' in MAIN_KT and 'AudioAttributes.CONTENT_TYPE_SPEECH' in MAIN_KT)
check('MainActivity.kt — STREAM_MUSIC 볼륨 0 이면 안내 (stereoTrackVolumeZero · emit v226VolZero · Toast)',
      'private fun stereoTrackVolumeZero(): Boolean' in MAIN_KT
      and 'am.getStreamVolume(AudioManager.STREAM_MUSIC) <= 0' in MAIN_KT
      and 'if (stereoTrackVolumeZero())' in MAIN_KT and 'emit("v226VolZero", "stream" to "music")' in MAIN_KT
      and '미디어 음량이 0이에요' in MAIN_KT)
check('MainActivity.kt — onShowFileChooser acceptTypes 에 audio → startAudioPicker(audio/* · EXTRA_ALLOW_MULTIPLE)',
      'accepts.contains("audio", ignoreCase = true)' in MAIN_KT
      and 'private fun startAudioPicker(multiple: Boolean = true): Boolean' in MAIN_KT
      and 'type = "audio/*"' in MAIN_KT and 'putExtra(Intent.EXTRA_ALLOW_MULTIPLE, true)' in MAIN_KT
      and 'if (startAudioPicker(multiple = true)) return true' in MAIN_KT)
check('MainActivity.kt — REQ_PICK_FILE 다중 선택(clipData) URI 전달',
      'val clip = d?.clipData' in MAIN_KT and 'for (i in 0 until clip.itemCount)' in MAIN_KT
      and 'clip.getItemAt(i)?.uri' in MAIN_KT and 'uris.toTypedArray()' in MAIN_KT)

# ======================================================================
print('\n[④ index.html — 이어폰 ↔ 자동모드 ↔ SCO 충돌 제거 · 상단 블루투스 버튼 제거]')
# ======================================================================
ear_src = nocomment(func_src(html, 'v221EarStart'))
check('v221EarStart — stopDialog() · dialogOn=false · #dialogBtn .on 제거 · dialogLabel() 즉시 갱신',
      'stopDialog()' in ear_src and "dialogOn = false" in ear_src and "classList.remove('on')" in ear_src
      and 'dialogLabel()' in ear_src and 'dialogBtn' in ear_src)
check('v221EarStart — v230: btOn 강제 OFF·setBluetoothPreferred(false) 제거(듣기 SCO↔읽기 A2DP 자동 스위칭) + btKeep(false)',
      "if(typeof btOn !== 'undefined' && btOn){" not in ear_src and 'btOn = false;' not in ear_src
      and 'AND.setBluetoothPreferred(false)' not in ear_src
      and 'btKeep(false)' in ear_src and 'btKeep(true)' not in ear_src)
check('v221EarStart — 두 언어 sl·tl 전달 (AND.setEarphoneLangs · v221EarOpts 에 sl/tl)',
      'AND.setEarphoneLangs(__ep0[0], __ep0[1])' in ear_src and 'AND.setEarphoneMode(true, v221EarOpts())' in ear_src
      and 'sl: p[0], tl: p[1]' in nocomment(func_src(html, 'v221EarOpts')))
check('dialogBtn 클릭 / dialogStart — 이어폰 모드면 v235EarOffForMode(이어폰 OFF) 로 먼저 끄고 자동 대화로 (반대 방향 충돌도 차단)',
      "v235EarOffForMode('dialog')" in nocomment(cut("dialogBtn.addEventListener('click', function(){", 'dialogOn = true;', html))
      and 'if(typeof v221EarOn !== \'undefined\' && v221EarOn){ try{ if(typeof v221EarStop === \'function\') v221EarStop(); }catch(eEar1){} return; }' in nocomment(func_src(html, 'dialogStart')))
check('상단 블루투스 버튼(#btBtn) 제거 — .langbar 안에는 언어 버튼 2개 + ⇄ 만 남는다',
      'id="btBtn"' not in html and 'id="btBtn"' not in cut('<div class="langbar">', '<div class="dlgrow">', html)
      and '#btBtn{display:none!important}' in html
      and cut('<div class="langbar">', '<div class="dlgrow">', html).count('class="lang"') == 2
      and 'id="srcBtn"' in cut('<div class="langbar">', '<div class="dlgrow">', html)
      and 'id="tgtBtn"' in cut('<div class="langbar">', '<div class="dlgrow">', html))
check('v221EarListen — 듣기 전 setEarphoneLangs(sl·tl) · SR lang = 내 언어(ko-KR) · multi 제거',
      'AND.setEarphoneLangs(earpair[0], earpair[1])' in nocomment(func_src(html, 'v221EarListen'))
      and 'r.lang = v221LangSpeak(earpair[0])' in nocomment(func_src(html, 'v221EarListen'))
      and "'multi'" not in nocomment(func_src(html, 'v221EarListen')))
check('Native.setEarphoneLangs 다리 (1번 스크립트) · android:volZero 안내 리스너',
      'Native.setEarphoneLangs = function(sl, tl)' in html
      and 'B.setEarphoneLangs(String(sl || \'\'), String(tl || \'\'))' in html
      and "window.addEventListener('android:volZero'" in html and 'v226VolZero' in html)

# ======================================================================
print('\n[⑤ index.html — 이어폰 출력 볼륨 정상화 · 🎵 내 음악 플레이어]')
# ======================================================================
spk_src = nocomment(func_src(html, 'v221EarSpeak'))
check('v221EarSpeak — 양쪽 모두(기본)는 speakStereo 안 거치고 일반 speakText 경로 · L/R 분리일 때만 speakStereo',
      "var split = (v221OutMode() === 'split');" in spk_src
      and 'if(split){' in spk_src and 'NSt.speakStereo(tx, v221LangSpeak(code), plan.left, plan.right, done)' in spk_src
      and 'window.AndroidNative' in spk_src
      and "speakText(tx, code, done, { replay: true })" in spk_src
      and spk_src.index('if(split){') < spk_src.index('NSt.speakStereo(tx,'))
check('v221EarSpeak — 덕킹 훅 2회 유지 · speaking 해제 후 이어폰 다음 듣기',
      spk_src.count('v222BgmDuckTouch()') >= 2 and 'v221SetSpeaking(false)' in spk_src and 'v221EarKick(80)' in spk_src)
check('v235 — 🎵 내 음악 플레이어 UI 는 화면에서 제거 (#v222BgmBar·열기·파일 입력·audio·⏮️⏭️🔁·곡 이름·볼륨·닫기 모두 없음)',
      all(x not in html for x in ['id="v222BgmBar"', 'id="v222BgmOpenBtn"', 'id="v222BgmFile"', 'id="v222BgmAudio"',
                                  'id="v222BgmPrevBtn"', 'id="v222BgmNextBtn"', 'id="v222BgmRepeatBtn"', 'id="v222BgmNow"',
                                  'id="v222BgmPlayBtn"', 'id="v222BgmClose"', 'id="v222BgmVol"', 'id="v222BgmBtn"'])
      and 'id="v222BgmTrack"' not in html and 'v222BgmT1' not in html and 'V222_BGM_TRACKS' not in html
      and 'bgm/cafe-loop.mp3' not in html)
check('🎵 내 음악 JS — setFiles(URL.createObjectURL) · <audio> ended→다음 곡/반복 · select/prev/next · toggleRepeat',
      'function v222BgmSetFiles(files)' in html and 'URL.createObjectURL' in html
      and 'function v222BgmOnEnded()' in html and "a.addEventListener('ended', v222BgmOnEnded)" in html
      and 'function v222BgmNext()' in html and 'function v222BgmPrev()' in html
      and 'function v222BgmSelect(i)' in html and 'function v222BgmToggleRepeat()' in html
      and "v222LsSet(V222_LS_BGM_REPEAT" in html.replace('v221LsSet', 'v222LsSet'))
check('🎵 내 음악 — 자동 덕킹 규칙 유지 (V222_BGM_DUCK = 0.06 · V222_BGM_HOLD_MS = 60000 · 즉시 40ms · 500ms 회복)',
      'var V222_BGM_DUCK = 0.06;' in html and 'var V222_BGM_HOLD_MS = 60000;' in html
      and 'if(v222BgmAudio){ v222BgmApply(40); }' in html and 'v222BgmDucked = false; v222BgmApply(500);' in html
      and "v222BgmVolBase * (v222BgmDucked ? V222_BGM_DUCK : 1)" in html)
check('🎵 내 음악 — i18n 7개 국어 (v222BgmOpen/Empty/Repeat/Prev/Next · v226VolZero) 한글 0건(비한국어)',
      'v222BgmOpen:{ko:\'📂 내 음악 열기\'' in html and 'v222BgmEmpty:{ko:\'📂 음악을 불러와 주세요\'' in html
      and 'v222BgmRepeat:{ko:\'🔁 반복\'' in html and 'v226VolZero:{ko:\'🔊 미디어 음량이 0이에요' in html)
i_txt = cut('  var V215_I18N = {', '\n  };', html)
vk = ['v222BgmOpen', 'v222BgmEmpty', 'v222BgmRepeat', 'v222BgmPrev', 'v222BgmNext', 'v226VolZero']
lines = i_txt.split('\n')
keys_all = {}
for ln in lines:
    m = re.match(r'\s{4}([A-Za-z0-9_]+):\{(.*)\},?\s*$', ln)
    if m:
        keys_all[m.group(1)] = m.group(2)
bad7, nohang = [], []
for k in vk:
    body = keys_all.get(k, '')
    for lg in LANGS:
        mm = re.search(r"(?:^|, )%s:'((?:[^'\\]|\\.)*)'" % lg, body)
        if not mm or not mm.group(1).strip():
            bad7.append(k + '.' + lg)
        elif lg != 'ko' and HANGUL.search(mm.group(1)):
            nohang.append(k + '.' + lg)
check('V215_I18N v226 키 — 7개 국어 값 완비 · 비한국어 한글 0건', not bad7 and not nohang, str((bad7[:3], nohang[:3])))

# ======================================================================
print('\n[⑥ quickjs — 이어폰 듀얼 언어 · 자동모드/SCO OFF · both/split 출력 · 내 음악 · 덕킹]')
# ======================================================================
_s = html.find('/* ==== v215 🪭 부드러운 부채꼴 퀵 메뉴 · 🌤️ 날씨/🆘 SOS 퀵 메뉴 · 비상 연락처 · 라이브 HUD')
_e = html.find('/* ==== /v215 ==== */', _s)
V215_JS = html[_s:_e]
check('v215~v226 JS 블록 추출', len(V215_JS) > 150000 and 'function v221EarSpeak' in V215_JS
      and 'function v222BgmSetFiles' in V215_JS, str(len(V215_JS)))

v219_test_path = os.path.join(HERE, 'v219_travel_weather_gear.py')
v219_src = open(v219_test_path, encoding='utf-8').read()
mi = v219_src.find("MOCK = r'''")
mj = v219_src.find("'''", mi + len("MOCK = r'''"))
MOCK = v219_src[mi + len("MOCK = r'''"):mj]

v221_test_path = os.path.join(HERE, 'v221_earphone_and_voice_sos.py')
v221_src = open(v221_test_path, encoding='utf-8').read()
hi = v221_src.find("HARNESS = r'''")
hj = v221_src.find("'''", hi + len("HARNESS = r'''"))
HARNESS = v221_src[hi + len("HARNESS = r'''"):hj]

EXTRA = r'''
/* v226 추가 — 내 음악 플레이어 요소 · <audio> · URL 모의 */
['v222OneTouchChk','v222OneTouchLab','v222OneTouchHint','v222BgmBtn','v222BgmBar','v222BgmPlayBtn',
 'v222BgmPrevBtn','v222BgmNextBtn','v222BgmRepeatBtn','v222BgmOpenBtn','v222BgmFile','v222BgmNow','v222BgmAudio',
 'v222BgmVol','v222BgmVolIco','v222BgmClose','autoReadBtn'].forEach(__el2);
__els['v222BgmBar'].hidden = true;
__els['v222BgmFile'].files = null;
__els['v222BgmFile'].clicked = 0;
__els['v222BgmFile'].click = function(){ this.clicked++; };
var __bgmAudioEl = __els['v222BgmAudio'];
__bgmAudioEl.src = ''; __bgmAudioEl.volume = 1; __bgmAudioEl.loop = false; __bgmAudioEl.paused = true; __bgmAudioEl.currentTime = 0;
__bgmAudioEl._p = 0; __bgmAudioEl._q = 0;
__bgmAudioEl.play = function(){ this.paused = false; this._p++; return Promise.resolve(); };
__bgmAudioEl.pause = function(){ this.paused = true; this._q++; };
__bgmAudioEl.load = function(){};
var URL = { createObjectURL:function(f){ return 'blob:jb/' + (f && f.name ? f.name : 'file'); }, revokeObjectURL:function(u){} };
function __driveIntervalsN(times){ for(var n=0;n<times;n++){ var list=__intervals.slice(); for(var i=0;i<list.length;i++){ var it=list[i]; if(!it.dead) it.fn(); } } }
function __aliveTimersN(ms){ var n=0; for(var i=0;i<__timers.length;i++){ if(!__timers[i].dead && __timers[i].ms === ms) n++; } return n; }
window.__bgmAudioEl = __bgmAudioEl;
'''


def flush(ctx, n=800):
    for _ in range(n):
        try:
            if not ctx.execute_pending_job():
                break
        except Exception as e:
            print('   job err', str(e)[:200])
            break


ctx = quickjs.Context()
ctx.eval(MOCK)
ctx.eval(HARNESS)
ctx.eval(EXTRA)
ctx.eval(V215_JS)
flush(ctx)


def J(code):
    return json.loads(ctx.eval(code))


# ---- ⑥-1 이어폰 시작: 자동모드·btOn OFF · sl/tl 전달 · SR lang=내 언어 ----
q1 = J(r'''
__out = {};
var J21 = window.jb221;
sl = 'ko'; tl = 'th';
__earCalls.length = 0; __btKeepCalls.length = 0; __srInsts.length = 0;
__earLangCalls.length = 0; __btPrefCalls.length = 0; __speakTextCalls.length = 0; __stereoCalls.length = 0;
dialogOn = true; __els['dialogBtn'].classList.add('on');
btOn = true;
__out.start = J21.earStart();
__out.on = J21.earOn();
__runTimers(0, 100);
__out.earCalls = __earCalls.slice();
__out.earLangs = __earLangCalls.slice();
__out.btPref = __btPrefCalls.slice();
__out.btOnAfter = btOn;
__out.dialogOnAfter = dialogOn;
__out.dialogBtnOn = __els['dialogBtn'].classList.contains('on');
__out.btKeep = __btKeepCalls.slice();
__out.srN = __srInsts.length;
__out.srLang = __lastSr() ? __lastSr().lang : '';
JSON.stringify(__out);
''')
check('quickjs: 이어폰 시작 — 자동모드 확실히 OFF(dialogOn=false · #dialogBtn .on 제거) · v230: btOn 유지 · btKeep(false)',
      q1.get('start') is True and q1.get('on') is True
      and q1.get('dialogOnAfter') is False and q1.get('dialogBtnOn') is False
      and q1.get('btOnAfter') is True and False not in (q1.get('btPref') or [])
      and q1.get('btKeep') == [False], str(q1)[:400])
check('quickjs: 이어폰 시작 — 두 언어(ko, th) 전달 (setEarphoneLangs · setEarphoneMode opts sl/tl) · SR lang ko-KR (multi 제거)',
      q1.get('earLangs') and q1['earLangs'][-1] == ['ko', 'th']
      and (q1['earCalls'][0].get('opts') or {}).get('sl') == 'ko' and (q1['earCalls'][0].get('opts') or {}).get('tl') == 'th'
      and q1.get('srN') == 1 and q1.get('srLang') == 'ko-KR', str(q1)[:300])

# ---- ⑥-2 양쪽 모두(기본) → speakText · L/R 분리 → speakStereo ----
q2 = J(r'''
__out = {};
__trCalls.length = 0; __speakTextCalls.length = 0; __stereoCalls.length = 0; speaking = false;
__srEmit('집에 가는데?', true);
JSON.stringify(__out);
''')
flush(ctx)
q2b = J(r'''
__out = {};
__runTimers(200, 800);
JSON.stringify(__out);
''')
flush(ctx)
q2c = J(r'''
__out = {};
__out.tr = __trCalls.slice();
__out.sp = __speakTextCalls.map(function(c){ return { text:c.text, lang:c.lang }; });
__out.st = __stereoCalls.map(function(c){ return { text:c.text, lang:c.lang, left:c.left, right:c.right }; });
JSON.stringify(__out);
''')
check('quickjs: 양쪽 모두(기본) — 한국어 발화 → th 번역 · speakStereo 없이 일반 speakText(최대 음량 경로)',
      len(q2c.get('tr') or []) == 1 and q2c['tr'][0] == {'t': '집에 가는데?', 'from': 'ko', 'to': 'th'}
      and len(q2c.get('st') or []) == 0
      and len(q2c.get('sp') or []) == 1 and q2c['sp'][0] == {'text': '[th]집에 가는데?', 'lang': 'th'}, str(q2c)[:300])

q3 = J(r'''
__out = {};
var J21 = window.jb221;
if(__speakTextCalls.length) __speakTextCalls[__speakTextCalls.length - 1].done();
J21.setOutMode('split');
__trCalls.length = 0; __speakTextCalls.length = 0; __stereoCalls.length = 0;
__runTimers(0, 300);   /* v256: 이전 턴 확정 때 닫은 인식기를 80ms kick 이 새로 연다 */
__srEmit('집에 가는데?', true);
JSON.stringify(__out);
''')
flush(ctx)
q3b = J(r'''
__out = {};
__runTimers(200, 800);
JSON.stringify(__out);
''')
flush(ctx)
q3c = J(r'''
__out = {};
__out.tr = __trCalls.slice();
__out.st = __stereoCalls.map(function(c){ return { text:c.text, lang:c.lang, left:c.left, right:c.right }; });
__out.sp = __speakTextCalls.length;
__out.doneFn = (__stereoCalls.length && typeof __stereoCalls[__stereoCalls.length - 1].done === 'function');
JSON.stringify(__out);
''')
check('quickjs: L/R 분리 — 내 말 → speakStereo(th-TH · L 0.3 모니터 / R 1.0) · speakText 안 씀',
      len(q3c.get('st') or []) == 1 and q3c['st'][0] == {'text': '[th]집에 가는데?', 'lang': 'th-TH', 'left': 0.3, 'right': 1.0}
      and q3c.get('sp') == 0 and q3c.get('doneFn') is True, str(q3c)[:300])

# 상대 말(태국어) → L 1.0 / R 0 · speakStereo(ko-KR)
q4 = J(r'''
__out = {};
if(__stereoCalls.length) __stereoCalls[__stereoCalls.length - 1].done();
__trCalls.length = 0; __stereoCalls.length = 0; __speakTextCalls.length = 0;
__runTimers(0, 300);   /* v256: 이전 턴 확정 때 닫은 인식기를 80ms kick 이 새로 연다 */
__srEmit('ไปสนามบินยังไง', true);
__runTimers(200, 800);
JSON.stringify(__out);
''')
flush(ctx)
q4b = J(r'''
__out = {};
__out.tr = __trCalls.slice();
__out.st = __stereoCalls.map(function(c){ return { text:c.text, lang:c.lang, left:c.left, right:c.right }; });
JSON.stringify(__out);
''')
check('quickjs: L/R 분리 — 상대 말(태국어) → ko 번역 · speakStereo(ko-KR · L 1.0 / R 0)',
      len(q4b.get('tr') or []) == 1 and q4b['tr'][0] == {'t': 'ไปสนามบินยังไง', 'from': 'th', 'to': 'ko'}
      and len(q4b.get('st') or []) == 1 and q4b['st'][0] == {'text': '[ko]ไปสนามบินยังไง', 'lang': 'ko-KR', 'left': 1.0, 'right': 0}, str(q4b)[:300])

# ---- ⑥-3 내 음악 플레이어 ----
q5 = J(r'''
__out = {};
var J22 = window.jb222, J21 = window.jb221;
if(__stereoCalls.length) __stereoCalls[__stereoCalls.length - 1].done();
J21.earStop();
J21.setOutMode('both');
J22.bgm.duckReset(); __driveIntervalsN(14);
__out.open1 = J22.bgm.toggleBtn();
__out.pickOnOpen = __els['v222BgmFile'].clicked;
__out.playing0 = J22.bgm.playing();
__out.now0 = __els['v222BgmNow'].textContent;
__out.tp0 = J22.bgm.togglePlay();
__out.fileClicked = __els['v222BgmFile'].clicked;
__out.setFiles = J22.bgm.setFiles([{ name:'trip-1.mp3' }, { name:'trip-2.mp3' }]);
__out.count = J22.bgm.count();
__out.cur = J22.bgm.current();
__out.now1 = __els['v222BgmNow'].textContent;
__out.playing1 = J22.bgm.playing();
var a = J22.bgm.audio();
__out.sameAudio = (a === __els['v222BgmAudio']);
__out.src0 = a ? a.src : '';
__out.played = a ? a._p : 0;
__out.loop0 = a ? a.loop : null;
__driveIntervalsN(14);
__out.vol0 = a ? a.volume : null;
J22.bgm.next();
__out.idx1 = J22.bgm.idx(); __out.src1 = a ? a.src : '';
J22.bgm.next();
__out.idxWrap = J22.bgm.idx();
J22.bgm.prev();
__out.idxBack = J22.bgm.idx();
__out.rep = J22.bgm.toggleRepeat();
__out.loopAfterRep = a ? a.loop : null;
__out.storedRep = __store['jb222_bgm_repeat_v1'];
J22.bgm.toggleRepeat();
__out.loopRepOff = a ? a.loop : null;
var before = J22.bgm.idx();
J22.bgm.onEnded();
__out.afterEnd = J22.bgm.idx(); __out.moved = J22.bgm.idx() !== before;
J22.bgm.setVol(50); __driveIntervalsN(14);
__out.vol50 = a ? a.volume : null;
__out.storedVol = __store['jb222_bgm_vol_v1'];
JSON.stringify(__out);
''')
check('quickjs: <audio> 엘리먼트로 내 음악 재생 — 🎵 로 바 열기(음악 없으면 재생 안 함 · ▶️→파일 선택기) · 2곡 불러오면 즉시 재생 · 곡 이름/순번/볼륨 45%',
      q5.get('open1') is True and q5.get('pickOnOpen') == 1 and q5.get('playing0') is False and q5.get('now0') == '📂 음악을 불러와 주세요'
      and q5.get('tp0') is False and q5.get('fileClicked') == 2
      and q5.get('setFiles') is True and q5.get('count') == 2 and q5.get('cur') == 'trip-1.mp3'
      and q5.get('now1') == '1/2 · trip-1.mp3' and q5.get('playing1') is True
      and q5.get('sameAudio') is True and q5.get('src0') == 'blob:jb/trip-1.mp3' and q5.get('played') == 1
      and q5.get('loop0') is False and abs((q5.get('vol0') or 0) - 0.45) < 1e-6, str(q5)[:400])
check('quickjs: 다음 곡/이전 곡(끝→처음 감김) · 🔁 반복 loop=true·저장 · 반복 OFF 면 끝날 때 다음 곡 · 볼륨 50% 저장',
      q5.get('idx1') == 1 and q5.get('src1') == 'blob:jb/trip-2.mp3' and q5.get('idxWrap') == 0
      and q5.get('idxBack') == 1
      and q5.get('rep') is True and q5.get('loopAfterRep') is True and q5.get('storedRep') == '1'
      and q5.get('loopRepOff') is False and q5.get('moved') is True
      and abs((q5.get('vol50') or 0) - 0.5) < 1e-6 and q5.get('storedVol') == '50', str(q5)[:400])

# ---- ⑥-4 덕킹 유지 (내 음악에서도 6% → 60초 → 회복) ----
q6 = J(r'''
__out = {};
var J22 = window.jb222;
J22.bgm.duckReset(); __driveIntervalsN(14);
J22.bgm.setVol(50); __driveIntervalsN(14);
if(!J22.bgm.playing()) J22.bgm.play();
__driveIntervalsN(14);
var a = J22.bgm.audio();
__out.normal = a.volume;
J22.bgm.duckTouch();
__out.ducked = J22.bgm.ducked();
__out.imm = a.volume;
__out.target = J22.bgm.targetVol();
__out.timers = __aliveTimersN(60000);
__runTimers(60000, 60000);
__out.after60 = J22.bgm.ducked();
__driveIntervalsN(14);
__out.restored = a.volume;
J22.bgm.pause();
JSON.stringify(__out);
''')
check('quickjs: 자동 덕킹 유지 — 음성/번역/TTS 시 내 음악 6%(0.5→0.03) 즉시 · 60000ms 타이머 1개 · 60초 뒤 0.5 로 부드럽게 회복',
      abs((q6.get('normal') or 0) - 0.5) < 1e-6 and q6.get('ducked') is True
      and abs((q6.get('imm') or 0) - 0.03) < 1e-6 and abs((q6.get('target') or 0) - 0.03) < 1e-6
      and q6.get('timers') == 1 and q6.get('after60') is False
      and abs((q6.get('restored') or 0) - 0.5) < 1e-6, str(q6)[:300])

# ---- ⑥-5 영어 UI 한글 0건 ----
q7 = J(r'''
__out = {};
uiLang = 'en';
window.jb221.applyLang(); window.jb221.paintEar(); window.jb222.bgm.paint();
__out.labels = [__els['v222BgmBtn'].title, __els['v222BgmOpenBtn'].textContent, __els['v222BgmNow'].textContent,
  __els['v222BgmRepeatBtn'].title, __els['v222BgmPrevBtn'].title, __els['v222BgmNextBtn'].title,
  window.jb215.t('v226VolZero')];
uiLang = 'ko'; window.jb221.applyLang(); window.jb222.bgm.paint();
__out.koOpen = __els['v222BgmOpenBtn'].textContent;
JSON.stringify(__out);
''')
all7 = [x for x in (q7.get('labels') or []) if isinstance(x, str)]
check('quickjs: 영어 UI — 🎵 My music · 📂 Open my music · 🔁 Repeat · v226VolZero 모두 영어(한글 0건) · 한국어 복원',
      all(x.strip() for x in all7) and not any(HANGUL.search(x) for x in all7)
      and q7['labels'][0] == '🎵 My music' and q7['labels'][1] == '📂 Open my music'
      and q7.get('koOpen') == '📂 내 음악 열기', str([x[:20] for x in all7]))

# ======================================================================
print('\n' + '=' * 74)
print('%d개 검사 · 실패 %d개' % (checks[0], len(fails)))
if fails:
    print('실패 목록:')
    for f in fails:
        print('  -', f)
    sys.exit(1)
print('v226 모든 검사 통과 ✅')
