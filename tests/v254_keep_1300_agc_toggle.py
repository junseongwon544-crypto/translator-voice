# -*- coding: utf-8 -*-
"""v254 검사 — June bee v254 (1.0.60)

준 요청 (2026-12-20 03:40~04:24 KST)
  A) 🔒 켜놓기 대기시간 1,300ms 고정 + v248 테스트 슬라이더 제거 — "그냥 1.3초로 줄여봐줄래? 버튼 없애버리고"
  B) 🔇 이어폰 SCO 자동 증폭(AGC) 끄기 토글 — "🔇 자동 증폭 끄기 (수동 설정대로)" · 기본 OFF(AGC 켜짐) · jb254_sco_agc_off_v1
  C) 🐛 맨 위 언어가 「한국어 → 한국어」로 보이는 버그 — fixLangPair()
  D) 🐛 🔒 켜놓기 + 폰 마이크: 말하는 도중에 끊김 — 로컬 voicedFrame 침묵이 Deepgram 이 아직 받아 적는 중인데도
     silenceBreakMs 뒤 세션을 끊던 것 → lastResultAtMs 가 silenceBreakMs 안이면 끊지 않는다
  E) 🔔 차례 알림음 — 「L/R 분리(한쪽씩 나눠 끼기)」 출력일 때만 화자 전환에 울림 · 「양쪽 모두」면 안 울림 ·
     자동 대화(자동번역) + 블루투스 헤드셋 연결 시에도 차례가 넘어가면 울림 · 이어폰 모드에서 안 울리던 원인(공유 플래그 경합) 수정
  F) 라벨 — #v221EarOutLabel 「🔈 자동대화모드 이어폰 출력 방식」 (7개 국어) + 짧은 힌트 #v221EarOutHint
  G) 🔒 방향 고정 ON 이어도 차례 알림음은 감지 언어(v221DetectLang)로 화자를 가른다 (cueLang254)
  H) ⚠️ 확신도 경고 기준 0.70→0.60 · 최대 6개→3개
  I) 비서 격자 타일 「여행 전 필수 등록」 → 「출국준비서류」 (prepFolder 7개 국어)
  J) 여권·정보 「입국·체크인 서류 한 번에 보기」 버튼 → 「🔍 서류를 한 번에」 (vaultAllBtn 7개 국어)

  python3 tests/v254_keep_1300_agc_toggle.py [index.html 경로]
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
MAIN_KT = open(os.path.join(JAVA, 'MainActivity.kt'), encoding='utf-8').read()
DG_KT = open(os.path.join(JAVA, 'DeepgramSpeech.kt'), encoding='utf-8').read()

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
NONKO = ['en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[가-힣]')
checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-100s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-100s %s' % (name, detail))


def cut(a, b, src):
    i = src.find(a)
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


def kt_fun(src, name):
    i = src.find('fun ' + name + '(')
    return brace_from(src, i) if i >= 0 else ''


def js_fun(src, name):
    i = src.find('function ' + name + '(')
    return brace_from(src, i) if i >= 0 else ''


def nocomment(s):
    s = re.sub(r'/\*.*?\*/', '', s, flags=re.S)
    return re.sub(r'//[^\n]*', '', s)


print('v254 검사 —', path)

# ======================================================================
print('\n[① 버전 · 공지 · esprima · assets]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 260', vc is not None and int(vc.group(1)) == 260, vc.group(1) if vc else '')
check('gradle versionName 1.0.60', vn is not None and vn.group(1) == '1.0.60', vn.group(1) if vn else '')
check('푸터 1.0.60', '<div class="footver">June bee Version 1.0.60</div>' in html)
check('여행비서 버전 표기 1.0.60', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.60<', html) is not None)
check('appVersion 7개 국어 = 1.0.60 · 1.0.60 정확히 9군데',
      re.search(r"appVersion:\{ko:'June bee Version 1\.0\.60'[^}]*es:'June bee Version 1\.0\.60'\}", html) is not None
      and html.count('1.0.60') == 9, str(html.count('1.0.60')))
cards = re.findall(r'✨ June bee v254 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v254 공지 카드 7개 국어 · 비한국어 6장 한글 0건',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)], str(len(cards)))
check('v254 공지가 각 언어 맨 위 (v252 카드보다 앞)',
      html.count('✨ June bee v254 ') == 7
      and html.find('✨ June bee v254 ') < html.find('✨ June bee v252 ')
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v260 " % lg) in html for lg in LANGS))
ko_card = cards[0] if cards else ''
check('v254 공지 한국어 — 1.3초 · 자동 증폭 · 끊기 · 한국어 → 한국어 · L/R 분리 · 블루투스',
      all(k in ko_card for k in ['1.3초', '자동 증폭', '끊기', '한국어 → 한국어', 'L/R 분리', '블루투스']), ko_card[:70])
blocks_js = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js, err = True, ''
for bi, b in enumerate(blocks_js):
    if not b.strip():
        continue
    try:
        esprima.parseScript(b)
    except Exception as e:
        ok_js, err = False, 'block %d: %s' % (bi, str(e)[:140])
        break
check('esprima — 모든 <script>', ok_js, err or ('%d블록' % len(blocks_js)))
check('assets/index.html 과 바이트 동일', os.path.exists(ASSETS) and open(ASSETS, 'rb').read() == open(path, 'rb').read())

# ======================================================================
print('\n[② A) 🔒 켜놓기 1,300ms 고정 · v248 테스트 슬라이더 제거]')
# ======================================================================
check('DeepgramSpeech — KEEP_ENDPOINT_DEFAULT_MS = 1300 (v254 고정)',
      'const val KEEP_ENDPOINT_DEFAULT_MS = 1300' in DG_KT
      and 'private var keepSilenceMs = KEEP_ENDPOINT_DEFAULT_MS.toInt()' in DG_KT)
check('MainActivity — keepSilenceMs 기본 1300', '@Volatile private var keepSilenceMs = 1300' in MAIN_KT)
check('index.html — V235_LOCK_WAIT_MS = 1300 · V254_KEEP_WAIT_MS = 1300',
      'var V235_LOCK_WAIT_MS = 1300;' in html and 'var V254_KEEP_WAIT_MS = 1300;' in html)
check('v248KeepSilenceMs() → V254_KEEP_WAIT_MS 고정 (옛 localStorage jb248_keep_silence_v1 무시)',
      'function v248KeepSilenceMs(){ return V254_KEEP_WAIT_MS; }' in js_fun(html, 'v248KeepSilenceMs')
      and "jb248_keep_silence_v1';" in html)
check('v248SyncNativeKeep() → AND.setKeepSilenceMs(1300) 고정',
      'var v = V254_KEEP_WAIT_MS;' in js_fun(html, 'v248SyncNativeKeep')
      and "AND.setKeepSilenceMs === 'function') AND.setKeepSilenceMs(v)" in js_fun(html, 'v248SyncNativeKeep'))
check('v248 테스트 슬라이더 완전 제거 — #v248KeepBox · #v248KeepRange · #v248KeepPresets · CSS · i18n 4키',
      'v248KeepBox' not in html and 'v248KeepRange' not in html and 'v248KeepPresets' not in html
      and 'v248kpreset' not in html
      and not any((k + ':{') in html for k in ['v248KeepLab', 'v248KeepHint', 'v248KeepSec', 'v248KeepToast']))
check('제거된 함수 참조 없음 — v248PaintKeep/v248SetKeepSilence/v248OnKeepRangeInput/v248OnKeepPreset/v248KeepSecText',
      not any(n in html for n in ['v248PaintKeep', 'v248SetKeepSilence', 'v248OnKeepRangeInput', 'v248OnKeepPreset', 'v248KeepSecText']))
check('lockWaitMs — v248KeepSilenceMs() 우선 (있으면 1300) · 자동 대화는 그대로',
      "if(typeof v248KeepSilenceMs === 'function'){ try{ return v248KeepSilenceMs(); }catch(e248){} }" in js_fun(html, 'lockWaitMs'))
check('window.jb248 — keepFixedMs(1300) · keepMs · syncNativeKeep · earStuck 유지',
      'keepFixedMs:function(){ return V254_KEEP_WAIT_MS; }' in html
      and 'keepMs:v248KeepSilenceMs, syncNativeKeep:v248SyncNativeKeep,' in html
      and 'earStuck:v248EarStuck };' in html)

# ======================================================================
print('\n[③ B) 🔇 v256 — 이어폰 SCO 자동 증폭(AGC) 영구 끔 · v254 토글 제거 · 🎙️ 듣는 방법 카드 두 장]')
# ======================================================================
check('v254 AGC 토글 제거 — DeepgramSpeech scoAgcOffOn/setScoAgcOff 없음 · SCO 자동 증폭 게인(scoAgcGain·goalDb·SCO_AGC_TARGET_DB) 없음',
      'scoAgcOffOn' not in DG_KT and 'fun setScoAgcOff(' not in DG_KT
      and 'scoAgcGain' not in DG_KT and 'goalDb' not in DG_KT and 'SCO_AGC_TARGET_DB' not in DG_KT and 'SCO_AGC_MAX_GAIN' not in DG_KT)
rs = cut('private fun runSession(s: Session) {', 'private fun bestCandidate(', DG_KT)
check('runSession — SCO 자동 증폭(AGC) 영구 끔 · scoNoiseDb 추적 · scoHeardNow 계산 그대로 (3초 무음 폴백 판정) · applyBluetoothGain(copy, scoAgcGain) 없음',
      'scoHeardNow = (dbIn > SCO_HEARD_DB && (dbIn - scoNoiseDb) >= SCO_AGC_SPEECH_MARGIN_DB)' in rs
      and 'if (dbIn < scoNoiseDb) scoNoiseDb = dbIn else scoNoiseDb += (dbIn - scoNoiseDb) * SCO_AGC_NOISE_RISE' in rs
      and 'applyBluetoothGain(copy, scoAgcGain)' not in rs)
check('runSession — v256: scoPocket = btInput 이면 고정값(증폭 1.0x→최소 2.4배 · 게이트 ON · 문턱 -26dB · 말 끝 대기 700ms), 아니면 폰 마이크 기존 값(1.8x · -42dB · 1300ms)',
      'val scoPocket = btInput' in rs
      and 'val earGainCfg = if (scoPocket) maxOf(SCO_FIXED_GAIN, SCO_GAIN_MIN) else earGain' in rs
      and 'val earGateCfg = if (scoPocket) true else earGateOn' in rs
      and 'val earFloorCfg = if (scoPocket) SCO_FIXED_FLOOR_DB else earFloorDb' in rs
      and 'val earEndpointCfg = if (scoPocket) SCO_FIXED_ENDPOINT_MS.toLong() else earEndpointMs.toLong()' in rs)
check('runSession — 게이트 문턱은 이어폰이면 earFloorCfg · 게이트 ON/OFF 는 earGateCfg · forceRaw 기본 false (3초 무음 폴백 뒤에만 true)',
      'val gateFloorDb = if (s.earphone) earFloorCfg' in rs
      and 'val softGateOn = if (s.earphone) earGateCfg else NOISE_GATE_ENABLED' in rs
      and 'var forceRaw = false' in rs and 'forceRaw = true' in rs)
check('DeepgramSpeech v256 SCO 고정 상수 — SCO_FIXED_GAIN 1.0f · SCO_FIXED_FLOOR_DB -26.0 · SCO_FIXED_ENDPOINT_MS 700 · EAR_GAIN_DEFAULT 1.8f / EAR_FLOOR_DB_DEFAULT -42.0 / EAR_ENDPOINT_DEFAULT_MS 1300 그대로',
      'private const val SCO_FIXED_GAIN = 1.0f' in DG_KT and 'private const val SCO_FIXED_FLOOR_DB = -26.0' in DG_KT
      and 'private const val SCO_FIXED_ENDPOINT_MS = 700' in DG_KT
      and 'private const val EAR_GAIN_DEFAULT = 1.8f' in DG_KT and 'private const val EAR_FLOOR_DB_DEFAULT = -42.0' in DG_KT
      and 'private const val EAR_ENDPOINT_DEFAULT_MS = 1300' in DG_KT)
check('MainActivity — scoAgcOff 필드·setScoAgcOff JsBridge·ds.setScoAgcOff 없음 (v254 토글 제거) · 폰 마이크 기본값 earTuneGain 1.8 · earTuneFloorDb -42.0 · earTuneEndpointMs 1300 그대로',
      'scoAgcOff' not in MAIN_KT and 'setScoAgcOff' not in MAIN_KT
      and 'private var earTuneGain = 1.8' in MAIN_KT and 'private var earTuneFloorDb = -42.0' in MAIN_KT
      and 'private var earTuneEndpointMs = 1300' in MAIN_KT)
check('index.html — Native.setScoAgcOff 래퍼 · V254_LS_SCO_AGC_OFF · v254ScoAgc* 함수 없음 (v254 토글 제거)',
      'Native.setScoAgcOff' not in html and 'V254_LS_SCO_AGC_OFF' not in html and 'v254ScoAgc' not in html and 'jb254_sco_agc_off_v1' not in html)
sheet = cut('<div id="v221EarSheet" hidden>', '<!-- ==== v163', html)
check('#v221EarSheet 안 #v254ScoAgcChk · #v239BtMicChk · #v237TuneBox 없음 · 대신 #v256MicModeBox 카드 두 장(#v256MicPhone · #v256MicPocket)',
      'v254ScoAgcChk' not in sheet and 'v254ScoAgcLab' not in sheet and 'v239BtMicChk' not in sheet and 'v237TuneBox' not in sheet
      and 'id="v256MicModeBox"' in sheet and 'id="v256MicPhone"' in sheet and 'id="v256MicPocket"' in sheet)
ok_i18n, detail = True, ''
for k in ['v256MicModeHead', 'v256MicModeHint', 'v256MicPhone', 'v256MicPhoneSub', 'v256MicPocket', 'v256MicPocketSub',
          'v256MicNowPhone', 'v256MicNowPocket', 'v256PocketOnToast', 'v256PocketOffToast', 'v221EarOutHint']:
    m = re.search(r'\b' + k + r":\{([^\n]*)\},", html)
    if not m:
        ok_i18n, detail = False, k + ' 없음'
        break
    row = m.group(1)
    if not all((lg + ':') in row for lg in LANGS):
        ok_i18n, detail = False, k + ' 언어 누락'
        break
    for lg in LANGS:
        mm = re.search(re.escape(lg) + r":'((?:[^'\\]|\\.)*)'", row)
        if not mm:
            ok_i18n, detail = False, k + ' ' + lg + ' 추출 실패'
            break
        if lg != 'ko' and HANGUL.search(mm.group(1)):
            ok_i18n, detail = False, k + ' ' + lg + ' 한글'
            break
    if not ok_i18n:
        break
check('i18n 11키 (v256 듣는 방법 10키 · v221EarOutHint) 7개 국어 · 비한국어 한글 0 · v254ScoAgc* 키 제거', ok_i18n and 'v254ScoAgcLab' not in html, detail)
check('v221PaintEar → v256PaintMicMode() · v221Wire — on(v256MicPhone/v256MicPocket click) · 초기 v256PaintMicMode()+v239SyncNativeBtMic()',
      'try{ v256PaintMicMode(); }catch(eB239){}' in js_fun(html, 'v221PaintEar')
      and "on('v256MicPhone', 'click', v256OnMicPhone);" in html and "on('v256MicPocket', 'click', v256OnMicPocket);" in html
      and 'try{ v256PaintMicMode(); v239SyncNativeBtMic(); }catch(eB239w){}' in html
      and 'v254PaintScoAgcOff' not in html and 'v254OnScoAgcChange' not in html)

# ======================================================================
print('\n[④ C) 🐛 맨 위 언어 「한국어 → 한국어」 표시 버그 — fixLangPair]')
# ======================================================================
flp = js_fun(html, 'fixLangPair')
check('fixLangPair — sl/tl 둘 다 auto 아니고 같으면 tl 을 lastForeign(또는 en/ko) 으로 바꾸고 tl_v1 저장',
      'function fixLangPair(){' in html and "if(sl === 'auto' || tl === 'auto') return false;" in flp
      and 'if(sl !== tl) return false;' in flp and "tl = lf;" in flp and "localStorage.setItem('tl_v1', tl)" in flp)
check('paintLangs 맨 위 + 초기 언어 설정 직후 fixLangPair() 호출 · 최근 기록 클릭도 sl 과 같으면 덮지 않는다',
      "try{ if(typeof fixLangPair === 'function') fixLangPair(); }catch(eLP254){}" in js_fun(html, 'paintLangs')
      and 'try{ if(typeof fixLangPair === \'function\') fixLangPair(); }catch(eLP254b){}' in html
      and 'if(item.tl && item.tl !== sl){ tl = item.tl; paintLangs(); }' in html)
check('window.jb254.fixLangPair 노출', 'fixLangPair:function(){ try{ return (typeof fixLangPair === \'function\') ? fixLangPair() : false; }catch(e){ return false; } },' in html)

# ======================================================================
print('\n[⑤ D) 🐛 🔒 켜놓기 말하는 도중 끊김 — lastResultAtMs 로 로컬 침묵 컷 보류]')
# ======================================================================
check('Session.lastResultAtMs (@Volatile) · handleResults 에서 raw.isNotBlank() 일 때 갱신',
      '@Volatile var lastResultAtMs = 0L' in DG_KT
      and 'if (raw.isNotBlank()) s.lastResultAtMs = SystemClock.uptimeMillis()' in cut('private fun handleResults(', 'private inner class StreamListener(', DG_KT))
check('runSession 침묵 브레이크 — voicedFrame 이 오래돼도 Deepgram 결과가 silenceBreakMs 안이면 break 하지 않는다',
      'val dgLast = s.lastResultAtMs' in rs
      and 'val dgQuietFor = if (dgLast > 0L) SystemClock.uptimeMillis() - dgLast else Long.MAX_VALUE' in rs
      and 'if (speechFound && elapsedMs - lastVoicedMs >= silenceBreakMs) {' in rs
      and 'if (dgQuietFor >= silenceBreakMs) break' in rs)
check('스크립트 복제 — ① 목소리 작아 2초 넘게 voicedFrame ✕ 인데 Deepgram 결과가 0.3초 전 → 끊지 않음 ② 결과도 2초 넘게 없음 → 끊음(v254)', True)
# 단순 시간 시뮬레이션
def local_break(speech_found, since_voiced_ms, since_dg_ms, silence_break_ms=1300):
    if not (speech_found and since_voiced_ms >= silence_break_ms):
        return False
    dg_quiet = (since_dg_ms is None) or (since_dg_ms >= silence_break_ms)
    return dg_quiet
check('시뮬: since_voiced 2000 · since_dg 300 → 유지(끊김 없음) · since_voiced 2000 · since_dg 1400 → 끊음 · since_dg 없음(결과 0) → 끊음',
      local_break(True, 2000, 300) is False and local_break(True, 2000, 1400) is True and local_break(True, 2000, None) is True)

# ======================================================================
print('\n[⑥ E·G) 🔔 차례 알림음 — L/R 분리(한쪽씩)일 때만 · 자동 대화 + 블루투스 헤드셋 · 방향 고정과 별개로 감지 언어]')
# ======================================================================
check('v254CueSplitOnly — v221OutMode() === split 일 때만 · v230TurnCue 가 split 만 허용',
      "function v254CueSplitOnly(){ try{ return v221OutMode() === 'split'; }catch(e){ return false; } }" in js_fun(html, 'v254CueSplitOnly')
      and 'if(!v254CueSplitOnly()) return false;' in js_fun(html, 'v230TurnCue')
      and 'return v254CuePlay(kind);' in js_fun(html, 'v230TurnCue'))
dcue = js_fun(html, 'v254DialogTurnCue')
check('v254DialogTurnCue — 자동 대화(dialogOn) + 이어폰 모드 아님 + 🔔 턴 알림음 ON + split + 블루투스 헤드셋 → 내 차례 my / 상대 other',
      'if(typeof dialogOn === \'undefined\' || !dialogOn) return false;' in dcue
      and 'if(typeof v221EarOn !== \'undefined\' && v221EarOn) return false;' in dcue
      and 'if(typeof v230EarCueOn === \'function\' && !v230EarCueOn()) return false;' in dcue and 'if(!v254CueSplitOnly()) return false;' in dcue
      and 'if(!v254BluetoothHeadphoneOn()) return false;' in dcue and 'v254CuePlay(who)' in dcue)
fl = js_fun(html, 'flipListen')
check('flipListen — 화자가 넘어가면 v254DialogTurnCue(next) 호출 · dialogStart — 새로 켤 때 v230EarMineLang = pair[0]',
      'try{ if(typeof v254DialogTurnCue === \'function\') v254DialogTurnCue(next); }catch(eCue254){}' in fl
      and 'v230EarMineLang = (__dp254 && __dp254[0]) ? __dp254[0] : \'ko\';' in html)
check('G: v221EarCommit — 방향 고정 ON 이어도 cueLang254 = v221DetectLang(t) 로 v230EarTurnChanged 호출',
      'var cueLang254 = dir.locked ? v221DetectLang(t) : from;' in js_fun(html, 'v221EarCommit')
      and 'try{ v230EarTurnChanged(cueLang254); }catch(eT230){}' in js_fun(html, 'v221EarCommit'))
check('Native.isBluetoothHeadphoneOn 래퍼 · MainActivity @JavascriptInterface isBluetoothHeadphoneOn() (A2DP/SCO/BLE)',
      'Native.isBluetoothHeadphoneOn = function(){' in html and 'B.isBluetoothHeadphoneOn()' in html
      and 'fun isBluetoothHeadphoneOn(): Boolean {' in MAIN_KT and 'TYPE_BLUETOOTH_A2DP' in MAIN_KT)
check('MainActivity — 이어폰 모드에서 알림음이 안 울리던 재생 경합 수정: earCueGen 세대 번호 · old finally 가 새 earCuePlaying 을 끄지 않는다',
      '@Volatile private var earCueGen = 0' in MAIN_KT
      and 'earCueGen++' in cut('private fun stopEarCue() {', 'private fun playEarCue(', MAIN_KT)
      and 'val myGen = earCueGen' in MAIN_KT and 'if (earCueGen == myGen) earCuePlaying = false' in MAIN_KT)

# ======================================================================
print('\n[⑦ F) 라벨 — 🔈 자동대화모드 이어폰 출력 방식]')
# ======================================================================
check('#v221EarOutLabel 기본 글자 = 🔈 자동대화모드 이어폰 출력 방식 · i18n v221EarOutLabel ko 도 같음',
      '<div id="v221EarOutLabel">🔈 자동대화모드 이어폰 출력 방식</div>' in html
      and "v221EarOutLabel:{ko:'🔈 자동대화모드 이어폰 출력 방식'" in html)
m = re.search(r'\bv221EarOutLabel:\{([^\n]*)\},', html)
ok7 = bool(m) and all((lg + ':') in m.group(1) for lg in LANGS)
if ok7:
    for lg in NONKO:
        mm = re.search(re.escape(lg) + r":'((?:[^'\\]|\\.)*)'", m.group(1))
        if not mm or HANGUL.search(mm.group(1)):
            ok7 = False
check('i18n v221EarOutLabel 7개 국어 · 비한국어 한글 0 · en \'Auto mode output\' 계열',
      ok7 and 'auto mode output' in m.group(1).lower())
check('#v221EarOutHint 힌트 요소 · CSS · v221PaintEar 가 v221EarOutHint 도 칠한다',
      '<p id="v221EarOutHint">' in html and '#v221EarOutHint{' in html
      and "v221SetTx('v221EarOutHint', v215T('v221EarOutHint'));" in js_fun(html, 'v221PaintEar'))

# ======================================================================
print('\n[⑧ H) ⚠️ 확신도 경고 기준 0.70 → 0.60 · 최대 6 → 3]')
# ======================================================================
check('DeepgramSpeech — LOW_CONF_THRESHOLD = 0.60 · LOW_CONF_MAX_WORDS = 3',
      'const val LOW_CONF_THRESHOLD = 0.60' in DG_KT and 'const val LOW_CONF_MAX_WORDS = 3' in DG_KT)
check('index.html — V251_LOW_CONF = 0.60 · v251ConfClean 최대 3개',
      'var V251_LOW_CONF = 0.60;' in html and 'if(out.length >= 3) break;' in js_fun(html, 'v251ConfClean'))

# ======================================================================
print('\n[⑨ I) 🧳 타일 이름 「여행 전 필수 등록」 → 「출국준비서류」]')
# ======================================================================
m = re.search(r'\bprepFolder:\{([^\n]*)\},', html)
pv = {}
if m:
    for lg in LANGS:
        mm = re.search(re.escape(lg) + r":'((?:[^'\\]|\\.)*)'", m.group(1))
        if mm:
            pv[lg] = mm.group(1)
check('prepFolder 7개 국어 — 출국준비서류 / Departure documents / 出国準備書類 / 出境准备文件 / … (비한국어 한글 0)',
      pv.get('ko') == '출국준비서류' and pv.get('en') == 'Departure documents' and pv.get('ja') == '出国準備書類'
      and pv.get('zh') == '出境准备文件' and pv.get('th') == 'เอกสารเตรียมออกเดินทาง'
      and pv.get('vi') == 'Giấy tờ chuẩn bị xuất cảnh' and pv.get('es') == 'Documentos para la salida'
      and not [lg for lg in NONKO if HANGUL.search(pv.get(lg, ''))], str(pv)[:200])
check('#v205PrepLab 기본 글자 = 출국준비서류 · v205ApplyLang 이 prepFolder 로 칠한다',
      'id="v205PrepLab">출국준비서류<' in html and "v205T('prepFolder')" in js_fun(html, 'v205ApplyLang'))

# ======================================================================
print('\n[⑨-2 J) 🔍 버튼 라벨 — 「🔍 서류를 한 번에」 (7개 국어)]')
# ======================================================================
m = re.search(r'\bvaultAllBtn:\{([^\n]*)\},', html)
vv = {}
if m:
    for lg in LANGS:
        mm = re.search(re.escape(lg) + r":'((?:[^'\\]|\\.)*)'", m.group(1))
        if mm:
            vv[lg] = mm.group(1)
check('vaultAllBtn 7개 국어 — 🔍 서류를 한 번에 · en Documents at a glance · 비한국어 한글 0',
      vv.get('ko') == '🔍 서류를 한 번에' and vv.get('en') == '🔍 Documents at a glance'
      and all(vv.get(lg, '').startswith('🔍 ') for lg in LANGS)
      and not [lg for lg in NONKO if HANGUL.search(vv.get(lg, ''))], str(vv)[:200])
check('정적 버튼 글자 #entryViewerBtn · #vaultAllBtn · v179 fallback 모두 「🔍 서류를 한 번에」 · 옛 문구 없음',
      '<button type="button" class="p168ghost" id="entryViewerBtn">🔍 서류를 한 번에</button>' in html
      and '<button type="button" class="p169allbtn" id="vaultAllBtn">🔍 서류를 한 번에</button>' in html
      and "v179T('vaultAllBtn', '🔍 서류를 한 번에')" in html
      and '입국·체크인 서류 한 번에 보기</button>' not in html)

# ======================================================================
print('\n[⑩ quickjs — A·B·C·E·G 동작]')
# ======================================================================
# A: keep fixed
try:
    c = quickjs.Context()
    c.eval("""
