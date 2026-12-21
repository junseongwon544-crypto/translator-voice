# -*- coding: utf-8 -*-
"""v151 검사 — 💓 듣는 중 · 읽는 중 두근두근(심장 박동) 애니메이션.

준 요청(2026-12-16)
  ① "자동모드 버튼이 켜져 있으면 '듣는 중' 글씨가 심장 뛰는 것처럼 두근두근 되게 할 수 있지?"
  ② "번역돼서 읽어 줄 때 '읽어 줌' 글씨도 두근되게 하자"

고친 내용
  · CSS : @keyframes jbHeartbeat — 실제 심장 박동 리듬(톡 14% → 톡 42% → 잠깐 쉼 70~100%),
          1.25s ease-in-out infinite, .jb-heartbeat 는 display:inline-block (글씨만 뛴다).
  · 듣는 중 : 자동 대화 모드가 켜져 있고 읽어 주는 중이 아니면 #dialogBtn 안의 상태 글씨
              (.jb-dlgstat span, id=dlgStat)가 .jb-heartbeat 로 뛴다.
              손으로 누르는 마이크 라벨(stateOf)과 🔒 켜놓기 라벨도 실제로 듣는 동안 뛴다.
  · 읽는 중 : speakText 가 시작할 때 🔊 읽기(#speakBtn)가 .jb-heartbeat 로 뛰고,
              onDone·onend·onerror·안전 타이머·stopSpeak(⏹️ 정지)에서 바로 풀린다.
              자동 읽기(runTranslate)·자동모드 읽기·손으로 누른 읽기가 모두 speakText 를 지난다.

index.html 안의 블록·함수를 그대로 떼어 QuickJS 로 실행한다(가짜 DOM·가짜 TTS).

  python3 tests/heartbeat_v151.py [index.html 경로]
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
gradle = open(os.path.join(ROOT, 'android', 'app', 'build.gradle.kts'), encoding='utf-8').read()
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets', 'index.html')

fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-26s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-26s %s' % (name, detail))


def grab(tag):
    start = html.find('/* ==== ' + tag)
    if start < 0:
        return ''
    end = html.find('/* ==== /' + tag, start)
    if end < 0:
        return ''
    return html[start:html.find('*/', end) + 2]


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


HARNESS = r'''
/* ==== v164 시험 도우미 — 화면 언어 사전(V160_T)은 이 시험에 넣지 않는다 (한국어 기본값 폴백) ==== */
function v164T(k, d){ try{ if(typeof v160T === 'function') return v160T(k, d); }catch(e){} return (d == null) ? String(k) : d; }
function v164F(k, v, d){ try{ if(typeof v160F === 'function') return v160F(k, v, d); }catch(e){} return (d == null) ? String(k) : d; }
function v164Online(){ return true; }
/* ---------------- 가짜 DOM ---------------- */
function cls(){
  var c = {};
  return {
    add: function(x){ c[x] = 1; },
    remove: function(){ for(var i = 0; i < arguments.length; i++) delete c[arguments[i]]; },
    contains: function(x){ return !!c[x]; },
    toggle: function(x, on){
      if(on === undefined){ if(c[x]) delete c[x]; else c[x] = 1; }
      else if(on) c[x] = 1; else delete c[x];
    }
  };
}
function fakeEl(id){
  var e = { id: id || '', title: '', hidden: false, style: {}, classList: cls(), children: [] };
  var txt = '';
  Object.defineProperty(e, 'textContent', {
    get: function(){
      if(e.children.length){
        var s = '';
        for(var i = 0; i < e.children.length; i++){
          var c = e.children[i];
          s += (c && c.nodeType === 3) ? String(c.text) : String((c && c.textContent) || '');
        }
        return s;
      }
      return txt;
    },
    set: function(v){ txt = String(v); e.children.length = 0; }      /* 진짜 DOM 처럼 자식을 지운다 */
  });
  e.appendChild = function(ch){ e.children.push(ch); return ch; };
  e.addEventListener = function(){};
  e.classList = e.classList;
  return e;
}
var els = {};
function $(id){ if(!els[id]) els[id] = fakeEl(id); return els[id]; }
var document = {
  createElement: function(t){ var e = fakeEl(''); e.tag = t; return e; },
  createTextNode: function(t){ return { nodeType: 3, text: String(t), classList: null }; }
};

/* 화면 요소 (앱과 같은 객체를 $ 도 돌려준다) */
var dialogBtn = fakeEl('dialogBtn');
var dialogSwitch = fakeEl('dialogSwitch');
var tgtMicRow = { hidden: false };
var micBtn = fakeEl('micBtn'), mic2 = fakeEl('micBtn2');
var micLabel = fakeEl('micLabel'), mic2Label = fakeEl('mic2Label');
var micLockBtn = fakeEl('micLockBtn'), micLockBtn2 = fakeEl('micLockBtn2');
els['dialogBtn'] = dialogBtn; els['dialogSwitch'] = dialogSwitch;
els['micBtn'] = micBtn; els['micBtn2'] = mic2;
els['micLabel'] = micLabel; els['mic2Label'] = mic2Label;
els['micLockBtn'] = micLockBtn; els['micLockBtn2'] = micLockBtn2;
$('stopSpeakBtn').classList.add('x');           /* 존재만 하면 된다 */

/* ---------------- 상태 ---------------- */
var dialogOn = false, speaking = false, listenLang = 'ko';
var lockedListen = false, listening = false, which = null;
var ttsRate = 1;
var AND = null, canSpeak = false, lastU = null, pendingCb = null, spoke = [];

function btKeep(){}
function updateMicLangHint(){}
function paintTurnAuto(){}
function toast(){}
function langLabel(c){ return (c === 'ko') ? '한국어' : '태국어'; }
function dialogOther(c){ return (c === 'ko') ? 'th' : 'ko'; }
function langInfo(c){ return { fl: (c === 'ko') ? '🇰🇷' : '🇹🇭', speak: c + '-KR', name: (c === 'ko') ? '한국어' : '태국어' }; }
function uiT(k){
  if(k === 'autoOn') return '🔁 자동모드(켜짐) 듣는중';
  if(k === 'autoOff') return '🔁 자동 대화 모드 (꺼짐)';
  if(k === 'lock') return '🔒 켜놓기';
  if(k === 'hold') return '누르고 말하기';
  if(k === 'speak') return '🔊 읽기';
  if(k === 'speakOn') return '🔊 읽는 중';
  return k;
}
/* 가짜 타이머 (안전 타이머·무음 타이머가 실제로 돌지 않게) */
var timers = [];
function setTimeout(fn, ms){ var id = timers.length + 1; timers.push({ id: id, fn: fn }); return id; }
function clearTimeout(id){}
function fireTimer(id){
  for(var i = 0; i < timers.length; i++){ if(timers[i].id === id){ var t = timers[i]; timers[i].id = -1; t.fn(); return true; } }
  return false;
}
function lastTimerId(){ return timers.length ? timers[timers.length - 1].id : 0; }
/* 가짜 웹 음성 */
var window = {
  speechSynthesis: {
    getVoices: function(){ return [{ lang: 'ko-KR' }]; },
    cancel: function(){},
    speak: function(u){ lastU = u; }
  }
};
function SpeechSynthesisUtterance(t){ this.text = t; this.onend = null; this.onerror = null; }

/* 뛰는지 확인하는 도우미 */
function statSpan(){
  for(var i = dialogBtn.children.length - 1; i >= 0; i--){
    var c = dialogBtn.children[i];
    if(c && c.className === 'jb-dlgstat') return c;
  }
  return null;
}
function beating(el){ return !!(el && el.classList && el.classList.contains('jb-heartbeat')); }
function dlgBeating(){ return beating(statSpan()); }

var r = {};
function t(name, got){ r[name] = got; }
'''

TESTS = r'''
/* =============== ① 자동 대화 모드 — 켜면 '듣는 중' 글씨가 두근두근 =============== */
dialogOn = true; speaking = false;
dialogLabel();
var span = statSpan();
t('a_span', !!span);
t('a_span_text', span ? span.textContent : null);
t('a_beat_on', dlgBeating());
t('a_rest_kept', dialogBtn.textContent === '🔁 자동모드(켜짐) 듣는중 · 한국어 → 태국어');
t('a_on_class', dialogBtn.classList.contains('on'));

/* 읽어 주는 동안은 듣는 중 글씨가 쉬고, 🔊 버튼이 뛴다 */
speaking = true; paintStopBtns();
t('b_dlg_paused', dlgBeating());
t('b_speak_beat', beating($('speakBtn')));

/* 다 읽으면 다시 듣는 중 글씨가 뛴다 */
speaking = false; paintStopBtns();
t('c_dlg_again', dlgBeating());
t('c_speak_off', beating($('speakBtn')));

/* 자동모드를 끄면 상태 글씨가 한 덩어리로 돌아오고 뛰지 않는다 */
dialogOn = false; dialogLabel();
t('d_span_gone', statSpan() === null);
t('d_label', dialogBtn.textContent);
t('d_beat_off', dlgBeating());

/* =============== ② 번역을 읽어 줄 때 🔊 읽기 두근두근 (앱 TTS) =============== */
dialogOn = false; speaking = false; jbSpeakStop();
AND = { tts: true, speak: function(txt, lang, cb, duck){ spoke.push([txt, lang, cb]); pendingCb = cb; } };
canSpeak = false;
speakText('안녕하세요', 'ko', null);
t('e_beat_on', beating($('speakBtn')));
t('e_label_on', $('speakBtn').textContent);
t('e_spoke', spoke.length ? spoke[spoke.length - 1][0] : null);
pendingCb();                                     /* 다 읽었다 (onDone) */
t('e_beat_off', beating($('speakBtn')));
t('e_label_off', $('speakBtn').textContent);

/* ⏹️ 정지 — 늦게 오는 옛 콜백이 와도 다시 뛰지 않는다 */
speakText('두 번째 문장', 'ko', null);
var lateCb = pendingCb;
t('f_beat_on', beating($('speakBtn')));
stopSpeak();
t('f_beat_stop', beating($('speakBtn')));
lateCb();
t('f_late_ignored', beating($('speakBtn')));

/* onDone 콜백도 그대로 불린다 (기존 동작) */
var doneCalled = 0;
speakText('세 번째 문장', 'ko', function(){ doneCalled++; });
pendingCb();
t('g_done', doneCalled);

/* =============== ③ 웹(브라우저) 음성 — onend 로 끝나면 바로 멈춘다 =============== */
AND = null; canSpeak = true; lastU = null;
speakText('Web voice', 'ko', null);
t('h_beat_on', beating($('speakBtn')));
t('h_utterance', !!lastU);
lastU.onend();
t('h_beat_off', beating($('speakBtn')));

/* 안전 타이머로 끝나도 멈춘다 */
lastU = null;
speakText('Timer voice', 'ko', null);
var tid = lastTimerId();
t('i_beat_on', beating($('speakBtn')));
fireTimer(tid);
t('i_beat_off', beating($('speakBtn')));

/* =============== ④ 손으로 누르고 말할 때 — 듣는 쪽 라벨만 두근두근 =============== */
AND = null; canSpeak = false;
dialogOn = false; lockedListen = false;
stateOf('src', 'listening');
t('j_src_beat', beating(micLabel));
t('j_tgt_calm', beating(mic2Label));
stateOf('src', 'holding');
t('j_hold_beat', beating(micLabel));
stateOf('src', 'idle');
t('j_idle_off', beating(micLabel));
stateOf('tgt', 'listening');
t('j_tgt_beat', beating(mic2Label));
t('j_src_calm', beating(micLabel));
stateOf('tgt', 'idle');
t('j_all_off', !beating(micLabel) && !beating(mic2Label));

/* =============== ⑤ 🔒 켜놓기 — 켜져 있는 동안 라벨이 뛴다 =============== */
lockedListen = true; paintHeartbeat();
t('k_lock_beat', beating($('micLockLabel')));
t('k_lock_beat2', beating($('micLockLabel2')));
t('k_mic_calm', !beating(micLabel));
lockedListen = false; paintHeartbeat();
t('k_lock_off', beating($('micLockLabel')));

JSON.stringify(r);
'''

WIRING = '\n'.join([
    grab('v151 heartbeat js'),
    func_src(html, 'paintStopBtns'),
    func_src(html, 'stopSpeak'),
    func_src(html, 'aiSpeakDropCode'),
    func_src(html, 'plainForDisplay'),
    func_src(html, 'plainForSpeech'),
    func_src(html, 'findVoice'),
    func_src(html, 'speakText'),
    func_src(html, 'micPaintMode'),
    func_src(html, 'idleLabel'),
    func_src(html, 'stateOf'),
    func_src(html, 'dialogLabel'),
])

js = HARNESS + '\n' + WIRING + '\n' + TESTS

print('heartbeat v151 검사 —', path)

if os.environ.get('HEARTBEAT_V151_DUMP'):
    open(os.environ['HEARTBEAT_V151_DUMP'], 'w', encoding='utf-8').write(js)

got = {}
try:
    ctx = quickjs.Context()
    got = json.loads(ctx.eval(js))
except Exception as e:                                   # noqa: BLE001
    check('run_quickjs', False, 'quickjs 실행 실패: %s' % e)
else:
    check('run_quickjs', True, '두근두근 시나리오 실행')

# ======================================================================
# ① CSS — 실제 심장 박동 리듬
# ======================================================================
check('css_keyframes',
      '@keyframes jbHeartbeat{0%{transform:scale(1)}14%{transform:scale(1.13)}28%{transform:scale(1)}'
      '42%{transform:scale(1.09)}70%,100%{transform:scale(1)}}' in html,
      '두 번 톡톡 뛰고 잠깐 쉬는 리듬')
check('css_keyframes_once', html.count('@keyframes jbHeartbeat') == 1, '@keyframes jbHeartbeat 는 한 곳')
m = re.search(r'\.jb-heartbeat\{([^}]*)\}', html)
beat_rule = m.group(1) if m else ''
check('css_class', 'animation:jbHeartbeat 1.25s ease-in-out infinite' in beat_rule,
      '1.25s ease-in-out infinite')
check('css_inline_block', 'display:inline-block' in beat_rule, '글씨만 뛰게 inline-block')
check('css_no_layout_shift', 'position:absolute' not in beat_rule, '자리에서 빠지지 않는다')
check('css_reduced_motion', 'prefers-reduced-motion' in html, '움직임 줄이기 설정은 끈다')
check('css_span_class', '.jb-dlgstat{display:inline-block' in html, '상태 글씨 span 은 inline-block')

# ======================================================================
# ② 자동 대화 모드 — 켜면 '듣는 중' 글씨가 두근두근 (읽는 동안은 쉼)
# ======================================================================
check('a_span', got.get('a_span') is True, '#dialogBtn 안에 상태 글씨 span')
check('a_span_text', got.get('a_span_text') == '🔁 자동모드(켜짐) 듣는중 · 한국어',
      'span = 듣는 중 + 지금 듣는 언어 (%r)' % (got.get('a_span_text'),))
check('a_beat_on', got.get('a_beat_on') is True, '자동모드 ON → .jb-heartbeat 붙는다')
check('a_rest_kept', got.get('a_rest_kept') is True, '· 언어 → 언어 는 span 밖(가만히) (%r)' % (got.get('a_rest_kept'),))
check('a_on_class', got.get('a_on_class') is True, '#dialogBtn.on 그대로')
check('b_dlg_paused', got.get('b_dlg_paused') is False, '읽어 주는 동안 듣는 중 글씨는 쉰다')
check('b_speak_beat', got.get('b_speak_beat') is True, '그 동안 🔊 버튼이 뛴다')
check('c_dlg_again', got.get('c_dlg_again') is True, '다 읽으면 듣는 중 글씨가 다시 뛴다')
check('c_speak_off', got.get('c_speak_off') is False, '읽기가 끝나면 🔊 는 멈춘다')
check('d_span_gone', got.get('d_span_gone') is True, '자동모드 OFF → span 없이 한 줄')
check('d_label', got.get('d_label') == '🔁 자동 대화 모드 (꺼짐)', '꺼짐 문구 그대로 (%r)' % (got.get('d_label'),))
check('d_beat_off', got.get('d_beat_off') is False, '꺼지면 뛰지 않는다')

# ======================================================================
# ③ 번역을 읽어 줄 때 🔊 읽기 두근두근 (앱 TTS · onDone · stopSpeak)
# ======================================================================
check('e_beat_on', got.get('e_beat_on') is True, 'speakText 시작 → 🔊 .jb-heartbeat')
check('e_spoke', got.get('e_spoke') == '안녕하세요', '읽기는 그대로 나간다 (%r)' % (got.get('e_spoke'),))
check('e_label_on', got.get('e_label_on') == '🔊 읽는 중', '읽는 동안 글씨도 🔊 읽는 중 (%r)' % (got.get('e_label_on'),))
check('e_beat_off', got.get('e_beat_off') is False, 'onDone → 바로 풀린다')
check('e_label_off', got.get('e_label_off') == '🔊 읽기', '끝나면 🔊 읽기 로 돌아온다 (%r)' % (got.get('e_label_off'),))
check('f_beat_on', got.get('f_beat_on') is True, '두 번째 읽기도 뛴다')
check('f_beat_stop', got.get('f_beat_stop') is False, '⏹️ stopSpeak 즉시 멈춘다')
check('f_late_ignored', got.get('f_late_ignored') is False, '늦게 온 옛 콜백이 다시 뛰게 하지 않는다')
check('g_done', got.get('g_done') == 1, 'onDone 콜백은 그대로 한 번 (%r)' % (got.get('g_done'),))

# ======================================================================
# ④ 웹 음성 — onend · 안전 타이머에서도 멈춘다
# ======================================================================
check('h_beat_on', got.get('h_beat_on') is True, '웹 음성 시작 → 🔊 뛴다')
check('h_utterance', got.get('h_utterance') is True, 'SpeechSynthesisUtterance 로 읽는다')
check('h_beat_off', got.get('h_beat_off') is False, 'onend → 멈춘다')
check('i_beat_on', got.get('i_beat_on') is True, '안전 타이머 전까지 뛴다')
check('i_beat_off', got.get('i_beat_off') is False, '안전 타이머가 끝내도 멈춘다')

# ======================================================================
# ⑤ 손으로 누르고 말하기 · 🔒 켜놓기 — 실제로 듣는 동안만
# ======================================================================
check('j_src_beat', got.get('j_src_beat') is True, '위 마이크 듣는 중 → 라벨이 뛴다')
check('j_tgt_calm', got.get('j_tgt_calm') is False, '안 듣는 쪽은 가만히')
check('j_hold_beat', got.get('j_hold_beat') is True, '손 누르고 있는 동안에도 뛴다')
check('j_idle_off', got.get('j_idle_off') is False, '떼면 바로 멈춘다')
check('j_tgt_beat', got.get('j_tgt_beat') is True, '아래 마이크 듣는 중 → 그 라벨이 뛴다')
check('j_src_calm', got.get('j_src_calm') is False, '위쪽은 가만히')
check('j_all_off', got.get('j_all_off') is True, '둘 다 쉬면 둘 다 멈춘다')
check('k_lock_beat', got.get('k_lock_beat') is True, '🔒 켜놓기 라벨이 뛴다')
check('k_lock_beat2', got.get('k_lock_beat2') is True, '아래쪽 🔒 도 뛴다')
check('k_mic_calm', got.get('k_mic_calm') is True, '켜놓기에서는 마이크 라벨이 가만히 (v116 규칙)')
check('k_lock_off', got.get('k_lock_off') is False, '끄면 멈춘다')

# ======================================================================
# ⑥ 배선 — 상태가 바뀌는 자리마다 다시 칠한다
# ======================================================================
blk = grab('v151 heartbeat js')
check('js_block', bool(blk), 'v151 heartbeat 블록')
check('js_beat_fn', 'function jbBeat(el, on)' in blk, 'jbBeat(el, on)')
check('js_label_fn', 'function jbLabel(statText, restText)' in blk, 'jbLabel — 상태 글씨만 span')
check('js_paint_fn', 'function paintHeartbeat()' in blk, 'paintHeartbeat()')
check('js_speak_tok', 'jbSpeakTok' in blk and 'function jbSpeakStop()' in blk, '읽기 번호·정지')
paint_stop = func_src(html, 'paintStopBtns')
check('js_hook_stopbtns', 'paintHeartbeat()' in paint_stop, 'paintStopBtns → paintHeartbeat')
stop_sp = func_src(html, 'stopSpeak')
check('js_hook_stopspeak', 'jbSpeakStop()' in stop_sp, 'stopSpeak → jbSpeakStop')
speak_txt = func_src(html, 'speakText')
check('js_hook_speakstart', 'jbSpeakStart()' in speak_txt, 'speakText 시작 → jbSpeakStart')
check('js_hook_speakend', 'jbSpeakEnd(beat)' in speak_txt, 'speakText 끝 → jbSpeakEnd')
check('js_hook_speakdone', 'function beatDone()' in speak_txt, 'onDone·onend 모두 beatDone 을 지난다')
check('js_hook_beatdone_app', 'function(){ beatDone(); }' in speak_txt, '앱 TTS 콜백도 beatDone')
dlg = func_src(html, 'dialogLabel')
check('js_hook_dialoglabel', 'jbLabel(dlgStatText' in dlg and 'paintHeartbeat()' in dlg,
      'dialogLabel → jbLabel + paintHeartbeat')
check('js_hook_dialogoff', 'jbLabel(null,' in dlg, '꺼짐은 span 없이')
state = func_src(html, 'stateOf')
check('js_hook_stateof', state.count('jbBeat(lab') == 4, 'stateOf — 켜놓기/듣는 중/듣고 있어요/기본 네 갈래')
lockclr = func_src(html, 'clearMicLock')
check('js_hook_lock', 'paintHeartbeat()' in lockclr, 'clearMicLock → paintHeartbeat')
check('js_guard', "typeof paintHeartbeat === 'function'" in html and "typeof jbBeat === 'function'" in html,
      '다른 블록만 떼어 쓰는 테스트에서도 안 터진다')

# ======================================================================
# ⑦ 버전 · 파일 동일 · JS 문법
# ======================================================================
for code in ('ko', 'en', 'th', 'ja', 'zh', 'vi', 'ru'):
    check('i18n_' + code, bool(re.search(r"\b%s: \{[^\n]*speakOn:'" % code, html)), 'UI_I18N %s speakOn' % code)
check('i18n_ko_text', "speakOn:'🔊 읽는 중'" in html, '한국어는 읽는 중')
check('ver_code', 'versionCode = 184' in gradle, 'versionCode 152')
check('ver_name', 'versionName = "1.8.4"' in gradle, 'versionName 1.5.5')
check('ver_code_old', 'versionCode = 150' not in gradle, '예전 150 아님')
check('ver_name_old', 'versionName = "1.5.0"' not in gradle, '예전 1.5.0 아님')
check('ver_footer', 'June bee Version 1.8.4' in html, '푸터 1.5.1')
check('ver_footer_old', 'June bee Version 1.5.0' not in html, '예전 1.5.0 표기 없음')

if os.path.exists(ASSETS):
    same = open(path, 'rb').read() == open(ASSETS, 'rb').read()
    check('same_asset', same, 'index.html = assets/index.html')
else:
    check('same_asset', False, 'assets/index.html 없음')

blocks = re.findall(r'<script(?:\s[^>]*)?>(.*?)</script>', html, re.S)
ok_js = True
for b in blocks:
    try:
        esprima.parseScript(b)
    except Exception as e:                                # noqa: BLE001
        ok_js = False
        print('     esprima:', e)
check('esprima', ok_js, '스크립트 %d블록 문법 통과' % len(blocks))

print()
if fails:
    print('실패 %d / %d' % (len(fails), checks[0]), fails)
    sys.exit(1)
print('ALL PASS (%d checks)' % checks[0])
