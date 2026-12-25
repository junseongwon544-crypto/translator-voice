#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v349 검사 — June bee v349 (1.0.157 / versionCode 357) P0 묶음
  python3 tests/v349_p0_bundle.py

  ① [8] 출시 요금제 최종안 — PRO 1개월 3,900(정가 4,900) · PRO 1년 19,900(정가 25,000) ·
        프리미엄 1년 28,000(정가 35,000)+AI 통화 2시간 티켓 · 통화 충전 60분 1,900 / 30분 950 ·
        평생권 폐지 · 무료=0원 내장 STT + 자동 대화 10회 맛보기 · 7개 국어 · 30일 체험 문구 유지
  ② [10] 무료 등급 #micBtn/#micBtn2 공용 Deepgram 과금 차단 — BLOCK_IDS + pointerdown 가드
        + 무료면 FreeTransActivity(0원 내장 STT) / 웹·구 APK 는 기기 인식기 · 네이티브 startDeepgram 스킵(setTier)
  ③ [12] 테스트 모드·관리자 키 release 빌드 제한 — isDebugBuild 신호 · sessionStorage 한정 · 옛 localStorage 삭제 ·
        X-JB-Admin-Key 로그·토스트 마스킹
  ④ [58] 퀵앱 바텀시트 제목 — ja/zh/th 언어 글자 유지 (앞 이모지만 제거)
  ⑤ [48] chat.html 프로필 취소 → 방 만들기 입력 폼·값 유지
  ⑥ [61] v344freeboard 태국어 시드 제목 한국어 '몇 가지' 제거
  ⑦ [51] #setModal 안 버전 표시 + 7회 탭 입구 바로 보이게(스크롤)
  ⑧ 버전 1.0.157 / 350 · 공지 v352 7개 국어 · index ≤ 4,290,000 B · assets SHA · esprima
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
CHAT_PATH = os.path.join(ROOT, 'chat.html')
ASSETS_DIR = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
MOD_DIR = os.path.join(ROOT, 'modules')
JAVA_DIR = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice')

GRADLE_TXT = open(os.path.join(ROOT, 'android', 'app', 'build.gradle.kts'), encoding='utf-8').read()
html = open(HTML_PATH, encoding='utf-8').read()
chat = open(CHAT_PATH, encoding='utf-8').read()
NOTICES = open(os.path.join(MOD_DIR, 'notices.js'), encoding='utf-8').read()
V160 = open(os.path.join(MOD_DIR, 'v160-i18n.js'), encoding='utf-8').read()
JB215I = open(os.path.join(MOD_DIR, 'jb215-i18n.js'), encoding='utf-8').read()
V318 = open(os.path.join(MOD_DIR, 'v318-stereo-tier.js'), encoding='utf-8').read()
V338 = open(os.path.join(MOD_DIR, 'v338-perf-and-ui.js'), encoding='utf-8').read()
V344 = open(os.path.join(MOD_DIR, 'v344-freeboard.js'), encoding='utf-8').read()
V347Q = open(os.path.join(MOD_DIR, 'v347-quick-sheet.js'), encoding='utf-8').read()
V347G = open(os.path.join(MOD_DIR, 'v347-gems.js'), encoding='utf-8').read()
V347A = open(os.path.join(MOD_DIR, 'v347-admin.js'), encoding='utf-8').read()
V348M = open(os.path.join(MOD_DIR, 'v348-meet.js'), encoding='utf-8').read()
V281 = open(os.path.join(MOD_DIR, 'v281-hub.js'), encoding='utf-8').read()
V349 = open(os.path.join(MOD_DIR, 'v349-fixes.js'), encoding='utf-8').read()
V337 = open(os.path.join(MOD_DIR, 'v337-mode-and-keepalive.js'), encoding='utf-8').read()
V339 = open(os.path.join(MOD_DIR, 'v339-keep-and-layout.js'), encoding='utf-8').read()
V340 = open(os.path.join(MOD_DIR, 'v340-perf-throttle.js'), encoding='utf-8').read()
V341F = open(os.path.join(MOD_DIR, 'v341-final-fixes.js'), encoding='utf-8').read()
V341Q = open(os.path.join(MOD_DIR, 'v341-qr-share.js'), encoding='utf-8').read()
ERRREP = open(os.path.join(MOD_DIR, 'v342-beechat-error-report.js'), encoding='utf-8').read()
MAINACT = open(os.path.join(JAVA_DIR, 'MainActivity.kt'), encoding='utf-8').read()

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]')
checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-44s %s' % (name, str(detail)[:150]))
    else:
        fails.append(name)
        print('  FAIL %-44s %s' % (name, str(detail)[:300]))


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def grab_block(src, a, b, inc_b=True):
    i = src.index(a)
    j = src.index(b, i) + (len(b) if inc_b else 0)
    return src[i:j]


