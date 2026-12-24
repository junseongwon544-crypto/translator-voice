# -*- coding: utf-8 -*-
"""v167 검사 — ① 첫 실행부터 30일 Pro 무료 체험 + PRO 배지 + D-XX + 자동 잠금(새 요금제 창)
              ② 첫 실행부터 3일(72시간) 무료 AI 체험(기본 프록시) + D-X 안내 + 3일 뒤 잠금 · 본인 키 유도
              ③ v349 출시 요금표(PRO 1개월 3,900 · PRO 1년 19,900 · 프리미엄 1년 28,000 + AI 통화 2시간 티켓 · 통화 충전 60분 1,900 / 30분 950 · 평생권 폐지 · 무료 0원 내장 STT + 자동 대화 10회 맛보기) · 미완성 결제 문구 없음

준 요청(2026-12-16)
  · Pro 1개월(30일) 무료 체험 — 기간 중 Pro 기능 모두 열림, 지날 버튼에 PRO 배지, "오픈 기념 Pro 무료 체험 D-XX"
  · 30일 뒤 trialExpired && !isProUnlocked → 잠금, 누르면 새 요금제 안내 창
  · AI 첫 3일 무료 체험(무료 프록시) — "무료 AI 체험 D-X · 3일 후에는 본인 무료 Gemini API 키를 연결해야…"
  · 3일 뒤 본인 키 없으면 프록시 잠금 — "3일 체험이 끝났어요. 요금 없이 쓰려면 본인 무료 Gemini API 키를…"
  · 개발 우회 ?pro=1 · 수동 잠금 해제 localStorage('pro_unlocked_v1') = '1' 유지

  python3 tests/v167_trial_pricing.py [index.html 경로]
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
GRADLE = open(os.path.join(ROOT, 'android/app/build.gradle.kts'), encoding='utf-8').read()
ASSETS = os.path.join(ROOT, 'android/app/src/main/assets/index.html')
KT = open(os.path.join(ROOT, 'android/app/src/main/java/com/junseongwon/translatorvoice/MainActivity.kt'), encoding='utf-8').read()

fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-30s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-30s %s' % (name, detail))


print('v167 체험·잠금·요금표 검사 —', path)


def block(a, b):
    i = html.index(a)
    j = html.index(b, i) + len(b)
    return html[i:j]


def _skip_regex(s, k):
    k += 1
    in_class = False
    n = len(s)
    while k < n:
        c = s[k]
        if c == '\\':
            k += 2
            continue
        if c == '[':
            in_class = True
        elif c == ']':
            in_class = False
        elif c == '/' and not in_class:
            return k
        elif c == '\n':
            return k
        k += 1
    return k


def grab_fn(name):
    m = re.search(r'^  function ' + re.escape(name) + r'\s*\(', html, re.M)
    if not m:
        raise ValueError('함수를 찾지 못함: ' + name)
    i = m.start()
    k = html.index('{', i)
    depth = 0
    n = len(html)
    while k < n:
        c = html[k]
        if c in '"\'':
            q = c
            k += 1
            while k < n and html[k] != q:
                if html[k] == '\\':
                    k += 1
                k += 1
        elif c == '/' and k + 1 < n and html[k + 1] == '/':
            k = html.index('\n', k)
        elif c == '/' and k + 1 < n and html[k + 1] == '*':
            k = html.index('*/', k) + 1
        elif c == '/':
            prev = html[:k].rstrip()[-1:] if k else ''
            if prev in '=(,:!&|?{;[+' or html[:k].rstrip().endswith('return'):
                k = _skip_regex(html, k)
        elif c == '{':
            depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0:
                return html[i:k + 1]
        k += 1
    raise ValueError('괄호가 안 맞음: ' + name)


TRIALS = block('/* ==== v167 trials', '/* ==== /v167 trials ==== */')
V133 = block('/* ==== v133 pro subscription', '/* ==== /v133 pro subscription ==== */')
PREFS = block('/* ==== v147 prefs', '/* ==== /v147 prefs ==== */')
AI_FNS = ['aiUsingProxyOf', 'aiUsingProxy', 'aiIsApp', 'aiUsableOf', 'aiLocked', 'aiHasKey',
          'aiOnboardNeeded', 'aiSyncAutoStatus', 'aiConnectRowPaint', 'callAiProvider']
AI_SRC = '\n'.join(grab_fn(f) for f in AI_FNS)

HARNESS = r'''
var __ls = {};
var localStorage = {
  getItem: function(k){ return Object.prototype.hasOwnProperty.call(__ls, k) ? __ls[k] : null; },
  setItem: function(k, v){ __ls[k] = String(v); },
  removeItem: function(k){ delete __ls[k]; }
};
function seed(k, v){ __ls[k] = String(v); }
function clearStore(){ for(var k in __ls){ delete __ls[k]; } }
var location = { search: '' };
var __now = 1765860000000;               /* 2026-12-16 무렵의 한 시각 */
Date.now = function(){ return __now; };
var __savedPrefs = [];
function aiPrefNative(k, v){ __savedPrefs.push([k, v]); return true; }
function toast(m){ toast.__last = String(m); return String(m); }
function v164T(k, d){ return (d == null) ? String(k) : d; }
function v304T(k, d){ if(k === 'proContact') return '💬 문의: junseongwon544@gmail.com'; return (d == null) ? String(k) : d; }
function v300T(k, d){ if(k === 'proTrialToast') return '🎁 Pro 무료 체험 중이에요'; return (d == null) ? String(k) : d; }
function v304PaintUi(){ return true; }
function v304ProOpenKey(){ return true; }
function v164F(k, vars, d){
  var s = (d == null) ? String(k) : d;
  if(vars){ for(var kk in vars){ s = s.split('{' + kk + '}').join(String(vars[kk])); } }
  return s;
}
var __els = {};
function mkEl(id){
  var e = {
    id: id, hidden: false, textContent: '', className: '', value: '', title: '', placeholder: '',
    attrs: {}, subs: {}, clicks: [], style: {},
    classList: { _s: {},
      toggle: function(c, on){ if(on === undefined) on = !this._s[c]; if(on) this._s[c] = 1; else delete this._s[c]; return !!on; },
      contains: function(c){ return !!this._s[c]; } },
    setAttribute: function(k, v){ this.attrs[k] = String(v); },
    getAttribute: function(k){ return this.attrs[k]; },
    querySelector: function(sel){ return this.subs[sel] || null; },
    addEventListener: function(t, fn){ if(t === 'click') this.clicks.push(fn); },
    click: function(){ for(var i = 0; i < this.clicks.length; i++) this.clicks[i]({ target: this }); }
  };
  __els[id] = e; return e;
}
function $(id){ return __els[id] || null; }
function aiEl(id){ return $(id); }

/* Pro 창 · 체험 배지 · AI 배너 요소 */
['proPlanM1', 'proPlanY1', 'proPlanP1'].forEach(function(id){ mkEl(id).subs['.ppcheck'] = { textContent: '' }; });
['proPlans', 'proSubPayBtn', 'proPayNote', 'proPackNotice', 'proNoticeHead', 'proNoticeSub',
 'proTrialBar', 'proTrialBadge', 'aiTrialBanner', 'aiTrialBannerTx', 'aiTrialBannerBtn',
 'packModal', 'mPackNote', 'mPackVoiceAsk', 'aiConnectRow', 'aiCleanChip',
 'taxiModal', 'airportModal'].forEach(mkEl);
mkEl('proModal'); __els['proModal'].hidden = true;
__els['packModal'].hidden = true;
__els['proTrialBar'].hidden = true;
__els['aiTrialBanner'].hidden = true;
__els['aiTrialBannerBtn'].hidden = true;

var isProHead = false;
var openPackModal = null;
var fillPackLangSel = function(){};

/* AI 쪽 기초 */
var AI_PROXY_URL = 'https://june-bee-ai.junseongwon544.workers.dev';
var AND = null;
var __provider = 'gemini', __key = '', __cf = false;
function getAiProvider(){ return __provider; }
function getAiKey(p){ return __key; }
function getAiKeyRaw(p){ return __key; }
function aiCfReady(){ return __cf; }
function aiStoredGeminiKey(){ return __key; }
function aiOnboardShownAt(){ return 0; }
function aiOnboardMarked(){ return true; }
function aiUiText(k, fb){ return fb; }
function fitAiChip(on){ return on ? '🤖 켜짐' : '🤖 꺼짐'; }
function aiSpeechCleanOn(){ return false; }
function aiSetConnStatus(t){ aiSetConnStatus.last = t; return t; }
function uiT(k){ return ''; }
function aiIsAppX(){ return false; }
var __netCalls = [];
function fetch(u){ __netCalls.push(String(u)); return Promise.reject(new Error('net')); }
var __aiPostCalls = 0;
function aiPostFetch(){ __aiPostCalls++; return Promise.reject(new Error('net')); }
var AI_POST_RETRIES = 2;
var GEMINI_MODELS = ['gemini-3.5-flash-lite'];
var GEMINI_VISION_MODELS = ['gemini-3.8-flash'];
var GEMINI_VISION_MODELS2 = [];
function t(name, val){ r[name] = val; }
var r = {};
'''

# Check static source first
print('\n[① 소스 · 마크업]')
prefs_block = PREFS
check('pref_key_listed', "'june_bee_trial_start_ms'" in prefs_block and "'pro_unlocked_v1'" in prefs_block,
      'JB_PREF_KEYS — 기기 SharedPreferences 복원 목록에 첫 실행 시각·수동 해제 플래그')
check('trial_30d_ms', '30 * 24 * 60 * 60 * 1000' in TRIALS, 'Pro 체험 30일 = 30*24*60*60*1000ms')
check('trial_3d_ms', '3 * 24 * 60 * 60 * 1000' in TRIALS, 'AI 체험 3일 = 3*24*60*60*1000ms')
check('trial_key_name', "var JB_TRIAL_KEY = 'june_bee_trial_start_ms';" in TRIALS, '첫 실행 시각 키')
check('trial_sync_pref', "aiPrefNative(JB_TRIAL_KEY, String(v))" in TRIALS, '기기 SharedPreferences 에도 같이 적음')
check('bypass_pro1', "indexOf('pro=1') !== -1" in TRIALS, '?pro=1 개발 우회 유지')
check('manual_unlock', "localStorage.getItem(JB_PRO_UNLOCK_KEY) === '1'" in TRIALS, '수동 잠금 해제 플래그 유지')
check('pro_badge_css3', "#dialogBtn::after{content:'PRO'" in html
      and "#hubAirportBtn::after{content:'PRO'" in html and '#2563EB' in html,
      'PRO 배지 CSS — 자동 대화 모드 · 공항 혼잡도 파란 배지')
check('pro_badge_pos', '#dialogBtn,#topTaxiBtn,#hubAirportBtn{position:relative}' in html
      and '#dialogBtn::after{' in html and '#hubAirportBtn::after{' in html, '세 버튼에 배지 자리')
check('pro_badge_no_offline', '#proBtn::after' not in html and 'protag' not in html,
      '오프라인 팩 버튼에는 PRO 배지 없음 (v166 그대로)')
bar_mk = html[html.index('<div class="btools" id="bottomToolsBar">'):html.index('<div class="btools" id="bottomToolsBar">') + 2200]
check('trial_bar_markup', 'id="proTrialBar"' in bar_mk and 'id="proTrialBadge"' in bar_mk
      and bar_mk.find('id="recHandle"') < bar_mk.find('id="proTrialBar"'),
      'v168: 맨 밑 줄 녹음기 오른쪽 Pro 체험 배지')
check('ai_banner_markup', 'id="aiTrialBanner"' in html and 'id="aiTrialBannerTx"' in html
      and 'id="aiTrialBannerBtn"' in html, 'AI 화면·설정 상단 무료 체험 배너 요소')
i_pro = html.index('<div class="promodal" id="proModal"')
i_pack = html.index('<div class="promodal" id="packModal"')
pro_markup = html[i_pro:i_pack]
for label, price in [('PRO 1개월', '3,900원'), ('PRO 1년', '19,900원'), ('프리미엄 1년', '28,000원')]:
    check('price_markup_' + label, price in pro_markup, '%s %s' % (label, price))
check('price_markup_orig', all(x in pro_markup for x in ['정가 4,900원', '정가 25,000원', '정가 35,000원']), '정가 3개')
check('price_markup_charge', 'id="proChargeNote"' in pro_markup and '60분 1,900원' in pro_markup and '30분 950원' in pro_markup, '통화 충전')
check('price_markup_free', 'id="proFreeNote"' in pro_markup and '0원 내장 STT' in pro_markup and '자동 대화 10회 맛보기' in pro_markup, '무료 0원 STT + 10회 맛보기')
check('price_markup_lifetime_gone', all(x not in pro_markup for x in ['proPlanY2', 'proPlanLife', '평생 이용권', '>30,000원<', '>3,800원<', '>14,900원<']), '평생·2년 폐지')
check('markup_no_soon', '곧 열릴 예정' not in pro_markup, '미완성 결제 문구 없음')
check('markup_trial_notice', '오픈 기념 Pro 30일 무료 체험 중' in pro_markup, '한 달 무료 체험 안내')
check('markup_ai_note', '무료 AI 키' in pro_markup and '내 키로' in pro_markup, 'AI는 본인 무료 AI 키 방식 표기')
check('edit_pref_keys', 'var JB_PREF_KEYS' in PREFS and all(k in PREFS for k in
      ["'june_bee_trial_start_ms'", "'pro_unlocked_v1'", "'june_bee_device_id'", "'june_bee_trial_device'"]),
      '복원 키 목록에 체험 시작일 · 수동 해제 · 기기 ID 키')
check('android_id_bridge', 'getAndroidId' in TRIALS and "typeof AND.getAndroidId === 'function'" in TRIALS,
      'MainActivity.getAndroidId() 를 페이지가 읽는다')
check('device_hash_key', 'june_bee_trial_device' in TRIALS and 'function jbDeviceHash(' in TRIALS,
      '체험 기록에 기기 해시를 붙인다')
check('gate_fn', 'function jbRequirePro(feature)' in TRIALS and "proSubOpen('pro')" in TRIALS,
      '잠긴 Pro 기능 → 새 요금제 창')
check('gate_dialog_source', "jbRequirePro('dialog')" in html, '자동 대화 모드 진입 잠금')
check('gate_taxi_source', "jbRequirePro('taxi')" in html, '택시 호출 잠금')
check('gate_airport_source', "jbRequirePro('airport')" in html, '공항 혼잡도 잠금')
dialog_click = html[html.index("dialogBtn.addEventListener('click', function(){"):]
dialog_click = dialog_click[:1400]
check('gate_dialog_click', "jbRequirePro('dialog')" in dialog_click and 'dialogOn = true;' in dialog_click,
      '자동 대화 모드 버튼 클릭 맨 앞에서 잠금을 본다')
dialog_start = grab_fn('dialogStart')
check('gate_dialog_start', dialog_start[:1600].find("jbRequirePro('dialog')") >= 0,
      'dialogStart 진입에서도 잠금 (도중 만료 대비)')
check('gate_boot_manual', 'var __jbBootAutoDialog = false;' in html
      and 'dialogOn = false;' in html
      and 'if(__jbBootAutoDialog) setTimeout(dialogStart, 250);' not in html,
      'v348: 부팅 시 자동 대화는 꺼짐이 디폴트(자동 시작 없음)')
check('gate_widget_airport', grab_fn('v166AirportNow').find("jbRequirePro('airport')") >= 0,
      '홈 화면 위젯 공항 진입도 잠금')
check('no_offline_guards', 'typeof jbProUnlocked === \'function\' && !jbProUnlocked()' not in html.split("if(typeof jbRequirePro")[0],
      '오프라인 팩은 30일 체험 잠금 대상이 아니다 (v166 그대로)')
ki = KT.find('fun getAndroidId')
check('kotlin_android_id', ki >= 0 and 'Settings.Secure.ANDROID_ID' in KT and '@JavascriptInterface' in KT[max(0, ki-120):ki+160],
      'MainActivity.kt — Settings.Secure.ANDROID_ID 브리지')

# ================================================================
# ② 시간 흐름 실행 — Pro 30일 · AI 3일
# ================================================================
print('\n[② 30일 Pro 체험 · 3일 AI 체험 — 시간 흐름]')
TESTS_TIME = r'''
var DAY = 24 * 60 * 60 * 1000, T0 = 1765860000000;
clearStore(); __savedPrefs.length = 0; location.search = '';
__now = T0;
t('start_first', jbTrialStartMs(T0));
t('stored_start', localStorage.getItem(JB_TRIAL_KEY));
t('pref_saved', __savedPrefs.length ? __savedPrefs[0].join('=') : '');
t('start_again', jbTrialStartMs(T0 + 5000));
t('stored_same', localStorage.getItem(JB_TRIAL_KEY));
t('pref_trial_count', __savedPrefs.filter(function(p){ return p[0] === JB_TRIAL_KEY; }).length);
t('pref_keys_saved', __savedPrefs.map(function(p){ return p[0]; }).join(','));

t('pro_d0', jbProTrialDaysLeft(T0));
t('pro_active_d0', jbProTrialActive(T0));
t('pro_unlocked_d0', jbProUnlocked(T0));
t('pro_expired_d0', jbProTrialExpired(T0));
t('pro_d29', jbProTrialDaysLeft(T0 + 29 * DAY));
t('pro_active_d29', jbProTrialActive(T0 + 29 * DAY));
t('pro_d30m1', jbProTrialDaysLeft(T0 + 30 * DAY - 1));
t('pro_active_d30m1', jbProTrialActive(T0 + 30 * DAY - 1));
t('pro_d30', jbProTrialDaysLeft(T0 + 30 * DAY));
t('pro_active_d30', jbProTrialActive(T0 + 30 * DAY));
t('pro_unlocked_d30', jbProUnlocked(T0 + 30 * DAY));
t('pro_expired_d30', jbProTrialExpired(T0 + 30 * DAY));

t('ai_d0', jbAiTrialDaysLeft(T0));
t('ai_active_d0', jbAiTrialActive(T0));
t('ai_locked_d0', jbAiTrialLocked(T0));
t('ai_proxy_d0', jbAiProxyAllowed('https://p', T0));
t('ai_d1', jbAiTrialDaysLeft(T0 + 1 * DAY));
t('ai_d2', jbAiTrialDaysLeft(T0 + 2 * DAY));
t('ai_d3m1', jbAiTrialDaysLeft(T0 + 3 * DAY - 1));
t('ai_active_d3m1', jbAiTrialActive(T0 + 3 * DAY - 1));
t('ai_d3', jbAiTrialDaysLeft(T0 + 3 * DAY));
t('ai_locked_d3', jbAiTrialLocked(T0 + 3 * DAY));
t('ai_proxy_d3', jbAiProxyAllowed('https://p', T0 + 3 * DAY));
t('ai_proxy_nourl', jbAiProxyAllowed('', T0));

/* 수동 잠금 해제(pro_unlocked_v1) · 개발 우회(?pro=1) */
seed(JB_PRO_UNLOCK_KEY, '1');
t('manual_pro', jbProUnlocked(T0 + 31 * DAY));
t('manual_expired', jbProTrialExpired(T0 + 31 * DAY));
t('manual_ai', jbAiProxyAllowed('https://p', T0 + 31 * DAY));
t('manual_ai_locked', jbAiTrialLocked(T0 + 31 * DAY));
localStorage.removeItem(JB_PRO_UNLOCK_KEY);
location.search = '?pro=1';
t('bypass_pro', jbProUnlocked(T0 + 31 * DAY));
t('bypass_ai', jbAiProxyAllowed('https://p', T0 + 31 * DAY));
location.search = '';
t('back_locked', jbProUnlocked(T0 + 31 * DAY));

/* 시계를 되돌리거나 첫 실행 시각이 이상해도 시작값을 덮어쓰지 않는다 */
seed(JB_TRIAL_KEY, 'abc');
t('bad_start_replaced', jbTrialStartMs(T0) === T0);

/* v167: Android ID — 앱 데이터를 지워도 유지되는 기기 ID 를 받아 기록한다 */
clearStore(); location.search = ''; __now = T0; __savedPrefs.length = 0;
AND = { ok: true, getAndroidId: function(){ return 'ANDROID_ID_TEST_123'; } };
t('dev_id_android', jbDeviceId());
jbTrialStartMs(T0);
t('dev_hash_saved', localStorage.getItem('june_bee_trial_device'));
t('dev_hash_fn', jbDeviceHash('ANDROID_ID_TEST_123'));
t('dev_pref_saved', __savedPrefs.filter(function(p){ return p[0] === 'june_bee_device_id'; }).map(function(p){ return p[1]; }).join(','));
AND = null;
JSON.stringify(r);
'''
ctx = quickjs.Context()
ctx.eval(HARNESS + '\n' + TRIALS + '\n' + TESTS_TIME)
got = json.loads(ctx.eval('JSON.stringify(r)'))

check('start_first', got.get('start_first') == 1765860000000, str(got.get('start_first')))
check('stored_start', got.get('stored_start') == '1765860000000', str(got.get('stored_start')))
check('pref_saved', got.get('pref_saved') == 'june_bee_trial_start_ms=1765860000000', str(got.get('pref_saved')))
check('start_again_kept', got.get('start_again') == 1765860000000 and got.get('stored_same') == '1765860000000',
      '이미 기록된 첫 실행 시각은 그대로')
check('pref_saved_once', got.get('pref_trial_count') == 1, '기기에는 처음 한 번만 기록 (%s)' % got.get('pref_trial_count'))
check('pref_saved_device', 'june_bee_device_id' in (got.get('pref_keys_saved') or '')
      and 'june_bee_trial_device' in (got.get('pref_keys_saved') or ''), '기기 ID·기기 해시도 SharedPreferences 로 (%s)' % got.get('pref_keys_saved'))
check('pro_d0', got.get('pro_d0') == 30, 'D-%s' % got.get('pro_d0'))
check('pro_active_d0', got.get('pro_active_d0') is True and got.get('pro_unlocked_d0') is True
      and got.get('pro_expired_d0') is False, '첫날 Pro 열림')
check('pro_d29', got.get('pro_d29') == 1 and got.get('pro_active_d29') is True, '29일째 D-1')
check('pro_d30m1', got.get('pro_d30m1') == 1 and got.get('pro_active_d30m1') is True, '30일 직전까지 열림')
check('pro_d30', got.get('pro_d30') == 0 and got.get('pro_active_d30') is False, '30일째 0')
check('pro_locked_d30', got.get('pro_unlocked_d30') is False and got.get('pro_expired_d30') is True,
      '30일 뒤 자동 잠금')
check('ai_d0', got.get('ai_d0') == 3, 'D-%s' % got.get('ai_d0'))
check('ai_open_d0', got.get('ai_active_d0') is True and got.get('ai_locked_d0') is False
      and got.get('ai_proxy_d0') is True, '첫 3일 프록시 열림')
check('ai_d1_d2', got.get('ai_d1') == 2 and got.get('ai_d2') == 1, 'D-2 → D-1')
check('ai_d3m1', got.get('ai_d3m1') == 1 and got.get('ai_active_d3m1') is True, '72시간 직전까지 열림')
check('ai_d3', got.get('ai_d3') == 0 and got.get('ai_locked_d3') is True and got.get('ai_proxy_d3') is False,
      '72시간 뒤 프록시 잠금')
check('ai_proxy_nourl', got.get('ai_proxy_nourl') is False, '주소 없으면 당연히 잠금')
check('manual_pro', got.get('manual_pro') is True and got.get('manual_expired') is False, '수동 잠금 해제는 Pro 열림')
check('manual_ai', got.get('manual_ai') is False and got.get('manual_ai_locked') is True,
      'v168: 수동 Pro 해제와 무관하게 AI 프록시는 3일 뒤 잠금')
check('bypass_pro', got.get('bypass_pro') is True and got.get('bypass_ai') is False,
      'v168: ?pro=1 은 Pro 만 우회 · AI 프록시는 잠금')
check('back_locked', got.get('back_locked') is False, '우회 빼면 다시 잠금')
check('bad_start_replaced', got.get('bad_start_replaced') is True, '이상한 저장값은 첫 실행 시각으로 고침')
check('dev_id_android', got.get('dev_id_android') == 'ANDROID_ID_TEST_123'
      and 'ANDROID_ID_TEST_123' in (got.get('dev_pref_saved') or ''), 'ANDROID_ID 를 그대로 받아 기기에도 적음 (%s)' % got.get('dev_pref_saved'))
check('dev_hash_saved', got.get('dev_hash_saved') == got.get('dev_hash_fn')
      and len(got.get('dev_hash_saved') or '') == 8, '체험 기록에 기기 해시(%s)' % got.get('dev_hash_saved'))

# ================================================================
# ③ Pro UI — 배지 · 잠금 · 요금제 창 · PRO 배지
# ================================================================
print('\n[③ Pro 배지 · 잠금 · 요금제 창]')
TESTS_PRO = r'''
var DAY = 24 * 60 * 60 * 1000, T0 = 1765860000000;
clearStore(); location.search = ''; isProHead = false; __now = T0;
jbTrialStartMs(T0);
jbWireTrialUi();
t('badge_text_d0', paintProTrialBadge());
t('badge_hidden_d0', $('proTrialBar').hidden);
t('badge_days_d0', jbProTrialDaysLeft());

/* 첫날(웹): 📥 는 v166 그대로 요금제 창 — 오프라인 팩은 30일 잠금 3기능이 아니다 */
__els['proModal'].hidden = true; __els['packModal'].hidden = true;
t('top_d0', proTopClick());
t('pack_hidden_d0', $('packModal').hidden);
t('promodal_hidden_d0', $('proModal').hidden);
/* 앱(Pro 껍데기)에서는 예전처럼 팩 관리 창 */
isProHead = true;
__els['proModal'].hidden = true; __els['packModal'].hidden = true;
t('top_app_d0', proTopClick());
t('app_pack_hidden_d0', $('packModal').hidden);
t('app_promodal_hidden_d0', $('proModal').hidden);
isProHead = false;
/* 첫 30일: 3기능 잠금 통과 */
__els['proModal'].hidden = true;
t('gate_dialog_d0', jbRequirePro('dialog'));
t('gate_taxi_d0', jbRequirePro('taxi'));
t('gate_airport_d0', jbRequirePro('airport'));
t('gate_modal_d0', $('proModal').hidden);

/* 배지 클릭 → 요금제 창 (체험 중 안내) */
$('proModal').hidden = true;
$('proTrialBadge').click();
t('badge_click_pro', $('proModal').hidden);
t('notice_head_d0', $('proNoticeHead').textContent);
t('notice_sub_d0', $('proNoticeSub').textContent);
t('paynote_d0', $('proPayNote').textContent);

/* 30일 뒤: 잠금 → 📥 누르면 요금제 창 + 체험 종료 안내 */
__now = T0 + 30 * DAY;
/* 30일 뒤: 3기능 모두 잠금 → 요금제 창 + 안내 */
__els['proModal'].hidden = true; toast.__last = '';
t('gate_dialog_d30', jbRequirePro('dialog'));
t('gate_modal_d30', $('proModal').hidden);
t('gate_toast_d30', toast.__last);
__els['proModal'].hidden = true;
t('gate_taxi_d30', jbRequirePro('taxi'));
t('gate_airport_d30', jbRequirePro('airport'));
__els['proModal'].hidden = true; __els['packModal'].hidden = true;
t('badge_text_d30', paintProTrialBadge());
t('badge_expired_cls', $('proTrialBadge').classList.contains('expired'));
t('badge_hidden_d30', $('proTrialBar').hidden);
toast.__last = '';
t('top_d30', proTopClick());
t('promodal_shown_d30', $('proModal').hidden);
t('pack_kept_d30', $('packModal').hidden);
t('toast_d30', toast.__last);
t('notice_head_d30', $('proNoticeHead').textContent);
t('notice_sub_d30', $('proNoticeSub').textContent);
t('paynote_d30', $('proPayNote').textContent);
t('plan_painted_y1', $('proPlanY1').className);

/* 수동 잠금 해제: 다시 열리고 배지는 숨는다 */
seed(JB_PRO_UNLOCK_KEY, '1');
t('badge_hidden_manual', paintProTrialBadge());
t('bar_hidden_manual', $('proTrialBar').hidden);
__els['proModal'].hidden = true;
t('gate_manual_d30', jbRequirePro('dialog'));
t('gate_manual_modal_hidden', $('proModal').hidden);
localStorage.removeItem(JB_PRO_UNLOCK_KEY);

/* 새 요금표 — 고르기 · 안내 버튼 */
proPlanPick('m1'); t('pick_m1_saved', proPlanSaved());
proPlanPick('p1'); t('pick_p1_saved', proPlanSaved());
var payP1 = proSubPay(); t('pay_p1', payP1);
proPlanPick('y1'); t('pay_y1', proSubPay());
proPlanPick('m1'); t('pay_m1', proSubPay());
JSON.stringify(r);
'''
ctx2 = quickjs.Context()
ctx2.eval(HARNESS + '\n' + TRIALS + '\n' + V133 + '\n' + TESTS_PRO)
got2 = json.loads(ctx2.eval('JSON.stringify(r)'))

check('badge_d0_text', got2.get('badge_text_d0') == '체험 D-30',
      got2.get('badge_text_d0'))
check('badge_d0_shown', got2.get('badge_hidden_d0') is False, '체험 중 배지 보임')
check('open_d0_web_pro', got2.get('top_d0') == 'pro' and got2.get('promodal_hidden_d0') is False
      and got2.get('pack_hidden_d0') is True, '웹 📥 는 v166 그대로 요금제 창')
check('open_d0_app_pack', got2.get('top_app_d0') == 'pack' and got2.get('app_pack_hidden_d0') is False
      and got2.get('app_promodal_hidden_d0') is True, '앱 껍데기는 예전처럼 팩 관리 창')
check('gate_d0_all_open', got2.get('gate_dialog_d0') is True and got2.get('gate_taxi_d0') is True
      and got2.get('gate_airport_d0') is True and got2.get('gate_modal_d0') is True, '첫 30일 3기능 모두 열림')
check('badge_click_opens', got2.get('badge_click_pro') is False, '배지 누르면 요금제 창')
check('notice_active', '30일 무료 체험 중' in (got2.get('notice_head_d0') or '')
      and '자동 대화 모드' in (got2.get('notice_sub_d0') or '')
      and '택시 호출' in (got2.get('notice_sub_d0') or '')
      and '공항 혼잡도' in (got2.get('notice_sub_d0') or ''), got2.get('notice_head_d0'))
check('paynote_active', '문의' in (got2.get('paynote_d0') or '')
      and '곧 열릴' not in (got2.get('paynote_d0') or ''), got2.get('paynote_d0'))
check('badge_d30_text', got2.get('badge_text_d30') == '체험 종료', got2.get('badge_text_d30'))
check('badge_d30_cls', got2.get('badge_expired_cls') is True and got2.get('badge_hidden_d30') is False,
      '체험 종료 배지 스타일')
check('locked_d30_modal', got2.get('top_d30') == 'pro' and got2.get('promodal_shown_d30') is False
      and got2.get('pack_kept_d30') is True, '30일 뒤 잠금 → 요금제 창')
check('locked_d30_toast', 'Pro 무료 체험' in (got2.get('toast_d30') or ''), got2.get('toast_d30'))
check('gate_d30_all_locked', got2.get('gate_dialog_d30') is False and got2.get('gate_taxi_d30') is False
      and got2.get('gate_airport_d30') is False and got2.get('gate_modal_d30') is False,
      '30일 뒤 3기능 모두 잠금')
check('gate_d30_toast', 'Pro 무료 체험' in (got2.get('gate_toast_d30') or ''), got2.get('gate_toast_d30'))
check('gate_manual_open', got2.get('gate_manual_d30') is True
      and got2.get('gate_manual_modal_hidden') is True, '수동 잠금 해제면 3기능 다시 열림')
check('notice_expired', '무료 체험이 끝났어요' in (got2.get('notice_head_d30') or ''), got2.get('notice_head_d30'))
check('notice_expired_sub', '자동 대화 모드' in (got2.get('notice_sub_d30') or '')
      and '택시 호출' in (got2.get('notice_sub_d30') or '')
      and '공항 혼잡도' in (got2.get('notice_sub_d30') or ''), got2.get('notice_sub_d30'))
check('paynote_expired', 'Pro 잠금' in (got2.get('paynote_d30') or ''), got2.get('paynote_d30'))
check('plan_default_y1', got2.get('plan_painted_y1') == 'proplan on', '기본 선택 1년')
check('manual_hides_badge', got2.get('badge_hidden_manual') == '' and got2.get('bar_hidden_manual') is True,
      '수동 잠금 해제면 배지 숨김')
check('plan_pick_m1', got2.get('pick_m1_saved') == 'm1', got2.get('pick_m1_saved'))
check('plan_pick_p1', got2.get('pick_p1_saved') == 'p1', got2.get('pick_p1_saved'))
check('pay_p1_price', '28,000원' in (got2.get('pay_p1') or '') and '곧 열릴' not in (got2.get('pay_p1') or ''), got2.get('pay_p1'))
check('pay_y1_price', '19,900원' in (got2.get('pay_y1') or ''), got2.get('pay_y1'))
check('pay_m1_price', '3,900원' in (got2.get('pay_m1') or ''), got2.get('pay_m1'))

# ================================================================
# ④ AI 프록시 잠금 · 본인 키 · 배너 문구
# ================================================================
print('\n[④ AI 3일 체험 · 잠금 · 본인 키 · 배너]')
TESTS_AI = r'''
var DAY = 24 * 60 * 60 * 1000, T0 = 1765860000000;
function reset(){ clearStore(); location.search = ''; __provider = 'gemini'; __key = ''; __cf = false; AND = null; __netCalls.length = 0; __aiPostCalls = 0; __now = T0; }
reset(); jbTrialStartMs(T0);

/* 첫 3일 — 웹에서도 키 없이 기본 프록시 사용 */
t('d0_using_proxy_web', aiUsingProxy());
t('d0_locked_web', aiLocked());
t('d0_has_proxy_of_web', aiUsingProxyOf(AI_PROXY_URL, 'gemini', '', false));
t('d0_usable_web', aiUsableOf(AI_PROXY_URL, 'gemini', '', false));
aiSyncAutoStatus(); t('d0_status', aiSetConnStatus.last);
t('d0_row', aiConnectRowPaint());
t('d0_onboard', aiOnboardNeeded());
t('d0_banner', paintAiTrialBanner());
t('d0_banner_tx', $('aiTrialBannerTx').textContent);
t('d0_banner_hidden', $('aiTrialBanner').hidden);
t('d0_banner_btn_hidden', $('aiTrialBannerBtn').hidden);

/* 3일 — 잠금 */
__now = T0 + 3 * DAY;
t('d3_using_proxy_web', aiUsingProxy());
t('d3_locked_web', aiLocked());
t('d3_has_proxy_of_web', aiUsingProxyOf(AI_PROXY_URL, 'gemini', '', false));
aiSyncAutoStatus(); t('d3_status', aiSetConnStatus.last);
t('d3_row', aiConnectRowPaint());
t('d3_onboard', aiOnboardNeeded());
t('d3_banner', paintAiTrialBanner());
t('d3_banner_tx', $('aiTrialBannerTx').textContent);
t('d3_banner_hidden', $('aiTrialBanner').hidden);
t('d3_banner_btn_hidden', $('aiTrialBannerBtn').hidden);
t('d3_banner_btn_text', $('aiTrialBannerBtn').textContent);
t('d3_chip', '');

/* 잠긴 뒤 프록시 호출은 no_key 로 즉시 막힌다 (네트워크 0회) */
callAiProvider('안녕', '').then(function(){ r.d3_call_err = 'RESOLVED'; }, function(e){ r.d3_call_err = e && e.message; });
t('d3_net', __netCalls.length + __aiPostCalls);

/* 본인 Gemini 키를 넣으면 잠금 해제 · 프록시는 안 쓴다 */
__key = 'AIzaMINEKEY';
t('d3_key_locked', aiLocked());
t('d3_key_proxy', aiUsingProxy());
t('d3_key_proxy_of', aiUsingProxyOf(AI_PROXY_URL, 'gemini', __key, false));
t('d3_key_usable', aiUsableOf(AI_PROXY_URL, 'gemini', __key, false));
t('d3_key_banner', paintAiTrialBanner());
t('d3_key_banner_hidden', $('aiTrialBanner').hidden);

/* 수동 잠금 해제 · ?pro=1 이면 키 없이도 프록시 */
__key = '';
seed(JB_PRO_UNLOCK_KEY, '1');
t('manual_proxy', aiUsingProxy());
t('manual_locked', aiLocked());
t('manual_banner_hidden', paintAiTrialBanner());
t('manual_bar_hidden', $('aiTrialBanner').hidden);
localStorage.removeItem(JB_PRO_UNLOCK_KEY);
location.search = '?pro=1';
t('bypass_proxy', aiUsingProxy());
t('bypass_locked', aiLocked());

/* 3일 체험 중 배너는 D-X 를 바꿔 보여 준다 */
location.search = ''; __key = ''; __now = T0 + 1 * DAY;
t('d1_banner', paintAiTrialBanner());
'''
ctx3 = quickjs.Context()
ctx3.eval(HARNESS + '\n' + TRIALS + '\n' + AI_SRC + '\n' + TESTS_AI)
while ctx3.execute_pending_job():
    pass
got3 = json.loads(ctx3.eval('JSON.stringify(r)'))

check('ai_d0_proxy_web', got3.get('d0_using_proxy_web') is True and got3.get('d0_locked_web') is False
      and got3.get('d0_has_proxy_of_web') is True and got3.get('d0_usable_web') is True,
      '3일 체험 중 웹도 프록시 사용')
check('ai_d0_status', '무료 AI 체험 D-3' in (got3.get('d0_status') or ''), got3.get('d0_status'))
check('ai_d0_row', '무료 체험 D-3' in (got3.get('d0_row') or ''), got3.get('d0_row'))
check('ai_d0_onboard_off', got3.get('d0_onboard') is False, '체험 중에는 키 안내 창을 띄우지 않는다')
check('ai_d0_banner', got3.get('d0_banner_hidden') is False
      and '무료 AI 체험 D-3' in (got3.get('d0_banner_tx') or '')
      and '3일 후에는 본인 무료 Gemini API 키를 연결해야 계속 쓸 수 있어요' in (got3.get('d0_banner_tx') or ''),
      got3.get('d0_banner_tx'))
check('ai_d0_banner_btn', got3.get('d0_banner_btn_hidden') is False,
      'v178: 체험 중에도 🔑 무료 Gemini 키 연결하기 버튼은 늘 보인다')
check('ai_d3_proxy_web', got3.get('d3_using_proxy_web') is False and got3.get('d3_locked_web') is True
      and got3.get('d3_has_proxy_of_web') is False, '3일 뒤 프록시 잠금')
check('ai_d3_status', 'AI 연결 필요' in (got3.get('d3_status') or ''), got3.get('d3_status'))
check('ai_d3_row', 'AI 연결 필요' in (got3.get('d3_row') or ''), got3.get('d3_row'))
check('ai_d3_onboard', got3.get('d3_onboard') is True, '3일 뒤 키 안내를 다시 띄운다')
check('ai_d3_banner', got3.get('d3_banner_hidden') is False
      and got3.get('d3_banner_tx') == '3일 체험이 끝났어요. 요금 없이 쓰려면 본인 무료 Gemini API 키를 연결해 주세요',
      got3.get('d3_banner_tx'))
check('ai_d3_banner_btn', got3.get('d3_banner_btn_hidden') is False
      and '무료 Gemini 키 연결하기' in (got3.get('d3_banner_btn_text') or ''),
      got3.get('d3_banner_btn_text'))
check('ai_d3_chip_removed', 'function paintAiCleanChip' not in html and 'function toggleAiCleanChip' not in html, 'v242: 🤖 말 보정 칩 제거됨')
check('ai_d3_call_blocked', got3.get('d3_call_err') == 'no_key', '잠금 후 callAiProvider → no_key (%s)' % got3.get('d3_call_err'))
check('ai_d3_no_network', got3.get('d3_net') == 0, '프록시·네트워크 호출 0회 (%s)' % got3.get('d3_net'))
check('ai_key_unlocks', got3.get('d3_key_locked') is False and got3.get('d3_key_proxy') is False
      and got3.get('d3_key_proxy_of') is False and got3.get('d3_key_usable') is True,
      '본인 키를 넣으면 직접 호출')
check('ai_key_banner_hidden', got3.get('d3_key_banner') == '' and got3.get('d3_key_banner_hidden') is True,
      '키가 있으면 배너 숨김')
check('ai_manual_bypass', got3.get('manual_proxy') is False and got3.get('manual_locked') is True
      and got3.get('manual_bar_hidden') is False and '3일 체험이 끝났어요' in (got3.get('manual_banner_hidden') or ''),
      'v168: 수동 Pro 해제여도 AI 프록시 잠김 · 체험 만료 안내 보임')
check('ai_pro1_bypass', got3.get('bypass_proxy') is False and got3.get('bypass_locked') is True,
      'v168: ?pro=1 이어도 AI 프록시 잠김')
check('ai_d1_banner', '무료 AI 체험 D-2' in (got3.get('d1_banner') or ''), got3.get('d1_banner'))

# ================================================================
# ④-b 택시 호출 · 공항 혼잡도 진입 잠금 — 실제 함수 실행
# ================================================================
print('\n[④-b 택시 호출 · 공항 혼잡도 — 진입 잠금]')
TAXI_FN = grab_fn('taxiOpen')
AIR_FN = grab_fn('v163ApOpenModal')
EXTRA_HARNESS = r"""
var document = { body: { classList: { add: function(){}, remove: function(){} } } };
var taxiCc = '', taxiManual = false, taxiLast = null;
function taxiNormalizeCc(v){ return String(v || '').toUpperCase(); }
function taxiHere(){ return 'TH'; }
function taxiPaint(){}
function taxiWatchGeo(){}
function taxiMapPreview(){}
function v157MuteSpeech(){}
var apCc = '';
function v163ApFind(){ return false; }
function v163ApPaint(){}
function v163ApPaintHint(){}
function v163ApPaintCard(){}
"""
TESTS_G = r"""
var DAY = 24 * 60 * 60 * 1000, T0 = 1765860000000;
clearStore(); location.search = ''; __now = T0; jbTrialStartMs(T0);

