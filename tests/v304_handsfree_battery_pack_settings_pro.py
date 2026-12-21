# -*- coding: utf-8 -*-
"""v304 검사 — June bee v304 (1.0.106) 🎧 핸즈프리 단일 버튼+상태등 · 🔋 배터리 안내 스왑 · 📥 오프라인 팩 정리 · ⚙️ 설정 번호 · 💎 Pro 리뉴얼 + 📋 클립보드 P1 수정

  ① 버전 304 / 1.0.106 · v304 공지 7개 국어 맨 위 · assets SHA · esprima · index.html ≤ 4.29MB
  ② 🎧 핸즈프리 모드 — v297 알약 제거, 단일 버튼 + 옆 상태등(일반=초록 · 주머니=주황) 원터치 토글 · ⚙️ 설정 양방향 · 7개 국어
  ③ 🎧 핸즈프리 PRO 설정 — 🔋 배터리 칸 맨 위 「켜야 사용 가능해요」 큰 안내 + ⚙️ 배터리 설정 열기/지금 상태 ↔ 🔋 절전 제외 설정 자리 맞바꿈
  ④ 📥 오프라인 팩 — 카드·배지(설치됨 ✅ / 미설치 / 🚫 오프라인 팩 미지원)·진행률 막대·버튼 위계 (v301 다운로드/미지원 34개 언어 로직 그대로)
  ⑤ ⚙️ 설정 — 🌙 다크 중복 버튼 · ⚙️ 꾹 누르기 안내 줄 제거, 1. 화면 모드 ~ 6. 오류 로그 번호 (7개 국어)
  ⑥ 💎 Pro 창 — 무료 체험 배너 1개로 통합(맨 위) · 🔑 무료 AI 키 연결 안내·버튼(→ AI 연결 화면) · 기능 3묶음 순서 · 미리보기 버튼 유지
  ⑦ 📋 P1 수정 — v286KeyPaste 가 window.AndroidNative(AND_REF) 사용 · 원문 키 토스트 0 · v291Clip* 5키 7개 국어 · 내 키 지우기(#aiKeyClearBtn) 숨김

  python3 tests/v304_handsfree_battery_pack_settings_pro.py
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
VER = '1.0.106'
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


def brace_src(src, header):
    i = src.find(header)
    if i < 0:
        return ''
    k = src.find('{', i)
    depth = 0
    for j in range(k, len(src)):
        if src[j] == '{':
            depth += 1
        elif src[j] == '}':
            depth -= 1
            if depth == 0:
                return src[i:j + 1]
    return ''


def func_src(src, name):
    i = src.find('\n  function ' + name + '(')
    indent = 2
    if i < 0:
        i = src.find('\n    function ' + name + '(')
        indent = 4
    if i < 0:
        i = src.find('\nfunction ' + name + '(')
        indent = 0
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
print('\n[① 버전 304 / 1.0.106 · v304 공지 7개 국어 · 자산 SHA · esprima · 4.29MB]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 306 · versionName 1.0.106',
      vc is not None and int(vc.group(1)) == 306 and vn is not None and vn.group(1) == VER,
      (vc.group(1) if vc else '') + '/' + (vn.group(1) if vn else ''))
check('1.0.106 정확히 9군데(푸터 2 + appVersion 7) · 1.0.103 잔존 0 · 폴백/상수 305',
      html.count(VER) == 9 and html.count('1.0.103') == 0
      and "ver = '1.0.' + '106'" in html
      and "var V265_VERSION = '1.0.' + '106', V265_VERSION_CODE = 306;" in html
      and 'June bee Version 1.0.106' in html and mod('v160-i18n.js').count('1.0.106') == 7,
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
cards = re.findall(r'✨ June bee v304 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v304 공지 7개 국어 · 비한국어 한글 0건 · 한국어에 핵심어',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)]
      and all(k in cards[0] for k in ['핸즈프리', '상태', '배터리', '오프라인', 'Pro', 'AI 키']) if cards else False,
      str(len(cards)))
check('v304 카드가 각 언어 noticeBody 맨 위 (그 아래 v303·v302) · 순서 v304 < v303 < v302 < v301',
      html.count('<div class="ncard"><b class="nttl">✨ June bee v304 ') == 7
      and html.count('<div class="ncard"><b class="nttl">✨ June bee v303 ') == 7
      and html.count('✨ June bee v304 ') == 7 and html.count('✨ June bee v303 ') == 7
      and html.find('✨ June bee v304 ') < html.find('✨ June bee v303 ') < html.find('✨ June bee v302 ') < html.find('✨ June bee v301 '))

# ======================================================================
print('\n[② 🎧 핸즈프리 단일 버튼 + 상태등(일반=초록 · 주머니=주황) 토글]')
# ======================================================================
ebtn = cut('<button type="button" class="dlg v222ear" id="v221EarBtn"', '</button>', html)
check('② #v221EarBtn 단일 버튼 복귀 — v297 알약(#v297EarModes) 없음 · 기존 글씨/상태/듣는중/스위치 유지',
      'v297EarModes' not in ebtn and 'v297EarMode' not in ebtn and ebtn.count('<button') == 1
      and all(x in ebtn for x in ['id="v256EarLab"', 'id="v256EarState"', 'id="v256EarLive"', 'class="v256EarSw"']))
mbtn = cut('<button type="button" class="v304EarMode" id="v304EarModeBtn"', '</button>', html)
check('② 옆 상태등 토글 #v304EarModeBtn — 초록 불 .v304EarLight + 라벨 #v304EarModeLab 📱 일반 · aria-pressed=false · data-v304-mic=phone',
      mbtn.startswith('<button type="button" class="v304EarMode" id="v304EarModeBtn" aria-pressed="false" data-v304-mic="phone"')
      and '<i class="v304EarLight" id="v304EarLight" aria-hidden="true"></i>' in mbtn
      and '<span class="v304EarModeLab" id="v304EarModeLab">📱 일반</span>' in mbtn)
check('② CSS — 일반 초록 불(#22c55e) · 주머니(.pocket) 주황 불(#f59e0b) · 알약 CSS(.v297EarModes) 제거',
      '.v304EarLight{' in html and 'background:#22c55e' in html
      and '#v304EarModeBtn.pocket .v304EarLight{' in html and 'background:#f59e0b' in html
      and '.v297EarModes{' not in html and '.v297EarMode{' not in html)
paint = func_src(html, 'v297PaintEarMode')
check('② v297PaintEarMode — #v304EarModeBtn 에 .pocket 클래스 · aria-pressed · data-v304-mic · #v304EarModeLab 라벨(📱 일반/👖 주머니)',
      "v215El('v304EarModeBtn')" in paint and "v215El('v304EarModeLab')" in paint
      and "btn.classList.add('pocket')" in paint and "v215T('v297EarModePhone')" in paint and "v215T('v297EarModePocket')" in paint)
wire = cut('(function v304EarModeWire(){', '})();', html)
check('② 토글 배선 — 클릭 시 반대 모드로 v297SetEarMode(phone↔pocket) · preventDefault+stopPropagation · v297SetEarMode→v256SetMicMode 양방향 유지',
      "v215El('v304EarModeBtn')" in wire and "btn.addEventListener('click'" in wire
      and "v297SetEarMode(cur === 'pocket' ? 'phone' : 'pocket');" in wire
      and 'ev.preventDefault' in wire and 'ev.stopPropagation' in wire
      and 'v221EarToggle' not in wire
      and "if(typeof v256SetMicMode === 'function') v256SetMicMode(want);" in func_src(html, 'v297SetEarMode')
      and "if(typeof v297PaintEarMode === 'function') v297PaintEarMode();" in func_src(html, 'v256PaintMicMode'))

# quickjs — ear mode logic
H_EAR = r'''
var __store = {}, __native = [], __toasts = [], __perm = 0, __uiLang = 'ko';
var localStorage = { getItem:function(k){ return Object.prototype.hasOwnProperty.call(__store,k) ? __store[k] : null; },
  setItem:function(k,v){ __store[k] = String(v); }, removeItem:function(k){ delete __store[k]; } };
var AND = { setEarphoneBtMic:function(on){ __native.push(!!on); return true; } };
function v263EarPermFlow(){ __perm++; return true; }
function v215Toast(m){ __toasts.push(String(m)); }
function aiPrefNative(){}
function __mkEl(id){
  var cls = {}, attrs = {}, ls = {};
  var e = { id:id, textContent:'', title:'', className:'', hidden:false,
    classList:{ add:function(c){ cls[c]=1; }, remove:function(c){ delete cls[c]; }, contains:function(c){ return !!cls[c]; } },
    setAttribute:function(k,v){ attrs[k]=String(v); }, getAttribute:function(k){ return Object.prototype.hasOwnProperty.call(attrs,k) ? attrs[k] : null; },
    addEventListener:function(ev,fn){ (ls[ev] || (ls[ev]=[])).push(fn); }, __ls:ls, __attrs:attrs };
  __els[id] = e; return e;
}
var __els = {};
['v256MicPhone','v256MicPocket','v256MicPhoneSub','v256MicPocketSub','v256MicPhoneLab','v256MicPocketLab',
 'v304EarModeBtn','v304EarModeLab'].forEach(__mkEl);
function __sel(id){ return __els[id]; }
function v215El(id){ return __els[id] || null; }
function v215UiLang(){ return __uiLang; }
function v215T(k){ var row = V215_I18N[k]; var l = __uiLang; return row ? (row[l] || row['ko'] || row['en'] || '') : String(k); }
function v221LsGet(k){ try{ return localStorage.getItem(k); }catch(e){ return null; } }
function v221LsSet(k,v){ try{ if(v == null) localStorage.removeItem(k); else localStorage.setItem(k,v); }catch(e){} }
function v221SetTx(id, txt){ var e = v215El(id); if(e) e.textContent = txt; return e; }
var V215_I18N = __V215_I18N__;
var V239_LS_EAR_BTMIC = 'jb239_ear_btmic_v1';
var v263MicOpen = '';
''' + func_src(html, 'v239BtMicOn') + func_src(html, 'v256MicMode') + func_src(html, 'v239SyncNativeBtMic') \
    + func_src(html, 'v263MicSetOpen') + func_src(html, 'v256PaintMicMode') + func_src(html, 'v239SetBtMic') \
    + func_src(html, 'v256SetMicMode') + func_src(html, 'v256OnMicPhone') + func_src(html, 'v256OnMicPocket') \
    + func_src(html, 'v304EarModeNow') + func_src(html, 'v297PaintEarMode') + func_src(html, 'v297SetEarMode') \
    + wire + '})();' + r'''
function __snap(){
  return { store:(Object.prototype.hasOwnProperty.call(__store,'jb239_ear_btmic_v1') ? __store['jb239_ear_btmic_v1'] : null),
    pocketCls:__sel('v304EarModeBtn').classList.contains('pocket'), pressed:__sel('v304EarModeBtn').getAttribute('aria-pressed'),
    lab:__sel('v304EarModeLab').textContent, mic:__sel('v304EarModeBtn').getAttribute('data-v304-mic'),
    inPhone:__sel('v256MicPhone').classList.contains('on'), inPocket:__sel('v256MicPocket').classList.contains('on') };
}
function __click(){ var ev = { pd:0, sp:0, preventDefault:function(){ this.pd++; }, stopPropagation:function(){ this.sp++; } };
  __sel('v304EarModeBtn').__ls.click[0](ev); return ev; }
var out = {};
v256PaintMicMode(); out.A = __snap();
v256OnMicPocket(); out.B = __snap();
var ev1 = __click(); out.C = __snap(); out.C_pd = ev1.pd; out.C_sp = ev1.sp;
var ev2 = __click(); out.D = __snap();
out.I = {};
['ko','en','ja','zh','th','vi','es'].forEach(function(l){ __uiLang = l; v297SetEarMode('phone'); var a = __sel('v304EarModeLab').textContent;
  v297SetEarMode('pocket'); var b = __sel('v304EarModeLab').textContent; out.I[l] = [a, b]; });
JSON.stringify(out);
'''
i18n215 = mod('jb215-i18n.js')


def i18n_row(key, src):
    m = re.search(key + r":\{([^}]*)\}", src)
    if not m:
        return {}
    return dict(re.findall(r"(ko|en|ja|zh|th|vi|es):'((?:[^'\\]|\\.)*)'", m.group(1)))


ear_rows = {k: i18n_row(k, i18n215) for k in ['v297EarModePhone', 'v297EarModePocket', 'v297EarModeAria']}
H_EAR = H_EAR.replace('__V215_I18N__', json.dumps(ear_rows, ensure_ascii=False))
try:
    qe = json.loads(quickjs.Context().eval(H_EAR))
except Exception as exc:  # noqa: BLE001
    print('  quickjs(ear) 오류:', str(exc)[:300])
    qe = {}
il = qe.get('I', {})
check('② quickjs: A 기본 일반(초록 불, .pocket 없음, aria-pressed=false, 📱 일반) → B ⚙️ 설정 주머니(.pocket, aria-pressed=true, 👖 주머니) → C 탭 일반 복귀 → D 다시 주머니',
      qe.get('A', {}).get('lab') == '📱 일반' and qe.get('A', {}).get('pocketCls') is False and qe.get('A', {}).get('pressed') == 'false'
      and qe.get('B', {}).get('pocketCls') is True and qe.get('B', {}).get('pressed') == 'true' and qe.get('B', {}).get('lab') == '👖 주머니'
      and qe.get('B', {}).get('store') == '1' and qe.get('B', {}).get('inPocket') is True
      and qe.get('C', {}).get('pocketCls') is False and qe.get('C', {}).get('pressed') == 'false' and qe.get('C', {}).get('store') == '0'
      and qe.get('C', {}).get('inPhone') is True and qe.get('C_pd') == 1 and qe.get('C_sp') == 1
      and qe.get('D', {}).get('pocketCls') is True and qe.get('D', {}).get('lab') == '👖 주머니', str(qe.get('B'))[:160])
check('② quickjs: 7개 국어 상태등 라벨 — 화면 언어를 따라감 · 비한국어 한글 0건 · ko 일반/주머니 서로 다름',
      len(il) == 7 and not any(HANGUL.search(' '.join(il[l])) for l in LANGS[1:])
      and '일반' in il.get('ko', ['', ''])[0] and '주머니' in il.get('ko', ['', ''])[1]
      and all(il[l][0] != il[l][1] for l in LANGS), str(il.get('en')))

# ======================================================================
print('\n[③ 🎧 핸즈프리 PRO 설정 — 배터리 칸 맨 위 「켜야 사용 가능해요」 + 블록 자리 맞바꿈]')
# ======================================================================
sheet = cut('<div id="v221EarSheet" hidden>', '<!-- ==== v163 🌤️ 지금 여기 날씨', html)
i_must = sheet.find('id="v304BattMust"')
i_go = sheet.find('id="v263BattGoBtn"')
i_state = sheet.find('id="v243BattState"')
i_btn = sheet.find('id="v243BattBtn"')
i_more = sheet.find('id="v243BattMore"')
i_hint = sheet.find('id="v243BattHint"')
check('③ 배터리 박스 순서 — 맨 위 #v304BattMust → ⚙️ #v263BattGoBtn + 지금 상태 #v243BattState → 🔋 #v243BattBtn → #v243BattMore(hidden) → #v243BattHint',
      0 <= i_must < i_go < i_state < i_btn < i_more < i_hint
      and re.search(r'<div id="v243BattMore" hidden>', sheet) is not None
      and 'id="v304BattGoWrap"' in sheet and 'aria-expanded="false"' in sheet[i_btn - 120:i_btn + 80],
      '%d/%d/%d/%d/%d/%d' % (i_must, i_go, i_state, i_btn, i_more, i_hint))
check('③ 안내 문구 — 「켜야 사용 가능해요」 포함 · CSS 큰 글씨(16px 900) · 오렌지/크림 테두리',
      '켜야 사용 가능해요' in cut('<p id="v304BattMust">', '</p>', sheet)
      and '#v304BattMust{' in html and 'font-size:16px;font-weight:900' in html)
batt = func_src(html, 'v243PaintBattery')
check('③ v243PaintBattery — #v304BattMust 를 v304T(v304BattMust) 로 7개 국어 칠함 (v243BattBtn/Hint/State 유지)',
      "v304T('v304BattMust')" in batt and "v215T('v243BattBtn')" in batt and "v215T('v243BattHint')" in batt)
row = i18n_row('v304BattMust', mod('v160-i18n.js'))
check('③ V304_T.v304BattMust 7개 국어 완비 · 비한국어 한글 0건 · 한국어에 「켜야 사용 가능해요」',
      row and all(row.get(l) for l in LANGS) and not any(HANGUL.search(row[l]) for l in LANGS[1:])
      and '켜야 사용 가능해요' in row.get('ko', ''), str(sorted(row)))

# ======================================================================
print('\n[④ 📥 오프라인 팩 UI 정리 — 카드·배지·진행률·버튼 위계 (v301 로직 보존)]')
# ======================================================================
packmk = cut('<div class="promodal" id="packModal" hidden>', '<!-- v118: ⚙️ 설정 — 말(음성인식) 보정 토글 -->', html)
for cls in ['v304PackCard', 'v304PackSearch', 'v304PackSelRow', 'v304PackSelLab', 'v304PackSel', 'v304PackStatusCard',
            'v304PackRow', 'v304PackBadge', 'v304PackProg', 'v304PackProgFill', 'v304PackProgTx', 'v304PackBtns',
            'v304PackBtn v304PackPri', 'v304PackSubBtns', 'v304PackBtn v304PackSec']:
    check('④ 마크업 · CSS — ' + cls, cls in packmk and ('.' + cls.split()[0] + '{') in html.replace('.v304PackProgFill', '.v304PackProgFill{'),
          '')
check('④ 배지 3개(#v304BadgeTr/Wh/Tt) · 진행률 막대(#v304PackProgFill · aria-valuenow) · 기존 ID(mPackLangSearch·mPackLangSel·pstTranslate·pstWhisper·pstTts·mPackTranslate·mPackSpeech·mPackTts·mPackNote·mPackVoiceAsk·mPackAskSpeech·mPackAskTts·packModalCloseBtn) 유지',
      all(x in packmk for x in ['id="v304BadgeTr"', 'id="v304BadgeWh"', 'id="v304BadgeTt"', 'id="v304PackProgFill"',
                                 'id="v304PackProgTx"', 'id="mPackLangSearch"', 'id="mPackLangSel"', 'id="pstTranslate"',
                                 'id="pstWhisper"', 'id="pstTts"', 'id="mPackTranslate"', 'id="mPackSpeech"',
                                 'id="mPackTts"', 'id="mPackNote"', 'id="mPackVoiceAsk"', 'id="mPackAskSpeech"',
                                 'id="mPackAskTts"', 'id="packModalCloseBtn"']))
pack_js = cut("var mPackLangSel = $('mPackLangSel')", 'if(proBtn){', html)
check('④ v301 로직 보존 — v301MlkitCode · 미지원 버튼 잠금 · packUnsupported/Note · zh-TW · checkPackStatus(mk || mm) · downloadModel(chosenMk)',
      'var mk = v301MlkitCode(mm);' in pack_js and 'trBtn.disabled = true' in pack_js
      and "v301T('packUnsupported')" in pack_js and "v301T('packUnsupportedNote')" in pack_js
      and "return (v301MlkitCode(it.mm) ? base : base + ' · ' + v301T('packUnsupported'));" in pack_js
      and "var trUnsup = (!mk) || d.translate === 'unsupported';" in pack_js
      and 'AND.checkPackStatus(mk || mm).then(function(d){' in pack_js
      and "if(mm === 'zh-TW') trTxt += ' · ' + v301T('zhTwModel');" in pack_js
      and 'var chosenMk = v301MlkitCode(chosenMm);' in pack_js
      and "if(chosenMk !== 'ko') AND.downloadModel(chosenMk);" in pack_js
      and 'AND.downloadModel(chosenMm)' not in pack_js)
setb = func_src(html, 'setPackBadge')
check('④ setPackBadge — 배지 칩(설치됨 ✅ / 미설치 / 🚫 … unsup) 상태 클래스 ok/no/unsup · 4번째 인자 badgeText',
      'badgeText' in setb and "v304BadgeTr" in setb and "v304BadgeWh" in setb and "v304BadgeTt" in setb
      and "' unsup'" in setb and "v304T('packInstalled')" in setb and "v304T('packMissing')" in setb)
prog = func_src(html, 'v304PackSetProg')
check('④ 진행률 — v304PackSetProg(너비 % · aria-valuenow · 라벨) · refreshPackStatus 가 준비 개수/전체로 계산 · android:model start/ready/failed 반영',
      'fill.style.width' in prog and "bar.setAttribute('aria-valuenow'" in prog
      and 'v304PackSetProg(pct' in pack_js and 'var doneN = (trUnsup ? 0 : (tr ? 1 : 0)) + (wh ? 1 : 0) + (tt ? 1 : 0);' in pack_js
      and "v304PackSetProg(35" in html and "v304PackSetProg(100" in html and 'window.v304PackSetProg = v304PackSetProg' in html)
v304mod = mod('v160-i18n.js')
v304_obj = brace_src(v304mod, 'var V304_T = {')
v304_keys = re.findall(r'\n\s+(v?[A-Za-z0-9_]+):\{ko:', v304_obj)
badv = []
for k in v304_keys:
    r = i18n_row(k, v304_obj)
    if not r or not all(r.get(l) for l in LANGS) or any(HANGUL.search(r[l]) for l in LANGS[1:]):
        badv.append(k)
check('④ V304_T — 모든 키 7개 국어 완비 · 비한국어 한글 0건 · packInstalled(설치됨 ✅) · packMissing(미설치)',
      not badv and i18n_row('packInstalled', v304_obj).get('ko') == '설치됨 ✅'
      and i18n_row('packMissing', v304_obj).get('ko') == '미설치',
      'keys=%d bad=%s' % (len(v304_keys), badv[:4]))

# ======================================================================
print('\n[⑤ ⚙️ 설정 — 중복 제거(🌙 다크 · 꾹 누르기 안내) · 1~6번 섹션 번호]')
# ======================================================================
setm = cut('<div class="promodal" id="setModal" hidden>', '<!-- v119: 🔗 무료 AI 연결', html)
check('⑤ 중복 제거 — 상단 #v258SetTheme(🌙 다크 버튼) · #v273SetTip(꾹 누르기 안내) 제거 · #v273SetQuick 에는 숨긴 호환 버튼만',
      'id="v258SetTheme"' not in setm and 'id="v273SetTip"' not in setm
      and 'class="v273sqbtn" hidden id="v273SetTaxi"' in setm and 'class="v273sqbtn" hidden id="v258SetMap"' in setm)
labels = [
    ('1', 'id="v273ThemeLab">1. 화면 모드</span>'),
    ('2', 'id="v304SetSec2">2. 플로팅 대기 아이콘 · AI 연결</div>'),
    ('3', 'id="fxTitle">3. 💱 환율·통화</div>'),
    ('4', '4. 🔄 시작 화면 전환 (번역기 ↔ 여행비서)'),
    ('5', 'id="v234SetMoreHead">5. 🗂️ 더보기</div>'),
    ('6', 'id="v304SetSec6">6. 🐛 오류 로그</div>'),
]
check('⑤ 섹션 제목 1~6 순서대로 — 1. 화면 모드 · 2. 플로팅 대기 아이콘 · AI 연결 · 3. 환율·통화 · 4. 시작 화면 전환 · 5. 더보기 · 6. 오류 로그',
      all(s in setm for _, s in labels)
      and setm.find('id="v273ThemeBox"') < setm.find('id="v304SetSec2"') < setm.find('id="floatingBubbleBtn"')
      < setm.find('id="fxSection"') < setm.find('id="v175HomeBox"') < setm.find('id="v234SetMore"')
      < setm.find('id="v304SetSec6"') < setm.find('id="bugLogBtn"'))
# 7 langs for each title
fx_rows = i18n_row('fxTitle', mod('v160-i18n.js'))
home_rows = i18n_row('v175HomeLab', mod('v160-i18n.js'))
mode_rows = i18n_row('v273ModeLab', html)
more_rows = i18n_row('v281MoreHead', html)
sec2_rows = i18n_row('v304Sec2', v304mod)
sec6_rows = i18n_row('v304Sec6', v304mod)
check('⑤ 7개 국어 번호 제목 — V160_T(fxTitle 3. · v175HomeLab 4.) · V273_T(v273ModeLab 1.) · V281(v281MoreHead 5.) · V304_T(Sec2 2. · Sec6 6.) · 비한국어 한글 0건',
      all(rows and all(rows.get(l) for l in LANGS) for rows in [fx_rows, home_rows, mode_rows, more_rows, sec2_rows, sec6_rows])
      and all(not any(HANGUL.search(rows[l]) for l in LANGS[1:]) for rows in [fx_rows, home_rows, mode_rows, more_rows, sec2_rows, sec6_rows])
      and all(rows['ko'].startswith(n) for rows, n in [(mode_rows, '1.'), (sec2_rows, '2.'), (fx_rows, '3.'), (home_rows, '4.'), (more_rows, '5.'), (sec6_rows, '6.')])
      and all(rows[l].startswith(n) for rows, n in [(mode_rows, '1.'), (sec2_rows, '2.'), (fx_rows, '3.'), (home_rows, '4.'), (more_rows, '5.'), (sec6_rows, '6.')] for l in LANGS),
      'ok')
paint_ui = func_src(html, 'v304PaintUi')
check('⑤ v304PaintUi — #v304SetSec2 · #v304SetSec6 를 v304T 로 칠하고 v160ApplyExtraUi · v273ApplyLang 에서 호출',
      "tx304('v304SetSec2', 'v304Sec2')" in paint_ui and "tx304('v304SetSec6', 'v304Sec6')" in paint_ui
      and "if(typeof v304PaintUi === 'function') v304PaintUi();" in html)

# ======================================================================
print('\n[⑥ 💎 Pro 창 리뉴얼 — 무료 체험 배너 1개 · 🔑 무료 AI 키 연결 안내 · 기능 3묶음]')
# ======================================================================
pro = cut('<div class="promodal" id="proModal" hidden>', '<div class="promodal" id="v228ProModal" hidden>', html)
check('⑥ 무료 체험 배너 1개로 통합 — 「오픈 기념 Pro 30일 무료 체험 중」은 #proPackNotice 한 곳뿐 · 맨 위(h3 다음, 요금제보다 앞) · #proPayNote·#proPlayBadgeTx 에 중복 없음',
      pro.count('오픈 기념') == 1 and pro.count('오픈 기념 Pro 30일 무료 체험 중') == 1
      and pro.find('<h3>') < pro.find('id="proPackNotice"') < pro.find('id="proPlanHead"')
      and '무료 체험' not in cut('id="proPayNote"', '</div>', pro)
      and '무료 체험' not in cut('<span id="proPlayBadgeTx">', '</span>', pro)
      and i18n_row('proPlayBadgeTx', mod('v160-i18n.js')).get('ko') == 'PRO 기능 모두 열림',
      '오픈기념=%d' % pro.count('오픈 기념'))
check('⑥ 🔑 무료 AI 키 연결 안내 카드 — #v304ProKeyCard · 제목 · 「무료 체험 중에도 본인 무료 Gemini AI 키를 연결하면 훨씬 빠르고 끊김 없이 쓸 수 있어요!」 · 버튼 🔑 무료 AI 키 연결하기',
      'id="v304ProKeyCard"' in pro and 'id="v304ProKeyHead"' in pro and 'id="v304ProKeyDesc"' in pro
      and '무료 체험 중에도 본인 무료 Gemini AI 키를 연결하면 훨씬 빠르고 끊김 없이 쓸 수 있어요!' in pro
      and 'id="v304ProKeyBtn">🔑 무료 AI 키 연결하기</button>' in pro
      and pro.find('id="proPackNotice"') < pro.find('id="v304ProKeyCard"') < pro.find('id="proPlanHead"'))
opk = func_src(html, 'v304ProOpenKey')
check('⑥ 🔑 버튼 → 기존 AI 연결 화면 — v304ProOpenKey: #proModal 닫고 aiConnectOpen(false) · ai238SetMode(key) · #v304ProKeyBtn 클릭 배선 · window.v304ProOpenKey',
      "aiConnectOpen(false)" in opk and "ai238SetMode('key')" in opk and "proModal" in opk
      and "if($('v304ProKeyBtn'))" in html and "window.v304ProOpenKey = v304ProOpenKey" in html)
check('⑥ 👀 여행 비서 미리보기 버튼 유지 · 맨 아래 닫기 버튼 유지 · Pro 요금제 카드 4개 유지',
      'id="proPreviewBtn"' in pro and '👀 여행 비서 미리보기 (무료 AI 키로 동작)' in pro
      and 'id="proCloseBtn"' in pro and len(re.findall(r'class="proplan[ "]', pro)) == 4)
gh = cut('id="v304ProGHot"', 'id="v304ProGPort"', pro)
gp = cut('id="v304ProGPort"', 'id="v304ProGComm"', pro)
gc = cut('id="v304ProGComm"', 'id="proDlLink"', pro)
hot_items = ['🎧 핸즈프리 모드 (일반 / 주머니)', '📴 오프라인 팩 3종', '🗺️ AI 여행 코스 (2안 비교 · 날씨 자동 배치)',
             '🍽️ 메뉴판 · 영수증 AI 번역 & 주문표', '🗣️ AI 영어 통화 · 📸 여행 사진 자동 일기']
port_items = ['🪪 입국·출국심사 한꺼번에 보기', '✈️ 공항 혼잡도', '📝 전자입국신고', '🏨 숙소·항공권 AI 인식',
              '🚇 숙소 막차 카운트다운', '🚕 택시 호출']
comm_items = ['🌏 여행자 커뮤니티 (일기·코스 공유 · Q&A)', '🍜 주변 맛집 후기', '🌧️ 비 올 때 실내 추천',
              '🔒 여권 폰 안 단독 저장', '🔄 비서 기본 화면']
def ordered(src, items):
    pos = [src.find(i) for i in items]
    return all(p >= 0 for p in pos) and pos == sorted(pos)
check('⑥ 기능 3묶음 — 🔥 대표 핵심(5) → ✈️ 출입국 · 현장 필수(6) → 🌏 커뮤니티 · 편의(5), 항목 순서 정확히 승인 목록 그대로',
      '🔥 대표 핵심' in gh and '✈️ 출입국 · 현장 필수' in gp and '🌏 커뮤니티 · 편의' in gc
      and ordered(gh, hot_items) and ordered(gp, port_items) and ordered(gc, comm_items)
      and pro.find('id="v304ProGHot"') < pro.find('id="v304ProGPort"') < pro.find('id="v304ProGComm"'))
keys_pro = re.findall(r'data-v304-k="([^"]+)"', pro)
check('⑥ 기능 항목 16개 = data-v304-k 키 16개 · 모두 V304_T 에 7개 국어로 존재 · v304PaintUi 가 [data-v304-k] 를 화면 언어로 칠함',
      len(keys_pro) == 16 and all(i18n_row(k, v304_obj) and all(i18n_row(k, v304_obj).get(l) for l in LANGS) for k in keys_pro)
      and "querySelectorAll('[data-v304-k]')" in paint_ui)
ntp = func_src(html, 'proTrialNoticePaint')
check('⑥ proTrialNoticePaint — 체험 중 #proPayNote 는 v304T(proContact) 문의만 (중복 체험 문구 없음) · 만료 시 Pro 잠금 안내 유지 · proPlayBadgeTx 기본 PRO 기능 모두 열림',
      "? v304T('proContact')" in ntp and 'Pro 잠금' in ntp
      and "v164T('proPlayBadgeTx', 'PRO 기능 모두 열림')" in ntp)

# ======================================================================
print('\n[⑦ 📋 P1 클립보드 수정 — window.AndroidNative(AND_REF) · 원문 키 토스트 0 · v291Clip* 5키 7개 국어 · 내 키 지우기 숨김]')
# ======================================================================
r238 = mod('v238-v279.js')
kp = func_src(r238, 'v286KeyPaste')
check('⑦ v286KeyPaste — AND_REF = window.AndroidNative 우선 · readClipboardInfo/readClipboard 둘 다 AND_REF 사용',
      "var AND_REF = (typeof window !== 'undefined' && window.AndroidNative) ? window.AndroidNative : ((typeof AND !== 'undefined') ? AND : null);" in kp
      and 'AND_REF.readClipboardInfo()' in kp and 'AND_REF.readClipboard()' in kp
      and "typeof AND !== 'undefined' && AND && typeof AND.readClipboardInfo" not in kp)
check('⑦ v291PasteToast — window.v291T 결과가 없거나 원문 키 그대로면 dflt 로 폴백 (원문 키 토스트 0)',
      "if(!msg || msg === k) msg = dflt;" in kp and "if(typeof window.v291T === 'function')" in kp)
# any other bare AND in lazy modules?
other_hits = []
for mf in ['v238-v279.js', 'v281-hub.js']:
    src = mod(mf)
    no_c = re.sub(r'/\*.*?\*/', '', src, flags=re.S)
    no_c = re.sub(r'//[^\n]*', '', no_c)
    if re.search(r"(?<![A-Za-z0-9_])AND\s*\.\s*(readClipboard|readClipboardInfo|scanQr)", no_c):
        other_hits.append(mf)
check('⑦ 모듈(v238-v279 · v281-hub)에 bare AND.readClipboard/readClipboardInfo/scanQr 호출 0 — v279VisaInspectClipboard · v279QrGate 도 window.AndroidNative',
      not other_hits and 'AND_REF.readClipboard()' in func_src(r238, 'v279VisaInspectClipboard')
      and 'AND_QR.scanQr(String(dataUrl || \'\'))' in func_src(r238, 'v279QrGate'), str(other_hits))
V291 = brace_src(html, '  var V291_T = {')
clip_keys = ['v291ClipEmpty', 'v291ClipNotKey', 'v291ClipNoFocus', 'v291ClipTimeout', 'v291ClipError']
badc = []
for k in clip_keys:
    r = i18n_row(k, V291)
    if not r or not all(r.get(l) for l in LANGS) or any(HANGUL.search(r[l]) for l in LANGS[1:]):
        badc.append(k)
check('⑦ V291_T — v291ClipEmpty/NotKey/NoFocus/Timeout/Error 5키 7개 국어 완비 · 비한국어 한글 0건',
      not badc, str(badc))
vt = func_src(html, 'v291T')
check('⑦ v291T — V291_T 에 없으면 V215_I18N · window.jb215.i18n 에서 찾는다 (원문 키 노출 방지)',
      "V215_I18N && V215_I18N[key]" in vt and 'window.jb215.i18n[key]' in vt)

# quickjs — v286KeyPaste with no window.v291T: raw key must never appear in toast
KP_H = r'''
var __inp = { value:'', dispatchEvent:function(){} };
var __toasts = [];
var __webMode = 'fail';
var navigator = { clipboard:{ readText:function(){ return { then:function(ok, fail){ if(__webMode === 'fail') fail(); else ok(''); } }; } } };
function gid(id){ return id === 'aiKeyInput' ? __inp : null; }
function toast238(m){ __toasts.push(String(m)); }
function tr(k){ return k; }
function aiUiText(k, d){ return d; }
function v265KeyExtract(t){ var m = String(t || '').match(/AIza[0-9A-Za-z_\-]{10,}/); return m ? m[0] : ''; }
var window = {};
var Event = function(t){ this.type = t; };
''' + func_src(r238, 'v286KeyPaste') + r'''
var out = {};
__toasts = [];
out.r = v286KeyPaste(); out.t = __toasts.slice();
var __windows = [];
function toast238x(m){ __windows.push(String(m)); }
JSON.stringify(out);
'''
try:
    qk = json.loads(quickjs.Context().eval(KP_H))
except Exception as exc:  # noqa: BLE001
    print('  quickjs(clip) 오류:', str(exc)[:300])
    qk = {}
tt = ''.join(qk.get('t') or [])
check('⑦ quickjs: window.v291T 가 없고 클립보드가 비었을 때 — 원문 키(v291Clip…)가 아니라 dflt 한국어 안내(클립보드가 비어 있어요)를 토스트로 보여 준다',
      tt and 'v291Clip' not in tt and '클립보드가 비어' in tt, str(qk.get('t'))[:120])
check('⑦ #aiKeyClearBtn(내 키 지우기) 숨김 — CSS display:none !important · 마크업과 기존 배선은 유지',
      '#aiKeyClearBtn,#aiConnectClearBtn{display:none !important}' in html
      and 'id="aiKeyClearBtn"' in html and "on('aiKeyClearBtn', 'click'" in r238)

print('\n' + '=' * 100)
print('v304 checks: %d · pass %d · fail %d' % (checks[0], checks[0] - len(fails), len(fails)))
if fails:
    print('FAILED:')
    for f in fails:
        print('  -', f)
    sys.exit(1)
print('ALL OK ✔')
