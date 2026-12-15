# -*- coding: utf-8 -*-
"""v123 검사 — 준 요청 4건 (2026-12-15)

  ① AI 도우미: 앨범(갤러리)에서 고른 사진 + 그 사진에 찍힌 EXIF GPS
     · 우선순위 ① 사진 EXIF 좌표 → ② 지금 내 위치(권한) → ③ 위치 없음
     · 앱은 네이티브 앨범 선택기(AndroidBridge.pickAlbum → 'album' 이벤트),
       웹은 <input type="file"> 로 고른 파일 바이트에서 EXIF 를 직접 읽는다
     · 프롬프트에 "이 사진은 위도 X, 경도 Y에서 찍혔다"를 넣는다
  ② 첫 AI 키 안내는 맨 처음 한 번 + 1주일에 한 번 (localStorage 'ai_onboard_shown_at')
     · 23시간·6일 경과 → 미표시 · 7일 넘음 → 표시 · 키가 있으면 항상 미표시
  ③ 상단 버튼 줄: 📥 는 '팩', 🗺️ 는 '지도' 글자를 같이 / 안쪽 여백 더 줄임
  ④ 자동모드 줄의 '⏹️ 정지' 버튼 제거 + 자동모드가 줄을 채우고 국기는 오른쪽 끝,
     번역 결과 패널의 정지 버튼은 읽기 바로 오른쪽으로 (가- · 가+ · 복사 · 읽기 · 정지 · 읽기속도)
  ⑤ 두 index.html 해시 동일

  python3 tests/album_v123.py [index.html 경로]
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


album_block = grab('v123 album-gps')
connect_block = grab('v119 ai-connect')

# ---------------------------------------------------------------- ① 앨범·GPS
ALBUM_HARNESS = r'''
/* ---------- 동기 Promise (테스트용: then 이 곧바로 실행된다) ---------- */
function MyPromise(exec){
  var state = 'pending', value, handlers = [], done = false;
  function flush(){
    while(state !== 'pending' && handlers.length){
      var h = handlers.shift();
      var cb = state === 'fulfilled' ? h.onF : h.onR;
      if(!cb){ (state === 'fulfilled' ? h.resolve : h.reject)(value); continue; }
      try{
        var r = cb(value);
        if(r && typeof r.then === 'function') r.then(h.resolve, h.reject);
        else h.resolve(r);
      }catch(e){ h.reject(e); }
    }
  }
  function settle(s, v){ if(done) return; done = true; state = s; value = v; flush(); }
  this.then = function(onF, onR){
    return new MyPromise(function(res, rej){ handlers.push({ onF:onF, onR:onR, resolve:res, reject:rej }); flush(); });
  };
  this.catch = function(onR){ return this.then(null, onR); };
  try{ exec(function(v){ settle('fulfilled', v); }, function(e){ settle('rejected', e); }); }
  catch(e){ settle('rejected', e); }
}
MyPromise.resolve = function(v){ return new MyPromise(function(res){ res(v); }); };
MyPromise.reject = function(e){ return new MyPromise(function(res, rej){ rej(e); }); };
var Promise = MyPromise;

/* ---------- 가짜 타이머 ---------- */
var timers = [];
function setTimeout(fn, ms){ var id = timers.length + 1; timers.push({ id:id, fn:fn, ms: ms === undefined ? 0 : ms }); return id; }
function clearTimeout(id){ for(var i = timers.length - 1; i >= 0; i--){ if(timers[i].id === id) timers.splice(i, 1); } }
function delays(){ var a = []; for(var i = 0; i < timers.length; i++) a.push(timers[i].ms); return a; }
function runTimers(){ var n = 0; while(timers.length && n < 20){ var j = timers.shift(); try{ j.fn(); }catch(e){} n++; } return n; }
function clearTimers(){ timers.length = 0; }

/* ---------- 가짜 화면·앱 ---------- */
function El(id){ this.id = id; this.hidden = true; this.src = ''; this.textContent = ''; }
function $(id){ return null; }
var window = {
  _l: {},
  addEventListener: function(ev, fn){ (this._l[ev] = this._l[ev] || []).push(fn); },
  removeEventListener: function(ev, fn){
    var l = this._l[ev] || [], i = l.indexOf(fn);
    if(i >= 0) l.splice(i, 1);
  },
  fire: function(ev, detail){
    var l = (this._l[ev] || []).slice();
    for(var i = 0; i < l.length; i++) l[i]({ detail: detail });
  },
  listeners: function(ev){ return (this._l[ev] || []).length; }
};
var AND = null;
var toasts = [];
function toast(m){ toasts.push(String(m)); }
var geoCalls = 0, geoName = '', geoResult = '';
function aiEnsureLocation(){
  geoCalls++;
  return Promise.resolve(geoResult);
}
var rcCalls = [], rcName = '';
function aiReverseGeocode(lat, lon, remember){
  rcCalls.push([lat, lon]);
  return Promise.resolve(rcName);
}
function stopAiLive(){}
var asked = [];
function askAi(q, o){ asked.push(o || {}); }
var aiPhotoB64 = '', aiThumb = null;

/* ---------- 자동모드 줄 정지 버튼(제거 확인) ---------- */
var speaking = true;
var stopBtn = null;
function paintStopBtns(){
  var a = { classList: { _s: {}, toggle: function(c, on){ if(on) this._s[c] = true; else delete this._s[c]; }, contains: function(c){ return !!this._s[c]; } } };
  stopBtn = a;
  return a;
}

var r = {};
function t(name, got){ r[name] = got; }
function resetAll(){
  geoCalls = 0; geoName = ''; geoResult = 'Daegu, Jung-gu';
  rcCalls = []; rcName = 'Daegu, Jung-gu';
  asked = []; toasts = []; timers.length = 0;
  AND = null; window._l = {};
}
'''

ALBUM_TESTS = r'''
/* ============ ① 사진에 찍힌 EXIF 좌표가 있으면 지금 위치는 묻지 않는다 ============ */
resetAll();
var a = null;
aiPlaceAtGps(35.8714, 129.0915).then(function(x){ a = x; });
t('a_place', a);
t('a_geo_calls', geoCalls);
t('a_rc', rcCalls.length ? rcCalls[0] : null);

/* ============ ② EXIF 가 없으면 지금 내 위치(권한) ============ */
resetAll();
var b = null;
aiPlaceAtGps(null, null).then(function(x){ b = x; });
t('b_place', b);
t('b_geo_calls', geoCalls);
t('b_rc_calls', rcCalls.length);

/* ============ ③ 둘 다 없으면 위치 없이 진행 (권한 거부·실패도 조용히) ============ */
resetAll();
geoResult = '';
var c = null;
aiPlaceAtGps(null, null).then(function(x){ c = x; });
t('c_place', c);
t('c_geo_calls', geoCalls);
t('c_toasts', toasts.length);

/* ============ ④ 좌표는 있는데 동네 이름을 못 찾으면 지금 위치로 내려간다 ============ */
resetAll();
rcName = '';
var d = null;
aiPlaceAtGps(35.8714, 129.0915).then(function(x){ d = x; });
t('d_place', d);
t('d_geo_calls', geoCalls);

/* ============ ⑤ 앱: 네이티브 앨범 선택기 — 'album' 이벤트로 사진 + GPS ============ */
resetAll();
AND = { pickAlbum: function(){ return true; } };
var p = null;
var pend = aiAlbumPickNative();
t('e_ready', aiNativeAlbumReady());
t('e_awaiting', p === null);
window.fire('android:album', { ok: true, dataUrl: 'data:image/jpeg;base64,QUJD', lat: 35.8714, lon: 129.0915 });
pend.then(function(x){ p = x; });
t('e_pick', p);
t('e_listeners_left', window.listeners('android:album'));
t('e_timers_left', timers.length);

/* ============ ⑥ 앨범을 고르지 않고 닫으면 조용히 ok=false (시간이 지나면) ============ */
resetAll();
AND = { pickAlbum: function(){ return true; } };
var f = null;
aiAlbumPickNative().then(function(x){ f = x; });
t('f_wait_ms', delays().join(','));
runTimers();
t('f_pick', f);

/* ============ ⑦ 앱에 다리가 없으면(웹) 네이티브 앨범은 쓰지 않는다 ============ */
resetAll();
t('g_ready_web', aiNativeAlbumReady());

/* ============ ⑧ 앨범 버튼 → EXIF 우선 → askAi(photo, placeFrom='exif', 좌표 포함) ============ */
resetAll();
AND = { pickAlbum: function(){
  window.fire('android:album', { ok: true, dataUrl: 'data:image/jpeg;base64,QUJD', lat: 35.8714, lon: 129.0915 });
  return true;
} };
aiAttachAlbumNative();
t('h_asked', asked.length);
t('h_photo', asked.length ? asked[0].photo : null);
t('h_kind', asked.length ? asked[0].kind : null);
t('h_place_from', asked.length ? asked[0].placeFrom : null);
t('h_lat', asked.length ? asked[0].placeLat : null);
t('h_lon', asked.length ? asked[0].placeLon : null);
t('h_b64', aiPhotoB64);

/* ============ ⑨ 사진이 안 왔으면 안내만 하고 AI 는 부르지 않는다 ============ */
resetAll();
AND = { pickAlbum: function(){ window.fire('android:album', { ok: false }); return true; } };
aiAttachAlbumNative();
t('i_asked', asked.length);
t('i_toast', toasts.length ? toasts[toasts.length - 1] : '');

/* ============ ⑩ 자동모드 줄 정지 버튼이 없어도 paintStopBtns 는 안전 ============ */
var threw = '';
try{ paintStopBtnsBody(); }catch(e){ threw = String(e); }
t('j_paint_threw', threw);

JSON.stringify(r);
'''

paint_stop = func_src(html, 'paintStopBtns')
prompt_fn = func_src(html, 'aiTravelPhotoPrompt')

ctx = quickjs.Context()
js = (ALBUM_HARNESS + '\n' + album_block + '\n'
      + 'var AI_MAP_INSTRUCTION = "";\n' + prompt_fn + '\n'
      + 'function paintStopBtnsBody(){ ' + paint_stop.strip()[len('function paintStopBtns()'):].strip() + ' }\n'
      + ALBUM_TESTS)
got_a = json.loads(ctx.eval(js))

# 프롬프트에 좌표 문장이 들어가는지 (함수 그대로 실행)
ctx2 = quickjs.Context()
prompt_out = json.loads(ctx2.eval(
    'var AI_MAP_INSTRUCTION = "";\n' + prompt_fn + '\n' +
    'JSON.stringify({'
    ' withc: aiTravelPhotoPrompt("photo", "Daegu, Jung-gu", "exif", "Korean", 35.8714, 129.0915),'
    ' noc: aiTravelPhotoPrompt("photo", "", "", "Korean", null, null) })'))

# ---------------------------------------------------------------- ② 온보딩 24시간
CONNECT_HARNESS = r'''
var __store = {};
var localStorage = {
  getItem: function(k){ return Object.prototype.hasOwnProperty.call(__store, k) ? __store[k] : null; },
  setItem: function(k, v){ __store[k] = String(v); },
  removeItem: function(k){ delete __store[k]; }
};
function seed(k, v){ __store[k] = String(v); }
function clearStore(){ for(var k in __store){ delete __store[k]; } }

var NOW = 1765790000000;                  /* 2026-12-15 근처 (테스트 시계) */
Date.now = function(){ return NOW; };
var HOUR = 3600 * 1000;

function El(id){ var self = this;
  this.id = id; this.hidden = false; this.textContent = ''; this.value = ''; this.title = ''; this.placeholder = '';
  this.style = {}; this._attrs = {}; this._ev = {};
  this.classList = { _s: {}, add: function(c){ self.classList._s[c] = true; }, remove: function(c){ delete self.classList._s[c]; },
    toggle: function(c, on){ if(on === undefined) on = !self.classList._s[c]; if(on) self.classList._s[c] = true; else delete self.classList._s[c]; return !!on; },
    contains: function(c){ return !!self.classList._s[c]; } };
}
El.prototype.addEventListener = function(ev, fn){ (this._ev[ev] = this._ev[ev] || []).push(fn); };
El.prototype.fire = function(ev, arg){ var l = this._ev[ev] || []; for(var i = 0; i < l.length; i++){ l[i](arg || { target: this }); } };
El.prototype.setAttribute = function(k, v){ this._attrs[k] = String(v); };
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

var timers = [];
function setTimeout(fn, ms){ var id = timers.length + 1; timers.push({ id:id, fn:fn, ms: ms === undefined ? 0 : ms }); return id; }
function clearTimeout(id){ for(var i = timers.length - 1; i >= 0; i--){ if(timers[i].id === id) timers.splice(i, 1); } }
function delays(){ var a = []; for(var i = 0; i < timers.length; i++) a.push(timers[i].ms); return a; }
function runTimers(){ var n = 0; while(timers.length && n < 20){ var j = timers.shift(); try{ j.fn(); }catch(e){} n++; } return n; }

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
var AND = null;
var AI_PROXY_URL = 'https://june-bee-ai.example.workers.dev';
function webMode(){ AND = null; }
function appMode(){ AND = { ok: true }; }

var r = {};
function t(name, got){ r[name] = got; }
'''

CONNECT_TESTS = r'''
/* ---------- 처음 실행: 키 없음 → 띄운다 ---------- */
webMode(); clearStore();
t('k_fresh', aiOnboardNeeded());
runTimers();
t('k_modal', $('aiConnectModal').hidden);
t('k_marked', localStorage.getItem('ai_onboard_shown_at') !== null);
t('k_right_after', aiOnboardNeeded());

/* ---------- 23시간 전에 보여 줬다 → 안 띄운다 / 7일이 지나면 띄운다 ---------- */
clearStore();
seed('ai_onboard_shown_at', NOW - 23 * HOUR);
t('k_23h', aiOnboardNeeded());
seed('ai_onboard_shown_at', NOW - 6 * 24 * HOUR);
t('k_6d', aiOnboardNeeded());
seed('ai_onboard_shown_at', NOW - 8 * 24 * HOUR);
t('k_8d', aiOnboardNeeded());
seed('ai_onboard_shown_at', NOW - 7 * 24 * HOUR + 1000);
t('k_just_under', aiOnboardNeeded());
seed('ai_onboard_shown_at', NOW - 7 * 24 * HOUR - 1000);
t('k_just_over', aiOnboardNeeded());

/* ---------- 키가 있으면 언제나 안 띄운다 ---------- */
clearStore();
seed('ai_onboard_shown_at', NOW - 40 * 24 * HOUR);
seed('gemini_key_v1', 'AIzaTESTKEY1234567890');
seed('ai_key_gemini', 'AIzaTESTKEY1234567890');
t('k_key', aiOnboardNeeded());
t('k_key_marked_old', localStorage.getItem('ai_onboard_shown_at'));

/* ---------- '나중에'를 눌러도 그 시각부터 7일 유예 ---------- */
clearStore(); timers.length = 0;
t('k_before_later', aiOnboardNeeded());
$('aiConnectLaterBtn').fire('click');
t('k_after_later', aiOnboardNeeded());
NOW = NOW + 6 * 24 * HOUR;
t('k_after_23h', aiOnboardNeeded());
NOW = NOW + 2 * 24 * HOUR;
t('k_after_25h', aiOnboardNeeded());

JSON.stringify(r);
'''

ctx3 = quickjs.Context()
got_b = json.loads(ctx3.eval(CONNECT_HARNESS + '\n' + connect_block + '\n' + CONNECT_TESTS))

# ---------------------------------------------------------------- 검사
fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-24s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-24s %s' % (name, detail))


print('album v123 검사 —', path)

# ① EXIF 우선순위
a_place = got_a.get('a_place') or {}
check('exif_used', a_place.get('from') == 'exif' and a_place.get('name') == 'Daegu, Jung-gu',
      'EXIF 좌표 → %r' % (a_place,))
check('exif_no_geo', got_a.get('a_geo_calls') == 0, 'EXIF 가 있으면 현재 위치를 묻지 않는다 (%s회)' % got_a.get('a_geo_calls'))
check('exif_coords_sent', got_a.get('a_rc') == [35.8714, 129.0915], '역지오코딩에 EXIF 좌표 %r' % (got_a.get('a_rc'),))

b_place = got_a.get('b_place') or {}
check('nogeo_geo_used', b_place.get('from') == 'geo' and got_a.get('b_geo_calls') == 1,
      'EXIF 없음 → 현재 위치 %r' % (b_place,))
check('nogeo_no_rc', got_a.get('b_rc_calls') == 0, '역지오코딩은 부르지 않는다')

c_place = got_a.get('c_place') or {}
check('none_blank', c_place.get('from') == '' and c_place.get('name') == '',
      '둘 다 없으면 위치 없이 진행 %r' % (c_place,))
check('none_quiet', got_a.get('c_geo_calls') == 1 and got_a.get('c_toasts') == 0, '권한 거부는 조용히')

d_place = got_a.get('d_place') or {}
check('exif_fallback_geo', d_place.get('from') == 'geo' and got_a.get('d_geo_calls') == 1,
      '좌표는 있고 이름을 못 찾으면 현재 위치로 %r' % (d_place,))

# ⑤⑥⑦ 네이티브 앨범
e = got_a.get('e_pick') or {}
check('native_ready', got_a.get('e_ready') is True, '앱: pickAlbum 다리 있음')
check('native_waits', got_a.get('e_awaiting') is True, '이벤트를 기다린다')
check('native_pick', e.get('ok') is True and e.get('dataUrl', '').startswith('data:image/jpeg;base64,')
      and e.get('lat') == 35.8714 and e.get('lon') == 129.0915, '%r' % (e,))
check('native_listener_off', got_a.get('e_listeners_left') == 0, '이벤트 리스너 정리')
check('native_timer_off', got_a.get('e_timers_left') == 0, '대기 타이머 정리')
check('native_wait_ms', '180000' in (got_a.get('f_wait_ms') or ''), '대기 %r (3분)' % got_a.get('f_wait_ms'))
check('native_cancel', (got_a.get('f_pick') or {}).get('ok') is False, '그냥 닫으면 ok=false')

check('web_no_native', got_a.get('g_ready_web') is False, '웹에는 네이티브 앨범이 없다')

# ⑧⑨ 앨범 → askAi
check('album_asks', got_a.get('h_asked') == 1, 'askAi %s회' % got_a.get('h_asked'))
check('album_photo', got_a.get('h_photo') is True and got_a.get('h_kind') == 'photo', '사진 모드로 묻는다')
check('album_exif_place', got_a.get('h_place_from') == 'exif', 'placeFrom=%r' % got_a.get('h_place_from'))
check('album_coords', got_a.get('h_lat') == 35.8714 and got_a.get('h_lon') == 129.0915,
      '위도 %r · 경도 %r' % (got_a.get('h_lat'), got_a.get('h_lon')))
check('album_b64', got_a.get('h_b64') == 'QUJD', '이미지 본문 %r' % got_a.get('h_b64'))
check('album_cancel_quiet', got_a.get('i_asked') == 0 and '못 가져왔' in (got_a.get('i_toast') or ''),
      '사진이 없으면 안내만 %r' % got_a.get('i_toast'))

# ⑩ 정지 버튼
check('paint_no_dialogstop', got_a.get('j_paint_threw') == '', 'dialogStopBtn 이 없어도 안전 (%r)' % got_a.get('j_paint_threw'))

# 프롬프트 좌표 문장
wc = prompt_out.get('withc') or ''
nc = prompt_out.get('noc') or ''
check('prompt_lat_lon', 'latitude 35.87140' in wc and 'longitude 129.09150' in wc,
      '프롬프트에 "위도·경도" 문장')
check('prompt_no_coords', 'latitude' not in nc, '좌표가 없으면 넣지 않는다')

# ② 온보딩 24시간
check('on_fresh', got_b.get('k_fresh') is True, '처음엔 띄운다')
check('on_modal', got_b.get('k_modal') is False, '1.5초 뒤 안내가 열린다')
check('on_marked', got_b.get('k_marked') is True, "'ai_onboard_shown_at' 를 적어 둔다")
check('on_right_after', got_b.get('k_right_after') is False, '띄운 직후엔 다시 안 띄운다')
check('on_23h', got_b.get('k_23h') is False, '23시간 경과 → 미표시')
check('on_6d', got_b.get('k_6d') is False, '6일 경과 → 아직 미표시')
check('on_8d', got_b.get('k_8d') is True, '8일 경과 → 표시')
check('on_just_under', got_b.get('k_just_under') is False, '7일 1초 전 → 미표시')
check('on_just_over', got_b.get('k_just_over') is True, '7일 1초 뒤 → 표시')
check('on_key_hidden', got_b.get('k_key') is False, '키가 있으면 40일 지나도 미표시')
check('on_later_grace', got_b.get('k_after_later') is False, "'나중에' 뒤 7일 유예")
check('on_later_6d', got_b.get('k_after_23h') is False, '6일 뒤에도 미표시')
check('on_later_8d', got_b.get('k_after_25h') is True, '8일 뒤 다시 표시')

# ③ 상단 라벨·여백
check('src_pack_label', "'📥 ' + (word || '오프라인팩')" in html, "v124: 오프라인팩은 '📥 오프라인팩'")
check('src_map_label', "uiT('map') || '🗺️ 지도'" in html, "지도는 '🗺️ 지도'")
gap = re.search(r'\.topacts\{([^}]*)\}', html).group(1)
check('css_gap_tight', (lambda g: g is not None and 2 <= float(g.group(1)) <= 4)(re.search(r'gap:\s*([0-9.]+)px', gap)),
      'gap %s (v125: 2px)' % re.search(r'gap:\s*([0-9.]+)px', gap).group(1))
btn_rule = re.search(r'\.mapbtn,\.probtn\{([^}]*)\}', html).group(1)
pad_btn = re.search(r'padding:\s*0\s+([0-9.]+)px', btn_rule)
check('css_btn_pad', pad_btn is not None and 3 <= float(pad_btn.group(1)) <= 6,
      '버튼 좌우 패딩 %s (v125: 3px)' % (pad_btn.group(1) if pad_btn else '?'))
chip_rule = re.search(r'#aiCleanChip\{([^}]*)\}', html).group(1)
pad_chip = re.search(r'padding:\s*0\s+([0-9.]+)px', chip_rule)
check('css_chip_pad', pad_chip is not None and 3 <= float(pad_chip.group(1)) <= 6,
      'AI 칩 좌우 패딩 %s (v125: 3px)' % (pad_chip.group(1) if pad_chip else '?'))

# ④ 자동모드 줄 정지 버튼 제거 / 결과 패널 정지 버튼은 읽기 바로 오른쪽
dlgrow = re.search(r'<div class="dlgrow">(.*?)</div>', html, re.S).group(1)
check('row_no_stop', '정지' not in dlgrow and 'dialogStopBtn' not in dlgrow, '자동모드 줄에 정지 버튼 없음')
check('row_keeps_toggle', 'id="dialogBtn"' in dlgrow and 'id="dialogSwitch"' in dlgrow, '상태·국기만 남김')
dlg_rule = re.search(r'\.dlg\{([^}]*)\}', html).group(1)
check('row_dlg_fills', 'flex:1 1 auto' in dlg_rule, '자동모드가 남은 폭을 채운다')
sw_rule = re.search(r'\.dlgswitch\{([^}]*)\}', html).group(1)
check('row_switch_right', 'flex:0 0 54px' in sw_rule and 'margin-left:auto' in sw_rule, '국기·카메라는 오른쪽 끝')
check('panel_stop_kept', 'id="stopSpeakBtn"' in html and '⏹️ 정지' in html, '번역 결과 패널 정지 버튼 유지')
acts = re.search(r'<div class="acts">(.*?)</div>', html, re.S).group(1)
order = re.findall(r'id="(fontDown|fontUp|copyBtn|speakBtn|stopSpeakBtn|rateSel)"', acts)
check('panel_order', order == ['fontDown', 'fontUp', 'copyBtn', 'speakBtn', 'stopSpeakBtn', 'rateSel'],
      '순서 %r' % (order,))
check('panel_stop_next_to_speak', order.index('stopSpeakBtn') == order.index('speakBtn') + 1,
      '정지가 읽기 바로 오른쪽')
check('panel_no_ttsgroup', 'ttsgroup' not in html, '읽기·읽기속도 묶음 없앰')
check('no_dlgstop_js', 'dialogStopBtn' not in html, 'JS·CSS 에 흔적 없음')
check('no_dlgstop_css', '.dlgstop' not in html, '.dlgstop 규칙 제거')

# ⑤ 두 index.html
root_html = open(DEFAULT, 'rb').read()
asset = os.path.join(ROOT, 'android/app/src/main/assets/index.html')
asset_html = open(asset, 'rb').read()
h1 = hashlib.sha256(root_html).hexdigest()
h2 = hashlib.sha256(asset_html).hexdigest()
check('src_same_asset', h1 == h2 and len(root_html) == len(asset_html), '%s / %s' % (h1[:16], h2[:16]))
print('  index.html sha256 =', h1, '(%d bytes)' % len(root_html))

# 앱 쪽(코틀린) 브리지
kt = open(os.path.join(ROOT, 'android/app/src/main/java/com/junseongwon/translatorvoice/MainActivity.kt'),
          encoding='utf-8').read()
check('kt_pick_album', '@JavascriptInterface' in kt.split('fun pickAlbum()')[0][-120:]
      and 'fun pickAlbum(): Boolean' in kt, 'JsBridge.pickAlbum')
check('kt_req_album', 'REQ_ALBUM = 3003' in kt, '결과 코드 REQ_ALBUM')
check('kt_pick_flow', 'Intent.ACTION_PICK' in kt and 'Intent.ACTION_OPEN_DOCUMENT' in kt, 'ACTION_PICK → OPEN_DOCUMENT')
check('kt_exif', 'import android.media.ExifInterface' in kt and 'ExifInterface(ins)' in kt, 'ExifInterface 로 GPS')
check('kt_mediastore', 'MediaStore.Images.Media.LATITUDE' in kt, 'MediaStore 위치도 확인')
check('kt_emit_album', '"album", "ok" to true' in kt and '"dataUrl" to dataUrl' in kt
      and '"lat" to gps.first' in kt and '"lon" to gps.second' in kt, "'album' 이벤트 {ok, dataUrl, lat, lon}")
check('kt_dms', 'fun dmsToDegrees' in kt, '도·분·초 → 소수')
check('kt_dataurl', '"data:image/jpeg;base64,"' in kt, 'JPEG data URL')

check('src_bridge_pick', 'Native.pickAlbum' in html, 'JS 다리에 pickAlbum')
check('src_album_event', "'android:album'" in album_block, "'android:album' 이벤트를 받는다")
check('src_album_btn_native', "if(aiNativeAlbumReady()){ aiAttachAlbumNative(); return; }" in html,
      '앨범 버튼이 앱에선 네이티브로')

gradle = open(os.path.join(ROOT, 'android/app/build.gradle.kts'), encoding='utf-8').read()
check('src_ver_code', 'versionCode = 125' in gradle, 'v125 (versionCode 125)')
check('src_ver_name', 'versionName = "1.2.5"' in gradle, 'versionName 1.2.5')

print()
if fails:
    print('실패 %d / %d' % (len(fails), checks[0]), fails)
    sys.exit(1)
print('모두 통과 (%d개)' % checks[0])
