# -*- coding: utf-8 -*-
"""v197 검사 — ① 영수증만 지출 합산 ② 직관적인 주문↔영수증 대조 ③ 추가 주문·수량 수정
              ④ 영수증 촬영 진행 표시 ⑤ 자동모드 미디어 음량 무변경

준 요청(2026-12-18)
  ① "메뉴 내역 저장이랑 영수증이 둘 다 지출로 들어가서 두 번 더해져" → 지출 합산은 영수증만
  ② "주문 메뉴와 영수증이 맞는지 한눈에 보이게" → 맨 위 요약 배너 + 줄마다 ✅/🔢/➕/➖ 배지
  ③ "추가 주문하거나 수량을 고칠 때 체크한 게 그대로 남아 있게" → 판독기·주문서에서 메뉴 번역판 다시 열기
  ④ "영수증 찍는 동안 뭘 하고 있는지 보이게" → 1️⃣ 영수증 사진 읽는 중 → 2️⃣ 주문 메뉴와 대조 중
  ⑤ (영상 1000031974) "자동모드에서 삼성 미디어 음량이 0 으로 내려갔다 올라와" → quietRecognizerBeep no-op

  python3 tests/v197_receipt_order_compare.py [index.html 경로]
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
KT = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon',
                  'translatorvoice', 'MainActivity.kt')
KT_TXT = open(KT, encoding='utf-8').read() if os.path.exists(KT) else ''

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


S0 = html.find('/* ==== v186 🍽️ 주문 메뉴 · 영수증 대조 + 자동 지출')
S1 = html.find('/* ==== /v186 🍽️ 주문 메뉴 · 영수증 대조 + 자동 지출 ==== */')
BLK = html[S0:S1] if 0 <= S0 < S1 else ''
MODAL = block('<div id="ripoffModal" hidden>', '<!-- ==== /v157 💸 바가지 판독기 ==== -->')

print('v197 검사 —', path)

# ======================================================================
# ① 영수증만 지출 합산 — 메뉴 💾 저장은 주문만 남긴다
# ======================================================================
print('\n[① 영수증만 지출 합산]')
# v202: 💾 저장 단추는 없어졌다 — ✅ 주문하기 / ➕ 추가주문이 주문을 남긴다 (지출에는 넣지 않는다)
ORDER = func_src(html, 'menuFullOrder')
COMMIT = func_src(html, 'v202OrderCommit')
SNAP = func_src(html, 'v186MenuSnapshot')
check('✅ 주문하기가 주문을 남긴다', ORDER != '' and 'v202OrderCommit()' in ORDER)
check('주문 저장이 한 곳(v202OrderCommit)으로 모였다', COMMIT != '' and 'v186MenuSnapshot()' in COMMIT)
check('지출 장부에 넣지 않는다 (L.add 없음)',
      'L.add(' not in COMMIT and 'jbTripLedger' not in COMMIT and 'L.add(' not in SNAP)
check('사진첩 지출 카드 저장도 없다', 'v158GallerySave' not in COMMIT)
check('💾 저장 바는 완전히 없어졌다', 'menuFullSaveWrap' not in html and 'menuFullSaveBtn' not in html
      and 'menuFullSaveHint' not in html)
check('영수증 자동 저장은 그대로 단일 창구', 'v186AutoReceipt' in BLK
      and "from:'receipt'" in BLK)

# quickjs — v186MenuSnapshot 실행: ledger.add 0번, jbOrderMenu.save 1번
ctx = quickjs.Context()
ctx.eval("""
var window = { jbTripLedger: { add:function(){ ledgerAdds++; return true; }, load:function(){ return []; } } };
var ledgerAdds = 0;
var savedOut = null, cleared = 0;
window.jbOrderMenu = { save:function(o){ savedOut = o; return o; }, clear:function(){ cleared++; }, load:function(){ return savedOut; } };
var menuItems = [ { ko:'팟타이', native:'ผัดไทย', price:'90', qty:2, sel:true } ];
var menuOptKeys = [], mcTax = 0, mcTip = 0, uiLang = 'ko';
var v202RoundItems = [], v202RoundOn = false, v202LastAddTx = '';
function mfuPicked(){ return menuItems.filter(function(x){ return x.sel; }); }
function mfuLocalCur(){ return 'THB'; }
function fxHomeCur(){ return 'KRW'; }
var JB136 = { fxParsePrice:function(p, cur){ return { cur:cur, amount:Number(String(p).replace(/[^0-9.]/g, '')) }; },
              fxAmtLabel:function(n, c){ return (c === 'THB' ? '฿' : (c ? c + ' ' : '')) + n; } };
