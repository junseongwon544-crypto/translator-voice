# -*- coding: utf-8 -*-
"""v202 검사 — ① 판독기 레이아웃 개편 ② 메뉴판 세금·팁/저장 단추 겹침 ③ 홈 위젯 반반 두 단추

준 요청(2026-12-18, 스크린샷 4장)
  ① "영수증 찍으면 주문한 메뉴·영수증 사진이 화면을 다 먹는다 · 대조 결과는 맨 위 요약만"
       → 🍽️ 주문한 메뉴 카드는 영수증이 있으면 접힘 (제목 줄을 누르면 펼침)
       → 📷 영수증 사진은 '보기' 막대만 두고 접힘
       → 🔎 대조 결과는 맨 위 요약 + 🔴/🟡/🟢 배지만, 금액·품목 줄은 '▸ 자세히 보기'
       → 대조 결과 블록을 🧾 영수증 목록 위로 옮긴다 (찍기·앨범·대조 단추 영역과 목록 사이)
  ② "메뉴판 주문 고르기 화면에서 세금·팁 칸과 💾 저장 단추가 메뉴를 가리고 찌그러진다"
       → 세금·팁 칸을 스크롤 영역 밖 하단 막대로 (기본 접힘 · 펼쳐도 52vh 까지)
       → 💾 주문 내역 저장 단추는 한 줄 전체 (세로로 서던 것 수정)
  ③ "위젯 아래 📸 카메라 번역 · ✈️ 공항 반반으로 나란히"
       → widget_quick_translate.xml 아래 줄 = 0dp + layout_weight=1 두 칸 · 각각 PendingIntent

  python3 tests/v202_receipt_fold_widget.py [index.html 경로]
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
ANDROID = os.path.join(ROOT, 'android')
GRADLE = os.path.join(ANDROID, 'app', 'build.gradle.kts')
GRADLE_TXT = open(GRADLE, encoding='utf-8').read() if os.path.exists(GRADLE) else ''
KT = os.path.join(ANDROID, 'app', 'src', 'main', 'java', 'com', 'junseongwon',
                  'translatorvoice', 'QuickTranslateWidget.kt')
KT_TXT = open(KT, encoding='utf-8').read() if os.path.exists(KT) else ''
WXML = os.path.join(ANDROID, 'app', 'src', 'main', 'res', 'layout', 'widget_quick_translate.xml')
WXML_TXT = open(WXML, encoding='utf-8').read() if os.path.exists(WXML) else ''
STRINGS = os.path.join(ANDROID, 'app', 'src', 'main', 'res', 'values', 'strings.xml')
STR_TXT = open(STRINGS, encoding='utf-8').read() if os.path.exists(STRINGS) else ''
CAM_BG = os.path.join(ANDROID, 'app', 'src', 'main', 'res', 'drawable', 'widget_cam_bg.xml')

fails = []
checks = [0]
LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-58s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-58s %s' % (name, detail))


def _brace_src(src, needle):
    i = src.find(needle)
    if i < 0:
        return ''
    j = src.find('{', i)
    depth, k, in_str = 0, j, None
    while k < len(src):
        c = src[k]
        if in_str:
            if c == '\\':
                k += 2
                continue
            if c == in_str:
                in_str = None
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
    return _brace_src(src, 'function ' + name + '(')


def block(a, b, src=None, start=0):
    src = html if src is None else src
    i = src.find(a, start)
    if i < 0:
        return ''
    j = src.find(b, i)
    return src[i:] if j < 0 else src[i:j + len(b)]


MODAL = block('<div id="ripoffModal" hidden>', '<!-- ==== /v157 💸 바가지 판독기 ==== -->')
PANE = block('<div id="ripoffPaneCheck" hidden>', '<!-- /#ripoffPaneCheck -->')
S0 = html.find('/* ==== v186 🍽️ 주문 메뉴 · 영수증 대조 + 자동 지출')
S1 = html.find('/* ==== /v186 🍽️ 주문 메뉴 · 영수증 대조 + 자동 지출 ==== */')
BLK = html[S0:S1] if 0 <= S0 < S1 else ''
MENU_MODAL = block('<div id="menuFullModal" hidden>', '<!-- ==== /v142 🍽️ 메뉴 번역판 전체화면 ==== -->')

print('v202 검사 —', path)

# ======================================================================
# ① 판독기 — 새 부품 · 순서
# ======================================================================
print('\n[① 판독기 마크업]')
for i in ['v186MenuFold', 'v186MenuBody', 'v186MenuFoldSum', 'v186MenuCaret',
          'v186RcpPhotoBox', 'v186RcpPhotoToggle', 'v186RcpPhotoLab',
          'v186RcpPhotoCaret', 'v186RcpImg', 'v186DetailToggle', 'v186DetailLab', 'v186DetailBody',
          'v186RcpCard', 'v186RcpListHead', 'v186Summary', 'v186Verdict', 'v186Diff',
          'v186ResultRows', 'v186AiAns']:
    check('id ' + i, ('id="%s"' % i) in MODAL)

check('주문한 메뉴 제목이 접기 단추', PANE.find('<button type="button" class="v186head v186fold" id="v186MenuFold"') >= 0
      and 'aria-expanded="true"' in PANE, 'v186MenuFold')
check('제목 단추가 aria-controls 로 본문을 가리킨다', 'aria-controls="v186MenuBody"' in PANE)
check('주문 카드 본문이 한 덩이 (#v186MenuBody)', PANE.find('id="v186MenuBody"') < PANE.find('id="v186MenuRows"')
      < PANE.find('id="v186MenuEditBtn"'), '목록·합계·단추 전부')
# v210: 영수증 찍기 카드·찍기/앨범 단추·대조 단추는 없애고 사진 입력만 hidden 으로 남긴다
check('v210 영수증 찍기 카드 제거 · 사진 입력만 남김', 'id="v186RcpShotCard"' not in PANE
      and 'id="v186RcpCamBtn"' not in PANE and 'id="v186RcpAlbumBtn"' not in PANE
      and 'id="v186CheckBtn"' not in PANE and 'id="v186RcpCamInput"' in PANE, 'hidden input 유지')
check('영수증 사진은 접힌 상자 안 (#v186RcpPhotoBox > #v186RcpImg)',
      PANE.find('id="v186RcpPhotoBox"') < PANE.find('id="v186RcpPhotoToggle"') < PANE.find('id="v186RcpImg"'))
check('사진 단추 aria-expanded=false (기본 접힘)', 'id="v186RcpPhotoToggle" aria-expanded="false"' in PANE)
check('상세 본문이 금액·품목·AI 답을 감싼다 (#v186DetailBody)',
      PANE.find('id="v186DetailToggle"') < PANE.find('id="v186DetailBody"') < PANE.find('id="v186Diff"')
      < PANE.find('id="v186ResultRows"') < PANE.find('id="v186AiAns"'), 'v186Diff → rows → AI 답')
check('상세 단추 aria-expanded=false (기본 접힘)', 'id="v186DetailToggle" aria-expanded="false"' in PANE)
check('요약이 배지보다 먼저 (맨 위)', PANE.find('id="v186Summary"') < PANE.find('id="v186Verdict"'))
check('대조 결과가 영수증 목록 위로 왔다', PANE.find('id="v186Result"') < PANE.find('id="v186RcpCard"'))
check('v210 대조 결과가 주문 카드 아래 · 영수증 품목 위', PANE.find('id="v186MenuCard"') < PANE.find('id="v186Result"')
      < PANE.find('id="v186RcpCard"'), '주문 → 결과 → 품목')
check('영수증 품목 카드는 기본 숨김 (#v186RcpCard hidden)', 'id="v186RcpCard" hidden' in PANE)
check('품목 카드 제목 = 영수증 품목', 'id="v186RcpListHead">영수증 품목<' in PANE)
check('품목 목록이 결과 아래에 남아 있다', PANE.find('id="v186RcpRows"') > PANE.find('id="v186Result"'))
check('v210 진행 표시(링·1️⃣2️⃣)는 품목 카드 아래에서 보인다', PANE.find('id="v186RcpCard"') < PANE.find('id="v186RcpRing"')
      and PANE.find('id="v186RcpRing"') < PANE.find('id="v186RcpBusy"'))

print('\n[① CSS]')
check('접기 제목 단추가 단추 모양을 벗는다', '.v186head.v186fold{' in html and 'background:none' in html)
check('접힌 카드는 본문을 숨긴다', '#v186MenuCard.folded #v186MenuBody{display:none}' in html)
check('접힌 줄에 개수·금액 자리', '.v186folds{' in html and '.v186folds[hidden]{display:none}' in html)
check('사진 상자 숨김 규칙', '#v186RcpPhotoBox[hidden]{display:none}' in html
      and '#v186RcpPhotoBox.on #v186RcpImg{max-height:52vh}' in html)
check('상세 본문 숨김 규칙', '#v186DetailBody[hidden]{display:none}' in html)
check('품목 카드 숨김 규칙', '#v186RcpCard[hidden]{display:none}' in html)
check('사진·상세 단추 44px 터치', '#v186RcpPhotoToggle{display:flex;align-items:center;gap:6px;width:100%;min-height:44px' in html
      and '#v186DetailToggle{display:block;width:100%;min-height:44px' in html)
check('어두운 화면 규칙', 'html[data-theme="dark"] #v186RcpPhotoToggle' in html)

# ======================================================================
# ② 메뉴판 — 세금·팁 · 저장 단추
# ======================================================================
print('\n[② 메뉴판 레이아웃]')
check('세금·팁 칸이 스크롤 밖 하단 막대',
      MENU_MODAL.find('id="menuFullScroll"') < MENU_MODAL.find('id="menuFullCalc"')
      < MENU_MODAL.find('id="menuFullBar"'))
check('예전처럼 목록 위에 겹치지 않는다 (sticky 제거)',
      '#menuFullCalc{position:relative;z-index:1;flex:0 0 auto' in html
      and '#menuFullCalc{position:sticky' not in html.replace(
          '  /* ==== /v144 menu calc css ==== */', '').replace('#menuFullCalc{position:relative', '#'), '')
check('펼쳐도 화면 절반 이하 (max-height:42vh·스스로 스크롤)',
      'max-height:42vh;overflow-y:auto' in html)
check('접힘 기본 — 손으로 정한 적 없으면 접힘 (mfcFoldStored)',
      'function mfcFoldStored(' in html and 'mfcFoldStored() ? mfcFoldGet() : true' in html)
check('💾 주문내역 저장 버튼/바 완전 제거', '#menuFullSaveWrap' not in html
      and '#menuFullSaveBtn' not in html and 'menuFullSaveHint' not in html
      and "saveOrder:'" not in html)
check('주문 금액 줄은 계산 막대와 아래 버튼줄 사이',
      MENU_MODAL.find('id="menuFullCalc"') < MENU_MODAL.find('id="menuFullOrderSum"')
      < MENU_MODAL.find('id="menuFullBar"'))
check('주문 금액 줄 — ➕ 추가 주문 금액 / 🧾 주문 총 금액',
      'id="mfosumAddLab"' in MENU_MODAL and 'id="mfosumAddTx"' in MENU_MODAL
      and 'id="mfosumTotLab"' in MENU_MODAL and 'id="mfosumTotTx"' in MENU_MODAL
      and 'id="menuFullOrderSum" hidden' in MENU_MODAL)

# ======================================================================
# ③ 위젯 — 아래 줄 반반
# ======================================================================
print('\n[③ 홈 위젯 반반 두 단추]')
check('xml: widgetCamBtn · widgetAirportBtn', 'id="@+id/widgetCamBtn"' in WXML_TXT
      and 'id="@+id/widgetAirportBtn"' in WXML_TXT)
CAM_BLOCK = block('id="@+id/widgetCamBtn"', '/>', src=WXML_TXT)
AIR_BLOCK = block('id="@+id/widgetAirportBtn"', '/>', src=WXML_TXT)
check('xml: 카메라 단추 = 0dp + weight 1', 'android:layout_width="0dp"' in CAM_BLOCK
      and 'android:layout_weight="1"' in AIR_BLOCK)
check('xml: 공항 단추도 weight 1 (반반)', 'android:layout_width="0dp"' in AIR_BLOCK
      and 'android:layout_weight="1"' in CAM_BLOCK)
check('xml: 가로 한 줄 안 (LinearLayout horizontal)',
      WXML_TXT.rfind('android:orientation="horizontal"', 0, WXML_TXT.find('id="@+id/widgetCamBtn"')) > 0)
check('xml: 두 단추가 마이크 줄 아래', WXML_TXT.find('widgetRightBtn') < WXML_TXT.find('widgetCamBtn')
      < WXML_TXT.find('widgetAirportBtn'))
check('xml: 카메라 단추 글자 @string/widget_quick_cam', 'android:text="@string/widget_quick_cam"' in CAM_BLOCK)
check('xml: 공항 단추 minHeight 38dp 그대로', 'minHeight="38dp"' in AIR_BLOCK)
check('strings: 📸 카메라 번역', '<string name="widget_quick_cam">📸 카메라 번역</string>' in STR_TXT)
check('drawable: widget_cam_bg', os.path.exists(CAM_BG))
check('kt: cameraIntent · REQ_CAMERA', 'private fun cameraIntent(context: Context): PendingIntent' in KT_TXT
      and 'private const val REQ_CAMERA = 13' in KT_TXT)
CAM_KT = _brace_src(KT_TXT, 'private fun cameraIntent(')
check('kt: cameraIntent 가 WIDGET_ACTION_CAMERA 를 넘긴다',
      'putExtra(EXTRA_WIDGET_ACTION, WIDGET_ACTION_CAMERA)' in CAM_KT
      and 'MainActivity::class.java' in CAM_KT and 'REQ_CAMERA' in CAM_KT)
check('kt: 위젯이 widgetCamBtn 클릭·글자를 연결',
      'views.setOnClickPendingIntent(\n                R.id.widgetCamBtn, cameraIntent(context)' in KT_TXT
      and 'R.id.widgetCamBtn, context.getString(R.string.widget_quick_cam)' in KT_TXT)
check('kt: 공항 단추 연결은 그대로',
      'views.setOnClickPendingIntent(\n                R.id.widgetAirportBtn, airportIntent(context)' in KT_TXT)
check('kt: airportIntent 몸통이 살아 있다', 'putExtra(EXTRA_WIDGET_ACTION, WIDGET_ACTION_AIRPORT)' in KT_TXT
      and 'REQ_AIRPORT,' in KT_TXT)

# ======================================================================
# ④ 실행 — 접기/펴기 (quickjs)
# ======================================================================
print('\n[④ 실행 — 접힘·펼침]')
FOLD_PRE = r"""
var els = {};
function mk(id){ return { id:id, hidden:false, textContent:'', src:'', attrs:{},
  classList:{ s:{}, toggle:function(c,on){ if(on===undefined){ if(this.s[c]) delete this.s[c]; else this.s[c]=1; }
      else { if(on) this.s[c]=1; else delete this.s[c]; } },
    add:function(c){ this.s[c]=1; }, remove:function(c){ delete this.s[c]; }, contains:function(c){ return !!this.s[c]; } },
  setAttribute:function(k,v){ this.attrs[k]=v; },
  getAttribute:function(k){ return (k === 'src') ? (this.src || null) : (this.attrs[k] == null ? null : this.attrs[k]); } }; }
