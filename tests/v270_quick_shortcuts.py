# -*- coding: utf-8 -*-
"""v270 검사 — 📷 카메라·앨범·낙서장·녹음기 하나로(옆으로 열리는 하위 폴더) + 첫 화면 ⚡ 바로가기 원형 아이콘 (작게 · 최대 4개 · ＋ 추가 · 꾹 눌러 끌어내면 빠짐)

준 2026-12-20 16:38~16:52:
  · "아래 카메라 줄이 또 올라왔어."
  · "그냥 여기에 비서에 있는 제일 많이 쓰는 기능을 바로가기 원형 아이콘을 작게 몇개 넣을까? 눌러서 바끙로 빼면 없어지고 + 누르면 추가할수 있게. 맥심엄 4개"
  · "아니 카메라줄 그대로 두고 지금 아래 남는 공간정도에 들어갈수 있는 크기의 아이콘"

  python3 tests/v270_quick_shortcuts.py
"""
import json
import os
import re
import sys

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
        print('  OK   %-100s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-100s %s' % (name, detail))


def cut(a, b, src=None):
    src = html if src is None else src
    i = src.find(a)
    if i < 0:
        return ''
    j = src.find(b, i + len(a))
    return src[i:j] if j >= 0 else src[i:]


print('[① 버전 · 공지]')
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 345 · versionName 1.0.145', vc is not None and int(vc.group(1)) == 345 and vn is not None and vn.group(1) == '1.0.145')
cards = re.findall(r'✨ June bee v270 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v270 공지 7개 국어 · 비한국어 한글 0건 · 한국어에 카메라/바로가기/최대 4개',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)]
      and all(k in cards[0] for k in ['하위 폴더', '바로가기', '최대 4개']), str(len(cards)))
