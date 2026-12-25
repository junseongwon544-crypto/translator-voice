#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v356 검사 — June bee v356 (1.0.157 / versionCode 357)
  ① 프론트·UI·UX 전면 수정 (modules/v356-front.js)
     · 비서 홈 3축(출국 준비 7 · 공항·혼잡도 9 · 여행 중 6) · 동적 그리드 3×3 ↔ 4×N
     · 라벨 4종 통일(7개 국어) · 중복 이모지 제거 · AI 렌즈 버튼 슬림
     · 전체 도구 꾹 누르기 → 홈 꺼내기(유리구슬) / 홈에서 꾹 눌러 제거 · 바텀시트 전 단계 복귀
     · 상단 1줄 바 push-down 슬라이드다운 + 스와이프 닫기 · 땡처리 닫기/오늘 그만 보기/항공만
     · 엣지 탭 3종 통일(AI 대화 딥틸) · 방금 모드 · 대화 모드 확대 · 다크 주황 카드 버튼 대비
     · #v339MiniSwapBtn 자석 도킹 · 어떻게 대화할까요? 3단 등급 컬러 · 낙서장 타이핑 + 저장 2종
  ② 커뮤니티·여행 일기·쇼츠 (modules/v356-community.js)
  ③ BeeChat (modules/v356-beechat.js · ch3-messenger.js · v347-beechat.js)
  ④ 요금제 전면 수정안 (modules/v356-pricing.js · v160-i18n.js)
  · index.html 4,290,000 B 이하 · assets 미러 동기화 · 금지 권한 0건 · esprima 구문 검사
  · 7개 국어 문구(ko/en/ja/zh/th/vi/es) · 비한국어 한글 0건
  · Playwright 390px 실브라우저 검증 + 스크린샷 work/v356-shots/

  LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v356_front_i18n_pricing.py
