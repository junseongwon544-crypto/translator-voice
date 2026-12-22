# -*- coding: utf-8 -*-
"""v298 검사 — June bee v298 (1.0.121) 🔧 공용 버그 6건 수정

  v297 실기기 테스트 중 나온 6건 (2026-12-21):
   ① 📋 메뉴판 `📋 주문` 장바구니 연결 오류 — `#v212StageOrderBtn` 이 `v205TotalOpen` 만 불러
      🛒 장바구니(`jb_menu_cart_v1`)에 담은 메뉴가 📋 총주문에 연결되지 않던 문제.
      v298: `v298StageOrder()` — 장바구니에 담은 메뉴가 있으면 `v209CartOrder()`(✅ 주문하기와 같은 처리)로
      총주문에 담고 전체화면 총주문을 연다. 비어 있으면 예전처럼 총주문만 연다.
   ② `#stayModal` `[다음 →]` 두 번 눌러야 넘어가던 문제 — v290 `v290PrepNext` 가 항공권(2)·숙소(3)를
      같은 `#stayModal` 안에서 한 단계씩 넘기던 것. v298: `#stayModal` 이 열려 있으면 첫 탭에 바로 입국 QR(step 4).
   ③ 🏨 아고다 상단 날짜 OCR 누락 — `v171ExtractHotel` 에서 체크인·체크아웃이 비면 사진 위쪽 30% 띠를 잘라
      `v298TopBandDates` 2차 읽기 + `v171DateISO` 연도 없는 날짜("3월 2일" · "3/2" · "Mar 2" · "03-02") 인식.
   ④ 화면 위쪽 `여행비서/커뮤니티` 2개 탭 삭제 — `#v276AiTabs`(비서) · `#v276TabTrip/#v276TabComm`(커뮤니티) 삭제.
      가장자리 알약 탭(#v283CommTab · #v291CommTripTab · #v291TrCommTab) · ✕ 닫기 · 왼쪽 비서 탭은 유지.
   ⑤ `⏱` 성능 로그 배지 기본 숨김 — `jb293_perf_on` 기본값 OFF. `v293Perf.setEnabled(true)` / `v293PerfEnable()` 로 다시 켤 수 있는 토글 유지.
   ⑥ `AI 대화` `gemini-2.5-flash` 우선 적용 — `V298_AI_CHAT_MODELS` 를 `aiVoiceHandleUserSpeech` 의
      `callAiProvider(..., { maxTokens, models })` 에 전달.
  + 버전 298 / 1.0.121 · v298 공지 7개 국어 맨 위 · esprima · assets SHA-256

  python3 tests/v298_order_prep_agoda_tabs_perf_chat.py
"""
import hashlib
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
raw_html = open(path, encoding='utf-8').read()
html = raw_html
try:
    import v290_testlib as _v290tl
    html = _v290tl.inline_modules(html)
except Exception:
    pass

ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
GRADLE_TXT = open(os.path.join(ROOT, 'android', 'app', 'build.gradle.kts'), encoding='utf-8').read()
LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uac00-\ud7af]')
MODULES = ['v160-i18n.js', 'jb215-i18n.js', 'notices.js', 'jb215-data.js', 'help.js', 'tips.js',
           'v234-drawer.js', 'v281-hub.js', 'v238-v279.js']
fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-108s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-108s %s' % (name, detail))


def cut(a, b, src=None, start=0):
    src = html if src is None else src
    i = src.find(a, start)
    if i < 0:
        return ''
    j = src.find(b, i + len(a))
    return src[i:j] if j >= 0 else src[i:]


def brace_src(src, at):
    i = src.find(at)
    if i < 0:
        return ''
    j = src.find('{', i)
    if j < 0:
        return ''
    depth = 0
    k = j
    while k < len(src):
        c = src[k]
        if c == '{':
            depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0:
                return src[i:k + 1]
        k += 1
    return src[i:]


def func_src(src, name, kind='function '):
    i = src.find(kind + name + '(')
    return brace_src(src, kind + name + '(') if i >= 0 else ''


def mod(name):
    fp = os.path.join(ROOT, 'modules', name)
    return open(fp, encoding='utf-8').read() if os.path.exists(fp) else ''


def sha(fp):
    return hashlib.sha256(open(fp, 'rb').read()).hexdigest()


# ======================================================================
print('[① 버전 298 / 1.0.121 · v298 공지 7개 국어 · esprima · assets SHA-256]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 321 · versionName 1.0.121',
      vc is not None and int(vc.group(1)) == 321 and vn is not None and vn.group(1) == '1.0.121',
      (vc.group(1) if vc else '') + '/' + (vn.group(1) if vn else ''))
check('1.0.121 정확히 9군데(푸터 2 + appVersion 7) · 1.0.97 잔존 0 · 폴백/상수 298',
      html.count('1.0.121') == 9 and html.count('1.0.97') == 0
      and "ver = '1.0.' + '121'" in html
      and "var V265_VERSION = '1.0.' + '121', V265_VERSION_CODE = 321;" in html
      and "June bee Version 1.0.121" in html, str(html.count('1.0.121')))
