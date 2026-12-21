# -*- coding: utf-8 -*-
"""v200 검사 — 📱 Android 12+ 온디바이스 SpeechRecognizer 우선 모드 (삼성 '띠리띡'·음량 바 도전)

준 제보(2026-12-18): 삼성에서 구글 인식기를 쓰면 수동·자동모드에 OS 음량이 내려갔다 올라오고 '띠리띡' 이 난다.
  → Android 12(API 31)+ 에서 SpeechRecognizer.createOnDeviceSpeechRecognizer(this) 로 먼저 듣는다.
    온디바이스 인식기가 그 언어를 지원하지 않거나 첫 시도에서 실패하면 표준(구글) 인식기로 자동 전환.
  → v199 의 Whisper 직접 마이크 토글은 그대로 두되 기본값만 꺼짐으로 되돌린다 (키도 whisper_first_v200 로 새로).

  ① KEY_WHISPER_FIRST = "whisper_first_v200" 기본 false · 토글 동작은 그대로
  ② KEY_ON_DEVICE_SR = "on_device_sr_v200" 기본 true · JsBridge.setOnDeviceSpeech / isOnDeviceSpeech
  ③ createRecognizer — API 31+ 가드 · isOnDeviceRecognitionAvailable · createOnDeviceSpeechRecognizer
     · 생성 실패 시 createSpeechRecognizer 폴백
  ④ listenWithRecognizer — useOnDevice · 온디바이스일 때 EXTRA_PREFER_OFFLINE 안 붙임 · 인식기 교체
     · onError 에서 ERROR_LANGUAGE_NOT_SUPPORTED / ERROR_LANGUAGE_UNAVAILABLE / ERROR_RECOGNIZER_BUSY /
       ERROR_CLIENT 첫 실패 → 같은 세션·같은 언어는 표준 인식기로 자동 전환
  ⑤ index.html — ⚙️ 온디바이스 토글 · 다리 · 7개 국어 · quickjs 런타임
  ⑥ v197·v198·v199 기능 유지 · 버전 200 / 2.0.0 · v200 공지 7개 국어 · assets 동일 · esprima

  python3 tests/v200_on_device_recognizer.py [index.html 경로]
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
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets', 'index.html')
GRADLE = os.path.join(ROOT, 'android', 'app', 'build.gradle.kts')
GRADLE_TXT = open(GRADLE, encoding='utf-8').read() if os.path.exists(GRADLE) else ''
JAVA = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon',
                    'translatorvoice')
KT = os.path.join(JAVA, 'MainActivity.kt')
KT_TXT = open(KT, encoding='utf-8').read() if os.path.exists(KT) else ''

fails = []
checks = [0]
LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-58s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-58s %s' % (name, detail))


def _brace_src(src, needle):
    """{ ... } 덩이를 꺼낸다 — 문자열·주석·정규식(/.../) 안의 괄호는 세지 않는다."""
    i = src.find(needle)
    if i < 0:
        return ''
    j = src.find('{', i)
    if j < 0:
        return ''
    depth, k, in_str = 0, j, None
    in_re = False
    in_line = False
    in_block = False
    regex_prev = set('(=,:;[!&|?{};+*%<>~^')
    while k < len(src):
        c = src[k]
        n = src[k + 1] if k + 1 < len(src) else ''
        if in_line:
            if c == '\n':
                in_line = False
            k += 1
            continue
        if in_block:
            if c == '*' and n == '/':
                in_block = False
                k += 2
                continue
            k += 1
            continue
        if in_re:
            if c == '\\':
                k += 2
                continue
            if c == '[':
                k += 1
                while k < len(src) and src[k] != ']':
                    if src[k] == '\\':
                        k += 1
                    k += 1
                k += 1
                continue
            if c == '/':
                in_re = False
                k += 1
                continue
            k += 1
            continue
        if in_str:
            if c == '\\':
                k += 2
                continue
            if c == in_str:
                in_str = None
            k += 1
            continue
        if c == '/' and n == '/':
            in_line = True
            k += 2
            continue
        if c == '/' and n == '*':
            in_block = True
            k += 2
            continue
        if c == '/':
            p = k - 1
            while p >= 0 and src[p] in ' \t\r\n':
                p -= 1
            if p < i or src[p] in regex_prev:
                in_re = True
                k += 1
                continue
        if c in '\'"`':
            in_str = c
        elif c == '{':
            depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0:
                return src[i:k + 1]
        k += 1
    return ''


def func_src(src, name):
    return _brace_src(src, 'function ' + name + '(')


def fun_src(src, name):
    return _brace_src(src, 'fun ' + name + '(')


def dict_entry(src, key):
    m = re.search(r'\b' + re.escape(key) + r':\{([^\n]*)', src)
    return m.group(1) if m else ''


print('v200 검사 —', path)

# ======================================================================
# ① whisperFirst 기본값 false (키 v200) · 토글 그대로
# ======================================================================
print('\n[① whisperFirst — 기본값 꺼짐 · 저장 키 whisper_first_v200 · 토글 유지]')
check('kt: KEY_WHISPER_FIRST = "whisper_first_v200"',
      'const val KEY_WHISPER_FIRST = "whisper_first_v200"' in KT_TXT)
check('kt: v199 키(whisper_first_v199)를 새 키로 쓰지 않는다',
      'const val KEY_WHISPER_FIRST = "whisper_first_v199"' not in KT_TXT)
WF = fun_src(KT_TXT, 'whisperFirstOn')
check('kt: whisperFirstOn — getBoolean(KEY_WHISPER_FIRST, false)', 'aiPrefs.getBoolean(KEY_WHISPER_FIRST, false)' in WF)
check('kt: whisperFirstOn — 읽기 실패해도 false',
      re.search(r'private fun whisperFirstOn\(\): Boolean = try \{.*?\} catch \(e: Exception\) \{\s*false\s*\}',
                KT_TXT, re.S) is not None)
check('kt: JsBridge.setWhisperFirst 토글 유지',
      re.search(r'@JavascriptInterface\s*\n\s*fun setWhisperFirst\(on: Boolean\): Boolean', KT_TXT) is not None)
check('kt: JsBridge.isWhisperFirst 유지',
      re.search(r'@JavascriptInterface\s*\n\s*fun isWhisperFirst\(\): Boolean', KT_TXT) is not None)
SLN = fun_src(KT_TXT, 'startListenNow')
check('kt: startListenNow — whisperFirstOn() 분기 유지 (토글 켜면 Whisper 먼저)',
      'if (whisperFirstOn())' in SLN
      and SLN.find('startWhisper(gen, langTag)') > 0
      and SLN.find('startWhisper(gen, langTag)') < SLN.find('listenWithRecognizer(gen, langTag', SLN.find('if (whisperFirstOn())')))
check('js: v199 Whisper 설정 토글 유지', 'id="whisperFirstBtn"' in html and 'v199WhisperToggle' in html)

# ======================================================================
# ② 온디바이스 설정 · JsBridge
# ======================================================================
print('\n[② KEY_ON_DEVICE_SR · JsBridge.setOnDeviceSpeech / isOnDeviceSpeech]')
check('kt: KEY_ON_DEVICE_SR = "on_device_sr_v200"',
      'const val KEY_ON_DEVICE_SR = "on_device_sr_v200"' in KT_TXT)
ODS = fun_src(KT_TXT, 'onDeviceSpeechOn')
check('kt: onDeviceSpeechOn — 기본값 true (getBoolean(KEY_ON_DEVICE_SR, true))',
      'aiPrefs.getBoolean(KEY_ON_DEVICE_SR, true)' in ODS)
check('kt: onDeviceSpeechOn — 읽기 실패해도 true',
      re.search(r'private fun onDeviceSpeechOn\(\): Boolean = try \{.*?\} catch \(e: Exception\) \{\s*true\s*\}',
                KT_TXT, re.S) is not None)
check('kt: JsBridge.setOnDeviceSpeech(on: Boolean): Boolean — @JavascriptInterface',
      re.search(r'@JavascriptInterface\s*\n\s*fun setOnDeviceSpeech\(on: Boolean\): Boolean', KT_TXT) is not None)
check('kt: JsBridge.isOnDeviceSpeech(): Boolean — @JavascriptInterface',
      re.search(r'@JavascriptInterface\s*\n\s*fun isOnDeviceSpeech\(\): Boolean = onDeviceSpeechOn\(\)', KT_TXT) is not None)
SET = fun_src(KT_TXT, 'setOnDeviceSpeech')
check('kt: setOnDeviceSpeech — putBoolean(KEY_ON_DEVICE_SR, on)', 'putBoolean(KEY_ON_DEVICE_SR, on)' in SET)
check('kt: setOnDeviceSpeech — aiPrefs 에 저장하고 on 반환', 'aiPrefs' in SET and 'on' in SET)

# ======================================================================
# ③ createRecognizer — API 31+ · isOnDeviceRecognitionAvailable · createOnDeviceSpeechRecognizer
# ======================================================================
print('\n[③ createRecognizer — API 31+ 가드 · 온디바이스 생성 · 표준 인식기 폴백]')
CAN = fun_src(KT_TXT, 'canUseOnDeviceRecognizer')
check('kt: canUseOnDeviceRecognizer 있음', CAN != '')
check('kt: API 31+ 가드 (Build.VERSION.SDK_INT < Build.VERSION_CODES.S → false)',
      'if (Build.VERSION.SDK_INT < Build.VERSION_CODES.S) return false' in CAN)
check('kt: onDeviceSpeechOn() 꺼짐이면 false', 'if (!onDeviceSpeechOn()) return false' in CAN)
check('kt: 이 세션에서 실패한 언어는 false', 'onDeviceSrFailedLangs.contains(langTag)' in CAN)
check('kt: SpeechRecognizer.isOnDeviceRecognitionAvailable(this) 사용',
      'SpeechRecognizer.isOnDeviceRecognitionAvailable(this)' in CAN)
CR = fun_src(KT_TXT, 'createRecognizer')
check('kt: createRecognizer 가 canUseOnDeviceRecognizer(langTag) 확인', 'canUseOnDeviceRecognizer(langTag)' in CR)
check('kt: SpeechRecognizer.createOnDeviceSpeechRecognizer(this) 호출',
      'SpeechRecognizer.createOnDeviceSpeechRecognizer(this)' in CR)
check('kt: 온디바이스 생성 실패 시 표준 SpeechRecognizer.createSpeechRecognizer(this) 로 폴백',
      'SpeechRecognizer.createSpeechRecognizer(this)' in CR
      and CR.find('createOnDeviceSpeechRecognizer(this)') < CR.find('createSpeechRecognizer(this)'))
check('kt: recognizerOnDevice 플래그 — 온디바이스 true · 표준 false',
      CR.count('recognizerOnDevice = true') == 1 and CR.count('recognizerOnDevice = false') == 1)
check('kt: 생성 실패한 언어를 onDeviceSrFailedLangs 에 넣는다',
      'onDeviceSrFailedLangs.add(langTag)' in CR)
check('kt: startNewRecognizer 가 langTag 를 createRecognizer 에 넘긴다',
      'createRecognizer(langTag)' in fun_src(KT_TXT, 'startNewRecognizer'))
check('kt: recognizerOnDevice / onDeviceSrFailedLangs 필드 있음',
      'private var recognizerOnDevice = false' in KT_TXT
      and 'private val onDeviceSrFailedLangs = mutableSetOf<String>()' in KT_TXT)

# ======================================================================
# ④ listenWithRecognizer · onError 자동 폴백
# ======================================================================
print('\n[④ listenWithRecognizer · onError 자동 폴백]')
LWR = fun_src(KT_TXT, 'listenWithRecognizer')
check('kt: useOnDevice = canUseOnDeviceRecognizer(tag)',
      'val useOnDevice = canUseOnDeviceRecognizer(tag)' in LWR)
check('kt: internet 없을 때도 온디바이스면 EXTRA_PREFER_OFFLINE 을 붙이지 않는다',
      'if (!isNetworkAvailable() && !useOnDevice)' in LWR)
check('kt: 인식기 종류가 바뀌면(recognizerOnDevice != useOnDevice) 버리고 새로 만든다',
      'recognizerOnDevice != useOnDevice' in LWR
      and LWR.find('recognizerOnDevice != useOnDevice') < LWR.find('startNewRecognizer(gen, intent, tag)'))
check('kt: startNewRecognizer 호출 모두 3인자(gen, intent, tag)',
      LWR.count('startNewRecognizer(gen, intent, tag)') == 2
      and 'startNewRecognizer(gen, intent)' not in LWR)
FB = fun_src(KT_TXT, 'isOnDeviceFallbackError')
check('kt: isOnDeviceFallbackError 있음', FB != '')
for code in ['ERROR_LANGUAGE_NOT_SUPPORTED', 'ERROR_LANGUAGE_UNAVAILABLE',
             'ERROR_RECOGNIZER_BUSY', 'ERROR_CLIENT']:
    check('kt: 폴백 오류 %s 포함' % code, ('SpeechRecognizer.' + code) in FB)
LST = _brace_src(KT_TXT, 'private fun listenerFor(gen: Int)')
check('kt: onError — 온디바이스 실패를 표준 인식기로 자동 전환하는 블록',
      'recognizerOnDevice && isOnDeviceFallbackError(error)' in LST
      and 'onDeviceSrFailedLangs.add(srLangTag)' in LST
      and 'listenWithRecognizer(g, srLangTag, cont, interim)' in LST)
check('kt: onError 폴백은 destroyRecognizer 뒤 세대를 올려 다시 건다',
      'destroyRecognizer()' in LST and 'srGeneration++' in LST)
check('kt: destroyRecognizer 가 recognizerOnDevice = false 로 되돌린다',
      'recognizerOnDevice = false' in fun_src(KT_TXT, 'destroyRecognizer'))

# ======================================================================
# ⑤ index.html — ⚙️ 온디바이스 토글 · 다리 · 7개 국어
# ======================================================================
print('\n[⑤ index.html — ⚙️ 설정 토글 · AndroidBridge 배선 · 7개 국어]')
check('js: 설정 창(#setModal) 안에 📱 기기 내 음성인식 우선 줄',
      'id="onDeviceSrBtn"' in html
      and html.find('id="setModal"') < html.find('id="onDeviceSrBtn"') < html.find('id="setCloseBtn"'))
check('js: 설명 줄(#onDeviceSrDesc) 있음', 'id="onDeviceSrDesc"' in html)
check('js: Native.setOnDeviceSpeech · Native.isOnDeviceSpeech 다리',
      'Native.setOnDeviceSpeech = function(on)' in html
      and 'Native.isOnDeviceSpeech = function()' in html)
check('js: 다리가 B.setOnDeviceSpeech · B.isOnDeviceSpeech 를 부른다',
      'B.setOnDeviceSpeech ? !!B.setOnDeviceSpeech(!!on)' in html
      and 'B.isOnDeviceSpeech && B.isOnDeviceSpeech()' in html)
TOG = func_src(html, 'v200OnDeviceToggle')
check('js: 토글 — AndroidNative.setOnDeviceSpeech 로 켜고 끈다', 'setOnDeviceSpeech(want)' in TOG)
check('js: 토글 — 앱이 값을 못 받으면 켜짐으로 속이지 않는다', 'var now = ret ? want : v200OnDeviceOn();' in TOG)
PAINT = func_src(html, 'v200OnDevicePaint')
check('js: 칠하기 — isOnDeviceSpeech 값을 읽어 켜짐/꺼짐 글자·class',
      'v200OnDeviceOn()' in PAINT and "v171T('v200OnDeviceOn'" in PAINT
      and "v171T('v200OnDeviceOff'" in PAINT and 'classList' in PAINT)
check('js: 칠하기 — 웹(브리지 없음)이면 줄을 숨긴다', 'b.hidden = !avail' in PAINT)
WIRE = _brace_src(html, '(function v200OnDeviceWire()')
check('js: 배선 — onDeviceSrBtn 클릭 → v200OnDeviceToggle()',
      "v171El('onDeviceSrBtn')" in WIRE and 'v200OnDeviceToggle()' in WIRE)
check('js: 배선 — ⚙️ 를 열 때마다 앱의 지금 값으로 다시 칠한다',
      "v171El('setBtn')" in WIRE and 'v200OnDevicePaint()' in WIRE)
check('js: 화면 언어를 바꾸면 다시 칠한다 (v160ApplyExtraUi)',
      'window.v200OnDevicePaint()' in func_src(html, 'v160ApplyExtraUi')
      and 'window.v200OnDevicePaint = v200OnDevicePaint;' in WIRE)
for key in ['v200OnDeviceOn', 'v200OnDeviceOff', 'v200OnDeviceDesc', 'v200OnDeviceOnToast',
            'v200OnDeviceOffToast', 'v200OnDeviceWebOnly']:
    entry = dict_entry(html, key)
    check('js: %s 7개 국어' % key,
          all((ln + ':') in entry for ln in LANGS) and entry.count(":'") >= 7,
          '%d개' % entry.count(":'"))

# ======================================================================
# ⑥ 런타임 — 온디바이스 토글 (quickjs)
# ======================================================================
print('\n[⑥ 런타임 — 온디바이스 토글 켜기/끄기 · 웹(브리지 없음) · 옛 앱]')
try:
    ctx = quickjs.Context()
    res = json.loads(ctx.eval(r"""
