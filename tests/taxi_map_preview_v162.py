# -*- coding: utf-8 -*-
"""v162 검사 — 🗺️ 택시 창 아래 지도 미리보기 + 전체화면 지도.

준 요청(2026-12-16) "1번으로"
  → 택시 창(#taxiModal) 안에서 위에는 자동 복사 + 택시 앱 열기 / 아고다 캡처 결과,
    바로 아래에는 우리 앱 지도 미리보기(#taxiMapWrap · #taxiMapFrame iframe)가 같이 뜨고
    ⛶ 전체화면 지도 버튼(#taxiMapFullBtn)으로 크게 열 수도 있다.

  python3 tests/taxi_map_preview_v162.py [index.html 경로]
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
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets', 'index.html')

fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-30s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-30s %s' % (name, detail))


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
        return ''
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
    return ''


CSS = block('<style>', '</style>')
TAXI_MK = block('<div id="taxiModal" hidden>', '<!-- ==== /v158 🚕 택시 ==== -->')
TAXI_BLK = block('var TAXI_COUNTRIES = [', '/* ==== /v158 🚕 택시 ==== */')
MAP_BLK = block('/* ==== v162 🗺️', '/* ==== /v162 🗺️ 택시 지도 미리보기 ==== */')
I18N_BLK = block('var V160_T = {', 'function v160ApplyExtraUi(){')
I18N_BLK = I18N_BLK[:I18N_BLK.rfind('function v160ApplyExtraUi(){')]
APPLY_BLK = block('function v160ApplyExtraUi(){', '\n  try{ if(typeof window')
PAINT = func_src(html, 'taxiPaintCard')
CLOSE = func_src(html, 'taxiClose')
MAPSTYLE = block('#taxiMapWrap{', '}')
FRAMESTYLE = block('#taxiMapFrame{', '}')

print('v162 검사 —', path)

# ======================================================================
# ① 마크업 — 택시 창 안, 결과 카드 바로 아래
# ======================================================================
print('\n[① 택시 창 안 지도 미리보기 박스]')
check('mk_wrap', 'id="taxiMapWrap"' in TAXI_MK, '#taxiMapWrap')
check('mk_wrap_hidden', 'id="taxiMapWrap" hidden' in TAXI_MK, '처음에는 접혀 있다')
check('mk_frame', 'id="taxiMapFrame"' in TAXI_MK and '<iframe' in TAXI_MK, '#taxiMapFrame iframe')
check('mk_frame_no_src', not re.search(r'id="taxiMapFrame"[^>]*\ssrc="(?!about)', TAXI_MK),
      '주소를 읽기 전에는 지도를 부르지 않는다')
check('mk_head_label', 'id="taxiMapHeadLabel">🗺️ 목적지 위치 확인<' in TAXI_MK, '머리줄 🗺️ 목적지 위치 확인')
check('mk_full_btn', 'type="button" id="taxiMapFullBtn">지도열기<' in TAXI_MK, 'v168: 지도열기 버튼')
check('mk_in_scroll', TAXI_MK.find('id="taxiScroll"') < TAXI_MK.find('id="taxiMapWrap"')
      < TAXI_MK.find('  </div>\n  <div id="taxiBar">'), '스크롤 영역 안(마지막 자식)')
check('mk_under_card', TAXI_MK.find('id="taxiCard"') < TAXI_MK.find('id="taxiMapWrap"'),
      '아고다 캡처 결과 카드 아래')
check('mk_frame_allow', 'allowfullscreen' in TAXI_MK, '전체화면 허용')

# ======================================================================
# ② CSS — 둥근 테두리 · 220px · 전체화면 버튼
# ======================================================================
print('\n[② 모양]')
check('css_wrap', '#taxiMapWrap{margin:' in CSS and 'border-radius:16px' in MAPSTYLE
      and 'overflow:hidden' in MAPSTYLE, '둥근 박스')
check('css_wrap_hidden', '#taxiMapWrap[hidden]{display:none}' in CSS, '접으면 자리도 차지 않는다')
check('css_frame', '#taxiMapFrame{' in CSS and 'height:220px' in FRAMESTYLE
      and 'width:100%' in FRAMESTYLE and 'border:0' in FRAMESTYLE, '높이 220px · 폭 100%')
check('css_head', '#taxiMapHead2{' in CSS and 'display:flex' in block('#taxiMapHead2{', '}'),
      '머리줄은 한 줄 flex')
check('css_btn', '#taxiMapFullBtn{' in CSS and 'min-height:34px' in block('#taxiMapFullBtn{', '}'),
      '손가락으로 누를 수 있는 버튼')

# ======================================================================
# ③ JS — 임베드 URL · 미리보기 · 정리 · 전체화면
# ======================================================================
print('\n[③ 지도 JS]')
check('js_url_fn', 'function taxiMapUrl(' in MAP_BLK, '주소 → 임베드 URL')
check('js_url_embed', "'https://maps.google.com/maps?q=' + encodeURIComponent(query)" in MAP_BLK
      and "'&z=16&output=embed'" in MAP_BLK, 'maps.google.com · z=16 · output=embed')
check('js_preview_fn', 'function taxiMapPreview(' in MAP_BLK, 'taxiMapPreview')
check('js_preview_show', 'wrap.hidden = false;' in MAP_BLK and 'fr.src = url;' in MAP_BLK,
      'iframe.src 를 걸고 판을 편다')
check('js_clear_fn', 'function taxiMapClear(' in MAP_BLK, 'taxiMapClear')
check('js_clear_blank', "fr.src = 'about:blank';" in MAP_BLK and 'removeAttribute' in MAP_BLK,
      '닫으면 iframe 을 비운다')
check('js_full_fn', 'function taxiMapFull(' in MAP_BLK, 'taxiMapFull')
check('js_full_open', 'aiOpenMap(q, 1500)' in MAP_BLK, '전체화면은 aiOpenMap(q, 1500) — 택시 창 1390 위')
check('js_full_fallback', 'taxiMapTarget(taxiLast)' in MAP_BLK, '주소가 없으면 목적지 이름으로')
check('js_btn_wire', "$('taxiMapFullBtn').addEventListener('click', taxiMapFull)" in MAP_BLK,
      '버튼 → 전체화면 지도')
check('js_paint_hook', 'taxiMapPreview(e.addr || e.place)' in PAINT, '카드를 칠할 때 같이 띄운다')
check('js_paint_clear', PAINT.find('if(!e){') >= 0 and PAINT[PAINT.find('if(!e){'):].find('taxiMapClear') >= 0,
      '새 사진을 고르면(카드 비우기) 지도도 접는다')
check('js_close_hook', 'taxiMapClear' in CLOSE, '택시 창을 닫으면 지도도 접는다')
check('js_guard', "typeof taxiMapPreview === 'function'" in PAINT and "typeof taxiMapClear === 'function'" in CLOSE,
      '다른 검사(블록만 실행)에서도 안전하게')
OPEN = func_src(html, 'taxiOpen')
check('js_open_hook', 'taxiMapPreview(taxiLast.addr || taxiLast.place)' in OPEN,
      '같은 예약으로 다시 열면 접어 둔 미리보기를 되살린다')

# ======================================================================
# ④ 7개 국어 — 목적지 위치 확인 · 전체화면 지도
# ======================================================================
print('\n[④ 7개 국어 문구]')
for key in ('taxiMapHead', 'taxiMapFull', 'taxiMapAlt'):
    ent = block(key + ':{', '},')
    ok = ent and all((lang + ':') in ent for lang in ('ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'))
    check('i18n_' + key, ok, key + ' 7개 국어')
check('i18n_ko_head', "taxiMapHead:{ko:'🗺️ 목적지 위치 확인'" in html, '한국어 그대로')
check('i18n_ko_full', "taxiMapFull:{ko:'지도열기'" in html, '한국어 지도열기')
for key, word in (('taxiMapHead', '目的地'), ('taxiMapFull', '地図'),
                  ('taxiMapHead', '查看目的地'), ('taxiMapFull', '打开地图'),
                  ('taxiMapHead', 'ปลายทาง'), ('taxiMapFull', 'เปิดแผนที่'), ('taxiMapHead', 'vị trí'),
                  ('taxiMapHead', 'destino'), ('taxiMapFull', 'Abrir mapa')):
    seg = block(key + ':{', '},')
    check('i18n_w_' + key + '_' + word[:3], word in seg, key + ' · ' + word)
check('i18n_apply_label', "txt('taxiMapHeadLabel', 'taxiMapHead')" in APPLY_BLK, '머리줄을 바꿔 끼운다')
check('i18n_apply_btn', "txt('taxiMapFullBtn', 'taxiMapFull')" in APPLY_BLK, '전체화면 버튼도')
check('i18n_apply_alt', "tip('taxiMapFrame', 'taxiMapAlt')" in APPLY_BLK, 'iframe 제목도')

# ======================================================================
# ⑤ 실행 검사 (quickjs)
# ======================================================================
print('\n[⑤ 실행 검사]')
HARNESS = r'''
var __els = {}, __calls = [], __toasts = [];
function noop(){}
function mkEl(id){
  var e = { id:id, innerHTML:'', textContent:'', hidden:false, className:'', src:'', style:{},
            addEventListener:function(t, f){ this['on' + t] = f; },
            setAttribute:noop, removeAttribute:function(k){ if(k === 'src') this.src = ''; },
            appendChild:noop, getAttribute:function(){ return ''; }, click:noop, parentNode:null };
  __els[id] = e; return e;
}
['taxiModal','taxiChips','taxiApps','taxiHint','taxiCard','taxiDest','taxiSay1','taxiSay2',
 'taxiPic','taxiShotInput','taxiMapWrap','taxiMapFrame','taxiMapFullBtn'].forEach(mkEl);
function $(id){ return __els[id] || null; }
var document = { body: { classList:{ add:noop, remove:noop } }, createElement:function(){
  return { style:{}, setAttribute:noop, appendChild:noop, addEventListener:noop, click:noop, parentNode:null }; } };
function setTimeout(fn, ms){ return 1; }
function toast(m){ __toasts.push(String(m)); }
var localStorage = { _d:{}, getItem:function(k){ return (k in this._d) ? this._d[k] : null; },
  setItem:function(k,v){ this._d[k] = String(v); }, removeItem:function(k){ delete this._d[k]; } };
function setInterval(){ return 1; }
function clearInterval(){}
var window = { open:function(){ return true; } };
var location = { href:'' };
var tl = 'th';
function effectiveForeign(){ return 'th'; }
function langDisplayName(c){ return String(c || 'en'); }
function aiHasKey(){ return true; }
function aiLocked(){ return false; }
function aiConnectOpen(){}
function aiShowSettings(){}
function aiErrorText(e){ return String(e || ''); }
function resizePhoto(){ return { then:function(){ return this; }, catch:function(){ return this; } }; }
function aiB64Of(u){ return String(u || ''); }
function aiPhotoResizeOpts(){ return { maxDim:800 }; }
function callAiProvider(){ return { then:function(){ return this; }, catch:function(){ return this; } }; }
function speakText(){}
function stopSpeak(){}
function openBigShow(){}
function aiOpenMap(q, z){ __calls.push(['map', String(q), Number(z)]); return true; }
function v157MuteSpeech(){}
function v157NowGen(){ return 0; }
function v157SpeakAllowed(){ return true; }
var AI_ASK_MAX_TOKENS = 360;
function transitGeoRead(){ return ''; }
var r = {}; function t(k, v){ r[k] = v; }
'''

JS = '\n'.join([HARNESS, TAXI_BLK, MAP_BLK, r'''
/* ---- 주소를 읽기 전: 지도는 접혀 있다 (마크업의 hidden 을 그대로) ---- */
__els.taxiMapWrap.hidden = true;
t('start_hidden', __els.taxiMapWrap.hidden);
t('start_src', __els.taxiMapFrame.src);

/* ---- [TAXI: …] 를 읽고 카드를 칠하면 지도 미리보기가 같이 뜬다 ---- */
var p = taxiParse('[TAXI: ABC Hotel | 123 Sukhumvit Rd, Bangkok | ไปที่นี่: 123 Sukhumvit Rd | เท่าไหร่ครับ]');
taxiLast = p;
t('paint_ret', taxiPaintCard());
t('wrap_hidden', __els.taxiMapWrap.hidden);
t('frame_src', __els.taxiMapFrame.src);
t('map_q', taxiMapQ);

/* ---- URL 형식 ---- */
t('url', taxiMapUrl('123 Sukhumvit Rd, Bangkok'));
t('url_empty', taxiMapUrl('   '));
t('url_trim', taxiMapUrl('  두  칸  '));

/* ---- ⛶ 전체화면 지도 ---- */
__calls = [];
t('full_ret', taxiMapFull());
t('full_calls', JSON.stringify(__calls));

/* ---- 주소가 없으면 목적지 이름으로 연다 ---- */
taxiMapClear();
taxiLast = { place:'Jomtien Beach Hostel', addr:'', say1:'', say2:'' };
__calls = [];
t('full_place', taxiMapFull());
t('full_place_calls', JSON.stringify(__calls));

/* ---- 택시 창을 닫으면 지도를 비우고 접는다 ---- */
taxiLast = p;
taxiPaintCard();
t('reopen_hidden', __els.taxiMapWrap.hidden);
t('close_ret', taxiClose());
t('closed_hidden', __els.taxiMapWrap.hidden);
t('closed_src', __els.taxiMapFrame.src);
t('closed_q', taxiMapQ);

/* ---- 닫았다가 같은 예약으로 다시 열면 미리보기가 되살아난다 ---- */
t('reopen_ret', taxiOpen('TH'));
t('reopen_shown', __els.taxiMapWrap.hidden);
t('reopen_src', __els.taxiMapFrame.src);

/* ---- 새 사진을 고르면(카드 비우기) 지도도 접힌다 ---- */
taxiLast = p;
taxiPaintCard();
taxiLast = null;
taxiPaintCard();
t('newphoto_hidden', __els.taxiMapWrap.hidden);
t('newphoto_src', __els.taxiMapFrame.src);

/* ---- 같은 주소를 다시 칠해도 그대로 ---- */
t('again', taxiMapPreview('ABC Hotel'));
t('again_src', __els.taxiMapFrame.src);
t('again_hidden', __els.taxiMapWrap.hidden);

/* ---- 빈 주소는 접는다 ---- */
t('empty_ret', taxiMapPreview(''));
t('empty_hidden', __els.taxiMapWrap.hidden);

JSON.stringify(r);
'''])

I18N_JS = '\n'.join([r'''
var r = {}; function t(k, v){ r[k] = v; }
var uiLang = 'ko';
''', I18N_BLK, r'''
t('ko_head', v160T('taxiMapHead'));
t('ko_full', v160T('taxiMapFull'));
var out = {};
['en', 'ja', 'zh', 'th', 'vi', 'es'].forEach(function(l){
  uiLang = l;
  out[l] = v160T('taxiMapHead') + ' | ' + v160T('taxiMapFull');
});
uiLang = 'ru';
t('ru_head', v160T('taxiMapHead'));
t('langs', JSON.stringify(out));
JSON.stringify(r);
'''])

res = json.loads(quickjs.Context().eval(JS))
check('run_start_hidden', res['start_hidden'] is True and res['start_src'] == '',
      '읽기 전에는 접혀 있고 지도를 부르지 않는다')
check('run_shown', res['paint_ret'] is True and res['wrap_hidden'] is False,
      '카드를 칠하면 미리보기가 펴진다')
check('run_src_addr', 'q=123%20Sukhumvit%20Rd%2C%20Bangkok' in res['frame_src']
      and 'z=16' in res['frame_src'] and 'output=embed' in res['frame_src'],
      res['frame_src'])
check('run_q', res['map_q'] == '123 Sukhumvit Rd, Bangkok', res['map_q'])
check('run_url', res['url'] == 'https://maps.google.com/maps?q=123%20Sukhumvit%20Rd%2C%20Bangkok&z=16&output=embed',
      res['url'])
check('run_url_empty', res['url_empty'] == '', '빈 주소는 URL 없음')
check('run_url_trim', res['url_trim'].endswith('q=%EB%91%90%20%EC%B9%B8&z=16&output=embed'),
      '공백은 한 칸으로')
calls = json.loads(res['full_calls'])
check('run_full', res['full_ret'] is True and calls == [['map', '123 Sukhumvit Rd, Bangkok', 1500]],
      '⛶ → 구글 지도 내비 · z 1500 (%r)' % (calls,))
pcalls = json.loads(res['full_place_calls'])
check('run_full_place', res['full_place'] is True and pcalls == [['map', 'Jomtien Beach Hostel', 1500]],
      '주소가 없으면 목적지 이름 (%r)' % (pcalls,))
check('run_closed', res['reopen_hidden'] is False and res['closed_hidden'] is True
      and res['closed_src'] in ('', 'about:blank') and res['closed_q'] == '',
      '닫으면 접고 iframe 을 비운다')
check('run_reopen', res['reopen_ret'] is True and res['reopen_shown'] is False
      and 'q=123%20Sukhumvit%20Rd%2C%20Bangkok' in res['reopen_src'],
      '다시 열면 같은 주소로 되살아난다')
check('run_newphoto', res['newphoto_hidden'] is True and res['newphoto_src'] in ('', 'about:blank'),
      '새 사진을 고르면 접는다')
check('run_again', res['again'] is True and res['again_hidden'] is False
      and 'q=ABC%20Hotel' in res['again_src'], '다시 칠하면 제자리에서 갱신')
check('run_empty', res['empty_ret'] is True and res['empty_hidden'] is True, '빈 주소는 접는다')

ires = json.loads(quickjs.Context().eval(I18N_JS))
langs = json.loads(ires['langs'])
check('run_ko', ires['ko_head'] == '🗺️ 목적지 위치 확인' and ires['ko_full'] == '지도열기',
      '한국어 지도열기')
check('run_ja', '目的地' in langs['ja'] and '地図' in langs['ja'], langs['ja'])
check('run_en', 'Destination' in langs['en'] and 'Open map' in langs['en'], langs['en'])
check('run_zh', '查看目的地' in langs['zh'] and '打开地图' in langs['zh'], langs['zh'])
check('run_th', 'ปลายทาง' in langs['th'] and 'เปิดแผนที่' in langs['th'], langs['th'])
check('run_vi', 'vị trí' in langs['vi'] and 'Mở bản đồ' in langs['vi'], langs['vi'])
check('run_es', 'destino' in langs['es'] and 'Abrir mapa' in langs['es'], langs['es'])
check('run_no_hangul', all(not re.search(r'[가-힣]', v) for v in langs.values()),
      '다른 언어에 한국어가 새지 않는다')
check('run_other_lang_en', 'Destination' in ires['ru_head'], 'ru 등은 영어로')

# ======================================================================
# ⑥ 버전 · 문법 · 같은 파일
# ======================================================================
print('\n[⑥ 버전 · 문법]')
check('ver_code', 'versionCode = 184' in gradle, 'versionCode 162')
check('ver_name', 'versionName = "1.8.4"' in gradle, 'versionName 1.6.2')
check('ver_footer', 'June bee Version 1.8.4' in html, '하단 June bee Version 1.8.4')
same = (os.path.exists(ASSETS) and open(ASSETS, 'rb').read() == open(path, 'rb').read())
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
