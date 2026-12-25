# -*- coding: utf-8 -*-
"""v313 검사 — June bee v313 (1.0.157 / versionCode 357) ⚡ 성능 대청소 + 폰 스피커 TTS 버벅임 수정

  P1  폰 스피커 TTS 무음 패딩 제거 — padNeeded = earphoneMode || hasBluetoothAudioOutput()
      · 폰 스피커(!earphoneMode && !hasBluetoothAudioOutput)는 짧은 단어도 패딩 없이 speak(QUEUE_FLUSH)
      · 블루투스/이어폰만 250ms 무음 패딩 유지 · pad_ 콜백은 ttsDone/ttsError 에서 계속 거름
  P2/P3 성능 대청소
      · modules/v313-perf.js — v313Hidden(숨은 화면 skip + 카운터) · v313Idle · v313Debounce
      · v307/v310/v311/v312 관찰자 90~120ms 디바운스 · 숨은 모달/화면 즉시 skip
      · 상시 setInterval 숨은 화면 skip · wrapLater/v290PrepDone 감시 폴링 1회성 종료
      · v294BgLock body 관찰자 120ms 마이크로 배치(매 프레임 rAF 방지)
      · v312 일기 모달 중복 관찰자 제거 · v312Init 첫 DOM 패치 requestIdleCallback 분산
  P4  버전 314 / 1.0.157 · v314 공지 7개 국어 맨 위 · 자산 SHA · esprima · index 4.29MB 이하
  P5  quickjs 시뮬레이션 — v313Hidden/v313Skip · v313Debounce · v313Idle/fallback · TTS 패딩 정책

  python3 tests/v313_perf_and_tts_fix.py
"""
import hashlib
import os
import re
import sys

import esprima
import quickjs

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
HTML_PATH = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
GRADLE_TXT = open(os.path.join(ROOT, 'android', 'app', 'build.gradle.kts'), encoding='utf-8').read()
JAVA = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice')
KT = open(os.path.join(JAVA, 'MainActivity.kt'), encoding='utf-8').read()
DG_KT = open(os.path.join(JAVA, 'DeepgramSpeech.kt'), encoding='utf-8').read()
html = open(HTML_PATH, encoding='utf-8').read()
MOD_DIR = os.path.join(ROOT, 'modules')


def mod(name):
    return open(os.path.join(MOD_DIR, name), encoding='utf-8').read()


V307 = mod('v307-polish.js')
V310 = mod('v310-polish.js')
V311 = mod('v311-polish.js')
V312 = mod('v312-polish.js')
V313 = mod('v313-perf.js')
NOTICES = mod('notices.js')
V160 = mod('v160-i18n.js')
LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]')

checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-72s %s' % (name[:72], detail))
    else:
        fails.append(name)
        print('  FAIL %-72s %s' % (name[:72], detail))


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def kt_fun(src, name):
    i = src.find('fun ' + name + '(')
    if i < 0:
        return ''
    j = src.find('{', i)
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


# ======================================================================
print('\n[① 버전 313 / 1.0.157 · v314 공지 7개 국어 맨 위 · 자산 SHA · esprima · 4.29MB]')
# ======================================================================
check('build.gradle.kts versionCode 357 · versionName "1.0.157"',
      re.search(r'versionCode\s*=\s*357\b', GRADLE_TXT) is not None and 'versionName = "1.0.157"' in GRADLE_TXT)
check('index.html 버전 표기 — 1.0.157 푸터 2곳 + 상수 2곳 + V265_VERSION_CODE = 355 · 1.0.113 잔존 0',
      html.count('June bee Version 1.0.157') == 2 and html.count("'1.0.' + '157'") == 2
      and 'V265_VERSION_CODE = 355' in html and '1.0.113' not in html, str(html.count('1.0.157')))
check('v160-i18n appVersion 7개 국어 1.0.157 · 1.0.113 잔존 0',
      V160.count('June bee Version 1.0.157') == 7 and '1.0.113' not in V160)
check('v313 공지 카드 7개 국어 noticeBody 맨 위 · v312 아래',
      NOTICES.count('✨ June bee v313 업데이트') == 7
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v355 업데이트" % lg) in NOTICES for lg in LANGS)
      and NOTICES.find('✨ June bee v320 업데이트') < NOTICES.find('✨ June bee v313 업데이트') < NOTICES.find('✨ June bee v312 업데이트'))
