# -*- coding: utf-8 -*-
"""v116 검사 — 🔒 켜놓기로 들을 때 마이크 버튼이 같이 눌린 것처럼 보이지 않는지,
그리고 켜놓기 대기속도(#waitSel / #waitSel2)가 자동 대화 모드의 무음 대기시간에도 쓰이는지.

index.html 안의 블록을 그대로 떼어 QuickJS 로 실행한다.
  1) v116 mic-paint helpers : micPaintMode / dialogWaitMs
  2) v116 mic-state        : idleLabel / stateOf (가짜 DOM 으로 위·아래 패널 모두 확인)
  3) 자동 대화 모드 배선   : 진짜 getDialogPair / dialogSilenceMs / armGatherTimer /
                            dialogStart / syncWaitNow 를 가짜 타이머·가짜 인식기로 돌려
                            #waitSel 값이 실제로 Whisper 무음시간·문장 마감 타이머에 가는지 본다
그리고 코드가 그 함수들을 실제로 쓰는지(정적 검사)도 함께 본다.

  python3 tests/mic_v116.py [index.html 경로]
"""
import json
import os
import re
import sys

import quickjs

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT = os.path.join(HERE, os.pardir, 'index.html')
path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT
html = open(path, encoding='utf-8').read()
try:
    import v290_testlib as _v290tl
    html = _v290tl.inline_modules(html)
except Exception:
    pass


def grab(tag):
    start = html.index('/* ==== v116 ' + tag)
    end = html.index('/* ==== /v116 ' + tag)
    end = html.index('*/', end) + 2
    return html[start:end]


def grab122():
    # v122 블록(자동 대화 모드 문장 확정 대기) — dialogStart 가 이 블록의 함수·변수를 쓴다
    start = html.index('/* ==== v122 dialog silence')
    end = html.index('/* ==== /v122 dialog silence')
    end = html.index('*/', end) + 2
    return html[start:end]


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


paint_block = grab('mic-paint helpers')
state_block = grab('mic-state')

