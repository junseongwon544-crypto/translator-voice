# -*- coding: utf-8 -*-
"""v196 검사 — ① 음성·읽기(TTS)·마이크를 v184(73102f1) 그대로 되돌렸는가
             ② v185~v194 의 음성 무관 기능이 그대로 살아 있는가
             ③ 🏨 숙소를 저장하면 다음 일차로 넘어가 버리던 것(1일차가 안 보임)을 고쳤는가

준 요청(2026-12-18)
  "어제 v184 때 음성이 제일 잘 됐어 — 음성·읽기 코드를 그때로 되돌려 줘. 여행 기능은 그대로 두고."
  영상 1000031968: "1일차 숙소 저장하기 전에 2일차로 넘어가서 1일차가 화면에 안 보여"

  python3 tests/v196_v184_voice_restore.py [index.html 경로]
"""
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
MANIFEST = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'AndroidManifest.xml')
MANIFEST_TXT = open(MANIFEST, encoding='utf-8').read() if os.path.exists(MANIFEST) else ''
KT = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon',
                  'translatorvoice', 'MainActivity.kt')
KT_TXT = open(KT, encoding='utf-8').read() if os.path.exists(KT) else ''

fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-58s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-58s %s' % (name, detail))


def _brace_src(src, needle):
    i = src.find(needle)
    if i < 0:
        return ''
    j = src.find('{', i)
    depth, k, in_str = 0, j, None
    while k < len(src):
        c = src[k]
        if in_str:
            if c == '\\':
                k += 2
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
                return src[i:k + 1]
        k += 1
    return ''


def func_src(src, name):
    return _brace_src(src, 'function ' + name + '(')


def fun_src(src, name):
    return _brace_src(src, 'fun ' + name + '(')


print('v196 검사 —', path)

# ======================================================================
# ① 코틀린 — 음성/TTS/마이크/에코가 v184 그대로
# ======================================================================
print('\n[① MainActivity.kt — v184 음성 상수·동작]')
# v197: 영상 1000031974 (삼성 미디어 음량 막대가 0↔60% 로 오르내림) → 비프음 억제용 음량 조작은 없앴다.
#   v184 의 나머지 음성/TTS/마이크/에코 로직은 그대로다. 아래 검사는 v197 기준(음량 무변경)이다.
check('kt(v198): TTS_MIC_GAP_MS = 1500L', 'const val TTS_MIC_GAP_MS = 1500L' in KT_TXT)
check('kt(v198): TTS_ECHO_WINDOW_MS = 6000L', 'const val TTS_ECHO_WINDOW_MS = 6000L' in KT_TXT)
check('kt(v197): 음량을 바꾸는 호출이 없다 (set/getStreamVolume 없음)',
      'setStreamVolume' not in KT_TXT and 'getStreamVolume' not in KT_TXT)
check('kt(v197): 비프음 억제 상수·상태 모두 없다',
      not any(g in KT_TXT for g in ['BEEP_STREAMS', 'BEEP_MUTE_MS', 'beepMuted', 'beepSaved',
                                    'beepRestore', 'restoreBeepVolumes']))
GONE = ['TTS_MANUAL_GAP_MS', 'TTS_ECHO_FRAG_MS', 'SR_RESUME_MS', 'ttsEchoWords', 'ttsEchoWordList',
        'srLastEventAt', 'recognizerIntent(', 'resumeRecognizer', 'startListeningTap', 'userTap',
        'emit("srReady")']
check('kt: v188·v192·v194·v195 음성 패치가 모두 없다', not any(g in KT_TXT for g in GONE),
      '남음: %s' % [g for g in GONE if g in KT_TXT])

QUIET = fun_src(KT_TXT, 'quietRecognizerBeep')
check('kt(v197): quietRecognizerBeep 은 no-op (음량·AudioManager 안 건드림)',
      QUIET != '' and 'AudioManager' not in QUIET and 'StreamVolume' not in QUIET
      and 'getSystemService' not in QUIET and 'autoQuiet' not in QUIET)
check('kt(v197): setAutoQuiet 은 autoQuiet 만 바꾼다',
      'autoQuiet = on' in fun_src(KT_TXT, 'setAutoQuiet')
      and 'restoreBeepVolumes' not in fun_src(KT_TXT, 'setAutoQuiet'))
check('kt(v197): onPause·onDestroy 에 음량 되돌리기 없음',
      'restoreBeepVolumes' not in KT_TXT[KT_TXT.find('override fun onPause()'):][:1500]
      and 'restoreBeepVolumes' not in KT_TXT[KT_TXT.find('override fun onDestroy()'):][:1500])

