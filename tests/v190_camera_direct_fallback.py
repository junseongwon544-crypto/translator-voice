# -*- coding: utf-8 -*-
"""v190 검사 — 📷 카메라 직통 복구(촬영 사진이 change 로 안 돌아와도 앱이 밀어 넣기) + 동작 기록 상시 복사

준 제보(2026-12-17, 화면 녹화 25초 프레임)
  "🍽️ 메뉴판 사진찍기 · 🧾 영수증 사진찍기 를 눌러 시스템 카메라로 찍고 ✓ 확인을 누르면
   여행비서 화면으로는 멀쩡히 돌아오는데 그 뒤 아무 일도 일어나지 않는다 (로딩창도 토스트도 없다)"

v190 에서 잡은 것
  · 앱은 이미 찍은 사진을 1200px 로 줄여(shrinkCameraShot) finishFileChooser 로 넘기고 있었다.
    크래시도 없었으니(last_crash.txt 없음) 사진이 넘어간 뒤 페이지 쪽에서 끊긴 것이다 —
    #aiCamInput 의 change 가 MIUI WebView 에서 유실되거나 filePathCallback 이 늦게·null 로 처리되면
    attachAiPhoto 가 영영 안 불려 "아무 일도 안 일어나는" 화면이 된다.
  · 페이지: 카메라를 열기 전 window.jbPendingCamKind('menu'|'receipt'|'photo') 를 적어 두고
    attachAiPhoto 가 불리면 즉시 지운다. window.jbCamState() 로 앱이 그 값을 묻는다.
    window.jbFallbackCamShot(dataUrl, kind) = 앱이 밀어 넣은 사진을 File 로 만들어 attachAiPhoto 로 넘긴다
    (이미 붙었으면 'skip:already' — 사진이 두 번 붙지 않는다).
  · 앱: 사진을 넘긴 뒤 800ms 뒤에도 그 값이 남아 있으면(= 페이지가 못 받았다) 줄인 사진을 base64
    dataURL 로 만들어 evaluateJavascript 로 직접 밀어 넣는다. 한 번 더(1.5초 뒤) 재시도하고,
    더 새로운 촬영이 오면 옛 예약은 물러난다(camFallbackSeq). 모든 단계를 jb_trace.txt 에 남긴다.
  · 🐛 최근 오류 로그 복사: 앱이 꺼지지 않아 last_crash.txt 가 없어도 jb_trace.txt(동작 기록)가 있으면
    반드시 돌려준다 — "아무 일도 안 일어남" 같은 조용한 증상은 이 기록만이 단서다.
  · 원본 경로가 비었거나 FileProvider URI 가 안 열리는 경우: 파일 경로(origPath)로 한 번 더 열고
    (openShotStream), 그 사실을 기록에 남긴다.

  python3 tests/v190_camera_direct_fallback.py [index.html 경로]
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
JAVA = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice')
main = open(os.path.join(JAVA, 'MainActivity.kt'), encoding='utf-8').read()

fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-48s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-48s %s' % (name, detail))


def block(start, end, text=None):
    t = html if text is None else text
    i = t.find(start)
    if i < 0:
        return ''
    j = t.find(end, i)
    return t[i:] if j < 0 else t[i:j + len(end)]


def kblock(start, end):
    i = main.find(start)
    if i < 0:
        return ''
    j = main.find(end, i)
    return main[i:] if j < 0 else main[i:j + len(end)]


print('v190 카메라 직통 복구 · 동작 기록 상시 복사 —', path)

# ======================================================================
# ① 페이지: 카메라를 열기 전에 '받는 중' 표시를 적어 둔다
# ======================================================================
print('\n[① 페이지 — 대기 표시(jbPendingCamKind)]')
V190 = block('  /* ==== v190 📷 카메라 직통', '  /* ==== /v190 카메라 직통 ==== */')
check('v190 블록 있음', 'window.jbPendingCamKind = \'\';' in V190 and 'window.jbFallbackCamShot = function(' in V190)
check('대기 표시 함수 jbCamArm', 'function jbCamArm(kind){' in V190 and 'window.jbCamArm = jbCamArm;' in V190)
check('시각도 함께 적는다', 'window.jbPendingCamAt = (new Date()).getTime();' in V190)
check('앱이 묻는 한 줄 jbCamState', 'window.jbCamState = function(){' in V190 and "String(window.jbPendingCamKind || '') + '|'" in V190)
check('dataURL → File', 'function jbDataUrlToFile(dataUrl, kind){' in V190 and 'new File([u8], name' in V190)
check('File 없으면 Blob 으로', 'var b = new Blob([u8], { type: mime });' in V190)
check('이미 받았으면 skip:already', "if(!pend) return 'skip:already';" in V190)
check('받으면 표시를 지운다', "window.jbPendingCamKind = '';                        // 여기서 받았으니" in V190)
check('attachAiPhoto 로 넘긴다', "attachAiPhoto(f, 'camera');" in V190 and "return 'ok:' + pend;" in V190)
check('실패도 기록', "jbTraceJs('cam:fallback-fail '" in V190)

AT = block('  function attachAiPhoto(file, src){', '    stopAiLive();')
check('attachAiPhoto 가 표시를 지운다', 'window.jbPendingCamKind = \'\';' in AT)

MENU = block('    function menuRunBody(){', '      v136MenuPending = false;')
check('메뉴판: 카메라 열기 전 menu', "v136MenuPending = true;" in MENU and "jbCamArm('menu');" in MENU
      and "if(typeof jbCamArm === 'function')" in MENU
      and MENU.find("jbCamArm('menu');") < MENU.find("camIn.click();"))
REC = block('  function v152ReceiptStart(freshPhoto){', '      return false;')
check('영수증: 카메라 열기 전 receipt', "v152ReceiptPending = true;" in REC and "jbCamArm('receipt');" in REC
      and "if(typeof jbCamArm === 'function')" in REC
      and REC.find("jbCamArm('receipt');") < REC.find("c.click();"))
check('일반 📷 카메라 버튼도 표시', "jbCamArm('photo'); $('aiCamInput').value='';" in html)
check('전체화면 다시 찍기도 표시', "jbCamArm(album ? 'album' : 'photo');" in html)
check('없는 자리에서도 안 터진다(typeof)', html.count("if(typeof jbCamArm === 'function')") >= 4)

# ======================================================================
# ② 앱: 사진을 넘긴 800ms 뒤 확인 → 안 붙었으면 dataURL 로 직접 밀어 넣기
# ======================================================================
print('\n[② 앱 — 직통 밀어 넣기]')
ARM = kblock('private fun armCamFallback(', 'private fun camFallbackCheck(')
check('예약은 800ms 뒤', 'ui.postDelayed({ camFallbackCheck(seq, path, 0) }, 800L)' in ARM)
check('더 새 촬영이 오면 물러난다(seq)', 'val seq = ++camFallbackSeq' in ARM)
CHECK = kblock('private fun camFallbackCheck(', 'private fun pushCamShotToPage(')
check('페이지에 대기 표시를 묻는다', 'window.jbCamState ? window.jbCamState()' in CHECK)
check('비어 있으면 아무 일도 안 함', 'if (kind.isEmpty()) {' in CHECK and 'cam:fallback 불필요' in CHECK)
check('페이지 없으면 건너뜀', 'if (!pageLoaded) {' in CHECK)
check('축소본 경로 없으면 건너뜀', 'if (path.isNullOrBlank()) {' in CHECK)
PUSH = kblock('private fun pushCamShotToPage(', '/** 🖼️ 사진 올리기 · 앨범')
check('base64 dataURL 로 만든다', 'data:image/jpeg;base64,' in PUSH and 'Base64.NO_WRAP' in PUSH)
check('window.jbFallbackCamShot 호출', 'window.jbFallbackCamShot && window.jbFallbackCamShot(' in PUSH)
check('따옴표 안전(JSONObject.quote)', PUSH.count('org.json.JSONObject.quote') >= 2)
check('한 번 더 재시도', 'attempt < 1 && seq == camFallbackSeq' in PUSH and 'camFallbackCheck(seq, path, attempt + 1)' in PUSH)
check('너무 큰 파일은 안 보냄', 'f.length() > 3L * 1024L * 1024L' in PUSH)
HACT = kblock('            REQ_TAKE_PICTURE -> {', '            REQ_PICK_FILE -> {')
check('넘긴 뒤 예약을 건다', 'armCamFallback(fbPath, cbNull)' in HACT)
check('넘길 사진이 없으면 기록', 'cam:fallback 없음 — 넘길 사진이 없음' in HACT)
check('축소본 경로를 쓴다', 'lastSmallShotPath ?: origPath' in HACT)

# ======================================================================
# ③ 앱: 원본 경로·FileProvider 실패도 안전하게 (ContentResolver fallback)
# ======================================================================
print('\n[③ 앱 — 사진 여는 길의 안전망]')
SHRINK = kblock('private fun shrinkCameraShot(', 'private fun openShotStream(')
check('축소본 경로를 기억한다', 'lastSmallShotPath = outFile.absolutePath' in SHRINK)
check('크기·결과를 기록', 'cam:축소 시작' in SHRINK and 'cam:축소 ok ' in SHRINK)
check('FileProvider 실패를 기록', 'cam:FileProvider URI 만들기 실패' in SHRINK)
OPEN = kblock('private fun openShotStream(', '/** 최대 변이 maxSide 를 넘으면')
check('ContentResolver 먼저', 'contentResolver.openInputStream(uri)' in OPEN)
check('안 되면 파일 경로로', 'java.io.FileInputStream(f)' in OPEN)
check('그 사실을 기록', 'cam:파일 경로로 대체 열기' in OPEN and 'cam:ContentResolver 열기 실패' in OPEN)
check('축소가 통로를 쓴다', SHRINK.count('openShotStream(uri, origPath)') >= 3)
check('원본 비었는지 기록', 'cam:원본 파일 비어 있음 0B' in HACT and 'cam:원본 경로 없음' in HACT)

# ======================================================================
# ④ 단계별 기록 — 어디까지 갔는지 (jb_trace.txt)
# ======================================================================
print('\n[④ 단계별 동작 기록]')
CH = kblock('            override fun onShowFileChooser(', '                return true                     // 이미 콜백을 넘겨받았으므로')
check('파일선택 요청 · accept 기록', 'jbTrace("파일선택 요청 capture="' in CH)
check('앨범 경로도 기록', 'jbTrace("앨범(문서 선택기) 열기")' in CH)
check('카메라 앱 경로 기록', 'jbTrace("카메라 앱 열기 path="' in kblock('private fun startCameraCapture()', 'override fun onActivityResult('))
check('결과에 resultCode 까지', 'jbTrace("카메라 결과 ok="' in main and '" result=" + resultCode' in main)
check('밀어 넣기 단계 기록', 'cam:fallback 예약' in ARM and 'cam:fallback 밀어 넣기 kind=' in CHECK and 'cam:fallback 결과 ' in PUSH)

# ======================================================================
# ⑤ 🐛 최근 오류 로그 복사 — 오류가 없어도 동작 기록을 준다
# ======================================================================
print('\n[⑤ 🐛 오류 없이도 동작 기록 복사]')
BUNDLE = kblock('private fun crashBundleText()', 'override fun onNewIntent(')
check('오류 없어도 빈 글자로 끝내지 않는다', 'if (!hasCrash) return ""' not in BUNDLE)
check('아무 기록도 없을 때만 빈 글자', 'if (!hasCrash && tr.isBlank()) return ""' in BUNDLE)
check('jb_trace.txt 파일도 읽는다', 'File(filesDir, "jb_trace.txt")' in BUNDLE and 'if (tr.isBlank()) {' in BUNDLE)
check('그대로 지금까지 동작 절', '=== 지금까지 동작 ===' in BUNDLE)
check('꺼진 기록 없음 안내', '앱이 꺼진 기록은 없습니다' in BUNDLE)
check('동작 기록은 뒤에서 12000자', 'tr.substring(tr.length - 12000)' in BUNDLE)
check('다리 메서드 그대로', 'fun getLastCrash(): String' in main and 'fun trace(name: String?)' in main)
BUG = block('  (function v189BugWire(){', '  })();')
check('빈 글자일 때만 저장된 오류 없음', "if(!s || !s.replace(/\\s/g, ''))" in BUG)

# ======================================================================
# ⑥ 실제로 돌려 본다 — 밀어 넣은 사진이 attachAiPhoto 로 한 번만 간다
# ======================================================================
print('\n[⑥ quickjs 실행 — jbCamArm → jbCamState → jbFallbackCamShot]')
ctx = quickjs.Context()
ctx.eval("""
var got = [], traces = [];
function attachAiPhoto(f, src){ got.push({ name: String(f && f.name), size: Number(f && f.size) || 0, src: String(src) }); }
function jbTraceJs(n){ traces.push(String(n)); return true; }
var document = {};
var window = {};
/* 웹뷰에 있는 것들만 흉내 낸다 — atob / Uint8Array / File */
function atob(s){
  var T = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/';
  var t = String(s).replace(/[^A-Za-z0-9+/]/g, ''), out = '', i, a, b, c, d;
  for(i = 0; i < t.length; i += 4){
    a = T.indexOf(t.charAt(i)); b = T.indexOf(t.charAt(i + 1));
    c = T.indexOf(t.charAt(i + 2)); d = T.indexOf(t.charAt(i + 3));
    out += String.fromCharCode((a << 2) | (b >> 4));
    if(c >= 0) out += String.fromCharCode(((b & 15) << 4) | (c >> 2));
    if(d >= 0) out += String.fromCharCode(((c & 3) << 6) | d);
  }
  return out;
}
function File(parts, name, opts){
  this.name = String(name || '');
  this.size = (parts && parts[0] && parts[0].length) || 0;
  this.type = (opts && opts.type) || '';
}
""")
FN = V190
FN = FN[FN.find("window.jbPendingCamKind = '';"):]
ctx.eval(FN)

r = ctx.eval("""
(function(){
  var out = {};
  jbCamArm('menu');
  out.state1 = window.jbCamState();
  out.r1 = window.jbFallbackCamShot('data:image/jpeg;base64,/9j/4AAQSkZJRg==', 'menu');
  out.state2 = window.jbCamState();
  out.got1 = got.length;
  out.name1 = got.length ? got[0].name : '';
  out.src1 = got.length ? got[0].src : '';
  out.r2 = window.jbFallbackCamShot('data:image/jpeg;base64,/9j/4AAQSkZJRg==', 'menu');
  out.got2 = got.length;
  jbCamArm('receipt');
  out.bad = window.jbFallbackCamShot('data:image/jpeg', 'receipt');
  out.state3 = window.jbCamState();
  return JSON.stringify(out);
})()
""")
o = json.loads(r)
check('jbCamArm 뒤 menu 로 표시', o['state1'].split('|')[0] == 'menu', o['state1'][:24])
check('밀어 넣으면 ok', o['r1'].startswith('ok'), o['r1'])
check('받은 뒤 표시가 비워진다', o['state2'].split('|')[0] == '', o['state2'])
check('attachAiPhoto 로 한 번 간다', o['got1'] == 1 and o['src1'] == 'camera')
check('파일 이름에 kind', 'cam_menu_' in o['name1'], o['name1'])
check('두 번째는 skip:already', o['r2'] == 'skip:already' and o['got2'] == 1)
check('dataURL 이 아니면 fail:file', o['bad'] == 'fail:file')
check('못 받았으면 표시는 그대로', o['state3'].split('|')[0] == 'receipt')

# ======================================================================
# ⑦ 문법 · 버전 · assets
# ======================================================================
print('\n[⑦ 문법 · 버전 · assets]')
bad = []
for k, b in enumerate(re.findall(r'<script>(.*?)</script>', html, re.S)):
    try:
        esprima.parseScript(b)
    except Exception as e:          # noqa: BLE001
        bad.append('%d:%s' % (k, str(e)[:60]))
check('esprima — 모든 <script>', not bad, ', '.join(bad))
g = open(GRADLE, encoding='utf-8').read() if os.path.exists(GRADLE) else ''
check('versionCode 190+', re.search(r'versionCode\s*=\s*(19[0-9]|2\d\d)\b', g) is not None)  # v191: 190 이후 빌드도 통과
check('versionName 1.9.0+', re.search(r'versionName = "1\.9\.[0-9]+"', g) is not None)
check('화면 버전 표기 1.9.0+', re.search(r'June bee Version 1\.9\.[0-9]+', html) is not None and 'June bee Version 1.8.9' not in html)
if os.path.exists(ASSETS):
    check('assets 동일', open(ASSETS, 'rb').read() == open(path, 'rb').read())
else:
    check('assets 동일', False, 'assets/index.html 없음')

print('\n%d checks · %d failed' % (checks[0], len(fails)))
if fails:
    print('실패:', fails)
    sys.exit(1)
print('v190 검사 통과')
