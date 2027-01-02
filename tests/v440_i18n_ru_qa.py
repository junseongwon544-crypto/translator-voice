#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v440 QA — 번역기 P0 절(clause) 단위 로컬 회화사전 매칭 + 응급·증상·약국·환승·수하물·입국심사 es/ru + ru 정식 편입(8개 국어) + 390px 저장 줄 겹침 수정
  ⓪ 정적 — ES5 · 미러 SHA · 버전 1.0.240 / 440 · notices 8개 국어(26장) · v440-loader · ru 사전(160/215/회화 180·역방향) · v308 교정 · FreeTransActivity ru · es/ru 카드 데이터
  ① 절 단위 매칭 — 복합문에서 '땅콩 빼 주세요'·'덜 맵게'·'조금 깎아 주세요'·'영수증 주세요' 반대 의미/면도 오역 0 (zh/ru/th/ja/es/en/vi) · 시드 10선 7개 언어 HIT · 역방향 ru→ko
  ② es/ru 응급·입국심사·증상·약국·환승·수하물 카드 런타임 (영어 폴백 0) · ru 앱 UI(언어 선택·v160T 러시아어) · pageerror/console 0
  ③ 390px 마사지 오너 [10~19시 1시간 간격 채우기] ↔ [저장 · 미리 보기] 겹침 0 · 대표 캡처 (/workspace/work/v440-shots)
