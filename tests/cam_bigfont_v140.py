# -*- coding: utf-8 -*-
"""v140 검사 — 📷 사진찍기 카메라 권한 크래시 수정 + 📺 전체화면 글씨 크기 + 라벨 이름

준 신고(2026-12-15 밤)
  ① "메뉴 사진찍기 누르면 카메라가 뜨게. 근데 누르면 어플이 꺼져"
     → AndroidManifest 에 CAMERA 권한은 선언돼 있는데 실행 중 권한을 묻지 않고 곧바로
       ACTION_IMAGE_CAPTURE 를 불려 SecurityException → 앱이 꺼졌다.
       이제는 사진찍기 전에 권한을 먼저 묻고(REQ_CAMERA_PICK), 허용되면 그때 카메라를 연다.
       · onShowFileChooser 는 권한을 묻는 동안에도 반드시 true 로 답한다
         (finishFileChooser(null) 을 먼저 부르면 WebView 콜백이 사라져 사진첩이 멈춘다)
       · startCameraCapture 는 Throwable 까지 잡고, 카메라 앱이 없으면 사진 선택기로 넘어간다
  ② "확대가 전체화면으로 글씨가 변경이 안 됐어" (+ 정정) "글씨를 확대에서 전체화면으로 아이콘 글씨를 바꾸자고"
     → 버튼 이름을 🔍 크게 / 🔍 확대 에서 📺 전체화면 으로 (6개 언어 · 주문표 큰 화면 버튼까지)

  ★ v142 정정 — 준 요청(2026-12-15 23:47) "확대에서 전체화면 바뀐 글씨가 너무 커. 처음이 좋아"
     · v140 이 올렸던 140px 상한은 되돌렸다. 다시 처음(v138/v139)처럼 글자 수·폭으로 고른다
       (JB136.bigFontPx · 최대 64px · 최소 20px) · 📺 전체화면 라벨은 그대로

  python3 tests/cam_bigfont_v140.py [index.html 경로]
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
kt_path = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon',
                       'translatorvoice', 'MainActivity.kt')
kt = open(kt_path, encoding='utf-8').read()
manifest = open(os.path.join(ROOT, 'android', 'app', 'src', 'main', 'AndroidManifest.xml'), encoding='utf-8').read()
paths_xml_path = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'res', 'xml', 'file_paths.xml')
paths_xml = open(paths_xml_path, encoding='utf-8').read() if os.path.exists(paths_xml_path) else ''

fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-32s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-32s %s' % (name, detail))


def grab(tag):
    start = html.index('/* ==== ' + tag)
    end = html.index('/* ==== /' + tag)
    end = html.index('*/', end) + 2
    return html[start:end]


def kt_fun(name):
    """Kotlin 함수 하나의 본문을 잘라 온다 (중괄호 짝으로)."""
    i = kt.index('fun ' + name + '(')
    j = kt.index('{', i)
    depth = 0
    k = j
    while k < len(kt):
        if kt[k] == '{':
            depth += 1
        elif kt[k] == '}':
            depth -= 1
            if depth == 0:
                return kt[i:k + 1]
        k += 1
    return kt[i:]


logic_block = grab('v136 fx + menu logic')
wire_block = grab('v136 travel killer wiring')

HARNESS = r'''
/* ---------- 가짜 DOM ---------- */
var __els = {};
function mk(id){
  var e = {
    id: id, hidden: false, textContent: '', innerHTML: '', className: '', value: '',
    style: {}, dataset: {}, options: [], children: [], attrs: {}, clicks: {},
    classList: {
      _s: {},
      add: function(c){ this._s[c] = 1; },
      remove: function(c){ delete this._s[c]; },
      contains: function(c){ return !!this._s[c]; }
    },
    setAttribute: function(k, v){ this.attrs[k] = String(v); },
    getAttribute: function(k){ return this.attrs[k]; },
    appendChild: function(c){ this.children.push(c); if(c.tag === 'option') this.options.push(c); return c; },
    addEventListener: function(t, fn){ (this.clicks[t] = this.clicks[t] || []).push(fn); },
    fire: function(t){ var l = this.clicks[t] || []; for(var i = 0; i < l.length; i++){ l[i].call(this, { target: this }); } },
    click: function(){ this.fire('click'); },
    scrollIntoView: function(){},
    focus: function(){}
  };
  __els[id] = e;
  return e;
}
var __made = 0;
var document = {
  getElementById: function(id){ return __els[id] || null; },
  createElement: function(tag){ var e = mk('__made' + (++__made)); e.tag = tag; e.checked = false; return e; }
};
var __mo = null;
function MutationObserver(cb){ this.observe = function(){}; __mo = cb; }
var __winEvents = {};
var window = {
  innerWidth: 360,
  innerHeight: 600,
  addEventListener: function(t, fn){ (__winEvents[t] = __winEvents[t] || []).push(fn); }
};
var __timers = 0;
function setTimeout(fn, ms){ __timers++; try{ fn(); }catch(e){} return __timers; }
function clearTimeout(){}
var localStorage = {
  store: {},
  getItem: function(k){ return Object.prototype.hasOwnProperty.call(this.store, k) ? this.store[k] : null; },
  setItem: function(k, v){ this.store[k] = String(v); },
  removeItem: function(k){ delete this.store[k]; }
};
var navigator = { onLine: false, geolocation: { getCurrentPosition: function(){} } };
var fetch = function(){ return { then: function(){ return this; }, catch: function(){ return this; } }; };

/* ---------- 앱 바깥 변수·함수 흉내 ---------- */
var uiLang = 'ko', sl = 'ko', tl = 'th', lastForeign = 'th';
var last = { q:'', text:'', to:'th' };
var out = mk('out'); out.classList.add('empty');
var input = mk('input');
var toasts = [];
function toast(m){ toasts.push(String(m)); return String(m); }
function langLabel(c){ return ({ ko:'한국어', th:'태국어', en:'영어', ja:'일본어', zh:'중국어', vi:'베트남어' })[c] || c; }
function findLangCode(c){ return c; }
function effectiveForeign(){ return tl; }
function resolvedTarget(f){ return tl; }
var lockedListen = false, which = null;
function clearMicLock(){ lockedListen = false; }
function stopListen(){}
function stopDialog(){}
function startLockedListen(w){ lockedListen = true; which = w; }
function paintCleanSettings(){}
function aiHasKey(){ return true; }
function aiLocked(){ return false; }
function aiConnectOpen(){}
function aiShowSettings(){}
var aiPhotoB64 = '';
var __aiReply = '', __camClicks = 0;
function callAiProvider(prompt, img, opts){
  var chain = { then: function(ok){ try{ ok(__aiReply); }catch(e){} return chain; }, catch: function(){ return chain; } };
  return chain;
}
function aiErrorText(e){ return 'err'; }
function langDisplayName(c, l){ return langLabel(c); }
function stopSpeak(){}
function speakText(t, c){}

/* ---------- 화면 요소 ---------- */
var IDS = ['bigShowModal','bigShowStage','bigShowWrap','bigShowText','bigShowSrc','bigShowHint','bigShowBtn',
  'bigShowCloseBtn','bigLangRow','bigCtlRow','bigRotateBtn','bigSrcMicBtn','bigTgtMicBtn','micLockBtn','micLockBtn2',
  'fxBadge','setModal','setBtn','fxSection','fxTitle','fxHomeLab','fxLocalLab','fxHomeSel','fxLocalSel',
  'fxManualInput','fxManualSave','fxManualReset','fxRateNote',
  'aiModal','aiBtn','aiMainBox','aiResultBox','aiMenuOrderBtn','aiMenuBox','aiMenuHead','aiMenuList',
  'aiMenuOpts','aiMenuMakeBtn','aiMenuNote','aiAlbumInput','aiAlbumBtn','aiCamInput','aiCamBtn',
  'orderCardModal','orderCardCard','orderCardTitle','orderCardForeign','orderCardHome','orderCardTotal',
  'orderCardBigBtn','orderCardSpeakBtn','orderCardBackBtn','orderCardCloseBtn','aiAns'];
for(var mi = 0; mi < IDS.length; mi++) mk(IDS[mi]);
__els['bigShowModal'].hidden = true;
__els['orderCardModal'].hidden = true;
__els['aiModal'].hidden = true;
__els['setModal'].hidden = true;
__els['fxBadge'].hidden = true;
__els['aiMenuBox'].hidden = true;

/* ---------- 실제 화면처럼 잰다 ----------
   #bigShowWrap 은 bsApplyRot 이 px 로 폭·높이를 정한다 (0° 360×600 · 90° 600×360).
   #bigShowText 는 그 폭에서 글자를 접어 줄 수를 세고, 높이는 줄수 × 크기 × 1.2 로 잰다. */
__els['bigShowStage'].clientWidth = 360;
__els['bigShowStage'].clientHeight = 600;
var __srcH = 0;                                  // 원문(#bigShowSrc)이 차지하는 높이
Object.defineProperty(__els['bigShowWrap'], 'clientWidth', { get: function(){
  return parseFloat(this.style.width) || 360;
}});
Object.defineProperty(__els['bigShowWrap'], 'clientHeight', { get: function(){
  return parseFloat(this.style.height) || 600;
}});
Object.defineProperty(__els['bigShowSrc'], 'offsetHeight', { get: function(){ return __srcH; } });
Object.defineProperty(__els['bigShowText'], 'clientWidth', { get: function(){
  return __els['bigShowWrap'].clientWidth;
}});
Object.defineProperty(__els['bigShowText'], 'clientHeight', { get: function(){
  return Math.min(__els['bigShowWrap'].clientHeight, this.scrollHeight);
}});
Object.defineProperty(__els['bigShowText'], 'scrollWidth', { get: function(){
  return this.clientWidth;                       // overflow-wrap:anywhere 라 폭으로는 안 넘친다
}});
Object.defineProperty(__els['bigShowText'], 'scrollHeight', { get: function(){
  var size = parseFloat(this.style.fontSize) || 40;
  var w = this.clientWidth || 340;
  var per = Math.max(1, Math.floor(w / (size * 0.58)));
  var text = String(this.textContent || '');
  var lines = 0;
  var parts = text.split('\n');
  for(var i = 0; i < parts.length; i++){
    lines += Math.max(1, Math.ceil((parts[i].length || 1) / per));
  }
  if(!text) lines = 0;
  return Math.round(lines * size * 1.2);
}});
var r = {};
function t(k, v){ r[k] = v; }
'''

TESTS = r'''
function openWith(foreign, home, srcH){
  __srcH = srcH || 0;
  out.textContent = foreign;
  out.classList.remove('empty');
  input.value = home || '';
  __els['bigShowBtn'].click();
  return __els['bigShowText'].style.fontSize;
}
function fontPx(el){ return parseFloat(el.style.fontSize) || 0; }
function needH(el){
  // 지금 크기에서 실제로 필요한 높이 / 쓸 수 있는 높이
  return { need: el.scrollHeight, avail: (__els['bigShowWrap'].clientHeight - __srcH - 24) };
}

/* ==================== ① 짧은 말 = 처음 크기 (v142: 글자 수·폭으로 고름 · 최대 64px) ==================== */
openWith('네', 'ครับ');
t('cap1char', fontPx(__els['bigShowText']));
t('cap_under_64', fontPx(__els['bigShowText']) <= 64);
t('cap_gt_40', fontPx(__els['bigShowText']) > 40);
t('cap_fits', needH(__els['bigShowText']).need <= needH(__els['bigShowText']).avail + 2);
openWith('얼마예요', 'เท่าไหร่');
t('cap_short3', fontPx(__els['bigShowText']));
t('cap_short_under64', fontPx(__els['bigShowText']) <= 64);
t('cap_short_fits', needH(__els['bigShowText']).need <= needH(__els['bigShowText']).avail + 2);

/* ==================== ② 긴 문장 = 넘치지 않게 줄인다 ==================== */
var LONG = '오늘 저녁에 이 식당에서 똠얌꿍과 팟타이를 두 접시 주문하려고 하는데 맵기를 조금 줄여 주실 수 있나요 그리고 물은 얼음 적게 주세요 정말 감사합니다 좋은 하루 되세요';
t('long_ok', openWith(LONG, '') !== '');
t('long_font', fontPx(__els['bigShowText']));
t('long_smaller', fontPx(__els['bigShowText']) < 64);
t('long_in_box', needH(__els['bigShowText']).need <= needH(__els['bigShowText']).avail + 2);
t('long_not_tiny', fontPx(__els['bigShowText']) >= 20);    // 최소 20px 아래로는 안 내려간다

/* ==================== ③ 90° 로 눕히면 넓어진 폭으로 다시 계산 ==================== */
var f0 = openWith('안녕하세요 이거 얼마예요', 'สวัสดี อันนี้เท่าไหร่');
__els['bigRotateBtn'].click();
var f90 = __els['bigShowText'].style.fontSize;
t('rot_wrap_w', __els['bigShowWrap'].style.width);
t('rot_wrap_h', __els['bigShowWrap'].style.height);
t('rot_font', fontPx(__els['bigShowText']));
t('rot_in_box', needH(__els['bigShowText']).need <= needH(__els['bigShowText']).avail + 2);
t('rot_short_cap', (function(){
  __els['bigShowCloseBtn'].click();
  openWith('네', '');
  __els['bigRotateBtn'].click();
  return fontPx(__els['bigShowText']);
})());
__els['bigShowCloseBtn'].click();

/* ==================== ④ 원문(#bigShowSrc)이 있으면 그만큼 글씨를 줄인다 ==================== */
var fNoSrc = openWith('이거 얼마예요 두 접시 주문할게요 맵기는 빼 주세요', '', 0);
__els['bigShowCloseBtn'].click();
var fSrc = openWith('이거 얼마예요 두 접시 주문할게요 맵기는 빼 주세요', 'อันนี้เท่าไหร่ สองจาน ไม่เผ็ด', 120);
t('src_font_nosrc', fontPx({ style: { fontSize: fNoSrc } }));
t('src_font', fontPx(__els['bigShowText']));
t('src_shrinks', fontPx(__els['bigShowText']) <= fontPx({ style: { fontSize: fNoSrc } }));
t('src_in_box', needH(__els['bigShowText']).need <= needH(__els['bigShowText']).avail + 2);
__els['bigShowCloseBtn'].click();

/* ==================== ⑤ 다시 열면 0° · 처음 크기 ==================== */
out.textContent = '네';
input.value = '';
__els['bigShowBtn'].click();
t('reopen_rot', __els['bigShowWrap'].attrs['data-rot']);
t('reopen_font', fontPx(__els['bigShowText']));
'''

ctx = quickjs.Context()
ctx.eval(HARNESS)
ctx.eval(logic_block)
ctx.eval(wire_block)
ctx.eval(TESTS)
res = json.loads(ctx.eval('JSON.stringify(r)'))

print('v140 📷 카메라 권한 · 📺 전체화면 검사 —', path)

# ======================================================================
# ① MainActivity.kt — 카메라 권한을 먼저 묻는다
# ======================================================================
show_chooser = kt_fun('onShowFileChooser')
cam_fun = kt_fun('startCameraCapture')
perm_cb = kt_fun('onRequestPermissionsResult')

check('kt_req_const', 'const val REQ_CAMERA_PICK = 3004' in kt, 'REQ_CAMERA_PICK 상수')
check('kt_pending_flag', 'private var pendingCameraChooser = false' in kt, 'pendingCameraChooser 기억')
check('kt_perm_check', 'checkSelfPermission(Manifest.permission.CAMERA) != PackageManager.PERMISSION_GRANTED'
      in show_chooser, 'isCaptureEnabled 일 때 CAMERA 실행 중 권한 확인')
check('kt_perm_request', 'requestPermissions(arrayOf(Manifest.permission.CAMERA), REQ_CAMERA_PICK)'
      in show_chooser, '권한 요청 (REQ_CAMERA_PICK)')
check('kt_pending_set', 'pendingCameraChooser = true' in show_chooser, '권한 대기 표시')


def after_perm_check(text):
    i = text.index('checkSelfPermission(Manifest.permission.CAMERA)')
    return text[i:]


perm_branch = after_perm_check(show_chooser)
check('kt_no_finish_before_request', 'finishFileChooser' not in perm_branch,
      '권한 묻는 길에서 finishFileChooser(null) 을 부르지 않는다 (콜백 유지)')
check('kt_return_true_perm', re.search(r'return true', perm_branch) is not None,
      '권한을 묻는 동안 return true')
check('kt_no_camera_before_perm', perm_branch.index('requestPermissions') < perm_branch.index('return true'),
      '요청 → true 순서 (권한 없이 카메라를 열지 않는다)')
check('kt_capture_after_grant', 'if (granted)' in perm_cb and 'startCameraCapture()' in perm_cb,
      '권한 허용되면 그때 카메라를 연다')
check('kt_deny_finish', perm_cb.count('finishFileChooser(null)') >= 1, '거부되면 사진 선택을 마친다')
check('kt_deny_toast', 'Toast.makeText(this, "카메라 권한을 허용해야 사진을 찍을 수 있어요"' in perm_cb,
      '거부되면 안내')
check('kt_perm_branch', 'REQ_CAMERA_PICK -> {' in perm_cb, 'onRequestPermissionsResult 에 REQ_CAMERA_PICK 갈래')
check('kt_grant_guard', 'grantResults[0] == PackageManager.PERMISSION_GRANTED' in perm_cb, 'grantResults 확인')

check('kt_catch_all', 'catch (t: Throwable)' in cam_fun, 'startCameraCapture 는 Throwable 까지 잡는다')
check('kt_fallback_album', 'startPhotoPicker()' in cam_fun, '카메라 앱이 없으면 사진 선택기로')
catch_part = cam_fun[cam_fun.index('catch (t: Throwable)'):]
check('kt_true_on_fail', re.search(r'\n\s*true\b', catch_part) is not None
      and re.search(r'\n\s*false\s*$', catch_part.strip()) is None,
      '실패해도 true (WebView 콜백을 이미 받았다)')
check('kt_cache_dir', 'File(cacheDir, "cam")' in cam_fun, 'cache/cam 에 촬영 파일')
check('kt_fileprovider', 'FileProvider.getUriForFile(this, "$packageName.fileprovider"' in cam_fun, 'FileProvider 통로')
check('kt_capture_intent', 'Intent(MediaStore.ACTION_IMAGE_CAPTURE)' in cam_fun, 'ACTION_IMAGE_CAPTURE')
check('kt_grant_flags', 'FLAG_GRANT_WRITE_URI_PERMISSION' in cam_fun, '카메라 앱에 쓰기 권한')
check('kt_pending_reset', 'pendingCameraChooser = false' in cam_fun or 'pendingCameraChooser = false' in perm_cb,
      '권한 대기 표시는 한 번 쓰고 지운다')
check('kt_destroy_reset', 'pendingCameraChooser = false' in kt_fun('onDestroy'), '창이 닫히면 대기 표시 정리')

# ======================================================================
# ② 매니페스트 · file_paths.xml
# ======================================================================
check('mk_camera_perm', 'android.permission.CAMERA' in manifest, 'CAMERA 권한 선언')
check('mk_provider', 'androidx.core.content.FileProvider' in manifest and '${applicationId}.fileprovider' in manifest,
      'FileProvider 선언')
check('mk_query_capture', 'android.media.action.IMAGE_CAPTURE' in manifest, 'IMAGE_CAPTURE 패키지 가시성 쿼리')
check('mk_paths_file', bool(paths_xml), 'res/xml/file_paths.xml 있다')
check('mk_paths_cam', 'name="cam"' in paths_xml and 'path="cam/"' in paths_xml and '<cache-path' in paths_xml,
      '<cache-path name="cam" path="cam/" />')

# ======================================================================
# ③ 글씨 크기 — v142: 처음처럼 글자 수·폭으로 (JB136.bigFontPx · 최대 64px)
# ======================================================================
check('js_max_font', 'var BS_MAX_FONT = 64' in html, '최대 64px (v142: 140px 왕큰 글씨를 되돌림)')
check('js_min_font', 'BS_MIN_FONT = 20' in html, '최소 20px')
check('js_avail_w', 'var avail = bsText.clientWidth || window.innerWidth || 360;' in html, '폭은 글씨 자리')
check('js_avail_h', 'var availH = wrapH - srcH - 24;' in html,
      '높이 = #bigShowWrap 높이 − 원문 자리 − 여백 24px')
check('js_src_h', 'var srcH = (bsSrc ? bsSrc.offsetHeight : 0) || 0;' in html, '원문 자리 실측(offsetHeight)')
check('js_wrap_h', 'wrap.clientHeight' in html, '#bigShowWrap 의 실제 높이를 본다')
check('js_bigfontpx', "var size = JB136.bigFontPx(bsText.textContent || '', box.w);" in html,
      '처음처럼 글자 수·폭으로 크기를 고른다')
check('js_no_140_search', 'bsTextFits' not in html and 'while(hi - lo > 1){' not in html,
      '140px 부터 줄여 찾던 계산은 없다 (v142 정정)')
check('js_cap_clamp', 'if(size > BS_MAX_FONT) size = BS_MAX_FONT;' in html, '상한 재확인')
check('js_fit_kept', 'function fitBigShowFont(' in html, 'fitBigShowFont 그대로')
check('js_rot_fit', 'return fitBigShowFont();' in html, '회전·열 때 다시 계산')

# ======================================================================
# ④ 버튼 이름 = 📺 전체화면
# ======================================================================
check('mk_big_btn_label', '>📺 전체화면</button>' in html and 'id="bigShowBtn"' in html, '#bigShowBtn = 📺 전체화면')
check('mk_big_btn_line', re.search(r'<button id="bigShowBtn"[^>]*>📺 전체화면</button>', html) is not None,
      '버튼 줄 자체가 📺 전체화면')
check('mk_order_big_label', 'id="orderCardBigBtn">📺 전체화면</button>' in html, '주문표 큰 화면 버튼도 📺 전체화면')
check('js_pack_ko', "bigLabel:'📺 전체화면'" in html, '한국어 라벨')
labels = re.findall(r"bigLabel:'([^']*)'", html)
check('js_pack_all6', len(labels) == 6 and all(l.startswith('📺') for l in labels),
      '6개 언어 모두 📺 ( %s )' % ' · '.join(labels))
check('js_pack_no_old', "bigLabel:'🔍" not in html, '예전 🔍 라벨 없음')
check('js_pack_ko_word', '전체화면' in labels[0] and '크게' not in labels[0], '한국어는 전체화면')
check('js_big_btn_set', "b.textContent = txt('bigLabel');" in html, '언어 바꾸면 라벨도 바뀐다')
check('js_order_btn_set', "q('orderCardBigBtn').textContent = txt('bigLabel');" in html, '주문표 버튼도 같은 라벨')

# ======================================================================
# ⑤ 실제 계산 (quickjs)
# ======================================================================
check('calc_cap64', res['cap_under_64'] is True and res['cap_gt_40'] is True,
      '한 글자도 64px 를 넘지 않는다 (%s)' % res['cap1char'])
check('calc_cap_fits', res['cap_fits'] is True, '상자 안에 들어온다')
check('calc_short3', res['cap_short3'] > 40 and res['cap_short_under64'] is True,
      '짧은 문장도 64px 이하의 처음 크기 (%s)' % res['cap_short3'])
check('calc_short_fits', res['cap_short_fits'] is True, '상자 안에 들어온다')
check('calc_long_smaller', res['long_smaller'] is True, '긴 문장은 더 작게 (%s)' % res['long_font'])
check('calc_long_in_box', res['long_in_box'] is True, '긴 문장도 넘치지 않는다')
check('calc_long_min', res['long_not_tiny'] is True, '20px 아래로는 안 내려간다 (%s)' % res['long_font'])
check('calc_rot_size', res['rot_wrap_w'] == '600px' and res['rot_wrap_h'] == '360px',
      '90° 는 600×360 (%s × %s)' % (res['rot_wrap_w'], res['rot_wrap_h']))
check('calc_rot_font', res['rot_font'] > 0, '눕히면 글씨를 다시 계산 (%s)' % res['rot_font'])
check('calc_rot_in_box', res['rot_in_box'] is True, '눕힌 상자 안에 들어온다')
check('calc_rot_short', res['rot_short_cap'] <= 64 and res['rot_short_cap'] > 40,
      '눕혀도 짧은 말은 처음 크기 (%s)' % res['rot_short_cap'])
check('calc_src_shrinks', res['src_shrinks'] is True,
      '원문이 있어도 글씨가 커지지 않는다 (%s → %s)' % (res['src_font_nosrc'], res['src_font']))
check('calc_src_in_box', res['src_in_box'] is True, '원문이 있어도 넘치지 않는다')
check('calc_reopen', res['reopen_rot'] == '0' and res['reopen_font'] <= 64 and res['reopen_font'] > 40,
      '다시 열면 0° · 처음 크기 (%s)' % res['reopen_font'])

# ======================================================================
# ⑥ 버전 · 파일 동일 · 문법
# ======================================================================
check('ver_code', 'versionCode = 184' in gradle, 'versionCode 140')
check('ver_name', 'versionName = "1.8.4"' in gradle, 'versionName 1.4.3')
check('ver_code_not_old', 'versionCode = 139' not in gradle, '예전 139 아님')
check('ver_footer', 'June bee Version 1.8.4' in html, '하단 June bee Version 1.4.3')
check('ver_footer_old', 'June bee Version 1.3.9' not in html, '예전 1.3.9 표기 없음')

assets = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets', 'index.html')
if os.path.exists(assets):
    same = open(assets, 'rb').read() == open(path, 'rb').read()
    check('bytes_same', same, 'index.html = assets/index.html')
else:
    check('bytes_same', False, 'assets/index.html 없음')

blocks = re.findall(r'<script>(.*?)</script>', html, re.S)
ok_js = True
for b in blocks:
    try:
        esprima.parseScript(b)
    except Exception as e:                      # noqa: BLE001
        ok_js = False
        print('     esprima:', e)
check('esprima', ok_js, '스크립트 %d블록 문법 통과' % len(blocks))

print()
if fails:
    print('FAILED %d/%d — %s' % (len(fails), checks[0], ', '.join(fails)))
    sys.exit(1)
print('ALL PASS (%d checks)' % checks[0])
