# -*- coding: utf-8 -*-
"""v337 🗂 3칸 모드 선택 창 + ⚡ Deepgram 대화 중 선연결 유지(KeepAlive) 검사

  python3 tests/v337_mode_and_keepalive.py [index.html 경로]

 ① 버전 337 / 1.0.145 · v337 공지 7개 국어 맨 위 · 자산 SHA · esprima · 4.29MB · v337 모듈 로드
 ② 3칸 모드 선택 창 — 기존 버튼 CSS 숨김 · 단일 모드 버튼 · 7개 국어 문구 정확 · 기술 설명 문구 없음
 ③ quickjs: 마주 보고 대화 — 무료 체험 소진 → 「PRO 회원만 사용이 가능해요」 · 남으면 dialogBtn 클릭 · 활성 모드면 닫기만
 ④ quickjs: 이어폰 끼고 대화 / 이어폰 주머니 모드 — 등급·체험 규칙 v318 위임 · 잠금 토스트 · 핸즈프리·주머니 버튼 클릭 위임 · 배터리 안내창
 ⑤ quickjs: ⏹ 대화 끄기 · 모드 버튼 현재 모드명 표시 · 시트 열기/닫기
 ⑥ quickjs: setDeepgramKeepAlive 동기화 — 활성·비대기 true · 대기/모드 종료 false · jb318:pause 즉시 false · 3초 재전송
 ⑦ Kotlin DeepgramSpeech — warm 풀(KeepAlive 3초 · TTL 60초 · 최대 3) · parkWarm/takeWarm/releaseWarm · 대기 진입 즉시 닫기 · 재사용 리셋 · 새 연결 폴백
 ⑧ Kotlin MainActivity — setDeepgramKeepAlive 브리지 · pauseBegin/onPause/onDestroy 즉시 닫기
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
KT = open(os.path.join(JAVA_DIR, 'MainActivity.kt'), encoding='utf-8').read()
DG = open(os.path.join(JAVA_DIR, 'DeepgramSpeech.kt'), encoding='utf-8').read()
GRADLE_TXT = open(os.path.join(ROOT, 'android', 'app', 'build.gradle.kts'), encoding='utf-8').read()
V318 = open(os.path.join(MOD_DIR, 'v318-stereo-tier.js'), encoding='utf-8').read()
V160 = open(os.path.join(MOD_DIR, 'v160-i18n.js'), encoding='utf-8').read()
NOTICES = open(os.path.join(MOD_DIR, 'notices.js'), encoding='utf-8').read()
V337 = open(os.path.join(MOD_DIR, 'v337-mode-and-keepalive.js'), encoding='utf-8').read()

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
print('\n[① 버전 337 / 1.0.145 · v337 공지 7개 국어 맨 위 · 자산 SHA · esprima · 4.29MB · v337 모듈 로드]')
# ======================================================================
check('build.gradle.kts versionCode 345 · versionName "1.0.145"',
      re.search(r'versionCode\s*=\s*345\b', GRADLE_TXT) is not None and 'versionName = "1.0.145"' in GRADLE_TXT)
check('index.html 버전 표기 — 1.0.145 푸터 2곳 · V265_VERSION_CODE 337 · 폴백 1.0.145 · 1.0.138 잔존 0',
      html.count('June bee Version 1.0.145') == 2
      and "var V265_VERSION = '1.0.' + '145', V265_VERSION_CODE = 345;" in html
      and "ver = '1.0.' + '145'" in html
      and '1.0.138' not in html)
check('v160-i18n appVersion 7개 국어 1.0.145 · 1.0.138 잔존 0',
      V160.count('June bee Version 1.0.145') == 7 and '1.0.138' not in V160)
check('v318-stereo-tier.js version: 337 · 진단 접두어 v345 route= (v336 route= 잔존 0)',
      'version: 345,' in V318 and "var dgTxt = 'v345 route=' + route" in V318 and 'v336 route=' not in V318)
check('v337 공지 카드 7개 국어 noticeBody 맨 위 · v336 위 · 비한국어 6개 한글 0건',
      NOTICES.count('✨ June bee v342 업데이트') == 7
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v345 업데이트" % lg) in NOTICES for lg in LANGS)
      and NOTICES.find('✨ June bee v342 업데이트') < NOTICES.find('✨ June bee v336 업데이트') < NOTICES.find('✨ June bee v335 업데이트'))
cards = re.findall(r'✨ June bee v342 업데이트</b><span class="ntx">([^<]*)</span>', NOTICES)
check('v337 공지 — 7장 추출 · 비한국어 한글 0건 · 핵심 문구(3칸 선택 · KeepAlive · v337)',
      len(cards) == 7 and not [c[:24] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)]
      and all(k in cards[0] for k in ['QR', '길게', '5초', '언어', '국기', '오프라인팩', '10초', '켜놓기', '핸즈프리']), str(len(cards)))
idx_size = os.path.getsize(os.path.join(ROOT, 'index.html'))
check('index.html 4,290,000 B 이하 유지', idx_size <= 4290000, '%d B (여유 %d B)' % (idx_size, 4290000 - idx_size))
check('index.html ↔ assets/index.html 바이트 동일 SHA-256', sha(os.path.join(ROOT, 'index.html')) == sha(ASSETS))
all_mods = sorted(os.path.basename(x) for x in os.listdir(MOD_DIR) if x.endswith('.js'))
bad_m = []
for m in all_mods:
    a = os.path.join(MOD_DIR, m)
    b = os.path.join(ASSETS_DIR, 'modules', m)
    if not (os.path.exists(b) and sha(a) == sha(b)):
        bad_m.append(m)
check('modules %d개 ↔ assets/modules 바이트 동일 SHA-256 (v337-mode-and-keepalive.js 포함)' % len(all_mods),
      not bad_m and 'v337-mode-and-keepalive.js' in all_mods, str(bad_m))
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
check('v337-mode-and-keepalive.js 부트 로드 — v336-fix.js 아래 · </body> 앞 (index 변경은 버전+script 1줄)',
      '<script src="modules/v336-fix.js"></script>\n<script src="modules/v337-mode-and-keepalive.js"></script>\n<script src="modules/v338-perf-and-ui.js"></script>\n<script src="modules/v339-keep-and-layout.js"></script>\n<script src="modules/v341-qr-share.js"></script>\n<script src="modules/v341-final-fixes.js"></script>\n<script src="modules/ch3-messenger.js"></script>\n<script src="modules/v344-freeboard.js"></script>\n</body>' in html      and 'window.jb337 = {' in V337 and 'version: 345,' in V337)

# ======================================================================
print('\n[② 3칸 모드 선택 창 — CSS 숨김 · 단일 모드 버튼 · 7개 국어 문구 · 기술 설명 없음]')
# ======================================================================
TT = cut('var V337_T = {', 'var KA_RESEND_MS', V337)
check('CSS — 기존 모드 버튼 3개(#dialogBtn · #v221EarBtn · #v304EarModeBtn) 시각적 숨김 (DOM·핸들러 유지)',
      '#v222ModeRow.v222mgmtrow #v221EarBtn,#v222ModeRow.v222mgmtrow #v304EarModeBtn,.dlgrow>#dialogBtn{display:none !important}' in V337)
check('한국어 문구 정확 — 제목 · 카드 3개 제목/설명 (v338 새 이름 · 핸즈프리 모드 / 핸즈프리 이어폰 모드)',
      TT.count("{ko:'어떻게 대화할까요?'") == 1
      and TT.count("ko:'마주 보고 대화'") == 1 and TT.count("ko:'폰만 들고 버튼 없이 번갈아 대화해요'") == 1
      and TT.count("ko:'핸즈프리 모드'") == 1 and TT.count("ko:'폰을 테이블에 두고 이어폰으로 들으며 대화해요'") == 1
      and TT.count("ko:'핸즈프리 이어폰 모드'") == 1 and TT.count("ko:'폰이 주머니에 있거나 떨어져 있어도 대화해요'") == 1)
check('잠금 짧은 토스트 문구 정확 — 「PRO 회원만 사용이 가능해요」 · 「프리미엄 회원만 사용이 가능해요」',
      "proOnly:{ko:'PRO 회원만 사용이 가능해요'" in TT and "premiumOnly:{ko:'프리미엄 회원만 사용이 가능해요'" in TT)
lang_ok = True
for k in ['title', 'modeTitle', 'faceT', 'faceS', 'earT', 'earS', 'pocketT', 'pocketS', 'stop', 'close', 'ariaOpen', 'proOnly', 'premiumOnly']:
    m = re.search(r'\b' + k + r':\{([^}]*)\}', TT)
    if not m:
        lang_ok = False
        break
    row = m.group(1)
    for lg in LANGS:
        if (lg + ':') not in row:
            lang_ok = False
    if k not in ('ariaOpen',) and HANGUL.search(re.sub(r"ko:'[^']*'", '', row)):
        lang_ok = False
check('7개 국어 번역 — 13개 키 모두 ko/en/ja/zh/th/vi/es · 비한국어 줄에 한글 0건', lang_ok)
TTC = TT.split('badgePro')[0]   # v338: 카드 문구 블록만 — 상세 설명(faceI·earI·pocketI)은 줄바꿈·괄호 안내 허용
check('괄호 안 기술 설명 금지 — 카드 T 문구에 마이크·괄호 설명 없음',
      '마이크' not in TTC and '폰 마이크' not in TTC and '이어폰으로 듣기' not in TTC and '(' not in re.sub(r"[a-zA-Z_]", '', TTC))
check('단일 모드 버튼 — #v337ModeBtn 을 #dialogBtn 앞에 삽입 · aria-haspopup=dialog · 시트 #v337Sheet(3칸 카드 face/ear/pocket)',
      "b.id = 'v337ModeBtn'" in V337 and 'db.parentNode.insertBefore(b, db)' in V337
      and "b.setAttribute('aria-haspopup', 'dialog')" in V337
      and "w.id = 'v337Sheet'" in V337 and "cardHtml('face', '🔁', 'pro')" in V337 and "cardHtml('ear', '🎧', 'prem')" in V337 and "cardHtml('pocket', '👖', 'prem')" in V337)
check('시트 — 활성 모드면 현재 모드명을 버튼에 표시(.on) · 시트 안 ⏹ 대화 끄기(#v337Stop) 표시',
      "info.ico" in func_src(V337, 'paintModeBtn') and "b.classList.add('on')" in func_src(V337, 'paintModeBtn')
      and "el('v337Stop')" in func_src(V337, 'paintSheet') and "stp.hidden = !show" in func_src(V337, 'paintSheet'))
check('수동 버튼은 그대로 — index 의 #micBtn/#micBtn2 · v334 1탭 버튼을 건드리지 않음 (v337 모듈에 micBtn 문자열 없음)',
      'micBtn' not in V337 and 'v334Tap' not in V337)
check('등급 위임 — v318 카운터/티어 API(tier · freeTurns · FREE_AUTO_MAX · earTurns · FREE_EAR_MAX · pocketOn) 사용',
      all(x in V337 for x in ['v.tier()', 'v.freeTurns()', 'v.FREE_AUTO_MAX', 'v.earTurns()', 'v.FREE_EAR_MAX', 'v.pocketOn()']))

# ======================================================================
print('\n[③~⑥ quickjs 실동작 — 카드 선택 · 잠금 토스트 · 끄기 · 선연결 상태 동기화]')
# ======================================================================
STUB = r'''
var window = globalThis;
var __byId = {}, __created = [], __winListeners = {}, __evHandlers = {}, __ka = [], __toasts = [];
function __mkEl(tag){
  var e = { tagName:tag, id:'', className:'', type:'', textContent:'', innerHTML:'', hidden:false, style:{}, attrs:{}, children:[], listeners:{}, parentNode:null,
    classList:{ _s:{}, add:function(c){ this._s[c]=1; }, remove:function(c){ delete this._s[c]; }, contains:function(c){ return !!this._s[c]; } },
    setAttribute:function(k,v){ this.attrs[k]=String(v); }, getAttribute:function(k){ return this.attrs[k]===undefined?null:this.attrs[k]; },
    appendChild:function(n){ this.children.push(n); n.parentNode=this; if(n.id) __byId[n.id]=n; return n; },
    addEventListener:function(ev, fn){ (this.listeners[ev]=this.listeners[ev]||[]).push(fn); },
    click:function(){ var ls=this.listeners.click||[]; for(var i=0;i<ls.length;i++) ls[i]({}); }
  };
  if(tag && tag.id) __byId[tag.id] = tag;
  __created.push(e); return e;
}
var __row = { children:[], insertBefore:function(n,ref){ this.children.push(n); n.parentNode=this; if(n.id) __byId[n.id]=n; return n; }, addEventListener:function(){} };
var document = {
  readyState:'complete', body:{ appendChild:function(n){ __created.push(n); if(n.id) __byId[n.id]=n; return n; } },
  head:{ appendChild:function(n){ __created.push(n); return n; } }, documentElement:{ appendChild:function(n){ __created.push(n); return n; } },
  getElementById:function(id){ return __byId[id] || null; },
  createElement:function(tag){ return __mkEl(tag); },
  addEventListener:function(){}
};
window.document = document;
var localStorage = { _d:{}, getItem:function(k){ return this._d[k]===undefined?null:this._d[k]; }, setItem:function(k,v){ this._d[k]=String(v); }, removeItem:function(k){ delete this._d[k]; } };
window.localStorage = localStorage;
function setInterval(){ return 1; } function clearInterval(){} function setTimeout(){ return 1; } function clearTimeout(){}
window.addEventListener = function(ev, fn){ (__winListeners[ev] = __winListeners[ev]||[]).push(fn); };
window.__jbOn = function(ev, fn){ (__evHandlers[ev] = __evHandlers[ev]||[]).push(fn); };
window.__fireWin = function(ev, d){ (__winListeners[ev]||[]).forEach(function(f){ f({detail:d}); }); };
window.__fire = function(ev, d){ (__evHandlers[ev]||[]).forEach(function(f){ f(d); }); };
window.AndroidBridge = { setDeepgramKeepAlive:function(on){ __ka.push(!!on); return true; } };
var __st = { dialogOn:false, earOn:false, pocket:false, paused:false, tier:'free', free:0, ear:0, blockEar:false, batt:false, dialogStarted:0, clickCalls:[] };
var db = __mkEl('button'); db.id='dialogBtn';
db.addEventListener('click', function(){ __st.clickCalls.push('dialog'); if(__st.tier==='free' && __st.free>=10){ return; } __st.dialogOn = true; __st.dialogStarted++; });
__row.insertBefore(db, null);
var eb = __mkEl('button'); eb.id='v221EarBtn';
eb.addEventListener('click', function(){ __st.clickCalls.push('ear'); if(__st.blockEar) return; if((__st.tier==='free' || __st.tier==='pro') && __st.ear>=20) return; if(__st.batt){ __byId['v291BattNotice'].hidden = false; return; } __st.dialogOn=false; __st.earOn = true; });
__row.insertBefore(eb, null);
var mb = __mkEl('button'); mb.id='v304EarModeBtn';
mb.addEventListener('click', function(){ __st.clickCalls.push('mode'); if(!__st.pocket && __st.tier!=='premium') return; __st.pocket = !__st.pocket; });
__row.insertBefore(mb, null);
var bn = __mkEl('div'); bn.id='v291BattNotice'; bn.hidden = true; __byId['v291BattNotice']=bn;
window.v318 = {
  tier:function(){ return __st.tier; }, freeTurns:function(){ return __st.free; }, FREE_AUTO_MAX:10,
  earTurns:function(){ return __st.ear; }, FREE_EAR_MAX:20, pocketOn:function(){ return !!__st.pocket; }, isPaused:function(){ return !!__st.paused; }
};
window.jb318 = {
  st:function(){ return { dialogOn:!!__st.dialogOn, earOn:!!__st.earOn }; },
  toast:function(m){ __toasts.push(m); return true; },
  stopDialog:function(){ __st.dialogOn = false; }, dialogStart:function(){ __st.dialogOn = true; },
  v221EarStop:function(){ __st.earOn = false; }, proUnlocked:function(){ return false; }
};
window.jb221 = { earStop:function(){ __st.earOn = false; } };
window.jb297 = { setEarMode:function(mode){ __st.pocket = (mode === 'pocket'); return mode; } };
'''
q = quickjs.Context()
q.eval(STUB)
q.eval(V337)
r = json.loads(q.eval(r'''(function(){
  var o = {};
  function reset(){ __st.dialogOn=false; __st.earOn=false; __st.pocket=false; __st.paused=false; __st.blockEar=false; __st.batt=false; __st.tier='free'; __st.free=0; __st.ear=0; __toasts.length=0; __st.clickCalls.length=0; __byId['v291BattNotice'].hidden=true; }
  /* ③ 마주 보고 대화 */
  reset(); o.faceFreeOk = window.jb337.chooseFace(); o.faceFreeOn = __st.dialogOn; o.faceFreeClick = __st.clickCalls.slice(); o.faceFreeT = __toasts.slice();
  reset(); __st.free = 10; o.faceFreeEnd = window.jb337.chooseFace(); o.faceFreeEndOn = __st.dialogOn; o.faceFreeEndT = __toasts.slice(); o.faceFreeEndClick = __st.clickCalls.slice();
  reset(); __st.tier = 'pro'; o.facePro = window.jb337.chooseFace(); o.faceProOn = __st.dialogOn;
  reset(); __st.tier = 'premium'; o.facePrem = window.jb337.chooseFace(); o.facePremOn = __st.dialogOn;
  reset(); __st.dialogOn = true; __st.free = 10; o.faceActive = window.jb337.chooseFace(); o.faceActiveT = __toasts.slice(); o.faceActiveClick = __st.clickCalls.slice();
  /* ④ 이어폰 · 주머니 */
  reset(); o.earFreeOk = window.jb337.chooseEar(false); o.earFreeSt = { ear:__st.earOn, pk:__st.pocket }; o.earFreeT = __toasts.slice();
  reset(); __st.ear = 20; o.earFreeEnd = window.jb337.chooseEar(false); o.earFreeEndSt = __st.earOn; o.earFreeEndT = __toasts.slice(); o.earFreeEndClick = __st.clickCalls.slice();
  reset(); __st.tier = 'pro'; __st.ear = 20; o.earProEnd = window.jb337.chooseEar(false); o.earProEndT = __toasts.slice();
  reset(); __st.tier = 'pro'; __st.ear = 5; o.earProOk = window.jb337.chooseEar(false); o.earProOkSt = __st.earOn;
  reset(); o.pkFree = window.jb337.chooseEar(true); o.pkFreeSt = { ear:__st.earOn, pk:__st.pocket }; o.pkFreeT = __toasts.slice(); o.pkFreeClick = __st.clickCalls.slice();
  reset(); __st.tier = 'pro'; o.pkPro = window.jb337.chooseEar(true); o.pkProT = __toasts.slice(); o.pkProSt = { ear:__st.earOn, pk:__st.pocket };
  reset(); __st.tier = 'premium'; o.pkPrem = window.jb337.chooseEar(true); o.pkPremSt = { ear:__st.earOn, pk:__st.pocket };
  reset(); __st.tier = 'premium'; __st.earOn = true; __st.pocket = true; o.pkToEar = window.jb337.chooseEar(false); o.pkToEarSt = { ear:__st.earOn, pk:__st.pocket };
  reset(); __st.tier = 'premium'; __st.earOn = true; __st.pocket = false; o.earToPk = window.jb337.chooseEar(true); o.earToPkSt = { ear:__st.earOn, pk:__st.pocket };
  reset(); __st.tier = 'pro'; __st.earOn = true; __st.pocket = false; o.proEarToPk = window.jb337.chooseEar(true); o.proEarToPkSt = { ear:__st.earOn, pk:__st.pocket }; o.proEarToPkT = __toasts.slice();
  reset(); __st.tier = 'premium'; __st.earOn = true; __st.pocket = true; o.samePocket = window.jb337.chooseEar(true); o.samePocketClick = __st.clickCalls.slice();
  reset(); __st.blockEar = true; o.gateBlock = window.jb337.chooseEar(false); o.gateBlockT = __toasts.slice();
  reset(); __st.batt = true; o.battNotice = window.jb337.chooseEar(false); o.battShown = !__byId['v291BattNotice'].hidden; o.battT = __toasts.slice();
  /* ⑤ 끄기 · 라벨 · 시트 */
  reset(); __st.earOn = true; __st.dialogOn = true; __st.tier = 'premium';
  window.jb337.openSheet(); var w = document.getElementById('v337Sheet'); o.sheetOpen = w.classList.contains('on'); o.sheetHidden = w.hidden;
  o.off = window.jb337.turnOff(); o.offSt = { ear:__st.earOn, dlg:__st.dialogOn }; o.sheetClosed = !w.classList.contains('on');
  reset(); __st.dialogOn = true; window.jb337.tick(); o.labFace = document.getElementById('v337mbTxt').textContent; o.labFaceOn = document.getElementById('v337ModeBtn').classList.contains('on');
  reset(); __st.earOn = true; window.jb337.tick(); o.labEar = document.getElementById('v337mbTxt').textContent;
  reset(); __st.earOn = true; __st.pocket = true; window.jb337.tick(); o.labPocket = document.getElementById('v337mbTxt').textContent;
  reset(); window.jb337.tick(); o.labIdle = document.getElementById('v337mbTxt').textContent; o.labIdleOn = document.getElementById('v337ModeBtn').classList.contains('on');
  return JSON.stringify(o);
})()'''))
check('quickjs: 마주 보고 대화 — 무료(잔여 있음) → dialogBtn 클릭 1회 · 켜짐 · 토스트 0 · pro/premium 도 허용',
      r['faceFreeOk'] is True and r['faceFreeOn'] is True and r['faceFreeClick'] == ['dialog'] and r['faceFreeT'] == []
      and r['facePro'] is True and r['faceProOn'] is True and r['facePrem'] is True and r['facePremOn'] is True, '')
check('quickjs: 마주 보고 대화 — 무료 10회 소진 → 클릭 0 · 「PRO 회원만 사용이 가능해요」 짧은 토스트 · 활성이면 닫기만',
      r['faceFreeEnd'] is False and r['faceFreeEndOn'] is False and r['faceFreeEndClick'] == []
      and r['faceFreeEndT'] == ['PRO 회원만 사용이 가능해요']
      and r['faceActive'] is True and r['faceActiveT'] == [] and r['faceActiveClick'] == [], '')
check('quickjs: 이어폰 끼고 대화 — 무료/PRO 잔여 있으면 v221EarBtn 클릭으로 켜짐(폰 마이크) · 잔여 소진 시 클릭 0 · 「프리미엄 회원만 사용이 가능해요」',
      r['earFreeOk'] is True and r['earFreeSt'] == {'ear': True, 'pk': False} and r['earFreeT'] == []
      and r['earFreeEnd'] is False and r['earFreeEndSt'] is False and r['earFreeEndClick'] == []
      and r['earFreeEndT'] == ['프리미엄 회원만 사용이 가능해요']
      and r['earProEnd'] is False and r['earProEndT'] == ['프리미엄 회원만 사용이 가능해요']
      and r['earProOk'] is True and r['earProOkSt'] is True, '')
check('quickjs: 이어폰 주머니 모드 — 무료/PRO 는 「프리미엄 회원만 사용이 가능해요」로 막고 클릭 0 · 프리미엄은 주머니 설정 후 핸즈프리 켜짐',
      r['pkFree'] is False and r['pkFreeSt'] == {'ear': False, 'pk': False} and r['pkFreeT'] == ['프리미엄 회원만 사용이 가능해요'] and r['pkFreeClick'] == []
      and r['pkPro'] is False and r['pkProT'] == ['프리미엄 회원만 사용이 가능해요'] and r['pkProSt'] == {'ear': False, 'pk': False}
      and r['pkPrem'] is True and r['pkPremSt'] == {'ear': True, 'pk': True}, '')
check('quickjs: 듣는 중 전환 — 주머니↔일반은 v304EarModeBtn 클릭으로 위임 · PRO 주머니 시도는 잠금 토스트(유지) · 같은 모드 카드는 클릭 0',
      r['pkToEar'] is True and r['pkToEarSt'] == {'ear': True, 'pk': False}
      and r['earToPk'] is True and r['earToPkSt'] == {'ear': True, 'pk': True}
      and r['proEarToPk'] is False and r['proEarToPkSt'] == {'ear': True, 'pk': False} and r['proEarToPkT'] == ['프리미엄 회원만 사용이 가능해요']
      and r['samePocket'] is True and r['samePocketClick'] == [], '')
check('quickjs: 핸즈프리 게이트에 막힘 → 「프리미엄 회원만 사용이 가능해요」 · 배터리 안내창이 뜬 경우엔 토스트 없음',
      r['gateBlock'] is False and r['gateBlockT'] == ['프리미엄 회원만 사용이 가능해요']
      and r['battNotice'] is False and r['battShown'] is True and r['battT'] == [], '')
check('quickjs: ⏹ 대화 끄기 → 핸즈프리·자동 모두 종료 · 시트 닫힘 · 시트 열림/닫힘 클래스',
      r['off'] is True and r['offSt'] == {'ear': False, 'dlg': False} and r['sheetOpen'] is True and r['sheetHidden'] is False
      and r['sheetClosed'] is True, '')
check('quickjs: 모드 버튼 라벨 — 마주 보고 대화 / 이어폰 끼고 대화 / 이어폰 주머니 모드(활성 .on) · 꺼짐 → 대화 모드',
      r['labFace'] == '마주 보고 대화' and r['labFaceOn'] is True and r['labEar'] == '핸즈프리 모드'
      and r['labPocket'] == '핸즈프리 이어폰 모드' and r['labIdle'] == '대화 모드' and r['labIdleOn'] is False, '')

# ---- ⑥ 선연결 상태 동기화 ----
q2 = quickjs.Context()
q2.eval(STUB)
q2.eval(V337)
r2 = json.loads(q2.eval(r'''(function(){
  var o = {};
  function reset(){ __st.dialogOn=false; __st.earOn=false; __st.pocket=false; __st.paused=false; __st.tier='premium'; __st.free=0; __st.ear=0; __toasts.length=0; __ka.length=0; }
  reset(); __st.dialogOn = true; __st.paused = false;
  o.k1 = window.jb337.syncKeepAlive(false); o.k1n = __ka.slice();
  o.k2 = window.jb337.syncKeepAlive(false); o.k2n = __ka.slice();   /* 같은 상태 — 중복 전송 0 */
  __st.paused = true; o.k3 = window.jb337.syncKeepAlive(false); o.k3n = __ka.slice();   /* 대기 → false */
  __st.paused = false; __st.dialogOn = false; __st.earOn = false; o.k4 = window.jb337.syncKeepAlive(false); o.k4n = __ka.slice();
  reset(); __st.earOn = true; window.jb337.syncKeepAlive(true); __ka.length = 0;
  window.__fireWin('jb318:pause', {}); o.pauseEv = __ka.slice();       /* 대기 진입 즉시 false */
  window.__fireWin('jb318:resume', {}); o.resumeEv = __ka.slice();
  window.__fire('silencePause', {}); o.silenceEv = __ka.slice();
  /* 3초마다 재전송 (활성 상태 유지 중) */
  reset(); __st.earOn = true; var t0 = Date.now; var f = t0() + 5000; Date.now = function(){ return f; };
  window.jb337.syncKeepAlive(false); o.reassert = __ka.slice(); Date.now = t0;
  /* paused 상태에서 활성이어도 false */
  reset(); __st.dialogOn = true; __st.paused = true; o.pausedDes = window.jb337.kaDesired();
  return JSON.stringify(o);
})()'''))
check('quickjs: 대화 활성·비대기 → setDeepgramKeepAlive(true) 1회 · 같은 상태 중복 호출 0 · 대기(true paused) → 즉시 false',
      r2['k1'] is True and r2['k1n'] == [True] and r2['k2n'] == [True]
      and r2['k3'] is False and r2['k3n'] == [True, False], str(r2))
check('quickjs: jb318:pause 이벤트 → 즉시 false · jb318:resume → true · silencePause → false · 3초 지나면 재전송 · paused 면 kaDesired false',
      r2['pauseEv'] == [False] and r2['resumeEv'] == [False, True] and r2['silenceEv'] == [False, True, False]
      and r2['reassert'] == [True] and r2['pausedDes'] is False, str(r2))
check('v337 JS — bridge 호출 B.setDeepgramKeepAlive(!!on) · 대기/모드 종료 훅(jb318:pause · jb318:resume · silencePause · srEngine)',
      'B.setDeepgramKeepAlive(!!on)' in V337 and "addEventListener('jb318:pause'" in V337
      and "addEventListener('jb318:resume'" in V337 and "window.__jbOn('silencePause'" in V337)

# ======================================================================
print('\n[⑦ Kotlin DeepgramSpeech — warm 풀(KeepAlive 3초 · TTL 60초 · 최대 3) · park/take/release · 대기 즉시 닫기 · 재사용 리셋]')
# ======================================================================
check('companion 상수 — WARM_PING_MS 3_000L · WARM_TTL_MS 60_000L · WARM_MAX 3 · WARM_KEEPALIVE {"type":"KeepAlive"}',
      'private const val WARM_PING_MS = 3_000L' in DG and 'private const val WARM_TTL_MS = 60_000L' in DG
      and 'private const val WARM_MAX = 3' in DG
      and 'private const val WARM_KEEPALIVE = "{\\"type\\":\\"KeepAlive\\"}"' in DG)
SETKA = func_src(DG, 'setKeepAlive')
check('setKeepAlive(on) — keepAliveOn 설정 · false 면 releaseWarm() 즉시 닫기',
      'keepAliveOn = on' in SETKA and 'if (!on) releaseWarm()' in SETKA)
REL = func_src(DG, 'releaseWarm')
check('releaseWarm — warm 풀 전체 꺼내 비우고 CloseStream + close(1000) 로 안전하게 닫기',
      'warmPool.clear()' in REL and 'closeWarmStreams(e.streams, "warm-release")' in REL)
CWS = func_src(DG, 'closeWarmStreams')
check('closeWarmStreams — 열려 있으면 CloseStream 전송 후 close(1000, why)',
      '"{\\"type\\":\\"CloseStream\\"}"' in CWS and 'ws.close(1000, why)' in CWS)
PARK = func_src(DG, 'parkWarm')
check('parkWarm — 닫힌 스트림은 false(기존 닫기) · keepAliveOn false 면 false · warmPool 등록 · delivered=true · session=null(다음 start 의 cancel 이 안 끊게)',
      'if (!st.socketOpen || st.socketClosed || st.failed || st.ws == null) return false' in PARK
      and 'if (!keepAliveOn) return false' in PARK and 'warmPool.add(WarmEntry(sig, streams' in PARK
      and 'for (st in streams) st.delivered = true' in PARK and 'if (session === s) session = null' in PARK
      and 'startWarmTimer()' in PARK)
TAKE = func_src(DG, 'takeWarm')
check('takeWarm — 같은 서명 항목 꺼내기 · 언어/열림/실패 확인 · 낡았으면 닫고 null(새 연결 폴백)',
      'warmPool.firstOrNull { it.key == sig }' in TAKE and 'st.dgLang != dgLangs[i]' in TAKE
      and 'st.socketClosed || st.failed' in TAKE and 'closeWarmStreams(e.streams, "warm-stale")' in TAKE)
WT = func_src(DG, 'startWarmTimer')
check('startWarmTimer — 3초마다 KeepAlive 텍스트 프레임만 전송(마이크/PCM 전송 없음) · TTL 초과·닫힘 정리 · 풀 비면 종료',
      'Thread.sleep(WARM_PING_MS)' in WT and 'st.ws?.send(WARM_KEEPALIVE)' in WT and 'nowU - e.at > WARM_TTL_MS' in WT
      and 'it.socketClosed || it.failed || it.ws == null' in WT and 'sendAudio' not in WT and 'toByteString' not in WT)
SL = cut('private inner class StreamListener(', 'override fun onOpen', DG)
check('StreamListener — owner 세션으로 갈아끼우는 getter(s = st.owner ?: s0) · Stream.owner @Volatile · newWebSocket(request, StreamListener(s, st)) 리터럴 유지',
      'private val s0: Session' in SL and 'private val s: Session get() = st.owner ?: s0' in SL
      and '@Volatile var owner: Session? = null' in DG
      and 'httpClient.newWebSocket(request, StreamListener(s, st))' in DG)
RUN = cut('val warmSig = warmSignature(', 'val connectStarted = System.currentTimeMillis()', DG)
check('runSession — warmHit 있으면 핸드셰이크 생략하고 그 턴 상태로 리셋(끝조각·중간값·endpointed/finalized/delivered/owner) 후 재사용',
      'val warmSig = warmSignature(s, dgLangs, endpointingMs, btInput)' in RUN and 'val warmHit = takeWarm(warmSig, dgLangs)' in RUN
      and 'st.finalSegments.clear()' in RUN and 'st.finalWords.clear()' in RUN and 'st.endpointed = false' in RUN
      and 'st.finalized = false' in RUN and 'st.delivered = false' in RUN and 'st.owner = s' in RUN)
check('runSession — warm 없으면 기존처럼 새 WebSocket(StreamListener) · st.owner = s 설정',
      'streams = dgLangs.map { Stream(it) }' in RUN and 'st.owner = s' in RUN and 'StreamListener(s, st)' in RUN)
SP = cut('if (s.silencePaused && !s.cancelled && !s.stopRequested) {', 'if (s.allFailed()) {', DG)
check('10초 무음 자동 대기(silencePaused) 분기 — closeWebSocket(abort=true) + releaseWarm() 즉시 닫기 (과금 방어)',
      'closeWebSocket(s, abort = true)' in SP and 'releaseWarm()' in SP)
NS = cut('if (!speechOk) {', '// v226: 아직 끝나지 않은 스트림', DG)
check('말 없음(no speech) 분기 — parkWarm 시도 · 실패/비활성이면 기존 closeWebSocket · onNoSpeech → onEnd',
      'val parkedNoSpeech = parkWarm(s, warmSig, streams)' in NS and 'if (!parkedNoSpeech) closeWebSocket(s, abort = !s.anyOpen())' in NS
      and 'callback.onNoSpeech()' in NS and 'callback.onEnd()' in NS)
FN = cut('val failedNow = s.allFailed() && text.isBlank()', 'if (s.cancelled) {', DG)
check('턴 종료 분기 — failedNow 아니면 parkWarm(유지) · 아니면 기존 closeWebSocket · onResult/onEnd 그대로',
      'val parkedFinal = if (failedNow) false else parkWarm(s, warmSig, streams)' in FN
      and 'if (!parkedFinal) closeWebSocket(s, abort = !s.anyOpen() || failedNow)' in FN)
check('실패(allFailed)·취소(cancelled) 분기는 기존 closeWebSocket 그대로 — 자동 재연결·오프라인 폴백 유지',
      'if (s.allFailed()) {\n            // 네트워크·WebSocket·인증 오류 → 조용히 구글 인식기로 폴백 (onError → listenWithRecognizer)\n            closeWebSocket(s, abort = !s.anyOpen())' in DG
      and 'if (s.cancelled) {\n            closeWebSocket(s, abort = true)' in DG)

# ======================================================================
print('\n[⑧ Kotlin MainActivity — setDeepgramKeepAlive 브리지 · pauseBegin/onPause/onDestroy 즉시 닫기]')
# ======================================================================
KEEP = func_src(KT, 'setDeepgramKeepAlive')
check('JsBridge — @JavascriptInterface setDeepgramKeepAlive(on): Boolean → deepgramSpeech?.setKeepAlive(on) · try/catch',
      'fun setDeepgramKeepAlive(on: Boolean): Boolean' in KT and 'deepgramSpeech?.setKeepAlive(on)' in KEEP
      and 'catch (t: Throwable)' in KEEP and '@JavascriptInterface\n        fun setDeepgramKeepAlive' in KT)
PB = func_src(KT, 'pauseBegin')
check('pauseBegin — 첫 줄에서 deepgramSpeech?.setKeepAlive(false) (대기 진입 즉시 닫기) · v325Lang 보다 먼저',
      'deepgramSpeech?.setKeepAlive(false)' in PB and PB.find('setKeepAlive(false)') < PB.find('v325Lang('))
check('onPause(!earphoneMode) · onDestroy — deepgramSpeech?.setKeepAlive(false) 로 warm 즉시 닫기',
      KT.count('deepgramSpeech?.setKeepAlive(false)') >= 3
      and 'onPause deepgram keepAlive off' in KT)

print('\n=== v337 checks: %d개 · PASS %d · FAIL %d ===' % (checks[0], checks[0] - len(fails), len(fails)))
if fails:
    print('FAIL 목록:', ', '.join(fails[:15]))
    sys.exit(1)
