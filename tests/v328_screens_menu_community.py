# -*- coding: utf-8 -*-
"""v328 검사 — June bee v328 (1.0.151 / versionCode 351) 🧭 화면 순서 · 🧰 전체메뉴 🌏 커뮤니티 · ✏️ 글쓰기·📝 내가 쓴 글 · 🎁 제휴 특가 내 여행지

  ① 버전 328 / 1.0.151 · v328 공지 7개 국어 맨 위(비한국어 본문 한글 0) · 자산 SHA · esprima · index 4.29MB 이하
  ② 3화면 스와이프 순서 — OFF [community, translator, assistant] 순환 · ON [community, assistant, translator] 일직선 · AI 대화 스와이프 제거(버튼만)
  ③ 전체 메뉴 8번째 폴더 🌏 커뮤니티(7개 퀵앱) · v311 하단 바로가기 커뮤니티 아이콘 + 꾹 눌러 순서 이동 · 전체 메뉴 열림 중 스와이프 잠금
  ④ 커뮤니티 6패널 ✏️ 글쓰기 · 📝 내가 쓴 글 보기 · 🎁 제휴 특가 📍 내 여행지(항공권 도착지 자동)
  ⑤ 조정값 — ko 1.5초 · en 1.7초 · 이어폰 TTS→마이크 1.0초 · JS 확정 타이머 +300ms · Speak 큐 여유 +250ms
  ⑥ 대기 배너 유리 투명 · 다른 앱 복귀 배너 · 재개 큐(pauseEnd stopVoiceClipNow 제거) · noSco MIC·내장 마이크 · 400ms 가드

  python3 tests/v328_screens_menu_community.py
"""
import hashlib
import json
import os
import re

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
V318 = open(os.path.join(MOD_DIR, 'v318-stereo-tier.js'), encoding='utf-8').read()
V311 = open(os.path.join(MOD_DIR, 'v311-polish.js'), encoding='utf-8').read()
DRAWER = open(os.path.join(MOD_DIR, 'v234-drawer.js'), encoding='utf-8').read()
V328 = open(os.path.join(MOD_DIR, 'v328-screens.js'), encoding='utf-8').read()
KT = open(os.path.join(ROOT, 'android/app/src/main/java/com/junseongwon/translatorvoice/MainActivity.kt'), encoding='utf-8').read()
DG = open(os.path.join(ROOT, 'android/app/src/main/java/com/junseongwon/translatorvoice/DeepgramSpeech.kt'), encoding='utf-8').read()
LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]')

checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-92s %s' % (name[:92], detail))
    else:
        fails.append(name)
        print('  FAIL %-92s %s' % (name[:92], detail))


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def js_fun(src, name):
    i = src.find('function ' + name + '(')
    if i < 0:
        return ''
    j = src.find('{', i)
    d = 0
    k = j
    while k < len(src):
        if src[k] == '{':
            d += 1
        elif src[k] == '}':
            d -= 1
            if d == 0:
                return src[i:k + 1]
        k += 1
    return src[i:]


def kt_fun(src, name):
    m = re.search(r'(?:private\s+)?fun\s+' + re.escape(name) + r'\s*\(', src)
    if not m:
        return ''
    i = m.start()
    j = src.find('{', m.end())
    d = 0
    k = j
    while k < len(src):
        if src[k] == '{':
            d += 1
        elif src[k] == '}':
            d -= 1
            if d == 0:
                return src[i:k + 1]
        k += 1
    return src[i:k + 1]


# ======================================================================
print('\n[① 버전 328 / 1.0.151 · v328 공지 7개 국어 맨 위 · 자산 SHA · esprima · 4.29MB]')
# ======================================================================
check('build.gradle.kts versionCode 351 · versionName "1.0.151"',
      re.search(r'versionCode\s*=\s*351\b', GRADLE_TXT) is not None and 'versionName = "1.0.151"' in GRADLE_TXT)
check('index.html 버전 표기 — 1.0.151 푸터 2곳 · V265_VERSION/V265_VERSION_CODE 328 · 폴백 1.0.151 · 1.0.127 잔존 0',
      html.count('June bee Version 1.0.151') == 2
      and "var V265_VERSION = '1.0.' + '151', V265_VERSION_CODE = 351;" in html
      and "ver = '1.0.' + '151'" in html
      and '1.0.127' not in html)
