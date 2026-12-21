# -*- coding: utf-8 -*-
"""v183 검사 — ① 아래칸 번역을 위에서 '읽는 중'일 때 🔒 켜놓기로 넘어가면 스피커 잔향(에코)을 다시 받아 적던 문제
            ② 🐝 PRO 동그라미 버튼이 헤더 📢 옆이 아니라 오프라인팩 버튼 위에 떠 있던 문제

준 신고(2026-12-17 화면 녹화 1000031904-d9e51ca9…mp4)
  · \"In winter, it's also buns\" 를 읽는 중에 위쪽 🔒 켜놓기를 누르면 250ms 뒤 마이크가 열려
    방금 스피커에서 나온 영어 꼬리를 \"in winter is Obama\" 로 다시 받아 적었다.
  · 맨 위 줄에서 🐝 PRO 동그라미가 📢 옆이 아니라 📥 오프라인팩 버튼 위에 겹쳐 떠 있었다.

  v183 이 한 일
   ① V177_STOP_GAP_MS 250 → 650ms — 손으로 읽기를 끊어도 스피커/블루투스 잔향이 완전히 사라진 뒤에 마이크를 연다
   ② v177NoteSpeakStopped / v177StopSpeakForListen 이 방금 읽던 문장(v177SpokeText)을 지우지 않고,
      끊은 순간을 에코 기준 시각(v177SpokeEndAt · v183StopAt)으로 다시 잡는다
      → 그 뒤 3.5초 안에 들어온 잔향은 v180IsTtsEcho · Kotlin ttsEchoCheck 가 번역·읽기 없이 버린다
      → 손으로 끊은 직후 1.8초는 유사도 기준을 70% → 60% 로 넓힌다 (\"inwinterisobama\" ≈ 0.63)
   ③ #v178FloatBtn 은 .brandline 안 📢 바로 앞의 인라인 플렉스 — position:static · top/left/right/bottom/inset:auto
      · z-index:auto 로 못 박아 다른 버튼(오프라인팩) 위로 떠오를 수 없게 했다
   ④ 다른 앱 위에 뜨는 🐝 플로팅 아이콘(FloatingBubbleService)의 첫 자리를 dp(10)·dp(140) → 화면 42% 높이로 내리고,
      끌어다 놓은 자리를 기억한다 (헤더·버튼을 가리지 않게)
   ⑤ versionCode 183 / versionName 1.8.4 · 3파일 동일 · 문법

  python3 tests/v183_lock_echo_header.py [index.html 경로]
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
GRADLE = open(os.path.join(ROOT, 'android', 'app', 'build.gradle.kts'), encoding='utf-8').read()
KT_PATH = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon',
                       'translatorvoice', 'FloatingBubbleService.kt')
BUBBLE = open(KT_PATH, encoding='utf-8').read()
CSS = html[html.index('<style>'):html.index('</style>')]

fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-40s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-40s %s' % (name, detail))


def block(a, b, src=None, start=0):
    src = html if src is None else src
    i = src.find(a, start)
    if i < 0:
        return ''
    j = src.find(b, i)
    if j < 0:
        return src[i:]
    return src[i:j + len(b)]


def func_src(src, name):
    i = src.find('function ' + name + '(')
    if i < 0:
        return ''
    j = src.find('{', i)
    depth, k, in_str = 0, j, None
    while k < len(src):
        c = src[k]
        if in_str:
            if c == '\\':
                k += 2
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
                return src[i:k + 1]
        k += 1
    return ''


LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']


def dict_line(key):
    m = re.search(r'\n    ' + re.escape(key) + r':\{(.*?)\},\n', html, re.S)
    return m.group(1) if m else ''


def langs_of(key):
    body = dict_line(key)
    out = {}
    for L in LANGS:
        mm = re.search(r"(?:^|, )%s:'((?:[^'\\\n]|\\.)*)'" % L, body)
        out[L] = mm.group(1) if mm else ''
    return out


BRAND = block('<div class="brandline">', '<div class="topacts">')
V177_BLOCK = html[html.find('/* ==== v177 auto-ptt-echo'):html.find('/* ==== /v177 auto-ptt-echo ==== */')]
CLEAN = block('/* ==== v118 speech-clean helpers', '/* ==== /v118 speech-clean helpers ==== */')

# v194: 650 → 900 (읽던 중에 🔒 켜놓기를 누르면 스피커 배출이 더 길다) — 페이지 값에서 읽는다
_gm = re.search(r'var V177_STOP_GAP_MS = (\d+);', html)
STOP_GAP = int(_gm.group(1)) if _gm else 900
STOP_ECHO_MS = 1800
STOP_SIM = 0.60

print('v183 검사 —', path)

# ======================================================================
# ① 손으로 읽기를 끊었을 때 — 650ms 잔향 대기 + 에코 후보 유지
# ======================================================================
print('\n[① 🔒 켜놓기 전환 시 스피커 잔향 차단]')
check('gap_650', 'var V177_STOP_GAP_MS = %d;' % STOP_GAP in html,
      'V177_STOP_GAP_MS = %dms (v194: 650 → 900)' % STOP_GAP)
STOPFN = func_src(html, 'v177NoteSpeakStopped')
check('stop_keeps_text', STOPFN != '' and 'v177SpokeText = ' not in STOPFN,
      '방금 읽던 문장(v177SpokeText)을 지우지 않는다')
check('stop_sets_end_at', 'v177SpokeEndAt = v177Now();' in STOPFN,
      '끊은 순간을 에코 기준 시각으로 다시 잡는다')
check('stop_sets_stop_at', 'v183StopAt' in STOPFN and 'V177_STOP_GAP_MS' in STOPFN,
      'v183StopAt + 650ms 잔향 대기')
LISTENFN = func_src(html, 'v177StopSpeakForListen')
check('listen_keeps_text', 'v177SpokeText = ' not in LISTENFN, 'stopSpeakForListen 도 문장을 지우지 않는다')
check('listen_notes_stop', 'v177NoteSpeakStopped()' in LISTENFN, '읽기를 끊고 잔향 대기를 건다')
check('stop_consts', 'var V183_STOP_ECHO_MS = %d;' % STOP_ECHO_MS in html
      and 'var V183_STOP_SIM = 0.60;' in html, '끊은 뒤 1.8초 · 60%')
ECHOFN = func_src(html, 'v180IsTtsEcho')
check('echo_fn_wider', 'v183StopAt >= 0' in ECHOFN and 'V183_STOP_ECHO_MS' in ECHOFN
      and 'V183_STOP_SIM' in ECHOFN, '끊은 직후엔 60%까지만 닮아도 잔향')
check('echo_fn_keeps_70', 'V180_ECHO_SIM' in ECHOFN and 'var V180_ECHO_MS = 6000;' in html,
      '평소(3.5초) 는 70% 그대로')
check('defer_uses_gap', 'if(!(wait > 0)) wait = V177_STOP_GAP_MS;' in func_src(html, 'v177DeferStart')
      and 'if(!(wait > 0)) wait = V177_STOP_GAP_MS;' in func_src(html, 'v177DeferDialog'),
      '미뤄 둔 듣기 시작도 650ms 를 쓴다')

# ----------------------------------------------------------------------
print('\n[① 실행 검사 (quickjs) — 녹화 속 그 문장]')
HARNESS = r'''
var __now = 0, __seq = 1, timers = [], intervals = [];
Date.now = function(){ return __now; };
function setTimeout(fn, ms){
  var id = __seq++;
  timers.push({ id:id, fn:fn, ms:(ms === undefined ? 0 : ms), due:__now + (ms === undefined ? 0 : ms) });
  return id;
}
function clearTimeout(id){
  for(var i = timers.length - 1; i >= 0; i--){ if(timers[i].id === id) timers.splice(i, 1); }
}
function setInterval(fn, ms){ var id = __seq++; intervals.push({ id:id, fn:fn, ms:ms }); return id; }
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
var document = {
  hidden: false,
  body: { children: [] },
  addEventListener: function(){},
  querySelector: function(){ return null; }
};
var window = { addEventListener: function(){} };
var toasts = [];
function toast(m){ toasts.push(String(m)); return true; }
function fakeBtn(){
  var b = { _h: {}, addEventListener: function(ev, fn){ (b._h[ev] = b._h[ev] || []).push(fn); } };
  b.click = function(){};
  return b;
}
var dialogOn = false, dialogBtn = fakeBtn(), SR = function(){};
var jbRequirePro = function(){ return true; };
var speaking = false, jbSpeakBusy = 0;
function jbSpeakOn(){ return jbSpeakBusy > 0 || speaking; }
var stopSpeakCount = 0;
function stopSpeak(){ stopSpeakCount++; speaking = false; jbSpeakBusy = 0; }
function stopDialog(){ dialogOn = false; }
function dialogStart(){}
function dialogLabel(){}
function getDialogPair(){ return ['ko', 'en']; }
var listenLang = 'ko', srNotAllowedRetry = 0, dialogFinalizing = false, gatherTxt = '', interimBuf = '';
function clearDialogSilence(){}
function stateOf(){}
var listenCalls = [];
function startListen(w, lock, keep){ listenCalls.push([w, !!lock, !!keep]); }
var lockedListen = false, which = null, heard = false, listening = false;
var holdActive = false, pointerHolding = false, holdWhich = null;
var __bt = false;
var AND = {
  sr: true,
  isBluetoothEnabled: function(){ return __bt; },
  setAutoQuiet: function(){}
};
'''

BODY = r'''
var J = window.jb177;
var r = {};
function t(k, v){ r[k] = v; }
var SAID = "In winter, it's also buns";
/* 읽는 중에 위쪽 🔒 켜놓기를 누른 순간 */
J.noteSpeakStart(SAID);
speaking = true;
t('stop_returns', J.stopSpeakForListen() === true);
t('gap_left', J.leftMs());
t('blocked_now', J.blocked());
t('text_kept', J.state().spokeText);
t('end_at', J.spokeEndAt());
t('stop_at', (typeof J.stopAt === 'function') ? J.stopAt() : null);
/* 방금 스피커에서 나온 영어 꼬리가 마이크로 되돌아온 것 (녹화 속 "in winter is Obama") */
t('echo_tail', J.isTtsEcho('in winter is Obama'));
t('echo_same', J.isTtsEcho("In winter, it's also buns"));
t('echo_other', J.isTtsEcho('where is the station'));
t('echo_short', J.isTtsEcho('네'));
/* 650ms 가 지나면 마이크가 열린다 — 그래도 그 문장은 아직 에코 후보 */
advance(GAP_MINUS_ONE);
t('still_blocked_649', J.blocked());
advance(2);
t('free_651', J.blocked());
t('echo_after_open', J.isTtsEcho('in winter is Obama'));
/* 1.8초가 지나면 넓힌 기준은 끝난다 (평소 70% 로 돌아간다) */
advance(2000);
t('echo_late', J.isTtsEcho('in winter is Obama'));
t('stop_speak_called', stopSpeakCount);
t('mic_opened_once', listenCalls.length);
JSON.stringify(r);
'''

JS = HARNESS + '\n' + CLEAN + '\n' + V177_BLOCK + '\n' + BODY.replace('GAP_MINUS_ONE', str(STOP_GAP - 1))
res = json.loads(quickjs.Context().eval(JS))

check('run_stop_returns', res['stop_returns'] is True, '읽기를 끊었다')
check('run_gap', res['gap_left'] == STOP_GAP, '남은 잔향 %sms' % res['gap_left'])
check('run_blocked', res['blocked_now'] is True, '끊은 직후엔 마이크를 열지 않는다')
check('run_text_kept', res['text_kept'] == "In winter, it's also buns",
      '읽던 문장이 그대로 남는다')
check('run_end_at', res['end_at'] == 0, '끊은 순간(0ms)이 에코 기준 시각')
check('run_stop_at', res['stop_at'] == 0, 'v183StopAt 기록')
check('run_echo_tail', res['echo_tail'] is True, '"in winter is Obama" = 잔향으로 버린다')
check('run_echo_same', res['echo_same'] is True, '같은 문장 = 잔향')
check('run_echo_other', res['echo_other'] is False, '다른 말은 통과')
check('run_echo_short', res['echo_short'] is False, '"네" 같은 짧은 대답은 살린다')
check('run_649', res['still_blocked_649'] is True, '%dms 에는 아직 잔향 대기' % (STOP_GAP - 1))
check('run_651', res['free_651'] is False, '%dms 에 마이크가 열린다' % (STOP_GAP + 1))
check('run_echo_after_open', res['echo_after_open'] is True,
      '마이크가 열린 뒤 들어온 잔향도 아직 버린다')
check('run_echo_late', res['echo_late'] is False, '1.8초가 지나면 평소 70% 기준')
check('run_stop_called', res['stop_speak_called'] == 1, '읽기를 한 번 끊었다')

# ======================================================================
# ② 🐝 PRO 동그라미 — 헤더 📢 바로 앞, 다른 버튼 위로 뜨지 않는다
# ======================================================================
print('\n[② 🐝 PRO 버튼 자리]')
check('mk_in_header', 'id="v178FloatBtn"' in BRAND and 'id="topNoticeBtn"' in BRAND, '헤더(.brandline) 안')
check('mk_before_notice', 0 <= BRAND.find('id="v178FloatBtn"') < BRAND.find('id="topNoticeBtn"'),
      '📢 바로 앞')
check('mk_after_taxi', BRAND.find('id="topTaxiBtn"') < BRAND.find('id="v178FloatBtn"'),
      '🚕 택시 다음')
check('mk_one_only', html.count('id="v178FloatBtn"') == 1, '버튼은 하나')
RULE = ''
for mm in re.finditer(r'#v178FloatBtn\{[^}]*\}', CSS):
    if 'box-sizing' in mm.group(0):
        RULE = mm.group(0)
check('css_inline_flex', 'display:inline-flex' in RULE, '인라인 플렉스 (줄 안에서 흐른다)')
check('css_static', 'position:static!important' in RULE and '#v178FloatBtn{position:fixed' not in CSS
      and '#v178FloatBtn {position:fixed' not in CSS, 'fixed 자리 없음')
for prop in ['top:auto', 'left:auto', 'right:auto', 'bottom:auto', 'inset:auto', 'z-index:auto']:
    check('css_' + prop.split(':')[0], prop + '!important' in RULE, prop + ' 로 잔여 속성 제거')
check('css_nowrap', 'flex-wrap:nowrap' in block('.brandline{', '}', CSS), '한 줄 고정')
# v184: 📱 위젯 버튼이 🐝 PRO 바로 앞에 들어와 오른쪽 정렬의 첫 칸을 맡는다
check('css_tail', '.brandline > #v184WidgetBtn{margin-left:auto}' in CSS
      and '.brandline > #v178FloatBtn{margin-left:0}' in CSS
      and '.brandline > #v178FloatBtn{flex:0 0 auto' in CSS,
      'v184: 📱 위젯 → 🐝 PRO → 📢 오른쪽 묶음')
check('mk_widget_before_bee', 0 <= BRAND.find('id="v184WidgetBtn"') < BRAND.find('id="v178FloatBtn"'),
      'v184: 📱 위젯이 🐝 PRO 바로 앞')
check('js_no_fixed', ".style.position = 'fixed'" not in V177_BLOCK
      and "style.position='fixed'" not in V177_BLOCK
      and "style.position = 'fixed'" not in block('function v178FloatPaint(', 'function v178FloatToggle(', html),
      'JS 로 fixed 를 다시 넣지 않는다')

# ----------------------------------------------------------------------
print('\n[② 다른 앱 위 플로팅 아이콘 첫 자리 — 헤더·버튼을 가리지 않게]')
check('kt_no_old_spot', 'p.x = dp(10)\n            p.y = dp(140)' not in BUBBLE, '예전 dp(10)·dp(140) 기본값 제거')
check('kt_remember', 'floatSavePos(p.x, p.y)' in BUBBLE and '"jb_float_prefs"' in BUBBLE,
      '끌어다 놓은 자리를 기억한다')
check('kt_restore', 'floatStartX(size)' in BUBBLE and 'floatStartY(size)' in BUBBLE,
      '기억한 자리에 다시 띄운다')
check('kt_default_mid', '0.42f' in BUBBLE, '첫 자리 = 화면 42% 높이 (헤더 아래)')
check('kt_clamp', 'coerceIn(0, (screenW - size).coerceAtLeast(0))' in BUBBLE
      and 'coerceIn(0, (screenH - size).coerceAtLeast(0))' in BUBBLE, '화면 안으로 가둔다')
check('kt_save_on_drop', BUBBLE.find('floatSavePos(p.x, p.y)') > BUBBLE.find('if (out || dropInsideClose)'),
      '놓았을 때(끄기 전) 저장')

# ======================================================================
# ③ 버전 · 파일 · 문법
# ======================================================================
print('\n[③ 버전 · 파일 · 문법]')
check('ver_code', 'versionCode = 184' in GRADLE, 'versionCode 183')
check('ver_name', 'versionName = "1.8.4"' in GRADLE, 'versionName 1.8.4')
check('ver_footer', 'June bee Version 1.8.4' in html, '푸터 1.8.4')
check('ver_aitrip', 'id="aiTripVer">June bee Version 1.8.4<' in html, '여행비서 버전 표기')
d = langs_of('appVersion')
check('ver_dict', all(d[L] == 'June bee Version 1.8.4' for L in LANGS), 'appVersion 7개 국어')
check('assets_same', open(ASSETS, 'rb').read() == open(path, 'rb').read(), 'assets/index.html 과 바이트 동일')
ok = 0
try:
    for src in re.findall(r'<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>', html, re.S):
        if src.strip():
            esprima.parseScript(src, {'tolerant': False})
            ok += 1
except Exception as e:
    ok = -1
    print('   ', e)
check('esprima', ok > 0, 'script %d블록 문법 통과' % ok)

print('\n%d개 검사 · 실패 %d' % (checks[0], len(fails)))
if fails:
    print('실패:', ', '.join(fails))
    sys.exit(1)
print('v183 통과')
