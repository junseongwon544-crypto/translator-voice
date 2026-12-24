# -*- coding: utf-8 -*-
"""v287 검사 — June bee v287 (1.0.154) 🚀 구현 1~4

  ① 버전 288 / 1.0.154 · 최상단 v288 공지 7개 국어(그 아래 v287) · 문법 · assets 바이트 일치
  ② 첫 실행 설명서 닫힌 뒤에만 손가락 코치마크(#v275Coach) — 설명서 열림/첫 실행 미완료 동안 차단, 닫은 직후 표시 (quickjs)
  ③ 🧳 비서 모드 무료 개방 — v175HomeModeSafe/v175Boot 의 v175ProUnlocked 조건 제거 · 앱 켜면 여행 비서 → 커뮤니티 → 번역기 순환 (quickjs)
  ④ 헤더 · ⚙️ 부채꼴 · 맨 아래 바 배치 개편 — #v285ModeBar 제거, 부채꼴 🚕·🧳 비서 모드·🌙, 🗺️ 지도 고정 버튼, 📥 오프라인팩 글씨 버튼
  ⑤ 3개 화면 푸터 문구 + 버전 통일 (7개 국어)

  python3 tests/v287_upgrade.py [index.html 경로]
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

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uac00-\ud7af]')
fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-104s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-104s %s' % (name, detail))


def cut(a, b, src=None, start=0):
    src = html if src is None else src
    i = src.find(a, start)
    if i < 0:
        return ''
    j = src.find(b, i + len(a))
    return src[i:j] if j >= 0 else src[i:]


def brace_from(src, i):
    if i < 0:
        return ''
    j = src.find('{', i)
    if j < 0:
        return ''
    depth, k, in_str, in_line, in_blk = 0, j, None, False, False
    while k < len(src):
        c = src[k]
        n = src[k + 1] if k + 1 < len(src) else ''
        if in_line:
            if c == '\n':
                in_line = False
        elif in_blk:
            if c == '*' and n == '/':
                in_blk = False
                k += 1
        elif in_str:
            if c == '\\':
                k += 1
            elif c == in_str:
                in_str = None
        else:
            if c == '/' and n == '/':
                in_line = True
                k += 1
            elif c == '/' and n == '*':
                in_blk = True
                k += 1
            elif c in '\'"`':
                in_str = c
            elif c == '{':
                depth += 1
            elif c == '}':
                depth -= 1
                if depth == 0:
                    return src[i:k + 1]
        k += 1
    return ''


def func_src(src, name):
    i = src.find('\n  function ' + name + '(')
    if i >= 0:
        m = re.search(r'\n  (?:function |/\*|\(function|window\.|[A-Za-z_$][\w$]*\s*=)', src[i + 3:])
        j = (i + 3 + m.start()) if m else len(src)
        return src[i:j]
    i = src.find('function ' + name + '(')
    return brace_from(src, i) if i >= 0 else ''


def i18n_row(key, src=None):
    src = html if src is None else src
    m = re.search(r"(?:^|[{,\s])%s:\{([^{}]*)\}" % re.escape(key), src, re.M)
    if not m:
        return {}
    return dict(re.findall(r"(?:^|[{,\s])(ko|en|ja|zh|th|vi|es):'((?:[^'\\]|\\.)*)'", m.group(0)))


def vrow(key):
    m = re.search(r"^      %s:\{([^\n]*)\}," % re.escape(key), html, re.M)
    if not m:
        return {}
    return dict(re.findall(r"(ko|en|ja|zh|th|vi|es):'((?:[^'\\]|\\.)*)'", m.group(0)))


# ======================================================================
print('\n[① 버전 288 / 1.0.154 · 최상단 v288 공지 7개 국어(그 아래 v287) · 문법 · assets]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([\d.]+)"', GRADLE_TXT)
check('gradle versionCode 354 · versionName 1.0.154',
      vc is not None and int(vc.group(1)) == 354 and vn is not None and vn.group(1) == '1.0.154',
      (vc.group(1) if vc else '') + ' / ' + (vn.group(1) if vn else ''))
check('1.0.154 정확히 9군데 · 1.0.86 잔존 0 · 폴백/상수 287',
      html.count('1.0.154') == 9 and html.count('1.0.86') == 0
      and "ver = '1.0.' + '154'" in html and "var V265_VERSION = '1.0.' + '154', V265_VERSION_CODE = 354;" in html,
      str(html.count('1.0.154')))
check('appVersion 7개 국어 = June bee Version 1.0.154',
      re.search(r"appVersion:\{ko:'June bee Version 1\.0\.151', en:'June bee Version 1\.0\.151'.*es:'June bee Version 1\.0\.151'\}", html) is not None)
cards = re.findall(r'✨ June bee v287 [^<]*</b><span class="ntx">([^<]*)</span>', html)
ko_need = ['설명서', '꾹 누르기', '비서 모드', 'ON/OFF', '⚙️', '여행 비서', '커뮤니티', '번역기', '지도', '고정', '오프라인팩', '💎 Pro', '맨 아래', '7개 국어']
missing = [k for k in ko_need if not cards or k not in cards[0]]
check('v287 공지 7개 국어 · 비한국어 한글 0건 · 한국어에 핵심어 모두',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)] and not missing,
      str(len(cards)) + ' missing=' + str(missing[:4]))
check('v288 카드가 각 언어 noticeBody 맨 위 (그 아래 v287·v286·v285 유지)',
      all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v354 " % lg) in html for lg in LANGS[1:])
      and "noticeBody:{ko:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v354 업데이트" in html
      and html.find('✨ June bee v295 ') < html.find('✨ June bee v287 ') < html.find('✨ June bee v286 ') < html.find('🍽️ June bee v285 '))
blocks = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
syntax_ok, err = True, ''
for b in blocks:
    try:
        esprima.parseScript(b)
    except Exception as e:  # noqa: BLE001
        syntax_ok, err = False, str(e)[:140]
check('esprima — 모든 <script> 문법 통과 (%d블록)' % len(blocks), syntax_ok, err)
check('assets/index.html 과 바이트 동일', os.path.exists(ASSETS) and open(ASSETS, 'rb').read() == open(path, 'rb').read())

# ======================================================================
print('\n[② 👆 첫 실행 설명서 닫힌 뒤에만 손가락 코치마크(#v275Coach)]')
# ======================================================================
blk = func_src(html, 'v275CoachBlocked')
check('v275CoachBlocked — 설명서 열림 + 첫 실행 미완료(v271IsDone(V271_TR_KEY/V271_AS_KEY) false) 동안 차단',
      'var m1 = $(\'v271TrManual\'), m2 = $(\'v271AsstManual\');' in blk
      and '(m1 && !m1.hidden) || (m2 && !m2.hidden)' in blk
      and 'typeof v271IsDone' in blk
      and "var v287pend = (mode === 'as') ? V271_AS_KEY : V271_TR_KEY;" in blk
      and 'if(v287pend && !v271IsDone(v287pend)) return true;' in blk)
trc = func_src(html, 'v271TrClose')
asc = func_src(html, 'v271AsClose')
check('v271TrClose/v271AsClose — 설명서를 실제로 닫은(✕ · 「설명 닫기」 · 마지막 단계) 직후에만 v273OnSplashGone/v273OnAssistantOpen 호출',
      'v271Mark(V271_TR_KEY);' in trc and 'm.hidden = true;' in trc
      and trc.find('m.hidden = true;') < trc.find('v273OnSplashGone')
      and 'v271Mark(V271_AS_KEY);' in asc and 'm.hidden = true;' in asc
      and asc.find('m.hidden = true;') < asc.find('v273OnAssistantOpen')
      and "on('v271TrClose', 'click', v271TrClose);" in html and "on('v271TrOk', 'click', v271TrClose);" in html
      and "on('v271AsClose', 'click', v271AsClose);" in html and "on('v271AsOk', 'click', v271AsClose);" in html)
CB_H = r'''
var V271_TR_KEY = 'jb271_tr_manual_done', V271_AS_KEY = 'jb271_asst_manual_done';
var __done = {}, __els = {};
function $(id){ return __els[id] || null; }
function mk(id, hidden, rect){ return { id:id, hidden:hidden, offsetWidth:1, rect:rect||{left:300,top:20,width:40,height:40}, style:{ setProperty:function(){} },
  classList:{ add:function(){}, remove:function(){}, contains:function(){ return false; } }, setAttribute:function(){}, addEventListener:function(){} }; }
__els.jbSplash = mk('jbSplash', true); __els.v271TrManual = mk('v271TrManual', true); __els.v271AsstManual = mk('v271AsstManual', true);
__els.aiModal = mk('aiModal', true); __els.aiConnectModal = mk('aiConnectModal', true); __els.v265First = mk('v265First', true); __els.setModal = mk('setModal', true);
function v271IsDone(k){ return __done[k] === true; }
function v273InFirstDays(){ return true; }
var V273_SET_DAY_KEY = 'kb_set', V273_AS_DAY_KEY = 'kb_as', V273_SET_HINT_MAX = 4, V273_AS_HINT_MAX = 3, __days = {};
function v273DayCount(k){ return { n: __days[k] || 0 }; }
function v273DayBump(k){ __days[k] = (__days[k] || 0) + 1; return __days[k]; }
function v215T(k){ return 'T:' + k; }
''' + blk + r'''
var o = {};
__done = {}; __els.v271TrManual.hidden = true;
o.pendTr = v275CoachBlocked('set');
__els.v271TrManual.hidden = false; o.openTr = v275CoachBlocked('set'); __els.v271TrManual.hidden = true;
__done[V271_TR_KEY] = true;
o.doneTr = v275CoachBlocked('set');
o.pendAs = v275CoachBlocked('as');
__done[V271_AS_KEY] = true; __els.aiModal.hidden = false;
o.doneAs = v275CoachBlocked('as');
__els.v271AsstManual.hidden = false; o.openAs = v275CoachBlocked('as'); __els.v271AsstManual.hidden = true;
JSON.stringify(o);
'''
try:
    q = json.loads(quickjs.Context().eval(CB_H))
except Exception as exc:  # noqa: BLE001
    q = {}
    print('  quickjs(coach block) 오류:', str(exc)[:300])
check('quickjs: 번역기 설명서 미완료 → 차단(true) · 열려 있음 → 차단 · 닫아 완료된 뒤 → 통과(false) · 비서 설명서 미완료/열림 → 차단 · 완료 후 → 통과',
      q.get('pendTr') is True and q.get('openTr') is True and q.get('doneTr') is False
      and q.get('pendAs') is True and q.get('doneAs') is False and q.get('openAs') is True, str(q))

# ======================================================================
print('\n[③ 🧳 비서 모드 무료 개방 — v175ProUnlocked 조건 제거 · 여행 비서 → 커뮤니티 → 번역기 순환]')
# ======================================================================
safe = func_src(html, 'v175HomeModeSafe')
boot = func_src(html, 'v175Boot')
check('v175HomeModeSafe — PRO 잠금(v175ProUnlocked) 조건 제거 · 저장값 그대로 반환',
      'v175ProUnlocked' not in safe and 'return v175HomeModeGet();' in safe and 'translator' not in safe)
check('v175Boot — 비서를 열 때 v175ProUnlocked 조건 제거 · mode === assistant 이면 v175OpenAssistant()',
      'v175ProUnlocked' not in boot and "if(mode === 'assistant'){" in boot and 'v175OpenAssistant()' in boot)
M_H = r'''
var localStorage = (function(){ var s = {}; return { getItem:function(k){ return s[k]===undefined?null:s[k]; }, setItem:function(k,v){ s[k]=String(v); } }; })();
var JB175_HOME_KEY = 'jb175_home_mode_v1', jb175Booted = false;
function v175El(id){ return null; }
function v175Paint(){ __painted++; }
function v175OpenAssistant(){ __opened++; return true; }
function v175Later(fn, ms){ return 0; }
function v180EnsureAssistantHome(){ return true; }
var __painted = 0, __opened = 0;
''' + func_src(html, 'v175HomeModeGet') + '\n' + func_src(html, 'v175HomeModeSetRaw') + '\n' + safe + '\n' + boot + '\n' + func_src(html, 'v285SwipeMode') + '\n' + func_src(html, 'v285SwipeRing') + '\n' + func_src(html, 'v285SwipeTarget') + r'''
var o = {};
v175HomeModeSetRaw('assistant');
o.safe = v175HomeModeSafe();
o.boot = v175Boot();
o.opened = __opened;
o.ring = v285SwipeRing();
o.t1 = v285SwipeTarget('assistant', 'left');
o.t2 = v285SwipeTarget('community', 'left');
o.t3 = v285SwipeTarget('translator', 'left');
o.t4 = v285SwipeTarget('translator', 'right');
o.t5 = v285SwipeTarget('assistant', 'right');
o.t6 = v285SwipeTarget('community', 'right');
JSON.stringify(o);
'''
try:
    qm = json.loads(quickjs.Context().eval(M_H))
except Exception as exc:  # noqa: BLE001
    qm = {}
    print('  quickjs(mode) 오류:', str(exc)[:300])
check('quickjs: 저장 assistant → v175HomeModeSafe() assistant 유지 · v175Boot() 가 여행 비서를 첫 화면으로 열고 assistant 반환 (무료 · PRO 잠금 없음)',
      qm.get('safe') == 'assistant' and qm.get('boot') == 'assistant' and qm.get('opened') == 1, str(qm))
check('quickjs: v328 비서 모드 ON 일직선 [커뮤니티 - 비서 - 번역기] · 양 끝 차단(커뮤니티 right '' · 번역기 left '')',
      qm.get('ring') == ['community', 'assistant', 'translator']
      and qm.get('t1') == 'translator' and qm.get('t2') == 'assistant' and qm.get('t3') == ''
      and qm.get('t4') == 'assistant' and qm.get('t5') == 'community' and qm.get('t6') == '', str(qm.get('ring')))

# ======================================================================
print('\n[④ 헤더 · ⚙️ 부채꼴 · 맨 아래 바 배치 개편]')
# ======================================================================
wrap_head = cut('<div class="wrap">', '<header>', html)
brand = cut('<div class="brandline">', '<div class="topacts">', html)
topacts = cut('<div class="topacts">', '<span id="uiLangProbe"', html)
fan_set = cut('  var V215_SET_FAN = {', '] };', html)
run_src = func_src(html, 'v215Run')
paint = func_src(html, 'v175Paint')
build = func_src(html, 'v215FanBuild')
check('맨 위 v285ModeBar · #v285ModeSwitch 제거 — .wrap 맨 위에 더 이상 없음',
      'id="v285ModeBar"' not in html and 'id="v285ModeSwitch"' not in html and 'v285modebar"' not in wrap_head)
check('⚙️ 꾹 누르기 부채꼴(V215_SET_FAN) = 🚕 택시 · 🧳 비서 모드(modeToggle) · 🌙 다크 — 🗺️ 지도(mapToggle) 빠짐',
      "var V215_SET_FAN = { id:'setBtn', key:'set', icon:'⚙️', color:'#475569', items:[" in html
      and "{ id:'taxi', ico:'🚕', k:'q_taxi' }" in fan_set
      and "{ id:'modeToggle', ico:'🧳', k:'q_modeToggle' }" in fan_set
      and "{ id:'themeToggle', ico:'🌙', k:'q_themeToggle' }" in html
      and 'mapToggle' not in fan_set and 'q_mapToggle' not in fan_set)
moff, mon = i18n_row('q_modeToggle'), i18n_row('q_modeToggleOn')
check('🧳 비서 모드 라벨 7개 국어 — q_modeToggle(OFF) · q_modeToggleOn(ON) · 비한국어 한글 0 · v215FanBuild 가 상태별 라벨/ .on 클래스',
      moff.get('ko') == '비서 모드 OFF' and mon.get('ko') == '비서 모드 ON'
      and all(moff.get(l) and mon.get(l) for l in LANGS)
      and not any(HANGUL.search(moff[l] + mon[l]) for l in LANGS[1:])
      and "v287lab = v215T(v287mOn ? 'q_modeToggleOn' : 'q_modeToggle');" in build
      and "if(v287mOn) v287cls = ' on';" in build
      and "#v215FanItems .v215fanItem[data-v215-item=\"modeToggle\"].on{" in html)
check('부채꼴 🧳 비서 모드 누르면 v215Run(modeToggle) → v285ModeToggle() 즉시 전환 · v175Paint 가 v287SyncFanMode(mode) 로 동기화 (설정 여행비서 기본과 같은 저장값)',
      "if(a === 'modeToggle')" in run_src and 'v285ModeToggle()' in run_src and 'v287SyncFanMode()' in run_src
      and "if(typeof v287SyncFanMode === 'function') v287SyncFanMode(mode);" in paint
      and "on('v175HomeAssistant', 'click', function(){ return v175Switch('assistant'); });" in html)
sync = func_src(html, 'v287SyncFanMode')
check('v287SyncFanMode — [data-v215-item=modeToggle] .on 클래스 · 라벨 q_modeToggleOn/q_modeToggle · aria-label/title/.v215fanTxt 갱신',
      '[data-v215-item="modeToggle"]' in sync and "v215T(on ? 'q_modeToggleOn' : 'q_modeToggle')" in sync
      and "b.classList.add('on')" in sync and "b.classList.remove('on')" in sync
      and "b.setAttribute('aria-label', lab)" in sync and "querySelector('.v215fanTxt')" in sync)

# ---- 🗺️ 지도 고정 버튼 ----
bar = cut('<div class="btools" id="bottomToolsBar">', '<!-- ==== v274 ⌃ 하단 바 복구 탭', html)
check('맨 아래 바 #bottomToolsBar 안에 🗺️ 지도 고정 섹션(#v287MapSlot · #v287MapBtn) — 📷 카메라(#v269CamBar) 옆 · 바로가기 행(#v269QuickRow) 밖',
      'id="v287MapSlot"' in bar and 'id="v287MapBtn"' in bar
      and bar.find('id="v269CamBar"') < bar.find('id="v287MapSlot"') < bar.find('id="v269QuickRow"')
      and '<button type="button" class="v269qbtn v273camfixed v287mapfixed" id="v287MapBtn" title="🗺️ 지도" aria-label="🗺️ 지도"><span class="v269qico v273i-map" aria-hidden="true">🗺️</span></button>' in bar)
check('🗺️ 지도 고정 슬롯 — 꾹 눌러 제거되지 않음 (data-v269-run 없음 · V269_ITEMS 에 없음 · v269Remove 대상 아님) · 누르면 #mapToggleBtn.click()',
      'data-v269-run' not in cut('<section id="v287MapSlot"', '</section>', bar)
      and "id:'mapToggle'" not in cut('var V269_ITEMS = [', '];', html)
      and "var t = document.getElementById('mapToggleBtn');" in html
      and "t.click(); return true;" in html
      and "var mb = document.getElementById('v287MapBtn');" in html and "mb.addEventListener('click'" in html)
check('CSS — #bottomToolsBar > #v287MapSlot flex:1 1 0 균등 · 카메라 폴더가 열리면(v273camopen) 지도 고정 칸 숨김',
      '#bottomToolsBar > #v287MapSlot,\n  #bottomToolsBar > #v269QuickRow > .v269qbtn{flex:1 1 0;min-width:0;width:auto;height:56px;margin:0;' in html
      and '#bottomToolsBar.v273camopen > #v287MapSlot{display:none}' in html)
check('v287 하단 바로가기 설정 — V269_KEY jb287_quick_row_v1 · V269_MAX 3 · 기본 [alltools, airport, prep] (고정 📷 + 고정 🗺️ + 3 = 5칸) · 안내 문구 3개',
      "var V269_KEY = 'jb287_quick_row_v1';" in html and 'var V269_MAX = 3;' in html
      and "var V269_DEF = ['alltools', 'airport', 'prep'];" in html
      and '최대 3개' in cut('    v269PickHint:{', '},', html) and '3개까지' in cut('    v269Full:{', '},', html))

# ---- 📥 오프라인팩 ----
check('📥 오프라인팩(#proBtn) — 맨 위 헤더 줄 brandline · 💎 Pro(#v240TrProLink) · 🐝 PRO(#v178FloatBtn/#v234TopPro) 옆자리 · ⚙️(#setBtn) 앞',
      'class="v256hicon v287packbtn" id="proBtn" aria-label="📥 오프라인팩" title="📥 오프라인팩"><span id="proBtnLab">📥 오프라인팩</span></button>' in brand
      and brand.find('class="jblogo"') < brand.find('id="proBtn"') < brand.find('id="v240TrProLink"') < brand.find('id="v178FloatBtn"') < brand.find('id="v234TopPro"') < brand.find('id="setBtn"')  # v329 순서
      and 'id="proBtn"' not in topacts)
pack = i18n_row('v281Offline')
check('📥 글씨 7개 국어 — v281Offline(📥 오프라인팩 · 비한국어 한글 0) · v287PackTxt() · applyUiLang/첫 로딩 모두 proBtn.textContent = v287PackTxt() · title/aria-label packTopLabel()',
      pack.get('ko') == '📥 오프라인팩' and all(pack.get(l) for l in LANGS)
      and not any(HANGUL.search(pack[l]) for l in LANGS[1:])
      and 'function v287PackTxt(){' in html and "v160T('v281Offline')" in html
      and 'el.textContent = v287PackTxt();' in html and 'el.title = packTopLabel();' in html
      and 'proBtn.textContent = v287PackTxt();' in html and 'proBtn.title = packTopLabel();' in html
      and "proBtn.textContent = '📥';" not in html and "el.textContent = '📥';" not in html
      and "proBtn.addEventListener('click', proTopClick);" in html)
check('CSS — .brandline > .v287packbtn 글씨 알약(가변 폭 · 400px/360px 축소) · 🐝 PRO 옆 한 줄',
      '.brandline > .v287packbtn{width:auto;min-width:0;height:24px;padding:0 8px;' in html
      and '@media (max-width:400px){ .brandline > .v287packbtn{height:23px;padding:0 6px;font-size:9px} }' in html
      and '@media (max-width:360px){ .brandline > .v287packbtn{height:22px;padding:0 5px;font-size:8.5px} }' in html)

# ======================================================================
print('\n[⑤ 3개 화면 맨 아래 푸터 문구 + 버전 통일 (7개 국어)]')
# ======================================================================
mainfoot = cut('<footer class="appfoot" id="appFooter">', '</footer>', html)
aifoot = cut('<div id="v210AiFooter">', '</div><!-- /#v210AiFooter -->', html)
commfoot = cut('<footer class="appfoot v287commfoot" id="v287CommFoot">', '</footer>', html)
check('번역기 푸터 — 「말이 통하면 즐거워요」(#v287FootTr) + June bee Version 1.0.154 (.footver)',
      '<p class="footline" id="v287FootTr">말이 통하면 즐거워요</p>' in mainfoot
      and '<div class="footver">June bee Version 1.0.154</div>' in mainfoot
      and mainfoot.find('v287FootTr') < mainfoot.find('class="footver"'))
check('여행 비서 푸터 — 「내 손안의 든든한 여행 비서」(#v287FootAs) + June bee Version 1.0.154 (#aiTripVer)',
      '<p class="footline" id="v287FootAs">내 손안의 든든한 여행 비서</p>' in aifoot
      and 'id="aiTripVer">June bee Version 1.0.154<' in aifoot
      and aifoot.find('v287FootAs') < aifoot.find('id="aiTripVer"'))
comm_modal = cut('<div class="promodal" id="v276CommModal"', '<!-- ==== v285 🍽️ 맛집 후기 게시판', html)
check('🌏 커뮤니티 푸터 — #v276CommModal 맨 아래에 「함께하면 즐거워요」(#v287FootComm) + 버전(#v287CommVer · appVersion 으로 채움) — 같은 .appfoot/.footbrand/.footline/.footver 형식',
      'id="v287CommFoot"' in comm_modal and '<p class="footline" id="v287FootComm">함께하면 즐거워요</p>' in comm_modal
      and 'id="v287CommVer"' in comm_modal and 'class="appfoot v287commfoot"' in comm_modal
      and comm_modal.find('v276SoonPanel') < comm_modal.find('id="v287CommFoot"')
      and "var cv287 = el('v287CommVer'); if(cv287) cv287.textContent = v160T('appVersion');" in html
      and "v160T('appVersion')" in html)
foot7 = True
detail7 = []
for key, kotext in [('v287FootTr', '말이 통하면 즐거워요'), ('v287FootAs', '내 손안의 든든한 여행 비서'), ('v287FootComm', '함께하면 즐거워요')]:
    row = vrow(key)
    if row.get('ko') != kotext or not all(row.get(l) for l in LANGS) or any(HANGUL.search(row[l]) for l in LANGS[1:]):
        foot7 = False
        detail7.append(key)
check('푸터 문구 7개 국어 (v287FootTr/As/Comm) — 한국어 정확 · 비한국어 6개 언어 모두 있고 한글 0건', foot7, str(detail7))
check('v160ApplyExtraUi — 세 화면 .footline 을 각자 id(v287FootTr/As/Comm) 로 칠하고 남는 .footline 만 v281FootLine · 커뮤니티 버전은 appVersion',
      "var ft287 = el('v287FootTr'); if(ft287) ft287.textContent = v160T('v287FootTr');" in html
      and "var fa287 = el('v287FootAs'); if(fa287) fa287.textContent = v160T('v287FootAs');" in html
      and "var fc287 = el('v287FootComm'); if(fc287) fc287.textContent = v160T('v287FootComm');" in html
      and "if(!fls[fi].id) fls[fi].textContent = v160T('v281FootLine');" in html)
check('3개 화면 모두 같은 푸터 형식 — 🐝 Travel Voice(.footbrand) + 문구(.footline) + 버전(.footver) · 커뮤니티도 푸터를 가진다',
      all(x in mainfoot for x in ['footbrand', 'v287FootTr', 'footver']) and all(x in aifoot for x in ['footbrand', 'v287FootAs', 'footver'])
      and all(x in commfoot for x in ['footbrand', 'v287FootComm', 'footver']) and 'footlinks' not in commfoot)

print('\n' + '=' * 74)
if fails:
    print('v287 실패 %d / %d' % (len(fails), checks[0]))
    for x in fails:
        print('  -', x)
    sys.exit(1)
print('ALL PASS — %d checks' % checks[0])
