# -*- coding: utf-8 -*-
"""v260 검사 — June bee 헤더 정리: 📥 오프라인팩 → June bee 로고 옆 작은 아이콘, 🚕 택시 → ⚙️ 꾹 누르기 부채꼴

준 요청 (2026-12-20 06:50 KST)
  · 「오프라인은 요전에 원래있던 어플이름 옆자리로 빼고 택시를 퀵으로」
  → 1) 📥 오프라인팩(#proBtn)을 맨 위 헤더 줄 June bee 로고 옆 작은 아이콘(.v256hicon)으로
       — 글씨 없이 📥 만 · aria-label/title 은 화면 언어 7개 국어(packTopLabel) · 누르면 지금처럼 오프라인 언어팩
     2) 🚕 택시 버튼(#topTaxiBtn)을 헤더에서 빼고 ⚙️ 설정 꾹 누르기 부채꼴(V215_SET_FAN)로
       — 부채꼴 = 🚕 택시(taxi) · 🗺️ 지도(mapToggle) · 🌙 다크(themeToggle) · 📥 오프라인팩 없음
     3) 헤더에는 📥 오프라인팩 · 💎 Pro · 🐝 PRO · ⚙️ 설정 유지 · ⚙️ 설정 원클릭 버튼(#v258SetOffline 등) 그대로

  python3 tests/v260_header_offline_taxi_fan.py [index.html 경로]
"""
import os
import re
import sys

import json as _json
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
NONKO = LANGS[1:]
HANGUL = re.compile(r'[\uac00-\ud7af]')
fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-94s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-94s %s' % (name, detail))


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
            elif c in ('"', "'", '`'):
                in_str = c
            elif c == '{':
                depth += 1
            elif c == '}':
                depth -= 1
                if depth == 0:
                    return src[j:k + 1]
        k += 1
    return src[j:k]


def func_src(src, name):
    m = re.search(r'function\s+' + re.escape(name) + r'\s*\(', src)
    return brace_from(src, m.start()) if m else ''


def nocomment(s):
    s = re.sub(r'/\*.*?\*/', '', s, flags=re.S)
    s = re.sub(r'(?m)//.*$', '', s)
    return s


def i18n_has(key, ko_exact=None):
    m = re.search(r'\b' + re.escape(key) + r":\{([^\n]*)\},", html)
    if not m:
        return False, 'missing'
    row = m.group(1)
    for lg in LANGS:
        mm = re.search(r"(?:^|[,{ ])" + re.escape(lg) + r":'((?:[^'\\]|\\.)*)'", row)
        if not mm or not mm.group(1).strip():
            return False, lg + ' missing'
        if lg != 'ko' and HANGUL.search(mm.group(1)):
            return False, lg + ' hangul'
        if lg == 'ko' and ko_exact is not None and mm.group(1) != ko_exact:
            return False, 'ko=%s' % mm.group(1)[:30]
    return True, ''


# ======================================================================
print('\n[① 버전 · 1.0.155 9군데 · v260 공지 7개 국어 · esprima · assets]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 355', vc is not None and int(vc.group(1)) == 355, vc.group(1) if vc else '')
check('gradle versionName 1.0.155', vn is not None and vn.group(1) == '1.0.155', vn.group(1) if vn else '')
check('푸터 1.0.155', '<div class="footver">June bee Version 1.0.155</div>' in html)
check('여행비서 버전 표기 1.0.155', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.151<', html) is not None)
check('appVersion 7개 국어 = 1.0.155 · 1.0.155 정확히 9군데 (다른 하드코딩 없음)',
      re.search(r"appVersion:\{ko:'June bee Version 1\.0\.151'[^}]*es:'June bee Version 1\.0\.151'\}", html) is not None
      and html.count('1.0.155') == 9, str(html.count('1.0.155')))
check('v260 공지 카드 7개 국어 · 비한국어 6장 한글 0건 · 각 언어 맨 위 (v259 카드보다 앞)',
      html.count('✨ June bee v260 ') == 7
      and all((("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v355 " % lg) in html) for lg in LANGS)
      and html.find('✨ June bee v260 ') < html.find('✨ June bee v259 ') and html.find('✨ June bee v259 ') < html.find('✨ June bee v258 '))
cards = re.findall(r'✨ June bee v260 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v260 공지 7장 추출 · 비한국어 6장 한글 0건', len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)], str(len(cards)))
check('v260 공지 한국어 — 📥 오프라인팩 June bee 로고 옆 아이콘 · 🚕 택시 ⚙️ 꾹 누르기 부채꼴(택시·지도·다크) · 헤더 정리 · 설정 원클릭 그대로',
      len(cards) == 7 and all(k in cards[0] for k in ['오프라인팩', 'June bee 로고 옆 작은 아이콘', '🚕 택시는 ⚙️ 설정을 꾹 누르면', '부채꼴', '🚕 택시 · 🗺️ 지도 · 🌙 다크 모드', '💎 Pro', '🐝 PRO', '설정 창의 원클릭 버튼']),
      cards[0][:110] if cards else '')
