# -*- coding: utf-8 -*-
"""v118 검사 — 음성인식 문장 보정(cleanSpeech)과 AI 말 보정 토글.

준이 물었다: "너는 내가 타이핑을 잘못하거나 발음이 틀려도 이해하잖아. 앱도 그렇게 못 만들어?"
그래서 번역 전에 두 단계로 다듬는다.
  · 기기 안 보정(기본 켜짐) : 군더더기·같은 말 두 번 지우기 + 자주 쓰는 말/최근 기록과
    비슷한 문장(유사도 0.82 이상) 맞추기 — 숫자·이름·뜻은 건드리지 않는다
  · AI 보정(v127 기본 꺼짐)  : 번역 전에 AI 에 한 번 물어 한 문장으로 고친다 (2.5초·실패 시 원문)
                              v127: AI 사용량이 들어서 기본은 꺼짐 — 켠 사람만 AI 를 부른다

index.html 안의 두 블록을 그대로 떼어 QuickJS 로 실행한다.
  1) v118 speech-clean helpers : cleanNorm/cleanLev/cleanSim/cleanSpeech/cleanNearestSentence/
                                 polishSpeech/aiCleanSpeech/aiCleanFirstLine
  2) v118 clean-settings       : speechCleanOn / aiSpeechCleanOn / set...

  python3 tests/clean_v118.py [index.html 경로]
"""
import hashlib
import json
import os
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
    start = html.index('/* ==== v118 ' + tag)
    end = html.index('/* ==== /v118 ' + tag)
    end = html.index('*/', end) + 2
    return html[start:end]


def block_between(start_marker, end_marker):
    a = html.index(start_marker)
    b = html.index(end_marker, a)
    return html[a:b]


clean_block = grab('speech-clean helpers')
settings_block = grab('clean-settings')

HARNESS = r'''
/* ---------------- 가짜 localStorage ---------------- */
var __store = {};
var localStorage = {
  getItem: function(k){ return Object.prototype.hasOwnProperty.call(__store, k) ? __store[k] : null; },
  setItem: function(k, v){ __store[k] = String(v); },
  removeItem: function(k){ delete __store[k]; }
};
function seed(k, v){ __store[k] = v; }

/* ---------------- 가짜 타이머 ---------------- */
var __seq = 1, timers = [];
function setTimeout(fn, ms){
  var id = __seq++;
  timers.push({ id: id, fn: fn, ms: (ms === undefined ? 0 : ms) });
  return id;
}
function clearTimeout(id){
  for(var i = timers.length - 1; i >= 0; i--){ if(timers[i].id === id) timers.splice(i, 1); }
}
function pendingDelays(){ var a = []; for(var i = 0; i < timers.length; i++) a.push(timers[i].ms); return a; }
function runAll(){ var n = 0; while(timers.length && n < 20){ var job = timers.shift(); job.fn(); n++; } return n; }

/* ---------------- 가짜 AI ---------------- */
var aiCalls = [], aiAnswer = 'AI가 고친 문장', aiHangs = false;
function aiReady(){ return true; }
function callAiProvider(prompt, img, opts){
  aiCalls.push({ prompt: prompt, img: img, opts: opts });
  return {
    then: function(ok, bad){
      if(!aiHangs && typeof ok === 'function') ok(aiAnswer);
      return this;
    }
  };
}

var r = {};
function t(name, got){ r[name] = got; }
'''