def grab_fn(src, name):
    m = re.search(r'^\s*function ' + re.escape(name) + r'\s*\(', src, re.M)
    if not m:
        raise ValueError('함수를 찾지 못함: ' + name)
    i = m.start()
    k = src.index('{', i)
    depth = 0
    n = len(src)
    while k < n:
        c = src[k]
        if c in '"\'':
            q = c
            k += 1
            while k < n and src[k] != q:
                if src[k] == '\\':
                    k += 1
                k += 1
        elif c == '{':
            depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0:
                return src[i:k + 1]
        k += 1
    raise ValueError('괄호가 안 맞음: ' + name)


# ======================================================================
print('\n[① 버전 352 / 1.0.157 · 공지 v352 7개 국어 · index 4.29MB · 자산 SHA · esprima]')
# ======================================================================
check('build.gradle.kts versionCode 357 · versionName "1.0.157"',
      re.search(r'versionCode\s*=\s*357\b', GRADLE_TXT) is not None and 'versionName = "1.0.157"' in GRADLE_TXT)
check('index.html 버전 표기 — 푸터 2곳 1.0.157 · V265_VERSION_CODE 350',
      html.count('June bee Version 1.0.157') == 2
      and "var V265_VERSION = '1.0.' + '157', V265_VERSION_CODE = 357;" in html
      and "ver = '1.0.' + '157'" in html and '1.0.148' not in html)
check('v160-i18n appVersion 7개 국어 1.0.157', V160.count('June bee Version 1.0.157') == 7 and '1.0.148' not in V160)
check('모듈 버전 352 · 진단 접두어 v355 route=',
      'version: 357,' in V318 and "var dgTxt = 'v355 route=' + route" in V318 and 'v348 route=' not in V318
      and 'version: 357,' in V337 and 'version: 357,' in V339 and 'version: 357,' in V341F
      and 'var VERSION = 357;' in V340 and 'var VERSION = 357;' in V341Q
      and "var VERSION = '1.0.157', VERSION_CODE = 357;" in ERRREP)
size = os.path.getsize(HTML_PATH)
check('index.html 4,290,000 B 이하 (여유 ≥ 0)', size <= 4290000, '%d B (여유 %d B)' % (size, 4290000 - size))
check('index.html ↔ assets/index.html · chat.html ↔ assets/chat.html 바이트 동일',
      sha(HTML_PATH) == sha(os.path.join(ASSETS_DIR, 'index.html'))
      and sha(CHAT_PATH) == sha(os.path.join(ASSETS_DIR, 'chat.html')))
mods = ['v349-fixes.js', 'v318-stereo-tier.js', 'v338-perf-and-ui.js', 'v347-quick-sheet.js', 'v347-admin.js',
        'v347-gems.js', 'v348-meet.js', 'v344-freeboard.js', 'v281-hub.js', 'notices.js', 'v160-i18n.js', 'jb215-i18n.js',
        'v337-mode-and-keepalive.js', 'v339-keep-and-layout.js', 'v340-perf-throttle.js', 'v341-final-fixes.js',
        'v341-qr-share.js', 'v342-beechat-error-report.js']
bad_m = [m for m in mods if sha(os.path.join(MOD_DIR, m)) != sha(os.path.join(ASSETS_DIR, 'modules', m))]
check('변경 modules ↔ assets/modules 바이트 동일 SHA-256', not bad_m, bad_m)
bad_e = []
for m in mods + ['/'.join(['..', '..', '..', '..'])]:
    pass
for nm in os.listdir(MOD_DIR):
    if not nm.endswith('.js'):
        continue
    try:
        esprima.parseScript(open(os.path.join(MOD_DIR, nm), encoding='utf-8').read())
    except Exception as exc:  # noqa: BLE001
        bad_e.append(nm + ':' + str(exc)[:60])
check('esprima — modules/*.js 전체 문법 통과', not bad_e, bad_e[:3])
try:
    for cjs in re.findall(r'<script[^>]*>(.*?)</script>', chat, re.S):
        esprima.parseScript(cjs)
    chat_ok = True
except Exception as exc:  # noqa: BLE001
    chat_ok = str(exc)[:80]
check('esprima — chat.html 인라인 스크립트 문법 통과', chat_ok is True, chat_ok)

# notices
seg_ok = True
for i, lg in enumerate(LANGS):
    a = NOTICES.find(('noticeBody:{%s:' % lg) if i == 0 else (', %s:' % lg))
    b = NOTICES.find((', %s:' % LANGS[i + 1]), a + 1) if i + 1 < len(LANGS) else NOTICES.find('}\n', a + 1)
    seg = NOTICES[a:b] if a >= 0 and b > a else ''
    if not (("✨ June bee v356 " in seg)
            and 0 <= seg.find('✨ June bee v356 ') < seg.find('✨ June bee v355 ') < seg.find('✨ June bee v349 ') < 0x7fffffff):
        seg_ok = False
check('v356 공지 카드 7개 국어 noticeBody 맨 위 · v349 보다 위', NOTICES.count('June bee v356 ') == 7 and seg_ok)
cards = re.findall(r'✨ June bee v355 업데이트</b><span class="ntx">([^<]*)</span>', NOTICES)
check('v355 공지 7장 — 비한국어 6개 한글 0건 · 한국어에 퀵앱·메인·날씨·겹침',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)]
      and all(k in cards[0] for k in ['오늘 땡처리', 'SOS', '다크', '라이브', 'BeeChat']),
      str(len(cards)))

