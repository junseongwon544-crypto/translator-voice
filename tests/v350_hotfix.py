#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v350 핫픽스 검사 — June bee v350 (1.0.150 / versionCode 350)
  python3 tests/v350_hotfix.py

  P1-1  Play 앱 모드(jbPlayApp) #proModal 가격 노출 차단 — jbPlayFreePaint 숨김 목록에
        proChargeNote · proFreeNote 추가 (원화 가격·결제 문구 0건)
  P2-1  비한국어 요금제 카드 클릭 직후 즉시 번역 — modules/v349-fixes.js #proPlans 클릭 위임(0ms)
  P2-2  관리자 키 없음 → adminKey()/admKey() 가 '' (문자열 'null' 금지) · withAdmin 헤더 없음
  P1-1(노라)  #proModal 레거시 5요소 7개 국어 번역 (비한국어 한글 0건)
  버전 1.0.150 / 350 · 공지 v350 7개 국어 · index ≤ 4,290,000 B · assets SHA · esprima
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
HTML_PATH = os.path.join(ROOT, 'index.html')
ASSETS_DIR = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
MOD_DIR = os.path.join(ROOT, 'modules')
GRADLE_TXT = open(os.path.join(ROOT, 'android', 'app', 'build.gradle.kts'), encoding='utf-8').read()
html = open(HTML_PATH, encoding='utf-8').read()
NOTICES = open(os.path.join(MOD_DIR, 'notices.js'), encoding='utf-8').read()
V160 = open(os.path.join(MOD_DIR, 'v160-i18n.js'), encoding='utf-8').read()
V347A = open(os.path.join(MOD_DIR, 'v347-admin.js'), encoding='utf-8').read()
V348M = open(os.path.join(MOD_DIR, 'v348-meet.js'), encoding='utf-8').read()
V349 = open(os.path.join(MOD_DIR, 'v349-fixes.js'), encoding='utf-8').read()
V318 = open(os.path.join(MOD_DIR, 'v318-stereo-tier.js'), encoding='utf-8').read()
V337 = open(os.path.join(MOD_DIR, 'v337-mode-and-keepalive.js'), encoding='utf-8').read()
V339 = open(os.path.join(MOD_DIR, 'v339-keep-and-layout.js'), encoding='utf-8').read()
V340 = open(os.path.join(MOD_DIR, 'v340-perf-throttle.js'), encoding='utf-8').read()
V341F = open(os.path.join(MOD_DIR, 'v341-final-fixes.js'), encoding='utf-8').read()
V341Q = open(os.path.join(MOD_DIR, 'v341-qr-share.js'), encoding='utf-8').read()
ERRREP = open(os.path.join(MOD_DIR, 'v342-beechat-error-report.js'), encoding='utf-8').read()

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]')
checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-50s %s' % (name, str(detail)[:150]))
    else:
        fails.append(name)
        print('  FAIL %-50s %s' % (name, str(detail)[:300]))


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def grab_fn(src, name):
    m = re.search(r'^\s*function ' + re.escape(name) + r'\s*\(', src, re.M)
    if not m:
        raise ValueError('함수를 찾지 못함: ' + name)
    i = m.start()
    k = src.index('{', i)
    depth, n = 0, len(src)
    while k < n:
        c = src[k]
        if c in '"\'':
            q = c
            k += 1
            while k < n and src[k] != q:
                if src[k] == '\\':
                    k += 1
                k += 1
        elif c == '{':
            depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0:
                return src[i:k + 1]
        k += 1
    raise ValueError('괄호가 안 맞음: ' + name)


print('\n[① 버전 350 / 1.0.150 · 공지 v350 7개 국어 · index 4.29MB · assets SHA · esprima]')
check('build.gradle.kts versionCode 350 · versionName "1.0.150"',
      re.search(r'versionCode\s*=\s*350\b', GRADLE_TXT) is not None and 'versionName = "1.0.150"' in GRADLE_TXT)
