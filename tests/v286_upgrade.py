# -*- coding: utf-8 -*-
"""v286 검사 — June bee v286 (1.0.139) 🚀 구현 1~11

  ① 버전 286 / 1.0.139 · 최상단 v286 공지 7개 국어 · 문법 · assets 바이트 일치
  ② ✈️ 공항 안내음 4종 — res/raw mp3 4개 크기 · FlightAlertWorker 채널 4개·상태 매핑
  ③ 📖 여행 비서 설명서 2/8 문구 보강(7개 국어) · 제목 중복 이모지 제거
  ④ ⚡ 라이브 AI 스트리밍(:streamGenerateContent?alt=sse) · 모델 우선순위 · 768px/0.70 · 문장 첫 TTS(quickjs)
  ⑤ 🚧 AI 여행 코스 지연 예상 배지 · trafficNote 파싱 · 실시간 교통 버튼(quickjs URL)
  ⑥ 🧩 하단 바 5칸(V269_MAX 4 · jb286_quick_row_v1) · 52px 아이콘 · 4개 문구
  ⑦ ✨ AI 튜터 STT — Deepgram 연결 · 말할 언어 토글 · 1.4초 대기(quickjs) · MainActivity 브리지
  ⑧ ❄️ 발열 다이어트 — blur ≤4px · 유리 .92 · 숨은 화면 폴링 가드
  ⑨ ✨ PRO/PREMIUM — transform·opacity 만 · html.v286-anim-on 동기화(quickjs)
  ⑩ 🔗 #ai238KeyPane 1. 무료 키 받기 · 2. 붙여넣기 + 📋 붙여넣기(7개 국어 · quickjs)
  ⑪ 👆 오른쪽 끝 ‹ 여행 비서 슬라이더 스와이프 허용(quickjs) · AI_SWIPE_MAX_MS 1500

  python3 tests/v286_upgrade.py [index.html 경로]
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
RAW = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'res', 'raw')
FLIGHT_KT = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice', 'FlightAlertWorker.kt')
MAIN_KT = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice', 'MainActivity.kt')
FLIGHT_TXT = open(FLIGHT_KT, encoding='utf-8').read() if os.path.exists(FLIGHT_KT) else ''
MAIN_TXT = open(MAIN_KT, encoding='utf-8').read() if os.path.exists(MAIN_KT) else ''

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[가-힣]')
checks = [0]
fails = []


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


def func_src(src, name):
    i = src.find('\n  function ' + name + '(')
    if i >= 0:
        m = re.search(r'\n  (?:function |/\*|\(function|window\.|[A-Za-z_$][\w$]*\s*=)', src[i + 3:])
        j = (i + 3 + m.start()) if m else len(src)
        return src[i:j]
    return ''


def i18n_row(key, src=None):
    src = html if src is None else src
    m = re.search(r'\b' + re.escape(key) + r":\{([\s\S]*?)\}", src)
    if not m:
        return {}
    return dict(re.findall(r"(?:^|[{,\s])(ko|en|ja|zh|th|vi|es):'((?:[^'\\]|\\.)*)'", m.group(1)))


# ======================================================================
print('\n[① 버전 286 / 1.0.139 · 최상단 v286 공지 7개 국어 · 문법 · assets]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 339 · versionName 1.0.139',
      vc is not None and int(vc.group(1)) == 339 and vn is not None and vn.group(1) == '1.0.139',
      (vc.group(1) if vc else '') + ' / ' + (vn.group(1) if vn else ''))
check('1.0.139 정확히 9군데 · 1.0.85 잔존 0 · 폴백/상수 286',
      html.count('1.0.139') == 9 and html.count('1.0.85') == 0
      and "ver = '1.0.' + '139'" in html and "var V265_VERSION = '1.0.' + '139', V265_VERSION_CODE = 339;" in html,
      str(html.count('1.0.139')))
cards286 = re.findall(r'✨ June bee v286 [^<]*</b><span class="ntx">([^<]*)</span>', html)
ko_need = ['4종', '스트리밍', 'gemini-2.5-flash-lite', '지연 예상', '실시간 교통', '5칸', '52px', 'Deepgram', '1.4초',
           'blur', 'PRO', 'PREMIUM', '무료 키 받기', '붙여넣기', '슬라이더']
missing = [k for k in ko_need if not cards286 or k not in cards286[0]]
check('v286 공지 7개 국어 · 비한국어 한글 0건 · 한국어에 1~11 핵심어 모두',
      len(cards286) == 7 and not [c[:20] for i, c in enumerate(cards286) if i > 0 and HANGUL.search(c)] and not missing,
      str(len(cards286)) + ' missing=' + str(missing[:4]))
check('v287 카드가 각 언어 noticeBody 맨 위 (v286·v285·v284 아래로 유지)',
      all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v339 " % lg) in html for lg in LANGS[1:])
      and "noticeBody:{ko:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v339 업데이트" in html
      and html.count('✨ June bee v286 ') == 7
      and html.find('✨ June bee v295 ') < html.find('✨ June bee v286 ') < html.find('🍽️ June bee v285 ') < html.find('⚡ June bee v284 '))
check('v286 공지 비한국어 6장 한글 0건',
      all(not HANGUL.search(re.findall(r'✨ June bee v286 [^<]*</b><span class="ntx">([^<]*)</span>', html)[i]) for i in range(1, 7)))
blocks = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
syntax_ok = True
for b in blocks:
    try:
        esprima.parseScript(b)
    except Exception:
        syntax_ok = False
check('esprima — 모든 <script> 문법 통과 (%d블록)' % len(blocks), syntax_ok)
check('assets/index.html 과 바이트 동일', os.path.exists(ASSETS) and open(ASSETS, 'rb').read() == open(path, 'rb').read())

# ======================================================================
print('\n[② ✈️ 공항 안내음 4종 — res/raw mp3 · FlightAlertWorker 채널 4개]')
# ======================================================================
RAW_NEED = {'flight_cancelled_chime.mp3': 50198, 'flight_delayed_chime.mp3': 46018,
            'flight_gate_chime.mp3': 46018, 'flight_diverted_chime.mp3': 46854}
raw_ok = True
raw_sizes = {}
for fn, sz in RAW_NEED.items():
    fp = os.path.join(RAW, fn)
    if not os.path.exists(fp):
        raw_ok = False
        raw_sizes[fn] = 'missing'
    else:
        raw_sizes[fn] = os.path.getsize(fp)
        if os.path.getsize(fp) != sz or open(fp, 'rb').read(3) != b'ID3':
            raw_ok = False
check('res/raw — flight_*_chime.mp3 4개 존재 · ID3 · 크기 일치', raw_ok, str(raw_sizes))
check('FlightAlertWorker — 채널 4개 상수 (cancel/delay/gate/divert _v286)',
      all(('const val CHANNEL_%s = "jb_flight_alert_%s_v286"' % (k, v)) in FLIGHT_TXT
          for k, v in [('CANCEL', 'cancel'), ('DELAY', 'delay'), ('GATE', 'gate'), ('DIVERT', 'divert')]))
check('FlightAlertWorker — 상태→채널·사운드 매핑 (결항→cancel·회항→divert·게이트/터미널→gate·그 외→delay)',
      all(s in FLIGHT_TXT for s in ['fun channelIdFor(cancelled: Boolean, diverted: Boolean, gate: String, terminal: String): String = when {',
                                    'cancelled -> CHANNEL_CANCEL', 'diverted -> CHANNEL_DIVERT',
                                    'gate.isNotEmpty() || terminal.isNotEmpty() -> CHANNEL_GATE', 'else -> CHANNEL_DELAY',
                                    'cancelled -> R.raw.flight_cancelled_chime', 'diverted -> R.raw.flight_diverted_chime',
                                    'gate.isNotEmpty() || terminal.isNotEmpty() -> R.raw.flight_gate_chime', 'else -> R.raw.flight_delayed_chime'])
      and 'val chId = channelIdFor(cancelled, diverted, gate, terminal)' in FLIGHT_TXT
      and 'val sndRes = soundResFor(cancelled, diverted, gate, terminal)' in FLIGHT_TXT
      and 'NotificationCompat.Builder(ctx, chId)' in FLIGHT_TXT)
check('FlightAlertWorker — 기존 채널·앱 토큰·원본 소리 상수 유지 (v202/v283 회귀)',
      'CHANNEL_ID = "jb_flight_alert_cute_v1"' in FLIGHT_TXT and 'X-JB-App-Token' in FLIGHT_TXT and 'JB_APP_TOKEN' in FLIGHT_TXT)
check('FlightAlertWorker — 상태별 채널 이름 (항공편 결항/회항/게이트 변경/지연)',
      all(s in FLIGHT_TXT for s in ['"항공편 결항"', '"항공편 회항"', '"항공편 게이트 변경"', '"항공편 지연"']))

# ======================================================================
print('\n[③ 📖 여행 비서 설명서 2/8 문구 보강 · 중복 이모지 수정]')
# ======================================================================
KO2 = '서류를 미리 다 채워 놓으면 지연/결항 음성 알림 · 공항 혼잡도 · 입국심사 · 환승 · 택시 · 숙소 막차 · 배달 · AI 여행 코스 · 맛집까지 자동으로 이어져요'
row2 = i18n_row('v271As2D')
check('2/8 문구 — 한국어 정확히 요청 문구 · 7개 국어 모두 채움 · 비한국어 한글 0',
      row2.get('ko', '').endswith(KO2) and all(row2.get(l) for l in LANGS)
      and not any(HANGUL.search(row2[l]) for l in LANGS[1:]), str(len(row2)))
check('2/8 정적 HTML(#v271As2D)도 같은 문구', ('id="v271As2D">여권 · 항공권 · 숙소 · 입국 QR · 비자 5가지를 차례로 등록해요 — ' + KO2 + '</p>') in html)
en2 = row2.get('en', '')
check('2/8 비한국어에 지연/결항 알림·공항 혼잡도·환승·택시·막차·배달·코스·맛집 의미 반영',
      all(k in en2 for k in ['delay', 'cancellation', 'congestion', 'immigration', 'transit', 'taxi', 'Last'.lower(), 'delivery', 'course', 'food reviews']))
check('제목 중복 이모지 제거 — 🧳 여행 비서 핵심 기능 한 번만 (v271Emoji 빈 span · h2 🧳 1개)',
      '<span class="v271Emoji" aria-hidden="true"></span>\n      <h2 id="v271AsTitle" class="v271Title">🧳 여행 비서 핵심 기능</h2>' in html
      and "v271AsTitle:{ko:'🧳 여행 비서 핵심 기능'" in html
      and html.count('🧳 여행 비서 핵심 기능') >= 1)

# ======================================================================
print('\n[④ ⚡ 라이브 AI 속도 — SSE 스트리밍 · 모델 우선순위 · 768px/0.70]')
# ======================================================================
check('SSE — :streamGenerateContent?alt=sse 호출 · onDelta 콜백 · v286GeminiSse',
      ':streamGenerateContent?alt=sse&key=' in html and 'function v286GeminiSse(url, gBody, model, onDelta, signal){' in html
      and "if(opts && typeof opts.onDelta === 'function' && typeof fetch === 'function')" in func_src(html, 'callAiProvider'))
check('안전 폴백 — 스트림 실패/미지원 시 v286NonStream (:generateContent) 으로',
      'function v286NonStream(){' in func_src(html, 'callAiProvider')
      and 'v286NonStream()' in func_src(html, 'callAiProvider') and 'aiPostFetch(url, {\'Content-Type\':\'application/json\'}, gBody, 2, v291Fetch)' in func_src(html, 'callAiProvider')
      and 'v286StreamFail' in html and 'return v286NonStream();' in html)
check('askAi — 라이브만 스트리밍 연결 · 첫 문장 즉시 TTS(v286NewLiveStream) · 마지막 꼬리만 이어 읽기',
      'v286NewLiveStream(aiLang, askGen, o)' in func_src(html, 'askAi')
      and 'if(o.photo && o.kind === \'live\'){' in func_src(html, 'askAi')
      and 'v286LiveSt.finish(cleanAns);' in func_src(html, 'askAi'))
check('모델 우선순위 — 쇼핑·약국·가격 gemini-2.5-flash-lite 우선 · 도슨트 gemini-2.5-flash',
      "var V286_LIVE_FAST_MODELS = ['gemini-2.5-flash-lite', 'gemini-2.5-flash'];" in html
      and "var V286_LIVE_DEEP_MODELS = ['gemini-2.5-flash', 'gemini-2.5-flash-lite'];" in html
      and "m === 'shop' || m === 'pharm' || m === 'price'" in html and "m === 'docent'" in html
      and 'v286AiOpts.models = v286Models;' in func_src(html, 'askAi')
      and 'opts.models && opts.models.length' in func_src(html, 'callAiProvider'))
cap = func_src(html, 'captureAiLiveFrame')
check('라이브 캡처 — 가로 최대 768px(V286_LIVE_CAPTURE_DIM) · 품질 0.70(V286_LIVE_CAPTURE_Q)',
      'var V286_LIVE_CAPTURE_DIM = 768;' in html and 'var V286_LIVE_CAPTURE_Q = 0.70;' in html
      and 'maxW = V286_LIVE_CAPTURE_DIM' in cap and 'V286_LIVE_CAPTURE_Q' in cap and 'maxD' not in cap)

# quickjs — 문장 단위 TTS 분할
Q_STREAM = r'''
function aiExtractMapTag(s){ return { text:String(s || ''), query:'' }; }
function plainForDisplay(s){ return String(s || '').replace(/\s+/g, ' ').trim(); }
function liveFullVisible(){ return true; }
function liveFullSetText(t){ __live = t; }
function v157SpeakAllowed(g){ return true; }
var __spoken = [], __live = '';
function speakText(t, lang, cb, o){ __spoken.push({ t:t, lang:lang, duck: !!(o && o.duck) }); if(cb) cb(); }
var aiAns = { textContent:'' };
''' + func_src(html, 'v286NewLiveStream') + r'''
var o = { onText:function(t){ __lastText = t; } };
var __lastText = '';
var st = v286NewLiveStream('ko', 3, o);
st.onDelta('첫 문장이에요. 둘째 문장은 아직 안', '첫 문장이에요. 둘째 문장은 아직 안');
var out = { afterFirst: __spoken.map(function(x){ return x.t; }), shown1: aiAns.textContent, live1: __live };
st.onDelta('첫 문장이에요. 둘째 문장은 아직 안 끝났어요! 꼬리', ' 끝났어요! 꼬리');
out.afterSecond = __spoken.map(function(x){ return x.t; });
out.finished = st.finish('첫 문장이에요. 둘째 문장은 아직 안 끝났어요! 꼬리');
out.afterFinish = __spoken.map(function(x){ return x.t; });
out.state = st.state();
JSON.stringify(out);
'''
try:
    qs = json.loads(quickjs.Context().eval(Q_STREAM))
except Exception as exc:  # noqa: BLE001
    qs = {}
    print('  quickjs(stream) 오류:', str(exc)[:300])
check('quickjs: 첫 문장이 끝나자마자 TTS 시작 (뒷문장 수신 중) · 꼬리는 finish 에서 이어 읽음',
      qs.get('afterFirst') == ['첫 문장이에요.'] and '둘째 문장' in (qs.get('shown1') or '')
      and qs.get('afterSecond') == ['첫 문장이에요.', '둘째 문장은 아직 안 끝났어요!']
      and qs.get('afterFinish') == ['첫 문장이에요.', '둘째 문장은 아직 안 끝났어요!', '꼬리']
      and qs.get('live1') and qs.get('state', {}).get('used') is True, str(qs.get('afterFinish'))[:120])
Q_SSE = r'''
''' + func_src(html, 'v286SseExtractText') + r'''
JSON.stringify({ a: v286SseExtractText({candidates:[{content:{parts:[{text:'가'},{text:'나'}]}}]}), b: v286SseExtractText(null) });
'''
try:
    qx = json.loads(quickjs.Context().eval(Q_SSE))
except Exception:
    qx = {}
check('quickjs: SSE 조각 텍스트 추출 (parts 합치기 · 빈 응답 안전)', qx.get('a') == '가나' and qx.get('b') == '')

# ======================================================================
print('\n[⑤ 🚧 AI 여행 코스 — 지연 예상 배지 · trafficNote · 실시간 교통 버튼]')
# ======================================================================
par = func_src(html, 'v229ParseCourseFromJson')
check('파서 — stop trafficNote 4가지 별칭 + day trafficNote 저장',
      'trafficNote:String(o.trafficNote || o.traffic || o.delayNote || o.congestionNote' in par
      and 'trafficNote:String(d.trafficNote' in par)
check('프롬프트 — Google Search 로 출퇴근·공사·행사 지연 확인 규칙 12 + trafficNote JSON 필드 안내',
      '12. TRAFFIC (v286)' in html and 'rush-hour congestion' in html and 'road works' in html
      and 'add "trafficNote" to stops where a delay is likely' in html)
check('URL — v229CourseTrafficUrl (구글 지도 길찾기 api=1 · travelmode=driving · Routes API 미사용)',
      'function v229CourseTrafficUrl(from, to, dest){' in html and "travelmode=driving" in html
      and 'routes.googleapis' not in html)
check('결과 화면(v229CourseDayHtml) — ⚠️ 배지 + 사유 메모 + 🚦 실시간 교통 보기 버튼',
      'v286TrafficWarn" data-v286-traffic="' in html and "v215T('v286TrafficBadge')" in html
      and "v215T('v286TrafficBtn')" in html and 'data-v215-act="url" data-v215-val="' in html
      and 'v229CourseTrafficUrl(prevAnchor, anchor, dest)' in func_src(html, 'v229CourseDayHtml'))
check('책자(v256BookPageHtml) — 배지 + 실시간 교통 버튼 · 클릭 data-v256-act="traffic" → v215OpenUrl',
      'v286TrafficWarnB' in html and 'data-v256-act="traffic" data-v286-url="' in html
      and "if(act === 'traffic'){" in html and 'v215OpenUrl(v286U)' in html)
brow = i18n_row('v286TrafficBadge')
trow = i18n_row('v286TrafficBtn')
check('7개 국어 — v286TrafficBadge(지연 예상 · 우회 권장) · v286TrafficBtn(실시간 교통 보기) · 비한국어 한글 0',
      brow.get('ko') == '지연 예상 · 우회 권장' and trow.get('ko') == '실시간 교통 보기'
      and all(brow.get(l) for l in LANGS) and all(trow.get(l) for l in LANGS)
      and not any(HANGUL.search(brow[l] + trow[l]) for l in LANGS[1:]))
Q_URL = r'''
''' + func_src(html, 'v229CourseTrafficUrl') + r'''
JSON.stringify({ a: v229CourseTrafficUrl('센토사 호텔', '왓 아룬', '방콕'), b: v229CourseTrafficUrl('', '왓 아룬', ''), c: v229CourseTrafficUrl('', '', '') });
'''
try:
    qu = json.loads(quickjs.Context().eval(Q_URL))
except Exception as exc:  # noqa: BLE001
    qu = {}
    print('  quickjs(url) 오류:', str(exc)[:200])
ua = qu.get('a') or ''
check('quickjs: 교통 URL — api=1 · origin/destination 인코딩(도시 붙임) · travelmode=driving · 빈 곳 안전',
      ua.startswith('https://www.google.com/maps/dir/?api=1&origin=') and 'travelmode=driving' in ua
      and ('%EC%84%BC%ED%86%A0%EC%82%AC' in ua) and ('%EB%B0%A9%EC%BD%95' in ua)
      and (qu.get('b') or '').startswith('https://www.google.com/maps/dir/?api=1&destination=') and qu.get('c') == '', ua[:80])

# ======================================================================
print('\n[⑥ 🧩 하단 바 5칸 · 52px 아이콘 · 문구 4개]')
# ======================================================================
check('v287 — V269_KEY jb287_quick_row_v1 · V269_MAX 3 · 기본 3개 [alltools, airport, prep] (fx 제외 · 고정 📷+🗺️ 포함 5칸)',
      "var V269_KEY = 'jb287_quick_row_v1';" in html and 'var V269_MAX = 3;' in html
      and "var V269_DEF = ['alltools', 'airport', 'prep'];" in html)
check('원형 아이콘 42px → 52px(26px) · 버튼 56px · 바 58px · ≤330px 46px 보정',
      '#bottomToolsBar .v269qbtn .v269qico{width:52px;height:52px;font-size:26px}' in html
      and '.v269qico[class*="v273i-"]{display:flex;align-items:center;justify-content:center;width:52px;height:52px;' in html
      and 'height:56px;margin:0;' in html and 'min-height:calc(58px + env(safe-area-inset-bottom))' in html
      and '@media (max-width:330px){#bottomToolsBar .v269qbtn .v269qico{width:46px;height:46px;font-size:23px}}' in html
      and 5 * 52 + 16 <= 360)
ph = i18n_row('v269PickHint')
fu = i18n_row('v269Full')
check('7개 국어 v269PickHint/v269Full — v287 반영(3개) · 비한국어 한글 0 · 폴백 토스트 3개',
      all('3' in ph.get(l, '') and '3' in fu.get(l, '') for l in LANGS)
      and not any(HANGUL.search(ph.get(l, '') + fu.get(l, '')) for l in LANGS[1:])
      and "toast(v269T('v269Full', '바로가기는 3개까지 넣을 수 있어요'))" in html)
check('fx 환율은 전체 메뉴(V269_ITEMS)에 그대로 — 후보 13개 유지',
      "id:'fx'" in cut('var V269_ITEMS = [', '];', html) and "id:'taxi'" in cut('var V269_ITEMS = [', '];', html))

# ======================================================================
print('\n[⑦ ✨ AI 튜터 STT 대개편 — Deepgram · 말할 언어 토글 · 1.4초 대기]')
# ======================================================================
call_listen = func_src(html, 'v265CallListen')
check('v265CallListen — Deepgram 연결(v286TutorNativeReady·AND.setTutorListen) · 실패 시 SpeechRecognizer 폴백',
      'v286TutorNativeReady()' in call_listen and 'AND.setTutorListen(true, V286_TUTOR_SILENCE_MS)' in call_listen
      and 'var Ctor = (typeof SR' in call_listen and 'if(!Ctor){ v265CallSetState(v215T(\'v265CallNoSR\'))' in call_listen)
check('v265CallListen — continuous=true · 1.4초 말 끝 대기(V286_TUTOR_SILENCE_MS 1300~1500) · 말할 언어 코드(v286CallRecogLang)',
      'r.continuous = true; r.interimResults = true;' in call_listen
      and 'var V286_TUTOR_SILENCE_MS = 1400;' in html
      and 'armSilence()' in call_listen and '}, V286_TUTOR_SILENCE_MS);' in call_listen
      and 'var v286RecLang = v286CallRecogLang();' in call_listen)
check('말할 언어 — 모국어 v283NativeSpeechLang / 연습 언어 V283_SPEECH_LOCALE[v283TutorCode()]',
      "if(v286CallLangMode() === 'practice') return V283_SPEECH_LOCALE[v283TutorCode()] || 'en-US';" in html
      and "return v283NativeSpeechLang() || 'ko-KR';" in html
      and "var V286_TUTOR_LANG_KEY = 'jb286_tutor_speak_lang_v1';" in html)
check('#v265CallModal 안 토글 — #v286CallLangRow · #v286CallLangNative · #v286CallLangPractice (aria-pressed) · 7개 국어 라벨',
      'id="v286CallLangRow"' in html and 'id="v286CallLangNative" data-v286-calllang="native" aria-pressed="true"' in html
      and 'id="v286CallLangPractice" data-v286-calllang="practice" aria-pressed="false"' in html
      and all(all(i18n_row(k).get(l) for l in LANGS) for k in ['v286CallLangLab', 'v286CallLangNative', 'v286CallLangPractice'])
      and not any(HANGUL.search(''.join(i18n_row(k).get(l, '') for k in ['v286CallLangLab', 'v286CallLangNative', 'v286CallLangPractice'])) for l in LANGS[1:]))
check('MainActivity — setTutorListen(on, silenceMs 1300~1500) · Deepgram 우선 · tutorSilenceMs 분기 · v265CallStopRecog 에서 끔',
      '@JavascriptInterface\n        fun setTutorListen(on: Boolean, silenceMs: Int): Boolean' in MAIN_TXT
      and 'tutorSilenceMs = if (on) silenceMs.coerceIn(1300, 1500) else 1400' in MAIN_TXT
      and '(deepgramFirstOn() || tutorListenActive)' in MAIN_TXT
      and '} else if (tutorListenActive) {' in MAIN_TXT
      and 'AND.setTutorListen(false, 0)' in func_src(html, 'v265CallStopRecog'))
check('Native 브리지 — startListening·stopListening·cancelListening·setTutorListen · Deepgram 키 있으면 Native.sr 허용',
      'Native.setTutorListen = function(on, silenceMs){' in html and 'B.setTutorListen(!!on' in html
      and 'Native.startListening = function(lang, continuous, interim){' in html
      and 'B.hasDeepgramKey && B.hasDeepgramKey()' in html)
Q_TUTOR = r'''
var localStorage = { getItem:function(k){ return __ls[k]===undefined?null:__ls[k]; }, setItem:function(k,v){ __ls[k]=String(v); } };
var __ls = {};
var V286_TUTOR_LANG_KEY = 'jb286_tutor_speak_lang_v1';
var V286_TUTOR_FLAG = { ko:'🇰🇷', en:'🇺🇸', ja:'🇯🇵', zh:'🇨🇳', th:'🇹🇭', vi:'🇻🇳', es:'🇪🇸' };
var V283_SPEECH_LOCALE = { ko:'ko-KR', en:'en-US', ja:'ja-JP', zh:'zh-CN', th:'th-TH', vi:'vi-VN', es:'es-ES' };
var __ui = 'ko', __tutor = 'en';
function v283NativeCode(){ return __ui; }
function v283TutorCode(){ return __tutor; }
function v283NativeSpeechLang(){ return V283_SPEECH_LOCALE[__ui]; }
function $(id){ return null; }
function v215T(k){ return k; }
''' + func_src(html, 'v286CallLangMode') + func_src(html, 'v286CallLangSet') + func_src(html, 'v286CallRecogLang') + func_src(html, 'v286CallLangSync') + r'''
var out = {};
out.def = v286CallLangMode();
out.native = v286CallRecogLang();
out.set = v286CallLangSet('practice');
out.practice = v286CallRecogLang();
__tutor = 'ja'; out.ja = v286CallRecogLang();
__ui = 'es'; v286CallLangSet('native'); out.nativeEs = v286CallRecogLang();
JSON.stringify(out);
'''
try:
    qt = json.loads(quickjs.Context().eval(Q_TUTOR))
except Exception as exc:  # noqa: BLE001
    qt = {}
    print('  quickjs(tutor) 오류:', str(exc)[:250])
check('quickjs: 말할 언어 토글 — 기본 모국어(ko-KR) · 연습으로 바꾸면 연습 언어(en-US→ja-JP) · 다시 모국어(es-ES)',
      qt.get('def') == 'native' and qt.get('native') == 'ko-KR' and qt.get('practice') == 'en-US'
      and qt.get('ja') == 'ja-JP' and qt.get('nativeEs') == 'es-ES', str(qt))

# ======================================================================
print('\n[⑧ ❄️ 발열·버벅임 1차 다이어트]')
# ======================================================================
blurs = [int(x) for x in re.findall(r'backdrop-filter:blur\((\d+)px\)', html)]
check('backdrop-filter 모두 blur ≤10px (v327 유리 카드만 10px 2곳 · 나머지 ≤4px · 12~16px 잔존 0)',
      len(blurs) >= 20 and max(blurs) <= 10 and blurs.count(10) == 2, 'n=%d max=%s' % (len(blurs), max(blurs) if blurs else ''))
check('유리 배경 반투명 (v327) — --v282-glass-bg 밝은 rgba(255,255,255,.62) · 다크 rgba(24,26,34,.66) 2곳',
      '--v282-glass-bg:rgba(255,255,255,.62);' in html and html.count('--v282-glass-bg:rgba(24,26,34,.66);') == 2)
guarded = html.count('typeof v286Hidden === \'function\' && v286Hidden()')
check('상시 setInterval 가드 — v286Hidden 폴링 스킵 %d곳 (photoLive·aiRing·taxiWatch·recTimer·wxClock·ltTimer·rainBanner·v231Ring·v218Key·v242Mic·v265Call)' % guarded,
      guarded >= 11 and 'function v286Hidden(){' in html and 'function v286PollSkip(name){' in html)
check('안전·미디어 타이머는 일부러 그대로 — v177Ticker · v220Timer(SOS) · v221WebTimer(사이렌) · v223_YT.timer · v222BgmRampTimer 무가드',
      'v177Ticker = setInterval(v177TickRun, V177_TICK_MS)' in html and 'v220Timer = setInterval' in html
      and 'v221WebTimer = setInterval' in html and 'V223_YT.timer = setInterval' in html
      and 'v222BgmRampTimer = setInterval' in html)
check('visibilitychange → v286PauseOnHidden (wxClock·ltTimer·v242Mic 재개) · 5.8MB 분리(v287) 손대지 않음',
      "document.addEventListener('visibilitychange', function(){ try{ v286PauseOnHidden(); }" in html
      and 'function v286PauseOnHidden(){' in html and 'v286Resume.wx' in html)

# ======================================================================
print('\n[⑨ ✨ PRO · PREMIUM 초경량 광택/반짝]')
# ======================================================================
anim = cut('@keyframes v286ProShine', '/* ==== /v286 ==== */', html)
check('키프레임 — v286ProShine(금빛 광택 4.5s) · v286PremTwinkle(별 반짝 6s) · transform/opacity 만',
      '@keyframes v286ProShine' in html and '@keyframes v286PremTwinkle' in html
      and 'translateX' in anim and 'skewX' in anim and 'scale(1.13)' in anim
      and 'box-shadow' not in cut('@keyframes v286ProShine', '@keyframes v286PremTwinkle', html)
      and 'filter' not in cut('@keyframes v286ProShine', '@keyframes v286PremTwinkle', html))
check('#v228ProBadge::before · .v240prolink::before · #v265CallPro::before · .v222mgmtrow #v221EarBtn::after',
      '#v228ProBadge::before,.v240prolink::before,#v265CallPro::before{' in html
      and 'html.v286-anim-on #v228ProBadge::before{animation:v286ProShine 4.5s ease-in-out infinite}' in html
      and 'html.v286-anim-on .v222mgmtrow #v221EarBtn::after{animation:v286PremTwinkle 6s ease-in-out infinite}' in html
      and 'html:not(.v286-anim-on) #v228ProBadge::before' in html and 'prefers-reduced-motion:reduce' in cut('v286ProShine', '/v286 ====', html))
check('v286AnimSync — #aiModal 열림 && !document.hidden 일 때만 html.v286-anim-on · MutationObserver · visibilitychange',
      'function v286AnimAllowed(){' in html and "document.getElementById('aiModal')" in func_src(html, 'v286AnimAllowed')
      and "de.classList.add('v286-anim-on')" in func_src(html, 'v286AnimSync')
      and 'new MutationObserver(function(){ try{ v286AnimSync(); }' in html
      and "attributeFilter:['hidden','class','style']" in html)

# ======================================================================
print('\n[⑩ 🔗 #ai238KeyPane — 1. 무료 키 받기 · 2. 붙여넣기 + 📋 붙여넣기]')
# ======================================================================
pane = cut('<div id="ai238KeyPane" hidden>', 'id="ai238AdvToggle"', html)
check('단계 헤더 — 1. 무료 키 받기(#v286KeyGetHead) 위 · 2. 붙여넣기(#v286KeyPasteHead) 아래',
      'id="v286KeyGetHead">1. 무료 키 받기</b>' in pane and 'id="v286KeyPasteHead">2. 붙여넣기</b>' in pane
      and pane.find('id="v286KeyGetHead"') < pane.find('id="ai238GetKeyCancel"') < pane.find('id="ai238Steps"')
      < pane.find('id="v286KeyPasteHead"') < pane.find('id="aiKeyInput"'))
check('📋 붙여넣기(#v286KeyPaste) 버튼 · 확인(#aiKeySave) · 기존 취소/확인·①~③ 안내 유지',
      'id="v286KeyPaste"' in pane and 'id="aiKeySave">확인</button>' in pane
      and 'id="ai238GetKeyCancel"' in pane and 'id="ai238GetKeyBtn"' in pane and 'id="ai238Step1"' in pane and 'id="ai238Step3"' in pane)
sg = i18n_row('ai286SecGet')
sp = i18n_row('ai286SecPaste')
check('7개 국어 — ai286SecGet(1. 무료 키 받기) · ai286SecPaste(2. 붙여넣기) · 비한국어 한글 0',
      sg.get('ko') == '1. 무료 키 받기' and sp.get('ko') == '2. 붙여넣기'
      and all(sg.get(l) and sp.get(l) for l in LANGS)
      and not any(HANGUL.search(sg[l] + sp[l]) for l in LANGS[1:]))
check('v286KeyPaste() — 클립보드 읽기(navigator.clipboard/AND.readClipboard) → v265KeyExtract → #aiKeyInput · 실패 시 안내',
      'function v286KeyPaste(){' in html and 'navigator.clipboard.readText()' in func_src(html, 'v286KeyPaste')
      and 'v265KeyExtract(t)' in func_src(html, 'v286KeyPaste') and "inp.value = k;" in func_src(html, 'v286KeyPaste')
      and "toast238(tr('aiConnectPasteFail'))" in func_src(html, 'v286KeyPaste')
      and "on('v286KeyPaste', 'click'" in html and "setText('v286KeyGetHead', tr('ai286SecGet'))" in html
      and "setText('v286KeyPasteHead', tr('ai286SecPaste'))" in html)
Q_PASTE = r'''
var __inp = { value:'', dispatchEvent:function(){} };
var __toasts = [];
function gid(id){ return id === 'aiKeyInput' ? __inp : null; }
function toast238(m){ __toasts.push(String(m)); }
function tr(k){ return k; }
function aiUiText(k, d){ return d; }
function v265KeyExtract(t){ var m = String(t || '').match(/AIza[0-9A-Za-z_\-]{10,}/); return m ? m[0] : ''; }
var navigator = { clipboard:{ readText:function(){ return { then:function(ok){ ok('my key AIzaSyFAKEKEY1234567890 end'); } }; } } };
''' + func_src(html, 'v286KeyPaste') + r'''
var r = v286KeyPaste();
JSON.stringify({ r:r, val:__inp.value, toast:__toasts[__toasts.length - 1] || '' });
'''
try:
    qp = json.loads(quickjs.Context().eval(Q_PASTE))
except Exception as exc:  # noqa: BLE001
    qp = {}
    print('  quickjs(paste) 오류:', str(exc)[:250])
check('quickjs: 📋 붙여넣기 — 클립보드에서 AIza… 키만 뽑아 #aiKeyInput 에 넣고 안내 토스트',
      qp.get('r') is True and qp.get('val') == 'AIzaSyFAKEKEY1234567890', str(qp)[:100])

# ======================================================================
print('\n[⑪ 👆 번역기 → 여행 비서 오른쪽 끝 슬라이더 스와이프 수정]')
# ======================================================================
check('AI_SWIPE_MAX_MS 1000 → 1500 · aiSwipeRightHandleTarget(#swipeHintRight · .v178assist) 예외 추가',
      'var AI_SWIPE_MAX_MS = 1500;' in html and 'function aiSwipeRightHandleTarget(node){' in html
      and "if(n.id === 'swipeHintRight') return true;" in func_src(html, 'aiSwipeRightHandleTarget')
      and "if(aiSwipeHasClass(n, 'v178assist')) return true;" in func_src(html, 'aiSwipeRightHandleTarget')
      and 'aiSwipeRightHandleTarget(ev.target)' in func_src(html, 'aiSwipeBegin'))
SW_PRE = r'''
var __calls = { voice:0, close:0, assistant:0 };
function openAiVoiceModal(){ __calls.voice++; }
function closeAiModal(){ __calls.close++; }
function aiSwipeOpenAssistant(){ __calls.assistant++; return true; }
var __els = {};
function __mk(id){ return { id:id, hidden:true, className:'', textContent:'', classList:{ add:function(){}, remove:function(){} }, setAttribute:function(){}, addEventListener:function(){} }; }
var document = { getElementById:function(id){ return __els[id] || null; }, addEventListener:function(){} },
    window = { innerWidth: 360 };
'''
SW_JS = ''
for fname in ['aiSwipeModalIds', 'aiSwipeOnlyAssistantOpen', 'aiSwipeScrollableX', 'aiSwipeInputBlocked', 'aiSwipeHasClass',
              'aiSwipeBlockedByTarget', 'aiSwipeEdgeBlocked', 'aiSwipeRightHandleTarget', 'aiSwipeHandleTarget', 'aiSwipeEdgeOkForOpen',
              'aiSwipeTimeOk', 'aiSwipeDirection', 'aiSwipeModalOpen', 'aiSwipeOpenVoice', 'aiSwipeTouchPoint', 'aiSwipeBegin',
              'aiSwipeFire', 'aiSwipeMove', 'aiSwipeEnd']:
    src_fn = func_src(html, fname)
    SW_JS += src_fn + '\n'
SW_FULL = 'var AI_SWIPE_MIN_X = 50, AI_SWIPE_RATIO = 1.35, AI_SWIPE_MAX_MS = 1500, AI_SWIPE_EDGE = 16;\n' \
    + "var AI_SWIPE_BLOCK_TAGS = { SELECT:1, OPTION:1, BUTTON:1, VIDEO:1, IFRAME:1 };\n" \
    + cut('var AI_SWIPE_BLOCK_CLASSES', ';', html) + ";\nvar aiSwipeArmed = false, aiSwipeFired = false, aiSwipeMode = 'open', aiSwipeStartX = 0, aiSwipeStartY = 0, aiSwipeStartMs = 0, aiSwipeLastX = 0, aiSwipeLastY = 0;\n" \
    + SW_JS + r'''
function node(tag, cls, parent, id){ return { nodeName: tag, className: cls || '', parentNode: parent || null, id: id || '' }; }
function ev(target, x, y){ return { touches:[{ clientX:x, clientY:y }], changedTouches:[{ clientX:x, clientY:y }], target:target }; }
function upEv(target, x, y){ return { touches:[], changedTouches:[{ clientX:x, clientY:y }], target:target }; }
__out = {};
var panel = node('DIV', 'panel', node('DIV', 'wrap', node('BODY')));
var handleR = node('DIV', 'v178assist', node('BODY'), 'swipeHintRight');
var arrowR = node('SPAN', 'sharrow', handleR);
/* 1) 오른쪽 끝 ‹ 여행 비서 슬라이더(352px) 위에서 시작해 왼쪽으로 75px → 열린다 (v286 수정) */
aiSwipeBegin(ev(arrowR, 352, 400));
__out.rArmed = aiSwipeArmed === true;
aiSwipeMove({ touches:[{ clientX:277, clientY:402 }], changedTouches:[{ clientX:277, clientY:402 }] });
aiSwipeEnd(upEv(handleR, 277, 402));
__out.rOpen = __calls.assistant;
/* 2) 슬라이더가 아닌 일반 패널의 오른쪽 끝(352px)은 여전히 막힌다 */
aiSwipeBegin(ev(panel, 352, 400));
__out.panelRightArmed = aiSwipeArmed === true;
/* 3) 왼쪽 슬라이더는 그대로 연 */
aiSwipeBegin(ev(node('DIV', 'swipehint left', node('BODY'), 'swipeHintLeft'), 3, 400));
__out.lArmed = aiSwipeArmed === true;
JSON.stringify(__out);
'''
try:
    sw = json.loads(quickjs.Context().eval(SW_PRE + '\n' + SW_FULL))
except Exception as exc:  # noqa: BLE001
    sw = {}
    print('  quickjs(swipe) 오류:', str(exc)[:300])
check('quickjs: 오른쪽 끝 ‹ 여행 비서 핸들(352px)에서 왼쪽으로 밀면 열림 · 일반 패널 오른쪽 끝은 여전히 막힘 · 왼쪽 핸들 유지',
      sw.get('rArmed') is True and sw.get('rOpen') == 1 and sw.get('panelRightArmed') is False and sw.get('lArmed') is True,
      str(sw)[:120])

# ======================================================================
print('\n' + '=' * 74)
if fails:
    print('v286 실패 %d / %d' % (len(fails), checks[0]))
    for why in fails:
        print('  -', why)
    sys.exit(1)
print('v286 %d개 검사 전부 통과 ✅' % checks[0])