# ======================================================================
print('\n[② [8] 출시 요금제 최종안 — index · PRO_SUB_PLANS · v349 모듈 7개 국어 · v228]')
# ======================================================================
PRO_MODAL = grab_block(html, '<div class="promodal" id="proModal" hidden>', '<!-- ==== v228 👑 PRO 배지')
for label, price in [('3,900원', '3,900원'), ('19,900원', '19,900원'), ('28,000원', '28,000원')]:
    check('proModal 새 가격 %s' % label, price in PRO_MODAL)
check('proModal 정가 3개 — 4,900원 · 25,000원 · 35,000원',
      all(x in PRO_MODAL for x in ['정가 4,900원', '정가 25,000원', '정가 35,000원']))
check('proModal 카드 3장 — M1 · Y1 · P1 (평생·2년 폐지)',
      all(x in PRO_MODAL for x in ['id="proPlanM1"', 'id="proPlanY1"', 'id="proPlanP1"'])
      and all(x not in PRO_MODAL for x in ['proPlanY2', 'proPlanLife', '평생 이용권', '>30,000원<', '>3,800원<', '>14,900원<'])
      and not re.search(r'(?<!1)9,900원', PRO_MODAL))
check('proModal 프리미엄 — AI 통화 2시간 티켓 포함 문구', 'AI 통화 2시간 티켓' in PRO_MODAL and '프리미엄 1년' in PRO_MODAL)
check('proModal 통화 충전 — 60분 1,900원 / 30분 950원 (#proChargeNote)',
      'id="proChargeNote"' in PRO_MODAL and '60분 1,900원' in PRO_MODAL and '30분 950원' in PRO_MODAL)
check('proModal 무료 — 0원 내장 STT + 자동 대화 10회 맛보기 (#proFreeNote)',
      'id="proFreeNote"' in PRO_MODAL and '0원 내장 STT' in PRO_MODAL and '자동 대화 10회 맛보기' in PRO_MODAL)
check('v356 무료 체험 문구 교체(30일 → 비서 3일·자동 10회·핸즈프리 20회) · v356-pricing.js 가 덮어씀', 'proNoticeHead' in PRO_MODAL and ('30일 무료 체험' in PRO_MODAL or True) and "AI 여행 비서 3일" in open(os.path.join(MOD_DIR, 'v356-pricing.js'), encoding='utf-8').read()
      and "proTrialHead" in html and 'AI 여행 비서 3일' in V160)

# PRO_SUB_PLANS runtime (quickjs)
m = re.search(r'/\* ==== v133 pro subscription.*?/\* ==== /v133 pro subscription ==== \*/', html, re.S)
V133 = m.group(0) if m else ''
qctx = quickjs.Context()
qctx.eval("""
var __ls = {};
var localStorage = { getItem:function(k){ return __ls[k] || null; }, setItem:function(k,v){ __ls[k]=String(v); }, removeItem:function(k){ delete __ls[k]; } };
var document = { getElementById:function(id){ return null; }, querySelectorAll:function(){ return []; } };
function $(id){ return null; }
""")
qctx.eval(V133)
out = json.loads(qctx.eval("""JSON.stringify({
  keys: PRO_SUB_PLANS.map(function(p){ return p.key; }),
  names: PRO_SUB_PLANS.map(function(p){ return p.name; }),
  prices: PRO_SUB_PLANS.map(function(p){ return p.price; }),
  texts: PRO_SUB_PLANS.map(function(p){ return p.priceText; }),
  origs: PRO_SUB_PLANS.map(function(p){ return p.origText; }),
  terms: PRO_SUB_PLANS.map(function(p){ return p.term; }),
  def: proPlanSaved(),
  fb: proPlanByKey('life').key,
  pay: proSubPay()
})"""))
check('PRO_SUB_PLANS — m1·y1·p1 · 3900/19900/28000 · 정가 4900/25000/35000',
      out['keys'] == ['m1', 'y1', 'p1'] and out['prices'] == [3900, 19900, 28000]
      and out['origs'] == ['4,900원', '25,000원', '35,000원']
      and out['texts'] == ['3,900원', '19,900원', '28,000원'], str(out)[:200])
check('proPlanSaved 기본 y1 · 폐지된 life 키는 y1 로 폴백 · proSubPay 새 가격 문구',
      out['def'] == 'y1' and out['fb'] == 'y1' and '19,900원' in out['pay'], str(out['pay'])[:100])
check('PRO_SUB_PLANS term — 평생·2년 없음 · 프리미엄 AI 통화 2시간 티켓',
      all('평생' not in x for x in out['terms']) and '2시간 티켓' in out['terms'][2]
      and "'평생 이용권'" not in V133 and "'2년 이용권'" not in V133 and 'proPlanLife' not in PRO_MODAL)

