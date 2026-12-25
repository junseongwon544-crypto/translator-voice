# -*- coding: utf-8 -*-
"""v203 검사 — ① Play 배포판 PRO 마크 유지(가격표만 숨김) ② 숙소·항공권 안 출발편/리턴편 간편 등록
③ 모달 맨 위 정리(옛 안내 문구 삭제 · 🔔 알림 배너를 맨 위로)

준 요청(2026-12-18)
  ① "심사용에 가격 붙으면 안 되는 거야? 난 지금 프로마크 붙은 게 더 나은 것 같아"
       → 앱(jbPlayApp)에서는 가격표(3,800·9,900·14,900·30,000원)·결제 버튼·외부 APK 링크는 계속 숨기고
         PRO 배지/마크는 그대로 + 'PRO · 지금은 무료 체험 중!' 알약(#proPlayBadge)
       → 웹은 예전 그대로 요금제 카드가 보인다
  ② "🏨 숙소 · 항공권 모달 안에도 항공권 등록(출발편 / 리턴편 분리) 섹션, 기본은 접어 두기 ·
      편명 + 출발 날짜를 저장하면 v202 항공권 목록·FlightAlertWorker 지연·결항 알림 대상에 연동"
       → #v203FlightCard (기본 접힘) · #v203OutFlight/#v203OutDate · #v203RetFlight/#v203RetDate
       → 저장: 출발편 = jb173b.ticketSave, 리턴편 = jb179.returnSave(모드는 되돌림) + v202SyncFlightAlerts
  ③ "모달 맨 위 옛 안내 문구를 지우고, 숙소 등록 칸에 잘못 들어간 🔔 배너를 맨 위로"
       → #stayHint 삭제 · #v202FlightNotice 가 모달 맨 위(🎫 항공권 등록 위)

  python3 tests/v203_play_pro_badge_quickflight.py [index.html 경로]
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
checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-58s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-58s %s' % (name, detail))


def _brace_src(src, needle):
    i = src.find(needle)
    if i < 0:
        return ''
    j = src.find('{', i)
    depth, k, in_str = 0, j, None
    while k < len(src):
        c = src[k]
        if in_str:
            if c == '\\':
                k += 2
                continue
            if c == in_str:
                in_str = None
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
    return _brace_src(src, 'function ' + name + '(')


def block(a, b, src=None, start=0):
    src = html if src is None else src
    i = src.find(a, start)
    if i < 0:
        return ''
    j = src.find(b, i)
    return src[i:] if j < 0 else src[i:j + len(b)]


def dict_langs(key):
    """v164T 사전에서 key 의 7개 국어 값을 꺼낸다"""
    m = re.search(r'\n\s{4}' + re.escape(key) + r':\{([^\n]*?)\},', html)
    if not m:
        return {}
    out = {}
    for lang in LANGS:
        mm = re.search(r"(?:^|[\{,])\s*" + lang + r":'((?:[^'\\]|\\.)*)'", m.group(1))
        if mm:
            out[lang] = mm.group(1)
    return out


STAY = block('<div id="stayModal"', '<!-- ==== /v174 🏨 숙소 · 항공권')
PRO_MODAL = block('<div class="promodal" id="proModal"', '<div class="promodal" id="packModal"')

print('v203 검사 —', path)

# ======================================================================
# ① Play 배포판 — PRO 마크는 살리고 가격표만 숨긴다
# ======================================================================
print('\n[① Play 배포판 PRO 마크 유지 · 가격표만 숨김]')
check('js: jbPlayApp · jbPlayFreePaint 그대로', 'function jbPlayApp(' in html and 'function jbPlayFreePaint(' in html)
FREE = func_src(html, 'jbPlayFreePaint')
check('js: 가격표·결제·외부 APK 6칸을 계속 숨긴다 (v352: proChargeNote · proFreeNote 추가)',
      "var ids = ['proPlans', 'proPlanHead', 'proSubPayBtn', 'proDlLink', 'proChargeNote', 'proFreeNote'];" in FREE
      and FREE.count('el.hidden = true') >= 1, 'proPlans · proPlanHead · proSubPayBtn · proDlLink · proChargeNote · proFreeNote')
check('js: PRO 마크를 되살리는 jbPlayProMarksPaint 를 부른다',
      'function jbPlayProMarksPaint(' in html and 'jbPlayProMarksPaint();' in FREE)
MARKS = func_src(html, 'jbPlayProMarksPaint')
check('js: PRO 배지 선택자(.p168pro · .v175pro · .v178fpro · .ppbadge)',
      all(s in MARKS for s in ['.p168pro', '.v175pro', '.v178fpro', '.ppbadge']))
check('마크업: #proPlayBadge 알약 (PRO + 무료 체험 중)',
      'id="proPlayBadge"' in PRO_MODAL and 'class="v203propill">PRO<' in PRO_MODAL
      and 'id="proPlayBadgeTx"' in PRO_MODAL)
check('마크업: 웹에서는 숨김 (hidden 기본값)',
      re.search(r'class="v203probadge" id="proPlayBadge" hidden', PRO_MODAL) is not None)
NOTICE = func_src(html, 'proTrialNoticePaint')
check('js: 앱에서만 보인다 (pbadge.hidden = !jbPlayApp())', 'pbadge.hidden = !jbPlayApp();' in NOTICE)
check('js: 알약 글자는 7개 국어 사전', 'proPlayBadgeTx' in NOTICE
      and all(dict_langs('proPlayBadgeTx').get(l) for l in LANGS), str(sorted(dict_langs('proPlayBadgeTx'))))
check('가격표 글자는 웹용으로 그대로 남아 있다 (앱 화면에서만 가림)',
      all(p in html for p in ['3,900원', '19,900원', '28,000원']))
check('css: PRO 알약 스타일', '.v203probadge{' in html and '.v203propill{' in html
      and '.v203probadge[hidden]{display:none}' in html)

# 실행 — 앱 모드에서 가격표 4칸은 숨고, PRO 배지는 보인다
RUN_PRE = """
var hidden = {}, marksRevived = 0;
function fakeEl(id){ return { id:id, hidden:false, style:{display:''}, textContent:'' }; }
var E = { proPlans:fakeEl('proPlans'), proPlanHead:fakeEl('proPlanHead'),
          proSubPayBtn:fakeEl('proSubPayBtn'), proDlLink:fakeEl('proDlLink'),
          proChargeNote:fakeEl('proChargeNote'), proFreeNote:fakeEl('proFreeNote') };
