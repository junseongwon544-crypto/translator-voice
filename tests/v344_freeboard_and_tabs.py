#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v344 검사 — June bee v347 (1.0.157 / versionCode 357) 자유게시판 개편 · 3화면 일직선 배치

  python3 tests/v344_freeboard_and_tabs.py

  ① 버전 352 / 1.0.157 — index 푸터 2곳 · V265_VERSION 347 · gradle · v160-i18n 7개 국어 · v348 공지 7개 국어 맨 위
     · v318 진단 접두어 v355 route= · v318/v337/v339/v341-final-fixes version 352 · v340/v341-qr-share VERSION 347
     · index ≤ 4,290,000 B (4,289,770 B) · modules ↔ assets SHA-256 · esprima · v344 스크립트 로드
  ② 자유게시판 i18n — 여행자 보드 → 자유게시판 (index · v234-drawer · v311-polish · v328-screens · v310-polish · v344 모듈) 7개 국어
     · v344 모듈: 도시별 시드 6개(7개 국어 · 비한국어 한글 0) · 나라/도시 필터 칩 · 상세 보기 · 오프라인 안전
  ③ 3화면 일직선 배치 — index v285SwipeTarget/aiSwipeFire/v178SwipeEnd/v291SyncEdgeTabs/v297LeftHintHide 정적
     · quickjs: 두 모드 모두 양 끝 잠김(순환 X) — 번역기 기본 [커뮤니티·번역기·비서] · 비서 기본 [커뮤니티·비서·번역기]
  ④ v318 사용설명서 읽는 중 자동 대화 대기 방지 — readGuideOpen quickjs
  ⑤ Playwright 실브라우저 (390/360 · 라이트/다크) — 탭 배치 · AI 대화 오른쪽 아래 탭 전용 · 겹침 0
     · 자유게시판 목록/필터/시드/상세/글쓰기 날짜 자동/내 글 삭제(오프라인)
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
html = open(path, encoding='utf-8').read()
ASSETS_DIR = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
ASSETS = os.path.join(ASSETS_DIR, 'index.html')
MOD_DIR = os.path.join(ROOT, 'modules')
GRADLE_TXT = open(os.path.join(ROOT, 'android', 'app', 'build.gradle.kts'), encoding='utf-8').read()
V160 = open(os.path.join(MOD_DIR, 'v160-i18n.js'), encoding='utf-8').read()
NOTICES = open(os.path.join(MOD_DIR, 'notices.js'), encoding='utf-8').read()
V318 = open(os.path.join(MOD_DIR, 'v318-stereo-tier.js'), encoding='utf-8').read()
V337 = open(os.path.join(MOD_DIR, 'v337-mode-and-keepalive.js'), encoding='utf-8').read()
V339 = open(os.path.join(MOD_DIR, 'v339-keep-and-layout.js'), encoding='utf-8').read()
V340 = open(os.path.join(MOD_DIR, 'v340-perf-throttle.js'), encoding='utf-8').read()
V341F = open(os.path.join(MOD_DIR, 'v341-final-fixes.js'), encoding='utf-8').read()
V341Q = open(os.path.join(MOD_DIR, 'v341-qr-share.js'), encoding='utf-8').read()
V344 = open(os.path.join(MOD_DIR, 'v344-freeboard.js'), encoding='utf-8').read()
V234 = open(os.path.join(MOD_DIR, 'v234-drawer.js'), encoding='utf-8').read()
V311 = open(os.path.join(MOD_DIR, 'v311-polish.js'), encoding='utf-8').read()
V328 = open(os.path.join(MOD_DIR, 'v328-screens.js'), encoding='utf-8').read()
V310 = open(os.path.join(MOD_DIR, 'v310-polish.js'), encoding='utf-8').read()
CH3 = open(os.path.join(MOD_DIR, 'ch3-messenger.js'), encoding='utf-8').read()
SHOTS = os.environ.get('SHOT_DIR', '/workspace/work/v344-shots')
os.makedirs(SHOTS, exist_ok=True)

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[가-힣]')
checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-96s %s' % (name, str(detail)[:150]))
    else:
        fails.append(name)
        print('  FAIL %-96s %s' % (name, str(detail)[:300]))


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def func_src(src, name):
    i = src.find('function ' + name + '(')
    if i < 0:
        return ''
    j = src.find('\n  function ', i + 10)
    k = src.find('\n  /* ', i + 10)
    ends = [x for x in (j, k) if x > 0]
    e = min(ends) if ends else len(src)
    return src[i:e]


# ======================================================================
print('\n[① 버전 352 / 1.0.157 · v348 공지 7개 국어 맨 위 · 자산 SHA · esprima · 4.29MB]')
# ======================================================================
check('build.gradle.kts versionCode 357 · versionName "1.0.157"',
      re.search(r'versionCode\s*=\s*357\b', GRADLE_TXT) is not None and 'versionName = "1.0.157"' in GRADLE_TXT)
check('index.html 버전 표기 — 1.0.157 푸터 2곳 · V265_VERSION_CODE 350 · 폴백 1.0.157 · 1.0.143 잔존 0',
      html.count('June bee Version 1.0.157') == 2
      and "var V265_VERSION = '1.0.' + '157', V265_VERSION_CODE = 357;" in html
      and "ver = '1.0.' + '157'" in html
      and '1.0.143' not in html)
check('v160-i18n appVersion 7개 국어 1.0.157 · 1.0.143 잔존 0',
      V160.count('June bee Version 1.0.157') == 7 and '1.0.143' not in V160)
check('v318 version 352 · 진단 접두어 v355 route= · v337/v339/v341-final-fixes version 352 · v340/v341-qr-share VERSION 347',
      'version: 357,' in V318 and "var dgTxt = 'v355 route=' + route" in V318 and 'v343 route=' not in V318
      and 'version: 357,' in V337 and 'version: 357,' in V339 and 'version: 357,' in V341F
      and 'var VERSION = 357;' in V340 and 'var VERSION = 357;' in V341Q)


def notice_seg(lg, i):
    a = NOTICES.find(('noticeBody:{%s:' % lg) if i == 0 else (', %s:' % lg))
    b = NOTICES.find((', %s:' % LANGS[i + 1]), a + 1) if i + 1 < len(LANGS) else NOTICES.find('}\n', a + 1)
    return NOTICES[a:b] if a >= 0 and b > a else ''


seg_ok = all('<div class="ncard"><b class="nttl">✨ June bee v355 업데이트' in notice_seg(lg, i)
              and 0 <= notice_seg(lg, i).find('✨ June bee v355 업데이트') < notice_seg(lg, i).find('✨ June bee v348 업데이트') < 0x7fffffff
              for i, lg in enumerate(LANGS))
check('v348 공지 카드 7개 국어 noticeBody 맨 위 · 모든 언어에서 v347 보다 위',
      NOTICES.count('✨ June bee v355 업데이트') == 7 and seg_ok)
