# -*- coding: utf-8 -*-
"""v121 검사 — 준 요청 3건 (2026-12-15)

  ① 키가 없으면 맨 처음 한 번 + 1주일에 한 번 '🔗 무료 AI 연결' 안내를 띄운다
     (v123: 'ai_onboard_shown_at' 기준 7일 · 예전 완료 표시 ai_onboard_done_v1 은 무시)
  ② 무료 키 만들기 설명서 이미지(gemini-key-guide.png)를 안내 화면 안에 넣는다
     (탭하면 크게 보기 · 파일이 없으면 onerror 로 숨김)
  ③ 상단 컨트롤 7개(📥/💎 · 🌙 · 🌐언어 · 🗺️ · 📖 · ⚙️ · 🤖)를 한 줄에 — 아이콘 위주 컴팩트
     (좌우 패딩·gap 최소 · 넘치면 가로 스크롤 · 계산된 총 폭 ≤ 360px)

  index.html 안의 v119 ai-connect 블록을 그대로 떼어 QuickJS 로 실행한다.
  python3 tests/topbar_v121.py [index.html 경로]
"""
import hashlib
import json
import os
import re
import sys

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


connect_block = grab('v119 ai-connect')
top_labels_block = grab('v124 top labels')

HARNESS = r'''
/* ==== v164 시험 도우미 — 이 시험은 화면 언어 사전(V160_T)을 넣지 않는다.
   실제 코드와 같은 폴백으로 한국어 기본값을 그대로 돌려준다 (v160T 가 있으면 그걸 쓴다) ==== */
function v164T(k, d){ try{ if(typeof v160T === 'function') return v160T(k, d); }catch(e){} return (d == null) ? String(k) : d; }
function v164F(k, v, d){ try{ if(typeof v160F === 'function') return v160F(k, v, d); }catch(e){} return (d == null) ? String(k) : d; }
function v164Online(){ return true; }
function v164OfflineText(){ return v164T('netOffline', '인터넷 연결을 확인해 주세요'); }
function v164OfflineToast(){ return v164OfflineText(); }

/* ---------------- 가짜 localStorage ---------------- */
var __store = {};
var localStorage = {
  getItem: function(k){ return Object.prototype.hasOwnProperty.call(__store, k) ? __store[k] : null; },
  setItem: function(k, v){ __store[k] = String(v); },
  removeItem: function(k){ delete __store[k]; }
};
function seed(k, v){ __store[k] = v; }
function clearStore(){ for(var k in __store){ delete __store[k]; } }

/* ---------------- 가짜 화면 ---------------- */
function El(id){
  var self = this;
  this.id = id;
  this.hidden = false;
  this.textContent = '';
  this.value = '';
  this.title = '';
  this.placeholder = '';
  this.style = {};
  this._attrs = {};
  this._ev = {};
  this.classList = {
    _s: {},
    add: function(c){ self.classList._s[c] = true; },
    remove: function(c){ delete self.classList._s[c]; },
    toggle: function(c, on){
      if(on === undefined) on = !self.classList._s[c];
      if(on) self.classList._s[c] = true; else delete self.classList._s[c];
      return !!on;
    },
    contains: function(c){ return !!self.classList._s[c]; }
  };
}
El.prototype.addEventListener = function(ev, fn){ (this._ev[ev] = this._ev[ev] || []).push(fn); };
El.prototype.fire = function(ev, arg){ var l = this._ev[ev] || []; for(var i = 0; i < l.length; i++){ l[i](arg || { target: this }); } };
El.prototype.setAttribute = function(k, v){ this._attrs[k] = String(v); if(k === 'aria-label') this.ariaLabel = String(v); };
El.prototype.getAttribute = function(k){ return Object.prototype.hasOwnProperty.call(this._attrs, k) ? this._attrs[k] : null; };
El.prototype.focus = function(){};
var els = {};
function $(id){
  if(!els[id]){
    var e = new El(id);
    if(/Modal$/.test(id) || id === 'aiConnectStatus' || id === 'aiConnectClearBtn' || id === 'aiGuideZoom') e.hidden = true;
    els[id] = e;
  }
  return els[id];
}

/* ---------------- 가짜 타이머 ---------------- */
var timers = [];
function setTimeout(fn, ms){ var id = timers.length + 1; timers.push({ id:id, fn:fn, ms:(ms === undefined ? 0 : ms) }); return id; }
function clearTimeout(id){ for(var i = timers.length - 1; i >= 0; i--){ if(timers[i].id === id) timers.splice(i, 1); } }
function delays(){ var a = []; for(var i = 0; i < timers.length; i++) a.push(timers[i].ms); return a; }
function runTimers(){ var n = 0; while(timers.length && n < 20){ var j = timers.shift(); try{ j.fn(); }catch(e){} n++; } return n; }

/* ---------------- 가짜 알림·상태·AI ---------------- */
var toasts = [];
function toast(m){ toasts.push(String(m)); }
function aiSetConnStatus(t){ return t || ''; }
var provider = 'gemini';
function getAiProvider(){ return provider; }
function getAiKey(p){
  var q = p || provider;
  var k = localStorage.getItem('ai_key_' + q) || (q === 'gemini' ? localStorage.getItem('gemini_key_v1') : '') || '';
  return String(k).trim();
}

/* ---------------- 웹/앱 구분 ---------------- */
var AND = null;
var AI_PROXY_URL = 'https://june-bee-ai.example.workers.dev';
function webMode(){ AND = null; }
function appMode(){ AND = { ok: true }; }

var r = {};
function t(name, got){ r[name] = got; }
'''


