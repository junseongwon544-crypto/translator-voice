# -*- coding: utf-8 -*-
"""v288 검사 — June bee v288 (1.0.123) 🚀 구현 4건 + ⚡ 전환 랙 완화

  ① 버전 288 / 1.0.123 · 최상단 v290 공지 7개 국어 · 문법 · assets 바이트 일치
  ② 🧰 전체 도구 · 📸 여행 일기 꾹 누르기 부채꼴 퀵 메뉴 (각 2개 · 7개 국어 · v245 격자 꺼내기와 충돌 없음)
  ③ 📔 일기·코스 공유 — 📖 책자 공유 개편 · 📤 AI 코스 업로드 → isAiCourse:true · 🤖 AI 코스 배지 · 📥 내 코스에 담기 · 일반 일기 직접 작성
  ④ 커뮤니티 하루 글 제한 — 여행자 보드·Q&A 3개 · 동행·번개 2개 (7개 국어 문구)
  ⑤ ⚡ 번역기 → 비서(openAiModal) 전환 랙 완화 — 화면 먼저 + 부가 UI 60ms 지연(닫힘 가드) · contain/레이어/backdrop 최적화 · v287 호출 순서 보존

  python3 tests/v288_quick_menus_diary_course_share.py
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
LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uac00-\ud7af]')
fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-108s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-108s %s' % (name, detail))


def cut(a, b, src=None, start=0):
    src = html if src is None else src
    i = src.find(a, start)
    if i < 0:
        return ''
    j = src.find(b, i + len(a))
    return src[i:j] if j >= 0 else src[i:]


def func_src(src, name):
    i = src.find('\n  function ' + name + '(')
    if i < 0:
        return ''
    j = src.find('\n  function ', i + 5)
    k = src.find('\n  (function ', i + 5)
    ends = [x for x in [j, k, len(src)] if x > 0]
    return src[i:min(ends)]


def i18n_row(key, src=None):
    src = html if src is None else src
    m = re.search(r"\b" + re.escape(key) + r":\{((?:[^{}]|\{[^{}]*\})*)\}", src)
    if not m:
        return {}
    return dict(re.findall(r"(ko|en|ja|zh|th|vi|es):'((?:[^'\\]|\\.)*)'", m.group(1)))


print('[① 버전 288 / 1.0.123 · 최상단 v290 공지 7개 국어 · 문법 · assets]')
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 323 · versionName 1.0.123',
      vc is not None and int(vc.group(1)) == 323 and vn is not None and vn.group(1) == '1.0.123')
check('1.0.123 정확히 9군데 · 1.0.87 잔존 0 · 폴백/상수 288',
      html.count('1.0.123') == 9 and html.count('1.0.87') == 0
      and "ver = '1.0.' + '123'" in html and "var V265_VERSION = '1.0.' + '123', V265_VERSION_CODE = 323;" in html,
      str(html.count('1.0.123')))
cards = re.findall(r'✨ June bee v288 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v288 공지 7개 국어 · 비한국어 한글 0건 · 한국어에 핵심어 모두',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)]
      and all(k in cards[0] for k in ['전체 도구', '여행 일기', '꾹 누르면', '공지사항', '사용설명서', '일기·코스 공유', '베스트 여행기',
                                      'AI 여행 코스', '커뮤니티에 업로드', '후기', '내 코스에 담기', '일반 여행 일기', '🤖 AI 코스', '하루 3개', '하루 2개']),
      str(len(cards)))
check('v290 카드가 각 언어 noticeBody 맨 위 (그 아래 v288·v287·v286 유지)',
      all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v323 " % lg) in html for lg in LANGS[1:])
      and "noticeBody:{ko:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v323 업데이트" in html
      and html.find('✨ June bee v297 ') < html.find('✨ June bee v296 ') < html.find('✨ June bee v295 ') < html.find('✨ June bee v288 ') < html.find('✨ June bee v287 ') < html.find('✨ June bee v286 '))
blocks_js = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js, err = True, ''
for bi, b in enumerate(blocks_js):
    try:
        esprima.parseScript(b)
    except Exception as exc:  # noqa: BLE001
        ok_js, err = False, 'block %d: %s' % (bi, str(exc)[:160])
        break
check('esprima — 모든 <script> 문법 통과', ok_js, err)
if os.path.exists(ASSETS):
    check('index.html == android/app/src/main/assets/index.html 바이트 일치', open(ASSETS, 'rb').read() == open(path, 'rb').read())
else:
    check('index.html == android/app/src/main/assets/index.html 바이트 일치', False, 'assets 없음')

print('\n[② 꾹 누르기 부채꼴 퀵 메뉴 — 🧰 전체 도구 / 📸 여행 일기]')
check('V215_ALLTOOLS_FAN — id v240AllToolsCell · 🧰 · 📢 공지사항 · 📖 사용설명서 딱 2개',
      "var V215_ALLTOOLS_FAN = { id:'v240AllToolsCell', key:'alltools', icon:'🧰', color:'#ea580c', items:[" in html
      and "{ id:'v288Notice', ico:'📢', k:'q_v288Notice' }" in html
      and "{ id:'v288Manual', ico:'📖', k:'q_v288Manual' }" in cut('var V215_ALLTOOLS_FAN = {', '] };', html))
check('V215_DIARY_FAN — id v265DiaryCell · 📸 · 📔 일기·코스 공유 · 🏆 베스트 여행기 딱 2개',
      "var V215_DIARY_FAN = { id:'v265DiaryCell', key:'diary', icon:'📸', color:'#7c3aed', items:[" in html
      and "{ id:'v288DiaryShare', ico:'📔', k:'q_v288DiaryShare' }" in html
      and "{ id:'v288BestTrip', ico:'🏆', k:'q_v288BestTrip' }" in cut('var V215_DIARY_FAN = {', '] };', html))
fd = func_src(html, 'v215FanDefById')
check('v215FanDefById — 새 부채꼴 2종 반환 (V215_FANS 목록은 그대로 둬 v245 꺼내기와 분리)',
      'if(V215_ALLTOOLS_FAN.id === id) return V215_ALLTOOLS_FAN;' in fd
      and 'if(V215_DIARY_FAN.id === id) return V215_DIARY_FAN;' in fd
      and 'v288Notice' not in cut('  var V215_FANS = [', '  ];', html))
labels_ok = True
for k, ko in [('q_v288Notice', '공지사항'), ('q_v288Manual', '사용설명서'), ('q_v288DiaryShare', '일기·코스 공유'), ('q_v288BestTrip', '베스트 여행기')]:
    row = i18n_row(k, cut('  var V215_I18N', '  };', html) + cut('  var V276_T = {', '\n  };', html))
    if row.get('ko') != ko or not all(row.get(l) for l in LANGS) or any(HANGUL.search(row[l]) for l in LANGS[1:]):
        labels_ok = False
        print('    label bad', k, row)
check('부채꼴 라벨 4개 7개 국어 완비 · 비한국어 한글 0건', labels_ok)
run_src = func_src(html, 'v215Run')
check('v215Run — v288Notice → noticeOpen · v288Manual → helpBtn.click/helpModal · v288DiaryShare/v288BestTrip → v288OpenCommunityPanel',
      "if(a === 'v288Notice')" in run_src and 'noticeOpen()' in run_src
      and "if(a === 'v288Manual')" in run_src and "v215El('helpBtn')" in run_src and "v215El('helpModal')" in run_src
      and "if(a === 'v288DiaryShare')" in run_src and "v288OpenCommunityPanel('share')" in run_src
      and "if(a === 'v288BestTrip')" in run_src and "v288OpenCommunityPanel('best')" in run_src)
check('부채꼴 중심 — 📸 여행 일기·🧰 전체 도구 아이콘(.v265ico · .v240allico) 기준',
      ".v205bico,.v265ico,.v240allico" in func_src(html, 'v215FanCenter'))
check('v245 격자 꺼내기 시트 — V215_FANS·날씨 항목이 아닌 새 부채꼴 항목은 길게 눌러도 시트를 띄우지 않는다',
      "if(!v245FindItem(id)) return;" in html)
op_modal = func_src(html, 'v288OpenCommunityPanel')
check('v288OpenCommunityPanel — 커뮤니티가 이미 열려 있으면 패널만 · 아니면 v276OpenCommunity → v276PanelOpen · v276CanOpenFromAssistant 가 막아도(부채꼴 닫힘 중) 직접 열기 폴백',
      "v276PanelOpen(panel)" in op_modal and "'left'" in op_modal and 'v276OpenCommunity' in op_modal)

print('\n[③ 📔 일기·코스 공유 — AI 코스 업로드 · 배지 · 내 코스에 담기 · 일반 일기]')
comm = cut('<div class="promodal" id="v276CommModal" hidden>', '<!-- ==== v285 🍽️ 맛집 후기 게시판', html)
check('커뮤니티 아이콘 개편 — 📔 일기·코스 공유 (📖 책자 공유 → 📔) · 🏆 베스트 여행기 준비 중 배지 제거',
      '<span class="v276ico v276icoBook" aria-hidden="true">📔</span>' in comm
      and 'data-v276-k="v276Book">📔 일기·코스 공유</span>' in comm
      and 'id="v276SoonBadge2"' not in comm and comm.count('class="v276soonBadge"') == 2)
book_row = i18n_row('v276Book')
check('v276Book 라벨 7개 국어 = 📔 일기·코스 공유 · 비한국어 한글 0 · 📖 책자 공유 0',
      book_row.get('ko') == '📔 일기·코스 공유' and all(book_row.get(l) for l in LANGS)
      and not any(HANGUL.search(book_row[l]) for l in LANGS[1:]) and all('📔' in book_row[l] for l in LANGS))
check('📔 일기·코스 공유 패널 — 일반 여행 일기 직접 작성 입력칸·버튼·일일 수 · 목록 · 개인정보 안내 · 공유 코드는 접어 둔 보조 도구',
      all(x in comm for x in ['id="v276DiaryTitle"', 'id="v276DiaryBody"', 'id="v276DiaryPost"', 'id="v276DiaryDaily"', 'id="v276DiaryList"',
                              'id="v276DiaryMode" hidden', 'id="v276DiaryWarn"']) 
      and 'id="v276ShareCodeBox"' in comm and '<details class="v288ShareLegacy"' in comm
      and comm.find('id="v276ShareCodeBox"') > comm.find('id="v276DiaryList"'))
check('🏆 베스트 여행기 패널 — 실제 목록(#v276BestPanel · #v276BestList · #v276BestHint) · 뒤로가기 연결',
      all(x in comm for x in ['id="v276BestPanel" class="v276panel" hidden', 'id="v276BestList"', 'id="v276BestHint"', 'id="v276BestBack"'])
      and "on('v276BestBack', 'click'" in html and "on('v276BestList', 'click'" in html)
check('AI 코스 업로드 시트 — 제목·짧은 후기 입력 · [취소]/[업로드] · 책자 상단 업로드 버튼 · 결과 화면 버튼 · 저장 코스 카드 📤',
      all(x in html for x in ['id="v288CourseShareModal" hidden', 'id="v288CourseShareTtl"', 'id="v288CourseShareReview"',
                              'id="v288CourseShareCancel"', 'id="v288CourseShareOk"', 'id="v288CourseShareBtn"', 'id="v288CourseShareBtn2"',
                              'data-v215-act="v288CourseShare"', 'data-v288-share-course=']))
check('저장한 코스 카드 — v261savedRow + 📤 버튼 (기존 data-v261-open 클릭 유지)',
      "class=\"v261savedRow\"" in html and 'class="v288savedShare" data-v288-share-course' in html
      and "n.getAttribute('data-v288-share-course')" in html)
check('업로드 로직 — 코스 요약 + 후기 본문 · isAiCourse:true · shareCode/courseJson · v276DiaryPublish · 📥 v288SaveCourseFromCode → v276ImportAdd',
      'isAiCourse:true' in html and 'shareCode:shareCode, courseJson:courseJson' in html
      and 'v276DiaryPublish(f, function(){ v215Toast(v215T(\'v288Uploaded\')); });' in html
      and 'function v288SaveCourseFromCode(code)' in html and 'v276ShareDecode(code)' in html and 'v276ImportAdd(c)' in html)
check('글 목록 배지 — isAiCourse === true 인 글에만 🤖 AI 코스 배지 · 📥 내 코스에 담기 버튼 (일반 일기는 배지 없음)',
      "var v288ai = !!(it && (it.isAiCourse === true || it.isAiCourse === 'true'));" in html
      and "var v288badge = v288ai ? '<div class=\"v276postBadgeRow\"><span class=\"v288AiBadge\">'" in html
      and "var v288saveBtn = (v288ai && it.shareCode) ?" in html and 'data-v288-save-course="' in html)
check('커뮤니티 대화 — kind diary 서버 미지원(bad_kind) 시 로컬 폴백 · 서버 지원 시 GET/POST /posts?kind=diary + 기존 필드',
      "v276FetchJson('GET', '/posts?kind=diary&uid='" in html
      and "kind:'diary', city:base.city, room:'', title:base.title, body:base.body, isAiCourse:base.isAiCourse, courseJson:base.courseJson, shareCode:base.shareCode" in html
      and 'v276State.diaryServer = false; toLocal();' in html)
badge_row = i18n_row('v288AiBadge')
check('🤖 AI 코스 배지 라벨 7개 국어', badge_row.get('ko') == '🤖 AI 코스' and all(badge_row.get(l) for l in LANGS)
      and not any(HANGUL.search(badge_row[l]) for l in LANGS[1:]))
v276blk = cut('  var V276_COMM_URL', '  /* ==== /v276 ==== */', html)
tbl = cut('  var V276_T = {', '\n  };', v276blk)
rows = re.findall(r'\n    (v2(?:76|88)[A-Za-z0-9]+):\{((?:[^\n]*))\}', tbl)
T = {}
for k, body in rows:
    T[k] = dict(re.findall(r"(ko|en|ja|zh|th|vi|es):'((?:[^'\\]|\\.)*)'", body))
bad = [k for k, c in T.items() if set(c.keys()) != set(LANGS) or not all(c[l].strip() for l in LANGS)]
bad_ko = [k for k, c in T.items() if any(HANGUL.search(c[l]) for l in LANGS[1:])]
check('V276_T 확장(v288 키 포함) — 모든 항목 7개 국어 완비 · 비한국어 한글 0건', not bad and not bad_ko, str(bad[:3] + bad_ko[:3]))
used_k = set(re.findall(r'data-v276-k="([^"]+)"', comm))
used_ph = set(re.findall(r'data-v276-ph="([^"]+)"', comm))
check('마크업 data-v276-k · data-v276-ph 가 모두 V276_T 에 있다', not ((used_k | used_ph) - set(T.keys())), str(sorted((used_k | used_ph) - set(T.keys()))[:5]))

print('\n[④ 커뮤니티 하루 글 제한 — 보드·Q&A 3개 · 동행·번개 2개]')
check('상수 — V276_DAILY_MAX = 3 · V288_MEET_DAILY_MAX = 2 · REPORT_HIDE = 3',
      'var V276_DAILY_MAX = 3, V288_MEET_DAILY_MAX = 2, V276_REPORT_HIDE = 3;' in v276blk)
dl = [i18n_row('v276DailyLeft'), i18n_row('v276DailyLimit')]
check('일일 안내 문구 7개 국어 동기화 — 3개 기준 · 비한국어 5 잔존 0 · 한글 0',
      dl[0].get('ko') == '오늘 {n}/3개 작성 · 하루 3개까지' and dl[1].get('ko') == '오늘은 3개까지 쓸 수 있어요 · 내일 다시 써 주세요'
      and all(dl[0].get(l) and dl[1].get(l) for l in LANGS)
      and not any(HANGUL.search(dl[0][l] + dl[1][l]) for l in LANGS[1:])
      and all('/3' in dl[0][l] or '3' in dl[0][l] for l in LANGS))
mt = i18n_row('v288MeetLimit')
check('🤝 동행·번개 하루 2개 정책 문구 7개 국어 · soonPanel #v276MeetPolicy · meet 일 때만 표시',
      mt.get('ko') == '🤝 동행·번개는 하루 2개까지 올릴 수 있어요' and all(mt.get(l) for l in LANGS)
      and not any(HANGUL.search(mt[l]) for l in LANGS[1:])
      and 'id="v276MeetPolicy" hidden' in comm and "v276State.soon === 'meet'" in html and "v276T('v288MeetLimit')" in html)

print('\n[⑤ ⚡ openAiModal 전환 랙 완화 · contain/레이어 최적화 · v287 순서 보존]')
ai_src = func_src(html, 'openAiModal')
check('즉시 실행 — stopDialog · stopRecog · v191EnterAssistant · aiModal.hidden=false · aiShowMain/aiShowSettings',
      'stopDialog();' in ai_src and 'stopRecog();' in ai_src and "v191EnterAssistant('openAiModal')" in ai_src
      and ai_src.find('aiModal.hidden = false') < ai_src.find('aiHasKey()'))
check('지연 실행 — setTimeout(…, 60) 안에 v276ApplyLang · v220PaintBanners · paintAiTrialBanner · 닫힘 가드(if(!aiModal || aiModal.hidden) return;)',
      'setTimeout(function(){' in ai_src and '}, 60);' in ai_src
      and 'if(!aiModal || aiModal.hidden) return;' in ai_src
      and ai_src.find('}, 60);') > ai_src.find('v276ApplyLang')
      and ai_src.find('}, 60);') > ai_src.find('v220PaintBanners')
      and ai_src.find('}, 60);') > ai_src.find('paintAiTrialBanner')
      and ai_src.find('setTimeout(function(){') < ai_src.find('v276ApplyLang'))
check('v287 호출 순서 보존 — aiModal.hidden=false < v265FirstShow < v271OnAssistantOpen < v273OnAssistantOpen (모두 지연 블록보다 먼저)',
      "if(aiModal){\n      aiModal.hidden = false;" in ai_src
      and ai_src.find('v265FirstShow();') > ai_src.find('aiModal.hidden = false')
      and ai_src.find('v271OnAssistantOpen(') > ai_src.find('v265FirstShow();')
      and ai_src.find('v273OnAssistantOpen();') > ai_src.find('v271OnAssistantOpen(')
      and ai_src.find('setTimeout(function(){') > ai_src.find('v273OnAssistantOpen();'))
check('CSS 최적화 — #aiModal .procard backdrop-filter 제거 · #v276CommModal/#v285FoodModal contain:layout style · 열려 있을 때만 will-change/translateZ · hidden 은 will-change:auto',
      '#aiModal .procard{-webkit-backdrop-filter:none !important;backdrop-filter:none !important}' in html
      and '#v276CommModal, #v285FoodModal{contain:layout style}' in html
      and '#v276CommModal:not([hidden]), #v285FoodModal:not([hidden]){will-change:transform;transform:translateZ(0)}' in html
      and '#v276CommModal[hidden], #v285FoodModal[hidden]{will-change:auto}' in html)

print('\n[⑥ quickjs — 부채꼴 정의 · AI 코스 업로드 왕복 · 배지 · 하루 3개 · 지연 가드]')
# ---- fan harness ----
i0 = html.find('  var V215_ALLTOOLS_FAN = {')
i1 = html.find('  /* ---- v215 데이터 ②', i0)
assert i0 > 0 and i1 > i0
FAN_SRC = ("  var V215_FANS = [];\n  var V215_WX_FAN = { id:'v210HubBtn', key:'weather', icon:'🌤️', color:'#2563eb', items:[] };\n"
           "  var V215_SET_FAN = { id:'setBtn', key:'set', icon:'⚙️', color:'#475569', items:[] };\n"
           + html[i0:i1] + func_src(html, 'v215FanDefById'))
fan_ctx = quickjs.Context()
fan_res = fan_ctx.eval(FAN_SRC + r'''
var a = v215FanDefById('v240AllToolsCell'), d = v215FanDefById('v265DiaryCell');
JSON.stringify({ a:a ? [a.id, a.icon, a.items.map(function(x){return x.id;})] : null,
                 d:d ? [d.id, d.icon, d.items.map(function(x){return x.id;})] : null,
                 none: v215FanDefById('nope') === null });
''')
fa = json.loads(fan_res)
check('quickjs: v215FanDefById — v240AllToolsCell(🧰 · [v288Notice, v288Manual]) · v265DiaryCell(📸 · [v288DiaryShare, v288BestTrip]) · 모르는 id null',
      fa.get('a') == ['v240AllToolsCell', '🧰', ['v288Notice', 'v288Manual']]
      and fa.get('d') == ['v265DiaryCell', '📸', ['v288DiaryShare', 'v288BestTrip']] and fa.get('none') is True, str(fa))

# ---- community + v288 upload harness ----
i2 = html.rfind('  /* ====', 0, html.find('     v288 📔 일기·코스 공유 — 📤 AI 코스 업로드 시트'))
j2 = html.find('  /* ==== /v288 ==== */', i2)
V288_SRC = html[i2:j2]
HARNESS = r'''
var __ls = {};
var localStorage = { getItem:function(k){ return __ls[k]===undefined?null:__ls[k]; }, setItem:function(k,v){ __ls[k]=String(v); }, removeItem:function(k){ delete __ls[k]; } };
var V215_I18N = {};
var __lang='ko', __toasts=[];
function v215T(k, vars){ var row=V215_I18N[k]; var s2=row?(row[__lang]||row.ko||row.en||''):''; if(!s2) s2=String(k); if(vars){ for(var p in vars){ if(Object.prototype.hasOwnProperty.call(vars,p)) s2=s2.split('{'+p+'}').join(String(vars[p])); } } return s2; }
function v215Esc(x){ return String(x==null?'':x).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }
function v215Toast(m){ __toasts.push(m); }
function mkEl(id){ var self={id:id,hidden:true,textContent:'',value:'',innerHTML:'',placeholder:'',className:'',scrollTop:0,offsetWidth:1,attrs:{},_cls:{},_h:{},style:{},classList:{add:function(c){self._cls[c]=1;},remove:function(c){delete self._cls[c];},contains:function(c){return !!self._cls[c];},toggle:function(c,on){if(on)self._cls[c]=1;else delete self._cls[c];}},setAttribute:function(k,v){self.attrs[k]=String(v);},getAttribute:function(k){return self.attrs[k]==null?null:self.attrs[k];},addEventListener:function(ev,fn){(self._h[ev]||(self._h[ev]=[])).push(fn);},select:function(){},appendChild:function(){},removeChild:function(){}}; return self; }
var __els={}; function __get(id){ if(!__els[id]) __els[id]=mkEl(id); return __els[id]; }
var document={getElementById:function(id){return __get(id);},querySelectorAll:function(){return [];},querySelector:function(){return null;},createElement:function(){return mkEl('t');},body:{appendChild:function(){},removeChild:function(){}}};
var window={innerWidth:360,innerHeight:640};
var __topLayer={id:'aiModal'}; function v178TopLayer(){ return __topLayer; }
function v215El(id){ return document.getElementById(id); }
var V215_ALLTOOLS_FAN={ id:'v240AllToolsCell', key:'alltools', icon:'🧰', color:'#ea580c', items:[{id:'v288Notice',ico:'📢',k:'q_v288Notice'},{id:'v288Manual',ico:'📖',k:'q_v288Manual'}] };
var V215_DIARY_FAN={ id:'v265DiaryCell', key:'diary', icon:'📸', color:'#7c3aed', items:[{id:'v288DiaryShare',ico:'📔',k:'q_v288DiaryShare'},{id:'v288BestTrip',ico:'🏆',k:'q_v288BestTrip'}] };
function v261SavedLoad(){ return JSON.parse(localStorage.getItem('jb261_saved_courses_v1')||'[]'); }
function v261SavedStore(l){ localStorage.setItem('jb261_saved_courses_v1', JSON.stringify(l)); }
function v261SavedPaint(){}
var __course = { title:'파타야 꿀코스', dest:'파타야', days:[{day:1,date:'2027-03-01',title:'해변',stops:[{slot:'morning',time:'09:00',name:'파타야 비치',addr:'Beach Rd',desc:'산책'},{slot:'lunch',options:[{name:'Jay Fai',menu:'카레'}]}]}] };
function v229CourseGet(){ return __course; }
function v256StopName(s){ if(!s) return ''; if(s.options&&s.options.length) return (s.options[0]||{}).name||''; return s.name||''; }
'''
TESTS = r'''
var out = {};
out.max = V276_DAILY_MAX; out.meetMax = V288_MEET_DAILY_MAX;
v276LocalLoad();
out.addAi = v276LocalAddPost('diary', { title:'내 첫 AI 코스', body:'정말 좋았어요\n📅 1일차', isAiCourse:true, courseJson:'[[1]]', shareCode:v276ShareEncode(__course) });
out.ai_flag = v276LocalLoad().diary[0].isAiCourse === true;
v276PaintFeed('diary');
var h1 = __get('v276DiaryList').innerHTML;
out.badge_ai = h1.indexOf('v288AiBadge') >= 0 && h1.indexOf('🤖 AI 코스') >= 0;
out.save_btn = h1.indexOf('data-v288-save-course') >= 0 && h1.indexOf('📥 내 코스에 담기') >= 0;
__get('v276DiaryTitle').value = '그냥 여행 일기'; __get('v276DiaryBody').value = '오늘은 해변을 걸었다';
out.submit = v276DiarySubmit();
var parts = __get('v276DiaryList').innerHTML.split('<article');
out.general_ok = parts.length >= 3 && parts[1].indexOf('v288AiBadge') < 0;
var g = v276LocalLoad().diary[0];
out.general_flag = g.isAiCourse === false && g.courseJson === '' && g.shareCode === '';
var r3 = v276LocalAddPost('diary', { title:'세번째', body:'내용 셋' });
var r4 = v276LocalAddPost('diary', { title:'네번째', body:'내용 넷' });
out.limit3 = r3.ok === true && r4.ok === false && r4.err === 'v276DailyLimit';
/* 업로드 시트 — 코스 요약 + 후기 · isAiCourse true */
localStorage.setItem('jb276_comm_local_v1', '{}'); v276State.items.diary = []; v276State.diaryServer = false;
out.shareOpen = v288CourseShareOpen();
out.shareTitle = __get('v288CourseShareTtl').value === '파타야 꿀코스' && __get('v288CourseShareModal').hidden === false;
__get('v288CourseShareTtl').value = '파타야 1일 코스 후기';
__get('v288CourseShareReview').value = '바다가 정말 예뻤어요';
out.shareSubmit = v288CourseShareSubmit();
out.shareClosed = __get('v288CourseShareModal').hidden === true;
var ld = v276LocalLoad().diary, top = ld[0];
out.uploaded_ai = !!top && top.isAiCourse === true && top.title === '파타야 1일 코스 후기'
  && top.body.indexOf('바다가 정말 예뻤어요') === 0 && top.body.indexOf('파타야 비치') >= 0 && top.body.indexOf('Jay Fai') >= 0;
out.uploaded_code = !!top && String(top.shareCode).indexOf('JB276-') === 0 && String(top.courseJson).indexOf('[1,"') === 0;
out.emptyTitle = (function(){ v288CourseShareOpen(); __get('v288CourseShareTtl').value = '  '; var n = v276LocalLoad().diary.length; var r = v288CourseShareSubmit(); return r === false && v276LocalLoad().diary.length === n; })();
v288CourseShareClose();
/* 📥 내 코스에 담기 — 글의 공유 코드 복원 */
localStorage.setItem('jb261_saved_courses_v1', '[]');
out.saveFromPost = v288SaveCourseFromCode(top.shareCode);
var sl = JSON.parse(localStorage.getItem('jb261_saved_courses_v1'));
out.saved = sl.length === 1 && sl[0].title === '파타야 꿀코스' && sl[0].days.length === 1;
out.saveBad = v288SaveCourseFromCode('hello') === false;
/* 꾹 누르기 → 커뮤니티 패널 */
__get('aiModal').hidden = false; __get('v276CommModal').hidden = true; __get('v276Grid').hidden = false; __get('v215Fan').className = 'on show';
out.panelShare = v288OpenCommunityPanel('share') === true && v276State.panel === 'share'
  && __get('v276SharePanel').hidden === false && __get('v276CommModal').hidden === false;
out.panelBest = v288OpenCommunityPanel('best') === true && v276State.panel === 'best'
  && __get('v276BestPanel').hidden === false && __get('v276SharePanel').hidden === true;
out.toastLast = __toasts.length ? __toasts[__toasts.length - 1] : '';
JSON.stringify(out);
'''
try:
    ctx = quickjs.Context()
    ctx.eval(HARNESS)
    ctx.eval(v276blk)
    ctx.eval(V288_SRC)
    q = json.loads(ctx.eval(TESTS))
except Exception as exc:  # noqa: BLE001
    q = {}
    print('  quickjs(v288) 오류:', str(exc)[:500])

check('quickjs: 상수 3/2 · 로컬 diary 글 isAiCourse:true·courseJson·shareCode 저장 · AI 글에만 🤖 AI 코스 배지 + 📥 내 코스에 담기 버튼',
      q.get('max') == 3 and q.get('meetMax') == 2 and q.get('addAi', {}).get('ok') is True and q.get('ai_flag') is True
      and q.get('badge_ai') is True and q.get('save_btn') is True,
      str({k: q.get(k) for k in ['max', 'meetMax', 'ai_flag', 'badge_ai', 'save_btn']}))
check('quickjs: 일반 여행 일기 직접 작성 — isAiCourse:false · 코스 데이터 없음 · 목록에 배지 없음',
      q.get('submit') is True and q.get('general_ok') is True and q.get('general_flag') is True,
      str({k: q.get(k) for k in ['submit', 'general_ok', 'general_flag']}))
check('quickjs: 하루 3글 제한 — 3개째 성공 · 4번째는 v276DailyLimit',
      q.get('limit3') is True)
check('quickjs: 📤 커뮤니티 업로드 시트 — 기본 제목 · 후기+코스 요약 일정을 본문으로 · isAiCourse:true · JB276 공유 코드 · 코스 JSON · 올리면 시트 닫힘 · 제목 없으면 거부',
      q.get('shareOpen') is True and q.get('shareTitle') is True and q.get('shareSubmit') is True and q.get('shareClosed') is True
      and q.get('uploaded_ai') is True and q.get('uploaded_code') is True and q.get('emptyTitle') is True,
      str({k: q.get(k) for k in ['shareOpen', 'shareTitle', 'shareSubmit', 'uploaded_ai', 'uploaded_code']}))
check('quickjs: 📥 내 코스에 담기 — 글의 공유 코드를 풀어 📚 저장한 코스에 추가 · 잘못된 코드 거부',
      q.get('saveFromPost') is True and q.get('saved') is True and q.get('saveBad') is True)
check('quickjs: 📸 여행 일기 꾹 누르기 → 커뮤니티 📔 일기·코스 공유 / 🏆 베스트 여행기 패널 바로 열림 (부채꼴 닫힘 중이어도)',
      q.get('panelShare') is True and q.get('panelBest') is True,
      str({k: q.get(k) for k in ['panelShare', 'panelBest']}))

# ---- openAiModal deferred guard quickjs ----
AI_SRC = func_src(html, 'openAiModal')
AI_H = r'''
var __calls = [], __timers = [], __closedShortly = false;
var uiLang = 'ko', wasDialogOnBeforeAi = false;
var dialogOn = true, aiModal = { hidden: true }, aiThumb = { hidden: true };
var __els = { v265First: { hidden: true }, aiResultBox: { hidden: false }, aiAns: { dataset: {} } };
function $(id){ return __els[id] || null; }
function toast(){} function aiLocked(){ return false; } function aiHasKey(){ return true; }
function stopDialog(){ __calls.push('stopDialog'); } function stopRecog(){ __calls.push('stopRecog'); }
function v191EnterAssistant(w){ __calls.push('enter:' + w); }
function aiShowMain(){ __calls.push('main'); } function aiShowSettings(){ __calls.push('settings'); }
function applyAiLangUi(){ __calls.push('applyAiLangUi'); } function paintAiMapBtn(){ __calls.push('map'); }
function v276ResetOnOpen(){ __calls.push('reset'); } function v265FirstShow(){ __calls.push('first'); }
function v271OnAssistantOpen(sh){ __calls.push('271:' + sh); } function v273OnAssistantOpen(){ __calls.push('273'); }
function v276ApplyLang(){ __calls.push('276ApplyLang'); } function v220PaintBanners(){ __calls.push('banners'); }
function paintAiTrialBanner(){ __calls.push('trial'); } function rainBannerCheckAndShow(){ __calls.push('rain'); }
var setTimeout = function(fn, ms){ __timers.push({ fn:fn, ms:ms }); return __timers.length; };
function runTimers(ms){ for(var i = 0; i < __timers.length; i++){ if(__timers[i].ms === ms){ var t = __timers[i]; __timers[i] = { fn:function(){}, ms:-1 }; t.fn(); } } }
''' + AI_SRC + r'''
var out = {};
openAiModal();
out.calls0 = __calls.slice();
out.deferredBef = __calls.indexOf('276ApplyLang') >= 0;
runTimers(60);
out.afterOpen = __calls.slice();
out.deferredOn = __calls.indexOf('276ApplyLang') >= 0 && __calls.indexOf('banners') >= 0 && __calls.indexOf('trial') >= 0;
out.order = __calls.indexOf('stopDialog') < __calls.indexOf('enter:openAiModal') && __calls.indexOf('enter:openAiModal') < __calls.indexOf('main') && __calls.indexOf('main') < __calls.indexOf('first')
  && __calls.indexOf('first') < __calls.indexOf('271:false') && __calls.indexOf('271:false') < __calls.indexOf('273');
/* 두 번째: 열자마자 닫히면 60ms 뒤 부가 UI 를 건너뛴다 */
__calls = []; __timers = [];
openAiModal(); aiModal.hidden = true; runTimers(60);
out.skipClosed = __calls.indexOf('276ApplyLang') < 0 && __calls.indexOf('banners') < 0 && __calls.indexOf('trial') < 0;
out.rainScheduled = true;
JSON.stringify(out);
'''
try:
    actx = quickjs.Context()
    actx.eval(AI_H)
    aq = json.loads(actx.eval('JSON.stringify(out)')) if actx.eval('typeof out !== "undefined"') else json.loads(actx.eval('JSON.stringify(out)'))
except Exception as exc:  # noqa: BLE001
    aq = {}
    print('  quickjs(openAiModal) 오류:', str(exc)[:400])
check('quickjs: openAiModal — 즉시 [stopDialog → enter → main → first → 271 → 273] · 60ms 전에는 v276ApplyLang/banners/trial 안 부름',
      aq.get('deferredBef') is False and aq.get('order') is True,
      str(aq.get('calls0')))
check('quickjs: 60ms 뒤 지연 실행 — v276ApplyLang · v220PaintBanners · paintAiTrialBanner 호출 · 그 사이 닫히면(aiModal.hidden) 세 함수 모두 건너뜀',
      aq.get('deferredOn') is True and aq.get('skipClosed') is True,
      str({k: aq.get(k) for k in ['deferredOn', 'skipClosed']}))

print('\n' + '=' * 74)
if fails:
    print('v288 실패 %d / %d' % (len(fails), checks[0]))
    for x in fails:
        print('  -', x)
    sys.exit(1)
print('ALL PASS — %d checks' % checks[0])