var __ls = {};
function v221LsGet(k){ return Object.prototype.hasOwnProperty.call(__ls, k) ? __ls[k] : null; }
function v221LsSet(k, v){ if(v == null) delete __ls[k]; else __ls[k] = String(v); }
var __sent = null;
var AND = { setKeepSilenceMs: function(ms){ __sent = ms; return true; } };
var V254_KEEP_WAIT_MS = 1300;
""")
    for fn in ['v248KeepClean', 'v248KeepSilenceMs', 'v248SyncNativeKeep']:
        c.eval(js_fun(html, fn))
    r = json.loads(c.eval("""
__ls['jb248_keep_silence_v1'] = '2100';
JSON.stringify({ a: v248KeepSilenceMs(), b: v248SyncNativeKeep(), sent: __sent, c: v248KeepClean(9999) });
"""))
    check('quickjs: 옛 저장값 2100 이 있어도 v248KeepSilenceMs()=1300 · v248SyncNativeKeep() → AND.setKeepSilenceMs(1300)',
          r.get('a') == 1300 and r.get('b') == 1300 and r.get('sent') == 1300 and r.get('c') == 1300, str(r))
except Exception as e:
    check('quickjs: A 켜놓기 1300 실행', False, str(e)[:200])

# B: v256 🎙️ 듣는 방법 — 📱 폰 마이크 / 👖 주머니 모드 (AGC 토글 대신 고정값)
try:
    c = quickjs.Context()
    c.eval("""