TESTS = r'''
/* ================= ⑤-0 기본값: 기기 안 보정 켜짐 · AI 보정 꺼짐(v127) ================= */
t('def_speech_on', speechCleanOn());
t('def_ai_on', aiSpeechCleanOn());

/* ================= ① 군더더기 제거 ================= */
t('f1', cleanSpeech('\uc74c \uc5b4 \uc624\ub298 \ub0a0\uc528 \uc88b\ub124\uc694', 'ko'));
t('f2', cleanSpeech('\uadf8 \uadf8 \uc0ac\ub78c\uc774 \uc88b\uc544\uc694', 'ko'));
t('f3', cleanSpeech('\uc74c… \uc800\uae30… \uc624\ub298 \ubb50 \uba39\uc744\uae4c', 'ko'));
t('f4', cleanSpeech('\uadf8 \uc0ac\ub78c\uc774 \uc88b\uc544\uc694', 'ko'));
t('f5', cleanSpeech('uh, I think um this is the the right one', 'en'));
t('f6', cleanSpeech('like I said, it is fine', 'en'));
t('f7', cleanSpeech('Like, I do not know', 'en'));
t('f8', cleanSpeech('3\uc2dc 5\ubd84\uc5d0 2\uba85\uc774 \uc640\uc694', 'ko'));
t('f9', cleanSpeech('\uc74c', 'ko'));
t('f10', cleanSpeech('\uc74c\u2026\u2026 \uc5b4\u2026\u2026 \uc548\ub155\ud558\uc138\uc694', 'ko'));
t('f11', cleanSpeech('the the the cat', 'en'));
t('f12', cleanSpeech('   \uc548\ub155\ud558\uc138\uc694    ', 'ko'));

/* ================= ② 비슷한 문장 맞추기 (0.82 경계) ================= */
seed('custom_phrases_v1', JSON.stringify([{ t: '\uace0\uc218 \ube7c\uc8fc\uc138\uc694', c: 'food' }]));
t('s_sim_1', Math.round(cleanSim('\uace0\uc218 \ube7c\uc8fc\uc138\uc5ec', '\uace0\uc218 \ube7c\uc8fc\uc138\uc694') * 1000) / 1000);
t('s1', cleanSpeech('\uace0\uc218 \ube7c\uc8fc\uc138\uc5ec', 'ko'));

/* 정확히 경계: 5/6 = 0.833 (맞춘다) vs 5/7 = 0.714 (안 맞춘다) */
seed('recent_v1', JSON.stringify([{ q: '\uac00\ub098\ub2e4\ub77c\ubc14\ub9c8', t: 'x', tl: 'ko' }]));
t('s_edge_in', cleanSpeech('\uac00\ub098\ub2e4\ub77c\ub9c8', 'ko'));
seed('recent_v1', JSON.stringify([{ q: '\uac00\ub098\ub2e4\ub77c\ubc14\uc0ac\ub9c8', t: 'x', tl: 'ko' }]));
t('s_edge_out', cleanSpeech('\uac00\ub098\ub2e4\ub77c\ub9c8', 'ko'));

/* 최근 기록 문장으로 맞추기 + 영어도 */
seed('custom_phrases_v1', JSON.stringify([]));
seed('recent_v1', JSON.stringify([
  { q: '\ud638\ud154 \uccb4\ud06c\uc778\uc740 \uba87 \uc2dc\uc608\uc694', t: 'x', tl: 'ko' },
  { q: 'Can I get a receipt please?', t: 'x', tl: 'en' }
]));
t('s2', cleanSpeech('\ud638\ud154 \uccb4\ud06c\uc778\uc740 \uba87 \uc2dc\uc5d0\uc694', 'ko'));
t('s3', cleanSpeech('Can I get a receipt pleas', 'en'));

/* ================= ③ 뜻이 다른 문장은 건드리지 않는다 ================= */
seed('custom_phrases_v1', JSON.stringify([{ t: '\uace0\uc218 \ube7c\uc8fc\uc138\uc694', c: 'food' }]));
seed('recent_v1', JSON.stringify([{ q: '\uace0\uc218 \ube7c\uc8fc\uc138\uc694', t: 'x', tl: 'ko' }]));
t('n1', cleanSpeech('\uc624\ub298 \ub0a0\uc528\uac00 \uc815\ub9d0 \uc88b\ub124\uc694', 'ko'));
t('n2', cleanSpeech('\ub124', 'ko'));                       /* 너무 짧은 문장은 맞추지 않는다 */
t('n3', cleanSpeech('I would like a coffee please', 'en'));
/* 숫자가 달라지는 맞추기는 취소한다 */
seed('custom_phrases_v1', JSON.stringify([{ t: '3\uce35\uc73c\ub85c \uac00 \uc8fc\uc138\uc694', c: 'hotel' }]));
seed('recent_v1', JSON.stringify([]));
t('n4_sim', Math.round(cleanSim('5\uce35\uc73c\ub85c \uac00 \uc8fc\uc138\uc694', '3\uce35\uc73c\ub85c \uac00 \uc8fc\uc138\uc694') * 1000) / 1000);
t('n4', cleanSpeech('5\uce35\uc73c\ub85c \uac00 \uc8fc\uc138\uc694', 'ko'));

/* ================= ④ 한국어·영어 각각 (같은 규칙) ================= */
t('k1', cleanSpeech('\uc5b4\u2026 \uc800\uae30\u2026 \ud654\uc7a5\uc2e4\uc774 \uc5b4\ub514\uc608\uc694', 'ko'));
t('e1', cleanSpeech('um, where um is the station', 'en'));
t('e2', cleanSpeech('Can you help me please', 'en'));
t('e3', cleanSpeech('I said oh no', 'en'));                /* 가운데 oh 는 뜻이 있어 남긴다 */
t('e4', cleanSpeech('Oh, I see', 'en'));

/* ================= ⑤ AI 보정 토글 ================= */
/* 꺼짐 → AI 를 부르지 않는다 */
setAiSpeechCleanOn(false);
aiCalls.length = 0;
var got1 = null;
polishSpeech('\uc74c \uc5b4 \uc624\ub298 \ub0a0\uc528 \uc88b\ub124\uc694', 'ko', true, function(v){ got1 = v; });
t('ai_off_calls', aiCalls.length);
t('ai_off_text', got1);
t('ai_off_pref', aiSpeechCleanOn());

/* 켜짐 → AI 를 한 번 부르고 그 문장을 쓴다 */
setAiSpeechCleanOn(true);
aiCalls.length = 0;
aiAnswer = '\uace0\uce5c \ubb38\uc7a5: \uc624\ub298 \ub0a0\uc528\uac00 \uc88b\ub124\uc694\n\uc124\uba85\uc740 \ubd99\uc9c0 \uc54a\ub294\ub2e4';
var got2 = null;
polishSpeech('\uc74c \uc5b4 \uc624\ub298 \ub0a0\uc528 \uc88b\ub124\uc694', 'ko', true, function(v){ got2 = v; });
t('ai_on_calls', aiCalls.length);
t('ai_on_prompt_has_text', aiCalls.length ? (aiCalls[0].prompt.indexOf('\uc624\ub298 \ub0a0\uc528') >= 0) : null);
t('ai_on_max_tokens', aiCalls.length && aiCalls[0].opts ? aiCalls[0].opts.maxTokens : null);
t('ai_on_empty_image', aiCalls.length ? aiCalls[0].img : null);
t('ai_on_text', got2);                                   /* 첫 줄만, 접두어는 떼고 */

/* allowAi=false (켜놓기로 다음 문장 듣는 중) → AI 를 부르지 않는다 */
aiCalls.length = 0;
var got3 = null;
polishSpeech('\uc5b4 \uc548\ub155\ud558\uc138\uc694', 'ko', false, function(v){ got3 = v; });
t('ai_locked_calls', aiCalls.length);
t('ai_locked_text', got3);

/* AI 가 안 돌아오면 2.5초 뒤 원문(다듬은 문장) 그대로 */
aiCalls.length = 0; aiHangs = true;
var got4 = null, timerDelays = null;
polishSpeech('\uc74c \uc548\ub155\ud558\uc138\uc694', 'ko', true, function(v){ got4 = v; });
timerDelays = pendingDelays();
runAll();
t('ai_timeout_delay', timerDelays);
t('ai_timeout_text', got4);
t('ai_timeout_quiet', true);
aiHangs = false;

/* AI 답이 비면 다듬은 문장 그대로 */
aiAnswer = '\n\n';
var got5 = null;
polishSpeech('\uc5b4 \uc548\ub155\ud558\uc138\uc694', 'ko', true, function(v){ got5 = v; });
t('ai_blank_text', got5);

/* 기기 안 보정이 꺼져 있으면 fillers 는 그대로, AI 에는 원문이 간다 */
setSpeechCleanOn(false);
aiCalls.length = 0; aiAnswer = '\uc548\ub155\ud558\uc138\uc694';
var got6 = null;
polishSpeech('\uc74c \uc5b4 \uc548\ub155\ud558\uc138\uc694', 'ko', true, function(v){ got6 = v; });
t('off_pref', speechCleanOn());
t('off_ai_prompt_raw', aiCalls.length ? (aiCalls[0].prompt.indexOf('\uc74c \uc5b4 \uc548\ub155') >= 0) : null);
t('off_text', got6);

JSON.stringify(r);
'''

