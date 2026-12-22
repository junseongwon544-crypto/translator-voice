# -*- coding: utf-8 -*-
"""v188 검사 — 🍽️ 메뉴판 · 🧾 영수증 사진 확인 뒤 앱 꺼짐 + 🎤 마이크 꺼졌다 켜졌다(앞말 먹음) + 🚕 나라 판별

준 제보(2026-12-17)
  ① "📷 카메라 번역 · 🖼️ 앨범 번역 · 🏨 숙소 사진찍기는 잘 되는데
      🍽️ 메뉴판 사진찍기 · 🧾 영수증 사진찍기만 사진 찍고 확인 누르면 앱이 꺼져요" (샤오미 Redmi · Android 13 / MIUI)
  ② 33초 화면 녹화: 자동모드 · 켜놓기에서 마이크 표시가 0.5~0.8초 꺼졌다 켜지고 그 사이 말이 사라짐,
      윗칸 🔓 켜놓기를 누르면 마이크가 열리기 전에 '멈추기' 로 바뀌어 앞말이 잘림
  ③ v187 이 숙소 막차에서 고친 "Busan 안의 usa" 문제가 🚕 택시 사진 나라 판별에는 남아 있었음

  python3 tests/v188_camera_mic_fixes.py [index.html 경로]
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
MANIFEST = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'AndroidManifest.xml')
JAVA = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice')

fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-46s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-46s %s' % (name, detail))


def block(start, end, text=None):
    t = html if text is None else text
    i = t.find(start)
    if i < 0:
        return ''
    j = t.find(end, i)
    return t[i:] if j < 0 else t[i:j + len(end)]


print('v188 사진 크래시 · 마이크 연속인식 · 택시 나라 검사 —', path)

# ======================================================================
# ① 사진 — 원본을 가볍게 만들고, 사진을 붙이다 터져도 앱이 안 꺼진다
# ======================================================================
print('\n[① 메뉴판 · 영수증 사진]')
RESIZE = block('  function resizePhoto(file, rotDeg, opt){', '\n  /* ==== v147 photo-fit')
check('resizePhoto 통째로 감쌈', RESIZE.count('try{') >= 2 and "reject(new Error('resize'))" in RESIZE)
check('canvas 1600px 상한', 'Math.min(Number(opt.maxDim) || 1600, 1600)' in RESIZE)
check('그린 canvas 바로 놓아 줌', 'c.width = 1; c.height = 1;' in RESIZE)
check('canvas 못 만들면 거절', "if(!ctx) throw new Error('canvas');" in RESIZE)
check('img.src 실패도 거절', "try{ img.src = url; }catch(e){ reject(new Error('img_load')); }" in RESIZE)

ATTACH = block('  function attachAiPhoto(file, src){', '  if($(\'aiCamBtn\') && $(\'aiCamInput\')){')
check('attachAiPhoto go() 감쌈', 'function go(){' in ATTACH and '사진을 읽지 못했어요' in ATTACH)
check('넘기다 실패해도 pending 푼다', 'v136MenuPending = false;' in block('      }catch(e){', '    resizePhoto(file, 0, aiPhotoResizeOpts(menuShot))', html))
check('메뉴판 해상도면 원본 File 놓아 줌', 'if(aiPhotoMenuReady) aiPhotoFileStored = null;' in ATTACH)
check('읽기 실패 때도 놓아 줌', ATTACH.count('if(aiPhotoMenuReady) aiPhotoFileStored = null;') >= 2)

MENU = block('    function menuRun(){', '    v136MenuRun = menuRun;')
check('menuRun 감싼 껍데기', 'return menuRunBody();' in MENU and 'function menuRunBody(){' in MENU)
check('menuRunBody 는 그대로', 'var prompt = \'Read this restaurant menu photo for a traveler.\'' in MENU)
check('menuRun 실패 시 busy 해제', block('      try{ return menuRunBody(); }', '    function menuRunBody(){', MENU).count('menuBusy = false;') == 1)
FULL = block('    function menuFullPaint(){', '    // 메뉴를 읽는 동안')
check('menuFullPaint 감쌈', FULL.count('try{') >= 2 and 'catch(e)' in FULL)
check('큰 창 줄은 한 번에 붙임', 'document.createDocumentFragment' in FULL)
check('줄 수 상한 (메모리)', 'i < 40' in FULL)
check('큰 창 열기·닫기 그대로', 'function menuFullOpen(){' in html and 'function menuFullClose(){' in html)

REC = block('  function v152ReceiptRun(){', '  function v152ReceiptStart(freshPhoto){')
check('v152ReceiptRun 감싼 껍데기', 'return v152ReceiptRunBody();' in REC and 'function v152ReceiptRunBody(){' in REC)
check('영수증 실패 시 busy 해제', 'v152ReceiptBusy = false;' in block('    catch(e){', '    }\n  }', REC))

# ======================================================================
# ② 마이크 — 손으로 누른 시작은 바로 열고, '⏳ 준비 중…' 뒤에 '🎙️ 멈추기'
# ======================================================================
print('\n[② 마이크 준비 · 연속 인식]')
NSR = block('    function NSR(){', "    window.SpeechRecognition = NSR;")
check('NSR 에 onready · _userTap', 'this.onready = null' in NSR and 'this._userTap = false' in NSR)
check('손으로 누른 시작은 startListeningTap', 'B.startListeningTap(_lang, _cont, true)' in NSR and 'B.startListening(_lang, _cont, true)' in NSR)
check('srReady 이벤트 연결', "on('srReady', function(){" in html and 'if(s && s.onready) s.onready();' in html)

START = block('  function startListen(w, isLocked, keepText){', '  function finishListenTranslation(w){')
check('startListen 이 손누름을 안다', 'var userTap = !keepText && (!!isLocked || !!pointerHolding);' in START)
check('게이트에 손누름을 넘김', 'v177MicGateAction(w, isLocked, keepText, userTap)' in START)
check('인식기에 손누름 표시', 'r._userTap = userTap;' in START)
check('누르면 준비 중', 'lockPendingLabel(w);' in START)
check('srReady → 멈추기', 'r.onready = function(){' in START and 'lockLiveLabel(w);' in START)
check('onstart 대체 경로(웹·Whisper)', "if(isLocked && !(typeof AND !== 'undefined' && AND && AND.sr)) lockLiveLabel(w);" in START)
GATE = block('  function v177MicGateAction(w, isLocked, keepText, userTap){', '  function v177AbortPendingStart(r, w){')
check('손누름은 잔향 대기로 미루지 않음', 'if(!userTap && v177Blocked())' in GATE)
check('읽던 소리는 그대로 끊음', 'if(v177TtsOn()) v177StopSpeakForListen();' in GATE)
LOCKH = block('  var lockReadyTimer = null;', '  /* ==== /v188 준비 중 ==== */')
check('준비 중 라벨', "'⏳ ' + v164T('micPreparing', '준비 중…')" in LOCKH)
check('멈추기 라벨', "'🎙️ ' + v164T('micStopShort', '멈추기')" in LOCKH)
check('2.5초 뒤 대체', 'lockReadyTimer = setTimeout(function(){ lockReadyTimer = null; lockLiveLabel(w); }, 2500);' in LOCKH)
CLEAR = block('  function clearMicLock(){', '  // v156: 전체화면 언어 버튼 색을')
check('켜놓기 끄면 예약도 취소', 'clearTimeout(lockReadyTimer)' in CLEAR)
check('v317: 켜놓기 버튼 삭제 — micLockBtn·micLockBtn2 핸들러 없음', "micLockBtn.addEventListener('click'" not in html and "micLockBtn2.addEventListener('click'" not in html and 'id="micLockBtn"' not in html and 'id="micLockBtn2"' not in html)

# ======================================================================
# ③ 🚕 사진에서 나라 — 단어 경계
# ======================================================================
print('\n[③ 🚕 나라 판별]')
BUSAN_CRASH = "if(t.indexOf(row.keys[j]) >= 0) return row.cc;" in html
check('부분 문자열 판별 제거', not BUSAN_CRASH)
check('단어 경계 도우미', 'function taxiCcHasWord(t, w){' in html)
check('판별은 도우미로', 'if(taxiCcHasWord(t, row.keys[j])) return row.cc;' in html)

i = html.find('  var TAXI_CC_KEYS = [')
j = html.find('  /* 사진에서 읽은 글자로 나라 칩을 자동으로 고른다', i)
TAXI = html[i:j] if (i >= 0 and j > i) else ''
check('택시 블록 찾음', len(TAXI) > 500, '%d bytes' % len(TAXI))
esprima.parseScript(TAXI)
check('esprima — 🚕 블록', True)

ctx = quickjs.Context()
ctx.eval(TAXI)
tx = json.loads(ctx.eval("""
(function(){
  var out = {};
  out.busan   = taxiCountryFromText('Haeundae Grand Hotel, Busan, Korea');
  out.busanEn = taxiCountryFromText('Lotte Hotel, 51 Marine City 3-ro, U-dong, Busan');
  out.usa     = taxiCountryFromText('Hilton Seattle, 1301 6th Ave, Seattle, USA');
  out.bkk     = taxiCountryFromText('Sukhumvit Soi 11, Bangkok, Thailand');
  out.tokyo   = taxiCountryFromText('신주쿠 워싱턴호텔 도쿄');
  out.paris   = taxiCountryFromText('9 Rue de Rivoli, Paris');
  out.none    = taxiCountryFromText('어딘지 모르는 주소');
  out.thai    = taxiCountryFromText('โรงแรม สุขุมวิท กรุงเทพ');
  return JSON.stringify(out);
})()
"""))
check('Busan → KR (usa 오판 없음)', tx['busan'] == 'KR', tx['busan'])
check('Busan 주소 → KR', tx['busanEn'] == 'KR', tx['busanEn'])
check('Seattle, USA → US', tx['usa'] == 'US', tx['usa'])
check('Bangkok → TH', tx['bkk'] == 'TH', tx['bkk'])
check('도쿄 → JP', tx['tokyo'] == 'JP', tx['tokyo'])
check('Paris → EU', tx['paris'] == 'EU', tx['paris'])
check('모르면 그대로', tx['none'] == '', tx['none'])
check('태국어 글자 → TH', tx['thai'] == 'TH', tx['thai'])

# ======================================================================
# ④ 안드로이드 — largeHeap · 카메라 URI 복구 · 1200px · RGB_565 · 크래시 기록
# ======================================================================
print('\n[④ 안드로이드 — 사진]')
man = open(MANIFEST, encoding='utf-8').read() if os.path.exists(MANIFEST) else ''
check('AndroidManifest largeHeap', 'android:largeHeap="true"' in man)
main = open(os.path.join(JAVA, 'MainActivity.kt'), encoding='utf-8').read()


def blockof(text, start, end):
    a = text.find(start)
    if a < 0:
        return ''
    b = text.find(end, a)
    return text[a:] if b < 0 else text[a:b + len(end)]


check('카메라 상태 기기 저장', 'jb_camera_shot' in main and '.putString("uri", uri.toString())' in main)
check('카메라 열기 전에 적는다', main.find('putString("uri", uri.toString())') < main.find('startActivityForResult(take, REQ_TAKE_PICTURE)'))
check('onCreate 에서 되살림', 'camPrefs.getString("uri", null)' in main)
check('사진 받으면 지운다', main.count('camPrefs.edit().clear().apply()') >= 2)
SHRINK = blockof(main, 'private fun shrinkCameraShot(', 'private fun applyShotExifRotation(')
check('축소 최대 변 1200', '>= 1200) sample *= 2' in SHRINK and 'fitShotMaxSide(rotated, 1200)' in SHRINK)
check('1600 은 안 쓴다', 'fitShotMaxSide(rotated, 1600)' not in SHRINK and '>= 1600)' not in SHRINK)
check('디코딩 Throwable 방어', SHRINK.count('catch (t: Throwable)') >= 4)
check('OOM → RGB_565 재시도', 'inPreferredConfig = Bitmap.Config.RGB_565' in SHRINK)
check('재시도 표본 한 단계 더', 'inSampleSize = sample * 2' in SHRINK)
CRASH = blockof(main, 'private fun installCrashLog()', 'private fun appVersionLabel()')
check('크래시 기록 설치', 'Thread.setDefaultUncaughtExceptionHandler(CrashLogHandler(prev))' in CRASH)
check('기본 처리기로 넘긴다', 'prev?.uncaughtException(th, ex)' in CRASH)
check('last_crash.txt', 'last_crash.txt' in CRASH and 'last_crash_prev.txt' in CRASH)
check('onCreate 에서 설치', 'installCrashLog()' in blockof(main, 'override fun onCreate(savedInstanceState: Bundle?) {', 'webView = WebView(this)'))

# ======================================================================
# ⑤ 안드로이드 — 마이크
# ======================================================================
print('\n[⑤ 안드로이드 — 마이크]')
check('손누름 전용 다리', 'fun startListeningTap(' in main and 'clearTtsEchoBlock()' in main)
BEGIN = blockof(main, 'private fun beginListen(', 'private fun startListenNow(')
check('beginListen 이 손누름을 받음', 'userTap: Boolean = false' in BEGIN)
# v192: 읽던 소리를 끊은 직후의 손누름은 그 자리에서 열지 않는다 (스피커 잔향 "I love") — 아래 v192 조건으로 바뀌었다
check('손누름은 잔향 대기 없이', 'if (userTap && !tapRecentTts) clearTtsEchoBlock()' in BEGIN and 'if (!userTap && ttsBusy)' in BEGIN
      and 'userTap || (continuing && autoQuiet) -> 0L' in BEGIN)
ECHO = blockof(main, 'private fun clearTtsEchoBlock()', 'private fun ttsEchoNorm(')
check('잔향 대기 지우기', 'ttsBusy = false' in ECHO and 'ttsEndedAt = 0L' in ECHO)
check('에코 판별은 그대로', 'ttsEchoAt' not in ECHO)
INTENT = blockof(main, 'private fun recognizerIntent(', 'private fun resumeRecognizer(')
check('켜놓기 무음 8초 / 6초', 'val lockMode = continuing' in INTENT and '8000L else silenceMs' in INTENT and '6000L else silenceMs' in INTENT,
      'v192: 자동 대화 모드도 이어 듣기')
check('자동모드는 기존 대기속도', 'val silenceMs = if (WhisperSpeech.bluetoothMic)' in INTENT)
RESUME = blockof(main, 'private fun resumeRecognizer(', 'private fun startNewRecognizer(')
check('같은 인식기를 다시 건다', 'r.startListening(recognizerIntent(srLangTag, true, srWantInterim))' in RESUME)
check('재사용 실패 때만 새로', 'listenWithRecognizer(gen, srLangTag, true, srWantInterim)' in RESUME)
check('NO_MATCH 는 destroy 없이', 'resumeRecognizer(gen)' in blockof(main, 'if (srContinuing &&', '// v111: 마이크 권한은 있는데'))
check('예전 destroy+재생성 경로 없음', 'if (gen == srGeneration) listenWithRecognizer(gen, srLangTag, true, srWantInterim)' not in main)
READY = blockof(main, 'override fun onReadyForSpeech(params: Bundle?) {', 'override fun onBeginningOfSpeech()')
check('onReadyForSpeech → srReady', 'emit("srReady")' in READY)
ENDS = blockof(main, 'override fun onEndOfSpeech() {', 'override fun onError(error: Int) {')
check('onEndOfSpeech 안전망', 'resumeRecognizer(gen)' in ENDS and 'srLastEventAt >= at' in ENDS)
check('결과·오류 시각 기록', main.count('srLastEventAt = SystemClock.uptimeMillis()') >= 3)

# ======================================================================
# ⑥ 문법 · 버전 · assets
# ======================================================================
print('\n[⑥ 문법 · 버전 · assets]')
bad = []
for k, b in enumerate(re.findall(r'<script>(.*?)</script>', html, re.S)):
    try:
        esprima.parseScript(b)
    except Exception as e:          # noqa: BLE001
        bad.append('%d:%s' % (k, str(e)[:60]))
check('esprima — 모든 <script>', not bad, ', '.join(bad))
g = open(GRADLE, encoding='utf-8').read() if os.path.exists(GRADLE) else ''
check('versionCode 188+', re.search(r'versionCode\s*=\s*(18[89]|19\d)\b', g) is not None)
check('versionName 1.8.8+', re.search(r'versionName = "1\.(8\.(8|9)|9\.\d)"', g) is not None)
check('화면 버전 표기 1.8.8+', re.search(r'June bee Version 1\.(8\.[89]|9\.\d)', html) is not None and 'June bee Version 1.8.7' not in html)
if os.path.exists(ASSETS):
    check('assets 동일', open(ASSETS, 'rb').read() == open(path, 'rb').read())
else:
    check('assets 동일', False, 'assets/index.html 없음')

print('\n%d checks · %d failed' % (checks[0], len(fails)))
if fails:
    print('실패:', fails)
    sys.exit(1)
print('v188 검사 통과')