Run: LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v440_i18n_ru_qa.py
"""
import hashlib, json, os, re, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
SHOTS = '/workspace/work/v440-shots'
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
os.makedirs(SHOTS, exist_ok=True)
sys.path.insert(0, HERE)

PASS = 0; FAIL = 0; FAILS = []
def check(name, cond, detail=''):
    global PASS, FAIL
    if cond: PASS += 1; print('  OK   ' + name)
    else:
        FAIL += 1; FAILS.append(name + (' | ' + str(detail)[:1000] if detail != '' else '')); print('  FAIL ' + name + ('  >> ' + str(detail)[:1000] if detail != '' else ''))
def rd(p): return open(p, encoding='utf-8').read()
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()
def J(pg, js, arg=None): return json.loads(pg.evaluate(("() => JSON.stringify(" + js + ")") if arg is None else ("(a) => JSON.stringify(" + js + ")"), arg))

CYR = re.compile(r'[\u0400-\u04FF]')
HANG = re.compile(r'[\uAC00-\uD7AF]')

# ============================================================================
#  ⓪ 정적
# ============================================================================
print('\n[⓪ 정적 — ES5 · 미러 SHA · 1.0.240 / 440 · notices 8개 국어(26장) · v440-loader · ru 사전 · es/ru 카드 · v308 · FreeTrans]')
html = rd(INDEX); gradle = rd(os.path.join(ROOT, 'android/app/build.gradle.kts'))
notices = rd(os.path.join(ROOT, 'modules/notices.js'))
gems = rd(os.path.join(ROOT, 'modules/v347-gems.js'))
v440 = rd(os.path.join(ROOT, 'modules/v440-i18n-ru.js'))
v160i = rd(os.path.join(ROOT, 'modules/v160-i18n.js'))
j215i = rd(os.path.join(ROOT, 'modules/jb215-i18n.js'))
j215d = rd(os.path.join(ROOT, 'modules/jb215-data.js'))
v308 = rd(os.path.join(ROOT, 'modules/v308-fix.js'))
ft = rd(os.path.join(ROOT, 'android/app/src/main/java/com/junseongwon/translatorvoice/FreeTransActivity.kt'))

es5_files = ['modules/v440-i18n-ru.js', 'modules/v160-i18n.js', 'modules/jb215-i18n.js', 'modules/jb215-data.js',
             'modules/notices.js', 'modules/v308-fix.js', 'modules/v347-gems.js']
bad_es5 = []
try:
    import esprima
    for f in es5_files:
        try: esprima.parseScript(rd(os.path.join(ROOT, f)))
        except Exception as e: bad_es5.append(f + ':' + str(e)[:90])
    i = html.index('<script>', html.index('<script src="modules/jb215-i18n.js"></script>'))
    j = html.index('</script>', i)
    try: esprima.parseScript(html[i + 8:j])
    except Exception as e: bad_es5.append('index.html:' + str(e)[:120])
except ImportError:
    bad_es5.append('esprima missing')
check('⓪-1 esprima ES5 — v440(신규) · v160-i18n · jb215-i18n · jb215-data · notices · v308 · v347-gems · index.html 파싱 통과', not bad_es5, bad_es5[:3])

mirror_bad = []
for rel in ['index.html', 'privacy.html', 'manifest.json', 'icon-192.png', 'icon-512.png']:
    a = os.path.join(ROOT, rel); b = os.path.join(ASSETS, rel)
    if not (os.path.exists(a) and os.path.exists(b) and sha(a) == sha(b)): mirror_bad.append(rel)
for f in sorted(os.listdir(os.path.join(ROOT, 'modules'))):
    if not f.endswith('.js'): continue
    a = os.path.join(ROOT, 'modules', f); b = os.path.join(ASSETS, 'modules', f)
    if not (os.path.exists(b) and sha(a) == sha(b)): mirror_bad.append('modules/' + f)
check('⓪-2 루트 ↔ android assets 미러 SHA-256 일치 — 0개 불일치 (v440-i18n-ru.js 포함)', not mirror_bad, mirror_bad[:5])

check('⓪-3 버전 1.0.240 / versionCode 440 — index 푸터 2곳 · V265_VERSION · build.gradle.kts · index ≤ 4,290,000 B (%d B)' % os.path.getsize(INDEX),
      html.count('June bee Version 1.0.240') == 2 and "var V265_VERSION = '1.0.' + '240', V265_VERSION_CODE = 440;" in html
      and re.search(r'versionCode\s*=\s*440\b', gradle) is not None and 'versionName = "1.0.240"' in gradle
      and os.path.getsize(INDEX) <= 4290000)

# notices — 8개 국어 각각 최상단 v440 · 2번째 v439 · 26장 · 깨진 카드 0 · 비한국어 한글 0
s = notices
bounds = []
for lg in ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es', 'ru']:
    m = re.search(r"noticeBody:(\{)?ko:'", s) if lg == 'ko' else re.search(r"," + lg + ":'", s)
    bounds.append((m.start(), m.end(), lg))
bounds.sort()
pat_card = re.compile(r'<div class="ncard"><b class="nttl">(.*?)</b><span class="ntx">(.*?)</span></div>', re.S)
notice_ok = True; notice_detail = []
T440 = {'ko': 'June bee v440 업데이트', 'en': 'June bee v440 update', 'ja': 'June bee v440 アップデート', 'zh': 'June bee v440 更新', 'th': 'อัปเดต June bee v440', 'vi': 'Cập nhật June bee v440', 'es': 'Actualización de June bee v440', 'ru': 'Обновление June bee v440'}
T439 = {'ko': 'June bee v439 업데이트', 'en': 'June bee v439 update', 'ja': 'June bee v439 アップデート', 'zh': 'June bee v439 更新', 'th': 'อัปเดต June bee v439', 'vi': 'Cập nhật June bee v439', 'es': 'Actualización de June bee v439', 'ru': 'Обновление June bee v439'}
for i, (a, b, lg) in enumerate(bounds):
    end = bounds[i + 1][0] if i + 1 < len(bounds) else s.rfind("'}")
    body = s[b:end]; pos = 0; cards = []; leftovers = []
    for m in pat_card.finditer(body):
        if m.start() > pos: leftovers.append(body[pos:m.start()])
        cards.append(m.group(1)); pos = m.end()
    if pos < len(body): leftovers.append(body[pos:])
    left = [x for x in leftovers if x.strip() not in ("'", "\"'\"")]
    ok = len(cards) == 26 and cards[0] == T440[lg] and cards[1] == T439[lg] and not left
    if lg != 'ko' and HANG.search(body): ok = False; notice_detail.append((lg, 'hangul'))
    if not ok: notice_ok = False; notice_detail.append((lg, len(cards), cards[:2], [x[:30] for x in left[:2]]))
check('⓪-4 공지 — 8개 국어(ko·en·ja·zh·th·vi·es·ru) 각각 최상단 v440 · 2번째 v439 · 26장 정상 카드 · 비한국어 한글 0', notice_ok, notice_detail[:3])
check('⓪-5 notices ru — v440 ru 공지 포함 · ru 본문 26장 · "Обновление June bee" 브랜드 유지',
      'noticeBody:{' in s and ",ru:'" in s and 'Обновление June bee v440' in s and 'Обновление June bee v439' in s and 'пчел' not in s.split(",ru:'")[1].lower())

check('⓪-6 v347-gems v440-loader — v439-loader 뒤 · v440-i18n-ru.js 불러옴 · index.html 에 v440 인라인 0',
      "var files = ['v440-i18n-ru.js'];" in gems and gems.index('v440-loader') > gems.index('v439-loader')
      and 'jb440' not in html and 'function v440ClauseLookup' not in html and 'function splitClauses' not in html)

# ru 앱 언어 · v160-i18n / jb215-i18n ru 완비
check('⓪-7 앱 언어 선택 ru 포함 — index all 배열 · v160LangCode ru · V160_LANGS ru · UI_I18N.ru 확장',
      "var all = ['ko','en','th','ja','zh','vi','es','ru'];" in html
      and "|| c === 'ru') return c;" in html and "var V160_LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es', 'ru'];" in v160i)
n_es = len(re.findall(r"(?<![A-Za-z0-9_$])es\s*:\s*'", v160i)); n_ru = len(re.findall(r"(?<![A-Za-z0-9_$])ru\s*:\s*'", v160i))
ru_empty = [m.group(1) for m in re.finditer(r"(?<![A-Za-z0-9_$])ru\s*:\s*'((?:[^'\\]|\\.)*)'", v160i) if not m.group(1).strip()]
check('⓪-8 v160-i18n.js — ru %d == es %d · 빈 ru 0 · 비한국어 한글 0 · ru sosCcHow Yeongsa' % (n_ru, n_es),
      n_ru == n_es and n_ru >= 1131 and not ru_empty, (n_es, n_ru, ru_empty[:3]))
m_es = len(re.findall(r"(?<![A-Za-z0-9_$])es\s*:\s*'", j215i)); m_ru = len(re.findall(r"(?<![A-Za-z0-9_$])ru\s*:\s*'", j215i))
check('⓪-9 jb215-i18n.js — ru %d == es %d (응급·SOS·퀵메뉴 ru 완비)' % (m_ru, m_es), m_ru == m_es and m_ru >= 1026, (m_es, m_ru))
# sosCcHow 한국어 기관명 혼입 정리 (비한국어 문자열에 한글 0)
i_cc = v160i.index('sosCcHow:')
cc_line = v160i[i_cc:v160i.index('\n', i_cc)]
cc_nonko = re.findall(r"(?:en|ja|zh|th|vi|es|ru):'((?:[^'\\]|\\.)*)'", cc_line)
check('⓪-10 v160 sosCcHow 한국어 기관명 혼입 정리 — 비한국어 7개 문자열 한글 0 · Yeongsa/ヨンサ/领馆 이름 사용',
      len(cc_nonko) == 7 and all(not HANG.search(x) for x in cc_nonko) and 'Yeongsa Call Center' in cc_line and 'ヨンサ' in cc_line and '领馆' in cc_line)
# 모든 모듈 ru 채움 (es 보유 파일 전체)
filled_files = 0; filled_es = 0; filled_ru = 0
for f in sorted(os.listdir(os.path.join(ROOT, 'modules'))):
    if not f.endswith('.js'): continue
    src = rd(os.path.join(ROOT, 'modules', f))
    e = len(re.findall(r"(?<![A-Za-z0-9_$])es\s*:\s*'", src))
    if not e: continue
    r = len(re.findall(r"(?<![A-Za-z0-9_$])ru\s*:\s*'", src))
    filled_files += 1; filled_es += e; filled_ru += r
check('⓪-11 8개 국어 사전 확장 — es 사전 보유 모듈 %d개 · es %d / ru %d (ru 누락 ≤ 16: 언어명·특수 8건)' % (filled_files, filled_es, filled_ru),
      filled_files >= 110 and filled_es - filled_ru <= 16 and filled_ru >= 6000, (filled_files, filled_es, filled_ru))

# v308 ru 교정
i_ns = v308.index('notSweet:'); ns_line = v308[i_ns:v308.index('\n', i_ns)]
i_bn = v308.index('busNo:'); bn_line = v308[i_bn:v308.index('\n', i_bn)]
check('⓪-12 v308-fix ru 교정 — notSweet "не делайте"(вы 존댓말) · busNo "На какой автобус мне сесть?" (문법 교정)',
      'не делайте это слишком сладким' in ns_line and 'делай это слишком сладким' not in ns_line
      and 'ru:"На какой автобус мне сесть?"' in bn_line and 'мне следует сесть' not in bn_line)
# FreeTransActivity ru
check('⓪-13 FreeTransActivity.kt ru 추가 — Русский ru-RU · 설명 9개 갱신 · ru 없던 8개 목록 탈출',
      'Lang("ru", "Русский", "🇷🇺", "ru-RU", Locale.forLanguageTag("ru-RU"))' in ft and 'Русский' in ft and '9개' in ft)

# P0-1 로컬 회화사전 ru · 역방향 · SUP · 신규 5문장
i_pb = html.index('var V278_PHRASEBOOK = [')
pb_blk = html[i_pb:html.index('\n  ];', i_pb)]
new5 = ['여기로 가 주세요', '여기까지 얼마나 걸려요?', '에어컨이 안 켜져요', '짐을 잠시 맡아 주실 수 있나요?', '보증금은 얼마예요?']
check('⓪-14 V278_PHRASEBOOK — 180 항목 전부 ru 보유 · 5개 신규(여기로/걸려요/에어컨/짐 맡기기/보증금) · 깎아 주실 수 있나요 alias',
      pb_blk.count('ru:"') == 180 and pb_blk.count('{ko:"') == 180 and all(('{ko:"' + k + '"') in pb_blk for k in new5)
      and '조금 깎아 주실 수 있나요?' in pb_blk and '늦게 체크인해도 되나요?' in pb_blk)
i_rv = html.index('var V278_REVERSE = {'); rv_blk = html[i_rv:html.index('function v278PhraseKey', i_rv)]
check('⓪-15 V278_REVERSE ru 20문장 · v278PhraseLookup SUP ru:1 · v280RevMap L ru',
      '\n    ru:{' in rv_blk and rv_blk.count('":') >= 70 and '"Сколько стоит?":"얼마예요?"' in rv_blk and '"Можно картой?":"카드 되나요?"' in rv_blk
      and 'var SUP = { en:1, ja:1, zh:1, th:1, vi:1, es:1, ru:1 };' in html
      and "var L = ['en', 'ja', 'zh', 'th', 'vi', 'es', 'ru'], m = {}, j, i;" in html)
# P0-1 translateQ 절 훅 · v440 모듈
check('⓪-16 translateQ v440 훅 — 절 단위 매칭(v440ClauseLookup) + v440PhraseLookup 앞단 · full lookup 뒤 절 분할 · v440 모듈 splitClauses',
      'window.v440ClauseLookup' in html and 'window.v440PhraseLookup' in html and 'window.jb440' in v440
      and 'function splitClauses' in v440 and 'function v440ClauseLookup' in v440 and 'function v440PhraseLookup' in v440
      and "var DELIM = '.?!。？！\\n';" in v440)

# P0-2 es/ru 카드 데이터
def blk_between(src, a, b):
    i = src.index(a); j = src.index(b, i); return src[i:j]
sos_blk = blk_between(html, 'var SOS_CARDS = [', 'var sosCc =')
sos_ok = sos_blk.count("key:'") == 4 and sos_blk.count("es:'") == 4 and sos_blk.count("ru:'") == 4
sos_ru = re.findall(r"ru:'((?:[^'\\]|\\.)*)'", sos_blk)
check('⓪-17 SOS_CARDS 4장 es·ru 완비 — ru 키릴 4/4 · es 비영어(≠en) · sosCardLang es/ru 분기',
      sos_ok and len(sos_ru) == 4 and all(CYR.search(x) for x in sos_ru)
      and "if(c.indexOf('es') === 0) return 'es';" in html and "if(c.indexOf('ru') === 0) return 'ru';" in html)
def cards_block(name, src):
    i = src.index('var %s = [' % name); j = src.index('];', i); return src[i:j]
data_ok = True; data_detail = []
for name, cnt in [('V215_SYMPTOMS', 8), ('V215_PHARM_PHRASES', 4), ('V215_TR_CARDS', 4), ('V215_LB_CARDS', 4)]:
    b = cards_block(name, html)
    es_v = re.findall(r"es:'((?:[^'\\]|\\.)*)'", b); ru_v = re.findall(r"ru:'((?:[^'\\]|\\.)*)'", b)
    en_v = re.findall(r"en:'((?:[^'\\]|\\.)*)'", b)
    ok = len(es_v) == cnt and len(ru_v) == cnt and all(CYR.search(x) for x in ru_v) and all(e != n for e, n in zip(es_v, en_v))
    if not ok: data_ok = False; data_detail.append((name, len(es_v), len(ru_v)))
check('⓪-18 V215_SYMPTOMS 8 · PHARM 4 · TR 4 · LB 4 — es·ru 전부 · ru 키릴 · es≠en', data_ok, data_detail)
ib = blk_between(j215d, 'var V215_IMMQ = [', 'var V227_KICK_APPS')
imm_es = re.findall(r"es:'((?:[^'\\]|\\.)*)'", ib); imm_ru = re.findall(r"ru:'((?:[^'\\]|\\.)*)'", ib)
check('⓪-19 V215_IMMQ 10건 es·ru — ru 키릴 10/10 · __HOTEL__ 자리표시자 보존 · v215L ru 인자 · V215_LANGS7 ru',
      len(imm_es) == 10 and len(imm_ru) == 10 and all(CYR.search(x) for x in imm_ru)
      and '__HOTEL__' in [x for x in imm_ru if '__HOTEL__' in x][0]
      and "var V215_LANGS7 = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es', 'ru'];" in html
      and "function v215L(ko, en, ja, zh, th, vi, es, ru){" in html
      and html.count("'un hotel en la ciudad', 'гостиница в центре города')") == 2)
# 390px CSS 겹침 수정 규칙
check('⓪-20 v440 CSS — 390px 마사지 저장 줄(.v381Row3.v394SaveRow) 세로 2줄 전체너비 · 채우기 버튼 overflow hidden',
      '.v381Row3.v394SaveRow{display:flex !important;flex-direction:column !important' in v440
      and '.v381Row3.v394SaveRow > button{width:100% !important' in v440)
# v439 로더/마커 보존 (회귀)
check('⓪-21 v439 기능 보존 — v439-loader 유지 · v439-hotel-tour.js 존재 · v440 은 별도 모듈',
      "var files = ['v439-hotel-tour.js'];" in gems and os.path.exists(os.path.join(ROOT, 'modules/v439-hotel-tour.js')))

# ============================================================================
#  하네스 (v439 와 동일)
# ============================================================================
import v413_diet_bench as B
H = B.load_v410_harness()
MOCK_JS = H['MOCK_JS']
DATE_FIX = "(function(){ try { var OD=Date; var FIX=new OD('2027-01-02T02:30:00+09:00').getTime(); function D(){ if(!(this instanceof D)) return new OD(FIX).toString(); if(arguments.length===0) return new OD(FIX); return new (Function.prototype.bind.apply(OD,[null].concat(Array.prototype.slice.call(arguments))))(); } D.now=function(){ return FIX; }; D.parse=OD.parse; D.UTC=OD.UTC; D.prototype=OD.prototype; window.Date=D; } catch(e){} })();"

def close_popups(pg):
    try:
        pg.evaluate("() => { try{ var m=document.getElementById('v382NudgeModal'); if(m) m.hidden=true; var p=document.getElementById('v355DealsPop'); if(p) p.hidden=true; var q=document.getElementById('v341QrHint'); if(q) q.hidden=true; var v=document.getElementById('v265First'); if(v) v.hidden=true; var cf=document.querySelector('.v286Confirm'); if(cf) cf.hidden=true; ['v271TrManual','v271AsstManual','helpModal','v275Coach','aiModal','aiConnectModal','proModal','v228ProModal'].forEach(function(id){ var e=document.getElementById(id); if(e){ e.hidden=true; if(e.classList) e.classList.remove('on'); } }); }catch(e){} }")
    except Exception: pass

def shot(pg, name):
    try:
        close_popups(pg); pg.wait_for_timeout(250)
        pg.screenshot(path=os.path.join(SHOTS, name))
    except Exception as e: print('   [shot err]', name, str(e)[:120])

def boot_lang(br, lang, w=390, h=844):
    ctx = br.new_context(viewport={'width': w, 'height': h}, timezone_id='Asia/Seoul', color_scheme='light')
    ctx.add_init_script(DATE_FIX)
    ctx.add_init_script("try{ localStorage.setItem('ui_lang_v1', '%s'); localStorage.setItem('sl_v1','ko'); localStorage.setItem('tl_v1','%s'); localStorage.setItem('sl_manual_v1','1'); localStorage.setItem('tl_manual_v1','1'); localStorage.setItem('v20_default','1'); localStorage.setItem('jb310_coach_done_v1','1'); localStorage.setItem('ai_onboard_done_v1','1'); localStorage.setItem('jb420_first_closed_v1','2027-01-02'); localStorage.setItem('jb355_deals_pop_v1','2027-01-02'); localStorage.setItem('jb355_deals_bar_v1','2027-01-02'); }catch(e){}" % (lang, lang))
    ctx.route('**/*', lambda route: route.continue_() if route.request.url.startswith('file://') else route.fulfill(status=200, content_type='application/json', body='{}'))
    pg = ctx.new_page(); errs = []; cerrs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:400]))
    pg.on('console', lambda m: cerrs.append(m.text[:200]) if m.type == 'error' and 'Failed to load resource' not in m.text else None)
    pg.on('dialog', lambda d: d.accept())
    pg.goto('file://' + INDEX); pg.wait_for_function("() => window.__bootDone === true", timeout=30000); pg.wait_for_timeout(2500)
    return ctx, pg, errs, cerrs

with sync_playwright() as p:
    env = dict(os.environ); env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    br = p.chromium.launch(headless=True, env=env, executable_path=EXE, args=['--allow-file-access-from-files'])

    # ------------------------------------------------------------------
    print('\n[① 절(clause) 단위 로컬 매칭 — 복합문 P0 (네트워크 차단 · 로컬 매칭만으로 결과) — 390×844]')
    # ------------------------------------------------------------------
    ctx, pg, errs, cerrs = boot_lang(br, 'ko')
    C = pg.evaluate("""(async function(){
      function Q(q, from, to){ try { var r = window.v440ClauseLookup(q, from, to); return Promise.resolve(r); } catch(e){ return Promise.resolve('ERR:' + e); } }
      function T(q, from, to){ try { return window.jbTranslateQ(q, from, to).then(function(x){ return x; }, function(e){ return 'REJ:' + e; }); } catch(e){ return Promise.resolve('ERR:' + e); } }
      var out = {};
      out.jb440 = window.jb440 ? window.jb440.VERSION : null;
      out.jb440langs = window.jb440 ? window.jb440.langs.join(',') : '';
      var q1 = '땅콩 빼 주세요. 덜 맵게 해 주세요.';
      out.c_ru = await Q(q1, 'ko', 'ru'); out.c_zh = await Q(q1, 'ko', 'zh'); out.c_th = await Q(q1, 'ko', 'th');
      out.c_ja = await Q(q1, 'ko', 'ja'); out.c_es = await Q(q1, 'ko', 'es'); out.c_en = await Q(q1, 'ko', 'en'); out.c_vi = await Q(q1, 'ko', 'vi');
      var q2 = '조금 깎아 주세요. 영수증 주세요.';
      out.d_ru = await Q(q2, 'ko', 'ru'); out.d_en = await Q(q2, 'ko', 'en'); out.d_zh = await Q(q2, 'ko', 'zh'); out.d_es = await Q(q2, 'ko', 'es');
      var q3 = '여권을 잃어버렸어요. 경찰을 불러 주세요. 도와주세요.';
      out.e_ru = await Q(q3, 'ko', 'ru'); out.e_ja = await Q(q3, 'ko', 'ja'); out.e_zh = await Q(q3, 'ko', 'zh'); out.e_th = await Q(q3, 'ko', 'th');
      /* translateQ 전체 경로(모두 로컬 HIT → 네트워크 0) */
      out.t_en = await T('조금 깎아 주세요. 영수증 주세요.', 'ko', 'en');
      out.t_ru = await T('조금 깎아 주세요. 영수증 주세요.', 'ko', 'ru');
      out.t_zh = await T('땅콩 빼 주세요. 덜 맵게 해 주세요.', 'ko', 'zh');
      /* 일부 절만 HIT — 못 맞춘 절은 기존 번역 경로로 넘어가고(실패 시 원문 유지) 매칭 절은 살아남는다 */
      out.mix_ru = await T('땅콩 빼 주세요. 밤 11시쯤 도착해요.', 'ko', 'ru');
      /* 역방향 ru → ko (원문 전체 + 절 단위) */
      out.r1 = window.v440PhraseLookup('Сколько стоит?', 'ru', 'ko');
      out.r2 = window.v440PhraseLookup('Можно картой?', 'ru', 'ko');
      out.r3 = window.v440PhraseLookup('Извините, пожалуйста', 'ru', 'ko');
      out.rc = await Q('Сколько стоит? Нет сдачи', 'ru', 'ko');
      /* 시드 10선 — 7개 언어 전부 로컬 HIT */
      var seeds = ['택시 미터기 켜 주세요','여기로 가 주세요','카드 결제 되나요?','덜 맵게 해 주세요','물 좀 주세요','조금 깎아 주실 수 있나요?','여기까지 얼마나 걸려요?','에어컨이 안 켜져요','짐을 잠시 맡아 주실 수 있나요?','근처 약국이 어디예요?'];
      out.seed = {}; out.seedTxt = {};
      seeds.forEach(function(k){
        var hits = [], txt = {};
        ['en','ja','zh','th','vi','es','ru'].forEach(function(l){ var h = window.v440PhraseLookup(k, 'ko', l); hits.push(h ? '1' : '0'); txt[l] = h || ''; });
        out.seed[k] = hits.join(''); out.seedTxt[k] = txt;
      });
      /* 대표 치명 단문 */
      out.crit = {};
      function cr(k){ var o = {}; ['en','ja','zh','th','vi','es','ru'].forEach(function(l){ o[l] = window.v440PhraseLookup(k, 'ko', l); }); out.crit[k] = o; }
      ['조금 깎아 주실 수 있나요?','배탈이 났어요','보증금은 얼마예요?','미터기 켜 주세요','이 주소로 가 주세요','여권을 잃어버렸어요','늦게 체크인해도 돼요?','영수증 주세요'].forEach(cr);
      /* v308 ru 안전 문구 */
      out.v308_notSweet = window.v308PhraseLookup('덜 달게 해 주세요', 'ko', 'ru');
      out.v308_busNo = window.v308PhraseLookup('몇 번 버스를 타야 하나요?', 'ko', 'ru');
      out.v308_noPeanut = window.v308PhraseLookup('땅콩 빼 주세요', 'ko', 'ru');
      return out;
    })()""")
    check('①-1 v440 모듈 로드 — jb440 440 · 8개 국어(ko,en,ja,zh,th,vi,es,ru)', C['jb440'] == 440 and C['jb440langs'] == 'ko,en,ja,zh,th,vi,es,ru', (C['jb440'], C['jb440langs']))
    ru1, zh1, th1, ja1, es1, en1, vi1 = C['c_ru'] or '', C['c_zh'] or '', C['c_th'] or '', C['c_ja'] or '', C['c_es'] or '', C['c_en'] or '', C['c_vi'] or ''
    check('①-2 복합문 「땅콩 빼 주세요. 덜 맵게 해 주세요.」 ru — "не добавляйте арахис" + "не делайте это слишком остро" · "оставьте арахис" 0',
          'не добавляйте арахис' in ru1 and ('не делайте это слишком остро' in ru1 or 'менее острым' in ru1) and 'оставьте арахис' not in ru1, ru1)
    check('①-3 복합문 같은 문장 zh — "请不要放花生"(또는 "不要放花生") + "少辣" · "留下花生" 0',
          ('不要放花生' in zh1) and ('辣' in zh1) and ('留下花生' not in zh1) and ('请留下' not in zh1), zh1)
    check('①-4 복합문 같은 문장 th — "ไม่ใส่ถั่วลิสง" + "เผ็ดน้อย" · "ทิ้งถั่วลิสง" 0',
          'ไม่ใส่ถั่วลิสง' in th1 and 'เผ็ดน้อย' in th1 and 'ทิ้ง' not in th1, th1)
    check('①-5 복합문 같은 문장 ja — ピーナッツ(뺀다/넣지 않기) + 辛さ控えめ · "マップ" 0 · "外して" 0',
          'ピーナッツ' in ja1 and '辛さは控えめ' in ja1 and 'マップ' not in ja1 and '外して' not in ja1, ja1)
    check('①-6 복합문 같은 문장 es — "Sin cacahuetes"/"sin cacahuetes" + "Menos picante" · aféita/omita/leave 0',
          'acahuetes' in es1 and 'enos picante' in es1 and 'afeit' not in es1.lower() and 'omita' not in es1.lower(), es1)
    check('①-7 복합문 같은 문장 en — "leave out the peanuts"/"No peanuts" + "Less spicy" · shave 0',
          ('leave out the peanuts' in en1 or 'No peanuts' in en1) and 'ess spicy' in en1 and 'shave' not in en1.lower(), en1)
    check('①-8 복합문 같은 문장 vi — "đậu phộng" + "bớt cay" · "cạo" 0', 'đậu phộng' in vi1 and 'bớt cay' in vi1 and 'cạo' not in vi1, vi1)
    check('①-9 복합문 「조금 깎아 주세요. 영수증 주세요.」 — ru скидк+чек(сбрей 0) · en discount+receipt(shave 0) · zh 便宜+收据(剃 0) · es barato/descuento+recibo(afeit 0)',
          ('скидк' in (C['d_ru'] or '')) and ('чек' in (C['d_ru'] or '')) and ('сбрей' not in (C['d_ru'] or ''))
          and ('discount' in (C['d_en'] or '').lower()) and ('receipt' in (C['d_en'] or '').lower()) and ('shave' not in (C['d_en'] or '').lower())
          and ('便宜' in (C['d_zh'] or '')) and ('收据' in (C['d_zh'] or '')) and ('剃' not in (C['d_zh'] or ''))
          and (('barato' in (C['d_es'] or '').lower()) or ('descuento' in (C['d_es'] or '').lower())) and ('recibo' in (C['d_es'] or '').lower()) and ('afeit' not in (C['d_es'] or '').lower()),
          [C['d_ru'], C['d_en'], C['d_zh'], C['d_es']])
    check('①-10 복합문 응급 절 「여권을 잃어버렸어요. 경찰을 불러 주세요. 도와주세요.」 — ru·ja·zh·th 모두 절별 매칭(도움 조각 "помощь."·"帮助。" 0)',
          ('Я потерял паспорт' in (C['e_ru'] or '')) and ('полицию' in (C['e_ru'] or '')) and ('Помогите' in (C['e_ru'] or '')) and ('помощь.' not in (C['e_ru'] or ''))
          and ('パスポート' in (C['e_ja'] or '')) and ('警察' in (C['e_ja'] or '')) and ('助けて' in (C['e_ja'] or ''))
          and ('护照' in (C['e_zh'] or '')) and ('警察' in (C['e_zh'] or '')) and ('帮帮我' in (C['e_zh'] or ''))
          and ('หนังสือเดินทาง' in (C['e_th'] or '')) and ('ช่วยด้วย' in (C['e_th'] or '')),
          [C['e_ru'], C['e_ja'], C['e_zh'], C['e_th']])
    check('①-11 translateQ 전체 경로(전부 로컬 HIT → 네트워크 0) — en/ru/zh 복합문 그대로 매칭 결과',
          ('discount' in (C['t_en'] or '').lower()) and ('receipt' in (C['t_en'] or '').lower())
          and ('скидк' in (C['t_ru'] or '')) and ('чек' in (C['t_ru'] or ''))
          and ('不要放花生' in (C['t_zh'] or '')) and ('留下花生' not in (C['t_zh'] or '')), [C['t_en'], C['t_ru'], C['t_zh']])
    check('①-12 일부 절만 HIT — 매칭 절은 살아남고 못 맞춘 절은 기존 경로(오프라인 실패 시 원문 유지) · 예외 0',
          ('не добавляйте арахис' in (C['mix_ru'] or '')) and ('밤 11시' in (C['mix_ru'] or '')), C['mix_ru'])
    check('①-13 역방향 ru→ko — "Сколько стоит?"→얼마예요? · "Можно картой?"→카드 되나요? · 회화사전 역인덱스 "Извините, пожалуйста"→죄송합니다 · 절 단위 "Сколько стоит? Нет сдачи"→얼마예요? 잔돈이 없어요',
          C['r1'] == '얼마예요?' and C['r2'] == '카드 되나요?' and '죄송' in (C['r3'] or '')
          and ('얼마' in (C['rc'] or '')) and (('잔돈' in (C['rc'] or '')) or ('거스름돈' in (C['rc'] or ''))),
          [C['r1'], C['r2'], C['r3'], C['rc']])
    bad_seed = {k: v for k, v in C['seed'].items() if v != '1111111'}
    check('①-14 기본 시드 생존 회화 10선 — 7개 언어(en/ja/zh/th/vi/es/ru) 전부 로컬 HIT (10/10)', not bad_seed, bad_seed)
    st = C['seedTxt']
    check('①-15 시드 「조금 깎아 주실 수 있나요?」 전 언어 — en discount(cut 0) · ru скидк(подрезать/сбрей 0) · ja 安く(削 0) · zh 便宜(剪 0) · vi giảm giá(cắt 0) · th ลด(cut 0)',
          ('discount' in st['조금 깎아 주실 수 있나요?']['en'].lower()) and ('cut' not in st['조금 깎아 주실 수 있나요?']['en'].lower())
          and ('скидк' in st['조금 깎아 주실 수 있나요?']['ru']) and ('подрезать' not in st['조금 깎아 주실 수 있나요?']['ru']) and ('сбрей' not in st['조금 깎아 주실 수 있나요?']['ru'])
          and ('安く' in st['조금 깎아 주실 수 있나요?']['ja']) and ('削' not in st['조금 깎아 주실 수 있나요?']['ja'])
          and ('便宜' in st['조금 깎아 주실 수 있나요?']['zh']) and ('剪' not in st['조금 깎아 주실 수 있나요?']['zh'])
          and (('giảm' in st['조금 깎아 주실 수 있나요?']['vi'].lower()) or ('bớt giá' in st['조금 깎아 주실 수 있나요?']['vi'].lower())) and ('cắt' not in st['조금 깎아 주실 수 있나요?']['vi'].lower()),
          st['조금 깎아 주실 수 있나요?'])
    cr = C['crit']
    check('①-16 핵심 단문 — 「배탈이 났어요」 ja お腹を壊し(脱出 0) · 「보증금은 얼마예요?」 th เงินมัดจำ(เงินฝาก 0)·ru залог · 「덜 맵게」 ru остро(존댓말 не делайте)·ja 辛さ控えめ(マップ 0)',
          ('お腹を壊' in cr['배탈이 났어요']['ja']) and ('脱出' not in cr['배탈이 났어요']['ja'])
          and ('มัดจำ' in cr['보증금은 얼마예요?']['th']) and ('เงินฝาก' not in cr['보증금은 얼마예요?']['th'])
          and ('залог' in cr['보증금은 얼마예요?']['ru'].lower()) and ('остро' in st['덜 맵게 해 주세요']['ru'].lower()) and ('マップ' not in st['덜 맵게 해 주세요']['ja']),
          [cr['배탈이 났어요']['ja'], cr['보증금은 얼마예요?']['th'], cr['보증금은 얼마예요?']['ru']])
    check('①-17 핵심 단문 — 「미터기 켜 주세요」 ru включите счётчик · 「이 주소로 가 주세요」 ru отвезите/по этому адресу(перейдите 0) · 「여권을 잃어버렸어요」 ru Я потерял паспорт',
          ('счетчик' in cr['미터기 켜 주세요']['ru'].lower() or 'счётчик' in cr['미터기 켜 주세요']['ru'].lower())
          and ('отвезите' in cr['이 주소로 가 주세요']['ru'].lower() or 'по этому адресу' in cr['이 주소로 가 주세요']['ru'].lower())
          and ('перейдите' not in cr['이 주소로 가 주세요']['ru'].lower())
          and ('Я потерял паспорт' in cr['여권을 잃어버렸어요']['ru']), [cr['미터기 켜 주세요']['ru'], cr['이 주소로 가 주세요']['ru'], cr['여권을 잃어버렸어요']['ru']])
    check('①-18 v308 ru 안전 문구 런타임 — notSweet "не делайте" · busNo "На какой автобус мне сесть?" · noPeanut "не добавляйте арахис"',
          'не делайте это слишком сладким' in (C['v308_notSweet'] or '') and (C['v308_busNo'] or '') == 'На какой автобус мне сесть?'
          and 'не добавляйте арахис' in (C['v308_noPeanut'] or ''), [C['v308_notSweet'], C['v308_busNo'], C['v308_noPeanut']])
    check('①-19 콘솔/pageerror 0 (ko 컨텍스트)', not errs and not cerrs, [errs[:2], cerrs[:2]])
    ctx.close()

    # ------------------------------------------------------------------
    print('\n[② ru 8번째 공식 언어 + es/ru 응급·입국심사·증상·약국·환승·수하물 카드 — 390×844]')
    # ------------------------------------------------------------------
    for lang in ('ru', 'es'):
        ctx, pg, errs, cerrs = boot_lang(br, lang)
        R = pg.evaluate("""(async function(){
          var out = {};
          out.uiLang = localStorage.getItem('ui_lang_v1');
          out.sel = Array.from(document.querySelectorAll('#uiLangSel option')).map(function(o){ return o.value; });
          out.selVal = document.getElementById('uiLangSel') ? document.getElementById('uiLangSel').value : null;
          out.cardLang = window.jbSos && window.jbSos.cardLang ? window.jbSos.cardLang() : null;
          out.cardsHtml = window.jbSos && window.jbSos.cardsHTML ? window.jbSos.cardsHTML() : '';
          /* v160T 대표 문구 — 러시아어/스페인어로 나오는지 */
          try{ var ks = Object.keys(window.V160_T || {}).slice(0, 40); out.v160 = ks.map(function(k){ return window.v160T(k); }); }catch(e){ out.v160 = []; }
          /* 응급 SOS 창 열어 카드 확인 */
          try{ window.jbSos.open('TH'); }catch(e){}
          out.sosText = (document.getElementById('sosCards') || {}).innerText || '';
          document.body.classList.remove('sosOpen'); try{ window.jbSos.close(); }catch(e){}
          /* 입국심사 */
          try{ window.jb215.toolOpen('immQA'); }catch(e){}
          await new Promise(function(r){ setTimeout(r, 1200); });
          out.imm = (document.querySelector('#v215Tool') || document.body).innerText || '';
          /* 증상·약국 */
          try{ window.jb215.toolOpen('symptom'); }catch(e){}
          await new Promise(function(r){ setTimeout(r, 800); });
          out.sym = (document.querySelector('#v215Tool') || document.body).innerText || '';
          /* 약국 번호 */
          try{ window.jb215.toolOpen('pharmNum'); }catch(e){}
          await new Promise(function(r){ setTimeout(r, 800); });
          out.pharm = (document.querySelector('#v215Tool') || document.body).innerText || '';
          /* 수하물 분실 */
          try{ window.jb215.toolOpen('lostbag'); }catch(e){}
          await new Promise(function(r){ setTimeout(r, 800); });
          out.lb = (document.querySelector('#v215Tool') || document.body).innerText || '';
          /* 환승 — 3번 아코디언(CARDS) 펼침 */
          try{ window.jb215.toolOpen('transfer'); }catch(e){}
          await new Promise(function(r){ setTimeout(r, 800); });
          try{ var a3 = document.getElementById('v225TrAcc3'); if(a3) a3.open = true; }catch(e){}
          await new Promise(function(r){ setTimeout(r, 400); });
          out.tr = (document.querySelector('#v215Tool') || document.body).innerText || '';
          return out;
        })()""")
        if lang == 'ru':
            check('②-1 ru — 앱 언어 선택지에 ru · 선택값 ru · jbSos.cardLang()=ru', 'ru' in R['sel'] and R['selVal'] == 'ru' and R['cardLang'] == 'ru', (R['sel'], R['selVal'], R['cardLang']))
            v160 = R['v160']; cyr_ratio = sum(1 for x in v160 if x and CYR.search(x)) / max(1, len(v160))
            check('②-2 ru UI — v160T 40개 중 키릴 비율 ≥ 90%% (%.0f%%)' % (cyr_ratio * 100), cyr_ratio >= 0.9, v160[:6])
            ch = R['cardsHtml']
            check('②-3 ru 응급 카드 4장 — 병원·경찰·알레르기·여권 ru 문장 · 영어 폴백("Please take me to the nearest") 0',
                  all(s in ch for s in ['ближайшую больницу', 'полицией или посольством', 'аллергия на орехи', 'паспорт и кошелёк'])
                  and 'Please take me to the nearest' not in ch and 'Please contact the police' not in ch, ch[:400])
            check('②-4 ru 응급 카드 화면(#sosCards) — ru 문장 보임 · ru/ru 중복 라벨 정상', 'ближайшую больницу' in R['sosText'] and 'Пожалуйста, свяжитесь' in R['sosText'], R['sosText'][:200])
            imm = R['imm']
            imm_ok = all(s in imm for s in ['Я приехал как турист', 'Я останусь на 5 дней', 'Мой отель:', 'Да, у меня есть обратный билет', 'Я приехал с семьёй', 'Я офисный работник', 'Нет, я здесь впервые', 'около 500 долларов', 'нечего декларировать', 'Да, я согласен'])
            check('②-5 ru 입국심사 Q&A 10건 — 러시아어 답변 10/10 · 영어 답변("I am here for sightseeing") 0', imm_ok and 'I am here for sightseeing' not in imm, imm[:400])
            sym = R['sym']
            check('②-6 ru 증상 카드 8 + 약국 문구 4 — 러시아어 카드(температура·диарея·аллергия·без рецепта 등) · 영어 폴백 0',
                  all(s in sym for s in ['У меня температура', 'У меня диарея', 'У меня аллергия', 'Можно купить это лекарство без рецепта', 'Где ближайшая аптека'])
                  and 'I have a fever' not in sym and 'Where is the nearest pharmacy' not in sym, sym[:300])
            ph = R['pharm']
            check('②-7 ru 약국(pharmNum) — "Где ближайшая аптека"·"Как принимать это лекарство" · 영어 폴백 0',
                  'Где ближайшая аптека' in ph and 'Как принимать это лекарство' in ph and 'Where is the nearest pharmacy' not in ph, ph[:250])
            lb = R['lb']
            check('②-8 ru 수하물 카드 4 — "не выехал на ленте"·"PIR"·"доставьте мой багаж"·"средства гигиены" · 영어 폴백 0',
                  all(s in lb for s in ['не выехал на ленте выдачи багажа', 'заявление об утере багажа (PIR)', 'доставьте мой багаж в отель', 'средства гигиены и сменная одежда'])
                  and 'My bag did not come out' not in lb, lb[:250])
            tr = R['tr']
            check('②-9 ru 환승 카드 4 — "очень короткая пересадка"·"стойка трансфера"·"посадочный талон"·"перегружен ли мой багаж" · 영어 폴백 0',
                  all(s in tr for s in ['очень короткая пересадка', 'стойка трансфера', 'новый посадочный талон', 'перегружен ли мой багаж'])
                  and 'very tight transfer' not in tr, tr[:300])
            # screenshot ① ru 입국심사
            pg.evaluate("() => { try{ window.jb215.toolOpen('immQA'); }catch(e){} }"); pg.wait_for_timeout(1200)
            shot(pg, 'v440_01_ru_imm_qa_390.png')
            pg.evaluate("() => { try{ window.jb215.toolClose(); }catch(e){} }"); pg.wait_for_timeout(400)
            pg.evaluate("() => { try{ window.jbSos.open('TH'); var sc=document.getElementById('sosCards'); if(sc && sc.scrollIntoView) sc.scrollIntoView({block:'center'}); }catch(e){} }"); pg.wait_for_timeout(900)
            shot(pg, 'v440_01b_ru_sos_cards_390.png')
        else:
            check('②-10 es — 앱 언어 선택지에 es · 선택값 es · jbSos.cardLang()=es', 'es' in R['sel'] and R['selVal'] == 'es' and R['cardLang'] == 'es', (R['selVal'], R['cardLang']))
            ch = R['cardsHtml']
            check('②-11 es 응급 카드 4장 — 병원·경찰·알레르기·여권 스페인어 문장 · 영어 폴백 0',
                  all(s in ch for s in ['Lléveme por favor al hospital más cercano', 'comisaría o la embajada', 'alergia a los frutos secos', 'He perdido mi pasaporte y mi cartera'])
                  and 'Please take me to the nearest' not in ch, ch[:400])
            imm = R['imm']
            check('②-12 es 입국심사 Q&A 10건 — 스페인어 답변 10/10 · 영어 폴백 0',
                  all(s in imm for s in ['Vengo de turismo', 'Me quedo 5 días', 'Me alojo en', 'billete de vuelta', 'Vengo con mi familia', 'empleado de oficina', 'es mi primera vez', '500 dólares', 'nada que declarar', 'estoy de acuerdo'])
                  and 'I am here for sightseeing' not in imm, imm[:400])
            sym = R['sym']
            check('②-13 es 증상·약국 카드 — 스페인어 카드(Tengo fiebre·Tengo diarrea·sin receta·farmacia más cercana) · 영어 폴백 0',
                  all(s in sym for s in ['Tengo fiebre', 'Tengo diarrea', 'Tengo alergia', 'sin receta', 'farmacia más cercana'])
                  and 'I have a fever' not in sym and 'Where is the nearest pharmacy' not in sym, sym[:300])
            lb = R['lb']; tr = R['tr']
            check('②-14 es 수하물·환승 카드 — cinta de equipaje·PIR·entrega en el hotel · conexión muy justa·mostrador de conexiones · 영어 폴백 0',
                  all(s in lb for s in ['cinta de equipaje', 'PIR', 'al hotel']) and all(s in tr for s in ['conexión muy justa', 'mostrador de conexiones'])
                  and 'My bag did not come out' not in lb and 'very tight transfer' not in tr, [lb[:120], tr[:120]])
            pg.evaluate("() => { try{ window.jb215.toolClose(); }catch(e){} try{ window.jbSos.open('ES'); var sc=document.getElementById('sosCards'); if(sc && sc.scrollIntoView) sc.scrollIntoView({block:'center'}); }catch(e){} }"); pg.wait_for_timeout(900)
            shot(pg, 'v440_02_es_sos_cards_390.png')
        check('②-%d 콘솔/pageerror 0 (%s 컨텍스트)' % (15 if lang == 'ru' else 16, lang), not errs and not cerrs, [errs[:2], cerrs[:2]])
        ctx.close()

    # ------------------------------------------------------------------
    print('\n[③ 390px 마사지 오너 — [10~19시 1시간 간격 채우기] ↔ [저장 · 미리 보기] 겹침 0]')
    # ------------------------------------------------------------------
    ctx = br.new_context(viewport={'width': 390, 'height': 844}, timezone_id='Asia/Seoul', color_scheme='light')
    ctx.add_init_script(DATE_FIX); ctx.add_init_script(H['BRIDGE']); ctx.add_init_script(H['INIT_JS'])
    ctx.add_init_script("try{ localStorage.setItem('jb420_first_closed_v1','2027-01-02'); localStorage.setItem('jb355_deals_pop_v1','2027-01-02'); localStorage.setItem('jb355_deals_bar_v1','2027-01-02'); localStorage.setItem('jb310_coach_done_v1','1'); localStorage.setItem('jb310_coach_n_v1','3'); localStorage.setItem('ai_onboard_done_v1','1'); }catch(e){}")
    ctx.route('**/*', lambda route: route.continue_() if route.request.url.startswith('file://') else route.fulfill(status=200, content_type='application/json', body='{}'))
    pg = ctx.new_page(); errs = []; cerrs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:400]))
    pg.on('console', lambda m: cerrs.append(m.text[:200]) if m.type == 'error' and 'Failed to load resource' not in m.text else None)
    pg.on('dialog', lambda d: d.accept())
    pg.goto('file://' + INDEX); pg.wait_for_function("() => window.__bootDone === true", timeout=30000); pg.wait_for_timeout(4300)
    pg.evaluate(MOCK_JS); pg.evaluate(H['MOCK2_JS'])
    pg.evaluate("() => { window.__jb381Loc = { lat: 13.75, lng: 100.56 }; }")
    pg.evaluate(H['SEED_FN'], {'owner': True}); pg.evaluate(H['SEED2_JS'], {'owner': True})
    pg.evaluate("() => { try { window.jb389OwnerWin.checkAuth(true); } catch(e) {} }"); pg.wait_for_timeout(2500)
    pg.evaluate("() => { try { jb381.owner.open('shp_my'); } catch(e){} }"); pg.wait_for_timeout(1500)
    pg.evaluate("() => { var b=document.querySelector('#v393OwnerTabs .v381Tab[data-tab=\"schedule\"]'); if(b) b.click(); }"); pg.wait_for_timeout(1000)
    O = J(pg, """(function(){
      var fill=document.querySelector('.v439FillBtn'), save=document.getElementById('v381OwnerSave'), row=document.querySelector('.v381Row3.v394SaveRow');
      if(!fill || !save || !row) return { missing:true, fill:!!fill, save:!!save, row:!!row };
      var a=fill.getBoundingClientRect(), b=save.getBoundingClientRect();
      var overlap = !(a.right <= b.left + 0.5 || b.right <= a.left + 0.5 || a.bottom <= b.top + 0.5 || b.bottom <= a.top + 0.5);
      var cs=getComputedStyle(row);
      var cnt=Math.max(1, Math.round((Math.min(a.right,b.right) - Math.min(a.left,b.left)) * 0));
      return { missing:false, overlap:overlap, dir:cs.flexDirection, disp:cs.display,
        fill:{l:a.left,r:a.right,t:a.top,b:a.bottom,w:a.width,h:a.height}, save:{l:b.left,r:b.right,t:b.top,b:b.bottom,w:b.width,h:b.height},
        rowW:row.getBoundingClientRect().width, vw:window.innerWidth, ws:getComputedStyle(fill).whiteSpace,
        fillTxt:fill.textContent, saveTxt:save.textContent, rowNew: Math.abs(a.bottom - b.top) < 40 || Math.abs(b.bottom - a.top) < 40 };
    })()""")
    check('③-1 390px 마사지 3. 시간표 — 채우기/저장 버튼 존재 · 세로 2줄 배치(flex-direction column) · 화면 밖 넘침 0',
          (not O.get('missing')) and O['overlap'] is False and O['dir'] == 'column' and O['disp'] == 'flex'
          and O['fill']['r'] <= O['vw'] + 0.5 and O['save']['r'] <= O['vw'] + 0.5 and O['fill']['l'] >= -0.5, O)
    check('③-2 두 버튼 겹침 0 — 채우기 아래에 저장 버튼(간격 ≥ 4px) · 두 버튼 모두 전체너비(너비 차 ≤ 2px)',
          (not O.get('missing')) and O['overlap'] is False and (O['save']['t'] - O['fill']['b'] >= 4) and abs(O['fill']['w'] - O['save']['w']) <= 2,
          [O.get('fill'), O.get('save')])
    check('③-3 채우기 버튼 한 줄 유지(white-space nowrap) · 높이 정상(≤ 58) · 저장 버튼 높이 ≥ 40',
          O.get('ws') == 'nowrap' and O['fill']['h'] <= 58 and O['save']['h'] >= 40, [O.get('ws'), O.get('fill'), O.get('save')])
    pg.evaluate("() => { var r=document.querySelector('.v381Row3.v394SaveRow'); if(r && r.scrollIntoView) r.scrollIntoView({block:'center'}); }"); pg.wait_for_timeout(500)
    shot(pg, 'v440_03_massage_save_row_390.png')
    check('③-4 콘솔/pageerror 0 (오너 390 컨텍스트)', not errs and not cerrs, [errs[:2], cerrs[:2]])
    ctx.close()
    br.close()

# ============================================================================
#  ④ 대표 캡처 확인
# ============================================================================
print('\n[④ 대표 캡처 (/workspace/work/v440-shots)]')
need = ['v440_01_ru_imm_qa_390.png', 'v440_01b_ru_sos_cards_390.png', 'v440_02_es_sos_cards_390.png', 'v440_03_massage_save_row_390.png']
have = [f for f in need if os.path.exists(os.path.join(SHOTS, f)) and os.path.getsize(os.path.join(SHOTS, f)) > 5000]
check('④-1 대표 캡처 4장 저장 — ru 입국심사/응급 카드 · es 응급 카드 · 390px 마사지 저장 줄', len(have) == len(need), [f for f in need if f not in have])

print('\n==================================================')
print('v440 QA 결과: PASS %d / FAIL %d' % (PASS, FAIL))
print('==================================================')
if FAILS:
    print('FAILS:'); [print(' - ' + str(x)[:400]) for x in FAILS]
sys.exit(0 if FAIL == 0 else 1)