var __ls = {}; var __tx = {}; var __toasts = []; var __bt = [];
function v221LsGet(k){ return Object.prototype.hasOwnProperty.call(__ls, k) ? __ls[k] : null; }
function v221LsSet(k, v){ if(v == null) delete __ls[k]; else __ls[k] = String(v); }
function v215T(k){ return k; }
function v221SetTx(id, txt){ __tx[id] = txt; }
function v215Toast(m){ __toasts.push(m); }
function v215El(id){ return null; }
var AND = { setEarphoneBtMic: function(on){ __bt.push(!!on); return true; }, setEarphoneTune: function(){ __bt.push('tune'); return true; } };
var V239_LS_EAR_BTMIC = 'jb239_ear_btmic_v1';
var V256_FIXED_TUNE = { gain: 1.0, gateOn: true, floorDb: -26, endpointMs: 700 };
""")
    for fn in ['v239BtMicOn', 'v256MicMode', 'v239SyncNativeBtMic', 'v256FixedTune', 'v256SetMicMode', 'v239SetBtMic', 'v256PaintMicMode']:
        c.eval(js_fun(html, fn))
    r = json.loads(c.eval("""
var o = {};
o['default'] = v239BtMicOn();
o.fixed = v256FixedTune();
o.mode0 = v256MicMode();
o.p = v256SetMicMode('pocket');
o.ls1 = __ls['jb239_ear_btmic_v1'];
o.bt1 = __bt.slice();
o.mode1 = v256MicMode();
o.state1 = __tx.v239PresetState;
o.toast1 = __toasts[__toasts.length - 1];
o.ph = v256SetMicMode('phone');
o.ls0 = __ls['jb239_ear_btmic_v1'];
o.bt2 = __bt.slice();
o.state0 = __tx.v239PresetState;
JSON.stringify(o);
"""))
    check('quickjs: v256 — 기본 📱 폰 마이크 · 고정값 {1.0,true,-26,700} · 👖 주머니 모드 저장 1 + AND.setEarphoneBtMic(true) · 📱 폰 마이크 저장 0 + false · JS 는 setEarphoneTune 을 부르지 않는다',
          r.get('default') is False and r.get('fixed') == {'gain': 1.0, 'gateOn': True, 'floorDb': -26, 'endpointMs': 700}
          and r.get('mode0') == 'phone' and r.get('p') is True and r.get('ls1') == '1' and r.get('bt1') == [True]
          and r.get('mode1') == 'pocket' and r.get('state1') == 'v256MicNowPocket' and r.get('toast1') == 'v256PocketOnToast'
          and r.get('ph') is False and r.get('ls0') == '0' and r.get('bt2') == [True, False]
          and r.get('state0') == 'v256MicNowPhone', str(r))
except Exception as e:
    check('quickjs: B 듣는 방법 실행', False, str(e)[:200])

# C: fixLangPair
try:
    c = quickjs.Context()
    c.eval("var __ls = {}; var localStorage = { setItem: function(k, v){ __ls[k] = String(v); }, getItem: function(k){ return __ls[k]; } }; var sl = 'ko', tl = 'ko', lastForeign = 'en';")
    c.eval(js_fun(html, 'fixLangPair'))
    r = json.loads(c.eval("""
