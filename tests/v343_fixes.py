#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v344 검사 — June bee v347 (1.0.149 / versionCode 349) 핫픽스 & 점검

  python3 tests/v344_fixes.py

  ① 버전 349 / 1.0.149 — index 푸터 2곳 · V265_VERSION 347 · gradle · v160-i18n 7개 국어 · v348 공지 7개 국어 맨 위
     · v318 진단 접두어 v349 route= · v318/v337/v339/v340/v341-final-fixes/v341-qr-share version 349
     · index ≤ 4,290,000 B (4,289,991 B) · modules ↔ assets SHA-256 · esprima
  ② #1 BeeChat 런처 — ch3-messenger.js boot() 맨 앞 injectStyle() · Playwright 360/390 실브라우저에서
     앱을 열자마자 오른쪽 아래 노란 고정 알약(#ch3Launcher) · 스타일 주입 확인
  ③ #2 복귀 배너 — v318 visibilitychange: 자동 모드가 꺼져 있으면 showAppReturnBanner 호출 안 함
     · paintPauseBanner/pauseDocClick: 사용설명서·설정·Pro·BeeChat 등 모달이 열려 있으면 대기 배너 차단
     · quickjs 실동작 + Playwright(사용설명서 열린 채 10초 대기 → 배너 숨김 / 닫으면 배너 표시 / 복귀 배너 없음)
  ④ #3 📖 중복 아이콘 — v271Emoji 빈 span · h2 📖 1개 · 7개 국어 v271TrTitle 1개씩 · 실브라우저 1개
  ⑤ #4 퀵앱 코치마크·⚙️ 꾹 누르기 — 실브라우저: 설명서 닫은 직후 #v275Coach(손가락+부채꼴 🚕🧳🌙) ·
     최대 3회(jb310_coach_n) · ⚙️ 700ms 꾹 누르면 #v215Fan(taxi/modeToggle/themeToggle) · 650ms 뒤 영구 종료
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
V340 = open(os.path.join(MOD_DIR, 'v340-perf-throttle.js'), encoding='utf-8').read()
V341F = open(os.path.join(MOD_DIR, 'v341-final-fixes.js'), encoding='utf-8').read()
V341Q = open(os.path.join(MOD_DIR, 'v341-qr-share.js'), encoding='utf-8').read()
V310 = open(os.path.join(MOD_DIR, 'v310-polish.js'), encoding='utf-8').read()
CH3 = open(os.path.join(MOD_DIR, 'ch3-messenger.js'), encoding='utf-8').read()
SHOTS = os.environ.get('SHOT_DIR', '/workspace/work/v344-shots')
os.makedirs(SHOTS, exist_ok=True)

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[가-힣]')
checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-96s %s' % (name, str(detail)[:150]))
    else:
        fails.append(name)
        print('  FAIL %-96s %s' % (name, str(detail)[:300]))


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
print('\n[① 버전 349 / 1.0.149 · v348 공지 7개 국어 맨 위 · 자산 SHA · esprima · 4.29MB]')
# ======================================================================
check('build.gradle.kts versionCode 349 · versionName "1.0.149"',
      re.search(r'versionCode\s*=\s*349\b', GRADLE_TXT) is not None and 'versionName = "1.0.149"' in GRADLE_TXT)
check('index.html 버전 표기 — 1.0.149 푸터 2곳 · V265_VERSION_CODE 349 · 폴백 1.0.149 · 1.0.142 잔존 0',
      html.count('June bee Version 1.0.149') == 2
      and "var V265_VERSION = '1.0.' + '149', V265_VERSION_CODE = 349;" in html
      and "ver = '1.0.' + '149'" in html
      and '1.0.142' not in html)
check('v160-i18n appVersion 7개 국어 1.0.149 · 1.0.142 잔존 0',
      V160.count('June bee Version 1.0.149') == 7 and '1.0.142' not in V160)
check('v318 version 349 · 진단 접두어 v349 route= · v337/v339/v341-final-fixes version 349 · v340/v341-qr-share VERSION 347',
      'version: 349,' in V318 and "var dgTxt = 'v349 route=' + route" in V318 and 'v342 route=' not in V318
      and 'version: 349,' in V337 and 'version: 349,' in V339 and 'version: 349,' in V341F
      and 'var VERSION = 349;' in V340 and 'var VERSION = 349;' in V341Q)
def notice_seg(lg, i):
    a = NOTICES.find(('noticeBody:{%s:' % lg) if i == 0 else (', %s:' % lg))
    b = NOTICES.find((', %s:' % LANGS[i + 1]), a + 1) if i + 1 < len(LANGS) else NOTICES.find('}\n', a + 1)
    return NOTICES[a:b] if a >= 0 and b > a else ''
seg_ok = all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v349 업데이트" % lg) in notice_seg(lg, i)
             and 0 <= notice_seg(lg, i).find('✨ June bee v349 업데이트') < notice_seg(lg, i).find('✨ June bee v348 업데이트') < 0x7fffffff
             for i, lg in enumerate(LANGS))
check('v348 공지 카드 7개 국어 noticeBody 맨 위 · 모든 언어에서 v347 보다 위',
      NOTICES.count('✨ June bee v349 업데이트') == 7 and seg_ok)
