# -*- coding: utf-8 -*-
"""v128 검사 — 앱 다리(AndroidBridge) 자동 복구 + 진단 코드.

준 신고(2026-12-15):
  "지우고 다시 깔면 정상(📥 오프라인팩)인데, 카톡 같은 다른 앱에 갔다가 다시 열면
   프로업그레이드(💎 + 💎 Pro Upgrade) 화면이 되고, 그 뒤로는 앱을 껐다 켜도 계속
   무료버전 + 먹통이 된다."

  → 백그라운드에 다녀오면 WebView 렌더러가 죽거나 다리가 끊겨 window.AndroidBridge 가
    사라진 상태. 앱(onResume)이 다리 살아 있는지 확인하고, 끊겼으면 다시 붙인다.

검사 항목
  ① index.html 1번 블록 : Native._diag 에 실패 원인 (no_bridge · no_ping · ping_err:… · ping_ret:… · ok)
  ② index.html 2번 블록 : 앱 WebView 안인데 AND 가 null 이면 토스트 + 하단 진단 배지
                          웹 무료판(github.io)에서는 절대 뜨지 않는다
  ③ MainActivity.kt     : onResume 확인 · onPageFinished/onRenderProcessGone · 복구 횟수 제한(2회)
  ④ index.html · assets/index.html 바이트 동일 + JS 문법(esprima) + 버전 143 / 1.4.3

  python3 tests/bridge_v128.py [index.html 경로]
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


# ---- ① 다리 머리 부분 (_diag 를 매기는 곳) — 블록을 그대로 떼어 실행한다 ----
_i = html.index('(function(){\n  var B = window.AndroidBridge;')
_j = html.index('try { Native.translate = !!B.translateAvailable(); } catch(e){}', _i)
_j = html.index('\n', _j)
BRIDGE_HEAD = html[_i:_j] + '\n})();'

diag_block = grab('v128 bridge diag')

fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-24s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-24s %s' % (name, detail))


print('bridge v128 검사 —', path)

# ================================================================ ① Native._diag
GOOD = ("{ping: function(){ return 'ok'; },"
        " ttsAvailable: function(){ return true; },"
        " speechAvailable: function(){ return true; },"
        " translateAvailable: function(){ return true; }}")


def run_head(bridge_js):
    ctx = quickjs.Context()
    js = 'var window = { AndroidBridge: (%s) };\n' % bridge_js
    js += BRIDGE_HEAD
    js += '\nJSON.stringify({ diag: window.AndroidNative._diag, ok: window.AndroidNative.ok });'
    return json.loads(ctx.eval(js))


a = run_head('undefined')
check('diag_no_bridge', a['diag'] == 'no_bridge', "브리지 없음 → 'no_bridge'")
check('diag_no_bridge_ok', a['ok'] is False, 'ok 는 false 로 남는다 (웹 무료판 그대로)')

b = run_head('null')
check('diag_null', b['diag'] == 'no_bridge', "null 도 'no_bridge'")

c = run_head('{}')
check('diag_no_ping', c['diag'] == 'no_ping', "ping 없음 → 'no_ping'")

d = run_head('{ping: 5}')
check('diag_ping_not_fn', d['diag'] == 'no_ping', 'ping 이 함수가 아니어도 no_ping')

e = run_head("{ping: function(){ throw new Error('boom'); }}")
check('diag_ping_err', e['diag'] == 'ping_err:boom', 'ping 예외 → ping_err:메시지')
check('diag_ping_err_ok', e['ok'] is False, '예외면 ok false')

f = run_head("{ping: function(){ return 'nope'; }}")
check('diag_ping_ret', f['diag'] == 'ping_ret:nope', 'ping 결과가 ok 가 아니면 ping_ret:값')

g = run_head(GOOD)
check('diag_ok', g['diag'] == 'ok', "정상 → 'ok'")
check('diag_ok_flag', g['ok'] is True, '정상이면 ok true')

# diag 가 예외 메시지 없이 던져도 문자열이 남는지
h = run_head("{ping: function(){ throw 'plain'; }}")
check('diag_ping_throw_str', h['diag'].startswith('ping_err:'), h['diag'])

# ================================================================ ② 진단 표시 (2번 블록)
DIAG_HARNESS = r'''
var toasts = [];
function toast(m){ toasts.push(String(m)); }
var __timers = [];
function setTimeout(fn, ms){ var id = __timers.length + 1; __timers.push({ id: id, fn: fn, ms: ms }); return id; }
function clearTimeout(id){}
function runTimers(){ var n = 0; while(__timers.length && n < 20){ var j = __timers.shift(); j.fn(); n++; } return n; }
function fakeDom(){
  var nodes = {};
  var body = { appendChild: function(n){ nodes[n.id] = n; return n; } };
  return {
    body: body,
    _nodes: nodes,
    getElementById: function(id){ return nodes[id] || null; },
    createElement: function(tag){ return { tagName: tag, id: '', textContent: '', style: {} }; }
  };
}
'''


def run_diag(host, ua, android_native_js, and_js):
    ctx = quickjs.Context()
    js = DIAG_HARNESS
    js += 'var window = {};\n'
    js += 'var location = { hostname: %s };\n' % json.dumps(host)
    js += 'var navigator = { userAgent: %s };\n' % json.dumps(ua)
    js += 'var document = fakeDom();\n'
    js += 'window.AndroidNative = %s;\n' % android_native_js
    js += 'var AND = %s;\n' % and_js
    js += diag_block
    js += r'''
runTimers();
JSON.stringify({
  toasts: toasts,
  code: (window.__bridgeDiag === undefined ? null : window.__bridgeDiag),
  badge: (function(){ var n = document._nodes['bridgeDiag']; return n ? n.textContent : null; })(),
  broken: bridgeBrokenNow()
});
'''
    return json.loads(ctx.eval(js))


WEB_HOST = 'junseongwon544-crypto.github.io'
CHROME_UA = 'Mozilla/5.0 (Linux; Android 12; SM-G991N) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36'
APP_UA = CHROME_UA + ' TranslatorVoiceApp/1.0'
APP_HOST = 'appassets.androidplatform.net'

# ① 앱 WebView 인데 다리가 없다 (이번 신고 상황)
x = run_diag(APP_HOST, APP_UA, "{ ok:false, _diag:'no_bridge' }", 'null')
check('app_shows_toast', len(x['toasts']) == 1, repr(x['toasts']))
check('app_toast_code', 'no_bridge' in (x['toasts'][0] if x['toasts'] else ''), repr(x['toasts']))
check('app_toast_warn', '앱 연결 점검' in (x['toasts'][0] if x['toasts'] else ''), '한국어 안내 문구')
check('app_badge', x['badge'] is not None, repr(x['badge']))
check('app_badge_code', 'no_bridge' in (x['badge'] or ''), '하단 배지에 원인 코드')
check('app_window_diag', x['code'] == 'no_bridge', 'window.__bridgeDiag 에 코드를 남긴다')
check('app_broken', x['broken'] is True, '앱 안 + 다리 없음 = 끊김')

# ② hostname 이 앱이어도 UA 만으로도 앱으로 본다 (asset 로더 주소가 바뀌어도)
y = run_diag(WEB_HOST, APP_UA, "{ ok:false, _diag:'no_ping' }", 'null')
check('ua_app_shell', y['broken'] is True, 'UA 에 TranslatorVoiceApp 이면 앱')
check('ua_badge_code', 'no_ping' in (y['badge'] or ''), repr(y['badge']))

# ③ 웹 무료판 — 절대 뜨면 안 된다
z = run_diag(WEB_HOST, CHROME_UA, 'undefined', 'null')
check('web_no_toast', z['toasts'] == [], '웹 무료판에서는 토스트 없음')
check('web_no_badge', z['badge'] is None, '웹 무료판에서는 배지 없음')
check('web_not_broken', z['broken'] is False, '웹 무료판은 끊김 아님')
check('web_diag_empty', z['code'] == '', 'window.__bridgeDiag 는 빈 값')

# ④ 앱인데 다리가 정상 — 아무것도 뜨지 않는다
w = run_diag(APP_HOST, APP_UA, "{ ok:true, _diag:'ok' }", "{ ok:true }")
check('app_ok_silent', w['toasts'] == [] and w['badge'] is None, '정상이면 조용히')
check('app_ok_not_broken', w['broken'] is False, 'AND 가 있으면 끊김 아님')

# ⑤ 원인 코드가 없으면 unknown 으로 알린다
v = run_diag(APP_HOST, APP_UA, 'undefined', 'null')
check('app_unknown_code', v['code'] == 'unknown', 'AndroidNative 자체가 없으면 unknown')
check('app_unknown_badge', 'unknown' in (v['badge'] or ''), repr(v['badge']))

# ⑥ ping 결과 코드도 그대로 보인다
u = run_diag(APP_HOST, APP_UA, "{ ok:false, _diag:'ping_ret:nope' }", 'null')
check('app_pingret_badge', 'ping_ret:nope' in (u['badge'] or ''), repr(u['badge']))

# ================================================================ ③ MainActivity.kt
kt = open(KT, encoding='utf-8').read()
gradle = open(GRADLE, encoding='utf-8').read()

check('kt_resume_probe', 'verifyBridge("resume")' in kt, 'onResume 에서 다리 확인')
check('kt_page_finished', 'override fun onPageFinished' in kt, 'onPageFinished 에서 pageLoaded = true')
check('kt_page_started', 'override fun onPageStarted' in kt, '로드 시작 때 pageLoaded = false')
check('kt_page_flag', 'pageLoaded = true' in kt, 'pageLoaded 플래그')
check('kt_rpg', 'override fun onRenderProcessGone' in kt, '렌더러 프로세스 종료 처리')
check('kt_rpg_true', 'return true                          // true 를 돌려줘야 앱이 죽지 않는다' in kt,
      'onRenderProcessGone 은 true (앱이 죽지 않게)')
check('kt_rpg_recreate', 'recreate()' in kt, '렌더러가 죽으면 화면을 다시 만든다')
check('kt_remove_iface', 'webView.removeJavascriptInterface("AndroidBridge")' in kt, '다리 떼기')
check('kt_add_iface', 'webView.addJavascriptInterface(JsBridge(), "AndroidBridge")' in kt, '다리 다시 붙이기')
check('kt_reload', 'webView.loadUrl(PAGE_URL)' in kt, '페이지 다시 띄우기')
check('kt_cap', 'MAX_BRIDGE_REPAIRS = 2' in kt, '복구 횟수 세션당 2회 제한')
check('kt_cap_guard', 'bridgeRepairs >= MAX_BRIDGE_REPAIRS' in kt, '한도에서 멈춘다')
check('kt_probe_js', "typeof window.AndroidBridge.ping === 'function'" in kt, '확인 스크립트: ping 함수')
check('kt_probe_native', 'window.AndroidNative && window.AndroidNative.ok' in kt, '확인 스크립트: AndroidNative.ok')
check('kt_probe_timeout', 'repairBridge(reason + "_timeout")' in kt, '응답이 없으면 끊긴 것으로 본다')
check('kt_inset_reapply', 'reapplyStatusBarInset()' in kt, 'onResume 에서 상단 여백 다시 맞춤')
check('kt_inset_resume_call', 'onResume' in kt and kt.index('reapplyStatusBarInset()') < kt.index('verifyBridge("resume")'),
      'onResume 안에서 여백 → 다리 확인 순서')

# ================================================================ ④ 파일·버전·문법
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

check('src_diag_field', "_diag:'unknown'" in html, 'Native._diag 초기값')
check('src_badge_id', "'bridgeDiag'" in html, '#bridgeDiag 배지')
check('src_web_guard', "location.hostname === 'appassets.androidplatform.net'" in html
      and "ua.indexOf('TranslatorVoiceApp') !== -1" in html, '앱 판별 두 가지')
check('src_branch_open', 'if(diag !== \'ok\') return;' in html, '원인별 분기 뒤 ok 일 때만 진행')

print()
print('index.html sha256 :', sha_repo)
print('모두 통과 (%d개)' % checks[0] if not fails else '실패 %d개: %s' % (len(fails), fails))
sys.exit(0 if not fails else 1)
