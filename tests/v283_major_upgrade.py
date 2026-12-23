# -*- coding: utf-8 -*-
"""v283 검사 — June bee v283 (1.0.133) 7가지 구현

  ① 버전 284 / 1.0.133 · 최상단 v283 공지 7개 국어 · 문법 · assets 바이트 일치
  ② #proDlLink → https://june-bee.pages.dev/ · 남은 github.io/translator-voice 링크 0
  ③ 🔐 워커 X-JB-App-Token 헤더 — jb283WorkerHeaders · aiPostFetch + 모든 워커 fetch · Android 브리지/BuildConfig/FlightAlertWorker
  ④ 🔔 첫 안내 창 [취소]/[확인] 두 버튼 — 확인 → 구글 AI Studio 키 페이지 · 취소 → 닫기 (quickjs)
  ⑤ ✨ AI 튜터 풀 업그레이드 — 연습할 언어 선택 · 모국어로 말하기 · 원어민 표현/상황 코칭/발음 교정 7개 국어 · 음성 웨이브 오브 아이콘
  ⑥ 📸 여행 사진 일기 스크랩북 — 손글씨 노트 · 테이프 폴라로이드 · 항공권 티켓 · 사진 크게 보기(라이트박스) · 저장/목록 유지
  ⑦ 🎛️ 여행 일기 · AI 튜터 아이콘 꾹 눌러 순서 바꾸기 (IDS 10칸 · localStorage)
  ⑧ 👆 번역기 ↔ 여행 비서 ↔ 🌏 커뮤니티 3단 순환 스와이프 + 🌏 커뮤니티 슬라이드 탭
  ⑨ 7개 국어 문구(V283_T) 모두 · 비한국어 한글 0건

  python3 tests/v283_major_upgrade.py [index.html 경로]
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
KT = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice')
MAIN_KT = open(os.path.join(KT, 'MainActivity.kt'), encoding='utf-8').read()
FLIGHT_KT = open(os.path.join(KT, 'FlightAlertWorker.kt'), encoding='utf-8').read()
LP = os.path.join(ROOT, 'android', 'local.properties')
LP_TXT = open(LP, encoding='utf-8').read() if os.path.exists(LP) else ''

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uac00-\ud7af]')
fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-108s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-108s %s' % (name, detail))


def cut(a, b, src=None):
    src = html if src is None else src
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
    i = src.find('\n  function ' + name + '(')
    if i >= 0:
        m = re.search(r'\n  (?:function |/\*|\(function|window\.|[A-Za-z_$][\w$]*\s*=)', src[i + 3:])
        j = (i + 3 + m.start()) if m else len(src)
        return src[i:j]
    i = src.find('function ' + name + '(')
    return brace_from(src, i) if i >= 0 else ''


def nocomment(t):
    return re.sub(r'/\*.*?\*/', '', t, flags=re.S)


def row_langs_ok(src, key):
    i = src.find('\n    ' + key + ':{')
    if i < 0:
        i = src.find(key + ':{')
    if i < 0:
        return False, 'missing'
    row = brace_from(src, i)
    d = dict(re.findall(r"(?:^|[{,\s])(ko|en|ja|zh|th|vi|es):'((?:[^'\\]|\\.)*)'", row))
    if set(d.keys()) != set(LANGS):
        return False, 'langs=' + str(list(d.keys()))
    for lg in LANGS:
        if not d.get(lg):
            return False, 'empty ' + lg
        if lg != 'ko' and HANGUL.search(d[lg]):
            return False, 'hangul in ' + lg + ': ' + d[lg][:24]
    return True, d['ko'][:24]


print('v283 June bee 검사 —', path)

# ======================================================================
print('\n[① 버전 · 공지 · 문법 · assets]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 333 · versionName 1.0.133', vc is not None and int(vc.group(1)) == 333 and vn is not None and vn.group(1) == '1.0.133')
check('1.0.133 정확히 9군데 · 1.0.82 잔존 0 · 폴백/상수 283',
      html.count('1.0.133') == 9 and html.count('1.0.82') == 0
      and "ver = '1.0.' + '133'" in html and "var V265_VERSION = '1.0.' + '133', V265_VERSION_CODE = 333;" in html,
      str(html.count('1.0.133')))
cards = re.findall(r'✨ June bee v283 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v283 공지 7개 국어 · 비한국어 한글 0건 · 한국어에 7가지 항목 모두',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)]
      and all(k in cards[0] for k in ['june-bee.pages.dev', '보안 토큰', '[취소]', '[확인]', 'AI 튜터', '원어민', '발음 교정',
                                      '음성 웨이브 오브', '스크랩북', '폴라로이드', '항공권 티켓', '순서', '3단 순환', '🌏 커뮤니티 슬라이드 탭']),
      str(len(cards)))
check('v284 공지가 각 언어 맨 위 · 그 아래 v283·v282 유지 · v284 7개',
      all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v333 " % lg) in html for lg in LANGS[1:])
      and "noticeBody:{ko:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v333 업데이트" in html
      and html.count('🍽️ June bee v285 ') == 7 and html.count('✨ June bee v283 ') == 7
      and html.find('🍽️ June bee v285 ') < html.find('✨ June bee v283 ') < html.find('✨ June bee v282 '))
blocks_js = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js, err = True, ''
for bi, b in enumerate(blocks_js):
    try:
        esprima.parseScript(b)
    except Exception as e:  # noqa: BLE001
        ok_js, err = False, 'block %d: %s' % (bi, str(e)[:140])
        break
check('esprima — 모든 <script> 문법 통과 (%d블록)' % len(blocks_js), ok_js, err)
check('assets/index.html == index.html 바이트 일치', os.path.exists(ASSETS) and open(ASSETS, 'rb').read() == open(path, 'rb').read())

# ======================================================================
print('\n[② Cloudflare Pages 링크]')
# ======================================================================
check('#proDlLink → https://june-bee.pages.dev/ · github.io/translator-voice 링크 0 (privacy.html 에도 없음)',
      'id="proDlLink" href="https://june-bee.pages.dev/"' in html
      and 'junseongwon544-crypto.github.io/translator-voice' not in html and 'href="https://junseongwon544-crypto.github.io' not in html
      and 'junseongwon544-crypto.github.io' not in open(os.path.join(ROOT, 'privacy.html'), encoding='utf-8').read())

# ======================================================================
print('\n[③ 워커 X-JB-App-Token 헤더]')
# ======================================================================
tokblk = cut('<script>\n/* ==== v283 🔐 워커 june-bee-ai 앱 공유 토큰', '</script>', html)
TOK_JS = tokblk[len('<script>'):]
check('전역 토큰 헬퍼 — window.JB_APP_TOKEN(주입됨) · jb283IsWorkerUrl · jb283AppToken · jb283WorkerHeaders',
      'window.JB_APP_TOKEN' in TOK_JS and '__JB_APP_TOKEN__' not in TOK_JS
      and 'jb283IsWorkerUrl' in TOK_JS and 'jb283AppToken' in TOK_JS and 'jb283WorkerHeaders' in TOK_JS
      and "h['X-JB-App-Token'] = t" in TOK_JS
      and 'AndroidNative' in TOK_JS and 'appToken' in TOK_JS)
check('aiPostFetch — 워커 요청이면 headers 에 X-JB-App-Token 을 붙인다',
      'if(typeof jb283WorkerHeaders === \'function\') headers = jb283WorkerHeaders(url, headers);' in func_src(html, 'aiPostFetch'))
worker_sites = ['v168FlightFetch', 'v185', 'v202IcnLoad', 'v220PostJson', 'v223YtFetchCap', 'v225TrGate', 'v225Pv',
                'v225YtSearch', 'jb265ErrSend', 'v276FetchJson', 'v279ScamReportPost']
count_sites = html.count('jb283WorkerHeaders(')
check('워커로 가는 모든 fetch 가 jb283WorkerHeaders 를 거친다 (aiPostFetch + 항공편·혼잡도·ICN·SOS·유튜브·errlog·커뮤니티·스캠 제보)',
      count_sites >= 12, str(count_sites))
check('Android — BuildConfig.JB_APP_TOKEN (local.properties) · JsBridge.appToken() · AndroidNative.appToken 래퍼 · FlightAlertWorker 헤더',
      'buildConfigField("String", "JB_APP_TOKEN"' in GRADLE_TXT
      and 'dgProperties.getProperty("JB_APP_TOKEN")' in GRADLE_TXT
      and 'fun appToken(): String' in MAIN_KT and 'BuildConfig.JB_APP_TOKEN' in MAIN_KT
      and 'Native.appToken = function()' in html
      and 'setRequestProperty("X-JB-App-Token", BuildConfig.JB_APP_TOKEN)' in FLIGHT_KT
      and 'JB_APP_TOKEN=' in LP_TXT)

Q_TOK = r'''
var window = {};
''' + TOK_JS + r'''
var out = {};
window.JB_APP_TOKEN = 'tok-web';
out.hWorker = window.jb283WorkerHeaders('https://june-bee-ai.junseongwon544.workers.dev/?flight=KE1', { 'Accept':'application/json' });
out.hGoogle = window.jb283WorkerHeaders('https://generativelanguage.googleapis.com/v1beta/models', { 'Content-Type':'application/json' });
window.AndroidNative = { appToken:function(){ return 'tok-app'; } };
out.appWins = window.jb283WorkerHeaders('https://june-bee-ai.junseongwon544.workers.dev/community', {});
out.isWorkerA = window.jb283IsWorkerUrl('https://june-bee-ai.junseongwon544.workers.dev/?icn_wait=1');
out.isWorkerB = window.jb283IsWorkerUrl('https://example.com/api');
JSON.stringify(out);
'''
try:
    qt = json.loads(quickjs.Context().eval(Q_TOK))
except Exception as e:  # noqa: BLE001
    qt = {}
    print('  quickjs(token) 오류:', str(e)[:300])
check('quickjs: 워커 URL 에만 X-JB-App-Token 을 붙이고 다른 도메인엔 안 붙인다 · 앱 토큰(AndroidNative) 우선',
      qt.get('hWorker', {}).get('X-JB-App-Token') == 'tok-web' and qt.get('hWorker', {}).get('Accept') == 'application/json'
      and 'X-JB-App-Token' not in (qt.get('hGoogle') or {})
      and qt.get('appWins', {}).get('X-JB-App-Token') == 'tok-app'
      and qt.get('isWorkerA') is True and qt.get('isWorkerB') is False)
check('토큰 값이 index.html 에 하드코딩된 리터럴 자리표시 없이 들어 있다 (플레이스홀더 0)',
      '__JB_APP_TOKEN__' not in html)

# ======================================================================
print('\n[④ AI 연결 안내 창 [취소]/[확인]]')
# ======================================================================
first = cut('id="v265First" role="dialog"', '<!-- ==== v152', html)
check('#v265First — [취소](#v283FirstCancel) · [확인](#v283FirstOk) 두 버튼 (API 연결 바로가기 버튼 제거)',
      'id="v283FirstCancel" class="v283firstCancel">취소</button>' in first
      and 'id="v283FirstOk" class="v283firstOk">확인</button>' in first
      and 'API 연결 바로가기</button>' not in first)
check('v283FirstOk — v265FirstApi(키 칸 연결 화면) + openKeyPage238(구글 AI Studio 무료 키 페이지 열기)',
      'function v283FirstOk(' in html and 'v265FirstApi()' in func_src(html, 'v283FirstOk')
      and 'openKeyPage238()' in func_src(html, 'v283FirstOk')
      and 'https://aistudio.google.com/app/apikey' in func_src(html, 'openKeyPage238'))
check('와이어 — #v283FirstOk → v283FirstOk · #v283FirstCancel → v265FirstClose (닫기)',
      "v265WireOn('v283FirstOk', 'click', function(){ v283FirstOk(); });" in html
      and "v265WireOn('v283FirstCancel', 'click', function(){ v265FirstClose(); });" in html)
check('CSS — [취소]·[확인] 두 버튼 나란히(flex) · 56px · 확인은 강조색 · v283Cancel/v283Ok 7개 국어',
      '.v283firstBtns{display:flex' in html and 'min-height:56px' in cut('.v283firstCancel,.v283firstOk{', '}', html)
      and '.v283firstOk{border:0;background:var(--accent);color:#fff}' in html)

Q_OK = r'''
var window = {};
var __calls = [];
function v265FirstApi(){ __calls.push('firstApi'); return true; }
function openKeyPage238(){ __calls.push('keyPage'); return true; }
''' + func_src(html, 'v283FirstOk') + r'''
var out = {};
out.ok = v283FirstOk(); out.calls = __calls.slice();
JSON.stringify(out);
'''
try:
    qo = json.loads(quickjs.Context().eval(Q_OK))
except Exception as e:  # noqa: BLE001
    qo = {}
    print('  quickjs(firstOk) 오류:', str(e)[:200])
check('quickjs: [확인] → v265FirstApi + openKeyPage238 순서로 실행',
      qo.get('ok') is True and qo.get('calls') == ['firstApi', 'keyPage'], str(qo))

# ======================================================================
print('\n[⑤ ✨ AI 튜터 풀 업그레이드 + 음성 웨이브 오브]')
# ======================================================================
cm = cut('<div class="promodal" id="v265CallModal" hidden>', '<div class="promodal" id="aiModal" hidden>', html)
check('통화 창 — ✨ 반짝이는 음성 웨이브 오브 SVG(#v265CallAvatar.v283orb · v283wb 막대 5 · v283sp 별 3) · 🤖 제거',
      'v265cAvatar v283orb' in cm and 'v283orbSvg' in cm and cm.count('class="v283wb ') == 5
      and cm.count('class="v283sp ') == 3 and '🤖' not in cm)
check('연습할 언어 선택(#v283TutorLang · 7개 언어: English/日本語/中文/ไทย/Tiếng Việt/Español/한국어) · 모국어 안내(#v283TutorHint)',
      'id="v283TutorLang"' in cm and all(('<option value="%s">' % c) in cm for c in ['en', 'ja', 'zh', 'th', 'vi', 'es', 'ko'])
      and 'id="v283TutorHint"' in cm and 'id="v283TutorLangLab"' in cm)
check('격자 아이콘 #v265CallBtn — v283orbIco(음성 웨이브 오브) + 「AI 튜터」 라벨 (음성대화 #swipeHintLeft 아이콘은 그대로)',
      'v265callico v283orbIco' in html and 'id="v265CallLab">AI 튜터<' in html
      and 'id="swipeHintLeft"' in html and '>대화</span>' in html)
check('CSS — 오브 글로우/웨이브/스파클 애니메이션 · speaking 강조 · reduced-motion 정지 · 코치 말풍선(v283coach)',
      '@keyframes v283OrbGlow' in html and '@keyframes v283Wave' in html and '@keyframes v283Spark' in html
      and '.v265cAvatar.speaking .v283wb{animation-duration:.5s}' in html
      and '@media (prefers-reduced-motion:reduce){.v283orbHalo,.v283wb,.v283sp,.v283orbIco i,.v283orbIcoSpark{animation:none}}' in html
      and '.v265cSub .v283coach{' in html)
check('JS — 튜터 언어 저장(jb283_tutor_lang_v1) · 모국어(UI 언어)로 듣기(ko-KR 등) · 연습 언어로 읽기',
      "var V283_TUTOR_KEY = 'jb283_tutor_lang_v1';" in html
      and 'function v283TutorCode(' in html and 'function v283TutorSetCode(' in html
      and 'V283_SPEECH_LOCALE' in html and 'var v286RecLang = v286CallRecogLang();' in func_src(html, 'v265CallListen')
      and "if(v283tc === 'en'){ speakText(line, 'en'" in func_src(html, 'v265CallSpeak'))
check('프롬프트 — 연습 언어(원어)로 말하기 · 모국어로 번역/원어민 표현/상황 코칭/발음 교정 JSON(say,tr,tip,pron)',
      all(x in func_src(html, 'v265CallStartPrompt') for x in ['v283TutorName()', 'v283NativeName()', 'say', 'tr', 'tip', 'pron'])
      and all(x in func_src(html, 'v265CallReplyPrompt') for x in ['native ' , 'tip', 'pron', 'Reply with ONLY one JSON object'])
      and all(x in func_src(html, 'v265CallFinishPrompt') for x in ['native', 'awkward', 'pronunciation', 'Korean']))
check('코치 말풍선 — AI 답에 💡(tip) · 🗣️(pron) 를 붙이고 결과 카드에 「원어민이 자주 쓰는 표현」 섹션',
      "document.createElement('span'); ch.className = 'v283coach';" in func_src(html, 'v265CallAddSub')
      and "v265CallAddSub('ai', p.en, p.ko, false, '', p);" in func_src(html, 'v265CallUserSay')
      and 'v283TutorSecNative' in func_src(html, 'v265CallFinish'))
check('언어 변경 시 통화 재시작 · 7개 국어 v283Tutor* 키',
      "v265WireOn('v283TutorLang', 'change'" in html and "v283TutorSwitchToast" in html
      and all(row_langs_ok(html, k)[0] for k in ['v283TutorLangLab', 'v283TutorHint', 'v283TutorCoachTip', 'v283TutorCoachPron',
                                                 'v283TutorSwitchToast', 'v283TutorSecNative', 'v283TutorNativeNone']))

Q_PARSE = r'''
function v218ExtractJson(a){ return null; }
''' + func_src(html, 'v265CallParseEnKo') + r'''
var a = v265CallParseEnKo('{"say":"Hi! How was your day?","tr":"안녕! 오늘 어땠어?","tip":"native tip","pron":"stress Hi"}');
var b = v265CallParseEnKo('{"say":"Guten Tag","tr":"안녕하세요","tip":"t","pron":"p"');
var c = v265CallParseEnKo('  Just a plain reply  ');
var d = v265CallParseEnKo('{"en":"Hi! How was your day?","ko":"안녕하세요! 오늘 하루는 어땠어요?"}');
JSON.stringify({a:a,b:b,c:c,d:d});
'''
try:
    qp = json.loads(quickjs.Context().eval(Q_PARSE))
except Exception as e:  # noqa: BLE001
    qp = {}
    print('  quickjs(parse) 오류:', str(e)[:200])
check('quickjs: {say,tr,tip,pron} 파싱 · 잘린 JSON 도 살림 · 옛 {en,ko} 하위 호환',
      qp.get('a', {}).get('en') == 'Hi! How was your day?' and qp.get('a', {}).get('ko') == '안녕! 오늘 어땠어?'
      and qp.get('a', {}).get('tip') == 'native tip' and qp.get('a', {}).get('pron') == 'stress Hi'
      and qp.get('b', {}).get('en') == 'Guten Tag' and qp.get('b', {}).get('ko') == '안녕하세요'
      and qp.get('c', {}).get('en') == 'Just a plain reply'
      and qp.get('d', {}).get('ko') == '안녕하세요! 오늘 하루는 어땠어요?', str(qp)[:200])

Q_TUT = r'''
var __ls = {};
var localStorage = { getItem:function(k){ return __ls[k] == null ? null : __ls[k]; }, setItem:function(k,v){ __ls[k] = String(v); } };
var __ui = 'ko';
function v215UiLang(){ return __ui; }
''' + cut('  var V283_TUTOR_KEY = ', '  var v265Call = {', html) + r'''
var out = {};
out.def = v283TutorCode();
out.set = v283TutorSetCode('ja'); out.saved = __ls['jb283_tutor_lang_v1'];
out.nameJa = v283TutorName(); out.labelJa = v283TutorLabel();
out.natKo = v283NativeName(); out.speechKo = v283NativeSpeechLang();
__ui = 'en'; out.natEn = v283NativeName(); out.speechEn = v283NativeSpeechLang();
__ui = 'es'; out.speechEs = v283NativeSpeechLang();
JSON.stringify(out);
'''
try:
    qtt = json.loads(quickjs.Context().eval(Q_TUT))
except Exception as e:  # noqa: BLE001
    qtt = {}
    print('  quickjs(tutor) 오류:', str(e)[:300])
check('quickjs: 기본 연습 언어 English · 저장/불러오기(jb283_tutor_lang_v1) · 모국어(UI 언어)에 따라 인식 언어(ko-KR·en-US·es-ES)',
      qtt.get('def') == 'en' and qtt.get('set') == 'ja' and qtt.get('saved') == 'ja'
      and qtt.get('nameJa') == 'Japanese' and qtt.get('labelJa') == '日本語'
      and qtt.get('natKo') == 'Korean' and qtt.get('speechKo') == 'ko-KR'
      and qtt.get('natEn') == 'English' and qtt.get('speechEn') == 'en-US' and qtt.get('speechEs') == 'es-ES', str(qtt)[:200])

# ======================================================================
print('\n[⑥ 📸 여행 사진 일기 — 손글씨 스크랩북]')
# ======================================================================
dm = cut('<div class="promodal" id="v265DiaryModal" hidden>', '<!-- ==== v265 🎨 여행 비서 배경', html)
check('스크랩북 마크업 — #v283Scrap(줄노트) · #v283PolaRow · #v283ZoomHint · #v283Ticket(항공권 티켓 스티커) · 기존 ID 모두 유지',
      all(x in dm for x in ['v283Scrap', 'v283scrapHoles', 'v283PolaRow', 'v283ZoomHint', 'v283Ticket', 'v283TicketRoute', 'v283TicketBadge', 'v265DiaryView', 'v265DiaryDate', 'v265DiaryDayTitle', 'v265DiaryBody', 'v265DiaryRoute', 'v265DiaryRegen', 'v265DiarySave', 'v265DiarySaved']))
check('라이트박스 마크업 — #v283Lightbox · #v283LightboxImg · #v283LightboxClose · V178_LAYERS 에 등록(뒤로가기로 닫히기)',
      'id="v283Lightbox"' in html and 'id="v283LightboxImg"' in html and 'id="v283LightboxClose"' in html
      and "{ id:'v283Lightbox', close:function(){ try{ if(typeof v283LightboxClose === 'function') v283LightboxClose(); }catch(e){} } }," in html)
check('CSS — 줄노트 배경(repeating-linear-gradient) · 손글씨 폰트(Nanum Pen Script/Gaegu/Caveat) · 테이프(::before) 폴라로이드(transform rotate) · 3D 그림자 · 티켓 스티커',
      '.v283scrap{' in html and 'repeating-linear-gradient(180deg,transparent 0,transparent 30px' in html
      and "font-family:'Nanum Pen Script','Gaegu','Caveat'" in html
      and '.v283pola::before{content:\'\';position:absolute;top:-10px;' in html
      and 'box-shadow:0 10px 18px rgba(0,0,0,.28),0 2px 3px rgba(0,0,0,.18)' in html
      and 'transform:rotate(var(--v283r,-4deg))' in html
      and '.v283ticket{' in html and 'transform:rotate(5deg)' in html
      and '#v283Lightbox{z-index:1760;' in html)
check('손글씨 웹폰트 link (Gaegu · Nanum Pen Script · Caveat) — 오프라인이면 시스템 필기체로 대체',
      'fonts.googleapis.com/css2?family=Caveat' in html and 'Nanum+Pen+Script' in html and 'Gaegu' in html)
check('JS — 사진 썸네일(v283PhotoThumbs) · 스크랩북 그리기(v283DiaryPaintExtras) · 사진 누르면 크게(v283LightboxOpen/Close) · 저장 일기에 imgs 저장',
      all(('function ' + n + '(') in html for n in ['v283PhotoThumbs', 'v283DiaryPaintExtras', 'v283LightboxOpen', 'v283LightboxClose', 'v283TicketInfo'])
      and 'v283PhotoThumbs(day.photos, 3)' in html and 'imgs:ctx.imgs || []' in html and 'imgs: r.imgs || []' in html
      and 'data-v283-pola=' in func_src(html, 'v283DiaryPaintExtras')
      and "try{ v283DiaryPaintExtras(d); }catch(e283d){}" in func_src(html, 'v265DiaryRender'))

Q_DIARY = r'''
var __els = {};
function $(id){ return __els[id] || null; }
function __mk(id){ return { id:id, hidden:true, innerHTML:'', src:'', alt:'', textContent:'' }; }
['v283PolaRow','v283ZoomHint','v283TicketBadge','v283TicketSub','v283TicketRoute','v283Lightbox','v283LightboxImg','v283LightboxCap'].forEach(function(id){ __els[id] = __mk(id); });
var localStorage = { getItem:function(){ return JSON.stringify({ eticket:{ from:'ICN', to:'BKK', date:'2027-03-02' } }); } };
function v215T(k){ return k; }
function v215Esc(s){ return String(s == null ? '' : s); }
function v265TimeHM(ms){ return '09:30'; }
''' + func_src(html, 'v283TicketInfo') + '\n' + func_src(html, 'v283LightboxOpen') + '\n' + func_src(html, 'v283LightboxClose') + '\n' + func_src(html, 'v283DiaryPaintExtras') + r'''
var out = {};
var d = { imgs:[ { src:'data:image/jpeg;base64,AAA', time:1 }, { src:'data:image/jpeg;base64,BBB', time:2 } ] };
out.n = v283DiaryPaintExtras(d);
out.row = __els.v283PolaRow.innerHTML;
out.ticket = __els.v283TicketRoute.textContent;
out.hintHidden = __els.v283ZoomHint.hidden;
out.open = v283LightboxOpen(1); out.lbShown = __els.v283Lightbox.hidden === false; out.lbSrc = __els.v283LightboxImg.src;
out.close = v283LightboxClose(); out.lbHidden = __els.v283Lightbox.hidden === true;
out.empty = v283DiaryPaintExtras({ imgs:[] }); out.rowHidden = __els.v283PolaRow.hidden === true;
JSON.stringify(out);
'''
try:
    qd = json.loads(quickjs.Context().eval(Q_DIARY))
except Exception as e:  # noqa: BLE001
    qd = {}
    print('  quickjs(diary) 오류:', str(e)[:300])
check('quickjs: 사진 2장 → 테이프 폴라로이드 버튼 2개 · 항공권 티켓 ICN → BKK · 2027-03 · 사진 누르면 크게 보기 → 닫기 · 사진 없으면 숨김',
      qd.get('n') == 2 and qd.get('row', '').count('class="v283pola"') == 2 and 'data-v283-pola="1"' in qd.get('row', '')
      and 'data:image/jpeg;base64,BBB' in qd.get('row', '')
      and qd.get('ticket') == 'ICN → BKK · 2027-03' and qd.get('hintHidden') is False
      and qd.get('open') is True and qd.get('lbShown') is True and qd.get('lbSrc') == 'data:image/jpeg;base64,BBB'
      and qd.get('close') is True and qd.get('lbHidden') is True
      and qd.get('empty') == 0 and qd.get('rowHidden') is True, str(qd)[:200])

# ======================================================================
print('\n[⑦ 🎛️ 비서 아이콘 꾹 눌러 순서 바꾸기 (여행 일기 · AI 튜터 포함)]')
# ======================================================================
IDS_LINE = "var IDS = ['v205RestFolder','v205PrepFolder','v210AirFolder','aiLiveBtn','hubViewerBtn','v210TransitBtn','v240AllToolsCell','v265DiaryCell','v265CallCell','v210HubBtn'];"
check('IDS 10칸 — 기존 8칸 + 여행 일기(#v265DiaryCell) · AI 튜터(#v265CallCell) · 🆘 없음 · localStorage jb_v214_icon_order_v1 그대로',
      IDS_LINE in html and 'aiSosBtn' not in cut('var IDS = [', '];', html)
      and "var KEY = 'jb_v214_icon_order_v1';" in html and 'LONG_MS = 350, MOVE_PX = 14' in html)
check('꾹 누르기(350ms) → 끌기(14px) 드래그 엔진 · 새 두 칸도 .v214cell 로 붙어 같은 그리드 order 로 저장 · 기존 부채꼴(롱프레스 하위 메뉴)과 충돌 없음(부채꼴 없는 아이콘은 곧바로 드래그)',
      'try{ el.classList.add(\'v214cell\'); }catch(e2){}' in html
      and 'window.__v215FanOpen(drag.el, drag.id)' in html
      and "if(e.id === 'v210HubBtn'){" in html)

# ======================================================================
print('\n[⑧ 👆 3단 순환 스와이프 + 🌏 커뮤니티 슬라이드 탭]')
# ======================================================================
check('aiSwipeModalIds 에 v276CommModal 포함 — 커뮤니티가 열린 동안 스와이프 핸들러가 비서를 닫지 않는다',
      "'aiModal', 'v276CommModal', 'aiVoiceModal'" in html)
fire = nocomment(func_src(html, 'aiSwipeFire'))
check('aiSwipeFire — close·left → v276OpenCommunity(커뮤니티) 먼저 시도 후 실패 시 닫기 · close·right → 닫기 · open·right → AI 대화 · open·left → 여행 비서',
      "if(aiSwipeMode === 'close')" in fire and 'v276OpenCommunity' in fire and "return 'community'" in fire
      and 'aiSwipeOpenAssistant' in fire and "return 'assistant'" in fire and 'aiSwipeOpenVoice()' in fire)
check('v178SwipeEnd — v276CommModal dx<0 → v283CommToTranslator(번역기로) · dx>0 → 패널닫기/v276CommBack(비서로) · aiModal dx<0 → 커뮤니티',
      "else if(dx < 0){\n            /* v283: 챕터 2 → 번역기" in html
      and "if(typeof v283CommToTranslator === 'function' && v283CommToTranslator()) return 'left';" in html
      and 'function v283CommToTranslator(){' in html
      and 'v276CommBack();' in func_src(html, 'v283CommToTranslator')
      and 'closeAiModal();' in func_src(html, 'v283CommToTranslator'))
check('🌏 커뮤니티 슬라이드 탭 — #v283CommTab (여행 비서 오른쪽 끝 · 🌏 · 커뮤니티 라벨 · 클릭/왼쪽으로 22px 밀기) · v276PaintTabs 가 커뮤니티 열리면 숨김',
      'class="v283commtab" id="v283CommTab"' in html and 'id="v283CommTabLab"' in html
      and 'function v283CommTabWire(){' in html and 'dx <= -22' in func_src(html, 'v283CommTabWire')
      and "var v283ct = v276El('v283CommTab'); if(v283ct) v283ct.hidden = !!commOn;" in html
      and '.v283commtab{position:fixed;right:0;top:46%' in html)
check('7개 국어 — 커뮤니티 탭 라벨/aria(v283CommTabLabel · v283CommTabAria) · v276ApplyLang 이 갱신',
      all(row_langs_ok(html, k)[0] for k in ['v283CommTabLabel', 'v283CommTabAria'])
      and "v283ct.title = v283ca;" in func_src(html, 'v276ApplyLang'))

SW3 = r'''
var aiSwipeMode = 'open', aiSwipeFired = false, aiSwipeArmed = true;
var __c = { voice:0, ai:0, close:0, comm:0, open:0 };
function aiSwipeOpenVoice(){ __c.voice++; return true; }
function aiSwipeOpenAssistant(){ __c.ai++; return true; }
function openAiModal(){ __c.open++; }
function closeAiModal(){ __c.close++; }
function v276CanOpenFromAssistant(){ return true; }
function v276OpenCommunity(d){ __c.comm++; return true; }
''' + func_src(html, 'aiSwipeFire') + r'''
var out = {};
out.a = aiSwipeFire('left'); out.cA = __c.ai;
aiSwipeFired = false; aiSwipeArmed = true;
out.b = aiSwipeFire('right'); out.cB = __c.voice;
aiSwipeMode = 'close'; aiSwipeFired = false; aiSwipeArmed = true;
out.c = aiSwipeFire('left'); out.cC = __c.comm;
aiSwipeFired = false; aiSwipeArmed = true;
out.d = aiSwipeFire('right'); out.cD = __c.close;
JSON.stringify(out);
'''
try:
    q3 = json.loads(quickjs.Context().eval(SW3))
except Exception as e:  # noqa: BLE001
    q3 = {}
    print('  quickjs(swipe3) 오류:', str(e)[:300])
check('quickjs 3단 순환 — 번역기 open·left → assistant · open·right → voice · 비서 close·left → community · close·right → close-assistant',
      q3.get('a') == 'assistant' and q3.get('cA') == 1 and q3.get('b') == 'right' and q3.get('cB') == 1
      and q3.get('c') == 'community' and q3.get('cC') == 1 and q3.get('d') == 'close-assistant' and q3.get('cD') == 1, str(q3))

Q_CT = r'''
var __calls = [];
function v276CommBack(){ __calls.push('commBack'); }
function closeAiModal(){ __calls.push('closeAi'); }
function v276ResetOnClose(){ __calls.push('reset'); }
''' + func_src(html, 'v283CommToTranslator') + r'''
var out = {}; out.ok = v283CommToTranslator(); out.calls = __calls.slice(); JSON.stringify(out);
'''
try:
    qct = json.loads(quickjs.Context().eval(Q_CT))
except Exception as e:  # noqa: BLE001
    qct = {}
    print('  quickjs(commToTr) 오류:', str(e)[:200])
check('quickjs: v283CommToTranslator — 커뮤니티 닫기 → 비서 닫기 → 번역기(리셋) 순서',
      qct.get('ok') is True and qct.get('calls') == ['commBack', 'closeAi', 'reset'], str(qct))

# ======================================================================
print('\n[⑨ 7개 국어 — V283_T · 갱신된 V265_T 라벨]')
# ======================================================================
V283T = cut('  var V283_T = {', '  (function(){ for(var k in V283_T)', html)
keys = ['v283Cancel', 'v283Ok', 'v283TutorLangLab', 'v283TutorHint', 'v283TutorCoachTip', 'v283TutorCoachPron', 'v283TutorSwitchToast',
        'v283TutorSecNative', 'v283TutorNativeNone', 'v283DiaryZoomHint', 'v283DiaryPhotoAlt', 'v283DiaryCloseZoom',
        'v283DiaryTicketBadge', 'v283DiaryTicketSub', 'v283CommTabAria', 'v283CommTabLabel']
bad = [k for k in keys if not row_langs_ok(V283T, k)[0]]
check('V283_T 새 키 %d개 모두 7개 국어 · 비한국어 한글 0건' % len(keys), not bad, str(bad))
V265T = cut('  var V265_T = {', '  (function(){ for(var k in V265_T)', html)
v265keys = ['v265CallLab', 'v265CallTitle', 'v265CallLimit', 'v265CallListening', 'v265CallPlaceholder', 'v265CallResultHead',
            'v265CallSecSentences', 'v265CallSecAwkward', 'v265CallSecPron', 'v265CallNoSR', 'v265CallNoSpeech']
bad2 = [k for k in v265keys if not row_langs_ok(V265T, k)[0]]
check('V265_T AI 튜터 라벨 %d개 7개 국어 · 비한국어 한글 0건 (AI 튜터 · 모국어 코칭 문구)' % len(v265keys), not bad2, str(bad2))
check('v265ApplyLang — [취소]/[확인] · 튜터 라벨/힌트(v283TutorSync)도 화면 언어로',
      "v265SetTx('v283FirstCancel', 'v283Cancel');" in html and "v265SetTx('v283FirstOk', 'v283Ok');" in html
      and 'v283TutorSync()' in func_src(html, 'v265ApplyLang'))

print('\n' + '=' * 74)
print('v283 checks: %d / %d OK, %d failed' % (checks[0] - len(fails), checks[0], len(fails)))
if fails:
    for f in fails:
        print('  - FAILED:', f)
    sys.exit(1)
print('ALL v283 CHECKS PASSED')
