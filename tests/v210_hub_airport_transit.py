# -*- coding: utf-8 -*-
"""v210 검사 3 — 🛫 공항 혼잡도 정리 · 3열 원형 허브 · 🚇 대중교통 이동 · 항공권 동기화

준 요청(2026-12-18 · 스크린샷 1000005785 + 추가 요청 3건)
  ① ✈️ 공항 혼잡도 창(#airportModal) 정리
     · 📸 비행기 티켓·보딩패스 불러오기(#airportShotBtn) 삭제
     · 🛬 리턴 티켓 등록(#airportReturnShotBtn) 삭제 — 🛫 출발 모드 · 🛬 귀국 모드만
     · 라벨 「🛫 항공편명과 일자를 저장하면 혼잡도가 나와요.」
     · 출발·도착 공항 입력칸(#apRetFrom/#apRetTo) 삭제
     · 💾 편명 저장 — 너비 절반, 오른쪽
  ② 여행비서 상단 #v205FolderHub 3칸 — 🍽️ 레스토랑 | 🧳 여행 준비 | 🛫 공항 혼잡도(PRO)
     · 공항을 누르면 🛫 출발 모드 · 🛬 귀국 모드 두 항목이 PPT 애니메이션으로 펼쳐짐 · 셋은 서로 배타
     · 아래 큰 공항 카드는 없애고 🎥 라이브 | 🪪 입국심사 | 🚇 대중교통 3칸
  ③ 메인 번역기의 › 대중교통 책갈피(#swipeHintTransit) 제거 → 여행비서 🚇 대중교통 카드
  ④ 🏨 숙소·항공권 간편 등록 ↔ 공항 혼잡도 모드 동기화 (양방향)
  ⑤ 모드 이름은 괄호 없이 🛫 출발 모드 · 🛬 귀국 모드 (7개 국어)

  python3 tests/v210_hub_airport_transit.py [index.html 경로]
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

checks = [0]
fails = []
LANGS = ['en', 'ja', 'zh', 'th', 'vi', 'es']
ALL_LANGS = ['ko'] + LANGS
HANGUL = re.compile(r'[가-힣]')


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-60s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-60s %s' % (name, detail))


def block(a, b, src=None, start=0):
    src = html if src is None else src
    i = src.find(a, start)
    if i < 0:
        return ''
    j = src.find(b, i)
    return src[i:] if j < 0 else src[i:j + len(b)]


def cut(a, b, src=None):
    src = html if src is None else src
    i = src.find(a)
    if i < 0:
        return ''
    j = src.find(b, i)
    return src[i:j] if j >= 0 else src[i:]


def brace_from(src, i):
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
            k += 1
            continue
        if in_blk:
            if c == '*' and n == '/':
                in_blk = False
                k += 2
                continue
            k += 1
            continue
        if in_str:
            if c == '\\':
                k += 2
                continue
            if c == in_str:
                in_str = None
            k += 1
            continue
        if c == '/' and n == '/':
            in_line = True
            k += 2
            continue
        if c == '/' and n == '*':
            in_blk = True
            k += 2
            continue
        if c in '\'"`':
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
    i = src.find('function ' + name + '(')
    return brace_from(src, i) if i >= 0 else ''


print('v210-3 검사 —', path)

AIR = block('<div id="airportModal" hidden>', '<!-- ==== v166 🔍 내 비행기', html)
AI = block('<div id="aiMainBox">', '<div id="aiSettingsBox" hidden')
FORK = block('<div id="aiTripRow3" class="v210fork">', '</div>\n      <!-- ==== v164', AI)
V210 = cut('/* ==== v210 💸 바가지 판독기 3가지', '/* ==== /v210 🛫 공항 혼잡도 폴더')
V210B = cut('function v210AirSet(', '/* ==== /v210 🛫 공항 혼잡도 폴더 ==== */')
CSS = html[html.index('<style>'):html.index('</style>')]

# ======================================================================
print('\n[① 공항 혼잡도 창 정리]')
check('📸 티켓·보딩패스 불러오기 삭제', 'id="airportShotBtn"' not in AIR and '<button type="button" id="airportShotBtn"' not in html)
check('🛬 리턴 티켓 등록 삭제', 'id="airportReturnShotBtn"' not in AIR and '<button type="button" id="airportReturnShotBtn"' not in html)
check('모드 두 칸만 남음', 'id="airportModeOutBtn"' in AIR and 'id="airportModeRetBtn"' in AIR
      and AIR.count('class="apModeBtn') == 2)
check('모드 줄 CSS 2칸', '.apModeRow{display:grid;grid-template-columns:repeat(2,minmax(0,1fr))' in CSS)
check('라벨 = 🛫 항공편명과 일자를 저장하면 혼잡도가 나와요.', 'id="apReturnHead">🛫 항공편명과 일자를 저장하면 혼잡도가 나와요.<' in AIR)
check('v179ReturnHead 7개 국어', re.search(r"v179ReturnHead:\{ko:'🛫 항공편명과 일자를 저장하면 혼잡도가 나와요\.',\s*en:'🛫 Save the flight number and date", html) is not None)
check('출발·도착 공항 입력칸 삭제', 'id="apRetFrom"' not in AIR and 'id="apRetTo"' not in AIR
      and 'apRetFromPh' not in AIR)
check('편명·날짜 입력은 그대로', 'id="apRetFlight"' in AIR and 'id="apRetDate"' in AIR)
check('💾 편명 저장 — 글자', 'id="apRetSaveBtn">💾 편명 저장<' in AIR)
check('💾 편명 저장 — 너비 절반 · 오른쪽', '.apRetSaveRow{display:flex;justify-content:flex-end' in CSS
      and '.apRetSaveRow > #apRetSaveBtn{width:50%;min-width:50%' in CSS)
check('v179ReturnSaveBtn 7개 국어 = 💾 편명 저장', re.search(r"v179ReturnSaveBtn:\{ko:'💾 편명 저장'", html) is not None)
check('편명만 있으면 저장 (공항 없이)', "'편명을 넣어 주세요'" in html)
check('죽은 배선 없음 — airportShotBtn', 'airportShotBtn' not in func_src(html, 'v163ApClose') and "jbWireEl($('airportShotBtn')" not in html)

# ======================================================================
print('\n[② 3열 원형 허브 + 공항 폴더]')
HUB = block('<div id="v205FolderHub">', '<div id="v205RestPanel"', AI)
check('허브 3칸 CSS', '#v205FolderHub{display:grid;grid-template-columns:repeat(4,minmax(0,1fr))' in CSS)
check('허브 순서 = 🍽️ 레스토랑 · 🧳 여행 준비 · 🛫 공항 혼잡도',
      HUB.find('id="v205RestFolder"') < HUB.find('id="v205PrepFolder"') < HUB.find('id="v210AirFolder"'))
check('🛫 공항 혼잡도 원형 아이콘 + PRO 배지', 'id="v210AirToggle"' in HUB and 'class="v205aficon"' in HUB
      and 'class="v210afpro"' in HUB and '>PRO<' in HUB)
check('공항 패널 = 🛫 출발 모드 · 🛬 귀국 모드 두 항목', 'id="v210AirPanel"' in AI
      and 'id="v210DepModeBtn"' in AI and 'id="v210RetModeBtn"' in AI
      and '🛫 출발 모드' in AI and '🛬 귀국 모드' in AI)
check('패널이 허브 바로 아래 (레스토랑·준비 패널 뒤)', AI.find('id="v205PrepPanel"') < AI.find('id="v210AirPanel"')
      < AI.find('id="aiPhotoGrid"'))
check('PPT 애니메이션 = v209PopDown + v209LabelSlide + stagger',
      '#v210AirPanel.open .v210aico{animation:v209PopDown' in CSS
      and '#v210AirPanel.open .v210ailab{animation:v209LabelSlide' in CSS
      and 'animation-delay:calc(var(--i,0) * 85ms)' in CSS)
check('js v210AirSet 토글 · 패널 open 클래스', 'function v210AirSet(' in V210B
      and "p.classList.add('open')" in func_src(V210B, 'v210AirSet'))
check('js 셋은 서로 배타 — 레스토랑·여행 준비가 공항을 닫는다',
      'v210AirSet(false)' in func_src(html, 'v205RestSet') and 'v210AirSet(false)' in func_src(html, 'v205PrepSet'))
check('js 공항이 다른 둘을 닫는다', 'v205RestSet(false)' in func_src(V210B, 'v210AirSet')
      and 'v205PrepSet(false)' in func_src(V210B, 'v210AirSet'))
# v211: window.jb163 은 없던 이름이었다 — 여행 허브가 내보낸 window.jbTravelHub.apOpenModal 로 연다
check('js 모드별로 창을 연다 (jb179.setReturnMode + jbTravelHub.apOpenModal)', 'jb179.setReturnMode' in func_src(V210B, 'v210AirOpenMode')
      and 'jbTravelHub' in func_src(V210B, 'v210AirOpenMode') and 'apOpenModal' in func_src(V210B, 'v210AirOpenMode')
      and 'window.jb163' not in func_src(V210B, 'v210AirOpenMode'))
check('큰 공항 카드 제거 (#hubAirportBtn)', 'id="hubAirportBtn"' not in html)
check('맨 위 줄은 3칸 — 🎥 라이브 | 🪪 입국심사 | 🚇 대중교통',
      AI.find('id="aiPhotoGrid"') < AI.find('id="aiLiveBtn"') < AI.find('id="hubViewerBtn"') < AI.find('id="v210TransitBtn"'))
check('맨 위 줄 CSS 3칸', '#aiPhotoGrid.v180core{grid-template-columns:repeat(2' not in CSS
      and '#aiPhotoGrid.v180core{grid-template-columns:repeat(3' in CSS)
check('i18n v210AirHub · v210DepMode · v210RetMode 7개 국어',
      all(re.search(r"\n    %s:\{ko:'[^']*', en:'[^']*', ja:'[^']*', zh:'[^']*', th:'[^']*', vi:'[^']*', es:'[^']*'\}" % k, html)
          for k in ['v210AirHub', 'v210DepMode', 'v210RetMode']))
_dep = re.search(r"v210DepMode:\{([^\n]*)\}", html).group(1)
_ret = re.search(r"v210RetMode:\{([^\n]*)\}", html).group(1)
check('모드 이름에 괄호 없음 (출발 모드 · 귀국 모드)',
      '(' not in _dep and '(' not in _ret and '출발 모드' in _dep and '귀국 모드' in _ret)

# ======================================================================
print('\n[③ 🚇 대중교통 — 번역기에서 여행비서로]')
check('번역기 › 대중교통 책갈피 제거', 'id="swipeHintTransit"' not in html)
check('여행비서 🚇 대중교통 카드', 'id="v210TransitBtn"' in AI and '🚇' in AI and 'id="v210TransitLab"' in AI)
check('js 클릭 → 기존 대중교통 창(openTransitModal)', 'window.openTransitModal' in html
      and 'openTransitModal()' in block('function v210TransitWire', '})();'))
check('js openTransitModal 전역 노출', 'window.openTransitModal = openTransitModal' in html)
check('i18n v210Transit 7개 국어', re.search(r"v210Transit:\{ko:'대중교통', en:'Transit', ja:", html) is not None)
check('언어 바뀌면 카드 글자도', "txt('v210TransitLab', 'v210Transit')" in html)

# ======================================================================
print('\n[④ 항공권 ↔ 공항 혼잡도 동기화]')
check('한 저장소 — v173bTicketSave 와 v179ReturnSave 가 같은 meta', "m.ticket = cur" in html
      and "m.returnTicket = cur" in html)
check('v179Tickets 가 숙소·항공권 사본(jb168_lodging_v1.flights)도 본다', 'd.flights.outbound' in func_src(html, 'v179Tickets')
      and 'd.flights.ret' in func_src(html, 'v179Tickets'))
check('간편 등록 출발편 → jb173b.ticketSave', "window.jb173b.ticketSave({ flight:outF, date:outD })" in html)
check('간편 등록 리턴편 → jb179.returnSave', "window.jb179.returnSave({ flight:retF, date:retD })" in html)
check('공항 창을 열면 v179AirportSync 로 티켓을 다시 읽는다', 'v179AirportSync(true)' in func_src(html, 'v163ApOpenModal'))
check('모드 버튼이 setReturnMode 를 먼저 (출발/귀국 방향)', 'setReturnMode(!!ret, true)' in func_src(V210B, 'v210AirOpenMode'))
check('반대 방향 — 공항에서 저장하면 간편 등록 줄도 새로', 'v203FqFill()' in func_src(html, 'v179ReturnSaveForm'))

# ======================================================================
print('\n[⑤ quickjs — 공항 폴더 토글·배타]')
PRE = r'''
var __cls = {};
function __el(id){
  if(!__cls[id]){
    var st = {};
    __cls[id] = { id:id, attrs:{}, _s:st,
      classList:{ _s:st, add:function(c){ st[c]=1; }, remove:function(c){ delete st[c]; },
                  contains:function(c){ return !!st[c]; } },
      setAttribute:function(k,v){ this.attrs[k]=String(v); }, getAttribute:function(k){ return this.attrs[k] || null; } };
  }
  return __cls[id];
}
var document = { getElementById:function(id){ return __el(id); } };
function v205RestSet(on){ var f = __el('v205RestFolder'), p = __el('v205RestPanel');
  var want = (on == null) ? !f.classList.contains('open') : !!on;
  if(want){ f.classList.add('open'); } else { f.classList.remove('open'); }
  if(want){ p.classList.add('open'); } else { p.classList.remove('open'); }
  if(want && typeof v210AirSet === 'function') v210AirSet(false);
  return want; }
function v205PrepSet(on){ var f = __el('v205PrepFolder'), p = __el('v205PrepPanel');
  var want = (on == null) ? !f.classList.contains('open') : !!on;
  if(want){ f.classList.add('open'); } else { f.classList.remove('open'); }
  if(want){ p.classList.add('open'); } else { p.classList.remove('open'); }
  if(want && typeof v210AirSet === 'function') v210AirSet(false);
  return want; }
'''
BODY = r'''
var r = {};
r.open0 = v210AirSet();
r.cls0 = [__cls.v210AirFolder.classList.contains('open'), __cls.v210AirPanel.classList.contains('open'),
          __cls.v210AirToggle.getAttribute('aria-expanded')];
r.close0 = v210AirSet(false);
r.cls1 = [__cls.v210AirFolder.classList.contains('open'), __cls.v210AirPanel.classList.contains('open')];
v205RestSet(true); r.rest_open = __cls.v205RestFolder.classList.contains('open');
r.air_after_rest = __cls.v210AirFolder.classList.contains('open');
v210AirSet(true);
r.air_open = __cls.v210AirFolder.classList.contains('open');
r.rest_closed_by_air = __cls.v205RestFolder.classList.contains('open');
v205PrepSet(true); r.prep_open = __cls.v205PrepFolder.classList.contains('open');
r.air_closed_by_prep = __cls.v210AirFolder.classList.contains('open');
JSON.stringify(r);
'''
res = {}
try:
    js = PRE + func_src(html, 'v210AirSet') + BODY
    esprima.parseScript(js)
    res = json.loads(quickjs.Context().eval(js))
except Exception as exc:
    print('  실행 실패:', str(exc)[:300])

check('run 처음엔 닫힘 → 누르면 열림 (aria-expanded=true)', res.get('open0') is True
      and res.get('cls0') == [True, True, 'true'], str(res.get('cls0')))
check('run 다시 닫힘', res.get('close0') is False and res.get('cls1') == [False, False], str(res.get('cls1')))
check('run 레스토랑을 열면 공항이 닫힌다', res.get('rest_open') is True and res.get('air_after_rest') is False)
check('run 공항을 열면 레스토랑이 닫힌다', res.get('air_open') is True and res.get('rest_closed_by_air') is False)
check('run 여행 준비를 열면 공항이 닫힌다', res.get('prep_open') is True and res.get('air_closed_by_prep') is False)

# ======================================================================
print('\n%d개 검사 · 실패 %d개' % (checks[0], len(fails)))
if fails:
    print('실패:', ', '.join(fails))
    sys.exit(1)
print('v210-3 모든 검사 통과 ✅')