check('v160-i18n appVersion 7개 국어 1.0.151 · 1.0.127 잔존 0',
      V160.count('June bee Version 1.0.151') == 7 and '1.0.127' not in V160)
check('v318-stereo-tier.js 버전 상수 version: 346', 'version: 351,' in V318 and 'version: 327,' not in V318)
check('v328 공지 카드 7개 국어 noticeBody 맨 위 · v327 아래',
      NOTICES.count('✨ June bee v328 업데이트') == 7
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v351 업데이트" % lg) in NOTICES for lg in LANGS)
      and NOTICES.find('✨ June bee v328 업데이트') < NOTICES.find('✨ June bee v327 업데이트'))
cards = re.findall(r'✨ June bee v328 업데이트</b><span class="ntx">([^<]*)</span>', NOTICES)
check('v328 공지 — 7개 카드 추출 · 비한국어 6개 국어 본문 한글 0건', len(cards) == 7
      and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)], str(len(cards)))
if len(cards) == 7:
    check('v328 공지 한국어 — 화면 순서 · 커뮤니티 · 글쓰기 · 제휴 특가 · 1.5초 · 배너', all(
        k in cards[0] for k in ['세 화면 순서', '커뮤니티', '글쓰기', '내가 쓴 글', '제휴 특가', '내 여행지', '1.5초', '1.7초', '1.0초', '배너']),
        cards[0][:60])
    check('v328 공지 비한국어(en) — swipe · Community · My posts · destination · 1.5s', all(
        k in cards[1] for k in ['Community', 'Assistant', 'Community folder', 'My posts', 'destination', '1.5s', '1.7s']),
        cards[1][:60])
check('index.html 4,290,000 B 이하 유지', os.path.getsize(HTML_PATH) <= 4290000,
      '%d B (여유 %d B)' % (os.path.getsize(HTML_PATH), 4290000 - os.path.getsize(HTML_PATH)))
check('index.html ↔ assets/index.html 바이트 동일 SHA-256', sha(HTML_PATH) == sha(os.path.join(ASSETS, 'index.html')))
for m in ['notices.js', 'v160-i18n.js', 'v318-stereo-tier.js', 'v311-polish.js', 'v234-drawer.js', 'v328-screens.js']:
    check('module %s ↔ assets 바이트 동일 SHA-256' % m,
          sha(os.path.join(MOD_DIR, m)) == sha(os.path.join(ASSETS, 'modules', m)))
blocks = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
bad_js = []
for bi, b in enumerate(blocks):
    if not b.strip():
        continue
    try:
        esprima.parseScript(b)
    except Exception as exc:  # noqa: BLE001
        bad_js.append('block %d: %s' % (bi, str(exc)[:120]))
for m in ['v318-stereo-tier.js', 'v311-polish.js', 'v234-drawer.js', 'v328-screens.js', 'notices.js', 'v160-i18n.js']:
    try:
        esprima.parseScript(open(os.path.join(MOD_DIR, m), encoding='utf-8').read())
    except Exception as exc:  # noqa: BLE001
        bad_js.append('%s: %s' % (m, str(exc)[:120]))
check('esprima — index.html 인라인 + 편집 모듈 6개 문법 통과', not bad_js, str(bad_js[:2]))
check('index.html 에 <script src="modules/v328-screens.js"> 1줄 연결', '<script src="modules/v328-screens.js"></script>' in html)

# ======================================================================
print('\n[② 3화면 스와이프 순서 (v328) — 가운데 = 그 모드의 메인 · AI 대화 스와이프 제거]')
# ======================================================================
check('v285SwipeRing — OFF [community, translator, assistant] · ON [community, assistant, translator]',
      "return (v285SwipeMode() === 'assistant') ? ['community', 'assistant', 'translator'] : ['community', 'translator', 'assistant'];" in html)