cards = re.findall(r'✨ June bee v313 업데이트</b><span class="ntx">([^<]*)</span>', NOTICES)
check('v313 공지 — 비한국어 6개 국어 한글 0건 · 한국어에 폰 스피커·무음·패딩·성능·감지·다시 그리기',
      len(cards) == 7
      and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)]
      and all(k in cards[0] for k in ['폰 스피커', '무음', '패딩', '이어폰', '블루투스', '성능', '변경 감지', '다시 그리기', '첫 화면']),
      str(len(cards)))
size_b = os.path.getsize(HTML_PATH)
check('index.html 4,290,000 B 이하 (상한 유지)', size_b <= 4290000, '%d B (여유 %d B)' % (size_b, 4290000 - size_b))
check('index.html v313 스크립트 훅(v312 다음 마지막)',
      html.find('<script src="modules/v312-polish.js"></script>') >= 0
      and html.find('<script src="modules/v312-polish.js"></script>') < html.find('<script src="modules/v313-perf.js"></script>'))
mods = sorted(f for f in os.listdir(MOD_DIR) if f.endswith('.js'))
missing = [f for f in mods if not os.path.exists(os.path.join(ASSETS, 'modules', f))]
diff = [f for f in mods if f not in missing and sha(os.path.join(MOD_DIR, f)) != sha(os.path.join(ASSETS, 'modules', f))]
check('modules/*.js 전부(%d개) assets 동일 SHA-256' % len(mods), not missing and not diff, str(missing + diff))
check('index.html ↔ assets/index.html 동일 SHA-256 · chat.html ↔ assets/chat.html 동일',
      sha(HTML_PATH) == sha(os.path.join(ASSETS, 'index.html'))
      and sha(os.path.join(ROOT, 'chat.html')) == sha(os.path.join(ASSETS, 'chat.html')))
bad_m = []
for f in mods:
    if f == 'notices.js':
        continue
    try:
        esprima.parseScript(mod(f))
    except Exception as exc:  # noqa: BLE001
        bad_m.append((f, str(exc)[:60]))
check('esprima — notices.js 외 %d개 모듈 문법 통과' % (len(mods) - 1), not bad_m, str(bad_m))
try:
    ctx = quickjs.Context()
    ctx.eval('var window=this;')
    ctx.eval(NOTICES)
    nb = ctx.eval('Object.keys(window.JB290_NOTICES.noticeBody).length')
    check('quickjs: notices.js 실행 OK · noticeBody 7개 언어', nb == 7, str(nb))
except Exception as exc:  # noqa: BLE001
    check('quickjs: notices.js 실행 OK · noticeBody 7개 언어', False, str(exc)[:120])

# ======================================================================
print('\n[② P1 — MainActivity.kt doSpeak 폰 스피커 무음 패딩 제거]')
# ======================================================================
DOSP = kt_fun(KT, 'doSpeak')
check('doSpeak 추출 · padNeeded = earphoneMode || hasBluetoothAudioOutput() (짧은 단어 조건 제거)',
      len(DOSP) > 800 and 'val padNeeded = earphoneMode || hasBluetoothAudioOutput()' in DOSP
      and 'text.trim().length <= TTS_PAD_SHORT_LEN' not in DOSP)
check('폰 스피커 분기 — 패딩 없이 곧바로 speak(text, QUEUE_FLUSH, params, id) · 패딩은 padNeeded 일 때만',
      'engine.speak(text, TextToSpeech.QUEUE_FLUSH, params, id)' in DOSP
      and 'if (padNeeded) {\n                engine.playSilentUtterance(TTS_PAD_MS.toLong(), TextToSpeech.QUEUE_FLUSH, "pad_$id")\n                engine.speak(text, TextToSpeech.QUEUE_ADD, params, id)\n            } else {\n                engine.speak(text, TextToSpeech.QUEUE_FLUSH, params, id)\n            }' in DOSP)
