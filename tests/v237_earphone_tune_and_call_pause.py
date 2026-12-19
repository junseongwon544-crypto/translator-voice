# -*- coding: utf-8 -*-
"""v237 검사 — 🎛️ 이어폰 모드 실시간 테스트 튜닝(출시 전 제거용) + 📞 전화 통화 시 자동 일시정지 → 통화 종료 후 자동 재개

 ① 버전·공지·i18n·esprima·assets
    - versionCode 248 / versionName 1.0.59 · 푸터·여행비서·appVersion 7개 국어 · 1.0.59 정확히 9군데
    - v237 공지 카드 7개 국어(비한국어 한글 0) · v236 카드보다 앞(v239 카드가 위) · §
    - v237 i18n 키 7개 국어
 ② 이어폰 설정 시트 안 🎛️ 테스트 튜닝 패널 UI
    - #v221EarSheet → #v221EarCard 안 · #v230EarCueHint 아래 · #v221EarCloseBtn 위
    - 제목 🎛️ 테스트 튜닝 (출시 전 제거용) · 마이크 증폭(1.0~3.5x · 0.1 · 기본 1.8)
    - 소음 차단 문턱(-56~-26dB · 2dB · 기본 -42) + 소음 차단 ON/OFF 토글(기본 checked)
    - 말 끝 대기 시간(700~2000ms · 100ms · 기본 1300) · ↺ 기본값 복원 버튼 · CSS
 ③ index.html JS — localStorage jb237_ear_tune_v1 · Native.setEarphoneTune · 통화 일시정지/재개 훅
 ④ MainActivity.kt — setEarphoneTune @JavascriptInterface · startListen/ setEarphoneMode 적용
    · 통화 감지(AudioManager.getMode 폴링 + AudioFocus LOSS_TRANSIENT/LOSS + 선택적 TelephonyManager)
    · pauseEarphoneForCall(deepgramSpeech.cancel·TTS 중지·워치독 금지) · 600ms 안정화 뒤 resumeEarphoneAfterCall
    · READ_PHONE_STATE 를 새로 요구하지 않는다
 ⑤ DeepgramSpeech.kt — earGain(기본 1.8) · earGateOn(기본 true) · earFloorDb(기본 -42) · earEndpointMs(기본 1300)
    · softGateOn 이 s.earphone 일 때 earGateCfg 를 따름 · gateFloorDb = earFloorCfg(절대 최소 음량)
    · 300ms 프리롤(PREROLL_FRAMES) · 600ms 행오버(GATE_HANGOVER_MS) 재사용 · endpointing 은 earEndpointCfg 우선
 ⑥ quickjs 실동작 — 기본값 · 슬라이더 저장/네이티브 전달/범위 클램프 · 기본값 복원 · 망가진 저장값
    · 시트 열면 다시 그리기 · 통화 일시정지 중 v230EarKick 차단 · 통화 종료 뒤 v221EarKick 재개

  python3 tests/v237_earphone_tune_and_call_pause.py [index.html 경로]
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
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets', 'index.html')
GRADLE = os.path.join(ROOT, 'android', 'app', 'build.gradle.kts')
GRADLE_TXT = open(GRADLE, encoding='utf-8').read() if os.path.exists(GRADLE) else ''
JAVA = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice')
MAIN_KT = open(os.path.join(JAVA, 'MainActivity.kt'), encoding='utf-8').read() if os.path.exists(os.path.join(JAVA, 'MainActivity.kt')) else ''
DG_KT = open(os.path.join(JAVA, 'DeepgramSpeech.kt'), encoding='utf-8').read() if os.path.exists(os.path.join(JAVA, 'DeepgramSpeech.kt')) else ''
MANIFEST_TXT = open(os.path.join(ROOT, 'android', 'app', 'src', 'main', 'AndroidManifest.xml'), encoding='utf-8').read()

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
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
            k += 1
            continue
        if in_blk:
            if c == '*' and n == '/':
                in_blk = False
                k += 2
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
            in_blk = True
            k += 2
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
    i = src.find('function ' + name + '(')
    return brace_from(src, i) if i >= 0 else ''


def nocomment(s):
    s = re.sub(r'/\*.*?\*/', '', s, flags=re.S)
    s = re.sub(r'(?m)//.*$', '', s)
    return s


# ======================================================================
print('\n[① 버전 · 공지 · i18n · esprima · assets]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 259', vc is not None and int(vc.group(1)) == 259, vc.group(1) if vc else '')
check('gradle versionName 1.0.59', vn is not None and vn.group(1) == '1.0.59', vn.group(1) if vn else '')
check('푸터 1.0.59', '<div class="footver">June bee Version 1.0.59</div>' in html)
check('여행비서 버전 표기 1.0.59', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.59<', html) is not None)
check('appVersion 7개 국어 = 1.0.59 · 1.0.59 정확히 9군데',
      re.search(r"appVersion:\{ko:'June bee Version 1\.0\.59'[^}]*es:'June bee Version 1\.0\.59'\}", html) is not None
      and html.count('1.0.59') == 9, str(html.count('1.0.59')))
cards = re.findall(r'✨ June bee v237 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v237 공지 카드 7개 국어 · 비한국어 6장 한글 0건', len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)],
      str(len(cards)))
check('v237 공지가 v236 카드보다 앞 · 7개 국어 (v239 카드가 그 위에 붙는다)',
      html.find('✨ June bee v237 ') < html.find('✨ June bee v236 ')
      and html.count('✨ June bee v237 ') == 7
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v259 " % lg) in html for lg in LANGS))
check('v237 공지 한국어 — 테스트 튜닝 · 마이크 증폭 · 소음 차단 · 말 끝 대기 · 기본값 복원 · 전화 일시정지 · 자동 재개',
      len(cards) == 7 and all(k in cards[0] for k in ['테스트 튜닝', '마이크 증폭', '소음 차단', '말 끝 대기', '기본값 복원', '전화', '일시', '재개']),
      (cards[0][:100] if cards else ''))

I18N = cut('  var V215_I18N = {', '\n  };', html)
new_keys = ['v256MicModeHead', 'v256MicModeHint', 'v256MicPhone', 'v256MicPhoneSub', 'v256MicPocket', 'v256MicPocketSub', 'v256MicNowPhone', 'v256MicNowPocket', 'v256PocketOnToast', 'v256PocketOffToast']
bad_i18n = []
i18n_vals = {}
for k in new_keys:
    m = re.search(r'\n    %s:\{([^\n]*)\},?[ \t]*\n' % re.escape(k), I18N)
    if not m:
        bad_i18n.append(k + ':missing')
        continue
    body = m.group(1)
    d = {}
    for lg in LANGS:
        mm = re.search(r"(?:^|[,{ ])%s:'((?:[^'\\]|\\.)*)'" % lg, body)
        if not mm or not mm.group(1).strip():
            bad_i18n.append(k + ':' + lg)
        elif lg != 'ko' and HANGUL.search(mm.group(1)):
            bad_i18n.append(k + ':' + lg + ':hangul')
        else:
            d[lg] = mm.group(1).replace("\\'", "'")
    i18n_vals[k] = d
check('v237 i18n %d개 키 × 7개 국어 (비한국어 한글 0)' % len(new_keys), not bad_i18n, str(bad_i18n[:4]))
check('v256 문구 — 🎙️ 듣는 방법 · 📱 폰 마이크 · 👖 주머니 모드 · 한 줄 설명은 인식 표현(음질 표현 X) · 「지금:」 상태 줄',
      i18n_vals.get('v256MicModeHead', {}).get('ko') == '🎙️ 듣는 방법'
      and i18n_vals.get('v256MicPhone', {}).get('ko') == '📱 폰 마이크'
      and i18n_vals.get('v256MicPocket', {}).get('ko') == '👖 주머니 모드'
      and i18n_vals.get('v256MicPhoneSub', {}).get('ko') == '폰을 꺼내서 말할 때 · 또렷하게 알아들어요'
      and i18n_vals.get('v256MicPocketSub', {}).get('ko') == '폰은 주머니에, 이어폰 마이크로 듣기 · 인식이 조금 떨어질 수 있어요'
      and '음질' not in (i18n_vals.get('v256MicPhoneSub', {}).get('ko', '') + i18n_vals.get('v256MicPocketSub', {}).get('ko', ''))
      and i18n_vals.get('v256MicNowPhone', {}).get('ko', '').startswith('지금:'))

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
print('\n[② v256 🎙️ 듣는 방법 카드 — 테스트 튜닝 패널 제거 · 📱 폰 마이크 / 👖 주머니 모드]')
# ======================================================================
sheet = cut('<div id="v221EarSheet" hidden>', '<!-- ==== v163', html)
check('v237 테스트 튜닝 패널 제거 — #v237TuneBox·#v237Gain·#v237FloorDb·#v237GateChk·#v237Endpoint·#v237TuneReset · v237 i18n 키 없음',
      all(x not in html for x in ['id="v237TuneBox"', 'id="v237Gain"', 'id="v237FloorDb"', 'id="v237GateChk"', 'id="v237Endpoint"', 'id="v237TuneReset"',
                                   'v237TuneTitle', 'v237TuneHint', 'v237GainLab', 'v237FloorLab', 'v237GateLab', 'v237EndpointLab', 'v237Reset', 'v237ResetDone']))
check('v239 감도 프리셋 4버튼 · 이어폰 마이크 체크박스 · v254 자동 증폭 토글도 제거 (카드 두 장으로 합침)',
      all(x not in html for x in ['id="v239PresetBox"', 'id="v239BtnNormal"', 'id="v239BtnPocket"', 'id="v239BtnNoisy"', 'id="v239BtnAuto"',
                                   'id="v239BtMicChk"', 'id="v254ScoAgcChk"', 'V239_EAR_PRESETS', 'V254_LS_SCO_AGC_OFF']))
check('#v256MicModeBox — #v228EarSupportNote 바로 아래 · #v243BattBox 보다 앞 · 제목 🎙️ 듣는 방법 · 안내 · 상태 줄 #v239PresetState',
      all(x in sheet for x in ['id="v256MicModeBox"', 'id="v256MicModeHead"', 'id="v256MicModeHint"', 'id="v239PresetState"'])
      and sheet.find('id="v228EarSupportNote"') < sheet.find('id="v256MicModeBox"') < sheet.find('id="v243BattBox"')
      and '🎙️ 듣는 방법' in sheet and '지금: 📱 폰 마이크' in sheet)
check('두 카드 — 📱 폰 마이크(#v256MicPhone · .on · aria-checked true) / 👖 주머니 모드(#v256MicPocket) · 한 줄 설명은 인식 표현(음질 표현 X)',
      'class="v256micmode on" id="v256MicPhone" role="radio" aria-checked="true"' in sheet
      and 'class="v256micmode" id="v256MicPocket" role="radio" aria-checked="false"' in sheet
      and '📱 폰 마이크' in sheet and '폰을 꺼내서 말할 때 · 또렷하게 알아들어요' in sheet
      and '👖 주머니 모드' in sheet and '폰은 주머니에, 이어폰 마이크로 듣기 · 인식이 조금 떨어질 수 있어요' in sheet
      and '음질' not in cut('id="v256MicModeBox"', 'id="v243BattBox"'))
check('i18n v256 듣는 방법 키 7개 국어 (비한국어 한글 0) — v256MicModeHead · Hint · Phone · PhoneSub · Pocket · PocketSub · NowPhone · NowPocket · PocketOnToast · PocketOffToast',
      all(('%s:{' % k) in html for k in ['v256MicModeHead', 'v256MicModeHint', 'v256MicPhone', 'v256MicPhoneSub', 'v256MicPocket', 'v256MicPocketSub',
                                           'v256MicNowPhone', 'v256MicNowPocket', 'v256PocketOnToast', 'v256PocketOffToast'])
      and all(len(re.findall(r"(?:^|\n    )%s:\{[^\n]*\}" % k, html)) == 1 for k in ['v256MicPhone', 'v256MicPocket', 'v256MicPhoneSub', 'v256MicPocketSub'])
      and all((not HANGUL.search(re.search(r"%s:\{[^\n]*?%s:'([^']*)'" % (k, lg), html).group(1)))
              for k in ['v256MicPhone', 'v256MicPocket', 'v256MicPhoneSub', 'v256MicPocketSub', 'v256MicNowPhone', 'v256MicNowPocket', 'v256PocketOnToast', 'v256PocketOffToast']
              for lg in ['en', 'ja', 'zh', 'th', 'vi', 'es']))
css256 = cut('/* ==== v256 🎙️ 듣는 방법', '#v242MicLevel{')
check('CSS — .v256micmode (카드 두 장) · .v256micmode.on 강조 · #v256MicModeBox · #v239PresetState 유지',
      all(x in html for x in ['.v256micmode{', '.v256micmode.on{', '#v256MicModeBox{', '#v239PresetState{']))

# ======================================================================
print('\n[③ index.html JS — 저장·네이티브 전달·통화 일시정지 훅]')
# ======================================================================
check('v256 고정값 — V256_FIXED_TUNE = { gain: 1.0, gateOn: true, floorDb: -26, endpointMs: 700 } · v256FixedTune() · localStorage jb237_ear_tune_v1 제거 (값은 고정)',
      "var V256_FIXED_TUNE = { gain: 1.0, gateOn: true, floorDb: -26, endpointMs: 700 };" in html
      and 'function v256FixedTune(){' in html
      and 'jb237_ear_tune_v1' not in html and 'V237_LS_EAR_TUNE' not in html)
check('v256 함수 모음 — v256MicMode · v256PaintMicMode · v256SetMicMode · v256OnMicPhone · v256OnMicPocket · v239BtMicOn · v239SetBtMic · v239SyncNativeBtMic · v239PaintBtMic · v256FixedTune',
      all(('function ' + f + '(') in html for f in [
          'v256FixedTune', 'v239BtMicOn', 'v256MicMode', 'v239SyncNativeBtMic', 'v256PaintMicMode', 'v239PaintBtMic', 'v239SetBtMic',
          'v256SetMicMode', 'v256OnMicPhone', 'v256OnMicPocket', 'v237EarCallPause', 'v237EarCallResume']))
check('v256PaintMicMode — 📱/👖 카드 .on·aria-checked · 라벨 6개(v256Mic*) · 상태 줄 #v239PresetState (v256MicNowPhone/NowPocket)',
      "v215El('v256MicPhone')" in func_src(html, 'v256PaintMicMode') and "v215El('v256MicPocket')" in func_src(html, 'v256PaintMicMode')
      and "aria-checked" in func_src(html, 'v256PaintMicMode') and "v221SetTx('v239PresetState'" in func_src(html, 'v256PaintMicMode')
      and "'v256MicPhoneSub'" in func_src(html, 'v256PaintMicMode') and "'v256MicPocketSub'" in func_src(html, 'v256PaintMicMode'))
check('v239SetBtMic — localStorage jb239_ear_btmic_v1 (1/0) · v239SyncNativeBtMic · v256PaintMicMode · 토스트 · JS 는 AND.setEarphoneTune 을 부르지 않는다 (폰 마이크 기본값 보존 · SCO 고정값은 Kotlin)',
      "v221LsSet(V239_LS_EAR_BTMIC, on ? '1' : '0')" in func_src(html, 'v239SetBtMic')
      and 'v239SyncNativeBtMic(on);' in func_src(html, 'v239SetBtMic')
      and 'v256PaintMicMode();' in func_src(html, 'v239SetBtMic')
      and "'v256PocketOnToast'" in func_src(html, 'v239SetBtMic') and "'v256PocketOffToast'" in func_src(html, 'v239SetBtMic')
      and 'setEarphoneTune' not in func_src(html, 'v256FixedTune') and 'setEarphoneTune' not in func_src(html, 'v239SetBtMic')
      and 'setEarphoneTune' not in func_src(html, 'v256PaintMicMode'))
check('Native.setEarphoneTune 래퍼 — B.setEarphoneTune(Number(gain), !!gateOn, Number(floorDb), Math.round(Number(endpointMs))) (기존 그대로)',
      'Native.setEarphoneTune = function(gain, gateOn, floorDb, endpointMs)' in html
      and 'B.setEarphoneTune(Number(gain), !!gateOn, Number(floorDb), Math.round(Number(endpointMs)))' in html)
check("v221Wire — on('v256MicPhone','click',v256OnMicPhone) · on('v256MicPocket','click',v256OnMicPocket) · v237 슬라이더 배선 없음",
      "on('v256MicPhone', 'click', v256OnMicPhone);" in html and "on('v256MicPocket', 'click', v256OnMicPocket);" in html
      and "on('v237Gain'" not in html and "on('v239BtnNormal'" not in html and "on('v254ScoAgcChk'" not in html)
check('v221EarSheetOpen → v256PaintMicMode()+v239SyncNativeBtMic() · v221Wire 시작 시에도 같은 초기 반영 · v221EarStart 에서 v237SyncNativeTune 제거',
      'try{ v256PaintMicMode(); v239SyncNativeBtMic(); }catch(eB239)' in func_src(html, 'v221EarSheetOpen')
      and 'try{ v256PaintMicMode(); v239SyncNativeBtMic(); }catch(eB239w){}' in html
      and 'v237SyncNativeTune' not in html)
check('통화 중 재듣기 차단 — v221EarKick · v221EarListen · v230EarKick 모두 v237EarPausedByCall 이면 멈춘다',
      'if(v237EarPausedByCall) return false;' in func_src(html, 'v221EarKick')
      and 'v221EarRecog || v237EarPausedByCall) return false;' in func_src(html, 'v221EarListen')
      and 'v221EarRecog || v237EarPausedByCall) return false;' in func_src(html, 'v230EarKick'))
check('window.jb237EarCallPause = v237EarCallPause · window.jb237EarCallResume = v237EarCallResume · window.jb237 내보내기',
      'window.jb237EarCallPause = v237EarCallPause;' in html and 'window.jb237EarCallResume = v237EarCallResume;' in html
      and 'window.jb237 = {' in html and 'callPause:v237EarCallPause, callResume:v237EarCallResume' in html)
cp_src = func_src(html, 'v237EarCallPause')
cr_src = func_src(html, 'v237EarCallResume')
check('v237EarCallPause — 플래그 true + 타이머·인식기 정리 · v237EarCallResume — 플래그 false + v221EarOn 이면 v221EarKick(120)',
      'v237EarPausedByCall = true' in cp_src and 'v221EarStopTimers()' in cp_src and 'v221EarStopRecog()' in cp_src
      and 'v237EarPausedByCall = false' in cr_src and 'if(v221EarOn) v221EarKick(120)' in cr_src)

# ======================================================================
print('\n[④ MainActivity.kt — setEarphoneTune · 통화 일시정지/재개]')
# ======================================================================
check('@JavascriptInterface fun setEarphoneTune(gain: Double, gateOn: Boolean, floorDb: Double, endpointMs: Int): Boolean',
      'fun setEarphoneTune(gain: Double, gateOn: Boolean, floorDb: Double, endpointMs: Int): Boolean' in MAIN_KT)
tune_block = cut('fun setEarphoneTune(gain: Double', 'fun isEarphoneMode()', MAIN_KT)
check('setEarphoneTune — gain 1.0~3.5 · floorDb -56~-26 · endpointMs 700~2000 로 잘라 저장 + deepgramSpeech.setEarphoneTune 전달',
      'gain.coerceIn(1.0, 3.5)' in tune_block and 'floorDb.coerceIn(-56.0, -26.0)' in tune_block
      and 'endpointMs.coerceIn(700, 2000)' in tune_block and 'deepgramSpeech?.setEarphoneTune(earTuneGain, earTuneGateOn, earTuneFloorDb, earTuneEndpointMs)' in tune_block)
check('기본 튜닝 필드 — earTuneGain 1.8 · earTuneGateOn true · earTuneFloorDb -42.0 · earTuneEndpointMs 1300',
      'private var earTuneGain = 1.8' in MAIN_KT and 'private var earTuneGateOn = true' in MAIN_KT
      and 'private var earTuneFloorDb = -42.0' in MAIN_KT and 'private var earTuneEndpointMs = 1300' in MAIN_KT)
setear = cut('fun setEarphoneMode(on: Boolean, optsJson: String)', 'fun setEarphoneLangs(', MAIN_KT)
check('setEarphoneMode — ds.setEarphoneTune 적용 · 켜면 startEarphoneCallWatch() · 끄면 stopEarphoneCallWatch() · 일시정지 초기화',
      'ds.setEarphoneTune(earTuneGain, earTuneGateOn, earTuneFloorDb, earTuneEndpointMs)' in setear
      and 'if (on) startEarphoneCallWatch() else stopEarphoneCallWatch()' in setear and 'earphonePausedByCall = false' in setear)
sd = cut('private fun startDeepgram(gen: Int, langTag: String)', 'ds.start(key, langTag', MAIN_KT)
check('startDeepgram — startListen 때마다 현재 튜닝값 ds.setEarphoneTune(...) 다시 적용',
      'ds.setEarphoneTune(earTuneGain, earTuneGateOn, earTuneFloorDb, earTuneEndpointMs)' in sd)
check('통화 감지 상수 — EARPHONE_CALL_POLL_MS 500L · EARPHONE_CALL_RESUME_SETTLE_MS 600L · 폴링 Runnable',
      'const val EARPHONE_CALL_POLL_MS = 500L' in MAIN_KT and 'const val EARPHONE_CALL_RESUME_SETTLE_MS = 600L' in MAIN_KT
      and 'private val earCallWatchRunnable = object : Runnable' in MAIN_KT)
check('isCallActiveNow — AudioManager.getMode() MODE_IN_CALL · MODE_IN_COMMUNICATION · MODE_RINGTONE + TelephonyManager RINGING/OFFHOOK(권한 있을 때만)',
      all(s in MAIN_KT for s in ['MODE_IN_CALL', 'MODE_IN_COMMUNICATION', 'MODE_RINGTONE',
                                 'TelephonyManager.CALL_STATE_RINGING', 'TelephonyManager.CALL_STATE_OFFHOOK',
                                 'Manifest.permission.READ_PHONE_STATE']) is True
      and 'mode == AudioManager.MODE_IN_CALL' in MAIN_KT
      and 'checkSelfPermission(Manifest.permission.READ_PHONE_STATE) == PackageManager.PERMISSION_GRANTED' in MAIN_KT)
check('READ_PHONE_STATE 를 새로 요구하지 않는다 — requestPermissions 에 READ_PHONE_STATE 없음 · 매니페스트 권한 선언 없음',
      'requestPermissions(arrayOf(Manifest.permission.READ_PHONE_STATE' not in MAIN_KT and 'READ_PHONE_STATE' not in MANIFEST_TXT
      and 'READ_PHONE_STATE' not in cut('private fun requestAudioFocus', 'private fun abandonDuckFocus', MAIN_KT))
fl = cut('private val focusListener', 'companion object', MAIN_KT)
check('AudioFocusChangeListener — AUDIOFOCUS_LOSS_TRANSIENT · AUDIOFOCUS_LOSS 에서 이어폰 모드면 pauseEarphoneForCall',
      'AUDIOFOCUS_LOSS_TRANSIENT' in fl and 'pauseEarphoneForCall(' in fl)
pz = cut('private fun pauseEarphoneForCall(', 'private fun resumeEarphoneAfterCall', MAIN_KT)
check('pauseEarphoneForCall — earphonePausedByCall=true · 워치독 취소 · TTS/스테레오 중지 · deepgramSpeech?.cancel() · speech?.cancel() · window.jb237EarCallPause',
      'earphonePausedByCall = true' in pz and 'cancelEarphoneWatchdog()' in pz and 'tts?.stop()' in pz
      and 'stopStereoPlayback()' in pz and 'deepgramSpeech?.cancel()' in pz and 'window.jb237EarCallPause' in pz)
rs = cut('private fun resumeEarphoneAfterCall(', 'private fun playEarCue', MAIN_KT)
if 'private fun resumeEarphoneAfterCall(' not in MAIN_KT:
    rs = cut('private fun resumeEarphoneAfterCall(', 'private fun ', MAIN_KT) + 'private fun '
check('resumeEarphoneAfterCall — earphonePausedByCall=false · window.jb237EarCallResume · scheduleEarphoneWatchdog("callResumed")',
      'earphonePausedByCall = false' in rs and 'window.jb237EarCallResume' in rs and 'scheduleEarphoneWatchdog("callResumed")' in rs)
check('워치독 — 통화 중(earphonePausedByCall)이면 예약도 깨우기도 하지 않는다',
      'if (!earphoneMode || earphonePausedByCall) return' in MAIN_KT and 'if (earphonePausedByCall) return@postDelayed' in MAIN_KT)
check('startListening 브리지 · beginListen — 통화 중에는 이어폰 모드 듣기를 열지 않는다',
      'if (earphoneMode && earphonePausedByCall) {' in MAIN_KT
      and 'if (earphoneMode && earphonePausedByCall) return' in MAIN_KT)
check('onDestroy — stopEarphoneCallWatch() · earphonePausedByCall = false',
      'stopEarphoneCallWatch()' in cut('override fun onDestroy()', 'fun finishFileChooser', MAIN_KT)
      and 'earphonePausedByCall = false' in cut('override fun onDestroy()', 'fun finishFileChooser', MAIN_KT))
check('resumeEarphoneAfterCall — 600ms 안정화(earCallStableSince) 뒤 호출 · calling 이면 리셋',
      'if (now - earCallStableSince >= EARPHONE_CALL_RESUME_SETTLE_MS)' in MAIN_KT
      and 'earCallStableSince = 0L' in MAIN_KT and 'resumeEarphoneAfterCall("call-ended")' in MAIN_KT)

# ======================================================================
print('\n[⑤ DeepgramSpeech.kt — earGain · earGateOn · earFloorDb · earEndpointMs]')
# ======================================================================
check('기본값 상수 — EAR_GAIN_DEFAULT 1.8f(1.0~3.5) · EAR_FLOOR_DB_DEFAULT -42.0(-56~-26) · EAR_ENDPOINT_DEFAULT_MS 1300(700~2000)',
      'private const val EAR_GAIN_DEFAULT = 1.8f' in DG_KT and 'private const val EAR_GAIN_MIN = 1.0f' in DG_KT
      and 'private const val EAR_GAIN_MAX = 3.5f' in DG_KT and 'private const val EAR_FLOOR_DB_DEFAULT = -42.0' in DG_KT
      and 'private const val EAR_FLOOR_DB_MIN = -56.0' in DG_KT and 'private const val EAR_FLOOR_DB_MAX = -26.0' in DG_KT
      and 'private const val EAR_ENDPOINT_DEFAULT_MS = 1300' in DG_KT and 'private const val EAR_ENDPOINT_MIN_MS = 700' in DG_KT
      and 'private const val EAR_ENDPOINT_MAX_MS = 2000' in DG_KT)
check('하드코딩 EAR_BT_GAIN 삭제 · 세션 필드 earGain·earGateOn·earFloorDb·earEndpointMs (@Volatile)',
      'EAR_BT_GAIN' not in DG_KT
      and '@Volatile private var earGain = EAR_GAIN_DEFAULT' in DG_KT
      and '@Volatile private var earGateOn = true' in DG_KT
      and '@Volatile private var earFloorDb = EAR_FLOOR_DB_DEFAULT' in DG_KT
      and '@Volatile private var earEndpointMs = EAR_ENDPOINT_DEFAULT_MS' in DG_KT)
check('fun setEarphoneTune(gain: Double, gateOn: Boolean, floorDb: Double, endpointMs: Int) — 범위 클램프 저장',
      'fun setEarphoneTune(gain: Double, gateOn: Boolean, floorDb: Double, endpointMs: Int)' in DG_KT
      and 'gain.toFloat().coerceIn(EAR_GAIN_MIN, EAR_GAIN_MAX)' in DG_KT
      and 'floorDb.coerceIn(EAR_FLOOR_DB_MIN, EAR_FLOOR_DB_MAX)' in DG_KT
      and 'endpointMs.coerceIn(EAR_ENDPOINT_MIN_MS, EAR_ENDPOINT_MAX_MS)' in DG_KT)
check('듣기 턴 스냅샷 — v256: 폰 마이크(기본)는 기존 값 그대로 · 이어폰 마이크(SCO = scoPocket = btInput)는 고정값 1.0x(최소 2.4배)·-26dB·700ms·게이트 ON',
      'val scoPocket = btInput' in DG_KT
      and 'val earGainCfg = if (scoPocket) maxOf(SCO_FIXED_GAIN, SCO_GAIN_MIN) else earGain' in DG_KT
      and 'val earGateCfg = if (scoPocket) true else earGateOn' in DG_KT
      and 'val earFloorCfg = if (scoPocket) SCO_FIXED_FLOOR_DB else earFloorDb' in DG_KT
      and 'val earEndpointCfg = if (scoPocket) SCO_FIXED_ENDPOINT_MS.toLong() else earEndpointMs.toLong()' in DG_KT)
check('v256 SCO 고정 상수 — SCO_FIXED_GAIN 1.0f · SCO_FIXED_FLOOR_DB -26.0 · SCO_FIXED_ENDPOINT_MS 700 · 폰 마이크 기본 상수는 기존 그대로(1.8f / -42.0 / 1300)',
      'private const val SCO_FIXED_GAIN = 1.0f' in DG_KT and 'private const val SCO_FIXED_FLOOR_DB = -26.0' in DG_KT
      and 'private const val SCO_FIXED_ENDPOINT_MS = 700' in DG_KT
      and 'private const val EAR_GAIN_DEFAULT = 1.8f' in DG_KT and 'private const val EAR_FLOOR_DB_DEFAULT = -42.0' in DG_KT
      and 'private const val EAR_ENDPOINT_DEFAULT_MS = 1300' in DG_KT)
check('이어폰 게인 — if (s.earphone) applyBluetoothGain(copy, earGainCfg) else if (btTuned) applyBluetoothGain(copy, BT_GAIN)',
      'if (s.earphone) applyBluetoothGain(copy, earGainCfg)' in DG_KT
      and 'else if (btTuned) applyBluetoothGain(copy, BT_GAIN)' in DG_KT
      and 'if (btTuned) applyBluetoothGain(copy, if (s.earphone)' not in DG_KT)
check('소프트 게이트 — 이어폰 모드도 earGateCfg 로 켜고 끈다: val softGateOn = if (s.earphone) earGateCfg else NOISE_GATE_ENABLED',
      'val softGateOn = if (s.earphone) earGateCfg else NOISE_GATE_ENABLED' in DG_KT
      and 'NOISE_GATE_ENABLED && !s.earphone' not in DG_KT)
check('이어폰 소음 차단 문턱 — gateFloorDb = if (s.earphone) earFloorCfg else maxOf(noiseDb + NOISE_GATE_MARGIN_DB, NORMAL_FLOOR_DB)',
      'val gateFloorDb = if (s.earphone) earFloorCfg' in DG_KT
      and 'else maxOf(noiseDb + NOISE_GATE_MARGIN_DB, NORMAL_FLOOR_DB)' in DG_KT
      and 'val loudNow = db > gateFloorDb' in DG_KT)
check('프리롤 300ms(PREROLL_FRAMES 15) · 행오버 600ms(GATE_HANGOVER_MS) 그대로 게이트 경로에서 재사용',
      'private const val PREROLL_FRAMES = 15' in DG_KT and 'while (preRoll.size >= PREROLL_FRAMES) preRoll.removeFirst()' in DG_KT
      and 'private const val GATE_HANGOVER_MS = 600L' in DG_KT and 'if (loudNow) gateHoldUntilMs = elapsedMs + GATE_HANGOVER_MS' in DG_KT)
ep = cut('val endpointingMs = if (s.earphone)', 'val streams = dgLangs.map', DG_KT)
check('이어폰 endpointing — earEndpointCfg.coerceIn(EAR_ENDPOINT_MIN_MS, EAR_ENDPOINT_MAX_MS) 우선 (700~2000ms) · 일반은 종전 그대로',
      'earEndpointCfg.coerceIn(EAR_ENDPOINT_MIN_MS.toLong(), EAR_ENDPOINT_MAX_MS.toLong())' in ep
      and 's.silenceMs.coerceIn(NORMAL_MIN_ENDPOINTING_MS, MAX_ENDPOINTING_MS)' in ep
      and 'val silenceBreakMs = if (s.earphone) endpointingMs\n            else if (s.keepMode) endpointingMs\n            else maxOf(s.silenceMs, NORMAL_MIN_ENDPOINTING_MS)' in DG_KT)

# ======================================================================
print('\n[⑥ quickjs — 기본값 · 슬라이더 저장/전달/클램프 · 복원 · 통화 일시정지/재개]')
# ======================================================================
_s = html.find('/* ==== v215 🪭 부드러운 부채꼴 퀵 메뉴 · 🌤️ 날씨/🆘 SOS 퀵 메뉴 · 비상 연락처 · 라이브 HUD')
_e = html.find('/* ==== /v215 ==== */', _s)
V215_JS = html[_s:_e]
check('v215~v237 JS 블록 추출', len(V215_JS) > 100000 and 'function v237EarCallPause' in V215_JS, str(len(V215_JS)))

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
/* v256 듣는 방법 카드 요소 · AND.setEarphoneBtMic 모의 · AND.setEarphoneTune 기록 */
['v256MicModeBox','v256MicModeHead','v256MicModeHint','v256MicPhone','v256MicPhoneLab','v256MicPhoneSub','v256MicPocket','v256MicPocketLab','v256MicPocketSub','v239PresetState'].forEach(__el2);
__els['v256MicPhoneLab'].textContent = '📱 폰 마이크';
__els['v256MicPhoneSub'].textContent = '폰을 꺼내서 말할 때 · 또렷하게 알아들어요';
__els['v256MicPocketLab'].textContent = '👖 주머니 모드';
__els['v256MicPocketSub'].textContent = '폰은 주머니에, 이어음 마이크로 듣기 · 인식이 조금 떨어질 수 있어요';
var __tuneCalls = [];
window.__tuneCalls = __tuneCalls;
AND.setEarphoneTune = function(gain, gateOn, floorDb, endpointMs){ __tuneCalls.push([gain, gateOn, floorDb, endpointMs]); return true; };
var __btMicCalls = [];
window.__btMicCalls = __btMicCalls;
AND.setEarphoneBtMic = function(on){ __btMicCalls.push(!!on); return true; };
'''

ctx = quickjs.Context()
ctx.eval(MOCK)
ctx.eval(HARNESS)
ctx.eval(EXTRA)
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


def _keep(text):
    return text

q0 = J(r'''
__out = {};
var J37 = window.jb237, J39 = window.jb239;
__out.has37 = (typeof J37 === 'object' && J37 !== null);
__out.has39 = (typeof J39 === 'object' && J39 !== null);
__out.mode0 = J39.micMode();
__out.bt0 = J39.btMicOn();
__out.fixed = J39.fixedTune();
__out.fixedConst = J39.fixed;
__out.state = __els['v239PresetState'].textContent;
__out.phoneOn = __els['v256MicPhone'].classList.contains('on');
__out.pocketOn = __els['v256MicPocket'].classList.contains('on');
__out.phoneAria = __els['v256MicPhone'].getAttribute ? __els['v256MicPhone'].getAttribute('aria-checked') : null;
__out.pocketAria = __els['v256MicPocket'].getAttribute ? __els['v256MicPocket'].getAttribute('aria-checked') : null;
__out.tuneCalls0 = __tuneCalls.slice();
__out.hasPauseHook = (typeof window.jb237EarCallPause === 'function');
__out.hasResumeHook = (typeof window.jb237EarCallResume === 'function');
JSON.stringify(__out);
''')
check('quickjs: 초기 — 기본은 📱 폰 마이크(btMicOff) · 고정값 {1.0, true, -26, 700} · 상태 줄 「지금: 📱 폰 마이크」 · 카드 .on/aria',
      q0.get('has37') is True and q0.get('has39') is True and q0.get('mode0') == 'phone' and q0.get('bt0') is False
      and q0.get('fixed') == {'gain': 1.0, 'gateOn': True, 'floorDb': -26, 'endpointMs': 700}
      and q0.get('fixedConst') == {'gain': 1.0, 'gateOn': True, 'floorDb': -26, 'endpointMs': 700}
      and q0.get('state') == '지금: 📱 폰 마이크' and q0.get('phoneOn') is True and q0.get('pocketOn') is False
      and q0.get('hasPauseHook') is True and q0.get('hasResumeHook') is True, str(q0)[:300])
check('quickjs: 시작 시 JS 는 AND.setEarphoneTune 을 부르지 않는다 (폰 마이크 기본값 1.8/-42/1300 은 Kotlin 기본값)',
      len(q0.get('tuneCalls0') or []) == 0, str(q0.get('tuneCalls0')))

q1 = J(r'''
__out = {};
var J39 = window.jb239;
__btMicCalls.length = 0;
__out.p = J39.setMicMode('pocket');
__out.ls1 = __store['jb239_ear_btmic_v1'];
__out.mode1 = J39.micMode();
__out.btc = __btMicCalls.slice();
__out.phoneOn1 = __els['v256MicPhone'].classList.contains('on');
__out.pocketOn1 = __els['v256MicPocket'].classList.contains('on');
__out.state1 = __els['v239PresetState'].textContent;
__out.toast1 = __toasts[__toasts.length - 1];
__out.tuneCalls1 = __tuneCalls.slice();
__out.ph = J39.setMicMode('phone');
__out.ls0 = __store['jb239_ear_btmic_v1'];
__out.mode0 = J39.micMode();
__out.btc2 = __btMicCalls.slice();
__out.state0 = __els['v239PresetState'].textContent;
__out.toast0 = __toasts[__toasts.length - 1];
JSON.stringify(__out);
''')
check('quickjs: 👖 주머니 모드 선택 — 저장 1 · AND.setEarphoneBtMic(true) · 카드 .on 이동 · 상태 줄/토스트 주머니 모드 · setEarphoneTune 호출 없음',
      q1.get('p') is True and q1.get('ls1') == '1' and q1.get('mode1') == 'pocket' and q1.get('btc') == [True]
      and q1.get('phoneOn1') is False and q1.get('pocketOn1') is True
      and ('주머니' in (q1.get('state1') or '')) and ('주머니' in (q1.get('toast1') or ''))
      and len(q1.get('tuneCalls1') or []) == 0, str(q1)[:300])
check('quickjs: 📱 폰 마이크 선택 — 저장 0 · AND.setEarphoneBtMic(false) · 상태 줄/토스트 폰 마이크',
      q1.get('ph') is False and q1.get('ls0') == '0' and q1.get('mode0') == 'phone' and q1.get('btc2') == [True, False]
      and ('폰 마이크' in (q1.get('state0') or '')) and ('폰 마이크' in (q1.get('toast0') or '')), str(q1)[:300])

q2 = J(r'''
__out = {};
var J21 = window.jb221, J39 = window.jb239;
__store['jb239_ear_btmic_v1'] = '1';
__btMicCalls.length = 0;
__out.open = J21.earSheetOpen();
__out.sheetShown = (__els['v221EarSheet'].hidden === false);
__out.mode = J39.micMode();
__out.phoneOn = __els['v256MicPhone'].classList.contains('on');
__out.pocketOn = __els['v256MicPocket'].classList.contains('on');
__out.sync = __btMicCalls.slice();
J21.earSheetClose();
JSON.stringify(__out);
''')
check('quickjs: 시트를 열면 저장된 주머니 모드(jb239_ear_btmic_v1=1)를 읽어 카드·네이티브(AND.setEarphoneBtMic(true))에 반영',
      q2.get('open') is True and q2.get('sheetShown') is True and q2.get('mode') == 'pocket'
      and q2.get('phoneOn') is False and q2.get('pocketOn') is True and q2.get('sync') == [True], str(q2)[:300])

q3 = J(r'''
__out = {};
var J37 = window.jb237, J21 = window.jb221, J30 = window.jb230;
sl = 'ko'; tl = 'en';
__srInsts.length = 0;
J21.earStart();
__runTimers(0, 100);
__out.sr0 = __srInsts.length;
__out.paused0 = J37.pausedByCall();
__out.cp = J37.callPause();
__out.paused1 = J37.pausedByCall();
__out.kick30 = J30.earKick();
__out.kick21 = (typeof J21.earKick === 'function') ? J21.earKick(10) : 'n/a';
__runTimers(0, 2000);
__out.srAfterPause = __srInsts.length;
__out.firstAborted = __srInsts.length ? __srInsts[0].aborted : null;
__out.cr = J37.callResume();
__out.paused2 = J37.pausedByCall();
__runTimers(0, 300);
__out.srAfterResume = __srInsts.length;
__out.lastStarted = __srInsts.length ? __srInsts[__srInsts.length - 1].started : null;
__out.earOn = J21.earOn();
J21.earStop();
JSON.stringify(__out);
''')
flush(ctx)
check('quickjs: 통화 일시정지 — callPause 로 paused=true · v230EarKick false · 듣던 SR 중단(aborted) · 2초 지나도 새 듣기 없음',
      q3.get('sr0') == 1 and q3.get('paused0') is False and q3.get('cp') is True and q3.get('paused1') is True
      and q3.get('kick30') is False and q3.get('srAfterPause') == 1 and q3.get('firstAborted') is True,
      str(q3)[:260])
check('quickjs: 통화 종료 후 재개 — callResume 로 paused=false · 120ms 뒤 다음 듣기(v221EarKick) 새 SR 로 시작',
      q3.get('cr') is True and q3.get('paused2') is False and q3.get('srAfterResume') == 2 and q3.get('lastStarted') is True,
      str([q3.get('cr'), q3.get('paused2'), q3.get('srAfterResume')]))

# v237: 이어폰 모드 꺼져 있으면 resume 은 아무 것도 하지 않는다
q4 = J(r'''
__out = {};
var J37 = window.jb237;
__out.crOff = J37.callResume();
__out.cpOff = J37.callPause();
__out.pausedAfter = J37.pausedByCall();
J37.callResume();
__out.pausedEnd = J37.pausedByCall();
JSON.stringify(__out);
''')
check('quickjs: 통화 훅은 이어폰 모드 상태와 무관하게 플래그만 안전하게 정리 (callPause 후 callResume → false)',
      q4.get('cpOff') is True and q4.get('pausedAfter') is True and q4.get('pausedEnd') is False, str(q4))

print('\n결과: %d개 검사 중 %d개 실패' % (checks[0], len(fails)))
if fails:
    print('FAILED:', ', '.join(fails))
    sys.exit(1)
print('ALL PASS')
