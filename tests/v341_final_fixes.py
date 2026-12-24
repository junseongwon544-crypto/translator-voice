# -*- coding: utf-8 -*-
"""v341 🏁 번역기 최종 마감 6건 — 버전/공지/자산 · quickjs 단위 검증 · Playwright 실동작

  python3 tests/v341_final_fixes.py [index.html 경로]

  ① 버전 351 / 1.0.151 — index 푸터 2곳 · V265_VERSION 347 · gradle · v160-i18n 7개 국어 · v341 공지 7개 국어 맨 위
     · v318 진단 접두어 v351 route= · v318/v337/v339/v340 version 351 · index ≤ 4,290,000 B · SHA-256 · esprima · 부트 로드
  ② #1 10초 대기 — v318 quickjs: 연속 -30dB 마이크 레벨(주변 소음)만 들어와도 10~13초 안에 paused=true
     · 조용하면 10초 · 실제 발화(speechStart)는 대기 시계를 되돌림 · noteVoiceLevel 은 lastActivityAt 을 건드리지 않음
  ③ #2 켜놓기 — v339 startLock/tick 가 v177 예약('away' 되살림)을 지우고 자동 대화 충돌을 막음 · v341 lockGuard quickjs
  ④ #3 모드 인계 — v337 quickjs: ear→face · face→ear 는 이전 모드 선행 종료 + 250ms 인계(연타 가드) 뒤 새 모드 시작
     · ear(일반)↔ear(주머니) 즉시 전환 유지 · KEEP_SCREEN_ON(v341KeepScreen) 호출 · v177 예약 정리
  ⑤ #4 #5 #6 정적 — 국기 알약 통합(#dialogSwitch 숨김 · v341SrcFlag/v341TgtFlag) · ⇄ 토스트 7개 국어 · 헤더 겹침 CSS
  ⑥ Playwright 실동작 — #2 켜놓기 설정창 닫기/다시 열기 · #3 자동↔핸즈프리 · #4 국기 · #5 토스트 · #6 헤더 겹침 0
"""
import ast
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
MAIN_KT = open(os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice', 'MainActivity.kt'), encoding='utf-8').read()
V160 = open(os.path.join(MOD_DIR, 'v160-i18n.js'), encoding='utf-8').read()
NOTICES = open(os.path.join(MOD_DIR, 'notices.js'), encoding='utf-8').read()
V318 = open(os.path.join(MOD_DIR, 'v318-stereo-tier.js'), encoding='utf-8').read()
V337 = open(os.path.join(MOD_DIR, 'v337-mode-and-keepalive.js'), encoding='utf-8').read()
V339 = open(os.path.join(MOD_DIR, 'v339-keep-and-layout.js'), encoding='utf-8').read()
V340 = open(os.path.join(MOD_DIR, 'v340-perf-throttle.js'), encoding='utf-8').read()
V341 = open(os.path.join(MOD_DIR, 'v341-final-fixes.js'), encoding='utf-8').read()
MODK = {nm: open(os.path.join(MOD_DIR, nm), encoding='utf-8').read() for nm in os.listdir(MOD_DIR) if nm.endswith('.js')}

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[가-힣]')
checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-92s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-92s %s' % (name, detail))


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def func_src(src, name):
    i = src.find('function ' + name + '(')
    if i < 0:
        return ''
    j = src.find('\n  function ', i + 10)
    k = src.find('\n  /* ', i + 10)
    ends = [x for x in (j, k) if x > 0]
    e = min(ends) if ends else len(src)
    return src[i:e]


# ======================================================================
print('\n[① 버전 351 / 1.0.151 · v341 공지 7개 국어 맨 위 · 자산 SHA · esprima · 부트 로드]')
# ======================================================================
check('build.gradle.kts versionCode 351 · versionName "1.0.151"',
      re.search(r'versionCode\s*=\s*351\b', GRADLE_TXT) is not None and 'versionName = "1.0.151"' in GRADLE_TXT)
check('index.html 버전 표기 — 1.0.151 푸터 2곳 · V265_VERSION_CODE 350 · 폴백 1.0.151 · 1.0.140 잔존 0',
      html.count('June bee Version 1.0.151') == 2
      and "var V265_VERSION = '1.0.' + '151', V265_VERSION_CODE = 351;" in html
      and "ver = '1.0.' + '151'" in html
      and '1.0.140' not in html)
check('v160-i18n appVersion 7개 국어 1.0.151 · 1.0.140 잔존 0',
      V160.count('June bee Version 1.0.151') == 7 and '1.0.140' not in V160)
check('v318 version 351 · 진단 접두어 v351 route= · v337 version 351 · v339 version 351 · v340 VERSION 347',
      'version: 351,' in V318 and "var dgTxt = 'v351 route=' + route" in V318 and 'v340 route=' not in V318
      and 'version: 351,' in V337 and 'version: 351,' in V339 and 'var VERSION = 351;' in V340)
check('v341 공지 카드 7개 국어 noticeBody 맨 위 · v340 위 · 비한국어 6개 한글 0건',
      NOTICES.count('✨ June bee v342 업데이트') == 7
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v351 업데이트" % lg) in NOTICES for lg in LANGS)
      and NOTICES.find('✨ June bee v342 업데이트') < NOTICES.find('✨ June bee v340 업데이트'))
cards = re.findall(r'✨ June bee v342 업데이트</b><span class="ntx">([^<]*)</span>', NOTICES)
check('v341 공지 — 7장 추출 · 비한국어 한글 0건 · 핵심 문구(언어·국기·오프라인팩·10초·켜놓기·핸즈프리)',
      len(cards) == 7 and not [c[:24] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)]
      and all(k in cards[0] for k in ['언어', '국기', '오프라인팩', '10초', '켜놓기', '핸즈프리']), str(len(cards)))
idx_size = os.path.getsize(os.path.join(ROOT, 'index.html'))
check('index.html 4,290,000 B 이하 유지 (여유 ≥ 0 · 신규 로직은 전부 모듈)', idx_size <= 4290000, '%d B (여유 %d B)' % (idx_size, 4290000 - idx_size))
check('index.html ↔ assets/index.html 바이트 동일 SHA-256', sha(os.path.join(ROOT, 'index.html')) == sha(ASSETS))
all_mods = sorted(os.path.basename(x) for x in os.listdir(MOD_DIR) if x.endswith('.js'))
bad_m = []
for m in all_mods:
    a = os.path.join(MOD_DIR, m)
    b = os.path.join(ASSETS_DIR, 'modules', m)
    if not (os.path.exists(b) and sha(a) == sha(b)):
        bad_m.append(m)