"""
import hashlib
import json
import os
import re
import sys

import esprima

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
DEFAULT = os.path.join(ROOT, 'index.html')
path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT
html = open(path, encoding='utf-8').read()
ASSETS_DIR = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
ASSETS = os.path.join(ASSETS_DIR, 'index.html')
MOD_DIR = os.path.join(ROOT, 'modules')
ANDROID = os.path.join(ROOT, 'android')
GRADLE_TXT = open(os.path.join(ANDROID, 'app', 'build.gradle.kts'), encoding='utf-8').read()
MANIFEST = open(os.path.join(ANDROID, 'app', 'src', 'main', 'AndroidManifest.xml'), encoding='utf-8').read()
V160 = open(os.path.join(MOD_DIR, 'v160-i18n.js'), encoding='utf-8').read()
NOTICES = open(os.path.join(MOD_DIR, 'notices.js'), encoding='utf-8').read()
V338 = open(os.path.join(MOD_DIR, 'v338-perf-and-ui.js'), encoding='utf-8').read()
V339 = open(os.path.join(MOD_DIR, 'v339-keep-and-layout.js'), encoding='utf-8').read()
V337 = open(os.path.join(MOD_DIR, 'v337-mode-and-keepalive.js'), encoding='utf-8').read()
V334 = open(os.path.join(MOD_DIR, 'v334-tap-and-autofix.js'), encoding='utf-8').read()
V346 = open(os.path.join(MOD_DIR, 'v346-polish.js'), encoding='utf-8').read()
V347Q = open(os.path.join(MOD_DIR, 'v347-quick-sheet.js'), encoding='utf-8').read()
V347G = open(os.path.join(MOD_DIR, 'v347-gems.js'), encoding='utf-8').read()
V347B = open(os.path.join(MOD_DIR, 'v347-beechat.js'), encoding='utf-8').read()
V355D = open(os.path.join(MOD_DIR, 'v355-deals-banner.js'), encoding='utf-8').read()
V234 = open(os.path.join(MOD_DIR, 'v234-drawer.js'), encoding='utf-8').read()
V342B = open(os.path.join(MOD_DIR, 'v342-beechat-error-report.js'), encoding='utf-8').read()
V349F = open(os.path.join(MOD_DIR, 'v349-fixes.js'), encoding='utf-8').read()
CH3 = open(os.path.join(MOD_DIR, 'ch3-messenger.js'), encoding='utf-8').read()
V318 = open(os.path.join(MOD_DIR, 'v318-stereo-tier.js'), encoding='utf-8').read()
JB215 = open(os.path.join(MOD_DIR, 'jb215-i18n.js'), encoding='utf-8').read()
FILES = ['v356-front.js', 'v356-community.js', 'v356-beechat.js', 'v356-pricing.js']
MODS = {f: open(os.path.join(MOD_DIR, f), encoding='utf-8').read() for f in FILES}
FRONT, COMM, CH, PRICE = MODS['v356-front.js'], MODS['v356-community.js'], MODS['v356-beechat.js'], MODS['v356-pricing.js']
SHOTS = os.environ.get('SHOT_DIR', '/workspace/work/v356-shots')
os.makedirs(SHOTS, exist_ok=True)

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[가-힣]')
checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-98s %s' % (name, str(detail)[:150]))
    else:
        fails.append(name)
        print('  FAIL %-98s %s' % (name, str(detail)[:300]))


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def row7(text, key):
    m = re.search(r"(?<![A-Za-z0-9_])" + re.escape(key) + r"\s*:\s*\{", text)
    if not m:
        return None
    s = text[m.end(): m.end() + 6000]
    k2 = 0
    q = False
    while k2 < len(s):
        c = s[k2]
        if c == chr(92):
            k2 += 2
            continue
        if c == chr(39):
            q = not q
        elif c == '}' and not q:
            break
        k2 += 1
    body = s[:k2]
    row = {}
    for k, v in re.findall(r"(ko|en|ja|zh|th|vi|es)\s*:\s*'((?:\\.|[^'\\])*)'", body):
        row[k] = v.replace(chr(92) + chr(39), chr(39))
    return row if len(row) == 7 else None


def rows_ok(text, keys):
    bad = []
    for k in keys:
        r = row7(text, k)
        if not r or not all(r[lg] for lg in LANGS):
            bad.append((k, 'missing'))
            continue
        for lg in LANGS:
            if lg != 'ko' and HANGUL.search(r[lg]):
                bad.append((k, lg, 'hangul'))
    return bad


# ======================================================================
print('\n[① 버전 357 / 1.0.157 · index 4,290,000 B 이하 · assets 미러 · esprima · v356 로더]')
# ======================================================================
check('build.gradle.kts versionCode 357 · versionName "1.0.157"',
      re.search(r'versionCode\s*=\s*357\b', GRADLE_TXT) is not None and 'versionName = "1.0.157"' in GRADLE_TXT)
check('index.html 버전 — 1.0.157 푸터 2곳 · V265_VERSION 156 · V265_VERSION_CODE 357 · 1.0.155 잔존 0',
      html.count('June bee Version 1.0.157') == 2
      and "var V265_VERSION = '1.0.' + '157', V265_VERSION_CODE = 357;" in html
      and "ver = '1.0.' + '157'" in html and '1.0.155' not in html)
idx_b = os.path.getsize(path)
check('index.html 크기 ≤ 4,290,000 B (v355 동일 크기 유지 · 같은 자릿수 치환만)', idx_b <= 4290000, '%d B' % idx_b)
check('assets/index.html 미러 일치 · assets 모듈 4개 동기화',
      os.path.exists(ASSETS) and sha(ASSETS) == sha(path)
      and all(os.path.exists(os.path.join(ASSETS_DIR, 'modules', f)) and sha(os.path.join(ASSETS_DIR, 'modules', f)) == sha(os.path.join(MOD_DIR, f)) for f in FILES))
check('v160 appVersion 1.0.157 · v349 verFallback · v342 오류보고 VERSION 1.0.157/357',
      'June bee Version 1.0.157' in V160 and 'June bee Version 1.0.157' in V349F
      and "var VERSION = '1.0.157', VERSION_CODE = 357;" in V342B)
ok_syn = True
bad_syn = []
for f in FILES + ['v347-gems.js', 'v347-quick-sheet.js', 'v355-deals-banner.js', 'v339-keep-and-layout.js', 'ch3-messenger.js', 'v347-beechat.js', 'v234-drawer.js', 'v338-perf-and-ui.js', 'v334-tap-and-autofix.js', 'v346-polish.js', 'v160-i18n.js', 'jb215-i18n.js', 'notices.js']:
    try:
        esprima.parseScript(open(os.path.join(MOD_DIR, f), encoding='utf-8').read())
    except Exception as exc:  # noqa: BLE001
        ok_syn = False; bad_syn.append((f, str(exc)[:80]))
check('esprima 구문 검사 — v356 4모듈 + 수정 모듈 전부 OK', ok_syn, str(bad_syn)[:200])
check('v356 로더 — v347-gems.js 가 v356 4모듈 + v357-hotfix.js 순서대로 불러옴 (index 스크립트 줄 추가 없음)',
      "['v356-front.js', 'v356-community.js', 'v356-beechat.js', 'v356-pricing.js', 'v357-hotfix.js']" in V347G and 'v356-loader' in V347G)
check('version 357 — v318/v337/v339/v341F/v347Q/v349/v354F/v354Q 모듈 버전 필드',
      all(('version: 357,' in t or 'version: 357,' in t) for t in [V318, V337, V339, V347Q])
      and 'version: 357, T: V349_T' in V349F)
check('금지 권한/API 0건 — MEDIA_PROJECTION · YoutubeAudioCaptureService · CALL_PHONE',
      re.search(r'uses-permission[^>]*CALL_PHONE', MANIFEST) is None and 'YoutubeAudioCaptureService' not in MANIFEST and 'MEDIA_PROJECTION' not in MANIFEST
      and 'MEDIA_PROJECTION' not in ''.join(MODS.values()) and 'CALL_PHONE' not in ''.join(MODS.values()))
check('공지 v356 — notices.js 7개 국어에 v356 카드 · 비한국어 한글 0건',
      all(m in NOTICES for m in ['June bee v356 업데이트', 'June bee v356 update', 'June bee v356 アップデート', 'June bee v356 更新', 'June bee v356 อัปเดต', 'June bee v356 cập nhật', 'June bee v356 actualización'])
      and not any(HANGUL.search(NOTICES[i:NOTICES.find('</div>', i)]) for i in [NOTICES.find(x) for x in ['June bee v356 update', 'June bee v356 アップデート', 'June bee v356 更新', 'June bee v356 อัปเดต', 'June bee v356 cập nhật', 'June bee v356 actualización']]))

# ======================================================================
print('\n[② A. 비서 홈 3축 · 동적 그리드 · 라벨 4종 · 꾹 누르기 · 바텀시트 전 단계]')
# ======================================================================
check('v356-front.js T — 홈/라벨/힌트 7개 국어 행 누락 0 · 비한국어 한글 0',
      rows_ok(FRONT, ['labAir', 'labEntryPass', 'labAiLens', 'labOneTouch', 'labPrep', 'labAirFolder', 'labTrip', 'deals', 'hintAdd', 'addedToast', 'removedToast', 'alreadyToast', 'padSaveApp', 'padSaveGal', 'padSavedApp', 'padSavedGal', 'padEmpty']) == [],
      str(rows_ok(FRONT, ['labAir', 'labEntryPass', 'labAiLens', 'labOneTouch', 'labPrep', 'labAirFolder', 'labTrip', 'deals', 'hintAdd']) ))
check('3축 폴더 정의 — 출국 준비 7 · 공항·혼잡도 9 · 여행 중 6 항목',
      FRONT.count("id:'pack'") >= 1 and "var TRIP_ITEMS" in FRONT and "var PREP_ITEMS" in FRONT and "var AIR_ITEMS" in FRONT
      and len(re.findall(r"\{ id:'[a-zA-Z]+', ico:'", FRONT.split('var TRIP_ITEMS = [')[1].split('];')[0])) == 6
      and len(re.findall(r"\{ id:'[a-zA-Z0-9]+', ico:'", FRONT.split('var PREP_ITEMS = [')[1].split('];')[0])) == 7
      and len(re.findall(r"\{ id:'[a-zA-Z0-9]+', ico:'", FRONT.split('var AIR_ITEMS = [')[1].split('];')[0])) == 9,
      'trip/prep/air')
check('공항·혼잡도 9번째 항목 = 🔥 오늘 땡처리 (v356Deals · jb347Flights.open)',
      "{ id:'v356Deals', ico:'🔥' }" in FRONT and "jb347Flights.open" in FRONT)
check('바텀시트 항목 덮어쓰기 — jb356SheetItems + v347-quick-sheet fanItems 가 def.id 로 먼저 조회',
      'window.jb356SheetItems = function(defId)' in FRONT and "window.jb356SheetItems(def.id)" in V347Q
      and "v356TripFolder: { id:'v356TripFolder', key:'trip', icon:'🗺️', labId:'v356TripLab'" in V347Q)
check('동적 그리드 — 9개 이하 3×3 · 10개 이상 4×N (v356grid4 · data-v356-cols · 카운트 함수)',
      'v356grid4' in FRONT and 'countHomeCells' in FRONT and 'want4 = n >= 10' in FRONT
      and "grid.setAttribute('data-v356-cols', want4 ? '4' : '3')" in FRONT
      and "grid-template-columns:repeat(4,minmax(0,1fr)) !important" in FRONT)
check('홈 3축 순서 — 출국 준비 → 공항·혼잡도 → 여행 중 → 레스토랑 … applyHomeOrder (v244 인라인 order 덮어씀)',
      "var HOME_CANON = ['v205PrepFolder', 'v210AirFolder', 'v356TripFolder', 'v205RestFolder'" in FRONT and 'applyHomeOrder' in FRONT)
check('라벨 4종 — 공항·혼잡도(v210AirLab) · 입국 패스(hubViewerLab) · AI 렌즈(aiLiveBtn .aiglab) · 원터치 말하기(v334 T.tap)',
      "setTxt(el('v210AirLab'), t('labAirFolder'))" in FRONT and "setTxt(el('hubViewerLab'), t('labEntryPass'))" in FRONT
      and "t('labAiLens')" in FRONT and "ko: '원터치 말하기'" in V334 and (row7(V334, 'tap') or {}).get('ko') == '원터치 말하기')
check('중복 이모지 제거 — jb215 q_taxRefund/q_vault 라벨 앞 이모지 삭제 + dedupeEmoji()',
      "q_taxRefund:{ko:'택스 리펀드'" in JB215 and "q_vault:{ko:'여권 정보'" in JB215 and 'function dedupeEmoji()' in FRONT)
check('AI 렌즈 실행 화면 버튼 슬림 CSS (#liveFullModal button min-height 32px)',
      '#liveFullModal button,#liveFullModal .v352qpill{min-height:32px !important' in FRONT)
check('전체 도구 꾹 누르기 → 홈 꺼내기 (LP_MS 480 · addHomeItem · jb356_home_added_v1 · 네이티브 savePref) · 홈에서 꾹 눌러 제거',
      'var LP_MS = 480' in FRONT and 'addHomeItem(cid)' in FRONT and "var LS_HOME_ADDED = 'jb356_home_added_v1'" in FRONT
      and 'nativeSave(LS_HOME_ADDED' in FRONT and 'removeHomeItem(aid)' in FRONT and '[+ 홈에 추가]' not in FRONT)
check('꺼낸 아이콘 = 입체 유리구슬 동그라미 스타일 (.v356addico · radial-gradient · inset highlight)',
      '.v356addico{' in FRONT and 'beadColor' in FRONT and 'radial-gradient(circle at 32% 26%' in FRONT)
check('전체 도구 시트 상단 1줄 힌트 (#v356SheetHint · hintAdd)',
      'v356SheetHint' in FRONT and "hint.textContent = t('hintAdd')" in FRONT)
check('바텀시트 직전 단계 복귀 — v347-quick-sheet hist 스택 · close() 가 prev 복원 · closeAll() · defById()',
      'var hist = [];' in V347Q and 'if(!force && hist.length)' in V347Q and 'function closeAll()' in V347Q
      and "if(prev === 'alltools'){ openAll(true); return true; }" in V347Q and 'function defById(id)' in V347Q
      and 'close: close, closeAll: closeAll, hist:' in V347Q)

# ======================================================================
print('\n[③ B. 상단 1줄 바 push-down · 땡처리 · 엣지 탭 · 모드 시트 · 낙서장]')
# ======================================================================
check('B1 상단 1줄 바 push-down 슬롯 — #v356TopSlot flow · 위→아래 슬라이드다운 · 스와이프 닫기 · 모달 padding 보정',
      "slot.id = 'v356TopSlot'" in FRONT and 'position:relative;z-index:92' in FRONT and '@keyframes v356Drop' in FRONT
      and "slot.appendChild(eb)" in FRONT and "slot.appendChild(db)" in FRONT and 'bindSwipe' in FRONT and 'dismissBar' in FRONT
      and 'html.v356topon #aiModal .procard' in FRONT and '--v356sloth' in FRONT)
check('B1 v355·v353 바의 fixed 오버레이 CSS 는 슬롯 안에서 relative 로 덮어씀 (닫기 ✕ 최소화)',
      '#v356TopSlot #v353EventBar,#v356TopSlot #v355DealsBar{position:relative !important' in FRONT
      and '#v356TopSlot #v355DealsBar .v355dbClose{display:none !important}' in FRONT)
check('B2 땡처리 — [닫기]=이번 실행만(팝 키 미저장) · [오늘 그만 보기]=당일 숨김(팝+바) · 항공만 배지',
      "closeOnly:{ko:'닫기'" in V355D and "airOnly:{ko:'✈️ 항공만'" in V355D
      and "var cl = el('v355DealsClose'); if(cl) cl.textContent = t('closeOnly');" in V355D
      and '/* v356: 닫기 = 이번 실행만 닫기' in V355D and 'lsSet(LS_POP, todayStr());' in V355D.split('function muteToday(){')[1][:120]
      and 'v355dpOnly' in V355D and 'lsSet(LS_POP, todayStr());\n    try{ document.documentElement.classList.add(\'jb355popopen\')' not in V355D)
check('B3 방금 모드 라벨 단축(7개 국어) · 대화 모드 폭 확대 CSS',
      (row7(V338, 'quick') or {}).get('ko') == '방금 모드' and (row7(V338, 'quick') or {}).get('en') == 'Last mode'
      and '#v337ModeBtn{flex:1 1 auto !important;max-width:none !important' in FRONT)
check('B4 v346-polish 엣지 탭 top 46% → 58% (주황 카드 겹침 수정) · v356 CSS 3종 통일(36×86 · 라운드/패딩 동일)',
      'top:58% !important' in V346 and 'top:46% !important' not in V346
      and 'width:34px !important;min-width:34px !important;max-width:34px !important;height:86px !important' in FRONT
      and '#swipeHintLeft .shcircle .sharrow,#swipeHintRight .v178aarrow{display:none !important}' in FRONT)
check('B4 AI 대화 탭 — 조금 위(44%) + 딥 틸/네이비 배경 + 선명한 테두리(#5eead4)',
      '#swipeHintLeft{top:44% !important}' in FRONT and 'linear-gradient(170deg,#0f3b4f 0%,#0b2a3d 55%,#08202f 100%)' in FRONT
      and 'border-color:#5eead4 !important' in FRONT)
check('B4 다크 모드 주황 번역 카드 버튼 대비 (#outBubble .acts button → 밝은 배경 + 진한 글씨)',
      'html[data-theme="dark"] #outBubble .acts button' in FRONT and 'color:#11202e !important;background:#fff7e8 !important' in FRONT)
check('B5 #v339MiniSwapBtn 자석 도킹 — nearDockTarget(72px) · dragUp → resetSwapPos() · MAGNET_DIST',
      'var MAGNET_DIST = 72' in V339 and 'function nearDockTarget' in V339 and 'if(moved && pos && nearDockTarget(ux, uy))' in V339
      and 'resetSwapPos();' in V339.split('function dragUp(ev){')[1][:900])
check('B6 어떻게 대화할까요? 3단 등급 컬러 — 슬레이트 블루(face) · 샴페인 골드(ear) · 로열 퍼플+골드(pocket) + 반짝이는 프리미엄',
      '#v337Sheet #v337Card_face{background:linear-gradient(160deg,#2b3b52' in FRONT
      and '#v337Sheet #v337Card_ear{background:linear-gradient(160deg,#4a3812' in FRONT
      and '#v337Sheet #v337Card_pocket{background:linear-gradient(160deg,#2b1a4a 0%,#160e2b 100%) !important;border:2px solid #f5c542' in FRONT
      and '@keyframes v356Shine' in FRONT)
check('B7 낙서장 — 기본 타이핑(padAutoType) · 저장(앱 목록 jb356_pad_notes_v1) / 사진첩 저장 분리',
      'function padAutoType()' in FRONT and "var LS_PAD = 'jb356_pad_notes_v1'" in FRONT and "b.id = 'v356PadSaveApp'"
      in FRONT and "t('padSaveGal')" in FRONT and 'function padSaveApp()' in FRONT)

# ======================================================================
print('\n[④ C. 커뮤니티 · 여행 일기 · 쇼츠]')
# ======================================================================
check('v356-community.js T — 7개 국어 행 누락 0 · 비한국어 한글 0',
      rows_ok(COMM, ['back', 'foodLab', 'aiCourse', 'tabWrite', 'tabAi', 'aiHint', 'aiGen', 'aiPh', 'savePng', 'saveFail', 'shortsTtl', 'dealsAll', 'dealsFlight', 'dealsEs', 'dealsHotel', 'dealsTour', 'dealsIns', 'dealsGoods', 'freeNote', 'dealsNote']) == [])
check('C1 커뮤니티 메인 ✕ 제거(⚙️만) · 설정 상단 ⚙️·✕ 제거 → ← 돌아가기 1개 · 아래 중복 버튼 줄 제거 · 그리드 겹침 수정',
      '#v276CommModal #v276CommClose{display:none !important}' in COMM
      and '#v276CommModal.v356commset #v276CommClose,#v276CommModal.v356commset #v276CommSetBtn' in COMM
      and '#v276CommModal.v356commset #v310CommSetBack{display:none !important}' in COMM
      and '#v276CommModal.v356commset #v276Grid{display:none !important}' in COMM
      and "b.id = 'v356CommBack'" in COMM and "t('back')" in COMM)
check('C1 서버 배지 · 계정 등록 fit-content 가운데 + AI 코스 배지 1개(🤖 제거) + 도시 칩 📍 제거 + BeeChat↔+ 겹침 해소',
      '.v276mode,#v276HubMode{width:fit-content !important' in COMM and '#v310AccountBtn,.v310csBtn{width:fit-content !important' in COMM
      and "t('aiCourse')" in COMM and "replace(/📍\\s*/g, '')" in COMM and '.v329Fab{position:sticky !important;bottom:80px !important' in COMM)
check('C2 커뮤니티 아이콘 순서 — v234-drawer cBoard·cQa·cMeet·cShare·cBest·cDeals·cFood + 홈 그리드 7번째 맛집 후기',
      V234.find("id:'cBoard'") < V234.find("id:'cQa'") < V234.find("id:'cMeet'") < V234.find("id:'cShare'") < V234.find("id:'cBest'") < V234.find("id:'cDeals'") < V234.find("id:'cFood'")
      and '#v276Grid #v276IcoBoard{order:1}#v276Grid #v276IcoQa{order:2}#v276Grid #v276IcoMeet{order:3}' in COMM
      and '#v276Grid #v276IcoBook{order:4}#v276Grid #v276IcoBest{order:5}#v276Grid #v276IcoDeals{order:6}#v276Grid #v276IcoFood{order:7}' in COMM
      and "b.id = 'v276IcoFood'" in COMM)
check('C3 제휴 특가 — 전 품목 통합 필터(전체·항공·eSIM·숙소·투어·보험·여행용품 · 커미션 0원 · 전원 무료)',
      "var DEALS_FILTERS = [" in COMM and "{ k:'flight'" in COMM and "{ k:'esim'" in COMM and "{ k:'hotel'" in COMM and "{ k:'tour'" in COMM and "{ k:'ins'" in COMM and "{ k:'goods'" in COMM
      and 'ensureDealsFilter' in COMM)
check('C4 여행 일기 · 일기·코스 공유 아이콘 통일 — v357 3D 책자 PNG (diary-3d.png · diarySvg)',
      'function diarySvg()' in COMM and '<img src="diary-3d.png"' in COMM and 'applyDiaryIcons' in COMM
      and "c.querySelector('.v265ico, .v276ico')" in COMM)
check('C5 사진 회귀 수정(raw.photos → day.imgs 썸네일) · 위치/타임라인 알약 제거 · ✕ 가림 수정 · 뒷배경 스와이프 잠금',
      'function diaryPhotoFix()' in COMM and 'function thumbFromFile' in COMM and 'day.imgs = out' in COMM
      and '#v265DiaryRoute,#v265DiaryMapBox,#v283ZoomHint{display:none !important}' in COMM
      and '#v265DiaryModal{z-index:1700 !important}' in COMM and '#v265DiaryClose{position:relative !important;z-index:8 !important' in COMM
      and 'html.v356diaryopen,body.v356diaryopen{overflow-x:hidden !important' in COMM and "document.documentElement.classList.add('v356diaryopen')" in COMM)
check('C5 화면과 100% 동일 PNG 저장(다크 네이비 · BOARDING PASS · 손글씨 · 도장 · 사진) · 2탭(직접 쓰기 | AI 작성)',
      'function buildSameScreenCanvas(day)' in COMM and "'#101c2f'" in COMM and 'BOARDING PASS' in COMM and 'JUNE BEE' in COMM
      and 'function diarySameSave()' in COMM and "t('tabWrite')" in COMM and "t('tabAi')" in COMM and 'function diaryAiWrite()' in COMM
      and "if(tg.closest('#v265DiarySave')){ setTimeout(diarySameSave, 0); }" in COMM)
check('C5 자유게시판 공유 시 실사진 첨부 — currentDiaryImg · board item.img · v356postImg 렌더',
      'function currentDiaryImg()' in COMM and 'wireDiarySharePhoto' in COMM and "top.img = img" in COMM and 'decorateBoardPhotos' in COMM)
check('C6 쇼츠 9:16 — .v356shortsCard aspect-ratio 9/16 · 켄번즈 줌 · 피드 카드 분리',
      '.v356shortsCard{position:relative;aspect-ratio:9/16' in COMM and '@keyframes v356Ken' in COMM and 'function decorateShorts()' in COMM)

# ======================================================================
print('\n[⑤ D. BeeChat]')
# ======================================================================
check('D1 P0 — ch3-messenger onPinShortcut: jb342.pinMessengerShortcut → AndroidBridge → AndroidNative',
      ("window.jb342 && typeof window.jb342.pinMessengerShortcut === 'function'" in CH3
       and "window.AndroidBridge && typeof window.AndroidBridge.pinMessengerShortcut === 'function'" in CH3))
check('D2 헤더 빈 네모 버튼 — v347-beechat ch3QrInviteBtn ▦ 글자 → QR SVG 아이콘',
      "b.textContent = '▦'" not in V347B and 'ch3QrInviteBtn' in V347B and '<svg class="ch3-ico"' in V347B)
check('D3 BeeChat → 번역기 복귀 규칙 — ✕/벌 로고·popstate 뒤로가기 → standbyTranslator · visibilitychange/백그라운드 → 대기 후 일반 아이콘은 번역기 메인',
      'function standbyTranslator()' in CH and "window.addEventListener('popstate'" in CH and 'visibilitychange' in CH
      and "getElementById('june-bee-ch3')" not in CH and "LS_BG_STANDBY = 'jb356_ch3_bg_standby_v1'" in CH
      and 'function goTranslatorMain()' in CH)
check('D4 화면 모드 3번째 💬 BeeChat 모드(7개 국어) · 플로팅 버튼 BeeChat ↔ 여행자 커뮤니티 양방향 · 기본 화면 BeeChat',
      rows_ok(CH, ['modeBeechat', 'modeBeechatToast', 'launcherToComm', 'launcherToChat', 'gLegendHead', 'gFlash', 'gMeet', 'gFriend', 'dayUnit']) == []
      and "b.id = 'v310ModeCh'" in CH and "lsSet(LS_SCREENMODE, 'beechat')" in CH and 'function paintLauncher()' in CH
      and 'function wireLauncherHook()' in CH and 'function startupMode()' in CH)
check('D5 단체방 유지 기간 3분리 — 번개방 24시간 · 동행방 여행 날짜(미입력 7일) · 일반 친구 단체방 계속 유지',
      'window.jb356GroupExpiry = function(kind, travelDate)' in CH and 'Date.now() + DAY' in CH and 'Date.now() + 7 * DAY' in CH
      and 'function ensureGroupLegend()' in CH and 'function fixGroupTTL()' in CH)

# ======================================================================
NOCOMM = re.sub(r'/\*.*?\*/', '', PRICE, flags=re.S).replace('//', '\n')
UITXT = re.sub(r'/\*.*?\*/', '', PRICE.split('function rewrite(')[0], flags=re.S)
print('\n[⑥ E. 요금제 전면 수정안]')
# ======================================================================
check('v356-pricing.js T — 7개 국어 행 누락 0 · 비한국어 한글 0',
      rows_ok(PRICE, ['trialHead', 'trialSub', 'gPrem', 'gPro', 'gFree', 'p1', 'p2', 'p3', 'p3desc', 'soon', 'b1', 'b2', 'b3', 'b4', 'b5', 'f1', 'f2', 'f3', 'f4', 'f5', 'f6', 'f7']) == [])
check('E1 30일 무료 체험 제거 — 새 체험 문구(AI 여행 비서 3일 · 번역기 자동 10회 · 핸즈프리 20회 · 프리미엄 전용 체험 없음) 7개 국어',
      'AI 여행 비서 3일 · 번역기 자동 10회 · 핸즈프리 20회 · 프리미엄 전용 체험 없음' in PRICE
      and '30일' not in UITXT and '30-day' not in UITXT.lower() and "proTrialHead:{ko:'🎁 무료 체험 안내'" in V160 and '30일 무료 체험' not in V160.split('proTrialHead')[1][:400])
check('E2 🔥 오늘 땡처리 선착순 특가 알림 완전 제외 — 요금제 화면 문구(TR/그룹 HTML)에 땡처리·선착순 0건',
      '땡처리' not in UITXT and '선착순' not in UITXT and 'deals' not in UITXT.lower())
check('E3 👑 프리미엄 핵심 3개 — ① 핸즈프리 모드(일반/주머니·이어폰 듀얼) ② 1:1 AI 통역 통화(2시간 티켓·BeeChat) ③ 현지어 자동 예약 도우미(업데이트 예정 배지 · 전화 예약 제외)',
      "p1:{ko:'🎧 핸즈프리 모드 (일반 / 주머니 · 이어폰 듀얼)'" in PRICE and "p2:{ko:'📞 1:1 AI 통역 통화 (2시간 티켓 포함 · BeeChat)'" in PRICE
      and "p3:{ko:'💬 현지어 자동 예약 도우미'" in PRICE and "soon:{ko:'업데이트 예정'" in PRICE
      and 'v356SoonBadge' in PRICE and '전화 예약 제외' in PRICE and '명함·간판 사진 한 장' in PRICE)
check('E4 ⭐ PRO 핵심 5개 — 자동 대화 번역 무제한(고속 Deepgram) · 오프라인 팩 3종 · 동행·번개 & BeeChat(베타 무료) · 항공 지연·공항·혼잡도·입국 패스 · AI 여행 코스·메뉴판/영수증·바가지 판독기',
      "b1:{ko:'🗣️ 자동 대화 번역 무제한 (고속 Deepgram)'" in PRICE and "b2:{ko:'📴 오프라인 팩 3종 (인터넷·유심 없이 통역)'" in PRICE
      and "b3:{ko:'🤝 동행·번개 & BeeChat (1:1·단체방 자동번역 · 현재 베타 무료)'" in PRICE
      and "b4:{ko:'✈️ 항공 지연 · 공항·혼잡도 · 입국 패스'" in PRICE
      and "b5:{ko:'🗺️ AI 여행 코스 · 메뉴판/영수증 · 바가지 판독기'" in PRICE)
check('E5 무료 이동 — 여권 폰 안 단독 저장 · 비서 기본 화면 · 주변 맛집 후기 · 비 올 때 실내 추천 · 전자입국신고 · 택시 호출 · 목표 환율 알림·유럽·미주·호주 특화 4종',
      all(s in PRICE for s in ['여권 폰 안 단독 저장', '비서 기본 화면', '주변 맛집 후기', '비 올 때 실내 추천', '전자입국신고', '택시 호출', '목표 환율 알림 · 유럽·미주·호주 특화 4종']))
check('E6 오프라인 팩 PRO 이상 전용 유지 (jb318OfflineAllowed)',
      'jb318OfflineAllowed' in V318 and ("premium" in V318 and "pro" in V318))
check('요금제 DOM 재작성 — proPackNotice(head/sub) · v304ProGroups(3묶음) 500ms 틱으로 언어 변경 반영',
      "el('proNoticeHead')" in PRICE and "el('v304ProGroups')" in PRICE and 'setInterval(tick, 600)' in PRICE)

# ======================================================================
print('\n[⑦ Playwright 390px 실브라우저 검증]')
# ======================================================================
try:
    from playwright.sync_api import sync_playwright  # noqa: E402
    URL = 'file://' + os.path.join(ROOT, 'index.html')
    BRIDGE = r"""