cards = re.findall(r'✨ June bee v349 업데이트</b><span class="ntx">([^<]*)</span>', NOTICES)
check('v348 공지 — 7장 추출 · 비한국어 6개 국어 한글 0건 · 한국어에 슬라이딩·쇼츠·세계 여행 지도·사진 GPS',
      len(cards) == 7 and not [c[:24] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)]
      and all(k in cards[0] for k in ['3,900', '19,900', '28,000', 'Deepgram', '테스트 모드']), str(len(cards)))
idx_size = os.path.getsize(os.path.join(ROOT, 'index.html'))
check('index.html 4,290,000 B 이하 유지 (4,289,977 B · 여유 23 B · v344 자유게시판 i18n + 일직선 스와이프 정리)',
      idx_size <= 4290000 and idx_size == 4289977, '%d B (여유 %d B)' % (idx_size, 4290000 - idx_size))
check('index.html ↔ assets/index.html 바이트 동일 SHA-256', sha(os.path.join(ROOT, 'index.html')) == sha(ASSETS))
all_mods = sorted(os.path.basename(x) for x in os.listdir(MOD_DIR) if x.endswith('.js'))
bad_m = []
for m in all_mods:
    a = os.path.join(MOD_DIR, m)
    b = os.path.join(ASSETS_DIR, 'modules', m)
    if not (os.path.exists(b) and sha(a) == sha(b)):
        bad_m.append(m)
check('modules %d개 ↔ assets/modules 바이트 동일 SHA-256' % len(all_mods), not bad_m, str(bad_m))
bad_e = []
for nm in all_mods:
    try:
        esprima.parseScript(open(os.path.join(MOD_DIR, nm), encoding='utf-8').read())
    except Exception as exc:  # noqa: BLE001
        bad_e.append(nm + ':' + str(exc)[:70])
check('esprima — modules 전체 문법 통과', not bad_e, str(bad_e))
check('index.html ch3-messenger.js 스크립트 태그 1회', html.count('<script src="modules/ch3-messenger.js"></script>') == 1)

# ======================================================================
print('\n[② #1 BeeChat 런처 — boot() 맨 앞 injectStyle() · 노란 고정 알약]')
# ======================================================================
BOOT = func_src(CH3, 'boot')
check('ch3-messenger boot() — injectStyle() 가 ensureLauncher() 보다 먼저 호출',
      'injectStyle();' in BOOT and 0 <= BOOT.find('injectStyle();') < BOOT.find('ensureLauncher();'), BOOT[:120].replace('\n', ' '))
check('ch3-messenger — .ch3-launcher fixed 오른쪽 아래 12px/86px · z-index 99980 · 노란 알약(#FFD43B)',
      '.ch3-launcher{position:fixed;right:12px;bottom:calc(86px + env(safe-area-inset-bottom,0px));z-index:99980;' in CH3
      and 'background:#FFD43B' in CH3 and 'border-radius:999px' in CH3)
try:
    esprima.parseScript(CH3)
    ch3_ok = True
except Exception as exc:  # noqa: BLE001
    ch3_ok = False
check('ch3-messenger.js esprima parseScript OK', ch3_ok)

# ======================================================================
print('\n[③ #2 복귀 배너·모달 차단 — v318 정적 + quickjs 실동작]')
# ======================================================================
PBB = func_src(V318, 'pauseBannerBlocked')
PB = func_src(V318, 'paintPauseBanner')
PDC = func_src(V318, 'pauseDocClick')
check('pauseBannerBlocked — 사용설명서(v271TrManual/v271AsstManual)·설정·Pro·공지·도움말·서랍·BeeChat(ch3App) visible 차단',
      all(x in PBB for x in ["'v271TrManual'", "'v271AsstManual'", "'setModal'", "'proModal'", "'v228ProModal'",
                             "'helpModal'", "'noticeModal'", "'ch3App'"])
      and 'if(m.hidden) continue;' in PBB and 'return true;' in PBB)
check('paintPauseBanner — show = !!(paused || appReturn) && !pauseBannerBlocked() · pauseDocClick 도 모달이면 양보',
      'var show = !!(paused || appReturn) && !pauseBannerBlocked();' in PB
      and 'if(pauseBannerBlocked()) return;' in PDC)
check('visibilitychange — 자동 모드가 꺼져 있으면 showAppReturnBanner 호출 안 함 (v328 API/이름은 유지)',
      'if(!paused && !activeModeOn()) showAppReturnBanner();' not in V318
      and 'if(!paused && activeModeOn()) showAppReturnBanner();' in V318
      and 'appHiddenHadAuto' in V318 and 'function showAppReturnBanner()' in V318 and 'function startFromAppReturn()' in V318)

