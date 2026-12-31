#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
June bee v412 (1.0.214 / 412) QA — 131번 음성 인식 오류 안내 수정 · 132번 사장님 AI TTS + 무터치 음성 확인/취소
  ⓪ 정적 — 버전 1.0.214/412 · 미러 SHA-256 · esprima ES5 · v412 공지 7개 국어 · links/privacy diff 0 · 변경 모듈 범위 · v412 표식
  ① 131번 — srError 코드별 안내(권한 · 무음 · 네트워크 · 바쁨 · 미지원) · 빈 srFinal 은 무음 안내 · stopVoice() 후 '듣고 있어요' 힌트 잔존 없음 · 진짜 미지원에서만 aiNoVoice
  ② 132번 — 음성 요청 → 확인 카드 → TTS 낭독(요약 + "수락을 원하시면 확인이라고 말씀해 주세요. 거절을 원하시면 취소라고 말씀해 주세요.") → TTS 완료 후 마이크 자동 재오픈
     → 말로 확인/취소 → 자동 적용/취소 + 결과 TTS · 수동 버튼/닫기/새 요청 시 즉시 정리 · 무음 1회 재질문 후 수동 버튼 안내(무한 루프 없음)
  ③ 7개 국어 — 긍정/부정 판별(ko/en/ja/zh/th/vi/es) · T 문구 7개 국어 누락 0 · 비한국어 한글 0
  ④ TTS 실제 경로 — AndroidNative.speak(완료 콜백) / AndroidBridge.speak(안전 타이머) / speechSynthesis 폴백 · EN 화면 · 390px 스크린샷 3장