function v186El(id){ if(!els[id]) els[id] = mk(id); return els[id]; }
var RCP = null, MENU = null;
var v186MenuFoldOpen = null, v186PhotoOpen = false, v186DetailOpen = false;
function v186RcptLoad(){ return RCP; }
function v186MenuLoad(){ return MENU; }
function v186T(k, v){ return (k === 'foldCount') ? (String(v.n) + '개') : ('#' + k); }
function v186Money(a, c){ return (c ? c + ' ' : '') + String(a); }
"""
FOLD_TAIL = r"""
var out = {};
// 영수증 없음 → 주문 메뉴는 펼침
MENU = { items:[{ko:'팟타이'},{ko:'망고밥'}], total:270, cur:'THB' };
out.noRcp = [ v186MenuFoldPaint(), els.v186MenuCaret.textContent, els.v186MenuFoldSum.hidden,
              els.v186MenuCard.classList.contains('folded'), els.v186MenuFold.attrs['aria-expanded'] ];
// 영수증 있음 → 접힘 + 한 줄 요약
RCP = { items:[{ko:'팟타이'}], total:270, cur:'THB', ts:'2026-12-18T00:00:00Z' };
out.folded = [ v186MenuFoldPaint(), els.v186MenuCaret.textContent, els.v186MenuFoldSum.textContent,
               els.v186MenuFoldSum.hidden, els.v186MenuCard.classList.contains('folded'),
               els.v186MenuFold.attrs['aria-expanded'] ];
