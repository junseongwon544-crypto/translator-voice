# -*- coding: utf-8 -*-
"""v124 검사 — 상단 라벨: '📥 오프라인팩' + 여백이 남으면 '🤖 말 보정 켜짐/꺼짐'.

준 요청(2026-12-15)
  · 상단 📥 버튼은 아이콘만으로 정체를 알기 어렵다 → '📥 오프라인팩' 글자까지 (웹·앱 동일)
  · 한 줄에 여백이 남으면 🤖 칩도 글자로('🤖 말 보정 켜짐 / 꺼짐'), 잠금이면 '🔗 키 필요'
  · 폭이 넘치면 지금처럼 nowrap + 가로 스크롤 (두 줄로 만들지 않는다)

index.html 안의 v124 블록을 그대로 떼어 QuickJS 로 실행한다 (가짜 DOM 의 .topacts 폭).

  python3 tests/topbar_v124.py [index.html 경로]
"""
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


def func_src(src, name):
    i = src.index('function ' + name + '(')
    k = src.index('{', i)
    depth, j, in_str = 0, k, None
    while j < len(src):
        c = src[j]
        if in_str:
            if c == '\\':
                j += 2
                continue
            if c == in_str:
                in_str = None
        elif c in '\'"`':
            in_str = c
        elif c == '{':
            depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0:
                return src[i:j + 1]
        j += 1
    raise SystemExit('unbalanced: ' + name)


labels_block = grab('v124 top labels')

HARNESS = r'''
var uiLang = 'ko';
var UI_I18N = { ko: { offline: '오프라인팩', aiCleanChipOn: '🤖 켜짐', aiCleanChipOff: '🤖 꺼짐',
                      aiConnectNeed: '🔗 키 필요' },
                en: { offline: 'Offline', aiCleanChipOn: '🤖 On', aiCleanChipOff: '🤖 Off',
                      aiConnectNeed: '🔗 Key needed' } };
function uiT(k){ var p = UI_I18N[uiLang] || {}; return p[k] || UI_I18N.en[k] || UI_I18N.ko[k] || ''; }
function aiUiText(k, fb){ var s = uiT(k); return s || fb; }

/* 가짜 칩·상단 줄 */
var chip = { textContent: '', title: '', classList: { _s: {}, toggle: function(c, on){ if(on) this._s[c]=1; else delete this._s[c]; },
             remove: function(c){ delete this._s[c]; }, contains: function(c){ return !!this._s[c]; } } };
function aiEl(id){ return (id === 'aiCleanChip') ? chip : null; }
var bar = null;
var document = {
  querySelector: function(sel){ return (sel === '.topacts') ? bar : null; }
};
function setBar(client, scroll){ bar = { clientWidth: client, scrollWidth: scroll }; }

var r = {};
function t(name, got){ r[name] = got; }
'''

TESTS = r'''
/* ============ ① 📥 오프라인팩 글자 ============ */
t('pack_ko', packTopLabel());
uiLang = 'en';
t('pack_en', packTopLabel());
uiLang = 'ko';

/* ============ ② 칩 라벨 — 여백이 남으면 긴 글자 ============ */
setBar(324, 295);                     /* v125 360dp(내용 324px): 실제 폭 295px — 넘치지 않는다 */
t('fit_on_fits', fitAiChip(true));
t('fit_off_fits', fitAiChip(false));
t('chip_text_after_fit', chip.textContent);

/* ============ ③ 좁아서 넘치면 짧은 라벨 + 가로 스크롤 ============ */
setBar(284, 330);                     /* v125 320dp(내용 284px): 긴 라벨이면 넘친다 · 가로 스크롤 */
t('fit_on_tight', fitAiChip(true));
t('fit_off_tight', fitAiChip(false));
t('chip_text_tight', chip.textContent);
t('overflow', topActsOverflow());

/* ============ ④ 화면이 아주 넓으면 다시 긴 라벨 ============ */
setBar(560, 470);
t('fit_wide', fitAiChip(true));

/* ============ ⑤ 영어 화면 ============ */
uiLang = 'en';
t('fit_en', fitAiChip(true));
uiLang = 'ko';

/* ============ ⑥ 잠금이면 '🔗 키 필요' (짧게) ============ */
t('need_label', aiUiText('aiConnectNeed', '🔗 키 필요'));

JSON.stringify(r);
'''

