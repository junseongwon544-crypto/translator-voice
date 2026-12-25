# -*- coding: utf-8 -*-
"""v285 검사 — June bee v285 (1.0.156) 🧳 비서 모드 무료 스위치 · 🍽️ 맛집 후기 게시판 · 보충 수정

  ① 버전 285 / 1.0.156 · 최상단 🍽️ June bee v285 공지 7개 국어 · 문법 · assets 바이트 일치
  ② 🧳 비서 모드 무료 ON/OFF 스위치 — 번역기 맨 위(#v285ModeSwitch) · v175 PRO 잠금 해제(다른 PRO 는 그대로)
     · 탭 전환 v175Switch(next, true) + 토스트 + v175Paint 동기화 (quickjs)
  ③ 3단 순환 스와이프 — OFF: 번역기→여행 비서→커뮤니티→번역기 · ON: 여행 비서→커뮤니티→번역기→여행 비서
     · aiSwipeFire 양방향(quickjs) · 비서 모드 ON 에서 번역기 오른쪽 스와이프 → 커뮤니티
  ④ 🍽️ 맛집 후기 게시판(q_reviews) — 부채꼴 🍽️ · 모달 구성 · 7개 국어 V285_T · 자동 지역 필터 ①GPS→②항공권→③전체
     · 별점 1~5 · 태그 5종 · Canvas 800px JPEG 압축(≤150KB) · 워커 /community/reviews(X-JB-App-Token) + 로컬 폴백(quickjs)
  ⑤ 보충 수정 — 「어떻게 시작할까요?」 [취소]/[확인] (취소=모달 닫기) · 첫 실행 설명서 오른쪽→왼쪽 다음 단계 / 왼쪽→오른쪽 이전 단계
  ⑥ 워커 패치 — work/worker-patches/june-bee-ai-food-reviews-patch.js + FOOD_REVIEWS_API_SPEC.md + quickjs 라우트 시뮬레이션

  python3 tests/v285_food_reviews_and_assistant_mode.py [index.html 경로]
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
GRADLE_TXT = open(GRADLE, encoding='utf-8').read() if os.path.exists(GRADLE) else ''
PATCH = os.path.join(ROOT, '..', 'worker-patches', 'june-bee-ai-food-reviews-patch.js')
SPEC = os.path.join(ROOT, '..', 'worker-patches', 'FOOD_REVIEWS_API_SPEC.md')
PATCH_TXT = open(PATCH, encoding='utf-8').read() if os.path.exists(PATCH) else ''
SPEC_TXT = open(SPEC, encoding='utf-8').read() if os.path.exists(SPEC) else ''

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[가-힣]')
checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-104s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-104s %s' % (name, detail))


def cut(a, b, src=None, start=0):
    src = html if src is None else src
    i = src.find(a, start)
    if i < 0:
        return ''
    j = src.find(b, i + len(a))
    return src[i:j] if j >= 0 else src[i:]


def brace_from(src, i):
    if i < 0:
        return ''
    j = src.find('{', i)
    if j < 0:
        return ''
    depth, k, in_str, in_line, in_blk = 0, j, None, False, False
    while k < len(src):
        c = src[k]
        n = src[k + 1] if k + 1 < len(src) else ''
        if in_line:
            if c == '\n':
                in_line = False
            k += 1
            continue
        if in_blk:
            if c == '*' and n == '/':
                in_blk = False
                k += 2
                continue
            k += 1
            continue
        if in_str:
            if c == '\\':
                k += 2
                continue
            if c == in_str:
                in_str = None
            k += 1
            continue
        if c == '/' and n == '/':
            in_line = True
            k += 2
            continue
        if c == '/' and n == '*':
            in_blk = True
            k += 2
            continue
        if c in '\'"`':
            in_str = c
        elif c == '{':
            depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0:
                return src[i:k + 1]
        k += 1
    return ''


def func_src(src, name):
    i = src.find('\n  function ' + name + '(')
    if i >= 0:
        m = re.search(r'\n  (?:function |/\*|\(function|window\.|[A-Za-z_$][\w$]*\s*=)', src[i + 3:])
        j = (i + 3 + m.start()) if m else len(src)
        return src[i:j]
    i = src.find('function ' + name + '(')
    return brace_from(src, i) if i >= 0 else ''


# ======================================================================
print('\n[① 버전 285 / 1.0.156 · 최상단 🍽️ v285 공지 7개 국어 · 문법 · assets]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 356 · versionName 1.0.156',
      vc is not None and int(vc.group(1)) == 356 and vn is not None and vn.group(1) == '1.0.156',
      (vc.group(1) if vc else '') + ' / ' + (vn.group(1) if vn else ''))
check('1.0.156 정확히 9군데 · 1.0.84 잔존 0 · 폴백/상수 285',
      html.count('1.0.156') == 9 and html.count('1.0.84') == 0
      and "ver = '1.0.' + '156'" in html and "var V265_VERSION = '1.0.' + '156', V265_VERSION_CODE = 356;" in html,
      str(html.count('1.0.156')))
cards = re.findall(r'🍽️ June bee v285 [^<]*</b><span class="ntx">([^<]*)</span>', html)
ko_keys = ['비서 모드', '무료', 'ON/OFF', '여행 비서', '커뮤니티', '번역기', '맛집 후기', 'GPS', '항공권', '도착 도시',
           '별점', '#혼밥', '#가성비', '#한국어메뉴', '#카드가능', '#웨이팅', '구글맵', '도움됐어요', '800px', '로컬 미리보기',
           '[취소]', '[확인]', '오른쪽→왼쪽', '왼쪽→오른쪽', '이전 설명']
missing = [k for k in ko_keys if not cards or k not in cards[0]]
check('v285 공지 7개 국어 · 비한국어 한글 0건 · 한국어에 비서 모드·맛집 후기·보충 수정([취소]/[확인]·설명서 방향) 모두',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)] and not missing,
      str(len(cards)) + ' missing=' + str(missing[:5]))
check('v285 공지가 각 언어 맨 위 · 그 아래 v284·v283 유지 · 7개',
      all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v355 " % lg) in html for lg in LANGS[1:])
      and "noticeBody:{ko:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v355 업데이트" in html
      and html.count('🍽️ June bee v285 ') == 7 and html.count('⚡ June bee v284 ') == 7 and html.count('✨ June bee v283 ') == 7
      and html.find('🍽️ June bee v285 ') < html.find('⚡ June bee v284 ') < html.find('✨ June bee v283 '))
cards277 = re.findall(r'✨ June bee v277 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v277 공지도 v285 방향으로 갱신 — 한국어에 오른쪽→왼쪽·이전 단계·닫기 유지 · 비한국어 한글 0',
      len(cards277) == 7 and not [c[:20] for i, c in enumerate(cards277) if i > 0 and HANGUL.search(c)]
      and all(k in cards277[0] for k in ['오른쪽→왼쪽', '왼쪽→오른쪽', '이전 단계', '5.8초', '부채꼴', '✕', '설명 닫기'])
      and '오른쪽으로 밀면 다음' not in cards277[0], str(len(cards277)))
blocks_js = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js, err = True, ''
for bi, b in enumerate(blocks_js):
    try:
        esprima.parseScript(b)
    except Exception as e:  # noqa: BLE001
        ok_js, err = False, 'block %d: %s' % (bi, str(e)[:140])
        break
check('esprima — 모든 <script> 문법 통과 (%d블록)' % len(blocks_js), ok_js, err)
check('index.html == android/app/src/main/assets/index.html 바이트 일치',
      os.path.exists(ASSETS) and open(ASSETS, 'rb').read() == open(path, 'rb').read())

# ======================================================================
print('\n[② 🧳 비서 모드 무료 ON/OFF 스위치 — 번역기 맨 위 · v175 무료 개방 · quickjs 전환]')
# ======================================================================
wrap_head = cut('<div class="wrap">', '<header>', html)
fan_set = cut('  var V215_SET_FAN = {', '] };', html)
check('v287 — 맨 위 #v285ModeBar/#v285ModeSwitch 제거 · ⚙️ 꾹 누르기 부채꼴(V215_SET_FAN) 🚕 택시 · 🧳 비서 모드(modeToggle) · 🌙 다크 로 이동',
      'id="v285ModeBar"' not in html and 'id="v285ModeSwitch"' not in html
      and 'id="v285ModeBar"' not in wrap_head
      and "{ id:'taxi', ico:'🚕', k:'q_taxi' }" in fan_set and "{ id:'modeToggle', ico:'🧳', k:'q_modeToggle' }" in fan_set
      and "{ id:'themeToggle', ico:'🌙', k:'q_themeToggle' }" in fan_set and 'mapToggle' not in fan_set)
check('부채꼴 🧳 비서 모드 — ON/OFF 라벨(q_modeToggle/q_modeToggleOn 7개 국어) · .on 스타일 · v215Run(modeToggle) → v285ModeToggle · v175Paint → v287SyncFanMode 동기화',
      all((k + ':{') in html for k in ['q_modeToggle', 'q_modeToggleOn'])
      and '#v215FanItems .v215fanItem[data-v215-item="modeToggle"].on{' in html
      and "if(a === 'modeToggle')" in html and 'v285ModeToggle()' in html and 'v287SyncFanMode()' in html
      and "if(typeof v287SyncFanMode === 'function') v287SyncFanMode(mode);" in html)
check('CSS — .v285modebar/.v285modesw/.v285mswtrack/.v285mswknob · ON(aria-checked=true) 색/노브 이동 · 무료 배지 #v175HomeBox .v285free',
      all(x in html for x in ['.v285modebar{', '.v285modesw{', '.v285mswtrack{', '.v285mswknob{',
                              '.v285modesw[aria-checked="true"]{', '.v285modesw[aria-checked="true"] .v285mswknob{transform:translateX(14px)}',
                              '#v175HomeBox .v175pro.v285free{']) and '.v285modesw[aria-checked="true"] .v285mswtrack{background:var(--accent)}' in html)
pu = func_src(html, 'v175ProUnlocked')
sw = func_src(html, 'v175Switch')
check('v175ProUnlocked() → 항상 true (비서 모드 무료 개방 · 다른 PRO 기능 잠금은 그대로)',
      'return true;' in pu and 'jbProUnlocked' not in pu)
check('v175Switch — jbRequirePro(\'homeMode\') 잠금 제거 · silent 인자(스위치는 자체 토스트) · v175Paint + v175CloseSettings + open/close assistant',
      "jbRequirePro('homeMode')" not in sw and 'function v175Switch(mode, silent)' in sw
      and 'v175HomeModeSetRaw(mode);' in sw and 'v175Paint();' in sw and 'v175CloseSettings();' in sw
      and '&& !silent' in sw and 'v175OpenAssistant();' in sw and 'v175CloseAssistant();' in sw)
check('v175HomeBox 무료 배지 (PRO → 무료 · v285free) · desc 무료 문구 · V160_T v285Mode* 키들',
      '<span id="v175HomePro" class="v175pro v285free">무료</span>' in html
      and 'PRO (30일 무료 체험에 포함)' not in html
      and all((k + ':{') in html for k in ['v285ModeLab', 'v285ModeAria', 'v285ModeOn', 'v285ModeOff', 'v285ModeToastOn', 'v285ModeToastOff', 'v285FreeBadge']))
mode_keys = ['v285ModeLab', 'v285ModeAria', 'v285ModeToastOn', 'v285ModeToastOff', 'v285FreeBadge', 'v175HomeDesc']
bad7 = []
for k in mode_keys:
    m = re.search(r'^    %s:\{([^\n]*)\},' % re.escape(k), html, re.M)
    row = m.group(0) if m else ''
    vals = re.findall(r"(ko|en|ja|zh|th|vi|es):'([^']*)'", row)
    if len(vals) != 7:
        bad7.append(k + ':count=' + str(len(vals)))
    for lg, v in vals:
        if lg != 'ko' and HANGUL.search(v):
            bad7.append(k + ':' + lg)
check('비서 모드 문구 7개 국어 (v285ModeLab/Aria/ToastOn/ToastOff/FreeBadge/v175HomeDesc) · 비한국어 한글 0',
      not bad7, str(bad7[:5]))
check('v160ApplyExtraUi — v175HomePro v285FreeBadge · 부채꼴 모드 항목은 v287SyncFanMode 가 상태를 칠한다',
      "txt('v175HomePro', 'v285FreeBadge');" in html and 'v285ModeSwitch' not in html)
paint = func_src(html, 'v175Paint')
check('v175Paint — v287SyncFanMode(mode) 로 부채꼴 🧳 비서 모드 항목 라벨·스타일 동기화 (설정 여행비서 기본과 같은 저장값)',
      "if(typeof v287SyncFanMode === 'function') v287SyncFanMode(mode);" in paint
      and 'v285ModeSwitch' not in paint and 'v285ModeBar' not in paint)
sync = func_src(html, 'v287SyncFanMode')
check('v287SyncFanMode — [data-v215-item=modeToggle] 라벨 q_modeToggleOn/q_modeToggle · .on 클래스 · aria-label/title · .v215fanTxt 갱신',
      '[data-v215-item="modeToggle"]' in sync and "v215T(on ? 'q_modeToggleOn' : 'q_modeToggle')" in sync
      and "b.classList.add('on')" in sync and 'b.setAttribute(\'aria-label\', lab)' in sync and "querySelector('.v215fanTxt')" in sync)
check('v285ModeToggle — v175Switch(next, true) + 토스트(v285ModeToastOn/Off) · 부채꼴 항목 클릭(v215Run modeToggle)이 바로 호출',
      "if(a === 'modeToggle')" in html and 'function v285ModeToggle()' in html
      and "v175Switch(next, true)" in html and "v285ModeToastOn' : 'v285ModeToastOff'" in html)

T175_H = r'''
var window = {};
var __ls = {};
var localStorage = { getItem:function(k){ return __ls[k]===undefined?null:__ls[k]; }, setItem:function(k,v){ __ls[k]=String(v); }, removeItem:function(k){ delete __ls[k]; } };
var __toasts = [];
function toast(m){ __toasts.push(String(m)); }
function v175T(k, d){ return d == null ? k : d; }
function v215T(k, d){ return d == null ? k : d; }
function v215Toast(m){ __toasts.push(String(m)); }
var JB175_HOME_KEY = 'jb175_home_mode_v1';
function EL(id){ var e = { id:id, textContent:'', title:'', attrs:{}, _cls:{},
  classList:{ add:function(c){ e._cls[c]=1; }, remove:function(c){ delete e._cls[c]; }, contains:function(c){ return !!e._cls[c]; } },
  setAttribute:function(k,v){ e.attrs[k]=String(v); } }; return e; }
var __els = { v175HomeTranslator:EL('v175HomeTranslator'), v175HomeAssistant:EL('v175HomeAssistant'), v175HomeBox:EL('v175HomeBox') };
function v175El(id){ return __els[id] || null; }
var __syncMode = '';
function v287SyncFanMode(mode){ __syncMode = String(mode || ''); return true; }
function v175SetOn(el, on){ if(el){ if(on) el.classList.add('on'); else el.classList.remove('on'); el.setAttribute('aria-pressed', on ? 'true' : 'false'); } }
function v175CloseSettings(){ __calls.push('closeSet'); return true; }
function v175OpenAssistant(){ __calls.push('openA'); return true; }
function v175CloseAssistant(){ __calls.push('closeA'); return true; }
function jbRequirePro(){ return false; }  /* PRO 잠금이 걸려도 통과해야 한다 */
var __calls = [];
function v175HomeModeGet(){ return localStorage.getItem(JB175_HOME_KEY) === 'assistant' ? 'assistant' : 'translator'; }
function v175HomeModeSetRaw(m){ try{ localStorage.setItem(JB175_HOME_KEY, m === 'assistant' ? 'assistant' : 'translator'); }catch(e){} return m; }
'''
V175_FUNCS = '\n'.join(func_src(html, n) for n in ['v175ProUnlocked', 'v175HomeModeSafe', 'v175Paint', 'v175Switch', 'v285ModeToggle'])
try:
    ctx = quickjs.Context()
    ctx.eval(T175_H + V175_FUNCS)
    q = json.loads(ctx.eval(r'''(function(){
      var out = {};
      out.pro = v175ProUnlocked();
      out.sw1 = v175Switch('assistant', true);
      out.mode1 = localStorage.getItem(JB175_HOME_KEY);
      out.sync1 = __syncMode;
      out.toasts1 = __toasts.length;
      out.calls1 = __calls.join(',');
      out.tog = v285ModeToggle();
      out.mode2 = localStorage.getItem(JB175_HOME_KEY);
      out.sync2 = __syncMode;
      out.lastToast = __toasts[__toasts.length - 1] || '';
      out.tog2 = v285ModeToggle();
      out.lastToast2 = __toasts[__toasts.length - 1] || '';
      return JSON.stringify(out);
    })()'''))
    check('quickjs: v175ProUnlocked=true · jbRequirePro=false 여도 v175Switch(\'assistant\', true) → true · 저장 assistant · 부채꼴 동기화(assistant) · 설정 닫힘·비서 열림 · 조용히(토스트 0)',
          q.get('pro') is True and q.get('sw1') is True and q.get('mode1') == 'assistant'
          and q.get('sync1') == 'assistant'
          and q.get('toasts1') == 0 and q.get('calls1') == 'closeSet,openA', str({k: q.get(k) for k in ['pro','sw1','mode1','sync1','toasts1','calls1']}))
    check('quickjs: v285ModeToggle — assistant→translator 전환 · 부채꼴 동기화(translator) · 토스트 v285ModeToastOff · 다시 누르면 ON 토스트',
          q.get('tog') is True and q.get('mode2') == 'translator' and q.get('sync2') == 'translator'
          and q.get('lastToast') == 'v285ModeToastOff' and q.get('tog2') is True and q.get('lastToast2') == 'v285ModeToastOn',
          str({k: q.get(k) for k in ['tog','mode2','sync2','lastToast','lastToast2']}))
except Exception as exc:  # noqa: BLE001
    check('quickjs: 비서 모드 무료 스위치 실행', False, str(exc)[:400])

# ======================================================================
print('\n[③ 3단 순환 스와이프 — OFF 번역기→여행 비서→커뮤니티→번역기 · ON 여행 비서→커뮤니티→번역기→여행 비서]')
# ======================================================================
check('v285SwipeRing/Target — v328: 가운데 = 그 모드의 메인 · 비서 모드 ON 은 [community, assistant, translator] · OFF 는 [community, translator, assistant]',
      "return (v285SwipeMode() === 'assistant') ? ['community', 'assistant', 'translator'] : ['community', 'translator', 'assistant'];" in html
      and 'v328 가운데 = 그 모드의 메인' in html)
fire = func_src(html, 'aiSwipeFire')
check('aiSwipeFire — v328: ring 인라인 계산(community/translator/assistant) · community 타깃 v285OpenCommunityFromTranslator/v276OpenCommunity · assistant 타깃 aiSwipeOpenAssistant · AI 대화 스와이프 없음',
      "if(aiSwipeMode === 'close')" in fire and 'v276OpenCommunity' in fire and "return 'community'" in fire
      and 'aiSwipeOpenAssistant' in fire and "return 'assistant'" in fire and 'aiSwipeOpenVoice' not in fire
      and "v285SwipeMode()" in fire and "v285OpenCommunityFromTranslator()" in fire
      and "['community', 'assistant', 'translator']" in fire and "['community', 'translator', 'assistant']" in fire)
check('v285OpenCommunityFromTranslator — openAiModal → #aiModal 열림 확인 → v276CanOpenFromAssistant → v276OpenCommunity(\'right\')',
      "openAiModal()" in func_src(html, 'v285OpenCommunityFromTranslator')
      and "v276CanOpenFromAssistant" in func_src(html, 'v285OpenCommunityFromTranslator')
      and "v276OpenCommunity('right')" in func_src(html, 'v285OpenCommunityFromTranslator'))

S_H = r'''
var window = {};
var __mode = 'translator';
function v175HomeModeSafe(){ return __mode; }
var __calls = [];
var __aiModal = { hidden: true };
function openAiModal(){ __calls.push('openAi'); __aiModal.hidden = false; return true; }
var document = { getElementById:function(id){ if(id === 'aiModal') return __aiModal; return null; } };
function closeAiModal(){ __calls.push('closeAi'); return true; }
function v276CanOpenFromAssistant(){ return true; }
function v276OpenCommunity(dir){ __calls.push('comm:' + dir); return true; }
function v283CommToTranslator(){ __calls.push('toTr'); return true; }
function aiSwipeOpenVoice(){ __calls.push('voice'); return true; }
function openAiVoiceModal(){ __calls.push('voiceModal'); return true; }
function aiSwipeOpenAssistant(){ __calls.push('asst'); return true; }
function v285SwipeMode(){ return __mode === 'assistant' ? 'assistant' : 'translator'; }
function v285OpenCommunityFromTranslator(){
  if(typeof openAiModal === 'function') openAiModal();
  var ai = (typeof document !== 'undefined' && document.getElementById) ? document.getElementById('aiModal') : null;
  if(!ai || ai.hidden) return false;
  if(typeof v276CanOpenFromAssistant === 'function' && !v276CanOpenFromAssistant()) return false;
  if(typeof v276OpenCommunity === 'function' && v276OpenCommunity('right')) return true;
  return false;
}
var aiSwipeFired = false, aiSwipeArmed = false, aiSwipeMode = 'open';
'''
try:
    ctx3 = quickjs.Context()
    ctx3.eval(S_H + fire)
    q3 = json.loads(ctx3.eval(r'''(function(){
      function fire(dir, m, mode){ aiSwipeFired = false; aiSwipeArmed = false; __mode = m; aiSwipeMode = mode; __calls = []; __aiModal.hidden = true; return { r:aiSwipeFire(dir), calls:__calls.slice(), hidden:__aiModal.hidden }; }
      var out = {};
      out.offL = fire('left', 'translator', 'open');
      out.offR = fire('right', 'translator', 'open');
      out.offCloseL = fire('left', 'translator', 'close');
      out.offCloseR = fire('right', 'translator', 'close');
      out.onL = fire('left', 'assistant', 'open');
      out.onR = fire('right', 'assistant', 'open');
      out.onCloseL = fire('left', 'assistant', 'close');
      out.onCloseR = fire('right', 'assistant', 'close');
      return JSON.stringify(out);
    })()'''))
    # ring target funcs are in html block, not S_H; add separately below if missing
except Exception as exc:  # noqa: BLE001
    q3 = {}
    print('  quickjs(v285 swipe) 오류:', str(exc)[:300])
try:
    ctx3b = quickjs.Context()
    ctx3b.eval("var __mode='translator'; function v175HomeModeSafe(){ return __mode; }\n" + func_src(html, 'v285SwipeMode') + func_src(html, 'v285SwipeRing') + func_src(html, 'v285SwipeTarget'))
    q3b = json.loads(ctx3b.eval(r'''(function(){
      var out = {};
      __mode = 'translator';
      out.offRing = v285SwipeRing();
      out.offLeft = [v285SwipeTarget('translator','left'), v285SwipeTarget('assistant','left'), v285SwipeTarget('community','left')];
      out.offRight = [v285SwipeTarget('translator','right'), v285SwipeTarget('assistant','right'), v285SwipeTarget('community','right')];
      __mode = 'assistant';
      out.onRing = v285SwipeRing();
      out.onLeft = [v285SwipeTarget('assistant','left'), v285SwipeTarget('community','left'), v285SwipeTarget('translator','left')];
      out.onRight = [v285SwipeTarget('assistant','right'), v285SwipeTarget('community','right'), v285SwipeTarget('translator','right')];
      return JSON.stringify(out);
    })()'''))
    check('quickjs v344: v285SwipeRing/Target — OFF [커뮤니티-번역기-비서] · ON [커뮤니티-비서-번역기] 둘 다 일직선 · 양 끝 차단(번역기 OFF left→\'\' · 커뮤니티 right→\'\' · 번역기 ON left→\'\' · 비서 right→\'\')',
          q3b.get('offRing') == ['community', 'translator', 'assistant']
          and q3b.get('offLeft') == ['assistant', '', 'translator']
          and q3b.get('offRight') == ['community', 'translator', '']
          and q3b.get('onRing') == ['community', 'assistant', 'translator']
          and q3b.get('onLeft') == ['translator', 'assistant', '']
          and q3b.get('onRight') == ['community', '', 'assistant'],
          str(q3b))
except Exception as exc:  # noqa: BLE001
    check('quickjs: v285SwipeRing/Target 실행', False, str(exc)[:300])
check('quickjs v344: aiSwipeFire — OFF(번역기 기본): left→assistant · right→community(openAiModal+v276OpenCommunity right) · 비서(오른쪽 끝) close left→잠김(\'\' · 호출 0) · close right→close-assistant',
      q3.get('offL', {}).get('r') == 'assistant' and q3.get('offR', {}).get('r') == 'community'
      and q3.get('offR', {}).get('calls') == ['openAi', 'comm:right']
      and q3.get('offCloseL', {}).get('r') == '' and not q3.get('offCloseL', {}).get('calls')
      and q3.get('offCloseR', {}).get('r') == 'close-assistant',
      str({k: q3.get(k, {}) for k in ['offL','offR','offCloseL','offCloseR']}))
check('quickjs: aiSwipeFire — v328 ON(비서 모드): 번역기 right→assistant(aiSwipeOpenAssistant) · 번역기 left 차단('') · 비서 close left→번역기(close-assistant) · 비서 close right→community(openAiModal+v276OpenCommunity right)',
      q3.get('onR', {}).get('r') == 'assistant' and q3.get('onR', {}).get('calls') == ['asst']
      and q3.get('onL', {}).get('r') == '' and not q3.get('onL', {}).get('calls')
      and q3.get('onCloseL', {}).get('r') == 'close-assistant'
      and q3.get('onCloseR', {}).get('r') == 'community' and q3.get('onCloseR', {}).get('calls') == ['comm:right'],
      str({k: q3.get(k, {}) for k in ['onR','onL','onCloseL','onCloseR']}))

# ======================================================================
print('\n[④ 🍽️ 맛집 후기 게시판 — 부채꼴 · 모달 · 7개 국어 · 압축 사진 · 워커/폴백 · quickjs]')
# ======================================================================
qrel = re.search(r"q_reviews:\{([^\n]*?)\},", html)
qrow = qrel.group(0) if qrel else ''
qvals = dict(re.findall(r"(ko|en|ja|zh|th|vi|es):'([^']*)'", qrow))
check('q_reviews 7개 국어 = 맛집 후기(각 언어) · 부채꼴 항목 { id:\'reviews\', ico:\'🍽️\', k:\'q_reviews\' }',
      len(qvals) == 7 and qvals.get('ko') == '맛집 후기' and qvals.get('en') == 'Food reviews' and qvals.get('ja') == 'グルメ口コミ'
      and qvals.get('zh') == '美食评价' and qvals.get('th') == 'รีวิวอร่อย' and qvals.get('vi') == 'Đánh giá quán ăn' and qvals.get('es') == 'Reseñas de comida'
      and "{ id:'reviews', ico:'🍽️', k:'q_reviews' }" in html)
check("v215Run('reviews') → v285FoodOpen() 우선 (이메일 v231ContactMail 은 폴백·#hubChatBtn·모달 아래 링크로 유지)",
      "if(a === 'reviews'){ try{ if(typeof v285FoodOpen === 'function'){ return v285FoodOpen(); } }catch(e2){} try{ if(typeof v231ContactMail === 'function'){ return v231ContactMail(); } }catch(e3){} return false; }" in html
      and "on('v285FoodMailBtn', 'click', function(){ try{ if(typeof v231ContactMail === 'function') return v231ContactMail(); }catch(e){} return false; });" in html)

fmodal = cut('<div class="promodal" id="v285FoodModal" hidden>', '<!-- ==== /v285 맛집 후기 ==== -->', html)
need_ids = ['v285FoodModal', 'v285FoodClose', 'v285FoodTitle', 'v285FoodSub', 'v285FoodMode', 'v285FoodCityBar',
            'v285FoodForm', 'v285FoodShop', 'v285FoodCity', 'v285FoodStars', 'v285FoodRatingLab', 'v285FoodTags', 'v285FoodTagsLab',
            'v285FoodBody', 'v285FoodMap', 'v285FoodPhotoInput', 'v285FoodPhotoBtn', 'v285FoodPhotoInfo', 'v285FoodPhotoPrev',
            'v285FoodPhotoImg', 'v285FoodPhotoDel', 'v285FoodSubmit', 'v285FoodList', 'v285FoodMailBtn']
check('#v285FoodModal 구조 — 모든 입력/버튼 ID 24개 · promodal hidden 기본 · procard v285FoodCard · role=dialog aria-modal',
      all(('id="%s"' % i) in fmodal for i in need_ids) and 'class="procard v285FoodCard"' in fmodal
      and 'role="dialog"' in fmodal and 'aria-modal="true"' in fmodal)
check('별점 버튼 5개(1~5 · data-v285-star) · 태그 칩 5개(#혼밥 #가성비 #한국어메뉴 #카드가능 #웨이팅 · data-v285-tag=solo/value/korean/card/wait)',
      all(('data-v285-star="%d"' % n) in fmodal for n in range(1, 6))
      and all(('data-v285-tag="%s"' % t) in fmodal for t in ['solo', 'value', 'korean', 'card', 'wait'])
      and all(('#' + k) in fmodal for k in ['혼밥', '가성비', '한국어메뉴', '카드가능', '웨이팅']))
check('사진 첨부 UI — input type=file accept=image/* hidden · 📷 사진 1장 첨부 · 미리보기 img · ✕ 사진 빼기 · 정보 span',
      'type="file" id="v285FoodPhotoInput" accept="image/*" hidden' in fmodal
      and '📷 사진 1장 첨부' in fmodal and '✕ 사진 빼기' in fmodal and 'v285FoodPhotoImg' in fmodal and 'v285FoodPhotoInfo' in fmodal)
check('v178 레이어 · aiSwipeModalIds · v215ApplyLang — v285FoodModal 이 aiModal 보다 위(먼저) · aiSwipeModalIds 에 포함 · v285ApplyLang 호출',
      html.find("{ id:'v285FoodModal'") > 0 and html.find("{ id:'v285FoodModal'") < html.find("{ id:'aiModal'")
      and "'aiModal', 'v276CommModal', 'v234DrawerModal', 'aiVoiceModal', 'v285FoodModal'" in html
      and "if(typeof v285ApplyLang === 'function') v285ApplyLang();" in html)
css285 = cut('/* ==== v285 🧳 비서 모드 무료 스위치 + 🍽️ 맛집 후기 게시판 ==== */', '/* ==== /v285 ==== */', html)
check('CSS v285 — #v285FoodModal z-index:1525 · .v285FoodCard · 스타/태그/사진/피드 클래스 · 다크 모드(html[data-theme=dark] + prefers-color-scheme) · v282 유리 .procard 상속',
      '#v285FoodModal{position:fixed;inset:0;background:rgba(0,0,0,.45);z-index:1525' in css285
      and '.v285FoodCard{' in css285 and '.v285Fstar{' in css285 and '.v285Ftag{' in css285 and '.v285Fimg{' in css285 and '.v285Flike{' in css285
      and 'html[data-theme="dark"] .v285Fpost{' in css285 and '@media (prefers-color-scheme:dark){' in css285
      and 'class="procard v285FoodCard"' in html)

# V285_T 7개 국어
vtxt = cut('  var V285_T = {', '\n  };', html)
trows = {}
bad_t = []
for ln in vtxt.split('\n'):
    m = re.match(r"^(\w+):\{(.*)\},?$", ln.strip())
    if not m:
        continue
    k = m.group(1)
    vals = re.findall(r"(ko|en|ja|zh|th|vi|es):'([^']*)'", m.group(2))
    d = dict(vals)
    trows[k] = d
    if len(vals) != 7:
        bad_t.append(k + ':count=' + str(len(vals)))
    for lg, v in vals:
        if lg != 'ko' and HANGUL.search(v):
            bad_t.append(k + ':' + lg)
check('V285_T — 문구 키 %d개 전부 7개 국어 · 비한국어 한글 0건' % len(trows),
      len(trows) >= 40 and not bad_t and all(lg in d for d in trows.values() for lg in LANGS), str(bad_t[:5]))
tag_ok = all(('V285_FOOD_TAGS' in html) and ("id:'%s'" % t) in cut('  var V285_FOOD_TAGS = [', '  ];', html) for t in ['solo', 'value', 'korean', 'card', 'wait'])
check('한줄 태그 정의 — solo/value/korean/card/wait · V285_T 태그 문구 = #혼밥 #가성비 #한국어메뉴 #카드가능 #웨이팅',
      tag_ok and trows.get('v285TagSolo', {}).get('ko') == '#혼밥' and trows.get('v285TagValue', {}).get('ko') == '#가성비'
      and trows.get('v285TagKorean', {}).get('ko') == '#한국어메뉴' and trows.get('v285TagCard', {}).get('ko') == '#카드가능'
      and trows.get('v285TagWait', {}).get('ko') == '#웨이팅')
check('자동 지역 필터 우선순위 코드 — ① GPS → ② 항공권/여행지 도착 도시 → ③ 전체 최신순 (pickInitialCity · DetectedCity · 주석)',
      'function v285FoodPickInitialCity(gpsCity, tripCity)' in html and "if(g) return g;" in html and "if(t) return t;" in html and "return '';" in html
      and '① GPS → ② 항공권/여행지 도착 도시 → ③' in html
      and 'v285FoodTripCity' in html and 'v179Tickets' in html and 'V285_AIR_CITY' in html
      and 'v285FoodNear' in html and '<= 25' in html)
check('서버 연동 — V285_FOOD_URL workers.dev/community/reviews · status service food-reviews · jb283WorkerHeaders(X-JB-App-Token) · POST/GET/like · 로컬 폴백 jb285_food_reviews_v1',
      "var V285_FOOD_URL = 'https://june-bee-ai.junseongwon544.workers.dev/community/reviews';" in html
      and "var V285_FOOD_LOCAL_KEY = 'jb285_food_reviews_v1';" in html
      and "r.json.service === 'food-reviews'" in html and "jb283WorkerHeaders(url, headers)" in html
      and "v285FoodFetchJson('POST', '', payload)" in html and "v285FoodFetchJson('POST', '/like'" in html
      and 'v285FoodServerDown()' in html and 'v285FoodLocalAdd(f)' in html and "mode === 'on'" in html)
check('모달 열기/닫기/언어 적용/제출/좋아요/사진 압축 연결 — v285FoodOpen · v285FoodClose · v285FoodApplyLang · v285FoodCompressFile · 캔버스 JPEG 반복 품질',
      all(('function ' + n + '(') in html for n in ['v285FoodOpen', 'v285FoodClose', 'v285FoodApplyLang', 'v285FoodSubmit', 'v285FoodToggleLike', 'v285FoodCompressFile', 'v285FoodPaint'])
      and 'V285_FOOD_PHOTO_MAX_W = 800' in html and 'V285_FOOD_PHOTO_MAX_BYTES = 150 * 1024' in html
      and "V285_FOOD_PHOTO_MAX_W / w0" in html and "toDataURL('image/jpeg', q)" in html and "q -= 0.08" in html and 'readAsDataURL' in html)

# quickjs — 맛집 후기 순수 로직
FOOD_CONSTS = cut('  var V285_FOOD_API = ', '\n  function v285IsArr(', html)
FOOD_FUNCS = '\n'.join(func_src(html, n) for n in [
    'v285IsArr', 'v285Esc', 'v285Toast', 'v285Pad2', 'v285Rand', 'v285Pick',
    'v285FoodCityKey', 'v285FoodCityName', 'v285FoodCityFromText', 'v285FoodPickInitialCity', 'v285FoodTripCity',
    'v285FoodNear', 'v285FoodValidate', 'v285FoodMapUrl', 'v285FoodStarsHtml', 'v285FoodDataUrlBytes', 'v285FoodPhotoSrc',
    'v285FoodSeedItems', 'v285FoodLocalLoad', 'v285FoodLocalSave', 'v285FoodLocalAdd', 'v285FoodLocalToggleLike',
    'v285Nick', 'v285Uid', 'v285Ah'])
FOOD_H = r'''
var V215_I18N = {};
var __uiLang = 'ko';
function v215UiLang(){ return __uiLang; }
function v215T(k, vars, dflt){
  var row = V215_I18N[k] || V285_T[k];
  if(!row) return dflt == null ? k : dflt;
  var s = row[__uiLang] || row.ko || row.en || '';
  if(vars){ for(var p in vars){ if(Object.prototype.hasOwnProperty.call(vars, p)) s = s.split('{' + p + '}').join(String(vars[p])); } }
  return s;
}
var __toasts = [];
function v215Toast(m){ __toasts.push(String(m)); }
var __ls = {};
var __failPhotoSave = false;
var localStorage = {
  getItem:function(k){ return __ls[k] === undefined ? null : __ls[k]; },
  setItem:function(k,v){ var sv = String(v); if(__failPhotoSave && sv.indexOf('data:image') >= 0) throw new Error('quota'); __ls[k] = sv; },
  removeItem:function(k){ delete __ls[k]; }
};
var V285_CITY_NAMES_KO = null;
var __ticket = null;
function v179Tickets(){ return __ticket; }
function v179ApCodeOf(t){ return String(t || ''); }
function v179ApInfoOf(c){ return { code:String(c || '').toUpperCase(), name:'' }; }
var __filterMode = '';
function v276FilterCheck(){ return __filterMode; }
var __fixedNow = 1766000000000;
var __origDateNow = Date.now;
Date.now = function(){ return __fixedNow; };
'''
try:
    ctxf = quickjs.Context()
    ctxf.eval(FOOD_H + FOOD_CONSTS + FOOD_FUNCS)
    qf = json.loads(ctxf.eval(r'''(function(){
      var out = {};
      out.keys = [v285FoodCityKey('방콕'), v285FoodCityKey('Bangkok'), v285FoodCityKey('BKK'), v285FoodCityKey('Osaka'), v285FoodCityKey('오사카'), v285FoodCityKey('Osaka, Japan')];
      out.nameKo = v285FoodCityName('bangkok');
      out.nameEn = (function(){ __uiLang = 'en'; var x = v285FoodCityName('방콕'); __uiLang = 'ko'; return x; })();
      out.fromText = v285FoodCityFromText('Suvarnabhumi Airport BKK');
      out.fromText2 = v285FoodCityFromText('1-2 Chome Dotonbori, Osaka');
      out.pick = [v285FoodPickInitialCity('서울', '방콕'), v285FoodPickInitialCity('', '방콕'), v285FoodPickInitialCity('', '')];
      /* 항공권 도착 도시 */
      __ticket = { outbound:{ to:'BKK' } };
      out.trip1 = v285FoodTripCity();
      __ticket = null;
      __ls['jb169_vault_meta_v1'] = JSON.stringify({ hotels:[{ addr:'1-2 Chome Dotonbori, Osaka' }] });
      out.trip2 = v285FoodTripCity();
      delete __ls['jb169_vault_meta_v1'];
      /* 검증 */
      out.vOk = v285FoodValidate({ shop:'이치란', city:'오사카', body:'맛있어요', rating:5 });
      out.vShop = v285FoodValidate({ shop:'', city:'오사카', body:'맛있어요', rating:5 });
      out.vCity = v285FoodValidate({ shop:'이치란', city:'', body:'맛있어요', rating:5 });
      out.vBody = v285FoodValidate({ shop:'이치란', city:'오사카', body:'', rating:5 });
      out.vRate0 = v285FoodValidate({ shop:'이치란', city:'오사카', body:'맛있어요', rating:0 });
      out.vRate6 = v285FoodValidate({ shop:'이치란', city:'오사카', body:'맛있어요', rating:6 });
      out.vLong = v285FoodValidate({ shop:'이치란', city:'오사카', body:new Array(802).join('가'), rating:5 });
      __filterMode = 'v276FilterPii'; out.vPii = v285FoodValidate({ shop:'이치란', city:'오사카', body:'010-1234-5678', rating:5 });
      __filterMode = 'v276FilterBad'; out.vBad = v285FoodValidate({ shop:'시발', city:'오사카', body:'맛', rating:5 });
      __filterMode = 'v276FilterAd'; out.vAd = v285FoodValidate({ shop:'이치란', city:'오사카', body:'https://x.y', rating:5 });
      __filterMode = '';
      out.stars = [v285FoodStarsHtml(5), v285FoodStarsHtml(3), v285FoodStarsHtml(0)];
      out.bytes = [v285FoodDataUrlBytes('data:image/jpeg;base64,AAAA'), v285FoodDataUrlBytes('data:image/jpeg;base64,AA=='), v285FoodDataUrlBytes('')];
      out.map1 = v285FoodMapUrl({ shop:'A', city:'B', mapUrl:'https://maps.app.goo.gl/abc' });
      out.map2 = v285FoodMapUrl({ shop:'이치란', city:'오사카', mapUrl:'http://evil.example' });
      out.photoSrc1 = v285FoodPhotoSrc({ photo:'data:image/jpeg;base64,AAAA' });
      out.photoSrc2 = v285FoodPhotoSrc({ photoUrl:'/community/reviews/photo/fr1' });
      out.photoSrc3 = v285FoodPhotoSrc({ photo:'javascript:alert(1)' });
      out.near1 = v285FoodNear({ lat:13.7563, lon:100.5018 }, { lat:13.75, lon:100.50 });
      out.near2 = v285FoodNear({ lat:13.7563, lon:100.5018 }, { lat:7.88, lon:98.39 });
      out.near3 = v285FoodNear({ lat:13.7563, lon:100.5018 }, { lat:null, lon:null });
      /* 로컬 저장 미리보기 */
      var lo0 = v285FoodLocalLoad();
      out.seedCount = lo0.items.length; out.seedSeeded = lo0.seeded;
      __filterMode = '';
      var add = v285FoodLocalAdd({ shop:'테스트 라멘', city:'방콕', rating:4, tags:['solo','card'], body:'국물이 진해요', mapUrl:'', photo:'' });
      out.addOk = add.ok; out.addId = add.item.id; out.addNick = !!add.item.nick; out.addAh = String(add.item.ah).length;
      var lo1 = v285FoodLocalLoad();
      out.listFirst = lo1.items[0].shop; out.listLen = lo1.items.length;
      var lk1 = v285FoodLocalToggleLike(add.item.id);
      var lk2 = v285FoodLocalToggleLike(add.item.id);
      out.likeSeq = [lk1.ok, lk1.likes, lk1.liked, lk2.ok, lk2.likes, lk2.liked];
      /* 저장 공간 부족 → 사진만 빼고 저장 + 안내 */
      __filterMode = '';
      __toasts.length = 0; __failPhotoSave = true;
      var addP = v285FoodLocalAdd({ shop:'사진집', city:'오사카', rating:5, tags:[], body:'사진 있어요', mapUrl:'', photo:'data:image/jpeg;base64,AAAA' });
      out.photoQuotaOk = addP.ok; out.photoQuotaEmpty = addP.item.photo === ''; out.photoQuotaToast = __toasts[__toasts.length - 1] || '';
      __failPhotoSave = false;
      return JSON.stringify(out);
    })()'''))
    check('quickjs: 도시 별칭 키 — 방콕/Bangkok/BKK → bangkok · 오사카/Osaka → osaka · 역지오코딩 도시 이름(ko 방콕/en Bangkok) · 주소에서 도시 찾기',
          qf.get('keys') == ['bangkok', 'bangkok', 'bangkok', 'osaka', 'osaka', 'osaka']
          and qf.get('nameKo') == '방콕' and qf.get('nameEn') == 'Bangkok'
          and qf.get('fromText') == '방콕' and qf.get('fromText2') == '오사카',
          str([qf.get('keys'), qf.get('nameKo'), qf.get('nameEn'), qf.get('fromText'), qf.get('fromText2')]))
    check('quickjs: 자동 지역 필터 우선순위 — ① GPS 도시 > ② 항공권·숙소 도착 도시 > ③ 전체(\'\') · 항공권 BKK→방콕 · 숙소 주소 Osaka→오사카',
          qf.get('pick') == ['서울', '방콕', ''] and qf.get('trip1') == '방콕' and qf.get('trip2') == '오사카',
          str([qf.get('pick'), qf.get('trip1'), qf.get('trip2')]))
    check('quickjs: 입력 검증 — 정상 \'\' · 가게명/도시/후기/별점(0·6)/800자 초과 · 필터 PII/욕설/광고',
          qf.get('vOk') == '' and qf.get('vShop') == 'v285FoodNeedShop' and qf.get('vCity') == 'v285FoodNeedCity'
          and qf.get('vBody') == 'v285FoodNeedBody' and qf.get('vRate0') == 'v285FoodNeedRating' and qf.get('vRate6') == 'v285FoodNeedRating'
          and qf.get('vLong') == 'v285FoodFilterBad' and qf.get('vPii') == 'v285FoodFilterPii'
          and qf.get('vBad') == 'v285FoodFilterBad' and qf.get('vAd') == 'v285FoodFilterAd',
          str({k: qf.get(k) for k in ['vOk','vShop','vCity','vBody','vRate0','vRate6','vLong','vPii','vBad','vAd']}))
    check('quickjs: 별점 문자열(★/☆) · data URL 바이트 계산 · 구글맵 링크(https 유지, http→검색 URL) · 사진 src 정규화(상대→워커·javascript 차단) · 25km 근처',
          qf.get('stars') == ['★★★★★', '★★★☆☆', '★☆☆☆☆'] and qf.get('bytes') == [3, 1, 0]
          and qf.get('map1') == 'https://maps.app.goo.gl/abc' and qf.get('map2', '').startswith('https://www.google.com/maps/search/?api=1&query=')
          and '%EC%9D%B4%EC%B9%98%EB%9E%80' in qf.get('map2', '')
          and qf.get('photoSrc1', '').startswith('data:image/jpeg') and qf.get('photoSrc2') == 'https://june-bee-ai.junseongwon544.workers.dev/community/reviews/photo/fr1'
          and qf.get('photoSrc3') == '' and qf.get('near1') is True and qf.get('near2') is False and qf.get('near3') is False,
          str([qf.get('stars'), qf.get('bytes'), qf.get('map2'), qf.get('photoSrc2'), qf.get('near1'), qf.get('near2')]))
    check('quickjs: 로컬 미리보기 — 씨앗 2개 · 등록 글 맨 앞 · 👍 도움됐어요 토글(0→1→0) · 저장 공간 부족 시 사진만 빼고 저장 + 안내',
          qf.get('seedCount') == 2 and qf.get('seedSeeded') is True and qf.get('addOk') is True
          and qf.get('listFirst') == '테스트 라멘' and qf.get('listLen') == 3 and qf.get('addNick') is True and qf.get('addAh') == 8
          and qf.get('likeSeq') == [True, 1, True, True, 0, False]
          and qf.get('photoQuotaOk') is True and qf.get('photoQuotaEmpty') is True
          and qf.get('photoQuotaToast') == '📷 사진은 기기 저장 공간이 부족해 빼고 저장했어요 · 서버 연결 후에는 사진도 함께 올라가요',
          str({k: qf.get(k) for k in ['seedCount','addOk','listFirst','likeSeq','photoQuotaOk','photoQuotaEmpty']}))
except Exception as exc:  # noqa: BLE001
    check('quickjs: 맛집 후기 순수 로직 실행', False, str(exc)[:400])

# ======================================================================
print('\n[⑤ 보충 수정 — 「어떻게 시작할까요?」 [취소]/[확인] · 첫 실행 설명서 스와이프 방향]')
# ======================================================================
aibox = cut('<div class="ai238getBtns v283firstBtns">', '</div>', html)
check('「어떻게 시작할까요?」 #ai238KeyPane — 옛 주황 단일 버튼 제거 · [취소] #ai238GetKeyCancel + v299 [받기] #ai238GetKeyBtn 나란히',
      'id="ai238GetKeyCancel" class="v283firstCancel">취소</button>' in aibox
      and 'id="ai238GetKeyBtn" class="v283firstOk">받기</button>' in aibox
      and aibox.find('id="ai238GetKeyCancel"') < aibox.find('id="ai238GetKeyBtn"')
      and '🔗 구글 무료 키 받으러 가기 (1분)</button>' not in html)
check('확인 → openKeyPage238() (https://aistudio.google.com/app/apikey) · 취소 → ai238Cancel() (모달 자체를 닫는다) · aiConnectClose/aiShowMain 브리지 노출',
      "on('ai238GetKeyBtn', 'click', function(){ openKeyPage238(); });" in html
      and "on('ai238GetKeyCancel', 'click', function(){ ai238Cancel(); });" in html
      and "var url = 'https://aistudio.google.com/app/apikey';" in func_src(html, 'openKeyPage238')
      and "window.aiConnectClose(true); return true;" in func_src(html, 'ai238Cancel')
      and "window.aiShowMain" in func_src(html, 'ai238Cancel')
      and 'window.aiConnectClose = aiConnectClose; window.aiShowMain = aiShowMain;' in html)
check('ai238ApplyLang — 취소(ai238Cancel) · v299 받기(ai286Get) 7개 국어 · V238_I18N ai238Cancel/ai238Ok/ai286Get 추가',
      "setText('ai238GetKeyCancel', tr('ai238Cancel'));" in html and "setText('ai238GetKeyBtn', tr('ai286Get'));" in html
      and "ai286Get:{ko:'받기', en:'Get', ja:'取得', zh:'获取', th:'รับ', vi:'Nhận', es:'Obtener'}," in html
      and "ai238Cancel:{ko:'취소', en:'Cancel', ja:'キャンセル', zh:'取消', th:'ยกเลิก', vi:'Hủy', es:'Cancelar'}," in html
      and "ai238Ok:{ko:'확인', en:'OK', ja:'確認', zh:'确认', th:'ตกลง', vi:'OK', es:'Aceptar'}," in html)
ms = func_src(html, 'v271ManualSwipe')
check('첫 실행 설명서(v271ManualSwipe) — 오른쪽→왼쪽(dx < 0) = 다음 단계 · 왼쪽→오른쪽(dx > 0) = 이전 단계 · 닫기 없음',
      'if(dx < 0){ v271ManualNextStep(key); return; }' in ms and 'if(dx > 0){ v271ManualPrevStep(key); return; }' in ms
      and 'Close()' not in ms and 'hidden = true' not in ms
      and 'function v271ManualPrevStep(key)' in html
      and "if(v271TrStep > 1){ v271TrStep--; return v271TrPaint(); } return false;" in func_src(html, 'v271ManualPrevStep'))
try:
    ctxm = quickjs.Context()
    ctxm.eval("var V277_MANUAL_SW = 28; var V271_TR_STEPS = 3; var V271_AS_STEPS = 8; var v271TrStep = 1; var v271AsStep = 1; var __log = []; function v271TrPaint(){ __log.push('trPaint:' + v271TrStep); } function v271AsPaint(){ __log.push('asPaint:' + v271AsStep); }\n"
              + func_src(html, 'v271ManualNextStep') + func_src(html, 'v271ManualPrevStep'))
    qm = json.loads(ctxm.eval(r'''(function(){
      v271TrStep = 1; var out = {};
      v271ManualPrevStep('tr'); out.prevAt1 = v271TrStep;
      v271ManualNextStep('tr'); out.next2 = v271TrStep;
      v271ManualNextStep('tr'); v271ManualNextStep('tr'); out.nextLast = v271TrStep;
      v271ManualNextStep('tr'); out.nextAtLast = v271TrStep;
      v271ManualPrevStep('tr'); out.prevFromLast = v271TrStep;
      v271AsStep = 1; v271ManualNextStep('as'); out.asNext = v271AsStep;
      v271ManualPrevStep('as'); out.asPrev = v271AsStep;
      out.log = __log.join(',');
      return JSON.stringify(out);
    })()'''))
    check('quickjs: v271ManualNextStep/PrevStep — 첫 단계 이전은 그대로 · 1→2→3 · 마지막 3 다음은 그대로 · 3→2 · 비서 1→2→1',
          qm.get('prevAt1') == 1 and qm.get('next2') == 2 and qm.get('nextLast') == 3 and qm.get('nextAtLast') == 3
          and qm.get('prevFromLast') == 2 and qm.get('asNext') == 2 and qm.get('asPrev') == 1,
          str(qm))
except Exception as exc:  # noqa: BLE001
    check('quickjs: 설명서 스텝 이동 실행', False, str(exc)[:300])

# ======================================================================
print('\n[⑥ 워커 패치 — june-bee-ai-food-reviews-patch.js + FOOD_REVIEWS_API_SPEC.md + quickjs 시뮬레이션]')
# ======================================================================
check('워커 패치 파일 존재 · /community/reviews · service food-reviews · api v285 · KV food:reviews-v1 · R2 FOOD_REVIEWS_R2 · handleFoodReviewsRequest export',
      len(PATCH_TXT) > 8000 and "const FOOD_BASE = '/community/reviews';" in PATCH_TXT and "const FOOD_API = 'v285';" in PATCH_TXT
      and "const BOARD_KEY = 'food:reviews-v1';" in PATCH_TXT and "'FOOD_REVIEWS_R2'" in PATCH_TXT and "'COMMUNITY_KV'" in PATCH_TXT
      and "service: 'food-reviews'" in PATCH_TXT and 'export async function handleFoodReviewsRequest' in PATCH_TXT
      and '/status' in PATCH_TXT and '/like' in PATCH_TXT and '/report' in PATCH_TXT and "startsWith('/photo/')" in PATCH_TXT
      and "X-JB-App-Token" in PATCH_TXT and 'DAILY_POST_LIMIT = 5' in PATCH_TXT and 'REPORT_HIDE_COUNT = 3' in PATCH_TXT)
try:
    esprima.parseModule(PATCH_TXT)
    patch_syntax = True
except Exception as e:  # noqa: BLE001
    patch_syntax = False
    print('  food patch parse:', str(e)[:200])
check('worker patch ES 모듈 문법 통과 (esprima.parseModule)', patch_syntax)
check('FOOD_REVIEWS_API_SPEC.md — 병합 순서(/community 보다 먼저) · R2/KV 바인딩 · X-JB-App-Token · 엔드포인트 · 800px/150KB 압축 · 폴백 설명',
      len(SPEC_TXT) > 4000 and 'handleCommunityRequest' in SPEC_TXT and '보다' in SPEC_TXT and 'FOOD_REVIEWS_R2' in SPEC_TXT
      and 'COMMUNITY_KV' in SPEC_TXT and 'X-JB-App-Token' in SPEC_TXT and '/community/reviews/status' in SPEC_TXT
      and '/community/reviews/like' in SPEC_TXT and '/community/reviews/photo/' in SPEC_TXT
      and '800' in SPEC_TXT and '150KB' in SPEC_TXT and '로컬 미리보기' in SPEC_TXT)
try:
    modjs = PATCH_TXT
    modjs = modjs.replace('export async function handleFoodReviewsRequest', 'async function handleFoodReviewsRequest')
    modjs = modjs.replace('export default { handleFoodReviewsRequest };', '')
    W_H = r'''
var __kv = {};
var FOOD_REVIEWS_KV = {
  get: function(k){ return __kv[k] === undefined ? null : __kv[k]; },
  put: function(k, v, opts){ __kv[k] = String(v); }
};
function Response(body, opts){ this.body = body; this.status = (opts && opts.status) || 200; this.headers = (opts && opts.headers) || {}; }
function Headers(){ this.h = {}; }
Headers.prototype.set = function(k,v){ this.h[k] = v; };
Headers.prototype.get = function(k){ return this.h[k] || null; };
function URL(u){
  var s = String(u);
  var m = s.match(/^[a-z]+:\/\/([^\/?#]+)([^?#]*)(\?[^#]*)?/);
  this.pathname = (m && m[2]) ? m[2] : '/';
  var q = (m && m[3]) ? m[3] : '';
  this.search = q;
  var sp = [];
  q.replace(/^\?/, '').split('&').forEach(function(kv){ if(!kv) return; var p = kv.split('='); sp.push([decodeURIComponent(p[0]||''), decodeURIComponent((p[1]||'').replace(/\+/g,' '))]); });
  this.searchParams = { get: function(k){ for(var i=0;i<sp.length;i++){ if(sp[i][0] === k) return sp[i][1]; } return null; } };
}
var crypto = { getRandomValues: function(b){ for(var i=0;i<b.length;i++) b[i] = (i * 37 + 11) % 256; return b; } };
var B64 = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/';
function atob(s){ s = String(s).replace(/=+$/,''); var out = []; for(var i=0;i<s.length;i+=4){ var n = (B64.indexOf(s[i])<<18) | (B64.indexOf(s[i+1])<<12) | ((B64.indexOf(s[i+2]) & 63)<<6) | (B64.indexOf(s[i+3]) & 63); out.push((n>>16)&255); if(i+2 < s.length) out.push((n>>8)&255); if(i+3 < s.length) out.push(n&255); } return String.fromCharCode.apply(null, out); }
function btoa(raw){ var out = ''; for(var i=0;i<raw.length;i+=3){ var b0 = raw.charCodeAt(i), b1 = i+1<raw.length?raw.charCodeAt(i+1):0, b2 = i+2<raw.length?raw.charCodeAt(i+2):0; out += B64.charAt(b0>>2) + B64.charAt(((b0&3)<<4)|(b1>>4)) + (i+1<raw.length?B64.charAt(((b1&15)<<2)|(b2>>6)):'=') + (i+2<raw.length?B64.charAt(b2&63):'='); } return out; }
function req(method, url, body){
  var b = body === undefined ? '' : (typeof body === 'string' ? body : JSON.stringify(body));
  return { method:method, url:url, headers:{ get:function(){ return ''; } }, text:function(){ return Promise.resolve(b); }, json:function(){ return Promise.resolve(JSON.parse(b)); } };
}
function parse(r){ return typeof r.body === 'string' ? JSON.parse(r.body) : r.body; }
var CORSN = { 'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Methods': 'GET, POST, OPTIONS', 'Access-Control-Allow-Headers': 'Content-Type, X-JB-App-Token', 'Content-Type': 'application/json' };
var envKv = { FOOD_REVIEWS_KV: FOOD_REVIEWS_KV };
var __out = {};
(function(){
  var uid1='aaaaaaaaaaaaaaaa', uid2='bbbbbbbbbbbbbbbb', uid3='cccccccccccccccc', uid4='dddddddddddddddd';
  async function run(){
    var out = {};
    try{
      var r0 = await handleFoodReviewsRequest(req('OPTIONS','https://w.dev/community/reviews'), envKv, CORSN); out.opt = r0.status === 204;
      var r1 = await handleFoodReviewsRequest(req('GET','https://w.dev/community/reviews/status'), envKv, CORSN); var j1 = parse(r1);
      out.status = j1.ok && j1.service === 'food-reviews' && j1.api === 'v285' && j1.r2 === false && j1.storage === 'kv+kv-photo';
      var photo = 'data:image/jpeg;base64,' + btoa('JPEGDATA');
      var r2 = await handleFoodReviewsRequest(req('POST','https://w.dev/community/reviews', { uid:uid1, nick:'여행꿀벌', shop:'이치란', city:'오사카', rating:4, tags:['solo','wait','bad'], body:'24시간 영업', mapUrl:'https://maps.app.goo.gl/abc', photo:photo, lat:34.66, lon:135.5 }), envKv, CORSN);
      var j2 = parse(r2); var id = j2.item && j2.item.id;
      out.create = r2.status === 200 && j2.ok && j2.item.shop === '이치란' && j2.item.rating === 4 && j2.item.tags.join(',') === 'solo,wait'
        && j2.item.likes === 0 && j2.item.liked === false && j2.item.photoUrl === '/community/reviews/photo/' + id
        && j2.item.uid === undefined && j2.item.likedBy === undefined && j2.item.ah === foodHash(uid1);
      var r3 = await handleFoodReviewsRequest(req('GET','https://w.dev/community/reviews?uid=' + uid1), envKv, CORSN); var j3 = parse(r3);
      out.list = j3.ok && j3.items.length === 1 && j3.items[0].id === id && j3.items[0].photoUrl.indexOf('/community/reviews/photo/') === 0;
      var r3b = await handleFoodReviewsRequest(req('GET','https://w.dev/community/reviews?uid=' + uid1 + '&city=' + encodeURIComponent('교토')), envKv, CORSN);
      out.listCityFilter = parse(r3b).items.length === 0;
      var r4 = await handleFoodReviewsRequest(req('GET','https://w.dev/community/reviews/photo/' + id), envKv, CORSN);
      out.photo = r4.status === 200 && r4.headers['Content-Type'] === 'image/jpeg' && r4.body.length === 8;
      var r5 = await handleFoodReviewsRequest(req('POST','https://w.dev/community/reviews/like', { uid:uid1, id:id }), envKv, CORSN); var j5 = parse(r5);
      out.like1 = j5.ok && j5.likes === 1 && j5.liked === true;
      var r6 = await handleFoodReviewsRequest(req('POST','https://w.dev/community/reviews/like', { uid:uid1, id:id }), envKv, CORSN); var j6 = parse(r6);
      out.like2 = j6.ok && j6.likes === 0 && j6.liked === false;
      var f1 = await handleFoodReviewsRequest(req('POST','https://w.dev/community/reviews', { uid:uid2, shop:'집', city:'방콕', rating:5, body:'시발 진짜' }), envKv, CORSN);
      out.f_bad = f1.status === 400 && parse(f1).error === 'filtered';
      var f2 = await handleFoodReviewsRequest(req('POST','https://w.dev/community/reviews', { uid:uid2, shop:'집', city:'방콕', rating:5, body:'010-1234-5678' }), envKv, CORSN);
      out.f_pii = f2.status === 400 && parse(f2).error === 'pii';
      var f3 = await handleFoodReviewsRequest(req('POST','https://w.dev/community/reviews', { uid:uid2, shop:'집', city:'방콕', rating:5, body:'https://spam.example' }), envKv, CORSN);
      out.f_ad = f3.status === 400 && parse(f3).error === 'ad';
      var f4 = await handleFoodReviewsRequest(req('POST','https://w.dev/community/reviews', { uid:uid2, shop:'집', city:'방콕', rating:9, body:'맛있어요' }), envKv, CORSN);
      out.f_rating = f4.status === 400 && parse(f4).error === 'bad_fields';
      var f5 = await handleFoodReviewsRequest(req('POST','https://w.dev/community/reviews', { uid:'bad', shop:'집', city:'방콕', rating:5, body:'맛' }), envKv, CORSN);
      out.f_uid = f5.status === 400 && parse(f5).error === 'bad_uid';
      var f6 = await handleFoodReviewsRequest(req('POST','https://w.dev/community/reviews', { uid:uid2, shop:'집', city:'방콕', rating:5, body:'맛', mapUrl:'http://bad' }), envKv, CORSN);
      out.f_url = f6.status === 400 && parse(f6).error === 'bad_url';
      var f7 = await handleFoodReviewsRequest(req('POST','https://w.dev/community/reviews', { uid:uid2, shop:'집', city:'방콕', rating:5, body:'맛', photo:'data:text/plain;base64,AAAA' }), envKv, CORSN);
      out.f_photo = f7.status === 400 && parse(f7).error === 'bad_photo';
      /* 신고 3회 → 숨김 */
      var rp1 = await handleFoodReviewsRequest(req('POST','https://w.dev/community/reviews/report', { uid:uid2, id:id }), envKv, CORSN); var jp1 = parse(rp1);
      var rp2 = await handleFoodReviewsRequest(req('POST','https://w.dev/community/reviews/report', { uid:uid3, id:id }), envKv, CORSN); var jp2 = parse(rp2);
      var rp3 = await handleFoodReviewsRequest(req('POST','https://w.dev/community/reviews/report', { uid:uid4, id:id }), envKv, CORSN); var jp3 = parse(rp3);
      out.report = jp1.ok && jp1.reports === 1 && jp1.hidden === false && jp2.reports === 2 && jp3.reports === 3 && jp3.hidden === true;
      var rl = await handleFoodReviewsRequest(req('GET','https://w.dev/community/reviews?uid=' + uid1), envKv, CORSN);
      out.hiddenGone = parse(rl).items.length === 0;
      /* 하루 5글 제한 */
      var okN = 0;
      for(var i = 0; i < 5; i++){
        var rr = await handleFoodReviewsRequest(req('POST','https://w.dev/community/reviews', { uid:uid4, shop:'가게' + i, city:'방콕', rating:4, body:'후기 ' + i }), envKv, CORSN);
        if(rr.status === 200 && parse(rr).ok) okN++;
      }
      var r6th = await handleFoodReviewsRequest(req('POST','https://w.dev/community/reviews', { uid:uid4, shop:'가게 6', city:'방콕', rating:4, body:'후기 6' }), envKv, CORSN);
      out.daily = okN === 5 && r6th.status === 429 && parse(r6th).error === 'daily_limit';
      /* memory 폴백 (바인딩 없음) */
      var rMem = await handleFoodReviewsRequest(req('GET','https://w.dev/community/reviews/status'), {}, CORSN);
      out.memory = parse(rMem).storage === 'memory+kv-photo' && parse(rMem).r2 === false;
      /* 없는 글 */
      var r404 = await handleFoodReviewsRequest(req('GET','https://w.dev/community/reviews/photo/nope'), envKv, CORSN); out.nf = r404.status === 404;
      var wrongM = await handleFoodReviewsRequest(req('PUT','https://w.dev/community/reviews'), envKv, CORSN); out.method = wrongM.status === 405;
      out.cors = r2.headers['Access-Control-Allow-Origin'] === '*' && r2.headers['Cache-Control'] === 'no-store' && CORSN['Access-Control-Allow-Headers'].indexOf('X-JB-App-Token') >= 0;
      out.kv_saved = Object.keys(__kv).indexOf('food:reviews-v1') >= 0 && Object.keys(__kv).some(function(k){ return k.indexOf('food:photo:') === 0; });
      __out = out;
    }catch(e){ __out = { err: String(e && (e.stack || e.message || e)) }; }
  }
  run();
})();
'''
    ctxw = quickjs.Context()
    ctxw.eval(W_H + '\n' + modjs)
    for _ in range(600):
        try:
            ctxw.execute_pending_job()
        except Exception:
            break
    wres = json.loads(ctxw.eval('JSON.stringify(__out)'))
    badw = [k for k, v in wres.items() if v is not True]
    # separate diagnostic keys
    diag = {k: wres.get(k) for k in ['err'] if k in wres}
    check('quickjs 워커 시뮬레이션 — status/create/list/도시 필터/photo/like 토글/필터(rejected·pii·ad·평점·uid·url·photo)/신고 3회 숨김/하루 5글/메모리 폴백/404/405/CORS/KV 저장',
          not wres.get('err') and not badw,
          str(badw[:6]) + (' err=' + str(wres.get('err'))[:100] if wres.get('err') else ''))
except Exception as exc:  # noqa: BLE001
    check('quickjs 워커 시뮬레이션 실행', False, str(exc)[:400])

# ======================================================================
print('\n==========================================================================')
if fails:
    print('v285 실패 %d / %d' % (len(fails), checks[0]))
    for x in fails:
        print(' -', x)
    sys.exit(1)
print('v285 %d개 검사 전부 통과 ✅' % checks[0])