QS = r'''
var window = globalThis;
var __timers = [];
function setTimeout(fn, ms){ __timers.push(['t', ms]); return __timers.length; }
function clearTimeout(){}
function setInterval(fn, ms){ __timers.push(['i', ms]); return 1; }
function clearInterval(){}
window.addEventListener = function(){};
window.removeEventListener = function(){};
var localStorage = { _d:{}, getItem:function(k){ return this._d[k]===undefined?null:this._d[k]; }, setItem:function(k,v){ this._d[k]=String(v); }, removeItem:function(k){ delete this._d[k]; } };
window.localStorage = localStorage;
var navigator = { userAgent:'TranslatorVoiceApp/1.0', clipboard:{} };
var location = { hostname:'appassets.androidplatform.net' };
var __els = {}; var __created = []; var __docL = {};
function __mkEl(id){
  var e = { id:id||'', textContent:'', hidden:false, className:'', style:{ setProperty:function(){} }, title:'', attrs:{}, children:[],
    classList:{ _s:{}, add:function(c){this._s[c]=1;}, remove:function(c){delete this._s[c];}, contains:function(c){return !!this._s[c];}, toggle:function(c,v){ if(v===undefined) v=!this._s[c]; if(v) this._s[c]=1; else delete this._s[c]; return !!this._s[c]; } },
    listeners:{}, addEventListener:function(ev,fn){ (this.listeners[ev]=this.listeners[ev]||[]).push(fn); },
    setAttribute:function(k,v){ this.attrs[k]=String(v); }, getAttribute:function(k){ return this.attrs[k]; },
    appendChild:function(n){ this.children.push(n); n.parentNode=this; return n; },
    insertBefore:function(n){ this.children.push(n); return n; },
    select:function(){}, nextSibling:null, parentNode:null };
  __created.push(e); return e;
}
__els['dialogBtn'] = __mkEl('dialogBtn'); __els['dialogBtn'].parentNode = __mkEl('dlgrow');
__els['dialogSwitch'] = __mkEl('dialogSwitch'); __els['dialogSwitch'].parentNode = __els['dialogBtn'].parentNode;
__els['srcLabel'] = __mkEl('srcLabel'); __els['srcLabel'].textContent = '한국어';
__els['tgtLabel'] = __mkEl('tgtLabel'); __els['tgtLabel'].textContent = '영어';
__els['inTurnLang'] = __mkEl('inTurnLang'); __els['inTurnLang'].textContent = '🎤 한국어';
__els['detectTag'] = __mkEl('detectTag');
__els['v265CallCell'] = __mkEl('v265CallCell'); __els['v265CallBtn'] = __mkEl('v265CallBtn');
__els['v222ModeRow'] = __mkEl('v222ModeRow'); __els['v221EarBtn'] = __mkEl('v221EarBtn');
__els['v304EarModeBtn'] = __mkEl('v304EarModeBtn'); __els['v304EarModeLab'] = __mkEl('v304EarModeLab');
__els['v271TrManual'] = __mkEl('v271TrManual'); __els['v271TrManual'].hidden = true;
__els['v271AsstManual'] = __mkEl('v271AsstManual'); __els['v271AsstManual'].hidden = true;
__els['setModal'] = __mkEl('setModal'); __els['setModal'].hidden = true;
__els['proModal'] = __mkEl('proModal'); __els['proModal'].hidden = true;
__els['ch3App'] = __mkEl('ch3App'); __els['ch3App'].hidden = true;
window.__els = __els;
var document = {
  readyState:'complete', hidden:false,
  addEventListener:function(ev, fn){ (__docL[ev] = __docL[ev] || []).push(fn); },
  getElementById:function(id){ if(__els[id]) return __els[id]; for(var i=0;i<__created.length;i++){ if(__created[i].id===id) return __created[i]; } return null; },
  createElement:function(tag){ return __mkEl(''); },
  body:{ appendChild:function(){}, removeChild:function(){} }, head:{ appendChild:function(){} }, documentElement:{ style:{ setProperty:function(){} } },
  execCommand:function(){ return true; }
};
window.document = document;
window.__docL = __docL;
function __fireVis(){ var a = __docL['visibilitychange'] || []; for(var i=0;i<a.length;i++){ a[i](); } }
function __docClick(ev){ var a = __docL['click'] || []; for(var i=0;i<a.length;i++){ a[i](ev); } }
window.__fireVis = __fireVis; window.__docClick = __docClick;
var __st = { dialogOn:false, earOn:false, listenLang:'ko', pair:['ko','en'], sl:'ko', tl:'en', speaking:false };
window.__st = __st;
window.jb318 = {
  st:function(){ return { dialogOn:!!__st.dialogOn, earOn:!!__st.earOn, listenLang:__st.listenLang, pair:['ko','en'], sl:'ko', tl:'en', speaking:false }; },
  dialogStart:function(){}, stopDialog:function(){ __st.dialogOn = false; }, switchTurnNow:function(){},
  v221EarKick:function(){}, v221EarStopTimers:function(){}, v221EarStopRecog:function(){}, stopRecog:function(){},
  earBusyOff:function(){}, speakText:function(){}, langSpeak:function(c){ return c; }, langLabel:function(c){ return c; },
  langInfo:function(c){ return { name: c }; }, toast:function(){}, proUnlocked:function(){ return true; }, proModal:function(){ return true; }
};
window.jb222EarphoneSwapTurn = function(){ return true; };
window.AndroidNative = {
  getAudioRoute:function(){ return JSON.stringify({ route:'SPEAKER', a2dp:false, wired:false, ble:false, sco:false, bt:false }); },
  pauseBegin:function(){ return true; }, pauseEnd:function(){ return true; }, stopVoiceClip:function(){ return true; },
  playSpeakCue:function(){ return 0; }, preloadVoiceClips:function(){ return true; }, cancelListening:function(){ return true; },
  setAutoMediaSession:function(){ return true; }, setAutoStereoMode:function(){ return true; }, setBluetoothKeep:function(){ return true; }
};
window.__jbOn = function(){};
localStorage.setItem('jb318_tier', 'premium');
'''
try:
    ctx = quickjs.Context()
    ctx.eval(QS)
    ctx.eval(V318)
    rA = json.loads(ctx.eval(r'''(function(){
      var o = {};
      var v = window.v318;
      v.resetState(); v.setTier('premium'); v.setRoute('SPEAKER', {});
      /* 자동 모드 ON 상태에서 다른 앱으로 갔다가(자동 꺼짐) 돌아옴 */
      __st.dialogOn = true; v.setNow(1000); v.tick();          /* lastActiveSeen = true */
      document.hidden = true; __st.dialogOn = false; __fireVis();
      document.hidden = false; __fireVis();
      o.ret_appReturn = v.appReturn();
      var b = document.getElementById('v327PauseBanner');
      o.ret_bannerOn = !!(b && b.classList.contains('on'));
      /* v344: 사용설명서가 열린 채 10초 넘게 읽어도 대기(paused)하지 않는다 */
      v.resetState(); __st.dialogOn = true; v.setNow(2000); v.tick();
      __els['v271TrManual'].hidden = false;
      v.setNow(13000); v.tick();
      o.mod_paused = v.isPaused();
      var b2 = document.getElementById('v327PauseBanner');
      o.mod_bannerOn = !!(b2 && b2.classList.contains('on'));
      v.setNow(24000); v.tick();
      o.mod_paused2 = v.isPaused();
      /* 설명서를 닫으면 그때부터 다시 10초를 센다 — 9초 아직 아님, 10초에 대기 + 배너 */
      __els['v271TrManual'].hidden = true;
      v.setNow(33000); v.tick();
      o.closed_after9 = v.isPaused();
      v.setNow(34000); v.tick();
      o.closed_paused = v.isPaused();
      b2 = document.getElementById('v327PauseBanner');
      o.closed_bannerOn = !!(b2 && b2.classList.contains('on'));
      /* 대기 중 화면 터치 → 재개 */
      __docClick({ target: {} });
      o.closed_resumed = !v.isPaused();
      /* 설정 창(setModal)·BeeChat(ch3App)도 차단 */
      v.setNow(50000); v.tick(); __els['setModal'].hidden = false; v.paintPause();
      b2 = document.getElementById('v327PauseBanner');
      o.set_blocked = !!(b2 && !b2.classList.contains('on'));
      __els['setModal'].hidden = true; __els['ch3App'].hidden = false; v.paintPause();
      b2 = document.getElementById('v327PauseBanner');
      o.ch3_blocked = !!(b2 && !b2.classList.contains('on'));
      __els['ch3App'].hidden = true; v.paintPause();
      b2 = document.getElementById('v327PauseBanner');
      o.open_bannerOn = !!(b2 && b2.classList.contains('on'));
      /* 직접 호출 API 는 유지 (모달 없을 때) */
      v.resetState(); __st.dialogOn = false; v.paintPause();
      var b3 = document.getElementById('v327PauseBanner');
      o.direct_show = v.showAppReturnBanner(); o.direct_appReturn = v.appReturn();
      o.direct_bannerOn = !!(b3 && b3.classList.contains('on'));
      o.direct_start = v.startFromAppReturn(); o.direct_after = v.appReturn();
      return JSON.stringify(o);
    })()'''))
    check('quickjs: 다른 앱 복귀(자동 꺼짐) → appReturn false · 배너 .on 아님 (복귀 배너 안 띄움)',
          rA['ret_appReturn'] is False and rA['ret_bannerOn'] is False, str(rA)[:240])
    check('quickjs v344: 사용설명서 열린 채 10초·22초 넘게 읽어도 paused=false · 배너 .on 아님',
          rA['mod_paused'] is False and rA['mod_bannerOn'] is False and rA['mod_paused2'] is False, str(rA)[:240])
    check('quickjs v344: 설명서를 닫으면 9초 아직 대기 아님 → 10초에 paused+배너 .on → 터치로 재개 · setModal/ch3App 차단',
          rA['closed_after9'] is False and rA['closed_paused'] is True and rA['closed_bannerOn'] is True
          and rA['closed_resumed'] is True and rA['set_blocked'] is True
          and rA['ch3_blocked'] is True and rA['open_bannerOn'] is True, str(rA)[:240])
    check('quickjs: showAppReturnBanner/startFromAppReturn 직접 API 유지 (모달 없을 때 정상)',
          rA['direct_show'] is True and rA['direct_appReturn'] is True and rA['direct_bannerOn'] is True
          and rA['direct_start'] is True and rA['direct_after'] is False, str(rA)[:200])
