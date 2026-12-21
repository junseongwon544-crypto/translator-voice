# -*- coding: utf-8 -*-
"""v301 검사 — June bee v301 (1.0.111) 🇨🇳 네이티브 오프라인 zh 정규화 · 🎙️ Whisper 인사말 환각 필터 · 🚫 오프라인 미지원 34개 언어 안내

  ① 버전 301 / 1.0.111 · v301 공지 7개 국어 맨 위 · 9개 모듈 assets SHA-256 · esprima · index.html ≤ 4.29MB
  ② MainActivity.kt — mlkitLangCode(z h·zh-* → zh) 헬퍼 · downloadModel·checkPackStatus·prepareModel·translate
     전부 정규화 코드 사용 · checkPackStatus 미지원 → translate "unsupported" · 직접 fromLanguageTag 호출은 헬퍼 안에만
  ③ whisper_jni.cpp — is_noise_text 에서 정상 인사말(감사합니다·고맙습니다·Thank you) 제거 ·
     is_greeting_text/is_repeat_token_text 추가 · no_speech_prob > 0.30 || audio_ms < 600 || 되풀이 일 때만 버림
     (C++ 목록·조건을 파이썬으로 그대로 옮겨 시뮬레이션)
  ④ index.html — v301MlkitCode(59개 ML Kit 언어 · zh-CN/zh-TW→zh · 미지원 34개 null) ·
     translateQ/prepareModel/photoWarmModel/팩 모달/다운로드 전부 정규화 코드 ·
     오프라인 실패 분기(offline_pack_unsupported / offline_pack_missing) → 7개 국어 정확한 안내 ·
     팩 모달 미지원 배지·버튼 잠금·목록 표시 · zh-TW 간체 모델 안내(7개 국어 · 비한국어 한글 0)
  ⑤ quickjs — V301_T 7개 국어 · v301MlkitCode · 앱 92개 언어 중 지원 58 / 미지원 34

  python3 tests/v301_native_offline_zh_whisper_and_packs.py
"""
import hashlib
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
raw_html = open(path, encoding='utf-8').read()
html = raw_html
try:
    import v290_testlib as _v290tl
    html = _v290tl.inline_modules(html)
except Exception:
    pass

ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
GRADLE_TXT = open(os.path.join(ROOT, 'android', 'app', 'build.gradle.kts'), encoding='utf-8').read()
KT_PATH = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon',
                       'translatorvoice', 'MainActivity.kt')
CPP_PATH = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'cpp', 'whisper_jni.cpp')
KT = open(KT_PATH, encoding='utf-8').read()
CPP = open(CPP_PATH, encoding='utf-8').read()
LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uac00-\ud7af]')
VER = '1.0.111'
MODULES = ['v160-i18n.js', 'jb215-i18n.js', 'notices.js', 'jb215-data.js', 'help.js', 'tips.js',
           'v234-drawer.js', 'v281-hub.js', 'v238-v279.js']
fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-112s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-112s %s' % (name, detail))


def cut(a, b, src=None, start=0):
    src = html if src is None else src
    i = src.find(a, start)
    if i < 0:
        return ''
    j = src.find(b, i + len(a))
    return src[i:j] if j >= 0 else src[i:]


def brace_src(src, at):
    i = src.find(at)
    if i < 0:
        return ''
    j = src.find('{', i)
    if j < 0:
        return ''
    depth = 0
    k = j
    while k < len(src):
        c = src[k]
        if c == '{':
            depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0:
                return src[i:k + 1]
        k += 1
    return src[i:]


def func_src(src, name, kind='function '):
    at = kind + name + '('
    return brace_src(src, at) if src.find(at) >= 0 else ''


def mod(name):
    fp = os.path.join(ROOT, 'modules', name)
    return open(fp, encoding='utf-8').read() if os.path.exists(fp) else ''


def sha(fp):
    return hashlib.sha256(open(fp, 'rb').read()).hexdigest()


# ======================================================================
print('\n[① 버전 301 / 1.0.111 · v301 공지 7개 국어 · 자산 SHA · esprima · 4.29MB]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 311 · versionName 1.0.111',
      vc is not None and int(vc.group(1)) == 311 and vn is not None and vn.group(1) == VER,
      (vc.group(1) if vc else '') + '/' + (vn.group(1) if vn else ''))