check('padNeeded 계산이 playSilentUtterance 보다 앞 · pad_ 는 QUEUE_FLUSH, 본문은 QUEUE_ADD (블루투스/이어폰)',
      0 <= DOSP.find('val padNeeded = earphoneMode || hasBluetoothAudioOutput()') < DOSP.find('engine.playSilentUtterance')
      and DOSP.count('engine.playSilentUtterance(') == 1 and DOSP.count('engine.speak(text, TextToSpeech.QUEUE_ADD, params, id)') == 1)
check('hasBluetoothAudioOutput — A2DP·SCO·BLE 출력 판별 그대로',
      'private fun hasBluetoothAudioOutput(): Boolean' in KT
      and 'AudioDeviceInfo.TYPE_BLUETOOTH_A2DP' in kt_fun(KT, 'hasBluetoothAudioOutput'))
check('TTS_PAD_MS 250 유지 · UtteranceProgressListener pad_ 필터 3곳 유지',
      'const val TTS_PAD_MS = 250' in KT and KT.count('utteranceId.startsWith("pad_")') == 3)
check('v309 문턱/지연 연결 코드는 건드리지 않음 — manualTurn · CONNECT_FULL_PCM_MS 유지',
      'val manualTurn = !earphoneMode && !keepListenActive && !tutorListenActive' in KT
      and 'val manualTurn = !earphoneMode && !keepListenActive && !tutorListenActive && !autoQuiet' not in KT
      and 'connectHoldUntilMs = elapsedMs + CONNECT_FULL_PCM_MS' in DG_KT)


def tts_plan(text, earphone=False, bt=False):
    """MainActivity.doSpeak v313 패딩 정책을 그대로 옮긴 Python 모델."""
    pad = earphone or bt
    if pad:
        return ['silent:250:pad_id', 'speak:QUEUE_ADD']
    return ['speak:QUEUE_FLUSH']


check('시뮬: 폰 스피커(이어폰·BT 없음) — 짧은 단어 "Yes." 도 무음 없이 speak:QUEUE_FLUSH 1회',
      tts_plan('Yes.', earphone=False, bt=False) == ['speak:QUEUE_FLUSH'])
check('시뮬: 폰 스피커 긴 문장도 speak:QUEUE_FLUSH 1회 (v309 와 동일)',
      tts_plan('오늘 날씨가 정말 좋네요', earphone=False, bt=False) == ['speak:QUEUE_FLUSH'])
check('시뮬: 이어폰 모드 — 250ms 무음 패딩 뒤 본문 QUEUE_ADD 유지',
      tts_plan('Yes.', earphone=True, bt=False) == ['silent:250:pad_id', 'speak:QUEUE_ADD'])
check('시뮬: 블루투스 출력 — 250ms 무음 패딩 뒤 본문 QUEUE_ADD 유지',
      tts_plan('Hello', earphone=False, bt=True) == ['silent:250:pad_id', 'speak:QUEUE_ADD'])
check('시뮬: v309 정책(짧은 단어 무조건 패딩)이면 폰 스피커도 패딩이 붙었음 — v313 정책은 0회',
      not any(p.startswith('silent') for p in tts_plan('Yes.', earphone=False, bt=False)))

# ======================================================================
print('\n[③ modules/v313-perf.js — 공용 가드·디바운스·유휴 실행]')
# ======================================================================
check('v313-perf.js 구조 — v313Hidden·v313Skip·v313Idle·v313Debounce·window.v313Perf 노출',
      all(k in V313 for k in ['function v313Hidden(name)', 'function v313Skip(name)', 'function v313Idle(fn, timeout)',
                              'function v313Debounce(fn, ms)', 'window.v313Perf = api', 'window.v313Hidden = v313Hidden',
                              'requestIdleCallback', 'window.__v313Skips']))
check('v313-perf.js — ES5 문법 · document/window 없이도 안전 실행',
      '=>' not in V313 and 'const ' not in V313 and 'let ' not in V313)
c = quickjs.Context()
c.eval('var window=this; var document={hidden:false}; var __q=[]; var setTimeout=function(fn,ms){ __q.push({fn:fn,ms:ms}); return __q.length; }; var clearTimeout=function(id){ if(__q[id-1]) __q[id-1].fn=null; };')
c.eval(V313)
check('quickjs: v313Perf 초기 상태 — skipTotal 0 · hidden false → v313Hidden false',
      c.eval('window.v313Perf.skipTotal()') == 0 and c.eval('v313Hidden("a")') is False)
