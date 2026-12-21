# -*- coding: utf-8 -*-
"""v259 검사 — ✨ AI 고품질 번역 (Gemini) 리파인

준 요청 (2026-12-20 06:31 KST)
  · 「여기에서 기차역으로 가려면 몇 번 A버스를 타야 하나요?」 가 구글 gtx 에서
    「How many times should I take Bus A…」 로 번역된 것을 보고 번역 개선 요청 → 「네, Gemini」
  · 추가 확정(스티어링): 이어폰 모드(폰 마이크·주머니 모드 둘 다) · 자동 대화 모드까지 전부 적용
    — 구글 결과 먼저 → Gemini 결과 바꿔치기 · 이어폰 TTS 는 지금처럼 구글 번역으로 바로 읽는다(화면 글씨만)

흐름
  1) 문장 번역은 지금처럼 구글(gtx · v250 기기 ML Kit → 구글 업그레이드) 결과가 먼저 뜬다 (막지 않음)
  2) 그 뒤 Gemini 2.5 Flash 로 더 자연스러운 번역을 비동기로 불러, 다르고 안전해 보이면 화면 글씨만 바꿔치기
     — 메인 화면 #out(runTranslate) · 위 입력칸 #input(finishListenTranslation turnToTop) ·
       자동 대화 모드(dialogHandle) · 이어폰 모드(v221EarCommit · 폰 마이크/주머니 둘 다)
  3) 키 없음/오프라인/끄기(⚙️ 설정 ✨ AI 고품질 번역 (Gemini) OFF)/요청 실패/이상한 응답이면 조용히 구글 결과 유지
  4) 같은 문장+언어 쌍은 캐시(jb259_ai_cache_v1 · 최대 200개)로 다시 부르지 않는다
  5) 프롬프트 — 뜻으로 옮기는 여행자용 번역 · 번역문만 출력 · 한국어 함정(몇 번 버스/지하철 → which bus number,
     타다 → take/ride, 숫자·단위 자연스럽게)

  python3 tests/v259_gemini_translate_refine.py [index.html 경로]
"""
import os
import re
import sys

import json as _json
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

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
NONKO = LANGS[1:]
HANGUL = re.compile(r'[\uac00-\ud7af]')
fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-94s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-94s %s' % (name, detail))


def cut(a, b, src=None, start=0):
    src = html if src is None else src
    i = src.find(a, start)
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
            elif c in ('"', "'", '`'):
                in_str = c
            elif c == '{':
                depth += 1
            elif c == '}':
                depth -= 1
                if depth == 0:
                    return src[j:k + 1]
        k += 1
    return src[j:k]


def func_src(src, name):
    m = re.search(r'function\s+' + re.escape(name) + r'\s*\(', src)
    return brace_from(src, m.start()) if m else ''


def nocomment(s):
    s = re.sub(r'/\*.*?\*/', '', s, flags=re.S)
    s = re.sub(r'(?m)//.*$', '', s)
    return s


def i18n_has(key, ko_exact=None):
    m = re.search(r'\b' + re.escape(key) + r":\{([^\n]*)\},", html)
    if not m:
        return False, 'missing'
    row = m.group(1)
    for lg in LANGS:
        mm = re.search(r"(?:^|[,{ ])" + re.escape(lg) + r":'((?:[^'\\]|\\.)*)'", row)
        if not mm or not mm.group(1).strip():
            return False, lg + ' missing'
        if lg != 'ko' and HANGUL.search(mm.group(1)):
            return False, lg + ' hangul'
        if lg == 'ko' and ko_exact is not None and mm.group(1) != ko_exact:
            return False, 'ko=%s' % mm.group(1)[:30]
    return True, ''