HARNESS = r'''
/* ==== v164 시험 도우미 — 이 시험은 화면 언어 사전(V160_T)을 넣지 않는다.
   실제 코드와 같은 폴백으로 한국어 기본값을 그대로 돌려준다 (v160T 가 있으면 그걸 쓴다) ==== */
function v164T(k, d){ try{ if(typeof v160T === 'function') return v160T(k, d); }catch(e){} return (d == null) ? String(k) : d; }
function v164F(k, v, d){ try{ if(typeof v160F === 'function') return v160F(k, v, d); }catch(e){} return (d == null) ? String(k) : d; }
function v164Online(){ return true; }
function v164OfflineText(){ return v164T('netOffline', '인터넷 연결을 확인해 주세요'); }
function v164OfflineToast(){ return v164OfflineText(); }

function fakeBtn(){
  var cls = {};
  return {
    classList: {
      add: function(c){ cls[c] = true; },
      remove: function(){ for(var i=0;i<arguments.length;i++) delete cls[arguments[i]]; }
    },
    has: function(c){ return !!cls[c]; }
  };
}
var micBtn = fakeBtn(), mic2 = fakeBtn();
var micLabel = { textContent: '누르고 말하기' }, mic2Label = { textContent: '누르고 말하기' };
var lockedListen = false;

var r = {};
function t(name, got){ r[name] = got; }

/* ---------- ① 순수 함수 ---------- */
t('mode_locked_listening', micPaintMode(true, 'listening'));
t('mode_locked_holding',   micPaintMode(true, 'holding'));
t('mode_locked_idle',      micPaintMode(true, 'idle'));
t('mode_held_listening',   micPaintMode(false, 'listening'));
t('mode_held_holding',     micPaintMode(false, 'holding'));
t('mode_plain_idle',       micPaintMode(false, 'idle'));

t('wait_top_2s',    dialogWaitMs(true, 2000, 700));
t('wait_bottom_07', dialogWaitMs(false, 2000, 700));
t('wait_top_1s',    dialogWaitMs(true, 1000, 500));
t('wait_empty',     dialogWaitMs(true, 0, 0));

/* ---------- ② stateOf: 🔒 켜놓기(위 패널) ---------- */
lockedListen = true;
stateOf('src', 'listening');
t('lock_top_listening_cls', !!micBtn.has('listening'));
t('lock_top_holding_cls',   !!micBtn.has('holding'));
t('lock_top_label',         micLabel.textContent);

/* 라벨이 이전 상태('계속 듣는 중…')로 남아 있어도 기본값으로 돌아오는지 */
micLabel.textContent = '계속 듣는 중…';
stateOf('src', 'listening');
t('lock_top_label_reset', micLabel.textContent);

/* 🔒 켜놓기(아래 패널) */
mic2Label.textContent = '계속 듣는 중…';
stateOf('tgt', 'listening');
t('lock_bottom_listening_cls', !!mic2.has('listening'));
t('lock_bottom_label',         mic2Label.textContent);

/* ---------- ③ stateOf: 손으로 누르고 있을 때(비잠금) ---------- */
lockedListen = false;
stateOf('src', 'listening');
t('held_top_listening_cls', !!micBtn.has('listening'));
t('held_top_label',         micLabel.textContent);

stateOf('src', 'holding');
t('held_top_holding_cls',   !!micBtn.has('holding'));
t('held_top_holding_label', micLabel.textContent);

stateOf('tgt', 'listening');
t('held_bottom_listening_cls', !!mic2.has('listening'));

/* ---------- ④ 손을 떼면 기본 모양 ---------- */
stateOf('src', 'idle');
t('idle_top_cls',   !!micBtn.has('listening') || !!micBtn.has('holding'));
t('idle_top_label', micLabel.textContent);

/* ================= 자동 대화 모드 배선 (진짜 함수) ================= */
var __seq = 1, __timers = [];
function setTimeout(fn, ms){ var id = __seq++; __timers.push({ id: id, fn: fn, ms: ms }); return id; }
function clearTimeout(id){ for(var i = __timers.length - 1; i >= 0; i--){ if(__timers[i].id === id) __timers.splice(i, 1); } }
function pendingDelays(){ var a = []; for(var i = 0; i < __timers.length; i++) a.push(__timers[i].ms); return a; }

var silenceCalls = [], toasts = [], handled = [], srInstances = [];
var AND = { setSilenceMs: function(ms){ silenceCalls.push(ms); } };
var GATHER_MS = 500, GATHER_MS_2 = 500;
var listenLang = 'ko', sl = 'ko', tl = 'en', dialogOn = true;
var speaking = false, listening = false, recog = null, gatherTxt = '', interimBuf = '';
var gatherTimer = null, restartTimer = null, srNotAllowedRetry = 0, which = 'src';
var input = { value: '' }, enReq = 0, autoRead = false, autoTurn = true;
var out = { textContent: '', classList: { remove: function(){} } };
var detectTag = { textContent: '' }, errEl = { hidden: true, textContent: '' };
function autoGrow(){}
function toast(m){ toasts.push(m); }
function stopRecog(){ listening = false; }
function dialogLabel(){}
function dialogHandle(q){ handled.push(q); }
function effectiveForeign(){ return 'en'; }
function langInfo(c){ return { name: c, fl: '', speak: c + '-KR' }; }
function langLabel(c){ return c; }
function paintLangs(){}
function paintStopBtns(){}
function SR(){
  var self = this;
  this.lang = ''; this.continuous = false; this.interimResults = false; this.maxAlternatives = 1;
  this.onstart = null; this.onresult = null; this.onerror = null; this.onend = null;
  this.start = function(){ srInstances.push(self); if(self.onstart) self.onstart(); };
  this.stop = function(){}; this.abort = function(){};
}
function lastSR(){ return srInstances[srInstances.length - 1]; }
function feed(text, isFinal){
  var s = lastSR();
  s.onresult({ resultIndex: 0, results: [ { isFinal: !!isFinal, 0: { transcript: text }, length: 1 } ] });
}

/* 자동 모드 시작: 위 패널(한국어)로 듣기 */
dialogStart();
t('d_start_silence', silenceCalls.length ? silenceCalls[silenceCalls.length - 1] : null);
feed('안', false);
t('d_timer_500', pendingDelays());

/* 대기속도를 2초로 바꾸고 바로 반영 (다시 시작하지 않아도) */
GATHER_MS = 2000;
syncWaitNow();
t('d_sync_silence', silenceCalls[silenceCalls.length - 1]);
t('d_timer_2000', pendingDelays());

/* 이제 아래 패널(영어) 차례 — 아래 패널 대기속도(0.7초)를 쓴다 */
GATHER_MS_2 = 700;
listenLang = 'en';
t('d_bottom_ms', dialogSilenceMs());
listening = false;          /* 앞 차례 인식기가 끝난 상태 */
dialogStart();
t('d_bottom_silence', silenceCalls[silenceCalls.length - 1]);

/* 한국어 차례로 돌아오면 다시 위 패널 값 */
listenLang = 'ko';
t('d_top_ms', dialogSilenceMs());

JSON.stringify(r);
'''