""" + func_src(html, 'v202ItemOf') + func_src(html, 'v202NameKey') + func_src(html, 'v202MergeItems')
      + func_src(html, 'v202ItemsSub') + func_src(html, 'v202ItemCal') + SNAP + """
var r1 = v186MenuSnapshot();
var out = { saved: savedOut, ledgerAdds:ledgerAdds, cleared:cleared };
// 체크를 다 풀어도 지난 주문은 지우지 않는다 (v202)
var before = savedOut;
for(var i = 0; i < menuItems.length; i++){ menuItems[i].sel = false; }
var r2 = v186MenuSnapshot();
out.r2 = r2;
out.clearedAfter = cleared;
out.kept = (before !== null);
JSON.stringify(out);
""")
sv = json.loads(ctx.eval("JSON.stringify(out)"))
check('run: 주문을 남긴다 (jbOrderMenu.save 1번 · 지출 0번)',
      sv['saved'] is not None and sv['saved']['items'][0]['qty'] == 2 and sv['ledgerAdds'] == 0,
      json.dumps(sv.get('saved'), ensure_ascii=False)[:160])
check('run: 다 풀어 체크 0개면 주문 내역을 건드리지 않는다',
      sv['r2'] is False and sv['clearedAfter'] == 0 and sv['kept'] is True, json.dumps(sv, ensure_ascii=False)[:200])

# ======================================================================
# ② 직관적인 주문↔영수증 대조 — 요약 배너 + 배지 + 수량 대조
# ======================================================================
print('\n[② 주문↔영수증 대조 UI]')
check('맨 위 요약 배너 #v186Summary (결과 맨 앞)', 'id="v186Summary"' in MODAL
      and MODAL.find('id="v186Summary"') < MODAL.find('id="v186Verdict"'))
check('CSS: 요약 배너 · 좋음/주의/위험', '#v186Summary{' in html
      and '#v186Summary.v197sumBad' in html and '#v186Summary.v197sumRip' in html)
for key, phrase in [('sumOk', '✅ 주문한 메뉴와 영수증이 정확히 일치해요!'),
                    ('sumBad', '⚠️ 수량 다름 {q}개 · 주문에 없던 품목 {e}개 · 빠진 품목 {m}개'),
                    ('rowOk', '✅ 일치'), ('rowQty', '🔢 수량 다름'),
                    ('rowExtra', '➕ 주문에 없던 품목'), ('rowMissing', '➖ 빠진 품목'),
                    ('rQty', '주문 {a}개 → 영수증 {b}개'), ('rMissing', '주문 {n}개 → 영수증 0개')]:
    check('문구 ' + key, ("%s:{ ko:'%s'" % (key, phrase)) in BLK, phrase)
check('추가 주문 버튼 id', 'id="v186MenuEditBtn"' in MODAL and '✏️ 추가 주문 / 수량 수정' in MODAL)

# 7개 국어 — 새로 넣은 문구 포함 전부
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
check('v186 문구 %d개 × 7개 국어' % len(keys), not missing, str(missing[:6]))

# quickjs — v186CrossCheck + v186PaintResult (DOM 흉내)
ctx2 = quickjs.Context()
res = json.loads(ctx2.eval("""
var store = {};
var localStorage = { getItem:function(k){ return (k in store) ? store[k] : null; },
                     setItem:function(k,v){ store[k] = String(v); }, removeItem:function(k){ delete store[k]; } };
var els = {};
function mkEl(tag){ var o = { tag:tag || '', textContent:'', className:'', value:'', hidden:false, children:[],
  appendChild:function(c){ this.children.push(c); return c; }, setAttribute:function(k,v){ this[k]=v; } };
  var h = ''; Object.defineProperty(o, 'innerHTML', { get:function(){ return h; }, set:function(v){ h = String(v); o.children = []; } });
  return o; }
var document = { getElementById:function(id){ if(!els[id]) els[id] = mkEl('div'); return els[id]; },
                 createElement:function(t){ return mkEl(t); },
                 createTextNode:function(t){ return { text:String(t) }; }, addEventListener:function(){} };
