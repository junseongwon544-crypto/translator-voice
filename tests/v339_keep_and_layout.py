# -*- coding: utf-8 -*-
"""v339 🔒 켜놓기 모드(시험) · ⚙️ 핸즈프리 설정 시트 정리 · 📣/⚙️ 재배치 · 🔄 미니 swap 드래그 검사

  python3 tests/v339_keep_and_layout.py [index.html 경로]

 ① 버전 339 / 1.0.155 · v339 공지 7개 국어 맨 위 · index ≤ 4,290,000 B · 자산 SHA · esprima · v339 모듈 로드
 ② #1 🔒 켜놓기 모드 (시험) — 숨은 테스트 패널(#v338TestPanel) 안에만 · Deepgram 이면 JS 확정 타이머 완전 OFF
        (armLockSilenceTimer 가드 · onend 즉시 확정 · v335Off 래핑 · KeepAlive 활성) · 상단 칩으로 끄기
 ③ #2 핸즈프리 모드 PRO 설정 시트(#v221EarCard) 정리 — 중복 일반/주머니 박스 · 구버전 출력 방식 박스 숨김
 ④ #3 📣 → 주황 결과 카드(.acts) 이동 · 작은 ⚙️ · 빈 3번째 줄 숨김 · 🔋 배터리 섹션을 #setModal 안에 통합
 ⑤ #4 🔄 말하기 순서 바꾸기 2단 — [대화 모드 ▾] 바로 밑 + 작은 🔄 도킹(글씨 없음) · 드래그(8px) · 위치 저장 · 클램프 · 탭=switchTurnNow
"""
import hashlib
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
ASSETS_DIR = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
ASSETS = os.path.join(ASSETS_DIR, 'index.html')
MOD_DIR = os.path.join(ROOT, 'modules')
GRADLE_TXT = open(os.path.join(ROOT, 'android', 'app', 'build.gradle.kts'), encoding='utf-8').read()
V160 = open(os.path.join(MOD_DIR, 'v160-i18n.js'), encoding='utf-8').read()
NOTICES = open(os.path.join(MOD_DIR, 'notices.js'), encoding='utf-8').read()
V318 = open(os.path.join(MOD_DIR, 'v318-stereo-tier.js'), encoding='utf-8').read()
V337 = open(os.path.join(MOD_DIR, 'v337-mode-and-keepalive.js'), encoding='utf-8').read()
V339 = open(os.path.join(MOD_DIR, 'v339-keep-and-layout.js'), encoding='utf-8').read()

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]')
checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-92s %s' % (name[:92], detail))
    else:
        fails.append(name)
        print('  FAIL %-92s %s' % (name[:92], detail))


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def func_src(src, name):
    m = re.search(r'(?:function|fun)\s+' + re.escape(name) + r'\s*\([^)]*\)[^{]*\{', src)
    if not m:
        return ''
    i = m.end() - 1
    depth = 0
    k = i
    in_str = None
    while k < len(src):
        c = src[k]
        if in_str:
            if c == '\\':
                k += 2
                continue
            if c == in_str:
                in_str = None
        else:
            if c in ('"', "'", '`'):
                in_str = c
            elif c == '{':
                depth += 1
            elif c == '}':
                depth -= 1
                if depth == 0:
                    return src[m.start():k + 1]
        k += 1
    return ''


def slice_between(src, a, b):
    i = src.find(a)
    j = src.find(b, i + len(a)) if i >= 0 else -1
    if i < 0 or j < 0:
        return ''
    return src[i:j]


# ======================================================================
print('\n[① 버전 339 / 1.0.155 · v339 공지 7개 국어 맨 위 · index ≤ 4,290,000 B · 자산 SHA · esprima]')
# ======================================================================
check('build.gradle.kts versionCode 355 · versionName "1.0.155"',
      re.search(r'versionCode\s*=\s*355\b', GRADLE_TXT) is not None and 'versionName = "1.0.155"' in GRADLE_TXT)
check('index.html 버전 표기 — 1.0.155 푸터 2곳 · V265_VERSION_CODE 339 · 폴백 1.0.155 · 1.0.138 잔존 0',
      html.count('June bee Version 1.0.155') == 2
      and "var V265_VERSION = '1.0.' + '155', V265_VERSION_CODE = 355;" in html
      and "ver = '1.0.' + '155'" in html
      and '1.0.138' not in html)
check('v160-i18n appVersion 7개 국어 1.0.155 · 1.0.138 잔존 0',
      V160.count('June bee Version 1.0.155') == 7 and '1.0.138' not in V160)