WIRING = '\n'.join([
    func_src(html, 'getDialogPair'),
    func_src(html, 'dialogOther'),
    func_src(html, 'dialogSilenceMs'),
    grab122(),                        # v122: armDialogSilence / clearDialogSilence / dialogCommit ...
    func_src(html, 'dialogSentenceEnd'),
    func_src(html, 'armGatherTimer'),
    func_src(html, 'dialogStart'),
    func_src(html, 'syncWaitNow'),
])

js = paint_block + '\n' + state_block + '\n' + HARNESS.replace(
    '/* ================= 자동 대화 모드 배선 (진짜 함수) ================= */',
    '/* ================= 자동 대화 모드 배선 (진짜 함수) ================= */\n' + WIRING)

ctx = quickjs.Context()
raw = ctx.eval(js)
got = json.loads(raw)

fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-24s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-24s %s' % (name, detail))


print('mic / wait 검사 —', path)

# ① 순수 함수
check('mode_locked_listening', got.get('mode_locked_listening') == 'lock', repr(got.get('mode_locked_listening')))
check('mode_locked_holding', got.get('mode_locked_holding') == 'lock', repr(got.get('mode_locked_holding')))
check('mode_locked_idle', got.get('mode_locked_idle') == 'lock', repr(got.get('mode_locked_idle')))
check('mode_held_listening', got.get('mode_held_listening') == 'listening', repr(got.get('mode_held_listening')))
check('mode_held_holding', got.get('mode_held_holding') == 'holding', repr(got.get('mode_held_holding')))
check('mode_plain_idle', got.get('mode_plain_idle') == 'idle', repr(got.get('mode_plain_idle')))
check('wait_top_2s', got.get('wait_top_2s') == 2000, repr(got.get('wait_top_2s')))
check('wait_bottom_07', got.get('wait_bottom_07') == 700, repr(got.get('wait_bottom_07')))
check('wait_top_1s', got.get('wait_top_1s') == 1000, repr(got.get('wait_top_1s')))
check('wait_empty', got.get('wait_empty') == 500, repr(got.get('wait_empty')))

# ② 🔒 켜놓기 — 마이크 버튼이 눌린 것처럼 보이지 않아야 한다
check('lock_top_listening_cls', got.get('lock_top_listening_cls') is False, repr(got.get('lock_top_listening_cls')))
check('lock_top_holding_cls', got.get('lock_top_holding_cls') is False, repr(got.get('lock_top_holding_cls')))
check('lock_top_label', got.get('lock_top_label') == '누르고 말하기', repr(got.get('lock_top_label')))
check('lock_top_label_reset', got.get('lock_top_label_reset') == '누르고 말하기', repr(got.get('lock_top_label_reset')))
check('lock_bottom_listening_cls', got.get('lock_bottom_listening_cls') is False, repr(got.get('lock_bottom_listening_cls')))
check('lock_bottom_label', got.get('lock_bottom_label') == '누르고 말하기', repr(got.get('lock_bottom_label')))