var window = {};
function toast(){}
function callAiProvider(){ return { then:function(){ return this; }, catch:function(){ return this; } }; }
var setTimeout = function(){ return 0; };
function v163UiLang(){ return 'ko'; }
function langDisplayName(c, l){ return 'Korean'; }
function effectiveForeign(){ return 'th'; }
function aiHasKey(){ return true; }
function v164Online(){ return true; }
function langInfo(c){ return { speak:'ko-KR' }; }
function speakText(){} function stopSpeak(){} function openBigShow(){} function aiErrorText(){ return ''; }
function aiExtractMapTag(t){ return { text:String(t) }; } function plainForDisplay(t){ return String(t); }
function v164OfflineText(){ return 'offline'; }
var JB136 = { fxAmtLabel:function(n,c){ return (c === 'THB' ? '฿' : (c ? c + ' ' : '')) + n; } };
""" + BLK + """
(function(){
  var out = {};
  var o = v186MenuSave({ items:[ { ko:'팟타이', native:'ผัดไทย', qty:2, price:90 },
                                 { ko:'망고밥', native:'ข้าวเหนียวมะม่วง', qty:1, price:120 } ], cur:'THB' });
  // 정확히 일치
  var rOk = v186CrossCheck(o, v186NormRcpt({ cur:'THB', total:300, items:[
      { ko:'팟타이', native:'ผัดไทย', price:180 }, { ko:'망고밥', native:'ข้าวเหนียวมะม่วง', price:120 } ] }), {});
  out.ok = { exact:rOk.exact, level:rOk.level, rows:rOk.rows.map(function(r){ return [r.kind, r.qty, r.recQty]; }) };
  v186PaintResult(rOk);
  out.okSum = [els.v186Summary.textContent, els.v186Summary.className];
  out.okBadges = (els.v186ResultRows.children || []).map(function(li){ return [li.children[0].textContent, li.children[1].children[0].textContent]; });
  // 섞임: 수량 다름 1 · 주문에 없던 품목 1 · 빠진 품목 1 · 가격 다름 1
  var o2 = v186MenuSave({ items:[ { ko:'팟타이', native:'ผัดไทย', qty:2, price:90 },
                                   { ko:'망고밥', native:'ข้าวเหนียวมะม่วง', qty:1, price:120 },
                                   { ko:'쏨땀', native:'ส้มตำ', qty:1, price:80 } ], cur:'THB' });
  var rMix = v186CrossCheck(o2, v186NormRcpt({ cur:'THB', total:500, items:[
      { ko:'팟타이', native:'ผัดไทย', price:90 },
      { ko:'망고밥', native:'ข้าวเหนียวมะม่วง', price:250 },
      { ko:'콜라', native:'Coke', price:60 } ] }), {});
  out.mix = { exact:rMix.exact, level:rMix.level, q:rMix.qtyN, e:rMix.extraN, m:rMix.missN, p:rMix.priceN,
              kinds:rMix.rows.map(function(r){ return r.kind; }) };
  v186PaintResult(rMix);
  out.mixSum = [els.v186Summary.textContent, els.v186Summary.className];
  out.mixBadges = (els.v186ResultRows.children || []).map(function(li){ return [li.children[0].textContent, li.children[1].children[0].textContent]; });
  // 수량 다름 (2개 주문 · 1개 영수증)
  var rQty = v186CrossCheck(o, v186NormRcpt({ cur:'THB', total:210, items:[
      { ko:'팟타이', native:'ผัดไทย', price:90 }, { ko:'망고밥', native:'ข้าวเหนียวมะม่วง', price:120 } ] }), {});
  out.qty = { exact:rQty.exact, level:rQty.level, q:rQty.qtyN,
              row:(function(){ for(var i=0;i<rQty.rows.length;i++){ if(rQty.rows[i].kind==='qty') return [rQty.rows[i].qty, rQty.rows[i].recQty]; } return null; })() };
  // 수량이 이름에 적힘 ("Pad Thai x2") · 같은 요리 두 줄 합치기
  var rX2 = v186CrossCheck(o, v186NormRcpt({ cur:'THB', total:300, items:[
      { ko:'팟타이', native:'ผัดไทย x2', price:180 }, { ko:'망고밥', native:'ข้าวเหนียวมะม่วง', price:120 } ] }), {});
  out.x2 = rX2.exact;
  var rTwo = v186CrossCheck(o, v186NormRcpt({ cur:'THB', total:300, items:[
      { ko:'팟타이', native:'ผัดไทย', price:90 }, { ko:'팟타이', native:'ผัดไทย', price:90 },
      { ko:'망고밥', native:'ข้าวเหนียวมะม่วง', price:120 } ] }), {});
  out.two = { exact:rTwo.exact, q:rTwo.qtyN, rows:rTwo.rows.length };
  // 세금·봉사료만 붙은 계산서 → 정확히 일치(🟢)
  var o3 = v186MenuSave({ items:[ { ko:'팟타이', native:'ผัดไทย', qty:1, price:180 },
                                   { ko:'망고밥', native:'ข้าวเหนียวมะม่วง', qty:1, price:120 } ], cur:'THB' });
  var rTax = v186CrossCheck(o3, v186NormRcpt({ cur:'THB', total:351, items:[
      { ko:'팟타이', native:'팟타이', price:180 }, { ko:'망고밥', native:'망고밥', price:120 },
      { ko:'서비스차지', native:'Service 10%', price:30 }, { ko:'부가세', native:'VAT 7%', price:21 } ] }), {});
  out.tax = { level:rTax.level, exact:rTax.exact, rest:rTax.rest };
  // 가격 다름
  var rPrice = v186CrossCheck(o3, v186NormRcpt({ cur:'THB', total:400, items:[
      { ko:'팟타이', native:'ผัดไทย', price:250 }, { ko:'망고밥', native:'ข้าวเหนียวมะม่วง', price:120 } ] }), {});
  out.price = { level:rPrice.level, p:rPrice.priceN, unit:rPrice.rows[0].unit, unitPaid:rPrice.rows[0].unitPaid };
  // 수량이 적힌 영수증 이름 읽기
  out.rq = [ v186RecQtyInName('Pad Thai x2'), v186RecQtyInName('2 x Pad Thai'), v186RecQtyInName('맥주 2개'),
             v186RecQtyInName('Pad Thai'), v186RecQtyInName('Chang Beer 330ml') ];
  return JSON.stringify(out);
})();
"""))

check('run: 정확히 일치 → exact · 🟢', res['ok']['exact'] is True and res['ok']['level'] == 'ok',
      json.dumps(res['ok'], ensure_ascii=False))
check('run: 정확히 일치 — 주문 2개 = 영수증 2개', res['ok']['rows'][0] == ['ok', 2, 2], str(res['ok']['rows']))
check('run: 요약 배너 — 정확히 일치 문구', res['okSum'][0] == '✅ 주문한 메뉴와 영수증이 정확히 일치해요!', res['okSum'][0])
check('run: 줄 배지 ✅ 일치 + "주문 2개 = 영수증 2개"',
      res['okBadges'][0][0] == '✅ 일치' and res['okBadges'][0][1] == '주문 2개 = 영수증 2개', str(res['okBadges'][0]))
check('run: 섞임 — 수량·추가·빠짐·가격 모두 잡는다',
      res['mix']['q'] == 1 and res['mix']['e'] == 1 and res['mix']['m'] == 1 and res['mix']['p'] == 1
      and res['mix']['exact'] is False, json.dumps(res['mix'], ensure_ascii=False))
check('run: 섞임 요약 문구 (개수 포함)',
      res['mixSum'][0].startswith('⚠️ 수량 다름 1개 · 주문에 없던 품목 1개 · 빠진 품목 1개')
      and '가격 다름 1개' in res['mixSum'][0], res['mixSum'][0])
check('run: 섞임 배지 ➖/➕/💰/🔢 순',
      [b[0] for b in res['mixBadges']] == ['➖ 빠진 품목', '➕ 주문에 없던 품목', '💰 가격 다름', '🔢 수량 다름'],
      str([b[0] for b in res['mixBadges']]))
check('run: 빠진 품목 줄 — "주문 1개 → 영수증 0개"', res['mixBadges'][0][1] == '주문 1개 → 영수증 0개', res['mixBadges'][0][1])
check('run: 주문에 없던 품목 줄 — "영수증에만 있음"', res['mixBadges'][1][1] == '영수증에만 있음', res['mixBadges'][1][1])
check('run: 수량 다름 2→1 · 🟡', res['qty']['q'] == 1 and res['qty']['level'] == 'check'
      and res['qty']['row'] == [2, 1], json.dumps(res['qty'], ensure_ascii=False))
check('run: 이름의 "x2" 를 수량으로 읽는다', res['x2'] is True)
check('run: 같은 요리 두 줄을 합쳐 수량 2 로', res['two']['exact'] is True and res['two']['q'] == 0
      and res['two']['rows'] == 2, json.dumps(res['two']))
check('run: 세금·봉사료만 있으면 정확히 일치', res['tax']['exact'] is True and res['tax']['level'] == 'ok'
      and res['tax']['rest'] == 0, json.dumps(res['tax']))
check('run: 비싸게 찍히면 💰 가격 다름 · 🔴', res['price']['p'] == 1 and res['price']['level'] == 'rip'
      and res['price']['unit'] == 180 and res['price']['unitPaid'] == 250, json.dumps(res['price']))
check('run: 영수증 이름 수량 읽기', res['rq'] == [2, 2, 2, 0, 0], str(res['rq']))

# ======================================================================
# ③ 추가 주문·수량 수정 — 체크·수량 그대로 다시 열기
# ======================================================================
print('\n[③ 추가 주문·수량 수정]')
EDIT = func_src(html, 'v197MenuEdit')
RESTORE = func_src(html, 'v197RestoreMenuFromSaved')
CLOSE = func_src(html, 'menuFullClose')
OPEN = func_src(html, 'menuFullOpen')
check('v197MenuEdit · v197RestoreMenuFromSaved 있음', EDIT != '' and RESTORE != '')
check('닫아도 체크·수량을 지우지 않는다', 'menuItems = []' not in CLOSE and 'menuFullClose' in func_src(html, 'menuFullRetake'))
check('menuFullClose — 판독기에서 열었으면 판독기로 복귀 + 다시 대조',
      'v197ReturnRipoff' in CLOSE and "v186Tab('check')" in CLOSE and 'v186RefreshCompare()' in CLOSE)
check('주문서 돌아가기 → 체크 그대로 메뉴 번역판', 'v197RestoreMenuFromSaved()' in html
      and 'menuFullPaint()' in func_src(html, 'v193OrderWire') if func_src(html, 'v193OrderWire') else 'menuFullPaint();' in html)
ORD_WIRE = block("      var back = q('v193OrderBackBtn');", '});')
check('주문서 돌아가기 단추가 메뉴를 다시 그려서 연다',
      "q('v193OrderBackBtn')" in ORD_WIRE and 'menuFullPaint()' in ORD_WIRE and 'menuFullOpen()' in ORD_WIRE)
check('판독기 메뉴 고르기 → 주문 있으면 수정 모드', 'window.jb197Menu.edit()' in func_src(html, 'v186GoMenu'))
check('추가 주문 단추 연결', "on('v186MenuEditBtn', 'click', v186EditOrder)" in BLK)
check('체크·수량 변경 → mcPaintCalc → v186MenuSnapshot',
      'v186MenuSnapshot()' in func_src(html, 'mcPaintCalc')
      and 'mcPaintCalc()' in func_src(html, 'mfuRow'))
check('menuFullModal 판독기 위 z-index', '#menuFullModal.v197Edit{z-index:1390}' in html)
check('주문서 열 때 수정 z-index 푼다', "classList.remove('v197Edit')" in func_src(html, 'menuFullOrder'))
check('주문서 돌아가기 라벨 7개 국어', html.count("back:'✏️") >= 7
      and '✏️ 추가 주문 / 수량 수정' in html and '✏️ Add more / edit quantities' in html)

# quickjs — 저장된 주문에서 되살리기 · 열기 · 닫기 · 수량 바꿔 저장
ctx3 = quickjs.Context()
e3 = json.loads(ctx3.eval("""
var menuItems = [], menuOptKeys = [], mcTax = 0, mcTip = 0;
var v193QuickQty = { water:0, drink:0, beer:0, soju:0, whisky:0 };
var V193_QUICK_SPEC = [ { key:'beer', ko:'맥주' } ];
var menuFullOn = false, v197ReturnRipoff = false;
var saved = { items:[ { ko:'팟타이', native:'ผัดไทย', qty:2, priceText:'90', price:90 },
                       { ko:'맥주', native:'เบียร์', qty:1, priceText:'', price:60 } ],
              options:['mild'], taxPct:7, tipPct:10 };