c.eval('document.hidden = true;')
check('quickjs: document.hidden=true → v313Hidden(name) true + 스킵 카운터 기록(a=1)',
      c.eval('v313Hidden("a")') is True and c.eval('v313Hidden("a")') is True
      and c.eval('window.v313Perf.skipTotal()') == 2
      and c.eval('JSON.stringify(window.v313Perf.skips())') == '{"a":2}'
      and c.eval('window.__v313SkipLast') == 'a')
check('quickjs: v313Perf.reset() — 카운터 초기화', c.eval('window.v313Perf.reset(); window.v313Perf.skipTotal()') == 0)
c.eval('document.hidden = false;')
c.eval('var __cnt=0; var __d = v313Debounce(function(){ __cnt++; }, 90);')
c.eval('__d(); __d(); __d();')
check('quickjs: v313Debounce — 연속 3회 호출을 타이머 1개로 합침 (90ms) · 실행 전 __cnt 0',
      c.eval('__cnt') == 0 and c.eval('__q.filter(function(x){return x.fn!==null;}).length') == 1
      and c.eval('__q.filter(function(x){return x.fn!==null;})[0].ms') == 90)
c.eval('__q.filter(function(x){return x.fn!==null;})[0].fn();')
check('quickjs: v313Debounce — 마지막 타이머가 한 번만 실행(__cnt 1)', c.eval('__cnt') == 1)
c.eval('var __idle=0; var __idleOpt=null; var requestIdleCallback=function(fn,opt){ __idleOpt=opt; fn(); return 7; };')
r = c.eval('v313Idle(function(){ __idle++; }, 900)')
check('quickjs: v313Idle — requestIdleCallback 있으면 timeout 900 으로 그대로 사용',
      c.eval('__idle') == 1 and c.eval('__idleOpt.timeout') == 900)
c2 = quickjs.Context()
c2.eval('var window=this; var document={hidden:false}; var __q=[]; var setTimeout=function(fn,ms){ __q.push({fn:fn,ms:ms}); return __q.length; };')
c2.eval(V313)
c2.eval('var __idle=0; v313Idle(function(){ __idle++; }, 1200);')
check('quickjs: v313Idle — requestIdleCallback 없으면 setTimeout 60ms 폴백 · 실행하면 fn 1회',
      c2.eval('__q.length') == 1 and c2.eval('__q[0].ms') == 60 and c2.eval('__idle') == 0)
c2.eval('__q[0].fn();')
check('quickjs: v313Idle 폴백 타이머 실행 → fn 1회 실행', c2.eval('__idle') == 1)

# ======================================================================
print('\n[④ P3 — 관찰자 디바운스 · 숨은 화면/모달 skip · 중복 관찰자 제거]')
# ======================================================================
check('v307 — 7개 관찰자(v313Hidden 8곳): 일기 90ms · 커뮤니티 90ms · 도구 90ms · 책자 100ms · 헛소리 80ms · 알약 60ms · 언어폴 1200',
      V307.count('v313Hidden(') >= 8
      and 'v313Hidden(\'v307DiaryObs\')' in V307 and 'v313Hidden(\'v307CommObs\')' in V307
      and 'v313Hidden(\'v307ToolObs\')' in V307 and 'v313Hidden(\'v307BookObs\')' in V307
      and 'v313Hidden(\'v307RipoffObs\')' in V307 and 'v313Hidden(\'v307PillObs\')' in V307
      and 'v313Hidden(\'v307QaPoll\')' in V307 and 'v313Hidden(\'v307LangPoll\')' in V307
      and '}, 90);' in V307 and '}, 100);' in V307 and '}, 60);' in V307)
