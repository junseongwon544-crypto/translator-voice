# -*- coding: utf-8 -*-
"""v154 검사 — 🚀 Gemini API 키를 넣어도 일반 번역은 20초 멈추지 않고 바로 구글 번역(초고속).

준 신고(2026-12-16, 화면 녹화)
  "내 Gemini API 키를 넣었더니 · 말하면 '번역 중…'에서 20초씩 그대로 멈춰 있어."

원인
  aiTranslateReady() 가 aiReady() 만 통과하면(키가 있으면 true) 키 검사까지 true 를 내,
  AI_PROXY_TRANSLATE = false 인데도 translateQ 가 빠른 구글 번역(0.3초)을 건너뛰고
  aiTranslateQ(Gemini · 모델 순회 · 재시도 = 15~25초)를 탔다.

v154 에서 고친 것
  aiTranslateReady() 첫 줄에서 정책 플래그를 본다 —  if(!AI_PROXY_TRANSLATE) return false;
  → 정책이 꺼져 있는 동안은 내 키가 저장돼 있어도 일반 음성·텍스트 번역은 AI 를 타지 않고
    곧바로 web() = gtxRace(구글 번역) + 0.35초 ML Kit 경주로 간다.
  (정책을 켜면 예전처럼 Gemini 가 먼저 답한다 — 키/중계가 있을 때만.)

index.html 안의 함수를 그대로 떼어 QuickJS 로 실행한다(가짜 시계·가짜 타이머·가짜 AI/구글 번역).

  python3 tests/fast_translate_key_v154.py [index.html 경로]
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
gradle = open(GRADLE, encoding='utf-8').read()

fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-26s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-26s %s' % (name, detail))


def func_src(src, name):
    i = src.index('function ' + name + '(')
    k = src.index('{', i)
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


# ======================================================================
# ① 구조 — 정책 플래그를 가장 먼저 보고, 키가 있어도 AI 를 타지 않는다
# ======================================================================
print('v154 검사 —', path)

ai_tr = func_src(html, 'aiTranslateReady')
print('\n[① 소스]')
check('policy_flag_declared', 'var AI_PROXY_TRANSLATE = false;' in html,
      'AI_PROXY_TRANSLATE = false (일반 번역은 구글 번역 1순위)')
check('policy_checked_first', 'if(!AI_PROXY_TRANSLATE) return false;' in ai_tr
      and ai_tr.index('if(!AI_PROXY_TRANSLATE) return false;') < ai_tr.index('aiReady()'),
      'aiTranslateReady 첫 줄에서 정책을 본다 (키 검사보다 먼저)')
check('no_key_escape', 'getAiKey' not in ai_tr,
      '키만 있으면 true 가 되는 옛 검사(getAiKey)를 걷어냈다')
check('gate_in_translateQ', 'if(allowAi){\n      if(aiTranslateReady()){' in html,
      'translateQ 는 allowAi 일 때만 aiTranslateReady() 를 본다')
check('fast_web_path', 'var web = function(){ return raceSlowDevice(webTranslateQ(q, from, to), deviceTranslate); };' in html,
      'web() = gtxRace(구글 번역) + 0.35초 ML Kit 경주')
m = re.search(r'var GTX_DEVICE_LANE_MS = (\d+);', html)
check('device_lane_350', bool(m) and int(m.group(1)) == 352, 'GTX_DEVICE_LANE_MS = %s' % (m.group(1) if m else '?'))
m2 = re.search(r'var AI_PROXY_TRANSLATE = (true|false);', html)
policy = (m2.group(1) == 'true') if m2 else None
check('policy_off_now', policy is False, '지금 정책 = %s' % m2.group(1) if m2 else '없음')

# ======================================================================
# ② 실행 — QuickJS 로 진짜 translateQ · aiTranslateReady 를 돌린다
# ======================================================================
HARNESS = r'''
/* ---------------- 가짜 시계 · 타이머 ---------------- */
var __now = 0, __seq = 1, timers = [];
function setTimeout(fn, ms){
  var id = __seq++;
  timers.push({ id: id, fn: fn, due: __now + (ms === undefined ? 0 : ms) });
  return id;
}
function clearTimeout(id){
  for(var i = timers.length - 1; i >= 0; i--){ if(timers[i].id === id) timers.splice(i, 1); }
}
function pendingDelays(){
  var a = [], i;
  for(i = 0; i < timers.length; i++) a.push(timers[i].due - __now);
  a.sort(function(x, y){ return x - y; });
  return a;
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

/* ---------------- 가짜 환경 (앱 · 키 저장소 · 구글 번역 · Gemini) ---------------- */
var navigator = { onLine: true };
var AND = null;                          /* Pro(앱) 아니면 기기 안 번역(ML Kit) 없음 */
var KEY_STORE = { gemini: 'AIzaTESTKEY' };   /* 준이 넣어 둔 내 Gemini 키 */
function getAiProvider(){ return 'gemini'; }
function getAiKey(p){ return KEY_STORE[p || getAiProvider()] || ''; }
function aiHasKey(){ var p = getAiProvider(); return !!getAiKey(p); }
function isProMode(){ return false; }
function langInfo(c){ return { name: c, mm: c }; }
function langDisplayName(c){ return c; }
var gtxCalls = [], mmCalls = [], aiCalls = [], requested = [];
function gtxTranslate(q, from, to){
  gtxCalls.push([q, from, to]);
  return Promise.resolve('GTX:' + q);           /* 구글 번역 = 0.3초 */
}
function mmTranslate(q, from, to){
  mmCalls.push([q, from, to]);
  return Promise.reject(new Error('mm_fail'));
}
function aiTranslateQ(q, from, to){
  aiCalls.push([q, from, to]);
  return new Promise(function(res){ setTimeout(function(){ res('AI:' + q); }, 20000); });  /* Gemini = 20초 */
}
var GTX_DEVICE_LANE_MS = 350;
var res = 'PENDING';
function resetAll(){
  gtxCalls = []; mmCalls = []; aiCalls = []; requested = [];
  __now = 0; timers = []; res = 'PENDING';
}
function ask(q, from, to, allowAi){
  resetAll();
  translateQ(q, from, to, allowAi).then(
    function(t){ res = t; },
    function(e){ res = 'ERR:' + (e && e.message); });
}
'''


def new_ctx():
    ctx = quickjs.Context()
    ctx.eval(HARNESS)
    ctx.eval('var AI_PROXY_TRANSLATE = %s;' % ('true' if policy else 'false'))
    for name in ('aiReady', 'aiTranslateReady', 'raceSlowDevice', 'webTranslateQ', 'translateQ'):
        ctx.eval(func_src(html, name))
    return ctx


def drain(ctx, rounds=60):
    for _ in range(rounds):
        try:
            if not ctx.execute_pending_job():
                return
        except Exception:                     # noqa: BLE001
            return


print('\n[② 키가 저장된 상태 · 정책 꺼짐 — 말하면 바로 구글 번역]')
ctx = new_ctx()
check('ready_needs_key', ctx.eval('aiReady()') is True, '키가 있으니 aiReady() = true')
check('tr_not_ready', ctx.eval('aiTranslateReady()') is False,
      '키가 저장돼 있어도 aiTranslateReady() = false (정책 꺼짐)')
ctx.eval('ask("안녕하세요", "ko", "en", true)')
check('gtx_sync_called', ctx.eval('gtxCalls.length') == 1,
      'translateQ 가 부르자마자 gtxTranslate 호출 (요청 %s개)' % ctx.eval('gtxCalls.length'))
check('ai_not_called_sync', ctx.eval('aiCalls.length') == 0, 'aiTranslateQ 는 부르지 않는다')
check('no_wait_timer', ctx.eval('pendingDelays().length') == 0,
      '기다리는 타이머 %s개 (0.35초 경주도 필요 없다)' % ctx.eval('pendingDelays().length'))
stat = ctx.eval('[__now, gtxCalls.length, aiCalls.length, res]')
drain(ctx)
result = ctx.eval('res')
check('run_gtx_result', result == 'GTX:안녕하세요', '결과 = %s' % result)
check('run_instant', ctx.eval('__now') == 0, '걸린 시간 0ms (예전 20,000ms)')
check('run_no_ai', ctx.eval('aiCalls.length') == 0, 'aiCalls = %s' % ctx.eval('aiCalls.length'))
check('run_single_web', ctx.eval('gtxCalls.length') == 1, 'gtxCalls = %s' % ctx.eval('gtxCalls.length'))

print('\n[③ 정책을 켜면 (AI_PROXY_TRANSLATE = true) 예전처럼 Gemini 가 먼저]')
ctx.eval('AI_PROXY_TRANSLATE = true;')
check('pol_ready', ctx.eval('aiTranslateReady()') is True, '정책 켜짐 + 키 → true')
ctx.eval('ask("어디예요?", "ko", "en", true)')
check('pol_ai_sync', ctx.eval('aiCalls.length') == 1, 'aiTranslateQ 호출 (aiCalls %s)' % ctx.eval('aiCalls.length'))
check('pol_gtx_not_sync', ctx.eval('gtxCalls.length') == 0, 'gtxTranslate 는 아직 (AI 기다리는 중)')
drain(ctx)
ctx.eval('advance(20000);')
drain(ctx)
check('pol_ai_result', ctx.eval('res') == 'AI:어디예요?', 'AI 결과 = %s' % ctx.eval('res'))

print('\n[④ 키가 없으면 — 정책과 상관없이 구글 번역]')
ctx.eval('AI_PROXY_TRANSLATE = false; KEY_STORE.gemini = "";')
check('nokey_ready', ctx.eval('aiReady()') is False, 'aiReady() = false')
check('nokey_tr_ready', ctx.eval('aiTranslateReady()') is False, 'aiTranslateReady() = false')
ctx.eval('ask("감사합니다", "ko", "en", true)')
drain(ctx)
check('nokey_result', ctx.eval('res') == 'GTX:감사합니다', '결과 = %s' % ctx.eval('res'))
check('nokey_no_ai', ctx.eval('aiCalls.length') == 0, 'aiCalls = 0')

print('\n[⑤ 화면 문구 번역(allowAi 없음) · 오프라인 — AI 를 타지 않는다]')
ctx.eval('KEY_STORE.gemini = "AIzaTESTKEY"; AI_PROXY_TRANSLATE = true;')
ctx.eval('ask("설정", "ko", "en", false)')
drain(ctx)
check('noallow_result', ctx.eval('res') == 'GTX:설정', 'allowAi 없음 → 결과 = %s' % ctx.eval('res'))
check('noallow_no_ai', ctx.eval('aiCalls.length') == 0, 'aiCalls = 0 (키가 있어도)')
ctx.eval('navigator.onLine = false;')
check('offline_tr_ready', ctx.eval('aiTranslateReady()') is False, '오프라인 → aiTranslateReady() = false')
ctx.eval('ask("안녕", "ko", "en", true)')
drain(ctx)
check('offline_no_ai', ctx.eval('aiCalls.length') == 0, '오프라인 aiCalls = 0 (구글 번역으로)')
ctx.eval('navigator.onLine = true;')

# ======================================================================
# ⑥ 버전 · 파일 · 문법
# ======================================================================
print('\n[⑥ 버전 · 파일 · 문법]')
check('ver_code', 'versionCode = 184' in gradle, 'versionCode 155')
check('ver_name', 'versionName = "1.8.4"' in gradle, 'versionName 1.5.5')
check('ver_footer', 'June bee Version 1.8.4' in html, '하단 June bee Version 1.8.4')
check('same_asset', os.path.exists(ASSETS) and open(ASSETS, 'rb').read() == open(path, 'rb').read(),
      'index.html == assets/index.html')
scripts = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
bad = 0
for b in scripts:
    try:
        esprima.parseScript(b)
    except Exception:
        bad += 1
check('esprima', bad == 0, '스크립트 %d블록 문법 통과' % len(scripts))

print('')
if fails:
    print('실패 %d / %d — %s' % (len(fails), checks[0], ', '.join(fails)))
    sys.exit(1)
print('모두 통과 (%d개)' % checks[0])