cards = re.findall(r'✨ June bee v355 업데이트</b><span class="ntx">([^<]*)</span>', NOTICES)
check('v355 공지 — 7장 추출 · 비한국어 6개 국어 한글 0건 · 한국어에 슬라이딩·쇼츠·세계 여행 지도·사진 GPS',
      len(cards) == 7 and not [c[:24] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)]
      and all(k in cards[0] for k in ['오늘 땡처리', 'SOS', '다크', '라이브', 'BeeChat']), str(len(cards)))
idx_size = os.path.getsize(os.path.join(ROOT, 'index.html'))
check('index.html 4,290,000 B 이하 유지 (4,289,995 B · 여유 5 B)',
      idx_size <= 4290000, '%d B (여유 %d B)' % (idx_size, 4290000 - idx_size))
check('index.html ↔ assets/index.html 바이트 동일 SHA-256', sha(os.path.join(ROOT, 'index.html')) == sha(ASSETS))
all_mods = sorted(os.path.basename(x) for x in os.listdir(MOD_DIR) if x.endswith('.js'))
bad_m = []
for m in all_mods:
    a = os.path.join(MOD_DIR, m)
    b = os.path.join(ASSETS_DIR, 'modules', m)
    if not (os.path.exists(b) and sha(a) == sha(b)):
        bad_m.append(m)
check('modules %d개 ↔ assets/modules 바이트 동일 SHA-256' % len(all_mods), not bad_m, str(bad_m))
bad_e = []
for nm in all_mods:
    try:
        esprima.parseScript(open(os.path.join(MOD_DIR, nm), encoding='utf-8').read())
    except Exception as exc:  # noqa: BLE001
        bad_e.append(nm + ':' + str(exc)[:70])
check('esprima — modules 전체 문법 통과 (v344-freeboard.js 포함)', not bad_e and 'v344-freeboard.js' in all_mods, str(bad_e))
check('index.html — v344 스크립트 1줄(ch3-messenger.js 아래 · </body> 앞)',
      '<script src="modules/ch3-messenger.js"></script>\n<script src="modules/v344-freeboard.js"></script>\n</body>' in html
      and html.count('<script src="modules/v344-freeboard.js"></script>') == 1)
check('ch3-messenger.js · ch3-avatars(webp 7장) — 이번 버전에서 수정하지 않음(존재·무결성)',
      'CH3_MESSENGER_VERSION' not in V344 and 'ch3-avatars' not in V344
      and all(os.path.exists(os.path.join(MOD_DIR, 'ch3-avatars', 'avatar-%s.webp' % x))
              for x in ['baseball', 'camera', 'camping', 'coffee', 'cycling', 'music', 'surfing'])
      and sha(os.path.join(ASSETS_DIR, 'modules', 'ch3-messenger.js')) == sha(os.path.join(MOD_DIR, 'ch3-messenger.js')))

# ======================================================================
print('\n[② 자유게시판 — 이름 7개 국어 · 도시 시드 6개 · 필터 칩 · v344 모듈 정적]')
# ======================================================================
check('index V276_T.v276Board 7개 국어 자유게시판(Free board 등) · 여행자 보드 잔존 0',
      "v276Board:{ko:'🗣️ 자유게시판', en:'🗣️ Free board'" in html
      and "v276BoardHint:{ko:'여행지 이야기부터 일상까지 자유롭게 나눠요'" in html
      and "v276SeedBoardT:{ko:'자유게시판 사용법'" in html
      and '여행자 보드' not in html.split('var V276_T = {')[1].split('(function(){ for(var k in V276_T)')[0])
check('v234-drawer.js · v311-polish.js · v328-screens.js · v310-polish.js — 자유게시판 7개 국어 동기화(여행자 보드 라벨 0)',
      "v328Board:{ko:'🗣️ 자유게시판', en:'🗣️ Free board'" in V234
      and "cBoard:{ico:'🗣️', k:'v276Board'}" in V311
      and "cBoard:{ko:'자유게시판',en:'Free board'" in V311
      and "dealsWriteNote:{ko:'🎁 제휴 특가 글은 🗣️ 자유게시판에 올라가요'" in V328
      and "d.v276BoardHint = { ko:'여행지 이야기부터 일상까지 자유롭게 나눠요'" in V310
      and '여행자 보드' not in V234.split('v328Board:')[1][:200]
      and '여행자 보드' not in V310.split('d.v276BoardHint = ')[1][:200])
check('v354 모듈 — RENAME(v276Board·v276BoardHint·v276SeedBoardT) + BOARD_ICO 🗣️ · v354 시드 20개(실전 꿀팁 15 + 📔 여행 일기 3 + 🎬 쇼츠 2) · 기존 v344-seed-* 0개',
      "v276Board:{ko:'🗣️ 자유게시판'" in V344 and "var BOARD_ICO = '🗣️';" in V344
      and all(("city:'%s'" % c) in V344 for c in ['bangkok', 'pattaya', 'chiangmai', 'phuket', 'tokyo', 'osaka', 'fukuoka', 'danang', 'hanoi', 'taipei', 'singapore', 'bali', 'hongkong', 'cebu'])
      and V344.count("id:'v354-seed-") == 20 and "id:'v344-seed-" not in V344
      and V344.count("type:'tip'") == 15 and V344.count("type:'diary'") == 3 and V344.count("type:'shorts'") == 2
      and "cebu:'ph'" in V344 and "v354Loader" in V344)
seed_rows = re.findall(r"\n      t:\{ko:'([^']*)', en:'([^']*)'[^}]*\},", V344)
check('v354 시드 글 — 20개 제목 × 7개 국어 · 비한국어 한글 0건',
      len(seed_rows) == 20 and sum(1 for r in seed_rows if not HANGUL.search(r[1])) == 20)
check('v344 모듈 — 도시/나라 표(COUNTRY 15개국 · CITY_COUNTRY 24도시) · 필터 칩(#v344BoardChips) · 쿼리 상태(v344Filter)',
      V344.count("flag:'🇹🇭'") == 1 and "COUNTRY_ORDER = ['th', 'jp', 'kr', 'tw', 'sg', 'vn'" in V344
      and "bangkok:'th'" in V344 and "v344-seed" in V344
      and "id = 'v344BoardChips'" in V344 and "data-v344-f" in V344
      and "getAttribute('data-v344-cm')" not in V344 and "setAttribute('data-v344-cm'" in V344
      and 'data-v344-cf' in V344)
check('v344 모듈 — 서버/오프라인 안전: 서버 항목 뒤 시드 append · 빈 목록 안내 교체 · cityFilterOff 로 숙소 자동 필터 해제 · 재시도 없음(주기 tick)',
      "function ensureSeeds()" in V344 and "list.removeChild(emp)" in V344
      and "cityFilterOff = true" in V344 and "paintFeed('board')" in V344
      and "if(typeof window.v338PollSkip === 'function' && window.v338PollSkip('v344Tick')) return;" in V344)
check('v344 모듈 — 시드 글은 읽기 전용(글쓰기/답글/좋아요 서버 호출 없음) · 상세 보기(v307) 행으로 장식됨',
      "v344seed" in V344 and 'data-v276-reply-in' not in V344 and 'data-v276-like' not in V344
      and 'v307row' in V344 and 'v276postTtl' in V344)