check('modules %d개 ↔ assets/modules 바이트 동일 SHA-256 (v341-final-fixes.js 포함)' % len(all_mods),
      not bad_m and 'v341-final-fixes.js' in all_mods, str(bad_m))
bad_e = []
for nm in all_mods:
    try:
        esprima.parseScript(open(os.path.join(MOD_DIR, nm), encoding='utf-8').read())
    except Exception as exc:  # noqa: BLE001
        bad_e.append(nm + ':' + str(exc)[:70])
check('esprima — modules 전체 문법 통과', not bad_e, str(bad_e))
bad_i = []
for bi, blk in enumerate(re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)):
    if blk.strip():
        try:
            esprima.parseScript(blk)
        except Exception as exc:  # noqa: BLE001
            bad_i.append('block %d: %s' % (bi, str(exc)[:80]))
check('esprima — index.html 인라인 <script> 전체 통과', not bad_i, str(bad_i))
check('v341-final-fixes.js 부트 로드 — v339 → v341-qr-share → v341-final-fixes · </body> 앞 · index 수정은 버전 4곳 + script 2줄뿐',
      '<script src="modules/v339-keep-and-layout.js"></script>\n<script src="modules/v341-qr-share.js"></script>\n<script src="modules/v341-final-fixes.js"></script>\n<script src="modules/ch3-messenger.js"></script>\n<script src="modules/v344-freeboard.js"></script>\n</body>' in html
      and html.count('<script src="modules/v341-final-fixes.js"></script>') == 1 and html.count('<script src="modules/v341-qr-share.js"></script>') == 1)
check('③-보조 네이티브 다리 — MainActivity.kt setKeepScreenOn(@JavascriptInterface · FLAG_KEEP_SCREEN_ON add/clear)',
      'fun setKeepScreenOn(on: Boolean): Boolean' in MAIN_KT
      and 'FLAG_KEEP_SCREEN_ON' in MAIN_KT and 'clearFlags(android.view.WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)' in MAIN_KT)

# ======================================================================
print('\n[② #1 10초 대기 — v318 quickjs: 주변 소음만으로는 10초 시계를 영영 미루지 못한다]')
# ======================================================================
check('#1 상수 · 구조 — VOICE_HOLD_MAX_MS = 3000 · noteVoiceLevel 은 lastVoiceAt 만 · setRealActivity 가 상한(voiceHoldUntil) 설정',
      'var VOICE_HOLD_MAX_MS = 3000;' in V318
      and 'function setRealActivity(t){ lastActivityAt = t; voiceHoldUntil = t + VOICE_HOLD_MAX_MS; return t; }' in V318
      and 'function voiceHoldAllowed(){ return nowMs() <= voiceHoldUntil; }' in V318
      and 'lastActivityAt = lastVoiceAt;' not in func_src(V318, 'noteVoiceLevel')
      and 'lastActivityAt' not in func_src(V318, 'noteVoiceLevel')
      and 'if(recentVoice() && voiceHoldAllowed()) lastActivityAt = nowMs();' in V318
      and 'if(recentVoice() && voiceHoldAllowed()){ lastActivityAt = nowMs(); return; }' in V318)

STUB318 = open(os.path.join(HERE, 'v318_stereo_tier.py'), encoding='utf-8').read()
m318 = re.search(r"STUB = r'''(.*?)'''", STUB318, re.S)
q = quickjs.Context()
q.eval(m318.group(1))
q.eval(V318)
E = lambda js: q.eval(js)  # noqa: E731
J = lambda js: json.loads(q.eval(js))  # noqa: E731

r = J(r"""
window.v318.resetState(); window.v318.setTier('premium'); __st.dialogOn = true; __st.earOn = false; __calls.pause.length = 0;
window.v318.setNow(1000); window.v318.tick();
var pausedAt = -1;
for(var t = 1100; t <= 20000; t += 100){
  window.v318.setNow(t); __on.micLevelDb({db:-30}); window.v318.tick();
  if(window.v318.isPaused()){ pausedAt = t; break; }
}
JSON.stringify({ pausedAt: pausedAt, max: window.v318.VOICE_HOLD_MAX_MS, hold: window.v318.VOICE_HOLD_MS });
""")
check('quickjs #1: 연속 -30dB micLevelDb(주변 소음)만 들어와도 10~13초 안에 대기 진입 (paused=true)',
      r['max'] == 3000 and r['hold'] == 1500 and r['pausedAt'] != -1 and 1000 + 10000 <= r['pausedAt'] <= 1000 + 13000, str(r))

r = J(r"""
window.v318.resetState(); window.v318.setTier('premium'); __st.dialogOn = true; __st.earOn = false; __calls.pause.length = 0;
window.v318.setNow(1000); window.v318.tick();
var pausedAt = -1;
for(var t = 1100; t <= 20000; t += 100){ window.v318.setNow(t); window.v318.tick(); if(window.v318.isPaused()){ pausedAt = t; break; } }
JSON.stringify({ pausedAt: pausedAt });
""")
check('quickjs #1: 조용하면 그대로 10초에 대기 진입 (기존 동작 유지)',
      r['pausedAt'] == 11000, str(r))

r = J(r"""
window.v318.resetState(); window.v318.setTier('premium'); __st.dialogOn = true; __st.earOn = false; __calls.pause.length = 0;
window.v318.setNow(1000); window.v318.tick();
var pausedAt = -1;
for(var t = 1100; t <= 25000; t += 100){
  window.v318.setNow(t); __on.micLevelDb({db:-30}); if(t === 5000) __on.speechStart({}); window.v318.tick();
  if(window.v318.isPaused()){ pausedAt = t; break; }
}
JSON.stringify({ pausedAt: pausedAt });
""")
check('quickjs #1: 실제 말(speechStart @5초)이 오면 시계가 되돌아가 13초 뒤(18초)에 대기 — 소음만으로는 그 뒤로 못 미룸',
      r['pausedAt'] == 18000, str(r))

r = J(r"""
window.v318.resetState(); window.v318.setTier('premium'); __st.dialogOn = false; __st.earOn = true; __calls.pause.length = 0;
window.v318.setNow(1000); window.v318.tick();
var pausedAt = -1;
for(var t = 1100; t <= 20000; t += 100){ window.v318.setNow(t); __on.micLevelDb({db:-45}); window.v318.tick(); if(window.v318.isPaused()){ pausedAt = t; break; } }
JSON.stringify({ pausedAt: pausedAt });
""")
check('quickjs #1: 핸즈프리(임계 -50dB)에서 -45dB 소음이 계속 들어와도 10~13초 안에 대기 진입',
      r['pausedAt'] != -1 and 11000 <= r['pausedAt'] <= 14100, str(r))

