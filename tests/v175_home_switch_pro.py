# -*- coding: utf-8 -*-
"""v175 검사 — 🔄 설정에서 시작 화면 전환 (번역기 ↔ 여행비서) · PRO

준 요청(2026-12-16)
  "설정으로 번역기 화면이랑 비서 화면을 스위칭 할수 있게 해서 유료로 넣장"
  · 설정(#setModal)에 '🔄 시작 화면 전환 (번역기 ↔ 여행비서)' PRO 항목 + 두 버튼
    (🎙️ 번역기 기본 ↔ 🧳 여행비서 기본)
  · localStorage 'jb175_home_mode_v1' 에 저장 · 기본값 translator
  · 🧳 여행비서 기본은 jbRequirePro('homeMode') 로 잠금 · Pro 만료 시 translator 로 안전 폴백
  · 여행비서 기본이면 부팅 직후 여행비서(#aiModal)가 첫 화면
  · 여행비서 화면의 🎙️ 번역기로 버튼(#v175ToTranslator) · 닫기 · 왼쪽 스와이프로 번역기 복귀
  · 설정에서 고르면 지금 화면도 즉시 전환
  · 7개 국어 i18n · 공지 v175 카드 · versionCode 175 / versionName 1.7.6

  python3 tests/v175_home_switch_pro.py [index.html 경로]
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
GRADLE = open(os.path.join(ROOT, 'android', 'app', 'build.gradle.kts'), encoding='utf-8').read()

fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-34s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-34s %s' % (name, detail))


def block(a, b, src=None, start=0):
    src = html if src is None else src
    i = src.find(a, start)
    if i < 0:
        return ''
    j = src.find(b, i)
    if j < 0:
        return ''
    return src[i:j + len(b)]


SET_B = block('<div class="promodal" id="setModal"', '<button type="button" class="proclose" id="setCloseBtn"')
AI_MK = block('<div class="promodal" id="aiModal"', '<!-- ==== v136 📋 주문표')
AI_HEAD = block('<div class="aihead">', '</div>', AI_MK)
DICT_PART = block('var V160_T = {', '  };\n  var V160_LANGS', html, html.find('var V160_T = {'))
LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']

NEW_KEYS = ['v175HomeLab', 'v175HomeTranslator', 'v175HomeAssistant', 'v175HomeDesc',
            'v175ToTranslator', 'v175HomeSaved', 'v175HomeSavedTr']


def langs_of(key):
    m = re.search(r'\n    %s:\{([^\n]*)\}' % key, DICT_PART)
    if not m:
        return {}
    out = {}
    for L in LANGS:
        mm = re.search(r'(?:^|, )%s:(.*?)(?=, (?:%s):|$)' % (L, '|'.join(LANGS)), m.group(1))
        out[L] = mm.group(1).strip().strip("'") if mm else ''
    return out


CORE = '/* ==== v175 🔄 시작 화면 전환 (번역기 ↔ 여행비서) — PRO ===='
JS_START = html.rfind(CORE)
JS_END_MARK = '/* ==== /v175 🔄 시작 화면 전환 (번역기 ↔ 여행비서) — PRO ==== */'
JS_END = html.find(JS_END_MARK, JS_START)
V175_BLOCK = html[JS_START:JS_END + len(JS_END_MARK)] if JS_START >= 0 and JS_END > JS_START else ''

print('v175 검사 —', path)

# ======================================================================
# ① 설정 화면 항목
# ======================================================================
print('\n[① 설정 화면 — 시작 화면 전환 PRO]')
check('set_box', len(SET_B) > 500 and 'id="v175HomeBox"' in SET_B, '%d 바이트' % len(SET_B))
check('set_inside', SET_B.find('id="v175HomeBox"') > SET_B.find('id="floatingBubbleDesc"'), '플로팅 아이콘 아래 칸')
check('set_label', 'id="v175HomeLab"' in SET_B and '>🔄 시작 화면 전환 (번역기 ↔ 여행비서)<' in SET_B,
      '🔄 시작 화면 전환 (번역기 ↔ 여행비서)')
check('set_pro', 'id="v175HomePro"' in SET_B and '>PRO<' in SET_B, 'PRO 배지')
check('set_translator', 'id="v175HomeTranslator"' in SET_B and '>🎙️ 번역기 기본<' in SET_B, '🎙️ 번역기 기본')
check('set_assistant', 'id="v175HomeAssistant"' in SET_B and '>🧳 여행비서 기본<' in SET_B, '🧳 여행비서 기본')
check('set_seg_order', 0 <= SET_B.find('id="v175HomeTranslator"') < SET_B.find('id="v175HomeAssistant"'),
      '번역기 기본 → 여행비서 기본 순서')
check('set_default_on', 'id="v175HomeTranslator" class="v175seg on" aria-pressed="true"' in SET_B
      and 'id="v175HomeAssistant" class="v175seg" aria-pressed="false"' in SET_B,
      '기본 선택 = 번역기 (aria-pressed)')
check('set_desc', 'id="v175HomeDesc"' in SET_B and 'PRO' in block('<p id="v175HomeDesc"', '</p>', SET_B), '설명 + PRO 안내')
check('set_seg_role', 'id="v175HomeSeg" role="group"' in SET_B, '두 버튼 세그먼트 그룹')
check('css_box', '#v175HomeBox .v175seg.on{' in html and '#v175HomeBox .v175pro{' in html, '선택 강조·PRO css')
check('css_to_tr', '.v175toTr{' in html, '🎙️ 번역기로 버튼 css')

# ======================================================================
# ② 여행비서 화면 — 🎙️ 번역기로 버튼
# ======================================================================
print('\n[② 여행비서 화면 — 🎙️ 번역기로]')
check('to_tr_btn', 'id="v175ToTranslator"' in AI_HEAD and '>🎙️ 번역기로<' in AI_HEAD, '🎙️ 번역기로 버튼')
check('to_tr_pos', 0 <= AI_HEAD.find('id="aiModalTitle"') < AI_HEAD.find('id="v175ToTranslator"')
      < AI_HEAD.find('id="aiCloseBtn"'), '제목–번역기로–닫기 순서')
check('to_tr_class', 'class="v175toTr" id="v175ToTranslator"' in AI_HEAD, '버튼 클래스')

# ======================================================================
# ③ 7개 국어 i18n · 공지 v175 카드
# ======================================================================
print('\n[③ 7개 국어 i18n · 공지]')
for k in NEW_KEYS:
    d = langs_of(k)
    ok = all(d.get(L) for L in LANGS) and len(set(d.values())) >= 6
    check('i18n_' + k, ok, d.get('ko', '')[:36])
d_lab = langs_of('v175HomeLab')
check('i18n_lab_ko', d_lab.get('ko') == '🔄 시작 화면 전환 (번역기 ↔ 여행비서)', d_lab.get('ko'))
d_tr = langs_of('v175HomeTranslator')
check('i18n_tr_ko', d_tr.get('ko') == '🎙️ 번역기 기본', d_tr.get('ko'))
d_as = langs_of('v175HomeAssistant')
check('i18n_as_ko', d_as.get('ko') == '🧳 여행비서 기본', d_as.get('ko'))
d_back = langs_of('v175ToTranslator')
check('i18n_back_ko', d_back.get('ko') == '🎙️ 번역기로', d_back.get('ko'))
check('notice_v175_count', html.count('June bee v175') == 7, '공지 v175 카드 7개 국어 (%d)' % html.count('June bee v175'))
ni = html.index('noticeBody:{')
NB = html[ni:html.index("'},", ni)]
check('notice_has_switch', NB.count('시작 화면 전환') >= 1 and NB.count('🎙️ 번역기로') >= 1,
      '공지에 시작 화면 전환 · 번역기로 안내')
check('notice_no_curly', '\u2018' not in NB and '\u2019' not in NB, '공지 사전을 끊는 따옴표 없음')
check('applier_has_v175', all(("txt('%s', '%s')" % (k, k)) in html for k in
      ['v175HomeLab', 'v175HomeTranslator', 'v175HomeAssistant', 'v175HomeDesc', 'v175ToTranslator']),
      'v160ApplyExtraUi 에 v175 문구 배선')
check('applier_tip', "tip('v175ToTranslator', 'v175ToTranslator')" in html, '번역기로 버튼 title 7개 국어')
check('repaint_v175Paint', "'v175Paint'" in block('var repaint = [', '];', html), '언어 바꿀 때 선택 상태 다시 그림')

# ======================================================================
# ④ JS 블록 구조
# ======================================================================
print('\n[④ JS 블록]')
check('blk_v175', len(V175_BLOCK) > 2000, '%d 바이트' % len(V175_BLOCK))
check('key_const', "JB175_HOME_KEY = 'jb175_home_mode_v1'" in V175_BLOCK, "localStorage 키 'jb175_home_mode_v1'")
check('pro_gate', "jbRequirePro('homeMode')" in V175_BLOCK, "jbRequirePro('homeMode')")
check('boot_hook', 'v175Later(function(){' in V175_BLOCK and 'v175Boot()' in V175_BLOCK, '부팅 직후 v175Boot 예약')
check('fallback_js', 'v175HomeModeSafe' in V175_BLOCK and "v175HomeModeSetRaw('translator')" in V175_BLOCK,
      'Pro 만료 → translator 안전 폴백')

# ======================================================================
# ⑤ 실행 검사 (quickjs)
# ======================================================================
print('\n[⑤ 실행 검사 (quickjs)]')
HARNESS = r'''
var __ls = {}, __els = {}, __timers = [], __tid = 1, __calls = [], __proCalls = [], __toasts = [];
var __gate = true, __proUnlocked = true, __lang = 'ko', __aiLocked = false;
function mkEl(id){
  var e = { id:id, textContent:'', innerHTML:'', value:'', hidden:(id==='aiModal'||id==='setModal'||id==='aiConnectModal'),
    title:'', style:{}, _l:{}, _c:{}, attrs:{}, files:null, _clicked:0, offsetWidth:0,
    classList:{ add:function(c){ e._c[c]=1; }, remove:function(c){ delete e._c[c]; }, contains:function(c){ return !!e._c[c]; } },
    addEventListener:function(t,f){ e._l[t]=f; },
    setAttribute:function(k,v){ e.attrs[k]=String(v); }, getAttribute:function(k){ return e.attrs[k] || ''; },
    removeAttribute:function(k){ delete e.attrs[k]; },
    click:function(){ e._clicked++; if(e._l.click) e._l.click(); } };
  __els[id] = e; return e;
}
function $(id){ return __els[id] || mkEl(id); }
var localStorage = {
  getItem:function(k){ return (k in __ls) ? __ls[k] : null; },
  setItem:function(k,v){ __ls[k] = String(v); },
  removeItem:function(k){ delete __ls[k]; }
};
var document = {
  getElementById:function(id){ return __els[id] || mkEl(id); },
  body:{ classList:{ add:function(){}, remove:function(){}, contains:function(){ return false; } } },
  addEventListener:function(){}
};
var window = {};
function setTimeout(fn, ms){ var id=__tid++; __timers.push({ id:id, fn:fn, ms:ms }); return id; }
function clearTimeout(){}
function v160T(k, d){
  var v = __I18N[k] ? __I18N[k][__lang] : null;
  return (v != null) ? v : ((d == null) ? String(k) : d);
}
var __I18N = {
  v175HomeSaved:{ko:'시작 화면을 여행비서로 바꿨어요', en:'Start screen set to Travel assistant'},
  v175HomeSavedTr:{ko:'시작 화면을 번역기로 바꿨어요', en:'Start screen set to Translator'}
};
function jbProUnlocked(){ return __proUnlocked; }
function jbRequirePro(feat){ __proCalls.push(String(feat)); return __gate; }
function toast(m){ __toasts.push(String(m)); }
function openAiModal(){
  __calls.push('openAiModal');
  if(__aiLocked){ __els.aiConnectModal.hidden = false; __calls.push('aiConnectOpen'); return; }
  __els.aiModal.hidden = false;
}
function closeAiModal(){ __calls.push('closeAiModal'); __els.aiModal.hidden = true; }
function aiConnectClose(){ __calls.push('aiConnectClose'); __els.aiConnectModal.hidden = true; }
function applyAiLangUi(){ __calls.push('applyAiLangUi'); }
function paintAiTrialBanner(){ __calls.push('paintAiTrialBanner'); }
function v164WalkNext(){ __calls.push('v164WalkNext'); }
function v165AiSlideIn(){ __calls.push('v165AiSlideIn'); }
function aiHasKey(){ return true; }
function aiShowMain(){ __calls.push('aiShowMain'); }
function aiShowSettings(){ __calls.push('aiShowSettings'); }
['aiModal','setModal','aiConnectModal','setBtn','v175HomeBox','v175HomeTranslator','v175HomeAssistant','v175ToTranslator'].forEach(function(id){ mkEl(id); });
'''

BODY = r'''
var jb175 = window.jb175;
var r = {};
function t(k, v){ r[k] = v; }

/* 1) 기본값 = translator, 저장값 없음 */
t('default_mode', jb175.getMode());
t('key_name', jb175.key);
jb175.paint();
t('paint_default_on', __els.v175HomeTranslator.classList.contains('on') && !__els.v175HomeAssistant.classList.contains('on'));
t('paint_default_aria', __els.v175HomeTranslator.attrs['aria-pressed'] === 'true'
   && __els.v175HomeAssistant.attrs['aria-pressed'] === 'false');

/* 2) 저장값 assistant + Pro 활성 → 부팅 첫 화면이 여행비서 */
__ls['jb175_home_mode_v1'] = 'assistant';
__gate = true; __proUnlocked = true; __aiLocked = false;
__els.aiModal.hidden = true; __calls = [];
t('boot_saved_assistant', jb175.boot());
t('boot_ai_open', __els.aiModal.hidden === false);
t('boot_open_called', __calls.indexOf('openAiModal') >= 0 && __calls.indexOf('v165AiSlideIn') >= 0);
t('boot_assistant_on', __els.v175HomeAssistant.classList.contains('on') && !__els.v175HomeTranslator.classList.contains('on'));

/* 3) 여행비서 화면의 🎙️ 번역기로 → 번역기로 돌아가고, 저장된 기본값은 assistant 유지 */
__els.v175ToTranslator._l.click();
t('to_tr_closed', __els.aiModal.hidden === true && __calls.indexOf('closeAiModal') >= 0);
t('to_tr_keeps_pref', jb175.getMode() === 'assistant' && __ls['jb175_home_mode_v1'] === 'assistant');

/* 4) 설정에서 번역기 기본 선택 → 즉시 번역기 화면 · 저장 translator */
__els.aiModal.hidden = false; __els.setModal.hidden = false; __toasts = [];
__els.v175HomeTranslator._l.click();
t('switch_tr_ok', __ls['jb175_home_mode_v1'] === 'translator');
t('switch_tr_screen', __els.aiModal.hidden === true && __els.setModal.hidden === true);
t('switch_tr_paint', __els.v175HomeTranslator.classList.contains('on') && !__els.v175HomeAssistant.classList.contains('on'));
t('switch_tr_toast', __toasts[__toasts.length - 1]);

/* 5) Pro 잠금 상태에서 여행비서 기본 선택 → 차단 · PRO 안내 호출 · 저장값 유지 */
__gate = false; __proCalls = []; __els.setModal.hidden = false; __els.aiModal.hidden = true; __toasts = [];
var blocked = jb175.switchMode('assistant');
t('gate_blocked', blocked === false);
t('gate_pro_called', __proCalls[__proCalls.length - 1] === 'homeMode');
t('gate_kept_translator', __ls['jb175_home_mode_v1'] === 'translator' && __els.aiModal.hidden === true);
t('gate_still_translator_on', __els.v175HomeTranslator.classList.contains('on') && !__els.v175HomeAssistant.classList.contains('on'));
t('gate_settings_stays', __els.setModal.hidden === false);

/* 6) Pro 활성 상태에서 여행비서 기본 선택 → 설정 닫고 여행비서 화면 즉시 전환 */
__gate = true; __els.setModal.hidden = false; __els.aiModal.hidden = true; __toasts = []; __calls = [];
__els.v175HomeAssistant._l.click();
t('switch_as_ok', __ls['jb175_home_mode_v1'] === 'assistant');
t('switch_as_screen', __els.aiModal.hidden === false && __els.setModal.hidden === true);
t('switch_as_open', __calls.indexOf('openAiModal') >= 0);
t('switch_as_paint', __els.v175HomeAssistant.classList.contains('on') && !__els.v175HomeTranslator.classList.contains('on'));
t('switch_as_toast', __toasts[__toasts.length - 1]);

/* 7) Pro 만료 폴백 — 저장값이 assistant 여도 translator 로 자동 복원 */
__ls['jb175_home_mode_v1'] = 'assistant'; __proUnlocked = false;
t('fallback_safe', jb175.safeMode());
t('fallback_saved', __ls['jb175_home_mode_v1']);
jb175.paint();
t('fallback_paint', __els.v175HomeTranslator.classList.contains('on') && !__els.v175HomeAssistant.classList.contains('on'));
t('fallback_locked_attr', __els.v175HomeAssistant.attrs['data-locked'] === '1');

/* 8) AI 3일 체험이 끝나 openAiModal 이 잠겨도 '여행비서 기본' 화면은 그대로 연다 */
__proUnlocked = true; __aiLocked = true; __els.aiModal.hidden = true; __els.aiConnectModal.hidden = false; __calls = [];
var opened = jb175.openAssistant();
t('ai_locked_open', opened === true && __els.aiModal.hidden === false);
t('ai_locked_connect_closed', __els.aiConnectModal.hidden === true && __calls.indexOf('aiConnectClose') >= 0);
t('ai_locked_main', __calls.indexOf('aiShowMain') >= 0 || __calls.indexOf('aiShowSettings') >= 0);
__aiLocked = false;

/* 9) 설정 버튼을 누르면 만료 폴백을 다시 확인한다 */
__ls['jb175_home_mode_v1'] = 'assistant'; __proUnlocked = false;
__els.setBtn._l.click();
t('setbtn_fallback', __ls['jb175_home_mode_v1'] === 'translator'
   && __els.v175HomeTranslator.classList.contains('on'));

/* 10) 설정을 다시 열어 Pro 활성으로 바꾸면 assistant 저장 가능 */
__proUnlocked = true; __gate = true; __els.setModal.hidden = false;
jb175.switchMode('assistant');
t('again_assistant', __ls['jb175_home_mode_v1'] === 'assistant' && __els.aiModal.hidden === false);

/* 11) 부팅 예약 타이머 (setTimeout 0ms) 가 걸려 있다 */
t('boot_timer', __timers.length >= 1 && __timers[0].ms === 0);

JSON.stringify(r);
'''

JS = HARNESS + '\n' + V175_BLOCK + '\n' + BODY
res = json.loads(quickjs.Context().eval(JS))

check('run_default_mode', res['default_mode'] == 'translator', res['default_mode'])
check('run_key_name', res['key_name'] == 'jb175_home_mode_v1', res['key_name'])
check('run_paint_default_on', res['paint_default_on'] is True, '기본 선택 = 번역기')
check('run_paint_default_aria', res['paint_default_aria'] is True, 'aria-pressed 기본값')
check('run_boot_assistant', res['boot_saved_assistant'] == 'assistant', res['boot_saved_assistant'])
check('run_boot_ai_open', res['boot_ai_open'] is True, '부팅 직후 #aiModal 열림')
check('run_boot_open_called', res['boot_open_called'] is True, 'openAiModal + 슬라이드인')
check('run_boot_assistant_on', res['boot_assistant_on'] is True, '여행비서 기본 선택 표시')
check('run_to_tr_closed', res['to_tr_closed'] is True, '🎙️ 번역기로 → 여행비서 닫힘')
check('run_to_tr_keeps_pref', res['to_tr_keeps_pref'] is True, '기본값은 assistant 그대로')
check('run_switch_tr_ok', res['switch_tr_ok'] is True, '번역기 기본 저장')
check('run_switch_tr_screen', res['switch_tr_screen'] is True, '즉시 번역기 화면 · 설정 닫힘')
check('run_switch_tr_paint', res['switch_tr_paint'] is True, '번역기 버튼 선택 표시')
check('run_switch_tr_toast', res['switch_tr_toast'] == '시작 화면을 번역기로 바꿨어요', res['switch_tr_toast'])
check('run_gate_blocked', res['gate_blocked'] is True, 'Pro 잠금이면 여행비서 기본 차단')
check('run_gate_pro_called', res['gate_pro_called'] is True, "jbRequirePro('homeMode') 호출")
check('run_gate_kept_translator', res['gate_kept_translator'] is True, '저장값 translator 유지 · 화면 안 열림')
check('run_gate_still_translator_on', res['gate_still_translator_on'] is True, '선택 표시 번역기 유지')
check('run_gate_settings_stays', res['gate_settings_stays'] is True, '잠금 시 설정은 열린 채 요금제 안내')
check('run_switch_as_ok', res['switch_as_ok'] is True, '여행비서 기본 저장')
check('run_switch_as_screen', res['switch_as_screen'] is True, '설정 닫고 여행비서 즉시 열림')
check('run_switch_as_open', res['switch_as_open'] is True, 'openAiModal 호출')
check('run_switch_as_paint', res['switch_as_paint'] is True, '여행비서 버튼 선택 표시')
check('run_switch_as_toast', res['switch_as_toast'] == '시작 화면을 여행비서로 바꿨어요', res['switch_as_toast'])
check('run_fallback_safe', res['fallback_safe'] == 'translator', res['fallback_safe'])
check('run_fallback_saved', res['fallback_saved'] == 'translator', '만료 → localStorage 도 translator 로 복원')
check('run_fallback_paint', res['fallback_paint'] is True, '선택 표시도 번역기')
check('run_fallback_locked_attr', res['fallback_locked_attr'] is True, '잠금 상태 표시')
check('run_ai_locked_open', res['ai_locked_open'] is True, 'AI 잠금이어도 여행비서 화면은 첫 화면으로 연다')
check('run_ai_locked_connect_closed', res['ai_locked_connect_closed'] is True, '연결 창은 닫고 여행비서로')
check('run_ai_locked_main', res['ai_locked_main'] is True, '여행비서 메인/설정 칸 표시')
check('run_setbtn_fallback', res['setbtn_fallback'] is True, '설정 열 때 만료 폴백 재확인')
check('run_again_assistant', res['again_assistant'] is True, 'Pro 활성이면 다시 여행비서 기본 가능')
check('run_boot_timer', res['boot_timer'] is True, '부팅 예약 타이머 0ms')

# ======================================================================
# ⑥ 버전 · 문법 · 파일 동일
# ======================================================================
print('\n[⑥ 버전 · 문법 · 파일]')
check('ver_code', 'versionCode = 184' in GRADLE and 'versionCode = 174' not in GRADLE, 'versionCode 175')
check('ver_name', 'versionName = "1.8.4"' in GRADLE, 'versionName 1.7.6')
check('ver_footer', 'June bee Version 1.8.4' in html and 'June bee Version 1.7.4' not in html, '하단 1.7.6')
check('ver_trip', 'id="aiTripVer">June bee Version 1.8.4' in html, '여행 비서 하단 1.7.6')
check('ver_appdict', "appVersion:{ko:'June bee Version 1.8.4'" in html, 'appVersion 1.7.6')
check('ver_marker', "version: '1.7.7'" in html, 'window.jb172 version 1.7.6')
check('assets_same', os.path.exists(ASSETS) and open(ASSETS, 'rb').read() == open(path, 'rb').read(),
      'index.html == assets/index.html')
scripts = re.findall(r'<script(?:\s[^>]*)?>(.*?)</script>', html, re.S)
ok_js, bad = True, ''
for s in scripts:
    if not s.strip():
        continue
    try:
        esprima.parseScript(s)
    except Exception as ex:                       # noqa: BLE001
        ok_js = False
        bad = str(ex)
        break
check('esprima', ok_js, bad or '%d개 script 문법 통과' % len(scripts))

print('\n%d개 검사 · 실패 %d개' % (checks[0], len(fails)))
if fails:
    print('FAILED:', ', '.join(fails))
    sys.exit(1)
print('v175 모든 검사 통과 ✅')