def run_javascript(body):
    ctx = quickjs.Context()
    return json.loads(ctx.eval('var uiLang = "ko";\n' + HARNESS + '\n' + connect_block + '\n' + top_labels_block + '\n' + body))


# ---------- ① 키 없음 + 예전 완료 표시가 있어도 띄운다 (v123: 하루 한 번) ----------
a = run_javascript(r'''
webMode();
clearStore();
seed('ai_onboard_done_v1', '1');          /* 예전에 '나중에'를 눌러 남은 표시 */
t('needed_nokey_flag', aiOnboardNeeded());
t('chip_locked', paintAiCleanChip());
t('timer_delays', delays());
t('modal_before', $('aiConnectModal').hidden);
runTimers();
t('modal_after', $('aiConnectModal').hidden);
t('key_input_empty', $('aiConnectKeyInput').value);
t('hint', $('aiConnectHint').textContent);
t('note', $('aiConnectNote').textContent);
$('aiConnectLaterBtn').fire('click');
t('closed_after_later', $('aiConnectModal').hidden);
t('needed_after_later', aiOnboardNeeded());
t('later_flag', localStorage.getItem('ai_onboard_done_v1'));
t('locked_after_later', aiLocked());
JSON.stringify(r);
''')

# ---------- ② 키가 있으면 안 띄운다 ----------
b = run_javascript(r'''
webMode();
clearStore();
seed('gemini_key_v1', 'AIzaTESTKEY1234567890');
seed('ai_key_gemini', 'AIzaTESTKEY1234567890');
seed('ai_onboard_done_v1', '1');
t('needed_with_key', aiOnboardNeeded());
t('timer_delays_with_key', delays());
runTimers();
t('modal_with_key', $('aiConnectModal').hidden);
t('locked_with_key', aiLocked());
t('chip_with_key', paintAiCleanChip());
JSON.stringify(r);
''')

# ---------- ②-b 안내 이미지 탭 → 크게 보기 ----------
c = run_javascript(r'''
webMode();
clearStore();
t('zoom_before', $('aiGuideZoom').hidden);
$('aiConnectGuideImg').fire('click');
t('zoom_after', $('aiGuideZoom').hidden);
$('aiGuideZoomClose').fire('click');
t('zoom_closed', $('aiGuideZoom').hidden);
JSON.stringify(r);
''')

fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-26s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-26s %s' % (name, detail))


print('topbar v121 검사 —', path)