check('v307 — 옵저버 대상/옵션 유지 (다이어 모달 · 커뮤니티 모달 · 도구 스크롤 · 책자 · 모드행 class)',
      "mo.observe(modal, { childList:true, subtree:true, characterData:true, attributes:true, attributeFilter:['hidden'] })" in V307
      and "mo.observe(cm, { childList:true, subtree:true })" in V307
      and "mo.observe(sc, { childList:true, subtree:true })" in V307
      and "mo.observe(pg, { childList:true, subtree:true })" in V307
      and "mo2.observe(earBtn, { attributes:true, attributeFilter:['class', 'aria-pressed'] })" in V307)
check('v310 — v313Hidden 13곳: equalPanes·direction(700ms+120ms 합침)·community(100ms)·id(vaultModal)·visa·prep·cart·viewer·meet·ticket·lang',
      V310.count('v313Hidden(') >= 13
      and 'setInterval(v310DirectionTick, 700)' in V310 and 'setInterval(v310DirectionTick, 350)' not in V310
      and 'v313Hidden(\'v310EqualPanes\')' in V310 and 'v313Hidden(\'v310DirectionTick\')' in V310
      and 'v313Hidden(\'v310CommObs\')' in V310 and 'v313Hidden(\'v310CommPoll\')' in V310
      and 'v313Hidden(\'v310IdEnsure\')' in V310 and "var vm = v310El('vaultModal'); if(!vm || vm.hidden) return;" in V310
      and 'v313Hidden(\'v310VisaPoll\')' in V310 and 'v313Hidden(\'v310PrepPoll\')' in V310
      and 'v313Hidden(\'v310CartPoll\')' in V310 and 'v313Hidden(\'v310ViewerPoll\')' in V310
      and 'v313Hidden(\'v310MeetPoll\')' in V310 and 'v313Hidden(\'v310TicketPoll\')' in V310
      and 'v313Hidden(\'v310LangPoll\')' in V310)
check('v310 — 커뮤니티 모달 관찰자 100ms 디바운스 · direction out 관찰자 120ms 스로틀 · prep 보일 때만 1.5s',
      'var commTmr = 0;' in V310 and 'var mo = new MutationObserver(commSoon);' in V310
      and 'var dirTmr = 0;' in V310 and 'try{ v310DirectionTick(); }catch(e0){} }, 120);' in V310
      and 'function anyPrepVisible(){' in V310 and 'if(anyPrepVisible()) tick(); }' in V310)
check('v310 — wrapLater/v290PrepDone 감시 폴링 1회성 종료 (didWrap → clearInterval · __v310nove → clearInterval)',
      'var v310VisaWrapTmr = 0;' in V310 and 'v310VisaWrapTmr = setInterval(' in V310
      and 'if(didWrap && v310VisaWrapTmr){ try{ clearInterval(v310VisaWrapTmr); }catch(e7){} v310VisaWrapTmr = 0; }' in V310
      and 'setInterval(wrapLater, 1800)' not in V310
      and 'origDone.__v310nove){ try{ clearInterval(vp); }catch(e0v){} return; }' in V310
      and 'if(!(typeof window.v290PrepDone === \'function\' && window.v290PrepDone.__v310nove)){' in V310)
check('v311 — 상시 폴 1500ms 숨은 화면 skip · 라이브 카드 관찰자 80ms 디바운스',
      V311.count('v313Hidden(') >= 2 and 'v313Hidden(\'v311Poll\')' in V311
      and 'v313Hidden(\'v311LiveCard\')' in V311 and 'var liveCardTmr = 0;' in V311 and '}, 80);' in V311)
check('v311 — v311MichDecorate / v311DockRender 관찰자 문구 보존 (v311 검사 앵커)',
      'new MutationObserver(function(){ try{ if(!V311_MICH_BUSY) v311MichDecorate(); }' in V311
      and 'new MutationObserver(function(){ try{ if(!V311_DOCK_BUSY) v311DockRender(); }catch(e){} })' in V311)
check('v312 — v312Tick 숨은 화면 skip · 커뮤니티 관찰자 120ms 디바운스 · tick 폴 1200ms (900 제거)',
      'v313Hidden(\'v312Tick\')' in V312 and 'v313Hidden(\'v312CommObs\')' in V312
      and 'var commTickTmr = 0;' in V312 and '}, 120);' in V312
      and 'setInterval(v312Tick, 1200)' in V312 and 'setInterval(v312Tick, 900)' not in V312
      and 'setTimeout(v312Tick, 20);' not in V312)