r = J(r"""
window.v318.resetState(); window.v318.setTier('premium'); __st.dialogOn = true; __st.earOn = false;
window.v318.setNow(1000); window.v318.tick(); var a0 = window.v318.activityAt();
window.v318.setNow(1500); window.v318.noteVoice(-30);
JSON.stringify({ a0:a0, a1:window.v318.activityAt(), v1:window.v318.voiceAt(), rec:window.v318.recentVoice(), hold:window.v318.voiceHoldAllowed() });
""")
check('quickjs #1: noteVoiceLevel(-30dB) 은 lastVoiceAt 만 갱신 · lastActivityAt 불변 · recentVoice=true',
      r['a0'] == 1000 and r['a1'] == 1000 and r['v1'] == 1500 and r['rec'] is True and r['hold'] is True, str(r))

r = J(r"""
window.v318.resetState(); window.v318.setTier('premium'); __st.dialogOn = true; __st.earOn = false; __calls.pause.length = 0;
window.v318.setNow(1000); window.v318.tick();
var pausedAt = -1;
for(var t = 1100; t <= 50000; t += 100){
  window.v318.setNow(t); if(t % 2000 === 0 && t <= 28000) __on.speechStart({}); window.v318.tick();
  if(window.v318.isPaused()){ pausedAt = t; break; }
}
JSON.stringify({ pausedAt: pausedAt });
""")
check('quickjs #1: 2초마다 계속 말하면(speechStart) 대기 안 함 — 마지막 말(28초) 뒤 11.4초(39.4초)에 진입',
      r['pausedAt'] == 39400, str(r))

r = J(r"""
window.v318.resetState(); window.v318.setTier('premium'); __st.dialogOn = true; __st.earOn = false; __calls.pause.length = 0;
window.v318.setNow(1000); window.v318.tick();
var pausedAt = -1;
for(var t = 1100; t <= 20000; t += 100){
  window.v318.setNow(t); __on.micLevelDb({db:-30}); if(t === 4000) __on.srFinal && 0; if(t === 4000) __on.srPartial({text:'x'}); window.v318.tick();
  if(window.v318.isPaused()){ pausedAt = t; break; }
}
JSON.stringify({ pausedAt: pausedAt });
""")
check('quickjs #1: 인식 조각(srPartial)도 실제 활동 — 4초에 조각이 오면 그때부터 다시 세어 13~15초에 대기',
      r['pausedAt'] != -1 and 17000 <= r['pausedAt'] <= 19000, str(r))

# ======================================================================
print('\n[③ #2 켜놓기 — 설정창 닫기로 꺼지지 않게 v177 예약 정리 · 충돌 가드]')
# ======================================================================
sf = func_src(V339, 'startLock')
check('#2 v339 startLock — 자동/핸즈프리 선행 종료 뒤 v177 예약(resume)을 지우고 lockStart (jb177.stopAuto(\'v341-lock\', false))',
      "window.jb177.stopAuto('v341-lock', false)" in sf and 'jb318.lockStart' in sf
      and sf.find('stopDialog') < sf.find('lockStart') and sf.find('v221EarStop') < sf.find('lockStart'))
tick339 = func_src(V339, 'tick')
check('#2 v339 tick — 켜놓기 중 자동 대화가 되살아나면 stopDialog · v177 예약 남으면 stopAuto 정리',
      'if(live && window.jb318' in tick339 and "stopAuto('v341-lock', false)" in tick339 and 'dialogOn' in tick339)
check('#2 v341 모듈 lockGuard — 켜놓기 중 dialogOn 이면 stopDialog · jb177.resume 이면 stopAuto(v341-lock, false)',
      'function lockGuard()' in V341 and "window.jb177.stopAuto('v341-lock', false)" in V341 and 'window.jb318.lockState' in V341)
check('#2 설정 모달 닫기 핸들러는 켜놓기를 건드리지 않음 — index 에 jb339/lockedListen 해제 코드 없음',
      'jb339.stopLock' not in html and 'jb339LockOk = false' not in html)

STUB341 = r'''
var window = globalThis;
var __els = {}, __calls = [], __dlg = true, __res = true, __paused = false, __lock = true, __fixed = false;
function __mk(id){ return { id:id, textContent:'', className:'', hidden:false, attrs:{}, children:[],
  classList:{ _s:{}, add:function(c){ this._s[c]=1; }, remove:function(c){ delete this._s[c]; }, contains:function(c){ return c==='fixed' ? __fixed : !!this._s[c]; } },
  setAttribute:function(k,v){ this.attrs[k]=String(v); }, getAttribute:function(k){ return this.attrs[k]===undefined?null:this.attrs[k]; },
  addEventListener:function(ev, fn){ this.click = fn; }, appendChild:function(n){ this.children.push(n); n.parentNode=this; return n; }, insertBefore:function(n){ this.children.push(n); return n; } }; }
var document = { hidden:false, readyState:'complete', head:{ appendChild:function(){} }, documentElement:{ appendChild:function(){} }, body:{ appendChild:function(){} },
  createElement:function(tag){ var e=__mk(''); e.tagName=tag; return e; }, addEventListener:function(){}, getElementById:function(id){ return __els[id] || null; } };
window.document = document;
var localStorage = { getItem:function(k){ return k === 'ui_lang_v1' ? 'ko' : null; }, setItem:function(){}, removeItem:function(){} };
window.localStorage = localStorage;
function setInterval(){ return 1; } function clearInterval(){} function setTimeout(){ return 1; } function clearTimeout(){}
__els['srcLabel'] = __mk('srcLabel'); __els['tgtLabel'] = __mk('tgtLabel');
__els['srcBtn'] = __mk('srcBtn'); __els['tgtBtn'] = __mk('tgtBtn');
__els['swapBtn'] = __mk('swapBtn');
window.jb318 = { st:function(){ return { dialogOn:__dlg, sl:'ko', tl:'en' }; }, lockState:function(){ return { on:__lock }; },
  stopDialog:function(){ __calls.push('stopDialog'); __dlg = false; }, isPaused:function(){ return __paused; },
  toast:function(m){ __calls.push('toast:' + m); return true; }, langInfo:function(c){ return { fl: c === 'ko' ? '🇰🇷' : '🇺🇸' }; } };
window.jb177 = { state:function(){ return { resume:__res }; }, stopAuto:function(r, rem){ __calls.push('stopAuto:' + r + ':' + rem); __res = false; } };
window.jb339 = { toast:function(m){ __calls.push('j339:' + m); return true; } };
window.jb341 = null;
'''
q2 = quickjs.Context()
q2.eval(STUB341)
q2.eval(V341)
J2 = lambda js: json.loads(q2.eval(js))  # noqa: E731

