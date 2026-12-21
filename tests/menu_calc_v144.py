# -*- coding: utf-8 -*-
"""v144 검사 — 🧮 메뉴판 자동 결제금액 계산(세금·팁·통화) + 옵션 즉시 번역 (+ 닫기·지우기·큰 글씨)

준 요청(2026-12-16)
  "메뉴판 번역되고 옆에 가격도 있잖아. 체크하면 자동 계산되고 환율에 맞춰 결제 금액도 나오게 할 수 있어?
   팁이랑 세금은 기본 0에서 세팅할 수 있게 만들고"
  "자동 계산해서 금액 나오고 밑에 `원화 xxxx 원` 이런 식으로. 원화 말고도 다른 나라 통화 선택할 수 있게"
  "밑에 덜 맵게 고르면 그냥 번역이 뜨면 좋겠어"
  "번역된 메뉴판 닫기도 있어야겠어 되돌아가기나"
  "주문표 크게보기 -> 전체보기", "매뉴 전체가 크게 보여야 하는데"
  (스크린샷) 사진·메뉴를 지우는 버튼이 없다 / 메뉴판 가격이 `200.-` `120.-` `70.-` 로 적혀 있다

검사
  ① 계산기 마크업 — 세금·팁 입력칸(기본 0) · 내 통화 select · 두 줄(총 결제 금액 / 내 통화 환산) · 빠른 칩
  ② 옵션 번역 — 칩을 켜면 칩 바로 아래에 현지어 문장(태국어 등)이 뜬다 · 다 끄면 접힌다
  ③ 닫기 — 위 헤더 ✕ · 아래 고정 줄 ✕ 두 곳에서 모두 닫고 여행 비서로 돌아온다
  ④ 지우기 — #aiModal 의 ✕ 사진·메뉴 지우기 = 사진·메뉴 체크리스트를 비운다
  ⑤ 계산 — 체크·수량·세금%·팁%·통화가 바뀌면 즉시 다시 (기본 0% · 소수점 없는 통화는 원 단위)
  ⑥ 가격 — `200.-` `120.-` `70.-` `฿200.-` `1,200.-` `200/250` 파싱
  ⑦ 주문표 전체보기 — 메뉴마다 줄바꿈 + 옵션 현지어 문장 + 총 결제 금액(세금·팁 포함)
  ⑧ 큰 글씨 — line-height 1.42 (태국어 성조가 겹치지 않게) · 여러 줄이면 화면 높이에 맞춰 줄인다
  ⑨ 버전 145 / 1.4.5 · 하단 표기 · index.html == assets/index.html · esprima 문법

  python3 tests/menu_calc_v144.py [index.html 경로]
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
html = open(path, encoding='utf-8').read()
try:
    import v290_testlib as _v290tl
    html = _v290tl.inline_modules(html)
except Exception:
    pass

ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets', 'index.html')
GRADLE = os.path.join(ROOT, 'android', 'app', 'build.gradle.kts')
gradle = open(GRADLE, encoding='utf-8').read()

fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-26s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-26s %s' % (name, detail))


def grab(tag):
    start = html.index('/* ==== ' + tag)
    end = html.index('/* ==== /' + tag)
    end = html.index('*/', end) + 2
    return html[start:end]


print('v144 검사 —', path)

LOGIC = grab('v136 fx + menu logic')
CALC = grab('v144 menu calc logic')
WIRE = grab('v136 travel killer wiring')
CSS = html[html.index('/* ==== v144 menu calc css ===='):html.index('/* ==== /v144 menu calc css ==== */')]
MODAL = html[html.index('<div id="menuFullModal" hidden>'):html.index('<!-- ==== /v142 🍽️ 메뉴 번역판 전체화면 ==== -->')]
AIBOX = html[html.index('<div id="aiMenuBox" hidden>'):html.index('<div id="aiLiveBox"')]

# =====================================================================
# ① 계산기 마크업
# =====================================================================
check('mk_tax', 'id="menuFullTax"' in MODAL and 'value="0"' in MODAL, '세금 % 입력칸 (기본 0)')
check('mk_tip', 'id="menuFullTip"' in MODAL, '팁 % 입력칸 (기본 0)')
check('mk_cur', 'id="menuFullCur"' in MODAL, '내 통화 선택 (select)')
check('mk_calc', 'id="menuFullCalc" hidden' in MODAL, '계산 상자 (값이 없으면 숨김)')
check('mk_sub', 'id="menuFullSubTx"' in MODAL, '소계·세금·팁 줄')
check('mk_total', 'id="menuFullTotalTx"' in MODAL, '첫째 줄 = 총 결제 금액(현지 통화)')
check('mk_home', 'id="menuFullHomeTx"' in MODAL, '둘째 줄 = 내 통화 환산')
check('mk_chips', 'id="mfcChips"' in MODAL, '세금·팁 빠른 칩 자리')
check('mk_calc_in_scroll', MODAL.index('menuFullCalc') < MODAL.index('id="menuFullBar"'),
      '아래 고정 줄 위 (v202: 스크롤 밖 하단 막대)')
check('mk_calc_outside_scroll', MODAL.index('id="menuFullScroll"') < MODAL.index('id="menuFullCalc"')
      < MODAL.index('id="menuFullBar"'), 'v202: 목록 스크롤 밖 — 품목을 가리지 않는다')
check('mk_opt_tx', 'id="menuFullOptTx" hidden' in MODAL, '옵션 현지어 문장 자리 (큰 창)')
check('mk_opt_tx_under_chips', MODAL.index('id="menuFullOpts"') < MODAL.index('id="menuFullOptTx"'),
      '옵션 칩 바로 아래')
check('mk_top_close', 'id="menuFullTopClose"' in MODAL, '위 헤더 ✕ 닫기')
check('mk_top_close_in_head', MODAL.index('id="menuFullHead"') < MODAL.index('id="menuFullTopClose"')
      < MODAL.index('id="menuFullScroll"'), '헤더 안 (스크롤과 상관없이 늘 보인다)')
check('mk_bottom_close_kept', 'id="menuFullCloseBtn"' in MODAL, '아래 고정 줄 ✕ 닫기도 그대로')
check('mk_small_opt_tx', 'id="aiMenuOptTx"' in AIBOX, '작은 상자에도 옵션 문장')
check('mk_small_calc', 'id="aiMenuCalc"' in AIBOX and 'id="aiMenuTotal"' in AIBOX
      and 'id="aiMenuHome"' in AIBOX, '작은 상자에도 같은 계산 두 줄')
check('mk_clear_btn', 'id="aiClearBtn" hidden' in html, '#aiModal 의 ✕ 사진·메뉴 지우기')
check('mk_clear_top', html.index('id="aiMenuOrderBtn"') < html.index('id="aiClearBtn"')
      < html.index('id="aiMenuBox"'), '메뉴판 버튼 바로 아래 (목록을 안 내려도 보인다)')

# =====================================================================
# ② CSS
# =====================================================================
check('css_calc_bar', '#menuFullCalc{position:relative;z-index:1;flex:0 0 auto' in CSS,
      'v202: 스크롤 밖 하단 막대 (예전에는 sticky 로 목록을 덮었다)')
check('css_calc_cap', 'max-height:42vh;overflow-y:auto' in CSS, '펼쳐도 화면 절반을 넘지 않는다')
check('css_order_sum', '#menuFullOrderSum{flex:0 0 auto;background:var(--card);border-top:1px solid var(--line)' in html,
      'v202: 주문 금액 줄 (➕ 추가 · 🧾 총액)')
check('css_total_20', '#menuFullTotalTx{margin-top:2px;font-size:20px;font-weight:900' in CSS,
      '총 결제 금액 20px 900')
check('css_home_17', '#menuFullHomeTx{margin-top:1px;font-size:17px;font-weight:900' in CSS,
      '내 통화 환산 17px 900 (눈에 띄는 초록)')
check('css_tax_input', '#menuFullTax,#menuFullTip{width:54px;min-height:38px' in CSS, '세금·팁 입력칸')
check('css_cur_sel', '#menuFullCur{flex:1 1 96px' in CSS, '내 통화 select')
check('css_chip', '#mfcChips button{min-height:32px' in CSS, '빠른 칩')
check('css_chip_on', '#mfcChips button.on{' in CSS, '고른 칩 강조')
check('css_opt_loc', '.mfoptLoc{font-size:19px;font-weight:900;line-height:1.45' in CSS,
      '현지어 문장 19px 900 · 줄 간격 넉넉')
check('css_opt_box', '#menuFullOptTx{display:block;margin:10px 0 2px;padding:10px 12px;border:1.5px solid #16a34a' in CSS,
      '옵션 문장 상자')
check('css_top_close', '#menuFullTopClose{flex:0 0 auto;min-height:44px' in CSS, '위 닫기 44px 터치')
check('css_top_close_color', 'border-radius:12px;background:var(--accent);color:#fff' in CSS,
      '위 닫기 = 눈에 띄는 색')
check('css_clear_btn', '#aiClearBtn{display:block;width:100%;min-height:44px' in CSS, '지우기 버튼 44px')
check('css_hidden_ok', '#menuFullCalc[hidden]{display:none}' in CSS and '#aiClearBtn[hidden]{display:none}' in CSS,
      '숨김 처리가 CSS 에도 있다')
check('css_lh_142', 'font-weight:900;line-height:1.42;' in html.split('#bigShowText{')[1][:300],
      '#bigShowText line-height 1.42 (성조 겹침)')

# =====================================================================
# ③ 소스 배선 (정적)
# =====================================================================
check('src_jb144', "try{ window.JB144 = JB144; }catch(e){}" in CALC, 'JB144 창구')
check('src_calc', 'function mcCalc(' in CALC and 'function mcTotalLine(' in CALC, 'mcCalc · mcTotalLine')
check('src_mcword', 'var MC_WORD = {' in CALC, '두 줄 문구 다국어')
check('src_homeline', 'function mcHomeLine(' in CALC and "return (String(ui) === 'ko' ? '원화 ' : 'KRW ')" in CALC,
      "'원화 약 xxxx원' 형태")
check('src_whole_cur', 'var MC_WHOLE = { THB:1, TWD:1' in CALC, '소수점 없는 통화는 원 단위')
check('src_opt_reuse', 'MENU_OPTS_L10N[L]' in CALC, 'v136 옵션 사전 재사용')
check('src_opt_fallback', "var tries = [lang, String(lang || '').split('-')[0], 'en', 'ko']" in CALC,
      '없는 언어는 en → ko 폴백')
check('src_price_dot', "raw = raw.replace(/(\\d)\\s*[.,]\\s*[-–—]/g, '$1');" in LOGIC,
      "`200.-` `120.-` 의 .- 를 떼고 숫자만")
check('src_price_two', 'var two = raw.match(/^\\s*([\\d.,]+)\\s*\\/\\s*[\\d.,]+/);' in LOGIC,
      '`200/250` 은 앞의 가격')
check('src_store', "'mc_tax_v1', MC_TIP_KEY = 'mc_tip_v1'" in WIRE, '세금·팁 % 기억')
check('src_cur_link', 'fxSetHome(c);' in WIRE and 'fxHomeCur()' in WIRE, 'v136 환율·통화와 같은 값')
check('src_live_calc', WIRE.count("if(typeof mcPaintCalc === 'function') mcPaintCalc();") >= 4,
      '체크·수량 변경 즉시 다시 계산 (큰 창·작은 상자)')
check('src_chip_click', 'function mcSetPct(' in WIRE and 'mcPaintChips();' in WIRE, '칩을 누르면 즉시')
check('src_input', "if(q('menuFullTax')) q('menuFullTax').addEventListener('input'" in WIRE,
      '직접 입력도 즉시')
check('src_opt_paint', 'function mcOptPaint(' in WIRE and "hd.textContent = " in WIRE, '옵션 문장 그리기')
check('src_opt_sync', 'if(typeof mcOptPaint === \'function\') mcOptPaint();' in WIRE,
      '칩을 켜면 문장도 바로')
check('src_top_close_wire', "q('menuFullTopClose').addEventListener('click', menuFullClose)" in WIRE,
      '위 닫기 → menuFullClose')
check('src_clear_wire', 'function aiClearAll(' in WIRE and "q('aiClearBtn').addEventListener('click', aiClearAll)" in WIRE,
      '지우기 버튼 → aiClearAll')
check('src_clear_paint', 'window.jbAiClearPaint = aiClearPaint' in WIRE
      and 'window.jbAiClearPaint' in html.split('function attachAiPhoto(file, src){')[1][:900],
      '사진이 붙으면 지우기 버튼이 보인다')
check('src_order_total', 'mcOrderLines(mcr, lang, ui)' in WIRE, '주문표 끝에 결제 금액 줄')
check('src_card_total', 'function mcCardLine(' in WIRE, '주문표 카드도 세금·팁 포함')
check('src_fit_multi', 'function bsFitMulti(' in WIRE and 'bsFitMulti(box, size)' in WIRE,
      '여러 줄이면 화면 높이에 맞춰 줄인다')
check('src_fit_floor', 'var BS_MIN_ORDER = 12;' in WIRE, '주문표는 더 작게까지')

# =====================================================================
# ④ 순수 계산 — quickjs 로 그대로
# =====================================================================
PURE = r'''
var r = {};
function t(k, v){ r[k] = v; }
var KRW = JB136.FX_FALLBACK;

/* 가격 표기 */
t('p200', JB136.fxParsePrice('200.-', 'THB'));
t('p120', JB136.fxParsePrice('120.-', 'THB'));
t('p70',  JB136.fxParsePrice('70.-', 'THB'));
t('pbaht', JB136.fxParsePrice('฿200.-', 'THB'));
t('pcomma', JB136.fxParsePrice('1,200.-', 'THB'));
t('ptwo', JB136.fxParsePrice('200/250', 'THB'));
t('pempty', JB136.fxParsePrice('', 'THB'));

/* 체크된 메뉴 · 기본 세금 0 · 팁 0 */
var items = [
  { native:'ต้มยำกุ้ง', ko:'똠얌꿍', price:'200.-', qty:1, sel:true },
  { native:'ผัดไทย', ko:'팟타이', price:'120.-', qty:1, sel:true },
  { native:'ข้าวผัด', ko:'카오팟', price:'90.-', qty:2, sel:false }
];
var base = { localCur:'THB', homeCur:'KRW', taxPct:0, tipPct:0, rates:KRW, ui:'ko' };
var c0 = JB144.mcCalc(items, base);
t('c0_ok', c0.ok);
t('c0_sub', c0.sub);
t('c0_total', c0.total);
t('c0_tax', c0.tax);
t('c0_tip', c0.tip);
t('c0_line', JB144.mcTotalLine(c0, 'ko'));
t('c0_home', c0.homeLine);
t('c0_cnt', c0.cnt);

/* 세금 7% · 팁 10% */
var c1 = JB144.mcCalc(items, { localCur:'THB', homeCur:'KRW', taxPct:7, tipPct:10, rates:KRW, ui:'ko' });
t('c1_sub', c1.sub);
t('c1_tax', c1.tax);
t('c1_tip', c1.tip);
t('c1_total', c1.total);
t('c1_line', JB144.mcTotalLine(c1, 'ko'));
t('c1_subline', JB144.mcSubLine(c1, 'ko'));
t('c1_home', c1.homeLine);

/* 수량을 바꾸면 다시 */
var items2 = [
  { native:'ต้มยำกุ้ง', ko:'똠얌꿍', price:'200.-', qty:3, sel:true }
];
t('qty_total', JB144.mcCalc(items2, base).total);

/* 내 통화 — USD · JPY · THB */
t('usd', JB144.mcCalc(items, { localCur:'THB', homeCur:'USD', taxPct:0, tipPct:0, rates:KRW, ui:'ko' }).homeLine);
t('jpy', JB144.mcCalc(items, { localCur:'THB', homeCur:'JPY', taxPct:0, tipPct:0, rates:KRW, ui:'ko' }).homeLine);
t('krw_en', JB144.mcCalc(items, { localCur:'THB', homeCur:'KRW', taxPct:0, tipPct:0, rates:KRW, ui:'en' }).homeLine);

/* 가격을 못 읽은 줄은 0원으로 치지 않고 센다 */
var items3 = [
  { native:'a', ko:'A', price:'200.-', qty:1, sel:true },
  { native:'b', ko:'B', price:'', qty:1, sel:true }
];
var c3 = JB144.mcCalc(items3, base);
t('skip_total', c3.total);
t('skip_n', c3.skipped);

/* 아무것도 체크 안 하면 계산하지 않는다 */
t('none_ok', JB144.mcCalc([{ native:'a', ko:'A', price:'200.-', qty:1, sel:false }], base).ok);

/* % 입력 정리 */
t('pct_blank', JB144.mcPct(''));
t('pct_dot', JB144.mcPct('7.5'));
t('pct_over', JB144.mcPct('250'));
t('pct_text', JB144.mcPct('세금'));

/* 옵션 → 현지어 문장 */
t('opt_th', JB144.mcOptList(['mild'], 'th'));
t('opt_th2', JB144.mcOptList(['mild', 'cilantro', 'ice', 'takeout'], 'th'));
t('opt_ja', JB144.mcOptList(['mild'], 'ja')[0].local);
t('opt_es', JB144.mcOptList(['mild'], 'es')[0].local);
t('opt_fr', JB144.mcOptList(['cilantro'], 'fr')[0].local);
t('opt_en', JB144.mcOptList(['ice'], 'en')[0].local);
t('opt_ko', JB144.mcOptList(['takeout'], 'ko')[0].local);
t('opt_unknown', JB144.mcOptList(['mild'], 'xx')[0].local);
t('opt_none', JB144.mcOptList([], 'th').length);
t('opt_zh', JB144.mcOptList(['mild'], 'zh')[0].local);
t('opt_vi', JB144.mcOptList(['mild'], 'vi')[0].local);
JSON.stringify(r);
'''

ctx = quickjs.Context()
ctx.eval(grab('v153 fast-ai'))          # v153: 사진·메뉴 상수(AI_MENU_MAX_TOKENS · aiPhotoResizeOpts)
ctx.eval(LOGIC)
ctx.eval(CALC)
pure = json.loads(ctx.eval(PURE))

check('p_200', pure['p200'] == {'cur': 'THB', 'amount': 200}, '200.- → 200')
check('p_120', pure['p120'] == {'cur': 'THB', 'amount': 120}, '120.- → 120')
check('p_70', pure['p70'] == {'cur': 'THB', 'amount': 70}, '70.- → 70')
check('p_baht', pure['pbaht'] == {'cur': 'THB', 'amount': 200}, '฿200.- → ฿200')
check('p_comma', pure['pcomma'] == {'cur': 'THB', 'amount': 1200}, '1,200.- → 1,200')
check('p_two', pure['ptwo']['amount'] == 200, '200/250 → 200 (%s)' % pure['ptwo'])
check('p_empty', pure['pempty'] is None, '빈 가격은 None')

check('c0_sub', pure['c0_sub'] == 320, '소계 320 (%s)' % pure['c0_sub'])
check('c0_total', pure['c0_total'] == 320, '총액 = 소계 (세금·팁 기본 0)')
check('c0_tax0', pure['c0_tax'] == 0 and pure['c0_tip'] == 0, '세금 0 · 팁 0')
check('c0_line', pure['c0_line'] == '총 결제 금액: ฿320', pure['c0_line'])
check('c0_home', pure['c0_home'] == '원화 약 12,800원', pure['c0_home'])
check('c0_cnt', pure['c0_cnt'] == 2, '체크한 2개만 (%s)' % pure['c0_cnt'])

check('c1_tax', abs(pure['c1_tax'] - 22) < 0.001, '세금 7%% = ฿22 (%s)' % pure['c1_tax'])
check('c1_tip', abs(pure['c1_tip'] - 32) < 0.001, '팁 10%% = ฿32 (%s)' % pure['c1_tip'])
check('c1_total', abs(pure['c1_total'] - 374) < 0.001, '총액 374 = 320 + 22 + 32 (%s)' % pure['c1_total'])
check('c1_line', pure['c1_line'] == '총 결제 금액: ฿374 (세금 7% · 팁 10% 포함)', pure['c1_line'])
check('c1_subline', pure['c1_subline'].startswith('소계 ฿320 · 세금 7% ฿22 · 팁 10% ฿32'), pure['c1_subline'])
check('c1_home', '원' in pure['c1_home'] and '14,960' in pure['c1_home'], pure['c1_home'])
check('qty', pure['qty_total'] == 600, '수량 3 이면 ฿600 (%s)' % pure['qty_total'])
check('usd_line', pure['usd'].startswith('USD ') and '9.14' in pure['usd'], pure['usd'])
check('jpy_line', pure['jpy'].startswith('JPY '), pure['jpy'])
check('krw_en', pure['krw_en'].startswith('KRW '), '영어 화면은 KRW 표기 (%s)' % pure['krw_en'])
check('skip_total', pure['skip_total'] == 200, '가격 못 읽은 줄은 빼고 (%s)' % pure['skip_total'])
check('skip_n', pure['skip_n'] == 1, '못 읽은 줄 수 1')
check('none_ok', pure['none_ok'] is False, '체크가 없으면 계산하지 않는다')
check('pct', pure['pct_blank'] == 0 and pure['pct_dot'] == 7.5 and pure['pct_over'] == 100
      and pure['pct_text'] == 0, '%% 입력 정리 (%s / %s / %s)' % (pure['pct_blank'], pure['pct_dot'], pure['pct_over']))

opt_th = pure['opt_th']
check('opt_th', isinstance(opt_th, list) and len(opt_th) == 1 and opt_th[0]['local'] == 'ไม่เผ็ด'
      and opt_th[0]['ko'] == '덜 맵게 해주세요', opt_th)
check('opt_th_all', [x['key'] for x in pure['opt_th2']] == ['mild', 'cilantro', 'ice', 'takeout'],
      '네 가지 옵션 모두 현지어')
check('opt_th_cil', pure['opt_th2'][1]['local'] == 'ไม่ใส่ผักชี', pure['opt_th2'][1]['local'])
check('opt_ja', pure['opt_ja'] == '辛くしないでください', pure['opt_ja'])
check('opt_es', 'picante' in pure['opt_es'], pure['opt_es'])
check('opt_fr', 'coriandre' in pure['opt_fr'], pure['opt_fr'])
check('opt_en', 'ice' in pure['opt_en'], pure['opt_en'])
check('opt_ko', pure['opt_ko'] == '포장해 주세요', pure['opt_ko'])
check('opt_unknown', pure['opt_unknown'] == 'not spicy, please',
      '모르는 언어는 영어로 (%s)' % pure['opt_unknown'])
check('opt_none', pure['opt_none'] == 0, '아무 옵션도 안 고르면 빈 목록')
check('opt_zh', pure['opt_zh'] == '不要太辣', pure['opt_zh'])
check('opt_vi', 'cay' in pure['opt_vi'], pure['opt_vi'])

# =====================================================================
# ⑤ 화면 동작 — quickjs 로 그대로 실행
# =====================================================================
HARNESS = r'''
/* ---------- 가짜 DOM ---------- */
var __els = {};
function mk(id){
  var e = {
    id: id, hidden: false, textContent: '', className: '', value: '', placeholder: '', title: '',
    style: {}, dataset: {}, options: [], children: [], attrs: {}, clicks: {},
    classList: {
      _s: {},
      add: function(c){ this._s[c] = 1; },
      remove: function(c){ delete this._s[c]; },
      contains: function(c){ return !!this._s[c]; }
    },
    setAttribute: function(k, v){ this.attrs[k] = String(v); },
    getAttribute: function(k){ return this.attrs[k]; },
    appendChild: function(c){ this.children.push(c); if(c.tag === 'option') this.options.push(c); return c; },
    addEventListener: function(t, fn){ (this.clicks[t] = this.clicks[t] || []).push(fn); },
    fire: function(t){ var l = this.clicks[t] || []; for(var i = 0; i < l.length; i++){ l[i].call(this, { target: this }); } },
    click: function(){ this.fire('click'); },
    scrollIntoView: function(){ this.scrolled = true; },
    focus: function(){}
  };
  var _html = '';
  Object.defineProperty(e, 'innerHTML', {
    get: function(){ return _html; },
    set: function(v){ _html = String(v); if(_html === '') e.children = []; }
  });
  __els[id] = e;
  return e;
}
var __made = 0;
var __body = mk('__body');
var document = {
  body: __body,
  getElementById: function(id){ return __els[id] || null; },
  createElement: function(tag){ __made++; var e = mk('__made' + __made); e.tag = tag; e.checked = false; return e; }
};
var __mo = null;
function MutationObserver(cb){ this.observe = function(){}; __mo = cb; }
var __winEvents = {};
var window = {
  innerWidth: 360, innerHeight: 640,
  addEventListener: function(t, fn){ (__winEvents[t] = __winEvents[t] || []).push(fn); }
};
var __timers = 0;
function setTimeout(fn, ms){ __timers++; try{ fn(); }catch(e){} return __timers; }
function clearTimeout(){}
var localStorage = {
  store: {},
  getItem: function(k){ return Object.prototype.hasOwnProperty.call(this.store, k) ? this.store[k] : null; },
  setItem: function(k, v){ this.store[k] = String(v); },
  removeItem: function(k){ delete this.store[k]; }
};
var navigator = { onLine: false, geolocation: { getCurrentPosition: function(){} } };
var fetch = function(){ return { then: function(){ return this; }, catch: function(){ return this; } }; };

/* ---------- 앱 바깥 변수·함수 흉내 ---------- */
var uiLang = 'ko', sl = 'ko', tl = 'th', lastForeign = 'th';
var last = { q:'', text:'', to:'th' };
var out = mk('out'); out.classList.add('empty');
var input = mk('input');
var toasts = [];
function toast(m){ toasts.push(String(m)); return String(m); }
function langLabel(c){ return ({ ko:'한국어', th:'태국어', en:'영어', ja:'일본어', zh:'중국어', vi:'베트남어' })[c] || c; }
function findLangCode(c){ return c; }
function effectiveForeign(){ return tl; }
function resolvedTarget(f){ return tl; }
var lockedListen = false, which = null;
function clearMicLock(){ lockedListen = false; }
function stopListen(){}
function stopDialog(){}
function startLockedListen(w){ lockedListen = true; which = w; }
function paintCleanSettings(){}
function aiHasKey(){ return true; }
function aiLocked(){ return false; }
function aiConnectOpen(){}
function aiShowSettings(){}
var aiPhotoB64 = '';
var __aiReply = '';
function callAiProvider(prompt, img, opts){
  var chain = {
    then: function(ok){ try{ ok(__aiReply); }catch(e){ __aiErr = e; } return chain; },
    catch: function(){ return chain; }
  };
  return chain;
}
function aiErrorText(e){ return 'err'; }
function langDisplayName(c, l){ return langLabel(c); }
function stopSpeak(){}
var __spoke = [];
function speakText(t, c){ __spoke.push(String(t) + '|' + String(c)); }

/* ---------- 화면 요소 ---------- */
var IDS = ['bigShowModal','bigShowStage','bigShowWrap','bigShowText','bigShowSrc','bigShowHint','bigShowBtn',
  'bigShowCloseBtn','bigLangRow','bigCtlRow','bigRotateBtn','bigSrcMicBtn','bigTgtMicBtn','micLockBtn','micLockBtn2',
  'fxBadge','setModal','setBtn','fxSection','fxTitle','fxHomeLab','fxLocalLab','fxHomeSel','fxLocalSel',
  'fxManualInput','fxManualSave','fxManualReset','fxRateNote',
  'aiModal','aiBtn','aiMainBox','aiResultBox','aiMenuOrderBtn','aiMenuBox','aiMenuHead','aiMenuList',
  'aiMenuOpts','aiMenuOptTx','aiMenuCalc','aiMenuSub','aiMenuTotal','aiMenuHome','aiMenuMakeBtn','aiMenuNote',
  'aiAlbumInput','aiAlbumBtn','aiCamInput','aiCamBtn','aiClearBtn','aiAns','aiThumb',
  'orderCardModal','orderCardCard','orderCardTitle','orderCardForeign','orderCardHome','orderCardTotal',
  'orderCardBigBtn','orderCardSpeakBtn','orderCardBackBtn','orderCardCloseBtn',
  'menuFullModal','menuFullHead','menuFullHeadTx','menuFullTitle','menuFullSub','menuFullCount','menuFullTopClose',
  'menuFullScroll','menuFullList','menuFullOpts','menuFullOptTx','menuFullNote','mfcRow1','mfcTaxLab','mfcTipLab',
  'menuFullTax','menuFullTip','menuFullCur','mfcChips','menuFullSubTx','menuFullTotalTx','menuFullHomeTx',
  'menuFullCalc','menuFullBar','menuFullOrderBtn','menuFullRetakeBtn','menuFullCloseBtn'];
for(var mi = 0; mi < IDS.length; mi++) mk(IDS[mi]);
__els['bigShowModal'].hidden = true;
__els['orderCardModal'].hidden = true;
__els['aiMenuBox'].hidden = true;
__els['aiModal'].hidden = false;
__els['setModal'].hidden = true;
__els['fxBadge'].hidden = true;
__els['menuFullModal'].hidden = true;
__els['menuFullCalc'].hidden = true;
__els['menuFullOptTx'].hidden = true;
__els['aiMenuOptTx'].hidden = true;
__els['aiMenuCalc'].hidden = true;
__els['aiClearBtn'].hidden = true;
__els['bigShowStage'].clientWidth = 360;
__els['bigShowStage'].clientHeight = 600;
Object.defineProperty(__els['bigShowText'], 'clientWidth', { get: function(){ return 340; } });
Object.defineProperty(__els['bigShowText'], 'clientHeight', { get: function(){ return 400; } });
var r = {};
function t(k, v){ r[k] = v; }
'''

TESTS = r'''
/* ==================== ① 메뉴를 읽으면 계산기도 같이 뜬다 ==================== */
aiPhotoB64 = 'AAA';
__aiReply = '```json\n[{"native":"ต้มยำกุ้ง","ko":"똠얌꿍","price":"200.-"},'
          + '{"native":"ผัดไทย","ko":"팟타이","price":"120.-"},'
          + '{"native":"ข้าวผัด","ko":"카오팟","price":"70.-"}]\n```';
v136MenuRun();
t('open', __els['menuFullModal'].hidden === false);
t('calc_on', __els['menuFullCalc'].hidden === false);
t('tax_default', __els['menuFullTax'].value);
t('tip_default', __els['menuFullTip'].value);
t('sub_line', __els['menuFullSubTx'].textContent);
t('total_line', __els['menuFullTotalTx'].textContent);
t('home_line', __els['menuFullHomeTx'].textContent);
t('small_total', __els['aiMenuTotal'].textContent);
t('small_home', __els['aiMenuHome'].textContent);
t('small_calc_on', __els['aiMenuCalc'].hidden === false);
t('chips', __els['mfcChips'].children.length);
t('cur_sel', __els['menuFullCur'].value);
t('cur_opts', __els['menuFullCur'].children.length);
t('opt_tx_off', __els['menuFullOptTx'].hidden === true);
t('clear_btn_on', __els['aiClearBtn'].hidden === false);

/* ==================== ② 체크·수량을 바꾸면 바로 다시 계산 ==================== */
var cb1 = __els['menuFullList'].children[1].children[0];
cb1.checked = true; cb1.fire('change');
t('sub_two', __els['menuFullSubTx'].textContent);
t('total_two', __els['menuFullTotalTx'].textContent);
t('home_two', __els['menuFullHomeTx'].textContent);
var plus = __els['menuFullList'].children[0].children[3].children[2];
plus.click();
t('total_qty', __els['menuFullTotalTx'].textContent);
t('home_qty', __els['menuFullHomeTx'].textContent);
__els['menuFullList'].children[0].children[3].children[0].click();
t('total_qty_back', __els['menuFullTotalTx'].textContent);

/* 작은 상자의 체크도 같은 값으로 */
var s_cb = __els['aiMenuList'].children[2].children[0];
s_cb.checked = true; s_cb.fire('change');
t('small_sync', __els['menuFullTotalTx'].textContent);

/* ==================== ③ 세금·팁 — 칩 · 직접 입력 · 기억 ==================== */
function chip(kind, val){
  var cs = __els['mfcChips'].children;
  for(var i = 0; i < cs.length; i++){
    if(cs[i].dataset && cs[i].dataset.mfcKind === kind && cs[i].dataset.mfcVal === val) return cs[i];
  }
  return null;
}
var tip10 = chip('tip', '10');
t('chip_found', !!tip10);
tip10.click();
t('tip_line', __els['menuFullTotalTx'].textContent);
t('tip_subline', __els['menuFullSubTx'].textContent);
t('tip_input', __els['menuFullTip'].value);
t('tip_stored', localStorage.getItem('mc_tip_v1'));
t('tip_chip_on', chip('tip', '10').className);
var tax7 = chip('tax', '7');
tax7.click();
t('tax_line', __els['menuFullTotalTx'].textContent);
t('tax_home', __els['menuFullHomeTx'].textContent);
t('tax_stored', localStorage.getItem('mc_tax_v1'));
var inp = __els['menuFullTax'];
inp.value = '5'; inp.fire('input');
t('typed_tax', __els['menuFullTotalTx'].textContent);
t('typed_stored', localStorage.getItem('mc_tax_v1'));
chip('tax', '0').click();
chip('tip', '0').click();
t('back_zero', __els['menuFullTotalTx'].textContent);
t('back_zero_inputs', __els['menuFullTax'].value + '/' + __els['menuFullTip'].value);

/* ==================== ④ 내 통화 — 바꾸면 둘째 줄이 바로 ==================== */
var sel = __els['menuFullCur'];
sel.value = 'USD'; sel.fire('change');
t('cur_usd', __els['menuFullHomeTx'].textContent);
t('cur_usd_small', __els['aiMenuHome'].textContent);
t('cur_stored', localStorage.getItem('fx_home_v1'));
t('cur_row_home', __els['menuFullList'].children[0].children[2].children[1].textContent);
sel.value = 'JPY'; sel.fire('change');
t('cur_jpy', __els['menuFullHomeTx'].textContent);
sel.value = 'KRW'; sel.fire('change');
t('cur_krw', __els['menuFullHomeTx'].textContent);

/* ==================== ⑤ 옵션 칩 → 현지어 문장이 바로 ==================== */
var opt0 = __els['menuFullOpts'].children[0];
opt0.click();
t('opt_box_on', __els['menuFullOptTx'].hidden === false);
t('opt_rows', __els['menuFullOptTx'].children.length);
t('opt_say', __els['menuFullOptTx'].children[0].textContent);
t('opt_local', __els['menuFullOptTx'].children[1].children[0].textContent);
t('opt_ko', __els['menuFullOptTx'].children[1].children[1].textContent);
t('small_opt_on', __els['aiMenuOptTx'].hidden === false);
t('small_opt_local', __els['aiMenuOptTx'].children[1].children[0].textContent);
__els['menuFullOpts'].children[1].click();
t('opt_rows2', __els['menuFullOptTx'].children.length);
t('opt_cil', __els['menuFullOptTx'].children[2].children[0].textContent);
t('opt_small_sync', __els['aiMenuOpts'].children[1].className);
__els['menuFullOpts'].children[2].click();
t('opt_three', __els['menuFullOptTx'].children.length);
opt0.click();
t('opt_off_back', __els['menuFullOptTx'].children.length);
for(var ok = 0; ok < __els['menuFullOpts'].children.length; ok++){
  var ob = __els['menuFullOpts'].children[ok];
  if(ob.className === 'on') ob.click();
}
t('opt_all_off_hidden', __els['menuFullOptTx'].hidden === true);

/* ==================== ⑥ 주문표 전체보기 — 메뉴마다 줄 · 옵션 · 총액 ==================== */
__els['menuFullOpts'].children[0].click();
__els['menuFullOpts'].children[1].click();
chip('tax', '7').click();
chip('tip', '10').click();
var __font_before = __els['bigShowText'].style.fontSize;
__els['menuFullOrderBtn'].click();
t('order_open', __els['bigShowModal'].hidden === false);
var ord = __els['bigShowText'].textContent;
t('order_text', ord);
t('order_lines', ord.split('\n').length);
t('order_each_line', ord.indexOf('\n• ต้มยำกุ้ง') >= 0 && ord.indexOf('\n• ผัดไทย') >= 0);
t('order_one_line_only', ord.indexOf('• ต้มยำกุ้ง •') < 0);
t('order_opt', ord.indexOf('ไม่เผ็ด') >= 0 && ord.indexOf('ไม่ใส่ผักชี') >= 0);
t('order_total_line', ord.split('\n')[ord.split('\n').length - 1]);
t('order_home_total', __els['bigShowSrc'].textContent);
t('order_font', __els['bigShowText'].style.fontSize);
t('order_font_not_bigger', parseFloat(__els['bigShowText'].style.fontSize) <= parseFloat(__font_before || 64));

/* ==================== ⑦ 여러 줄이면 화면 높이에 맞춰 줄인다 ==================== */
__els['bigShowCloseBtn'].click();
Object.defineProperty(__els['bigShowText'], 'scrollHeight', { get: function(){ return 100000; }, configurable: true });
__els['menuFullOrderBtn'].click();
t('fit_small', parseFloat(__els['bigShowText'].style.fontSize));
delete __els['bigShowText'].scrollHeight;
__els['bigShowCloseBtn'].click();

/* ==================== ⑧ 닫기 두 곳 ==================== */
t('top_close_visible', __els['menuFullTopClose'].textContent);
__els['menuFullTopClose'].click();
t('top_close_works', __els['menuFullModal'].hidden === true);
t('top_close_body', document.body.classList.contains('menuFullOpen') === false);
t('top_close_ai', __els['aiModal'].hidden === false);
t('top_close_keeps', __els['aiMenuList'].children.length);
__els['menuFullOrderBtn'].click();          /* 계산기 다시 열기용 아님 — 그냥 창 상태 확인 */
__els['bigShowCloseBtn'].click();
t('bottom_close_still', __els['menuFullCloseBtn'].textContent);

/* ==================== ⑨ ✕ 사진·메뉴 지우기 ==================== */
t('clear_on', __els['aiClearBtn'].hidden === false);
t('clear_label', __els['aiClearBtn'].textContent);
__els['aiClearBtn'].click();
t('clear_photo', aiPhotoB64);
t('clear_items', __els['aiMenuList'].children.length);
t('clear_box', __els['aiMenuBox'].hidden === true);
t('clear_thumb', __els['aiThumb'].hidden === true);
t('clear_modal', __els['menuFullModal'].hidden === true);
t('clear_calc', __els['menuFullCalc'].hidden === true);
t('clear_btn_off', __els['aiClearBtn'].hidden === true);
t('clear_toast', toasts.length ? toasts[toasts.length - 1] : '');

/* ==================== ⑩ 다시 찍으면 처음부터 (세금·팁 %는 기억) ==================== */
__aiReply = '[{"native":"ส้มตำ","ko":"솜땀","price":"70.-"}]';
aiPhotoB64 = 'BBB';
v136MenuRun();
t('again_total', __els['menuFullTotalTx'].textContent);
t('again_tax_kept', __els['menuFullTax'].value);
t('again_calc_on', __els['menuFullCalc'].hidden === false);
'''

ctx2 = quickjs.Context()
ctx2.eval(grab('v153 fast-ai'))          # v153: 사진·메뉴 상수(AI_MENU_MAX_TOKENS · aiPhotoResizeOpts)
ctx2.eval(HARNESS)
ctx2.eval(LOGIC)
ctx2.eval(CALC)
ctx2.eval(WIRE)
ctx2.eval(TESTS)
res = json.loads(ctx2.eval('JSON.stringify(r)'))

check('run_open', res['open'] is True, '메뉴를 읽으면 전체화면 창이 열린다')
check('run_calc_on', res['calc_on'] is True, '계산기도 같이 뜬다')
check('run_tax0', str(res['tax_default']) == '0', '세금 기본값 %r' % res['tax_default'])
check('run_tip0', str(res['tip_default']) == '0', '팁 기본값 %r' % res['tip_default'])
check('run_sub', res['sub_line'] == '소계 ฿200', res['sub_line'])
check('run_total', res['total_line'] == '총 결제 금액: ฿200', res['total_line'])
check('run_home', res['home_line'] == '원화 약 8,000원', res['home_line'])
check('run_small_total', res['small_total'] == res['total_line'], '작은 상자도 같은 금액')
check('run_small_home', res['small_home'] == res['home_line'], '작은 상자도 같은 환산')
check('run_chips', res['chips'] >= 8, '세금·팁 칩 %s개 (0 포함)' % res['chips'])
check('run_cur', res['cur_sel'] == 'KRW', '내 통화 기본 = 원화 (%s)' % res['cur_sel'])
check('run_cur_opts', res['cur_opts'] > 50, '통화 목록 %s개' % res['cur_opts'])
check('run_opt_off', res['opt_tx_off'] is True, '옵션을 안 고르면 문장 자리는 접혀 있다')
check('run_clear_on', res['clear_btn_on'] is True, '사진·메뉴가 있으면 지우기 버튼이 보인다')

check('run_sub2', res['sub_two'] == '소계 ฿320', '체크를 더하면 소계 %s' % res['sub_two'])
check('run_total2', res['total_two'] == '총 결제 금액: ฿320', res['total_two'])
check('run_home2', res['home_two'] == '원화 약 12,800원', res['home_two'])
check('run_qty', res['total_qty'] == '총 결제 금액: ฿520', '수량 + 면 바로 다시 (%s)' % res['total_qty'])
check('run_qty_home', res['home_qty'] == '원화 약 20,800원', res['home_qty'])
check('run_qty_back', res['total_qty_back'] == '총 결제 금액: ฿320', res['total_qty_back'])
check('run_small_sync', res['small_sync'] == '총 결제 금액: ฿390', '작은 상자 체크도 같은 값 (%s)' % res['small_sync'])

check('run_chip', res['chip_found'] is True, '팁 10% 칩이 있다')
check('run_tip_line', '팁 10% 포함' in (res['tip_line'] or ''), res['tip_line'])
check('run_tip_sub', '팁 10% ฿39' in (res['tip_subline'] or ''), res['tip_subline'])
check('run_tip_input', str(res['tip_input']) == '10', '입력칸도 10 (%r)' % res['tip_input'])
check('run_tip_store', str(res['tip_stored']) == '10', '기억해 둔다 (%r)' % res['tip_stored'])
check('run_tip_chip_on', res['tip_chip_on'] == 'on', '고른 칩 강조')
check('run_tax_line', '세금 7% · 팁 10% 포함' in (res['tax_line'] or ''), res['tax_line'])
check('run_tax_home', '원' in (res['tax_home'] or ''), res['tax_home'])
check('run_tax_store', str(res['tax_stored']) == '7', '세금 7%% 기억 (%r)' % res['tax_stored'])
check('run_typed', '세금 5%' in (res['typed_tax'] or ''), '직접 입력 5%% (%s)' % res['typed_tax'])
check('run_typed_store', str(res['typed_stored']) == '5', '직접 입력도 기억')
check('run_back_zero', res['back_zero'] == '총 결제 금액: ฿390', '0%% 칩으로 되돌리기 (%s)' % res['back_zero'])
check('run_back_zero_inputs', res['back_zero_inputs'] == '0/0', '입력칸도 0/0')

check('run_usd', (res['cur_usd'] or '').startswith('USD '), res['cur_usd'])
check('run_usd_small', res['cur_usd_small'] == res['cur_usd'], '작은 상자도 같이')
check('run_cur_store', res['cur_stored'] == 'USD', 'v136 모국 통화와 같은 값 (fx_home_v1)')
check('run_row_home', (res['cur_row_home'] or '').startswith('약') or 'USD' in (res['cur_row_home'] or ''),
      '줄마다 붙은 어림값도 새 통화 (%s)' % res['cur_row_home'])
check('run_jpy', (res['cur_jpy'] or '').startswith('JPY '), res['cur_jpy'])
check('run_krw_back', (res['cur_krw'] or '').startswith('원화 '), res['cur_krw'])

check('run_opt_on', res['opt_box_on'] is True, '옵션을 누르면 문장이 바로 뜬다')
check('run_opt_rows', res['opt_rows'] == 2, '제목 + 문장 한 줄 (%s)' % res['opt_rows'])
check('run_opt_say', res['opt_say'] == '이렇게 말하세요', res['opt_say'])
check('run_opt_local', res['opt_local'] == 'ไม่เผ็ด', '태국어 문장 (%s)' % res['opt_local'])
check('run_opt_ko', res['opt_ko'] == '(덜 맵게 해주세요)', res['opt_ko'])
check('run_opt_small', res['small_opt_on'] is True and res['small_opt_local'] == 'ไม่เผ็ด',
      '작은 상자에도 같은 문장')
check('run_opt_two', res['opt_rows2'] == 3, '두 개 고르면 두 줄 (%s)' % res['opt_rows2'])
check('run_opt_cil', res['opt_cil'] == 'ไม่ใส่ผักชี', res['opt_cil'])
check('run_opt_sync', res['opt_small_sync'] == 'on', '작은 상자 칩도 같이 켜진다')
check('run_opt_three', res['opt_three'] == 4, '세 개면 네 줄')
check('run_opt_off', res['opt_off_back'] == 3, '하나 끄면 한 줄 줄어든다')
check('run_opt_all_off', res['opt_all_off_hidden'] is True, '다 끄면 문장 자리가 접힌다')

ord = res['order_text'] or ''
check('run_order_open', res['order_open'] is True, '📋 주문표 크게 보기 → 전체화면')
check('run_order_lines', res['order_lines'] >= 6, '줄바꿈으로 정리 (%s줄)' % res['order_lines'])
check('run_order_each', res['order_each_line'] is True, '메뉴마다 한 줄 (현지어 × 수량)')
check('run_order_not_one_line', res['order_one_line_only'] is True, '한 줄로 뭉치지 않는다')
check('run_order_opt', res['order_opt'] is True, '옵션 현지어 문장도 함께')
check('run_order_total', 'ยอดที่ต้องจ่าย' in (res['order_total_line'] or '')
      and '฿' in (res['order_total_line'] or ''), res['order_total_line'])
check('run_order_total_tax', ('ภาษี 7%' in (res['order_total_line'] or '')
      and 'ทิป 10%' in (res['order_total_line'] or '')), '세금·팁도 현지어로')
check('run_order_home', '합계' not in (res['order_home_total'] or '') and '฿' in (res['order_home_total'] or '')
      and '원' in (res['order_home_total'] or ''), res['order_home_total'])
check('run_order_font', bool(res['order_font']) and res['order_font'].endswith('px'), res['order_font'])
check('run_fit_small', res['fit_small'] is not None and float(res['fit_small']) < 30,
      '넘치면 줄인다 (%s)' % res['fit_small'])

check('run_top_label', '✕' in (res['top_close_visible'] or ''), res['top_close_visible'])
check('run_top_close', res['top_close_works'] is True, '위 ✕ 로 닫힌다')
check('run_top_body', res['top_close_body'] is True, 'body 클래스도 정리')
check('run_top_ai', res['top_close_ai'] is True, '여행 비서로 돌아온다')
check('run_top_keeps', res['top_close_keeps'] == 3, '닫아도 읽은 메뉴는 남아 있다')
check('run_bottom_label', '✕' in (res['bottom_close_still'] or ''), '아래 ✕ 도 그대로')

check('run_clear_label', '지우기' in (res['clear_label'] or ''), res['clear_label'])
check('run_clear_photo', res['clear_photo'] == '', '사진을 비운다')
check('run_clear_items', res['clear_items'] == 0, '메뉴 체크리스트를 비운다')
check('run_clear_box', res['clear_box'] is True, '메뉴 상자를 닫는다')
check('run_clear_thumb', res['clear_thumb'] is True, '사진 미리보기를 숨긴다')
check('run_clear_modal', res['clear_modal'] is True, '전체화면 메뉴판도 닫는다')
check('run_clear_calc', res['clear_calc'] is True, '계산기도 숨긴다')
check('run_clear_off', res['clear_btn_off'] is True, '지울 것이 없으면 버튼도 숨는다')
check('run_clear_toast', '지웠어요' in (res['clear_toast'] or ''), res['clear_toast'])
check('run_again', res['again_total'] == '총 결제 금액: ฿82 (세금 7% · 팁 10% 포함)',
      '다시 찍으면 새 메뉴로 다시 계산 (%s)' % res['again_total'])
check('run_again_tax', str(res['again_tax_kept']) == '7', '세금·팁 %% 는 기억한 값 그대로 (%r)' % res['again_tax_kept'])
check('run_again_on', res['again_calc_on'] is True, '새 메뉴도 계산기가 바로')

# =====================================================================
# ⑥ 버전 · 파일 동일 · 문법
# =====================================================================
check('ver_code', 'versionCode = 184' in gradle, 'versionCode 144')
check('ver_name', 'versionName = "1.8.4"' in gradle, 'versionName 1.4.4')
check('ver_footer', 'June bee Version 1.8.4' in html, '하단 June bee Version 1.5.0')

blocks = re.findall(r'<script(?:\s[^>]*)?>(.*?)</script>', html, re.S)
bad = []
for i, b in enumerate(blocks):
    try:
        esprima.parseScript(b)
    except Exception as ex:                       # noqa: BLE001
        bad.append('block%d: %s' % (i, ex))
check('esprima', not bad, ('%d 블록 문법 통과' % len(blocks)) if not bad else '; '.join(bad))

sha_root = hashlib.sha256(open(path, 'rb').read()).hexdigest()
sha_asset = hashlib.sha256(open(ASSETS, 'rb').read()).hexdigest()
check('assets_same', sha_root == sha_asset, '%s / %s' % (sha_root[:16], sha_asset[:16]))

print()
print('index.html sha256 :', sha_root)
if fails:
    print('실패 %d / %d' % (len(fails), checks[0]))
    for f in fails:
        print('  -', f)
    sys.exit(1)
print('모두 통과 (%d개)' % checks[0])