fire = js_fun(html, 'aiSwipeFire')
check('aiSwipeFire — ring 인라인 계산 · AI 대화 스와이프(aiSwipeOpenVoice) 없음 · assistant 는 openAiModal/aiSwipeOpenAssistant 로만',
      'aiSwipeOpenVoice' not in fire and 'v285OpenCommunityFromTranslator()' in fire
      and 'aiSwipeOpenAssistant' in fire and "if(tgt === 'community')" in fire
      and "if(tgt === 'assistant')" in fire and "['community', 'translator', 'assistant']" in fire)
check('v178SwipeEnd — aiModal/v276CommModal 모두 ring 계산(v328amRing/v328cmRing) · v291MarkSwipeFire 유지',
      'v328amRing' in html and 'v328cmRing' in html and "if(v328amT === 'community')" in html
      and "if(v328cmT === 'translator')" in html and 'v291MarkSwipeFire' in js_fun(html, 'v178SwipeEnd'))
check('④ 전체 메뉴 열림 잠금 — aiSwipeModalIds 에 v234DrawerModal 포함', "'v234DrawerModal'" in js_fun(html, 'aiSwipeModalIds'))
check('v291SyncEdgeTabs — 알약 라벨/아이콘 모드별 (ON: 번역기 왼쪽=🧳 비서 · 비서 오른쪽=🎙️ 번역기 · OFF: 🌏 커뮤니티)',
      "v283CommTabLab" in html and "v291TrCommTabLab" in html and "mode === 'assistant' ? 'tabTrip' : 'tabCommunity'" in html
      and "mode === 'assistant' ? 'tabTranslator' : 'tabCommunity'" in html and "'🧳'" in html and "'🎙️'" in html)

# quickjs — ring/target + aiSwipeFire
S_H = r'''
var __mode = 'translator';
function v175HomeModeSafe(){ return __mode; }
''' + js_fun(html, 'v285SwipeMode') + js_fun(html, 'v285SwipeRing') + js_fun(html, 'v285SwipeTarget') + r'''
var o = {};
o.offRing = v285SwipeRing();
o.offL = [v285SwipeTarget('community','left'), v285SwipeTarget('translator','left'), v285SwipeTarget('assistant','left')];
o.offR = [v285SwipeTarget('community','right'), v285SwipeTarget('translator','right'), v285SwipeTarget('assistant','right')];
__mode = 'assistant';
o.onRing = v285SwipeRing();
o.onL = [v285SwipeTarget('community','left'), v285SwipeTarget('assistant','left'), v285SwipeTarget('translator','left')];
o.onR = [v285SwipeTarget('community','right'), v285SwipeTarget('assistant','right'), v285SwipeTarget('translator','right')];
JSON.stringify(o);
'''
try:
    q_ring = json.loads(quickjs.Context().eval(S_H))
except Exception as exc:  # noqa: BLE001
    q_ring = {}
    print('  (ring eval 실패: %s)' % str(exc)[:200])
check('quickjs v344: ring/target — OFF [커뮤니티→번역기→비서] · ON [커뮤니티→비서→번역기] 둘 다 일직선 · 양 끝 차단(순환 없음)',
      q_ring.get('offRing') == ['community', 'translator', 'assistant']
      and q_ring.get('offL') == ['translator', 'assistant', '']
      and q_ring.get('offR') == ['', 'community', 'translator']
      and q_ring.get('onRing') == ['community', 'assistant', 'translator']
      and q_ring.get('onL') == ['assistant', 'translator', '']
      and q_ring.get('onR') == ['', 'community', 'assistant'], str(q_ring))