# ③ 손으로 누를 때는 지금처럼 보여야 한다
check('held_top_listening_cls', got.get('held_top_listening_cls') is True, repr(got.get('held_top_listening_cls')))
check('held_top_label', '듣고 있어요' in (got.get('held_top_label') or ''), repr(got.get('held_top_label')))
check('held_top_holding_cls', got.get('held_top_holding_cls') is True, repr(got.get('held_top_holding_cls')))
check('held_top_holding_label', got.get('held_top_holding_label') == '듣는 중…', repr(got.get('held_top_holding_label')))
check('held_bottom_listening_cls', got.get('held_bottom_listening_cls') is True, repr(got.get('held_bottom_listening_cls')))

# ④ 손을 떼면 기본
check('idle_top_cls', got.get('idle_top_cls') is False, repr(got.get('idle_top_cls')))
check('idle_top_label', got.get('idle_top_label') == '누르고 말하기', repr(got.get('idle_top_label')))

# ⑤ 자동 대화 모드 배선
check('d_start_silence', got.get('d_start_silence') == 500, repr(got.get('d_start_silence')))
check('d_timer_500', got.get('d_timer_500') == [500], repr(got.get('d_timer_500')))
check('d_sync_silence', got.get('d_sync_silence') == 2000, repr(got.get('d_sync_silence')))
check('d_timer_2000', 2000 in (got.get('d_timer_2000') or []), repr(got.get('d_timer_2000')))
check('d_bottom_ms', got.get('d_bottom_ms') == 700, repr(got.get('d_bottom_ms')))
check('d_bottom_silence', got.get('d_bottom_silence') == 700, repr(got.get('d_bottom_silence')))
check('d_top_ms', got.get('d_top_ms') == 2000, repr(got.get('d_top_ms')))


# ---------------------------------------------------------------- 정적 검사
def dialog_block():
    start = html.index('function dialogStart(')     # v122: dialogStart(keepText)
    end = html.index('function dialogHandle(', start)
    return html[start:end]


dlg = dialog_block()


def wait_handler(sel):
    i = html.index(sel + ".addEventListener('change'")
    return html[i:i + 900]


check('src_dialog_silence', 'AND.setSilenceMs(dialogSilenceMs())' in dlg,
      'dialogStart 가 패널별 대기속도를 넘긴다')
check('src_dialog_timer', 'armGatherTimer()' in dlg and '}, GATHER_MS);' not in dlg,
      '문장 마감 타이머가 armGatherTimer 를 쓴다')
check('src_sync_waitsel', 'id="waitSel"' not in html and 'function syncWaitNow(' in html,
      'v317: waitSel 선택 박스 삭제 · syncWaitNow 내부 유지')
check('src_sync_waitsel2', 'id="waitSel2"' not in html, 'v317: waitSel2 선택 박스 삭제')
check('src_sync_func', 'function syncWaitNow(' in html and 'armGatherTimer();' in html[html.index('function syncWaitNow('):html.index('function syncWaitNow(') + 800],
      '대기속도를 바꾸면 즉시 반영')
check('src_dialog_ms', 'function dialogSilenceMs(' in html and 'getDialogPair()[0]' in html[html.index('function dialogSilenceMs('):html.index('function dialogSilenceMs(') + 400],
      '자동 모드는 지금 듣는 쪽 패널의 값')
check('src_lockguard', "closest('.miclockbox')" not in html, 'v317: 켜놓기 박스 삭제')
check('src_zindex', '.miclockbox' not in html, 'v317: miclockbox CSS 제거')
check('src_flip', 'AND.setSilenceMs(dialogSilenceMs())' in html[html.index('function flipListen('):html.index('function switchTurnNow(')],
      '듣는 쪽이 바뀌면 그 패널 값으로')

if fails:
    print('실패:', ', '.join(fails))
    sys.exit(1)
print('모두 통과 (%d개)' % checks[0])
