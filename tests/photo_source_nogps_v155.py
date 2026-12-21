# -*- coding: utf-8 -*-
"""v155 검사 — 🖼️ 앨범에서 고른 사진은 '다시 선택하기' · 사진 설명에서 GPS(위치)를 빼서 1.2초 단축.

준 요청(2026-12-16)
  ① "앨범 선택한 사진인데 앨범에서는 다시 찍기가 아니고 다시 선택하기로 앨범으로 들어가야 할 것 같아."
     · 사진 전체화면(#photoFullModal)이 열릴 때 그 사진이 어디서 왔는지(photoSource) 기억한다
     · 카메라에서 왔으면 → 상단 왼쪽 `📷 다시 찍기` → #aiCamInput 다시 열기
     · 앨범에서 왔으면 → 상단 왼쪽 `🖼️ 다시 선택하기` → #aiAlbumInput 다시 열기
  ② "설명 마지막에 두산동 … 설명하는 건 GPS 기반 하는 거 같은데 느려지는 거면 이 기능도 빼자. 짧게 설명해 주는 걸로"
     · 사진(photo)·라이브(live) AI 설명은 위치 조회를 아예 하지 않는다 (0ms 대기 · aiPlaceWait 호출 없음)
     · 프롬프트에 현재 위치(place)를 넣지 않는다 — 사진·장면 자체만 2~3줄로 짧게
     · 지도 드로어·오늘 동선의 GPS 는 그대로 (여기서만 뺀다)

  python3 tests/photo_source_nogps_v155.py [index.html 경로]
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


PHOTO = block('/* ==== v152 photo fullscreen', '/* ==== /v152 photo fullscreen ==== */')
PF_MK = block('<div id="photoFullModal" hidden>', '<!-- ==== /v152 📷 사진 전체화면 ==== -->')
RET = func_src(html, 'photoFullRetake')
OPEN = func_src(html, 'photoFullOpen')
ATT = func_src(html, 'attachAiPhoto')
LIVE = func_src(html, 'liveFullExplain')
PROMPT = func_src(html, 'aiTravelPhotoPrompt')
ASK = func_src(html, 'askAi')

print('v155 검사 —', path)

# ======================================================================
# ① 사진이 온 곳을 기억한다 — 마크업 · 소스
# ======================================================================
print('\n[① 사진 출처 기억]')
check('mk_retake_default', 'id="photoFullRetakeBtn">📷 다시 찍기</button>' in PF_MK,
      '기본 글씨는 📷 다시 찍기 (카메라)')
check('src_var', re.search(r"var photoSource = '[^']*';", html) is not None, 'var photoSource')
check('src_label_fn', 'function photoFullSourceLabel()' in PHOTO, 'photoFullSourceLabel()')
check('src_label_album', "'🖼️ 다시 선택하기'" in PHOTO and "'📷 다시 찍기'" in PHOTO,
      '앨범 = 🖼️ 다시 선택하기 · 카메라 = 📷 다시 찍기')
check('src_open_sets_label', 'photoFullSourceLabel();' in OPEN, '전체화면을 열 때 글씨를 맞춘다')
check('src_cam_src', "attachAiPhoto(this.files[0], 'camera')" in html, '카메라로 고르면 source=camera')
check('src_album_src', "attachAiPhoto(this.files[0], 'album')" in html, '앨범에서 고르면 source=album')
check('src_attach_remembers', "if(src) photoSource = (src === 'album') ? 'album' : 'camera';" in ATT,
      'attachAiPhoto 가 출처를 기억한다')
check('src_retake_picks', "$(album ? 'aiAlbumInput' : 'aiCamInput')" in RET
      and "$(album ? 'aiCamInput' : 'aiAlbumInput')" in RET, '출처에 따라 카메라·앨범을 연다')
check('src_retake_label', "var album = (photoSource === 'album');" in RET, '앨범에서 온 사진인지 본다')

# ======================================================================
# ② GPS(위치) 없이 — 사진·라이브 설명
# ======================================================================
print('\n[② 위치 없이 바로]')
for fn, src in (('attachAiPhoto', ATT), ('liveFullExplain', LIVE)):
    check('src_nogps_' + fn, 'aiPlaceWait' not in src and 'aiEnsureLocation' not in src
          and 'aiPhotoPlace' not in src, '%s 는 위치를 찾지 않는다' % fn)
    check('src_noplace_' + fn, 'placeFrom' not in src and "place: " not in src,
          '%s 는 askAi 에 위치를 넘기지 않는다' % fn)
check('src_no_wait_const', 'AI_PLACE_GRACE_MS' not in ATT and 'AI_PLACE_GRACE_MS' not in LIVE,
      '1.2초 대기(AI_PLACE_GRACE_MS)도 없다')
check('src_prompt_no_location', 'Current location' not in PROMPT and 'placeFrom' not in PROMPT,
      '프롬프트에 현재 위치 줄이 없다')
check('src_prompt_sig', 'function aiTravelPhotoPrompt(kind, langName){' in html, '인자 = kind · langName')
check('src_prompt_short', 'in 2 to 3 short lines (at most 3 sentences)' in PROMPT, '핵심만 2~3줄')
check('src_ask_prompt_call', "prompt = aiTravelPhotoPrompt(o.kind || 'photo', aiLangName);" in ASK,
      'askAi 는 위치 없이 프롬프트를 만든다')
check('src_photo_ask', "askAi('', { photo: true, kind: 'photo' });" in ATT, '사진 = 위치 없이 바로 askAi')
check('src_live_ask', "askAi('', { photo: true, kind: 'live' });" in LIVE, '라이브 = 위치 없이 바로 askAi')
check('src_map_gps_kept', 'aiEnsureLocation()' in html, '지도·동선 쪽 위치 도구는 그대로 있다')

# ======================================================================
# ③ 실제 동작 — quickjs 로 블록을 그대로 돌린다
# ======================================================================
HARNESS = r'''
var __els = {}, __clicks = [], __toasts = [], __asks = [], __place = [];
function el(id){
  var e = { id:id, hidden:false, textContent:'', value:'', src:'false',
            classList:{ add:function(){}, remove:function(){}, contains:function(){ return false; } },
            setAttribute:function(){}, getAttribute:function(){ return ''; } };
  e.click = function(){ __clicks.push(id); };
  return e;
}
function $(id){ if(!__els[id]) __els[id] = el(id); return __els[id]; }
var document = { body: { classList: { add:function(){}, remove:function(){} } } };
var window = { jbAiClearPaint: function(){} };
var AI_PACKS = { ko:{ thinking:'🤖 AI가 생각하고 있어요…' }, en:{ thinking:'Thinking…' } };
var uiLang = 'ko';
function toast(m){ __toasts.push(String(m)); }
function aiRingShow(){} function aiRingDone(){} function aiRingHide(){}
function photoFullVisible(){ return false; }
function liveFullVisible(){ return false; }
function stopAiLive(){}
function speakText(){} function stopSpeak(){}
function captureAiLiveFrame(){ return true; }
function liveFullThinking(){}
var aiLiveStream = null, aiThumb = null, aiPhotoB64 = '';
var v136MenuPending = false, v152ReceiptPending = false;
function aiB64Of(u){ var s = String(u == null ? '' : u), i = s.indexOf(','); return i >= 0 ? s.slice(i + 1) : s; }
function aiPhotoResizeOpts(){ return {}; }
function resizePhoto(file, n, opts){ return { then: function(ok){ ok({ dataUrl:'data:image/jpeg;base64,AAAA' }); } }; }
/* 진짜 위치 함수가 불리면 여기에 잡힌다 — v155 는 한 번도 불러서는 안 된다 */
function aiPlaceWait(){ __place.push('aiPlaceWait'); }
function aiEnsureLocation(){ __place.push('aiEnsureLocation'); return { then:function(){ return this; }, catch:function(){} }; }
function aiPhotoPlace(){ __place.push('aiPhotoPlace'); return { then:function(){ return this; }, catch:function(){} }; }
function askAi(q, o){ __asks.push({ q:q, o:o || {} }); }
var r = {};
function t(k, v){ r[k] = v; }
'''

JS = '\n'.join([
    HARNESS,
    re.search(r"var photoSource = '[^']*';", html).group(0),
    re.search(r'var aiPhotoFileStored = null, aiPhotoMenuReady = false;', html).group(0),
    func_src(html, 'photoFullSourceLabel'),
    func_src(html, 'photoFullSetText'),
    func_src(html, 'photoFullOpen'),
    func_src(html, 'photoFullClose'),
    func_src(html, 'photoFullRetake'),
    func_src(html, 'attachAiPhoto'),
    func_src(html, 'liveFullExplain'),
    block('var AI_MAP_INSTRUCTION', "'If a map is not needed, do not add the line.';"),
    PROMPT,
    r'''
/* ---------- ③ 출처를 모르는 사진은 카메라 (기본) ---------- */
__clicks = [];
attachAiPhoto({ name:'x.jpg' });
t('unknown_label', $('photoFullRetakeBtn').textContent);
photoFullRetake();
t('unknown_clicked', __clicks.join(','));

/* ---------- ① 카메라로 찍은 사진 → 📷 다시 찍기 → 카메라 열기 ---------- */
__clicks = []; __asks = []; __place = [];
attachAiPhoto({ name:'cam.jpg' }, 'camera');
t('cam_label', $('photoFullRetakeBtn').textContent);
t('cam_ask_kind', __asks.length ? __asks[0].o.kind : '');
t('cam_ask_place', __asks.length ? ('place' in __asks[0].o) : true);
t('cam_ask_placefrom', __asks.length ? ('placeFrom' in __asks[0].o) : true);
t('cam_place_calls', __place.length);
photoFullRetake();
t('cam_clicked', __clicks.join(','));

/* ---------- ② 앨범에서 고른 사진 → 🖼️ 다시 선택하기 → 앨범 열기 ---------- */
__clicks = []; __asks = []; __place = [];
attachAiPhoto({ name:'album.jpg' }, 'album');
t('album_label', $('photoFullRetakeBtn').textContent);
t('album_ask_kind', __asks.length ? __asks[0].o.kind : '');
t('album_place_calls', __place.length);
photoFullRetake();
t('album_clicked', __clicks.join(','));

/* ---------- ④ 라이브 — 위치 없이 바로 ---------- */
__asks = []; __place = [];
liveFullExplain();
t('live_kind', __asks.length ? __asks[0].o.kind : '');
t('live_place', __asks.length ? ('place' in __asks[0].o) : true);
t('live_placefrom', __asks.length ? ('placeFrom' in __asks[0].o) : true);
t('live_place_calls', __place.length);

/* ---------- ⑤ 프롬프트 — 위치 없이 2~3줄 ---------- */
var pPhoto = aiTravelPhotoPrompt('photo', 'Korean');
var pLive = aiTravelPhotoPrompt('live', 'English');
t('prompt_location', pPhoto.indexOf('Current location') >= 0 || pLive.indexOf('Current location') >= 0);
t('prompt_short', pPhoto.indexOf('2 to 3 short lines') >= 0);
t('prompt_live', pLive.indexOf('Live camera view') >= 0);
t('prompt_map', pPhoto.indexOf('[MAP:') >= 0);

JSON.stringify(r);
''',
])

res = json.loads(quickjs.Context().eval(JS))

print('\n[③ 실제 동작]')
check('run_cam_label', res['cam_label'] == '📷 다시 찍기', '카메라 사진 = %s' % res['cam_label'])
check('run_cam_click', res['cam_clicked'] == 'aiCamInput', '누르면 카메라 (%s)' % res['cam_clicked'])
check('run_album_label', res['album_label'] == '🖼️ 다시 선택하기', '앨범 사진 = %s' % res['album_label'])
check('run_album_click', res['album_clicked'] == 'aiAlbumInput', '누르면 앨범 (%s)' % res['album_clicked'])
check('run_unknown_label', res['unknown_label'] == '📷 다시 찍기' and res['unknown_clicked'] == 'aiCamInput',
      '출처를 모르면 기본 = 카메라 (%s / %s)' % (res['unknown_label'], res['unknown_clicked']))
check('run_cam_ask', res['cam_ask_kind'] == 'photo' and res['cam_ask_place'] is False
      and res['cam_ask_placefrom'] is False, '사진 설명 요청에 place·placeFrom 이 없다')
check('run_album_ask', res['album_ask_kind'] == 'photo', '앨범 사진도 kind=photo')
check('run_live_ask', res['live_kind'] == 'live' and res['live_place'] is False
      and res['live_placefrom'] is False, '라이브 설명 요청에도 place 가 없다')
check('run_no_place_calls', res['cam_place_calls'] == 0 and res['album_place_calls'] == 0
      and res['live_place_calls'] == 0,
      '위치 조회를 한 번도 부르지 않는다 (0ms · 사진 %s · 라이브 %s)'
      % (res['cam_place_calls'] + res['album_place_calls'], res['live_place_calls']))
check('run_prompt_no_location', res['prompt_location'] is False, '프롬프트에 Current location 없음')
check('run_prompt_short', res['prompt_short'] is True and res['prompt_live'] is True, '2~3줄 · 라이브 문구')
check('run_prompt_map', res['prompt_map'] is True, '지도 한 줄은 남아 있다')

# ======================================================================
# ④ 버전 · 파일 · 문법
# ======================================================================
print('\n[④ 버전 · 문법]')
check('ver_code', 'versionCode = 184' in gradle, 'versionCode 155')
check('ver_name', 'versionName = "1.8.4"' in gradle, 'versionName 1.5.5')
check('ver_footer', 'June bee Version 1.8.4' in html, '하단 June bee Version 1.8.4')
check('ver_footer_old', 'June bee Version 1.5.4' not in html, '예전 1.5.4 표기 없음')
check('same_asset', os.path.exists(ASSETS) and open(ASSETS, 'rb').read() == open(path, 'rb').read(),
      'index.html == assets/index.html')

scripts = re.findall(r'<script(?:\s[^>]*)?>(.*?)</script>', html, re.S)
bad = 0
for b in scripts:
    try:
        esprima.parseScript(b)
    except Exception as e:                                  # noqa: BLE001
        bad += 1
        print('     esprima:', e)
check('esprima', bad == 0, '스크립트 %d블록 문법 통과' % len(scripts))

print()
if fails:
    print('실패 %d / %d — %s' % (len(fails), checks[0], ', '.join(fails)))
    sys.exit(1)
print('모두 통과 (%d개)' % checks[0])
