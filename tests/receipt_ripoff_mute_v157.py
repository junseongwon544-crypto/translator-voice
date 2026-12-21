# -*- coding: utf-8 -*-
"""v157 검사 — 🧾 영수증 품목 정리 · 💸 바가지 판독기 · ☑️ 지출 선택삭제 · 🔇 창 닫으면 읽기 중단.

준 요청(2026-12-16)
  ① "영수증 사진 찍기로 사진 찍으면 이것도 메뉴사진찍기처럼 금액이랑 품목 자동 번역해서
      메뉴처럼 자동 정리되면 좋겠어."
     · 영수증 AI 프롬프트가 [EXPENSE: …] 줄에 이어 [ITEM: 원문 | 번역 | 금액 | OK/HIGH/RIPOFF | 보통 가격] 줄을 받는다
     · 확인 카드(#aiReceiptBox)에 체크 가능한 품목 리스트(원문 · 한국어 · 현지 금액 · 원화 환산 · 바가지 배지)
     · 체크한 품목 합계가 금액 칸·품목 요약에 바로 들어가고, 그대로 💾 지출 장부에 합산 저장
     · [EXPENSE: …] 한 줄만 오는 예전 답은 v152 그대로 동작한다 (손으로 적어 저장)
  ② "바가지인지 아닌지 알 수 있게 하는 방법이 있을까?"
     · 메뉴판 [MENU] 줄의 4·5번째 칸(OK/HIGH/RIPOFF | 보통 가격)을 읽어
       🔴 바가지 주의 (보통 …) / 🟡 약간 비쌈 / 🟢 배지를 붙인다
     · 여행 비서에 💸 바가지 판독기 버튼 → 전용 창(#ripoffModal)에서 사진·앨범·글로 묻고
       🟢 적정 / 🟡 약간 비쌈 / 🔴 바가지 주의 중 하나로 2~3줄 즉답 + 읽어 주기
  ③ "지출 합산으로 들어가면 맨 위에 선택 지우기 모두 지우기 추가 해줘"
     · #jbLedgerActions = ☑️ 선택 지우기 | 🗑️ 모두 지우기 · 항목 왼쪽 체크박스
     · 고른 것만 지우고, 아무 것도 안 골랐으면 안내만 · 모두 지우기는 확인 뒤 장부를 비운다
  ④ "사진 앨범 라이브 설명 중에 뒤로가기나 창을 닫거나 다른 어플로 전환하면 설명이 중단되게"
     · 사진·라이브·메뉴판·여행 비서·바가지 판독기를 닫는 모든 길에서 v157MuteSpeech() → stopSpeak()
     · visibilitychange(hidden) · pagehide · blur · onPause 에서도 같다
     · 창을 닫은 뒤 늦게 온 AI 답은 화면에만 남기고 읽지 않는다 (v157SpeakGen)

  python3 tests/receipt_ripoff_mute_v157.py [index.html 경로]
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
gradle = open(os.path.join(ROOT, 'android', 'app', 'build.gradle.kts'), encoding='utf-8').read()
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets', 'index.html')
KOTLIN = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon',
                      'translatorvoice', 'MainActivity.kt')
kotlin = open(KOTLIN, encoding='utf-8').read()

fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-28s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-28s %s' % (name, detail))


def block(a, b, start=0):
    i = html.find(a, start)
    if i < 0:
        return ''
    j = html.find(b, i)
    if j < 0:
        return ''
    return html[i:j + len(b)]


def func_src(src, name):
    i = src.find('function ' + name + '(')
    if i < 0:
        raise SystemExit('function 없음: ' + name)
    k = src.find('{', i)
    depth, j, in_str = 0, k, None
    while j < len(src):
        c = src[j]
        if in_str:
            if c == '\\':
                j += 2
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
                return src[i:j + 1]
        j += 1
    raise SystemExit('unbalanced: ' + name)


CSS = block('<style>', '</style>')
LEDGER = block('/* ==== v152 trip ledger', '/* ==== /v152 trip ledger ==== */')
RIPOFF = block('/* ==== v157 💸 바가지 판독기', '/* ==== /v157 💸 바가지 판독기 ==== */')
MUTE = block('/* ==== v157 mute on leave', '/* ==== /v157 mute on leave ==== */')
AI_MODAL_MK = block('<div id="aiTripBtns">', '<div id="aiLiveBox"')
LEDGER_MK = block('<div id="ledgerModal" hidden>', '<!-- ==== /v152 🧾 지출 합산 ==== -->')
RIPOFF_MK = block('<div id="ripoffModal" hidden>', '<!-- ==== /v157 💸 바가지 판독기 ==== -->')
BAG = func_src(html, 'v157BagFlag') + '\n' + func_src(html, 'v157BagText') + '\n' + func_src(html, 'v157BagClass')
PARSE_ITEMS = func_src(html, 'v157ReceiptParseItems')
PROMPT = func_src(html, 'v152ReceiptPrompt')

print('v157 검사 —', path)

# ======================================================================
# ① 영수증 품목별 자동 번역 — 파싱 · 체크 리스트 · 장부 저장
# ======================================================================
print('\n[① 영수증 품목 정리]')
check('src_prompt_item_line', '[ITEM: name exactly as printed | short meaning in ' in PROMPT,
      '영수증 프롬프트가 품목 줄을 시킨다')
check('src_prompt_item_flag', 'OK, HIGH or RIPOFF' in html and 'the usual local price for it' in html,
      '품목마다 바가지 판정 · 보통 가격')
check('src_prompt_total_kept', 'final total actually paid' in PROMPT, '총액은 그대로 (v152 회귀)')
check('mk_item_wrap', 'id="aircItemsWrap"' in html and 'id="aircItemList"' in html and 'id="aircItemSum"' in html,
      '#aiReceiptBox 안 체크 리스트')
check('src_parse_fn', 'function v157ReceiptParseItems(' in LEDGER and '\\[\\s*ITEM\\s*:' in LEDGER,
      '[ITEM: …] 줄 파서')
check('src_paint_badge', "v157BagText(it.flag, it.typical)" in LEDGER, '품목마다 바가지 배지')
check('src_paint_home', '≈ ' in LEDGER and 'jbTripHomeOf(it.price, cur)' in LEDGER, '원화 환산도 붙인다')
check('src_run_items', 'v157ReceiptSet(items157, e && e.amount);' in LEDGER, '읽은 뒤 품목 리스트로 넘긴다')
check('src_export_items', 'receiptItems: v157ReceiptSet' in LEDGER, 'window.jbTripLedger 에도 내놓는다')
check('css_item_row', '.aircitemrow{' in CSS and '.aircitemk{' in CSS and '.bagbadge{' in CSS,
      '줄·체크박스·배지 모양')

HARNESS = r'''
/* ==== v164 시험 도우미 — 이 시험은 화면 언어 사전(V160_T)을 넣지 않는다.
   실제 코드와 같은 폴백으로 한국어 기본값을 그대로 돌려준다 (v160T 가 있으면 그걸 쓴다) ==== */
function v164T(k, d){ try{ if(typeof v160T === 'function') return v160T(k, d); }catch(e){} return (d == null) ? String(k) : d; }
function v164F(k, v, d){ try{ if(typeof v160F === 'function') return v160F(k, v, d); }catch(e){} return (d == null) ? String(k) : d; }
function v164Online(){ return true; }
function v164OfflineText(){ return v164T('netOffline', '인터넷 연결을 확인해 주세요'); }
function v164OfflineToast(){ return v164OfflineText(); }

var __store = {};
var localStorage = {
  getItem: function(k){ return Object.prototype.hasOwnProperty.call(__store, k) ? __store[k] : null; },
  setItem: function(k, v){ __store[k] = String(v); },
  removeItem: function(k){ delete __store[k]; }
};
var toasts = [];
function toast(m){ toasts.push(String(m)); return String(m); }
var uiLang = 'ko';
var window = {
  jbFx: {
    home: function(){ return 'KRW'; },
    local: function(){ return 'THB'; },
    rates: function(){ return { THB: 38 }; },
    manual: function(){ return 0; }
  },
  JB136: {
    fxConvert: function(a, from, to, rates, manual){
      if(String(from).toUpperCase() === String(to).toUpperCase()) return { amount: a, rate: 1 };
      if(String(from).toUpperCase() === 'THB' && String(to).toUpperCase() === 'KRW') return { amount: a * 38.2, rate: 38.2 };
      return null;
    },
    fxAmtLabel: function(a, c){ return String(c || '') + ' ' + (Math.round(a * 100) / 100); }
  }
};
function el(id){
  var e = { id:id, hidden:false, value:'', textContent:'', title:'', children:[], _ev:{},
            className:'', src:'', checked:false, type:'' };
  e.classList = { add:function(){}, remove:function(){}, contains:function(){ return false; }, toggle:function(){} };
  e.addEventListener = function(ev, fn){ (e._ev[ev] = e._ev[ev] || []).push(fn); };
  e.appendChild = function(c){ e.children.push(c); return c; };
  Object.defineProperty(e, 'innerHTML', {
    get: function(){ return ''; },
    set: function(v){ e.children.length = 0; }
  });
  e.click = function(){ var l = e._ev.click || []; for(var i = 0; i < l.length; i++) l[i](); };
  return e;
}
var __els = {};
function $(id){ if(!__els[id]) __els[id] = el(id); return __els[id]; }
var document = {
  createElement: function(t){ var e = el(''); e.tag = t; return e; },
  createTextNode: function(t){ return { nodeType: 3, text: String(t) }; },
  body: { classList: { add: function(){}, remove: function(){}, contains: function(){ return false; } } }
};
var aiPhotoB64 = 'AAAA';
function aiHasKey(){ return true; }
function aiLocked(){ return false; }
function aiConnectOpen(){}
function aiShowSettings(){}
function aiRingShow(){}
function aiRingDone(){}
function aiRingHide(){}
function aiErrorText(err){ return String((err && err.message) || err || ''); }
function langDisplayName(c, d){ return 'Korean'; }
function callAiProvider(p, img, o){ __calls.push({ p: p, img: img, o: o }); return { then: function(){ return this; }, catch: function(){ return this; } }; }
var __calls = [];
function confirm(){ return true; }
var r = {};
function t(k, v){ r[k] = v; }
'''

JS1 = '\n'.join([
    HARNESS,
    BAG,
    LEDGER,
    r'''
var RAW = '여기 영수증이에요\n[EXPENSE: 세븐일레븐 | THB | 160 | 물·과자]\n'
        + '[ITEM: น้ำดื่ม | 생수 | 20 | OK | 15~25]\n'
        + '[ITEM: มันฝรั่งทอด | 감자칩 | 40 | RIPOFF | 20~30]\n'
        + '[ITEM: ชาเขียว | 녹차 | 100 | HIGH | 40~60]';
var items = v157ReceiptParseItems(RAW);
t('n', items.length);
t('first_native', items.length ? items[0].native : '');
t('first_ko', items.length ? items[0].ko : '');
t('first_price', items.length ? items[0].price : 0);
t('first_flag', items.length ? items[0].flag : '');
t('first_typ', items.length ? items[0].typical : '');
t('second_flag', items.length > 1 ? items[1].flag : '');
t('third_flag', items.length > 2 ? items[2].flag : '');
t('sel_default', items.length ? items[0].sel : null);
t('expense', (function(){ var e = v152ParseExpense(RAW); return e ? (e.shop + '/' + e.cur + '/' + e.amount) : ''; })());

/* ---- 확인 카드에 품목 리스트가 깔린다 ---- */
var shown = v152ReceiptShow(v152ParseExpense(RAW));
v157ReceiptSet(items, 160);
t('show_ret', shown);
t('wrap_hidden', $('aircItemsWrap').hidden);
t('rows', $('aircItemList').children.length);
t('amt_all', $('aircAmt').value);
t('items_all', $('aircItems').value);
t('sum_text', $('aircItemSum').textContent);
t('home_line', $('aircHome').textContent);

/* ---- 줄 모양: 체크박스 · 원문 · 한국어 · 현지 금액 · 배지 ---- */
var row1 = $('aircItemList').children[1] || el('');
t('row_cls', row1.className);
t('row_kids', row1.children.length);
t('row_cb_cls', row1.children[0] ? row1.children[0].className : '');
t('row_cb_on', row1.children[0] ? row1.children[0].checked : null);
t('row_ko', row1.children[1] ? row1.children[1].children[1].textContent : '');
t('row_loc', row1.children[2] ? row1.children[2].children[0].textContent : '');
t('row_badge', row1.children[3] ? row1.children[3].textContent : '');
t('row_badge_cls', row1.children[3] ? row1.children[3].className : '');

/* ---- 체크를 풀면 그 품목은 합계에서 빠진다 ---- */
var cb2 = row1.children[0];
cb2.checked = false;
cb2._ev.change[0].call(cb2);
t('amt_after_uncheck', $('aircAmt').value);
t('items_after_uncheck', $('aircItems').value);
t('sum_after_uncheck', $('aircItemSum').textContent);

/* ---- 모두 풀면 영수증 총액으로 돌아간다 ---- */
for(var i = 0; i < v157ReceiptItems.length; i++) v157ReceiptItems[i].sel = false;
v157ReceiptPaint();
t('amt_none', $('aircAmt').value);
t('sum_none', $('aircItemSum').textContent);

/* ---- 다시 모두 체크하고 저장 ---- */
for(var j = 0; j < v157ReceiptItems.length; j++) v157ReceiptItems[j].sel = true;
v157ReceiptPaint();
$('aircDate').value = '2026-12-16';
var saved = v152ReceiptSave();
var list = jbTripLoad();
t('save_ok', saved);
t('save_amount', list.length ? list[list.length - 1].amount : 0);
t('save_items', list.length ? list[list.length - 1].items : '');
t('save_shop', list.length ? list[list.length - 1].shop : '');
t('save_box_hidden', $('aiReceiptBox').hidden);
t('reset_wrap_hidden', $('aircItemsWrap').hidden);

/* ---- 예전 답(=[EXPENSE] 한 줄)만 와도 그대로 저장된다 ---- */
var oldOnly = v157ReceiptParseItems('[EXPENSE: อเมซอน | THB | 125 | กาแฟ]');
t('old_items', oldOnly.length);
v152ReceiptShow({ shop:'อเมซอน', cur:'THB', amount:125, items:'커피' });
v157ReceiptSet([], 0);
t('old_wrap', $('aircItemsWrap').hidden);
t('old_amt', $('aircAmt').value);
var saved2 = v152ReceiptSave();
var list2 = jbTripLoad();
t('old_save', saved2);
t('old_save_amount', list2.length ? list2[list2.length - 1].amount : 0);

JSON.stringify(r);
''',
])
res = json.loads(quickjs.Context().eval(JS1))

check('run_parse_n', res['n'] == 3, '품목 3줄 (%s)' % res['n'])
check('run_parse_first', res['first_native'] == 'น้ำดื่ม' and res['first_ko'] == '생수' and res['first_price'] == 20,
      '원문·번역·금액 (%s / %s / %s)' % (res['first_native'], res['first_ko'], res['first_price']))
check('run_parse_flags', res['first_flag'] == 'OK' and res['second_flag'] == 'RIPOFF' and res['third_flag'] == 'HIGH',
      'OK / RIPOFF / HIGH (%s / %s / %s)' % (res['first_flag'], res['second_flag'], res['third_flag']))
check('run_parse_typ', res['first_typ'] == '15~25', '[ITEM] 5번째 칸 = 보통 가격 (%s)' % res['first_typ'])
check('run_sel_default', res['sel_default'] is True, '처음엔 모두 체크')
check('run_expense_kept', res['expense'] == '세븐일레븐/THB/160', '[EXPENSE] 도 그대로 읽는다 (%s)' % res['expense'])
check('run_show', res['show_ret'] is True and res['wrap_hidden'] is False, '확인 카드에 리스트가 열린다')
check('run_rows', res['rows'] == 3, '줄 3개 (%s)' % res['rows'])
check('run_amt_all', str(res['amt_all']) == '160', '체크된 품목 합계 20+40+100 = %s' % res['amt_all'])
check('run_items_all', res['items_all'] == '생수, 감자칩, 녹차', '품목 요약 (%s)' % res['items_all'])
check('run_sum_text', '3개 체크' in res['sum_text'] and 'THB 160' in res['sum_text'] and 'KRW' in res['sum_text'],
      '합계 줄 (%s)' % res['sum_text'])
check('run_home_line', '내 통화' in res['home_line'], '내 통화 환산 (%s)' % res['home_line'])
check('run_row_shape', res['row_cls'] == 'aircitemrow' and res['row_kids'] == 4 and res['row_cb_cls'] == 'aircitemk',
      '줄 = 체크 · 글 · 금액 · 배지 (%s / %s)' % (res['row_cls'], res['row_kids']))
check('run_row_ko', res['row_ko'] == '감자칩', '한국어 이름 (%s)' % res['row_ko'])
check('run_row_loc', res['row_loc'] == 'THB 40', '현지 금액 (%s)' % res['row_loc'])
check('run_row_badge', res['row_badge'] == '🔴 바가지 주의 (보통 20~30)', '바가지 배지 (%s)' % res['row_badge'])
check('run_row_badge_cls', res['row_badge_cls'] == 'bagbadge bagrip', '빨간 배지 (%s)' % res['row_badge_cls'])
check('run_uncheck', str(res['amt_after_uncheck']) == '120', '체크 푼 40 은 빠진다 (%s)' % res['amt_after_uncheck'])
check('run_uncheck_items', res['items_after_uncheck'] == '생수, 녹차', '요약에서도 빠진다 (%s)' % res['items_after_uncheck'])
check('run_uncheck_sum', '2개 체크' in res['sum_after_uncheck'], '2개 체크 (%s)' % res['sum_after_uncheck'])
check('run_none', str(res['amt_none']) == '160' and '전체 금액' in res['sum_none'],
      '모두 풀면 영수증 총액 160 (%s / %s)' % (res['amt_none'], res['sum_none']))
check('run_save', res['save_ok'] is True and res['save_amount'] == 160
      and res['save_shop'] == '세븐일레븐', '장부에 160 THB 로 저장 (%s)' % res['save_amount'])
check('run_save_items', res['save_items'] == '생수, 감자칩, 녹차', '저장 품목 (%s)' % res['save_items'])
check('run_save_hide', res['save_box_hidden'] is True and res['reset_wrap_hidden'] is True,
      '저장하면 카드가 접힌다')
check('run_old', res['old_items'] == 0 and res['old_wrap'] is True and str(res['old_amt']) == '125',
      '예전 [EXPENSE] 한 줄이면 리스트 없이 125 (%s)' % res['old_amt'])
check('run_old_save', res['old_save'] is True and res['old_save_amount'] == 125, '예전 답도 그대로 저장')

# ======================================================================
# ② 메뉴판 배지 · 💸 바가지 판독기
# ======================================================================
print('\n[② 바가지 판정]')
check('mk_ripoff_btn', 'id="aiRipoffBtn">💸 바가지 판독기</button>' in AI_MODAL_MK,
      '여행 비서 바로 아래 💸 바가지 판독기')
check('mk_ripoff_modal', 'id="ripoffModal" hidden' in html and 'id="ripoffVerdict"' in html
      and 'id="ripoffAns"' in html, '전용 판정 창')
check('mk_ripoff_photo', 'id="ripoffCamInput"' in RIPOFF_MK and 'id="ripoffAlbumInput"' in RIPOFF_MK
      and 'id="ripoffCamBtn">📷 사진 찍기' in RIPOFF_MK and '🖼️ 앨범에서 고르기' in RIPOFF_MK,
      '물건·가격표 카메라·앨범')
check('mk_ripoff_text', 'id="ripoffText"' in RIPOFF_MK and 'id="ripoffAskBtn">판정' in RIPOFF_MK
      and 'id="ripoffMicBtn"' in RIPOFF_MK, '글로 묻기 + 🎤')
check('mk_ripoff_bar', 'id="ripoffSpeakBtn">🔊 다시 듣기' in RIPOFF_MK and 'id="ripoffStopBtn"' in RIPOFF_MK
      and 'id="ripoffCloseBtn"' in RIPOFF_MK, '다시 듣기 · 멈추기 · 닫기')
check('css_ripoff_z', '#ripoffModal{position:fixed;inset:0;z-index:1380' in CSS, '지출 합산(1370)보다 위')
check('css_v_badge', '#ripoffVerdict.rvrip{' in CSS and '#ripoffVerdict.rvhigh{' in CSS
      and '#ripoffVerdict.rvok{' in CSS, '판정 배지 세 가지 색')
check('src_menu_prompt', '|OK, HIGH or RIPOFF|the usual local price for it' in html
      and 'Leave the 4th and 5th fields empty when you are not sure.' in html,
      '메뉴판 프롬프트가 4·5번째 칸을 시킨다')
check('src_menu_tag_kept', "' First line exactly: [MENU]'" in html, '[MENU] 머리글은 그대로')
check('src_big_badge', "bag.className = 'bagbadge mfbag '" in html and 'box.appendChild(bag)' in html,
      '전체화면 메뉴판 줄에 배지')
check('src_small_badge', "bag.className = 'bagbadge ambag '" in html, '작은 상자 줄에도 배지')
check('src_ripoff_prompt', '🟢 적정 / 🟡 약간 비쌈 / 🔴 바가지 주의' in RIPOFF, '판정 셋 중 하나로 시킨다')
check('src_ripoff_short', 'at most 2 short lines' in RIPOFF, '2~3줄 안에')
check('src_ripoff_read', 'speakText(clean, lang, null, { duck: true })' in RIPOFF, '답을 읽어 준다')

HARNESS2 = r'''
/* ==== v164 시험 도우미 — 화면 언어 사전(V160_T)은 이 시험에 넣지 않는다 (한국어 기본값 폴백) ==== */
function v164T(k, d){ try{ if(typeof v160T === 'function') return v160T(k, d); }catch(e){} return (d == null) ? String(k) : d; }
function v164F(k, v, d){ try{ if(typeof v160F === 'function') return v160F(k, v, d); }catch(e){} return (d == null) ? String(k) : d; }
function v164Online(){ return true; }
function v164OfflineText(){ return v164T('netOffline', '인터넷 연결을 확인해 주세요'); }
function v164OfflineToast(){ return v164OfflineText(); }
var __els = {};
function el(id){
  var e = { id:id, hidden:false, value:'', textContent:'', title:'', children:[], _ev:{},
            className:'', src:'', checked:false, type:'' };
  e.classList = { add:function(){}, remove:function(){}, contains:function(){ return false; } };
  e.addEventListener = function(ev, fn){ (e._ev[ev] = e._ev[ev] || []).push(fn); };
  e.appendChild = function(c){ e.children.push(c); return c; };
  Object.defineProperty(e, 'innerHTML', { get:function(){ return ''; }, set:function(){ e.children.length = 0; } });
  return e;
}
function $(id){ if(!__els[id]) __els[id] = el(id); return __els[id]; }
var document = { createElement:function(t){ var e = el(''); e.tag = t; return e; },
                 body:{ classList:{ add:function(){}, remove:function(){}, contains:function(){ return false; } } } };
var uiLang = 'ko';
var toasts = [];
function toast(m){ toasts.push(String(m)); return String(m); }
function langDisplayName(c, d){ return 'Korean'; }
function aiHasKey(){ return true; }
function aiLocked(){ return false; }
function aiConnectOpen(){}
function aiShowSettings(){}
function aiExtractMapTag(s){ return { text:String(s == null ? '' : s), query:'' }; }
function plainForDisplay(s){ return String(s == null ? '' : s); }
var AI_ASK_MAX_TOKENS = 360;
var speaks = [], stops = 0, mutes = [];
function stopSpeak(){ stops++; }
function speakText(txt, code, onDone, opts){ speaks.push(String(txt)); }
function v157MuteSpeech(why){ mutes.push(String(why == null ? '' : why)); }
function v157NowGen(){ return 0; }
function v157SpeakAllowed(g){ return true; }
var __calls = [], __then = null, __catch = null;
function callAiProvider(p, img, o){
  __calls.push({ p:String(p || ''), img:img, o:o || null });
  return { then:function(cb){ __then = cb; return { catch:function(eb){ __catch = eb; } }; },
           catch:function(){} };
}
var r = {}; function t(k, v){ r[k] = v; }
'''

JS2 = '\n'.join([
    HARNESS2,
    BAG,
    func_src(html, 'menuParseLines'),
    func_src(html, 'menuParseJson'),
    RIPOFF,
    r'''
/* ---- 메뉴 [MENU] 4·5번째 칸 ---- */
var MENU_RAW = '[MENU]\nผัดไทย|볶음 쌀국수|250|RIPOFF|80~120\nส้มตำ|파파야 샐러드|60|OK|50~70\nต้มยำกุ้ง|새콤한 새우 수프|180|HIGH|\nน้ำเปล่า|물|20';
var mi = menuParseJson(MENU_RAW);
t('menu_n', mi.length);
t('menu_rip', mi.length ? mi[0].flag : '');
t('menu_rip_typ', mi.length ? mi[0].typical : '');
t('menu_ok', mi.length > 1 ? mi[1].flag : '');
t('menu_high', mi.length > 2 ? mi[2].flag : '');
t('menu_high_typ', mi.length > 2 ? mi[2].typical : '');
t('menu_plain', mi.length > 3 ? (mi[3].flag + '/' + mi[3].price) : '');
t('menu_price_kept', mi.length ? mi[0].price : '');
t('menu_json_bag', menuParseJson('[{"native":"망고","ko":"망고","price":"120","bag":"RIPOFF","typical":"40~60"}]')[0].flag);

/* ---- 배지 글 ---- */
t('txt_rip', v157BagText('RIPOFF', '80~120'));
t('txt_rip_plain', v157BagText('RIPOFF', ''));
t('txt_high', v157BagText('HIGH', '40~60'));
t('txt_ok', v157BagText('OK', ''));
t('txt_none', v157BagText('', ''));
t('cls_rip', v157BagClass('RIPOFF'));
t('cls_high', v157BagClass('HIGH'));
t('cls_ok', v157BagClass('OK'));
t('cls_none', v157BagClass(''));
t('flag_of', v157BagFlag('rip-off'));

/* ---- 판정 · 본문 ---- */
t('vd_rip', ripoffVerdictOf('🔴 바가지 주의\n보통 40~60밧이에요. 다른 가게를 보세요.'));
t('vd_high', ripoffVerdictOf('🟡 약간 비쌈\n보통 40~60밧, 조금 비싸요.'));
t('vd_ok', ripoffVerdictOf('🟢 적정\n보통 가격이에요. 사세요.'));
t('vd_word', ripoffVerdictOf('RIPOFF — this is far too much'));
t('vd_none', ripoffVerdictOf('가격을 볼 수 없어요'));
t('vt_rip', ripoffVerdictText('rip'));
t('vc_rip', ripoffVerdictClass('rip'));
t('body_rip', ripoffBodyOf('🔴 바가지 주의\n보통 40~60밧이에요.'));

/* ---- 프롬프트 ---- */
var pr = ripoffPrompt('Korean', '망고 한 봉지 120밧');
t('pr_verdict', pr.indexOf('🟢 적정 / 🟡 약간 비쌈 / 🔴 바가지 주의') >= 0);
t('pr_usual', pr.indexOf('usual local price') >= 0);
t('pr_short', pr.indexOf('at most 2 short lines') >= 0);
t('pr_q', pr.indexOf('망고 한 봉지 120밧') >= 0);
t('pr_kr', pr.indexOf('Korean') >= 0);

/* ---- 창 열기 · 판정 돌리기 ---- */
t('open_ret', ripoffOpen());
t('open_hidden', $('ripoffModal').hidden);
$('ripoffText').value = '망고 한 봉지 120밧';
t('run_ret', ripoffRun($('ripoffText').value));
t('run_calls', __calls.length);
t('run_tok', __calls.length ? __calls[0].o.maxTokens : 0);
t('run_prompt_q', __calls.length ? (__calls[0].p.indexOf('망고 한 봉지 120밧') >= 0) : false);
t('run_wait', $('ripoffAns').textContent);

/* ---- 답이 오면 큰 판정 배지 + 본문 + 읽기 ---- */
__then('🔴 바가지 주의\n보통 40~60밧이에요. 다른 가게를 보세요.');
t('ans_verdict', $('ripoffVerdict').textContent);
t('ans_verdict_cls', $('ripoffVerdict').className);
t('ans_verdict_hidden', $('ripoffVerdict').hidden);
t('ans_body', $('ripoffAns').textContent);
t('ans_speaks', speaks.length);
t('ans_spoken', speaks.length ? speaks[0] : '');
t('verdict_var', ripoffVerdict);

/* ---- 닫으면 읽던 목소리를 끊는다 ---- */
stops = 0; mutes = []; speaks = [];
var before = ($('ripoffAns').textContent);
t('close_ret', ripoffClose());
t('close_hidden', $('ripoffModal').hidden);
t('close_mute', mutes.join(','));
t('close_verdict_hidden', $('ripoffVerdict').hidden);
t('close_ans', $('ripoffAns').textContent);
t('close_ans_hidden', $('ripoffAns').hidden);

/* ---- 빈 질문은 안 묻는다 ---- */
__calls = [];
t('empty_ret', ripoffRun(''));
t('empty_calls', __calls.length);

JSON.stringify(r);
''',
])
res2 = json.loads(quickjs.Context().eval(JS2))

check('run_menu_n', res2['menu_n'] == 4, '[MENU] 4줄 (%s)' % res2['menu_n'])
check('run_menu_rip', res2['menu_rip'] == 'RIPOFF' and res2['menu_rip_typ'] == '80~120',
      '메뉴 4·5번째 칸 (%s / %s)' % (res2['menu_rip'], res2['menu_rip_typ']))
check('run_menu_ok', res2['menu_ok'] == 'OK' and res2['menu_high'] == 'HIGH'
      and res2['menu_high_typ'] == '', 'OK · HIGH · 빈 보통가격')
check('run_menu_plain', res2['menu_plain'] == '/20', '칸이 없는 예전 줄은 배지 없음 (%s)' % res2['menu_plain'])
check('run_menu_price', res2['menu_price_kept'] == '250', '가격은 그대로 (%s)' % res2['menu_price_kept'])
check('run_menu_json', res2['menu_json_bag'] == 'RIPOFF', 'JSON 답의 bag 칸도 읽는다')

check('run_txt_rip', res2['txt_rip'] == '🔴 바가지 주의 (보통 80~120)', '바가지 배지 (%s)' % res2['txt_rip'])
check('run_txt_rip_plain', res2['txt_rip_plain'] == '🔴 바가지 주의', '보통 가격이 없으면 괄호 없이')
check('run_txt_high', res2['txt_high'] == '🟡 약간 비쌈 (보통 40~60)', '약간 비쌈 (%s)' % res2['txt_high'])
check('run_txt_ok', res2['txt_ok'] == '🟢' and res2['txt_none'] == '',
      '적정은 작은 🟢 하나 · 모르면 배지 없음')
check('run_cls', res2['cls_rip'] == 'bagrip' and res2['cls_high'] == 'baghigh'
      and res2['cls_ok'] == 'bagok' and res2['cls_none'] == '', '배지 색 class')
check('run_flag_of', res2['flag_of'] == 'RIPOFF', 'rip-off 같은 표기도 읽는다')
check('run_vd', res2['vd_rip'] == 'rip' and res2['vd_high'] == 'high' and res2['vd_ok'] == 'ok'
      and res2['vd_word'] == 'rip' and res2['vd_none'] == '', '답의 첫 판정을 골라낸다')
check('run_vt', res2['vt_rip'] == '🔴 바가지 주의' and res2['vc_rip'] == 'rvrip', '판정 글씨·색')
check('run_body', res2['body_rip'] == '보통 40~60밧이에요.', '본문에서 판정은 걷어 낸다 (%s)' % res2['body_rip'])
check('run_prompt', res2['pr_verdict'] is True and res2['pr_usual'] is True and res2['pr_short'] is True
      and res2['pr_q'] is True and res2['pr_kr'] is True,
      '프롬프트 = 셋 중 하나 · 현지 시세 · 2~3줄 · 질문 포함')
check('run_open', res2['open_ret'] is True and res2['open_hidden'] is False, '전용 창이 열린다')
check('run_ask', res2['run_ret'] is True and res2['run_calls'] == 1 and res2['run_tok'] == 360,
      '글로 물으면 AI 한 번 (360 토큰)')
check('run_ask_q', res2['run_prompt_q'] is True, '적은 가격이 프롬프트에 들어간다')
check('run_ans', res2['ans_verdict'] == '🔴 바가지 주의' and res2['ans_verdict_cls'] == 'rvrip'
      and res2['ans_verdict_hidden'] is False, '큰 판정 배지 (%s)' % res2['ans_verdict'])
check('run_ans_body', res2['ans_body'] == '보통 40~60밧이에요. 다른 가게를 보세요.', '2~3줄 본문 (%s)' % res2['ans_body'])
check('run_ans_speak', res2['ans_speaks'] == 1 and '바가지' in (res2['ans_spoken'] or ''),
      '답을 한 번 읽어 준다')
check('run_close', res2['close_ret'] is True and res2['close_hidden'] is True
      and res2['close_mute'] == 'ripoffClose', '닫으면 읽기를 끊는다 (%s)' % res2['close_mute'])
check('run_close_clear', res2['close_verdict_hidden'] is True and res2['close_ans'] == ''
      and res2['close_ans_hidden'] is True, '닫으면 배지·본문도 지운다')
check('run_empty', res2['empty_ret'] is False and res2['empty_calls'] == 0, '빈 질문은 안 묻는다')

# ======================================================================
# ③ 지출 장부 — ☑️ 선택 지우기 · 🗑️ 모두 지우기
# ======================================================================
print('\n[③ 지출 선택삭제 · 모두 지우기]')
check('mk_actions', 'id="jbLedgerActions"' in LEDGER_MK
      and 'id="jbLedgerSelDelBtn">☑️ 선택 지우기</button>' in LEDGER_MK
      and 'id="jbLedgerAllDelBtn">🗑️ 모두 지우기</button>' in LEDGER_MK,
      '맨 위 두 버튼')
check('mk_actions_under_head', LEDGER_MK.index('id="jbLedgerHead"') < LEDGER_MK.index('id="jbLedgerActions"')
      < LEDGER_MK.index('id="jbLedgerSum"'), '헤더 바로 아래 · 합계 위')
check('css_actions', '#jbLedgerActions{flex:0 0 auto;display:flex;' in CSS and '#jbLedgerAllDelBtn{' in CSS,
      '두 버튼 나란히')
check('src_row_check', "ck.className = 'jbledgercheck'" in LEDGER and 'row.appendChild(ck);' in LEDGER,
      '항목 왼쪽 체크박스')
check('src_del_many', 'function jbTripDeleteMany(' in LEDGER and 'function jbTripClearAll(' in LEDGER,
      '선택 지우기 · 모두 지우기 함수')
check('src_wire', "$('jbLedgerSelDelBtn').addEventListener('click', function(){ jbTripDeleteMany(); });" in LEDGER
      and "$('jbLedgerAllDelBtn').addEventListener('click', function(){ jbTripClearAll(); });" in LEDGER,
      '두 버튼 연결')
check('src_confirm', "confirm('지출 장부를 모두 지울까요?" in LEDGER, '모두 지우기는 물어본다')

JS3 = '\n'.join([
    HARNESS,
    BAG,
    LEDGER,
    r'''
/* ---- 세 건을 넣는다 ---- */
jbTripAdd({ from:'receipt', shop:'세븐일레븐', cur:'THB', amount:160, items:'물·과자' });
jbTripAdd({ from:'menu', shop:'🍽️ 메뉴', cur:'THB', amount:585, items:'쏨땀' });
jbTripAdd({ from:'receipt', shop:'아마존', cur:'THB', amount:125, items:'커피' });
t('n0', jbTripLoad().length);
t('sum0', $('jbLedgerSum').textContent);

/* ---- 그려진 줄마다 체크박스가 먼저 ---- */
var rows = $('jbLedgerList').children;
t('rows', rows.length);
t('row_cls', rows.length ? rows[0].className : '');
t('row_first', rows.length ? rows[0].children[0].className : '');
t('row_cb_off', rows.length ? rows[0].children[0].checked : null);

/* ---- 아무 것도 안 고르고 선택 지우기 ---- */
toasts = [];
t('none_ret', jbTripDeleteMany());
t('none_left', jbTripLoad().length);
t('none_toast', toasts.length ? toasts[0] : '');

/* ---- 두 건만 체크해서 선택 지우기 ---- */
var all = jbTripLoad();
v157LedgerSel[String(all[1].id)] = true;
v157LedgerSel[String(all[2].id)] = true;
toasts = [];
var hit = jbTripDeleteMany();
var left = jbTripLoad();
t('sel_ret', hit);
t('sel_left', left.length);
t('sel_shop', left.length ? left[0].shop : '');
t('sel_toast', toasts.length ? toasts[0] : '');
t('sel_forgot', Object.keys(v157LedgerSel).length);

/* ---- 모두 지우기 — confirm 이 아니오면 그대로 ---- */
confirm = function(){ return false; };
t('no_ret', jbTripClearAll());
t('no_left', jbTripLoad().length);

/* ---- 모두 지우기 — 예면 장부가 비고 합계도 0 ---- */
confirm = function(){ return true; };
t('all_ret', jbTripClearAll());
t('all_left', jbTripLoad().length);
t('all_sum', $('jbLedgerSum').textContent);
t('all_empty_row', $('jbLedgerList').children.length === 1 && $('jbLedgerList').children[0].className === 'jbledgerempty');
toasts = [];
t('empty_again', jbTripClearAll());
t('empty_again_toast', toasts.length ? toasts[0] : '');

JSON.stringify(r);
''',
])
res3 = json.loads(quickjs.Context().eval(JS3))

check('run_add3', res3['n0'] == 3 and '총 3건' in res3['sum0'], '세 건 저장 (%s)' % res3['sum0'].replace('\n', ' / '))
check('run_row', res3['row_cls'] == 'jbledgerrow' and res3['row_first'] == 'jbledgercheck'
      and res3['row_cb_off'] is False, '줄 첫 칸 = 체크박스 (처음엔 해제)')
check('run_none', res3['none_ret'] == 0 and res3['none_left'] == 3
      and '체크' in res3['none_toast'], '안 고르면 안내만 (%s)' % res3['none_toast'])
check('run_sel', res3['sel_ret'] == 2 and res3['sel_left'] == 1 and res3['sel_shop'] == '세븐일레븐',
      '체크한 2건만 지운다 (%s건)' % res3['sel_ret'])
check('run_sel_toast', '2건' in res3['sel_toast'], '지운 건수 안내 (%s)' % res3['sel_toast'])
check('run_sel_forgot', res3['sel_forgot'] == 0, '지운 항목은 선택에서도 빠진다')
check('run_confirm_no', res3['no_ret'] is False and res3['no_left'] == 1, '아니오면 그대로')
check('run_all', res3['all_ret'] is True and res3['all_left'] == 0, '모두 지우기 = 빈 장부')
check('run_all_sum', res3['all_sum'] == '총 0건', '합계도 0 (%s)' % res3['all_sum'])
check('run_all_empty', res3['all_empty_row'] is True, '빈 장부 안내 한 줄')
check('run_all_again', res3['empty_again'] is False and '없' in res3['empty_again_toast'],
      '빈 장부에서는 안내만 (%s)' % res3['empty_again_toast'])

# ======================================================================
# ④ 창 닫기 · 다른 앱 전환 → 읽기 즉시 중단
# ======================================================================
print('\n[④ 닫으면 읽기 중단]')
PHOTO_CLOSE = func_src(html, 'photoFullClose')
LIVE_CLOSE = func_src(html, 'liveFullClose')
MENU_CLOSE = func_src(html, 'menuFullClose')
AI_CLOSE = func_src(html, 'closeAiModal')
PAUSE = func_src(html, 'onAppPause')
ASK = func_src(html, 'askAi')

check('src_mute_block', 'function v157MuteSpeech(why){' in MUTE and 'v157SpeakGen = v157SpeakGen + 1;' in MUTE,
      '한 곳에서 읽기를 끊는다')
check('src_mute_all', 'stopSpeak()' in MUTE and 'speaking = false' in MUTE, '앱 TTS·웹 음성·버튼까지')
check('src_vis_js', "document.addEventListener('visibilitychange', v157LeaveHidden);" in MUTE
      and "window.addEventListener('pagehide'" in MUTE and "window.addEventListener('blur'" in MUTE,
      'visibilitychange · pagehide · blur')
check('src_photo_close', "v157MuteSpeech('photoClose')" in PHOTO_CLOSE, '사진 창 닫기')
check('src_live_close', "v157MuteSpeech('liveClose')" in LIVE_CLOSE, '라이브 창 닫기')
check('src_menu_close', "v157MuteSpeech('menuClose')" in MENU_CLOSE, '메뉴판 닫기')
check('src_ai_close', "v157MuteSpeech('aiClose')" in AI_CLOSE, '여행 비서 닫기')
check('src_pause', "v157MuteSpeech('apppause')" in PAUSE, '다른 앱으로 전환(onPause)')
check('src_back_kept', 'photoFullBack' in html and 'photoFullClose();' in func_src(html, 'photoFullBack'),
      '← 되돌아가기도 같은 닫기 길')
check('src_ask_gen', 'var askGen = (typeof v157NowGen === \'function\') ? v157NowGen() : 0;' in ASK
      and 'v157SpeakAllowed(askGen)' in ASK, '늦게 온 답은 읽지 않는다')
check('src_kotlin_pause', 'onPause' in kotlin and 'tts?.stop()' in kotlin
      and 'speakStopSeq.incrementAndGet()' in kotlin.split('override fun onPause()')[1].split('override fun onDestroy')[0],
      'MainActivity.onPause 안전 가드')

HARNESS4 = r'''
/* ==== v164 시험 도우미 — 화면 언어 사전(V160_T)은 이 시험에 넣지 않는다 (한국어 기본값 폴백) ==== */
function v164T(k, d){ try{ if(typeof v160T === 'function') return v160T(k, d); }catch(e){} return (d == null) ? String(k) : d; }
function v164F(k, v, d){ try{ if(typeof v160F === 'function') return v160F(k, v, d); }catch(e){} return (d == null) ? String(k) : d; }
function v164Online(){ return true; }
function v164OfflineText(){ return v164T('netOffline', '인터넷 연결을 확인해 주세요'); }
function v164OfflineToast(){ return v164OfflineText(); }
var __els = {};
function el(id){
  var e = { id:id, hidden:false, value:'', textContent:'', title:'', children:[], _ev:{},
            className:'', src:'' };
  e.classList = { add:function(){}, remove:function(){}, contains:function(){ return false; } };
  e.addEventListener = function(ev, fn){ (e._ev[ev] = e._ev[ev] || []).push(fn); };
  e.appendChild = function(c){ e.children.push(c); return c; };
  Object.defineProperty(e, 'innerHTML', { get:function(){ return ''; }, set:function(){ e.children.length = 0; } });
  return e;
}
var __els = {};
function $(id){ if(!__els[id]) __els[id] = el(id); return __els[id]; }
function q(id){ return $(id); }
var __docHandlers = {}, __winHandlers = {};
var document = {
  hidden: false,
  body: { classList: { add: function(){}, remove: function(){}, contains: function(){ return false; } } },
  createElement: function(t){ var e = el(''); e.tag = t; return e; },
  addEventListener: function(ev, fn){ (__docHandlers[ev] = __docHandlers[ev] || []).push(fn); }
};
var window = {
  addEventListener: function(ev, fn){ (__winHandlers[ev] = __winHandlers[ev] || []).push(fn); }
};
function fireDoc(ev){ var l = __docHandlers[ev] || []; for(var i = 0; i < l.length; i++) l[i](); }
function fireWin(ev){ var l = __winHandlers[ev] || []; for(var i = 0; i < l.length; i++) l[i](); }
var speaking = false, dialogFinalizing = false, stops = 0, paints = 0;
function stopSpeak(){ speaking = false; stops++; }
function paintStopBtns(){ paints++; }
function toast(){}
var photoFullOn = false, photoFullLast = '설명', liveFullOn = false, liveFullLast = '설명';
var menuFullOn = true;
var r = {}; function t(k, v){ r[k] = v; }
'''

JS4 = '\n'.join([
    HARNESS4,
    MUTE,
    PHOTO_CLOSE,
    LIVE_CLOSE,
    MENU_CLOSE,
    r'''
/* ---- 창이 열려 있고 읽는 중 ---- */
speaking = true;
$( 'photoFullModal').hidden = false;
$('liveFullModal').hidden = false;
$('menuFullModal').hidden = false;

/* ---- 그냥 v157MuteSpeech 한 번 ---- */
stops = 0;
t('mute_ret', v157MuteSpeech('test'));
t('mute_stops', stops);
t('mute_speaking', speaking);
t('mute_why', v157MuteWhy);
t('gen_after', v157SpeakGen);
t('allow_old', v157SpeakAllowed(0));
t('allow_now', v157SpeakAllowed(v157SpeakGen));

/* ---- 사진 창 닫기 ---- */
stops = 0; speaking = true;
t('photo_close_ret', photoFullClose());
t('photo_close_hidden', $('photoFullModal').hidden);
t('photo_close_stops', stops);

/* ---- 라이브 창 닫기 ---- */
stops = 0; speaking = true;
t('live_close_ret', liveFullClose());
t('live_close_hidden', $('liveFullModal').hidden);
t('live_close_stops', stops);

/* ---- 메뉴판 닫기 ---- */
stops = 0; speaking = true;
t('menu_close_ret', menuFullClose());
t('menu_close_hidden', $('menuFullModal').hidden);
t('menu_close_stops', stops);

/* ---- 다른 앱으로 전환 (visibilitychange hidden) ---- */
stops = 0; speaking = true; document.hidden = true;
fireDoc('visibilitychange');
t('doc_hidden_stops', stops);
t('doc_hidden_why', v157MuteWhy);

/* ---- 화면을 끄고 나갈 때 (pagehide) ---- */
stops = 0;
fireWin('pagehide');
t('pagehide_stops', stops);
t('pagehide_why', v157MuteWhy);

/* ---- 창이 포커스를 잃을 때 (blur) ---- */
stops = 0;
fireWin('blur');
t('blur_stops', stops);
t('blur_why', v157MuteWhy);

/* ---- 다시 보이면 아무 것도 하지 않는다 ---- */
stops = 0; document.hidden = false;
fireDoc('visibilitychange');
t('shown_stops', stops);

JSON.stringify(r);
''',
])
res4 = json.loads(quickjs.Context().eval(JS4))

check('run_mute', res4['mute_ret'] is True and res4['mute_stops'] == 1 and res4['mute_speaking'] is False,
      'stopSpeak 한 번 · speaking=false')
check('run_mute_why', res4['mute_why'] == 'test', '끊은 이유를 남긴다')
check('run_gen', res4['gen_after'] == 1 and res4['allow_old'] is False and res4['allow_now'] is True,
      '세대가 바뀌면 예전 요청의 답은 읽지 않는다')
check('run_photo_close', res4['photo_close_hidden'] is True and res4['photo_close_stops'] == 1,
      '사진 창 닫으면 즉시 끊는다')
check('run_live_close', res4['live_close_hidden'] is True and res4['live_close_stops'] == 1,
      '라이브 창 닫으면 즉시 끊는다')
check('run_menu_close', res4['menu_close_ret'] is True and res4['menu_close_hidden'] is True
      and res4['menu_close_stops'] == 1, '메뉴판 닫으면 즉시 끊는다')
check('run_hidden', res4['doc_hidden_stops'] == 1 and res4['doc_hidden_why'] == 'hidden',
      '다른 앱으로 가면 끊는다')
check('run_pagehide', res4['pagehide_stops'] == 1 and res4['pagehide_why'] == 'pagehide', 'pagehide 에서도')
check('run_blur', res4['blur_stops'] == 1 and res4['blur_why'] == 'blur', 'blur 에서도')
check('run_shown', res4['shown_stops'] == 0, '돌아왔을 때는 건드리지 않는다')

# ---- ④-b 창을 닫은 뒤 늦게 온 AI 답은 읽지 않는다 ----
HARNESS5 = r'''
/* ==== v164 시험 도우미 — 화면 언어 사전(V160_T)은 이 시험에 넣지 않는다 (한국어 기본값 폴백) ==== */
function v164T(k, d){ try{ if(typeof v160T === 'function') return v160T(k, d); }catch(e){} return (d == null) ? String(k) : d; }
function v164F(k, v, d){ try{ if(typeof v160F === 'function') return v160F(k, v, d); }catch(e){} return (d == null) ? String(k) : d; }
function v164Online(){ return true; }
function v164OfflineText(){ return v164T('netOffline', '인터넷 연결을 확인해 주세요'); }
function v164OfflineToast(){ return v164OfflineText(); }
var __els = {};
function el(id){
  var e = { id:id, hidden:false, value:'', textContent:'', dataset:{}, children:[], _ev:{},
            className:'', src:'', videoWidth:0, videoHeight:0, srcObject:null };
  e.classList = { add:function(){}, remove:function(){}, contains:function(){ return false; } };
  e.addEventListener = function(ev, fn){ (e._ev[ev] = e._ev[ev] || []).push(fn); };
  e.appendChild = function(c){ e.children.push(c); return c; };
  e.play = function(){ return { catch:function(){} }; };
  return e;
}
function $(id){ if(!__els[id]) __els[id] = el(id); return __els[id]; }
var document = { hidden:false, body:{ classList:{ add:function(){}, remove:function(){}, contains:function(){ return false; } } },
                 createElement:function(t){ var e = el(''); e.tag = t; return e; },
                 addEventListener:function(){} };
var window = { addEventListener:function(){} };
var uiLang = 'ko';
var toasts = [];
function toast(m){ toasts.push(String(m)); }
var AI_PACKS = { ko:{ thinking:'🤖 생각 중…' }, en:{ thinking:'Thinking…' } };
var AI_MAP_INSTRUCTION = '';
var AI_PHOTO_MAX_TOKENS = 320, AI_MENU_MAX_TOKENS = 550, AI_ASK_MAX_TOKENS = 360;
var speaking = false;
var aiLiveStream = null, aiPhotoB64 = '';
var aiThumb = null;
var aiAns = $('aiAns');
var input = { value:'' };
var out = { classList:{ contains:function(){ return true; } }, textContent:'' };
function getAiProvider(){ return 'gemini'; }
function getAiKey(){ return 'AIzaTESTKEY123'; }
function aiHasKey(){ return true; }
function aiShowSettings(){}
function aiLocked(){ return false; }
function aiConnectOpen(){}
function langDisplayName(c){ return (c === 'ko') ? 'Korean' : 'English'; }
function plainForDisplay(s){ return String(s == null ? '' : s); }
function aiExtractMapTag(s){ return { text:String(s == null ? '' : s), query:'' }; }
function paintAiMapBtn(){}
function setFullMapQuery(){}
function aiRingShow(){} function aiRingDone(){} function aiRingHide(){}
function photoFullVisible(){ return false; }
function liveFullVisible(){ return false; }
function photoFullThinking(){}
function liveFullThinking(){}
function photoFullSetText(){}
function liveFullSetText(){}
function captureAiLiveFrame(){}
var stops = 0, speaks = [];
function stopSpeak(){ stops++; speaking = false; }
function speakText(txt){ speaks.push(String(txt)); }
var __resolve = null;
function callAiProvider(p, img, o){
  return { then:function(cb){ __resolve = cb; return { catch:function(){} }; }, catch:function(){} };
}
var r = {}; function t(k, v){ r[k] = v; }
'''

JS5 = '\n'.join([
    HARNESS5,
    MUTE,
    ASK,
    func_src(html, 'aiTravelPhotoPrompt'),
    r'''
/* ---- 사진 설명을 묻고, 답이 오기 전에 창을 닫아 버린다 ---- */
askAi('', { photo: true, kind: 'photo' });
t('asked', __resolve !== null);
v157MuteSpeech('photoClose');          // 창 닫기 = 읽기 중단
__resolve('사진 설명입니다. 여기는 시장이에요.');
t('text_shown', aiAns.textContent);
t('not_spoken', speaks.length);
t('stops', stops);

/* ---- 그냥 기다렸다 받은 답은 그대로 읽는다 ---- */
speaks = []; stops = 0;
askAi('', { photo: true, kind: 'photo' });
__resolve('방콕 카오산로드 근처 시장입니다.');
t('spoken', speaks.length);
t('spoken_text', speaks.length ? speaks[0] : '');

JSON.stringify(r);
''',
])
res5 = json.loads(quickjs.Context().eval(JS5))

check('run_ask_started', res5['asked'] is True, '사진 설명을 묻는다')
check('run_ask_text', '시장' in (res5['text_shown'] or ''), '답은 화면에 남는다 (%s)' % res5['text_shown'])
check('run_ask_silent', res5['not_spoken'] == 0, '창을 닫았으면 읽지 않는다 (%d회)' % res5['not_spoken'])
check('run_ask_speak', res5['spoken'] == 1 and '카오산로드' in (res5['spoken_text'] or ''),
      '창이 열려 있으면 그대로 읽는다')

# ======================================================================
# ⑤ 버전 · 파일 · 문법
# ======================================================================
print('\n[⑤ 버전 · 문법]')
check('ver_code', 'versionCode = 184' in gradle, 'versionCode 157')
check('ver_name', 'versionName = "1.8.4"' in gradle, 'versionName 1.5.7')
check('ver_footer', 'June bee Version 1.8.4' in html, '하단 June bee Version 1.8.4')
check('same_asset', os.path.exists(ASSETS) and open(ASSETS, 'rb').read() == open(path, 'rb').read(),
      'index.html == assets/index.html')

scripts = re.findall(r'<script(?:\s[^>]*)?>(.*?)</script>', html, re.S)
bad = 0
for b in scripts:
    try:
        esprima.parseScript(b)
    except Exception as e:                                  # noqa: BLE001
        bad += 1
        print('     esprima:', e)
check('esprima', bad == 0, '스크립트 %d블록 문법 통과' % len(scripts))

print()
if fails:
    print('실패 %d / %d — %s' % (len(fails), checks[0], ', '.join(fails)))
    sys.exit(1)
print('모두 통과 (%d개)' % checks[0])