cards = re.findall(r'✨ June bee v298 [^<]*</b><span class="ntx">([^<]*)</span>', html)
ko_need = ['주문', '장바구니', '다음', '아고다', '탭', '성능', 'gemini-2.5-flash']
missing = [k for k in ko_need if not cards or k not in cards[0]]
check('v298 공지 7개 국어 · 비한국어 한글 0건 · 한국어에 핵심어 모두',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)] and not missing,
      str(len(cards)) + ' missing=' + str(missing[:4]))
check('v299 카드가 각 언어 noticeBody 맨 위 (그 아래 v298·v297·v296 유지)',
      all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v321 " % lg) in html for lg in LANGS[1:])
      and "noticeBody:{ko:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v321 업데이트" in html
      and html.find('✨ June bee v311 ') < html.find('✨ June bee v298 ') < html.find('✨ June bee v297 ') < html.find('✨ June bee v296 '))
blocks = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js, err_js = True, ''
for b in blocks:
    if not b.strip():
        continue
    try:
        esprima.parseScript(b)
    except Exception as exc:  # noqa: BLE001
        ok_js = False
        err_js = str(exc)[:140]
        break
mods_ok = True
for mf in MODULES:
    try:
        esprima.parseScript(mod(mf))
    except Exception as exc:  # noqa: BLE001
        mods_ok = False
        err_js = mf + ': ' + str(exc)[:100]
check('esprima — index.html 인라인 스크립트 + modules/*.js 9개 문법 통과', ok_js and mods_ok, err_js)
same = (sha(os.path.join(ROOT, 'index.html')) == sha(os.path.join(ASSETS, 'index.html')))
for mf in MODULES:
    same = same and os.path.exists(os.path.join(ASSETS, 'modules', mf)) and sha(os.path.join(ROOT, 'modules', mf)) == sha(os.path.join(ASSETS, 'modules', mf))
check('index.html · modules/*.js 9개 root == android assets SHA-256 일치', same, sha(os.path.join(ROOT, 'index.html'))[:12])

# ======================================================================
print('\n[② ① 📋 메뉴판 📋 주문 — 장바구니에 담은 메뉴를 총주문에 연결]')
# ======================================================================
V209_JS = cut('    /* ==== v209 🍽️ 메뉴주문 전면 개편', '    /* ==== /v209 🍽️ 메뉴주문 장바구니 ==== */', html)
wire = func_src(V209_JS, 'v209MenuWire')
so_src = func_src(V209_JS, 'v298StageOrder')
check('v298StageOrder — 장바구니(v209Cart)에 담은 메뉴가 있으면 v209CartOrder() · 비면 window.v205TotalOpen() · v209MenuWire 📋 주문 버튼이 v298StageOrder() 호출',
      'function v298StageOrder(){' in V209_JS and 'v209Cart && v209Cart.length' in so_src
      and 'if(v209CartOrder()) return true;' in so_src and 'window.v205TotalOpen()' in so_src
      and "q('v212StageOrderBtn')" in wire and 'v298StageOrder()' in wire
      and "q('v212DockTotalBtn')" in wire and 'window.v205TotalOpen()' in wire
      and 'orderNow:v298StageOrder' in html)
check('v209CartOrder 그대로 — ✅ 주문하기 병합(v202MergeItems·v205PersistTotal·v186MenuSnapshot·v205BookSave) 뒤 v205TotalOpen · toast v209CartOrdered',
      'v202RoundItems = v202MergeItems(base, add);' in func_src(V209_JS, 'v209CartOrder')
      and 'v205PersistTotal()' in func_src(V209_JS, 'v209CartOrder')
      and 'v186MenuSnapshot()' in func_src(V209_JS, 'v209CartOrder')
      and 'window.v205TotalOpen()' in func_src(V209_JS, 'v209CartOrder'))
try:
    Q1 = r'''
var __calls = [];
var v209Cart = [{ ko:'팟타이', qty:1 }], v209CartReady = true;
var v209CartOrder;
var window = { v205TotalOpen:function(){ __calls.push('totalOpen'); return true; } };
''' + func_src(V209_JS, 'v298StageOrder') + r'''
var out = {};
v209CartOrder = function(){ __calls.push('cartOrder'); return true; };
out.r1 = v298StageOrder(); out.c1 = __calls.slice();
__calls.length = 0; v209Cart = [];
out.r2 = v298StageOrder(); out.c2 = __calls.slice();
__calls.length = 0; v209Cart = [{ ko:'팟타이', qty:1 }];
v209CartOrder = function(){ __calls.push('cartOrderFail'); return false; };
out.r3 = v298StageOrder(); out.c3 = __calls.slice();
JSON.stringify(out);
'''
    q1 = json.loads(quickjs.Context().eval(Q1))
