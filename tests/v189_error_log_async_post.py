# -*- coding: utf-8 -*-
"""v189 검사 — 🍽️ 메뉴판 · 🧾 영수증 사진 확인 뒤 앱 꺼짐(진짜 원인) + 🎤 자동모드 깜빡임 + 🐛 오류 로그 복사

준 제보(2026-12-17)
  ① "v188 깔았는데도 메뉴판·영수증 찍고 확인 누르면 그대로 꺼져요" (샤오미 Redmi · Android 13 / MIUI)
  ② "자동모드 켜면 매 문장마다 마이크 표시와 자동모드 상태가 꺼졌다 켜졌다 반복해요"
  ③ "다시 튕겨도 앱 열어서 버튼만 누르면 정확한 크래시 로그를 전달받을 수 있게" (설정 맨 아래 🐛)

v189 에서 잡은 것
  · ①의 원인 — 앱의 예전 AND.postJson 은 결과가 올 때까지 자바 다리에서 최대 27초를 기다렸고
    (실패하면 재시도 3번 = 최대 80초) 그동안 페이지 자바스크립트가 통째로 멈춰,
    화면 엔진(렌더러)이 시스템에 회수됐다 == 사용자가 보는 "앱이 꺼짐".
    → postJsonAsync(token) + 'postResult' 이벤트로 바꿔 페이지가 한 번도 멈추지 않게 했다.
  · 앱(안드로이드)이 화면 앞에 없을 때 onRenderProcessGone 이 recreate() 를 부르면
    액티비티가 사라진 채로 남았다 → 돌아왔을 때(onResume) 다시 만들게 미룬다.
  · 사진 확인·축소·전달·AI 요청의 각 단계를 filesDir/jb_trace.txt 에 남기고,
    렌더러가 죽은 이유(didCrash·rendererPriorityAtExit)를 last_crash.txt 에 적는다.
    설정 맨 아래 '🐛 최근 오류 로그 복사' 가 그 둘을 클립보드로 준다.
  · ②는 자동 대화에서 읽기가 끝나면 마이크를 1초 쉬지 않고 바로 다시 열고,
    문장 사이 틈에 화면 마이크 표시를 '꺼짐' 으로 내리지 않는다 (켜놓기 '⏳ 준비 중…' 도 새로 누를 때만).

  python3 tests/v189_error_log_async_post.py [index.html 경로]
"""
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


def kblock(start, end):
    i = main.find(start)
    if i < 0:
        return ''
    j = main.find(end, i)
    return main[i:] if j < 0 else main[i:j + len(end)]


print('v189 앱 꺼짐 원인(비동기 POST) · 자동모드 깜빡임 · 오류 로그 복사 —', path)

# ======================================================================
# ① 앱이 꺼지던 진짜 원인 — 페이지(JS)를 멈추게 하던 자바 다리 POST
# ======================================================================
print('\n[① 비동기 POST — 페이지가 멈추지 않는다]')
KPOST = kblock('fun postJsonAsync(', 'fun savePref(')
check('앱에 postJsonAsync 다리', 'fun postJsonAsync(url: String?, headersJson: String?, bodyJson: String?, token: String?)' in main)
check('즉시 돌아간다 (latch 없음)', KPOST and 'CountDownLatch' not in KPOST and 'latch.await' not in KPOST)
check('결과는 postResult 이벤트로', KPOST.count('emit("postResult"') >= 2 and '"token" to t' in KPOST)
check('bad_url 도 반드시 알린다', '"body" to "bad_url"' in KPOST)
check('본문 길이 상한', 'text.length > 400000' in KPOST)
check('동작 기록도 남긴다', 'jbTrace("postAsync "' in KPOST)

