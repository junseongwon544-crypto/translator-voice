# -*- coding: utf-8 -*-
"""v300 검사 — June bee v300 (1.0.108) 🛠️ 웹·공용JS·7개국어 사전 수정

  python3 tests/v300_sim_fixes_and_phrasebook.py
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
LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uac00-\ud7af]')
VER = '1.0.108'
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


print('\n[① 버전 300 / 1.0.108 · 자산 SHA · esprima · v300 공지]')
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 308 · versionName 1.0.108',
      vc is not None and int(vc.group(1)) == 308 and vn is not None and vn.group(1) == VER,
      (vc.group(1) if vc else '') + '/' + (vn.group(1) if vn else ''))
check('1.0.108 정확히 9군데 · 1.0.99 잔존 0 · 폴백/상수 301',
      html.count(VER) == 9 and html.count('1.0.99') == 0
      and "ver = '1.0.' + '108'" in html
      and "var V265_VERSION = '1.0.' + '108', V265_VERSION_CODE = 308;" in html
      and 'June bee Version 1.0.108' in html, str(html.count(VER)))
check('index.html 4.3MB 이하', len(open(path, 'rb').read()) <= 4300000, str(len(open(path, 'rb').read())))
check('assets/index.html SHA 일치', os.path.exists(os.path.join(ASSETS, 'index.html'))
      and sha(path) == sha(os.path.join(ASSETS, 'index.html')))
bad_mod = [m for m in MODULES if not os.path.exists(os.path.join(ASSETS, 'modules', m))
           or sha(os.path.join(ROOT, 'modules', m)) != sha(os.path.join(ASSETS, 'modules', m))]
check('9개 모듈 assets SHA 일치', not bad_mod, str(bad_mod))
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
cards = re.findall(r'✨ June bee v300 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v300 공지 7개 국어 · 비한국어 한글 0건 · 한국어에 핵심어',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)]
      and all(k in cards[0] for k in ['땅콩', 'V227_SM', '스페인어', '오프라인', '여권']), str(len(cards)))
check('v301 카드가 각 언어 noticeBody 맨 위 (그 아래 v300·v299) · 순서 v301 < v299',
      all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v308 " % lg) in html for lg in LANGS[1:])
      and "noticeBody:{ko:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v308 업데이트" in html
      and html.find('✨ June bee v308 ') < html.find('✨ June bee v299 '))

print('\n[② P0/P1 #proModal 이 #aiModal 위에 · 닫기(버튼·바깥·ESC) · jbBgLock]')
m_ai = re.search(r'#aiModal\{([^}]*)\}', html)
m_pro = re.search(r'#proModal\{([^}]*)\}', html)
base_z = re.search(r'\.promodal\{[^}]*z-index:\s*(\d+)', html)
pro_z = re.search(r'z-index:\s*(\d+)', m_pro.group(1)) if m_pro else None
check('CSS — .promodal 기본 z 90 유지 · #proModal z-index > aiModal(90)',
      base_z is not None and int(base_z.group(1)) == 90 and pro_z is not None and int(pro_z.group(1)) > 90,
      'base=%s pro=%s' % (base_z.group(1) if base_z else '?', pro_z.group(1) if pro_z else '?'))
check('#proModal 닫기 — proCloseBtn hidden · 바깥 클릭 위임 · ESC 리스너',
      "proCloseBtn.addEventListener('click', function(){ proModal.hidden = true;" in html
      and html.count("pm.hidden = true") >= 2
      and "k !== 'Escape' && k !== 'Esc' && ev.keyCode !== 27" in html
      and "var pm = document.getElementById('proModal');" in html)
v178 = cut('var V178_LAYERS = [', '];', html)
check('V178_LAYERS proModal close 가 실제로 hidden=true', "id:'proModal'" in v178 and "pm.hidden = true" in cut("id:'proModal'", '}', v178))
needf = func_src(raw_html, 'v294BgLockNeeded')
check('v294BgLockNeeded — aiModal 숨김 조기 return 제거 · proModal/고정 id 포함 · .promodal/.p168modal 스캔',
      'if(!ai || ai.hidden) return false;' not in needf and "'proModal'" in needf
      and "querySelectorAll('.promodal, .p168modal')" in needf and 'V178_LAYERS' in needf)

print('\n[③ P1 V227_SM — 모듈 단독 실행 ReferenceError 제거 · 공항/ATM/입국심사 데이터]')
data_mod = mod('jb215-data.js')
check('modules/jb215-data.js — typeof V227_SM 가드 정의(인라인 테스트와 충돌 없음)',
      "if(typeof V227_SM === 'undefined'){" in data_mod and 'var V227_SM = {' in data_mod)
try:
    ctx = quickjs.Context()
    ctx.eval("var window = {}; window.jb290Loaded = function(){};")
    ctx.eval(mod('jb215-i18n.js'))
    ctx.eval(data_mod)
    counts = {}
    for k in ['V215_AIRPORTS', 'V215_ATMS', 'V215_IMMQ', 'V227_KICK_APPS', 'V228_PLUGS', 'V217_TAX_AIRPORTS', 'V224_VISA']:
        counts[k] = ctx.eval('(typeof %s !== "undefined") ? (Array.isArray(%s) ? %s.length : Object.keys(%s).length) : -1' % (k, k, k, k))
    incheon = ctx.eval('V215_AIRPORTS.filter(function(a){ return JSON.stringify(a).indexOf("인천") >= 0; }).length')
    err = ''
except Exception as e:  # noqa: BLE001
    counts, incheon, err = {}, 0, str(e)[:200]
check('quickjs: jb215-data.js 단독 실행 — ReferenceError 없이 완주 · 7개 데이터 배열/객체 채워짐',
      not err and all(v > 0 for v in counts.values()), str(counts) + ' ' + err)
check('quickjs: 공항 데이터에 "인천" 검색 결과 있음', incheon > 0, str(incheon))

print('\n[④ P1 스페인어(es) UI 선택 · FX_WORD.es · <html lang>·title 동기화]')
sel = cut('<select id="v234LangSel"', '</select>', html)
opts = re.findall(r'<option value="([^"]+)"', sel)
check('#v234LangSel — 7개 지원 언어 ko/en/th/ja/zh/vi/es (es 추가 · ru 제외)',
      opts == ['ko', 'en', 'th', 'ja', 'zh', 'vi', 'es'], str(opts))
fxw = cut('var FX_WORD = {', '\n  };', html)
fx_es = re.search(r"es:\s*\{([^}]*)\}", fxw)
check('FX_WORD.es — manual · rough · open · offline',
      fx_es is not None and all(k in fx_es.group(1) for k in ['manual', 'rough', 'open', 'offline']),
      fx_es.group(1)[:120] if fx_es else '')
V300 = (brace_src(html, 'var V300_T = {') + '\n' + brace_src(html, 'var V300_PAGE_TITLE = {')
        + '\n' + func_src(raw_html, 'v300UiLang') + '\n' + func_src(raw_html, 'v300T')
        + '\n' + func_src(raw_html, 'v300LangHtml') + '\n' + func_src(raw_html, 'v300PageTitle'))
applyf = func_src(raw_html, 'v300ApplyLang')
check('V300_T / V300_PAGE_TITLE — 7개 국어 키 · v300ApplyLang 이 documentElement.lang + document.title 동기화',
      'V300_PAGE_TITLE' in V300 and "document.documentElement.lang = v300LangHtml(uiLang)" in applyf
      and 'document.title = v300PageTitle(uiLang)' in applyf)
check('applyUiLang 이 v300ApplyLang 호출 (화면 언어 변경 즉시 문서 언어·제목 갱신)',
      'v300ApplyLang();' in func_src(raw_html, 'applyUiLang')
      and "'jb136ApplyLang', 'v300ApplyLang'" in raw_html)
try:
    js = r'''
var window = {};
''' + V300 + r'''
var uiLang = 'es';
function v160LangCode(c){ return (c === 'es' || c === 'ko' || c === 'en' || c === 'ja' || c === 'th' || c === 'vi' || c === 'zh') ? c : 'en'; }
function v160T(k, d){ return d == null ? k : d; }
var out = {};
out.es = v300T('bigShow'); out.enTitle = v300PageTitle('en'); out.esTitle = v300PageTitle('es');
out.koTitle = v300PageTitle('ko'); out.langHtml = v300LangHtml('zh-CN');
out.bad = 0; var KS = ['bigShow','bigShowTitle','stop','stopTitle','setAria','swapAria','micLockTitle','recDel','proTrialToast'];
for(var i=0;i<KS.length;i++){ var row=V300_T[KS[i]]; for(var j=0;j<7;j++){ var lg=['ko','en','ja','zh','th','vi','es'][j]; if(!row[lg]) out.bad++; else if(lg!=='ko' && /[\uac00-\ud7af]/.test(row[lg])) out.bad++; } }
JSON.stringify(out);
'''
    q = json.loads(quickjs.Context().eval(js))
except Exception as e:  # noqa: BLE001
    q = {'err': str(e)[:200]}
check('quickjs: v300T es = 📺 Pantalla completa · 페이지 제목 7언어 · 비한국어 한글 0',
      q.get('es') == '📺 Pantalla completa' and q.get('langHtml') == 'zh-CN'
      and 'Travel' in (q.get('enTitle') or '') and 'June bee' in (q.get('koTitle') or '')
      and q.get('bad') == 0, str(q))

print('\n[⑤ P1 7개 국어 구문 사전 · 안전 번역 방어 · 문장→의문문 역전 방지]')
V278 = cut('  /* ==== v278 ', '  /* ==== /v278 ==== */', html) + '  /* ==== /v278 ==== */'
HARNESS = "var window = {};\n" + V278 + "\n"
phrases = ['땅콩은 빼 주세요', '땅콩은 빼 주세요.', '고기 빼고 채소만 더 주세요', '3명 예약',
           '여기서 내려 주세요', '여기서 내려 주세요.', '열이 나요', '뭐 좀 먹었어요',
           '배탈이 났어요', '지갑을 도둑맞았어요', '이거 덜 달게 해 주세요',
           '몇 번 버스를 타야 하나요?', '예약 확인해 주세요', '짐 좀 맡겨도 돼요?',
           '비자 필요해요?', '피자 한 판 주세요', '미터기 켜 주세요']
Q = HARNESS + "var arr=" + json.dumps(phrases, ensure_ascii=False) + r''';
var out = {};
for(var i=0;i<arr.length;i++){
  var s=arr[i], o={norm:(typeof v278NormalizeKoSpeech==='function'?v278NormalizeKoSpeech(s):''), hit:{}};
  var T=['en','ja','zh','th','vi','es'];
  for(var j=0;j<T.length;j++) o.hit[T[j]]=v278PhraseLookup(s,'ko',T[j]);
  out[s]=o;
}
out.__cnt=v278PhraseCount();
var badLang=0,badKey=0,hangulTarget=0,badCat=0,cats={};
for(var i=0;i<V278_PHRASEBOOK.length;i++){
  var e=V278_PHRASEBOOK[i]; if(e.cat) cats[e.cat]=(cats[e.cat]||0)+1; else badCat++;
  for(var j=0;j<T.length;j++){
    var l=T[j]; if(!e[l]||!String(e[l]).trim()) badLang++;
    if(l!=='ja'&&l!=='zh'&&/[\uac00-\ud7af]/.test(String(e[l]||''))) hangulTarget++;
    if(v278PhraseLookup(e.ko,'ko',l)!==e[l]) badKey++;
  }
}
out.__bad={badLang:badLang,badKey:badKey,hangulTarget:hangulTarget,badCat:badCat,cats:cats};
out.__prep1=v278PrepareOfflineText('열이 나요','ko','en');
out.__prep2=v278PrepareOfflineText('뭐 좀 먹었어요','ko','en');
JSON.stringify(out);
'''
try:
    r = json.loads(quickjs.Context().eval(Q))
except Exception as e:  # noqa: BLE001
    r = {'err': str(e)[:300]}


def hit(s, lg):
    return ((r.get(s) or {}).get('hit') or {}).get(lg, '')


def norm(s):
    return (r.get(s) or {}).get('norm', '')


missing = [s + ':' + lg for s in phrases for lg in ['en', 'ja', 'zh', 'th', 'vi', 'es'] if not hit(s, lg)]
check('17개 문구 + 마침표 변형 전부 6개 언어 사전 매칭', not missing, str(missing[:6]))
check('땅콩은 빼 주세요 — th กรุณาไม่ใส่ถั่วลิสง · zh 请不要放花生 · "leave peanuts in"·"don\'t eat" 없음',
      hit('땅콩은 빼 주세요', 'th') == 'กรุณาไม่ใส่ถั่วลิสง' and hit('땅콩은 빼 주세요', 'zh') == '请不要放花生'
      and 'leave peanuts in' not in hit('땅콩은 빼 주세요', 'en').lower()
      and "don't eat" not in hit('땅콩은 빼 주세요', 'en').lower()
      and 'ทิ้ง' not in hit('땅콩은 빼 주세요', 'th'))
zh_veg, th_veg = hit('고기 빼고 채소만 더 주세요', 'zh'), hit('고기 빼고 채소만 더 주세요', 'th')
check('고기 빼고 채소만 더 주세요 — zh 不要肉…蔬菜 (순서 유지) · th ไม่ใส่เนื้อ…ผัก',
      '不要肉' in zh_veg and '蔬菜' in zh_veg and zh_veg.find('不要肉') < zh_veg.find('蔬菜')
      and 'ไม่ใส่เนื้อ' in th_veg and 'ผัก' in th_veg)
check('3명 예약 — zh 预订3人 (3 人的房间 없음) · en 3 people · ja 3名',
      ('预订3人' in hit('3명 예약', 'zh') or '3位' in hit('3명 예약', 'zh'))
      and '房间' not in hit('3명 예약', 'zh') and '3' in hit('3명 예약', 'en')
      and '3名' in hit('3명 예약', 'ja'))
en_off = hit('여기서 내려 주세요', 'en')
check('여기서 내려 주세요(+마침표) — "Please let me off here." · "Please get off here" 없음',
      en_off == 'Please let me off here.' and hit('여기서 내려 주세요.', 'en') == 'Please let me off here.'
      and 'get off here' not in en_off.lower() and '降ろして' in hit('여기서 내려 주세요', 'ja'))
check('열이 나요 / 뭐 좀 먹었어요 — 평서문 유지(마침표 · 물음표로 뒤집히지 않음)',
      not norm('열이 나요').endswith('?') and not norm('뭐 좀 먹었어요').endswith('?')
      and not (r.get('__prep1') or '').endswith('?') and not (r.get('__prep2') or '').endswith('?')
      and 'fever' in hit('열이 나요', 'en').lower() and 'ate' in hit('뭐 좀 먹었어요', 'en').lower(),
      str([norm('열이 나요'), norm('뭐 좀 먹었어요'), r.get('__prep1'), r.get('__prep2')]))
check('배탈이 났어요 — ja お腹を壊しました (탈출·脱出 없음) · 지갑을 도둑맞았어요 — ja 財布を盗まれました (I stole 없음)',
      hit('배탈이 났어요', 'ja') == 'お腹を壊しました' and '탈출' not in hit('배탈이 났어요', 'ja')
      and '脱出' not in hit('배탈이 났어요', 'ja')
      and hit('지갑을 도둑맞았어요', 'ja') == '財布を盗まれました'
      and 'i stole' not in hit('지갑을 도둑맞았어요', 'en').lower()
      and '盗みました' not in hit('지갑을 도둑맞았어요', 'ja'))
check('이거 덜 달게 해 주세요 — ja 甘さ控えめにしてください',
      hit('이거 덜 달게 해 주세요', 'ja') == '甘さ控えめにしてください')
bus_ok = ('bus number' in hit('몇 번 버스를 타야 하나요?', 'en').lower()
          and '何番' in hit('몇 번 버스를 타야 하나요?', 'ja')
          and 'สายไหน' in hit('몇 번 버스를 타야 하나요?', 'th')
          and 'số mấy' in hit('몇 번 버스를 타야 하나요?', 'vi').lower()
          and 'número' in hit('몇 번 버스를 타야 하나요?', 'es').lower())
bus_bad = any(x in ' '.join(hit('몇 번 버스를 타야 하나요?', l) for l in ['en', 'ja', 'th', 'vi', 'es']).lower()
              for x in ['how many bus', '何台', 'กี่คัน', 'bao nhiêu xe', 'cuántos autob'])
check('몇 번 버스를 타야 하나요? — en/ja/th/vi/es 모두 "몇 번 버스(which bus number)" · "how many buses" 없음',
      bus_ok and not bus_bad)
badinfo = r.get('__bad') or {}
check('사전 175문장 · 6개 언어 빈칸 0 · 비한국어 한글 0 · 키 충돌 0 · 9개 분류 각 10+',
      r.get('__cnt') == 175 and badinfo.get('badLang') == 0 and badinfo.get('badKey') == 0
      and badinfo.get('hangulTarget') == 0 and badinfo.get('badCat') == 0
      and len(badinfo.get('cats') or {}) >= 9 and all(v >= 10 for v in (badinfo.get('cats') or {}).values()),
      str({'cnt': r.get('__cnt'), **badinfo})[:240])

print('\n[⑥ P2 데스크톱 웹 닫기 — 공항 모달·#v171Viewer (미디어쿼리 순서 · ESC · 바깥 클릭) · 여권 마스킹]')
hide_i = html.find('#ripoffCloseTop,#v205TotalCloseTop')
mq = re.search(r'@media \(hover:hover\) and \(pointer:fine\)\{\s*#airportCloseTop,#v171ViewClose\{display:inline-block !important\}', html)
check('CSS — 데스크톱 미디어쿼리가 v215 숨김 규칙보다 뒤에 선언 · #airportCloseTop·#v171ViewClose 표시',
      mq is not None and hide_i >= 0 and mq.start() > hide_i)
ap_esc = cut("if($('airportModal')) jbWireEl($('airportModal'), 'click'", "if($('airportShotInput'))", raw_html)
check('공항 모달 — 바깥 클릭 v163ApClose · ESC keydown v163ApClose · 닫기 버튼 배선',
      "e.target === $('airportModal')" in ap_esc and 'v163ApClose();' in ap_esc
      and "k !== 'Escape'" in ap_esc and "if($('airportCloseTop'))" in raw_html)
vw_esc = func_src(raw_html, 'v171ViewerOpen')
check('#v171Viewer — ESC/ArrowLeft/Right keydown → v171ViewerClose (열림 상태 또는 요소 visible 기준)',
      "ev.key === 'Escape' || ev.key === 'Esc' || ev.keyCode === 27" in raw_html
      and 'v171ViewerClose();' in raw_html
      and "v171ViewClose" in raw_html and "addEventListener('keydown'" in raw_html)
vi = func_src(raw_html, 'v173bViewerInfo')
sm = mod('v238-v279.js')
check('여권번호 마스킹 — 슬라이드 1 v173bViewerInfo 도 앞 4자리+**** (요약 카드와 동일) · 원본 p.no 직접 노출 제거',
      "pl.push('🪪 ' + p.no)" not in vi and "slice(0, 4) + '****'" in vi and 'p.no' in vi
      and "slice(0, 4) + '****'" in sm)

print('\n[⑦ P2 오프라인 조기 안내 · 환율 오프라인/근사 배지 7개 국어]')
gtx = func_src(raw_html, 'gtxTranslate')
mmt = func_src(raw_html, 'mmTranslate')
call_ai = func_src(raw_html, 'callAiProvider')
gem = func_src(raw_html, 'v218GeminiGround')
tq = cut('  function translateQ(q, from, to, allowAi, onUpgrade){', '  // 웹(크롬·사파리) 번역: 구글 → MyMemory 순서', raw_html)
rt = func_src(raw_html, 'runTranslate')
check('gtxTranslate·mmTranslate — navigator.onLine===false 즉시 reject(offline) · 네트워크 호출 전 차단',
      "navigator.onLine === false) return Promise.reject(new Error('offline'))" in gtx
      and "navigator.onLine === false) return Promise.reject(new Error('offline'))" in mmt)
check('callAiProvider·v218GeminiGround — 오프라인 즉시 reject(offline) + v164OfflineToast',
      "navigator.onLine === false" in call_ai and "new Error('offline')" in call_ai and 'v164OfflineToast' in call_ai
      and "navigator.onLine === false" in gem and "new Error('offline')" in gem)
check('translateQ 오프라인 — 기기 번역 없으면 webTranslateQ 대신 즉시 offline 거부 + 토스트 · runTranslate 오프라인 문구',
      "return Promise.reject(new Error('offline'));" in tq and 'webTranslateQ(q, from, to);' not in cut('if(!online){', 'if(allowAi){', tq)
      and "em301 === 'offline'" in rt and 'v164OfflineText' in rt)
aie = func_src(raw_html, 'aiErrorText')
check('aiErrorText — offline → v164T(netOffline) 📡 연결 확인', "m === 'offline'" in aie and 'netOffline' in aie)
bad_fx = []
for lg in LANGS:
    m = re.search(r"\b" + lg + r":\s*\{([^}]*)\}", fxw)
    if not m or not all(k in m.group(1) for k in ['manual', 'rough', 'open', 'offline']):
        bad_fx.append(lg)
check('FX_WORD 7개 국어 전부 manual·rough·open·offline 키', not bad_fx, str(bad_fx))
check('fxBadgeHtml — 오프라인/오래된 환율 배지에 offline/rough 표시 · fxPaintFx netOffline 전달 · fxPaintSettings 오프라인 표시',
      "o.netOffline ? ' · ' + fxWord(ui, 'offline')" in html and 'netOffline: _netOff' in html
      and 'fxOfflineWord(uiLang)' in html
      and 'jb136ApplyLang' in raw_html and 'fxPaintSettings();' in raw_html)

print('\n[⑧ P2 i18n 누수 · JA 툴팁 · TH 키릴 문자 · Pro 체험 문구 모순]')
check('v300ApplyLang — bigShowBtn·stopSpeakBtn·setBtn·micLock·낙서장/녹음기·바로가기·paintTurnAuto·v269Render 갱신',
      all(k in applyf for k in ["setT('bigShowBtn', 'bigShow')", "setTip('bigShowBtn', 'bigShowTitle')",
                                "setT('stopSpeakBtn', 'stop')", "setTip('setBtn', 'setAria')",
                                "setTip('micLockBtn', 'micLockTitle')", "setT('v269PadItem', 'padHandle')",
                                "setT('v269RecItem', 'recHandle')", 'paintTurnAuto()', 'v269Render()']))
check('jb136 T에 es 추가 · jb136ApplyLang 이 paintV136Labels+fxPaintSettings+fxPaintFx 호출 · repaint 목록 포함',
      'es: { bigLabel:' in raw_html and 'window.jb136ApplyLang = function' in raw_html
      and 'paintV136Labels();' in raw_html and 'fxPaintSettings();' in raw_html)
check('v228EarLangName — 화면 언어로 언어 이름 표시(langDisplayName(code, v215UiLang())) · JA 툴팁 한국어 섞임 제거',
      'langDisplayName(code, v215UiLang())' in func_src(raw_html, 'v228EarLangName'))
lab = func_src(raw_html, 'v269Lab')
check('v269Lab — v160T/v215T 사용으로 alltools·airport·prep 라벨 표시 (원시 id·v234T 미정의 오류 제거) · q_airport 정의',
      'v160T(it.k' in lab and 'v215T(it.k' in lab and "V215_I18N.q_airport" in raw_html)
cyr_bad = []
for fp in [path] + [os.path.join(ROOT, 'modules', m) for m in MODULES]:
    txt = open(fp, encoding='utf-8').read()
    for m in re.finditer(r'[\u0400-\u04FF]', txt):
        seg = txt[max(0, m.start() - 14):m.start() + 14]
        if re.search(r'[\u0E00-\u0E7F]', seg):
            cyr_bad.append(os.path.basename(fp) + ':' + seg[:28])
check('태국어 문자열에 키릴 문자 섞임 0 (св·блок·Переводчик 등)', not cyr_bad, str(cyr_bad[:4]))
pro_sub = func_src(raw_html, 'proSubOpen')
check('proSubOpen — 무료 체험 중이면 종료 토스트 대신 v300T(proTrialToast) · 끝났을 때만 종료 안내',
      "jbProTrialActive" in pro_sub and "v300T('proTrialToast')" in pro_sub and "_pact ?" in pro_sub)
# quickjs: proSubOpen active vs expired toast
try:
    PRO_Q = r'''
var window = {};
var __toasts = [];
function toast(m){ __toasts.push(String(m)); }
function $(id){ return { hidden:true }; }
function proTrialNoticePaint(){}
function proPlanPaint(){}
function jbPlayApp(){ return false; }
function proPlanSaved(){ return 'm1'; }
var __active = true;
function jbProTrialActive(){ return __active; }
function v300T(k){ return (k === 'proTrialToast') ? 'TRIAL_ACTIVE_TOAST' : k; }
function v164T(k, d){ return d == null ? k : d; }
''' + pro_sub + r'''
var out = {};
proSubOpen('pack'); out.active = __toasts[__toasts.length - 1] || '';
__active = false; proSubOpen('pack'); out.expired = __toasts[__toasts.length - 1] || '';
JSON.stringify(out);
'''
    pq = json.loads(quickjs.Context().eval(PRO_Q))
except Exception as e:  # noqa: BLE001
    pq = {'err': str(e)[:200]}
check('quickjs: proSubOpen("pack") 체험 중 → 체험 안내 토스트 · 만료 → 종료 안내 토스트 (모순 해소)',
      'TRIAL_ACTIVE_TOAST' in (pq.get('active') or '') and '끝났' in (pq.get('expired') or ''),
      str(pq))

print('\n[⑨ P2 숫자만/줄바꿈 · pending 방지 · AI 코스 실패 안내]')
try:
    UQ = func_src(raw_html, 'v300IsUntranslatable') + r'''
var out = {};
out.n1 = v300IsUntranslatable('12345');
out.n2 = v300IsUntranslatable('  12,345 ');
out.n3 = v300IsUntranslatable('😀😀');
out.n4 = v300IsUntranslatable('...');
out.n5 = v300IsUntranslatable('안녕');
out.n6 = v300IsUntranslatable('12345원');
out.n7 = v300IsUntranslatable('Hello');
JSON.stringify(out);
'''
    uq = json.loads(quickjs.Context().eval(UQ))
except Exception as e:  # noqa: BLE001
    uq = {'err': str(e)[:200]}
check('quickjs: v300IsUntranslatable — 숫자/이모지/문장부호만 true · 글자 섞이면 false',
      uq.get('n1') is True and uq.get('n2') is True and uq.get('n3') is True and uq.get('n4') is True
      and uq.get('n5') is False and uq.get('n6') is False and uq.get('n7') is False, str(uq))
check('translateQ — 숫자/기호만 입력이면 네트워크 호출 없이 즉시 원문 반환 · gtxTranslate 줄바꿈 분할 후 \\n join',
      'v300IsUntranslatable(q)) return Promise.resolve(String(q == null ? \'\' : q).trim())' in tq
      and "raw.indexOf('\\n') >= 0" in gtx and "arr.join('\\n')" in gtx)
course = func_src(raw_html, 'v229CourseGo')
check('v307 v229CourseGo — 오프라인 즉시 c229Offline · 55초 타임아웃(c229Timeout) · callAiProvider maxTokens 4096 · models [gemini-2.5-flash] · v300WithTimeout 유지',
      "v229CourseErr = 'c229Offline'" in course and "v300WithTimeout(callAiProvider(prompt, null, { maxTokens: 4096, models: ['gemini-2.5-flash'] }), 55000)" in course
      and "done(null, '', 'c229Timeout')" in course and "done(null, '', 'c229Offline')" in course)
i18n215 = mod('jb215-i18n.js')
bad_c229 = []
for k in ['c229Offline', 'c229Timeout']:
    m = re.search(r'\b' + k + r":\{([^\n]*)\}", i18n215)
    if not m:
        bad_c229.append(k + ':missing')
        continue
    row = m.group(1)
    for lg in LANGS:
        mm = re.search(lg + r":'([^']*)'", row)
        if not mm or not mm.group(1):
            bad_c229.append(k + ':' + lg)
        elif lg != 'ko' and HANGUL.search(mm.group(1)):
            bad_c229.append(k + ':' + lg + ':hangul')
check('c229Offline · c229Timeout 7개 국어 (비한국어 한글 0)', not bad_c229, str(bad_c229))

print('\n' + '=' * 70)
if fails:
    print('FAIL %d / %d checks:' % (len(fails), checks[0]))
    for f in fails:
        print('  -', f)
    sys.exit(1)
print('ALL PASS — %d checks' % checks[0])