check('1.0.111 정확히 9군데(푸터 2 + appVersion 7) · 1.0.100 잔존 0 · 폴백/상수 301',
      html.count(VER) == 9 and html.count('1.0.100') == 0
      and "ver = '1.0.' + '111'" in html
      and "var V265_VERSION = '1.0.' + '111', V265_VERSION_CODE = 311;" in html
      and 'June bee Version 1.0.111' in html and mod('v160-i18n.js').count('1.0.111') == 7,
      str(html.count(VER)))
size_b = os.path.getsize(path)
check('index.html 4.29MB(4,290,000B) 이하 · 4.3MB 이하', size_b <= 4300000 and size_b <= 4290000, str(size_b))
check('assets/index.html SHA-256 일치', os.path.exists(os.path.join(ASSETS, 'index.html'))
      and sha(path) == sha(os.path.join(ASSETS, 'index.html')))
bad_mod = [m for m in MODULES if not os.path.exists(os.path.join(ASSETS, 'modules', m))
           or sha(os.path.join(ROOT, 'modules', m)) != sha(os.path.join(ASSETS, 'modules', m))]
check('9개 모듈 assets SHA-256 일치', not bad_mod, str(bad_mod))
blocks = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js, err_js = True, ''
for bi, b in enumerate(blocks):
    if not b.strip():
        continue
    try:
        esprima.parseScript(b)
    except Exception as e:  # noqa: BLE001
        ok_js, err_js = False, 'block %d: %s' % (bi, str(e)[:140])
        break
check('esprima — 인라인 스크립트 문법 통과 (%d블록)' % len(blocks), ok_js, err_js)
bad_m = []
for m in MODULES:
    try:
        esprima.parseScript(mod(m))
    except Exception as e:  # noqa: BLE001
        bad_m.append(m + ':' + str(e)[:60])
check('esprima — 9개 모듈 문법 통과', not bad_m, str(bad_m))
cards = re.findall(r'✨ June bee v301 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v301 공지 7개 국어 · 비한국어 한글 0건 · 한국어에 zh·Whisper·34개·안내 핵심어',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)]
      and all(k in cards[0] for k in ['중국어', 'zh', '음성인식', '감사합니다', '34개', '오프라인 팩 미지원', '7개 국어']),
      str(len(cards)))
check('v301 카드가 각 언어 noticeBody 맨 위 · 순서 v301 < v300 < v299',
      all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v311 " % lg) in html for lg in LANGS[1:])
      and "noticeBody:{ko:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v311 업데이트" in html
      and html.find('✨ June bee v311 ') < html.find('✨ June bee v300 ') < html.find('✨ June bee v299 '))

# ======================================================================
print('\n[② MainActivity.kt — ML Kit zh 정규화 헬퍼 · 호출부 전반 적용]')
# ======================================================================
helper = brace_src(KT, 'private fun mlkitLangCode(')
check('mlkitLangCode 헬퍼 존재 — zh·zh-* → TranslateLanguage.CHINESE · 나머지는 fromLanguageTag',
      ".replace('_', '-')" in helper and 'lowercase(Locale.ROOT)' in helper
      and 'low == "zh" || low.startsWith("zh-")' in helper
      and 'return TranslateLanguage.CHINESE' in helper
      and 'return TranslateLanguage.fromLanguageTag(raw)' in helper, str(len(helper)))
check('TranslateLanguage.fromLanguageTag 직접 호출은 헬퍼 안에만 있다 (호출부 전부 mlkitLangCode)',
      KT.count('TranslateLanguage.fromLanguageTag(') == 1 and helper.count('TranslateLanguage.fromLanguageTag(') == 1,
      str(KT.count('TranslateLanguage.fromLanguageTag(')))
dm = cut('fun downloadModel(langCode: String)', 'JavascriptInterface', KT) or \
     brace_src(KT, 'fun downloadModel(langCode: String)')
check('downloadModel — mlkitLangCode(langCode) · null 이면 unsupported 이벤트 · ensurePack(code, true)',
      'val code = mlkitLangCode(langCode)' in dm and 'TranslateLanguage.fromLanguageTag(langCode)' not in dm
      and '"message" to "unsupported"' in dm and 'ensurePack(code, true)' in dm)
cps = brace_src(KT, 'fun checkPackStatus(langCode: String?')
check('checkPackStatus — val modelCode = mlkitLangCode(lang) · null 이면 reply("unsupported") · Builder(modelCode)',
      'val modelCode = mlkitLangCode(lang)' in cps and 'if (modelCode == null)' in cps
      and 'reply("unsupported")' in cps and 'TranslateRemoteModel.Builder(modelCode).build()' in cps
      and 'TranslateRemoteModel.Builder(lang)' not in cps)