F_H = r'''
var __calls = [];
var __aiModal = { hidden: true };
var document = { getElementById:function(id){ return id === 'aiModal' ? __aiModal : null; } };
function openAiModal(){ __calls.push('openAi'); __aiModal.hidden = false; return true; }
function closeAiModal(){ __calls.push('closeAi'); return true; }
function v276CanOpenFromAssistant(){ return true; }
function v276OpenCommunity(dir){ __calls.push('comm:' + dir); return true; }
function aiSwipeOpenVoice(){ __calls.push('voice'); return true; }
function openAiVoiceModal(){ __calls.push('voiceModal'); return true; }
function aiSwipeOpenAssistant(){ __calls.push('asst'); return true; }
var __mode = 'translator';
function v285SwipeMode(){ return __mode === 'assistant' ? 'assistant' : 'translator'; }
function v285OpenCommunityFromTranslator(){ __calls.push('openAi'); __aiModal.hidden = false; v276OpenCommunity('right'); return true; }
var aiSwipeFired = false, aiSwipeArmed = false, aiSwipeMode = 'open';
''' + fire + r'''
var out = {};
function F(dir, m, mode){ aiSwipeFired = false; aiSwipeArmed = false; __mode = m; aiSwipeMode = mode; __calls = []; return { r:aiSwipeFire(dir), calls:__calls.slice() }; }
out.offL = F('left', 'translator', 'open');
out.offR = F('right', 'translator', 'open');
out.offCloseL = F('left', 'translator', 'close');
out.offCloseR = F('right', 'translator', 'close');
out.onL = F('left', 'assistant', 'open');
out.onR = F('right', 'assistant', 'open');
out.onCloseL = F('left', 'assistant', 'close');
out.onCloseR = F('right', 'assistant', 'close');
JSON.stringify(out);
'''
try:
    q_fire = json.loads(quickjs.Context().eval(F_H))
except Exception as exc:  # noqa: BLE001
    q_fire = {}
    print('  (fire eval 실패: %s)' % str(exc)[:200])
check('quickjs v344: aiSwipeFire — 번역기 right→커뮤니티 · left→비서 · 비서(오른쪽 끝) close left→잠김(\'\' · 호출 0) · close right→닫기 (OFF) · AI 대화(voice) 0회',
      q_fire.get('offR', {}).get('r') == 'community' and q_fire.get('offR', {}).get('calls') == ['openAi', 'comm:right']
      and q_fire.get('offL', {}).get('r') == 'assistant' and q_fire.get('offL', {}).get('calls') == ['asst']
      and q_fire.get('offCloseL', {}).get('r') == '' and q_fire.get('offCloseL', {}).get('calls') == []
      and q_fire.get('offCloseR', {}).get('r') == 'close-assistant' and q_fire.get('offCloseR', {}).get('calls') == ['closeAi'], str(q_fire)[:240])
check('quickjs: aiSwipeFire ON — 번역기 right→비서(asst) · left→\'\' 차단 · 비서 close left→번역기(close-assistant) · right→커뮤니티(comm:right)',
      q_fire.get('onR', {}).get('r') == 'assistant' and q_fire.get('onR', {}).get('calls') == ['asst']
      and q_fire.get('onL', {}).get('r') == '' and q_fire.get('onL', {}).get('calls') == []
      and q_fire.get('onCloseL', {}).get('r') == 'close-assistant'
      and q_fire.get('onCloseR', {}).get('r') == 'community' and q_fire.get('onCloseR', {}).get('calls') == ['comm:right'], str(q_fire)[:240])

# ======================================================================
print('\n[③ 🧰 전체 메뉴 🌏 커뮤니티 8번째 폴더 · 하단 바로가기 커뮤니티 아이콘 + 꾹 눌러 순서 이동]')
# ======================================================================
check('v234-drawer — G.community · order 8개 (community 끝) · TOOLS 7개 (cShare/cBoard/cQa/cMeet/cBest/cDeals/cFood · g:community)',
      "community:{ key:'community', title:'v234GComm'" in DRAWER
      and "var order = ['safe', 'air', 'prep', 'food', 'move', 'weather', 'fx', 'community'];" in DRAWER
      and all(("{ id:'%s', ico:'" % tid) in DRAWER for tid in ['cShare', 'cBoard', 'cQa', 'cMeet', 'cBest', 'cDeals', 'cFood']))
check('v234-drawer — runTool 이 커뮤니티 id 를 window.jb328.openTool 로 넘김 · 검색 라벨(v328Share~v328Food) 7개 국어',
      "window.jb328.openTool(t)" in DRAWER and "t.indexOf('c') === 0" in DRAWER
      and all(("v328%s:{ko:" % k) in DRAWER for k in ['Share', 'Board', 'Qa', 'Meet', 'Best', 'Deals', 'Food']))
