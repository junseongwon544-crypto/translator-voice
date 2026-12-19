# -*- coding: utf-8 -*-
"""v237 검사 — 🎛️ 이어폰 모드 실시간 테스트 튜닝(출시 전 제거용) + 📞 전화 통화 시 자동 일시정지 → 통화 종료 후 자동 재개

 ① 버전·공지·i18n·esprima·assets
    - versionCode 248 / versionName 1.0.54 · 푸터·여행비서·appVersion 7개 국어 · 1.0.54 정확히 9군데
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
check('gradle versionCode 254', vc is not None and int(vc.group(1)) == 254, vc.group(1) if vc else '')
check('gradle versionName 1.0.54', vn is not None and vn.group(1) == '1.0.54', vn.group(1) if vn else '')
check('푸터 1.0.54', '<div class="footver">June bee Version 1.0.54</div>' in html)
check('여행비서 버전 표기 1.0.54', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.54<', html) is not None)
check('appVersion 7개 국어 = 1.0.54 · 1.0.54 정확히 9군데',
      re.search(r"appVersion:\{ko:'June bee Version 1\.0\.54'[^}]*es:'June bee Version 1\.0\.54'\}", html) is not None
      and html.count('1.0.54') == 9, str(html.count('1.0.54')))
cards = re.findall(r'✨ June bee v237 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v237 공지 카드 7개 국어 · 비한국어 6장 한글 0건', len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)],
      str(len(cards)))
check('v237 공지가 v236 카드보다 앞 · 7개 국어 (v239 카드가 그 위에 붙는다)',
      html.find('✨ June bee v237 ') < html.find('✨ June bee v236 ')
      and html.count('✨ June bee v237 ') == 7
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v254 " % lg) in html for lg in LANGS))
check('v237 공지 한국어 — 테스트 튜닝 · 마이크 증폭 · 소음 차단 · 말 끝 대기 · 기본값 복원 · 전화 일시정지 · 자동 재개',
      len(cards) == 7 and all(k in cards[0] for k in ['테스트 튜닝', '마이크 증폭', '소음 차단', '말 끝 대기', '기본값 복원', '전화', '일시', '재개']),
      (cards[0][:100] if cards else ''))

I18N = cut('  var V215_I18N = {', '\n  };', html)
new_keys = ['v237TuneTitle', 'v237TuneHint', 'v237GainLab', 'v237FloorLab', 'v237GateLab', 'v237EndpointLab', 'v237Reset', 'v237ResetDone']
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
check('v237 제목 = 🎛️ 테스트 튜닝 (출시 전 제거용) · 기본값 복원 · 증폭·문턱·게이트·말 끝 대기 라벨',
      i18n_vals.get('v237TuneTitle', {}).get('ko') == '🎛️ 테스트 튜닝 (출시 전 제거용)'
      and i18n_vals.get('v237Reset', {}).get('ko') == '↺ 기본값 복원'
      and '마이크 증폭' in i18n_vals.get('v237GainLab', {}).get('ko', '')
      and '소음 차단 문턱' in i18n_vals.get('v237FloorLab', {}).get('ko', '')
      and '소음 차단' in i18n_vals.get('v237GateLab', {}).get('ko', '')
      and '말 끝 대기' in i18n_vals.get('v237EndpointLab', {}).get('ko', ''))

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
print('\n[② 🎛️ 이어폰 설정 시트 안 테스트 튜닝 패널 UI]')
# ======================================================================
sheet = cut('<div id="v221EarSheet" hidden>', '<!-- ==== v163', html)
check('#v221EarSheet 안에 #v237TuneBox — #v230EarCueHint 아래 · #v221EarCloseBtn 위',
      all(x in sheet for x in ['id="v237TuneBox"', 'id="v230EarCueHint"', 'id="v221EarCloseBtn"'])
      and sheet.find('id="v230EarCueHint"') < sheet.find('id="v237TuneBox"') < sheet.find('id="v221EarCloseBtn"'))
check('패널 제목 = 🎛️ 테스트 튜닝 (출시 전 제거용) · 안내 문구 · 기본값 복원 버튼',
      '🎛️ 테스트 튜닝 (출시 전 제거용)' in sheet and 'id="v237TuneHint"' in sheet
      and 'id="v237TuneReset"' in sheet and '↺ 기본값 복원' in sheet)
g_in = re.search(r'<input[^>]*id="v237Gain"[^>]*>', sheet)
check('마이크 증폭 슬라이더 #v237Gain — range · min 1.0 · max 3.5 · step 0.1 · 기본 1.8',
      g_in is not None and all(a in g_in.group(0) for a in ['type="range"', 'min="1.0"', 'max="3.5"', 'step="0.1"', 'value="1.8"']),
      g_in.group(0) if g_in else '')
f_in = re.search(r'<input[^>]*id="v237FloorDb"[^>]*>', sheet)
check('소음 차단 문턱 슬라이더 #v237FloorDb — range · min -56 · max -26 · step 2 · 기본 -42',
      f_in is not None and all(a in f_in.group(0) for a in ['type="range"', 'min="-56"', 'max="-26"', 'step="2"', 'value="-42"']),
      f_in.group(0) if f_in else '')
gc_in = re.search(r'<input[^>]*id="v237GateChk"[^>]*>', sheet)
check('소음 차단 ON/OFF 토글 #v237GateChk — checkbox · 기본 checked',
      gc_in is not None and 'type="checkbox"' in gc_in.group(0) and 'checked' in gc_in.group(0))
e_in = re.search(r'<input[^>]*id="v237Endpoint"[^>]*>', sheet)
check('말 끝 대기 시간 슬라이더 #v237Endpoint — range · min 700 · max 2000 · step 100 · 기본 1300',
      e_in is not None and all(a in e_in.group(0) for a in ['type="range"', 'min="700"', 'max="2000"', 'step="100"', 'value="1300"']),
      e_in.group(0) if e_in else '')
check('기본값 표시 라벨 — 1.8x · -42dB · 1300ms · 증폭/문턱/게이트/말 끝 대기 라벨 요소',
      'id="v237GainVal">1.8x<' in sheet and 'id="v237FloorVal">-42dB<' in sheet and 'id="v237EndpointVal">1300ms<' in sheet
      and all(x in sheet for x in ['id="v237GainLab"', 'id="v237FloorLab"', 'id="v237GateLab"', 'id="v237EndpointLab"']))
css237 = cut('/* v237 🎛️ 이어폰 모드 테스트 튜닝', '#v222BgmPlayBtn', html)
check('CSS — #v237TuneBox · .v237row · #v237TuneReset 스타일', all(x in css237 for x in ['#v237TuneBox{', '.v237row{', '#v237TuneReset{', '#v237TuneHead{']))

# ======================================================================
print('\n[③ index.html JS — 저장·네이티브 전달·통화 일시정지 훅]')
# ======================================================================
check("localStorage 키 V237_LS_EAR_TUNE = 'jb237_ear_tune_v1' · 기본값 { gain: 1.8, gateOn: true, floorDb: -42, endpointMs: 1300 }",
      "var V237_LS_EAR_TUNE = 'jb237_ear_tune_v1';" in html
      and 'var V237_EAR_TUNE_DEF = { gain: 1.8, gateOn: true, floorDb: -42, endpointMs: 1300 };' in html)
check('v237 함수 모음 — v237EarTune · v237SaveEarTune · v237ResetEarTune · v237PaintTune · 입력 핸들러 4개 · 호출 훅 2개',
      all(('function ' + f + '(') in html for f in [
          'v237EarTune', 'v237SyncNativeTune', 'v237SaveEarTune', 'v237ResetEarTune', 'v237PaintTune',
          'v237OnGainInput', 'v237OnFloorInput', 'v237OnGateChange', 'v237OnEndpointInput', 'v237EarCallPause', 'v237EarCallResume']))
sync_src = func_src(html, 'v237SyncNativeTune')
check('v237SyncNativeTune — AND.setEarphoneTune(q.gain, !!q.gateOn, q.floorDb, q.endpointMs) 호출',
      'AND.setEarphoneTune' in sync_src and 'q.gain, !!q.gateOn, q.floorDb, q.endpointMs' in sync_src)
save_src = func_src(html, 'v237SaveEarTune')
check('v237SaveEarTune — 범위 클램프(v237TuneClean) → localStorage 저장(v221LsSet) → 네이티브 동기화 → 다시 그리기',
      'v237TuneClean(cur)' in save_src and 'v221LsSet(V237_LS_EAR_TUNE' in save_src
      and 'v237SyncNativeTune(t)' in save_src and 'v237PaintTune(t)' in save_src)
check('Native.setEarphoneTune 래퍼 — B.setEarphoneTune(Number(gain), !!gateOn, Number(floorDb), Math.round(Number(endpointMs)))',
      'Native.setEarphoneTune = function(gain, gateOn, floorDb, endpointMs)' in html
      and 'B.setEarphoneTune(Number(gain), !!gateOn, Number(floorDb), Math.round(Number(endpointMs)))' in html)
check('v221Wire — #v237Gain/#v237FloorDb/#v237Endpoint input·change · #v237GateChk change · #v237TuneReset click 연결',
      all(s in html for s in [
          "on('v237Gain', 'input', v237OnGainInput)", "on('v237Gain', 'change', v237OnGainInput)",
          "on('v237FloorDb', 'input', v237OnFloorInput)", "on('v237FloorDb', 'change', v237OnFloorInput)",
          "on('v237GateChk', 'change', v237OnGateChange)", "on('v237Endpoint', 'input', v237OnEndpointInput)",
          "on('v237Endpoint', 'change', v237OnEndpointInput)", "on('v237TuneReset', 'click', v237ResetEarTune)"]))
check('v221EarStart → v237SyncNativeTune() · v221EarSheetOpen → v237PaintTune() · v221Wire 시작 시 v237PaintTune()+v237SyncNativeTune()',
      'v237SyncNativeTune(); }catch(eT237){}' in func_src(html, 'v221EarStart')
      and 'v237PaintTune(); }catch(eT){' in func_src(html, 'v221EarSheetOpen')
      and 'try{ v237PaintTune(); v237SyncNativeTune(); }catch(eT237w){}' in html)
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
check('듣기 턴 스냅샷 — val earGainCfg = earGain · earGateCfg = earGateOn (btInput 면 v254 scoAgcOff && earGateOn) · earFloorCfg = earFloorDb · earEndpointCfg = earEndpointMs.toLong()',
      'val earGainCfg = if (btInput) maxOf(earGain, SCO_GAIN_MIN) else earGain' in DG_KT and 'val earGateCfg = if (btInput) (scoAgcOff && earGateOn) else earGateOn' in DG_KT   # v254 SCO 자동 증폭 끄기
      and 'val earFloorCfg = earFloorDb' in DG_KT and 'val earEndpointCfg = earEndpointMs.toLong()' in DG_KT)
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
/* v237 추가 — 🎛️ 테스트 튜닝 요소 · AND.setEarphoneTune 모의 */
['v237TuneBox','v237TuneHead','v237TuneHint','v237Gain','v237GainLab','v237GainVal','v237FloorDb','v237FloorLab','v237FloorVal','v237GateChk','v237GateLab','v237Endpoint','v237EndpointLab','v237EndpointVal','v237TuneReset'].forEach(__el2);
__els['v237GateChk'].checked = true;
var __tuneCalls = [];
window.__tuneCalls = __tuneCalls;
AND.setEarphoneTune = function(gain, gateOn, floorDb, endpointMs){ __tuneCalls.push([gain, gateOn, floorDb, endpointMs]); return true; };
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


q0 = J(r'''
__out = {};
var J37 = window.jb237;
__out.has = (typeof J37 === 'object' && J37 !== null);
__out.key = J37.tuneKey();
__out.defs = J37.defaults();
__out.tune0 = J37.tune();
__out.ls0 = (__store['jb237_ear_tune_v1'] === undefined) ? null : __store['jb237_ear_tune_v1'];
__out.head = __els['v237TuneHead'].textContent;
__out.hint = __els['v237TuneHint'].textContent;
__out.labs = [__els['v237GainLab'].textContent, __els['v237FloorLab'].textContent, __els['v237GateLab'].textContent, __els['v237EndpointLab'].textContent];
__out.vals = [__els['v237GainVal'].textContent, __els['v237FloorVal'].textContent, __els['v237EndpointVal'].textContent];
__out.sliders = [String(__els['v237Gain'].value), String(__els['v237FloorDb'].value), String(__els['v237Endpoint'].value)];
__out.gateChk = __els['v237GateChk'].checked;
__out.resetLab = __els['v237TuneReset'].textContent;
__out.calls0 = __tuneCalls.slice();
__out.hasPauseHook = (typeof window.jb237EarCallPause === 'function');
__out.hasResumeHook = (typeof window.jb237EarCallResume === 'function');
JSON.stringify(__out);
''')
check('quickjs: 초기 — jb237 · 키 jb237_ear_tune_v1 · 기본값 {1.8, true, -42, 1300} · 화면 라벨 1.8x / -42dB / 1300ms',
      q0.get('has') is True and q0.get('key') == 'jb237_ear_tune_v1'
      and q0.get('defs') == {'gain': 1.8, 'gateOn': True, 'floorDb': -42, 'endpointMs': 1300}
      and q0.get('tune0') == {'gain': 1.8, 'gateOn': True, 'floorDb': -42, 'endpointMs': 1300}
      and q0.get('vals') == ['1.8x', '-42dB', '1300ms'] and q0.get('sliders') == ['1.8', '-42', '1300']
      and q0.get('gateChk') is True and q0.get('head') == '🎛️ 테스트 튜닝 (출시 전 제거용)'
      and q0.get('resetLab') == '↺ 기본값 복원' and q0.get('hasPauseHook') is True and q0.get('hasResumeHook') is True,
      str(q0)[:300])
check('quickjs: 시작 시 네이티브에 기본값 전달 — AND.setEarphoneTune(1.8, true, -42, 1300)',
      (q0.get('calls0') or [None])[-1] == [1.8, True, -42, 1300], str(q0.get('calls0')))

q1 = J(r'''
__out = {};
var J37 = window.jb237;
__tuneCalls.length = 0;
__els['v237Gain'].value = '2.6'; J37.onGain();
__out.g1 = J37.tune(); __out.g1lab = __els['v237GainVal'].textContent; __out.g1call = __tuneCalls[__tuneCalls.length - 1];
__out.ls1 = __store['jb237_ear_tune_v1'];
__els['v237Gain'].value = '9'; J37.onGain(); __out.gHi = J37.tune().gain;
__els['v237Gain'].value = '0.2'; J37.onGain(); __out.gLo = J37.tune().gain;
__els['v237Gain'].value = '2.4'; J37.onGain();
__els['v237FloorDb'].value = '-54'; J37.onFloor();
__out.f1 = J37.tune().floorDb; __out.f1lab = __els['v237FloorVal'].textContent; __out.f1call = __tuneCalls[__tuneCalls.length - 1];
__els['v237FloorDb'].value = '-80'; J37.onFloor(); __out.fLo = J37.tune().floorDb;
__els['v237FloorDb'].value = '0'; J37.onFloor(); __out.fHi = J37.tune().floorDb;
__els['v237GateChk'].checked = false; J37.onGate();
__out.gate1 = J37.tune().gateOn; __out.gate1call = __tuneCalls[__tuneCalls.length - 1];
__els['v237Endpoint'].value = '1800'; J37.onEndpoint();
__out.e1 = J37.tune().endpointMs; __out.e1lab = __els['v237EndpointVal'].textContent; __out.e1call = __tuneCalls[__tuneCalls.length - 1];
__els['v237Endpoint'].value = '5000'; J37.onEndpoint(); __out.eHi = J37.tune().endpointMs;
__els['v237Endpoint'].value = '100'; J37.onEndpoint(); __out.eLo = J37.tune().endpointMs;
__out.finalTune = J37.tune();
__out.finalLs = JSON.parse(__store['jb237_ear_tune_v1']);
JSON.stringify(__out);
''')
check('quickjs: 마이크 증폭 2.6 → 저장·라벨 2.6x·전달 [2.6,true,-42,1300] · 범위 밖 9→3.5 · 0.2→1.0',
      q1.get('g1') == {'gain': 2.6, 'gateOn': True, 'floorDb': -42, 'endpointMs': 1300} and q1.get('g1lab') == '2.6x'
      and q1.get('g1call') == [2.6, True, -42, 1300] and '"gain":2.6' in (q1.get('ls1') or '')
      and q1.get('gHi') == 3.5 and q1.get('gLo') == 1.0, str(q1)[:260])
check('quickjs: 소음 차단 문턱 -54 → 라벨 -54dB·전달 [2.4,true,-54,1300] · 범위 밖 -80→-56 · 0→-26',
      q1.get('f1') == -54 and q1.get('f1lab') == '-54dB' and q1.get('f1call') == [2.4, True, -54, 1300]
      and q1.get('fLo') == -56 and q1.get('fHi') == -26, str([q1.get('f1'), q1.get('f1call'), q1.get('fLo'), q1.get('fHi')]))
check('quickjs: 소음 차단 토글 OFF → gateOn false 가 저장·전달 · 말 끝 대기 1800 → 1800ms·전달 · 5000→2000 · 100→700',
      q1.get('gate1') is False and q1.get('gate1call') == [2.4, False, -26, 1300]
      and q1.get('e1') == 1800 and q1.get('e1lab') == '1800ms' and q1.get('e1call') == [2.4, False, -26, 1800]
      and q1.get('eHi') == 2000 and q1.get('eLo') == 700, str([q1.get('gate1call'), q1.get('e1call'), q1.get('eHi'), q1.get('eLo')]))
check('quickjs: 최종 저장값 = { gain 2.4, gateOn false, floorDb -26, endpointMs 700 } · localStorage 와 일치',
      q1.get('finalTune') == {'gain': 2.4, 'gateOn': False, 'floorDb': -26, 'endpointMs': 700}
      and q1.get('finalLs') == {'gain': 2.4, 'gateOn': False, 'floorDb': -26, 'endpointMs': 700}, str(q1.get('finalLs')))

q2 = J(r'''
__out = {};
var J37 = window.jb237, J21 = window.jb221;
__tuneCalls.length = 0;
__out.r = J37.reset();
__out.ls = JSON.parse(__store['jb237_ear_tune_v1']);
__out.call = __tuneCalls[__tuneCalls.length - 1];
__out.chk = __els['v237GateChk'].checked;
__out.sl = [String(__els['v237Gain'].value), String(__els['v237FloorDb'].value), String(__els['v237Endpoint'].value)];
__out.val = [__els['v237GainVal'].textContent, __els['v237FloorVal'].textContent, __els['v237EndpointVal'].textContent];
__out.toast = __toasts[__toasts.length - 1];
__store['jb237_ear_tune_v1'] = '{broken';
__out.bad = J37.tune();
__store['jb237_ear_tune_v1'] = JSON.stringify({ gain: 3.0, gateOn: false, floorDb: -50, endpointMs: 1900 });
__out.beforeOpen = __els['v237GainVal'].textContent;
__out.open = J21.earSheetOpen();
__out.afterOpen = [__els['v237GainVal'].textContent, __els['v237FloorVal'].textContent, __els['v237EndpointVal'].textContent, __els['v237GateChk'].checked, String(__els['v237Gain'].value)];
__out.sheetShown = (__els['v221EarSheet'].hidden === false);
J21.earSheetClose();
JSON.stringify(__out);
''')
check('quickjs: ↺ 기본값 복원 — 저장·네이티브 [1.8,true,-42,1300]·슬라이더·라벨·체크박스 복귀 · 안내 토스트',
      q2.get('r') == {'gain': 1.8, 'gateOn': True, 'floorDb': -42, 'endpointMs': 1300}
      and q2.get('ls') == {'gain': 1.8, 'gateOn': True, 'floorDb': -42, 'endpointMs': 1300}
      and q2.get('call') == [1.8, True, -42, 1300] and q2.get('chk') is True
      and q2.get('sl') == ['1.8', '-42', '1300'] and q2.get('val') == ['1.8x', '-42dB', '1300ms']
      and q2.get('toast') == '튜닝값을 기본값으로 되돌렸어요', str(q2)[:300])
check('quickjs: 망가진 저장값 → 기본값 · 시트 열면 저장된 값(3.0x / -50dB / 1900ms / gate OFF)으로 다시 그린다',
      q2.get('bad') == {'gain': 1.8, 'gateOn': True, 'floorDb': -42, 'endpointMs': 1300}
      and q2.get('open') is True and q2.get('sheetShown') is True
      and q2.get('afterOpen') == ['3.0x', '-50dB', '1900ms', False, '3'], str(q2.get('afterOpen')))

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
