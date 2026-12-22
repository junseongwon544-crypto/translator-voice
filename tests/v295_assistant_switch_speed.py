# -*- coding: utf-8 -*-
"""v295 검사 — June bee v295 (1.0.123) ⚡ 번역기 → 여행 비서 전환 속도 최적화 (8.1초 → 0.2초 이하)

  원준성 님 실기기 v294(#v293PerfBadge) 로그:
    total 9137ms · enter 41 · stop 20 · dom* 8148 [hid 0 · rst 0 · main 0 · map 0 · lang 8148 · first 0 · manual 0 · coach 0] · paint 908 · late 20
  원인: openAiModal() → applyAiLangUi(uiLang || 'ko') → paintAiPack() → v160ApplyExtraUi() 가
        화면 전환 때마다 숨은 #noticeBody(669KB 공지 HTML) 와 숨은 모달 전체를 다시 칠했다 (lang 7,500~8,148ms).

  v295 수정
    ① paintAiPack 스킵 가드 — 이미 같은 uiLang 으로 v160ApplyExtraUi() 를 적용한 상태면 다시 부르지 않고
       syncAiProviderUi() 만 맞춘다 (_v295ExtraUiLang === curLang). 언어가 바뀌면 applyUiLang →
       v160ApplyExtraUi 가 직접 다시 칠하며 _v295ExtraUiLang 을 새 언어로 올린다.
    ② #noticeModal 이 숨겨져 있고 이미 이 화면 언어로 그려 둔 공지면(noticeBody data-v295-lang === 현재 언어)
       v160ApplyExtraUi() 안의 noticeBody.innerHTML 재파싱 + jbNoticeApply() 를 건너뛴다.
       공지 창을 열면 noticeOpen → v267NoticeApply 가 현재 언어 HTML 로 다시 그리고 marker 도 갱신한다.
    ③ 기존 v269 호환: html('noticeBody', 'noticeBody'); 다음 줄의 window.jbNoticeApply() 호출 문자열 그대로.
    ④ 버전 295 / 1.0.123 · v295 공지 7개 국어 · esprima · assets SHA-256 일치

  python3 tests/v295_assistant_switch_speed.py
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


# ======================================================================
print('[① 버전 295 / 1.0.123 · v295 공지 7개 국어 · esprima · assets SHA-256]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 323 · versionName 1.0.123',
      vc is not None and int(vc.group(1)) == 323 and vn is not None and vn.group(1) == '1.0.123')
check('1.0.123 정확히 9군데(푸터 2 + appVersion 7) · 1.0.94 잔존 0 · 폴백/상수 295',
      html.count('1.0.123') == 9 and html.count('1.0.94') == 0
      and "ver = '1.0.' + '123'" in html
      and "var V265_VERSION = '1.0.' + '123', V265_VERSION_CODE = 323;" in html
      and "June bee Version 1.0.123" in html, str(html.count('1.0.123')))
cards = re.findall(r'✨ June bee v295 [^<]*</b><span class="ntx">([^<]*)</span>', html)
ko_need = ['전환', '8초', '0.2초', '공지', '언어 변경']
missing = [k for k in ko_need if not cards or k not in cards[0]]
check('v295 공지 7개 국어 · 비한국어 한글 0건 · 한국어에 핵심어 모두',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)] and not missing,
      str(len(cards)) + ' missing=' + str(missing))
check('v296 카드가 각 언어 noticeBody 맨 위 (그 아래 v295·v294·v293 유지)',
      all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v323 " % lg) in html for lg in LANGS[1:])
      and "noticeBody:{ko:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v323 업데이트" in html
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
print('\n[② 정적 코드 — paintAiPack 스킵 가드 · noticeBody 숨김 재파싱 스킵 · v269 호환]')
# ======================================================================
paint = func_src(raw_html, 'paintAiPack')
check('paintAiPack — _v295ExtraUiLang === curLang 이면 v160ApplyExtraUi() 를 건너뛰고 syncAiProviderUi() 만 실행',
      '_v295ExtraUiLang' in paint and '_v295done !== _v295cur' in paint
      and 'v160ApplyExtraUi' in paint and 'syncAiProviderUi' in paint
      and paint.find('_v295done !== _v295cur') < paint.find('try{ v160ApplyExtraUi(); }') < paint.find('syncAiProviderUi()'))
v160 = func_src(raw_html, 'v160ApplyExtraUi')
check('_v295ExtraUiLang 선언 · v160ApplyExtraUi() 끝에서 v160UiLang() 으로 갱신',
      "var _v295ExtraUiLang = '';" in raw_html
      and raw_html.find("var _v295ExtraUiLang = '';") < raw_html.find('function v160ApplyExtraUi(){')
      and "_v295ExtraUiLang = v160UiLang();" in v160
      and v160.rfind('_v295ExtraUiLang = v160UiLang();') < v160.rfind('return true;'))
check('v160ApplyExtraUi — #noticeModal 이 숨겨져 있고 data-v295-lang === 현재 언어면 noticeBody 재파싱·jbNoticeApply 건너뜀',
      '_v295nSkip' in v160 and '_v295nM.hidden' in v160
      and "getAttribute('data-v295-lang') === _v295nL" in v160
      and "setAttribute('data-v295-lang', _v295nL)" in v160
      and 'window.V160_T && window.V160_T.noticeBody' in v160)
check('v269 호환 — html(\'noticeBody\', \'noticeBody\'); + 다음 줄 window.jbNoticeApply() 호출 문자열 그대로',
      "html('noticeBody', 'noticeBody');\n    try{ if(typeof window.jbNoticeApply === 'function') window.jbNoticeApply(); }catch(eN267L){}" in raw_html)
nja = func_src(raw_html, 'v267NoticeApply')
check('v267NoticeApply — 접힘/안접힘 두 경로 모두 data-v295-lang 을 현재 화면 언어로 표시',
      nja.count("setAttribute('data-v295-lang', v160UiLang())") >= 2)
oam = func_src(raw_html, 'openAiModal')
check('openAiModal — applyAiLangUi(uiLang || \'ko\') 경로 그대로 · dom sub-mark 순서 유지 (stop → … → langui → dom)',
      'applyAiLangUi(uiLang || \'ko\');' in oam and "v293Perf.mark('stop')" in oam
      and oam.find("v293Perf.mark('stop')") < oam.find("v293Perf.mark('langui')") < oam.find("v293Perf.mark('dom')"))

# ======================================================================
print('\n[③ quickjs — 진짜 v160ApplyExtraUi() 로 숨은 공지 재파싱 스킵 · 언어 변경 갱신 검증]')
# ======================================================================
V160 = cut('/* ==== v160 all-ui i18n', '/* ==== /v160 all-ui i18n ==== */')
V160 = V160 + '/* ==== /v160 all-ui i18n ==== */' if V160 else ''
V295_H = r'''
var __els = {};
var __writes = 0, __jbCalls = 0;
function mkNoticeBody(){
  var self = { _html: '', _attrs: {}, hidden:false, textContent:'', style:{},
    get innerHTML(){ return self._html; },
    set innerHTML(v){ self._html = String(v); __writes++; },
    setAttribute: function(k,v){ self._attrs[k]=String(v); },
    getAttribute: function(k){ return self._attrs[k]===undefined?null:self._attrs[k]; }
  };
  return self;
}
var __nb = mkNoticeBody();
var __nm = { hidden: true };
function $(id){ if(id === 'noticeBody') return __nb; if(id === 'noticeModal') return __nm; return __els[id] || null; }
var window = {};
window.jbNoticeApply = function(){ __jbCalls++; };
var localStorage = { getItem:function(){ return null; }, setItem:function(){}, removeItem:function(){} };
var document = { querySelectorAll:function(){ return []; }, getElementById:function(id){ return $(id); } };
var uiLang = 'ko';
'''
V295_T = r'''
var out = {};
/* v290NoticeFill 처럼 공지 데이터(7개 국어)가 들어온 상태 */
window.V160_T.noticeBody = { ko:'<div class="ncard"><b class="nttl">KO-NOTICE</b><span class="ntx">한국어</span></div>',
  en:'<div class="ncard"><b class="nttl">EN-NOTICE</b><span class="ntx">English</span></div>',
  ja:'JA-NOTICE', zh:'ZH-NOTICE', th:'TH-NOTICE', vi:'VI-NOTICE', es:'ES-NOTICE' };
uiLang = 'ko';
v160ApplyExtraUi();
out.w1 = __writes; out.jb1 = __jbCalls; out.lang1 = _v295ExtraUiLang; out.mk1 = __nb.getAttribute('data-v295-lang'); out.html1 = __nb.innerHTML;
/* 같은 언어 · 숨김 → noticeBody.innerHTML 재파싱 0회 */
v160ApplyExtraUi(); v160ApplyExtraUi(); v160ApplyExtraUi();
out.w2 = __writes; out.jb2 = __jbCalls;
/* 공지 창을 여는 순간(visible) → 다시 칠한다 */
__nm.hidden = false;
v160ApplyExtraUi();
out.w3 = __writes; out.jb3 = __jbCalls;
/* 공지 창이 열려 있는 동안 직접 호출 → 매번 정상 갱신 */
v160ApplyExtraUi();
out.w4 = __writes; out.jb4 = __jbCalls;
/* 숨긴 뒤 언어 변경 → marker 가 달라 그대로 다시 칠한다 (en) */
__nm.hidden = true;
uiLang = 'en';
v160ApplyExtraUi();
out.w5 = __writes; out.jb5 = __jbCalls; out.lang5 = _v295ExtraUiLang; out.mk5 = __nb.getAttribute('data-v295-lang'); out.html5 = __nb.innerHTML;
/* 같은 en · 숨김 → 다시 0회 */
v160ApplyExtraUi(); v160ApplyExtraUi();
out.w6 = __writes; out.jb6 = __jbCalls;
/* 공지 데이터가 아직 없으면(부팅 직후) 건너뛰지 않고 그대로 진행 */
delete window.V160_T.noticeBody;
__nm.hidden = true;
v160ApplyExtraUi();
out.jb7 = __jbCalls;
JSON.stringify(out);
'''
try:
    ctx = quickjs.Context()
    esprima.parseScript(V160)
    ctx.eval(V295_H)
    ctx.eval(V160)
    ctx.eval(V295_T)
    vr = json.loads(ctx.eval('JSON.stringify(out)'))
except Exception as exc:  # noqa: BLE001
    vr = {}
    print('  quickjs(v160ApplyExtraUi) 오류:', str(exc)[:500])
check('quickjs: 첫 적용 ko → noticeBody.innerHTML 1회 · jbNoticeApply 1회 · data-v295-lang=ko · _v295ExtraUiLang=ko',
      vr.get('w1') == 1 and vr.get('jb1') == 1 and vr.get('lang1') == 'ko' and vr.get('mk1') == 'ko'
      and 'KO-NOTICE' in vr.get('html1', ''), str({k: vr.get(k) for k in ['w1', 'jb1', 'lang1', 'mk1']}))
check('quickjs: 같은 언어로 숨은 채 v160ApplyExtraUi() 3회 더 → noticeBody.innerHTML 쓰기 0회 · jbNoticeApply 0회 (총 1회 유지)',
      vr.get('w2') == 1 and vr.get('jb2') == 1, str([vr.get('w2'), vr.get('jb2')]))
check('quickjs: #noticeModal 을 열면(visible) 다시 칠함 · 열려 있는 동안 직접 호출은 매번 정상 갱신',
      vr.get('w3') == 2 and vr.get('jb3') == 2 and vr.get('w4') == 3 and vr.get('jb4') == 3,
      str([vr.get('w3'), vr.get('jb3'), vr.get('w4'), vr.get('jb4')]))
check('quickjs: 숨긴 채 언어 변경(ko→en) →noticeBody 가 EN 으로 갱신 · marker/lang 갱신 · 같은 en 숨김 2회는 다시 0회',
      vr.get('w5') == 4 and vr.get('jb5') == 4 and vr.get('lang5') == 'en' and vr.get('mk5') == 'en'
      and 'EN-NOTICE' in vr.get('html5', '') and vr.get('w6') == 4 and vr.get('jb6') == 4,
      str({k: vr.get(k) for k in ['w5', 'lang5', 'mk5', 'w6']}))
check('quickjs: 공지 데이터가 아직 없으면(boot) 숨김 스킵 없이 그대로 진행 (기존 부팅 호환)',
      vr.get('jb7') == vr.get('jb5', -1) + 1, str([vr.get('jb5'), vr.get('jb7')]))

# ======================================================================
print('\n[④ quickjs — 진짜 openAiModal → applyAiLangUi → paintAiPack 반복 호출 가드 검증]')
# ======================================================================
PAINT = cut('  function paintAiPack(p){', '  function applyAiLangUi(code){')
APPLYAI = cut('  function applyAiLangUi(code){', "  if($('aiLangSel')){")
OAM = cut('  function openAiModal(){', '  function closeAiModal(){')
AI_H = r'''
var __els = { v265First: { hidden: true }, aiResultBox: { hidden:false }, aiAns: { dataset:{} }, aiLangSel: { value:'ko' } };
var __v160Calls = 0, __nbWrites = 0, __syncCalls = 0;
function $(id){ return __els[id] || null; }
var uiLang = 'ko', aiModal = { hidden: true }, aiThumb = { hidden: true }, wasDialogOnBeforeAi = false, dialogOn = true;
function v160UiLang(){ return uiLang || 'ko'; }
var _v295ExtraUiLang = '';
function v160ApplyExtraUi(){ __v160Calls++; __nbWrites++; _v295ExtraUiLang = v160UiLang(); }
function syncAiProviderUi(){ __syncCalls++; }
var AI_PACKS = { ko:{a:1}, en:{a:2}, ja:{a:3} };
var localStorage = { getItem:function(){ return null; }, setItem:function(){} };
function translateQ(){ return { then:function(){ return this; }, catch:function(){ return this; } }; }
function toast(){} function aiLocked(){ return false; } function aiHasKey(){ return true; }
function stopDialog(){} function stopRecog(){} function v191EnterAssistant(){}
function aiShowMain(){} function aiShowSettings(){} function paintAiMapBtn(){}
function v276ResetOnOpen(){} function v265FirstShow(){} function v271OnAssistantOpen(){}
function v273OnAssistantOpen(){} function v276ApplyLang(){} function v220PaintBanners(){}
function paintAiTrialBanner(){} function rainBannerCheckAndShow(){}
var __timers = [];
var setTimeout = function(fn, ms){ __timers.push({ fn:fn, ms:ms }); return __timers.length; };
'''
AI_T = r'''
var out = {};
/* 앱 부팅 applyUiLang(uiLang) → v160ApplyExtraUi() 1회 실행된 상태 */
v160ApplyExtraUi();
out.bootCalls = __v160Calls; out.bootWrites = __nbWrites; out.lang0 = _v295ExtraUiLang;
__v160Calls = 0; __nbWrites = 0; __syncCalls = 0;
/* 같은 언어로 openAiModal() 3회 반복 */
openAiModal(); openAiModal(); openAiModal();
out.openAiCalls = __v160Calls; out.openAiWrites = __nbWrites; out.openAiSync = __syncCalls;
out.langAfterOpen = _v295ExtraUiLang;
/* 언어 변경: uiLang='en' → applyUiLang 이 v160ApplyExtraUi() 를 직접 부른다 */
uiLang = 'en';
v160ApplyExtraUi();
out.chgCalls = __v160Calls; out.chgWrites = __nbWrites; out.langChg = _v295ExtraUiLang;
__v160Calls = 0; __nbWrites = 0; __syncCalls = 0;
/* 바뀐 언어(en)로 openAiModal() 2회 → 추가 재칠 0회 */
openAiModal(); openAiModal();
out.openEnCalls = __v160Calls; out.openEnWrites = __nbWrites; out.openEnSync = __syncCalls;
/* 설명 언어(aiLangSel) 변경 — 화면 언어는 그대로라 UI 전체 재칠 없이 sync 만 */
applyAiLangUi('ja');
out.aiChgCalls = __v160Calls; out.aiChgSync = __syncCalls; out.aiSelVal = __els.aiLangSel.value;
applyAiLangUi('ko');
out.aiChg2Calls = __v160Calls; out.aiChg2Sync = __syncCalls;
/* 부트 이후 첫 호출이면(가드 비어 있음) 한 번은 칠한다 */
_v295ExtraUiLang = '';
openAiModal();
out.firstAfterResetCalls = __v160Calls;
JSON.stringify(out);
'''
try:
    actx = quickjs.Context()
    esprima.parseScript(PAINT)
    esprima.parseScript(APPLYAI)
    esprima.parseScript(OAM)
    actx.eval(AI_H)
    actx.eval(PAINT)
    actx.eval(APPLYAI)
    actx.eval(OAM)
    ar = json.loads(actx.eval(AI_T))
except Exception as exc:  # noqa: BLE001
    ar = {}
    print('  quickjs(openAiModal) 오류:', str(exc)[:500])
check('quickjs: 부팅 1회 뒤 같은 언어로 openAiModal() 3회 → v160ApplyExtraUi 0회 · noticeBody.innerHTML 쓰기 0회 · syncAiProviderUi 3회',
      ar.get('bootCalls') == 1 and ar.get('lang0') == 'ko'
      and ar.get('openAiCalls') == 0 and ar.get('openAiWrites') == 0 and ar.get('openAiSync') == 3
      and ar.get('langAfterOpen') == 'ko',
      str({k: ar.get(k) for k in ['openAiCalls', 'openAiWrites', 'openAiSync']}))
check('quickjs: 언어 변경(en) → v160ApplyExtraUi 1회 직접 갱신 · 그 뒤 openAiModal() 2회는 추가 0회 · sync 만 2회',
      ar.get('chgCalls') == 1 and ar.get('langChg') == 'en'
      and ar.get('openEnCalls') == 0 and ar.get('openEnWrites') == 0 and ar.get('openEnSync') == 2,
      str({k: ar.get(k) for k in ['chgCalls', 'langChg', 'openEnCalls', 'openEnSync']}))
check('quickjs: aiLangSel 변경(applyAiLangUi ja/ko) — 화면 언어가 그대로라 UI 전체 재칠 0회 · sync 는 호출 · select 값 반영',
      ar.get('aiChgCalls') == 0 and ar.get('aiSelVal') == 'ja' and ar.get('aiChgSync') == 3
      and ar.get('aiChg2Calls') == 0 and ar.get('aiChg2Sync') == 4,
      str({k: ar.get(k) for k in ['aiChgCalls', 'aiSelVal', 'aiChgSync']}))
check('quickjs: 가드가 비어 있으면(부팅 직후 첫 openAiModal) 한 번은 v160ApplyExtraUi 를 실행',
      ar.get('firstAfterResetCalls') == 1, str(ar.get('firstAfterResetCalls')))

# ======================================================================
print('\n[⑤ quickjs — v267NoticeApply 가 연 공지(noticeOpen) 도 marker 갱신 · 열면 현재 언어로 표시]')
# ======================================================================
njs = cut('  /* ---- v267 📢 공지사항 접기', '  function noticeClose(){')
QN_H = r'''
var window = {};
var __raw = '';
for(var i = 0; i < 7; i++){
  __raw += '<div class="ncard"><b class="nttl">✨ June bee v' + (295 - i) + ' CARD' + i + '</b><span class="ntx">내용 ' + i + '</span></div>';
}
var __attrs = {}, __html = '';
var __nb = { get innerHTML(){ return __html; }, set innerHTML(v){ __html = String(v); },
  setAttribute: function(k, v){ __attrs[k] = String(v); }, getAttribute: function(k){ return __attrs[k] === undefined ? null : __attrs[k]; } };
var __nm = { hidden: true };
var __btn = { addEventListener:function(ev, fn){ this.click = fn; } };
function v168El(id){ if(id === 'noticeMoreBtn') return __btn; return id === 'noticeBody' ? __nb : (id === 'noticeModal' ? __nm : null); }
var __T = { noticeMoreOld: '이전 공지 더 보기 ▾', noticeLessOld: '이전 공지 접기 ▴' };
function v168T(k, d){ if(k === 'noticeBody') return __raw; return (__T[k] != null) ? __T[k] : (d == null ? k : d); }
var __curLang = 'ko';
function v160UiLang(){ return __curLang; }
window.V160_T = { noticeBody: { get ko(){ return __raw; }, get en(){ return __raw; } } };
'''
QN_T = r'''
var r = {};
r.ret = v267NoticeApply();
r.mk1 = __nb.getAttribute('data-v295-lang');
r.cards = (__html.match(/<div class="ncard">/g) || []).length;
r.has295 = __html.indexOf('✨ June bee v295 ') >= 0;
__curLang = 'en';
__nm.hidden = true;
r.opened = noticeOpen();
r.mk2 = __nb.getAttribute('data-v295-lang');
r.openVis = __nm.hidden === false;
r.has295open = __html.indexOf('✨ June bee v295 ') >= 0;
JSON.stringify(r);
'''
try:
    nctx = quickjs.Context()
    esprima.parseScript(njs)
    nctx.eval(QN_H)
    nctx.eval(njs)
    nr = json.loads(nctx.eval(QN_T))
except Exception as exc:  # noqa: BLE001
    nr = {}
    print('  quickjs(v267NoticeApply) 오류:', str(exc)[:500])
check('quickjs: v267NoticeApply → 최신 5개 접기 · data-v295-lang=ko · noticeOpen 이 숨긴 #noticeModal 을 열고 en 으로 칠하며 marker=en 으로 갱신',
      nr.get('ret') is True and nr.get('mk1') == 'ko' and nr.get('cards') == 7 and nr.get('has295') is True
      and nr.get('opened') is True and nr.get('openVis') is True and nr.get('mk2') == 'en' and nr.get('has295open') is True,
      str(nr)[:220])

print('\n' + '=' * 74)
if fails:
    print('v295 실패 %d / %d' % (len(fails), checks[0]))
    for f in fails:
        print('  -', f)
    sys.exit(1)
print('ALL PASS — %d checks' % checks[0])