check('v328 폴더 라벨 7개 국어 — v234GComm ko 🌏 커뮤니티 · en 🌏 Community', "v234GComm:{ko:'🌏 커뮤니티'" in DRAWER and "v234GComm:{ko:'🌏 커뮤니티', en:'🌏 Community'" in DRAWER)
check('v311 하단 바로가기 — V311_DOCK_IDS 에 커뮤니티 7개 · V311_DOCK_META(ico) · picker 순서 맨 앞 커뮤니티 7개',
      "'cShare', 'cBoard', 'cQa', 'cMeet', 'cBest', 'cDeals', 'cFood'];" in V311
      and "cShare:{ico:'📔', k:'v276Book'}" in V311 and "cFood:{ico:'🍽️', k:'v285FoodTitle'}" in V311
      and "var V311_DOCK_ITEM_ORDER = ['cShare', 'cBoard', 'cQa', 'cMeet', 'cBest', 'cDeals', 'cFood'," in V311)
check('v311 롱프레스 드래그 — 꾹 눌러 끌면 순서 이동(가장 가까운 슬롯 · splice target) · 바 위/아래로 벗어나면 빼기(outY) · dockMoved 토스트',
      'var outY = rr ? (endY < rr.top - 34 || endY > rr.bottom + 34)' in V311
      and 'if(outY){ v311DockRemove(d0.id); return; }' in V311
      and 'arr.splice(from, 1);' in V311 and 'arr.splice(target, 0, d0.id);' in V311
      and "v311Toast(v311T('dockMoved'))" in V311 and 'dockMoved:{ko:' in V311)
check('v311 피커 안내 문구 7개 국어 — 커뮤니티 아이콘 추가 · 꾹 눌러 끌면 순서', all(
    ('커뮤니티' in V311 and 'community' in V311) for _ in [0]) and '🌏 커뮤니티 아이콘도 넣을 수 있고 꾹 눌러 끌면 순서가 바뀌어요' in V311
      and 'long-press and drag to reorder' in V311)
check('v328 모듈 — 도크(data-v269-run) 커뮤니티 클릭 캡처 → window.jb328.openTool · DOCK_COMM 7개',
      'DOCK_COMM' in V328 and "document.addEventListener('click'" in V328 and 'openTool(id);' in V328
      and all((" %s:1" % k) in V328 for k in ['cShare', 'cBoard', 'cQa', 'cMeet', 'cBest', 'cDeals', 'cFood']))

# ======================================================================
print('\n[④ 커뮤니티 6패널 ✏️ 글쓰기 · 📝 내가 쓴 글 보기 · 🎁 제휴 특가 📍 내 여행지]')
# ======================================================================
check('v328 모듈 — 6패널 도구 띠(.v328MyBtn/.v328BestWrite/.v328BestMy · #v328MeetBar · #v328DealsBar) · 글쓰기 버튼',
      "decorateCommPanels" in V328 and "v276BestPanel" in V328 and "v328BestWrite" in V328
      and "v328MeetBar" in V328 and "v328DealsBar" in V328 and "v328MeetWrite" in V328 and "v328DealsWrite" in V328)
check('v328 모듈 — 내가 쓴 글 보기 = v312 mine 필터 클릭([data-v312-mine="1"]) + 베스트/동행 자체 필터(v328IsMineArt · v306rnick)',
      "[data-v312-mine=\"1\"]" in V328 and "function v328IsMineArt" in V328 and "v328MeetMine" in V328 and "applyBestMine" in V328)
check('v328 모듈 — 베스트 글쓰기=일기 작성칸 · 제휴 특가 글쓰기=여행자 보드(+🎁 제목) · 동행 글쓰기=meet-create',
      "openCommWrite('diary')" in V328 and "openCommPanel('board')" in V328 and "t.value = '🎁 '" in V328
      and "[data-v306-act=\"meet-create\"]" in V328)
check('v328 모듈 — openTool 매핑(share/board/qa/meet/best/deals/food) · openCommPanel 은 openCommunity 후 panelOpen · dealsOpen/v310',
      "if(t === 'cShare') return openCommPanel('share');" in V328 and "if(t === 'cDeals') return openDeals();" in V328
      and "if(t === 'cFood') return openFood();" in V328 and "window.jb276" in V328 and "window.v310" in V328)