pm = brace_src(KT, 'fun prepareModel(from: String, to: String)')
check('prepareModel — mlkitLangCode(from/to) 두 곳 모두 정규화',
      'val src = mlkitLangCode(from)' in pm and 'val tgt = mlkitLangCode(to)' in pm
      and 'fromLanguageTag' not in pm)
tr = brace_src(KT, 'fun translate(text: String, from: String, to: String, reqId: String)')
check('translate(translateText) — mlkitLangCode(from/to) · unsupported 이벤트 · src == tgt 이면 원문 반환',
      'val src = mlkitLangCode(from)' in tr and 'val tgt = mlkitLangCode(to)' in tr
      and '"error" to "unsupported"' in tr and 'if (src == tgt)' in tr and 'fromLanguageTag' not in tr)
check('mlkitLangCode 주석에 zh-TW 간체 모델 정책 · 미지원 34개 언어 안내',
      'zh-TW' in KT and '간체(zh) 모델로 처리' in KT and '34개' in KT
      and 'private fun mlkitLangCode(tag: String?): String?' in KT)

# ======================================================================
print('\n[③ whisper_jni.cpp — 정상 인사말은 실제 말이면 살림 (무음 환각만 버림)]')
# ======================================================================
noise_src = cut('static const char * noise[] = {', '};', CPP)
# C++ 주석을 걷어 낸 뒤 문자열 리터럴만 추출 (주석 안의 인사말 예시는 배열에 없다)
noise_code = '\n'.join(re.sub(r'//.*$', '', ln) for ln in noise_src.split('\n'))
noise_list = []
for mm in re.finditer(r'"((?:[^"\\]|\\.)*)"', noise_code):
    noise_list.append(mm.group(1))
g_src = cut('static const char * greetings[] = {', '};', CPP)
greet_code = '\n'.join(re.sub(r'//.*$', '', ln) for ln in g_src.split('\n'))
greet_list = []
for mm in re.finditer(r'"((?:[^"\\]|\\.)*)"', greet_code):
    greet_list.append(mm.group(1))
check('무조건 환각 목록(noise[])에서 정상 인사말 4종 제거 — 감사합니다·고맙습니다·Thank you·Thank you.',
      all(x not in noise_list for x in ['감사합니다', '고맙습니다', '감사합니다.', '고맙습니다.', 'Thank you.', 'Thank you'])
      and 'noise[]' in CPP and len(noise_list) >= 40, str(len(noise_list)))
check('무조건 목록은 그대로 유지 — [BLANK_AUDIO] · MBC 뉴스 · 구독과 좋아요 · Thanks for watching. · Thank you for watching.',
      all(x in noise_list for x in ['[BLANK_AUDIO]', 'MBC 뉴스', '구독과 좋아요', 'Thanks for watching.',
                                    'Thank you for watching.', 'Please subscribe.']))
check('is_greeting_text — 감사합니다/고맙습니다/Thank you(+. · !) 목록 분리',
      'static bool is_greeting_text' in CPP
      and all(x in greet_list for x in ['감사합니다', '고맙습니다', 'Thank you', 'Thank you.', 'Thank you!'])
      and 'static bool is_repeat_token_text' in CPP)
check('nativeTranscribe — max_no_speech · audio_ms · repeated 조건으로 인사말을 버림',
      'float max_no_speech = 0.0f;' in CPP and 'if (no_speech > max_no_speech) max_no_speech = no_speech;' in CPP
      and 'const int audio_ms = (int) std::lround(secs * 1000.0);' in CPP
      and 'const bool repeated = (folded.size() != raw_out.size()) || is_repeat_token_text(raw_out);' in CPP
      and 'if (max_no_speech > 0.30f || audio_ms < 600 || repeated)' in CPP
      and 'if (is_greeting_text(out))' in CPP and 'LOGI("greeting kept' in CPP and 'LOGI("greeting dropped' in CPP)


def c_norm(t):
    out = []
    for ch in t:
        if ch in '.,!?"\' \t\n\r-':
            continue
        # norm_text 는 ASCII 를 tolower 한다 (UTF-8 바이트는 그대로)
        out.append(ch.lower() if ch.isascii() else ch)
    return ''.join(out)