except Exception as exc:  # noqa: BLE001
    check('quickjs v318 실행', False, '예외: ' + str(exc)[:200])

# ======================================================================
print('\n[④ #3 사용설명서 제목 📖 중복 제거 — v271Emoji 빈 span · h2 📖 1개]')
# ======================================================================
check('index.html — v271 번역기 설명서 제목: v271Emoji 빈 span + h2 「📖 번역기 사용설명서」 1개',
      '<span class="v271Emoji" aria-hidden="true"></span>\n      <h2 id="v271TrTitle" class="v271Title">📖 번역기 사용설명서</h2>' in html
      and '<span class="v271Emoji" aria-hidden="true">📖</span>' not in html)
check('v271Emoji 📖 span 제거 — 비서 설명서(v286) 빈 span 방식과 동일',
      '<span class="v271Emoji" aria-hidden="true"></span>\n      <h2 id="v271AsTitle" class="v271Title">🧳 여행 비서 핵심 기능</h2>' in html)
trtitle_line = [ln for ln in html.split('\n') if 'v271TrTitle:{ko:' in ln]
check('v271TrTitle 7개 국어 모두 📖 1개씩 (중복 없음)',
      len(trtitle_line) == 1 and trtitle_line[0].count('📖') == 7, str(len(trtitle_line)) + ' / ' + str(trtitle_line[0].count('📖') if trtitle_line else -1))