except Exception as exc:  # noqa: BLE001
    q1 = {}
    print('  quickjs(v298StageOrder) 오류:', str(exc)[:300])
check('quickjs: 장바구니 있음 → v209CartOrder(총주문에 담고 열기) · 비어 있음 → v205TotalOpen · 장바구니 주문 실패(false) → 그래도 총주문 열기',
      q1.get('r1') is True and q1.get('c1') == ['cartOrder']
      and q1.get('r2') is True and q1.get('c2') == ['totalOpen']
      and q1.get('r3') is True and q1.get('c3') == ['cartOrderFail', 'totalOpen'], str(q1))

# ======================================================================
print('\n[③ ② #stayModal [다음 →] 첫 탭에 바로 입국 QR — 숙소 모달 한정]')
# ======================================================================
v238 = mod('v238-v279.js')
pn_src = ''
i_pn = v238.find('window.v290PrepNext = function(step){')
if i_pn >= 0:
    pn_src = brace_src(v238[i_pn:], 'function(step){') if False else v238[i_pn:v238.find('window.v290PrepDone = function(){', i_pn)]
check('모듈 v290PrepNext — #stayModal 열려 있으면 n 2(항공권)·3(숙소) 모두 n=3(→ openEntry 입국 QR) · 기존 숙소 단계 보정 줄 유지',
      'var sm = gid(\'stayModal\');' in pn_src
      and 'if(sm && !sm.hidden && (n === 2 || n === 3)) n = 3;' in pn_src
      and 'if(n === 2 && sm && !sm.hidden && v290PrepStep === 3) n = 3;' in pn_src
      and 'else if(n === 3){ v290PrepStep = 4; openEntry(); }' in pn_src
      and pn_src.find('if(sm && !sm.hidden && (n === 2 || n === 3)) n = 3;') < pn_src.find('if(n === 1){ v290PrepStep = 2; openTicket(); }'))
prep_blk = cut('/* ---- 각 단계 열기 (기존 창 그대로) ---- */', 'try{ window.v290SyncBars = v290SyncBars; }catch(e290sb){}', v238)
prep_blk += "\ntry{ window.v290SyncBars = v290SyncBars; }catch(e290sb){}"
PREP_H = r'''
var __els = {}, __calls = [];
function mkEl(id){ var self={id:id,hidden:true,textContent:'',_attrs:{},click:function(){ __calls.push('click:' + id); if(id==='vaultCloseBtn') __els.vaultModal.hidden=true; if(id==='stayCloseBtn') __els.stayModal.hidden=true; if(id==='entryCloseBtn') __els.entryModal.hidden=true; if(id==='v225ToolBack') __els.v215Tool.hidden=true; },setAttribute:function(k,v){ self._attrs[k]=String(v); },getAttribute:function(k){ return self._attrs[k]==null?null:self._attrs[k]; },scrollIntoView:function(){}}; return self; }
function gid(id){ if(!__els[id]) __els[id]=mkEl(id); return __els[id]; }
function tr(k){ return String(k); }
function toast238(m){ __calls.push('toast:' + m); }
var __pt = {};
function readPreTrip(){ return __pt; }
function writePreTrip(p){ __pt = p; }
function normNat(x){ return x || ''; }
function readMeta(){ return {}; }
var window = {
  v290SavedToast:function(){ __calls.push('savedToast'); },
  v238PreTripRefresh:function(){ __calls.push('refresh'); },
  jb174:{ stayOpen:function(){ __calls.push('stayOpen'); __els.stayModal.hidden=false; return true; } },
  jb169:{ open:function(){ __calls.push('passportOpen'); __els.vaultModal.hidden=false; return true; } },
  jb168:{ entryOpen:function(){ __calls.push('entryOpen'); __els.entryModal.hidden=false; return true; } },
  jb215:{ run:function(k){ __calls.push('visaRun:' + k); __els.v215Tool.hidden=false; return true; }, toolCur:function(){ return __toolCur; } },
  v193:{ ticketFoldSet:function(v){ __calls.push('ticketFold:' + v); } },
  jb176:{ foldSet:function(k,v){ __calls.push('fold:' + k + ':' + v); } }
};
var __toolCur = 'visa';
gid('vaultModal').hidden = true; gid('stayModal').hidden = true; gid('entryModal').hidden = true; gid('v215Tool').hidden = true;
'''
Q2 = r'''
var out = {};
__els.vaultModal.hidden = false;
window.v290PrepNext(1);
out.stayOpen = __els.stayModal.hidden === false;
out.nextAttr = __els.v290NextStay.getAttribute('data-v290-next');
__calls.length = 0;
window.v290PrepNext(2);
out.calls2 = __calls.slice();
out.entryOpen = __els.entryModal.hidden === false;
out.stayClosed = __els.stayModal.hidden === true;
__calls.length = 0;
window.v290PrepNext(4);
out.calls3 = __calls.slice();
out.visaOpen = __els.v215Tool.hidden === false;
window.v290OnToolClosed();
__els.vaultModal.hidden = true; __els.stayModal.hidden = false; __els.entryModal.hidden = true; __els.v215Tool.hidden = true;
__calls.length = 0;
window.v290PrepNext(3);
out.calls4 = __calls.slice();
out.entryOpen2 = __els.entryModal.hidden === false;
window.v290OnToolClosed();
__els.stayModal.hidden = false; __els.entryModal.hidden = true;
__calls.length = 0;
window.v290SwipeNext('stayModal');
out.calls5 = __calls.slice();
out.entryOpen3 = __els.entryModal.hidden === false;
JSON.stringify(out);
'''
try:
    rctx = quickjs.Context()
    rctx.eval(PREP_H)
    esprima.parseScript(prep_blk)
    rctx.eval(prep_blk)
    rctx.eval(Q2)
    while rctx.execute_pending_job():
        pass
    q2 = json.loads(rctx.eval('JSON.stringify(out)'))