js = HARNESS + '\n' + clean_block + '\n' + settings_block + '\n' + TESTS

if os.environ.get('CLEAN_V118_DUMP'):
    open(os.environ['CLEAN_V118_DUMP'], 'w', encoding='utf-8').write(js)

ctx = quickjs.Context()
raw = ctx.eval(js)
got = json.loads(raw)

fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-20s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-20s %s' % (name, detail))


print('clean v118 검사 —', path)

# ⑤-0 기본값 (v127: 기기 안 보정은 켜짐 · AI 보정은 꺼짐)
check('def_speech_on', got.get('def_speech_on') is True, '말 보정 기본 켜짐')
check('def_ai_on', got.get('def_ai_on') is False, 'v127: AI 말 보정 기본 꺼짐 (켜면 켜짐)')

# ① 군더더기
check('f1', got.get('f1') == '오늘 날씨 좋네요', repr(got.get('f1')))
check('f2', got.get('f2') == '그 사람이 좋아요', repr(got.get('f2')))
check('f3', got.get('f3') == '오늘 뭐 먹을까', repr(got.get('f3')))
check('f4', got.get('f4') == '그 사람이 좋아요', "'그 사람'은 뜻이 있어 남긴다")
check('f5', got.get('f5') == 'I think this is the right one', repr(got.get('f5')))
check('f6', got.get('f6') == 'like I said, it is fine', "'like I said'는 뜻이 있다")
check('f7', got.get('f7') == 'I do not know', repr(got.get('f7')))
check('f8', got.get('f8') == '3시 5분에 2명이 와요', '숫자는 그대로')
check('f9', got.get('f9') == '음', '문장을 통째로 비우지 않는다')
check('f10', got.get('f10') == '안녕하세요', repr(got.get('f10')))
check('f11', got.get('f11') == 'the cat', repr(got.get('f11')))
check('f12', got.get('f12') == '안녕하세요', repr(got.get('f12')))