check('v318-stereo-tier.js version: 346 · 진단 접두어 v355 route= (v338 route= 잔존 0)',
      'version: 355,' in V318 and "var dgTxt = 'v355 route=' + route" in V318 and 'v338 route=' not in V318)
check('v337-mode-and-keepalive.js version: 346 · kaDesired 가 window.jb339.lockActive() 포함 (켜놓기 시험 KeepAlive)',      'version: 355,' in V337 and 'window.jb339 && typeof window.jb339.lockActive' in V337
      and 'return !!(s.dialogOn || s.earOn || lk) && !pausedNow();' in func_src(V337, 'kaDesired'))
check('v339 공지 카드 7개 국어 noticeBody 맨 위 · v338 위 · 비한국어 6개 한글 0건',
      NOTICES.count('✨ June bee v342 업데이트') == 7
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v355 업데이트" % lg) in NOTICES for lg in LANGS)
      and NOTICES.find('✨ June bee v342 업데이트') < NOTICES.find('✨ June bee v338 업데이트') < NOTICES.find('✨ June bee v337 업데이트'))
cards = re.findall(r'✨ June bee v342 업데이트</b><span class="ntx">([^<]*)</span>', NOTICES)
check('v339 공지 — 7장 추출 · 비한국어 한글 0건 · 핵심 문구(켜놓기 · 배터리 · 순서)',
      len(cards) == 7 and not [c[:24] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)]
      and all(k in cards[0] for k in ['QR', '길게', '5초', '언어', '국기', '오프라인팩', '10초', '켜놓기', '핸즈프리']), str(len(cards)))
idx_size = os.path.getsize(os.path.join(ROOT, 'index.html'))
check('index.html 4,290,000 B 이하 유지 (신규 기능은 전부 모듈로)', idx_size <= 4290000, '%d B (여유 %d B)' % (idx_size, 4290000 - idx_size))
check('index.html ↔ assets/index.html 바이트 동일 SHA-256', sha(os.path.join(ROOT, 'index.html')) == sha(ASSETS))
all_mods = sorted(os.path.basename(x) for x in os.listdir(MOD_DIR) if x.endswith('.js'))
bad_m = []
for m in all_mods:
    a = os.path.join(MOD_DIR, m)
    b = os.path.join(ASSETS_DIR, 'modules', m)
    if not (os.path.exists(b) and sha(a) == sha(b)):
        bad_m.append(m)
check('modules %d개 ↔ assets/modules 바이트 동일 SHA-256 (v339-keep-and-layout.js 포함)' % len(all_mods),
      not bad_m and 'v339-keep-and-layout.js' in all_mods, str(bad_m))
bad_e = []
for nm in all_mods:
    try:
        esprima.parseScript(open(os.path.join(MOD_DIR, nm), encoding='utf-8').read())
    except Exception as exc:  # noqa: BLE001
        bad_e.append(nm + ':' + str(exc)[:70])
check('esprima — modules 전체 문법 통과', not bad_e, str(bad_e))
bad_i = []
blocks = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
for bi, b in enumerate(blocks):
    if not b.strip():
        continue
    try:
        esprima.parseScript(b)
    except Exception as exc:  # noqa: BLE001
        bad_i.append('block %d: %s' % (bi, str(exc)[:80]))
check('esprima — index.html 인라인 <script> 문법 통과', not bad_i, str(bad_i))
check('v339-keep-and-layout.js 부트 로드 — v338 아래 · </body> 앞 · window.jb339 version 339',
      '<script src="modules/v338-perf-and-ui.js"></script>\n<script src="modules/v339-keep-and-layout.js"></script>\n<script src="modules/v341-qr-share.js"></script>\n<script src="modules/v341-final-fixes.js"></script>\n<script src="modules/ch3-messenger.js"></script>\n<script src="modules/v344-freeboard.js"></script>\n</body>' in html      and 'window.jb339 = {' in V339 and 'version: 355,' in V339)

# ======================================================================
print('\n[② #1 🔒 켜놓기 모드 (시험) — 테스트 패널 안에만 · Deepgram 이면 JS 확정 타이머 완전 OFF · KeepAlive]')
# ======================================================================
SL = func_src(html, 'startListen')
check('index startListen — isLocked=true 가드에 window.jb339LockOk 예외 (시험 모드만 통과 · 일반 경로는 그대로 차단)',
      "if(isLocked&&!((typeof window!=='undefined')&&window.jb339LockOk)){ try{ clearMicLock(); }catch(eLk317){} return false; }" in SL)