except Exception as exc:  # noqa: BLE001
    q2 = {}
    print('  quickjs(v290 prep) 오류:', str(exc)[:400])
check('quickjs: 여권 [다음 →](1) → #stayModal(항공권) · 같은 창 [다음 →](2) 첫 탭 → entryOpen + stayModal 닫힘 · [다음 →](4) → 비자',
      q2.get('stayOpen') is True and q2.get('nextAttr') == '2'
      and 'entryOpen' in q2.get('calls2', []) and q2.get('entryOpen') is True and q2.get('stayClosed') is True
      and 'fold:hotel:true' not in q2.get('calls2', [])
      and 'visaRun:visa' in q2.get('calls3', []) and q2.get('visaOpen') is True,
      str(q2.get('calls2')) + ' / ' + str(q2.get('calls3')))
check('quickjs: 숙소 단계(3)로 열린 #stayModal 도 첫 탭 → entryOpen · 스와이프(v290SwipeNext)도 #stayModal 한 번에 entryOpen',
      q2.get('entryOpen2') is True and 'entryOpen' in q2.get('calls4', [])
      and q2.get('entryOpen3') is True and 'entryOpen' in q2.get('calls5', []),
      str(q2.get('calls4')) + ' / ' + str(q2.get('calls5')))

# ======================================================================
print('\n[④ ③ 🏨 아고다 상단 날짜 OCR — 위쪽 30% 띠 2차 읽기 + 연도 없는 날짜 인식]')
# ======================================================================
ext_src = func_src(html, 'v171ExtractHotel')
band_var = re.search(r'var V298_TOP_BAND_FRAC = [0-9.]+;', html)
check('v171ExtractHotel — Agoda 상단 날짜 막대 지시 · 연도 없는 날짜 그대로 반환 지시 · 날짜 비면 v298TopBandDates(첫 사진) 호출',
      'TOP date bar' in ext_src and 'Check the top bar carefully too' in ext_src
      and 'when only month and day are visible, return them as printed' in ext_src
      and "typeof v298TopBandDates === 'function' && (!info.checkin || !info.checkout)" in ext_src
      and 'v291isMulti ? String((dataUrl && dataUrl[0]) || \'\') : String(dataUrl || \'\')' in ext_src
      and 'if(!info.checkin && d2.checkin) info.checkin = d2.checkin;' in ext_src
      and 'if(!info.checkout && d2.checkout) info.checkout = d2.checkout;' in ext_src)
check('v298TopBandCrop/v298TopBandDates — V298_TOP_BAND_FRAC(0.3) · 위쪽 띠만 캔버스로 잘라 callAiProvider(maxTokens 120 · timeoutMs 25000) · JSON {checkin,checkout} → v171DateISO',
      band_var is not None and float(band_var.group(0).split('=')[1].rstrip(';')) == 0.3
      and 'function v298TopBandCrop(' in html and 'function v298TopBandDates(' in html
      and 'cx.drawImage(im, 0, 0, w, ch, 0, 0, w, ch);' in func_src(html, 'v298TopBandCrop')
      and 'maxTokens: 120' in func_src(html, 'v298TopBandDates')
      and 'V291_OCR_TIMEOUT_MS' in func_src(html, 'v298TopBandDates')
      and 'v171DateISO(o.checkin' in func_src(html, 'v298TopBandDates')
      and 'TOP strip' in func_src(html, 'v298TopBandDates'))
iso_src = func_src(html, 'v171DateISO')
check('v171DateISO — 연도 없는 날짜: 3월 2일 · Mar 2 · 2 Mar · 03-02 · 3/2 인식 (refYear / 오늘 이후 가장 가까운 해)',
      "s.match(/(\\d{1,2})\\s*월\\s*(\\d{1,2})\\s*일/)" in iso_src
      and 'var mon = {' in iso_src and 'var eng1 =' in iso_src and 'var eng2 =' in iso_src
      and 'var m4 =' in iso_src and 'refYear' in iso_src)