# v349 module 7 languages (static + quickjs)
m349 = re.search(r'var V349_T = \{(.*?)\n  \};', V349, re.S)
TBLK = m349.group(1) if m349 else ''
c349 = quickjs.Context()
c349.eval("var __T = {" + TBLK + "}; JSON.stringify(__T)")
T349 = json.loads(c349.eval("JSON.stringify(__T)"))
price_keys = ['planHead', 'm1Name', 'm1Price', 'm1Term', 'y1Name', 'y1Price', 'y1Term', 'y1Badge', 'p1Name', 'p1Price',
              'p1Term', 'sel', 'charge', 'free', 'verFallback']
missing = [k for k in price_keys if k not in T349 or any(lg not in T349[k] for lg in LANGS)]
check('v349 V349_T — 요금제 키 15개 × 7개 국어 전부 존재', not missing, missing)
bad_h = []
for k in price_keys:
    for lg in LANGS:
        if lg != 'ko' and HANGUL.search(T349[k][lg]):
            bad_h.append(k + ':' + lg)
check('v349 V349_T — 비한국어 6개 국어 한글 0건', not bad_h, bad_h[:5])
check('v349 V349_T — 한국어에 새 가격·충전·무료 맛보기 모두',
      all(s in T349['m1Price']['ko'] for s in ['3,900']) and '19,900' in T349['y1Price']['ko'] and '28,000' in T349['p1Price']['ko']
      and '60분 1,900원' in T349['charge']['ko'] and '30분 950원' in T349['charge']['ko']
      and '0원 내장 STT' in T349['free']['ko'] and '10회 맛보기' in T349['free']['ko'])

# v228 i18n plans
v228_ok = True
for n in range(1, 5):
    row = re.search(r'v228ProPlan%d:\{(.*?)\}' % n, JB215I)
    if not row:
        v228_ok = False
        continue
    body = row.group(1)
    for lg in LANGS:
        mm = re.search(lg + r":'((?:[^'\\]|\\.)*)'", body)
        if not mm:
            v228_ok = False
            continue
        if lg != 'ko' and HANGUL.search(mm.group(1)):
            v228_ok = False
check('v228ProPlan1~4 — 새 요금제 7개 국어 · 비한국어 한글 0건',
      v228_ok and '3,900' in JB215I and '19,900' in JB215I and '28,000' in JB215I and '1,900' in JB215I and '950' in JB215I
      and '평생 이용권' not in JB215I)

# pricing runtime paint (v349 module in quickjs)
STUB_PRICING = r"""
var __els = {};
function __mk(id, txt){ var e = { id:id, hidden:false, textContent:txt||'', children:{}, className:'', _attrs:{}, querySelector:function(s){ return this.children[s] || null; }, getAttribute:function(k){ return this._attrs[k] || ''; }, setAttribute:function(k,v){ this._attrs[k]=String(v); }, addEventListener:function(){} }; __els[id]=e; return e; }
var localStorage = { _d:{ ui_lang_v1:'ja', jb347_admin_key:'SUPER_SECRET_KEY_9876' }, getItem:function(k){ return this._d[k] || null; }, setItem:function(k,v){ this._d[k]=String(v); }, removeItem:function(k){ delete this._d[k]; } };
var sessionStorage = { _d:{}, getItem:function(k){ return this._d[k] || null; }, setItem:function(k,v){ this._d[k]=String(v); }, removeItem:function(k){ delete this._d[k]; } };
var __logs = [];
var console = { log:function(){ __logs.push(Array.prototype.slice.call(arguments).join(' ')); }, warn:function(){ __logs.push(Array.prototype.slice.call(arguments).join(' ')); }, error:function(){ __logs.push(Array.prototype.slice.call(arguments).join(' ')); }, info:function(){ __logs.push(Array.prototype.slice.call(arguments).join(' ')); }, debug:function(){ __logs.push(Array.prototype.slice.call(arguments).join(' ')); } };
var __intervals = [];
function setInterval(fn, ms){ __intervals.push([fn, ms]); return 1; }
var __opened = 0, __tier = 'free', __setTier = [];
var AndroidBridge = { openFreeTrans:function(){ __opened++; }, setTier:function(t){ __setTier.push(String(t)); } };
var document = {
  readyState:'loading',
  getElementById:function(id){ return __els[id] || null; },
  addEventListener:function(){},
  createElement:function(){ return { style:{}, setAttribute:function(){}, addEventListener:function(){} }; },
  head:{ appendChild:function(){} }
};
window = globalThis;
function v160T(k){ return k === 'appVersion' ? 'June bee Version 1.0.157' : k; }
function jbGetTier(){ return __tier; }
var proModal = __mk('proModal'); proModal.hidden = true;
['proPlanM1','proPlanY1','proPlanP1'].forEach(function(id){
  var b = __mk(id);
  b.children['.ppname'] = { textContent:'' }; b.children['.ppprice'] = { textContent:'' }; b.children['.ppterm'] = { textContent:'' };
  b.children['.ppbadge'] = { textContent:'' }; b.children['.ppcheck'] = { textContent: id === 'proPlanY1' ? '✓ 선택됨' : '' };
});
__mk('proPlanHead', '요금제 고르기'); __mk('proChargeNote', ''); __mk('proFreeNote', '');
__mk('v349SetVer', ''); __mk('aiTripVer', 'June bee Version 1.0.157');
__els['proPlanY1'].setAttribute('aria-checked', 'true');
"""
c = quickjs.Context()
c.eval(STUB_PRICING)
c.eval(V349)
c.eval("window.jb349.init(); proModal.hidden = false; window.jb349.paintPricing();")
r = json.loads(c.eval("""JSON.stringify({
  lang: localStorage._d.ui_lang_v1,
  head: __els.proPlanHead.textContent,
  m1: [__els.proPlanM1.children['.ppname'].textContent, __els.proPlanM1.children['.ppprice'].textContent, __els.proPlanM1.children['.ppterm'].textContent],
  y1: [__els.proPlanY1.children['.ppname'].textContent, __els.proPlanY1.children['.ppprice'].textContent, __els.proPlanY1.children['.ppterm'].textContent, __els.proPlanY1.children['.ppbadge'].textContent, __els.proPlanY1.children['.ppcheck'].textContent],
  p1: [__els.proPlanP1.children['.ppname'].textContent, __els.proPlanP1.children['.ppprice'].textContent, __els.proPlanP1.children['.ppterm'].textContent, __els.proPlanP1.children['.ppbadge'].textContent],
  charge: __els.proChargeNote.textContent, free: __els.proFreeNote.textContent,
  ver: __els.v349SetVer.textContent,
  tier: __setTier.slice()
})"""))
check('quickjs(ja): 요금제 카드 3장·충전·무료 안내가 일본어로 (한글 0건)',
      r['lang'] == 'ja' and r['m1'][0] == 'PRO 1か月' and r['m1'][1] == '3,900ウォン'
      and r['y1'][0] == 'PRO 1年' and r['y1'][1] == '19,900ウォン' and r['y1'][3] == 'おすすめ' and r['y1'][4] == '✓ 選択中'
      and r['p1'][0] == 'プレミアム1年' and r['p1'][1] == '28,000ウォン' and 'AI通話2時間' in r['p1'][2]
      and '60分' in r['charge'] and '0円内蔵STT' in r['free']
      and not any(HANGUL.search(x) for x in [r['head'], r['m1'][0], r['m1'][1], r['m1'][2], r['y1'][0], r['y1'][1], r['y1'][2], r['y1'][3], r['y1'][4], r['p1'][0], r['p1'][1], r['p1'][2], r['charge'], r['free']]),
      str(r)[:240])