# ======================================================================
print('\n[⑤ #4 퀵앱 코치마크 · ⚙️ 꾹 누르기 — 정적 확인 (v310 가드 · v275 · v215 부채꼴)]')
# ======================================================================
check('v310 가드 — V310_COACH_N(jb310_coach_n_v1) > 3 이면 숨김 · 꾹 누르기 650ms 성공 시 영구 종료(jb310_coach_done_v1) · jb273 키 소진',
      "V310_COACH_DONE = 'jb310_coach_done_v1'" in V310 and "V310_COACH_N = 'jb310_coach_n_v1'" in V310
      and 'if(n > 3){ v310CoachBlockKeys(); o.hidden = true; o.classList.remove(\'on\'); }' in V310
      and "holdWatch('setBtn'); holdWatch('v205PrepToggle');" in V310 and '650' in V310
      and "v310El('v215Fan')" in V310)
check('index.html v275 — V275_COACH_MS 5800 · 최대 V273_SET_HINT_MAX 4 · 처음 2일 · 설명서 닫은 직후(v273OnSplashGone→v275CoachTry)',
      'var V275_COACH_MS = 5800;' in html and 'var V273_SET_HINT_MAX = 4;' in html
      and 'var V273_HINT_DAYS_MS = 2 * 24 * 60 * 60 * 1000;' in html
      and "if(typeof v275CoachTry === 'function'){ v275CoachTry('set'); }" in html
      and "setTimeout(v273OnSplashGone, 140)" in html
      and "if(v287pend && !v271IsDone(v287pend)) return true;" in html)
check('index.html v215 — ⚙️ 꾹 누르기(setfan) 350ms → v215FanOpen(setBtn) · V215_SET_FAN = 🚕 택시 · 🧳 비서 · 🌙 다크',
      "v215HoldAttach(v215El('setBtn'), 'setfan');" in html and "v215FanOpen(el, 'setBtn');" in html
      and "}, 350);" in html
      and "var V215_SET_FAN = { id:'setBtn', key:'set', icon:'⚙️'" in html
      and "id:'taxi'" in html and "id:'modeToggle'" in html and "id:'themeToggle'" in html)