Q3_DEF = r'''
var __els = {}, __ai = [], __aiQueue = [], __canvasLog = [], __imgSrcs = [], out = {};
function Image(){
  var self = this; this.naturalWidth = 0; this.naturalHeight = 0;
  Object.defineProperty(this, 'src', { set:function(v){ self._src = v; __imgSrcs.push(v);
    self.naturalWidth = 1000; self.naturalHeight = 2000; if(self.onload) self.onload(); } });
}
var document = { createElement:function(tag){
  if(tag !== 'canvas') return {};
  return { width:0, height:0,
    getContext:function(){ return { drawImage:function(im, sx,sy,sw,sh, dx,dy,dw,dh){ __canvasLog.push([sx,sy,sw,sh,dx,dy,dw,dh]); } }; },
    toDataURL:function(){ return 'data:image/jpeg;base64,TOPBAND'; } };
}};
function callAiProvider(prompt, img, opts){
  __ai.push({ prompt:String(prompt||''), img: String(img||''), opts: opts || {} });
  var raw = __aiQueue.shift();
  if(raw === undefined) raw = '{}';
  return { then:function(ok, fail){ ok(raw); return { then:function(){} }; } };
}
var V291_OCR_TIMEOUT_MS = 25000;
''' + (band_var.group(0) if band_var else 'var V298_TOP_BAND_FRAC = 0.3;') + '\n' \
    + func_src(html, 'v171ParseJson') + '\n' + func_src(html, 'v171DateISO') + '\n' \
    + func_src(html, 'v298TopBandCrop') + '\n' + func_src(html, 'v298TopBandDates') + '\n' \
    + func_src(html, 'v171ExtractHotel') + '\n'
Q3_ISO = r'''
out = {};
out.d1 = v171DateISO('2027-03-02');
out.d2 = v171DateISO('2027.3.2');
out.d3 = v171DateISO('2027년 3월 2일');
out.d4 = v171DateISO('03/02/2027');
out.d5 = v171DateISO('3월 2일', 2027);
out.d6 = v171DateISO('Mar 2', 2027);
out.d7 = v171DateISO('2 Mar', 2027);
out.d8 = v171DateISO('03-02', 2027);
out.d9 = v171DateISO('3/3', 2027);
out.d10 = v171DateISO('hello');
'ISO';
'''
Q3_A = r'''
__ai.length = 0; __aiQueue = []; __canvasLog.length = 0; __imgSrcs.length = 0; out = {};
/* 메인 AI 가 날짜를 비웠다 → 위쪽 30% 띠 2차 읽기로 채운다 */
__aiQueue = [ JSON.stringify({ name:'Grande Hotel', addr:'300 Sukhumvit Rd, Bangkok', phone:'+66 2 123 4567', checkin:'', checkout:'', price:'THB 2,450' }),
              JSON.stringify({ checkin:'3월 2일', checkout:'3월 3일' }) ];
v171ExtractHotel('data:image/jpeg;base64,FULL', function(info, st){
  out.got = { info:info, st:st };
  out.aiCount1 = __ai.length;
  out.crop1 = __canvasLog.slice();
  out.datePrompt = __ai[1] ? __ai[1].prompt : '';
  out.dateImg = __ai[1] ? __ai[1].img : '';
  out.dateOpts = __ai[1] ? __ai[1].opts : null;
  out.imgSrc1 = __imgSrcs.slice();
});
'A';
'''
Q3_B = r'''
__ai.length = 0; __aiQueue = []; __canvasLog.length = 0; __imgSrcs.length = 0; out = {};
/* 메인 AI 가 날짜를 다 줬으면 2차 읽기 없음 */
__aiQueue = [ JSON.stringify({ name:'H2', addr:'A', checkin:'2027-03-01', checkout:'2027-03-05' }) ];
v171ExtractHotel('data:image/jpeg;base64,FULL', function(info, st){
  out.got2 = { info:info, st:st }; out.aiCount2 = __ai.length; out.crop2 = __canvasLog.slice();
});
'B';
'''
Q3_C = r'''
__ai.length = 0; __aiQueue = []; __canvasLog.length = 0; __imgSrcs.length = 0; out = {};
/* 여러 장이면 첫 장의 위쪽 띠를 읽는다 */
__aiQueue = [ JSON.stringify({ name:'H3', addr:'B', checkin:'', checkout:'' }),
              JSON.stringify({ checkin:'2027-03-02', checkout:'2027-03-03' }) ];
v171ExtractHotel(['data:image/jpeg;base64,FIRST', 'data:image/jpeg;base64,SECOND'], function(info, st){
  out.got3 = { info:info, st:st }; out.aiCount3 = __ai.length; out.imgSrc3 = __imgSrcs.slice(); out.crop3 = __canvasLog.slice();
});
'C';
'''
q3 = {}
try:
    dctx = quickjs.Context()
    esprima.parseScript(Q3_DEF + Q3_ISO + Q3_A + Q3_B + Q3_C)
    dctx.eval(Q3_DEF)
    for _part in [Q3_ISO, Q3_A, Q3_B, Q3_C]:
        dctx.eval(_part)
        for _i in range(50):
            if not dctx.execute_pending_job():
                break
        q3.update(json.loads(dctx.eval('JSON.stringify(out)')))
