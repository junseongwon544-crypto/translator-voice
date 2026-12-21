# -*- coding: utf-8 -*-
"""v216 검사 — 🪭 진짜 부채 펼침 · 🔒 지문 즉시 잠금 해제 + 투명 '비밀번호 열기' · ⭐ 미슐랭 인앱 카드 ·
   🧳 '원터치 또는 꾹 누르기' · 🌤️/🆘 원형 아이콘 크기 통일 + SOS 우측 하단 고정

  · 부채꼴 퀵 메뉴: 첫 아이콘은 허브에서 반지름 방향, 다음 아이콘은 앞 아이콘 각도(--da)에서 rotate(0)까지
    부챗살처럼 한 겹씩 펴진다 (transform-origin = 허브 중심 · 80ms 간격 · .30s · 4개 0.54s)
  · >14px 드래그 시 v214 순서 바꾸기 전환·경계 clamp 그대로
  · 여권 정보·위젯 출국심사 잠금: 열면 지문·얼굴 인증(AndroidNative.passportUnlock)을 즉시 호출,
    화면에는 투명한 어두운 백드롭 위 '비밀번호 열기' 글씨만. 누르면 4자리 PIN 칸, 취소 시 '지문으로 다시 열기'·'비밀번호 열기'
  · 레스토랑 부채꼴의 미슐랭 → 앱 안 카드 목록 모달 (GPS/도시 검색 → AI 가이드 데이터, ⭐1~3스타·😋 빕 구르망·🍽️ 셀렉티드,
    대표 메뉴·예상 가격·예약 팁, 🗺️ 구글 지도 열기, 📖 공식 사이트 https://guide.michelin.com, 안내 문구)
  · 여행 비서 원형 허브 위 안내 = '원터치 또는 꾹 누르기' 한 줄 (7개 국어)
  · 🌤️·🆘 96px · 48px (좁은 폰 76px · 38px) — 6개 허브와 동일, 🆘 는 항상 하단 행 우측 끝 고정
  · versionCode 248 / versionName 1.0.108 · v216 공지 카드 7개 국어 · index.html == assets/index.html

  python3 tests/v216_fan_fold_and_bio_lock.py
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

NONKO = ['en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uac00-\ud7af]')
checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-72s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-72s %s' % (name, detail))


def cut(a, b, src):
    i = src.find(a)
    if i < 0:
        return ''
    j = src.find(b, i)
    return src[i:j] if j >= 0 else src[i:]


def block(a, b, src=None):
    src = html if src is None else src
    i = src.find(a)
    if i < 0:
        return ''
    j = src.find(b, i + len(a))
    return src[i:j] if j >= 0 else src[i:]


def brace_src(src, header):
    i = src.find(header)
    if i < 0:
        return ''
    k = src.find('{', i)
    depth = 0
    q = ''
    while k < len(src):
        c = src[k]
        if q:
            if c == '\\':
                k += 2
                continue
            if c == q:
                q = ''
        else:
            if c in ('"', "'", '`'):
                q = c
            elif c == '{':
                depth += 1
            elif c == '}':
                depth -= 1
                if depth == 0:
                    return src[i:k + 1]
        k += 1
    return ''


def func_src(src, name):
    return brace_src(src, 'function ' + name + '(')


print('v216 검사 —', path)

# ======================================================================
print('\n[① 버전 · 파일 · 문법]')
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([\d.]+)"', GRADLE_TXT)
check('gradle versionCode 308', vc is not None and int(vc.group(1)) == 308, vc.group(1) if vc else '')
check('gradle versionName 1.0.108', vn is not None and vn.group(1) == '1.0.108', vn.group(1) if vn else '')
check('푸터 1.0.108', '<div class="footver">June bee Version 1.0.108</div>' in html)
check('여행비서 버전 표기 1.0.108', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.108<', html) is not None)
check('appVersion 7개 국어 = 1.0.108',
      re.search(r"appVersion:\{ko:'June bee Version 1\.0\.108'[^}]*es:'June bee Version 1\.0\.108'\}", html) is not None)
check('1.0.108 는 9군데 (푸터·여행비서·appVersion 7개)', html.count('1.0.108') == 9, str(html.count('1.0.108')))
check('v216 공지 카드 7개 국어', html.count('✨ June bee v216 ') == 7, str(html.count('✨ June bee v216 ')))
cards = re.findall(r'✨ June bee v216 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v216 공지 카드 7장 추출', len(cards) == 7, str(len(cards)))
badc = [c[:24] for idx, c in enumerate(cards) if idx > 0 and HANGUL.search(c)]
check('v216 공지 비한국어 6장 한국어 0건', len(cards) == 7 and not badc, str(badc[:3]))
check('v216 공지가 각 언어 v217 카드 바로 뒤(v215 카드보다 앞) · 한국어 안내에 부채·비밀번호 열기·미슐랭·원터치',
      html.find('✨ June bee v216 ') < html.find('✨ June bee v215 ')
      and html.count('✨ June bee v217 ') == 7
      and len(cards) == 7 and '비밀번호 열기' in cards[0] and '미슐랭' in cards[0] and '원터치 또는 꾹 누르기' in cards[0] and '부채' in cards[0])
check('v216 공지 비한국어 안내에 Mic/Password/Michelin/Tap 문구', all(
      any(k in cards[i] for k in ks) for i, ks in [(1, ['Unlock with Password', 'Michelin', 'Tap or Press & Hold']),
                                                   (2, ['パスワードで開く', 'ミシュラン', 'タップまたは長押し']),
                                                   (3, ['用密码打开', '米其林', '轻点或长按']),
                                                   (4, ['เปิดด้วยรหัสผ่าน', 'มิชลิน', 'แตะหรือกดค้าง']),
                                                   (5, ['Mở bằng mật khẩu', 'Michelin', 'Chạm hoặc nhấn giữ']),
                                                   (6, ['Abrir con contraseña', 'Michelin', 'Toca o mantén pulsado'])]))
if os.path.exists(ASSETS):
    check('assets/index.html 과 바이트 동일', open(ASSETS, 'rb').read() == open(path, 'rb').read())
else:
    check('assets/index.html 과 바이트 동일', False, '없음')
blocks_js = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js = True
for bi, b in enumerate(blocks_js):
    try:
        esprima.parseScript(b)
    except Exception as e:
        ok_js = False
        print('     esprima block %d:' % bi, str(e)[:160])
check('esprima — 모든 <script>', ok_js, '스크립트 %d블록' % len(blocks_js))

# ======================================================================
print('\n[② 🪭 진짜 부채 펼침 — CSS · JS]')
css = html[:html.find('</style>')]
v215css = cut('/* ==== v215 🪭 부드러운 부채꼴 퀵 메뉴', '/* ==== /v215 ==== */', css)
check('v216 부채 펴기 — transform-origin 허브 중심 · rotate(--da) 시작 · .30s · 80ms 스태거',
      'transform-origin:var(--dx,0px) var(--dy,0px)' in v215css
      and 'transform:rotate(var(--da,0deg)) translate(-50%,-50%) scale(.86)' in v215css
      and 'transition:transform .30s cubic-bezier(.22,.72,.2,1)' in v215css
      and 'transition-delay:calc(var(--i,0) * 80ms)' in v215css
      and 'opacity:0' in v215css)
check('첫 아이콘은 허브에서 반지름 방향(.v216fanFirst) · 나온 뒤 rotate(0deg) translate(-50%,-50%) scale(1)',
      '.v215fanItem.v216fanFirst{transform:rotate(0deg) translate(calc(-50% + var(--dx,0px)),calc(-50% + var(--dy,0px))) scale(.3)}' in v215css
      and '#v215Fan.show .v215fanItem{opacity:1;transform:rotate(0deg) translate(-50%,-50%) scale(1)}' in v215css
      and '#v215Fan.show #v215FanHub{opacity:1;transform:translate(-50%,-50%) scale(1)}' in v215css)
check('겹침 순서 z-index(앞 아이콘이 위) · 닫을 때는 지연 없이 .14s 로 접힘 · 감속 모션 배려',
      'z-index:calc(20 - var(--i,0))' in v215css
      and '#v215Fan:not(.show) .v215fanItem{transition-delay:0s;transition-duration:.14s}' in v215css
      and 'prefers-reduced-motion:reduce' in v215css)
check('예전 한꺼번에 팡 튀어나오던 26ms 스태거 · .38s 없음', '26ms' not in v215css and 'transform .38s' not in v215css)
check('JS — 첫 아이콘 data-v216-from="hub" · 다음은 "prev" + 앞 아이콘 각도 차이 --da 계산(atan2, -180~180 정규화)',
      "' data-v216-from=\"' + (i === 0 ? 'hub' : 'prev') + '\"'" in html
      and "class=\"v215fanItem' + (i === 0 ? ' v216fanFirst' : '') + v287cls + '\" data-v215-item=\"" in html
      and 'var aPrev = Math.atan2(layout[i - 1].y - c.y, layout[i - 1].x - c.x);' in html
      and 'var aCur = Math.atan2(p.y - c.y, p.x - c.x);' in html
      and 'da = (aPrev - aCur) * 180 / Math.PI;' in html
      and "while(da > 180) da -= 360;" in html and "while(da < -180) da += 360;" in html
      and "--da:' + da + 'deg;" in html)
check('v214 드래그 전환 경계(>14px · MOVE_PX = 14)와 경계 clamp 유지',
      'MOVE_PX = 14' in html and 'x = Math.max(pad, Math.min(vw - pad, x));' in html
      and 'y = Math.max(pad, Math.min(vh - pad, y));' in html and 'window.__v215FanOpen(drag.el, drag.id)' in html)

# ======================================================================
print('\n[③ 🔒 지문 즉시 잠금 해제 · 투명 백드롭 위 \'비밀번호 열기\' 글씨만]')
VAULT_HTML = block('<!-- ==== v202 잠금 화면', '</div>\n</div>\n<!-- ==== /v169 🔒 오프라인 서류 금고', html)
LOCK_CARD = block('<div id="vaultLockCard">', '</div>\n  </div>\n</div>', html)
check('mk #vaultLock — 투명 백드롭 위에 #vaultLockPinLink = 비밀번호 열기 글씨 버튼',
      'id="vaultLock"' in html and 'id="vaultLockPinLink">비밀번호 열기</button>' in LOCK_CARD
      and 'id="vaultLockPinBox" hidden' in LOCK_CARD and 'id="vaultLockBio" hidden' in LOCK_CARD)
check('mk 아이콘·설명문구·지문 안내·닫기 버튼은 CSS 로 숨김 (카드 박스·테두리·배경 투명) — 글씨만',
      '#vaultLockIcon,#vaultLockTx,#vaultLockBioNote,#vaultLockClose{display:none}' in css
      and '#vaultLockCard{width:100%;max-width:340px;display:flex;flex-direction:column;gap:10px;align-items:center;\n    background:transparent;border:0;border-radius:0;padding:0;box-shadow:none}' in css
      and '#vaultLock{position:absolute;inset:0;z-index:40;display:flex;align-items:flex-end;justify-content:center;\n    padding:0 20px calc(46px + env(safe-area-inset-bottom,0px));background:rgba(8,12,22,.55)}' in css)
check('css — #vaultLockPinLink 테두리·배경 없음(border:0;background:transparent;box-shadow:none) · #vaultLockBio[hidden] 숨김 · PIN 칸 숨김',
      '#vaultLockPinLink{align-self:center;border:0;background:transparent;box-shadow:none;color:#fff;font-family:inherit;' in css
      and '#vaultLockPinBox[hidden]{display:none}' in css and '#vaultLockPinLink[hidden]{display:none}' in css
      and '#vaultLockBio[hidden]{display:none}' in css)
GATE = func_src(html, 'v202LockGate')
check('js v202LockGate — 열 때 PIN 칸 숨김 · 비밀번호 열기 글씨 보임 · 지문/안내 숨김 · 앱이면 지문·얼굴 인증 즉시 호출',
      'var pb = document.getElementById(\'vaultLockPinBox\'); if(pb) pb.hidden = true;' in GATE
      and 'var lnk = document.getElementById(\'vaultLockPinLink\'); if(lnk) lnk.hidden = false;' in GATE
      and 'if(bio) bio.hidden = true;' in GATE and 'if(bnote) bnote.hidden = true;' in GATE
      and "canBio = !!(N && typeof N.passportUnlock === 'function');" in GATE
      and 'if(canBio){ try{ v202LockBio(); }catch(eAuto){} }' in GATE)
check('js v212LockShowPin — 비밀번호 열기 누르면 PIN 칸 보이고 글씨·지문 다시 숨기고 포커스 · v216LockClean 은 취소 뒤 글씨만',
      'bio.hidden = true' in func_src(html, 'v212LockShowPin')
      and 'function v216LockClean(bioAvail){' in html and 'function v216LockBioCancel(){' in html
      and 'return v216LockClean(canBio);' in func_src(html, 'v216LockBioCancel'))
check('js jbPassUnlockResult — fail(취소)은 PIN 칸 대신 v216LockBioCancel → 글씨만(지문 다시 + 비밀번호 열기), ok 는 v202LockOk',
      'v216LockBioCancel' in block('window.jbPassUnlockResult = function(r){', '}; }catch(eW){}', html)
      and "if(s === 'ok'){ v202LockOk();" in block('window.jbPassUnlockResult = function(r){', '}; }catch(eW){}', html)
      and "if(s === 'nocred'){ v202LockFail(" in block('window.jbPassUnlockResult = function(r){', '}; }catch(eW){}', html))
check('백드롭 빈 곳 탭으로 닫기(버튼 없이) · MainActivity 에 BiometricPrompt + passportUnlock 브리지 존재',
      "vlBox.addEventListener('pointerdown', function(ev){ try{ if(ev && ev.target === vlBox) v202LockCloseAll(); }catch(e0){} })" in html
      and 'fun passportUnlock(): String' in block('inner class JsBridge', 'fun ping(): String', open(os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice', 'MainActivity.kt'), encoding='utf-8').read())
      and 'android.hardware.biometrics.BiometricPrompt.Builder(this)' in open(os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice', 'MainActivity.kt'), encoding='utf-8').read())

m = re.search(r"\n    v212LockPinLink:\{[^\n]*\}", html)
check('V160_T v212LockPinLink — 7개 국어 "비밀번호 열기 / Unlock with Password" · 비한국어 한글 0건',
      m is not None and "ko:'비밀번호 열기'" in m.group(0) and "en:'Unlock with Password'" in m.group(0)
      and all(re.search(r"(?:^|, )%s:'([^']+)'" % lg, m.group(0)) and not HANGUL.search(re.search(r"(?:^|, )%s:'([^']+)'" % lg, m.group(0)).group(1)) for lg in NONKO))
m = re.search(r"\n    v212LockBioBtn:\{[^\n]*\}", html)
check('V160_T v212LockBioBtn(지문 다시) — 7개 국어 완비 · 비한국어 한글 0건',
      m is not None and all(re.search(r"(?:^|, )%s:'([^']+)'" % lg, m.group(0)) and not HANGUL.search(re.search(r"(?:^|, )%s:'([^']+)'" % lg, m.group(0)).group(1)) for lg in NONKO))

# ---------- quickjs: 잠금 화면 시나리오 ----------
LOCK_JS = '\n'.join([func_src(html, 'v212LockShowPin'), func_src(html, 'v216LockClean'), func_src(html, 'v216LockBioCancel'),
                     func_src(html, 'v202LockGate'), func_src(html, 'v202LockFail')])
_pass_block = block("try{ if(typeof window !== 'undefined') window.jbPassUnlockResult = function(r){", '}; }catch(eW){}', html)
if _pass_block:
    _pass_block = _pass_block + '}; }catch(eW){}'
    _pass_block = _pass_block[_pass_block.find('try{'):]
LOCK_MOCK = r'''
var __lockCalls = [];
var window = { AndroidNative: { passportUnlock: function(){ __lockCalls.push('bio'); return 'asked'; } } };
var __el = {
  vaultLock:{ hidden:true }, vaultLockPinBox:{ hidden:true }, vaultLockPinLink:{ hidden:false, textContent:'' },
  vaultLockPin:{ value:'', focused:false, focus:function(){ this.focused = true; } },
  vaultLockTx:{ textContent:'' }, vaultLockMsg:{ hidden:true, textContent:'' },
  vaultLockBio:{ hidden:true }, vaultLockBioNote:{ hidden:false, textContent:'' }, vaultLockOk:{}
};
var document = { getElementById:function(id){ return __el[id] || null; } };
var navigator = { vibrate:function(){} };
var __store = __SAVED__;
var localStorage = { getItem:function(k){ return __store[k]==null ? null : __store[k]; }, setItem:function(k,v){ __store[k]=String(v); } };
var JB202_PIN_KEY = 'jb202_pass_pin_v1';
var v202Unlocked = false;
function v202LockEnabled(){ return true; }
function v202LockPaintBtn(){ return true; }
function v202LsGet(k){ return __store[k] == null ? null : __store[k]; }
function v206T(k, d){ var m = { v202LockTxHas:'여권·신분증을 열려면 잠금을 풀어 주세요', v202LockWrong:'비밀번호가 달라요', v202LockBioNoCred:'폰에 지문·얼굴·화면 잠금을 먼저 등록해 주세요', v202LockBioFail:'지문·얼굴 인증을 못 했어요 · 4자리 비밀번호로 열어 주세요' }; return m[k] || d; }
function v206F(k, vars, d){ return d == null ? k : d; }
function v202LockOk(){ v202Unlocked = true; var box = document.getElementById('vaultLock'); if(box) box.hidden = true; return true; }
function v202LockBio(){ var N = (typeof window !== 'undefined') ? window.AndroidNative : null; if(N && typeof N.passportUnlock === 'function'){ N.passportUnlock(); return true; } return false; }
__LOCK_FUNCS__
__PASS_BLOCK__
var __o = {};
v202LockGate();
__o.gateShown = (__el.vaultLock.hidden === false);
__o.gateState = [__el.vaultLock.hidden, __el.vaultLockPinBox.hidden, __el.vaultLockPinLink.hidden, __el.vaultLockBio.hidden, __el.vaultLockBioNote.hidden];
__o.autoBioCalls = __lockCalls.length;
/* 취소(fail) → PIN 칸은 숨김 유지, '지문으로 다시 열기' + '비밀번호 열기' 글씨만 */
window.jbPassUnlockResult('fail');
__o.afterCancel = [__el.vaultLockPinBox.hidden, __el.vaultLockPinLink.hidden, __el.vaultLockBio.hidden, __el.vaultLockMsg.hidden];
/* 비밀번호 열기 글씨를 누르면 PIN 칸 */
v212LockShowPin();
__o.afterLink = [__el.vaultLockPinBox.hidden, __el.vaultLockPinLink.hidden, __el.vaultLockBio.hidden, __el.vaultLockPin.focused];
/* 다시 잠그면 처음처럼 — 지문·얼굴 인증을 또 바로 호출 */
v202LockGate();
__o.autoBioCalls2 = __lockCalls.length;
__o.gate2State = [__el.vaultLockPinBox.hidden, __el.vaultLockPinLink.hidden, __el.vaultLockBio.hidden];
/* 지문 성공 → 잠금 풀림 */
window.jbPassUnlockResult('ok');
__o.okUnlocked = (v202Unlocked === true && __el.vaultLock.hidden === true);
/* 지문 미등록(nocred) → PIN 칸을 보여 주고 안내 */
v202Unlocked = false;
v202LockGate();
window.jbPassUnlockResult('nocred');
__o.nocred = [__el.vaultLockPinBox.hidden, __el.vaultLockMsg.hidden, __el.vaultLockMsg.textContent];
/* 웹(AndroidNative 없음) — 지문 자동 호출 없음 · 글씨만 */
window.AndroidNative = null;
v202Unlocked = false;
var __callsBefore = __lockCalls.length;
v202LockGate();
__o.webNoAuto = (__lockCalls.length === __callsBefore);
__o.webState = [__el.vaultLockPinBox.hidden, __el.vaultLockPinLink.hidden, __el.vaultLockBio.hidden];
JSON.stringify(__o);
'''
try:
    src = LOCK_MOCK.replace('__SAVED__', json.dumps({'jb202_pass_pin_v1': 'hash123'}))
    src = src.replace('__LOCK_FUNCS__', LOCK_JS).replace('__PASS_BLOCK__', _pass_block)
    lk = json.loads(quickjs.Context().eval(src))
    check('quickjs: 잠금 열면 지문·얼굴 인증(passportUnlock)을 즉시 1번 호출 · PIN 칸 숨김 · 비밀번호 열기 글씨 보임',
          lk.get('gateShown') is True and lk.get('autoBioCalls') == 1 and lk.get('gateState') == [False, True, False, True, True],
          str(lk.get('gateState')) + ' bio=' + str(lk.get('autoBioCalls')))
    check('quickjs: 지문 취소(fail) → PIN 칸 안 열고 글씨만(지문 다시 + 비밀번호 열기 · 지문안내·메시지 숨김)',
          lk.get('afterCancel') == [True, False, False, True], str(lk.get('afterCancel')))
    check('quickjs: 비밀번호 열기 글씨 → PIN 칸 보임 · 글씨·지문 다시 숨김 · 입력칸 포커스',
          lk.get('afterLink') == [False, True, True, True], str(lk.get('afterLink')))
    check('quickjs: 다시 열면 지문·얼굴 인증을 또 바로 호출(총 2번) · PIN 칸 숨김 · 글씨만',
          lk.get('autoBioCalls2') == 2 and lk.get('gate2State') == [True, False, True], str(lk.get('gate2State')))
    check('quickjs: 지문 성공(ok) → 잠금 해제 · 오버레이 숨김', lk.get('okUnlocked') is True)
    check('quickjs: 지문 미등록(nocred) → PIN 칸 보여 주고 안내', lk.get('nocred', [None, None, None])[:2] == [False, False]
          and '등록' in (lk.get('nocred', ['', '', ''])[2] or ''), str(lk.get('nocred')))
    check('quickjs: 웹(AndroidNative 없음) — 지문 자동 호출 없음 · PIN 칸 숨김 · 비밀번호 열기 글씨만(지문 다시 숨김)',
          lk.get('webNoAuto') is True and lk.get('webState') == [True, False, True], str(lk.get('webState')))
except Exception as e:
    check('quickjs: 잠금 화면 시나리오', False, str(e)[:300])

# ======================================================================
print('\n[④ ⭐ 미슐랭 가이드 인앱 카드 — 정적 · i18n]')
MI_KEYS = ['tMichelin', 'miSearchHead', 'miCityPh', 'miSearchBtn', 'miHereBtn', 'miOfficial', 'miNotice', 'miLocating', 'miLocFail',
           'miCityNeed', 'miWait', 'miFail', 'miEmpty', 'miGrade1', 'miGrade2', 'miGrade3', 'miBib', 'miSel', 'miMenu', 'miPrice',
           'miTip', 'miMapBtn', 'miFallbackBtn', 'miFound']
i18n_txt = html[html.find('  var V215_I18N = {'):html.find('\n  };', html.find('  var V215_I18N = {'))]
bad7 = []
nohang = []
for k in MI_KEYS:
    mm = re.search(r'\n    %s:\{([^\n]*)\}' % k, i18n_txt)
    if not mm:
        bad7.append((k, 'missing'))
        continue
    body = mm.group(1)
    for lg in ['ko'] + NONKO:
        vv = re.search(r"(?:^|[,{ ])%s:'([^']*)'" % lg, body)
        if not vv or not vv.group(1).strip():
            bad7.append((k, lg))
        elif lg != 'ko' and HANGUL.search(vv.group(1)):
            nohang.append((k, lg, vv.group(1)))
check('V215_I18N v216 미슐랭 키 %d개 × 7개 국어 완비' % len(MI_KEYS), not bad7, str(bad7[:5]))
check('V215_I18N 미슐랭 키 비한국어 값에 한글 0건', not nohang, str(nohang[:3]))
check('7개 국어 등급 배지 — ⭐ 1~3스타 / 😋 빕 구르망 / 🍽️ 셀렉티드',
      all(all(x in i18n_txt for x in a) for a in [
          ["miGrade1:{ko:'⭐ 1스타'", "miGrade2:{ko:'⭐⭐ 2스타'", "miGrade3:{ko:'⭐⭐⭐ 3스타'", "miBib:{ko:'😋 빕 구르망'", "miSel:{ko:'🍽️ 셀렉티드'"],
          ["en:'⭐ 1 Star'", "en:'⭐⭐ 2 Stars'", "en:'⭐⭐⭐ 3 Stars'", "en:'😋 Bib Gourmand'", "en:'🍽️ Selected'"]]))
check('공식 사이트 링크 https://guide.michelin.com · 안내 문구(실제 영업·신규 선정 여부는 공식 사이트/지도를 함께 확인하세요)',
      "V216_MICHELIN_URL = 'https://guide.michelin.com'" in html
      and "miNotice:{ko:'실제 영업·신규 선정 여부는 공식 사이트/지도를 함께 확인하세요'" in i18n_txt
      and "data-v215-act=\"url\" data-v215-val=\"' + V216_MICHELIN_URL" in html)
check('v215Run("michelin") → 지도 검색 대신 앱 안 카드 도구 열기 (v216) · 예전 v215MapSearch("michelin restaurant") 제거',
      "if(a === 'michelin'){ try{ v216MichReset(); }catch(eM0){} return v215ToolOpen('michelin'); }" in html
      and "if(a === 'michelin') return v215MapSearch('michelin restaurant');" not in html)
check('도구 창 — 상단 제목 tMichelin · 도시 검색 입력·🔎 찾기·📍 현재 위치 · 공식 사이트 · 안내 · 상태·목록',
      "michelin:'tMichelin'" in html and "if(id === 'michelin') return v215HtmlMichelin();" in html
      and 'id="v216MichCity"' in html and 'data-v215-act="michSearch"' in html and 'data-v215-act="michHere"' in html
      and 'id="v216MichStatus"' in html and 'id="v216MichList"' in html)
check('닫기 규칙(v225) — 카드 모달 안에 상단 ✕ 없음 · v215Tool 하단 ✕ 닫기(#v215ToolCloseBtn) 삭제 · 상단 ← 뒤로가기(#v225ToolBack) · V178_LAYERS 에 v215Tool(뒤로가기)',
      'CloseTop' not in cut('function v215HtmlMichelin(){', 'function v215Run(', html) + cut('function v215HtmlMichelin(){', 'function v215ToolHtml', html)
      and html.count('id="v215ToolCloseBtn"') == 0
      and 'id="v225ToolBack"' in html
      and "    { id:'v215Tool', close:function(){ try{ if(typeof v215ToolClose === 'function') v215ToolClose(); }catch(e){} } }," in html
      and 'var V178_LAYERS = [' in html)

# ======================================================================
print('\n[⑤ 🧳 원형 허브 위 안내 = \'원터치 또는 꾹 누르기\' 한 줄]')
check('mk #aiContext = 원터치 또는 꾹 누르기 (예전 장황한 안내 문구가 #aiContext·사전에서 사라짐)',
      html.count('<p id="aiContext">원터치 또는 꾹 누르기</p>') == 1
      and "aiContext:{ko:'사진을 찍거나" not in html
      and 'id="aiContext">사진을' not in html)
m = re.search(r'\n    aiContext:\{([^\n]*)\}', html)
check('V160_T aiContext — 7개 국어 (ko 원터치 또는 꾹 누르기 · en Tap or Press & Hold) · 비한국어 한글 0건',
      m is not None and "ko:'원터치 또는 꾹 누르기'" in m.group(1) and "en:'Tap or Press & Hold'" in m.group(1)
      and all(re.search(r"(?:^|, )%s:'([^']+)'" % lg, m.group(1)) and not HANGUL.search(re.search(r"(?:^|, )%s:'([^']+)'" % lg, m.group(1)).group(1)) for lg in NONKO),
      m.group(1)[:120] if m else '')

# ======================================================================
print('\n[⑥ 🌤️/🆘 원형 아이콘 크기 통일 · 🆘 우측 하단 고정]')
check('허브 6개 원형 아이콘 기준 크기 = 96px · 아이콘 48px (좁은 폰 76px · 38px)',
      '.v205rficon,.v205pficon,.v205aficon{display:flex;align-items:center;justify-content:center;width:96px;height:96px;border:2.5px solid #16a34a;\n    border-radius:999px;font-size:48px' in css
      and '#aiPhotoGrid.v211circle > button .aigicon{width:96px;height:96px;font-size:48px}' in css
      and '.v205rficon,.v205pficon,.v205aficon{width:76px;height:76px;font-size:38px}' in css
      and '#aiPhotoGrid.v211circle .aigicon{width:76px;height:76px;font-size:38px}' in css)
v216css = cut('/* ==== v216 ⭐ 미슐랭 가이드 인앱 카드', '/* ==== /v216 ==== */', css)
# v243: 🌤️ · 🆘 를 위 4열 격자 원(v240: 78px/36px · ≤380px 70px/34px)과 같은 크기로 (종전 96/48 · 76/38)
check('v243 — 🌤️(#v210HubBtn) · 🆘(#aiSosBtn) 78px · 36px · 테두리 2.5px · 원형(999px) · 좁은 폰 70px · 34px',
      '#aiTripRow3.v210fork > #v210HubBtn,\n  #aiTripRow3.v210fork > #aiSosBtn{width:78px !important;min-width:78px !important;height:78px !important;min-height:78px !important;' in v216css
      and 'border-radius:999px !important;border-width:2.5px !important' in v216css
      and '#aiTripRow3.v210fork > #v210HubBtn .v205bico,\n  #aiTripRow3.v210fork > #aiSosBtn .v205bico{font-size:36px !important;line-height:1 !important}' in v216css
      and '#aiTripRow3.v210fork > #aiSosBtn{width:70px !important;min-width:70px !important;height:70px !important;min-height:70px !important}' in v216css
      and '#aiTripRow3.v210fork > #aiSosBtn .v205bico{font-size:34px !important}' in v216css)
check('🆘 SOS — 항상 하단 행 우측 끝 고정 (order:2 · margin-left:auto · flex:0 0 auto) · 🌤️ order:0 · 펼침 order:1',
      '#aiTripRow3.v210fork > #v210HubBtn{order:0 !important}' in v216css
      and '#aiTripRow3.v210fork > #v210HubMore{order:1 !important;flex:0 1 auto !important;min-width:0 !important}' in v216css
      and '#aiTripRow3.v210fork > #aiSosBtn{order:2 !important;margin-left:auto !important;flex:0 0 auto !important}' in v216css)
check('🆘 SOS — 드래그 순서 바꾸기 대상 아님(8개 IDS 에 없음 · 격자 안으로 옮겨진 #aiTripRow3 안이지만 order 999 · justify-self:end 로 고정) · 펼침 폭 제한으로 밀리지 않음',
      "var IDS = ['v205RestFolder','v205PrepFolder','v210AirFolder','aiLiveBtn','hubViewerBtn','v210TransitBtn','v240AllToolsCell','v265DiaryCell','v265CallCell','v210HubBtn'];" in html
      and 'aiSosBtn' not in cut("var IDS = ['v205RestFolder'", '];', html)
      and html.find('id="aiSosBtn"') > html.find('</div><!-- /#v214IconGrid -->')
      and '#aiTripRow3.v210fork.open #v210HubMore{max-width:calc(100% - 168px);overflow-x:auto;-webkit-overflow-scrolling:touch;scrollbar-width:none}' in v216css
      and '#aiTripRow3.v210fork.open #v210HubMore{max-width:calc(100% - 152px)}' in v216css)
check('🆘 꾹 누르기(비상 문자) · 🌤️ 꾹 누르기(부채꼴) 그대로 연결', "v215HoldAttach(v215El('aiSosBtn'), 'sos');" in html
      and "v215HoldAttach(v215El('v210HubBtn'), 'weather');" in html)

# ======================================================================
print('\n[⑦ quickjs — 부채 펼침 각도 · 14px 드래그 전환 · 미슐랭 카드 · 도시 검색 · 실패 처리 · 언어]')
_s = html.find('/* ==== v215 🪭 부드러운 부채꼴 퀵 메뉴 · 🌤️ 날씨/🆘 SOS 퀵 메뉴')
_e = html.find('/* ==== /v215 ==== */', _s)
V215_JS = html[_s:_e]
check('v215 JS 블록 추출 (v216 코드 포함)', len(V215_JS) > 50000 and V215_JS.startswith('/* ==== v215'), str(len(V215_JS)))

_s2 = html.find('/* ==== v244 🎛️ 여행 비서 아이콘 꾹 눌러(350ms) 드래그 순서 바꾸기')
_i2 = html.find('(function(){', _s2)
_d, _k = 0, _i2 + len('(function(){') - 1
while _k < len(html):
    if html[_k] == '{':
        _d += 1
    elif html[_k] == '}':
        _d -= 1
        if _d == 0:
            break
    _k += 1
V214_JS = html[_i2:_k + 1] + ')();'
check('v214 드래그 IIFE 추출', V214_JS.startswith('(function(){') and len(V214_JS) > 2000, str(len(V214_JS)))

MOCK = r'''
var __mkClass = function(){ var set={}; return { add:function(c){ set[c]=1; }, remove:function(c){ delete set[c]; }, contains:function(c){ return !!set[c]; }, list:function(){ return Object.keys(set); } }; };
function __mkEl(id){
  var e = { id:id, style:{ setProperty:function(k,v){ this[k]=v; } }, _l:{}, _attrs:{}, classList:__mkClass(), hidden:false, innerHTML:'', textContent:'', value:'', placeholder:'', title:'', scrollTop:0, offsetWidth:10, videoWidth:0,
    addEventListener:function(t,f){ (this._l[t] = this._l[t] || []).push(f); },
    setAttribute:function(k,v){ this._attrs[k]=String(v); },
    getAttribute:function(k){ return this._attrs[k] != null ? this._attrs[k] : null; },
    querySelector:function(sel){ return null; },
    querySelectorAll:function(sel){ return []; },
    getBoundingClientRect:function(){ return { left:10, top:10, width:0, height:0, right:10, bottom:10 }; },
    scrollIntoView:function(){}
  };
  return e;
}
var __els = {};
function __el(id){ if(!__els[id]) __els[id]=__mkEl(id); return __els[id]; }
['v215Fan','v215FanHub','v215FanItems','v215FanMask','v215Tool','v215ToolScroll','v215ToolTitle','v215ToolCloseBtn',
 'v216MichCity','v216MichStatus','v216MichList',
 'v215EmerSaveBtn','v215EmerResetBtn','v215EmerContacts','v215SosMsg','v215EmerHead','v215EmerHint','v215EmerContactsLab','v215EmerMsgLab',
 'v215SosQuick','v215SosLocBtn','v215SosPoliceBtn','v215SosSymptomBtn','v215SosEmbBtn','v215LiveModes','liveFullCloseBtn','liveFullHint','liveFullVideo',
 'aiLiveBtn','hubWeatherBtn','v210HubBtn','aiSosBtn','hubVaultBtn','v215WxAdvice','v215EmerCard','weatherScroll','weatherPlugBox','v215FxIn','v215FxOut','v215FxRate','v215FxSrc','v215PackHead','v215PackBar','v193TaxiHotelBtn'].forEach(__el);
var __store = __SAVED__;
var localStorage = { getItem:function(k){ return __store[k]==null ? null : __store[k]; }, setItem:function(k,v){ __store[k]=String(v); }, removeItem:function(k){ delete __store[k]; } };
var __timers = [], __seq = 0;
function setTimeout(fn, ms){ var id=++__seq; __timers.push({id:id, fn:fn, ms:ms, dead:false}); return id; }
function clearTimeout(id){ for(var i=0;i<__timers.length;i++) if(__timers[i].id===id) __timers[i].dead=true; }
function setInterval(fn, ms){ return ++__seq; }
function clearInterval(id){}
function __runTimers(minMs, maxMs){ var list=__timers.slice(); for(var i=0;i<list.length;i++){ var t=list[i]; if(t.dead) continue; if(t.ms>=minMs && t.ms<=maxMs){ t.dead=true; t.fn(); } } }
var document = { getElementById:function(id){ return __els[id] || null; }, body:{ classList:__mkClass() }, documentElement:{ clientWidth:400, clientHeight:800 }, activeElement:null, addEventListener:function(){}, querySelectorAll:function(){ return []; } };
var __winL = {};
var __opened = [], __vib = [], __copied = [], __toasts = [], __sms = [], __ext = [], __calls = [], __big = [], __spoke = [], __calls2 = [];
var window = { innerWidth:400, innerHeight:800, addEventListener:function(t,f){ (__winL[t]=__winL[t]||[]).push(f); }, open:function(u){ __opened.push(u); return true; } };
var __geoOk = true;
var navigator = { vibrate:function(ms){ __vib.push(ms); }, clipboard:{ writeText:function(t){ __copied.push(t); return {then:function(){}}; } },
  geolocation:{ getCurrentPosition:function(ok, err, o){ if(__geoOk){ ok({coords:{latitude:35.8333, longitude:128.6199}}); } else { if(err) err({}); } } } };
var location = { href:'' };
function toast(m){ __toasts.push(m); }
var uiLang = 'ko';
function v160UiLang(){ return uiLang; }
function v160T(k, d){ return d == null ? k : d; }
var sosCc = 'TH';
var AND = { openSms:function(phone, body){ __sms.push({phone:phone, body:body}); return true; }, openExternalUrl:function(u){ __ext.push(u); return true; } };
var SOS_CALL_CENTER = '+82-2-3210-0404';
var SOS_COUNTRIES = [{ code:'TH', flag:'🇹🇭', name:'태국', cards:[{ flag:'🇹🇭', title:'주태국 대한민국 대사관', tel:'+66-2-481-6000', urg:'+66-81-914-5803', local:[{lab:'경찰',tel:'191'},{lab:'구급',tel:'1669'}] }] }];
function sosFind(cc){ cc=String(cc||'').toUpperCase(); for(var i=0;i<SOS_COUNTRIES.length;i++) if(SOS_COUNTRIES[i].code===cc) return SOS_COUNTRIES[i]; return null; }
function sosCcName(code, ko){ return ko; }
function sosEmbKey(){ return 'sosTitle'; }
function sosLabKey(l){ return ''; }
function sosVt(k, d){ return d == null ? k : d; }
function sosHere(){ return 'TH'; }
function sosCardLang(){ return 'th'; }
function sosCall(n){ __calls.push(n); return true; }
function sosCopyLoc(){ __copied.push('loc'); return true; }
function v163WxOpen(cc){ return true; }
var wxLast = null, wxCc = 'TH';
var HUB_PLUGS = { TH:{v:220,hz:50,types:'A/B/C/O',verdict:'ok'} };
function v163WxDowName(d){ return ['일','월','화','수','목','금','토'][d]; }
function v163T(k, d){ return d; }
function v169PlacesOpen(k){ __calls2.push('places:'+k); return true; }
function v163Chat(l){ __calls2.push('chat'); return true; }
function jbTripOpen(){ __calls2.push('ledger'); return true; }
function taxiOpen(cc){ __calls2.push('taxi'); return true; }
function v163Open(u){ __opened.push(u); return true; }
function v210ForkClose(){ return true; }
function v169Geo(cb){ cb({lat:35.8, lon:128.6}); return true; }
function openBigShow(f, h, l, live){ __big.push({f:f,h:h,l:l}); }
function speakText(t, l){ __spoke.push({t:t,l:l}); }
function stopSpeak(){}
var __geoCity = 'Bangkok', __geoNameCalls = [];
function v163WxGeoName(lat, lon, cb){ __geoNameCalls.push([lat, lon]); cb(__geoCity); }
var __aiPrompts = [], __aiNext = 'AI answer', __aiKey = true;
function callAiProvider(p, img, o){ __aiPrompts.push(p); var ans = __aiNext; return { then:function(ok, bad){ if(ans && ans.__err) bad(new Error('x')); else ok(ans); } }; }
function aiHasKey(){ return __aiKey; }
var JB136 = { fxConvert:function(v, from, to, rates, man){ var rf = rates[from] || 0, rt = rates[to] || 0; if(!(rf > 0) || !(rt > 0)) return null; return { amount:v * rf / rt, rate:rf / rt }; },
  fxMoney:function(n, cur, ui){ return Math.round(n).toString().replace(/\B(?=(\d{3})+(?!\d))/g, ',') + cur; }, FX_FALLBACK:{THB:38, KRW:1} };
window.jbFx = { home:function(){ return 'KRW'; }, local:function(){ return 'THB'; }, rates:function(){ return { THB:38, KRW:1 }; }, manual:function(){ return null; } };
/* --- v214 드래그 6칸 모의 --- */
var __IDS = ['v205RestFolder','v205PrepFolder','v210AirFolder','aiLiveBtn','hubViewerBtn','v210TransitBtn'];
function __slotRect(el){ var idx = parseInt(el.style.order || '0', 10) || 0; var col = idx % 3, row = Math.floor(idx / 3);
  return { left: col * 104 + 20, top: row * 130 + 40, width: 96, height: 110, right: col * 104 + 116, bottom: row * 130 + 150 }; }
for(var i=0;i<__IDS.length;i++){
  (function(id){
    var e = { id:id, style:{}, _l:{}, classList:__mkClass(), addEventListener:function(t,f){ this._l[t] = f; },
      getBoundingClientRect:function(){ return __slotRect(this); }, setPointerCapture:function(){}, offsetWidth:0, parentElement:null, parentNode:null };
    __els[id] = e;
  })(__IDS[i]);
}
var __gridL = {};
var __grid = { id:'v214IconGrid', addEventListener:function(t,f){ __gridL[t] = f; } };
__els['v214IconGrid'] = __grid;
__V214_JS__
__V215_JS__
var __out = {};
function __rect(id){ return __els[id].getBoundingClientRect(); }
function __pd(id, x, y){ var cell = __els[id]; __gridL.pointerdown({ target:{ parentElement:cell, id:id+'Child' }, pointerId:1, button:0, clientX:x, clientY:y }); }
function __pm(x, y){ var L = __winL.pointermove || []; for(var i=0;i<L.length;i++) L[i]({ clientX:x, clientY:y, cancelable:true, preventDefault:function(){} }); }
function __pu(x, y){ var L = __winL.pointerup || []; for(var i=0;i<L.length;i++) L[i]({ clientX:x, clientY:y }); }
function __fanOn(){ return __els['v215Fan'].classList.contains('show') === true; }
/* ① 레스토랑 부채꼴 — 첫 아이콘은 허브에서, 다음은 앞 아이콘 각도에서 */
var r0 = __rect('v205RestFolder');
__pd('v205RestFolder', r0.left + 48, r0.top + 55);
__runTimers(350, 350);
var fi = __els['v215FanItems'].innerHTML;
__out.fanOn = __fanOn();
__pu(r0.left + 48, r0.top + 55);
__out.firstHub = fi.indexOf('class="v215fanItem v216fanFirst"') >= 0 && fi.indexOf('data-v216-from="hub"') >= 0;
__out.firstHubAt = fi.indexOf('data-v216-from="hub"') < fi.indexOf('data-v216-from="prev"');
__out.prevCount = fi.split('data-v216-from="prev"').length - 1;
__out.firstClassCount = fi.split('v216fanFirst').length - 1;
var das = []; var dm = fi.match(/--da:(-?[\d.]+)deg/g) || [];
for(var di=0; di<dm.length; di++) das.push(parseFloat(dm[di].replace('--da:','').replace('deg','')));
__out.das = das;
__out.originVars = (fi.indexOf('--dx:') >= 0 && fi.indexOf('--dy:') >= 0);
__els['v215FanMask']._l['pointerdown'][0]({ preventDefault:function(){} });
__pu(r0.left + 48, r0.top + 55);
/* ② >14px 끌면 부채꼴 접고 v214 드래그 전환 */
var r1 = __rect('v210AirFolder');
__pd('v210AirFolder', r1.left + 48, r1.top + 55);
__runTimers(350, 350);
__out.fanOpenedAir = __fanOn();
__pm(r1.left + 48 + 20, r1.top + 55);
__out.fanClosedOnDrag = !__fanOn();
__out.dragActive = (window.__v214DragActive === true && document.body.classList.contains('v214dragging') && __els['v210AirFolder'].classList.contains('v214drag'));
__pu(r1.left + 48 + 20, r1.top + 55);
/* ③ 미슐랭 카드 JSON */
var PAY = JSON.stringify([
  { name:'Sorn', nameKo:'쏜', nameEn:'Sorn', grade:'star1', menu:'메추리알 마살라 커리', price:'THB 1,500–2,000', tip:'2주 전 예약' },
  { name:'Le Du', nameKo:'르 두', nameEn:'Le Du', grade:'bib', menu:'타이 테이스팅 코스', price:'THB 1,200', tip:'오픈 시간에 방문' },
  { name:'Sühring', nameKo:'쥐링', nameEn:'Sühring', grade:'star2', menu:'독일 모던 코스', price:'THB 3,000', tip:'디너 예약 필수' },
  { name:'Raan Jay Fai', nameKo:'란자이파이', nameEn:'Jay Fai', grade:'star3', menu:'게살 오姆렛', price:'THB 1,000–2,000', tip:'일찍 줄 서기' },
  { name:'Nahm', nameKo:'남', nameEn:'Nahm', grade:'selected', menu:'타이 커리', price:'THB 900', tip:'온라인 예약' }
]);
__aiNext = '```json\n' + PAY + '\n```';
/* 레스토랑 부채꼴에서 미슐랭 탭 */
var r3 = __rect('v205RestFolder');
__pd('v205RestFolder', r3.left + 48, r3.top + 55);
__runTimers(350, 350);
__els['v215FanItems']._l['click'][0]({ target:{ getAttribute:function(k){ return k === 'data-v215-item' ? 'michelin' : null; } } });
__out.miTool = window.jb215.toolCur();
__out.miToolOpen = (__els['v215Tool'].hidden === false);
var tsh = __els['v215ToolScroll'].innerHTML;
__out.miShell = (tsh.indexOf('id="v216MichCity"') >= 0 && tsh.indexOf('https://guide.michelin.com') >= 0 && tsh.indexOf('미슐랭 가이드 공식 사이트 보기') >= 0 && tsh.indexOf('실제 영업·신규 선정 여부는 공식 사이트/지도를 함께 확인하세요') >= 0);
__out.miPromptBangkok = __aiPrompts[__aiPrompts.length - 1] || '';
__out.miGeoAsked = __geoNameCalls.length;
__out.miState = window.jb215.michelin.state();
var lh = __els['v216MichList'].innerHTML;
__out.miBadges = (lh.indexOf('⭐ 1스타') >= 0 && lh.indexOf('⭐⭐ 2스타') >= 0 && lh.indexOf('⭐⭐⭐ 3스타') >= 0 && lh.indexOf('😋 빕 구르망') >= 0 && lh.indexOf('🍽️ 셀렉티드') >= 0);
__out.miCards = (lh.indexOf('Sorn') >= 0 && lh.indexOf('쏜') >= 0 && lh.indexOf('메추리알 마살라 커리') >= 0 && lh.indexOf('THB 1,500–2,000') >= 0 && lh.indexOf('2주 전 예약') >= 0);
__out.miMapBtn = (lh.indexOf('🗺️ 구글 지도 열기') >= 0 && lh.indexOf('data-v215-act="map"') >= 0 && lh.indexOf('data-v215-q="Sorn Bangkok michelin"') >= 0);
__out.miFound = lh.indexOf('5곳 · Bangkok') >= 0;
__out.miCount = window.jb215.michelin.items().length;
__out.miStatus = __els['v216MichStatus'].textContent;
/* ④ 도시 검색 Tokyo */
__els['v216MichCity'].value = 'Tokyo';
window.jb215.onToolClick({ target:{ getAttribute:function(k){ return k === 'data-v215-act' ? 'michSearch' : null; } } });
__out.miSearchPrompt = __aiPrompts[__aiPrompts.length - 1] || '';
__out.miSearchPlace = window.jb215.michelin.place();
__out.miSearchState = window.jb215.michelin.state();
/* ⑤ 빈 도시 → 안내 + needcity */
__els['v216MichCity'].value = '   ';
window.jb215.onToolClick({ target:{ getAttribute:function(k){ return k === 'data-v215-act' ? 'michSearch' : null; } } });
__out.miNeedCityState = window.jb215.michelin.state();
__out.miNeedCityStatus = __els['v216MichStatus'].textContent;
__out.miNeedCityToast = __toasts.length ? __toasts[__toasts.length - 1] : '';
/* ⑥ 현재 위치(📍) → GPS + 역지오코딩 도시 Bangkok */
__geoCity = 'Bangkok';
__els['v216MichCity'].value = 'Tokyo';
window.jb215.onToolClick({ target:{ getAttribute:function(k){ return k === 'data-v215-act' ? 'michHere' : null; } } });
__out.miHereCityCleared = (__els['v216MichCity'].value === '');
__out.miHerePrompt = __aiPrompts[__aiPrompts.length - 1] || '';
/* ⑦ GPS 도시명 없음 → 좌표로 설명 */
__geoCity = '';
window.jb215.onToolClick({ target:{ getAttribute:function(k){ return k === 'data-v215-act' ? 'michHere' : null; } } });
__out.miCoordPrompt = __aiPrompts[__aiPrompts.length - 1] || '';
/* ⑧ AI 키 없음 → 안내 + 지도 fallback 버튼 */
__aiKey = false;
__els['v216MichCity'].value = 'Busan';
window.jb215.onToolClick({ target:{ getAttribute:function(k){ return k === 'data-v215-act' ? 'michSearch' : null; } } });
__out.miNoKeyState = window.jb215.michelin.state();
__out.miNoKeyStatus = __els['v216MichStatus'].textContent;
__out.miNoKeyFallback = (__els['v216MichList'].innerHTML.indexOf('data-v215-q="michelin restaurant Busan"') >= 0 && __els['v216MichList'].innerHTML.indexOf('🗺️ 지도에서 미슐랭 식당 찾기') >= 0);
__aiKey = true;
/* ⑨ AI 실패(오류) → miFail + fallback */
__aiNext = { __err:true };
__els['v216MichCity'].value = 'Paris';
window.jb215.onToolClick({ target:{ getAttribute:function(k){ return k === 'data-v215-act' ? 'michSearch' : null; } } });
__out.miFailState = window.jb215.michelin.state();
__out.miFailStatus = __els['v216MichStatus'].textContent;
__out.miFailFallback = __els['v216MichList'].innerHTML.indexOf('data-v215-q="michelin restaurant Paris"') >= 0;
/* ⑩ JSON 아님 → fail · 빈 배열 → empty */
__aiNext = 'AI answer';
window.jb215.michelin.load('Rome');
__out.miBadJsonState = window.jb215.michelin.state();
__aiNext = '[]';
window.jb215.michelin.load('Rome');
__out.miEmptyState = window.jb215.michelin.state();
__out.miEmptyStatus = __els['v216MichStatus'].textContent;
/* ⑪ parse — 코드펜스 제거 · 등급 정규화 · 최대 10개 · 빈 이름 제외 */
var parsed = window.jb215.michelin.parse('```json\n[{"name":"A","grade":"2 stars","nameKo":"에이"},{"name":"","grade":"star1"},{"name":"B","grade":"Bib Gourmand"},{"name":"C","grade":"MICHELIN selected"},{"name":"D","grade":"star3"}]\n```');
__out.parseN = parsed ? parsed.length : -1;
__out.parseGrades = parsed ? parsed.map(function(x){ return x.grade; }) : [];
/* ⑫ 언어 English 로 바꾸면 카드 라벨도 영어로 (다시 AI 호출 없이) */
__aiNext = PAY;
window.jb215.michelin.load('Bangkok');
var promptsBeforeLang = __aiPrompts.length;
uiLang = 'en';
window.jb215.applyLang();
var lhEn = __els['v216MichList'].innerHTML;
__out.miLangEn = (lhEn.indexOf('⭐ 1 Star') >= 0 && lhEn.indexOf('😋 Bib Gourmand') >= 0 && lhEn.indexOf('🗺️ Open in Google Maps') >= 0 && lhEn.indexOf('1 places') < 0 && lhEn.indexOf('5 places · Bangkok') >= 0);
__out.miLangNoNewAi = (__aiPrompts.length === promptsBeforeLang);
__out.miLangTitle = (__els['v215ToolTitle'].textContent === '⭐ Michelin Guide');
uiLang = 'ko';
/* ⑬ 도구 닫기 */
window.jb215.toolClose();
__out.miClosed = (__els['v215Tool'].hidden === true && window.jb215.toolCur() === '');
JSON.stringify(__out);
'''


def run_v216():
    src = MOCK.replace('__SAVED__', '{}').replace('__V214_JS__', V214_JS).replace('__V215_JS__', V215_JS)
    ctx = quickjs.Context()
    try:
        return json.loads(ctx.eval(src))
    except Exception as e:
        check('quickjs 실행', False, str(e)[:400])
        return {}


o = run_v216()
check('quickjs: 350ms 꾹 → 부채 열림 · 첫 아이콘은 data-v216-from="hub" + v216fanFirst (맨 앞) · 1개만',
      o.get('fanOn') is True and o.get('firstHub') is True and o.get('firstHubAt') is True
      and o.get('firstClassCount') == 1, str([o.get('fanOn'), o.get('firstHub'), o.get('firstClassCount')]))
check('quickjs: 나머지 4개는 data-v216-from="prev" (앞 아이콘 각도에서 출발) · --dx/--dy 로 허브 중심 transform-origin (v240 복원 5개 부채꼴)',
      o.get('prevCount') == 4 and o.get('originVars') is True, str(o.get('prevCount')))
das = o.get('das') or []
check('quickjs: --da 각도 — 첫 아이콘 0deg · 다음 4개는 0이 아닌 음수(앞 아이콘 각도에서 자기 각도로 회전, 스마트 배치 각도 · v240 복원 5개 부채꼴)',
      len(das) == 5 and das[0] == 0 and all(-90 < x < -5 for x in das[1:]),
      str(das))
check('quickjs: 부채꼴 연 채 >14px 끌면 접히고 v214 드래그 순서 바꾸기로 전환',
      o.get('fanOpenedAir') is True and o.get('fanClosedOnDrag') is True and o.get('dragActive') is True,
      str([o.get('fanOpenedAir'), o.get('fanClosedOnDrag'), o.get('dragActive')]))
check('quickjs: 레스토랑 부채꼴의 미슐랭 탭 → 앱 안 카드 도구 열림(지도 검색 아님) · 검색칸·공식 사이트·안내 문구',
      o.get('miTool') == 'michelin' and o.get('miToolOpen') is True and o.get('miShell') is True,
      str(o.get('miTool')))
p1 = o.get('miPromptBangkok') or ''
check('quickjs: 현재 GPS → 역지오코딩 도시 Bangkok 기준으로 AI 에 요청 (좌표·JSON 지시 포함)',
      'Bangkok' in p1 and '35.8333' in p1 and 'JSON' in p1 and o.get('miGeoAsked', 0) >= 1, p1[:90])
check('quickjs: 카드 5장 — ⭐1·2·3스타 · 😋 빕 구르망 · 🍽️ 셀렉티드 배지 모두 표시 · 5곳 · Bangkok',
      o.get('miState') == 'ok' and o.get('miCount') == 5 and o.get('miBadges') is True and o.get('miFound') is True,
      str(o.get('miState')) + ' n=' + str(o.get('miCount')))
check('quickjs: 카드 — 현지어+한국어 이름 · 대표 메뉴 · 1인 예상 가격 · 예약/웨이팅 팁',
      o.get('miCards') is True)
check('quickjs: 카드 — 🗺️ 구글 지도 열기 버튼(map 액션 · 이름+도시+michelin 검색) · 상태 문구 비움',
      o.get('miMapBtn') is True and (o.get('miStatus') or '') == '')
check('quickjs: 도시 입력칸 Tokyo 검색 → AI 요청에 Tokyo · 결과 Bangkok 대신 Tokyo 기준',
      'Tokyo' in (o.get('miSearchPrompt') or '') and o.get('miSearchPlace') == 'Tokyo' and o.get('miSearchState') == 'ok')
check('quickjs: 빈 도시 검색 → 도시 이름을 넣어 주세요 안내 (상태·토스트) · AI 호출 안 함',
      o.get('miNeedCityState') == 'needcity' and '도시나 지역 이름' in (o.get('miNeedCityStatus') or '')
      and '도시나 지역 이름' in (o.get('miNeedCityToast') or ''))
check('quickjs: 📍 현재 위치 버튼 → 입력칸 비우고 GPS 기준 요청(Bangkok) · 도시명 없으면 좌표로 요청',
      o.get('miHereCityCleared') is True and 'Bangkok' in (o.get('miHerePrompt') or '')
      and 'latitude 35.8333' in (o.get('miCoordPrompt') or '') and 'current location' in (o.get('miCoordPrompt') or ''))
check('quickjs: AI 키 없음 → aiNoKey 안내 + 🗺️ 지도에서 미슐랭 식당 찾기 fallback(michelin restaurant Busan)',
      o.get('miNoKeyState') == 'nokey' and 'Gemini' in (o.get('miNoKeyStatus') or '') and o.get('miNoKeyFallback') is True,
      str(o.get('miNoKeyState')))
check('quickjs: AI 오류 → miFail 안내 + fallback(Paris) · JSON 아님 → fail · 빈 배열 → empty 안내',
      o.get('miFailState') == 'fail' and '목록을 가져오지 못했어요' in (o.get('miFailStatus') or '') and o.get('miFailFallback') is True
      and o.get('miBadJsonState') == 'fail' and o.get('miEmptyState') == 'empty' and '찾지 못했어요' in (o.get('miEmptyStatus') or ''))
check('quickjs: 파싱 — 코드펜스 제거 · 빈 이름 제외 · 등급 정규화(2 stars→miGrade2 · Bib Gourmand→miBib · selected→miSel · star3→miGrade3)',
      o.get('parseN') == 4 and o.get('parseGrades') == ['miGrade2', 'miBib', 'miSel', 'miGrade3'], str(o.get('parseGrades')))
check('quickjs: English 로 바꾸면 카드 라벨·제목이 영어로 (⭐ 1 Star · 🗺️ Open in Google Maps · ⭐ Michelin Guide) · AI 다시 호출 안 함',
      o.get('miLangEn') is True and o.get('miLangNoNewAi') is True and o.get('miLangTitle') is True,
      str([o.get('miLangEn'), o.get('miLangNoNewAi'), o.get('miLangTitle')]))
check('quickjs: 도구 닫기 → hidden · toolCur 빈 값', o.get('miClosed') is True)

# ======================================================================
print('\n%d개 검사 · 실패 %d개' % (checks[0], len(fails)))
if fails:
    print('실패:', ', '.join(fails))
    sys.exit(1)
print('v216 모든 검사 통과 ✅')