# ② 비슷한 문장
check('s_sim_1', got.get('s_sim_1') == 0.833, repr(got.get('s_sim_1')))
check('s1', got.get('s1') == '고수 빼주세요', repr(got.get('s1')))
check('s_edge_in', got.get('s_edge_in') == '가나다라바마', '5/6 = 0.833 → 맞춘다')
check('s_edge_out', got.get('s_edge_out') == '가나다라마', '5/7 = 0.714 → 그대로')
check('s2', got.get('s2') == '호텔 체크인은 몇 시예요', repr(got.get('s2')))
check('s3', got.get('s3') == 'Can I get a receipt please?', repr(got.get('s3')))

# ③ 뜻이 다르면 그대로
check('n1', got.get('n1') == '오늘 날씨가 정말 좋네요', repr(got.get('n1')))
check('n2', got.get('n2') == '네', repr(got.get('n2')))
check('n3', got.get('n3') == 'I would like a coffee please', repr(got.get('n3')))
check('n4_sim', got.get('n4_sim') == 0.875, repr(got.get('n4_sim')))
check('n4', got.get('n4') == '5층으로 가 주세요', '숫자가 달라지면 맞추지 않는다')

# ④ 한국어·영어
check('k1', got.get('k1') == '화장실이 어디예요', repr(got.get('k1')))
check('e1', got.get('e1') == 'where is the station', repr(got.get('e1')))
check('e2', got.get('e2') == 'Can you help me please', repr(got.get('e2')))
check('e3', got.get('e3') == 'I said oh no', repr(got.get('e3')))
check('e4', got.get('e4') == 'I see', repr(got.get('e4')))