POST = block('  /* ==== v189 post-json-async', '  /* ==== /v189 post-json-async ==== */')
check('페이지가 비동기 다리를 고른다', 'br.postJsonAsync(String(url), JSON.stringify(headers || {}),' in POST)
check('3번 스크립트에서 B 를 직접 안 부른다', '!!(B &&' not in POST and 'function jbPostBridge()' in POST)
check('postResult 수신', "window.addEventListener('android:postResult'" in POST and 'function jbPostResult(d){' in POST)
check('2번 스크립트 지역 이름(on·B)을 안 부른다', "  on('postResult'" not in POST)
check('토큰으로 짝을 찾는다', 'jbPostWait[token] = { done: done, timer: timer };' in POST)
check('30초 뒤 풀어 준다 (영원히 안 기다림)', '}, 30000);' in POST)
check('앱이 없으면 예전 다리로', 'return Promise.resolve(aiPostNative(url, headers, bodyText));' in block('  function aiPostNativeAll(', '  function aiPostFetch('))
FETCH = block('  function aiPostFetch(url, headers, bodyText, tries){', '  /* ==== /v152 ai-net ====')
check('실패해도 비동기로 넘어간다', FETCH.count('aiPostNativeAll(url, headers, bodyText)') >= 2)
check('멈추는 자바 다리를 직접 안 부른다', 'var nat' not in FETCH and 'aiPostNative(' not in FETCH)
check('재시도는 그대로 2번', 'left > 0) return aiPostFetch(url, headers, bodyText, left - 1)' in FETCH)

# ======================================================================
# ② 렌더러(화면 엔진)가 죽어도 앱이 사라지지 않는다 + 기록
# ======================================================================
print('\n[② 렌더러 죽음 처리]')
RENDER = kblock('override fun onRenderProcessGone(', 'webView.webChromeClient')
check('이유를 남긴다', 'jbTrace("renderer-gone didCrash="' in RENDER and 'writeRendererCrashLog(crashed, prio)' in RENDER)
check('didCrash · rendererPriorityAtExit', 'detail?.rendererPriorityAtExit()' in RENDER)
check('화면 앞에 없으면 미룬다', 'if (!pageResumed) {' in RENDER and 'rendererDeadPending = true' in RENDER)
check('앞에 있으면 잠깐 뒤 recreate', 'ui.postDelayed({' in RENDER and 'recreate()' in RENDER)
check('onResume 에서 다시 만든다', 'if (rendererDeadPending) {' in kblock('override fun onResume() {', 'private fun syncFloatingBubble'))
check('pageResumed 를 켜고 끈다', 'pageResumed = true' in main and 'pageResumed = false' in main)
RLOG = kblock('private fun writeRendererCrashLog(', 'private fun crashBundleText(')
check('last_crash.txt 에 kind=renderer_gone', 'kind=renderer_gone' in RLOG)
check('그 전 것은 prev 로 밀어 둔다', 'last_crash_prev.txt' in RLOG)
check('꺼지기 직전 동작도 함께', '"--- 최근 동작 ---\\n" + traceText()' in RLOG)
TRACE = kblock('private fun jbTrace(', 'private fun writeRendererCrashLog(')
check('동작 기록 80줄만', 'while (traceLines.size > 80)' in TRACE)
check('파일에도 남긴다', 'File(filesDir, "jb_trace.txt").writeText(traceText())' in TRACE)
check('파일 쓰기는 250ms 에 한 번', 'now - traceFlushedAt < 250L' in TRACE)

# ======================================================================
# ③ 🐛 최근 오류 로그 복사 (설정 맨 아래)
# ======================================================================
print('\n[③ 🐛 최근 오류 로그 복사]')
SET = block('<div class="promodal" id="setModal" hidden>', '<button type="button" class="proclose" id="setCloseBtn">닫기</button>')
check('설정 맨 아래 버튼', 'id="bugLogBtn"' in SET and '🐛 최근 오류 로그 복사' in SET)
check('닫기 버튼 바로 위', 0 < SET.find('bugLogBtn') < SET.find('setCloseBtn')
      and '<!-- ==== /v189 🐛 최근 오류 로그 복사 ==== -->' in SET)
