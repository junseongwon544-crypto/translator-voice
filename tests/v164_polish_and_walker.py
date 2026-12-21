# -*- coding: utf-8 -*-
"""v164 검사 — 실기기 제보 4가지 + 추가 제보 3가지.

준 요청(2026-12-16)
  ① AI 설정에 남아 있던 한국어(사진 1·2)
     \"✨ Gemini 3.5 Flash-Lite (자동 연결 · 키 필요 없음)\"
     \"✅ 내 Gemini 키로 연결 중 · 바꾸려면 ⚙️ 설정 → 🔗 AI 연결\"
     \"✅ 내 Gemini 키로 직접 연결 중\"  → 7개 국어(V160_T)로
  ② \"카메라 앨범 라이브 마이크는 다 한글이야\"
     · 카메라·앨범·라이브·마이크 상태(\"🎤 듣는 중…\"·\"듣고 있어요 · 떼면 멈춰요\")·기다리는 안내·
       오류/권한 토스트까지 화면 언어로. AI 답변 언어 팩(paintAiPack)이 화면 글자를 덮어쓰지 않는다
  ③ 여행 비서가 열린 채로 지출·바가지·긴급·날씨·팁·공항을 누르면 뒤에 열리던 문제 → z-index
  ④ 여행 허브를 Bento 격자로 (왼쪽 큰 🛫 공항 혼잡도 · 오른쪽 위 🌤️ 날씨 · 오른쪽 아래 💵 팁 | 💬 수다방)
  ⑤ 🆘 와 격자 사이에 여행자 소녀 SVG 애니메이션 3장면
  ⑥ 격자 밑에 작은 버전 표기 \"June bee Version 1.8.4\"
  ⑦ 바가지 판독기 \"200~400밧\" 이 \"200400밧\" 으로 붙던 문제 (가격 범위의 ~ · - 보존)
  ⑧ 택시 예약 캡처 읽기에 초록 진행 링 + 인터넷이 끊겼을 때 안내(택시·공항·바가지)

  python3 tests/v164_polish_and_walker.py [index.html 경로]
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
gradle = open(os.path.join(ROOT, 'android', 'app', 'build.gradle.kts'), encoding='utf-8').read()
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets', 'index.html')

fails = []
checks = [0]
LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uac00-\ud7a3]')


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-32s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-32s %s' % (name, detail))


def block(a, b, start=0):
    i = html.find(a, start)
    if i < 0:
        return ''
    j = html.find(b, i)
    if j < 0:
        return ''
    return html[i:j + len(b)]


def func_src(src, name):
    i = src.find('function ' + name + '(')
    if i < 0:
        raise SystemExit('function 없음: ' + name)
    k = src.find('{', i)
    depth, j, in_str = 0, k, None
    while j < len(src):
        c = src[j]
        if in_str:
            if c == '\\':
                j += 2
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
                return src[i:j + 1]
        j += 1
    raise SystemExit('unbalanced: ' + name)


CSS = block('<style>', '</style>')
AI_MK = block('<div class="promodal" id="aiModal"', '<!-- ==== v136 📋 주문표')
TAXI_MK = block('<div id="taxiModal" hidden>', '<div id="taxiCard"')
V164D = block('/* ---- v164: AI 설정', '\n  };')
APPLY = block('  function v160ApplyExtraUi(){', "  try{ if(typeof window !== 'undefined'){ window.v160T")

print('v164 검사 —', path)

# ======================================================================
# ① 새 사전 키 — 7개 국어 · 한글 없음
# ======================================================================
print('\n[① 사전 — v164 새 문구]')
entries = re.findall(r'\n    ([A-Za-z0-9_]+):\{([^\n]*)\}', V164D)
check('dict_block', len(V164D) > 2000, 'v164 사전 블록 %d 바이트' % len(V164D))
check('dict_entries', len(entries) >= 55, '%d 개 문구' % len(entries))

missing, bad_ja = [], []
for key, body in entries:
    for L in LANGS:
        m = re.search(r'(?:^|, )%s:(.*?)(?=, (?:%s):|$)' % (L, '|'.join(LANGS)), body)
        if not m or not m.group(1).strip():
            missing.append('%s.%s' % (key, L))
    for L in ['en', 'ja', 'zh', 'th', 'vi', 'es']:
        m = re.search(r'(?:^|, )%s:(.*?)(?=, (?:%s):|$)' % (L, '|'.join(LANGS)), body)
        if m and HANGUL.search(m.group(1)):
            bad_ja.append('%s.%s' % (key, L))
check('dict_7langs', not missing, '모자란 칸: %s' % (missing[:4] if missing else '없음'))
check('dict_no_hangul', not bad_ja, '비한국어 칸에 한글: %s' % (bad_ja[:4] if bad_ja else '없음'))

need_keys = ['aiMineBusy', 'aiConnMineDirect', 'aiConnAutoOk', 'aiConnAutoOkCf', 'aiConnNeedCf',
             'aiConnNeedGem', 'aiCfHintHtml', 'aiKeyPhApp', 'aiKeyPhWeb',
             'micListening', 'micHoldLab', 'micListenHold', 'micAutoListen', 'micPermission',
             'micNoSupport', 'micStartFail', 'voiceAskNoSupport', 'voiceAskNoSupport2',
             'liveNoCamera', 'camPermission', 'liveOff', 'liveNeedExplain', 'liveFrameLoading',
             'speechMuted', 'descNotReady', 'askNoText', 'askNoPhoto', 'photoReadFail',
             'ansRetry', 'ansCheckKey', 'connFailed', 'aiThinking',
             'hubTipShort', 'hubChatShort', 'walkScene1', 'walkScene2', 'walkScene3',
             'appVersion', 'netOffline', 'taxiNoShot', 'apNoShot']
keys = set(k for k, _ in entries)
check('dict_keys', all(k in keys for k in need_keys),
      '없는 키: %s' % [k for k in need_keys if k not in keys][:5])

# ② 사전을 실제로 거치는가 (ja 로 돌려 한글 0)
print('\n[② 실행 — 일본어 화면에 한글 0]')
V160_DICT = block('var V160_T = {', '\n  };', html.find('var V160_T = {'))
JS = '\n'.join([
    'var uiLang = "ja";',
    V160_DICT,
    func_src(html, 'v160LangCode'),
    func_src(html, 'v160UiLang'),
    func_src(html, 'v160T'),
    func_src(html, 'v160F'),
    func_src(html, 'v164T'),
    func_src(html, 'v164F'),
    r'''
var r = {};
uiLang = 'ja';
r.mine = v164F('aiMineBusy', { n: 'Gemini' }, 'fallback');
r.direct = v164F('aiConnMineDirect', { n: 'Gemini' }, 'fallback');
r.auto = v164T('aiConnAutoOk', 'fallback');
r.needcf = v164T('aiConnNeedCf', 'fallback');
r.mic = v164T('micListening', 'fallback');
r.michold = v164T('micListenHold', 'fallback');
r.think = v164T('aiThinking', 'fallback');
r.ver = v164T('appVersion', 'fallback');
r.off = v164T('netOffline', 'fallback');
r.hubtip = v164T('hubTipShort', 'fallback');
r.walk1 = v164T('walkScene1', 'fallback');
r.errf = v164F('micErrorF', { c: 'network' }, 'fallback');
var all = [r.mine, r.direct, r.auto, r.needcf, r.mic, r.michold, r.think, r.ver, r.off,
           r.hubtip, r.walk1, r.errf];
r.hangul = all.filter(function(s){ return /[\uac00-\ud7a3]/.test(s); }).length;
r.ok = [r.mine.indexOf('Gemini') >= 0, r.direct.indexOf('Gemini') >= 0,
        r.ver === 'June bee Version 1.8.4', r.errf.indexOf('network') >= 0];
JSON.stringify(r);
'''])
res = json.loads(quickjs.Context().eval(JS))
check('run_no_hangul', res.get('hangul') == 0, '일본어에서 남은 한글 %s개' % res.get('hangul'))
check('run_keeps_name', res.get('ok', [False])[0] and res.get('ok', [False, False])[1],
      'Gemini 이름은 그대로: %s' % res.get('mine'))
check('run_version', res.get('ok', [0, 0, False])[2] is True, res.get('ver'))
check('run_fmt', res.get('ok', [0, 0, 0, False])[3] is True, res.get('errf'))

# ======================================================================
# ③ AI 설정 · 카메라/앨범/라이브/마이크 — 한국어 리터럴이 남지 않았는가 (정적)
# ======================================================================
print('\n[③ 한국어 리터럴 제거]')
FUNCS = ['aiKeyRowPaint', 'aiSyncAutoStatus', 'aiErrorText', 'aiCheckConnection', 'aiNoteProxyFallback',
         'askAi', 'liveFullThinking', 'liveFullSpeak', 'liveFullStopSpeech', 'liveFullExplain',
         'startAiLive', 'photoFullThinking', 'photoFullSpeak', 'photoFullAskText', 'photoFullVoiceAsk',
         'photoFullSend', 'liveFullVoiceAsk', 'liveFullSend', 'taxiAttach', 'taxiRun',
         'ripoffRun', 'v163ApRun', 'aiConnectRowPaint', 'paintAiCleanChip', 'aiGeminiKeyPh']
MARKERS = ('v164T(', 'v164F(', 'v160T(', 'v160F(', 'v163T(', 'v163F(', 'aiUiText(', 'uiT(',
           'taxiVt(', 'v164OfflineText(', 'v163ApSetHint(')
bad_lines = {}
for fn in FUNCS:
    src = func_src(html, fn)
    for tok in esprima.tokenize(src, {'range': True}):
        if tok.type != 'String':
            continue
        if not HANGUL.search(tok.value):
            continue
        pre = src[max(0, tok.range[0] - 300):tok.range[0]]
        if any(mk in pre for mk in MARKERS):
            continue
        ln_no = src[:tok.range[0]].count(chr(10)) + 1
        bad_lines.setdefault(fn, []).append('L%d %s' % (ln_no, tok.value[:40]))
check('lit_gone', not bad_lines, '사전을 거치지 않는 한국어: %s' % (bad_lines if bad_lines else '없음'))
check('lit_mic', "lab.textContent = v164T('micHoldLab'" in html
      and "lab.textContent = v164T('micListenHold'" in html, '마이크 상태 글씨도 사전으로')

AP = APPLY
check('apply_keyRow', "aiKeyRowPaint" in AP and "aiSyncAutoStatus" in AP, 'applier 가 키 상태 줄을 다시 칠한다')
check('apply_cf_hint', "html('aiCfHint', 'aiCfHintHtml')" in AP, 'Cloudflare 안내문도 사전으로')
# v210: 맨 아래 줄이 아이콘만 보이는 단추로 바뀌어 이름은 title·aria-label 로 간다
check('apply_hub_short', "tip('hubTipBtn', 'hubTipBtnTitle')" in AP and "tip('hubChatBtn', 'hubChatBtnTitle')" in AP,
      '아이콘 단추 이름(title·aria)도 7개 국어')
check('apply_version', "txt('aiTripVer', 'appVersion')" in AP, '격자 밑 버전 표기')
check('apply_walker', "'v164WalkPaint'" in AP, '화면 언어가 바뀌면 소녀 캡션도 다시')
check('settings_not_hidden', "aiConnectOpen(false); return true;" in func_src(html, 'aiShowSettings'),
      '전체화면 창 위에서는 키 연결 창으로 (설정 상자가 가려 보이지 않게)')
check('paint_pack_clean', 'v160ApplyExtraUi' in func_src(html, 'paintAiPack')
      and "pAirCamBtn" not in html and "aiCamBtn').textContent = p.camBtn" not in html,
      'AI 답변 언어 팩이 화면 글자를 덮지 않는다')

# ======================================================================
# ④ z-index — 6개 하위 창이 #aiModal 보다 위
# ======================================================================
print('\n[④ z-index 계층]')


def z_of(sel):
    i = CSS.find(sel + '{')
    if i < 0:
        return None
    j = CSS.find('}', i)
    m = re.search(r'z-index:\s*(\d+)', CSS[i:j])
    return int(m.group(1)) if m else None


base = z_of('.promodal')
ai_z = z_of('#aiModal') or base
subs = {
    '#ledgerModal': z_of('#ledgerModal'),
    '#ripoffModal': z_of('#ripoffModal'),
    '#taxiModal,#sosModal': z_of('#taxiModal,#sosModal'),
    '#weatherModal,#tipModal,#airportModal': z_of('#weatherModal,#tipModal,#airportModal'),
    '#photoFullModal': z_of('#photoFullModal'),
    '#liveFullModal': z_of('#liveFullModal'),
}
check('css_promodal', base == 90, '.promodal z %s' % base)
check('css_aimodal_base', (ai_z or 0) <= 90, '#aiModal z %s (사진 전체화면보다 아래)' % (ai_z or base))
low = [k for k, v in subs.items() if v is None or v <= (ai_z or base)]
check('css_subs_above', not low, '여행 비서보다 아래인 창: %s' % (low if low else '없음 (%s)' % subs))
check('css_no_raise_aimodal', 'body.taxiOpen #aiModal' not in CSS and 'body.ripoffOpen #aiModal' not in CSS
      and 'body.sosOpen #aiModal' not in CSS, 'v158 의 #aiModal 1600 규칙 제거')
check('css_connect_above', 'body.taxiOpen #aiConnectModal' in CSS and 'z-index:1600' in CSS,
      '키 연결 창만 전체화면 위로')

# ======================================================================
# ⑤ Bento 격자
# ======================================================================
print('\n[⑤ Bento 격자]')
ROW_CSS = block('#aiTripRow3{', '}')
check('css_row_grid', 'grid-template-columns:repeat(4,minmax(0,1fr))' in ROW_CSS and 'grid-auto-rows:1fr' in ROW_CSS,
      'v184: 네 칸 격자 · 줄 높이 균등')
check('css_airport_span', re.search(r'#hubAirportBtn\{[^}]*grid-row:\s*1\s*/\s*3', CSS) is not None,
      '🛫 공항 혼잡도가 세로 2줄')
# v184: #aiTripRow3b 묶음은 없애고 팁·수다방이 격자의 한 칸(25%)씩 들어간다
check('css_sub_half', '#aiTripRow3 > #hubTipBtn,#aiTripRow3 > #hubChatBtn{grid-column:span 1}' in CSS,
      'v184: 팁 · 수다방이 각각 1/4칸')
check('css_order', AI_MK.find('id="hubWeatherBtn"') < AI_MK.find('id="aiSosBtn"')
      < AI_MK.find('id="hubTipBtn"'), 'v184: 날씨·맛집 → 긴급·대사관 → 팁 · 수다방')
check('mk_sub2', 'id="aiTripRow3b"' not in AI_MK
      and AI_MK.find('id="hubChatBtn"') > AI_MK.find('id="hubTipBtn"'), 'v184: 💵 팁 | 💬 수다방 (한 줄)')
check('mk_ver', 'id="aiTripVer"' in AI_MK and 'June bee Version 1.8.4' in AI_MK
      and AI_MK.find('id="aiTripVer"') > AI_MK.find('id="aiTripRow3"'), '격자 밑 버전 표기')
V_CSS = block('.aitripver{', '}')
check('css_ver', 'font-size:11px' in V_CSS and 'text-align:center' in V_CSS, '11px · 가운데')

# ======================================================================
# ⑥ 여행자 소녀 애니메이션
# ======================================================================
print('\n[⑥ 여행자 소녀]')
W = block('<button type="button" id="aiTravelWalker"', '</button>')
check('mk_walker', len(W) > 2000, '소녀 박스 %d 바이트' % len(W))
check('mk_walker_pos', AI_MK.find('id="aiTripRow3"') < AI_MK.find('id="aiTravelWalker"')
      < AI_MK.find('id="aiTripVer"'),
      'v184: 격자(맨 아래 🆘 긴급·대사관) → 소녀 → June bee 버전 순서')
check('mk_scenes', W.count('<svg') == 3 and 'data-scene="1"' in W, '3장면 SVG')
check('mk_cap', 'id="aiTravelCap"' in W, '캡션 한 줄')
for cls in ['wleg', 'wshoe', 'warm', 'wwheel', 'wcloud', 'wplane', 'wbag', 'wcam', 'wmap']:
    check('mk_part_' + cls, cls in W or ('.' + cls) in CSS, cls)
check('css_keys', all(('@keyframes ' + k) in CSS for k in
                      ['wstep', 'wswing', 'wbob', 'wspinz', 'wpress', 'wwave', 'wdrift', 'wfly', 'wtwin']),
      '다리·팔·바퀴·구름·비행기 애니메이션')
check('css_scene_swap', '.wstage[data-scene="1"] .wsvg.w1,' in CSS and '.wstage[data-scene="3"] .wsvg.w3' in CSS,
      '장면 전환 CSS')
check('css_reduce', 'prefers-reduced-motion' in CSS, '움직임 줄이기 설정 존중')
WALK = block('/* ==== v164 여행자 소녀', '/* ==== /v164 여행자 소녀 ==== */')
check('js_next', 'function v164WalkNext(' in WALK and 'v164WalkScene % V164_WALK_SCENES' in WALK,
      '다음 장면으로 넘기기')
check('js_scene3', 'V164_WALK_SCENES = 3' in WALK and 'walkScene3' in WALK, '장면 3개')
check('js_open_cycle', 'v164WalkNext()' in block('  function openAiModal(){', '\n  }'),
      '여행 비서를 열 때 다음 장면')
check('js_tap', "$('aiTravelWalker').addEventListener('click'" in WALK, '박스를 탭해도 바뀐다')

# ======================================================================
# ⑦ 바가지 가격 범위 (~ · -) 보존
# ======================================================================
print('\n[⑦ 가격 범위 보존]')
PF = func_src(html, 'plainForDisplay')
esprima.parseScript(PF)
ctx = quickjs.Context()
ctx.eval(PF)
cases = [
    ('현지 가격: 200~400밧', '200~400'),
    ('200〜400 THB', '200~400'),
    ('200 - 400밧', '200 - 400'),
    ('**200~400밧**', '200~400'),
    ('- 현지 가격: 200~400밧', '200~400'),
    ('* 강조 200 ~ 400 밧', '200~400'),
]
bad = []
for src_text, want in cases:
    got = ctx.eval('plainForDisplay(%s)' % json.dumps(src_text))
    if want not in got:
        bad.append((src_text, got))
check('range_kept', not bad, '깨진 예: %s' % (bad[:2] if bad else '없음'))
check('range_code', 'u0001' in PF and "'~'" in PF, '물결표 보호 자리표시자')
check('bullet_still', ctx.eval("plainForDisplay('- 사과\\n- 배')") == '사과\n배', '목록 불릿은 그대로 지운다')

# ======================================================================
# ⑧ 택시 진행 링 + 인터넷 끊김 안내
# ======================================================================
print('\n[⑧ 택시 링 · 인터넷 안내]')
RING = block('<div class="aiRing" id="taxiRing"', '</div>')
check('mk_taxi_ring', 'id="taxiRing"' in RING and 'id="taxiRingFg"' in RING and 'id="taxiRingTx"' in RING,
      '#taxiRing (44×44 초록 링)')
check('mk_taxi_ring_pos', TAXI_MK.find('id="taxiShotRow"') < TAXI_MK.find('id="taxiRing"')
      < TAXI_MK.find('id="taxiPic"'), '사진 미리보기 바로 위')
TAXI_ATTACH = func_src(html, 'taxiAttach')
TAXI_RUN = func_src(html, 'taxiRun')
TAXI_CLOSE = func_src(html, 'taxiClose')
check('js_ring_show', "aiRingShow('taxiRing')" in TAXI_ATTACH, '사진을 고르면 링이 차오른다')
check('js_ring_done', "aiRingDone('taxiRing')" in TAXI_RUN, '답이 오면 100% 로 채운다')
check('js_ring_hide', "aiRingHide('taxiRing')" in TAXI_RUN and "aiRingHide('taxiRing')" in TAXI_CLOSE,
      '실패·닫기 때 멈춘다')
check('js_offline', 'v164Online()' in TAXI_RUN and 'v164Online()' in TAXI_ATTACH, '택시는 끊기면 바로 안내')
check('js_offline_ripoff', 'v164Online()' in func_src(html, 'ripoffRun'), '바가지 판독기도 같은 안내')
check('js_offline_airport', 'v164Online()' in func_src(html, 'v163ApRun'), '공항 티켓도 같은 안내')
check('js_online_fn', 'navigator.onLine === false' in func_src(html, 'v164Online'), 'navigator.onLine 검사')
off_body = re.search(r'netOffline:\{([^\n]*)\}', html)
check('js_offline_7', off_body is not None and all((L + ':') in off_body.group(1) for L in LANGS),
      'netOffline 7개 국어')

# ======================================================================
# ⑨ 버전 · 파일 · 문법
# ======================================================================
print('\n[⑨ 버전 · 파일 · 문법]')
check('ver_code', 'versionCode = 184' in gradle, 'versionCode 164')
check('ver_name', 'versionName = "1.8.4"' in gradle, 'versionName 1.6.6')
check('ver_footer', '<div class="footver">June bee Version 1.8.4</div>' in html, '푸터 1.6.6')
check('ver_old', 'June bee Version 1.6.3' not in html and 'versionCode = 163' not in gradle, '예전 163 없음')
same = False
try:
    same = open(ASSETS, 'rb').read() == open(path, 'rb').read()
except Exception:
    same = False
check('assets_same', same, 'assets/index.html 과 바이트 동일')
scripts = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_all = True
for s in scripts:
    try:
        esprima.parseScript(s)
    except Exception:                                       # noqa: BLE001
        ok_all = False
check('js_syntax', ok_all, '%d 블록 문법 통과' % len(scripts))

# ======================================================================
print('\n%d개 검사 · 실패 %d' % (checks[0], len(fails)))
if fails:
    print('실패:', ', '.join(fails))
    sys.exit(1)
print('전부 통과 ✅')