check('index.html 버전 표기 — 푸터 2곳 1.0.150 · V265_VERSION_CODE 350',
      html.count('June bee Version 1.0.150') == 2
      and "var V265_VERSION = '1.0.' + '150', V265_VERSION_CODE = 350;" in html
      and "ver = '1.0.' + '150'" in html and '1.0.149' not in html)
check('v160-i18n appVersion 7개 국어 1.0.150', V160.count('June bee Version 1.0.150') == 7 and '1.0.149' not in V160)
check('모듈 버전 350 · 진단 접두어 v350 route=',
      'version: 350,' in V318 and "var dgTxt = 'v350 route=' + route" in V318 and 'v349 route=' not in V318
      and 'version: 350,' in V337 and 'version: 350,' in V339 and 'version: 350,' in V341F
      and 'var VERSION = 350;' in V340 and 'var VERSION = 350;' in V341Q
      and "var VERSION = '1.0.150', VERSION_CODE = 350;" in ERRREP)
size = os.path.getsize(HTML_PATH)
check('index.html 4,290,000 B 이하 (여유 ≥ 0)', size <= 4290000, '%d B (여유 %d B)' % (size, 4290000 - size))
check('index.html ↔ assets/index.html 바이트 동일', sha(HTML_PATH) == sha(os.path.join(ASSETS_DIR, 'index.html')))
bad_m = [m for m in os.listdir(MOD_DIR) if m.endswith('.js')
         and (not os.path.exists(os.path.join(ASSETS_DIR, 'modules', m))
              or sha(os.path.join(MOD_DIR, m)) != sha(os.path.join(ASSETS_DIR, 'modules', m)))]
check('modules ↔ assets/modules 전체 바이트 동일', not bad_m, bad_m[:3])
bad_e = []
for nm in os.listdir(MOD_DIR):
    if nm.endswith('.js'):
        try:
            esprima.parseScript(open(os.path.join(MOD_DIR, nm), encoding='utf-8').read())
        except Exception as exc:  # noqa: BLE001
            bad_e.append(nm + ':' + str(exc)[:50])
check('esprima — modules/*.js 전체 문법 통과', not bad_e, bad_e[:3])

seg_ok = True
for i, lg in enumerate(LANGS):
    a = NOTICES.find(('noticeBody:{%s:' % lg) if i == 0 else (', %s:' % lg))
    b = NOTICES.find((', %s:' % LANGS[i + 1]), a + 1) if i + 1 < len(LANGS) else NOTICES.find('}\n', a + 1)
    seg = NOTICES[a:b] if a >= 0 and b > a else ''
    if not (("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v350 업데이트" % lg) in seg
            and 0 <= seg.find('✨ June bee v350 업데이트') < seg.find('✨ June bee v349 업데이트') < 0x7fffffff):
        seg_ok = False
check('v350 공지 7개 국어 noticeBody 맨 위 · v349 보다 위', NOTICES.count('✨ June bee v350 업데이트') == 7 and seg_ok)
cards = re.findall(r'✨ June bee v350 업데이트</b><span class="ntx">([^<]*)</span>', NOTICES)
check('v350 공지 7장 — 비한국어 한글 0 · 한국어에 Play·Pro·가격·선택·관리자 키',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)]
      and all(k in cards[0] for k in ['Play', 'Pro', '가격', '선택', '관리자 키']), str(len(cards)))

print('\n[② P1-1 Play 앱 모드 가격 노출 차단]')
FREE = grab_fn(html, 'jbPlayFreePaint')
check('jbPlayFreePaint 숨김 목록에 proChargeNote · proFreeNote 포함 (6칸)',
      "var ids = ['proPlans', 'proPlanHead', 'proSubPayBtn', 'proDlLink', 'proChargeNote', 'proFreeNote'];" in FREE
      and FREE.count('el.hidden = true') >= 1 and 'jbPlayProMarksPaint();' in FREE)