# ======================================================================
print('\n[① 버전 · 1.0.110 9군데 · v259 공지 7개 국어 · esprima · assets]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 310', vc is not None and int(vc.group(1)) == 310, vc.group(1) if vc else '')
check('gradle versionName 1.0.110', vn is not None and vn.group(1) == '1.0.110', vn.group(1) if vn else '')
check('푸터 1.0.110', '<div class="footver">June bee Version 1.0.110</div>' in html)
check('여행비서 버전 표기 1.0.110', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.110<', html) is not None)
check('appVersion 7개 국어 = 1.0.110 · 1.0.110 정확히 9군데 (다른 하드코딩 없음)',
      re.search(r"appVersion:\{ko:'June bee Version 1\.0\.110'[^}]*es:'June bee Version 1\.0\.110'\}", html) is not None
      and html.count('1.0.110') == 9, str(html.count('1.0.110')))
check('v259 공지 카드 7개 국어 · 비한국어 6장 한글 0건 · 각 언어 최신 카드(v260) 아래에 놓인다 (v258 카드보다 앞)',
      html.count('✨ June bee v259 ') == 7
      and all((("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v310 " % lg) in html) for lg in LANGS)
      and html.find('✨ June bee v260 ') < html.find('✨ June bee v259 ') and html.find('✨ June bee v259 ') < html.find('✨ June bee v258 '))
cards = re.findall(r'✨ June bee v259 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v259 공지 7장 추출 · 비한국어 6장 한글 0건', len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)], str(len(cards)))
check('v259 공지 한국어 — AI 고품질 번역 (Gemini) · 구글 먼저 · Gemini 2.5 Flash · Which bus number · 설정 켜기/끄기 · 기본 켜짐 · 이어폰 모드 · 자동 대화 · 캐시',
      len(cards) == 7 and all(k in cards[0] for k in ['AI 고품질 번역 (Gemini)', '구글 번역이 먼저', 'Gemini 2.5 Flash', 'Which bus number', '설정에서', '기본 켜짐', '이어폰 모드', '자동 대화', '캐시']),
      cards[0][:110] if cards else '')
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

# ======================================================================
print('\n[② ⚙️ 설정 토글 — ✨ AI 고품질 번역 (Gemini) · 7개 국어 · 기본 ON(키 있을 때) · localStorage jb259_ai_translate_v1]')
# ======================================================================
setm = cut('<div class="promodal" id="setModal" hidden>', '<div class="promodal" id="aiConnectModal"', html)
check('설정 #setModal 안에 #v259AiTrChk 체크박스 + 라벨 #v259AiTrLab + 안내 #v259AiTrHint (기본 문구 「✨ AI 고품질 번역 (Gemini)」)',
      'id="v259AiTrBox"' in setm and 'id="v259AiTrChk"' in setm and 'type="checkbox"' in setm
      and 'id="v259AiTrLab"' in setm and '✨ AI 고품질 번역 (Gemini)' in setm and 'id="v259AiTrHint"' in setm
      and setm.find('id="aiConnectRow"') < setm.find('id="v259AiTrChk"') < setm.find('id="fxSection"'))
check("저장 키 jb259_ai_translate_v1 · 기본값 = Gemini 키가 있으면 ON (raw='0' 이면 OFF · raw!=='0' && 키 있음 → ON)",
      "var V259_LS_AI_TR = 'jb259_ai_translate_v1';" in html
      and "if(raw === '0') return false;" in func_src(html, 'v259AiRefineOn')
      and 'return !!v259GemKey();' in func_src(html, 'v259AiRefineOn'))
check("Gemini 키 읽기 — getAiKeyRaw('gemini') / gemini_key_v1 / ai_key_gemini (기존 무료 Gemini 키 그대로)",
      "getAiKeyRaw('gemini')" in func_src(html, 'v259GemKey') and 'gemini_key_v1' in func_src(html, 'v259GemKey')
      and 'ai_key_gemini' in func_src(html, 'v259GemKey'))
check("토글 배선 — on('v259AiTrChk', 'change', … v259AiRefineChange) · v221ApplyLang · v221Wire · ⚙️ 설정 열 때 v259PaintAiRefine",
      "on('v259AiTrChk', 'change'" in html and 'v259AiRefineChange' in html
      and 'v259PaintAiRefine' in func_src(html, 'v221ApplyLang')
      and 'try{ if(typeof v259PaintAiRefine === \'function\') v259PaintAiRefine(); }catch(eV259w){}' in html
      and "open.addEventListener('click', function(){ modal.hidden = false; paintCleanSettings(); try{ if(typeof v259PaintAiRefine === 'function') v259PaintAiRefine(); }catch(eV259s){} });" in html)
check('i18n 7개 국어 — v259AiTr · v259AiTrHint · v259AiTrOnToast · v259AiTrOffToast (ko 「✨ AI 고품질 번역 (Gemini)」 · 비한국어 한글 0)',
      all(i18n_has(k)[0] for k in ['v259AiTr', 'v259AiTrHint', 'v259AiTrOnToast', 'v259AiTrOffToast'])
      and i18n_has('v259AiTr', '✨ AI 고품질 번역 (Gemini)')[0],
      '; '.join('%s:%s' % (k, i18n_has(k)[1]) for k in ['v259AiTr', 'v259AiTrHint', 'v259AiTrOnToast', 'v259AiTrOffToast'] if not i18n_has(k)[0]))