Run:  python3 tests/v412_qa_bundle.py
"""
import ast, base64, hashlib, io, json, os, re, subprocess, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
SHOTS = '/workspace/work/v412-shots'
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
BASE_SHA = 'ab6badee95e334856786c3c57f44bd8401f473e4'   # v411 최종(= v412 출발점)
os.makedirs(SHOTS, exist_ok=True)

PASS = 0; FAIL = 0; FAILS = []
def check(name, cond, detail=''):
    global PASS, FAIL
    if cond:
        PASS += 1; print('  OK   ' + name)
    else:
        FAIL += 1; FAILS.append(name + (' | ' + str(detail)[:1100] if detail != '' else '')); print('  FAIL ' + name + ('  >> ' + str(detail)[:1100] if detail != '' else ''))
def rd(p): return open(p, encoding='utf-8').read()
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()

# ---------------------------------------------------------------------------
#  v400/v410/v411 QA 하네스 재사용 (MOCK_JS · SEED_FN · BRIDGE · INIT_JS · MOCK2_JS · SEED2_JS)
# ---------------------------------------------------------------------------
PH = []
for col in [(230, 60, 60), (60, 200, 90), (60, 120, 230), (240, 190, 50), (150, 80, 220)]:
    b = io.BytesIO(); __import__('PIL.Image', fromlist=['Image']).new('RGB', (8, 6), col).save(b, 'PNG')
    PH.append('data:image/png;base64,' + base64.b64encode(b.getvalue()).decode())
_NS = {'json': json, 'PH': PH, 'PH_JSON': json.dumps(PH)}
_tree = ast.parse(rd(os.path.join(HERE, 'v400_qa_bundle.py')))
for _n in _tree.body:
    if isinstance(_n, ast.Assign) and isinstance(_n.targets[0], ast.Name) and _n.targets[0].id in ('MOCK_JS', 'SEED_FN', 'BRIDGE', 'INIT_JS'):
        try: _NS[_n.targets[0].id] = ast.literal_eval(_n.value)
        except Exception: _NS[_n.targets[0].id] = eval(compile(ast.Expression(_n.value), '<x>', 'eval'), _NS)
MOCK_JS = _NS['MOCK_JS']; SEED_FN = _NS['SEED_FN']; BRIDGE = _NS['BRIDGE']; INIT_JS = _NS['INIT_JS']
MOCK_JS = MOCK_JS.replace("out7.push(JSON.parse(JSON.stringify(d7)))",
    "out7.push({shopId:d7.shopId,sectionId:d7.sectionId,date:d7.date,slots:(d7.slots||[]).map(function(x){return {time:x.time,capacity:x.capacity,reserved:x.reserved||0,remaining:(x.open===false||x.full)?0:Math.max(0,(Number(x.capacity)||0)-(Number(x.reserved)||0)),open:x.open!==false,full:!!x.full};})})")
MOCK_JS = MOCK_JS.replace("['status','bizStatus','closedDates'].forEach(function(k){ if (k in body) sp2[k] = body[k]; });",
    "['status','bizStatus','closedDates','autoConfirm','heroEffectV2','heroMood'].forEach(function(k){ if (k in body) sp2[k] = body[k]; });")
_t410 = ast.parse(rd(os.path.join(HERE, 'v410_qa_bundle.py')))
_lit = {}
for _n in _t410.body:
    if isinstance(_n, ast.Assign) and isinstance(_n.targets[0], ast.Name) and _n.targets[0].id in ('MOCK2_JS', 'SEED2_JS'):
        _lit[_n.targets[0].id] = ast.literal_eval(_n.value)
MOCK2_JS = _lit['MOCK2_JS']; SEED2_JS = _lit['SEED2_JS']
INIT_OWNER = INIT_JS + "try{localStorage.setItem('jb410_owner_mode_on','1');}catch(e){}"

L7 = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
EMOJI = re.compile('[\\U0001F000-\\U0001FAFF\\u2600-\\u26FF\\u2700-\\u27BF\\uFE0F\\u200D]')
HANGUL = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]')

KO_ASK = '수락을 원하시면 확인이라고 말씀해 주세요. 거절을 원하시면 취소라고 말씀해 주세요.'
EN_ASK = 'Say confirm to accept, or cancel to decline.'
KO_WAIT = "말로 '확인' 또는 '취소'라고 말해 주세요"
EN_WAIT = "Say 'confirm' or 'cancel' out loud"
KO_NOSP = '아무 말도 들리지 않았어요 · 다시 말해 주세요'
KO_NET = '음성 인식 연결이 불안정해요 · 다시 말해 주세요'
KO_BUSY = '음성 인식이 잠시 바빠요 · 잠시 후 다시 말해 주세요'
KO_DENIED = '마이크 권한이 필요해요'
KO_NOVOICE = '이 기기에서는 음성 입력을 쓸 수 없어요 · 아래에 입력해 주세요'
KO_CANCEL = '취소했어요'
KO_APPLIED = '적용했어요'
KO_TAP = '버튼으로 [적용] 또는 [취소]를 눌러 주세요'

# ============================================================================
#  ⓪ 정적
# ============================================================================
print('\n[⓪ 정적 — 버전 1.0.214/412 · 미러 SHA-256 · esprima ES5 · v412 공지 7개 국어 · links/privacy diff 0 · 변경 모듈 범위]')
html = rd(INDEX); idx_bytes = os.path.getsize(INDEX)
gradle = rd(os.path.join(ROOT, 'android/app/build.gradle.kts'))
v160 = rd(os.path.join(ROOT, 'modules/v160-i18n.js'))
v349 = rd(os.path.join(ROOT, 'modules/v349-fixes.js'))
v342 = rd(os.path.join(ROOT, 'modules/v342-beechat-error-report.js'))
v397 = rd(os.path.join(ROOT, 'modules/v397-ux.js'))
v347 = rd(os.path.join(ROOT, 'modules/v347-gems.js'))
v410 = rd(os.path.join(ROOT, 'modules/v410-ai.js'))
notices = rd(os.path.join(ROOT, 'modules/notices.js'))

mod_files = sorted([f for f in os.listdir(os.path.join(ROOT, 'modules')) if f.endswith('.js')])
mism = []
if sha(INDEX) != sha(os.path.join(ASSETS, 'index.html')): mism.append('index.html')
if sha(os.path.join(ROOT, 'privacy.html')) != sha(os.path.join(ASSETS, 'privacy.html')): mism.append('privacy.html')
for f in mod_files:
    if not os.path.exists(os.path.join(ASSETS, 'modules', f)) or sha(os.path.join(ROOT, 'modules', f)) != sha(os.path.join(ASSETS, 'modules', f)): mism.append(f)
for f in ('manifest.json', 'icon-192.png', 'icon-512.png'):
    if not os.path.exists(os.path.join(ROOT, f)) or not os.path.exists(os.path.join(ASSETS, f)) or sha(os.path.join(ROOT, f)) != sha(os.path.join(ASSETS, f)): mism.append(f)
check('⓪-1 루트↔assets 미러 SHA-256 100%% 일치 — index.html + privacy.html + modules/*.js %d개 + manifest.json + icon-192/512 · 불일치 %s' % (len(mod_files), mism[:4]),
      not mism and 'v410-ai.js' in mod_files, mism[:6])

import esprima
bad_es = []
for f in mod_files:
    try: esprima.parseScript(rd(os.path.join(ROOT, 'modules', f)))
    except Exception as e: bad_es.append('%s:%s' % (f, str(e)[:80]))
check('⓪-2 modules/*.js 전수 esprima ES5 문법 OK (%d개 · v410-ai.js 포함)' % len(mod_files), not bad_es, bad_es[:3])

check('⓪-3 build.gradle.kts versionCode 414 · versionName "1.0.214"',
      re.search(r'versionCode\s*=\s*414\b', gradle) is not None and 'versionName = "1.0.214"' in gradle)
try:
    prev_idx_bytes = int(subprocess.run(['git', '-C', ROOT, 'cat-file', '-s', BASE_SHA + ':index.html'], capture_output=True, text=True, timeout=20).stdout.strip())
except Exception:
    prev_idx_bytes = -1
check('⓪-4 index.html 1.0.214 — 푸터 2곳 · V265_VERSION 214/414 · ver 폴백 214 · 1.0.211 0회 · v413 다이어트 반영 %d B · 이전 %d B · ≤ 4,300,000 B' % (idx_bytes, prev_idx_bytes),
      html.count('June bee Version 1.0.214') == 2 and "var V265_VERSION = '1.0.' + '214', V265_VERSION_CODE = 414;" in html
      and "if(!ver) ver = '1.0.' + '214';" in html and '1.0.211' not in html
      and idx_bytes < prev_idx_bytes and idx_bytes <= 4300000)
check('⓪-5 v160 1.0.214 (7) · v349 1.0.214 (7) · v342 1.0.214/414 · v397 fallback 1.0.214',
      v160.count('June bee Version 1.0.214') == 7 and v349.count('June bee Version 1.0.214') == 7
      and "var VERSION = '1.0.214', VERSION_CODE = 414;" in v342 and "return '1.0.214'; }" in v397)

mb = re.search(r"noticeBody:\s*\{(.*)\}\s*;\s*\n", notices, re.S)
ttls = [('ko', 'June bee v414 업데이트'), ('en', 'June bee v414 Update'), ('ja', 'June bee v414 アップデート'),
        ('zh', 'June bee v414 更新'), ('th', 'June bee v414 อัปเดต'), ('vi', 'June bee v414 cập nhật'), ('es', 'June bee v414 actualización')]
ok_n = True; det_n = []; nb_ko = ''
for lg, ttl in ttls:
    mm = re.search(r"(?<![\w])" + lg + r":'((?:[^'\\]|\\.)*)'", mb.group(1), re.S)
    if not mm: ok_n = False; det_n.append(lg + ':missing'); continue
    v = mm.group(1); head = v.split('</div>', 1)[0]
    if not v.startswith('<div class="ncard"><b class="nttl">' + ttl + '</b>'): ok_n = False; det_n.append(lg + ':title')
    if EMOJI.search(head): ok_n = False; det_n.append(lg + ':emoji')
    if lg != 'ko' and HANGUL.search(head): ok_n = False; det_n.append(lg + ':hangul')
    if not v.split('</div>', 1)[1].startswith('<div class="ncard"><b class="nttl">June bee v413'): ok_n = False; det_n.append(lg + ':2nd')
    if lg == 'ko': nb_ko = head
check('⓪-6 notices.js 최상단 v414 공지 7개 국어 · 이모지 0 · 비한국어 한글 0 · 바로 아래 v413 카드 (v413 구조 유지)', ok_n, det_n[:6])
check('⓪-7 v414 공지 핵심 항목 (한국어) — 다시 말해 · 마이크 권한 · "수락을 원하시면 확인이라고 말씀해 주세요" · "거절을 원하시면 취소라고 말씀해 주세요" · 음성 · 7개 국어',
      all(x in nb_ko for x in ['다시 말해', '마이크 권한', KO_ASK, '음성', '7개 국어']))

def _git(*args):
    return subprocess.run(['git', '-C', ROOT] + list(args), capture_output=True, text=True, timeout=30).stdout.strip()
d_lp = _git('diff', '--numstat', BASE_SHA, '--', 'links.html', 'privacy.html')
check('⓪-8 links.html · privacy.html 무변경 (기준 %s)' % BASE_SHA[:8], d_lp == '', d_lp[:200])
d_idx = _git('diff', '--numstat', BASE_SHA, '--', 'index.html')
check('⓪-9 index.html 변경 — v413 다이어트 + 버전 4줄분만 · links/privacy 0줄', d_idx.split('\n')[0].endswith('\tindex.html') and int(d_idx.split('\t')[0]) <= 120, d_idx)

chg = _git('diff', '--name-only', BASE_SHA, '--', 'modules/')
chg_set = set([x for x in chg.splitlines() if x.strip()])
expect_chg = {'modules/notices.js', 'modules/notices-archive.js', 'modules/v160-i18n.js', 'modules/v310-polish.js', 'modules/v318-stereo-tier.js',
              'modules/v337-mode-and-keepalive.js', 'modules/v341-qr-share.js', 'modules/v342-beechat-error-report.js', 'modules/v346-polish.js',
              'modules/v347-quick-sheet.js', 'modules/v349-fixes.js', 'modules/v366-beechat-clean.js', 'modules/v371-screen-modes.js',
              'modules/v372-icons.js', 'modules/v386-booking-ui.js', 'modules/v397-ux.js', 'modules/v410-ai.js'}
check('⓪-10 변경 모듈 범위 — v413 다이어트 16개 + v412-ai(v410-ai.js)만 변경 (그 외 무수정)',
      chg_set == expect_chg, sorted(chg_set ^ expect_chg))

check('⓪-11 v410-ai.js v412 정적 표식 — TTS·무터치 확인/취소·오류 코드 분리·7개 국어 판별',
      all(x in v410 for x in ['srErrKey', 'clearListeningHint', 'aiNoSpeech', 'aiNetErr', 'aiMicBusy', 'aiTtsAsk', 'aiVoiceWait', 'aiCancelled', 'aiTapButtons',
                              'speakTts', 'stopTtsAll', 'voiceCleanup', 'planSpeechText', 'startPlanVoice', 'reopenMicAfterTts', 'confirmVerdict', 'handleConfirmReply',
                              'confirmRetryOrGiveUp', 'CONF_POS', 'CONF_NEG', 'awaitConfirm', 'voiceFlow', 'confirmTried', 'AndroidNative', 'AndroidBridge',
                              'speechSynthesis', 'stopSpeaking', 'stopSpeech', 'v410AiHint', 'v410VoiceHint', 'LANG7', KO_ASK]))
check('⓪-12 v410 T 키 수 (기존 60+ · v412 신규 7키) — T 객체 런타임 7개 국어 검사는 ③-1',
      v410.count(': { ko:') >= 66)

# ============================================================================
#  공통 헬퍼
# ============================================================================
def J(pg, js, arg=None):
    return json.loads(pg.evaluate(js, arg) if arg is not None else pg.evaluate(js))
def new_ctx(br, vw, vh, init_extra=None):
    ctx = br.new_context(viewport={'width': vw, 'height': vh}, timezone_id='Asia/Seoul', color_scheme='light')
    ctx.add_init_script(BRIDGE); ctx.add_init_script(INIT_OWNER)
    if init_extra: ctx.add_init_script(init_extra)
    def handler(route):
        if route.request.url.startswith('file://'): route.continue_(); return
        route.fulfill(status=200, content_type='application/json', body='{}')
    ctx.route('**/*', handler)
    return ctx
def boot(ctx, owner=True, wait=1600):
    pg = ctx.new_page(); errs = []; cerrs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:400]))
    pg.on('console', lambda m: cerrs.append(m.text[:300]) if (m.type == 'error' and 'Failed to load resource' not in m.text) else None)
    pg.goto('file://' + INDEX); pg.wait_for_timeout(4400)
    pg.evaluate(MOCK_JS); pg.evaluate(MOCK2_JS)
    pg.evaluate("() => { window.__jb381Loc = { lat: 13.75, lng: 100.56 }; }")
    pg.evaluate(SEED_FN, {'owner': bool(owner)})
    pg.evaluate(SEED2_JS, {'owner': bool(owner)})
    if owner:
        pg.evaluate("() => { try { window.jb389OwnerWin.checkAuth(true); } catch(e) {} }")
        pg.wait_for_timeout(wait)
    pg.wait_for_timeout(500)
    return pg, errs, cerrs
def shot(pg, name):
    try:
        pg.evaluate("() => { var m=document.getElementById('v382NudgeModal'); if (m && !m.hidden) { var bs=Array.from(m.querySelectorAll('button')); var b=bs.find(x=>/나중에|Later/.test(x.textContent)); if (b) b.click(); else m.hidden=true; } }")
    except Exception: pass
    pg.screenshot(path=os.path.join(SHOTS, name))

STUB_JS = r"""() => {
  window.__tts = { calls: [], stops: 0, dones: [] };
  window.__toasts = [];
  ['jb397Toast', 'v215Toast'].forEach(function(k){
    if (typeof window[k] === 'function') { window[k] = function(m){ window.__toasts.push(String(m)); }; }
  });
  var N = window.AndroidNative;
  if (N) {
    N.speak = function(text, lang, onDone, duck){
      window.__tts.calls.push({ text: String(text), lang: String(lang || ''), duck: !!duck });
      window.__tts.dones.push(onDone);
      return 'tts_v412_' + window.__tts.calls.length;
    };
    N.stopSpeech = function(){ window.__tts.stops++; window.__tts.dones.length = 0; };
  }
  window.__ttsDone = function(ok){ var fn = window.__tts.dones.shift(); if (fn) { try { fn(ok !== false); } catch(e) {} return true; } return false; };
  window.__sttCalls.length = 0;
  return 'stubbed';
}"""

STATE_JS = r"""() => {
  var st = jb410._voice.state();
  var h = document.getElementById('v410AiHint');
  var c = document.getElementById('v410AiPlan');
  var r = document.getElementById('v410AiResult');
  return JSON.stringify({
    awaitConfirm: st.awaitConfirm, voiceFlow: st.voiceFlow, confirmTried: st.confirmTried, speaking: st.speaking,
    listening: st.listening, listenMode: st.listenMode, lastTts: st.lastTts,
    planHidden: c ? c.hidden : null, sheetHidden: document.getElementById('v410AiSheet').hidden,
    planTitle: (document.getElementById('v410AiPlanTitle')||{}).textContent || '',
    planRows: Array.prototype.slice.call(document.querySelectorAll('#v410AiPlanRows .v410PlanRow')).map(function(x){ return x.textContent; }),
    planApi: (document.getElementById('v410AiPlanApi')||{}).textContent || '',
    hint: h ? String(h.textContent || '') : '', hintHidden: h ? !!h.hidden : null, hintErr: h ? !!(h.classList && h.classList.contains('err')) : null,
    mic: (document.getElementById('v410AiMic')||{}).textContent || '',
    result: r ? String(r.textContent || '') : '', resultHidden: r ? !!r.hidden : null,
    input: (document.getElementById('v410AiIn')||{}).value || '',
    toasts: (window.__toasts || []).slice(),
    ttsCalls: (window.__tts.calls || []).length,
    ttsLast: (window.__tts.calls || []).length ? window.__tts.calls[window.__tts.calls.length - 1].text : '',
    ttsLastLang: (window.__tts.calls || []).length ? window.__tts.calls[window.__tts.calls.length - 1].lang : '',
    ttsStops: window.__tts.stops,
    sttCalls: (window.__sttCalls || []).length,
    docW: document.documentElement.scrollWidth
  });
}"""

def st_of(pg): return J(pg, STATE_JS)
def emit(pg, ev, **kw):
    d = dict(kw); d['event'] = ev
    pg.evaluate("(d) => { window.__android._emit(JSON.stringify(d)); }", d)
def open_ai(pg):
    if J(pg, "() => JSON.stringify({ open: !document.getElementById('v410AiSheet').hidden })")['open'] is False:
        pg.evaluate("() => { document.getElementById('v410DockAI').click(); }"); pg.wait_for_timeout(400)
def start_mic(pg):
    pg.evaluate("() => { document.getElementById('v410AiMic').click(); }"); pg.wait_for_timeout(180)

with sync_playwright() as p:
    env = dict(os.environ); env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    br = p.chromium.launch(headless=True, env=env, executable_path=EXE, args=['--allow-file-access-from-files'])

    # ========================================================================
    #  390×844 사장님(오너 모드 ON) — ① 131번 오류 안내 · ② 132번 TTS 무터치 확인
    # ========================================================================
    print('\n[① 131번 — srError 코드별 안내 · 빈 srFinal 무음 안내 · stopVoice 힌트 초기화 · 진짜 미지원에서만 aiNoVoice]')
    c1 = new_ctx(br, 390, 844)
    pg, errs1, cerrs1 = boot(c1)
    pg.evaluate(STUB_JS); pg.wait_for_timeout(100)
    open_ai(pg)
    ai0 = st_of(pg)
    check('①-0 390px 사장님 — 오너 모드 [AI] 시트 열림 · 힌트 숨김 · 말하기 버튼', ai0['sheetHidden'] is False and ai0['hintHidden'] is True and ai0['mic'] == '말하기', ai0)

    # ①-1 무음(no-speech)
    start_mic(pg)
    s = st_of(pg)
    check('①-1 [말하기] 탭 → 네이티브 STT 시작 · 힌트/버튼 "듣고 있어요 · 말씀해 주세요" · state.listening true',
          s['listening'] is True and s['hint'] == '듣고 있어요 · 말씀해 주세요' and s['hintHidden'] is False and s['mic'] == '듣고 있어요 · 말씀해 주세요' and s['sttCalls'] >= 1, s)
    emit(pg, 'srError', code='no-speech'); pg.wait_for_timeout(220)
    s = st_of(pg)
    check('①-2 srError no-speech → "아무 말도 들리지 않았어요 · 다시 말해 주세요"(빨간 힌트) · 버튼/버튼문구 말하기로 복귀 · listening false · "듣고 있어요" 힌트 잔존 0 · aiNoVoice 토스트 없음',
          s['hint'] == KO_NOSP and s['hintHidden'] is False and s['hintErr'] is True and s['mic'] == '말하기' and s['listening'] is False
          and '듣고 있어요' not in s['hint'] and not any('음성 입력을 쓸 수 없어요' in t for t in s['toasts']), s)

    # ①-3 network
    start_mic(pg); emit(pg, 'srError', code='network'); pg.wait_for_timeout(200)
    s = st_of(pg)
    check('①-3 srError network → "음성 인식 연결이 불안정해요 · 다시 말해 주세요"(빨간 힌트 + 토스트) · 듣고 있어요 잔존 0',
          s['hint'] == KO_NET and s['hintErr'] is True and s['mic'] == '말하기' and s['listening'] is False and any(KO_NET in t for t in s['toasts']), s)

    # ①-4 busy / 8
    start_mic(pg); emit(pg, 'srError', code='busy'); pg.wait_for_timeout(200)
    s = st_of(pg)
    ok_busy = s['hint'] == KO_BUSY and s['hintErr'] is True and s['listening'] is False
    start_mic(pg); emit(pg, 'srError', code='8'); pg.wait_for_timeout(200)
    s8 = st_of(pg)
    check('①-4 srError busy / 코드 8 → "음성 인식이 잠시 바빠요 · 잠시 후 다시 말해 주세요" · listening false',
          ok_busy and s8['hint'] == KO_BUSY and s8['listening'] is False, [s['hint'], s8['hint']])

    # ①-5 permission (not-allowed)
    start_mic(pg); emit(pg, 'srError', code='not-allowed'); pg.wait_for_timeout(200)
    s = st_of(pg)
    check('①-5 srError not-allowed → "마이크 권한이 필요해요" · 빨간 힌트 · 토스트 · 듣고 있어요 잔존 0',
          s['hint'] == KO_DENIED and s['hintErr'] is True and s['listening'] is False and any(KO_DENIED in t for t in s['toasts']), s)

    # ①-6 service-not-allowed (진짜 인식기 없음) → aiNoVoice
    start_mic(pg); emit(pg, 'srError', code='service-not-allowed'); pg.wait_for_timeout(200)
    s = st_of(pg)
    check('①-6 srError service-not-allowed → 진짜 미지원 안내 aiNoVoice · 토스트', s['hint'] == KO_NOVOICE and s['hintErr'] is True and any(KO_NOVOICE in t for t in s['toasts']), s)

    # ①-7 빈 srFinal (+ S.partial 비어 있음)
    pg.evaluate("() => { window.__toasts.length = 0; }")
    start_mic(pg); emit(pg, 'srFinal', text=''); pg.wait_for_timeout(220)
    s = st_of(pg)
    check('①-7 빈 srFinal → aiNoVoice 대신 무음 안내 "아무 말도 들리지 않았어요 · 다시 말해 주세요" · 버튼/힌트 복귀 · aiNoVoice 토스트 없음',
          s['hint'] == KO_NOSP and s['hintErr'] is True and s['mic'] == '말하기' and s['listening'] is False
          and not any('음성 입력을 쓸 수 없어요' in t for t in s['toasts']), s)

    # ①-8 stopVoice() 힌트 초기화 — 듣는 중 다시 탭해서 멈춤
    start_mic(pg); pg.wait_for_timeout(120)
    mid = st_of(pg)
    pg.evaluate("() => { document.getElementById('v410AiMic').click(); }"); pg.wait_for_timeout(180)
    s = st_of(pg)
    check('①-8 듣는 중 [말하기] 다시 탭 → stopVoice() → 힌트 숨김("듣고 있어요" 잔존 0) · 버튼 "말하기" · listening false',
          mid['hint'] == '듣고 있어요 · 말씀해 주세요' and s['hintHidden'] is True and s['hint'] == '' and s['mic'] == '말하기' and s['listening'] is False, [mid, s])

    # ①-9 진짜 미지원 — 브리지도 Web Speech API 도 없을 때만 aiNoVoice
    uns = json.loads(pg.evaluate("""() => {
      window.__savedB = window.AndroidBridge; window.__savedN = window.AndroidNative;
      window.__savedSR = window.SpeechRecognition; window.__savedWSR = window.webkitSpeechRecognition;
      window.AndroidBridge = null; window.AndroidNative = {};
      window.SpeechRecognition = undefined; window.webkitSpeechRecognition = undefined;
      window.__toasts.length = 0;
      document.getElementById('v410AiMic').click();
      var h = document.getElementById('v410AiHint');
      var out = { mic: (document.getElementById('v410AiMic')||{}).textContent || '', hint: h ? h.textContent : '', hidden: h ? h.hidden : null, err: h ? h.classList.contains('err') : null, toasts: window.__toasts.slice(), listening: jb410.state().listening };
      window.AndroidBridge = window.__savedB; window.AndroidNative = window.__savedN;
      window.SpeechRecognition = window.__savedSR; window.webkitSpeechRecognition = window.__savedWSR;
      return JSON.stringify(out);
    }"""))
    check('①-9 브리지·Web Speech API 모두 없을 때만 aiNoVoice 표시 + 토스트 · 버튼 "말하기" 유지',
          uns['hint'] == KO_NOVOICE and uns['err'] is True and uns['mic'] == '말하기' and uns['listening'] is False and any(KO_NOVOICE in t for t in uns['toasts']), uns)
    check('①-10 131번 흐름 pageerror 0', len(errs1) == 0, errs1[:3])

    # ------------------------------------------------------------------------
    print('\n[② 132번 — 음성 요청 → 확인 카드 + TTS 낭독 → 마이크 자동 재오픈 → 말로 확인/취소 → 결과 TTS · 버튼/닫기/새 요청 정리]')
    pg.evaluate("() => { window.__MOCK.reqs = []; window.__toasts.length = 0; window.__tts.calls.length = 0; window.__tts.dones.length = 0; window.__tts.stops = 0; window.__sttCalls.length = 0; }")
    pg.evaluate("() => { var i=document.getElementById('v410AiIn'); i.value=''; }")
    # ②-1 음성 요청
    start_mic(pg); pg.wait_for_timeout(100)
    emit(pg, 'srPartial', text='오늘 오후 3시 예약 4시로'); pg.wait_for_timeout(120)
    emit(pg, 'srFinal', text='오늘 오후 3시 예약 4시로 바꿔 줘'); pg.wait_for_timeout(320)
    s = st_of(pg)
    check('②-1 음성 요청 "오늘 오후 3시 예약 4시로 바꿔 줘" → 확인 카드 [변경 내용 · 예약 변경] (15:00 → 16:00 · POST /owner/bookings/bk_t3/modify) · 입력창 반영 · 아직 요청 0건',
          s['planHidden'] is False and s['planTitle'] == '변경 내용 · 예약 변경' and any('15:00 → 16:00' in r for r in s['planRows'])
          and '/owner/bookings/bk_t3/modify' in s['planApi'] and s['input'] == '오늘 오후 3시 예약 4시로 바꿔 줘'
          and J(pg, "() => JSON.stringify((window.__MOCK.reqs||[]).length)") == 0, s)
    check('②-2 확인 카드와 동시에 TTS 1회 낭독 — 요약(예약 변경 · 15:00, 16:00) + 변경 확정 질문 "' + KO_ASK + '" · lang ko-KR · duck true · speaking true · listening false',
          s['ttsCalls'] == 1 and all(x in s['ttsLast'] for x in ['예약 변경', '15:00, 16:00', KO_ASK])
          and s['ttsLastLang'] == 'ko-KR' and s['speaking'] is True and s['listening'] is False and s['awaitConfirm'] is True and s['voiceFlow'] is True, s)
    check('②-3 음성 확인 대기 안내 힌트 "' + KO_WAIT + '" (빨간 오류 아님) · mic 는 TTS 중 "말하기"',
          s['hint'] == KO_WAIT and s['hintHidden'] is False and s['hintErr'] is False and s['mic'] == '말하기', s)

    # ②-4 TTS 완료 → 마이크 자동 재오픈
    stt0 = s['sttCalls']
    pg.evaluate("() => { window.__ttsDone(true); }"); pg.wait_for_timeout(280)
    s = st_of(pg)
    check('②-4 TTS 낭독 완료 → 마이크 자동 재오픈(startListening) · listening true · 힌트는 "' + KO_WAIT + '" 유지 · 버튼 "듣고 있어요 · 말씀해 주세요" · awaitConfirm true · speaking false',
          s['listening'] is True and s['sttCalls'] == stt0 + 1 and s['hint'] == KO_WAIT and s['hintErr'] is False
          and s['mic'] == '듣고 있어요 · 말씀해 주세요' and s['awaitConfirm'] is True and s['speaking'] is False, s)
    shot(pg, 'v412_confirm_voice_wait_390.png')
    b_shot2 = os.path.getsize(os.path.join(SHOTS, 'v412_confirm_voice_wait_390.png'))
    check('②-5 390px 캡처 저장 — 확인 카드 + 음성 확인 대기 힌트 (v412_confirm_voice_wait_390.png · %d B)' % b_shot2, b_shot2 > 8000 and s['docW'] <= 390, [b_shot2, s['docW']])

    # ②-6 말로 "확인" → 자동 적용
    emit(pg, 'srPartial', text='확인'); pg.wait_for_timeout(100)
    emit(pg, 'srFinal', text='확인'); pg.wait_for_timeout(600)
    s = st_of(pg)
    ap = J(pg, "() => JSON.stringify({ reqs: (window.__MOCK.reqs||[]).filter(function(x){return x.m==='POST' && /\\/owner\\/bookings\\/bk_t3\\/modify$/.test(x.p);}), time: window.__MOCK.bookings['bk_t3'].time, mod: window.__MOCK.bookings['bk_t3'].modifiedCount||0 })")
    check('②-6 말로 "확인" → 자동으로 [적용] 실행 — POST /owner/bookings/bk_t3/modify {time:"16:00"} 1건 · 서버 예약 16:00 · awaitConfirm/voiceFlow 해제 · listening false',
          len(ap['reqs']) == 1 and ap['reqs'][0]['body'].get('time') == '16:00' and ap['time'] == '16:00' and ap['mod'] >= 1
          and s['awaitConfirm'] is False and s['voiceFlow'] is False and s['listening'] is False, [ap, s])
    check('②-7 적용 결과를 짧게 TTS 안내 — "' + KO_APPLIED + '" (TTS 2회째) · 결과 문구 "적용했어요 · …" 표시',
          s['ttsCalls'] == 2 and s['ttsLast'] == KO_APPLIED and s['resultHidden'] is False and KO_APPLIED in s['result'], s)
    pg.evaluate("() => { window.__ttsDone(true); }"); pg.wait_for_timeout(200)
    s = st_of(pg)
    check('②-8 결과 TTS 후에는 마이크를 다시 열지 않음 (awaitConfirm false) · listening false',
          s['listening'] is False and s['awaitConfirm'] is False, s)

    # ②-9 말로 "취소" → 자동 취소 + 결과 TTS
    pg.evaluate("() => { window.__MOCK.reqs = []; }")
    start_mic(pg); emit(pg, 'srFinal', text='박손님 예약 수락해 줘'); pg.wait_for_timeout(300)
    s = st_of(pg)
    check('②-9 두 번째 음성 요청 "박손님 예약 수락해 줘" → 확인 카드 [예약 수락] + TTS 낭독(예약 수락 + 변경 확정 질문) · awaitConfirm true',
          s['planHidden'] is False and s['planTitle'] == '변경 내용 · 예약 수락' and KO_ASK in s['ttsLast'] and s['awaitConfirm'] is True, s)
    pg.evaluate("() => { window.__ttsDone(true); }"); pg.wait_for_timeout(280)
    s = st_of(pg)
    check('②-10 TTS 완료 → 마이크 재오픈 · listening true · 힌트 "' + KO_WAIT + '"', s['listening'] is True and s['hint'] == KO_WAIT, s)
    emit(pg, 'srFinal', text='취소'); pg.wait_for_timeout(350)
    s = st_of(pg)
    act = J(pg, "() => JSON.stringify((window.__MOCK.reqs||[]).filter(function(x){return /\\/action$/.test(x.p);}).length)")
    check('②-11 말로 "취소" → 자동 취소 — 요청 0건 · 확인 카드 숨김 · awaitConfirm/voiceFlow 해제 · listening false · 결과 TTS "' + KO_CANCEL + '"',
          act == 0 and s['planHidden'] is True and s['awaitConfirm'] is False and s['voiceFlow'] is False and s['listening'] is False
          and s['ttsLast'] == KO_CANCEL and s['ttsCalls'] == 4, [act, s])
    pg.evaluate("() => { window.__ttsDone(true); }"); pg.wait_for_timeout(150)

    # ②-12 [취소] 버튼 — 진행 중 TTS 와 대기 마이크 즉시 정리
    start_mic(pg); emit(pg, 'srFinal', text='김손님 예약 거절해 줘'); pg.wait_for_timeout(300)
    s = st_of(pg)
    stops0 = s['ttsStops']; calls0 = s['ttsCalls']
    check('②-12 세 번째 음성 요청 "김손님 예약 거절해 줘" → TTS 낭독 중 (마이크 닫힘) · 카드 [예약 거절]',
          s['speaking'] is True and s['listening'] is False and s['planTitle'] == '변경 내용 · 예약 거절', s)
    pg.evaluate("() => { document.getElementById('v410AiCancel').click(); }"); pg.wait_for_timeout(250)
    s = st_of(pg)
    check('②-13 [취소] 버튼 → TTS 즉시 중지(stopSpeech) · 확인 대기 해제 · 마이크 중지 · 카드 닫힘 · speaking false · 요청 0건',
          s['ttsStops'] > stops0 and s['awaitConfirm'] is False and s['voiceFlow'] is False and s['listening'] is False and s['speaking'] is False
          and s['planHidden'] is True and J(pg, "() => JSON.stringify((window.__MOCK.reqs||[]).length)") == 0, s)

    # ②-14 [적용] 버튼 직접 — 진행 중 TTS 정리 후 기존대로 적용
    start_mic(pg); emit(pg, 'srFinal', text='김손님 예약 거절해 줘'); pg.wait_for_timeout(250)
    stops0 = st_of(pg)['ttsStops']
    pg.evaluate("() => { document.getElementById('v410AiApply').click(); }"); pg.wait_for_timeout(600)
    s = st_of(pg)
    ap = J(pg, "() => JSON.stringify((window.__MOCK.reqs||[]).filter(function(x){return x.m==='POST' && /\\/bookings\\/bk_req2\\/action$/.test(x.p);}))")
    check('②-14 [적용] 버튼 직접 탭 → 진행 중 TTS·확인 대기 즉시 정리(stops 증가 · speaking false · listening false) · POST /bookings/bk_req2/action {action:"reject"} · 예약 rejected · 결과 TTS "' + KO_APPLIED + '"',
          len(ap) == 1 and ap[0]['body'].get('action') == 'reject' and J(pg, "() => JSON.stringify(window.__MOCK.bookings['bk_req2'].status)") == 'rejected'
          and s['ttsStops'] > stops0 and s['listening'] is False and s['awaitConfirm'] is False and s['ttsLast'] == KO_APPLIED, [ap, s])
    pg.evaluate("() => { window.__ttsDone(true); }"); pg.wait_for_timeout(150)

    # ②-15 [✕] 닫기 — 진행 중 TTS·마이크 정리
    pg.evaluate("() => { window.__MOCK.reqs = []; }")
    start_mic(pg); emit(pg, 'srFinal', text='박손님 예약 수락해 줘'); pg.wait_for_timeout(280)
    s = st_of(pg)
    stops0 = s['ttsStops']; calls_before = s['ttsCalls']
    pg.evaluate("() => { document.getElementById('v410AiClose').click(); }"); pg.wait_for_timeout(250)
    s = st_of(pg)
    check('②-15 [✕] 닫기 → 시트 숨김 · 진행 중 TTS 중지 · 확인 대기 해제 · 마이크 중지 · 요청 0건',
          s['sheetHidden'] is True and s['ttsStops'] > stops0 and s['awaitConfirm'] is False and s['voiceFlow'] is False
          and s['listening'] is False and s['speaking'] is False and J(pg, "() => JSON.stringify((window.__MOCK.reqs||[]).length)") == 0, s)

    # ②-16 새 요청을 시작하면 진행 중 TTS 즉시 정지
    open_ai(pg)
    start_mic(pg); emit(pg, 'srFinal', text='박손님 예약 수락해 줘'); pg.wait_for_timeout(280)
    s = st_of(pg)
    stops0 = s['ttsStops']; calls0 = s['ttsCalls']
    pg.evaluate("() => { var i=document.getElementById('v410AiIn'); i.value='전환 효과 커튼으로 바꿔 줘'; document.getElementById('v410AiSend').click(); }"); pg.wait_for_timeout(350)
    s = st_of(pg)
    check('②-16 TTS 낭독 중 새 텍스트 요청 시작 → 진행 중 TTS 즉시 중지 · 확인 대기 해제 · 새 확인 카드(가게 설정)만 표시 · 텍스트 요청은 TTS 없음',
          s['ttsStops'] > stops0 and s['speaking'] is False and s['awaitConfirm'] is False and s['voiceFlow'] is False
          and s['planTitle'] == '변경 내용 · 가게 설정 변경' and s['ttsCalls'] == calls0, s)
    pg.evaluate("() => { document.getElementById('v410AiCancel').click(); }"); pg.wait_for_timeout(200)

    # ②-17 무음 → 1회 재질문(마이크 재오픈) → 다시 무음 → 무한 루프 없이 수동 버튼 안내
    pg.evaluate("() => { window.__MOCK.reqs = []; }")
    start_mic(pg); emit(pg, 'srFinal', text='박손님 예약 수락해 줘'); pg.wait_for_timeout(280)
    c0 = st_of(pg)['ttsCalls']
    pg.evaluate("() => { window.__ttsDone(true); }"); pg.wait_for_timeout(260)
    s = st_of(pg)
    ok_listen = s['listening'] is True and s['awaitConfirm'] is True
    emit(pg, 'srError', code='no-speech'); pg.wait_for_timeout(260)
    s = st_of(pg)
    check('②-17 확인 대기 중 무음(no-speech) 1회 → 1회 재질문 TTS(무음 안내 + "' + KO_ASK + '") · confirmTried 1 · listening false(낭독 중) · awaitConfirm 유지',
          ok_listen and s['confirmTried'] == 1 and s['awaitConfirm'] is True and s['listening'] is False and s['speaking'] is True
          and s['ttsCalls'] == c0 + 1 and s['ttsLast'].startswith(KO_NOSP) and KO_ASK in s['ttsLast'], s)
    pg.evaluate("() => { window.__ttsDone(true); }"); pg.wait_for_timeout(260)
    s = st_of(pg)
    check('②-18 재질문 TTS 완료 → 마이크가 다시 열림 · listening true · 힌트 "' + KO_WAIT + '"', s['listening'] is True and s['hint'] == KO_WAIT and s['confirmTried'] == 1, s)
    emit(pg, 'srError', code='no-speech'); pg.wait_for_timeout(260)
    s = st_of(pg)
    check('②-19 두 번째 무음 → 더 이상 재질문/재오픈 없음(무한 루프 방지) · awaitConfirm false · 힌트 "' + KO_TAP + '"(빨간 오류 아님) · TTS 추가 0 · 확인 카드 유지',
          s['awaitConfirm'] is False and s['listening'] is False and s['speaking'] is False and s['confirmTried'] == 1
          and s['ttsCalls'] == c0 + 1 and s['hint'] == KO_TAP and s['hintErr'] is False and s['planHidden'] is False, s)
    # 수동 버튼은 그대로 사용 가능
    pg.evaluate("() => { document.getElementById('v410AiApply').click(); }"); pg.wait_for_timeout(600)
    ap = J(pg, "() => JSON.stringify((window.__MOCK.reqs||[]).filter(function(x){return x.m==='POST' && /\\/bookings\\/bk_req1\\/action$/.test(x.p);}))")
    check('②-20 수동 버튼 안내 후 [적용] 버튼 → POST /bookings/bk_req1/action {action:"accept"} 정상 실행 · 예약 approved',
          len(ap) == 1 and ap[0]['body'].get('action') == 'accept' and J(pg, "() => JSON.stringify(window.__MOCK.bookings['bk_req1'].status)") == 'approved', ap)
    pg.evaluate("() => { window.__ttsDone(true); }"); pg.wait_for_timeout(150)

    # ②-21 모호한 응답(긍정/부정 아님) → 1회 재질문 후 수동 버튼 안내
    pg.evaluate("() => { window.__MOCK.reqs = []; }")
    start_mic(pg); emit(pg, 'srFinal', text='전환 효과 커튼으로 바꿔 줘'); pg.wait_for_timeout(280)
    pg.evaluate("() => { window.__ttsDone(true); }"); pg.wait_for_timeout(260)
    s = st_of(pg); c1n = s['ttsCalls']
    emit(pg, 'srFinal', text='음 그냥 좀'); pg.wait_for_timeout(300)
    s = st_of(pg)
    check('②-21 모호한 응답("음 그냥 좀") → 긍정/부정 아님 → 1회 재질문 TTS(질문 문구만) · confirmTried 1 · 적용/취소 실행 안 됨',
          s['confirmTried'] == 1 and s['awaitConfirm'] is True and s['ttsCalls'] == c1n + 1 and s['ttsLast'] == KO_ASK
          and J(pg, "() => JSON.stringify((window.__MOCK.reqs||[]).length)") == 0, s)
    pg.evaluate("() => { window.__ttsDone(true); }"); pg.wait_for_timeout(260)
    emit(pg, 'srFinal', text='어떻게 하지'); pg.wait_for_timeout(260)
    s = st_of(pg)
    check('②-22 두 번째 모호한 응답 → 재질문 중단 · awaitConfirm false · 힌트 "' + KO_TAP + '" · TTS 추가 없음',
          s['awaitConfirm'] is False and s['listening'] is False and s['ttsCalls'] == c1n + 1 and s['hint'] == KO_TAP, s)
    pg.evaluate("() => { document.getElementById('v410AiCancel').click(); }"); pg.wait_for_timeout(200)

    # ②-23 시트 바깥 탭(닫기) 시에도 정리
    start_mic(pg); emit(pg, 'srFinal', text='전환 효과 커튼으로 바꿔 줘'); pg.wait_for_timeout(280)
    s = st_of(pg); stops0 = s['ttsStops']
    pg.evaluate("() => { var sh=document.getElementById('v410AiSheet'); sh.dispatchEvent(new MouseEvent('click', { bubbles: true })); }"); pg.wait_for_timeout(250)
    s = st_of(pg)
    check('②-23 시트 바깥 탭 → 닫힘 · 진행 중 TTS 중지 · 확인 대기/마이크 정리',
          s['sheetHidden'] is True and s['ttsStops'] > stops0 and s['awaitConfirm'] is False and s['listening'] is False and s['speaking'] is False, s)
    check('②-24 132번 흐름 pageerror 0', len(errs1) == 0, errs1[:4])

    # ------------------------------------------------------------------------
    print('\n[③ 7개 국어 — 긍정/부정 판별(ko/en/ja/zh/th/vi/es) · T 문구 7개 국어 누락 0 · 비한국어 한글 0]')
    vd = J(pg, """() => {
      var v = jb410._voice.verdict;
      var pos = ['확인','응','네','예','오케이','좋아','해줘','confirm','yes','ok','okay','accept','確認','はい','确认','好的','是','ยืนยัน','ใช่','โอเค','xác nhận','vâng','có','confirmar','sí','vale','aceptar'];
      var neg = ['취소','아니','아니오','그만','안해','cancel','no','stop','decline','キャンセル','いいえ','取消','不要','ยกเลิก','ไม่','hủy','không','cancelar','nunca','rechazar'];
      var amb = ['음 그냥 좀','어떻게 하지','오늘 날씨 좋다','maybe later'];
      var out = { pos: {}, neg: {}, amb: {}, none: {} };
      pos.forEach(function(x){ out.pos[x] = v(x); });
      neg.forEach(function(x){ out.neg[x] = v(x); });
      amb.forEach(function(x){ out.amb[x] = v(x); });
      out.none = { empty: v(''), punct: v('...'), mixedOk: v('확인 취소') };
      return JSON.stringify(out);
    }""")
    bad_pos = {k: x for k, x in vd['pos'].items() if x != 'pos'}
    bad_neg = {k: x for k, x in vd['neg'].items() if x != 'neg'}
    bad_amb = {k: x for k, x in vd['amb'].items() if x != ''}
    check('③-1 7개 국어 긍정어 27개(확인/응/네/예/오케이/좋아/해줘 · yes/ok/confirm · 確認/はい · 确认/好的/是 · ยืนยัน/ใช่/โอเค · xác nhận/vâng/có · confirmar/sí/vale/aceptar) → 모두 pos',
          len(vd['pos']) >= 27 and not bad_pos, bad_pos)
    check('③-2 7개 국어 부정어 20개(취소/아니/그만/안해 · cancel/no/stop/decline · キャンセル/いいえ · 取消/不要 · ยกเลิก/ไม่ · hủy/không · cancelar/no/rechazar) → 모두 neg',
          len(vd['neg']) >= 20 and not bad_neg, bad_neg)
    check('③-3 모호한 응답·빈 문자열 → 판별 없음(빈 값) · "확인 취소" 처럼 둘 다 있으면 부정 우선(neg)',
          not bad_amb and vd['none']['empty'] == '' and vd['none']['punct'] == '' and vd['none']['mixedOk'] == 'neg', [bad_amb, vd['none']])

    lang_info = J(pg, "() => { var T=jb410.T; var out={keys:[], table:{}}; for (var k in T) { if(!Object.prototype.hasOwnProperty.call(T,k)) continue; out.keys.push(k); out.table[k]=T[k]; } return JSON.stringify(out); }")
    ok_t = True; det_t = []
    for k in lang_info['keys']:
        row = lang_info['table'][k]
        for lg in L7:
            vv = row.get(lg)
            if not vv or not str(vv).strip(): ok_t = False; det_t.append(k + '.' + lg + ':empty')
            elif lg != 'ko' and HANGUL.search(vv): ok_t = False; det_t.append(k + '.' + lg + ':hangul')
    check('③-4 v412 T 문구 %d키 × 7개 국어 — 빈 값 0 · 비한국어 한글 0' % len(lang_info['keys']), len(lang_info['keys']) >= 66 and ok_t, det_t[:8])
    new_keys = ['aiNoSpeech', 'aiNetErr', 'aiMicBusy', 'aiTtsAsk', 'aiVoiceWait', 'aiCancelled', 'aiTapButtons']
    check('③-5 v412 신규 7키 모두 존재 · 한국어 확정 질문 "' + KO_ASK + '" · 영어 "' + EN_ASK + '" · 힌트 "' + KO_WAIT + '"',
          all(k in lang_info['table'] for k in new_keys)
          and lang_info['table']['aiTtsAsk']['ko'] == KO_ASK and lang_info['table']['aiTtsAsk']['en'] == EN_ASK
          and lang_info['table']['aiVoiceWait']['ko'] == KO_WAIT and lang_info['table']['aiCancelled']['ko'] == KO_CANCEL
          and lang_info['table']['aiTapButtons']['ko'] == KO_TAP, {k: lang_info['table'].get(k) for k in new_keys})
    ask7 = {lg: lang_info['table']['aiTtsAsk'][lg] for lg in L7}
    check('③-6 v412 변경 확정 질문 7개 국어 — 7개 모두 서로 다른 자연 문장(빈 값 0 · 비한국어 한글 0)',
          all(ask7[lg].strip() for lg in L7) and len(set(ask7.values())) == 7, ask7)

    # ------------------------------------------------------------------------
    print('\n[④ TTS 실제 경로 — AndroidBridge.speak(안전 타이머) · speechSynthesis 폴백]')
    # ④-1 브리지 경로 (AndroidNative.speak 없음 → AndroidBridge.speak 가 발화 id 반환 → 글자 수 안전 타이머로 onDone)
    brg = json.loads(pg.evaluate("""() => {
      var N = window.AndroidNative, B = window.AndroidBridge;
      window.__savedNativeSpeak = N.speak; window.__savedBridgeSpeak = B.speak;
      N.speak = undefined;
      window.__bridgeCalls = []; window.__bridgeDone = null;
      B.speak = function(text, lang, duck){ window.__bridgeCalls.push({ text: String(text), lang: String(lang || ''), duck: !!duck }); return 'bridge_id_v412'; };
      jb410._voice.speak('테스트', function(ok){ window.__bridgeDone = { ok: ok, at: Date.now() }; });
      return JSON.stringify({ calls: window.__bridgeCalls.length, text: window.__bridgeCalls[0] ? window.__bridgeCalls[0].text : '', lang: window.__bridgeCalls[0] ? window.__bridgeCalls[0].lang : '', duck: window.__bridgeCalls[0] ? window.__bridgeCalls[0].duck : null, syncDone: !!window.__bridgeDone });
    }"""))
    check('④-1 공통 경로에서 AndroidNative.speak 제거 → AndroidBridge.speak(문장, 언어, 덕킹) 로 발화 접수(id 반환) · 완료 콜백 없음 → 즉시 onDone 아님(안전 타이머 대기)',
          brg['calls'] == 1 and brg['text'] == '테스트' and brg['lang'] == 'ko-KR' and brg['duck'] is True and brg['syncDone'] is False, brg)
    pg.wait_for_timeout(1800)
    bdone = J(pg, "() => JSON.stringify(window.__bridgeDone)")
    check('④-2 글자 수 기반 안전 타이머(약 1.5초)가 지나면 onDone 호출 · speaking false (완료 콜백 없는 브리지 대비)',
          bdone is not None and bdone.get('ok') is True and J(pg, "() => JSON.stringify(jb410._voice.state().speaking)") is False, bdone)

    # ④-3 웹 speechSynthesis 폴백 (브리지가 발화 id 를 안 줄 때)
    webp = json.loads(pg.evaluate("""() => {
      var B = window.AndroidBridge;
      B.speak = function(){ return ''; };
      window.__webSpoken = null; window.__webDone = null; window.__webCancel = 0;
      try {
        window.speechSynthesis.speak = function(u){ window.__webSpoken = { text: u.text, lang: u.lang }; setTimeout(function(){ try { if (u.onend) u.onend(); } catch(e) {} }, 30); };
        window.speechSynthesis.cancel = function(){ window.__webCancel++; };
      } catch(e) {}
      jb410._voice.speak('웹 경로 테스트', function(ok){ window.__webDone = { ok: ok }; });
      return JSON.stringify({ spoken: window.__webSpoken, ss: typeof window.speechSynthesis });
    }"""))
    pg.wait_for_timeout(300)
    wdone = J(pg, "() => JSON.stringify({ spoken: window.__webSpoken, done: window.__webDone, speaking: jb410._voice.state().speaking })")
    check('④-3 브리지가 빈 id → speechSynthesis 폴백(문장 · 언어) · onend 로 onDone · speaking false',
          webp['spoken'] is not None and webp['spoken']['text'] == '웹 경로 테스트' and webp['spoken']['lang'] == 'ko-KR'
          and wdone['done'] is not None and wdone['done']['ok'] is True and wdone['speaking'] is False, [webp, wdone])

    # ④-4 stopTtsAll 이 웹 speechSynthesis 와 네이티브 stopSpeech/stopSpeaking 을 모두 호출
    pg.evaluate("""() => {
      var N = window.AndroidNative; N.speak = window.__savedNativeSpeak;
      N.stopSpeech = function(){ window.__tts.stops++; window.__tts.dones.length = 0; };
      var B = window.AndroidBridge; B.speak = window.__savedBridgeSpeak;
      window.__stopLog = { native: 0, bridge: 0, web: 0 };
      N.stopSpeech = function(){ window.__stopLog.native++; };
      window.speechSynthesis.cancel = function(){ window.__stopLog.web++; };
      jb410._voice.stop();
    }""")
    sl = J(pg, "() => JSON.stringify(window.__stopLog)")
    check('④-4 TTS 중지(voiceCleanup/stopTtsAll) → 네이티브 stopSpeech + 웹 speechSynthesis.cancel 모두 호출',
          sl['native'] >= 1 and sl['web'] >= 1, sl)

    # ④-5 131번 no-speech 후 힌트가 정상 안내로 바뀐 390px 스크린샷 (깨끗한 시트 상태)
    pg.evaluate("() => { try { jb410.showPlan(null); } catch(e){} var i=document.getElementById('v410AiIn'); if (i) i.value=''; var r=document.getElementById('v410AiResult'); if (r) r.hidden = true; window.__toasts.length = 0; }")
    open_ai(pg)
    start_mic(pg); emit(pg, 'srError', code='no-speech'); pg.wait_for_timeout(280)
    s = st_of(pg)
    shot(pg, 'v412_nospeech_hint_390.png')
    b_shot1 = os.path.getsize(os.path.join(SHOTS, 'v412_nospeech_hint_390.png'))
    check('④-5 390px 캡처 저장 — 오류(no-speech) 후 힌트가 정상 안내로 바뀐 상태 (v412_nospeech_hint_390.png · %d B) · 힌트 "' % b_shot1 + KO_NOSP + '" · 듣고 있어요 잔존 0 · 가로 넘침 0',
          b_shot1 > 8000 and s['hint'] == KO_NOSP and s['hintErr'] is True and s['mic'] == '말하기' and s['docW'] <= 390, [b_shot1, s])
    check('④-6 메인 흐름 pageerror 0', len(errs1) == 0, errs1[:4])
    c1.close()

    # ------------------------------------------------------------------------
    print('\n[⑤ 390×844 EN 화면 — 영어 요청 → 영어 TTS 질문 → "yes" 자동 적용 · 영문 캡처]')
    c2 = new_ctx(br, 390, 844, init_extra="try{localStorage.setItem('ui_lang_v1','en');}catch(e){}")
    pgen, errs2, cerrs2 = boot(c2)
    pgen.evaluate(STUB_JS); pgen.wait_for_timeout(100)
    open_ai(pgen)
    en0 = st_of(pgen)
    start_mic(pgen); emit(pgen, 'srFinal', text='Move the booking at 3 PM today to 5 PM'); pgen.wait_for_timeout(320)
    s = st_of(pgen)
    check('⑤-1 EN — 음성 요청 "Move the booking at 3 PM today to 5 PM" → 영문 확인 카드 [Changes · Change booking] (15:00 → 17:00) · EN TTS 낭독("Change booking … ' + EN_ASK + '") · lang en-US',
          en0['mic'] == 'Speak' and s['planHidden'] is False and s['planTitle'] == 'Changes · Change booking'
          and any('15:00 → 17:00' in r for r in s['planRows']) and EN_ASK in s['ttsLast'] and s['ttsLastLang'] == 'en-US' and s['awaitConfirm'] is True, s)
    check('⑤-2 EN — 확인 대기 힌트 "' + EN_WAIT + '" · 버튼 "듣고 있어요 · 말씀해 주세요"? 아니면 EN Listening 문구 · 비한국어 한글 0',
          s['hint'] == EN_WAIT and not HANGUL.search(s['hint']) and not HANGUL.search(s['planTitle']) and not HANGUL.search(s['planRows'][2] if len(s['planRows']) > 2 else ''), s)
    pgen.evaluate("() => { window.__ttsDone(true); }"); pgen.wait_for_timeout(280)
    s = st_of(pgen)
    check('⑤-3 EN — TTS 완료 후 마이크 자동 재오픈 · listening true · 힌트 "' + EN_WAIT + '"', s['listening'] is True and s['hint'] == EN_WAIT, s)
    shot(pgen, 'v412_confirm_voice_wait_en_390.png')
    b_shot3 = os.path.getsize(os.path.join(SHOTS, 'v412_confirm_voice_wait_en_390.png'))
    check('⑤-4 390px 캡처 저장 — EN 확인 카드 + 음성 확인 대기 (v412_confirm_voice_wait_en_390.png · %d B) · 가로 넘침 0' % b_shot3, b_shot3 > 8000 and s['docW'] <= 390, [b_shot3, s['docW']])
    pgen.evaluate("() => { window.__MOCK.reqs = []; }")
    emit(pgen, 'srFinal', text='yes'); pgen.wait_for_timeout(600)
    s = st_of(pgen)
    ap = J(pgen, "() => JSON.stringify({ reqs: (window.__MOCK.reqs||[]).filter(function(x){return x.m==='POST' && /\\/owner\\/bookings\\/bk_t3\\/modify$/.test(x.p);}), time: window.__MOCK.bookings['bk_t3'].time })")
    check('⑤-5 EN — "yes" 말하면 자동 적용(POST modify time 17:00) · 결과 TTS "' + 'Applied' + '" · awaitConfirm false · listening false',
          len(ap['reqs']) == 1 and ap['reqs'][0]['body'].get('time') == '17:00' and ap['time'] == '17:00'
          and s['ttsLast'] == 'Applied' and s['awaitConfirm'] is False and s['listening'] is False, [ap, s])
    pgen.evaluate("() => { window.__ttsDone(true); }"); pgen.wait_for_timeout(200)
    check('⑤-6 EN 흐름 pageerror 0', len(errs2) == 0, errs2[:3])
    c2.close()

    br.close()

print('\n================ v412 QA 결과: PASS %d · FAIL %d ================' % (PASS, FAIL))
if FAILS:
    for f in FAILS: print(' - ' + f[:400])
sys.exit(1 if FAIL else 0)
