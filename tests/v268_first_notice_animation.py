# -*- coding: utf-8 -*-
"""v268 검사 — 첫 설치 안내: 위에서 🔔 알림이 내려와 내용이 열리는 애니메이션 · 위치 조금 위로 · ✕ 로만 닫기

준 2026-12-20 16:27~16:31:
  · "api알림이 너무 쉽게 닫혀버리네 변경해야겠다 ㅠ 애니메이션으로 위에서 알림 아이콘이 내려와서 내용이 열리게..ppt처럼
     위치를 중간보다 조금 위쪽으로 이동 시켜야할것 같아"
  · "Api 연결 알림은 좌우넘겨 닫기 말고 x로 닫을 수 있게 하자"

  python3 tests/v268_first_notice_animation.py
"""
import os
import re
import sys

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


def cut(a, b, src=None):
    src = html if src is None else src
    i = src.find(a)
    if i < 0:
        return ''
    j = src.find(b, i + len(a))
    return src[i:j] if j >= 0 else src[i:]


print('[① 버전 · 공지]')
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 355 · versionName 1.0.155', vc is not None and int(vc.group(1)) == 355 and vn is not None and vn.group(1) == '1.0.155')
cards = re.findall(r'✨ June bee v268 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v268 공지 7개 국어 · 비한국어 한글 0건 · 한국어에 내려와/위/✕ 안내',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)]
      and all(k in cards[0] for k in ['내려와', '위 ✕', '3시간']), str(len(cards)))
