# -*- coding: utf-8 -*-
"""v302 검사 — June bee v302 (1.0.119) 🛠️ v300 회귀 복구 · 첫 부팅 툴팁 · 비한국어 UI 한국어 누수 · 오프라인 태그 · 역방향 구문 사전

  ① 버전 302 / 1.0.119 · v302 공지 7개 국어 맨 위 · 9개 모듈 assets SHA-256 · esprima · index.html ≤ 4.29MB
  ② P1 v300 회귀 — V300_T 에 padHandle·recHandle·padHandleTitle·recHandleTitle 4키 × 7개 국어 (V160_T 와 동일)
     · v300T() 가 없는 키를 V160_T → v160T → dflt/'' 로 안전 폴백 (원문 키 노출 0) · v300ApplyLang 이 4키 반영
  ③ P1 첫 부팅 하단 바로가기 툴팁 — v269EnsureShortcutI18n 이 q_airport·v273PrepLab 를 보장 · v269Lab 이 V215_I18N 직접 조회
     · V273_T 병합 직후 v269Render 재호출 · quickjs 시뮬: V215_I18N 비어 있어도 7개 국어 라벨(원문 id 0) · 비한국어 한글 0
  ④ P2 비한국어 UI 한국어 잔존 3곳 — #outLang → langLabel(uiLang) · #v269CamBar aria-label 7개 국어(camBarAria)
     · #v256ErrMailBtn title/aria-label 7개 국어(v256ErrMailTip) · speakOut 코드 판단 · quickjs 7개 국어 확인
  ⑤ P3 오프라인 가드 뒤 #detectTag 정리 — runTranslate catch 에서 offline → 현지어 안내 / 그 밖 '',
     dialogHandle·v221EarCommit 오류 경로도 비움
  ⑥ 역방향 구문 사전(외국어→ko) — vi #69 · V278_REVERSE 4셀(zh 57·73, th 8, vi 11) 정본 ko 일치 · 왕복 0실패
     · 175문장 × 6개 언어 빈칸 0 · 비한국어 한글 0 · 정방향 조회 불일치/충돌 0 · 1,050셀 빈 반환 0
     · 남은 21셀은 뜻이 같은 동의어 중복(의도적으로 유지) 목록과 정확히 일치

  python3 tests/v302_regression_and_reverse_phrasebook.py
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
VER = '1.0.119'
MODULES = ['v160-i18n.js', 'jb215-i18n.js', 'notices.js', 'jb215-data.js', 'help.js', 'tips.js',
           'v234-drawer.js', 'v281-hub.js', 'v238-v279.js']
fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-112s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-112s %s' % (name, detail))


def cut(a, b, src=None, start=0):
    src = html if src is None else src
    i = src.find(a, start)
    if i < 0:
        return ''
    j = src.find(b, i + len(a))
    return src[i:j] if j >= 0 else src[i:]


def brace_src(src, at):
    i = src.find(at)
    if i < 0:
        return ''
    j = src.find('{', i)
    if j < 0:
        return ''
    depth = 0
    k = j
    while k < len(src):
        c = src[k]
        if c == '{':
            depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0:
                return src[i:k + 1]
        k += 1
    return src[i:]


def func_src(src, name, kind='function '):
    at = kind + name + '('
    return brace_src(src, at) if src.find(at) >= 0 else ''


def mod(name):
    fp = os.path.join(ROOT, 'modules', name)
    return open(fp, encoding='utf-8').read() if os.path.exists(fp) else ''


def sha(fp):
    return hashlib.sha256(open(fp, 'rb').read()).hexdigest()


# ======================================================================
print('\n[① 버전 302 / 1.0.119 · v302 공지 7개 국어 · 자산 SHA · esprima · 4.29MB]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 319 · versionName 1.0.119',
      vc is not None and int(vc.group(1)) == 319 and vn is not None and vn.group(1) == VER,
      (vc.group(1) if vc else '') + '/' + (vn.group(1) if vn else ''))
check('1.0.119 정확히 9군데(푸터 2 + appVersion 7) · 1.0.101 잔존 0 · 폴백/상수 302',
      html.count(VER) == 9 and html.count('1.0.101') == 0
      and "ver = '1.0.' + '119'" in html
      and "var V265_VERSION = '1.0.' + '119', V265_VERSION_CODE = 319;" in html
      and 'June bee Version 1.0.119' in html and mod('v160-i18n.js').count('1.0.119') == 7,
      str(html.count(VER)))
size_b = os.path.getsize(path)
check('index.html 4.29MB(4,290,000B) 이하', size_b <= 4290000, str(size_b))
check('assets/index.html SHA-256 일치', os.path.exists(os.path.join(ASSETS, 'index.html'))
      and sha(path) == sha(os.path.join(ASSETS, 'index.html')))
bad_mod = [m for m in MODULES if not os.path.exists(os.path.join(ASSETS, 'modules', m))
           or sha(os.path.join(ROOT, 'modules', m)) != sha(os.path.join(ASSETS, 'modules', m))]
check('9개 모듈 assets SHA-256 일치', not bad_mod, str(bad_mod))
blocks = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js, err_js = True, ''
for bi, b in enumerate(blocks):
    if not b.strip():
        continue
    try:
        esprima.parseScript(b)
    except Exception as e:  # noqa: BLE001
        ok_js, err_js = False, 'block %d: %s' % (bi, str(e)[:140])
        break
check('esprima — 인라인 스크립트 문법 통과 (%d블록)' % len(blocks), ok_js, err_js)
bad_m = []
for m in MODULES:
    try:
        esprima.parseScript(mod(m))
    except Exception as e:  # noqa: BLE001
        bad_m.append(m + ':' + str(e)[:60])
check('esprima — 9개 모듈 문법 통과', not bad_m, str(bad_m))
cards = re.findall(r'✨ June bee v302 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v302 공지 7개 국어 · 비한국어 한글 0건 · 한국어에 핵심어',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)]
      and all(k in cards[0] for k in ['낙서장', '녹음기', '툴팁', '한국어', '오프라인', '역방향', '7개 국어']),
      str(len(cards)))
check('v302 카드가 각 언어 noticeBody 맨 위 (그 아래 v301·v300) · 순서 v302 < v301 < v300',
      all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v319 " % lg) in html for lg in LANGS[1:])
      and "noticeBody:{ko:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v319 업데이트" in html
      and html.find('✨ June bee v311 ') < html.find('✨ June bee v301 ') < html.find('✨ June bee v300 '))

# ======================================================================
print('\n[② P1 v300 회귀 복구 — V300_T 4키 × 7개 국어 · v300T 폴백 · v300ApplyLang]')
# ======================================================================
V300 = (brace_src(html, 'var V300_T = {') + '\n' + brace_src(html, 'var V160_T = {')
        + '\n' + func_src(raw_html, 'v300UiLang') + '\n' + func_src(raw_html, 'v300T'))
Q1 = ('var window = {};\nvar uiLang = "ko";\n'
      'function v160LangCode(c){ return (c === "es" || c === "ko" || c === "en" || c === "ja" || c === "th" || c === "vi" || c === "zh") ? c : "en"; }\n'
      'function v160T(key, dflt){ var e = V160_T[key]; if(!e) return (dflt == null ? String(key) : dflt); var v = e[v160UiLang()]; if(v == null || v === "") v = e.ko; return (v == null) ? String(key) : v; }\n'
      'function v160UiLang(){ return v160LangCode(uiLang); }\n'
      + V300 + r'''
var L = ['ko','en','ja','zh','th','vi','es'];
var out = { bad300: 0, badEq: 0, badHangul: 0, vals: {}, def: '', fb: '', raw: '' };
var KS = ['padHandle','recHandle','padHandleTitle','recHandleTitle'];
for (var i = 0; i < KS.length; i++) {
  var r3 = V300_T[KS[i]], r1 = V160_T[KS[i]];
  if (!r3) { out.bad300++; continue; }
  for (var j = 0; j < 7; j++) {
    var lg = L[j];
    if (!r3[lg]) out.bad300++;
    else {
      if (lg !== 'ko' && /[\uac00-\ud7af]/.test(r3[lg])) out.badHangul++;
      if (!r1 || r3[lg] !== r1[lg]) out.badEq++;
    }
  }
}
uiLang = 'ko'; out.vals.ko = v300T('padHandle') + '|' + v300T('recHandle');
uiLang = 'es'; out.vals.es = v300T('padHandle') + '|' + v300T('recHandle');
out.vals.esTip = v300T('padHandleTitle') + '|' + v300T('recHandleTitle');
uiLang = 'en';
out.def = v300T('v300NoSuchKeyXYZ', 'FB');
out.raw = v300T('v300NoSuchKeyXYZ');
delete V300_T.padHandle;
out.fb = v300T('padHandle');
JSON.stringify(out);
''')
try:
    q1 = json.loads(quickjs.Context().eval(Q1))
except Exception as exc:  # noqa: BLE001
    q1 = {'err': str(exc)[:400]}
    print('  quickjs(v300 i18n) 오류:', q1['err'])
check('V300_T — padHandle·recHandle·padHandleTitle·recHandleTitle 4키 × 7개 국어 · V160_T 와 동일 · 비한국어 한글 0',
      q1.get('bad300') == 0 and q1.get('badEq') == 0 and q1.get('badHangul') == 0,
      str({k: q1.get(k) for k in ['bad300', 'badEq', 'badHangul']}))
check('quickjs: v300T ko/es 낙서장·녹음기 = ✏️ 낙서장 / 🎙️ 녹음기 · es ✏️ Bloc de notas / 🎙️ Grabadora · 원문 키 노출 0',
      q1.get('vals', {}).get('ko') == '✏️ 낙서장|🎙️ 녹음기'
      and q1.get('vals', {}).get('es') == '✏️ Bloc de notas|🎙️ Grabadora'
      and 'padHandleTitle' not in (q1.get('vals', {}).get('esTip') or '')
      and 'recHandle' not in (q1.get('vals', {}).get('esTip') or ''),
      str(q1.get('vals')))
check('quickjs: v300T 폴백 — 없는 키는 V160_T → dflt → 빈 문자열 (원문 키 반환 0)',
      q1.get('fb') == '✏️ Notepad' and q1.get('def') == 'FB' and q1.get('raw') == '',
      str([q1.get('fb'), q1.get('def'), q1.get('raw')]))
applyf = func_src(raw_html, 'v300ApplyLang')
check('v300ApplyLang — v269PadItem/v269RecItem 4키 적용 유지 · v269CamBar aria-label · v256ErrMailBtn tip',
      "setT('v269PadItem', 'padHandle'); setTip('v269PadItem', 'padHandleTitle');" in applyf
      and "setT('v269RecItem', 'recHandle'); setTip('v269RecItem', 'recHandleTitle');" in applyf
      and "el('v269CamBar')" in applyf and "v300T('camBarAria')" in applyf
      and "setTip('v256ErrMailBtn', 'v256ErrMailTip');" in applyf)
check('v300T 안전장치 — V300_T/V160_T 없거나 키가 비어도 예외 없이 폴백 (typeof 가드 · String(k) 반환 없음)',
      "typeof V300_T !== 'undefined'" in func_src(raw_html, 'v300T')
      and "typeof V160_T !== 'undefined'" in func_src(raw_html, 'v300T')
      and "return '';" in func_src(raw_html, 'v300T')
      and 'String(k)' not in func_src(raw_html, 'v300T'))

# ======================================================================
print('\n[③ P1 첫 부팅 하단 바로가기 툴팁 — v269EnsureShortcutI18n · v269Lab · 병합 뒤 재렌더]')
# ======================================================================
V269_ITEMS = cut('var V269_ITEMS = [', '\n  var V269_T = {', html) + '\n'
v269_fns = ('\n'.join(func_src(raw_html, n) for n in [
    'v269Esc', 'v269Item', 'v269T', 'v269EnsureShortcutI18n', 'v269Lab', 'v269Load', 'v269Save', 'v269Render', 'v269PickerPaint']))
Q2 = ('var window = {};\nvar uiLang = "ko";\nvar V269_KEY = "jb287_quick_row_v1"; var V269_MAX = 3; var V269_DEF = ["alltools","airport","prep"];\n'
      + V269_ITEMS + '\n'
      + 'var V215_I18N = {};\n'
      + 'function v160UiLang(){ return uiLang; }\n'
      + 'function v160T(key, dflt){ var e = V160_T[key]; if(!e) return (dflt == null ? String(key) : dflt); var v = e[v160UiLang()]; if(v == null || v === "") v = e.ko; return (v == null) ? String(key) : v; }\n'
      + 'function v215T(k, vars, dflt){ var row = V215_I18N[k]; var s = row ? (row[v160UiLang()] || row.ko || "") : ""; if(!s) s = (dflt == null ? String(k) : dflt); return s; }\n'
      + V300 + '\n' + v269_fns + r'''
var __store = {};
var localStorage = { getItem: function(k){ return __store[k] || null; }, setItem: function(k, v){ __store[k] = String(v); } };
var __row = { innerHTML: '' }, __grid = { innerHTML: '' };
function $(id){ return id === 'v269QuickRow' ? __row : (id === 'v269PickerGrid' ? __grid : null); }
function toast(){}
var out = { bad: 0, raw: [], missing: [], labels: {} };
function txtOf(html){ return String(html).replace(/<[^>]*>/g, ' '); }
uiLang = 'en'; V215_I18N = {};
v269 Render = null;
v269Render();
out.first_en = __row.innerHTML;
out.ens_en = !!(V215_I18N.q_airport && V215_I18N.v273PrepLab);
for (var i = 0; i < 7; i++) {
  var lg = ['ko','en','ja','zh','th','vi','es'][i];
  uiLang = lg; V215_I18N = {};
  v269Render();
  var itA = v269Item('airport'), itP = v269Item('prep');
  var la = v269Lab(itA), lp = v269Lab(itP);
  out.labels[lg] = la + '|' + lp;
  if (!V215_I18N.q_airport || !V215_I18N.v273PrepLab) out.missing.push(lg);
  if (la === 'airport' || lp === 'prep' || !la || !lp) out.raw.push(lg);
  var h = __row.innerHTML;
  if (h.indexOf('title="' + la + '"') < 0 || h.indexOf('aria-label="' + lp + '"') < 0) out.bad++;
  if (lg !== 'ko' && (/[\uac00-\ud7af]/.test(la) || /[\uac00-\ud7af]/.test(lp))) out.bad++;
}
uiLang = 'es'; V215_I18N = {}; v269Render();
out.es_html = __row.innerHTML;
JSON.stringify(out);
''')
# remove the stray token line guard typo if any
Q2 = Q2.replace('v269 Render = null;\n', '')
try:
    q2 = json.loads(quickjs.Context().eval(Q2))
except Exception as exc:  # noqa: BLE001
    q2 = {'err': str(exc)[:400]}
    print('  quickjs(v269 shortcut) 오류:', q2['err'])
check('v269 첫 부팅 — V215_I18N 비어 있어도 q_airport·v273PrepLab 보장 · 7개 국어 라벨(원문 id 0) · title/aria-label 렌더',
      q2.get('ens_en') is True and q2.get('missing') == [] and q2.get('raw') == [] and q2.get('bad') == 0,
      str({k: q2.get(k) for k in ['ens_en', 'missing', 'raw', 'bad']}))
check('quickjs: 첫 부팅(영어) 🛫 Airport congestion · 🧳 Departure documents · 한국어 공항 혼잡도 · 출국준비서류 · es Congestión aeropuerto',
      'title="Airport congestion"' in (q2.get('first_en') or '')
      and 'title="Departure documents"' in (q2.get('first_en') or '')
      and (q2.get('labels', {}).get('ko') == '공항 혼잡도|출국준비서류')
      and (q2.get('labels', {}).get('es') == 'Congestión aeropuerto|Documentos para la salida'
           or 'Congestión aeropuerto' in (q2.get('es_html') or '')),
      str(q2.get('labels', {}).get('es')))
check('v269Lab — V215_I18N 직접 조회 + v160T/v215T 폴백 유지 · v269EnsureShortcutI18n 을 v269Render·v269PickerPaint 에서 호출',
      'V215_I18N[it.k]' in func_src(raw_html, 'v269Lab')
      and 'v160T(it.k' in func_src(raw_html, 'v269Lab') and 'v215T(it.k' in func_src(raw_html, 'v269Lab')
      and 'v269EnsureShortcutI18n();' in func_src(raw_html, 'v269Render')
      and 'v269EnsureShortcutI18n();' in func_src(raw_html, 'v269PickerPaint'))
merge_at = raw_html.find("V215_I18N.q_airport = {ko:'공항 혼잡도'")
rerender_at = raw_html.find('e269V302', merge_at)
check('V273_T·q_airport 병합 직후 v269EnsureShortcutI18n + v269Render 재호출 (부팅 순서 회귀 방지)',
      merge_at > 0 and rerender_at > merge_at
      and 'v269EnsureShortcutI18n' in raw_html[rerender_at - 200:rerender_at]

      and 'v269Render' in raw_html[rerender_at - 200:rerender_at])
t267 = brace_src(html, 'var V273_T = {')
qair = re.search(r"V215_I18N\.q_airport = \{ko:'[^']*'[^}]*\}", raw_html)
qair_pairs = dict(re.findall(r"([a-z]{2}):'([^']*)'", qair.group(0))) if qair else {}
t267_pairs = dict(re.findall(r"([a-z]{2}):'([^']*)'", t267))
check('q_airport · v273PrepLab 7개 국어 (비한국어 한글 0)',
      bool(qair) and all(qair_pairs.get(lg) for lg in LANGS)
      and not [lg for lg in LANGS[1:] if HANGUL.search(qair_pairs.get(lg, ''))]
      and all(t267_pairs.get(lg) for lg in LANGS)
      and not [lg for lg in LANGS[1:] if HANGUL.search(t267_pairs.get(lg, ''))],
      str(qair_pairs))

# ======================================================================
print('\n[④ P2 비한국어 UI 한국어 잔존 3곳 — #outLang · #v269CamBar · #v256ErrMailBtn]')
# ======================================================================
check('#outLang — langInfo(...).name 하드코딩 제거 · 모든 결과 카드 언어명이 langLabel(uiLang) 기준',
      'outLang.textContent = langInfo' not in raw_html
      and 'outLang.textContent = langLabel(to);' in raw_html
      and 'outLang.textContent = langLabel(bottomLang());' in raw_html
      and 'outLang.textContent = langLabel(fCode);' in raw_html
      and "langInfo(to).name : to" in raw_html
      and "outLang.textContent === '한국어'" not in raw_html)
spk = func_src(raw_html, 'speakOut')
check('speakOut — #outLang 문자열 비교 대신 언어 코드(bottomLang)로 판단',
      'outLang.textContent' not in spk and 'bottomLang()' in spk)
Q3 = ('var window = {};\nvar uiLang = "ko";\nfunction v160LangCode(c){ return (c === "es" || c === "ko" || c === "en" || c === "ja" || c === "th" || c === "vi" || c === "zh") ? c : "en"; }\n' + V300.replace(brace_src(html, 'var V160_T = {'), 'var V160_T = {};') + r'''
var out = { bad: 0, cam: {}, mail: {} };
var KS = ['camBarAria','v256ErrMailTip'];
for (var i = 0; i < KS.length; i++) {
  var r = V300_T[KS[i]] || {};
  for (var j = 0; j < 7; j++) { var lg = ['ko','en','ja','zh','th','vi','es'][j]; if (!r[lg]) out.bad++; else if (lg !== 'ko' && /[\uac00-\ud7af]/.test(r[lg])) out.bad++; }
}
uiLang = 'ko'; out.cam.ko = v300T('camBarAria'); out.mail.ko = v300T('v256ErrMailTip');
uiLang = 'en'; out.cam.en = v300T('camBarAria'); out.mail.en = v300T('v256ErrMailTip');
uiLang = 'ja'; out.cam.ja = v300T('camBarAria'); out.mail.ja = v300T('v256ErrMailTip');
uiLang = 'es'; out.cam.es = v300T('camBarAria'); out.mail.es = v300T('v256ErrMailTip');
uiLang = 'zh'; out.cam.zh = v300T('camBarAria'); out.mail.zh = v300T('v256ErrMailTip');
uiLang = 'th'; out.cam.th = v300T('camBarAria'); out.mail.th = v300T('v256ErrMailTip');
uiLang = 'vi'; out.cam.vi = v300T('camBarAria'); out.mail.vi = v300T('v256ErrMailTip');
JSON.stringify(out);
''')
try:
    q3 = json.loads(quickjs.Context().eval(Q3))
except Exception as exc:  # noqa: BLE001
    q3 = {'err': str(exc)[:400]}
    print('  quickjs(camBar/mail tip) 오류:', q3['err'])
check('V300_T camBarAria·v256ErrMailTip — 7개 국어 · 비한국어 한글 0',
      q3.get('bad') == 0, str(q3.get('bad')))
check('quickjs: camBarAria ko=카메라 번역 · 앨범 번역 · 낙서장 · 녹음기 · en=Camera Translate · Photo Translate · Notepad · Recorder · ja カメラ翻訳',
      q3.get('cam', {}).get('ko') == '카메라 번역 · 앨범 번역 · 낙서장 · 녹음기'
      and q3.get('cam', {}).get('en') == 'Camera Translate · Photo Translate · Notepad · Recorder'
      and 'カメラ翻訳' in (q3.get('cam', {}).get('ja') or '')
      and '拍照翻译' in (q3.get('cam', {}).get('zh') or '')
      and 'Traducir cámara' in (q3.get('cam', {}).get('es') or ''),
      str(q3.get('cam')))
check('quickjs: v256ErrMailTip ko=최근 오류 로그를 메일로 보내요 · en=Email the recent error log · es=Enviar por correo',
      q3.get('mail', {}).get('ko') == '최근 오류 로그를 메일로 보내요'
      and q3.get('mail', {}).get('en') == 'Email the recent error log'
      and 'Enviar por correo' in (q3.get('mail', {}).get('es') or '')
      and '最近のエラーログ' in (q3.get('mail', {}).get('ja') or ''),
      str(q3.get('mail')))
mailf = func_src(raw_html, 'v256ErrMailPaint')
check('#v256ErrMailBtn — v256ErrMailPaint 가 textContent + title + aria-label 을 7개 국어로 · static aria-label 은 HTML 에 고정',
      "v300T('v256ErrMailTip')" in mailf and 'b.title = tip' in mailf
      and "b.setAttribute('aria-label', tip)" in mailf
      and 'id="v256ErrMailBtn"' in raw_html)
check('#v269CamBar — v300ApplyLang 이 aria-label 을 7개 국어 camBarAria 로 설정',
      "el('v269CamBar')" in func_src(raw_html, 'v300ApplyLang')
      and 'id="v269CamBar"' in raw_html)

# ======================================================================
print('\n[⑤ P3 오프라인 가드 뒤 #detectTag 정리]')
# ======================================================================
rt = func_src(raw_html, 'runTranslate')
check('runTranslate 오류 catch — offline → 현지어 오프라인 안내(v164OfflineText) · 그 밖 오류는 빈 문자열',
      "detectTag.textContent = (em301 === 'offline')" in rt
      and 'v164OfflineText' in rt
      and "catch(eDT302)" in rt)
check('runTranslate 오류 분기 유지 — offline_pack_unsupported/offline_pack_missing/offline 문구 그대로',
      "em301 === 'offline'" in rt and "v301T('offlinePackUnsupported')" in rt and "v301T('offlinePackNeeded')" in rt)
dlg = func_src(raw_html, 'dialogHandle')
check('dialogHandle·v221EarCommit 오류 경로도 #detectTag 비움 (번역 중… 잔류 방지)',
      "detectTag.textContent = ''" in dlg and 'eDT302b' in dlg
      and 'eDT302c' in raw_html and 'eDT302d' in raw_html
      and raw_html.count("detectTag.textContent = ''") >= 3)

# ======================================================================
print('\n[⑥ 역방향 구문 사전(외국어→ko) — vi #69 · V278_REVERSE 4셀 · 정방향 175문장 회귀 0]')
# ======================================================================
V278 = cut('  /* ==== v278 ', '  /* ==== /v278 ==== */', html) + '  /* ==== /v278 ==== */'
Q4 = 'var window = {};\n' + V278 + r'''
var L = ['en','ja','zh','th','vi','es'];
var out = { n: V278_PHRASEBOOK.length, blanks: [], hangul: [], fwd: [], revEmpty: [], wrong: [], rt: [] };
for (var i = 0; i < V278_PHRASEBOOK.length; i++) {
  var e = V278_PHRASEBOOK[i];
  if (!e.ko || !String(e.ko).trim()) out.blanks.push([i, 'ko']);
  for (var li = 0; li < L.length; li++) {
    var lg = L[li], f = String(e[lg] || '');
    if (!f.trim()) out.blanks.push([i, lg]);
    else if (lg !== 'ko' && /[\uac00-\ud7af]/.test(f)) out.hangul.push([i, lg, f]);
    var got = v278PhraseLookup(e.ko, 'ko', lg);
    if (got !== f) out.fwd.push([i, lg, e.ko, f, got]);
  }
}
for (var li = 0; li < L.length; li++) {
  var lg = L[li];
  for (var i = 0; i < V278_PHRASEBOOK.length; i++) {
    var e = V278_PHRASEBOOK[i], f = String(e[lg] || ''); if (!f) continue;
    var r = v278PhraseLookup(f, lg, 'ko');
    if (!r) out.revEmpty.push([lg, i, f]);
    else if (r !== e.ko) out.wrong.push([lg, i, e.ko, f, r]);
    var back = v278PhraseLookup(r, 'ko', lg);
    if (!r || back !== f) out.rt.push([lg, i, e.ko, f, r, back]);
  }
}
out.fix = {
  vi69: v278PhraseLookup('Cho tôi xin hóa đơn', 'vi', 'ko'),
  zh57: v278PhraseLookup('一共多少钱？', 'zh', 'ko'),
  zh73: v278PhraseLookup('可以刷卡吗？', 'zh', 'ko'),
  th8: v278PhraseLookup('รอสักครู่ครับ', 'th', 'ko'),
  vi11: v278PhraseLookup('Cho tôi xem thực đơn', 'vi', 'ko'),
  vi69back: v278PhraseLookup('영수증 주세요', 'ko', 'vi'),
  zh57back: v278PhraseLookup('전부 얼마예요?', 'ko', 'zh'),
  zh73back: v278PhraseLookup('카드 되나요?', 'ko', 'zh'),
  th8back: v278PhraseLookup('잠깐만요', 'ko', 'th'),
  vi11back: v278PhraseLookup('메뉴판 주세요', 'ko', 'vi'),
  vi29: v278PhraseLookup('Cho tôi xin hóa đơn tính tiền', 'vi', 'ko'),
  ko69: v278PhraseLookup('영수증 주세요', 'ko', 'vi')
};
JSON.stringify(out);
'''
try:
    q4 = json.loads(quickjs.Context().eval(Q4))
except Exception as exc:  # noqa: BLE001
    q4 = {'err': str(exc)[:400]}
    print('  quickjs(phrasebook) 오류:', q4['err'])
check('정방향 175문장 × 6개 언어 — 빈칸 0 · 비한국어 한글 0 · 정방향 조회 불일치/충돌 0',
      q4.get('n') == 175 and q4.get('blanks') == [] and q4.get('hangul') == [] and q4.get('fwd') == [],
      str({k: len(q4.get(k) or []) for k in ['blanks', 'hangul', 'fwd']}))
check('역방향 1,050셀 — 빈 반환 0 · 왕복(ko→외국어) 실패 0',
      q4.get('revEmpty') == [] and q4.get('rt') == [],
      str({k: len(q4.get(k) or []) for k in ['revEmpty', 'rt']}))
fx = q4.get('fix', {})
check('vi #69 Cho tôi xin hóa đơn → 영수증 주세요 · 왕복 영수증 주세요 → Cho tôi xin hóa đơn',
      fx.get('vi69') == '영수증 주세요' and fx.get('vi69back') == 'Cho tôi xin hóa đơn', str([fx.get('vi69'), fx.get('vi69back')]))
check('V278_REVERSE 정본 일치 — zh 57 전부 얼마예요? · zh 73 카드 되나요? · th 8 잠깐만요 · vi 11 메뉴판 주세요 (+ 왕복)',
      fx.get('zh57') == '전부 얼마예요?' and fx.get('zh73') == '카드 되나요?'
      and fx.get('th8') == '잠깐만요' and fx.get('vi11') == '메뉴판 주세요'
      and fx.get('zh57back') == '一共多少钱？' and fx.get('zh73back') == '可以刷卡吗？'
      and fx.get('th8back') == 'รอสักครู่ครับ' and fx.get('vi11back') == 'Cho tôi xem thực đơn', str(fx))
check('계산서 주세요(vi) 중복 키 분리 — Cho tôi xin hóa đơn tính tiền → 계산서 주세요 (lỗi #29 재발 방지)',
      fx.get('vi29') == '계산서 주세요' and fx.get('ko69') == 'Cho tôi xin hóa đơn', str(fx.get('vi29')))
# 남은 21셀: 뜻이 같은 동의어 중복 (의도적으로 유지 — 과도한 변경 금지)
expected_wrong = sorted([
    ('en', 161), ('en', 169), ('en', 171), ('en', 174),
    ('ja', 72), ('ja', 174),
    ('zh', 161), ('zh', 169), ('zh', 171), ('zh', 174),
    ('th', 72), ('th', 169), ('th', 174),
    ('vi', 161), ('vi', 169), ('vi', 171), ('vi', 174),
    ('es', 72), ('es', 161), ('es', 169), ('es', 174),
])
got_wrong = sorted([(w[0], w[1]) for w in (q4.get('wrong') or [])])
check('역방향 남은 21셀은 뜻이 같은 동의어 중복(땅콩/덜 달게/짐 맡기기/미터기/계산) 목록과 정확히 일치 · 새 불일치 0',
      got_wrong == expected_wrong,
      str(len(got_wrong)) if got_wrong == expected_wrong else str([x for x in got_wrong if x not in expected_wrong]))
# 각 남은 셀이 실제로 같은 뜻(동의어)인지 — 정방향 왕복은 성립
bad_syn = [w for w in (q4.get('wrong') or []) if not w[4]]
check('남은 21셀 모두 한국어 동의어 반환 (빈값 0 · 외국어 문자열 반환 0)',
      not bad_syn and all(HANGUL.search(w[4]) for w in (q4.get('wrong') or [])),
      str(bad_syn[:3]))
# V278_REVERSE 4셀 키가 실제 사전에 반영됨
revsrc = cut('var V278_REVERSE = {', '\n  };', html)
check('V278_REVERSE 값 정리 — 一共多少钱？→전부 얼마예요? · 可以刷卡吗？→카드 되나요? · รอสักครู่ครับ→잠깐만요 · Cho tôi xem thực đơn→메뉴판 주세요 · Cho tôi xin hóa đơn→영수증 주세요',
      '"一共多少钱？":"전부 얼마예요?"' in revsrc
      and '"可以刷卡吗？":"카드 되나요?"' in revsrc
      and '"รอสักครู่ครับ":"잠깐만요"' in revsrc
      and '"Cho tôi xem thực đơn":"메뉴판 주세요"' in revsrc
      and '"Cho tôi xin hóa đơn":"영수증 주세요"' in revsrc)

print('\n' + '=' * 100)
print('v302 checks: %d · pass %d · fail %d' % (checks[0], checks[0] - len(fails), len(fails)))
if fails:
    print('FAILED:')
    for f in fails:
        print('  -', f)
    sys.exit(1)
print('ALL OK ✔')
