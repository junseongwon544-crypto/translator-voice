# -*- coding: utf-8 -*-
"""v210 검사 — 🚇 숙소 막차 노선: 🧭 일반 경로 버튼 제거 · 구글 지도 '마지막(막차)' + 기차·버스·지하철·트램 모두 켜짐

준 요청(2026-12-18)
  ① #lastTrainModal #ltQuickBox 에서 `🧭 구글 지도로 경로 검색`(v209 ltOpenQuickRoute) 버튼을 없애고
     `🌙 막차 노선 보기` 버튼 하나만 남긴다
  ② ltNightRouteUrl 의 구글 지도 data= 를 마지막(막차) 출발 규격으로 바꾼다
       data=!4m10!4m9!2m7!5e0!5e1!5e2!5e3!6e2!7e2!8j<현지 벽시계 초>!3e3
         5e0 버스 · 5e1 지하철 · 5e2 기차 · 5e3 트램 = 선호 수단 모두 켜짐
         6e2 = Last available(마지막·막차) 출발 (기존 6e0 = 일반 출발 시각)
         !8j = Unix UTC 가 아니라 현지 날짜·시각을 UTC 로 읽은 초
               Math.floor(Date.UTC(y, mo - 1, d, 23, 0, 0) / 1000)
         3e3 = 대중교통
  ③ versionCode 248 / versionName 1.0.103 · 7개 국어 · index.html == assets/index.html

  python3 tests/v210_last_train_default.py [index.html 경로]
"""
import datetime as _DT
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
GRADLE_TXT = open(os.path.join(ROOT, 'android', 'app', 'build.gradle.kts'), encoding='utf-8').read()

checks = [0]
fails = []
LANGS = ['en', 'ja', 'zh', 'th', 'vi', 'es']
ALL_LANGS = ['ko'] + LANGS
HANGUL = re.compile(r'[가-힣]')


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-64s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-64s %s' % (name, detail))


def block(a, b, src=None, start=0):
    src = html if src is None else src
    i = src.find(a, start)
    if i < 0:
        return ''
    j = src.find(b, i)
    if j < 0:
        return src[i:]
    return src[i:j + len(b)]


def brace_from(src, i):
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
            k += 1
            continue
        if in_blk:
            if c == '*' and n == '/':
                in_blk = False
                k += 2
                continue
            k += 1
            continue
        if in_str:
            if c == '\\':
                k += 2
                continue
            if c == in_str:
                in_str = None
            k += 1
            continue
        if c == '/' and n == '/':
            in_line = True
            k += 2
            continue
        if c == '/' and n == '*':
            in_blk = True
            k += 2
            continue
        if c in '\'"`':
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
    i = src.find('function ' + name + '(')
    if i < 0:
        return ''
    return brace_from(src, i)


print('v210 검사 —', path)

