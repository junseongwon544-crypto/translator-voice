# -*- coding: utf-8 -*-
"""v273 검사 — 🧩 하단 바 한 줄 통합 · 2일 삐꼼 힌트 · 설정 퀵 메뉴 & 밝은/다크 모드

준 요청(2026-12-20):
  · "하단 바를 한 줄로 통합하고 더 얇게 · 비서 아이콘 모양 그대로 작게"
  · "📷 카메라(고정) + 🧰 전체 메뉴 · 🛫 공항 혼잡도 · 🧳 출국준비서류 기본 3개 · 최대 3개 · ＋ 추가 · 꾹 눌러 끌어내면 삭제"
  · "처음 2일 동안 ⚙️ 삐꼼 힌트 · 비서 대표 아이콘 삐꼼 힌트"
  · "설정 창 맨 위 🚕 택시 · 🗺️ 지도 · 🌙 다크 + 「⚙️ 꾹 누르면 메뉴가 있어요」 + ☀️ 밝은 모드 / 🌙 다크 모드 (기본 밝은 모드)"

  python3 tests/v273_bottom_bar_and_hints.py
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


print('[① 버전 · 공지 · 문법 · assets]')
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 285 · versionName 1.0.85', vc is not None and int(vc.group(1)) == 285 and vn is not None and vn.group(1) == '1.0.85')
check('푸터/여행비서/appVersion 7개 국어 = 1.0.85 · 정확히 9군데 · 1.0.72 잔존 0',
      '<div class="footver">June bee Version 1.0.85</div>' in html
      and re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.85<', html) is not None
      and re.search(r"appVersion:\{ko:'June bee Version 1\.0\.85'[^}]*es:'June bee Version 1\.0\.85'\}", html) is not None
      and html.count('1.0.85') == 9 and html.count('1.0.72') == 0, str(html.count('1.0.85')))
check('버전 폴백 1.0.85 · V265_VERSION 1.0.85 / versionCode 285',
      "ver = '1.0.' + '85'" in html and "var V265_VERSION = '1.0.' + '85', V265_VERSION_CODE = 285;" in html)
cards = re.findall(r'✨ June bee v273 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v273 공지 7개 국어 · 비한국어 한글 0건 · 한국어에 한 줄/카메라/바로가기/최대 3개/꾹 누르면 메뉴가 있어요/밝은 모드',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)]
      and all(k in cards[0] for k in ['한 줄', '카메라', '바로가기', '최대 3개', '꾹 누르면 메뉴가 있어요', '밝은 모드']), str(len(cards)))
check('v275 공지가 각 언어 맨 위 (그 아래 v274·v273·v272·v271) · 7개 국어 모두',
      html.count('✨ June bee v275 ') == 7 and html.count('✨ June bee v274 ') == 7 and html.count('✨ June bee v273 ') == 7 and html.count('✨ June bee v272 ') == 7 and html.count('✨ June bee v271 ') == 7
      and html.find('✨ June bee v275 ') < html.find('✨ June bee v274 ') < html.find('✨ June bee v273 ') < html.find('✨ June bee v272 ') < html.find('✨ June bee v271 ')
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">🍽️ June bee v285 " % lg) in html for lg in LANGS))
check('v272 보존 — 설명서 좌우 스와이프 차단(v178SwipeBlocked · v271TrManual·v271AsstManual) · .v271Close 38px 고대비',
      'v272TrM' in html and 'v272AsM' in html and '.v271Close{' in html and "html[data-theme=\"dark\"] .v271Close{background:#FF7B32" in html)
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

print('\n[② 하단 바 한 줄 통합 · 크기 · 비서 모양 아이콘 · 카메라 폴더 고정]')
bar = cut('<div class="btools" id="bottomToolsBar">', '<div class="toolmodal" id="padModal"', html)
v273css = cut('/* ==== v273', '/* ==== /v273 ==== */', html)
check('#bottomToolsBar 한 줄 안에 #v269CamBar · #v269CamBtn · #v269CamFolder(4개 항목) · #v269QuickRow 통합 · 각 1개씩',
      all(x in bar for x in ['id="v269CamBar"', 'id="v269CamBtn"', 'id="v269CamFolder"', 'id="v269CamItem"', 'id="v269AlbumItem"',
                             'id="v269PadItem"', 'id="v269RecItem"', 'id="v269QuickRow"'])
      and bar.find('id="v269CamBar"') < bar.find('id="v269CamBtn"') < bar.find('id="v269CamFolder"') < bar.find('id="v269CamItem"')
      and bar.find('id="v269CamItem"') < bar.find('id="v269AlbumItem"') < bar.find('id="v269PadItem"') < bar.find('id="v269RecItem"') < bar.find('id="v269QuickRow"')
      and html.count('id="v269CamBar"') == 1 and html.count('id="v269QuickRow"') == 1 and html.count('id="v269CamBtn"') == 1,
      str((html.count('id="v269CamBar"'), html.count('id="v269QuickRow"'))))
v269_items_blk = cut('var V269_ITEMS = [', '];', html)
check('왼쪽 고정 📷 카메라 토글은 비서 모양 아이콘(.v269qbtn .v269qico.v273i-cam) · 삭제 불가(기본 배열·후보·드래그 대상에 없음)',
      '<button type="button" class="v269qbtn v273camfixed" id="v269CamBtn" aria-expanded="false" aria-controls="v269CamFolder"' in bar
      and '<span class="v269qico v273i-cam" aria-hidden="true">📷</span>' in bar
      and "id:'cam'" not in v269_items_blk and "id:'album'" not in v269_items_blk
      and 'V269_DEF' not in cut('id="v269QuickRow"', 'id="camHandle"', bar))
check('하위 폴더 = 📷 카메라 번역 · 🖼️ 앨범 번역 · ✏️ 낙서장 · 🎙️ 녹음기 그대로 + clickId(camHandle · v178AlbumBtn · padHandle · recHandle) 후 닫힘',
      all(t in bar for t in ['>📷 카메라 번역</button>', '>🖼️ 앨범 번역</button>', '>✏️ 낙서장</button>', '>🎙️ 녹음기</button>'])
      and "item('v269CamItem', 'camHandle');" in html and "item('v269AlbumItem', 'v178AlbumBtn');" in html
      and "item('v269PadItem', 'padHandle');" in html and "item('v269RecItem', 'recHandle');" in html
      and 'clickId(target); close();' in html)
fold = cut('#v269CamFolder{', '}', v273css)
check('옆으로 펼쳐짐 — #v269CamFolder max-width 0 → .on 260px · opacity · transition max-width .3s · flex:0 0 auto',
      'max-width:0' in fold and 'overflow:hidden' in fold and 'transition:max-width .3s' in fold
      and '#v269CamFolder.on{max-width:260px;opacity:1;margin-left:0}' in html
      and '#v269CamFolder .btbtn{flex:0 0 auto;min-height:38px;padding:4px 8px;font-size:11.5px;' in html
      and "btn.setAttribute('aria-expanded', on ? 'true' : 'false');" in html)
check('펼치면 옆 바로가기 접기 — #bottomToolsBar.v273camopen #v269QuickRow · v269CamWire syncBar(on/off) · 바깥 클릭 닫기 유지',
      '#bottomToolsBar.v273camopen #v269QuickRow{max-width:0;opacity:0;visibility:hidden;pointer-events:none;margin-left:-2px}' in html
      and "function syncBar(on){" in html and 'syncBar(on);' in html and 'syncBar(false);' in html
      and "document.addEventListener('click', function(ev){" in html)
check('예전 버튼 호환 DOM 유지 + 숨김 — #camHandle · #padHandle · #recHandle · #v234DrawerBtn (위젯/기존 JS 클릭 경로)',
      all(x in bar for x in ['id="camHandle"', 'id="padHandle"', 'id="recHandle"', 'id="v234DrawerBtn"'])
      and '#camHandle,#padHandle,#recHandle{display:none !important}' in html
      and '#bottomToolsBar #v234DrawerBtn{display:none!important}' in html
      and bar.find('id="recHandle"') < bar.find('id="v234DrawerBtn"'))
check('한 줄 더 얇게 — .btools min-height 30px(+safe) · padding 1px · gap 4px · justify-content:flex-start · .btgrip 숨김',
      '.btools{padding:1px 8px calc(1px + env(safe-area-inset-bottom));gap:4px;min-height:calc(30px + env(safe-area-inset-bottom));justify-content:flex-start}' in html
      and '.btools .btgrip{display:none}' in html)
qbtn = cut('.v269qbtn{', '}', v273css)
qico = cut('.v269qbtn .v269qico{', '}', v273css)
check('비서 아이콘 모양 그대로 · v276 확대 — .v269qbtn 46px · .v269qico 42px 원(border-radius:50%) · 21px · radial-gradient(테두리·그림자)',
      'width:46px;height:46px' in qbtn and 'width:42px;height:42px' in qico and 'border-radius:50%' in qico and 'font-size:21px' in qico
      and 'background:radial-gradient(circle at 32% 26%,var(--v273c1' in qico and 'box-shadow:0 2px 5px' in qico
      and 'border:1.5px solid var(--v273b' in qico)
check('컬러 그라데이션(비서와 같은 색) — alltools 🟠 · airport 🔵 · prep 🌐 · cam 🟠 + 다크 테마 변형 존재',
      '.v269qico.v273i-alltools{--v273c1:#fff7ed;--v273c2:#fed7aa;--v273c3:#ea580c;--v273b:#ea580c}' in html
      and '.v269qico.v273i-airport{--v273c1:#eff6ff;--v273c2:#bfdbfe;--v273c3:#2563eb;--v273b:#2563eb}' in html
      and '.v269qico.v273i-prep{--v273c1:#f0f9ff;--v273c2:#bae6fd;--v273c3:#0284c7;--v273b:#0284c7}' in html
      and all(('html[data-theme="dark"] .v269qico.v273i-' + i + '{') in html for i in ['cam', 'alltools', 'airport', 'prep'])
      and 'html[data-theme="dark"] .v269qico{box-shadow:0 2px 5px rgba(0,0,0,.42)' in html)
check('낙서장 위로 밀기(padUpBegin) — 바로가기·카메라 폴더 위에서 시작하면 무시(꾹 눌러 끌어내다 낙서장이 열리지 않게)',
      "v159InEl(ev.target, 'v269QuickRow') || v159InEl(ev.target, 'v269CamBtn') || v159InEl(ev.target, 'v269CamFolder')" in func_src(html, 'padUpBegin'))
check('고르기 창 타일 아이콘도 비서 모양 원형 그라데이션(.v269ptile .v269qico[class*="v273i-"]) · ＋ dashed 원형 · 꾹 누름/끌기 표시 그대로',
      '.v269ptile .v269qico[class*="v273i-"]{width:40px;height:40px;font-size:19px;box-shadow:none}' in html
      and '.v269qico[class*="v273i-"]{display:flex;align-items:center;justify-content:center;width:42px;height:42px;border-radius:50%;border:1.5px solid var(--v273b,#d7d3c8);font-size:21px;' in html
      and '#v269AddBtn .v269qico{border:1.5px dashed var(--line);background:transparent;' in html
      and '.v269qbtn.v269arm .v269qico{transform:scale(1.12);' in html and '.v269qbtn.v269dragging .v269qico{' in html)

print('\n[③ 바로가기 5개(v279 6칸) — 기본 전체 메뉴·공항 혼잡도·출국준비서류·택시·환율 · 최대 5개 · ＋/− · prep 연결]')
check('V269_KEY jb279_quick_row_v1 · V269_MAX 5 · 기본 [alltools, airport, prep, taxi, fx] · 저장 키 분리',
      "var V269_KEY = 'jb279_quick_row_v1';" in html and 'var V269_MAX = 5;' in html
      and "var V269_DEF = ['alltools', 'airport', 'prep', 'taxi', 'fx'];" in html and 'jb269_quick_row_v1' not in html)
items = re.findall(r"\{ id:'(\w+)',\s+ico:'([^']+)',\s+k:'(\w+)'", cut('var V269_ITEMS = [', '];', html))
check('후보 13개 — alltools·airport·prep·live·diary·call·viewer·transit·taxi·fx·sos·nearby·michelin (cam·album 은 고정 폴더로 제외)',
      len(items) == 13 and [x[0] for x in items] == ['alltools', 'airport', 'prep', 'live', 'diary', 'call', 'viewer', 'transit', 'taxi', 'fx', 'sos', 'nearby', 'michelin'],
      str(len(items)))
check('기능 연결 — alltools → window.v234DrawerOpen() · airport → window.v234RunTool(\'airport\') · prep(🧳) → v273OpenPrep()',
      "{ id:'alltools', ico:'🧰', k:'v240AllTools', run:function(){ try{ window.v234DrawerOpen(); }catch(e){} } }" in html
      and "{ id:'airport',  ico:'🛫', k:'q_airport',    run:function(){ try{ window.v234RunTool('airport'); }catch(e){} } }" in html
      and "{ id:'prep',     ico:'🧳', k:'v273PrepLab',  run:function(){ try{ if(typeof v273OpenPrep === 'function') v273OpenPrep(); }catch(e){} } }" in html)
check('v273OpenPrep — #aiModal 이 닫혀 있으면 openAiModal() 로 비서 화면을 연 뒤 aiShowMain() · v205PrepSet(true) 로 출국준비서류 패널을 펼친다',
      'function v273OpenPrep(){' in html
      and func_src(html, 'v273OpenPrep').find('openAiModal()') > 0
      and func_src(html, 'v273OpenPrep').find('if(!ai || ai.hidden) return false;') > 0
      and func_src(html, 'v273OpenPrep').find('v205PrepSet(true)') > 0
      and func_src(html, 'v273OpenPrep').find('v205PrepToggle') > 0)
check('꾹 누르기 0.38초(380ms) armed · 14px 넘게 움직이면 취소 · 24px 넘게 끌면 v269Remove · 클릭 1번 삼킴(suppress) 유지',
      '}, 380);' in html and '> 14' in html and '>= 24' in html and 'v269Remove(d.id)' in html and 'suppress = true' in html)
check('＋(#v269AddBtn) 5개 미만일 때만 · 누르면 v269PickerOpen · 타일 tap → v269Toggle · 삭제 시 고르기 창도 갱신(v269PickerPaint)',
      'id="v269AddBtn"' in html and 'if(arr.length < V269_MAX){' in html and 'v269PickerOpen(); return;' in html
      and "v269Toggle(n.getAttribute('data-v269-pick'))" in html
      and "arr.splice(i, 1); v269Save(arr); v269Render(); v269PickerPaint();" in html)
check('안내 문구 최대 5개 — v269PickHint(최대 5개) · v269Full(5개까지)',
      '최대 5개' in cut('    v269PickHint:{', '},', html) and '5개까지' in cut('    v269Full:{', '},', html))
for k in ['v269AddBtn', 'v269PickTitle', 'v269PickHint', 'v269Full', 'v269Removed']:
    row = cut('    ' + k + ':{', '},', html)
    langs = re.findall(r"(?:^|[{,\s])(ko|en|ja|zh|th|vi|es):'((?:[^'\\]|\\.)*)'", row)
    d = dict(langs)
    ok = set(d.keys()) == set(LANGS) and all(d.get(l) for l in LANGS) and not any(HANGUL.search(d[l]) for l in LANGS[1:])
    check('i18n %s — 7개 국어 · 비한국어 한글 0' % k, ok, str(list(d.keys()))[:60])

print('\n[④ quickjs — v269 저장·추가·빼기·5개 제한 & v273OpenPrep]')
block = html[html.find('  var V269_KEY'):html.find('  var V269_T = {')]
Q1 = r'''
var __ls = {};
var localStorage = { getItem:function(k){ return __ls[k]===undefined?null:__ls[k]; }, setItem:function(k,v){ __ls[k]=String(v); } };
var __toasts = [];
function toast(m){ __toasts.push(String(m)); }
function $(id){ return null; }
function v215T(k){ return k; }
function v234T(k){ return k; }
''' + block + '\n' + '\n'.join(func_src(html, n) for n in ['v269Esc', 'v269Item', 'v269T', 'v269Lab', 'v269Load', 'v269Save', 'v269Render', 'v269PickerPaint', 'v269Toggle', 'v269Remove']) + r'''
var out = {};
out.def = v269Load();
out.icoPrep = v269Item('prep') ? v269Item('prep').ico : '';
out.runSrc = String(v269Item('prep').run);
out.t1 = v269Toggle('live');
out.fullToast = __toasts[__toasts.length - 1] || '';
out.r1 = v269Remove('prep');
out.afterR1 = v269Load();
out.t2 = v269Toggle('live');
out.afterT2 = v269Load();
out.t3 = v269Toggle('live');
out.afterT3 = v269Load();
out.r2 = v269Remove('nope');
__ls[V269_KEY] = JSON.stringify(['live','bogus','live','diary','call','viewer','taxi']);
out.clean = v269Load();
out.saved = JSON.parse(__ls[V269_KEY]);
JSON.stringify(out);
'''
try:
    q1 = json.loads(quickjs.Context().eval(Q1))
except Exception as exc:  # noqa: BLE001
    q1 = {}
    print('  quickjs(v269) 오류:', str(exc)[:300])
check('기본값 — 저장 없으면 [alltools, airport, prep, taxi, fx] · prep 아이콘 🧳 · run 이 v273OpenPrep',
      q1.get('def') == ['alltools', 'airport', 'prep', 'taxi', 'fx'] and q1.get('icoPrep') == '🧳' and 'v273OpenPrep()' in (q1.get('runSrc') or ''), str(q1.get('def')))
check('5개일 때 toggle live → 안 들어가고 「5개까지」 토스트',
      q1.get('t1') is False and '5개까지' in (q1.get('fullToast') or ''), str(q1.get('fullToast')))
check('꾹 눌러 끌어내기(remove prep) → 4개 [alltools, airport, taxi, fx] · toggle live → 5개 [alltools, airport, taxi, fx, live]',
      q1.get('r1') is True and q1.get('afterR1') == ['alltools', 'airport', 'taxi', 'fx'] and q1.get('t2') is True
      and q1.get('afterT2') == ['alltools', 'airport', 'taxi', 'fx', 'live'], str(q1.get('afterT2')))
check('이미 있는 live 다시 toggle → 빠짐(4개) · 없는 id remove → false',
      q1.get('t3') is True and q1.get('afterT3') == ['alltools', 'airport', 'taxi', 'fx'] and q1.get('r2') is False, str(q1.get('afterT3')))
check('저장 목록 정리 — 모르는 id·중복 버리고 최대 5개만 ([live, diary, call, viewer, taxi])',
      q1.get('clean') == ['live', 'diary', 'call', 'viewer', 'taxi'], str(q1.get('clean')))

Q2 = r'''
var __els = { aiModal:{ hidden:true }, v205PrepToggle:{ click:function(){} } };
function $(id){ return __els[id] || null; }
var __open = 0, __showMain = 0, __prep = 'none', __tgClick = 0;
function openAiModal(){ __open++; }
function aiShowMain(){ __showMain++; }
function v205PrepSet(v){ __prep = v; return true; }
''' + func_src(html, 'v273OpenPrep') + r'''
var out = {};
out.closed = v273OpenPrep();
out.open0 = __open; out.prep0 = __prep; out.main0 = __showMain;
openAiModal = function(){ __open++; __els.aiModal.hidden = false; };
out.opened = v273OpenPrep();
out.open1 = __open; out.prep1 = __prep; out.main1 = __showMain;
openAiModal = function(){ __open++; };
v205PrepSet = function(){ return undefined; };
out.fallback = v273OpenPrep();
openAiModal = function(){ throw new Error('x'); };
JSON.stringify(out);
'''
try:
    q2 = json.loads(quickjs.Context().eval(Q2))
except Exception as exc:  # noqa: BLE001
    q2 = {}
    print('  quickjs(v273OpenPrep) 오류:', str(exc)[:300])
check('v273OpenPrep — 비서가 잠겨 안 열리면 false (prep 안 건드림) · 열리면 openAiModal → aiShowMain → v205PrepSet(true) → true',
      q2.get('closed') is False and q2.get('open0') == 1 and q2.get('prep0') == 'none'
      and q2.get('opened') is True and q2.get('prep1') is True and q2.get('main1') == 1, str(q2))

print('\n[⑤ 설정 맨 위 퀵 메뉴 · 팁 · 밝은/다크 모드 (기본 밝은 모드)]')
setm = cut('<div class="promodal" id="setModal" hidden>', '<!-- v119: 🔗 무료 AI 연결', html)
quick = cut('<div id="v273SetQuick"', '<div id="v273ThemeBox"', setm)
check('설정 맨 위 — #v273SetQuick(🚕 택시 · 🗺️ 지도 · 🌙 다크) 가 제목·리드 바로 아래 · 플로팅 아이콘 설정보다 앞',
      'id="v273SetQuick"' in setm and 'id="setLead"' in setm
      and setm.find('id="setLead"') < setm.find('id="v273SetQuick"') < setm.find('id="floatingBubbleBtn"')
      and 'id="v273SetTaxi">🚕 택시</button>' in quick and 'id="v258SetMap">🗺️ 지도</button>' in quick and 'id="v258SetTheme">🌙 다크</button>' in quick
      and quick.find('id="v273SetTaxi"') < quick.find('id="v258SetMap"') < quick.find('id="v258SetTheme"'))
check('바로 아래 팁 한 줄 — #v273SetTip 「⚙️ 꾹 누르면 메뉴가 있어요」 (7개 국어)',
      '<p id="v273SetTip">⚙️ 꾹 누르면 메뉴가 있어요</p>' in setm
      and setm.find('id="v273SetQuick"') < setm.find('id="v273SetTip"') < setm.find('id="v273ThemeBox"')
      and "v273SetTip:{ko:'⚙️ 꾹 누르면 메뉴가 있어요'" in html)
check('다크 모드 / 밝은 모드 전환 — #v273ThemeBox 안 ☀️ 밝은 모드 · 🌙 다크 모드 두 버튼(명확히 보이게) · 기본 밝은 모드(.on)',
      all(x in setm for x in ['id="v273ThemeBox"', 'id="v273ThemeLight"', 'id="v273ThemeDark"'])
      and '<button type="button" class="v273thm on" id="v273ThemeLight" data-v273-theme="light" aria-pressed="true">☀️ 밝은 모드</button>' in setm
      and '<button type="button" class="v273thm" id="v273ThemeDark" data-v273-theme="dark" aria-pressed="false">🌙 다크 모드</button>' in setm)
check('기본 밝은 모드 — 첫 스크립트가 저장값 없으면 data-theme="light" 로 시작 (다크·라이트 저장값은 그대로)',
      "<script>try{var _t=localStorage.getItem('theme_v1');document.documentElement.setAttribute('data-theme',(_t==='dark'||_t==='light')?_t:'light');}catch(e){}</script>" in html)
check('기존 테마 키·paintTheme 재사용 — function applyTheme(mode, silent) · localStorage.setItem(\'theme_v1\', next) · paintTheme() · window.applyTheme 노출',
      'function applyTheme(mode, silent){' in html and "localStorage.setItem('theme_v1', next)" in html
      and func_src(html, 'applyTheme').find('paintTheme();') > 0
      and "window.applyTheme = applyTheme;" in html)
check('themeBtn 클릭 → applyTheme(next) · paintTheme 가 window.v273PaintTheme 를 불러 설정 버튼 상태를 칠한다',
      func_src(html, 'paintTheme').find("typeof window.v273PaintTheme === 'function'") > 0
      and "themeBtn.addEventListener('click', function(){" in html and 'applyTheme(next);' in html)
check('설정 버튼 동작 — 밝은/다크 → window.applyTheme(\'light\'/\'dark\') · 🌙 다크 퀵 → 설정 닫고 applyTheme(\'dark\') · 🚕 택시 → 설정 닫고 jb215.run(\'taxi\')',
      "on('v273ThemeLight', 'click'" in html and "window.applyTheme('light')" in html
      and "on('v273ThemeDark', 'click'" in html and "window.applyTheme('dark')" in html
      and "on('v258SetTheme', 'click', function(){" in html and "if(sm2) sm2.hidden = true;" in html
      and "on('v273SetTaxi', 'click', function(){" in html and "window.jb215.run('taxi')" in html
      and "on('v258SetMap', 'click', function(){ v258SetRun('mapToggleBtn'); });" in html
      and "on('v258SetOffline', 'click', function(){ v258SetRun('proBtn'); });" in html)
check('설정 안 원클릭 유지 — #v258SetOffline 📥 오프라인팩 은 더보기 그리드 · 지도·다크는 더보기에서 빠짐(중복 없음)',
      'id="v234SetMore"' in setm and 'id="v258SetOffline">📥 오프라인팩</button>' in cut('id="v234SetMore"', '</div>\n    <!-- ==== /v234 설정 더보기', setm)
      and 'id="v258SetMap"' not in cut('id="v234SetMore"', '</div>\n    <!-- ==== /v234 설정 더보기', setm)
      and 'id="v258SetTheme"' not in cut('id="v234SetMore"', '</div>\n    <!-- ==== /v234 설정 더보기', setm))
for k in ['v273PrepLab', 'v273SetTip', 'v273Taxi', 'v273Map', 'v273Dark', 'v273QuickLab', 'v273ModeLab', 'v273ModeLight', 'v273ModeDark', 'v273CamFolder']:
    row = cut('    ' + k + ':{', '},', html)
    row = row if row else cut('    ' + k + ':{', '}\n  };', html)
    langs = re.findall(r"(?:^|[{,\s])(ko|en|ja|zh|th|vi|es):'((?:[^'\\]|\\.)*)'", row)
    d = dict(langs)
    ok = set(d.keys()) == set(LANGS) and all(d.get(l) for l in LANGS) and not any(HANGUL.search(d[l]) for l in LANGS[1:])
    check('i18n %s — 7개 국어 · 비한국어 한글 0' % k, ok, str(list(d.keys()))[:60])

Q3 = r'''
var __els = {}; function mk(){ return { classList:{ _s:{}, add:function(c){ this._s[c]=1; }, remove:function(c){ delete this._s[c]; }, contains:function(c){ return !!this._s[c]; } }, attrs:{}, setAttribute:function(k,v){ this.attrs[k]=v; } }; }
__els.v273ThemeLight = mk(); __els.v273ThemeDark = mk();
function $(id){ return __els[id] || null; }
var __mode = 'light';
var document = { documentElement: { getAttribute:function(k){ return k === 'data-theme' ? __mode : null; } } };
''' + func_src(html, 'v273PaintTheme') + r'''
var out = {};
out.light = v273PaintTheme();
out.lOn = __els.v273ThemeLight.classList.contains('on');
out.dOn0 = __els.v273ThemeDark.classList.contains('on');
out.lAria = __els.v273ThemeLight.attrs['aria-pressed'];
out.dAria0 = __els.v273ThemeDark.attrs['aria-pressed'];
__mode = 'dark';
out.dark = v273PaintTheme();
out.lOn2 = __els.v273ThemeLight.classList.contains('on');
out.dOn2 = __els.v273ThemeDark.classList.contains('on');
out.lAria2 = __els.v273ThemeLight.attrs['aria-pressed'];
out.dAria2 = __els.v273ThemeDark.attrs['aria-pressed'];
JSON.stringify(out);
'''
try:
    q3 = json.loads(quickjs.Context().eval(Q3))
except Exception as exc:  # noqa: BLE001
    q3 = {}
    print('  quickjs(v273PaintTheme) 오류:', str(exc)[:300])
check('quickjs: v273PaintTheme — 밝은 모드면 ☀️ on·aria-pressed true / 🌙 off · 다크면 반대로',
      q3.get('light') is False and q3.get('lOn') is True and q3.get('dOn0') is False and q3.get('lAria') == 'true' and q3.get('dAria0') == 'false'
      and q3.get('dark') is True and q3.get('lOn2') is False and q3.get('dOn2') is True and q3.get('lAria2') == 'false' and q3.get('dAria2') == 'true', str(q3))

print('\n[⑥ 처음 2일 삐꼼 힌트 2곳 — ⚙️ 헤더 미니 부채꼴 · 여행 비서 대표 아이콘 🧳]')
check('상수 — jb273_first_v1 · 2일(2*24*60*60*1000) · 하루 제한 ⚙️ 4번 / 비서 3번 · 저장 키 분리',
      "var V273_FIRST_KEY = 'jb273_first_v1';" in html and 'var V273_HINT_DAYS_MS = 2 * 24 * 60 * 60 * 1000;' in html
      and 'var V273_SET_HINT_MAX = 4;' in html and 'var V273_AS_HINT_MAX = 3;' in html
      and "var V273_SET_DAY_KEY = 'jb273_set_hint_v1';" in html and "var V273_AS_DAY_KEY = 'jb273_as_hint_v1';" in html)
check('⚙️ 마크업 — #v273SetWrap 이 #setBtn 을 감싸고 #v273SetHint 🚕🗺️🌙 3개 미니 알약(aria-hidden)',
      '<span class="v273setwrap" id="v273SetWrap"><span id="v273SetHint" aria-hidden="true"><i>🚕</i><i>🗺️</i><i>🌙</i></span><button type="button" class="mapbtn v234setbtn" id="setBtn" aria-label="설정" title="설정">⚙️</button></span>' in html)
check('⚙️ CSS — #v273SetHint 절대 위치 · i 18px 원 · .v273hintOn 에서 v273DotPeek 애니메이션(2회) · 살짝 나왔다 들어감',
      '.v273setwrap{position:relative;display:inline-flex;align-items:center}' in html
      and '#v273SetHint{position:fixed;left:0;top:0;width:0;height:0;pointer-events:none;z-index:65;opacity:0}' in html
      and '.v273setwrap.v273hintOn #v273SetHint i{animation:v273DotPeek 1.5s cubic-bezier(.34,1.5,.64,1) 2 both}' in html
      and '@keyframes v273DotPeek{' in html and '--v273px:-40px;--v273py:-18px' in html
      and 'sb.getBoundingClientRect()' in func_src(html, 'v273SetHintShow'))
check('비서 힌트 마크업/CSS — #v273AsHint (🧳 + 🛂🏨🔒 버블) · .v273ahIco 비서 🧳 그라데이션 · v273AsPop 살짝 튀어나왔다 들어감',
      '<div id="v273AsHint" hidden aria-hidden="true"><span class="v273ahIco">🧳</span><span class="v273ahBub">🛂</span><span class="v273ahBub">🏨</span><span class="v273ahBub">🔒</span></div>' in html
      and '#v273AsHint{position:fixed;z-index:95;pointer-events:none;opacity:0;transition:opacity .16s ease}' in html
      and '#v273AsHint.on .v273ahBub{animation:v273AsPop 2s cubic-bezier(.34,1.5,.64,1) both}' in html
      and '@keyframes v273AsPop{' in html and 'border:2.5px solid #0284c7' in html
      and 'html[data-theme="dark"] #v273AsHint .v273ahIco{' in html)
check('트리거 — 스플래시가 사라지면 v273OnSplashGone(jbSplashHide) · 비서 열 때 v273OnAssistantOpen(openAiModal) · 설명서 닫고 v271AsClose 에서도',
      'if(typeof v273OnSplashGone === \'function\') v273OnSplashGone();' in html
      and 'if(typeof v273OnAssistantOpen === \'function\') v273OnAssistantOpen();' in html
      and func_src(html, 'v271AsClose').find('v273OnAssistantOpen') > 0)
check('힌트는 한 번에 하나만 — 비서 힌트는 #v205PrepToggle .v205pficon 위치·크기를 재서 그 자리에 겹쳐 그린다(하위 폴더 🛂🏨🔒)',
      "document.querySelector('#v205PrepToggle .v205pficon')" in html and 'getBoundingClientRect()' in func_src(html, 'v273AsHintShow')
      and '--v273bx' in html and '--v273by' in html)
check('prefers-reduced-motion 존중 — CSS 에서 힌트 숨김 · JS v273ReducedMotion() 이면 Set/As 힌트 모두 켜지 않는다',
      '.v273setwrap.v273hintOn #v273SetHint,#v273AsHint{display:none!important}' in html
      and "window.matchMedia('(prefers-reduced-motion: reduce)').matches" in html
      and 'if(v273ReducedMotion()) return false;' in func_src(html, 'v273SetHintTry')
      and 'if(v273ReducedMotion()) return false;' in func_src(html, 'v273AsHintTry'))
check('하루 제한 — v273SetHintTry/v273AsHintTry 가 v273DayCount(...).n >= MAX 이면 중단 · 표시할 때만 v273DayBump',
      func_src(html, 'v273SetHintTry').find('v273DayCount(V273_SET_DAY_KEY).n >= V273_SET_HINT_MAX') > 0
      and func_src(html, 'v273SetHintTry').find('v273DayBump(V273_SET_DAY_KEY)') > 0
      and func_src(html, 'v273AsHintTry').find('v273DayCount(V273_AS_DAY_KEY).n >= V273_AS_HINT_MAX') > 0
      and func_src(html, 'v273AsHintTry').find('v273DayBump(V273_AS_DAY_KEY)') > 0)

# ---- quickjs: 2일 창 · 하루 횟수 · 다시하기 · 힌트 켜기/끄기 ----
v273_block = html[html.find('  var V273_FIRST_KEY'):html.find('  (function v273Wire(){')]
Q4 = r'''
var __ls = {};
var localStorage = { getItem:function(k){ return __ls[k]===undefined?null:__ls[k]; }, setItem:function(k,v){ __ls[k]=String(v); } };
var __toasts = []; function toast(m){ __toasts.push(String(m)); }
var __now = Date.UTC(2026, 11, 20, 3, 0, 0);
Date.now = function(){ return __now; };
function mkEl(id){ return { id:id, hidden:true, offsetWidth:1, style:{ setProperty:function(k,v){ this[k]=v; } }, classList:{ _s:{}, add:function(c){ this._s[c]=1; }, remove:function(c){ delete this._s[c]; }, contains:function(c){ return !!this._s[c]; } }, querySelectorAll:function(){ return [mkEl('b1'), mkEl('b2'), mkEl('b3')]; } }; }
var __els = {
  v273SetWrap: mkEl('v273SetWrap'), v273AsHint: mkEl('v273AsHint'),
  jbSplash: mkEl('jbSplash'), v271TrManual: mkEl('v271TrManual'), v271AsstManual: mkEl('v271AsstManual'),
  aiModal: mkEl('aiModal'), aiConnectModal: mkEl('aiConnectModal'), v265First: mkEl('v265First')
};
__els.jbSplash.hidden = true; __els.v271TrManual.hidden = true; __els.v271AsstManual.hidden = true;
__els.aiModal.hidden = true; __els.aiConnectModal.hidden = true; __els.v265First.hidden = true;
function $(id){ return __els[id] || null; }
var __rm = false;
var window = { matchMedia:function(q){ return { matches: __rm && String(q).indexOf('reduce') >= 0 }; } };
var document = { documentElement:{ getAttribute:function(){ return 'light'; } }, querySelector:function(sel){ return sel.indexOf('v205PrepToggle') >= 0 ? { getBoundingClientRect:function(){ return { left:10, top:20, width:78, height:78 }; } } : null; } };
var __timers = 0;
function setTimeout(fn, ms){ __timers++; return __timers; }
function clearTimeout(id){}
var V215_I18N = {};
function v215T(k){ return k; }
function v273T(k, d){ return d || k; }
''' + v273_block + r'''
var out = {};
var t0 = __now;
out.first = v273FirstRun(t0);
out.firstAgain = v273FirstRun(t0 + 1000);
out.in0 = v273InFirstDays(t0);
out.in47 = v273InFirstDays(t0 + 47 * 3600 * 1000);
out.in48 = v273InFirstDays(t0 + 48 * 3600 * 1000);
out.inNeg = v273InFirstDays(t0 - 1000);
/* ⚙️ 힌트: 4번까지 켜지고 5번째는 꺼진(안 켜진)다 · 하루 지나면 다시 */
out.s1 = v273SetHintTry(); out.sOn1 = __els.v273SetWrap.classList.contains('v273hintOn'); out.sN1 = v273DayCount(V273_SET_DAY_KEY).n;
out.s2 = v273SetHintTry(); out.s3 = v273SetHintTry(); out.s4 = v273SetHintTry();
out.s5 = v273SetHintTry(); out.sN5 = v273DayCount(V273_SET_DAY_KEY).n;
__now = t0 + 24 * 3600 * 1000;
out.sNextDay = v273SetHintTry(); out.sNNext = v273DayCount(V273_SET_DAY_KEY).n;
/* 비서 힌트: 3번까지 · 숨김 되고 · 설명서가 떠 있으면 잠시 미룸(안 켜짐) */
__els.aiModal.hidden = false;
out.a1 = v273AsHintTry(); out.aOn1 = __els.v273AsHint.classList.contains('on'); out.aHidden1 = __els.v273AsHint.hidden; out.aN1 = v273DayCount(V273_AS_DAY_KEY).n;
out.a2 = v273AsHintTry(); out.a3 = v273AsHintTry(); out.a4 = v273AsHintTry(); out.aN4 = v273DayCount(V273_AS_DAY_KEY).n;
__els.v271AsstManual.hidden = false; out.aBlocked = v273AsHintTry(); __els.v271AsstManual.hidden = true;
/* 2일 지나면 둘 다 안 켜짐 */
__els.aiModal.hidden = true;
__now = t0 + 49 * 3600 * 1000;
__ls[V273_SET_DAY_KEY] = ''; __ls[V273_AS_DAY_KEY] = '';
out.after2dSet = v273SetHintTry(); out.after2dAs = v273AsHintTry();
/* prefers-reduced-motion: reduce → 안 켜짐 */
__now = t0; __ls[V273_SET_DAY_KEY] = ''; __ls[V273_AS_DAY_KEY] = ''; __rm = true; __els.aiModal.hidden = false;
out.rmSet = v273SetHintTry(); out.rmAs = v273AsHintTry(); out.rmFlag = v273ReducedMotion();
JSON.stringify(out);
'''
try:
    q4 = json.loads(quickjs.Context().eval(Q4))
except Exception as exc:  # noqa: BLE001
    q4 = {}
    print('  quickjs(v273 hints) 오류:', str(exc)[:400])
check('quickjs: 최초 시각 기록 — 첫 실행에 저장되고 다시 실행해도 그대로 · 48시간 안(0·47h) true · 정확히 48h·음수 false',
      q4.get('first') == q4.get('firstAgain') and q4.get('first', 0) > 0
      and q4.get('in0') is True and q4.get('in47') is True and q4.get('in48') is False and q4.get('inNeg') is False, str(q4)[:160])
check('quickjs: ⚙️ 힌트 — 하루 4번까지 v273hintOn 켜짐 · 5번째는 안 켜지고 횟수 그대로 · 다음 날 다시 1번부터',
      q4.get('s1') is True and q4.get('sOn1') is True and q4.get('sN1') == 1
      and q4.get('s2') is True and q4.get('s3') is True and q4.get('s4') is True
      and q4.get('s5') is False and q4.get('sN5') == 4
      and q4.get('sNextDay') is True and q4.get('sNNext') == 1, str({k: q4.get(k) for k in ['s1', 'sOn1', 'sN1', 's5', 'sN5', 'sNextDay', 'sNNext']}))
check('quickjs: 🧳 비서 힌트 — 하루 3번까지 켜지고(hidden 해제·.on) 4번째는 안 켜짐 · 설명서가 열려 있으면 미룸(false)',
      q4.get('a1') is True and q4.get('aOn1') is True and q4.get('aHidden1') is False and q4.get('aN1') == 1
      and q4.get('a2') is True and q4.get('a3') is True and q4.get('a4') is False and q4.get('aN4') == 3
      and q4.get('aBlocked') is False, str({k: q4.get(k) for k in ['a1', 'aOn1', 'aHidden1', 'aN1', 'a4', 'aN4', 'aBlocked']}))
check('quickjs: 2일 지나면 ⚙️·비서 힌트 모두 안 켜짐 · prefers-reduced-motion: reduce 면 v273ReducedMotion true 이고 둘 다 안 켜짐',
      q4.get('after2dSet') is False and q4.get('after2dAs') is False
      and q4.get('rmFlag') is True and q4.get('rmSet') is False and q4.get('rmAs') is False, str({k: q4.get(k) for k in ['after2dSet', 'after2dAs', 'rmFlag', 'rmSet', 'rmAs']}))

print('\n[⑦ 보존 — v272 설명서 · v271/v268 · v264 유튜브 숨김 · v269 쿠팡 파트너스 훅 · 자산 일치]')
check('v272·v271·v268·v264·v269 유지 — 설명서 키·스와이프 차단·첫 안내 일정·YouTube 숨김·쿠팡 파트너스 훅·지출 합산',
      "var V271_TR_KEY = 'jb271_tr_manual_done';" in html and "var V271_AS_KEY = 'jb271_asst_manual_done';" in html
      and 'v272TrM' in html and 'jb268_notice_sched_v1' in html
      and 'window.JB_YT_STUDY_ENABLED = false;' in html and 'jbAffConvertShoppingUrl' in html and 'v267ReceiptToLedger' in html)
check('v270 사용자 요청 문구 보존 — V215_SET_FAN (taxi·mapToggle·themeToggle) · v215HoldAttach(setBtn, setfan) · v234DrawerBtn 클릭 배선 유지',
      "{ id:'taxi', ico:'🚕', k:'q_taxi' }" in html and "{ id:'mapToggle', ico:'🗺️', k:'q_mapToggle' }" in html
      and "{ id:'themeToggle', ico:'🌙', k:'q_themeToggle' }" in html
      and "v215HoldAttach(v215El('setBtn'), 'setfan');" in html
      and "on('v234DrawerBtn', 'click'" in html)

print('\n' + '=' * 74)
if fails:
    print('v273 실패 %d / %d' % (len(fails), checks[0]))
    for x in fails:
        print('  -', x)
    sys.exit(1)
print('v273 %d개 검사 전부 통과 ✅' % checks[0])