// 눌러서 펼침
out.toggled = [ v186MenuFoldToggle(), els.v186MenuCaret.textContent, els.v186MenuCard.classList.contains('folded') ];
// 사진 — 없으면 상자 숨김
out.noPhoto = [ v186PhotoPaint(), els.v186RcpPhotoBox.hidden ];
els.v186RcpImg.src = 'data:image/jpeg;base64,AAA';
out.photo = [ v186PhotoPaint(), els.v186RcpPhotoBox.hidden, els.v186RcpImg.hidden,
              els.v186RcpPhotoLab.textContent, els.v186RcpPhotoCaret.textContent,
              els.v186RcpPhotoToggle.attrs['aria-expanded'], els.v186RcpPhotoBox.classList.contains('on') ];
out.photoOpen = [ v186PhotoToggle(), els.v186RcpImg.hidden, els.v186RcpPhotoLab.textContent,
                  els.v186RcpPhotoToggle.attrs['aria-expanded'] ];
// 상세 — 기본 접힘
out.detail = [ v186DetailPaint(), els.v186DetailBody.hidden, els.v186DetailLab.textContent,
               els.v186DetailToggle.attrs['aria-expanded'] ];
// 눌러서 상세 펼침
out.detailOpen = [ v186DetailToggle(), els.v186DetailBody.hidden, els.v186DetailLab.textContent ];
// 새 대조는 다시 접힘
v186DetailToggle();
out.detailReset = v186DetailPaint();
JSON.stringify(out);
"""
try:
    ctx = quickjs.Context()
    ctx.eval(FOLD_PRE + func_src(html, 'v186MenuFoldWant') + func_src(html, 'v186MenuFoldPaint')
             + func_src(html, 'v186MenuFoldToggle') + func_src(html, 'v186PhotoPaint')
             + func_src(html, 'v186PhotoToggle') + func_src(html, 'v186DetailPaint')
             + func_src(html, 'v186DetailToggle') + FOLD_TAIL)
    r = json.loads(ctx.eval('JSON.stringify(out)'))
    check('run: 영수증이 없으면 주문 메뉴는 펼침', r['noRcp'][0] is False and r['noRcp'][1] == '▾'
          and r['noRcp'][2] is True and r['noRcp'][3] is False and r['noRcp'][4] == 'true',
          json.dumps(r['noRcp'], ensure_ascii=False))
    check('run: 영수증이 있으면 접힘 + "2개 · THB 270" 한 줄',
          r['folded'][0] is True and r['folded'][1] == '▸' and r['folded'][2] == '2개 · THB 270'
          and r['folded'][3] is False and r['folded'][4] is True and r['folded'][5] == 'false',
          json.dumps(r['folded'], ensure_ascii=False))
    check('run: 제목 줄을 누르면 펴진다', r['toggled'][0] is False and r['toggled'][1] == '▾'
          and r['toggled'][2] is False, str(r['toggled']))
    check('run: 사진이 없으면 상자를 숨긴다', r['noPhoto'][0] is False and r['noPhoto'][1] is True,
          str(r['noPhoto']))
    check('run: 사진이 있으면 "보기" 막대만 (사진은 접힘)',
          r['photo'][1] is False and r['photo'][2] is True and r['photo'][3] == '#photoShow'
          and r['photo'][4] == '▸' and r['photo'][5] == 'false' and r['photo'][6] is False,
          json.dumps(r['photo'], ensure_ascii=False))
    check('run: 사진 막대를 누르면 사진이 펴진다', r['photoOpen'][1] is False
          and r['photoOpen'][2] == '#photoHide' and r['photoOpen'][3] == 'true', str(r['photoOpen']))
    check('run: 상세는 기본 접힘 (막대 문구)', r['detail'][1] is True and r['detail'][2] == '#detailShow'
          and r['detail'][3] == 'false', str(r['detail']))
    check('run: 상세 단추를 누르면 펼쳐진다', r['detailOpen'][0] is True and r['detailOpen'][1] is False
          and r['detailOpen'][2] == '#detailHide', str(r['detailOpen']))
except Exception as e:                          # noqa: BLE001
    check('run: 접힘·펼침 실행', False, str(e)[:160])

print('\n[④ 배선]')
check('v186PaintAll 이 셋 다 그린다', all(k in func_src(html, 'v186PaintAll')
      for k in ['v186MenuFoldPaint', 'v186PhotoPaint', 'v186DetailPaint']))
check('v186PaintMenu 끝에서 접힘도 맞춘다', 'v186MenuFoldPaint()' in func_src(html, 'v186PaintMenu'))
check('v186PaintResult 끝에서 상세를 접는다', 'v186DetailPaint()' in func_src(html, 'v186PaintResult'))
check('영수증을 찍으면 사진·주문·상세를 다시 접는다',
      'v186PhotoOpen = false' in func_src(html, 'v186RcpAttach')
      and 'v186MenuFoldOpen = null' in func_src(html, 'v186RcpAttach')
      and 'setAttribute(\'src\'' in func_src(html, 'v186RcpAttach'))
check('사진을 읽기 시작할 때도 접는다', 'v186MenuFoldOpen = null' in func_src(html, 'v186RcpRun')
      and 'v186DetailOpen = false' in func_src(html, 'v186RcpRun'))
check('새 대조·다시 대조는 상세 접힘', 'v186DetailOpen = false' in func_src(html, 'v186CheckRun')
      and 'v186DetailOpen = false' in func_src(html, 'v186RefreshCompare'))
check('판독기를 열면 접힌 상태로', 'v186PhotoOpen = false' in func_src(html, 'v186OnOpen')
      and 'v186DetailOpen = false' in func_src(html, 'v186OnOpen'))
check('영수증이 없으면 품목 카드를 숨긴다', 'card.hidden = !r' in func_src(html, 'v186PaintRcp'))
check('단추 연결 (제목·사진·상세)', "on('v186MenuFold', 'click', v186MenuFoldToggle)" in BLK
      and "on('v186RcpPhotoToggle', 'click', v186PhotoToggle)" in BLK
      and "on('v186DetailToggle', 'click', v186DetailToggle)" in BLK)
check('언어를 바꾸면 셋 다 다시 그린다', 'v186MenuFoldPaint(); v186PhotoPaint(); v186DetailPaint();' in html)
check('창구에 새 함수 노출', 'menuFold:v186MenuFoldToggle' in BLK and 'photoToggle:v186PhotoToggle' in BLK
      and 'detailToggle:v186DetailToggle' in BLK)

print('\n[④ 문구 7개 국어]')
for key in ['rcpListHead', 'foldCount', 'photoShow', 'photoHide', 'detailShow', 'detailHide']:
    row = re.search(r'^\s{2}' + key + r':\{(.*?)\},?\s*$', BLK, re.M)
    ok = bool(row) and all(('%s:' % lg) in row.group(1) for lg in LANGS)
    check('문구 ' + key + ' × 7개 국어', ok, '' if row else '없음')
check('접힘 요약 = 개수', "foldCount:{ ko:'{n}개'" in BLK)

# ======================================================================
# ⑤ 버전 · 공지 · 파일 · 문법
# ======================================================================
print('\n[⑤ 주문 흐름 — ✅ 주문하기 / ➕ 추가주문]')
ORDER = func_src(html, 'menuFullOrder')
COMMIT = func_src(html, 'v202OrderCommit')
check('menuFullOrder 가 주문을 저장한다', 'v202OrderCommit()' in ORDER)
check('주문표 글을 먼저 만들고 저장한다 (체크를 비우기 전에)',
      ORDER.find('menuOrder()') >= 0 and ORDER.find('menuOrder()') < ORDER.find('v202OrderCommit()'))
check('주문서는 이번 라운드(round)만 보여 준다', 'paid.round' in ORDER)
check('저장 후 체크·수량을 비운다', 'menuItems[i].sel = false' in COMMIT and 'menuItems[i].qty = 1' in COMMIT)
check('빠른 담기 수량도 0으로', 'v193QuickQty = { water:0, drink:0, beer:0, soju:0, whisky:0 }' in COMMIT)
check('라벨이 ✅ 주문하기 ↔ ➕ 추가주문', 'function v202OrderLabel(' in html
      and "mfuTxt(v202RoundOn ? 'orderAdd' : 'orderGo')" in html)
check('라벨을 모든 다시 그리기에서 맞춘다', html.count('v202OrderLabel()') >= 2)
check('같은 메뉴는 수량을 더한다 (v202MergeItems)', 'function v202MergeItems(' in html
      and 'out[hit].qty = ' in func_src(html, 'v202MergeItems'))
check('새 사진(다시 찍기)은 라운드를 비운다', 'v202RoundReset()' in func_src(html, 'menuFullRetake'))
check('저장된 주문을 고치러 오면 합산하지 않는다', 'v202RoundOn = false' in func_src(html, 'v197RestoreMenuFromSaved'))
check('영수증 대조용 저장 = 지난 라운드 + 지금 체크',
      'v202RoundOn ? v202RoundItems.slice(0) : []' in func_src(html, 'v186MenuSnapshot')
      and 'v202MergeItems(base, round)' in func_src(html, 'v186MenuSnapshot'))
check('합계를 그릴 때 주문 금액 줄도 같이', 'v202OrderPaint()' in func_src(html, 'mcPaintCalc'))
for key, phrase in [('orderAdd', '➕ 추가주문'), ('sumAdd', '➕ 추가 주문 금액'), ('sumTotal', '🧾 주문 총 금액')]:
    check('문구 ' + key + ' 8개 국어', html.count(key + ":'") == 8, '%d개' % html.count(key + ":'"))
    check('문구 ' + key + ' = ' + phrase, (key + ":'" + phrase + "'") in html)

ORDER_PRE = r"""
var els = {};
function mk(id){ return { id:id, hidden:true, textContent:'', value:'' }; }
function q(id){ if(!els[id]) els[id] = mk(id); return els[id]; }
function mfuTxt(k){ return k; }
function mfuPicked(){ var o = [], i; for(i = 0; i < menuItems.length; i++){ if(menuItems[i].sel) o.push(menuItems[i]); } return o; }
function mfuLocalCur(){ return 'THB'; }
function fxHomeCur(){ return 'KRW'; }
var JB136 = { fxParsePrice:function(p, cur){ return { cur:cur, amount:Number(String(p).replace(/[^0-9.]/g, '')) }; },
              fxAmtLabel:function(n, c){ return (c === 'THB' ? '฿' : (c ? c + ' ' : '')) + n; } };