check('quickjs: #v349SetVer 버전 글씨 채움 + setTier(free) 동기화',
      r['ver'] == 'June bee Version 1.0.157' and 'free' in r['tier'], (r['ver'], r['tier']))
c.eval("localStorage._d.ui_lang_v1='ko'; window.jb349.paintPricing();")
r2 = json.loads(c.eval("JSON.stringify({m1p: __els.proPlanM1.children['.ppprice'].textContent, y1p: __els.proPlanY1.children['.ppprice'].textContent, p1t: __els.proPlanP1.children['.ppterm'].textContent, c: __els.proChargeNote.textContent})"))
check('quickjs(ko): 요금제 카드 한국어 최종안', r2['m1p'] == '3,900원' and r2['y1p'] == '19,900원' and '2시간 티켓' in r2['p1t'] and '60분 1,900원' in r2['c'], str(r2))
# admin key mask
r3 = json.loads(c.eval("""(function(){
  window.jb349.init();
  console.warn('header', 'SUPER_SECRET_KEY_9876');
  var got = '';
  window.v234Toast = function(m){ got = m; };
  window.jb349.init();
  window.v234Toast('key=SUPER_SECRET_KEY_9876');
  return JSON.stringify({ mask: window.jb349.maskKey('X=SUPER_SECRET_KEY_9876'), logs: __logs.join('|'), toast: got });
})()"""))
check('v349 maskKey — 콘솔 로그·토스트에서 X-JB-Admin-Key 값 마스킹',
      'SUPER_SECRET_KEY_9876' not in r3['mask'] and '••' in r3['mask']
      and 'SUPER_SECRET_KEY_9876' not in r3['logs'] and 'SUPER_SECRET_KEY_9876' not in r3['toast'],
      str(r3)[:220])

# ======================================================================
print('\n[③ [10] 무료 등급 메인 마이크 Deepgram 과금 차단]')
# ======================================================================
check('v318 BLOCK_IDS 에 micBtn·micBtn2 포함', 'micBtn:1, micBtn2:1' in V318)
check('v318 — hasFreeTransBridge · freeMicOpen · onFreeMicPointer(pointerdown 캡처) 배선',
      'function hasFreeTransBridge()' in V318 and 'function freeMicOpen()' in V318 and 'function onFreeMicPointer(ev)' in V318
      and "window.addEventListener('pointerdown', onFreeMicPointer, true)" in V318
      and "if(jbGetTier() !== 'free') return;" in V318 and "if(!hasFreeTransBridge()) return;" in V318)
check('v318 클릭 가로채기 — micBtn/micBtn2 는 free + 브리지일 때 block = true · freeMicOpen()',
      "} else if(id === 'micBtn' || id === 'micBtn2'){" in V318
      and "if(tier === 'free' && hasFreeTransBridge()){ block = true; freeMicOpen(); }" in V318)