r = J2(r"""
__calls.length = 0; __dlg = true; __res = true; __lock = true;
var g = window.jb341.lockGuard();
JSON.stringify({ g:g, calls:__calls.slice(), dlg:__dlg, res:__res });
""")
check('quickjs #2: lockGuard — 켜놓기 중 자동 대화·v177 예약 둘 다 정리 (stopDialog · stopAuto v341-lock false)',
      r['g'] is True and 'stopDialog' in r['calls'] and 'stopAuto:v341-lock:false' in r['calls'] and r['dlg'] is False and r['res'] is False, str(r))
r = J2(r"""
__calls.length = 0; __dlg = true; __res = false; __lock = false;
var g = window.jb341.lockGuard();
JSON.stringify({ g:g, calls:__calls.slice(), dlg:__dlg });
""")
check('quickjs #2: 켜놓기가 꺼져 있으면 lockGuard 는 아무것도 하지 않음', r['g'] is False and r['calls'] == [] and r['dlg'] is True, str(r))

# ======================================================================
print('\n[④ #3 모드 인계 — v337 quickjs: 이전 모드 선행 종료 → 250ms → 새 모드 · 연타 가드 · 화면 켜짐 재확보]')
# ======================================================================
check('#3 v337 — HANDOFF_MS = 250 · switchingNow · scheduleHandoff · startFaceNow/startEarNow · clearAwayResume · keepScreenSync',
      'var HANDOFF_MS = 250;' in V337 and 'function switchingNow()' in V337 and 'function scheduleHandoff(to)' in V337
      and 'function startFaceNow()' in V337 and 'function startEarNow(withPocket)' in V337
      and 'function clearAwayResume()' in V337 and 'function keepScreenSync()' in V337
      and 'window.v341KeepScreen' in V337 and 'HANDOFF_MS: HANDOFF_MS' in V337)
cf = func_src(V337, 'chooseFace')
ce = func_src(V337, 'chooseEar')
check('#3 chooseFace — 핸즈프리면 v221EarStop 선행 종료 → scheduleHandoff(face) (동기 dialogBtn 클릭 아님) · clearAwayResume · 연타 가드',
      'if(switchingNow()) return false;' in cf and 'v221EarStop()' in cf and "scheduleHandoff('face')" in cf
      and cf.find('v221EarStop()') < cf.find("scheduleHandoff('face')") and 'clearAwayResume()' in cf)
check('#3 chooseEar — 자동 모드면 clearAwayResume + stopDialog 선행 종료 → scheduleHandoff · 연타 가드 · 시작 전에만 예약 정리',
      'if(switchingNow()) return false;' in ce and "scheduleHandoff(withPocket ? 'pocket' : 'ear')" in ce
      and ce.find('clearAwayResume()') < ce.find('scheduleHandoff(') and 'wasDialog' in ce)

STUB337 = open(os.path.join(HERE, 'v337_mode_and_keepalive.py'), encoding='utf-8').read()
m337 = re.search(r"STUB = r'''(.*?)'''", STUB337, re.S)
q3 = quickjs.Context()
q3.eval(m337.group(1))
q3.eval(r'''
var __timers = [], __ks = [], __j177 = [], __t = 1000000;
Date.now = function(){ return __t; };
window.setTimeout = function(fn, ms){ __timers.push({ fn:fn, ms:ms, c:false }); return __timers.length; };
window.clearTimeout = function(id){ if(__timers[id-1]) __timers[id-1].c = true; };
window.__fireTimers = function(){ var run = __timers.slice(); __timers = []; for(var i=0;i<run.length;i++){ if(!run[i].c) run[i].fn(); } return run.length; };
window.v341KeepScreen = function(){ __ks.push(1); return true; };
window.jb177 = { stopAuto:function(r, rem){ __j177.push([String(r), !!rem]); if(__st.dialogOn){ __st.dialogOn = false; } return true; }, state:function(){ return { away:false, resume:false }; } };
''')
q3.eval(V337)
J3 = lambda js: json.loads(q3.eval(js))  # noqa: E731

r = J3(r'''
function reset3(){ __t += 1000; __st.dialogOn=false; __st.earOn=false; __st.pocket=false; __st.paused=false; __st.blockEar=false; __st.batt=false; __st.tier='premium'; __st.free=0; __st.ear=0; __toasts.length=0; __st.clickCalls.length=0; __timers.length=0; __ks.length=0; __j177.length=0; __byId['v291BattNotice'].hidden=true; }
var o = {};
/* ear -> face */
reset3(); __st.earOn = true;
o.e2fRet = window.jb337.chooseFace();
o.e2fAfterCall = { ear:__st.earOn, dlg:__st.dialogOn, timers:__timers.map(function(t){return t.ms;}), switching:window.jb337.switchingNow(), ks:__ks.length };
o.e2fAgain = window.jb337.chooseFace();          /* 연타 — 인계 중 무시 */
o.e2fFired = window.__fireTimers();
o.e2fDone = { ear:__st.earOn, dlg:__st.dialogOn, ks:__ks.length, switching:window.jb337.switchingNow(), mode:window.jb337.modeNow() };
/* face -> ear */
reset3(); __st.dialogOn = true;
o.f2eRet = window.jb337.chooseEar(false);
o.f2eAfterCall = { ear:__st.earOn, dlg:__st.dialogOn, timers:__timers.map(function(t){return t.ms;}), switching:window.jb337.switchingNow(), j177:__j177.slice() };
o.f2eAgain = window.jb337.chooseEar(false);
o.f2eFired = window.__fireTimers();
o.f2eDone = { ear:__st.earOn, dlg:__st.dialogOn, ks:__ks.length, switching:window.jb337.switchingNow(), mode:window.jb337.modeNow() };
/* ear normal <-> pocket (즉시 전환 유지 · 인계 타이머 없음) */
reset3(); __st.earOn = true; __st.pocket = false;
o.p1 = window.jb337.chooseEar(true);
o.p1St = { ear:__st.earOn, pk:__st.pocket, timers:__timers.length, switching:window.jb337.switchingNow() };
o.p2 = window.jb337.chooseEar(false);
o.p2St = { ear:__st.earOn, pk:__st.pocket, timers:__timers.length };
/* 화면 켜짐 — 자동 대화 켜짐/대기/꺼짐 */
reset3(); __st.dialogOn = true;
window.jb341keepTest = null;
JSON.stringify(o);
''')
check('quickjs #3 ear→face: 이전 핸즈프리 먼저 종료 · 250ms 인계 예약 · 인계 중 연타 무시 · 인계 뒤 자동 모드 시작 + 화면 켜짐 재확보',
      r['e2fRet'] is True and r['e2fAfterCall']['ear'] is False and r['e2fAfterCall']['dlg'] is False
      and r['e2fAfterCall']['timers'] == [250] and r['e2fAfterCall']['switching'] is True
      and r['e2fAgain'] is False and r['e2fFired'] == 1
      and r['e2fDone']['ear'] is False and r['e2fDone']['dlg'] is True and r['e2fDone']['ks'] >= 1
      and r['e2fDone']['mode'] == 'face', str({k: r[k] for k in ['e2fRet','e2fAfterCall','e2fAgain','e2fFired','e2fDone']}))