except Exception as exc:  # noqa: BLE001
    q3 = {}
    print('  quickjs(아고다 날짜) 오류:', str(exc)[:400])
check('quickjs: v171DateISO — ISO·점·년월일·MM/DD/YYYY + 연도 없는 3월 2일·Mar 2·2 Mar·03-02·3/3(refYear 2027) · 무관한 글자 빈 값',
      q3.get('d1') == '2027-03-02' and q3.get('d2') == '2027-03-02' and q3.get('d3') == '2027-03-02'
      and q3.get('d4') == '2027-03-02' and q3.get('d5') == '2027-03-02' and q3.get('d6') == '2027-03-02'
      and q3.get('d7') == '2027-03-02' and q3.get('d8') == '2027-03-02' and q3.get('d9') == '2027-03-03'
      and q3.get('d10') == '', str({k: q3.get(k) for k in ['d1','d5','d6','d7','d8','d10']}))
g1 = (q3.get('got') or {}).get('info') or {}
check('quickjs: 메인 읽기에서 날짜가 비면 위쪽 30% 띠(1000×2000 → 1000×600)만 잘라 2차 AI 호출 · 결과로 체크인/체크아웃 채움(월·일 03-02/03-03)',
      q3.get('aiCount1') == 2 and q3.get('crop1') == [[0, 0, 1000, 600, 0, 0, 1000, 600]]
      and q3.get('dateImg') == 'data:image/jpeg;base64,TOPBAND'
      and q3.get('imgSrc1') == ['data:image/jpeg;base64,FULL']
      and (q3.get('dateOpts') or {}).get('maxTokens') == 120 and (q3.get('dateOpts') or {}).get('timeoutMs') == 25000
      and 'TOP strip' in q3.get('datePrompt', '')
      and str(g1.get('checkin', '')).endswith('-03-02') and str(g1.get('checkout', '')).endswith('-03-03')
      and g1.get('name') == 'Grande Hotel' and (q3.get('got') or {}).get('st') == 'ok',
      str({k: g1.get(k) for k in ['checkin','checkout']}) + ' ai=' + str(q3.get('aiCount1')))
g2 = (q3.get('got2') or {}).get('info') or {}
g3 = (q3.get('got3') or {}).get('info') or {}
check('quickjs: 날짜가 이미 있으면 2차 읽기 없음(AI 1회 · 캔버스 0) · 여러 장이면 첫 장의 위쪽 띠만 읽음',
      q3.get('aiCount2') == 1 and q3.get('crop2') == [] and g2.get('checkin') == '2027-03-01' and g2.get('checkout') == '2027-03-05'
      and q3.get('aiCount3') == 2 and q3.get('imgSrc3') == ['data:image/jpeg;base64,FIRST']
      and str(g3.get('checkin', '')).endswith('-03-02') and str(g3.get('checkout', '')).endswith('-03-03'),
      str([q3.get('aiCount2'), q3.get('aiCount3'), q3.get('imgSrc3')]))

# ======================================================================
print('\n[⑤ ④ 화면 위쪽 여행비서/커뮤니티 2개 탭 삭제 — 다른 탭·내비게이션 유지]')
# ======================================================================
check('삭제 — #v276AiTabs · #v276AiTabTrip · #v276AiTabComm(여행 비서) · #v276TabTrip · #v276TabComm(커뮤니티) · <div class="v276tabs"> 마크업 없음',
      all(x not in raw_html for x in ['id="v276AiTabs"', 'id="v276AiTabTrip"', 'id="v276AiTabComm"',
                                      'id="v276TabTrip"', 'id="v276TabComm"', '<div class="v276tabs"']))
check('유지 — 가장자리 알약 탭(#v283CommTab · #v291CommTripTab · #v291TrCommTab) · ✕ 닫기(#v276CommClose) · #aiContext · #aiModal 헤더(⚙️·🎨·💎) · 커뮤니티 왼쪽 비서 탭',
      all(x in raw_html for x in ['id="v283CommTab"', 'id="v291CommTripTab"', 'id="v291TrCommTab"', 'id="v276CommClose"',
                                  'id="aiContext"', 'id="aiSettingsBtn"', 'id="v265BgBtn"', 'class="v283commtab left triptab" id="v291CommTripTab"'])
      and '#v276CommModal #v291CommTrTab{display:none !important; pointer-events:none !important}' in raw_html)
check('JS 유지 — v276PaintTabs(null-safe) · 라벨 키 v276TabTrip/v276TabComm 7개 국어 · 와이어 on(id) null-safe 그대로',
      "v276SetOn(v276El('v276AiTabTrip'), !commOn)" in raw_html
      and 'v276TabTrip:{ko:' in raw_html and 'v276TabComm:{ko:' in raw_html
      and "on('v276AiTabComm', 'click'" in raw_html and "on('v276TabTrip', 'click'" in raw_html)