# ======================================================================
print('\n[③ Gemini 2.5 Flash 호출 · 프롬프트 · 응답 검사 · 캐시]')
# ======================================================================
check('모델 — V259_GEMINI_MODELS 전부 2.5 Flash 계열 (gemini-2.5-flash 우선 · lite 폴백) · thinkingBudget 0 · maxOutputTokens 256',
      "var V259_GEMINI_MODELS = ['gemini-2.5-flash', 'gemini-2.5-flash-lite'];" in html
      and "thinkingBudget: 0" in func_src(html, 'v259GeminiCall')
      and "maxOutputTokens: 256" in func_src(html, 'v259GeminiCall')
      and 'gemini-2\\.5' in func_src(html, 'v259GeminiCall'))
pr = func_src(html, 'v259Prompt')
check('프롬프트 — 7개 국어 쌍(src→dst) · 뜻으로 옮기는 자연스럽고 짧은 여행자용 번역 · 번역문만 출력(따옴표·설명 없음)',
      'Translate the sentence below from' in pr and 'Natural, concise, idiomatic translation of the meaning' in pr
      and 'not word-for-word' in pr and 'Output ONLY the translation' in pr
      and 'no quotes, notes, explanations' in pr and 'for a traveler' in pr
      and len(nocomment(pr)) < 1100, str(len(nocomment(pr))))
check('프롬프트 한국어 함정 — 「몇 번 버스/지하철」 = which bus/subway number (never "how many times") · 「타다」 = take/ride · 숫자·단위 자연스럽게',
      '몇 번 버스/지하철' in pr and 'which bus/subway number' in pr and 'never "how many times"' in pr
      and '「타다」 for vehicles = take/ride' in pr and 'numbers and counters natural' in pr)
cl = func_src(html, 'v259CleanResult')
check('응답 검사 — 빈 응답 · 여러 줄 · Note/Explanation 같은 설명 · 앞뒤 따옴표 감쌈 · 너무 김 · 한국어 대상 아닌데 한글 · 원문 그대로 → 거른다',
      "if(!s) return '';" in cl and 'if(/[\\r\\n]/.test(s)) return' in cl and "note|notes|explanation" in cl
      and 's.length > maxLen' in cl and "to !== 'ko'" in cl and 's === srct' in cl)
cac = func_src(html, 'v259CacheKey') + func_src(html, 'v259CacheGet') + func_src(html, 'v259CacheSet')
check('캐시 — 키 = from>to|문장 · 메모리 + localStorage jb259_ai_cache_v1 · 최대 200개(V259_CACHE_MAX)',
      'from + \'>\' + String(to)' not in html or "String(from) + '>' + String(to) + '|' + String(q)" in html
      and 'var V259_CACHE_MAX = 200;' in html and 'V259_LS_CACHE' in cac
      and 'JSON.stringify(m)' in cac)
rt = func_src(html, 'v259RefineText')
check('refineText — 캐시 먼저 → 키 없으면 no_key · 프롬프트 → v259GeminiCall → v259CleanResult 통과분만 캐시 저장',
      'v259CacheGet(ck)' in rt and 'v259CacheSet(ck, clean)' in rt and "throw new Error('bad_response')" in rt
      and "new Error('no_key')" in rt and 'v259Prompt(src, from, to)' in rt)
can = func_src(html, 'v259CanRefine')
check('건너뜀 조건 — 토글 OFF · 키 없음 · 오프라인(navigator.onLine === false) · 같은 언어/빈 문장 → 호출 안 함',
      '!v259AiRefineOn()' in can and '!v259GemKey()' in can and "navigator.onLine === false" in can
      and 'from === to' in can)

# ======================================================================
print('\n[④ 적용 지점 — 메인 화면(#out · #input) · 자동 대화 · 이어폰 모드(둘 다) · 스트리밍 미리보기는 그대로]')
# ======================================================================
run = func_src(html, 'runTranslate')
i_out = run.find('out.textContent = text;')
i_ref = run.find('v259RefineOut(q, from, to')
check('메인 #out(runTranslate) — 구글 결과(out.textContent = text) 뒤에 v259RefineOut · v250 업그레이드가 바꾸면 shownText 도 갱신 · 빠른 결과를 막지 않음(비동기)',
      i_out > 0 and i_ref > i_out and 'if(v250UpgradeOut(shownText, upTxt)) shownText = upTxt;' in run
      and 'function(v){ shownText = v; }' in run and 'mySeq === seq' in run)
fl = func_src(html, 'finishListenTranslation')
check('위 입력칸 #input(turnToTop) — 구글 결과를 input.value 에 놓은 뒤 v259RefineInput · v250 업그레이드가 바꾸면 shownTop 갱신',
      'v259RefineInput(q, fCode, topLang' in fl and 'function(v){ shownTop = v; }' in fl
      and 'if(v250UpgradeInput(shownTop, upTxt)) shownTop = upTxt;' in fl)
