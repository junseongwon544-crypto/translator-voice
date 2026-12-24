# -*- coding: utf-8 -*-
"""v186 검사 — 🍽️ 주문 메뉴 · 영수증 대조 + 자동 지출 + 추가 질문 · 🚕 사진에서 나라 알아내기 수정

준 요청(2026-12-17 16:34)
  "메뉴판 찍고 확인 후 나중에 영수증 사진찍으면 영수증 금액은 자동으로 지출로 넘어가고
   바가지 판독기에 주문메뉴 영수증 확인 추가해서 주문 메뉴를 영수증이랑 맞는지 확인 할 수 있으면 좋겠어.
   아래 질문 버튼도 추가하자"
준 제보(2026-12-17, 같은 날)
  "예약 캡처·호텔 사진을 올려도 택시 창의 나라 칩이 안 바뀐다" → taxiManual 이 막고 있었다

  ① 메뉴판 체크 → localStorage['jb_last_menu_order_v1'] (mcPaintCalc · v152MenuSave · menuOrder)
  ② 영수증을 읽으면 지출 장부에 스스로 저장 (같은 영수증 두 번 없음 · ↩️ 취소 · 고치면 그 줄을 고침)
  ③ 바가지 판독기 안 「🍽️ 주문 메뉴 · 영수증」 탭 — 주문 vs 영수증 구조 대조 + AI 2~3줄
  ④ 결과 아래 💬 추가 질문하기 — 한 번 누르는 질문 · 글로/말로 · 현지 말로 직원에게
  ⑤ 🚕 사진을 새로 올리면 손으로 고른 나라 표시를 풀고, AI 답 전문 + 문자권(태국어·가나·베트남어·한글)으로
     나라를 알아내 칩을 바꾼다 (타이베이·타오위안·홍콩·마카오·마카티·막탄·창이·LAX·와이키키·파리·프라하 …)

  python3 tests/v186_menu_receipt_check.py [index.html 경로]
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

fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-40s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-40s %s' % (name, detail))


def block(start, end):
    i = html.find(start)
    if i < 0:
        return ''
    j = html.find(end, i)
    return html[i:] if j < 0 else html[i:j + len(end)]


print('v186 주문 메뉴 · 영수증 대조 검사 —', path)

END_MARK = '/* ==== /v186 🍽️ 주문 메뉴 · 영수증 대조 + 자동 지출 ==== */'
BLK = block('/* ==== v186 🍽️ 주문 메뉴 · 영수증 대조 + 자동 지출', END_MARK)
TAXI = block('/* ==== v186 🚕 사진에서 나라 알아내기', '/* ==== /v186 🚕 사진에서 나라 알아내기 ==== */')
MODAL = block('<div id="ripoffModal" hidden>', '<!-- ==== /v157 💸 바가지 판독기 ==== -->')
CSS = block('  /* ==== v186 🍽️ 주문 메뉴 · 영수증 대조 — 바가지 판독기 두 번째 탭', '\n\n')

# ======================================================================
# ① 마크업 — 두 탭 · 주문/영수증 칸 · 질문 창
# ======================================================================
print('\n[① 마크업]')
for i in ['ripoffTabs', 'ripoffTabPrice', 'ripoffTabCheck', 'v186TabBadge',
          'ripoffPanePrice', 'ripoffPaneCheck',
          'v186MenuCard', 'v186MenuRows', 'v186MenuEmpty', 'v186MenuTot', 'v186MenuTotTx', 'v186MenuGoBtn',
          'v186RcpCard', 'v186RcpRows',
          'v186RcpCamInput', 'v186RcpAlbumInput', 'v186RcpBusy',
          'v186Result', 'v186Verdict', 'v186Diff', 'v186ResultRows', 'v186AiAns',
          'v186AskDock', 'v186AskToggle', 'v186AskChips', 'v186AskInputRow', 'v186AskInput',
          'v186AskMic', 'v186AskSend', 'v186AskAns']:
    check('id ' + i, ('id="%s"' % i) in MODAL)
# v210: 영수증 찍기 카드 · 대조하기 · 총주문 내역 · ①②③④ 줄은 화면에서 없앴다 (사진 입력은 hidden input 으로 남긴다)
for _gone in ['v186RcpShotCard', 'v186RcpCamBtn', 'v186RcpAlbumBtn', 'v186RcpEmpty', 'v186CheckBtn', 'v186TotalBtn', 'v193FlowBar']:
    check('v210 제거 ' + _gone, ('id="%s"' % _gone) not in MODAL)
check('사진 입력은 hidden input 으로 남는다', 'id="v186RcpCamInput"' in MODAL and 'id="v186RcpAlbumInput"' in MODAL)
check('가격 판정 칸이 먼저', MODAL.find('id="ripoffPanePrice"') < MODAL.find('id="ripoffPaneCheck"'))
check('기존 가격 판정 내용이 그 안에', MODAL.find('id="ripoffPanePrice"') < MODAL.find('id="ripoffHint"') < MODAL.find('id="ripoffPaneCheck"'))
check('질문 창은 결과 아래·아래 줄 위', MODAL.find('id="v186AskDock"') < MODAL.find('id="ripoffBar"'))
check('영수증 확인 카드에 자동 저장 줄', ('id="aircAuto"' in html) and ('id="aircUndoBtn"' in html))
check('탭 글자', '💸 가격 판정' in MODAL and '🍽️ 주문 메뉴 · 영수증' in MODAL)

# ======================================================================
# ② CSS
# ======================================================================
print('\n[② CSS]')
for sel in ['#ripoffTabs', '#ripoffTabs button.on', '#v186TabBadge', '#ripoffPaneCheck',
            '.v186card', '.v186rows li', '.v186bdg', '#v186Verdict', '#v186Diff', '#v186AskDock',
            '#v186AskToggle', '#v186AskChips button', '#v186AskAns', '#aircAuto']:
    check('css ' + sel, sel + '{' in CSS or (sel + ' ') in CSS or (sel + '.') in CSS or (sel + ':') in CSS or (sel + '[') in CSS)
check('칸 숨김 규칙 (탭)', '#ripoffPanePrice[hidden]' in CSS and '#ripoffPaneCheck[hidden]' in CSS)
check('칸을 display:block 으로 덮지 않음', '#ripoffPanePrice{display:block}' not in CSS and '#ripoffPaneCheck{display:block}' not in CSS)
check('어두운 화면 규칙', 'html[data-theme="dark"] .v186card' in CSS)

# ======================================================================
# ③ 연결 — 저장 훅
# ======================================================================
print('\n[③ 자동 저장·대조 연결]')
check('mcPaintCalc 에서 남긴다', 'v186MenuSnapshot();' in block("      if(q('aiMenuHome')) q('aiMenuHome').textContent", '}\n'))
check('주문을 넣을 때(v202OrderCommit) 남긴다', 'v186MenuSnapshot();' in block('    function v202OrderCommit(){', '    function menuFullOrder(){'))
check('주문표 만들 때 남긴다', 'v186MenuSnapshot();' in block("      if(!picked.length){ toast(txt('menuPick')); return; }", "      var lang = menuLang(), ui = uiLang || 'ko';"))
check('스냅샷 함수가 메뉴 범위 안', 'function v186MenuSnapshot(){' in html and 'mfuPicked()' in block('    function v186MenuSnapshot(){', '    /* ---- 여러 줄(주문표) 큰 글씨'))
check('영수증 읽으면 자동 저장', 'window.jbOrderCheck.autoReceipt(e, items157)' in html)
check('고쳐 저장하면 그 줄을 고침', 'window.jbOrderCheck.updateAuto(' in html)
check('수정 저장 안내', "window.jbOrderTxt('updated')" in html)
check('판독기 열 때 그린다', 'v186OnOpen()' in block('  function ripoffOpen(){', '  function ripoffClose(){'))
check('판독기 닫을 때 멈춘다', 'v186OnClose()' in block('  function ripoffClose(){', '  function ripoffAttach(file){'))
check('화면 언어 바뀌면 다시', "'v186Lang']" in html)
check('영수증 취소 버튼 연결', "on('aircUndoBtn', 'click'" in BLK)

# ======================================================================
# ④ 7개 국어
# ======================================================================
print('\n[④ 7개 국어 문구]')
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
check('문구 %d개 × 7개 국어' % len(keys), not missing and len(keys) >= 55, str(missing[:6]))

# ======================================================================
# ⑤ 문법
# ======================================================================
print('\n[⑤ 문법]')
esprima.parseScript(BLK)
check('esprima — v186 블록', True, '%d bytes' % len(BLK))
esprima.parseScript(TAXI)
check('esprima — 🚕 블록', True, '%d bytes' % len(TAXI))

# ======================================================================
# ⑥ 주문 저장 · 대조 (quickjs)
# ======================================================================
print('\n[⑥ 주문 저장 · 대조 계산]')
ctx = quickjs.Context()
ctx.eval("""
var store = {};
var localStorage = { getItem:function(k){ return (k in store) ? store[k] : null; },
                     setItem:function(k,v){ store[k] = String(v); }, removeItem:function(k){ delete store[k]; } };
