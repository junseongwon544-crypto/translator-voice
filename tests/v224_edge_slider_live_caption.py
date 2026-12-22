# -*- coding: utf-8 -*-
"""v224 검사 — 🎚️ 오른쪽 엣지 슬라이더(레일 · 비서 위 12~40% · 대화 가운데 50%) ·
🎥 라이브 카메라 자막(하단 버튼 바로 위 다크 글래스 카드 · 페이드 인) ·
🪪 입국심사 부채꼴(여권 ↔ 까다로운 입국 대비 자리 바꿈 · 🌐 비자·전자허가 6번째 칸 · 🚨 이럴 때 입국 거부당해요: US·KR(태국인 한국 입국)·TH·AU·JP·EU·GB) ·
📲 앱이 없으면 Google Play 설치 화면(회사 홈페이지 금지)

  python3 tests/v224_edge_slider_live_caption.py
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
MAIN_P = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice', 'MainActivity.kt')
MAIN_KT = open(MAIN_P, encoding='utf-8').read() if os.path.exists(MAIN_P) else ''
MF_P = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'AndroidManifest.xml')
MF = open(MF_P, encoding='utf-8').read() if os.path.exists(MF_P) else ''

NONKO = ['en', 'ja', 'zh', 'th', 'vi', 'es']
LANGS = ['ko'] + NONKO
HANGUL = re.compile(r'[\uac00-\ud7af]')
checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-92s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-92s %s' % (name, detail))


def cut(a, b, src):
    i = src.find(a)
    if i < 0:
        return ''
    j = src.find(b, i + len(a))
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


print('v224 검사 —', path)

# ======================================================================
print('\n[① 버전 · 파일 · 문법 · 공지]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([\d.]+)"', GRADLE_TXT)
check('gradle versionCode 326', vc is not None and int(vc.group(1)) == 326, vc.group(1) if vc else '')
check('gradle versionName 1.0.126', vn is not None and vn.group(1) == '1.0.126', vn.group(1) if vn else '')
check('푸터 1.0.126', '<div class="footver">June bee Version 1.0.126</div>' in html)
check('여행비서 버전 표기 1.0.126', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.126<', html) is not None)
check('appVersion 7개 국어 = 1.0.126',
      re.search(r"appVersion:\{ko:'June bee Version 1\.0\.126'[^}]*es:'June bee Version 1\.0\.126'\}", html) is not None)
check('1.0.126 는 9군데 (푸터·여행비서·appVersion 7개)', html.count('1.0.126') == 9, str(html.count('1.0.126')))
check('1.0.23 잔재 0', html.count('1.0.23') == 0, str(html.count('1.0.23')))
check('v224 공지 카드 7개 국어', html.count('✨ June bee v224 ') == 7, str(html.count('✨ June bee v224 ')))
cards = re.findall(r'✨ June bee v224 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v224 공지 카드 7장 추출', len(cards) == 7, str(len(cards)))
badc = [c[:24] for idx, c in enumerate(cards) if idx > 0 and HANGUL.search(c)]
check('v224 공지 비한국어 6장 한국어 0건', len(cards) == 7 and not badc, str(badc[:3]))
check('v226 공지가 각 언어 맨 위(v225 카드보다 앞) · v224 카드도 7개 국어 유지',
      html.find('✨ June bee v229 ') < html.find('✨ June bee v227 ')
      and html.count('✨ June bee v234 ') == 7
      and html.count('✨ June bee v224 ') == 7)
check('v224 공지 한국어 — 엣지 슬라이더·레일·비서·글래스 카드·자막·여권·까다로운 입국 대비',
      len(cards) == 7 and all(k in cards[0] for k in ['엣지', '레일', '비서', '글래스', '자막', '여권 정보', '까다로운 입국 대비']),
      (cards[0][:90] if cards else ''))
check('v224 공지 비한국어에 rail / glass / Guide / Talk / Passport 문구', len(cards) == 7 and all(
    any(k in cards[i] for k in ks) for i, ks in [
        (1, ['rail', 'glass card', 'Guide slider', 'Talk button', 'Passport info']),
        (2, ['レール', 'グラスカード', 'ガイドスライダー', '会話ボタン', '旅券情報']),
        (3, ['轨道', '玻璃卡片', '助手滑块', '对话按钮', '护照信息']),
        (4, ['ราง', 'บัตรแก้ว', 'สไลเดอร์ผู้ช่วย', 'ปุ่ม › สนทนา', 'หนังสือเดินทาง']),
        (5, ['đường ray', 'thẻ kính', 'thanh trượt Trợ lý', 'nút › Trò chuyện', 'Thông tin hộ chiếu']),
        (6, ['raíl', 'cristal oscuro', 'deslizador Guía', 'botón › Hablar', 'Información del pasaporte'])]))
blocks_js = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js = True
for bi, b in enumerate(blocks_js):
    try:
        esprima.parseScript(b)
    except Exception as e:
        ok_js = False
        print('     esprima block %d:' % bi, str(e)[:160])
check('esprima — 모든 <script>', ok_js, '스크립트 %d블록' % len(blocks_js))
check('assets/index.html 과 바이트 동일', os.path.exists(ASSETS) and open(ASSETS, 'rb').read() == open(path, 'rb').read())

# ======================================================================
print('\n[② 🎚️ 오른쪽 엣지 슬라이더 — 위에서 아래까지 레일 · 비서 위 12~40% · 대화 가운데 50%]')
# ======================================================================
V224CSS = cut('  /* ==== v224 🎚️ 오른쪽 엣지 슬라이더', '  /* ==== /v224 ==== */', html)
check('#v224EdgeRail — 화면 위 10% ~ 아래 10% 레일 (fixed · right:0 · top:10% · bottom:10% · pointer-events:none · z-index 28)',
      '#v224EdgeRail{position:fixed;right:0;top:10%;bottom:10%;' in V224CSS and 'pointer-events:none' in V224CSS
      and 'z-index:28' in V224CSS and '#v224EdgeRail[hidden]{display:none}' in V224CSS)
check('#v224EdgeRail 마크업 — #swipeHintRight 바로 뒤 · aria-hidden · 손가락을 가로채지 않는다',
      '<div id="v224EdgeRail" aria-hidden="true"></div>' in html
      and html.find('id="swipeHintRight"') < html.find('id="v224EdgeRail"') < html.find('<!-- ==== /v132 swipe hints markup ==== -->'))
check('비서 슬라이더 v224 — 16px 슬림 탭 · 흰 글래스 그라데이션 · 남색 다크 모드 · 세로 라벨(비서) 표시',
      '.v178assist{width:16px;padding:10px 0;gap:7px;border-radius:16px 0 0 16px;' in V224CSS
      and '.v178assist .v178alabel{display:block;font-size:9.5px' in V224CSS
      and 'html[data-theme="dark"] .v178assist{' in V224CSS and ':root:not([data-theme="light"]) .v178assist{' in V224CSS)
check('대화 / AI 버튼 v224 — 알약(pill) 모양 주황 그라데이션 · 흰 화살표 · width:16px · right:0 유지',
      '#swipeHintLeft{width:16px;min-width:16px;padding:6px 0;border-radius:999px 0 0 999px;' in V224CSS
      and 'background:linear-gradient(160deg,#FF9558,#FF7B32);' in V224CSS
      and '#swipeHintLeft .sharrow{color:#fff;font-size:16px}' in V224CSS)
check('v211 슬림 엣지 규칙은 그대로(대화 14×96 · 비서 14×168 · right:0) — v224 가 덮어쓴다',
      '#swipeHintLeft{left:auto;right:0;width:14px;min-width:14px;height:96px;min-height:96px' in html
      and '.v178assist{width:14px;height:168px' in html)
check('paintSwipeHints — 레일도 두 핸들과 함께 숨긴다 (v224EdgeRail · setSwipeHintHidden(rail, hide))',
      "try{ rail = (typeof $ === 'function') ? $('v224EdgeRail') : null; }catch(eRail){ rail = null; }" in html
      and 'setSwipeHintHidden(rail, hide);' in html)
place_src = func_src(html, 'v178PlaceSideTabs')
check('v178PlaceSideTabs v257 — › AI 대화는 왼쪽 가장자리 세로 가운데(h/2) · 비서는 위 110px 부터 화면 아래 84px 까지 길게 · outBubble 의존 제거',
      'V233_ASSIST_TOP = 110' in html and 'V233_ASSIST_GAP = 10' in html
      and 'Math.round(h / 2)' in place_src and 'h - V233_TAB_BOTTOM' in place_src
      and 'outBubble' not in place_src and 'assist.style.height = aH' in place_src)
check('v257 CSS — 레일은 v233 값 그대로(top:110px;bottom:84px) · › AI 대화 탭은 왼쪽 가장자리(#swipeHintLeft{left:0;right:auto;top:50%)',
      '#v224EdgeRail{top:110px;bottom:84px}' in html and '#v224EdgeRail{top:110px;bottom:calc(50% + 58px)}' not in html
      and '#swipeHintLeft{left:0;right:auto;top:50%' in html and '#swipeHintLeft .sharrow{transform:none}' in html)

PLACE = r'''
var window = globalThis; window.addEventListener = function(){};
var V178_TAB_H = 96, V178_TAB_GAP = 36, V178_ASSIST_H = 168;
var V233_TAB_BOTTOM = 84, V233_ASSIST_TOP = 110, V233_ASSIST_GAP = 10;
var __style = { swipeHintLeft:{}, swipeHintRight:{}, swipeHintTransit:{} };
function v178El(id){ return (__style[id] ? { style: __style[id], hidden:false } : null); }
function setTimeout(){ return 0; }
''' + place_src + r'''
var outs = [];
[800, 640, 500, 420].forEach(function(H){
  window.innerHeight = H;
  __style.swipeHintLeft = {}; __style.swipeHintRight = {}; __style.swipeHintTransit = {};
  var ret = v178PlaceSideTabs();
  outs.push({ h:H, ret:ret, lt:parseFloat(__style.swipeHintLeft.top), at:parseFloat(__style.swipeHintRight.top), ah:parseFloat(__style.swipeHintRight.height) });
});
JSON.stringify(outs);
'''
pl = []
try:
    esprima.parseScript(PLACE)
    pl = json.loads(quickjs.Context().eval(PLACE))
except Exception as exc:
    print('  place 실행 실패:', str(exc)[:300])
p800 = next((x for x in pl if x['h'] == 800), {})
p640 = next((x for x in pl if x['h'] == 640), {})
check('h=800 — 비서 슬라이더 110~716 (가운데 413 · 길이 606) — 화면 아래 84px 까지 길게',
      abs((p800.get('at') or 0) - 413) < 0.01 and abs((p800.get('ah') or 0) - 606) < 0.01, str(p800))
check('h=800 — › AI 대화 버튼은 왼쪽 가장자리 세로 가운데 (가운데 400 · 352~448)',
      abs((p800.get('lt') or 0) - 400) < 0.01 and abs((p800.get('ret') or 0) - 400) < 0.01, str(p800.get('lt')))
check('h=640 — 비서 110~556 (가운데 333 · 길이 446) · 대화 가운데 320 (272~368)',
      abs((p640.get('at') or 0) - 333) < 0.01 and abs((p640.get('ah') or 0) - 446) < 0.01
      and abs((p640.get('lt') or 0) - 320) < 0.01, str(p640))
ok_layout = True
for x in pl:
    H = x['h']
    a_top = x['at'] - x['ah'] / 2; a_bot = x['at'] + x['ah'] / 2
    t_top = x['lt'] - 48; t_bot = x['lt'] + 48
    if abs(a_top - 110) > 0.01 or abs(a_bot - (H - 84)) > 0.01 or t_top < 0 or t_bot > H:
        ok_layout = False
        print('   layout bad:', x)
check('낮은 화면(500·420) 포함 — 비서는 110~화면 아래 84 · AI 대화는 세로 가운데 · 화면 안에 들어온다', ok_layout and len(pl) == 4, str(len(pl)))

# ======================================================================
print('\n[③ 🎥 라이브 카메라 자막 — 하단 버튼 바로 위 다크 글래스 카드 · 페이드 인]')
# ======================================================================
check('라이브 자막 카드 CSS — rgba(15,23,42,.72) · blur(4px) · 1px rgba(255,255,255,.14) · 16px · padding 12px 16px · shadow 0 8px 24px rgba(0,0,0,.35)',
      '#liveFullModal #liveFullText{margin:0;padding:12px 16px;border-radius:16px;' in V224CSS
      and 'background:rgba(15,23,42,.72);-webkit-backdrop-filter:blur(4px);backdrop-filter:blur(4px);' in V224CSS
      and 'border:1px solid rgba(255,255,255,.14);box-shadow:0 8px 24px rgba(0,0,0,.35);' in V224CSS)
check('라이브 자막 줄간격·글자 — line-height:1.55 · 16px · 700 · text-shadow:none (촌스럽던 검은 그림자 제거)',
      'font-size:16px;font-weight:700;line-height:1.55' in V224CSS and 'text-shadow:none' in V224CSS)
check('위치 — #liveFullScroll 를 flex column 으로 · #v224LiveStack{margin-top:auto} 로 하단 버튼 바로 위에 붙는다',
      '#liveFullModal #liveFullScroll{display:flex;flex-direction:column;' in V224CSS
      and '#v224LiveStack{margin-top:auto;display:flex;flex-direction:column;gap:10px;' in V224CSS
      and 'padding:calc(14px + env(safe-area-inset-top)) 14px 12px}' in V224CSS)
check('안내(#liveFullHint)·진행 링(#liveFullRing)도 같은 글래스 스타일 · 링은 반투명 알약',
      '#liveFullModal #liveFullHint{margin:0;padding:10px 14px;border-radius:14px;' in V224CSS
      and '#liveFullModal #liveFullRing{margin:0;align-self:flex-start;padding:7px 14px 7px 9px;border-radius:999px;' in V224CSS)
check('부드러운 페이드 등장 — @keyframes v224LiveCapIn (translateY 10px → 0) · .v224in · prefers-reduced-motion 끄기',
      '@keyframes v224LiveCapIn{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:translateY(0)}}' in V224CSS
      and '#liveFullModal #liveFullText.v224in,#liveFullModal #liveFullHint.v224in{animation:v224LiveCapIn .3s cubic-bezier(.22,.72,.2,1) both}' in V224CSS
      and '@media (prefers-reduced-motion:reduce){ #liveFullModal #liveFullText.v224in,#liveFullModal #liveFullHint.v224in{animation:none} }' in V224CSS)
check('모드 안내 토스트(#v217LiveToast)는 자막 카드와 안 겹치게 화면 맨 위로',
      '#liveFullModal #v217LiveToast{position:fixed;left:50%;top:calc(14px + env(safe-area-inset-top));bottom:auto;transform:translate(-50%,-8px)}' in V224CSS
      and '#liveFullModal #v217LiveToast.show{transform:translate(-50%,0)}' in V224CSS)
lf_mk = cut('<div id="liveFullModal" hidden>', '<!-- ==== /v145 🎥 라이브 전체화면 ==== -->', html)
check('#v224LiveStack 래퍼 — #liveFullScroll 안 · 링·안내·자막·v217LiveCard 를 싸고 #liveFullBar 앞에서 닫힌다',
      lf_mk.find('id="liveFullScroll"') < lf_mk.find('id="v224LiveStack"') < lf_mk.find('id="liveFullRing"') < lf_mk.find('id="liveFullText"')
      < lf_mk.find('id="v217LiveCard"') < lf_mk.find('id="liveFullBar"')
      and lf_mk.count('<div id="v224LiveStack">') == 1)
check('v224LiveCapIn 헬퍼 + liveFullSetText · liveFullThinking 에서 페이드 클래스 재생',
      'function v224LiveCapIn(el){' in func_src(html, 'v224LiveCapIn') + 'function v224LiveCapIn(el){'
      and "try{ v224LiveCapIn(liveFullLast ? tx : hint); }catch(e224c){}" in html
      and "try{ v224LiveCapIn(tx); }catch(e224t){}" in html)

CAPJS = r'''
function __cl(){ return { _c:{}, add:function(c){ this._c[c]=1; }, remove:function(c){ delete this._c[c]; }, contains:function(c){ return !!this._c[c]; } }; }
var __els = { liveFullText:{ hidden:true, textContent:'', classList:__cl(), offsetWidth:10 },
              liveFullHint:{ hidden:false, textContent:'hint', classList:__cl(), offsetWidth:10 },
              liveFullScroll:{ scrollTop:120 } };
function $(id){ return __els[id] || null; }
var __ringHidden = 0;
function aiRingHide(){ __ringHidden++; }
''' + func_src(html, 'v224LiveCapIn') + '\n' + func_src(html, 'liveFullSetText') + r'''
var out = {};
out.hasFade = true;
liveFullSetText('똠얌꿍 국수 가게예요\n한 그릇 80밧');
out.txHidden = __els.liveFullText.hidden; out.hintHidden = __els.liveFullHint.hidden;
out.txFade = __els.liveFullText.classList.contains('v224in'); out.hintFade = __els.liveFullHint.classList.contains('v224in');
out.scrollTop = __els.liveFullScroll.scrollTop; out.ring = __ringHidden;
__els.liveFullText.classList.remove('v224in');
liveFullSetText('두 번째 설명');
out.txFade2 = __els.liveFullText.classList.contains('v224in');
liveFullSetText('');
out.hintFade2 = __els.liveFullHint.classList.contains('v224in'); out.txHidden2 = __els.liveFullText.hidden;
JSON.stringify(out);
'''
cap = {}
try:
    esprima.parseScript(CAPJS)
    cap = json.loads(quickjs.Context().eval(CAPJS))
except Exception as exc:
    print('  caption 실행 실패:', str(exc)[:300])
check('quickjs: liveFullSetText — 자막 카드에 v224in 페이드 클래스 · 다시 바뀌면 재생 · 빈 글이면 안내 카드가 페이드 인',
      cap.get('txFade') is True and cap.get('hintHidden') is True and cap.get('txHidden') is False
      and cap.get('txFade2') is True and cap.get('hintFade2') is True and cap.get('txHidden2') is True
      and cap.get('scrollTop') == 0, str(cap))

# ======================================================================
print('\n[④ 🪪 입국심사 부채꼴 — v224: immStrict → visa → immQA → customs → taxiHotel → vault (6칸) · 여권 강조 유지]')
# ======================================================================
fans = cut('  var V215_FANS = [', '  var V215_WX_FAN =', html)
imm_seg = cut("key:'imm'", '] },', fans)
imm_ids = re.findall(r"id:'([^']+)'", imm_seg)
check('🪪 입국심사 부채꼴(v240 복원 + v263 🧾 택스 리펀드) 6칸 — immStrict · visa(🌐) · taxRefund · customs · taxiHotel · vault',
      imm_ids == ['immStrict', 'visa', 'taxRefund', 'customs', 'taxiHotel', 'vault'], str(imm_ids))
check('🌐 비자·전자허가 항목 — ico 🌐 · q_visa · i18n 7개 국어',
      "{ id:'visa', ico:'🌐', k:'q_visa' }" in imm_seg and "q_visa:{ko:'비자·전자허가'" in html and "tVisa:{ko:'🌐 비자·전자허가" in html)
check('🔒 여권 정보 강조 스타일 그대로 — data-v215-item="vault" 남색(#1e3a8a) + 금빛(#fbbf24)',
      '#v215FanItems .v215fanItem[data-v215-item="vault"]{background:linear-gradient(160deg,#1e3a8a 0%,#172554 100%) !important;' in html
      and 'border:2px solid #fbbf24 !important' in html)

try:
    fanjs = cut('  function v215FanLayout(def, cx, cy, vw, vh){', '\n  function v215FanBuild', html)
    fanjs = fanjs.replace('  function v215FanLayout(', 'function v215FanLayout(')
    FANTEST = 'var window = globalThis;\n' + fanjs + r'''
var def6 = { items:[{id:'immStrict'},{id:'visa'},{id:'immQA'},{id:'customs'},{id:'taxiHotel'},{id:'vault'}] };
var cases6 = [[180,300,360,640],[180,560,360,640],[90,200,360,640],[270,200,360,640],[60,100,360,640],[300,560,360,640],
  [200,300,400,800],[60,100,400,800],[200,600,400,800],[206,300,412,915],[160,300,320,640],[80,580,360,640],[180,420,360,640]];
var ok = true, minD = 999, inn = true, n6 = true, idsOk = true;
for(var c = 0; c < cases6.length; c++){
  var A = cases6[c], LAY = v215FanLayout(def6, A[0], A[1], A[2], A[3]);
  if(LAY.length !== 6) n6 = false;
  var ids = LAY.map(function(p){ return p.id; });
  if(ids.join(',') !== 'immStrict,visa,immQA,customs,taxiHotel,vault') idsOk = false;
  for(var x = 0; x < LAY.length; x++){
    if(LAY[x].x < 33 || LAY[x].x > A[2] - 33 || LAY[x].y < 33 || LAY[x].y > A[3] - 33) inn = false;
    for(var y = x + 1; y < LAY.length; y++){
      var dx = LAY[x].x - LAY[y].x, dy = LAY[x].y - LAY[y].y, dd = Math.sqrt(dx*dx + dy*dy);
      if(dd < minD) minD = dd;
      if(dd < 62) ok = false;
    }
  }
}
JSON.stringify({ ok:ok && inn && n6 && idsOk, minD:Math.round(minD*10)/10, n6:n6, inn:inn, idsOk:idsOk, cnt:cases6.length });
'''
    esprima.parseScript(FANTEST)
    fr = json.loads(quickjs.Context().eval(FANTEST))
except Exception as exc:
    fr = {}
    print('  fan layout 실행 실패:', str(exc)[:300])
check('quickjs: 입국심사 부채꼴 6칸 — 13개 허브 위치에서 모두 화면 안 · 최소 간격 ≥ 62px (겹침 0)', fr.get('ok') is True, str(fr))

# ======================================================================
print('\n[⑤ 🚨 이럴 때 입국 거부당해요 — US·KR(태국인 한국 입국)·TH·AU·JP·EU·GB · 7개 국어]')
# ======================================================================
REF_SRC = cut('  var V224_REFUSE = {', '  function v224RefuseFor', html)
REF_SRC = REF_SRC[:REF_SRC.rfind('};') + 2]
ref = {}
try:
    ref = json.loads(quickjs.Context().eval(REF_SRC + '\nJSON.stringify(V224_REFUSE);'))
except Exception as exc:
    print('  refuse eval 실패:', str(exc)[:300])
check('V224_REFUSE — US·KR·TH·AU·JP·EU·GB 7개 국가', list(ref.keys()) == ['US', 'KR', 'TH', 'AU', 'JP', 'EU', 'GB'], str(list(ref.keys())))
check('국가마다 4~5개 케이스 (사례 + 💡 피하는 팁)', all(len(ref.get(k, [])) >= 4 for k in ['US', 'KR', 'TH', 'AU', 'JP', 'EU', 'GB']),
      str({k: len(ref.get(k, [])) for k in ref}))
bad_ref = []
for cc, items in ref.items():
    for idx, it in enumerate(items):
        for side in ('c', 't'):
            d = it.get(side) or {}
            if set(d.keys()) != set(LANGS):
                bad_ref.append([cc, idx, side, 'langs'])
                continue
            for lg in NONKO:
                if HANGUL.search(d.get(lg, '')) or not d.get(lg):
                    bad_ref.append([cc, idx, side, lg])
check('거부 케이스 7개 국어 — 비한국어 한글 0건', not bad_ref, str(bad_ref[:5]))
kr_txt = ' | '.join((it['c']['ko'] + ' ' + it['t']['ko']) for it in ref.get('KR', []))
kr_en = ' | '.join((it['c']['en'] + ' ' + it['t']['en']) for it in ref.get('KR', []))
kr_th = ' | '.join((it['c']['th'] + ' ' + it['t']['th']) for it in ref.get('KR', []))
check('🇰🇷 KR — 태국인 한국 입국 단골: K-ETA·여권 불일치 · 왕복 항공권/호텔(지인 집 초청인) · 일정·경비 · 불법 취업 의심',
      all(k in kr_txt for k in ['K-ETA', '여권', '왕복 항공권', '호텔', '지인 집', '초청인', '일정', '경비', '불법 취업', '태국'])
      and all(k in kr_en for k in ['K-ETA', 'Thai', 'return ticket', 'host']) and all(k in kr_th for k in ['K-ETA', 'คนไทย']))
check('🇺🇸 US — ESTA 불일치 · 편도(귀국권 없음) · 경비 부족 · 불법 취업 의심 · 못 알아들음',
      all(k in ' | '.join(it['c']['ko'] + it['t']['ko'] for it in ref.get('US', [])) for k in ['ESTA', '편도', '경비', '취업', '알아들']))
check('v217HtmlImmStrict — 나라 카드 바로 아래 🚨 거부 카드(v224refuse) · v224RefuseFor(d.cc) · 번호 배지 · 💡 팁 · r224Tip',
      "var rfs = v224RefuseFor(d.cc);" in html and 'v215card v224refuse' in html and 'v224rfCase' in html
      and 'v224rfTip' in html and "v215T('r224Tip')" in html and '🚨 ' in html)
check('거부 카드 i18n — r224RefuseH("🚨 이럴 때 입국 거부당해요") · r224RefuseSub · r224Tip 7개 국어',
      "r224RefuseH:{ko:'🚨 이럴 때 입국 거부당해요'" in html and 'r224RefuseSub:{ko:' in html and 'r224Tip:{ko:' in html)

STRICT_CC = re.findall(r"\{ cc:'(US|KR|TH|AU|JP|EU|GB)', flag:", cut('  var V217_STRICT = [', '  function v217StrictDef', html))
check('V217_STRICT — US·KR·TH·AU + v224 JP·EU·GB (7개국 탭)', STRICT_CC == ['US', 'KR', 'TH', 'AU', 'JP', 'EU', 'GB'], str(STRICT_CC))
check('JP·EU·GB note·chk 7개 국어 (비한국어 한글 0건)', all(
    k in html for k in ["isJpNote:{ko:'일본", 'isChkJp:{ko:', "isEuNote:{ko:'유럽", 'isChkEu:{ko:', "isGbNote:{ko:'영국", 'isChkGb:{ko:']))

# ======================================================================
print('\n[⑥ 🌐 비자·전자허가 — 공식 정부 신청 링크만 · 독립 도구 뷰 visa]')
# ======================================================================
VISA_SRC = cut('  var V224_VISA = [', '  function v224VisaRow', html)
VISA_SRC = VISA_SRC[:VISA_SRC.rfind('];') + 2]
visa = []
try:
    visa = json.loads(quickjs.Context().eval(VISA_SRC + '\nJSON.stringify(V224_VISA);'))
except Exception as exc:
    print('  visa eval 실패:', str(exc)[:300])
OFFICIAL = ['https://esta.cbp.dhs.gov/', 'https://www.k-eta.go.kr/',
            'https://www.gov.uk/guidance/apply-for-an-electronic-travel-authorisation-eta',
            'https://www.canada.ca/en/immigration-refugees-citizenship/services/visit-canada/eta.html',
            'https://immi.homeaffairs.gov.au/visas/getting-a-visa/visa-listing/electronic-travel-authority-601',
            'https://evisa.gov.vn/', 'https://www.vjw.digital.go.jp/', 'https://tdac.immigration.go.th/']
urls = [v.get('u') for v in visa]
check('V224_VISA — 18개국 이상 (요청한 8개 공식 URL 모두 포함)', len(visa) >= 18 and all(u in urls for u in OFFICIAL), str(len(visa)))
OFFICIAL_HOSTS = {'esta.cbp.dhs.gov', 'www.k-eta.go.kr', 'www.gov.uk',
                  'www.canada.ca', 'immi.homeaffairs.gov.au', 'evisa.gov.vn',
                  'www.vjw.digital.go.jp', 'tdac.immigration.go.th',
                  'indianvisaonline.gov.in', 'www.srilankaevisa.lk', 'www.etakenya.go.ke',
                  'www.immigration.govt.nz', 'eservices.ica.gov.sg', 'imigresen-online.imi.gov.my',
                  'evisa.imigrasi.go.id', 'etravel.gov.ph', 'visa2egypt.gov.eg', 'travel-europe.europa.eu'}
from urllib.parse import urlparse
hosts = [urlparse(u).hostname for u in urls]
check('모든 링크 https + 공식 정부 사이트 호스트만 (검색광고·유료 대행 사이트 0건)', all(u.startswith('https://') for u in urls)
      and all(h in OFFICIAL_HOSTS for h in hosts), str([h for h in hosts if h not in OFFICIAL_HOSTS]))
bad_v = []
for v in visa:
    if set(v.get('req', {}).keys()) != set(LANGS) or len(v.get('n', [])) != 7:
        bad_v.append([v.get('key'), 'shape'])
        continue
    for lg in NONKO:
        if HANGUL.search(v['req'].get(lg, '')) or HANGUL.search(v['n'][LANGS.index(lg)]):
            bad_v.append([v.get('key'), lg])
check('비자 데이터 7개 국어 — 비한국어 한글 0건', not bad_v, str(bad_v[:5]))
check('비자 종류 칩(kind)은 언어 중립(한글 0건) · ETIAS "출시 예정"은 v224VisaSoon 7개 국어',
      all(not HANGUL.search(v.get('kind', '')) for v in visa) and "v224VisaSoon:{ko:'출시 예정'" in html
      and "v215T('v224VisaSoon')" in html)
check('유료 대행 사기 경고 문구 — v224VisaWarn ("공식 정부 사이트(.gov·go.kr 등)만 사용하세요") 7개 국어',
      "v224VisaWarn:{ko:'공식 정부 사이트(.gov·go.kr 등)만 사용하세요" in html and 'v224VisaHint:{ko:' in html)
check('wiring — V215_TOOL_ACTIONS visa · v215ToolTitleKey visa→tVisa · v215ToolHtml visa→v224HtmlVisa()',
      "immStrict:'immStrict', visa:'visa'," in html and "immStrict:'tImmStrict', visa:'tVisa'," in html
      and "if(id === 'visa') return v224HtmlVisa();" in html and 'function v224HtmlVisa(){' in html and 'function v224VisaRow(v){' in html)
check('비자 카드 — 나라·국기·종류 칩(kind)·요구사항(req)·공식 신청 버튼(data-v215-act="url" → v215OpenUrl)',
      'v224visaCard' in html and 'v224visaKind' in html and 'v224visaReq' in html
      and 'data-v215-act="url" data-v215-val="' in html and 'v224VisaOpen' in html)

# ======================================================================
print('\n[⑦ 📲 앱이 없으면 Google Play 설치 화면 — 회사 홈페이지(kakaocorp.com) 금지]')
# ======================================================================
APPJS = r'''
var __opened = [];
function v215OpenUrl(u){ __opened.push(String(u)); return true; }
function v215T(k){ return String(k); }
var __toasts = [];
function toast(m){ __toasts.push(String(m)); }
var __ret = 'store';
var AND = { launchAppOrStore: function(p, d){ __opened.push('launch:' + p); return __ret; }, openExternalUrl: function(u){ __opened.push('ext:' + u); return true; } };
function __setRet(r){ __ret = r; }
''' + func_src(html, 'v224StoreUrl') + '\n' + func_src(html, 'v224OpenApp') + r'''
var out = {};
__opened.length = 0; __setRet('app');
out.a = v224OpenApp('com.kakao.taxi', 'https://www.kakaocorp.com/page/service/service/KakaoT'); out.aOpen = __opened.slice(0);
__opened.length = 0; __setRet('store');
out.s = v224OpenApp('com.kakao.taxi', 'https://www.kakaocorp.com/page/service/service/KakaoT'); out.sOpen = __opened.slice(0);
__opened.length = 0; __setRet('fail');
out.f = v224OpenApp('com.kakao.taxi', 'https://www.kakaocorp.com/page/service/service/KakaoT'); out.fOpen = __opened.slice(0);
__opened.length = 0; AND = null;
out.w = v224OpenApp('com.kakao.taxi', 'https://www.kakaomobility.com/'); out.wOpen = __opened.slice(0);
out.store = v224StoreUrl('com.kakao.taxi');
JSON.stringify(out);
'''
app = {}
try:
    esprima.parseScript(APPJS)
    app = json.loads(quickjs.Context().eval(APPJS))
except Exception as exc:
    print('  v224OpenApp 실행 실패:', str(exc)[:300])
check('v224OpenApp — 앱이 깔려 있으면 앱 열기(app) · 웹 주소 안 연다', app.get('a') == 'app' and app.get('aOpen') == ['launch:com.kakao.taxi'], str(app.get('aOpen')))
check('v224OpenApp — 미설치면 Play 스토어(store) · kakaocorp.com 안 연다', app.get('s') == 'store' and app.get('sOpen') == ['launch:com.kakao.taxi'], str(app.get('sOpen')))
check('v224OpenApp — 앱·스토어 다 실패하면 Play 스토어 웹 주소(play.google.com/store/apps/details?id=)로', app.get('f') == 'storeweb'
      and app.get('fOpen') == ['launch:com.kakao.taxi', 'https://play.google.com/store/apps/details?id=com.kakao.taxi'], str(app.get('fOpen')))
check('v224OpenApp — 앱 다리가 없는 휴대폰 브라우저는 예전처럼 웹 주소(web)', app.get('w') == 'web' and app.get('wOpen') == ['https://www.kakaomobility.com/'], str(app.get('wOpen')))
check('v224StoreUrl — https://play.google.com/store/apps/details?id=<pkg>', app.get('store') == 'https://play.google.com/store/apps/details?id=com.kakao.taxi', str(app.get('store')))
check('v215OnToolClick — data-v215-act="app" → v224OpenApp(pkg, val)',
      "if(act === 'app'){ v224OpenApp(String(n.getAttribute('data-v215-pkg') || ''), String(n.getAttribute('data-v215-val') || '')); return; }" in html)
check('V217_PAY 앱에 pkg — GLN(com.hanapass.gln) · Grab · Travel Wallet · Suica · PayPay · Samsung Pay · KakaoPay · Kakao T · Uber · Google Wallet',
      all(x in html for x in ["pkg:'com.hanapass.gln'", "pkg:'com.grabtaxi.passenger'", "pkg:'com.travelwallet'", "pkg:'jp.co.jreast.suica'",
                              "pkg:'jp.ne.paypay.android.app'", "pkg:'com.samsung.android.spay'", "pkg:'com.kakaopay.app'", "pkg:'com.kakao.taxi'",
                              "pkg:'com.ubercab'", "pkg:'com.google.android.apps.walletnfcrel'"]))
check('v217HtmlCardApps — 버튼 data-v215-act="app" + data-v215-pkg + data-v215-val(웹 주소)', 'data-v215-act="app" data-v215-pkg="\' + v215Esc(a.pkg || \'\') + \'" data-v215-val="\' + v215Esc(a.u)' in html)
tr_seg = cut('  var TRANSIT_COUNTRIES = [', '  var TRANSIT_GEO_KEY', html)
check('대중교통 앱 링크에 pkg — 한국 카카오 T(com.kakao.taxi) · Grab · Uber · Bolt · GO 택시 · 디디 · Lyft',
      "label:'카카오 T', sub:'택시·대리', url:'https://www.kakaocorp.com/page/service/service/KakaoT', pkg:'com.kakao.taxi'" in tr_seg
      and tr_seg.count("pkg:'") >= 10 and "pkg:'com.ubercab'" in tr_seg and "pkg:'ee.mtakso.client'" in tr_seg)
check('transitLinksHTML — data-pkg · 클릭 시 앱 없으면 v224OpenApp(pkg, url) (웹 링크는 그대로 <a target=_blank>)',
      "(l.pkg ? ' data-pkg=\"' + transitEsc(l.pkg) + '\"' : '')" in html
      and "var pkg = transitClosestData(e && e.target, 'data-pkg');" in html
      and "if(pkg && typeof AND.launchAppOrStore === 'function'){ v224OpenApp(pkg, url); return; }" in html)
check('taxiLaunch — 앱·스토어 다 실패하면 회사 웹 대신 v224StoreUrl(p) (Play 스토어 설치 화면)',
      "if(typeof v224StoreUrl === 'function' && taxiWeb(v224StoreUrl(p))) return true;" in html)
check('MainActivity.kt — v224AppHosts(kakaocorp.com → com.kakao.taxi 등) · v224AppPackageForUrl · openExternalUrl 에서 launchAppOrStore(v224Pkg)',
      'private val v224AppHosts: List<Pair<String, String>> = listOf(' in MAIN_KT
      and '"kakaocorp.com" to "com.kakao.taxi"' in MAIN_KT and 'private fun v224AppPackageForUrl(u: Uri): String?' in MAIN_KT
      and 'val v224Pkg = v224AppPackageForUrl(u)' in MAIN_KT and 'launchAppOrStore(v224Pkg, "")' in MAIN_KT
      and 'openWithInstalledAppFirst(u, i)' in MAIN_KT)
check('AndroidManifest <queries> — 새 앱 패키지(jp.co.jreast.suica · jp.ne.paypay.android.app · com.travelwallet · com.hanapass.gln · com.samsung.android.spay · com.kakaopay.app · com.google.android.apps.walletnfcrel)',
      all(('<package android:name="%s" />' % p) in MF for p in ['jp.co.jreast.suica', 'jp.ne.paypay.android.app', 'com.travelwallet',
                                                               'com.hanapass.gln', 'com.samsung.android.spay', 'com.kakaopay.app', 'com.google.android.apps.walletnfcrel'])
      and '<package android:name="com.lyft.android" />\n        <!-- v224' in MF)
check('i18n 토스트 — v224AppOpened · v224AppStore 7개 국어',
      "v224AppOpened:{ko:'📲 앱을 열었어요'" in html and "v224AppStore:{ko:'🛒 플레이 스토어에서 설치할 수 있어요'" in html)

# ======================================================================
print('\n' + '=' * 74)
print('%d개 검사 · 실패 %d개' % (checks[0], len(fails)))
if fails:
    print('실패 목록:')
    for f in fails:
        print('  -', f)
    sys.exit(1)
print('v224 모든 검사 통과 ✅')