check('작게 (font-size:11.5px)', 'font-size:11.5px' in SET.split('bugLogBtn')[1][:400])
BUG = block('  (function v189BugWire(){', '  })();')
check('getLastCrash 로 읽는다', 'AND.getLastCrash()' in BUG)
check('없으면 저장된 오류 없음', 'bugNoLog' in BUG and '저장된 오류 없음' in BUG)
check('복사는 copyText 다리 우선', 'AND.copyText(s)' in BUG)
check('복사 뒤 안내', 'bugCopied' in BUG)
check('빈 글자는 복사하지 않는다', "if(!s || !s.replace(/\\s/g, ''))" in BUG)
BUNDLE = kblock('private fun crashBundleText()', 'private fun appVersionLabel()')
check('앱: 최근+그 전+동작 기록', '=== 최근 오류 ===' in BUNDLE and '=== 그 전 오류 ===' in BUNDLE and '=== 지금까지 동작 ===' in BUNDLE)
# v190: 오류 파일이 없어도 jb_trace.txt(동작 기록)가 있으면 돌려준다 — 아무 기록도 없을 때만 빈 글자
check('앱: 아무 기록도 없을 때만 빈 글자', 'if (!hasCrash && tr.isBlank()) return ""' in BUNDLE)
check('다리 메서드 getLastCrash', 'fun getLastCrash(): String' in main)
check('다리 메서드 trace', 'fun trace(name: String?)' in main)

# ======================================================================
# ④ 사진이 꺼지기 직전 어디까지 갔는지 남긴다
# ======================================================================
print('\n[④ 사진 단계 기록]')
check('사진이 붙은 순간', "jbTraceJs('photo:' + (src || '?')" in html)
check('줄인 사진 준비', "jbTraceJs('photo:ready '" in html)
check('줄이기 실패', "jbTraceJs('photo:resize-fail')" in html)
check('메뉴판 읽기 시작', "jbTraceJs('menu:run photo='" in html)
check('메뉴판 AI 끝/실패', "jbTraceJs('menu:ai-done '" in html and "jbTraceJs('menu:ai-fail '" in html)
check('영수증 읽기 시작', "jbTraceJs('receipt:run photo='" in html)
check('영수증 AI 끝/실패', "jbTraceJs('receipt:ai-done '" in html and "jbTraceJs('receipt:ai-fail '" in html)
check('파일 전달·카메라 결과 (앱)', 'jbTrace("finishFileChooser "' in main and 'jbTrace("카메라 결과 ok="' in main)
check('onActivityResult 통째로 방어', 'handleActivityResult(requestCode, resultCode, data)' in main and 'private fun handleActivityResult(' in main)
ACT = kblock('override fun onActivityResult(requestCode: Int', 'private fun handleActivityResult(')
check('예외가 나도 앱은 산다', 'catch (t: Throwable)' in ACT and 'finishFileChooser(null)' in ACT)

# ======================================================================
# ⑤ 자동모드 깜빡임 — 틈을 '꺼짐' 으로 내리지 않는다
# ======================================================================
print('\n[⑤ 자동모드 깜빡임]')
GAP = block('    window.jbSrGapBegin = function(ms){', "    on('srEnd', function(){")
check('틈 표시 도우미 (begin/end/active)', 'window.jbSrGapBegin' in GAP and 'window.jbSrGapEnd' in GAP and 'window.jbSrGapActive' in GAP)
SREND = block("    on('srEnd', function(){", '  })();')
check('srEnd 에서 틈 시작', 'window.jbSrGapBegin(1500)' in SREND)
check('자동모드·켜놓기일 때만', 'typeof dialogOn !== \'undefined\' && dialogOn' in SREND and 'lockedListen' in SREND)
check('srStart·srReady 에서 틈 끝', "on('srStart', function(){ try{ if(window.jbSrGapEnd) window.jbSrGapEnd();" in html
      and "on('srReady', function(){ try{ if(window.jbSrGapEnd) window.jbSrGapEnd();" in html)