/* 첫 30일: 택시·공항 혼잡도 정상 열림 */
$('taxiModal').hidden = true; $('proModal').hidden = true;
t('taxi_d0_ret', taxiOpen(''));
t('taxi_d0_hidden', $('taxiModal').hidden);
$('airportModal').hidden = true; $('proModal').hidden = true;
t('airport_d0_ret', v163ApOpenModal(''));
t('airport_d0_hidden', $('airportModal').hidden);

/* 30일 뒤: 잠금 + 요금제 창 + 안내 */
__now = T0 + 30 * DAY;
$('taxiModal').hidden = true; $('proModal').hidden = true; toast.__last = '';
t('taxi_d30_ret', taxiOpen(''));
t('taxi_d30_hidden', $('taxiModal').hidden);
t('taxi_d30_modal', $('proModal').hidden);
t('taxi_d30_toast', toast.__last);
$('airportModal').hidden = true; $('proModal').hidden = true; toast.__last = '';
t('airport_d30_ret', v163ApOpenModal(''));
t('airport_d30_hidden', $('airportModal').hidden);
t('airport_d30_modal', $('proModal').hidden);
t('airport_d30_toast', toast.__last);

/* 수동 잠금 해제 · ?pro=1이면 다시 열림 */
seed(JB_PRO_UNLOCK_KEY, '1');
$('taxiModal').hidden = true; $('proModal').hidden = true;
t('taxi_manual_ret', taxiOpen(''));
t('taxi_manual_hidden', $('taxiModal').hidden);
t('taxi_manual_modal', $('proModal').hidden);
$('airportModal').hidden = true;
t('airport_manual_ret', v163ApOpenModal(''));
t('airport_manual_hidden', $('airportModal').hidden);
localStorage.removeItem(JB_PRO_UNLOCK_KEY);
location.search = '?pro=1';
$('taxiModal').hidden = true;
t('taxi_bypass_ret', taxiOpen(''));
t('taxi_bypass_hidden', $('taxiModal').hidden);
location.search = '';
JSON.stringify(r);
"""
ctx4 = quickjs.Context()
ctx4.eval(HARNESS + '\n' + EXTRA_HARNESS + '\n' + TRIALS + '\n' + V133 + '\n' + TAXI_FN + '\n' + AIR_FN + '\n' + TESTS_G)
got4 = json.loads(ctx4.eval('JSON.stringify(r)'))

check('taxi_d0_open', got4.get('taxi_d0_ret') is True and got4.get('taxi_d0_hidden') is False,
      '첫 30일 택시 호출 열림')
check('airport_d0_open', got4.get('airport_d0_ret') is True and got4.get('airport_d0_hidden') is False,
      '첫 30일 공항 혼잡도 열림')
check('taxi_d30_locked', got4.get('taxi_d30_ret') is False and got4.get('taxi_d30_hidden') is True
      and got4.get('taxi_d30_modal') is False, '30일 뒤 택시 호출 잠금 → 요금제 창')
check('taxi_d30_toast', 'Pro 무료 체험' in (got4.get('taxi_d30_toast') or ''), got4.get('taxi_d30_toast'))
check('airport_d30_locked', got4.get('airport_d30_ret') is False and got4.get('airport_d30_hidden') is True
      and got4.get('airport_d30_modal') is False, '30일 뒤 공항 혼잡도 잠금 → 요금제 창')
check('airport_d30_toast', 'Pro 무료 체험' in (got4.get('airport_d30_toast') or ''), got4.get('airport_d30_toast'))
check('taxi_manual_open', got4.get('taxi_manual_ret') is True and got4.get('taxi_manual_hidden') is False
      and got4.get('taxi_manual_modal') is True, '수동 잠금 해제면 택시 다시 열림')
check('airport_manual_open', got4.get('airport_manual_ret') is True and got4.get('airport_manual_hidden') is False,
      '수동 잠금 해제면 공항 혼잡도 다시 열림')
check('taxi_bypass_open', got4.get('taxi_bypass_ret') is True and got4.get('taxi_bypass_hidden') is False,
      '?pro=1 우회면 택시 열림')

# ================================================================
# ⑤ 소스 확인 — 프록시 잠금 가드 · 키 연결 창 안내 · 첫 실행 기록
# ================================================================
print('\n[⑤ 소스 가드]')
check('src_proxy_guard', "if(typeof jbAiProxyAllowed === 'function' && !jbAiProxyAllowed(AI_PROXY_URL)) return Promise.reject(new Error('ai_trial_expired'));" in html,
      'proxyReq — 잠금 뒤 프록시 호출 차단')
check('src_fallback_guard', "if(typeof jbAiProxyAllowed === 'function' && !jbAiProxyAllowed(AI_PROXY_URL)) throw err;" in html,
      '폴백도 체험 종료 뒤에는 프록시로 안 넘어감')
check('src_no_key_reject', "if(!useProxy && !key) return Promise.reject(new Error('no_key'));" in html,
      '키 없고 프록시 잠금이면 no_key')
check('src_expired_copy', '3일 체험이 끝났어요. 요금 없이 쓰려면 본인 무료 Gemini API 키를 연결해 주세요' in html,
      '3일 종료 안내 문구')
check('src_connect_expired', "d.textContent = v164T('aiTrialExpired'" in html,
      '키 연결 창이 3일 종료 안내를 보여 준다')
check('src_connect_guide', 'id="aiConnectGuideImg"' in html and 'id="aiConnectKeyInput"' in html,
      '무료 Gemini 키 발급 가이드 이미지 · 키 입력칸으로 이어진다')
check('src_ai_banner_btn_wire', "ab.addEventListener('click'" in TRIALS and "aiConnectOpen(false)" in TRIALS,
      '배너 버튼 → 무료 키 연결 창')
check('src_pro_badge_wire', "b.addEventListener('click'" in TRIALS and 'proSubOpen(' in TRIALS,
      '체험 배지 → 요금제 창')
check('src_onboard_skip', "if(typeof jbAiTrialActive === 'function' && jbAiTrialActive()) return false;" in html,
      '체험 중에는 첫 실행 키 안내 창을 건너뛴다')
check('src_three_gates', all(x in html for x in ["jbRequirePro('dialog')", "jbRequirePro('taxi')", "jbRequirePro('airport')"]),
      '잠금 대상 3기능 — 자동모드 번역 · 택시 호출 · 공항 혼잡도')
check('src_pro_modal_trial_copy', '오픈 기념 Pro 30일 무료 체험 중' in pro_markup and '자동 대화 모드' in pro_markup
      and '택시 호출' in pro_markup and '공항 혼잡도' in pro_markup, '요금제 창이 3기능을 Pro 로 안내')

# ═══════════════════════════════════════════════════════════════
# ⑥ 버전 · 문법 · 두 파일 동일
# ═══════════════════════════════════════════════════════════════
print('\n[⑥ 버전 · 문법 · 파일]')
check('ver_code', 'versionCode = 349' in GRADLE, 'versionCode 349')
check('ver_name', 'versionName = "1.0.149"' in GRADLE, 'versionName 1.0.149')
check('ver_footer', 'June bee Version 1.0.149' in html, 'June bee Version 1.0.149')
syntax_ok = True
for mm in re.finditer(r'<script(?:\s[^>]*)?>(.*?)</script>', html, re.S):
    if not mm.group(1).strip():
        continue
    try:
        esprima.parseScript(mm.group(1))
    except Exception as ex:
        syntax_ok = False
        print('  esprima:', ex)
        break
check('esprima', syntax_ok, 'JS 문법 통과')
root = open(os.path.join(ROOT, 'index.html'), 'rb').read()
asset = open(ASSETS, 'rb').read()
check('same_asset', root == asset, 'index.html = assets/index.html (%d bytes)' % len(root))

print()
if fails:
    print('실패 %d / %d' % (len(fails), checks[0]), fails)
    sys.exit(1)
print('모두 통과 (%d개)' % checks[0])
