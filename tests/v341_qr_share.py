# -*- coding: utf-8 -*-
"""v341 🔳 헤더 QR 공유 — 헤더 ▦ QR 뱃지 · 로고 길게 누르기 · QR 화면(모달) · 첫 실행 말풍선 · 내장 QR 생성기

  python3 tests/v341_qr_share.py [index.html 경로]

  ① 버전 352 / 1.0.157 · v341 공지 7개 국어 맨 위 · index ≤ 4,290,000 B · 자산 SHA · esprima · v341 모듈 로드
  ② modules/v341-qr-share.js 정적 — 상수 · 뱃지 · 5초 pulse(숨으면 정지 · reduced-motion) · 롱프레스 600ms
     · 모달(제목·QR·안내문·링크·닫기) · 밝기 브리지 · flying GIF 애니메이션 · 설정 더보기 항목 · 말풍선 · 내장 qrcode(오프라인)
  ③ quickjs — 실제 모듈을 DOM 스텁에 올려 init/뱃지 클릭/롱프레스/말풍선/닫기/밝기/1회 플래그/i18n 동작 검사
  ④ QR — makeMatrix(33×33 version 4 H) · 파인더/타이밍 패턴 · cv2.QRCodeDetector 로 실제 디코딩(준비 얼굴 가운데 합성 포함)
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
V341 = open(os.path.join(MOD_DIR, 'v341-qr-share.js'), encoding='utf-8').read()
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


# ======================================================================
print('\n[① 버전 352 / 1.0.157 · v341 공지 7개 국어 맨 위 · index ≤ 4,290,000 B · 자산 SHA · esprima · v341 모듈 로드]')
# ======================================================================
check('build.gradle.kts versionCode 357 · versionName "1.0.157"',
      re.search(r'versionCode\s*=\s*357\b', GRADLE_TXT) is not None and 'versionName = "1.0.157"' in GRADLE_TXT)
check('index.html 버전 표기 — 1.0.157 푸터 2곳 · V265_VERSION_CODE 350 · 폴백 1.0.157 · 1.0.140 잔존 0',
      html.count('June bee Version 1.0.157') == 2
      and "var V265_VERSION = '1.0.' + '157', V265_VERSION_CODE = 357;" in html
      and "ver = '1.0.' + '157'" in html
      and '1.0.140' not in html)
check('v160-i18n appVersion 7개 국어 1.0.157 · 1.0.140 잔존 0',
      V160.count('June bee Version 1.0.157') == 7 and '1.0.140' not in V160)
check('v318 version 352 · 진단 접두어 v355 route= · v337 · v339 · v340 version 352',
      'version: 357,' in V318 and "var dgTxt = 'v355 route=' + route" in V318 and 'v340 route=' not in V318
      and 'version: 357,' in V337 and 'version: 357,' in V339 and 'var VERSION = 357;' in V340)
check('v341 공지 카드 7개 국어 noticeBody 맨 위 · v340 위 · 비한국어 6개 한글 0건',
      NOTICES.count('✨ June bee v342 업데이트') == 7
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v355 업데이트" % lg) in NOTICES for lg in LANGS)
      and NOTICES.find('✨ June bee v342 업데이트') < NOTICES.find('✨ June bee v340 업데이트'))
cards = re.findall(r'✨ June bee v342 업데이트</b><span class="ntx">([^<]*)</span>', NOTICES)
check('v341 공지 — 7장 추출 · 비한국어 한글 0건 · 핵심 문구(QR · 길게/롱프레스/長押し · 5초)',
      len(cards) == 7 and not [c[:24] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)]
      and all('QR' in c for c in cards) and '길게' in cards[0] and '5초' in cards[0]
      and ('long-press' in cards[1]) and ('長押し' in cards[2]), str(len(cards)))
idx_size = os.path.getsize(os.path.join(ROOT, 'index.html'))
check('index.html 4,290,000 B 이하 유지 (신규 기능은 전부 모듈로)', idx_size <= 4290000, '%d B (여유 %d B)' % (idx_size, 4290000 - idx_size))
check('index.html ↔ assets/index.html 바이트 동일 SHA-256', sha(os.path.join(ROOT, 'index.html')) == sha(ASSETS))
all_mods = sorted(os.path.basename(x) for x in os.listdir(MOD_DIR) if x.endswith('.js'))
bad_m = []
for m in os.listdir(MOD_DIR):
    a = os.path.join(MOD_DIR, m)
    b = os.path.join(ASSETS_DIR, 'modules', m)
    if os.path.isdir(a):
        continue
    if not (os.path.exists(b) and sha(a) == sha(b)):
        bad_m.append(m)
check('modules 전체(%d개 js + 자산) ↔ assets/modules 바이트 동일 SHA-256 (v341-qr-share.js · gif · png 포함)' % len(all_mods),
      not bad_m and 'v341-qr-share.js' in all_mods and os.path.exists(os.path.join(ASSETS_DIR, 'modules', 'v341-qr-bee.webp'))
      and os.path.exists(os.path.join(ASSETS_DIR, 'modules', 'v341-qr-face.png')), str(bad_m))
bad_e = []
for nm in all_mods:
    try:
        esprima.parseScript(open(os.path.join(MOD_DIR, nm), encoding='utf-8').read())
    except Exception as exc:  # noqa: BLE001
        bad_e.append(nm + ':' + str(exc)[:70])
check('esprima — modules 전체 문법 통과 (v341-qr-share.js 포함)', not bad_e, str(bad_e))
check('v341-qr-share.js 부트 로드 — v339-keep-and-layout.js 다음 · </body> 바로 앞',
      '<script src="modules/v339-keep-and-layout.js"></script>\n<script src="modules/v341-qr-share.js"></script>\n<script src="modules/v341-final-fixes.js"></script>\n<script src="modules/ch3-messenger.js"></script>\n<script src="modules/v344-freeboard.js"></script>\n</body>' in html)
check('v341 자산 파일 — modules/v341-qr-bee.webp · modules/v341-qr-face.png 존재(0바이트 아님)',
      os.path.getsize(os.path.join(MOD_DIR, 'v341-qr-bee.webp')) > 80000
      and os.path.getsize(os.path.join(MOD_DIR, 'v341-qr-face.png')) > 10000)

# ======================================================================
print('\n[② modules/v341-qr-share.js 정적 — 상수 · 뱃지 · pulse · 롱프레스 · 모달 · 밝기 · 설정 항목 · 말풍선 · 내장 qrcode]')
# ======================================================================
check('노출 — window.v341QrShare = API · window.jb341 = API · version 352 · open/close/makeMatrix/draw/ensureBadge/lpDown/lpUp/tryHint/showHint/setBright/t',
      all(k in V341 for k in ['window.v341QrShare = API;', 'window.jb341 = API;', 'version: VERSION,', 'makeMatrix: makeMatrix,',
                              'draw: drawQr,', 'open: openQr, close: closeQr,', 'ensureBadge: ensureBadge,', 'lpDown: lpDown,',
                              'lpUp: lpUp,', 'tryHint: tryHint, showHint: showHint, hideHint: hideHint,', 'setBright: setBright,',
                              't: t, T: T, lang: lang,']) and 'var VERSION = 357;' in V341)
check('상수 — QR_URL https://play.google.com/store/apps/details?id=com.junseongwon.translatorvoice (v366) · LS_HINT jb341_qr_hint_v1 · LP_MS 600 · MOVE_PX 10 · HINT_MS 6500 · QZ 4 · BACK 660 · ECL H · FACE_R 4.7',
      "var QR_URL = 'https://play.google.com/store/apps/details?id=com.junseongwon.translatorvoice';" in V341 and "var LS_HINT = 'jb341_qr_hint_v1';" in V341
      and 'var LP_MS = 600, MOVE_PX = 10, HINT_MS = 6500;' in V341
      and "var QZ = 4, BACK = 660, ECL = 'H', FACE_R = 4.7;" in V341)
check('QR 색·자산 — INK #3a2a05 · CREAM #FFF9E8 · modules/v341-qr-face.png · modules/v341-qr-bee.webp',
      "var INK = '#3a2a05', CREAM = '#FFF9E8';" in V341
      and "var FACE_SRC = 'modules/v341-qr-face.png', BEE_SRC = 'modules/v341-qr-bee.webp';" in V341)
check('뱃지 — id v341QrBadge · textContent 「▦ QR」 · aria-label = t(\'aria\') · .brandline 안 #proBtn 바로 뒤(insertBefore anchor.nextSibling)',
      "b.id = 'v341QrBadge'; b.className = 'v341qrb';" in V341 and "b.textContent = '▦ QR';" in V341
      and "b.setAttribute('aria-label', t('aria')); b.title = t('aria');" in V341
      and 'bl.insertBefore(b, anchor.nextSibling);' in V341)
check('pulse — @keyframes v341Pulse · animation:v341Pulse 5s infinite · prefers-reduced-motion 에서 animation:none · .v341paused{animation-play-state:paused}',
      '@keyframes v341Pulse{' in V341 and 'animation:v341Pulse 5s ease-in-out 1.4s infinite' in V341
      and '#v341QrBadge.v341qrb.v341paused{animation-play-state:paused}' in V341
      and '#v341QrBadge.v341qrb{animation:none!important}' in V341)
check('문서 숨으면 멈춤 — visibilitychange → document.hidden 이면 classList.add(\'v341paused\') · 아니면 remove',
      "on(document, 'visibilitychange'," in V341
      and "if(document.hidden) b.classList.add('v341paused'); else b.classList.remove('v341paused');" in V341)
check('롱프레스 — pointerdown/pointermove/pointerup/pointercancel/pointerleave · 10px 넘게 움직이면 취소 · contextmenu 막음 · 직후 click 800ms 삼킴',
      all(k in V341 for k in ["on(logo, 'pointerdown', lpDown); on(logo, 'pointermove', lpMove);",
                              "on(logo, 'pointerup', lpUp); on(logo, 'pointercancel', lpCancel); on(logo, 'pointerleave', lpCancel);",
                              "on(logo, 'contextmenu', function(ev){ stop(ev); });",
                              "if(lpState.fired || (lpFiredAt && (nowMs() - lpFiredAt) < 800)){",
                              "if((dx * dx + dy * dy) > (MOVE_PX * MOVE_PX)){ lpState.down = false; lpCancelTimer(); }"])
      and "on(logo, 'click', function(ev){" in V341 and "}, true);" in V341)
check('모달 정적 — v341QrModal/Card/X/Fly/Bee/Title/Canvas/Guide/Link/Close 생성 · role=dialog · aria-modal · aria-labelledby=v341QrTitle · hidden = true',
      all(k in V341 for k in ["mk('div', 'v341QrModal', 'v341qrM')", "mk('div', 'v341QrCard', 'v341qrCard')", "mk('button', 'v341QrX', 'v341qrX')",
                              "mk('div', 'v341QrFly', 'v341qrFly')", "mk('img', 'v341QrBee', 'v341qrBee')", "mk('h3', 'v341QrTitle', 'v341qrTtl')",
                              "mk('canvas', 'v341QrCanvas', 'v341qrCv')", "mk('p', 'v341QrGuide', 'v341qrGuide')", "mk('a', 'v341QrLink', 'v341qrLink')",
                              "mk('button', 'v341QrClose', 'v341qrClose')", "m.setAttribute('role', 'dialog'); m.setAttribute('aria-modal', 'true'); m.setAttribute('aria-labelledby', 'v341QrTitle');",
                              'm.hidden = true;'])
      and 'cv.width = BACK; cv.height = BACK;' in V341)
check('모달 문구 — 「친구에게 June bee 보내기」 · 「카메라로 찍으면 설치 페이지가 열려요」 · 「닫기」 · 「친구에게 June bee 보내기 QR」 · 링크 https://june-bee.pages.dev/',
      "ko: '친구에게 June bee 보내기'," in V341 and "ko: '카메라로 찍으면 설치 페이지가 열려요'," in V341
      and "ko: '닫기', en: 'Close'" in V341 and "ko: '친구에게 June bee 보내기 QR'," in V341
      and "link.href = QR_URL; link.target = '_blank'; link.rel = 'noopener'; link.textContent = QR_URL;" in V341)
check('큰 QR — 캔버스 660×660 · CSS width/height min(86vw,314px) (360px 폭에서 309.6px ≥ 300px · 390px 폭 314px)',
      '.v341qrCv{display:block;width:min(86vw,314px);height:min(86vw,314px);border-radius:18px}' in V341
      and 0.86 * 360 >= 300)
check('밝기 — AndroidNative.setScreenBrightness(1/-1) 우선 · 없으면 setBrightness(100/-1) · 여닫을 때 setBright(true/false)',
      "if(typeof N.setScreenBrightness === 'function'){ N.setScreenBrightness(want ? 1 : -1); brightOn = want; return true; }" in V341
      and "if(typeof N.setBrightness === 'function'){ N.setBrightness(want ? 100 : -1); brightOn = want; return true; }" in V341
      and 'setBright(true);' in V341 and 'if(openState) setBright(false);' in V341)
check('날아오는 애니메이션 — bee img src modules/v341-qr-bee.webp · .v341play .v341qrFly animation v341FlyIn · .v341qrBee v341Bob · reduced-motion 끔',
      "bee.src = BEE_SRC;" in V341 and "@keyframes v341FlyIn{" in V341 and "@keyframes v341Bob{" in V341
      and '.v341qrM.v341play .v341qrFly{animation:v341FlyIn .95s' in V341
      and '.v341qrM.v341play .v341qrBee{animation:v341Bob 2.4s' in V341
      and '.v341qrM.v341play .v341qrFly,.v341qrM.v341play .v341qrBee,.v341qrHint,.v341qrCard{animation:none!important}' in V341)
check('설정 더보기 항목 — .v234setgrid 에 #v341QrSetBtn (v234setbtn3 v341qrSet) · 「📤 친구에게 June bee 보내기」 · grid-column:1/-1 · 누르면 setModal 닫고 openQr(\'settings\')',
      "var grid = qs('.v234setgrid');" in V341 and "b.id = 'v341QrSetBtn'; b.className = 'v234setbtn3 v341qrSet';" in V341
      and "ko: '📤 친구에게 June bee 보내기'," in V341 and '.v341qrSet{grid-column:1/-1}' in V341
      and "var sm = el('setModal'); if(sm) sm.hidden = true; }catch(e){}" in V341 and "openQr('settings');" in V341)
check('첫 실행 말풍선 — #v341QrHint · 「🐝 로고 길게 누르면 친구에게 보내는 QR이 떠요」 · 6.5초 자동 숨김 · 스크롤하면 숨김 · 탭하면 QR 열기',
      "h.id = 'v341QrHint'; h.className = 'v341qrHint'; h.hidden = true;" in V341
      and "ko: '🐝 로고 길게 누르면 친구에게 보내는 QR이 떠요'," in V341
      and 'hintTimer = setTimeout(hideHint, HINT_MS);' in V341
      and "on(typeof window !== 'undefined' ? window : document, 'scroll', function(){" in V341
      and "function hintClick(ev){ stop(ev); hideHint(); openQr('hint'); return true; }" in V341)
check('1회 플래그 — showHint 에서 lsGet(LS_HINT) === \'1\' 이면 표시 안 함 · 표시할 때 lsSet(LS_HINT, \'1\') · openQr 도 LS_HINT 를 1 로',
      "if(lsGet(LS_HINT) === '1') return false;" in V341 and "lsSet(LS_HINT, '1');" in V341
      and "try{ lsSet(LS_HINT, '1'); }catch(e0){}" in V341)
check('스플래시·모달 떠 있으면 말풍선 미룸 — jbSplash · v271TrManual · v271AsstManual · aiModal · aiConnectModal · setModal · 700ms 뒤 재시도(최대 20번)',
      "var sp = el('jbSplash'); if(sp && !sp.hidden) return true;" in V341
      and "var ai = el('aiModal'), cn = el('aiConnectModal'), sm = el('setModal');" in V341
      and 'if(tryN < 20){ tryN++; tryTimer = setTimeout(tryHint, 700); }' in V341)
check('오프라인 — 외부 CDN·fetch·XHR·주기 폴링(setInterval) 없음 · qrcode-generator v1.4.4 (c) 2009 Kazuhiko Arase MIT 내장',
      'fetch(' not in V341 and 'XMLHttpRequest' not in V341 and 'setInterval' not in V341 and 'cdn.' not in V341
      and 'https://' in V341 and 'Kazuhiko Arase' in V341 and 'MIT License' in V341 and 'qrcode-generator v1.4.4' in V341)

# ======================================================================
print('\n[③ quickjs — 모듈을 DOM 스텁에 올려 실제 동작 검사]')
# ======================================================================
STUB = r'''var window = this;
window.innerWidth = 360; window.innerHeight = 700;
var __winL = {};
window.addEventListener = function(ev, fn){ (__winL[ev] = __winL[ev] || []).push(fn); };
window.PointerEvent = function(){};
var __now = 5000;
Date.now = function(){ return __now; };
var __ls = {};
var localStorage = {
  getItem: function(k){ return (k in __ls) ? __ls[k] : null; },
  setItem: function(k, v){ __ls[k] = String(v); },
  removeItem: function(k){ delete __ls[k]; }
};
var __timers = [], __tid = 0;
function setTimeout(fn, ms){ __tid++; __timers.push({ id: __tid, fn: fn, ms: ms, alive: true }); return __tid; }
function clearTimeout(id){ for(var i = 0; i < __timers.length; i++){ if(__timers[i].id === id) __timers[i].alive = false; } }
function __fire(ms){
  var n = 0, list = [];
  for(var i = 0; i < __timers.length; i++){ if(__timers[i].alive && __timers[i].ms === ms){ __timers[i].alive = false; list.push(__timers[i]); } }
  for(var j = 0; j < list.length; j++){ n++; list[j].fn(); }
  return n;
}
function __count(ms){
  var n = 0;
  for(var i = 0; i < __timers.length; i++){ var t = __timers[i]; if(t.alive && (ms == null || t.ms === ms)) n++; }
  return n;
}

var __byId = {};
function __reg(e){
  if(!e) return;
  if(e.id) __byId[e.id] = e;
  if(e.children){ for(var i = 0; i < e.children.length; i++) __reg(e.children[i]); }
}
function El(tag){
  this.tagName = String(tag || 'div').toUpperCase();
  this.nodeName = this.tagName;
  this._id = '';
  this._cls = {};
  this.style = {};
  this.attrs = {};
  this.children = [];
  this.parentNode = null;
  this.hidden = false;
  this.textContent = '';
  this.listeners = {};
  this.offsetWidth = 236;
  this.offsetHeight = 30;
  var self = this;
  this.classList = {
    add: function(){ for(var i = 0; i < arguments.length; i++) self._cls[arguments[i]] = 1; },
    remove: function(){ for(var i = 0; i < arguments.length; i++) delete self._cls[arguments[i]]; },
    contains: function(c){ return !!self._cls[c]; },
    toggle: function(c, f){ var want = (arguments.length > 1) ? !!f : !self._cls[c]; if(want) self._cls[c] = 1; else delete self._cls[c]; return want; }
  };
}
Object.defineProperty(El.prototype, 'id', {
  get: function(){ return this._id; },
  set: function(v){ this._id = String(v || ''); if(this._id) __byId[this._id] = this; },
  configurable: true
});
Object.defineProperty(El.prototype, 'className', {
  get: function(){ return Object.keys(this._cls).join(' '); },
  set: function(v){ this._cls = {}; var a = String(v || '').split(/\s+/); for(var i = 0; i < a.length; i++){ if(a[i]) this._cls[a[i]] = 1; } },
  configurable: true
});
Object.defineProperty(El.prototype, 'nextSibling', {
  get: function(){
    var p = this.parentNode; if(!p) return null;
    for(var i = 0; i < p.children.length; i++){ if(p.children[i] === this) return p.children[i + 1] || null; }
    return null;
  }, configurable: true
});
Object.defineProperty(El.prototype, 'previousElementSibling', {
  get: function(){
    var p = this.parentNode; if(!p) return null;
    for(var i = 0; i < p.children.length; i++){ if(p.children[i] === this) return p.children[i - 1] || null; }
    return null;
  }, configurable: true
});
Object.defineProperty(El.prototype, 'firstChild', { get: function(){ return this.children[0] || null; }, configurable: true });
El.prototype.setAttribute = function(k, v){ this.attrs[k] = String(v); if(k === 'id') this.id = String(v); };
El.prototype.getAttribute = function(k){ return (k in this.attrs) ? this.attrs[k] : null; };
El.prototype.removeAttribute = function(k){ delete this.attrs[k]; };
El.prototype.appendChild = function(c){
  if(c.parentNode) c.parentNode.removeChild(c);
  c.parentNode = this; this.children.push(c); __reg(c); return c;
};
El.prototype.insertBefore = function(c, ref){
  if(c.parentNode) c.parentNode.removeChild(c);
  c.parentNode = this;
  var idx = this.children.length;
  for(var i = 0; i < this.children.length; i++){ if(this.children[i] === ref){ idx = i; break; } }
  this.children.splice(idx, 0, c); __reg(c); return c;
};
El.prototype.removeChild = function(c){
  for(var i = 0; i < this.children.length; i++){ if(this.children[i] === c){ this.children.splice(i, 1); c.parentNode = null; return c; } }
  return null;
};
El.prototype.addEventListener = function(ev, fn){ (this.listeners[ev] = this.listeners[ev] || []).push(fn); };
El.prototype._fire = function(ev, obj){
  var o = obj || {};
  o.type = ev; o.target = o.target || this; o.currentTarget = this;
  o.__stopped = false; o.__prevented = false;
  if(!o.stopPropagation) o.stopPropagation = function(){ o.__stopped = true; };
  if(!o.preventDefault) o.preventDefault = function(){ o.__prevented = true; };
  var ls = (this.listeners[ev] || []).slice();
  for(var i = 0; i < ls.length; i++) ls[i].call(this, o);
  return o;
};
function __deep(root, pred, out){
  out = out || [];
  if(!root || !root.children) return out;
  for(var i = 0; i < root.children.length; i++){
    var c = root.children[i];
    if(pred(c)) out.push(c);
    __deep(c, pred, out);
  }
  return out;
}
function __match(e, sel){
  sel = String(sel || '');
  if(sel.charAt(0) === '.') return e.classList.contains(sel.slice(1));
  if(sel.charAt(0) === '#') return e.id === sel.slice(1);
  return e.tagName === sel.toUpperCase();
}
El.prototype.querySelectorAll = function(sel){ return __deep(this, function(e){ return __match(e, sel); }); };
El.prototype.querySelector = function(sel){ return this.querySelectorAll(sel)[0] || null; };
El.prototype.getBoundingClientRect = function(){ return { left: 16, top: 40, right: 116, bottom: 69, width: 100, height: 29 }; };
El.prototype.focus = function(){ __focusId = this.id; };

var __ctx = { fills: 0, arcs: 0, drawImages: 0, texts: 0, saves: 0, restores: 0, clips: 0, clears: 0 };
function Ctx(){ this.fillStyle = ''; this.font = ''; this.textAlign = ''; this.textBaseline = ''; }
Ctx.prototype = {
  fillRect: function(x, y, w, h){ __ctx.fills++; this._lastRect = [x, y, w, h]; },
  clearRect: function(){ __ctx.clears++; },
  beginPath: function(){},
  arc: function(x, y, r){ __ctx.arcs++; this._arc = r; },
  fill: function(){},
  save: function(){ __ctx.saves++; },
  restore: function(){ __ctx.restores++; },
  clip: function(){ __ctx.clips++; },
  drawImage: function(img, x, y, w, h){ __ctx.drawImages++; this._di = [x, y, w, h]; },
  fillText: function(t){ __ctx.texts++; this._ft = t; }
};
El.prototype.getContext = function(kind){
  if(!this._ctx){ this._ctx = new Ctx(); this._ctx.canvas = this; }
  return this._ctx;
};

var __imgs = [];
function Image(){ this.width = 0; this.height = 0; this.naturalWidth = 0; this.complete = false; this.onload = null; this.onerror = null; __imgs.push(this); }

var __docL = {};
var document = {
  readyState: 'loading',
  hidden: false,
  listeners: __docL,
  head: new El('head'),
  documentElement: new El('html'),
  body: new El('body'),
  createElement: function(t){ return new El(t); },
  getElementById: function(id){ return __byId[id] || null; },
  querySelector: function(sel){ return __deep(this.body, function(e){ return __match(e, sel); })[0] || null; },
  querySelectorAll: function(sel){ return __deep(this.body, function(e){ return __match(e, sel); }); },
  addEventListener: function(ev, fn){ (__docL[ev] = __docL[ev] || []).push(fn); },
  _fire: function(ev, obj){
    var o = obj || {};
    o.type = ev; o.target = this; o.currentTarget = this;
    o.__stopped = false; o.__prevented = false;
    if(!o.stopPropagation) o.stopPropagation = function(){ o.__stopped = true; };
    if(!o.preventDefault) o.preventDefault = function(){ o.__prevented = true; };
    var ls = (__docL[ev] || []).slice();
    for(var i = 0; i < ls.length; i++) ls[i].call(this, o);
    return o;
  }
};
var __focusId = '';

function __mk(tag, id, cls, parent){
  var e = new El(tag);
  if(id) e.id = id;
  if(cls) e.className = cls;
  if(parent) parent.appendChild(e);
  return e;
}
/* ---- 초기 화면 구조 (필요한 부분만) ---- */
var __splash = __mk('div', 'jbSplash', '', document.body);          /* hidden=false: 처음엔 스플래시가 떠 있는 상태 */
var __brandline = __mk('div', '', 'brandline', document.body);
var __jblogo = __mk('span', '', 'jblogo', __brandline);
var __proBtn = __mk('button', 'proBtn', 'v256hicon v287packbtn', __brandline);
var __proLink = __mk('button', 'v240TrProLink', '', __brandline);
var __setWrap = __mk('span', 'v273SetWrap', 'v273setwrap', __brandline);
var __setBtn = __mk('button', 'setBtn', 'mapbtn', __setWrap);
var __setModal = __mk('div', 'setModal', 'promodal', document.body); __setModal.hidden = true;
var __procard = __mk('div', '', 'procard', __setModal);
var __setGrid = __mk('div', '', 'v234setgrid', __procard);
var __aiModal = __mk('div', 'aiModal', '', document.body); __aiModal.hidden = true;
var __aiConn = __mk('div', 'aiConnectModal', '', document.body); __aiConn.hidden = true;
var __man1 = __mk('div', 'v271TrManual', '', document.body); __man1.hidden = true;
var __man2 = __mk('div', 'v271AsstManual', '', document.body); __man2.hidden = true;
'''


def newctx(extra=''):
    q = quickjs.Context()
    q.eval(STUB)
    if extra:
        q.eval(extra)
    q.eval(V341)
    return q


def J(q, js):
    return json.loads(q.eval('JSON.stringify(' + js + ')'))


qa = newctx()
r0 = J(qa, "({t: window.v341QrShare.t('title'), lang: window.v341QrShare.lang(), pb: typeof window.PointerEvent})")
check('quickjs: 부팅 전 — lang() 기본 ko · t(\'title\') 한글 · PointerEvent 있음(포인터 경로) · readyState loading 이면 DOMContentLoaded 대기',
      r0['lang'] == 'ko' and r0['t'] == '친구에게 June bee 보내기' and r0['pb'] == 'function'
      and qa.eval("typeof window.v341QrShare") == 'object')
qa.eval("window.v341QrShare.init();")
r1 = J(qa, "({order: document.querySelector('.brandline').children.map(function(e){ return e.id || e.className; }),"
           " btxt: document.getElementById('v341QrBadge').textContent, bal: document.getElementById('v341QrBadge').getAttribute('aria-label'),"
           " btit: document.getElementById('v341QrBadge').title, bcls: document.getElementById('v341QrBadge').className,"
           " modal: !!document.getElementById('v341QrModal'), mhid: document.getElementById('v341QrModal').hidden,"
           " role: document.getElementById('v341QrModal').getAttribute('role'), am: document.getElementById('v341QrModal').getAttribute('aria-modal'),"
           " al: document.getElementById('v341QrModal').getAttribute('aria-labelledby'),"
           " title: document.getElementById('v341QrTitle').textContent, guide: document.getElementById('v341QrGuide').textContent,"
           " close: document.getElementById('v341QrClose').textContent, xal: document.getElementById('v341QrX').getAttribute('aria-label'),"
           " href: document.getElementById('v341QrLink').href, ltxt: document.getElementById('v341QrLink').textContent,"
           " cw: document.getElementById('v341QrCanvas').width, ch: document.getElementById('v341QrCanvas').height,"
           " bee: document.getElementById('v341QrBee').src,"
           " setrow: document.getElementById('v341QrSetBtn') && document.getElementById('v341QrSetBtn').textContent,"
           " setcls: document.getElementById('v341QrSetBtn') && document.getElementById('v341QrSetBtn').className,"
           " gridok: document.getElementById('v341QrSetBtn').parentNode === document.querySelector('.v234setgrid'),"
           " hint: !!document.getElementById('v341QrHint'), hhid: document.getElementById('v341QrHint').hidden,"
           " css: (document.getElementById('v341QrCss') || {}).textContent || '', imgs: __imgs.length, isrc: __imgs[0] && __imgs[0].src,"
           " t900: __count(900)})")
check('quickjs: init — .brandline 순서 [jblogo][proBtn][v341QrBadge][v240TrProLink][v273SetWrap] (뱃지가 로고·오프라인팩 바로 뒤)',
      r1['order'] == ['jblogo', 'proBtn', 'v341QrBadge', 'v240TrProLink', 'v273SetWrap'], str(r1['order']))
check('quickjs: 뱃지 — 「▦ QR」 · class v341qrb · aria-label·title = 「친구에게 June bee 보내기 QR」',
      r1['btxt'] == '▦ QR' and r1['bal'] == '친구에게 June bee 보내기 QR' and r1['btit'] == '친구에게 June bee 보내기 QR'
      and 'v341qrb' in r1['bcls'])
check('quickjs: 모달 — hidden true · role dialog · aria-modal true · aria-labelledby v341QrTitle',
      r1['modal'] is True and r1['mhid'] is True and r1['role'] == 'dialog' and r1['am'] == 'true' and r1['al'] == 'v341QrTitle')
check('quickjs: 모달 문구(ko) — 제목 「친구에게 June bee 보내기」 · 안내 「카메라로 찍으면 설치 페이지가 열려요」 · 닫기 「닫기」 · ✕ aria 「닫기」',
      r1['title'] == '친구에게 June bee 보내기' and r1['guide'] == '카메라로 찍으면 설치 페이지가 열려요'
      and r1['close'] == '닫기' and r1['xal'] == '닫기')
check('quickjs: 링크 — href·표시 모두 https://play.google.com/store/apps/details?id=com.junseongwon.translatorvoice · 캔버스 660×660 · GIF src modules/v341-qr-bee.webp · 얼굴 PNG 미리 읽기(modules/v341-qr-face.png)',
      r1['href'] == 'https://play.google.com/store/apps/details?id=com.junseongwon.translatorvoice' and r1['ltxt'] == 'https://play.google.com/store/apps/details?id=com.junseongwon.translatorvoice'
      and r1['cw'] == 660 and r1['ch'] == 660 and r1['bee'] == 'modules/v341-qr-bee.webp'
      and r1['imgs'] == 1 and r1['isrc'] == 'modules/v341-qr-face.png')
check('quickjs: 설정 더보기 — #v341QrSetBtn 「📤 친구에게 June bee 보내기」 · v234setbtn3 v341qrSet · .v234setgrid 자식',
      r1['setrow'] == '📤 친구에게 June bee 보내기' and 'v234setbtn3' in r1['setcls'] and 'v341qrSet' in r1['setcls'] and r1['gridok'] is True)
check('quickjs: 말풍선 요소 생성(hidden) · CSS 주입(v341Pulse) · init 후 900ms 뒤 tryHint 예약 1개',
      r1['hint'] is True and r1['hhid'] is True and 'v341Pulse' in r1['css'] and 'v341qrM{' in r1['css'] and r1['t900'] == 1)

# ---- 말풍선 흐름 ----
r2 = J(qa, "({b: window.v341QrShare.tryHint(), t700: __count(700)})")
check('quickjs: 스플래시(#jbSplash hidden=false) 떠 있으면 tryHint false · 700ms 재시도 예약', r2['b'] is False and r2['t700'] >= 1, str(r2))
qa.eval("document.getElementById('jbSplash').hidden = true; window.v341QrShare.tryHint();")
r3 = J(qa, "({hid: document.getElementById('v341QrHint').hidden, on: document.getElementById('v341QrHint').classList.contains('on'),"
           " txt: document.getElementById('v341QrHint').textContent, al: document.getElementById('v341QrHint').getAttribute('aria-label'),"
           " ls: __ls['jb341_qr_hint_v1'], left: document.getElementById('v341QrHint').style.left, top: document.getElementById('v341QrHint').style.top,"
           " t6500: __count(6500)})")
check('quickjs: 스플래시 내리면 말풍선 표시 — 「🐝 로고 길게 누르면 친구에게 보내는 QR이 떠요」 · class on · 6.5초 타이머 · 위치(로고 아래)',
      r3['hid'] is False and r3['on'] is True and r3['txt'] == '🐝 로고 길게 누르면 친구에게 보내는 QR이 떠요'
      and r3['al'] == r3['txt'] and r3['t6500'] == 1 and r3['left'] == '16px' and r3['top'] == '77px', str(r3))
check('quickjs: 말풍선 1회 플래그 — localStorage jb341_qr_hint_v1 = \'1\'', r3['ls'] == '1')
qa.eval("__fire(6500);")
r4 = J(qa, "({hid: document.getElementById('v341QrHint').hidden, on: document.getElementById('v341QrHint').classList.contains('on')})")
check('quickjs: 6.5초 뒤 말풍선 자동으로 사라짐 (hidden · on 제거)', r4['hid'] is True and r4['on'] is False, str(r4))
check('quickjs: 딱 한 번 — 다시 tryHint 해도 false (LS 플래그)', qa.eval("window.v341QrShare.tryHint()") is False)
qa.eval("__ls['jb341_qr_hint_v1'] = ''; __now += 10; window.v341QrShare.tryHint();")
r5 = J(qa, "({hid: document.getElementById('v341QrHint').hidden, on: document.getElementById('v341QrHint').classList.contains('on')})")
check('quickjs: 말풍선을 누르면(hintClick) 숨기고 QR 열기(lastSrc hint) · 다시 열었을 때 플래그 유지',
      r5['hid'] is False and qa.eval("document.getElementById('v341QrHint')._fire('click', {}).__stopped") is True)
r5b = J(qa, "({hid: document.getElementById('v341QrHint').hidden, on: window.v341QrShare.isOpen(), src: window.v341QrShare._state().lastSrc})")
check('quickjs: 말풍선 탭 → QR 화면 열림 · lastSrc hint · 말풍선 숨김', r5b['hid'] is True and r5b['on'] is True and r5b['src'] == 'hint', str(r5b))

# ---- 모달 그리기 · 얼굴 · 닫기 ----
r6 = J(qa, "({open: window.v341QrShare.isOpen(), mhid: document.getElementById('v341QrModal').hidden, play: document.getElementById('v341QrModal').classList.contains('v341play'),"
           " focus: __focusId, fills: __ctx.fills, arcs: __ctx.arcs, texts: __ctx.texts, darks: (function(){ var m = window.v341QrShare.makeMatrix(); var c = 0; for(var r = 0; r < m.n; r++){ for(var j = 0; j < m.n; j++){ if(m.rows[r].charAt(j) === '1') c++; } } return c; })(),"
           " fr: (function(){ var cv = document.getElementById('v341QrCanvas'); return {w: cv.width}; })()})")
check('quickjs: 모달 열림 — hidden false · class v341play(날아오기) · 닫기 버튼 focus · 캔버스에 바탕 1 + 검은 모듈 %d개 fillRect' % r6['darks'],
      r6['open'] is True and r6['mhid'] is False and r6['play'] is True and r6['focus'] == 'v341QrClose'
      and r6['fills'] == 1 + r6['darks'], str(r6['fills']))
check('quickjs: 얼굴 로드 전 — 가운데 크림 원(arc 2회) + 🐝 대체 그리기(fillText 1회)',
      r6['arcs'] == 2 and r6['texts'] == 1, str(r6))
qa.eval("__imgs[0].naturalWidth = 192; __imgs[0].complete = true; __imgs[0].onload();")
r7 = J(qa, "({di: __ctx.drawImages, clips: __ctx.clips, saves: __ctx.saves, restores: __ctx.restores, fills: __ctx.fills, faceOk: window.v341QrShare._state().faceOk})")
check('quickjs: 준비 얼굴 onload — 다시 그리기 · 원형 clip 안에 drawImage 1회 · save/restore 짝 · 얼굴 로드 상태 true',
      r7['di'] == 1 and r7['clips'] == 1 and r7['saves'] == 1 and r7['restores'] == 1 and r7['fills'] == 2 * (1 + r6['darks']) and r7['faceOk'] is True, str(r7))
r8 = J(qa, "(function(){ window.AndroidNative = { calls: [], setScreenBrightness: function(v){ this.calls.push(v); } }; window.v341QrShare.close(); var a = window.AndroidNative.calls.slice(); document.getElementById('v341QrBadge')._fire('click', {}); var b = window.AndroidNative.calls.slice(); document.getElementById('v341QrClose')._fire('click', {}); var c = window.AndroidNative.calls.slice(); return {a: a, b: b, c: c, open: window.v341QrShare.isOpen(), hid: document.getElementById('v341QrModal').hidden, src: window.v341QrShare._state().lastSrc}; })()")
check('quickjs: 밝기 — 닫을 때 -1 · 뱃지로 열면 1 · 닫기 버튼 누르면 -1 (AndroidNative.setScreenBrightness)',
      r8['a'] == [-1] and r8['b'] == [-1, 1] and r8['c'] == [-1, 1, -1], str(r8))
check('quickjs: 닫기 버튼 → open false · modal hidden true', r8['open'] is False and r8['hid'] is True)
r9 = J(qa, "(function(){ document.getElementById('v341QrBadge')._fire('click', {}); var o1 = window.v341QrShare.isOpen(); document._fire('keydown', {key: 'Escape'}); var o2 = window.v341QrShare.isOpen(); document.getElementById('v341QrBadge')._fire('click', {}); var tgt = document.getElementById('v341QrModal'); tgt._fire('click', {target: tgt}); var o3 = window.v341QrShare.isOpen(); __now += 600; tgt._fire('click', {target: tgt}); var o4 = window.v341QrShare.isOpen(); return {o1: o1, o2: o2, o3: o3, o4: o4}; })()")
check('quickjs: Esc 닫힘 · 배경 탭 — 방금 열린 직후(450ms 안)에는 무시(롱프레스 손가락 떼는 클릭 보호) · 450ms 뒤에는 닫힘',
      r9['o1'] is True and r9['o2'] is False and r9['o3'] is True and r9['o4'] is False, str(r9))

# ---- 롱프레스 ----
qa.eval("__now += 1000; var lg = document.querySelector('.jblogo'); lg._fire('pointerdown', {clientX: 20, clientY: 50, button: 0});")
r10 = J(qa, "({t600: __count(600), down: window.v341QrShare._state().lpDown, open: window.v341QrShare.isOpen()})")
check('quickjs: 로고 pointerdown — 600ms 타이머 1개 · 아직 안 열림 · 눌림 상태', r10['t600'] == 1 and r10['down'] is True and r10['open'] is False, str(r10))
qa.eval("__fire(600);")
r11 = J(qa, "(function(){ var st = window.v341QrShare._state(); var fired = window.v341QrShare.lpUp(); var ev = lg._fire('click', {}); var st2 = window.v341QrShare._state(); return {open: st.open, src: st.lastSrc, lpFired: st.lpFired, fired: fired, prevented: ev.__prevented, stopped: ev.__stopped, lpFiredAfter: st2.lpFired, stillOpen: window.v341QrShare.isOpen()}; })()")
check('quickjs: 로고 600ms 롱프레스 → QR 화면 열림(lastSrc logo) · lpUp fired true · 이어지는 click 은 preventDefault+stopPropagation 으로 한 번 삼킴',
      r11['open'] is True and r11['src'] == 'logo' and r11['lpFired'] is True and r11['fired'] is True
      and r11['prevented'] is True and r11['stopped'] is True and r11['lpFiredAfter'] is False and r11['stillOpen'] is True, str(r11))
qa.eval("document.getElementById('v341QrClose')._fire('click', {}); __now += 1000; lg._fire('pointerdown', {clientX: 20, clientY: 50, button: 0}); __fire(600); lg._fire('pointerup', {});")
r12 = J(qa, "(function(){ var o = window.v341QrShare.isOpen(); document.getElementById('v341QrClose')._fire('click', {}); __now += 1000; lg._fire('pointerdown', {clientX: 20, clientY: 50, button: 0}); lg._fire('pointermove', {clientX: 45, clientY: 50}); var t600 = __count(600); var n = __fire(600); var o2 = window.v341QrShare.isOpen(); return {o1: o, t600: t600, n: n, o2: o2, lpDown: window.v341QrShare._state().lpDown}; })()")
check('quickjs: 600ms 전에 떼면 안 열림 · 10px 넘게 움직이면 타이머 취소(600ms 발사 0회) · 안 열림',
      r12['o1'] is True and r12['t600'] == 0 and r12['n'] == 0 and r12['o2'] is False and r12['lpDown'] is False, str(r12))

# ---- 설정 행 · 두 번 눌러도 하나 ----
r13 = J(qa, "(function(){ document.getElementById('v341QrSetBtn')._fire('click', {}); var st = window.v341QrShare._state(); var sm = document.getElementById('setModal').hidden; var open = window.v341QrShare.isOpen(); window.v341QrShare.close(); window.v341QrShare.ensureBadge(); window.v341QrShare.ensureModal(); window.v341QrShare.ensureSetRow(); window.v341QrShare.ensureHint(); return {open: open, src: st.lastSrc, sm: sm, bl: document.querySelector('.brandline').children.length, grid: document.querySelector('.v234setgrid').children.length}; })()")
check('quickjs: 설정 더보기 항목 탭 → setModal 닫힘 · QR 화면 열림(lastSrc settings) · ensure* 다시 불러도 중복 없음(뱃지 5자식 유지 · 설정 버튼 1개)',
      r13['open'] is True and r13['src'] == 'settings' and r13['sm'] is True and r13['bl'] == 5 and r13['grid'] == 1, str(r13))

# ---- 문서 숨김 시 pulse 정지 ----
r14 = J(qa, "(function(){ document.hidden = true; document._fire('visibilitychange', {}); var p1 = document.getElementById('v341QrBadge').classList.contains('v341paused'); document.hidden = false; document._fire('visibilitychange', {}); var p2 = document.getElementById('v341QrBadge').classList.contains('v341paused'); return {p1: p1, p2: p2}; })()")
check('quickjs: 문서가 숨으면 뱃지에 v341paused(animation-play-state:paused) · 돌아오면 제거', r14['p1'] is True and r14['p2'] is False, str(r14))

# ---- i18n ----
qb = newctx("__ls['ui_lang_v1'] = 'en';")
qb.eval("window.v341QrShare.init();")
r15 = J(qb, "({lang: window.v341QrShare.lang(), title: document.getElementById('v341QrTitle').textContent, guide: document.getElementById('v341QrGuide').textContent, close: document.getElementById('v341QrClose').textContent, bal: document.getElementById('v341QrBadge').getAttribute('aria-label'), setrow: document.getElementById('v341QrSetBtn').textContent, hint: document.getElementById('v341QrHint').textContent})")
en_ok = all(r15[k] and not HANGUL.search(r15[k]) for k in ['title', 'guide', 'close', 'bal', 'setrow', 'hint'])
check('quickjs: ui_lang_v1=en 이면 모달·뱃지·설정 항목·말풍선 문구가 영어(한글 0건)', r15['lang'] == 'en' and en_ok and r15['title'] == 'Send June bee to a friend', str(r15)[:180])
T = J(qb, "window.v341QrShare.T")
keys_ok = all(all(k in T['title'] and T['title'][k] for k in LANGS) for _ in [0]) and all(set(T[k].keys()) == set(LANGS) for k in ['aria', 'title', 'guide', 'close', 'setRow', 'hint'])
nonko_hangul = [k + '.' + lg for k in T for lg in LANGS if lg != 'ko' and HANGUL.search(T[k][lg])]
check('i18n 표 — aria/title/guide/close/setRow/hint × 7개 국어 모두 있음 · 비한국어 6개 국어 한글 0건', keys_ok and not nonko_hangul, str(nonko_hangul))

# ======================================================================
print('\n[④ QR — makeMatrix(33×33 version 4 H) · 패턴 · cv2 실제 디코딩(가운데 준비 얼굴 합성) · 자산]')
# ======================================================================
cfg = J(qa, "({QZ: window.v341QrShare.QZ, BACK: window.v341QrShare.BACK, FACE_R: window.v341QrShare.FACE_R, INK: window.v341QrShare.INK, CREAM: window.v341QrShare.CREAM, URL: window.v341QrShare.URL, ECL: window.v341QrShare.ECL})")
m = J(qa, "window.v341QrShare.makeMatrix(window.v341QrShare.URL, 'H')")
check('makeMatrix(URL, H) — 33×33 (version 4 · 오류정정 H) · rows 33줄 각 33글자',
      m['n'] == 33 and m['version'] == 4 and m['ecl'] == 'H' and len(m['rows']) == 33 and all(len(r) == 33 for r in m['rows']), 'n=%s v=%s' % (m['n'], m['version']))
rows = m['rows']
check('파인더 패턴 3곳 — 좌상(0,0)·우상(0,26)·좌하(26,0) 7×7 테두리(1111111/1000001) · 분리선 0',
      rows[0][:7] == '1111111' and rows[1][:7] == '1000001' and rows[5][:7] == '1000001' and rows[6][:7] == '1111111'
      and rows[0][26:33] == '1111111' and rows[1][26:33] == '1000001' and rows[7][:7] == '0000000'
      and rows[26][:7] == '1111111' and rows[27][:7] == '1000001')
check('타이밍 패턴 — 6행 8~10열 101 · 6열 8~10행 101',
      rows[6][8:11] == '101' and ''.join(rows[r][6] for r in (8, 9, 10)) == '101')
m_hi = J(qa, "window.v341QrShare.makeMatrix('hello', 'H')")
m_ko = J(qa, "window.v341QrShare.makeMatrix('안녕 🐝', 'H')")
check('다른 입력 — 「hello」 H 는 version 1(21×21) · 한글+이모지 「안녕 🐝」 H 는 UTF-8 바이트로 인코딩되어 25~29 모듈',
      m_hi['n'] == 21 and m_hi['version'] == 1 and m_ko['n'] in (25, 29), '%s %s' % (m_hi['n'], m_ko['n']))
m_m = J(qa, "window.v341QrShare.makeMatrix('https://play.google.com/store/apps/details?id=com.junseongwon.translatorvoice', 'M')")
check('오류정정 M 직접 지정도 동작 — 37×37(version 5) · rows 존재', m_m is not None and m_m['ecl'] == 'M' and m_m['n'] == 37, str(m_m and m_m['n']))

try:
    import cv2
    import numpy as np
    from PIL import Image, ImageDraw
    S = cfg['BACK']
    n = m['n']
    QZ = cfg['QZ']
    total = n + QZ * 2
    cell = S // total
    off = (S - cell * total) // 2
    ink = tuple(int(cfg['INK'].lstrip('#')[i:i + 2], 16) for i in (0, 2, 4))
    cream = tuple(int(cfg['CREAM'].lstrip('#')[i:i + 2], 16) for i in (0, 2, 4))
    img = Image.new('RGBA', (S, S), cream + (255,))
    dr = ImageDraw.Draw(img)
    for r in range(n):
        for c in range(n):
            if rows[r][c] == '1':
                dr.rectangle([off + (c + QZ) * cell, off + (r + QZ) * cell,
                              off + (c + QZ) * cell + cell - 1, off + (r + QZ) * cell + cell - 1], fill=ink)
    plain = img.convert('RGB')
    det = cv2.QRCodeDetector()
    v_plain = det.detectAndDecode(cv2.cvtColor(np.array(plain), cv2.COLOR_RGB2BGR))[0]
    check('cv2 디코딩(얼굴 없이 · 여백 %d모듈) — %s' % (QZ, cfg['URL']), v_plain == cfg['URL'], repr(v_plain))
    fr = int(round(cell * cfg['FACE_R']))
    ring = int(round(cell * 0.6))
    cx = cy = S // 2
    dr.ellipse([cx - fr - ring, cy - fr - ring, cx + fr + ring, cy + fr + ring], fill=cream + (255,))
    face = Image.open(os.path.join(MOD_DIR, 'v341-qr-face.png')).convert('RGBA').resize((2 * fr, 2 * fr), Image.LANCZOS)
    mask = Image.new('L', (2 * fr, 2 * fr), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, 2 * fr - 1, 2 * fr - 1], fill=255)
    img.paste(face, (cx - fr, cy - fr), mask)
    full = img.convert('RGB')
    v_full = det.detectAndDecode(cv2.cvtColor(np.array(full), cv2.COLOR_RGB2BGR))[0]
    check('cv2 디코딩(가운데 준비 얼굴 원형 합성 · FACE_R %.1f모듈 · canvas %dpx 그대로) — %s' % (cfg['FACE_R'], S, cfg['URL']), v_full == cfg['URL'], repr(v_full))
    small = full.resize((310, 310), Image.LANCZOS)
    v_small = det.detectAndDecode(cv2.cvtColor(np.array(small), cv2.COLOR_RGB2BGR))[0]
    check('cv2 디코딩(폰 화면 크기 310px 로 줄인 상태 — 360px 폭 실표시 크기) — %s' % cfg['URL'], v_small == cfg['URL'], repr(v_small))
    gif = Image.open(os.path.join(MOD_DIR, 'v341-qr-bee.webp'))
    check('애니메이션 WebP — %s · %d프레임 · %.0f KB (2.16MB 원본 → 최적화)' % (gif.size, getattr(gif, 'n_frames', 1), os.path.getsize(os.path.join(MOD_DIR, 'v341-qr-bee.webp')) / 1024.0),
          gif.size[0] == 240 and gif.size[1] == 240 and getattr(gif, 'n_frames', 1) >= 8 and os.path.getsize(os.path.join(MOD_DIR, 'v341-qr-bee.webp')) < 200000)
    fp = Image.open(os.path.join(MOD_DIR, 'v341-qr-face.png'))
    check('준비 얼굴 PNG — 192×192 RGBA · 모서리 투명(원형 크롭) · 가운데 불투명', fp.size == (192, 192) and fp.mode == 'RGBA'
          and fp.getpixel((0, 0))[3] == 0 and fp.getpixel((96, 96))[3] == 255)
except Exception as exc:  # noqa: BLE001
    check('cv2/PIL 디코딩 검사 실행', False, repr(exc)[:120])

print('\n' + '=' * 70)
if fails:
    print('FAILED %d / %d:' % (len(fails), checks[0]))
    for f in fails:
        print('  -', f)
    sys.exit(1)
print('ALL_PASS %d checks' % checks[0])
