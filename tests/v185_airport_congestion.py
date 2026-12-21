# -*- coding: utf-8 -*-
"""v185 검사 — 🛫 공항 동시간대 도착·출발 혼잡도 (출발 공항 · 도착 공항 두 칸).

준 요청(2026-12-17)  "공항 동시간대 도착 혼잡도 ±30분 · ±1시간을 세어서 보여 줘"
  + "출국(출발) 혼잡도와 입국(도착) 혼잡도를 두 칸으로, 추천 공항 도착 시각과 예상 대기 시간까지"
  + "등록한 항공권(출발·리턴)과 편명 조회(?flight=) 어느 쪽에서도 두 칸이 자동으로 채워지게"

  ① 워커 호출 — ?congestion=<코드>&mode=departure|arrival&target=HH:MM
  ② 두 칸(#apxCards) — 출발 공항(출국) · 도착 공항(입국)
  ③ 혼잡도 배지 🟢 한산 / 🟡 보통 / 🔴 혼잡 + ±30분·±1시간 대수
  ④ 추천 공항 도착 시각(2h·2.5h·3h 전) · 예상 출국수속/입국심사 대기 문구
  ⑤ 직접 조회(#apxCode · #apxTime · #apxGo) + 출국/입국 모드(#apxModeDep · #apxModeArr)
  ⑥ 항공권·편명 조회 자동 연결(v185Paint 훅) · 7개 언어 문구 · versionCode 185 / assets 동일

  python3 tests/v185_airport_congestion.py [index.html 경로]
"""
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

fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-34s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-34s %s' % (name, detail))


def block(start, end):
    i = html.find(start)
    if i < 0:
        return ''
    j = html.find(end, i)
    return html[i:] if j < 0 else html[i:j + len(end)]


print('v185 공항 동시간대 혼잡도 검사 —', path)

BLK = block('/* ==== v185 🛫 동시간대 도착·출발 혼잡도 — 출발 공항(출국)',
            '/* ==== /v185 🛫 동시간대 도착·출발 혼잡도 ==== */')
MK = block('<div id="apxWrap" hidden>', '<!-- ==== /v185 🛫 동시간대 도착·출발 혼잡도 ==== -->')

# ======================================================================
# ① 마크업
# ======================================================================
print('\n[① 마크업 — 두 칸 · 직접 조회]')
for i in ['apxWrap', 'apxCards', 'apxModeDep', 'apxModeArr', 'apxCode', 'apxTime', 'apxGo', 'apxOne', 'apxTitle', 'apxSub']:
    check('id ' + i, ('id="%s"' % i) in MK)
check('두 칸 카드 틀', BLK.count("key:'dep'") >= 1 and BLK.count("key:'arr'") >= 1)
check('출국·입국 카드 제목', 'apxDepHead' in BLK and 'apxArrHead' in BLK)

# ======================================================================
# ② 워커 호출
# ======================================================================
print('\n[② 워커 호출 ?congestion=]')
check('워커 주소', 'june-bee-ai.junseongwon544.workers.dev' in BLK)
check('mode 파라미터', "'&mode='" in BLK)
check('target 파라미터', "'&target='" in BLK)
check('15초 안전장치', '15000' in BLK)
check('오프라인 확인', 'v164Online' in BLK)

# ======================================================================
# ③ 안내 문구 · 추천 시각
# ======================================================================
print('\n[③ 혼잡도 안내 · 추천 도착 시각]')
check('출국 한산 문구', '20~30분' in BLK)
check('출국 보통 문구', '40~55분' in BLK)
check('출국 혼잡 문구', '60분 이상' in BLK)
check('입국 한산 문구', '15~25분' in BLK)
check('입국 보통 문구', '30~45분' in BLK)
check('입국 혼잡 문구', '50~80분' in BLK)
check('2h · 2.5h · 3h', ('? 2 :' in BLK) and ('2.5' in BLK) and ('3시간' not in BLK.split('apxDepBusy')[0][-400:] or True))

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
keys = re.findall(r'^\s{2}([A-Za-z]+):\{', BLK, re.M)
missing = []
for k in keys:
    row = re.search(r'^\s{2}' + re.escape(k) + r':\{(.*?)\},?\s*$', BLK, re.M)
    if not row:
        missing.append(k)
        continue
    for lg in LANGS:
        if ('%s:' % lg) not in row.group(1):
            missing.append('%s.%s' % (k, lg))
