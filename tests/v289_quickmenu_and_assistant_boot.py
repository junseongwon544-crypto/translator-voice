# -*- coding: utf-8 -*-
"""v289 검사 — June bee v289 (1.0.141) 🧳 비서 모드 부팅 첫 화면 고정 + ⚙️ 꾹 누르기 부채꼴 탭 안정화

  원준성 님 v287 실기기 제보 2건 (2026-12-21)
   ① ⚙️ 설정 꾹 누르기 부채꼴(V215_SET_FAN)의 🧳 비서 모드 — 렉이 걸리면 눌러도 모드가 안 바뀌고 부채꼴이 펼쳐진 채 정지
      · 원인: v245Wire 가 #v215FanItems 전체에 350ms 꾹 누르기(격자 꺼내기 시트) 타이머를 걸어, 렉 때 탭이 350ms 를 넘기면
              시트(v245SheetShow)가 실패해도 v215FanClose + 800ms click 억제가 걸려 탭이 삼켜지고 부채꼴이 380ms 동안
              .on(터치를 받는 상태 · pointer-events:auto 마스크)으로 남아 "펼쳐진 채 정지" 처럼 보였다
      · 수정: ① 부채꼴 항목에 data-v215-fan 을 찍고 v245Wire 는 V215_FANS·날씨 부채꼴(V245 격자 꺼내기 대상)에만 350ms 타이머를 건다
               (⚙️ 설정 · 🧰 전체 도구 · 📸 여행 일기 부채꼴은 타이머 자체를 걸지 않는다 · 설정 부채꼴의 🚕 택시도 제외)
               ② v215FanClose 는 닫는 즉시 꾹 누르기 타이머를 취소하고 .v215fanclosing + :not(.show) 로 마스크·항목 pointer-events:none
               ③ 항목 실행기 v215ActivateItem — click 이 렉·재렌더로 유실돼도 pointerdown→pointerup 탭(≤14px · ≤900ms)에서
                  같은 동작을 한 번만 실행(700ms 중복 방지) · 꾹 누르기 시트 직후(v245FanClickSuppressed)는 실행하지 않는다
   ② 비서 모드 ON 상태에서 앱을 새로 켜면 번역기가 맨 첫 화면으로 나옴
      · 원인 ①: 저장값 jb175_home_mode_v1 이 WebView localStorage 에만 있어 앱 업데이트(localStorage 초기화) 때 사라졌다
                → JB_PREF_KEYS 에 추가 + v175HomeModeSetRaw 가 aiPrefNative 로 기기 SharedPreferences 에 미러
      · 원인 ②: 부팅 첫 화면이 v175Wire 의 setTimeout(v175Boot, 0) 한 곳에만 기대었고, 그 타이머가 스플래시 1.2초 타이머보다
                늦거나 실패하면 번역기 화면·번역기 설명서가 먼저 드러났다 (v180EnsureAssistantHome 은 스플래시를 눌러 넘기면
                v180Touched · 3초 경과로 포기)
                → v289OnSplashGone(jbSplashHide) · v289Wire(스크립트 끝) · 0/450/1400ms · visibilitychange/pageshow 에서
                  비서 모드 ON 이면 여행 비서(#aiModal)를 첫 화면으로 확인한다 (사용자가 닫았거나 스플래시 뒤 화면을 만졌으면 되돌리지 않음)
                  · 비서 모드 ON 이면 v271TrScreenVisible 이 번역기 설명서를 끼워 넣지 않는다
  + 버전 290 / 1.0.141 · 최상단 v290 공지 7개 국어 · esprima · assets 일치
  + 3단 순환 스와이프(비서 → 커뮤니티 → 번역기) 회귀 (quickjs)

  python3 tests/v289_quickmenu_and_assistant_boot.py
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
LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uac00-\ud7af]')
fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-108s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-108s %s' % (name, detail))


def cut(a, b, src=None, start=0):
    src = html if src is None else src
    i = src.find(a, start)
    if i < 0:
        return ''
    j = src.find(b, i + len(a))
    return src[i:j] if j >= 0 else src[i:]


def func_src(src, name):
    i = src.find('\n  function ' + name + '(')
    if i < 0:
        return ''
    j = src.find('\n  function ', i + 5)
    k = src.find('\n  (function ', i + 5)
    ends = [x for x in [j, k, len(src)] if x > 0]
    return src[i:min(ends)]


print('[① 버전 290 / 1.0.141 · 최상단 v290 공지 7개 국어 · 문법 · assets]')
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 341 · versionName 1.0.141',
      vc is not None and int(vc.group(1)) == 341 and vn is not None and vn.group(1) == '1.0.141')
check('1.0.141 정확히 9군데 · 1.0.88 잔존 0 · 폴백/상수 290',
      html.count('1.0.141') == 9 and html.count('1.0.88') == 0
      and "ver = '1.0.' + '141'" in html
      and "var V265_VERSION = '1.0.' + '141', V265_VERSION_CODE = 341;" in html,
      str(html.count('1.0.141')))
cards = re.findall(r'✨ June bee v289 [^<]*</b><span class="ntx">([^<]*)</span>', html)
ko_need = ['비서 모드', '첫 화면', '여행 비서', '스플래시', '업데이트', '⚙️', '부채꼴', '렉', '바로 닫']
missing = [k for k in ko_need if not cards or k not in cards[0]]
check('v289 공지 7개 국어 · 비한국어 한글 0건 · 한국어에 핵심어 모두',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)] and not missing,
      str(len(cards)) + ' missing=' + str(missing[:4]))
check('v290 카드가 각 언어 noticeBody 맨 위 (그 아래 v288·v287·v286 유지)',
      all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v341 " % lg) in html for lg in LANGS[1:])
      and "noticeBody:{ko:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v341 업데이트" in html
      and html.find('✨ June bee v297 ') < html.find('✨ June bee v296 ') < html.find('✨ June bee v295 ') < html.find('✨ June bee v289 ') < html.find('✨ June bee v288 ') < html.find('✨ June bee v287 '))
blocks_js = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js, err = True, ''
for bi, b in enumerate(blocks_js):
    try:
        esprima.parseScript(b)
    except Exception as exc:  # noqa: BLE001
        ok_js, err = False, 'block %d: %s' % (bi, str(exc)[:160])
        break
check('esprima — 모든 <script> 문법 통과', ok_js, err)
if os.path.exists(ASSETS):
    check('index.html == android/app/src/main/assets/index.html 바이트 일치', open(ASSETS, 'rb').read() == open(path, 'rb').read())
else:
    check('index.html == android/app/src/main/assets/index.html 바이트 일치', False, 'assets 없음')

# ======================================================================
print('\n[② ⚙️ 꾹 누르기 부채꼴 — 렉에도 비서 모드 탭이 확실히 전환 · 부채꼴 즉시 닫힘]')
# ======================================================================
fb = func_src(html, 'v215FanBuild')
check('v215FanBuild — 항목 버튼에 data-v215-fan="<부채꼴 id>" 를 찍는다',
      "data-v215-item=\"' + v215Esc(it.id) + '\" data-v215-fan=\"' + v215Esc(def.id) + '\"'" in fb
      and "try{ root.classList.remove('v215fanclosing'); }catch(eC289){}" in fb
      and 'v215TapState = null; v215LastAct' in fb)
fc = func_src(html, 'v215FanClose')
check('v215FanClose — v245SheetHide 먼저 · 닫는 즉시 v245FanHoldCancel + .v215fanclosing + .show 제거 (v215TapState 초기화)',
      "try{ if(typeof v245SheetHide === 'function') v245SheetHide(); }catch(eS245){}" in fc
      and fc.find('v245SheetHide') < fc.find("var root = v215El('v215Fan')")
      and "if(typeof v245FanHoldCancel === 'function') v245FanHoldCancel();" in fc
      and "root.classList.remove('show'); root.classList.add('v215fanclosing');" in fc
      and 'v215TapState = null' in fc
      and 'root.classList.remove(\'on\'); root.classList.remove(\'v215fanclosing\');' in fc)
check('CSS — .v215fanclosing pointer-events:none · :not(.show) 마스크·항목 pointer-events:none (닫힘 380ms 동안 터치를 가로채지 않음)',
      '#v215Fan.v215fanclosing{pointer-events:none}' in html
      and '#v215Fan:not(.show) #v215FanMask,\n  #v215Fan:not(.show) .v215fanItem,\n  #v215Fan.v215fanclosing #v215FanMask,\n  #v215Fan.v215fanclosing .v215fanItem{pointer-events:none}' in html)
check('v245Wire 꾹 누르기 — data-v215-fan 이 격자 꺼내기 부채꼴(V215_FANS·날씨)이 아니면 350ms 타이머를 걸지 않는다 (v288 v245FindItem 가드 유지)',
      "var v289fan = attrUp(ev && ev.target, 'data-v215-fan');" in html
      and "if(v289fan && typeof v245FanDef === 'function' && !v245FanDef(v289fan)) return;" in html
      and "if(!v245FindItem(id)) return;" in html)
w = cut("    /* v289: 부채꼴 항목 실행기", "    on('v225ToolBack'", html)
check('v215Wire — v215ActivateItem: 중복 700ms 방지 · v245FanClickSuppressed 는 실행 안 함 · v215FanClose 뒤 v215Run · click + pointerdown/pointerup 탭(≤14px·≤900ms) + window pointercancel',
      'function v215ActivateItem(id){' in w and 'if(v215LastAct.id === id && (now - v215LastAct.t) < 700) return true;' in w
      and "if(typeof v245FanClickSuppressed === 'function' && v245FanClickSuppressed()) return;" in w
      and "on('v215FanItems', 'click', function(ev){" in w
      and "on('v215FanItems', 'pointerdown', function(ev){" in w
      and 'function v215TapUp(ev){' in w and "'pointerup'" in w and "'pointercancel'" in w
      and 'dx * dx + dy * dy) > 14 * 14' in w and '> 900) return;' in w
      and w.find('v215FanClose()') < w.find('v215Run(id)'))
check('v215Run(modeToggle) — v285ModeToggle → v175Switch(assistant/translator) 그대로',
      "if(a === 'modeToggle')" in func_src(html, 'v215Run') and 'v285ModeToggle()' in func_src(html, 'v215Run'))

# ---- quickjs: v215Wire 탭(click 유실·렉 포함) ----
WIRE_H = r'''
var __h = {}, __win = { h:{}, addEventListener:function(ev,fn){ (__win.h[ev]=__win.h[ev]||[]).push(fn); } };
var window = __win;
function on(id, ev, fn){ __h[id+':'+ev] = fn; return {}; }
var v215TapState = null, v215LastAct = { id:'', t:0 };
var __runs = [], __closes = 0, __suppress = false;
function v215FanClose(){ __closes++; return true; }
function v215Run(id){ __runs.push(String(id)); return true; }
function v245FanClickSuppressed(){ return __suppress; }
function __node(item){ return { getAttribute:function(k){ return k === 'data-v215-item' ? item : null; }, parentNode:null }; }
''' + w.replace("    on('v215FanItems', 'click', function(ev){", "    on('v215FanItems', 'click', function(ev){") + r'''
var out = {};
function pd(id, x, y){ __h['v215FanItems:pointerdown']({ target:__node(id), button:0, clientX:x, clientY:y }); }
function pu(x, y, cancel){ var hs = __win.h[cancel ? 'pointercancel' : 'pointerup'] || []; for(var i=0;i<hs.length;i++) hs[i]({ type:(cancel?'pointercancel':'pointerup'), clientX:x, clientY:y }); }
function ck(id){ __h['v215FanItems:click']({ target:__node(id) }); }
/* ① 탭: pointerdown → pointerup 만으로 실행 (click 이 유실돼도) */
pd('modeToggle', 100, 100); pu(102, 101);
out.tapRun = __runs.slice(); out.tapClose = __closes;
/* ② 뒤따라오는 click 은 중복 실행하지 않는다 */
ck('modeToggle'); out.afterClick = __runs.slice();
/* ③ 렉: pointerup 이 400ms 늦게 와도 실행 */
pd('taxi', 50, 50); pu(52, 50); out.taxiRun = __runs.slice();
/* ④ 14px 넘게 끌면 탭이 아니다 */
pd('themeToggle', 10, 10); pu(40, 10); out.dragRun = __runs.length;
/* ⑤ pointercancel 은 실행하지 않는다 */
pd('themeToggle', 10, 10); pu(10, 10, true); out.cancelRun = __runs.length;
/* ⑥ 꾹 누르기 시트 직후(suppressed)는 실행하지 않는다 */
__suppress = true; pd('restNearby', 20, 20); pu(21, 21); __suppress = false; out.suppRun = __runs.length;
/* ⑦ 예전처럼 click 만 와도 실행 */
ck('v288Notice'); out.clickOnly = __runs.slice();
JSON.stringify(out);
'''
try:
    wq = json.loads(quickjs.Context().eval(WIRE_H))
except Exception as exc:  # noqa: BLE001
    wq = {}
    print('  quickjs(v215Wire) 오류:', str(exc)[:400])
check('quickjs: pointerdown→pointerup 탭만으로 v215Run(modeToggle) 1회 + 부채꼴 닫힘 · 뒤따른 click 은 중복 실행 안 함 · 다른 항목 탭도 실행',
      wq.get('tapRun') == ['modeToggle'] and wq.get('tapClose') == 1 and wq.get('afterClick') == ['modeToggle']
      and wq.get('taxiRun') == ['modeToggle', 'taxi'], str(wq.get('tapRun')))
check('quickjs: 14px 넘게 끄는 동작 · pointercancel · 꾹 누르기 직후(suppressed)는 실행하지 않음 · click 단독 경로도 그대로',
      wq.get('dragRun') == 2 and wq.get('cancelRun') == 2 and wq.get('suppRun') == 2
      and wq.get('clickOnly') == ['modeToggle', 'taxi', 'v288Notice'], str({k: wq.get(k) for k in ['dragRun', 'cancelRun', 'suppRun', 'clickOnly']}))

# ---- quickjs: v245Wire pointerdown 가드 ----
PD_SRC = cut("      items.addEventListener('pointerdown', function(ev){", "      items.addEventListener('pointermove'", html)
PD_SRC = PD_SRC[:PD_SRC.rfind('      });') + len('      });')]
PD_H = r'''
var __timers = [];
function setTimeout(fn, ms){ __timers.push({ fn:fn, ms:ms }); return __timers.length; }
var v245SheetState = null, v245FanHold = null, v245FanSuppressUntil = 0;
function attrUp(node, attr){ var n = node, d = 0; while(n && d < 8){ try{ if(n.getAttribute){ var v = n.getAttribute(attr); if(v) return v; } }catch(e0){} n = n.parentNode; d++; } return ''; }
var __fans = { v205RestFolder:1, v210TransitBtn:1, v210HubBtn:1 };
function v245FanDef(id){ return __fans[id] ? { id:id } : null; }
var __find = { restNearby:1, taxi:1, modeToggle:0, v288Notice:0 };
function v245FindItem(id){ return __find[id] ? { fan:{ id:'v205RestFolder' }, item:{ id:id } } : null; }
var __holdCancel = 0; function v245FanHoldCancel(){ __holdCancel++; return true; }
var __closed = 0; function v215FanClose(){ __closed++; return true; }
var __sheets = []; function v245SheetShow(kind, id){ __sheets.push([kind, id]); return true; }
function __node(item, fan){ return { getAttribute:function(k){ if(k === 'data-v215-item') return item; if(k === 'data-v215-fan') return fan; return null; }, parentNode:null }; }
var __pd = null;
var items = { addEventListener:function(ev, fn){ if(ev === 'pointerdown') __pd = fn; } };
''' + PD_SRC + r'''
var out = {};
function press(item, fan){ __pd({ target:__node(item, fan), button:0, clientX:10, clientY:10 }); }
/* ① ⚙️ 설정 부채꼴 🧳 비서 모드 — 타이머 0 (렉이어도 탭이 삼켜지지 않는다) */
press('modeToggle', 'setBtn'); out.tMode = __timers.length;
/* ② ⚙️ 설정 부채꼴 🚕 택시 — 다른 부채꼴(v210TransitBtn)에 같은 id 가 있어도 설정 부채꼴에서는 타이머 0 */
press('taxi', 'setBtn'); out.tTaxiSet = __timers.length;
/* ③ 🧰 전체 도구 부채꼴(v288) — 타이머 0 */
press('v288Notice', 'v240AllToolsCell'); out.tAllTools = __timers.length;
/* ④ V215_FANS 부채꼴 항목은 기존대로 꾹 누르기 시트 */
press('restNearby', 'v205RestFolder'); out.tRest = __timers.length;
for(var i = 0; i < __timers.length; i++){ if(__timers[i].ms === 350) __timers[i].fn(); }
out.sheets = __sheets.slice(); out.closed = __closed;
/* ⑤ data-v215-fan 이 없는 옛 마크업·시험 하네스는 v245FindItem 으로만 거른다 */
press('restNearby', null); out.tLegacy = __timers.length;
JSON.stringify(out);
'''
try:
    pq = json.loads(quickjs.Context().eval(PD_H))
except Exception as exc:  # noqa: BLE001
    pq = {}
    print('  quickjs(v245 pointerdown) 오류:', str(exc)[:400])
check('quickjs: ⚙️ 설정 부채꼴 🧳 비서 모드·🚕 택시 · 🧰 전체 도구 부채꼴 항목은 350ms 타이머를 걸지 않는다 (0개)',
      pq.get('tMode') == 0 and pq.get('tTaxiSet') == 0 and pq.get('tAllTools') == 0, str(pq))
check('quickjs: V215_FANS 꺼내기 항목(restNearby)은 350ms 뒤 그대로 격자 시트 · data-v215-fan 없는 옛 마크업도 호환',
      pq.get('tRest') == 1 and pq.get('sheets') == [['out', 'restNearby']] and pq.get('closed') == 1 and pq.get('tLegacy') == 2, str(pq))

# ======================================================================
print('\n[③ 🧳 비서 모드 ON 부팅 첫 화면 고정 — 업데이트 후 설정 유지 · 스플래시 다음 비서 첫 화면]')
# ======================================================================
prefs_blk = cut('/* ==== v147 prefs', '/* ==== /v147 prefs ==== */', html)
check('JB_PREF_KEYS — jb175_home_mode_v1 포함 (앱 업데이트로 localStorage 가 비워져도 기기 SharedPreferences 에서 되살림)',
      "'jb175_home_mode_v1'" in cut('var JB_PREF_KEYS = [', '];', html))
setraw = func_src(html, 'v175HomeModeSetRaw')
check('v175HomeModeSetRaw — localStorage 와 함께 aiPrefNative(JB175_HOME_KEY, m) 로 기기에도 미러',
      setraw.find('localStorage.setItem(JB175_HOME_KEY, m)') < setraw.find('aiPrefNative(JB175_HOME_KEY, m)')
      and "if(typeof aiPrefNative === 'function') aiPrefNative(JB175_HOME_KEY, m);" in setraw)
splash = cut('  function jbSplashHide(){', '  function jbSplashStart(){', html)
check('jbSplashHide — 스플래시가 사라지는 순간 v289OnSplashGone() 을 peek·번역기 설명서(v271OnSplashGone)보다 먼저 호출',
      'v289OnSplashGone' in splash and splash.find('v289OnSplashGone') < splash.find('v165Peek')
      and splash.find('v289OnSplashGone') < splash.find('v271OnSplashGone'))
vis = func_src(html, 'v271TrScreenVisible')
check('v271TrScreenVisible — 비서 모드 ON 이면 번역기 설명서를 띄우지 않는다 (스플래시가 먼저 사라진 틈 차단)',
      "if(typeof v175HomeModeSafe === 'function' && v175HomeModeSafe() === 'assistant') return false;" in vis)
check('closeAiModal → v289MarkAssistantClosed · v175Switch(assistant) → v289MarkAssistantOpened · v175Boot 의 assistant 조건 유지',
      "if(typeof v289MarkAssistantClosed === 'function') v289MarkAssistantClosed('closeAiModal');" in func_src(html, 'closeAiModal')
      and "if(typeof v289MarkAssistantOpened === 'function') v289MarkAssistantOpened();" in func_src(html, 'v175Switch')
      and "if(mode === 'assistant'){" in func_src(html, 'v175Boot')
      and 'v175OpenAssistant()' in func_src(html, 'v175Boot'))
blk289 = cut('  var v289SplashGone = false', '  /* ==== /v289 ==== */', html)
check('v289 블록 — v289EnsureAssistantHome(비서 모드 ON·닫힘/터치 전·#aiModal hidden 일 때만 열기) · v289OnSplashGone(v180Touched 해제·v175Boot)',
      'function v289EnsureAssistantHome(reason){' in blk289
      and "v175HomeModeSafe() !== 'assistant'" in blk289 and 'if(v289Closed) return false;' in blk289
      and 'if(v289TouchedAfterSplash) return false;' in blk289 and 'if(!m || !m.hidden) return false;' in blk289
      and 'return !!v175OpenAssistant();' in blk289
      and 'function v289OnSplashGone(){' in blk289 and 'v180Touched = false;' in blk289 and 'v175Boot();' in blk289)
check('v289Wire — 스크립트 끝에서 v175Boot 즉시 + 0·450·1400ms 확인 + visibilitychange/pageshow + touchstart/mousedown 는 스플래시가 사라진 뒤에만 터치로 기록',
      "try{ if(typeof v175Boot === 'function') v175Boot(); }catch(e0){}" in blk289
      and "v289EnsureAssistantHome('boot0')" in blk289 and "v289EnsureAssistantHome('boot450')" in blk289
      and "v289EnsureAssistantHome('boot1400')" in blk289
      and 'visibilitychange' in blk289 and 'pageshow' in blk289
      and "if(v289SplashGone) v289TouchedAfterSplash = true;" in blk289)

B_H = r'''
var localStorage = (function(){ var s = {}; return { getItem:function(k){ return s[k] === undefined ? null : s[k]; }, setItem:function(k, v){ s[k] = String(v); } }; })();
var JB175_HOME_KEY = 'jb175_home_mode_v1', jb175Booted = false;
var __native = [];
function aiPrefNative(k, v){ __native.push([k, String(v)]); return true; }
var __els = { aiModal: { hidden: true }, setModal: { hidden: false } };
function v175El(id){ return __els[id] || null; }
function v175Paint(){}
function v175Later(fn, ms){ return 0; }
var __opened = 0, __boot = 0;
function v175OpenAssistant(){ __opened++; __els.aiModal.hidden = false; return true; }
function v180EnsureAssistantHome(){ return true; }
var v180Touched = false;
var v289SplashGone = false, v289TouchedAfterSplash = false, v289Closed = false, v289GoneAt = 0;
''' + func_src(html, 'v175HomeModeGet') + '\n' + func_src(html, 'v175HomeModeSetRaw') + '\n' + func_src(html, 'v175HomeModeSafe') + '\n' + func_src(html, 'v175Boot') + '\n' \
    + func_src(html, 'v289MarkAssistantClosed') + '\n' + func_src(html, 'v289MarkAssistantOpened') + '\n' \
    + func_src(html, 'v289EnsureAssistantHome') + '\n' + func_src(html, 'v289OnSplashGone') + r'''
var out = {};
/* ① 저장 → localStorage + 기기 SharedPreferences 둘 다 */
v175HomeModeSetRaw('assistant');
out.ls = localStorage.getItem('jb175_home_mode_v1');
out.native = JSON.stringify(__native);
out.safe = v175HomeModeSafe();
/* ② 번역기 모드면 v289EnsureAssistantHome 은 아무것도 하지 않는다 */
v175HomeModeSetRaw('translator'); __els.aiModal.hidden = true; __opened = 0;
out.trEnsure = v289EnsureAssistantHome('t'); out.trOpened = __opened;
/* ③ 비서 모드 ON · aiModal hidden → 여행 비서를 첫 화면으로 연다 */
v175HomeModeSetRaw('assistant'); __els.aiModal.hidden = true;
out.ensure1 = v289EnsureAssistantHome('t'); out.opened1 = __opened; out.aiHidden1 = __els.aiModal.hidden;
out.ensure2 = v289EnsureAssistantHome('t');   /* 이미 열려 있으면 그대로 */
/* ④ 사용자가 비서를 닫으면(closeAiModal) 다시 열지 않는다 · 다시 assistant 로 켜면 연다 */
__els.aiModal.hidden = true; v289MarkAssistantClosed('closeAiModal');
out.closedEnsure = v289EnsureAssistantHome('t'); out.closedOpened = __opened;
v289MarkAssistantOpened(); out.openEnsure = v289EnsureAssistantHome('t'); out.openOpened = __opened;
/* ⑤ 스플래시가 사라진 뒤 화면을 만졌으면 되돌리지 않는다 */
__els.aiModal.hidden = true; v289TouchedAfterSplash = true;
out.touchEnsure = v289EnsureAssistantHome('t'); out.touchOpened = __opened;
v289TouchedAfterSplash = false;
/* ⑥ 스플래시가 사라지는 순간: 스플래시를 눌러 넘긴 v180Touched 는 풀고 v175Boot 로 연다 */
__els.aiModal.hidden = true; v180Touched = true; jb175Booted = false; __opened = 0;
out.splashGone = v289OnSplashGone(); out.goneTouched = v180Touched; out.goneOpened = __opened;
out.goneSplashFlag = v289SplashGone; out.aiHidden2 = __els.aiModal.hidden;
JSON.stringify(out);
'''
try:
    bq = json.loads(quickjs.Context().eval(B_H))
except Exception as exc:  # noqa: BLE001
    bq = {}
    print('  quickjs(v289 boot) 오류:', str(exc)[:400])
check('quickjs: v175HomeModeSetRaw(assistant) — localStorage + 기기 저장 둘 다 assistant · v175HomeModeSafe() assistant',
      bq.get('ls') == 'assistant' and bq.get('native') == '[["jb175_home_mode_v1","assistant"]]' and bq.get('safe') == 'assistant', str(bq.get('native')))
check('quickjs: 번역기 모드 → 아무 것도 안 함 · 비서 모드 ON·hidden → 첫 화면으로 열림(1회) · 이미 열려 있으면 그대로',
      bq.get('trEnsure') is False and bq.get('trOpened') == 0 and bq.get('ensure1') is True and bq.get('opened1') == 1
      and bq.get('aiHidden1') is False and bq.get('ensure2') is False, str({k: bq.get(k) for k in ['trEnsure', 'opened1', 'ensure2']}))
check('quickjs: 사용자가 닫았으면(closeAiModal) 다시 열지 않음 · 다시 켜면(assistant) 열기 · 스플래시 뒤 터치가 있으면 되돌리지 않음',
      bq.get('closedEnsure') is False and bq.get('closedOpened') == 1 and bq.get('openEnsure') is True and bq.get('openOpened') == 2
      and bq.get('touchEnsure') is False and bq.get('touchOpened') == 2,
      str({k: bq.get(k) for k in ['closedEnsure', 'openOpened', 'touchEnsure']}))
check('quickjs: v289OnSplashGone — 스플래시를 눌러 넘긴 v180Touched 를 풀고 v175Boot 로 여행 비서를 연다',
      bq.get('goneTouched') is False and bq.get('goneOpened') == 1
      and bq.get('goneSplashFlag') is True and bq.get('aiHidden2') is False, str({k: bq.get(k) for k in ['splashGone', 'goneTouched', 'goneOpened', 'aiHidden2']}))

# ---- quickjs: 기기 SharedPreferences 에서 jb175_home_mode_v1 복원 ----
RESTORE_H = r'''
var __store = {}, __dev = { 'gemini_key_v1': 'AIzaFROMDEVICE', 'jb175_home_mode_v1': 'assistant', 'ai_unknown_key': 'zzz' };
var localStorage = {
  getItem: function(k){ return Object.prototype.hasOwnProperty.call(__store, k) ? __store[k] : null; },
  setItem: function(k, v){ __store[k] = String(v); },
  removeItem: function(k){ delete __store[k]; }
};
var B = { savePref: function(k, v){ if(v) __dev[k] = String(v); else delete __dev[k]; }, removePref: function(k){ delete __dev[k]; },
  loadAllPrefs: function(){ return JSON.stringify(__dev); } };
var Native = {};
''' + prefs_blk + r'''
JSON.stringify({ mode: localStorage.getItem('jb175_home_mode_v1'), key: localStorage.getItem('gemini_key_v1'), unknown: localStorage.getItem('ai_unknown_key') });
'''
try:
    rq = json.loads(quickjs.Context().eval(RESTORE_H))
except Exception as exc:  # noqa: BLE001
    rq = {}
    print('  quickjs(prefs restore) 오류:', str(exc)[:300])
check('quickjs: localStorage 가 비워진 뒤(앱 업데이트) 부팅 복원 — jb175_home_mode_v1 = assistant 가 기기에서 되살아난다',
      rq.get('mode') == 'assistant' and rq.get('key') == 'AIzaFROMDEVICE' and rq.get('unknown') is None, str(rq))

# ---- quickjs: 3단 순환 스와이프 (비서 → 커뮤니티 → 번역기) ----
RING_H = r'''
var __mode = 'assistant';
function v175HomeModeSafe(){ return __mode; }
''' + func_src(html, 'v285SwipeMode') + '\n' + func_src(html, 'v285SwipeRing') + '\n' + func_src(html, 'v285SwipeTarget') + r'''
var out = {};
out.ringOn = v285SwipeRing();
out.on1 = v285SwipeTarget('assistant', 'left');
out.on2 = v285SwipeTarget('community', 'left');
out.on3 = v285SwipeTarget('translator', 'left');
out.on4 = v285SwipeTarget('translator', 'right');
out.on5 = v285SwipeTarget('assistant', 'right');
__mode = 'translator';
out.ringOff = v285SwipeRing();
out.off1 = v285SwipeTarget('translator', 'left');
out.off2 = v285SwipeTarget('assistant', 'left');
out.off3 = v285SwipeTarget('community', 'left');
JSON.stringify(out);
'''
try:
    gq = json.loads(quickjs.Context().eval(RING_H))
except Exception as exc:  # noqa: BLE001
    gq = {}
    print('  quickjs(ring) 오류:', str(exc)[:300])
check('quickjs: v328 비서 모드 ON 일직선 — 커뮤니티 →(다음) 비서 → 번역기 · 번역기 왼쪽 차단('') · 커뮤니티 오른쪽 차단('') · OFF [커뮤니티-번역기-비서] 순환 유지',
      gq.get('ringOn') == ['community', 'assistant', 'translator'] and gq.get('on1') == 'translator' and gq.get('on2') == 'assistant'
      and gq.get('on3') == '' and gq.get('on4') == 'assistant' and gq.get('on5') == 'community'
      and gq.get('ringOff') == ['community', 'translator', 'assistant'] and gq.get('off1') == 'assistant'
      and gq.get('off2') == 'community' and gq.get('off3') == 'translator', str(gq.get('ringOn')) + ' ' + str(gq.get('ringOff')))
check('스와이프 실행 — 비서만 열림에서 왼쪽→커뮤니티(v276OpenCommunity) · 커뮤니티 왼쪽→번역기(v283CommToTranslator) · 번역기 왼쪽→비서(openAiModal) 연결 유지',
      "if(v276OpenCommunity(dx < 0 ? 'left' : 'right')) return (dx < 0) ? 'left' : 'right';" in html
      and "if(typeof v283CommToTranslator === 'function' && v283CommToTranslator()) return 'left';" in html
      and "if(typeof openAiModal === 'function'){ openAiModal(); return 'assistant'; }" in html)

print('\n' + '=' * 74)
if fails:
    print('v289 실패 %d / %d' % (len(fails), checks[0]))
    for x in fails:
        print('  -', x)
    sys.exit(1)
print('ALL PASS — %d checks' % checks[0])