js = HARNESS + '\n' + labels_block + '\n' + TESTS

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


print('topbar v124 검사 —', path)

check('pack_ko', got.get('pack_ko') == '📥 오프라인팩', repr(got.get('pack_ko')))
check('pack_en', got.get('pack_en') == '📥 Offline', repr(got.get('pack_en')))
check('fit_on_fits', got.get('fit_on_fits') == '🤖 말 보정 켜짐', repr(got.get('fit_on_fits')))
check('fit_off_fits', got.get('fit_off_fits') == '🤖 말 보정 꺼짐', repr(got.get('fit_off_fits')))
check('chip_text_after_fit', got.get('chip_text_after_fit') == '🤖 말 보정 꺼짐', repr(got.get('chip_text_after_fit')))
check('fit_on_tight', got.get('fit_on_tight') == '🤖 켜짐', '넘치면 짧은 라벨 %r' % (got.get('fit_on_tight'),))
check('fit_off_tight', got.get('fit_off_tight') == '🤖 꺼짐', repr(got.get('fit_off_tight')))
check('overflow', got.get('overflow') is True, '넘침을 알아챈다')
check('fit_wide', got.get('fit_wide') == '🤖 말 보정 켜짐', repr(got.get('fit_wide')))
check('fit_en', got.get('fit_en') == '🤖 Fix on', repr(got.get('fit_en')))
check('need_label', got.get('need_label') == '🔗 키 필요', repr(got.get('need_label')))

# ---------- 소스 ----------
check('src_apply_pack', "el.textContent = packTopLabel();" in html,
      'applyUiLang 은 웹·앱 모두 📥 오프라인팩 (v133)')
check('src_no_web_diamond', "packMode ? packTopLabel() : '💎'" not in html,
      'v133: 웹(무료)에 💎 라벨이 남지 않는다')
check('src_init_pack', 'proBtn.textContent = packTopLabel();' in html, '처음 그릴 때도 같은 라벨')
check('src_chip_fit', 'var txt = fitAiChip(on);' in func_src(html, 'paintAiCleanChip'),
      '칩은 실제 폭을 재어 고른다')
check('src_theme_fit', 'paintAiCleanChip' in html[html.index('function paintTheme('):html.index('function paintTheme(') + 900],
      'paintTheme 도 라벨을 다시 잰다')
check('src_resize', "window.addEventListener('resize'" in html, '화면 폭이 바뀌면 다시 잰다')

topacts_css = re.search(r'\.topacts\{([^}]*)\}', html).group(1)
check('css_nowrap', 'flex-wrap:nowrap' in topacts_css, '한 줄 유지(nowrap)')
check('css_scroll', 'overflow-x:auto' in topacts_css, '넘치면 가로 스크롤')
chip_css = re.search(r'#aiCleanChip\{([^}]*)\}', html).group(1)
check('css_chip_nowrap', 'white-space:nowrap' in chip_css, '칩 글자도 줄바꿈 없음')

# 두 index.html 이 같은지 (앱 assets)
root_html = open(os.path.join(ROOT, 'index.html'), 'rb').read()
asset_html = open(os.path.join(ROOT, 'android/app/src/main/assets/index.html'), 'rb').read()
check('src_same_asset', root_html == asset_html, 'index.html = assets/index.html (%d bytes)' % len(root_html))

print()
if fails:
    print('실패 %d / %d' % (len(fails), checks[0]), fails)
    sys.exit(1)
print('모두 통과 (%d개)' % checks[0])
