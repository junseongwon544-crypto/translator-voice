# -*- coding: utf-8 -*-
"""v161 검사 — 📋 택시 예약 캡처 자동 복사 + 붙여넣기 안내.

준 요청(2026-12-16)
  "이 화면에서 캡처 사진 불러오면 호텔 이름이나 주소가 자동 복사되고
   '호텔 이름이 복사되었습니다. 주소가 복사되었습니다. 목적지에 붙여넣기 하세요' 하면 어떨까.
   그럼 택시 앱 열고 붙여넣기만 하면 되잖아"
 → #taxiModal 의 📸 예약 캡처에서 [TAXI: 목적지 | 주소 | …] 를 읽자마자 copyToClipboard 로 즉시 복사
 → 카드 맨 위 #taxiCopyBanner 에 "'호텔명' 복사됨! 택시 앱 목적지에 붙여넣기 하세요" (7개 국어)
 → 호텔명과 주소가 다르면 📋 호텔명 복사 · 📋 주소 복사 버튼을 나란히 (같으면 한 번만)

  python3 tests/taxi_autocopy_v161.py [index.html 경로]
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
gradle = open(os.path.join(ROOT, 'android', 'app', 'build.gradle.kts'), encoding='utf-8').read()
kt = open(os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon',
                       'translatorvoice', 'MainActivity.kt'), encoding='utf-8').read()
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets', 'index.html')

fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-28s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-28s %s' % (name, detail))


def block(a, b, start=0):
    i = html.find(a, start)
    if i < 0:
        return ''
    j = html.find(b, i)
    if j < 0:
        return ''
    return html[i:j + len(b)]


def func_src(src, name):
    i = src.find('function ' + name + '(')
    if i < 0:
        raise SystemExit('function 없음: ' + name)
    k = src.find('{', i)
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


CSS = block('<style>', '</style>')
TAXI_MK = block('<div id="taxiModal" hidden>', '<!-- ==== /v158 🚕 택시 ==== -->')
TAXI_BLK = block('var TAXI_COUNTRIES = [', '/* ==== /v158 🚕 택시 ==== */')
COPY_BLK = block('var v161CopyLast = null;', '/* ==== /v161 📋 택시 자동 복사 ==== */')
V_DICT_I = html.find('var V160_T = {')
V_DICT_J = html.find('\n  };', V_DICT_I) if V_DICT_I >= 0 else -1
V160D = html[V_DICT_I:V_DICT_J + 6] if (V_DICT_I >= 0 and V_DICT_J > 0) else ''
V160T_FN = func_src(html, 'v160T')
V160F_FN = func_src(html, 'v160F')
APPLY = func_src(html, 'v160ApplyExtraUi')
COPY_FN = func_src(html, 'copyToClipboard') if 'function copyToClipboard(' in html else ''
EXEC_FN = func_src(html, 'v161ExecCopy') if 'function v161ExecCopy(' in html else ''
RUN_FN = func_src(html, 'taxiRun')

print('v161 검사 —', path)

# ======================================================================
# ① 마크업 — 카드 맨 위 배지 + 복사 버튼 두 개
# ======================================================================
print('\n[① 마크업]')
check('mk_banner', 'id="taxiCopyBanner"' in TAXI_MK, '카드 안 #taxiCopyBanner')
check('mk_banner_hidden', re.search(r'id="taxiCopyBanner"[^>]*hidden', TAXI_MK) is not None,
      '처음에는 숨어 있다')
check('mk_banner_top', 0 <= TAXI_MK.find('id="taxiCopyBanner"') < TAXI_MK.find('id="taxiDest"'),
      '결과(#taxiDest) 바로 위')
check('mk_btns', 'id="taxiCopyBtns"' in TAXI_MK, '#taxiCopyBtns 한 줄')
check('mk_btn_name', 'id="taxiCopyNameBtn"' in TAXI_MK and '📋 호텔명 복사' in TAXI_MK,
      '📋 호텔명 복사')
check('mk_btn_addr', 'id="taxiCopyAddrBtn"' in TAXI_MK and '📋 주소 복사' in TAXI_MK,
      '📋 주소 복사')
check('mk_btn_type', TAXI_MK.count('class="taxicopybtn"') == 2, '버튼 2개 (.taxicopybtn)')

# ======================================================================
# ② CSS — 눈에 띄는 초록 배지 · 두 버튼
# ======================================================================
print('\n[② CSS]')
BAN_CSS = block('#taxiCopyBanner{', '}')
check('css_banner', BAN_CSS != '' and '16a34a' in BAN_CSS, '초록 테두리·배경')
check('css_banner_bold', 'font-weight:900' in BAN_CSS, '읽히는 굵기')
check('css_banner_wrap', 'overflow-wrap:anywhere' in BAN_CSS, '긴 호텔명도 줄바꿈')
check('css_banner_hide', '#taxiCopyBanner[hidden]{display:none}' in CSS, '[hidden] 이면 숨김')
BTN_CSS = block('.taxicopybtn{', '}')
check('css_btn', BTN_CSS != '' and 'flex:1 1 0' in BTN_CSS, '두 버튼이 반씩')
check('css_btn_touch', 'min-height:40px' in BTN_CSS or 'min-height:44px' in BTN_CSS,
      '손가락 크기')

# ======================================================================
# ③ JS 정적 — 복사 순서 · 자동 호출 · 버튼
# ======================================================================
print('\n[③ JS 정적]')
check('js_block', COPY_BLK != '' and 'function taxiAutoCopy(' in COPY_BLK, 'v161 블록 있음')
check('js_copy_fn', COPY_FN != '', 'copyToClipboard 있음')
i_native = COPY_FN.find('AND.copyText')
i_web = COPY_FN.find('navigator.clipboard')
i_exec = EXEC_FN.find("execCommand('copy')")
i_fallback = COPY_FN.find('v161ExecCopy(s)')
check('js_copy_order', 0 <= i_native < i_web and i_exec > 0 and i_fallback > i_web,
      '앱 네이티브 → 웹 클립보드 → execCommand (%d/%d/%d/%d)' % (i_native, i_web, i_fallback, i_exec))
check('js_copy_ws', 'replace(/\\s+/g' in COPY_FN, '공백 정리')
check('js_auto_after_card', 0 <= RUN_FN.find('taxiPaintCard();') < RUN_FN.find('taxiAutoCopy('),
      '카드를 그린 뒤 바로 자동 복사')
check('js_auto_silent', 'taxiCopyShow(p.kind, p.val, true)' in COPY_BLK.replace(' ', ' ')
      or 'taxiCopyShow(p.kind, p.val, true)' in COPY_BLK, '자동 복사는 배지로만 알린다')
check('js_pick_name_first', 'if(p) return { kind:\'name\'' in COPY_BLK, '호텔명 우선 · 없으면 주소')
check('js_pick_dedupe', "a !== p" in COPY_BLK, '둘이 같으면 중복 복사 없음')
check('js_btn_two_only', 'p.name !== p.addr' in COPY_BLK, '다를 때만 두 버튼')
check('js_reset', 'function taxiCopyReset(' in COPY_BLK, '새 사진이면 배지·버튼 초기화')
check('js_repaint', 'function taxiCopyRepaint(' in COPY_BLK, '언어 바꾸면 배지도 다시')
check('js_repaint_hook', 'taxiCopyRepaint' in APPLY, 'applyUiLang → v160ApplyExtraUi 가 부른다')
check('js_btn_i18n', "txt('taxiCopyNameBtn'" in APPLY and "txt('taxiCopyAddrBtn'" in APPLY,
      '버튼 글자도 7개 국어')

# ======================================================================
# ④ 7개 국어 배너 문구
# ======================================================================
print('\n[④ 7개 국어]')
LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
for key in ['taxiCopyNameDone', 'taxiCopyAddrDone', 'taxiCopyNameBtn', 'taxiCopyAddrBtn',
            'taxiCopyToast']:
    row = re.search(r'\b' + key + r':\{(.*?)\},', V160D, re.S)
    body = row.group(1) if row else ''
    have = all((lang + ':') in body for lang in LANGS)
    check('i18n_' + key, have, '7개 국어' if have else '빠진 언어 있음')
row_name = re.search(r'taxiCopyNameDone:\{(.*?)\},', V160D, re.S)
row_addr = re.search(r'taxiCopyAddrDone:\{(.*?)\},', V160D, re.S)
body_name = row_name.group(1) if row_name else ''
body_addr = row_addr.group(1) if row_addr else ''
check('i18n_placeholder', body_name.count('{v}') == 7 and body_addr.count('{v}') == 7,
      '문구마다 {v} 자리')
check('i18n_ko_paste', '붙여넣기' in body_name and '복사' in body_name, '한국어: 복사됨 · 붙여넣기')
check('i18n_ko_addr', '주소' in body_addr, '한국어: 주소 복사됨')

# ======================================================================
# ⑤ 네이티브 다리 (MainActivity.kt)
# ======================================================================
print('\n[⑤ 앱 다리]')
check('kt_fn', 'fun copyText(' in kt, 'JsBridge.copyText')
check('kt_js_iface', '@JavascriptInterface' in kt[max(0, kt.find('fun copyText(') - 200):kt.find('fun copyText(')],
      '@JavascriptInterface 붙음')
check('kt_clip', 'ClipData.newPlainText' in kt, 'ClipData.newPlainText')
check('kt_import', 'import android.content.ClipData' in kt, 'ClipData import')
check('kt_ui_thread', 'setPrimaryClip' in kt, 'setPrimaryClip')

# ======================================================================
# ⑥ 실행 검사 (quickjs)
# ======================================================================
print('\n[⑥ 실행 검사]')
HARNESS = r'''
var __els = {}, __calls = [], __toasts = [], __clip = [];
function noop(){}
function mkEl(id){
  var e = { id:id, innerHTML:'', textContent:'', hidden:false, className:'', style:{},
            addEventListener:noop, setAttribute:noop,
            appendChild:function(n){ this.innerHTML += String((n && n.textContent) || ''); },
            getAttribute:function(){ return ''; }, click:noop, parentNode:null };
  __els[id] = e; return e;
}
['taxiCopyBanner','taxiCopyBtns','taxiCopyNameBtn','taxiCopyAddrBtn','taxiCard','taxiDest',
 'taxiSay1','taxiSay2','taxiPic','taxiHint'].forEach(mkEl);
function $(id){ return __els[id] || null; }
var __execOk = true, __area = 0;
var document = {
  body: { classList:{ add:noop, remove:noop }, appendChild:noop, removeChild:noop },
  createElement: function(tag){
    if(tag === 'textarea'){ __area++; return { style:{}, setAttribute:noop, value:'',
      appendChild:noop, closest:noop,
      select:function(){ __calls.push(['select', String(this.value)]); },
      setSelectionRange:noop, addEventListener:noop, className:'', id:'' }; }
    return { style:{}, setAttribute:noop, appendChild:noop, addEventListener:noop, className:'', id:'' };
  },
  execCommand: function(c){ __calls.push(['exec', String(c)]); return __execOk; },
  queryCommandSupported: function(){ return true; }
};
var AND = { copyText:function(t){ __clip.push(String(t)); return true; } };
var navigator = { clipboard:{ writeText:function(t){ __clip.push('web:' + String(t)); return { catch:noop }; } } };
function toast(m){ __toasts.push(String(m)); }
function taxiEsc(s){ return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;')
  .replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
var __lang = 'ko';
function v160UiLang(){ return __lang; }
var taxiLast = null;
var window = { jbTaxi: null };
var r = {}; function t(k, v){ r[k] = v; }
'''

JS = '\n'.join([HARNESS, V160D, V160T_FN, V160F_FN, COPY_BLK, r'''
/* ---- 복사 순서: 앱 네이티브 → 웹 → execCommand ---- */
t('copy_native', copyToClipboard('Jomtien Beach Hostel'));
t('clip_native', JSON.stringify(__clip));

__clip = [];
delete AND.copyText;
t('copy_web', copyToClipboard('413 Thappraya Rd'));
t('clip_web', JSON.stringify(__clip));

__clip = [];
var keepNav = navigator.clipboard;
delete navigator.clipboard;
t('copy_exec', copyToClipboard('  Sukhumvit   Soi 11  '));
t('clip_exec', JSON.stringify(__clip));
t('exec_calls', JSON.stringify(__calls));
t('copy_empty', copyToClipboard('   '));
navigator.clipboard = keepNav;
AND.copyText = function(x){ __clip.push(String(x)); return true; };

/* ---- AI 가 읽자마자 자동 복사 ---- */
var HOTEL = { place:'Jomtien Beach Hostel', addr:'413/1 Thappraya Rd, Jomtien, Pattaya', say1:'ไปที่นี่', say2:'เท่าไหร่' };
taxiLast = HOTEL;
__clip = [];
t('auto_ret', taxiAutoCopy(HOTEL));
t('auto_clip', JSON.stringify(__clip));
t('auto_banner_hidden', __els.taxiCopyBanner.hidden);
t('auto_banner', __els.taxiCopyBanner.innerHTML);
t('auto_btns_hidden', __els.taxiCopyBtns.hidden);
t('auto_btn_name_tx', __els.taxiCopyNameBtn.textContent);
t('auto_btn_addr_tx', __els.taxiCopyAddrBtn.textContent);
t('auto_btn_name_hid', __els.taxiCopyNameBtn.hidden);
t('auto_btn_addr_hid', __els.taxiCopyAddrBtn.hidden);

/* ---- 호텔명과 주소가 같으면 한 번만 ---- */
var SAME = { place:'Jomtien Beach Hostel', addr:'Jomtien Beach Hostel' };
taxiLast = SAME;
__clip = [];
t('same_ret', taxiAutoCopy(SAME));
t('same_clip', JSON.stringify(__clip));
t('same_btns', __els.taxiCopyBtns.hidden);

/* ---- 주소만 있으면 주소를 복사하고 '주소' 로 알린다 ---- */
var ADDR = { place:'', addr:'99/9 Moo 9, Pattaya' };
taxiLast = ADDR;
__clip = [];
t('addr_ret', taxiAutoCopy(ADDR));
t('addr_clip', JSON.stringify(__clip));
t('addr_banner', __els.taxiCopyBanner.innerHTML);

/* ---- 결과가 없으면 아무것도 복사하지 않는다 ---- */
taxiLast = null;
__clip = [];
t('none_ret', taxiAutoCopy({ place:'', addr:'' }));
t('none_clip', JSON.stringify(__clip));
t('none_banner_hidden', __els.taxiCopyBanner.hidden);

/* ---- 📋 호텔명 복사 · 📋 주소 복사 버튼 ---- */
taxiLast = HOTEL;
__clip = [];
t('btn_name_ret', taxiCopyDo('name'));
t('btn_name_clip', JSON.stringify(__clip));
t('btn_name_banner', __els.taxiCopyBanner.innerHTML);
__clip = [];
t('btn_addr_ret', taxiCopyDo('addr'));
t('btn_addr_clip', JSON.stringify(__clip));
t('btn_addr_banner', __els.taxiCopyBanner.innerHTML);
t('btn_toasts', JSON.stringify(__toasts));

/* ---- 언어를 바꾸면 떠 있는 배지도 그 언어로 ---- */
__lang = 'en';
t('repaint_ret', taxiCopyRepaint());
t('repaint_banner', __els.taxiCopyBanner.innerHTML);
t('repaint_btn', __els.taxiCopyAddrBtn.textContent);

/* ---- 언어별 문구 (7개 국어) ---- */
var LANGTXT = {};
['ko','en','ja','zh','th','vi','es'].forEach(function(l){
  __lang = l;
  LANGTXT[l] = taxiCopyBannerHTML('name', 'ABC Hotel', true)
             + ' || ' + taxiCopyBannerHTML('addr', '1 Sukhumvit Rd', true);
});
t('lang_txt', JSON.stringify(LANGTXT));

/* ---- 새 사진·닫기: 배지·버튼 초기화 ---- */
t('reset_ret', taxiCopyReset());
t('reset_banner', __els.taxiCopyBanner.hidden);
t('reset_btns', __els.taxiCopyBtns.hidden);
t('reset_last', JSON.stringify(v161CopyLast));

JSON.stringify(r);
'''])
res = json.loads(quickjs.Context().eval(JS))

check('run_copy_native', res['copy_native'] is True and res['clip_native'] == '["Jomtien Beach Hostel"]',
      '앱에서는 네이티브 클립보드로 바로')
check('run_copy_web', res['copy_web'] is True and res['clip_web'] == '["web:413 Thappraya Rd"]',
      '다리가 없으면 웹 클립보드')
check('run_copy_exec', res['copy_exec'] is True and res['clip_exec'] == '[]'
      and '["exec","copy"]' in res['exec_calls'], '둘 다 없으면 execCommand(copy)')
check('run_copy_trim', '["exec","copy"],["select","Sukhumvit Soi 11"]' in res['exec_calls']
      or '["select","Sukhumvit Soi 11"]' in res['exec_calls'],
      'execCommand 경로도 공백을 정리해 넣는다 (%s)' % res['exec_calls'])
check('run_copy_empty', res['copy_empty'] is False, '빈 값은 복사하지 않는다')
check('run_auto', res['auto_ret'] is True and res['auto_clip'] == '["Jomtien Beach Hostel"]',
      'AI 가 읽자마자 호텔명을 복사 (%s)' % res['auto_clip'])
check('run_banner_show', res['auto_banner_hidden'] is False, '배지가 보인다')
check('run_banner_text', 'Jomtien Beach Hostel' in res['auto_banner']
      and '복사됨' in res['auto_banner'] and '붙여넣기' in res['auto_banner'],
      '호텔명 + 복사됨 + 붙여넣기 안내')
check('run_btns', res['auto_btns_hidden'] is False and res['auto_btn_name_hid'] is False
      and res['auto_btn_addr_hid'] is False, '둘이 다르면 버튼 두 개')
check('run_btn_labels', res['auto_btn_name_tx'] == '📋 호텔명 복사'
      and res['auto_btn_addr_tx'] == '📋 주소 복사', '버튼 글자')
check('run_same_once', res['same_ret'] is True and res['same_clip'] == '["Jomtien Beach Hostel"]'
      and res['same_btns'] is True, '같으면 한 번만 · 버튼 숨김')
check('run_addr_only', res['addr_clip'] == '["99/9 Moo 9, Pattaya"]'
      and '주소' in res['addr_banner'] and '99/9 Moo 9, Pattaya' in res['addr_banner'],
      '주소만 있으면 주소 복사 · 주소 문구')
check('run_none', res['none_ret'] is False and res['none_clip'] == '[]'
      and res['none_banner_hidden'] is True, '읽을 값이 없으면 아무 일도 없다')
check('run_btn_name', res['btn_name_ret'] is True
      and res['btn_name_clip'] == '["Jomtien Beach Hostel"]'
      and 'Jomtien Beach Hostel' in res['btn_name_banner'], '📋 호텔명 복사')
check('run_btn_addr', res['btn_addr_ret'] is True
      and res['btn_addr_clip'] == '["413/1 Thappraya Rd, Jomtien, Pattaya"]'
      and '주소' in res['btn_addr_banner'], '📋 주소 복사')
check('run_btn_toast', len(json.loads(res['btn_toasts'])) >= 2, '눌렀을 때 짧은 알림')
check('run_repaint', res['repaint_ret'] is True and 'Paste' in res['repaint_banner']
      and res['repaint_btn'] == '📋 Copy address', '언어를 바꾸면 배지·버튼도 영어로')
lt = json.loads(res['lang_txt'])
korean_left = [l for l in lt if l != 'ko' and ('복사됨' in lt[l] or '붙여넣기' in lt[l])]
check('run_lang_7', len(lt) == 7 and not korean_left
      and lt['ko'].split(' || ')[0] != lt['en'].split(' || ')[0],
      '7개 국어 모두 그 언어 문구 (%r)' % korean_left)
check('run_lang_value', all('ABC Hotel' in lt[l] and '{v}' not in lt[l] for l in lt),
      '{v} 자리에 호텔명이 들어간다')
check('run_reset', res['reset_ret'] is True and res['reset_banner'] is True
      and res['reset_btns'] is True and res['reset_last'] == 'null',
      '새 사진이면 배지·버튼을 지운다')

# ======================================================================
# ⑦ 버전 · 문법 · 같은 파일
# ======================================================================
print('\n[⑦ 버전 · 문법]')
check('ver_code', 'versionCode = 184' in gradle, 'versionCode 161')
check('ver_name', 'versionName = "1.8.4"' in gradle, 'versionName 1.6.1')
check('ver_footer', 'June bee Version 1.8.4' in html, '하단 June bee Version 1.8.4')
same = (os.path.exists(ASSETS)
        and open(ASSETS, 'rb').read() == open(path, 'rb').read())
check('same_asset', same, 'index.html == assets/index.html')

scripts = re.findall(r'<script>(.*?)</script>', html, re.S)
ok_js, bad = True, ''
for s in scripts:
    if not s.strip():
        continue
    try:
        esprima.parseScript(s)
    except Exception as e:
        ok_js = False
        bad = str(e)[:90]
        break
check('esprima', ok_js, bad or '%d개 script 문법 통과' % len(scripts))

print()
if fails:
    print('실패 %d / %d — %s' % (len(fails), checks[0], ', '.join(fails)))
    sys.exit(1)
print('모두 통과 (%d개)' % checks[0])