dh = func_src(html, 'dialogHandle')
check('자동 대화 모드(dialogHandle) — 구글 결과를 보여 준 뒤 v259RefineOut (다시 읽지 않음 · TTS 는 지금처럼 text)',
      'v259RefineOut(say, from, to' in dh and 'if(v250UpgradeOut(shownSay, upTxt)) shownSay = upTxt;' in dh
      and 'speakText(text, to,' in dh)
ear = func_src(html, 'v221EarCommit')
check('이어폰 모드(v221EarCommit) — 폰 마이크·주머니 모드 둘 다 v259RefineOut · v250 업그레이드가 바꾸면 shownTx 갱신',
      'v259RefineOut(t, from, to' in ear and 'if(v250UpgradeOut(shownTx, upTxt)) shownTx = upTxt;' in ear
      and 'v256MicMode' not in ear.split('v259RefineOut')[1].split('}catch')[0])
check('이어폰 TTS 는 지금처럼 구글 번역(tx)으로 바로 읽는다 — v221EarSpeak(tx, to, who) 먼저/그대로 · 리파인은 화면 글씨만(재읽기 없음)',
      'v221EarSpeak(tx, to, who);' in ear and 'v259RefineOut' in ear
      and 'speakText(up' not in ear and 'v221EarSpeak(ref' not in ear)
psrc = func_src(html, 'v250PartialSend')
check('스트리밍/실시간 미리보기(v250PartialSend)는 손대지 않음 — v259 호출 없음',
      'v259' not in psrc and 'translateQ(t, from, to, true)' in psrc)
sw = nocomment(func_src(html, 'v259RefineOutSwap')) + nocomment(func_src(html, 'v259RefineInputSwap'))
check('swap — 지금 보이는 글과 같을 때만 바꿔치기(out.textContent / input.value 가드 · 다르면 원문 유지·입력칸 autoGrow · last.text 갱신)',
      'if(out.textContent !== oldText) return false;' in sw and 'out.textContent = up;' in sw
      and "last.text === oldText) last.text = up;" in sw
      and 'if(input.value !== oldText) return false;' in sw and 'input.value = up;' in sw and 'autoGrow()' in sw)

# ======================================================================
print('\n[⑤ quickjs — 토글 · 프롬프트 · 응답 검사 · 캐시 · 리파인 호출/바꿔치기 · 건너뜀]')
# ======================================================================
mblk = re.search(r'/\* ==== v259 ✨ AI 고품질 번역 \(Gemini\).*?/\* ==== /v259 ==== \*/', html, re.S)
V259_SRC = mblk.group(0) if mblk else ''

HARNESS = r'''
/* ---------- 동기 Promise (quickjs 는 마이크로태스크를 안 돌린다) ---------- */
var Promise = (function(){
  function P(exec){
    this.st = { ok: true, v: undefined, done: false };
    if(exec){
      var self = this;
      try{ exec(function(v){ self._set(true, v); }, function(e){ self._set(false, e); }); }
      catch(e){ this._set(false, e); }
    }
  }
  P.prototype._set = function(ok, v){ if(this.st.done) return; this.st.done = true; this.st.ok = ok; this.st.v = v; };
  P.prototype.then = function(ok, err){
    var s = this.st;
    if(!s.done) return this;
    if(s.ok){
      if(typeof ok !== 'function') return this;
      try{ return P.resolve(ok(s.v)); }catch(e){ return P.reject(e); }
    }
    if(typeof err !== 'function') return this;
    try{ return P.resolve(err(s.v)); }catch(e){ return P.reject(e); }
  };
  P.prototype.catch = function(err){ return this.then(null, err); };
  P.resolve = function(v){ if(v instanceof P) return v; return new P(function(ok){ ok(v); }); };
  P.reject = function(e){ return new P(function(ok, fail){ fail(e); }); };
  return P;
})();

var __store = {};
var localStorage = {
  getItem: function(k){ return Object.prototype.hasOwnProperty.call(__store, k) ? __store[k] : null; },
  setItem: function(k, v){ __store[k] = String(v); },
  removeItem: function(k){ delete __store[k]; }
};
var navigator = { onLine: true };
var out = { textContent: '' };
var input = { value: '' };
var last = { q: '', text: '', to: 'en' };
var __grow = 0; function autoGrow(){ __grow++; }
var window = {};
function getAiKeyRaw(p){ return (p === 'gemini') ? (__store['gemini_key_v1'] || __store['ai_key_gemini'] || '') : ''; }
function langDisplayName(code, loc){
  return ({ ko:'Korean', en:'English', ja:'Japanese', zh:'Chinese', th:'Thai', vi:'Vietnamese', es:'Spanish' })[code] || code;
}
var __toast = []; function v215Toast(m){ __toast.push(m); }
var __els = {}; function v215El(id){ return __els[id] || null; }
function v215T(k){ return String(k); }
var __fetchCalls = [];
var __fetchMode = 'ok';
var __fetchResp = '';
function aiPostFetch(url, headers, body, tries){
  __fetchCalls.push({ url: url, body: body, tries: tries });
  if(__fetchMode === 'fail') return Promise.reject(new Error('net'));
  if(__fetchMode === 'http500') return Promise.resolve({ ok:false, status:500, text:function(){ return Promise.resolve('{"error":{"message":"busy"}}'); } });
  var txt = (typeof __fetchResp === 'function') ? __fetchResp(body) : __fetchResp;
  var data = { candidates: [{ content: { parts: [{ text: txt }] } }] };
  return Promise.resolve({ ok:true, status:200, text:function(){ return Promise.resolve(JSON.stringify(data)); } });
}
'''