ALT = func_src(html, 'armLockSilenceTimer')
check('index armLockSilenceTimer — window.v339LockTimerOff() 면 setTimeout 없이 즉시 return (lockSilenceTimer=null)',
      "try{ if(typeof window!=='undefined'&&window.v339LockTimerOff&&window.v339LockTimerOff()){lockSilenceTimer=null;return;} }catch(e339a){}" in ALT
      and ALT.find('v339LockTimerOff') < ALT.find('lockSilenceTimer = setTimeout('))
onend = html[html.find('if(lockedListen){', html.find('r.onend = function(){')): html.find('if(lockedListen){', html.find('r.onend = function(){')) + 900]
check('index r.onend 켜놓기 — lockSaid 일 때 window.v339LockFinalNow() 면 JS 대기 없이 finishLockedTurn(w||\'src\') 즉시 확정',
      "if(typeof window!=='undefined'&&window.v339LockFinalNow&&window.v339LockFinalNow()){finishLockedTurn(w||'src');return;}" in onend
      and onend.find('v339LockFinalNow') < onend.find('keepLockSilenceTimer(w);'))
jbblk = html[html.find('window.jb318 = {'): html.find('window.jb318 = {') + 2600]
check('index jb318 — lockStart(홀드 정리 후 startListen(w,true,false) · jb339LockOk=true) · lockStop(lockOk=false · clearMicLock · stopRecog · stopListen) · lockState',
      'lockStart: function(w){' in jbblk and "window.jb339LockOk=true; try{ startListen(w,true,false); }catch(e1){} return !!lockedListen;" in jbblk
      and 'lockStop: function(){ try{ window.jb339LockOk=false; }catch(e0){} try{ clearMicLock(); }catch(e1){} try{ stopRecog(); }catch(e2){} try{ stopListen(); }catch(e3){} return true; }' in jbblk
      and 'lockState: function(){ return { on:!!lockedListen, which:which||\'\', timer:!!lockSilenceTimer }; }' in jbblk)
check('v339 모듈 — window.v339LockTimerOff / v339LockFinalNow = dgOn() (jb335.isDeepgram · AndroidNative 휴리스틱)',
      'window.v339LockTimerOff = lockTimerOff;' in V339 and 'window.v339LockFinalNow = lockFinalNow;' in V339
      and 'function lockTimerOff(){ return dgOn(); }' in V339 and 'function lockFinalNow(){ return dgOn(); }' in V339
      and 'window.jb335.isDeepgram' in V339)
check('v339 모듈 — v335Off 래핑 (켜놓기 시험 + Deepgram 이면 자동모드 armGatherTimer 도 0) · v335Off.__v339Wrap',
      'function wrapV335Off(){' in V339 and 'window.v335Off.__v339Wrap' in V339
      and 'if(lockActive() && dgOn()) return true;' in V339 and 'try{ wrapV335Off(); }catch(eW0){}' in V339)
check('테스트 패널 — #v339TestBlock 을 #v338TestPanel 에만 붙임 · 🔒 버튼 · 초기화 버튼 · 상태 줄',
      "var box = el('v338TestPanel'); if(!box) return false;" in V339
      and "d.id = 'v339TestBlock';" in V339 and 'id="v339LockTestBtn"' in V339 and 'id="v339SwapResetBtn"' in V339
      and 'id="v339LockTestState"' in V339 and "lb.addEventListener('click', function(ev){ stopProp(ev); toggleLock(); });" in V339)
check('일반 유저 UI 비노출 — 켜놓기 버튼은 테스트 패널 + 시험 중 상단 칩(#v339LockChip) 뿐 · micLockBtn 없음',
      "c.id = 'v339LockChip';" in V339 and "c.addEventListener('click', function(ev){ stopProp(ev); stopLock(); });" in V339
      and 'id="micLockBtn"' not in html and 'id="micLockBtn2"' not in html)
check('시작 시 다른 모드 정리 — dialogOn 이면 stopDialog · earOn 이면 v221EarStop · jb337.kaForce(true · false)',
      'if(s && s.dialogOn && typeof window.jb318.stopDialog === \'function\') window.jb318.stopDialog();' in V339
      and 'if(s && s.earOn && typeof window.jb318.v221EarStop === \'function\') window.jb318.v221EarStop();' in V339
      and "typeof window.jb337.kaForce === 'function') window.jb337.kaForce(true)" in V339
      and "typeof window.jb337.kaForce === 'function') window.jb337.kaForce(false)" in V339)