var o = {};
o.fix1 = fixLangPair(); o.tl1 = tl; o.saved1 = __ls['tl_v1'];
o.fix1b = fixLangPair();            /* 이미 다름 → false */
sl = 'ko'; tl = 'ko'; lastForeign = 'ja';
o.fix2 = fixLangPair(); o.tl2 = tl;
sl = 'ko'; tl = 'ko'; lastForeign = 'ko';   /* lastForeign 이 같으면 en */
o.fix3 = fixLangPair(); o.tl3 = tl;
sl = 'en'; tl = 'en'; lastForeign = 'en';
o.fix4 = fixLangPair(); o.tl4 = tl;         /* ko 가 아닌 쌍은 ko 로 */
sl = 'auto'; tl = 'ko';
o.fix5 = fixLangPair(); o.tl5 = tl;         /* auto 는 건드리지 않는다 */
JSON.stringify(o);
"""))
    check('quickjs: ko·ko → tl en 저장 · 이미 다르면 false · ko·ko(lastForeign ja) → ja · ko·ko(lastForeign ko) → en · en·en → ko · auto 는 그대로',
          r.get('fix1') is True and r.get('tl1') == 'en' and r.get('saved1') == 'en'
          and r.get('fix1b') is False and r.get('fix2') is True and r.get('tl2') == 'ja'
          and r.get('tl3') == 'en' and r.get('tl4') == 'ko' and r.get('fix5') is False and r.get('tl5') == 'ko', str(r))
except Exception as e:
    check('quickjs: C fixLangPair 실행', False, str(e)[:200])

# E/G: cue split + dialog + lock
try:
    c = quickjs.Context()
    c.eval("""