BEGIN = fun_src(KT_TXT, 'beginListen')
check('kt: beginListen 이 v184 (손누름 예외 없음)',
      'fun beginListen(langTag: String, continuing: Boolean, wantInterim: Boolean, tries: Int = 0) {' in BEGIN
      and 'userTap' not in BEGIN)
check('kt: beginListen 대기 = TTS_MIC_GAP_MS - 경과',
      'val gapLeft = TTS_MIC_GAP_MS - (SystemClock.uptimeMillis() - ttsEndedAt)' in BEGIN)
check('kt: 읽는 중에는 40번(10초)까지 다시 본다', 'if (tries >= 40) return' in BEGIN)

LISTEN = fun_src(KT_TXT, 'listenWithRecognizer')
check('kt: 인식기 인텐트가 v184 처럼 그 자리에서 만들어진다',
      'val intent = Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH).apply {' in LISTEN
      and 'putExtra(\n                RecognizerIntent.EXTRA_SPEECH_INPUT_POSSIBLY_COMPLETE_SILENCE_LENGTH_MILLIS, silenceMs' in LISTEN)
LISTENER = fun_src(KT_TXT, 'listenerFor')
check('kt: onReadyForSpeech 는 아무것도 보내지 않는다',
      'override fun onReadyForSpeech(params: Bundle?) {' in LISTENER and 'srReady' not in LISTENER)
check('kt: onEndOfSpeech 는 비어 있다 (스스로 다시 걸지 않음)',
      'override fun onEndOfSpeech() {}' in LISTENER)
check('kt: 말이 없으면 200ms 뒤 인식기를 새로 만든다 (v184)',
      'if (gen == srGeneration) listenWithRecognizer(gen, srLangTag, true, srWantInterim)' in LISTENER
      and '}, 200)' in LISTENER)
ECHO = fun_src(KT_TXT, 'ttsEchoCheck')
check('kt: ttsEchoCheck 이 v184 골격 + v198 낱말 겹침 (v194 조각 필터 없음)',
      'return sim >= (if (tight) TTS_ECHO_SIM else TTS_ECHO_SIM_LATE)' in ECHO
      and 'ttsEchoWordOverlap(wa, wb) >= TTS_ECHO_WORD_OVERLAP' in ECHO
      and 'ttsEchoWordList' not in ECHO and 'TTS_ECHO_FRAG_MS' not in ECHO)
check('kt: doSpeak 은 v184 그대로 (읽는 동안 마이크 닫기)',
      'startTtsSession()' in fun_src(KT_TXT, 'doSpeak')
      and 'if (duck) requestDuckFocus() else abandonDuckFocus()' in fun_src(KT_TXT, 'doSpeak'))

# ======================================================================
# ①-2 페이지 — 음성 JS 가 v184 그대로
# ======================================================================
print('\n[①-2 index.html — v184 음성 JS]')
check('js(v198): V177_STOP_GAP_MS = 1200', 'var V177_STOP_GAP_MS = 1200;' in html)
check('js(v198): V180_ECHO_MS = 6000', 'var V180_ECHO_MS = 6000;' in html)
GONE_JS = ['V192_ECHO_FRAG_MS', 'v194EchoWords', 'v194WordOverlap', 'v192KeepBase', 'lockPendingLabel',
           'lockLiveLabel', 'lockReadyTimer', 'jbSrGap', 'srReady', 'startListeningTap', '_userTap',
           'onready']
check('js: v188·v189(틈)·v192·v194·v195 음성 패치가 모두 없다',
      not any(g in html for g in GONE_JS), '남음: %s' % [g for g in GONE_JS if g in html])
GATE = func_src(html, 'v177MicGateAction')
check('js: v177MicGateAction 이 v184 (userTap 없음)',
      'function v177MicGateAction(w, isLocked, keepText){' in GATE and 'v192TtsWasOn' not in GATE)
START = func_src(html, 'startListen')
check('js: startListen 이 게이트를 3개 인자로 부른다',
      'v177MicGateAction(w, isLocked, keepText)) return;' in START)
check('js: v317 켜놓기 버튼 삭제 — ⏹ 멈추기 라벨 갱신 없음',
      "$('micLockLabel').textContent" not in START and 'lockPendingLabel' not in START)
check('js: 이어 듣기는 앞말을 그대로 이어 쓴다 (v192 keep-base 없음)',
      "(w === 'tgt') ? tgtSpeechBuf.trim() : input.value.trim()" in START and 'v192KeepBase' not in START)
check('js: 앱 듣기 시작은 B.startListening (v184)',
      'try { B.startListening(String(this.lang' in html)