var MARK = fakeEl('mark'); MARK.hidden = true;      // 어딘가에서 숨겨져 있어도 되살아나야 한다
var document = { querySelectorAll:function(){ return [MARK]; },
                 getElementById:function(id){ return E[id] || null; } };
function $(id){ return E[id] || null; }
var AND = {};                                       // 앱(Play 배포판) 안
var out = {};
"""
RUN_TAIL = """
jbPlayFreePaint();
var allHidden = true;
for(var k in E){ if(!E[k].hidden) allHidden = false; }
out.allHidden = allHidden;
out.marksRevived = (MARK.hidden === false);
out.prices = [E.proPlans.hidden, E.proPlanHead.hidden, E.proSubPayBtn.hidden, E.proDlLink.hidden, E.proChargeNote.hidden, E.proFreeNote.hidden];
JSON.stringify(out);
"""
try:
    c = quickjs.Context()
    c.eval(RUN_PRE + func_src(html, 'jbPlayApp') + func_src(html, 'jbPlayProMarksPaint')
           + func_src(html, 'jbPlayFreePaint') + RUN_TAIL)
    r = json.loads(c.eval('JSON.stringify(out)'))
    check('run: 가격표·결제·APK·가격 안내 칸 6개 모두 숨김 (v352)', r['allHidden'] is True, str(r['prices']))
    check('run: PRO 배지는 숨기지 않고 되살린다', r['marksRevived'] is True)
except Exception as e:                              # noqa: BLE001
    check('run: Play 가림 실행', False, str(e)[:160])

# ======================================================================
# ② 숙소·항공권 안 출발편 / 리턴편 간편 등록 (기본 접힘)
# ======================================================================
print('\n[② 숙소·항공권 안 출발편 · 리턴편 간편 등록]')
check('마크업: #v203FlightCard 카드', 'id="v203FlightCard"' in STAY and '✈️ 항공권 간편 등록' in STAY)
check('마크업: 기본은 접힘 (본문 hidden · aria-expanded=false)',
      'id="v203FlightBody" hidden' in STAY
      and re.search(r'id="v203FlightFold" aria-expanded="false"', STAY) is not None)
check('마크업: 접힌 줄에 지금 등록된 편명이 보인다', 'id="v203FlightLine"' in STAY)
check('마크업: 출발편 편명 · 날짜 칸', 'id="v203OutFlight"' in STAY and 'id="v203OutDate"' in STAY
      and '🛫 출발편' in STAY)
check('마크업: 리턴편 편명 · 날짜 칸', 'id="v203RetFlight"' in STAY and 'id="v203RetDate"' in STAY
      and '🛬 리턴편' in STAY)
check('마크업: 저장 단추', 'id="v203FlightSave"' in STAY and '💾 저장 · 지연·결항 알림 대상' in STAY)
check('자리: 🎫 항공권 등록 카드 다음 · 🏨 숙소 등록 카드 앞',
      STAY.find('id="vaultCardTicket"') < STAY.find('id="v203FlightCard"') < STAY.find('id="vaultCardHotel"'))
check('카드에 PRO 마크 (기능 자체의 배지)', 'id="v203FlightCard"' in STAY
      and '✈️ 항공권 간편 등록</span><span class="p168pro">PRO</span>' in STAY.replace('\n', ''))
fold = func_src(html, 'v203FqFoldSet')
check('js: 접기/펴기 (본문 hidden · aria-expanded)', 'body.hidden = !on;' in fold
      and "btn.setAttribute('aria-expanded', on ? 'true' : 'false')" in fold)
SAVE = func_src(html, 'v203QuickFlightSave')
check('js: 출발편은 금고 항공권(jb173b.ticketSave)에 저장', 'jb173b.ticketSave({ flight:outF, date:outD })' in SAVE)
check('js: 리턴편은 v179 리턴 티켓(jb179.returnSave)에 저장', 'jb179.returnSave({ flight:retF, date:retD })' in SAVE)
check('js: 리턴편을 넣어도 앱 모드는 그대로 되돌린다', 'jb179.setReturnMode(prevMode, true)' in SAVE)
check('js: 저장하면 앱 알림 목록도 갱신 (FlightAlertWorker)', 'v202SyncFlightAlerts()' in SAVE)
check('js: 편명·날짜 짝이 안 맞으면 안내하고 멈춘다',
      '출발편 출발 날짜를 같이 넣어 주세요' in SAVE and '리턴편 편명을 같이 넣어 주세요' in SAVE
      and '편명을 넣어 주세요' in SAVE)
check('js: 모달을 열 때 지금 등록된 편명을 채운다', 'if(typeof v203FqFill === \'function\') v203FqFill();' in html)
check('js: window.jb203 로도 부를 수 있다', 'window.jb203 = {' in html and 'save:v203QuickFlightSave' in html)

# 실행 — 저장 흐름
RUN2_PRE = """
var saved = { out:null, ret:null, sync:0, modeRestore:null };
var EL = {};
function mk(id){ if(!EL[id]) EL[id] = { id:id, value:'', textContent:'', hidden:false, style:{display:''} }; return EL[id]; }
var document = { getElementById:function(id){ return mk(id); } };
var window = {
  jb173b:{ ticketSave:function(o){ saved.out = o; }, ticketPaint:function(){} },
  jb179:{ tickets:function(){ return { outbound:saved.out, ret:saved.ret }; },
          isReturnMode:function(){ return false; },
          returnSave:function(o){ saved.ret = o; },
          setReturnMode:function(v, silent){ saved.modeRestore = [v, silent]; } }
};
var v202SyncFlightAlerts = function(){ saved.sync++; };
var out = {};
"""
RUN2_TAIL = """
function setv(id, v){ mk(id).value = v; }
out.empty = v203QuickFlightSave();
setv('v203OutFlight', 'ke660');
out.noDate = v203QuickFlightSave();
setv('v203OutDate', ''); setv('v203RetFlight', 'KE661');
out.retNoDate = v203QuickFlightSave();
setv('v203OutFlight', 'ke660'); setv('v203OutDate', '2027-03-01');
setv('v203RetFlight', 'ke661'); setv('v203RetDate', '2027-03-09');
out.both = v203QuickFlightSave();
out.savedOut = saved.out; out.savedRet = saved.ret;
out.mode = saved.modeRestore; out.sync = saved.sync;
out.line = mk('v203FlightLine').textContent;
JSON.stringify(out);
"""
try:
    c2 = quickjs.Context()
    src = ''.join(func_src(html, n) for n in
                  ['v203FqEl', 'v203FqVal', 'v203FqNorm', 'v203FqDate', 'v203FqTickets',
                   'v203FqLinePaint', 'v203FqFill', 'v203FqToast', 'v203QuickFlightSave'])
    c2.eval(RUN2_PRE + src + RUN2_TAIL)
    r2 = json.loads(c2.eval('JSON.stringify(out)'))
    check('run: 편명이 비면 저장하지 않는다', r2['empty'] is False and r2['noDate'] is False
          and r2['retNoDate'] is False)
    check('run: 출발편이 금고 항공권으로 (편명 대문자 · 날짜)',
          r2['savedOut'] == {'flight': 'KE660', 'date': '2027-03-01'}, str(r2['savedOut']))
    check('run: 리턴편이 리턴 티켓으로', r2['savedRet'] == {'flight': 'KE661', 'date': '2027-03-09'},
          str(r2['savedRet']))
    check('run: 앱 모드는 조용히 원래대로', r2['mode'] == [False, True], str(r2['mode']))
    check('run: 저장하면 알림 목록 동기화 1회', r2['sync'] == 1, str(r2['sync']))
    check('run: 접힌 줄에 두 편명이 보인다', 'KE660' in r2['line'] and 'KE661' in r2['line'], r2['line'])
except Exception as e:                              # noqa: BLE001
    check('run: 간편 등록 저장', False, str(e)[:160])

# ======================================================================
# ③ 모달 맨 위 정리 — 옛 안내 문구 삭제 · 🔔 배너를 맨 위로
# ======================================================================
print('\n[③ 모달 맨 위 — 옛 안내 문구 삭제 · 🔔 알림 배너 이동]')
check('옛 안내 문구(#stayHint) 삭제 — 화면에도, 연결 코드에도 없다', 'id="stayHint"' not in html
      and "txt('stayHint'" not in html)
check('🔔 알림 배너는 모달 맨 위 (🎫 항공권 등록 위)', 0 <= STAY.find('id="v202FlightNotice"')
      < STAY.find('id="vaultCardTicket"'))
check('🔔 배너는 숙소 등록 카드 안에 없다', STAY.find('id="v202FlightNotice"') < STAY.find('id="vaultCardHotel"'))
check('🔔 배너 문구·✕ 닫기 그대로', '✈️ 항공권을 등록하면 지연·결항 시 자동으로 알림을 받을 수 있어요.' in STAY
      and 'id="v202FlightNoticeX"' in STAY)
check('🔔 닫힘 저장 그대로', "JB202_FLIGHT_NOTE_KEY = 'jb202_flight_notice_closed_v1'" in html)

# ======================================================================
# ④ 버전 · 파일
# ======================================================================
print('\n[④ 버전 · 파일]')
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
check('versionCode 355', vc is not None and int(vc.group(1)) == 355, vc.group(1) if vc else '')
vn = re.search(r'versionName\s*=\s*"([\d.]+)"', GRADLE_TXT)
check('versionName 1.0.155', vn is not None and vn.group(1) == '1.0.155', vn.group(1) if vn else '')
check('푸터 1.0.155', '<div class="footver">June bee Version 1.0.155</div>' in html
      and 'June bee Version 1.0.4' not in html)
if os.path.exists(ASSETS):
    check('assets/index.html 과 바이트 동일', open(ASSETS, 'rb').read() == open(path, 'rb').read())
else:
    check('assets/index.html 과 바이트 동일', False, '없음')

blocks = re.findall(r'<script>(.*?)</script>', html, re.S)
ok_js = True
for b in blocks:
    try:
        esprima.parseScript(b)
    except Exception as e:                          # noqa: BLE001
        ok_js = False
        print('   js 구문 오류:', str(e)[:160])
check('js 문법 (esprima) 전 블록', ok_js, '%d 블록' % len(blocks))

print('\n%s %d/%d — %s' % ('FAILED' if fails else 'ALL OK',
                           checks[0] - len(fails), checks[0], ', '.join(fails) if fails else ''))
sys.exit(1 if fails else 0)