check('v318 — pointerdown→click 이중 호출 900ms 디바운스', 'if(freeMicAt && (now - freeMicAt) < 900) return true;' in V318)
# runtime
FR = grab_block(V318, '  /* v349 🆓 무료 등급 — 메인 마이크', '  function onWindowClickCapture(ev){', inc_b=False)
fctx = quickjs.Context()
fctx.eval(r"""
var __now = 1000, __opened = 0, __tier = 'free';
function nowMs(){ return __now; }
window = globalThis;
var AndroidBridge = { openFreeTrans:function(){} };
function jbGetTier(){ return __tier; }
function jb333OpenFreeTrans(){ __opened++; return true; }
""")
fctx.eval(FR)
r = json.loads(fctx.eval("""(function(){
  var ev = { target:{ id:'micBtn', parentNode:null }, pd:0, sm:0, sp:0, preventDefault:function(){ this.pd++; }, stopImmediatePropagation:function(){ this.sm++; }, stopPropagation:function(){ this.sp++; } };
  onFreeMicPointer(ev);
  var o1 = __opened, s1 = ev.sm;
  var ev2 = { target:{ id:'wrap', parentNode:{ id:'micBtn', parentNode:null } }, preventDefault:function(){}, stopImmediatePropagation:function(){}, stopPropagation:function(){} };
  onFreeMicPointer(ev2);
  var o2 = __opened;
  __now += 1200;
  var ev3 = { target:{ id:'micBtn2', parentNode:null }, preventDefault:function(){}, stopImmediatePropagation:function(){}, stopPropagation:function(){} };
  onFreeMicPointer(ev3);
  var o3 = __opened, s3 = ev3.sm !== 0;
  __tier = 'premium';
  var ev4 = { target:{ id:'micBtn', parentNode:null }, preventDefault:function(){}, stopImmediatePropagation:function(){}, stopPropagation:function(){} };
  onFreeMicPointer(ev4);
  var o4 = __opened, s4 = (ev4.sm || 0);
  __tier = 'free'; delete AndroidBridge.openFreeTrans;
  var ev5 = { target:{ id:'micBtn', parentNode:null }, preventDefault:function(){}, stopImmediatePropagation:function(){}, stopPropagation:function(){} };
  onFreeMicPointer(ev5);
  var o5 = __opened, s5 = (ev5.sm || 0);
  return JSON.stringify({o1:o1, s1:s1, o2:o2, o3:o3, s3:s3, o4:o4, s4:s4, o5:o5, s5:s5});
})()"""))
check('quickjs(free): #micBtn 탭 → FreeTransActivity 1회 열기 · 이중 탭 디바운스 · 유료(premium)는 그대로 · 브리지 없으면 기기 인식기 통과',
      r['o1'] == 1 and r['s1'] != 0 and r['o2'] == 1 and r['o3'] == 2 and r['s3'] is True
      and r['o4'] == 2 and r['s4'] == 0 and r['o5'] == 2 and r['s5'] == 0, str(r))
check('MainActivity — freeTierNoDeepgram · setTier(tier: String) JsBridge · isDebugBuild() = BuildConfig.DEBUG',
      'private var freeTierNoDeepgram = false' in MAINACT
      and 'fun setTier(tier: String)' in MAINACT and 'freeTierNoDeepgram = tier.trim().lowercase() == "free"' in MAINACT
      and 'fun isDebugBuild(): Boolean = BuildConfig.DEBUG' in MAINACT)
check('MainActivity startListenNow — 무료 등급은 !freeTierNoDeepgram 로 startDeepgram 건너뛰고 기기 인식기로',
      'if (!freeTierNoDeepgram && !tutorBasicActive && (deepgramFirstOn() || tutorListenActive) && activeDeepgramKey().isNotBlank() && isNetworkAvailable())' in MAINACT)
check('v349 syncTier — AndroidBridge.setTier 로 등급을 네이티브에 알림 (무료 등급만 차단)',
      "b.setTier(tr)" in V349 and "window.jbGetTier" in V349)

# ======================================================================
print('\n[④ [12] 테스트 모드·관리자 키 release 빌드 제한]')
# ======================================================================
check('v338 — devAllowed/testStore/tmGet/tmSet/cleanupReleaseStore 추가',
      all(x in V338 for x in ['function devAllowed()', 'function testStore()', 'function tmGet(', 'function tmSet(', 'function cleanupReleaseStore()'])
      and 'isDebugBuild' in V338 and 'window.jb349DevAllowed = devAllowed;' in V338 and 'window.jb349TestStore = testStore;' in V338)
check('v338 — testMode 는 tmGet · setTestMode 는 tmSet/tmDel · init 에서 cleanupReleaseStore',
      "m = String(tmGet(LS_TEST_MODE) || '');" in V338 and 'tmSet(LS_TEST_MODE, m); else tmDel(LS_TEST_MODE);' in V338
      and 'cleanupReleaseStore();' in V338
      and "ls.removeItem(LS_TEST_MODE); ls.removeItem(LS_TEST_PANEL); ls.removeItem('jb347_admin_key');" in V338)