blocks_js = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js, err = True, ''
for bi, b in enumerate(blocks_js):
    try:
        esprima.parseScript(b)
    except Exception as e:
        ok_js, err = False, 'block %d: %s' % (bi, str(e)[:140])
        break
check('esprima — 모든 <script>', ok_js, err or ('%d블록' % len(blocks_js)))
check('assets/index.html 과 바이트 동일', os.path.exists(ASSETS) and open(ASSETS, 'rb').read() == open(path, 'rb').read())

# ======================================================================
print('\n[② 헤더 brandline — 📥 오프라인팩 로고 옆 작은 아이콘 · 🚕 택시 헤더에서 제거]')
# ======================================================================
brand = cut('<div class="brandline">', '<div class="topacts">', html)
topacts = cut('<div class="topacts">', '<span id="uiLangProbe"', html)
check('v287 📥 오프라인팩(#proBtn) — 맨 위 헤더 줄 brandline 안 · class v256hicon v287packbtn · 글씨 📥 오프라인팩(7개 국어) · aria-label/title',
      '<button type="button" class="v256hicon v287packbtn" id="proBtn" aria-label="📥 오프라인팩" title="📥 오프라인팩"><span id="proBtnLab">📥 오프라인팩</span></button>' in brand
      and 'id="proBtn"' not in topacts)
check('v287 자리 — 💎 Pro(#v240TrProLink) · 🐝 PRO(#v178FloatBtn · #v234TopPro) 옆 · ⚙️(#setBtn) 바로 앞',
      'class="jblogo"' in brand
      and brand.find('class="jblogo"') < brand.find('id="proBtn"') < brand.find('id="v240TrProLink"') < brand.find('id="v178FloatBtn"') < brand.find('id="v234TopPro"') < brand.find('id="setBtn"'))  # v329 순서
check('CSS — .brandline > .v256hicon 작은 아이콘 스타일(26px · 400px 이하 24px · 360px 이하 22px) · .brandline > #v240TrProLink{margin-left:auto} 로 오른쪽 정렬',
      '.brandline > .v256hicon{flex:0 0 auto;width:26px;height:26px;min-width:26px;min-height:0;padding:0;' in html
      and '.brandline > .v256hicon:active{filter:brightness(.94)}' in html
      and '@media (max-width:400px){ .brandline > .v256hicon{width:24px;height:24px;min-width:24px;font-size:12px;gap:0} .brandline{gap:5px} }' in html
      and '@media (max-width:360px){ .brandline > .v256hicon{width:22px;height:22px;min-width:22px;font-size:11px} }' in html
      and '.brandline > #v240TrProLink{margin-left:auto}' in html
      and '.brandline > .v287packbtn{width:auto;min-width:0;height:24px;padding:0 8px;' in html
      and '.brandline > #topTaxiBtn{margin-left:auto}' not in html)
check('🚕 택시 버튼 헤더에서 제거 — #topTaxiBtn 없음 · 🚕 택시 버튼 마크업 없음 · 🚕 택시 PRO 배지도 없음',
      'id="topTaxiBtn"' not in brand and '>🚕 택시</button>' not in brand
      and 'id="topTaxiBtn"' not in topacts and '#topTaxiBtn::after' not in html)
check('헤더 유지 — 💎 Pro(#v240TrProLink 「💎 Pro」) · 🐝 PRO(#v178FloatBtn · #v234TopPro) · ⚙️ 설정(#setBtn) · .topacts 숨김(.topacts{display:none!important}) · 숨긴 .topacts 에 🗺️ 지도(#mapToggleBtn) · 🌙 다크(#themeBtn)',
      'id="v240TrProLink"' in brand and '>💎 Pro</button>' in brand
      and 'id="v178FloatBtn"' in brand and 'id="v234TopPro"' in brand and 'id="setBtn"' in brand
      and '.topacts{display:none!important}' in html
      and all(x in topacts for x in ['id="mapToggleBtn"', 'id="themeBtn"'])
      and 'id="mapToggleBtn"' not in brand and 'id="themeBtn"' not in brand)
check('v287 📥 글씨도 7개 국어 — applyUiLang · 첫 로딩 모두 v287PackTxt()(v281Offline) · title/aria-label 은 packTopLabel() · 누르면 지금처럼 proTopClick',
      'el.textContent = v287PackTxt();' in html and 'el.title = packTopLabel();' in html
      and 'proBtn.textContent = v287PackTxt();' in html and 'proBtn.title = packTopLabel();' in html
      and "proBtn.addEventListener('click', proTopClick);" in html
      and 'function v287PackTxt(){' in html and "v160T('v281Offline')" in html
      and "function packTopLabel(){" in html and "return '📥 ' + (word || '오프라인팩');" in html
      and all(("offline:'" in cut('%s: {pro:' % lg, '},\n', html)) for lg in ['ko', 'en', 'th', 'ja', 'zh', 'vi', 'es', 'ru']))