check('앱 모드에만 숨김 — 웹은 jbPlayApp() false 로 그대로 (가격표 글자는 유지)',
      all(x in html for x in ['3,900원', '19,900원', '28,000원', '60분 1,900원', '30분 950원', '0원 내장 STT']))

print('\n[③ P2-1 요금제 클릭 즉시 번역 훅]')
check('v349-fixes: onPlanClick + wirePlanClicks · #proPlans click 리스너',
      'function onPlanClick(' in V349 and 'function wirePlanClicks(' in V349
      and "el('proPlans')" in V349 and "addEventListener('click', onPlanClick" in V349
      and 'wirePlanClicks();' in V349)
check('v349-fixes: onPlanClick → paintPricing (index 변경 없이 모듈에서 처리)',
      re.search(r'function onPlanClick\(\)\{[^}]*paintPricing\(\)', V349) is not None
      and "chk.textContent = on ? '✓ 선택됨' : '';" in html)

print('\n[④ P2-2 관리자 키 없음 → \"null\" 헤더 방지]')
check('v347-admin adminKey — String((st && st.getItem(...)) || \'\')',
      "String((st && st.getItem('jb347_admin_key')) || '')" in V347A and "String(st ? st.getItem('jb347_admin_key') : '')" not in V347A)
check('v348-meet admKey — String((st && st.getItem(...)) || \'\')',
      "String((st && st.getItem('jb347_admin_key')) || '')" in V348M and "String(st ? st.getItem('jb347_admin_key') : '')" not in V348M)

# quickjs 실행 — v347-admin (키 없음/있음 · operator/dev + release)
ADMIN_SRC = [grab_fn(V347A, n) for n in ['devAllowed', 'testStore', 'isOp', 'adminKey', 'workerBase', 'withAdmin']]
ctx = quickjs.Context()
ctx.eval(r"""
var localStorage = { _d:{}, getItem:function(k){ return Object.prototype.hasOwnProperty.call(this._d,k) ? this._d[k] : null; }, setItem:function(k,v){ this._d[k]=String(v); }, removeItem:function(k){ delete this._d[k]; } };
var sessionStorage = { _d:{}, getItem:function(k){ return Object.prototype.hasOwnProperty.call(this._d,k) ? this._d[k] : null; }, setItem:function(k,v){ this._d[k]=String(v); }, removeItem:function(k){ delete this._d[k]; } };
window = globalThis; window.AndroidBridge = { isDebugBuild: function(){ return window.__dbg; } }; window.__dbg = true;
""")
ctx.eval('\n'.join(ADMIN_SRC))
r = json.loads(ctx.eval("""(function(){
  var out = {};
  out.devNoKey = adminKey();
  out.devWithHdr = (function(){ localStorage.setItem('jb338_test_mode','operator'); var h = withAdmin('https://june-bee-ai.junseongwon544.workers.dev/community/x', {}, 'POST'); return Object.prototype.hasOwnProperty.call(h,'X-JB-Admin-Key'); })();
  localStorage.setItem('jb347_admin_key','TESTK_1');
  out.devKey = adminKey();
  out.devHdr = withAdmin('https://june-bee-ai.junseongwon544.workers.dev/community/x', {}, 'POST')['X-JB-Admin-Key'];
  window.__dbg = false;  // release → sessionStorage
  sessionStorage.setItem('jb338_test_mode','operator');
  out.relNoKey = adminKey();
  out.relHdrNone = !Object.prototype.hasOwnProperty.call(withAdmin('https://june-bee-ai.junseongwon544.workers.dev/community/x', {}, 'POST'), 'X-JB-Admin-Key');
  return JSON.stringify(out);
})()"""))
check('quickjs v347-admin: 키 없음 → \'\' (dev·release) · withAdmin 헤더 없음',
      r['devNoKey'] == '' and r['relNoKey'] == '' and r['devWithHdr'] is False and r['relHdrNone'] is True, r)
check('quickjs v347-admin: 키 있음 → 그대로 헤더 첨부', r['devKey'] == 'TESTK_1' and r['devHdr'] == 'TESTK_1', r)

