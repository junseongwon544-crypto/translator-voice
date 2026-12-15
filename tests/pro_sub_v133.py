# -*- coding: utf-8 -*-
"""v133 검사 — ① 무료(웹)판도 상단 버튼이 앱과 같은 '📥 오프라인팩'
                  ② 그 버튼을 누르면 팩 목록 대신 'Pro 전용' 안내 + 1년·2년 구독 선택 창
                  ③ 가격 확정: 1년 12,000원 · 2년 20,000원 (4,000원 할인 · 추천)
                     단, 실제 결제 연동 전이므로 버튼은 "곧 열릴 예정" 안내만 (가짜 결제 금지)

준 요청(2026-12-15)
  · "무료버전은 유료랑 다 똑같되 언어팩만 다운받을 수 없게 만들자"
  · "프로 업그레이드 하려면 결제창으로 넘어가고 1년 2년 구독료 내게 할거야"
  · 가격 확정: 1년 12,000원(월 1,000원) · 2년 20,000원(연 10,000원 · 4,000원 할인)

index.html 안의 v133 블록을 그대로 떼어 QuickJS 로 실행한다 (가짜 DOM · 가짜 localStorage).

  python3 tests/pro_sub_v133.py [index.html 경로]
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


def grab(tag):
    start = html.index('/* ==== ' + tag)
    end = html.index('/* ==== /' + tag)
    end = html.index('*/', end) + 2
    return html[start:end]


block = grab('v133 pro subscription')

# proModal 마크업만 떼어 낸다 (팩 창 앞까지)
m_start = html.index('<div class="promodal" id="proModal"')
m_end = html.index('<div class="promodal" id="packModal"')
pro_modal = html[m_start:m_end]
pro_btn_markup = re.search(r'<button[^>]*id="proBtn"[^>]*>([^<]*)</button>', html).group(1).strip()

HARNESS = r'''
/* ---------- 가짜 DOM ---------- */
var __els = {};
function mkEl(id){
  var e = {
    id: id, hidden: false, textContent: '', className: '', attrs: {}, subs: {}, clicks: [],
    setAttribute: function(k, v){ this.attrs[k] = String(v); },
    getAttribute: function(k){ return this.attrs[k]; },
    querySelector: function(sel){ return this.subs[sel] || null; },
    addEventListener: function(t, fn){ if(t === 'click') this.clicks.push(fn); },
    click: function(){ for(var i = 0; i < this.clicks.length; i++) this.clicks[i]({ target: this }); }
  };
  __els[id] = e;
  return e;
}
function $(id){ return __els[id] || null; }

/* 구독 카드의 .ppcheck 자식 */
mkEl('proPlanY1').subs['.ppcheck'] = { textContent: '' };
mkEl('proPlanY2').subs['.ppcheck'] = { textContent: '' };
mkEl('proPlanLife').subs['.ppcheck'] = { textContent: '' };
mkEl('proPlans');
mkEl('proSubPayBtn');
mkEl('proPayNote');
mkEl('proModal'); __els['proModal'].hidden = true;
mkEl('packModal'); __els['packModal'].hidden = true;
mkEl('mPackNote');
mkEl('mPackVoiceAsk'); __els['mPackVoiceAsk'].hidden = true;

/* ---------- 가짜 localStorage · toast ---------- */
var localStorage = {
  store: {},
  getItem: function(k){ return Object.prototype.hasOwnProperty.call(this.store, k) ? this.store[k] : null; },
  setItem: function(k, v){ this.store[k] = String(v); },
  removeItem: function(k){ delete this.store[k]; }
};
var __toasts = [];
function toast(msg){ __toasts.push(String(msg)); return String(msg); }

/* ---------- 앱/웹 갈림길 (실제 코드가 쓰는 바깥 변수) ---------- */
var isProHead = false;
var __packOpened = 0;
var openPackModal = function(){ __packOpened++; $('packModal').hidden = false; return true; };
var fillPackLangSel = function(){};

function t(name, val){ r[name] = val; }
var r = {};
'''

TESTS = r'''
/* ============ ① 가격표 (1년 · 2년 · 평생) ============ */
t('plan_keys', PRO_SUB_PLANS.map(function(p){ return p.key; }).join(','));
t('plan_names', PRO_SUB_PLANS.map(function(p){ return p.name; }).join(','));
t('price_y1', proPlanByKey('y1').price);
t('price_y2', proPlanByKey('y2').price);
t('price_life', proPlanByKey('life').price);
t('price_text_y1', proPlanByKey('y1').priceText);
t('price_text_y2', proPlanByKey('y2').priceText);
t('price_text_life', proPlanByKey('life').priceText);
t('badge_y2', proPlanByKey('y2').badge);
t('badge_life', proPlanByKey('life').badge);
t('discount', proPlanByKey('y1').price * 2 - proPlanByKey('y2').price);
t('bad_key', proPlanByKey('nope').key);

/* 세 가지 모두 고를 수 있고, 고른 것만 켜진다 */
var pickLog = [];
var allKeys = ['y1', 'y2', 'life'];
for(var q = 0; q < allKeys.length; q++){
  var kq = allKeys[q];
  proPlanPick(kq);
  var onCount = 0, total = 0;
  for(var w = 0; w < allKeys.length; w++){
    total++;
    if($(proPlanId(allKeys[w])).className.indexOf('on') !== -1) onCount++;
  }
  pickLog.push(kq + ':' + proPlanSaved() + ':' + onCount + '/' + total);
}
t('pick_each', pickLog.join(' '));

/* ============ ② 처음엔 1년이 골라져 있다 ============ */
localStorage.removeItem(PRO_SUB_KEY);
t('saved_default', proPlanSaved());
t('paint_default', proPlanPaint(proPlanSaved()));
t('y1_on_default', $('proPlanY1').className);
t('y2_on_default', $('proPlanY2').className);

/* ============ ③ 2년을 고르면 저장되고 표시가 바뀐다 ============ */
t('pick_y2', proPlanPick('y2'));
t('saved_y2', proPlanSaved());
t('y2_class', $('proPlanY2').className);
t('y2_checked', $('proPlanY2').getAttribute('aria-checked'));
t('y2_pressed', $('proPlanY2').getAttribute('aria-pressed'));
t('y1_class_after', $('proPlanY1').className);
t('y1_checked_after', $('proPlanY1').getAttribute('aria-checked'));
t('y2_check_mark', $('proPlanY2').subs['.ppcheck'].textContent);
t('y1_check_mark', $('proPlanY1').subs['.ppcheck'].textContent);
t('stored', localStorage.getItem(PRO_SUB_KEY));

/* 1년으로 되돌리기 */
t('pick_y1', proPlanPick('y1'));
t('saved_y1', proPlanSaved());
t('y1_class_back', $('proPlanY1').className);
t('y2_class_back', $('proPlanY2').className);

/* ============ ④ 창 열기 — 저장된 기간으로 칠한다 ============ */
proPlanPick('y2');
t('open_web', proSubOpen());
t('modal_hidden', $('proModal').hidden);
t('open_paint', $('proPlanY2').className);

/* ============ ⑤ 📥 로 열면 'Pro 전용' 안내가 함께 ============ */
__toasts.length = 0;
t('open_pack', proSubOpen('pack'));
t('pack_toast', __toasts.length ? __toasts[__toasts.length - 1] : '');
t('pack_toast_has', (__toasts[__toasts.length - 1] || '').indexOf('오프라인 팩은 Pro 전용') !== -1);

/* ============ ⑥ 결제 버튼 — 고른 요금제 가격 + '곧 열릴 예정' 안내만 ============ */
__toasts.length = 0;
proPlanPick('y2');
var payMsg = proSubPay();
t('pay_msg', payMsg);
t('pay_has_price', payMsg.indexOf('20,000원') !== -1);
t('pay_has_soon', payMsg.indexOf('곧 열릴 예정') !== -1);
t('pay_has_mail', payMsg.indexOf('junseongwon544@gmail.com') !== -1);
t('pay_note', $('proPayNote').textContent);
t('pay_toast', __toasts.length === 1 ? __toasts[0] : ('toasts=' + __toasts.length));
proPlanPick('y1');
t('pay_msg_y1', proSubPay());
t('pay_y1_has_price', proSubPay().indexOf('12,000원') !== -1);
proPlanPick('life');
t('pay_msg_life', proSubPay());
t('pay_life_has_price', proSubPay().indexOf('30,000원') !== -1);

/* ============ ⑦ 배선 — 카드 클릭(평생 포함) · 결제 클릭 ============ */
t('wire', proPlanWire());
localStorage.removeItem(PRO_SUB_KEY);
proPlanPaint(proPlanSaved());
$('proPlanY2').click();
t('click_saved', proPlanSaved());
t('click_class', $('proPlanY2').className);
$('proPlanLife').click();
t('click_life_saved', proPlanSaved());
t('click_life_class', $('proPlanLife').className);
t('click_life_y2_off', $('proPlanY2').className);
__toasts.length = 0;
$('proSubPayBtn').click();
t('click_pay_toast', __toasts.length === 1 ? __toasts[0] : ('toasts=' + __toasts.length));

/* ============ ⑧ 웹(무료): 📥 → 구독 창, 팩 창은 안 열린다 ============ */
isProHead = false;
__els['proModal'].hidden = true;
__els['packModal'].hidden = true;
__toasts.length = 0;
t('top_web_ret', proTopClick());
t('top_web_modal', __els['proModal'].hidden);
t('top_web_pack', __els['packModal'].hidden);
t('top_web_toast', (__toasts[__toasts.length - 1] || ''));

/* ============ ⑨ 앱(Pro): 📥 → 팩 관리 창 (예전 그대로) ============ */
isProHead = true;
__els['proModal'].hidden = true;
__els['packModal'].hidden = true;
t('top_app_ret', proTopClick());
t('top_app_pack', __els['packModal'].hidden);
t('top_app_modal', __els['proModal'].hidden);
t('top_app_opened', __packOpened);

/* 2년 20,000 은 1년 12,000 두 번보다 4,000원 싸다 */
JSON.stringify(r);
'''

js = HARNESS + '\n' + block + '\n' + TESTS
ctx = quickjs.Context()
got = json.loads(ctx.eval(js))

fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-24s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-24s %s' % (name, detail))


print('pro 구독 v133 검사 —', path)

# ---------- 가격 (확정: 1년 12,000원 · 2년 20,000원) ----------
check('plan_three', got.get('plan_keys') == 'y1,y2,life', got.get('plan_keys'))
check('plan_names', got.get('plan_names') == '1년 구독,2년 구독,평생 이용권', got.get('plan_names'))
check('price_y1', got.get('price_y1') == 12000, '%s원' % got.get('price_y1'))
check('price_y2', got.get('price_y2') == 20000, '%s원' % got.get('price_y2'))
check('price_life', got.get('price_life') == 30000, '%s원' % got.get('price_life'))
check('price_text_y1', got.get('price_text_y1') == '12,000원', got.get('price_text_y1'))
check('price_text_y2', got.get('price_text_y2') == '20,000원', got.get('price_text_y2'))
check('price_text_life', got.get('price_text_life') == '30,000원', got.get('price_text_life'))
check('badge_y2', got.get('badge_y2') == '4,000원 할인', got.get('badge_y2'))
check('badge_life', got.get('badge_life') == 'BEST', got.get('badge_life'))
check('discount_4000', got.get('discount') == 4000, '1년×2 − 2년 = %s원' % got.get('discount'))
check('bad_key', got.get('bad_key') == 'y1', '모르는 요금제는 1년')
check('pick_each', got.get('pick_each') == 'y1:y1:1/3 y2:y2:1/3 life:life:1/3', got.get('pick_each'))

# ---------- 고르기 · 저장 ----------
check('saved_default', got.get('saved_default') == 'y1', got.get('saved_default'))
check('y1_on_default', got.get('y1_on_default') == 'proplan on', got.get('y1_on_default'))
check('y2_off_default', got.get('y2_on_default') == 'proplan', got.get('y2_on_default'))
check('pick_y2', got.get('pick_y2') == 'y2', got.get('pick_y2'))
check('saved_y2', got.get('saved_y2') == 'y2', got.get('saved_y2'))
check('y2_on', got.get('y2_class') == 'proplan on', got.get('y2_class'))
check('y2_aria_checked', got.get('y2_checked') == 'true', got.get('y2_checked'))
check('y2_aria_pressed', got.get('y2_pressed') == 'true', got.get('y2_pressed'))
check('y1_off', got.get('y1_class_after') == 'proplan', got.get('y1_class_after'))
check('y1_aria_off', got.get('y1_checked_after') == 'false', got.get('y1_checked_after'))
check('y2_check_mark', got.get('y2_check_mark') == '✓ 선택됨', repr(got.get('y2_check_mark')))
check('y1_check_clear', got.get('y1_check_mark') == '', repr(got.get('y1_check_mark')))
check('stored_y2', got.get('stored') == 'y2', got.get('stored'))
check('pick_y1_back', got.get('pick_y1') == 'y1' and got.get('saved_y1') == 'y1', got.get('saved_y1'))
check('y1_on_again', got.get('y1_class_back') == 'proplan on', got.get('y1_class_back'))
check('y2_off_again', got.get('y2_class_back') == 'proplan', got.get('y2_class_back'))

# ---------- 창 열기 ----------
check('open_web', got.get('open_web') is True, '')
check('modal_shown', got.get('modal_hidden') is False, '')
check('open_paint_saved', got.get('open_paint') == 'proplan on', got.get('open_paint'))
check('open_pack', got.get('open_pack') is True, '')
check('pack_toast_text', got.get('pack_toast_has') is True, got.get('pack_toast'))

# ---------- 결제 버튼: 안내만 ----------
check('pay_msg_price', got.get('pay_has_price') is True, got.get('pay_msg'))
check('pay_msg_soon', got.get('pay_has_soon') is True, got.get('pay_msg'))
check('pay_msg_mail', got.get('pay_has_mail') is True, got.get('pay_msg'))
check('pay_note', '20,000원' in (got.get('pay_note') or '') and '곧 열릴 예정' in (got.get('pay_note') or ''),
      got.get('pay_note'))
check('pay_one_toast', got.get('pay_toast') and got.get('pay_toast').startswith('💎'), got.get('pay_toast'))
check('pay_y1_price', got.get('pay_y1_has_price') is True, got.get('pay_msg_y1'))
check('pay_life_price', got.get('pay_life_has_price') is True, got.get('pay_msg_life'))

# ---------- 배선 ----------
check('wire', got.get('wire') is True, '')
check('click_pick_y2', got.get('click_saved') == 'y2', got.get('click_saved'))
check('click_y2_on', got.get('click_class') == 'proplan on', got.get('click_class'))
check('click_life', got.get('click_life_saved') == 'life', got.get('click_life_saved'))
check('click_life_on', got.get('click_life_class') == 'proplan on', got.get('click_life_class'))
check('click_life_y2_off', got.get('click_life_y2_off') == 'proplan', got.get('click_life_y2_off'))
check('click_pay', got.get('click_pay_toast') and '곧 열릴 예정' in got.get('click_pay_toast'),
      got.get('click_pay_toast'))

# ---------- 📥 클릭: 웹은 구독 창 / 앱은 팩 창 ----------
check('web_ret', got.get('top_web_ret') == 'pro', got.get('top_web_ret'))
check('web_modal_open', got.get('top_web_modal') is False, '무료판에서 구독 창이 열린다')
check('web_pack_closed', got.get('top_web_pack') is True, '무료판에서는 팩 목록이 열리지 않는다')
check('web_toast_notice', '오프라인 팩은 Pro 전용' in (got.get('top_web_toast') or ''), got.get('top_web_toast'))
check('app_ret', got.get('top_app_ret') == 'pack', got.get('top_app_ret'))
check('app_pack_open', got.get('top_app_pack') is False, '앱은 지금처럼 팩 관리 창')
check('app_modal_closed', got.get('top_app_modal') is True, '앱에서 구독 창은 안 뜬다')
check('app_opened_once', got.get('top_app_opened') == 1, got.get('top_app_opened'))

# ---------- 마크업 ----------
check('markup_notice', '오프라인 팩은 Pro 전용 기능이에요' in pro_modal, 'Pro 전용 안내')
check('markup_notice_packs', '번역팩' in pro_modal and '음성인식 팩' in pro_modal and '읽기 팩' in pro_modal,
      '팩 세 가지를 알려 준다')
check('markup_y1', 'id="proPlanY1"' in pro_modal and '12,000원' in pro_modal, '1년 12,000원')
check('markup_y2', 'id="proPlanY2"' in pro_modal and '20,000원' in pro_modal, '2년 20,000원')
check('markup_life', 'id="proPlanLife"' in pro_modal and '30,000원' in pro_modal, '평생 이용권 30,000원')
check('markup_life_once', '한 번 결제로 평생' in pro_modal, '평생 이용권 설명')
check('markup_badge', '4,000원 할인' in pro_modal, '2년 카드에 할인 뱃지')
check('markup_best', 'BEST' in pro_modal, '평생 카드에 BEST 뱃지')
cards = re.findall(r'class="proplan[ "]', pro_modal)
check('markup_three_cards', len(cards) == 3, '%d개 카드' % len(cards))
check('markup_monthly', '월 1,000원' in pro_modal, '1년 = 월 1,000원꼴')
check('markup_yearly', '연 10,000원' in pro_modal, '2년 = 연 10,000원꼴')
check('markup_pay', 'id="proSubPayBtn"' in pro_modal and 'type="button"' in pro_modal, '결제 버튼은 button')
check('markup_paynote', '곧 열릴 예정' in pro_modal and 'junseongwon544@gmail.com' in pro_modal,
      '결제 전 안내 문구')

# 가짜 결제·카드 입력은 없다
low = pro_modal.lower()
check('no_form', '<form' not in low and 'type="submit"' not in low, 'form/submit 없음')
check('no_card_input', '<input' not in low, '카드번호 같은 입력칸 없음')
check('no_card_words', all(w not in pro_modal for w in ('카드번호', 'CVC', '유효기간')), '카드 정보 요구 없음')

# 상단 버튼: 웹도 앱과 같은 라벨
check('btn_runtime_label', "el.textContent = packTopLabel();" in html, 'applyUiLang 이 늘 📥 오프라인팩')
check('btn_no_diamond', "'💎'" not in html[html.index("if(el.id === 'proBtn')"):html.index("if(el.id === 'proBtn')") + 420],
      '웹(무료)에 💎 로 떨어지는 갈래가 없다')
check('btn_boot_label', 'proBtn.textContent = packTopLabel();' in html, '처음 그릴 때도 같은 라벨')
check('btn_boot_shared', 'proBtn.title = isProHead ?' in html, '라벨은 같고 설명만 다르다')
check('btn_markup_retro', pro_btn_markup in ('💎', '📥 오프라인팩'), pro_btn_markup)
check('btn_wired', 'proBtn.addEventListener(\'click\', proTopClick);' in html, '클릭은 proTopClick 하나로')

# ---------- 문법 · 두 파일 · 버전 ----------
syntax_ok = True
for m in re.finditer(r'<script>(.*?)</script>', html, re.S):
    if not m.group(1).strip():
        continue
    try:
        esprima.parseScript(m.group(1))
    except Exception as e:
        syntax_ok = False
        print('  esprima:', e)
        break
check('esprima', syntax_ok, 'JS 문법 통과')

root_html = open(os.path.join(ROOT, 'index.html'), 'rb').read()
asset_html = open(os.path.join(ROOT, 'android/app/src/main/assets/index.html'), 'rb').read()
check('same_asset', root_html == asset_html, 'index.html = assets/index.html (%d bytes)' % len(root_html))

gradle = open(os.path.join(ROOT, 'android/app/build.gradle.kts'), encoding='utf-8').read()
check('ver_code', 'versionCode = 164' in gradle, 'versionCode 138')
check('ver_name', 'versionName = "1.6.4"' in gradle, 'versionName 1.3.8')

print()
if fails:
    print('실패 %d / %d' % (len(fails), checks[0]), fails)
    sys.exit(1)
print('모두 통과 (%d개)' % checks[0])