var window = {};
function mkEl(id){
  return { id:id, hidden:false, textContent:'',
           classList:{ _s:{}, add:function(c){ this._s[c]=1; }, remove:function(c){ delete this._s[c]; },
                       contains:function(c){ return !!this._s[c]; } },
           addEventListener:function(){}, setAttribute:function(){}, title:'' };
}
var __els = { onDeviceSrBtn:mkEl('onDeviceSrBtn'), onDeviceSrDesc:mkEl('desc'), setBtn:mkEl('setBtn') };
function v171El(id){ return __els[id] || null; }
function v171T(k, d){ return d; }
var __toasts = [];
function v171Toast(m){ __toasts.push(m); }
var __calls = [];
""" + func_src(html, 'v200OnDeviceAvailable') + func_src(html, 'v200OnDeviceOn')
      + func_src(html, 'v200OnDevicePaint') + func_src(html, 'v200OnDeviceToggle') + r"""
(function(){
  var out = {};
  // ① 웹 — 브리지 없음
  out.webAvail = v200OnDeviceAvailable();
  out.webPaint = v200OnDevicePaint();
  out.webHidden = __els.onDeviceSrBtn.hidden;
  out.webToggle = v200OnDeviceToggle();
  out.webToast = __toasts[__toasts.length - 1];

  // ② 앱 — 기본 켜짐
  var on = true;
  window.AndroidNative = {
    setOnDeviceSpeech: function(v){ __calls.push(v); on = !!v; return true; },
    isOnDeviceSpeech: function(){ return on; }
  };
  __toasts.length = 0;
  out.appAvail = v200OnDeviceAvailable();
  out.appPaintOn = v200OnDevicePaint();
  out.appHidden = __els.onDeviceSrBtn.hidden;
  out.appOnClass = __els.onDeviceSrBtn.classList.contains('on');
  out.appLabel = __els.onDeviceSrBtn.textContent;
  // 끄기
  out.off = v200OnDeviceToggle();
  out.offCall = __calls[__calls.length - 1];
  out.offToast = __toasts[__toasts.length - 1];
  out.offPaint = v200OnDevicePaint();
  out.offClass = __els.onDeviceSrBtn.classList.contains('on');
  // 다시 켜기
  out.on2 = v200OnDeviceToggle();
  out.on2Call = __calls[__calls.length - 1];

  // ③ 옛 앱 — setOnDeviceSpeech 가 값을 못 받는다 (false)
  on = true;
  window.AndroidNative.setOnDeviceSpeech = function(v){ __calls.push(v); return false; };
  out.oldApp = v200OnDeviceToggle();
  return JSON.stringify(out);
})();
"""))
    check('run: 웹(브리지 없음) — 설정 줄은 숨김 · 켜짐 아님', res['webHidden'] is True and res['webPaint'] is False)
    check('run: 웹 — 토글은 거짓 + "안드로이드 앱에서만" 안내',
          res['webToggle'] is False and '안드로이드 앱에서만' in res['webToast'], res['webToast'][:40])
    check('run: 앱 — 기본 켜짐이면 줄이 보이고 class on · 라벨 켜짐',
          res['appAvail'] is True and res['appPaintOn'] is True and res['appHidden'] is False
          and res['appOnClass'] is True and '켜짐' in res['appLabel'], res['appLabel'])
    check('run: 끄기 — setOnDeviceSpeech(false) 를 부르고 꺼짐으로 바뀐다',
          res['off'] is False and res['offCall'] is False and res['offClass'] is False
          and res['offPaint'] is False)
    check('run: 끄기 안내 "기기 내 음성인식을 껐어요"', '껐어요' in res['offToast'], res['offToast'][:40])
    check('run: 다시 켜기 — setOnDeviceSpeech(true)', res['on2'] is True and res['on2Call'] is True)
    check('run: 옛 앱(set 실패) — 켜짐으로 속이지 않고 지금 값(true)을 그대로', res['oldApp'] is True)
except Exception as e:                          # noqa: BLE001
    check('run: 온디바이스 토글 quickjs 실행', False, str(e)[:160])

# ======================================================================
# ⑦ v197·v198·v199 기능 유지 · 버전 200+ / 2.0.x · 공지 · 파일 · 문법
# ======================================================================
print('\n[⑦ v197·v198·v199 유지 · 버전 200+ / 2.0.x · v200 공지 · 파일 · 문법]')
check('js: v197 영수증 대조·v198 에코 차단 상수 유지',
      all(k in html for k in ['v186Summary', 'v197MenuEdit', 'v186CrossCheck'])
      and 'v198WordOverlap' in html and 'V180_ECHO_MS' in html)
check('kt: v198 TTS 에코 상수 유지',
      'TTS_MIC_GAP_MS' in KT_TXT and 'TTS_ECHO_WINDOW_MS' in KT_TXT
      and 'TTS_ECHO_WORD_OVERLAP' in KT_TXT)
check('kt: v199 WhisperSpeech · whisperReady 유지',
      'whisperReady()' in KT_TXT and 'private fun startWhisper(' in KT_TXT)
# v201 에서 versionCode 201 · 2.0.1 로 올렸다 — 이 검사는 'v200 이상'을 본다 (정확한 현재 버전은 v201 검사가 본다)
_vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
check('versionCode ≥200', _vc is not None and int(_vc.group(1)) >= 200, _vc.group(1) if _vc else '')
check('versionName 2.0.x', re.search(r'versionName\s*=\s*"2\.0\.\d+"', GRADLE_TXT) is not None)
_ver = re.search(r'versionName\s*=\s*"([\d.]+)"', GRADLE_TXT)
_ver = _ver.group(1) if _ver else '2.0.0'
check('푸터 2.0.x', ('June bee Version ' + _ver) in html and 'June bee Version 1.9.9' not in html)
check('여행비서 버전 표기 2.0.x',
      re.search(r'id="aiTripVer"[^>]*>June bee Version ' + re.escape(_ver) + '<', html) is not None)
check('appVersion 7개 국어 = 2.0.x', html.count('June bee Version ' + _ver) >= 9,
      '%d회' % html.count('June bee Version 2.0.0'))
WORDS = ['업데이트', 'update', '更新', 'อัปเดต', 'cập nhật', 'actualización']
check('공지: v200 카드 7개 국어', html.count('✨ June bee v200') >= 7
      and all(('✨ June bee v200 %s' % w) in html for w in WORDS),
      '%d개' % html.count('✨ June bee v200'))
check('공지 문구: 온디바이스 SpeechRecognizer · 자동 전환 · Android 12',
      '온디바이스 SpeechRecognizer' in html and '구글 인식기로 자동으로 넘어가요' in html
      and 'Android 12' in html)
check('공지 문구: v199 카드(무음 직접 마이크)도 남아 있다', '✨ June bee v199' in html)
if os.path.exists(ASSETS):
    check('assets/index.html 과 바이트 동일', open(ASSETS, 'rb').read() == open(path, 'rb').read())
else:
    check('assets/index.html 과 바이트 동일', False, 'assets/index.html 없음')

blocks = re.findall(r'<script>(.*?)</script>', html, re.S)
ok_js = True
for b in blocks:
    try:
        esprima.parseScript(b)
    except Exception as e:                      # noqa: BLE001
        ok_js = False
        print('     esprima:', e)
check('esprima — 모든 <script>', ok_js, '스크립트 %d블록' % len(blocks))

print('\n%d개 검사 · 실패 %d개' % (checks[0], len(fails)))
if fails:
    print('FAILED:', ', '.join(fails))
    sys.exit(1)
print('v200 모든 검사 통과 ✅')