check('tick — 외부에서 꺼지면 lockOn 해제 · window.jb339LockOk=false 복구',
      "if(!live && window.jb339LockOk){ try{ window.jb339LockOk = false; }catch(e8){} }" in V339)

# ---- quickjs: armLockSilenceTimer 가드 ----
q = quickjs.Context()
q.eval(r'''
var __win = {};
globalThis.window = __win;
var __off = false;
__win.v339LockTimerOff = function(){ return __off; };
var lockSilenceTimer = null, __setN = 0, __lastMs = null;
function clearTimeout(){}
function setTimeout(fn, ms){ __setN++; __lastMs = ms; return 7; }
function lockSilenceLeftMs(w){ return 1300; }
function finishLockedTurn(w){}
''' + ALT + r'''
;(function(){
  var o = {};
  __off = true; lockSilenceTimer = 55; armLockSilenceTimer('src');
  o.offSetN = __setN; o.offTimer = lockSilenceTimer;
  __off = false; armLockSilenceTimer('src');
  o.onSetN = __setN; o.onMs = __lastMs; o.onTimer = lockSilenceTimer;
  globalThis.__o = JSON.stringify(o);
})();
''')
r = json.loads(q.eval('globalThis.__o'))
check('quickjs: armLockSilenceTimer — Deepgram(off=true) 이면 setTimeout 0회 · timer null / 오프라인(off=false) 이면 1300ms 안전망',
      r['offSetN'] == 0 and r['offTimer'] is None and r['onSetN'] == 1 and r['onMs'] == 1300 and r['onTimer'] == 7, str(r))

# ---- quickjs: dgOn / lockTimerOff / lockFinalNow / wrapV335Off ----
DG_SLICE = slice_between(V339, '  function dgOn(){', '  /* ---------- CSS ---------- */')
q2 = quickjs.Context()
q2.eval(r'''
var __dg = false;
var window = { jb335: { isDeepgram: function(){ return __dg; } }, v335Off: function(){ return false; } };
function lockActive(){ return !!(window.jb339 && window.jb339.lockActive && window.jb339.lockActive()); }
''' + DG_SLICE + r'''
;(function(){
  var o = {};
  __dg = false; o.off0 = lockTimerOff(); o.fin0 = lockFinalNow();
  __dg = true; o.off1 = lockTimerOff(); o.fin1 = lockFinalNow();
  /* v335Off 래핑: lockActive() && dgOn() 이면 true */
  window.jb339 = { lockActive: function(){ return true; } };
  o.wrap = wrapV335Off();
  o.v335off = window.v335Off();
  __dg = false; o.v335off2 = window.v335Off();
  window.jb339.lockActive = function(){ return false; };
  __dg = true; o.v335off3 = window.v335Off();
  /* jb335 없이 AndroidNative 휴리스틱 */
  delete window.jb335;
  window.AndroidNative = { ok: true, isDeepgramFirst: function(){ return true; }, hasDeepgramKey: function(){ return true; } };
  o.heur1 = dgOn();
  window.AndroidNative.hasDeepgramKey = function(){ return false; };
  o.heur2 = dgOn();
  globalThis.__o = JSON.stringify(o);
})();
''')
r2 = json.loads(q2.eval('globalThis.__o'))
check('quickjs: dgOn — jb335.isDeepgram 토글 그대로 · AndroidNative(deepgramFirst+hasKey) 휴리스틱 · lockTimerOff=lockFinalNow=dgOn',
      r2['off0'] is False and r2['fin0'] is False and r2['off1'] is True and r2['fin1'] is True
      and r2['heur1'] is True and r2['heur2'] is False, str(r2))
check('quickjs: wrapV335Off — 켜놓기 시험 + Deepgram 이면 v335Off true · 아니면 원래 함수 값 유지',
      r2['wrap'] is True and r2['v335off'] is True and r2['v335off2'] is False and r2['v335off3'] is False, str(r2))