# ======================================================================
print('\n[⑥ ⑤ ⏱ 성능 로그 배지 기본 숨김 — 다시 켜는 토글 유지]')
# ======================================================================
v293src = cut('  /* ==== v293 🚀 번역기 → 비서 전환 구간별 ms 진단 로그', '  /* ==== /v293 ==== */', raw_html)
check('v293Perf isOn() — localStorage jb293_perf_on 없으면 false · 접근 불가(catch)도 false · setEnabled/v293PerfEnable 토글 유지',
      "var KEY = 'jb293_perf_on'" in v293src
      and 'if(raw === null) return false; return !(raw === \'0\' || raw === \'false\' || raw === \'off\');' in v293src
      and 'catch(e){ return false; }' in v293src
      and 'window.v293PerfEnable = function(){ return setEnabled(true); };' in v293src
      and '#v293PerfBadge.on{display:inline-flex}' in raw_html)
v293blk = cut('  (function v293PerfInit(){', '  /* ==== /v293 ==== */', raw_html)
v293blk = v293blk.replace('  /* ==== /v293 ==== */', '')
PERF_H = r'''
var __ls = {};
var localStorage = { getItem:function(k){ return __ls[k]===undefined?null:__ls[k]; }, setItem:function(k,v){ __ls[k]=String(v); } };
var performance = { now:function(){ return __now; } };
var __now = 1000;
function mkEl(id){ var self={id:id,textContent:'',title:'',className:'',_cls:{},classList:{add:function(c){self._cls[c]=1;},remove:function(c){delete self._cls[c];},contains:function(c){return !!self._cls[c];},toggle:function(c,on){if(on===undefined){on=!self._cls[c];} if(on)self._cls[c]=1; else delete self._cls[c]; return !!self._cls[c];}},addEventListener:function(ev,fn){(self._h||(self._h={}))[ev]=fn;}}; return self; }
var __els = {};
var __get = function(id){ if(!__els[id]) __els[id]=mkEl(id); return __els[id]; };
var document = { getElementById:function(id){ return __get(id); }, documentElement:{ style:{ setProperty:function(){} } }, body:{ appendChild:function(){} } };
var window = this;
window.addEventListener = function(){};
var __toasts = [];
function toast(m){ __toasts.push(String(m)); }
var __copied = [];
var AND = { copyText:function(t){ __copied.push(String(t)); return true; } };
var setTimeout = function(fn, ms){ return 0; };
__get('aiModal').hidden = true;
'''
try:
    pctx = quickjs.Context()
    pctx.eval(PERF_H)
    esprima.parseScript(v293blk)
    pctx.eval(v293blk)
    pctx.eval(r'''
var out = {};
__get('aiModal').hidden = false;
out.defaultOn = v293Perf.enabled();
out.flagDefault = __ls['jb293_perf_on'] === undefined;
v293Perf.start('swipe'); __now = 1004; v293Perf.mark('enter'); __now = 1200; v293Perf.mark('late');
out.recDefault = v293Perf.records().length;
out.badgeDefault = __get('v293PerfBadge').classList.contains('on');
v293Perf.setEnabled(true);
out.flagOn = __ls['jb293_perf_on'];
out.onNow = v293Perf.enabled();
__now = 1000; v293Perf.start('swipe'); __now = 1004; v293Perf.mark('enter');
__now = 1004 + 120; v293Perf.mark('stop'); __now = 1004 + 120 + 230; v293Perf.mark('dom');
__now = 1004 + 120 + 230 + 410; v293Perf.mark('paint'); __now = 1004 + 120 + 230 + 410 + 52; v293Perf.mark('late');
out.recOn = v293Perf.records()[0];
out.badgeOn = __get('v293PerfBadge').classList.contains('on');
out.mainTxt = __get('v293PerfMain').textContent;
v293Perf.setEnabled(false);
out.flagOff = __ls['jb293_perf_on']; out.offBadge = __get('v293PerfBadge').classList.contains('on'); out.offNow = v293Perf.enabled();
out.enableAgain = window.v293PerfEnable(); out.onAgain = v293Perf.enabled();
JSON.stringify(out);
''')
    q6 = json.loads(pctx.eval('JSON.stringify(out)'))
except Exception as exc:  # noqa: BLE001
    q6 = {}
    print('  quickjs(v293Perf) 오류:', str(exc)[:300])
check('quickjs: 기본 OFF — 아무 값 없이 enabled() false · start/mark 해도 기록 0 · 배지 .on 없음',
      q6.get('defaultOn') is False and q6.get('flagDefault') is True
      and q6.get('recDefault') == 0 and q6.get('badgeDefault') is False, str({k: q6.get(k) for k in ['defaultOn','recDefault','badgeDefault']}))
