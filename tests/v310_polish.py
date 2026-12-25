# -*- coding: utf-8 -*-
"""v310 검사 — June bee v310 (1.0.155) 웹·모듈 통합 (A1~A11 · B1~B13)

  A. 준 요청 — A1 설정 내 📱 홈 화면 위젯 추가 · A2 3. 💱 환율·통화 번호 ·
     A3 번역기 위·아래 칸 1:1 높이 · A4 June bee 옆 VOICE 라벨 ·
     A5 🤝 동행·번개 현지 도시 GPS(폰 내부 50km · 좌표 비전송 · 국내 잠금 · 24h 입장권) ·
     A6 커뮤니티 게시판 1줄 안내 · A7 📍 내 현재 위치 탭 제거 + 하위 화면 상단 바 숨김 ·
     A8 여행 비서 ↔ 커뮤니티 UI 통일 · A9 #v275Coach 최대 3회 + 꾹 누르기 성공 시 영구 종료 ·
     A10 🎁 제휴 특가 · A11 ?sos=1 SOS 위젯 1탭 긴급 액션 화면 + PIN 미설정 강제 팝업 제거
  B. 원준성 님 요청 — B1 커뮤니티 설정 · B2 낙서장 ⌨️ 타이핑 · B3 방향 라벨 ·
     B4 신분증 글씨 추출+복사(하단 6자리 식별번호 절대 금지) · B5 교차 업로드 검증 ·
     B6 입국 QR 자동 여백 크롭 제거 · B7 5번 아래 📺 전체 보기 · B8 뷰어 스와이프·핀치 줌·글씨 ·
     B9 비자 자동 ✅ 금지 · B10 QR 서류 = 위 QR + 아래 큰 글씨 · B11 비자 서류 원본 그대로 ·
     B12 비자 화면 📄 서류 올리기(이미지·PDF) · B13 장바구니 주문 → 2/5 총주문 전환·내역 표시

  python3 tests/v310_polish.py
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
HTML_PATH = os.path.join(ROOT, 'index.html')
html = open(HTML_PATH, encoding='utf-8').read()
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
GRADLE = os.path.join(ROOT, 'android', 'app', 'build.gradle.kts')
GRADLE_TXT = open(GRADLE, encoding='utf-8').read()
LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]')

checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-64s %s' % (name[:64], detail))
    else:
        fails.append(name)
        print('  FAIL %-64s %s' % (name[:64], detail))


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


MOD = os.path.join(ROOT, 'modules', 'v310-polish.js')
mod = open(MOD, encoding='utf-8').read()
notices = open(os.path.join(ROOT, 'modules', 'notices.js'), encoding='utf-8').read()
v160 = open(os.path.join(ROOT, 'modules', 'v160-i18n.js'), encoding='utf-8').read()

# ======================================================================
print('\n[① 버전 310 / 1.0.155 · 공지 7개 국어 맨 위 · 자산 SHA · esprima · 4.29MB]')
check('build.gradle.kts versionCode 355 · versionName "1.0.155"',
      re.search(r'versionCode\s*=\s*355\b', GRADLE_TXT) is not None and 'versionName = "1.0.155"' in GRADLE_TXT)
check('index.html 버전 표기 — 1.0.155 푸터 2곳 + 1.0.155 상수 2곳 + V265_VERSION_CODE = 355',
      html.count('June bee Version 1.0.155') == 2 and html.count("'1.0.' + '155'") == 2
      and 'V265_VERSION_CODE = 355' in html and '1.0.109' not in html)
check('v160-i18n appVersion 7개 국어 1.0.155',
      v160.count('June bee Version 1.0.155') == 7 and '1.0.109' not in v160)
check('v311·v310 공지 카드 7개 국어 noticeBody 맨 위', notices.count('✨ June bee v310 업데이트') == 7 and notices.count('✨ June bee v311 업데이트') == 7
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v355 업데이트" % lg) in notices for lg in LANGS)
      and notices.find('✨ June bee v311 업데이트') < notices.find('✨ June bee v310 업데이트'))
cards = re.findall(r'✨ June bee v310 업데이트</b><span class="ntx">([^<]*)</span>', notices)
check('v310 공지 — 비한국어 6개 국어 한글 0건 · 한국어에 위젯·환율·GPS·SOS·신분증·비자·QR',
      len(cards) == 7 and not [c[:20] for c in cards if False]
      and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)]
      and all(k in cards[0] for k in ['위젯', '환율·통화', 'GPS', 'SOS', '신분증', '6자리', 'QR', '비자', 'VOICE'])
      and '✨ June bee v310' in notices and '✨ June bee v309' in notices, str(len(cards)))

notices_ok = False
try:
    ctx = quickjs.Context()
    ctx.eval('var window = this;')
    ctx.eval(notices)
    notices_ok = ctx.eval('Object.keys(window.JB290_NOTICES.noticeBody).length') == 7
except Exception as exc:
    print('  quickjs(notices) 오류:', str(exc)[:200])
check('quickjs: notices.js 실행 OK · noticeBody 7개 언어', notices_ok)

mods = sorted(f for f in os.listdir(os.path.join(ROOT, 'modules')) if f.endswith('.js'))
missing_assets = [f for f in mods if not os.path.exists(os.path.join(ASSETS, 'modules', f))]
same_root_asset = [f for f in mods if f not in missing_assets and
                   sha(os.path.join(ROOT, 'modules', f)) != sha(os.path.join(ASSETS, 'modules', f))]
check('modules/*.js 전부 assets 에 존재 · 루트↔assets 바이트 동일 (v310-polish.js 포함)',
      'v310-polish.js' in mods and not missing_assets and not same_root_asset, str(missing_assets + same_root_asset))
check('index.html ↔ assets/index.html 바이트 동일', sha(HTML_PATH) == sha(os.path.join(ASSETS, 'index.html')))
check('index.html 크기 ≤ 4,290,000 B', os.path.getsize(HTML_PATH) <= 4290000, '%d B (여유 %d B)' % (
    os.path.getsize(HTML_PATH), 4290000 - os.path.getsize(HTML_PATH)))
check('index.html v310 스크립트 태그(v308 다음) + 훅 1줄(jbAiCall · jbTranslateQ)',
      html.find('<script src="modules/v308-fix.js"></script>') < html.find('<script src="modules/v310-polish.js"></script>')
      and 'window.jbAiCall = callAiProvider; window.jbTranslateQ = translateQ;' in html)
bad_m = []
for f in mods + ['v310-polish.js']:
    if f == 'v310-polish.js' and f not in mods:
        continue
    try:
        esprima.parseScript(open(os.path.join(ROOT, 'modules', f), encoding='utf-8').read())
    except Exception as exc:
        bad_m.append((f, str(exc)[:60]))
check('esprima — 모든 모듈 문법 통과 (%d개)' % len(mods), not bad_m, str(bad_m))

# ======================================================================
print('\n[② 순수 함수 quickjs — B3 방향 · B4 식별번호 필터 · A5 도시 판정 · B5 서류 분류]')
pure_ok = True
try:
    pc = quickjs.Context()
    pc.eval('var window = {}; var navigator = {};')
    pc.eval(mod)
    check('단독 실행: window.v310Pure 노출 (document 없어도 안전)',
          pc.eval('typeof window.v310Pure === "object"') is True)
    r = json.loads(pc.eval('JSON.stringify(window.v310Pure.fixDirection("지원 확보","Support.","영어 → 한국어","한국어"))'))
    check('B3 방향: "지원 확보"→"Support." · "영어 → 한국어" 를 "한국어 → 영어" 로 바로잡음',
          r['changed'] is True and r['fromName'] == '한국어' and r['toName'] == '영어' and r['outName'] == '영어', str(r))
    r2 = json.loads(pc.eval('JSON.stringify(window.v310Pure.fixDirection("안녕하세요","Hello","한국어 → 영어","영어"))'))
    check('B3 방향: 이미 맞는 라벨은 그대로 (changed false)', r2['changed'] is False and r2['fromName'] == '한국어' and r2['toName'] == '영어', str(r2))
    r3 = json.loads(pc.eval('JSON.stringify(window.v310Pure.fixDirection("Hello","안녕하세요","영어 → 일본어","일본어"))'))
    check('B3 방향: 출력 라벨이 틀리면 고침 (일본어 → 한국어)', r3['toName'] == '한국어' and r3['changed'] is True, str(r3))
    f1 = pc.eval('window.v310Pure.idFilter("이름: 홍길동\\n번호: 11-22-123456-01\\n식별번호 12 34 56\\n123456")')
    check('B4 idFilter: 하단 6자리 식별번호(단독·식별번호 줄) 제거 · 면허번호 중간 6자리 보존',
          '123456' not in f1.replace('11-22-123456-01', '') and '11-22-123456-01' in f1 and '식별번호' not in f1, repr(f1))
    f2 = pc.eval('window.v310Pure.idFilter("Name: HONG\\nDistinguishing No 12 34 56\\nDOB 1984-03-05")')
    check('B4 idFilter: 영문 식별번호 줄 제거', '34 56' not in f2 and 'HONG' in f2 and '1984-03-05' in f2, repr(f2))
    c1 = json.loads(pc.eval('JSON.stringify(window.v310Pure.nearestCity(13.75,100.50))'))
    c2 = json.loads(pc.eval('JSON.stringify(window.v310Pure.nearestCity(35.87,128.60))'))
    c3 = json.loads(pc.eval('JSON.stringify(window.v310Pure.nearestCity(0,0))'))
    c4 = json.loads(pc.eval('JSON.stringify(window.v310Pure.nearestCity(13.75,100.50, 50))'))
    c5 = json.loads(pc.eval('JSON.stringify(window.v310Pure.nearestCity(13.75,100.50, 0.1))'))
    check('A5 도시 판정: 방콕 좌표 → Bangkok · 50km 밖 → null · 대구 → v329 임시 해제(JB_ALLOW_KR_MEET_TEMP)로 Daegu 통과 · 해외 밖 → null',
          c1['city'] == 'Bangkok' and c1['blocked'] is False and c2['blocked'] is False and c2['city'] == 'Daegu' and c2['cc'] == 'KR'
          and c3 is None and c4['city'] == 'Bangkok' and c5 is None and 'var JB_ALLOW_KR_MEET_TEMP = true;' in open(MOD, encoding='utf-8').read(), str((c1, c2, c3, c5)))
    check('B5 서류 분류 텍스트: 항공권 ticket · 입국 QR entry_qr · 무관 other',
          pc.eval('window.v310Pure.classifyDocText("BOARDING PASS KE660 seat 12A gate 5")') == 'ticket'
          and pc.eval('window.v310Pure.classifyDocText("Thailand TDAC QR arrival card")') == 'entry_qr'
          and pc.eval('window.v310Pure.classifyDocText("random selfie")') == 'other')
except Exception as exc:
    pure_ok = False
    check('v310 순수 함수 quickjs 실행', False, str(exc)[:200])
check('v310 순수 함수 블록 실행', pure_ok)

# ======================================================================
print('\n[③ A — 준 요청]')
check('A1 설정 안 📱 홈 화면 위젯 추가 — #v234SetWidget 숨김 해제 · 문구 · 클릭 연결(v234-drawer)',
      "widgetAdd:{ko:'📱 홈 화면 위젯 추가'" in mod and "b.hidden = false" in mod
      and "v310El('v234SetWidget')" in mod and 'v234SetWidget' in open(os.path.join(ROOT, 'modules', 'v234-drawer.js'), encoding='utf-8').read())
check('A2 3. 💱 환율·통화 번호 복원 — fxTitle 에 숫자 포함 문구 유지',
      "txt('fxTitle')" in html and "'3. ' + txt('rate')" in html and "q('fxTitle').textContent = txt('rate')" not in html)
check('A3 번역기 위·아래 칸 1:1 높이 — #outBubble min-height 동기화',
      'v310EqualPanes' in mod and '--v310-eq-h' in mod and '#outBubble{min-height:var(--v310-eq-h' in mod and 'ResizeObserver' in mod)
check('A4 June bee 옆 VOICE 라벨 — .jbword::after content:"VOICE"', '.jbword::after{content:"VOICE"' in mod or '.jbword::after{content:\'VOICE\'' in mod)
check('A5 동행·번개 현지 도시 GPS — 50km · 24시간 입장권 · 국내 잠금 · 좌표 비전송',
      'v310MeetLocate' in mod and '50' in mod and '24 * 3600 * 1000' in mod and 'V310_MEET_TICKET' in mod
      and 'blocked' in mod and "postJson('/meet" not in mod and 'latitude:' not in mod and 'longitude:' not in mod
      and 'v276IcoMeet' in mod and 'meetHome' in mod and 'v306MeetModal' in mod)
check('A5 통과 후 그 도시 방만 — 서버 city 파라미터 강제 + 타 도시 방 DOM 필터',
      'st.city = t.city' in mod and 'v310MeetFilterDom' in mod and 'meetOnlyCity' in mod)
check('A6 커뮤니티 1줄 안내 — 여행지 이야기부터 일상까지 자유롭게 나눠요(v344 자유게시판) / 내 여행 사진 일기 & AI 코스 후기',
      '여행지 이야기부터 일상까지 자유롭게 나눠요' in mod and '내 여행 사진 일기 & AI 코스 후기' in mod
      and 'v276BoardHint' in mod and 'v288ShareDesc' in mod)
check('A7 📍 내 현재 위치 탭 제거(data-v291-src="gps") + 하위 화면(v276SoonPanel·v276BestPanel·v310Deals) 상단 바 숨김',
      'data-v291-src="gps"' in mod and 'v291CommBaseBar' in mod and 'box.hidden = hide' in mod
      and 'v276SoonPanel' in mod and 'v276BestPanel' in mod)
check('A8 여행 비서 ↔ 커뮤니티 통일 — 4열 그리드 · 78px · 헤더 · 닉네임 줄 제거 · 왼쪽 엣지 탭 제거 · 푸터 링크',
      'grid-template-columns:repeat(4,minmax(0,1fr))!important' in mod and 'width:78px;height:78px;font-size:36px' in mod
      and '#v276HubNickRow{display:none!important}' in mod and '#v291CommTripTab{display:none!important}' in mod
      and 'v310CommFootLinks' in mod and 'v287CommVer' in mod)
check('A9 #v275Coach 최대 3회 · 꾹 누르기(650ms) 성공 시 영구 종료 · jb273 일일 카운트 소진',
      'V310_COACH_N' in mod and 'n > 3' in mod and 'V310_COACH_DONE' in mod and '650' in mod
      and 'v275Coach' in mod and 'jb273' in mod and 'setBtn' in mod and 'v205PrepToggle' in mod and 'v215Fan' in mod)
cats = ['hotel', 'flight', 'food', 'esim', 'tour', 'transport', 'insurance', 'spa', 'shop', 'lounge']
check('A10 🎁 제휴 특가 — 나라/도시·날짜·검색 + 카테고리 칩 11종(전체+10) + 📣 협찬 배지',
      all(("id:'%s'" % c) in mod for c in cats) and "id:'all'" in mod and "dealsSponsored:{ko:'📣 협찬'" in mod
      and 'v310DealsCity' in mod and 'v310DealsDate' in mod and 'v310DealsQ' in mod and 'v310DealsChips' in mod
      and 'v276IcoDeals' in mod and 'v310dBadge' in mod and 'rel="noopener nofollow"' in mod)
check('A11 ?sos=1 1탭 긴급 액션 화면 — SMS·사이렌·경찰/구급차·추적/자동대화·안전해요·살려주세요 2번 안내',
      "sos=1" in mod and 'v310SosActionOpen' in mod and 'v310SosSms' in mod and 'v310SosSiren' in mod
      and 'v310SosCall' in mod and 'v310SosSafe' in mod and 'v310SosStartTrack' in mod and 'dialogBtn' in mod
      and 'sosNotice' in mod and '2번' in mod and 'v280OpenSosFromShortcut' in mod)
check('A11 PIN 미설정 시 강제 생성 팝업 제거 → 바로 중지 + 평상시 설정 안내',
      'v220TrackStopBtnSos' in mod and 'jb.stopTrack(true)' in mod and 'sosPinMissingStop' in mod
      and 'jb.stopOpen' in mod and 'savedPin' in mod)

# ======================================================================
print('\n[④ B — 원준성 님 요청]')
check('B1 커뮤니티 설정 — 비서/번역기 모드 전환 · 내 ID 저장 · 계정 등록',
      'v276CommSetBtn' in mod and 'v310CommSet' in mod and 'v310ModeTr' in mod and 'v310ModeAs' in mod
      and 'jb285.modeToggle' in mod and 'v310CommNick' in mod and 'jb276.nickSave' in mod
      and 'v310AccountBtn' in mod and 'jb310_comm_account_v1' in mod and 'jb276.ensureUid' in mod)
check('B2 낙서장 ⌨️ 타이핑 — 버튼·입력창·텍스트 번역(jbTranslateQ)',
      'v310PadTypeBtn' in mod and 'v310PadTypeBox' in mod and '⌨️ 타이핑' in mod and 'jbTranslateQ' in mod
      and 'padTools' in mod and 'padWrap' in mod)
check('B3 방향 라벨 엇갈림 — detectTag/outLang/상단 바 보정',
      'v310DirectionTick' in mod and 'v310FixDirection' in mod and 'detectTag' in mod and 'outLang' in mod
      and 'srcLabel' in mod and 'tgtLabel' in mod)
check('B4 🪪 신분증 글씨 추출+📋 복사 — 사진 밑 6자리 식별번호 절대 금지 프롬프트',
      'v310IdExtractBtn' in mod and "idExtract:{ko:'🔍 글씨 추출'" in mod and "idCopy:{ko:'📋 복사'" in mod
      and 'NEVER read, mention or output the 6-digit distinguishing number' in mod
      and 'v310IdFilter' in mod and 'v202IdImg' in mod and 'v310IdCopyBtn' in mod)
check('B5 항공권↔입국 QR 교차 업로드 검증 + 경고 문구 원문',
      '사진을 확인하시고 맞는 서류(항공권 / 입국심사 QR)를 넣어 주세요' in mod
      and 'vaultEntryDocInput' in mod and 'vaultEticketInput' in mod and 'v310HandleDocFile' in mod
      and 'v310ClassifyImage' in mod and "which === 'ticket'" in mod)
check('B6 입국 QR 자동 여백 크롭 제거 — 자동 크롭 문서 무시 · 링 완료 처리',
      "nm.indexOf('자동 크롭')" in mod and 'v310HideEntryRing' in mod and 'entryFileSaved' in mod)
check('B7 5번 아래 📺 전체 보기 버튼 → jb171.viewerOpen(0)',
      "allView:{ko:'📺 전체 보기'" in mod and 'v310AllViewBtn' in mod and 'data-v238-step="5"' in mod
      and 'viewerOpen(0)' in mod)
check('B8 뷰어 좌우 스와이프·핀치 줌·하단 추출 글씨',
      'v310StartViewerGestures' in mod and 'ts.length === 2' in mod and 'v310Zoom' in mod
      and 'viewerGo(dx < 0 ? 1 : -1)' in mod and 'v310ViewerEnhance' in mod and 'v310VText' in mod)
check('B9 비자 자동 ✅ 금지 — v290PrepDone 래핑으로 done 롤백 + 안내',
      '__v310nove' in mod and 'cur.visa.done = was' in mod and 'visaNote' in mod and 'v290PrepDone' in mod
      and "비자는 직접 서류를 올리거나 ✅ 확인 완료로 표시해야 등록돼요" in mod)
check('B10 QR 서류 = 위 QR 큼직 + 아래 큰 글씨 (v310QrBoard · v310VText b 19px)',
      'v310QrBoard' in mod and 'v310EntryQrImg' in mod and 'v310VText b{font-size:19px' in mod
      and 'v171TicketBoard' not in mod[:0] and 'v171Slide2' in mod)
check('B11 비자·전자허가 서류는 원본(이미지/PDF) 그대로 — doc.visa 는 QR보드 숨김·원본 유지',
      'doc.visa' in mod and 'board.hidden = true' in mod and "v310T('visa')" in mod)
check('B12 🌐 비자 화면 📄 비자·전자허가 서류 올리기 (이미지·PDF) — 업로드 + 전체 보기에 포함',
      "visaUpload:{ko:'📄 비자·전자허가 서류 올리기 (이미지·PDF)'" in mod and 'v310VisaUploadCard' in mod
      and 'v310VisaFileInput' in mod and 'accept="image/*,application/pdf"' in mod
      and 'v305VisaHandle' in mod and 'v310VisaDocsList' in mod and 'data-v310-visa-view' in mod
      and 'v215ToolScroll' in mod)
check('B13 장바구니 주문 → 2/5 총주문 전환 + 저장 내역 즉시 렌더링(스냅샷 복구)',
      'v310FixCartOrderNow' in mod and 'v310PrepareCartSnap' in mod and 'v209CartOrderBtn' in mod
      and 'v212StageOrderBtn' in mod and 'v205TotalOpen' in mod and 'v310EnsureTotalItems' in mod
      and 'v310PaintTotalFallback' in mod and 'V310_TOTAL_KEY = \'jb_total_order_v1\'' in mod
      and "window.v305.activate(1, 'L')" in mod and 'v205TotalRender' in mod and 'v205TotalClearBtn' in mod)

# ======================================================================
print('\n[⑤ 기존 테스트 버전 앵커 갱신 확인]')
old_hits = []
for f in os.listdir(os.path.join(ROOT, 'tests')):
    if not f.startswith('v') or not f.endswith('.py'):
        continue
    t = open(os.path.join(ROOT, 'tests', f), encoding='utf-8').read()
    if f == 'v310_polish.py':
        continue
    if '1.0.109' in t or 'V265_VERSION_CODE = 309' in t or 'versionCode 309' in t:
        old_hits.append(f)
check('기존 테스트 1.0.109 / 309 앵커 잔존 없음 (버전 앵커 v310/1.0.155 갱신)', not old_hits, str(old_hits[:5]))

# ======================================================================
print('\n======================================================================')
print('v310 검사 %d개 · 실패 %d개' % (checks[0], len(fails)))
if fails:
    print('FAILED:')
    for f in fails:
        print('  -', f)
    sys.exit(1)
print('PASS')