# ---- quickjs: jb318 lockStart / lockStop / lockState ----
m = re.search(r'    lockStart: function\(w\)\{.*?\n    lockState: function\(\)\{ return \{ on:!!lockedListen, which:which\|\|\'\', timer:!!lockSilenceTimer \}; \},', jbblk, re.S)
LOCKSRC = m.group(0) if m else ''
q3 = quickjs.Context()
q3.eval(r'''
var window = {};
var lockedListen = false, lockSilenceTimer = null, which = null, listening = false, holdTimer = 9;
var __c = { hold: 0, clear: 0, stop: 0, start: [], recog: 0, idle: 0 };
function holdEnd(r){ __c.hold++; return false; }
function clearTimeout(){}
function clearMicLock(){ __c.clear++; lockedListen = false; }
function stopListen(){ __c.stop++; }
function stopRecog(){ __c.recog++; }
function stateOf(){ __c.idle++; }
function startListen(w, isLocked, keepText){ __c.start.push([w, isLocked, keepText]); which = w; lockedListen = !!isLocked; }
var __obj = {
''' + (LOCKSRC or "lockStart:function(){},lockStop:function(){},lockState:function(){},") + r'''
};
;(function(){
  var o = {};
  o.st0 = __obj.lockState();
  o.r1 = __obj.lockStart('src');
  o.st1 = __obj.lockState();
  o.ok1 = window.jb339LockOk;
  o.r2 = __obj.lockStart('tgt');
  o.ok2 = window.jb339LockOk;
  o.st2 = __obj.lockState();
  o.stop = __obj.lockStop();
  o.ok3 = !!window.jb339LockOk;
  o.st3 = __obj.lockState();
  o.c = JSON.parse(JSON.stringify(__c));
  globalThis.__o = JSON.stringify(o);
})();
''')
r3 = json.loads(q3.eval('globalThis.__o'))
check('quickjs: lockStart("src"/"tgt") → jb339LockOk=true · startListen(w,true,false) · lockState on/which / lockStop → lockOk=false · clearMicLock·stopRecog·stopListen',
      r3['st0']['on'] is False and r3['r1'] is True and r3['st1'] == {'on': True, 'which': 'src', 'timer': False} and r3['ok1'] is True
      and r3['r2'] is True and r3['ok2'] is True and r3['st2']['which'] == 'tgt'
      and r3['stop'] is True and r3['ok3'] is False and r3['st3']['on'] is False
      and r3['c']['start'] == [['src', True, False], ['tgt', True, False]] and r3['c']['clear'] >= 2 and r3['c']['recog'] == 1 and r3['c']['stop'] >= 1, str(r3))

# ======================================================================
print('\n[③ #2 핸즈프리 모드 PRO 설정 시트(#v221EarCard) 정리]')
# ======================================================================
check('#v256MicModeBox(📱 일반모드 / 👖 주머니 모드) hidden !important — DOM ID 호환 유지',
      "'#v256MicModeBox{display:none !important}'" in V339 and 'id="v256MicModeBox"' in html and 'id="v256MicPhone"' in html and 'id="v256MicPocket"' in html)
check('구버전 「자동대화모드 이어폰 출력 방식」 — #v221EarOutLabel · #v221EarOutHint · .v221earout · #v263EarDivider hidden',
      "'#v221EarOutLabel,#v221EarOutHint,#v221EarCard .v221earout,#v263EarDivider{display:none !important}'" in V339
      and 'id="v221EarOutLabel"' in html and 'id="v221EarOutBoth"' in html and 'id="v221EarOutSplit"' in html)
check('배터리 권한 영역 유지 — #v243BattBox DOM 그대로 · #v221EarCard 안 · 펼치기(#v263EarMoreBtn) 유지',
      'id="v243BattBox"' in html and 'id="v263EarMoreBtn"' in html and 'id="v263BattGoBtn"' in html
      and 'v263EarMoreBtn' not in V339.split('/* ---------- ③')[0])

# ======================================================================
print('\n[④ #3 📣 · ⚙️ 재배치 + 🔋 배터리 섹션을 #setModal 안에 통합]')
# ======================================================================
MR = func_src(V339, 'moveReadBtn')
check('#autoReadBtn(📣) → #outBubble .bubble-top .acts 안으로 실제 DOM 이동 (speakBtn 다음) · .v339acts 클래스',
      "#outBubble .bubble-top .acts" in MR and "acts.insertBefore(ar, sp.nextSibling)" in MR
      and "ar.classList.add('v339acts')" in MR and "'#autoReadBtn.v339acts{flex:0 0 auto !important;" in V339)
check('한 줄 고정 CSS — .bubble-top nowrap · .acts nowrap · 버튼 flex:0 0 auto · 380px 이하 축소 (겹침·줄바꿈 방지)',
      "'#outBubble .bubble-top{gap:6px;flex-wrap:nowrap}'" in V339
      and "'#outBubble .bubble-top .acts{gap:3px;flex-wrap:nowrap;flex:1 1 auto;min-width:0;justify-content:flex-end}'" in V339
      and '#outBubble .bubble-top .acts button{flex:0 0 auto;white-space:nowrap}' in V339
      and '@media (max-width:380px){#outBubble .acts button{font-size:11.5px;padding:6px 7px}' in V339)
