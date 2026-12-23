# -*- coding: utf-8 -*-
"""v336 🛠 7건+추가(#8) 수정 검사 — 정지→마이크 재오픈 · 대기 배너/안내 정지 · 배너 1탭 재개 ·
   핸즈프리 JS 타이머 OFF · 크래시 가드 · 주머니→일반 폰 마이크 재오픈 · 두근거림 분리 ·
   말 시작 시 대기 모드 방지(음성 레벨/VAD 로 lastActivityAt 갱신)

  python3 tests/v336_fixes.py [index.html 경로]

 ① 버전 336 / 1.0.144 · v336 공지 7개 국어 맨 위 · 자산 SHA · esprima · 4.29MB · v336-fix 로드
 ② #1 ⏹ 번역 정지 → 핸즈프리 마이크 즉시 재오픈 (earBusyOff · v221EarKick(0) · touch)
 ③ #2 resume()/pauseEnd/배너 경로 → 멜로디·대기 안내 즉시 정지 (새 Speak 큐 유지)
 ④ #3 대기 배너 1탭 재개 (pointerdown/touchstart + click · CTA · 이어폰 설정 무관)
 ⑤ #4 핸즈프리 포함 Deepgram 연결 시 JS 확정 타이머 OFF · 오프라인 8000ms 안전망 유지
 ⑥ #5 크래시 가드 (EarphoneForegroundService · MainActivity · FreeTransActivity)
 ⑦ #6 주머니 모드 → 일반 모드 전환 시 폰 마이크 즉시 재오픈
 ⑧ #7 수동 모드 두근거림 분리 (활성 버튼만 pulse)
 ⑨ #8 말 도중 대기 모드 방지 — micLevelDb·speechStart 로 lastActivityAt 갱신 + 최근 1.5초 보류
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
JAVA_DIR = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice')
KT_PATH = os.path.join(JAVA_DIR, 'MainActivity.kt')
DG_PATH = os.path.join(JAVA_DIR, 'DeepgramSpeech.kt')
EFS_PATH = os.path.join(JAVA_DIR, 'EarphoneForegroundService.kt')
FT_PATH = os.path.join(JAVA_DIR, 'FreeTransActivity.kt')
GRADLE_PATH = os.path.join(ROOT, 'android', 'app', 'build.gradle.kts')
KT = open(KT_PATH, encoding='utf-8').read()
DG = open(DG_PATH, encoding='utf-8').read()
EFS = open(EFS_PATH, encoding='utf-8').read()
FT = open(FT_PATH, encoding='utf-8').read()
GRADLE_TXT = open(GRADLE_PATH, encoding='utf-8').read()
V318 = open(os.path.join(MOD_DIR, 'v318-stereo-tier.js'), encoding='utf-8').read()
V335 = open(os.path.join(MOD_DIR, 'v335-silence.js'), encoding='utf-8').read()
V336 = open(os.path.join(MOD_DIR, 'v336-fix.js'), encoding='utf-8').read()
V160 = open(os.path.join(MOD_DIR, 'v160-i18n.js'), encoding='utf-8').read()
NOTICES = open(os.path.join(MOD_DIR, 'notices.js'), encoding='utf-8').read()

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[가-힣]')
checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-88s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-88s %s' % (name, detail))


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


def cut(a, b, src):
    i = src.find(a)
    j = src.find(b, i)
    return src[i:j] if i >= 0 and j >= 0 else ''


# ======================================================================
print('\n[① 버전 336 / 1.0.144 · v336 공지 7개 국어 맨 위 · 자산 SHA · esprima · 4.29MB · v336-fix 로드]')
# ======================================================================
check('build.gradle.kts versionCode 344 · versionName "1.0.144"',
      re.search(r'versionCode\s*=\s*344\b', GRADLE_TXT) is not None and 'versionName = "1.0.144"' in GRADLE_TXT)
check('index.html 버전 표기 — 1.0.144 푸터 2곳 · V265_VERSION_CODE 336 · 폴백 1.0.144 · 1.0.135 잔존 0',
      html.count('June bee Version 1.0.144') == 2
      and "var V265_VERSION = '1.0.' + '144', V265_VERSION_CODE = 344;" in html
      and "ver = '1.0.' + '144'" in html
      and '1.0.135' not in html)
check('v160-i18n appVersion 7개 국어 1.0.144 · 1.0.135 잔존 0',
      V160.count('June bee Version 1.0.144') == 7 and '1.0.135' not in V160)
check('v318-stereo-tier.js version: 336 · 진단 접두어 v344 route= (v335 route= 잔존 0)',
      'version: 344,' in V318 and "var dgTxt = 'v344 route=' + route" in V318 and 'v335 route=' not in V318)
check('v336 공지 카드 7개 국어 noticeBody 맨 위 · v335 위 · 비한국어 6개 한글 0건',
      NOTICES.count('✨ June bee v336 업데이트') == 7
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v344 업데이트" % lg) in NOTICES for lg in LANGS)
      and NOTICES.find('✨ June bee v336 업데이트') < NOTICES.find('✨ June bee v335 업데이트') < NOTICES.find('✨ June bee v334 업데이트'))
cards = re.findall(r'✨ June bee v336 업데이트</b><span class="ntx">([^<]*)</span>', NOTICES)
check('v336 공지 — 7장 추출 · 비한국어 한글 0건 · 핵심 문구(핸즈프리·대기·v336 등)',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)]
      and all(k in cards[0] for k in ['핸즈프리', '대기', 'v336']), str(len(cards)))
idx_size = os.path.getsize(os.path.join(ROOT, 'index.html'))
check('index.html 4,290,000 B 이하 유지', idx_size <= 4290000, '%d B (여유 %d B)' % (idx_size, 4290000 - idx_size))
check('index.html ↔ assets/index.html 바이트 동일 SHA-256', sha(os.path.join(ROOT, 'index.html')) == sha(ASSETS))
bad_m = []
all_mods = sorted(os.path.basename(x) for x in os.listdir(MOD_DIR) if x.endswith('.js'))
for m in all_mods:
    a = os.path.join(MOD_DIR, m)
    b = os.path.join(ASSETS_DIR, 'modules', m)
    if not (os.path.exists(b) and sha(a) == sha(b)):
        bad_m.append(m)
check('modules %d개 ↔ assets/modules 바이트 동일 SHA-256 (v336-fix.js 포함)' % len(all_mods), not bad_m, str(bad_m))
bad_e = []
for nm in all_mods:
    try:
        esprima.parseScript(open(os.path.join(MOD_DIR, nm), encoding='utf-8').read())
    except Exception as exc:  # noqa: BLE001
        bad_e.append(nm + ':' + str(exc)[:70])
inline_js = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
for bi, b in enumerate(inline_js):
    if not b.strip() or (b.lstrip().startswith('{') and '"@context"' in b[:400]):
        continue
    try:
        esprima.parseScript(b)
    except Exception as exc:  # noqa: BLE001
        bad_e.append('index inline#%d: %s' % (bi, str(exc)[:60]))
check('esprima — index 인라인 스크립트 · modules 전체 문법 통과', not bad_e, str(bad_e))
check('v336-fix.js 부트 로드 — v335-silence.js 아래 · </body> 앞',
      '<script src="modules/v335-silence.js"></script>\n<script src="modules/v336-fix.js"></script>\n<script src="modules/v337-mode-and-keepalive.js"></script>\n<script src="modules/v338-perf-and-ui.js"></script>\n<script src="modules/v339-keep-and-layout.js"></script>\n<script src="modules/v341-qr-share.js"></script>\n<script src="modules/v341-final-fixes.js"></script>\n<script src="modules/ch3-messenger.js"></script>\n<script src="modules/v344-freeboard.js"></script>\n</body>' in html      and 'window.jb336 = {' in V336 and 'version: 336,' in V336)

# ======================================================================
print('\n[② #1 ⏹ 번역 정지 → 핸즈프리 마이크 즉시 재오픈]')
# ======================================================================
JB318 = cut('window.jb318 = {', 'var V334W=null;', html)
check('index jb318 훅 — earBusyOff: v256EarSetBusy(false) + v221SetSpeaking(false)',
      'earBusyOff: function(){ try{ v256EarSetBusy(false); }catch(e0){} try{ v221SetSpeaking(false); }catch(e1){} },' in JB318)
AST = func_src(V336, 'afterStopTap')
BS = func_src(V336, 'bindStopTap')
check('v336 afterStopTap — earOn/dialogOn 확인 · v318.touch() · paused 면 resume() · earOn → earBusyOff + v221EarKick(0) · dialogOn → dialogStart(false)',
      "if(!st || !(st.earOn || st.dialogOn)) return false;" in AST
      and "v.touch()" in AST and "v.resume()" in AST
      and "window.jb318.earBusyOff()" in AST and "window.jb318.v221EarKick(0)" in AST
      and "window.jb318.dialogStart(false)" in AST)
check('v336 bindStopTap — #stopSpeakBtn 클릭 감지(문서 버블 · stopAndReset 뒤)',
      "document.addEventListener('click'" in BS and "closest('#stopSpeakBtn')" in BS and 'afterStopTap();' in BS)

STUB336 = r'''
var window = globalThis;
window.PointerEvent = function(){};
var __byId = {}, __created = [], __docListeners = {};
function __mkEl(id){
  var e = { id:id||'', className:'', textContent:'', style:{}, attrs:{}, children:[], listeners:{},
    classList:{ _s:{}, add:function(c){ this._s[c]=1; }, remove:function(c){ delete this._s[c]; }, contains:function(c){ return !!this._s[c]; } },
    setAttribute:function(k,v){ this.attrs[k]=String(v); },
    appendChild:function(n){ this.children.push(n); n.parentNode=this; return n; },
    addEventListener:function(ev,fn){ (this.listeners[ev]=this.listeners[ev]||[]).push(fn); } };
  __created.push(e);
  return e;
}
var document = {
  readyState:'complete',
  head:{ appendChild:function(n){ __created.push(n); } },
  documentElement:{ appendChild:function(n){ __created.push(n); } },
  body:{ appendChild:function(n){ __created.push(n); } },
  getElementById:function(id){ if(__byId[id]) return __byId[id]; for(var i=0;i<__created.length;i++){ if(__created[i].id===id) return __created[i]; } return null; },
  createElement:function(tag){ return __mkEl(''); },
  addEventListener:function(ev,fn){ (__docListeners[ev]=__docListeners[ev]||[]).push(fn); }
};
window.document = document;
var localStorage = { _d:{}, getItem:function(k){ return this._d[k]===undefined?null:this._d[k]; }, setItem:function(k,v){ this._d[k]=String(v); }, removeItem:function(k){ delete this._d[k]; } };
window.localStorage = localStorage;
function setInterval(){ return 1; } function clearInterval(){} function setTimeout(){ return 1; } function clearTimeout(){}
window.__calls = { touch:0, resume:0, busyOff:0, kick:[], dstart:0, appRet:0 };
var __st = { dialogOn:false, earOn:false };
window.v318 = {
  isPaused:function(){ return !!window.__paused; },
  resume:function(){ window.__calls.resume++; window.__paused=false; return true; },
  appReturn:function(){ return !!window.__appRet; },
  startFromAppReturn:function(){ window.__calls.appRet++; window.__appRet=false; return true; },
  touch:function(){ window.__calls.touch++; return true; },
  T:{ resumeBtn:{ ko:'▶ 재개', en:'▶ Resume', ja:'▶ 再開', zh:'▶ 继续', th:'▶ เล่นต่อ', vi:'▶ Tiếp tục', es:'▶ Reanudar' } }
};
window.jb318 = {
  st:function(){ return { dialogOn:!!__st.dialogOn, earOn:!!__st.earOn }; },
  earBusyOff:function(){ window.__calls.busyOff++; },
  v221EarKick:function(d){ window.__calls.kick.push(d); },
  dialogStart:function(k){ window.__calls.dstart++; }
};
window.jb334TW = function(){ return window.__tapW || null; };
'''
q = quickjs.Context()
q.eval(STUB336)
q.eval(V336)
r = json.loads(q.eval(r'''(function(){
  var o = {};
  /* 핸즈프리 정지 */
  __st.earOn = true; __st.dialogOn = false;
  o.ear = window.jb336.afterStopTap();
  o.cEth = __calls.touch; o.cEbo = __calls.busyOff; o.cKick = __calls.kick.slice(); o.cDsE = __calls.dstart;
  /* 자동모드 정지 */
  __calls.touch=0; __calls.dstart=0; __calls.kick=[];
  __st.earOn = false; __st.dialogOn = true;
  o.dlg = window.jb336.afterStopTap();
  o.cTouchD = __calls.touch; o.cDsD = __calls.dstart; o.cKickD = __calls.kick.length;
  /* 모드 꺼짐 → 아무 것도 안 함 */
  __st.earOn = false; __st.dialogOn = false; __calls.touch=0;
  o.none = window.jb336.afterStopTap(); o.cNone = __calls.touch;
  /* 정지 버튼 클릭 → 문서 리스너가 afterStopTap 호출 */
  __st.earOn = true; __calls.touch=0; __calls.busyOff=0; __calls.kick=[];
  window.jb336.tick();
  var ls = __docListeners['click'] || [];
  var fakeBtn = { closest:function(sel){ return sel === '#stopSpeakBtn' ? {} : null; } };
  for(var i=0;i<ls.length;i++) ls[i]({ target: fakeBtn });
  o.clickTouch = __calls.touch; o.clickKick = __calls.kick.slice();
  return JSON.stringify(o);
})()'''))
check('quickjs: afterStopTap — 핸즈프리 → touch 1 · earBusyOff 1 · v221EarKick(0) · dialogStart 0',
      r['ear'] is True and r['cEth'] == 1 and r['cEbo'] == 1 and r['cKick'] == [0] and r['cDsE'] == 0, str(r))
check('quickjs: afterStopTap — 자동모드 → touch 1 · dialogStart(false) 1 · earKick 0 / 모드 꺼짐 → false',
      r['dlg'] is True and r['cTouchD'] == 1 and r['cDsD'] == 1 and r['cKickD'] == 0
      and r['none'] is False and r['cNone'] == 0, str(r))
check('quickjs: #stopSpeakBtn 클릭 리스너 → touch + v221EarKick(0) (핸즈프리 마이크 재오픈)',
      r['clickTouch'] == 1 and r['clickKick'] == [0], str(r))

# ======================================================================
print('\n[③ #2 대기 종료 시 멜로디·안내 멘트 즉시 정지 (새 Speak 큐 유지)]')
# ======================================================================
RES = func_src(V318, 'resume')
SAA = func_src(V318, 'stopAudioAll')
SVC = func_src(V318, 'stopVoiceClipOnly')
SFAR = func_src(V318, 'startFromAppReturn')
check('v318 resume — 조기 return(모드 꺼짐) 전에 stopAudioAll() · pauseAudioStop → stopVoiceClipOnly → speakCue 순서',
      "if(!(s.dialogOn || s.earOn)){ stopAudioAll(); paintButtons(s); return false; }" in RES
      and 0 < RES.find('pauseAudioStop();') < RES.find('stopVoiceClipOnly();') < RES.find('speakCue(s.listenLang);')
      and 'stopAudioAll();' in RES)
check('v318 stopAudioAll = pauseAudioStop + stopVoiceClipOnly · startFromAppReturn 도 stopAudioAll() 호출',
      'pauseAudioStop();' in SAA and 'stopVoiceClipOnly();' in SAA
      and 'A.stopVoiceClip()' in SVC and 'stopAudioAll();' in SFAR
      and SFAR.find('stopAudioAll();') < SFAR.find('dialogBtn'))
PE = func_src(KT, 'pauseEnd')
check('MainActivity pauseEnd — stopPauseMusicNow() + stopPauseGuideClipNow() (stopVoiceClipNow 직접 호출 없음)',
      'pauseSeq++' in PE and 'stopPauseMusicNow()' in PE and 'stopPauseGuideClipNow()' in PE
      and 'stopVoiceClipNow()' not in PE)
check('MainActivity — isPauseGuideRes(jb_pg_ear/no 7개 국어) · voiceClipPauseGuide 를 playVoiceClipNow 에서 설정 · stopVoiceClipLocked/release 에서 해제',
      'private fun isPauseGuideRes(id: Int): Boolean' in KT
      and 'R.raw.jb_pg_ear_ko' in KT and 'R.raw.jb_pg_no_es' in KT
      and 'voiceClipPauseGuide = isPauseGuideRes(resId)' in func_src(KT, 'playVoiceClipNow')
      and 'voiceClipPauseGuide = false' in func_src(KT, 'stopVoiceClipLocked')
      and 'private fun stopPauseGuideClipNow()' in KT and 'if (voiceClipPauseGuide) stopVoiceClipLocked()' in KT)
# quickjs: resume / startFromAppReturn 실제 호출
q2 = quickjs.Context()
q2.eval(r'''
var window = globalThis;
window.localStorage = { _d:{}, getItem:function(k){ return this._d[k]===undefined?null:this._d[k]; }, setItem:function(k,v){ this._d[k]=String(v); }, removeItem:function(k){ delete this._d[k]; } };
var document = { readyState:'complete', head:{appendChild:function(){}}, body:{appendChild:function(){}}, documentElement:{style:{setProperty:function(){}}},
  getElementById:function(id){ return null; }, createElement:function(){ return { id:'', className:'', textContent:'', style:{}, attrs:{}, children:[], classList:{ _s:{}, add:function(c){this._s[c]=1;}, remove:function(c){delete this._s[c];}, contains:function(c){return !!this._s[c];}, toggle:function(){} }, setAttribute:function(){}, appendChild:function(n){ return n; }, addEventListener:function(){} }; }, addEventListener:function(){} };
function setInterval(){ return 1; } function setTimeout(){ return 1; } function clearTimeout(){} function clearInterval(){}
window.__calls = { seq:[], pauseBegin:0, pauseEnd:0, stopVoiceClip:0, speakCue:0, dialogStart:0, earKick:0, earBusyOff:0, dialogBtn:0 };
window.AndroidNative = {
  getAudioRoute:function(){ return JSON.stringify({route:'A2DP', a2dp:true}); },
  pauseBegin:function(lang, ear){ __calls.pauseBegin++; __calls.seq.push('pauseBegin'); return true; },
  pauseEnd:function(){ __calls.pauseEnd++; __calls.seq.push('pauseEnd'); return true; },
  stopVoiceClip:function(){ __calls.stopVoiceClip++; __calls.seq.push('stopVoiceClip'); return true; },
  playSpeakCue:function(lang){ __calls.speakCue++; __calls.seq.push('playSpeakCue:' + lang); return 440; },
  preloadVoiceClips:function(){ return true; },
  setAutoMediaSession:function(){ return true; }, cancelListening:function(){ return true; }
};
var __st = { dialogOn:true, earOn:false, listenLang:'ko', pair:['ko','en'], sl:'ko', tl:'en', speaking:false };
window.jb318 = {
  st:function(){ return { dialogOn:__st.dialogOn, earOn:__st.earOn, listenLang:__st.listenLang, pair:['ko','en'], sl:'ko', tl:'en', speaking:false }; },
  dialogStart:function(){ __calls.dialogStart++; __calls.seq.push('dialogStart'); },
  stopDialog:function(){}, flipListen:function(){}, switchTurnNow:function(){},
  v221EarKick:function(d){ __calls.earKick++; __calls.seq.push('earKick'); },
  earBusyOff:function(){ __calls.earBusyOff++; __calls.seq.push('earBusyOff'); },
  v221EarStopTimers:function(){}, v221EarStopRecog:function(){}, stopRecog:function(){},
  speakText:function(t,lg,done){ if(done) done(); }, langSpeak:function(c){ return c; }, langLabel:function(c){ return c; }, langInfo:function(){ return {name:'ko', fl:'', speak:'ko-KR'}; },
  toast:function(){}, proUnlocked:function(){ return true; }, proModal:function(){ return true; }
};
window.__jbOn = function(ev, fn){ (window.__on = window.__on || {})[ev] = fn; };
window.addEventListener = function(){};
''')
q2.eval(V318)
r2 = json.loads(q2.eval(r'''(function(){
  var o = {};
  window.v318.resetState(); window.v318.setTier('premium'); window.v318.setRoute('A2DP',{a2dp:true});
  window.v318.setNow(1000); __st.dialogOn = true; window.v318.tick();
  /* 10초 무음 → 대기 */
  window.v318.setNow(12000); window.v318.tick();
  o.pausedBefore = window.v318.isPaused();
  __calls.seq.length = 0; __calls.pauseEnd = 0; __calls.stopVoiceClip = 0;
  o.rr = window.v318.resume();
  o.seq = __calls.seq.slice(); o.pauseEnd = __calls.pauseEnd; o.stopVC = __calls.stopVoiceClip;
  /* 일시 대기 후 모드가 꺼진 상태에서 resume → stopAudioAll 로 정리 */
  window.v318.setNow(13000); window.v318.tick();
  window.v318.setNow(25000); window.v318.tick();
  o.paused2 = window.v318.isPaused();
  __st.dialogOn = false; __st.earOn = false;
  __calls.pauseEnd = 0; __calls.stopVoiceClip = 0; __calls.seq.length = 0;
  o.rr2 = window.v318.resume();
  o.pe2 = __calls.pauseEnd; o.svc2 = __calls.stopVoiceClip;
  /* 다른 앱 복귀 배너 → startFromAppReturn → stopAudioAll */
  __calls.pauseEnd = 0; __calls.stopVoiceClip = 0; __calls.dialogBtn = 0;
  window.__st = __st;
  window.v318.showAppReturnBanner();
  o.appRet = window.v318.appReturn();
  var __b = null;
  /* dialogBtn 은 없다 → startFromAppReturn 이 stopAudioAll 만 수행 */
  o.sfar = window.v318.startFromAppReturn();
  o.pe3 = __calls.pauseEnd; o.svc3 = __calls.stopVoiceClip;
  /* 핸즈프리 재개 → earBusyOff + earKick */
  window.v318.resetState(); __st.earOn = true; __st.dialogOn = false;
  window.v318.setNow(30000); window.v318.tick();
  window.v318.setNow(41000); window.v318.tick(); o.earPaused = window.v318.isPaused();
  __calls.seq.length = 0; __calls.earBusyOff = 0; __calls.earKick = 0;
  o.er = window.v318.resume(); o.earSeq = __calls.seq.slice(); o.eb = __calls.earBusyOff; o.ek = __calls.earKick;
  return JSON.stringify(o);
})()'''))
check('quickjs: resume(자동모드) — pauseEnd 1 · stopVoiceClip 1 · 순서 pauseEnd → stopVoiceClip → playSpeakCue → dialogStart',
      r2['pausedBefore'] is True and r2['rr'] is True and r2['pauseEnd'] == 1 and r2['stopVC'] == 1
      and r2['seq'] == ['pauseEnd', 'stopVoiceClip', 'playSpeakCue:ko', 'dialogStart'], str(r2))
check('quickjs: 모드 꺼진 상태 재개 · 앱 복귀 배너 → stopAudioAll(pauseEnd + stopVoiceClip) 호출',
      r2['rr2'] is False and r2['pe2'] == 1 and r2['svc2'] == 1
      and r2['appRet'] is True and r2['sfar'] is True and r2['pe3'] == 1 and r2['svc3'] == 1, str(r2))
check('quickjs: 핸즈프리 재개 — pauseEnd → stopVoiceClip → earBusyOff → earKick 순서 (Speak 큐 없음)',
      r2['earPaused'] is True and r2['er'] is True and r2['eb'] == 1 and r2['ek'] == 1
      and r2['earSeq'] == ['pauseEnd', 'stopVoiceClip', 'earBusyOff', 'earKick'], str(r2))

# ======================================================================
print('\n[④ #3 대기 배너 1탭 재개 · 시각적 명확성]')
# ======================================================================
BT = func_src(V336, 'bannerTap')
EBC = func_src(V336, 'ensureBannerCta')
check('v336 bannerTap — isPaused() 면 v318.resume() · appReturn() 면 startFromAppReturn() · 80ms 중복 이벤트 가드',
      "v.isPaused()" in BT and "v.resume()" in BT and 'startFromAppReturn()' in BT and '80' in BT)
check('v336 ensureBannerCta — #v327PauseBanner 에 .v336pbGo CTA · pointerdown(또는 touchstart) + click 이중 연결 · 1회만 바인딩(__v336Bound)',
      "el('v327PauseBanner')" in EBC and "className = 'v336pbGo'" in EBC
      and "b.addEventListener(evName" in EBC and "b.addEventListener('click'" in EBC and '__v336Bound' in EBC)
check('v336 CSS — 배너 touch-action:manipulation · :active scale(.975) · CTA 알약(.v336pbGo) pointer-events:none',
      '#v327PauseBanner{touch-action:manipulation' in V336 and '#v327PauseBanner:active{transform:translate(-50%,-50%) scale(.975)}' in V336
      and '.v336pbGo{' in V336 and 'pointer-events:none' in V336)
r = json.loads(q.eval(r'''(function(){
  var o = {};
  window.__calls.resume = 0; window.__paused = true; window.__appRet = false;
  window.jb336.bannerTap(); o.r1 = __calls.resume;
  /* 80ms 안 중복 → 무시 */
  window.jb336.bannerTap(); o.r2 = __calls.resume;
  /* 시간이 지나면 다시 */
  var t0 = Date.now; var fakeNow = t0() + 500;
  Date.now = function(){ return fakeNow; };
  window.__paused = true; window.jb336.bannerTap(); o.r3 = __calls.resume;
  /* 대기 아님 + appReturn → startFromAppReturn */
  window.__paused = false; window.__appRet = true; fakeNow += 500;
  window.jb336.bannerTap(); o.appRet = __calls.appRet;
  Date.now = t0;
  /* CTA 요소 추가 */
  var b = document.createElement('div'); b.id = 'v327PauseBanner'; __byId['v327PauseBanner'] = b;
  window.jb336.ensureBannerCta();
  o.cta = b.children.length ? b.children[b.children.length-1].className : '';
  o.ctaTxt = b.children.length ? b.children[b.children.length-1].textContent : '';
  o.bound = !!b.__v336Bound;
  var evs = b.listeners['pointerdown'] || [];
  o.pd = evs.length;
  return JSON.stringify(o);
})()'''))
check('quickjs: bannerTap — paused → resume 1회 · 80ms 중복 무시 · appReturn → startFromAppReturn',
      r['r1'] == 1 and r['r2'] == 1 and r['r3'] == 2 and r['appRet'] == 1, str(r))
check('quickjs: ensureBannerCta — .v336pbGo CTA(▶ 재개) 추가 · __v336Bound · pointerdown 리스너 연결',
      r['cta'] == 'v336pbGo' and ('재개' in r['ctaTxt']) and r['bound'] is True and r['pd'] >= 1, str(r))

# ======================================================================
print('\n[⑤ #4 핸즈프리 포함 JS 타이머 OFF (Deepgram) · 오프라인 8000ms 안전망 · setSilenceMs 보호]')
# ======================================================================
DSM = func_src(html, 'dialogSilenceMs')
ADS = func_src(html, 'armDialogSilence')
check('index dialogSilenceMs — window.v335Ms 훅이 v221EarOn(핸즈프리)보다 먼저 · dialogOn||v221EarOn 조건 · 이어폰 3600 앞',
      "if((dialogOn||(typeof v221EarOn !== 'undefined' && v221EarOn))&&window.v335Ms)return window.v335Ms();" in DSM
      and DSM.find('window.v335Ms)return') < DSM.find('if(typeof v221EarOn') < DSM.find('earbudConnected'))
check('index armDialogSilence — window.v335Off() true 면 gatherTimer=null 후 return (모드 무관 · 핸즈프리 포함)',
      "if(window.v335Off&&window.v335Off()){gatherTimer=null;return;}" in ADS
      and ADS.find('window.v335Off') < ADS.find('var ms = dialogSilenceLeftMs'))
check('v335-silence.js — v335Off/isDeepgram 모드 무관(earOn 조건 없음) · SAFETY_MS 8000 · setSilenceMs(8000)→1000/1400 유지',
      'v221EarOn' not in V335 and 'window.v335Off = function(){ return isDeepgram(); };' in V335
      and 'var SAFETY_MS = 8000;' in V335 and 'if(v === SAFETY_MS) v = earbud() ? DG_EAR_MS : DG_PHONE_MS;' in V335)
q3 = quickjs.Context()
q3.eval(r'''
var listenLang='ko', GATHER_MS=700, GATHER_MS_2=700, dialogOn=false, v221EarOn=true;
var V234_DIALOG_SILENCE_MIN_MS=2500, V326_EN_SILENCE_MIN_MS=2500;
var __wait=700, __last=null, __n=0, gatherTimer=null, dialogPendingText='', dialogLastSpeechAt=-1, gatherTxt='x', interimBuf='';
function getDialogPair(){ return ['ko','en']; }
function dialogWaitMs(){ return __wait; }
function dialogSpokenText(){ return 'x'; }
function clearTimeout(){}
function setTimeout(fn, ms){ __last=ms; __n++; return 1; }
function dialogSentenceEnd(){}
var window = { v318:{ earbudConnected:function(){ return false; } }, v335Ms:function(){ return 8000; }, v335Off:function(){ return globalThis.__off; } };
''' + DSM + '\n' + func_src(html, 'dialogSilenceLeftMs') + '\n' + ADS + r'''
;(function(){
  var o = {};
  globalThis.__off = true; __n = 0; __last = null;
  armDialogSilence(null, 'x'); o.offN = __n; o.offGt = gatherTimer;
  o.dsOff = dialogSilenceMs();
  globalThis.__off = false; __n = 0; __last = null;
  armDialogSilence(null, 'x'); o.netN = __n; o.netMs = __last;
  dialogOn = true; v221EarOn = false; __last = null; armDialogSilence(null, 'x'); o.autoMs = __last;
  dialogOn = false; v221EarOn = true; __last = null; armDialogSilence(null, 'x'); o.earMs = __last;
  globalThis.__o = JSON.stringify(o);
})();
''')
r3 = json.loads(q3.eval('globalThis.__o'))
check('quickjs: 핸즈프리 + Deepgram(v335Off=true) → JS 타이머 0회 · 오프라인(v335Off=false) → 8000ms 안전망 · 자동모드도 8000',
      r3['offN'] == 0 and r3['offGt'] is None and r3['dsOff'] == 8000
      and r3['netN'] == 1 and r3['netMs'] == 8000 and r3['autoMs'] == 8000 and r3['earMs'] == 8000, str(r3))

# ======================================================================
print('\n[⑥ #5 크래시 가드]')
# ======================================================================
OSC = func_src(EFS, 'onStartCommand')
SFC = func_src(EFS, 'startForegroundCompat')
check('EarphoneForegroundService onStartCommand — 전체 try/catch(Throwable) · 실패 시 running=false + stopSelf',
      'try {' in OSC and 'catch (t: Throwable)' in OSC and 'running = false' in OSC and 'stopSelf()' in OSC)
check('EarphoneForegroundService startForegroundCompat — buildNotification 예외 catch → stopSelf',
      'val n = try { buildNotification() } catch (t: Throwable)' in SFC and 'stopSelf()' in SFC)
SBEM = cut('fun setEarphoneBtMic(on: Boolean): Boolean {', 'fun setEarphoneBtOnly(', KT)
check('MainActivity setEarphoneBtMic — 전체 try/catch · 끄기 경로 setEarphoneBtMic(false) + releaseBluetoothMic(force) · FreeTransActivity isFinishing/isDestroyed 가드',
      'catch (t: Throwable)' in SBEM and 'deepgramSpeech?.setEarphoneBtMic(false)' in SBEM
      and 'isFinishing || isDestroyed' in FT)

# ======================================================================
print('\n[⑦ #6 주머니 모드 → 일반 모드 전환 시 폰 마이크 즉시 재오픈]')
# ======================================================================
OFFBLK = cut('if (!on) {', 'Log.i(TAG, "setEarphoneBtMicTest', SBEM)
check('setEarphoneBtMic(false) — deepgramSpeech?.setEarphoneBtMic(false) 함께 호출 · releaseBluetoothMic(force=true)',
      'deepgramSpeech?.setEarphoneBtMic(false)' in OFFBLK and 'releaseBluetoothMic(force = true)' in OFFBLK)
check('setEarphoneBtMic(false) — 듣던 중(srActive && earphoneMode && !autoStereoNoSco)이면 deepgramSpeech/speech cancel → JS 가 폰 마이크로 재시작',
      'if (srActive && earphoneMode && !autoStereoNoSco)' in OFFBLK
      and 'if (dgOn) deepgramSpeech?.cancel()' in OFFBLK and 'if (whOn) speech?.cancel()' in OFFBLK
      and 'deepgramSpeech?.isRunning == true' in OFFBLK)
check('DeepgramSpeech — 폰 마이크 경로는 earBtMicTestOn=false 면 earBtOnlyOn 이어도 막지 않음(useBluetoothInput 첫 줄 · 752행 조건)',
      'if (!(s.earphone && earBtMicTestOn)) return false' in DG
      and 'if (s.earphone && earBtMicTestOn && earBtOnlyOn && !btInput)' in DG)

# ======================================================================
print('\n[⑧ #7 수동 모드 두근거림 분리]')
# ======================================================================
SB = func_src(V336, 'syncBeat')
check('v336 CSS — .mic.v336noBeat / .listening / .holding / .jb-heartbeat / .mic.v334tap.v336noBeat → animation:none !important',
      '.mic.v336noBeat,.mic.v336noBeat.listening,.mic.v336noBeat.holding,.mic.v336noBeat .jb-heartbeat,.mic.v334tap.v336noBeat{animation:none !important}' in V336)
check('v336 syncBeat — jb334TW(1탭 활성)면 micBtn/micBtn2 v336noBeat + 라벨 jb-heartbeat 제거 · 누르고 말하기 활성(holding/listening)이면 1탭 버튼 v336noBeat',
      "window.jb334TW" in SB and "setNoBeat(m1, tapOn)" in SB and "setNoBeat(m2, tapOn)" in SB
      and "l1.classList.remove('jb-heartbeat')" in SB and 'blockTap = pttOn && !tapOn' in SB
      and 'setNoBeat(t1, blockTap)' in SB and 'setNoBeat(t2, blockTap)' in SB)
r = json.loads(q.eval(r'''(function(){
  var o = {};
  var m1 = document.createElement('button'); m1.id='micBtn';
  var m2 = document.createElement('button'); m2.id='micBtn2';
  var t1 = document.createElement('button'); t1.id='v334TapSrc';
  var t2 = document.createElement('button'); t2.id='v334TapTgt';
  var l1 = document.createElement('span'); l1.id='micLabel'; l1.classList.add('jb-heartbeat');
  __byId['micBtn']=m1; __byId['micBtn2']=m2; __byId['v334TapSrc']=t1; __byId['v334TapTgt']=t2; __byId['micLabel']=l1;
  /* 1탭 활성 + stateOf 가 PTT 에 listening 을 붙임 */
  m1.classList.add('listening');
  window.__tapW = 'src';
  window.jb336.syncBeat();
  o.tapM1NoBeat = m1.classList.contains('v336noBeat');
  o.tapLabBeat = l1.classList.contains('jb-heartbeat');
  o.tapT1NoBeat = t1.classList.contains('v336noBeat');
  /* 1탭 꺼짐 + 누르고 말하기 holding */
  window.__tapW = null; m1.classList.remove('listening'); m1.classList.add('holding');
  window.jb336.syncBeat();
  o.pttM1NoBeat = m1.classList.contains('v336noBeat');
  o.pttT1NoBeat = t1.classList.contains('v336noBeat');
  o.pttT2NoBeat = t2.classList.contains('v336noBeat');
  /* 모두 꺼짐 → 둘 다 pulse 가능 */
  m1.classList.remove('holding'); window.jb336.syncBeat();
  o.idleT1 = t1.classList.contains('v336noBeat'); o.idleM1 = m1.classList.contains('v336noBeat');
  return JSON.stringify(o);
})()'''))
check('quickjs: 1탭 활성 → 누르고 말하기(micBtn) 가만히 + 라벨 heartbeat 제거 · 눌러 말하기 활성 → 1탭 버튼 가만히 · 꺼짐 → 전부 해제',
      r['tapM1NoBeat'] is True and r['tapLabBeat'] is False and r['tapT1NoBeat'] is False
      and r['pttM1NoBeat'] is False and r['pttT1NoBeat'] is True and r['pttT2NoBeat'] is True
      and r['idleT1'] is False and r['idleM1'] is False, str(r))

# ======================================================================
print('\n[⑨ #8 말 도중 대기 모드 방지 — 음성 레벨/VAD 로 lastActivityAt 즉시 갱신]')
# ======================================================================
NVL = func_src(V318, 'noteVoiceLevel')
check('v318 — VOICE_HOLD_MS 1500 · VOICE_DB_EAR -50 / VOICE_DB_AUTO -42 · noteVoiceLevel/touchActivity/recentVoice',
      'var VOICE_HOLD_MS = 1500;' in V318 and 'var VOICE_DB_EAR = -50, VOICE_DB_AUTO = -42;' in V318
      and 'if(v < th) return false;' in NVL and 'lastVoiceAt = nowMs();' in NVL and 'lastActivityAt' not in NVL
      and 'var VOICE_HOLD_MAX_MS = 3000;' in V318   # v341: 소음 보류 상한 3초
      and 'function setRealActivity(t){ lastActivityAt = t; voiceHoldUntil = t + VOICE_HOLD_MAX_MS; return t; }' in V318
      and 'function touchActivity(){ return setRealActivity(nowMs()) || true; }' in V318
      and 'function recentVoice(){ return (lastVoiceAt > 0 && (nowMs() - lastVoiceAt) < VOICE_HOLD_MS); }' in V318)
check('v318 hookEvents — micLevelDb(db) · speechStart 구독 · tick 최근 1.5초 음성 활동이면 대기 보류 · silencePause 도 보류',
      "window.__jbOn('micLevelDb', function(d){ if(d && typeof d === 'object') noteVoiceLevel(d.db); });" in V318
      and "window.__jbOn('speechStart', function(){ lastVoiceAt = nowMs(); setRealActivity(lastVoiceAt); });" in V318
      and 'if(recentVoice() && voiceHoldAllowed()) lastActivityAt = nowMs();' in V318
      and "if(recentVoice() && voiceHoldAllowed()){ lastActivityAt = nowMs(); return; }" in V318)
check('v318 api — touch/noteVoice/recentVoice/voiceAt/VOICE_HOLD_MS 노출 · resetState 에서 lastVoiceAt=0',
      'touch: touchActivity,' in V318 and 'noteVoice: noteVoiceLevel,' in V318 and 'recentVoice: recentVoice,' in V318
      and 'voiceAt: function(){ return lastVoiceAt; },' in V318 and 'lastVoiceAt = 0;' in V318.split('resetState:')[1][:400])
check('DeepgramSpeech — Callback.onSpeechStart() · SpeechStarted → s.callback.onSpeechStart() (v336)',
      'fun onSpeechStart() {}' in DG and '"SpeechStarted" -> { try { s.callback.onSpeechStart() } catch (t: Throwable) { } }' in DG)
check('MainActivity startDeepgram — onSpeechStart override → emit("speechStart")',
      'override fun onSpeechStart() {' in func_src(KT, 'startDeepgram')
      and 'emit("speechStart")' in func_src(KT, 'startDeepgram'))

q4 = quickjs.Context()
q4.eval(r'''
var window = globalThis;
window.localStorage = { _d:{}, getItem:function(k){ return this._d[k]===undefined?null:this._d[k]; }, setItem:function(k,v){ this._d[k]=String(v); }, removeItem:function(k){ delete this._d[k]; } };
var document = { readyState:'complete', head:{appendChild:function(){}}, body:{appendChild:function(){}}, documentElement:{style:{setProperty:function(){}}},
  getElementById:function(id){ return null; }, createElement:function(){ return { id:'', className:'', textContent:'', style:{}, attrs:{}, children:[], classList:{ _s:{}, add:function(c){this._s[c]=1;}, remove:function(c){delete this._s[c];}, contains:function(c){return !!this._s[c];}, toggle:function(){} }, setAttribute:function(){}, appendChild:function(n){ return n; }, addEventListener:function(){} }; }, addEventListener:function(){} };
function setInterval(){ return 1; } function setTimeout(){ return 1; } function clearTimeout(){} function clearInterval(){}
window.__ev = {};
window.__jbOn = function(ev, fn){ (window.__ev[ev] = window.__ev[ev] || []).push(fn); };
window.__fire = function(ev, d){ (window.__ev[ev] || []).forEach(function(f){ f(d); }); };
window.__calls = { pauseBegin:0, pauseEnd:0, stopVoiceClip:0, dialogStart:0, cancel:0, toast:'' };
window.AndroidNative = {
  getAudioRoute:function(){ return JSON.stringify({route:'SPEAKER', a2dp:false}); },
  pauseBegin:function(){ __calls.pauseBegin++; return true; }, pauseEnd:function(){ __calls.pauseEnd++; return true; },
  stopVoiceClip:function(){ __calls.stopVoiceClip++; return true; }, playSpeakCue:function(){ return 440; },
  preloadVoiceClips:function(){ return true; }, setAutoMediaSession:function(){ return true; }, cancelListening:function(){ __calls.cancel++; return true; }
};
var __st = { dialogOn:true, earOn:false, listenLang:'ko', speaking:false };
window.jb318 = {
  st:function(){ return { dialogOn:__st.dialogOn, earOn:__st.earOn, listenLang:'ko', pair:['ko','en'], sl:'ko', tl:'en', speaking:false }; },
  dialogStart:function(){ __calls.dialogStart++; }, stopDialog:function(){ __st.dialogOn=false; }, flipListen:function(){}, switchTurnNow:function(){},
  v221EarKick:function(){}, v221EarStop:function(){ __st.earOn=false; }, v221EarStopTimers:function(){}, v221EarStopRecog:function(){}, stopRecog:function(){},
  speakText:function(){}, langSpeak:function(c){ return c; }, langLabel:function(c){ return c; }, langInfo:function(){ return {name:'ko', fl:'', speak:'ko-KR'}; },
  toast:function(m){ __calls.toast = m; }, proUnlocked:function(){ return true; }, proModal:function(){ return true; }
};
window.addEventListener = function(){};
''')
q4.eval(V318)
r4 = json.loads(q4.eval(r'''(function(){
  var o = {};
  window.v318.resetState(); window.v318.setTier('premium'); window.v318.setRoute('SPEAKER',{});
  /* A) 9초 무음 뒤 말 시작 → 말 도중(dB -30) 대기 진입 안 함 */
  __st.dialogOn = true; __st.earOn = false;
  window.v318.setNow(1000); window.v318.tick();
  window.v318.setNow(10000); window.v318.tick();
  o.p9 = window.v318.isPaused();
  window.__fire('micLevelDb', { db:-30, src:'phone' });
  o.vAt = window.v318.voiceAt();
  /* 말하는 중(음성 500ms 뒤) — 대기로 안 떨어지고 lastActivityAt 이 갱신됨 */
  window.v318.setNow(10500); window.v318.tick();
  o.p105 = window.v318.isPaused();
  /* v341: 소리만(-30dB)으로는 대기 시계를 3초 넘게 못 미룬다 → 1000+10000=11000 에 대기 */
  window.v318.setNow(10999); window.v318.tick(); o.p20499 = window.v318.isPaused();
  window.v318.setNow(11001); window.v318.tick(); o.p20501 = window.v318.isPaused();
  /* B) 낮은 배경 소음(-70dB)은 활동으로 치지 않는다 → 1000+10000=11000 에 대기 */
  window.v318.resetState(); __st.dialogOn = true; __st.earOn = false;
  window.v318.setNow(1000); window.v318.tick();
  window.__fire('micLevelDb', { db:-70, src:'phone' });
  window.v318.setNow(10999); window.v318.tick(); o.n10999 = window.v318.isPaused();
  window.v318.setNow(11001); window.v318.tick(); o.n11001 = window.v318.isPaused();
  /* C) speechStart 신호 → 즉시 활동 갱신: 9초 시점(10000) 신호 → 10.5초에도 안 떨어짐 · 20000 뒤 대기 */
  window.v318.resetState(); __st.dialogOn = true; __st.earOn = false;
  window.v318.setNow(1000); window.v318.tick();
  window.v318.setNow(10000); window.__fire('speechStart', {});
  window.v318.setNow(10500); window.v318.tick(); o.s10500 = window.v318.isPaused();
  window.v318.setNow(20499); window.v318.tick(); o.s19999 = window.v318.isPaused();
  window.v318.setNow(20501); window.v318.tick(); o.s20001 = window.v318.isPaused();
  /* D) 핸즈프리(earOn) — 임계치 -50: -46dB 도 음성으로 인정 · 10500 시점 대기 아님 */
  window.v318.resetState(); __st.dialogOn = false; __st.earOn = true;
  window.v318.setNow(1000); window.v318.tick();
  window.__fire('micLevelDb', { db:-46, src:'phone' });
  o.noteEar = window.v318.voiceAt();
  window.v318.setNow(10500); window.v318.tick(); o.e10500 = window.v318.isPaused();
  /* E) 자동모드 임계치 -42: -46dB 는 무시 */
  window.v318.resetState(); __st.dialogOn = true; __st.earOn = false;
  window.v318.setNow(1000); window.v318.tick();
  window.__fire('micLevelDb', { db:-46, src:'phone' });
  o.noteAuto = window.v318.voiceAt();
  /* F) native silencePause 도 최근 음성 1.5초 안이면 보류 */
  window.v318.resetState(); __st.dialogOn = true; __st.earOn = false;
  window.v318.setNow(1000); window.v318.tick();
  window.v318.setNow(5000); window.__fire('speechStart', {});   /* v341: 실제 말만 보류(소리 크기만으로는 상한 3초) */
  window.v318.setNow(6000); window.__fire('silencePause', {});
  o.spHold = window.v318.isPaused();
  window.v318.setNow(9000); window.__fire('silencePause', {});
  o.spFire = window.v318.isPaused();
  return JSON.stringify(o);
})()'''))
check('quickjs: 9초 무음 뒤 소리(-30dB)만 → 10.5초 미진입 · v341 소음 보류 상한 3초 → 11초(11001)에 대기',
      r4['p9'] is False and r4['p105'] is False and r4['vAt'] == 10000
      and r4['p20499'] is False and r4['p20501'] is True, str(r4))
check('quickjs: 배경 소음(-70dB)은 무시 → 11001ms 에 대기 · speechStart 신호는 활동으로 인정(10.5초 미진입 · 20501 대기)',
      r4['n10999'] is False and r4['n11001'] is True
      and r4['s10500'] is False and r4['s19999'] is False and r4['s20001'] is True, str(r4))
check('quickjs: 모드별 임계치 — 핸즈프리 -46dB 인정(10500 미진입) · 자동모드 -46dB 무시 · silencePause 최근 음성 1.5초면 보류, 3초 뒤 발동',
      r4['noteEar'] == 1000 and r4['e10500'] is False and r4['noteAuto'] == 0
      and r4['spHold'] is False and r4['spFire'] is True, str(r4))

print('\n=== v336 checks: %d개 · PASS %d · FAIL %d ===' % (checks[0], checks[0] - len(fails), len(fails)))
if fails:
    print('FAIL 목록:', ', '.join(fails[:15]))
    sys.exit(1)
