# -*- coding: utf-8 -*-
"""v251 검사 — 🔒 이어폰 모드 언어 방향 고정 (자동 감지 끄기) + ⚠️ 확신도 낮은 단어 표시

준 제보 (2026-12-20 ~03:05–03:12, TV 를 켜 놓고 이어폰 모드 테스트)
  · "TV 소리를 받아 적지 않는 데까지 변경을 한 거야. 어떻게 더 손을 볼까?"
  · "당신과. 아니었어. 어떻게 하든 스피커로 소리가 새어 들어가네. 안녕하세요."
    → 화면이 또 「영어 → 한국어」로 뒤집혀 있었다 (「들어오세요」 / 「Come in」)
  · 02:46 "마이크 이어폰 마이크. 받아쓰는 거, 틀리는 거 잡을 방법이 없을까?" → "응" (단어 확신도 표시)
  · "해보자" → v251

A) 🔒 이어폰 모드 「언어 방향 고정 (자동 감지 끄기)」 — 원인과 고침
   · 원인: v221EarCommit 이 v221DetectLang(t) 으로 from/to/who 를 정했다. 이어폰 모드는 ko/en 두 스트림을
     동시에 듣기 때문에 TV 영어가 섞여 들어오면 det='en'===other → from=en·to=ko·who='other' 로 뒤집혀
     한국어 말이 영어로(영어→한국어 방향으로) 번역됐다. ⚡ 미리보기(v250PartialFeed) 도 같은 판단을 했다.
   · 고침: 🎧 이어폰 설정 시트에 #v251DirLockChk 「🔒 언어 방향 고정 (자동 감지 끄기)」 (7개 국어 i18n ·
     localStorage jb251_ear_dirlock_v1 · 기본 OFF).
     ON → v251EarDir(text, pair) 가 v221DetectLang 을 건너뛰고 from=pair[0], to=pair[1], who='me' 고정.
     v221EarCommit · v221EarListen 의 ⚡ 미리보기 모두 v251EarDir 를 거친다 (detectTag 도 고정 방향).
     OFF → 종전과 똑같이 자동 감지. setEarphoneLangs 듀얼 스트림은 그대로.

B) ⚠️ 확신도 낮은 단어 표시
   · DeepgramSpeech.handleResults 가 channel.alternatives[0].words[] = {word, confidence, …} 를 읽어
     is_final 조각마다 Stream.finalWords 에 모으고, runSession 이 고른 스트림의 최종 결과에서
     lowConfWords() (confidence < LOW_CONF_THRESHOLD=0.70 · 중복 제거 · 최대 6개) 를 뽑는다.
     → Callback.onConfidence(lowWords) (기본 구현 빈 함수) → MainActivity onResult 직전에 emit("srConf", words[])
   · JS: srConf 이벤트 → #v251Conf (원문 입력칸 아래) 「⚠️ 틀렸을 수 있어요: 감삼각, 누계약」 (7개 국어 v251LowConf).
     낮은 단어가 있을 때만 보이고 입력칸(textarea.value)은 건드리지 않는다.
     srStart(새 문장) · 지우기(resetTranslationState) · 입력 수정 · 모드 전환(이어폰 시작/정지 · 자동 대화 시작/정지) 때 지운다.

  python3 tests/v251_ear_dir_lock_confidence.py [index.html 경로]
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
MAIN_KT = open(os.path.join(JAVA, 'MainActivity.kt'), encoding='utf-8').read()
DG_KT = open(os.path.join(JAVA, 'DeepgramSpeech.kt'), encoding='utf-8').read()

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[가-힣]')
checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-96s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-96s %s' % (name, detail))


def cut(a, b, src):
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


def kt_fun(src, name):
    i = src.find('fun ' + name + '(')
    return brace_from(src, i) if i >= 0 else ''


def js_fun(src, name):
    i = src.find('function ' + name + '(')
    return brace_from(src, i) if i >= 0 else ''


def nocomment(s):
    s = re.sub(r'/\*.*?\*/', '', s, flags=re.S)
    s = re.sub(r'(?m)//.*$', '', s)
    return s


print('v251 검사 — 🔒 이어폰 언어 방향 고정 + ⚠️ 확신도 낮은 단어 —', path)

# ======================================================================
print('\n[① 버전 · 공지 · i18n · esprima · assets]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 333', vc is not None and int(vc.group(1)) == 333, vc.group(1) if vc else '')
check('gradle versionName 1.0.133', vn is not None and vn.group(1) == '1.0.133', vn.group(1) if vn else '')
check('푸터 1.0.133', '<div class="footver">June bee Version 1.0.133</div>' in html)
check('여행비서 버전 표기 1.0.133', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.133<', html) is not None)
check('appVersion 7개 국어 = 1.0.133 · 1.0.133 정확히 9군데',
      re.search(r"appVersion:\{ko:'June bee Version 1\.0\.133'[^}]*es:'June bee Version 1\.0\.133'\}", html) is not None
      and html.count('1.0.133') == 9, str(html.count('1.0.133')))
cards = re.findall(r'✨ June bee v251 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v251 공지 카드 7개 국어 · 비한국어 6장 한글 0건',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)], str(len(cards)))
check('v251 공지가 각 언어 맨 위 (v250 카드보다 앞 · lang:\'<div class="ncard">…v251)',
      html.count('✨ June bee v251 ') == 7
      and html.find('✨ June bee v251 ') < html.find('✨ June bee v250 ')
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v333 " % lg) in html for lg in LANGS))
ko_card = cards[0] if cards else ''
check('v251 공지 한국어 — 언어 방향 고정 · 자동 감지 끄기 · ⚠️ 확신 · 0.70 · 틀렸을 수 있어요',
      all(k in ko_card for k in ['언어 방향 고정', '자동 감지 끄기', '확신', '0.70', '틀렸을 수 있어요', 'TV']), ko_card[:70])
en_card = cards[1] if len(cards) > 1 else ''
check('v251 공지 영어 — direction lock · auto-detect · confidence · 0.70',
      all(k.lower() in en_card.lower() for k in ['direction lock', 'auto-detect', 'confidence', '0.70']), en_card[:60])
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

# ---- v251 i18n 키 5개 × 7개 국어 ----
i18n_txt = cut('  var V215_I18N = {', '\n  };', html)
starts = [(m.start(), m.group(1)) for m in re.finditer(r"^\s{4}(\w+):\{", i18n_txt, re.M)]
rows = {}
for idx, (pos, k) in enumerate(starts):
    end = starts[idx + 1][0] if idx + 1 < len(starts) else len(i18n_txt)
    rows[k] = i18n_txt[pos:end]
V251_KEYS = ['v251DirLock', 'v251DirLockHint', 'v251DirLockOnToast', 'v251DirLockOffToast', 'v251LowConf']
bad = []
nohang = []
for k in V251_KEYS:
    body = rows.get(k, '')
    if not body:
        bad.append(k + '.missing')
        continue
    for lg in LANGS:
        mm = re.search(r"(?:^|[,{\s])%s:\s*'((?:[^'\\]|\\.)*)'" % lg, body, re.S)
        if not mm or not mm.group(1).strip():
            bad.append('%s.%s' % (k, lg))
        elif lg != 'ko' and HANGUL.search(mm.group(1)):
            nohang.append('%s.%s' % (k, lg))
check('V215_I18N v251 키 5개 × 7개 국어 완비', not bad, str(bad[:5]))
check('V215_I18N v251 비한국어 값에 한글 0건', not nohang, str(nohang[:4]))
check('v251LowConf — 7개 국어 모두 {w} 자리표시자 포함',
      all(('{w}' in rows.get('v251LowConf', '')) for _ in [0]) and rows.get('v251LowConf', '').count('{w}') == 7,
      str(rows.get('v251LowConf', '')[:90]))
check('v251 공지 한국어 — 이어폰 설정의 「🔒 언어 방향 고정」 · 「⚠️ 틀렸을 수 있어요」 예시',
      '🔒 언어 방향 고정' in ko_card and '⚠️ 틀렸을 수 있어요' in ko_card)

# ======================================================================
print('\n[② A) 🔒 이어폰 언어 방향 고정 — 마크업 · i18n · 함수]')
# ======================================================================
check('#v251DirLockChk 체크박스 (기본 unchecked · #v221EarSheet 안) · 라벨 id v251DirLockLab · 힌트 v251DirLockHint',
      '<input type="checkbox" id="v251DirLockChk">' in html
      and '<span id="v251DirLockLab">' in html
      and '<p id="v251DirLockHint">' in html
      and html.find('id="v221EarSheet"') < html.find('id="v251DirLockChk"') < html.find('<!-- ==== v163 🌤️')
      and 'id="v221EarCloseBtn"' not in html)
check('v251DirLockChk 는 checked 속성이 없다 (기본 OFF)', '<input type="checkbox" id="v251DirLockChk">' in html
      and '<input type="checkbox" id="v251DirLockChk" checked' not in html)
check('마크업 기본 문구 — 🔒 언어 방향 고정 (자동 감지 끄기)', '🔒 언어 방향 고정 (자동 감지 끄기)' in html)
check('상수 — V251_LS_EAR_DIRLOCK = \'jb251_ear_dirlock_v1\'', "var V251_LS_EAR_DIRLOCK = 'jb251_ear_dirlock_v1';" in html)
dl_on = nocomment(js_fun(html, 'v251DirLockOn'))
dl_set = nocomment(js_fun(html, 'v251SetDirLock'))
dl_chg = nocomment(js_fun(html, 'v251DirLockChange'))
dl_paint = nocomment(js_fun(html, 'v251PaintDirLock'))
check('v251DirLockOn — localStorage === \'1\' (기본 OFF) · v251SetDirLock — \'1\'/\'0\' 저장 + v221PaintEar',
      "return v221LsGet(V251_LS_EAR_DIRLOCK) === '1';" in dl_on
      and "v221LsSet(V251_LS_EAR_DIRLOCK, on ? '1' : '0'); v221PaintEar();" in dl_set)
check('v251DirLockChange — #v251DirLockChk.checked → v251SetDirLock · 켬/끔 토스트 (v251DirLockOnToast/OffToast)',
      "v215El('v251DirLockChk')" in dl_chg and 'v251SetDirLock(!!(c && c.checked))' in dl_chg
      and "v251DirLockOnToast" in dl_chg and "v251DirLockOffToast" in dl_chg)
check('v251PaintDirLock — 체크박스 반영 + v251DirLock / v251DirLockHint 글씨 갱신',
      "c.checked = v251DirLockOn();" in dl_paint and "v221SetTx('v251DirLockLab', v215T('v251DirLock'))" in dl_paint
      and "v221SetTx('v251DirLockHint', v215T('v251DirLockHint'))" in dl_paint)
paint_ear = nocomment(js_fun(html, 'v221PaintEar'))
check('v221PaintEar — v251PaintDirLock() 호출 (시트를 열 때 저장값 반영)', 'v251PaintDirLock();' in paint_ear)
wire = cut('(function v221Wire(){', '})();', html)
check('v221Wire — #v251DirLockChk change → v251DirLockChange · 초기 v251PaintDirLock()',
      "on('v251DirLockChk', 'change', v251DirLockChange);" in wire and 'v251PaintDirLock();' in wire)
ear_dir = nocomment(js_fun(html, 'v251EarDir'))
check('v251EarDir — 잠금 ON 이면 detect 없이 from=p[0] · to=p[1] · who=\'me\' · locked=true',
      "if(locked) return { from: p[0], to: p[1], who: 'me', det: p[0], locked: true };" in ear_dir)
check('v251EarDir — 잠금 OFF 면 v221DetectLang 결과 그대로: det===other → other→my(other) · det===my → my→other(me) · 그 외 det→my(other)',
      'var det = v221DetectLang(text);' in ear_dir
      and "if(det === other) return { from: other, to: my, who: 'other', det: det, locked: false };" in ear_dir
      and "if(det === my) return { from: my, to: other, who: 'me', det: det, locked: false };" in ear_dir
      and "return { from: det, to: my, who: 'other', det: det, locked: false };" in ear_dir
      and 'locked === undefined' in ear_dir and 'v251DirLockOn()' in ear_dir)

commit_src = nocomment(js_fun(html, 'v221EarCommit'))
check('v221EarCommit — v251EarDir(t, pair) 로 from/to/who 결정 · 예전 v221DetectLang 분기 제거',
      'var dir = v251EarDir(t, pair);' in commit_src
      and 'var from = dir.from, to = dir.to, who = dir.who;' in commit_src
      and 'var det = v221DetectLang(t);' not in commit_src
      and 'if(det === other)' not in commit_src)
check('v221EarCommit — 나머지 흐름 그대로: v230EarTurnChanged(from) · input.value=t · v221EarSpeak(tx, to, who) · detectTag from→to',
      'v230EarTurnChanged(cueLang254)' in commit_src and 'var cueLang254 = dir.locked ? v221DetectLang(t) : from;' in commit_src and 'input.value = t;' in commit_src
      and 'v221EarSpeak(tx, to, who)' in commit_src
      and "langInfo(from).name : from) + ' → ' + ((typeof langInfo === 'function') ? langInfo(to).name : to)" in commit_src)
listen_src = nocomment(js_fun(html, 'v221EarListen'))
check('v221EarListen ⚡ 미리보기 — 고정 방향(v251EarDir(pTxt250, pPair250)) 으로 v250PartialFeed · v221DetectLang 직접 호출 제거',
      'var pPair250 = v221Pair(), pDir250 = v251EarDir(pTxt250, pPair250);' in listen_src
      and 'v250PartialFeed(pTxt250, pDir250.from, pDir250.to);' in listen_src
      and 'pDet250' not in listen_src)
check('이어폰 듀얼 스트림(setEarphoneLangs) 그대로 — earStart·earListen 두 곳',
      'AND.setEarphoneLangs(__ep0[0], __ep0[1])' in nocomment(js_fun(html, 'v221EarStart'))
      and 'AND.setEarphoneLangs(earpair[0], earpair[1])' in listen_src)
check('window.jb251 공개 — dirLockOn/setDirLock/onDirLockChange/earDir · lowConf/confSet/confClear/onConf',
      'window.jb251 = {' in html and 'dirLockOn:v251DirLockOn, setDirLock:v251SetDirLock' in html
      and 'earDir:v251EarDir,' in html and 'confSet:v251ConfSet, confClear:v251ConfClear, onConf:v251OnConf' in html)
check('기본 OFF 안내 — q: 방향 잠금이 꺼져 있으면 v221EarCommit 은 지금까지와 똑같이 v221DetectLang 경로',
      'if(locked) return' in ear_dir and "if(locked === undefined) locked = v251DirLockOn();" in ear_dir)

# ======================================================================
print('\n[③ B) ⚠️ 확신도 낮은 단어 — DeepgramSpeech.kt / MainActivity.kt]')
# ======================================================================
IF = brace_from(DG_KT, DG_KT.find('interface Callback'))
check('DeepgramSpeech.Callback — onConfidence(lowWords: List<String>) {} 기본 구현 추가 (기존 5개 시그니처 그대로)',
      'fun onConfidence(lowWords: List<String>) {}' in IF
      and all(k in IF for k in ['fun onPartial(text: String)', 'fun onResult(text: String)',
                                'fun onNoSpeech()', 'fun onError(code: String, message: String)', 'fun onEnd()']))
check('상수 — v254: LOW_CONF_THRESHOLD = 0.60 · LOW_CONF_MAX_WORDS = 3 (0.70·6 은 남발)',
      'const val LOW_CONF_THRESHOLD = 0.60' in DG_KT and 'const val LOW_CONF_MAX_WORDS = 3' in DG_KT)
lcw = kt_fun(DG_KT, 'lowConfWords')
check('lowConfWords(words, threshold=LOW_CONF_THRESHOLD) — 빈 글자 건너뜀 · conf >= threshold 는 통과 · 대소문자 중복 제거 · 최대 LOW_CONF_MAX_WORDS',
      'fun lowConfWords(words: List<Pair<String, Double>>, threshold: Double = LOW_CONF_THRESHOLD): List<String>' in DG_KT
      and 'if (w.isEmpty()) continue' in lcw and 'if (p.second >= threshold) continue' in lcw
      and 'val k = w.lowercase()' in lcw and 'if (!seen.add(k)) continue' in lcw
      and 'if (out.size >= LOW_CONF_MAX_WORDS) break' in lcw)
st_cls = brace_from(DG_KT, DG_KT.find('private class Stream(val dgLang: String)'))
check('Stream — finalWords = ArrayList<Pair<String, Double>>() (최종 결과 낱말별 확신도)',
      'val finalWords = ArrayList<Pair<String, Double>>()' in st_cls)
HR = kt_fun(DG_KT, 'handleResults')
check('handleResults — words[] 파싱: optJSONArray("words") · word · confidence · is_final 일 때 st.finalWords.add(Pair(wd, …))',
      'val wordsArr = alt?.optJSONArray("words")' in HR
      and 'w.optString("word", "")' in HR and 'w.optDouble("confidence", 1.0)' in HR
      and 'st.finalWords.add(Pair(wd, if (wc.isNaN()) 1.0 else wc))' in HR
      and HR.find('wordsArr != null') > HR.find('if (isFinal)') and HR.find('st.finalWords.add') > HR.find('if (isFinal)'))
check('handleResults — 기존 transcript·is_final·speech_final·from_finalize 파싱 그대로',
      all(k in HR for k in ['optString("transcript"', 'optBoolean("is_final"', 'optBoolean("speech_final"', 'optBoolean("from_finalize"']))
RS = brace_from(DG_KT, DG_KT.find('private fun runSession(s: Session)'))
check('runSession — 고른 스트림(picked.first.finalWords)에서 lowConfWords 로 뽑아 onResult 직전에 callback.onConfidence(lowWords)',
      'lowConfWords(picked.first.finalWords)' in RS and 'callback.onConfidence(lowWords)' in RS
      and RS.find('callback.onConfidence(lowWords)') < RS.find('if (text.isBlank()) {'))
check('runSession — 기존 최종 결과 블록 그대로 (onNoSpeech / onResult / onEnd)',
      'if (text.isBlank()) {\n            callback.onNoSpeech()\n        } else {\n            callback.onResult(text)\n        }\n        callback.onEnd()' in RS)
check('runSession — 낮은 단어가 없으면 onConfidence 를 부르지 않는다 (lowWords.isNotEmpty())',
      'if (lowWords.isNotEmpty()) {' in RS and 'try { callback.onConfidence(lowWords) } catch (t: Throwable) { }' in RS)
sd = cut('private fun startDeepgram(gen: Int, langTag: String) {', 'private fun listenWithRecognizer', MAIN_KT)
check('MainActivity startDeepgram — pendingLowWords 선언 · onConfidence(lowWords) 는 저장만',
      'var pendingLowWords: List<String> = emptyList()' in sd
      and 'override fun onConfidence(lowWords: List<String>) {' in sd
      and 'pendingLowWords = lowWords' in sd)
check('MainActivity onResult — 에코면 pendingLowWords 비우고 버림 · 통과하면 srConf(words JSONArray) 를 srFinal 보다 먼저 emit',
      'if (low.isNotEmpty()) emit("srConf", "words" to org.json.JSONArray(low))' in sd
      and 'emit("srFinal", "text" to text, "why" to ds.lastCutWhy, "info" to ds.lastCutInfo)' in sd
      and sd.find('emit("srConf"') < sd.find('emit("srFinal", "text" to text, "why" to ds.lastCutWhy')
      and 'echoDropped = true\n                    pendingLowWords = emptyList()' in sd)

# ======================================================================
print('\n[④ B) ⚠️ 확신도 낮은 단어 — 화면(HTML · CSS · JS)]')
# ======================================================================
check('#v251Conf 요소 — 원문 입력칸 아래(.panel-foot 다음) · hidden 기본 · class v251conf',
      '<p id="v251Conf" class="v251conf" hidden></p>' in html
      and html.find('id="input"') < html.find('id="v251Conf"') < html.find('id="micBtn"'))
check('CSS — #v251Conf 작은 경고 줄 · [hidden] 숨김',
      '#v251Conf{margin:0 0 4px;font-size:12px;font-weight:800;color:#c2410c;line-height:1.4}' in html
      and '#v251Conf[hidden]{display:none}' in html)
check('상수 — v254: V251_LOW_CONF = 0.60 · v251ConfWords', 'var V251_LOW_CONF = 0.60;' in html and 'var v251ConfWords = [];' in html)
cclean = nocomment(js_fun(html, 'v251ConfClean'))
cset = nocomment(js_fun(html, 'v251ConfSet'))
cclr = nocomment(js_fun(html, 'v251ConfClear'))
ctxt = nocomment(js_fun(html, 'v251ConfText'))
cconf = nocomment(js_fun(html, 'v251OnConf'))
check('v251ConfClean — 빈 값 건너뜀 · 대소문자 중복 제거 · v254 최대 3개 · 문자열이면 쉼표로 나눔',
      "words = words.split(/[,，]/);" in cclean and 'if(!w) continue;' in cclean
      and 'if(seen[k]) continue;' in cclean and 'if(out.length >= 3) break;' in cclean)
check('v251ConfSet — 단어가 없으면 숨김(false) · 있으면 v215T(\'v251LowConf\', { w: list.join(\', \') }) · hidden=false',
      "var msg = v215T('v251LowConf', { w: list.join(', ') });" in cset
      and 'el.textContent = msg; el.hidden = false;' in cset
      and 'if(!list.length){' in cset and 'el.hidden = true; el.textContent = \'\';' in cset)
check('v251ConfSet/ConfClear — input / textarea.value 를 건드리지 않는다',
      'input' not in cset and 'textarea' not in cset and 'input' not in cclr and 'textarea' not in cclr)
check('v251ConfClear — v251ConfWords 비우고 hidden=true · textContent=\'\'',
      'v251ConfWords = [];' in cclr and 'el.hidden = true; el.textContent = \'\';' in cclr)
check('v251ConfText — 보이는 중일 때만 글자 반환 · v251OnConf({words}) — d.words (또는 d.w) 를 v251ConfSet',
      "(el && !el.hidden) ? String(el.textContent || '') : ''" in ctxt
      and "d && (d.words !== undefined ? d.words : d.w)" in cconf and 'v251ConfSet(w)' in cconf)
check('이벤트 배선 — __jbOn(\'srConf\', v251OnConf) · srStart(새 문장) → v251ConfClear()',
      "window.__jbOn('srConf', v251OnConf);" in html
      and "window.__jbOn('srStart', function(){ v251ConfClear(); });" in html)
check('지우기(resetTranslationState) · 입력 직접 수정(input 이벤트) · 빈 입력 translate 에서 v251ConfClear()',
      'v251ConfClear();' in nocomment(js_fun(html, 'resetTranslationState'))
      and "jbWireEl(input, 'input', function(){ pristine=false; autoGrow(); schedule(); try{ if(typeof v251ConfClear === 'function') v251ConfClear(); }catch(eC251in){} });" in html
      and 'v251ConfClear();' in cut("if(!rawQ){ showEmpty('번역이 여기에 나와요')", 'return; }', html))
check('모드 전환 — v221EarStart · v221EarStop · stopDialog · 자동 대화 시작(dialogBtn) 에서 v251ConfClear()',
      'v251ConfClear();' in nocomment(js_fun(html, 'v221EarStart'))
      and 'v251ConfClear();' in nocomment(js_fun(html, 'v221EarStop'))
      and 'v251ConfClear();' in nocomment(js_fun(html, 'stopDialog'))
      and 'v251ConfClear();' in cut("dialogBtn.addEventListener('click', function(){", 'function flipListen(){', html))

# ======================================================================
print('\n[⑤ quickjs — 방향 고정 ON/OFF 결정 · 확신도 표시]')
# ======================================================================
V251_JS = '\n'.join(js_fun(html, fn) for fn in
                    ['v251DirLockOn', 'v251EarDir', 'v221DetectLang', 'v221Pair',
                     'v251ConfEl', 'v251ConfClean', 'v251ConfText', 'v251ConfClear', 'v251ConfSet', 'v251OnConf']) + '\n'
HARNESS = r'''
var __store = {};
var localStorage = { getItem: function(k){ return Object.prototype.hasOwnProperty.call(__store, k) ? __store[k] : null; },
  setItem: function(k, v){ __store[k] = String(v); }, removeItem: function(k){ delete __store[k]; } };
var V251_LS_EAR_DIRLOCK = 'jb251_ear_dirlock_v1';
var v251ConfWords = [];
var __confEl = { hidden: true, textContent: '' };
function v215El(id){ return id === 'v251Conf' ? __confEl : null; }
function v215T(k, vars, dflt){
  var s = (k === 'v251LowConf') ? '⚠️ 틀렸을 수 있어요: {w}' : String(k);
  if(vars){ for(var p in vars) s = s.split('{' + p + '}').join(String(vars[p])); }
  return s;
}
var __pair = ['ko', 'en'];
function getDialogPair(){ return __pair; }
function v221LsGet(k){ try{ return localStorage.getItem(k); }catch(e){ return null; } }
var __painted = 0;
function v221PaintEar(){ __painted++; return true; }
var input = { value: '감 삼각' };
'''
TESTS = r'''
var o = {};
/* 1) 기본 OFF */
o.def = v251DirLockOn();
/* 2) OFF — 자동 감지: TV 영어가 섞이면 뒤집힌다 (지금까지의 동작) */
__pair = ['ko', 'en'];
o.unlockedEn = v251EarDir('Hello there', ['ko', 'en']);
o.unlockedKo = v251EarDir('안녕하세요', ['ko', 'en']);
/* 3) ON — TV 영어·한국어 모두 위에서 고른 ko→en 고정 · who='me' */
o.lockedEn = v251EarDir('Hello there', ['ko', 'en'], true);
o.lockedKo = v251EarDir('안녕하세요', ['ko', 'en'], true);
o.lockedEnPair = v251EarDir('안녕하세요', ['en', 'ko'], true);
o.unlockedEnPairKo = v251EarDir('안녕하세요', ['en', 'ko']);
/* 4) 저장값 '1' 이면 locked 인자를 안 줘도 고정 */
__store[V251_LS_EAR_DIRLOCK] = '1';
o.onAfterStore = v251DirLockOn();
o.autoLockedEn = v251EarDir('Hello there', ['ko', 'en']);
__store[V251_LS_EAR_DIRLOCK] = '0';
o.offAfterStore = v251DirLockOn();
o.autoUnlockedEn = v251EarDir('Hello there', ['ko', 'en']);
/* 5) 확신도 표시 */
__confEl.hidden = true; __confEl.textContent = '';
o.set1 = v251ConfSet(['감삼각', '누계약']);
o.text1 = v251ConfText();
o.hidden1 = __confEl.hidden;
o.words1 = v251ConfWords.slice();
o.inputUnchanged1 = input.value;
o.onConf1 = v251OnConf({ words: ['Appreciation'] });
o.text2 = v251ConfText();
o.words2 = v251ConfWords.slice();
o.inputUnchanged2 = input.value;
o.dedupe = v251ConfClean(['a', 'A', 'b', '', '  ', 'b', 'c']);
o.setEmpty = v251ConfSet([]);
o.hidden3 = __confEl.hidden;
o.text3 = v251ConfText();
o.setAgain = v251ConfSet(['X']);
o.clear = v251ConfClear();
o.hidden4 = __confEl.hidden;
o.words4 = v251ConfWords.slice();
o.text4 = v251ConfText();
o.onConfEmpty = v251OnConf({ words: [] });
o.hidden5 = __confEl.hidden;
JSON.stringify(o);
'''
try:
    ctx = quickjs.Context()
    ctx.eval(HARNESS)
    ctx.eval(V251_JS)
    o = json.loads(ctx.eval(TESTS))
    d_en = o.get('unlockedEn') or {}
    d_ko = o.get('unlockedKo') or {}
    l_en = o.get('lockedEn') or {}
    l_ko = o.get('lockedKo') or {}
    l_enpair = o.get('lockedEnPair') or {}
    u_enpair = o.get('unlockedEnPairKo') or {}
    check('quickjs: 기본값 OFF (저장값 없음 → v251DirLockOn false)',
          o.get('def') is False and o.get('onAfterStore') is True and o.get('offAfterStore') is False)
    check('quickjs: OFF — 영어 문장이면 det=en=other 로 뒤집힘 (en→ko · who=other) · 한국어면 ko→en · who=me (종전 그대로)',
          d_en.get('from') == 'en' and d_en.get('to') == 'ko' and d_en.get('who') == 'other' and d_en.get('locked') is False
          and d_ko.get('from') == 'ko' and d_ko.get('to') == 'en' and d_ko.get('who') == 'me' and d_ko.get('locked') is False,
          str([d_en, d_ko]))
    check('quickjs: ON — TV 영어가 섞여도 from/to 가 뒤집히지 않는다 (ko→en · who=me · locked=true) · 한국어도 ko→en · who=me',
          l_en.get('from') == 'ko' and l_en.get('to') == 'en' and l_en.get('who') == 'me' and l_en.get('locked') is True
          and l_ko.get('from') == 'ko' and l_ko.get('to') == 'en' and l_ko.get('who') == 'me' and l_ko.get('locked') is True,
          str([l_en, l_ko]))
    check('quickjs: ON · 쌍이 en→ko 면 고정도 en→ko (한국어 문장이어도) · OFF 면 한국어는 other 로 뒤집힘 (ko→en · who=other)',
          l_enpair.get('from') == 'en' and l_enpair.get('to') == 'ko' and l_enpair.get('who') == 'me'
          and u_enpair.get('from') == 'ko' and u_enpair.get('to') == 'en' and u_enpair.get('who') == 'other',
          str([l_enpair, u_enpair]))
    check('quickjs: 저장값 \'1\' 이면 locked 인자 없이도 고정 방향 (autoLockedEn ko→en) · \'0\' 이면 자동 감지 (en→ko)',
          o.get('autoLockedEn', {}).get('from') == 'ko' and o.get('autoLockedEn', {}).get('locked') is True
          and o.get('autoUnlockedEn', {}).get('from') == 'en' and o.get('autoUnlockedEn', {}).get('locked') is False,
          str([o.get('autoLockedEn'), o.get('autoUnlockedEn')]))
    check('quickjs: v251ConfSet — 보이는 경고 「⚠️ 틀렸을 수 있어요: 감삼각, 누계약」 · hidden=false · 단어 저장 · 입력칸 값 그대로',
          o.get('set1') is True and o.get('text1') == '⚠️ 틀렸을 수 있어요: 감삼각, 누계약'
          and o.get('hidden1') is False and o.get('words1') == ['감삼각', '누계약']
          and o.get('inputUnchanged1') == '감 삼각', str([o.get('text1'), o.get('hidden1'), o.get('inputUnchanged1')]))
    check('quickjs: v251OnConf({words}) — 다음 문장 단어로 교체 (⚠️ 틀렸을 수 있어요: Appreciation) · 입력칸 그대로',
          o.get('onConf1') is True and o.get('text2') == '⚠️ 틀렸을 수 있어요: Appreciation'
          and o.get('words2') == ['Appreciation'] and o.get('inputUnchanged2') == '감 삼각', str(o.get('text2')))
    check('quickjs: v251ConfClean — 빈 값 건너뜀 · 대소문자 중복 제거 (a,A,b,c)',
          o.get('dedupe') == ['a', 'b', 'c'], str(o.get('dedupe')))
    check('quickjs: 빈 목록 → 숨김(false · hidden=true · 글자 없음) · ConfidenceClear → 숨김 · 단어 비움',
          o.get('setEmpty') is False and o.get('hidden3') is True and o.get('text3') == ''
          and o.get('setAgain') is True and o.get('clear') is True and o.get('hidden4') is True
          and o.get('words4') == [] and o.get('text4') == '' and o.get('hidden5') is True,
          str([o.get('hidden3'), o.get('hidden4'), o.get('text4')]))
except Exception as e:
    check('quickjs: 방향 고정 · 확신도 표시 실행', False, str(e)[:300])

# ======================================================================
print('\n[⑥ DeepgramSpeech.lowConfWords · words[] 파싱 — Python 복제로 경계 검사]')
# ======================================================================
def low_conf_words(words, threshold=0.60, maxw=3):
    out, seen = [], set()
    for w, c in words:
        w = w.strip()
        if not w:
            continue
        if c >= threshold:
            continue
        k = w.lower()
        if k in seen:
            continue
        seen.add(k)
        out.append(w)
        if len(out) >= maxw:
            break
    return out


check('lowConfWords 복제 — v254 0.60 미만만: 감삼각(0.41)·누계약(0.52)·아슬아슬(0.59) → 3개 · 경계 0.60 은 제외 · 0.61 도 제외',
      low_conf_words([('감삼각', 0.41), ('누계약', 0.52), ('틀리지않은', 0.60), ('아슬아슬', 0.59), ('괜찮은단어', 0.61)]) == ['감삼각', '누계약', '아슬아슬'])
check('lowConfWords 복제 — 빈 글자·대소문자 중복 제거 · v254 최대 3개',
      low_conf_words([('', 0.1), ('A', 0.2), ('a', 0.3), ('b', 0.2), ('c', 0.2), ('d', 0.2), ('e', 0.2), ('f', 0.2), ('g', 0.2)])
      == ['A', 'b', 'c'])
check('lowConfWords 복제 — 모두 높으면 빈 목록 (onConfidence 를 아예 부르지 않는다)',
      low_conf_words([('Hello', 0.98), ('world', 0.91)]) == [])
check('runSession — lowWords.isNotEmpty() 일 때만 onConfidence → onResult (낮은 단어가 없으면 srConf 이벤트 없음)',
      'val lowWords: List<String> = if (picked != null) {' in RS
      and 'synchronized(s.lock) { lowConfWords(picked.first.finalWords) }' in RS
      and 'if (lowWords.isNotEmpty()) {' in RS)
check('MainActivity — srConf 는 "words" 키 (JSONArray) · JS v251OnConf 는 d.words 를 읽는다',
      '"words" to org.json.JSONArray(low)' in sd and 'd.words !== undefined ? d.words : d.w' in html)

# ======================================================================
print('\n결과: %d개 검사 중 %d개 실패' % (checks[0], len(fails)))
if fails:
    print('FAILED: ' + ', '.join(fails))
    sys.exit(1)
print('ALL PASS')