check('v270 공지가 각 언어 맨 위', html.count('✨ June bee v270 ') == 7
      and html.find('✨ June bee v270 ') < html.find('✨ June bee v268 ')
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v345 " % lg) in html for lg in LANGS))

print('\n[② 자리 — v273: 맨 아래 한 줄 통합 — 왼쪽 고정 📷 카메라 폴더 + 비서 모양 작은 바로가기]')
check('큰 사진 줄 숨김 — #v178PhotoRow{display:none !important} · 요소(#v178CamBtn·#v178AlbumBtn)는 남겨 둔다(전체 도구가 누른다)',
      '#v178PhotoRow{display:none !important}' in html and 'id="v178CamBtn"' in html and 'id="v178AlbumBtn"' in html)
check('맨 아래 도구줄의 카메라·낙서장·녹음기 버튼은 숨김(#camHandle,#padHandle,#recHandle{display:none !important}) — 여기로 모았다',
      '#camHandle,#padHandle,#recHandle{display:none !important}' in html
      and 'id="camHandle"' in html and 'id="padHandle"' in html and 'id="recHandle"' in html)
bar = cut('<div class="btools" id="bottomToolsBar">', '<div class="toolmodal" id="padModal"', html)
ip = html.find('id="v178PhotoRow"'); ib = html.find('id="bottomToolsBar"'); iq = html.find('id="v269QuickRow"'); ic = html.find('id="v269CamBar"')
check('v273 — #v269CamBar(📷 카메라 토글 + #v269CamFolder) 와 #v269QuickRow 가 맨 아래 한 줄 #bottomToolsBar 안에 통합 (위 두 줄 제거)',
      ib < ic < iq and 'id="v269CamBar"' in bar and 'id="v269QuickRow"' in bar
      and html.count('id="v269CamBar"') == 1 and html.count('id="v269QuickRow"') == 1
      and 'id="v269CamBtn"' in html and 'aria-expanded="false"' in html and 'aria-controls="v269CamFolder"' in html
      and 'id="v269CamFolder"' in html and 'id="v269CamItem"' in html and 'id="v269AlbumItem"' in html
      and 'id="v269PadItem"' in html and 'id="v269RecItem"' in html
      and '<div class="btools" id="bottomToolsBar">' in html)
fold = cut('#v269CamFolder{', '}', html)
check('옆으로 스르륵 — #v269CamFolder max-width 0 → .on 260px · opacity · transition max-width .3s · .on 에서 margin-left 0 · 펼치면 바로가기 접기(v273camopen)',
      'max-width:0' in fold and 'overflow:hidden' in fold and 'transition:max-width .3s' in fold
      and '#v269CamFolder.on{max-width:260px;opacity:1;margin-left:0}' in html and '#v269CamFolder .btbtn{flex:0 0 auto' in html
      and '#bottomToolsBar.v273camopen #v269QuickRow{max-width:0;opacity:0;visibility:hidden;pointer-events:none;margin-left:-2px}' in html
      and 'syncBar(on);' in html)
check('하위 폴더 항목 = 카메라 · 앨범 · 낙서장 · 녹음기 → clickId(camHandle · v178AlbumBtn · padHandle · recHandle) 후 폴더 닫힘',
      "item('v269CamItem', 'camHandle');" in html and "item('v269AlbumItem', 'v178AlbumBtn');" in html
      and "item('v269PadItem', 'padHandle');" in html and "item('v269RecItem', 'recHandle');" in html
      and 'clickId(target); close();' in html and "btn.setAttribute('aria-expanded', on ? 'true' : 'false');" in html)
v273css = cut('/* ==== v273', '/* ==== /v273 ==== */', html)
qbtn = cut('.v269qbtn{', '}', v273css); qico = cut('.v269qbtn .v269qico{', '}', v273css)
check('v276·v286 하단 바 아이콘 확대 — .v269qbtn 56px · .v269qico 52px 원(26px) · 펼침 하위 38px/11.5px · v273 바 min-height 30px 규칙 유지(v274 가 58px 로 덮음)',
      'width:56px;height:56px' in qbtn and 'width:52px;height:52px' in qico and 'border-radius:50%' in qico and 'font-size:26px' in qico
      and '--v273c1' in v273css and '.v269qico.v273i-alltools{' in html and '--v273c1:#fff7ed' in v273css and 'html[data-theme="dark"] .v269qico.v273i-alltools{' in html
      and '#v269CamFolder .btbtn{flex:0 0 auto;min-height:38px;padding:4px 8px;font-size:11.5px;' in html
      and 'min-height:calc(30px + env(safe-area-inset-bottom))' in html and '.btools .btgrip{display:none}' in html)
check('<section id="v269QuickRow"> · 고르기 창 #v269Picker · #v269PickerGrid · #v269PickerClose 마크업',
      'id="v269Picker"' in html and 'id="v269PickerGrid"' in html and 'id="v269PickerClose"' in html and 'id="v269PickerTitle"' in html)

print('\n[③ 기능 — v279: 최대 5개(고정 📷 포함 총 6칸) · 기본 전체 메뉴·공항·출국준비서류·택시·환율 · ＋ 추가 · 꾹 눌러 끌어내면 빠짐]')
check('v287 — V269_MAX 3 · V269_KEY jb287_quick_row_v1 · 기본 3개 = alltools·airport·prep (고정 📷+🗺️ 포함 5칸)',
      "var V269_KEY = 'jb287_quick_row_v1';" in html and 'var V269_MAX = 3;' in html
      and "var V269_DEF = ['alltools', 'airport', 'prep'];" in html
      and "{ id:'prep',     ico:'🧳', k:'v273PrepLab',  run:function(){ try{ if(typeof v273OpenPrep === 'function') v273OpenPrep(); }catch(e){} } }" in html)
items = re.findall(r"\{ id:'(\w+)',\s+ico:'([^']+)',\s+k:'(\w+)'", cut('var V269_ITEMS = [', '];', html))
check('비서 기능 후보 13개 — alltools·airport·prep·live·diary·call·viewer·transit·taxi·fx·sos·nearby·michelin (아이콘·i18n 키)',
      len(items) == 13 and [x[0] for x in items][:5] == ['alltools', 'airport', 'prep', 'live', 'diary'], str(len(items)))
check('꾹 누르기 0.38초(380ms) → armed · 14px 넘게 움직이면 취소 · armed 뒤 24px 넘게 끌면 v269Remove · 클릭은 1번 삼킴(suppress)',
      '}, 380);' in html and '> 14' in html and '>= 24' in html and 'v269Remove(d.id)' in html and 'suppress = true' in html)
check('＋ 버튼(#v269AddBtn)은 5개 미만일 때만 그리고 누르면 v269PickerOpen · 고르기 타일 tap → v269Toggle (있으면 빼고 없으면 넣기)',
      'id="v269AddBtn"' in html and 'if(arr.length < V269_MAX){' in html and 'v269PickerOpen(); return;' in html
      and "data-v269-pick" in html and "v269Toggle(n.getAttribute('data-v269-pick'))" in html)
for k in ['v269AddBtn', 'v269PickTitle', 'v269PickHint', 'v269Full', 'v269Removed']:
    row = cut('    ' + k + ':{', '},', html)
    langs = re.findall(r"(?:^|[{,\s])(ko|en|ja|zh|th|vi|es):'((?:[^'\\]|\\.)*)'", row)
    d = dict(langs)
    ok = set(d.keys()) == set(LANGS) and all(d.get(l) for l in LANGS) and not any(HANGUL.search(d[l]) for l in LANGS[1:])
    check('i18n %s — 7개 국어 · 비한국어 한글 0' % k, ok, str(list(d.keys()))[:60])

print('\n[④ quickjs — 저장·추가·빼기·5개 제한]')
block = html[html.find('  var V269_KEY'):html.find('  var V269_T = {')]


def fsrc(name):
    i = html.find('\n  function ' + name + '(')
    if i < 0:
        return ''
    j = html.find('\n  function ', i + 5)
    k = html.find('\n  (function ', i + 5)
    ends = [x for x in [j, k, len(html)] if x > 0]
    return html[i:min(ends)]


Q = r'''
var __ls = {};
var localStorage = { getItem:function(k){ return __ls[k]===undefined?null:__ls[k]; }, setItem:function(k,v){ __ls[k]=String(v); } };
var __toasts = [];
function toast(m){ __toasts.push(String(m)); }
function $(id){ return null; }
function v215T(k){ return k; }
function v234T(k){ return k; }
''' + block + '\n' + '\n'.join(fsrc(n) for n in ['v269Esc', 'v269Item', 'v269T', 'v269Lab', 'v269Load', 'v269Save', 'v269Render', 'v269PickerPaint', 'v269Toggle', 'v269Remove']) + r'''
var out = {};
out.def = v269Load();
out.ico = v269Item('prep') ? v269Item('prep').ico : '';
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
    q = json.loads(quickjs.Context().eval(Q))
except Exception as exc:  # noqa: BLE001
    q = {}
    print('  quickjs(v269) 오류:', str(exc)[:300])
check('기본값 — 저장이 없으면 기본 3개 [alltools, airport, prep] · prep 아이콘 🧳',
      q.get('def') == ['alltools', 'airport', 'prep'] and q.get('ico') == '🧳', str(q.get('def')))
check('3개일 때 ＋ 추가(toggle live) → 안 들어가고 「3개까지」 토스트',
      q.get('t1') is False and '3개까지' in (q.get('fullToast') or ''), str(q.get('fullToast')))
check('꾹 눌러 끌어내기(remove prep) → 2개 · 그 뒤 toggle live → 3개 [alltools,airport,live]',
      q.get('r1') is True and q.get('afterR1') == ['alltools', 'airport'] and q.get('t2') is True
      and q.get('afterT2') == ['alltools', 'airport', 'live'], str(q.get('afterT2')))
check('이미 있는 live 를 다시 toggle → 빠진다(2개) · 없는 id remove → false',
      q.get('t3') is True and q.get('afterT3') == ['alltools', 'airport'] and q.get('r2') is False, str(q.get('afterT3')))
check('저장된 목록 정리 — 모르는 id·중복은 버리고 최대 3개만 ([live, diary, call])',
      q.get('clean') == ['live', 'diary', 'call'], str(q.get('clean')))

if os.path.exists(ASSETS):
    check('index.html == android/app/src/main/assets/index.html 바이트 일치', open(ASSETS, 'rb').read() == open(path, 'rb').read())

print('\n' + '=' * 74)
if fails:
    print('v270 실패 %d / %d' % (len(fails), checks[0]))
    for x in fails:
        print('  -', x)
    sys.exit(1)
print('v270 %d개 검사 전부 통과 ✅' % checks[0])
