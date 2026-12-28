#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v382 검사 — June bee v382 (1.0.182 / versionCode 382)
  ① 개인 API 키(BYOK) 전체 AI 라우팅 (v382-byok.js · v347-gems v382-loader)
     · 대상 5개: AI 튜터 · AI 렌즈(설명·제품 찾기·약국·화장품·면세환급·명소 해설) · 다시 번역 · AI 일기 · AI 코스
     · 개인 키(Gemini ai_key_gemini|gemini_key_v1 · Cloudflare ai_key_cloudflare+ai_cf_account_v1) 등록:
         5개 전부 기기에서 generativelanguage.googleapis.com(또는 api.cloudflare.com) 직접 호출 · 우리 워커 호출 0
         · 새 형식 AQ.… 키도 통과(접두사 제한 없음 · 앞뒤 공백 trim)
     · 개인 키 없음: 기존 공용 워커 경로 그대로 (회귀 0)
     · 무료 3단계 잠금 (기산일 = 앱 첫 실행일 jb382_first_open_at / 기존 june_bee_trial_start_ms 재사용):
         1~3일차  : AI 튜터만 즉시 잠금 · AI 렌즈·다시 번역·AI 일기·AI 코스 체험 허용 · 자동 안내 하루 1번
         4~6일차  : AI 렌즈만 공용 유지 · 나머지 4개 잠금 + 고정 팝업 · 자동 안내 하루 2번(4시간 간격)
         7일차~   : AI 렌즈 포함 5개 전부 잠금 + 고정 팝업 · 자동 안내 하루 2번(4시간 간격)
         PRO·프리미엄(개인 키 없음): 공용 워커 유지 · AI 튜터만 기존 v379 3일 체험 후 잠금
  ② 잠금 팝업 「개인 API 설정이 필요해요」 [닫기]/[무료 키 연결하기] · 직접 탭 시 횟수 제한 없음
  ③ 자동 안내 팝업 3종 문구(7개 국어) · 키 등록 시 영구 종료
  ④ 개인 키 401/403/429/네트워크 → 조용한 공용 폴백 0 · 안내 토스트+팝업 · [공용 AI로 시도]는 사용자가 고를 때만
  ⑤ 키 로그/워커 유출 0 · 오류 문구에 키 마스킹
  ⑥ 실시간 음성인식(Deepgram/Soniox) 미변경 — BYOK 제외
  ⓪ 버전 1.0.182/382 · index ≤ 4,290,000 B · 미러 · esprima · 로더 · 공지 v382
  실행: LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v382_qa_byok_all_ai_routing.py