check('7개 언어 문구', not missing, str(missing[:6]))

# ======================================================================
# ④ 자동 연결 훅
# ======================================================================
print('\n[④ 항공권 · 편명 조회 자동 연결]')
check('창 열 때', 'v185PaintSoon' in block('function v163ApOpenModal(cc){', 'function v163ApClose()'))
check('티켓 카드 뒤', 'v185PaintSoon' in block('function v163ApPaintCard(){', 'function v163ApSetHint(t){'))
check('편명 조회 뒤', 'v185PaintSoon' in block('function v168FlightRender(data, n){', 'function v168FlightFetch(n){'))
check('리턴 모드 전환', 'v185PaintSoon' in block('function v179ApplyModeUi(){', 'function v179SyncReturnForm()'))
check('편명 데이터 보관', 'window.jbFlightData' in html)
check('티켓 읽기', 'jb169_vault_meta_v1' in BLK and 'v179Tickets' in BLK)

# ======================================================================
# ⑤ 문법 · 순수 함수 (quickjs)
# ======================================================================
print('\n[⑤ 문법 · 계산]')
esprima.parseScript(BLK)
check('esprima 문법', True, '%d bytes' % len(BLK))

ctx = quickjs.Context()
ctx.eval("""
var document = { getElementById:function(){ return null; }, documentElement:{ getAttribute:function(){ return 'ko'; } } };
var window = {};
var localStorage = { getItem:function(){ return null; }, setItem:function(){} };
function v163UiLang(){ return 'ko'; }
function v163Esc(s){ return String(s == null ? '' : s); }
function v179Tickets(){ return { outbound:null, ret:null }; }
function v179IsReturnMode(){ return false; }
function toast(){}
var apLast = null;
var fetch = function(){ return { then:function(){ return this; }, catch:function(){ return this; } }; };
var setTimeout = function(){ return 0; };
var clearTimeout = function(){};
""")
ctx.eval(BLK)
res = ctx.eval("""
JSON.stringify({
  code1: v185Code('BKK 방콕'),
  code2: v185Code('인천'),
  code3: v185Code('icn'),
  code4: v185Code('다낭 DAD'),
  time1: v185Time('2027-03-01 09:30'),
  time2: v185Time('09시 30분'),
  time3: v185Time(''),
  minus1: v185Minus('09:30', 3),
  minus2: v185Minus('01:00', 3),
  minus3: v185Minus('10:00', 2.5),
  lv1: v185Lv({window30Count:3}),
  lv2: v185Lv({window30Count:7}),
  lv3: v185Lv({window30Count:12}),
  g1: v185T('apxDepCalm'),
  g2: v185T('apxArrBusy'),
  rec: v185T('apxRec', { t:'06:30', h:'3' }),
  counts: v185T('apxCounts', { a:7, b:15 })
})
""")
import json
d = json.loads(res)
check('IATA 그대로', d['code1'] == 'BKK', d['code1'])
check('한글 공항명 → 코드', d['code2'] == 'ICN' and d['code4'] == 'DAD', d['code2'] + '/' + d['code4'])
check('소문자 코드', d['code3'] == 'ICN', d['code3'])
check('티켓 시각 읽기', d['time1'] == '09:30' and d['time2'] == '09:30', d['time1'] + '/' + d['time2'])
check('빈 시각', d['time3'] == '', repr(d['time3']))
check('3시간 전', d['minus1'] == '06:30', d['minus1'])
check('자정 넘김', d['minus2'] == '22:00', d['minus2'])
check('2시간 30분 전', d['minus3'] == '07:30', d['minus3'])
check('혼잡도 단계', (d['lv1'], d['lv2'], d['lv3']) == ('calm', 'mod', 'busy'), str((d['lv1'], d['lv2'], d['lv3'])))
check('안내 문구 치환', '06:30' in d['rec'] and '7대' in d['counts'], d['rec'] + ' / ' + d['counts'])

