# -*- coding: utf-8 -*-
"""v262 검사 — 🔑 June bee v262 (1.0.62) 유튜브 학습 개인 Gemini 키 필수 · Gemini 3.5 Flash-Lite 우선

준 요청 (2026-12-20): "키 없는 사람들은 그냥 사용 못 하게 하자. 기능이 제대로 작동하지 않을 것 같아, Whisper는."
추가 지시: "유료 사용자도 마찬가지." → PRO·무료 체험 여부와 무관하게 예외 없이 본인 개인 Gemini 키(v236YtGemKey) 필수.

 ① 버전: versionCode 262 / versionName 1.0.62 · 1.0.62 9군데 · v262 공지 7개 국어(비한국어 한글 0, v260·v259·v258 위) · esprima · assets 일치
 ② i18n — v262YtGemRequired · v262YtGemBanner · v262YtGemConnectBtn (7개 국어, 비한국어 한글 0)
 ③ index.html UI — #v262YtGemBanner(hidden) + #v262YtGemConnectBtn 이 #v223YtModal 맨 위(#v223YtSearch 앞) · CSS
 ④ index.html JS —
      · v262YtGemHasKey / v262YtGemBannerPaint / v262YtGemConnectOpen(aiConnectOpen) / v262YtGemGate
      · v223YtLoad · v255YtCapBtnClick · v232YtCapStart · v232YtSpkStart · v232YtSpkToggle 맨 앞에서 차단 (PRO·체험 예외 분기 없음)
      · v223YtPaintTexts → 배너 ·  버튼 클릭 → 연결 화면 ·  aiConnectSaveKey/Close/Forget → 배너 갱신
      · v232YtAudioEvent('key_required') · v232YtSentenceFail E17 · v232YtCapStart bridge 'key_required'
 ⑤ Kotlin —
      · YoutubeAudioCaptureService: GEMINI_MODEL = "gemini-3.5-flash-lite" · GEMINI_FALLBACK_MODEL = "gemini-2.5-flash" 1회 폴백
      · WhisperEngine 폴백 완전 제거 (YoutubeAudioCaptureService 안에 WhisperEngine 없음) · 키 없으면 GEMINI_KEY_REQUIRED / FAIL_KEY_REQUIRED(E17)
      · MainActivity.startYtAudioCapture — 키 없으면 "key_required" + dispatchYtAudioEvent(EVENT_KEY_REQUIRED, GEMINI_KEY_REQUIRED)
 ⑥ quickjs — 키 없으면 배너·차단·AI 연결 화면 이동 / PRO·체험 켜져 있어도 차단 / 키 연결 시 통과 / key_required·E17 처리

  python3 tests/v262_yt_gemini_required.py [index.html 경로]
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
CAP_KT = open(os.path.join(JAVA, 'YoutubeAudioCaptureService.kt'), encoding='utf-8').read()

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uac00-\ud7af]')
fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-104s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-104s %s' % (name, detail))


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
                    return src[i:k + 1]
        k += 1
    return src[i:k]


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


def nocomment(s):
    s = re.sub(r'/\*.*?\*/', '', s, flags=re.S)
    s = re.sub(r'(?m)//.*$', '', s)
    return s


print('v262 검사 — 유튜브 학습 개인 Gemini 키 필수 · Gemini 3.5 Flash-Lite 우선 —', path)

# ======================================================================
print('\n[① 버전 · 공지 · 문법 · assets]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 311', vc is not None and int(vc.group(1)) == 311, vc.group(1) if vc else '')
check('gradle versionName 1.0.111', vn is not None and vn.group(1) == '1.0.111', vn.group(1) if vn else '')
check('푸터 1.0.111', '<div class="footver">June bee Version 1.0.111</div>' in html)
check('여행비서 버전 표기 1.0.111', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.111<', html) is not None)
check('appVersion 7개 국어 = 1.0.111 · 1.0.111 정확히 9군데',
      re.search(r"appVersion:\{ko:'June bee Version 1\.0\.111'[^}]*es:'June bee Version 1\.0\.111'\}", html) is not None
      and html.count('1.0.111') == 9, str(html.count('1.0.111')))
check('1.0.58 잔존 0 · 버전 폴백 1.0.111', html.count('1.0.58') == 0 and "ver = '1.0.' + '111'" in html)
cards = re.findall(r'✨ June bee v262 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v262 공지 카드 7개 국어 · 비한국어 6장 한글 0건', len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)], str(len(cards)))
check('v264 공지가 맨 위 · v263 → v262(유튜브 Gemini 키) → v261(책자 대개편) → v260(헤더 정리) → v259(AI 고품질 번역) → v258 카드 순서 · 7개 국어 모두',
      html.count('✨ June bee v264 ') == 7 and html.count('✨ June bee v263 ') == 7 and html.count('✨ June bee v262 ') == 7 and html.count('✨ June bee v261 ') == 7 and html.count('✨ June bee v260 ') == 7 and html.count('✨ June bee v259 ') == 7
      and html.find('✨ June bee v264 ') < html.find('✨ June bee v263 ') < html.find('✨ June bee v262 ') < html.find('✨ June bee v261 ') < html.find('✨ June bee v260 ') < html.find('✨ June bee v259 ') < html.find('✨ June bee v258 ')
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v311 " % lg) in html for lg in LANGS)
      and all(("</span></div><div class=\"ncard\"><b class=\"nttl\">✨ June bee v263 " in html) for lg in LANGS)
      and all(("</span></div><div class=\"ncard\"><b class=\"nttl\">✨ June bee v262 " in html) for lg in LANGS)
      and all(("</span></div><div class=\"ncard\"><b class=\"nttl\">✨ June bee v261 " in html) for lg in LANGS)
      and all(("</span></div><div class=\"ncard\"><b class=\"nttl\">✨ June bee v260 " in html) for lg in LANGS)
      and all(("</span></div><div class=\"ncard\"><b class=\"nttl\">✨ June bee v259 " in html) for lg in LANGS))
ko_card = cards[0] if cards else ''
check('v262 공지 한국어 — Gemini 키 필수 · Whisper 제거 · Gemini 3.5 Flash-Lite · 3.5 실패 시 2.5 Flash · PRO·무료 체험도 동일',
      all(k in ko_card for k in ['Gemini 키', '유튜브 학습', 'Whisper', 'Gemini 3.5 Flash-Lite', 'Gemini 2.5 Flash', 'PRO', '무료 체험']), ko_card[:90])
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
print('\n[② i18n — v262 키 3개 × 7개 국어 (비한국어 한글 0)]')
# ======================================================================
I18N = cut('  var V215_I18N = {', '\n  };', html)
new_keys = ['v262YtGemRequired', 'v262YtGemBanner', 'v262YtGemConnectBtn']
i18n_vals = {}
bad_i18n = []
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
check('v262 i18n 3개 키 × 7개 국어 (비한국어 한글 0)', not bad_i18n, str(bad_i18n[:4]))
check('v262 문구 — 필수 안내 "🎓 유튜브 학습은 무료 개인 Gemini 키를 연결해야 사용할 수 있어요" · 버튼 "🔑 무료 Gemini 키 연결하기"',
      i18n_vals.get('v262YtGemRequired', {}).get('ko') == '🎓 유튜브 학습은 무료 개인 Gemini 키를 연결해야 사용할 수 있어요'
      and i18n_vals.get('v262YtGemConnectBtn', {}).get('ko') == '🔑 무료 Gemini 키 연결하기'
      and '유튜브 학습' in i18n_vals.get('v262YtGemBanner', {}).get('ko', '')
      and all(i18n_vals.get('v262YtGemRequired', {}).get(lg, '').strip() for lg in LANGS))

# ======================================================================
print('\n[③ index.html — 모달 맨 위 배너 · 버튼 · CSS]')
# ======================================================================
yt_mk = cut('<div id="v223YtModal" hidden', '<!-- ==== v223 🎓 유튜브 공유 확인 팝업', html)
check('#v262YtGemBanner hidden + #v262YtGemBannerText + #v262YtGemConnectBtn 이 #v223YtModal 안 맨 위(#v223YtSearch 앞)',
      'id="v262YtGemBanner" hidden' in yt_mk and 'id="v262YtGemBannerText"' in yt_mk
      and 'id="v262YtGemConnectBtn"' in yt_mk
      and yt_mk.find('id="v262YtGemBanner"') < yt_mk.find('id="v223YtSearch"')
      and yt_mk.find('v223mscroll') < yt_mk.find('id="v262YtGemBanner"')
      and '🔑 무료 Gemini 키 연결하기</button>' in yt_mk)
check('CSS — #v262YtGemBanner[hidden]{display:none} · #v262YtGemConnectBtn · v262 주석',
      '#v262YtGemBanner{' in html and '#v262YtGemBanner[hidden]{display:none}' in html
      and '#v262YtGemConnectBtn{display:flex;' in html and 'v262 🔑 유튜브 학습 개인 Gemini 키 필수' in html)

# ======================================================================
print('\n[④ index.html JS 정적 — 게이트 5곳 · 배너 · 연결 · key_required · E17 · PRO 예외 없음]')
# ======================================================================
gate = func_src(html, 'v262YtGemGate')
check('v262YtGemHasKey — v236YtGemKey() 사용', 'v236YtGemKey' in func_src(html, 'v262YtGemHasKey'))
check('v262YtGemBannerPaint — #v262YtGemBanner · hidden = has · v262YtGemBanner / v262YtGemConnectBtn 문구',
      "v215El('v262YtGemBanner')" in func_src(html, 'v262YtGemBannerPaint')
      and 'b.hidden = has' in func_src(html, 'v262YtGemBannerPaint')
      and "v215T('v262YtGemBanner')" in func_src(html, 'v262YtGemBannerPaint')
      and "v215T('v262YtGemConnectBtn')" in func_src(html, 'v262YtGemBannerPaint'))
cop = func_src(html, 'v262YtGemConnectOpen')
check('v262YtGemConnectOpen — aiConnectOpen / #aiConnectModal 로 이동', 'aiConnectOpen' in cop and "v215El('aiConnectModal')" in cop)
check('v262YtGemGate — 키 없으면 안내(v262YtGemRequired) + 상태 줄 + 토스트 + 배너 + AI 연결 화면 · true 반환',
      'v262YtGemHasKey()' in gate and 'v262YtGemRequired' in gate and 'v232YtCapStatusSet' in gate
      and 'v215Toast' in gate and 'v262YtGemBannerPaint' in gate and 'v262YtGemConnectOpen' in gate
      and 'return true;' in gate)
check('PRO·유료·무료 체험 예외 분기 없음 — v262YtGemGate/HasKey/ConnectOpen 어디에도 jbPro/isProMode/Trial/PRO 없음',
      all(x not in gate and x not in func_src(html, 'v262YtGemHasKey') and x not in cop
          for x in ['jbPro', 'isProMode', 'jbRequirePro', 'Trial', 'pro_unlocked', 'PRO', 'proUnlocked', 'v167']))
for fn in ['v223YtLoad', 'v255YtCapBtnClick', 'v232YtCapStart', 'v232YtSpkStart']:
    src = func_src(html, fn)
    m = re.search(r'function\s+' + re.escape(fn) + r'\s*\([^)]*\)\s*\{\s*if\(typeof v262YtGemGate === \'function\' && v262YtGemGate\(true\)\) return false;', src)
    check('%s — 함수 맨 앞에서 v262YtGemGate(true) → false 차단' % fn, bool(m) and 'v262YtGemGate(true)' in src)
tg = func_src(html, 'v232YtSpkToggle')
check('v232YtSpkToggle(스피커 듣기 토글) — 맨 앞에서 v262YtGemGate(true) 차단 (v241 스피커 듣기 포함)', 'v262YtGemGate(true)' in tg and 'v232YtSpkStop(false) : v232YtSpkStart()' in tg)
check('v223YtPaintTexts → v262YtGemBannerPaint (모달 열 때 배너 표시)',
      'v262YtGemBannerPaint' in func_src(html, 'v223YtPaintTexts'))
check("와이어 — on('v262YtGemConnectBtn', 'click' → v262YtGemConnectOpen", "on('v262YtGemConnectBtn', 'click'" in html and 'v262YtGemConnectOpen' in html.split("on('v262YtGemConnectBtn', 'click'")[1][:160])
check('aiConnectSaveKey · aiConnectClose · aiConnectForget → v262YtGemBannerPaint (키 연결/해제 즉시 배너 갱신)',
      'v262YtGemBannerPaint' in func_src(html, 'aiConnectSaveKey')
      and 'v262YtGemBannerPaint' in func_src(html, 'aiConnectClose')
      and 'v262YtGemBannerPaint' in func_src(html, 'aiConnectForget'))
check("v232YtAudioEvent — kind 'key_required' → 안내(GEMINI_KEY_REQUIRED) + 배너 + 연결 화면 · V232_YT_CAP.starting/on=false",
      "kind === 'key_required'" in func_src(html, 'v232YtAudioEvent')
      and 'GEMINI_KEY_REQUIRED' in func_src(html, 'v232YtAudioEvent')
      and 'v262YtGemBannerPaint' in func_src(html, 'v232YtAudioEvent')
      and 'v262YtGemConnectOpen' in func_src(html, 'v232YtAudioEvent'))
check("v232YtCapStart — bridge 가 'key_required' 를 돌려주면 안내 + 연결 화면 · false",
      "r === 'key_required'" in func_src(html, 'v232YtCapStart') and 'v262YtGemConnectOpen' in func_src(html, 'v232YtCapStart'))
sf = func_src(html, 'v232YtSentenceFail')
check('v232YtSentenceFail — E17 허용 · E17 이면 캡처 중지 + 안내 + 배너 + 연결 화면 · 자동 재생 안 함',
      "code !== 'E17'" in sf and "code === 'E17'" in sf and 'v232YtCapStop(true)' in sf
      and 'v262YtGemBannerPaint' in sf and 'v262YtGemConnectOpen' in sf)
check('window.jb262.gem 노출 — hasKey/bannerPaint/connectOpen/gate',
      'window.jb262' in html and 'hasKey: v262YtGemHasKey' in html and 'gate: v262YtGemGate' in html)
check('v236YtGemKey 그대로 — getGemKey() 우선 · localStorage gemini_key_v1 / ai_key_gemini',
      "typeof getGemKey === 'function'" in func_src(html, 'v236YtGemKey')
      and 'gemini_key_v1' in func_src(html, 'v236YtGemKey') and 'ai_key_gemini' in func_src(html, 'v236YtGemKey'))

# ======================================================================
print('\n[⑤ Kotlin — Gemini 3.5 Flash-Lite 우선 + 2.5 Flash 1회 폴백 · Whisper 폴백 제거 · 키 필수]')
# ======================================================================
check('Service — GEMINI_MODEL = "gemini-3.5-flash-lite" · GEMINI_FALLBACK_MODEL = "gemini-2.5-flash"',
      'private const val GEMINI_MODEL = "gemini-3.5-flash-lite"' in CAP_KT
      and 'private const val GEMINI_FALLBACK_MODEL = "gemini-2.5-flash"' in CAP_KT)
gt = nocomment(kt_fun(CAP_KT, 'geminiTranscribe'))
check('geminiTranscribe — 3.5 호출 try/catch → 실패할 때만 geminiRequest(GEMINI_FALLBACK_MODEL, key, body) 로 1회 폴백',
      'try {' in gt and 'geminiRequest(GEMINI_MODEL, key, body)' in gt
      and 'catch (t: Throwable)' in gt and 'geminiRequest(GEMINI_FALLBACK_MODEL, key, body)' in gt
      and gt.count('geminiRequest(GEMINI_FALLBACK_MODEL') == 1
      and gt.find('geminiRequest(GEMINI_MODEL') < gt.find('geminiRequest(GEMINI_FALLBACK_MODEL'))
check('Whisper 폴백 완전 제거 — YoutubeAudioCaptureService.kt 에 WhisperEngine 없음 (transcribe/preload/isReady 전부)',
      'WhisperEngine' not in CAP_KT and 'WhisperEngine.transcribe' not in CAP_KT)
check('상수 — EVENT_KEY_REQUIRED "key_required" · GEMINI_KEY_REQUIRED · FAIL_KEY_REQUIRED = "E17"',
      'const val EVENT_KEY_REQUIRED = "key_required"' in CAP_KT
      and 'const val GEMINI_KEY_REQUIRED = "GEMINI_KEY_REQUIRED"' in CAP_KT
      and 'const val FAIL_KEY_REQUIRED = "E17"' in CAP_KT)
osc = nocomment(kt_fun(CAP_KT, 'onStartCommand'))
check('onStartCommand — startForeground 뒤 effectiveGeminiKey() 비면 dispatchYtAudioEvent(EVENT_KEY_REQUIRED, GEMINI_KEY_REQUIRED) + finishStop(false)',
      'if (effectiveGeminiKey().isEmpty())' in osc
      and 'MainActivity.dispatchYtAudioEvent(EVENT_KEY_REQUIRED, GEMINI_KEY_REQUIRED)' in osc
      and 'finishStop(false)' in osc
      and osc.find('if (effectiveGeminiKey().isEmpty())') < osc.find('running = true')
      and 'WhisperEngine.preload' not in osc)
check('전사 블록 — keySnap 비면 Whisper 없이 return@execute + dispatchYtAudioFail(srcSnap, FAIL_KEY_REQUIRED) · 실패 코드도 E17/E14',
      'if (keySnap.isEmpty())' in CAP_KT and 'dispatchYtAudioFail(srcSnap, FAIL_KEY_REQUIRED)' in CAP_KT
      and 'return@execute' in CAP_KT
      and 'val failCode = if (keySnap.isEmpty()) FAIL_KEY_REQUIRED else FAIL_EMPTY' in CAP_KT
      and 'WhisperEngine' not in CAP_KT)
check('성공 시 dispatchYtAudioSentence(clean, srcSnap, translated, wordsJson) 유지 · empty 응답도 dispatchYtAudioFail',
      'MainActivity.dispatchYtAudioSentence(clean, srcSnap, translated, wordsJson)' in CAP_KT
      and 'MainActivity.dispatchYtAudioFail(srcSnap, failCode)' in CAP_KT and 'else if (still) {' in CAP_KT)
check('알림 문구 — 오프라인 Whisper 표기 제거', '0원 오프라인 Whisper' not in CAP_KT and '내 Gemini 키로 듣는 중' in CAP_KT)
st = kt_fun(MAIN_KT, 'startYtAudioCapture')
check('MainActivity.startYtAudioCapture — aiPrefs 키 보충 뒤 비어 있으면 dispatchYtAudioEvent(EVENT_KEY_REQUIRED, GEMINI_KEY_REQUIRED) + "key_required"',
      'aiPrefs.getString("gemini_key_v1", "")' in st and 'if (ytCaptureGemKey.isBlank())' in st
      and 'dispatchYtAudioEvent(YoutubeAudioCaptureService.EVENT_KEY_REQUIRED, YoutubeAudioCaptureService.GEMINI_KEY_REQUIRED)' in st
      and 'return "key_required"' in st)
check('MainActivity — PRO·체험·결제 여부를 보는 분기 없음 (startYtAudioCapture 안에 pro/trial 없음)',
      all(x not in st for x in ['isPro', 'ProUnlocked', 'trial', 'Trial', 'billing', 'purchase']))
check('DeepgramSpeech.kt · 일반 번역기 WhisperSpeech/WhisperEngine 파일은 그대로 (손대지 않음)',
      os.path.exists(os.path.join(JAVA, 'DeepgramSpeech.kt'))
      and 'class DeepgramSpeech' in open(os.path.join(JAVA, 'DeepgramSpeech.kt'), encoding='utf-8').read()
      and 'class WhisperSpeech' in open(os.path.join(JAVA, 'WhisperSpeech.kt'), encoding='utf-8').read()
      and 'bluetoothMic' in open(os.path.join(JAVA, 'WhisperSpeech.kt'), encoding='utf-8').read())

# ======================================================================
print('\n[⑥ quickjs — 키 없음 차단 · PRO/체험도 동일 · 키 연결 시 통과 · key_required/E17]')
# ======================================================================
pieces = [
    cut('  var V232_YT_FOLD = ', '\n', html),
    cut('  var V232_LS_AUTORESUME = ', '\n', html),
    cut('  var V232_YT_CAP = ', '\n', html),
    cut('  var V232_YT_SPK = ', '\n', html),
    cut('  var V232_YT_CAP_START_TIMEOUT_MS = ', '\n', html),
    cut('  var V232_AUTORESUME_STEPS = ', '\n', html),
]
for fn in ['v236YtGemKey', 'v262YtGemHasKey', 'v262YtGemBannerPaint', 'v262YtGemConnectOpen', 'v262YtGemGate',
           'v223YtLoad', 'v255YtCapGuideHide', 'v255YtCapGuideShow', 'v255YtCapBtnClick',
           'v232YtCapStatusPaint', 'v232YtCapStatusSet', 'v232YtPaintTexts', 'v232YtCancelResume',
           'v232YtCapStart', 'v232YtCapStop', 'v232YtCapToggle', 'v232YtSpkStart', 'v232YtSpkStop', 'v232YtSpkToggle',
           'v232YtAudioEvent', 'v232YtSentenceFail']:
    src = func_src(html, fn)
    if not src:
        print('  !! missing function', fn)
    pieces.append(src)

MOCK_HEAD = r'''
var __I18N = ''' + json.dumps(i18n_vals, ensure_ascii=False) + r''';
var uiLang = 'ko';
function v215T(k, p){
  var m = __I18N[k];
  var s = m ? (m[uiLang] || m.ko || m.en || k) : k;
  if(p){ for(var q in p){ s = s.split('{' + q + '}').join(String(p[q])); } }
  return s;
}
function v215Esc(s){ return String(s == null ? '' : s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }
function v215UiLang(){ return uiLang; }
var __els = {};
function __mkEl(id){
  var e = { id:id, style:{ setProperty:function(k,v){ this[k]=v; } }, _attrs:{}, hidden:false, innerHTML:'', textContent:'', value:'', placeholder:'', title:'', scrollTop:0, disabled:false,
    scrollIntoView:function(){},
    setAttribute:function(k,v){ this._attrs[k]=String(v); }, getAttribute:function(k){ return this._attrs[k] != null ? this._attrs[k] : null; },
    removeAttribute:function(k){ delete this._attrs[k]; },
    classList:{ _c:{}, add:function(k){ this._c[k]=1; }, remove:function(k){ delete this._c[k]; }, toggle:function(k){ if(this._c[k]) delete this._c[k]; else this._c[k]=1; }, contains:function(k){ return !!this._c[k]; } },
    addEventListener:function(){}, querySelector:function(){ return null; }, querySelectorAll:function(){ return []; } };
  return e;
}
function __el(id){ if(!__els[id]) __els[id]=__mkEl(id); return __els[id]; }
['v262YtGemBanner','v262YtGemBannerText','v262YtGemConnectBtn','aiConnectModal',
 'v223YtModal','v223YtStatus','v223YtTitle','v223YtUrl','v223YtUrlRow','v223YtFrame','v223YtCurBox','v223YtBufOverlay','v223YtBufText',
 'v223YtSearch','v223YtSearchBtn','v223YtLoadBtn','v223YtUrlToggle','v223YtTrBtn','v223YtResults',
 'v232YtFoldBtn','v232YtCapBtn','v232YtAutoResumeBtn','v232YtCapStatus','v232YtSpkBtn',
 'v255YtCapGuide','v255YtCapGuideText','v255YtCapGo','v255YtCapCancel','v236YtSrcLang','v236YtToLang'].forEach(__el);
__els['v262YtGemBanner'].hidden = true;
__els['aiConnectModal'].hidden = true;
__els['v255YtCapGuide'].hidden = true;
__els['v223YtUrlRow'].hidden = true;
function v215El(id){ return __els[id] || null; }
var document = { getElementById:function(id){ return __els[id] || null; }, body:{ classList:{ add:function(){}, remove:function(){} } }, createElement:function(){ return __mkEl('x'); }, head:{ appendChild:function(){} } };
var __store = {};
var localStorage = { getItem:function(k){ return __store[k]==null ? null : __store[k]; }, setItem:function(k,v){ __store[k]=String(v); }, removeItem:function(k){ delete __store[k]; } };
var __timers = [], __seq = 0, __toasts = [], __trace = [];
function setTimeout(fn, ms){ var id=++__seq; __timers.push({ id:id, fn:fn, ms:ms, dead:false }); return id; }
function clearTimeout(id){ for(var i=0;i<__timers.length;i++) if(__timers[i].id===id) __timers[i].dead=true; }
function v215Toast(m){ __toasts.push(String(m)); }
function jbTraceJs(s){ __trace.push(String(s)); }
var __aiConnectCalls = 0;
function aiConnectOpen(fromSettings){ __aiConnectCalls++; var m = v215El('aiConnectModal'); if(m) m.hidden = false; return true; }
var __startCalls = [], __startReply = 'asking', __stopCalls = 0;
var AND = { startYtAudioCapture:function(lang, gem, to){ __startCalls.push([lang, gem, to]); return __startReply; }, stopYtAudioCapture:function(){ __stopCalls++; return true; } };
var __parseCalls = 0, __spkKickCalls = 0, __spkListenCalls = 0;
function v223YtParseId(u){ __parseCalls++; return ''; }
function v223YtMountPlayer(){}
function v223YtShowCurBox(){}
function v223YtSetStatus(t){ __els['v223YtStatus'].textContent = String(t == null ? '' : t); }
function v223YtSetTitle(t){ __els['v223YtTitle'].textContent = String(t == null ? '' : t); }
function v223YtFetchCap(){ return { then:function(){} }; }
function v223YtBufHide(){}
function v223YtBufShow(){}
function v232YtFoldPaint(){ return true; }
function v236YtSrcLangNow(){ return 'ko'; }
function v236YtToLangNow(){ return 'en'; }
function v232YtSpkStopTimer(){ return true; }
function v232YtSpkAbortRecog(){ return true; }
function v232YtSpkKick(ms){ __spkKickCalls++; return true; }
function v232YtSpkListen(){ __spkListenCalls++; return true; }
function v232YtErrCode(d){ return ''; }
function v232YtArmResume(){ return true; }
function v232YtArmFailResume(){ return true; }
function v232YtSpkSR(){ return null; }
var window = {};
var speaking = false;
/* PRO·무료 체험을 전부 켠 상태를 흉내 내도 유튜브 학습 키 게이트는 그대로 막아야 한다 */
var jbProUnlocked = function(){ return true; };
var jbProTrialActive = function(){ return true; };
var isProMode = function(){ return true; };
var jbDevProBypass = function(){ return true; };
'''

MOCK_RUN = r'''
function __run(){
  var o = {};
  __store['pro_unlocked_v1'] = '1';
  __store['june_bee_trial_start_ms'] = String(1700000000000);
  /* ① 키 없음 — PRO·체험 켜져 있어도 차단 */
  o.hasKey0 = v262YtGemHasKey();
  o.bannerReturn0 = v262YtGemBannerPaint();
  o.bannerHidden0 = __els['v262YtGemBanner'].hidden;
  o.bannerText = __els['v262YtGemBannerText'].textContent;
  o.connectText = __els['v262YtGemConnectBtn'].textContent;
  o.gate0 = v262YtGemGate(true);
  o.aiAfterGate = __aiConnectCalls;
  o.statusAfterGate = __els['v232YtCapStatus'].textContent;
  o.toastAfterGate = __toasts.length ? __toasts[__toasts.length - 1] : '';
  /* v223YtLoad 막힘 — parseId 조차 호출 안 됨 */
  __aiConnectCalls = 0; __parseCalls = 0;
  o.loadBlocked = v223YtLoad('https://youtu.be/dQw4w9WgXcQ', true);
  o.parseAfterLoad = __parseCalls;
  o.aiAfterLoad = __aiConnectCalls;
  /* v255YtCapBtnClick 막힘 */
  __aiConnectCalls = 0; var g0 = __els['v255YtCapGuide'].hidden;
  o.capBtnBlocked = v255YtCapBtnClick();
  o.guideStaysHidden = __els['v255YtCapGuide'].hidden === g0;
  o.aiAfterCapBtn = __aiConnectCalls;
  /* v232YtCapStart 막힘 — 브리지 호출 0 */
  __aiConnectCalls = 0; __startCalls.length = 0;
  o.capStartBlocked = v232YtCapStart();
  o.startCalls0 = __startCalls.length;
  o.aiAfterCapStart = __aiConnectCalls;
  /* v232YtSpkStart / Toggle 막힘 */
  __aiConnectCalls = 0; __spkKickCalls = 0;
  o.spkStartBlocked = v232YtSpkStart();
  o.spkOn0 = V232_YT_SPK.on;
  o.spkKick0 = __spkKickCalls;
  __aiConnectCalls = 0;
  o.spkToggleBlocked = v232YtSpkToggle();
  o.aiAfterSpkToggle = __aiConnectCalls;
  /* ② 키 연결 — 통과 */
  __store['gemini_key_v1'] = 'TEST_GEMINI_KEY_V259';
  o.hasKey1 = v262YtGemHasKey();
  o.bannerReturn1 = v262YtGemBannerPaint();
  o.bannerHidden1 = __els['v262YtGemBanner'].hidden;
  o.gate1 = v262YtGemGate(true);
  __parseCalls = 0; __aiConnectCalls = 0;
  o.loadWithKey = v223YtLoad('https://youtu.be/dQw4w9WgXcQ', true);
  o.parseWithKey = __parseCalls;
  o.aiWithKey = __aiConnectCalls;
  __startCalls.length = 0; __startReply = 'asking';
  V232_YT_CAP.starting = false; V232_YT_CAP.on = false;
  o.capStartWithKey = v232YtCapStart();
  o.startCallsWithKey = __startCalls.length;
  o.startArgs = __startCalls.length ? __startCalls[0] : null;
  o.startingWithKey = V232_YT_CAP.starting;
  v232YtCapStop(true);
  /* ③ 브리지가 key_required 를 돌려주면 안내 + 연결 화면 */
  __aiConnectCalls = 0; __startCalls.length = 0; __startReply = 'key_required';
  V232_YT_CAP.starting = false; V232_YT_CAP.on = false;
  o.bridgeKeyReq = v232YtCapStart();
  o.bridgeStatus = __els['v232YtCapStatus'].textContent;
  o.bridgeAi = __aiConnectCalls;
  o.bridgeOn = V232_YT_CAP.on; o.bridgeStarting = V232_YT_CAP.starting;
  o.bridgeLastState = V232_YT_CAP.lastState;
  /* ④ 네이티브 key_required 이벤트 — 키가 없는 상태 */
  localStorage.removeItem('gemini_key_v1');
  __toasts.length = 0; __aiConnectCalls = 0;
  __els['v262YtGemBanner'].hidden = true;
  o.evtHandled = v232YtAudioEvent('key_required', 'GEMINI_KEY_REQUIRED');
  o.evtStatus = __els['v232YtCapStatus'].textContent;
  o.evtToast = __toasts.length ? __toasts[__toasts.length - 1] : '';
  o.evtBannerHidden = __els['v262YtGemBanner'].hidden;
  o.evtAi = __aiConnectCalls;
  o.evtLastState = V232_YT_CAP.lastState;
  /* ⑤ E17 자동 재생 안 함 + 캡처 중지 + 연결 화면 */
  __aiConnectCalls = 0; __stopCalls = 0; __toasts.length = 0;
  V232_YT_CAP.on = true; V232_YT_CAP.autoResume = true;
  o.fail17 = v232YtSentenceFail('ko', 'E17');
  o.fail17Status = __els['v232YtCapStatus'].textContent;
  o.fail17Ai = __aiConnectCalls;
  o.fail17On = V232_YT_CAP.on;
  o.fail17StopCalls = __stopCalls;
  o.fail17Trace = __trace.length ? __trace[__trace.length - 1] : '';
  o.fail17Toast = __toasts.length ? __toasts[__toasts.length - 1] : '';
  return JSON.stringify(o);
}
__run();
'''

ctx = quickjs.Context()
ctx.eval(MOCK_HEAD)
ctx.eval('\n'.join(pieces))
r = json.loads(ctx.eval(MOCK_RUN))
print('   quickjs:', json.dumps(r, ensure_ascii=False)[:520])

REQ = '🎓 유튜브 학습은 무료 개인 Gemini 키를 연결해야 사용할 수 있어요'
BTN = '🔑 무료 Gemini 키 연결하기'
check('키 없음 → v262YtGemHasKey false · 배너 보임(hidden false) · 안내/버튼 문구',
      r.get('hasKey0') is False and r.get('bannerReturn0') is True and r.get('bannerHidden0') is False
      and REQ in (r.get('bannerText') or '') and r.get('connectText') == BTN,
      str({k: r.get(k) for k in ['hasKey0', 'bannerReturn0', 'bannerHidden0', 'connectText']}))
check('키 없음 + PRO·무료 체험 켜짐 → v262YtGemGate true · 상태 줄·토스트 안내 · AI 연결 화면 열림', r.get('gate0') is True and r.get('aiAfterGate', 0) >= 1 and REQ in (r.get('statusAfterGate') or '') and REQ in (r.get('toastAfterGate') or ''),
      str({k: r.get(k) for k in ['gate0', 'aiAfterGate', 'statusAfterGate']}))
check('키 없음 → v223YtLoad false · parseId/플레이어 로드 0 · AI 연결 화면 열림',
      r.get('loadBlocked') is False and r.get('parseAfterLoad') == 0 and r.get('aiAfterLoad', 0) >= 1,
      str({k: r.get(k) for k in ['loadBlocked', 'parseAfterLoad', 'aiAfterLoad']}))
check('키 없음 → v255YtCapBtnClick false · 전체 화면 안내도 안 뜸 · AI 연결 화면 열림',
      r.get('capBtnBlocked') is False and r.get('guideStaysHidden') is True and r.get('aiAfterCapBtn', 0) >= 1,
      str({k: r.get(k) for k in ['capBtnBlocked', 'guideStaysHidden', 'aiAfterCapBtn']}))
check('키 없음 → v232YtCapStart false · startYtAudioCapture 호출 0 · AI 연결 화면 열림',
      r.get('capStartBlocked') is False and r.get('startCalls0') == 0 and r.get('aiAfterCapStart', 0) >= 1,
      str({k: r.get(k) for k in ['capStartBlocked', 'startCalls0', 'aiAfterCapStart']}))
check('키 없음 → v232YtSpkStart / v232YtSpkToggle false · 스피커 듣기 시작 안 함 · AI 연결 화면 열림',
      r.get('spkStartBlocked') is False and r.get('spkOn0') is False and r.get('spkKick0') == 0
      and r.get('spkToggleBlocked') is False and r.get('aiAfterSpkToggle', 0) >= 1,
      str({k: r.get(k) for k in ['spkStartBlocked', 'spkOn0', 'spkKick0', 'spkToggleBlocked', 'aiAfterSpkToggle']}))
check('키 연결 → 배너 숨김 · gate false · v223YtLoad 통과(parseId 1회) · AI 연결 화면 안 열림',
      r.get('hasKey1') is True and r.get('bannerReturn1') is False and r.get('bannerHidden1') is True
      and r.get('gate1') is False and r.get('parseWithKey') == 1 and r.get('aiWithKey') == 0,
      str({k: r.get(k) for k in ['hasKey1', 'bannerHidden1', 'gate1', 'parseWithKey', 'aiWithKey']}))
check('키 연결 → v232YtCapStart 통과 · startYtAudioCapture(ko, 키, en) 호출 · starting true',
      r.get('capStartWithKey') is True and r.get('startCallsWithKey') == 1
      and r.get('startArgs') == ['ko', 'TEST_GEMINI_KEY_V259', 'en'] and r.get('startingWithKey') is True,
      str({k: r.get(k) for k in ['capStartWithKey', 'startCallsWithKey', 'startArgs', 'startingWithKey']}))
check('브리지 key_required → v232YtCapStart false · 상태 줄(GEMINI_KEY_REQUIRED) · AI 연결 화면 · on/starting false',
      r.get('bridgeKeyReq') is False and 'GEMINI_KEY_REQUIRED' in (r.get('bridgeStatus') or '')
      and r.get('bridgeAi', 0) >= 1 and r.get('bridgeOn') is False and r.get('bridgeStarting') is False,
      str({k: r.get(k) for k in ['bridgeKeyReq', 'bridgeStatus', 'bridgeAi', 'bridgeLastState']}))
check("v232YtAudioEvent('key_required') → 상태 줄·토스트(GEMINI_KEY_REQUIRED) · 배너 표시 · AI 연결 화면 · lastState key_required",
      r.get('evtHandled') is True and 'GEMINI_KEY_REQUIRED' in (r.get('evtStatus') or '')
      and 'GEMINI_KEY_REQUIRED' in (r.get('evtToast') or '') and r.get('evtBannerHidden') is False
      and r.get('evtAi', 0) >= 1 and r.get('evtLastState') == 'key_required',
      str({k: r.get(k) for k in ['evtHandled', 'evtStatus', 'evtBannerHidden', 'evtAi', 'evtLastState']}))
check('v232YtSentenceFail E17 → 상태 줄(E17) · 토스트 · AI 연결 화면 · 캡처 중지(on false) · trace yt:sentence-fail E17',
      r.get('fail17') is True and 'E17' in (r.get('fail17Status') or '') and r.get('fail17Ai', 0) >= 1
      and r.get('fail17On') is False and r.get('fail17StopCalls', 0) >= 1
      and r.get('fail17Trace') == 'yt:sentence-fail E17',
      str({k: r.get(k) for k in ['fail17', 'fail17Status', 'fail17Ai', 'fail17On', 'fail17Trace']}))

# ======================================================================
print('\n[⑦ 소스 안전 검사 — 기존 번역기/Deepgram/WhisperSpeech 미변경]')
# ======================================================================
for mod in ['DeepgramSpeech.kt', 'WhisperSpeech.kt', 'WhisperEngine.kt', 'MainActivity.kt', 'YoutubeAudioCaptureService.kt']:
    check('%s 존재' % mod, os.path.exists(os.path.join(JAVA, mod)))
dgsrc = open(os.path.join(JAVA, 'DeepgramSpeech.kt'), encoding='utf-8').read()
check('DeepgramSpeech.kt — deepgram 관련 코드 유지 · YoutubeAudioCaptureService 와 분리',
      'deepgram' in dgsrc.lower() and 'YoutubeAudioCaptureService' not in dgsrc)
check('YoutubeAudioCaptureService 에서만 WhisperEngine 제거 — WhisperSpeech.kt 에 WhisperEngine 클래스 유지',
      'object WhisperEngine' in open(os.path.join(JAVA, 'WhisperEngine.kt'), encoding='utf-8').read())

check('업스트림 v259(AI 고품질 번역)·v260(헤더 정리)·v261(책자 대개편) 기능·공지 유지 — v259AiRefineOn · window.jb259 · v259/v260/v261 공지 카드',
      'function v259AiRefineOn(' in html and 'window.jb259' in html and 'jb259_ai_translate_v1' in html
      and html.count('✨ June bee v259 ') == 7 and html.count('✨ June bee v260 ') == 7 and html.count('✨ June bee v261 ') == 7
      and 'class="v256hicon v287packbtn" id="proBtn"' in html)

print('=' * 78)
print('결과: %d개 검사 중 %d개 실패' % (checks[0], len(fails)))
if fails:
    print('FAILED:', ', '.join(fails))
    sys.exit(1)
print('ALL PASS')