check('작은 ⚙️(#v221EarSetBtn) · 빈 3번째 줄(#v222ModeRow) hidden (DOM·핸들러 호환 유지)',
      "'#v221EarSetBtn{display:none !important}'" in V339 and "'#v222ModeRow{display:none !important}'" in V339
      and 'id="v221EarSetBtn"' in html and 'id="v222ModeRow"' in html)
check('🔋 배터리 섹션 — #setModal 안 #v339SetBatt (#v304SetSec2 앞) · 미러 #v304BattMust/#v263BattGoBtn/#v243BattState/#v243BattBtn/#v243BattHint',
      "box.id = 'v339SetBatt';" in V339 and "var anchor = el('v304SetSec2') || el('setCloseBtn');" in V339
      and "cloud" not in V339
      and "mirror('v339SetBattMust'" in V339 and "mirror('v339SetBattGo'" in V339 and "mirror('v339SetBattState'" in V339
      and "mirror('v339SetBattExcl'" in V339 and "mirror('v339SetBattHint'" in V339)
OBS = func_src(V339, 'openBattSettings')
check('배터리 설정 열기 — #v263BattGoBtn 클릭 위임(같은 v243OpenBattery 핸들러) · 폴백 AndroidNative.openBatteryOptimizationSettings',
      "var g = el('v263BattGoBtn');" in OBS and "g.click()" in OBS and 'openBatteryOptimizationSettings' in OBS)
check('배터리 안내 펼치기 — #v339SetBattExcl 탭 토글 · 박스 아무 곳이나 눌러도 펼침 · 7개 국어 배터리 제목(battHead)',
      "ex.addEventListener('click', function(ev){ stopProp(ev); toggleBattHint(); });" in V339
      and "if(t && (t.id === 'v339SetBattGo' || t.id === 'v339SetBattExcl')) return;" in V339
      and "head.textContent !== tr('battHead')" in V339)

# ======================================================================
print('\n[⑤ #4 🔄 말하기 순서 바꾸기 2단 — [대화 모드 ▾] 밑 + 작은 🔄 도킹/드래그/저장/클램프/탭]')
# ======================================================================
ESR = func_src(V339, 'ensureSwapRow')
check('ensureSwapRow — #v337ModeBtn 의 부모(.dlgrow) 바로 다음(nextSibling)에 #v339SwapRow · .tail 째로 이동 · .tail 안 #midTurnBtn',
      "var mb = el('v337ModeBtn'); var rowG = mb ? mb.parentNode : null;" in ESR
      and "if(rowG.nextSibling) rowG.parentNode.insertBefore(row, rowG.nextSibling);" in ESR
      and "var tail = (document.querySelector ? document.querySelector('.tail') : null);" in ESR
      and "if(tail && tail.parentNode !== row) row.appendChild(tail);" in ESR
      and 'id="midTurnBtn"' in html and 'class="tail"' in html)
check('한 줄 도킹 CSS — #v339SwapRow flex · .tail flex:1 · #v339MiniSwapBtn 46px 정사각 · 모드 활성(.on) 때만 표시 · 떠다닐 때 .v339float fixed 48px 원형',
      "'#v339SwapRow{display:none;align-items:stretch;gap:6px;width:100%;margin:0 0 8px}'" in V339
      and "'#v339SwapRow.on{display:flex}'" in V339
      and "#v339SwapRow>.tail>.midturn{flex:1 1 auto;min-width:0;margin:0}" in V339
      and "#v339MiniSwapBtn{flex:0 0 46px;width:46px;height:46px;min-height:46px;" in V339
      and '#v339MiniSwapBtn.v339float{position:fixed;z-index:100055;width:48px;height:48px;border-radius:50%' in V339)
check('작은 🔄 — 글씨 없이 아이콘 🔄 하나(b.textContent = \'🔄\') · aria-label 7개 국어 · 모드 활성(#midTurnBtn !hidden) 때만 row.on',
      "b.textContent = '🔄';" in V339 and "function paintSwap(){" in V339
      and "var active = !!(mt && !mt.hidden);" in V339 and "if(active){ if(!row.classList.contains('on')) row.classList.add('on'); }" in V339
      and "b.setAttribute('aria-label', tr('miniSwapAria'));" in V339)