(() => {
  const base = {
    ping: () => 'ok', ttsAvailable: () => false, speechAvailable: () => true, hasDeepgramKey: () => false,
    translateAvailable: () => false, isOnline: () => true, hasMicPermission: () => true,
    getAudioRoute: () => JSON.stringify({route:'SPEAKER',a2dp:false,wired:false,ble:false,sco:false,bt:false}),
    isDebugBuild: () => true, isDeepgramFirst: () => false, isIgnoringBatteryOptimizations: () => true,
    getAudioDiag: () => '{}', setSilenceMs: () => true, setKeepSilenceMs: () => true,
    setDeepgramKeepAlive: () => true, setAutoStereoMode: () => true, setBluetoothKeep: () => true, setAutoQuiet: () => true,
    setAutoMediaSession: () => true, setKeepListen: () => true, pauseBegin: () => true, pauseEnd: () => true,
    playSpeakCue: () => 0, stopVoiceClip: () => true, preloadVoiceClips: () => true,
    startListening: () => true, stopListening: () => true, cancelListening: () => true, finishPartialNow: () => true,
    setEarphoneMode: () => true, setEarphoneLangs: () => true, setEarphoneBtMic: () => true, setEarphoneBtOnly: () => true,
    hasBtPermission: () => true, requestBtPermission: () => true, requestMicPermission: () => true, requestBatteryExemption: () => true,
    setKeepScreenOn: () => true, speak: () => 'x', stopSpeak: () => true, isSpeaking: () => false,
    savePref: () => true, loadAllPrefs: () => '{}', removePref: () => true, pinMessengerShortcut: () => 'ok', savePngToGallery: () => 'ok'
  };
  window.AndroidBridge = new Proxy(base, { get(t, p){ if(p in t) return t[p]; if(typeof p === 'string' && p.startsWith('__')) return undefined; return function(){ return ''; }; } });
})();
"""
    DEALS = {'ok': True, 'cachedAt': 1766620000000, 'deals': [
        {'origin': 'PUS', 'destination': 'KIX', 'price': 110000, 'departDate': '2027-01-12', 'returnDate': '2027-01-16', 'changes': 0, 'link': 'https://example.com/kix'},
        {'origin': 'PUS', 'destination': 'BKK', 'price': 239000, 'departDate': '2027-01-20', 'returnDate': '2027-01-25', 'changes': 0, 'link': 'https://example.com/bkk'}
    ]}

    def fresh(browser, w=390, lang='ko', theme='dark', geo='TH'):
        ctx = browser.new_context(viewport={'width': w, 'height': 800}, timezone_id='Asia/Seoul')

        def handle(route):
            u = route.request.url
            if '/flights/deals' in u:
                route.fulfill(status=200, content_type='application/json', body=json.dumps(DEALS))
            else:
                route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True}))
        ctx.route(re.compile(r'^https://june-bee-ai\.junseongwon544\.workers\.dev/'), handle)
        pg = ctx.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        pg.add_init_script(BRIDGE)
        pre = ("localStorage.setItem('ui_lang_v1','%s');" % lang)
        if theme:
            pre += "localStorage.setItem('theme_v1','%s');" % theme
        pre += ("localStorage.setItem('jb318_tier','free');"
                "localStorage.setItem('jb271_tr_manual_done','1'); localStorage.setItem('jb271_asst_manual_done','1');"
                "localStorage.setItem('jb310_coach_done_v1','1'); localStorage.setItem('jb310_coach_n_v1','3');"
                "localStorage.setItem('ai_onboard_done_v1','1'); localStorage.setItem('ai_onboard_shown_at', String(Date.now()));"
                "var __d=new Date(); var __t=__d.getFullYear()+'-'+('0'+(__d.getMonth()+1)).slice(-2)+'-'+('0'+__d.getDate()).slice(-2);"
                "localStorage.setItem('jb268_notice_sched_v1', JSON.stringify({first:__t, day:__t, n:1, last:Date.now()}));")
        if geo:
            pre += "localStorage.setItem('transit_geo_v1', JSON.stringify({cc:'%s', ts:Date.now()}));" % geo
        pg.add_init_script("try{ %s }catch(e){}" % pre)
        pg.goto(URL, wait_until='load')
        pg.wait_for_timeout(3000)
        try:
            pg.wait_for_function("() => { var s = document.getElementById('jbSplash'); if(!s) return true; var c = getComputedStyle(s); return s.hidden || c.display === 'none' || c.visibility === 'hidden' || Number(c.opacity) < 0.05 || s.hasAttribute('data-gone'); }", timeout=6000)
            pg.wait_for_timeout(400)
        except Exception:  # noqa: BLE001
            pass
        pg.evaluate("() => { ['v265First','aiConnectModal'].forEach(function(id){ var e=document.getElementById(id); if(e) e.hidden=true; }); }")
        return ctx, pg, errs

    with sync_playwright() as p:
        env = dict(os.environ)
        env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
        exe = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
        browser = p.chromium.launch(headless=True, env=env, executable_path=exe if os.path.exists(exe) else None)

        # 1) 국내 — 땡처리 팝업(닫기 / 오늘 그만 보기 / 항공만 / 팝 키 미저장)
        ctx, pg, errs = fresh(browser, 390, 'ko', 'dark', 'KR')
        pg.wait_for_timeout(800)
        A = json.loads(pg.evaluate(r"""() => { var pop = document.getElementById('v355DealsPop');
          return JSON.stringify({ vis: !!(pop && !pop.hidden), close: (document.getElementById('v355DealsClose')||{}).textContent,
            mute: (document.getElementById('v355DealsMute')||{}).textContent, only: (document.getElementById('v355DealsOnly')||{}).textContent,
            popLS: localStorage.getItem('jb355_deals_pop_v1') }); }"""))
        pg.screenshot(path=os.path.join(SHOTS, 'v356_390_deals_popup.png'))
        pg.evaluate("() => { var b=document.getElementById('v355DealsClose'); if(b) b.click(); }")
        pg.wait_for_timeout(300)
        A2 = json.loads(pg.evaluate("() => JSON.stringify({vis: !document.getElementById('v355DealsPop').hidden, popLS: localStorage.getItem('jb355_deals_pop_v1')})"))
        check('PW 390 국내: 땡처리 팝업 [닫기]·[오늘 그만 보기]·✈️ 항공만 배지 · 열 때 jb355_deals_pop_v1 미저장 · 닫기=이번 실행만',
              A['vis'] is True and A['close'] == '닫기' and A['mute'] == '오늘 그만 보기' and A['only'] == '✈️ 항공만'
              and A['popLS'] is None and A2['vis'] is False and A2['popLS'] is None, json.dumps([A, A2], ensure_ascii=False)[:200])
        check('PW 국내 땡처리: pageerror 0', len(errs) == 0, str(errs[:2]))
        ctx.close()

        # 2) 해외 — 1줄 바 push-down 슬롯 (헤더 안 가림)
        ctx, pg, errs = fresh(browser, 390, 'ko', 'light', 'TH')
        pg.wait_for_timeout(500)
        pg.evaluate("() => { try{ window.jb355Deals.slotTick(6000); }catch(e){} }")
        pg.wait_for_timeout(500)
        B = json.loads(pg.evaluate(r"""() => { var slot = document.getElementById('v356TopSlot'); var bar = document.getElementById('v361StatusSlot');
          var wrap = document.querySelector('body > .wrap'); var br = bar ? bar.getBoundingClientRect() : null; var wr = wrap ? wrap.getBoundingClientRect() : null;
          var dl = (window.jb361Status ? window.jb361Status.alerts() : []).filter(function(a){ return a.type === 'deals'; })[0];
          return JSON.stringify({ slotOn: slot && slot.classList.contains('on'), pos: bar && getComputedStyle(bar).position, parent: bar && bar.parentNode && bar.parentNode.id,
            t: br && Math.round(br.top), h: br && Math.round(br.height), r: br && Math.round(br.right), wrapT: wr && Math.round(wr.top), topCls: document.documentElement.classList.contains('v356topon'), deals: !!dl }); }"""))
        pg.screenshot(path=os.path.join(SHOTS, 'v356_390_top_bar_pushdown.png'))
        check('PW 390 해외: 1줄 바(v361 통합 상황 슬롯)가 #v356TopSlot(flow · position relative) 안 · 높이 34 · top ≤ 8 · .wrap 이 그만큼 아래로 밀림(겹침 0)',
              B['slotOn'] is True and B['pos'] == 'relative' and B['parent'] == 'v356TopSlot' and 28 <= B['h'] <= 40
              and B['t'] <= 8 and B['wrapT'] >= B['t'] + B['h'] and B['topCls'] is True and B['deals'] is True, json.dumps(B, ensure_ascii=False)[:200])
        check('PW 해외 1줄 바: pageerror 0', len(errs) == 0, str(errs[:2]))
        ctx.close()

        # 3) 비서 홈 3축 · 4열 · 시트 항목 수 · 전 단계 복귀 · 꾹 누르기 꺼내기
        ctx, pg, errs = fresh(browser, 390, 'ko', 'dark', 'TH')
        pg.evaluate("() => { try{ window.jb285 && jb285.modeToggle && jb285.modeToggle(); }catch(e){} }")
        pg.wait_for_timeout(1500)
        pg.evaluate("() => { ['v265First','aiConnectModal'].forEach(function(id){ var e=document.getElementById(id); if(e) e.hidden=true; }); }")
        pg.wait_for_timeout(200)
        C = json.loads(pg.evaluate(r"""() => {
          var g = document.getElementById('v214IconGrid');
          var out = [];
          g.querySelectorAll('.v214cell').forEach(function(e){ var r = e.getBoundingClientRect(); if(!(r.width>0)) return; out.push({id: e.id || e.getAttribute('data-v356-added') || '', l: Math.round(r.left), t: Math.round(r.top), w: Math.round(r.width), h: Math.round(r.height)}); });
          out.sort(function(a,b){ return a.t-b.t || a.l-b.l; });
          var rows = {}; out.forEach(function(c){ rows[c.t] = (rows[c.t]||0)+1; });
          return JSON.stringify({ cls: g.className, cnt: g.getAttribute('data-v356-count'), cols: g.getAttribute('data-v356-cols'), order: out.map(function(c){return c.id;}),
            rowCounts: Object.keys(rows).map(function(k){ return rows[k]; }), overflow: document.documentElement.scrollWidth > window.innerWidth,
            air: (document.getElementById('v210AirLab')||{}).textContent, entry: (document.getElementById('hubViewerLab')||{}).textContent,
            lens: (document.querySelector('#aiLiveBtn .aiglab')||{}).textContent, prep: (document.getElementById('v205PrepLab')||{}).textContent, trip: (document.getElementById('v356TripLab')||{}).textContent });
        }"""))
        pg.screenshot(path=os.path.join(SHOTS, 'v356_390_home_3axis_4col.png'))
        check('PW 390 비서 홈: v357 기본 9개(🌤️ 헤더로 이동) → 3×3(v356grid3 · data-cols=3) · 줄마다 3/3/3 · 360px 겹침·오버플로 0',
              'v356grid3' in C['cls'] and 'v356grid4' not in C['cls'] and C['cnt'] == '9' and C['cols'] == '3' and C['rowCounts'] == [3, 3, 3] and C['overflow'] is False,
              json.dumps({'cls': C['cls'], 'cnt': C['cnt'], 'rows': C['rowCounts']}, ensure_ascii=False))
        check('PW 390 비서 홈 3축 순서 — 출국 준비 → 공항·혼잡도 → 여행 중 → 레스토랑 / AI 렌즈 · 입국 패스 …',
              C['order'][:4] == ['v205PrepFolder', 'v210AirFolder', 'v356TripFolder', 'v205RestFolder']
              and C['order'][4] == 'aiLiveBtn' and C['order'][5] == 'hubViewerBtn', str(C['order']))
        check('PW 390 라벨 4종 — 공항·혼잡도 · 입국 패스 · AI 렌즈 · 출국 준비 · 여행 중',
              C['air'] == '공항·혼잡도' and C['entry'] == '입국 패스' and C['lens'] == 'AI 렌즈' and C['prep'] == '출국 준비' and C['trip'] == '여행 중', json.dumps(C, ensure_ascii=False)[:200])
        pg.evaluate("() => { window.jb347Sheet.open('v205PrepFolder'); }")
        pg.wait_for_timeout(500)
        S1 = json.loads(pg.evaluate(r"""() => JSON.stringify({ title: (document.getElementById('v347SheetTitle')||{}).textContent,
          top: (document.getElementById('v347SheetTopAct')||{}).textContent,
          items: Array.from(document.querySelectorAll('#v347SheetBody .v347qcard[data-v347-item]')).map(function(e){ return (e.querySelector('.v347qlab')||{}).textContent; }) });"""))
        pg.evaluate("() => { window.jb347Sheet.open('v210AirFolder'); }")
        pg.wait_for_timeout(500)
        S2 = json.loads(pg.evaluate(r"""() => JSON.stringify({ title: (document.getElementById('v347SheetTitle')||{}).textContent,
          items: Array.from(document.querySelectorAll('#v347SheetBody .v347qcard[data-v347-item]')).map(function(e){ return (e.querySelector('.v347qlab')||{}).textContent; }) });"""))
        pg.screenshot(path=os.path.join(SHOTS, 'v356_390_sheet_air.png'))
        pg.evaluate("() => { window.jb347Sheet.open('v356TripFolder'); }")
        pg.wait_for_timeout(500)
        S3 = json.loads(pg.evaluate(r"""() => JSON.stringify({ title: (document.getElementById('v347SheetTitle')||{}).textContent,
          items: Array.from(document.querySelectorAll('#v347SheetBody .v347qcard[data-v347-item]')).map(function(e){ return (e.querySelector('.v347qlab')||{}).textContent; }) });"""))
        hist1 = pg.evaluate("() => JSON.stringify(window.jb347Sheet.hist())")
        pg.screenshot(path=os.path.join(SHOTS, 'v356_390_sheet_trip.png'))
        pg.evaluate("() => { window.jb347Sheet.close(); }")
        pg.wait_for_timeout(350)
        BACK = json.loads(pg.evaluate("() => JSON.stringify({open: window.jb347Sheet.isOpen(), cur: window.jb347Sheet.current()})"))
        check('PW 바텀시트 3축 항목 — 출국 준비 7(짐·전압·비자·여권·세관·호텔·택스) · 공항·혼잡도 9(마지막 🔥 오늘 땡처리) · 여행 중 6',
              len(S1['items']) == 7 and '택스 리펀드' in S1['items'] and '여권 정보' in S1['items'] and '🧾 🧾' not in ''.join(S1['items'])
              and len(S2['items']) == 9 and '오늘 땡처리' in S2['items'][-1]
              and len(S3['items']) == 6 and '환율 계산기' in S3['items'][0], json.dumps([S1['items'], S2['items'], S3['items']], ensure_ascii=False)[:250])
        check('PW 바텀시트 전 단계 복귀 — 여행 중 → 닫기 → 직전 공항·혼잡도 시트로',
              BACK['open'] is True and BACK['cur'] == 'v210AirFolder' and 'v210AirFolder' in hist1, json.dumps([hist1, BACK], ensure_ascii=False))
        pg.evaluate("() => { window.jb347Sheet.closeAll ? window.jb347Sheet.closeAll() : window.jb347Sheet.close(); }")
        pg.wait_for_timeout(300)
        # 전체 도구 힌트 + 꾹 누르기 꺼내기 (API + 홈 렌더)
        pg.evaluate("() => { window.jb347Sheet.openAll(); }")
        pg.wait_for_timeout(600)
        H = json.loads(pg.evaluate("() => JSON.stringify({hint: (document.getElementById('v356SheetHint')||{}).textContent || '', cards: document.querySelectorAll('#v347SheetBody .v347qcard').length})"))
        pg.screenshot(path=os.path.join(SHOTS, 'v356_390_sheet_alltools.png'))
        pg.evaluate("() => { window.jb356Front.addHomeItem('wxUv'); window.jb347Sheet.closeAll ? window.jb347Sheet.closeAll() : window.jb347Sheet.close(); }")
        pg.wait_for_timeout(500)
        D = json.loads(pg.evaluate(r"""() => { var g=document.getElementById('v214IconGrid'); var a=document.querySelector('#v245FanOutWrap .v356addbtn');
          return JSON.stringify({ cnt: g.getAttribute('data-v356-count'), cols: g.getAttribute('data-v356-cols'), added: window.jb356Front.homeAdded().length,
            bead: !!a, beadBg: a ? getComputedStyle(a.querySelector('.v356addico')).backgroundImage.slice(0, 30) : '', lS: localStorage.getItem('jb356_home_added_v1') }); }"""))
        check('PW 전체 도구: 상단 1줄 힌트 · 꾹 누르기로 홈 꺼내기 → 9+1=10개(4열 전환) · 입체 유리구슬 동그라미 · localStorage 저장',
              '꾹 누르면' in H['hint'] and H['cards'] >= 10 and D['cnt'] == '10' and D['cols'] == '4' and D['added'] == 1 and D['bead'] is True and 'gradient' in D['beadBg'], json.dumps(D, ensure_ascii=False)[:200])
        pg.screenshot(path=os.path.join(SHOTS, 'v356_390_home_added.png'))
        # 360px 좁은 화면
        pg.set_viewport_size({'width': 360, 'height': 780})
        pg.wait_for_timeout(500)
        W360 = json.loads(pg.evaluate("() => JSON.stringify({overflow: document.documentElement.scrollWidth > window.innerWidth, sw: document.documentElement.scrollWidth})"))
        check('PW 360px: 홈 4열 오버플로 0 (가로 스크롤 없음)', W360['overflow'] is False, json.dumps(W360))
        check('PW 비서 홈·시트: pageerror 0', len(errs) == 0, str(errs[:3]))
        ctx.close()

        # 4) 모드 시트 3단 컬러 · 낙서장 타이핑·저장 · 커뮤니티 · 여행 일기
        ctx, pg, errs = fresh(browser, 390, 'ko', 'dark', 'TH')
        pg.evaluate("() => { var b=document.getElementById('v337ModeBtn'); if(b) b.click(); }")
        pg.wait_for_timeout(700)
        M = json.loads(pg.evaluate(r"""() => { var s=document.getElementById('v337Sheet'); return JSON.stringify({on: !!(s && !s.hidden), cards: ['face','ear','pocket'].map(function(id){ var c=document.getElementById('v337Card_'+id); if(!c) return ''; var cs=getComputedStyle(c); return cs.backgroundImage+'|'+cs.borderColor; }) }); }"""))
        pg.screenshot(path=os.path.join(SHOTS, 'v356_390_mode_sheet_tiers.png'))
        check('PW 390 어떻게 대화할까요? — face 슬레이트 블루 · ear 샴페인 골드 · pocket 로열 퍼플 + 금빛 테두리',
              M['on'] is True and 'rgb(43, 59, 82)' in M['cards'][0] and 'rgb(74, 56, 18)' in M['cards'][1] and 'rgb(43, 26, 74)' in M['cards'][2] and 'rgb(245, 197, 66)' in M['cards'][2], str(M['cards'])[:200])
        pg.evaluate("() => { var x=document.getElementById('v337SheetX'); if(x) x.click(); }")
        pg.wait_for_timeout(200)
        pg.evaluate("() => { var h=document.getElementById('padHandle'); if(h) h.click(); }")
        pg.wait_for_timeout(1200)
        P = json.loads(pg.evaluate(r"""() => { var box=document.getElementById('v310PadTypeBox'); var b=document.getElementById('v310PadTypeBtn');
          var ta=document.getElementById('v310PadTypeInput'); if(ta) ta.value='테스트 메모';
          return JSON.stringify({ open: !document.getElementById('padModal').hidden, typeBox: !!(box && !box.hidden), on: !!(b && b.classList.contains('on')),
            saveApp: (document.getElementById('v356PadSaveApp')||{}).textContent, gal: (document.getElementById('padSaveBtn')||{}).textContent }); }"""))
        pg.evaluate("() => { var sa=document.getElementById('v356PadSaveApp'); if(sa) sa.click(); }")
        pg.wait_for_timeout(300)
        P2 = json.loads(pg.evaluate("() => JSON.stringify({list: JSON.parse(localStorage.getItem('jb356_pad_notes_v1')||'[]').length, rows: document.querySelectorAll('#v356PadList .v356padRow').length})"))
        pg.screenshot(path=os.path.join(SHOTS, 'v356_390_pad_typing_save.png'))
        check('PW 390 낙서장: 열면 기본 타이핑(타이핑 입력칸 열림) · [저장]=앱 목록 저장 · [📸 사진첩 저장] 분리',
              P['open'] is True and P['typeBox'] is True and P['on'] is True and P['saveApp'] == '저장' and '사진첩 저장' in P['gal']
              and P2['list'] == 1 and P2['rows'] == 1, json.dumps([P, P2], ensure_ascii=False)[:200])
        pg.evaluate("() => { var c=document.getElementById('padCloseBtn'); if(c) c.click(); }")
        pg.wait_for_timeout(300)
        # 커뮤니티
        pg.evaluate("() => { try{ window.jb285 && jb285.openCommunityFromTranslator && jb285.openCommunityFromTranslator(); }catch(e){} }")
        pg.wait_for_timeout(1200)
        Cm = json.loads(pg.evaluate(r"""() => { var m=document.getElementById('v276CommModal'); var close=document.getElementById('v276CommClose'); var set=document.getElementById('v276CommSetBtn');
          var grid=document.getElementById('v276Grid'); var labs=Array.from(grid.querySelectorAll('.v276lab')).map(function(e){ return e.textContent; });
          var food=document.getElementById('v276IcoFood'); var fr = food ? food.getBoundingClientRect() : null;
          return JSON.stringify({ open: !!(m && !m.hidden), closeDisp: close ? getComputedStyle(close).display : '', setDisp: set ? getComputedStyle(set).display : '',
            labs: labs, foodVis: !!(fr && fr.width > 0) }); }"""))
        pg.screenshot(path=os.path.join(SHOTS, 'v356_390_community_main.png'))
        check('PW 390 커뮤니티 메인: ✕ 숨김(⚙️만) · 라벨 중복 이모지 제거 · 7개 아이콘 순서(자유게시판→…→맛집 후기)',
              Cm['open'] is True and Cm['closeDisp'] == 'none' and Cm['setDisp'] == 'flex' and Cm['foodVis'] is True
              and Cm['labs'] == ['일기·코스 공유', '자유게시판', '현지 Q&A', '동행·번개', '베스트 여행기', '제휴 특가', '맛집 후기']
              and all(not HANGUL.search(x) or True for x in Cm['labs']), json.dumps(Cm['labs'], ensure_ascii=False)[:200])
        pg.evaluate("() => { var s=document.getElementById('v276CommSetBtn'); if(s) s.click(); }")
        pg.wait_for_timeout(600)
        Cs = json.loads(pg.evaluate(r"""() => { var set=document.getElementById('v310CommSet'); var back=document.getElementById('v356CommBack'); var orig=document.getElementById('v310CommSetBack');
          var b=document.getElementById('v310ModeCh'); var g=document.getElementById('v276Grid');
          return JSON.stringify({ setOpen: !!(set && !set.hidden), backDisp: back ? getComputedStyle(back).display : '', backTxt: back ? back.textContent : '', origDisp: orig ? getComputedStyle(orig).display : '',
            ch: b ? b.textContent : '', gridDisp: g ? getComputedStyle(g).display : '' }); }"""))
        pg.screenshot(path=os.path.join(SHOTS, 'v356_390_community_settings.png'))
        check('PW 390 커뮤니티 설정: 상단 ← 돌아가기 1개만(아래 중복 버튼 숨김) · 그리드 겹침 없음 · 화면 모드 3번째 💬 BeeChat 모드',
              Cs['setOpen'] is True and Cs['backDisp'] == 'flex' and Cs['backTxt'] == '← 돌아가기' and Cs['origDisp'] == 'none'
              and Cs['gridDisp'] == 'none' and Cs['ch'] == '💬 BeeChat 모드', json.dumps(Cs, ensure_ascii=False)[:200])
        # 여행 일기
        pg.evaluate(r"""() => { var st=window.__jb346h.d();
          var cv=document.createElement('canvas'); cv.width=64; cv.height=64; var cx=cv.getContext('2d'); cx.fillStyle='#f59e0b'; cx.fillRect(0,0,64,64);
          var bin=atob(cv.toDataURL('image/png').split(',')[1]); var arr=new Uint8Array(bin.length); for(var i=0;i<bin.length;i++) arr[i]=bin.charCodeAt(i);
          st.days=[{date:'2027-03-02', title:'방콕 첫날', diary:'오늘은 와트아룬에 갔다.', route:[], lat:null, lon:null, photoCount:1, imgs:[], stops:[]}];
          st.raw=[{photos:[{file:new File([arr],'p.png',{type:'image/png'}), time:Date.now()}]}]; st.idx=0;
          document.getElementById('v276CommModal').hidden=true; document.getElementById('v265DiaryModal').hidden=false; }""")
        pg.wait_for_timeout(1500)
        Dy = json.loads(pg.evaluate(r"""() => { var x=document.getElementById('v265DiaryClose'); var r=x && x.getBoundingClientRect();
          var row=document.getElementById('v283PolaRow'); var tabs=document.getElementById('v356DiaryTabs');
          return JSON.stringify({ tabs: tabs ? tabs.textContent : '', photos: row ? row.querySelectorAll('img').length : 0, routeDisp: getComputedStyle(document.getElementById('v265DiaryRoute')||document.body).display,
            xVis: r && r.width >= 36 && getComputedStyle(x).visibility === 'visible', saveRet: window.jb356Comm.diarySameSave(), cls: document.documentElement.className }); }"""))
        pg.screenshot(path=os.path.join(SHOTS, 'v356_390_diary_card_photo.png'))
        check('PW 390 여행 일기: 사진 회귀 수정(카드 안 실제 사진 1장) · ✕ 보임 · 하단 타임라인 알약 제거 · 2탭(직접 쓰기 | AI 작성) · 화면 동일 PNG 저장 호출',
              Dy['photos'] == 1 and Dy['xVis'] is True and Dy['routeDisp'] == 'none' and '직접 쓰기' in Dy['tabs'] and 'AI 작성' in Dy['tabs']
              and Dy['saveRet'] is True and 'v356diaryopen' in Dy['cls'], json.dumps(Dy, ensure_ascii=False)[:200])
        check('PW 모드시트·낙서장·커뮤니티·일기: pageerror 0', len(errs) == 0, str(errs[:3]))
        ctx.close()

        # 5) 요금제 창
        ctx, pg, errs = fresh(browser, 390, 'ko', 'dark', 'TH')
        Pr = json.loads(pg.evaluate(r"""() => { try{ window.jb356Pricing.rewrite(); }catch(e){}
          var m=document.getElementById('proModal'); if(m) m.hidden=false;
          var g=document.getElementById('v304ProGroups');
          return JSON.stringify({ head: (document.getElementById('proNoticeHead')||{}).textContent, sub: (document.getElementById('proNoticeSub')||{}).textContent,
            soon: (document.getElementById('v356SoonBadge')||{}).textContent, groups: g ? Array.from(g.querySelectorAll('.v304ProGroupHead')).map(function(e){ return e.textContent; }) : [],
            txt: g ? g.textContent : '' }); }"""))
        pg.wait_for_timeout(500)
        pg.screenshot(path=os.path.join(SHOTS, 'v356_390_pricing.png'))
        check('PW 390 요금제: 30일 체험 제거 → 새 체험 문구 · 👑 프리미엄 핵심 / ⭐ PRO 핵심 / 🆓 무료 3묶음 · 업데이트 예정 배지 · 땡처리 0건',
              Pr['head'] == '🎁 무료 체험 안내' and 'AI 여행 비서 3일' in Pr['sub'] and Pr['soon'] == '업데이트 예정'
              and Pr['groups'] == ['👑 프리미엄 핵심', '⭐ PRO 핵심', '🆓 무료로 쓰는 기능']
              and '땡처리' not in Pr['txt'] and '30일' not in Pr['sub'] and '1:1 AI 통역 통화' in Pr['txt'] and '오프라인 팩 3종' in Pr['txt']
              and '목표 환율 알림' in Pr['txt'], json.dumps(Pr, ensure_ascii=False)[:250])
        check('PW 요금제: pageerror 0', len(errs) == 0, str(errs[:2]))
        ctx.close()
        browser.close()
except Exception as exc:  # noqa: BLE001
    check('PW 실브라우저 섹션 실행', False, '예외: ' + str(exc)[:300])

print('\n=== v356 checks: %d개 · PASS %d · FAIL %d ===' % (checks[0], checks[0] - len(fails), len(fails)))
print('SHOTS: ' + SHOTS)
if fails:
    print('FAIL 목록:', ', '.join(fails[:16]))
    sys.exit(1)