var window = { jbOrderMenu: { load:function(){ return saved; }, save:function(o){ saved = o; return o; }, clear:function(){ saved = null; } } };
var calls = [], toasts = [];
var els = {
  menuFullModal: { hidden:true, classList:{ c:{}, add:function(x){ this.c[x]=1; }, remove:function(x){ delete this.c[x]; }, contains:function(x){ return !!this.c[x]; } } },
  ripoffModal: { hidden:false },
  menuFullTax: { value:'' }, menuFullTip: { value:'' }
};
function q(id){ return els[id] || null; }
var document = { body: { classList: { add:function(){}, remove:function(){} } } };
function v157MuteSpeech(){}
function v197MenuPaint(){ calls.push('paint'); }
function menuFullPaint(){ calls.push('paint'); }
function mcApi(){ return null; }
function toast(m){ toasts.push(String(m)); }
function mfuTxt(k){ return k; }
function v186Tab(w){ calls.push('tab:' + w); }
function v186RefreshCompare(){ calls.push('refresh'); }
""" + RESTORE + EDIT + CLOSE + OPEN + """
(function(){
  var out = {};
  out.before = menuItems.length;
  out.edit1 = v197MenuEdit();
  out.afterEdit = { n:menuItems.length, qty0:menuItems[0] && menuItems[0].qty, qty1:menuItems[1] && menuItems[1].qty,
                    sel:!!(menuItems[0] && menuItems[0].sel), price:menuItems[0] && menuItems[0].price,
                    quick:menuItems[1] && menuItems[1].quick, beerQty:v193QuickQty.beer,
                    modalHidden:els.menuFullModal.hidden, editClass:els.menuFullModal.classList.contains('v197Edit'),
                    ripoffHidden:els.ripoffModal.hidden, tax:mcTax, tip:mcTip, opts:menuOptKeys.join(',') };
  out.close = menuFullClose();
  out.afterClose = { modalHidden:els.menuFullModal.hidden, editClass:els.menuFullModal.classList.contains('v197Edit'),
                     ripoffHidden:els.ripoffModal.hidden, itemsStill:menuItems.length, calls:calls.join('|') };
  // 다시 열어도 체크·수량 그대로 (닫기가 지우지 않는다)
  menuItems[0].qty = 3;
  out.edit2 = v197MenuEdit();
  out.afterEdit2 = { qty0:menuItems[0].qty, n:menuItems.length };
  return JSON.stringify(out);
})();
"""))
check('run: 저장된 주문에서 체크·수량 되살리기', e3['edit1'] is True and e3['afterEdit']['n'] == 2
      and e3['afterEdit']['qty0'] == 2 and e3['afterEdit']['qty1'] == 1 and e3['afterEdit']['sel'] is True
      and e3['afterEdit']['price'] == '90' and e3['afterEdit']['tax'] == 7 and e3['afterEdit']['tip'] == 10
      and e3['afterEdit']['opts'] == 'mild', json.dumps(e3['afterEdit'], ensure_ascii=False))
check('run: 빠른 담기 수량도 되살린다', e3['afterEdit']['beerQty'] == 1 and e3['afterEdit']['quick'] == 'beer')
check('run: 열면 판독기를 잠시 숨기고 수정 클래스', e3['afterEdit']['modalHidden'] is False
      and e3['afterEdit']['editClass'] is True and e3['afterEdit']['ripoffHidden'] is True)
check('run: 닫으면 판독기로 돌아가 「주문·영수증」 탭 + 바로 다시 대조',
      e3['close'] is True and e3['afterClose']['ripoffHidden'] is False
      and 'tab:check' in e3['afterClose']['calls'] and 'refresh' in e3['afterClose']['calls']
      and 'paint' in e3['afterClose']['calls'], e3['afterClose']['calls'])
check('run: 닫아도 체크·수량이 남아 있다', e3['afterClose']['itemsStill'] == 2)
check('run: 다시 열면 고친 수량 그대로', e3['edit2'] is True and e3['afterEdit2']['qty0'] == 3
      and e3['afterEdit2']['n'] == 2, json.dumps(e3['afterEdit2']))

# quickjs — 수량을 바꾼 menuItems 로 v186MenuSnapshot 실행 → jbOrderMenu.save 에 새 수량
ctx4 = quickjs.Context()
ctx4.eval("""
var savedOut = null, cleared = false;
var window = { jbOrderMenu: { save:function(o){ savedOut = o; return o; }, clear:function(){ cleared = true; } } };
var menuItems = [ { ko:'팟타이', native:'ผัดไทย', price:'90', qty:3, sel:true },
                  { ko:'망고밥', native:'ข้าวเหนียวมะม่วง', price:'120', qty:1, sel:true } ];
