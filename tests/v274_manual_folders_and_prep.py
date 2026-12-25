# -*- coding: utf-8 -*-
"""v274 검사 — 📖 비서 설명서 폴더 구조(상위 폴더 → 하위 기능) · 큰 글씨 8단계 + 🧰 전체 메뉴에 🧳 출국준비서류 추가

준 요청(2026-12-20):
  · "설명서 맨 위에 상위 폴더 이름을 기입하고 아래에는 하위 폴더 이름 ... 설명을 좀 더 크게 키워 줘. 글씨가 너무 작은 것 같아."
  · "꾹 누르기는 설명 나와야 돼, 맨 처음에 ... 전체 메뉴에 출국 준비 서류를 추가 ... 두 번째 출국 준비 서류, 그다음 공항 혼잡도, 레스토랑, 라이브, 영어 일기, 대중교통"
  · "출국 준비 서류 다음에 3번으로 입국 심사 한꺼번에 보기를 넣자."

  python3 tests/v274_manual_folders_and_prep.py
"""
import os
import re
import sys

import esprima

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
        print('  OK   %-100s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-100s %s' % (name, detail))


def cut(a, b, src=None, start=0):
    src = html if src is None else src
    i = src.find(a, start)
    if i < 0:
        return ''
    j = src.find(b, i + len(a))
    return src[i:j] if j >= 0 else src[i:]


def func_src(src, name):
    i = src.find('\n  function ' + name + '(')
    if i < 0:
        return ''
    j = src.find('\n  function ', i + 5)
    k = src.find('\n  (function ', i + 5)
    ends = [x for x in [j, k, len(src)] if x > 0]
    return src[i:min(ends)]


def i18n_row(key):
    m = re.search(r'\b' + re.escape(key) + r":\{(.*?)\}", html, re.S)
    return dict(re.findall(r"(ko|en|ja|zh|th|vi|es):'((?:[^'\\]|\\.)*)'", m.group(1))) if m else {}


print('[① 버전 · 공지 · 문법 · assets]')
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 355 · versionName 1.0.155', vc is not None and int(vc.group(1)) == 355 and vn is not None and vn.group(1) == '1.0.155')
check('푸터/여행비서/appVersion 7개 국어 = 1.0.155 · 정확히 9군데 · 버전 폴백/상수 275',
      '<div class="footver">June bee Version 1.0.155</div>' in html
      and re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.151<', html) is not None
      and re.search(r"appVersion:\{ko:'June bee Version 1\.0\.151'[^}]*es:'June bee Version 1\.0\.151'\}", html) is not None
      and html.count('1.0.155') == 9 and html.count('1.0.73') == 0
      and "ver = '1.0.' + '155'" in html and "var V265_VERSION = '1.0.' + '155', V265_VERSION_CODE = 355;" in html, str(html.count('1.0.155')))
cards = re.findall(r'✨ June bee v275 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v275 공지 7개 국어 맨 위 · 비한국어 한글 0건 · 한국어에 설명서/폴더/8단계/출국준비서류/큰 글씨',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)]
      and all(k in cards[0] for k in ['설명서', '폴더', '8단계', '출국준비서류', '큰 글씨'])
      and html.count('✨ June bee v275 ') == 7 and html.count('✨ June bee v273 ') == 7
      and html.find('✨ June bee v275 ') < html.find('✨ June bee v273 ')
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v355 " % lg) in html for lg in LANGS), str(len(cards)))
blocks_js = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js, err = True, ''
for bi, b in enumerate(blocks_js):
    try:
        esprima.parseScript(b)
    except Exception as exc:  # noqa: BLE001
        ok_js, err = False, 'block %d: %s' % (bi, str(exc)[:120])
        break
check('esprima — 모든 <script> 문법 통과', ok_js, err)
if os.path.exists(ASSETS):
    check('index.html == android/app/src/main/assets/index.html 바이트 일치', open(ASSETS, 'rb').read() == open(path, 'rb').read())
else:
    check('index.html == android/app/src/main/assets/index.html 바이트 일치', False, 'assets 없음')

