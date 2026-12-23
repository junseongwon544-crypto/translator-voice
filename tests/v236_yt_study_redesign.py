# -*- coding: utf-8 -*-
"""v236 검사 — 🎓 유튜브 학습 전면 개편 + 개인 Gemini 키 오디오 전사·번역(없으면 Whisper 폴백)
  · 추천 학습 영상 삭제 · 한 줄 검색(🎤 AI 마이크 + 타이핑 + 🔍 검색) · 한 줄 [🔗 URL][📥 불러오기][🌐 번역 ON/OFF] · 접힌 URL 입력칸
  · 검색 결과 절반 크기(썸네일 58px · 한 줄 제목 · 최대 6개 · 186px 스크롤)
  · 🎧 영상 자동 멈춤 · ⏱️ 이어보기 시간 선택(꺼짐/2/3/5/8초 · localStorage)
  · 영상 정가운데 반투명 버퍼링 스피너 + '번역 중' 오버레이 (성공·실패·빈 값·타임아웃에도 반드시 닫힘)
  · 영상 바로 아래 영상 언어 ▾ → 번역 언어 ▾ · "원문" + 단어 바로 아래 작은 회색 뜻(ruby/Flex 스택) + 번역 : 번역문
  · 버그 수정: 영상 언어(src)를 startYtAudioCapture 로 정확히 전달 · Whisper 빈 값/타임아웃/오류에도 상태 해제
  · v236 추가: 개인 Gemini API 키가 있으면 16kHz mono PCM → WAV base64 → Gemini 2.5 Flash generateContent(inlineData audio/wav)로
    원문 + 핵심 단어 뜻(4~8개) + 전체 번역을 1회 호출로 받고, 키가 없거나 실패하면 오프라인 WhisperEngine 폴백(0원)
  · versionCode 248 / versionName 1.0.140 · v236 공지 7개 국어 맨 위 · esprima · assets 일치

  python3 tests/v236_yt_study_redesign.py [index.html 경로]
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
MAIN_KT = open(os.path.join(JAVA, 'MainActivity.kt'), encoding='utf-8').read() if os.path.exists(os.path.join(JAVA, 'MainActivity.kt')) else ''
CAP_KT = open(os.path.join(JAVA, 'YoutubeAudioCaptureService.kt'), encoding='utf-8').read() if os.path.exists(os.path.join(JAVA, 'YoutubeAudioCaptureService.kt')) else ''

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
NONKO = ['en', 'ja', 'zh', 'th', 'vi', 'es']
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
check('gradle versionCode 340', vc is not None and int(vc.group(1)) == 340, vc.group(1) if vc else '')
check('gradle versionName 1.0.140', vn is not None and vn.group(1) == '1.0.140', vn.group(1) if vn else '')
check('푸터 1.0.140', '<div class="footver">June bee Version 1.0.140</div>' in html)
check('여행비서 버전 표기 1.0.140', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.140<', html) is not None)
check('appVersion 7개 국어 = 1.0.140 · 1.0.140 정확히 9군데',
      re.search(r"appVersion:\{ko:'June bee Version 1\.0\.140'[^}]*es:'June bee Version 1\.0\.140'\}", html) is not None
      and html.count('1.0.140') == 9, str(html.count('1.0.140')))
cards = re.findall(r'✨ June bee v236 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v236 공지 카드 7개 국어 · 비한국어 6장 한국어 0건', len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)], str(len(cards)))
check('v236 공지가 v235 카드보다 앞 · 7개 국어 (v239 카드가 그 위에 붙는다)',
      html.find('✨ June bee v236 ') < html.find('✨ June bee v235 ')
      and html.count('✨ June bee v236 ') == 7
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v340 " % lg) in html for lg in LANGS))
check('v236 공지 한국어 — 유튜브 학습 전면 개편 · 추천 학습 영상 · AI 마이크 · URL · 이어보기 · 번역 중 · 영상 언어 → 번역 언어 · Gemini 2.5 Flash',
      len(cards) == 7 and all(k in cards[0] for k in ['유튜브 학습', '추천 학습 영상', 'AI 마이크', 'URL', '이어보기', '번역 중', '영상 언어', '번역 언어', 'Gemini 2.5 Flash']),
      (cards[0][:80] if cards else ''))

I18N = cut('  var V215_I18N = {', '\n  };', html)
new_keys = ['v223YtLoadBtn', 'v223YtTrOn', 'v223YtTrOff', 'v223YtSearchBtn', 'v223YtUrlToggle',
            'v236YtMic', 'v236YtVoiceNo', 'v236YtSrcLang', 'v236YtToLang', 'v236YtSrcAuto', 'v236YtBuf', 'v236YtTransPrefix',
            'v232YtCapBtn', 'v232YtAutoResume', 'v232YtAutoResumeOff', 'v232YtAutoResumeSecs', 'v232YtCapAutoOn', 'v232YtCapAutoOff']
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
check('v236 i18n %d개 키 × 7개 국어 (비한국어 한글 0)' % len(new_keys), not bad_i18n, str(bad_i18n[:4]))
check('v232YtCapBtn 라벨 7개 국어 = "🎧 영상 자동 멈춤" 계열 간결 라벨 · "(0원 오프라인)" 문구 삭제',
      i18n_vals.get('v232YtCapBtn', {}).get('ko') == '🎧 영상 자동 멈춤'
      and all('0원' not in v and 'offline' not in v.lower() and 'ออฟไลน์' not in v and 'ngoại tuyến' not in v for v in i18n_vals.get('v232YtCapBtn', {}).values())
      and all(i18n_vals.get('v232YtCapBtn', {}).get(lg, '').strip() for lg in LANGS))
check('⏱️ 이어보기 7개 국어 — 꺼짐/2·3·5·8초 옵션 라벨 ({n} 포함)',
      i18n_vals.get('v232YtAutoResumeOff', {}).get('ko', '').startswith('⏱️ 이어보기: 꺼짐')
      and '{n}' in i18n_vals.get('v232YtAutoResumeSecs', {}).get('ko', '') and '{n}' in i18n_vals.get('v232YtAutoResumeSecs', {}).get('en', '')
      and '{n}' in i18n_vals.get('v232YtCapAutoOn', {}).get('ko', ''))
check('🌐 번역 ON/OFF 한 줄 라벨 · 📥 불러오기 · 🔍 검색 · 🔗 URL · 🎤 AI 마이크 · 번역 중 · 번역 : 접두사',
      i18n_vals['v223YtTrOn']['ko'] == '🌐 번역 ON' and i18n_vals['v223YtTrOff']['ko'] == '🌐 번역 OFF'
      and i18n_vals['v223YtLoadBtn']['ko'] == '📥 불러오기' and i18n_vals['v223YtSearchBtn']['ko'] == '🔍 검색'
      and i18n_vals['v223YtUrlToggle']['ko'] == '🔗 URL' and 'AI' in i18n_vals['v236YtMic']['ko']
      and i18n_vals['v236YtBuf']['ko'] == '번역 중' and i18n_vals['v236YtTransPrefix']['ko'] == '번역 : ')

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
print('\n[② 🎓 유튜브 학습 모달 UI — 추천 영상 삭제 · 한 줄 바 · 카운트다운 · 가운데 오버레이 · 언어 선택]')
# ======================================================================
yt_mk = cut('<div id="v223YtModal" hidden', '<!-- ==== v223 🎓 유튜브 공유 확인 팝업', html)
check('추천 학습 영상 삭제 — #v223YtRecChips·v225YtChipsPaint·V225_YT_CHIPS·data-v223-yt-chip 없음',
      'id="v223YtRecChips"' not in html and 'v225YtChipsPaint' not in html
      and 'V225_YT_CHIPS' not in html and 'data-v223-yt-chip' not in html and 'id="v223YtRecChips"' not in yt_mk)
check('검색 줄 — 입력칸(#v223YtSearch) + 🎤 AI 마이크(#v223YtMicBtn) + 🔍 검색(#v223YtSearchBtn) 한 줄',
      all(x in yt_mk for x in ['id="v223YtSearch"', 'id="v223YtMicBtn"', 'id="v223YtSearchBtn"'])
      and yt_mk.find('id="v223YtSearch"') < yt_mk.find('id="v223YtMicBtn"') < yt_mk.find('id="v223YtSearchBtn"'))
check('한 줄 바 — [🔗 URL][📥 불러오기][🌐 번역 ON] 이 같은 .v223yturlrow 안 · URL 입력칸은 #v223YtUrlRow hidden (평소 접힘)',
      all(x in yt_mk for x in ['id="v223YtUrlToggle"', 'id="v223YtLoadBtn"', 'id="v223YtTrBtn"', 'id="v223YtUrlRow" hidden', 'id="v223YtUrl"'])
      and yt_mk.find('class="v223yturlrow"') < yt_mk.find('id="v223YtUrlToggle"') < yt_mk.find('id="v223YtLoadBtn"') < yt_mk.find('id="v223YtTrBtn"')
      and yt_mk.find('id="v223YtTrBtn"') < yt_mk.find('id="v223YtUrlRow" hidden') < yt_mk.find('id="v223YtUrl"'))
check('검색 결과 절반 크기 CSS — 썸네일 58×33 · 한 줄 제목 · 최대 186px 스크롤 · 결과 최대 6개',
      '.v223ytresthumb{flex:0 0 auto;width:58px;height:33px;' in html
      and '.v223ytresults{display:flex;flex-direction:column;gap:5px;margin:0 0 8px;max-height:186px;' in html
      and 'white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' in cut('  .v223ytresttl{', '\n', html)
      and "fin(d.items.slice(0, 6), '');" in html)
check('🎧 영상 자동 멈춤 버튼 + ⏱️ 이어보기 <select> (꺼짐/2/3/5/8초 옵션) · 플레이어 위',
      'id="v232YtCapBtn"' in yt_mk and '>🎧 영상 자동 멈춤</button>' in yt_mk
      and '<select id="v232YtAutoResumeBtn"' in yt_mk
      and all(('value="%d"' % n) in yt_mk for n in [0, 2, 3, 5, 8])
      and yt_mk.find('id="v232YtCapBtn"') < yt_mk.find('class="v223ytvidwrap"'))
vidwrap = cut('<div class="v223ytvidwrap">', '<div id="v223YtCurBox" hidden>', yt_mk)
check('영상 정가운데 버퍼링 오버레이 — .v223ytvidwrap 안 #v223YtBufOverlay hidden + .v223ytspin + #v223YtBufText "번역 중"',
      'id="v223YtBufOverlay" hidden' in vidwrap and 'class="v223ytspin"' in vidwrap and 'id="v223YtBufText">번역 중<' in vidwrap
      and '#v223YtBufOverlay{position:absolute;inset:0;' in html and '@keyframes v223ytspin{' in html)
check('언어 선택 — 영상 바로 아래(플레이어 다음, 원문 카드 앞) #v236YtSrcLang → #v236YtToLang',
      'id="v236YtSrcLang"' in yt_mk and 'id="v236YtToLang"' in yt_mk
      and yt_mk.find('class="v223ytvidwrap"') < yt_mk.find('id="v236YtSrcLang"') < yt_mk.find('id="v236YtToLang"') < yt_mk.find('id="v223YtCurBox" hidden'))
check('원문/번역 카드 — #v223YtOrig 다음 #v223YtTrans (별도 단어 요약 줄 없음 · 단어 뜻은 #v223YtOrig 안 ruby 스택)',
      yt_mk.find('id="v223YtOrig"') < yt_mk.find('id="v223YtTrans"') and 'v223YtWords' not in html)
check('CSS — ruby/Flex 스택 단어 뜻 .v236ytw{display:inline-flex;flex-direction:column;align-items:center} · 작은 회색 .v236ytwg',
      '#v223YtOrig .v236ytw{display:inline-flex;flex-direction:column;align-items:center;' in html
      and '#v223YtOrig .v236ytwg{' in html and 'color:var(--sub)' in cut('  #v223YtOrig .v236ytwg{', '\n', html))

# ======================================================================
print('\n[③ JS 정적 — 언어 선택 · 오버레이 · URL · AI 마이크 · Gemini 키 전달 · 버그 수정]')
# ======================================================================
check('v223YtTranslate — 학습 창 언어(v236YtToLangNow/v236YtSrcLangNow) 사용 · 번역 중에만 v223YtBufShow(true) · 성공/실패 endBuf → v223YtBufHide',
      'v236YtToLangNow' in func_src(html, 'v223YtTranslate') and 'v236YtSrcLangNow' in func_src(html, 'v223YtTranslate')
      and 'v223YtBufShow(true)' in func_src(html, 'v223YtTranslate') and 'v223YtBufHide()' in func_src(html, 'v223YtTranslate')
      and 'function endBuf()' in func_src(html, 'v223YtTranslate') and 'v223YtTranslating' not in nocomment(func_src(html, 'v223YtTranslate')))
check('"번역 하는 중" 별도 상태 줄 삭제 — v232YtPauseNow 는 상태 줄 대신 v223YtBufShow(true) · v223YtShow/HandleSentence 도 v223YtTranslating 텍스트 안 씀',
      'v223YtBufShow(true)' in func_src(html, 'v232YtPauseNow') and 'v232YtCapPaused' not in func_src(html, 'v232YtPauseNow')
      and 'v223YtTranslating' not in nocomment(func_src(html, 'v223YtShow'))
      and 'v223YtTranslating' not in nocomment(func_src(html, 'v232YtHandleSentence')))
check('오버레이 반드시 닫힘 — v223YtOnState 재생(st===1) 시 v223YtBufHide · v223YtClose/Load 도 숨김 · 15초 안전 타이머(V236_YT_BUF_TIMEOUT_MS=15000)',
      'v223YtBufHide' in func_src(html, 'v223YtOnState') and 'v223YtBufHide' in func_src(html, 'v223YtClose')
      and 'v223YtBufHide' in func_src(html, 'v223YtLoad')
      and 'var V236_YT_BUF_TIMEOUT_MS = 15000;' in html and 'setTimeout(function(){' in func_src(html, 'v223YtBufShow'))
check('jb232YtOnSentence(text, lang, translated, words) 4인자 · 빈 문장이면 v223YtBufHide + autoResume 면 v232YtArmResume · window.jb232YtSentenceFail 노출',
      'function v232YtHandleSentence(text, srcLang, preTrans, preWords)' in html
      and 'window.jb232YtOnSentence = function(text, lang, translated, words)' in html
      and 'window.jb232YtSentenceFail' in html and 'function v232YtSentenceFail(srcLang, reason)' in html
      and 'v223YtBufHide();' in nocomment(func_src(html, 'v232YtHandleSentence')))
check('원문/번역 표시 — v236YtTransPrefix + 번역문 · 원문은 "따옴표" · v236YtOrigPaint(s.w, words, trOn) 로 단어 아래 뜻',
      "v215T('v236YtTransPrefix')" in html and 'v236YtOrigPaint' in func_src(html, 'v232YtHandleSentence')
      and 'v236ytw' in func_src(html, 'v236YtOrigHtml') and 'v236ytwg' in func_src(html, 'v236YtOrigHtml')
      and 'function v236YtOrigPaint(text, words, on)' in html)
check('단어 뜻은 words 있는 단어/구만 스택 · 문장부호 섞인 토큰도 정규화 매칭 · 번역 OFF 면 뜻 숨김(html null → textContent)',
      'v236YtNormTok' in func_src(html, 'v236YtOrigHtml') and 'phrases' in func_src(html, 'v236YtOrigHtml')
      and 'var list = on ? v236YtWordsList(words) : [];' in func_src(html, 'v236YtOrigHtml')
      and 'og.textContent' in func_src(html, 'v236YtOrigPaint'))
check('v223YtLoad — 자막 언어(d.lang)를 영상 언어 선택칸에 반영 · v236YtLangPaint 호출',
      'v236YtSetSrcLang' in func_src(html, 'v223YtLoad') and 'v236YtLangPaint' in func_src(html, 'v223YtLoad'))
check('v236YtLangPaint — #v236YtSrcLang(자동 감지 포함) · #v236YtToLang(번역 언어) 옵션 채움 · LANGS+ALL_LANGS 92개 언어',
      'v215El(\'v236YtSrcLang\')' in func_src(html, 'v236YtLangPaint') and 'v215El(\'v236YtToLang\')' in func_src(html, 'v236YtLangPaint')
      and 'LANGS' in func_src(html, 'v236YtLangCodes') and 'ALL_LANGS' in func_src(html, 'v236YtLangCodes'))
check('v223Wire — 🔗 URL 토글 · 🎤 AI 마이크 · v236YtSrcLang/v236YtToLang change · v232YtAutoResumeBtn change 연결',
      "on('v223YtUrlToggle', 'click'" in html and "on('v223YtMicBtn', 'click'" in html
      and "on('v236YtSrcLang', 'change'" in html and "on('v236YtToLang', 'change'" in html
      and "on('v232YtAutoResumeBtn', 'change'" in html)
check('v232YtCapStart 버그 수정 — V223_YT.lang(자막 언어) 대신 v236YtSrcLangNow()(영상 언어 src) 를 넘김 · 개인 Gemini 키(v236YtGemKey)·번역 언어(to) 도 함께',
      'v236YtSrcLangNow' in func_src(html, 'v232YtCapStart') and 'v236YtGemKey' in func_src(html, 'v232YtCapStart')
      and 'N.startYtAudioCapture(lg, gk, to)' in func_src(html, 'v232YtCapStart')
      and 'V223_YT.lang' not in nocomment(func_src(html, 'v232YtCapStart')))
check('v236YtGemKey — getGemKey() 있으면 우선 · 없으면 localStorage gemini_key_v1 / ai_key_gemini (사용자 개인 키)',
      "typeof getGemKey === 'function'" in func_src(html, 'v236YtGemKey') and 'gemini_key_v1' in func_src(html, 'v236YtGemKey')
      and 'ai_key_gemini' in func_src(html, 'v236YtGemKey'))
check('AI 마이크 검색 — window.SpeechRecognition/webkitSpeechRecognition · 결과를 #v223YtSearch 에 넣고 v225YtSearchRun 실행 · 미지원 토스트',
      'SpeechRecognition' in func_src(html, 'v236YtSearchVoice') and 'v225YtSearchRun(got)' in func_src(html, 'v236YtSearchVoice')
      and "v215El('v223YtSearch')" in func_src(html, 'v236YtSearchVoice') and 'v236YtVoiceNo' in func_src(html, 'v236YtSearchVoice'))
check('⏱️ 이어보기 — 단계 [0,2,3,5,8] · 예전 "1" 은 3초로 이전 · v232YtArmResume 은 resumeSecs*1000 ms 타이머 · localStorage',
      'var V232_AUTORESUME_STEPS = [0, 2, 3, 5, 8];' in html and 'if(n === 1) return 3;' in html
      and '(V232_YT_CAP.resumeSecs || 3) * 1000' in func_src(html, 'v232YtArmResume')
      and 'v223YtLsSet(V232_LS_AUTORESUME, String(secs))' in func_src(html, 'v232YtAutoResumeSet'))
check('v236 언어 변경 시 캡처 중에도 네이티브 반영 — v236YtApplyAudioOptions → AND.setYtAudioOptions · Native 래퍼',
      'setYtAudioOptions' in func_src(html, 'v236YtApplyAudioOptions')
      and 'Native.setYtAudioOptions' in html)
check('v225YtSearchRun 결과 6개 제한 유지 · v236YtLoadClick 은 빈 URL 이면 🔗 URL 입력칸을 펼친다',
      "fin(d.items.slice(0, 6), '');" in func_src(html, 'v225YtSearchRun')
      and 'v236YtUrlToggle(true)' in func_src(html, 'v236YtLoadClick'))

# ======================================================================
print('\n[④ Android — 개인 Gemini 키 우선(Gemini 2.5 Flash 오디오 WAV) · 없으면 Whisper 폴백 · 빈 값/타임아웃/오류에도 상태 해제]')
# ======================================================================
check('Service — EXTRA_TO_LANG/EXTRA_GEM_KEY · liveLangTag/liveToLang/liveGemKey · setOptions · start(..., lang, toLang, gemKey)',
      'const val EXTRA_TO_LANG' in CAP_KT and 'const val EXTRA_GEM_KEY' in CAP_KT
      and 'var liveLangTag' in CAP_KT and 'var liveToLang' in CAP_KT and 'var liveGemKey' in CAP_KT
      and 'fun setOptions(srcLang: String?, toLang: String?, gemKey: String?)' in CAP_KT
      and 'fun start(ctx: Context, resultCode: Int, data: Intent, lang: String, toLang: String = "", gemKey: String = "")' in CAP_KT)
check('Service — (v259) 개인 Gemini 키로 Gemini 3.5 Flash-Lite 우선(실패 시 Gemini 2.5 Flash 1회 폴백) generateContent · 16kHz mono PCM → WAV → Base64 · inlineData mimeType audio/wav',
      'GEMINI_MODEL = "gemini-3.5-flash-lite"' in CAP_KT and 'GEMINI_FALLBACK_MODEL = "gemini-2.5-flash"' in CAP_KT
      and 'https://generativelanguage.googleapis.com/v1beta/models/$model:generateContent?key=' in CAP_KT
      and 'Base64.encodeToString(wav, Base64.NO_WRAP)' in CAP_KT
      and 'put("inlineData", JSONObject().put("mimeType", "audio/wav").put("data", b64))' in CAP_KT
      and 'private fun wavFromPcm16(pcm: ByteArray): ByteArray' in CAP_KT and 'private fun pcm16FromFloats(pcm: FloatArray): ByteArray' in CAP_KT)
check('Gemini 프롬프트 — 원문 받아쓰기 + 핵심 단어 4~8개 단어 뜻(words w/g) + 전체 번역(translation) 을 JSON 한 번에 · doTranslate 일 때만',
      '"2) Translate the transcript' in CAP_KT and '3) Pick 4 to 8 key words' in CAP_KT
      and '\\"words\\":[{\\"w\\":' in CAP_KT and 'val doTranslate = to != "auto" && to.isNotEmpty() && to != src' in CAP_KT)
check('parseGeminiJson — text/translation/words 배열 파싱 · w 와 g 둘 다 있는 것 최대 8개 · 코드 펜스 제거',
      'val wordsIn = o.optJSONArray("words")' in CAP_KT and 'if (clean.length() >= 8) break' in CAP_KT
      and 'removePrefix("```json")' in CAP_KT and 'Triple(text, tr, if (clean.length() > 0) clean.toString() else "")' in CAP_KT)
check('(v259) 개인 키 — 기기의 jb_ai_prefs(gemini_key_v1 · ai_key_gemini) 폴백 · 키 없으면 Whisper 폴백 없이 GEMINI_KEY_REQUIRED(E17) 안내',
      'effectiveGeminiKey' in CAP_KT and 'getSharedPreferences("jb_ai_prefs"' in CAP_KT
      and '"gemini_key_v1"' in CAP_KT and 'WhisperEngine' not in CAP_KT
      and 'GEMINI_KEY_REQUIRED' in CAP_KT and 'FAIL_KEY_REQUIRED' in CAP_KT)
check('실패/빈 값/타임아웃에도 상태 해제 — GEMINI_TOTAL_TIMEOUT_MS 20초 watchdog · dispatchYtAudioFail · 빈 결과도 dispatchYtAudioFail',
      'GEMINI_TOTAL_TIMEOUT_MS = 20_000L' in CAP_KT and 'watchdogHandler.postDelayed(timeoutTask' in CAP_KT
      and 'MainActivity.dispatchYtAudioFail(srcSnap, FAIL_TIMEOUT)' in CAP_KT
      and 'MainActivity.dispatchYtAudioFail(srcSnap, failCode)' in CAP_KT and 'else if (still) {' in CAP_KT
      and 'watchdogHandler.removeCallbacksAndMessages(null)' in CAP_KT)
check('성공 시 dispatchYtAudioSentence(clean, srcSnap, translated, wordsJson) · Whisper 폴백이면 wordsJson 빈 문자열',
      'MainActivity.dispatchYtAudioSentence(clean, srcSnap, translated, wordsJson)' in CAP_KT
      and 'wordsJson = ""' in CAP_KT)
check('Service — Deepgram 없음 · 유일한 https 는 개인 Gemini 키 경로(generativelanguage.googleapis.com)뿐',
      'Deepgram' not in nocomment(CAP_KT) and 'deepgram' not in nocomment(CAP_KT)
      and [u for u in re.findall(r'https://[A-Za-z0-9./_-]+', nocomment(CAP_KT)) if 'generativelanguage.googleapis.com' not in u] == [])
check('MainActivity — startYtAudioCapture(lang, gemKey, toLang) · setYtAudioOptions · 키 비면 aiPrefs(gemini_key_v1/ai_key_gemini) 로 채움',
      'fun startYtAudioCapture(lang: String?, gemKey: String?, toLang: String?): String' in MAIN_KT
      and 'fun setYtAudioOptions(srcLang: String?, toLang: String?, gemKey: String?): Boolean' in MAIN_KT
      and 'aiPrefs.getString("gemini_key_v1", "")' in MAIN_KT and 'aiPrefs.getString("ai_key_gemini", "")' in MAIN_KT)
check('MainActivity — dispatchYtAudioSentence(text, lang, translated, wordsJson) 4인자 · dispatchYtAudioFail → window.jb232YtSentenceFail',
      'fun dispatchYtAudioSentence(text: String, lang: String, translated: String = "", wordsJson: String = "")' in MAIN_KT
      and 'fun dispatchYtAudioFail(lang: String = "", reason: String = "")' in MAIN_KT
      and 'window.jb232YtSentenceFail' in MAIN_KT
      and 'org.json.JSONObject.quote(wordsJson)' in MAIN_KT)
check('MainActivity — REQ_YT_CAPTURE → YoutubeAudioCaptureService.start(this, resultCode, data, ytCaptureLang, ytCaptureToLang, ytCaptureGemKey)',
      'YoutubeAudioCaptureService.start(this, resultCode, data, ytCaptureLang, ytCaptureToLang, ytCaptureGemKey)' in MAIN_KT
      and 'YoutubeAudioCaptureService.setOptions(ytCaptureLang, ytCaptureToLang, ytCaptureGemKey)' in MAIN_KT)
check('JobService 캡처 경로에 Deepgram 없음',
      'Deepgram' not in (MAIN_KT.split('fun startYtAudioCapture(lang: String?, gemKey: String?, toLang: String?): String {')[1].split('\n        }\n')[0] if 'fun startYtAudioCapture(lang: String?, gemKey: String?, toLang: String?): String {' in MAIN_KT else ''))

# ======================================================================
print('\n[⑤ quickjs — ✅ UI 동작 · 오버레이 · 언어 선택 · 단어 뜻 · 이어보기 · AI 마이크 · 검색]')
# ======================================================================
i18n_map = {k: i18n_vals.get(k, {}) for k in i18n_vals}
for extra in ['v223YtTrOn', 'v223YtTrOff', 'v223YtLoadBtn', 'v223YtSearchBtn', 'v223YtUrlToggle', 'v223YtSearchPh',
              'v223YtSearching', 'v223YtSearchEmpty', 'v223YtSearchFail', 'v223YtSearchNeed', 'v223YtOpenVideo',
              'v232YtFold', 'v232YtUnfold', 'v232YtCapOn', 'v232YtCapStopped', 'v232YtCapNoApp', 'v232YtCapDenied',
              'v232YtCapUnsupported', 'v232YtCapSilent', 'v232YtCapError']:
    if extra in i18n_map:
        continue
    m = re.search(r'\n    %s:\{([^\n]*)\},?[ \t]*\n' % re.escape(extra), I18N)
    if m:
        d = {}
        for lg in LANGS:
            mm = re.search(r"(?:^|[,{ ])%s:'((?:[^'\\]|\\.)*)'" % lg, m.group(1))
            if mm:
                d[lg] = mm.group(1).replace("\\'", "'")
        i18n_map[extra] = d

pieces = [cut('  var V223_YT = {', '\n  };', html) + '\n  };']
for ln in ['  var V223_LS_YT_NOTES = ', '  var V223_LS_YT_TR = ', '  var V223_YT_MAX_NOTES = ',
           '  var V232_YT_FOLD = ', '  var V232_LS_AUTORESUME = ', '  var V232_YT_CAP = ',
           '  var V232_YT_SPK = ', '  var V232_YT_CAP_START_TIMEOUT_MS = ',
           '  var V232_AUTORESUME_STEPS = ', '  var V236_LS_SRCLANG = ', '  var V236_LS_TOLANG = ',
           '  var V236_YT_LANG_ALL = null;', '  var V236_YT_BUF_TIMEOUT_MS = ', '  var v236YtVoiceRecog = null',
           '  var V225_YT_SEARCH = {', '  var v225YtSeq = 0;', '  var V223_YT_WORKER = ']:
    pieces.append(cut(ln, '\n', html))

for fn in ['v223YtLsGet', 'v223YtLsSet', 'v223YtTrOn', 'v223YtPaintTrBtn', 'v223YtTranslate', 'v223YtTime', 'v223YtTimeMs',
           'v223YtNotesLoad', 'v223YtNotesSave', 'v223YtNoteFind', 'v223YtNoteAdd', 'v223YtNotesHtml', 'v223YtNotesPaint',
           'v223YtBufHide', 'v223YtBufShow', 'v223YtOnState', 'v223YtIndexAt', 'v223YtTickStart', 'v223YtTickStop', 'v223YtTickKick',
           'v236YtEsc', 'v236YtWordsList', 'v236YtNormTok', 'v236YtWordsText', 'v236YtOrigHtml', 'v236YtOrigPaint',
           'v236YtLangCodes', 'v236YtLangName', 'v236YtSrcLangNow', 'v236YtToLangNow', 'v236YtGemKey',
           'v236YtLangPaint', 'v236YtSetSrcLang', 'v236YtSetToLang', 'v236YtApplyAudioOptions', 'v236YtRetranslateCurrent', 'v236YtSrcChanged', 'v236YtToChanged',
           'v236YtUrlPaint',
           'v236YtUrlToggle', 'v236YtLoadClick',
           'v236YtSearchVoicePaint', 'v236YtSearchVoiceStop', 'v236YtSearchVoice',
           'v232YtFoldPaint', 'v232YtFoldToggle', 'v232YtScrollToPlayer', 'v232YtAfterPick',
           'v232YtNormalizeSecs', 'v232YtAutoResumeSecs', 'v232YtAutoResumeOn', 'v232YtCapStatusPaint', 'v232YtCapStatusSet', 'v232YtPaintTexts',
           'v232YtCancelResume', 'v232YtArmResume', 'v232YtAutoResumeSet', 'v232YtAutoResumeToggle',
           'v232YtCapStart', 'v232YtCapStop', 'v232YtCapToggle', 'v232YtAudioEvent',
           'v232YtPauseNow', 'v232YtHandleSentence', 'v232YtSentenceFail', 'v232YtErrCode',
           'v232YtSpkSR', 'v232YtSpkLangTag', 'v232YtSpkPlaying', 'v232YtSpkAbortRecog', 'v232YtSpkStopTimer',
           'v232YtSpkKick', 'v232YtSpkStart', 'v232YtSpkStop', 'v232YtSpkToggle', 'v232YtSpkListen', 'v232YtSpkCommit',
           'v225YtResultsHtml', 'v225YtResultsPaint', 'v225YtSearchRun', 'v225YtResultsClick']:
    src = func_src(html, fn)
    if not src:
        print('  !! missing function', fn)
    pieces.append(src)
pieces.append(cut('  V232_YT_CAP.autoResume = v232YtAutoResumeOn();', '}catch(eW232){}', html) + '}catch(eW232){}')

MOCK_HEAD = r'''
var __I18N = ''' + json.dumps(i18n_map, ensure_ascii=False) + r''';
var uiLang = 'ko';
var LANGS = [{code:'ko',name:'한국어',speak:'ko-KR'},{code:'en',name:'영어',speak:'en-US'},{code:'ja',name:'일본어',speak:'ja-JP'},{code:'zh',name:'중국어',speak:'zh-CN'},{code:'th',name:'태국어',speak:'th-TH'},{code:'vi',name:'베트남어',speak:'vi-VN'},{code:'es',name:'스페인어',speak:'es-ES'}];
var ALL_LANGS = [{code:'fr',name:'프랑스어',speak:'fr-FR'}];
function langInfo(code){ for(var i=0;i<LANGS.length;i++) if(LANGS[i].code===code) return LANGS[i]; return {code:code, speak:code}; }
function langDisplayName(code, loc){ for(var i=0;i<LANGS.length;i++) if(LANGS[i].code===code) return LANGS[i].name; return code; }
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
    scrollIntoView:function(o){ __scrolled.push(id + ':' + (o && o.behavior)); }, focus:function(){ __focused.push(id); },
    setAttribute:function(k,v){ this._attrs[k]=String(v); }, getAttribute:function(k){ return this._attrs[k] != null ? this._attrs[k] : null; },
    removeAttribute:function(k){ delete this._attrs[k]; },
    classList:{ _c:{}, add:function(k){ this._c[k]=1; }, remove:function(k){ delete this._c[k]; }, toggle:function(k,f){ if(f === undefined) f = !this._c[k]; if(f) this._c[k]=1; else delete this._c[k]; return !!f; }, contains:function(k){ return !!this._c[k]; } },
    addEventListener:function(){}, querySelector:function(){ return null; }, querySelectorAll:function(){ return []; } };
  return e;
}
function __el(id){ if(!__els[id]) __els[id]=__mkEl(id); return __els[id]; }
['v223YtResults','v232YtFoldBtn','v223YtStatus','v223YtFrame','v232YtCapBtn','v232YtAutoResumeBtn','v232YtCapStatus','v223YtCurBox','v223YtOrig','v223YtTrans','v223YtNotes','dialogBtn','v223YtUrl','v223YtSearch','v223YtSearchBtn','v223YtMicBtn','v223YtUrlToggle','v223YtUrlRow','v223YtBufOverlay','v223YtBufText','v236YtSrcLang','v236YtToLang','v223YtTrBtn','v223YtLoadBtn','v223YtTitle'].forEach(__el);
__els['v223YtUrlRow'].hidden = true; __els['v223YtBufOverlay'].hidden = true; __els['v223YtTrans'].hidden = true; __els['v223YtCurBox'].hidden = true;
function v215El(id){ return __els[id] || null; }
var document = { getElementById:function(id){ return __els[id] || null; }, body:{ classList:{ add:function(){}, remove:function(){} } }, createElement:function(){ return __mkEl('x'); }, head:{ appendChild:function(){} } };
var __store = {};
var localStorage = { getItem:function(k){ return __store[k]==null ? null : __store[k]; }, setItem:function(k,v){ __store[k]=String(v); }, removeItem:function(k){ delete __store[k]; } };
var __timers = [], __seq = 0, __toasts = [], __scrolled = [], __focused = [], __fetchCalls = [];
function setTimeout(fn, ms){ var id=++__seq; __timers.push({ id:id, fn:fn, ms:ms, dead:false }); return id; }
function clearTimeout(id){ for(var i=0;i<__timers.length;i++) if(__timers[i].id===id) __timers[i].dead=true; }
function setInterval(fn, ms){ return ++__seq; }
function clearInterval(){}
function v215Toast(m){ __toasts.push(String(m)); }
function __runTimers(maxMs){ for(var i=0;i<__timers.length;i++){ var t=__timers[i]; if(!t.dead && t.ms <= (maxMs==null?99999:maxMs)){ t.dead=true; t.fn(); } } }
function __pendingTimer(){ for(var i=__timers.length-1;i>=0;i--) if(!__timers[i].dead) return __timers[i]; return null; }
var __gtxMode = 'ok', __gtxPending = null;
function gtxTranslate(q, from, to){
  __transCalls.push([q, from, to]);
  if(__gtxMode === 'reject') return { then:function(ok,bad){ if(bad) return bad(new Error('fail')); return null; } };
  if(__gtxMode === 'hang') return { then:function(){ return null; } };
  if(__gtxMode === 'defer') return { then:function(ok){ __gtxPending = ok; return null; } };
  if(__gtxMode === 'empty') return { then:function(ok){ return ok ? ok('') : null; } };
  var v = '[번역:' + to + '] ' + q;
  return { then:function(ok){ return ok ? ok(v) : null; } };
}
var __transCalls = [], __playing = 0, __paused = 0;
var AND = null;
var window = {};
var v221EarOn = false;
function __thenable(v){ return { then:function(ok, bad){ var out; try{ out = ok ? ok(v) : v; }catch(e){ if(bad) return bad(e); throw e; } if(out && typeof out.then === 'function') return out; return __thenable(out); } }; }
var __searchItems = [];
function fetch(url, opts){
  __fetchCalls.push(String(url));
  var r = { ok:true, items: __searchItems };
  return __thenable({ ok:true, json:function(){ return __thenable(r); } });
}
var __SRInstances = [];
function SpeechRecognition(){
  var self = this; this.lang = ''; this.interimResults = false; this.continuous = false; this.started = false;
  __SRInstances.push(this);
  this.start = function(){ self.started = true; };
  this.stop = function(){ self.started = false; if(self.onend) self.onend(); };
  this.fireResult = function(txt){ if(self.onresult) self.onresult({ results:[[{ transcript: txt }]] }); if(self.onend) self.onend(); };
}
window.SpeechRecognition = SpeechRecognition;
'''

RUN = r'''
var __out = {};
/* ① 🔗 URL 토글 — 처음엔 접힘 → 누르면 펼침(aria-expanded true) */
v236YtUrlPaint();
__out.urlRowHidden0 = __els['v223YtUrlRow'].hidden;
v236YtUrlToggle();
__out.urlRowOpen1 = !__els['v223YtUrlRow'].hidden;
__out.urlAria1 = __els['v223YtUrlToggle'].getAttribute('aria-expanded');
__out.urlText = __els['v223YtUrlToggle'].textContent;
v236YtUrlToggle();
__out.urlRowHidden2 = __els['v223YtUrlRow'].hidden;
/* 빈 URL 로 📥 불러오기 → URL 칸 펼침 */
__els['v223YtUrl'].value = '';
__out.loadEmptyRet = v236YtLoadClick();
__out.loadEmptyOpened = !__els['v223YtUrlRow'].hidden;
/* ② 🎤 AI 마이크 검색 — 말하면 입력칸에 적고 바로 검색 */
__searchItems = [];
for(var i=0;i<10;i++) __searchItems.push({ id:'vid' + i + '00000', title:'영상 ' + i, channel:'채널', duration:'1:00' });
var mic0 = __els['v223YtMicBtn'];
__out.voiceRet = v236YtSearchVoice();
__out.voiceListeningIcon = __els['v223YtMicBtn'].textContent;
__out.voiceLang = __SRInstances.length ? __SRInstances[__SRInstances.length-1].lang : '';
__SRInstances[__SRInstances.length-1].fireResult('영어 회화');
__out.voiceSearchVal = __els['v223YtSearch'].value;
__out.voiceFetch = __fetchCalls[__fetchCalls.length-1] || '';
__out.resCount6 = (__els['v223YtResults'].innerHTML.split('data-v223-yt-pick="').length - 1);
/* ③ 언어 선택 — 92개 언어 목록 · 한국어 → 영어 */
v236YtLangPaint();
__out.srcOpts = (__els['v236YtSrcLang'].innerHTML.split('<option').length - 1);
__out.hasAuto = __els['v236YtSrcLang'].innerHTML.indexOf('value="auto"') >= 0;
__out.hasFr = __els['v236YtSrcLang'].innerHTML.indexOf('value="fr"') >= 0;
AND = { setYtAudioOptions:function(s, t, k){ __out.audioOpts = [s, t, k]; return true; } };
localStorage.setItem('gemini_key_v1', 'PERSONAL_KEY');
__els['v236YtSrcLang'].value = 'ko';
__out.srcChanged = v236YtSrcChanged();
__els['v236YtToLang'].value = 'en';
__out.toChanged = v236YtToChanged();
__out.lsSrc = __stored('jb236_yt_srclang_v1'); __out.lsTo = __stored('jb236_yt_tolang_v1');
__out.audioOptsSent = __out.audioOpts;
/* ④ 번역 — 개인 Gemini 키 경로(원문 + 단어 뜻 ruby 스택 + 번역) */
V223_YT.open = true; V223_YT.videoId = 'abc12345678'; V223_YT.trOn = true; V223_YT.cur = -1;
V223_YT.player = { getCurrentTime:function(){ return 12.5; }, pauseVideo:function(){ __paused++; }, playVideo:function(){ __playing++; }, getDuration:function(){ return 60; } };
V232_YT_CAP.on = true;
window.jb232YtPauseNow();
__out.ovOn = !__els['v223YtBufOverlay'].hidden;
__out.bufTxt = __els['v223YtBufText'].textContent;
__out.pausedByPauseNow = __paused;
window.jb232YtOnSentence('I am learning English every day.', 'ko', '저는 매일 영어를 배워요.', '[{"w":"learning","g":"배우는"},{"w":"every day","g":"매일"},{"w":"English","g":"영어"}]');
__out.ovOffAfterSentence = __els['v223YtBufOverlay'].hidden;
__out.rubyHtml = __els['v223YtOrig'].innerHTML;
__out.transTxt = __els['v223YtTrans'].textContent;
__out.transHidden = __els['v223YtTrans'].hidden;
__out.cardSrcLang = V223_YT.srcLang;
__out.notesAfter = JSON.parse(localStorage.getItem('jb223_yt_notes_v1')).length;
/* whisper 폴백(번역·단어 없음) → gtx 로 번역 · 단어 뜻 없음 · 오버레이는 번역 끝나면 닫힘 */
__gtxMode = 'defer';
window.jb232YtOnSentence('Hello there.', 'ko', '', '');
__out.ovOnDuringGtx = !__els['v223YtBufOverlay'].hidden;
__out.whisperOrig = __els['v223YtOrig'].textContent;
__out.origHtmlNoWords = v236YtOrigHtml('Hello there.', '', true);
__out.dbgBeforePending = [V223_YT.trOn, V223_YT.srcLang, V223_YT.toLang, typeof gtxTranslate, typeof __gtxPending, __gtxMode, __transCalls.length];
__gtxPending('[KO-EN] Hello there.');
__out.ovOffAfterGtx = __els['v223YtBufOverlay'].hidden;
__out.whisperTrans = __els['v223YtTrans'].textContent;
__out.gtxCall = __transCalls[__transCalls.length-1];
/* 번역 실패해도 오버레이 닫힘 */
__gtxMode = 'reject';
window.jb232YtPauseNow();
window.jb232YtOnSentence('Fail text.', 'ko', '', '');
__out.ovOffAfterReject = __els['v223YtBufOverlay'].hidden;
/* 빈 문장 · SentenceFail 도 오버레이 닫힘 */
__gtxMode = 'ok';
window.jb232YtPauseNow();
window.jb232YtSentenceFail('ko');
__out.ovOffAfterFail = __els['v223YtBufOverlay'].hidden;
window.jb232YtPauseNow();
window.jb232YtOnSentence('', 'ko');
__out.ovOffAfterEmpty = __els['v223YtBufOverlay'].hidden;
/* 번역 응답이 영영 안 오면 15초 안전 타이머가 오버레이 닫고 autoResume 면 다시 재생 */
V232_YT_CAP.autoResume = true; V232_YT_CAP.resumeSecs = 2;
__gtxMode = 'hang';
window.jb232YtPauseNow();
window.jb232YtOnSentence('Hanging text.', 'ko', '', '');
__out.ovOnHang = !__els['v223YtBufOverlay'].hidden;
__runTimers(15000);
__out.ovOffAfterWatchdog = __els['v223YtBufOverlay'].hidden;
__runTimers(2000);
__out.playedAfterWatchdogResume = __playing;
__gtxMode = 'ok';
/* 재생 시작(onState 1)이면 오버레이 닫힘 */
window.jb232YtPauseNow();
__out.ovOnBeforePlay = !__els['v223YtBufOverlay'].hidden;
v223YtOnState({ data:1 });
__out.ovOffOnPlay = __els['v223YtBufOverlay'].hidden;
V232_YT_CAP.autoResume = false; V232_YT_CAP.resumeSecs = 0;
/* ⑤ ⏱️ 이어보기 시간 선택 — localStorage 저장 · 예전 '1' → 3초 */
v232YtAutoResumeSet(8);
__out.auto8 = [V232_YT_CAP.autoResume, V232_YT_CAP.resumeSecs, __stored('jb232_yt_autoresume_v1')];
V232_YT_CAP.on = true; v232YtAutoResumeSet(2);
var p0 = __playing;
window.jb232YtOnSentence('Auto.', 'ko', '자동', '');
__out.armMs = __pendingTimer() ? __pendingTimer().ms : 0;
__runTimers(2000);
__out.autoPlayed = __playing - p0;
localStorage.setItem('jb232_yt_autoresume_v1', '1');
__out.legacy1 = v232YtAutoResumeSecs();
v232YtAutoResumeSet(0);
__out.autoOff0 = [V232_YT_CAP.autoResume, __stored('jb232_yt_autoresume_v1')];
/* ⑥ 개인 키 없으면 startYtAudioCapture 로 빈 키 · Whisper 폴백은 words 없음 */
V232_YT_CAP.on = false;
localStorage.removeItem('gemini_key_v1');
AND = { startYtAudioCapture:function(l, k, t){ __out.startArgs = [l, k, t]; return 'asking'; }, stopYtAudioCapture:function(){ return true; } };
__els['v236YtSrcLang'].value = 'ko'; v236YtSrcChanged();
__els['v236YtToLang'].value = 'en'; v236YtToChanged();
v232YtCapToggle();
__out.startArgsNoKey = __out.startArgs;
localStorage.setItem('gemini_key_v1', 'PERSONAL_KEY');
v232YtCapStop(true);
AND.startYtAudioCapture = function(l, k, t){ __out.startArgs2 = [l, k, t]; return 'asking'; };
v232YtCapToggle();
__out.startArgsKey = __out.startArgs2;
JSON.stringify(__out);
'''

MOCK_TAIL = r'''
function __stored(k){ return __store[k] == null ? null : __store[k]; }
'''
RUN = RUN.replace('\nJSON.stringify(__out);\n', '\n')
WRAPPED = 'var __out = {};\ntry{' + RUN.split('var __out = {};')[1] + '}catch(__e){ __out.__err = String(__e); }\nJSON.stringify(__out);'
script = MOCK_HEAD + '\n'.join(pieces) + '\n' + WRAPPED + MOCK_TAIL
o = {}
try:
    esprima.parseScript(MOCK_HEAD + RUN + MOCK_TAIL)
    o = json.loads(quickjs.Context().eval(script))
except Exception as exc:
    print('  quickjs 실행 오류:', str(exc)[:500])
    _m = re.search(r':(\d+)', str(exc))
    if _m:
        _ls = script.split('\n')
        _n = int(_m.group(1))
        for _i in range(max(0, _n - 3), min(len(_ls), _n + 2)):
            print('    %5d %s' % (_i + 1, _ls[_i][:220]))
    o = {}

if os.environ.get('V236_DEBUG'):
    print('DEBUG_O:', json.dumps({k:o.get(k) for k in ['__err','ovOnBeforePlay','ovOffOnPlay','auto8','armMs','autoPlayed','legacy1','autoOff0','startArgsNoKey','startArgsKey','ovOffAfterEmpty','ovOffAfterWatchdog','playedAfterWatchdogResume','ovOnHang']}, ensure_ascii=False))
check('quickjs — 🔗 URL 토글: 처음 접힘 → 펼침(aria-expanded true) → 다시 접힘 · 빈 URL 로 📥 불러오기면 URL 칸 펼침',
      o.get('urlRowHidden0') is True and o.get('urlRowOpen1') is True and o.get('urlAria1') == 'true'
      and o.get('urlRowHidden2') is True and o.get('loadEmptyRet') is False and o.get('loadEmptyOpened') is True
      and o.get('urlText') == '🔗 URL', str([o.get('urlRowHidden0'), o.get('urlRowOpen1'), o.get('urlAria1')]))
check('quickjs — 🎤 AI 마이크 검색: SpeechRecognition 시작(ko-KR) → 결과를 #v223YtSearch 에 넣고 ?ytsearch=영어 회화&lang=ko 검색 · 결과 10개 중 6개만',
      o.get('voiceRet') is True and o.get('voiceListeningIcon') == '🎙️' and o.get('voiceLang') == 'ko-KR'
      and o.get('voiceSearchVal') == '영어 회화' and 'ytsearch=' in (o.get('voiceFetch') or '') and o.get('resCount6') == 6,
      str([o.get('voiceRet'), o.get('voiceListeningIcon'), o.get('voiceLang'), o.get('resCount6')]))
check('quickjs — 언어 선택: 영상 언어 목록에 자동 감지 + 한국어/영어/… + ALL_LANGS(fr) · 변경 시 localStorage 저장 + setYtAudioOptions(ko, en, PERSONAL_KEY)',
      o.get('hasAuto') is True and o.get('hasFr') is True and o.get('srcOpts', 0) >= 9
      and o.get('srcChanged') == 'ko' and o.get('toChanged') == 'en'
      and o.get('lsSrc') == 'ko' and o.get('lsTo') == 'en'
      and o.get('audioOptsSent') == ['ko', 'en', 'PERSONAL_KEY'], str(o.get('audioOptsSent')))
check('quickjs — 가운데 "번역 중" 오버레이: PauseNow 켜짐 · Gemini 경로 문장이 오면 닫힘 · paused · 원문+번역+단어 뜻(ruby 스택) 표시',
      o.get('ovOn') is True and o.get('bufTxt') == '번역 중' and o.get('ovOffAfterSentence') is True
      and o.get('pausedByPauseNow', 0) >= 1 and o.get('transTxt') == '번역 : 저는 매일 영어를 배워요.'
      and o.get('transHidden') is False
      and '<span class="v236ytw"><span class="v236ytwt">learning</span><span class="v236ytwg">배우는</span></span>' in (o.get('rubyHtml') or '')
      and '<span class="v236ytw"><span class="v236ytwt">every day.</span><span class="v236ytwg">매일</span></span>' in (o.get('rubyHtml') or '')
      and '<span class="v236ytw"><span class="v236ytwt">English</span><span class="v236ytwg">영어</span></span>' in (o.get('rubyHtml') or '')
      and (o.get('rubyHtml') or '').startswith('"I am ')
      and o.get('cardSrcLang') == 'ko', str(o.get('rubyHtml'))[:180])
check('quickjs — Whisper 폴백(번역·단어 없음): gtxTranslate(한국어→영어) 호출 · 오버레이는 번역 중일 때만 켜졌다가 끝나면 닫힘 · 원문만(단어 스택 없음) + 번역 : [번역:en] …',
      o.get('ovOnDuringGtx') is True and o.get('ovOffAfterGtx') is True
      and o.get('whisperOrig') == '"Hello there."' and o.get('origHtmlNoWords') is None
      and o.get('whisperTrans') == '번역 : [KO-EN] Hello there.'
      and (o.get('gtxCall') or [])[1:] == ['ko', 'en'], str(o.get('gtxCall')))
check('quickjs — 번역 실패(reject) · 빈 문장 · jb232YtSentenceFail 모두 오버레이가 반드시 닫힌다',
      o.get('ovOffAfterReject') is True and o.get('ovOffAfterFail') is True and o.get('ovOffAfterEmpty') is True)
check('quickjs — 번역이 영영 안 오면(hang) 15초 안전 타이머가 오버레이를 닫고 autoResume(2초)면 다시 재생',
      o.get('ovOnHang') is True and o.get('ovOffAfterWatchdog') is True and (o.get('playedAfterWatchdogResume') or 0) >= 1,
      str([o.get('ovOnHang'), o.get('ovOffAfterWatchdog'), o.get('playedAfterWatchdogResume')]))
check('quickjs — 재생 시작(v223YtOnState data:1)이면 오버레이 닫힘',
      o.get('ovOnBeforePlay') is True and o.get('ovOffOnPlay') is True)
check('quickjs — ⏱️ 이어보기: 8초 저장("8") · 2초 타이머 2000ms 후 playVideo · 예전 "1" 은 3초 · 꺼짐은 "0" 저장',
      o.get('auto8') == [True, 8, '8'] and o.get('armMs') == 2000 and o.get('autoPlayed') == 1
      and o.get('legacy1') == 3 and o.get('autoOff0') == [False, '0'],
      str([o.get('auto8'), o.get('armMs'), o.get('autoPlayed'), o.get('legacy1'), o.get('autoOff0')]))
check('quickjs — startYtAudioCapture 로 "영상 언어 src(ko)" · 번역 언어(en) · 개인 키(없으면 "", 있으면 PERSONAL_KEY) 를 정확히 전달',
      o.get('startArgsNoKey') == ['ko', '', 'en'] and o.get('startArgsKey') == ['ko', 'PERSONAL_KEY', 'en'],
      str(o.get('startArgsNoKey')) + ' / ' + str(o.get('startArgsKey')))

print('\n결과: %d개 검사 중 %d개 실패' % (checks[0], len(fails)))
if fails:
    print('FAILED:', ', '.join(fails))
    sys.exit(1)
print('ALL PASS')
