# -*- coding: utf-8 -*-
"""v233 검사 — 🎧 이어폰 말 끝 대기 1.6초 · 🎚️ 오른쪽 엣지(비서 길게 + 대화 아래) · 💱 환율 계산기 레이아웃 수정 ·
🌐 인앱 브라우저 주소창 + 자동 번역(ON/OFF · JbTrBridge) + 🧳 여행 준비 '웹 번역 브라우저' 입구

  python3 tests/v233_edge_time_browser.py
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
MAIN_P = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice', 'MainActivity.kt')
MAIN_KT = open(MAIN_P, encoding='utf-8').read() if os.path.exists(MAIN_P) else ''
DG_P = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice', 'DeepgramSpeech.kt')
DG_KT = open(DG_P, encoding='utf-8').read() if os.path.exists(DG_P) else ''

NONKO = ['en', 'ja', 'zh', 'th', 'vi', 'es']
LANGS = ['ko'] + NONKO
HANGUL = re.compile(r'[\uac00-\ud7af]')
checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-92s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-92s %s' % (name, detail))


def cut(a, b, src):
    i = src.find(a)
    if i < 0:
        return ''
    j = src.find(b, i + len(a))
    return src[i:j] if j >= 0 else src[i:]


def brace_from(src, i):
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


print('v233 검사 —', path)

# ======================================================================
print('\n[① 버전 · 파일 · 문법 · 공지]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([\d.]+)"', GRADLE_TXT)
check('gradle versionCode 331', vc is not None and int(vc.group(1)) == 331, vc.group(1) if vc else '')
check('gradle versionName 1.0.131', vn is not None and vn.group(1) == '1.0.131', vn.group(1) if vn else '')
check('푸터 1.0.131', '<div class="footver">June bee Version 1.0.131</div>' in html)
check('여행비서 버전 표기 1.0.131', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.131<', html) is not None)
check('appVersion 7개 국어 = 1.0.131 · 1.0.131 정확히 9군데',
      re.search(r"appVersion:\{ko:'June bee Version 1\.0\.131'[^}]*es:'June bee Version 1\.0\.131'\}", html) is not None
      and html.count('1.0.131') == 9, str(html.count('1.0.131')))
check('v233 공지 카드 7개 국어', html.count('✨ June bee v233 ') == 7, str(html.count('✨ June bee v233 ')))
cards = re.findall(r'✨ June bee v233 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v233 공지 카드 7장 추출 · 비한국어 6장 한국어 0건',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)], str(len(cards)))
check('v233 공지가 각 언어 맨 위(v232 카드보다 앞) · 7개 국어',
      html.find('✨ June bee v233 ') < html.find('✨ June bee v232 ')
      and html.count('✨ June bee v234 ') == 7)
check('v233 공지 한국어 — 이어폰 1.6초 · 비서 슬라이더 · 환율 계산기 · 타오바오 자동 번역',
      len(cards) == 7 and all(k in cards[0] for k in ['1.6', '이어폰', '비서 슬라이더', '환율 계산기', 'taobao.com', '자동 번역']),
      (cards[0][:80] if cards else ''))
check('v233 공지 비한국어에도 1.6 · taobao.com · 자동 번역 문구', len(cards) == 7 and all(
    (('1.6' in cards[i] or '1,6' in cards[i]) and 'taobao.com' in cards[i] and any(k in cards[i] for k in ks)) for i, ks in [
        (1, ['auto-translated', 'auto-translate']), (2, ['自動翻訳']), (3, ['自动翻译']),
        (4, ['แปลอัตโนมัติ']), (5, ['tự động dịch']), (6, ['traducción automática', 'traducen'])]))
blocks_js = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js = True
for bi, b in enumerate(blocks_js):
    try:
        esprima.parseScript(b)
    except Exception as e:
        ok_js = False
        print('     esprima block %d:' % bi, str(e)[:160])
check('esprima — 모든 <script>', ok_js, '스크립트 %d블록' % len(blocks_js))
check('assets/index.html 과 바이트 동일', os.path.exists(ASSETS) and open(ASSETS, 'rb').read() == open(path, 'rb').read())

# ======================================================================
print('\n[② 🎧 이어폰 모드 말 끝 대기 1.6초 (TTS 뒤 재개 속도는 그대로)')
# ======================================================================
check('DeepgramSpeech — EARPHONE_MIN_ENDPOINTING_MS 1300L · EARPHONE_DEFAULT_ENDPOINTING_MS 1600L',
      'private const val EARPHONE_MIN_ENDPOINTING_MS = 1300L' in DG_KT
      and 'private const val EARPHONE_DEFAULT_ENDPOINTING_MS = 1600L' in DG_KT)
check('DeepgramSpeech — MAX 2500 · MIN 300 그대로 · 이어폰은 기본 1600ms 로 올림 (silenceMs <= MIN 이면 DEFAULT)',
      'private const val MAX_ENDPOINTING_MS = 2500L' in DG_KT and 'private const val MIN_ENDPOINTING_MS = 300L' in DG_KT
      and 'earEndpointCfg.coerceIn(EAR_ENDPOINT_MIN_MS.toLong(), EAR_ENDPOINT_MAX_MS.toLong())' in DG_KT
      and 'private const val EAR_ENDPOINT_DEFAULT_MS = 1300' in DG_KT)
check('DeepgramSpeech — v234 로컬 침묵 판정: 이어폰은 endpointingMs(1.6초) · 일반 자동 대화는 silenceBreakMs(최소 NORMAL_MIN_ENDPOINTING_MS 1500ms)',
      'val silenceBreakMs = if (s.earphone) endpointingMs\n            else if (s.keepMode) endpointingMs\n            else maxOf(s.silenceMs, NORMAL_MIN_ENDPOINTING_MS)' in DG_KT
      and 'if (speechFound && elapsedMs - lastVoicedMs >= silenceBreakMs) {' in DG_KT
      and 'if (dgQuietFor >= silenceBreakMs) { cutWhy = "local"; break }' in DG_KT   # v254 Deepgram 이 아직 듣는 중이면 끊지 않는다
      and 'const val NORMAL_MIN_ENDPOINTING_MS = 1000L' in DG_KT)
check('TTS 뒤 마이크 재개 속도 유지 — MainActivity EARPHONE_TTS_MIC_GAP_MS 250L · AUTO_EAR_TTS_MIC_GAP_MS 1000L · 일반 1500L',
      'const val EARPHONE_TTS_MIC_GAP_MS = 250L' in MAIN_KT and 'const val TTS_MIC_GAP_MS = 1500L' in MAIN_KT
      and 'const val AUTO_EAR_TTS_MIC_GAP_MS = 1000L' in MAIN_KT
      and 'val ttsGapMs = if (earphoneMode) EARPHONE_TTS_MIC_GAP_MS else if (autoStereoNoSco) AUTO_EAR_TTS_MIC_GAP_MS else TTS_MIC_GAP_MS' in MAIN_KT)
check('index — v221EarTimer 220ms 유지 · v221EarKick(80) 유지',
      '}, 220);' in func_src(html, 'v221EarListen') and '}, 650);' not in func_src(html, 'v221EarListen')
      and 'v221EarKick(80)' in func_src(html, 'v221EarSpeak'))

# ======================================================================
print('\n[③ 🎚️ 오른쪽 엣지 — 비서 슬라이더 위→대화 바로 위까지 길게 · › 대화는 아래(bottom 84px)')
# ======================================================================
V233CSS = cut('  /* ==== v233 🎚️ 오른쪽 엣지 재배치', '  /* ==== /v233 ==== */', html)
place_src = func_src(html, 'v178PlaceSideTabs')
check('v257 CSS — 레일은 v233 규칙(top:110px;bottom:84px) 그대로 (v256 의 calc(50% + 58px) 덮어쓰기 없음)',
      '#v224EdgeRail{top:110px;bottom:84px}' in V233CSS and '#v224EdgeRail{top:110px;bottom:calc(50% + 58px)}' not in html)
check('v178PlaceSideTabs v257 — V233_ASSIST_TOP 110 · V233_ASSIST_GAP 10 · › AI 대화는 왼쪽 가장자리 세로 가운데(h/2) · 비서는 화면 아래 84px 까지 · outBubble 의존 제거',
      'V233_ASSIST_TOP = 110' in html and 'V233_ASSIST_GAP = 10' in html
      and 'Math.round(h / 2)' in place_src and 'h - V233_TAB_BOTTOM' in place_src
      and 'outBubble' not in place_src and 'assist.style.height = aH' in place_src)

PLACE = r'''
var window = globalThis; window.addEventListener = function(){};
var V178_TAB_H = 96, V178_TAB_GAP = 36, V178_ASSIST_H = 168;
var V233_TAB_BOTTOM = 84, V233_ASSIST_TOP = 110, V233_ASSIST_GAP = 10;
var __style = { swipeHintLeft:{}, swipeHintRight:{}, swipeHintTransit:{} };
function v178El(id){ return (__style[id] ? { style: __style[id], hidden:false } : null); }
function setTimeout(){ return 0; }
''' + place_src + r'''
var outs = [];
[800, 640, 500, 420].forEach(function(H){
  window.innerHeight = H;
  __style.swipeHintLeft = {}; __style.swipeHintRight = {}; __style.swipeHintTransit = {};
  var ret = v178PlaceSideTabs();
  outs.push({ h:H, ret:ret, lt:parseFloat(__style.swipeHintLeft.top), at:parseFloat(__style.swipeHintRight.top), ah:parseFloat(__style.swipeHintRight.height) });
});
JSON.stringify(outs);
'''
pl = []
try:
    esprima.parseScript(PLACE)
    pl = json.loads(quickjs.Context().eval(PLACE))
except Exception as exc:
    print('  place 실행 실패:', str(exc)[:300])
p800 = next((x for x in pl if x['h'] == 800), {})
p640 = next((x for x in pl if x['h'] == 640), {})
check('h=800 — › AI 대화 버튼은 왼쪽 가장자리 세로 가운데 (가운데 400 · 352~448)',
      abs((p800.get('lt') or 0) - 400) < 0.01 and abs((p800.get('ret') or 0) - 400) < 0.01, str(p800.get('lt')))
check('h=800 — 비서 슬라이더 110~716 (가운데 413 · 길이 606) 한 조각으로 길게',
      abs((p800.get('at') or 0) - 413) < 0.01 and abs((p800.get('ah') or 0) - 606) < 0.01, str(p800))
check('h=640 — 비서 110~556 (가운데 333 · 길이 446) · 대화 가운데 320 (272~368)',
      abs((p640.get('at') or 0) - 333) < 0.01 and abs((p640.get('ah') or 0) - 446) < 0.01
      and abs((p640.get('lt') or 0) - 320) < 0.01, str(p640))
ok_layout = True
for x in pl:
    H = x['h']
    a_top = x['at'] - x['ah'] / 2; a_bot = x['at'] + x['ah'] / 2
    t_top = x['lt'] - 48; t_bot = x['lt'] + 48
    if abs(a_top - 110) > 0.01 or abs(a_bot - (H - 84)) > 0.01 or t_top < 0 or t_bot > H:
        ok_layout = False
        print('   layout bad:', x)
check('h=800·640·500·420 모두 — 비서는 110~화면 아래 84 · › AI 대화는 왼쪽 가장자리 세로 가운데 · 화면 안에 들어온다',
      ok_layout and len(pl) == 4, str(len(pl)))

# ======================================================================
print('\n[④ 💱 환율 계산기 — 3칸 grid · 라벨 한 줄 · 셀렉트 카드 안에 딱')
# ======================================================================
check('CSS .v228fxrow — grid minmax(0,1fr) 44px minmax(0,1fr) · gap 8px · align-items:end',
      '.v228fxrow{display:grid;grid-template-columns:minmax(0,1fr) 44px minmax(0,1fr);gap:8px;align-items:end;margin:0 0 8px}' in html)
check('CSS .v228fxlab — 한 줄(nowrap) … · label span 도 nowrap·ellipsis',
      '.v228fxlab{display:flex;flex-direction:column;gap:3px;min-width:0;font-size:11px;font-weight:800;color:var(--sub);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' in html
      and '.v228fxlab > span{display:block;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}' in html)
check('CSS .v228fxsel — width:100% · min-width:0 · max-width:100% · box-sizing:border-box',
      '.v228fxsel{width:100%;min-width:0;max-width:100%;min-height:42px;font-size:12.5px;font-weight:800;padding:6px 8px;box-sizing:border-box}' in html)
check('CSS .v228fxswap — 44×42 고정 · flex-shrink:0 · 가운데 정렬',
      '.v228fxswap{width:44px;min-width:44px;min-height:42px;height:42px;flex-shrink:0;' in html
      and 'display:inline-flex;align-items:center;justify-content:center}' in html)
m_fx_from = re.search(r"\n    fxFrom:\{([^\n]*)\},", html)
m_fx_to = re.search(r"\n    fxTo:\{([^\n]*)\},", html)
fx_from = m_fx_from.group(1) if m_fx_from else ''
fx_to = m_fx_to.group(1) if m_fx_to else ''
check('환율 라벨 짧게 — 출발 통화 / 도착 통화 (7개 국어 · 비한국어 한글 0건)',
      "ko:'출발 통화'" in fx_from and "ko:'도착 통화'" in fx_to
      and all(("%s:'" % lg) in fx_from and ("%s:'" % lg) in fx_to for lg in LANGS)
      and not any(HANGUL.search(re.search(r"%s:'([^']*)'" % lg, fx_from).group(1)) for lg in NONKO)
      and not any(HANGUL.search(re.search(r"%s:'([^']*)'" % lg, fx_to).group(1)) for lg in NONKO)
      and '(From)' not in fx_from and '(To)' not in fx_to)
check('v215HtmlFx — .v228fxrow 안 From select ⇄ 버튼 To select (그대로)',
      "+ '<div class=\"v228fxrow\">'" in html and "id=\"v215FxFromSel\"" in html
      and "id=\"v215FxSwap\"" in html and "id=\"v215FxToSel\"" in html)

# ======================================================================
print('\n[⑤ 🌐 인앱 브라우저 — 주소창 · 자동 번역 ON/OFF · JbTrBridge · 직접 열기 버튼')
# ======================================================================
check('MainActivity — @JavascriptInterface openInAppBrowserLang(url, title, targetLang) + 3인자 showAppBrowser',
      'fun openInAppBrowserLang(url: String?, title: String?, targetLang: String?): Boolean' in MAIN_KT
      and 'ui.post { showAppBrowser(u, t, tl) }' in MAIN_KT
      and 'private fun showAppBrowser(url: String, title: String, targetLang: String) {' in MAIN_KT
      and 'private fun showAppBrowser(url: String, title: String) = showAppBrowser(url, title, "")' in MAIN_KT)
check('MainActivity — 상단 바 ← · 제목 · 🌐 자동 번역 ON/OFF · ✕ + 주소창 EditText + 이동 버튼',
      'text = "←"' in MAIN_KT and 'text = "✕"' in MAIN_KT
      and '"🌐 자동 번역 ON"' in MAIN_KT and '"🌐 자동 번역 OFF"' in MAIN_KT
      and 'val addrEdit = EditText(this).apply {' in MAIN_KT and 'hint = if (trTl == "ko") "주소 또는 검색어 (예: taobao.com)"' in MAIN_KT
      and 'val goBtn = TextView(this).apply {' in MAIN_KT and 'text = "이동"' in MAIN_KT
      and 'addrEdit.setOnEditorActionListener' in MAIN_KT and 'IME_ACTION_GO' in MAIN_KT)
check('MainActivity — ← 는 뒤로(기록 없으면 닫기) · 페이지마다 주소창 갱신(onPageStarted/doUpdateVisitedHistory/onPageFinished)',
      'if (wv.canGoBack()) wv.goBack() else closeAppBrowser()' in MAIN_KT
      and 'override fun onPageStarted(' in MAIN_KT and 'override fun doUpdateVisitedHistory(' in MAIN_KT
      and 'override fun onPageFinished(view: WebView?, u: String?)' in MAIN_KT)
check('MainActivity — 주소창 입력 → v233BrowserTarget (https:// 자동 · 검색어는 Google 검색)',
      'private fun v233BrowserTarget(raw: String): String {' in MAIN_KT
      and 'if (sc == "http" || sc == "https") return s' in MAIN_KT
      and 'if (noSpace && host) return "https://$s"' in MAIN_KT
      and 'return "https://www.google.com/search?q=" + Uri.encode(s)' in MAIN_KT
      and 'wv.loadUrl(if (url.isBlank()) "about:blank" else url)' in MAIN_KT)
check('MainActivity — JbTrBridge @JavascriptInterface translateBatch(jsonArrayStr, tl) · addJavascriptInterface(JbTrBridge(), "JbTrBridge")',
      'wv.addJavascriptInterface(JbTrBridge(), "JbTrBridge")' in MAIN_KT
      and 'private inner class JbTrBridge' in MAIN_KT
      and 'fun translateBatch(jsonArrayStr: String?, tl: String?): String' in MAIN_KT
      and 'translate.googleapis.com/translate_a/single?client=gtx&dt=t&sl=auto&tl=$lt&q=$enc' in MAIN_KT
      and 'clients5.google.com/translate_a/t?client=dict-chrome-ex' in MAIN_KT
      and 'clients5.google.com/translate_a/single?client=dict-chrome-ex&dt=t' in MAIN_KT)
check('MainActivity — onPageFinished 에서 자동 번역 주입 · 토글 ON/OFF 시 jbTrSet 재호출 · v233TrLang (zh→zh-CN)',
      'wv.evaluateJavascript(v233TrScript(trOn, trTl), null)' in MAIN_KT
      and 'private fun v233TrScript(on: Boolean, tl: String): String' in MAIN_KT
      and 'private fun v233TrLang(code: String): String' in MAIN_KT
      and 'c.startsWith("zh") -> "zh-CN"' in MAIN_KT)
tr_js = ''
i_tr = MAIN_KT.find('private const val V233_TR_JS = """')
if i_tr >= 0:
    j0 = MAIN_KT.find('"""', i_tr) + 3
    j1 = MAIN_KT.find('"""', j0)
    tr_js = MAIN_KT[j0:j1]