check('index.html — 상단 ✏️ 글쓰기(v307WriteBtn) · 📝 내 글(v328MyBtn) · 🗑️ 내 글 삭제(v307 del · v312 오프라인 삭제 폴백) · 날짜 자동 채움(v312BoardEnsureDate) 기존 배선 유지',
      "btn.id = 'v307WriteBtn-' + kind;" in open(os.path.join(MOD_DIR, 'v307-polish.js'), encoding='utf-8').read()
      and "function v312BoardEnsureDate()" in open(os.path.join(MOD_DIR, 'v312-polish.js'), encoding='utf-8').read()
      and "v328MyBtn" in V328 and "data-v307-del" in open(os.path.join(MOD_DIR, 'v307-polish.js'), encoding='utf-8').read()
      and "if(localRemoved){ dropAll(); v312Toast(v312T('delDone')); }" in open(os.path.join(MOD_DIR, 'v312-polish.js'), encoding='utf-8').read())
check('index.html 커뮤니티 아이콘 — #v276IcoBoard 🗣️ · 라벨 🗣️ 자유게시판 · 제목 🗣️ 자유게시판',
      '<span class="v276ico v276icoBoard" aria-hidden="true">🗣️</span>' in html
      and 'id="v276LabBoard" data-v276-k="v276Board">🗣️ 자유게시판</span>' in html
      and '<h4 id="v276BoardTitleH" data-v276-k="v276Board">🗣️ 자유게시판</h4>' in html)

# ======================================================================
print('\n[③ 3화면 일직선 배치 — index 정적 + quickjs (두 모드 모두 양 끝 잠김 · 순환 X)]')
# ======================================================================
SW = func_src(html, 'v285SwipeTarget')
AF = func_src(html, 'aiSwipeFire')
check('v285SwipeTarget — 두 모드 모두 일직선(양 끝에서 \'\' 반환) · 순환 연산(%) 제거',
      'if(ni < 0 || ni >= ring.length) return \'\';' in SW and '% ring.length' not in SW
      and 'v285SwipeMode() === \'assistant\'' not in SW)
check('aiSwipeFire — 범위 밖은 \'\' (순환 없음) · translator-mode 인라인 ring 유지',
      'if(v328ni < 0 || v328ni >= v328ring.length) tgt = \'\';' in AF and '% v328ring.length' not in AF
      and "['community', 'translator', 'assistant']" in AF and "['community', 'assistant', 'translator']" in AF)
check('v178SwipeEnd — aiModal·v276CommModal 도 범위 밖은 \'\' (비서 기본 모드 community 왼쪽→오른쪽 잠김)',
      "if(v328amNi < 0 || v328amNi >= v328amRing.length) v328amT = '';" in html
      and "if(v328cmNi < 0 || v328cmNi >= v328cmRing.length) v328cmT = '';" in html
      and '% v328amRing.length' not in html and '% v328cmRing.length' not in html
      and "if(v328cmT === 'assistant'){\n              try{ if(typeof v276CommBack === 'function'){ v276CommBack(); return 'right'; } }catch(e276c){}" not in html)
check('v291SyncEdgeTabs — 번역기 왼쪽 🌏 커뮤니티(비서 모드 🧳 비서) 탭 항상 표시 (tHide = hide)',
      'var tHide = hide;' in html and "tHide = hide || (mode !== 'assistant')" not in html)
check('v297LeftHintHide — 🤖 AI 대화는 모달 없는 첫 화면에서만(탭 전용) · 비서 모드에서도 비서 화면 왼쪽에 안 뜸',
      'function v297LeftHintHide(hide){\n    /* v344: 🤖 AI 대화는 오른쪽 아래 탭 전용(탭만) — 모달 없는 첫 화면에서만 보인다 */\n    return !!hide;\n  }' in html)
check('v344 모듈 — AI 대화 CSS 오른쪽 아래(bottom 150px · right 0) · 커뮤니티 오른쪽 탭 복구 · 비서 기본 아닐 때 #v283CommTab 숨김',
      "bottom:150px !important" in V344 and "right:0 !important" in V344
      and '#v276CommModal #v291CommTrTab{display:flex !important;pointer-events:auto !important}' in V344
      and 'html:not(.jbAsstMode) #v283CommTab{display:none !important;pointer-events:none !important}' in V344
      and "id = 'v344AiLeftTab'" in V344)
check('v344 모듈 — AI 대화 탭 스와이프 차단(touchstart/touchmove 캡처 stopPropagation) · 탭 클릭(누르기)은 그대로',
      "if(n.id === 'swipeHintLeft')" in V344 and "document.addEventListener('touchstart', noSwipe, true);" in V344
      and "document.addEventListener('touchmove', noSwipe, true);" in V344)