function mkEl(){ return { style:{}, hidden:false, textContent:'', innerHTML:'', className:'', value:'',
  appendChild:function(){}, addEventListener:function(){}, setAttribute:function(){}, focus:function(){} }; }
var document = { getElementById:function(){ return null; }, createElement:function(){ return mkEl(); },
                 createTextNode:function(t){ return { t:String(t) }; }, addEventListener:function(){} };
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
""")
ctx.eval(BLK)
res = json.loads(ctx.eval("""
(function(){
  var out = {};
  // ① 주문 저장 — 단가 × 수량 · 세금 · 팁
  var m = v186MenuSave({ items:[ { ko:'팟타이', native:'ผัดไทย', qty:2, price:90 },
                                 { ko:'망고밥', native:'ข้าวเหนียวมะม่วง', qty:1, price:120 } ],
                         cur:'THB', taxPct:7, tipPct:10 });
  out.menu = { sub:m.subtotal, qty:m.qty, total:m.total, n:m.items.length, cur:m.cur };
  out.reload = v186MenuLoad().items.length;
  out.noItem = v186MenuSave({ items:[] }) === null;

  var o = v186MenuLoad();
  var o2 = v186MenuSave({ items:[ { ko:'팟타이', native:'ผัดไทย', qty:1, price:180 },
                                   { ko:'망고밥', native:'ข้าวเหนียวมะม่วง', qty:1, price:120 } ], cur:'THB' });

  // ② 세금·봉사료만 붙은 정상 계산서 → 🟢
  var a = v186CrossCheck(o2, v186NormRcpt({ cur:'THB', total:352, items:[
      { ko:'팟타이', native:'ผัดไทย', price:180 }, { ko:'망고밥', native:'ข้าวเหนียวมะม่วง', price:120 },
      { ko:'서비스차지', native:'Service 10%', price:30 }, { ko:'부가세', native:'VAT 7%', price:21 } ] }), {});
  out.taxOnly = { level:a.level, charge:a.chargeSum, rest:a.rest, bad:a.bad, kinds:a.kinds };

  // ③ 안 시킨 콜라 60 → 🔴
  var b = v186CrossCheck(o2, v186NormRcpt({ cur:'THB', total:360, items:[
      { ko:'팟타이', native:'ผัดไทย', price:180 }, { ko:'망고밥', native:'ข้าวเหนียวมะม่วง', price:120 },
      { ko:'콜라', native:'Coke', price:60 } ] }), {});
  out.extra = { level:b.level, extra:b.extraSum, kinds:b.kinds, rows:b.rows.map(function(r){ return r.kind; }) };

  // ④ 메뉴보다 비싸게 찍힘 → 🔴 · 가격 난에 단가가 보인다
  var c = v186CrossCheck(o2, v186NormRcpt({ cur:'THB', total:400, items:[
      { ko:'팟타이', native:'ผัดไทย', price:250 }, { ko:'망고밥', native:'ข้าวเหนียวมะม่วง', price:120 } ] }), {});
  out.price = { level:c.level, priceSum:c.priceSum, unit:c.rows[0].unit, unitPaid:c.rows[0].unitPaid };

  // ⑤ 2개 시켰는데 1개 값만 → 🟡 수량
  var d = v186CrossCheck(o, v186NormRcpt({ cur:'THB', total:210, items:[
      { ko:'팟타이', native:'ผัดไทย', price:90 }, { ko:'망고밥', native:'ข้าวเหนียวมะม่วง', price:120 } ] }), {});
  out.qty = { level:d.level, qty:d.kinds.qty || 0 };

  // ⑥ 주문했는데 영수증에 없음 → 🟡
  var e = v186CrossCheck(o2, v186NormRcpt({ cur:'THB', total:180, items:[
      { ko:'팟타이', native:'ผัดไทย', price:180 } ] }), {});
  out.missing = { level:e.level, missing:e.kinds.missing || 0 };

  // ⑦ 품목 없이 총액만 — 품목을 못 읽었는데 전부 빠졌다고 하면 안 된다
  var f = v186CrossCheck(o2, v186NormRcpt({ cur:'THB', total:300 }), {});
  out.itemless = { level:f.level, itemless:f.itemless, rows:f.rows.length, missing:f.kinds.missing || 0 };
  var g = v186CrossCheck(o2, v186NormRcpt({ cur:'THB', total:420 }), {});
  out.itemlessDiff = { level:g.level, diff:g.diff };

  // ⑧ 빈 입력
  out.noorder = v186CrossCheck({ items:[] }, v186NormRcpt({ total:1 }), {}).reason;
  out.norcp = v186CrossCheck(o2, { items:[], total:0 }, {}).reason;

  // ⑨ 이름 맞추기
  out.hit = [ v186NameHit('망고밥', '망고 밥'), v186NameHit('팟타이', 'ผัดไทย'),
              v186NameHit('탄산수', 'Soda Water'), v186NameHit('Coke', 'Coca-Cola') ];
  out.charge = [ v186ChargeKind('Service charge 10%'), v186ChargeKind('VAT 7%'), v186ChargeKind('봉사료'),
                 v186ChargeKind('팟타이') ];

  // ⑩ 영수증 지문 — 같으면 같다, 금액이 다르면 다르다
  var r1 = v186RcptSave({ cur:'THB', total:360, shop:'Thipsamai', items:[{ ko:'팟타이', price:180 }] });
  out.sigSame = v186RcptSig(r1) === v186RcptSig(v186RcptLoad());
  out.sigDiff = v186RcptSig(r1) !== v186RcptSig({ cur:'THB', total:361, shop:'Thipsamai', items:[{ ko:'팟타이', price:180 }] });

  // ⑪ AI 프롬프트 — 주문·영수증 줄이 다 들어간다
  var prompt = v186Prompt(o2, v186RcptLoad(), 'Korean');
  out.prompt = { order:prompt.indexOf('팟타이') >= 0, total:prompt.indexOf('300') >= 0,
                 emoji:prompt.indexOf('🟢') >= 0 && prompt.indexOf('🔴') >= 0, lang:prompt.indexOf('Korean') >= 0 };
  var ap = v186AskPrompt('이게 왜 추가됐나요?', o2, v186RcptLoad(), a, 'Korean');
  out.askPrompt = ap.indexOf('이게 왜 추가됐나요?') >= 0;
  var lp = v186LocalPrompt('안 시킨 항목 물어보기', o2, v186RcptLoad(), a, 'Thai');
  out.localPrompt = { local:lp.indexOf('[LOCAL:') >= 0, ko:lp.indexOf('[KO:') >= 0, lang:lp.indexOf('Thai') >= 0 };

  // ⑫ 현지 말 답 풀기
  var lr = v186ParseLocal('[LOCAL: ขอโทษครับ รายการนี้ไม่ได้สั่งครับ]\\n[KO: 죄송합니다, 이 항목은 주문하지 않았어요]');
  out.local = { local:lr.local, ko:lr.ko };

  // ⑬ 문구 치환
  out.txt = v186T('diffMore', { d:'฿35', p:6 });

  // ⑭ 금액
  out.money = v186Money(585, 'THB');
  out.group = v186Group(1234567);

  // ⑮ 영수증 → 지출 자동 저장 (같은 영수증은 한 번만 · ↩️ 취소 · 고치면 그 줄)
  var adds = [];
  window.jbTripLedger = {
    add:function(en){ adds.push(en); return true; },
    load:function(){ return adds.slice(); },
    save:function(l){ adds = l.slice(); return true; },
    paint:function(){}, home:function(a,c){ return a; },
    del:function(id){ for(var i=0;i<adds.length;i++){ if(String(adds[i].id)===String(id)){ adds.splice(i,1); return true; } } return false; },
    parse:function(){ return null; }, receiptParseItems:function(){ return []; }
  };
  var a1 = v186AutoReceipt({ shop:'Thipsamai', cur:'THB', amount:420 }, [{ native:'ผัดไทย', ko:'팟타이', price:200 }]);
  var a2 = v186AutoReceipt({ shop:'Thipsamai', cur:'THB', amount:420 }, [{ native:'ผัดไทย', ko:'팟타이', price:200 }]);
  out.auto = { first:a1.ok, skip:!!a2.skipped, adds:adds.length, id:!!a1.id, items:adds[0] ? adds[0].items : '' };
  out.autoUpd = v186UpdateAuto({ shop:'Thipsamai', cur:'THB', amount:450, items:'팟타이', date:'2026-12-17' });
  out.updAmt = adds[0] ? adds[0].amount : 0;
  out.autoUndo = v186UndoAuto();
  out.afterUndo = adds.length;
  var a3 = v186AutoReceipt({ shop:'Thipsamai', cur:'THB', amount:420 }, [{ native:'ผัดไทย', ko:'팟타이', price:200 }]);
  out.afterUndoAdd = { ok:a3.ok, skip:!!a3.skipped, adds:adds.length };
  var a4 = v186AutoReceipt({ shop:'', cur:'', amount:0 }, []);
  out.noAmount = a4.reason;
  return JSON.stringify(out);
})()
"""))

m = res['menu']
check('소계 = 단가×수량', m['sub'] == 300, str(m['sub']))
check('수량 합', m['qty'] == 3, str(m['qty']))
check('세금·팁 포함 총액', m['total'] == 352, str(m['total']))
check('항목 수', m['n'] == 2, str(m['n']))
check('다시 읽으면 그대로', res['reload'] == 2)
check('빈 주문은 저장하지 않음', res['noItem'] is True)
check('세금·봉사료만 붙은 계산서 → 🟢', res['taxOnly']['level'] == 'ok',
      json.dumps(res['taxOnly'], ensure_ascii=False))
check('안 시킨 항목 → 🔴', res['extra']['level'] == 'rip' and res['extra']['kinds'].get('extra') == 1)
check('안 시킨 항목이 맨 위', res['extra']['rows'][0] == 'extra', str(res['extra']['rows']))
check('메뉴보다 비싸면 → 🔴', res['price']['level'] == 'rip')
check('단가 vs 찍힌 단가', res['price']['unit'] == 180 and res['price']['unitPaid'] == 250,
      str((res['price']['unit'], res['price']['unitPaid'])))
check('수량 1개만 찍힘 → 🟡', res['qty']['level'] == 'check' and res['qty']['qty'] == 1)
check('주문했는데 없음 → 🟡', res['missing']['level'] == 'check' and res['missing']['missing'] == 1)
check('총액만 읽힌 영수증은 빠짐으로 세지 않음', res['itemless']['missing'] == 0 and res['itemless']['rows'] == 0,
      json.dumps(res['itemless'], ensure_ascii=False))
check('총액만 · 같으면 🟢', res['itemless']['level'] == 'ok')
check('총액만 · 다르면 🟡', res['itemlessDiff']['level'] == 'check')
check('주문이 비면 noorder', res['noorder'] == 'noorder')
check('영수증이 비면 noreceipt', res['norcp'] == 'noreceipt')
check('이름 맞추기', res['hit'][0] == 1 and res['hit'][2] == 0, str(res['hit']))
check('세금·봉사료 알아보기', res['charge'] == ['service', 'tax', 'service', ''],
      str(res['charge']))
check('같은 영수증 지문', res['sigSame'] is True and res['sigDiff'] is True)
check('AI 대조 프롬프트', all(res['prompt'].values()), json.dumps(res['prompt']))
check('추가 질문 프롬프트', res['askPrompt'] is True)
check('현지 말 프롬프트 형식', all(res['localPrompt'].values()), json.dumps(res['localPrompt']))
check('현지 말 답 풀기', 'ขอโทษ' in res['local']['local'] and '죄송' in res['local']['ko'])
check('문구 치환', res['txt'] == '영수증이 ฿35 더 많아요 (6%)', res['txt'])
check('금액 표시', res['money'] == '฿585', res['money'])
check('세 자리 쉼표', res['group'] == '1,234,567', res['group'])
check('영수증 → 지출 자동 저장', res['auto']['first'] is True and res['auto']['adds'] == 1,
      json.dumps(res['auto'], ensure_ascii=False))
check('같은 영수증은 두 번 넣지 않음', res['auto']['skip'] is True and res['auto']['adds'] == 1)
check('자동 저장에 품목 요약', '팟타이' in res['auto']['items'], res['auto']['items'])
check('고쳐 저장하면 그 줄만 고침', res['autoUpd'] is True and res['updAmt'] == 450,
      str((res['autoUpd'], res['updAmt'])))
check('↩️ 저장 취소', res['autoUndo'] is True and res['afterUndo'] == 0)
check('취소한 뒤 다시 찍으면 다시 들어감', res['afterUndoAdd']['adds'] == 1 and res['afterUndoAdd']['skip'] is False)
check('금액이 없으면 넣지 않음', res['noAmount'] == 'noamount', res['noAmount'])

# ======================================================================
# ⑦ 🚕 사진에서 나라 알아내기 (제보 수정)
# ======================================================================
print('\n[⑦ 🚕 사진에서 나라 알아내기]')
ATTACH = block('  function taxiAttach(file){', '      taxiPhoto = aiB64Of(r && r.dataUrl) || \'\';')
check('사진을 올리면 손으로 고른 표시를 풂', 'taxiManual = false;' in ATTACH)
check('풀기가 읽기 전에', 0 <= ATTACH.find('taxiManual = false;') < (ATTACH.find('taxiRun') if 'taxiRun' in ATTACH else len(ATTACH)))
check('새 사진마다 다시 (v185 주석)', 'v186' in ATTACH)
RUN = block('  function taxiRun(){', '  function taxiSpeakPart(n){')
check('AI 답 전문을 넘긴다', 'taxiAutoCountry(e, raw)' in RUN)
check('주소를 못 읽어도 나라를 맞춘다', 'taxiAutoCountry(null, raw)' in RUN)
check('force 로도 넘길 수 있다', 'function taxiAutoCountry(e, raw, force){' in TAXI)
check('손으로 고른 나라는 그대로', 'if(taxiManual && !force) return false;' in TAXI)
check('문자권 검사 함수', 'function taxiScriptCc(' in TAXI)
check('태국어 글자', '\\u0E00-\\u0E7F' in TAXI)
check('가나', '\\u3040-\\u30FF' in TAXI)
check('베트남어 성조', 'đĐăĂơƠưƯ' in TAXI)
check('한글 주소', '\\uAC00-\\uD7AF' in TAXI)
check('도·부·현·정목', '(都|府|県|丁目)' in TAXI)
check('언어 이름은 나라로 안 침', '어/g' in TAXI)

ctx2 = quickjs.Context()
ctx2.eval("""
var taxiCc = '', taxiManual = false;
var TAXI_NAMES = { TH:'태국', JP:'일본', VN:'베트남', TW:'대만', CN:'중국', PH:'필리핀',
                   SG:'싱가포르', US:'미국', EU:'유럽', KR:'한국' };