"""
import hashlib, json, os, re, sys, time
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MOD_DIR = os.path.join(ROOT, 'modules')
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android/app/src/main/assets')
SHOTS = '/workspace/work/v382-shots'
os.makedirs(SHOTS, exist_ok=True)
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
APK = '/workspace/work/june-bee-v382-1.0.182-debug.apk'
LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]')
EMOJI = re.compile('[\U0001F000-\U0001FAFF\u2600-\u26FF\u2700-\u27BF\uFE0F\u200D]')
KEY_AQ = 'AQ.TESTKEY1234567890abcdef'
KEY_CF = 'cf-token-TEST1234567890'

PASS = 0; FAIL = 0; FAILED = []
def check(name, cond, detail=''):
    global PASS, FAIL
    if cond:
        PASS += 1; print('  OK   ' + name)
    else:
        FAIL += 1; FAILED.append(name); print('  FAIL ' + name + ('   ' + str(detail)[:700] if detail != '' else ''))
def mod(f): return open(os.path.join(MOD_DIR, f), encoding='utf-8').read()
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()

html = open(INDEX, encoding='utf-8').read()
NOTICES = mod('notices.js'); GEMS = mod('v347-gems.js'); BYOK = mod('v382-byok.js')
TUTOR = mod('v379-tutor.js'); LENS = mod('v374-lens.js')
GRADLE_TXT = open(os.path.join(ROOT, 'android/app/build.gradle.kts'), encoding='utf-8').read()

def row_langs(src, key):
    m = re.search(r"\n\s+" + re.escape(key) + r":\s*\{([^\n]*)\}", src)
    if not m: return {}
    seg = m.group(1); out = {}
    for lg in LANGS:
        mm = re.search(r"(?<![\w])" + lg + r":\s*'((?:[^'\\]|\\.)*)'", seg)
        if mm: out[lg] = mm.group(1)
    return out

# ============================================================
print('\n[⓪ 버전 1.0.182 / 382 · index 용량 · 미러 · esprima · 로더 · 공지 · v382 문구]')
# ============================================================
check('⓪-1 build.gradle.kts versionCode 382 · versionName "1.0.182" · useLegacyPackaging = false · ML Kit 16.0.1',
      re.search(r'versionCode\s*=\s*382\b', GRADLE_TXT) is not None and 'versionName = "1.0.182"' in GRADLE_TXT
      and 'useLegacyPackaging = false' in GRADLE_TXT and '16.0.1' in GRADLE_TXT)
idx_bytes = os.path.getsize(INDEX)
check('⓪-2 index.html 버전 — 1.0.182 푸터 2곳 · V265_VERSION 182/382 · ver 폴백 182 · 용량 ≤ 4,290,000 B (%d B)' % idx_bytes,
      html.count('June bee Version 1.0.182') == 2 and "var V265_VERSION = '1.0.' + '182', V265_VERSION_CODE = 382;" in html
      and "if(!ver) ver = '1.0.' + '182';" in html and '1.0.181' not in html and idx_bytes <= 4290000)
check('⓪-3 v160 appVersion 1.0.182 (7개) · v349 verFallback 1.0.182 · v342 오류보고 1.0.182/382',
      mod('v160-i18n.js').count('June bee Version 1.0.182') == 7 and 'June bee Version 1.0.182' in mod('v349-fixes.js')
      and "var VERSION = '1.0.182', VERSION_CODE = 382;" in mod('v342-beechat-error-report.js'))
check('⓪-4 v382 모듈 — modules/v382-byok.js · window.jb382Byok · var VERSION = 382 · v347-gems v382-loader(files·async=false·data-v382-mod) · index 에 modules/v382 없음',
      os.path.exists(os.path.join(MOD_DIR, 'v382-byok.js')) and 'window.jb382Byok' in BYOK and 'var VERSION = 382;' in BYOK
      and 'v382-loader' in GEMS and "var files = ['v382-byok.js'];" in GEMS
      and "sc.setAttribute('data-v382-mod', files[i]);" in GEMS and 'sc.async = false;' in GEMS and 'modules/v382' not in html)
mism = []
for f in ['index.html'] + ['modules/' + x for x in sorted(os.listdir(ASSETS + '/modules')) if x.endswith('.js')]:
    rp = os.path.join(ROOT, f); ap = os.path.join(ASSETS, f)
    if not os.path.exists(ap) or not os.path.exists(rp) or sha(rp) != sha(ap): mism.append(f)
check('⓪-5 assets 미러 해시 일치 (index.html + modules/*.js)', mism == [], mism[:4])
try:
    import esprima
    bad_syn = []
    for f in sorted(os.listdir(MOD_DIR)):
        if not f.endswith('.js'): continue
        try: esprima.parseScript(open(os.path.join(MOD_DIR, f), encoding='utf-8').read())
        except Exception as e: bad_syn.append((f, str(e)[:80]))
    check('⓪-6 esprima ES5 구문 검사 — modules/*.js 전체 OK', bad_syn == [], bad_syn[:4])
except Exception as e:
    check('⓪-6 esprima ES5 구문 검사', False, str(e))
mb = re.search(r"noticeBody:\s*\{(.*)\}\s*;\n", NOTICES, re.S)
ok7 = True; det7 = []
ttls = [('ko', 'June bee v382 업데이트'), ('en', 'June bee v382 Update'), ('ja', 'June bee v382 アップデート'),
        ('zh', 'June bee v382 更新'), ('th', 'June bee v382 อัปเดต'), ('vi', 'June bee v382 cập nhật'), ('es', 'June bee v382 actualización')]
for lg, ttl in ttls:
    mm = re.search(r"(?<![\w])" + lg + r":'((?:[^'\\]|\\.)*)'", mb.group(1), re.S) if mb else None
    if not mm or not mm.group(1).startswith('<div class="ncard"><b class="nttl">' + ttl + '</b>'):
        ok7 = False; det7.append(lg + ':top'); continue
    head = mm.group(1).split('</div>', 1)[0]
    if EMOJI.search(head): ok7 = False; det7.append(lg + ':emoji')
    if lg != 'ko' and HANGUL.search(head): ok7 = False; det7.append(lg + ':hangul')
    if not mm.group(1).split('</div>', 1)[1].startswith('<div class="ncard"><b class="nttl">June bee v381'):
        ok7 = False; det7.append(lg + ':2nd')
check('⓪-7 notices.js 최상단 v382 공지 7개 국어 · 제목 이모지 0 · 비한국어 한글 0 · 바로 아래 v381 카드', ok7, det7)
mko = re.search(r"ko:'(.*?)',\s*en:'", mb.group(1), re.S) if mb else None
nb = mko.group(1) if mko else ''
check('⓪-8 v382 한국어 공지 핵심 항목 (개인 API 키 · AI 튜터 · AI 렌즈 · 다시 번역 · AI 일기 · AI 코스 · 공용 · Gemini 키 발급)',
      all(x in nb for x in ['개인 API 키', 'AI 튜터', 'AI 렌즈', '다시 번역', 'AI 일기', 'AI 코스', '공용', 'Gemini 키 발급']), nb[:120])

# ---- v382 문구 (확정 3종 + 잠금 + 오류 + 설정) 7개 국어 완결
TKEYS = ['needTitle', 'close', 'later', 'connectFree', 'connectFree1m', 'tryPublic', 'errToast', 'errBody', 'errBodyPublic',
         'lockLens', 'lockRetranslate', 'lockDiary', 'lockCourse', 'lockTutor',
         'n1title', 'n1l1', 'n1l2', 'n1l3', 'n2title', 'n2l1', 'n2l2', 'n2l3', 'n3title', 'n3l1', 'n3l2', 'setNote', 'getKey']
missT = [k for k in TKEYS if len(row_langs(BYOK, k)) != 7]
check('⓪-9 v382-byok T 라벨 27종 7개 국어 완결(ko/en/ja/zh/th/vi/es)', missT == [], missT)
tblk = BYOK[BYOK.find('var T = {'):BYOK.find('\n  };', BYOK.find('var T = {'))]
check('⓪-10 v382-byok ko 라벨 이모지 0 (제목·버튼)', not any(EMOJI.search(m.group(1)) for m in re.finditer(r"(?<![\w])ko:\s*'([^']*)'", tblk)))
T = lambda k: row_langs(BYOK, k).get('ko', '')
check('⓪-11 자동 안내 1~3일차 문구 정확 — 제목 "무료 AI 체험 중이에요 (D-{d})" · 첫 줄 "지금은 AI 렌즈·다시 번역·AI 일기·AI 코스를 체험으로 쓰고 계세요." · 3줄 · [나중에 보기]/[무료 키 연결하기]',
      T('n1title') == '무료 AI 체험 중이에요 (D-{d})'
      and T('n1l1') == '지금은 AI 렌즈·다시 번역·AI 일기·AI 코스를 체험으로 쓰고 계세요.'
      and T('n1l2') == '4일째부터는 무료 구글 키를 한 번만 연결해 두셔야 끊김 없이 계속 0원으로 쓸 수 있어요.'
      and T('n1l3') == '1분이면 발급 끝나고, 카드 등록이나 결제는 필요 없어요.'
      and T('later') == '나중에 보기' and T('connectFree') == '무료 키 연결하기', T('n1l1'))
check('⓪-12 자동 안내 4~6일차 문구 정확 — 제목 "3일 체험이 끝났어요" · AI 렌즈는 6일차까지 · 다시 번역·AI 일기·AI 코스·AI 튜터 · [닫기]/[1분 만에 무료 연결]',
      T('n2title') == '3일 체험이 끝났어요'
      and T('n2l1') == 'AI 렌즈는 6일차까지 계속 쓸 수 있어요.'
      and T('n2l2') == '다시 번역 · AI 일기 · AI 코스 · AI 튜터를 계속 쓰려면 무료 구글 키를 연결해 주세요.'
      and T('n2l3') == '결제 없이 평생 무료로 쓸 수 있고, 1분이면 끝나요.'
      and T('connectFree1m') == '1분 만에 무료 연결' and T('close') == '닫기', T('n2title'))
check('⓪-13 자동 안내 7일차 이후 문구 정확 — 제목 "무료 체험 기간이 모두 끝났어요" · AI 렌즈 포함 · 카드 등록 없이 0원 · [닫기]/[무료 키 연결하기]',
      T('n3title') == '무료 체험 기간이 모두 끝났어요'
      and T('n3l1') == 'AI 렌즈를 포함한 AI 기능을 계속 쓰려면 내 구글 무료 키를 한 번 연결해 주세요.'
      and T('n3l2') == '카드 등록 없이 0원으로 바로 열리고, 일반 무료 번역기·여행 도구는 키 없이도 그대로 쓸 수 있어요.'
      and T('connectFree') == '무료 키 연결하기', T('n3title'))
check('⓪-14 잠금 팝업 문구 — 「개인 API 설정이 필요해요」 [닫기]/[무료 키 연결하기] · 기능별 안내(AI 렌즈·다시 번역·AI 일기·AI 코스·AI 튜터) · v379 튜터 버튼도 무료 키 연결하기',
      T('needTitle') == '개인 API 설정이 필요해요' and T('close') == '닫기' and T('connectFree') == '무료 키 연결하기'
      and all(T(k).endswith('개인 Gemini API 키를 연결해 주세요.') for k in ['lockLens', 'lockRetranslate', 'lockDiary', 'lockCourse', 'lockTutor'])
      and "openApi: { ko: '무료 키 연결하기'" in TUTOR and TUTOR.count('ai_key_cloudflare') >= 1)
check('⓪-15 개인 키 오류 문구 — "개인 API 키 오류 또는 한도 초과 — 설정에서 확인해 주세요" · [공용 AI로 시도] · 설정 안내 문구 + Gemini 키 발급',
      T('errToast') == '개인 API 키 오류 또는 한도 초과 — 설정에서 확인해 주세요' and T('tryPublic') == '공용 AI로 시도'
      and T('setNote') == '키를 등록하면 AI 튜터 · AI 렌즈 · 다시 번역 · AI 일기 · AI 코스가 모두 내 키로 먼저 실행돼요'
      and T('getKey') == 'Gemini 키 발급')
check('⓪-16 v382-byok 구조 — 무료 3단계 규칙(3일/6일) · 첫 실행일 키 jb382_first_open_at + 기존 june_bee_trial_start_ms 재사용 · 하루 1번/2번+4시간 · 키 등록 영구 종료(jb382_nudge_done)',
      "var LOCK_DAYS = 3;" in BYOK and "var LOCK_ALL_DAYS = 6;" in BYOK
      and "var LS_FIRST_OPEN = 'jb382_first_open_at';" in BYOK and "var LS_LEGACY_OPEN = 'june_bee_trial_start_ms';" in BYOK
      and "var LS_NUDGE_DAY = 'jb382_nudge_day';" in BYOK and "var LS_NUDGE_COUNT = 'jb382_nudge_count';" in BYOK
      and "var NUDGE_GAP_MS = 4 * 3600 * 1000;" in BYOK and "var LS_NUDGE_DONE = 'jb382_nudge_done';" in BYOK
      and 'function lockedFor(feature, now)' in BYOK and 'function maybeNudge(source, now)' in BYOK)
check('⓪-17 index 훅 — callAiProvider 맨 앞에 window.jb382Byok.ic(prompt,imageB64,opts) · feat 렌즈(live)/일기/코스(3곳) 태그',
      'window.jb382Byok.ic(prompt,imageB64,opts)' in html
      and "if(o.photo && o.kind === 'live') v286AiOpts.feat = 'lens';" in html
      and html.count("feat: 'diary'") == 1 and html.count("feat: 'course'") == 3)
check('⓪-18 v374-lens BYOK 연결 — imageSearch→jb382Byok.shopSearch · retranslate→jb382Byok.retranslate · #v374RetryBtn/doRetranslate gate(\'retranslate\') · v382 가 jb374Lens.retranslate 래퍼',
      'window.jb382Byok.shopSearch(src, opts)' in LENS and 'window.jb382Byok.retranslate(body)' in LENS
      and "window.jb382Byok.gate('retranslate')" in LENS and LENS.count("window.jb382Byok.gate('retranslate')") >= 2
      and "lockedFor('retranslate')" in BYOK and "window.jb374Lens.retranslate" in BYOK)
check('⓪-19 키 보안 정적 — v382 는 키를 워커로 보내지 않는다(workerCall payload 에 key 없음) · scrub 마스킹 · console.log 없음 · 키 접두사 제한 없음(AIza 검사 0) · AQ.… 키 추출 허용',
      'function scrub(msg)' in BYOK and 'split(k).join' in BYOK
      and 'console.log' not in BYOK and 'console.info' not in BYOK and 'console.debug' not in BYOK
      and 'AIza' not in BYOK
      and "var payload = { provider: 'gemini', prompt:" in BYOK
      and re.search(r"AQ\\\.\[0-9A-Za-z_", html) is not None and 'v382: 새 형식 AQ.… 키도 받는다' in html
      and re.search(r'AQ\\\.\[0-9A-Za-z_', mod('v342-beechat-error-report.js')) is not None)
check('⓪-20 실시간 STT 미변경 — v382 는 Deepgram/Soniox 를 건드리지 않는다 (문구에 STT 키워드 없음 · 기존 STT 모듈 그대로)',
      'deepgram' not in BYOK.lower() and 'soniox' not in BYOK.lower()
      and os.path.exists(os.path.join(MOD_DIR, 'v333-free-stt.js')) and os.path.exists(os.path.join(MOD_DIR, 'v379-quota.js'))
      and 'DEEPGRAM_API_KEY' in open(os.path.join(ROOT, 'android/app/build.gradle.kts'), encoding='utf-8').read())
check('⓪-21 개인 이름 플레이스홀더 제거 — 여권 영문 성명 예: HONG GILDONG · 이름 예: 홍길동 · v160 7개 국어 · WON JUNSEONG/원준성 예시 잔존 0 (패키지 ID·워커·메일 주소는 그대로)',
      'placeholder="영문 성명 (예: HONG GILDONG)"' in html and 'placeholder="이름 (예: 홍길동)"' in html
      and "vaultPassNamePh:{ko:'영문 성명 (예: HONG GILDONG)'" in mod('v160-i18n.js')
      and "v202IdNamePh:{ko:'이름 (예: 홍길동)'" in mod('v160-i18n.js')
      and 'WON JUNSEONG' not in html and 'WON JUNSEONG' not in mod('v160-i18n.js')
      and 'Junseong Won' not in mod('v160-i18n.js') and '이름 (예: 원준성)' not in html
      and 'com.junseongwon.translatorvoice' in GRADLE_TXT and 'june-bee-ai.junseongwon544.workers.dev' in html)

# ============================================================
BRIDGE = r"""
(() => {
  window.__vib=[]; try{ navigator.vibrate=function(p){ window.__vib.push(p); return true; }; }catch(e){}
  const base = {
    ping: () => 'ok', isOnline: () => true, hasMicPermission: () => true,
    getAudioRoute: () => JSON.stringify({route:'SPEAKER',a2dp:false,wired:false,ble:false,sco:false,bt:false}),
    isDebugBuild: () => true, isIgnoringBatteryOptimizations: () => true,
    loadAllPrefs: () => '{}', savePref: () => true, appToken: () => 'apptok_v382',
    beechatNotifMode: () => 'sound', beechatNotifSound: () => 'clean', beechatAllNotify: () => true, beechatGoogleClientId: () => '',
    beechatFcmToken: () => '', beechatPushDrain: () => '[]', getAudioDiag: () => '{}',
    hasNotificationPermission: () => true, requestNotificationPermission: () => true, hapticFeedback: () => true
  };
  window.AndroidBridge = new Proxy(base, { get(t, p){ if(p in t) return t[p]; if(typeof p === 'string' && p.startsWith('__')) return undefined; return function(){ return ''; }; } });
  window.AndroidNative = { ok: true, tts: true, sr: true, translate: true };
  window.__jb375GateBypass = 1;
  window.__consoleLogs = [];
  [['log','info','warn','error','debug']].forEach(function(row){ row.forEach(function(fn){
    try{ var o = console[fn]; console[fn] = function(){ try{ for(var i=0;i<arguments.length;i++){ window.__consoleLogs.push(String(arguments[i]).slice(0,200)); if(window.__consoleLogs.length > 300) window.__consoleLogs.shift(); } }catch(e){} return o && o.apply(console, arguments); }; }catch(e){}
  }); });
})();
"""
INIT = ("try{localStorage.setItem('ui_lang_v1','ko');"
        "localStorage.setItem('jb180_seen_v1','1');localStorage.setItem('jb271_tr_manual_done','1');localStorage.setItem('jb271_as_manual_done','1');localStorage.setItem('jb271_asst_manual_done','1');"
        "localStorage.setItem('jb265_first_seen_v1','1');localStorage.setItem('jb265_first_notice_v1','1');localStorage.setItem('jb310_coach_done_v1','1');localStorage.setItem('jb310_coach_n_v1','3');"
        "localStorage.setItem('ai_onboard_done_v1','1');localStorage.setItem('jb342_qr_hint_v1','1');localStorage.setItem('jb_ch3_mock_v1','1');}catch(e){}")

DAY = 86400000

def make_jpg():
    p = os.path.join(SHOTS, '_diary_test.jpg')
    try:
        from PIL import Image
        Image.new('RGB', (96, 96), (120, 160, 200)).save(p, 'JPEG')
    except Exception:
        open(p, 'wb').write(bytes.fromhex('ffd8ffe000104a46494600010100000100010000ffd9'))
    return p
JPG = make_jpg()

# fetch 스텁 — generativelanguage / api.cloudflare / workers.dev 를 가로채 기록
STUB_TMPL = r"""
(() => {
  window.__calls = [];
  window.__consoleKeys = [];
  window.__mode = __MODE__;
  var KEY_AQ = '__KEY_AQ__';
  var oldFetch = window.fetch;
  function gemBody(txt) { return JSON.stringify({candidates:[{content:{parts:[{text:txt}]}}]}); }
  function sseBody(txt) { return 'data: ' + JSON.stringify({candidates:[{content:{parts:[{text:txt}]}}]}) + '\n\n'; }
  var SHOP = JSON.stringify({product:{name:'생수 500ml',brand:'테스트',category:'생수',confidence:0.92,features:['500ml','무라벨']},queries:{ko:'생수 500ml',en:'water 500ml'}});
  var DIARY = JSON.stringify({title:'한강 산책',route:[{time:'10:00',name:'한강공원',orig:'Hangang Park'}],diary:'오늘은 한강을 걸었다.'});
  var COURSE = JSON.stringify({title:'파타야 1일',days:[{day:1,title:'해변',area:'파타야',stops:[{slot:'morning',time:'09:00~10:30',name:'파타야 해변',desc:'산책',tip:'모자'},{slot:'lunch',time:'12:00~13:30',options:[{name:'식당A',menu:'팟타이'}]}]}]});
  var TUTOR = JSON.stringify({say:'Hi! How was your day?',tr:'안녕하세요! 오늘 하루는 어땠어요?',tip:'인사 표현',pron:'hi 강세'});
  var RT = JSON.stringify({translation:'Hello there, nice to meet you.', changed:true});
  window.fetch = function (u, o) {
    var s = String((u && u.url) || u);
    var body = (o && o.body) ? String(o.body) : '';
    var host = ''; try { host = new URL(s).host; } catch (e) {}
    if (/generativelanguage\.googleapis\.com|api\.cloudflare\.com|workers\.dev|june-bee-ai/.test(host)) {
      var hdrs = (o && o.headers) || {};
      var auth = String(hdrs.Authorization || hdrs.authorization || '');
      var rec = { host: host, url: s.split('?')[0], mode: window.__mode, hasKeyInUrl: s.indexOf(KEY_AQ) >= 0, hasKeyInBody: body.indexOf(KEY_AQ) >= 0 || body.indexOf('__KEY_CF__') >= 0 || body.indexOf('__CF_TOKEN__') >= 0, authHasCf: auth.indexOf('__CF_TOKEN__') >= 0 };
      try { var kp = /[?&]key=([^&]+)/.exec(s); rec.keyParam = kp ? decodeURIComponent(kp[1]) : ''; } catch (eK) { rec.keyParam = ''; }
      if (/generativelanguage\.googleapis\.com/.test(host)) {
        window.__calls.push(rec);
        if (window.__mode === '401') return Promise.resolve(new Response(JSON.stringify({error:{message:'API key not valid. Please pass a valid API key.', status:'INVALID_ARGUMENT'}}), {status:401, headers:{'Content-Type':'application/json'}}));
        if (window.__mode === '429') return Promise.resolve(new Response(JSON.stringify({error:{message:'Quota exceeded for quota metric Generate Content API requests per minute', status:'RESOURCE_EXHAUSTED'}}), {status:429, headers:{'Content-Type':'application/json'}}));
        if (window.__mode === 'net') return Promise.reject(new TypeError('Failed to fetch'));
        var txt = '설명입니다.';
        if (body.indexOf('phone-call tutor') >= 0 || body.indexOf('speaking coach') >= 0) txt = TUTOR;
        else if (body.indexOf('travel diary writer') >= 0) txt = DIARY;
        else if (body.indexOf('travel planner') >= 0 || body.indexOf('itinerary') >= 0) txt = COURSE;
        else if (body.indexOf('professional travel translator') >= 0) txt = RT;
        else if (body.indexOf('shopping assistant') >= 0) txt = SHOP;
        var sse = /streamGenerateContent/.test(s);
        return Promise.resolve(new Response(sse ? sseBody(txt) : gemBody(txt), { status: 200, headers: { 'Content-Type': sse ? 'text/event-stream' : 'application/json' } }));
      }
      if (/api\.cloudflare\.com/.test(host)) {
        window.__calls.push(rec);
        if (window.__mode === '401') return Promise.resolve(new Response(JSON.stringify({success:false, errors:[{code:10000, message:'Authentication error'}]}), {status:401, headers:{'Content-Type':'application/json'}}));
        return Promise.resolve(new Response(JSON.stringify({success:true, result:{response:'CF_SECOND'}}), {status:200, headers:{'Content-Type':'application/json'}}));
      }
      /* 공용 워커 */
      window.__calls.push(rec);
      if (true) {
        if (/\/translate\/retranslate/.test(s)) return Promise.resolve(new Response(JSON.stringify({ok:true, pair:'ko>en', source:'안녕', first:'Hello', second:'WORKER_SECOND', changed:true, engine:'worker'}), {status:200, headers:{'Content-Type':'application/json'}}));
        if (/\/shop\/image-search/.test(s)) return Promise.resolve(new Response(JSON.stringify({ok:true, product:{name:'워커상품',brand:'W',category:'생수',confidence:0.8,features:['a']}, queries:{ko:'워커상품',en:'worker item'}, links:[{store:'amazon',label:'아마존',url:'https://www.amazon.com/s?k=worker'}], model:'worker', latencyMs:5}), {status:200, headers:{'Content-Type':'application/json'}}));
        if (/\/errlog/.test(s)) return Promise.resolve(new Response(JSON.stringify({ok:true}), {status:200, headers:{'Content-Type':'application/json'}}));
        var wtxt = 'WORKER_TEXT';
        if (body.indexOf('travel planner') >= 0 || body.indexOf('itinerary') >= 0 || body.indexOf('travel diary writer') >= 0) wtxt = (body.indexOf('travel planner') >= 0 || body.indexOf('itinerary') >= 0) ? COURSE : DIARY;
        else if (body.indexOf('phone-call tutor') >= 0) wtxt = TUTOR;
        else if (body.indexOf('professional travel translator') >= 0) wtxt = RT;
        else if (body.indexOf('shopping assistant') >= 0) wtxt = SHOP;
        return Promise.resolve(new Response(JSON.stringify({ok:true, text:wtxt, answer:wtxt}), {status:200, headers:{'Content-Type':'application/json'}}));
      }
      return Promise.resolve(new Response('{}', {status:200, headers:{'Content-Type':'application/json'}}));
    }
    return oldFetch(u, o);
  };
})()
"""

def stub(mode):
    return (STUB_TMPL.replace('__MODE__', json.dumps(mode))
            .replace('__KEY_AQ__', KEY_AQ).replace('__KEY_CF__', 'cf-token-TEST1234567890')
            .replace('__CF_TOKEN__', 'cf-token'))

with sync_playwright() as p:
    env = dict(os.environ)
    env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    browser = p.chromium.launch(headless=True, env=env, executable_path=EXE if os.path.exists(EXE) else None,
                                args=['--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream', '--allow-file-access-from-files'])

    def fresh(extra=''):
        ctx = browser.new_context(viewport={'width': 390, 'height': 844}, timezone_id='Asia/Seoul')
        ctx.add_init_script(BRIDGE); ctx.add_init_script(INIT + extra)
        def handler(route):
            u = route.request.url
            if u.startswith('file://'): route.continue_(); return
            route.fulfill(status=200, content_type='application/json', body='{}')
        ctx.route('**/*', handler)
        pg = ctx.new_page(); errs = []; logs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:250]))
        pg.goto('file://' + INDEX); pg.wait_for_timeout(4500)
        try:
            logs = pg.evaluate("() => JSON.stringify(window.__consoleLogs || [])")
            logs = json.loads(logs) if isinstance(logs, str) else []
        except Exception:
            logs = []
        return ctx, pg, errs, logs

    def J(pg, js, arg=None):
        r = pg.evaluate(js, arg) if arg is not None else pg.evaluate(js)
        try: return json.loads(r)
        except Exception: return r

    # ============================================================
    print('\n[① 개인 키(AQ. 형식 · 앞뒤 공백) — 5개 AI 기능 전부 Gemini 직접 호출 · 워커 0 · 안내 0 · 설정 문구]')
    # ============================================================
    ctx, pg, errs, logs = fresh("try{localStorage.setItem('gemini_key_v1','  " + KEY_AQ + "  ');localStorage.setItem('june_bee_trial_start_ms',String(Date.now()));}catch(e){}")
    boot = J(pg, """() => JSON.stringify({mod: Array.from(document.querySelectorAll('script[data-v382-mod]')).map(s=>s.getAttribute('data-v382-mod')),
        hasKey: window.jb382Byok.hasKey(), gm: window.jb382Byok.geminiKey(), nudge: window.jb382Byok.nudgeOpen(),
        done: localStorage.getItem('jb382_nudge_done'), firstOpen: window.jb382Byok.firstOpenAt(), len: window.jb382Byok.geminiKey().length})""")
    check('①-1 부팅 — v382-byok.js 로드 · AQ.… 개인 키 앞뒤 공백 trim 후 인식 · 개인 키 등록자는 자동 안내 0 (jb382_nudge_done=1) · pageerror 0',
          boot['mod'] == ['v382-byok.js'] and boot['hasKey'] is True and boot['gm'] == KEY_AQ and boot['nudge'] is False
          and boot['done'] == '1' and errs == [], (boot, errs[:2]))
    pg.evaluate(stub('ok'))
    # 1) AI 튜터
    pg.evaluate("() => { try{ window.jb265.callOpen(); }catch(e){} }"); pg.wait_for_timeout(1000)
    tut = J(pg, "() => JSON.stringify({open: !document.getElementById('v265CallModal').hidden, enabled: window.JB_TUTOR_ENABLED, calls: window.__calls.map(c=>c.host)})")
    check('①-2 AI 튜터 — 개인 키로 바로 열림 · Gemini 직접 호출(1) · 워커 0', tut['open'] and tut['enabled'] is True and tut['calls'].count('generativelanguage.googleapis.com') >= 1 and all('workers' not in h for h in tut['calls']), tut)
    pg.evaluate("() => { try{ window.jb265.callClose(); }catch(e){} }"); pg.wait_for_timeout(200)
    # 2) AI 렌즈 라이브 설명
    pg.evaluate("() => { var b=document.getElementById('aiLiveBtn'); if(b) b.click(); }"); pg.wait_for_timeout(1300)
    vw = pg.evaluate("() => { var v=document.getElementById('liveFullVideo'); return (v&&v.videoWidth)||0; }")
    pg.evaluate("() => { var b=document.getElementById('liveFullExplainBtn'); if(b) b.click(); }"); pg.wait_for_timeout(1800)
    lens = J(pg, "() => JSON.stringify({txt: (document.getElementById('liveFullText')||{}).textContent||'', calls: window.__calls.map(c=>c.host)})")
    check('①-3 AI 렌즈 설명 — 카메라 열림 · 「이 화면 설명」 → Gemini 비전 직접 호출 · 워커 0',
          vw > 0 and lens['txt'] == '설명입니다.' and 'generativelanguage.googleapis.com' in lens['calls'] and all('workers' not in h for h in lens['calls']), (vw, lens))
    pg.screenshot(path=os.path.join(SHOTS, 'v382_lens_byok.png'))
    pg.evaluate("() => { try{ document.getElementById('liveFullCloseBtn').click(); }catch(e){} }"); pg.wait_for_timeout(300)
    # 3) AI 렌즈 제품 찾기 (BYOK)
    shop = J(pg, """(async () => { var r = await window.jb374Lens.imageSearch('data:image/jpeg;base64,/9j/4AAQSkZJRg==');
        return JSON.stringify({ok:r.ok, name:r.product&&r.product.name, links:(r.links||[]).length, byok:r.byok, url0:(r.links||[])[0]?r.links[0].url:'', calls: window.__calls.map(c=>c.host)}); })()""")
    check('①-4 AI 렌즈 제품 찾기 — Gemini 비전 직접 호출 · 상품명·몰 링크 생성(제휴) · 워커 0',
          shop['ok'] and shop['name'] == '생수 500ml' and shop['links'] >= 2 and shop['byok'] is True and 'generativelanguage.googleapis.com' in shop['calls'] and all('workers' not in h for h in shop['calls']), shop)
    # 4) 다시 번역
    rt = J(pg, """(async () => { var r = await window.jb374Lens.retranslate('안녕하세요', {from:'ko', to:'en', firstOut:'Hello'}); return JSON.stringify(r); })()""")
    check('①-5 다시 번역 — Gemini 직접 호출 · second/changed/engine=byok 반환',
          rt['ok'] and rt['second'] == 'Hello there, nice to meet you.' and rt['changed'] is True and rt['engine'] == 'byok' and rt['byok'] is True, rt)
    # 5) AI 일기
    pg.evaluate("() => { try{ window.jb265.diaryOpen(); }catch(e){} }"); pg.wait_for_timeout(500)
    pg.set_input_files('#v265DiaryInput', JPG); pg.wait_for_timeout(2500)
    diary = J(pg, "() => JSON.stringify({title:(document.getElementById('v265DiaryDayTitle')||{}).textContent||'', body:(document.getElementById('v265DiaryBody')||{}).textContent.slice(0,40)||'', err:(document.getElementById('v265DiaryErr')||{}).textContent||''})")
    check('①-6 AI 일기 — 사진 → Gemini 비전 직접 호출 · 날짜별 일기 생성',
          diary['title'] == '한강 산책' and diary['body'].startswith('오늘은 한강을 걸었다') and diary['err'] == '', diary)
    pg.evaluate("() => { try{ window.jb265.diaryClose(); }catch(e){} }"); pg.wait_for_timeout(200)
    # 6) AI 코스
    pg.evaluate("() => { try{ window.jb215.toolOpen('course'); }catch(e){} }"); pg.wait_for_timeout(600)
    pg.evaluate("() => { var i=document.getElementById('v229CourseIn'); if(i) i.value='파타야 1일 코스'; }")
    pg.evaluate("() => { try{ window.jb215.v229.courseGo(false); }catch(e){} }"); pg.wait_for_timeout(3000)
    course = J(pg, "() => JSON.stringify({busy: window.jb215.v229.courseBusy(), has: !!(window.jb215.v229.courseData() && window.jb215.v229.courseData().days), title: (window.jb215.v229.courseData()||{}).title||''})")
    check('①-7 AI 코스 — Gemini 직접 호출(google_search 그라운딩) · 코스 JSON 파싱·저장',
          course['busy'] is False and course['has'] is True and course['title'] == '파타야 1일', course)
    allc = J(pg, "() => JSON.stringify(window.__calls)")
    hosts = [c['host'] for c in allc]
    workers_ai = [c for c in allc if 'workers' in c['host']]
    gem_calls = [c for c in allc if c['host'] == 'generativelanguage.googleapis.com']
    check('①-8 개인 키 등록 시 5개 AI 기능 전부 Gemini 직접 호출(≥6회) · 우리 워커(AI) 호출 0건',
          len(gem_calls) >= 6 and len(workers_ai) == 0, (len(gem_calls), hosts))
    logs_now = J(pg, "() => JSON.stringify(window.__consoleLogs || [])")
    check('①-9 직접 호출 키 — 앞뒤 공백 없는 키(AQ.…)를 그대로 사용 · 요청 본문·워커 호출에 키 없음 · 콘솔 로그에 키 누출 0',
          all(c['keyParam'] == KEY_AQ for c in gem_calls) and all(not c['hasKeyInBody'] for c in allc)
          and not any(KEY_AQ in str(l) for l in logs_now), (logs_now or [])[:3])
    # ⑦ 설정 UI 안내 문구
    pg.evaluate("() => { try{ window.aiConnectOpen(false); }catch(e){} }"); pg.wait_for_timeout(1500)
    note = J(pg, "() => JSON.stringify({has: !!document.getElementById('v382ByokNote'), tx:(document.querySelector('#v382ByokNote .v382nTx')||{}).textContent||'', btn:(document.getElementById('v382ByokGuideBtn')||{}).textContent||'', modal: !document.getElementById('aiConnectModal').hidden})")
    check('①-10 설정 AI 연결 화면 안내 문구 보강 — #v382ByokNote · "키를 등록하면 AI 튜터 · AI 렌즈 · 다시 번역 · AI 일기 · AI 코스가 모두 내 키로 먼저 실행돼요" · [Gemini 키 발급]',
          note['has'] and note['tx'] == '키를 등록하면 AI 튜터 · AI 렌즈 · 다시 번역 · AI 일기 · AI 코스가 모두 내 키로 먼저 실행돼요' and note['btn'] == 'Gemini 키 발급', note)
    pg.screenshot(path=os.path.join(SHOTS, 'v382_ai_connect_note.png'))
    # 키 추출 — AQ. 형식·AIza 형식 모두 통과
    kx = J(pg, """() => { try{ return JSON.stringify({aq: window.jb265.keyExtract('내 무료 키: AQ.Ab8RN6TESTKEY1234567890 입니다'), aiza: window.jb265.keyExtract('AIzaSyTESTKEY12345678901234')}); }catch(e){ return JSON.stringify({err:String(e)}); } }""")
    check('①-11 키 형식 제한 없음 — 클립보드 키 추출이 AQ.… 와 AIza… 둘 다 통과 (접두사 제한 0)',
          kx.get('aq') == 'AQ.Ab8RN6TESTKEY1234567890' and kx.get('aiza') == 'AIzaSyTESTKEY12345678901234', kx)
    check('①-12 ① 라이브 pageerror 0', errs == [], errs[:3])
    ctx.close()

    # ============================================================
    print('\n[② 개인 키 없음 · 무료 1~3일차 — 4개 체험 허용(워커) · AI 튜터만 즉시 잠금 · 자동 안내 하루 1번]')
    # ============================================================
    now_ms = int(time.time() * 1000)
    ctx, pg, errs, logs = fresh("try{localStorage.setItem('jb318_tier','free');localStorage.setItem('jb382_first_open_at',String(" + str(now_ms) + "));localStorage.setItem('june_bee_trial_start_ms',String(" + str(now_ms) + "));}catch(e){}")
    nd = J(pg, """() => JSON.stringify({open: window.jb382Byok.nudgeOpen(), title:(document.querySelector('#v382NudgeModal .v382Title')||{}).textContent||'',
        body:(document.querySelector('#v382NudgeModal .v382Desc')||{}).textContent||'', btns:Array.from(document.querySelectorAll('#v382NudgeModal .v382Btns button')).map(b=>b.textContent),
        stage: window.jb382Byok.stage(), tier: window.jb382Byok.tier(), cnt: localStorage.getItem('jb382_nudge_count'), day: localStorage.getItem('jb382_nudge_day')})""")
    check('②-1 앱 열기 → 1~3일차 자동 안내 1회 표시 — 제목 "무료 AI 체험 중이에요 (D-3)" · 첫 줄 정확 · [나중에 보기]/[무료 키 연결하기] · 카운트 1',
          nd['open'] and nd['title'] == '무료 AI 체험 중이에요 (D-3)'
          and nd['body'].split('\n')[0] == '지금은 AI 렌즈·다시 번역·AI 일기·AI 코스를 체험으로 쓰고 계세요.'
          and nd['btns'] == ['나중에 보기', '무료 키 연결하기'] and nd['stage'] == 1 and nd['cnt'] == '1' and nd['tier'] == 'free', nd)
    pg.screenshot(path=os.path.join(SHOTS, 'v382_nudge_stage1.png'))
    same = J(pg, """() => { window.jb382Byok.closeNudgeModal(); var again = window.jb382Byok.maybeNudge('test_same_day'); return JSON.stringify({again: again, open: window.jb382Byok.nudgeOpen(), cnt: localStorage.getItem('jb382_nudge_count')}); }""")
    check('②-2 같은 날 두 번째 안내는 없음 (하루 1번) — maybeNudge false · 카운트 그대로 1', same['again'] is False and same['open'] is False and same['cnt'] == '1', same)
    dl = J(pg, """() => { var f = Number(localStorage.getItem('jb382_first_open_at')); var out = {};
        function t(offset, label) { try{ localStorage.setItem('jb382_nudge_day','2000-01-01'); localStorage.setItem('jb382_nudge_count','0'); localStorage.removeItem('jb382_nudge_last_at'); }catch(e){}
          var r = window.jb382Byok.maybeNudge('t', f + offset); out[label] = {shown: r, title:(document.querySelector('#v382NudgeModal .v382Title')||{}).textContent||''}; window.jb382Byok.closeNudgeModal(); }
        t(1*86400000 + 3600000, 'd2'); t(2*86400000 + 3600000, 'd1'); return JSON.stringify(out); }""")
    check('②-3 남은 일수 표시 — 2일차 D-2 · 3일차 D-1',
          dl['d2']['shown'] and dl['d2']['title'] == '무료 AI 체험 중이에요 (D-2)' and dl['d1']['shown'] and dl['d1']['title'] == '무료 AI 체험 중이에요 (D-1)', dl)
    pg.evaluate(stub('workerok'))
    # AI 튜터 — 무료 1일차부터 즉시 잠금 (v379 고정 팝업)
    pg.evaluate("() => { try{ localStorage.setItem('jb382_nudge_done','1'); }catch(e){} var b=document.getElementById('v265CallBtn'); if(b) b.click(); }"); pg.wait_for_timeout(400)
    tu = J(pg, """() => JSON.stringify({allowed: window.jb379Tutor.allowed(), open: window.jb379Tutor.modalOpen(),
        title: (document.querySelector('#v379TutorModal .v379ttTitle')||{}).textContent||'', close:(document.querySelector('#v379TutorModal .v379ttClose')||{}).textContent||'',
        api:(document.querySelector('#v379TutorModal .v379ttApi')||{}).textContent||'',
        callModal: !(document.getElementById('v265CallModal')||{}).hidden, calls: window.__calls.length})""")
    check('②-4 AI 튜터 — 무료 1일차부터 즉시 잠금(체험 없음) · "개인 API 설정이 필요해요" 고정 팝업 · [닫기]/[무료 키 연결하기] · AI 호출 0',
          tu['allowed'] is False and tu['open'] and tu['title'] == '개인 API 설정이 필요해요' and tu['close'] == '닫기' and tu['api'] == '무료 키 연결하기'
          and tu['callModal'] is False and tu['calls'] == 0, tu)
    pg.evaluate("() => { var b=document.querySelector('#v379TutorModal .v379ttClose'); if(b) b.click(); }"); pg.wait_for_timeout(150)
    # 나머지 4개 — 워커 경로
    rt = J(pg, """(async () => { var r = await window.jb374Lens.retranslate('안녕', {from:'ko', to:'en', firstOut:'Hello'}); return JSON.stringify(r); })()""")
    check('②-5 다시 번역(1~3일차) — 개인 키 없으면 기존 공용 워커 /translate/retranslate 경로', rt['ok'] and rt['second'] == 'WORKER_SECOND', rt)
    pg.evaluate("() => { try{ window.jb265.diaryOpen(); }catch(e){} }"); pg.wait_for_timeout(400)
    pg.set_input_files('#v265DiaryInput', JPG); pg.wait_for_timeout(2300)
    diary = J(pg, "() => JSON.stringify({body:(document.getElementById('v265DiaryBody')||{}).textContent.slice(0,40)||''})")
    check('②-6 AI 일기(1~3일차) — 공용 워커 경로 · 일기 표시', diary['body'].startswith('WORKER_TEXT') or '오늘은 한강' in diary['body'], diary)
    pg.evaluate("() => { try{ window.jb265.diaryClose(); }catch(e){} }"); pg.wait_for_timeout(200)
    pg.evaluate("() => { try{ window.jb215.toolOpen('course'); }catch(e){} }"); pg.wait_for_timeout(500)
    pg.evaluate("() => { var i=document.getElementById('v229CourseIn'); if(i) i.value='파타야 1일 코스'; window.jb215.v229.courseGo(false); }"); pg.wait_for_timeout(2500)
    course = J(pg, "() => JSON.stringify({busy: window.jb215.v229.courseBusy(), has: !!(window.jb215.v229.courseData() && window.jb215.v229.courseData().days)})")
    check('②-7 AI 코스(1~3일차) — 공용 워커 경로 · 코스 생성', course['busy'] is False and course['has'] is True, course)
    pg.evaluate("() => { try{ window.jb215.toolClose(); }catch(e){} }"); pg.wait_for_timeout(200)
    shop = J(pg, """(async () => { var r = await window.jb374Lens.imageSearch('data:image/jpeg;base64,/9j/4AAQSkZJRg=='); return JSON.stringify({ok:r.ok, name:r.product&&r.product.name}); })()""")
    check('②-8 AI 렌즈 제품 찾기(1~3일차) — 개인 키 없으면 기존 워커 /shop/image-search', shop['ok'] and shop['name'] == '워커상품', shop)
    pg.evaluate("() => { var b=document.getElementById('aiLiveBtn'); if(b) b.click(); }"); pg.wait_for_timeout(1200)
    pg.evaluate("() => { var b=document.getElementById('liveFullExplainBtn'); if(b) b.click(); }"); pg.wait_for_timeout(1500)
    lex = J(pg, "() => JSON.stringify({txt:(document.getElementById('liveFullText')||{}).textContent||''})")
    pg.evaluate("() => { try{ document.getElementById('liveFullCloseBtn').click(); }catch(e){} }"); pg.wait_for_timeout(200)
    allc = J(pg, "() => JSON.stringify(window.__calls)")
    wc = [c for c in allc if 'workers' in c['host']]
    gc = [c for c in allc if c['host'] == 'generativelanguage.googleapis.com']
    check('②-9 1~3일차 4개 기능 모두 공용 워커 사용(≥5회) · Gemini 직접 호출 0 · AI 렌즈 설명도 워커',
          len(wc) >= 5 and len(gc) == 0 and lex['txt'].startswith('WORKER_TEXT'), (len(wc), len(gc), lex))
    check('②-10 ② 라이브 pageerror 0', errs == [], errs[:3])
    ctx.close()

    # ============================================================
    print('\n[③ 개인 키 없음 · 무료 4~6일차 — AI 렌즈만 공용 유지 · 나머지 4개 잠금 팝업 · 자동 안내 하루 2번(4시간)]')
    # ============================================================
    t0 = int(time.time() * 1000) - 4 * DAY
    ctx, pg, errs, logs = fresh("try{localStorage.setItem('jb318_tier','free');localStorage.setItem('jb382_first_open_at',String(" + str(t0) + "));localStorage.setItem('june_bee_trial_start_ms',String(" + str(t0) + "));}catch(e){}")
    nd = J(pg, """() => JSON.stringify({open: window.jb382Byok.nudgeOpen(), title:(document.querySelector('#v382NudgeModal .v382Title')||{}).textContent||'',
        body:(document.querySelector('#v382NudgeModal .v382Desc')||{}).textContent||'', btns:Array.from(document.querySelectorAll('#v382NudgeModal .v382Btns button')).map(b=>b.textContent),
        stage: window.jb382Byok.stage(), cnt: localStorage.getItem('jb382_nudge_count'),
        locks: ['lens','retranslate','diary','course','tutor'].map(function(f){ return window.jb382Byok.lockedFor(f); })})""")
    check('③-1 4~6일차 앱 열기 → 자동 안내(2번 유형) — 제목 "3일 체험이 끝났어요" · 본문 3줄 정확 · [닫기]/[1분 만에 무료 연결] · 카운트 1',
          nd['open'] and nd['title'] == '3일 체험이 끝났어요'
          and nd['body'].split('\n')[0] == 'AI 렌즈는 6일차까지 계속 쓸 수 있어요.'
          and nd['body'].split('\n')[1] == '다시 번역 · AI 일기 · AI 코스 · AI 튜터를 계속 쓰려면 무료 구글 키를 연결해 주세요.'
          and nd['body'].split('\n')[2] == '결제 없이 평생 무료로 쓸 수 있고, 1분이면 끝나요.'
          and nd['btns'] == ['닫기', '1분 만에 무료 연결'] and nd['stage'] == 2 and nd['cnt'] == '1', nd)
    pg.screenshot(path=os.path.join(SHOTS, 'v382_nudge_stage2.png'))
    gap = J(pg, """() => { var now = Date.now(); var out = {}; window.jb382Byok.closeNudgeModal();
        out.gap1h = window.jb382Byok.maybeNudge('t', now + 3600 * 1000);
        out.gap4h = window.jb382Byok.maybeNudge('t', now + 4 * 3600 * 1000 + 1000);
        out.cnt2 = localStorage.getItem('jb382_nudge_count'); window.jb382Byok.closeNudgeModal();
        out.limit = window.jb382Byok.maybeNudge('t', now + 9 * 3600 * 1000);
        out.cnt3 = localStorage.getItem('jb382_nudge_count');
        return JSON.stringify(out); }""")
    check('③-2 4일차 이후 자동 안내 — 4시간 전엔 안 뜸 · 4시간 뒤 두 번째 표시 · 하루 2번 넘으면 안 뜸',
          gap['gap1h'] is False and gap['gap4h'] is True and gap['cnt2'] == '2' and gap['limit'] is False and gap['cnt3'] == '2', gap)
    check('③-3 잠금 판정 — 4~6일차: AI 렌즈만 허용(잠금 아님) · 다시 번역·AI 일기·AI 코스·AI 튜터 잠금',
          nd['locks'] == [False, True, True, True, True], nd['locks'])
    pg.evaluate("() => { try{ localStorage.setItem('jb382_nudge_done','1'); }catch(e){} }")
    pg.evaluate(stub('workerok'))
    # 잠금 팝업 — 다시 번역
    pg.evaluate("() => { var inp=document.getElementById('input'); if(inp) inp.value='안녕'; var out=document.getElementById('out'); if(out) out.textContent='Hello'; var b=document.getElementById('v374RetryBtn'); if(b) b.click(); }"); pg.wait_for_timeout(400)
    m1 = J(pg, """() => JSON.stringify({open: window.jb382Byok.modalOpen(), title:(document.querySelector('#v382ByokModal .v382Title')||{}).textContent||'',
        desc:(document.querySelector('#v382ByokModal .v382Desc')||{}).textContent||'', btns:Array.from(document.querySelectorAll('#v382ByokModal .v382Btns button')).map(b=>b.textContent), calls: window.__calls.length})""")
    check('③-4 다시 번역 버튼 탭(4~6일차) — 고정 팝업 "개인 API 설정이 필요해요" · 안내 · [닫기]/[무료 키 연결하기] · 워커 호출 0',
          m1['open'] and m1['title'] == '개인 API 설정이 필요해요' and m1['desc'] == '다시 번역을 쓰려면 개인 Gemini API 키를 연결해 주세요.'
          and m1['btns'] == ['닫기', '무료 키 연결하기'] and m1['calls'] == 0, m1)
    pg.screenshot(path=os.path.join(SHOTS, 'v382_lock_popup_stage2.png'))
    pg.evaluate("() => { var b=document.querySelector('#v382ByokModal .v382Close'); if(b) b.click(); }"); pg.wait_for_timeout(150)
    # 잠금 팝업 — AI 일기 (일기 타일 탭)
    pg.evaluate("() => { var b=document.getElementById('v265DiaryBtn'); if(b) b.click(); }"); pg.wait_for_timeout(350)
    m2 = J(pg, "() => JSON.stringify({open: window.jb382Byok.modalOpen(), desc:(document.querySelector('#v382ByokModal .v382Desc')||{}).textContent||'', diaryOpen: !(document.getElementById('v265DiaryModal')||{}).hidden})")
    check('③-5 AI 일기 탭(4~6일차) — 일기 화면 안 열리고 고정 팝업 · "AI 일기를 쓰려면 개인 Gemini API 키를 연결해 주세요."',
          m2['open'] and m2['desc'] == 'AI 일기를 쓰려면 개인 Gemini API 키를 연결해 주세요.' and m2['diaryOpen'] is False, m2)
    pg.evaluate("() => { var b=document.querySelector('#v382ByokModal .v382Close'); if(b) b.click(); }"); pg.wait_for_timeout(150)
    # 잠금 팝업 — AI 코스 (courseGo)
    pg.evaluate("() => { try{ window.jb215.toolOpen('course'); }catch(e){} }"); pg.wait_for_timeout(400)
    cg = J(pg, "() => { var i=document.getElementById('v229CourseIn'); if(i) i.value='파타야'; var r=window.jb215.v229.courseGo(false); return JSON.stringify({ret:r, open: window.jb382Byok.modalOpen(), desc:(document.querySelector('#v382ByokModal .v382Desc')||{}).textContent||'', busy: window.jb215.v229.courseBusy(), calls: window.__calls.length}); }")
    check('③-6 AI 코스(4~6일차) — 실행 차단 + 고정 팝업 · "AI 코스를 쓰려면 개인 Gemini API 키를 연결해 주세요." · 워커 0',
          cg['ret'] is False and cg['open'] and cg['desc'] == 'AI 코스를 쓰려면 개인 Gemini API 키를 연결해 주세요.' and cg['busy'] is False and cg['calls'] == 0, cg)
    pg.evaluate("() => { var b=document.querySelector('#v382ByokModal .v382Close'); if(b) b.click(); try{ window.jb215.toolClose(); }catch(e){} }"); pg.wait_for_timeout(200)
    # AI 일기 · 다시 번역 직접 API 호출도 잠금
    dlock = J(pg, """(async () => { var r = await window.jb374Lens.retranslate('안녕', {from:'ko',to:'en'}); return JSON.stringify(r); })()""")
    check('③-7 다시 번역 API 직접 호출도 잠금 — {ok:false, error:"byok_locked"} · 워커 호출 0',
          dlock['ok'] is False and dlock['error'] == 'byok_locked' and len(J(pg, "() => JSON.stringify(window.__calls)")) == 0, dlock)
    # AI 렌즈 — 4~6일차 공용 유지
    shop = J(pg, """(async () => { var r = await window.jb374Lens.imageSearch('data:image/jpeg;base64,/9j/4AAQSkZJRg=='); return JSON.stringify({ok:r.ok, name:r.product&&r.product.name}); })()""")
    check('③-8 AI 렌즈 제품 찾기(4~6일차) — 무료여도 계속 허용 · 기존 공용 워커 /shop/image-search 사용',
          shop['ok'] and shop['name'] == '워커상품', shop)
    pg.evaluate("() => { var b=document.getElementById('aiLiveBtn'); if(b) b.click(); }"); pg.wait_for_timeout(1200)
    lopen = pg.evaluate("() => !document.getElementById('liveFullModal').hidden && document.getElementById('liveFullVideo').videoWidth > 0")
    pg.evaluate("() => { var b=document.getElementById('liveFullExplainBtn'); if(b) b.click(); }"); pg.wait_for_timeout(1600)
    ltxt = pg.evaluate("() => (document.getElementById('liveFullText')||{}).textContent||''")
    pg.evaluate("() => { try{ document.getElementById('liveFullCloseBtn').click(); }catch(e){} }"); pg.wait_for_timeout(200)
    allc = J(pg, "() => JSON.stringify(window.__calls)")
    wc = [c for c in allc if 'workers' in c['host']]
    check('③-9 AI 렌즈 라이브 설명(4~6일차) — 카메라·설명 계속 허용 · 공용 워커가 대신 처리(잠금 팝업 없음)',
          lopen and ltxt.startswith('WORKER_TEXT') and len(wc) >= 2 and all('generativelanguage' not in c['host'] for c in allc), (lopen, ltxt, len(wc)))
    check('③-10 ③ 라이브 pageerror 0', errs == [], errs[:3])
    ctx.close()

    # ============================================================
    print('\n[④ 개인 키 없음 · 무료 7일차 이후 — AI 렌즈 포함 5개 전부 잠금 · 자동 안내 2번(유형 3)]')
    # ============================================================
    t0 = int(time.time() * 1000) - 7 * DAY
    ctx, pg, errs, logs = fresh("try{localStorage.setItem('jb318_tier','free');localStorage.setItem('jb382_first_open_at',String(" + str(t0) + "));localStorage.setItem('june_bee_trial_start_ms',String(" + str(t0) + "));}catch(e){}")
    nd = J(pg, """() => JSON.stringify({open: window.jb382Byok.nudgeOpen(), title:(document.querySelector('#v382NudgeModal .v382Title')||{}).textContent||'',
        body:(document.querySelector('#v382NudgeModal .v382Desc')||{}).textContent||'', btns:Array.from(document.querySelectorAll('#v382NudgeModal .v382Btns button')).map(b=>b.textContent),
        stage: window.jb382Byok.stage(), locks: ['lens','retranslate','diary','course','tutor'].map(function(f){ return window.jb382Byok.lockedFor(f); })})""")
    check('④-1 7일차 이후 앱 열기 → 자동 안내(3번 유형) — 제목 "무료 체험 기간이 모두 끝났어요" · 본문 2줄 정확 · [닫기]/[무료 키 연결하기]',
          nd['open'] and nd['title'] == '무료 체험 기간이 모두 끝났어요'
          and nd['body'].split('\n')[0] == 'AI 렌즈를 포함한 AI 기능을 계속 쓰려면 내 구글 무료 키를 한 번 연결해 주세요.'
          and nd['body'].split('\n')[1] == '카드 등록 없이 0원으로 바로 열리고, 일반 무료 번역기·여행 도구는 키 없이도 그대로 쓸 수 있어요.'
          and nd['btns'] == ['닫기', '무료 키 연결하기'] and nd['stage'] == 3, nd)
    pg.screenshot(path=os.path.join(SHOTS, 'v382_nudge_stage3.png'))
    check('④-2 7일차 이후 잠금 판정 — AI 렌즈 포함 5개 전부 잠금', nd['locks'] == [True, True, True, True, True], nd['locks'])
    pg.evaluate("() => { window.jb382Byok.closeNudgeModal(); localStorage.setItem('jb382_nudge_done','1'); }")
    pg.evaluate(stub('workerok'))
    pg.evaluate("() => { var b=document.getElementById('aiLiveBtn'); if(b) b.click(); }"); pg.wait_for_timeout(500)
    lm = J(pg, """() => JSON.stringify({modal: window.jb382Byok.modalOpen(), desc:(document.querySelector('#v382ByokModal .v382Desc')||{}).textContent||'',
        live: !(document.getElementById('liveFullModal')||{}).hidden, calls: window.__calls.length})""")
    check('④-3 AI 렌즈 탭(7일차 이후) — 카메라 안 열리고 고정 팝업 · "AI 렌즈를 쓰려면 개인 Gemini API 키를 연결해 주세요." · 워커 0',
          lm['modal'] and lm['desc'] == 'AI 렌즈를 쓰려면 개인 Gemini API 키를 연결해 주세요.' and lm['live'] is False and lm['calls'] == 0, lm)
    pg.evaluate("() => { var b=document.querySelector('#v382ByokModal .v382Close'); if(b) b.click(); }"); pg.wait_for_timeout(150)
    sh = J(pg, """(async () => { var r = await window.jb374Lens.imageSearch('data:image/jpeg;base64,/9j/4AAQSkZJRg=='); return JSON.stringify(r); })()""")
    check('④-4 AI 렌즈 제품 찾기 API(7일차 이후) — {ok:false, error:"byok_locked"} · 워커 호출 0',
          sh['ok'] is False and sh['error'] == 'byok_locked' and len(J(pg, "() => JSON.stringify(window.__calls)")) == 0, sh)
    dl = J(pg, """(async () => { var r = await window.jb374Lens.retranslate('안녕', {from:'ko',to:'en'}); return JSON.stringify(r); })()""")
    check('④-5 다시 번역 API(7일차 이후) — 잠금(byok_locked) · 워커 0', dl['ok'] is False and dl['error'] == 'byok_locked' and len(J(pg, "() => JSON.stringify(window.__calls)")) == 0, dl)
    check('④-6 ④ 라이브 pageerror 0', errs == [], errs[:3])
    ctx.close()

    # ============================================================
    print('\n[⑤ PRO·프리미엄(개인 키 없음) — 공용 워커 유지 · AI 튜터만 기존 3일 체험 후 잠금 · 자동 안내 없음]')
    # ============================================================
    t0 = int(time.time() * 1000) - 5 * DAY
    ctx, pg, errs, logs = fresh("try{localStorage.setItem('jb318_tier','pro');localStorage.setItem('jb382_first_open_at',String(" + str(t0) + "));localStorage.setItem('june_bee_trial_start_ms',String(" + str(t0) + "));}catch(e){}")
    pd = J(pg, """() => JSON.stringify({nudge: window.jb382Byok.nudgeOpen(), can: window.jb382Byok.canNudge(), tier: window.jb382Byok.tier(),
        locks: ['lens','retranslate','diary','course','tutor'].map(function(f){ return window.jb382Byok.lockedFor(f); })})""")
    check('⑤-1 PRO(5일차) — v382 잠금 없음 · 자동 안내 없음(유료) · 3일 지난 뒤에도 공용 워커 허용',
          pd['nudge'] is False and pd['can']['ok'] is False and pd['can']['reason'] == 'paid' and pd['locks'] == [False, False, False, False, False], pd)
    pg.evaluate(stub('workerok'))
    pg.evaluate("() => { try{ localStorage.setItem('jb382_nudge_done','1'); }catch(e){} }")
    rt = J(pg, """(async () => { var r = await window.jb374Lens.retranslate('안녕', {from:'ko', to:'en'}); return JSON.stringify(r); })()""")
    pg.evaluate("() => { try{ window.jb265.diaryOpen(); }catch(e){} }"); pg.wait_for_timeout(400)
    pg.set_input_files('#v265DiaryInput', JPG); pg.wait_for_timeout(2300)
    dbody = pg.evaluate("() => (document.getElementById('v265DiaryBody')||{}).textContent.slice(0,40)||''")
    pg.evaluate("() => { try{ window.jb265.diaryClose(); }catch(e){} }"); pg.wait_for_timeout(200)
    pg.evaluate("() => { try{ window.jb215.toolOpen('course'); }catch(e){} }"); pg.wait_for_timeout(400)
    pg.evaluate("() => { var i=document.getElementById('v229CourseIn'); if(i) i.value='파타야'; window.jb215.v229.courseGo(false); }"); pg.wait_for_timeout(2500)
    c2 = J(pg, "() => JSON.stringify({has: !!(window.jb215.v229.courseData() && window.jb215.v229.courseData().days)})")
    pg.evaluate("() => { try{ window.jb215.toolClose(); }catch(e){} }"); pg.wait_for_timeout(200)
    sh = J(pg, """(async () => { var r = await window.jb374Lens.imageSearch('data:image/jpeg;base64,/9j/4AAQSkZJRg=='); return JSON.stringify({ok:r.ok, name:r.product&&r.product.name}); })()""")
    tr = J(pg, """() => { var now = Date.now(); localStorage.setItem('jb379_tutor_first_v1', String(now - 1*86400000)); var a = window.jb379Tutor.allowed(now);
        localStorage.setItem('jb379_tutor_first_v1', String(now - 3*86400000)); var b = window.jb379Tutor.allowed(now);
        try{ window.v318.setTier('premium'); var c = window.jb382Byok.lockedFor('lens') === false && window.jb382Byok.lockedFor('retranslate') === false; }catch(e){ c = false; }
        return JSON.stringify({day1: a, day3: b, premOpen: c}); }""")
    allc = J(pg, "() => JSON.stringify(window.__calls)")
    wc = [c for c in allc if 'workers' in c['host']]
    check('⑤-2 PRO(공용 유지) — 다시 번역·AI 일기·AI 코스·AI 렌즈 모두 공용 워커로 동작 (3일 지나도 잠금 없음)',
          rt['ok'] and rt['second'] == 'WORKER_SECOND' and (dbody.startswith('WORKER_TEXT') or '오늘은 한강' in dbody) and c2['has'] and sh['ok'] and sh['name'] == '워커상품' and len(wc) >= 3, (rt, dbody, c2, sh, len(wc)))
    check('⑤-3 AI 튜터만 기존 v379 정책 — PRO 1일차 허용 · 3일 경과 차단 · 프리미엄도 v382 잠금 없음',
          tr['day1'] is True and tr['day3'] is False and tr['premOpen'] is True, tr)
    check('⑤-4 ⑤ 라이브 pageerror 0', errs == [], errs[:3])
    ctx.close()

    # ============================================================
    print('\n[⑥ 개인 키 오류 401/429/네트워크 — 조용한 공용 폴백 0 · 안내 토스트+팝업 · [공용 AI로 시도]는 직접 고를 때만]')
    # ============================================================
    for mode, lab in [('401', '401 키 오류'), ('429', '429 한도 초과'), ('net', '네트워크 오류')]:
        ctx, pg, errs, logs = fresh("try{localStorage.setItem('gemini_key_v1','" + KEY_AQ + "');localStorage.setItem('june_bee_trial_start_ms',String(Date.now()));}catch(e){}")
        pg.evaluate(stub(mode))
        rt = J(pg, """(async () => { var r = await window.jb374Lens.retranslate('안녕', {from:'ko', to:'en', firstOut:'Hello'}); return JSON.stringify(r); })()""")
        em = J(pg, """() => JSON.stringify({open: window.jb382Byok.errModalOpen(), title:(document.querySelector('#v382ErrModal .v382Title')||{}).textContent||'',
            body:(document.querySelector('#v382ErrModal .v382Desc')||{}).textContent||'', btns:Array.from(document.querySelectorAll('#v382ErrModal .v382Btns button')).map(b=>b.textContent),
            toast:(document.getElementById('toast')||{}).textContent||'', modalText:(document.getElementById('v382ErrModal')||{}).textContent||'',
            calls: window.__calls.map(function(c){ return c.host; })})""")
        ok = (rt['ok'] is False and em['open'] and em['title'] == '개인 API 키 오류 또는 한도 초과 — 설정에서 확인해 주세요'
              and em['toast'] == '개인 API 키 오류 또는 한도 초과 — 설정에서 확인해 주세요'
              and em['btns'] == ['닫기', '공용 AI로 시도']
              and all('workers' not in h for h in em['calls']) and len(em['calls']) >= 1
              and KEY_AQ not in em['modalText'] and not any(KEY_AQ in str(l) for l in J(pg, "() => JSON.stringify(window.__consoleLogs || [])")))
        check('⑥-' + mode + ' ' + lab + ' — 공용 워커 자동 폴백 0 · 안내 토스트+팝업 · [닫기]/[공용 AI로 시도] · 키 누출 0',
              ok, (rt, em['title'], em['toast'], em['btns'], em['calls']))
        if mode == '429':
            pg.screenshot(path=os.path.join(SHOTS, 'v382_byok_error_modal.png'))
            # [공용 AI로 시도] — 사용자가 직접 누를 때만 워커로
            pg.evaluate("() => { var b=document.querySelector('#v382ErrModal .v382Api'); if(b) b.click(); }"); pg.wait_for_timeout(150)
            al = J(pg, "() => JSON.stringify({active: window.jb382Byok.allowWorkerActive(), open: window.jb382Byok.errModalOpen()})")
            pg.evaluate("() => { window.__calls = []; }")
            rt2 = J(pg, """(async () => { var r = await window.jb374Lens.retranslate('안녕', {from:'ko', to:'en', firstOut:'Hello'}); return JSON.stringify(r); })()""")
            c2 = J(pg, "() => JSON.stringify(window.__calls)")
            check('⑥-429b [공용 AI로 시도] → 공용 허용 플래그 · 다시 번역은 공용 워커로 1회 성공(워커 /translate/retranslate) · Gemini 재호출 0',
                  al['active'] is True and al['open'] is False and rt2['ok'] and rt2['second'] == 'WORKER_SECOND'
                  and any('/translate/retranslate' in c['url'] or 'workers' in c['host'] for c in c2)
                  and all(c['host'] != 'generativelanguage.googleapis.com' for c in c2), (al, rt2, c2))
        ctx.close()

    # ============================================================
    print('\n[⑦ Cloudflare 개인 키 — api.cloudflare.com 직접 · Gemini 0 · 워커 0 · 튜터 키 인정]')
    # ============================================================
    ctx, pg, errs, logs = fresh("try{localStorage.setItem('ai_key_cloudflare','" + KEY_CF + "');localStorage.setItem('ai_cf_account_v1','accTEST123');localStorage.setItem('ai_provider_v1','cloudflare');localStorage.setItem('jb382_first_open_at',String(Date.now()));}catch(e){}")
    pg.evaluate(stub('ok'))
    cf = J(pg, """(async () => { var r = await window.jb374Lens.retranslate('안녕', {from:'ko', to:'en', firstOut:'Hello'});
        var calls = window.__calls;
        return JSON.stringify({hasKey: window.jb382Byok.hasKey(), tutorAllowed: window.jb379Tutor.allowed(), r: r, calls: calls.map(function(c){ return {host:c.host, authHasCf:c.authHasCf, hasKeyInBody:c.hasKeyInBody, hasKeyInUrl:c.hasKeyInUrl}; })}); })()""")
    check('⑦-1 Cloudflare 개인 키 — hasKey·AI 튜터 허용 · 다시 번역 → api.cloudflare.com 직접(Authorization Bearer) · Gemini 0 · 워커 0 · 키 본문/URL 누출 0',
          cf['hasKey'] is True and cf['tutorAllowed'] is True and cf['r']['ok'] is True and cf['r']['second'] == 'CF_SECOND'
          and len(cf['calls']) >= 1 and all(c['host'] == 'api.cloudflare.com' for c in cf['calls'])
          and cf['calls'][0]['authHasCf'] is True and cf['calls'][0]['hasKeyInBody'] is False and cf['calls'][0]['hasKeyInUrl'] is False, cf)
    check('⑦-2 ⑦ 라이브 pageerror 0', errs == [], errs[:3])
    ctx.close()

    # ============================================================
    print('\n[⑧ 키 등록 완료 → 자동 안내 영구 종료]')
    # ============================================================
    ctx, pg, errs, logs = fresh("try{localStorage.setItem('jb318_tier','free');localStorage.setItem('jb382_first_open_at',String(Date.now()));localStorage.setItem('june_bee_trial_start_ms',String(Date.now()));localStorage.setItem('jb382_nudge_done','1');}catch(e){}")
    n0 = pg.evaluate("() => { localStorage.removeItem('jb382_nudge_done'); localStorage.removeItem('jb382_nudge_count'); var r = window.jb382Byok.maybeNudge('t'); window.jb382Byok.closeNudgeModal(); return r; }")
    pg.evaluate("() => { localStorage.setItem('gemini_key_v1','" + KEY_AQ + "'); localStorage.removeItem('jb382_nudge_done'); }")
    n1 = pg.evaluate("() => window.jb382Byok.maybeNudge('t')")
    done = pg.evaluate("() => localStorage.getItem('jb382_nudge_done')")
    check('⑧-1 키가 없을 때는 조건 충족 시 표시 · 키 등록 후 maybeNudge 즉시 중단 + jb382_nudge_done=1 (영구 종료)',
          n0 is True and n1 is False and done == '1', (n0, n1, done))
    ctx.close()

    browser.close()

print('\n================================================================')
print('=== v382 checks: %d개 · PASS %d · FAIL %d ===' % (PASS + FAIL, PASS, FAIL))
if FAILED:
    print('FAILED:', FAILED)
sys.exit(1 if FAIL else 0)