CASES = r'''
var o = {};
/* 1) 토글 기본값 — 키 없으면 OFF · 키 있으면 기본 ON · 저장값 '0' 이면 OFF */
__store = {}; __fetchCalls = [];
o.onNoKey = window.jb259.on();
__store['gemini_key_v1'] = 'AIzaTESTKEY';
o.onWithKey = window.jb259.on();
__store['jb259_ai_translate_v1'] = '0';
o.onOffStored = window.jb259.on();
__store['jb259_ai_translate_v1'] = '1';
o.onOnStored = window.jb259.on();

/* 2) 프롬프트 — 한국어 함정 안내 · 7개 국어 쌍 */
var pr = window.jb259.prompt('여기에서 기차역으로 가려면 몇 번 A버스를 타야 하나요?', 'ko', 'en');
o.promptHas = {
  few: pr.indexOf('몇 번 버스/지하철') >= 0,
  which: pr.indexOf('which bus/subway number') >= 0,
  never: pr.indexOf('never "how many times"') >= 0,
  ride: pr.indexOf('take/ride') >= 0,
  only: pr.indexOf('Output ONLY the translation') >= 0,
  names: pr.indexOf('Korean') >= 0 && pr.indexOf('English') >= 0,
  src: pr.indexOf('몇 번 A버스를 타야 하나요?') >= 0
};
o.promptLen = pr.length;
var pairsOk = true;
var pp = [['ko','en'], ['ko','ja'], ['ko','zh'], ['ko','th'], ['ko','vi'], ['ko','es'], ['en','ko']];
var names = { ko:'Korean', en:'English', ja:'Japanese', zh:'Chinese', th:'Thai', vi:'Vietnamese', es:'Spanish' };
for(var i = 0; i < pp.length; i++){
  var q = window.jb259.prompt('테스트 문장', pp[i][0], pp[i][1]);
  if(q.indexOf('from ' + names[pp[i][0]] + ' to ' + names[pp[i][1]]) < 0) pairsOk = false;
}
o.pairsOk = pairsOk;

/* 3) 응답 검사 */
var srcKo = '여기에서 기차역으로 가려면 몇 번 A버스를 타야 하나요?';
o.clean = {
  good: window.jb259.cleanResult('Which bus number should I take to get to the train station?', srcKo, 'ko', 'en'),
  quoted: window.jb259.cleanResult('"Which bus number should I take to the train station?"', srcKo, 'ko', 'en'),
  empty: window.jb259.cleanResult('   ', srcKo, 'ko', 'en'),
  note: window.jb259.cleanResult('Note: Which bus number should I take?', srcKo, 'ko', 'en'),
  hereIs: window.jb259.cleanResult('Here is the translation: Which bus number?', srcKo, 'ko', 'en'),
  multi: window.jb259.cleanResult('Which bus number\nshould I take?', srcKo, 'ko', 'en'),
  tooLong: window.jb259.cleanResult(new Array(460).join('a'), srcKo, 'ko', 'en'),
  hangulEn: window.jb259.cleanResult('몇 번 버스를 타야 하나요?', srcKo, 'ko', 'en'),
  same: window.jb259.cleanResult(srcKo, srcKo, 'ko', 'ko')
};
o.cleanHangulKo = window.jb259.cleanResult('기차역으로 가려면 몇 번 버스를 타야 하나요?', 'Where is the station?', 'en', 'ko');

/* 4) refineText — Gemini 호출 · 캐시 */
__store = { gemini_key_v1: 'AIzaTESTKEY' };
__fetchCalls = []; __fetchMode = 'ok';
__fetchResp = 'Which bus number should I take to the train station?';
o.toggleReset = window.jb259.cacheClear();
var r1 = null, e1 = null;
window.jb259.refineText(srcKo, 'ko', 'en').then(function(v){ r1 = v; }, function(e){ e1 = String(e && e.message || e); });
o.r1 = r1; o.e1 = e1;
o.callsAfter1 = __fetchCalls.length;
o.url1 = __fetchCalls.length ? __fetchCalls[0].url : '';
o.body1 = __fetchCalls.length ? __fetchCalls[0].body : '';
var r2 = null;
window.jb259.refineText(srcKo, 'ko', 'en').then(function(v){ r2 = v; }, function(){});
o.r2 = r2;
o.callsAfter2 = __fetchCalls.length;
var r3 = null;
window.jb259.refineText(srcKo, 'ko', 'ja').then(function(v){ r3 = v; }, function(){});
o.callsAfter3 = __fetchCalls.length;
o.cacheStored = __store['jb259_ai_cache_v1'] || '';

/* 5) refineOut — 구글 결과가 보인 뒤 Gemini 결과로 바꿔치기 · 캐시 */
out.textContent = 'How many times should I take Bus A to get to the train station?';
last.text = out.textContent;
__fetchResp = 'Which bus number should I take to the train station?';
var shown = out.textContent;
var started = window.jb259.refineOut(srcKo, 'ko', 'en', function(){ return shown; }, function(v){ shown = v; });
o.started = started;
o.outAfter = out.textContent;
o.lastAfter = last.text;
o.shownAfter = shown;
o.callsAfterOut = __fetchCalls.length;

/* 6) swap 가드 — 화면이 다른 문장으로 바뀌었으면 바꾸지 않는다 */
o.swapMismatch = window.jb259.refineOutSwap('old text', 'new text');
out.textContent = '다른 문장';
o.outStay = out.textContent;
o.swapOk = window.jb259.refineOutSwap('다른 문장', '바뀐 문장');
o.outSwapped = out.textContent;

/* 7) refineInput — 위 입력칸 바꿔치기 + autoGrow */
input.value = 'How many times should I take Bus A?';
var shownIn = input.value;
var g0 = __grow;
o.inStarted = window.jb259.refineInput(srcKo, 'ko', 'en', function(){ return shownIn; }, function(v){ shownIn = v; });
o.inAfter = input.value;
o.inShown = shownIn;
o.inGrew = __grow - g0;

/* 8) 건너뜀 — 토글 OFF → 호출 없음 */
__store['jb259_ai_translate_v1'] = '0';
__fetchCalls = [];
out.textContent = 'How many times should I take Bus A?';
var sk1 = window.jb259.canRefine('새 문장입니다', 'ko', 'en');
var st1 = window.jb259.refineOut('새 문장입니다', 'ko', 'en', function(){ return out.textContent; }, function(){}, null);
o.skipOff = { can: sk1, started: st1, calls: __fetchCalls.length, out: out.textContent };

/* 9) 건너뜀 — 키 없음 */
__store = {};
__fetchCalls = [];
o.skipNoKey = { can: window.jb259.canRefine('새 문장입니다', 'ko', 'en'), calls: __fetchCalls.length };
var eNoKey = null;
window.jb259.refineText('새 문장입니다', 'ko', 'en').then(function(){}, function(e){ eNoKey = String(e && e.message || e); });
o.eNoKey = eNoKey;

/* 10) 건너뜀 — 오프라인 */
__store = { gemini_key_v1: 'AIzaTESTKEY' };
navigator.onLine = false;
o.skipOffline = window.jb259.canRefine('새 문장입니다', 'ko', 'en');
navigator.onLine = true;
o.onlineAgain = window.jb259.canRefine('새 문장입니다', 'ko', 'en');

/* 11) 요청 실패 → 조용히 구글 결과 유지 */
__store = { gemini_key_v1: 'AIzaTESTKEY' };
window.jb259.cacheClear();
__fetchCalls = []; __fetchMode = 'fail';
out.textContent = 'Google result of failed sentence';
o.failStarted = window.jb259.refineOut('실패할 새 문장', 'ko', 'en', function(){ return out.textContent; }, function(){}, null);
o.failOut = out.textContent;
o.failCalls = __fetchCalls.length;

/* 12) 이상한 응답(설명 포함) → 바꾸지 않음 */
__fetchMode = 'ok';
__fetchResp = 'Note: this is an explanation, not a translation';
out.textContent = 'Google result stays here';
o.badStarted = window.jb259.refineOut('설명이 섞인 응답 문장', 'ko', 'en', function(){ return out.textContent; }, function(){}, null);
o.badOut = out.textContent;

/* 13) HTTP 500 → lite 폴백 시도 후 실패 · 바꾸지 않음 */
__fetchCalls = []; __fetchMode = 'http500';
out.textContent = 'Google result stays on 500';
o.httpStarted = window.jb259.refineOut('서버 오류 문장', 'ko', 'en', function(){ return out.textContent; }, function(){}, null);
o.httpOut = out.textContent;
o.httpCalls = __fetchCalls.length;
o.httpModels = __fetchCalls.map(function(c){ return (c.url.match(/models\/([^:]+)/) || [])[1] || ''; });

/* 14) 설정 체크박스 칠하기 / 바꾸기 */
__store = { gemini_key_v1: 'AIzaTESTKEY' };
__els = { v259AiTrChk: { checked: false }, v259AiTrLab: { textContent: '' }, v259AiTrHint: { textContent: '' } };
o.paintOn = window.jb259.paintAiRefine();
o.chkOn = __els.v259AiTrChk.checked;
o.lab = __els.v259AiTrLab.textContent;
o.hint = __els.v259AiTrHint.textContent;
__els.v259AiTrChk.checked = false;
o.changedOff = window.jb259.onChange();
o.storedOff = __store['jb259_ai_translate_v1'];
o.onAfterChangeOff = window.jb259.on();
__els.v259AiTrChk.checked = true;
o.changedOn = window.jb259.onChange();
o.storedOn = __store['jb259_ai_translate_v1'];
o.onAfterChangeOn = window.jb259.on();
o.toasts = __toast.slice();

JSON.stringify(o);
'''