function mcApi(){ return null; }
var painted = 0, calcs = 0;
function menuFullPaint(){ painted++; }
function mcPaintCalc(){ calcs++; }
function v193QuickMerge(){}
var v193QuickQty = { water:0, drink:0, beer:0, soju:0, whisky:0 };
var menuItems = [], menuOptKeys = [], mcTax = 0, mcTip = 0, uiLang = 'ko';
var v202RoundItems = [], v202RoundOn = false, v202LastAddTx = '';
"""
ORDER_TAIL = r"""
var out = {};
function tick(ko, qty){ for(var i = 0; i < menuItems.length; i++){ if(menuItems[i].ko === ko){ menuItems[i].sel = true; menuItems[i].qty = qty; } } }
function untickAll(){ for(var i = 0; i < menuItems.length; i++){ menuItems[i].sel = false; } }
menuItems = [ { ko:'팟타이', native:'ผัดไทย', price:'90', qty:2, sel:true },
              { ko:'망고밥', native:'ข้าวเหนียวมะม่วง', price:'120', qty:1, sel:false } ];
out.label0 = v202OrderLabel();
out.strip0 = v202OrderPaint();
var c1 = v202OrderCommit();
out.r1 = { add:c1.add.total, total:c1.total.total, round:c1.round.length, merged:c1.merged,
           n:c1.round[0].qty, allUnchecked:(function(){ for(var i=0;i<menuItems.length;i++){ if(menuItems[i].sel) return false; } return true; })(),
           qtyAllOne:(function(){ for(var i=0;i<menuItems.length;i++){ if(menuItems[i].qty !== 1) return false; } return true; })(),
           label:v202OrderLabel(), painted:painted, calcs:calcs };
