# -*- coding: utf-8 -*-
"""v265 검사 — 📸 여행 사진 자동 일기 · 🗣️ AI 영어 통화 연습 · 🔐 첫 설치 안내 · 권한 재확인 · 🎨 비서 배경 · 🔑 API 키 한 번에 연결 · 🐞 조용한 오류 로그

합의 (준 2026-12-20 09:03~09:40 + 스티어링):
  A) 첫 설치 첫 화면 = 강조 색 박스 「June bee를 효율적으로 사용하시려면 반드시 무료 API를 연결하세요」 + 🔑 API 연결 바로가기 + ✕ 닫기(바로 앱으로)
  B) 핸즈프리·주머니 모드는 켤 때마다 배터리·근처 기기·마이크 실제 상태 재확인 (1회 잠금 제거 · 세션 안 중복 방지만)
     · 이어폰 설정 시트: 출력 방식 제목+두 버튼은 항상 보임 · 체크 2개만 접힘 · 펼치기 버튼은 그 아래 · 좌우 스와이프로 닫기(✕ 닫기 제거) · dB 줄 제거
  C) 🎨 여행 비서 배경 — 프리셋 그라데이션 · 내 사진 + 흐림 슬라이더 · 기본으로 (jb265_ai_bg_v1)
  D) 📸 여행 사진 자동 일기 — EXIF 시간·GPS → 날짜별 동선 + 일기 초안(Gemini) → 한 장씩 넘기기 · 저장(jb265_diaries_v1) · 재생성
  E) 🗣️ AI 영어 통화 연습 — 전화 UI · AI가 먼저 「Hi! How was your day?」 · 음성(Deepgram/SR) · 최대 5분 · 교정 카드 · 💎 PRO 배지
  F) 🔑 API 키 — 붙여넣기/클립보드 자동 입력 + 「확인」 한 번으로 저장·연결·닫기 (별도 「이 설정으로 시작하기」 단계는 키 모드에서 숨김)
  G) 🐞 심각한 오류만 워커 /errlog 로 조용히 자동 전송 (코드별 24시간 1회 throttle · 개인정보 제거 · 재시도 없음)
  · v264 유지: JB_YT_STUDY_ENABLED = false · q_ytStudy 등 코드 보존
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
JAVA = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice')
MAIN_KT = open(os.path.join(JAVA, 'MainActivity.kt'), encoding='utf-8').read()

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
    # v265 블록의 함수는 두 칸 들여쓰기로 시작한다 — 다음 최상위 함수/주석/변수 선언까지를 잘라 낸다
    # (문자열 안의 백틱·따옴표·정규식 때문에 중괄호 세기보다 이 방식이 안전하다)
    i = src.find('\n  function ' + name + '(')
    if i >= 0:
        m = re.search(r'\n  (?:function |/\*|\(function|window\.|[A-Za-z_$][\w$]*\s*=)', src[i + 3:])
        j = (i + 3 + m.start()) if m else len(src)
        return src[i:j]
    i = src.find('function ' + name + '(')
    return brace_from(src, i) if i >= 0 else ''


V265T = cut('  var V265_T = {', '  (function(){ for(var k in V265_T)', html)


def row_of(key):
    i = V265T.find('\n    ' + key + ':{')
    if i < 0:
        i = V265T.find(key + ':{')
    if i < 0:
        return ''
    return brace_from(V265T, i)


def langs_of_row(row):
    return dict(re.findall(r"(?:^|[{,\s])(ko|en|ja|zh|th|vi|es):'((?:[^'\\]|\\.)*)'", row))


def row_langs_ok(key):
    row = row_of(key)
    if not row:
        return False, 'missing'
    d = langs_of_row(row)
    if set(d.keys()) != set(LANGS):
        return False, 'langs=' + str(list(d.keys()))
    if not d.get('ko'):
        return False, 'empty ko'
    for lg in LANGS[1:]:
        if not d.get(lg):
            return False, 'empty ' + lg
        if HANGUL.search(d[lg]):
            return False, 'hangul in ' + lg + ': ' + d[lg][:20]
    return True, d['ko'][:18]


# ======================================================================
print('[① 버전 · 공지 · 문법 · assets]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 350', vc is not None and int(vc.group(1)) == 350, vc.group(1) if vc else '')
check('gradle versionName 1.0.150', vn is not None and vn.group(1) == '1.0.150', vn.group(1) if vn else '')
check('푸터 1.0.150', '<div class="footver">June bee Version 1.0.150</div>' in html)
check('여행비서 버전 표기 1.0.150', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.150<', html) is not None)
check('appVersion 7개 국어 = 1.0.150 · 1.0.150 정확히 9군데',
      re.search(r"appVersion:\{ko:'June bee Version 1\.0\.150'[^}]*es:'June bee Version 1\.0\.150'\}", html) is not None
      and html.count('1.0.150') == 9, str(html.count('1.0.150')))
check('1.0.64 잔존 0 · 버전 폴백 1.0.150 · v265 상수는 문자열 분리(1.0.150 카운트에 안 잡힘)',
      html.count('1.0.64') == 0 and "ver = '1.0.' + '150'" in html and "V265_VERSION = '1.0.' + '150'" in html)
cards = re.findall(r'✨ June bee v265 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v265 공지 카드 7개 국어 · 비한국어 6장 한글 0건', len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)], str(len(cards)))
check('v265 공지 한국어 — 여행 사진 자동 일기 · AI 영어 통화 연습 · 무료 API를 연결 · 붙여넣으면 자동 · 다시 확인 · 배경',
      len(cards) == 7 and all(k in cards[0] for k in ['여행 사진 자동 일기', 'AI 영어 통화 연습', '무료 API를 연결하세요', '붙여넣으면 자동으로 들어가고', '권한을 다시 확인해요', '여행 비서 배경']))
check('v269 공지가 각 언어 맨 위 · v268 카드 다음 자리 · v267/v266/v265/v264/v263 카드 7개 국어 유지',
      html.count('✨ June bee v270 ') == 7 and html.count('✨ June bee v268 ') == 7 and html.count('✨ June bee v267 ') == 7 and html.count('✨ June bee v266 ') == 7 and html.count('✨ June bee v265 ') == 7 and html.count('✨ June bee v264 ') == 7 and html.count('✨ June bee v263 ') == 7
      and html.find('✨ June bee v270 ') < html.find('✨ June bee v268 ') < html.find('✨ June bee v267 ') < html.find('✨ June bee v266 ') < html.find('✨ June bee v265 ') < html.find('✨ June bee v264 ') < html.find('✨ June bee v263 ')
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v350 " % lg) in html for lg in LANGS))
cards266 = re.findall(r'✨ June bee v266 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v266 공지 카드 7개 국어 · 비한국어 6장 한글 0건 · 한국어에 닫기·스와이프·구글 API(무료) 안내', len(cards266) == 7 and not [c[:20] for i, c in enumerate(cards266) if i > 0 and HANGUL.search(c)]
      and all(k in cards266[0] for k in ['눌리지 않던', '구글 API(무료)', '차분한 색']))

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
    check('index.html == android/app/src/main/assets/index.html 바이트 일치',
          open(ASSETS, 'rb').read() == open(path, 'rb').read())
else:
    check('android/app/src/main/assets/index.html 존재', False, '없음')
check('v264 유지 — JB_YT_STUDY_ENABLED = false · q_ytStudy i18n 그대로',
      'window.JB_YT_STUDY_ENABLED = false;' in html and re.search(r"q_ytStudy:\{ko:'유튜브 학습'", html) is not None)

# ======================================================================
print('\n[② A) 🔐 첫 설치 첫 화면 안내]')
# ======================================================================
check('#v265First role=dialog aria-modal · hidden · #v265FirstBox · v283 [취소]/[확인] 두 버튼 · #v265FirstCloseBtn(위 ✕ · 아래 「✕ 닫기」 버튼 없음)',
      'id="v265First" role="dialog" aria-modal="true" aria-labelledby="v265FirstBox" hidden' in html
      and 'id="v265FirstBox">프로그램을 효율적으로 사용하시려면 구글 API(무료)를 연결하세요</div>' in html
      and 'id="v283FirstCancel" class="v283firstCancel">취소</button>' in html
      and 'id="v283FirstOk" class="v283firstOk">확인</button>' in html
      and '🔑 API 연결 바로가기</button>' not in cut('id="v265First" role="dialog"', '<!-- ==== v152', html)
      and 'id="v265FirstCloseBtn" aria-label="닫기" title="닫기">✕</button>' in html
      and '✕ 닫기</button>' not in cut('id="v265First" role="dialog"', '<!-- ==== v152', html))
check('문구 정확 — 「프로그램을 효율적으로 사용하시려면 구글 API(무료)를 연결하세요」 (v267: June bee → 프로그램)',
      html.count('프로그램을 효율적으로 사용하시려면 구글 API(무료)를 연결하세요') >= 2 and '반드시 무료 API' not in html and 'June bee를 효율적으로' not in html)
v265css = cut('/* ==== v265 🔐 첫 설치 첫 화면 안내', '/* ==== /v265 ==== */', html)
check('CSS — #v265First z-index 2500 (스플래시 2000 위) · 차분한 꿀빛 박스(빨간색 없음) · 위 ✕ 36px 원 · API 버튼 크게(56px)',
      '#v265First{position:fixed;inset:0;z-index:2500' in v265css and 'font-size:18.5px;font-weight:800' in cut('#v265FirstBox{', '}', html)
      and 'linear-gradient(180deg,#FFF9EC' in cut('#v265FirstBox{', '}', html)
      and all(c not in cut('#v265FirstBox{', '}', html) for c in ['#FF5A1F', '#F0442A', '#D92662'])
      and 'width:36px;height:36px' in cut('#v265FirstCloseBtn{', '}', html) and '#v265FirstTop{display:flex' in html
      and 'min-height:56px' in cut('#v265FirstApiBtn{', '}', html))
check('v266 — 버튼 연결 헬퍼 v265WireOn · v265SetTx 는 $(id) 로 찾는다 ($(\'id\') 리터럴 금지)',
      'function v265WireOn(id, ev, fn){ var e = $(id);' in html and 'function v265SetTx(id, key){ var e = $(id);' in html and "$('id')" not in html)
check('v268 — 첫 안내 닫기는 위 ✕ 로만 (v266FirstSwipe 스와이프 닫기 제거)', 'v266FirstSwipe' not in html)
check('JS — 첫 안내 함수 + localStorage jb265_first_notice_v1 · v265FirstApi→aiConnectOpen+ai238SetMode(key) · v265FirstClose→aiOnboardMarked',
      all(('function ' + n + '(') in html for n in ['v265FirstDone', 'v265FirstPending', 'v265FirstMark', 'v265FirstHide', 'v265FirstShow', 'v265FirstApi', 'v265FirstClose'])
      and "var V265_LS_FIRST = 'jb265_first_notice_v1';" in html
      and 'aiConnectOpen(false)' in func_src(html, 'v265FirstApi') and "ai238SetMode('key')" in func_src(html, 'v265FirstApi')
      and 'v265KeyClipboardApply(true)' in func_src(html, 'v265FirstApi')
      and 'aiOnboardMarked()' in func_src(html, 'v265FirstClose') and 'v265FirstMark()' in func_src(html, 'v265FirstClose'))
check('v266 — 첫 설치 안내는 부팅 때가 아니라 비서 화면(openAiModal)을 처음 열 때 · 기존 1.5초 AI 연결 안내는 첫 안내가 대기 중이면 건너뛴다',
      'try{ v265FirstShow(); }catch(eF){}' not in html
      and "try{ if(typeof v265FirstShow === 'function') v265FirstShow(); }catch(eF1){}" in html
      and "if(typeof v265FirstPending === 'function' && v265FirstPending()) return;" in html
      and html.find('v265FirstPending()) return;') < html.find('aiOnboardNeeded() && aiConnectOpen(false)'))
for k in ['v265FirstMsg', 'v265FirstApi', 'v265FirstClose']:
    ok, d = row_langs_ok(k)
    check('i18n %s — 7개 국어 · 비한국어 한글 0' % k, ok, d)

Q_FIRST = r'''
var window = {};
var __ls = {};
var localStorage = { getItem:function(k){ return __ls[k]===undefined?null:__ls[k]; }, setItem:function(k,v){ __ls[k]=String(v); } };
var V265_LS_FIRST = 'jb265_first_notice_v1';
var V268_NOTICE_KEY = 'jb268_notice_sched_v1';
var V268_NOTICE_GAP = 3 * 60 * 60 * 1000;
function aiPrefNative(k,v){ __ls['N_'+k] = String(v); }
var __els = { v265First:{ hidden:true } };
function $(id){ return __els[id] || null; }
function v265ApplyLang(){ return true; }
function v215T(k){ return k; }
var __calls = [];
var AND = { readClipboard:function(){ return ''; } };
function aiConnectOpen(a){ __calls.push('connectOpen:' + String(a)); return true; }
function ai238SetMode(m){ __calls.push('mode:' + m); return m; }
function aiOnboardMarked(){ __calls.push('onboardMarked'); }
''' + '\n'.join(func_src(html, fn) for fn in ['v268NoticeToday', 'v268NoticeDayNo', 'v268NoticeLoad', 'v268NoticeSave', 'v268NoticeDue', 'v265FirstDone', 'v265FirstPending', 'v265FirstMark', 'v265FirstHide', 'v265FirstShow', 'v265KeyExtract', 'v265KeyFill', 'v265KeyClipboardApply', 'v265FirstApi', 'v265FirstClose']) + r'''
var out = {};
out.pending0 = v265FirstPending();
out.show1 = v265FirstShow();
out.hidden1 = __els.v265First.hidden;
out.pending1 = v265FirstPending();
var __ls2 = {};
localStorage.getItem = function(k){ return __ls2[k]===undefined?null:__ls2[k]; };
localStorage.setItem = function(k,v){ __ls2[k]=String(v); };
out.pending2 = v265FirstPending();
v265FirstShow();
out.hidden2 = __els.v265First.hidden;
v265FirstClose();
out.hidden3 = __els.v265First.hidden;
out.marked = __ls2['jb265_first_notice_v1'];
out.calls1 = __calls.slice();
var __ls3 = {};
localStorage.getItem = function(k){ return __ls3[k]===undefined?null:__ls3[k]; };
localStorage.setItem = function(k,v){ __ls3[k]=String(v); };
v265FirstShow();
__calls.length = 0;
v265FirstApi();
out.calls2 = __calls.slice();
out.afterApi = { hidden:__els.v265First.hidden, flag:__ls3['jb265_first_notice_v1'] };
out.pending3 = v265FirstPending();
JSON.stringify(out);
'''
try:
    q1 = json.loads(quickjs.Context().eval(Q_FIRST))
except Exception as exc:  # noqa: BLE001
    q1 = {}
    print('  quickjs(first) 오류:', str(exc)[:400])
check('quickjs: 첫 실행 → pending true · v265FirstShow 열림(hidden false) · 닫기 전에는 플래그를 안 적는다 · 두 번째 실행(새 저장소)도 pending true',
      q1.get('pending0') is True and q1.get('show1') is True and q1.get('hidden1') is False
      and q1.get('pending1') is True and q1.get('pending2') is True and q1.get('hidden2') is False, str(q1)[:200])
check('quickjs: ✕ 닫기 → 숨김 · jb265_first_notice_v1=1 · aiOnboardMarked (바로 앱으로 · API 화면 건너뜀)',
      q1.get('hidden3') is True and q1.get('marked') == '1' and q1.get('calls1') == ['onboardMarked'], str(q1.get('calls1')))
check('quickjs: 🔑 API 연결 바로가기 → 플래그 저장 · 숨김 · aiConnectOpen(false) + ai238SetMode(key)',
      q1.get('afterApi', {}).get('hidden') is True and q1.get('afterApi', {}).get('flag') == '1'
      and q1.get('calls2') == ['connectOpen:false', 'mode:key'] and q1.get('pending3') is False, str(q1.get('calls2')))

# ======================================================================
print('\n[③ B) 🔐 핸즈프리/주머니 권한 재확인 + 이어폰 시트 스티어링]')
# ======================================================================
pflow = func_src(html, 'v263EarPermFlow')
pfin = func_src(html, 'v263EarPermFinish')
check('1회 잠금 제거 — v263EarPermDone() 항상 false · Flow 는 done 을 보지 않는다 · Finish 는 localStorage 에 1회 플래그를 쓰지 않는다',
      'function v263EarPermDone(){ return false; }' in html and 'if(v263EarPermDone()) return false;' not in pflow
      and 'v221LsSet(V263_LS_EAR_PERM' not in pfin and 'V263_LS_EAR_PERM' in html)
check('세션 안 중복 방지 — v263EarPermLastAt(800ms) · v263EarPermBusy · Finish 가 LastAt 기록 · 매번 실제 상태(need) 확인 그대로',
      'var v263EarPermBusy = false, v263EarPermLastAt = 0;' in html and 'v263EarPermLastAt' in pflow and 'v263EarPermLastAt =' in pfin
      and '< 800' in pflow and 'if(v263EarPermBusy) return false;' in pflow
      and 'AND.isIgnoringBatteryOptimizations' in func_src(html, 'v263EarPermSteps')
      and 'AND.hasBtPermission' in func_src(html, 'v263EarPermSteps') and 'AND.hasMicPermission' in func_src(html, 'v263EarPermSteps'))
check('켤 때마다 부른다 — v221EarStart(핸즈프리 켜기) · v239SetBtMic(on=true)(주머니 모드) 두 곳 모두 v263EarPermFlow()',
      'v263EarPermFlow();' in func_src(html, 'v221EarStart') and 'if(on){ try{ v263EarPermFlow(); }catch(ePermP){} }' in func_src(html, 'v239SetBtMic'))

sheet = cut('<div id="v221EarSheet" hidden>', '<!-- ==== v163 🌤️', html)
card = cut('<div id="v221EarCard"', '<!-- ==== v163 🌤️', html)
earmore = cut('id="v263EarMore" hidden>', '</div>\n    <!-- v265', card)
check('① 「자동대화모드 이어폰 출력 방식」 제목·힌트·양쪽/좌우 버튼은 접지 않고 항상 보임 (#v263EarMore 밖)',
      card.find('id="v221EarOutLabel"') < card.find('id="v221EarOutHint"') < card.find('id="v221EarOutBoth"') < card.find('id="v221EarOutSplit"') < card.find('id="v263EarMoreBtn"')
      and 'id="v263EarMore" hidden>' in sheet
      and card.find('id="v263EarMore"') < card.find('id="v230EarCueChk"') < card.find('id="v251DirLockChk"'))
check('② 펼치기/접기 버튼은 출력 방식 버튼 아래 · #v263EarMore 안에는 체크 2개(턴 알림음·언어 방향 고정)만',
      card.find('id="v221EarOutSplit"') < card.find('id="v263EarMoreBtn"') < card.find('id="v263EarMore"')
      and 'id="v230EarCueChk"' in earmore and 'id="v251DirLockChk"' in earmore and 'id="v221EarOutBoth"' not in earmore)
eswipe = cut('function v265EarSwipe(){', '/* ====', html)
check('③ ✕ 닫기 버튼 제거 · 좌우 스와이프로 닫기(v265EarSwipe → v221EarSheetClose · dx>=56) · 배경 탭 닫기 유지',
      'id="v221EarCloseBtn"' not in html and 'function v265EarSwipe(){' in html
      and 'v221EarSheetClose()' in eswipe and '>= 56' in eswipe
      and "sh.addEventListener('click', function(ev){ try{ if(ev && ev.target === sh) v221EarSheetClose(); }catch(eC){} });" in html)
check('④ 맨 아래 「지금 마이크 소리 … · 입력: …」 줄(#v242MicLevel) 제거 · JS 함수·i18n 은 유지',
      'id="v242MicLevel"' not in sheet and 'function v242MicLevelText' in html
      and re.search(r"v242MicLevel:\{ko:'🎚️ 지금 마이크 소리", html) is not None)

Q_PERM = r'''
var __ls = {};
var localStorage = { getItem:function(k){ return __ls[k]===undefined?null:__ls[k]; }, setItem:function(k,v){ __ls[k]=String(v); } };
function v221LsGet(k){ return __ls[k]===undefined?null:__ls[k]; }
function v221LsSet(k, v){ if(v==null) delete __ls[k]; else __ls[k]=String(v); }
var __calls = [];
var __batt = true, __bt = false, __mic = true;
var AND = {
  isIgnoringBatteryOptimizations:function(){ return __batt; },
  requestBatteryExemption:function(){ __calls.push('battery'); return true; },
  hasBtPermission:function(){ return __bt; },
  requestBtPermission:function(){ __calls.push('bt'); return true; },
  hasMicPermission:function(){ return __mic; },
  requestMicPermission:function(){ __calls.push('mic'); return true; }
};
var window = {};
var V263_LS_EAR_PERM = 'jb263_ear_perm_v1', v263EarPermBusy = false, v263EarPermLastAt = 0;
function setInterval(){ return 1; } function clearInterval(){}
''' + '\n'.join(func_src(html, fn) for fn in ['v263EarPermDone', 'v263EarPermSteps', 'v263EarPermFinish', 'v263EarPermRun', 'v263EarPermFlow']) + r'''
var out = {};
out.ok1 = v263EarPermFlow();
out.calls1 = __calls.slice();
v263EarPermFinish();
out.busyAfter = v263EarPermBusy;
v263EarPermLastAt = 0;
__batt = false; __bt = true; __mic = false; __calls.length = 0;
out.ok2 = v263EarPermFlow();
out.calls2 = __calls.slice();
out.flag = __ls['jb263_ear_perm_v1'] === undefined ? null : __ls['jb263_ear_perm_v1'];
JSON.stringify(out);
'''
try:
    qp = json.loads(quickjs.Context().eval(Q_PERM))
except Exception as exc:  # noqa: BLE001
    qp = {}
    print('  quickjs(perm) 오류:', str(exc)[:400])
check('quickjs: 세 권한 중 빠진 것(근처 기기)만 다시 묻는다 · 다음에 배터리·마이크가 빠지면 또 묻는다(첫 빠진 것부터) · 1회 플래그 저장 안 함',
      qp.get('ok1') is True and qp.get('calls1') == ['bt'] and qp.get('ok2') is True and qp.get('flag') is None
      and qp.get('calls2') == ['battery'], str(qp)[:240])

# ======================================================================
print('\n[④ C) 🎨 여행 비서 배경]')
# ======================================================================
check('#v265BgBtn 이 여행 비서 .aihead 안 (제목·💎 Pro·⚙️ 와 함께) · 🎨 · aria-label',
      'id="v265BgBtn"' in cut('<div class="promodal" id="aiModal" hidden>', '<div id="aiContext">', html)
      and 'id="v265BgBtn" title="🎨 여행 비서 배경" aria-label="🎨 여행 비서 배경">🎨</button>' in html)
check('#v265AiBgLayer — #aiModal 안 .procard 앞 · position:fixed · blur 필터 · .on 일 때 표시',
      'id="v265AiBgLayer"' in cut('<div class="promodal" id="aiModal" hidden>', '<div class="procard">', html)
      and '#v265AiBgLayer{position:fixed;inset:-26px;z-index:0;pointer-events:none;display:none;' in html
      and '#v265AiBgLayer.on{display:block}' in html)
check('프리셋 CSS — data-v265bg 7가지(honey·sky·sunset·blossom·forest·ocean·night) 라이트+다크 + prefers-color-scheme',
      all(('#aiModal[data-v265bg="%s"]' % p) in html for p in ['honey', 'sky', 'sunset', 'blossom', 'forest', 'ocean', 'night'])
      and all(('html[data-theme="dark"] #aiModal[data-v265bg="%s"]' % p) in html for p in ['honey', 'sky', 'sunset', 'blossom', 'forest', 'ocean', 'night'])
      and html.count(':root:not([data-theme="light"]) #aiModal[data-v265bg=') >= 7)
bgm = cut('<div class="promodal" id="v265BgModal" hidden>', '<!-- ==== v265 🗣️ AI 영어 통화', html)
check('배경 창 마크업 — 프리셋 #v265BgPresets · 내 사진 #v265BgPickBtn + #v265BgInput(file image) · 흐림 슬라이더(0~20) · ↩ 기본 #v265BgReset',
      'id="v265BgTitle"' in bgm and 'id="v265BgPresets"' in bgm and 'id="v265BgPickBtn"' in bgm
      and 'id="v265BgInput" accept="image/*" hidden' in bgm
      and 'id="v265BgBlur" min="0" max="20" step="1" value="6"' in bgm and 'id="v265BgBlurVal"' in bgm
      and 'id="v265BgReset"' in bgm and 'id="v265BgClearBtn"' in bgm)
check('배경 JS — localStorage jb265_ai_bg_v1 · 기본/preset/photo/blur(0~20)/reset · 사진은 1280px JPEG 로 줄여 저장 · 실패 안내',
      "var V265_LS_BG = 'jb265_ai_bg_v1';" in html and 'function v265BgLoad(' in html and 'function v265BgSave(' in html
      and 'function v265BgApply(' in html and 'function v265BgSetPreset(' in html and 'function v265BgResetAll(' in html
      and 'function v265BgSetBlur(' in html and 'function v265BgPickFile(' in html
      and 'Math.max(0, Math.min(20, v))' in func_src(html, 'v265BgSetBlur')
      and '1280 / w' in func_src(html, 'v265BgPickFile') and "toDataURL('image/jpeg', 0.72)" in func_src(html, 'v265BgPickFile')
      and 'v265BgPhotoBig' in func_src(html, 'v265BgPickFile'))
for k in ['v265BgTitle', 'v265BgLead', 'v265BgPresetDefault', 'v265BgPresetHoney', 'v265BgPresetSky', 'v265BgPresetSunset',
          'v265BgPresetBlossom', 'v265BgPresetForest', 'v265BgPresetOcean', 'v265BgPresetNight', 'v265BgPhoto',
          'v265BgPick', 'v265BgClear', 'v265BgBlur', 'v265BgReset', 'v265BgSaved', 'v265BgResetToast']:
    ok, d = row_langs_ok(k)
    check('i18n %s — 7개 국어 · 비한국어 한글 0' % k, ok, d)

Q_BG = r'''
var window = {};
var __ls = {};
var localStorage = { getItem:function(k){ return __ls[k]===undefined?null:__ls[k]; }, setItem:function(k,v){ __ls[k]=String(v); } };
function v215T(k){ return k; }
function v215Esc(s){ return String(s); }
var __toast = [];
function toast(m){ __toast.push(String(m)); }
function __mkEl(id, extra){ var e = { id:id, hidden:false, innerHTML:'', textContent:'', value:'', style:{}, _attrs:{}, _cls:{},
  classList:{ add:function(c){ e._cls[c]=1; }, remove:function(c){ delete e._cls[c]; }, contains:function(c){ return !!e._cls[c]; } },
  setAttribute:function(k,v){ e._attrs[k]=String(v); }, removeAttribute:function(k){ delete e._attrs[k]; }, getAttribute:function(k){ return e._attrs[k]||null; } };
  if(extra) for(var k in extra) e[k]=extra[k]; return e; }
var __els = { aiModal:__mkEl('aiModal'), v265AiBgLayer:__mkEl('v265AiBgLayer'), v265BgPresets:__mkEl('v265BgPresets'),
  v265BgBlur:__mkEl('v265BgBlur'), v265BgBlurVal:__mkEl('v265BgBlurVal'), v265BgClearBtn:__mkEl('v265BgClearBtn'), v265BgModal:__mkEl('v265BgModal', { hidden:true }) };
function $(id){ return __els[id] || null; }
''' + cut("  var V265_LS_BG = 'jb265_ai_bg_v1';", '  function v265BgLoad(){', html) + '\n'.join(func_src(html, fn) for fn in ['v265BgLoad', 'v265BgSave', 'v265BgApply', 'v265BgPaintPresets', 'v265BgSetPreset', 'v265BgResetAll', 'v265BgSetBlur']) + r'''
var out = {};
v265BgLoad(); out.def = { preset:v265Bg.preset, blur:v265Bg.blur, photo:v265Bg.photo };
v265BgApply(); out.attr0 = __els.aiModal._attrs['data-v265bg'] || ''; out.layer0 = __els.v265AiBgLayer.classList.contains('on');
v265BgSetPreset('sky'); out.attr1 = __els.aiModal._attrs['data-v265bg'] || ''; out.saved1 = JSON.parse(__ls['jb265_ai_bg_v1']).preset;
v265BgSetBlur(99, true); out.blurClamp = v265Bg.blur; out.blurTxt = __els.v265BgBlurVal.textContent;
v265BgSetPreset('photo'); out.photoIgnored = (v265Bg.preset === 'sky');
v265Bg.photo = 'data:image/jpeg;base64,AAAA'; v265BgSetPreset('photo'); v265BgSetBlur(9, true);
out.layer1 = __els.v265AiBgLayer.classList.contains('on'); out.filter1 = __els.v265AiBgLayer.style.filter; out.attr2 = __els.aiModal._attrs['data-v265bg'] || '';
v265BgResetAll(); out.after = { preset:v265Bg.preset, photo:v265Bg.photo, blur:v265Bg.blur, saved:JSON.parse(__ls['jb265_ai_bg_v1']).preset };
out.layer2 = __els.v265AiBgLayer.classList.contains('on'); out.attr3 = __els.aiModal._attrs['data-v265bg'] || '';
__ls['jb265_ai_bg_v1'] = JSON.stringify({ preset:'night', photo:'', blur:33 });
v265BgLoad(); out.loaded = { preset:v265Bg.preset, blur:v265Bg.blur };
JSON.stringify(out);
'''
try:
    qb = json.loads(quickjs.Context().eval(Q_BG))
except Exception as exc:  # noqa: BLE001
    qb = {}
    print('  quickjs(bg) 오류:', str(exc)[:400])
check('quickjs: 기본 배경(attr 없음 · 레이어 꺼짐) → sky 프리셋 설정·저장 → 흐림 99는 20으로 제한',
      qb.get('def', {}).get('preset') == 'default' and qb.get('def', {}).get('blur') == 6 and qb.get('attr0') == '' and qb.get('layer0') is False
      and qb.get('attr1') == 'sky' and qb.get('saved1') == 'sky' and qb.get('blurClamp') == 20 and qb.get('blurTxt') == '20px', str(qb)[:200])
check('quickjs: 사진 없이 photo 프리셋은 무시 · 사진 넣으면 레이어 on + blur(9px) 필터 + data-v265bg 제거 · 기본으로 되돌리기',
      qb.get('photoIgnored') is True and qb.get('layer1') is True and qb.get('filter1') == 'blur(9px)' and qb.get('attr2') == ''
      and qb.get('after', {}).get('preset') == 'default' and qb.get('layer2') is False and qb.get('attr3') == '', str(qb)[:260])
check('quickjs: 저장값 복원 — blur 33 은 6 으로 보정 · preset night 유지', qb.get('loaded', {}).get('preset') == 'night' and qb.get('loaded', {}).get('blur') == 6, str(qb.get('loaded')))

# ======================================================================
print('\n[⑤ D) 📸 여행 사진 자동 일기]')
# ======================================================================
grid = cut('<div id="v265DiaryCell"', '<div id="v245FanOutWrap">', html)
check('비서 격자 새 아이콘 — #v265DiaryCell(order:8) 안 #v265DiaryBtn · 📸 · #v265DiaryLab 「여행 일기」',
      'id="v265DiaryCell" class="v265cell"' in html and 'id="v265DiaryBtn"' in grid and '📸' in grid
      and 'id="v265DiaryLab">여행 일기<' in grid and '#v265DiaryCell{order:8;' in html)
check('책자 화면에서도 — #v256BookTop 안 #v265BookDiaryBtn data-v256-act="diary" · v256BookClick 이 diary → v265DiaryOpen()',
      'id="v265BookDiaryBtn" data-v256-act="diary">📸 여행 일기</button>' in html
      and "if(act === 'diary'){ try{ if(typeof v265DiaryOpen === 'function'){ v256BookClose(); return v265DiaryOpen(); } }catch(eD265){} return false; }" in func_src(html, 'v256BookClick'))
dm = cut('<div class="promodal" id="v265DiaryModal" hidden>', '<!-- ==== v265 🎨 여행 비서 배경', html)
check('일기 창 마크업 — 사진 여러 장 input(multiple · image/*) · 상태/오류 · 카드 뷰(이전/다음·날짜·제목·본문·지도·동선·다시 쓰기·저장) · 저장한 일기',
      'id="v265DiaryInput" accept="image/*" multiple hidden' in dm and 'id="v265DiaryStatus"' in dm and 'id="v265DiaryErr"' in dm
      and all(('id="%s"' % i) in dm for i in ['v265DiaryView', 'v265DiaryPrev', 'v265DiaryInd', 'v265DiaryNext', 'v265DiaryDate', 'v265DiaryDayTitle',
                                                'v265DiaryBody', 'v265DiaryMapBox', 'v265DiaryRoute', 'v265DiaryRegen', 'v265DiarySave', 'v265DiarySaved']))
check('EXIF 파서 — JPEG APP1(Exif) 의 DateTimeOriginal(0x9003) + GPS(_exifGpsIfd 재사용) · 실패해도 null (예외 없음)',
      'function v265ExifRead(' in html and '0x8769' in func_src(html, 'v265ExifRead') and '0x9003' in func_src(html, 'v265ExifRead')
      and '_exifGpsIfd(u8, tiff, len)' in func_src(html, 'v265ExifRead') and 'function v265ParseExifDate(' in html)
check('날짜별 묶기 — v265GroupPhotos(날짜키 오름차순 · 같은 날 시간순) · v265RoutePoints(가까운 지점 합치기 · 최대 7곳)',
      'function v265GroupPhotos(' in html and 'keys.sort();' in func_src(html, 'v265GroupPhotos')
      and 'function v265RoutePoints(' in html and 'pts.length > 7' in func_src(html, 'v265RoutePoints'))
dpr = func_src(html, 'v265DiaryPrompt')
check('Gemini 프롬프트 — 한국어 이름+원어 괄호 「도톤보리(道頓堀)」 예시 · 시간 순 동선 · GPS 없으면 사진 내용/시간으로 추정 · JSON 만',
      '도톤보리(道頓堀)' in dpr and 'in time order' in dpr and 'If GPS is missing' in dpr
      and 'Return ONLY one JSON object' in dpr and '{"title":' in dpr)
check('Gemini 기존 경로(callAiProvider) 사용 · 사진 2x2 접사 시트 썸네일 동봉 · 역지오코딩(Nominatim reverse)',
      'callAiProvider(prompt, ctx.thumb || null, { maxTokens: 1400 })' in html
      and 'function v265ContactSheet(' in html and 'function v265ReverseGeocode(' in html
      and 'nominatim.openstreetmap.org/reverse' in func_src(html, 'v265ReverseGeocode'))
check('저장·재생성 — localStorage jb265_diaries_v1 (최대 20개) · 날짜 카드 넘기기 · 🔄 이 날 다시 쓰기 → v265DiaryGenerateDay → 저장 → 다시 그림',
      "var V265_LS_DIARIES = 'jb265_diaries_v1';" in html and 'function v265DiarySaveNow(' in html
      and 'list || []).slice(0, 20)' in html and 'function v265DiaryStep(' in html and 'function v265DiaryRegen(' in html
      and 'v265DiaryGenerateDay(raw).then' in func_src(html, 'v265DiaryRegen'))
check('EXIF 없음 처리 — 촬영 시각 없으면 파일 수정 시각, 그것도 없으면 오늘 · GPS 없으면 위치 없는 날 안내 · 실패한 날도 카드 유지',
      'Number(f.lastModified)' in html and 'Date.now();      // EXIF 없으면' in html
      and 'v265DiaryNoGps' in func_src(html, 'v265DiaryRender') and 'v265DiaryFail' in func_src(html, 'v265DiaryStart'))
check('지도 — 작은 구글 지도 임베드(ltMapEmbedUrl) + 🗺️ 지도로 보기(구글 지도 링크)',
      'ltMapEmbedUrl(d.lat, d.lon, 14)' in func_src(html, 'v265DiaryRender') and 'google.com/maps/search/?api=1&query=' in func_src(html, 'v265DiaryRender')
      and 'data-v265-maps=' in func_src(html, 'v265DiaryRender'))
for k in ['v265DiaryLab', 'v265DiaryTitle', 'v265DiaryLead', 'v265DiaryPick', 'v265DiaryReading', 'v265DiaryWriting',
          'v265DiaryNoFiles', 'v265DiaryNoTime', 'v265DiaryPrev', 'v265DiaryNext', 'v265DiaryInd', 'v265DiaryRegen',
          'v265DiarySave', 'v265DiarySavedHead', 'v265DiaryEmpty', 'v265DiarySavedToast', 'v265DiaryRegenToast',
          'v265DiaryFail', 'v265DiaryNoPlace', 'v265DiaryDayTitle', 'v265DiaryOpenMaps', 'v265DiaryPhotoCount', 'v265DiaryNoGps']:
    ok, d = row_langs_ok(k)
    check('i18n %s — 7개 국어 · 비한국어 한글 0' % k, ok, d)

SYN = '255,216,255,225,0,186,69,120,105,102,0,0,73,73,42,0,8,0,0,0,2,0,105,135,4,0,1,0,0,0,38,0,0,0,37,136,4,0,1,0,0,0,56,0,0,0,0,0,0,0,1,0,3,144,2,0,20,0,0,0,158,0,0,0,0,0,0,0,4,0,1,0,2,0,2,0,0,0,78,0,0,0,2,0,5,0,3,0,0,0,110,0,0,0,3,0,2,0,2,0,0,0,69,0,0,0,4,0,5,0,3,0,0,0,134,0,0,0,0,0,0,0,34,0,0,0,1,0,0,0,40,0,0,0,1,0,0,0,7,0,0,0,1,0,0,0,135,0,0,0,1,0,0,0,30,0,0,0,1,0,0,0,4,0,0,0,1,0,0,0,50,48,50,55,58,48,51,58,48,50,32,49,52,58,49,48,58,48,48,0,255,218,0,2,255,217'
Q_DIARY = r'''
function v215T(k){ return k; }
function v218ExtractJson(a){ return null; }
var window = {};
''' + '\n'.join(func_src(html, fn) for fn in ['_exifU16', '_exifU32', '_exifGpsIfd', 'v265Pad2', 'v265DateKey', 'v265TimeHM', 'v265ParseExifDate', 'v265ExifStr', 'v265ExifRead', 'v265GroupPhotos', 'v265RoutePoints', 'v265DiaryPrompt']) + r'''
var out = {};
out.dateOk = v265ParseExifDate('2027:03:02 14:10:00') === new Date(2027, 2, 2, 14, 10, 0).getTime();
out.dateBad = v265ParseExifDate('not a date');
var bytes = new Uint8Array([255,216,255,225,0,186,69,120,105,102,0,0,73,73,42,0,8,0,0,0,2,0,105,135,4,0,1,0,0,0,38,0,0,0,37,136,4,0,1,0,0,0,56,0,0,0,0,0,0,0,1,0,3,144,2,0,20,0,0,0,158,0,0,0,0,0,0,0,4,0,1,0,2,0,2,0,0,0,78,0,0,0,2,0,5,0,3,0,0,0,110,0,0,0,3,0,2,0,2,0,0,0,69,0,0,0,4,0,5,0,3,0,0,0,134,0,0,0,0,0,0,0,34,0,0,0,1,0,0,0,40,0,0,0,1,0,0,0,7,0,0,0,1,0,0,0,135,0,0,0,1,0,0,0,30,0,0,0,1,0,0,0,4,0,0,0,1,0,0,0,50,48,50,55,58,48,51,58,48,50,32,49,52,58,49,48,58,48,48,0,255,218,0,2,255,217]);
var ex = v265ExifRead(bytes);
out.lat = ex ? Math.round(ex.lat * 10000) / 10000 : null;
out.lon = ex ? Math.round(ex.lon * 10000) / 10000 : null;
out.timeOk = ex ? (ex.time === new Date(2027, 2, 2, 14, 10, 0).getTime()) : false;
out.nullBad = v265ExifRead(new Uint8Array([1, 2, 3]));
var items = [
  { time:new Date(2027, 2, 2, 9, 0, 0).getTime(), lat:34.6686, lon:135.5011, name:'a' },
  { time:new Date(2027, 2, 2, 14, 10, 0).getTime(), lat:34.6686, lon:135.5011, name:'b' },
  { time:new Date(2027, 2, 2, 19, 0, 0).getTime(), lat:34.7000, lon:135.5100, name:'c' },
  { time:new Date(2027, 2, 4, 8, 30, 0).getTime(), lat:null, lon:null, name:'d' }
];
var g = v265GroupPhotos(items);
out.groups = g.map(function(x){ return x.date; });
out.day1times = g[0].photos.map(function(p){ return v265TimeHM(p.time); });
out.day2count = g[1].photos.length;
var pts = v265RoutePoints(g[0].photos);
out.pts = pts.length;
out.prompt = v265DiaryPrompt(g[1], [], 'Korean');
out.promptHasNoGps = out.prompt.indexOf('GPS: none') >= 0 && out.prompt.indexOf('Day: 2027-03-04') >= 0;
var many = []; for(var i=0;i<20;i++) many.push({ time:1000+i*60000, lat:35 + i * 0.01, lon:135 + i * 0.01 });
out.thinned = v265RoutePoints(many).length;
JSON.stringify(out);
'''.replace('255,216,255,225,0,186,69,120,105,102,0,0,73,73,42,0,8,0,0,0,2,0,105,135,4,0,1,0,0,0,38,0,0,0,37,136,4,0,1,0,0,0,56,0,0,0,0,0,0,0,1,0,3,144,2,0,20,0,0,0,158,0,0,0,0,0,0,0,4,0,1,0,2,0,2,0,0,0,78,0,0,0,2,0,5,0,3,0,0,0,110,0,0,0,3,0,2,0,2,0,0,0,69,0,0,0,4,0,5,0,3,0,0,0,134,0,0,0,0,0,0,0,34,0,0,0,1,0,0,0,40,0,0,0,1,0,0,0,7,0,0,0,1,0,0,0,135,0,0,0,1,0,0,0,30,0,0,0,1,0,0,0,4,0,0,0,1,0,0,0,50,48,50,55,58,48,51,58,48,50,32,49,52,58,49,48,58,48,48,0,255,218,0,2,255,217', SYN)
try:
    qd = json.loads(quickjs.Context().eval(Q_DIARY))
except Exception as exc:  # noqa: BLE001
    qd = {}
    print('  quickjs(diary) 오류:', str(exc)[:400])
check('quickjs EXIF: 합성 JPEG(2027-03-02 14:10 · 34.6686,135.5011) → 시간·위경도 정확히 읽음 · 날짜 문자열 파싱 · 잘못된 입력은 null 안전',
      qd.get('dateOk') is True and qd.get('dateBad') == 0 and qd.get('lat') == 34.6686 and qd.get('lon') == 135.5011
      and qd.get('timeOk') is True and qd.get('nullBad') is None, str(qd)[:200])
check('quickjs: 날짜별 묶기 — 2027-03-02·2027-03-04 두 날 · 그날 사진 시간순(09:00→14:10→19:00) · GPS 없는 날도 묶임',
      qd.get('groups') == ['2027-03-02', '2027-03-04'] and qd.get('day1times') == ['09:00', '14:10', '19:00'] and qd.get('day2count') == 1, str(qd.get('groups')))
check('quickjs: 같은 자리 사진 두 장은 한 지점으로 · GPS 없는 날 프롬프트에 GPS: none + 날짜 · 지점 20개는 7곳으로 솎음',
      qd.get('pts') == 2 and qd.get('promptHasNoGps') is True and qd.get('thinned') == 7, str([qd.get('pts'), qd.get('thinned')]))

# ======================================================================
print('\n[⑥ E) 🗣️ AI 영어 통화 연습]')
# ======================================================================
callcell = cut('<div id="v265CallCell"', '<div id="v245FanOutWrap">', html)
check('비서 격자 새 아이콘 — #v265CallCell(order:9) 안 #v265CallBtn · ✨ 음성 웨이브 오브(v283orbIco) · #v265CallLab 「AI 튜터」 · 💎 PRO 배지(#v265CallPro)',
      'id="v265CallCell" class="v265cell"' in html and 'id="v265CallBtn"' in callcell and 'v283orbIco' in callcell
      and 'id="v265CallLab">AI 튜터<' in callcell and 'id="v265CallPro" aria-hidden="true">💎 PRO</span>' in callcell
      and '#v265CallCell{order:9;' in html)
cm = cut('<div class="promodal" id="v265CallModal" hidden>', '<div class="promodal" id="aiModal" hidden>', html)
check('통화 창 — 전화 느낌(아바타·AI 튜터·타이머·최대 5분 · 자막 · 영어 입력칸 · 📞 끊기 · 교정 카드 · 다시/닫기)',
      all(('id="%s"' % i) in cm for i in ['v265CallAvatar', 'v265CallName', 'v265CallTimer', 'v265CallLimit', 'v265CallSubs', 'v265CallState',
                                          'v265CallInput', 'v265CallSend', 'v265CallEndBtn', 'v265CallResult', 'v265CallResultBody', 'v265CallAgain', 'v265CallDone'])
      and 'id="v265CallName">AI 튜터<' in cm and '💎 PRO' in cm and 'id="v265CallEndBtn"' in cm and '📞' in cm)
check('5분 제한 · 타이머 — V265_CALL_LIMIT_MS = 5 * 60 * 1000 · v265CallTick 이 한도에 닿으면 v265CallFinish(true)',
      'var V265_CALL_LIMIT_MS = 5 * 60 * 1000;' in html and 'v265CallFinish(true)' in func_src(html, 'v265CallTick')
      and 'v265CallTimerText(Math.min(el, V265_CALL_LIMIT_MS))' in func_src(html, 'v265CallTick'))
check('AI가 먼저 연다 — 「Hi! How was your day?」 예시 프롬프트 · 실패해도 같은 인사로 시작 · Gemini 기존 경로(callAiProvider)',
      'Hi! How was your day?' in func_src(html, 'v265CallStartPrompt') and 'Hi! How was your day?' in func_src(html, 'v265CallAiOpen')
      and 'callAiProvider(v265CallStartPrompt(), null, { maxTokens: 600 })' in html)
crp = func_src(html, 'v265CallReplyPrompt')
check('사용자 영어 음성 — SpeechRecognition en-US(Deepgram 우선 경로) · 직접 입력칸도 가능 · TTS 는 영어(en) speakText',
      "r.lang = 'en-US'" in func_src(html, 'v265CallListen') and 'v265CallListen()' in func_src(html, 'v265CallAiOpen')
      and 'v265CallUserSay(text)' in html and 'function v265CallSendInput(' in html
      and 'callAiProvider(v265CallReplyPrompt(text), null, { maxTokens: 600 })' in func_src(html, 'v265CallUserSay')
      and "speakText(line, 'en'" in func_src(html, 'v265CallSpeak') and 'Reply with ONLY one JSON object' in crp)
cfp = func_src(html, 'v265CallFinishPrompt')
cfin = func_src(html, 'v265CallFinish')
check('끝나면 교정 카드 — 오늘 쓴 문장(#v265CallSecSentences) · 어색한 표현(Awkward) · 발음 팁(pronunciation) · 한국어 설명 · JSON',
      'function v265CallFinishPrompt(' in html and 'awkward' in cfp and 'pronunciation' in cfp and 'Korean' in cfp
      and 'v265CallSecSentences' in cfin and 'v265CallSecAwkward' in cfin and 'v265CallSecPron' in cfin
      and 'callAiProvider(v265CallFinishPrompt(), null, { maxTokens: 1600 })' in cfin)
check('끊기 · 다시 · 닫기 — 📞 버튼 → v265CallFinish(false) · 실패해도 문장 목록은 남김 · 실패 시에만 조용히 오류 로그(E1)',
      "v265WireOn('v265CallEndBtn', 'click', function(){ v265CallFinish(false); });" in html
      and "'E1', 'call reply: '" in html and "'E1', 'call correction: '" in html
      and "v265WireOn('v265CallAgain', 'click', function(){ v265CallClose(); setTimeout(v265CallOpen, 120); });" in html
      and 'function v265CallClose(' in html)
for k in ['v265CallLab', 'v265CallTitle', 'v265CallTutor', 'v265CallLimit', 'v265CallConnecting', 'v265CallSpeaking', 'v265CallListening',
          'v265CallThinking', 'v265CallEnd', 'v265CallPlaceholder', 'v265CallSend', 'v265CallResultHead', 'v265CallSecSentences',
          'v265CallSecAwkward', 'v265CallSecPron', 'v265CallAgain', 'v265CallDone', 'v265CallNoSpeech', 'v265CallFail',
          'v265CallTimesUp', 'v265CallNoSR', 'v265CallEnding', 'v265CallAwkNone', 'v265CallPronNone']:
    ok, d = row_langs_ok(k)
    check('i18n %s — 7개 국어 · 비한국어 한글 0' % k, ok, d)

Q_CALL = r'''
''' + '\n'.join(func_src(html, fn) for fn in ['v265Pad2', 'v265CallTimerText', 'v265CallParseEnKo']) + r'''
var out = {};
out.t0 = v265CallTimerText(0); out.t65 = v265CallTimerText(65000); out.tmax = v265CallTimerText(300000);
var p1 = v265CallParseEnKo('{"en":"Hi! How was your day?","ko":"안녕하세요! 오늘 하루는 어땠어요?"}');
out.p1 = p1.en + '|' + p1.ko;
var p2 = v265CallParseEnKo('  Just a plain reply  ');
out.p2 = p2.en;
JSON.stringify(out);
'''
try:
    qc = json.loads(quickjs.Context().eval(Q_CALL))
except Exception as exc:  # noqa: BLE001
    qc = {}
    print('  quickjs(call) 오류:', str(exc)[:300])
check('quickjs: 타이머 00:00 · 01:05 · 05:00 · JSON 응답 {en,ko} 파싱 · 맨 글씨 폴백',
      qc.get('t0') == '00:00' and qc.get('t65') == '01:05' and qc.get('tmax') == '05:00'
      and qc.get('p1') == 'Hi! How was your day?|안녕하세요! 오늘 하루는 어땠어요?' and qc.get('p2') == 'Just a plain reply', str(qc)[:200])

# ======================================================================
print('\n[⑦ F) 🔑 API 키 한 번에 연결]')
# ======================================================================
check('#aiKeySave 버튼 글씨 「확인」 · doLangApply 가 v265KeyCheck 로 칠한다 · step3 안내도 「확인 한 번」',
      '<button type="button" id="aiKeySave">확인</button>' in html and "txt('aiKeySave', 'v265KeyCheck');" in html
      and re.search(r"v265KeyCheck:\{ko:'확인', en:'Check', ja:'確認', zh:'确认', th:'ตรวจสอบ', vi:'Kiểm tra', es:'Comprobar'\}", html) is not None
      and "ai238Step3:{ko:'복사한 키를 아래 칸에 붙여넣고 [확인] 한 번이면 끝나요'" in html)
ok_clip, d_clip = row_langs_ok('v265ClipFilled')
check('i18n v265ClipFilled — 7개 국어 · 비한국어 한글 0', ok_clip, d_clip)
check('붙여넣기 → 자동 입력 · 클립보드 자동 읽기(Native.readClipboard / navigator.clipboard.readText) → 키만 추출해 입력 · 안내 상태',
      "ki.addEventListener('paste'" in html and 'function v265KeyExtract(' in html and 'function v265KeyFill(' in html
      and 'function v265KeyClipboardApply(' in html and 'AND.readClipboard' in func_src(html, 'v265KeyClipboardApply')
      and 'navigator.clipboard.readText()' in func_src(html, 'v265KeyClipboardApply')
      and 'AIza[0-9A-Za-z_\\-]{20,}' in func_src(html, 'v265KeyExtract'))
check('클립보드 자동 읽기 시점 — AI 연결 열 때(firstApi) · 🔑 카드 누를 때 · 앱으로 돌아올 때(focus · visibilitychange)',
      'v265KeyClipboardApply(true)' in func_src(html, 'v265FirstApi') and "v265WireOn('ai238CardKey', 'click'" in html
      and "window.addEventListener('focus'" in html and "document.addEventListener('visibilitychange'" in html)
check('「확인」 한 번으로 저장 → 연결 확인 → 자동 닫기 · 키 모드에서는 별도 「이 설정으로 시작하기」(#aiSettingsDoneBtn) 숨김',
      'aiCheckConnection();' in html and "aiConnectBoxInModal()){ aiConnectClose(false); return; }" in html
      and "var doneBtn = gid('aiSettingsDoneBtn'); if(doneBtn) doneBtn.hidden = (ai238Mode === 'key');" in html)

Q_KEY = r'''
var __els = { aiKeyInput:{ value:'' }, aiConnStatus:{ hidden:true, textContent:'' } };
function $(id){ return __els[id] || null; }
function v215T(k){ return k; }
function aiSetConnStatus(t, kind){ __els.aiConnStatus.hidden = false; __els.aiConnStatus.textContent = t + ':' + kind; }
var AND = { readClipboard:function(){ return __clip; } };
var __clip = '';
var __toast = [];
function toast(m){ __toast.push(String(m)); }
''' + '\n'.join(func_src(html, fn) for fn in ['v265KeyExtract', 'v265KeyFill', 'v265KeyClipboardApply']) + r'''
var out = {};
out.ex1 = v265KeyExtract('여기에 붙여넣기: AIzaSyAbCdEfGhIjKlMnOpQrStUvWxYz12345 그리고 설명');
out.ex2 = v265KeyExtract('그냥 문장입니다 AIza 짧음');
out.ex3 = v265KeyExtract('abcdefghijklmnopqrstuvwxyz0123456789abcd');
out.fill1 = v265KeyFill('AIzaSyAbCdEfGhIjKlMnOpQrStUvWxYz12345');
out.val1 = __els.aiKeyInput.value; out.status1 = __els.aiConnStatus.textContent;
out.fill2 = v265KeyFill('AIzaSyAbCdEfGhIjKlMnOpQrStUvWxYz12345');
__clip = '   AIzaSyZZZZZZZZZZZZZZZZZZZZZZZZZZZZ99999  ';
__els.aiKeyInput.value = '';
out.clip = v265KeyClipboardApply(true); out.val2 = __els.aiKeyInput.value;
JSON.stringify(out);
'''
try:
    qk = json.loads(quickjs.Context().eval(Q_KEY))
except Exception as exc:  # noqa: BLE001
    qk = {}
    print('  quickjs(key) 오류:', str(exc)[:300])
check('quickjs: 붙여넣은 글에서 키(AIza…)만 추출 · 28자 이상 토큰 추출 · 짧은/일반 글은 안 뺏음',
      qk.get('ex1') == 'AIzaSyAbCdEfGhIjKlMnOpQrStUvWxYz12345' and qk.get('ex2') == '' and qk.get('ex3') == 'abcdefghijklmnopqrstuvwxyz0123456789abcd', str(qk)[:200])
check('quickjs: 키 자동 입력 + 클립보드 자동 읽기 · 같은 키는 다시 안 넣음',
      qk.get('fill1') is True and qk.get('val1') == 'AIzaSyAbCdEfGhIjKlMnOpQrStUvWxYz12345' and 'v265ClipFilled:ok' in (qk.get('status1') or '')
      and qk.get('fill2') is False and qk.get('clip') is True and qk.get('val2') == 'AIzaSyZZZZZZZZZZZZZZZZZZZZZZZZZZZZ99999', str(qk)[:220])

# ======================================================================
print('\n[⑧ G) 🐞 오류 코드 자동 로그 — 조용히 · 심각한 것만 · 코드별 24시간 1회]')
# ======================================================================
esrc = func_src(html, 'jb265ErrSend')
check('엔드포인트 · 헤더 · 본문 필드(code,message,version,versionCode,device,trace,ts) · 응답 무시(재시도 없음)',
      "var V265_ERRLOG_URL = 'https://june-bee-ai.junseongwon544.workers.dev/errlog';" in html
      and "headers:(typeof jb283WorkerHeaders === 'function' ? jb283WorkerHeaders(V265_ERRLOG_URL, { 'Content-Type':'application/json' }) : { 'Content-Type':'application/json' })" in esrc
      and "var payload = { code: code, message: v265ErrClean(message || ''), version: V265_VERSION, versionCode: V265_VERSION_CODE," in esrc
      and 'device: v265ErrDevice(), trace: v265ErrClean(trace != null ? trace : v265ErrTrace()), ts: now };' in esrc
      and "fetch(V265_ERRLOG_URL, { method:'POST', headers:(typeof jb283WorkerHeaders === 'function' ? jb283WorkerHeaders(V265_ERRLOG_URL, { 'Content-Type':'application/json' }) : { 'Content-Type':'application/json' }), body: body }).then(function(){}, function(){});" in esrc
      and 'aiPostFetch' not in esrc and 'setTimeout' not in esrc and 'XMLHttpRequest' not in esrc)
check('코드별 24시간 1회 throttle — V265_ERR_THROTTLE_MS = 24 * 60 * 60 * 1000 · v265ErrLast[code] 검사 후 기록',
      'var V265_ERR_THROTTLE_MS = 24 * 60 * 60 * 1000;' in html and 'if(v265ErrLast[code] && (now - v265ErrLast[code]) < V265_ERR_THROTTLE_MS) return false;' in esrc)
check('개인정보 제거 — AIza 키 · key= 값 · 전화번호 숫자 마스킹 · 이메일 · 긴 토큰 제거 (v265ErrClean)',
      'function v265ErrClean(' in html and "s.replace(/AIza[0-9A-Za-z_\\-]{8,}/g, '***')" in func_src(html, 'v265ErrClean')
      and "s.replace(/([?&]key=)[^&\\s]+/gi, '$1***')" in func_src(html, 'v265ErrClean')
      and "s.replace(/[A-Za-z0-9._%+\\-]+@[A-Za-z0-9.\\-]+\\.[A-Za-z]{2,}/g, '***@***')" in func_src(html, 'v265ErrClean'))
hook_checks = [
    ("S0", "jb265ErrSend('S0', 'bluetooth connect permission missing')"),
    ("S1", "jb265ErrSend('S1', 'sco route fail')"),
    ("S2", "jb265ErrSend('S2', 'ear mic fallback')"),
    ("S3", "jb265ErrSend('S3', 'ear mic blocked')"),
    ("ear→S1/S4/DG1/SR1", "jb265ErrSend(__e265, 'ear error: ' + __ec)"),
    ("G1 Gemini", "jb265ErrSend('G1'"),
    ("T1/T2 번역", "jb265ErrSend('T1'"),
    ("T2", "jb265ErrSend('T2'"),
    ("B1 책자 사진 hero", "jb265ErrSend(\\'B1\\',\\'hero_photo_fail\\')"),
    ("B1 책자 사진 thumb", "jb265ErrSend(\\'B1\\',\\'thumb_photo_fail\\')"),
    ("D1 일기", "jb265ErrSend('D1'"),
    ("E1 통화", "jb265ErrSend('E1'"),
    ("CR1 크래시", "window.jb265ErrSend('CR1'"),
    ("E12/E13", "jb265ErrSend(ecBridge"),
    ("E14~E17", "jb265ErrSend(code, 'yt sentence fail')"),
]
missing_hooks = [n for n, s in hook_checks if s not in html]
check('심각한 오류에만 hook — S0/S1/S2/S3 · Deepgram/받아쓰기(DG1·SR1) · Gemini(G1) · 번역(T1/T2) · 책자 사진(B1) · 일기(D1) · 통화(E1) · 앱 크래시(CR1) · 유튜브(E12~E17)',
      not missing_hooks, 'missing=' + str(missing_hooks))
check('가벼운 실패는 자동 전송하지 않음 — 위치 없음(지오/지도 실패) 등에는 jb265ErrSend 없음 · 기존 ✉️ 오류 로그 보내기 버튼 그대로',
      html.count('jb265ErrSend') >= 14 and 'jb265ErrSend' not in func_src(html, 'v218GeoFail')
      and 'jb265ErrSend' not in func_src(html, 'v218OsmSearch') and 'id="v256ErrMailBtn"' in html
      and 'function v256ErrMailSend(' in html)

Q_ERR = r'''
var window = {};
window.__jbErrors = ['TypeError: x is undefined@123', 'AIzaSySecretKeyValue01234567890'];
var navigator = { userAgent:'Mozilla/5.0 (Linux; Android 14; SM-G991N Build/UP1A) AppleWebKit/537.36' };
var __fetches = [];
var fetch = function(url, opt){ __fetches.push({ url:url, opt:opt }); return { then:function(){ return { then:function(){} }; } }; };
var __now = 1766190000000;
Date.now = function(){ return __now; };
var V265_VERSION = '1.0.' + '150', V265_VERSION_CODE = 350;
''' + cut('  var V265_ERRLOG_URL = ', '  function v265ErrClean(', html) + '\n' + '\n'.join(func_src(html, fn) for fn in ['v265ErrClean', 'v265ErrDevice', 'v265ErrTrace', 'jb265ErrSend']) + r'''
var out = {};
out.send1 = jb265ErrSend('S1', 'sco route fail key=AIzaSySecretKeyValue01234567890 phone 010-6632-9978 mail me@test.com');
out.n1 = __fetches.length;
out.send2 = jb265ErrSend('S1', 'again');
out.n2 = __fetches.length;
out.send3 = jb265ErrSend('G1', 'gemini fail');
out.n3 = __fetches.length;
__now += 24 * 60 * 60 * 1000 - 1000;
out.send4 = jb265ErrSend('S1', 'still within 24h');
out.n4 = __fetches.length;
__now += 2000;
out.send5 = jb265ErrSend('S1', 'next day');
out.n5 = __fetches.length;
var f0 = __fetches[0] || {};
var body = null; try{ body = JSON.parse(f0.opt && f0.opt.body); }catch(e){}
out.url = f0.url; out.method = f0.opt && f0.opt.method; out.ct = f0.opt && f0.opt.headers && f0.opt.headers['Content-Type'];
out.fields = body ? Object.keys(body).sort() : [];
out.code = body && body.code; out.version = body && body.version; out.vcode = body && body.versionCode;
out.msg = body && body.message; out.device = body && body.device; out.ts = body && body.ts;
JSON.stringify(out);
'''
try:
    qe = json.loads(quickjs.Context().eval(Q_ERR))
except Exception as exc:  # noqa: BLE001
    qe = {}
    print('  quickjs(errlog) 오류:', str(exc)[:500])
check('quickjs: 첫 오류 전송 — URL/HEADER/POST · 본문 필드 · version 1.0.150 · versionCode 350 · device SM-G991N · ts · 키/전화번호/메일 마스킹',
      qe.get('send1') is True and qe.get('n1') == 1 and qe.get('url') == 'https://june-bee-ai.junseongwon544.workers.dev/errlog'
      and qe.get('method') == 'POST' and qe.get('ct') == 'application/json'
      and qe.get('fields') == ['code', 'device', 'message', 'trace', 'ts', 'version', 'versionCode']
      and qe.get('code') == 'S1' and qe.get('version') == '1.0.150' and qe.get('vcode') == 346
      and 'SM-G991N' in (qe.get('device') or '') and qe.get('ts') == 1766190000000
      and 'AIza' not in (qe.get('msg') or '') and '010-6632' not in (qe.get('msg') or '') and 'me@test.com' not in (qe.get('msg') or ''), str(qe)[:300])
check('quickjs: 같은 코드는 24시간 안 다시 안 보냄 · 다른 코드는 보냄 · 24시간 지나면 같은 코드도 다시 1회 보냄',
      qe.get('send2') is False and qe.get('n2') == 1 and qe.get('send3') is True and qe.get('n3') == 2
      and qe.get('send4') is False and qe.get('n4') == 2 and qe.get('send5') is True and qe.get('n5') == 3, str([qe.get('n1'), qe.get('n2'), qe.get('n3'), qe.get('n4'), qe.get('n5')]))

# ======================================================================
print('\n' + '=' * 74)
if fails:
    print('v265 실패 %d / %d' % (len(fails), checks[0]))
    for x in fails:
        print('  -', x)
    sys.exit(1)
print('v265 %d개 검사 전부 통과 ✅' % checks[0])
