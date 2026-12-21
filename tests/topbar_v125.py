# -*- coding: utf-8 -*-
"""v125 검사 — 상단 버튼 7개가 360dp(갤럭시 S21)에서 스크롤 없이 한 줄.

준 요청(2026-12-15)
  · v124 에서 상단 줄이 360dp 에서 28px 넘쳐 가로 스크롤이 생겼다 → "한 줄에 다 들어가게"
  · 줄을 나누지 않는다. 아주 좁은 폰(320dp)만 지금처럼 가로 스크롤 폴백.

바꾼 폭 요소
  ① 언어 선택: 지구 아이콘을 빼고 이름만 — 게다가 폭을 '가장 긴 항목'이 아니라
     '지금 고른 언어' 이름에 맞춘다(fitLangSelect + #uiLangProbe). 선택 동작·목록은 그대로.
  ② 좌우 패딩 4px→3px, 이모지 버튼(#themeBtn,#helpBtn,#setBtn) 2px, .topacts gap 3px→2px
  ③ 라벨 font-size 10.5px→10px, letter-spacing -0.2px
  ④ 🤖 말 보정 칩은 360dp 에서 축약되지 않고 '🤖 말 보정 켜짐/꺼짐' 그대로 (넘치면 v124 처럼 자동 축약)

계산 기준(실측 폭 모형 — 이모지 1.2em, 한글 1em, 라틴 0.6em, 공백 0.3em, letter-spacing 합산)
  360dp 내용 폭 = 360 − .wrap 좌우 16×2 − header 좌우 2×2 = 324px   (초과하면 안 된다)
  320dp 내용 폭 = 320 − 36 = 284px                                  (넘치면 가로 스크롤 허용)

  python3 tests/topbar_v125.py [index.html 경로]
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


fit_block = grab('v125 top fit')
labels_block = grab('v124 top labels')

# ---------- ① fitLangSelect (QuickJS + 가짜 화면) ----------
HARNESS = r'''
var W = { '한국어': 29, 'English': 45, 'Tiếng Việt': 55, 'Русский': 45, 'ไทย': 20, '日本語': 29, '中文': 19 };
var sel = {
  selectedIndex: 0,
  options: [{ textContent: '한국어' }, { textContent: 'English' }, { textContent: 'ไทย' },
            { textContent: '日本語' }, { textContent: '中文' }, { textContent: 'Tiếng Việt' },
            { textContent: 'Русский' }],
  style: {}
};
var probe = { textContent: '' };
Object.defineProperty(probe, 'offsetWidth', {
  get: function(){ return W[probe.textContent] || 0; }
});
var broken = false;
function $(id){
  if(broken) throw new Error('dom 없음');
  if(id === 'uiLangSel') return sel;
  if(id === 'uiLangProbe') return probe;
  return null;
}
var r = {};
function t(name, got){ r[name] = got; }
'''

TESTS = r'''
/* ①-1 화면 언어 한국어 — 폭이 '한국어' 글자에 맞춰 좁아진다 */
sel.selectedIndex = 0;
t('ko_pw', fitLangSelect());
t('ko_width', sel.style.width);
t('ko_probe', probe.textContent);

/* ①-2 가장 긴 항목(Tiếng Việt)을 골라도 그 이름 폭이면 된다 */
sel.selectedIndex = 5;
t('vi_pw', fitLangSelect());
t('vi_width', sel.style.width);

/* ①-3 목록이 바뀌어 모르는 이름이면 auto 그대로 (재지 못하면 되돌린다) */
probe.textContent = '';
sel.selectedIndex = 0;
sel.options[0].textContent = '';
sel.style.width = '63px';
t('blank_pw', fitLangSelect());
t('blank_width', sel.style.width);
sel.options[0].textContent = '한국어';

/* ①-4 화면이 없어도(예: 테스트) 터지지 않는다 */
broken = true;
t('safe', fitLangSelect());
broken = false;

/* ①-5 다시 부르면 값이 갱신된다 */
sel.selectedIndex = 0;
t('again_width', (fitLangSelect(), sel.style.width));

JSON.stringify(r);
'''

ctx = quickjs.Context()
got = json.loads(ctx.eval(HARNESS + '\n' + labels_block + '\n' + fit_block + '\n' + TESTS))

# ---------- ② 폭 계산 모형 ----------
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


def nchars(s):
    return len([c for c in s if ord(c) not in (0xFE0F, 0x200D)])


def spaced(s, fs, ls):
    return text_px(s, fs) + ls * nchars(s)


m = re.search(r'<div class="topacts">(.*?)\n      </div>', html, re.S)
topacts = m.group(1) if m else ''
want = ['proBtn', 'uiLangSel', 'mapToggleBtn', 'themeBtn', 'helpBtn', 'setBtn', 'aiCleanChip']   # v127: 다크 아이콘을 지도 오른쪽으로
ids = re.findall(r'id="([A-Za-z0-9_]+)"', topacts)

markup = {}
for bid, txt in re.findall(r'<button[^>]*id="([A-Za-z0-9_]+)"[^>]*>([^<]*)</button>', topacts):
    markup[bid] = txt.strip()
opts = [o.strip() for o in re.findall(r'<option[^>]*>([^<]*)</option>', topacts)]


def px(rule, prop, default=None):
    mm = re.search(prop + r':\s*(-?[0-9.]+)px', rule)
    return float(mm.group(1)) if mm else default


def pad_h(rule, default=0.0):
    mm = re.search(r'padding:\s*([^;]+);', rule)
    if not mm:
        return default
    v = mm.group(1).split()
    if len(v) == 1:
        return float(v[0].replace('px', '')) * 2
    return float(v[1].replace('px', '')) * 2


topacts_css = re.search(r'\.topacts\{([^}]*)\}', html).group(1)
btn_rule = re.search(r'\.mapbtn,\.probtn\{([^}]*)\}', html).group(1)
sel_rule = re.search(r'select\.mapbtn\{([^}]*)\}', html).group(1)
chip_rule = re.search(r'#aiCleanChip\{([^}]*)\}', html).group(1)
icon_rule = re.search(r'#themeBtn,#helpBtn,#setBtn\{([^}]*)\}', html).group(1)

fs_btn = px(btn_rule, 'font-size', 10.5)
fs_sel = px(sel_rule, 'font-size', fs_btn)
fs_chip = px(chip_rule, 'font-size', fs_btn)
ls = px(btn_rule, 'letter-spacing', 0.0)
gap = px(topacts_css, 'gap', 0.0)
pad_btn = pad_h(btn_rule)
pad_sel = pad_h(sel_rule, pad_btn)
pad_chip = pad_h(chip_rule, pad_btn)
pad_icon = pad_h(icon_rule, pad_btn)

# 화면에 실제로 그려지는 글자 (앱 · Pro 모드 · 한국어 화면)
RUNTIME = {'proBtn': '📥 오프라인팩', 'mapToggleBtn': '🗺️ 지도', 'aiCleanChip': '🤖 말 보정 꺼짐'}

widest = max(opts, key=lambda s: spaced(s, fs_sel, ls)) if opts else ''
cur_ko = '한국어'


def row(lang_label):
    out = []
    for cid in want:
        if cid == 'uiLangSel':
            out.append((cid, spaced(lang_label, fs_sel, ls) + pad_sel + 2))
        elif cid == 'aiCleanChip':
            out.append((cid, spaced(RUNTIME[cid], fs_chip, ls) + pad_chip + 2))
        else:
            pad = pad_icon if cid in ('themeBtn', 'helpBtn', 'setBtn') else pad_btn
            out.append((cid, spaced(RUNTIME.get(cid, markup.get(cid, '')), fs_btn, ls) + pad + 2))
    return out


def total_of(parts):
    return sum(w for _, w in parts) + gap * (len(parts) - 1)


parts_widest = row(widest)          # 폭 재기를 못 했을 때 (CSS 만: 가장 긴 항목 폭)
parts_ko = row(cur_ko)              # 지금 고른 언어 이름 폭


def with_sel_width(parts, sel_px):
    out = [(c, sel_px if c == 'uiLangSel' else w) for c, w in parts]
    return out


# fitLangSelect 가 실제로 넣는 폭 = ceil(글자 폭) + 좌우 여백 6 + 테두리 2 + 여유 2
def fitted(parts, label):
    return total_of(with_sel_width(parts, float(round(spaced(label, fs_sel, ls))) + 10))


total_widest = total_of(parts_widest)
total_ko = total_of(parts_ko)
total_runtime = fitted(parts_ko, cur_ko)     # 앱이 실제로 그리는 폭 (한국어 화면)

CONTENT_360 = 360 - 16 * 2 - 2 * 2     # .wrap 16px + header 2px
CONTENT_320 = 320 - 16 * 2 - 2 * 2

# ---------- 결과 ----------
fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-22s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-22s %s' % (name, detail))


print('topbar v125 검사 —', path)

# ① fitLangSelect
check('lang_ko_pw', got.get('ko_pw') == 29, '한국어 글자 폭 %r' % (got.get('ko_pw'),))
check('lang_ko_width', got.get('ko_width') == '39px', 'select 폭 %r (글자 29 + 여백 6 + 테두리 2 + 여유 2)'
      % (got.get('ko_width'),))
check('lang_probe_text', got.get('ko_probe') == '한국어', '재는 자에 지금 글자 %r' % (got.get('ko_probe'),))
check('lang_vi_width', got.get('vi_width') == '65px', 'Tiếng Việt %r' % (got.get('vi_width'),))
check('lang_blank_auto', got.get('blank_pw') == 0 and got.get('blank_width') == '',
      '못 재면 auto 로 되돌린다 (%r / %r)' % (got.get('blank_pw'), got.get('blank_width')))
check('lang_safe', got.get('safe') == 0, '화면이 없어도 터지지 않는다')
check('lang_again', got.get('again_width') == '39px', '다시 부르면 갱신 %r' % (got.get('again_width'),))

# ② 폭 계산
print('  칸별 폭(가장 긴 항목 %r 기준) = %s' % (widest, ' · '.join('%s %.0f' % (c, w) for c, w in parts_widest)))
print('  실제 폭(한국어 화면 · 선택 칸 %dpx) = %s'
      % (round(spaced(cur_ko, fs_sel, ls)) + 10,
         ' · '.join('%s %.0f' % (c, w) for c, w in with_sel_width(parts_ko, round(spaced(cur_ko, fs_sel, ls)) + 10.0))))
print('  총 폭 = %.1fpx  (360dp 내용 %dpx · 여유 %.1fpx)' % (total_runtime, CONTENT_360, CONTENT_360 - total_runtime))
print('  폭 재기 실패 폴백(가장 긴 항목 %r) = %.1fpx (여유 %.1fpx)'
      % (widest, total_widest, CONTENT_360 - total_widest))
print('  320dp 내용 %dpx → %s' % (CONTENT_320, '가로 스크롤' if total_widest > CONTENT_320 else '한 줄'))

check('width_7', ids == want, '상단 컨트롤 7개 %r' % (ids,))
check('width_fs', fs_btn == 10.0 and fs_sel == 10.0 and fs_chip == 10.0,
      '라벨 10px (%g / %g / %g)' % (fs_btn, fs_sel, fs_chip))
check('width_ls', ls == -0.2, 'letter-spacing %gpx' % ls)
check('width_pad', pad_btn == 6.0 and pad_chip == 6.0, '좌우 패딩 %gpx / %gpx (총)' % (pad_btn, pad_chip))
check('width_pad_icon', pad_icon == 4.0, '이모지 버튼 좌우 %gpx (총)' % pad_icon)
check('width_gap', gap == 2.0, 'gap %gpx' % gap)
check('width_360', total_runtime <= CONTENT_360,
      '360dp(내용 %dpx) 한 줄 — %.0fpx ≤ %dpx' % (CONTENT_360, total_runtime, CONTENT_360))
check('width_360_margin', CONTENT_360 - total_runtime >= 5.0,
      '여유 %.1fpx (글꼴이 조금 넓어도 안 넘치게)' % (CONTENT_360 - total_runtime))
check('width_360_fallback', total_widest <= CONTENT_360,
      '폭 재기를 못 해도 %.0fpx ≤ %dpx (가장 긴 항목 기준)' % (total_widest, CONTENT_360))
check('width_320_scroll', total_widest > 288 and 'overflow-x:auto' in topacts_css,
      '320dp(내용 288px 이하)는 지금처럼 가로 스크롤 폴백')

# ③ CSS·마크업
check('css_nowrap', 'flex-wrap:nowrap' in topacts_css, '한 줄 고정')
check('css_scroll', 'overflow-x:auto' in topacts_css, '가로 스크롤')
check('css_scrollbar_hidden', '.topacts::-webkit-scrollbar{display:none}' in html)
check('css_chip_nowrap', 'white-space:nowrap' in chip_rule)
check('css_btn_nowrap', 'white-space:nowrap' in btn_rule)
check('markup_no_globe', all('🌐' not in o for o in opts), '언어 선택 목록에 지구 아이콘 없음 %r' % (opts,))
check('markup_opts_7', len(opts) == 7, '언어 7개 그대로')
check('markup_probe', 'id="uiLangProbe"' in html, '폭 재는 자')
check('js_fit_call', 'fitLangSelect();' in html, 'applyUiLang 이 폭을 다시 맞춘다')
check('js_call_after_value', html.index("$('uiLangSel').value = uiLang;")
      < html.index('fitLangSelect(); }catch(e){}'), '값을 고른 뒤에 잰다')

# ④ 🤖 칩: 360dp 에서 축약되지 않고, 더 좁으면 짧은 라벨로 (v124 동작 유지)
CHIP_HARNESS = r"""
var uiLang = 'ko';
var UI_I18N = { ko: { offline: '오프라인팩', aiCleanChipOn: '🤖 켜짐', aiCleanChipOff: '🤖 꺼짐',
                      aiConnectNeed: '🔗 키 필요' },
                en: { offline: 'Offline', aiCleanChipOn: '🤖 On', aiCleanChipOff: '🤖 Off',
                      aiConnectNeed: '🔗 Key needed' } };