# ======================================================================
# ① 버전 · 파일
# ======================================================================
print('\n[① 버전 · 파일]')
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([\d.]+)"', GRADLE_TXT)
check('gradle versionCode 303', vc is not None and int(vc.group(1)) == 303, vc.group(1) if vc else '')
check('gradle versionName 1.0.103', vn is not None and vn.group(1) == '1.0.103', vn.group(1) if vn else '')
check('푸터 1.0.103', '<div class="footver">June bee Version 1.0.103</div>' in html)
check('여행비서 버전 표기 1.0.103', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.103<', html) is not None)
check('appVersion 7개 국어 = 1.0.103',
      re.search(r"appVersion:\{ko:'June bee Version 1\.0\.103'[^}]*es:'June bee Version 1\.0\.103'\}", html) is not None)
check('1.0.8 · 1.0.9 잔존 0', '1.0.8' not in html.replace('1.0.103', '') and '1.0.9' not in html.replace('1.0.103', ''))
check('v210 공지 카드 7개 국어', html.count('✨ June bee v210') == 7, str(html.count('✨ June bee v210')))
check('v209·v208·v207·v206·v205 공지 카드 유지 7개 국어',
      all(html.count('✨ June bee ' + v) == 7 for v in ('v205', 'v206', 'v207', 'v208', 'v209')))
if os.path.exists(ASSETS):
    check('assets/index.html 과 바이트 동일', open(ASSETS, 'rb').read() == open(path, 'rb').read())
else:
    check('assets/index.html 과 바이트 동일', False, '없음')

blocks = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js = True
for bi, b in enumerate(blocks):
    try:
        esprima.parseScript(b)
    except Exception as e:
        ok_js = False
        print('     esprima block %d:' % bi, str(e)[:160])
check('esprima — 모든 <script>', ok_js, '스크립트 %d블록' % len(blocks))

# ======================================================================
# ② 블록 · 7개 국어 사전
# ======================================================================
LT_MK = block('<div id="lastTrainModal"', '<!-- ==== /v168 🚇 숙소 막차 ==== -->')
LT_JS = block('  /* ---- 15 🚇 숙소 막차 카운트다운 ---- */', '  /* ---- 16 ⛈️ 비 올 때 실내 피신처')
V209_JS = block('  /* ==== v209 🚦 신호등 요약 · 🗺️ 지도 팝업', '  /* ==== /v209 ==== */')
CSS = html[html.index('<style>'):html.index('</style>')]
_vs = html.find('var V160_T = {')
_ve = html.find('\n\n\n  };', _vs)
DICT_SRC = html[_vs:_ve + len('\n\n\n  };')] if _vs >= 0 and _ve > _vs else ''
D = dict(re.findall(r'\n    ([A-Za-z0-9_]+):\{([^\n]*)\}', DICT_SRC))

print('\n[② 7개 국어]')
check('사전 키 v210NightHint', 'v210NightHint' in D)
check('사전 키 v209NightRoute 유지', 'v209NightRoute' in D)
check('🧭 일반 경로 사전 키(v209GoRoute) 제거', 'v209GoRoute' not in D)
check('v210NightHint 7개 국어 · 비한국어 한국어 0건',
      all(re.search(r"(?:^|, )%s:'((?:[^'\\]|\\.)*)'" % L, D.get('v210NightHint', '')) for L in ALL_LANGS)
      and not any(HANGUL.search(re.search(r"%s:'([^']*)'" % L, D['v210NightHint']).group(1)) for L in LANGS))
check('v210NightHint — 마지막(막차) 출발·수단 모두 안내', '마지막(막차) 출발' in D.get('v210NightHint', ''))

for L in ALL_LANGS:
    m = re.search(r"(?:^|, )%s:'([^']*)'" % L, D.get('v209NightRoute', ''))
    check('v209NightRoute.%s 에 「밤 11시/11 PM/23:00」 없음' % L,
          bool(m) and not re.search(r'밤 11시|11 PM|23:00|오후 ?11', m.group(1)), m.group(1) if m else '')
    if L != 'ko' and m:
        check('v209NightRoute.%s 한국어 0건' % L, not HANGUL.search(m.group(1)), m.group(1)[:40])

cards = re.findall(r'✨ June bee v210 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v210 공지 카드 7장 추출', len(cards) == 7, str(len(cards)))
check('v210 공지 비한국어 6장 한국어 0건', not [c[:20] for c in cards[1:] if HANGUL.search(c)],
      str([c[:16] for c in cards[1:] if HANGUL.search(c)][:3]))
check('v210 공지 — 막차·마지막 출발 안내', '마지막(막차)' in (cards[0] if cards else '')
      and '막차 노선 보기' in (cards[0] if cards else ''))

# ======================================================================
# ③ 🧭 버튼 제거 · 🌙 버튼 하나
# ======================================================================
print('\n[③ 🌙 막차 노선 버튼 하나]')
check('mk #ltQuickBox 가 출발지 카드 아래 · 상세 위',
      LT_MK.find('id="ltOriginCard"') < LT_MK.find('id="ltQuickBox"') < LT_MK.find('id="ltDetails"'))
QB = block('<div id="ltQuickBox">', '</div>', LT_MK)
check('mk #ltQuickBox 안 버튼 1개', QB.count('<button') == 1, str(QB.count('<button')))
check('mk 🌙 막차 노선 보기 버튼', 'id="ltNightBtn"' in QB and '🌙 막차 노선 보기' in QB)
check('mk 🧭 구글 지도로 경로 검색 제거 (문서 전체)', 'id="ltGoRouteBtn"' not in html
      and '🧭 구글 지도로 경로 검색' not in html)
check('mk 안내 한 줄 #ltNightHint', 'id="ltNightHint"' in QB and '구글 지도에서 마지막(막차) 출발로 열려요' in QB)
check('css 안내 줄 .ltnighthint', '.ltnighthint{' in CSS and 'html[data-theme="dark"] .ltnighthint{' in CSS)
check('js ltOpenQuickRoute 제거', 'function ltOpenQuickRoute(' not in html)
check('js ltWire 에 ltGoRouteBtn 없음', "v168El('ltGoRouteBtn')" not in func_src(LT_JS, 'ltWire'))
check('js ltWire 에 ltNightBtn 연결', "v168El('ltNightBtn')" in func_src(LT_JS, 'ltWire')
      and 'ltOpenNightRoute' in func_src(LT_JS, 'ltWire'))
check('js ltApplyLang — 🌙 버튼 · 안내 키',
      "txt('ltNightBtn', 'v209NightRoute'" in func_src(LT_JS, 'ltApplyLang')
      and "txt('ltNightHint', 'v210NightHint'" in func_src(LT_JS, 'ltApplyLang'))
check('js ltApplyLang — ltGoRouteBtn 없음',
      "txt('ltGoRouteBtn'" not in func_src(LT_JS, 'ltApplyLang'))

# ======================================================================
# ④ 구글 지도 마지막(막차) 규격
# ======================================================================
print('\n[④ 구글 지도 마지막(막차) 출발 규격]')
NR = func_src(V209_JS, 'ltNightRouteUrl')
NW = func_src(V209_JS, 'ltNightWallSec')
check('js ltNightRouteUrl 존재 · ltOpenNightRoute 가 호출', bool(NR) and 'ltNightRouteUrl()' in func_src(V209_JS, 'ltOpenNightRoute'))
check('js data=!4m10!4m9!2m7!5e0!5e1!5e2!5e3!6e2!7e2!8j',
      "'/data=!4m10!4m9!2m7!5e0!5e1!5e2!5e3!6e2!7e2!8j'" in NR, NR[-260:])
check('js 6e0(일반 출발) 잔존 0', '6e0!' not in NR)
check('js 3e3 대중교통', "!3e3'" in NR)
check('js 초 — ltNightWallSec(tz) 사용', 'ltNightWallSec(tz)' in NR)
check('js ltNightWallSec — Date.UTC(y, mo - 1, d, 23, 0, 0)/1000',
      'Date.UTC(y, mo - 1, d, 23, 0, 0)' in NW and '/ 1000' in NW, NW[:80])
check('js ltNightWallSec — 도시 시간대 현지 날짜(Intl timeZone)',
      'timeZone:tz' in NW and 'formatToParts' in NW)
check('js ltNightWallSec — 오프셋 보정 없음(벽시계 초)',
      'getTimezoneOffset' not in NW and 'off = ' not in NW)

# ======================================================================
# ⑤ quickjs — URL 생성 · 도시 날짜(Intl) · 폴백
# ======================================================================
print('\n[⑤ quickjs — 링크 실행]')
PRE = r'''
var LT_CITIES = { KR:{ name:'서울', tz:'Asia/Seoul' }, TH:{ name:'방콕', tz:'Asia/Bangkok' },
                  JP:{ name:'도쿄·오사카', tz:'Asia/Tokyo' } };
var ltOriginMode = 'auto', ltManualOrigin = null, ltCc = 'TH';
var ltOrigin = { lat:35.8617, lon:128.6100, src:'gps' };
var ltState = { origin:{ lat:35.8617, lon:128.6100 }, dest:{ lat:14.3531, lon:100.5681 }, place:'Sunday Ayothaya Hotel' };
var __now = new Date();
var __utcSec = Math.floor(Date.UTC(__now.getFullYear(), __now.getMonth(), __now.getDate(), 23, 0, 0) / 1000);
'''
BODY = r'''
var r = {};
r.utc_sec = __utcSec;
r.nointl = ltNightWallSec('Asia/Bangkok');
r.nointl_ok = (r.nointl === __utcSec);
ltCc = 'TH';
r.url_bkk = ltNightRouteUrl(1766541600);
ltCc = 'KR';
r.url_kr = ltNightRouteUrl(1766541600);
ltOriginMode = 'manual'; ltManualOrigin = { lat:13.7563, lon:100.5018, name:'BTS Asok' };
r.url_manual = ltNightRouteUrl();
ltOriginMode = 'auto';
r.sec_override = ltNightRouteUrl(0);
ltState = { origin:null, dest:null, place:'' };
r.url_empty = ltNightRouteUrl();
JSON.stringify(r);
'''
JS1 = PRE + func_src(V209_JS, 'ltNightWallSec') + func_src(V209_JS, 'ltNightRouteUrl') + BODY
res = {}
try:
    esprima.parseScript(JS1)
    res = json.loads(quickjs.Context().eval(JS1))
except Exception as exc:
    print('  실행 실패:', str(exc)[:300])

url = str(res.get('url_bkk') or '')
PREFIX = 'https://www.google.com/maps/dir/35.86170,128.61000/14.35310,100.56810/data='
check('run 좌표 출발/도착 + /data= 규격', url.startswith(PREFIX + '!4m10!4m9!2m7!5e0!5e1!5e2!5e3!6e2!7e2!8j'), url[:130])
check('run 끝이 !8j<초>!3e3', re.search(r'!8j1766541600!3e3$', url) is not None, url[-40:])
tail = url.split('!2m7', 1)[1] if '!2m7' in url else ''
items = [x for x in tail.split('!') if x]
check('run 2m7 안 항목 7개 (버스·지하철·기차·트램·마지막출발·7e2·8j)',
      items[:7] == ['5e0', '5e1', '5e2', '5e3', '6e2', '7e2', '8j1766541600'], str(items))
check('run 선호 수단 4개 다 켜짐 (5e0~5e3)', ['5e%d' % i for i in range(4)] == [x for x in items if x.startswith('5e')])
check('run 마지막(막차) 출발 6e2', '6e2' in items and '6e0' not in items)
check('run 마지막 출발 시각 7e2 · 8j', '7e2' in items and items[6].startswith('8j'))
check('run 도시는 링크에 영향 없음 (KR·TH 동일 규격)', url == str(res.get('url_kr') or ''))
check('run 출발지 직접 지정(BTS Asok) 좌표 반영', str(res.get('url_manual') or '').startswith(
      'https://www.google.com/maps/dir/13.75630,100.50180/14.35310,100.56810/data=!4m10!4m9!2m7'),
      str(res.get('url_manual') or '')[:100])
check('run 출발지·도착지 없으면 빈 문자열', res.get('url_empty') == '', str(res.get('url_empty'))[:40])
check('run !8j 는 override 초를 그대로 (0 도 허용)', str(res.get('sec_override') or '').endswith('!8j0!3e3'),
      str(res.get('sec_override') or '')[-30:])
check('run Intl 없을 때 폴백 — 오늘(UTC) 23:00 벽시계 초', res.get('nointl_ok') is True,
      '%s / %s' % (res.get('nointl'), res.get('utc_sec')))

# Intl 이 있는 기기 — 도시 현지 '오늘' 날짜를 쓴다 (UTC 날짜와 다를 수 있다)
MOCK = r'''
var __FAKE = { 'Asia/Bangkok':['2027','03','01'], 'Asia/Seoul':['2026','12','18'], 'Asia/Tokyo':['2027','03','01'] };
var Intl = { DateTimeFormat: function(loc, opt){
  var tz = (opt && opt.timeZone) || '';
  this.formatToParts = function(d){
    var p = __FAKE[tz] || ['2026','12','18'];
    return [ { type:'year', value:p[0] }, { type:'month', value:p[1] }, { type:'day', value:p[2] },
             { type:'literal', value:'-' }, { type:'literal', value:'-' } ];
  };
} };
var r = {};
r.bkk = ltNightWallSec('Asia/Bangkok');
r.seoul = ltNightWallSec('Asia/Seoul');
r.exp_bkk = Math.floor(Date.UTC(2027, 2, 1, 23, 0, 0) / 1000);
r.exp_seoul = Math.floor(Date.UTC(2026, 11, 18, 23, 0, 0) / 1000);
r.diff = r.exp_bkk - r.exp_seoul;
JSON.stringify(r);
'''
res2 = {}
try:
    esprima.parseScript(MOCK)
    res2 = json.loads(quickjs.Context().eval(func_src(V209_JS, 'ltNightWallSec') + MOCK))
except Exception as exc:
    print('  실행 실패(Intl):', str(exc)[:300])

check('run 도시 현지 날짜 사용 (방콕 2027-03-01 23:00 벽시계 초)', res2.get('bkk') == res2.get('exp_bkk'),
      '%s / %s' % (res2.get('bkk'), res2.get('exp_bkk')))
check('run 서울 2026-12-18 23:00 벽시계 초', res2.get('seoul') == res2.get('exp_seoul'),
      '%s / %s' % (res2.get('seoul'), res2.get('exp_seoul')))
_days = (_DT.date(2027, 3, 1) - _DT.date(2026, 12, 18)).days
check('run 날짜가 다르면 초도 그 날짜 차이만큼 (%d일)' % _days,
      (res2.get('bkk') or 0) - (res2.get('seoul') or 0) == _days * 86400,
      str((res2.get('bkk') or 0) - (res2.get('seoul') or 0)))

# 벽시계 초 vs 실제 UTC epoch — 23:00 현지 = UTC 로는 다른 시각
_now = _DT.datetime.now(_DT.timezone(_DT.timedelta(hours=9)))   # 브라우저(한국) 로컬 날짜 기준
_exp_wall = int(_DT.datetime(_now.year, _now.month, _now.day, 23, 0, 0, tzinfo=_DT.timezone.utc).timestamp())
check('run 폴백 초 = 오늘 23:00 을 UTC 로 읽은 값 (Python 대조)', res.get('nointl') == _exp_wall,
      '%s / %s' % (res.get('nointl'), _exp_wall))

# ======================================================================
print('\n%d개 검사 · 실패 %d개' % (checks[0], len(fails)))
if fails:
    print('실패:', ', '.join(fails))
    sys.exit(1)
print('v210 모든 검사 통과 ✅')