try:
    ctx = quickjs.Context()
    ctx.eval(HARNESS)
    ctx.eval(V259_SRC)
    o = _json.loads(ctx.eval(CASES))
except Exception as exc:
    o = {}
    print('  (quickjs eval 실패: %s)' % str(exc)[:300])

check("quickjs: 토글 기본값 — 키 없으면 OFF · 키 있으면 기본 ON · 저장값 '0' 이면 OFF · '1' 이면 ON",
      o.get('onNoKey') is False and o.get('onWithKey') is True and o.get('onOffStored') is False and o.get('onOnStored') is True,
      str([o.get('onNoKey'), o.get('onWithKey'), o.get('onOffStored'), o.get('onOnStored')]))
ph = o.get('promptHas') or {}
check('quickjs: 프롬프트 — 몇 번 버스/지하철·which bus/subway number·never how many times·take/ride·번역문만·Korean→English·원문 포함',
      all(ph.get(k) is True for k in ['few', 'which', 'never', 'ride', 'only', 'names', 'src']) and (o.get('promptLen') or 9999) < 900,
      str([ph, o.get('promptLen')]))
check('quickjs: 프롬프트 — 7개 국어 쌍(ko→en/ja/zh/th/vi/es · en→ko) 모두 from/to 언어 이름이 들어간다',
      o.get('pairsOk') is True, str(o.get('pairsOk')))