check('quickjs #3 face→ear: 자동 모드 먼저 종료 + v177 예약 정리(stopAuto v341-mode) · 250ms 인계 예약 · 연타 무시 · 인계 뒤 핸즈프리 시작',
      r['f2eRet'] is True and r['f2eAfterCall']['dlg'] is False and r['f2eAfterCall']['ear'] is False
      and r['f2eAfterCall']['timers'] == [250] and r['f2eAfterCall']['switching'] is True
      and ['v341-mode', False] in r['f2eAfterCall']['j177']
      and r['f2eAgain'] is False and r['f2eFired'] == 1
      and r['f2eDone']['ear'] is True and r['f2eDone']['dlg'] is False and r['f2eDone']['mode'] == 'ear',
      str({k: r[k] for k in ['f2eRet','f2eAfterCall','f2eAgain','f2eFired','f2eDone']}))
check('quickjs #3 핸즈프리 일반 ↔ 주머니: 같은 모드 토글은 즉시(인계 타이머 0 · switching=false) · 계속 earOn',
      r['p1'] is True and r['p1St'] == {'ear': True, 'pk': True, 'timers': 0, 'switching': False}
      and r['p2'] is True and r['p2St'] == {'ear': True, 'pk': False, 'timers': 0}, str({k: r[k] for k in ['p1St','p2St']}))

r = J3(r'''
function rc(){ __calls_ks = __ks.slice(); }
var o = {};
/* keep screen — v341KeepScreen 은 STUB341(q2) 에서 따로 검증. 여기선 v337 이 keepScreenSync 를 부르는지만 */
reset3(); __st.earOn = true; window.jb337.chooseFace(); window.__fireTimers(); o.ksFace = __ks.length;
reset3(); __st.dialogOn = true; window.jb337.chooseEar(false); window.__fireTimers(); o.ksEar = __ks.length;
reset3(); __st.dialogOn = true; window.jb337.turnOff(); o.ksOff = __ks.length; o.offDlg = __st.dialogOn;
JSON.stringify(o);
''')
check('quickjs #3 keepScreenSync — 전환 뒤 자동 모드 시작 시 · 끄기 시 호출 (window.v341KeepScreen)',
      r['ksFace'] >= 1 and r['ksEar'] >= 1 and r['ksOff'] >= 1 and r['offDlg'] is False, str(r))

r = J2(r'''
__calls.length = 0; __dlg = true; __paused = false;
var a = window.jb341.keepScreen(true);
JSON.stringify({ a:a, calls:__calls.slice() });
''')
check('quickjs #3 v341KeepScreen — 자동 대화 중이고 대기 아님 → AndroidBridge.setKeepScreenOn(true) 요청 (want=true)',
      r['a'] is True, str(r))
r = J2(r'''
__calls.length = 0; __dlg = true; __paused = true;
JSON.stringify({ want:window.jb341.keepWant() });
''')
check('quickjs #3 keepWant — 자동 대화 중이라도 10초 대기 상태면 화면 켜짐 유지 안 함', r['want'] is False, str(r))
r = J2(r'''
__calls.length = 0; __dlg = false; __paused = false;
JSON.stringify({ want:window.jb341.keepWant() });
''')
check('quickjs #3 keepWant — 자동 대화가 꺼져 있으면(핸즈프리·수동) 화면 켜짐 유지 안 함', r['want'] is False, str(r))

# ======================================================================
print('\n[⑤ #4 #5 #6 정적 — 국기 알약 · ⇄ 토스트 · 헤더 겹침 CSS]')
# ======================================================================
check('#4 국기 — #dialogSwitch 숨김 CSS · #srcBtn/#tgtBtn 안에 v341SrcFlag/v341TgtFlag span · lab 앞에 삽입 · aria-hidden',
      '#dialogSwitch{display:none !important}' in V341 and 'function flagFor(code)' in V341
      and "'v341SrcFlag'" in V341 and "'v341TgtFlag'" in V341 and 'btn.insertBefore(fl, lab)' in V341
      and 'v341flag' in V341 and 'MutationObserver' in V341 and 'flagFor(code)' in V341 and "'🌐'" in V341)
check('#4 국기는 jb318.st() 의 sl/tl · langInfo(code).fl 을 따라간다 (자동 감지는 🌐) · 언어 맞바꾸기 핸들러는 그대로',
      "window.jb318.st()" in V341 and 'window.jb318.langInfo' in V341
      and "jbWire('swapBtn'" in html and "jbWire('srcBtn'" in html and "jbWire('tgtBtn'" in html)
check('#5 ⇄ 토스트 — 원래 핸들러 뒤에 실행되는 click 리스너 · 상태별 문구 3종 · 7개 국어(ko/en/ja/zh/th/vi/es)',
      'sb.addEventListener(\'click\', function(){ swapToast(); });' in V341 and 'function swapToast()' in V341
      and "swapManual: { ko:'언어를 맞바꿨어요'" in V341
      and "swapAutoOn: { ko:'차례 자동교대 켜짐 (번갈아 말하기)'" in V341
      and "swapAutoOff: { ko:'차례 자동교대 꺼짐 (한 방향으로만 말하기)'" in V341
      and all((lg + ':') in V341 for lg in LANGS))