def c_is_noise(t):
    n = c_norm(t)
    if not n:
        return True
    for x in noise_list:
        if t == x or n == c_norm(x):
            return True
    if len(n) >= 6:
        for ln in range(2, 9):
            if ln * 2 > len(n):
                break
            if len(n) % ln:
                continue
            unit = n[:ln]
            if unit * (len(n) // ln) == n:
                return True
    return False


def c_is_greet(t):
    n = c_norm(t)
    if not n:
        return False
    return any(t == x or n == c_norm(x) for x in greet_list)


def c_repeat_token(t):
    n = c_norm(t)
    if len(n) < 4:
        return False
    for ln in range(2, 9):
        if ln * 2 > len(n):
            break
        if len(n) % ln == 0 and n[:ln] * (len(n) // ln) == n:
            return True
    return False


def c_final(out, raw_out, no_speech, audio_ms, folded_changed=False):
    """nativeTranscribe 의 마지막 판정을 그대로 옮긴 시뮬레이션. True = 살림."""
    if c_is_noise(out):
        return False
    if c_is_greet(out):
        repeated = folded_changed or c_repeat_token(raw_out)
        if no_speech > 0.30 or audio_ms < 600 or repeated:
            return False
    return True


check('시뮬: "감사합니다" 실제 말(no_speech 0.05 · 1.2초) → 살림 · "고맙습니다" · "Thank you" · "Thank you." 도 살림',
      c_final('감사합니다', '감사합니다', 0.05, 1200) is True
      and c_final('고맙습니다', '고맙습니다', 0.10, 900) is True
      and c_final('Thank you', 'Thank you', 0.02, 1500) is True
      and c_final('Thank you.', 'Thank you.', 0.20, 800) is True
      and c_final('감사합니다.', '감사합니다.', 0.05, 1000) is True)
check('시뮬: 저신뢰(no_speech 0.35) · 너무 짧음(audio 500ms) · 되풀이(감사합니다감사합니다 / 접기 발생) → 버림',
      c_final('감사합니다', '감사합니다', 0.35, 1200) is False
      and c_final('감사합니다', '감사합니다', 0.10, 500) is False
      and c_final('감사합니다', '감사합니다감사합니다', 0.05, 1200) is False
      and c_final('감사합니다.', '감사합니다. 감사합니다.', 0.05, 1200, folded_changed=True) is False
      and c_final('Thank you', 'Thank you Thank you', 0.05, 1200, folded_changed=True) is False)
check('시뮬: 무조건 환각은 그대로 버림 — [BLANK_AUDIO] · MBC 뉴스 · Thanks for watching. · 구독과 좋아요',
      c_final('[BLANK_AUDIO]', '[BLANK_AUDIO]', 0.0, 2000) is False
      and c_final('MBC 뉴스', 'MBC 뉴스', 0.0, 2000) is False
      and c_final('Thanks for watching.', 'Thanks for watching.', 0.0, 2000) is False
      and c_final('구독과 좋아요', '구독과 좋아요', 0.0, 2000) is False)
check('시뮬: 인사말이 아닌 일반 문장은 그대로 통과(no_speech 0.1) · 0.30 초과 시 기존 0.45 세그먼트 컷은 유지',
      c_final('오늘 정말 감사합니다 여러분', '오늘 정말 감사합니다 여러분', 0.20, 1500) is True
      and 'if (no_speech > 0.45f)' in CPP and 'if (no_speech > 0.45f)' in CPP)

# ======================================================================
print('\n[④ index.html — v301MlkitCode · 오프라인 실패 분기 · 팩 모달 미지원 34개 안내 · zh-TW 정책]')
# ======================================================================
mkl = func_src(raw_html, 'v301MlkitCode')
check('v301MlkitCode — zh·zh-* → zh · 별칭 iw/in/nb · V301_MLKIT_LANGS 59개 목록 검사',
      "c === 'zh' || c.indexOf('zh-') === 0" in mkl and "return 'zh'" in mkl
      and "c === 'iw'" in mkl and 'V301_MLKIT_LANGS.indexOf(c)' in mkl and 'return null' in mkl)
langs_lit = cut('var V301_MLKIT_LANGS = [', '];', html)
check('V301_MLKIT_LANGS — 59개 · zh 포함 · zh-CN/zh-TW 없음',
      langs_lit.count("'") >= 118 and "'zh'" in langs_lit and "'zh-CN'" not in langs_lit
      and "'zh-TW'" not in langs_lit and langs_lit.count("','") + 1 == 59,
      str(langs_lit.count("','") + 1))

tq = cut('function translateQ(q, from, to, allowAi, onUpgrade){', 'function webTranslateQ(', raw_html)
check('translateQ — mf/mt = v301MlkitCode(f/t) · AND.prepare(mf, mt) · AND.translateText(v278q, mf, mt)',
      'var mf = v301MlkitCode(f), mt = v301MlkitCode(t);' in tq
      and 'AND.prepare && mf && mt) AND.prepare(mf, mt)' in tq
      and "if(!mf || !mt) return Promise.reject(new Error('device_unsupported'));" in tq
      and 'return AND.translateText(v278q, mf, mt).then(function(txt){' in tq
      and 'AND.translateText(v278q, f, t)' not in tq)
check('translateQ 오프라인 실패 분기 — 미지원 → offline_pack_unsupported · 그 외 → offline_pack_missing',
      "throw new Error('offline_pack_unsupported')" in tq and "throw new Error('offline_pack_missing')" in tq
      and "if(em === 'device_unsupported' || em === 'unsupported')" in tq)
rt = cut('function runTranslate(q, from, to, flipped, doSpeak, mySeq){', 'function schedule(){', raw_html)
check('runTranslate 오류 분기 — offline_pack_unsupported → v301T(offlinePackUnsupported) · offline_pack_missing·model:·timeout → v301T(offlinePackNeeded)',
      "em301 === 'offline_pack_unsupported' || em301 === 'device_unsupported' || em301 === 'unsupported'" in rt
      and "v301T('offlinePackUnsupported')" in rt
      and "em301 === 'offline_pack_missing' || em301 === 'device_empty' || em301 === 'timeout' || em301.indexOf('model:') === 0" in rt
      and "v301T('offlinePackNeeded')" in rt
      and "em301 === 'offline'" in rt)

pack = cut('var mPackLangSel = $(\'mPackLangSel\')', 'if(proBtn){', raw_html)
check('팩 모달 — 미지원 언어 배지·버튼 잠금·안내(v301T packUnsupported/packUnsupportedNote) · 목록에도 미지원 표시',
      "var mk = v301MlkitCode(mm);" in pack and "trBtn.disabled = true" in pack
      and "v301T('packUnsupported')" in pack and "v301T('packUnsupportedNote')" in pack
      and "return (v301MlkitCode(it.mm) ? base : base + ' · ' + v301T('packUnsupported'));" in pack)
check('팩 모달 — d.translate === "unsupported" 도 미지원 처리 · checkPackStatus(mm) 앱 언어 코드 그대로(Kotlin ttsStateFor 가 zh-TW·tl·pt 처리)',
      "var trUnsup = (!mk) || d.translate === 'unsupported';" in pack
      and 'AND.checkPackStatus(mm).then(function(d){' in pack)
check('팩 모달 — zh-TW는 간체(zh) 모델 안내(v301T zhTwModel) · 다운로드 chosenMk · ko 는 그대로',
      "if(mm === 'zh-TW') trTxt += ' · ' + v301T('zhTwModel');" in pack
      and 'var chosenMk = v301MlkitCode(chosenMm);' in pack
      and 'if(chosenMk !== \'ko\') AND.downloadModel(chosenMk);' in pack
      and 'AND.downloadModel(chosenMm)' not in pack)
fall = cut("var want = ['ko', langInfo(pair[0]).mm, langInfo(pair[1]).mm];", 'packSay(', raw_html)
check('오프라인팩 버튼 폴백 — 미지원 언어는 다운로드 건너뜀 · 정규화 코드(wmk)로 downloadModel',
      'var wmk = v301MlkitCode(want[i]);' in fall and 'if(!wmk) continue;' in fall
      and 'AND.downloadModel(wmk);' in fall and 'AND.downloadModel(want[i])' not in fall)
pw = cut('function photoWarmModel(from, to){', '// ----------', raw_html)
check('photoWarmModel — prepare 전 정규화(v301MlkitCode) · 미지원이면 건너뜀',
      'var pf = v301MlkitCode(langInfo(from).mm || from), pt = v301MlkitCode(langInfo(to).mm || to);' in pw
      and 'AND.prepare && pf && pt) AND.prepare(pf, pt);' in pw)

# ======================================================================
print('\n[⑤ quickjs — V301_T 7개 국어 · v301MlkitCode · 92개 언어 지원 58 / 미지원 34]')
# ======================================================================
V301 = brace_src(html, 'var V301_T = {') + '\n' + cut('var V301_MLKIT_LANGS = [', '];', html) + '];\n' \
       + func_src(raw_html, 'v300UiLang') + '\n' + mkl + '\n' + func_src(raw_html, 'v301T')
ctx_src = (cut('var LANGS = [', '];', raw_html) + '];\n' + cut('var ALL_LANGS = [', '];', raw_html) + '];\n' + V301
           + r'''
var uiLang = 'ko';
function v160LangCode(c){ return c; }
var out = { bad: 0, keys: 0, es: {}, ko: {} };
var KS = ['packUnsupported','packUnsupportedNote','offlinePackUnsupported','offlinePackNeeded','zhTwModel'];
for (var i = 0; i < KS.length; i++) {
  var row = V301_T[KS[i]] || {}; out.keys++;
  for (var j = 0; j < 7; j++) {
    var lg = ['ko','en','ja','zh','th','vi','es'][j];
    if (!row[lg]) out.bad++;
    else if (lg !== 'ko' && /[\uac00-\ud7af]/.test(row[lg])) out.bad++;
  }
}
uiLang = 'es'; out.es.unsup = v301T('packUnsupported'); out.es.need = v301T('offlinePackNeeded'); out.es.zhTw = v301T('zhTwModel');
uiLang = 'ko'; out.ko.unsup = v301T('packUnsupported'); out.ko.need = v301T('offlinePackNeeded');
uiLang = 'en'; out.en = v301T('offlinePackUnsupported');
out.code = {};
var T = ['zh','zh-CN','zh-TW','ZH_tw','ko','en','ja','he','tl','no','km','lo','mn','my','sr','bs','eu'];
for (var i = 0; i < T.length; i++) out.code[T[i]] = v301MlkitCode(T[i]);
var all = LANGS.concat(ALL_LANGS), sup = 0, unsup = [], seen = {};
for (var i = 0; i < all.length; i++) {
  var mm = all[i].mm; if (!mm || seen[mm]) continue; seen[mm] = 1;
  if (v301MlkitCode(mm)) sup++; else unsup.push(mm);
}
out.total = Object.keys(seen).length; out.sup = sup; out.unsup = unsup;
JSON.stringify(out);
''')
try:
    q = json.loads(quickjs.Context().eval(ctx_src))
except Exception as e:  # noqa: BLE001
    q = {'err': str(e)[:300]}

check('V301_T — 5개 키 × 7개 국어 모두 채워짐 · 비한국어 한글 0건 · es/ko/en 값 확인',
      q.get('keys') == 5 and q.get('bad') == 0
      and 'disponible' in (q.get('es', {}).get('unsup') or '')
      and '자세한' not in (q.get('es', {}).get('need') or '')
      and (q.get('ko', {}).get('unsup') or '').startswith('🚫 오프라인 팩 미지원')
      and 'Ajustes' in (q.get('es', {}).get('need') or '')
      and (q.get('en') or '').startswith('📡 You are offline'), str(q.get('bad')))
check('quickjs: v301MlkitCode — zh-CN/zh-TW/ZH_tw → zh · ko/en/ja/he/tl/no 그대로 · km·lo·mn·my 등 null',
      q.get('code', {}).get('zh-CN') == 'zh' and q.get('code', {}).get('zh-TW') == 'zh'
      and q.get('code', {}).get('ZH_tw') == 'zh' and q.get('code', {}).get('ko') == 'ko'
      and q.get('code', {}).get('en') == 'en' and q.get('code', {}).get('he') == 'he'
      and q.get('code', {}).get('tl') == 'tl'
      and all(q.get('code', {}).get(x) is None for x in ['km', 'lo', 'mn', 'my', 'sr', 'bs', 'eu']),
      str(q.get('code')))
check('quickjs: 앱 92개 언어 → ML Kit 지원 58(zh-CN·zh-TW 포함) / 미지원 34(km·lo·mn·my 포함)',
      q.get('total') == 92 and q.get('sup') == 58 and len(q.get('unsup') or []) == 34
      and all(x in (q.get('unsup') or []) for x in ['km', 'lo', 'mn', 'my'])
      and 'zh-CN' not in (q.get('unsup') or []) and 'zh-TW' not in (q.get('unsup') or []),
      'total=%s sup=%s unsup=%s' % (q.get('total'), q.get('sup'), len(q.get('unsup') or [])))

print('\n' + '=' * 100)
print('v301 checks: %d · pass %d · fail %d' % (checks[0], checks[0] - len(fails), len(fails)))
if fails:
    print('FAILED:')
    for f in fails:
        print('  -', f)
    sys.exit(1)
print('ALL OK ✔')