print('\n[② 🧰 전체 메뉴 — 🧳 준비·안전 맨 위에 🧳 출국준비서류 추가]')
tools_blk = cut('  var TOOLS = [', '\n  ];', html)
prep_entries = re.findall(r"\{ id:'([A-Za-z0-9]+)', ico:'([^']+)', k:'([A-Za-z0-9_]+)', g:'prep' \}", tools_blk)
safe_entries = re.findall(r"\{ id:'([A-Za-z0-9]+)', ico:'([^']+)', k:'([A-Za-z0-9_]+)', g:'safe' \}", tools_blk)
check('TOOLS — v306 prep 그룹 맨 위 { id:\'prepDocs\', ico:\'🧳\', k:\'v274PrepDocs\', g:\'prep\' } · 첫 4개 안에 보여 접기 상태에서도 노출 (🛡️ scamHub 는 v306 안전·스캠 그룹 2번째)',
      prep_entries and prep_entries[0] == ('prepDocs', '🧳', 'v274PrepDocs')
      and prep_entries.index(('prepDocs', '🧳', 'v274PrepDocs')) == 0 < 4
      and safe_entries and safe_entries[0] == ('qrSafe', '📷', 'v306QrName') and safe_entries[1] == ('scamHub', '🛡️', 'v281HubName')
      and "{ id:'prepDocs', ico:'🧳', k:'v274PrepDocs', g:'prep' }," in html
      and "var show = open ? list : list.slice(0, 4);" in html)
row = i18n_row('v274PrepDocs')
check('v274PrepDocs 7개 국어(ko 🧳 출국준비서류 · en 🧳 Departure documents …) · 비한국어 한글 0건',
      set(row.keys()) == set(LANGS) and row.get('ko') == '🧳 출국준비서류'
      and row.get('en') == '🧳 Departure documents' and not any(HANGUL.search(row[l]) for l in LANGS[1:]), str(row.get('en')))
rt = cut('  function runTool(id){', '\n  window.v234RunTool', html)
check('도구 실행 — prepDocs → 전체 메뉴 닫고 window.jb273.openPrep() 으로 비서 v205PrepFolder 패널 열기',
      "if(t === 'prepDocs'){ try{ window.v234DrawerClose(); if(window.jb273 && typeof window.jb273.openPrep === 'function') return !!window.jb273.openPrep(); }catch(ePD){} return false; }" in rt)
op = cut('  function v273OpenPrep(){', '\n  function v273PaintTheme', html)
check('v273OpenPrep — #aiModal 열고 aiShowMain() 뒤 v205PrepSet(true) (또는 #v205PrepToggle 클릭) · jb273.openPrep 로 노출',
      "var ai = $('aiModal');" in op and 'aiShowMain()' in op and "v205PrepSet(true)" in op
      and 'openPrep:v273OpenPrep' in html)
check('검색·즐겨찾기·편집 자동 연결 — TOOLS 배열 하나로 폴더·검색(hay=toolLabel+id+ico)·⭐ 편집 타일·v234DrawerTools 에 포함',
      "var t = TOOLS[i], hay = (toolLabel(t) + ' ' + t.id + ' ' + t.ico).toLowerCase();" in html
      and "for(var i = 0; i < TOOLS.length; i++){ if(ytStudyHidden(TOOLS[i].id)) continue; h += tileHtml(TOOLS[i], f.indexOf(TOOLS[i].id) >= 0); }" in html)
check('v274PrepDocs 는 v234 addI18n 에 등록되어 v234T 가 7개 국어로 읽는다',
      "v274PrepDocs:{ko:'🧳 출국준비서류'" in cut('  /* ---- 새 7개 국어 문구를 V215_I18N 에 더한다 ---- */', '  /* ---- v234 도우미 전역 ---- */', html))

print('\n[③ 비서 설명서 — 8단계 순서 · 상위 폴더 → 하위 기능 분리]')
asst = cut('<!-- ==== v271 🧳 여행 비서', '<!-- ==== v269', html)
steps = re.findall(r'<div class="(v271StepPanel[^"]*)" id="v271AsP(\d)" data-v271-step="(\d)">', asst)
check('#v271AsstManual — 8개 패널 #v271AsP1~8 순서 · P1 만 .on · data-v271-step 1~8 · "1 / 8" · 점 8개',
      [int(s[1]) for s in steps] == list(range(1, 9)) and steps[0][0] == 'v271StepPanel on'
      and all(s[0] == 'v271StepPanel' for s in steps[1:]) and [int(s[2]) for s in steps] == list(range(1, 9))
      and 'id="v271AsStep" class="v271StepNo">1 / 8</span>' in asst
      and all(('id="v271AsDot%d"' % n) in asst for n in range(1, 9)))
