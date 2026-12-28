#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v378 검사 — June bee v379 (1.0.182 / versionCode 382)
  ① BeeChat 하단 탭 안 읽은 숫자 분리 — 채팅(1:1) / 단체방 합계
  ② BeeChat 비순환 일직선 스와이프 — 전화 다이얼 ↔ 친구(홈) ↔ 채팅 ↔ 단체방(커뮤니티·동행/번개방) ↔ 자동 예약 ↔ 요청 · 양 끝 정지
     · 자동 예약 탭 = 「업데이트 예정」 안내 뷰 · 친구 오른쪽→왼쪽 스와이프로 BeeChat 닫기 제거
  ③ 앱 전역 뒤로가기 히스토리 스택 (window.jbBackStack) — 중첩 모달/화면 순차 1칸 복귀 · 루트에서만 기존 종료 체인
  ④ 커뮤니티 「일기·코스 공유」 명칭 + 하위 2탭(일기 공유 · AI 코스 공유) + 7개 언어 키
  ⑤ 「베스트 여행기」 → 「추천 여행지」 2탭(추천 여행지 유저 작성 + 사진 첨부/압축/미리보기/삭제/확대 · AI 코스 자동 연동)
  ⑥ 일기 스튜디오 — 직접 쓰기 「디자인 선택」(바탕지 2단 폴더 · 글씨체 · 글씨 색 · 미리보기 · 선택 칩)
     · AI 일기 자유 편집 블록(텍스트 추가·끌기 / 롱프레스 스타일 툴바 / 사진 회전·크기·이동 / LS 저장·재열람 유지)
     · 동영상 첨부(썸네일+재생) · 항공권 마스킹테이프 스티커 · 무료 9:16 쇼츠(사진 파일로 저장 / 영상 파일로 저장)
     · 신규 UI 문구 이모지 없이 깔끔하게
  ⑦ APK — arm64 .so 6/6 16KB · badging 378/1.0.182 · zipalign · v378 모듈 포함
  실행: LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v378_qa_diary_studio_recs_badges_swipe_back.py
