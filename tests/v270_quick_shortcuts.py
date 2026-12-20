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
check('gradle versionCode 270 · versionName 1.0.70', vc is not None and int(vc.group(1)) == 270 and vn is not None and vn.group(1) == '1.0.70')
cards = re.findall(r'✨ June bee v270 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v270 공지 7개 국어 · 비한국어 한글 0건 · 한국어에 카메라/바로가기/최대 4개',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)]
      and all(k in cards[0] for k in ['하위 폴더', '바로가기', '최대 4개']), str(len(cards)))
check('v270 공지가 각 언어 맨 위', html.count('✨ June bee v270 ') == 7
      and html.find('✨ June bee v270 ') < html.find('✨ June bee v268 ')
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v270 " % lg) in html for lg in LANGS))

print('\n[② 자리 — 카메라·앨범·낙서장·녹음기를 「📷 카메라」 하나로 + 옆으로 열리는 하위 폴더]')
check('큰 사진 줄 숨김 — #v178PhotoRow{display:none !important} · 요소(#v178CamBtn·#v178AlbumBtn)는 남겨 둔다(전체 도구가 누른다)',
      '#v178PhotoRow{display:none !important}' in html and 'id="v178CamBtn"' in html and 'id="v178AlbumBtn"' in html)
check('맨 아래 도구줄의 카메라·낙서장·녹음기 버튼은 숨김(#camHandle,#padHandle,#recHandle{display:none !important}) — 여기로 모았다',
      '#camHandle,#padHandle,#recHandle{display:none !important}' in html
      and 'id="camHandle"' in html and 'id="padHandle"' in html and 'id="recHandle"' in html)
ip = html.find('id="v178PhotoRow"'); iq = html.find('id="v269QuickRow"'); ic = html.find('id="v269CamBar"')
check('#v269CamBar(📷 카메라 토글 + #v269CamFolder) 가 사진 줄 자리 · 그 아래 #v269QuickRow',
      ic > ip and iq > ic and iq - ic < 1600
      and 'id="v269CamBtn"' in html and 'aria-expanded="false"' in html and 'aria-controls="v269CamFolder"' in html
      and 'id="v269CamFolder"' in html and 'id="v269CamItem"' in html and 'id="v269AlbumItem"' in html
      and 'id="v269PadItem"' in html and 'id="v269RecItem"' in html)
fold = cut('#v269CamFolder{', '}', html)
check('옆으로 스르륵 — #v269CamFolder max-width 0 → .on 460px · opacity · transition max-width .3s · .on 에서 margin-left 0',
      'max-width:0' in fold and 'overflow:hidden' in fold and 'transition:max-width .3s' in fold
      and '#v269CamFolder.on{max-width:460px;opacity:1;margin-left:0}' in html and '#v269CamFolder .btbtn{flex:0 0 auto}' in html)
check('하위 폴더 항목 = 카메라 · 앨범 · 낙서장 · 녹음기 → clickId(camHandle · v178AlbumBtn · padHandle · recHandle) 후 폴더 닫힘',
      "item('v269CamItem', 'camHandle');" in html and "item('v269AlbumItem', 'v178AlbumBtn');" in html
      and "item('v269PadItem', 'padHandle');" in html and "item('v269RecItem', 'recHandle');" in html
      and 'clickId(target); close();' in html and "btn.setAttribute('aria-expanded', on ? 'true' : 'false');" in html)
qbtn = cut('.v269qbtn{', '}', html); qico = cut('.v269qbtn .v269qico{', '}', html)
check('작게 — .v269qbtn 32px · .v269qico 30px 원(border-radius:50%) · 14.5px 이모지 · 도구줄 아이콘도 10.5px/4px 8px (번역기 공간 최대)',
      'width:32px;height:32px' in qbtn and 'width:30px;height:30px' in qico and 'border-radius:50%' in qico and 'font-size:14.5px' in qico
      and '#v269CamBar .btbtn{padding:4px 8px;font-size:10.5px}' in html
      and '#v269CamBar{display:flex;align-items:center;justify-content:center;gap:4px;padding:2px 10px 0;margin:0}' in html)
check('<section id="v269QuickRow"> · 고르기 창 #v269Picker · #v269PickerGrid · #v269PickerClose 마크업',
      'id="v269Picker"' in html and 'id="v269PickerGrid"' in html and 'id="v269PickerClose"' in html and 'id="v269PickerTitle"' in html)

print('\n[③ 기능 — 최대 4개 · ＋ 추가 · 꾹 눌러 끌어내면 빠짐]')
check('V269_MAX 4 · V269_KEY jb269_quick_row_v1 · 기본 4개 = live·diary·call·viewer',
      "var V269_KEY = 'jb269_quick_row_v1';" in html and 'var V269_MAX = 4;' in html
      and "var V269_DEF = ['live', 'diary', 'call', 'viewer'];" in html)
items = re.findall(r"\{ id:'(\w+)',\s+ico:'([^']+)',\s+k:'(\w+)'", cut('var V269_ITEMS = [', '];', html))
check('비서 기능 후보 14개 — live·diary·call·viewer·transit·alltools·taxi·fx·sos·airport·nearby·michelin·cam·album (아이콘·i18n 키)',
      len(items) == 14 and [x[0] for x in items][:6] == ['live', 'diary', 'call', 'viewer', 'transit', 'alltools'], str(len(items)))
check('꾹 누르기 0.38초(380ms) → armed · 14px 넘게 움직이면 취소 · armed 뒤 24px 넘게 끌면 v269Remove · 클릭은 1번 삼킴(suppress)',
      '}, 380);' in html and '> 14' in html and '>= 24' in html and 'v269Remove(d.id)' in html and 'suppress = true' in html)
check('＋ 버튼(#v269AddBtn)은 4개 미만일 때만 그리고 누르면 v269PickerOpen · 고르기 타일 tap → v269Toggle (있으면 빼고 없으면 넣기)',
      'id="v269AddBtn"' in html and 'if(arr.length < V269_MAX){' in html and 'v269PickerOpen(); return;' in html
      and "data-v269-pick" in html and "v269Toggle(n.getAttribute('data-v269-pick'))" in html)
for k in ['v269AddBtn', 'v269PickTitle', 'v269PickHint', 'v269Full', 'v269Removed']:
    row = cut('    ' + k + ':{', '},', html)
    langs = re.findall(r"(?:^|[{,\s])(ko|en|ja|zh|th|vi|es):'((?:[^'\\]|\\.)*)'", row)
    d = dict(langs)
    ok = set(d.keys()) == set(LANGS) and all(d.get(l) for l in LANGS) and not any(HANGUL.search(d[l]) for l in LANGS[1:])
    check('i18n %s — 7개 국어 · 비한국어 한글 0' % k, ok, str(list(d.keys()))[:60])

print('\n[④ quickjs — 저장·추가·빼기·4개 제한]')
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
out.ico = v269Item('diary') ? v269Item('diary').ico : '';
out.t1 = v269Toggle('taxi');
out.fullToast = __toasts[__toasts.length - 1] || '';
out.r1 = v269Remove('viewer');
out.afterR1 = v269Load();
out.t2 = v269Toggle('taxi');
out.afterT2 = v269Load();
out.t3 = v269Toggle('taxi');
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
check('기본값 — 저장이 없으면 기본 4개 [live, diary, call, viewer] · diary 아이콘 📸',
      q.get('def') == ['live', 'diary', 'call', 'viewer'] and q.get('ico') == '📸', str(q.get('def')))
check('4개일 때 ＋ 추가(toggle taxi) → 안 들어가고 「4개까지」 토스트',
      q.get('t1') is False and '4개까지' in (q.get('fullToast') or ''), str(q.get('fullToast')))
check('꾹 눌러 끌어내기(remove viewer) → 3개 · 그 뒤 toggle taxi → 4개 [live,diary,call,taxi]',
      q.get('r1') is True and q.get('afterR1') == ['live', 'diary', 'call'] and q.get('t2') is True
      and q.get('afterT2') == ['live', 'diary', 'call', 'taxi'], str(q.get('afterT2')))
check('이미 있는 taxi 를 다시 toggle → 빠진다(3개) · 없는 id remove → false',
      q.get('t3') is True and q.get('afterT3') == ['live', 'diary', 'call'] and q.get('r2') is False, str(q.get('afterT3')))
check('저장된 목록 정리 — 모르는 id·중복은 버리고 최대 4개만 ([live, diary, call, viewer])',
      q.get('clean') == ['live', 'diary', 'call', 'viewer'], str(q.get('clean')))

if os.path.exists(ASSETS):
    check('index.html == android/app/src/main/assets/index.html 바이트 일치', open(ASSETS, encoding='utf-8').read() == html)

print('\n' + '=' * 74)
if fails:
    print('v270 실패 %d / %d' % (len(fails), checks[0]))
    for x in fails:
        print('  -', x)
    sys.exit(1)
print('v270 %d개 검사 전부 통과 ✅' % checks[0])