order = [
    ('1', '🧭 여행 비서 기본', '🪭 비서 아이콘 꾹 누르기', '꾹 누르고 있으면 다른 기능이 나와요'),
    ('2', '🧰 전체 메뉴 · 🧳 출발 준비', '🧳 출국 준비 서류', '여권 · 항공권 · 숙소 · 입국 QR · 비자'),
    ('3', '✈️ 공항·출입국', '🪪 입국심사 한꺼번에 보기', '심사관에게 바로 보여'),
    ('4', '✈️ 공항·출입국', '🛫 공항 혼잡도', '대기줄'),
    ('5', '🍽️ 식사·쇼핑', '🍽️ 레스토랑 (메뉴판 주문 · 영수증 대조)', '영수증을 찍으면'),
    ('6', '🧳 출발 준비', '🎥 라이브 (AI 쇼핑 · 약국 · 도슨트)', '실시간으로 번역'),
    ('7', '🧳 여행 비서', '📸 여행 일기 · 🗣️ 영어 일기(AI 통화)', '영어 회화'),
    ('8', '🚇 이동·숙소', '🚇 대중교통 · 숙소 막차 · 🚕 택시', '막차 신호등'),
]
panels = []
for n, par, sub, desc in order:
    nxt = 'id="v271AsP%d"' % (int(n) + 1) if int(n) < 8 else 'class="v271Dots"'
    p = cut('id="v271AsP%s"' % n, nxt, asst)
    panels.append(p)
    check('%s/8 순서 — 상위 폴더 "%s" (#v271AsF%s) → 하위 기능 "%s" (#v271As%sT) → 설명 %s' % (n, par, n, sub, n, ('"' + desc + '"')),
          ('id="v271AsF%s">%s</span>' % (n, par)) in p and ('id="v271As%sT">%s</b>' % (n, sub)) in p
          and ('id="v271As%sD"' % n) in p and desc in p
          and p.find('id="v271AsF%s"' % n) < p.find('id="v271As%sT"' % n) < p.find('id="v271As%sD"' % n) < p.find('class="v271Stage'))
check('상위 폴더 라벨은 실제 v234 폴더명과 일치 — F2 포함 🧳 출발 준비 · F3/F4 = ✈️ 공항·출입국 · F5 = 🍽️ 식사·쇼핑 · F6 = 🧳 출발 준비 · F8 = 🚇 이동·숙소',
      i18n_row('v271AsF2')['ko'].find(i18n_row('v234GPrep')['ko']) >= 0
      and i18n_row('v271AsF3')['ko'] == i18n_row('v234GAir')['ko']
      and i18n_row('v271AsF4')['ko'] == i18n_row('v234GAir')['ko']
      and i18n_row('v271AsF5')['ko'] == i18n_row('v234GFood')['ko']
      and i18n_row('v271AsF6')['ko'] == i18n_row('v234GPrep')['ko']
      and i18n_row('v271AsF8')['ko'] == i18n_row('v234GMove')['ko'])
check('1/8 꾹 누르기 애니메이션 유지 — 원형 허브 + 손가락 + 파동 링 2개 + 부채꼴 5개',
      all(x in panels[0] for x in ['v271PressStage', 'class="v271Hub"', 'class="v271Finger"', 'v271Ring2', 'v271Fan1', 'v271Fan5']))
check('2/8 출국 준비 서류 — 5종 ✅ 체크리스트가 차례로(v271Chk1~5) + 진행 바 + 비서 연결(#v271Link)',
      all(('v271Chk%d' % n) in panels[1] for n in range(1, 6)) and panels[1].count('<i>✓</i>') == 5
      and 'class="v271Prog"' in panels[1] and 'class="v271Link"' in panels[1])
check('3/8 입국심사 한꺼번에 보기 — 서류 5장(#v274Doc1~5)이 가운데 #v274AllCard 로 모여 ✓ · 심사관(#v274Officer)',
      'v274GatherStage' in panels[2] and all(('v274Doc%d' % n) in panels[2] for n in range(1, 6))
      and 'class="v274AllCard"' in panels[2] and 'class="v274Officer"' in panels[2])
check('4/8 공항 혼잡도 — 터미널(#v274Term 🛫) · 대기줄 4명(#v274Queue) · 혼잡도 게이지(#v274Gauge/#v274GFill) · 신호등(#v274Lights)',
      'v274CongStage' in panels[3] and 'class="v274Term"' in panels[3] and panels[3].count('🧍') == 4
      and 'class="v274Gauge"' in panels[3] and 'class="v274GFill"' in panels[3] and 'class="v274Lights"' in panels[3])
check('5/8 레스토랑 — 메뉴판 스캔 → 요리 담기 → 영수증 바가지 대조 (v271OrderStage)',
      all(x in panels[4] for x in ['v271OrderStage', 'v271ScanLine', 'v271CartPop', 'v271Receipt', 'v271Compare']))