# quickjs 실행 — v348-meet admKey
MEET_SRC = [grab_fn(V348M, n) for n in ['devAllowed', 'testStore', 'isOp', 'admKey']]
ctx2 = quickjs.Context()
ctx2.eval(r"""
var localStorage = { _d:{}, getItem:function(k){ return Object.prototype.hasOwnProperty.call(this._d,k) ? this._d[k] : null; }, setItem:function(k,v){ this._d[k]=String(v); }, removeItem:function(k){ delete this._d[k]; } };
var sessionStorage = { _d:{}, getItem:function(k){ return Object.prototype.hasOwnProperty.call(this._d,k) ? this._d[k] : null; }, setItem:function(k,v){ this._d[k]=String(v); }, removeItem:function(k){ delete this._d[k]; } };
window = globalThis; window.AndroidBridge = { isDebugBuild: function(){ return window.__dbg; } }; window.__dbg = false;
""")
ctx2.eval('\n'.join(MEET_SRC))
r2 = json.loads(ctx2.eval("""(function(){
  var out = {}; sessionStorage.setItem('jb338_test_mode','operator');
  out.noKey = admKey(); out.isOp = isOp();
  sessionStorage.setItem('jb347_admin_key','TESTK_2');
  out.key = admKey();
  return JSON.stringify(out);
})()"""))
check('quickjs v348-meet admKey: 키 없음 → \'\' · 있으면 값', r2['noKey'] == '' and r2['isOp'] is True and r2['key'] == 'TESTK_2', r2)

print('\n[⑤ P1-1(노라) #proModal 레거시 5요소 7개 국어 번역]')
m = re.search(r'var V349_T = \{(.*?)\n  \};', V349, re.S)
TBLK = m.group(1) if m else ''
c3 = quickjs.Context()
c3.eval('var __T = {' + TBLK + '}; JSON.stringify(__T)')
T = json.loads(c3.eval('JSON.stringify(__T)'))
new_keys = ['proUnlock', 'proNoteP', 'proDl', 'proPreview', 'proClose']
missing = [k for k in new_keys if k not in T or any(lg not in T[k] for lg in LANGS)]
check('V349_T 레거시 5키 × 7개 국어 전부 존재', not missing, missing)
bad_h = [k + ':' + lg for k in new_keys for lg in LANGS if lg != 'ko' and HANGUL.search(T[k][lg])]
check('V349_T 레거시 5키 — 비한국어 6개 국어 한글 0건', not bad_h, bad_h[:5])
p_orig = re.search(r'<p>(웹 버전은.*?)</p>', html, re.S)
check('한국어 5키는 원문 마크업과 같은 문구 (ko 화면 변화 0)',
      T['proUnlock']['ko'] == '💎 Pro 잠금 해제 안내' and T['proClose']['ko'] == '닫기'
      and p_orig is not None and T['proNoteP']['ko'] == p_orig.group(1)
      and T['proDl']['ko'] == '📥 오프라인 앱 다운로드 (Android)'
      and T['proPreview']['ko'] == '👀 여행 비서 미리보기 (무료 AI 키로 동작)')