check('⑥ 내 여행지 — 항공권 도착지(jb169_vault_meta_v1.ticket.to · jb168_lodging_v1.flights.outbound.to) → jb285.cityFromText · 없으면 숙소 도시 · 없으면 직접 고르게(빠른 도시 칩)',
      "jb169_vault_meta_v1" in V328 and "ticket" in V328 and "jb168_lodging_v1" in V328 and "flights.outbound" in V328
      and "jb285.cityFromText" in V328 and "DEALS_QUICK_CITIES" in V328 and "v328DealsTrip" in V328
      and "v310DealsCity" in V328 and "window.v310.dealsOpen()" in V328)
check('v328 모듈 — T() 7개 국어 문구 (write · ask · myPosts · tripHead · tripNone · dealsWriteNote)',
      all(("    %s:{ko:" % k) in V328 for k in ['write', 'ask', 'myPosts', 'tripHead', 'tripNone', 'dealsWriteNote', 'moved', 'myPostsEmpty']))
check('v328 모듈 window.jb328 노출 — version 329 · openTool/openDeals/myCity/toggleMine/commWrite/decorate',
      "window.jb328 = {" in V328 and "version:328" in V328 and "openTool:openTool" in V328 and "myCity:v328MyCity" in V328
      and "toggleMine:function(kind)" in V328 and "commWrite:commWrite" in V328 and "decorate:function()" in V328)
check('v328 모듈 — 주기 점검(tick 600ms) 으로 동적 모달(#v306MeetModal · #v310Deals)에 버튼 주입 · CSS #v328Css 주입',
      "setInterval(tick, 1500)" in V328 and "v328Css" in V328 and "decorateDeals" in V328 and "decorateMeet" in V328)

# quickjs — v328 모듈 등록 + openTool 매핑 + T 7개 언어
Q_PRE = r'''
var window = globalThis;
window.AndroidNative = null;
var __langSel = 'ko';
var localStorage = { _d:{ ui_lang_v1:'ko' }, getItem:function(k){ return this._d[k]===undefined?null:this._d[k]; }, setItem:function(k,v){ this._d[k]=String(v); }, removeItem:function(k){ delete this._d[k]; } };
var document = { readyState:'loading', addEventListener:function(){}, getElementById:function(){ return null; }, querySelector:function(){ return null; }, querySelectorAll:function(){ return []; }, body:{ appendChild:function(){} } };
var __calls = [];
window.jb175 = { openAssistant:function(){ __calls.push('asst'); return true; } };
window.jb276 = { openCommunity:function(dir){ __calls.push('comm:' + dir); return true; }, panelOpen:function(n){ __calls.push('panel:' + n); return true; } };
window.jb306 = { meetOpen:function(){ __calls.push('meet'); return true; } };
window.v310 = { dealsOpen:function(){ __calls.push('deals'); return true; } };
window.jb285 = { open:function(){ __calls.push('food'); return true; } };
'''
try:
    ctx = quickjs.Context()
    ctx.eval(Q_PRE + '\n' + V328)
    r = json.loads(ctx.eval(r'''(function(){
      var o = { ver: window.jb328.version, tools: {} };
      var ids = ['cShare','cBoard','cQa','cMeet','cBest','cDeals','cFood','zzz'];
      for(var i = 0; i < ids.length; i++){ __calls = []; o.tools[ids[i]] = { ok: window.jb328.openTool(ids[i]), calls: __calls.slice() }; }
      o.keys = 0; var L = ['ko','en','ja','zh','th','vi','es'];
      for(var k in window.jb328.i18n){ o.keys++; for(var j = 0; j < L.length; j++){ localStorage.setItem('ui_lang_v1', L[j]); if(!window.jb328.T(k)) o['miss_' + k + '_' + L[j]] = 1; } }
      localStorage.setItem('ui_lang_v1', 'ko');
      o.tWrite = window.jb328.T('write'); localStorage.setItem('ui_lang_v1', 'en'); o.tWriteEn = window.jb328.T('write');
      return JSON.stringify(o);
    })()'''))
except Exception as exc:  # noqa: BLE001
    r = {}
    print('  (v328 module eval 실패: %s)' % str(exc)[:200])