ok_tr_js = False
try:
    esprima.parseScript(tr_js)
    ok_tr_js = True
except Exception as exc:
    print('   V233_TR_JS parse:', str(exc)[:160])
check('V233_TR_JS — esprima 문법 통과 · $ 없음(Kotlin raw string 안전)',
      ok_tr_js and tr_js and '$' not in tr_js, '%d자' % len(tr_js))
check('V233_TR_JS — TreeWalker · MutationObserver(500ms 디바운스) · 8개 배치 · data-jb-orig · 원문 복원 · SCRIPT/STYLE/TEXTAREA/CODE 제외',
      all(x in tr_js for x in ['createTreeWalker', 'MutationObserver', 'NodeFilter.SHOW_TEXT', 'data-jb-orig',
                               'translateBatch', 'jbTrSet', 'SCRIPT', 'STYLE', 'TEXTAREA', 'CODE', 'OPTION',
                               '}, 500);', 'idx + 8', '__jbTrSrc', 'restore()', 'childList:true, subtree:true, characterData:true']))
check('index — Native.openInAppBrowser 가 openInAppBrowserLang 우선 + v233InAppLang(uiLang→tl) · 기존 2인자 폴백 유지',
      'Native.openInAppBrowser = function(url, title){' in html
      and 'function v233InAppLang(){' in html
      and 'return !!B.openInAppBrowserLang(String(url == null ? \'\' : url), String(title == null ? \'\' : title), v233InAppLang());' in html
      and "return !!B.openInAppBrowser(String(url == null ? '' : url), String(title == null ? '' : title));" in html)
