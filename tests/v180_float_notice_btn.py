# -*- coding: utf-8 -*-
"""v180 검사 — ① 🐝 PRO 플로팅 토글을 헤더 공지(📢) 바로 앞으로 (번역기 첫 화면 왼쪽 아래 제거)
            ② 🧳 여행비서 Bento — 맨 위 큰 3칸(🎥 라이브 · 🛫 공항 혼잡도 · 🪪 입국심사 한꺼번에 보기)
               + 서류·숙소 2×2 + 여행 정보 2×2 (빈 칸 없이)
            ③ 비서(#aiModal)는 오른쪽으로 밀 때만 닫힌다 — 아래로 밀어 닫기 제거
            ④ 자동 대화 TTS 에코 2중 필터 — 읽는 동안 마이크 잠금 · 읽기 끝 1초 뒤 재개 ·
               읽은 문장과 3.5초 안에 70% 이상 닮으면 버린다 (JS + MainActivity.kt)
            ⑤ 🧳 비서 기본 — 앱 첫 화면이 비서, 오른쪽으로 밀면 번역기
            ⑥ 🔒 서류 금고 → 🔒 여권 정보 (7개 국어)
            ⑦ versionCode 180 / versionName 1.8.1 · 3파일 동일 · 문법

  python3 tests/v180_float_notice_btn.py [index.html 경로]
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
GRADLE = open(os.path.join(ROOT, 'android', 'app', 'build.gradle.kts'), encoding='utf-8').read()
KT_PATH = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon',
                       'translatorvoice', 'MainActivity.kt')
KT = open(KT_PATH, encoding='utf-8').read()
CSS = html[html.index('<style>'):html.index('</style>')]

fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-40s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-40s %s' % (name, detail))


def block(a, b, src=None, start=0):
    src = html if src is None else src
    i = src.find(a, start)
    if i < 0:
        return ''
    j = src.find(b, i)
    if j < 0:
        return src[i:]
    return src[i:j + len(b)]


def func_src(src, name):
    i = src.find('function ' + name + '(')
    if i < 0:
        return ''
    j = src.find('{', i)
    depth, k, in_str = 0, j, None
    while k < len(src):
        c = src[k]
        if in_str:
            if c == '\\':
                k += 2
                continue
            if c == in_str:
                in_str = None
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


def kt_fun(src, name, start=0):
    """Kotlin 의 fun name(...) { ... } 본문을 중괄호 짝으로 잘라 온다"""
    i = src.find('fun ' + name + '(', start)
    if i < 0:
        return ''
    j = src.find('{', i)
    if j < 0:
        return ''
    depth, k = 0, j
    while k < len(src):
        c = src[k]
        if c == '{':
            depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0:
                return src[i:k + 1]
        k += 1
    return ''


LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']


def dict_line(key):
    m = re.search(r'\n    ' + re.escape(key) + r':\{(.*?)\},\n', html, re.S)
    return m.group(1) if m else ''


def langs_of(key):
    body = dict_line(key)
    out = {}
    for L in LANGS:
        mm = re.search(r"(?:^|, )%s:'((?:[^'\\\n]|\\.)*)'" % L, body)
        out[L] = mm.group(1) if mm else ''
    return out


BRAND = block('<div class="brandline">', '<div class="topacts">')
AI_MK = block('<div class="promodal" id="aiModal"', '<div id="aiSettingsBox"')
TOP = block('<div id="aiPhotoGrid" class="v178liveonly v180core">', '</div>')
ROW = block('<div id="aiTripRowV174">', '</div>')

print('v180 검사 —', path)

# ======================================================================
# ① 헤더 🐝 PRO 플로팅 토글
# ======================================================================
print('\n[① 🐝 PRO 플로팅 토글 — 공지 앞]')
check('mk_in_header', 'id="v178FloatBtn"' in BRAND and 'id="topNoticeBtn"' in BRAND,
      '헤더(.brandline) 안')
check('mk_before_notice', 0 <= BRAND.find('id="v178FloatBtn"') < BRAND.find('id="topNoticeBtn"'),
      '공지(📢) 바로 앞')
check('mk_one_only', html.count('id="v178FloatBtn"') == 1, '버튼은 하나 (왼쪽 아래 것은 옮김)')
check('mk_bee_icon', '<span class="v178fbee">🐝</span>' in BRAND and 'class="v178fpro">PRO' in BRAND,
      '🐝 + PRO 배지 = 플로팅 아이콘과 같은 모양')
check('css_circle', re.search(r'#v178FloatBtn\{[^}]*border-radius:50%', CSS) is not None
      and re.search(r'#v178FloatBtn\{[^}]*position:static', CSS) is not None,
      '동그라미 · 고정(fixed) 아님')
check('css_no_bottomleft', '#v178FloatBtn{position:fixed' not in CSS
      and 'bottom:calc(env(safe-area-inset-bottom) + 86px)' not in html, '왼쪽 아래 자리 제거')
check('css_on_off', '#v178FloatBtn.on{' in CSS and 'linear-gradient(155deg,#FFD43B,#FFB020)' in CSS
      and 'grayscale(1) opacity(.55)' in CSS, '켜짐 노랑 / 꺼짐 회색')
check('css_header_fit', '.brandline > #v184WidgetBtn{margin-left:auto}' in CSS
      and '.brandline > #topNoticeBtn{margin-left:0}' in CSS
      and '@media (max-width:340px){ .brandline > .jbtag{display:none} }' in CSS,
      '헤더 오른쪽 정렬 · 아주 좁은 폰 폴백')
check('js_toggle', 'function v178FloatToggle(' in html and 'setFloatingBubbleEnabled(want)' in html,
      '눌러로 켜고 끄기 (설정 동기화 · 토스트)')
check('js_paint_state', "b.setAttribute('aria-pressed'" in html and "b.classList.add('off')" in html,
      '켜짐/꺼짐 표시 (aria-pressed · off 클래스)')
check('js_wire', "b.addEventListener('click', function(){ v178FloatToggle(); })" in html, '버튼 배선')
check('i18n_top_hint', "맨 위 🐝 PRO 버튼을 눌러 주세요" in html
      and '화면 왼쪽 🫧 버튼' not in html, '권한 안내는 맨 위 버튼을 가리킨다')
check('i18n_float_on', "v178FloatOn:{ko:'🐝 PRO 플로팅 대기 아이콘 켜짐" in html, '7개 국어 켜짐/꺼짐 문구')
i18n_float = True
for k in ['v178FloatOn', 'v178FloatOff', 'v178FloatOnToast', 'v178FloatOffToast', 'v178FloatPermHint']:
    d = langs_of(k)
    if not all(d[L] for L in LANGS):
        i18n_float = False
    for L in LANGS[1:]:
        if re.search(r'[가-힣]', d[L]):
            i18n_float = False
check('i18n_float_all', i18n_float, '플로팅 문구 5개 × 7개 국어')

# ======================================================================
# ② 여행비서 Bento — 맨 위 큰 3칸 + 2×2 두 벌
# ======================================================================
print('\n[② 여행비서 Bento]')
check('top_three', 'id="aiLiveBtn"' in TOP and 'id="hubAirportBtn"' in TOP and 'id="hubViewerBtn"' in TOP,
      '맨 위 = 🎥 라이브 · 🛫 공항 혼잡도 · 🪪 입국심사')
check('top_order', 0 <= TOP.find('id="aiLiveBtn"') < TOP.find('id="hubAirportBtn"') < TOP.find('id="hubViewerBtn"'),
      '라이브 옆에 공항 · 입국심사')
check('top_big_icon', 'class="aigicon"' in TOP and 'font-size:26px' in block('#aiPhotoGrid.v180core > button .aigicon{', '}'),
      '아이콘 키움 (26px)')
check('top_css', '#aiPhotoGrid.v180core{grid-template-columns:repeat(3,minmax(0,1fr))' in CSS
      and '#aiPhotoGrid.v180core > button{aspect-ratio:1/1;min-height:104px' in CSS, '3열 큰 카드')
check('top_air_gradient', 'linear-gradient(158deg,#38BDF8' in block('#aiPhotoGrid.v180core #hubAirportBtn{', '}'),
      '공항 혼잡도 스카이→네이비 그대로')
check('top_pro_badges', "#aiPhotoGrid.v180core #hubAirportBtn::after,\n  #aiPhotoGrid.v180core #hubViewerBtn::after{content:'PRO'" in CSS,
      '두 카드에 작은 PRO 배지')
check('docs_2x2', ROW.count('class="v174btn"') == 4 and 'id="hubEntryBtn"' in ROW and 'id="hubStayBtn"' in ROW
      and 'id="hubVaultBtn"' in ROW and 'id="hubLastTrainBtn"' in ROW, '서류·숙소 4칸 (2×2)')
check('docs_no_lone_row', 'id="aiTripRowV169"' not in AI_MK and 'id="v174Split"' not in AI_MK,
      '한 칸짜리 금고 줄 · 반반 칸 제거')
check('info_2x2', 'id="hubWeatherBtn"' in AI_MK and 'id="hubPlacesBtn"' in AI_MK
      and 'id="hubTipBtn"' in AI_MK and 'id="hubChatBtn"' in AI_MK
      and '#aiTripRow3 > #aiSosBtn{grid-column:span 2}' in CSS, 'v184: 여행 정보 맨 아래 줄 (날씨·맛집 / 긴급·대사관·팁·수다방)')
# v184: 소녀는 긴급·대사관 줄 바로 아래(격자 맨 아래)로 내려왔다
check('walker_kept', 'id="aiTravelWalker"' in AI_MK and AI_MK.find('id="aiTravelWalker"') > AI_MK.find('id="aiTripRow3"')
      and AI_MK.find('id="aiTravelWalker"') < AI_MK.find('id="aiTripVer"'),
      'v184: 캐리어 소녀는 격자 맨 아래(긴급·대사관 줄 아래)')
check('i18n_viewlab', langs_of('v180ViewLab').get('ko') == '입국심사 한꺼번에 보기'
      and langs_of('v180ViewLabRet').get('ko') == '출국심사 한꺼번에 보기', 'v180 새 문구')
no_hangul = True
for k in ['v180ViewLab', 'v180ViewLabRet']:
    d = langs_of(k)
    if not all(d[L] for L in LANGS):
        no_hangul = False
    for L in LANGS[1:]:
        if re.search(r'[가-힣]', d[L]):
            no_hangul = False
check('i18n_viewlab_all', no_hangul, '새 문구 2개 × 7개 국어')
check('js_lang_wire', "sub('hubViewerBtn', '.aiglab', 'v180ViewLab')" in html, '화면 언어 갈아 끼우기')
check('js_return_label', "v179El('hubViewerLab')" in func_src(html, 'v179ApplyModeUi')
      and "v180ViewLabRet" in func_src(html, 'v179ApplyModeUi'), '리턴 모드 = 🛫 출국심사 한꺼번에 보기')

# ======================================================================
# ③ 비서는 오른쪽으로 밀 때만 닫힌다
# ======================================================================
print('\n[③ 비서 스와이프 닫기 — 오른쪽만]')
SWIPE = func_src(html, 'v178SwipeEnd')
check('swipe_right_only', "L.id === 'aiModal' && dx < 0" in SWIPE, '비서는 왼쪽으로 밀면 안 닫힌다')
check('swipe_no_down', 'dy >= 60' not in SWIPE and "'down'" not in SWIPE, '아래로 밀어 닫기 제거')
check('swipe_other_kept', "v178CloseLayer(L); return (dx < 0) ? 'left' : 'right';" in SWIPE,
      '다른 창은 좌우 스와이프 그대로')

# ======================================================================
# ④ 자동 대화 TTS 에코 2중 필터
# ======================================================================
print('\n[④ TTS 에코 2중 필터]')
check('js_gap_1s', 'var V156_SPEAK_GAP_MS = 1000;' in html and 'var V177_ECHO_GAP_MS = 1000;' in html
      and 'var V177_ECHO_GAP_BT_MS = 1300;' in html, '읽기 끝 → 1초(이어폰 1.3초) 뒤 재개')
check('js_echo_const', 'var V180_ECHO_MS = 6000;' in html and 'var V180_ECHO_SIM = 0.70;' in html
      and 'var V180_ECHO_MIN_LEN = 4;' in html, 'v194: 6초 · 70% · 최소 4글자 (삼성 늦은 결과까지)')
check('js_echo_fn', 'function v180IsTtsEcho(' in html and 'v177SpokeEndAt >= 0' in html,
      '읽기가 끝난 시각부터 센다')
check('js_echo_used', 'typeof v180IsTtsEcho === \'function\' && v180IsTtsEcho(q)' in html
      and 'if(typeof v180IsTtsEcho === \'function\' && v180IsTtsEcho(q, now)) return true;' in html,
      '번역 전 · v177IsEcho 양쪽에서 먼저 거른다')
check('js_speak_end_at', 'v177SpokeEndAt = v177Now();' in func_src(html, 'v177NoteSpeakEnd')
      and 'v177SpokeEndAt = v177Now();' in func_src(html, 'v177NoteSpeakStopped'), '읽기 끝/중단 시각 기록')
check('kt_gap_1s', 'const val TTS_MIC_GAP_MS = 1000L' in KT, 'Kotlin: 읽기 뒤 1초')
BL = kt_fun(KT, 'beginListen')
check('kt_busy_never', 'if (ttsBusy) {' in BL and 'if (tries >= 40) return' in BL,
      '읽는 중에는 마이크를 열지 않는다 (최대 10초 미룸)')
check('kt_echo_const', 'const val TTS_ECHO_WINDOW_MS = 6000L' in KT and 'const val TTS_ECHO_SIM = 0.70' in KT,
      'Kotlin: v194 6초 · 70%')
check('kt_echo_fn', 'function ttsEchoCheck' not in KT and 'private fun ttsEchoCheck(' in KT
      and 'private fun ttsEchoNorm(' in KT and 'private fun ttsEchoSim(' in KT, '정규화 · 유사도 · 판정')
check('kt_echo_partial', 'if (ttsEchoCheck(text)) return' in KT, '조각(partial)은 넘기지 않는다')
ON_RESULTS = kt_fun(KT, 'onResults')
WHISPER = block('ws.start(langTag, object : WhisperSpeech.Callback', 'override fun onNoSpeech()', KT)
check('kt_echo_final', 'ttsEchoCheck(text)' in ON_RESULTS
      and 'emit("srError", "code" to "no-speech")' in ON_RESULTS, '마무리(final)는 no-speech 로 다시 듣기')
check('kt_echo_whisper', 'ttsEchoCheck(text)' in WHISPER and 'emit("srError", "code" to "no-speech")' in WHISPER,
      'whisper 결과도 거른다')
check('kt_echo_text_saved', 'ttsEchoText = ttsEchoNorm(text)' in KT and 'ttsEchoAt = ttsEndedAt' in KT,
      '읽은 문장과 끝난 시각을 기록')

# ======================================================================
# ⑤ 🧳 비서 기본 — 첫 화면이 비서, 오른쪽으로 밀면 번역기
# ======================================================================
print('\n[⑤ 비서 기본 첫 화면]')
check('set_buttons', 'id="v175HomeTranslator"' in html and 'id="v175HomeAssistant"' in html
      and '🧳 여행비서 기본' in html, '설정에 두 버튼')
check('boot_assistant', 'if(v175OpenAssistant()){' in func_src(html, 'v175Boot')
      and 'v180EnsureAssistantHome' in func_src(html, 'v175Boot'), '부팅 때 비서를 연다 + 다시 확인')
check('keep_fn', 'function v180EnsureAssistantHome(' in html
      and '> 3000) return false' in func_src(html, 'v180EnsureAssistantHome')
      and 'if(v180Touched) return false' in func_src(html, 'v180EnsureAssistantHome'),
      '스플래시 뒤 3초 안에 한 번 더 (사용자가 만졌으면 안 함)')
check('peek_skip', "v175HomeModeSafe() === 'assistant') return false;"
      in func_src(html, 'v165Peek'), '비서 기본이면 비서 peek 는 띄우지 않는다')
check('home_i18n', all(langs_of('v175HomeAssistant')[L] for L in LANGS)
      and '🧳 여행비서 기본' == langs_of('v175HomeAssistant')['ko'], '7개 국어 (비서 기본)')

# ======================================================================
# ⑥ 🔒 서류 금고 → 🔒 여권 정보
# ======================================================================
print('\n[⑥ 🔒 여권 정보]')
vault = langs_of('hubVaultBtn')
title = langs_of('vaultTitle')
check('vault_label', vault.get('ko') == '🔒 여권 정보' and vault.get('en') == '🔒 Passport Info'
      and vault.get('ja') == '🔒 パスポート情報' and vault.get('zh') == '🔒 护照信息'
      and vault.get('th') == '🔒 ข้อมูลหนังสือเดินทาง' and vault.get('vi') == '🔒 Thông tin hộ chiếu'
      and vault.get('es') == '🔒 Info. de pasaporte', '버튼 라벨 7개 국어')
check('vault_title', title.get('ko') == '🔒 여권 정보' and title.get('en') == '🔒 Passport Info',
      '#vaultModal 제목 7개 국어')
check('vault_markup', '<span class="p168lab">🔒 여권 정보</span>' in AI_MK
      and '<h3 id="vaultTitle">🔒 여권 정보</h3>' in html, '버튼 · 모달 제목')
check('vault_old_gone', '🔒 서류 금고<' not in html and '🔒 서류 금고 :' not in html
      and "ko:'🔒 서류 금고'" not in html, '옛 이름(서류 금고) 남지 않음')
check('vault_saved_text', "v169Text('vaultTitle', v169T('vaultTitle', '🔒 여권 정보'))" in html,
      'JS 기본값도 여권 정보')
check('vault_keep_id', 'id="hubVaultBtn"' in AI_MK and 'id="vaultModal"' in html
      and "on('hubVaultBtn', vaultOpen)" in html, 'ID·동작 그대로')

# ======================================================================
# ⑦ 버전 · 자산 동기화 · 문법
# ======================================================================
print('\n[⑦ 버전 · 문법]')
check('ver_code', 'versionCode = 184' in GRADLE, 'versionCode 180')
check('ver_name', 'versionName = "1.8.4"' in GRADLE, 'versionName 1.8.1')
check('ver_footer', '<div class="footver">June bee Version 1.8.4</div>' in html
      and 'June bee Version 1.7.9' not in html, '푸터 1.8.1')
check('ver_aitrip', 'id="aiTripVer">June bee Version 1.8.4' in html, '여행비서 버전 표기')
check('ver_dict', "appVersion:{ko:'June bee Version 1.8.4'" in html, 'appVersion 사전')
check('ver_notice', 'June bee v180 업데이트' in html and html.count('June bee v180') >= 7, '공지 v180 (7개 국어)')
if os.path.exists(ASSETS):
    a = open(ASSETS, encoding='utf-8').read()
    check('asset_bytes', html == a, '같음' if html == a else '%d vs %d' % (len(html), len(a)))
else:
    check('asset_bytes', False, 'assets/index.html 없음')
blocks_js = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
bad = 0
for b in blocks_js:
    try:
        esprima.parseScript(b)
    except Exception:
        bad += 1
check('js_syntax', bad == 0, 'script %d개 문법 통과' % len(blocks_js))

# ======================================================================
# ⑧ 실행 — 플로팅 토글 · 에코 필터 · 비서 첫 화면
# ======================================================================
print('\n[⑧ 실행]')
_fi = html.find("var V178_FLOAT_KEY = 'v178_float_on_v1';")
_fj = html.find('/* ---------- ⑥ 자동 대화 모드', _fi)
FLOAT_JS = html[_fi:_fj]        # 끝 표시(주석)는 넣지 않는다 — 주석이 열린 채로 끝나면 문법 오류
ECHO_JS = func_src(html, 'v180IsTtsEcho')
KEEP_JS = func_src(html, 'v180EnsureAssistantHome')
check('blk_float', len(FLOAT_JS) > 1500, '플로팅 블록 %d 바이트' % len(FLOAT_JS))
check('blk_echo', len(ECHO_JS) > 500, '에코 블록 %d 바이트' % len(ECHO_JS))
check('blk_keep', len(KEEP_JS) > 200, '비서 첫 화면 블록 %d 바이트' % len(KEEP_JS))

PRE = r'''
var __els = {}, __calls = { floatSet: null, toast: [], open: 0 };
function __mk(id){
  var e = { id:id, hidden:true, textContent:'', className:'', style:{}, _h:{}, children:[],
    classList:{ add:function(c){ e.className = (e.className ? e.className + ' ' : '') + c; },
                remove:function(c){ e.className = e.className.replace(new RegExp('(^| )' + c + '( |$)'), ' ').trim(); },
                contains:function(c){ return (' ' + e.className + ' ').indexOf(' ' + c + ' ') >= 0; } },
    setAttribute:function(k, v){ this['__' + k] = v; },
    getAttribute:function(k){ return this['__' + k]; },
    addEventListener:function(ev, fn){ (this._h[ev] = this._h[ev] || []).push(fn); },
    fire:function(ev, a){ (this._h[ev] || []).forEach(function(f){ f(a || {}); }); }
  };
  __els[id] = e; return e;
}
var __store = {};
var localStorage = { getItem:function(k){ return (k in __store) ? __store[k] : null; },
                     setItem:function(k, v){ __store[k] = String(v); },
                     removeItem:function(k){ delete __store[k]; } };
var window = { AndroidNative:null, addEventListener:function(){} };
var document = { getElementById:function(id){ return __els[id] || null; }, addEventListener:function(){} };
function setTimeout(fn, ms){ return 0; }
function clearTimeout(){}
function v178El(id){ return __els[id] || null; }
function v178T(k, d){ return (d == null) ? String(k) : d; }
function v178Toast(m){ __calls.toast.push(String(m)); return true; }
function v171BubblePaint(){ return true; }
/* v180 에코 판정이 쓰는 값·도우미 */
var V180_ECHO_MS = 3500, V180_ECHO_SIM = 0.70, V180_ECHO_MIN_LEN = 4;
var v177SpokeText = '', v177SpokeAt = -1, v177SpokeEndAt = -1, __NOW = 1000000;
function v177Now(){ return __NOW; }
function cleanNorm(t){ return String(t == null ? '' : t).toLowerCase().replace(/[\s.,!?~…·'"“”‘’()\[\]{}:;\/\\\-–—_]+/g, ''); }
function cleanLev(a, b){
  var n = a.length, m = b.length, i, j, prev = [], cur = [];
  for(j = 0; j <= m; j++) prev[j] = j;
  for(i = 1; i <= n; i++){
    cur[0] = i;
    for(j = 1; j <= m; j++){
      cur[j] = Math.min(prev[j] + 1, cur[j-1] + 1, prev[j-1] + (a[i-1] === b[j-1] ? 0 : 1));
    }
    var t = prev; prev = cur; cur = t;
  }
  return prev[m];
}
function cleanSim(a, b){
  var x = cleanNorm(a), y = cleanNorm(b);
  if(!x && !y) return 1;
  if(!x || !y) return 0;
  return 1 - (cleanLev(x, y) / Math.max(x.length, y.length));
}
/* 비서 첫 화면 */
var v180BootAt = 1000000, v180Touched = false;
function v180AssistantHome(){ return __calls.mode === 'assistant'; }
function v175El(id){ return __els[id] || null; }
function v175OpenAssistant(){ __calls.open++; var m = v175El('aiModal'); if(m) m.hidden = false; return true; }
var R = {};
'''

TEST = r'''
/* ---------- ① 플로팅 토글 ---------- */
__mk('v178FloatBtn');
R.float_web = v178FloatToggle() === false;      // 웹(다리 없음) → 안내만
R.float_hidden_web = __els.v178FloatBtn.hidden === true;
window.AndroidNative = { ok:true,
  setFloatingBubbleEnabled:function(v){ __calls.floatSet = v; return true; },
  isFloatingBubbleEnabled:function(){ return true; },
  hasFloatingBubblePermission:function(){ return true; } };
R.float_paint = v178FloatPaint() === true && __els.v178FloatBtn.classList.contains('on')
                && __els.v178FloatBtn.getAttribute('aria-pressed') === 'true';
R.float_off = v178FloatToggle() === false && __calls.floatSet === false
              && __els.v178FloatBtn.classList.contains('off')
              && __els.v178FloatBtn.getAttribute('aria-pressed') === 'false';
R.float_on = v178FloatToggle() === true && __calls.floatSet === true
             && __els.v178FloatBtn.classList.contains('on');
R.float_toast = __calls.toast.length > 0;

/* ---------- ② 에코 2중 필터 ---------- */
v177SpokeText = '집에 가고 싶어요';
v177SpokeAt = __NOW; v177SpokeEndAt = __NOW;
R.echo_same = v180IsTtsEcho('집에 가고 싶어요') === true;
R.echo_punct = v180IsTtsEcho('집에가고싶어요!') === true;
R.echo_similar = v180IsTtsEcho('집에 가고 싶어') === true;          // 3.5초 · 70% 규칙
R.echo_inside = v180IsTtsEcho('집에 가고 싶어요 정말') === true;
R.echo_other = v180IsTtsEcho('맥주 한 잔 주세요') === false;
R.echo_short = v180IsTtsEcho('네') === false;
R.echo_late = (function(){ __NOW += 3600; var v = v180IsTtsEcho('집에 가고 싶어요'); __NOW -= 3600; return v; })() === false;

/* ---------- ③ 비서 기본 첫 화면 ---------- */
v180BootAt = (new Date()).getTime();       // 방금 부팅한 셈
__mk('aiModal'); __els.aiModal.hidden = true;
__calls.mode = 'assistant';
R.keep_open = v180EnsureAssistantHome() === true && __els.aiModal.hidden === false;
__els.aiModal.hidden = false;
R.keep_already = v180EnsureAssistantHome() === false;
__els.aiModal.hidden = true;
v180Touched = true;
R.keep_touched = v180EnsureAssistantHome() === false && __els.aiModal.hidden === true;
v180Touched = false;
__calls.mode = 'translator';
R.keep_translator = v180EnsureAssistantHome() === false;
__calls.mode = 'assistant';
v180BootAt = (new Date()).getTime() - 4000;
R.keep_late = v180EnsureAssistantHome() === false;
JSON.stringify(R);
'''

ctx = quickjs.Context()
ctx.eval(PRE + '\n' + FLOAT_JS + '\n' + ECHO_JS + '\n' + KEEP_JS + '\n' + TEST + '\n')
res = json.loads(ctx.eval('JSON.stringify(R)'))

check('run_float_web', res.get('float_web') is True, '웹에서는 안내만')
check('run_float_hidden', res.get('float_hidden_web') is True, '안드로이드가 아니면 숨김')
check('run_float_paint', res.get('float_paint') is True, '켜짐 표시 (on · aria-pressed)')
check('run_float_off', res.get('float_off') is True, '눌러서 끄기 → 서비스 끔 · off')
check('run_float_on', res.get('float_on') is True, '다시 눌러 켜기 → 서비스 켬 · on')
check('run_float_toast', res.get('float_toast') is True, '토스트 안내')
check('run_echo_same', res.get('echo_same') is True, '읽은 문장 그대로 → 에코')
check('run_echo_punct', res.get('echo_punct') is True, '공백·문장부호 무시')
check('run_echo_similar', res.get('echo_similar') is True, '70% 이상 닮으면 에코')
check('run_echo_inside', res.get('echo_inside') is True, '품고 있어도 에코')
check('run_echo_other', res.get('echo_other') is True, '다른 말은 통과')
check('run_echo_short', res.get('echo_short') is True, '"네" 는 막지 않는다')
check('run_echo_late', res.get('echo_late') is True, '3.5초가 지나면 진짜 말로 본다')
check('run_keep_open', res.get('keep_open') is True, '비서 기본 → 첫 화면에 비서')
check('run_keep_already', res.get('keep_already') is True, '이미 열려 있으면 건드리지 않는다')
check('run_keep_touched', res.get('keep_touched') is True, '사용자가 만진 뒤에는 다시 열지 않는다')
check('run_keep_translator', res.get('keep_translator') is True, '번역기 기본이면 안 연다')
check('run_keep_late', res.get('keep_late') is True, '3초가 지나면 다시 열지 않는다')

print('\n%d개 검사 · 실패 %d%s' % (checks[0], len(fails), (' — ' + ', '.join(fails)) if fails else ''))
if fails:
    sys.exit(1)
print('v180 모든 검사 통과 ✅')