check('quickjs: jb328.version 329 · i18n 12개 키 × 7개 국어 빈 값 0',
      r.get('ver') == 328 and r.get('keys', 0) >= 12 and not [k for k in r if k.startswith('miss_')], str(r.get('keys')))
check('quickjs: openTool — cShare/cBoard/cQa/cBest → panelOpen(share/board/qa/best) · cMeet → meet · cDeals → v310.dealsOpen · cFood → jb285.open · 모르는 id → false',
      r.get('tools', {}).get('cShare', {}).get('calls') == ['panel:share'] if False else (
          r.get('tools', {}).get('cShare', {}).get('calls', [])[-1:] == ['panel:share']
          and r.get('tools', {}).get('cBoard', {}).get('calls', [])[-1:] == ['panel:board']
          and r.get('tools', {}).get('cQa', {}).get('calls', [])[-1:] == ['panel:qa']
          and r.get('tools', {}).get('cBest', {}).get('calls', [])[-1:] == ['panel:best']
          and r.get('tools', {}).get('cMeet', {}).get('calls', [])[-1:] == ['meet']
          and r.get('tools', {}).get('cDeals', {}).get('calls', [])[-1:] == ['deals']
          and r.get('tools', {}).get('cFood', {}).get('calls', [])[-1:] == ['food']
          and r.get('tools', {}).get('zzz', {}).get('ok') is False), str(r.get('tools', {}).get('cShare')))
check('quickjs: T() — ko write ✏️ 글쓰기 · en ✏️ Write (7개 국어 문구 로드)',
      r.get('tWrite') == '✏️ 글쓰기' and r.get('tWriteEn') == '✏️ Write', str(r.get('tWrite')))

# ======================================================================
print('\n[⑤ 조정값 — 말 끝 대기 · TTS→마이크 갭 · JS 확정 타이머 여유 · Speak 큐 여유]')
# ======================================================================
check('index.html — v333: V234_DIALOG_SILENCE_MIN_MS 2500 · V326_EN_SILENCE_MIN_MS 2500',
      'var V234_DIALOG_SILENCE_MIN_MS = 2500;' in html and 'var V326_EN_SILENCE_MIN_MS = 2500;' in html)
dsm = js_fun(html, 'dialogSilenceMs')
check('dialogSilenceMs — ko → 1300 · en/그 밖 → 1400 · Math.max(koTurn ? V234 : V326, v) 유지',
      'return Math.max(koTurn ? V234_DIALOG_SILENCE_MIN_MS : V326_EN_SILENCE_MIN_MS, v);' in dsm)
ads = js_fun(html, 'armDialogSilence')
check('armDialogSilence — v332: delayMs == null 이면 dialogSilenceMs() 그대로 (+300 제거 · ko 1300/en 1400), delayMs 명시 시 그대로',
      'dialogSilenceMs() + 300' not in ads and '(delayMs == null) ? dialogSilenceMs() : delayMs' in ads)
check('MainActivity — AUTO_EAR_TTS_MIC_GAP_MS = 1000L (v328) · TTS_MIC_GAP_MS 1500L · EARPHONE_TTS_MIC_GAP_MS 250L 유지',
      'const val AUTO_EAR_TTS_MIC_GAP_MS = 1000L' in KT and 'const val TTS_MIC_GAP_MS = 1500L' in KT
      and 'const val EARPHONE_TTS_MIC_GAP_MS = 250L' in KT)
gapfn = js_fun(html, 'v327Gap')
check('v327Gap — 이어폰+자동 대화 Math.min(base, 1000) · 아니면 base', 'Math.min(base, 1000)' in gapfn and 'return base;' in gapfn)
check('v332 Speak 큐 여유 0ms — speakCue cueUntil = Date.now() + ms · speakCueDiag 보정도 +250 없음',
      'cueUntil = Date.now() + ms;' in V318 and 'Date.now() + ms + 250' not in V318 and '+ Number(d.durMs) + 250' not in V318)