"""
import base64, datetime, glob, hashlib, json, os, re, struct, subprocess, sys, zipfile
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MOD_DIR = os.path.join(ROOT, 'modules')
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android/app/src/main/assets')
SHOTS = '/workspace/work/v378-shots'
os.makedirs(SHOTS, exist_ok=True)
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
APK = '/workspace/work/june-bee-v382-1.0.182-debug.apk'
KOT_DIR = os.path.join(ROOT, 'android/app/src/main/java/com/junseongwon/translatorvoice')
LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]')
EMOJI = re.compile('[\U0001F000-\U0001FAFF\u2600-\u26FF\u2700-\u27BF\uFE0F\u200D]')

# 작은 테스트 사진(PNG) · 테스트 동영상(webm, 64x64 1초 빨강)
PNG_B64 = 'iVBORw0KGgoAAAANSUhEUgAAAAgAAAAICAYAAADED76LAAAAFklEQVQoU2P8z8Dwn4EIwDiqkGHAKAQAKgYF/2vY2z8AAAAASUVORK5CYII='
WEBM_B64 = 'GkXfo59ChoEBQveBAULygQRC84EIQoKEd2VibUKHgQJChYECGFOAZwEAAAAAAALuEU2bdLpNu4tTq4QVSalmU6yBoU27i1OrhBZUrmtTrIHWTbuMU6uEElTDZ1OsggEyTbuMU6uEHFO7a1OsggLY7AEAAAAAAABZAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAVSalmsCrXsYMPQkBNgIxMYXZmNjMuMS4xMDJXQYxMYXZmNjMuMS4xMDJEiYhAj0AAAAAAABZUrmvXrgEAAAAAAABO14EBc8WIDDyHCpQJcfucgQAitZyDdW5kiIEAhoVWX1ZQOIOBASPjg4QF9eEA4JCwgUC6gUCagQJVsIRVuYEBVe6BAOwBAAAAAAAAAgAAElTDZ/pzc59jwIBnyJlFo4dFTkNPREVSRIeMTGF2ZjYzLjEuMTAyc3PVY8CLY8WIDDyHCpQJcftnyKBFo4dFTkNPREVSRIeTTGF2YzYzLjEuMTAyIGxpYnZweGfIoUWjiERVUkFUSU9ORIeTMDA6MDA6MDEuMDAwMDAwMDAwAB9DtnVBIeeBAKPEgQAAgNADAJ0BKkAAQAAARwiFhYiFhIgCAgJ1qgP4A/oCBxpGRgFwx0hLxAD+/W7z/+OZNzDE/45t//FhPA4oyP/xUQCjloEAZADRAQABEBAAGAAYWC/0AAiOgACjloEAyADRAQABEBAAGAAYWC/0AAiOgACjloEBLADRAQABEBAAGAAYWC/0AAiOgACjloEBkADRAQABEBAAGAAYWC/0AAiOgACjloEB9ADRAQABEBAAGAAYWC/0AAiOgACjloECWADRAQABEBAAGAAYWC/0AAiOgACjloECvADRAQABEBAUYABhYL/QACI6AACjloEDIADRAQABEBAAGAAYWC/0AAiOgACjloEDhADRAQABEBAAGAAYWC/0AAiOgAAcU7trkbuPs4EAt4r3gQHxggGx8IED'
TEST_PNG = os.path.join(SHOTS, 'v378_test.png')
TEST_WEBM = os.path.join(SHOTS, 'v378_test.webm')

PASS = 0; FAIL = 0; FAILED = []
def check(name, cond, detail=''):
    global PASS, FAIL
    if cond:
        PASS += 1; print('  OK   ' + name)
    else:
        FAIL += 1; FAILED.append(name); print('  FAIL ' + name + ('   ' + str(detail)[:700] if detail != '' else ''))
def mod(f): return open(os.path.join(MOD_DIR, f), encoding='utf-8').read()
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()

html = open(INDEX, encoding='utf-8').read()
NOTICES = mod('notices.js'); GEMS = mod('v347-gems.js')
GRADLE_TXT = open(os.path.join(ROOT, 'android/app/build.gradle.kts'), encoding='utf-8').read()
CH3 = mod('ch3-messenger.js'); V366EXIT = mod('v366-exit.js')
V378B = mod('v378-beechat.js'); V378C = mod('v378-community.js'); V378D = mod('v378-diary-studio.js'); V378BS = mod('v378-backstack.js')
V234 = mod('v234-drawer.js'); JB215I = mod('jb215-i18n.js')

def i18n_rows_complete(src, start_marker):
    """T = { ... } 블록 안 각 말줄임 키 행에 7개 언어 키가 모두 있는지"""
    i = src.find(start_marker)
    if i < 0: return False, 'no-marker'
    j = src.find('\n  };', i)
    blk = src[i:j if j > 0 else i + 40000]
    rows = re.findall(r"\n\s+(\w+): \{[^\n]*\}", blk)
    bad = []
    for key in rows:
        m = re.search(r"\n\s+" + re.escape(key) + r": \{([^\n]*)\}", blk)
        seg = m.group(1) if m else ''
        if not all(re.search(r"(?<![\w])" + lg + r":\s*'", seg) for lg in LANGS):
            bad.append(key)
    return (len(rows) > 0 and bad == []), ('rows=%d bad=%s' % (len(rows), bad[:8]))

# ============================================================
print('\n[⓪ 버전 1.0.182 / 378 · index 용량 · 미러 · esprima · 로더 · 공지 · 정적]')
# ============================================================
check('⓪-1 build.gradle.kts versionCode 382 · versionName "1.0.182" · useLegacyPackaging = false',
      re.search(r'versionCode\s*=\s*382\b', GRADLE_TXT) is not None and 'versionName = "1.0.182"' in GRADLE_TXT and 'useLegacyPackaging = false' in GRADLE_TXT)
idx_bytes = os.path.getsize(INDEX)
check('⓪-2 index.html 버전 — 1.0.182 푸터 2곳 · V265_VERSION 178/378 · ver 폴백 178 · 용량 ≤ 4,290,000 B (%d B)' % idx_bytes,
      html.count('June bee Version 1.0.182') == 2 and "var V265_VERSION = '1.0.' + '182', V265_VERSION_CODE = 382;" in html
      and "if(!ver) ver = '1.0.' + '182';" in html and '1.0.177' not in html and idx_bytes <= 4290000)
check('⓪-3 v160 appVersion 1.0.182 (7개) · v349 verFallback 1.0.182 · v342 오류보고 1.0.182/378',
      mod('v160-i18n.js').count('June bee Version 1.0.182') == 7 and 'June bee Version 1.0.182' in mod('v349-fixes.js')
      and "var VERSION = '1.0.182', VERSION_CODE = 382;" in mod('v342-beechat-error-report.js'))
check('⓪-4 v378 모듈 4종 존재 · 내보내기 (jb378Beechat·jb378Community·jb378DiaryStudio·jbBackStack) · version 378',
      all(os.path.exists(os.path.join(MOD_DIR, f)) for f in ['v378-beechat.js', 'v378-community.js', 'v378-diary-studio.js', 'v378-backstack.js'])
      and 'window.jb378Beechat' in V378B and 'window.jb378Community' in V378C and 'window.jb378DiaryStudio' in V378D
      and 'window.jbBackStack' in V378BS and 'var VERSION = 378;' in V378B and 'var VERSION = 378;' in V378C
      and 'var VERSION = 378;' in V378D and 'var VERSION = 378;' in V378BS)
check('⓪-5 index.html 인라인 추가 0 — modules/v378 직접 <script> 태그 없음 · v347-gems v378-loader (순서 · async=false · data-v378-mod)',
      'modules/v378' not in html and 'v378-loader' in GEMS
      and "var files = ['v378-beechat.js', 'v378-community.js', 'v378-diary-studio.js', 'v378-backstack.js'];" in GEMS
      and "sc.setAttribute('data-v378-mod', files[i]);" in GEMS and 'sc.async = false;' in GEMS)
mism = []
for f in ['index.html'] + ['modules/' + x for x in sorted(os.listdir(ASSETS + '/modules')) if x.endswith('.js')]:
    rp = os.path.join(ROOT, f); ap = os.path.join(ASSETS, f)
    if not os.path.exists(ap) or not os.path.exists(rp) or sha(rp) != sha(ap): mism.append(f)
check('⓪-6 assets 미러 해시 일치 (index.html + modules/*.js)', mism == [], mism[:4])
try:
    import esprima
    bad_syn = []
    for f in sorted(os.listdir(MOD_DIR)):
        if not f.endswith('.js'): continue
        try: esprima.parseScript(open(os.path.join(MOD_DIR, f), encoding='utf-8').read())
        except Exception as e: bad_syn.append((f, str(e)[:80]))
    check('⓪-7 esprima ES5 구문 검사 — modules/*.js 전체 OK', bad_syn == [], bad_syn[:4])
except Exception as e:
    check('⓪-7 esprima ES5 구문 검사', False, str(e))

# 공지 — v378 카드(이모지 없음) 7개 국어 맨 위 · 바로 아래 v377 카드
mb = re.search(r"noticeBody:\s*\{(.*)\}\s*;\n", NOTICES, re.S)
mko = re.search(r"ko:'(.*?)',\s*en:'", mb.group(1), re.S) if mb else None
nb = mko.group(1) if mko else ''
ok7 = True; det7 = []
ttls = [('ko', 'June bee v382 업데이트'), ('en', 'June bee v382 Update'), ('ja', 'June bee v382 アップデート'),
        ('zh', 'June bee v382 更新'), ('th', 'June bee v382 อัปเดต'), ('vi', 'June bee v382 cập nhật'), ('es', 'June bee v382 actualización')]
for lg, ttl in ttls:
    mm = re.search(r"(?<![\w])" + lg + r":'((?:[^'\\]|\\.)*)'", mb.group(1), re.S) if mb else None
    if not mm or not mm.group(1).startswith('<div class="ncard"><b class="nttl">' + ttl + '</b>'):
        ok7 = False; det7.append(lg + ':top'); continue
    head = mm.group(1).split('</div>', 1)[0]
    if EMOJI.search(head): ok7 = False; det7.append(lg + ':emoji')
    if lg != 'ko' and HANGUL.search(head): ok7 = False; det7.append(lg + ':hangul')
    if not mm.group(1).split('</div>', 1)[1].startswith('<div class="ncard"><b class="nttl">June bee v381'):
        ok7 = False; det7.append(lg + ':2nd')
check('⓪-8 notices.js 최상단 v378 공지 7개 국어 · v378 카드 이모지 0 · 비한국어 한글 0 · 바로 아래 v377 카드',
      ok7 and '개인 API 키' in nb and 'AI 튜터' in nb and '다시 번역' in nb and 'AI 일기' in nb and 'AI 코스' in nb, det7)
# 7개 국어 키 완결성
okb, db = i18n_rows_complete(V378B, 'var STR = {'); okc, dc = i18n_rows_complete(V378C, 'var T = {'); okd, dd = i18n_rows_complete(V378D, 'var T = {')
check('⓪-9 7개 언어 i18n 키 — v378-beechat STR · v378-community T · v378-diary-studio T (ko/en/ja/zh/th/vi/es 모두)',
      okb and okc and okd, (db, dc, dd))
# 이모지 최소화(2026-12-27 확정) — 신규 UI 라벨(ko)에 이모지 없음
emo_hits = []
for src, mk, nm in [(V378B, 'var STR = {', 'beechat STR'), (V378C, 'var T = {', 'community T'), (V378D, 'var T = {', 'diary T')]:
    i = src.find(mk); j = src.find('\n  };', i); blk = src[i:j]
    for m in re.finditer(r"ko:\s*'([^']*)'", blk):
        if EMOJI.search(m.group(1)): emo_hits.append((nm, m.group(1)[:40]))
for m in re.finditer(r"<div class=\"ncard\"><b class=\"nttl\">June bee v382 업데이트</b><span class=\"ntx\">([^<]*)</span>", NOTICES):
    if EMOJI.search(m.group(1)): emo_hits.append(('notice ko', m.group(1)[:40]))
check('⓪-10 신규 UI 라벨 이모지 최소화 — v378-beechat/community/diary ko 라벨 · v378 공지에 이모지 0 (기능 아이콘 ✕·▶·선택적 이모지 픽커만 허용)',
      emo_hits == [], emo_hits[:5])

# ① BeeChat 배지 분리 (정적)
check('①-1 ch3-messenger — roomUnreadSplit(accepted && !left · group→grp / dm→dm) · 채팅 탭 un.dm · 단체방 탭 un.grp (하드코딩 0 제거)',
      'function roomUnreadSplit()' in CH3 and 'var un = roomUnreadSplit();' in CH3
      and 't(\'tabChats\'), un.dm' in CH3 and 't(\'tabGroups\'), un.grp' in CH3
      and "tabBtn('groups', svgIcon('groups'), t('tabGroups'), 0, false)" not in CH3)
# ② 일직선 스와이프 (정적)
check('②-1 v378-beechat — SEQ 7칸 닫힌 일직선 · 양 끝 정지(target null) · |dx|>=50 · |dx|>|dy|*1.5 · 800ms · 입력칸/시트/가로스크롤 제외',
      "var SEQ = ['dial', 'friends', 'chats', 'groups:comm', 'groups:meet', 'autoreserve', 'requests'];" in V378B
      and 'function target(from, dx)' in V378B and 'var ni = i + (dx < 0 ? 1 : -1);' in V378B and "if (ni < 0 || ni >= SEQ.length) return '';" in V378B
      and 'MAXMS = 800' in V378B and 'THRESH = 50' in V378B and 'RATIO = 1.5' in V378B
      and 'input,textarea,select,[contenteditable' in V378B and '.ch3-sheet,.ch3-sheet-wrap,.ch3-room,.ch3-msgs,.ch3-composer,#v366Sheet' in V378B
      and 'function inHorizScroller' in V378B)
check('②-2 자동 예약 탭 = 「업데이트 예정」 안내 뷰 (autoReserveSoonTitle/Desc 7개 언어) · switchTab autoreserve 가 토스트만 띄우지 않음',
      'function autoReserveHtml()' in CH3 and 'v378AutoSoon' in CH3 and "state.tab === 'autoreserve'" in CH3
      and 'autoReserveSoonTitle' in CH3 and 'autoReserveSoonDesc' in CH3 and 'autoReserveSoonTitle' in V378B
      and "if (tab === 'autoreserve') {" in CH3 and "state.tab = 'autoreserve'; state.view = 'tabs';" in CH3
      and "toast(t('autoReserveSoon'))" not in CH3 and "if (state.tab === 'autoreserve') return autoReserveHtml();" in CH3)
check('②-3 v366-exit — BeeChat 오른쪽→왼쪽 스와이프 닫기(exitToBase) 제거 · 닫기는 ✕·하드웨어 뒤로가기만',
      'dx <= -60' not in V366EXIT and 'exitToBase()' not in V366EXIT.split('function swMove')[1].split('function wireSwipe')[0]
      and 'v378 ②: BeeChat 닫기는 좌상단 ✕' in V366EXIT)
# ③ 뒤로가기 스택 (정적)
check('③-1 v378-backstack — window.jbBackStack(push·pop·clear·size·goBack) · jbHandleBack 래퍼(__v378bs) · tick 이 다른 모듈의 재래핑 시 다시 바깥에 · 다이얼 안쪽 탭은 칸으로 세지 않음',
      'function push(s)' in V378BS and 'function pop()' in V378BS and 'function clear()' in V378BS and 'function size()' in V378BS
      and 'w.__v378bs = true;' in V378BS and "if (window.jbHandleBack && !window.jbHandleBack.__v378bs) installBack();" in V378BS
      and 'function restore(target)' in V378BS and '전화 다이얼 안쪽 4탭' in V378BS and 'v276CommModal' in V378BS and 'ch3Visible' in V378BS)
# ④ 커뮤니티 탭 (정적)
check('④-1 v378-community — 공유 탭 이름 「일기·코스 공유」 · 하위 2탭 [일기 공유, AI 코스 공유] (role=tab) · 내 일기로 저장 라벨 · AI 코스만 거르기',
      "tabShare: { ko: '일기·코스 공유'" in V378C and "shareSubDiary: { ko: '일기 공유'" in V378C and "shareSubCourse: { ko: 'AI 코스 공유'" in V378C
      and 'data-v378-ssub="diary" role="tab"' in V378C and 'data-v378-ssub="course" role="tab"' in V378C
      and "saveToMyDiary: { ko: '내 일기로 저장'" in V378C and 'function paintShareSub()' in V378C and 'v288AiBadge' in V378C)
check('④-2 공유 상위·하위 스와이프 연동 — 하위 탭도 [role=tablist] + button[role=tab] (v377-swipe 가 인식) · 끝 칸이면 상위 그룹 폴백',
      "bar.setAttribute('role', 'tablist')" in V378C and 'role="tab"' in V378C and 'function setShareSub' in V378C and 'function setBestTab' in V378C)
# ⑤ 추천 여행지 (정적)
check('⑤-1 「추천 여행지」 7개 언어 — index v276Best · v234-drawer v328Best · jb215-i18n q_v288BestTrip · v276BestHint 런타임 교체',
      "v276Best:{ko:'추천 여행지'" in html and "v328Best:{ko:'추천 여행지'" in V234 and "q_v288BestTrip:{ko:'추천 여행지'" in JB215I
      and "recTitle: { ko: '추천 여행지'" in V378C and "recTabPlaces: { ko: '추천 여행지'" in V378C and "recTabCourses: { ko: 'AI 코스'" in V378C
      and 'jb276.i18n.v276Best' in V378C)
check('⑤-2 추천 여행지 작성 폼 + 사진 첨부/압축/미리보기/삭제/확대 + 좋아요 · 내 코스에 담기 · LS jb378_recs_v1',
      'id="v378RecPhotoInput" accept="image/*"' in V378C and 'id="v378RecPhotoPrev"' in V378C and 'id="v378RecPhotoDel"' in V378C
      and "lb.id = 'v378RecLightbox'" in V378C and 'function compressPhoto(file, cb)' in V378C and 'jb378_recs_v1' in V378C
      and 'data-v378-reclike' in V378C and 'data-v378-reccourse' in V378C and 'data-v378-recdel' in V378C
      and 'city' in V378C and 'reason' in V378C and 'tip' in V378C)
check('⑤-3 추천 여행지 안 「AI 코스」 탭 = 일기·코스 공유 AI 코스 자동 연동 — #v276BestList 재사용(jb276.bestPaint) · 별도 저장 0 (이중 저장 금지)',
      'function paintBestTabs()' in V378C and 'jb276.bestPaint()' in V378C and "el('v276BestList')" in V378C
      and 'v276BestList' in V378C and '.v288AiBadge' in V378C and '[data-v288-save-course]' in V378C and "jb378_course" not in V378C)
# ⑥ 일기 스튜디오 (정적)
check('⑥-1 v378-diary-studio — 직접 쓰기 디자인 선택 패널 (바탕지 2단 폴더 jb376Themes.CATS/THEMES · 글씨체 6 · 글씨 색 · 실시간 미리보기 · 선택 칩 · 내부 스크롤)',
      'function ensureDesignPanel()' in V378D and "p.id = 'v378DesignPanel'" in V378D and 'jb376Themes' in V378D
      and 'jb376Themes.CATS' in V378D and 'jb376Themes.THEMES' in V378D and 'id="v378DpPreview"' in V378D and 'id="v378DpChips"' in V378D
      and 'id="v378DpFontRow"' in V378D and 'id="v378DpColorRow"' in V378D
      and 'overscroll-behavior:contain' in V378D and 'touch-action:pan-y' in V378D and '#v378DesignPanel>*{flex:0 0 auto}' in V378D)
check('⑥-2 AI 일기 자유 편집 블록 — 빈 곳 탭 글씨 추가(#v378TextPop) · 롱프레스 스타일 툴바(#v378BlkBar: 크기·글씨체·색상·삭제·선택적 이모지) · 사진 회전(#v378BlkRot)/크기(#v378BlkScale)/핀치/끌기 · day.blocks 저장',
      'function openTextPop' in V378D and "pop.id = 'v378TextPop'" in V378D and 'function openBlockBar' in V378D
      and 'id="v378BlkRot"' in V378D and 'id="v378BlkScale"' in V378D and 'data-v378-bsz' in V378D and 'data-v378-bfont' in V378D
      and 'data-v378-bcolor' in V378D and 'data-v378-bdel' in V378D and 'data-v378-bemoji' in V378D and 'onLayerTouchMove' in V378D
      and 'cur.day.blocks = edit.blocks.slice();' in V378D and 'function persistBlocks' in V378D)
check('⑥-3 동영상 첨부 — #v265DiaryInput·#v312DiaryPhotoInput accept="image/*,video/*" · 대표 프레임 썸네일 + ▶ 재생 배지 · 탭 재생(#v378VideoPlay) · 블록 video 타입',
      "di.setAttribute('accept', 'image/*,video/*')" in V378D and "dpi.setAttribute('accept', 'image/*,video/*')" in V378D
      and 'function videoPosterFromFile' in V378D and 'v378Play' in V378D and 'function playVideo' in V378D and "ov.id = 'v378VideoPlay'" in V378D
      and "bb.type === 'video'" in V378D and 'id="v378WriteMediaInput" accept="image/*,video/*"' in V378D)
check('⑥-4 항공권 마스킹테이프 스티커 — 금고 메타 jb169_vault_meta_v1 ticket/eticket 읽어 자동 배치 · 반투명 .v378Tape · 이동/삭제 · 쇼츠 캔버스에도 등장',
      "lsGet('jb169_vault_meta_v1'" in V378D and 'function ticketInfo()' in V378D and "type: 'ticket'" in V378D
      and 'class="v378Tape"' in V378D and 'function drawTicketOnCanvas' in V378D and 'BOARDING PASS' in V378D)
check('⑥-5 무료 9:16 쇼츠 — Canvas 360x640 + captureStream + MediaRecorder(유료 영상 API 없음) · BGM 선택(Web Audio) · 켄번즈 줌/팬 · 전환/필터 · 다운로드 2버튼 분리(사진 파일로 저장 / 영상 파일로 저장)',
      'SHORT_W = 360, SHORT_H = 640' in V378D and 'captureStream' in V378D and 'MediaRecorder' in V378D and 'function playBgm' in V378D
      and 'function drawShortsFrame' in V378D and 'zoom = 1.06 + 0.10 * p' in V378D and 'id="v378ShortsPhotoBtn"' in V378D
      and 'id="v378ShortsVideoBtn"' in V378D and "savePhoto: { ko: '사진 파일로 저장'" in V378D and "saveVideo: { ko: '영상 파일로 저장'" in V378D
      and 'savePngToGallery' in V378D and 'fetch(' not in V378D and 'XMLHttpRequest' not in V378D)
check('⑥-6 직접 쓰기 저장 = v375 동작 유지 + design·media 저장 (jb375 myDiaryLoad/Save · 공유 시 jb276.diarySubmit) · 내 일기 카드에 디자인/미디어 반영',
      'function submitDirectDiary()' in V378D and 'jb375.myDiaryLoad' in V378D and 'jb375.myDiarySave' in V378D
      and 'jb276.diarySubmit' in V378D and 'function decorateMyList()' in V378D and 'design: { paper: directDesign.paper, font: directDesign.font, color: directDesign.color }' in V378D)

# ============================================================
# 라이브 (Chromium headless 390x844 · AndroidBridge mock)
# ============================================================
BRIDGE = r"""
(() => {
  window.__hapticCalls = []; window.__vib = [];
  try { navigator.vibrate = function(p){ window.__vib.push(p); return true; }; } catch(e){}
  const base = {
    ping: () => 'ok', isOnline: () => true, hasMicPermission: () => true, getAudioRoute: () => JSON.stringify({route:'SPEAKER'}),
    isDebugBuild: () => true, isIgnoringBatteryOptimizations: () => true, loadAllPrefs: () => '{}', savePref: () => true, appToken: () => 'apptok_v378',
    pinMessengerShortcut: () => 'ok', savePngToGallery: () => 'ok', beechatNotifMode: () => 'sound', beechatNotifSound: () => 'clean', beechatAllNotify: () => true,
    beechatGoogleClientId: () => '', beechatFcmToken: () => '', beechatPushDrain: () => '[]', getAudioDiag: () => '{}', beechatPreviewSound: () => true,
    beechatTestNotification: () => true, hasNotificationPermission: () => true, requestNotificationPermission: () => true,
    hapticFeedback: (k) => { window.__hapticCalls.push(k); return true; },
    contactsPermStatus: () => 'granted', requestContactsPermission: () => 'requested',
    contactsJson: () => JSON.stringify([]), saveContact: () => true, shareToApp: () => 'ok', shareText: () => 'ok', copyText: () => true
  };
  window.AndroidBridge = new Proxy(base, { get(t, p){ if (p in t) return t[p]; if (typeof p === 'string' && p.startsWith('__')) return undefined; return function(){ return ''; }; } });
  window.AndroidNative = { ok: true, tts: true, sr: true, translate: true };
  window.__jb375GateBypass = 1;
  window.__v378Swipe = function(x0, y0, x1, y1){
    function mk(type, x, y, target){
      var t = new Touch({ identifier: Date.now() % 100000, target: target, clientX: x, clientY: y });
      var ev = new TouchEvent(type, { bubbles: true, cancelable: true, touches: type === 'touchend' ? [] : [t], targetTouches: type === 'touchend' ? [] : [t], changedTouches: [t] });
      target.dispatchEvent(ev);
    }
    var s = document.elementFromPoint(x0, y0) || document.body;
    var e = document.elementFromPoint(x1, y1) || s;
    mk('touchstart', x0, y0, s); mk('touchend', x1, y1, e);
  };
})();
"""
INIT = ("try{localStorage.setItem('ui_lang_v1','ko');localStorage.setItem('jb371_screen_main_v1','assistant');localStorage.setItem('jb371_screen_left_v1','community');"
        "localStorage.setItem('jb180_seen_v1','1');localStorage.setItem('jb271_tr_manual_done','1');localStorage.setItem('jb271_as_manual_done','1');localStorage.setItem('jb271_asst_manual_done','1');"
        "localStorage.setItem('jb265_first_seen_v1','1');localStorage.setItem('jb265_first_notice_v1','1');localStorage.setItem('jb310_coach_done_v1','1');localStorage.setItem('jb310_coach_n_v1','3');localStorage.setItem('ai_onboard_done_v1','1');localStorage.setItem('jb382_nudge_done','1');"
        "localStorage.setItem('jb342_qr_hint_v1','1');localStorage.setItem('jb323_mock_ch3','1');localStorage.setItem('jb_ch3_mock_v1','1');localStorage.setItem('ai_key_gemini','x');}catch(e){}")
URL = 'file://' + INDEX

os.makedirs(SHOTS, exist_ok=True)
open(TEST_PNG, 'wb').write(base64.b64decode(PNG_B64))
try:
    wb = base64.b64decode(WEBM_B64)
    open(TEST_WEBM, 'wb').write(wb)
except Exception:
    pass
TODAY_K = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).strftime('%Y-%m-%d')

def J(pg, s): return pg.evaluate(s)
def JS(pg, s):
    r = pg.evaluate(s)
    try: return json.loads(r) if isinstance(r, str) else r
    except Exception: return r

with sync_playwright() as p:
    env = dict(os.environ); env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    browser = p.chromium.launch(headless=True, env=env, executable_path=EXE if os.path.exists(EXE) else None)

    def new_ctx(extra_init=''):
        ctx = browser.new_context(viewport={'width': 390, 'height': 844}, timezone_id='Asia/Seoul')
        ctx.add_init_script(BRIDGE); ctx.add_init_script(INIT)
        if extra_init: ctx.add_init_script(extra_init)
        ctx.route('**/*', lambda r: r.continue_() if r.request.url.startswith('file://') else r.abort())
        pg = ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:400]))
        pg.goto(URL); pg.wait_for_timeout(4200)
        return ctx, pg, errs

    TAB_BADGES = """() => JSON.stringify(Array.from(document.querySelectorAll('#ch3Tabs5 .ch3-tab')).map(b => ({ tab: b.getAttribute('data-tab'), on: b.classList.contains('on'), n: (b.querySelector('.ch3-badge')||{}).textContent || '0' })))"""
    def badges(pg):
        return {x['tab']: x for x in JS(pg, TAB_BADGES)}

    def ch3_swipe(pg, direction):
        d = 'next' if direction == 'next' else 'prev'
        JS(pg, """() => { const d = document.getElementById('v374Dialer');
            const elx = (d && d.classList.contains('v374DialOpen')) ? d : document.getElementById('ch3Main');
            const r = elx.getBoundingClientRect();
            const x0 = r.left + r.width * 0.8, x1 = r.left + r.width * 0.2, y = r.top + r.height * 0.5;
            if (%s === 'next') window.__v378Swipe(x0, y, x1, y); else window.__v378Swipe(x1, y, x0, y); }""" % ('"next"' if d == 'next' else '"prev"'))
        pg.wait_for_timeout(420)

    # ================================================================
    print('\n[① BeeChat 하단 탭 안 읽은 숫자 분리 · ② 비순환 일직선 스와이프 (라이브)]')
    # ================================================================
    ctx, pg, errs = new_ctx()
    check('⓪-11 부팅 — v378 모듈 4종 로드(순서) · pageerror 0 · 푸터 1.0.182 · jbBackStack/jb378Beechat/jb378Community/jb378DiaryStudio 존재',
          JS(pg, """() => JSON.stringify({ mods: Array.from(document.querySelectorAll('script[data-v378-mod]')).map(s => s.getAttribute('data-v378-mod')),
              bs: !!window.jbBackStack, bc: !!window.jb378Beechat, cm: !!window.jb378Community, ds: !!window.jb378DiaryStudio,
              ver: (document.querySelector('.footver')||{}).textContent || '' })""") == {
              'mods': ['v378-beechat.js', 'v378-community.js', 'v378-diary-studio.js', 'v378-backstack.js'], 'bs': True, 'bc': True, 'cm': True, 'ds': True,
              'ver': 'June bee Version 1.0.182'} and errs == [], errs[:3])

    JS(pg, "() => { window.jbOpenMessenger({ tab: 'friends' }); }"); pg.wait_for_timeout(900)
    b0 = badges(pg)
    check('①-2 기본 목 데이터 — 채팅 탭 배지 1(dm unread) · 단체방 탭 배지 2(rm_bkk) · 친구 0 · 자동 예약 0 (단체방 하드코딩 0 아님)',
          b0.get('chats', {}).get('n') == '1' and b0.get('groups', {}).get('n') == '2' and b0.get('friends', {}).get('n') == '0'
          and b0.get('autoreserve', {}).get('n') == '0' and 'on' in b0.get('friends', {}), b0)
    # 시나리오 주입: 단체방 2 · 채팅 0 (+ 나간 방 5 · 요청 방 4·3 은 제외)
    JS(pg, """() => { const st = JB_CH3_MESSENGER.getState();
      st.rooms = [ { roomId:'d1', type:'dm', name:'A', state:'accepted', left:false, unread:0, muted:false, notify:true, lastAt:Date.now() },
                   { roomId:'g1', type:'group', name:'G1', state:'accepted', left:false, unread:2, muted:false, notify:true, lastAt:Date.now(), memberCount:3 },
                   { roomId:'g2', type:'group', name:'G2', state:'accepted', left:true, unread:5, muted:true, notify:false, lastAt:Date.now(), memberCount:3 },
                   { roomId:'g3', type:'group', name:'G3', state:'request', left:false, unread:4, muted:false, notify:false, lastAt:Date.now(), memberCount:3 },
                   { roomId:'dm_req', type:'dm', name:'B', state:'request', requestFor:'me', left:false, unread:3, muted:false, notify:false, lastAt:Date.now() } ];
      st.tab = 'friends'; st.view = 'tabs'; JB_CH3_MESSENGER.render(); }"""); pg.wait_for_timeout(400)
    b1 = badges(pg)
    check('①-3 단체방 unread 2 · 채팅(1:1) 0 (나간 방 5 · 요청 방 4·3 제외) → 단체방 탭 배지 2 · 채팅 탭 배지 0',
          b1.get('groups', {}).get('n') == '2' and b1.get('chats', {}).get('n') == '0', b1)
    # 시나리오 2: 단체방 0 · 채팅 3
    JS(pg, """() => { const st = JB_CH3_MESSENGER.getState();
      st.rooms = [ { roomId:'d1', type:'dm', name:'A', state:'accepted', left:false, unread:3, muted:false, notify:true, lastAt:Date.now() },
                   { roomId:'g1', type:'group', name:'G1', state:'accepted', left:false, unread:0, muted:false, notify:true, lastAt:Date.now(), memberCount:3 } ];
      JB_CH3_MESSENGER.render(); }"""); pg.wait_for_timeout(400)
    b2 = badges(pg)
    check('①-4 단체방 0 · 채팅 3 → 채팅 탭 배지 3 · 단체방 탭 배지 없음(0)', b2.get('chats', {}).get('n') == '3' and b2.get('groups', {}).get('n') == '0', b2)
    JS(pg, "() => { window.JB_CH3_MESSENGER.resetMock(); window.JB_CH3_MESSENGER.reload(); }"); pg.wait_for_timeout(900)
    JS(pg, "() => { window.jbOpenMessenger({ tab: 'friends' }); }"); pg.wait_for_timeout(700)

    seq_f = []; aview = None
    for _ in range(8):
        ch3_swipe(pg, 'next')
        cur = JS(pg, "() => JSON.stringify({ node: window.jb378Beechat.curNode(), ch3: !document.getElementById('ch3App').hidden, tab: JB_CH3_MESSENGER.getState().tab })")
        seq_f.append(cur)
        if cur['node'] == 'autoreserve' and aview is None:
            aview = JS(pg, """() => { const elx = document.getElementById('v381BookRoot'); return JSON.stringify({ exists: !!elx,
                vis: !!(elx && elx.getClientRects().length > 0), txt: elx ? elx.textContent : '', tab: JB_CH3_MESSENGER.getState().tab,
                on: (document.querySelector('#ch3Tabs5 .ch3-tab[data-tab=autoreserve]')||{classList:{contains:function(){return false;}}}).classList.contains('on') }); }""")
            pg.screenshot(path=os.path.join(SHOTS, 'v378_autoreserve_soon.png'))
    check('②-4 오른쪽→왼쪽 스와이프(다음 칸): 친구 → 채팅 → 커뮤니티 → 동행·번개방 → 자동 예약 → 요청 → (요청 끝 정지)×2',
          [x['node'] for x in seq_f] == ['chats', 'groups:comm', 'groups:meet', 'autoreserve', 'requests', 'requests', 'requests', 'requests']
          and all(x['ch3'] is True for x in seq_f), [x['node'] for x in seq_f])
    check('②-5 자동 예약 탭 — v381 예약 탭으로 리뉴얼 (#v381BookRoot 보임 · 탭 on · 업체 목록)',
          aview is not None and aview['exists'] and aview['vis'] and '예약' in aview['txt'] and '업체' in aview['txt'] and aview['tab'] == 'autoreserve' and aview['on'] is True, aview)
    seq_b = []
    for _ in range(8):
        ch3_swipe(pg, 'prev')
        seq_b.append(JS(pg, "() => JSON.stringify({ node: window.jb378Beechat.curNode(), ch3: !document.getElementById('ch3App').hidden, dial: window.jb378Beechat.isDialOpen() })"))
    check('②-6 왼쪽→오른쪽 스와이프(이전 칸): 요청 → 자동 예약 → 동행·번개방 → 커뮤니티 → 채팅 → 친구 → 전화 다이얼 → (다이얼 끝 정지)×1',
          [x['node'] for x in seq_b] == ['autoreserve', 'groups:meet', 'groups:comm', 'chats', 'friends', 'dial', 'dial', 'dial']
          and seq_b[-1]['dial'] is True and seq_b[4]['ch3'] is True, [x['node'] for x in seq_b])
    ch3_swipe(pg, 'next')
    back_to_friends = JS(pg, "() => JSON.stringify({ node: window.jb378Beechat.curNode(), dial: window.jb378Beechat.isDialOpen(), ch3: !document.getElementById('ch3App').hidden, tab: JB_CH3_MESSENGER.getState().tab })")
    check('②-7 다이얼에서 오른쪽→왼쪽 스와이프 → 친구(홈) 복귀 · 다이얼 닫힘', back_to_friends['node'] == 'friends' and back_to_friends['dial'] is False and back_to_friends['ch3'] is True, back_to_friends)
    ch3_swipe(pg, 'next')
    stay = JS(pg, "() => JSON.stringify({ node: window.jb378Beechat.curNode(), ch3: !document.getElementById('ch3App').hidden })")
    check('②-8 친구에서 오른쪽→왼쪽 스와이프 → 채팅 탭 (v366 의 BeeChat 닫기 미발생 · ch3App 유지)',
          stay['node'] == 'chats' and stay['ch3'] is True and len(errs) == 0, (stay, errs[:2]))
    # 입력칸 스와이프 무시 — 채팅 탭 → 커뮤니티 탭 후 검색/입력이 없으니 다이얼 검색칸에서 확인
    JS(pg, "() => { window.jb375Beep.dialer.open(); }"); pg.wait_for_timeout(500)
    inp_sw = JS(pg, """() => { const inp = document.getElementById('v375DlSearch');
      if (!inp) return JSON.stringify({ ok: false });
      const r = inp.getBoundingClientRect(); const x = r.left + r.width * 0.7, y = r.top + r.height / 2;
      const before = window.jb378Beechat.curNode();
      window.__v378Swipe(x, y, x - 120, y);
      return JSON.stringify({ ok: true, before, after: window.jb378Beechat.curNode(), dial: window.jb378Beechat.isDialOpen() }); }""")
    check('②-9 입력칸(다이얼 검색 #v375DlSearch) 위 스와이프는 무시 — 다이얼 유지(탭 이동 없음)', inp_sw.get('ok') and inp_sw.get('dial') is True and inp_sw.get('before') == inp_sw.get('after'), inp_sw)
    JS(pg, "() => { try { window.jb375Beep.dialer.close(); } catch(e){} }"); pg.wait_for_timeout(400)
    ctx.close()

    # ================================================================
    print('\n[③ 앱 전역 뒤로가기 히스토리 스택 (라이브)]')
    # ================================================================
    CSTATE = """() => JSON.stringify({
      ai: !document.getElementById('aiModal').hidden, comm: !document.getElementById('v276CommModal').hidden,
      panel: (window.jb276 && jb276.state) ? (jb276.state.panel || '') : '',
      ch3: !document.getElementById('ch3App').hidden, tab: (JB_CH3_MESSENGER.getState()||{}).tab, view: (JB_CH3_MESSENGER.getState()||{}).view,
      sheet: (JB_CH3_MESSENGER.getState()||{}).sheet ? String((JB_CH3_MESSENGER.getState()||{}).sheet.type || 'sheet') : '',
      add: (function(){ const a = document.getElementById('v363Add'); return !!(a && !a.hidden); })(), addTab: (window.jb363Add ? jb363Add.tab() : ''), ret: (window.jb363Add ? jb363Add.peekReturnTab() : ''),
      diary: !document.getElementById('v265DiaryModal').hidden, dtab: window.jb375 ? jb375.diarySubNow().top : '', dsub: window.jb375 ? jb375.diarySubNow().dsub : '',
      shareSub: window.jb378Community ? jb378Community.state().shareSub : '', bestTab: window.jb378Community ? jb378Community.state().bestTab : '',
      stack: window.jbBackStack ? jbBackStack.size() : -1 })"""
    def back(pg, wait=850):
        r = pg.evaluate("() => window.jbHandleBack()")
        pg.wait_for_timeout(wait)
        return r

    ctx, pg, errs = new_ctx()
    api = JS(pg, """() => { const s0 = jbBackStack.size(); jbBackStack.clear(); const c = jbBackStack.size();
        return JSON.stringify({ api: ['push','pop','clear','size','goBack','peek'].every(k => typeof jbBackStack[k] === 'function'), c }); }""")
    check('③-2 jbBackStack API (push·pop·clear·size·goBack·peek) · clear() → size 0', api['api'] and api['c'] == 0, api)
    JS(pg, "() => { window.jb175.openAssistant(); }"); pg.wait_for_timeout(600)
    JS(pg, "() => { window.jb356Ch3.openCommunityFromLauncher(); }"); pg.wait_for_timeout(750)
    JS(pg, "() => { window.jb276.panelOpen('share'); }"); pg.wait_for_timeout(550)
    JS(pg, "() => { document.querySelector('#v375DTabs [data-v375-dtab=share]').click(); }"); pg.wait_for_timeout(500)
    JS(pg, "() => { document.querySelector('#v378ShareSubTabs [data-v378-ssub=course]').click(); }"); pg.wait_for_timeout(450)
    JS(pg, "() => { document.querySelector('#v375DTabs [data-v375-dtab=diary]').click(); }"); pg.wait_for_timeout(450)
    JS(pg, "() => { document.querySelector('#v377DiarySubTabs [data-v377-dsub=write]').click(); }"); pg.wait_for_timeout(450)
    JS(pg, "() => { window.jb265.diaryOpen(); }"); pg.wait_for_timeout(650)
    s_top = JS(pg, CSTATE)
    check('③-3 중첩 상태 준비 — 커뮤니티 공유 패널 > 공유 탭 > AI 코스 공유 > 일기 탭 > 직접 쓰기 > AI 일기 모달 · 스택≥6',
          s_top['comm'] and s_top['panel'] == 'share' and s_top['dtab'] == 'diary' and s_top['dsub'] == 'write' and s_top['diary'] is True and s_top['stack'] >= 6, s_top)
    r1 = back(pg); s1 = JS(pg, CSTATE)
    check('③-4 뒤로 1 — AI 일기 모달만 닫고 직전 화면(공유 패널 · 일기 > 직접 쓰기) 유지', r1 is True and s1['diary'] is False and s1['comm'] and s1['panel'] == 'share' and s1['dtab'] == 'diary' and s1['dsub'] == 'write', (r1, s1))
    r2 = back(pg); s2 = JS(pg, CSTATE)
    check('③-5 뒤로 2 — 일기 하위 탭 직접 쓰기 → AI 생성 (한 칸)', r2 is True and s2['panel'] == 'share' and s2['dtab'] == 'diary' and s2['dsub'] == 'ai' and s2['comm'], s2)
    r3 = back(pg); s3 = JS(pg, CSTATE)
    check('③-6 뒤로 3 — 상위 탭 일기 → 일기·코스 공유 (공유 하위 AI 코스 공유 유지)', r3 is True and s3['panel'] == 'share' and s3['dtab'] == 'share' and s3['shareSub'] == 'course' and s3['comm'], s3)
    r4 = back(pg); s4 = JS(pg, CSTATE)
    check('③-7 뒤로 4 — 공유 하위 AI 코스 공유 → 일기 공유', r4 is True and s4['panel'] == 'share' and s4['dtab'] == 'share' and s4['shareSub'] == 'diary' and s4['comm'], s4)
    r5 = back(pg); s5 = JS(pg, CSTATE)
    check('③-8 뒤로 5 — 공유 패널 첫 화면(일기 탭 · 공유 하위 일기 공유) 유지', r5 is True and s5['comm'] and s5['panel'] == 'share' and s5['dtab'] == 'diary' and s5['shareSub'] == 'diary', s5)
    r6 = back(pg); s6 = JS(pg, CSTATE)
    check('③-9 뒤로 6 — 공유 패널 닫힘 → 커뮤니티 격자(panel "")', r6 is True and s6['comm'] and s6['panel'] == '' and s6['stack'] == 1, s6)
    r7 = back(pg); s7 = JS(pg, CSTATE)
    check('③-9b 뒤로 7 — 커뮤니티 닫힘 → 비서 홈(aiModal) · 스택 0', r7 is True and s7['comm'] is False and s7['ai'] is True and s7['stack'] == 0, s7)
    check('③-9c pageerror 0 (뒤로가기 커뮤니티 흐름)', len(errs) == 0, errs[:3])

    # 인앱 ← 버튼 (.v276back) — 스택이 있으면 같은 스택으로 1칸 복귀
    JS(pg, "() => { window.jb356Ch3.openCommunityFromLauncher(); }"); pg.wait_for_timeout(700)
    JS(pg, "() => { window.jb276.panelOpen('share'); }"); pg.wait_for_timeout(550)
    bp = JS(pg, "() => JSON.stringify({ before: jbBackStack.size() })")
    JS(pg, "() => { document.querySelector('.v276back').click(); }"); pg.wait_for_timeout(850)
    after_bp = JS(pg, CSTATE)
    check('③-10 앱 내 ← 버튼(.v276back) — 공유 패널에서 누르면 직전 화면(커뮤니티 격자 panel "")로 1칸 복귀',
          bp['before'] >= 1 and after_bp['comm'] and after_bp['panel'] == '', (bp, after_bp))

    # BeeChat + 친구 추가(QR) + 프로필 편집 시트 — v377 복귀 흐름 통합
    back(pg)  # 커뮤니티 닫기 → 비서
    JS(pg, "() => { window.jbOpenMessenger({ tab: 'friends' }); }"); pg.wait_for_timeout(850)
    JS(pg, "() => { window.jb363Add.open('qr'); }"); pg.wait_for_timeout(500)
    JS(pg, "() => { document.getElementById('v363ProfileEditBtn').click(); }"); pg.wait_for_timeout(650)
    p0 = JS(pg, CSTATE)
    pb1 = back(pg); p1 = JS(pg, CSTATE)
    check('③-11 프로필 편집 시트 위에서 뒤로 → 시트 닫힘 + 친구 추가(QR) 창 복귀 · returnToAdd 소비(peek "")',
          p0['sheet'] == 'profileEdit' and p0['ch3'] and p0['add'] is False and pb1 is True and p1['sheet'] == '' and p1['ch3'] and p1['add'] is True and p1['addTab'] == 'qr' and p1['ret'] == '', (p0, p1))
    pb2 = back(pg); p2 = JS(pg, CSTATE)
    check('③-12 뒤로 한 번 더 → 친구 추가 닫힘 · BeeChat 친구 탭 유지', pb2 is True and p2['add'] is False and p2['ch3'] is True and p2['tab'] == 'friends' and p2['sheet'] == '', p2)
    pb3 = back(pg); p3 = JS(pg, CSTATE)
    check('③-13 뒤로 한 번 더 → BeeChat 닫힘 (비서 홈) · 스택 0', pb3 is True and p3['ch3'] is False and p3['add'] is False and p3['ai'] is True and p3['stack'] == 0, p3)

    # BeeChat 탭 전환 히스토리
    JS(pg, "() => { window.jbOpenMessenger({ tab: 'friends' }); }"); pg.wait_for_timeout(800)
    JS(pg, "() => { document.querySelector('#ch3Tabs5 [data-tab=chats]').click(); }"); pg.wait_for_timeout(550)
    JS(pg, "() => { document.querySelector('#ch3Tabs5 [data-tab=groups]').click(); }"); pg.wait_for_timeout(650)
    JS(pg, "() => { document.querySelector('#ch3Tabs5 [data-tab=autoreserve]').click(); }"); pg.wait_for_timeout(450)
    t0 = JS(pg, CSTATE)
    tb = []
    for _ in range(4):
        rr = back(pg); tb.append((rr, JS(pg, CSTATE)))
    check('③-14 BeeChat 탭 전환 히스토리 — 자동 예약 → 단체방 → 채팅 → 친구 → (닫힘·비서) 순차 1칸 복귀',
          t0['tab'] == 'autoreserve' and [x[1]['tab'] for x in tb[:3]] == ['groups', 'chats', 'friends']
          and all(x[1]['ch3'] is True for x in tb[:3]) and tb[3][1]['ch3'] is False and tb[3][1]['ai'] is True, [(x[0], x[1]['ch3'], x[1]['tab'], x[1]['stack']) for x in tb])
    check('③-15 pageerror 0 (뒤로가기 흐름 전체)', len(errs) == 0, errs[:3])
    ctx.close()

    # 루트(번역기)에서 스택 0 → 기존 체인에 넘겨 false(앱 종료 확인) — MainActivity 가 한 번 더 누르면 종료 토스트
    ctx, pg, errs = new_ctx("try{localStorage.setItem('jb371_screen_main_v1','translator');localStorage.setItem('jb371_screen_left_v1','community');}catch(e){}")
    JS(pg, "() => { try { jbBackStack.clear(); } catch(e){} }"); pg.wait_for_timeout(300)
    root = JS(pg, """() => JSON.stringify({ main: (window.jb371Modes && jb371Modes.state) ? jb371Modes.state().main : '', ai: !document.getElementById('aiModal').hidden,
        comm: !document.getElementById('v276CommModal').hidden, ch3: !document.getElementById('ch3App').hidden, size: jbBackStack.size() })""")
    rroot = pg.evaluate("() => window.jbHandleBack()")
    check('③-16 루트(번역기 화면 · 스택 0)에서 뒤로가기 → 스택은 비었고 기존 체인이 false 반환(한 번 더 누르면 종료 확인 경로로 넘김)',
          root['size'] == 0 and root['ai'] is False and root['comm'] is False and root['ch3'] is False and rroot is False, (root, rroot))
    ctx.close()

    # ================================================================
    print('\n[④ 일기·코스 공유 하위 2탭 · ⑤ 추천 여행지 2탭 + 사진 (라이브)]')
    # ================================================================
    ctx, pg, errs = new_ctx()
    JS(pg, "() => { window.JB_CH3_SESSION = 'sess_v378'; try { localStorage.setItem('jb_ch3_session_v1','sess_v378'); localStorage.setItem('jb_ch3_session','sess_v378'); } catch(e){} }")
    JS(pg, "() => { window.jb175.openAssistant(); }"); pg.wait_for_timeout(550)
    JS(pg, "() => { window.jb356Ch3.openCommunityFromLauncher(); }"); pg.wait_for_timeout(750)
    JS(pg, "() => { window.jb276.panelOpen('share'); }"); pg.wait_for_timeout(550)
    tabs0 = JS(pg, """() => JSON.stringify({ top: Array.from(document.querySelectorAll('#v375DTabs [data-v375-dtab]')).map(x => x.textContent),
        subs: Array.from(document.querySelectorAll('#v377DiarySubTabs [data-v377-dsub]')).map(x => x.textContent),
        asubs: Array.from(document.querySelectorAll('#v377AiSubTabs [data-v377-asub]')).map(x => x.textContent) })""")
    check('④-3 상위 3탭 [일기, AI 코스, 일기·코스 공유] · 일기 하위 [AI 생성, 직접 쓰기, 내 일기] · AI 코스 하위 [AI 코스 생성, 내 코스]',
          tabs0['top'] == ['일기', 'AI 코스', '일기·코스 공유'] and tabs0['subs'] == ['AI 생성', '직접 쓰기', '내 일기'] and tabs0['asubs'] == ['AI 코스 생성', '내 코스'], tabs0)
    JS(pg, "() => { document.querySelector('#v375DTabs [data-v375-dtab=share]').click(); }"); pg.wait_for_timeout(550)
    sh0 = JS(pg, """() => JSON.stringify({ vis: !document.getElementById('v378ShareSubTabs').hidden,
        tabs: Array.from(document.querySelectorAll('#v378ShareSubTabs [data-v378-ssub]')).map(x => x.textContent),
        on: (document.querySelector('#v378ShareSubTabs [data-v378-ssub].on')||{}).textContent || '',
        flt: !document.getElementById('v375TripFilters').classList.contains('v378Hide'), code: !document.getElementById('v276ShareCodeBox').classList.contains('v378Hide'),
        empty: !document.getElementById('v378ShareEmpty').hidden, emptyTxt: document.getElementById('v378ShareEmpty').textContent })""")
    check('④-4 일기·코스 공유 하위 2탭 [일기 공유, AI 코스 공유] 보임 · 첫 칸 일기 공유 on · 필터·공유코드 유지 · 빈 안내',
          sh0['vis'] and sh0['tabs'] == ['일기 공유', 'AI 코스 공유'] and sh0['on'] == '일기 공유' and sh0['flt'] and sh0['code']
          and sh0['empty'] and '아직 공유된 일기가 없어요' in sh0['emptyTxt'], sh0)
    # 로컬 공유 피드 심기 — 일반 일기 1 + AI 코스 1
    JS(pg, """() => { const lo = window.jb276.localLoad();
      lo.diary = [
        { id:'p_d1', kind:'diary', city:'방콕', room:'', title:'일반 공유 일기', body:'방콕 야시장 후기 입니다 정말 재밌었어요 길게 길게 길게 길게 길게 길게', nick:'여행꿀벌', ah:'ah1', at:Date.now()-1000, likes:2, reports:0, hidden:false, replies:[], isAiCourse:false, courseJson:'', shareCode:'' },
        { id:'p_a1', kind:'diary', city:'오사카', room:'', title:'오사카 AI 코스', body:'오사카 2일 코스 공유합니다', nick:'여행꿀벌', ah:'ah2', at:Date.now()-2000, likes:5, reports:0, hidden:false, replies:[], isAiCourse:true, courseJson:'',
          shareCode: window.jb276.shareEncode({ title:'오사카 2일 코스', dest:'오사카', days:[{ day:1, date:'2027-03-01', title:'1일차', area:'오사카', stops:[{ slot:'morning', name:'도톤보리', desc:'먹자', tip:'' }] }] }) } ];
      window.jb276.localSave(lo); window.jb276.paintFeed('diary'); }"""); pg.wait_for_timeout(450)
    JS(pg, "() => { window.jb378Community.paintShareSub(); }"); pg.wait_for_timeout(350)
    sd0 = JS(pg, """() => JSON.stringify({ arts: Array.from(document.querySelectorAll('#v276DiaryList article.v276post')).map(a => ({ t: (a.querySelector('.v276postTtl')||{}).textContent,
        hide: a.classList.contains('v378Hide'), save: (a.querySelector('[data-v377-save-diary]')||{}).textContent || '', course: !!a.querySelector('[data-v288-save-course]') })) })""")
    d_art = [a for a in sd0['arts'] if '일반 공유 일기' in (a['t'] or '')]; a_art = [a for a in sd0['arts'] if '오사카 AI 코스' in (a['t'] or '')]
    check('④-5 일기 공유 탭 — 일반 일기만 보이고(하단 「내 일기로 저장」 버튼) AI 코스 글은 숨김',
          len(d_art) == 1 and d_art[0]['hide'] is False and d_art[0]['save'] == '내 일기로 저장' and d_art[0]['course'] is False
          and len(a_art) == 1 and a_art[0]['hide'] is True, sd0)
    JS(pg, "() => { document.querySelector('[data-v377-save-diary]').click(); }"); pg.wait_for_timeout(500)
    my0 = JS(pg, "() => JSON.stringify({ n: JSON.parse(localStorage.getItem('jb375_my_diary_v1')||'[]').length, saved: !!document.querySelector('[data-v377-save-diary][data-v377-saved]') })")
    check('④-6 「내 일기로 저장」 클릭 → 내 일기(jb375_my_diary_v1)에 1건 추가', my0['n'] == 1, my0)
    JS(pg, "() => { document.querySelector('#v378ShareSubTabs [data-v378-ssub=course]').click(); }"); pg.wait_for_timeout(450)
    sc0 = JS(pg, """() => JSON.stringify({ sub: window.jb378Community.state().shareSub,
        arts: Array.from(document.querySelectorAll('#v276DiaryList article.v276post')).map(a => ({ t: (a.querySelector('.v276postTtl')||{}).textContent, hide: a.classList.contains('v378Hide') })),
        fltHide: document.getElementById('v375TripFilters').classList.contains('v378Hide'), codeHide: document.getElementById('v276ShareCodeBox').classList.contains('v378Hide'),
        empty: !document.getElementById('v378ShareEmpty').hidden, course: !!document.querySelector('#v276DiaryList article.v276post:not(.v378Hide) [data-v288-save-course]') })""")
    sc_arts = {a['t']: a['hide'] for a in sc0['arts']}
    check('④-7 AI 코스 공유 탭 — AI 코스 글만 보임 · 필터/공유코드 숨김 · 「내 코스에 담기」 버튼 존재',
          sc0['sub'] == 'course' and sc_arts.get('오사카 AI 코스') is False and sc_arts.get('일반 공유 일기') is True
          and sc0['fltHide'] and sc0['codeHide'] and sc0['course'] and sc0['empty'] is False, sc0)
    ncs0 = JS(pg, "() => (window.jb276.savedLoad()||[]).length")
    JS(pg, "() => { document.querySelector('#v276DiaryList article.v276post:not(.v378Hide) [data-v288-save-course]').click(); }"); pg.wait_for_timeout(550)
    ncs1 = JS(pg, "() => JSON.stringify({ n: (window.jb276.savedLoad()||[]).length, title: (window.jb276.savedLoad()[0]||{}).title || '' })")
    check('④-8 AI 코스 공유 「내 코스에 담기」 클릭 → 내 코스(jb276.savedLoad)에 1건 추가 (오사카 2일 코스)', ncs1['n'] == ncs0 + 1 and '오사카' in ncs1['title'], (ncs0, ncs1))
    # 스와이프: 공유 하위 course → (왼→오) diary ; (오→왼) course
    swpt = """() => { const elx = document.getElementById('v378ShareEmpty') && !document.getElementById('v378ShareEmpty').classList.contains('v378Hide') ? document.getElementById('v378ShareEmpty') : document.getElementById('v276DiaryList');
        const r = elx.getBoundingClientRect(); const bar = document.getElementById('v378ShareSubTabs').getBoundingClientRect();
        const x = r.left + r.width * 0.5, y = Math.min(r.bottom - 14, bar.bottom + 80);
        if (DIR === 'prev') window.__v378Swipe(x - 190, y, x - 10, y); else window.__v378Swipe(x + 190, y, x + 10, y); }"""
    JS(pg, swpt.replace('DIR', '"prev"')); pg.wait_for_timeout(480)
    ssw1 = JS(pg, "() => window.jb378Community.state().shareSub")
    JS(pg, swpt.replace('DIR', '"next"')); pg.wait_for_timeout(480)
    ssw2 = JS(pg, "() => window.jb378Community.state().shareSub")
    check('④-9 공유 하위 탭 좌우 스와이프 — AI 코스 공유에서 왼→오 → 일기 공유 · 다시 오→왼 → AI 코스 공유',
          ssw1 == 'diary' and ssw2 == 'course', (ssw1, ssw2))

    # ----- ⑤ 추천 여행지 -----
    JS(pg, "() => { window.jb276.panelOpen('best'); }"); pg.wait_for_timeout(750)
    r0 = JS(pg, """() => JSON.stringify({ tabs: Array.from(document.querySelectorAll('#v378BestTabs [data-v378-btab]')).map(x => x.textContent),
        on: (document.querySelector('#v378BestTabs [data-v378-btab].on')||{}).textContent || '',
        title: (document.getElementById('v276BestTitleH')||{}).textContent, lab: (document.getElementById('v276LabBest')||{}).textContent,
        hint: (document.getElementById('v276BestHint')||{}).textContent,
        recVis: !document.getElementById('v378RecPane').hidden, listHide: document.getElementById('v276BestList').classList.contains('v378Hide'),
        writeHide: document.getElementById('v328BestWrite') ? getComputedStyle(document.getElementById('v328BestWrite')).display === 'none' : true })""")
    check('⑤-4 「추천 여행지」 상위 2탭 [추천 여행지, AI 코스] · 제목/라벨 추천 여행지 · 첫 탭 작성 폼(#v378RecPane) 보임 · 기존 베스트 피드 숨김',
          r0['tabs'] == ['추천 여행지', 'AI 코스'] and r0['on'] == '추천 여행지' and r0['title'] == '추천 여행지' and r0['lab'] == '추천 여행지'
          and '직접' in r0['hint'] and r0['recVis'] and r0['listHide'], r0)
    # 사진 첨부 → 미리보기 → 확대 → 닫기 → 삭제 → 다시 첨부
    pg.set_input_files('#v378RecPhotoInput', TEST_PNG); pg.wait_for_timeout(800)
    ph0 = JS(pg, """() => JSON.stringify({ vis: !document.getElementById('v378RecPhotoPrev').hidden,
        src: (document.getElementById('v378RecPhotoImg')||{}).src || '', info: (document.getElementById('v378RecPhotoInfo')||{}).textContent || '' })""")
    check('⑤-5 사진 첨부 → 자동 압축(JPEG data URL) 미리보기 표시 · 용량 표시', ph0['vis'] and ph0['src'].startswith('data:image/jpeg') and ph0['info'].endswith('KB'), ph0)
    JS(pg, "() => { document.getElementById('v378RecPhotoImg').click(); }"); pg.wait_for_timeout(350)
    lb0 = JS(pg, "() => JSON.stringify({ lb: !document.getElementById('v378RecLightbox').hidden, src: (document.getElementById('v378RecLightboxImg')||{}).src.slice(0,22) })")
    JS(pg, "() => { document.getElementById('v378RecLightboxX').click(); }"); pg.wait_for_timeout(300)
    lb1 = JS(pg, "() => !document.getElementById('v378RecLightbox').hidden")
    check('⑤-6 미리보기 사진 탭 → 확대 보기(#v378RecLightbox) · ✕ 닫기', lb0['lb'] and lb0['src'].startswith('data:image/jpeg') and lb1 is False, (lb0, lb1))
    JS(pg, "() => { document.getElementById('v378RecPhotoDel').click(); }"); pg.wait_for_timeout(300)
    del0 = JS(pg, "() => !document.getElementById('v378RecPhotoPrev').hidden")
    check('⑤-7 사진 삭제 버튼 → 미리보기 숨김', del0 is False, del0)
    pg.set_input_files('#v378RecPhotoInput', TEST_PNG); pg.wait_for_timeout(800)
    JS(pg, """() => { document.getElementById('v378RecCity').value = '태국 방콕'; document.getElementById('v378RecTitle').value = '왓아룬 야경';
        document.getElementById('v378RecReason').value = '해 질 무렵 강 건너에서 보면 정말 예뻐요'; document.getElementById('v378RecTip').value = '일몰 30분 전에 가면 자리가 있어요';
        document.getElementById('v378RecSubmit').click(); }"""); pg.wait_for_timeout(550)
    rc0 = JS(pg, """() => JSON.stringify({ n: JSON.parse(localStorage.getItem('jb378_recs_v1')||'[]').length,
        cards: document.querySelectorAll('#v378RecList .v378RecCard').length, img: !!document.querySelector('#v378RecList .v378RecCard img'),
        title: (document.querySelector('#v378RecList .v378RecCard')||{}).textContent || '', prevAfter: !document.getElementById('v378RecPhotoPrev').hidden,
        titleVal: document.getElementById('v378RecTitle').value })""")
    check('⑤-8 추천 여행지 등록 — jb378_recs_v1 1건 · 카드(나라·도시/제목/이유/꿀팁/사진) 렌더 · 폼 초기화',
          rc0['n'] == 1 and rc0['cards'] == 1 and rc0['img'] and '왓아룬 야경' in rc0['title'] and '방콕' in rc0['title']
          and rc0['prevAfter'] is False and rc0['titleVal'] == '', rc0)
    JS(pg, "() => { document.querySelector('#v378RecList [data-v378-reclike]').click(); }"); pg.wait_for_timeout(350)
    lk = JS(pg, "() => JSON.stringify({ likes: (JSON.parse(localStorage.getItem('jb378_recs_v1')||'[]')[0]||{}).likes, btn: (document.querySelector('#v378RecList [data-v378-reclike]')||{}).textContent || '' })")
    check('⑤-9 추천 여행지 좋아요 — 클릭 시 1 · 버튼 「좋아요 1」', lk['likes'] == 1 and '1' in lk['btn'], lk)
    sc_btn0 = JS(pg, "() => (window.jb276.savedLoad()||[]).length")
    JS(pg, "() => { document.querySelector('#v378RecList [data-v378-reccourse]').click(); }"); pg.wait_for_timeout(450)
    ac = JS(pg, """() => JSON.stringify({ n: (window.jb276.savedLoad()||[]).length, last: (window.jb276.savedLoad()[0]||{}).title || '',
        btn: (document.querySelector('#v378RecList [data-v378-reccourse]')||{}).textContent || '' })""")
    check('⑤-10 추천 여행지 「내 코스에 담기」 — 내 코스 +1 (제목=왓아룬 야경) · 버튼 담김 표시',
          ac['n'] == sc_btn0 + 1 and '왓아룬 야경' in ac['last'] and ac['btn'] != '내 코스에 담기', ac)
    # AI 코스 탭 — 일기·코스 공유 AI 코스 자동 연동
    JS(pg, "() => { document.querySelector('#v378BestTabs [data-v378-btab=courses]').click(); }"); pg.wait_for_timeout(550)
    bc0 = JS(pg, """() => JSON.stringify({ tab: window.jb378Community.state().bestTab, recVis: !document.getElementById('v378RecPane').hidden,
        listHide: document.getElementById('v276BestList').classList.contains('v378Hide'),
        arts: Array.from(document.querySelectorAll('#v276BestList article.v276post')).map(a => ({ t: (a.querySelector('.v276postTtl')||{}).textContent, hide: a.classList.contains('v378Hide') })),
        course: !!document.querySelector('#v276BestList article.v276post:not(.v378Hide) [data-v288-save-course]'), hint: document.getElementById('v276BestHint').textContent })""")
    b_arts = {a['t']: a['hide'] for a in bc0['arts']}
    check('⑤-11 추천 여행지 > 「AI 코스」 탭 — 공유 AI 코스 글만 자동 노출(일반 일기 숨김) · 「내 코스에 담기」 버튼 · 같은 피드 재사용',
          bc0['tab'] == 'courses' and bc0['recVis'] is False and bc0['listHide'] is False and b_arts.get('오사카 AI 코스') is False
          and b_arts.get('일반 공유 일기') is True and bc0['course'] and 'AI 코스' in bc0['hint'], bc0)
    swb = """() => { const elx = document.querySelector('#v276BestList article.v276post:not(.v378Hide)') || document.getElementById('v276BestList');
        const r = elx.getBoundingClientRect(); const bar = document.getElementById('v378BestTabs').getBoundingClientRect();
        const x = r.left + r.width * 0.5, y = Math.min(r.bottom - 14, bar.bottom + 80);
        if (DIR === 'prev') window.__v378Swipe(x - 190, y, x - 10, y); else window.__v378Swipe(x + 190, y, x + 10, y); }"""
    JS(pg, swb.replace('DIR', '"prev"')); pg.wait_for_timeout(480)
    bsw1 = JS(pg, "() => window.jb378Community.state().bestTab")
    JS(pg, swb.replace('DIR', '"next"')); pg.wait_for_timeout(480)
    bsw2 = JS(pg, "() => window.jb378Community.state().bestTab")
    check('⑤-12 추천 여행지 상위 2탭 좌우 스와이프 — AI 코스에서 왼→오 → 추천 여행지 · 오→왼 → AI 코스',
          bsw1 == 'places' and bsw2 == 'courses', (bsw1, bsw2))
    pg.screenshot(path=os.path.join(SHOTS, 'v378_best_courses.png'))
    check('⑤-13 pageerror 0 (커뮤니티 · 추천 여행지)', len(errs) == 0, errs[:3])
    ctx.close()

    # ================================================================
    print('\n[⑥ 일기 스튜디오 — AI 일기 편집 캔버스 · 동영상 · 항공권 · 쇼츠 · 직접 쓰기 디자인 선택 (라이브)]')
    # ================================================================
    ctx, pg, errs = new_ctx()
    JS(pg, """() => {
      localStorage.setItem('jb169_vault_meta_v1', JSON.stringify({ ticket: { flight:'7C1101', date:'2027-03-01', from:'TAE', to:'BKK', time:'08:30' } }));
      const img = 'data:image/svg+xml;base64,' + btoa('<svg xmlns="http://www.w3.org/2000/svg" width="80" height="60"><rect width="80" height="60" fill="#38bdf8"/></svg>');
      localStorage.setItem('jb265_diaries_v1', JSON.stringify([{ id:'ai_1', createdAt: Date.now(), dateRange:'%s',
        days:[{ date:'%s', title:'방콕 첫날', diary:'왓아룬 야경이 정말 멋졌다. 수상시장에서 팟타이도 먹었다.', route:[], imgs:[{src:img,time:0},{src:img,time:0}], photoCount:2 }] }]));
    }""" % (TODAY_K, TODAY_K))
    JS(pg, "() => { window.jb175.openAssistant(); }"); pg.wait_for_timeout(600)
    JS(pg, "() => { window.jb375.openAiDiarySaved('ai_1'); }"); pg.wait_for_timeout(1200)
    d0 = JS(pg, """() => JSON.stringify({ modal: !document.getElementById('v265DiaryModal').hidden, view: !document.getElementById('v265DiaryView').hidden,
      blocks: window.jb378DiaryStudio.blocks().map(b => b.type), layerKids: document.querySelectorAll('#v378EditLayer .v378Blk').length,
      shortsBtn: (document.getElementById('v378ShortsBtn')||{}).textContent || '', acc: document.getElementById('v265DiaryInput').getAttribute('accept'),
      acc2: document.getElementById('v312DiaryPhotoInput') ? document.getElementById('v312DiaryPhotoInput').getAttribute('accept') : '',
      tkt: window.jb378DiaryStudio.ticketInfo(), tape: document.querySelectorAll('#v378EditLayer .v378Tape').length,
      tktBlock: document.querySelectorAll('#v378EditLayer .v378BlkTkt').length, staticTktHide: document.getElementById('v283Ticket').classList.contains('v378Hide'),
      saved: (JSON.parse(localStorage.getItem('jb265_diaries_v1'))[0].days[0].blocks||[]).length })""")
    check('⑥-7 AI 일기 결과 — 편집 캔버스(#v378EditLayer) · 기본 블록 [사진 2, 항공권 스티커 1] · 반투명 마스킹테이프(.v378Tape) · 쇼츠 만들기 버튼 · accept image/*,video/* · LS 저장',
          d0['modal'] and d0['view'] and d0['blocks'] == ['photo', 'photo', 'ticket'] and d0['layerKids'] == 3 and d0['shortsBtn'] == '쇼츠 만들기'
          and d0['acc'] == 'image/*,video/*' and (d0['acc2'] in ('image/*,video/*', '')) and d0['tkt'] and d0['tkt'].get('from') == 'TAE' and d0['tkt'].get('to') == 'BKK'
          and d0['tape'] == 1 and d0['tktBlock'] == 1 and d0['staticTktHide'] and d0['saved'] == 3, d0)
    # 빈 곳 탭 → 글씨 추가 팝업 → 텍스트 블록
    sb = pg.evaluate("() => { const r = document.getElementById('v283Scrap').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }")
    pg.mouse.click(sb[0] + 120, sb[1] + 55); pg.wait_for_timeout(350)
    pop0 = JS(pg, "() => !document.getElementById('v378TextPop').hidden")
    pg.fill('#v378TextPopIn', '꼭 다시 오고 싶은 곳')
    JS(pg, "() => { document.getElementById('v378TextPopAdd').click(); }"); pg.wait_for_timeout(400)
    d1 = JS(pg, """() => JSON.stringify({ popClosed: document.getElementById('v378TextPop').hidden, n: window.jb378DiaryStudio.blocks().length,
      txt: window.jb378DiaryStudio.blocks().filter(b => b.type === 'text').map(b => ({ t: b.text, size: b.size, font: b.font, color: b.color })),
      saved: (JSON.parse(localStorage.getItem('jb265_diaries_v1'))[0].days[0].blocks||[]).filter(b => b.type === 'text').length })""")
    check('⑥-8 글씨 사이/빈 곳 탭 → 추가 글씨 입력창(#v378TextPop) → 텍스트 블록 추가(기본 스타일 · 이모지 없음) · LS 저장',
          pop0 is True and d1['popClosed'] and d1['n'] == 4 and len(d1['txt']) == 1 and d1['txt'][0]['t'] == '꼭 다시 오고 싶은 곳'
          and d1['txt'][0]['size'] == 100 and d1['txt'][0]['color'] == '' and d1['saved'] == 1, (pop0, d1))
    # 롱프레스 → 스타일 툴바
    tb = pg.evaluate("() => { const n = document.querySelector('#v378EditLayer .v378BlkTxt'); const r = n.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }")
    pg.mouse.move(tb[0], tb[1]); pg.mouse.down(); pg.wait_for_timeout(760); pg.mouse.up(); pg.wait_for_timeout(350)
    bar = JS(pg, """() => JSON.stringify({ open: !document.getElementById('v378BlkBar').hidden, txt: document.getElementById('v378BlkBar').textContent,
      sz: document.querySelectorAll('#v378BlkBar [data-v378-bsz]').length, fonts: document.querySelectorAll('#v378BlkBar [data-v378-bfont]').length,
      colors: document.querySelectorAll('#v378BlkBar [data-v378-bcolor]').length, emojiBtn: document.querySelectorAll('#v378BlkBar [data-v378-bemoji]').length,
      emojiRowHidden: document.getElementById('v378EmojiRow') ? document.getElementById('v378EmojiRow').hidden : null, del: document.querySelectorAll('#v378BlkBar [data-v378-bdel]').length })""")
    check('⑥-9 글씨 블록 롱프레스 → 스타일 툴바(글씨 편집 · 크기 ± · 글씨체 6 · 색상 10 · 선택적 이모지 버튼(행은 기본 숨김) · 삭제)',
          bar['open'] and '글씨 편집' in bar['txt'] and bar['sz'] == 2 and bar['fonts'] == 6 and bar['colors'] == 10
          and bar['emojiBtn'] == 1 and bar['emojiRowHidden'] is True and bar['del'] == 1, bar)
    JS(pg, """() => { document.querySelector('#v378BlkBar [data-v378-bsz="10"]').click(); document.querySelector('#v378BlkBar [data-v378-bfont="h"]').click();
        document.querySelector('#v378BlkBar [data-v378-bcolor="#b91c1c"]').click(); }"""); pg.wait_for_timeout(300)
    d2 = JS(pg, """() => { const t = window.jb378DiaryStudio.blocks().filter(b => b.type === 'text')[0];
      const sv = JSON.parse(localStorage.getItem('jb265_diaries_v1'))[0].days[0].blocks.filter(b => b.type === 'text')[0];
      return JSON.stringify({ size: t.size, font: t.font, color: t.color, savedFont: sv.font, savedColor: sv.color, savedSize: sv.size }); }""")
    check('⑥-10 툴바에서 크기 +10% · 손글씨 · 색상 적용 → 블록 스타일 변경 + LS 저장', d2['size'] == 110 and d2['font'] == 'h' and d2['color'] == '#b91c1c' and d2['savedFont'] == 'h' and d2['savedColor'] == '#b91c1c' and d2['savedSize'] == 110, d2)
    JS(pg, "() => { document.querySelector('#v378BlkBar [data-v378-barclose]').click(); }"); pg.wait_for_timeout(250)
    # 드래그 이동 (텍스트)
    before = pg.evaluate("() => { const n = document.querySelector('#v378EditLayer .v378BlkTxt'); const r = n.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }")
    pg.mouse.move(before[0], before[1]); pg.mouse.down(); pg.mouse.move(before[0] + 40, before[1] + 30, steps=6); pg.mouse.up(); pg.wait_for_timeout(350)
    d3 = JS(pg, "() => { const t = window.jb378DiaryStudio.blocks().filter(b => b.type === 'text')[0]; const sv = JSON.parse(localStorage.getItem('jb265_diaries_v1'))[0].days[0].blocks.filter(b => b.type === 'text')[0]; return JSON.stringify({ x: Math.round(t.x), y: Math.round(t.y), sx: Math.round(sv.x), sy: Math.round(sv.y) }); }")
    check('⑥-11 글씨 블록 끌어서 위치 이동 → 좌표 변경 + LS 저장', abs(d3['x'] - 39) > 6 and d3['x'] == d3['sx'], d3)
    # 롱프레스 사진 블록 → 회전/크기 슬라이더 → 적용 → 드래그
    pb = pg.evaluate("() => { const n = document.querySelector('#v378EditLayer .v378BlkPhoto'); const r = n.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }")
    pg.mouse.move(pb[0], pb[1]); pg.mouse.down(); pg.wait_for_timeout(760); pg.mouse.up(); pg.wait_for_timeout(350)
    barp = JS(pg, "() => JSON.stringify({ open: !document.getElementById('v378BlkBar').hidden, rot: !!document.getElementById('v378BlkRot'), scale: !!document.getElementById('v378BlkScale'), txt: document.getElementById('v378BlkBar').textContent })")
    js_rs = """() => { const r = document.getElementById('v378BlkRot'); r.value = 25; r.dispatchEvent(new Event('input', {bubbles:true}));
        const s = document.getElementById('v378BlkScale'); s.value = 140; s.dispatchEvent(new Event('input', {bubbles:true})); }"""
    JS(pg, js_rs); pg.wait_for_timeout(350)
    d4 = JS(pg, "() => { const p = window.jb378DiaryStudio.blocks().filter(b => b.type === 'photo')[0]; const sv = JSON.parse(localStorage.getItem('jb265_diaries_v1'))[0].days[0].blocks.filter(b => b.type === 'photo')[0]; return JSON.stringify({ rot: p.rot, scale: p.scale, srot: sv.rot, sscale: sv.scale }); }")
    check('⑥-12 사진 블록 롱프레스 → 회전(기울이기) 슬라이더 · 크기 슬라이더 → 25° · 140% 적용 + LS 저장',
          barp['open'] and barp['rot'] and barp['scale'] and '기울이기' in barp['txt'] and d4['rot'] == 25 and abs(d4['scale'] - 1.4) < 0.01 and d4['srot'] == 25 and abs(d4['sscale'] - 1.4) < 0.01, (barp, d4))
    JS(pg, "() => { document.querySelector('#v378BlkBar [data-v378-barclose]').click(); }"); pg.wait_for_timeout(250)
    pb2 = pg.evaluate("() => { const n = document.querySelector('#v378EditLayer .v378BlkPhoto'); const r = n.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }")
    pg.mouse.move(pb2[0], pb2[1]); pg.mouse.down(); pg.mouse.move(pb2[0] + 30, pb2[1] - 25, steps=6); pg.mouse.up(); pg.wait_for_timeout(350)
    d5 = JS(pg, "() => { const p = window.jb378DiaryStudio.blocks().filter(b => b.type === 'photo')[0]; return JSON.stringify({ x: Math.round(p.x), y: Math.round(p.y) }); }")
    check('⑥-13 사진 블록 끌어서 위치 이동 → 좌표 변경', d5['x'] != 20 or d5['y'] != 66, d5)
    # 항공권 스티커 끌기
    tk0 = JS(pg, "() => { const t = window.jb378DiaryStudio.blocks().filter(b => b.type === 'ticket')[0]; return JSON.stringify({ x: Math.round(t.x), y: Math.round(t.y) }); }")
    pt = pg.evaluate("() => { const n = document.querySelector('#v378EditLayer .v378BlkTkt'); const r = n.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }")
    pg.mouse.move(pt[0], pt[1]); pg.mouse.down(); pg.mouse.move(pt[0] - 30, pt[1] + 40, steps=6); pg.mouse.up(); pg.wait_for_timeout(350)
    tk1 = JS(pg, "() => { const t = window.jb378DiaryStudio.blocks().filter(b => b.type === 'ticket')[0]; return JSON.stringify({ x: Math.round(t.x), y: Math.round(t.y) }); }")
    check('⑥-14 항공권 마스킹테이프 스티커 끌어서 이동 → 좌표 변경', (tk1['x'] != tk0['x'] or tk1['y'] != tk0['y']), (tk0, tk1))
    # 삭제 버튼 — 글씨 하나 더 추가해 삭제
    fspot = pg.evaluate("""() => { const sc = document.getElementById('v283Scrap'); const r = sc.getBoundingClientRect();
        for (let yy = r.top + 12; yy < r.bottom - 12; yy += 14) { for (let xx = r.left + 12; xx < r.right - 12; xx += 20) {
          const at = document.elementFromPoint(xx, yy); if (!at || !sc.contains(at)) continue;
          if (at.closest('.v378Blk,button,input,#v378TextPop,#v378BlkBar,.v283pola')) continue;
          return [xx, yy]; } } return null; }""")
    if fspot:
        pg.mouse.click(fspot[0], fspot[1]); pg.wait_for_timeout(350)
    if J(pg, "() => !document.getElementById('v378TextPop').hidden"):
        pg.fill('#v378TextPopIn', '지울 글씨'); JS(pg, "() => { document.getElementById('v378TextPopAdd').click(); }"); pg.wait_for_timeout(350)
    else:
        print('  (free spot popup not opened)', fspot)
    nbefore_del = JS(pg, "() => window.jb378DiaryStudio.blocks().length")
    tb2 = pg.evaluate("() => { const arr = document.querySelectorAll('#v378EditLayer .v378BlkTxt'); const n = arr[arr.length - 1]; const r = n.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }")
    pg.mouse.move(tb2[0], tb2[1]); pg.mouse.down(); pg.wait_for_timeout(760); pg.mouse.up(); pg.wait_for_timeout(300)
    JS(pg, "() => { document.querySelector('#v378BlkBar [data-v378-bdel]').click(); }"); pg.wait_for_timeout(350)
    nafter_del = JS(pg, "() => JSON.stringify({ n: window.jb378DiaryStudio.blocks().length, barClosed: document.getElementById('v378BlkBar').hidden })")
    check('⑥-15 블록 삭제 — 툴바 삭제 버튼 → 블록 −1 · 툴바 닫힘', nbefore_del == 5 and nafter_del['n'] == 4 and nafter_del['barClosed'], (nbefore_del, nafter_del))
    # 닫고 다시 열기 → 블록 그대로
    JS(pg, "() => { document.getElementById('v265DiaryClose').click(); }"); pg.wait_for_timeout(450)
    JS(pg, "() => { window.jb375.openAiDiarySaved('ai_1'); }"); pg.wait_for_timeout(1000)
    d6 = JS(pg, "() => JSON.stringify({ n: window.jb378DiaryStudio.blocks().length, types: window.jb378DiaryStudio.blocks().map(b => b.type), layerKids: document.querySelectorAll('#v378EditLayer .v378Blk').length, textStyle: (function(){ const t = window.jb378DiaryStudio.blocks().filter(b => b.type === 'text')[0]; return t ? [t.font, t.size, t.color] : []; })() })")
    check('⑥-16 일기 닫고 「내 일기」에서 다시 열어도 블록(좌표·스타일) 그대로 유지 — 4블록 · 글씨 손글씨/110%/#b91c1c',
          d6['n'] == 4 and d6['types'] == ['photo', 'photo', 'ticket', 'text'] and d6['layerKids'] == 4 and d6['textStyle'] == ['h', 110, '#b91c1c'], d6)

    # 쇼츠 모달
    JS(pg, "() => { document.getElementById('v378ShortsBtn').click(); }"); pg.wait_for_timeout(550)
    sh = JS(pg, """() => { const c = document.getElementById('v378ShortsCanvas'); return JSON.stringify({ open: !document.getElementById('v378ShortsModal').hidden,
        w: c.width, h: c.height, ratio: (c.width / c.height).toFixed(3),
        btns: Array.from(document.querySelectorAll('.v378ShortsBtns button')).map(b => b.textContent),
        bgm: Array.from(document.querySelectorAll('#v378ShortsBgm option')).map(o => o.textContent),
        fx: Array.from(document.querySelectorAll('#v378ShortsFx option')).map(o => o.textContent),
        title: document.getElementById('v378ShortsHead').textContent }); }""")
    check('⑥-17 일기 → 「쇼츠 만들기」 → 9:16 미리보기 모달(360x640) · BGM 선택 4종 · 효과 3종 · 버튼 [미리보기, 쇼츠 생성, 사진 파일로 저장, 영상 파일로 저장] · 이모지 없는 문구',
          sh['open'] and sh['w'] == 360 and sh['h'] == 640 and sh['btns'] == ['미리보기', '쇼츠 생성', '사진 파일로 저장', '영상 파일로 저장']
          and len(sh['bgm']) == 4 and len(sh['fx']) == 3 and not EMOJI.search(sh['title']), sh)
    # 미리보기 프레임 그려졌는지 (캔버스 픽셀 비배경 · BGM/효과 변경)
    JS(pg, """() => { const b = document.getElementById('v378ShortsBgm'); b.value = 'piano'; b.dispatchEvent(new Event('change', {bubbles:true}));
        const f = document.getElementById('v378ShortsFx'); f.value = 'warm'; f.dispatchEvent(new Event('change', {bubbles:true})); }"""); pg.wait_for_timeout(200)
    prev = JS(pg, """() => { document.getElementById('v378ShortsPreviewBtn').click();
        const st = window.jb378DiaryStudio.shorts.state();
        const cv = document.getElementById('v378ShortsCanvas'); const ctx = cv.getContext('2d'); const d = ctx.getImageData(0, 0, cv.width, cv.height).data;
        let nonBg = 0; for (let i = 0; i < d.length; i += 4000) { if (d[i] > 60 || d[i+1] > 80 || d[i+2] > 100) nonBg++; }
        return JSON.stringify({ bgm: st.bgm, fx: st.fx, scenes: st.scenes.length, dur: st.duration, status: document.getElementById('v378ShortsStatus').textContent, nonBg }); }""")
    pg.wait_for_timeout(400)
    check('⑥-18 미리보기 — 장면(사진/자막/티켓) 구성 · BGM 피아노 · 효과 따뜻하게 · 캔버스에 내용 그려짐 · 상태 「미리보기가 준비됐어요」',
          prev['bgm'] == 'piano' and prev['fx'] == 'warm' and prev['scenes'] >= 1 and prev['status'] == '미리보기가 준비됐어요' and prev['nonBg'] > 3, prev)
    pg.screenshot(path=os.path.join(SHOTS, 'v378_shorts_preview.png'))
    gen = JS(pg, "() => window.jb378DiaryStudio.shorts.generate({ durationSec: 0.7 }).then(b => JSON.stringify({ blob: b ? b.size : 0, type: b ? b.type : '', status: document.getElementById('v378ShortsStatus').textContent, url: !!window.jb378DiaryStudio.shorts.state().blobUrl }))")
    check('⑥-19 쇼츠 생성 — Canvas captureStream + MediaRecorder 로 폰 안에서 영상 생성(0원 · 외부 API 없음) · 영상 준비됨',
          gen['blob'] > 1000 and 'webm' in gen['type'] and gen['status'] == '영상이 준비됐어요' and gen['url'], gen)
    JS(pg, "() => { document.getElementById('v378ShortsPhotoBtn').click(); }"); pg.wait_for_timeout(650)
    ph1 = JS(pg, "() => { const st = window.jb378DiaryStudio.shorts.state(); return JSON.stringify({ saved: !!st.photoSaved, url: String(st.photoUrl || '').slice(0, 22), status: document.getElementById('v378ShortsStatus').textContent }); }")
    check('⑥-20 「사진 파일로 저장」 — 일기장을 PNG 로 합성(toDataURL image/png) · savePngToGallery/앵커 저장 · 상태 「사진 파일로 저장했어요」',
          ph1['saved'] and ph1['url'] == 'data:image/png;base64,' and ph1['status'] == '사진 파일로 저장했어요', ph1)
    JS(pg, "() => { document.getElementById('v378ShortsVideoBtn').click(); }"); pg.wait_for_timeout(400)
    vd1 = JS(pg, "() => { const st = window.jb378DiaryStudio.shorts.state(); return JSON.stringify({ saved: !!st.videoSaved, status: document.getElementById('v378ShortsStatus').textContent }); }")
    check('⑥-21 「영상 파일로 저장」 — 렌더된 쇼츠 영상(blob) 다운로드 저장 · 상태 「영상 파일로 저장했어요」',
          vd1['saved'] and vd1['status'] == '영상 파일로 저장했어요', vd1)
    JS(pg, "() => { document.getElementById('v378ShortsClose').click(); }"); pg.wait_for_timeout(300)
    check('⑥-22 쇼츠 모달 닫기 (숨김)', JS(pg, "() => document.getElementById('v378ShortsModal').hidden") is True)

    # ----- 동영상 첨부 (AI 일기 미디어 입력) — 대표 프레임 썸네일 + 탭 재생 -----
    pg.set_input_files('#v265DiaryInput', TEST_WEBM); pg.wait_for_timeout(2300)
    JS(pg, "() => { try { document.getElementById('v265DiaryClose').click(); } catch(e){} }"); pg.wait_for_timeout(500)
    JS(pg, "() => { window.jb375.openAiDiarySaved('ai_1'); }"); pg.wait_for_timeout(1100)
    d7 = JS(pg, """() => JSON.stringify({ types: window.jb378DiaryStudio.blocks().map(b => b.type),
        videoBlock: (function(){ const b = window.jb378DiaryStudio.blocks().filter(x => x.type === 'video')[0]; return b ? { poster: String(b.poster || '').slice(0, 22), src: String(b.src || '').slice(0, 22) } : null; })(),
        playBadge: document.querySelectorAll('#v378EditLayer .v378BlkPhoto .v378Play').length })""")
    check('⑥-23 일기 미디어 선택에서 동영상 첨부(#v265DiaryInput accept video) → 같은 날짜 일기에 대표 프레임 썸네일(▶ 배지) 블록 추가',
          'video' in d7['types'] and d7['videoBlock'] is not None and d7['videoBlock']['poster'].startswith('data:image/jpeg') and d7['videoBlock']['src'].startswith('data:video/webm') and d7['playBadge'] == 1, d7)
    # v382: 테스트의 가짜 키(ai_key_gemini='x') + 네트워크 abort 로 일기 AI 호출이 실패하면 개인 키 오류 안내 팝업이 뜬다 → 닫고 진행
    JS(pg, "() => { var e = document.getElementById('v382ErrModal'); if (e && !e.hidden) { var b = e.querySelector('.v382Close'); if (b) b.click(); } }"); pg.wait_for_timeout(150)
    vb = pg.evaluate("() => { const n = document.querySelector('#v378EditLayer .v378BlkPhoto .v378Play'); if (!n) return null; const r = n.parentNode.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }")
    if vb:
        pg.mouse.click(vb[0], vb[1]); pg.wait_for_timeout(450)
    vov = JS(pg, "() => JSON.stringify({ open: !document.getElementById('v378VideoPlay').hidden, src: String((document.getElementById('v378VideoPlayEl')||{}).src || '').slice(0, 22) })")
    JS(pg, "() => { const x = document.getElementById('v378VideoPlayX'); if (x) x.click(); }"); pg.wait_for_timeout(250)
    vov2 = JS(pg, "() => document.getElementById('v378VideoPlay').hidden")
    check('⑥-24 동영상 블록 탭 → 재생 오버레이(#v378VideoPlay video) 열림 · ✕ 닫기', vov['open'] and vov['src'].startswith('data:video/webm') and vov2 is True, (vov, vov2))
    JS(pg, "() => { try { document.getElementById('v265DiaryClose').click(); } catch(e){} }"); pg.wait_for_timeout(450)

    # ----- ⑥-a 직접 쓰기 명함식 디자인 선택 패널 -----
    JS(pg, "() => { window.JB_CH3_SESSION = 'sess_v378'; try { localStorage.setItem('jb_ch3_session_v1','sess_v378'); localStorage.setItem('jb_ch3_session','sess_v378'); } catch(e){} }")
    JS(pg, "() => { window.jb356Ch3.openCommunityFromLauncher(); }"); pg.wait_for_timeout(750)
    JS(pg, "() => { window.jb276.panelOpen('share'); }"); pg.wait_for_timeout(550)
    JS(pg, "() => { document.querySelector('#v375DTabs [data-v375-dtab=diary]').click(); }"); pg.wait_for_timeout(450)
    JS(pg, "() => { document.querySelector('#v377DiarySubTabs [data-v377-dsub=write]').click(); }"); pg.wait_for_timeout(500)
    w0 = JS(pg, "() => JSON.stringify({ vis: !document.getElementById('v375MyDiary').hidden, btn: !!document.getElementById('v378WriteMediaBtn'), acc: (document.getElementById('v378WriteMediaInput')||{}).getAttribute('accept'), panelHidden: document.getElementById('v378DesignPanel').hidden })")
    check('⑥-25 직접 쓰기 — 사진·동영상 첨부 버튼(#v378WriteMediaInput accept image/*,video/*) · 글 입력 전에는 디자인 선택 패널 숨김',
          w0['vis'] and w0['btn'] and w0['acc'] == 'image/*,video/*' and w0['panelHidden'], w0)
    pg.fill('#v375MyTitle', '교토 가을'); pg.wait_for_timeout(450)
    w1 = JS(pg, """() => { const p = document.getElementById('v378DesignPanel'); const cs = getComputedStyle(p);
        return JSON.stringify({ vis: !p.hidden, head: (p.querySelector('.v378DpHead b')||{}).textContent, cats: Array.from(p.querySelectorAll('.v378DpCatBtn')).map(b => b.textContent.replace('▾','')),
          pvTxt: document.getElementById('v378DpPreview').textContent, pvPh: !!document.getElementById('v378DpPreview'),
          chips: document.getElementById('v378DpChips').textContent, overflowY: cs.overflowY, overscroll: cs.overscrollBehaviorY,
          childShrink: Array.from(p.children).slice(0, 3).map(x => getComputedStyle(x).flexShrink) }); }""")
    check('⑥-26 글을 입력하기 시작하면 아래에 명함식 「디자인 선택」 패널 펼침 — 바탕지·글씨체·글씨 색 3폴더 · 실시간 미리보기(제목) · 선택 칩 · 내부 스크롤(overscroll contain · 자식 flex 0 0 auto)',
          w1['vis'] and w1['head'] == '디자인 선택' and w1['cats'] == ['바탕지', '글씨체', '글씨 색'] and '교토 가을' in w1['pvTxt']
          and '바탕지' in w1['chips'] and w1['overflowY'] == 'auto' and w1['overscroll'] == 'contain' and w1['childShrink'] == ['0', '0', '0'], w1)
    # 바탕지 2단 폴더: 도시 카테고리 → tokyo 테마
    JS(pg, "() => { const c = document.querySelector('#v378DesignPanel [data-v378-dpcat=city]'); if (c) c.click(); }"); pg.wait_for_timeout(300)
    pg_items = JS(pg, "() => JSON.stringify({ catOn: (document.querySelector('#v378DesignPanel [data-v378-dpcat=city].on')||{}).textContent || '', n: document.querySelectorAll('#v378DesignPanel [data-v378-paper]').length })")
    JS(pg, "() => { const b = document.querySelector('#v378DesignPanel [data-v378-paper=\"tokyo\"]'); if (b) b.click(); }"); pg.wait_for_timeout(300)
    JS(pg, "() => { document.querySelector('#v378DesignPanel [data-v378-dphead=font]').click(); }"); pg.wait_for_timeout(220)
    JS(pg, "() => { document.querySelector('#v378DesignPanel [data-v378-font=h]').click(); }"); pg.wait_for_timeout(220)
    JS(pg, "() => { document.querySelector('#v378DesignPanel [data-v378-dphead=color]').click(); }"); pg.wait_for_timeout(220)
    JS(pg, "() => { document.querySelector('#v378DesignPanel [data-v378-color=\"#b91c1c\"]').click(); }"); pg.wait_for_timeout(300)
    w2 = JS(pg, """() => { const p = document.getElementById('v378DpPreview'); const d = window.jb378DiaryStudio.design();
        return JSON.stringify({ design: d, pvBg: p.style.background.slice(0, 60), pvFont: p.style.fontFamily.slice(0, 24), pvColor: p.style.color,
          chips: document.getElementById('v378DpChips').textContent, ls: JSON.parse(localStorage.getItem('jb378_diary_design_v1') || '{}') }); }""")
    check('⑥-27 바탕지 2단 폴더(도시 → 도쿄) · 글씨체 손글씨 · 글씨 색 #b91c1c 선택 → 미리보기 배경/글꼴/색 즉시 반영 · 선택 칩 갱신 · LS 저장',
          pg_items['catOn'] == '도시' and pg_items['n'] >= 5 and w2['design']['paper'] == 'tokyo' and w2['design']['font'] == 'h' and w2['design']['color'] == '#b91c1c'
          and 'gradient' in w2['pvBg'] and 'Nanum Pen Script' in w2['pvFont'] and w2['pvColor'] == 'rgb(185, 28, 28)'
          and '도쿄' in w2['chips'] and '손글씨' in w2['chips'] and w2['ls'].get('paper') == 'tokyo', (pg_items, w2))
    # 미디어 첨부 (사진 + 동영상)
    pg.fill('#v375MyBody', '단풍이 정말 예뻤다')
    pg.set_input_files('#v378WriteMediaInput', TEST_PNG); pg.wait_for_timeout(700)
    pg.set_input_files('#v378WriteMediaInput', TEST_WEBM); pg.wait_for_timeout(2300)
    w3 = JS(pg, """() => JSON.stringify({ media: window.jb378DiaryStudio.media().map(m => ({ type: m.type, poster: String(m.poster || '').slice(0, 22), src: String(m.src || '').slice(0, 22) })),
        thumbs: document.querySelectorAll('#v378WriteMediaPrev .v378Thumb').length, plays: document.querySelectorAll('#v378WriteMediaPrev .v378Play').length })""")
    check('⑥-28 직접 쓰기 미디어 — 사진 1 + 동영상 1 첨부 · 동영상은 대표 프레임 썸네일 + ▶ 재생 배지',
          len(w3['media']) == 2 and w3['media'][0]['type'] == 'image' and w3['media'][0]['src'].startswith('data:image/')
          and w3['media'][1]['type'] == 'video' and w3['media'][1]['poster'].startswith('data:image/jpeg') and w3['media'][1]['src'].startswith('data:video/webm')
          and w3['thumbs'] == 2 and w3['plays'] == 1, w3)
    JS(pg, "() => { const th = document.querySelector('#v378WriteMediaPrev .v378Thumb .v378Play'); if (th) th.parentNode.click(); }"); pg.wait_for_timeout(400)
    dv = JS(pg, "() => JSON.stringify({ open: !document.getElementById('v378VideoPlay').hidden, src: String((document.getElementById('v378VideoPlayEl')||{}).src || '').slice(0, 22) })")
    JS(pg, "() => { const x = document.getElementById('v378VideoPlayX'); if (x) x.click(); }"); pg.wait_for_timeout(250)
    check('⑥-29 직접 쓰기 동영상 썸네일 탭 → 재생 오버레이 · ✕ 닫기', dv['open'] and dv['src'].startswith('data:video/webm'), dv)
    # 저장 (빈 제목 방지 먼저)
    JS(pg, "() => { const t = document.getElementById('v375MyTitle'); t.value = ''; document.getElementById('v375MySave').click(); }"); pg.wait_for_timeout(350)
    guard = JS(pg, "() => JSON.parse(localStorage.getItem('jb375_my_diary_v1')||'[]').length")
    pg.fill('#v375MyTitle', '교토 가을'); pg.wait_for_timeout(250)
    JS(pg, "() => { document.getElementById('v375MySave').click(); }"); pg.wait_for_timeout(600)
    w4 = JS(pg, """() => { const a = JSON.parse(localStorage.getItem('jb375_my_diary_v1')||'[]'); return JSON.stringify({ n: a.length, t: a[0].title,
        design: a[0].design, media: (a[0].media||[]).map(m => m.type), titleVal: document.getElementById('v375MyTitle').value, prevHidden: document.getElementById('v378WriteMediaPrev').hidden }); }""")
    check('⑥-30 직접 쓰기 저장 — 제목 없음 저장 차단 · 저장 시 jb375_my_diary_v1 에 design(도쿄/손글씨/#b91c1c)+media(사진·동영상) 함께 저장 · 입력 비움',
          guard == 0 and w4['n'] == 1 and w4['t'] == '교토 가을' and w4['design'] == {'paper': 'tokyo', 'font': 'h', 'color': '#b91c1c'}
          and w4['media'] == ['image', 'video'] and w4['titleVal'] == '' and w4['prevHidden'], w4)
    # 내 일기에서 디자인·미디어 반영 확인
    JS(pg, "() => { document.querySelector('#v377DiarySubTabs [data-v377-dsub=my]').click(); }"); pg.wait_for_timeout(550)
    JS(pg, "() => { const h = document.querySelector('#v375MyList .v377DateHd'); if (h) h.click(); }"); pg.wait_for_timeout(450)
    w5 = JS(pg, """() => { const b = document.querySelector('#v375MyList .v375dItemBody'); const c = document.querySelector('#v375MyList .v377DiaryCard');
        return JSON.stringify({ font: b ? b.style.fontFamily.slice(0, 24) : '', color: b ? b.style.color : '', bg: c ? c.style.background.slice(0, 40) : '',
          thumbs: document.querySelectorAll('#v375MyList .v378Thumb').length, plays: document.querySelectorAll('#v375MyList .v378Play').length }); }""")
    check('⑥-31 내 일기 카드에 디자인(바탕지 배경 · 손글씨 글꼴 · 글씨 색)과 첨부 미디어(사진 + 동영상 ▶ 배지) 반영',
          'Nanum Pen Script' in w5['font'] and w5['color'] == 'rgb(185, 28, 28)' and 'gradient' in w5['bg'] and w5['thumbs'] == 2 and w5['plays'] == 1, w5)
    pg.screenshot(path=os.path.join(SHOTS, 'v378_my_diary_design.png'))
    check('⑥-32 pageerror 0 (일기 스튜디오 전체)', len(errs) == 0, errs[:3])
    ctx.close()

    # ================================================================
    print('\n[⑦ APK — arm64 .so 6/6 16KB · badging 378/1.0.182 · zipalign · v378 모듈 포함]')
    # ================================================================
    if os.path.exists(APK):
        z = zipfile.ZipFile(APK)
        fh = open(APK, 'rb')
        sos = sorted(n for n in z.namelist() if n.startswith('lib/arm64-v8a/') and n.endswith('.so'))
        rows = []; allok = len(sos) == 6
        for n in sos:
            info = z.getinfo(n)
            fh.seek(info.header_offset); lh = fh.read(30)
            fnlen = struct.unpack('<H', lh[26:28])[0]; exlen = struct.unpack('<H', lh[28:30])[0]
            doff = info.header_offset + 30 + fnlen + exlen
            fh.seek(doff); head = fh.read(64)
            e_phoff = struct.unpack('<Q', head[32:40])[0]; e_phentsize = struct.unpack('<H', head[54:56])[0]; e_phnum = struct.unpack('<H', head[56:58])[0]
            fh.seek(doff + e_phoff); aligns = []
            for _ in range(e_phnum):
                p = fh.read(e_phentsize)
                if struct.unpack('<I', p[0:4])[0] == 1: aligns.append(hex(struct.unpack('<Q', p[48:56])[0]))
            ok = (info.compress_type == 0 and doff % 16384 == 0 and aligns and all(a == '0x4000' for a in aligns))
            allok = allok and bool(ok); rows.append((n.split('/')[-1], info.compress_type, doff % 16384, aligns))
        check('⑦-1 arm64-v8a .so 6종 — stored · data offset % 16384 == 0 · ELF LOAD p_align 0x4000 (6/6 PASS)', allok, rows)
        check('⑦-2 APK 크기 %.1f MB · sha256 앞 16자 %s' % (os.path.getsize(APK) / 1048576.0, sha(APK)[:16]), os.path.getsize(APK) > 1000000)
        zls = glob.glob('/workspace/tools/android-sdk/build-tools/*/zipalign'); aapts = glob.glob('/workspace/tools/android-sdk/build-tools/*/aapt2')
        if zls and aapts:
            r = subprocess.run([sorted(zls)[-1], '-c', '-P', '16', '-v', '4', APK], capture_output=True, text=True)
            check('⑦-3 zipalign -c -P 16 -v 4 → Verification successful', r.returncode == 0 and 'Verification successful' in (r.stdout or ''), (r.returncode, (r.stdout or '')[-200:]))
            bg = subprocess.run([sorted(aapts)[-1], 'dump', 'badging', APK], capture_output=True, text=True).stdout or ''
            check('⑦-4 aapt2 badging versionCode 382 · versionName 1.0.182 · package com.junseongwon.translatorvoice',
                  "versionCode='382'" in bg and "versionName='1.0.182'" in bg and 'com.junseongwon.translatorvoice' in bg, bg[:200])
        names = set(z.namelist())
        in_apk_idx = z.read('assets/index.html').decode('utf-8', 'ignore') if 'assets/index.html' in names else ''
        check('⑦-5 APK assets — modules/v378-beechat·community·diary-studio·backstack.js 포함 · assets/index.html 1.0.182',
              all(('assets/modules/' + f) in names for f in ['v378-beechat.js', 'v378-community.js', 'v378-diary-studio.js', 'v378-backstack.js'])
              and 'June bee Version 1.0.182' in in_apk_idx)
    else:
        check('⑦ APK 존재: ' + APK, False, 'APK 없음')
    browser.close()

# ============================================================
total = PASS + FAIL
print('\n=== v378 checks: %d개 · PASS %d · FAIL %d ===' % (total, PASS, FAIL))
if FAILED:
    print('FAIL 목록: ' + ', '.join(FAILED))
sys.exit(0 if FAIL == 0 else 1)