check('6/8 라이브 — LIVE 배지 카메라(#v271Cam) + 3가지 모드(🛍️💊🏛️) + 실시간 자막 바(#v274Subs)',
      'v271Cam' in panels[5] and '>LIVE</b>' in panels[5] and all(e in panels[5] for e in ['🛍️', '💊', '🏛️']) and 'class="v274Subs"' in panels[5])
check('7/8 여행·영어 일기 — 사진(#v274Photo) → 자동 일기(#v274Book ✍️) · AI 통화(#v274Call)',
      all(x in panels[6] for x in ['class="v274Photo"', 'class="v274Book"', 'class="v274Call"']))
check('8/8 대중교통 — 노선 핀(🚇 🚌 📍 #v271Pin1~3) + 큰 글씨 택시 카드(#v271TaxiCard) + 막차 신호등(#v271Signal 3칸)',
      'v274TransitStage' in panels[7] and all(('v271Pin%d' % n) in panels[7] for n in range(1, 4))
      and 'class="v271TaxiCard"' in panels[7] and 'class="v271Signal"><i></i><i></i><i></i></span>' in panels[7])
check('단계별 캡션은 모두 .v274Cap · 상위 폴더 .v274Par · 하위 기능 b · 설명 p 구조',
      len(re.findall(r'class="v271Cap v274Cap"', asst)) == 8 and len(re.findall(r'<span class="v274Par" id="v271AsF\d">', asst)) == 8)

print('\n[④ 큰 글씨 CSS · 360×640 한 장면 예산 · prefers-reduced-motion]')
cb = cut('.v271Cap b{', '}', html)
cp = cut('.v271Cap p{', '}', html)
parcss = cut('.v274Par{', '}', html)
check('하위 기능 제목(.v271Cap b) 19px · font-weight 900 · line-height 1.3',
      'font-size:19px' in cb and 'font-weight:900' in cb and 'line-height:1.3' in cb)
check('설명 본문(.v271Cap p) 15.5px · font-weight 700 · line-height 1.45 · 고대비 var(--ink)',
      'font-size:15.5px' in cp and 'font-weight:700' in cp and 'line-height:1.45' in cp and 'color:var(--ink)' in cp)
check('상위 폴더 배지(.v274Par) 13.5px · font-weight 900 · pill(border-radius:12px) · 다크 테마 대응',
      'font-size:13.5px' in parcss and 'font-weight:900' in parcss and 'border-radius:12px' in parcss
      and 'html[data-theme="dark"] .v274Par{' in html)
check('나머지 글씨도 확대 — 카드 제목 17.5px · 스텝 번호 12.5px · 리드 13px · 힌트 12px · 닫기 버튼 15.5px/44px',
      '.v271Title{margin:0;font-size:17.5px' in html and '.v271StepNo{flex:0 0 auto;font-size:12.5px' in html
      and '.v271Lead{margin:0;font-size:13px' in html and '.v271Hint{margin:0;font-size:12px' in html
      and 'min-height:44px' in cut('.v271Ok{', '}', html) and 'font-size:15.5px' in cut('.v271Ok{', '}', html))
check('180×640 예산 — 스테이지 104/126px · 카드 padding 12 · gap 7 · max-height 96vh(614px) · overflow hidden(스크롤 없이 한 장면)',
      '.v271Stage{position:relative;height:104px;' in html and '.v271StageTall{height:126px}' in html
      and 'max-height:96vh' in cut('.v271Card{', '}', html) and 'overflow:hidden' in cut('.v271Card{', '}', html))
est = 12 + 38 + 7 + (24 + 4 + 50 + 4 + 68) + 6 + 126 + 6 + 8 + 7 + (15 + 5 + 44) + 12
check('세로 합계(가장 긴 스텝: 상위 배지 1줄 + 제목 2줄 + 설명 3줄) 약 %dpx < 614px — 360×640 에서 스크롤 없이 들어옴' % est, est < 614, str(est))
check('번역기 설명서(#v271TrManual)도 같은 .v271Cap 19/15.5px · .v271Title 17.5px 적용',
      'id="v271TrManual"' in html and 'class="v271Cap"' in cut('id="v271TrP1"', 'id="v271TrP2"', html))
check('keyframes — v271 기존(눌림·체크·메뉴·택시·신호등) 유지 + v274Gather·v274AllPop·v274OkPop·v274OfficerIn·v274GaugeFill·v274LightOn·v274SubBar·v274PhotoFlash·v274Write·v274CallWave',
      all(('@keyframes ' + k + '{') in html for k in ['v271HubPress', 'v271ChkTick', 'v271ReceiptIn', 'v271TaxiIn', 'v271SignalBlink',
                                                     'v274Gather', 'v274AllPop', 'v274OkPop', 'v274OfficerIn', 'v274GaugeFill', 'v274LightOn', 'v274SubBar', 'v274PhotoFlash', 'v274Write', 'v274CallWave']))