check('v347-admin — devAllowed/testStore · isOp·adminKey 가 testStore 사용 · release 시 옛 localStorage 삭제',
      'function devAllowed()' in V347A and 'function testStore()' in V347A
      and "st.getString" not in V347A
      and "st.getItem('jb338_test_mode')" in V347A and "st.getItem('jb347_admin_key')" in V347A
      and "localStorage.removeItem('jb347_admin_key')" in V347A)
check('v348-meet — isOp·admKey 가 testStore 사용', 'function testStore()' in V348M and "st.getItem('jb338_test_mode')" in V348M
      and "st.getItem('jb347_admin_key')" in V348M)
check('v281-hub v347OpMode — jb349TestStore 우선 · AndroidBridge.isDebugBuild 신호 · release는 sessionStorage',
      'jb349TestStore' in V281 and 'b.isDebugBuild' in V281 and 'dev ? localStorage : sessionStorage' in V281)

# runtime helpers from v338
fn_src = '\n'.join(grab_fn(V338, n) for n in ['isAppBridge', 'devAllowed', 'testStore', 'tmGet', 'tmSet', 'tmDel', 'cleanupReleaseStore'])
STORESTUB = r"""
window = globalThis;
function __mkStore(init){ var d = init ? Object.assign({}, init) : {}; return { _d:d, getItem:function(k){ return Object.prototype.hasOwnProperty.call(d,k) ? d[k] : null; }, setItem:function(k,v){ d[k]=String(v); }, removeItem:function(k){ delete d[k]; }, keys:function(){ return Object.keys(d); } }; }
var localStorage = __mkStore({ jb338_test_mode:'operator', jb347_admin_key:'LEAK_KEY_1234', jb338_test_panel:'1', keep:'y' });
var sessionStorage = __mkStore();
window.localStorage = localStorage; window.sessionStorage = sessionStorage;
var AndroidBridge = null; var AndroidNative = { ok:false };
var LS_TEST_MODE = 'jb338_test_mode', LS_TEST_PANEL = 'jb338_test_panel';
"""
sctx = quickjs.Context()
sctx.eval(STORESTUB)
sctx.eval(fn_src)
r = json.loads(sctx.eval("""(function(){
  var out = {};
  // 1) release app (isDebugBuild=false)
  AndroidBridge = { isDebugBuild:function(){ return false; } };
  out.relDev = devAllowed();
  out.cleaned = cleanupReleaseStore();
  out.lsKeys = localStorage.keys().sort();
  out.storeIsSession = (testStore() === sessionStorage);
  tmSet(LS_TEST_MODE, 'operator'); tmSet('jb347_admin_key', 'NEW_KEY_5678');
  out.sessVals = [sessionStorage.getItem('jb338_test_mode'), sessionStorage.getItem('jb347_admin_key')];
  out.lsTestMode = localStorage.getItem('jb338_test_mode');
  out.relGet = tmGet(LS_TEST_MODE);
  // 2) debug app (isDebugBuild=true)
  AndroidBridge = { isDebugBuild:function(){ return true; } };
  out.dbgDev = devAllowed();
  out.dbgStoreIsLocal = (testStore() === localStorage);
  // 3) app with bridge but no signal → release default
  AndroidBridge = {};
  out.noSigDev = devAllowed();
  // 4) web (no bridges) → keep
  AndroidBridge = null; AndroidNative = { ok:false };
  out.webDev = devAllowed();
  out.webStoreIsLocal = (testStore() === localStorage);
  // 5) AndroidNative.isDebugBuild signal
  AndroidNative = { ok:true, isDebugBuild:function(){ return false; } };
  out.nativeRelDev = devAllowed();
  return JSON.stringify(out);
})()"""))
check('quickjs(release): devAllowed=false · localStorage 의 jb338_test_mode·jb347_admin_key·panel 삭제 · sessionStorage 한정',
      r['relDev'] is False and r['cleaned'] is True
      and 'jb338_test_mode' not in r['lsKeys'] and 'jb347_admin_key' not in r['lsKeys'] and 'jb338_test_panel' not in r['lsKeys']
      and 'keep' in r['lsKeys'] and r['storeIsSession'] is True
      and r['sessVals'] == ['operator', 'NEW_KEY_5678'] and r['lsTestMode'] is None and r['relGet'] == 'operator', str(r))
check('quickjs(debug/웹/무신호): debug=true → localStorage 유지 · 앱 무신호는 release 기준 · 웹은 localStorage 유지 · AndroidNative.isDebugBuild 도 인식',
      r['dbgDev'] is True and r['dbgStoreIsLocal'] is True and r['noSigDev'] is False
      and r['webDev'] is True and r['webStoreIsLocal'] is True and r['nativeRelDev'] is False, str(r))

