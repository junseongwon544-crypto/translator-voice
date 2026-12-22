# -*- coding: utf-8 -*-
"""v271 검사 — 📖 설치 후 첫 실행 스텝형 애니메이션 설명서
  · 번역기 설명서: 3스텝 (1/3 🎙️ 자동 대화 · 2/3 🎧 핸즈프리 · 3/3 🎤 수동·📷 사진)
      그림 클릭 → 다음 스텝 · 마지막(3/3)에서 그림 클릭 → 닫힘 · 하단 「설명 닫기」/✕ → 어느 스텝에서든 즉시 닫힘
  · 비서 설명서: 5스텝 (1/5 🪭 퀵메뉴 꾹 누르기 "꾹 누르고 있으면 다른 기능이 나와요" ·
      2/5 📋 여행 전 필수 등록 · 3/5 🍽️ 메뉴판 주문·🧾 영수증 바가지 대조 ·
      4/5 🗺️ AI 여행 코스·🚕 택시·숙소 막차 · 5/5 🎥 라이브 번역·🆘 긴급 SOS)
      #v265First(무료 API 연결 안내)가 닫히거나 API 연결 창이 닫힌 직후 1회 표시
  · 저장: jb271_tr_manual_done / jb271_asst_manual_done ('1') + aiPrefNative

원준성 님 요청 (2026-12-20):
  · "인스톨후 처음에 번역기 화면에 설명서를 한번만 뜨게 하자  번역기 사용방법만. 자동모드가 핸즈프리 모드 위주로"
  · "비서화면에 api 알림 닫기하거니 연결되고 비교하면 넘어가면 거기애도 설명서를 한번 띄우기ㅡ 중요한 프로그램 위주로만"
  · (추가) 설명서를 움직이는 CSS/SVG 애니메이션으로 · 비서 1번은 퀵메뉴 꾹 누르기 장면 ·
    번역기·비서 모두 스텝형 (그림 클릭 다음 스텝 · 마지막 그림 클릭 닫힘 · 하단 「설명 닫기」 즉시 종료)

  python3 tests/v271_first_manuals.py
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
        print('  OK   %-100s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-100s %s' % (name, detail))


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
            elif c in '\'"`':
                in_str = c
            elif c == '{':
                depth += 1
            elif c == '}':
                depth -= 1
                if depth == 0:
                    return src[i:k + 1]
        k += 1
    return ''


def func_src(src, name):
    i = src.find('\n  function ' + name + '(')
    if i >= 0:
        m = re.search(r'\n  (?:function |/\*|\(function|window\.|[A-Za-z_$][\w$]*\s*=)', src[i + 3:])
        j = (i + 3 + m.start()) if m else len(src)
        return src[i:j]
    i = src.find('function ' + name + '(')
    return brace_from(src, i) if i >= 0 else ''


print('[① 버전 · 최상단 v271 공지 · 문법 · assets]')
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 320 · versionName 1.0.120', vc is not None and int(vc.group(1)) == 320 and vn is not None and vn.group(1) == '1.0.120',
      (vc.group(1) if vc else '') + ' / ' + (vn.group(1) if vn else ''))
check('1.0.120 정확히 9군데 (푸터·여행비서·appVersion 7) · 1.0.71 잔존 0 · 버전 폴백/상수 분리',
      html.count('1.0.120') == 9 and html.count('1.0.71') == 0
      and "ver = '1.0.' + '120'" in html and "var V265_VERSION = '1.0.' + '120', V265_VERSION_CODE = 320;" in html,
      str(html.count('1.0.120')))
cards = re.findall(r'✨ June bee v271 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v271 공지 7개 국어 · 비한국어 한글 0건 · 한국어에 첫 실행/사용설명서/한 번만/핸즈프리/API',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)]
      and all(k in cards[0] for k in ['첫 실행 사용설명서', '한 번만', '핸즈프리', 'API']), str(len(cards)))
check('v275 공지가 각 언어 맨 위 · 그 아래 v274·v273·v272·v271 카드 · v275 카드 7개 국어',
      html.count('✨ June bee v275 ') == 7 and html.count('✨ June bee v274 ') == 7 and html.count('✨ June bee v273 ') == 7 and html.count('✨ June bee v272 ') == 7 and html.count('✨ June bee v271 ') == 7
      and html.find('✨ June bee v275 ') < html.find('✨ June bee v274 ') < html.find('✨ June bee v273 ') < html.find('✨ June bee v272 ') < html.find('✨ June bee v271 ')
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v320 " % lg) in html for lg in LANGS))
blocks_js = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js, err = True, ''
for bi, b in enumerate(blocks_js):
    try:
        esprima.parseScript(b)
    except Exception as e:
        ok_js = False
        err = 'block %d: %s' % (bi, str(e)[:140])
        break
check('esprima — 모든 <script> 문법 통과 (%d블록)' % len(blocks_js), ok_js, err)
if os.path.exists(ASSETS):
    check('index.html == android/app/src/main/assets/index.html 바이트 일치', open(ASSETS, 'rb').read() == open(path, 'rb').read())
else:
    check('android/app/src/main/assets/index.html 존재', False, '없음')

print('\n[② 번역기 설명서 — 3스텝 마크업 · 스텝 표시 · 힌트 · 「설명 닫기」]')
tr = cut('<!-- ==== v271 📖 첫 실행 번역기', '<!-- ==== v271 🧳 여행 비서', html)
check('#v271TrManual — role=dialog aria-modal · hidden · ✕(#v271TrClose) · 스텝 표시(#v271TrStep "1 / 3") · 점 3개(#v271TrDot1~3)',
      'id="v271TrManual" role="dialog" aria-modal="true" aria-labelledby="v271TrTitle" hidden' in html
      and 'id="v271TrClose"' in tr and 'id="v271TrStep" class="v271StepNo">1 / 3</span>' in tr
      and all(('id="v271TrDot%d"' % n) in tr for n in (1, 2, 3)))
check('그림(본문) 영역 #v271TrStage(role=button) 안에 3개 패널 #v271TrP1~3 — P1 만 .on 으로 시작 · data-v271-step 1·2·3',
      'id="v271TrStage" class="v271StageClick" role="button" tabindex="0"' in tr
      and 'class="v271StepPanel on" id="v271TrP1" data-v271-step="1"' in tr
      and 'class="v271StepPanel" id="v271TrP2" data-v271-step="2"' in tr
      and 'class="v271StepPanel" id="v271TrP3" data-v271-step="3"' in tr
      and tr.find('id="v271TrP1"') < tr.find('id="v271TrP2"') < tr.find('id="v271TrP3"'))
p1 = cut('id="v271TrP1"', 'id="v271TrP2"', tr)
p2 = cut('id="v271TrP2"', 'id="v271TrP3"', tr)
p3 = cut('id="v271TrP3"', 'class="v271Dots"', tr)
check('스텝 1/3 (🎙️ 자동 대화) — 마이크 버튼 활성(#v271MicBtn) · 파형(#v271WaveA/B) · 내 말/상대 말 말풍선(#v271BubMe / #v271BubYou) · 제목 #v271Tr1T "자동 대화 모드 (추천)"',
      'class="v271MicBtn"' in p1 and 'v271WaveA' in p1 and 'v271WaveB' in p1
      and 'v271BubMe' in p1 and 'v271BubYou' in p1
      and 'id="v271Tr1T">🎙️ 자동 대화 모드 (추천)</b>' in p1 and 'id="v271Tr1D"' in p1)
check('스텝 2/3 (🎧 핸즈프리) — 이어폰 #v271Ear · 파형 · 주머니 #v271Pocket · 폰 #v271Phone · 제목 #v271Tr2T "핸즈프리 모드" · 감도 선택 문구',
      'class="v271Ear">🎧</span>' in p2 and 'v271WaveC' in p2 and 'class="v271Pocket"' in p2 and 'class="v271Phone"' in p2
      and 'id="v271Tr2T">🎧 핸즈프리 모드</b>' in p2 and '일반 / 주머니 / 시끄러운 곳' in p2)
check('스텝 3/3 (🎤 수동 마이크 · 📷 사진 번역) — 탭 마이크 #v271TapMic · 한 문장 말풍선(#v271BubOne/Two) · 메뉴판 #v271MenuCard + 스캔 줄 #v271ScanLine',
      'class="v271TapMic"' in p3 and 'v271BubOne' in p3 and 'v271BubTwo' in p3
      and 'class="v271MenuCard"' in p3 and 'class="v271ScanLine"' in p3
      and 'id="v271Tr3T">🎤 수동 마이크 · 📷 사진 번역</b>' in p3 and 'Pad Thai' in p3 and '팟타이' in p3)
check('힌트 #v271TrHint("그림을 누르면 다음 설명 · 아래 버튼으로 닫기") · 하단 「설명 닫기」 버튼(#v271TrOk)',
      'id="v271TrHint" class="v271Hint">그림을 누르면 다음 설명 · 아래 버튼으로 닫기</p>' in tr
      and 'id="v271TrOk" class="v271Ok">설명 닫기</button>' in tr)
css_tr = cut('#v271TrManual,#v271AsstManual{', '}', html)
check('CSS — 모달 fixed inset 0 · z-index 2600 · hidden display none · 카드(.v271Card) overflow hidden(한 장면) · 스텝 패널(.v271StepPanel{display:none} / .on{display:flex})',
      'position:fixed;inset:0;z-index:2600' in css_tr
      and '#v271TrManual[hidden],#v271AsstManual[hidden]{display:none}' in html
      and 'overflow:hidden;cursor:pointer' in cut('.v271Card{', '}', html) or 'overflow:hidden' in cut('.v271Card{', '}', html)
      and '.v271StepPanel{display:none;flex-direction:column;gap:6px}' in html
      and '.v271StepPanel.on{display:flex}' in html)

print('\n[③ 비서 설명서 — v274: 8스텝 마크업 · 상위 폴더 → 하위 기능 · 1번 퀵메뉴 꾹 누르기 장면]')
asst = cut('<!-- ==== v271 🧳 여행 비서', '<!-- ==== v269', html)
check('#v271AsstManual — role=dialog aria-modal · hidden · ✕(#v271AsClose) · 스텝 표시(#v271AsStep "1 / 8") · 점 8개(#v271AsDot1~8)',
      'id="v271AsstManual" role="dialog" aria-modal="true" aria-labelledby="v271AsTitle" hidden' in html
      and 'id="v271AsClose"' in asst and 'id="v271AsStep" class="v271StepNo">1 / 8</span>' in asst
      and all(('id="v271AsDot%d"' % n) in asst for n in range(1, 9)))
check('그림(본문) 영역 #v271AsStage(role=button) 안에 8개 패널 #v271AsP1~8 순서대로 · P1 만 .on · data-v271-step 1~8',
      'id="v271AsStage" class="v271StageClick" role="button" tabindex="0"' in asst
      and 'class="v271StepPanel on" id="v271AsP1" data-v271-step="1"' in asst
      and all(('class="v271StepPanel" id="v271AsP%d" data-v271-step="%d"' % (n, n)) in asst for n in range(2, 9))
      and [asst.find('id="v271AsP%d"' % n) for n in range(1, 9)] == sorted(asst.find('id="v271AsP%d"' % n) for n in range(1, 9)))
a1 = cut('id="v271AsP1"', 'id="v271AsP2"', asst)
a2 = cut('id="v271AsP2"', 'id="v271AsP3"', asst)
a3 = cut('id="v271AsP3"', 'id="v271AsP4"', asst)
a4 = cut('id="v271AsP4"', 'id="v271AsP5"', asst)
a5 = cut('id="v271AsP5"', 'id="v271AsP6"', asst)
a6 = cut('id="v271AsP6"', 'id="v271AsP7"', asst)
a7 = cut('id="v271AsP7"', 'id="v271AsP8"', asst)
a8 = cut('id="v271AsP8"', 'class="v271Dots"', asst)
check('1/8 꾹 누르기 — 상위 폴더 #v271AsF1 · 하위 기능 #v271As1T · 비서 원형 아이콘(#v271Hub 🍽️) · 손가락(#v271Finger 👆) · 파동 링 2개 · 부채꼴 5개(#v271Fan1~5)',
      'id="v271AsF1">🧭 여행 비서 기본</span>' in a1 and 'id="v271As1T">🪭 비서 아이콘 꾹 누르기</b>' in a1
      and 'id="v271As1D"' in a1 and '꾹 누르고 있으면 다른 기능이 나와요' in a1
      and 'class="v271Hub"' in a1 and '🍽️' in a1 and 'class="v271Finger">👆</span>' in a1
      and 'class="v271Ring"' in a1 and 'class="v271Ring v271Ring2"' in a1
      and all(('v271Fan%d' % n) in a1 for n in (1, 2, 3, 4, 5)))
check('2/8 출국 준비 서류 — 상위 폴더 #v271AsF2 · #v271As2T 🧳 출국 준비 서류 · 5칸(#v271Chk1~5 ✓) · 진행 바(#v271Prog) · 연결(#v271Link)',
      'id="v271AsF2">🧰 전체 메뉴 · 🧳 출발 준비</span>' in a2 and 'id="v271As2T">🧳 출국 준비 서류</b>' in a2
      and all(('class="v271Chk v271Chk%d"' % n) in a2 for n in (1, 2, 3, 4, 5)) and a2.count('<i>✓</i>') == 5
      and 'class="v271Prog"' in a2 and 'class="v271Link"' in a2 and '지연/결항 음성 알림 · 공항 혼잡도 · 입국심사 · 환승 · 택시 · 숙소 막차 · 배달 · AI 여행 코스 · 맛집까지 자동으로 이어져요' in a2)
check('3/8 입국심사 한꺼번에 보기 — 상위 폴더 ✈️ 공항·출입국 · #v271As3T 🪪 입국심사 한꺼번에 보기 · 서류 5장(#v274Doc1~5) · 모아 보기 카드(#v274AllCard) · 심사관(#v274Officer)',
      'id="v271AsF3">✈️ 공항·출입국</span>' in a3 and 'id="v271As3T">🪪 입국심사 한꺼번에 보기</b>' in a3
      and all(('v274Doc%d' % n) in a3 for n in (1, 2, 3, 4, 5)) and 'class="v274AllCard"' in a3 and 'class="v274Officer"' in a3)
check('4/8 공항 혼잡도 — 상위 폴더 ✈️ 공항·출입국 · #v271As4T 🛫 공항 혼잡도 · 터미널(#v274Term) · 대기줄(#v274Queue 🧍4) · 게이지(#v274Gauge/#v274GFill) · 신호등(#v274Lights)',
      'id="v271AsF4">✈️ 공항·출입국</span>' in a4 and 'id="v271As4T">🛫 공항 혼잡도</b>' in a4
      and 'class="v274Term"' in a4 and 'class="v274Queue"' in a4 and a4.count('🧍') == 4
      and 'class="v274Gauge"' in a4 and 'class="v274GFill"' in a4 and 'class="v274Lights"' in a4)
check('5/8 레스토랑 — 상위 폴더 🍽️ 식사·쇼핑 · #v271As5T 🍽️ 레스토랑 (메뉴판 주문 · 영수증 대조) · 메뉴판·담기·영수증·대조',
      'id="v271AsF5">🍽️ 식사·쇼핑</span>' in a5 and 'id="v271As5T">🍽️ 레스토랑 (메뉴판 주문 · 영수증 대조)</b>' in a5
      and 'class="v271OrderMenu"' in a5 and 'class="v271CartPop"' in a5 and 'class="v271Receipt"' in a5 and 'class="v271Compare"' in a5)
check('6/8 라이브 — 상위 폴더 🧳 출발 준비 · #v271As6T 🎥 라이브 (AI 쇼핑 · 약국 · 도슨트) · LIVE 카메라(#v271Cam) · 자막 바(#v274Subs)',
      'id="v271AsF6">🧳 출발 준비</span>' in a6 and 'id="v271As6T">🎥 라이브 (AI 쇼핑 · 약국 · 도슨트)</b>' in a6
      and 'class="v271Cam"' in a6 and '>LIVE</b>' in a6 and '🛍️' in a6 and '💊' in a6 and '🏛️' in a6 and 'class="v274Subs"' in a6)
check('7/8 여행·영어 일기 — 상위 폴더 🧳 여행 비서 · #v271As7T 📸 여행 일기 · 🗣️ 영어 일기(AI 통화) · 사진(#v274Photo) · 일기(#v274Book ✍️) · 통화(#v274Call)',
      'id="v271AsF7">🧳 여행 비서</span>' in a7 and 'id="v271As7T">📸 여행 일기 · 🗣️ 영어 일기(AI 통화)</b>' in a7
      and 'class="v274Photo"' in a7 and 'class="v274Book"' in a7 and 'class="v274Call"' in a7)
check('8/8 대중교통 — 상위 폴더 🚇 이동·숙소 · #v271As8T 🚇 대중교통 · 숙소 막차 · 🚕 택시 · 노선 핀(#v271Pin1~3 🚇 🚌 📍) · 택시 카드(#v271TaxiCard) · 신호등(#v271Signal)',
      'id="v271AsF8">🚇 이동·숙소</span>' in a8 and 'id="v271As8T">🚇 대중교통 · 숙소 막차 · 🚕 택시</b>' in a8
      and all(('v271Pin%d' % n) in a8 for n in (1, 2, 3)) and 'class="v271TaxiCard"' in a8 and 'class="v271Signal"' in a8)
check('힌트 #v271AsHint · 하단 「설명 닫기」 버튼(#v271AsOk)',
      'id="v271AsHint" class="v271Hint">그림을 누르면 다음 설명 · 아래 버튼으로 닫기</p>' in asst
      and 'id="v271AsOk" class="v271Ok">설명 닫기</button>' in asst)

print('\n[④ CSS 애니메이션 — @keyframes 와 무한 루프 · prefers-reduced-motion]')
KF_TR = ['v271MicPulse', 'v271MicRing', 'v271WaveBar', 'v271BubMe', 'v271BubYou',
         'v271EarBob', 'v271EarRing', 'v271PhoneIn', 'v271PocketGlow',
         'v271MicTap', 'v271ScanMove', 'v271TagPop']
KF_AS = ['v271HubPress', 'v271Ripple', 'v271FingerTap', 'v271FanOut',
         'v271ChkOn', 'v271ChkTick', 'v271ProgFill', 'v271LinkShow',
         'v271DishIn', 'v271CartIn', 'v271ReceiptIn', 'v271ComparePop',
         'v271PinPop', 'v271TaxiIn', 'v271SignalBox', 'v271SignalBlink',
         'v271CamMode', 'v271SubBlink', 'v271SosPulse', 'v271SosRing', 'v271LocBob']
miss_tr = [k for k in KF_TR if ('@keyframes ' + k + '{') not in html]
miss_as = [k for k in KF_AS if ('@keyframes ' + k + '{') not in html]
check('번역기 애니메이션 keyframes %d개 — 자동 대화(마이크 펄스·링·파형·말풍선 번갈아) · 핸즈프리(이어폰 링·폰 주머니·파동) · 사진 스캔(줄·번역 태그)' % len(KF_TR),
      not miss_tr, str(miss_tr))
check('비서 애니메이션 keyframes %d개 — 퀵메뉴(눌림·파동·손가락·부채꼴) · 5개 체크 · 메뉴/영수증 대조 · 코스/택시/신호등 · 라이브/SOS' % len(KF_AS),
      not miss_as, str(miss_as))
check('번역기 요소에 애니메이션 연결 — .v271MicBtn → v271MicPulse · ::after → v271MicRing · .v271Wave i → v271WaveBar · .v271BubMe/.v271BubYou → 말풍선 번갈아 · .v271Ear::before → v271EarRing · .v271Phone → v271PhoneIn · .v271TapMic → v271MicTap · .v271ScanLine → v271ScanMove · .v271MenuCard em → v271TagPop',
      'animation:v271MicPulse 2.4s ease-in-out infinite' in cut('.v271MicBtn{', '}', html)
      and 'animation:v271MicRing 2.4s ease-out infinite' in cut('.v271MicBtn::after{', '}', html)
      and 'animation:v271WaveBar .8s ease-in-out infinite' in cut('.v271Wave i{', '}', html)
      and 'animation:v271BubMe 3.2s ease-in-out infinite' in cut('.v271BubMe{', '}', html)
      and 'animation:v271BubYou 3.2s ease-in-out infinite' in cut('.v271BubYou{', '}', html)
      and 'animation:v271EarRing 1.9s ease-out infinite' in cut('.v271Ear::before,.v271Ear::after{', '}', html)
      and 'animation:v271PhoneIn 2.6s ease-in-out infinite' in cut('.v271Phone{', '}', html)
      and 'animation:v271MicTap 2.6s ease-in-out infinite' in cut('.v271TapMic{', '}', html)
      and 'animation:v271ScanMove 2.8s ease-in-out infinite' in cut('.v271ScanLine{', '}', html)
      and 'animation:v271TagPop 2.8s ease-in-out infinite' in cut('.v271MenuCard em{', '}', html))
check('비서 요소에 애니메이션 연결 — .v271Hub → v271HubPress · .v271Ring → v271Ripple · .v271Finger → v271FingerTap · .v271Fan → v271FanOut + 5방향(--dx/--dy·delay) · .v271Chk → v271ChkOn/i → v271ChkTick + 차례로(.38/.76/1.14/1.52s) · .v271Prog i → v271ProgFill',
      'animation:v271HubPress 3.4s ease-in-out infinite' in cut('.v271Hub{', '}', html)
      and 'animation:v271Ripple 3.4s ease-out infinite' in cut('.v271Ring{', '}', html)
      and 'animation:v271FingerTap 3.4s ease-in-out infinite' in cut('.v271Finger{', '}', html)
      and 'animation:v271FanOut 3.4s ease-in-out infinite' in cut('.v271Fan{', '}', html)
      and all(('--dx:' in cut('.v271Fan%d{' % n, '}', html) and '--dy:' in cut('.v271Fan%d{' % n, '}', html)) for n in (1, 2, 3, 4, 5))
      and 'transform:translate(var(--dx),var(--dy)) scale(1)' in html
      and '.v271Chk2,.v271Chk2 i{animation-delay:.38s}' in html and '.v271Chk5,.v271Chk5 i{animation-delay:1.52s}' in html
      and 'animation:v271ChkTick 4s linear infinite' in cut('.v271Chk i{', '}', html)
      and 'animation:v271ProgFill 4s ease-in-out infinite' in cut('.v271Prog i{', '}', html))
check('비서 나머지 스텝 애니메이션 연결 — 메뉴판 스캔(v271ScanMove)·요리(v271DishIn)·담기(v271CartIn)·영수증(v271ReceiptIn)·대조(v271ComparePop) · 코스 핀(v271PinPop)·택시(v271TaxiIn)·신호등(v271SignalBlink) · 카메라(v271CamMode)·SOS(v271SosRing)·위치(v271LocBob)',
      'animation:v271DishIn 3.6s ease-in-out infinite' in cut('.v271OrderMenu i{', '}', html)
      and 'animation:v271CartIn 3.6s ease-in-out infinite' in cut('.v271CartPop{', '}', html)
      and 'animation:v271ReceiptIn 3.6s ease-in-out infinite' in cut('.v271Receipt{', '}', html)
      and 'animation:v271ComparePop 3.6s ease-in-out infinite' in cut('.v271Compare{', '}', html)
      and 'animation:v271PinPop 3.8s ease-in-out infinite' in cut('.v271Pin{', '}', html)
      and 'animation:v271TaxiIn 3.8s ease-in-out infinite' in cut('.v271TaxiCard{', '}', html)
      and 'animation:v271SignalBlink 2.1s linear infinite' in cut('.v271Signal i{', '}', html)
      and 'animation:v271CamMode 2.4s ease-in-out infinite' in cut('.v271Cam em{', '}', html)
      and 'animation:v271SosRing 2.1s ease-out infinite' in cut('.v271Sos i{', '}', html)
      and 'animation:v271LocBob 2.1s ease-in-out infinite' in cut('.v271Loc{', '}', html))
rm = cut('@media (prefers-reduced-motion:reduce){\n    #v271TrManual', '}\n  /* ==== /v271', html)
check('prefers-reduced-motion — 애니메이션 끔 + 부채꼴은 펼쳐진 자리(opacity 1 translate --dx/--dy)에 그대로 보이게',
      '#v271TrManual *,#v271AsstManual *{animation:none !important}' in rm
      and '.v271Fan{opacity:1;transform:translate(var(--dx),var(--dy))}' in rm)

print('\n[⑤ 연결 고리 — 그림 클릭 다음 스텝 · 「설명 닫기」 즉시 닫힘 · 저장 키]')
check("저장 키 — V271_TR_KEY 'jb271_tr_manual_done' · V271_AS_KEY 'jb271_asst_manual_done' · aiPrefNative 와 함께 저장 · JB_PREF_KEYS 복원 목록",
      "var V271_TR_KEY = 'jb271_tr_manual_done';" in html and "var V271_AS_KEY = 'jb271_asst_manual_done';" in html
      and "aiPrefNative(k, '1')" in func_src(html, 'v271Mark')
      and "'jb271_tr_manual_done', 'jb271_asst_manual_done'" in html)
check('스텝 상수 — V271_TR_STEPS = 3, V271_AS_STEPS = 8 · 시작 1 · v271TrPaint/v271AsPaint 가 패널·점 .on 과 "n / N" 글자',
      'var V271_TR_STEPS = 3, V271_AS_STEPS = 8;' in html and 'var v271TrStep = 1, v271AsStep = 1;' in html
      and "st.textContent = v271TrStep + ' / ' + V271_TR_STEPS;" in func_src(html, 'v271TrPaint')
      and "st.textContent = v271AsStep + ' / ' + V271_AS_STEPS;" in func_src(html, 'v271AsPaint')
      and "p.classList.add('on')" in func_src(html, 'v271TrPaint') and "d.classList.add('on')" in func_src(html, 'v271AsPaint'))
check('다음 스텝 — v271TrNext: 3 미만이면 ++, 마지막이면 v271TrClose · v271AsNext: 8 미만이면 ++, 마지막이면 v271AsClose',
      'if(v271TrStep < V271_TR_STEPS){ v271TrStep++; return v271TrPaint(); }' in func_src(html, 'v271TrNext')
      and 'return v271TrClose();' in func_src(html, 'v271TrNext')
      and 'if(v271AsStep < V271_AS_STEPS){ v271AsStep++; return v271AsPaint(); }' in func_src(html, 'v271AsNext')
      and 'return v271AsClose();' in func_src(html, 'v271AsNext'))
check('와이어 — 그림 영역 on(v271TrStage → v271TrNext) · on(v271AsStage → v271AsNext) · ✕/「설명 닫기」 버튼 4개 → 즉시 닫기 함수',
      "on('v271TrStage', 'click', v271TrNext);" in html and "on('v271AsStage', 'click', v271AsNext);" in html
      and "on('v271TrClose', 'click', v271TrClose);" in html and "on('v271TrOk', 'click', v271TrClose);" in html
      and "on('v271AsClose', 'click', v271AsClose);" in html and "on('v271AsOk', 'click', v271AsClose);" in html)
check('openAiModal — v265FirstShow 다음에 v271OnAssistantOpen(#v265First 가 보이는지) · v265FirstClose → v271OnFirstClosed · v265FirstApi → v271OnFirstApi · aiConnectClose → v271OnApiConnectClosed',
      'v271OnAssistantOpen' in func_src(html, 'openAiModal')
      and func_src(html, 'openAiModal').find('v265FirstShow();') < func_src(html, 'openAiModal').find('v271OnAssistantOpen(')
      and 'v271OnFirstClosed()' in func_src(html, 'v265FirstClose')
      and 'v271OnFirstApi()' in func_src(html, 'v265FirstApi')
      and 'v271OnApiConnectClosed()' in func_src(html, 'aiConnectClose'))
check('closeAiModal → v271OnAssistantClosed · jbSplashHide → v271OnSplashGone · 뒤로 가기 V178_LAYERS + v271BackFirst',
      'v271OnAssistantClosed()' in func_src(html, 'closeAiModal')
      and 'v271OnSplashGone()' in func_src(html, 'jbSplashHide')
      and "id:'v271AsstManual'" in cut('  var V178_LAYERS = [', '\n  ];', html)
      and "id:'v271TrManual'" in cut('  var V178_LAYERS = [', '\n  ];', html)
      and 'v271BackFirst()' in func_src(html, 'v178HandleBack'))

print('\n[⑥ i18n — V271_T 7개 국어 · 비한국어 한글 0]')
vt = cut('  var V271_T = {', '  (function(){ for(var k in V271_T)', html)
keys = re.findall(r'\n    (v271\w+):\{', vt)
need = ['v271Close', 'v271CloseAll', 'v271TrTitle', 'v271TrLead', 'v271TrHint',
        'v271Tr1T', 'v271Tr1D', 'v271Tr2T', 'v271Tr2D', 'v271Tr3T', 'v271Tr3D',
        'v271AsTitle', 'v271AsHint'] + [t % n for n in range(1, 9) for t in ('v271AsF%d', 'v271As%dT', 'v271As%dD')]
all_ok = True
bad = []
for k in keys:
    i = vt.find('\n    ' + k + ':{')
    row = brace_from(vt, i) if i >= 0 else ''
    d = dict(re.findall(r"(?:^|[{,\s])(ko|en|ja|zh|th|vi|es):'((?:[^'\\]|\\.)*)'", row))
    ok = set(d.keys()) == set(LANGS) and all(d.get(l) for l in LANGS) and not any(HANGUL.search(d[l]) for l in LANGS[1:])
    if not ok:
        all_ok = False
        bad.append((k, list(d.keys())))
check('V271_T %d개 키 전부 7개 국어 (ko/en/ja/zh/th/vi/es) · 비한국어 한글 0건' % len(need),
      set(keys) == set(need) and all_ok, str(bad[:3]) if bad else str(len(keys)))
check('공통 문구 — v271CloseAll 「설명 닫기」/Close guide · v271TrHint/v271AsHint 「그림을 누르면 다음 설명 · 아래 버튼으로 닫기」 7개 국어',
      "v271CloseAll:{ko:'설명 닫기', en:'Close guide'" in vt
      and "v271TrHint:{ko:'그림을 누르면 다음 설명 · 아래 버튼으로 닫기'" in vt
      and "v271AsHint:{ko:'그림을 누르면 다음 설명 · 아래 버튼으로 닫기'" in vt)
check('번역기 3스텝 문구 — 자동 대화 모드 (추천) · 핸즈프리 모드(일반/주머니/시끄러운 곳) · 수동 마이크 · 📷 사진 번역 · 7개 국어(Auto conversation mode / Hands-free mode)',
      "v271Tr1T:{ko:'🎙️ 자동 대화 모드 (추천)'" in vt and "v271Tr2T:{ko:'🎧 핸즈프리 모드'" in vt
      and "v271Tr3T:{ko:'🎤 수동 마이크 · 📷 사진 번역'" in vt
      and '일반 / 주머니 / 시끄러운 곳' in vt and 'Auto conversation mode' in vt and 'Hands-free mode' in vt)
check('비서 8스텝 문구 — 1 꾹 누르기 · 2 출국 준비 서류 · 3 입국심사 한꺼번에 보기 · 4 공항 혼잡도 · 5 레스토랑 · 6 라이브 · 7 여행·영어 일기 · 8 대중교통 · 상위 폴더 7개 국어',
      "v271As1T:{ko:'🪭 비서 아이콘 꾹 누르기'" in vt and '꾹 누르고 있으면 다른 기능이 나와요' in vt
      and "v271As2T:{ko:'🧳 출국 준비 서류'" in vt and "v271As3T:{ko:'🪪 입국심사 한꺼번에 보기'" in vt
      and "v271As4T:{ko:'🛫 공항 혼잡도'" in vt and "v271As5T:{ko:'🍽️ 레스토랑 (메뉴판 주문 · 영수증 대조)'" in vt
      and "v271As6T:{ko:'🎥 라이브 (AI 쇼핑 · 약국 · 도슨트)'" in vt and "v271As7T:{ko:'📸 여행 일기 · 🗣️ 영어 일기(AI 통화)'" in vt
      and "v271As8T:{ko:'🚇 대중교통 · 숙소 막차 · 🚕 택시'" in vt
      and "v271AsF2:{ko:'🧰 전체 메뉴 · 🧳 출발 준비'" in vt and "v271AsF3:{ko:'✈️ 공항·출입국'" in vt
      and "v271AsF5:{ko:'🍽️ 식사·쇼핑'" in vt and "v271AsF8:{ko:'🚇 이동·숙소'" in vt
      and 'Long-press an assistant icon' in vt and 'Departure documents' in vt)

print('\n[⑦ quickjs — 번역기 3스텝: 그림 클릭 1→2→3→닫힘 · 「설명 닫기」/✕ 즉시 종료 · 재진입 미표시]')
V271_SRC = cut('  var V271_TR_KEY = ', "  try{ if(typeof window !== 'undefined') window.jb269 = ", html)
HARNESS = r'''
var window = {};
var V215_I18N = {};
var __ls = {};
var localStorage = { getItem:function(k){ return __ls[k]===undefined?null:__ls[k]; }, setItem:function(k,v){ __ls[k]=String(v); }, removeItem:function(k){ delete __ls[k]; } };
var __prefs = {};
function aiPrefNative(k,v){ __prefs[k]=String(v); return true; }
function EL(id, hidden){
  var self = { id:id, hidden:!!hidden, textContent:'', attrs:{}, handlers:{}, _cls:{},
    classList:{ add:function(c){ self._cls[c]=1; }, remove:function(c){ delete self._cls[c]; }, contains:function(c){ return !!self._cls[c]; } },
    addEventListener:function(ev, fn){ self.handlers[ev]=fn; },
    setAttribute:function(k,v){ self.attrs[k]=v; } };
  return self;
}
var __els = {
  v265First:EL('v265First', true), aiModal:EL('aiModal', true), aiConnectModal:EL('aiConnectModal', true),
  v271TrManual:EL('v271TrManual', true), v271AsstManual:EL('v271AsstManual', true), jbSplash:EL('jbSplash', true),
  v271TrStage:EL('v271TrStage', false), v271AsStage:EL('v271AsStage', false),
  v271TrOk:EL('v271TrOk', false), v271AsOk:EL('v271AsOk', false),
  v271TrClose:EL('v271TrClose', false), v271AsClose:EL('v271AsClose', false)
};
var __text = {};
function T(id){ if(__els[id]) return __els[id]; return __text[id] || (__text[id] = EL(id, false)); }
function $(id){ if(__els[id]) return __els[id]; if(id && id.indexOf('v271') === 0) return T(id); return null; }
function v215T(k){ return 'T:' + k; }
'''
Q1 = HARNESS + V271_SRC + r'''
var out = {};
out.trStart = v271IsDone(V271_TR_KEY);
out.splash1 = v271OnSplashGone();
out.trVis1 = (__els.v271TrManual.hidden === false);
out.step0 = T('v271TrStep').textContent;
out.p1on0 = T('v271TrP1').classList.contains('on');
out.p2on0 = T('v271TrP2').classList.contains('on');
out.dot1 = T('v271TrDot1').classList.contains('on');
out.title = T('v271TrTitle').textContent;
out.hint = T('v271TrHint').textContent;
out.ok = T('v271TrOk').textContent;
/* 그림(본문) 영역 클릭 → 2/3 */
out.n1 = __els.v271TrStage.handlers.click();
out.step1 = T('v271TrStep').textContent;
out.p2on1 = T('v271TrP2').classList.contains('on');
out.p1on1 = T('v271TrP1').classList.contains('on');
out.dot2 = T('v271TrDot2').classList.contains('on');
/* → 3/3 */
out.n2 = __els.v271TrStage.handlers.click();
out.step2 = T('v271TrStep').textContent;
out.p3on2 = T('v271TrP3').classList.contains('on');
out.dot3 = T('v271TrDot3').classList.contains('on');
out.trDoneBefore = __ls['jb271_tr_manual_done'];
/* 3/3 에서 그림 클릭 → 닫힘 + 저장 */
out.n3 = __els.v271TrStage.handlers.click();
out.trHidden = __els.v271TrManual.hidden;
out.trDone = __ls['jb271_tr_manual_done'];
out.trPref = __prefs['jb271_tr_manual_done'];
/* 재진입 → 다시 안 뜬다 */
out.splash2 = v271OnSplashGone();
out.trVis2 = (__els.v271TrManual.hidden === false);
JSON.stringify(out);
'''
try:
    q1 = json.loads(quickjs.Context().eval(Q1))
except Exception as exc:  # noqa: BLE001
    q1 = {}
    print('  quickjs(tr steps) 오류:', str(exc)[:400])
check('quickjs: 첫 진입 — 스플래시 뒤 번역기 설명서 1/3 표시 · 스텝 표시 "1 / 3" · P1 만 on · 점1 on · 제목/힌트/「설명 닫기」 번역 적용',
      q1.get('trStart') is False and q1.get('splash1') is True and q1.get('trVis1') is True
      and q1.get('step0') == '1 / 3' and q1.get('p1on0') is True and q1.get('p2on0') is False and q1.get('dot1') is True
      and q1.get('title') == 'T:v271TrTitle' and q1.get('hint') == 'T:v271TrHint' and q1.get('ok') == 'T:v271CloseAll', str(q1)[:200])
check('quickjs: 그림 클릭 → 2/3(P2 on·P1 off·점2 on) → 3/3(P3 on·점3 on) · 아직 저장 안 함',
      q1.get('n1') is True and q1.get('step1') == '2 / 3' and q1.get('p2on1') is True and q1.get('p1on1') is False
      and q1.get('dot2') is True and q1.get('n2') is True and q1.get('step2') == '3 / 3' and q1.get('p3on2') is True
      and q1.get('dot3') is True and q1.get('trDoneBefore') is None)
check('quickjs: 마지막 3/3 에서 그림 클릭 → 닫힘 · jb271_tr_manual_done=1 (localStorage·aiPrefNative) · 재진입하면 안 뜬다',
      q1.get('n3') is True and q1.get('trHidden') is True and q1.get('trDone') == '1' and q1.get('trPref') == '1'
      and q1.get('splash2') is False and q1.get('trVis2') is False)

Q2 = HARNESS + V271_SRC + r'''
var out = {};
/* 하단 「설명 닫기」 — 1/3 에서 바로 누르면 즉시 전체 닫힘 */
v271OnSplashGone();
out.show1 = (__els.v271TrManual.hidden === false);
__els.v271TrOk.handlers.click();
out.okHidden = __els.v271TrManual.hidden;
out.okDone = __ls['jb271_tr_manual_done'];
/* 다시(새 저장소) — 2/3 로 간 뒤 ✕ 누르면 즉시 전체 닫힘 */
delete __ls['jb271_tr_manual_done'];
__els.v271TrManual.hidden = true;
v271OnSplashGone();
__els.v271TrStage.handlers.click();
out.step2 = T('v271TrStep').textContent;
__els.v271TrClose.handlers.click();
out.xHidden = __els.v271TrManual.hidden;
out.xDone = __ls['jb271_tr_manual_done'];
/* 비서 화면이 떠 있으면 스플래시가 사라져도 번역기 설명서는 안 뜬다 */
delete __ls['jb271_tr_manual_done'];
__els.v271TrManual.hidden = true;
__els.aiModal.hidden = false;
out.eSplash = v271OnSplashGone();
out.eTrHidden = __els.v271TrManual.hidden;
__els.aiModal.hidden = true;
/* 뒤로 가기 — 열린 설명서를 먼저 닫고 저장 */
out.fShow = v271OnSplashGone();
out.fBack = v271BackFirst();
out.fHidden = __els.v271TrManual.hidden;
out.fDone = __ls['jb271_tr_manual_done'];
JSON.stringify(out);
'''
try:
    q2 = json.loads(quickjs.Context().eval(Q2))
except Exception as exc:  # noqa: BLE001
    q2 = {}
    print('  quickjs(tr close) 오류:', str(exc)[:400])
check('quickjs: 1/3 에서 하단 「설명 닫기」 클릭 → 다음 스텝 안 보고 즉시 닫힘 · 저장',
      q2.get('show1') is True and q2.get('okHidden') is True and q2.get('okDone') == '1')
check('quickjs: 2/3 로 간 뒤 ✕ 클릭 → 즉시 닫힘 · 저장 (어느 스텝에서든)',
      q2.get('step2') == '2 / 3' and q2.get('xHidden') is True and q2.get('xDone') == '1')
check('quickjs: 비서 화면이 떠 있으면 번역기 설명서는 안 뜬다 · 뒤로 가기는 열린 설명서를 먼저 닫고 저장',
      q2.get('eSplash') is False and q2.get('eTrHidden') is True
      and q2.get('fShow') is True and q2.get('fBack') is True and q2.get('fHidden') is True and q2.get('fDone') == '1')

print('\n[⑧ quickjs — 비서 8스텝: API 안내 뒤 1회 표시 · 그림 클릭 1→…→8→닫힘 · 「설명 닫기」/✕ 즉시 종료]')
Q3 = HARNESS + V271_SRC + r'''
var out = {};
/* 비서 A — #v265First 가 떴다가 ✕ 닫힘 → 비서 설명서 1/5 부터 */
__els.aiModal.hidden = false;
out.aOpen = v271OnAssistantOpen(true);
out.aVis0 = (__els.v271AsstManual.hidden === false);
out.aWait = v271AsWait;
v271OnFirstClosed();
out.aVis1 = (__els.v271AsstManual.hidden === false);
out.aStep0 = T('v271AsStep').textContent;
out.aP1on = T('v271AsP1').classList.contains('on');
out.aPress = T('v271As1T').textContent;
/* 그림 클릭 1→2→3→4→5→6→7→8 */
__els.v271AsStage.handlers.click(); out.s2 = T('v271AsStep').textContent; out.p2 = T('v271AsP2').classList.contains('on'); out.p1off = !T('v271AsP1').classList.contains('on');
__els.v271AsStage.handlers.click(); out.s3 = T('v271AsStep').textContent; out.p3 = T('v271AsP3').classList.contains('on');
__els.v271AsStage.handlers.click(); out.s4 = T('v271AsStep').textContent; out.p4 = T('v271AsP4').classList.contains('on');
__els.v271AsStage.handlers.click(); out.s5 = T('v271AsStep').textContent; out.p5 = T('v271AsP5').classList.contains('on');
__els.v271AsStage.handlers.click(); out.s6 = T('v271AsStep').textContent; out.p6 = T('v271AsP6').classList.contains('on');
__els.v271AsStage.handlers.click(); out.s7 = T('v271AsStep').textContent; out.p7 = T('v271AsP7').classList.contains('on');
__els.v271AsStage.handlers.click(); out.s8 = T('v271AsStep').textContent; out.p8 = T('v271AsP8').classList.contains('on'); out.dot8 = T('v271AsDot8').classList.contains('on');
out.doneBefore = __ls['jb271_asst_manual_done'];
/* 8/8 에서 그림 클릭 → 닫힘 + 저장 */
__els.v271AsStage.handlers.click();
out.aHidden = __els.v271AsstManual.hidden;
out.aDone = __ls['jb271_asst_manual_done'];
out.aPref = __prefs['jb271_asst_manual_done'];
/* 재진입하면 다시 안 뜬다 */
out.aOpen2 = v271OnAssistantOpen(false);
out.aVis2 = (__els.v271AsstManual.hidden === false);
JSON.stringify(out);
'''
try:
    q3 = json.loads(quickjs.Context().eval(Q3))
except Exception as exc:  # noqa: BLE001
    q3 = {}
    print('  quickjs(as steps A) 오류:', str(exc)[:400])
check('quickjs: #v265First 가 떴으면 닫기 전에는 안 뜨고(wait 1) · ✕ 닫은 직후 1/8 표시 ("1 / 8" · P1 on · 1번 문구 번역)',
      q3.get('aOpen') is False and q3.get('aVis0') is False and q3.get('aWait') == 1
      and q3.get('aVis1') is True and q3.get('aStep0') == '1 / 8' and q3.get('aP1on') is True
      and q3.get('aPress') == 'T:v271As1T', str(q3)[:200])
check('quickjs: 그림 클릭 → 2/8 → 3/8 → … → 8/8 (패널·점 이동) · 아직 저장 안 함',
      q3.get('s2') == '2 / 8' and q3.get('p2') is True and q3.get('p1off') is True
      and q3.get('s3') == '3 / 8' and q3.get('p3') is True and q3.get('s4') == '4 / 8' and q3.get('p4') is True
      and q3.get('s5') == '5 / 8' and q3.get('p5') is True and q3.get('s6') == '6 / 8' and q3.get('p6') is True
      and q3.get('s7') == '7 / 8' and q3.get('p7') is True and q3.get('s8') == '8 / 8' and q3.get('p8') is True
      and q3.get('dot8') is True and q3.get('doneBefore') is None)
check('quickjs: 마지막 8/8 에서 그림 클릭 → 닫힘 · jb271_asst_manual_done=1 저장 · 재진입이면 안 뜬다',
      q3.get('aHidden') is True and q3.get('aDone') == '1' and q3.get('aPref') == '1'
      and q3.get('aOpen2') is False and q3.get('aVis2') is False)

Q4 = HARNESS + V271_SRC + r'''
var out = {};
/* 비서 B — 🔑 API 연결 바로가기 → API 연결 창이 닫히면(키 연결 완료·나중에·뒤로) 1/5 표시 */
__els.aiModal.hidden = false;
v271OnAssistantOpen(true);
v271OnFirstApi();
out.bWait = v271AsWait;
out.bVis0 = (__els.v271AsstManual.hidden === false);
v271OnApiConnectClosed();
out.bVis1 = (__els.v271AsstManual.hidden === false);
out.bStep = T('v271AsStep').textContent;
/* 2/5 로 간 뒤 하단 「설명 닫기」 → 즉시 전체 종료 + 저장 */
__els.v271AsStage.handlers.click();
out.bStep2 = T('v271AsStep').textContent;
__els.v271AsOk.handlers.click();
out.bHidden = __els.v271AsstManual.hidden;
out.bDone = __ls['jb271_asst_manual_done'];
/* 비서 C — #v265First 가 안 뜨는 상태로 열면 바로 1/5 · 3/5 에서 ✕ → 즉시 종료 */
delete __ls['jb271_asst_manual_done'];
__els.aiModal.hidden = false;
out.cOpen = v271OnAssistantOpen(false);
out.cVis = (__els.v271AsstManual.hidden === false);
out.cStep = T('v271AsStep').textContent;
__els.v271AsStage.handlers.click();
__els.v271AsStage.handlers.click();
out.cStep3 = T('v271AsStep').textContent;
__els.v271AsClose.handlers.click();
out.cHidden = __els.v271AsstManual.hidden;
out.cDone = __ls['jb271_asst_manual_done'];
/* 비서 D — #v265First 를 기다리는 중에 비서를 닫으면 대기 해제 · 설명서 숨김 (번역기 설명서는 아직이면 이때 뜬다) */
delete __ls['jb271_asst_manual_done'];
delete __ls['jb271_tr_manual_done'];
__els.v271TrManual.hidden = true;
__els.aiModal.hidden = false;
v271OnAssistantOpen(true);
out.dWait = v271AsWait;
__els.aiModal.hidden = true;
v271OnAssistantClosed();
out.dWait2 = v271AsWait;
out.dAsHidden = __els.v271AsstManual.hidden;
out.dTrVis = (__els.v271TrManual.hidden === false);
JSON.stringify(out);
'''
try:
    q4 = json.loads(quickjs.Context().eval(Q4))
except Exception as exc:  # noqa: BLE001
    q4 = {}
    print('  quickjs(as steps B/C/D) 오류:', str(exc)[:400])
check('quickjs: 🔑 API 연결 바로가기 → API 연결 창이 닫힐 때까지 기다렸다(wait 2) · 닫힌 직후 1/8 표시',
      q4.get('bWait') == 2 and q4.get('bVis0') is False and q4.get('bVis1') is True and q4.get('bStep') == '1 / 8')
check('quickjs: 비서 2/8 에서 하단 「설명 닫기」 클릭 → 즉시 전체 종료 · 저장',
      q4.get('bStep2') == '2 / 8' and q4.get('bHidden') is True and q4.get('bDone') == '1')
check('quickjs: #v265First 가 안 뜨면 바로 1/8 표시 · 3/8 에서 ✕ 클릭 → 즉시 종료 · 저장',
      q4.get('cOpen') is True and q4.get('cVis') is True and q4.get('cStep') == '1 / 8'
      and q4.get('cStep3') == '3 / 8' and q4.get('cHidden') is True and q4.get('cDone') == '1')
check('quickjs: #v265First 기다리는 중 비서를 닫으면 대기 해제 · 비서 설명서 숨김 · 번역기 화면이 보이니 번역기 설명서(아직이면) 표시',
      q4.get('dWait') == 1 and q4.get('dWait2') == 0 and q4.get('dAsHidden') is True and q4.get('dTrVis') is True)

print('\n[⑨ 보존 — v270 카메라 폴더·바로가기 · v268 첫 안내 일정 · v269 시뮬레이션 수정 · JB_YT_STUDY_ENABLED=false]')
check('v270·v273·v279·v286 유지 — V269_KEY jb286_quick_row_v1 · v269CamFolder · v269CamBar · V269_MAX 4 · 기본 4개',
      "var V269_KEY = 'jb287_quick_row_v1';" in html and 'id="v269CamFolder"' in html and 'id="v269CamBar"' in html
      and 'var V269_MAX = 3;' in html and "var V269_DEF = ['alltools', 'airport', 'prep'];" in html)
check('v268·v269·v264 유지 — jb268_notice_sched_v1 · menuFullOpen 배너 숨김 · JB_YT_STUDY_ENABLED = false · 쿠팡 파트너스 훅',
      'jb268_notice_sched_v1' in html and 'body.menuFullOpen #aiGlassBanner{display:none !important}' in html
      and 'window.JB_YT_STUDY_ENABLED = false;' in html and 'jbAffConvertShoppingUrl' in html)

print('\n' + '=' * 74)
if fails:
    print('v271 실패 %d / %d' % (len(fails), checks[0]))
    for x in fails:
        print('  -', x)
    sys.exit(1)
print('v271 %d개 검사 전부 통과 ✅' % checks[0])