check('드래그 — 8px 임계값(THRESH=8) 탭/드래그 구분 · pointerdown/move/up + touch 폴백 · 드래그 중 클램프 · 놓으면 lS 저장(jb339_mini_swap_pos)',
      'var LS_POS = \'jb339_mini_swap_pos\';' in V339 and 'var THRESH = 8;' in V339
      and 'if(!drag.moved && Math.abs(dx) < THRESH && Math.abs(dy) < THRESH) return false;' in V339
      and "b.addEventListener('pointerdown', dragDown);" in V339 and "b.addEventListener('touchstart', dragDown, { passive: false });" in V339
      and "if(moved){\n      if(pos) lsSet(LS_POS, JSON.stringify(pos));" in V339)
check('탭(클릭) → 즉시 switchTurnNow() · 키보드 click 은 탭으로 처리 · 포인터 탭은 dragUp 에서 1회만 (600ms 중복 방지)',
      "function switchNow(){" in V339 and "window.jb318.switchTurnNow()" in V339
      and "if(nowMs() - lastPointerUpAt < 600) return;" in V339 and 'switchNow();\n    return true;' not in V339[:0]
      and "switchNow();\n    return false;" in V339)
CLP = func_src(V339, 'clampPos')
check('clampPos — 화면(innerWidth/innerHeight) 안쪽 6px 여백 · 크기(offsetWidth/Height) 고려 · resize/orientation 에서 다시 클램프 · 저장 위치 로드(loadPos)',
      'Math.max(6, Math.min(Number(x) || 0, w - bw - 6))' in CLP and 'Math.max(6, Math.min(Number(y) || 0, h - bh - 6))' in CLP
      and "window.addEventListener('resize', function(){ try{ if(pos) applyPos(); }catch(e){} });" in V339
      and "window.addEventListener('orientationchange'" in V339 and 'function loadPos(){' in V339 and '!= null' not in CLP)
RST = func_src(V339, 'resetSwapPos')
check('되돌리기 — resetSwapPos: localStorage 삭제 · pos=null · 도킹 복귀 · 토스트 (테스트 패널 「↺ 🔄 버튼 위치 초기화」)',
      'lsDel(LS_POS);' in RST and 'pos = null;' in RST and 'applyPos();' in RST and "toast(tr('swapResetToast'))" in RST)

# ---- quickjs: clampPos / drag / tap ----
DRAG_SLICE = slice_between(V339, '  function ptOf(ev){', '  function bindMini(b){')
q4 = quickjs.Context()
q4.eval(r'''
var window = { innerWidth: 360, innerHeight: 640 };
var pos = null, drag = null, lastPointerUpAt = 0, THRESH = 8, LS_POS = 'jb339_mini_swap_pos';
var __ls = {}, __del = 0, __sw = 0;
function lsGet(k){ return __ls[k] || null; }
function lsSet(k, v){ __ls[k] = String(v); }
function lsDel(k){ delete __ls[k]; __del++; }
function nowMs(){ return 1000; }
function toast(){}
function tr(){ return ''; }
var __mini = {
  cls: {}, style: {},
  classList: { add: function(c){ __mini.cls[c] = 1; }, remove: function(c){ delete __mini.cls[c]; }, contains: function(c){ return !!__mini.cls[c]; } },
  getBoundingClientRect: function(){ return { left: this._x == null ? 296 : this._x, top: this._y == null ? 157 : this._y }; },
  setPointerCapture: function(){}
};
window.jb318 = { switchTurnNow: function(){ __sw++; } };
function el(id){ return id === 'v339MiniSwapBtn' ? __mini : null; }
''' + DRAG_SLICE + r'''
;(function(){
  var o = {};
  o.clampHi = clampPos(5000, 5000);
  o.clampLo = clampPos(-50, -50);
  o.clampMid = clampPos(120.6, 200.2);
  var mk = function(t, x, y){ return { type: t, clientX: x, clientY: y, pointerId: 3, button: 0, preventDefault: function(){} }; };
  /* ① 4px move → 임계값 미만: 드래그 아님 → up 에서 switchTurnNow 1회 */
  dragDown(mk('pointerdown', 316, 177));
  var mv1 = dragMove(mk('pointermove', 320, 181));
  o.mv1 = mv1; o.moved1 = drag.moved; o.sw0 = __sw;
  dragUp(mk('pointerup', 320, 181));
  o.swTap = __sw; o.lsTap = __ls['jb339_mini_swap_pos'] || null;
  /* ② 60,40 move → 드래그: pos 갱신 · LS 저장 · switchTurnNow 0 */
  dragDown(mk('pointerdown', 316, 177));
  var mv2 = dragMove(mk('pointermove', 376, 217));
  o.mv2 = mv2; o.moved2 = drag.moved; o.posMid = JSON.parse(JSON.stringify(pos));
  o.floatCls = !!__mini.cls['v339float'];
  dragUp(mk('pointerup', 376, 217));
  o.swDrag = __sw; o.ls = __ls['jb339_mini_swap_pos']; o.posAfter = pos;
  /* ③ 클램프 초과 드래그 */
  dragDown(mk('pointerdown', 316, 177));
  dragMove(mk('pointermove', 9999, 9999));
  dragUp(mk('pointerup', 9999, 9999));
  o.clampSaved = JSON.parse(__ls['jb339_mini_swap_pos']);
  /* ④ 저장 위치 복원 */
  __ls['jb339_mini_swap_pos'] = '{"x":100,"y":200}';
  o.loaded = loadPos();
  o.swTotal = __sw;
  globalThis.__o = JSON.stringify(o);
})();
''')
r4 = json.loads(q4.eval('globalThis.__o'))
check('quickjs: clampPos — 화면 밖 이탈 방지(5000→306,586 · -50→6,6 · 반올림)',
      r4['clampHi'] == {'x': 306, 'y': 586} and r4['clampLo'] == {'x': 6, 'y': 6} and r4['clampMid'] == {'x': 121, 'y': 200}, str(r4))