check('quickjs: 켜기(setEnabled(true) → jb293_perf_on=1) → 기록·배지 ON(total 816) · 끄기(0) → 배지 OFF · v293PerfEnable() 다시 켜기',
      q6.get('flagOn') == '1' and q6.get('onNow') is True
      and (q6.get('recOn') or {}).get('total') == 816 and q6.get('badgeOn') is True and q6.get('mainTxt') == '⏱ 816ms'
      and q6.get('flagOff') == '0' and q6.get('offBadge') is False and q6.get('offNow') is False
      and q6.get('enableAgain') is True and q6.get('onAgain') is True, str(q6.get('recOn')))

# ======================================================================
print('\n[⑦ ⑥ 🎙️ AI 대화 — gemini-2.5-flash 우선 적용]')
# ======================================================================
v130 = cut('  /* ==== v130 ai-voice-chat', '  /* ==== /v130 ai-voice-chat ==== */', html)
check('V298_AI_CHAT_MODELS = gemini-2.5-flash 우선 (+ 기존 폴백 3개) · aiVoiceHandleUserSpeech 가 callAiProvider(prompt, "", { maxTokens: AI_VOICE_MAX_TOKENS, models: V298_AI_CHAT_MODELS })',
      "var V298_AI_CHAT_MODELS = ['gemini-2.5-flash', 'gemini-3.5-flash-lite', 'gemini-2.5-flash-lite', 'gemini-3.8-flash'];" in v130
      and "callAiProvider(prompt, '', { maxTokens: AI_VOICE_MAX_TOKENS, models: V298_AI_CHAT_MODELS })" in func_src(v130, 'aiVoiceHandleUserSpeech'))
check('callAiProvider — opts.models 를 기본 목록 앞에(중복 없이) 우선 배치 · 프록시 경로는 provider 만 그대로',
      "var models = hasImg ? GEMINI_VISION_MODELS : GEMINI_MODELS;" in html
      and 'if(opts && opts.models && opts.models.length){' in html
      and 'if(models.indexOf(opts.models[v286mi]) < 0) models.push(opts.models[v286mi]);' in html)
Q7 = r'''
var __calls = [];
var aiVoiceActive = true, aiVoicePaused = false, aiVoiceBusy = false, aiVoiceHistory = [], aiVoiceLastAiText = '', aiVoiceLastAiMs = 0, aiVoiceState = 'idle';
var AI_VOICE_MAX_TOKENS = 300;
var __req = { then:function(ok, fail){ return this; } };
function callAiProvider(prompt, img, opts){ __calls.push({ prompt:String(prompt||''), img:img, opts:opts || {} }); return __req; }
function aiVoiceAddTurn(role, text){ aiVoiceHistory.push({ role:role, text:text }); }
function aiVoicePaintLog(){} function aiVoicePaintHeard(){} function aiVoiceSetState(s){ aiVoiceState = s; }
function aiVoiceLang(){ return 'ko'; } function langDisplayName(){ return 'Korean'; }
function aiVoicePrompt(said, hist, name){ return 'P|' + said; }
function aiVoiceScheduleListen(){} function aiVoiceFail(e){ return false; }
function aiExtractMapTag(t){ return { text:String(t||'') }; } function plainForDisplay(t){ return String(t||''); }
function speakText(){}
''' + (re.search(r"var V298_AI_CHAT_MODELS = [^\n]+", v130).group(0) if re.search(r"var V298_AI_CHAT_MODELS = [^\n]+", v130) else '') + '\n' \
    + func_src(v130, 'aiVoiceHandleUserSpeech') + r'''
var r = aiVoiceHandleUserSpeech('근처 맛집 알려줘');
JSON.stringify({ r:r, call:__calls[0] || null, first:V298_AI_CHAT_MODELS[0], len:V298_AI_CHAT_MODELS.length, hist:aiVoiceHistory.length });
'''
try:
    q7 = json.loads(quickjs.Context().eval(Q7))
except Exception as exc:  # noqa: BLE001
    q7 = {}
    print('  quickjs(AI 대화 모델) 오류:', str(exc)[:300])
opts7 = (q7.get('call') or {}).get('opts') or {}
check('quickjs: aiVoiceHandleUserSpeech → callAiProvider opts.models[0] = gemini-2.5-flash · maxTokens = AI_VOICE_MAX_TOKENS · 폴백 목록 유지',
      q7.get('r') is True and q7.get('first') == 'gemini-2.5-flash' and q7.get('len') == 4
      and (opts7.get('models') or [None])[0] == 'gemini-2.5-flash' and opts7.get('maxTokens') == 300
      and 'gemini-2.5-flash-lite' in (opts7.get('models') or []),
      str({'first': q7.get('first'), 'opts': opts7}))

print('\n==========================================================================')
if fails:
    print('v298 FAIL %d / %d' % (len(fails), checks[0]))
    for f in fails:
        print('  -', f)
    sys.exit(1)
print('ALL PASS — %d checks' % checks[0])