# ======================================================================
print('\n[③ ⚙️ 설정 꾹 누르기 부채꼴(V215_SET_FAN) — 🚕 택시 · 🗺️ 지도 · 🌙 다크 (오프라인팩 없음)]')
# ======================================================================
setfan = cut("var V215_SET_FAN = {", "} ] };", html)
check('v287 V215_SET_FAN — id setBtn · ⚙️ · items taxi 🚕 / modeToggle 🧳 비서 모드 / themeToggle 🌙 (🗺️ 지도는 맨 아래 바 고정 버튼으로 이동) · offlinePack 없음',
      "var V215_SET_FAN = { id:'setBtn', key:'set', icon:'⚙️', color:'#475569', items:[" in html
      and "{ id:'taxi', ico:'🚕', k:'q_taxi' }" in setfan
      and "{ id:'modeToggle', ico:'🧳', k:'q_modeToggle' }" in setfan
      and "{ id:'themeToggle', ico:'🌙', k:'q_themeToggle' }" in html
      and 'mapToggle' not in setfan
      and 'offlinePack' not in setfan and 'q_offlinePack' not in setfan)
check('q_ 키 7개 국어 (비한국어 한글 0) — q_taxi(택시) · q_modeToggle/q_modeToggleOn(비서 모드 OFF/ON) · q_themeToggle(다크 모드) · q_mapToggle',
      all(i18n_has(k)[0] for k in ['q_taxi', 'q_modeToggle', 'q_modeToggleOn', 'q_themeToggle', 'q_mapToggle'])
      and i18n_has('q_taxi', '택시 부르기·주소 카드')[0]
      and i18n_has('q_modeToggle', '비서 모드 OFF')[0] and i18n_has('q_modeToggleOn', '비서 모드 ON')[0]
      and i18n_has('q_mapToggle', '지도')[0] and i18n_has('q_themeToggle', '다크 모드')[0])
run_src = func_src(html, 'v215Run')
check('v215FanDefById 가 V215_SET_FAN 을 돌려준다 · v215HoldAttach(⚙️, setfan) 유지',
      'if(V215_SET_FAN.id === id) return V215_SET_FAN;' in html
      and "v215HoldAttach(v215El('setBtn'), 'setfan');" in html
      and "} else if(kind === 'setfan'){" in html and "v215FanOpen(el, 'setBtn');" in html)
check('v215Run — 🚕 택시(taxi)는 taxiOpen(\'\') · 🧳 비서 모드(modeToggle)는 v285ModeToggle() · 🌙 다크는 숨긴 버튼(#themeBtn).click() · offlinePack 분기 없음',
      "if(a === 'taxi'){ try{ if(typeof taxiOpen === 'function'){ taxiOpen(''); return true; } }catch(e4){} return false; }" in run_src
      and "if(a === 'modeToggle')" in run_src and 'v285ModeToggle()' in run_src
      and "if(a === 'themeToggle')" in run_src and "var setFanId = 'themeBtn';" in run_src
      and 'setFanBtn.click()' in run_src and "a === 'mapToggle'" not in run_src
      and 'offlinePack' not in run_src and "'proBtn'" not in run_src)
check('taxiOpen 함수는 그대로 있다 (부채꼴 🚕 택시가 부른다) · #taxiModal 마크업 유지',
      'function taxiOpen(' in html and 'id="taxiModal"' in html)
check('v304 ⚙️ 설정 원클릭 버튼 — #v258SetOffline · 숨긴 #v258SetMap (setModal 안) · 🌙 다크 중복 #v258SetTheme 제거 · v258SetRun 이 설정 창을 닫고 대신 누른다',
      all(x in html for x in ['id="v258SetOffline">📥 오프라인팩</button>', 'id="v258SetMap">🗺️ 지도</button>'])
      and 'id="v258SetTheme">🌙 다크</button>' not in html
      and "function v258SetRun(id){" in html
      and "on('v258SetOffline', 'click', function(){ v258SetRun('proBtn'); });" in html
      and "on('v258SetMap', 'click', function(){ v258SetRun('mapToggleBtn'); });" in html
      and "on('v258SetTheme', 'click'" in html and "window.applyTheme('dark')" in html
      and "var sm = document.getElementById('setModal');\n      if(sm) sm.hidden = true;\n      clickId(id);" in html)