var menuOptKeys = ['mild'], mcTax = 0, mcTip = 0;
var v202RoundItems = [], v202RoundOn = false, v202LastAddTx = '';
function mfuPicked(){ return menuItems.filter(function(x){ return x.sel; }); }
function mfuLocalCur(){ return 'THB'; }
var JB136 = { fxParsePrice:function(p, cur){ return { cur:cur, amount:Number(String(p).replace(/[^0-9.]/g, '')) }; },
              fxAmtLabel:function(n, c){ return (c === 'THB' ? '฿' : (c ? c + ' ' : '')) + n; } };
function fxHomeCur(){ return 'KRW'; }
""" + func_src(html, 'v202ItemOf') + func_src(html, 'v202NameKey') + func_src(html, 'v202MergeItems')
      + func_src(html, 'v202ItemsSub') + func_src(html, 'v202ItemCal') + func_src(html, 'v186MenuSnapshot') + """
var r1 = v186MenuSnapshot();
var out = { saved: savedOut, cleared:cleared };
menuItems = [ { ko:'팟타이', price:'90', qty:3, sel:false } ];
var r2 = v186MenuSnapshot();
out.clearedAfter = cleared;
out.r2 = r2;
JSON.stringify(out);
""")
e4 = json.loads(ctx4.eval("JSON.stringify(out)"))
check('run: 수량 3 으로 바꾸면 주문 저장에도 3 이 들어간다',
      e4['saved'] and e4['saved']['items'][0]['qty'] == 3 and e4['saved']['total'] == 390,
      json.dumps(e4['saved'] and e4['saved']['items'][0], ensure_ascii=False))
check('run: 다 풀어 체크 0개면 주문 내역을 건드리지 않는다',
      e4['clearedAfter'] is False and e4['r2'] is False, json.dumps(e4, ensure_ascii=False)[:160])

# ======================================================================
# ④ 영수증 촬영 진행 표시
# ======================================================================
print('\n[④ 영수증 촬영 진행 표시]')
check('#v186RcpBusy — 단계 문구 2개', "rcpStep1:{ ko:'1️⃣ 영수증 사진 읽는 중…'" in BLK
      and "rcpStep2:{ ko:'2️⃣ 주문 메뉴와 대조 중…'" in BLK)
check('진행 표시를 눈에 띄게 (CSS 배너)', '#v186RcpBusy{' in html and 'border:1.5px solid #7c3aed' in html
      and 'font-size:14.5px' in html)
ATTACH = func_src(html, 'v186RcpAttach')
RUN = func_src(html, 'v186RcpRun')
check('v186RcpAttach — 판독기 탭 유지 + 1단계 표시',
      'v186EnsureCheck()' in ATTACH and 'v186BusyStep(1)' in ATTACH)
check('v186RcpRun — 1단계 → 2단계 → 0', 'v186BusyStep(1)' in RUN and 'v186BusyStep(2)' in RUN
      and 'v186BusyStep(0)' in RUN)
check('v186EnsureCheck — 판독기가 닫혀 있으면 열고 탭을 check 로',
      "ripoffOpen()" in func_src(html, 'v186EnsureCheck') and "v186Tab('check')" in func_src(html, 'v186EnsureCheck'))
check('v186RcpCamBtn 누르면 판독기 check 탭 유지', 'v186EnsureCheck()' in BLK[
      BLK.find("on('v186RcpCamBtn'"):BLK.find("on('v186RcpCamBtn'") + 300])
check('v193OrderReceipt → openReceiptCheck (check 탭 + 영수증 카메라)',
      'openReceiptCheck' in func_src(html, 'v193OrderReceipt')
      and 'menuFullClose' in func_src(html, 'v193OrderReceipt'))
ORC = func_src(html, 'v193OpenReceiptCheck')
check('openReceiptCheck 흐름', 'ripoffOpen' in ORC and "v186Tab('check')" in ORC and 'v186RcpCamBtn' in ORC)
check('jbFallbackCamShot 경로 — receipt 종류를 v186RcpAttach 로 보낸다',
      "v197CamKind === 'receipt'" in func_src(html, 'attachAiPhoto')
      and 'window.v186RcpAttach(file)' in func_src(html, 'attachAiPhoto')
      and "window.jbPendingCamKind = ''" in func_src(html, 'v186RcpAttach'))

ctx5 = quickjs.Context()
ctx5.eval("""
var busyEl = { hidden:true, textContent:'', attrs:{}, setAttribute:function(k,v){ this.attrs[k]=v; } };
function v186El(id){ return id === 'v186RcpBusy' ? busyEl : null; }
function v186T(k){ return k === 'rcpStep1' ? '1️⃣ 영수증 사진 읽는 중…' : (k === 'rcpStep2' ? '2️⃣ 주문 메뉴와 대조 중…' : k); }
""" + func_src(html, 'v186BusyStep') + """
var seq = [];
v186BusyStep(1); seq.push([busyEl.hidden, busyEl.textContent, busyEl.attrs['data-step']]);
v186BusyStep(2); seq.push([busyEl.hidden, busyEl.textContent, busyEl.attrs['data-step']]);
v186BusyStep(0); seq.push([busyEl.hidden, busyEl.textContent, busyEl.attrs['data-step']]);
JSON.stringify(seq);
""")
e5 = json.loads(ctx5.eval("JSON.stringify(seq)"))
check('run: 1️⃣ 영수증 사진 읽는 중…', e5[0] == [False, '1️⃣ 영수증 사진 읽는 중…', '1'], str(e5[0]))
check('run: 2️⃣ 주문 메뉴와 대조 중…', e5[1] == [False, '2️⃣ 주문 메뉴와 대조 중…', '2'], str(e5[1]))
check('run: 끝나면 숨김', e5[2][0] is True and e5[2][1] == '', str(e5[2]))

ctx6 = quickjs.Context()
ctx6.eval("""
var steps = [];
function v186EnsureCheck(){} function v186BusyStep(n){ steps.push(n); }
function v186AiReady(){ return { ok:true }; }
function aiRingShow(){} function aiRingDone(){} function v193RetryHide(){} function v193RetryShow(){}
function v186LangName(){ return 'Korean'; } function v186LangCode(){ return 'ko'; }
var AI_MENU_MAX_TOKENS = 2048;
function v152ReceiptPrompt(){ return 'prompt'; }
var RAW = '[EXPENSE: Shop | THB | 300 | 팟타이]\\n[ITEM: Pad Thai | 팟타이 | 180 | OK | 90]';
function callAiProvider(){ return { then:function(fn){ var r = fn(RAW); return { catch:function(){} }; }, catch:function(){} }; }
var window = { jbTripLedger: { parse:function(){ return { shop:'Shop', cur:'THB', amount:300 }; },
                                receiptParseItems:function(){ return [ { ko:'팟타이', native:'Pad Thai', price:180 } ]; } } };
