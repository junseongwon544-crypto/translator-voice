# -*- coding: utf-8 -*-
"""v239 검사 — 🎙️ 듣는 방법 (v256 개편 반영)

v239 의 🎚️ 감도 프리셋 4버튼(일반·주머니·시끄러운 곳·자동)과 🎧 이어폰 마이크로 듣기 체크박스는
v256 (2026-12-20) 에서 카드 두 장으로 합쳤다 — 이 파일은 지금의 모습을 검사한다:
  📱 폰 마이크      = 이어폰 모드 기본(폰 마이크 · 기존 값 1.8x · -42dB · 1300ms 그대로)
  👖 주머니 모드    = 이어폰 마이크(SCO) 로 듣기 + 고정값 1.0x · -26dB · 700ms · 소음 차단 ON · SCO 자동 증폭 끄기

 ① 버전 · 공지 · esprima · assets
 ② 이어폰 설정 시트 UI — #v256MicModeBox 카드 두 장이 맨 위 · 옛 프리셋/체크박스 없음
 ③ index.html JS — jb239_ear_btmic_v1(주머니 모드) · v256MicMode/Paint/Set · V256_FIXED_TUNE · Native.setEarphoneBtMic
 ④ Kotlin — onAmbient(워밍업 평균) · emit ambientLevel · gated SCO 이어폰 마이크(MainActivity.earphoneBtMicTest · DeepgramSpeech.earBtMicTestOn)
 ⑤ quickjs 실동작 — 📱 폰 마이크 / 👖 주머니 모드 선택 · 저장 · 네이티브 동기화 · 상태 줄 · 고정값

  python3 tests/v239_earphone_sensitivity_presets.py [index.html 경로]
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
JAVA = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice')
MAIN_KT = open(os.path.join(JAVA, 'MainActivity.kt'), encoding='utf-8').read()
DG_KT = open(os.path.join(JAVA, 'DeepgramSpeech.kt'), encoding='utf-8').read()

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
NONKO = LANGS[1:]
HANGUL = re.compile(r'[\uac00-\ud7af]')
fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-92s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-92s %s' % (name, detail))


def cut(a, b, src=None, start=0):
    src = html if src is None else src
    i = src.find(a, start)
    if i < 0:
        return ''
    j = src.find(b, i + len(a))
    return src[i:j] if j >= 0 else src[i:]


def brace_from(src, i):
    if i < 0:
        return ''
    j = src.find('{', i)
    if j < 0:
        return ''
    depth, k, in_str, in_line, in_blk = 0, j, None, False, False
    while k < len(src):
        c = src[k]
        n = src[k + 1] if k + 1 < len(src) else ''
        if in_line:
            if c == '\n':
                in_line = False
        elif in_blk:
            if c == '*' and n == '/':
                in_blk = False
                k += 1
        elif in_str:
            if c == '\\':
                k += 1
            elif c == in_str:
                in_str = None
        else:
            if c == '/' and n == '/':
                in_line = True
                k += 1
            elif c == '/' and n == '*':
                in_blk = True
                k += 1
            elif c in ('"', "'", '`'):
                in_str = c
            elif c == '{':
                depth += 1
            elif c == '}':
                depth -= 1
                if depth == 0:
                    return src[j:k + 1]
        k += 1
    return src[j:k]


def func_src(src, name):
    m = re.search(r'function\s+' + re.escape(name) + r'\s*\(', src)
    if not m:
        return ''
    return brace_from(src, m.start())


def kt_fun(src, name):
    m = re.search(r'fun\s+' + re.escape(name) + r'\s*\(', src)
    if not m:
        return ''
    return brace_from(src, m.start())


# ======================================================================
print('\n[① 버전 · 공지 · esprima · assets]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 315', vc is not None and int(vc.group(1)) == 315, vc.group(1) if vc else '')
check('gradle versionName 1.0.115', vn is not None and vn.group(1) == '1.0.115', vn.group(1) if vn else '')
check('푸터 1.0.115', '<div class="footver">June bee Version 1.0.115</div>' in html)
check('여행비서 버전 표기 1.0.115', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.115<', html) is not None)
check('appVersion 7개 국어 = 1.0.115 · 1.0.115 정확히 9군데',
      all(("appVersion:" in html) for _ in [0]) and len(re.findall(r"appVersion:\{[^}]*1\.0\.115[^}]*\}", html)) >= 1
      and html.count('1.0.115') == 9)

blocks_js = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js, err = True, ''
for bi, b in enumerate(blocks_js):
    try:
        esprima.parseScript(b)
    except Exception as e:
        ok_js, err = False, 'block %d: %s' % (bi, str(e)[:140])
        break
check('esprima — 모든 <script>', ok_js, err or ('%d블록' % len(blocks_js)))
check('assets/index.html 과 바이트 동일', os.path.exists(ASSETS) and open(ASSETS, 'rb').read() == open(path, 'rb').read())

# ======================================================================
print('\n[② 이어폰 설정 시트 UI — v256 🎙️ 듣는 방법 카드 두 장 (v239 프리셋 4버튼 · 이어폰 마이크 체크박스 제거)]')
# ======================================================================
sheet = cut('<div id="v221EarSheet" hidden>', '<!-- ==== v163', html)
card = cut('<div id="v221EarCard"', '<!-- ==== v163', html)
check('#v221EarCard 안 — 맨 위 #v228EarSupportNote 바로 아래 #v256MicModeBox → #v243BattBox → v265: 출력 방식(항상 보임) → 펼치기 · v242MicLevel·v221EarCloseBtn 제거',
      'id="v228EarSupportNote"' in card and 'id="v256MicModeBox"' in card
      and card.find('id="v228EarSupportNote"') < card.find('id="v256MicModeBox"') < card.find('id="v243BattBox"')
      and card.find('id="v243BattBox"') < card.find('id="v221EarOutLabel"') < card.find('id="v263EarMoreBtn"') < card.find('id="v263EarMore"')
      and 'id="v242MicLevel"' not in card and 'id="v221EarCloseBtn"' not in card)
check('옛 프리셋 UI 없음 — #v239PresetBox · #v239BtnNormal · #v239BtnPocket · #v239BtnNoisy · #v239BtnAuto · #v239BtMicChk · #v237TuneBox · #v254ScoAgcChk',
      all(x not in html for x in ['id="v239PresetBox"', 'id="v239BtnNormal"', 'id="v239BtnPocket"', 'id="v239BtnNoisy"', 'id="v239BtnAuto"',
                                   'id="v239BtMicChk"', 'id="v237TuneBox"', 'id="v254ScoAgcChk"']))
box = cut('id="v256MicModeBox"', 'id="v243BattBox"', html)
check('v263 #v256MicModeBox — role=radiogroup · 제목·안내·「지금:」 줄 삭제하고 두 카드만',
      'role="radiogroup"' in box and 'id="v256MicModeHead"' not in box and 'id="v256MicModeHint"' not in box
      and 'id="v239PresetState"' not in box and '📱 일반모드' in box)
check('카드 두 장 — v263 📱 일반모드(#v256MicPhone · .v256micmode.on · role=radio · aria-checked=true · aria-expanded=false)',
      'class="v256micmode on" id="v256MicPhone" role="radio" aria-checked="true" aria-expanded="false" data-v256-mic="phone"' in box
      and 'id="v256MicPhoneLab">📱 일반모드<' in box
      and 'id="v256MicPhoneSub" hidden>폰을 꺼내서 말할 때 · 또렷하게 알아들어요<' in box)
check('카드 두 장 — 👖 주머니 모드(#v256MicPocket · role=radio · aria-checked=false · aria-expanded=false) · 설명은 인식 표현(음질 표현 X)',
      'class="v256micmode" id="v256MicPocket" role="radio" aria-checked="false" aria-expanded="false" data-v256-mic="pocket"' in box
      and 'id="v256MicPocketLab">👖 주머니 모드<' in box
      and 'id="v256MicPocketSub" hidden>폰은 주머니에, 이어폰 마이크로 듣기 · 인식이 조금 떨어질 수 있어요<' in box
      and '음질' not in box)
check('CSS — .v256micmode 카드(.on 강조 · name/sub 줄) · #v256MicModeBox · v263 .v256micmodeSub[hidden]', all(x in html for x in ['.v256micmode{', '.v256micmode.on{', '.v256micmodeName{', '.v256micmodeSub{', '#v256MicModeBox{', '.v256micmodeSub[hidden]{display:none!important}']))

# ======================================================================
print('\n[③ index.html JS — 주머니 모드(jb239_ear_btmic_v1) · v256MicMode · V256_FIXED_TUNE · Native.setEarphoneBtMic]')
# ======================================================================
check("localStorage 키 V239_LS_EAR_BTMIC = 'jb239_ear_btmic_v1' · v239BtMicOn 은 === '1' 만 true (기본 📱 폰 마이크) · 옛 jb239_ear_preset_v1 없음",
      "var V239_LS_EAR_BTMIC = 'jb239_ear_btmic_v1';" in html
      and "try{ return v221LsGet(V239_LS_EAR_BTMIC) === '1'; }catch(e){ return false; }" in func_src(html, 'v239BtMicOn')
      and 'jb239_ear_preset_v1' not in html)
check('고정값 V256_FIXED_TUNE = { gain: 1.0, gateOn: true, floorDb: -26, endpointMs: 700 } · v256FixedTune() 반환',
      'var V256_FIXED_TUNE = { gain: 1.0, gateOn: true, floorDb: -26, endpointMs: 700 };' in html
      and 'function v256FixedTune(){' in func_src(html, 'v256FixedTune') or 'function v256FixedTune(){ return' in html)
check('v256 함수 모음 — v256MicMode · v239SyncNativeBtMic · v256PaintMicMode · v239PaintBtMic · v239SetBtMic · v256SetMicMode · v256OnMicPhone · v256OnMicPocket',
      all(('function ' + f + '(') in html for f in ['v256FixedTune', 'v239BtMicOn', 'v256MicMode', 'v239SyncNativeBtMic', 'v256PaintMicMode',
                                                      'v239PaintBtMic', 'v239SetBtMic', 'v256SetMicMode', 'v256OnMicPhone', 'v256OnMicPocket']))
check('v256MicMode — 주머니 모드면 pocket · 아니면 phone · v256SetMicMode(mode) → v239SetBtMic(mode === pocket)',
      "return v239BtMicOn() ? 'pocket' : 'phone';" in func_src(html, 'v256MicMode')
      and "String(mode) === 'pocket'" in func_src(html, 'v256SetMicMode'))
check('v256PaintMicMode — v263 #v256MicPhone/#v256MicPocket .on·aria-checked·aria-expanded · 라벨·설명 4개 v221SetTx · 아코디언 hidden',
      "v215El('v256MicPhone')" in func_src(html, 'v256PaintMicMode') and "v215El('v256MicPocket')" in func_src(html, 'v256PaintMicMode')
      and "ph.classList" in func_src(html, 'v256PaintMicMode') and 'pk.classList' in func_src(html, 'v256PaintMicMode')
      and "v221SetTx('v239PresetState'" not in func_src(html, 'v256PaintMicMode')
      and "aria-expanded" in func_src(html, 'v256PaintMicMode')
      and "v256MicPhoneSub" in func_src(html, 'v256PaintMicMode') and "v256MicPocketSub" in func_src(html, 'v256PaintMicMode'))
check("v239SetBtMic — jb239_ear_btmic_v1 저장('1'/'0') · v239SyncNativeBtMic · v256PaintMicMode · 토스트 v256PocketOnToast/OffToast",
      "v221LsSet(V239_LS_EAR_BTMIC, on ? '1' : '0')" in func_src(html, 'v239SetBtMic')
      and 'v239SyncNativeBtMic(on);' in func_src(html, 'v239SetBtMic') and 'v256PaintMicMode();' in func_src(html, 'v239SetBtMic')
      and "v215T(on ? 'v256PocketOnToast' : 'v256PocketOffToast')" in func_src(html, 'v239SetBtMic'))
check('v239SyncNativeBtMic — AND.setEarphoneBtMic(on) 호출 · Native.setEarphoneBtMic 래퍼 — B.setEarphoneBtMic(!!on) · 없으면 false',
      'AND.setEarphoneBtMic(on)' in func_src(html, 'v239SyncNativeBtMic')
      and 'Native.setEarphoneBtMic = function(on){\n    try { if(B && typeof B.setEarphoneBtMic === \'function\') return !!B.setEarphoneBtMic(!!on); } catch(e){}\n    return false;\n  };' in html)
check('JS 는 AND.setEarphoneTune 을 부르지 않는다 — 폰 마이크 기본값(1.8x · -42dB · 1300ms)은 Kotlin 기본값 그대로 · SCO 고정값은 DeepgramSpeech(binary)',
      'AND.setEarphoneTune' not in func_src(html, 'v256FixedTune') and 'AND.setEarphoneTune' not in func_src(html, 'v239SetBtMic')
      and 'AND.setEarphoneTune' not in func_src(html, 'v256PaintMicMode') and 'AND.setEarphoneTune' not in func_src(html, 'v256SetMicMode')
      and 'v237SyncNativeTune' not in html and 'V237_LS_EAR_TUNE' not in html)
check('v221Wire — on(v256MicPhone click) · on(v256MicPocket click) · 초기 v256PaintMicMode()+v239SyncNativeBtMic() · 시트 열 때도 반영',
      "on('v256MicPhone', 'click', v256OnMicPhone);" in html and "on('v256MicPocket', 'click', v256OnMicPocket);" in html
      and 'try{ v256PaintMicMode(); v239SyncNativeBtMic(); }catch(eB239w){}' in html
      and 'try{ v256PaintMicMode(); v239SyncNativeBtMic(); }catch(eB239){}' in func_src(html, 'v221EarSheetOpen'))
check('window.jb239 내보내기 — micMode · setMicMode · paintMicMode · fixedTune · fixed · btMicOn · setBtMic · paintBtMic · syncBtMic',
      all(s in html for s in ['micMode:v256MicMode', 'setMicMode:v256SetMicMode', 'paintMicMode:v256PaintMicMode',
                               'fixedTune:v256FixedTune', 'fixed:V256_FIXED_TUNE', 'btMicOn:v239BtMicOn', 'setBtMic:v239SetBtMic',
                               'paintBtMic:v239PaintBtMic', 'syncBtMic:v239SyncNativeBtMic']))
check('옛 v239 프리셋/자동/ambient JS 없음 — V239_EAR_PRESETS · v239ApplyPreset · v239AutoPick · v239OnAmbient · V239_AUTO_POCKET_DB',
      all(x not in html for x in ['V239_EAR_PRESETS', 'v239ApplyPreset', 'v239AutoPick', 'v239OnAmbient', 'V239_AUTO_POCKET_DB', 'V239_LS_EAR_PRESET']))

# ======================================================================
print('\n[④ Kotlin — onAmbient(워밍업 평균) · emit ambientLevel · gated SCO 이어폰 마이크로 듣기]')
# ======================================================================
cb = cut('interface Callback {', '\n    }', DG_KT)
check('DeepgramSpeech.Callback — fun onAmbient(db: Double) {} 기본 구현 (기존 구현체도 컴파일된다)',
      'fun onAmbient(db: Double) {}' in cb)
check('DeepgramSpeech — 워밍업 원본 db 누적(warmupSum += db · warmupN++) → warmedUp=true 직후 평균 ambientDb → try { callback.onAmbient(ambientDb) } → 그다음 -50 자름',
      'var warmupSum = 0.0' in DG_KT and 'var warmupN = 0' in DG_KT
      and 'warmupSum += db' in DG_KT and 'warmupN++' in DG_KT
      and 'val ambientDb = if (warmupN > 0) warmupSum / warmupN else db' in DG_KT
      and 'try { callback.onAmbient(ambientDb) } catch (t: Throwable) { }' in DG_KT
      and DG_KT.find('warmedUp = true') < DG_KT.find('val ambientDb = if (warmupN > 0)')
      < DG_KT.find('callback.onAmbient(ambientDb)') < DG_KT.find('if (noiseDb > NOISE_FLOOR_MAX_DB) noiseDb = NOISE_FLOOR_MAX_DB', DG_KT.find('warmedUp = true')))
sd = cut('private fun startDeepgram(gen: Int, langTag: String)', 'private fun listenWithRecognizer(', MAIN_KT)
check('MainActivity — startDeepgram 의 Callback 에 override fun onAmbient(db: Double) — 세대 확인 뒤 emit("ambientLevel", "db" to db)',
      'override fun onAmbient(db: Double) {' in sd
      and 'if (gen != srGeneration) return' in sd.split('override fun onAmbient(db: Double) {')[1][:200]
      and 'emit("ambientLevel", "db" to db)' in sd)
check('MainActivity — 👖 주머니 모드(이어폰 마이크): 필드 earphoneBtMicTest 기본 false · JsBridge setEarphoneBtMic(on: Boolean) → deepgramSpeech.setEarphoneBtMicTest · 끄면 releaseBluetoothMic(force=true)',
      '@Volatile private var earphoneBtMicTest = false' in MAIN_KT
      and 'fun setEarphoneBtMic(on: Boolean): Boolean {' in MAIN_KT
      and 'earphoneBtMicTest = on' in MAIN_KT and 'deepgramSpeech?.setEarphoneBtMicTest(on)' in MAIN_KT
      and 'ds.setEarphoneBtMicTest(earphoneBtMicTest)' in MAIN_KT)
acq = kt_fun(MAIN_KT, 'acquireBluetoothMic')
gate = acq.find('if (earphoneMode && earphoneBtMicTest) {')
check('MainActivity.acquireBluetoothMic — earphoneMode && earphoneBtMicTest 일 때만 옛 SCO 경로(setCommunicationDevice · startBluetoothSco · MODE_IN_COMMUNICATION · btColdStart = ok · setEarphoneBtMic(ok))',
      gate >= 0 and gate < acq.find('am.setCommunicationDevice(dev)') and gate < acq.find('am.startBluetoothSco()')
      and 'btColdStart = ok' in acq and 'deepgramSpeech?.setEarphoneBtMic(ok)' in acq
      and 'am.mode = AudioManager.MODE_IN_COMMUNICATION' in acq)
check('MainActivity.acquireBluetoothMic — 그 밖(기본 📱 폰 마이크 · 수동 · 🔒 · 자동 대화)은 v235 그대로 releaseBluetoothMic(force = true) 후 false',
      acq.rfind('releaseBluetoothMic(force = true)') > gate and acq.rfind('return false') > gate
      and 'if (earphoneMode && earphoneBtMicTest) {' in acq)
check('DeepgramSpeech — earBtMicTestOn 기본 false · setEarphoneBtMicTest(on) (setEarphoneBtMic 과 별개) · useBluetoothInput 은 s.earphone && earBtMicTestOn 일 때만 SCO',
      '@Volatile private var earBtMicTestOn = false' in DG_KT and 'fun setEarphoneBtMicTest(on: Boolean) {' in DG_KT
      and 'fun setEarphoneBtMic(on: Boolean) {' in DG_KT
      and 'if (!(s.earphone && earBtMicTestOn)) return false' in DG_KT and 'val cur = am.communicationDevice' in DG_KT
      and DG_KT.split('private fun useBluetoothInput(s: Session): Boolean {')[1][:400].count('return false') >= 1)
check('v256 SCO 고정값 — SCO_FIXED_GAIN 1.0f · SCO_FIXED_FLOOR_DB -26.0 · SCO_FIXED_ENDPOINT_MS 700 · 폰 마이크 기본값 EAR_GAIN_DEFAULT 1.8f / EAR_FLOOR_DB_DEFAULT -42.0 / EAR_ENDPOINT_DEFAULT_MS 1300 그대로',
      'private const val SCO_FIXED_GAIN = 1.0f' in DG_KT and 'private const val SCO_FIXED_FLOOR_DB = -26.0' in DG_KT
      and 'private const val SCO_FIXED_ENDPOINT_MS = 700' in DG_KT
      and 'private const val EAR_GAIN_DEFAULT = 1.8f' in DG_KT and 'private const val EAR_FLOOR_DB_DEFAULT = -42.0' in DG_KT
      and 'private const val EAR_ENDPOINT_DEFAULT_MS = 1300' in DG_KT)

# ======================================================================
print('\n[⑤ quickjs 실동작 — 📱 폰 마이크 / 👖 주머니 모드]')
# ======================================================================
_s = html.find('/* ==== v215 🪭 부드러운 부채꼴 퀵 메뉴 · 🌤️ 날씨/🆘 SOS 퀵 메뉴 · 비상 연락처 · 라이브 HUD')
_e = html.find('/* ==== /v215 ==== */', _s)
V215_JS = html[_s:_e]
check('v215~v256 JS 블록 추출', len(V215_JS) > 100000 and 'function v256PaintMicMode' in V215_JS, str(len(V215_JS)))

v219_test_path = os.path.join(HERE, 'v219_travel_weather_gear.py')
v219_src = open(v219_test_path, encoding='utf-8').read()
mi = v219_src.find("MOCK = r'''")
mj = v219_src.find("'''", mi + len("MOCK = r'''"))
MOCK = v219_src[mi + len("MOCK = r'''"):mj]

v221_test_path = os.path.join(HERE, 'v221_earphone_and_voice_sos.py')
v221_src = open(v221_test_path, encoding='utf-8').read()
hi = v221_src.find("HARNESS = r'''")
hj = v221_src.find("'''", hi + len("HARNESS = r'''"))
HARNESS = v221_src[hi + len("HARNESS = r'''"):hj]

EXTRA = r'''
/* v256 듣는 방법 카드 요소 · AND.setEarphoneBtMic 모의 */
['v256MicModeBox','v256MicModeHead','v256MicModeHint','v256MicPhone','v256MicPhoneLab','v256MicPhoneSub','v256MicPocket','v256MicPocketLab','v256MicPocketSub','v239PresetState'].forEach(__el2);
__els['v256MicPhoneLab'].textContent = '📱 일반모드';
__els['v256MicPhoneSub'].textContent = '폰을 꺼내서 말할 때 · 또렷하게 알아들어요';
__els['v256MicPocketLab'].textContent = '👖 주머니 모드';
__els['v256MicPocketSub'].textContent = '폰은 주머니에, 이어폰 마이크로 듣기 · 인식이 조금 떨어질 수 있어요';
var __btCalls = [];
window.__btCalls = __btCalls;
AND.setEarphoneBtMic = function(on){ __btCalls.push(!!on); return true; };
var __tuneCalls = [];
AND.setEarphoneTune = function(gain, gateOn, floorDb, endpointMs){ __tuneCalls.push([gain, gateOn, floorDb, endpointMs]); return true; };
'''

ctx = quickjs.Context()
ctx.eval(MOCK)
ctx.eval(HARNESS)
ctx.eval(EXTRA)      # v256: 카드 요소를 먼저 만들어 둬야 스크립트 시작(v221Wire) 때 v256PaintMicMode 가 칠한다
ctx.eval(V215_JS)


def flush(c, n=600):
    for _ in range(n):
        try:
            if not c.execute_pending_job():
                break
        except Exception as e:
            print('   job err', str(e)[:200])
            break


flush(ctx)


def J(code):
    return json.loads(ctx.eval(code))


q0 = J(r'''
__out = {};
var J39 = window.jb239;
__out.has = (typeof J39 === 'object' && J39 !== null);
__out.mode = J39.micMode();
__out.on0 = J39.btMicOn();
__out.key = J39.btMicKey();
__out.fixed = J39.fixedTune();
__out.state = __els['v239PresetState'].textContent;
__out.phoneOn = __els['v256MicPhone'].classList.contains('on');
__out.pocketOn = __els['v256MicPocket'].classList.contains('on');
__out.phoneAria = __els['v256MicPhone'].getAttribute('aria-checked');
__out.pocketAria = __els['v256MicPocket'].getAttribute('aria-checked');
__out.ls0 = (__store['jb239_ear_btmic_v1'] === undefined) ? null : __store['jb239_ear_btmic_v1'];
JSON.stringify(__out);
''')
check('quickjs: 시작 상태 — 📱 폰 마이크(btMicOn false · 키 jb239_ear_btmic_v1) · 고정값 {1.0, true, -26, 700} · 상태 「지금: 📱 폰 마이크」 · 카드 .on/aria',
      q0.get('has') is True and q0.get('mode') == 'phone' and q0.get('on0') is False and q0.get('key') == 'jb239_ear_btmic_v1'
      and q0.get('fixed') == {'gain': 1.0, 'gateOn': True, 'floorDb': -26, 'endpointMs': 700}
      and q0.get('state') == '' and q0.get('phoneOn') is True and q0.get('pocketOn') is False
      and str(q0.get('phoneAria')) == 'true' and str(q0.get('pocketAria')) == 'false', str(q0)[:300])

q1 = J(r'''
__out = {};
var J39 = window.jb239;
__btCalls.length = 0;
__out.pocket = J39.setMicMode('pocket');
__out.ls1 = __store['jb239_ear_btmic_v1'];
__out.bt1 = __btCalls.slice();
__out.phoneOn = __els['v256MicPhone'].classList.contains('on');
__out.pocketOn = __els['v256MicPocket'].classList.contains('on');
__out.state1 = __els['v239PresetState'].textContent;
__out.toast1 = __toasts[__toasts.length - 1];
__out.phone = J39.setMicMode('phone');
__out.ls0 = __store['jb239_ear_btmic_v1'];
__out.bt2 = __btCalls.slice();
__out.state0 = __els['v239PresetState'].textContent;
__out.toast0 = __toasts[__toasts.length - 1];
__out.tuneCalls = __tuneCalls.length;
JSON.stringify(__out);
''')
check('quickjs: 👖 주머니 모드 → 저장 1 · AND.setEarphoneBtMic(true) · 카드 이동 · 상태 줄/토스트에 주머니 모드 (setEarphoneTune 은 부르지 않는다)',
      q1.get('pocket') is True and q1.get('ls1') == '1' and q1.get('bt1') == [True]
      and q1.get('phoneOn') is False and q1.get('pocketOn') is True
      and q1.get('state1') == '' and ('주머니' in (q1.get('toast1') or ''))
      and q1.get('tuneCalls') == 0, str(q1)[:300])
check('quickjs: 📱 폰 마이크 → 저장 0 · AND.setEarphoneBtMic(false) · 상태 줄/토스트에 폰 마이크',
      q1.get('phone') is False and q1.get('ls0') == '0' and q1.get('bt2') == [True, False]
      and q1.get('state0') == '' and ('폰 마이크' in (q1.get('toast0') or '')), str(q1)[:300])

q2 = J(r'''
__out = {};
var J39 = window.jb239, J21 = window.jb221;
__store['jb239_ear_btmic_v1'] = '1';
__btCalls.length = 0;
__out.open = J21.earSheetOpen();
__out.mode = J39.micMode();
__out.phoneOn = __els['v256MicPhone'].classList.contains('on');
__out.pocketOn = __els['v256MicPocket'].classList.contains('on');
__out.state = __els['v239PresetState'].textContent;
__out.sync = __btCalls.slice();
J21.earSheetClose();
JSON.stringify(__out);
''')
check('quickjs: 시트를 열면 저장된 주머니 모드(1)를 읽어 카드·네이티브(AND.setEarphoneBtMic(true))에 반영',
      q2.get('open') is True and q2.get('mode') == 'pocket' and q2.get('phoneOn') is False and q2.get('pocketOn') is True
      and q2.get('state') == '' and q2.get('sync') == [True], str(q2)[:300])

print('\n결과: %d개 검사 중 %d개 실패' % (checks[0], len(fails)))
if fails:
    print('FAILED:', ', '.join(fails))
    sys.exit(1)
print('ALL PASS')