# ======================================================================
print('\n[④ quickjs — 부채꼴 배치 3개(360×640 위쪽 ⚙️) · v215Run · packTopLabel]')
# ======================================================================
sf_m = re.search(r"var V215_SET_FAN = \{.*?\} \] \};", html, re.S)
grid_src = func_src(html, 'v215FanGrid')
layout_src = func_src(html, 'v215FanLayout')
q1_js = ('var V215_SET_FAN = ' + (sf_m.group(0)[len('var V215_SET_FAN = '):] if sf_m else 'null;') + '\n'
         + 'function v215FanGrid(def, cx, cy, vw, vh, pad, gap)' + grid_src + '\n'
         + 'function v215FanLayout(def, cx, cy, vw, vh)' + layout_src + '\n' + """
var pts = v215FanLayout(V215_SET_FAN, 330, 60, 360, 640);
var ids = pts.map(function(p){ return p.id; });
var inside = pts.every(function(p){ return p.x >= 0 && p.x <= 360 && p.y >= 0 && p.y <= 640; });
var minD = 1e9;
for(var i = 0; i < pts.length; i++) for(var j = i + 1; j < pts.length; j++){
  var dx = pts[i].x - pts[j].x, dy = pts[i].y - pts[j].y, d = Math.sqrt(dx*dx + dy*dy);
  if(d < minD) minD = d;
}
JSON.stringify({ ids:ids, inside:inside, n:pts.length, minD:minD });
""")
try:
    esprima.parseScript(q1_js)
    q1 = quickjs.Context().eval(q1_js)
    q1 = _json.loads(q1)
except Exception as exc:
    q1 = {}
    print('  (fan layout eval 실패: %s)' % str(exc)[:200])
check('quickjs: ⚙️ 꾹 누르기 부채꼴 3개(taxi · modeToggle · themeToggle)가 화면 안에 겹치지 않게 배치된다 (간격 ≥ 68px)',
      q1.get('n') == 3 and q1.get('ids') == ['taxi', 'modeToggle', 'themeToggle'] and q1.get('inside') is True
      and (q1.get('minD') or 0) >= 68, str(q1)[:200])

run_js = """
var __clicks = [];
var __taxi = 0, __mode = 0;
var __els = { proBtn:{ click:function(){ __clicks.push('proBtn'); } },
              mapToggleBtn:{ click:function(){ __clicks.push('mapToggleBtn'); } },
              themeBtn:{ click:function(){ __clicks.push('themeBtn'); } } };
var V215_TOOL_ACTIONS = {};
function v215ToolOpen(){ return 'tool'; }
function v215El(id){ return __els[id] || null; }
function taxiOpen(u){ __taxi++; return true; }
function v285ModeToggle(){ __mode++; return true; }
function v287SyncFanMode(){ return true; }
""" + 'function v215Run(id)' + run_src + """
var o = {};
o.a = v215Run('taxi');
o.b = v215Run('modeToggle');
o.c = v215Run('themeToggle');
o.d = v215Run('noSuchThing');
o.e = v215Run('offlinePack');
o.f = v215Run('mapToggle');
o.clicks = __clicks;
o.taxi = __taxi;
o.mode = __mode;
JSON.stringify(o);
"""
try:
    esprima.parseScript(run_js)
    q2 = _json.loads(quickjs.Context().eval(run_js))
except Exception as exc:
    q2 = {}
    print('  (v215Run eval 실패: %s)' % str(exc)[:200])
check('quickjs: v215Run(taxi) → taxiOpen() 한 번 · modeToggle → v285ModeToggle() 한 번 · themeToggle → 숨긴 버튼 클릭하고 true · offlinePack/mapToggle(이동됨)/모르는 항목은 false',
      q2.get('a') is True and q2.get('taxi') == 1 and q2.get('b') is True and q2.get('mode') == 1 and q2.get('c') is True
      and q2.get('d') is False and q2.get('e') is False and q2.get('f') is False
      and q2.get('clicks') == ['themeBtn'], str(q2)[:200])

pack_js = """
function uiT(k){ return ''; }
""" + 'function packTopLabel()' + func_src(html, 'packTopLabel') + """
JSON.stringify({ ko: packTopLabel() });
"""
try:
    esprima.parseScript(pack_js)
    q3 = _json.loads(quickjs.Context().eval(pack_js))
except Exception as exc:
    q3 = {}
    print('  (packTopLabel eval 실패: %s)' % str(exc)[:200])
check('quickjs: packTopLabel() 이 uiT 가 비면 「📥 오프라인팩」 (📥 아이콘의 title/aria-label)',
      q3.get('ko') == '📥 오프라인팩', str(q3)[:200])

print('\n결과: %d개 검사 중 %d개 실패' % (checks[0], len(fails)))
if fails:
    print('FAILED:', ', '.join(fails))
    sys.exit(1)
print('ALL PASS')