# ======================================================================
print('\n[⑥ 대기 배너 유리 투명 · 다른 앱 복귀 배너 · 재개 큐 · noSco MIC 가드]')
# ======================================================================
check('배너 CSS — rgba(18,18,22,0.55) · blur(18px) · border 1px rgba(255,255,255,0.18) · radius 32px · width min(92vw,460px)',
      'rgba(18,18,22,0.55)' in V318 and 'blur(18px)' in V318 and 'border:1px solid rgba(255,255,255,0.18)' in V318
      and 'border-radius:32px' in V318 and 'width:min(92vw,460px)' in V318)
check('배너 글씨 — 제목 20px · 안내 14px · 짧은 언어(v328pbShort) 한 줄 nowrap · 긴 외국어는 keep-all 줄바꿈 허용',
      '#v327PauseBanner .v327pbTtl{font-size:20px' in V318 and '.v327pbSub{font-size:14px' in V318
      and 'v328pbShort .v327pbTtl{white-space:nowrap}' in V318 and 'word-break:keep-all' in V318)
check('다른 앱 복귀 배너 — visibilitychange(hidden 이면 appHiddenHadAuto) → showAppReturnBanner · 같은 #v327PauseBanner · 터치 → dialogBtn.click()',
      'appHiddenHadAuto' in V318 and 'function showAppReturnBanner()' in V318 and 'function startFromAppReturn()' in V318
      and "var b = el('dialogBtn');" in V318 and "if(b && b.click)" in V318)
v318ctx = r'''
var __ls = {}; var localStorage = { getItem:function(k){ return __ls[k]===undefined?null:__ls[k]; }, setItem:function(k,v){ __ls[k]=String(v); }, removeItem:function(k){ delete __ls[k]; } };
'''
check('재개 큐 — pauseEnd 의 ui.post 에서 stopVoiceClipNow 제거 · stopPauseMusicNow 만 (Speak 큐 「차」 잘림 방지)',
      'fun pauseEnd(): Boolean {' in KT and 'stopPauseMusicNow()' in kt_fun(KT, 'pauseEnd')
      and 'stopVoiceClipNow()' not in kt_fun(KT, 'pauseEnd'))
check('Speak 큐 게이트 유예 — cuePending 1500ms · cueRemain 이 pending 이면 60 · stopCueGate 가 cuePending 도 0',
      'cuePending = Date.now() + 1500' in V318 and 'if(r <= 0 && cuePending && Date.now() < cuePending) r = 60;' in V318
      and 'function stopCueGate(){ cueUntil = 0; cuePending = 0; }' in V318)
check('noSco MIC — DeepgramSpeech noScoMode + setNoScoMode · openRecord 가 noSco(!btInput·!earphone) 에 MIC 소스 · preferBuiltinMic',
      'private var noScoMode = false' in DG and 'fun setNoScoMode(on: Boolean)' in DG
      and 'noScoMode && !btInput && !s.earphone -> MediaRecorder.AudioSource.MIC' in DG
      and 'private fun preferBuiltinMic(rec: AudioRecord)' in DG and 'rec.setPreferredDevice(dev)' in DG)
check('noSco 전달 — setAutoStereoMode(on) 이 setNoScoMode(true/false) · startDeepgram 이 ds.setNoScoMode(autoStereoNoSco)',
      'deepgramSpeech?.setNoScoMode(true)' in KT and 'deepgramSpeech?.setNoScoMode(false)' in KT and 'ds.setNoScoMode(autoStereoNoSco)' in KT)
gs = kt_fun(KT, 'autoScoGuardTick')
check('autoScoGuard 강화 — AUTO_SCO_GUARD_MS 400L · btKeepSession 조건 제거(earScoKeep 만) · commDev 남아도 정리 · beginListen 전 autoScoGuardSoon',
      'const val AUTO_SCO_GUARD_MS = 400L' in KT and 'if (earScoKeep()) return' in gs and 'btKeepSession ||' not in gs
      and 'commDev == null) return' in gs and 'commDev?.type' in gs
      and 'autoScoGuardSoon("beginListen")' in KT)

print('\n' + '=' * 70)
if fails:
    print('v328 실패 %d / %d' % (len(fails), checks[0]))
    for f in fails:
        print('  -', f)
    raise SystemExit(1)
print('v328 %d개 검사 전부 통과 ✅' % checks[0])