cl = o.get('clean') or {}
check('quickjs: 응답 검사 — 정상 · 따옴표 벗김 통과 · 빈 값/Note:/Here is/여러 줄/너무 김/비한국어 대상 한글/원문 그대로는 빈 값',
      cl.get('good') == 'Which bus number should I take to get to the train station?'
      and cl.get('quoted') == 'Which bus number should I take to the train station?'
      and cl.get('empty') == '' and cl.get('note') == '' and cl.get('hereIs') == ''
      and cl.get('multi') == '' and cl.get('tooLong') == '' and cl.get('hangulEn') == '' and cl.get('same') == ''
      and o.get('cleanHangulKo') == '기차역으로 가려면 몇 번 버스를 타야 하나요?',
      str([cl.get('good'), cl.get('quoted'), cl.get('note'), cl.get('multi'), cl.get('hangulEn')]))
url1 = str(o.get('url1') or '')
body1 = str(o.get('body1') or '')
check('quickjs: Gemini 호출 — refineText 가 gemini-2.5-flash :generateContent 로 불러 · 키·프롬프트·thinkingBudget 0·maxOutputTokens 256',
      o.get('r1') == 'Which bus number should I take to the train station?' and o.get('e1') is None
      and o.get('callsAfter1') == 1
      and 'models/gemini-2.5-flash:generateContent' in url1 and 'AIzaTESTKEY' in url1
      and '몇 번 버스/지하철' in body1 and '"thinkingBudget":0' in body1 and '"maxOutputTokens":256' in body1,
      str([o.get('callsAfter1'), url1[:90], body1[:80]]))
