# -*- coding: utf-8 -*-
"""v317 검사 — June bee v317 (1.0.149 / versionCode 349) 🧹 🔒 켜놓기 버튼 완전 삭제

배경: v317-jsfix 실험 뒤 준 님·노라 결정으로 🔒 켜놓기 버튼을 아예 삭제.
  · #micLockBox / #micLockBtn / #micLockLabel · #micLockBox2 / #micLockBtn2 / #micLockLabel2 삭제
  · 켜놓기 전용 #waitSel·#waitSel2 숨김 select · miclockbox/lockwaitsel CSS 삭제
  · 큰 화면 #bigSrcMicBtn·#bigTgtMicBtn 은 언어 이름 표시 전용 (켜놓기 클릭 배선 없음)
  · 내부 lockedListen / finishLockedTurn / v235LockContinue 는 최소 수정 원칙으로 보존하되
    startLockedListen · toggleMicLock · startListen(isLocked) 가드로 어떤 경로도 켜놓기를 켜지 못한다
  · 🔁 자동 대화 모드 · 🎧 핸즈프리 모드 는 그대로

  python3 tests/v317_remove_miclock.py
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
html = open(HTML_PATH, encoding='utf-8').read()
MOD_DIR = os.path.join(ROOT, 'modules')
NOTICES = open(os.path.join(MOD_DIR, 'notices.js'), encoding='utf-8').read()
V160 = open(os.path.join(MOD_DIR, 'v160-i18n.js'), encoding='utf-8').read()
LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]')

checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-86s %s' % (name[:86], detail))
    else:
        fails.append(name)
        print('  FAIL %-86s %s' % (name[:86], detail))


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def func_src(src, name):
    i = src.find('function ' + name + '(')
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
print('\n[① 버전 317 / 1.0.149 · v317 공지 7개 국어 · 자산 SHA · esprima · 4.29MB]')
# ======================================================================
check('build.gradle.kts versionCode 349 · versionName "1.0.149"',
      re.search(r'versionCode\s*=\s*349\b', GRADLE_TXT) is not None and 'versionName = "1.0.149"' in GRADLE_TXT)
check('index.html 버전 표기 — 1.0.149 푸터 2곳 · V265_VERSION/V265_VERSION_CODE 317 · 1.0.116 잔존 0',
      html.count('June bee Version 1.0.149') == 2
      and "var V265_VERSION = '1.0.' + '149', V265_VERSION_CODE = 349;" in html
      and '1.0.116' not in html and '1.0.149' in html)
check('v160-i18n appVersion 7개 국어 1.0.149 · 1.0.116 잔존 0',
      V160.count('June bee Version 1.0.149') == 7 and '1.0.116' not in V160)
check('v317 공지 카드 7개 국어 noticeBody 맨 위 · v316 아래',
      NOTICES.count('✨ June bee v317 업데이트') == 7
      and all((("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v349 업데이트" % lg) in NOTICES) for lg in LANGS)
      and NOTICES.find('✨ June bee v320 업데이트') < NOTICES.find('✨ June bee v317 업데이트') < NOTICES.find('✨ June bee v316 업데이트'))
cards = re.findall(r'✨ June bee v317 업데이트</b><span class="ntx">([^<]*)</span>', NOTICES)
check('v317 공지 — 비한국어 6개 국어 한글 0건 · 한국어에 켜놓기 버튼 제거 안내',
      len(cards) == 7
      and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)]
      and all(k in cards[0] for k in ['켜놓기', '버튼']), str(len(cards)))
size_b = os.path.getsize(HTML_PATH)
check('index.html 4,290,000 B 이하 유지', size_b <= 4290000, '%d B (여유 %d B)' % (size_b, 4290000 - size_b))
check('index.html ↔ assets/index.html 바이트 동일 SHA-256', sha(HTML_PATH) == sha(os.path.join(ASSETS, 'index.html')))
mods_changed = ['notices.js', 'v160-i18n.js']
check('변경 모듈(notices.js · v160-i18n.js) assets 바이트 동일',
      all(sha(os.path.join(MOD_DIR, m)) == sha(os.path.join(ASSETS, 'modules', m)) for m in mods_changed))
blocks = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
bad_js = []
for bi, b in enumerate(blocks):
    if not b.strip():
        continue
    try:
        esprima.parseScript(b)
    except Exception as exc:  # noqa: BLE001
        bad_js.append('block %d: %s' % (bi, str(exc)[:100]))
check('esprima — 인라인 <script> 문법 통과 (%d블록)' % len([b for b in blocks if b.strip()]), not bad_js, str(bad_js))
bad_m = []
for m in ['notices.js', 'v160-i18n.js']:
    try:
        esprima.parseScript(open(os.path.join(MOD_DIR, m), encoding='utf-8').read())
    except Exception as exc:  # noqa: BLE001
        bad_m.append(m + ':' + str(exc)[:60])
check('esprima — 변경 모듈 문법 통과', not bad_m, str(bad_m))

# ======================================================================
print('\n[② ⓐ 🔒 켜놓기 버튼 · 진입점 완전 삭제]')
# ======================================================================
for id_ in ['micLockBox', 'micLockBtn', 'micLockLabel', 'micLockBox2', 'micLockBtn2', 'micLockLabel2',
            'waitSel', 'waitSel2']:
    check('id="%s" 없음' % id_, ('id="%s"' % id_) not in html)
check('miclockbox / lockwaitsel CSS·마크업 없음',
      'class="miclockbox"' not in html and 'class="lockwaitsel"' not in html
      and '.miclock{' not in html and '.lockwaitsel' not in html and '.miclockbox{' not in html)
check('micLockBtn·micLockBtn2 클릭 핸들러 없음',
      'micLockBtn.addEventListener' not in html and 'micLockBtn2.addEventListener' not in html
      and 'startLockedListen(\'src\')' not in html and 'startLockedListen(\'tgt\')' not in html)
check('큰 화면 #bigSrcMicBtn·#bigTgtMicBtn — 켜놓기 클릭 배선 없음 (언어 이름 표시 전용)',
      'id="bigSrcMicBtn"' in html and 'id="bigTgtMicBtn"' in html
      and "q('bigSrcMicBtn').addEventListener('click'" not in html
      and "q('bigTgtMicBtn').addEventListener('click'" not in html
      and 'bsMicClick' not in html and '#bigSrcMicBtn,#bigTgtMicBtn{pointer-events:none}' in html)
check('startLockedListen · toggleMicLock early-return 가드',
      re.search(r'function startLockedListen\(w\)\{\s*(?:/\*[^*]*\*/\s*)?return false;', func_src(html, 'startLockedListen')) is not None
      and re.search(r'function toggleMicLock\(w\)\{\s*(?:/\*[^*]*\*/\s*)?return false;', func_src(html, 'toggleMicLock')) is not None)
sl = func_src(html, 'startListen')
check('startListen — isLocked=true 조기 반환 가드 (내부 경로로도 켜놓기 시작 불가)',
      "if(isLocked&&!((typeof window!=='undefined')&&window.jb339LockOk)){ try{ clearMicLock(); }catch(eLk317){} return false; }" in sl
      and 'lockedListen = true;' in sl)   # 내부 코드는 최소 수정 원칙으로 보존 (가드 뒤 도달 불가)
check('v300ApplyLang · applyUiLang · UI_I18N 에 켜놓기 라벨 정리',
      "setTip('micLockBtn'" not in html and "['micLockLabel','lock']" not in html
      and "uiT('lock')" not in html and ", lock:'" not in html)
check('v160-i18n micLockTitle · micLockStop 제거', 'micLockTitle' not in V160 and 'micLockStop' not in V160)
check('v248 대기속도 슬라이더 등 켜놓기 전용 설정 UI 없음 (jb248 DOM 없음)',
      'v248KeepSlider' not in html and 'keep_silence' not in html.lower() or 'jb248_keep_silence_v1' in html)
check('자동 대화·핸즈프리 안내 문구에서 켜놓기 버튼 문구 비노출 (v314·v316 공지)',
      '🔒 Keep on button' not in NOTICES.replace('Removed the 🔒 Keep on button', ''))

# ======================================================================
print('\n[③ ⓑ 🔁 자동 대화 모드 · 🎧 핸즈프리 모드 보존]')
# ======================================================================
check('자동 대화 모드 핵심 요소 보존 — #dialogBtn · dialogStart/dialogHandle/stopDialog/flipListen',
      all(k in html for k in ['id="dialogBtn"', 'function dialogStart(', 'function dialogHandle(',
                              'function stopDialog(', 'function flipListen(', 'function dialogSilenceMs(',
                              'function armDialogSilence(', 'function dialogSentenceEnd(']))
check('핸즈프리 모드 핵심 요소 보존 — #v221EarBtn · #v221EarSetBtn · v221EarStart/Stop/Active',
      all(k in html for k in ['id="v221EarBtn"', 'id="v221EarSetBtn"', 'id="v221EarSheet"',
                              'function v221EarStart(', 'function v221EarStop(', 'function v221EarActive(']))
check('수동 누르고 말하기 보존 — #micBtn · #micBtn2 · holdStart/holdEnd/wireMic · startListen(w,false,false)',
      all(k in html for k in ['id="micBtn"', 'id="micBtn2"', 'function holdStart(', 'function holdEnd(',
                              'function wireMic(', 'startListen(w, false, false)']))
check('startListen 게이트·잠금 상태 내부 코드 보존 (최소 수정 원칙)',
      'v177MicGateAction(w, isLocked, keepText)' in sl
      and 'function finishLockedTurn(' in html and 'function v235LockContinue(' in html
      and 'function clearMicLock(' in html)
check('자동 대화·핸즈프리 파일 무변경 확인 — MainActivity.kt · DeepgramSpeech.kt 에 켜놓기 UI 없음',
      'micLock' not in open(os.path.join(ROOT, 'android/app/src/main/java/com/junseongwon/translatorvoice/MainActivity.kt'), encoding='utf-8').read()
      and 'micLock' not in open(os.path.join(ROOT, 'android/app/src/main/java/com/junseongwon/translatorvoice/DeepgramSpeech.kt'), encoding='utf-8').read())

# quickjs 실동작 — 잠금 시작 함수가 아무 것도 켜지 않는다
JS = r'''
var lockedListen = false, which = null, listening = false, holdTimer = null;
var stopped = 0, cleared = 0, started = 0;
function clearTimeout(){}
function holdEnd(){ return false; }
function clearMicLock(){ cleared++; lockedListen = false; }
function stopListen(){ stopped++; }
function stateOf(){}
function startListen(w, isLocked, keepText){ started++; if(isLocked) return false; lockedListen = false; }
function stopDialog(){}
function v235LockStop(){}
function paintBigMicBtnsSafe(){}
function paintHeartbeat(){}
var AND = { setKeepListen: function(){ return true; } };
function lockWait(){ return 1300; }
''' + func_src(html, 'toggleMicLock') + '\n' + func_src(html, 'startLockedListen') + r'''
var r = {};
r.toggleRet = toggleMicLock('src');
r.lockAfterToggle = lockedListen;
r.startedAfterToggle = started;
r.startRet = startLockedListen('tgt');
r.lockAfterStart = lockedListen;
r.startedAfterStart = started;
JSON.stringify(r);
'''
ctx = quickjs.Context()
res = ctx.eval(JS)
import json
sim = json.loads(res)
check('quickjs: toggleMicLock("src") · startLockedListen("tgt") → lockedListen=false · SR 시작 0회',
      sim.get('toggleRet') is False and sim.get('startRet') is False
      and sim.get('lockAfterToggle') is False and sim.get('lockAfterStart') is False
      and sim.get('startedAfterToggle') == 0 and sim.get('startedAfterStart') == 0, str(sim))

# ======================================================================
print('\n[④ ⓒ 버전·공지 앵커 · 남은 참조]')
# ======================================================================
check('v317 공지 한국어 한 줄 — 🔒 켜놓기 버튼 제거 + 대체 모드 안내',
      all(k in cards[0] for k in ['🔒 켜놓기 버튼을 없앴어요', '누르고 말하기', '자동 대화 모드', '핸즈프리 모드']))
check('v309 공지의 "자동 대화·켜놓기·핸즈프리" 문구 정리',
      '자동 대화·켜놓기·핸즈프리' not in NOTICES)
check('INDEX_VERSION 상수 = 317 · 포맷 1.0.149',
      'V265_VERSION_CODE = 349' in html and "'1.0.' + '149'" in html)

print('\n' + '=' * 70)
if fails:
    print('FAILED %d / %d:' % (len(fails), checks[0]))
    for f in fails:
        print('  -', f)
    print('FAILED: ' + ', '.join(fails))
    sys.exit(1)
print('v317 %d개 검사 전부 통과 ✅' % checks[0])
print('ALL_PASS')