function taxiFind(cc){ var c = String(cc == null ? '' : cc).toUpperCase();
  return TAXI_NAMES[c] ? { code:c, flag:'🏳', name:TAXI_NAMES[c] } : null; }
function taxiSetCountry(cc, manual){ if(!taxiFind(cc)) return false; taxiCc = cc; if(manual) taxiManual = true; return true; }
function taxiPaint(){ return true; }
function taxiEsc(s){ return String(s == null ? '' : s); }
function v185GlassToast(){ return true; }
""")
ctx2.eval(TAXI)
tx = json.loads(ctx2.eval("""
JSON.stringify({
  thScript: taxiCountryFromText('สุขุมวิท ซอย 11', { place:'สุขุมวิท ซอย 11', addr:'' }),
  thKey: taxiCountryFromText('Sukhumvit Soi 11, Bangkok, Thailand', { place:'Sukhumvit Soi 11', addr:'Bangkok' }),
  jpKana: taxiCountryFromText('新宿ワシントンホテル', { place:'新宿ワシントンホテル', addr:'' }),
  jpMark: taxiCountryFromText('東京都庁 1丁目', { place:'東京都庁', addr:'1丁目' }),
  jpWard: taxiCountryFromText('中央区銀座4-5', { place:'中央区銀座', addr:'' }),
  jpPrec: taxiCountryFromText('大阪府堺市', { place:'大阪府堺市', addr:'' }),
  vnDiac: taxiCountryFromText('123 Nguyễn Huệ, Phường Bến Nghé, Quận 1, Thành phố Hồ Chí Minh', { place:'', addr:'123 Nguyễn Huệ' }),
  vnKey: taxiCountryFromText('Furama Resort, Da Nang', { place:'Furama Resort', addr:'Da Nang' }),
  tw: taxiCountryFromText('Taipei 101, Xinyi District', { place:'Taipei 101', addr:'' }),
  twZh: taxiCountryFromText('台北市信義區市府路45號', { place:'台北市信義區', addr:'' }),
  twAir: taxiCountryFromText('Taoyuan International Airport', { place:'', addr:'Taoyuan' }),
  cnHk: taxiCountryFromText('The Langham, Kowloon, Hong Kong', { place:'The Langham', addr:'Kowloon' }),
  cnMacau: taxiCountryFromText('Grand Lisboa, Macau', { place:'Grand Lisboa', addr:'' }),
  ph: taxiCountryFromText('Shangri-La Makati, BGC, Manila', { place:'Shangri-La Makati', addr:'' }),
  phCebu: taxiCountryFromText('Mactan Cebu Airport', { place:'', addr:'Mactan' }),
  sg: taxiCountryFromText('Marina Bay Sands, 10 Bayfront Ave, Singapore', { place:'Marina Bay Sands', addr:'' }),
  sgChangi: taxiCountryFromText('Changi Airport Terminal 3', { place:'', addr:'Changi' }),
  us: taxiCountryFromText('Waikiki Beach Marriott, Honolulu', { place:'Waikiki Beach Marriott', addr:'' }),
  usLax: taxiCountryFromText('Arriving at LAX Terminal 4', { place:'', addr:'LAX' }),
  usJfk: taxiCountryFromText('JFK International Airport', { place:'', addr:'' }),
  euParis: taxiCountryFromText('9 Rue de Rivoli, Paris', { place:'', addr:'9 Rue de Rivoli, Paris' }),
  euLondon: taxiCountryFromText('The Savoy, Strand, London', { place:'The Savoy', addr:'Strand'}),
  euZurich: taxiCountryFromText('Bahnhofstrasse 21, Zurich', { place:'', addr:'' }),
  euPrague: taxiCountryFromText('Karlova 12, Prague', { place:'', addr:'' }),
  euRome: taxiCountryFromText('Via del Corso 18, Rome', { place:'', addr:'' }),
  kr: taxiCountryFromText('강남역 5번 출구', { place:'강남역 5번 출구', addr:'' }),
  uiWrap: taxiCountryFromText('한국어 설명: 주소를 찾았습니다', { place:'', addr:'' }),
  langWord: taxiCountryFromText('이 주소는 태국어로 적혀 있어요', { place:'', addr:'' }),
  none: taxiCountryFromText('어딘지 모르는 곳 123', { place:'', addr:'' }),
  empty: taxiCountryFromText('', { place:'', addr:'' }),
  chipBlocks: (function(){ taxiManual = true; taxiCc = 'TH'; var r = taxiAutoCountry({ place:'Taipei 101' }, ''); return [r, taxiCc]; })(),
  photoResets: (function(){ taxiManual = false; taxiCc = 'TH'; var r = taxiAutoCountry({ place:'Taipei 101' }, 'TAXI: Taipei 101 | Xinyi'); return [r, taxiCc]; })(),
  rawOnly: (function(){ taxiManual = false; taxiCc = 'TH'; var r = taxiAutoCountry(null, '[TAXI: | | | ] Hotel: Park Hyatt Tokyo'); return [r, taxiCc]; })(),
  forceOk: (function(){ taxiManual = true; taxiCc = 'KR'; var r = taxiAutoCountry({ place:'Sukhumvit Soi 11' }, '', true); return [r, taxiCc]; })(),
  sameCc: (function(){ taxiManual = false; taxiCc = 'TH'; return taxiAutoCountry({ place:'Bangkok' }, ''); })()
})
"""))
check('태국어 글자', tx['thScript'] == 'TH', tx['thScript'])
check('방콕 낱말', tx['thKey'] == 'TH', tx['thKey'])
check('가나 → 日本', tx['jpKana'] == 'JP', tx['jpKana'])
check('東京 1丁目', tx['jpMark'] == 'JP', tx['jpMark'])
check('中央区銀座', tx['jpWard'] == 'JP', tx['jpWard'])
check('大阪府堺市', tx['jpPrec'] == 'JP', tx['jpPrec'])
check('베트남어 성조·Phường', tx['vnDiac'] == 'VN', tx['vnDiac'])
check('다낭 낱말', tx['vnKey'] == 'VN', tx['vnKey'])
check('타이베이·스린 → TW', tx['tw'] == 'TW', tx['tw'])
check('台北市信義區 → TW', tx['twZh'] == 'TW', tx['twZh'])
check('타오위안 → TW', tx['twAir'] == 'TW', tx['twAir'])
check('홍콩·주룽 → CN', tx['cnHk'] == 'CN', tx['cnHk'])
check('마카오 → CN', tx['cnMacau'] == 'CN', tx['cnMacau'])
check('마카티·BGC → PH', tx['ph'] == 'PH', tx['ph'])
check('막탄 → PH', tx['phCebu'] == 'PH', tx['phCebu'])
check('싱가포르 → SG', tx['sg'] == 'SG', tx['sg'])
check('창이 → SG', tx['sgChangi'] == 'SG', tx['sgChangi'])
check('와이키키 → US', tx['us'] == 'US', tx['us'])
check('LAX → US', tx['usLax'] == 'US', tx['usLax'])
check('JFK → US', tx['usJfk'] == 'US', tx['usJfk'])
check('파리 → EU', tx['euParis'] == 'EU', tx['euParis'])
check('런던 → EU', tx['euLondon'] == 'EU', tx['euLondon'])
check('취리히 → EU', tx['euZurich'] == 'EU', tx['euZurich'])
check('프라하 → EU', tx['euPrague'] == 'EU', tx['euPrague'])
check('로마 → EU', tx['euRome'] == 'EU', tx['euRome'])
check('한글 주소 → KR', tx['kr'] == 'KR', tx['kr'])
check('한국어 설명은 KR 아님', tx['uiWrap'] == '', tx['uiWrap'])
check('태국어라는 말은 TH 아님', tx['langWord'] == '', tx['langWord'])
check('모르면 그대로', tx['none'] == '', tx['none'])
check('빈 글자', tx['empty'] == '', tx['empty'])
check('칩으로 고른 나라는 지킨다', tx['chipBlocks'][0] is False and tx['chipBlocks'][1] == 'TH', str(tx['chipBlocks']))
check('사진을 올리면 그 사진의 나라가 이긴다', tx['photoResets'][0] is True and tx['photoResets'][1] == 'TW', str(tx['photoResets']))
check('AI 답 다른 줄의 나라도 본다', tx['rawOnly'][1] == 'JP', str(tx['rawOnly']))
check('force 면 손으로 고른 것도 바뀐다', tx['forceOk'][1] == 'TH', str(tx['forceOk']))
check('같은 나라면 그대로', tx['sameCc'] is True)

# ======================================================================
# ⑧ 🍽️ 주변 맛집 · 💬 수다방 안 열림 — ACTION_VIEW 패키지 가시성 (v186 제보)
# ======================================================================
print('\n[⑧ 외부 링크(주변 맛집·수다방) 열기]')
MF = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'AndroidManifest.xml')
JAVA = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice')
man = open(MF, encoding='utf-8').read() if os.path.exists(MF) else ''
QUERIES = block('<queries>', '</queries>') if False else (man[man.find('<queries>'):man.find('</queries>')] if '<queries>' in man else '')
check('<queries> 있음', bool(QUERIES))
for sch in ['https', 'http', 'geo', 'tel', 'mailto']:
    check('ACTION_VIEW 스킴 ' + sch, ('android.intent.action.VIEW' in QUERIES) and ('android:scheme="%s"' % sch) in QUERIES)
for pkg in ['com.android.chrome', 'com.google.android.apps.maps', 'com.kakao.talk', 'org.telegram.messenger']:
    check('패키지 ' + pkg, ('android:name="%s"' % pkg) in QUERIES)

main = open(os.path.join(JAVA, 'MainActivity.kt'), encoding='utf-8').read()


def blockof(text, start, end):
    a = text.find(start)
    if a < 0:
        return ''
    b = text.find(end, a)
    return text[a:] if b < 0 else text[a:b + len(end)]


OPEN = blockof(main, '        fun openExternalUrl(url: String): Boolean {', '        /* ---- v171')
check('resolveActivity 로 막지 않는다', 'if (!can) return false' not in OPEN)
check('resolveActivity 는 참고만', 'resolveActivity(packageManager) != null' in OPEN and '그래도 열어 본다' in OPEN)
check('ActivityNotFoundException 처리', 'catch (t: ActivityNotFoundException)' in OPEN)
check('import ActivityNotFoundException', 'import android.content.ActivityNotFoundException' in main)
check('FLAG_ACTIVITY_NEW_TASK 그대로', 'Intent.FLAG_ACTIVITY_NEW_TASK' in OPEN and 'ui.post' in OPEN)
check('열기 실패 안내', 'private fun showOpenFailNotice()' in main and 'R.string.open_link_fail' in main)
check('페이지에도 알린다', 'notifyWebOpenFailed' in main and 'window.jbOpenFail' in main)
strs = open(os.path.join(ROOT, 'android', 'app', 'src', 'main', 'res', 'values', 'strings.xml'), encoding='utf-8').read()
check('open_link_fail 문구', 'name="open_link_fail"' in strs)
check('페이지 쪽 jbOpenFail', 'window.jbOpenFail = function' in BLK)

# ======================================================================
# ⑩ 자동 대화 — 5분 무사용 뒤 다시 켜도 바로 꺼지지 않게 (v177 제보)
# ======================================================================
print('\n[⑩ 자동 대화 5분 뒤 다시 켜기]')
DLG = block("  dialogBtn.addEventListener('click', function(){", "  function flipListen(){")
check('dialogBtn 청취기 있음', 'dialogOn = true;' in DLG)
check('켜는 순간 타이머 새로', "v177Touch('start')" in DLG)
check('켠 뒤에 되돌린다', 0 <= DLG.find('dialogOn = true;') < DLG.find("v177Touch('start')"))
check('돌아와도 다시 안 켜지게 리셋', 'v177Resume = false;' in DLG and 'v177Away = false;' in DLG)
START = block('  function dialogStart(keepText){', '    if(listening || speaking) return;')
check('dialogStart 에서도 되돌린다', "v177Touch('start')" in START)
WIRE = block('  (function v177Wire(){', '    try{ if(typeof setInterval === \'function\')')
check('버튼 청취기 순서에 안 기대게', 'v186Settle' in WIRE and 'setTimeout(v186Settle, 0)' in WIRE)
# v197(영상 1000031974): 자동모드에서 미디어 음량이 0↔60% 로 오르내리던 것 → 비프음 억제 음량 조작은 없앴다
check('v197: 음량 스트림을 아예 건드리지 않는다', 'setStreamVolume' not in main and 'BEEP_STREAMS' not in main)

# ======================================================================
# ⑨ 버전 · assets
# ======================================================================
print('\n[⑨ 버전 · assets]')
g = open(GRADLE, encoding='utf-8').read() if os.path.exists(GRADLE) else ''
# v197 에서 197 · 1.9.7 로 올렸다 — 이 검사는 'v186 이상'을 본다
_vc = re.search(r'versionCode\s*=\s*(\d+)\b', g)
check('versionCode ≥186', _vc is not None and int(_vc.group(1)) >= 186, _vc.group(1) if _vc else '')
_vn = re.search(r'versionName\s*=\s*"([\d.]+)"', g)
check('versionName ≥1.8.6', _vn is not None and tuple(int(x) for x in _vn.group(1).split('.')) >= (1, 8, 6),
      _vn.group(1) if _vn else '')
if os.path.exists(ASSETS):
    check('assets 동일', open(ASSETS, 'rb').read() == open(path, 'rb').read())
else:
    check('assets 동일', False, 'assets/index.html 없음')

print('\n%d checks · %d failed' % (checks[0], len(fails)))
if fails:
    print('실패:', fails)
    sys.exit(1)
print('v186 검사 통과')