check('js: stopDialog 에 v189 틈 표시가 없다',
      'jbSrGapEnd' not in func_src(html, 'stopDialog'))
check('js: v191 의 자동모드 정지 규칙은 남아 있다 (여행 비서)',
      'v191AssistantOpen' in func_src(html, 'dialogStart')
      and 'v191AssistantOpen' in func_src(html, 'v177ResumeAuto')
      and 'v191AssistantOpen' in func_src(html, 'v177WakeAuto'))
check('js: v186 의 5분 타이머 수정도 남아 있다', 'v186FreshStart' in func_src(html, 'dialogStart'))
check('js: 비서로 넘어갈 때 자동모드·듣기를 멈춘다 (v191 호출 자리 유지)',
      'stopDialog()' in func_src(html, 'openAiModal')
      and 'v191EnterAssistant(' in func_src(html, 'v175OpenAssistant')
      and 'v191EnterAssistant(' in func_src(html, 'photoFullBack')
      and 'stopDialog()' in func_src(html, 'v191StopAudioForAssistant'))

# ======================================================================
# ② v185~v194 의 음성 무관 기능은 그대로
# ======================================================================
print('\n[② v185~v194 음성 무관 기능 유지]')
check('kt: v194 rootFrame 여백', 'private lateinit var rootFrame: FrameLayout' in KT_TXT
      and 'applyEdgeToEdgeInsets()' in KT_TXT)
check('kt: v194 다른 앱 위에 표시 한 번 묻기', 'KEY_OVERLAY_PROMPTED' in KT_TXT
      and 'maybeAskOverlayPermission' in KT_TXT)
check('kt: v194 QR 자동 크롭 (ML Kit Barcode)', 'BarcodeScanning.getClient(' in KT_TXT
      and 'qrSquareCrop' in KT_TXT)
check('kt: v190 카메라 직통 대체', 'camFallbackCheck' in KT_TXT and 'pushCamShotToPage' in KT_TXT)
check('kt: v189 비동기 postJson · 오류 기록', 'fun postJsonAsync' in KT_TXT and 'crashBundleText' in KT_TXT)
check('kt: v188 카메라 URI 되살리기 · largeHeap',
      'camPrefs' in KT_TXT and 'largeHeap="true"' in MANIFEST_TXT)
check('js: v194 숙소 막차 AI 주소 · 구글 지도',
      'v194DestAiTrying' in html and 'v194MapBtn' in html and 'ltDestSearch' in html)
check('js: v194 오늘의 숙소 사진 바둑판(photoBox)', 'photoBox' in html)
check('js: v193 메뉴판 · 영수증 · 지출', 'v193QuickSet' in html and 'v193OrderReceipt' in html)
check('js: v187 글로벌 막차 (같은 도시/다른 도시)', 'v187SameCity' in html and 'v187InterCity' in html)
check('js: v186 바가지 판독기 · 주변 맛집', 'v186AskMic' in html and 'v157MuteSpeech' in html)
check('js: v185 공항 혼잡도', 'v185' in html and 'apxOne' in html)

# ======================================================================
# ③ 숙소 저장 — 다음 일차로 넘어가지 않는다
# ======================================================================
print('\n[③ 🏨 숙소 저장 — 저장한 일차에 그대로 머문다]')
AFTER = func_src(html, 'v171AfterHotelSave')
check('js: v171AfterHotelSave 가 다음 일차로 넘기지 않는다', 'v193StayAdvance(rec)' not in AFTER)
check('js: 저장한 일차(rec.day)를 그대로 보여 준다',
      'v196SavedDay' in AFTER and 'v171SelectDay(v196SavedDay, false)' in AFTER)
check('js: 지출·전날 같은 숙소 단추는 그대로', 'v193HotelExpense(rec)' in AFTER
      and 'v193PrevStayPaint()' in AFTER)