function uiT(k){ var p = UI_I18N[uiLang] || {}; return p[k] || UI_I18N.en[k] || UI_I18N.ko[k] || ''; }
function aiUiText(k, fb){ var s = uiT(k); return s || fb; }
var chip = { textContent: '', title: '',
  classList: { _s: {}, toggle: function(c, on){ if(on) this._s[c]=1; else delete this._s[c]; },
               remove: function(c){ delete this._s[c]; }, contains: function(c){ return !!this._s[c]; } } };
function aiEl(id){ return (id === 'aiCleanChip') ? chip : null; }
var bar = null;
var document = { querySelector: function(sel){ return (sel === '.topacts') ? bar : null; } };
function setBar(c, s){ bar = { clientWidth: c, scrollWidth: s }; }
var r = {}; function t(n, v){ r[n] = v; }
"""

# 360dp(내용 324px): 계산된 총 폭(%.0fpx)이면 긴 라벨도 넘치지 않는다
CHIP_TESTS_A = """
setBar(%d, %d);
t('long', fitAiChip(true));
t('text', chip.textContent);
JSON.stringify(r);
""" % (CONTENT_360, int(round(total_runtime)))

# 320dp(내용 284px): 넘친다 → 짧은 라벨
CHIP_TESTS_B = """
setBar(%d, %d);
t('short', fitAiChip(false));
t('text_short', chip.textContent);
JSON.stringify(r);
""" % (CONTENT_320, int(round(total_widest)))

chip_long = json.loads(quickjs.Context().eval(CHIP_HARNESS + '\n' + labels_block + '\n' + CHIP_TESTS_A))
chip_short = json.loads(quickjs.Context().eval(CHIP_HARNESS + '\n' + labels_block + '\n' + CHIP_TESTS_B))

check('chip_long_360', chip_long.get('long') == '🤖 말 보정 켜짐',
      '360dp 에서 축약 없이 %r' % (chip_long.get('long'),))
check('chip_text_360', chip_long.get('text') == '🤖 말 보정 켜짐', repr(chip_long.get('text')))
check('chip_short_320', chip_short.get('short') == '🤖 꺼짐' and chip_short.get('text_short') == '🤖 꺼짐',
      '좁으면 짧은 라벨 %r' % (chip_short.get('short'),))

# ⑤ 문법·파일·해시·버전
blocks = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
bad = 0
for b in blocks:
    try:
        esprima.parseScript(b)
    except Exception:
        bad += 1
check('js_parse', bad == 0, 'script %d개 esprima 통과' % len(blocks))

root_html = open(DEFAULT, 'rb').read()
asset_html = open(os.path.join(ROOT, 'android/app/src/main/assets/index.html'), 'rb').read()
import hashlib
h1 = hashlib.sha256(root_html).hexdigest()
h2 = hashlib.sha256(asset_html).hexdigest()
check('src_same_asset', h1 == h2, '%s / %s (%d bytes)' % (h1[:16], h2[:16], len(root_html)))
print('  index.html sha256 =', h1, '(%d bytes)' % len(root_html))

gradle = open(os.path.join(ROOT, 'android/app/build.gradle.kts'), encoding='utf-8').read()
check('src_ver_code', 'versionCode = 184' in gradle, 'versionCode 138')
check('src_ver_name', 'versionName = "1.8.4"' in gradle, 'versionName 1.3.8')

print()
if fails:
    print('실패 %d / %d' % (len(fails), checks[0]), fails)
    sys.exit(1)
print('모두 통과 (%d개)' % checks[0])
