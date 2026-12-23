# -*- coding: utf-8 -*-
"""v293 검사 — June bee v293 (1.0.138) 🚀 전환 성능 로그 + v290 실기기 버그 5건

  원원성 님 2026-12-21 요청 (v293)
   ① 번역기 → 비서 전환 구간별 ms 진단 배지 (performance.now · 구간별 ms · 탭 접힘 · 📋 최근 10회 원탭 복사 · jb293_perf_on 기본 ON)
   ② 여권(#vaultModal) · 항공권/숙소(#stayModal) · 입국 QR(#entryModal) [✕ 닫기] / [다음 →] 버튼 복원 (v215 옛 숨김 CSS 되살리기)
      + 스와이프 v290SwipeNext / v290PrepNext 실제 단계 이동 (prep 모듈 지연 로딩 폴백 포함)
   ③ 5번 🌐 비자 · 전자허가 카드 잘림 근본 수정 — #v205PrepPanel 은 #v205PrepFolder 의 자식이 아니라 #v214IconPanels 의 형제였다
      (옛 선택자 #v205PrepFolder.open #v205PrepPanel.open 은 매칭 0 → max-height:620px · overflow:hidden 이 카드를 잘랐다)
      + #v238PreTripModal .p168scroll 아래 여유 + 푸터 실측 높이(--jb293-footer-clear)
   ④ 🗺️ 지도로 보기 net::ERR_UNKNOWN_URL_SCHEME — v215OpenUrl 인앱 브라우저 제외(www.google.com/maps · google.com/maps ·
      maps.google.com · maps.app.goo.gl) + MainActivity shouldOverrideUrlLoading 에서 intent:// · google.navigation: · geo: 처리
      (Intent.parseUri(URI_INTENT_SCHEME) · browser_fallback_url · Play 스토어 폴백 · 웹 지도 폴백)
   ⑤ 저장 토스트 z-index/누락 — .toast 최상위(z-index:999999) · body 직속 보장 · 코스 저장(#v261BookSave) 포함 전 저장 버튼 v290SavedToast
   ⑥ 📤 커뮤니티에 업로드 서버 반영 — v276DiaryPublish 가 diaryServer 플래그와 무관하게 server==='on' 이면 POST (/status 확인 포함) ·
      실패 사유(daily_limit/filtered/pii/ad/서버 오류) 토스트 · 서버 연결 불가일 때만 로컬 폴백 + 「로컬에만 저장했어요」
   ⑦ 버전 293 / 1.0.138 · v293 공지 7개 국어 · 문법 · assets SHA-256 일치

  python3 tests/v293_perf_and_bugfixes.py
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
MAIN_KT = open(os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice', 'MainActivity.kt'), encoding='utf-8').read()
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


def drain(ctx):
    for _ in range(200):
        try:
            if not ctx.execute_pending_job():
                break
        except Exception:
            break


# ======================================================================
print('[① 버전 293 / 1.0.138 · v293 공지 7개 국어 · 문법 · assets SHA-256]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 338 · versionName 1.0.138',
      vc is not None and int(vc.group(1)) == 338 and vn is not None and vn.group(1) == '1.0.138')
check('1.0.138 정확히 9군데(푸터 2 + appVersion 7) · 1.0.92/1.0.91 잔존 0 · 폴백/상수 293',
      html.count('1.0.138') == 9 and html.count('1.0.92') == 0 and html.count('1.0.91') == 0
      and "ver = '1.0.' + '138'" in html
      and "var V265_VERSION = '1.0.' + '138', V265_VERSION_CODE = 338;" in html
      and "June bee Version 1.0.138" in html, str(html.count('1.0.138')))
cards = re.findall(r'✨ June bee v293 [^<]*</b><span class="ntx">([^<]*)</span>', html)
ko_need = ['ms', '진단 배지', '원탭 복사', '✕ 닫기', '다음 →', '비자 카드', '지도로 보기', '토스트', '커뮤니티 업로드']
missing = [k for k in ko_need if not cards or k not in cards[0]]
check('v293 공지 7개 국어 · 비한국어 한글 0건 · 한국어에 핵심어 모두',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)] and not missing,
      str(len(cards)) + ' missing=' + str(missing[:4]))
check('v296 카드가 각 언어 noticeBody 맨 위 (그 아래 v295·v293·v291·v290 유지)',
      all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v338 " % lg) in html for lg in LANGS[1:])
      and "noticeBody:{ko:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v338 업데이트" in html
      and html.find('✨ June bee v297 ') < html.find('✨ June bee v296 ') < html.find('✨ June bee v295 ') < html.find('✨ June bee v293 ') < html.find('✨ June bee v291 ') < html.find('✨ June bee v290 ')
      < html.find('✨ June bee v289 ') < html.find('✨ June bee v288 '))
blocks = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js, err_js = True, ''
for b in blocks:
    if not b.strip():
        continue
    try:
        esprima.parseScript(b)
    except Exception as exc:  # noqa: BLE001
        ok_js = False
        err_js = str(exc)[:140]
        break
mods_ok = True
for mf in MODULES:
    try:
        esprima.parseScript(mod(mf))
    except Exception as exc:  # noqa: BLE001
        mods_ok = False
        err_js = mf + ': ' + str(exc)[:100]
check('esprima — index.html 인라인 스크립트 + modules/*.js 9개 문법 통과', ok_js and mods_ok, err_js)
same = (sha(os.path.join(ROOT, 'index.html')) == sha(os.path.join(ASSETS, 'index.html')))
for mf in MODULES:
    same = same and os.path.exists(os.path.join(ASSETS, 'modules', mf)) and sha(os.path.join(ROOT, 'modules', mf)) == sha(os.path.join(ASSETS, 'modules', mf))
check('index.html · modules/*.js 9개 root == android assets SHA-256 일치', same, sha(os.path.join(ROOT, 'index.html'))[:12])

# ======================================================================
print('\n[② ⏱ 번역기 → 비서 전환 구간별 ms 진단 로그]')
# ======================================================================
css293 = cut('/* ==== v293 🚀 전환 성능 배지', '/* ==== /v293 ==== */', raw_html)
check('배지 CSS — #v293PerfBadge 고정(모서리 · z-index 96 > .promodal 90) · .on 표시 · 접힘(.collapsed) · 복사 버튼',
      '#v293PerfBadge{position:fixed' in css293 and 'z-index:96' in css293
      and '#v293PerfBadge.on{display:inline-flex}' in css293
      and '#v293PerfBadge.collapsed .v293pfDetail{display:none}' in css293
      and '.v293pfCopy' in css293)
badge_html = cut('<div id="v293PerfBadge"', '</div>', raw_html)
check('배지 마크업 — toast 직속 아래 · v293PerfMain · v293PerfDetail · v293PerfCopy(📋)',
      all(x in badge_html for x in ['id="v293PerfBadge"', 'id="v293PerfMain"', 'id="v293PerfDetail"',
                                    'id="v293PerfCopy"', '📋', 'aria-label="전환 성능 로그"']))
oam = func_src(raw_html, 'openAiModal')
check('openAiModal 구간 마크 — enter(진입) · stop(오디오 정지 후) · dom(DOM 표시) · paint(rAF×2) · late(60ms 지연 작업 완료) · cancel(잠금/닫힘)',
      'v293Perf.mark(\'enter\')' in oam
      and 'v293Perf.mark(\'stop\')' in oam
      and 'v293Perf.mark(\'dom\')' in oam
      and 'requestAnimationFrame(function(){ requestAnimationFrame(function(){' in oam
      and 'v293Perf.mark(\'paint\')' in oam
      and 'v293Perf.mark(\'late\')' in oam
      and "v293Perf.cancel()" in oam
      and oam.find('stopRecog();') < oam.find("v293Perf.mark('stop')") < oam.find("v293Perf.mark('dom')")
      and oam.find("v293Perf.mark('dom')") < oam.find("v293Perf.mark('paint')")
      and oam.find("v293Perf.mark('paint')") < oam.find("v293Perf.mark('late')"))
cam = func_src(raw_html, 'closeAiModal')
check('closeAiModal → v293Perf.hide() · 스와이프/핸들 시작 훅(aiSwipeBegin · v178AssistBegin · mousedown)',
      'v293Perf.hide()' in cam
      and "window.v293Perf.start('swipe')" in func_src(raw_html, 'aiSwipeBegin')
      and "window.v293Perf.start('handle')" in func_src(raw_html, 'v178AssistBegin')
      and "window.v293Perf.start('handle-drag')" in raw_html)
v293src = cut('  /* ==== v293 🚀 번역기 → 비서 전환 구간별 ms 진단 로그', '  /* ==== /v293 ==== */', raw_html)
check('v293Perf — performance.now · v298: jb293_perf_on 기본 OFF · 최근 10회 · 원탭 복사(AND.copyText 우선) · 길게 눌러 끄기 · 탭 접힘 · setEnabled(true) 로 다시 켜기',
      "var KEY = 'jb293_perf_on'" in v293src and 'performance.now' in v293src
      and 'if(raw === null) return false;' in v293src and 'catch(e){ return false; }' in v293src
      and 'var MAX = 10;' in v293src and 'AND.copyText' in v293src
      and 'toggleCollapsed' in v293src and 'setEnabled(false)' in v293src
      and 'recs.shift()' in v293src and 'v293PerfCopy' in v293src)
check('v298: ⏱ 성능 로그 배지 기본 숨김 — #v293PerfBadge 는 .on 일 때만 표시 · 다시 켜는 토글(v293Perf.setEnabled · window.v293PerfEnable) 유지',
      '#v293PerfBadge{position:fixed;' in raw_html and '#v293PerfBadge.on{display:inline-flex}' in raw_html
      and 'window.v293PerfEnable' in v293src)

PERF_H = r'''
var __ls = {};
var localStorage = { getItem:function(k){ return __ls[k]===undefined?null:__ls[k]; }, setItem:function(k,v){ __ls[k]=String(v); } };
var performance = { now:function(){ return __now; } };
var __now = 1000;
function mkEl(id){ var self={id:id,textContent:'',title:'',className:'',_cls:{},classList:{add:function(c){self._cls[c]=1;},remove:function(c){delete self._cls[c];},contains:function(c){return !!self._cls[c];},toggle:function(c,on){if(on===undefined){on=!self._cls[c];} if(on)self._cls[c]=1; else delete self._cls[c]; return !!self._cls[c];}},addEventListener:function(ev,fn){(self._h||(self._h={}))[ev]=fn;}}; return self; }
var __els = {};
var __get = function(id){ if(!__els[id]) __els[id]=mkEl(id); return __els[id]; };
var document = { getElementById:function(id){ return __get(id); }, documentElement:{ style:{ setProperty:function(){} } }, body:{ appendChild:function(){} } };
var window = this;
window.addEventListener = function(){};
var __toasts = [];
function toast(m){ __toasts.push(String(m)); }
var __copied = [];
var AND = { copyText:function(t){ __copied.push(String(t)); return true; } };
var setTimeout = function(fn, ms){ return 0; };
var __modalHidden = true;
__get('aiModal').hidden = true;
'''
v293blk = cut('  (function v293PerfInit(){', '  /* ==== /v293 ==== */', raw_html)
v293blk = v293blk.replace('  /* ==== /v293 ==== */', '')
try:
    pctx = quickjs.Context()
    pctx.eval(PERF_H)
    pctx.eval('var v293PerfInit_src = 1;')
    esprima.parseScript(v293blk)
    pctx.eval(v293blk)
    pctx.eval(r'''
var out = {};
out.defaultOn = v293Perf.enabled();
out.key = v293Perf.key;
__get('aiModal').hidden = false;
/* v298: 기본 OFF — 아무것도 켜지 않았으면 기록·배지 없음 */
v293Perf.start('swipe');
__now = 1004; v293Perf.mark('enter');
out.defaultRecs = v293Perf.records().length;
out.defaultBadge = __get('v293PerfBadge').classList.contains('on');
/* 다시 켜기(기존 토글) */
v293Perf.setEnabled(true);
out.enableFlag = __ls['jb293_perf_on'];
out.enabledAfter = v293Perf.enabled();
__now = 1000;
v293Perf.start('swipe');
__now = 1004; v293Perf.mark('enter');
__now = 124; __now = 1004 + 120; v293Perf.mark('stop');
__now = 1004 + 120 + 230; v293Perf.mark('dom');
__now = 1004 + 120 + 230 + 410; v293Perf.mark('paint');
__now = 1004 + 120 + 230 + 410 + 52; v293Perf.mark('late');
var rec = v293Perf.records()[0];
out.rec = rec;
out.mainTxt = __get('v293PerfMain').textContent;
out.detTxt = __get('v293PerfDetail').textContent;
out.badgeOn = __get('v293PerfBadge').classList.contains('on');
out.badgeCls = __get('v293PerfBadge')._cls;
out.slowStar = out.detTxt.indexOf('paint* 410') >= 0;
out.collapsed = v293Perf.toggleCollapsed();
out.collapsedCls = !!__get('v293PerfBadge')._cls.collapsed;
out.copyOk = v293Perf.copyLog();
out.copied = __copied.length ? __copied[0] : '';
for(var i=0;i<12;i++){ v293Perf.start('swipe'); __now += 10; v293Perf.mark('enter'); __now += 5; v293Perf.mark('late'); }
out.count = v293Perf.records().length;
v293Perf.setEnabled(false);
out.offFlag = __ls['jb293_perf_on'];
out.offBadge = __get('v293PerfBadge').classList.contains('on');
out.offEnabled = v293Perf.enabled();
v293Perf.hide();
v293Perf.setEnabled(true);
out.onAgain = v293Perf.enabled();
JSON.stringify(out);
''')
    q = json.loads(pctx.eval('JSON.stringify(out)'))
except Exception as exc:  # noqa: BLE001
    q = {}
    print('  quickjs(v293Perf) 오류:', str(exc)[:400])
check('quickjs: v298 기본 OFF(jb293_perf_on 없음 → 기록·배지 없음) · setEnabled(true) 로 켜면 start→enter→stop→dom→paint→late 구간별 ms 기록 · total 816 · paint*410 최장 구간 표시',
      q.get('defaultOn') is False and q.get('key') == 'jb293_perf_on'
      and q.get('defaultRecs') == 0 and q.get('defaultBadge') is False
      and q.get('enableFlag') == '1' and q.get('enabledAfter') is True
      and q.get('rec', {}).get('total') == 816 and q.get('rec', {}).get('start') == 4
      and q.get('rec', {}).get('stop') == 120 and q.get('rec', {}).get('dom') == 230
      and q.get('rec', {}).get('paint') == 410 and q.get('rec', {}).get('late') == 52
      and q.get('mainTxt') == '⏱ 816ms' and q.get('slowStar') is True and q.get('badgeOn') is True,
      str(q.get('rec')))
check('quickjs: 탭 접힘(collapsed) · 📋 원탭 복사(AND.copyText — 최근 기록 문자열) · 최근 10회만 유지 · 끄기(jb293_perf_on=0 → 배지 숨김)',
      q.get('collapsed') is True and q.get('collapsedCls') is True and q.get('copyOk') is True
      and '#1 ' in q.get('copied', '') and 'total 816ms' in q.get('copied', '')
      and q.get('count') == 10 and q.get('offFlag') == '0' and q.get('offBadge') is False
      and q.get('offEnabled') is False and q.get('onAgain') is True,
      str([q.get('count'), q.get('offFlag'), q.get('offEnabled')]))

# ======================================================================
print('\n[③ 여권·항공권·숙소 [✕ 닫기]/[다음 →] 복원 + 스와이프 다음 단계]')
# ======================================================================
check('옛 v215 숨김 규칙 유지 + v293 되살리기 — #vaultModal/#stayModal/#entryModal 의 .p168bar · #*CloseBtn · .v290ghost/.v290next inline-flex !important',
      '#taxiBar,#sosBar,#tipBar,#airportBar,.p168bar{display:none !important}' in raw_html
      and '#ripoffCloseBtn,#entryCloseBtn,#stayCloseBtn' in raw_html
      and '#vaultModal .p168bar,#stayModal .p168bar,#entryModal .p168bar{display:flex !important}' in css293
      and '#vaultModal #vaultCloseBtn,#stayModal #stayCloseBtn,#entryModal #entryCloseBtn{display:inline-flex !important;align-items:center;justify-content:center}' in css293
      and '#vaultModal .p168bar button.v290ghost' in css293 and 'display:inline-flex !important' in css293)
check('다른 모달의 .p168bar 숨김은 유지 (lastTrainModal·indoorModal·vaultAllModal·placesModal 은 되살리지 않음)',
      all(('#' + x + ' .p168bar') not in css293 for x in ['lastTrainModal', 'indoorModal', 'vaultAllModal', 'placesModal'])
      and '#taxiBar,#sosBar,#tipBar,#airportBar,.p168bar{display:none !important}' in raw_html)
check('세 모달의 [✕ 닫기]/[다음 →] 마크업 — v290ghost + data-v290-next(1/2/4) · 닫기 버튼 id 유지',
      all(x in raw_html for x in ['class="v290ghost" id="vaultCloseBtn"', 'class="v290next" id="v290NextVault" data-v290-next="1"',
                                  'class="v290ghost" id="stayCloseBtn"', 'class="v290next" id="v290NextStay" data-v290-next="2"',
                                  'class="v290ghost" id="entryCloseBtn"', 'class="v290next" id="v290NextEntry" data-v290-next="4"']))
check('v178SwipeEnd → v290SwipeNext 실패/미로딩 시 prep 모듈(jb290Ensure) 보장 뒤 이어서 다음 단계 (창 닫힘 방지)',
      "window.jb290Ensure('prep', function(ok){ if(ok){ try{ if(typeof window.v290SwipeNext === 'function') window.v290SwipeNext(v293swId); }catch(e1){} } });" in raw_html
      and "return 'left';" in cut("if(dx < 0 && (L.id === 'vaultModal' || L.id === 'stayModal' || L.id === 'entryModal' || L.id === 'v215Tool')){", '}', raw_html))

v238 = mod('v238-v279.js')
prep_blk = cut('/* ---- 각 단계 열기 (기존 창 그대로) ---- */', 'try{ window.v290SyncBars = v290SyncBars; }catch(e290sb){}', v238)
prep_blk += "\ntry{ window.v290SyncBars = v290SyncBars; }catch(e290sb){}"
PREP_H = r'''
var __els = {}, __calls = [];
function mkEl(id){ var self={id:id,hidden:true,textContent:'',_attrs:{},click:function(){ __calls.push('click:' + id); if(id==='vaultCloseBtn') __els.vaultModal.hidden=true; if(id==='stayCloseBtn') __els.stayModal.hidden=true; if(id==='entryCloseBtn') __els.entryModal.hidden=true; if(id==='v225ToolBack') __els.v215Tool.hidden=true; },setAttribute:function(k,v){ self._attrs[k]=String(v); },getAttribute:function(k){ return self._attrs[k]==null?null:self._attrs[k]; },scrollIntoView:function(){}}; return self; }
function gid(id){ if(!__els[id]) __els[id]=mkEl(id); return __els[id]; }
function tr(k){ return String(k); }
function toast238(m){ __calls.push('toast:' + m); }
var __pt = {};
function readPreTrip(){ return __pt; }
function writePreTrip(p){ __pt = p; }
function normNat(x){ return x || ''; }
function readMeta(){ return {}; }
var window = {
  v290SavedToast:function(){ __calls.push('savedToast'); },
  v238PreTripRefresh:function(){ __calls.push('refresh'); },
  jb174:{ stayOpen:function(){ __calls.push('stayOpen'); __els.stayModal.hidden=false; return true; } },
  jb169:{ open:function(){ __calls.push('passportOpen'); __els.vaultModal.hidden=false; return true; } },
  jb168:{ entryOpen:function(){ __calls.push('entryOpen'); __els.entryModal.hidden=false; return true; } },
  jb215:{ run:function(k){ __calls.push('visaRun:' + k); __els.v215Tool.hidden=false; return true; }, toolCur:function(){ return __toolCur; } },
  v193:{ ticketFoldSet:function(v){ __calls.push('ticketFold:' + v); } },
  jb176:{ foldSet:function(k,v){ __calls.push('fold:' + k + ':' + v); } }
};
var __toolCur = 'visa';
gid('vaultModal').hidden = true; gid('stayModal').hidden = true; gid('entryModal').hidden = true; gid('v215Tool').hidden = true;
'''
try:
    rctx = quickjs.Context()
    rctx.eval(PREP_H)
    esprima.parseScript(prep_blk)
    rctx.eval(prep_blk)
    rctx.eval(r'''
var out = {};
__els.vaultModal.hidden = false;
out.s1 = window.v290SwipeNext('vaultModal');
out.calls1 = __calls.slice();
out.stayOpen1 = __els.stayModal.hidden === false;
out.next2 = __els.v290NextStay ? __els.v290NextStay.getAttribute('data-v290-next') : 'none';
__calls.length = 0;
/* v298: #stayModal(항공권·숙소 한 창) — 스와이프 한 번에 바로 입국 QR(entryOpen) */
out.s2 = window.v290SwipeNext('stayModal');
out.calls2 = __calls.slice();
out.stayClosed2 = __els.stayModal.hidden === true;
out.entryOpen2 = __els.entryModal.hidden === false;
__calls.length = 0;
out.s3 = window.v290SwipeNext('entryModal');
out.calls3 = __calls.slice();
out.visaBarShown = __els.v215Tool.hidden === false;
__calls.length = 0;
out.s4 = window.v290SwipeNext('v215Tool');
out.calls4 = __calls.slice();
out.doneVisa = !!(__pt && __pt.visa && __pt.visa.done === true);
/* 직접 도구 메뉴에서 연 비자(v290PrepStep 0) — 스와이프 다음 단계 아님(false → 전역 닫기) */
window.v290OnToolClosed();
__els.v215Tool.hidden = false;
out.directVisaSwipe = window.v290SwipeNext('v215Tool');
/* v298: 버튼 클릭 경로 — #stayModal 열려 있을 때 [다음 →](data-v290-next 2) 첫 탭 → 입국 QR 로 바로 */
window.v290OnToolClosed();
__els.vaultModal.hidden = true; __els.stayModal.hidden = false; __els.entryModal.hidden = true; __els.v215Tool.hidden = true;
__calls.length = 0;
out.btnNextStay = window.v290PrepNext(2);
out.callsBtn = __calls.slice();
out.btnEntryOpen = __els.entryModal.hidden === false;
out.btnStayClosed = __els.stayModal.hidden === true;
/* 버튼 클릭 경로: data-v290-next 1 → 항공권(stayModal) */
__els.stayModal.hidden = true; __els.entryModal.hidden = true; __calls.length = 0;
out.btnNext1 = window.v290PrepNext(1);
out.btnStayOpen1 = __els.stayModal.hidden === false;
JSON.stringify(out);
''')
    pr = json.loads(rctx.eval('JSON.stringify(out)'))
except Exception as exc:  # noqa: BLE001
    pr = {}
    print('  quickjs(v290 prep) 오류:', str(exc)[:400])
check('quickjs: 여권(vaultModal) 스와이프 → 항공권(stayOpen · data-v290-next 2) → v298: #stayModal 스와이프 한 번에 입국 QR(entryOpen · stayModal 닫힘)',
      pr.get('s1') is True and 'stayOpen' in pr.get('calls1', []) and 'click:vaultCloseBtn' in pr.get('calls1', [])
      and pr.get('next2') == '2' and pr.get('s2') is True and pr.get('stayClosed2') is True
      and 'entryOpen' in pr.get('calls2', []) and pr.get('entryOpen2') is True
      and 'fold:hotel:true' not in pr.get('calls2', []),
      str(pr.get('calls1', [])[:4]) + ' next=' + str(pr.get('next2')) + ' calls2=' + str(pr.get('calls2')))
check('quickjs: 입국 QR→비자(visaRun:visa) → 스와이프는 도구만 닫고 비자 자동 체크 안 함(v305) · 도구에서 바로 연 비자는 스와이프 false · v298: #stayModal [다음 →](2) 첫 탭 → 입국 QR · [다음 →](1) → 항공권',
      pr.get('s3') is True and 'visaRun:visa' in pr.get('calls3', []) and pr.get('visaBarShown') is True
      and pr.get('s4') is True and pr.get('doneVisa') is False and 'savedToast' not in pr.get('calls4', [])
      and pr.get('directVisaSwipe') is False
      and pr.get('btnNextStay') is True and 'entryOpen' in pr.get('callsBtn', []) and pr.get('btnEntryOpen') is True and pr.get('btnStayClosed') is True
      and pr.get('btnNext1') is True and pr.get('btnStayOpen1') is True,
      str([pr.get('s3'), pr.get('s4'), pr.get('directVisaSwipe'), pr.get('callsBtn')]))

# ======================================================================
print('\n[④ 5번 🌐 비자 카드 잘림 근본 수정 — #v205PrepPanel 형제 선택자]')
# ======================================================================
st = cut('<div id="v205FolderHub">', '<!-- ==== v210 🛫 공항 혼잡도 패널', raw_html)
check('DOM 구조 — #v205PrepPanel 은 #v205PrepFolder 안이 아니라 #v214IconPanels 직속 형제 (옛 자손 선택자 #v205PrepFolder.open #v205PrepPanel.open 은 매칭 0)',
      '</div>\n      <div id="v214IconPanels">' in raw_html
      and st.find('</div>') > 0 and 'id="v205PrepFolder"' in st
      and st.find('</div>\n      <div id="v214IconPanels">') < st.find('id="v205PrepPanel"')
      and st.find('id="v205PrepPanel"') > st.find('</div>\n      <div id="v214IconPanels">'))
check('v293 CSS — #v214IconPanels > #v205PrepPanel.open{max-height:none !important; overflow:visible !important; height:auto !important} · 닫힘(:not(.open)) 은 max-height:0',
      '#v214IconPanels > #v205PrepPanel.open{max-height:none !important;overflow:visible !important;height:auto !important' in css293
      and '#v214IconPanels > #v205PrepPanel:not(.open){max-height:0 !important;overflow:hidden !important' in css293)
check('기존 옛 선택자 규칙(v209 620px · v281/v290 max-height:none)은 옛 테스트 보존용으로 남아 있음 — 새 형제 선택자가 뒤에서 덮는다',
      '#v205RestPanel.open,#v205PrepPanel.open,#v210AirPanel.open{max-height:620px' in raw_html
      and '#v205PrepFolder.open #v205PrepPanel.open{max-height:none !important' in raw_html
      and raw_html.find('#v205PrepFolder.open #v205PrepPanel.open{max-height:none !important') < raw_html.find('#v214IconPanels > #v205PrepPanel.open{max-height:none !important'))
check('v293 CSS — #v205PrepSteps · #v238PreTripModal .p168scroll 아래 여유 = var(--jb293-footer-clear) + safe-area · scroll-padding-bottom · 푸터 실측 JS(measureFooter)',
      '#v205PrepSteps{padding-bottom:calc(var(--jb293-footer-clear,120px) + env(safe-area-inset-bottom)) !important}' in css293
      and '#v238PreTripModal .p168scroll{padding-bottom:calc(var(--jb293-footer-clear,168px) + env(safe-area-inset-bottom)) !important;scroll-padding-bottom:' in css293
      and 'function measureFooter()' in v293src and '--jb293-footer-clear' in v293src
      and "byId('v210AiFooter')" in v293src)
check('v205PrepSet 이 #v205PrepPanel 에 .open 클래스를 실제로 붙인다 (열림 상태 매칭 전제)',
      "if(p.classList){ if(want) p.classList.add('open'); else p.classList.remove('open'); }" in raw_html)
check('v238PreTripModal 은 z-index:1520 (비서 90 · 푸터/SOS 위) · full-screen .p168modal · p168scroll flex:1 overflow-y:auto',
      '#v238PreTripModal{z-index:1520}' in raw_html and '#v238PreTripModal .p168scroll{flex:1 1 auto' not in raw_html
      and '.p168scroll{flex:1 1 auto;min-height:0;overflow-y:auto' in raw_html)

# ======================================================================
print('\n[⑤ 🗺️ 지도로 보기 net::ERR_UNKNOWN_URL_SCHEME 수정]')
# ======================================================================
o215 = func_src(raw_html, 'v215OpenUrl')
check('v215OpenUrl — 인앱 브라우저 제외에 www.google.com/maps · google.com/maps · maps.google.com · maps.app.goo.gl 추가 (기존 play/maps 구분 유지)',
      'www\\.google\\.com\\/maps' in o215 and 'google\\.com\\/maps' in o215
      and 'maps\\.app\\.goo\\.gl' in o215 and 'play\\.google\\.com|maps\\.google\\.com' in o215
      and "AND.openInAppBrowser(u, '')" in o215 and 'AND.openExternalUrl(u)' in o215)
QJS = r'''
var __inapp = [], __ext = [], __opened = [];
var AND = { openInAppBrowser:function(u,t){ __inapp.push(String(u)); return true; },
            openExternalUrl:function(u){ __ext.push('ext:' + u); return true; } };
function v163Open(u){ __opened.push(u); return true; }
var window = { open:function(u){ __opened.push(u); return true; } };
var location = {};
''' + cut('  function v215OpenUrl(url){', '\n  }\n', html) + '\n  }\n' + r'''
var out = {};
function t(u){ __inapp.length=0; __ext.length=0; v215OpenUrl(u); return { inapp:__inapp.length, ext:__ext[0]||'' }; }
out.wwwmaps = t('https://www.google.com/maps/dir/?api=1&origin=A&destination=B');
out.gmaps = t('https://google.com/maps/place/Bangkok');
out.mapsg = t('https://maps.google.com/?q=x');
out.appgoo = t('https://maps.app.goo.gl/abc123');
out.taobao = t('https://taobao.com/');
out.gsearch = t('https://www.google.com/search?q=x');
out.play = t('https://play.google.com/store/apps/details?id=com.kakao.taxi');
out.intent = t('intent://www.google.com/maps/dir/?api=1#Intent;scheme=https;package=com.google.android.apps.maps;end');
JSON.stringify(out);
'''
try:
    qctx = quickjs.Context()
    esprima.parseScript(QJS)
    qr = json.loads(qctx.eval(QJS))
except Exception as exc:  # noqa: BLE001
    qr = {}
    print('  quickjs(v215OpenUrl) 오류:', str(exc)[:300])
check('quickjs: 구글 지도 4개 도메인 → 인앱 0 · 외부(openExternalUrl) / intent:// → 외부 · taobao·google 검색은 인앱 유지 · play 스토어는 외부',
      qr.get('wwwmaps', {}).get('inapp') == 0 and qr.get('wwwmaps', {}).get('ext', '').startswith('ext:https://www.google.com/maps/dir/')
      and qr.get('gmaps', {}).get('inapp') == 0 and qr.get('mapsg', {}).get('inapp') == 0
      and qr.get('appgoo', {}).get('inapp') == 0 and qr.get('appgoo', {}).get('ext', '').startswith('ext:https://maps.app.goo.gl/')
      and qr.get('taobao', {}).get('inapp') == 1 and qr.get('gsearch', {}).get('inapp') == 1
      and qr.get('play', {}).get('inapp') == 0 and qr.get('intent', {}).get('inapp') == 0,
      str({k: qr.get(k, {}).get('inapp') for k in ['wwwmaps', 'gmaps', 'mapsg', 'appgoo', 'taobao', 'gsearch', 'play', 'intent']}))
check('MainActivity — openExternal 가 intent:// 를 openIntentScheme 으로 · Intent.parseUri(URI_INTENT_SCHEME) · browser_fallback_url · market:// · intent data http 폴백',
      'private fun openIntentScheme(url: String): Boolean {' in MAIN_KT
      and 'Intent.parseUri(url, Intent.URI_INTENT_SCHEME)' in MAIN_KT
      and 'browser_fallback_url' in MAIN_KT and 'market://details?id=' in MAIN_KT
      and 'if (scheme == "intent") return openIntentScheme(uri.toString())' in MAIN_KT
      and 'if (scheme == "intent") return openIntentScheme(url)' in MAIN_KT)
check('MainActivity — 두 WebViewClient(in-app 번역 브라우저 · 전자입국 WebView) shouldOverrideUrlLoading 에서 intent · google.navigation · geo → openMapScheme(u) 후 true (ERR 페이지 금지)',
      MAIN_KT.count('if (scheme == "intent" || scheme == "google.navigation" || scheme == "geo") { openMapScheme(u); return true }') >= 2
      and 'private fun openMapScheme(uri: Uri)' in MAIN_KT
      and 'https://www.google.com/maps/search/?api=1&query=' in MAIN_KT
      and 'https://www.google.com/maps/dir/?api=1&destination=' in MAIN_KT
      and MAIN_KT.count('v293lo.startsWith("intent:")') >= 2)
check('MainActivity — openExternalUrl 은 intent 스킴 허용 유지 + openMapScheme 폴백 시 openExternal(uri) 사용', 'scheme != "intent"' in MAIN_KT)

# ======================================================================
print('\n[⑥ 저장 토스트 최상위(z-index 999999) · 누락 전수 점검]')
# ======================================================================
check('CSS — .toast z-index:999999 !important (모달 #v256BookOverlay 1700 · #aiModal 90 · #v270TrManual 2600 위) · 기존 .toast 규칙 유지',
      '.toast{z-index:999999 !important}' in css293
      and '.toast{position:fixed;left:50%;bottom:calc(30px + env(safe-area-inset-bottom));' in raw_html
      and 'z-index:60' in raw_html)
check('토스트 DOM — <div class="toast" id="toast"></div> body 직속 + v293 로더가 parentNode !== body 면 body 로 옮김',
      '<div class="toast" id="toast"></div>' in raw_html
      and "var te = byId('toast'); if(te && te.parentNode !== document.body) document.body.appendChild(te);" in v293src)
tsrc = func_src(raw_html, 'toast')
check('toast() — 단일 요소 재사용(연타 중복 방지 clearTimeout) · 1.8초(1800ms) 뒤 사라짐',
      'toastEl.textContent = v234m; toastEl.classList.add(\'on\');' in tsrc
      and 'clearTimeout(toastEl._t);' in tsrc and '}, 1800);' in tsrc)
vs = func_src(raw_html, 'v290SavedToast')
check('v290SavedToast — 7개 국어 저장되었습니다 · main toast() 우선 · window 노출 유지',
      "var V290_SAVED_TOAST = {ko:'저장되었습니다'" in raw_html
      and "if(typeof toast === 'function'){ toast(msg); return msg; }" in vs
      and 'window.v290SavedToast = v290SavedToast' in raw_html)
v261 = func_src(html, 'v261CourseSave')
check('#v261CourseSave(💾 코스 저장 · #v261BookSave) 가 v290SavedToast 호출 · v261SavedToast 폴백 · 클릭 배선 유지',
      "v290SavedToast(); else v215Toast(v215T('v261SavedToast'))" in v261
      and "on('v261BookSave', 'click', function(){ return v261CourseSave(); });" in html)
hook_pairs = [
    ('여권 저장(vaultPassSaveBtn)', "else v173bToast(v173bT('v212SavedToast', '✅ 저장되었어요'));"),
    ('항공권 저장(v173TicketSaveBtn)', "else v173bToast(v173bT('v169SavedPhone', '🔒 폰 안에만 저장했어요'));"),
    ('여권·항공권 사진 저장(v169ImgTaken)', "else v169Toast(v169T('v212SavedToast', '✅ 저장되었어요'));"),
    ('숙소·입국 QR 정보 저장(entrySaveForm)', "else v168Toast('💾 숙소 정보를 저장했어요');"),
    ('숙소 저장(v169HotelAdded)', "else v169Toast(v169T('v169HotelAdded',"),
    ('입국심사 서류 저장(v176EntrySaved)', "else v176Toast(v176T('v176EntrySaved',"),
    ('신분증 저장(v202IdSave)', "else toast(__T('v212SavedToast', '✅ 저장되었어요'));"),
    ('간편 항공권 등록(v202QuickTicketSave)', "else if(typeof toast === 'function') toast('✈️ ' + flight"),
    ('입국심사 항공권 저장(v193EntryTicketSave)', "else if(typeof toast === 'function') toast('💾 항공권을 저장했어요"),
    ('입국신고서 서류 저장', "else if(id && typeof toast === 'function') toast('🛂 입국신고서 서류를 저장했어요"),
    ('코스 저장(v261CourseSave)', "else v215Toast(v215T('v261SavedToast'));"),
    ('코스 장소 추가(v256EditSave)', "else v215Toast(v215T('v256Added', { name:nm }));"),
    ('코스 장소 수정(v256EditSave)', "else v215Toast(v215T('v256Saved'));"),
    ('프로필 닉네임(v276NickChange)', "else v276Toast(v276T('v276NickSaved'));"),
    ('여행 일기 메모(v265DiarySaveNow)', "else toast(v215T('v265DiarySavedToast'));"),
    ('맛집 후기 등록(v285FoodSubmit)', "(typeof v290SavedToast === 'function' ? v290SavedToast() : v285Toast(v215T('v285FoodPosted')))"),
    ('간편 항공권(v203QuickFlightSave)', "else v203FqToast('✈️ ' + saved.join"),
    ('환율 수동 저장(fxManualSave)', "else toast(txt('manualSaved')"),
    ('비상 연락처 저장(v215OnEmerSave·v219SosEmerSave)', "else v215Toast(v215T('vaultEmerSaved'));"),
    ('리턴 티켓 저장(v179ReturnSaveForm)', "else v179Toast(v179T('v179ReturnDone'"),
]
miss_hooks = [nm for nm, frag in hook_pairs if frag not in raw_html or 'v290SavedToast' not in raw_html[max(0, raw_html.find(frag) - 180):raw_html.find(frag) + 80]]
check('주요 저장/등록 핸들러 20곳 전부 v290SavedToast(저장되었습니다) 사용 · 기존 토스트는 fallback · 연속 중복 없음',
      not miss_hooks and raw_html.count('v290SavedToast') >= 30, str(miss_hooks[:4]))

# ======================================================================
print('\n[⑦ 📤 커뮤니티 업로드 — 서버 반영 · 실패 사유 안내 · 로컬 폴백]')
# ======================================================================
pub = func_src(html, 'v276DiaryPublish')
check('v276DiaryPublish — diaryServer 플래그 조건 삭제 · server==="on" 이면 항상 POST · unknown 이면 v276ServerCheck 먼저 · fetch/Promise 없으면 로컬',
      "if(v276State.server === 'on' && v276State.diaryServer)" not in pub
      and "if(v276State.server === 'on'){ v293DiaryPost(); return true; }" in pub
      and "var v293sp = v276ServerCheck(false);" in pub
      and "if(typeof fetch !== 'function' || typeof Promise === 'undefined'){ toLocal(); return true; }" in pub
      and "kind:'diary', city:base.city, room:'', title:base.title, body:base.body, isAiCourse:base.isAiCourse, courseJson:base.courseJson, shareCode:base.shareCode" in pub)
check('v276DiaryPublish 실패 처리 — daily_limit·filtered·pii·ad 토스트 · bad_kind 는 diaryServer=false; toLocal(); · 그 밖 서버 오류 v288UploadFail · 네트워크 실패 toLocal()',
      "if(err === 'daily_limit'){ v276Toast(v276T('v276DailyLimit')); return; }" in pub
      and "if(err === 'filtered'){ v276Toast(v276T('v276FilterBad')); return; }" in pub
      and "if(err === 'pii'){ v276Toast(v276T('v276FilterPii')); return; }" in pub
      and "if(err === 'ad'){ v276Toast(v276T('v276FilterAd')); return; }" in pub
      and 'v276State.diaryServer = false; toLocal();' in pub
      and "v276Toast(v276T('v288UploadFail'));" in pub
      and '}, function(){ toLocal(); });' in pub)
check('성공 시 — v276State.diaryServer = true · items.diary.unshift · onOk(it, "server") · 목록/베스트 갱신',
      'v276State.diaryServer = true;' in pub and 'v276State.items.diary.unshift(it);' in pub
      and "if(onOk) onOk(it, 'server');" in pub and "v276PaintFeed('diary'); v276BestPaint();" in pub)
vtbl = cut('  var V276_T = {', '\n  };', html)
rows = re.findall(r'\n    (v2(?:76|88)[A-Za-z0-9]+):\{((?:[^\n]*))\}', vtbl)
T = {}
for k, body in rows:
    T[k] = dict(re.findall(r"(ko|en|ja|zh|th|vi|es):'((?:[^'\\]|\\.)*)'", body))
newk = ['v288LocalOnly', 'v288UploadFail']
bad = [k for k in newk if k not in T or set(T[k].keys()) != set(LANGS) or not all(T[k][l].strip() for l in LANGS) or any(HANGUL.search(T[k][l]) for l in LANGS[1:])]
check('V276_T 신규 문구 2개(v288LocalOnly · v288UploadFail) 7개 국어 완비 · 비한국어 한글 0건',
      not bad and '로컬' in T.get('v288LocalOnly', {}).get('ko', '')
      and '거부' in T.get('v288UploadFail', {}).get('ko', ''), str(bad))
check('v276DiarySubmit 콜백 — 서버 성공(onOk) 때만 입력칸 비움 + 📔 일기를 올렸어요 · v288CourseShareSubmit 은 기존 콜백 문자열 유지',
      "v276DiaryPublish(f, function(){ if(tEl) tEl.value = ''; if(bEl) bEl.value = ''; v276Toast(v276T('v288DiaryPosted')); });" in html
      and "v276DiaryPublish(f, function(){ v215Toast(v215T('v288Uploaded')); });" in html)

# quickjs: v276DiaryPublish mocked fetch
i2 = html.rfind('  /* ====', 0, html.find('  var V276_COMM_URL'))
v276blk = cut('  var V276_COMM_URL', '  /* ==== /v276 ==== */', html)
V293_H = r'''
var __ls = {};
var localStorage = { getItem:function(k){ return __ls[k]===undefined?null:__ls[k]; }, setItem:function(k,v){ __ls[k]=String(v); }, removeItem:function(k){ delete __ls[k]; } };
var V215_I18N = {};
var __lang='ko', __toasts=[];
function v215T(k, vars){ var row=V215_I18N[k]; var s2=row?(row[__lang]||row.ko||row.en||''):''; if(!s2) s2=String(k); if(vars){ for(var p in vars){ if(Object.prototype.hasOwnProperty.call(vars,p)) s2=s2.split('{'+p+'}').join(String(vars[p])); } } return s2; }
function v215Esc(x){ return String(x==null?'':x).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/\"/g,'&quot;'); }
function v215Toast(m){ __toasts.push(String(m)); }
function mkEl(id){ var self={id:id,hidden:true,textContent:'',value:'',innerHTML:'',placeholder:'',className:'',scrollTop:0,offsetWidth:1,attrs:{},_cls:{},_h:{},style:{},classList:{add:function(c){self._cls[c]=1;},remove:function(c){delete self._cls[c];},contains:function(c){return !!self._cls[c];},toggle:function(c,on){if(on)self._cls[c]=1;else delete self._cls[c];}},setAttribute:function(k,v){self.attrs[k]=String(v);},getAttribute:function(k){return self.attrs[k]==null?null:self.attrs[k];},addEventListener:function(ev,fn){(self._h[ev]||(self._h[ev]=[])).push(fn);},select:function(){},appendChild:function(){},removeChild:function(){}}; return self; }
var __els={}; function __get(id){ if(!__els[id]) __els[id]=mkEl(id); return __els[id]; }
var document={getElementById:function(id){return __get(id);},querySelectorAll:function(){return [];},querySelector:function(){return null;},createElement:function(){return mkEl('t');},body:{appendChild:function(){},removeChild:function(){}}};
var window={innerWidth:360,innerHeight:640};
function v215El(id){ return document.getElementById(id); }
var V276_DAILY_MAX = 3, V288_MEET_DAILY_MAX = 2, V276_REPORT_HIDE = 3;
var setTimeout = function(fn, ms){ return 1; };
var clearTimeout = function(){};
/* fetch mock */
var __fetchMode = 'ok', __fetchCalls = [];
function fetch(url, opts){
  __fetchCalls.push({ url:String(url), method:(opts&&opts.method)||'GET', body:opts&&opts.body ? String(opts.body) : '' });
  if(__fetchMode === 'reject') return Promise.reject(new Error('network'));
  if(String(url).indexOf('/status') >= 0){
    return Promise.resolve({ ok:true, status:200, text:function(){ return Promise.resolve(JSON.stringify({ ok:true, service:'community', api:'v288' })); } });
  }
  if(__fetchMode === 'ok'){
    var b = {}; try{ b = JSON.parse(opts.body || '{}'); }catch(e){}
    return Promise.resolve({ ok:true, status:200, text:function(){ return Promise.resolve(JSON.stringify({ ok:true, item:{ id:'pSRV1', kind:'diary', city:b.city||'', title:b.title||'', body:b.body||'', nick:'여행꿀벌-1234', ah:'aaaaaaaa', at:1760000000000, likes:0, reports:0, hidden:false, replies:[] } })); } });
  }
  if(__fetchMode === 'daily_limit') return Promise.resolve({ ok:false, status:429, text:function(){ return Promise.resolve(JSON.stringify({ ok:false, error:'daily_limit' })); } });
  if(__fetchMode === 'pii') return Promise.resolve({ ok:false, status:400, text:function(){ return Promise.resolve(JSON.stringify({ ok:false, error:'pii' })); } });
  if(__fetchMode === 'bad_kind') return Promise.resolve({ ok:false, status:400, text:function(){ return Promise.resolve(JSON.stringify({ ok:false, error:'bad_kind' })); } });
  if(__fetchMode === 'err500') return Promise.resolve({ ok:false, status:500, text:function(){ return Promise.resolve(JSON.stringify({ ok:false, error:'server_error' })); } });
  return Promise.resolve({ ok:false, status:400, text:function(){ return Promise.resolve(''); } });
}
'''
try:
    dctx = quickjs.Context()
    dctx.eval(V293_H)
    esprima.parseScript(v276blk)
    dctx.eval(v276blk)
    dctx.eval(r'''
var out = {};
var __okItems = [];
function okCb(it, mode){ __okItems.push({ it:it, mode:mode }); }
/* 1) 서버 on · diaryServer=false (일기 탭을 안 열었어도) → 반드시 POST */
v276State.server = 'on'; v276State.diaryServer = false; v276State.items.diary = [];
__toasts.length = 0; __fetchCalls.length = 0; __okItems.length = 0;
var r1 = v276DiaryPublish({ title:'파타야 1일 코스', body:'바다가 예뻤어요', isAiCourse:true, shareCode:'JB276-AAAA', courseJson:'[1]', city:'파타야' }, okCb);
''')
    drain(dctx)
    dctx.eval(r'''
out.r1 = r1;
out.calls1 = __fetchCalls.length; out.m1 = __fetchCalls[0] && __fetchCalls[0].method; out.callUrl1 = __fetchCalls[0] && __fetchCalls[0].url;
out.b1 = __fetchCalls[0] ? JSON.parse(__fetchCalls[0].body) : {};
out.diaryServerAfter1 = v276State.diaryServer;
out.itemsLen1 = v276State.items.diary.length;
out.topId1 = v276State.items.diary[0] && v276State.items.diary[0].id;
out.topAi1 = v276State.items.diary[0] && v276State.items.diary[0].isAiCourse;
out.topCode1 = v276State.items.diary[0] && v276State.items.diary[0].shareCode;
out.ok1 = __okItems.length + ':' + (__okItems[0] && __okItems[0].mode);
/* 2) daily_limit → 사유 토스트 · 로컬 저장 안 함 · onOk 안 함 */
__fetchMode = 'daily_limit'; __toasts.length = 0; __okItems.length = 0;
v276DiaryPublish({ title:'두번째', body:'내용' }, okCb);
''')
    drain(dctx)
    dctx.eval(r'''
out.t2 = __toasts[__toasts.length - 1] || '';
out.local2 = v276LocalLoad().diary.length;
out.ok2 = __okItems.length;
/* 3) pii → 개인정보 토스트 · 로컬 저장 안 함 */
__fetchMode = 'pii'; __toasts.length = 0;
v276DiaryPublish({ title:'세번째', body:'010-1234-5678' }, okCb);
''')
    drain(dctx)
    dctx.eval(r'''
out.t3 = __toasts[__toasts.length - 1] || '';
out.local3 = v276LocalLoad().diary.length;
/* 4) 네트워크 실패 → 로컬 폴백 + 로컬에만 저장했어요 토스트 */
__fetchMode = 'reject'; __toasts.length = 0; __okItems.length = 0;
v276DiaryPublish({ title:'네번째', body:'기내에서 쓴 일기', isAiCourse:false }, okCb);
''')
    drain(dctx)
    dctx.eval(r'''
out.t4 = __toasts[__toasts.length - 1] || '';
out.local4 = v276LocalLoad().diary.length;
out.ok4 = __okItems.length;
/* 5) bad_kind → diaryServer=false + 로컬 폴백 토스트 */
__fetchMode = 'bad_kind'; __toasts.length = 0; v276State.diaryServer = true;
v276DiaryPublish({ title:'다섯번째', body:'구 서버 폴백' }, okCb);
''')
    drain(dctx)
    dctx.eval(r'''
out.t5 = __toasts[__toasts.length - 1] || '';
out.local5 = v276LocalLoad().diary.length;
out.ds5 = v276State.diaryServer;
/* 6) 500 서버 오류 → 업로드 거부 토스트 · 로컬 저장 안 함 */
__fetchMode = 'err500'; __toasts.length = 0;
v276DiaryPublish({ title:'여섯번째', body:'서버 오류' }, okCb);
''')
    drain(dctx)
    dctx.eval(r'''
out.t6 = __toasts[__toasts.length - 1] || '';
out.local6 = v276LocalLoad().diary.length;
/* 7) server unknown → /status 확인 후 POST */
__fetchMode = 'ok'; __toasts.length = 0; __fetchCalls.length = 0; v276State.server = 'unknown'; v276State.diaryServer = false; v276State.items.diary = [];
v276DiaryPublish({ title:'일곱번째', body:'상태 확인 후 업로드' }, okCb);
''')
    drain(dctx)
    dctx.eval(r'''
out.calls7 = __fetchCalls.map(function(c){ return c.method + ' ' + c.url.replace('https://june-bee-ai.junseongwon544.workers.dev',''); });
out.itemsLen7 = v276State.items.diary.length;
out.server7 = v276State.server;
JSON.stringify(out);
''')
    dr = json.loads(dctx.eval('JSON.stringify(out)'))
except Exception as exc:  # noqa: BLE001
    dr = {}
    print('  quickjs(v276DiaryPublish) 오류:', str(exc)[:500])
check('quickjs: diaryServer=false 여도 server=on 이면 POST /community/posts(kind diary · isAiCourse·courseJson·shareCode) → 200 이면 diaryServer=true · 목록 맨 앞 추가 · onOk(server)',
      dr.get('r1') is True and dr.get('calls1') == 1 and dr.get('m1') == 'POST'
      and dr.get('callUrl1', '').endswith('/community/posts')
      and dr.get('b1', {}).get('kind') == 'diary' and dr.get('b1', {}).get('isAiCourse') is True
      and dr.get('b1', {}).get('shareCode') == 'JB276-AAAA' and dr.get('b1', {}).get('courseJson') == '[1]'
      and dr.get('diaryServerAfter1') is True and dr.get('itemsLen1') == 1 and dr.get('topId1') == 'pSRV1'
      and dr.get('topAi1') is True and dr.get('topCode1') == 'JB276-AAAA' and dr.get('ok1') == '1:server',
      str({k: dr.get(k) for k in ['calls1', 'diaryServerAfter1', 'itemsLen1', 'ok1']}))
check('quickjs: daily_limit·pii 는 사유 토스트만 · 로컬 저장/onOk 안 함 · 네트워크 실패는 로컬 폴백 + 「로컬에만 저장했어요」 · bad_kind 는 diaryServer=false + 로컬 폴백 · 500 은 거부 토스트',
      '내일' in dr.get('t2', '') and dr.get('local2') == 0 and dr.get('ok2') == 0
      and '개인정보' in dr.get('t3', '') and dr.get('local3') == 0
      and '로컬에만' in dr.get('t4', '') and dr.get('local4') == 1 and dr.get('ok4') == 0
      and '로컬에만' in dr.get('t5', '') and dr.get('local5') == 2 and dr.get('ds5') is False
      and '거부' in dr.get('t6', '') and dr.get('local6') == 2,
      str({k: dr.get(k) for k in ['t2', 't3', 't4', 't5', 't6', 'local4', 'local5', 'local6']}))
check('quickjs: server unknown → GET /status 확인 뒤 POST /posts · 목록 반영 · server=on 전환',
      dr.get('calls7') == ['GET /community/status', 'POST /community/posts']
      and dr.get('itemsLen7') == 1 and dr.get('server7') == 'on', str(dr.get('calls7')))

# ======================================================================
print('\n[⑧ v292 핫픽스 회귀 가드 — paintSwipeHints/v291SyncEdgeTabs 무한 루프 수정 유지]')
# ======================================================================
paint_src = func_src(html, 'paintSwipeHints')
watch_src = func_src(html, 'watchSwipeHints')
check('v292 유지 — paintSwipeHints 재진입 가드(_v292Painting) · v291SyncEdgeTabs 있으면 비서 탭은 맡기고 숨김값은 최종 한 번만 (hide||v292EdgeAsstMode)',
      'var _v292Painting = false;' in html and 'if(_v292Painting) return swipeHintsHidden();' in paint_src
      and '_v292Painting = true;' in paint_src and '_v292Painting = false;' in paint_src
      and 'function v292EdgeAsstMode(){' in html and "v285SwipeMode() === 'assistant'" in html
      and "if(typeof v291SyncEdgeTabs !== 'function') setSwipeHintHidden(swipeHintEl('right'), hide || v292EdgeAsstMode());" in paint_src
      and 'try{ if(typeof v291SyncEdgeTabs === \'function\') v291SyncEdgeTabs(hide); }catch(eSync291){}' in paint_src,
      str([bool(paint_src), bool(watch_src)]))
check('v292 유지 — watchSwipeHints observer 가 자기 변경(v292Own) 무시 · _v292Painting 이면 반환 · 진짜 모달 hidden 변화만 paintSwipeHints',
      'v292Own = { swipeHintTransit:1, swipeHintLeft:1, swipeHintRight:1, v224EdgeRail:1, v291TrCommTab:1 }' in watch_src
      and 'if(_v292Painting) return;' in watch_src and 'if(!v292Need) return;' in watch_src
      and 'try{ paintSwipeHints(); }catch(e){}' in watch_src)

print('\n' + '=' * 74)
if fails:
    print('v293 실패 %d / %d' % (len(fails), checks[0]))
    for f in fails:
        print('  -', f)
    sys.exit(1)
print('ALL PASS — %d checks' % checks[0])