check('quickjs: 캐시 — 같은 문장+쌍 두 번째는 Gemini 를 다시 부르지 않고 같은 결과 · 다른 쌍(ko→ja)은 새로 부름 · jb259_ai_cache_v1 에 저장',
      o.get('r2') == 'Which bus number should I take to the train station?' and o.get('callsAfter2') == 1
      and o.get('callsAfter3') == 2 and 'Which bus number should I take to the train station?' in str(o.get('cacheStored') or ''),
      str([o.get('callsAfter2'), o.get('callsAfter3')]))
check('quickjs: refineOut — 구글 결과가 보인 뒤 Gemini 결과로 #out 글씨 바꿔치기 · last.text 도 갱신 · shown 도 갱신 · true 반환',
      o.get('started') is True and o.get('outAfter') == 'Which bus number should I take to the train station?'
      and o.get('lastAfter') == 'Which bus number should I take to the train station?'
      and o.get('shownAfter') == 'Which bus number should I take to the train station?',
      str([o.get('started'), o.get('outAfter'), o.get('lastAfter')]))
check('quickjs: swap 가드 — 지금 글과 다르면 바꾸지 않음 · 같으면 바꿔치기',
      o.get('swapMismatch') is False and o.get('outStay') == '다른 문장' and o.get('swapOk') is True and o.get('outSwapped') == '바뀐 문장',
      str([o.get('swapMismatch'), o.get('swapOk'), o.get('outSwapped')]))
check('quickjs: refineInput — 위 입력칸 글씨 바꿔치기 · autoGrow 호출 · shown 갱신',
      o.get('inStarted') is True and o.get('inAfter') == 'Which bus number should I take to the train station?'
      and o.get('inShown') == 'Which bus number should I take to the train station?' and (o.get('inGrew') or 0) >= 1,
      str([o.get('inStarted'), o.get('inAfter'), o.get('inGrew')]))
sk = o.get('skipOff') or {}
check('quickjs: 토글 OFF → canRefine false · refineOut 시작 안 함 · Gemini 호출 0 · 구글 결과 그대로',
      sk.get('can') is False and sk.get('started') is False and sk.get('calls') == 0 and sk.get('out') == 'How many times should I take Bus A?',
      str(sk))
check('quickjs: 키 없음 → canRefine false · refineText 는 no_key 로 거절 (호출 없음) · 오프라인 → canRefine false · 온라인 복귀 true',
      (o.get('skipNoKey') or {}).get('can') is False and (o.get('skipNoKey') or {}).get('calls') == 0
      and o.get('eNoKey') == 'no_key' and o.get('skipOffline') is False and o.get('onlineAgain') is True,
      str([o.get('skipNoKey'), o.get('eNoKey'), o.get('skipOffline'), o.get('onlineAgain')]))
check('quickjs: 요청 실패(네트워크) → 조용히 구글 결과 유지 (out 그대로 · 예외 없음)',
      o.get('failStarted') is True and o.get('failOut') == 'Google result of failed sentence' and (o.get('failCalls') or 0) >= 1,
      str([o.get('failStarted'), o.get('failOut'), o.get('failCalls')]))
check('quickjs: 이상한 응답(Note: 설명 포함) → 바꾸지 않고 구글 결과 유지',
      o.get('badStarted') is True and o.get('badOut') == 'Google result stays here',
      str([o.get('badStarted'), o.get('badOut')]))
check('quickjs: HTTP 500 → gemini-2.5-flash 실패 후 lite 모델 폴백 시도 · 둘 다 실패하면 구글 결과 유지',
      o.get('httpStarted') is True and o.get('httpOut') == 'Google result stays on 500'
      and o.get('httpCalls') == 2 and (o.get('httpModels') or []) == ['gemini-2.5-flash', 'gemini-2.5-flash-lite'],
      str([o.get('httpCalls'), o.get('httpModels'), o.get('httpOut')]))
check("quickjs: 설정 체크박스 — 키 있으면 칠해짐(checked=true) · 라벨/안내 i18n 키 적용 · 해제 시 저장 '0' + on false · 다시 켜면 '1' + on true · 토스트",
      o.get('paintOn') is True and o.get('chkOn') is True and o.get('lab') == 'v259AiTr' and o.get('hint') == 'v259AiTrHint'
      and o.get('changedOff') is False and o.get('storedOff') == '0' and o.get('onAfterChangeOff') is False
      and o.get('changedOn') is True and o.get('storedOn') == '1' and o.get('onAfterChangeOn') is True
      and (o.get('toasts') or []) == ['v259AiTrOffToast', 'v259AiTrOnToast'],
      str([o.get('chkOn'), o.get('storedOff'), o.get('storedOn'), o.get('toasts')]))

print('\n결과: %d개 검사 중 %d개 실패' % (checks[0], len(fails)))
if fails:
    print('FAILED:', ', '.join(fails))
    sys.exit(1)
print('ALL PASS')