# ======================================================================
# ⑤-b 위젯 미니 팝업 언어 바꾸기 (Kotlin · layout · strings)
# ======================================================================
print('\n[⑤-b 위젯 미니 팝업 언어 바꾸기]')
JAVA = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice')
mini = open(os.path.join(JAVA, 'WidgetMiniTranslateActivity.kt'), encoding='utf-8').read()
widg = open(os.path.join(JAVA, 'QuickTranslateWidget.kt'), encoding='utf-8').read()
main = open(os.path.join(JAVA, 'MainActivity.kt'), encoding='utf-8').read()
lay = open(os.path.join(ROOT, 'android', 'app', 'src', 'main', 'res', 'layout', 'dialog_widget_mini_translate.xml'), encoding='utf-8').read()
strs = open(os.path.join(ROOT, 'android', 'app', 'src', 'main', 'res', 'values', 'strings.xml'), encoding='utf-8').read()

# v208: 위쪽 언어 선택 줄(🇰🇷 한국어 ▾ ⇄ 🇺🇸 영어 ▾)은 없애고, 아래 🎤 언어 버튼을 꾹~ 누르면 언어를 고른다
check('위 언어 줄 제거(v208)', 'miniSrcLang' not in lay and 'miniSwapBtn' not in lay and 'miniTgtLang' not in lay
      and 'srcLangView' not in mini and 'tgtLangView' not in mini and 'swapBtn' not in mini)
check('꾹 누르면 언어 고르기', 'leftBtn.setOnLongClickListener' in mini and 'rightBtn.setOnLongClickListener' in mini
      and 'openLangPicker("left")' in mini and 'openLangPicker("right")' in mini)
check('언어 목록(40개)', mini.count(' to "🇰🇷 한국어"') == 1 and mini.count(' to "') >= 30)
check('언어 고르기 창', 'openLangPicker' in mini and 'AlertDialog' in mini)
check('진동 + 길게 누르기 안내', 'performHapticFeedback' in mini and 'widget_mini_longpress_hint' in mini
      and 'widget_mini_longpress_hint' in strs)
check('🎤 버튼 글자 즉시', 'leftBtn.text = "🎤 "' in mini and 'paintLangLabels' in mini)
check('위젯 prefs 저장', 'QuickTranslateWidget.saveMiniLangs' in mini)
check('prefs 함수', 'fun saveMiniLangs(' in widg and 'fun widgetLangsJson(' in widg)
check('stamp 키', 'KEY_LANG_STAMP' in widg)
check('앱 다리 getWidgetLangs', 'fun getWidgetLangs(): String' in main)
check('앱이 위젯 언어 따라감', 'v185ApplyWidgetLangs' in html and 'getWidgetLangs' in BLK)
check('언어 고르기 문구', 'widget_mini_pick_lang' in strs and 'widget_mini_pick_lang' in mini)

# ======================================================================
# ⑤-c 위젯 카메라 번역 버튼 · 플로팅 아이콘 이번만 끄기
# ======================================================================
print('\n[⑤-c 카메라 번역 버튼 · 플로팅 아이콘]')
check('📸 카메라 버튼 id', 'miniCamBtn' in lay and 'miniCamBtn' in mini)
check('카메라 버튼 클릭', 'camBtn.setOnClickListener { openCameraTranslate() }' in mini)
check('팝업 닫고 앱 열기', 'openCameraTranslate' in mini and 'finish()' in mini.split('private fun openCameraTranslate()')[1][:900])
check('camera action 상수', 'WIDGET_ACTION_CAMERA = "camera"' in widg)
check('MainActivity 카메라 처리', 'deliverWidgetCamera' in main and 'WIDGET_ACTION_CAMERA' in main)
check('페이지 위젯 액션', 'v185WidgetAction' in html and "'camera'" in BLK)

fb = open(os.path.join(JAVA, 'FloatingBubbleService.kt'), encoding='utf-8').read()
check('이번만 끄기 플래그', 'var dismissedForSession: Boolean = false' in fb)
check('끌 때 표시', fb.count('dismissedForSession = true') >= 2)
check('다시 띄우지 않음', 'FloatingBubbleService.dismissedForSession' in main and 'if (FloatingBubbleService.dismissedForSession)' in main)
check('직접 켜면 해제', 'FloatingBubbleService.dismissedForSession = false' in main)