check('v269 공지가 각 언어 맨 위 (그 아래 v268 카드)', html.count('✨ June bee v270 ') == 7 and html.count('✨ June bee v268 ') == 7
      and html.find('✨ June bee v270 ') < html.find('✨ June bee v268 ') < html.find('✨ June bee v267 ')
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v355 " % lg) in html for lg in LANGS))

print('\n[② 구조 — 윗줄에 🔔 아이콘 + ✕ · 아래 #v265FirstBody 안에 박스와 API 버튼]')
first = cut('id="v265First" role="dialog"', '<!-- ==== v152', html)
check('#v265FirstTop 안에 #v265FirstIcon(🔔) 과 #v265FirstCloseBtn(✕) · #v265FirstBody 안에 #v265FirstBox · v283 [취소]/[확인] 버튼',
      'id="v265FirstTop"' in first and 'id="v265FirstIcon" aria-hidden="true">🔔</span>' in first
      and 'id="v265FirstCloseBtn" aria-label="닫기" title="닫기">✕</button>' in first
      and 'id="v265FirstBody"' in first
      and first.find('id="v265FirstTop"') < first.find('id="v265FirstBody"')
      and first.find('id="v265FirstBody"') < first.find('id="v265FirstBox"') < first.find('id="v283FirstCancel"') < first.find('id="v283FirstOk"')
      and '✕ 닫기</button>' not in first)

print('\n[③ 애니메이션 — 위에서 내려와 내용이 열린다 (PPT처럼) · 위치는 중간보다 조금 위]')
check('위치 — #v265First 는 align-items:flex-start · padding:13vh (중간보다 위)',
      'align-items:flex-start' in cut('#v265First{', '}', html) and 'padding:13vh 18px' in cut('#v265First{', '}', html))
card = cut('#v265FirstCard{', '}', html)
check('카드 등장 — animation:v266Drop .5s … both · @keyframes v266Drop 0% translateY(-58vh) → 100% 0',
      'animation:v266Drop .5s' in card and '@keyframes v266Drop' in html
      and 'translateY(-58vh)' in cut('@keyframes v266Drop', '}', html))
icon = cut('#v265FirstIcon{', '}', html)
check('🔔 아이콘 — 44px 원 · animation:v266Bell (살짝 흔들리며 내려옴)',
      'width:44px;height:44px' in icon and 'animation:v266Bell' in icon and '@keyframes v266Bell' in html and 'rotate(' in cut('@keyframes v266Bell', '}', html))
body = cut('#v265FirstBody{', '}', html)
check('내용 열림 — #v265FirstBody overflow:hidden · animation:v266Open .5s ease-out .28s both (아이콘 다음에 열린다) · max-height 0→600px',
      'overflow:hidden' in body and 'animation:v266Open .5s ease-out .28s both' in body
      and re.search(r'@keyframes v266Open\{0%\{max-height:0[^}]*\}100%\{max-height:600px', html) is not None)
check('prefers-reduced-motion — 애니메이션 끔 (#v265FirstCard · #v265FirstIcon · #v265FirstBody)',
      '@media (prefers-reduced-motion:reduce){#v265FirstCard,#v265FirstIcon,#v265FirstBody{animation:none}}' in html)

print('\n[④ 닫기는 ✕ 로만 — 스와이프 닫기 제거]')
check('v266FirstSwipe 제거 · 안내 쪽 touchmove 리스너 없음 · v265FirstClose 는 v265FirstMark+v265FirstHide+aiOnboardMarked 그대로',
      'v266FirstSwipe' not in html and 'touchmove' not in cut('function v265FirstClose', 'F) 🔑 API 키 한 번에 연결', html)
      and 'v265FirstMark(); v265FirstHide();' in cut('function v265FirstClose', 'function ', html))

if os.path.exists(ASSETS):
    check('index.html == android/app/src/main/assets/index.html 바이트 일치', open(ASSETS, 'rb').read() == open(path, 'rb').read())

print('\n[⑤ 표시 일정 — 첫째 날 1번 · 둘째 날 2번 · 셋째 날부터 3시간마다]')
import json as _json
import quickjs as _quickjs


def _func_src(src, name):
    i = src.find('\n  function ' + name + '(')
    if i < 0:
        return ''
    j = src.find('\n  function ', i + 5)
    k = src.find('\n  /*', i + 5)
    end = min(x for x in [j, k, len(src)] if x > 0)
    return src[i:end]


_Q = r"""
var __ls = {};
var localStorage = { getItem:function(k){ return __ls[k]===undefined?null:__ls[k]; }, setItem:function(k,v){ __ls[k]=String(v); } };
var V268_NOTICE_KEY = 'jb268_notice_sched_v1';
var V268_NOTICE_GAP = 3 * 60 * 60 * 1000;
""" + '\n'.join(_func_src(html, fn) for fn in ['v268NoticeToday', 'v268NoticeDayNo', 'v268NoticeLoad', 'v268NoticeSave', 'v268NoticeDue', 'v265FirstMark']) + r"""
function T(y,m,d,h,mi){ return new Date(y, m-1, d, h, mi, 0, 0).getTime(); }
var out = {};
out.d1_0 = v268NoticeDue(T(2026,12,20,10,0)).due;
v265FirstMark(T(2026,12,20,10,0));
out.d1_1 = v268NoticeDue(T(2026,12,20,12,0)).due;
out.d1_2 = v268NoticeDue(T(2026,12,20,23,0)).due;
var d2 = v268NoticeDue(T(2026,12,21,9,0)); out.d2_0 = d2.due; out.d2_dayNo = d2.dayNo;
v265FirstMark(T(2026,12,21,9,0));
out.d2_1 = v268NoticeDue(T(2026,12,21,10,30)).due;
out.d2_2 = v268NoticeDue(T(2026,12,21,12,0)).due;
v265FirstMark(T(2026,12,21,12,0));
out.d2_3 = v268NoticeDue(T(2026,12,21,15,0)).due;
var d3 = v268NoticeDue(T(2026,12,22,8,0)); out.d3_0 = d3.due; out.d3_dayNo = d3.dayNo;
v265FirstMark(T(2026,12,22,8,0));
out.d3_1 = v268NoticeDue(T(2026,12,22,10,59)).due;
out.d3_2 = v268NoticeDue(T(2026,12,22,11,0)).due;
v265FirstMark(T(2026,12,22,11,0));
out.d3_3 = v268NoticeDue(T(2026,12,22,14,0)).due;
out.d3_n = JSON.parse(__ls[V268_NOTICE_KEY]).n;
out.dayNo_ny = v268NoticeDayNo('2026-12-31','2027-01-01');
out.today = v268NoticeToday(T(2026,12,20,10,0));
out.state = JSON.parse(__ls[V268_NOTICE_KEY]);
JSON.stringify(out);
"""
try:
    q = _json.loads(_quickjs.Context().eval(_Q))
except Exception as exc:  # noqa: BLE001
    q = {}
    print('  quickjs(sched) 오류:', str(exc)[:300])
check('첫째 날 — 처음엔 due · 한 번 닫으면 그날은 다시 안 뜬다 (하루 1번)',
      q.get('d1_0') is True and q.get('d1_1') is False and q.get('d1_2') is False, str(q.get('d1_0')) + ' ' + str(q.get('d1_1')) + ' ' + str(q.get('d1_2')))
check('둘째 날 — dayNo 2 · 하루 2번 (닫고 1.5시간 뒤엔 안 뜨고, 3시간 지나면 뜨고, 두 번째 뒤엔 그날 그만)',
      q.get('d2_dayNo') == 2 and q.get('d2_0') is True and q.get('d2_1') is False and q.get('d2_2') is True and q.get('d2_3') is False)
check('셋째 날부터 — dayNo 3 · 3시간마다 (2시간 59분 뒤 false · 꼭 3시간 뒤 true · 다음 3시간 뒤 true)',
      q.get('d3_dayNo') == 3 and q.get('d3_0') is True and q.get('d3_1') is False and q.get('d3_2') is True and q.get('d3_3') is True and q.get('d3_n') == 2)
check('날짜 계산 — 연도 넘김(12-31 → 01-01)도 dayNo 2 · 오늘 문자열 YYYY-MM-DD · 상태는 jb268_notice_sched_v1 에 JSON 으로',
      q.get('dayNo_ny') == 2 and q.get('today') == '2026-12-20' and isinstance(q.get('state'), dict) and 'first' in q.get('state', {}))
check('상수 — V268_NOTICE_KEY jb268_notice_sched_v1 · V268_NOTICE_GAP 3*60*60*1000 · v265FirstPending 은 v268NoticeDue(now).due · v265FirstMark 가 n++/last 기록',
      "var V268_NOTICE_KEY = 'jb268_notice_sched_v1';" in html and 'var V268_NOTICE_GAP = 3 * 60 * 60 * 1000;' in html
      and 'function v265FirstPending(now){ return v268NoticeDue(now).due; }' in html
      and 'st.n = (st.n || 0) + 1; st.last = now;' in html)

print('\n' + '=' * 74)
if fails:
    print('v268 실패 %d / %d' % (len(fails), checks[0]))
    for x in fails:
        print('  -', x)
    sys.exit(1)
print('v268 %d개 검사 전부 통과 ✅' % checks[0])