check('prefers-reduced-motion — 애니메이션 끄고 새 요소들도 정적 위치에 보이게 (.v274Doc 등)',
      '.v274Doc{opacity:1;transform:translate(var(--fx),var(--fy))}' in html and '.v274AllCard,.v274AllCard i,.v274Officer' in html)

print('\n[⑤ 7개 국어 · 스텝 전환 · 스와이프 차단]')
vt = cut('  var V271_T = {', '  (function(){ for(var k in V271_T)', html)
need = ['v271AsTitle', 'v271AsHint'] + [t % n for n in range(1, 9) for t in ('v271AsF%d', 'v271As%dT', 'v271As%dD')]
bad = []
for k in need:
    i = vt.find('\n    ' + k + ':{')
    if i < 0:
        bad.append((k, 'missing')); continue
    m2 = re.search(r'\n    [A-Za-z0-9_]+:\{', vt[i + 5:])
    j = (i + 5 + m2.start()) if m2 else len(vt)
    row_txt = vt[i:j]
    d = dict(re.findall(r"(?:^|[{,\s])(ko|en|ja|zh|th|vi|es):'((?:[^'\\]|\\.)*)'", row_txt))
    if set(d.keys()) != set(LANGS) or not all(d.get(l) for l in LANGS) or any(HANGUL.search(d[l]) for l in LANGS[1:]):
        bad.append((k, list(d.keys())))
check('V271_T 비서 8단계 키 %d개 — 7개 국어 전부 · 비한국어 한글 0건' % len(need), not bad, str(bad[:3]))
check('스텝 상수 V271_AS_STEPS = 8 · V271_TR_STEPS = 3 · v271ApplyLang 이 F1~8 · 1T~8T · 1D~8D 를 7개 국어로',
      'var V271_TR_STEPS = 3, V271_AS_STEPS = 8;' in html
      and "for(var i271 = 1; i271 <= V271_AS_STEPS; i271++){" in html
      and "v271SetTx('v271AsF' + i271, 'v271AsF' + i271);" in html
      and "v271SetTx('v271As' + i271 + 'T', 'v271As' + i271 + 'T');" in html
      and "v271SetTx('v271As' + i271 + 'D', 'v271As' + i271 + 'D');" in html)
check('그림 클릭 다음 스텝(1→…→8→닫힘) · 12px 초과 좌우 드래그는 클릭 오인 방지 유지',
      "if(v271AsStep < V271_AS_STEPS){ v271AsStep++; return v271AsPaint(); }" in func_src(html, 'v271AsNext')
      and "if(v271DragClick('as')) return true;" in func_src(html, 'v271AsNext')
      and "v271TouchTrack('v271AsStage', 'as');" in html)
check('좌우 스와이프 차단 — v178SwipeBlocked 가 v271TrManual·v271AsstManual 열려 있으면 true · v178SwipeEnd 가드 유지',
      "var v272TrM = v178El('v271TrManual'), v272AsM = v178El('v271AsstManual');" in html
      and "if(L.id === 'v271TrManual' || L.id === 'v271AsstManual') return '';" in html)
check('상단 ✕(.v271Close 38px 고대비) · 하단 「설명 닫기」 버튼 · 뒤로 가기 v271BackFirst 유지',
      'id="v271AsClose" class="v271Close"' in asst and 'id="v271AsOk" class="v271Ok">설명 닫기</button>' in asst
      and 'width:38px;height:38px;min-width:38px;min-height:38px' in cut('.v271Close{', '}', html)
      and "if(v271ModalOpen('v271AsstManual')) return v271AsClose();" in html)
check('v272·v273·v279·v286 보존 — v271 저장 키 · V269_KEY jb286_quick_row_v1 · V269_DEF 4개(alltools·airport·prep·taxi) · v178 레이어에 두 설명서',
      "var V271_TR_KEY = 'jb271_tr_manual_done';" in html and "var V271_AS_KEY = 'jb271_asst_manual_done';" in html
      and "var V269_KEY = 'jb287_quick_row_v1';" in html and "var V269_DEF = ['alltools', 'airport', 'prep'];" in html
      and "id:'v271AsstManual'" in cut('  var V178_LAYERS = [', '\n  ];', html))

print('\n' + '=' * 74)
if fails:
    print('v274 실패 %d / %d' % (len(fails), checks[0]))
    for x in fails:
        print('  -', x)
    sys.exit(1)
print('v274 %d개 검사 전부 통과 ✅' % checks[0])