# paintPricing runtime — ja / ko (legacy 5요소 포함)
STUB = r"""
var __els = {};
function __mk(id, txt){ var e = { id:id, hidden:false, textContent:txt||'', children:{}, className:'', _attrs:{},
  querySelector:function(s){ return this.children[s] || null; }, querySelectorAll:function(){ return []; },
  getAttribute:function(k){ return this._attrs[k] || ''; }, setAttribute:function(k,v){ this._attrs[k]=String(v); }, addEventListener:function(){} }; __els[id]=e; return e; }
var localStorage = { _d:{ ui_lang_v1:'ja', jb347_admin_key:'SECRET_TEST' }, getItem:function(k){ return this._d[k] || null; }, setItem:function(k,v){ this._d[k]=String(v); }, removeItem:function(k){ delete this._d[k]; } };
var sessionStorage = { _d:{}, getItem:function(k){ return null; }, setItem:function(){}, removeItem:function(){} };
var console = { log:function(){}, warn:function(){}, error:function(){}, info:function(){}, debug:function(){} };
var __intervals = []; function setInterval(fn, ms){ __intervals.push([fn, ms]); return 1; }
var AndroidBridge = { setTier:function(){}, openFreeTrans:function(){} };
var document = { readyState:'loading', getElementById:function(id){ return __els[id] || null; }, addEventListener:function(){}, createElement:function(){ return { style:{}, setAttribute:function(){}, addEventListener:function(){} }; }, head:{ appendChild:function(){} } };
window = globalThis;
function jbGetTier(){ return 'free'; }
var proModal = __mk('proModal'); proModal.hidden = true;
['proPlanM1','proPlanY1','proPlanP1'].forEach(function(id){
  var b = __mk(id);
  b.children['.ppname'] = { textContent:'' }; b.children['.ppprice'] = { textContent:'' }; b.children['.ppterm'] = { textContent:'' };
  b.children['.ppbadge'] = { textContent:'' }; b.children['.ppcheck'] = { textContent: id === 'proPlanY1' ? '✓ 선택됨' : '' };
});
var __lp = { id:'', textContent:'' };
proModal.querySelectorAll = function(sel){ return sel === 'p' ? [{ id:'v304ProKeyDesc', textContent:'K' }, __lp] : []; };
__mk('proPlanHead', '요금제 고르기'); __mk('proChargeNote', ''); __mk('proFreeNote', '');
__mk('proSubPayBtn', '💎 Pro 잠금 해제 안내'); __mk('proDlLink', '📥 오프라인 앱 다운로드 (Android)');
__mk('proPreviewBtn', '👀 여행 비서 미리보기 (무료 AI 키로 동작)'); __mk('proCloseBtn', '닫기');
__mk('v349SetVer', ''); __mk('aiTripVer', 'June bee Version 1.0.150');
__els['proPlanY1'].setAttribute('aria-checked', 'true');
"""
c4 = quickjs.Context()
c4.eval(STUB)
c4.eval(V349)
c4.eval("window.jb349.init(); proModal.hidden = false; window.jb349.paintPricing();")
r4 = json.loads(c4.eval("""JSON.stringify({ sub:__els.proSubPayBtn.textContent, dl:__els.proDlLink.textContent,
  pv:__els.proPreviewBtn.textContent, cls:__els.proCloseBtn.textContent, lp:__lp.textContent,
  t:{ sub:window.jb349.t('proUnlock'), dl:window.jb349.t('proDl'), pv:window.jb349.t('proPreview'), cls:window.jb349.t('proClose'), lp:window.jb349.t('proNoteP') } })"""))
check('quickjs(ja) paintPricing — 레거시 5요소 일본어 번역 · 한글 0',
      r4['sub'] == r4['t']['sub'] and r4['dl'] == r4['t']['dl'] and r4['pv'] == r4['t']['pv']
      and r4['cls'] == r4['t']['cls'] and r4['lp'] == r4['t']['lp']
      and not any(HANGUL.search(r4[k]) for k in ['sub', 'dl', 'pv', 'cls', 'lp']), r4)
c4.eval("localStorage._d.ui_lang_v1='ko'; window.jb349.paintPricing();")
r5 = json.loads(c4.eval("JSON.stringify({sub:__els.proSubPayBtn.textContent, lp:__lp.textContent, cls:__els.proCloseBtn.textContent})"))
check('quickjs(ko) paintPricing — 한국어 원문 그대로',
      r5['sub'] == '💎 Pro 잠금 해제 안내' and r5['lp'].startswith('웹 버전은 인터넷이 필요하지만') and r5['cls'] == '닫기', r5)

print('\n=== v350 checks: %d개 · PASS %d · FAIL %d ===' % (checks[0], checks[0] - len(fails), len(fails)))
if fails:
    print('FAILED:', ', '.join(fails))
sys.exit(1 if fails else 0)