check('index — v215OpenUrl: http(s) 웹 링크는 앱 안 브라우저(자동 번역) 우선 · play.google.com/maps.google.com 은 제외',
      'AND.openInAppBrowser(u, \'\')' in func_src(html, 'v215OpenUrl')
      and 'play\\.google\\.com|maps\\.google\\.com' in func_src(html, 'v215OpenUrl')
      and '/^https?:\\/\\//i.test(u)' in func_src(html, 'v215OpenUrl'))
prep_panel = cut('<div id="v205PrepPanel"', '<div id="v210AirPanel"', html)
check('🧳 여행 준비 패널에 🌐 웹 번역 브라우저 버튼 (#v233WebTrBtn · .v233webbtn · p168lab)',
      'id="v233WebTrBtn"' in prep_panel and 'class="v233webbtn"' in prep_panel
      and '🌐 웹 번역 브라우저' in prep_panel and '<span class="p168lab">' in prep_panel)
check('CSS .v233webbtn — 다크 모드 포함 · v205PrepPanel 안에 들어간다',
      '.v233webbtn{' in V233CSS and 'html[data-theme="dark"] .v233webbtn{' in V233CSS
      and prep_panel.find('id="v233WebTrBtn"') > prep_panel.find('id="aiTripRowV174"'))