check('on_needed_no_key', a.get('needed_nokey_flag') is True, '키 없음 + 완료표시 → 그래도 띄운다')
check('on_chip_locked', '키 필요' in (a.get('chip_locked') or ''), repr(a.get('chip_locked')))
check('on_timer_1500', 1500 in (a.get('timer_delays') or []), repr(a.get('timer_delays')))
check('on_modal_hidden_before', a.get('modal_before') is True)
check('on_modal_shown', a.get('modal_after') is False, '1.5초 뒤 안내가 열린다')
check('on_key_input_empty', a.get('key_input_empty') == '')
check('on_hint', '언제든' in (a.get('hint') or '') and '⚙️' in (a.get('hint') or ''), repr(a.get('hint')))
check('on_note', '키 없이도' in (a.get('note') or ''), repr(a.get('note')))
check('on_later_closed', a.get('closed_after_later') is True)
check('on_needed_after_later', a.get('needed_after_later') is False,
      "v123: '나중에' 뒤 7일은 다시 안 띄운다")
check('on_locked_after_later', a.get('locked_after_later') is True, '앱은 그대로, AI 만 잠금')

check('on_needed_has_key', b.get('needed_with_key') is False, '키가 있으면 안 띄운다')
check('on_modal_stays_hidden', b.get('modal_with_key') is True)
check('on_locked_has_key', b.get('locked_with_key') is False)
check('on_chip_has_key', '키 필요' not in (b.get('chip_with_key') or ''),
      'v127: 키가 있으면 칩이 잠금 표시가 아니다 %r' % (b.get('chip_with_key'),))

check('zoom_hidden_first', c.get('zoom_before') is True)
check('zoom_opens', c.get('zoom_after') is False, '안내 이미지를 탭하면 크게')
check('zoom_closes', c.get('zoom_closed') is True)

# ---------- ②-c 소스: 안내 이미지 ----------
check('src_guide_img', 'id="aiConnectGuideImg"' in html and 'src="gemini-key-guide.png"' in html,
      '웹·앱 공통 상대경로')
check('src_guide_zoom', 'id="aiGuideZoom"' in html and 'id="aiGuideZoomImg"' in html)
check('src_guide_onerror', 'onerror=' in html.split('id="aiConnectGuideImg"')[1].split('>')[0],
      '파일이 없으면 조용히 숨김')
check('src_guide_relative', 'src="/gemini-key-guide.png"' not in html and 'src="../gemini-key-guide.png"' not in html)
i_step3 = html.index('id="aiConnectStep3"')
i_img = html.index('id="aiConnectGuideImg"')
i_make = html.index('id="aiConnectMakeBtn"')
check('src_guide_after_steps', i_step3 < i_img < i_make, '3단계 설명 아래 · 버튼 위')
check('src_guide_hint', 'id="aiConnectHint"' in html and '언제든 ⚙️' in html)

# ---------- ③ 상단 한 줄: 마크업 ----------
m = re.search(r'<div class="topacts">(.*?)\n      </div>', html, re.S)
topacts = m.group(1) if m else ''
ids = re.findall(r'id="([A-Za-z0-9_]+)"', topacts)
want = ['proBtn', 'uiLangSel', 'mapToggleBtn', 'themeBtn', 'helpBtn', 'setBtn', 'aiCleanChip']   # v127: 다크 아이콘을 지도 오른쪽으로
check('top_ids', ids == want, repr(ids))
check('top_chip_moved', 'id="aiCleanChip"' in topacts
      and 'id="aiCleanChip"' not in html[html.index('id="inPanelTop"'):html.index('<textarea id="input"')],
      'AI 보정 칩을 상단 한 줄로 옮겼다')
check('top_icons_only', all(len(x) <= 4 for x in re.findall(r'<button[^>]*id="(?:themeBtn|mapToggleBtn|helpBtn|setBtn|proBtn)"[^>]*>([^<]*)</button>', topacts)),
      '버튼 글자는 아이콘만 · 설명은 title')
check('top_btn_title', 'id="helpBtn" aria-label="사용법" title="사용법"' in topacts.replace('type="button" class="mapbtn" ', ''),
      '아이콘만 남기고 title·aria-label 에 전체 설명')

