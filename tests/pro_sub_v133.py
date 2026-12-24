# -*- coding: utf-8 -*-
"""v133(→v349 갱신) 검사 — Pro 요금제 창 · 출시 요금제 최종안 · 30일 무료 체험 안내

v349(2026-12-24) 출시 요금제 최종안:
  · PRO 1개월 3,900원 (정가 4,900원) · PRO 1년 19,900원 (정가 25,000원) ·
    프리미엄 1년 28,000원 (정가 35,000원) + AI 통화 2시간 티켓
  · AI 통화 충전 60분 1,900원 / 30분 950원 · 평생권 폐지
  · 무료 = 0원 내장 STT + 자동 대화 10회 맛보기
  · 첫 실행부터 30일 Pro 무료 체험 문구 유지 · 미완성 결제 문구 없음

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
try:
    import v290_testlib as _v290tl
    html = _v290tl.inline_modules(html)
except Exception:
    pass


def grab(tag):
    start = html.index('/* ==== ' + tag)
    end = html.index('/* ==== /' + tag)
    end = html.index('*/', end) + 2
    return html[start:end]


block = grab('v133 pro subscription')
m_start = html.index('<div class="promodal" id="proModal"')
m_end = html.index('<div class="promodal" id="packModal"')
pro_modal = html[m_start:m_end]

HARNESS = r'''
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
['proPlanM1','proPlanY1','proPlanP1'].forEach(function(id){ mkEl(id).subs['.ppcheck'] = { textContent: '' }; });
mkEl('proPlans'); mkEl('proSubPayBtn'); mkEl('proPayNote');
mkEl('proModal'); __els['proModal'].hidden = true;
mkEl('proPackNotice'); mkEl('proNoticeHead'); mkEl('proNoticeSub');
mkEl('packModal'); __els['packModal'].hidden = true;
mkEl('mPackNote'); mkEl('mPackVoiceAsk'); __els['mPackVoiceAsk'].hidden = true;
var localStorage = {
  store: {},
  getItem: function(k){ return Object.prototype.hasOwnProperty.call(this.store, k) ? this.store[k] : null; },
  setItem: function(k, v){ this.store[k] = String(v); },
  removeItem: function(k){ delete this.store[k]; }
};
var __toasts = [];
function toast(msg){ __toasts.push(String(msg)); return String(msg); }
function v164T(k, d){ return (d == null) ? String(k) : d; }
function v164F(k, vars, d){
  var s = (d == null) ? String(k) : d;
  if(vars){ for(var kk in vars){ s = s.split('{' + kk + '}').join(String(vars[kk])); } }
  return s;
}
var isProHead = false;
var __packOpened = 0;
var openPackModal = function(){ __packOpened++; $('packModal').hidden = false; return true; };
var fillPackLangSel = function(){};
function t(name, val){ r[name] = val; }
var r = {};
'''

TESTS = r'''
t('plan_keys', PRO_SUB_PLANS.map(function(p){ return p.key; }).join(','));
t('plan_names', PRO_SUB_PLANS.map(function(p){ return p.name; }).join(','));
t('prices', PRO_SUB_PLANS.map(function(p){ return p.price; }).join(','));
t('texts', PRO_SUB_PLANS.map(function(p){ return p.priceText; }).join(','));
t('origs', PRO_SUB_PLANS.map(function(p){ return p.origText; }).join(','));
t('terms', PRO_SUB_PLANS.map(function(p){ return p.term; }).join(' | '));
t('badges', PRO_SUB_PLANS.map(function(p){ return p.badge; }).join(','));
t('bad_key', proPlanByKey('nope').key);
t('bad_key_life', proPlanByKey('life').key);

var pickLog = [];
var allKeys = ['m1', 'y1', 'p1'];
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

localStorage.removeItem(PRO_SUB_KEY);
t('saved_default', proPlanSaved());
t('paint_default', proPlanPaint(proPlanSaved()));
t('y1_on_default', $('proPlanY1').className);
t('m1_off_default', $('proPlanM1').className);

t('pick_p1', proPlanPick('p1'));
t('saved_p1', proPlanSaved());
t('p1_class', $('proPlanP1').className);
t('p1_checked', $('proPlanP1').getAttribute('aria-checked'));
t('p1_pressed', $('proPlanP1').getAttribute('aria-pressed'));
t('y1_class_after', $('proPlanY1').className);
t('y1_checked_after', $('proPlanY1').getAttribute('aria-checked'));
t('p1_check_mark', $('proPlanP1').subs['.ppcheck'].textContent);
t('y1_check_mark', $('proPlanY1').subs['.ppcheck'].textContent);
t('stored', localStorage.getItem(PRO_SUB_KEY));

t('pick_y1', proPlanPick('y1'));
t('saved_y1', proPlanSaved());
t('y1_class_back', $('proPlanY1').className);
t('p1_class_back', $('proPlanP1').className);

proPlanPick('p1');
t('open_web', proSubOpen());
t('modal_hidden', $('proModal').hidden);
t('open_paint', $('proPlanP1').className);
t('notice_head', $('proNoticeHead').textContent);
t('notice_sub', $('proNoticeSub').textContent);
t('paynote_open', $('proPayNote').textContent);

__toasts.length = 0;
t('open_pack', proSubOpen('pack'));
t('pack_toast', __toasts.length ? __toasts[__toasts.length - 1] : '');
t('pack_toast_has', (__toasts[__toasts.length - 1] || '').indexOf('Pro 무료 체험') !== -1);

__toasts.length = 0;
proPlanPick('p1');
t('pay_msg_p1', proSubPay());
t('pay_has_price', t_pay_price('28,000원'));
function t_pay_price(x){ return (r.pay_msg_p1 || '').indexOf(x) !== -1; }
t('pay_no_soon', r.pay_msg_p1.indexOf('곧 열릴') === -1);
t('pay_has_mail', r.pay_msg_p1.indexOf('junseongwon544@gmail.com') !== -1);
t('pay_note', $('proPayNote').textContent);
t('pay_toast', __toasts.length === 1 ? __toasts[0] : ('toasts=' + __toasts.length));
proPlanPick('y1');
t('pay_msg_y1', proSubPay());
proPlanPick('m1');
t('pay_msg_m1', proSubPay());

t('wire', proPlanWire());
localStorage.removeItem(PRO_SUB_KEY);
proPlanPaint(proPlanSaved());
$('proPlanP1').click();
t('click_saved', proPlanSaved());
t('click_class', $('proPlanP1').className);
$('proPlanM1').click();
t('click_m1_saved', proPlanSaved());
t('click_m1_class', $('proPlanM1').className);
$('proPlanY1').click();
t('click_y1_saved', proPlanSaved());
t('click_p1_off', $('proPlanP1').className);
__toasts.length = 0;
$('proSubPayBtn').click();
t('click_pay_toast', __toasts.length === 1 ? __toasts[0] : ('toasts=' + __toasts.length));

isProHead = false;
__els['proModal'].hidden = true;
__els['packModal'].hidden = true;
__toasts.length = 0;
t('top_web_ret', proTopClick());
t('top_web_modal', __els['proModal'].hidden);
t('top_web_pack', __els['packModal'].hidden);
t('top_web_toast', (__toasts[__toasts.length - 1] || ''));

isProHead = true;
__els['proModal'].hidden = true;
__els['packModal'].hidden = true;
t('top_app_ret', proTopClick());
t('top_app_pack', __els['packModal'].hidden);
t('top_app_modal', __els['proModal'].hidden);
t('top_app_opened', __packOpened);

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


print('pro 구독 v133(v349 요금표) 검사 —', path)

# ---------- 요금표 ----------
check('plan_three', got.get('plan_keys') == 'm1,y1,p1', got.get('plan_keys'))
check('plan_names', got.get('plan_names') == 'PRO 1개월,PRO 1년,프리미엄 1년', got.get('plan_names'))
check('prices', got.get('prices') == '3900,19900,28000', got.get('prices'))
check('texts', got.get('texts') == '3,900원,19,900원,28,000원', got.get('texts'))
check('origs', got.get('origs') == '4,900원,25,000원,35,000원', got.get('origs'))
check('terms', all(x in (got.get('terms') or '') for x in ['정가 4,900원', '정가 25,000원', '정가 35,000원', 'AI 통화 2시간 티켓']), got.get('terms'))
check('badges', got.get('badges') == ',추천,BEST', got.get('badges'))
check('bad_key', got.get('bad_key') == 'y1', got.get('bad_key'))
check('bad_key_life_removed', got.get('bad_key_life') == 'y1', got.get('bad_key_life'))
check('pick_each', got.get('pick_each') == 'm1:m1:1/3 y1:y1:1/3 p1:p1:1/3', got.get('pick_each'))

# ---------- 고르기 · 저장 ----------
check('saved_default', got.get('saved_default') == 'y1', got.get('saved_default'))
check('y1_on_default', got.get('y1_on_default') == 'proplan on', got.get('y1_on_default'))
check('m1_off_default', got.get('m1_off_default') == 'proplan', got.get('m1_off_default'))
check('pick_p1', got.get('pick_p1') == 'p1', got.get('pick_p1'))
check('saved_p1', got.get('saved_p1') == 'p1', got.get('saved_p1'))
check('p1_on', got.get('p1_class') == 'proplan on', got.get('p1_class'))
check('p1_aria_checked', got.get('p1_checked') == 'true', got.get('p1_checked'))
check('p1_aria_pressed', got.get('p1_pressed') == 'true', got.get('p1_pressed'))
check('y1_off', got.get('y1_class_after') == 'proplan', got.get('y1_class_after'))
check('y1_aria_off', got.get('y1_checked_after') == 'false', got.get('y1_checked_after'))
check('p1_check_mark', got.get('p1_check_mark') == '✓ 선택됨', repr(got.get('p1_check_mark')))
check('y1_check_clear', got.get('y1_check_mark') == '', repr(got.get('y1_check_mark')))
check('stored_p1', got.get('stored') == 'p1', got.get('stored'))
check('pick_y1_back', got.get('pick_y1') == 'y1' and got.get('saved_y1') == 'y1', got.get('saved_y1'))
check('y1_on_again', got.get('y1_class_back') == 'proplan on', got.get('y1_class_back'))
check('p1_off_again', got.get('p1_class_back') == 'proplan', got.get('p1_class_back'))

# ---------- 창 열기 ----------
check('open_web', got.get('open_web') is True, '')
check('modal_shown', got.get('modal_hidden') is False, '')
check('open_paint_saved', got.get('open_paint') == 'proplan on', got.get('open_paint'))
check('notice_head', '무료 체험이 끝났어요' in (got.get('notice_head') or ''), got.get('notice_head'))
check('notice_sub', all(w in (got.get('notice_sub') or '') for w in ('요금제', '자동 대화 모드', '택시 호출', '공항 혼잡도')), got.get('notice_sub'))
check('paynote_open', '문의' in (got.get('paynote_open') or '') and '곧 열릴' not in (got.get('paynote_open') or ''), got.get('paynote_open'))
check('open_pack', got.get('open_pack') is True, '')
check('pack_toast_text', got.get('pack_toast_has') is True, got.get('pack_toast'))

# ---------- 안내 버튼 ----------
check('pay_msg_p1_price', got.get('pay_has_price') is True, got.get('pay_msg_p1'))
check('pay_msg_no_soon', got.get('pay_no_soon') is True, got.get('pay_msg_p1'))
check('pay_msg_mail', got.get('pay_has_mail') is True, got.get('pay_msg_p1'))
check('pay_note', '28,000원' in (got.get('pay_note') or '') and '곧 열릴' not in (got.get('pay_note') or ''), got.get('pay_note'))
check('pay_one_toast', got.get('pay_toast') and got.get('pay_toast').startswith('💎'), got.get('pay_toast'))
check('pay_y1_price', '19,900원' in (got.get('pay_msg_y1') or ''), got.get('pay_msg_y1'))
check('pay_m1_price', '3,900원' in (got.get('pay_msg_m1') or ''), got.get('pay_msg_m1'))

# ---------- 배선 ----------
check('wire', got.get('wire') is True, '')
check('click_pick_p1', got.get('click_saved') == 'p1', got.get('click_saved'))
check('click_p1_on', got.get('click_class') == 'proplan on', got.get('click_class'))
check('click_m1', got.get('click_m1_saved') == 'm1' and got.get('click_m1_class') == 'proplan on', got.get('click_m1_saved'))
check('click_y1', got.get('click_y1_saved') == 'y1', got.get('click_y1_saved'))
check('click_p1_off', got.get('click_p1_off') == 'proplan', got.get('click_p1_off'))
check('click_pay', got.get('click_pay_toast') and 'Pro 잠금 해제 문의' in got.get('click_pay_toast'), got.get('click_pay_toast'))

# ---------- 📥 클릭 ----------
check('web_ret', got.get('top_web_ret') == 'pro', got.get('top_web_ret'))
check('web_modal_open', got.get('top_web_modal') is False, '잠금 상태에서 요금제 창이 열린다')
check('web_pack_closed', got.get('top_web_pack') is True, '잠금 상태에서는 팩 목록이 열리지 않는다')
check('web_toast_notice', 'Pro 무료 체험' in (got.get('top_web_toast') or ''), got.get('top_web_toast'))
check('app_ret', got.get('top_app_ret') == 'pack', got.get('top_app_ret'))
check('app_pack_open', got.get('top_app_pack') is False, '체험 중·잠금 해제 상태는 팩 관리 창')
check('app_modal_closed', got.get('top_app_modal') is True, '그때는 요금제 창이 안 뜬다')
check('app_opened_once', got.get('top_app_opened') == 1, got.get('top_app_opened'))

# ---------- 마크업 ----------
check('markup_notice', '오픈 기념 Pro 30일 무료 체험 중' in pro_modal, '30일 무료 체험 안내 유지')
check('markup_notice_packs', '오프라인 팩 3종' in pro_modal and 'id="packModal"' in html, '오프라인 팩 안내 유지')
check('markup_m1', 'id="proPlanM1"' in pro_modal and '3,900원' in pro_modal and '정가 4,900원' in pro_modal, 'PRO 1개월 3,900원(정가 4,900원)')
check('markup_y1', 'id="proPlanY1"' in pro_modal and '19,900원' in pro_modal and '정가 25,000원' in pro_modal, 'PRO 1년 19,900원(정가 25,000원)')
check('markup_p1', 'id="proPlanP1"' in pro_modal and '28,000원' in pro_modal and '정가 35,000원' in pro_modal, '프리미엄 1년 28,000원(정가 35,000원)')
check('markup_p1_ticket', 'AI 통화 2시간 티켓' in pro_modal and '프리미엄 1년' in pro_modal, '프리미엄 AI 통화 2시간 티켓')
check('markup_charge', 'id="proChargeNote"' in pro_modal and '60분 1,900원' in pro_modal and '30분 950원' in pro_modal, '통화 충전 60분 1,900원 / 30분 950원')
check('markup_free', 'id="proFreeNote"' in pro_modal and '0원 내장 STT' in pro_modal and '자동 대화 10회 맛보기' in pro_modal, '무료=0원 내장 STT + 자동 대화 10회 맛보기')
check('markup_best', 'BEST' in pro_modal and '추천' in pro_modal, '추천·BEST 뱃지')
check('markup_three_cards', len(re.findall(r'class="proplan[ "]', pro_modal)) == 3, '%d개 카드' % len(re.findall(r'class="proplan[ "]', pro_modal)))
check('markup_lifetime_removed', all(x not in pro_modal for x in ['proPlanY2', 'proPlanLife', '평생 이용권', '30,000원', '>3,800원<', '>14,900원<'])
      and re.search(r'(?<!1)9,900원', pro_modal) is None, '평생·2년 폐지 · 옛 가격 없음')
check('markup_monthly', '월 1,658원' in pro_modal, '1년 = 월 1,658원꼴')
check('markup_pay', 'id="proSubPayBtn"' in pro_modal and 'type="button"' in pro_modal, '안내 버튼은 button')
check('markup_paynote', '곧 열릴 예정' not in pro_modal and 'junseongwon544@gmail.com' in pro_modal, '미완성 결제 문구 없음 · 문의 메일')
check('markup_no_soon_any', '곧 열릴 예정' not in pro_modal and '곧 열릴' not in pro_modal, '요금제 창에 미완성 결제 문구 없음')
low = pro_modal.lower()
check('no_form', '<form' not in low and 'type="submit"' not in low, 'form/submit 없음')
check('no_card_input', '<input' not in low, '카드번호 같은 입력칸 없음')
check('no_card_words', all(w not in pro_modal for w in ('카드번호', 'CVC', '유효기간')), '카드 정보 요구 없음')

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
check('ver_code', 'versionCode = 352' in gradle, 'versionCode 352')
check('ver_name', 'versionName = "1.0.152"' in gradle, 'versionName 1.0.152')

print()
if fails:
    print('실패 %d / %d' % (len(fails), checks[0]), fails)
    sys.exit(1)
print('모두 통과 (%d개)' % checks[0])