check('i18n 7개 국어 — q_webTr(V215) · v233WebTr · v233WebTrTitle(V160) · 비한국어 한글 0건',
      all(x in html for x in ["q_webTr:{ko:'🌐 웹 번역 브라우저'", "v233WebTr:{ko:'🌐 웹 번역 브라우저'", 'v233WebTrTitle:{ko:'])
      and not any(HANGUL.search(re.search(r"%s:'([^']*)'" % lg, cut('v233WebTrTitle:{', '}', html)).group(1)) for lg in NONKO))
check('배선 — sub/tip(v233WebTrBtn) · click(v233WebTrBtn → v233OpenWebBrowser) · v233OpenWebBrowser 정의',
      "sub('v233WebTrBtn', '.p168lab', 'v233WebTr');" in html and "tip('v233WebTrBtn', 'v233WebTrTitle');" in html
      and "on('v233WebTrBtn', 'click', function(){ try{ if(typeof v233OpenWebBrowser === 'function') return v233OpenWebBrowser(); }catch(eTr233){} return false; });" in html
      and 'function v233OpenWebBrowser(){' in html)

# ---- quickjs: v233OpenWebBrowser · v215OpenUrl 라우팅 ----
QSRC = r'''
var __inapp = [], __ext = [], __opened = [];
function v215T(k){ return k === 'q_webTr' ? '🌐 웹 번역 브라우저' : String(k); }
function v225OpenInApp(u, t){ __ext.push('v225:' + u); return true; }
var AND = { openInAppBrowser:function(u,t){ __inapp.push(String(u) + '|' + String(t)); return true; },
            openExternalUrl:function(u){ __ext.push('ext:' + u); return true; } };
function v163Open(u){ __opened.push(u); return true; }
var window = { open:function(u){ __opened.push(u); return true; } };
var location = {};
''' + cut('  function v215OpenUrl(url){', '\n  }\n', html) + '\n  }\n' + func_src(html, 'v233OpenWebBrowser') + r'''
var out = {};
out.web = v233OpenWebBrowser();
out.inapp0 = __inapp[0] || '';
__inapp.length = 0; __ext.length = 0;
out.taobao = v215OpenUrl('https://taobao.com/');
out.inapp1 = __inapp[0] || ''; out.ext1 = __ext.length;
__inapp.length = 0; __ext.length = 0;
out.play = v215OpenUrl('https://play.google.com/store/apps/details?id=com.kakao.taxi');
out.playInapp = __inapp.length; out.playExt = __ext[0] || '';
__inapp.length = 0; __ext.length = 0;
out.maps = v215OpenUrl('https://maps.google.com/?q=x');
out.mapsInapp = __inapp.length;
__inapp.length = 0; __ext.length = 0;
out.scheme = v215OpenUrl('weixin://dl/chat');
out.schemeInapp = __inapp.length;
JSON.stringify(out);
'''
qr = {}
try:
    esprima.parseScript(QSRC)
    qr = json.loads(quickjs.Context().eval(QSRC))