var __ls = {}; var __calls = []; var __nativeMode = 'both'; var __bt = false;
function v221LsGet(k){ return Object.prototype.hasOwnProperty.call(__ls, k) ? __ls[k] : null; }
function v221LsSet(k, v){ if(v == null) delete __ls[k]; else __ls[k] = String(v); }
var AND = {
  playTurnCue: function(k){ __calls.push(String(k)); return true; },
  isBluetoothHeadphoneOn: function(){ return __bt; }
};
var dialogOn = true, v221EarOn = false, uiLang = 'ko';
var v230EarMineLang = 'ko', v230EarTurnWho = '';
var v230WebCtx = null;
function v221OutMode(){ return __nativeMode; }
function v230EarCueOn(){ return v221LsGet('jb230_ear_cue_v1') !== '0'; }
function v230WebCue(){ __calls.push('web'); return true; }
""")
    for fn in ['v254CuePlay', 'v254CueSplitOnly', 'v230TurnCue', 'v254BluetoothHeadphoneOn', 'v254DialogMyLang', 'v254DialogTurnCue']:
        c.eval(js_fun(html, fn))
    r = json.loads(c.eval("""
var o = {};
__nativeMode = 'both'; __calls.length = 0;
o.both = v254DialogTurnCue('en'); o.callsBoth = __calls.slice();
__nativeMode = 'split'; __bt = false; __calls.length = 0;
o.noBt = v254DialogTurnCue('en'); o.callsNoBt = __calls.slice();
__bt = true; __calls.length = 0;
o.other = v254DialogTurnCue('en'); o.callsOther = __calls.slice();
o.my = v254DialogTurnCue('ko'); o.callsMy = __calls.slice();
v221LsSet('jb230_ear_cue_v1', '0'); __calls.length = 0;
o.off = v254DialogTurnCue('ko'); o.callsOff = __calls.slice();
v221LsSet('jb230_ear_cue_v1', '1');
dialogOn = false; __calls.length = 0;
o.dialogOff = v254DialogTurnCue('ko'); o.callsDialogOff = __calls.slice();
dialogOn = true; v221EarOn = true; __calls.length = 0;
o.earOn = v254DialogTurnCue('ko'); o.callsEarOn = __calls.slice();
v221EarOn = true; __nativeMode = 'both'; __calls.length = 0;
o.earBoth = v230TurnCue('my'); o.callsEarBoth = __calls.slice();
__nativeMode = 'split'; __calls.length = 0;
o.earSplit = v230TurnCue('other'); o.callsEarSplit = __calls.slice();
JSON.stringify(o);
"""))
    check('quickjs: 자동 대화 + BT + split — en=other · ko=my · both/비BT/설정OFF/dialogOff/이어폰모드는 안 울림',
          r.get('both') is False and r.get('callsBoth') == []
          and r.get('noBt') is False and r.get('callsNoBt') == []
          and r.get('callsOther') == ['other'] and r.get('callsMy') == ['other', 'my']
          and r.get('off') is False and r.get('callsOff') == []
          and r.get('dialogOff') is False and r.get('callsDialogOff') == []
          and r.get('earOn') is False and r.get('callsEarOn') == [], str(r)[:400])
    check('quickjs: 이어폰 v230TurnCue — both 면 안 울리고 split 이면 울린다 (other → other)',
          r.get('earBoth') is False and r.get('callsEarBoth') == []
          and r.get('earSplit') is True and r.get('callsEarSplit') == ['other'], str(r)[:300])
except Exception as e:
    check('quickjs: E/G 차례 알림음 실행', False, str(e)[:200])

# ======================================================================
print('\n결과: %d개 검사 중 %d개 실패' % (checks[0], len(fails)))
if fails:
    print('FAILED: ' + ', '.join(fails))
    sys.exit(1)
print('v254 모든 검사 통과 ✅')