function v186AutoReceipt(){ steps.push('auto'); return { ok:true }; }
function v186PaintAll(){} function v193FlowPaint(){}
function v186CheckRun(){ steps.push('check'); }
function v186DiffText(){ return ''; }
var setTimeout = function(fn){ fn(); return 0; };
""" + func_src(html, 'v186RcpRun') + """
var ret = v186RcpRun('b64');
JSON.stringify({ ret:ret, steps:steps });
""")
e6 = json.loads(ctx6.eval("JSON.stringify({ret:ret, steps:steps})"))
check('run: 영수증 읽기 → 1단계·2단계·대조·숨김 순서',
      e6['ret'] is True and e6['steps'] == [1, 2, 'auto', 'check', 0], str(e6['steps']))

# ======================================================================
# ⑤ 자동모드 미디어 음량 무변경 (영상 1000031974)
# ======================================================================
print('\n[⑤ 자동모드 미디어 음량 무변경]')
QUIET = _brace_src(KT_TXT, 'fun quietRecognizerBeep(')
check('kt: quietRecognizerBeep 있음', QUIET != '')
check('kt: 음량 읽기/쓰기 호출 없음', 'setStreamVolume' not in KT_TXT and 'getStreamVolume' not in KT_TXT)
check('kt: 비프음 음량 상태·상수 없음',
      not any(g in KT_TXT for g in ['BEEP_STREAMS', 'BEEP_MUTE_MS', 'beepMuted', 'beepSaved',
                                    'beepRestore', 'restoreBeepVolumes']))
check('kt: quietRecognizerBeep 은 no-op (AudioManager·getSystemService 없음)',
      'AudioManager' not in QUIET and 'getSystemService' not in QUIET and 'autoQuiet' not in QUIET)
check('kt: v184 음성·TTS·마이크 골격 유지 (v198 상수)',
      'const val TTS_MIC_GAP_MS = 1500L' in KT_TXT and 'const val TTS_ECHO_WINDOW_MS = 6000L' in KT_TXT
      and 'fun beginListen(langTag: String, continuing: Boolean, wantInterim: Boolean, tries: Int = 0) {' in KT_TXT
      and 'val gapLeft = TTS_MIC_GAP_MS - (SystemClock.uptimeMillis() - ttsEndedAt)' in KT_TXT)
check('kt: 부르는 자리는 남아 있다 (quietRecognizerBeep 호출 2곳)',
      KT_TXT.count('quietRecognizerBeep()') >= 3)

# ======================================================================
# ⑥ 버전 · 공지 · 파일
# ======================================================================
print('\n[⑥ 버전 · 공지 · 파일]')
_vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
check('versionCode ≥197', _vc is not None and int(_vc.group(1)) >= 197, _vc.group(1) if _vc else '')
_vn = re.search(r'versionName\s*=\s*"([\d.]+)"', GRADLE_TXT)
check('versionName ≥1.9.7', _vn is not None and tuple(int(x) for x in _vn.group(1).split('.')) >= (1, 9, 7),
      _vn.group(1) if _vn else '')
_ver = _vn.group(1) if _vn else ''
check('푸터 ' + _ver, ('June bee Version ' + _ver) in html and 'June bee Version 1.9.6' not in html)
check('여행비서 버전 표기 ' + _ver,
      re.search(r'id="aiTripVer"[^>]*>June bee Version ' + re.escape(_ver) + '<', html) is not None)
check('appVersion 7개 국어 = ' + _ver, html.count('June bee Version ' + _ver) >= 9,
      '%d회' % html.count('June bee Version ' + _ver))
WORDS = ['업데이트', 'update', '更新', 'อัปเดต', 'cập nhật', 'actualización']
check('공지: v197 카드 7개 국어', html.count('✨ June bee v197') >= 7
      and all(('✨ June bee v197 %s' % w) in html for w in WORDS), '%d개' % html.count('✨ June bee v197'))
check('공지 문구: 영수증만 지출 합산 · 추가 주문 · 진행 표시 · 음량',
      '지출 합산은 이제 영수증만' in html and '추가 주문 / 수량 수정' in html
      and '1️⃣ 영수증 사진 읽는 중' in html and '음량을 전혀 건드리지 않아요' in html)
if os.path.exists(ASSETS):
    check('assets/index.html 과 바이트 동일', open(ASSETS, 'rb').read() == open(path, 'rb').read())
else:
    check('assets/index.html 과 바이트 동일', False, 'assets/index.html 없음')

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
print('v197 모든 검사 통과 ✅')