print('\n[③-2 런타임 — 1일차 저장 뒤에도 1일차]')
PRE = r"""
var window = {};
var __sel = [], __adv = [];
function v169ApplyToday(){ return true; }
function v171GeocodeHotel(){ return true; }
function v171PaintVault(){ return true; }
function v171SelectDay(day, skip){ __sel.push(Number(day)); return day; }
function v193HotelExpense(){ return true; }
function v193PrevStayPaint(){ return true; }
function v193StayAdvance(){ __adv.push(1); return 2; }
var v171SelDay = 1;
"""
POST = r"""
var results = [];
results.push(['save1', v171AfterHotelSave({ day: 1, name: 'A' }), __sel.slice(), __adv.slice()]);
__sel = []; __adv = [];
results.push(['save2', v171AfterHotelSave({ day: 2, name: 'B' }), __sel.slice(), __adv.slice()]);
JSON.stringify(results);
"""
try:
    ctx = quickjs.Context()
    ctx.eval(PRE + AFTER + POST)
    res = ctx.eval('JSON.stringify(results)')
    import json
    rows = json.loads(res)
    d1, d2 = rows[0], rows[1]
    check('run: 1일차 저장 뒤 화면은 1일차', d1[2] == [1], '고른 일차: %s' % d1[2])
    check('run: 1일차 저장 뒤 2일차로 넘어가지 않는다', d1[3] == [], '넘김 호출: %s' % d1[3])
    check('run: 2일차 저장 뒤 화면은 2일차', d2[2] == [2], '고른 일차: %s' % d2[2])
    check('run: 2일차 저장 뒤 3일차로 넘어가지 않는다', d2[3] == [], '넘김 호출: %s' % d2[3])
except Exception as e:                          # noqa: BLE001
    check('run: v171AfterHotelSave 실행', False, str(e)[:120])

# ======================================================================
# ④ 버전 · 공지 · 파일 · 문법
# ======================================================================
# ======================================================================
# ⑤ 세금·팁 칸 접기 · 🍶 소주 / 🥃 양주
# ======================================================================
print('\n[⑤ 세금·팁 칸 접기 · 빠른 담기 소주·양주]')
check('js: 계산 칸 맨 위에 접기 막대', 'id="menuFullCalcToggle"' in html
      and html.find('id="menuFullCalcToggle"') < html.find('id="mfcRow1"'))
check('js: 접힌 막대에 한 줄 요약 자리', 'id="mfcToggleSum"' in html and 'id="mfcToggleLab"' in html)
check('js: 본문이 한 덩이로 묶여 있다 (#mfcBody)', 'id="mfcBody"' in html)
check('js: 접힌 상태 CSS (본문 숨김)', '#menuFullCalc.mfcFolded #mfcBody{display:none}' in html)
check('js: 접기/펴기 함수 · 기억(jb_mfc_folded)',
      'function mfcFoldToggle(' in html and 'function mfcFoldPaint(' in html
      and "localStorage.getItem('jb_mfc_folded')" in html)
check('js: 접힘을 기억한다 (jb_mfc_folded 저장)',
      "localStorage.setItem('jb_mfc_folded'" in html)
check('js: 막대를 눌러도 · 밀어도 접힌다 (touch/pointer)',
      "btn.addEventListener('click'" in func_src(html, 'mfcFoldInit')
      and "btn.addEventListener('touchend', up)" in func_src(html, 'mfcFoldInit')
      and 'Math.abs(dy) < 24' in func_src(html, 'mfcFoldInit'))
check('js: 합계를 그릴 때 요약도 맞춘다', 'mfcFoldPaint()' in func_src(html, 'mcPaintCalc'))
check('js: 접기 문구 7개 국어', 'mfcFold:{ko:' in html and 'mfcUnfold:{ko:' in html
      and html.count('mfcUnfold:') == 1)
SPEC = html[html.find('var V193_QUICK_SPEC = ['):]
SPEC = SPEC[:SPEC.find('];') + 2]
check('js: 빠른 담기 = 물·음료수·맥주·소주·양주', SPEC.count("key:'") == 5
      and "key:'soju'" in SPEC and "key:'whisky'" in SPEC)
check('js: 🧊 얼음 칩은 없다', "key:'ice'" not in SPEC and '🧊' not in SPEC)
check('js: 소주 현지어 (焼酎·โซจู·Rượu soju)', '焼酎' in SPEC and 'โซจู' in SPEC and 'Rượu soju' in SPEC)
check('js: 양주 현지어 (洋酒·เหล้นอก·Licor)', '洋酒' in SPEC and 'เหล้านอก' in SPEC and 'Licor' in SPEC)
check('js: 빠른 담기 수량표에 소주·양주', 'v193QuickQty = { water:0, drink:0, beer:0, soju:0, whisky:0 }' in html)

