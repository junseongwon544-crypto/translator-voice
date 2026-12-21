# -*- coding: utf-8 -*-
"""v249 검사 — 🎓 유튜브 학습: 빈 전사로 조용히 멈추는 문제 수정 + 📖 글자만 크게 보기

준 제보 (2026-12-20 01:46, v248 스크린샷 · 영상 HShdG35rOlE · 「자막이 없는 영상이에요」)
  · 🎧 영상 자동 멈춤 ON · ⏱️ 이어보기: 꺼짐 · 상태 「🎧 영상 음성 듣는 중 · 한 문장 끝나면 자동 멈춤」
  · 영상이 멈춘 채 아래 번역·노트에 아무것도 안 나옴 → "여기서 멈춰서 아래 번역으로는 안나와"
  · "아예 그럼 전체화면 글자만 나오게 할 순 없어?"

원인 (v236~v248)
  ① YoutubeAudioCaptureService: 문장 끝 → dispatchYtAudioPauseNow() → 전사(Gemini 또는 오프라인 Whisper)가
     빈 값이거나 20초 watchdog 타임아웃이면 dispatchYtAudioFail(srcSnap) → JS v232YtSentenceFail().
  ② v232YtSentenceFail 은 '번역 중' 오버레이만 닫고, ⏱️ 이어보기 ON 일 때만 다시 재생을 예약했다.
     이어보기 꺼짐(스크린샷)이면 영상이 멈춘 채 아무 안내도 없이 그대로 → 조용한 멈춤.
  ③ Gemini HTTP 제한(connect 12초 + read 22초 = 최대 34초)이 전체 watchdog 20초보다 길어, 응답 오기 전에 빈 전사로 실패 처리.
  ④ 내부 오디오 캡처(AudioPlaybackCapture) PCM 을 음량 보정 없이 Whisper 에 넘겨, 작게 들어온 영상 소리는 빈 전사가 되기 쉬움.
  ⑤ v232YtHandleSentence('') 도 오버레이만 닫고 조용히 false.

v249 고침
  ① YoutubeAudioCaptureService.kt
     · FAIL_EMPTY="E14"(빈 전사) · FAIL_TIMEOUT="E15"(20초 시간 초과) · FAIL_MODEL="E16"(Whisper 모델 준비 안 됨)
       → dispatchYtAudioFail(srcSnap, 코드) · Log.w "v249 빈 전사(E14) …" · Log.w "v249 전사 타임아웃 … E15"
     · GEMINI_CONNECT_TIMEOUT_MS 6_000 · GEMINI_READ_TIMEOUT_MS 12_000 (합 18초 < 20초 watchdog)
     · normalizePcm(): peak < 0.5 면 0.85 가 되도록 증폭(최대 24배 · 클리핑 방지) → 전사 전에 적용
     · 빈 결과면 WhisperEngine.isReady() 로 E16/E14 를 가른다
  ② MainActivity.kt — dispatchYtAudioFail(lang, reason) → window.jb232YtSentenceFail(lang, reason)
  ③ index.html / JS
     · v232YtSentenceFail(srcLang, reason): 이유 코드에 맞는 7개 국어 상태 줄 + 토스트
       「🎧 소리는 들었는데 문장을 못 알아들었어요 · 다시 해 볼게요 · 빈 전사(E14)」
       · 이어보기 OFF 여도 v232YtArmFailResume(1200) 로 1.2초 뒤 영상 재생 (이어보기 ON 이면 그 시간 뒤)
       · console.log('[v249] yt sentence fail code=…')
     · v232YtHandleSentence('') → v223YtBufHide + v232YtSentenceFail(srcLang, 'E14')
     · 🔊 발음 듣기 버튼이 캡처 문장(V232_YT_CAP.last · 마지막 노트)도 읽어 준다
  ④ 📖 글자만 크게 보기 — #v249YtTextOnly (📖 글자만 크게 ↔ 🎬 영상 보기) · localStorage jb249_yt_textonly_v1
     · ON: #v223YtModal.v249textonly → .v223ytvidwrap 숨김 · #v223YtCurBox 를 큰 글씨로
       (원문 clamp(24px,7.6vw,34px) + 단어 뜻(v236ytw) · 번역 clamp(20px,6.4vw,28px) · 가운데 정렬 · 46vh 채움)
     · 문장이 없으면 #v249YtBigHint 「📖 문장을 기다리는 중…」 · 있으면 마지막 문장(V223_YT.cur / V232_YT_CAP.last / 노트)
     · 새 문장(v232YtHandleSentence) · 번역 완료(v223YtTranslate) · 노트 이동(v223YtShowNoteBox) 때 자동 갱신
  ⑤ versionCode 263 / versionName 1.0.103 (9군데) · v249 공지 7개 국어 맨 위 · assets 바이트 동일 · esprima

  python3 tests/v249_yt_textonly_empty_sentence.py [index.html 경로]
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
        print('  OK   %-96s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-96s %s' % (name, detail))


def cut(a, b, src=None, start=0):
    if src is None:
        src = html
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


def kt_fun(src, name):
    i = src.find('fun ' + name + '(')
    return brace_from(src, i) if i >= 0 else ''


def nocomment(s):
    s = re.sub(r'/\*.*?\*/', '', s, flags=re.S)
    return re.sub(r'//[^\n]*', '', s)


print('v249 검사 — 유튜브 학습 빈 전사 조용한 멈춤 수정 · 📖 글자만 크게 보기 —', path)

# ======================================================================
print('\n[① 버전 · 공지 · 문법 · assets]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 303', vc is not None and int(vc.group(1)) == 303, vc.group(1) if vc else '')
check('gradle versionName 1.0.103', vn is not None and vn.group(1) == '1.0.103', vn.group(1) if vn else '')
check('푸터 1.0.103', '<div class="footver">June bee Version 1.0.103</div>' in html)
check('여행비서 버전 표기 1.0.103', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.103<', html) is not None)
check('appVersion 7개 국어 = 1.0.103 · 1.0.103 정확히 9군데',
      re.search(r"appVersion:\{ko:'June bee Version 1\.0\.103'[^}]*es:'June bee Version 1\.0\.103'\}", html) is not None
      and html.count('1.0.103') == 9, str(html.count('1.0.103')))
cards = re.findall(r'✨ June bee v249 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v249 공지 카드 7개 국어 · 비한국어 6장 한글 0건',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)], str(len(cards)))
check('v249 공지가 각 언어 맨 위 (v248 카드보다 앞 · lang:\'<div class="ncard">…v249)',
      html.count('✨ June bee v249 ') == 7
      and html.find('✨ June bee v249 ') < html.find('✨ June bee v248 ')
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v303 " % lg) in html for lg in LANGS))
ko_card = cards[0] if cards else ''
check('v249 공지 한국어 — 글자만 크게 보기 · 영상 숨기고 · 큰 글씨 · 빈 전사 · E14 · 1.2초 · 다시 재생',
      all(k in ko_card for k in ['글자만 크게 보기', '영상을 숨기고', '큰 글씨', '빈 전사', 'E14', '1.2초', '다시 재생']),
      ko_card[:70])
check('v249 공지 비한국어에도 text-only · E14 · resume 문구',
      all(any(k in cards[i] for k in ks) for i, ks in [
          (1, ['Text-only', 'Text only', 'E14', 'resumes']),
          (2, ['文字だけ大きく', 'E14', '再生し直']),
          (3, ['只看大字', 'E14', '重新播放']),
          (4, ['ตัวอักษรใหญ่', 'E14', 'เล่นวิดีโอต่อ']),
          (5, ['Chỉ chữ lớn', 'E14', 'phát lại']),
          (6, ['Solo texto grande', 'E14', 'reanuda']),
      ]))
blocks_js = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js, err = True, ''
for bi, b in enumerate(blocks_js):
    try:
        esprima.parseScript(b)
    except Exception as e:
        ok_js = False
        err = 'block %d: %s' % (bi, str(e)[:120])
        break
check('esprima — 모든 <script> 문법 통과 (%d블록)' % len(blocks_js), ok_js, err)
if os.path.exists(ASSETS):
    same = open(ASSETS, 'rb').read() == open(path, 'rb').read()
    check('assets/index.html 가 루트 index.html 과 바이트 동일', same)
else:
    check('assets/index.html 존재', False)

# ======================================================================
print('\n[② YoutubeAudioCaptureService.kt — 이유 코드 · 타임아웃 정렬 · 음량 정규화]')
# ======================================================================
check('실패 이유 코드 상수 — FAIL_EMPTY "E14" · FAIL_TIMEOUT "E15" · FAIL_MODEL "E16"',
      'const val FAIL_EMPTY = "E14"' in CAP_KT and 'const val FAIL_TIMEOUT = "E15"' in CAP_KT
      and 'const val FAIL_MODEL = "E16"' in CAP_KT)
check('GEMINI_TOTAL_TIMEOUT_MS 20초 유지 · CONNECT 6_000 + READ 12_000 = 18초 < 20초 watchdog',
      'private const val GEMINI_TOTAL_TIMEOUT_MS = 20_000L' in CAP_KT
      and 'private const val GEMINI_CONNECT_TIMEOUT_MS = 6_000' in CAP_KT
      and 'private const val GEMINI_READ_TIMEOUT_MS = 12_000' in CAP_KT
      and 'conn.connectTimeout = GEMINI_CONNECT_TIMEOUT_MS' in CAP_KT
      and 'conn.readTimeout = GEMINI_READ_TIMEOUT_MS' in CAP_KT
      and 'connectTimeout = 12000' not in CAP_KT and 'readTimeout = 22000' not in CAP_KT)
check('타임아웃 task → dispatchYtAudioFail(srcSnap, FAIL_TIMEOUT) + Log.w "v249 전사 타임아웃 … E15"',
      'MainActivity.dispatchYtAudioFail(srcSnap, FAIL_TIMEOUT)' in CAP_KT
      and 'v249 전사 타임아웃' in CAP_KT and 'E15' in CAP_KT)
check('빈 결과 → (v259: Whisper 폴백 없음 · 키 없으면 E17 / 그 밖에는 E14) · Log.w "v249 빈 전사($failCode)" · dispatchYtAudioFail(srcSnap, failCode)',
      'WhisperEngine' not in CAP_KT
      and 'val failCode = if (keySnap.isEmpty()) FAIL_KEY_REQUIRED else FAIL_EMPTY' in CAP_KT
      and 'MainActivity.dispatchYtAudioFail(srcSnap, failCode)' in CAP_KT
      and 'v249 빈 전사($failCode)' in CAP_KT)
check('normalizePcm — peak < 0.5 면 0.85 되도록 최대 24배 증폭 · 클리핑 방지 · 전사 전에 적용',
      'private fun normalizePcm(pcm: FloatArray): FloatArray' in CAP_KT
      and 'if (peak <= 0.0001f || peak >= 0.5f) return pcm' in CAP_KT
      and 'val gain = minOf(0.85f / peak, 24f)' in CAP_KT
      and 'val pcm = normalizePcm(framesToFloat(frames, toMs))' in CAP_KT
      and 'v249 조용한 캡처 음량 정규화' in CAP_KT)
check('MainActivity.dispatchYtAudioFail(lang, reason) → window.jb232YtSentenceFail(lang, reason) 두 인자',
      'fun dispatchYtAudioFail(lang: String = "", reason: String = "")' in MAIN_KT
      and 'org.json.JSONObject.quote(lang) + "," + org.json.JSONObject.quote(reason)' in MAIN_KT
      and 'window.jb232YtSentenceFail' in MAIN_KT)

# ======================================================================
print('\n[③ index.html 정적 — 📖 글자만 크게 보기 UI/CSS · 빈 전사 처리]')
# ======================================================================
yt_mk = cut('<div id="v223YtModal"', '<div id="v223YtSharePrompt"', html)
check('모달에 #v249YtTextOnly 버튼(기본 「📖 글자만 크게」 · aria-pressed=false) + #v249YtBigHint hidden',
      'id="v249YtTextOnly"' in yt_mk and '>📖 글자만 크게</button>' in yt_mk
      and 'aria-pressed="false"' in yt_mk
      and 'id="v249YtBigHint" hidden>📖 문장을 기다리는 중…</div>' in yt_mk)
check('버튼·안내 위치 — 자동 멈춤 상태(#v232YtCapStatus) 아래 · 영상(.v223ytvidwrap) 위 · 문장 카드(#v223YtCurBox) 앞',
      yt_mk.find('id="v232YtCapStatus"') < yt_mk.find('id="v249YtTextOnly"') < yt_mk.find('class="v223ytvidwrap"')
      < yt_mk.find('id="v249YtBigHint"') < yt_mk.find('id="v223YtCurBox"'))
check('CSS — .v249textonly 에서 .v223ytvidwrap display:none · #v223YtCurBox 46vh flex 중앙 · 원문 24~34px · 번역 20~28px',
      '#v223YtModal.v249textonly .v223ytvidwrap{display:none}' in html
      and '#v223YtModal.v249textonly #v223YtCurBox{display:flex;flex-direction:column;justify-content:center;min-height:46vh' in html
      and 'font-size:clamp(24px,7.6vw,34px)' in html and 'font-size:clamp(20px,6.4vw,28px)' in html
      and '#v223YtModal.v249textonly #v249YtBigHint[hidden]{display:none}' in html
      and '#v223YtModal.v249textonly #v223YtCurBox[hidden]{display:none}' in html)
check('CSS — 단어 뜻(v236ytwg) 은 큰 글씨에서 작게 clamp(11px,3.3vw,14px) · 가운데 정렬 · 줄바꿈(overflow-wrap:anywhere · keep-all)',
      'text-align:center' in html and '#v223YtModal.v249textonly #v223YtOrig .v236ytwg{font-size:clamp(11px,3.3vw,14px)' in html
      and '#v223YtModal.v249textonly #v223YtOrig{' in html and 'overflow-wrap:anywhere' in html)

I18N = cut('  var V215_I18N = {', '\n  };', html)
new_keys = ['v249YtTextBtn', 'v249YtVideoBtn', 'v249YtBigHint', 'v249YtEmpty', 'v249YtTimeout', 'v249YtModel',
            'v249YtE14', 'v249YtE15', 'v249YtE16']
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
check('v249 i18n %d개 키 × 7개 국어 (비한국어 한글 0)' % len(new_keys), not bad_i18n, str(bad_i18n[:4]))
check('라벨 7개 국어 — 「📖 글자만 크게」 / 「🎬 영상 보기」 / 「📖 문장을 기다리는 중…」',
      i18n_vals.get('v249YtTextBtn', {}).get('ko') == '📖 글자만 크게'
      and i18n_vals.get('v249YtVideoBtn', {}).get('ko') == '🎬 영상 보기'
      and i18n_vals.get('v249YtBigHint', {}).get('ko') == '📖 문장을 기다리는 중…'
      and i18n_vals.get('v249YtTextBtn', {}).get('en', '').startswith('📖'))
check('실패 문구 — 빈 전사 「🎧 소리는 들었는데 문장을 못 알아들었어요 · 다시 해 볼게요」 + 코드 「빈 전사(E14)」',
      i18n_vals.get('v249YtEmpty', {}).get('ko') == '🎧 소리는 들었는데 문장을 못 알아들었어요 · 다시 해 볼게요'
      and i18n_vals.get('v249YtE14', {}).get('ko') == '빈 전사(E14)'
      and 'E15' in i18n_vals.get('v249YtE15', {}).get('ko', '')
      and 'E16' in i18n_vals.get('v249YtE16', {}).get('ko', ''))

sf = func_src(html, 'v232YtSentenceFail')
check('v232YtSentenceFail(srcLang, reason) — 이유 코드 E14/E15/E16 매핑 · 상태 줄(v232YtCapStatusSet) + 토스트(v215Toast)',
      'function v232YtSentenceFail(srcLang, reason)' in html
      and "code !== 'E14' && code !== 'E15' && code !== 'E16'" in sf
      and "'v249YtEmpty'" in sf and "'v249YtTimeout'" in sf and "'v249YtModel'" in sf
      and "'v249YtE14'" in sf and "'v249YtE15'" in sf and "'v249YtE16'" in sf
      and 'v232YtCapStatusSet(msg)' in sf and 'v215Toast(msg)' in nocomment(sf))
check('v232YtSentenceFail — 이어보기 ON 이면 v232YtArmResume · OFF 여도 v232YtArmFailResume(1200) 로 다시 재생 · console.log [v249]',
      'if(V232_YT_CAP.autoResume){ v232YtArmResume(); }' in nocomment(sf)
      and 'v232YtArmFailResume(1200)' in sf and "console.log('[v249] yt sentence fail code='" in sf)
check('v232YtArmFailResume — 1.2초 뒤 playVideo + 오버레이 닫기 · 스피커 듣기면 v232YtSpkKick(350)',
      'function v232YtArmFailResume(ms)' in html
      and 'if(P && P.playVideo) P.playVideo();' in func_src(html, 'v232YtArmFailResume')
      and 'v232YtSpkKick(350)' in func_src(html, 'v232YtArmFailResume')
      and 'ms == null ? 1200 : ms' in func_src(html, 'v232YtArmFailResume'))
hs = nocomment(func_src(html, 'v232YtHandleSentence'))
check('v232YtHandleSentence(\'\') — v223YtBufHide + v232YtSentenceFail(srcLang, \'E14\') (조용히 false 아님)',
      'v232YtSentenceFail(srcLang, \'E14\')' in hs and 'v223YtBufHide();' in hs)
check('window.jb232YtSentenceFail(lang, reason) 2인자 · window.jb232.cap.failResume 노출',
      'window.jb232YtSentenceFail = function(lang, reason){ return v232YtSentenceFail(lang, reason); };' in html
      and 'failResume: v232YtArmFailResume' in html)
check('v249 함수 — v249YtTextOn/TextPaint/ShowLatest/TextSet/TextToggle + window.jb249.yt.textOnly 공개',
      all(('function ' + fn + '(') in html for fn in
          ['v249YtTextOn', 'v249YtTextPaint', 'v249YtLatestSentence', 'v249YtShowLatest', 'v249YtTextSet', 'v249YtTextToggle'])
      and 'window.jb249 = {' in html and 'textOnly: {' in html and 'ls: V249_LS_TEXTONLY' in html
      and "var V249_LS_TEXTONLY = 'jb249_yt_textonly_v1';" in html)
tp = func_src(html, 'v249YtTextPaint')
check('v249YtTextPaint — 모달 v249textonly 토글 · 버튼 라벨/aria/on · 힌트 hidden = ON && 문장 없음',
      "classList.toggle('v249textonly', on)" in tp
      and "v215T(on ? 'v249YtVideoBtn' : 'v249YtTextBtn')" in tp
      and "b.setAttribute('aria-pressed', on ? 'true' : 'false')" in tp
      and 'hint.hidden = !(on && !hasCur)' in tp)
check('v249 훅 — v223YtShowCurBox · v223YtShow · v223YtShowNoteBox · v223YtPaintTexts · v223YtOpen · v232YtHandleSentence · 클릭 연결',
      'v249YtTextPaint' in func_src(html, 'v223YtShowCurBox') and 'v249YtTextPaint' in func_src(html, 'v223YtShow')
      and 'v249YtTextPaint' in func_src(html, 'v223YtShowNoteBox') and 'v249YtTextPaint' in func_src(html, 'v223YtPaintTexts')
      and 'v249YtTextOn()' in func_src(html, 'v223YtOpen') and 'v249YtTextPaint' in func_src(html, 'v232YtHandleSentence')
      and "on('v249YtTextOnly', 'click'" in html)
check('🔊 발음 듣기 — 캡처 문장(V232_YT_CAP.last) · 마지막 노트 폴백 (v249)', 
      'V232_YT_CAP.last' in cut("on('v223YtSpeakBtn'", "on('v236YtSrcLang'", html))

# ======================================================================
print('\n[④ quickjs — 📖 글자만 크게 보기 · 빈 전사 실패 안내/재생 · 이어보기]')
# ======================================================================
i18n_map = {}
for line in I18N.split('\n'):
    m = re.match(r'^    ([A-Za-z0-9_]+):\{(.*)\},?[ \t]*$', line)
    if not m:
        continue
    k, body = m.group(1), m.group(2)
    d = {}
    for lg in LANGS:
        mm = re.search(r"(?:^|[,{ ])%s:'((?:[^'\\]|\\.)*)'" % lg, body)
        if mm:
            d[lg] = mm.group(1).replace("\\'", "'")
    if d:
        i18n_map[k] = d

pieces = [cut('  var V223_YT = {', '\n  };', html) + '\n  };']
for ln in ['  var V223_LS_YT_NOTES = ', '  var V223_LS_YT_TR = ', '  var V223_YT_MAX_NOTES = ',
           '  var V232_YT_FOLD = ', '  var V232_LS_AUTORESUME = ', '  var V232_YT_CAP = ',
           '  var V232_YT_SPK = ', '  var V232_YT_CAP_START_TIMEOUT_MS = ',
           '  var V232_AUTORESUME_STEPS = ', '  var V236_LS_SRCLANG = ', '  var V236_LS_TOLANG = ',
           '  var V236_YT_LANG_ALL = null;', '  var V236_YT_BUF_TIMEOUT_MS = ',
           '  var V249_LS_TEXTONLY = ', '  var V249_YT_TEXT = ']:
    pieces.append(cut(ln, '\n', html))
for fn in ['v223YtLsGet', 'v223YtLsSet', 'v223YtTrOn', 'v223YtPaintTrBtn', 'v223YtTranslate', 'v223YtTime', 'v223YtTimeMs',
           'v223YtNotesLoad', 'v223YtNotesSave', 'v223YtNoteFind', 'v223YtNoteAdd', 'v223YtNotesHtml', 'v223YtNotesPaint',
           'v223YtShowCurBox', 'v223YtShowNoteBox', 'v223YtBufHide', 'v223YtBufShow',
           'v236YtEsc', 'v236YtWordsList', 'v236YtNormTok', 'v236YtWordsText', 'v236YtOrigHtml', 'v236YtOrigPaint',
           'v236YtLangCodes', 'v236YtLangName', 'v236YtSrcLangNow', 'v236YtToLangNow', 'v236YtGemKey', 'v236YtLangPaint',
           'v232YtCapStatusPaint', 'v232YtCapStatusSet', 'v232YtCancelResume', 'v232YtArmResume', 'v232YtArmFailResume',
           'v232YtNormalizeSecs', 'v232YtAutoResumeSecs', 'v232YtAutoResumeOn',
           'v232YtPauseNow', 'v232YtHandleSentence', 'v232YtSentenceFail', 'v232YtChkNone',
           'v249YtTextOn', 'v249YtTextPaint', 'v249YtLatestSentence', 'v249YtShowLatest', 'v249YtTextSet', 'v249YtTextToggle']:
    src = func_src(html, fn)
    if not src:
        if fn == 'v232YtChkNone':
            continue
        print('  !! missing function', fn)
    pieces.append(src)
pieces.append(cut('  V232_YT_CAP.autoResume = v232YtAutoResumeOn();', '}catch(eW232){}', html) + '}catch(eW232){}')
pieces.append(cut('  V249_YT_TEXT.on = v249YtTextOn();', '\n', html))

MOCK_HEAD = r'''
var __I18N = ''' + json.dumps(i18n_map, ensure_ascii=False) + r''';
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
    setAttribute:function(k,v){ this._attrs[k]=String(v); }, getAttribute:function(k){ return this._attrs[k] != null ? this._attrs[k] : null; },
    removeAttribute:function(k){ delete this._attrs[k]; },
    classList:{ _c:{}, add:function(k){ this._c[k]=1; }, remove:function(k){ delete this._c[k]; }, toggle:function(k,f){ if(f === undefined) f = !this._c[k]; if(f) this._c[k]=1; else delete this._c[k]; return !!f; }, contains:function(k){ return !!this._c[k]; } },
    addEventListener:function(){}, querySelector:function(){ return null; }, querySelectorAll:function(){ return []; } };
  return e;
}
function __el(id){ if(!__els[id]) __els[id]=__mkEl(id); return __els[id]; }
['v223YtModal','v249YtTextOnly','v249YtBigHint','v223YtCurBox','v223YtOrig','v223YtTrans','v223YtNotes','v223YtBufOverlay','v223YtBufText','v223YtStatus','v232YtCapStatus','v223YtResults','v232YtFoldBtn','v223YtFrame','v232YtCapBtn','v232YtAutoResumeBtn','v232YtSpkBtn','v236YtSrcLang','v236YtToLang','v223YtTitle','v223YtUrl','v223YtSearch','v223YtSearchBtn','v223YtNotesHeadLab','v223YtClearBtn','v223YtSpeakBtn','v223YtNextBtn'].forEach(__el);
__els['v223YtCurBox'].hidden = true; __els['v223YtBufOverlay'].hidden = true; __els['v223YtTrans'].hidden = true; __els['v249YtBigHint'].hidden = true; __els['v232YtSpkBtn'].hidden = true;
function v215El(id){ return __els[id] || null; }
var document = { getElementById:function(id){ return __els[id] || null; }, body:{ classList:{ add:function(){}, remove:function(){} } }, createElement:function(){ return __mkEl('x'); }, head:{ appendChild:function(){} } };
var __store = {};
var localStorage = { getItem:function(k){ return __store[k]==null ? null : __store[k]; }, setItem:function(k,v){ __store[k]=String(v); }, removeItem:function(k){ delete __store[k]; } };
var __timers = [], __seq = 0, __toasts = [], __logs = [];
function setTimeout(fn, ms){ var id=++__seq; __timers.push({ id:id, fn:fn, ms:ms, dead:false }); return id; }
function clearTimeout(id){ for(var i=0;i<__timers.length;i++) if(__timers[i].id===id) __timers[i].dead=true; }
function setInterval(fn, ms){ return ++__seq; }
function clearInterval(){}
function v215Toast(m){ __toasts.push(String(m)); }
var console = { log: function(m){ __logs.push(String(m)); } };
function __runTimers(maxMs){ for(var i=0;i<__timers.length;i++){ var t=__timers[i]; if(!t.dead && t.ms <= (maxMs==null?99999:maxMs)){ t.dead=true; t.fn(); } } }
var __transCalls = [], __playing = 0, __paused = 0;
function gtxTranslate(q, from, to){
  __transCalls.push([q, from, to]);
  var v = '[번역:' + to + '] ' + q;
  return { then:function(ok){ return ok ? ok(v) : null; } };
}
var AND = null;
var window = {};
var speaking = false;
'''

RUN = r'''
var __out = {};
/* ① 기본 OFF */
v249YtTextPaint();
__out.onDefault = V249_YT_TEXT.on;
__out.btnOff = __els['v249YtTextOnly'].textContent;
__out.pressedOff = __els['v249YtTextOnly'].getAttribute('aria-pressed');
__out.clsOff = __els['v223YtModal'].classList.contains('v249textonly');
__out.hintOffHidden = __els['v249YtBigHint'].hidden;
/* ② 토글 ON — 문장이 아직 없음 → 힌트 */
v249YtTextSet(true, true);
__out.on1 = V249_YT_TEXT.on;
__out.ls1 = localStorage.getItem('jb249_yt_textonly_v1');
__out.btnOn = __els['v249YtTextOnly'].textContent;
__out.pressedOn = __els['v249YtTextOnly'].getAttribute('aria-pressed');
__out.clsOn = __els['v223YtModal'].classList.contains('v249textonly');
__out.hintOnShown = (__els['v249YtBigHint'].hidden === false);
__out.hintText = __els['v249YtBigHint'].textContent;
__out.curHiddenNoSent = __els['v223YtCurBox'].hidden;
/* ③ 새 문장 도착 — 큰 글씨 원문(단어 뜻 포함) + 번역, 힌트 숨김, 노트 저장 */
V223_YT.open = true; V223_YT.videoId = 'HShdG35rOlE'; V223_YT.trOn = true; V223_YT.toLang = 'en'; V223_YT.srcLang = 'ko'; V223_YT.cur = -1;
V223_YT.player = { getCurrentTime:function(){ return 3.0; }, pauseVideo:function(){ __paused++; }, playVideo:function(){ __playing++; }, getPlayerState:function(){ return 1; } };
V232_YT_CAP.on = true; V232_YT_CAP.autoResume = false; V232_YT_CAP.resumeSecs = 0;
window.jb232YtOnSentence('안녕하세요 반가워요.', 'ko', 'Hello, nice to meet you.', '[{"w":"반가워요","g":"nice to meet you"}]');
__out.origAfter = __els['v223YtOrig'].innerHTML;
__out.transAfter = __els['v223YtTrans'].textContent;
__out.curShown = (__els['v223YtCurBox'].hidden === false);
__out.hintHiddenAfterSent = __els['v249YtBigHint'].hidden;
__out.clsStillOn = __els['v223YtModal'].classList.contains('v249textonly');
__out.notesN = JSON.parse(localStorage.getItem('jb223_yt_notes_v1') || '[]').length;
/* ④ Whisper 폴백(번역 없음) → gtx 번역이 완료되면 같은 큰 글씨 #v223YtTrans 가 갱신된다 */
window.jb232YtOnSentence('두 번째 문장입니다.', 'ko', '', '');
__out.orig2 = __els['v223YtOrig'].textContent;
__out.trans2 = __els['v223YtTrans'].textContent;
__out.trans2Hidden = __els['v223YtTrans'].hidden;
/* ⑤ 빈 전사 실패 E14 — 이어보기 OFF 여도 상태·토스트로 알리고 1.2초 뒤 다시 재생 */
var p0 = __playing, t0 = __toasts.length;
v232YtPauseNow();
__out.ovOnFailPause = (__els['v223YtBufOverlay'].hidden === false);
window.jb232YtSentenceFail('ko', 'E14');
__out.failE14Status = __els['v232YtCapStatus'].textContent;
__out.failToast = __toasts[__toasts.length - 1];
__out.failOvHidden = __els['v223YtBufOverlay'].hidden;
__out.playedBeforeTick = __playing - p0;
__runTimers(1200);
__out.playedAfter1200 = __playing - p0;
__out.statusStaysAfterResume = __els['v232YtCapStatus'].textContent;
/* ⑥ 코드별 문구 — E15 시간 초과 · E16 모델 준비 안 됨 · 이유 없으면 E14 */
var b1 = __playing;
window.jb232YtSentenceFail('ko', 'E15');
__out.failE15Status = __els['v232YtCapStatus'].textContent;
window.jb232YtSentenceFail('ko', 'E16');
__out.failE16Status = __els['v232YtCapStatus'].textContent;
window.jb232YtSentenceFail('ko');
__out.failDefaultStatus = __els['v232YtCapStatus'].textContent;
__runTimers(1200); __runTimers(1200); __runTimers(1200);
__out.playedAfterFailCodes = __playing - b1;
/* ⑦ 빈 문장 OnSentence('') 경로 — 상태 줄 E14 · 오버레이 닫힘 · 1.2초 뒤 재생 */
window.jb232YtPauseNow();
var b2 = __playing;
window.jb232YtOnSentence('', 'ko');
__out.emptyStatus = __els['v232YtCapStatus'].textContent;
__out.emptyOvHidden = __els['v223YtBufOverlay'].hidden;
__runTimers(1200);
__out.emptyPlayed = __playing - b2;
__out.failLogs = __logs.slice();
/* ⑧ 이어보기 ON(3초) 이면 3초 뒤 재생 (1.2초 실패 재생은 안 김) */
V232_YT_CAP.autoResume = true; V232_YT_CAP.resumeSecs = 3;
var b3 = __playing;
window.jb232YtSentenceFail('ko', 'E14');
__runTimers(1200);
__out.autoPlayedAt1200 = __playing - b3;
__runTimers(3000);
__out.autoPlayedAt3000 = __playing - b3;
V232_YT_CAP.autoResume = false; V232_YT_CAP.resumeSecs = 0;
/* ⑨ 토글 OFF — 저장 · 클래스 제거 · 힌트 숨김 */
v249YtTextSet(false, true);
__out.lsOff = localStorage.getItem('jb249_yt_textonly_v1');
__out.clsOff2 = __els['v223YtModal'].classList.contains('v249textonly');
__out.btnOff2 = __els['v249YtTextOnly'].textContent;
__out.hintOff2 = __els['v249YtBigHint'].hidden;
/* ⑩ 다시 ON — 문장 카드가 비어 있으면 마지막 노트를 보여 준다 */
__els['v223YtCurBox'].hidden = true; __els['v223YtOrig'].textContent = ''; __els['v223YtOrig'].innerHTML = '';
V223_YT.cur = -1; V232_YT_CAP.last = null;
var nlist = JSON.parse(localStorage.getItem('jb223_yt_notes_v1') || '[]');
nlist[nlist.length - 1].t = '마지막 노트 번역';
localStorage.setItem('jb223_yt_notes_v1', JSON.stringify(nlist));
__out.showLatestOk = v249YtTextSet(true, true);
__out.latestOrig = __els['v223YtOrig'].textContent;
__out.latestTrans = __els['v223YtTrans'].textContent;
__out.latestCurShown = (__els['v223YtCurBox'].hidden === false);
__out.latestHintHidden = __els['v249YtBigHint'].hidden;
/* ⑪ 토글 함수는 반대로 뒤집는다 */
__out.toggleOff = v249YtTextToggle();
__out.toggleOn = v249YtTextToggle();
__out.lsFinal = localStorage.getItem('jb249_yt_textonly_v1');
'''

script = MOCK_HEAD + '\n'.join(pieces) + '\n' + RUN + '\nJSON.stringify(__out);'
o = {}
try:
    esprima.parseScript(MOCK_HEAD + RUN)
    o = json.loads(quickjs.Context().eval(script))
except Exception as exc:
    print('  quickjs 실행 오류:', str(exc)[:500])
    import traceback
    try:
        m = re.search(r'<(?:input|eval)>:(\d+)', str(exc))
        if m:
            ls = script.splitlines(); ln = int(m.group(1))
            print('  line', ln, ':', ls[ln - 1][:200] if 0 < ln <= len(ls) else '')
    except Exception:
        pass
    o = {}

check('quickjs — 기본 OFF · 토글 ON 저장 "1" · 라벨 📖 글자만 크게→🎬 영상 보기 · aria-pressed · 모달 v249textonly',
      o.get('onDefault') is False and o.get('btnOff') == '📖 글자만 크게' and o.get('pressedOff') == 'false'
      and o.get('clsOff') is False and o.get('hintOffHidden') is True
      and o.get('on1') is True and o.get('ls1') == '1' and o.get('btnOn') == '🎬 영상 보기'
      and o.get('pressedOn') == 'true' and o.get('clsOn') is True,
      str([o.get('btnOff'), o.get('btnOn'), o.get('ls1')]))
check('quickjs — 문장이 없으면 #v249YtBigHint 「📖 문장을 기다리는 중…」 표시 · curBox 는 hidden',
      o.get('hintOnShown') is True and o.get('hintText') == '📖 문장을 기다리는 중…' and o.get('curHiddenNoSent') is True)
check('quickjs — 새 문장 → 원문(단어 뜻 ruby 스택) + 번역 : … 표시 · 힌트 숨김 · 클래스 유지 · 노트 저장',
      'v236ytw' in (o.get('origAfter') or '') and 'nice to meet you' in (o.get('origAfter') or '')
      and (o.get('transAfter') or '') == '번역 : Hello, nice to meet you.'
      and o.get('curShown') is True and o.get('hintHiddenAfterSent') is True and o.get('clsStillOn') is True
      and o.get('notesN', 0) >= 1, str(o.get('origAfter'))[:120])
check('quickjs — Whisper 경로(번역 없음)도 gtx 번역 완료 때 같은 큰 글씨 #v223YtTrans 자동 갱신',
      (o.get('orig2') or '') == '"두 번째 문장입니다."'
      and (o.get('trans2') or '') == '번역 : [번역:en] 두 번째 문장입니다.' and o.get('trans2Hidden') is False,
      str(o.get('trans2')))
check('quickjs — 빈 전사 E14: 오버레이 닫힘 · 상태 줄 「소리는 들었는데 문장을 못 알아들었어요 · 다시 해 볼게요 · 빈 전사(E14)」 · 토스트',
      o.get('ovOnFailPause') is True and o.get('failOvHidden') is True
      and (o.get('failE14Status') or '') == '🎧 소리는 들었는데 문장을 못 알아들었어요 · 다시 해 볼게요 · 빈 전사(E14)'
      and (o.get('failToast') or '').endswith('빈 전사(E14)'), str(o.get('failE14Status'))[:80])
check('quickjs — 이어보기 OFF 여도 1.2초 뒤 영상 다시 재생 (멈춘 채 방치 안 함) · 상태 문구는 남아 있음',
      o.get('playedBeforeTick') == 0 and o.get('playedAfter1200') == 1
      and '(E14)' in (o.get('statusStaysAfterResume') or ''), str([o.get('playedBeforeTick'), o.get('playedAfter1200')]))
check('quickjs — 코드별 문구: E15 「전사가 너무 오래 걸렸어요 · … (E15)」 · E16 「음성인식 모델을 … (E16)」 · 이유 없으면 E14 · 마지막 타이머로 다시 재생',
      '전사가 너무 오래 걸렸어요' in (o.get('failE15Status') or '') and '(E15)' in (o.get('failE15Status') or '')
      and '음성인식 모델' in (o.get('failE16Status') or '') and '(E16)' in (o.get('failE16Status') or '')
      and '(E14)' in (o.get('failDefaultStatus') or '') and o.get('playedAfterFailCodes') == 1,
      str([o.get('failE15Status'), o.get('failE16Status'), o.get('playedAfterFailCodes')])[:160])
check('quickjs — jb232YtOnSentence(\'\') → 조용히 끝나지 않고 E14 상태·토스트 + 1.2초 뒤 재생 · console.log [v249]',
      '(E14)' in (o.get('emptyStatus') or '') and o.get('emptyOvHidden') is True and o.get('emptyPlayed') == 1
      and any('[v249] yt sentence fail code=E14' in s for s in (o.get('failLogs') or [])),
      str(o.get('failLogs'))[:120])
check('quickjs — 이어보기 ON(3초) 이면 1.2초가 아니라 3초 뒤 재생 (실패 재생이 이어보기 설정을 무시하지 않음)',
      o.get('autoPlayedAt1200') == 0 and o.get('autoPlayedAt3000') == 1,
      str([o.get('autoPlayedAt1200'), o.get('autoPlayedAt3000')]))
check('quickjs — 토글 OFF 저장 "0" · 라벨 📖 글자만 크게 · 클래스 제거 · 힌트 숨김',
      o.get('lsOff') == '0' and o.get('clsOff2') is False and o.get('btnOff2') == '📖 글자만 크게' and o.get('hintOff2') is True)
check('quickjs — 다시 ON + 문장 없음 → 마지막 노트 원문/번역 표시 · 힌트 숨김 · curBox 표시',
      o.get('showLatestOk') is True and (o.get('latestOrig') or '') == '"두 번째 문장입니다."'
      and (o.get('latestTrans') or '') == '번역 : 마지막 노트 번역' and o.get('latestCurShown') is True
      and o.get('latestHintHidden') is True,
      str([o.get('latestOrig'), o.get('latestTrans')]))
check('quickjs — v249YtTextToggle 이 on↔off 뒤집고 마지막 저장값 "1"',
      o.get('toggleOff') is False and o.get('toggleOn') is True and o.get('lsFinal') == '1')

# ======================================================================
print('\n결과: 통과 %d / %d' % (checks[0] - len(fails), checks[0]))
if fails:
    print('실패 %d개:' % len(fails))
    for f in fails:
        print('  -', f)
    sys.exit(1)
print('ALL PASS')