out.strip1 = [ q('menuFullOrderSum').hidden, q('mfosumAddTx').textContent, q('mfosumTotTx').textContent ];
// 추가 주문 — 망고밥 2개를 더 시킨다
tick('망고밥', 2);
out.strip2 = [ v202OrderPaint(), q('mfosumAddTx').textContent, q('mfosumTotTx').textContent ];
var c2 = v202OrderCommit();
out.r2 = { merged:c2.merged, add:c2.add.total, total:c2.total.total, n:c2.total && c2.round.length,
           items:c2.round.map(function(x){ return [x.ko, x.qty]; }) };
out.strip3 = [ q('mfosumAddTx').textContent, q('mfosumTotTx').textContent ];
// 같은 메뉴를 한 번 더 — 수량이 합쳐진다
tick('팟타이', 1);
var c3 = v202OrderCommit();
out.r3 = c3.total && c3.round.map(function(x){ return [x.ko, x.qty]; });
out.roundItems = v202RoundItems.map(function(x){ return [x.ko, x.qty]; });
// 순수 함수
out.merge = v202MergeItems([ { ko:'팟타이', native:'ผัดไทย', qty:2, price:90 } ],
                           [ { ko:'팟타이', native:'ผัดไทย', qty:1, price:90 }, { ko:'콜라', native:'Coke', qty:1, price:40 } ])
              .map(function(x){ return [x.ko, x.qty]; });
out.sub = v202ItemsSub([ { price:90, qty:2 }, { price:120, qty:1 } ]);
// 세금·팁 기준이 같게 붙는다
mcTax = 7; mcTip = 10;
var t = v202ItemCal([ { ko:'팟타이', native:'ผัดไทย', qty:1, price:100 } ]);
out.tax = [ t.sub, t.total, t.taxPct, t.tipPct ];
mcTax = 0; mcTip = 0;
// 다시 찍기 — 라운드를 비운다
v202RoundReset();
out.reset = [ v202RoundOn, v202RoundItems.length, v202OrderLabel(), q('menuFullOrderSum').hidden ];
JSON.stringify(out);
"""
try:
    ctxo = quickjs.Context()
    ctxo.eval(ORDER_PRE + func_src(html, 'v202OrderLabel') + func_src(html, 'v202ItemOf')
              + func_src(html, 'v202NameKey') + func_src(html, 'v202MergeItems')
              + func_src(html, 'v202ItemsSub') + func_src(html, 'v202ItemCal')
              + func_src(html, 'v202OrderPaint') + func_src(html, 'v202OrderCommit')
              + func_src(html, 'v202RoundReset') + ORDER_TAIL)
    ro = json.loads(ctxo.eval('JSON.stringify(out)'))
    check('run: 처음 라벨 ✅ 주문하기 · 금액 줄 숨김', ro['label0'] == 'orderGo' and ro['strip0'] is False,
          str([ro['label0'], ro['strip0']]))
    check('run: 주문하기 — 2개 × ฿90 = ฿180 이 추가주문금액', ro['r1']['add'] == 180
          and ro['r1']['total'] == 180 and ro['r1']['n'] == 2, json.dumps(ro['r1'], ensure_ascii=False))
    check('run: 주문 뒤 모든 체크·수량 초기화', ro['r1']['allUnchecked'] is True and ro['r1']['qtyAllOne'] is True,
          json.dumps(ro['r1'], ensure_ascii=False))
    check('run: 주문 뒤 라벨 ➕ 추가주문 · 다시 그린다', ro['r1']['label'] == 'orderAdd'
          and ro['r1']['painted'] >= 1 and ro['r1']['calcs'] >= 1, json.dumps(ro['r1'], ensure_ascii=False))
    check('run: 금액 줄이 보이고 ฿180 / ฿180', ro['strip1'][0] is False and ro['strip1'][1] == '฿180'
          and ro['strip1'][2] == '฿180', str(ro['strip1']))
    check('run: 체크하면 추가주문·총액이 바로 계산된다', ro['strip2'][0] is True
          and ro['strip2'][1] == '฿240' and ro['strip2'][2] == '฿420', str(ro['strip2']))
    check('run: 추가주문 — 지난 주문에 합산 (฿420)', ro['r2']['merged'] is True
          and ro['r2']['add'] == 240 and ro['r2']['total'] == 420, json.dumps(ro['r2'], ensure_ascii=False))
    check('run: 추가주문 뒤에도 방금 금액이 남는다', ro['strip3'][0] == '฿240' and ro['strip3'][1] == '฿420',
          str(ro['strip3']))
    check('run: 같은 메뉴를 또 시키면 수량이 더해진다 (팟타이 ×3)', ro['roundItems'] == [['팟타이', 3], ['망고밥', 2]],
          str(ro['roundItems']))
    check('run: v202MergeItems — 같은 이름은 수량 합치기', ro['merge'] == [['팟타이', 3], ['콜라', 1]], str(ro['merge']))
    check('run: 소계 계산', ro['sub'] == 300, str(ro['sub']))
    check('run: 세금 7% · 팁 10% 기준이 같게 붙는다', ro['tax'] == [100, 117, 7, 10], str(ro['tax']))
    check('run: 다시 찍기면 라운드·라벨·금액 줄 초기화', ro['reset'] == [False, 0, 'orderGo', True], str(ro['reset']))
except Exception as e:                          # noqa: BLE001
    check('run: 주문 흐름 실행', False, str(e)[:160])

print('\n[⑥ 무료 체험 안내 배너 ✕ 닫기]')
check('배너: ✕ 닫기 단추 (#aiGlassBannerClose)', 'id="aiGlassBannerClose"' in html
      and 'role="button"' in block('id="aiGlassBannerClose"', '</span>'))
check('배너: 여행비서 배너에도 ✕ (#aiTrialBannerClose)', 'id="aiTrialBannerClose"' in html)
GLASS = func_src(html, 'paintAiGlassBanner')
check('배너: 닫힘을 그리고 기억한다', 'jb202TrialHidden' in GLASS and 'function jb202TrialHidden(' in html
      and 'function jb202TrialHide(' in html)
check('배너: 저장 키는 localStorage', "localStorage.setItem(JB202_TRIAL_HIDE_KEY" in html
      and "var JB202_TRIAL_HIDE_KEY = 'jb_ai_trial_hide_v202'" in html)
check('배너: 하루·D-숫자가 바뀌면 다시 뜬다', 'jb202DayKey(now)' in func_src(html, 'jb202TrialHidden')
      and 'jbAiTrialDaysLeft(now)' in func_src(html, 'jb202TrialHidden'))
check('배너: ✕를 누르면 키 연결 창이 열리지 않는다', "aiGlassBannerClose" in html
      and "t.id === 'aiGlassBannerClose'" in html)

BAN_PRE = r"""
var store = {};
var localStorage = { getItem:function(k){ return store[k] == null ? null : store[k]; },
                     setItem:function(k, v){ store[k] = String(v); } };