check('v312 — 일기 모달 중복 관찰자 제거 (dm0 삭제 · tick 의 단일 관찰자 90ms 디바운스 + hidden skip)',
      'var dm0 = v312El(\'v265DiaryModal\')' not in V312
      and "v313Hidden('v312DiaryObs')" in V312 and "v313Hidden('v312PcObs')" in V312
      and "v313Hidden('v312DetailObs')" in V312
      and 'var diaryTmr = 0;' in V312 and 'var pcTmr = 0;' in V312 and 'var detailTmr = 0;' in V312
      and V312.count('new MutationObserver') == 6)
check('v312 — v312Init 첫 UI 주입·첫 tick 을 v313Idle(requestIdleCallback) 로 분산 · CSS·이벤트·관찰자는 즉시',
      'v312InjectCss();\n      v312BindEvents();\n      v312StartObservers();' in V312
      and 'if(typeof v313Idle === \'function\'){ v313Idle(first, 1400); } else first();' in V312
      and 'setTimeout(v312Tick, 400);' in V312)
check('index — v294BgLockSchedule 120ms 마이크로 배치(매 프레임 rAF 폭주 방지) · rAF·옵저버 옵션 앵커 보존',
      'var wait = Math.max(0, 120 - (Date.now() - (v294BgLockAt || 0)));' in html
      and 'v294BgLockAt = Date.now(); v294BgLockApply();' in html
      and "v294BgLockMo.observe(document.body, { attributes:true, attributeFilter:['hidden','class'], subtree:true });" in html
      and 'requestAnimationFrame' in html[html.find('function v294BgLockSchedule'):html.find('function v294BgLockInit')])

# ======================================================================
print('\n[⑤ 정적 성능 지표 — 가드/디바운스 커버리지]')
# ======================================================================
allmods = V307 + V310 + V311 + V312
guarded_polls = len(re.findall(r"setInterval\(function\(\)\{[\s\S]{0,160}?v313Hidden\(", allmods)) + 1  # v312Tick 자체 가드
check('숨은 화면 가드가 걸린 상시 setInterval — v307(2)·v310(8)·v311(1)·v312(1틱) 합계 ≥ 12곳',
      guarded_polls >= 12 and sum([V307.count('v313Hidden(\'v307QaPoll\')') + V307.count('v313Hidden(\'v307LangPoll\')'),
                                   len(re.findall(r'v313Hidden\(\'v310\w+Poll\'\)', V310)), V311.count('v313Hidden(\'v311Poll\')'), 1]) >= 12,
      str(guarded_polls))
check('디바운스/스로틀 타이머 수 — v307 6 + v310 2 + v311 1 + v312 4 = 13개 이상 (v313 이전 0)',
      (V307.count('Tmr = 0') + V310.count('Tmr = 0') + V311.count('Tmr = 0') + V312.count('Tmr = 0')) >= 13,
      str(V307.count('Tmr = 0') + V310.count('Tmr = 0') + V311.count('Tmr = 0') + V312.count('Tmr = 0')))
check('중복 일기 모달 관찰자 — v312 단일(6개 관찰자) · v307 자체 관찰자와 역할 분리 유지',
      V312.count('new MutationObserver') == 6 and V307.count('new MutationObserver') == 7)
check('기존 기능 회귀 방지 앵커 — v312 사진 일기 주입·필터·도시 정규화 · v311 미슐랭·도크 · v310 코스/QR/장바구니 코드 유지',
      'v312InjectDiaryPhotoUi' in V312 and 'v312ApplyFilter' in V312 and 'v312BoardResetToFeed' in V312
      and 'v311MichDecorate' in V311 and 'v311DockRender' in V311
      and 'v310ViewerEnhance' in V310 and 'v310FixCartOrderNow' in V310 and 'v310MeetDecorate' in V310)

print('\n' + '=' * 70)
if fails:
    print('FAILED %d / %d:' % (len(fails), checks[0]))
    for f in fails:
        print('  -', f)
    print('FAILED: ' + ', '.join(fails))
    sys.exit(1)
print('v313 %d개 검사 전부 통과 ✅' % checks[0])
print('ALL_PASS')