S_H = r'''
var __mode = 'translator';
function v175HomeModeSafe(){ return __mode; }
''' + func_src(html, 'v285SwipeMode') + func_src(html, 'v285SwipeRing') + func_src(html, 'v285SwipeTarget') + r'''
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
check('quickjs v344: 양쪽 기본 모드 모두 일직선 — OFF [커뮤니티-번역기-비서] · ON [커뮤니티-비서-번역기] · 양 끝 차단',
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
''' + AF + r'''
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
check('quickjs v344 OFF: 번역기 right→커뮤니티 · left→비서 · 비서 right→번역기(닫기) · 비서 left→\'\' 차단(순환 X) · AI 대화 0회',
      q_fire.get('offR', {}).get('r') == 'community' and q_fire.get('offR', {}).get('calls') == ['openAi', 'comm:right']
      and q_fire.get('offL', {}).get('r') == 'assistant' and q_fire.get('offL', {}).get('calls') == ['asst']
      and q_fire.get('offCloseL', {}).get('r') == '' and q_fire.get('offCloseL', {}).get('calls') == []
      and q_fire.get('offCloseR', {}).get('r') == 'close-assistant' and q_fire.get('offCloseR', {}).get('calls') == ['closeAi'], str(q_fire)[:260])
check('quickjs v344 ON: 번역기 right→비서(asst) · left→\'\' 차단 · 비서 close left→번역기(close-assistant) · right→커뮤니티',
      q_fire.get('onR', {}).get('r') == 'assistant' and q_fire.get('onR', {}).get('calls') == ['asst']
      and q_fire.get('onL', {}).get('r') == '' and q_fire.get('onL', {}).get('calls') == []
      and q_fire.get('onCloseL', {}).get('r') == 'close-assistant' and q_fire.get('onCloseL', {}).get('calls') == ['closeAi']
      and q_fire.get('onCloseR', {}).get('r') == 'community' and q_fire.get('onCloseR', {}).get('calls') == ['comm:right'], str(q_fire)[:260])

# ======================================================================
print('\n[④ v318 사용설명서 읽는 중 자동 대화 대기(paused) 방지 — readGuideOpen]')
# ======================================================================
RG = func_src(V318, 'readGuideOpen')
check('v318 readGuideOpen — #v271TrManual · #v271AsstManual visible(rect) 일 때 true · tick·silencePause 에서 lastActivityAt 갱신',
      "var ids = ['v271TrManual', 'v271AsstManual'];" in RG
      and "if(readGuideOpen()) lastActivityAt = nowMs();   /* v344 사용설명서 읽는 중에는 대기(paused)하지 않는다 */" in V318
      and "if(readGuideOpen()){ lastActivityAt = nowMs(); return; }   /* v344 사용설명서 읽는 중 — 네이티브 무음 대기도 무시 */" in V318
      and 'readGuideOpen: readGuideOpen,' in V318)

# ======================================================================
print('\n[⑤ Playwright 실브라우저 — 390/360 · 라이트/다크 · 자유게시판 · 3화면 배치 · 겹침 0]')
# ======================================================================
try:
    from playwright.sync_api import sync_playwright

    URL = 'file://' + os.path.join(ROOT, 'index.html')
    INIT_BRIDGE = r"""
(() => {
  const base = {
    ping: () => 'ok', ttsAvailable: () => false, speechAvailable: () => true, hasDeepgramKey: () => true,
    translateAvailable: () => false, isOnline: () => true, hasMicPermission: () => true,
    getAudioRoute: () => window.__route || JSON.stringify({route:'SPEAKER',a2dp:false,wired:false,ble:false,sco:false,bt:false}),
    isDebugBuild: () => true, isDeepgramFirst: () => true, isIgnoringBatteryOptimizations: () => true, isBluetoothHeadphoneOn: () => false,
    getAudioDiag: () => '{}', setSilenceMs: () => true, setKeepSilenceMs: () => true,
    setDeepgramKeepAlive: () => true, setAutoStereoMode: () => true, setBluetoothKeep: () => true, setAutoQuiet: () => true,
    setAutoMediaSession: () => true, setKeepListen: () => true, pauseBegin: () => true, pauseEnd: () => true,
    playSpeakCue: () => 0, stopVoiceClip: () => true, preloadVoiceClips: () => true,
    startListening: () => true, stopListening: () => true, cancelListening: () => true, finishPartialNow: () => true,
    setEarphoneMode: () => true, setEarphoneLangs: () => true, setEarphoneBtMic: () => true, setEarphoneBtOnly: () => true,
    hasBtPermission: () => true, requestBtPermission: () => true, requestMicPermission: () => true, requestBatteryExemption: () => true,
    setKeepScreenOn: () => true, speak: () => 'x', stopSpeak: () => true, isSpeaking: () => false
  };
  window.AndroidBridge = new Proxy(base, { get(t, p){ if(p in t) return t[p]; if(typeof p === 'string' && p.startsWith('__')) return undefined; return function(){ return ''; }; } });
})();
"""

    HELP = r"""
  window.__v344h = {
    el: id => document.getElementById(id),
    vis: e => { if(!e) return false; const c = getComputedStyle(e); const b = e.getBoundingClientRect(); return c.display!=='none' && c.visibility!=='hidden' && !e.hidden && b.width>0 && b.height>0; },
    R: e => { if(!e) return null; const b = e.getBoundingClientRect(); return {l:Math.round(b.left), t:Math.round(b.top), r:Math.round(b.right), b:Math.round(b.bottom), w:Math.round(b.width), h:Math.round(b.height)}; },
    info: id => { const e = document.getElementById(id); if(!e) return null; return {vis:window.__v344h.vis(e), R:window.__v344h.R(e), txt:(e.textContent||'').replace(/\s+/g,'').slice(0,30), ico:(e.querySelector('.v283commtabIco')||{}).textContent||''}; },
    ov: (a,b) => { if(!a||!b) return -1; const x=Math.max(0, Math.min(a.r,b.r)-Math.max(a.l,b.l)); const y=Math.max(0, Math.min(a.b,b.b)-Math.max(a.t,b.t)); return x*y; },
    tabs: () => { const h=window.__v344h; return {commTab:h.info('v291TrCommTab'), trTab:h.info('swipeHintRight'), aiTab:h.info('swipeHintLeft'), commRight:h.info('v291CommTrTab'), commLeft:h.info('v291CommTripTab'), aiLeft:h.info('v344AiLeftTab'), asstRight:h.info('v283CommTab')}; },
    comm: () => { const h=window.__v344h; const bar=document.querySelector('#bottomToolsBar'); const hd=document.querySelector('.brandline'); return {commOpen:!h.el('v276CommModal').hidden, aiOpen:!h.el('aiModal').hidden, asstMode:document.documentElement.classList.contains('jbAsstMode'), launcher:h.info('ch3Launcher'), bar:h.R(bar), header:h.R(hd), tabs:h.tabs(), errs:(window.__jbErrors||[]).slice(0,3)}; }
  };
"""
    STATE = r"""() => { const h=window.__v344h; const c=h.comm(); const names=['header','bar']; const o={}; for(const k of names) o[k]=c[k]; o.launcher=c.launcher; o.tabs=c.tabs; o.commOpen=c.commOpen; o.aiOpen=c.aiOpen; o.asstMode=c.asstMode; o.errs=c.errs;
      o.overlaps = {};
      const list = [['header',c.header],['bar',c.bar],['launcher',c.launcher?c.launcher.R:null],['commTab',c.tabs.commTab?c.tabs.commTab.R:null],['trTab',c.tabs.trTab?c.tabs.trTab.R:null],['aiTab',c.tabs.aiTab?c.tabs.aiTab.R:null]];
      for(let i=0;i<list.length;i++) for(let j=i+1;j<list.length;j++){ o.overlaps[list[i][0]+'x'+list[j][0]] = h.ov(list[i][1], list[j][1]); }
      o.inView = list.every(x => !x[1] || (x[1].l>=0 && x[1].t>=0 && x[1].r<=innerWidth && x[1].b<=innerHeight));
      o.viewport = {w:innerWidth, h:innerHeight};
      return JSON.stringify(o);
    }"""

    BOARD = r"""() => {
      const h=window.__v344h; const el=id=>document.getElementById(id);
      const chips = Array.from(document.querySelectorAll('#v344BoardChips .v344chip')).map(c=>({t:c.textContent.trim(), f:c.getAttribute('data-v344-f'), on:c.classList.contains('on'), R:h.R(c)}));
      const arts = Array.from(document.querySelectorAll('#v276BoardList article.v276post'));
      const visArts = arts.filter(a=>getComputedStyle(a).display!=='none');
      const ph = ['v276BoardBack','v307WriteBtn-board'].map(id=>{ const e=el(id); return e?{id, t:e.textContent.trim(), vis:h.vis(e), R:h.R(e)}:null; }).filter(Boolean);
      const myBtn = document.querySelector('#v276BoardPanel .v328MyBtn');
      if(myBtn) ph.push({id:'myBtn', t:myBtn.textContent.trim(), vis:h.vis(myBtn), R:h.R(myBtn)});
      return JSON.stringify({
        title: (el('v276BoardTitleH')||{}).textContent, hint: (el('v276BoardHint')||{}).textContent,
        chips, chipCount: chips.length,
        seedCount: arts.filter(a=>a.getAttribute('data-v344-seed')==='1').length,
        seedDecorated: arts.filter(a=>a.getAttribute('data-v344-seed')==='1' && a.getAttribute('data-v307row')==='1').length,
        artIds: visArts.map(a=>a.getAttribute('data-v276-post')),
        allIds: arts.map(a=>a.getAttribute('data-v276-post')),
        delBtns: Array.from(new Set(Array.from(document.querySelectorAll('#v276BoardList [data-v307-del]')).map(b=>b.getAttribute('data-v307-del')))),
        seedDel: document.querySelectorAll('#v276BoardList article.v344seed [data-v307-del]').length,
        ph, modeHidden: el('v276BoardMode') ? el('v276BoardMode').hidden : null, modeText: (el('v276BoardMode')||{}).textContent,
        writeVis: (()=>{ const t=el('v276BoardTitle'); if(!t) return null; const r=t.getBoundingClientRect(); const f=t.parentNode; return getComputedStyle(f).display!=='none' && r.width>0 && r.height>0; })(),
        writeTop: (()=>{ const t=el('v276BoardTitle'); if(!t) return null; return Math.round(t.getBoundingClientRect().top); })(),
        writeBtn: (()=>{ const b=el('v307WriteBtn-board'); return b ? {t:b.textContent.trim(), on:!!(b.classList && b.classList.contains('on'))} : null; })(),
        room: (el('v276BoardRoom')||{}).value, today: (window.v312 && window.v312.today) ? window.v312.today() : null,
        errs:(window.__jbErrors||[]).slice(0,3)
      });
    }"""

    DETAIL = r"""() => { const h=window.__v344h; const d=document.getElementById('v307PostDetail'); const b=document.querySelector('#v307DetailBody .v276postBody'); return JSON.stringify({open: !!(d && !d.hidden), head:(document.getElementById('v307DetailHead')||{}).textContent, body:b?b.textContent:'', kind: d?d.getAttribute('data-v307-kind'):null}); }"""

    def fresh(browser, w, theme='light', offline=False, pre=""):
        ctx = browser.new_context(viewport={'width': w, 'height': 800})
        if offline:
            ctx.route(re.compile(r'^https?://'), lambda route: route.abort())
        pg = ctx.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        pg.add_init_script(INIT_BRIDGE)
        pg.add_init_script(HELP)
        base_pre = ("localStorage.setItem('ui_lang_v1','ko'); localStorage.setItem('theme_v1','%s');"
                    "localStorage.setItem('jb271_tr_manual_done','1'); localStorage.setItem('jb271_asst_manual_done','1');"
                    "localStorage.setItem('jb310_coach_done_v1','1'); localStorage.setItem('jb310_coach_n_v1','3');"
                    "localStorage.setItem('ai_onboard_done_v1','1'); localStorage.setItem('ai_onboard_shown_at', String(Date.now()));"
                    "var __d=new Date(); var __t=__d.getFullYear()+'-'+('0'+(__d.getMonth()+1)).slice(-2)+'-'+('0'+__d.getDate()).slice(-2);"
                    "localStorage.setItem('jb268_notice_sched_v1', JSON.stringify({first:__t, day:__t, n:1, last:Date.now()}));" % theme) + pre
        pg.add_init_script("try{ %s }catch(e){}" % base_pre)
        pg.goto(URL, wait_until='load')
        pg.wait_for_timeout(1500)
        # 부팅 스플래시(#jbSplash)가 사라진 뒤 화면을 본다 (기기 속도에 따라 조금 늦게 걷힌다)
        try:
            pg.wait_for_function("() => { var s = document.getElementById('jbSplash'); if(!s) return true; var c = getComputedStyle(s); return s.hidden || c.display === 'none' || c.visibility === 'hidden' || Number(c.opacity) < 0.05 || s.hasAttribute('data-gone'); }", timeout=6000)
            pg.wait_for_timeout(350)
        except Exception:  # noqa: BLE001
            pass
        pg.evaluate("() => { try{ window.aiConnectClose && window.aiConnectClose(false); }catch(e){} }")
        return ctx, pg, errs

    def st(pg):
        return json.loads(pg.evaluate(STATE))

    def board(pg):
        return json.loads(pg.evaluate(BOARD))

    def detail(pg):
        return json.loads(pg.evaluate(DETAIL))

    with sync_playwright() as p:
        launch_kw = dict(headless=True)
        exe = os.environ.get('CHROME_BIN', '')
        if not exe:
            cand = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
            if os.path.exists(cand):
                exe = cand
        if exe:
            launch_kw['executable_path'] = exe
        env = dict(os.environ)
        env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
        launch_kw['env'] = env
        browser = p.chromium.launch(**launch_kw)

        # ---------- A) 390px 라이트 — 3화면 배치 · 자유게시판 전체 흐름 ----------
        ctx, pg, errs = fresh(browser, 390, 'light')
        A = {}
        A['main'] = st(pg)
        pg.screenshot(path=os.path.join(SHOTS, 'v344-390-light-main.png'))
        # 번역기 화면에서 왼쪽 🌏 커뮤니티 탭 → 커뮤니티
        pg.evaluate("() => { var e=document.getElementById('v291TrCommTab'); if(e) e.click(); }")
        pg.wait_for_timeout(1200)
        A['comm'] = st(pg)
        pg.screenshot(path=os.path.join(SHOTS, 'v344-390-light-community.png'))
        # 자유게시판
        pg.evaluate("() => { var e=document.getElementById('v276IcoBoard'); if(e) e.click(); }")
        pg.wait_for_timeout(1800)
        A['board'] = board(pg)
        pg.screenshot(path=os.path.join(SHOTS, 'v344-390-light-board.png'))
        # 도시 칩 필터: 방콕 → 태국 → 전체
        pg.evaluate("() => { var c=document.querySelector('#v344BoardChips [data-v344-f=\"k:bangkok\"]'); if(c) c.click(); }")
        pg.wait_for_timeout(400)
        A['bkk'] = board(pg)
        pg.screenshot(path=os.path.join(SHOTS, 'v344-390-light-board-bangkok.png'))
        pg.evaluate("() => { var c=document.querySelector('#v344BoardChips [data-v344-f=\"c:th\"]'); if(c) c.click(); }")
        pg.wait_for_timeout(400)
        A['th'] = board(pg)
        pg.evaluate("() => { var c=document.querySelector('#v344BoardChips [data-v344-f=\"all\"]'); if(c) c.click(); }")
        pg.wait_for_timeout(400)
        A['all'] = board(pg)
        # 시드 글 탭 → 상세 보기
        pg.evaluate("() => { var t=document.querySelector('#v276BoardList article[data-v276-post=\"v354-seed-bkk-transit\"] .v276postTtl'); if(t) t.click(); }")
        pg.wait_for_timeout(700)
        A['detail'] = detail(pg)
        pg.screenshot(path=os.path.join(SHOTS, 'v344-390-light-board-detail.png'))
        pg.evaluate("() => { var b=document.getElementById('v307DetailClose'); if(b) b.click(); }")
        pg.wait_for_timeout(400)
        # 상단 ✏️ 글쓰기 → 작성 폼 · 날짜 자동 채움
        pg.evaluate("() => { var b=document.getElementById('v307WriteBtn-board'); if(b) b.click(); }")
        pg.wait_for_timeout(600)
        A['write'] = board(pg)
        pg.screenshot(path=os.path.join(SHOTS, 'v344-390-light-board-write.png'))
        pg.evaluate("() => { var b=document.getElementById('v307WriteBtn-board'); if(b) b.click(); }")
        pg.wait_for_timeout(300)
        # 커뮤니티 → 번역기 (오른쪽 🎙️ 번역기 탭)
        pg.evaluate("() => { var b=document.getElementById('v276BoardBack'); if(b) b.click(); }")
        pg.wait_for_timeout(400)
        pg.evaluate("() => { var e=document.getElementById('v291CommTrTab'); if(e) e.click(); }")
        pg.wait_for_timeout(900)
        A['backTr'] = st(pg)
        # 비서로 (오른쪽 ‹ 비서 탭 클릭) → 비서(오른쪽 끝) 화면
        pg.evaluate("() => { var e=document.getElementById('swipeHintRight'); if(e) e.click(); }")
        pg.wait_for_timeout(1000)
        pg.evaluate("() => { try{ window.aiConnectClose && window.aiConnectClose(false); }catch(e){} }")
        pg.wait_for_timeout(300)
        A['assistant'] = st(pg)
        pg.screenshot(path=os.path.join(SHOTS, 'v344-390-light-assistant-end.png'))
        # 비서 왼쪽 🎙️ 번역기 탭 → 번역기로 돌아감
        pg.evaluate("() => { var e=document.getElementById('v344AiLeftTab'); if(e) e.click(); }")
        pg.wait_for_timeout(900)
        A['backFromAsst'] = st(pg)
        # 비서 기본 모드 ON
        pg.evaluate("() => { window.jb175.switchMode('assistant', true); }")
        pg.wait_for_timeout(1200)
        pg.evaluate("() => { try{ window.aiConnectClose && window.aiConnectClose(false); }catch(e){} }")
        pg.wait_for_timeout(300)
        A['asstMode'] = st(pg)
        pg.screenshot(path=os.path.join(SHOTS, 'v344-390-light-asstmode-center.png'))
        # 비서(가운데) 왼쪽 🌏 커뮤니티 탭 → 커뮤니티 (오른쪽 🧳 비서)
        pg.evaluate("() => { var e=document.getElementById('v344AiLeftTab'); if(e) e.click(); }")
        pg.wait_for_timeout(1100)
        A['asstComm'] = st(pg)
        pg.screenshot(path=os.path.join(SHOTS, 'v344-390-light-asstmode-community.png'))
        pg.evaluate("() => { var e=document.getElementById('v291CommTrTab'); if(e) e.click(); }")
        pg.wait_for_timeout(900)
        A['asstBack'] = st(pg)
        # 비서 오른쪽 🎙️ 번역기 탭(#v283CommTab) → 번역기(오른쪽 끝)
        pg.evaluate("() => { var e=document.getElementById('v283CommTab'); if(e) e.click(); }")
        pg.wait_for_timeout(900)
        A['asstTrEnd'] = st(pg)
        pg.screenshot(path=os.path.join(SHOTS, 'v344-390-light-asstmode-translator-end.png'))
        # 번역기(오른쪽 끝) 왼쪽 🧳 비서 탭 → 다시 비서
        pg.evaluate("() => { var e=document.getElementById('v291TrCommTab'); if(e) e.click(); }")
        pg.wait_for_timeout(1000)
        pg.evaluate("() => { try{ window.aiConnectClose && window.aiConnectClose(false); }catch(e){} }")
        pg.wait_for_timeout(300)
        A['asstAgain'] = st(pg)
        A['perrs'] = errs[:5]
        ctx.close()

        # ---------- B) 360/390 · 라이트/다크 겹침 0 ----------
        BL = {}
        for (w, theme) in [(360, 'light'), (360, 'dark'), (390, 'dark')]:
            ctx, pg, errs2 = fresh(browser, w, theme)
            k = '%d-%s' % (w, theme)
            BL[k] = {'main': st(pg), 'errs': errs2[:4]}
            pg.screenshot(path=os.path.join(SHOTS, 'v344-%d-%s-main.png' % (w, theme)))
            # 자유게시판(헤더 버튼 폭 확인)
            pg.evaluate("() => { var e=document.getElementById('v291TrCommTab'); if(e) e.click(); }")
            pg.wait_for_timeout(1000)
            pg.evaluate("() => { var e=document.getElementById('v276IcoBoard'); if(e) e.click(); }")
            pg.wait_for_timeout(1600)
            BL[k]['board'] = board(pg)
            pg.screenshot(path=os.path.join(SHOTS, 'v344-%d-%s-board.png' % (w, theme)))
            ctx.close()

        # ---------- C) 오프라인 — 서버 실패에도 시드·로컬·삭제 유지 ----------
        ctx, pg, errs3 = fresh(browser, 390, 'light', offline=True)
        pg.evaluate("() => { var e=document.getElementById('v291TrCommTab'); if(e) e.click(); }")
        pg.wait_for_timeout(1000)
        # 로컬 글 하나 추가(내 글 — ah 일치 → 🗑️ 삭제 버튼 대상)
        add = pg.evaluate("""() => { try{ if(!window.jb276 || !window.jb276.localAddPost) return 'no'; var r = window.jb276.localAddPost('board', {city:'치앙마이', room:'2026-12-28', title:'오프라인 내 글', body:'서버 없이도 저장돼요'}); return JSON.stringify(r && r.ok ? {ok:true, id:r.item.id} : r); }catch(e){ return 'err:'+String(e); } }""")
        pg.evaluate("() => { try{ window.jb276.paintFeed('board'); }catch(e){} }")
        pg.wait_for_timeout(300)
        pg.evaluate("() => { var e=document.getElementById('v276IcoBoard'); if(e) e.click(); }")
        pg.wait_for_timeout(1800)
        C = {}
        C['add'] = add
        C['board'] = board(pg)
        pg.screenshot(path=os.path.join(SHOTS, 'v344-390-offline-board.png'))
        # 삭제 버튼 클릭 → 확인(v312 확인창) → 삭제
        pg.evaluate("() => { var b=document.querySelector('#v276BoardList .v312RowDel') || document.querySelector('#v276BoardList [data-v307-del]'); if(b) b.click(); }")
        pg.wait_for_timeout(400)
        C['confirmOpen'] = pg.evaluate("() => { var m=document.getElementById('v312Confirm') || document.getElementById('v307Confirm'); return !!(m && !m.hidden); }")
        pg.evaluate("() => { var b=(document.getElementById('v312Confirm') && !document.getElementById('v312Confirm').hidden) ? document.getElementById('v312ConfirmOk') : document.getElementById('v307ConfirmOk'); if(b) b.click(); }")
        pg.wait_for_timeout(900)
        C['afterDel'] = board(pg)
        C['localLeft'] = pg.evaluate("() => { try{ var o=JSON.parse(localStorage.getItem('jb276_comm_local_v1')||'{}'); return (o.board||[]).filter(x=>x.id.indexOf('v344-seed')<0).length; }catch(e){ return -1; } }")
        # 오프라인에서도 시드 상세 보기
        pg.evaluate("() => { var t=document.querySelector('#v276BoardList article[data-v276-post=\"v354-seed-tyo-exit\"] .v276postTtl'); if(t) t.click(); }")
        pg.wait_for_timeout(700)
        C['detail'] = detail(pg)
        C['perrs'] = errs3[:5]
        ctx.close()
        browser.close()

    # ---------- 판정 A ----------
    m = A['main']
    t = m['tabs']
    check('PW 390 라이트: 첫 화면(번역기) 왼쪽 = 🌏 커뮤니티 · 오른쪽 = ‹ 비서 · 🤖 AI 대화 = 비서 아래 오른쪽 탭 (v357 ⑥⑮: 같은 높이 비서 아래·주황 카드 위)',
          t['commTab']['vis'] is True and '커뮤니티' in t['commTab']['txt'] and t['commTab']['R']['l'] == 0 and t['commTab']['R']['w'] == 28
          and t['trTab']['vis'] is True and '비서' in t['trTab']['txt'] and t['trTab']['R']['r'] == 390 and t['trTab']['R']['w'] == 28
          and t['commTab']['R']['t'] == t['trTab']['R']['t']
          and t['aiTab']['vis'] is True and '대화' in t['aiTab']['txt']
          and t['aiTab']['R']['l'] >= 332 and t['aiTab']['R']['t'] >= t['trTab']['R']['b'] and t['aiTab']['R']['r'] == 390, json.dumps(t, ensure_ascii=False)[:420])
    check('PW 390 라이트: 헤더·사이드 탭·하단 바·💬 BeeChat 런처 겹침 0 · 모두 화면 안 · 런처 고정 노란 알약',
          all(v == 0 for v in m['overlaps'].values()) and m['inView'] is True and m['launcher']['vis'] is True
          and m['launcher']['R']['r'] <= 390 and m['launcher']['R']['b'] <= 800, str(m['overlaps']))
    c1 = A['comm']
    ct = c1['tabs']
    check('PW 390: 커뮤니티 화면 — 왼쪽 잠김(#v291CommTripTab·v344AiLeftTab 안 보임) · 오른쪽 🎙️ 번역기 탭 복구',
          c1['commOpen'] is True and ct['commRight']['vis'] is True and '번역기' in ct['commRight']['txt'] and ct['commRight']['ico'] == '🎙️'
          and ct['commLeft']['vis'] is False and ct['aiLeft']['vis'] is False and ct['trTab']['vis'] is False and ct['aiTab']['vis'] is False, json.dumps(ct, ensure_ascii=False)[:400])
    b0 = A['board']
    check('PW 390: 자유게시판 — 제목 🗣️ 자유게시판 · 안내 문구 · 상단 [📝 내 글][✏️ 글쓰기] · 모두 화면 안',
          b0['title'] == '🗣️ 자유게시판' and '자유롭게' in (b0['hint'] or '')
          and any(x['t'] == '✏️ 글쓰기' and x['vis'] for x in b0['ph'])
          and any(x['t'] == '📝 내 글' and x['vis'] for x in b0['ph'])
          and all(x['R']['r'] <= 390 and x['R']['l'] >= 0 for x in b0['ph']), json.dumps(b0['ph'], ensure_ascii=False)[:320])
    check('PW 390: 나라/도시 필터 칩 — 전체 · 🇹🇭 태국 · 📍 방콕 · 📍 파타야 · 🇯🇵 일본 · 📍 도쿄 · 🇻🇳 베트남 · 📍 다낭 등',
          b0['chipCount'] >= 12 and any(c['t'] == '전체' and c['on'] for c in b0['chips'])
          and any(c['f'] == 'c:th' and '태국' in c['t'] for c in b0['chips'])
          and any(c['f'] == 'k:bangkok' and '방콕' in c['t'] for c in b0['chips'])
          and any(c['f'] == 'c:jp' and '일본' in c['t'] for c in b0['chips'])
          and any(c['f'] == 'k:danang' for c in b0['chips']), str(b0['chipCount']))
    check('PW 390: 도시별 초기 시드 글 20개 — 목록에 표시 · v307/blog 행 장식(v307row) 완료',
          b0['seedCount'] == 20 and b0['seedDecorated'] == 20, '%s / %s' % (b0['seedCount'], b0['seedDecorated']))
    BKK_SEEDS = {'v354-seed-bkk-transit', 'v354-seed-bkk-scam', 'v354-seed-diary-bkk', 'v354-seed-shorts-bkk'}
    TH_SEEDS = BKK_SEEDS | {'v354-seed-pty-songthaew', 'v354-seed-cnx-redtruck', 'v354-seed-hkt-taxi'}
    check('PW 390: 칩 필터 — 📍 방콕 → 방콕 시드만 · 🇹🇭 태국 → 태국 글만 · 전체 → 다시 모두',
          set(A['bkk']['artIds']) == BKK_SEEDS
          and all(x in A['th']['artIds'] for x in TH_SEEDS)
          and not any(x in A['th']['artIds'] for x in ['v354-seed-tyo-exit', 'v354-seed-dad-money', 'v354-seed-tpe-easycard', 'v354-seed-sin-fine', 'v354-seed-ceb-hopping'])
          and len(A['all']['artIds']) == len(b0['allIds']) and len(A['all']['artIds']) >= 20, '%s | %s | %s' % (A['bkk']['artIds'], A['th']['artIds'], len(A['all']['artIds'])))
    d1 = A['detail']
    check('PW 390: 글을 누르면 상세 보기 — 시드 제목·본문 표시 (data-v307-kind=board) · 닫기 가능',
          d1['open'] is True and '방콕' in (d1['head'] or '') and '지하철' in (d1['body'] or '') and d1['kind'] == 'board', str(d1)[:200])
    w1 = A['write']
    check('PW 390: 상단 ✏️ 글쓰기 → 작성 폼 열림(제목 입력칸 화면에 보임 · 버튼 「취소」 on) · 날짜 기본값 오늘(YYYY-MM-DD) 자동 채움',
          w1['writeVis'] is True and 0 <= (w1['writeTop'] or -1) <= 800
          and w1['writeBtn'] == {'t': '취소', 'on': True}
          and re.match(r'^\d{4}-\d{2}-\d{2}$', str(w1['room'] or '')) is not None
          and (not w1['today'] or w1['room'] == w1['today']), '%s / %s / vis=%s top=%s btn=%s' % (w1['room'], w1['today'], w1['writeVis'], w1['writeTop'], w1['writeBtn']))
    bt = A['backTr']
    check('PW 390: 커뮤니티 오른쪽 🎙️ 번역기 탭 → 번역기로 복귀 (커뮤니티 닫힘 · 왼쪽 🌏 커뮤니티 탭 다시 표시)',
          bt['commOpen'] is False and bt['aiOpen'] is False and bt['tabs']['commTab']['vis'] is True, json.dumps(bt['tabs'], ensure_ascii=False)[:240])
    a1 = A['assistant']; at = a1['tabs']
    check('PW 390: 번역기 기본 모드 비서(오른쪽 끝) — 왼쪽 🎙️ 번역기 탭(v344AiLeftTab) · 오른쪽 잠김(#v283CommTab 안 보임) · AI 대화 숨김',
          a1['aiOpen'] is True and at['aiLeft']['vis'] is True and '번역기' in at['aiLeft']['txt'] and at['aiLeft']['ico'] == '🎙️'
          and at['asstRight']['vis'] is False and at['aiTab']['vis'] is False and at['commTab']['vis'] is False, json.dumps(at, ensure_ascii=False)[:380])
    b2 = A['backFromAsst']
    check('PW 390: 비서 왼쪽 🎙️ 번역기 탭 → 번역기로 복귀 (비서 닫힘 · 첫 화면 탭 복귀)',
          b2['aiOpen'] is False and b2['tabs']['commTab']['vis'] is True and b2['tabs']['trTab']['vis'] is True and b2['tabs']['aiTab']['vis'] is True, json.dumps(b2['tabs'], ensure_ascii=False)[:280])
    s1 = A['asstMode']; st_ = s1['tabs']
    check('PW 390 비서 기본 모드: 비서(가운데) — 왼쪽 🌏 커뮤니티(v344AiLeftTab) · 오른쪽 🎙️ 번역기(#v283CommTab)',
          s1['asstMode'] is True and s1['aiOpen'] is True
          and st_['aiLeft']['vis'] is True and '커뮤니티' in st_['aiLeft']['txt'] and st_['aiLeft']['ico'] == '🌏'
          and st_['asstRight']['vis'] is True and '번역기' in st_['asstRight']['txt'], json.dumps(st_, ensure_ascii=False)[:380])
    s2 = A['asstComm']; st2 = s2['tabs']
    check('PW 390 비서 기본 모드: 커뮤니티(왼쪽 끝) — 왼쪽 잠김 · 오른쪽 🧳 비서 탭',
          s2['commOpen'] is True and st2['commRight']['vis'] is True and '비서' in st2['commRight']['txt'] and st2['commRight']['ico'] == '🧳'
          and st2['commLeft']['vis'] is False and st2['aiLeft']['vis'] is False, json.dumps(st2, ensure_ascii=False)[:360])
    s3 = A['asstBack']
    check('PW 390 비서 기본 모드: 커뮤니티 오른쪽 🧳 비서 탭 → 비서(가운데)로 복귀',
          s3['commOpen'] is False and s3['aiOpen'] is True and s3['tabs']['aiLeft']['vis'] is True and '커뮤니티' in s3['tabs']['aiLeft']['txt'], json.dumps(s3['tabs'], ensure_ascii=False)[:300])
    s4 = A['asstTrEnd']; st4 = s4['tabs']
    check('PW 390 비서 기본 모드: 번역기(오른쪽 끝) — 왼쪽 🧳 비서 탭 · 오른쪽 잠김(#swipeHintRight 안 보임) · 🤖 AI 대화 오른쪽 아래 탭',
          s4['aiOpen'] is False and st4['commTab']['vis'] is True and '비서' in st4['commTab']['txt'] and st4['commTab']['ico'] == '🧳'
          and st4['trTab']['vis'] is False and st4['aiTab']['vis'] is True and st4['aiTab']['R']['l'] >= 340, json.dumps(st4, ensure_ascii=False)[:360])
    s5 = A['asstAgain']
    check('PW 390 비서 기본 모드: 번역기 왼쪽 🧳 비서 탭 → 비서(가운데) 다시 열림',
          s5['aiOpen'] is True and s5['tabs']['aiLeft']['vis'] is True and '커뮤니티' in s5['tabs']['aiLeft']['txt'], json.dumps(s5['tabs'], ensure_ascii=False)[:260])
    check('PW 390: pageerror 0 · 브라우저 오류 기록 0', len(A['perrs']) == 0 and not m['errs'] and not b0['errs'], str(A['perrs']))

    # ---------- 판정 B ----------
    for k, v in BL.items():
        mm = v['main']; bb = v['board']
        ww = int(k.split('-')[0])
        ok_tabs = mm['tabs']['commTab']['vis'] is True and mm['tabs']['aiTab']['vis'] is True and mm['tabs']['trTab']['vis'] is True
        check('PW %s: 첫 화면 탭(🌏 커뮤니티·‹ 비서·AI 대화) · 헤더/사이드/하단 바/런처 겹침 0 · 화면 안' % k,
              ok_tabs and all(x == 0 for x in mm['overlaps'].values()) and mm['inView'] is True and mm['launcher']['vis'] is True, str(mm['overlaps'])[:200])
        check('PW %s: 자유게시판 — 제목 · 칩 · 시드 20개 · 헤더 버튼이 화면 밖으로 안 넘침' % k,
              bb['title'] == '🗣️ 자유게시판' and bb['chipCount'] >= 12 and bb['seedCount'] == 20
              and all(x['R']['r'] <= ww and x['R']['l'] >= 0 for x in bb['ph']), str([ (x['id'], x['R']) for x in bb['ph']])[:240])
        check('PW %s: pageerror 0' % k, len(v['errs']) == 0, str(v['errs']))

    # ---------- 판정 C (오프라인) ----------
    c0 = C['board']
    check('PW 390 오프라인: /community 실패해도 시드 20개 + 로컬 내 글 그대로 표시 (옛 seed-board-1 은 정리)',
          c0['seedCount'] == 20 and len(c0['allIds']) == 21 and 'seed-board-1' not in c0['allIds'],
          str(c0['allIds'])[:260])
    check('PW 390 오프라인: 로컬 글 도시(치앙마이) 칩 포함 · 시드 칩도 그대로',
          any('치앙마이' in c['t'] for c in c0['chips']) and any(c['f'] == 'k:tokyo' for c in c0['chips']) and any(c['f'] == 'all' for c in c0['chips']), str([c['t'] for c in c0['chips']])[:260])
    check('PW 390 오프라인: 내 글에만 🗑️ 삭제 버튼 노출 (시드에는 없음) · 삭제 확인창 → 삭제 후 로컬·목록에서 사라지고 시드 20개 유지',
          len(c0['delBtns']) == 1 and c0['seedDel'] == 0 and C['confirmOpen'] is True and len(C['afterDel']['delBtns']) == 0
          and C['afterDel']['seedCount'] == 20 and C['localLeft'] == 0 and len(C['afterDel']['allIds']) == 20,
          'del %s -> %s left %s all %s' % (c0['delBtns'], C['afterDel']['delBtns'], C['localLeft'], C['afterDel']['allIds']))
    check('PW 390 오프라인: 시드 상세 보기 정상 동작 (도쿄 시드 v354-seed-tyo-exit)', 
          C['detail']['open'] is True and '도쿄' in (C['detail']['head'] or '') and '지하철' in (C['detail']['body'] or ''), str(C['detail'])[:200])
    check('PW 390 오프라인: pageerror 0', len(C['perrs']) == 0, str(C['perrs']))
except Exception as exc:  # noqa: BLE001
    check('PW 실브라우저 섹션 실행', False, '예외: ' + str(exc)[:250])

print('\n=== v344 checks: %d개 · PASS %d · FAIL %d ===' % (checks[0], checks[0] - len(fails), len(fails)))
print('SHOTS: ' + SHOTS)
if fails:
    print('FAIL 목록: ' + ', '.join(fails))
    sys.exit(1)
print('ALL_PASS %d checks' % checks[0])