STATE = block('  function stateOf(w, state){', '  /* ==== /v116 mic-state ==== */')
check('stateOf 가 idle 로 안 내린다', "window.jbSrGapActive()" in STATE and "state = 'listening'" in STATE)
check('자동모드를 끄면 틈도 끝', "window.jbSrGapEnd()" in block('  function stopDialog(){', '  dialogBtn.addEventListener'))
check('켜놓기를 끄면 틈도 끝', "window.jbSrGapEnd()" in block('  function clearMicLock(){', '  function paintHeartbeat()'))
LOCK = block('  function startListen(w, isLocked, keepText){', '  function finishListenTranslation(w){')
check("이어 듣기는 '준비 중' 으로 안 되돌린다", 'if(!keepText) lockPendingLabel(w);' in LOCK and 'else lockLiveLabel(w);' in LOCK)
BEGIN = kblock('private fun beginListen(', 'private fun startListenNow(')
# v195: 손누름(userTap)은 1.1초를 지키도록 갈라졌다 — 자동 대화는 그대로 0ms 로 이어 듣는다
check('자동모드는 읽기 뒤 1초 안 쉰다', ('userTap || (continuing && autoQuiet) -> 0L' in BEGIN)
      or ('continuing && autoQuiet -> 0L' in BEGIN),
      'v192: when 식으로 바뀌어도 자동 대화는 1초를 쉬지 않는다')
check('그 이유를 적어 둔다', 'v189: 자동 대화 모드는 읽기가 끝난 그 자리에서' in BEGIN)

# ======================================================================
# ⑥ 실제로 돌려 본다 — 틈 표시 + getLastCrash 복사 흐름
# ======================================================================
print('\n[⑥ quickjs 실행]')
ctx = quickjs.Context()
GAPFN = GAP[GAP.find('window.jbSrGapBegin'):GAP.find("on('srEnd'")]
ctx.eval('var __w = {};\n' + GAPFN.replace('window.', '__w.'))
res = ctx.eval("""
(function(){
  var out = {};
  __w.jbSrGapBegin(1500);
  out.active1 = __w.jbSrGapActive();
  __w.jbSrGapEnd();
  out.active2 = __w.jbSrGapActive();
  __w.jbSrGapBegin(0);          // 0 이면 1500 으로 넉넉히
  out.active3 = __w.jbSrGapActive();
  return JSON.stringify(out);
})()
""")
import json  # noqa: E402
g = json.loads(res)
check('틈 시작하면 active', g['active1'] is True)
check('틈 끝나면 비활성', g['active2'] is False)
check('0 을 줘도 넉넉히 잡는다', g['active3'] is True)

ctx2 = quickjs.Context()
ctx2.eval("""
var copied = '', toasted = '';
var AND = {
  getLastCrash: function(){ return globalThis.__crash || ''; },
  copyText: function(s){ copied = s; return true; }
};
function toast(m){ toasted = String(m); }
function jbTraceJs(){ return true; }
function v164T(k, dflt){ return String(dflt == null ? '' : dflt); }
var document = { getElementById: function(id){
  if(String(id) !== 'bugLogBtn') return null;
  return { addEventListener: function(ev, fn){ globalThis.__click = fn; } };
} };
""")
ctx2.eval(BUG.replace('  (function v189BugWire(){', '(function v189BugWire(){'))
ctx2.eval("globalThis.__crash = '';")
ctx2.eval("__click();")
res2 = ctx2.eval("JSON.stringify({ copied: copied, toasted: toasted })")
o = json.loads(res2)
check('기록 없으면 복사 안 함', o['copied'] == '' and '저장된 오류 없음' in o['toasted'], o['toasted'])
ctx2.eval("globalThis.__crash = 'kind=renderer_gone\\njava.lang.OutOfMemoryError';")
ctx2.eval("toasted = '';")
ctx2.eval("__click();")
o2 = json.loads(ctx2.eval("JSON.stringify({ copied: copied, toasted: toasted })"))
check('기록 있으면 클립보드로', 'renderer_gone' in o2['copied'] and '복사했어요' in o2['toasted'])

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
check('versionCode 189+', re.search(r'versionCode\s*=\s*(189|19\d)\b', g) is not None)
check('versionName 1.8.9+', re.search(r'versionName = "1\.(8\.9|9\.\d)"', g) is not None)
check('화면 버전 표기 1.8.9+', re.search(r'June bee Version 1\.(8\.9|9\.\d)', html) is not None
      and 'June bee Version 1.8.8' not in html)
if os.path.exists(ASSETS):
    check('assets 동일', open(ASSETS, 'rb').read() == open(path, 'rb').read())
else:
    check('assets 동일', False, 'assets/index.html 없음')

print('\n%d checks · %d failed' % (checks[0], len(fails)))
if fails:
    print('실패:', fails)
    sys.exit(1)
print('v189 검사 통과')