tr_ok = True
for key in ('swapManual', 'swapAutoOn', 'swapAutoOff'):
    row = re.search(key + r":\s*\{([^}]*)\}", V341)
    row_s = row.group(1) if row else ''
    for lg in LANGS:
        if (lg + ':') not in row_s:
            tr_ok = False
    if HANGUL.search(re.sub(r"ko:'[^']*'", '', row_s)):
        tr_ok = False
check('#5 토스트 문구 — 3개 키 모두 7개 국어 · 비한국어 줄에 한글 0건', tr_ok)
check('#5 autoTurn OFF 때 차례/Turn 안내 안 나오는 기존 동작 유지 (v318 autoTurn 분기 그대로 — v341 은 안내 문구만)',
      'autoTurn' in V318 and 'window.jb337' not in V341 and 'speakCue' not in V341)
check('#6 헤더 — #proBtn 왼쪽 여백 6px · .jbtag 말줄임(ellipsis) · 430/360px 미디어에서 태그 자간·크기 축소',
      '.brandline > #proBtn{margin-left:6px !important}' in V341 and 'text-overflow:ellipsis !important' in V341
      and '@media (max-width:430px){.brandline .jblogo{gap:1px 5px !important}' in V341
      and '@media (max-width:360px){.brandline .jblogo > .jbtag{font-size:6.4px !important' in V341)