# ---------- ③ 상단 한 줄: CSS ----------
rules = [mm.group(1) for mm in re.finditer(r'\.topacts\{([^}]*)\}', html)]
check('css_rule_count', len(rules) >= 1 and len(rules) == html.count('.topacts{'), repr(len(rules)))
check('css_nowrap', all('flex-wrap:nowrap' in r for r in rules), '모든 .topacts 규칙이 한 줄 고정')
check('css_scroll', all('overflow-x:auto' in r for r in rules), '넘치면 가로 스크롤')
check('css_no_grid', 'grid-template-columns' not in ''.join(rules) and 'repeat(5' not in html)
check('css_no_wrap_media', not re.search(r'@media[^{]*\{[^}]*\.topacts[^}]*wrap', html), '좁은 폭에서도 줄바꿈 규칙 없음')
check('css_scrollbar_hidden', '.topacts::-webkit-scrollbar{display:none}' in html and 'scrollbar-width:none' in html)

btn_rule = re.search(r'\.mapbtn,\.probtn\{([^}]*)\}', html).group(1)
chip_rule = re.search(r'#aiCleanChip\{([^}]*)\}', html).group(1)
sel_rule = re.search(r'select\.mapbtn\{([^}]*)\}', html).group(1)


def px(rule, prop, default=None):
    mm = re.search(prop + r':\s*([0-9.]+)px', rule)
    return float(mm.group(1)) if mm else default


def pad_h(rule, default=0.0):
    mm = re.search(r'padding:\s*([^;]+);', rule)
    if not mm:
        return default
    v = mm.group(1).split()
    if len(v) == 1:
        return float(v[0].replace('px', '')) * 2
    return float(v[1].replace('px', '')) * 2


fs_btn = px(btn_rule, 'font-size', 10.5)
fs_sel = px(sel_rule, 'font-size', fs_btn)
fs_chip = px(chip_rule, 'font-size', 10.5)
h_btn = px(btn_rule, 'height', 0)
gap = px(rules[0], 'gap', 0)
pad_btn = pad_h(btn_rule)
pad_sel = pad_h(sel_rule, pad_h(btn_rule))
pad_chip = pad_h(chip_rule)

check('css_gap_tight', gap <= 6, 'gap %gpx ≤ 6px' % gap)
check('css_pad_tight', pad_btn <= 12 and pad_chip <= 12, '좌우 패딩 %gpx / %gpx (총)' % (pad_btn, pad_chip))
check('css_height', 34 <= h_btn <= 36, '버튼 높이 %gpx (34~36)' % h_btn)
check('css_no_minwidth', 'min-width' not in btn_rule.replace('min-height', ''), 'min-width 없음')
check('css_radius', 'border-radius' in btn_rule)

# ---------- ③ 계산된 총 폭 ≤ 360px ----------
def text_px(s, fs):
    total = 0.0
    for ch in s:
        o = ord(ch)
        if o in (0xFE0F, 0x200D):
            continue
        if 0x1F000 <= o <= 0x1FAFF or 0x2600 <= o <= 0x27BF or 0x2B00 <= o <= 0x2BFF or 0x2190 <= o <= 0x21FF:
            total += 1.2
        elif 0xAC00 <= o <= 0xD7AF or 0x3130 <= o <= 0x318F or 0x4E00 <= o <= 0x9FFF or 0x3040 <= o <= 0x30FF:
            total += 1.0
        elif ch == ' ':
            total += 0.3
        else:
            total += 0.6
    return total * fs


# 실제 마크업에서 버튼 글자를, 언어 선택은 가장 긴 항목을 폭으로 잡는다
labels = {}
for bid, txt in re.findall(r'<button[^>]*id="([A-Za-z0-9_]+)"[^>]*>([^<]*)</button>', topacts):
    labels[bid] = txt.strip()
opts = [o.strip() for o in re.findall(r'<option[^>]*>([^<]*)</option>', topacts)]
widest_opt = max(opts, key=lambda s: text_px(s, fs_sel)) if opts else ''

# 실제 화면(앱 · Pro)에서 그려지는 글자 — v125 기준
#   상단 7개가 한 줄에 다 들어가려면 가장 긴 칩 라벨('🤖 말 보정 꺼짐')까지 자리가 있어야 한다
RUNTIME_LABELS = {'proBtn': '📥 오프라인팩', 'mapToggleBtn': '🗺️ 지도',
                  'aiCleanChip': '🤖 말 보정 꺼짐'}

LS = -0.2   # v125: .mapbtn/.probtn/#aiCleanChip/select.mapbtn letter-spacing:-.2px