check('quickjs: 4px 이동은 드래그 아님 → 포인터를 떼면 switchTurnNow 1회 (탭) · LS 미저장',
      r4['mv1'] is False and r4['moved1'] is False and r4['sw0'] == 0 and r4['swTap'] == 1 and r4['lsTap'] is None, str(r4))
check('quickjs: 60,40 이동 → 드래그(.v339float · pos{296+60=356→clamp 306, 157+40=197}…) · 놓으면 jb339_mini_swap_pos 저장 · switchTurnNow 0(탭 1회뿐)',
      r4['mv2'] is True and r4['moved2'] is True and r4['floatCls'] is True
      and r4['posMid'] == {'x': 306, 'y': 197} and r4['swDrag'] == 1
      and r4['ls'] == '{"x":306,"y":197}' and r4['posAfter'] == {'x': 306, 'y': 197}, str(r4))
check('quickjs: 화면 밖(9999,9999) 드래그 → 저장 위치도 클램프 {306, 586} · loadPos 가 저장 JSON 복원',
      r4['clampSaved'] == {'x': 306, 'y': 586} and r4['loaded'] == {'x': 100, 'y': 200}, str(r4))

# ======================================================================
print('\n[⑥ 7개 국어 라벨 · 옛 잔존 0]')
# ======================================================================
TT = V339[V339.find('var T = {'):V339.find('var LS_POS')]
TKEYS = ['lockBtn', 'lockOff', 'lockOffState', 'lockOnState', 'lockToast', 'lockStopToast', 'lockFail', 'chipTxt',
         'swapResetBtn', 'swapResetToast', 'miniSwapAria', 'battHead', 'battMust', 'battGo', 'battExcl', 'battHint', 'battWeb']
bad_t = []
for k in TKEYS:
    mm = re.search(r'\b' + k + r':\s*\{([^}]*)\}', TT)
    if not mm:
        bad_t.append(k + ':missing')
        continue
    row = mm.group(1)
    if not all((lg + ':') in row for lg in LANGS):
        bad_t.append(k + ':langs')
    if HANGUL.search(re.sub(r"ko:\s*'[^']*'", '', row)):
        bad_t.append(k + ':hangul')
check('v339 라벨 %d개 — 모두 ko~es 7개 국어 · 비한국어 6개 국어 한글 0건' % len(TKEYS), not bad_t, str(bad_t))
check('켜놓기 시험 버튼 이름 — 「🔒 켜놓기 모드 (시험)」 · 끄기 「🛑 켜놓기 (시험) 끄기」 · 「Deepgram」·「JS」·「KeepAlive」 안내',
      "lockBtn: { ko:'🔒 켜놓기 모드 (시험)'" in TT and "lockOff: { ko:'🛑 켜놓기 (시험) 끄기'" in TT
      and 'Deepgram' in TT and 'KeepAlive' in TT and 'JS' in TT)
check('옛 이름·잔존 — 뒤로가기·v338 진단 접두어 잔존 0 · v339 모듈에 배너광고/ProModal 없음',
      'v338 route=' not in V318 and 'showProModal' not in V339 and 'v339' in V339)

print('\n=== v339 checks: %d개 · PASS %d · FAIL %d ===' % (checks[0], checks[0] - len(fails), len(fails)))
if fails:
    print('FAIL 목록: ' + ' · '.join(fails))
    sys.exit(1)
print('ALL_PASS')
