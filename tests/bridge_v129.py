# -*- coding: utf-8 -*-
"""v129 검사 — 부트(2번 <script>) 자가진단 + 배선 안전 가드.

준 신고(2026-12-15, v128 APK 테스트):
  "지우고 새로 깔면 정상인데, 카톡 같은 다른 앱에 갔다 돌아오면 💎 Pro Upgrade 화면이 되고
   버튼이 거의 다 먹통이야. 자주 쓰는 말 칩과 방금 한 말도 아예 안 그려지고,
   v128 의 #bridgeDiag 빨간 줄도 안 떠."

  → 다리(AndroidBridge)는 살아 있는데 2번 <script> 가 중간에서 JS 오류로 죽으면
    화면만 멀쩡해 보이고 나머지가 통째로 안 붙는다. v128 진단은 다리가 끊긴 경우만
    봤기 때문에 이 경우를 놓쳤다 → v129 는 부트가 끝났는지(__bootDone)와 부트 중 오류
    (__jbErrors)를 직접 보고, 문제가 있으면 화면 맨 아래에 원인을 남긴다.

검사 항목
  ① <head> 전역 오류 수집기 (window.__jbErrors · error · unhandledrejection)
  ② v129 자가진단 블록 — 앱 WebView 안에서만 배지, 웹 무료판에서는 절대 안 뜬다
     (부트 미완료 · 부트 중 오류 · 다리 없음 · 무료판 화면 이 네 가지를 각각 확인)
  ③ 2번 블록 끝의 __bootDone 표시 · 배선(jbWire) 안전 가드
  ④ MainActivity.BRIDGE_ALIVE_JS 의 __bootDone 조건
  ⑤ index.html · assets/index.html 바이트 동일 + JS 문법(esprima) + 버전 143 / 1.4.3

  python3 tests/bridge_v129.py [index.html 경로]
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

ASSETS = os.path.join(ROOT, 'android/app/src/main/assets/index.html')
KT = os.path.join(ROOT, 'android/app/src/main/java/com/junseongwon/translatorvoice/MainActivity.kt')
GRADLE = os.path.join(ROOT, 'android/app/build.gradle.kts')


def grab(tag):
    start = html.index('/* ==== ' + tag)
    end = html.index('/* ==== /' + tag)
    end = html.index('*/', end) + 2
    return html[start:end]


SELF = grab('v129 boot selfcheck')

fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-24s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-24s %s' % (name, detail))


print('bridge v129 검사 —', path)

# ================================================================ ② 자가진단 블록 실행
HARNESS = r'''
var timers = [];
function setTimeout(fn, ms){ timers.push({ fn: fn, ms: ms }); return timers.length; }
function clearTimeout(id){}
function runOne(){ if(!timers.length) return false; var t = timers.shift(); t.fn(); return true; }
function fakeDom(els){
  var nodes = els || {};
  var removed = [];
  var body = {
    appendChild: function(n){ nodes[n.id] = n; return n; },
    removeChild: function(n){ removed.push(n.id); try{ delete nodes[n.id]; }catch(e){} return n; }
  };
  for(var k in nodes){ if(nodes[k] && nodes[k].parentNode === '__body__') nodes[k].parentNode = body; }
  var dom = {
    body: body,
    _nodes: nodes,
    _removed: removed,
    getElementById: function(id){ return nodes[id] || null; },
    createElement: function(tag){ return { tagName: tag, id: '', textContent: '', style: {}, parentNode: body }; }
  };
  return dom;
}
function snap(){
  var n = document._nodes['bridgeDiag'];
  return JSON.stringify({
    badge: n ? n.textContent : null,
    id: n ? n.id : null,
    css: n ? (n.style.cssText || '') : '',
    diag: (window.__jbBootDiag === undefined ? null : window.__jbBootDiag),
    marked: (window.__jbBootBadge === undefined ? null : window.__jbBootBadge),
    removed: document._removed.slice(0),
    timers: timers.length,
    fn: typeof window.__jbSelfCheck
  });
}
'''

WEB_HOST = 'junseongwon544-crypto.github.io'
APP_HOST = 'appassets.androidplatform.net'
CHROME_UA = 'Mozilla/5.0 (Linux; Android 12; SM-G991N) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36'
APP_UA = CHROME_UA + ' TranslatorVoiceApp/1.0'
NATIVE_OK = "{ ok:true, tts:true, sr:true, translate:true, _diag:'ok' }"


def run_self(host=APP_HOST, ua=APP_UA, native=NATIVE_OK, boot=True,
             errors=None, boot_err_count=None, footer_hidden=True, existing=None,
             max_steps=6):
    """자가진단 블록을 그대로 실행하고, 타이머를 하나씩 돌리며 상태를 모은다."""
    ctx = quickjs.Context()
    els = {}
    if footer_hidden is not None:
        els['footerUpgradeBtn'] = {'hidden': footer_hidden}
    if existing is not None:
        els['bridgeDiag'] = existing
    js = HARNESS
    js += 'var window = {};\n'
    js += 'var location = { hostname: %s };\n' % json.dumps(host)
    js += 'var navigator = { userAgent: %s };\n' % json.dumps(ua)
    js += 'window.__jbErrors = %s;\n' % json.dumps(errors or [])
    if boot_err_count is not None:
        js += 'window.__jbBootErrCount = %d;\n' % boot_err_count
    if boot:
        js += 'window.__bootDone = true;\n'
    js += 'window.AndroidNative = %s;\n' % (native if native else 'undefined')
    js += 'var document = fakeDom(%s);\n' % json.dumps(els)
    js += SELF
    ctx.eval(js)
    snaps = [json.loads(ctx.eval('snap()'))]
    for _ in range(max_steps):
        if not ctx.eval('timers.length'):
            break
        ctx.eval('runOne()')
        snaps.append(json.loads(ctx.eval('snap()')))
    return snaps


# ① 앱 · 부트 정상 · 다리 정상 · 오류 없음 → 조용하다
a = run_self()
check('ok_silent', a[-1]['badge'] is None, '정상 부트면 배지 없음')
check('ok_diag_mark', (a[-1]['diag'] or '').startswith('⚠️ 진단: boot=1 ok=1 diag=ok err='), repr(a[-1]['diag']))
check('ok_fn', a[0]['fn'] == 'function', 'window.__jbSelfCheck 노출')
check('ok_timer_ms', len(a) >= 2, '1.5초 뒤 한 번 돈다 (%d단계)' % len(a))

# ② 앱 · 부트가 안 끝났다 (2번 블록이 중간에 죽은 이번 신고 상황)
b = run_self(boot=False)
check('boot_first_quiet', b[1]['badge'] is None, '1.5초 시점엔 한 번 더 기다린다 (느린 폰)')
check('boot_badge', b[-1]['badge'] is not None, '그래도 안 끝났으면 배지')
check('boot_text', 'boot=0' in (b[-1]['badge'] or ''), repr(b[-1]['badge']))
check('boot_prefix', (b[-1]['badge'] or '').startswith('⚠️ 진단: '), '배지 문구 형식')
check('boot_fields', all(k in (b[-1]['badge'] or '') for k in ('ok=', 'diag=', 'err=')), repr(b[-1]['badge']))
check('boot_badge_id', b[-1]['id'] == 'bridgeDiag', '#bridgeDiag 배지')
check('boot_badge_css', 'position:fixed' in b[-1]['css'] and 'z-index:99999' in b[-1]['css']
      and 'pointer-events:none' in b[-1]['css'], '화면 맨 아래 고정 · 터치 통과')
check('boot_marked', b[-1]['marked'] == b[-1]['badge'], 'window.__jbBootBadge 에도 같은 문구')

# ③ 앱 · 부트는 끝났지만 부트 중 오류가 쌓였다
c = run_self(boot=True, errors=['boom@42'], boot_err_count=1)
check('err_badge', c[-1]['badge'] is not None, '부트 중 오류 → 배지')
check('err_text', 'err=boom@42' in (c[-1]['badge'] or ''), repr(c[-1]['badge']))
check('err_boot1', 'boot=1' in (c[-1]['badge'] or ''), '부트는 끝났지만 오류가 있었다')

# ④ 앱 · 부트 뒤에 난 오류는 배지로 만들지 않는다 (부트는 정상)
d = run_self(boot=True, errors=['rej:net'], boot_err_count=0)
check('late_err_silent', d[-1]['badge'] is None, '부트 뒤 지연 오류는 조용히')

# ⑤ 웹 무료판 — 절대 뜨면 안 된다
e = run_self(host=WEB_HOST, ua=CHROME_UA, native=None, boot=False, errors=['boom@1'])
check('web_silent', e[-1]['badge'] is None, '웹 무료판에서는 배지 없음')
check('web_no_diag', e[-1]['diag'] is None, '웹에서는 기록도 남기지 않는다')
check('web_no_mark', e[-1]['marked'] is None, 'window.__jbBootBadge 없음')

# ⑥ 앱 · 다리가 아예 없다 (AndroidNative 없음)
f = run_self(native=None, boot=True)
check('nobridge_badge', f[-1]['badge'] is not None, '다리 없으면 배지')
check('nobridge_text', 'ok=0' in (f[-1]['badge'] or '') and 'diag=unknown' in (f[-1]['badge'] or ''),
      repr(f[-1]['badge']))

# ⑦ 앱 · 다리도 부트도 정상인데 💎 Pro Upgrade 가 보인다 = 무료판 화면
g = run_self(footer_hidden=False)
check('upgrade_badge', g[-1]['badge'] is not None, '무료판 화면이면 배지')
check('upgrade_text', 'boot=1 ok=1' in (g[-1]['badge'] or ''), repr(g[-1]['badge']))

# ⑧ 앱 · 이미 떠 있던 #bridgeDiag 를 지우고 새 문구로 바꾼다 (두 줄로 겹치지 않게)
h = run_self(boot=False, existing={'id': 'bridgeDiag', 'textContent': '⚠️ 앱 연결 끊김 (no_bridge)',
                                   'style': {}, 'parentNode': '__body__'})
check('replace_old', 'bridgeDiag' in h[-1]['removed'], '예전 진단 줄을 지운다')
check('replace_one', len([1 for s in h if s['badge']]) >= 1 and h[-1]['badge'] is not None, '새 문구 하나만')

# ⑨ 부트 판정은 __bootDone === true 만 믿는다 (문자열·1 은 부트 완료가 아니다)
for truthy in ('"yes"', '1', '{}'):
    ctx = quickjs.Context()
    js = HARNESS
    js += 'var window = {};\nvar location = { hostname: %s };\n' % json.dumps(APP_HOST)
    js += 'var navigator = { userAgent: %s };\n' % json.dumps(APP_UA)
    js += 'window.__jbErrors = [];\nwindow.__bootDone = %s;\n' % truthy
    js += 'window.AndroidNative = %s;\n' % NATIVE_OK
    js += 'var document = fakeDom({ footerUpgradeBtn: { hidden: true } });\n'
    js += SELF
    ctx.eval(js)
    while ctx.eval('timers.length'):
        ctx.eval('runOne()')
    s = json.loads(ctx.eval('snap()'))
    check('boot_strict_' + truthy.strip('"{}'), s['badge'] is not None, '__bootDone=%s 는 미완료' % truthy)

# ================================================================ ① <head> 오류 수집기
head_i = html.index('window.__jbErrors = [];')
check('head_collector', head_i < html.index('<title>') and head_i > html.index('theme_v1'), '<head> 안, 테마 스크립트 뒤')
check('head_error', "window.addEventListener('error'" in html[:html.index('<title>')], "error 이벤트 수집")
check('head_rejection', "window.addEventListener('unhandledrejection'" in html[:html.index('<title>')],
      'unhandledrejection 수집')
check('head_push_fmt', "(e.message||'err') + '@' + (e.lineno||0)" in html, '메시지@줄번호 형식')
check('head_collector_block', re.search(r'\n<script>\nwindow\.__jbErrors = \[\];', html) is not None,
      '독립 스크립트 블록')

# ================================================================ ③ __bootDone · 배선 가드
boot_i = html.index('window.__bootDone = true;')
check('boot_before_dialog', boot_i < html.rindex('setTimeout(dialogStart, 250);'), 'dialogStart 직전')
check('boot_after_paint', boot_i > html.index('paintRecent();'), '2번 블록 맨 끝')
check('boot_err_count', html.index('window.__jbBootErrCount') < boot_i, '부트 중 오류 수를 먼저 남긴다')
check('boot_comment', 'v129' in html[boot_i - 400:boot_i], 'v129 표시 주석')

check('wire_helper', 'function jbWire(' in html and 'function jbWireEl(' in html, 'jbWire/jbWireEl 헬퍼')
check('wire_note', "jbNote('missing:' + id)" in html, '없는 요소는 __jbErrors 에 남긴다')
check('wire_srс', "jbWire('srcBtn', 'click'" in html, 'srcBtn 배선이 가드를 거친다')
check('wire_speak', "jbWire('speakBtn', 'click', speakOut)" in html, 'speakBtn 배선')
check('wire_input', "jbWireEl(input, 'input'" in html, '입력창 배선')
check('wire_none_left', "$('srcBtn').addEventListener" not in html and "$('speakBtn').addEventListener" not in html,
      '예전 무방비 배선이 남아 있지 않다')

main_block = html[html.index('(function(){\n  var UI_I18N'):]
unguarded = [(i, l) for i, l in enumerate(main_block.split('\n'), 1)
             if re.match(r'^  \$\([^)]*\)\.[A-Za-z]', l)]
check('wire_all_guarded', not unguarded, '부트 최상위 $() 배선에 무방비 호출 없음 %s' % (unguarded[:3],))

# ================================================================ ④ MainActivity.kt
kt = open(KT, encoding='utf-8').read()
gradle = open(GRADLE, encoding='utf-8').read()
alive_i = kt.index('const val BRIDGE_ALIVE_JS')
alive_js = kt[alive_i:kt.index('})()"', alive_i) + 5]
check('kt_bootdone', 'window.__bootDone === true' in alive_js, 'BRIDGE_ALIVE_JS 에 부트 완료 조건')
check('kt_keeps_v128', "typeof window.AndroidBridge.ping === 'function'" in alive_js
      and 'window.AndroidNative && window.AndroidNative.ok' in alive_js, 'v128 확인은 그대로')
check('kt_probe_yes', 'window.AndroidBridge.ping()' in alive_js, 'ping 실제 호출 유지')
check('kt_cap', 'MAX_BRIDGE_REPAIRS = 2' in kt, '복구 2회 한도 유지')
check('kt_v129_comment', 'v129' in kt[alive_i - 400:alive_i], 'v129 주석')

# ================================================================ ⑤ 파일·버전·문법
sha_repo = hashlib.sha256(open(path, 'rb').read()).hexdigest()
sha_asset = hashlib.sha256(open(ASSETS, 'rb').read()).hexdigest()
check('index_same_asset', sha_repo == sha_asset, '%s / %s' % (sha_repo[:16], sha_asset[:16]))
check('ver_code', 'versionCode = 184' in gradle, 'versionCode 138')
check('ver_name', 'versionName = "1.8.4"' in gradle, 'versionName 1.3.8')

blocks = re.findall(r'<script(?:\s[^>]*)?>(.*?)</script>', html, re.S)
bad = []
for i, bsrc in enumerate(blocks):
    try:
        esprima.parseScript(bsrc)
    except Exception as ex:                       # noqa: BLE001
        bad.append('block%d: %s' % (i, ex))
check('js_syntax', not bad, ('%d 블록 esprima 통과' % len(blocks)) if not bad else '; '.join(bad))
check('src_selfcheck_block', '/* ==== /v129 boot selfcheck ==== */' in html, '자가진단 블록 경계')
check('src_web_guard', "location.hostname === 'appassets.androidplatform.net'" in SELF
      and "ua.indexOf('TranslatorVoiceApp') !== -1" in SELF, '앱 판별 두 가지')

print()
print('index.html sha256 :', sha_repo)
print('모두 통과 (%d개)' % checks[0] if not fails else '실패 %d개: %s' % (len(fails), fails))
sys.exit(0 if not fails else 1)