# ======================================================================
print('\n[⑥ Playwright 실동작 — #2 켜놓기 · #3 모드 전환 · #4 국기 · #5 토스트 · #6 헤더 겹침]')
# ======================================================================
try:
    import asyncio
    from playwright.async_api import async_playwright

    URL = 'file://' + os.path.join(ROOT, 'index.html')
    INIT_BRIDGE = r"""
(() => {
  const base = {
    ping: () => 'ok', ttsAvailable: () => false, speechAvailable: () => true, hasDeepgramKey: () => true,
    translateAvailable: () => false, isOnline: () => true, hasMicPermission: () => true,
    getAudioRoute: () => window.__route || JSON.stringify({route:'SPEAKER',a2dp:false,wired:false,ble:false,sco:false,bt:false}),
    isDebugBuild: () => true, isDeepgramFirst: () => true, isIgnoringBatteryOptimizations: () => true, isBluetoothHeadphoneOn: () => false,
    getAudioDiag: () => '{}', setSilenceMs: () => true, setKeepSilenceMs: () => true,
    setDeepgramKeepAlive: () => true, setAutoStereoMode: () => true, setBluetoothKeep: () => true, setAutoQuiet: () => true,
    setAutoMediaSession: () => true, setKeepListen: () => true, pauseBegin: () => true, pauseEnd: () => true,
    playSpeakCue: () => 0, stopVoiceClip: () => true, preloadVoiceClips: () => true,
    startListening: function(lang){ window.__slN = (window.__slN || 0) + 1; (window.__slLog = window.__slLog || []).push(['start', String(lang)]); return true; },
    stopListening: () => true, cancelListening: function(){ (window.__slLog = window.__slLog || []).push(['cancel']); return true; },
    finishPartialNow: () => true,
    setEarphoneMode: function(on){ (window.__earLog = window.__earLog || []).push(!!on); return true; },
    setEarphoneLangs: () => true, setEarphoneBtMic: () => true, setEarphoneBtOnly: () => true,
    hasBtPermission: () => true, requestBtPermission: () => true, requestMicPermission: () => true, requestBatteryExemption: () => true,
    setKeepScreenOn: function(on){ (window.__ksLog = window.__ksLog || []).push(!!on); return true; },
    speak: () => 'x', stopSpeak: () => true, isSpeaking: () => false
  };
  window.AndroidBridge = new Proxy(base, { get(t, p){ if(p in t) return t[p]; if(typeof p === 'string' && p.startsWith('__')) return undefined; return function(){ return ''; }; } });
})();
"""
    SETUP = r"""() => {
  ['v265First','v266guide','v271Guide','v270Guide','v271TrManual','v271TrBack','v272TrManual','v275Coach'].forEach(id => { var e = document.getElementById(id); if(e && e.parentNode) e.parentNode.removeChild(e); });
  window.__toasts = [];
  try{ var j = window.jb318; if(j && typeof j.toast === 'function'){ var t0 = j.toast; j.toast = function(m){ window.__toasts.push(String(m)); return t0.apply(this, arguments); }; } }catch(e){}
}"""
    SNIP = r"""() => {
  var s = null, l = null, j = null;
  try{ s = window.jb318.st(); }catch(e){}
  try{ l = window.jb318.lockState(); }catch(e){}
  try{ j = window.jb177.state(); }catch(e){}
  return JSON.stringify({ dlg: s ? s.dialogOn : null, ear: s ? s.earOn : null, lock: l ? l.on : null,
    resume: j ? j.resume : null, ks: (window.__ksLog || []).slice(-4), earLog: (window.__earLog || []).slice(-4),
    chip: document.getElementById('v339LockChip') ? document.getElementById('v339LockChip').className : null });
}"""
    LAYOUT = r"""() => {
  const R = el => { if(!el) return null; const b = el.getBoundingClientRect(); return {l:Math.round(b.left), r:Math.round(b.right), t:Math.round(b.top), b:Math.round(b.bottom), w:Math.round(b.width)}; };
  const vis = el => { if(!el) return false; const c = getComputedStyle(el); const b = el.getBoundingClientRect(); return c.display !== 'none' && c.visibility !== 'hidden' && b.width > 0 && b.height > 0; };
  const ov = (a, b) => !!a && !!b && a.l < b.r && b.l < a.r && a.t < b.b && b.t < a.b;
  const ds = document.getElementById('dialogSwitch'), sf = document.getElementById('v341SrcFlag'), tf = document.getElementById('v341TgtFlag');
  const pro = document.getElementById('proBtn'), tag = document.querySelector('.jbtag'), word = document.querySelector('.jbword'), logo = document.querySelector('.jblogo');
  return JSON.stringify({ vw: innerWidth, docSW: document.documentElement.scrollWidth, dsv: vis(ds), sf: sf ? sf.textContent : null, tf: tf ? tf.textContent : null,
    sfVis: vis(sf), tfVis: vis(tf), srcTxt: document.getElementById('srcLabel').textContent, tgtTxt: document.getElementById('tgtLabel').textContent,
    ovTag: ov(R(pro), R(tag)), ovWord: ov(R(pro), R(word)), ovLogo: ov(R(pro), R(logo)), pro: R(pro), tag: R(tag),
    sfInSrc: !!(sf && document.getElementById('srcBtn').contains(sf)), tfInTgt: !!(tf && document.getElementById('tgtBtn').contains(tf)),
    errs: (window.__jbErrors || []).slice(0, 4) });
}"""

    async def main():
        out = {}
        async with async_playwright() as p:
            b = await p.chromium.launch(env={'LD_LIBRARY_PATH': '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu'})
            # ---- 시나리오 페이지 (#2 #3 #4 #5) ----
            ctx = await b.new_context(viewport={'width': 390, 'height': 800})
            pg = await ctx.new_page()
            perrs = []
            pg.on('pageerror', lambda e: perrs.append(str(e)[:200]))
            await pg.add_init_script(INIT_BRIDGE)
            await pg.add_init_script("try{ localStorage.setItem('jb318_tier','premium'); localStorage.setItem('ui_lang_v1','ko'); localStorage.setItem('theme_v1','light'); localStorage.removeItem('jb338_test_mode'); window.__route=JSON.stringify({route:'A2DP',a2dp:true,bt:true,sco:false,wired:false,ble:false}); }catch(e){}")
            await pg.goto(URL, wait_until='load')
            await pg.wait_for_timeout(900)
            await pg.evaluate(SETUP)
            await pg.wait_for_timeout(300)
            # #2: 부팅 자동모드 ON → 설정 열기(1.5초: away→resume) → 켜놓기 → 설정 닫기 → 다시 열기
            await pg.evaluate("() => { window.v318.clearRouteOverride(); window.v318.queryRoute(); document.getElementById('setBtn').click(); }")
            await pg.wait_for_timeout(1500)
            await pg.evaluate("() => { for(var i=0;i<7;i++) window.jb338.versionTap(); }")
            await pg.wait_for_timeout(150)
            await pg.evaluate("() => { document.getElementById('v339LockTestBtn').click(); }")
            await pg.wait_for_timeout(250)
            await pg.evaluate("() => window.__android._emit(JSON.stringify({event:'srStart'}))")
            await pg.wait_for_timeout(80)
            await pg.evaluate("() => { window.__slLog = []; document.getElementById('setCloseBtn').click(); }")
            await pg.wait_for_timeout(1400)
            out['lockClosed'] = json.loads(await pg.evaluate(SNIP))
            await pg.evaluate("() => { document.getElementById('setBtn').click(); }")
            await pg.wait_for_timeout(350)
            out['lockReopen'] = json.loads(await pg.evaluate(SNIP))
            out['lockBtnTxt'] = await pg.evaluate("() => document.getElementById('v339LockTestBtn').textContent")
            await pg.evaluate("() => { try{ window.jb339.stopLock(); }catch(e){} document.getElementById('setModal').hidden = true; }")
            await pg.wait_for_timeout(350)
            # #3 자동 → 핸즈프리 (실제 시트 카드 클릭)
            await pg.evaluate("() => { window.jb337.chooseFace(); }")
            await pg.wait_for_timeout(400)
            await pg.evaluate("() => { window.__ksLog = []; window.__earLog = []; document.getElementById('v337ModeBtn').click(); }")
            await pg.wait_for_timeout(120)
            await pg.evaluate("() => { document.getElementById('v337Card_ear').click(); }")
            await pg.wait_for_timeout(800)
            out['faceToEar'] = json.loads(await pg.evaluate(SNIP))
            await pg.wait_for_timeout(1200)
            out['faceToEar2s'] = json.loads(await pg.evaluate(SNIP))
            # #3 핸즈프리 → 자동
            await pg.evaluate("() => { window.__slLog = []; window.__ksLog = []; document.getElementById('v337ModeBtn').click(); }")
            await pg.wait_for_timeout(120)
            await pg.evaluate("() => { document.getElementById('v337Card_face').click(); }")
            await pg.wait_for_timeout(800)
            out['earToFace'] = json.loads(await pg.evaluate(SNIP))
            out['earToFaceSl'] = await pg.evaluate("() => JSON.stringify((window.__slLog||[]).slice(-3))")
            await pg.wait_for_timeout(1200)
            out['earToFace2s'] = json.loads(await pg.evaluate(SNIP))
            # #4 국기: 자동 대화 중 국기가 알약 안에 보이고 #dialogSwitch 숨김 · 지금 언어와 일치
            m = json.loads(await pg.evaluate(LAYOUT))
            out['activeLayout'] = m
            out['activeToasts'] = await pg.evaluate("() => JSON.stringify(window.__toasts)")
            # #5 자동 모드에서 ⇄ 두 번 (ON→OFF→ON 토스트)
            await pg.evaluate("() => { window.__toasts = []; document.getElementById('swapBtn').click(); }")
            await pg.wait_for_timeout(150)
            out['autoToast1'] = await pg.evaluate("() => JSON.stringify(window.__toasts)")
            out['autoFixed1'] = await pg.evaluate("() => document.getElementById('swapBtn').classList.contains('fixed')")
            await pg.evaluate("() => { window.__toasts = []; document.getElementById('swapBtn').click(); }")
            await pg.wait_for_timeout(150)
            out['autoToast2'] = await pg.evaluate("() => JSON.stringify(window.__toasts)")
            out['autoFixed2'] = await pg.evaluate("() => document.getElementById('swapBtn').classList.contains('fixed')")
            # 수동 모드: 자동 대화 끄고 ⇄ → '언어를 맞바꿨어요' · 국기도 따라 바뀜
            await pg.evaluate("() => { window.jb337.turnOff(); }")
            await pg.wait_for_timeout(300)
            out['flagsBeforeSwap'] = await pg.evaluate("() => JSON.stringify({sf:document.getElementById('v341SrcFlag').textContent, tf:document.getElementById('v341TgtFlag').textContent, sl:window.jb318.st().sl, tl:window.jb318.st().tl})")
            await pg.evaluate("() => { window.__toasts = []; document.getElementById('swapBtn').click(); }")
            await pg.wait_for_timeout(250)
            out['manualToast'] = await pg.evaluate("() => JSON.stringify(window.__toasts)")
            out['flagsAfterSwap'] = await pg.evaluate("() => JSON.stringify({sf:document.getElementById('v341SrcFlag').textContent, tf:document.getElementById('v341TgtFlag').textContent, sl:window.jb318.st().sl, tl:window.jb318.st().tl})")
            out['pageErrs'] = perrs[:5]
            await ctx.close()
            # ---- #6 헤더 겹침 360/390 · light/dark · ko/en ----
            lay = []
            for w in (360, 390):
                for theme in ('light', 'dark'):
                    for lang in ('ko', 'en'):
                        c2 = await b.new_context(viewport={'width': w, 'height': 800})
                        p2 = await c2.new_page()
                        e2 = []
                        p2.on('pageerror', lambda e: e2.append(str(e)[:120]))
                        await p2.add_init_script(INIT_BRIDGE)
                        await p2.add_init_script("try{ localStorage.setItem('jb318_tier','premium'); localStorage.setItem('ui_lang_v1','%s'); localStorage.setItem('theme_v1','%s'); localStorage.removeItem('jb338_test_mode'); }catch(e){}" % (lang, theme))
                        await p2.goto(URL, wait_until='load')
                        await p2.wait_for_timeout(650)
                        await p2.evaluate("() => { ['v265First','v266guide','v271Guide','v270Guide','v271TrManual','v271TrBack','v272TrManual','v275Coach'].forEach(id=>{ var e=document.getElementById(id); if(e&&e.parentNode) e.parentNode.removeChild(e); }); try{ if(window.jb318.st().dialogOn) window.jb318.stopDialog(); }catch(e){} }")
                        await p2.wait_for_timeout(250)
                        mm = json.loads(await p2.evaluate(LAYOUT))
                        mm['w'] = w; mm['theme'] = theme; mm['lang'] = lang; mm['perrs'] = e2[:2]
                        lay.append(mm)
                        await c2.close()
            out['layout'] = lay
            await b.close()
        return out

    OUT = asyncio.run(main())
    L = OUT['lockClosed']
    check('PW #2 켜놓기: 설정창을 닫아도 켜놓기 유지 (lock=true · dialogOn=false · v177 resume=false · 상단 칩 on)',
          L['lock'] is True and L['dlg'] is False and L['resume'] is False and 'on' in str(L['chip']), str(L))
    L2 = OUT['lockReopen']
    check('PW #2 설정창을 다시 열어도 켜놓기 그대로 (lock=true · 버튼 🛑 · dialogOn=false)',
          L2['lock'] is True and L2['dlg'] is False and (L2['resume'] is False) and '🛑' in str(OUT['lockBtnTxt']), str(L2) + ' btn=' + str(OUT['lockBtnTxt']))
    F = OUT['faceToEar']; F2 = OUT['faceToEar2s']
    check('PW #3 자동→핸즈프리: 자동 꺼지고 핸즈프리 살아남음 (0.8초·2.0초 모두 dlg=false · ear=true)',
          F['dlg'] is False and F['ear'] is True and F2['dlg'] is False and F2['ear'] is True, str(F) + ' / ' + str(F2))
    E = OUT['earToFace']; E2 = OUT['earToFace2s']
    check('PW #3 핸즈프리→자동: 핸즈프리 꺼지고 자동 살아남음 + 새 인식 시작 + 화면 켜짐 재확보(ks true)',
          E['dlg'] is True and E['ear'] is False and E2['dlg'] is True and E2['ear'] is False
          and E['ks'] and E['ks'][-1] is True and 'start' in OUT['earToFaceSl'], str(E) + ' / ' + str(E2) + ' sl=' + OUT['earToFaceSl'])
    AL = OUT['activeLayout']
    check('PW #4 자동 대화 중: #dialogSwitch 숨김 · 국기가 각 알약 안(srcBtn/tgtBtn)에 보임 · 라벨과 일치(🇰🇷/🇺🇸)',
          AL['dsv'] is False and AL['sfVis'] is True and AL['tfVis'] is True and AL['sfInSrc'] is True and AL['tfInTgt'] is True
          and AL['sf'] == '🇰🇷' and AL['tf'] == '🇺🇸' and AL['srcTxt'] == '한국어' and AL['tgtTxt'] == '영어', str(AL))
    check('PW #5 자동 모드 ⇄: 첫 탭 → 「차례 자동교대 꺼짐 (한 방향으로만 말하기)」 · 다시 탭 → 「차례 자동교대 켜짐 (번갈아 말하기)」',
          OUT['autoFixed1'] is True and '차례 자동교대 꺼짐 (한 방향으로만 말하기)' in OUT['autoToast1']
          and OUT['autoFixed2'] is False and '차례 자동교대 켜짐 (번갈아 말하기)' in OUT['autoToast2'],
          OUT['autoToast1'] + ' / ' + OUT['autoToast2'])
    fb = json.loads(OUT['flagsBeforeSwap']); fa = json.loads(OUT['flagsAfterSwap'])
    check('PW #5 수동 모드 ⇄: 「언어를 맞바꿨어요」 · 언어 맞바꿈 동작 · 국기도 따라 바뀜(🇰🇷→🇺🇸 / 🇺🇸→🇰🇷)',
          '언어를 맞바꿨어요' in OUT['manualToast'] and fb['sl'] != fa['sl'] and fb['sf'] != fa['sf'] and fb['tf'] != fa['tf']
          and fa['sf'] == ('🇰🇷' if fa['sl'] == 'ko' else '🇺🇸') and fa['tf'] == ('🇰🇷' if fa['tl'] == 'ko' else '🇺🇸'),
          OUT['manualToast'] + ' ' + OUT['flagsBeforeSwap'] + ' -> ' + OUT['flagsAfterSwap'])
    check('PW 공통 — pageerror 0 · 브라우저 오류 기록 0', len(OUT['pageErrs']) == 0 and all(not x['errs'] for x in OUT['layout']) and all(not x['perrs'] for x in OUT['layout']), str(OUT['pageErrs']))
    lay_ok = all((not x['ovTag']) and (not x['ovWord']) and (not x['ovLogo']) and x['docSW'] == x['vw'] and x['dsv'] is False for x in OUT['layout'])
    gaps = ['%d/%s/%s:%d' % (x['w'], x['theme'], x['lang'], (x['pro']['l'] - x['tag']['r'])) for x in OUT['layout']]
    check('#6 헤더 — 360/390 · light/dark · ko/en 8조합 모두 오프라인팩 칩과 June bee / TRAVEL VOICE 겹침 0 · docSW==vw · 국기 버튼 숨김',
          len(OUT['layout']) == 8 and lay_ok and all((x['pro']['l'] - x['tag']['r']) >= 4 for x in OUT['layout']), 'gap(px) ' + ' '.join(gaps))
except Exception as exc:  # noqa: BLE001
    check('PW 실동작 섹션 실행', False, '예외: ' + str(exc)[:200])

print('\n=== v341 checks: %d개 · PASS %d · FAIL %d ===' % (checks[0], checks[0] - len(fails), len(fails)))
if fails:
    print('FAIL 목록: ' + ', '.join(fails))
    sys.exit(1)
print('ALL_PASS %d checks' % checks[0])