# ⑤ AI 토글
check('ai_off_calls', got.get('ai_off_calls') == 0, '꺼짐이면 AI 호출 없음')
check('ai_off_text', got.get('ai_off_text') == '오늘 날씨 좋네요', repr(got.get('ai_off_text')))
check('ai_off_pref', got.get('ai_off_pref') is False, repr(got.get('ai_off_pref')))
check('ai_on_calls', got.get('ai_on_calls') == 1, repr(got.get('ai_on_calls')))
check('ai_on_prompt_has_text', got.get('ai_on_prompt_has_text') is True, '음성 문장이 프롬프트에 들어간다')
check('ai_on_max_tokens', got.get('ai_on_max_tokens') == 300, repr(got.get('ai_on_max_tokens')))
check('ai_on_empty_image', got.get('ai_on_empty_image') == '', '사진 없는 글 요청')
check('ai_on_text', got.get('ai_on_text') == '오늘 날씨가 좋네요', '첫 줄만 · 접두어 제거')
check('ai_locked_calls', got.get('ai_locked_calls') == 0, '켜놓기 중에는 AI 를 안 부른다')
check('ai_locked_text', got.get('ai_locked_text') == '안녕하세요', repr(got.get('ai_locked_text')))
check('ai_timeout_delay', got.get('ai_timeout_delay') == [2500], repr(got.get('ai_timeout_delay')))
check('ai_timeout_text', got.get('ai_timeout_text') == '안녕하세요', '실패하면 조용히 원문')
check('ai_blank_text', got.get('ai_blank_text') == '안녕하세요', repr(got.get('ai_blank_text')))
check('off_pref', got.get('off_pref') is False, repr(got.get('off_pref')))
check('off_ai_prompt_raw', got.get('off_ai_prompt_raw') is True, '기기 안 보정이 꺼지면 원문이 AI 로')
check('off_text', got.get('off_text') == '안녕하세요', repr(got.get('off_text')))

# ---------------------------------------------------------------- 정적 검사
finish_block = block_between('  function finishListenTranslation(w){', '  function stopListen(){')
translate_block = block_between('  function translate(doSpeak, forcedFrom, forcedTo){', '  // 다듬기가 끝난 문장')
dialog_block = block_between('  function dialogHandle(q){', '  function stopDialog(){')

check('src_finish_clean', 'pendingSpeechClean = true;' in finish_block,
      '음성인식이 채운 입력이면 보정을 예약한다')
check('src_finish_tgt_polish', 'polishSpeech(foreignSaid' in finish_block,
      '아래 패널 상대 말도 다듬는다')
check('src_translate_guard', 'pendingSpeechClean' in translate_block and 'polishSpeech(rawQ' in translate_block,
      '사람이 친 글은 다듬지 않는다 (음성일 때만)')
check('src_translate_split', 'function runTranslate(' in html, '번역 뒷부분이 runTranslate 로 분리')
check('src_dialog_polish', 'polishSpeech(q' in dialog_block, '자동 대화 모드도 다듬는다')
check('src_settings_keys', "localStorage.getItem('ai_clean_v1') !== '0'" in settings_block
      and "localStorage.getItem('ai_clean_ai_v1') === '1'" in settings_block,
      '말 보정은 기본 켜짐(끈 값만 0) · AI 보정은 v127부터 1 일 때만 켜짐')
check('src_settings_ui', 'id="setBtn"' in html and 'id="setModal"' in html
      and 'id="cleanSpeechBtn"' in html and 'id="aiCleanBtn"' in html,
      '⚙️ 설정에 두 토글')
check('src_ai_usage_note', 'AI 사용량이 들어요' in html, 'AI 토글에 사용량 안내')
check('src_callai_opts', 'opts.maxTokens' in html, 'callAiProvider 가 maxTokens 를 받는다')

# 두 index.html 이 같은지 (APK 자산)
asset = os.path.join(os.path.dirname(os.path.abspath(path)), 'android', 'app', 'src', 'main', 'assets', 'index.html')
if os.path.exists(asset):
    h1 = hashlib.sha256(open(path, 'rb').read()).hexdigest()
    h2 = hashlib.sha256(open(asset, 'rb').read()).hexdigest()
    check('src_same_asset', h1 == h2, h1[:16] + ' / ' + h2[:16])

if fails:
    print('실패:', ', '.join(fails))
    sys.exit(1)
print('모두 통과 (%d개)' % checks[0])
