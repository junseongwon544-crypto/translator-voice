# -*- coding: utf-8 -*-
"""v156 검사 — 🎨 전체화면 언어 버튼 색 복귀 · 🎤 라이브 질문 · 🗺️ 사진·라이브 지도 · 🔇 에코 방지 · ✋ 손 뗀 꼬리.

준 요청(2026-12-16)
  ① "전체화면에서 한국어 누르고 주황색으로 변했다가 색상이 검정색으로 돌아가야 되는데 주황색 그대로야
      계속 켜져 있는 것처럼 보여. 태국어 버튼도 마찬가지고."
     · #bigSrcMicBtn / #bigTgtMicBtn 의 .on 은 '지금 이 방향 마이크가 열려 있다'는 뜻만 된다
     · 듣기가 끝나는 모든 길(문장 확정 · 켜놓기 해제 · stopRecog)에서 paintBigMicBtns() 가
       .on 을 풀어 기본 검정으로 돌려놓는다
  ② "라이브 화면인데 여기에서도 음성으로 질문하기랑 문자로 질문하기가 빠졌어. 맨 아래"
     · #liveFullModal 맨 아래에 🎤 음성 질문하기 + 글 질문칸(질문) — #photoFullModal 과 같은 UX
     · 물을 때 지금 라이브 카메라 프레임(captureAiLiveFrame)을 함께 실어 askAi(q, {photo, kind:'live'})
  ③ "지도에서 찾기 버튼 있잖아. 사진에서 어디인지 AI가 알 수 있으면 지도에 나타나게도 할 수 있는 거야?"
     · AI 답의 [MAP: 장소명] 을 사진·라이브 전체화면에서도 읽어 🗺️ 지도에서 보기 · 장소명 으로 보여 준다
     · 누르면 전체화면을 닫고 앱 안 지도(#mapDrawer)를 그 위(z-index 1500)에 띄운다
  ④ "방금 읽어 준 번역 음성이 스피커에서 나오는 도중·직후에 마이크가 열려 있어 자기 소리를 다시 받아 적고
      또 번역해 읽어." (같은 말 두 번 읽기)
     · 듣기를 여는 모든 길은 먼저 stopSpeak() 로 읽던 소리를 끊는다
     · 읽기가 끝난 뒤에는 V156_SPEAK_GAP_MS(450ms) 이상 쉬고, speaking === true 동안은 인식기를 열지 않는다
  ⑤ "누르고 말하기로 말하다가 손가락 떼면 음성 인식이 다 되기도 전에 번역으로 넘어가서 말이 잘려."
     · 손을 뗀 뒤 250ms 꼬리를 남겨 마지막 음절까지 받는다
     · 그 뒤 마무리(srFinal)가 오면 0ms 로 바로 번역, 안 오면 손 뗀 뒤 700ms(250+450) 상한에서 모인 글로 번역

  python3 tests/ui_echo_map_v156.py [index.html 경로]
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


def block(a, b, start=0):
    i = html.find(a, start)
    if i < 0:
        return ''
    j = html.find(b, i)
    if j < 0:
        return ''
    return html[i:j + len(b)]


def func_src(src, name):
    i = src.find('function ' + name + '(')
    if i < 0:
        raise SystemExit('function 없음: ' + name)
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


CSS = block('<style>', '</style>')
LIVE_MK = block('<div id="liveFullModal" hidden>', '<!-- ==== /v145 🎥 라이브 전체화면 ==== -->')
PHOTO_MK = block('<div id="photoFullModal" hidden>', '<!-- ==== /v152 📷 사진 전체화면 ==== -->')
BIG_JS = block('function bsPairCodes(){', 'function bsMicClick(w){')
V156_MAP = block('/* ==== v156 full map + live ask', '/* ==== /v156 full map + live ask ==== */')
V156_ECHO = block('/* ==== v156 echo guard + hold tail', '/* ==== /v156 echo guard + hold tail ==== */')
V156_FILTER = block('/* ==== v156 speaker echo filter', '/* ==== /v156 speaker echo filter ==== */')
CLEAN_BLK = block('/* ==== v118 speech-clean helpers', '/* ==== /v118 speech-clean helpers ==== */')
CLEAR = func_src(html, 'clearMicLock')
STOPRECOG = func_src(html, 'stopRecog')
STATEOF = func_src(html, 'stateOf')
STARTLISTEN = func_src(html, 'startListen')
DIALOGSTART = func_src(html, 'dialogStart')
DIALOGHANDLE = func_src(html, 'dialogHandle')
HOLDEND = func_src(html, 'holdEnd')
SAFE = func_src(html, 'paintBigMicBtnsSafe')
ASKS = func_src(html, 'askAi')
LIVEASK = func_src(html, 'liveFullAskText')
LIVESEND = func_src(html, 'liveFullSend')
LIVEMAP = func_src(html, 'fullMapOpen')
SETMAPQ = func_src(html, 'setFullMapQuery')

print('v156 검사 —', path)

# ======================================================================
# ① 전체화면 언어 버튼 색 — 듣기가 끝나면 검정으로
# ======================================================================
print('\n[① 전체화면 언어 버튼 색]')
check('js_paint_fn', 'function paintBigMicBtns(){' in html, 'paintBigMicBtns() 한 곳에서 색을 정한다')
check('js_paint_hook', 'window.jbBigMicPaint = paintBigMicBtns;' in html,
      '바깥(2번 script)이 부를 수 있게 window.jbBigMicPaint 로 내놓는다')
check('js_bs_sync_calls', 'paintBigMicBtns();' in func_src(html, 'bsSyncLock'),
      'bsSyncLock 도 paintBigMicBtns 를 부른다')
check('js_no_inline_on', "sb.className = bsLockSide('src') ? 'on' : '';" not in html,
      '예전처럼 bsSyncLock 안에서 직접 .on 을 쓰지 않는다')
for nm, src in (('clearMicLock', CLEAR), ('stopRecog', STOPRECOG),
                ('stateOf', STATEOF), ('startListen', STARTLISTEN)):
    check('js_hook_' + nm, 'paintBigMicBtnsSafe()' in src, '%s 에서 색을 다시 칠한다' % nm)
check('js_safe_fn', 'window.jbBigMicPaint' in SAFE, 'paintBigMicBtnsSafe = 창구 호출')

HARNESS1 = r'''
var __els = {};
function mkEl(id){
  var e = { id:id, className:'', textContent:'', hidden:false, title:'', dataset:{} };
  __els[id] = e; return e;
}
function q(id){ return __els[id] || null; }
mkEl('bigSrcMicBtn'); mkEl('bigTgtMicBtn');
__els.bigSrcMicBtn.textContent = '한국어';
__els.bigTgtMicBtn.textContent = '태국어';
var lockedListen = false, which = null;
var winHook = null;
var window = { get jbBigMicPaint(){ return winHook; } };
var r = {};
function t(k, v){ r[k] = v; }
function el(id){ return __els[id]; }
'''

JS1 = '\n'.join([
    HARNESS1,
    func_src(html, 'bsLockSide'),
    func_src(html, 'paintBigMicBtns'),
    SAFE,
    r'''
/* ---- 아직 아무 것도 안 켜짐: 둘 다 기본(검정) ---- */
t('idle_src', el('bigSrcMicBtn').className);
t('idle_tgt', el('bigTgtMicBtn').className);
t('idle_ret', paintBigMicBtns());

/* ---- 한국어를 눌러 듣는 중: 그 방향만 주황(.on) ---- */
lockedListen = true; which = 'src';
t('src_ret', paintBigMicBtns());
t('src_cls', el('bigSrcMicBtn').className);
t('src_other', el('bigTgtMicBtn').className);
t('src_label_kept', el('bigSrcMicBtn').textContent);

/* ---- 태국어로 바꿔 듣기: 주황이 옮겨간다 ---- */
which = 'tgt';
paintBigMicBtns();
t('tgt_cls', el('bigTgtMicBtn').className);
t('tgt_other', el('bigSrcMicBtn').className);

/* ---- 한 문장 듣고 켜놓기가 스스로 꺼졌다 (finishLockedTurn → clearMicLock) ---- */
lockedListen = false; which = 'tgt';
paintBigMicBtns();
t('off_cls', el('bigTgtMicBtn').className);
t('off_src', el('bigSrcMicBtn').className);
t('off_ret', paintBigMicBtns());

/* ---- 다시 켰다가 stopRecog 로 끊겨도 검정 ---- */
lockedListen = true; which = 'src';
paintBigMicBtns();
t('on_again', el('bigSrcMicBtn').className);
lockedListen = false;
paintBigMicBtns();
t('after_stop', el('bigSrcMicBtn').className);

/* ---- 바깥 함수(paintBigMicBtnsSafe)가 창구를 통해 같은 일을 한다 ---- */
winHook = null;
t('safe_none', paintBigMicBtnsSafe());
winHook = paintBigMicBtns;
lockedListen = true; which = 'src';
t('safe_on', paintBigMicBtnsSafe());
t('safe_cls', el('bigSrcMicBtn').className);
lockedListen = false;
t('safe_off', paintBigMicBtnsSafe());
t('safe_off_cls', el('bigSrcMicBtn').className);

JSON.stringify(r);
''',
])
res1 = json.loads(quickjs.Context().eval(JS1))
check('run1_idle', res1['idle_src'] == '' and res1['idle_tgt'] == '' and res1['idle_ret'] is False,
      '처음엔 둘 다 검정 (%r / %r)' % (res1['idle_src'], res1['idle_tgt']))
check('run1_src_on', res1['src_ret'] is True and res1['src_cls'] == 'on' and res1['src_other'] == '',
      '한국어 듣는 동안 그 버튼만 주황')
check('run1_label', res1['src_label_kept'] == '한국어', '언어 이름은 그대로 둔다')
check('run1_tgt_on', res1['tgt_cls'] == 'on' and res1['tgt_other'] == '', '태국어로 바뀌면 주황이 옮겨간다')
check('run1_off', res1['off_cls'] == '' and res1['off_src'] == '' and res1['off_ret'] is False,
      '문장이 끝나 켜놓기가 꺼지면 곧바로 검정 (%r)' % (res1['off_cls'],))
check('run1_after_stop', res1['on_again'] == 'on' and res1['after_stop'] == '',
      'stopRecog 로 끊겨도 검정으로 돌아간다')
check('run1_safe', res1['safe_none'] is False and res1['safe_on'] is True
      and res1['safe_cls'] == 'on' and res1['safe_off_cls'] == '',
      '바깥 clearMicLock·stopRecog 쪽도 같은 함수로 칠한다')

# ======================================================================
# ② 라이브 전체화면 — 🎤 음성 질문하기 + 문자로 질문하기
# ======================================================================
print('\n[② 라이브 질문]')
check('mk_live_bar_order', LIVE_MK.index('id="liveFullAskTop"') < LIVE_MK.index('id="liveFullRow"')
      < LIVE_MK.index('id="liveFullMapBtn"') < LIVE_MK.index('id="liveFullAskRow"'),
      '맨 아래 = 설명·음성질문 → 다시듣기·멈추기·끄기 → 지도 → 글 질문')
check('mk_live_ask_btn', 'id="liveFullAskBtn">🎤 음성 질문하기</button>' in LIVE_MK, '🎤 음성 질문하기')
check('mk_live_input', 'id="liveFullInput"' in LIVE_MK and 'id="liveFullSendBtn">질문</button>' in LIVE_MK,
      '글 질문칸 + 질문 버튼')
check('mk_live_explain_kept', 'id="liveFullExplainBtn">👀 이 화면 설명</button>' in LIVE_MK,
      '기존 👀 이 화면 설명 그대로')
check('mk_live_in_bar', '</div>\n  <div id="liveFullBar">' in LIVE_MK, '버튼 줄은 스크롤 밖 맨 아래')
check('css_live_ask_top', '#liveFullAskTop{display:flex;gap:6px}' in CSS, '한 줄에 반반 (360dp)')
check('css_live_input', '#liveFullInput{flex:1 1 auto;min-width:0;min-height:46px' in CSS, '질문칸 46px')
check('js_live_frame', 'captureAiLiveFrame()' in LIVEASK, '보낼 때 지금 카메라 프레임을 잡는다')
check('js_live_ask_call', "askAi(t, { photo: true, kind: 'live' });" in LIVEASK,
      'askAi(q, {photo:true, kind:\'live\'})')
check('js_live_thinking', 'liveFullThinking();' in LIVEASK, '기다리는 동안 초록 링')
check('js_ask_prompt_q', 'if(q) prompt += ' in ASKS, 'askAi 는 사진 질문을 프롬프트에 넣는다')
check('js_live_voice', 'liveFullAskText(got);' in func_src(html, 'liveFullVoiceAsk'),
      '음성 질문도 같은 길로 보낸다')
check('js_live_send', 'return liveFullAskText(q);' in LIVESEND, '질문 버튼 = 글 질문')

HARNESS2 = r'''
/* ==== v164 시험 도우미 — 화면 언어 사전(V160_T)은 이 시험에 넣지 않는다 (한국어 기본값 폴백) ==== */
function v164T(k, d){ try{ if(typeof v160T === 'function') return v160T(k, d); }catch(e){} return (d == null) ? String(k) : d; }
function v164F(k, v, d){ try{ if(typeof v160F === 'function') return v160F(k, v, d); }catch(e){} return (d == null) ? String(k) : d; }
function v164Online(){ return true; }
function v164OfflineText(){ return v164T('netOffline', '인터넷 연결을 확인해 주세요'); }
function v164OfflineToast(){ return v164OfflineText(); }
var __els = {};
function mk(id){ var e = { id:id, value:'', textContent:'', hidden:false, title:'', focus:function(){}, addEventListener:function(){} }; __els[id] = e; return e; }
function $(id){ return __els[id] || mk(id); }
var uiLang = 'ko';
var visible = true, captured = 0, thinks = 0, asks = [], toasts = [];
function liveFullVisible(){ return visible; }
function captureAiLiveFrame(){ captured++; return true; }
function liveFullThinking(){ thinks++; }
function askAi(q, o){ asks.push({ q:q, o:o || {} }); }
function toast(m){ toasts.push(String(m)); }
var r = {}; function t(k, v){ r[k] = v; }
mk('liveFullInput'); mk('liveFullAskBtn'); mk('liveFullSendBtn');
'''
JS2 = '\n'.join([HARNESS2, LIVEASK, LIVESEND, r'''
/* ---- 글 질문 ---- */
__els.liveFullInput.value = '이거 뭐야?';
t('send_ret', liveFullSend());
t('send_asks', asks.length);
t('send_q', asks.length ? asks[0].q : '');
t('send_kind', asks.length ? asks[0].o.kind : '');
t('send_photo', asks.length ? !!asks[0].o.photo : false);
t('send_frame', captured);
t('send_think', thinks);
t('send_cleared', __els.liveFullInput.value);

/* ---- 빈 질문 ---- */
asks = [];
t('empty_ret', liveFullSend());
t('empty_asks', asks.length);
t('empty_toast', toasts.length);

/* ---- 창이 닫혀 있으면 묻지 않는다 ---- */
visible = false;
__els.liveFullInput.value = '여기 어디야?';
t('hidden_ret', liveFullSend());
t('hidden_asks', asks.length);
t('hidden_frame', captured);

JSON.stringify(r);
'''])
res2 = json.loads(quickjs.Context().eval(JS2))
check('run2_send', res2['send_ret'] is True and res2['send_asks'] == 1, '질문 버튼 → 한 번 묻는다')
check('run2_q', res2['send_q'] == '이거 뭐야?' and res2['send_kind'] == 'live' and res2['send_photo'] is True,
      'kind=live · photo=true 로 보낸다')
check('run2_frame', res2['send_frame'] == 1, '보내기 전에 카메라 프레임을 한 번 잡는다')
check('run2_think', res2['send_think'] == 1, '기다리는 표시를 켠다')
check('run2_cleared', res2['send_cleared'] == '', '보내면 질문칸을 비운다')
check('run2_empty', res2['empty_ret'] is False and res2['empty_asks'] == 0 and res2['empty_toast'] == 1,
      '빈 질문은 안내만')
check('run2_hidden', res2['hidden_ret'] is False and res2['hidden_asks'] == 0
      and res2['hidden_frame'] == 1, '창이 닫혀 있으면 프레임도 안 잡고 안 묻는다')

# ======================================================================
# ③ 🗺️ 지도에서 보기 — 사진·라이브
# ======================================================================
print('\n[③ 사진·라이브 지도]')
check('mk_photo_map', 'id="photoFullMapBtn" hidden' in PHOTO_MK, '#photoFullModal 지도 버튼 (처음엔 숨김)')
check('mk_live_map', 'id="liveFullMapBtn" hidden' in LIVE_MK, '#liveFullModal 지도 버튼 (처음엔 숨김)')
check('js_map_from_askai', "setFullMapQuery(o.kind === 'live' ? 'live' : 'photo', parsed.query);" in ASKS,
      'askAi 가 [MAP: …] 를 전체화면 버튼으로 넘긴다')
check('js_map_from_photoask', "setFullMapQuery('photo', parsed.query);" in func_src(html, 'photoFullAskText'),
      '사진 추가 질문 답도 지도 버튼으로')
check('js_map_z_top', 'var FULL_MAP_Z = 1500;' in V156_MAP, '지도는 전체화면(1350·1360)보다 위 (1500)')
check('js_map_open', 'aiOpenMap(q, FULL_MAP_Z)' in V156_MAP, '앱 안 지도를 바로 연다')
check('js_map_css', '#liveFullMapBtn,#photoFullMapBtn{border:1.5px solid #3b82f6' in CSS, '파란 지도 버튼')
check('js_map_reset_open', "setFullMapQuery('photo', '');" in func_src(html, 'photoFullOpen'),
      '새 설명을 시작하면 지도 버튼은 숨긴다')

photo_q = re.search(r"var photoFullMapQ = '[^']*', liveFullMapQ = '[^']*';", html)
HARNESS3 = r'''
var __els = {};
function mk(id){ var e = { id:id, value:'', textContent:'', hidden:true, title:'', focus:function(){}, addEventListener:function(){} }; __els[id] = e; return e; }
function $(id){ return __els[id] || mk(id); }
var uiLang = 'ko';
var closed = [], liveStopped = 0, mapCalls = [];
function photoFullClose(){ closed.push('photo'); }
function stopAiLive(){ liveStopped++; __closedLive = true; }
function aiOpenMap(q, z){ mapCalls.push([q, z]); return true; }
var r = {}; function t(k, v){ r[k] = v; }
mk('photoFullMapBtn'); mk('liveFullMapBtn');
'''
JS3 = '\n'.join([
    HARNESS3,
    photo_q.group(0) if photo_q else "var photoFullMapQ = '', liveFullMapQ = '';",
    'var FULL_MAP_Z = 1500;',
    func_src(html, 'fullMapText'),
    func_src(html, 'paintFullMapBtn'),
    SETMAPQ,
    LIVEMAP,
    r'''
/* ---- 처음엔 둘 다 숨김 ---- */
t('init_photo', __els.photoFullMapBtn.hidden);
t('init_live', __els.liveFullMapBtn.hidden);

/* ---- 장소가 있으면 그 이름으로 버튼이 보인다 ---- */
setFullMapQuery('photo', '[방콕] 카오산로드');
t('photo_shown', __els.photoFullMapBtn.hidden === false);
t('photo_text', __els.photoFullMapBtn.textContent);
t('other_still_hidden', __els.liveFullMapBtn.hidden === true);

setFullMapQuery('live', '  왓   아룬 ');
t('live_shown', __els.liveFullMapBtn.hidden === false);
t('live_text', __els.liveFullMapBtn.textContent);

/* ---- 누르면 전체화면을 닫고 지도(1500)를 연다 ---- */
t('open_photo_ret', fullMapOpen('photo'));
t('open_photo_closed', closed.join(','));
t('open_photo_call', mapCalls.length ? mapCalls[0][0] : '');
t('open_photo_z', mapCalls.length ? mapCalls[0][1] : 0);

/* ---- 라이브는 카메라를 끄고 지도를 연다 ---- */
t('open_live_ret', fullMapOpen('live'));
t('open_live_stopped', liveStopped);
t('open_live_call', mapCalls.length > 1 ? mapCalls[1][0] : '');

/* ---- 장소가 없으면 아무 것도 열지 않는다 ---- */
setFullMapQuery('live', '');
t('cleared_hidden', __els.liveFullMapBtn.hidden === true);
t('empty_open', fullMapOpen('live'));
t('empty_calls', mapCalls.length);

JSON.stringify(r);
''',
])
res3 = json.loads(quickjs.Context().eval(JS3))
check('run3_init', res3['init_photo'] is True and res3['init_live'] is True, '처음엔 둘 다 숨김')
check('run3_photo', res3['photo_shown'] is True
      and res3['photo_text'] == '🗺️ 지도에서 보기 · [방콕] 카오산로드' and res3['other_still_hidden'] is True,
      '사진 = 그 장소 이름으로 보인다 (%r)' % (res3['photo_text'],))
check('run3_live', res3['live_shown'] is True and res3['live_text'] == '🗺️ 지도에서 보기 · 왓 아룬',
      '라이브 = 공백 정리해서 (%r)' % (res3['live_text'],))
check('run3_open_photo', res3['open_photo_ret'] is True and res3['open_photo_closed'] == 'photo'
      and res3['open_photo_call'] == '[방콕] 카오산로드' and res3['open_photo_z'] == 1500,
      '사진을 닫고 지도를 1500 으로 연다')
check('run3_open_live', res3['open_live_ret'] is True and res3['open_live_stopped'] == 1
      and res3['open_live_call'] == '왓 아룬', '라이브는 카메라를 끄고 지도를 연다')
check('run3_empty', res3['cleared_hidden'] is True and res3['empty_open'] is False
      and res3['empty_calls'] == 2, '장소가 없으면 버튼도 지도도 없다')

# ======================================================================
# ④ 스피커 에코 — 읽는 중에는 마이크를 열지 않는다
# ======================================================================
print('\n[④ 스피커 에코 방지]')
check('js_gap_const', 'var V156_SPEAK_GAP_MS = 1000;' in V156_ECHO, '읽은 뒤 1000ms 쉰다 (v180)')
check('js_start_quiet', STARTLISTEN.index('v156QuietForListen()') < STARTLISTEN.index('stopRecog();'),
      'startListen 은 읽던 소리를 먼저 끊는다')
check('js_start_hold_abort', 'v156HoldAbortTimers()' in STARTLISTEN, '새 듣기는 손 뗀 꼬리 타이머를 정리한다')
check('js_dialog_guard', 'if(typeof v156SpeakHold === \'function\' && v156SpeakHold()){' in DIALOGSTART
      and 'v156DeferDialog(keepText);' in DIALOGSTART, '자동모드는 읽는 중에 마이크를 열지 않는다')
check('js_defer_gap', 'V156_SPEAK_GAP_MS' in func_src(html, 'v156DeferDialog'), '미룰 때도 450ms')
check('js_dialoghandle_gap', DIALOGHANDLE.count('setTimeout(dialogStart, v327Gap(V156_SPEAK_GAP_MS))') >= 3
      and 'setTimeout(dialogStart, 350)' not in DIALOGHANDLE,
      '자동모드 다음 턴은 읽기가 끝난 뒤 450ms (%d곳 · v327 이어폰 600ms)'
      % DIALOGHANDLE.count('setTimeout(dialogStart, v327Gap(V156_SPEAK_GAP_MS))'))
check('js_quiet_fn', 'stopSpeak()' in func_src(html, 'v156QuietForListen'), '읽던 소리를 끊는다')

HARNESS4 = r'''
var __now = 0, __seq = 1, __timers = [];
function setTimeout(fn, ms){ var id = __seq++; __timers.push({ id:id, fn:fn, at:__now + (ms||0), ms:ms||0 }); return id; }
function clearTimeout(id){ for(var i = __timers.length - 1; i >= 0; i--){ if(__timers[i].id === id) __timers.splice(i, 1); } }
function pendingDelays(){ var a = []; for(var i = 0; i < __timers.length; i++) a.push(__timers[i].ms); return a; }
function advance(ms){
  var target = __now + ms;
  for(;;){
    var best = null;
    for(var i = 0; i < __timers.length; i++){
      var t = __timers[i];
      if(t.at > target) continue;
      if(!best || t.at < best.at || (t.at === best.at && t.id < best.id)) best = t;
    }
    if(!best) break;
    __now = best.at; __timers.splice(__timers.indexOf(best), 1); best.fn();
  }
  __now = target;
}
var dialogOn = true, listening = false, speaking = false, recog = null, restartTimer = null;
var srMade = 0, stops = 0;
function SR(){ srMade++; }
function toast(){}
function dialogLabel(){}
function stopRecog(){ recog = null; listening = false; }
function clearDialogSilence(){}
function gatherTxt(){ return ''; }
var gatherTxtVar = '', interimBuf = '', dialogFinalizing = false, dialogLastSpeechAt = -1;
var srNotAllowedRetry = 0, dialogSessionInterim = false, dialogNativeFinalCame = false;
function langInfo(c){ return { name:c, speak:c }; }
var listenLang = 'ko';
function dialogHandle(){}
function armGatherTimer(){}
function updateMicLangHint(){}
function paintHeartbeat(){}
function dialogSilenceMs(){ return 700; }
var AND = { setSilenceMs: function(){} };
function stopSpeak(){ speaking = false; stops++; }
var r = {}; function t(k, v){ r[k] = v; }
'''
JS4 = '\n'.join([
    HARNESS4,
    V156_ECHO,
    DIALOGSTART,
    r'''
/* ---- 읽는 중이면 읽던 소리를 끊고 마이크를 열지 않는다 ---- */
speaking = true;
stops = 0;
t('quiet_was', v156QuietForListen());
t('quiet_stops', stops);
t('quiet_speaking', speaking);
t('quiet_hold', v156SpeakHold());

/* ---- 읽지 않을 때는 끊을 것도 없다 ---- */
stops = 0;
speaking = false;
t('quiet_none', v156QuietForListen());
t('quiet_none_stops', stops);

/* ---- 자동모드: 읽는 중에 부르면 마이크를 열지 않고 1000ms 뒤로 미룬다 ---- */
srMade = 0; __timers.length = 0; speaking = true;
dialogStart();
t('defer_sr', srMade);
t('defer_timer', pendingDelays().join(','));

/* ---- 그 1000ms 뒤에는 정상으로 연다 ---- */
speaking = false;
advance(1000);
t('after_sr', srMade);

JSON.stringify(r);
''',
])
res4 = json.loads(quickjs.Context().eval(JS4))
check('run4_quiet', res4['quiet_was'] is True and res4['quiet_stops'] == 1 and res4['quiet_speaking'] is False,
      '읽던 소리를 한 번 끊고 speaking=false')
check('run4_hold', res4['quiet_hold'] is False, '끊은 뒤에는 읽는 중이 아니다')
check('run4_none', res4['quiet_none'] is False and res4['quiet_none_stops'] == 0, '읽지 않으면 아무 것도 안 끊는다')
check('run4_defer', res4['defer_sr'] == 0 and res4['defer_timer'] == '1000',
      '읽는 중에는 인식기를 만들지 않고 1000ms 뒤로 (%r)' % (res4['defer_timer'],))
check('run4_after', res4['after_sr'] == 1, '1000ms 뒤에는 마이크를 연다')

# ---- ④-b 방금 읽어 준 그 문장이 마이크로 되돌아온 것(스피커 에코)은 버린다 ----
print('\n[④-b 스피커 에코 걸러내기]')
SPEAK = func_src(html, 'speakText')
check('js_echo_note', 'v156NoteSpoken(text)' in SPEAK, '읽어 준 문장을 기억한다')
check('js_echo_guard', 'v156IsSpeakerEcho(q)' in DIALOGHANDLE
      and DIALOGHANDLE.index('v156IsSpeakerEcho(q)') < DIALOGHANDLE.index('isRepeatHeard(q)'),
      '자동모드는 반복 검사보다 먼저 에코를 버린다')
check('js_echo_window', 'var V156_ECHO_WINDOW_MS = 3000;' in V156_FILTER, '읽고 3초 안의 소리만 에코로 본다')
check('js_echo_sim', 'var V156_ECHO_SIM = 0.82;' in V156_FILTER, '유사도 0.82 이상')
check('js_echo_retry', 'setTimeout(dialogStart, v327Gap(V156_SPEAK_GAP_MS))' in DIALOGHANDLE, '버린 뒤 다시 듣기만')

HARNESS6 = r'''
var __now = 1000000;
var Date = { now: function(){ return __now; } };
var r = {}; function t(k, v){ r[k] = v; }
'''
JS6 = '\n'.join([
    HARNESS6,
    CLEAN_BLK,
    V156_FILTER,
    r'''
/* ---- 읽어 준 문장을 기억하고, 그대로 되돌아온 소리는 에코로 본다 ---- */
t('note', v156NoteSpoken('The translator is strange'));
t('echo_same', v156IsSpeakerEcho('The translator is strange'));
t('echo_case', v156IsSpeakerEcho('the translator is strange.'));
t('echo_other', v156IsSpeakerEcho('Where is the station'));
t('echo_empty', v156IsSpeakerEcho(''));

/* ---- 3초가 지나면 사람이 말한 것으로 본다 ---- */
__now = __now + 3001;
t('echo_late', v156IsSpeakerEcho('The translator is strange'));
__now = __now + 100;
t('note_late', v156NoteSpoken('감사합니다'));
t('echo_kr', v156IsSpeakerEcho('감사합니다'));
t('echo_kr_other', v156IsSpeakerEcho('안녕하세요'));

JSON.stringify(r);
''',
])
res6 = json.loads(quickjs.Context().eval(JS6))
check('run6_note', res6['note'] is True, '읽은 문장을 기억')
check('run6_echo', res6['echo_same'] is True and res6['echo_case'] is True,
      '같은 문장(대소문자·문장부호 무시)은 에코')
check('run6_other', res6['echo_other'] is False and res6['echo_empty'] is False,
      '다른 말·빈 말은 에코가 아니다')
check('run6_late', res6['echo_late'] is False, '3초가 지나면 에코로 보지 않는다')
check('run6_kr', res6['echo_kr'] is True and res6['echo_kr_other'] is False,
      '한국어도 같은 규칙')

# ======================================================================
# ⑤ 손 뗀 꼬리 — 250ms 유지 + 마무리 오면 즉시 · 상한 450ms
# ======================================================================
print('\n[⑤ 손 뗀 꼬리]')
check('js_tail_const', 'var V156_HOLD_TAIL_MS = 250;' in V156_ECHO, '꼬리 250ms')
check('js_final_const', 'var V156_HOLD_FINAL_MAX_MS = 450;' in V156_ECHO, '마무리 대기 상한 450ms')
check('js_hold_release', 'v156HoldRelease(w)' in HOLDEND, 'holdEnd 가 꼬리 경로로 넘긴다')
check('js_hold_reason', 'v156HoldTailReason(reason)' in HOLDEND, '진짜 손 뗀 신호만 꼬리를 준다')
check('js_hold_lock_guard', '!lockedListen && w && v156HoldTailReason(reason)' in HOLDEND,
      '켜놓기에는 끼어들지 않는다')
check('js_hold_final', 'return pcCutNow(w || \'src\');' in func_src(html, 'v156HoldFinal'),
      '마무리가 안 오면 모인 글로 확정')

HARNESS5 = r'''
var __now = 0, __seq = 1, __timers = [];
function setTimeout(fn, ms){ var id = __seq++; __timers.push({ id:id, fn:fn, at:__now + (ms||0), ms:ms||0 }); return id; }
function clearTimeout(id){ for(var i = __timers.length - 1; i >= 0; i--){ if(__timers[i].id === id) __timers.splice(i, 1); } }
function pendingDelays(){ var a = []; for(var i = 0; i < __timers.length; i++) a.push(__timers[i].ms); return a; }
function advance(ms){
  var target = __now + ms;
  for(;;){
    var best = null;
    for(var i = 0; i < __timers.length; i++){
      var t = __timers[i];
      if(t.at > target) continue;
      if(!best || t.at < best.at || (t.at === best.at && t.id < best.id)) best = t;
    }
    if(!best) break;
    __now = best.at; __timers.splice(__timers.indexOf(best), 1); best.fn();
  }
  __now = target;
}
var speaking = false, which = 'src', listening = true;
var recog = { stop: function(){ stopped++; } };
var lastPartialAt = 0, partialText = '', partialCommitted = false, heard = true;
var input = { value: '' }, stopped = 0, cut = 0, closed = 0;
function stopSpeak(){ speaking = false; }
function stopListen(){ stopped++; }
function pcCutNow(w){ cut++; partialCommitted = true; return true; }
function toast(){}
var r = {}; function t(k, v){ r[k] = v; }
'''
JS5 = '\n'.join([
    HARNESS5,
    V156_ECHO,
    r'''
/* ---- 손을 뗀 순간: 250ms 꼬리만 걸고 아직 안 끊는다 ---- */
lastPartialAt = 120; partialText = '마지막'; partialCommitted = false;
t('release_ret', v156HoldRelease('src'));
t('release_delays', pendingDelays().join(','));
t('release_cut', cut);
t('release_stop', stopped);

/* ---- 250ms 뒤: 정상 정지 + 마무리 대기 450ms ---- */
advance(250);
t('cut_stop', stopped);
t('cut_now', cut);
t('cut_delays', pendingDelays().join(','));

/* ---- 마무리가 끝내 안 오면 상한에서 지금 글로 번역 ---- */
advance(450);
t('final_cut', cut);
t('final_text', partialText);

/* ---- 이미 확정된 문장이면 꼬리를 주지 않는다 ---- */
partialCommitted = true; cut = 0; stopped = 0; __timers.length = 0;
t('done_ret', v156HoldRelease('src'));
t('done_timers', __timers.length);

/* ---- 받아 적은 말이 없으면 예전처럼 마무리를 기다린다 (상한 타이머 없음) ---- */
partialCommitted = false; lastPartialAt = 0; cut = 0; stopped = 0; __timers.length = 0;
v156HoldRelease('src');
advance(250);
t('none_stop', stopped);
t('none_cut', cut);
t('none_timers', __timers.length);

JSON.stringify(r);
''',
])
res5 = json.loads(quickjs.Context().eval(JS5))
check('run5_release', res5['release_ret'] is True and res5['release_delays'] == '250'
      and res5['release_cut'] == 0 and res5['release_stop'] == 0,
      '손 떼면 250ms 꼬리만 (아직 안 끊는다)')
check('run5_cut', res5['cut_stop'] == 1 and res5['cut_now'] == 0
      and res5['cut_delays'] == '450', '250ms 뒤 정상 정지 + 마무리 450ms 대기')
check('run5_final', res5['final_cut'] == 1, '상한에서 모인 글로 한 번 번역')
check('run5_done', res5['done_ret'] is False and res5['done_timers'] == 0,
      '이미 확정된 문장은 더 끌지 않는다')
check('run5_none', res5['none_stop'] == 1 and res5['none_cut'] == 0 and res5['none_timers'] == 0,
      '받아 적은 말이 없으면 마무리만 기다린다')

# ======================================================================
# ⑥ 버전 · 파일 · 문법
# ======================================================================
print('\n[⑥ 버전 · 문법]')
check('ver_code', 'versionCode = 184' in gradle, 'versionCode 156')
check('ver_name', 'versionName = "1.8.4"' in gradle, 'versionName 1.5.6')
check('ver_footer', 'June bee Version 1.8.4' in html, '하단 June bee Version 1.8.4')
check('same_asset', os.path.exists(ASSETS) and open(ASSETS, 'rb').read() == open(path, 'rb').read(),
      'index.html == assets/index.html')

scripts = re.findall(r'<script(?:\s[^>]*)?>(.*?)</script>', html, re.S)
bad = 0
for b in scripts:
    try:
        esprima.parseScript(b)
    except Exception as e:                                  # noqa: BLE001
        bad += 1
        print('     esprima:', e)
check('esprima', bad == 0, '스크립트 %d블록 문법 통과' % len(scripts))

print()
if fails:
    print('실패 %d / %d — %s' % (len(fails), checks[0], ', '.join(fails)))
    sys.exit(1)
print('모두 통과 (%d개)' % checks[0])