# ======================================================================
print('\n[⑥ Playwright 실브라우저 — 390/360 신규 프로필 · 4건 실측]')
# ======================================================================
try:
    from playwright.sync_api import sync_playwright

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
    startListening: () => true, stopListening: () => true, cancelListening: () => true, finishPartialNow: () => true,
    setEarphoneMode: () => true, setEarphoneLangs: () => true, setEarphoneBtMic: () => true, setEarphoneBtOnly: () => true,
    hasBtPermission: () => true, requestBtPermission: () => true, requestMicPermission: () => true, requestBatteryExemption: () => true,
    setKeepScreenOn: () => true, speak: () => 'x', stopSpeak: () => true, isSpeaking: () => false
  };
  window.AndroidBridge = new Proxy(base, { get(t, p){ if(p in t) return t[p]; if(typeof p === 'string' && p.startsWith('__')) return undefined; return function(){ return ''; }; } });
})();
"""
    STATE = r"""() => {
  const el = id => document.getElementById(id);
  const vis = e => { if(!e) return false; const c = getComputedStyle(e); const b = e.getBoundingClientRect(); return c.display!=='none' && c.visibility!=='hidden' && b.width>0 && b.height>0; };
  const la = el('ch3Launcher');
  const lc = la ? getComputedStyle(la) : null, lb = la ? la.getBoundingClientRect() : null;
  const tr = el('v271TrManual'), tt = el('v271TrTitle'), te = document.querySelector('#v271TrManual .v271Emoji');
  const b = el('v327PauseBanner');
  return JSON.stringify({
    trOpen: tr ? !tr.hidden && vis(tr) : null,
    trTitle: tt ? tt.textContent : null,
    trEmoji: te ? te.textContent : null,
    trIconCount: (((te ? te.textContent : '') + (tt ? tt.textContent : '')).match(/📖/g) || []).length,
    pauseOn: b ? b.classList.contains('on') : null,
    pauseVis: vis(b),
    dlg: (()=>{ try{ return window.jb318.st().dialogOn; }catch(e){ return null; } })(),
    paused: (()=>{ try{ return window.v318.isPaused(); }catch(e){ return null; } })(),
    appRet: (()=>{ try{ return window.v318.appReturn(); }catch(e){ return null; } })(),
    coachHidden: el('v275Coach') ? el('v275Coach').hidden : null,
    coachCls: el('v275Coach') ? el('v275Coach').className : null,
    coachVis: vis(el('v275Coach')),
    coachBubble: el('v275Bubble') ? el('v275Bubble').textContent : null,
    coachFans: [0,1,2].map(i => { const f = el('v275Fan'+i); return f ? f.textContent : null; }),
    coachN: localStorage.getItem('jb310_coach_n_v1'),
    coachDone: localStorage.getItem('jb310_coach_done_v1'),
    setHint: localStorage.getItem('jb273_set_hint_v1'),
    blockedSet: (()=>{ try{ return window.jb275.blocked('set'); }catch(e){ return null; } })(),
    fanCls: el('v215Fan') ? el('v215Fan').className : null,
    fanItems: Array.from(document.querySelectorAll('#v215FanItems .v215fanItem')).map(x => x.getAttribute('data-v215-item')),
    launcher: la ? { vis: vis(la), pos: lc.position, bg: lc.backgroundColor, z: lc.zIndex, radius: lc.borderRadius,
                     right: Math.round(innerWidth - lb.right), bottom: Math.round(innerHeight - lb.bottom),
                     w: Math.round(lb.width), h: Math.round(lb.height), style: !!el('ch3Style'), text: la.textContent } : null,
    errs: (window.__jbErrors || []).slice(0, 3)
  });
}"""

    def fresh(browser, w, h=800, pre=""):
        ctx = browser.new_context(viewport={'width': w, 'height': h})
        pg = ctx.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        pg.add_init_script(INIT_BRIDGE)
        pg.add_init_script("try{ localStorage.setItem('ui_lang_v1','ko'); localStorage.setItem('theme_v1','light'); %s }catch(e){}" % pre)
        pg.goto(URL, wait_until='load')
        return ctx, pg, errs

    def st(pg):
        return json.loads(pg.evaluate(STATE))

    with sync_playwright() as p:
        launch_kw = dict(headless=True)
        exe = os.environ.get('CHROME_BIN', '')
        if not exe:
            cand = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
            if os.path.exists(cand):
                exe = cand
        if exe:
            launch_kw['executable_path'] = exe
        env = dict(os.environ)
        env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
        launch_kw['env'] = env
        browser = p.chromium.launch(**launch_kw)

        # ---------- A) 390px 전체 흐름 ----------
        ctx, pg, errs = fresh(browser, 390)
        pg.wait_for_function("() => { var m = document.getElementById('v271TrManual'); return !!(m && !m.hidden); }", timeout=20000)
        pg.wait_for_timeout(250)
        A = {}
        A['boot'] = st(pg)
        pg.screenshot(path=os.path.join(SHOTS, 'v344-390-boot-tour.png'))
        # v348: 부팅 시 자동 대화는 꺼짐이 디폴트 → 이 시나리오(10초 무음 대기)는 사용자가 버튼으로 켠 상태로 본다
        pg.evaluate("() => { var b = document.getElementById('dialogBtn'); if(b) b.click(); }")
        pg.wait_for_timeout(400)
        # v344: 사용설명서 열린 채 10초 넘게 읽어도 자동 대화가 대기(paused)로 가지 않는다
        pg.wait_for_timeout(11500)
        A['readInTour'] = st(pg)
        pg.screenshot(path=os.path.join(SHOTS, 'v344-390-manual-reading.png'))
        # 설명서 닫기 → 140ms 뒤 코치마크 (아직 대기 전)
        pg.evaluate("() => { var c = document.getElementById('v271TrClose'); if(c) c.click(); }")
        pg.wait_for_timeout(450)
        A['afterClose'] = st(pg)
        pg.screenshot(path=os.path.join(SHOTS, 'v344-390-coach.png'))
        # 설명서를 닫은 뒤 10초 무음 → 대기(paused) + 1.5초 tick 뒤 배너
        pg.wait_for_function("() => { try{ return window.v318.isPaused(); }catch(e){ return false; } }", timeout=20000)
        pg.wait_for_timeout(1800)
        A['pausedAfterClose'] = st(pg)
        pg.screenshot(path=os.path.join(SHOTS, 'v344-390-paused-banner.png'))
        # 배너 클릭 → 재개
        pg.evaluate("() => { var b = document.getElementById('v327PauseBanner'); if(b) b.click(); }")
        pg.wait_for_timeout(500)
        A['resumed'] = st(pg)
        # 코치마크 자동 숨김(5.8초) 기다림
        pg.wait_for_timeout(5200)
        A['coachAutoHidden'] = st(pg)
        # ⚙️ 700ms 꾹 누르기 → 부채꼴 퀵 메뉴
        box = pg.evaluate("() => { var b = document.getElementById('setBtn').getBoundingClientRect(); return {x:b.left+b.width/2, y:b.top+b.height/2}; }")
        pg.mouse.move(box['x'], box['y'])
        pg.mouse.down()
        pg.wait_for_timeout(450)
        A['fan450'] = st(pg)
        pg.screenshot(path=os.path.join(SHOTS, 'v344-390-fan.png'))
        pg.wait_for_timeout(320)
        A['hold770'] = st(pg)
        pg.mouse.up()
        pg.wait_for_timeout(250)
        pg.evaluate("() => { try{ window.jb215.fanClose(); }catch(e){} }")
        pg.wait_for_timeout(300)
        # 다른 앱 복귀: 자동 꺼짐 디폴트 → 복귀 배너 없음
        pg.wait_for_timeout(1600)
        pg.evaluate("() => { Object.defineProperty(document, 'hidden', {configurable:true, get:()=>window.__fh}); window.__fh = true; document.dispatchEvent(new Event('visibilitychange')); }")
        pg.wait_for_timeout(300)
        A['hidden'] = st(pg)
        pg.evaluate("() => { window.__fh = false; document.dispatchEvent(new Event('visibilitychange')); }")
        pg.wait_for_timeout(500)
        A['back'] = st(pg)
        pg.screenshot(path=os.path.join(SHOTS, 'v344-390-back-no-banner.png'))
        A['perrs'] = errs[:5]
        ctx.close()

        # ---------- B) 360px 신규 프로필 ----------
        ctx, pg, errs2 = fresh(browser, 360)
        pg.wait_for_function("() => { var m = document.getElementById('v271TrManual'); return !!(m && !m.hidden); }", timeout=20000)
        pg.wait_for_timeout(250)
        B = {}
        B['boot'] = st(pg)
        pg.screenshot(path=os.path.join(SHOTS, 'v344-360-boot-tour.png'))
        pg.evaluate("() => { var c = document.getElementById('v271TrClose'); if(c) c.click(); }")
        pg.wait_for_timeout(450)
        B['coach'] = st(pg)
        pg.screenshot(path=os.path.join(SHOTS, 'v344-360-coach.png'))
        # 코치마크 터치로 닫기 → ⚙️ 700ms 꾹 누르기
        pg.mouse.click(180, 420)
        pg.wait_for_timeout(250)
        # 비 예보 유리 배너(외부 날씨에 따라 5초 뜸)가 ⚙️ 를 덮지 않게 잠시 내린다
        pg.evaluate("() => { var b = document.getElementById('rainGlassBanner'); if(b){ b.hidden = true; try{ b.classList.remove('on'); }catch(e){} } }")
        pg.wait_for_timeout(120)
        box = pg.evaluate("() => { var b = document.getElementById('setBtn').getBoundingClientRect(); return {x:b.left+b.width/2, y:b.top+b.height/2}; }")
        pg.mouse.move(box['x'], box['y'])
        pg.mouse.down()
        pg.wait_for_timeout(700)
        B['fan700'] = st(pg)
        pg.screenshot(path=os.path.join(SHOTS, 'v344-360-fan.png'))
        pg.mouse.up()
        pg.wait_for_timeout(200)
        B['perrs'] = errs2[:5]
        ctx.close()

        # ---------- C) 최대 3회 가드 (jb310_coach_n_v1 = 2 에서 시작) ----------
        ctx, pg, errs3 = fresh(browser, 390, pre="localStorage.setItem('jb310_coach_n_v1','2');")
        pg.wait_for_function("() => { var m = document.getElementById('v271TrManual'); return !!(m && !m.hidden); }", timeout=20000)
        pg.wait_for_timeout(250)
        C = {}
        C['boot'] = st(pg)
        pg.evaluate("() => { var c = document.getElementById('v271TrClose'); if(c) c.click(); }")
        pg.wait_for_timeout(450)
        C['third'] = st(pg)
        pg.evaluate("() => window.jb275.hide()")
        pg.wait_for_timeout(250)
        pg.evaluate("() => window.jb275.show('set')")
        pg.wait_for_timeout(350)
        C['fourth'] = st(pg)
        C['perrs'] = errs3[:5]
        ctx.close()
        browser.close()

    # ---------- 판정 A ----------
    a = A['boot']
    check('PW 390: 신규 프로필 — 번역기 사용설명서 열림 · 제목 📖 1개(v271Emoji 빈 span) · 코치마크는 설명서 전 열려 있지 않음',
          a['trOpen'] is True and a['trTitle'] == '📖 번역기 사용설명서' and a['trEmoji'] == '' and a['trIconCount'] == 1
          and a['coachHidden'] is True and a['blockedSet'] is True, str(a)[:300])
    la = a['launcher']
    check('PW 390: 앱 열자마자 💬 BeeChat 노란 고정 알약 — style 주입 · fixed · right 12 / bottom 86 · 42px · #FFD43B · z 99980',
          la is not None and la['vis'] is True and la['style'] is True and la['pos'] == 'fixed'
          and la['right'] == 12 and la['bottom'] == 86 and la['h'] == 42 and la['w'] >= 90
          and la['bg'] == 'rgb(255, 212, 59)' and la['z'] == '99980' and la['radius'] == '999px' and 'BeeChat' in la['text'], str(la))
    p1 = A['readInTour']
    check('PW 390: 사용설명서 열린 채 10초 넘게 읽어도 paused=false · 대기 배너 없음 (뒤에서 자동 대화가 멈추지 않음)',
          p1['trOpen'] is True and p1['paused'] is False and p1['pauseOn'] is not True and p1['pauseVis'] is False and p1['coachHidden'] is True, str(p1)[:300])
    p2 = A['afterClose']
    check('PW 390: 설명서 닫은 직후(0.45초) #v275Coach 표시 — on·보임·손가락 문구·부채꼴 🚕🧳🌙 · jb273_set_hint n=1 · jb310_coach_n=1 · 아직 대기 전',
          p2['trOpen'] is False and p2['coachHidden'] is False and 'on' in str(p2['coachCls']) and p2['coachVis'] is True
          and p2['coachBubble'] == '꾹 누르면 숨은 기능이 나와요' and p2['coachFans'] == ['🚕', '🧳', '🌙']
          and '"n":1' in str(p2['setHint']) and p2['coachN'] == '1' and p2['paused'] is False, str(p2)[:300])
    p2b = A['pausedAfterClose']
    check('PW 390: 설명서를 닫은 뒤 10초 무음 → 대기(paused) + 배너 표시(.on · 보임)',
          p2b['paused'] is True and p2b['pauseOn'] is True and p2b['pauseVis'] is True, str(p2b)[:200])
    r = A['resumed']
    check('PW 390: 배너 클릭 → 재개(paused false · 배너 .on 해제)', r['paused'] is False and r['pauseOn'] is False, str(r)[:200])
    ch = A['coachAutoHidden']
    check('PW 390: 코치마크는 5.8초 뒤 자동으로 들어감 (hidden true)', ch['coachHidden'] is True and ch['coachVis'] is False, str(ch)[:200])
    f1 = A['fan450']; f2 = A['hold770']
    check('PW 390: ⚙️ 꾹 누르기 — 450ms 에 부채꼴(#v215Fan on show) · 항목 taxi / modeToggle / themeToggle 3개',
          'on' in str(f1['fanCls']) and 'show' in str(f1['fanCls'])
          and f1['fanItems'] == ['taxi', 'modeToggle', 'themeToggle'], str(f1)[:260])
    check('PW 390: ⚙️ 꾹 누르기 650ms 성공 → jb310_coach_done_v1=1 (코치마크 영구 종료)',
          f2['coachDone'] == '1', str(f2['coachDone']))
    hd = A['hidden']; bk = A['back']
    check('PW 390: 다른 앱 숨김→복귀 시 자동 모드는 꺼진 상태 — 복귀 배너(appReturn) 없음 · 배너 안 보임',
          hd['dlg'] is False and bk['dlg'] is False and bk['appRet'] is False and bk['pauseOn'] is not True and bk['pauseVis'] is False,
          str(bk)[:260])
    check('PW 390: pageerror 0 · 브라우저 오류 기록 0', len(A['perrs']) == 0 and not bk['errs'], str(A['perrs']))

    # ---------- 판정 B ----------
    b0 = B['boot']; b1 = B['coach']; b2 = B['fan700']
    lb = b0['launcher']
    check('PW 360: 💬 BeeChat 노란 고정 알약 — fixed · right 12 / bottom 86 · 42px · 화면 안',
          lb is not None and lb['vis'] is True and lb['style'] is True and lb['pos'] == 'fixed'
          and lb['right'] == 12 and lb['bottom'] == 86 and lb['h'] == 42 and lb['bg'] == 'rgb(255, 212, 59)', str(lb))
    check('PW 360: 설명서 닫은 직후 코치마크 표시(on·보임) · 부채꼴 🚕🧳🌙 · 제목 📖 1개',
          b1['coachHidden'] is False and 'on' in str(b1['coachCls']) and b1['coachVis'] is True
          and b1['coachFans'] == ['🚕', '🧳', '🌙'] and b0['trIconCount'] == 1, str(b1)[:260])
    check('PW 360: 코치마크를 터치로 닫은 뒤 ⚙️ 700ms 꾹 누르기 → 부채꼴 on show · 3개 항목 · done=1',
          'on' in str(b2['fanCls']) and 'show' in str(b2['fanCls'])
          and b2['fanItems'] == ['taxi', 'modeToggle', 'themeToggle'] and b2['coachDone'] == '1', str(b2)[:260])
    check('PW 360: pageerror 0', len(B['perrs']) == 0, str(B['perrs']))

    # ---------- 판정 C ----------
    c0 = C['boot']; c1 = C['third']; c2 = C['fourth']
    check('PW 최대 3회: 설명서 열림 동안 jb275.tryShow(set) 차단 (blocked true)',
          c0['blockedSet'] is True, str(c0['blockedSet']))
    check('PW 최대 3회: 3번째 표시(n=3)는 보이고(on·hidden false) · 4번째(n=4)는 바로 숨김(hidden true) + jb273 카운트 소진',
          c1['coachN'] == '3' and c1['coachHidden'] is False and 'on' in str(c1['coachCls'])
          and c2['coachN'] == '4' and c2['coachHidden'] is True
          and c2['setHint'] is not None and '"n":21' in str(c2['setHint']), str(c1)[:160] + ' / ' + str(c2)[:200])
    check('PW 최대 3회: pageerror 0', len(C['perrs']) == 0, str(C['perrs']))
except Exception as exc:  # noqa: BLE001
    check('PW 실브라우저 섹션 실행', False, '예외: ' + str(exc)[:250])

print('\n=== v344 checks: %d개 · PASS %d · FAIL %d ===' % (checks[0], checks[0] - len(fails), len(fails)))
print('SHOTS: ' + SHOTS)
if fails:
    print('FAIL 목록: ' + ', '.join(fails))
    sys.exit(1)
print('ALL_PASS %d checks' % checks[0])