var JB202_TRIAL_HIDE_KEY = 'jb_ai_trial_hide_v202';
var NOW = new Date('2026-12-18T03:00:00Z');
function jbAiTrialDaysLeft(now){ return 3; }
function jbAiTrialLocked(now){ return false; }
"""
BAN_TAIL = r"""
var out = {};
out.day0 = jb202DayKey(NOW);
out.hidden0 = jb202TrialHidden(NOW);
jb202TrialHide(NOW);
out.hidden1 = jb202TrialHidden(NOW);
out.raw = store['jb_ai_trial_hide_v202'] || '';
out.hidden2 = jb202TrialHidden(NOW);
JSON.stringify(out);
"""
try:
    ctxb = quickjs.Context()
    ctxb.eval(BAN_PRE + func_src(html, 'jb202DayKey') + func_src(html, 'jb202TrialHidden')
              + func_src(html, 'jb202TrialHide') + BAN_TAIL)
    rb = json.loads(ctxb.eval('JSON.stringify(out)'))
    check('run: 처음에는 닫힌 적이 없다 (배너 보임)', rb['hidden0'] is False, str(rb['hidden0']))
    check('run: ✕를 누르면 같은 날은 다시 뜨지 않는다', rb['hidden1'] is True, str(rb))
    check('run: 저장값에 날짜·D-숫자가 남는다', ('"day":' in rb['raw'] or 'day' in rb['raw'])
          and 'left' in rb['raw'], rb['raw'])
except Exception as e:                          # noqa: BLE001
    check('run: 배너 닫기 실행', False, str(e)[:160])


print('\n[⑧ 숙소 · 항공권 화면]')
STAY = block('<div id="stayModal" class="p168modal" hidden>', '<!-- ==== /v174 🏨 숙소 · 항공권')
check('▲ 직접 입력/수정 · 💾 숙소 저장이 한 줄 (#v202StayRow)', 'id="v202StayRow"' in STAY
      and STAY.find('id="v202StayRow"') < STAY.find('id="v176HotelFold"') < STAY.find('id="vaultHotelAddBtn"'))
check('두 단추 반반 (.v202half · flex 1)', STAY.count('v202half') == 2
      and '.v202stayRow > button{flex:1 1 0' in html)
check('입력칸 줄이 저장 단추 위에 있다', STAY.find('id="v176HotelForm"') < STAY.find('id="v202StayRow"'))
check('일차는 고르개 (#vaultHDay select)', '<select id="vaultHDay"' in STAY
      and 'value 은 숫자 문자열 그대로' in html or '<select id="vaultHDay" aria-label="일차"></select>' in STAY)
check('일차 문구 — 1일차 형식 (v193DayLabel 재사용)', 'v193DayLabel(i)' in func_src(html, 'v202StayDayOptions')
      and "i + '일차'" in func_src(html, 'v202StayDayOptions'))
check('주소지 현지 통화 환산 줄 (#v202StayFx)', 'id="v202StayFx"' in STAY)
check('나라→통화 표 (US→USD · TH→THB)', 'US:\'USD\'' in html and 'TH:\'THB\'' in html)
check('원화면 현지 통화로 · 현지 통화면 원화로',
      'var to = (from === homeCur) ? localCur : homeCur;' in func_src(html, 'v202StayFxPaint'))
check('주소·호텔명에서 나라를 알아낸다', 'taxiCountryFromText' in func_src(html, 'v202StayCc'))
check('가격·주소·이름을 고치면 바로 다시', "'vaultHPrice', 'vaultHAddr', 'vaultHName'" in html)
check('항공권·숙소 입력칸 기본 접기', "v176FoldSet('ticket', false)" in func_src(html, 'v176StayPaint')
      and "v176FoldSet('hotel', false)" in func_src(html, 'v176StayPaint'))

print('\n[⑨ 입국신고서 QR · 문서]')
ENTRY = block('<!-- ==== v174 🛂 입국심사', '<!-- ==== /v174 🛂 입국심사 ==== -->')
check('올리기 칸 기본 접기 (v202)', '(v193EntryUploadManual === null) ? true :' in html)
check('저장하면 카드가 자동으로 펴진다 (#v202EntryAutoOpen)', 'function v202EntryAutoOpen(' in html
      and 'v202EntryAutoOpen(id)' in func_src(html, 'v171EntryAdd'))
check('📄 문서 올리기 / 🔲 QR 올리기 단추', 'id="v202EntryDocPick"' in ENTRY and 'id="v202EntryQrPick"' in ENTRY)
check('올리는 종류를 기록한다 (jb202EntryPickKind)', 'jb202EntryPickKind' in html
      and "v202EntryPick('doc')" in html and "v202EntryPick('qr')" in html)
check('서류 종류 자동 분류 (kind qr/doc)', 'function v202EntryKindOf(' in html
      and "kind:kind" in func_src(html, 'v171EntryAdd'))
check('목록에 📄 / 🔲 표시', "'🔲 ' : '📄 '" in html)
check('문서에서 QR 자동 크롭 (BarcodeDetector + canvas)', 'BarcodeDetector' in html
      and 'function v202EntryMaybeCropQr(' in html and "toDataURL('image/png')" in html)
check('크롭은 QR 이 일부일 때만 (65%)', 'area >= 0.65' in func_src(html, 'v202EntryMaybeCropQr'))
check('앱(ML Kit)이 만든 QR 사본도 qr 로', '자동크롭' in func_src(html, 'v202EntryKindOf')
      or '자동' in func_src(html, 'v202EntryKindOf'))
check('한 번에 보기 모달에 ④ 입국신고서 칸', 'id="allEntrySec"' in html and 'id="allEntryGrid"' in html)
check('④ 칸은 누르면 전체화면 뷰어', 'v171ViewerOpen(2, String(id))' in func_src(html, 'v202AllEntryPaint'))
check('전체화면 뷰어에 ✕ 닫기', 'id="v171ViewClose"' in html and '✕ 닫기' in html)
check('바우처가 오늘의 숙소가 아니어도 보인다', '가장 최근에 바우처를 넣은 숙소' in html
      and 'voucher:' in func_src(html, 'v169AllPaint'))
check('항공권 등록·확인 카드 기본 접기', 'id="v202EntryTicketBody" class="v176foldbody" hidden' in ENTRY)


print('\n[⑩ 여권 정보 — 신분증 + 잠금]')
VAULT = block('<div id="vaultModal" class="p168modal" hidden>', '<!-- ==== /v169 🔒 오프라인 서류 금고 ==== -->')
check('전자입국·숙소 바로가기 섹션은 빠졌다', all(x not in VAULT for x in
      ['vaultGoEntryBtn', 'vaultGoEntryDocsBtn', 'vaultGoTicketBtn', 'vaultGoStayBtn']))
check('그 자리에 🪪 신분증 저장하기', 'id="vaultCardId"' in VAULT and '🪪 신분증 저장하기' in VAULT)
for i in ['v202IdImg', 'v202IdInput', 'v202IdCam', 'v202IdKind', 'v202IdName', 'v202IdNo',
          'v202IdSaveBtn', 'v202IdDelBtn', 'v202IdViewBtn', 'v202IdCamBtn', 'v202IdPickBtn']:
    check('신분증 id ' + i, ('id="%s"' % i) in VAULT)
check('신분증 종류 — 주민등록증 · 운전면허증', 'value="resident"' in VAULT and 'value="license"' in VAULT)
check('잠금 화면 (#vaultLock)', 'id="vaultLock"' in VAULT and 'id="vaultLockPin"' in VAULT
      and 'id="vaultLockOk"' in VAULT and 'id="vaultLockBio"' in VAULT and 'id="vaultLockClose"' in VAULT)
check('잠금 on/off 토글', 'id="v202LockToggle"' in VAULT)
check('여권 창을 열 때만 잠근다 (v202LockGate)', 'v202LockGate()' in func_src(html, 'vaultOpen'))
check('다른 창은 잠그지 않는다', html.count('v202LockGate()') <= 2
      and 'v202LockGate' not in func_src(html, 'vaultAllOpen')
      and 'v202LockGate' not in block('<div id="stayModal"', '<!-- ==== /v174 🏨 숙소 · 항공권'))
check('4자리 PIN 해시로 저장 (평문 아님)', 'function v202PinHash(' in html
      and "JB202_PIN_KEY = 'jb202_pass_pin_v1'" in html)
check('여권·신분증이 있으면 자동으로 잠금', 'function v202LockEnabled(' in html
      and 'v202IdGet().has' in func_src(html, 'v202LockEnabled')
      and 'v202PassportExists()' in func_src(html, 'v202LockEnabled'))
check('신분증을 저장하면 잠금이 켜진다', 'a202MaybeAutoLock()' in func_src(html, 'v202IdSave'))
check('앱 결과 창구 (jbPassUnlockResult)', 'window.jbPassUnlockResult = function(r)' in html
      and 'function v202LockBio(' in html)
check('AndroidNative.passportUnlock 노출', 'Native.passportUnlock = function()' in html)
check('창을 닫으면 다시 잠근다 (열 때마다)', 'v202LockRelock()' in func_src(html, 'vaultClose')
      and 'function v202LockRelock(' in html)
check('웹은 4자리 PIN 으로 (지문 버튼 숨김)', "bio.hidden = !(N && typeof N.passportUnlock === 'function')" in html)

KT_TXT2 = open(os.path.join(ANDROID, 'app', 'src', 'main', 'java', 'com', 'junseongwon',
                            'translatorvoice', 'MainActivity.kt'), encoding='utf-8').read()
check('kt: @JavascriptInterface passportUnlock()', 'fun passportUnlock(): String' in KT_TXT2)
check('kt: BiometricPrompt + BIOMETRIC_WEAK|DEVICE_CREDENTIAL',
      'BiometricPrompt.Builder(this)' in KT_TXT2 and 'BIOMETRIC_WEAK' in KT_TXT2
      and 'DEVICE_CREDENTIAL' in KT_TXT2)
check('kt: 지문이 없으면 KeyguardManager 로', 'KeyguardManager' in KT_TXT2
      and 'createConfirmDeviceCredentialIntent' in KT_TXT2 and 'REQ_PASS_UNLOCK' in KT_TXT2)
check('kt: 결과를 페이지로 (jbPassUnlockResult)', 'window.jbPassUnlockResult' in KT_TXT2)

LOCK_PRE = r"""
var store = {};
var localStorage = { getItem:function(k){ return store[k] == null ? null : store[k]; },
                     setItem:function(k, v){ store[k] = String(v); } };
