# -*- coding: utf-8 -*-
"""v210 검사 2 — 💸 바가지 판독기 3가지 개선 + 🌤️ 여행비서 맨 아래 줄(2개 → 쭈룩 펼침)

준 요청(2026-12-18 · 스크린샷 1000005776/5778/5780 + 추가 요청)
  ① 빨강 — 「주문 메뉴 · 영수증」 탭에서 영수증 찍기/앨범 카드(#v186RcpShotCard) ·
     🔎 주문 메뉴와 영수증 대조하기(#v186CheckBtn) · 📋 총주문 내역(#v186TotalBtn) · ①②③④ 알약 줄(#v193FlowBar) 제거
     (사진 입력 hidden input · 진행 링 · 다시 찍기 안내는 남기고, 대조는 탭을 열면 자동)
  ② 파랑 — 영수증 품목마다 🟢 적정 / 🟡 약간 비쌈 / 🔴 바가지 + 보통 시세 범위 배지 (AI 1회 → JSON → 캐시)
  ③ 주황 — 💬 추가 질문 패널의 ✕ 질문 닫기 (패널만 접고 판독기 창은 그대로)
  ④ 🌤️ — 맨 아래 줄은 🌤️ · 🆘 둘만, 🌤️ 를 누르면 🌤️날씨 · 🍽️맛집 · 💵팁 · 💬수다방이 왼쪽→오른쪽 stagger 로 펼쳐짐

  python3 tests/v210_ripoff_price_norm.py [index.html 경로]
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
        print('  OK   %-62s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-62s %s' % (name, detail))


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


print('v210-2 검사 —', path)

MODAL = block('<div id="ripoffModal" hidden>', '<!-- ==== /v157 💸 바가지 판독기 ==== -->')
PANE = block('<div id="ripoffPaneCheck" hidden>', '<!-- ==== /v157 💸 바가지 판독기 ==== -->')
V210 = cut('/* ==== v210 💸 바가지 판독기 3가지', '/* ==== /v210 💸 바가지 판독기')
CSS = html[html.index('<style>'):html.index('</style>')]
AI_MK = block('<div id="aiMainBox">', '<div id="aiSettingsBox" hidden')
V186_I18N = block('var V186_I18N = {', '\n};\n')
V160_SRC = html[html.find('var V160_T = {'):html.find('\n\n\n  };', html.find('var V160_T = {')) + len('\n\n\n  };')]

# ======================================================================
# ① 빨강 — 중복 UI 제거
# ======================================================================
print('\n[① 「주문 메뉴 · 영수증」 탭 정리]')
for gone in ['v186RcpShotCard', 'v186RcpCamBtn', 'v186RcpAlbumBtn', 'v186RcpEmpty',
             'v186CheckBtn', 'v186TotalBtn', 'v186ShotRow', 'v193FlowBar',
             'v193FlowMenu', 'v193FlowRcp', 'v193FlowExpense', 'v193FlowRipoff']:
    check('제거 ' + gone, ('id="%s"' % gone) not in MODAL)
check('영수증 찍기 문구도 사라짐', '📷 영수증 찍기' not in MODAL and '🔎 주문 메뉴와 영수증 대조하기' not in MODAL
      and '📋 총주문 내역' not in MODAL)
check('사진 입력(hidden)은 남는다', 'id="v186RcpCamInput"' in PANE and 'id="v186RcpAlbumInput"' in PANE
      and 'capture="environment"' in PANE)
check('진행 링 · 다시 찍기 안내는 남는다', 'id="v186RcpRing"' in PANE and 'id="v186RcpRetry"' in PANE
      and 'id="v186RcpBusy"' in PANE)
check('남은 카드는 주문한 메뉴 · 대조 결과 · 영수증 품목 뿐',
      [x for x in re.findall(r'class="v186card" id="(\w+)"', PANE)] == ['v186MenuCard', 'v186RcpCard'])
check('대조 결과가 주문 카드와 품목 카드 사이', PANE.find('id="v186MenuCard"') < PANE.find('id="v186Result"')
      < PANE.find('id="v186RcpCard"'))
check('deleted CSS — #v186TotalBtn · #v186CheckBtn · #v193FlowBar', '#v186TotalBtn' not in CSS
      and '#v186CheckBtn' not in CSS and '#v193FlowBar' not in CSS)
check('js — v210AutoCompare 가 탭을 열면 조용히 다시 대조', 'function v210AutoCompare(' in V210
      and 'v186RefreshCompare' in func_src(V210, 'v210AutoCompare'))
check('js — v186OnOpen 이 v210AutoCompare 를 부른다', 'v210AutoCompare()' in func_src(html, 'v186OnOpen'))
check('js — v193OpenReceiptCheck 는 hidden input 으로 계속 카메라를 연다', 'v186RcpCamInput' in func_src(html, 'v193OpenReceiptCheck'))

# ======================================================================
# ② 파랑 — 영수증 품목 현지 시세 배지
# ======================================================================
print('\n[② 영수증 품목 현지 시세 배지]')
check('mk 시세 안내 줄 #v210NormTx', 'id="v210NormTx"' in PANE and 'class="v210norm"' in PANE)
check('mk 안내 줄이 품목 목록 위', PANE.find('id="v210NormTx"') < PANE.find('id="v186RcpRows"'))
for fn in ['v210NormCache', 'v210NormFlush', 'v210NormSigOf', 'v210NormPrompt', 'v210NormParse',
           'v210NormBadgeTx', 'v210NormPaint', 'v210NormRun', 'v210NumTx']:
    check('js function ' + fn, ('function %s(' % fn) in V210)
check('js 캐시 키 jb210_price_norm_v1', "V210_NORM_KEY = 'jb210_price_norm_v1'" in V210)
check('js prompt — JSON 만 답하라고 시킨다', '{"items":[{"i":0,"v":"ok","lo":60,"hi":120}]}' in V210
      and 'ok (fair)' in V210 and 'rip (rip-off)' in V210 and 'na (cannot judge' in V210)
check('js prompt — 통화·품목 줄을 넣는다', "'The currency on this receipt is '" in V210
      and 'items[i]' in V210 or 'String(it.ko || it.native' in V210)
check('js parse — 코드펜스/잡문 사이 JSON 만 잘라 낸다', "t.indexOf('{')" in func_src(V210, 'v210NormParse')
      and "t.lastIndexOf('}')" in func_src(V210, 'v210NormParse'))
check('js 항목마다 data-i + 배지 span', "setAttribute('data-i'" in func_src(html, 'v186PaintRcp')
      and "'v210nb'" in func_src(html, 'v186PaintRcp'))
check('js v186PaintRcp 끝에서 배지 칠하기·조회', 'v210NormPaint()' in func_src(html, 'v186PaintRcp')
      and 'v210NormRun(r)' in func_src(html, 'v186PaintRcp'))
check('js 인터넷·키 없으면 지어내지 않고 안내만', 'v186AiReady' in func_src(V210, 'v210NormRun')
      and 'v210NormOffline' in V210 and 'v210NormNoKey' in V210)
check('css .v210nb.ok/.high/.rip + 다크', '.v210nb.ok{' in CSS and '.v210nb.high{' in CSS and '.v210nb.rip{' in CSS
      and 'html[data-theme="dark"] .v210nb.rip{' in CSS)
check('css 배지가 가격 아래 줄로', '.v186rows li{flex-wrap:wrap}' in CSS and 'flex:0 0 100%' in CSS)

i18n_keys = ['v210Ok', 'v210High', 'v210Rip', 'v210Usual', 'v210NormBusy', 'v210NormSum',
             'v210NormFail', 'v210NormOffline', 'v210NormNoKey', 'v210AskHead', 'v210AskClose']
rows = dict(re.findall(r'\n  (v210\w+):\{([^\n]*)\}', V186_I18N))
bodies = dict((k, (v or '').strip()) for k, v in rows.items())
bad = [k for k in i18n_keys if k not in bodies
       or not all(re.search(r"(?:^|, )%s:'" % L, bodies[k]) for L in ALL_LANGS)
       or any(HANGUL.search(re.search(r"%s:'([^']*)'" % L, bodies[k]).group(1)) for L in LANGS)]
check('V186_I18N — v210 11키 7개 국어 · 비한국어 한국어 0건', not bad, str(bad[:4]))

# ======================================================================
# ③ 주황 — ✕ 질문 닫기
# ======================================================================
print('\n[③ ✕ 질문 닫기]')
ASK = block('<div id="v186AskDock" hidden>', '</div>\n\n  <div id="ripoffBar">')
check('mk 질문 줄 #v186AskHead + #v186AskClose', 'id="v186AskHead"' in ASK and 'id="v186AskClose"' in ASK
      and '✕ 질문 닫기' in ASK)
check('mk 질문 줄이 ①번 단추와 질문 칩 사이', ASK.find('id="v186AskToggle"') < ASK.find('id="v186AskHead"')
      < ASK.find('id="v186AskChips"'))
check('mk 질문 줄은 처음엔 숨김', 'id="v186AskHead" hidden' in ASK)
check('js 펼치면 질문 줄이 보인다', "v186El('v186AskHead')" in func_src(html, 'v186AskExpand')
      and 'hd.hidden = !on' in func_src(html, 'v186AskExpand'))
check('js 접으면 지난 답도 함께 접힘', 'an.hidden = true' in func_src(html, 'v186AskExpand'))
check('js 질문 닫기 = v186AskReset (창은 안 닫는다)', "on('v186AskClose', 'click'" in html
      and 'v186AskReset()' in block("on('v186AskClose', 'click'", '});'))
check('js v186AskReset 이 질문 줄도 숨긴다', "v186El('v186AskHead')" in func_src(html, 'v186AskReset'))
check('js 판독기 닫기(ripoffClose)는 그대로', 'function ripoffClose(' in html
      and 'v186AskReset' not in func_src(html, 'ripoffClose'))
check('js 언어 바꾸면 질문 줄 글자도', "v186AskHeadLab:'v210AskHead', v186AskClose:'v210AskClose'" in html)

# ======================================================================
# ④ 🌤️ 맨 아래 줄
# ======================================================================
print('\n[④ 🌤️ · 🆘 두 개 → 쭈룩 펼침]')
FORK = block('<div id="aiTripRow3" class="v210fork">', '</div>\n      <!-- ==== v164', AI_MK)
check('mk 한 줄 그릇 #aiTripRow3.v210fork', 'id="aiTripRow3" class="v210fork"' in AI_MK)
check('mk 왼쪽 🌤️ 허브 단추 #v210HubBtn', 'id="v210HubBtn"' in FORK and '🌤️' in FORK
      and 'aria-expanded="false"' in FORK and 'aria-controls="v210HubMore"' in FORK)
check('mk 오른쪽 🆘 단추 #aiSosBtn', 'id="aiSosBtn"' in FORK and '🆘' in FORK)
check('mk 펼침 상자 #v210HubMore 안 = 🌤️ 날씨 · 💵 팁 (v229: 🍽️ 맛집은 🍽️ 레스토랑 부채꼴 · v299: ✉️ 문의 이메일은 TRAVEL VOICE 푸터 알약 버튼으로 이동)',
      'id="v210HubMore"' in FORK
      and [x for x in re.findall(r'id="(hub\w+Btn)"', FORK)] == ['hubWeatherBtn', 'hubTipBtn']
      and 'class="footlink footmail" id="hubChatBtn"' in html)
check('mk 기본은 허브·긴급만 보이게 — 펼침 상자는 폭 0', '#v210HubMore{display:flex' in CSS
      and 'max-width:0' in CSS)
check('mk 허브가 맨 앞 · 긴급이 맨 뒤(오른쪽 자동)', FORK.find('id="v210HubBtn"') < FORK.find('id="v210HubMore"')
      < FORK.find('id="aiSosBtn"') and '#aiTripRow3.v210fork > #aiSosBtn{margin-left:auto' in CSS)
check('css 펼치면 폭이 늘어난다', '#aiTripRow3.v210fork.open #v210HubMore{max-width:calc(100% - 168px);opacity:1;overflow-x:auto;-webkit-overflow-scrolling:touch;scrollbar-width:none}' in CSS)
check('css PPT 처럼 왼쪽→오른쪽 stagger (translateX + opacity + delay)',
      '@keyframes v210ForkIn' in CSS and 'translateX(-26px)' in CSS
      and 'animation-delay:calc(var(--i,0) * 70ms)' in CSS)
check('css 접힌 동안엔 눌리지도 보이지도 않는다',
      '#aiTripRow3.v210fork:not(.open) #v210HubMore{pointer-events:none}' in CSS
      and '#aiTripRow3.v210fork:not(.open) #v210HubMore > button{visibility:hidden}' in CSS)
check('css 다크 · 좁은 화면 · 움직임 줄이기 배려', 'html[data-theme="dark"] #v210HubMore > button' in CSS
      and '@media (max-width:360px)' in CSS and 'prefers-reduced-motion:reduce' in CSS)
check('js v210ForkSet 토글 · aria-expanded', 'function v210ForkSet(' in html
      and "setAttribute('aria-expanded'" in func_src(html, 'v210ForkSet')
      and "classList.add('open')" in func_src(html, 'v210ForkSet'))
_wire = block('function v210ForkWire', '})();')
check('js 🌤️ 누르면 토글 배선', "getElementById('v210HubBtn')" in _wire
      and "addEventListener('click'" in _wire and 'v210ForkSet()' in _wire)
check('js 허브 이름 7개 국어 (v210ForkTitle)', 'v210ForkTitle:' in V160_SRC
      and "tip('v210HubBtn', 'v210ForkTitle')" in html)
check('js 아이콘 단추를 글자로 덮지 않는다 (txt → tip) — v299: #hubChatBtn 은 글씨 있는 푸터 알약 버튼이라 txt 로 7개 국어', "txt('aiSosBtn'" not in html
      and "tip('aiSosBtn'" in html and "txt('hubWeatherBtn'" not in html
      and "txt('hubTipBtn'" not in html and "txt('hubChatBtn', 'hubChatBtn')" in html)

# ======================================================================
# ⑤ quickjs — JSON 파싱 · 배지 글자 · 펼침 토글
# ======================================================================
print('\n[⑤ quickjs 실행]')
H = r'''
var V205_TXT = {};
var localStorage = { _d:{}, getItem:function(k){ return (k in this._d) ? this._d[k] : null; },
  setItem:function(k, v){ this._d[k] = String(v); }, removeItem:function(k){ delete this._d[k]; } };
function v186Money(a, c){ return (String(c || '').toUpperCase() || '') + ' ' + Math.round(Number(a) || 0); }
function v186T(k, d){ return (d == null) ? String(k) : d; }
function v186El(id){ return __els[id] || null; }
function v186RcptLoad(){ return __rcpt; }
function v186MenuLoad(){ return __menu; }
var __refreshed = 0;
function v186RefreshCompare(){ __refreshed++; return true; }
var __rcpt = { cur:'THB', total:594, items:[
  { ko:'팟타이', native:'ผัดไทย', price:85 },
  { ko:'치킨 볶음밥', native:'ข้าวผัดไก่', price:75 },
  { ko:'소프트쉘 크랩 카레', native:'ปูม้านึ่งผัดผงกระหรี่', price:280 },
  { ko:'물', native:'น้ำเปล่า', price:15 } ] };
var __menu = { cur:'THB', total:490, items:[{ ko:'팟타이', price:120, qty:2 }] };
var __els = {};
function __mk(id){
  var e = { id:id, textContent:'', hidden:false, className:'', title:'', attrs:{}, kids:[],
    classList:{ _s:{}, add:function(c){ this._s[c]=1; }, remove:function(c){ delete this._s[c]; },
                contains:function(c){ return !!this._s[c]; }, toggle:function(c, on){ if(on) this.add(c); else this.remove(c); } },
    setAttribute:function(k,v){ this.attrs[k]=String(v); }, getAttribute:function(k){ return (this.attrs[k] != null) ? this.attrs[k] : null; },
    querySelector:function(sel){ for(var i=0;i<this.kids.length;i++){ if(('.' + this.kids[i].cls) === sel) return this.kids[i]; } return null; },
    appendChild:function(c){ this.kids.push(c); return c; } };
  __els[id] = e; return e;
}
var __badges = [];
for(var i = 0; i < 4; i++){
  var li = { cls:'', attrs:{ 'data-i':String(i) }, nb:{ className:'v210nb', hidden:true, textContent:'' },
    querySelector:function(sel){ return (sel === '.v210nb') ? this.nb : null; },
    getAttribute:function(k){ return this.attrs[k]; } };
  __badges.push(li);
}
__mk('v210NormTx');
var __rows = { querySelectorAll:function(sel){ return (sel === 'li[data-i]') ? __badges : []; } };
__els.v186RcpRows = __rows;
'''

BODY = r'''
var r = {};
function t(k, v){ r[k] = v; }
/* ---- JSON 파싱 ---- */
t('p_plain', JSON.stringify(v210NormParse('{"items":[{"i":0,"v":"ok","lo":60,"hi":120},{"i":2,"v":"rip","lo":150,"hi":250}]}')));
t('p_fence', JSON.stringify(v210NormParse('```json\n{"items":[{"i":1,"v":"high","lo":50,"hi":70,"x":1}]}\n```')));
t('p_bad', v210NormParse('sorry, no idea') === null);
t('p_badv', JSON.stringify(v210NormParse('{"items":[{"i":0,"v":"great","lo":1,"hi":2}]}')));
r.p_none = v210NormParse('{"items":[]}') === null;
/* ---- 배지 글자 ---- */
t('b_ok', v210NormBadgeTx({ v:'ok', lo:60, hi:120 }, 'THB'));
t('b_high', v210NormBadgeTx({ v:'high', lo:50, hi:70 }, 'THB'));
t('b_rip', v210NormBadgeTx({ v:'rip', lo:900, hi:1200 }, 'THB'));
t('b_norange', v210NormBadgeTx({ v:'ok', lo:0, hi:0 }, 'THB'));
/* ---- 시세 조회: 캐시가 없으면 AI 를 부르고, 받은 JSON 을 저장한다 ---- */
var __prompt = '', __calls = 0;
function callAiProvider(p, photo, opt){ __prompt = p; __calls++;
  return { then:function(ok){
    ok('{"items":[{"i":0,"v":"ok","lo":60,"hi":120},{"i":1,"v":"high","lo":50,"hi":70},' +
       '{"i":2,"v":"rip","lo":150,"hi":250},{"i":3,"v":"na","lo":0,"hi":0}]}');
    return { then:function(){} };
  } };
}
var __aiReady = { ok:true };
function v186AiReady(){ return __aiReady; }
r.run1 = v210NormRun();
t('calls1', __calls);
t('prompt_has_cur', __prompt.indexOf('THB') >= 0);
t('prompt_has_items', __prompt.indexOf('0. 팟타이 — 85') >= 0 && __prompt.indexOf('3. 물 — 15') >= 0);
t('prompt_json_only', __prompt.indexOf('{"items":[{"i":0,"v":"ok","lo":60,"hi":120}]}') >= 0);
t('saved', localStorage.getItem('jb210_price_norm_v1') != null);
t('badge0', __badges[0].nb.textContent + '|' + __badges[0].nb.className + '|' + __badges[0].nb.hidden);
t('badge1', __badges[1].nb.textContent + '|' + __badges[1].nb.className);
t('badge2', __badges[2].nb.textContent + '|' + __badges[2].nb.className);
t('badge3_hidden', __badges[3].nb.hidden === true);
t('note', __els.v210NormTx.textContent + '|' + __els.v210NormTx.hidden);
/* ---- 두 번째는 캐시에서 (AI 다시 안 부른다) ---- */
r.run2 = v210NormRun();
t('calls2', __calls);
/* ---- 인터넷이 없으면 배지 없이 안내만 ---- */
localStorage.removeItem('jb210_price_norm_v1');
v210NormMem = null; v210NormTried = {};
__aiReady = { ok:false, why:'offline' };
r.run3 = v210NormRun();
t('offline_note', __els.v210NormTx.textContent);
t('offline_calls', __calls);
JSON.stringify(r);
'''
JS = H + V160_SRC + V210 + BODY
res = {}
try:
    esprima.parseScript(JS)
    res = json.loads(quickjs.Context().eval(JS))
except Exception as exc:
    print('  실행 실패:', str(exc)[:400])

check('run JSON 파싱 — items 2개', len(json.loads(res.get('p_plain') or '[]')) == 2, str(res.get('p_plain'))[:80])
check('run JSON 파싱 — 코드펜스 사이도', len(json.loads(res.get('p_fence') or '[]')) == 1)
check('run JSON 파싱 — 잡문이면 null', res.get('p_bad') is True)
check('run JSON 파싱 — 모르는 판정은 버린다', res.get('p_badv') in ('[]', 'null'), str(res.get('p_badv')))
check('run JSON 파싱 — 빈 목록은 null', res.get('p_none') is True)
check('run 배지 🟢 적정 + 보통 60~120', res.get('b_ok') == '🟢 적정 · 보통 THB 60~120', res.get('b_ok'))
check('run 배지 🟡 약간 비쌈', res.get('b_high') == '🟡 약간 비쌈 · 보통 THB 50~70', res.get('b_high'))
check('run 배지 🔴 바가지', res.get('b_rip') == '🔴 바가지 · 보통 THB 900~1200', res.get('b_rip'))
check('run 범위 없으면 판정만', res.get('b_norange') == '🟢 적정')
check('run AI 1회 호출 · 프롬프트에 통화·품목', res.get('calls1') == 1 and res.get('prompt_has_cur') is True
      and res.get('prompt_has_items') is True, str(res.get('prompt_has_items')))
check('run 프롬프트는 JSON 만 답하라고', res.get('prompt_json_only') is True)
check('run 결과를 localStorage 에 캐시', res.get('saved') is True)
check('run 품목0 — 🟢 적정 · 보통 THB 60~120', res.get('badge0') == '🟢 적정 · 보통 THB 60~120|v210nb ok|false', res.get('badge0'))
check('run 품목1 — 🟡 약간 비쌈', res.get('badge1') == '🟡 약간 비쌈 · 보통 THB 50~70|v210nb high', res.get('badge1'))
check('run 품목2 — 🔴 바가지', res.get('badge2') == '🔴 바가지 · 보통 THB 150~250|v210nb rip', res.get('badge2'))
check('run 품목3 — 판정 불가(na)는 배지 없음', res.get('badge3_hidden') is True)
check('run 안내 줄 — 🟢1·🟡1·🔴1 개수', '🟢 1' in str(res.get('note')) and '🟡 1' in str(res.get('note'))
      and '🔴 1' in str(res.get('note')) and str(res.get('note')).endswith('|false'), str(res.get('note')))
check('run 같은 영수증은 AI 를 다시 부르지 않음 (캐시)', res.get('calls2') == 1, str(res.get('calls2')))
check('run 인터넷 없으면 안내만 · AI 호출 0', res.get('offline_calls') == 1 and '📡' in str(res.get('offline_note')),
      str(res.get('offline_note')))

# ---- 🌤️ 펼침 토글 quickjs ----
print('\n[⑤-2 quickjs — 🌤️ 펼침 토글]')
FORK_JS = r'''
var __r = {}, __row = null, __hub = null;
function __el(id){
  return { id:id, title:'', attrs:{},
    classList:{ _s:{}, add:function(c){ this._s[c]=1; }, remove:function(c){ delete this._s[c]; },
                contains:function(c){ return !!this._s[c]; } },
    setAttribute:function(k,v){ this.attrs[k]=String(v); }, getAttribute:function(k){ return this.attrs[k] || null; },
    addEventListener:function(t, f){ this._l = this._l || {}; this._l[t] = f; } };
}
__row = __el('aiTripRow3'); __hub = __el('v210HubBtn');
var __docs = { aiTripRow3:__row, v210HubBtn:__hub };
var document = { getElementById:function(id){ return __docs[id] || null; } };
function v160T(k, d){ return (k === 'v210ForkTitle') ? '🌤️ 펼치기' : d; }
var v186T = v160T;
'''
FORK_BODY = r'''
var o = {};
o.closed0 = __row.classList.contains('open');
o.aria0 = __hub.getAttribute('aria-expanded');
o.open1 = v210ForkSet();
o.open1_cls = __row.classList.contains('open');
o.open1_aria = __hub.getAttribute('aria-expanded');
o.open1_title = __hub.title;
o.open1_hub_class = __hub.classList.contains('on');
o.open2 = v210ForkSet();
o.open2_cls = __row.classList.contains('open');
o.open2_aria = __hub.getAttribute('aria-expanded');
o.force = v210ForkOpen();
o.force_cls = __row.classList.contains('open');
o.close = v210ForkClose();
o.close_cls = __row.classList.contains('open');
JSON.stringify(o);
'''
try:
    js = FORK_JS + func_src(html, 'v210ForkSet') + func_src(html, 'v210ForkOpen') + func_src(html, 'v210ForkClose') + FORK_BODY
    esprima.parseScript(js)
    out = json.loads(quickjs.Context().eval(js))
    check('run 처음엔 접힘 (🌤️·🆘 둘만)', out['closed0'] is False and out['aria0'] in ('false', None), str(out.get('aria0')))
    check('run 🌤️ 누르면 펼침 · aria-expanded=true', out['open1'] is True and out['open1_cls'] is True
          and out['open1_aria'] == 'true', '%s / %s' % (out['open1_cls'], out['open1_aria']))
    check('run 펼치면 허브 이름도 7개 국어로', out['open1_title'] == '🌤️ 펼치기', out['open1_title'])
    check('run 다시 누르면 접힘', out['open2'] is False and out['open2_cls'] is False and out['open2_aria'] == 'false')
    check('run 강제 열기·닫기 함수', out['force_cls'] is True and out['close_cls'] is False)
except Exception as exc:
    print('  실행 실패:', str(exc)[:300])

# ======================================================================
print('\n%d개 검사 · 실패 %d개' % (checks[0], len(fails)))
if fails:
    print('실패:', ', '.join(fails))
    sys.exit(1)
print('v210-2 모든 검사 통과 ✅')