def spaced(s, fs):
    # text_px + letter-spacing (이모지 변형선택자·ZWJ 는 글자 수에서 뺀다)
    n = len([c for c in s if ord(c) not in (0xFE0F, 0x200D)])
    return text_px(s, fs) + LS * n


# v125: 이모지만 있는 버튼은 좌우 2px (#themeBtn,#helpBtn,#setBtn)
ICON_PAD = {'themeBtn': 2, 'helpBtn': 2, 'setBtn': 2}

parts = []
for cid in want:
    if cid == 'uiLangSel':
        parts.append((cid, spaced(widest_opt, fs_sel) + pad_sel + 2))
    elif cid == 'aiCleanChip':
        parts.append((cid, spaced(RUNTIME_LABELS['aiCleanChip'], fs_chip) + pad_chip + 2))
    else:
        p = ICON_PAD.get(cid, pad_btn)
        parts.append((cid, spaced(RUNTIME_LABELS.get(cid, labels.get(cid, '')), fs_btn) + p + 2))

total = sum(p[1] for p in parts) + gap * (len(parts) - 1)
detail = ' · '.join('%s %.0f' % (cid, w) for cid, w in parts)
print('  총 폭 = %.1fpx (gap %g×%d 포함) → %s' % (total, gap, len(parts) - 1, detail))
print('  언어 칸은 가장 긴 항목 %r 기준 (%.0fpx) — 실제로는 지금 고른 언어 폭에 맞춘다'
      % (widest_opt, spaced(widest_opt, fs_sel)))
# v125: 360dp 화면의 내용 폭 = 360 − .wrap 좌우 16×2 − header 좌우 2×2 = 324px
CONTENT_360 = 360 - 16 * 2 - 2 * 2
check('width_360', total <= CONTENT_360,
      '360dp(내용 %dpx)에 한 줄로 들어간다 (%.0fpx · 여유 %.0fpx)' % (CONTENT_360, total, CONTENT_360 - total))
# 320dp(내용 284px) 같은 아주 좁은 폰은 줄을 나누지 않고 가로 스크롤(css_scroll)로 이어 쓴다
check('width_320_scroll', 'overflow-x:auto' in rules[0] and total > 320 - 36,
      '320dp 는 가로 스크롤 폴백 (%.0fpx > 284px)' % total)
check('width_7', len(parts) == 7, '상단 컨트롤 7개')
check('width_lang_fit', 'function fitLangSelect(' in html,
      'v125: 언어 선택 폭을 지금 고른 언어 이름에 맞춘다')
check('width_probe', 'id="uiLangProbe"' in html, '폭을 재는 자가 있다')

# ---------- 파일·해시 ----------
root_html = open(DEFAULT, 'rb').read()
asset = os.path.join(ROOT, 'android/app/src/main/assets/index.html')
asset_html = open(asset, 'rb').read()
h1 = hashlib.sha256(root_html).hexdigest()
h2 = hashlib.sha256(asset_html).hexdigest()
check('src_same_asset', h1 == h2 and len(root_html) == len(asset_html), '%s / %s' % (h1[:16], h2[:16]))
print('  index.html sha256 =', h1, '(%d bytes)' % len(root_html))

img_root = os.path.join(ROOT, 'gemini-key-guide.png')
img_asset = os.path.join(ROOT, 'android/app/src/main/assets/gemini-key-guide.png')
ok_img = os.path.exists(img_root) and os.path.exists(img_asset)
same_img = ok_img and open(img_root, 'rb').read() == open(img_asset, 'rb').read()
check('src_img_files', ok_img, '저장소 루트 + assets 두 곳')
check('src_img_same', same_img, '%d bytes' % (os.path.getsize(img_root) if ok_img else 0))

gradle = open(os.path.join(ROOT, 'android/app/build.gradle.kts'), encoding='utf-8').read()
check('src_ver_code', 'versionCode = 184' in gradle, 'v140 (versionCode 140)')
check('src_ver_name', 'versionName = "1.8.4"' in gradle, 'versionName 1.3.8')

print()
if fails:
    print('실패 %d / %d' % (len(fails), checks[0]), fails)
    sys.exit(1)
print('모두 통과 (%d개)' % checks[0])