var JB202_PIN_KEY = 'jb202_pass_pin_v1';
var JB202_LOCK_KEY = 'jb202_pass_lock';
var v202Unlocked = false;
function v202LsGet(k){ try{ return localStorage.getItem(k); }catch(e){ return null; } }
function v202LsSet(k, v){ try{ localStorage.setItem(k, String(v)); return true; }catch(e){ return false; } }
function toast(){}
var els = {};
function document_get(id){ return els[id] || null; }
var document = { getElementById:document_get };
function navigator(){}
"""
LOCK_TAIL = r"""
var out = {};
v202Unlocked = false;
out.first = v202LockTry('2468');                  // 처음 — 이 번호가 비밀번호가 된다
out.hashSaved = !!store['jb202_pass_pin_v1'];
out.unlocked = v202Unlocked;
v202Unlocked = false;
out.wrong = v202LockTry('1111');
out.stillLocked = (v202Unlocked === false);
out.right = v202LockTry('2468');
out.opened = v202Unlocked;
JSON.stringify(out);
"""
try:
    c = quickjs.Context()
    c.eval(LOCK_PRE + func_src(html, 'v202PinHash') + func_src(html, 'v202LockTry')
           + func_src(html, 'v202LockOk') + func_src(html, 'v202LockFail') + LOCK_TAIL)
    rl = json.loads(c.eval('JSON.stringify(out)'))
    check('run: 처음 4자리는 그대로 비밀번호로 저장', rl['first'] is True and rl['hashSaved'] is True
          and rl['unlocked'] is True, json.dumps(rl, ensure_ascii=False))
    check('run: 틀린 번호는 잠긴 채', rl['wrong'] is False and rl['stillLocked'] is True, str(rl['wrong']))
    check('run: 맞는 번호로 열린다', rl['right'] is True and rl['opened'] is True, str(rl['right']))
except Exception as e:                          # noqa: BLE001
    check('run: 잠금 실행', False, str(e)[:160])


print('\n[⑪ 공항 혼잡도 — 인천 실시간 · 목록 접기]')
AP = block('<div id="airportModal" hidden>', '<!-- ==== /v163 🛫 공항 혼잡도 ==== -->')
check('인천 T1·T2 실시간 칸 (#apIcnLive)', 'id="apIcnLive"' in AP and 'id="apIcnT1People"' in AP
      and 'id="apIcnT2People"' in AP and 'id="apIcnSum"' in AP)
check('한국공항 섹션 위에 온다', AP.find('id="apIcnLive"') < AP.find('id="airportKrTitle"'))
check('한국·해외 공항 목록은 기본 접기', 'id="v202ApListFold"' in AP
      and 'id="v202ApLists" hidden' in AP and AP.find('id="v202ApLists"') < AP.find('id="airportKrTitle"'))
check('접기 토글이 목록을 연다', 'function v202ApListToggle(' in html
      and "addEventListener('click', v202ApListToggle)" in html
      and 'body.hidden = !open' in func_src(html, 'v202ApListFoldSet'))
check('워커 ?icn_wait=1 을 부른다', "\/?icn_wait=1" in html or '/?icn_wait=1' in html)
check('60초에 한 번만 새로 받는다', '(nowMs - v202IcnAt) < 60000' in html)
check('대기인원·평균/최대 분 표시', "평균 ' + (Number(t.avgMin) || 0) + '분 · 최대" in html)

print('\n[⑫ 항공편 지연·결항 알림 (앱 백그라운드)]')
check('js: 항공권 목록을 앱에 넘긴다', 'function v202SyncFlightAlerts(' in html
      and 'Native.setFlightAlerts = function(' in html)
check('js: v179Tickets 의 출발·리턴을 담는다', 'v179Tickets()' in func_src(html, 'v202FlightAlertList')
      and "'outbound', 'ret'" in func_src(html, 'v202FlightAlertList'))
check('js: 항공권 저장 때 동기화', 'v202SyncFlightAlerts()' in func_src(html, 'v179MirrorFlights'))
check('kt: FlightAlertWorker 파일', os.path.exists(os.path.join(
      ANDROID, 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice', 'FlightAlertWorker.kt')))
FL = open(os.path.join(ANDROID, 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice',
                       'FlightAlertWorker.kt'), encoding='utf-8').read() if os.path.exists(os.path.join(
      ANDROID, 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice', 'FlightAlertWorker.kt')) else ''
check('kt: WorkManager 15분 주기', 'PeriodicWorkRequestBuilder<FlightAlertWorker>(15, TimeUnit.MINUTES)' in FL)
check('kt: 네트워크 연결일 때만', 'NetworkType.CONNECTED' in FL)
check('kt: ?flight= 로 조회', '?flight=' in FL and 'june-bee-ai' in FL)
check('kt: 결항·회항·게이트 알림 문구', '결항' in FL and '회항' in FL and '게이트' in FL)
check('kt: 같은 내용은 한 번만 (서명 저장)', 'KEY_SIG' in FL and 'sigMap.put(flight, sig)' in FL)
check('kt: 오늘·내일 편만', 'todayOrTomorrow' in FL)
check('kt: 항공권 없으면 예약 취소', 'cancel(ctx)' in FL and 'fun cancel(' in FL)
check('kt: 브리지 setFlightAlerts', 'fun setFlightAlerts(json: String?, mode: String?)' in KT_TXT2)
RAW = os.path.join(ANDROID, 'app', 'src', 'main', 'res', 'raw')
check('kt: 새 채널 ID (소리를 바꾸려면 채널을 새로)', 'jb_flight_alert_cute_v1' in FL)
check('kt: 귀여운 알림음 R.raw.flight_alert + USAGE_NOTIFICATION',
      'R.raw.flight_alert' in FL and 'AudioAttributes.USAGE_NOTIFICATION' in FL)
check('kt: IMPORTANCE_HIGH · 진동', 'IMPORTANCE_HIGH' in FL and 'enableVibration(true)' in FL)
check('res: flight_alert.mp3 있음', os.path.exists(os.path.join(RAW, 'flight_alert.mp3')))
check('res: flight_alert.wav 는 없다 (중복 리소스 방지)', not os.path.exists(os.path.join(RAW, 'flight_alert.wav')))
check('gradle: androidx.work', 'androidx.work:work-runtime' in open(
      os.path.join(ANDROID, 'app', 'build.gradle.kts'), encoding='utf-8').read())


print('\n[⑬ 숙소·항공권 안내 배너 · 항공권 간편 등록]')
STAY = block('<div id="stayModal"', '<!-- ==== /v174 🏨 숙소 · 항공권')
check('v202: 옛 AI 안내 문구는 뺐다', 'id="vaultDayPhotoNote"' not in STAY)
check('v202: ✕ 로 닫는 알림 배너', 'id="v202FlightNotice"' in STAY and 'id="v202FlightNoticeX"' in STAY)
check('v202: 배너 문구 그대로', '✈️ 항공권을 등록하면 지연·결항 시 자동으로 알림을 받을 수 있어요.' in STAY)
check('v202: 닫힘을 저장해 다시 안 뜬다', "JB202_FLIGHT_NOTE_KEY = 'jb202_flight_notice_closed_v1'" in html
      and 'function v202FlightNoticeClose(' in html)
ENTRY = block('<div id="entryModal"', '<!-- ==== /v176')
check('v202: 편명 + 출발 날짜 간편 입력', 'id="v202QuickFlight"' in ENTRY and 'id="v202QuickDate"' in ENTRY
      and 'id="v202QuickTicketSave"' in ENTRY)
check('v202: 간편 등록이 알림 목록도 갱신', 'v202SyncFlightAlerts()' in func_src(html, 'v202QuickTicketSave'))
check('v202: 편명·날짜 없으면 안내하고 멈춘다', '편명을 넣어 주세요' in func_src(html, 'v202QuickTicketSave')
      and '출발 날짜를 넣어 주세요' in func_src(html, 'v202QuickTicketSave'))

print('\n[⑦ 버전 · 공지 · 파일]')
_vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
check('versionCode 204 이상 (v204 에서 올림)', _vc is not None and int(_vc.group(1)) >= 204, _vc.group(1) if _vc else '')
_vn = re.search(r'versionName\s*=\s*"([\d.]+)"', GRADLE_TXT)
check('versionName 1.0.4 (v204 표시 버전)', _vn is not None and _vn.group(1) == '1.0.4', _vn.group(1) if _vn else '')
check('푸터 최신 버전', '<div class="footver">June bee Version 1.0.4</div>' in html
      and 'June bee Version 1.0.3' not in html)
check('여행비서 버전 표기', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.4<', html) is not None)
check('appVersion 7개 국어', html.count('June bee Version 1.0.4') >= 9,
      '%d회' % html.count('June bee Version 1.0.4'))
WORDS = ['업데이트', 'update', '更新', 'อัปเดต', 'cập nhật', 'actualización']
check('공지 v202 카드 7개 국어', all(('✨ June bee v202 %s' % w) in html for w in WORDS),
      '%d개' % html.count('✨ June bee v202'))
check('공지 문구 — 접기·상세·세금·위젯', '영수증 사진 보기' in html and '자세히 보기' in html
      and '주문 내역 저장 단추가 한 줄로 넓게' in html and '카메라 번역 · ✈️ 공항 두 단추가 반반' in html)
if os.path.exists(ASSETS):
    check('assets/index.html 과 바이트 동일', open(ASSETS, 'rb').read() == open(path, 'rb').read())
else:
    check('assets/index.html 과 바이트 동일', False, '없음')

blocks = re.findall(r'<script>(.*?)</script>', html, re.S)
ok_js = True
for b in blocks:
    try:
        esprima.parseScript(b)
    except Exception as e:                      # noqa: BLE001
        ok_js = False
        print('     esprima:', e)
check('esprima — 모든 <script>', ok_js, '스크립트 %d블록' % len(blocks))
esprima.parseScript(BLK)
check('esprima — v186 블록', True, '%d bytes' % len(BLK))

print('\n%d개 검사 · 실패 %d개' % (checks[0], len(fails)))
if fails:
    print('FAILED:', ', '.join(fails))
    sys.exit(1)
print('v202 모든 검사 통과 ✅')