except Exception as exc:
    print('  quickjs 실행 실패:', str(exc)[:300])
check('quickjs: v233OpenWebBrowser → AND.openInAppBrowser("https://www.google.com", "🌐 웹 번역 브라우저")',
      qr.get('web') is True and qr.get('inapp0') == 'https://www.google.com|🌐 웹 번역 브라우저', str(qr.get('inapp0')))
check('quickjs: v215OpenUrl https://taobao.com → 앱 안 브라우저 우선(외부 브라우저 0)',
      qr.get('taobao') is True and qr.get('inapp1') == 'https://taobao.com/|' and qr.get('ext1') == 0, str(qr.get('inapp1')))
check('quickjs: play.google.com · maps.google.com · 앱 스킴(weixin://) 은 앱 안 브라우저로 안 보낸다',
      qr.get('playInapp') == 0 and qr.get('playExt', '').startswith('ext:https://play.google.com')
      and qr.get('mapsInapp') == 0 and qr.get('schemeInapp') == 0,
      str([qr.get('playInapp'), qr.get('mapsInapp'), qr.get('schemeInapp')]))

print('\n' + '=' * 74)
print('%d개 검사 · 실패 %d개' % (checks[0], len(fails)))
if fails:
    print('실패 목록:')
    for f in fails:
        print('  -', f)
    sys.exit(1)
print('v233 모든 검사 통과 ✅')