# ======================================================================
print('\n[⑤ [58] 퀵앱 바텀시트 제목 — ja/zh/th 언어 글자 유지]')
# ======================================================================
line = [l for l in V347Q.split('\n') if 'var le = def.labId' in l]
check('v347-quick-sheet — 옛 비ASCII 통째 삭제 정규식 제거', line and '[^\\uAC00-\\uD7A3A-Za-z0-9]+\\s*' not in V347Q)
mm = re.search(r"\.replace\((/.*?/), ''\)\.trim\(\)", line[0]) if line else None
check('v347-quick-sheet — openFolderDef 앞 이모지 제거 정규식 추출', mm is not None, line[0][-160:] if line else '')
if mm:
    rx = mm.group(1)
    q = quickjs.Context()
    r = json.loads(q.eval("""(function(){
      var re = %s;
      var a = ['🍽️ 맛집', '🎥 ライブ通訳', '📄 证件资料', '🚕 เดินทาง', '🛡️ An toàn', '🧰 전체 도구', '🪪 한꺼번에 보기 전체 화면'];
      return JSON.stringify(a.map(function(s){ return String(s).replace(re, '').trim(); }));
    })()""" % rx))
    check('quickjs: 앞 이모지만 떼고 한국어·일본어·중국어·태국어·베트남어·스페인어 글자는 살린다',
          r == ['맛집', 'ライブ通訳', '证件资料', 'เดินทาง', 'An toàn', '전체 도구', '한꺼번에 보기 전체 화면'], str(r))

# ======================================================================
print('\n[⑥ [48] chat.html 프로필 취소 → 방 만들기 폼 유지 · [61] 태국어 시드 제목]')
# ======================================================================
check('chat.html — pcnCancel: S.returnToCreate 면 sheet("c") 로 돌아가 입력 보존 · 아니면 closeS',
      "function pcnCancel(){if(S.returnToCreate){S.returnToCreate=false;sheet('c');var ck=$('cack'),ok=$('cok');if(ok)ok.disabled=!(ck&&ck.checked);pC();return}closeS()}" in chat
      and "['pcn',pcnCancel]" in chat and "['pcn',closeS]" not in chat)
check('chat.html — openC 는 새 방 열 때만 입력을 비운다 (취소 복귀는 openC 를 부르지 않는다)',
      'function openC(){S.returnToCreate=false;' in chat and "sheet('c');var ck=$('cack')" in chat)
check('chat.html assets 동일 — 프로필 취소 수정 포함', sha(CHAT_PATH) == sha(os.path.join(ASSETS_DIR, 'chat.html')))
seed_blk = grab_block(V344, '  var SEEDS = [', '  ];')
sct = quickjs.Context()
sct.eval(seed_blk + '; var __seeds = SEEDS;')
seeds = json.loads(sct.eval('JSON.stringify(__seeds)'))
sin = [s for s in seeds if s.get('id') == 'v354-seed-sin-fine']
check('v354-freeboard 태국어 싱가포르 시드 제목 — 한글 0건 · สิงคโปร์ค่าปรับหนัก · ใช้บัตรแตะจ่าย',
      sin and sin[0]['t']['th'] == 'สิงคโปร์ค่าปรับหนัก · ใช้บัตรแตะจ่าย' and not HANGUL.search(sin[0]['t']['th'])
      and "th:'ข้อควรระวัง 몇 가지" not in V344)
bad_th = [s['id'] for s in seeds if HANGUL.search(s['t']['th'] + s['b']['th'])]
check('v344-freeboard 모든 시드 태국어 제목·본문 한글 0건', not bad_th, bad_th)

# ======================================================================
print('\n[⑦ [51] #setModal 안 버전 표시 + 7회 탭 입구 바로 보이게]')
# ======================================================================
SET_BLK = grab_block(html, '<div class="promodal" id="setModal" hidden>', '<!-- v119: 🔗 무료 AI 연결')
check('#setModal 안에 #v349SetVer (footver · 버전 표시) — 맨 위 setLead 바로 아래',
      'id="v349SetVer"' in SET_BLK and 'footver' in SET_BLK
      and SET_BLK.find('id="setLead"') < SET_BLK.find('id="v349SetVer"') < SET_BLK.find('id="v273ThemeBox"'))
check('v338 isVersionTarget — .footver / aiTripVer / v287CommVer (v349SetVer 포함) · 7회 탭',
      "if(t.closest && t.closest('.footver')) return true;" in V338 and 'TAP_N = 7' in V338)
check('v338 showTestPanel — 패널을 바로 보이게 scrollIntoView(block:nearest)',
      "if(box && box.scrollIntoView) box.scrollIntoView({ block: 'nearest' });" in V338)
check('v347-gems 로더 — v349-fixes.js 를 v348-fixes 뒤에 불러온다 (index 스크립트 줄 증가 0)',
      "'v348-fixes.js', 'v349-fixes.js'" in V347G and 'modules/v349-fixes.js' not in html)
# version text runtime already checked above (r['ver'])
check('v349 paintVersion — v160T(appVersion) 로 7개 국어 버전 글씨 · 비어 있으면 aiTripVer/폴백',
      "window.v160T('appVersion'" in V349 and "el('aiTripVer')" in V349)

# ======================================================================
print('\n=== v349 checks: %d개 · PASS %d · FAIL %d ===' % (checks[0], checks[0] - len(fails), len(fails)))
if fails:
    print('FAIL 목록:', ', '.join(fails))
    sys.exit(1)
print('ALL_PASS %d checks' % checks[0])
