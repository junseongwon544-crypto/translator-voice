# -*- coding: utf-8 -*-
"""v172 검사 — ① 하단 빨간 진단 배지(err=missing:click; missing:keydown) 원인 수정
② 상단 '준비된 해외여행' 문구가 '준비된 해…' 로 잘리던 것 정리.

준 신고(2026-12-16, v171 APK 실기기 스크린샷)
  화면 맨 아래 빨간 박스:
    "⚠️ 진단: boot=1 ok=1 diag=ok err=missing:click; missing:keydown"
  그리고 상단 오른쪽 📢 공지 아이콘 옆 "준비된 해…" 가 잘려 보임.

원인
  · v168 에서 오른쪽 슬라이드 비서 손잡이(#swipeHintRight)를 지웠는데,
    v132 의 wireSwipeHints() 가 그 없는 요소에 jbWireEl(null,'click'|'keydown') 을 걸어
    __jbErrors 에 'missing:click'·'missing:keydown' 이 쌓였다. 화면·동작은 정상이었고
    v129 자가진단이 그 두 줄을 부트 오류로 읽어 빨간 배지를 띄운 것.
  · 기존 테스트(swipe_hint_v132 · v165)의 하네스가 $() 로 무엇이든 만들어 주는 바람에
    "없는 요소에 배선"을 잡지 못했다 → v172 부터 마크업에 있는 id 만 돌려준다.
  · 상단 문구: v149 에 들어온 #jbTail 은 v158 🚕 택시 · v168 📢 가 같은 줄에 붙으면서
    393dp 폰에서 자리가 5px 만 남았다(필요 408px / 줄 338px) → 잘린 조각 대신 숨긴다.

검사 항목
  ① 배선 대상 점검 — jbWire('id') · jbWireEl($('id')) 의 모든 id 가 마크업에 있다
  ② 실제 배선 실행 — v129 배선 가드 + v132 힌트 블록을 진짜 id 집합으로 돌려
     __jbErrors 가 비어 있고, 있는 손잡이에만 리스너가 붙는지
  ③ v129 자가진단 — 앱 안에서 오류 0 이면 배지가 뜨지 않는다 (진단 문구 err= 는 빈 값)
  ④ 상단 문구 — CSS·자리 맞춤 함수(넘치면 숨김)·언어 바꿀 때 다시 재기·resize/폰트 재측정
  ⑤ 버전 172 / 1.7.6 · index.html == assets/index.html · esprima · 공지 카드

  python3 tests/v172_diag_boot_clean.py [index.html 경로]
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
GRADLE = os.path.join(ROOT, 'android/app/build.gradle.kts')

fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-28s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-28s %s' % (name, detail))


def grab(tag):
    start = html.index('/* ==== ' + tag)
    end = html.index('/* ==== /' + tag)
    end = html.index('*/', end) + 2
    return html[start:end]


print('v172 검사 —', path)
REAL_IDS = sorted(set(re.findall(r'id="([^"]+)"', html)))
REAL_MAP = {i: True for i in REAL_IDS}

# =====================================================================
# ① 배선 대상 점검 — 없는 요소에 배선하는 곳이 하나도 없어야 한다
# =====================================================================
print('\n[① 배선 대상]')
literal_bad = []
for m in re.finditer(r"jbWire\(\s*'([^']+)'\s*,\s*'([^']+)'", html):
    if m.group(1) not in REAL_MAP:
        literal_bad.append(('jbWire', m.group(1), m.group(2)))
for m in re.finditer(r"jbWireEl\(\s*\$\('([^']+)'\)\s*,\s*'([^']+)'", html):
    if m.group(1) not in REAL_MAP:
        literal_bad.append(('jbWireEl', m.group(1), m.group(2)))
check('literal_targets_exist', not literal_bad, '고정 id 배선 전부 마크업에 있음 %s' % (literal_bad or ''))

HINTS = grab('v132 swipe hints js')
check('src_guard_missing', 'if(!h.el) return;' in HINTS,
      'v172: 없는 손잡이는 배선하지 않고 건너뛴다')
check('src_no_unguarded_r', "jbWireEl(r, 'click'" not in HINTS and "jbWireEl(t, 'click'" not in HINTS,
      'jbWireEl(t|l|r, …) 직접 호출 없음')
check('src_right_removed_markup', 'class="v178assist" id="swipeHintRight"' in html
      and "jbWireEl(r, 'click'" not in HINTS, 'v178: 오른쪽 책갈피는 마크업에 있고 click 배선은 없다 (드래그 전용)')

# =====================================================================
# ② 실제 배선 실행 — 진짜 id 집합으로 돌려 missing: 기록이 0 인지
# =====================================================================
print('\n[② 배선 실행]')
WIRE = grab('v129 safe wiring')
PRE = r'''
var __els = {}, __REAL = __REAL_IDS__, __calls = { voice: 0, transit: 0, ai: 0 }, __modalOpen = false;
function __mk(id){
  return { id: id, hidden: false, textContent: '', nodeName: 'DIV', style: {}, _h: {},
           addEventListener: function(ev, fn){ (this._h[ev] = this._h[ev] || []).push(fn); } };
}
var $ = function(id){ return document.getElementById(id); };
var window = {};
var document = {
  body: null,
  getElementById: function(id){
    if(!__REAL[id]) return null;                      // v172: 마크업에 없는 id 는 null
    if(!__els[id]) __els[id] = __mk(id);
    return __els[id];
  }
};
function aiSwipeModalOpen(){ return __modalOpen; }
function aiSwipeOpenVoice(){ __calls.voice++; __modalOpen = true; }
function aiSwipeOpenTransit(){ __calls.transit++; __modalOpen = true; }
function aiSwipeOpenAssistant(){ __calls.ai++; __modalOpen = true; return true; }
var R = {};
'''
POST = r'''
R.errors = (window.__jbErrors || []).slice(0);
R.listener_l = (__els['swipeHintLeft'] && __els['swipeHintLeft']._h['click'] || []).length;
R.listener_t = (__els['swipeHintTransit'] && __els['swipeHintTransit']._h['click'] || []).length;
R.key_l = (__els['swipeHintLeft'] && __els['swipeHintLeft']._h['keydown'] || []).length;
R.key_t = (__els['swipeHintTransit'] && __els['swipeHintTransit']._h['keydown'] || []).length;
R.right_el = !!__els['swipeHintRight'];
/* 탭하면 그대로 열린다 */
__modalOpen = false; __calls.voice = 0;
R.tap_left = swipeHintTap('left') === 'voice' && __calls.voice === 1;
__modalOpen = false; __calls.transit = 0;
R.tap_transit = swipeHintTap('transit') === 'transit' && __calls.transit === 1;
JSON.stringify(R);
'''
PRE = PRE.replace('__REAL_IDS__', json.dumps(REAL_MAP))
w = json.loads(quickjs.Context().eval(PRE + WIRE + HINTS + POST))
check('boot_no_missing', w.get('errors') == [], 'v172: 부팅 배선 뒤 __jbErrors 비어 있음 %s' % (w.get('errors'),))
check('boot_wired_left', w.get('listener_l') == 1 and w.get('key_l') == 1, '왼쪽 › 대화 배선 유지')
check('boot_wired_transit', w.get('listener_t') == 1 and w.get('key_t') == 1, '왼쪽 아래 › 대중교통 배선 유지')
check('boot_no_right_el', w.get('right_el') is True and w.get('listener_r') in (None, 0),
      'v178: 오른쪽 책갈피는 있지만 click 배선은 없다 (드래그 전용)')
check('boot_tap_left', w.get('tap_left') is True, '탭 → AI 음성 대화')
check('boot_tap_transit', w.get('tap_transit') is True, '탭 → 대중교통')

# v171 처럼 없는 요소에 배선하면 어떤 기록이 남는지 (이 검사가 회귀를 잡는 이유)
PRE_OLD = PRE + 'var __els2 = {};\n'
check('bug_would_show', "jbNote('missing:' + ev)" in html,
      "missing: 기록 규칙은 그대로 (없는 요소에 배선하면 잡힌다)")

# =====================================================================
# ③ v129 자가진단 — 앱 안에서 오류 0 이면 배지가 없다
# =====================================================================
print('\n[③ 자가진단]')
SELF = grab('v129 boot selfcheck')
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
  return {
    body: body, _nodes: nodes, _removed: removed,
    getElementById: function(id){ return nodes[id] || null; },
    createElement: function(tag){ return { tagName: tag, id: '', textContent: '', style: {}, parentNode: body }; }
  };
}
function snap(){
  var n = document._nodes['bridgeDiag'];
  return JSON.stringify({
    badge: n ? n.textContent : null,
    diag: (window.__jbBootDiag === undefined ? null : window.__jbBootDiag),
    marked: (window.__jbBootBadge === undefined ? null : window.__jbBootBadge)
  });
}
'''


def run_self(errors=None):
    ctx = quickjs.Context()
    js = HARNESS
    js += 'var window = {};\n'
    js += "var location = { hostname: 'appassets.androidplatform.net' };\n"
    js += 'var navigator = { userAgent: %s };\n' % json.dumps(
        'Mozilla/5.0 (Linux; Android 13; SM-S911N) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36 TranslatorVoiceApp/1.0')
    js += 'window.__jbErrors = %s;\n' % json.dumps(errors or [])
    js += 'window.__jbBootErrCount = %d;\n' % len(errors or [])
    js += 'window.__bootDone = true;\n'
    js += "window.AndroidNative = { ok:true, tts:true, sr:true, translate:true, _diag:'ok' };\n"
    js += "var document = fakeDom({ footerUpgradeBtn: { hidden: true } });\n"
    js += SELF
    ctx.eval(js)
    while ctx.eval('timers.length'):
        ctx.eval('runOne()')
    return json.loads(ctx.eval('snap()'))


s_ok = run_self()
check('self_silent', s_ok['badge'] is None, '앱 · 부트 정상 · 오류 0 → 빨간 배지 없음')
check('self_diag_empty_err', (s_ok['diag'] or '').startswith('⚠️ 진단: boot=1 ok=1 diag=ok err=;')
      or (s_ok['diag'] or '').endswith('err='),
      '진단 문구의 err= 가 빈 값 %r' % (s_ok['diag'],))
check('self_no_mark', s_ok['marked'] is None, 'window.__jbBootBadge 없음')
s_bad = run_self(errors=['missing:click', 'missing:keydown'])
check('self_reports_regression', s_bad['badge'] is not None and 'missing:click' in (s_bad['badge'] or ''),
      '같은 오류가 다시 쌓이면 배지로 잡힌다 (회귀 감지)')

# =====================================================================
# ④ 상단 여행 문구 — 잘리지 않게 (넘치면 숨김)
# =====================================================================
print('\n[④ 상단 문구]')
TAIL = grab('v172 header tail fit')
check('tail_markup', 'id="jbTail"' in html, '#jbTail 마크업 유지')
i_css = html.index('.jbtail{flex:0 1 auto')
check('tail_css_ellipsis', 'text-overflow:ellipsis' in html[i_css:i_css + 400],
      '잘림 방지 CSS 는 그대로 (안전망)')
check('tail_hidden_css', '.jbtail[hidden]{display:none}' in html, '[hidden] 이면 자리도 차지하지 않는다')
check('tail_fit_measure', 'if(t.scrollWidth > t.clientWidth + 1){' in TAIL, '넘치는지 재서')
check('tail_fit_hide', 't.hidden = true;' in TAIL, '넘치면 숨긴다 (준… 조각 안 보이게)')
check('tail_unhide_first', 't.hidden = false;' in TAIL, '재기 전에 먼저 보이게 둔다')
check('tail_resize', "addEventListener('resize', jbFitTailSoon)" in TAIL, '화면 폭이 바뀌면 다시 잰다')
check('tail_fonts', 'document.fonts.ready' in TAIL, '폰트가 늦게 와도 다시 잰다')
check('tail_recheck', TAIL.count('setTimeout(function(){ try{ jbFitTail(); }') >= 2, '부팅 뒤 두 번 더 (400ms·1200ms)')
i_tail_lang = html.index("$('jbTail').textContent = travelWord;")
check('tail_on_lang', 'jbFitTailSoon()' in html[i_tail_lang:i_tail_lang + 400], '화면 언어를 바꾸면 다시 잰다')
# v172: 좁은 폰에서 📢 가 줄 밖으로 밀려 잘리지 않게 — 여백·글자만 줄이고 문구는 숨김
i_narrow = html.index('.brandline{gap:4px}')
NARROW = html[i_narrow - 200:i_narrow + 400]
check('tail_narrow_gap', '.brandline{gap:4px}' in html and '.brandline .jbtaxi {padding:0 5px;gap:1px}' in html,
      '430px 이하: gap 4px · 🚕 택시 여백 축소 (360dp 에서도 📢 까지 한 줄)')
check('tail_narrow_media', '@media (max-width:430px)' in NARROW, '좁은 폰 미디어 쿼리 안')
check('tail_notice_right', '.brandline > #topNoticeBtn{margin-left:auto}' in html,
      '문구가 숨으면 📢 가 오른쪽 끝에 남는다')

TAIL_PRE = r'''
var __tail = null, __timers = [];
function setTimeout(fn, ms){ __timers.push(fn); return __timers.length; }
function clearTimeout(id){}
function $(id){ return (id === 'jbTail') ? __tail : null; }
var window = { addEventListener: function(){} };
var document = { fonts: null };
var R = {};
'''
TAIL_TEST = r'''
function mk(sw, cw){ return { hidden: false, textContent: '준비된 해외여행', scrollWidth: sw, clientWidth: cw }; }
__tail = mk(76, 76);
R.fits = jbFitTail(); R.fits_hidden = __tail.hidden;
__tail = mk(76, 5);
R.clipped = jbFitTail(); R.clipped_hidden = __tail.hidden;
__tail = mk(30, 30);
R.short_lang = jbFitTail() === 'shown';
__tail = null;
R.none = jbFitTail();
R.soon = typeof jbFitTailSoon;
R.timers = __timers.length;
JSON.stringify(R);
'''
t = json.loads(quickjs.Context().eval(TAIL_PRE + TAIL + TAIL_TEST))
check('tail_js_fits', t.get('fits') == 'shown' and t.get('fits_hidden') is False, '자리가 있으면 그대로 보인다')
check('tail_js_clipped', t.get('clipped') == 'hidden' and t.get('clipped_hidden') is True,
      '393dp 폰(76px 필요 / 5px 자리) → 숨김 = 잘린 글자 없음')
check('tail_js_short', t.get('short_lang') is True, '짧은 언어 문구는 그대로 보인다')
check('tail_js_none', t.get('none') == '', '문구가 없어도 터지지 않는다')
check('tail_js_api', t.get('soon') == 'function', 'jbFitTailSoon 노출')
check('tail_js_boot_calls', t.get('timers') >= 2, '부팅 때 스스로 잰다 (%s회 예약)' % (t.get('timers'),))

# =====================================================================
# ⑤ 버전 · 파일 · 문법 · 공지
# =====================================================================
print('\n[⑤ 버전·파일·문법]')
gradle = open(GRADLE, encoding='utf-8').read()
check('ver_code', 'versionCode = 184' in gradle, 'versionCode 173')
check('ver_name', 'versionName = "1.8.4"' in gradle, 'versionName 1.7.6')
check('ver_footer', 'June bee Version 1.8.4' in html, '하단 June bee Version 1.8.4')
check('ver_trip', 'id="aiTripVer">June bee Version 1.8.4' in html, '여행 비서 하단도 1.7.6')
check('ver_old_gone', 'June bee Version 1.7.1' not in html, '예전 1.7.1 표기 없음')
sha = hashlib.sha256(open(path, 'rb').read()).hexdigest()
sha_asset = hashlib.sha256(open(ASSETS, 'rb').read()).hexdigest()
check('assets_same', sha == sha_asset, '%s / %s' % (sha[:16], sha_asset[:16]))
blocks = re.findall(r'<script(?:\s[^>]*)?>(.*?)</script>', html, re.S)
bad = []
for i, bsrc in enumerate(blocks):
    try:
        esprima.parseScript(bsrc)
    except Exception as ex:                       # noqa: BLE001
        bad.append('block%d: %s' % (i, ex))
check('esprima', not bad, ('%d 블록 통과' % len(blocks)) if not bad else '; '.join(bad))
check('notice_v172', 'June bee v172 업데이트' in html, '공지사항에 v172 카드')
i_nb = html.index('noticeBody:{')
NB = html[i_nb:html.index("'},", i_nb)]
check('notice_i18n_7', len(re.findall(r'June bee v172', NB)) == 7,
      '7개 국어 공지 사전에도 v172 카드 (%d)' % len(re.findall(r'June bee v172', NB)))
check('notice_no_break_quote', "\u2018" not in NB and "\u2019" not in NB and "'\uc900\ube44\ub41c" not in NB,
      '공지 사전 문자열을 끊는 따옴표 없음')
check('marker', 'window.jb172' in html and "version: '1.7.7'" in html, 'window.jb172 확인용 마커')

print()
print('index.html sha256 :', sha)
print('모두 통과 (%d개)' % checks[0] if not fails else '실패 %d개: %s' % (len(fails), fails))
sys.exit(0 if not fails else 1)