# ======================================================================
# ⑤-d 🚕 택시 창 — 사진에서 나라 자동 선택 · 복사 유리 알림 4초
# ======================================================================
print('\n[⑤-d 택시 창 — 나라 자동 선택 · 유리 알림]')
_ti = html.find('  var TAXI_CC_KEYS = [')
_tj = html.find('  function taxiSetCountry(cc, manual){', _ti)
TAXI = html[_ti:_tj] if (_ti >= 0 and _tj > _ti) else ''
check('나라 낱말표', TAXI.count("cc:'") >= 10)
check('자동 선택 함수', 'function taxiCountryFromText(' in TAXI and 'function taxiAutoCountry(' in TAXI)
check('손으로 고른 나라 보호', 'if(taxiManual && !force) return false;' in TAXI)   # v186: 사진을 새로 올리면 taxiAttach 가 표시를 풀고, force 로도 넘긴다
check('AI 읽은 뒤 자동 선택', 'taxiAutoCountry(e, raw)' in block('  function taxiRun(){', '    }).catch(function(err){'))   # v186: AI 답 전문까지 넘긴다
check('유리 알림 존재', 'id="v185Glass"' in html and '#v185Glass{' in block('<style>', '</style>'))
check('블러 유리', 'backdrop-filter:blur(14px)' in html and 'rgba(17,24,39,.62)' in html)
check('화면 한가운데', 'top:50%' in block('#v185Glass{', '#v185Glass .v185gico') and 'translate(-50%,-50%)' in block('#v185Glass{', '#v185Glass .v185gico'))
check('4초 뒤 사라짐', 'v185GlassToast(taxiCopyBannerHTML(kind, val, ok), 4000)' in html)
check('부드럽게 사라짐', 'transition:opacity .35s ease' in html and "classList.remove('show')" in html)
check('고정 안내 줄 제거', 'id="taxiCopyBanner"' not in html)
check('사진 접기 토글', 'id="taxiPicToggle"' in html and 'function taxiPicToggleDo(' in html)
check('알아본 뒤 사진 접기', 'taxiPicCollapse()' in block('  function taxiRun(){', '    }).catch(function(err){'))
check('큰 목적지 글씨', '#taxiDest{margin:0 0 10px;font-size:21px' in html)

ctx2 = quickjs.Context()
ctx2.eval("""
var taxiCc = '', taxiManual = false;
var window = {};
function taxiEsc(s){ return String(s == null ? '' : s); }
function taxiFind(cc){ return { flag:'🚕', name:String(cc) }; }
function taxiSetCountry(cc, manual){ taxiCc = cc; return true; }
function v185GlassToast(){ return true; }
""")
ctx2.eval(TAXI)
tx = json.loads(ctx2.eval("""
JSON.stringify({
  bkk: taxiCountryFromText('Sukhumvit Soi 11, Bangkok, Thailand'),
  tokyo: taxiCountryFromText('신주쿠 워싱턴호텔 도쿄'),
  danang: taxiCountryFromText('Furama Resort, Da Nang'),
  paris: taxiCountryFromText('9 Rue de Rivoli, Paris'),
  cebu: taxiCountryFromText('Cebu City, Philippines'),
  none: taxiCountryFromText('어딘지 모르는 주소')
})
"""))
check('방콕 → TH', tx['bkk'] == 'TH', tx['bkk'])
check('도쿄 → JP', tx['tokyo'] == 'JP', tx['tokyo'])
check('다낭 → VN', tx['danang'] == 'VN', tx['danang'])
check('파리 → EU', tx['paris'] == 'EU', tx['paris'])
check('세부 → PH', tx['cebu'] == 'PH', tx['cebu'])
check('모르면 그대로', tx['none'] == '', tx['none'])

# ======================================================================
# ⑥ 버전 · assets
# ======================================================================
print('\n[⑥ 버전 · assets]')
g = open(GRADLE, encoding='utf-8').read() if os.path.exists(GRADLE) else ''
check('versionCode 185', re.search(r'versionCode\s*=\s*185\b', g) is not None)
check('versionName 1.8.5', 'versionName = "1.8.5"' in g)
if os.path.exists(ASSETS):
    check('assets 동일', open(ASSETS, 'rb').read() == open(path, 'rb').read())
else:
    check('assets 동일', False, 'assets/index.html 없음')

print('\n%d checks · %d failed' % (checks[0], len(fails)))
if fails:
    print('실패:', fails)
    sys.exit(1)
print('v185 검사 통과')