print('\n[⑤-2 런타임 — 접었다 펴기]')
FOLD_PRE = r"""
var window = {};
var store = {};
var localStorage = { getItem:function(k){ return store[k]==null?null:store[k]; },
                     setItem:function(k,v){ store[k]=String(v); } };
function v164T(k, d){ return d; }
var classes = {};
function el(id){
  if(!classes[id]) classes[id] = { id:id, textContent:'', hidden:false,
    classList:{ _s:{}, contains:function(c){ return !!this._s[c]; },
      add:function(c){ this._s[c]=1; }, remove:function(c){ delete this._s[c]; },
      toggle:function(c,on){ if(on===undefined){ if(this._s[c]) delete this._s[c]; else this._s[c]=1; }
        else { if(on) this._s[c]=1; else delete this._s[c]; } } },
    setAttribute:function(k,v){ this[k]=v; }, getAttribute:function(k){ return this[k]; },
    addEventListener:function(){ } };
  return classes[id];
}
el('menuFullCalc'); el('menuFullCalcToggle'); el('mfcToggleLab'); el('mfcToggleSum');
function q(id){ return el(id); }
"""
FOLD_TAIL = r"""
el('menuFullTotalTx').textContent = '합계 1,240 THB';
el('menuFullHomeTx').textContent = '약 49,000원';
mfcFoldPaint();
var r1 = [q('mfcToggleLab').textContent, q('mfcToggleSum').textContent, q('menuFullCalc').classList.contains('mfcFolded')];
mfcFoldToggle();
var r2 = [q('mfcToggleLab').textContent, q('mfcToggleSum').textContent, q('menuFullCalc').classList.contains('mfcFolded'), store['jb_mfc_folded']];
mfcFoldToggle();
var r3 = [q('mfcToggleLab').textContent, q('mfcToggleSum').textContent, q('menuFullCalc').classList.contains('mfcFolded'), store['jb_mfc_folded']];
JSON.stringify([r1, r2, r3]);
"""
try:
    c2 = quickjs.Context()
    c2.eval(FOLD_PRE + func_src(html, 'mfcFoldGet') + func_src(html, 'mfcFoldSet')
            + func_src(html, 'mfcFoldPaint') + func_src(html, 'mfcFoldToggle') + FOLD_TAIL)
    import json as _json
    rr = _json.loads(c2.eval('JSON.stringify([r1, r2, r3])'))
    check('run: 처음엔 펼침 (요약 숨김)', rr[0][2] is False and rr[0][1] == '')
    check('run: 누르면 접히고 금액 한 줄이 남는다',
          rr[1][2] is True and rr[1][1].startswith('합계 1,240 THB'), rr[1][1])
    check('run: 접힘을 기억한다 (jb_mfc_folded=1)', rr[1][3] == '1')
    check('run: 다시 누르면 펴지고 기억도 바뀐다',
          rr[2][2] is False and rr[2][3] == '0' and rr[2][0].startswith('▾'))
except Exception as e:                          # noqa: BLE001
    check('run: 접기/펴기 실행', False, str(e)[:120])

print('\n[④ 버전 · 공지 · 파일]')
# v197 에서 versionCode 197 · 1.9.7 로 올렸다 — 이 검사는 'v196 이상'을 본다 (정확한 현재 버전은 v197 검사가 본다)
_vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
check('versionCode ≥196', _vc is not None and int(_vc.group(1)) >= 196, _vc.group(1) if _vc else '')
_vn = re.search(r'versionName\s*=\s*"([\d.]+)"', GRADLE_TXT)
check('versionName ≥1.9.6', _vn is not None and tuple(int(x) for x in _vn.group(1).split('.')) >= (1, 9, 6),
      _vn.group(1) if _vn else '')
_ver = _vn.group(1) if _vn else ''
check('푸터 ' + _ver, ('June bee Version ' + _ver) in html)
check('여행비서 버전 표기 ' + _ver, 'id="aiTripVer"' in html and
      re.search(r'id="aiTripVer"[^>]*>June bee Version ' + re.escape(_ver) + '<', html) is not None)
check('appVersion 7개 국어 = ' + _ver, html.count('June bee Version ' + _ver) >= 9,
      '%d회' % html.count('June bee Version ' + _ver))
WORDS = ['업데이트', 'update', '更新', 'อัปเดต', 'cập nhật', 'actualización']
check('공지: v196 카드 7개 국어', html.count('✨ June bee v196') >= 7
      and all(('✨ June bee v196 %s' % w) in html for w in WORDS), '%d개' % html.count('✨ June bee v196'))
check('공지 문구: 음성을 v184 로 되돌렸다', 'v184 그대로 되돌' in html)
check('공지 문구: 숙소 저장이 다음 일차로 넘어가지 않는다', '1일차에 그대로 머물러' in html)
if os.path.exists(ASSETS):
    same = open(ASSETS, 'rb').read() == open(path, 'rb').read()
    check('assets/index.html 과 바이트 동일', same)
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
check('esprima', ok_js, '스크립트 %d블록 문법 통과' % len(blocks))

print('\n%d개 검사 · 실패 %d개' % (checks[0], len(fails)))
if fails:
    print('FAILED:', ', '.join(fails))
    sys.exit(1)
print('v196 모든 검사 통과 ✅')
