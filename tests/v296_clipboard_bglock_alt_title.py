# -*- coding: utf-8 -*-
"""v296 검사 — June bee v296 (1.0.151) 📋 클립보드 붙여넣기 · 🔒 배경잠금 · 🎡 2안 제목 · 🧹 커뮤니티/비서모드 중복 엣지 탭

  준 실기기 제보(2026-12-21) 3건 + 추가 요청 2건:
  ① API 키 📋 붙여넣기 실패 — 입력칸을 길게 눌러 붙여넣으면 실제 키가 들어감
     · Kotlin readClipboardInfo(): {ok,text,reason} — itemCount 전체 순회(item.text → coerceToText → htmlText 태그 제거),
       hasWindowFocus/ no_focus · SecurityException / exception · CountDownLatch 1200ms / timeout · clip null / no_clip · empty
       기존 readClipboard(): String 시그니처는 호환 유지, 800ms → 1200ms
     · JS v286KeyPaste: AND.readClipboardInfo() 우선 → 구형 AND.readClipboard() → navigator.clipboard.readText() 폴백,
       진짜 비었을 때(empty/no_clip)만 "비어 있어요", 원인별 7개 국어 안내 + "입력칸을 길게 눌러 붙여넣어 주세요"
     · prep 모듈 지연 로딩 보장: aiConnectOpen/aiConnectShow238/aiShowSettings/설정 열기에서 jbAiEnsurePrep()
       + #v286KeyPaste 위임 안전망
  ② jbBgLock 이 html/body(본체 번역기 화면)까지 잠그지 않아 #v294AltOverlay 스크롤이 뒤 화면을 밀던 문제
     · html.jbBgLock, body.jbBgLock{overflow:hidden !important; overscroll-behavior:none !important; touch-action:none !important}
     · 잠글 때 window.scrollY / documentElement.scrollTop / body.scrollTop / #aiModal .procard.scrollTop 저장 → 풀 때 정확히 복원
     · 오버레이 내부 스크롤 영역(.p168scroll · #v256BookPage · #v261DetailBody · #v261SavedList · #v294Alt* · #v276CommModal .v276scroll ·
       #v285FoodModal · .promodal .procard 등)은 touch-action:pan-y pan-x · overscroll-behavior:contain 으로 계속 스크롤 가능
     · aiModal 단독 열림/메인 번역기만 보일 때는 jbBgLock 없음
  ③ 2안 카드 제목이 `ind…` — 원인 확인:
     v229CourseRulesText #15 스키마가 alt.theme 에 영어 "indoor & relaxed" 를 그대로 지시 → v229ParseAltFromJson 이
     alt.theme 를 그대로 저장 → v294AltPaint 가 theme 을 title 보다 먼저 출력 → #v294AltName(nowrap+ellipsis) 에서 `ind…`
     → v294AltTitleText(alt): 일반 영어 테마/제목이면 현재 UI 언어 v294AltTheme('실내·여유 코스') 로 표시, 실제 제목이 있으면 제목 우선
  ④ 커뮤니티 화면 오른쪽 🎙️ 번역기 알약 탭(#v291CommTrTab) 제거 — 왼쪽 🧳 비서 탭(#v291CommTripTab) · 상단 탭 전환 유지
  ⑤ 비서 모드 ON — 마지막 번역기 화면 오른쪽 '비서' 슬라이더(#swipeHintRight · #v224EdgeRail) 숨김 (html.jbAsstMode CSS + v178AssistOpen 가드)

  · 버전 296 / 1.0.151 · v296 공지 7개 국어 · esprima · assets SHA-256
  python3 tests/v296_clipboard_bglock_alt_title.py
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
raw_html = open(path, encoding='utf-8').read()
html = raw_html
try:
    import v290_testlib as _v290tl
    html = _v290tl.inline_modules(html)
except Exception:
    pass

ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
GRADLE_TXT = open(os.path.join(ROOT, 'android', 'app', 'build.gradle.kts'), encoding='utf-8').read()
KT_PATH = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice', 'MainActivity.kt')
KT = open(KT_PATH, encoding='utf-8').read()
LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uac00-\ud7af]')
MODULES = ['v160-i18n.js', 'jb215-i18n.js', 'notices.js', 'jb215-data.js', 'help.js', 'tips.js',
           'v234-drawer.js', 'v281-hub.js', 'v238-v279.js']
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
    indent = 2
    if i < 0:
        i = src.find('\n    function ' + name + '(')
        indent = 4
    if i < 0:
        return ''
    j = src.find('\n' + ' ' * indent + 'function ', i + 5)
    k = src.find('\n' + ' ' * indent + '(function ', i + 5)
    ends = [x for x in [j, k, len(src)] if x > 0]
    return src[i:min(ends)]


def mod(name):
    fp = os.path.join(ROOT, 'modules', name)
    return open(fp, encoding='utf-8').read() if os.path.exists(fp) else ''


def sha(fp):
    return hashlib.sha256(open(fp, 'rb').read()).hexdigest()


def i18n_row(r238, key):
    m = re.search(key + r":\{([^}]*)\}", r238)
    if not m:
        return {}
    return dict(re.findall(r"(ko|en|ja|zh|th|vi|es):'([^']*)'", m.group(1)))


# ======================================================================
print('[① 버전 296 / 1.0.151 · v296 공지 7개 국어 · esprima · assets SHA-256]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 351 · versionName 1.0.151',
      vc is not None and int(vc.group(1)) == 351 and vn is not None and vn.group(1) == '1.0.151')
check('1.0.151 정확히 9군데(푸터 2 + appVersion 7) · 1.0.95 잔존 0 · 폴백/상수 296',
      html.count('1.0.151') == 9 and html.count('1.0.95') == 0
      and "ver = '1.0.' + '151'" in html
      and "var V265_VERSION = '1.0.' + '151', V265_VERSION_CODE = 351;" in html
      and "June bee Version 1.0.151" in html, str(html.count('1.0.151')))
cards = re.findall(r'✨ June bee v296 [^<]*</b><span class="ntx">([^<]*)</span>', html)
ko_need = ['클립보드', '스크롤', '2안', '커뮤니티', '번역기']
missing = [k for k in ko_need if not cards or k not in cards[0]]
check('v296 공지 7개 국어 · 비한국어 한글 0건 · 한국어에 핵심어 모두',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)] and not missing,
      str(len(cards)) + ' missing=' + str(missing))
check('v296 카드 7개 국어 유지 (맨 위 v297 카드 아래 · v295·v294·v293 위)',
      all(("<div class=\"ncard\"><b class=\"nttl\">✨ June bee v296 " in html) for lg in LANGS[1:])
      and "noticeBody:{ko:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v351 업데이트" in html
      and html.find('✨ June bee v297 ') < html.find('✨ June bee v296 ') < html.find('✨ June bee v295 ') < html.find('✨ June bee v294 ') < html.find('✨ June bee v293 '))
blocks = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js, err_js = True, ''
for b in blocks:
    if not b.strip():
        continue
    try:
        esprima.parseScript(b)
    except Exception as exc:  # noqa: BLE001
        ok_js = False
        err_js = str(exc)[:140]
        break
mods_ok = True
for mf in MODULES:
    try:
        esprima.parseScript(mod(mf))
    except Exception as exc:  # noqa: BLE001
        mods_ok = False
        err_js = mf + ': ' + str(exc)[:100]
check('esprima — index.html 인라인 스크립트 + modules/*.js 9개 문법 통과', ok_js and mods_ok, err_js)
same = (sha(os.path.join(ROOT, 'index.html')) == sha(os.path.join(ASSETS, 'index.html')))
for mf in MODULES:
    same = same and os.path.exists(os.path.join(ASSETS, 'modules', mf)) and sha(os.path.join(ROOT, 'modules', mf)) == sha(os.path.join(ASSETS, 'modules', mf))
check('index.html · modules/*.js 9개 root == android assets SHA-256 일치', same, sha(os.path.join(ROOT, 'index.html'))[:12])

# ======================================================================
print('\n[② 📋 API 키 붙여넣기 — Kotlin readClipboardInfo · JS 우선순위 · 원인별 안내 · prep 지연 로딩 보장]')
# ======================================================================
check('Kotlin — readClipboard(): String 시그니처 유지 · readClipboardInfo(): String @JavascriptInterface 추가',
      '@JavascriptInterface\n        fun readClipboard(): String' in KT
      and '@JavascriptInterface\n        fun readClipboardInfo(): String' in KT)
check('Kotlin — clip.itemCount 전체 순회 · item.text → coerceToText → htmlText(태그 제거) · readClipboardNow 도 새 헬퍼 사용',
      'for (i in 0 until count)' in KT and 'item.text?.toString()' in KT
      and 'item.coerceToText(this@MainActivity)' in KT and 'item.htmlText?.toString()' in KT
      and 'replace(Regex("<[^>]*>"), " ")' in KT
      and 'private fun readClipboardText(clip: ClipData): String' in KT
      and 'readClipboardText(clip)' in KT)
check('Kotlin — CountDownLatch 1200ms · reason ok/empty/no_clip/timeout/exception/no_focus 구분 · JSON {ok,text,reason}',
      'latch.await(1200, TimeUnit.MILLISECONDS)' in KT and '800' not in KT[KT.find('fun readClipboard(): String'):KT.find('fun readClipboardInfo(): String')]
      and all(('"%s"' % r) in KT for r in ['ok', 'empty', 'no_clip', 'timeout', 'exception', 'no_focus'])
      and 'JSONObject().put("ok", ok).put("text", text).put("reason", reason)' in KT
      and 'hasWindowFocus()' in KT and 'catch (e: SecurityException)' in KT)
check('index.html — Native.readClipboardInfo 브리지(B.readClipboardInfo) · Native.readClipboard 유지',
      'Native.readClipboardInfo = function()' in html and 'B.readClipboardInfo' in html
      and 'Native.readClipboard = function()' in html)
r238 = mod('v238-v279.js')
new_keys = ['v291ClipNoFocus', 'v291ClipTimeout', 'v291ClipError']
rows = {k: i18n_row(r238, k) for k in new_keys + ['v291ClipEmpty', 'v291ClipNotKey']}
check('7개 국어 — v291ClipNoFocus/Timeout/Error 신규 + Empty/NotKey 유지 · 비한국어 한글 0건 · "길게 눌러 붙여넣" 안내',
      all(rows[k] and all(rows[k].get(l) for l in LANGS) for k in rows)
      and not any(HANGUL.search(rows[k][l]) for k in new_keys for l in LANGS[1:])
      and all('길게 눌러 붙여넣' in rows[k]['ko'] for k in new_keys)
      and all(rows[k]['en'] for k in new_keys))
kp = func_src(r238, 'v286KeyPaste')
i_info = kp.find('AND_REF.readClipboardInfo')
i_and = kp.find('AND_REF.readClipboard()')
i_web = kp.find('navigator.clipboard.readText()')
check('v304 v286KeyPaste — window.AndroidNative(AND_REF).readClipboardInfo 우선 → 구형 readClipboard() → 웹 readText() 순서 · 원인별 키 호출',
      'window.AndroidNative' in kp and i_info > 0 and i_and > i_info and i_web > i_and
      and all(x in kp for x in ['v291ClipNoFocus', 'v291ClipTimeout', 'v291ClipError', 'v291ClipEmpty', 'v291ClipNotKey'])
      and "toast238(tr('aiConnectPasteFail'))" in kp and 'v265KeyExtract(t)' in kp and 'inp.value = k;' in kp)
check('prep 지연 로딩 보장 — jbAiEnsurePrep() → jb290Ensure(\'prep\') · aiConnectShow238/aiShowSettings/설정 열기 호출 · #v286KeyPaste 위임 안전망',
      'function jbAiEnsurePrep()' in html and "window.jb290Ensure('prep'" in func_src(html, 'jbAiEnsurePrep')
      and 'jbAiEnsurePrep()' in func_src(html, 'aiConnectShow238')
      and 'jbAiEnsurePrep()' in func_src(html, 'aiShowSettings')
      and "jbAiEnsurePrep(); }catch(ePrepA)" in html
      and "if(n.id === 'v286KeyPaste')" in html and 'window.v286KeyPaste()' in html and "addEventListener('click'" in html)

KP_H = r'''
var __inp = { value:'', dispatchEvent:function(){} };
var __toasts = [];
var __infoRaw = '', __legacyText = '', __webText = '', __webMode = 'fail';
var __calls = { info:0, legacy:0, web:0 };
var AND = {
  readClipboardInfo:function(){ __calls.info++; return __infoRaw; },
  readClipboard:function(){ __calls.legacy++; return __legacyText; }
};
var navigator = { clipboard:{ readText:function(){ __calls.web++; return { then:function(ok, fail){ if(__webMode === 'fail') fail(); else ok(__webText); } }; } } };
function gid(id){ return id === 'aiKeyInput' ? __inp : null; }
function toast238(m){ __toasts.push(String(m)); }
function tr(k){ return k; }
function aiUiText(k, d){ return d; }
function v265KeyExtract(t){ var m = String(t || '').match(/AIza[0-9A-Za-z_\-]{10,}/); return m ? m[0] : ''; }
var window = { v291T:function(k){ return k; } };
var Event = function(t){ this.type = t; };
''' + kp + r'''
var out = {};
function reset(){ __inp.value = ''; __toasts = []; __calls = { info:0, legacy:0, web:0 }; }
/* 1) readClipboardInfo ok 키 → 바로 입력, legacy/web 호출 0 */
reset(); __infoRaw = JSON.stringify({ ok:true, text:'my key AIzaSyFROMINFO1234567890 end', reason:'ok' });
out.r1 = v286KeyPaste(); out.v1 = __inp.value; out.c1 = __calls;
/* 2) no_focus + 웹 실패 → v291ClipNoFocus */
reset(); __infoRaw = JSON.stringify({ ok:false, text:'', reason:'no_focus' });
out.r2 = v286KeyPaste(); out.t2 = __toasts.slice();
/* 3) timeout */
reset(); __infoRaw = JSON.stringify({ ok:false, text:'', reason:'timeout' });
out.r3 = v286KeyPaste(); out.t3 = __toasts.slice();
/* 4) exception */
reset(); __infoRaw = JSON.stringify({ ok:false, text:'', reason:'exception' });
out.r4 = v286KeyPaste(); out.t4 = __toasts.slice();
/* 5) empty */
reset(); __infoRaw = JSON.stringify({ ok:false, text:'', reason:'empty' });
out.r5 = v286KeyPaste(); out.t5 = __toasts.slice();
/* 6) no_clip → 비어 있음 안내 */
reset(); __infoRaw = JSON.stringify({ ok:false, text:'', reason:'no_clip' });
out.r6 = v286KeyPaste(); out.t6 = __toasts.slice();
/* 7) ok true 인데 키 형식 아님 + 웹 실패 → NotKey */
reset(); __infoRaw = JSON.stringify({ ok:true, text:'hello', reason:'ok' });
out.r7 = v286KeyPaste(); out.t7 = __toasts.slice();
/* 8) 구형 브리지(readClipboardInfo 없음) → AND.readClipboard() 폴백 */
reset(); delete AND.readClipboardInfo; __legacyText = 'AIzaSyFROMLEGACY1234567890';
out.r8 = v286KeyPaste(); out.v8 = __inp.value; out.c8 = __calls;
JSON.stringify(out);
'''
try:
    qk = json.loads(quickjs.Context().eval(KP_H))
except Exception as exc:  # noqa: BLE001
    print('  quickjs(keypaste) 오류:', str(exc)[:400])
    qk = {}
check('quickjs: 붙여넣기 — readClipboardInfo ok 키면 legacy/web 호출 0회로 바로 #aiKeyInput 입력',
      qk.get('r1') is True and qk.get('v1') == 'AIzaSyFROMINFO1234567890'
      and qk.get('c1', {}).get('info') == 1 and qk.get('c1', {}).get('legacy') == 0 and qk.get('c1', {}).get('web') == 0,
      str(qk.get('c1')) + ' ' + str(qk.get('v1'))[:40])
def _tq(k): return ''.join(qk.get(k) or [])
check('v304 quickjs: 원인별 안내 — 원문 키가 아니라 dflt 안내문(포커스 없음/시간 초과/오류/비어 있음/키 형식 아님)을 보여 준다',
      '클립보드를 읽을 수 없어요' in _tq('t2') and '시간이 너무 걸렸어요' in _tq('t3')
      and '읽지 못했어요' in _tq('t4') and '비어 있어요' in _tq('t5')
      and '비어 있어요' in _tq('t6') and '키 형식이 아니에요' in _tq('t7')
      and 'v291Clip' not in ''.join(_tq(k) for k in ['t2','t3','t4','t5','t6','t7']),
      str({k: qk.get(k) for k in ['t2', 't3', 't4', 't5', 't6', 't7']})[:220])
check('quickjs: 구형 브리지 폴백 — readClipboardInfo 가 없으면 AND.readClipboard() 로 키 입력',
      qk.get('r8') is True and qk.get('v8') == 'AIzaSyFROMLEGACY1234567890' and qk.get('c8', {}).get('legacy') == 1,
      str(qk.get('c8')) + ' ' + str(qk.get('v8'))[:40])

EP_H = r'''
var __ensured = [], __saved = null, __inits = [];
var window = {
  jb290IsLoaded:function(){ return false; },
  jb290Ensure:function(name, cb){ __ensured.push(name); __saved = cb; return false; },
  ai238Init:function(keep){ __inits.push(keep); }
};
function __fakeWindow(){ return window; }
''' + func_src(html, 'jbAiEnsurePrep') + r'''
var out = {};
out.ret = jbAiEnsurePrep();
out.ensured = __ensured.slice();
__saved(true);
out.inits = __inits.slice();
window.jb290IsLoaded = function(){ return true; };
__ensured = [];
out.ret2 = jbAiEnsurePrep();
out.ensured2 = __ensured.slice();
JSON.stringify(out);
'''
try:
    qe = json.loads(quickjs.Context().eval(EP_H))
except Exception as exc:  # noqa: BLE001
    print('  quickjs(jbAiEnsurePrep) 오류:', str(exc)[:300])
    qe = {}
check('quickjs: jbAiEnsurePrep — prep 미로드면 jb290Ensure(\'prep\') 호출 · 로드 후 ai238Init(true) · 이미 로드면 호출 0',
      qe.get('ret') is True and qe.get('ensured') == ['prep'] and qe.get('inits') == [True]
      and qe.get('ret2') is True and qe.get('ensured2') == [], str(qe))

# ======================================================================
print('\n[③ 🔒 jbBgLock — html/body 전체 잠금 · scroll 저장/복원 · 내부 스크롤 보장]')
# ======================================================================
check('CSS — html.jbBgLock, body.jbBgLock{overflow:hidden !important; overscroll-behavior:none !important; touch-action:none !important}',
      'html.jbBgLock, body.jbBgLock{overflow:hidden !important; overscroll-behavior:none !important; touch-action:none !important}' in raw_html)
css296 = cut('/* v296: html/body(본체 번역기 화면)까지 전체 잠금', '/* ==== /v294 ==== */', raw_html)
need_sel = ['.p168scroll', '#v256BookPage', '#v261DetailBody', '#v261SavedList', '#v294AltOverlay', '#v294AltCards',
            '#v276CommModal .v276scroll', '#v285FoodModal', '.promodal .procard']
check('CSS — 오버레이 내부 실제 스크롤 영역에 touch-action:pan-y pan-x · overscroll-behavior:contain 보장',
      all(s in css296 for s in need_sel)
      and 'touch-action:pan-y pan-x !important; overscroll-behavior:contain !important' in css296
      and 'body.jbBgLock #aiModal .procard{overflow-y:hidden !important' in raw_html)
applyf = func_src(raw_html, 'v294BgLockApply')
check('v294BgLockApply — 잠글 때 html/body 둘 다 class 토글 · window.scrollY/documentElement/body/.procard.scrollTop 저장',
      "document.documentElement" in applyf
      and "htmlEl.classList.add('jbBgLock')" in applyf and "bodyEl.classList.add('jbBgLock')" in applyf
      and "htmlEl.classList.remove('jbBgLock')" in applyf and "bodyEl.classList.remove('jbBgLock')" in applyf
      and 'v294BgLockWinY' in applyf and 'v294BgLockDocTop' in applyf and 'v294BgLockBodyTop' in applyf
      and 'v294BgLockTop = v294BgLockEl.scrollTop' in applyf)
check('v300 v294BgLockApply — 풀 때 procard · body/html scrollTop · window.scrollTo 복원 · aiModal 숨김과 무관하게 번역기 화면 모달도 잠금',
      'pc.scrollTop = v294BgLockTop' in applyf
      and 'bodyEl.scrollTop = v294BgLockBodyTop' in applyf and 'htmlEl.scrollTop = v294BgLockDocTop' in applyf
      and 'window.scrollTo(0, v294BgLockWinY)' in applyf
      and "if(!ai || ai.hidden) return false;" not in func_src(raw_html, 'v294BgLockNeeded')
      and 'proModal' in func_src(raw_html, 'v294BgLockNeeded'))

bg_code = cut('  /* ---- v294 공통 스크롤 잠금(jbBgLock)', '  /* ---- v294 책자 스크롤', raw_html)
BG_H = r'''
var __vis = { aiModal: true, v294AltOverlay: false };
var V178_LAYERS = [];
function __cls(){
  var s = {};
  return { add:function(c){ s[c] = 1; }, remove:function(c){ delete s[c]; }, contains:function(c){ return !!s[c]; }, _s:s };
}
var __htmlCls = __cls(), __bodyCls = __cls();
var __html = { scrollTop: 120, classList: __htmlCls };
var __body = { scrollTop: 40, classList: __bodyCls };
var __pc = { scrollTop: 55 };
var __scrollTo = [];
var window = { scrollY: 120, pageYOffset: 120, scrollTo:function(x, y){ __scrollTo = [x, y]; } };
var document = {
  documentElement: __html,
  body: __body,
  getElementById:function(id){
    if(__vis[id] !== undefined) return { hidden: !__vis[id] };
    return null;
  },
  querySelector:function(sel){ if(sel === '#aiModal .procard') return __pc; return null; },
  querySelectorAll:function(){ return []; }
};
''' + bg_code + r'''
var out = {};
/* 1) aiModal + v294AltOverlay → 전체 잠금 */
__vis.aiModal = true; __vis.v294AltOverlay = true;
out.need1 = v294BgLockApply();
out.lockHtml1 = __htmlCls.contains('jbBgLock'); out.lockBody1 = __bodyCls.contains('jbBgLock');
/* 잠금 중 사용자가 스크롤해서 값이 0 이 됐다고 가정 → 풀 때 복원돼야 함 */
__html.scrollTop = 0; __body.scrollTop = 0; __pc.scrollTop = 0; window.scrollY = 0;
__vis.v294AltOverlay = false;
out.need2 = v294BgLockApply();
out.unlockHtml2 = __htmlCls.contains('jbBgLock'); out.unlockBody2 = __bodyCls.contains('jbBgLock');
out.restoredPc = __pc.scrollTop; out.restoredHtml = __html.scrollTop; out.restoredBody = __body.scrollTop; out.scrollTo = __scrollTo.slice();
/* 2) aiModal 단독 → 잠금 없음 */
out.need3 = v294BgLockApply();
out.onlyAiHtml = __htmlCls.contains('jbBgLock'); out.onlyAiBody = __bodyCls.contains('jbBgLock');
/* 3) aiModal 숨김 + 오버레이만 → 잠금 없음 */
__vis.aiModal = false; __vis.v294AltOverlay = true;
out.need4 = v294BgLockApply();
out.hiddenAiHtml = __htmlCls.contains('jbBgLock');
/* 4) 메인 번역기만 (모두 숨김) → 잠금 없음 */
__vis.v294AltOverlay = false;
out.need5 = v294BgLockApply();
out.mainHtml = __htmlCls.contains('jbBgLock');
JSON.stringify(out);
'''
try:
    qb = json.loads(quickjs.Context().eval(BG_H))
except Exception as exc:  # noqa: BLE001
    print('  quickjs(jbBgLock) 오류:', str(exc)[:400])
    qb = {}
check('quickjs: 2안 오버레이 위에서 잠금 → html·body 클래스 모두 부착 · 풀면 제거 + procard/html/body scrollTop · window.scrollTo 정확 복원',
      qb.get('need1') is True and qb.get('lockHtml1') is True and qb.get('lockBody1') is True
      and qb.get('need2') is False and qb.get('unlockHtml2') is False and qb.get('unlockBody2') is False
      and qb.get('restoredPc') == 55 and qb.get('restoredHtml') == 120 and qb.get('restoredBody') == 40
      and qb.get('scrollTo') == [0, 120], str({k: qb.get(k) for k in ['need1', 'need2', 'restoredPc', 'restoredHtml', 'restoredBody', 'scrollTo']}))
check('quickjs: v300 aiModal 단독 미적용 · aiModal 숨김+오버레이(번역기 화면 모달)는 잠금 적용 · 메인 번역기만 미적용',
      qb.get('need3') is False and qb.get('onlyAiHtml') is False and qb.get('onlyAiBody') is False
      and qb.get('need4') is True and qb.get('hiddenAiHtml') is True
      and qb.get('need5') is False and qb.get('mainHtml') is False, str({k: qb.get(k) for k in ['need3', 'need4', 'need5']}))

# ======================================================================
print('\n[④ 🎡 2안 카드 제목 — 원인(alt.theme 영어 "indoor & relaxed") 확인 · 현재 UI 언어로 표시]')
# ======================================================================
altp = func_src(raw_html, 'v294AltPaint')
alt_t = func_src(raw_html, 'v294AltTitleText')
check('원인 확인 — 프롬프트 규칙 #15 가 alt.theme 에 "indoor & relaxed" 를 지시 · v229ParseAltFromJson 이 theme 그대로 저장 · 기존 paint 가 theme 우선',
      '"theme":"indoor & relaxed"' in func_src(raw_html, 'v229CourseRulesText')
      and "theme:String(raw.theme || raw.title || '').trim()" in func_src(raw_html, 'v229ParseAltFromJson')
      and 'v294AltTitleText(cur.alt)' in altp and '(cur.alt && cur.alt.theme) || (cur.alt && cur.alt.title)' not in altp)
check('v294AltTitleText — 일반 영어 테마/제목 판별 · 실제 제목 우선 · 없으면 v215T(\'v294AltTheme\') 현재 UI 언어',
      'function v294AltTitleText(alt)' in raw_html and "v215T('v294AltTheme')" in alt_t
      and 'indoor|indoors' in alt_t and 'relaxed|relax' in alt_t and 'alt && alt.title' in alt_t and 'alt && alt.theme' in alt_t)
ALT_H = r'''
var window = {};
function v215T(k){ return (k === 'v294AltTheme') ? '실내·여유 코스' : k; }
''' + alt_t + r'''
var out = {};
out.a = v294AltTitleText({ title:'', theme:'indoor & relaxed' });
out.b = v294AltTitleText({ title:'Indoor & Relaxed', theme:'indoor & relaxed' });
out.c = v294AltTitleText({ title:'여유로운 파타야', theme:'indoor & relaxed' });
out.d = v294AltTitleText({ title:'', theme:'여유로운 실내' });
out.e = v294AltTitleText({ title:'', theme:'' });
out.f = v294AltTitleText({ title:'2nd plan title', theme:'indoor & relaxed' });
out.g = v294AltTitleText({ title:'Pattaya Cafe Route', theme:'indoor & relaxed' });
out.h = v294AltTitleText(null);
JSON.stringify(out);
'''
try:
    qa = json.loads(quickjs.Context().eval(ALT_H))
except Exception as exc:  # noqa: BLE001
    print('  quickjs(v294AltTitleText) 오류:', str(exc)[:300])
    qa = {}
check('quickjs: 2안 제목 — indoor & relaxed/2nd plan title/빈 값 → "실내·여유 코스" · 실제 한국어 제목·영어 고유 제목은 그대로',
      qa.get('a') == '실내·여유 코스' and qa.get('b') == '실내·여유 코스'
      and qa.get('c') == '여유로운 파타야' and qa.get('d') == '여유로운 실내'
      and qa.get('e') == '실내·여유 코스' and qa.get('f') == '실내·여유 코스'
      and qa.get('g') == 'Pattaya Cafe Route' and qa.get('h') == '실내·여유 코스', str(qa))

# ======================================================================
print('\n[⑤ 🧹 커뮤니티 화면 오른쪽 🎙️ 번역기 알약 탭 제거 — 왼쪽 🧳 비서 · 상단 [✕] 유지 · v298: 상단 2개 탭 삭제]')
# ======================================================================
check('CSS — #v276CommModal #v291CommTrTab{display:none !important; pointer-events:none !important}',
      '#v276CommModal #v291CommTrTab{display:none !important; pointer-events:none !important}' in raw_html)
check('유지 — 커뮤니티 왼쪽 🧳 비서 탭(#v291CommTripTab) · 상단 ✕ 닫기 — v298: 여행비서/커뮤니티 2개 탭(#v276TabTrip·#v276TabComm·#v276AiTabs) 삭제 · 번역기 왼쪽 🌏 커뮤니티 탭(#v291TrCommTab)',
      'class="v283commtab left triptab" id="v291CommTripTab"' in raw_html
      and 'id="v291CommTripTab"' in raw_html and 'id="v291CommTrTab"' in raw_html
      and 'id="v276CommClose"' in raw_html and 'id="v276TabTrip"' not in raw_html and 'id="v276TabComm"' not in raw_html
      and 'id="v276AiTabs"' not in raw_html
      and 'class="v283commtab left" id="v291TrCommTab"' in raw_html)
check('숨김 규칙은 커뮤니티 오른쪽 탭에만 — 왼쪽 비서 탭/번역기 커뮤니티 탭/상단 탭을 숨기는 규칙 없음',
      '#v276CommModal #v291CommTripTab' not in raw_html and '#v276CommModal #v291TrCommTab' not in raw_html
      and '#v276CommModal #v276TabTrip' not in raw_html and '#v276CommModal #v276TabComm' not in raw_html
      and "wireTab('v291CommTripTab', 'right'" in raw_html and "wireTab('v291TrCommTab', 'right'" in raw_html)

# ======================================================================
print('\n[⑥ 🚫 비서 모드 ON — 마지막 번역기 화면 오른쪽 "비서" 엣지 탭(#swipeHintRight) 숨김]')
# ======================================================================
check('CSS — html.jbAsstMode #swipeHintRight, html.jbAsstMode #v224EdgeRail{display:none !important; pointer-events:none !important}',
      'html.jbAsstMode #swipeHintRight, html.jbAsstMode #v224EdgeRail{display:none !important; pointer-events:none !important}' in raw_html)
syncf = func_src(raw_html, 'v291SyncEdgeTabs')
check('v291SyncEdgeTabs — 비서 모드 ON 이면 html.jbAsstMode 부착 · OFF 면 제거 · #swipeHintRight hidden+display none · #v291TrCommTab 은 모드 반대로',
      "classList.add('jbAsstMode')" in syncf and "classList.remove('jbAsstMode')" in syncf
      and "var aHide = hide || (mode === 'assistant');" in syncf
      and "assist.style.display = aHide ? 'none' : ''" in syncf
      and "trcomm.hidden = tHide" in syncf)
check('v178AssistOpen — 비서 모드 ON 이면 오른쪽 슬라이더로 비서를 열지 않는다 (가드)',
      "v285SwipeMode() === 'assistant'" in func_src(raw_html, 'v178AssistOpen')
      and 'return false;' in func_src(raw_html, 'v178AssistOpen'))
SYNC_H = r'''
var __mode = 'assistant';
function mk(id, hidden){ return { id:id, hidden:!!hidden, style:{display:''}, textContent:'', title:'', setAttribute:function(){} }; }
var __els = {
  swipeHintRight: mk('swipeHintRight', false),
  v291TrCommTab: mk('v291TrCommTab', true),
  v291TrCommTabLab: mk('v291TrCommTabLab', false),
  v291CommTripTabLab: mk('v291CommTripTabLab', false),
  v291CommTrTabLab: mk('v291CommTrTabLab', false),
  v291CommTripTab: mk('v291CommTripTab', false),
  v291CommTrTab: mk('v291CommTrTab', false)
};
var __deCls = {};
var document = {
  getElementById:function(id){ return __els[id] || null; },
  documentElement:{ classList:{ add:function(c){ __deCls[c] = 1; }, remove:function(c){ delete __deCls[c]; }, contains:function(c){ return !!__deCls[c]; } } }
};
var window = {};
function v291T(k){ return String(k); }
function v285SwipeMode(){ return __mode; }
function swipeHintsHidden(){ return false; }
''' + syncf + r'''
var out = {};
/* 비서 모드 ON */
__mode = 'assistant'; v291SyncEdgeTabs();
out.a_rightHidden = __els.swipeHintRight.hidden; out.a_rightDisp = __els.swipeHintRight.style.display;
out.a_asstClass = document.documentElement.classList.contains('jbAsstMode');
out.a_trcommHidden = __els.v291TrCommTab.hidden;
/* 번역기 모드 OFF 복귀 */
__mode = 'translator'; v291SyncEdgeTabs();
out.b_rightHidden = __els.swipeHintRight.hidden; out.b_rightDisp = __els.swipeHintRight.style.display;
out.b_asstClass = document.documentElement.classList.contains('jbAsstMode');
out.b_trcommHidden = __els.v291TrCommTab.hidden;
JSON.stringify(out);
'''
try:
    qs = json.loads(quickjs.Context().eval(SYNC_H))
except Exception as exc:  # noqa: BLE001
    print('  quickjs(v291SyncEdgeTabs) 오류:', str(exc)[:300])
    qs = {}
check('quickjs v344: 비서 모드 ON → #swipeHintRight hidden+display:none · html.jbAsstMode 부착 · #v291TrCommTab(🧳 비서) 표시 유지 · 번역기 OFF 복귀 시 #swipeHintRight 원래 표시·클래스 제거 · #v291TrCommTab(🌏 커뮤니티)도 표시',
      qs.get('a_rightHidden') is True and qs.get('a_rightDisp') == 'none' and qs.get('a_asstClass') is True
      and qs.get('a_trcommHidden') is False
      and qs.get('b_rightHidden') is False and qs.get('b_rightDisp') == '' and qs.get('b_asstClass') is False
      and qs.get('b_trcommHidden') is False, str(qs))

AO_H = r'''
var __mode = 'assistant', __opened = 0;
function v285SwipeMode(){ return __mode; }
function aiSwipeOpenAssistant(){ __opened++; return true; }
function openAiModal(){ __opened++; }
''' + func_src(raw_html, 'v178AssistOpen') + r'''
var out = {};
__mode = 'assistant'; out.aRet = v178AssistOpen(); out.aOpened = __opened;
__mode = 'translator'; out.bRet = v178AssistOpen(); out.bOpened = __opened;
JSON.stringify(out);
'''
try:
    qo = json.loads(quickjs.Context().eval(AO_H))
except Exception as exc:  # noqa: BLE001
    print('  quickjs(v178AssistOpen) 오류:', str(exc)[:300])
    qo = {}
check('quickjs: v178AssistOpen — 비서 모드 ON 이면 열지 않음(반환 false) · 번역기 모드 OFF 에서는 기존대로 열림',
      qo.get('aRet') is False and qo.get('aOpened') == 0 and qo.get('bRet') is True and qo.get('bOpened') == 1, str(qo))

print('\n' + '=' * 74)
if fails:
    print('v296 실패 %d / %d' % (len(fails), checks[0]))
    for f in fails:
        print('  -', f)
    sys.exit(1)
print('ALL PASS — %d checks' % checks[0])
