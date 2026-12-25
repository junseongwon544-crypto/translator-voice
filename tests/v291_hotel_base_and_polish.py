# -*- coding: utf-8 -*-
"""v291 검사 — June bee v291 (1.0.91) 🧳 오늘의 숙소 기준 전역 확장 · 엣지 알약 탭 · 숙소 OCR · 퀵 메뉴/배터리/키 UX

  원준성 님 2026-12-21 요청 (v291)
   ① ⚙️ 퀵 메뉴 pointerup 탭 직후 click 이 아래 화면을 뚫는 click-through 차단 (380ms 전역 click 방패)
   ② 🎧 핸즈프리 ON — 배터리 제한 없음 안내창 먼저 → [확인] 배터리 최적화 설정 이동 ([취소]는 닫기만 · 제한 없음이면 안내창 없이 ON)
   ③ 🧳 비서 모드 ON — 여행 비서 ↔ 커뮤니티 ↔ 번역기 일직선 스와이프(양 끝 차단) · #swipeHintLeft 탭 전용 + 왼쪽→오른쪽 스와이프는 커뮤니티
   ④ 🌏 세 화면 엣지 슬라이드 탭 #v283CommTab 스타일 둥근 알약 통일 (커뮤니티 🧳 비서 · 🎙️ 번역기 · 번역기 🌏 커뮤니티, 번역기 비서 탭 숨김)
   ⑤ 📋 AI 키 붙여넣기 AND.readClipboard 1순위 · 빈 클립보드/키 아님 안내 · 입력칸 전체 너비 아래 [📋 붙여넣기] [확인] 반반 · ⚙️ 설정 맨 위 표시 · aiSetupHint 위치 중립
   ⑥ 📷 숙소 사진 최대 3장 함께 OCR 병합(checkout 포함) · 1600px/0.82 압축 · callAiProvider timeoutMs AbortController(90% 무한 대기 해결)
   ⑦ 🏨 같은 일차 숙소 덮어쓰기(수정) · 날짜 있는 카드 먼저 정렬
   ⑧ ✈️ 오늘의 숙소 — 📌 핀 최우선 · 항공권 도착일/시간 기준(새벽 00:00~05:59 포함) 1일차 · 낮 12:00 정오 전환 · 체크인 날짜 있으면 그 날짜 기준
   ⑨ 🏨 오늘의 숙소 기준 앱 전역 조회 (+steering 추가: 택배·도슨트·코스·추천 숙소 TOP5·내 취향 스팟·약국·전압·환율) · 📍 내 현재 위치 토글
   + v291 공지 7개 국어 · 문법 · assets SHA-256 일치

  python3 tests/v291_hotel_base_and_polish.py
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
raw_html = open(path, encoding='utf-8').read()
html = raw_html
try:
    import v290_testlib as _v290tl
    html = _v290tl.inline_modules(html)
except Exception:
    pass

ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
GRADLE_TXT = open(os.path.join(ROOT, 'android', 'app', 'build.gradle.kts'), encoding='utf-8').read()
LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uac00-\ud7af]')
MODULES = ['v160-i18n.js', 'jb215-i18n.js', 'notices.js', 'jb215-data.js', 'help.js', 'tips.js',
           'v234-drawer.js', 'v281-hub.js', 'v238-v279.js']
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
    indent = 2
    if i < 0:
        i = src.find('\n    function ' + name + '(')
        indent = 4
    if i < 0:
        return ''
    j = src.find('\n' + ' ' * indent + 'function ', i + 5)
    k = src.find('\n' + ' ' * indent + '(function ', i + 5)
    ends = [x for x in [j, k, len(src)] if x > 0]
    return src[i:min(ends)]


def mod(name):
    fp = os.path.join(ROOT, 'modules', name)
    return open(fp, encoding='utf-8').read() if os.path.exists(fp) else ''


def sha(fp):
    return hashlib.sha256(open(fp, 'rb').read()).hexdigest()


def var_line(name):
    m = re.search(r'\n  var ' + re.escape(name) + r'\s*=.*?;\n', html, re.S)
    return m.group(0) if m else ''


print('[① 버전 292 / 1.0.157 · v291 공지 7개 국어 · 문법 · assets SHA-256]')
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 357 · versionName 1.0.157',
      vc is not None and int(vc.group(1)) == 357 and vn is not None and vn.group(1) == '1.0.157')
check('1.0.157 정확히 9군데(푸터 2 + appVersion 7) · 1.0.91 잔존 0 · 폴백/상수 292',
      html.count('1.0.157') == 9 and html.count('1.0.91') == 0
      and "ver = '1.0.' + '157'" in html
      and "var V265_VERSION = '1.0.' + '157', V265_VERSION_CODE = 357;" in html
      and "June bee Version 1.0.157" in html, str(html.count('1.0.157')))
cards = re.findall(r'✨ June bee v291 [^<]*</b><span class="ntx">([^<]*)</span>', html)
ko_need = ['퀵 메뉴', '배터리 제한 없음', '일직선', '알약 탭', '붙여넣기', '정오', '오늘의 숙소 기준', '3장', '90%']
missing = [k for k in ko_need if not cards or k not in cards[0]]
check('v291 공지 7개 국어 · 비한국어 한글 0건 · 한국어에 핵심어 모두',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)] and not missing,
      str(len(cards)) + ' missing=' + str(missing[:4]))
check('v291 카드가 각 언어 noticeBody 안에 유지 (v292 아래 · v290·v289·v288 위)',
      all(("✨ June bee v291 " in html) for lg in LANGS)
      and html.find('✨ June bee v297 ') < html.find('✨ June bee v296 ') < html.find('✨ June bee v295 ') < html.find('✨ June bee v292 ') < html.find('✨ June bee v291 ') < html.find('✨ June bee v290 ') < html.find('✨ June bee v289 ') < html.find('✨ June bee v288 '))
blocks = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js, err_js = True, ''
for b in blocks:
    try:
        esprima.parseScript(b)
    except Exception as exc:  # noqa: BLE001
        ok_js = False; err_js = str(exc)[:120]; break
mods_ok = True
for mf in MODULES:
    try:
        esprima.parseScript(mod(mf))
    except Exception as exc:  # noqa: BLE001
        mods_ok = False; err_js = mf + ': ' + str(exc)[:100]
check('esprima — index.html 인라인 스크립트 + modules/*.js 9개 문법 통과', ok_js and mods_ok, err_js)
same = (sha(os.path.join(ROOT, 'index.html')) == sha(os.path.join(ASSETS, 'index.html')))
for mf in MODULES:
    same = same and os.path.exists(os.path.join(ASSETS, 'modules', mf)) and sha(os.path.join(ROOT, 'modules', mf)) == sha(os.path.join(ASSETS, 'modules', mf))
check('index.html · modules/*.js 9개 root == android assets SHA-256 일치', same, sha(os.path.join(ROOT, 'index.html'))[:12])

# ======================================================================
print('\n[② ① 퀵 메뉴 click-through 차단 · ② 핸드프리 배터리 안내창]')
# ======================================================================
tapup = cut('    function v215TapUp(ev){', '    try{\n      if(typeof window', html)
wire_fan = cut("on('v215FanItems', 'click', function(ev){", '});', html)
check('① v215TapUp — preventDefault + stopPropagation + v291ArmClickShield(380) · 팬 click 핸들러도 방패 무장',
      'ev.preventDefault' in tapup and 'ev.stopPropagation' in tapup and 'v291ArmClickShield(380)' in tapup
      and 'v291ArmClickShield(380)' in wire_fan and 'ev.preventDefault' in wire_fan)
shield_blk = cut('  var v291ClickShieldUntil = 0;', '}catch(eSh291){}', html) + '}catch(eSh291){}'
check('① 전역 click 캡처 방패 — window.addEventListener(\'click\', …, true) · 380ms 동안 preventDefault/stopPropagation/stopImmediatePropagation',
      'window.addEventListener(\'click\'' in shield_blk and '}, true)' in shield_blk
      and 'ev.preventDefault()' in shield_blk and 'ev.stopPropagation()' in shield_blk and 'ev.stopImmediatePropagation()' in shield_blk
      and 'Number(ms) || 380' in shield_blk)
try:
    ctx = quickjs.Context()
    ctx.eval("var __now = 1000000; var Date = { now:function(){ return __now; } }; var __cap = null; var window = { addEventListener:function(ev, fn, cap){ if(ev === 'click' && cap === true) __cap = fn; } };\n" + shield_blk + r'''
var out = {};
out.idle = v291ClickShieldActive();
v291ArmClickShield(380);
out.on = v291ClickShieldActive();
var p1 = 0, s1 = 0, i1 = 0;
__cap({ preventDefault:function(){ p1++; }, stopPropagation:function(){ s1++; }, stopImmediatePropagation:function(){ i1++; } });
out.blocked = [p1, s1, i1];
__now += 400;
out.off = v291ClickShieldActive();
var p2 = 0;
__cap({ preventDefault:function(){ p2++; }, stopPropagation:function(){}, stopImmediatePropagation:function(){} });
out.after = p2;
JSON.stringify(out);
''')
    q = json.loads(ctx.eval('JSON.stringify(out)'))
except Exception as exc:  # noqa: BLE001
    print('  quickjs(shield) 오류:', str(exc)[:200]); q = {}
check('quickjs: 방패 — 무장 전엔 통과 · 380ms 안쪽 click 차단(preventDefault+stopPropagation+stopImmediatePropagation) · 지나면 다시 통과',
      q.get('idle') is False and q.get('on') is True and q.get('blocked') == [1, 1, 1] and q.get('off') is False and q.get('after') == 0, str(q))

batt_html = cut('<!-- ==== v291 🔋 핸즈프리 ON', '<!-- ==== v132 swipe hints markup', html)
check('② 배터리 안내창 마크업 #v291BattNotice — 제목·본문·[취소] #v291BattCancel · [확인] #v291BattOk · role=dialog',
      all(x in batt_html for x in ['id="v291BattNotice"', 'role="dialog"', 'id="v291BattNoticeTitle"', 'id="v291BattNoticeMsg"',
                                    'id="v291BattCancel"', 'id="v291BattOk"']))
check('② v221EarToggle — 배터리 제한 없음 미설정이면 바로 켜지 않고 v291BattNoticeShow 먼저 · v291BattNoticeNeed는 isIgnoringBatteryOptimizations 확인',
      'v291BattNoticeNeed()' in func_src(html, 'v221EarToggle') and 'v291BattNoticeShow()' in func_src(html, 'v221EarToggle')
      and 'AND.isIgnoringBatteryOptimizations' in func_src(html, 'v291BattNoticeNeed'))
check('② [확인] → 설정창(v291OpenBatterySettings: requestBatteryExemption → openBatteryOptimizationSettings → v243OpenBattery) + v291BattPromptHandled + v221EarStart 이어서',
      'v291OpenBatterySettings()' in func_src(html, 'v291BattNoticeConfirm')
      and 'v291BattPromptHandled = true' in func_src(html, 'v291BattNoticeConfirm')
      and 'v221EarStart()' in func_src(html, 'v291BattNoticeConfirm')
      and 'requestBatteryExemption' in func_src(html, 'v291OpenBatterySettings')
      and 'openBatteryOptimizationSettings' in func_src(html, 'v291OpenBatterySettings')
      and 'v243OpenBattery' in func_src(html, 'v291OpenBatterySettings'))
check('② [취소] → 안내창만 닫음 · v263EarPermSteps battery need는 v291BattPromptHandled 면 건너뜀 · v263EarPermFinish 에서 리셋',
      'v291BattNoticeClose()' in func_src(html, 'v291BattNoticeCancel') and 'v221EarStart' not in func_src(html, 'v291BattNoticeCancel')
      and 'v291BattPromptHandled' in func_src(html, 'v263EarPermSteps')
      and 'v291BattPromptHandled = false' in func_src(html, 'v263EarPermFinish'))
batt_keys = dict(re.findall(r"(battTitle|battMsg|cancel|ok):\{(.*?)\},", html))
batt_rows = re.findall(r"(battTitle|battMsg):\{([^}]*)\}", html)
br = {}
for k, body in batt_rows:
    br[k] = dict(re.findall(r"(ko|en|ja|zh|th|vi|es):'([^']*)'", body))
check('② 배터리 안내 문구 7개 국어 완비 · 비한국어 한글 0건 · 한국어에 "핸즈프리"·"배터리 제한 없음"·"설정" 포함',
      all(br.get(k) and all(br[k].get(l) for l in LANGS) for k in ['battTitle', 'battMsg'])
      and not any(HANGUL.search(br[k][l]) for k in br for l in LANGS[1:])
      and '핸즈프리' in br['battMsg']['ko'] and '배터리 제한 없음' in br['battMsg']['ko'] and '설정' in br['battMsg']['ko'],
      str(list(br.keys())))

BE_H = r'''
var __els = {};
function __mk(id){ return __els[id] || (__els[id] = { id:id, hidden:true, textContent:'' }); }
function v215El(id){ return __mk(id); }
var v291BattPromptHandled = false;
var AND = { isIgnoringBatteryOptimizations:function(){ return __ign; }, requestBatteryExemption:function(){ __calls.push('req'); return true; }, openBatteryOptimizationSettings:function(){ __calls.push('open'); return true; } };
var __ign = false, __calls = [], __earOn = false, __started = 0, v221EarOn = false;
function v291T(k){ return k; }
function v243OpenBattery(){ __calls.push('v243'); return true; }
function v221EarStart(){ __started++; __earOn = true; v221EarOn = true; return true; }
function v221EarStop(){ __earOn = false; v221EarOn = false; return true; }
function v263All(){ return true; }
''' + func_src(html, 'v291BattNoticeNeed') + '\n' + func_src(html, 'v291BattNoticeEl') + '\n' + func_src(html, 'v291BattNoticePaint') + '\n' + func_src(html, 'v291BattNoticeShow') + '\n' + func_src(html, 'v291BattNoticeClose') + '\n' + func_src(html, 'v291OpenBatterySettings') + '\n' + func_src(html, 'v291BattNoticeCancel') + '\n' + func_src(html, 'v291BattNoticeConfirm') + '\n' + func_src(html, 'v221EarToggle') + r'''
var out = {};
__ign = false; __started = 0; __calls = [];
out.toggle1 = v221EarToggle();
out.started1 = __started;
out.shown1 = __mk('v291BattNotice').hidden === false;
out.title = __mk('v291BattNoticeTitle').textContent;
out.cancelBtn = __mk('v291BattCancel').textContent;
out.okBtn = __mk('v291BattOk').textContent;
v291BattNoticeCancel();
out.afterCancelShown = __mk('v291BattNotice').hidden;
out.started2 = __started;
__ign = true; __earOn = false; v221EarOn = false;
out.toggle2 = v221EarToggle();
out.started3 = __started;
out.afterOkMode = v221EarOn;
__ign = false; __earOn = false; v221EarOn = false; __started = 0; __calls = [];
out.toggle3 = v221EarToggle(); out.calls3 = __calls.slice(); out.handled3 = v291BattPromptHandled;
v291BattNoticeConfirm(); out.started4 = __started; out.calls4 = __calls.slice(); out.handled4 = v291BattPromptHandled;
JSON.stringify(out);
'''
try:
    qb = json.loads(quickjs.Context().eval(BE_H))
except Exception as exc:  # noqa: BLE001
    print('  quickjs(batt) 오류:', str(exc)[:300]); qb = {}
check('quickjs: ② 배터리 미설정 → v221EarToggle 이 안내창만 띄우고 켜지 않음(문구 채움) · [취소]는 닫기만 · 이미 제한 없음이면 안내창 없이 바로 ON',
      qb.get('toggle1') is False and qb.get('started1') == 0 and qb.get('shown1') is True
      and qb.get('title') == 'battTitle' and qb.get('cancelBtn') == 'cancel' and qb.get('okBtn') == 'ok'
      and qb.get('afterCancelShown') is True and qb.get('started2') == 0
      and qb.get('toggle2') is True and qb.get('started3') == 1 and qb.get('afterOkMode') is True, str(qb))
check('quickjs: ② [확인] 경로 — 안내창 닫고 설정창 요청(requestBatteryExemption) + v291BattPromptHandled=true + v221EarStart 이어서',
      qb.get('toggle3') is False and qb.get('handled3') is False and qb.get('handled4') is True and 'req' in qb.get('calls4', []) and qb.get('started4') == 1, str(qb))

# ======================================================================
print('\n[③ ③ 비서 모드 일직선 스와이프 · AI 대화 탭 전용 · ④ 엣지 알약 탭 통일]')
# ======================================================================
sw_t = func_src(html, 'v285SwipeTarget')
fire = func_src(html, 'aiSwipeFire')
swend = func_src(html, 'v178SwipeEnd')
check('③ v285SwipeTarget — v344: 두 모드 모두 일직선(범위 벗어나면 \'\' — 양 끝 잠김 · 순환 % 연산 없음)',
      "if(ni < 0 || ni >= ring.length) return '';" in sw_t and 'ring[ni];' in sw_t
      and '% ring.length' not in sw_t and "if(v285SwipeMode() === 'assistant'){" not in sw_t)
check('③ aiSwipeFire — v344 일직선: ring 인라인(ON [community, assistant, translator] · OFF [community, translator, assistant]) · 범위 밖은 \'\'(순환 없음) · v285OpenCommunityFromTranslator · assistant 타깃 aiSwipeOpenAssistant · AI 대화 스와이프 제거',
      "if(typeof v285SwipeMode === 'function') v328mode = v285SwipeMode();" in fire
      and "['community', 'assistant', 'translator']" in fire and "['community', 'translator', 'assistant']" in fire
      and "if(v328ni < 0 || v328ni >= v328ring.length) tgt = '';" in fire and '% v328ring.length' not in fire
      and 'v285OpenCommunityFromTranslator()' in fire and "return 'community'" in fire
      and 'aiSwipeOpenVoice' not in fire)
check('③ v178SwipeEnd — v328: aiModal 은 ring(v328amRing)으로 community/translator 타깃 계산 · v291MarkSwipeFire · ON 이면 left→translator(closeAiModal) · right→community',
      'v285SwipeMode' in swend and 'v291MarkSwipeFire' in swend
      and "['community', 'assistant', 'translator']" in swend and "if(v328amT === 'community')" in swend
      and "return (dx < 0) ? 'left' : 'right';" in swend)
wire_h = func_src(html, 'wireSwipeHints')
paint_h = func_src(html, 'paintSwipeHints')
check('③ #swipeHintLeft 탭 전용 — click 에서 v291HintTapBlocked 검사 · touchstart/move/end 가로 스와이프 기록 · paintSwipeHints 가 v291SyncEdgeTabs 호출',
      'v291HintTapBlocked()' in wire_h and "'touchstart'" in wire_h and "'touchmove'" in wire_h and 'Math.abs(mx) > 12' in wire_h
      and 'v291MarkHintSwipe' in wire_h and 'v291SyncEdgeTabs' in paint_h)
tabs_mk = cut('<div class="v283commtab left" id="v291TrCommTab"', '</div>', html)
comm_tabs = cut('<!-- ==== v291 🌏 커뮤니티 엣지 알약 탭', '</div>\n</div>', html)
check('④ 엣지 알약 탭 — 커뮤니티 왼쪽 🧳 비서(#v291CommTripTab triptab) · 오른쪽 🎙️ 번역기(#v291CommTrTab trcomm) · 번역기 🌏 커뮤니티(#v291TrCommTab left) 모두 v283commtab 스타일',
      'class="v283commtab left triptab" id="v291CommTripTab"' in comm_tabs
      and 'class="v283commtab trcomm" id="v291CommTrTab"' in comm_tabs
      and 'class="v283commtab left" id="v291TrCommTab"' in tabs_mk
      and 'class="v283commtabIco"' in comm_tabs and 'class="v283commtabLab"' in comm_tabs)
css291 = cut('/* ==== v291 🧳 오늘의 숙소 기준', '/* ==== /v291 ==== */', html)
check('④ CSS — .v283commtab.left 거울 알약 · triptab/trcomm 색 · #swipeHintLeft/#swipeHintRight 둥근 알약 탭 통일',
      '.v283commtab.left{' in css291 and 'border-radius:0 14px 14px 0' in css291
      and '.v283commtab.triptab{' in css291 and '.v283commtab.trcomm{' in css291
      and '#swipeHintLeft{' in css291 and 'border-radius:0 14px 14px 0' in cut('#swipeHintLeft{', '}', css291)
      and '#swipeHintRight{height:96px !important' in css291 and 'border-radius:14px 0 0 14px' in cut('#swipeHintRight{', '}', css291))
sync_src = func_src(html, 'v291SyncEdgeTabs')
edge_wire = cut('(function v291EdgeTabWire(){', '})();', html)
check('④ v291SyncEdgeTabs — 비서 모드 ON 이면 #swipeHintRight(비서 탭) 숨김 · #v291TrCommTab 표시 / OFF 반대 · 라벨 7개 국어 · v328 알약 라벨 ON/OFF 전환',
      'mode === \'assistant\'' in sync_src and 'swipeHintRight' in sync_src and 'v291TrCommTab' in sync_src
      and "'tabCommunity'" in sync_src and "'tabTrip'" in sync_src and "'tabTranslator'" in sync_src
      and 'v283CommTabLab' in sync_src and 'v328pbShort' not in sync_src)
check('④ v291EdgeTabWire — 커뮤니티 비서 탭(오른쪽 스와이프=복귀) · 번역기 탭(왼쪽 스와이프=v283CommToTranslator) · 번역기 커뮤니티 탭(v285OpenCommunityFromTranslator)',
      "wireTab('v291CommTripTab', 'right'" in edge_wire and 'v276CommBack' in edge_wire
      and "wireTab('v291CommTrTab', 'left'" in edge_wire and 'v283CommToTranslator' in edge_wire
      and "wireTab('v291TrCommTab', 'right'" in edge_wire and 'v285OpenCommunityFromTranslator' in edge_wire)
try:
    S_H = r'''
var __mode = 'assistant';
function v175HomeModeSafe(){ return __mode; }
''' + func_src(html, 'v285SwipeMode') + func_src(html, 'v285SwipeRing') + func_src(html, 'v285SwipeTarget') + r'''
var out = {};
out.onL = [v285SwipeTarget('assistant','left'), v285SwipeTarget('community','left'), v285SwipeTarget('translator','left')];
out.onR = [v285SwipeTarget('assistant','right'), v285SwipeTarget('community','right'), v285SwipeTarget('translator','right')];
__mode = 'translator';
out.offL = [v285SwipeTarget('translator','left'), v285SwipeTarget('assistant','left'), v285SwipeTarget('community','left')];
out.offR = [v285SwipeTarget('translator','right'), v285SwipeTarget('assistant','right'), v285SwipeTarget('community','right')];
JSON.stringify(out);
'''
    qs = json.loads(quickjs.Context().eval(S_H))
except Exception as exc:  # noqa: BLE001
    print('  quickjs(swipe) 오류:', str(exc)[:200]); qs = {}
check('quickjs: ③ v344 두 모드 모두 일직선 — ON [커뮤니티→비서→번역기] · OFF [커뮤니티→번역기→비서] 양 끝 \'\' 차단(순환 없음)',
      qs.get('onL') == ['translator', 'assistant', ''] and qs.get('onR') == ['community', '', 'assistant']
      and qs.get('offL') == ['assistant', '', 'translator'] and qs.get('offR') == ['community', 'translator', ''], str(qs))

# aiSwipeFire quickjs
F_H = r'''
var __calls = [];
var __aiModal = { hidden:true };
var document = { getElementById:function(id){ return id === 'aiModal' ? __aiModal : null; } };
function openAiModal(){ __calls.push('openAi'); __aiModal.hidden = false; return true; }
function closeAiModal(){ __calls.push('closeAi'); return true; }
function v276CanOpenFromAssistant(){ return true; }
function v276OpenCommunity(dir){ __calls.push('comm:' + dir); return true; }
function aiSwipeOpenVoice(){ __calls.push('voice'); return true; }
function openAiVoiceModal(){ __calls.push('voiceModal'); return true; }
function aiSwipeOpenAssistant(){ __calls.push('asst'); return true; }
var __mode = 'assistant';
function v285SwipeMode(){ return __mode === 'assistant' ? 'assistant' : 'translator'; }
function v285OpenCommunityFromTranslator(){ __calls.push('openAi'); __aiModal.hidden = false; v276OpenCommunity('right'); return true; }
var aiSwipeFired = false, aiSwipeArmed = false, aiSwipeMode = 'open';
''' + fire + r'''
var out = {};
function fireIt(dir, m, mode){ aiSwipeFired = false; aiSwipeArmed = false; __mode = m; aiSwipeMode = mode; __calls = []; return { r:aiSwipeFire(dir), calls:__calls.slice() }; }
out.onR = fireIt('right', 'assistant', 'open');
out.onL = fireIt('left', 'assistant', 'open');
out.onCloseL = fireIt('left', 'assistant', 'close');
out.onCloseR = fireIt('right', 'assistant', 'close');
out.offR = fireIt('right', 'translator', 'open');
out.offL = fireIt('left', 'translator', 'open');
JSON.stringify(out);
'''
try:
    qf = json.loads(quickjs.Context().eval(F_H))
except Exception as exc:  # noqa: BLE001
    print('  quickjs(aiSwipeFire) 오류:', str(exc)[:200]); qf = {}
check('quickjs: ③ v328 aiSwipeFire — ON: 번역기 right→assistant(asst) · left→\'\' · 비서 close left→번역기(close-assistant) · close right→community · OFF: right→community(openAi+comm:right) · left→assistant',
      qf.get('onR', {}).get('r') == 'assistant' and qf.get('onR', {}).get('calls') == ['asst']
      and qf.get('onL', {}).get('r') == '' and qf.get('onL', {}).get('calls') == []
      and qf.get('onCloseL', {}).get('r') == 'close-assistant'
      and qf.get('onCloseR', {}).get('r') == 'community' and qf.get('onCloseR', {}).get('calls') == ['comm:right']
      and qf.get('offR', {}).get('r') == 'community' and qf.get('offR', {}).get('calls') == ['openAi', 'comm:right']
      and qf.get('offL', {}).get('r') == 'assistant', str(qf))
try:
    ht_h = r'''
var v291SwipeFireAt = 0, v291HintSwipeAt = 0, v291HintMoved = false;
''' + func_src(html, 'v291NowMs291') + func_src(html, 'v291MarkSwipeFire') + func_src(html, 'v291MarkHintSwipe') + func_src(html, 'v291HintTapBlocked') + r'''
var out = {};
out.normal = v291HintTapBlocked();
v291MarkSwipeFire(); out.afterSwipe = v291HintTapBlocked(); out.afterSwipe2 = v291HintTapBlocked();
v291SwipeFireAt = 0; v291HintMoved = true; out.moved = v291HintTapBlocked(); out.movedReset = v291HintTapBlocked();
JSON.stringify(out);
'''
    qh = json.loads(quickjs.Context().eval(ht_h))
except Exception as exc:  # noqa: BLE001
    print('  quickjs(hint) 오류:', str(exc)[:200]); qh = {}
check('quickjs: ③ #swipeHintLeft 탭 차단 — 스와이프 직후 600ms 안 click 무시 · 가로 이동 기록되면 1회 무시 후 리셋 · 일반 탭은 통과',
      qh.get('normal') is False and qh.get('afterSwipe') is True and qh.get('afterSwipe2') is True
      and qh.get('moved') is True and qh.get('movedReset') is False, str(qh))

# ======================================================================
print('\n[⑤ ⑤ AI 키 붙여넣기 AND 우선 · 2. 붙여넣기 배치 · ⚙️ 설정 맨 위 · aiSetupHint]')
# ======================================================================
pane = cut('<div id="ai238KeyPane" hidden>', 'id="ai238AdvToggle"', html)
i_in = pane.find('id="aiKeyInput"')
i_btn = pane.find('id="v291KeyBtns"')
i_paste = pane.find('id="v286KeyPaste"')
i_ok = pane.find('id="aiKeySave">확인</button>')
check('⑤ 2. 붙여넣기 배치 — 입력칸(#aiKeyInput)이 위 한 줄 전체 · 그 아래 #v291KeyBtns 안 [📋 붙여넣기]·[확인] 반반',
      '<div class="aikeyrow v291keyrow" id="aiKeyRow"' in pane and 'id="v291KeyBtns"' in pane
      and 0 <= i_in < i_btn < i_paste < i_ok
      and '#v291KeyBtns button{flex:1 1 50%' in html and '#aiKeyRow.v291keyrow input{width:100%' in html)
kp = func_src(html, 'v286KeyPaste')
i_and = kp.find('AND_REF.readClipboard()')
i_web = kp.find('navigator.clipboard.readText()')
check('⑤ v286KeyPaste — v304: window.AndroidNative(AND_REF).readClipboardInfo/readClipboard 1순위 · 웹 navigator.clipboard.readText() 2순위 폴백',
      'window.AndroidNative' in kp and i_and > 0 and i_web > i_and and "v291PasteToast('v291ClipEmpty'" in kp and "v291PasteToast('v291ClipNotKey'" in kp
      and "v265KeyExtract(t)" in kp and "inp.value = k;" in kp)
r238 = mod('v238-v279.js')
clip_rows = re.findall(r"(v291ClipEmpty|v291ClipNotKey):\{([^}]*)\}", r238)
cr = {}
for k, body in clip_rows:
    cr[k] = dict(re.findall(r"(ko|en|ja|zh|th|vi|es):'([^']*)'", body))
check('⑤ v291ClipEmpty / v291ClipNotKey — 7개 국어 완비 · 비한국어 한글 0건 · 한국어에 "비어"·"키 형식"',
      all(cr.get(k) and all(cr[k].get(l) for l in LANGS) for k in ['v291ClipEmpty', 'v291ClipNotKey'])
      and not any(HANGUL.search(cr[k][l]) for k in cr for l in LANGS[1:])
      and '비어' in cr['v291ClipEmpty']['ko'] and '키 형식' in cr['v291ClipNotKey']['ko'])

KP_H = r'''
var __inp = { value:'', dispatchEvent:function(){} };
var __toasts = [];
var __andText = '', __webText = '', __webMode = 'ok';
var AND = { readClipboard:function(){ return __andText; } };
var navigator = { clipboard:{ readText:function(){ return { then:function(ok, fail){ if(__webMode === 'fail') fail(); else ok(__webText); } }; } } };
function gid(id){ return id === 'aiKeyInput' ? __inp : null; }
function toast238(m){ __toasts.push(String(m)); }
function tr(k){ return k; }
function aiUiText(k, d){ return d; }
function v265KeyExtract(t){ var m = String(t || '').match(/AIza[0-9A-Za-z_\-]{10,}/); return m ? m[0] : ''; }
var window = { v291T:function(k){ return k; } };
var Event = function(t){ this.type = t; };
''' + kp + r'''
var out = {};
__andText = 'AIzaSyFROMAND1234567890'; __webText = ''; __toasts = []; __inp.value = '';
out.r1 = v286KeyPaste(); out.v1 = __inp.value; out.t1 = __toasts.slice();
__andText = ''; __webText = 'key AIzaSyFROMWEB1234567890 end'; __toasts = []; __inp.value = '';
out.r2 = v286KeyPaste(); out.v2 = __inp.value;
__andText = ''; __webText = ''; __toasts = [];
out.r3 = v286KeyPaste(); out.t3 = __toasts.slice();
__andText = 'hello not a key'; __webText = ''; __webMode = 'fail'; __toasts = [];
out.r4 = v286KeyPaste(); out.t4 = __toasts.slice();
JSON.stringify(out);
'''
try:
    qk = json.loads(quickjs.Context().eval(KP_H))
except Exception as exc:  # noqa: BLE001
    print('  quickjs(keypaste) 오류:', str(exc)[:300]); qk = {}
check('quickjs: ⑤ v286KeyPaste — 웹이 빈 문자열이어도 AND.readClipboard() 키를 먼저 넣는다(버그 해결) · AND 비면 웹 폴백',
      qk.get('r1') is True and qk.get('v1') == 'AIzaSyFROMAND1234567890'
      and qk.get('r2') is True and qk.get('v2') == 'AIzaSyFROMWEB1234567890', str(qk)[:220])
check('quickjs: ⑤ v304: v291T 가 원문 키를 돌려줘도 원문 키가 아니라 dflt 안내문(빈 클립보드·키 형식 아님)을 토스트로 보여 준다',
      'v291ClipEmpty' not in ''.join(qk.get('t3', [])) and '클립보드가 비어' in ''.join(qk.get('t3', []))
      and 'v291ClipNotKey' not in ''.join(qk.get('t4', [])) and '키 형식' in ''.join(qk.get('t4', [])),
      str({k: qk.get(k) for k in ['r3','t3','r4','t4']}))
scroll_src = func_src(html, 'v291ScrollAiTop')
btn_handler = cut("if($('aiSettingsBtn') && $('aiSettingsBox')){", '});\n  }', html)
check('⑤ ⚙️ 설정/키 설정을 열면 맨 위로 — v291ScrollAiTop(스크롤 컨테이너 scrollTop=0) · aiSettingsBtn·aiShowSettings·aiConnectOpen 에서 호출',
      'scrollTop = 0' in scroll_src and 'v291ScrollAiTop()' in func_src(html, 'aiShowSettings')
      and 'v291ScrollAiTop' in btn_handler and 'v291ScrollAiTop' in func_src(html, 'aiConnectOpen')
      and 'window.v291ScrollAiTop = v291ScrollAiTop' in html)
v160 = mod('v160-i18n.js')
m_hint = re.search(r"aiSetupHint:\{([^}]*)\}", v160)
hint = dict(re.findall(r"(ko|en|ja|zh|th|vi|es):'([^']*)'", m_hint.group(1))) if m_hint else {}
bad_pos = ['아래에', 'below', '下に', '下に', '下面', 'ด้านล่าง', 'bên dưới', 'abajo']
check('⑤ aiSetupHint — "아래에 키를 넣으세요" 제거(설정 맨 위 표시와 일치) · 7개 국어 완비 · 비한국어 한글 0건 · 비한국어에 아래 위치 표현 없음',
      bool(hint) and all(hint.get(l) for l in LANGS) and hint.get('ko','').startswith('AI는 자동 연결되어 있어요.')
      and '아래에 키' not in hint.get('ko','') and '⚙️ 설정' in hint.get('ko','')
      and not any(HANGUL.search(hint[l]) for l in LANGS[1:])
      and not any(any(w in hint[l] for w in bad_pos) for l in LANGS[1:]), str(hint.get('en',''))[:120])

# ======================================================================
print('\n[⑥ ⑥ 숙소 사진 OCR — 최대 3장 병합 · 1600px/0.82 · 25초 타임아웃]')
# ======================================================================
check('⑥ 숙소 사진 입력 #vaultDayPhotoInput multiple · 변경 핸들러가 최대 3장 모아 v171DayPhotoFile(array) 호출',
      'id="vaultDayPhotoInput" accept="image/*" multiple hidden' in html
      and 'list.length < 3' in cut("on('vaultDayPhotoInput', 'change'", '});', html)
      and 'v171DayPhotoFile(list)' in html)
readp = func_src(html, 'v171ReadPhoto')
check('⑥ v171ReadPhoto — resizePhoto(file, 0, {maxDim: V291_PHOTO_MAX_DIM(1600), quality: V291_PHOTO_Q(0.82)}) · 실패 시 v169ReadFile 폴백',
      'resizePhoto(file, 0' in readp and 'V291_PHOTO_MAX_DIM' in readp and 'V291_PHOTO_Q' in readp
      and 'V291_PHOTO_MAX_DIM = 1600' in html and 'V291_PHOTO_Q = 0.82' in html)
ext = func_src(html, 'v171ExtractHotel')
check('⑥ v171ExtractHotel — prompt에 checkout 추가 · 여러 장(2~3장) 병합 지시 · callAiProvider(prompt, dataUrl, { maxTokens:800, timeoutMs: V291_OCR_TIMEOUT_MS })',
      '"checkout"' in ext and 'check_out' in ext and 'screenshots of the SAME hotel booking' in ext and 'merge every piece of information' in ext
      and 'callAiProvider(prompt, dataUrl, v291opts)' in ext and 'timeoutMs' in ext and 'V291_OCR_TIMEOUT_MS' in ext
      and 'V291_OCR_TIMEOUT_MS = 25000' in html and "checkout:v171DateISO" in ext,
      str([('"checkout"' in ext), ('check_out' in ext), ('screenshots of the SAME hotel booking' in ext), ('merge every piece of information' in ext), ('callAiProvider(prompt, dataUrl, v291opts)' in ext), ('timeoutMs' in ext), ('V291_OCR_TIMEOUT_MS' in ext), ('V291_OCR_TIMEOUT_MS = 25000' in html), ('checkout:v171DateISO' in ext), len(ext)]))
photo_f = func_src(html, 'v171DayPhotoFile')
check('⑥ v171DayPhotoFile — 최대 3장 배열 수용 · 여러 장이면 배열로 전달 · 완료/실패 문구 v291T(ocrReadingMulti/ocrReadDoneMulti/ocrTimeout) · aiRingDone 호출',
      'v291files.length < 3' in photo_f and 'v291dataUrls.length === 1' in photo_f and 'ocrReadingMulti' in photo_f
      and 'ocrReadDoneMulti' in photo_f and 'ocrTimeout' in photo_f and 'aiRingDone' in photo_f
      and 'v291arg' in photo_f)
auto_f = func_src(html, 'v171DayAutoSave')
check('⑥ v171DayAutoSave — 체크인/체크아웃(checkout) 날짜를 숙소 레코드에 저장',
      'v291saveObj.checkin' in auto_f and 'v291saveObj.checkout' in auto_f and "v169HotelSave(v291saveObj)" in auto_f)
callp = func_src(html, 'callAiProvider')
apost = func_src(html, 'aiPostFetch')
sse = func_src(html, 'v286GeminiSse')
check('⑥ callAiProvider — opts.timeoutMs AbortController + Promise.race/reject timeout · aiPostFetch 5번째 fetchOpts.signal · SSE signal 전달',
      'new AbortController()' in callp and 'opts.timeoutMs' in callp and 'te.timeout = true' in callp and 'v291Ctrl.abort()' in callp
      and 'fetchOpts && fetchOpts.signal' in apost and 'aborted' in apost and 'v291sseOpt.signal = signal' in sse
      and 'v291Fetch' in callp and 'v286GeminiSse(sseUrl, gBody, model, opts.onDelta, v291Signal)' in callp)
check('⑥ callAiProvider — 사진 여러 장(imgList) 모두 inlineData/image_url/Claude image 로 · 프록시 payload 에 images 배열',
      'var v291rawImgs' in callp and 'imgList.push(v291one)' in callp
      and 'for(var v291pi = 0; v291pi < imgList.length; v291pi++){ parts.push({inlineData' in callp
      and 'proxyPayload.images = imgList.slice()' in callp
      and 'for(var v291ci = 0; v291ci < imgList.length; v291ci++) cfContent.push' in callp)

OCR_H = r'''
var __els = {};
function __el(id){ return __els[id] || (__els[id] = { id:id, value:'', textContent:'', hidden:false, innerHTML:'' }); }
function v171El(id){ return __el(id); }
function v171Val(id){ return __el(id).value; }
function v171Text(id, t){ __el(id).textContent = String(t == null ? '' : t); return t; }
function v171Toast(t){ __toast.push(String(t)); return t; }
var __toast = [], __notes = [], __saved = [], __imgs = {}, __retry = [], __rings = [];
function v176FoldOpen(){ return true; }
function v193RetryHide(){ }
function v193RetryShow(){ __retry.push(1); }
function aiRingShow(id){ __rings.push('show:' + id); }
function aiRingDone(id){ __rings.push('done:' + id); }
function v171T(k, d){ return d == null ? k : d; }
function v291T(k, vars){ var s = String(k); if(vars && vars.n) s += ':' + vars.n; return s; }
var V291_PHOTO_MAX_DIM = 1600, V291_PHOTO_Q = 0.82, V291_OCR_TIMEOUT_MS = 25000;
function resizePhoto(file, x, o){ __resizeOpts.push(o); return { then:function(ok){ ok({ dataUrl: String(file.__du || 'data:image/jpeg;base64,AAA') }); } }; }
var __resizeOpts = [], __aiCalls = [], __aiQueue = [];
function callAiProvider(prompt, imgs, opts){
  __aiCalls.push({ prompt:String(prompt || ''), imgs:(Object.prototype.toString.call(imgs) === '[object Array]') ? imgs.slice() : [imgs], opts:opts || {} });
  var raw = __aiQueue.length ? __aiQueue.shift() : {};
  return { then:function(ok, fail){
    if(raw && raw.__fail){ fail(raw.err || new Error('fail')); }
    else ok(typeof raw === 'string' ? raw : JSON.stringify(raw));
    return { then:function(){} };
  } };
}
function v169HotelSave(o){ __saved.push(o); return { id:o.id || 'hNew', day:o.day }; }
function v171HotelOfDay(day){ return null; }
function v169HotelById(id){ return { id:id, day:v171SelDay }; }
function v169ImgSave(k, rec, cb){ __imgs[k] = rec; if(cb) cb(true); }
function v171AfterHotelSave(rec){ __notes.push('after:' + rec.id); }
function v194NormBox(b){ return null; }
var jb169PendingVoucher = null, v171SelDay = 1, v171DayPhotoPending = null;
''' + func_src(html, 'v171ParseJson') + '\n' + func_src(html, 'v171DateISO') + '\n' + func_src(html, 'v171ReadPhoto') + '\n' + func_src(html, 'v171ExtractHotel') + '\n' + func_src(html, 'v171FillHotelForm') + '\n' + func_src(html, 'v171DayAutoSave') + '\n' + func_src(html, 'v171DayPhotoFile') + r'''
var out = {};
var f1 = { name:'agoda.png', type:'image/png', __du:'data:image/png;base64,PIC1' };
var f2 = { name:'trip.png', type:'image/png', __du:'data:image/png;base64,PIC2' };
__aiQueue = [{ name:'Grande Hotel', addr:'300 Sukhumvit Rd, Bangkok', phone:'+66 2 123 4567', checkin:'2027-03-01', checkout:'2027-03-05', price:'THB 2,450' }];
out.ret = v171DayPhotoFile([f1, f2]);
out.resizeOpts = __resizeOpts[0];
out.aiCount = __aiCalls.length;
out.imgs = __aiCalls[0].imgs.length;
out.prompt = __aiCalls[0].prompt;
out.timeoutMs = __aiCalls[0].opts.timeoutMs;
out.formDate = __el('vaultHDate').value;
out.formName = __el('vaultHName').value;
out.saved = __saved.slice();
out.note = __el('vaultDayPhotoNote').textContent;
out.toast = __toast.slice();
out.ring = __rings.slice();
/* timeout path */
__aiQueue = [ { __fail:true, err:(function(){ var e = new Error('timeout'); e.timeout = true; return e; })() } ];
__toast = []; __retry = []; __rings = []; __saved = [];
v171SelectDay = 2;
out.ret2 = v171DayPhotoFile({ name:'slow.png', type:'image/jpeg', __du:'data:image/jpeg;base64,PIC3' });
out.note2 = __el('vaultDayPhotoNote').textContent;
out.retry2 = __retry.length;
out.pending2 = !!(jb169PendingVoucher && jb169PendingVoucher.dataUrl);
out.ring2 = __rings.slice();
JSON.stringify(out);
'''
try:
    qo = json.loads(quickjs.Context().eval(OCR_H))
except Exception as exc:  # noqa: BLE001
    print('  quickjs(ocr) 오류:', str(exc)[:400]); qo = {}
check('quickjs: ⑥ 사진 2장 → 1600px/0.82 로 각각 리사이즈 · 두 장 배열로 AI 전송 · 프롬프트에 2장 병합+checkout · timeoutMs 25000',
      qo.get('ret') is True and qo.get('resizeOpts') == {'maxDim': 1600, 'quality': 0.82}
      and qo.get('aiCount') == 1 and qo.get('imgs') == 2 and qo.get('timeoutMs') == 25000
      and '2 screenshots of the SAME hotel booking' in qo.get('prompt', '') and '"checkout"' in qo.get('prompt', ''), str({k: qo.get(k) for k in ['resizeOpts','imgs','timeoutMs']}))
check('quickjs: ⑥ 병합 결과 — 폼에 이름·체크인 채움 · 숙소 저장에 checkout 2027-03-05 · 완료 문구 ocrReadDoneMulti:2 · 링 완료',
      qo.get('formName') == 'Grande Hotel' and qo.get('formDate') == '2027-03-01'
      and any(s.get('checkout') == '2027-03-05' and s.get('checkin') == '2027-03-01' for s in qo.get('saved', []))
      and qo.get('note') == 'ocrReadDoneMulti:2' and 'done:v171StayRing' in qo.get('ring', []), str(qo.get('saved')))
check('quickjs: ⑥ AI 타임아웃 → 90% 무한 대기 없이 즉시 실패 안내(ocrTimeout) · 사진은 저장 대기 · 재시도 표시 · 링 완료',
      qo.get('note2') == 'ocrTimeout' and qo.get('retry2') == 1 and qo.get('pending2') is True and 'done:v171StayRing' in qo.get('ring2', []),
      str({k: qo.get(k) for k in ['note2','retry2','pending2','ring2']}))

# ======================================================================
print('\n[⑦ ⑦ 숙소 저장 중복 수정 + 정렬 · ⑧ 항공권 도착일/정오 기준 오늘의 숙소]')
# ======================================================================
add = func_src(html, 'v169HotelAdd')
check('⑦ v169HotelAdd — 같은 일차 기존 숙소(v171HotelOfDay)나 같은 날짜 기존 숙소를 찾아 id 넘겨 덮어쓰기(수정)',
      'v171HotelOfDay(Number(day))' in add and "id:(v291existing ? v291existing.id : '')" in add
      and "String(v291hl[v291hi].date || '') === String(date)" in add)
fill = func_src(html, 'v169DayFill')
check('⑦ v169DayFill — 날짜 있는 카드 먼저(날짜→일차) · 날짜 없는 카드 뒤로(일차 순) — 날짜 없는 2일차가 1일차 위로 안 올라옴',
      'if(ha !== hb) return ha ? -1 : 1;' in fill and 'if(va !== vb) return va - vb;' in fill and 'if(da !== db)' in fill)
try:
    DF = r'''(function(){
''' + func_src(html, 'v169DayFill') + r'''
var list = [
  { day:2, date:'', name:'no-date-d2' },
  { day:1, date:'2027-03-01', name:'dated-d1' },
  { day:3, date:'', name:'no-date-d3' },
  { day:'', date:'2027-03-02', name:'dated-noday' }
];
v169DayFill(list);
return JSON.stringify(list.map(function(h){ return h.name + ':' + h.day; }));
})()'''
    qd = json.loads(quickjs.Context().eval(DF))
except Exception as exc:  # noqa: BLE001
    print('  quickjs(dayfill) 오류:', str(exc)[:200]); qd = []
check('quickjs: ⑦ 정렬 — 날짜 있는 카드가 먼저(03-01 → 03-02) · 날짜 없는 카드는 뒤(일차 순) · 빈 일차 번호 채움',
      qd[:2] == ['dated-d1:1', 'dated-noday:2'] and qd[2:] == ['no-date-d2:2', 'no-date-d3:3'], str(qd))

ADD_H = r'''
var __fm = { vaultHDate:'', vaultHDay:'1', vaultHName:'New Name', vaultHAddr:'New Addr', vaultHPhone:'+66 2', vaultHPrice:'THB 100' };
function v169Val(id){ return __fm[id]; }
function v169T(k, d){ return d == null ? k : d; }
var __toast = []; function v169Toast(t){ __toast.push(t); }
var __saved = [];
function v169HotelSave(o){ __saved.push(o); return { id:o.id || 'hNew' }; }
function v171HotelOfDay(day){ return Number(day) === 1 ? { id:'h1', day:1 } : null; }
var jb169PendingVoucher = null;
function v169ClearForm(){}
function v169ApplyToday(){}
function v169VaultPaint(){}
function v176FoldSet(){}
function v290SavedToast(){}
function v171AfterHotelSave(){}
''' + add + r'''
var out = {};
out.r1 = v169HotelAdd(); out.s1 = __saved.slice();
__saved = []; __fm.vaultHDay = '2'; __fm.vaultHDate = '2027-03-02'; __fm.vaultHName = 'Second';
out.r2 = v169HotelAdd(); out.s2 = __saved.slice();
__saved = []; __fm.vaultHDay = '3'; __fm.vaultHDate = ''; __fm.vaultHName = ''; __fm.vaultHAddr = '';
out.r3 = v169HotelAdd();
JSON.stringify(out);
'''
try:
    qa = json.loads(quickjs.Context().eval(ADD_H))
except Exception as exc:  # noqa: BLE001
    print('  quickjs(hoteladd) 오류:', str(exc)[:300]); qa = {}
check('quickjs: ⑦ 같은 1일차에 다시 저장 → 기존 id h1 로 덮어쓰기(새 항목 X) · 새 2일차는 새 항목(id \'\') · 이름·주소 없으면 저장 안 함',
      qa.get('r1') is True and qa.get('s1', [{}])[0].get('id') == 'h1'
      and qa.get('r2') is True and qa.get('s2', [{}])[0].get('id') == ''
      and qa.get('r3') is False, str(qa))

today_f = func_src(html, 'v169TodayHotel')
check('⑧ v169TodayHotel — 📌 핀 최우선 · 체크인 날짜(h.date/h.checkin) 슬롯 D 00:00~D+1 12:00 우선 · 항공권 도착일/시간 기준 v291FlightDayNo · 낮 12:00 전환 · 기존 규칙 폴백',
      "why:'pin'" in today_f and 'v291Noon(' in today_f and 'v291Zero(' in today_f and 'v291ArrivalInfo()' in today_f
      and 'v291FlightDayNo' in today_f and 'V291_NOON_HOUR' in today_f and "why:'first'" in today_f)
arr_f = func_src(html, 'v291ArrivalInfo')
day_f = func_src(html, 'v291FlightDayNo')
check('⑧ v291ArrivalInfo — 티켓 날짜·도착 필드 + 최근 편명 조회(window.jbFlightData arrivalLocal·gateArrivalTimes.scheduled + 도착 TZ) · 06시 전 early · v291FlightDayNo A+k 12:00 경계',
      'window.jbFlightData' in arr_f.replace('(typeof window !== \'undefined\') ? window.jbFlightData : null', 'window.jbFlightData')
      and 'arrivalLocal' in arr_f and 'gateArrivalTimes' in arr_f and 'destination' in arr_f and 'early = isFinite(hh) && hh >= 0 && hh < 6' in arr_f
      and 'V291_NOON_HOUR' in day_f and '86400000' in day_f)
check('⑧ v169WhyTag — 새 이유 flight 라벨(v291T whyFlight) 7개 국어 · whyFlight 비한국어 한글 0건',
      "v291T('whyFlight')" in func_src(html, 'v169WhyTag')
      and bool(re.search(r"whyFlight:\{[^}]*ko:'항공권 도착일 기준'[^}]*\}", html)))
T_H = r'''
var __store = {}; var localStorage = { getItem:function(k){ return __store[k] == null ? null : __store[k]; }, setItem:function(k,v){ __store[k] = String(v); }, removeItem:function(k){ delete __store[k]; } };
var window = {};
var __meta = { hotels:[], pin:'' };
function v169MetaGet(){ return JSON.parse(JSON.stringify(__meta)); }
function v169Hotels(m){ return m.hotels || []; }
function v169TodayISO(now){ return v291IsoOfDate(now); }
function v168LodgingGet(){ return {}; }
function v169T(k, d){ return d; }
''' + var_line('V291_NOON_HOUR').replace('  var ', 'var ') + var_line('V291_CITY_CC').replace('  var ', 'var ') + var_line('V291_CITY_LATLON').replace('  var ', 'var ') + var_line('V291_AIR_CC').replace('  var ', 'var ') + var_line('V291_PHONE_CC').replace('  var ', 'var ') + var_line('V291_TEXT_CC').replace('  var ', 'var ') + \
    func_src(html, 'v291Pad2') + '\n' + func_src(html, 'v291DateObj') + '\n' + func_src(html, 'v291IsoOfDate') + '\n' + func_src(html, 'v291IsoFromAny') + '\n' + func_src(html, 'v291IsoPlus') + '\n' + func_src(html, 'v291ArrivalInfo') + '\n' + func_src(html, 'v291FlightDayNo') + '\n' + today_f + r'''
var out = {};
__meta = { pin:'', hotels:[ { id:'h1', day:1, date:'2027-03-01', name:'Hotel One' }, { id:'h2', day:2, date:'2027-03-02', name:'Hotel Two' }, { id:'h3', day:3, date:'2027-03-03', name:'Hotel Three' } ] };
out.d2noon = v169TodayHotel(new Date(2027, 2, 2, 12, 0, 0).getTime());
out.d2morning = v169TodayHotel(new Date(2027, 2, 2, 10, 0, 0).getTime());
out.d2night = v169TodayHotel(new Date(2027, 2, 2, 13, 0, 0).getTime());
out.other = v169TodayHotel(new Date(2027, 4, 1, 12, 0, 0).getTime());
__meta.pin = 'h1';
out.pinned = v169TodayHotel(new Date(2027, 2, 3, 13, 0, 0).getTime());
/* 항공권만 있고 숙소 날짜 없음: 도착 2027-03-01 01:05 새벽 */
__meta = { pin:'', hotels:[ { id:'a1', day:1, date:'', name:'A1' }, { id:'a2', day:2, date:'', name:'A2' }, { id:'a3', day:3, date:'', name:'A3' } ] };
__store['jb169_vault_meta_v1'] = JSON.stringify({ ticket:{ flight:'TG657', date:'2027-03-01', to:'BKK' } });
window.jbFlightData = { iata:'TG657', arrivalLocal:'01:05', gateArrivalTimes:{ scheduled: 1803830700 }, destination:{ TZ:':Asia/Bangkok' } };
out.arrInfo = v291ArrivalInfo();
out.dayNoA0005 = v291FlightDayNo({ date:'2027-03-01', early:true }, new Date(2027, 2, 1, 0, 5, 0));
out.dayNoA1200 = v291FlightDayNo({ date:'2027-03-01', early:true }, new Date(2027, 2, 1, 12, 0, 0));
out.dayNoNextNoon = v291FlightDayNo({ date:'2027-03-01', early:true }, new Date(2027, 2, 2, 12, 0, 0));
out.f1 = v169TodayHotel(new Date(2027, 2, 1, 0, 30, 0).getTime());
out.f1night = v169TodayHotel(new Date(2027, 2, 1, 23, 0, 0).getTime());
out.f1nextMorning = v169TodayHotel(new Date(2027, 2, 2, 11, 59, 0).getTime());
out.f2noon = v169TodayHotel(new Date(2027, 2, 2, 12, 0, 0).getTime());
out.f3noon = v169TodayHotel(new Date(2027, 2, 3, 12, 0, 0).getTime());
/* 체크인 날짜가 직접 적힌 숙소가 우선 */
__meta = { pin:'', hotels:[ { id:'x1', day:1, date:'2027-03-01', name:'X1' }, { id:'x2', day:2, date:'2027-03-05', name:'X2' } ] };
out.explicit = v169TodayHotel(new Date(2027, 2, 5, 13, 0, 0).getTime());
out.explicitMorning = v169TodayHotel(new Date(2027, 2, 5, 9, 0, 0).getTime());
JSON.stringify(out);
'''
try:
    qt = json.loads(quickjs.Context().eval(T_H))
except Exception as exc:  # noqa: BLE001
    print('  quickjs(today) 오류:', str(exc)[:400]); qt = {}
check('quickjs: ⑧ 날짜 있는 숙소 — 3/2 12:00 → Hotel Two · 3/2 10:00(정오 전) → Hotel One 유지(정오 체크아웃) · 3/2 13:00 → Two · 5/1 → 첫 숙소 first',
      (qt.get('d2noon') or {}).get('hotel', {}).get('id') == 'h2' and (qt.get('d2noon') or {}).get('why') == 'today'
      and (qt.get('d2morning') or {}).get('hotel', {}).get('id') == 'h1'
      and (qt.get('d2night') or {}).get('hotel', {}).get('id') == 'h2'
      and (qt.get('other') or {}).get('hotel', {}).get('id') == 'h1' and (qt.get('other') or {}).get('why') == 'first', str(qt.get('d2noon')))
check('quickjs: ⑧ 📌 핀 최우선 — 3/3 13:00 이어도 핀 h1 · why=pin',
      (qt.get('pinned') or {}).get('hotel', {}).get('id') == 'h1' and (qt.get('pinned') or {}).get('why') == 'pin')
check('quickjs: ⑧ 항공권 도착일 — 01:05 새벽 도착 A 0:30 → 1일차 a1 · A 23:00 → a1 · A+1 11:59 → a1 · A+1 12:00 → a2 · A+2 12:00 → a3',
      (qt.get('arrInfo') or {}).get('date') == '2027-03-01' and (qt.get('arrInfo') or {}).get('time') == '01:05' and (qt.get('arrInfo') or {}).get('early') is True
      and qt.get('dayNoA0005') == 1 and qt.get('dayNoA1200') == 1 and qt.get('dayNoNextNoon') == 2
      and (qt.get('f1') or {}).get('hotel', {}).get('id') == 'a1' and (qt.get('f1night') or {}).get('hotel', {}).get('id') == 'a1'
      and (qt.get('f1nextMorning') or {}).get('hotel', {}).get('id') == 'a1'
      and (qt.get('f2noon') or {}).get('hotel', {}).get('id') == 'a2' and (qt.get('f3noon') or {}).get('hotel', {}).get('id') == 'a3',
      str({k: qt.get(k, {}).get('hotel', {}).get('id') if isinstance(qt.get(k), dict) else qt.get(k) for k in ['f1','f1night','f1nextMorning','f2noon','f3noon']}))
check('quickjs: ⑧ 숙소 체크인 날짜가 직접 있으면 그 날짜(3/5) 12:00 기준 우선 — 3/5 09:00·13:00 모두 x2',
      (qt.get('explicit') or {}).get('hotel', {}).get('id') == 'x2' and (qt.get('explicitMorning') or {}).get('hotel', {}).get('id') == 'x2',
      str(qt.get('explicit')))

# ======================================================================
print('\n[⑧ ⑨ 오늘의 숙소 기준 앱 전역 조회 (+steering 추가 도구) · 📍 내 현재 위치 토글]')
# ======================================================================
check('⑨ v291HotelBase / v291BaseCc / v291GeoMode — localStorage jb291_geo_src_v1 (hotel 기본 · gps 전환) · 숙소 없거나 gps 면 null/GPS 폴백',
      'jb291_geo_src_v1' in var_line('V291_GEO_MODE_KEY')
      and "return (mode === 'gps') ? 'gps' : 'hotel';" in func_src(html, 'v291GeoMode')
      and 'v169TodayHotel' in func_src(html, 'v291HotelBase') and 'lat' in func_src(html, 'v291HotelBase')
      and 'v291HotelBase()' in func_src(html, 'v291BaseCc'))
check('⑨ v215CcNow — 오늘의 숙소 국가(v291BaseCc)를 GPS(taxiHere)보다 먼저 · v215NumCcNow 유럽 → EU · v229DelCcNow/v229ParCcNow/v215KickCcNow 숙소 국가 우선(EU 매핑)',
      "v291BaseCc()" in func_src(html, 'v215CcNow') and func_src(html, 'v215CcNow').find('v291BaseCc') < func_src(html, 'v215CcNow').find('taxiHere')
      and 'v291EuCc(cc)' in func_src(html, 'v215NumCcNow')
      and 'v291BaseCc' in func_src(html, 'v229DelCcNow') and 'v291BaseCc' in func_src(html, 'v229ParCcNow')
      and 'v291BaseCc' in func_src(html, 'v215KickCcNow') and 'v291EuCc' in func_src(html, 'v215KickCcNow'))
check('⑨ 레스토랑 — 주변 맛집(v169PlacesOpen 숙소 좌표/지오코딩 우선 · v169PlacesNote hotel 문구) · 미슐랭(v216MichLoad 숙소 위치/도시 우선) · 맛집 후기(v285FoodDetectCity 숙소 도시·위치 우선 · v285FoodRetarget) · 배달(v229DelCcNow)',
      'v291HotelBase' in func_src(html, 'v169PlacesOpen') and "src === 'hotel'" in func_src(html, 'v169PlacesNote')
      and 'v291HotelBase' in func_src(html, 'v216MichLoad') and "v291T('placesHotelNote')" in html
      and 'v291HotelBase' in func_src(html, 'v285FoodDetectCity') and 'v291HotelBase' in func_src(html, 'v285FoodPaint')
      and 'v285FoodRetarget' in html and "v291SrcBarHtml('food')" in html and "v291SrcBarHtml('michelin')" in html and "v291SrcBarHtml('places')" in html)
check('⑨ 대중교통 — 택시(taxiOpen 기본 국가 taxiBaseHere · v193TaxiApply 오늘 숙소 자동 · taxiChipsHTML/taxiPaintHint · jbTaxiOrigin 숙소 좌표) · 숙소 막차(기존 v169TodayHotel) · 교통카드(v215HtmlCard 숙소 국가 팁 우선) · 킥보드(v215KickCcNow) · 렌터카(v215HtmlRent 숙소 국가 링크 우선)',
      'taxiBaseHere' in func_src(html, 'taxiOpen') and 'v193TaxiApply' in func_src(html, 'taxiOpen')
      and 'taxiBaseHere' in func_src(html, 'taxiChipsHTML') and 'taxiBaseHere' in func_src(html, 'taxiPaintHint')
      and 'v291HotelBase' in func_src(html, 'jbTaxiOrigin') and 'jbTaxiGeocode' in func_src(html, 'jbTaxiOrigin')
      and 'v215CcNow' in func_src(html, 'v215HtmlCard') and 'v291tips.sort' in func_src(html, 'v215HtmlCard')
      and 'v291rentOrder.sort' in func_src(html, 'v215HtmlRent') and "v291SrcBarHtml('rent')" in html and "v291SrcBarHtml('card')" in html)
check('⑨ 커뮤니티 — #v291CommBaseBar 필터 바(호텔/내 위치/전체) · v276PaintFeed 도시 필터 · 글쓰기 칸 도시 프리필(v291CommPrefillCity) · v276OpenCommunity 훅',
      'id="v291CommBaseBar"' in html and 'v291CommFilterCity' in func_src(html, 'v276PaintFeed')
      and 'v291OnCommunityOpen' in func_src(html, 'v276OpenCommunity') and 'v291CommPrefillCity' in func_src(html, 'v276ShowPanel')
      and 'data-v291-commfilter="all"' in func_src(html, 'v291PaintCommBar') and 'data-v291-src="gps"' in func_src(html, 'v291PaintCommBar'))
check('⑨ +steering 도구 — 현지 택배(v229ParCcNow·v215HtmlParcel) · 약국·긴급(v215NumCcNow EU·v215HtmlPharmNum) · 전압·콘센트(v215CcNow·v215HtmlPlug) · 환율(v291BaseCur → fxLocalCur·v215HtmlFx) · AI 코스(v229CourseDest 숙소 최우선·v215HtmlCourse) · AI 도슨트(라이브 프롬프트에 오늘의 숙소 도시·국가) · 내 취향 스팟/추천 숙소 TOP5(v218Locate·v291V218PlaceFromHotel·v218SpotsAfter/HotelsAfter·v291RefreshV218)',
      "v291SrcBarHtml('parcel')" in html and "v291SrcBarHtml('plug')" in html and "v291SrcBarHtml('pharmNum')" in html
      and 'v291BaseCur' in func_src(html, 'fxLocalCur') and "v291SrcBarHtml('fx')" in html and 'v291BaseCur' in func_src(html, 'v291BaseCur')
      and 'v291HotelBase' in func_src(html, 'v229CourseDest') and "v291SrcBarHtml('course')" in html
      and 'Location context: the traveler is staying near' in html and 'v291HotelBase' in func_src(html, 'aiTravelPhotoPrompt')
      and "v215lm === 'docent'" in func_src(html, 'aiTravelPhotoPrompt')
      and 'v291V218PlaceFromHotel' in func_src(html, 'v218Locate') and 'v291V218PlaceFromHotel' in func_src(html, 'v218SpotsAfter')
      and 'v291V218PlaceFromHotel' in func_src(html, 'v218HotelsAfter') and 'v291RefreshV218' in func_src(html, 'v291RefreshAll'))
check('⑨ 📍 내 현재 위치 토글 — v291SrcBarHtml(hotel/gps) 공통 바 · data-v291-src 클릭 위임 → v291SetGeoMode → v291RefreshAll(열린 도구·택시·맛집후기·커뮤니티 갱신)',
      "data-v291-src=\"hotel\"" in func_src(html, 'v291SrcBarHtml') and "data-v291-src=\"gps\"" in func_src(html, 'v291SrcBarHtml')
      and 'data-v291-src' in html and 'v291SetGeoMode(src === \'gps\' ? \'gps\' : \'hotel\')' in html
      and 'v291RefreshV218' in func_src(html, 'v291RefreshAll') and 'v285FoodRetarget' in func_src(html, 'v291RefreshAll'))

try:
    B_H = r'''
var __ls = {};
var localStorage = { getItem:function(k){ return __ls[k] == null ? null : __ls[k]; }, setItem:function(k,v){ __ls[k] = String(v); } };
function toast(m){ return m; }
function v215T(k){ return k; }
function v215UiLang(){ return 'ko'; }
function v169TodayHotel(){ return __today; }
var __today = { hotel:{ id:'h1', day:1, name:'Grande Centre Point', addr:'300 Sukhumvit Rd, Klong Tan, Bangkok 10110, Thailand', phone:'+66 2 123 4567', date:'2027-03-01', lat:13.7373, lon:100.5604 } };
function v285FoodCityFromText(t){ return /bangkok|방콕/i.test(String(t || '')) ? 'Bangkok' : ''; }
function v285FoodCityKey(c){ return /bangkok|방콕/i.test(String(c || '')) ? 'bangkok' : ''; }
function v285FoodCityName(k){ return k === 'bangkok' ? 'Bangkok' : k; }
function v285FoodCachedCity(){ return ''; }
function v285FoodGeoCc(){ return 'KR'; }
function v285FoodCityFromCc(cc){ return cc === 'KR' ? 'Seoul' : ''; }
function v291RefreshAll(){ __ref++; return true; }
var __ref = 0;
''' + var_line('V291_GEO_MODE_KEY').replace('  var ', 'var ') + var_line('V291_CITY_CC').replace('  var ', 'var ') + var_line('V291_CITY_LATLON').replace('  var ', 'var ') + var_line('V291_AIR_CC').replace('  var ', 'var ') + var_line('V291_PHONE_CC').replace('  var ', 'var ') + var_line('V291_TEXT_CC').replace('  var ', 'var ') + var_line('V291_EU_SET').replace('  var ', 'var ') + var_line('V291_CC_CUR').replace('  var ', 'var ') + \
    'function v291T(k){ return String(k); }' + func_src(html, 'v291Esc') + func_src(html, 'v291CcName') + func_src(html, 'v291CcFromText') + func_src(html, 'v291CcFromPhone') + func_src(html, 'v291CcOfHotel') + \
    func_src(html, 'v291GeoMode') + func_src(html, 'v291HotelBase') + func_src(html, 'v291BaseCc') + func_src(html, 'v291EuCc') + func_src(html, 'v291GroupCc') + func_src(html, 'v291BaseCur') + \
    func_src(html, 'v291SetGeoMode') + func_src(html, 'v291SrcBarHtml') + func_src(html, 'v291V218PlaceFromHotel') + func_src(html, 'v291CommFilterCity') + \
    func_src(html, 'v215CcNow') + func_src(html, 'v215NumCcNow') + func_src(html, 'v215KickCcNow') + \
    r'''
function v229NormCc(cc, map){ cc = String(cc || '').toUpperCase(); if(map && map[cc]) return cc; if(__eu[cc] && map && map.EU) return 'EU'; return ''; }
var __eu = { FR:1, DE:1, IT:1, ES:1, GB:1, NL:1, AT:1, BE:1, PT:1, GR:1, FI:1, IE:1 };
var V229_DELIVERY = { TH:1, JP:1, VN:1, TW:1, KR:1, SG:1, US:1, EU:1, PH:1, ID:1, MY:1, CN:1, AU:1 };
var V229_PARCEL = { TH:1, JP:1, VN:1, TW:1, KR:1, SG:1, US:1, EU:1, PH:1, ID:1, MY:1, CN:1, AU:1 };
var V215_KICK = { TH:1, JP:1, VN:1, TW:1, KR:1, SG:1, HK:1, MY:1, ID:1, PH:1, MO:1, US:1, EU:1, AU:1, CN:1 };
function taxiHere(){ return 'KR'; }
function sosFind(cc){ return ({ TH:1, JP:1, VN:1, TW:1, CN:1, PH:1, SG:1, US:1, EU:1, KR:1 })[cc] ? { code:cc } : null; }
var v215NumCc = '', v215KickCc = '', v229DelCc = '', v229ParCc = '';
''' + func_src(html, 'v229DelCcNow') + '\n' + func_src(html, 'v229ParCcNow') + '\n' + func_src(html, 'v215NumCcNow') + r'''
var out = {};
out.mode0 = v291GeoMode();
out.base = v291HotelBase();
out.cc = v291BaseCc();
out.cur = v291BaseCur();
out.v218 = v291V218PlaceFromHotel();
out.commCity = v291CommFilterCity();
out.ccNow = v215CcNow();
out.numCc = v215NumCcNow();
out.del = v229DelCcNow();
out.par = v229ParCcNow();
out.kick = v215KickCcNow();
out.bar = v291SrcBarHtml('test');
v291SetGeoMode('gps');
out.mode1 = v291GeoMode();
out.baseGps = v291HotelBase();
out.ccGps = v291BaseCc();
out.ccNowGps = v215CcNow();
out.commCityGps = v291CommFilterCity();
out.barGps = v291SrcBarHtml('test');
__today = null; v291SetGeoMode('hotel');
out.baseNoHotel = v291HotelBase();
__today = { hotel:{ id:'h2', day:1, name:'Hotel Paris', addr:'10 Rue de Rivoli, Paris, France', phone:'+33 1 23 45 67', date:'2027-03-01', lat:48.8566, lon:2.3522 } };
out.frBase = v291HotelBase();
out.frCc = v291BaseCc();
out.frCur = v291BaseCur();
out.frNum = v215NumCcNow();
out.frDel = v229DelCcNow();
out.frPar = v229ParCcNow();
out.frKick = v215KickCcNow();
JSON.stringify(out);
'''
    qbase = json.loads(quickjs.Context().eval(B_H))
except Exception as exc:  # noqa: BLE001
    print('  quickjs(base) 오류:', str(exc)[:400]); qbase = {}
bb = qbase.get('base') or {}
check('quickjs: ⑨ 호텔 모드 — 숙소 Bangkok: city Bangkok · cc TH · lat/lon 13.7373/100.5604 · baseCur THB · 내 취향 스팟 기준 \'Bangkok (latitude …, longitude …)\' · 커뮤니티 필터 bangkok',
      qbase.get('mode0') == 'hotel' and bb.get('city') == 'Bangkok' and bb.get('cc') == 'TH'
      and abs((bb.get('lat') or 0) - 13.7373) < 1e-6 and abs((bb.get('lon') or 0) - 100.5604) < 1e-6
      and qbase.get('cur') == 'THB' and (qbase.get('v218') or {}).get('src') == 'hotel' and (qbase.get('v218') or {}).get('lat') == 13.7373
      and qbase.get('commCity') == 'bangkok' and qbase.get('ccNow') == 'TH' and qbase.get('numCc') == 'TH'
      and qbase.get('del') == 'TH' and qbase.get('par') == 'TH' and qbase.get('kick') == 'TH', str(bb)[:200])
check('quickjs: ⑨ 📍 내 현재 위치(gps) 로 전환 — v291HotelBase null · v291BaseCc \'\' · v215CcNow 는 taxiHere(GPS) KR · 커뮤니티 필터 GPS 기준 폴백 · srcbar [오늘의 숙소] 비활성/[내 위치] on',
      qbase.get('mode1') == 'gps' and qbase.get('baseGps') is None and qbase.get('ccGps') == ''
      and qbase.get('ccNowGps') == 'KR' and qbase.get('commCityGps') == 'Seoul' and 'data-v291-src="gps"' in qbase.get('barGps', '')
      and 'v291srcbtn on" data-v291-src="gps"' in qbase.get('barGps', '').replace('class="', ''), str({k: qbase.get(k) for k in ['mode1','ccNowGps','commCityGps','bar']})[:220])
check('quickjs: ⑨ 숙소 없으면 hotel 모드여도 null/GPS 폴백 · 유럽(Paris) 숙소 — cc FR · EUR · 약국번호/택배/킥보드 EU 매핑',
      qbase.get('baseNoHotel') is None and (qbase.get('frBase') or {}).get('cc') == 'FR' and (qbase.get('frBase') or {}).get('city') == 'Paris' or 'Paris' in str((qbase.get('frBase') or {}).get('city'))
      and qbase.get('frCur') == 'EUR' and qbase.get('frNum') == 'EU' and qbase.get('frDel') == 'EU' and qbase.get('frPar') == 'EU' and qbase.get('frKick') == 'EU',
      str({k: qbase.get(k) for k in ['frBase','frCur','frNum','frDel','frPar','frKick']})[:240])

tr = {}
for mline in re.finditer(r"^    (\w+):\{(.*?)\},?\s*$", cut('  var V291_T = {', '  };', html), re.M):
    tr[mline.group(1)] = dict(re.findall(r"(ko|en|ja|zh|th|vi|es):'([^']*)'", mline.group(2)))
need_291 = ['tabTrip', 'tabTranslator', 'tabCommunity', 'tabTripAria', 'tabTrAria', 'tabCommAria', 'ocrTimeout', 'ocrReadingMulti', 'ocrReadDoneMulti', 'whyFlight', 'srcHotel', 'srcGps', 'srcAll']
missing_291 = [k for k in need_291 if not tr.get(k) or not all(tr[k].get(l) for l in LANGS)]
bad_291 = [k for k in tr for l in LANGS[1:] if HANGUL.search(tr[k].get(l, ''))]
check('V291_T 신규 문구(탭·스와이프·OCR 타임아웃·기준 토글 등) 7개 국어 완비 · 비한국어 한글 0건',
      not missing_291 and not bad_291, str(missing_291[:4] + bad_291[:2]))

print('\n' + '=' * 70)
if fails:
    print('v291 실패 %d / %d' % (len(fails), checks[0]))
    for f in fails:
        print(' -', f)
    sys.exit(1)
print('v291 %d개 검사 전부 통과 ✅' % checks[0])
