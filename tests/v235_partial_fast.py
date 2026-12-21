# -*- coding: utf-8 -*-
"""v235 검사 — 받아쓰기(조각) 글씨가 화면에 더 빨리 뜨는지

준 요청(2026-12-19): "내가 말할 때 번역기에 받아쓰는 글씨 속도를 조금 더 빨리 맞춰 줄 수 없어?"

  · 소리 → Deepgram: 20ms(320샘플, 16kHz) 프레임을 읽는 즉시 WebSocket 으로 보낸다 (40~60ms 보다 더 촘촘하다)
  · Deepgram → 화면: interim_results=true · 결과 JSON 을 받은 그 스레드에서 곧바로 onPartial → srPartial (대기·타이머 없음)
  · 화면: 조각이 오면 원문 칸(input.value)에 그 자리에서 찍는다 (디바운스 없음)
          autoGrow()(입력칸 높이 재계산 = 레이아웃)만 90ms 에 한 번으로 모아, 글씨가 그려지기 전에 레이아웃이 끼어들지 않게 한다

  python3 tests/v235_partial_fast.py [index.html 경로]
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
JAVA = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice')


def kt(name):
    p = os.path.join(JAVA, name)
    return open(p, encoding='utf-8').read() if os.path.exists(p) else ''


DG_KT = kt('DeepgramSpeech.kt')
MAIN_KT = kt('MainActivity.kt')
checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-98s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-98s %s' % (name, detail))


def func_src(src, name):
    i = src.find('function ' + name + '(')
    if i < 0:
        return ''
    k = src.find('{', i)
    depth, j, in_str = 0, k, None
    while j < len(src):
        c = src[j]
        if in_str:
            if c == '\\':
                j += 2
                continue
            if c == in_str:
                in_str = None
        elif c in '\'"`':
            in_str = c
        elif c == '{':
            depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0:
                return src[i:j + 1]
        j += 1
    raise SystemExit('unbalanced: ' + name)


def grab(a, b):
    i = html.find(a)
    if i < 0:
        return ''
    j = html.find(b, i + len(a))
    return html[i:j + len(b)] if j >= 0 else html[i:]


print('v235 받아쓰기 속도 검사 —', path)

# ======================================================================
print('\n[① 소리 → Deepgram — 20ms 프레임 즉시 전송 · interim_results]')
# ======================================================================
check('DeepgramSpeech — 16kHz · 20ms(320샘플) 프레임 (요청한 40~60ms 보다 더 촘촘하다)',
      re.search(r'private const val SAMPLE_RATE = 16000\b', DG_KT) is not None
      and re.search(r'private const val FRAME = 320\b', DG_KT) is not None)
check('DeepgramSpeech — 읽는 즉시 linear16 바이너리로 send (모아 두지 않는다)',
      'val n = try {' in DG_KT
      and 'rec.read(shorts, 0, FRAME)' in DG_KT
      and 'for (st in streams) sendAudio(s, st, bytes)' in DG_KT)
check('DeepgramSpeech — 소켓이 열려 있으면 큐에 넣지 않고 그 자리에서 ws.send',
      'if (st.socketOpen && ws != null && st.pending.isEmpty()) {' in DG_KT
      and 'if (!ws.send(bytes.toByteString())) streamFail(s, st, "deepgram-ws", "send_failed")' in DG_KT)
check('DeepgramSpeech — streamUrl 에 interim_results=true (부분 결과)',
      'interim_results=true' in DG_KT)
check('DeepgramSpeech — 부분 결과는 받은 그 자리에서 onPartial (Thread.sleep·타이머 없음)',
      's.callback.onPartial(p)' in DG_KT
      and 'Thread.sleep' not in grab('    private fun handleResults(', '    private inner class StreamListener('))
check('MainActivity — onPartial → emit("srPartial") 즉시 (지연·버퍼 없음)',
      'override fun onPartial(text: String)' in MAIN_KT and 'emit("srPartial", "text" to text)' in MAIN_KT)
check('MainActivity — emit 은 ui.post 안에서 바로 evaluateJavascript (배치·지연 없음)',
      'webView.evaluateJavascript(\n                    "window.__android&&window.__android._emit(${JSONObject.quote(json)})"' in MAIN_KT)

# ======================================================================
print('\n[② 화면 — 조각은 그 자리에서 원문 칸에 · 레이아웃(autoGrow)만 90ms 에 한 번]')
# ======================================================================
check('autoGrow throttle 블록 존재 (v235AutoGrowSoon · 90ms · 마지막 조각은 타이머로 한 번 더)',
      'function v235AutoGrowSoon()' in html and 'V235_GROW_MS' not in html
      and re.search(r'\(now - v235GrowLast\) >= 90', html) is not None
      and 'v235GrowTimer = setTimeout(function(){' in html)
sl = func_src(html, 'startListen')
onres = grab('      r.onresult = function(ev){\n        if(recog !== r) return;', '      r.onerror = function(ev){')
check('startListen 조각 처리 — input.value 를 먼저 찍고, autoGrow 는 v235AutoGrowSoon 으로',
      "input.value = curTxt;" in onres
      and onres.find('input.value = curTxt;') < onres.find('v235AutoGrowSoon')
      and 'v235AutoGrowSoon()' in onres and 'pristine = false; autoGrow();' not in onres)
check('자동 대화 모드 조각도 같은 방식 (input.value 먼저 · v235AutoGrowSoon)',
      'v235AutoGrowSoon' in grab('      r.onresult = function(ev){\n        if(recog !== r) return;\n        try{ if(typeof v222BgmDuckTouch', '      r.onerror = function(ev){'))
check('이어폰 모드 조각(v221ShowInterim)도 글씨 먼저 · 높이 재계산은 모아서',
      'v235AutoGrowSoon' in func_src(html, 'v221ShowInterim'))
check('조각 표시에 디바운스·지연 없음 (onresult 안에 setTimeout 으로 input.value 를 미루지 않는다)',
      re.search(r'setTimeout\([^)]*input\.value', onres) is None)
blocks_js = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js = True
for bi, b in enumerate(blocks_js):
    try:
        esprima.parseScript(b)
    except Exception as e:
        ok_js = False
        print('     esprima block %d:' % bi, str(e)[:160])
check('esprima — 모든 <script>', ok_js, '스크립트 %d블록' % len(blocks_js))

# ======================================================================
print('\n[③ quickjs — autoGrow 는 90ms 에 한 번, 마지막 조각은 따라잡는다]')
# ======================================================================
HARNESS = r'''
var __now = 0, __seq = 1, timers = [];
function setTimeout(fn, ms){
  var id = __seq++;
  timers.push({ id: id, fn: fn, ms: (ms === undefined ? 0 : ms), due: __now + (ms === undefined ? 0 : ms) });
  return id;
}
function clearTimeout(id){
  for(var i = timers.length - 1; i >= 0; i--){ if(timers[i].id === id) timers.splice(i, 1); }
}
function advance(ms){
  var target = __now + ms;
  for(;;){
    var best = -1;
    for(var i = 0; i < timers.length; i++){
      if(timers[i].due <= target && (best < 0 || timers[i].due < timers[best].due)) best = i;
    }
    if(best < 0) break;
    var job = timers.splice(best, 1)[0];
    __now = job.due;
    job.fn();
  }
  __now = target;
  return __now;
}
var Date = { now: function(){ return __now; } };
var grows = [];
function autoGrow(){ grows.push(__now); }
'''

TESTS = r'''
/* 첫 조각 — 바로 높이를 맞춘다 */
v235AutoGrowSoon();
t('first', grows.slice());
/* 90ms 안에 더 오는 조각 — 레이아웃은 미룬다 (글씨는 이미 찍혀 있다) */
advance(20); v235AutoGrowSoon();
advance(20); v235AutoGrowSoon();
t('burst', grows.slice());
t('pending', timers.length);
/* 마지막 조각을 따라잡는다 */
advance(90);
t('after', grows.slice());
t('pending2', timers.length);
/* 90ms 가 지난 뒤의 조각은 다시 바로 */
advance(200); v235AutoGrowSoon();
t('later', grows.slice());
JSON.stringify(r);
'''

WIRING = grab('  /* ==== v235 auto-grow throttle', '/* ==== /v235 auto-grow throttle ==== */')
js = HARNESS + '\nvar r = {}, __out = {};\nfunction t(k, v){ r[k] = v; }\n' + WIRING + '\n' + TESTS
ctx = quickjs.Context()
try:
    got = json.loads(ctx.eval(js))
except Exception as e:
    print('quickjs 실행 실패:', e)
    sys.exit(1)

check('첫 조각은 바로 레이아웃 (0ms)', got.get('first') == [0], repr(got.get('first')))
check('90ms 안에 몰려온 조각은 레이아웃을 미룬다 (한 번만)', got.get('burst') == [0], repr(got.get('burst')))
check('미뤄 둔 타이머는 하나', got.get('pending') == 1, repr(got.get('pending')))
check('마지막 조각은 그 조각 + 90ms 에 따라잡는다', got.get('after') == [0, 110], repr(got.get('after')))
check('따라잡은 뒤 타이머 없음', got.get('pending2') == 0, repr(got.get('pending2')))
check('90ms 가 지난 조각은 다시 바로', got.get('later') == [0, 110, 330], repr(got.get('later')))

print('\n' + '=' * 74)
print('%d개 검사 · 실패 %d개' % (checks[0], len(fails)))
if fails:
    print('실패 목록:')
    for f in fails:
        print('  -', f)
    sys.exit(1)
print('v235 받아쓰기 속도 검사 통과 ✅')
