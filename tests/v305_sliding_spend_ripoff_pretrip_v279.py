# -*- coding: utf-8 -*-
"""v305 검사 — June bee v305 (1.0.156) 🍽️ 비서 하단 5개 메뉴 슬라이딩 · 🧾 지출 통화 보호 ·
     📋 총주문↔🧾 영수증↔🧾 지출 합산 연동 · 🎙️ 음성 간편 입력 · 💸 바가지 판독기 리뉴얼 ·
     📋 여행 전 필수 등록 개선 · 🛡️ v279 IIFE 스코프 P1 수정

  ① 버전 305 / 1.0.156 · v305 공지 7개 국어 맨 위 · assets SHA · esprima · index.html ≤ 4.29MB · 7개 국어
  ② 비서 하단 5개 메뉴 좌우 슬라이딩 (1 메뉴주문 ↔ 2 총주문 ↔ 3 영수증 ↔ 4 지출 합산 ↔ 5 바가지 판독기)
     · 점 표시 1/5~5/5 · 양 끝 HARD BOUNDARY STOP · 입력칸·버튼·가로 스크롤러 스와이프 무시 · |dx|≥56 & >1.4|dy|
  ③ P1 — 🧾 지출 합산 숙소 통화 오인식: fxParsePrice "KRW 128,893" · v193HotelExpense 원/바트/엔/달러 보존
     · ⚠️ 통화 확인 + KRW로 바꾸기 · 항목별 통화·금액 인라인 수정
  ④ 📋 총주문 [+ 지출 합산에 넣기] · 영수증 비슷한 금액 교체 confirm · + 직접 입력 · 🎙️ 음성 간편 입력 파서
  ⑤ 💸 바가지 판독기 — 🟢/🟡/🔴 색 배지 · 오렌지/크림 리디자인 · 빈 화면(안내·예시 칩·미리 보기) · 다시 듣기/멈추기 숨김 ·
     🔎 구글 렌즈로 같은 제품 찾기 기본 버튼
  ⑥ 📋 여행 전 필수 등록 — ✅ 카드 불투명 · 비자 자동 체크 차단 · 승인서/PDF/QR 첨부 → 입국심사 보기 연결 ·
     ↺ 확인 완료 해제 자리 유지
  ⑦ 🛡️ 공식 사이트 · 대행 바가지 판독기 비자 화면 미노출(v290 IIFE) — window.jb279 호출 + 전역 별칭 + prep 모듈 보장

  python3 tests/v305_sliding_spend_ripoff_pretrip_v279.py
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
VER = '1.0.156'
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
    for ind in (2, 4, 0):
        i = src.find('\n' + ' ' * ind + 'function ' + name + '(')
        if i >= 0:
            j = src.find('\n' + ' ' * ind + 'function ', i + 5)
            k = src.find('\n' + ' ' * ind + '(function ', i + 5)
            ends = [x for x in [j, k, len(src)] if x > 0]
            return src[i:min(ends)]
    return ''


def mod(name):
    fp = os.path.join(ROOT, 'modules', name)
    return open(fp, encoding='utf-8').read() if os.path.exists(fp) else ''


def sha(fp):
    return hashlib.sha256(open(fp, 'rb').read()).hexdigest()


HUB = mod('v281-hub.js')
V238 = mod('v238-v279.js')
V305_BLK = HUB[HUB.find('/* =====================================================================\n   v305 🍽️ 비서 하단'):
                HUB.find('\ntry{ if(typeof window !== "undefined"){ window.jb290Loaded && window.jb290Loaded("hub"); } }catch(e){}')]

# ======================================================================
print('\n[① 버전 305 / 1.0.156 · v305 공지 7개 국어 · 자산 SHA · esprima · 4.29MB]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 356 · versionName 1.0.156', vc is not None and int(vc.group(1)) == 356 and vn is not None and vn.group(1) == VER)
check('1.0.156 정확히 9군데 · 1.0.104 잔존 0 · 폴백/상수 305', html.count(VER) == 9 and html.count('1.0.104') == 0
      and "ver = '1.0.' + '156'" in html and "var V265_VERSION = '1.0.' + '156', V265_VERSION_CODE = 356;" in html,
      str(html.count(VER)))
size_b = os.path.getsize(path)
check('index.html 4.29MB(4,290,000B) 이하', size_b <= 4290000, str(size_b))
check('assets/index.html SHA-256 일치', sha(path) == sha(os.path.join(ASSETS, 'index.html')))
bad_mod = [m for m in MODULES if sha(os.path.join(ROOT, 'modules', m)) != sha(os.path.join(ASSETS, 'modules', m))]
check('9개 모듈 assets SHA-256 일치', not bad_mod, str(bad_mod))
blocks = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js, err_js = True, ''
for bi, b in enumerate(blocks):
    if not b.strip():
        continue
    try:
        esprima.parseScript(b)
    except Exception as e:  # noqa: BLE001
        ok_js, err_js = False, 'block %d: %s' % (bi, str(e)[:140]); break
check('esprima — 인라인 스크립트 문법 통과 (%d블록)' % len(blocks), ok_js, err_js)
ok_mod, err_mod = True, ''
for m in MODULES:
    try:
        esprima.parseScript(mod(m))
    except Exception as e:  # noqa: BLE001
        ok_mod, err_mod = False, m + ': ' + str(e)[:120]; break
check('esprima — modules 9개 문법 통과', ok_mod, err_mod)
cards = re.findall(r'✨ June bee v305 업데이트</b><span class="ntx">([^<]*)</span>', html)
check('v305 공지 7개 국어 · 비한국어 한글 0건 · 한국어에 5개 메뉴/슬라이딩/통화/KRW/음성/렌즈/비자/IIFE',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)]
      and all(k in cards[0] for k in ['5개 메뉴', '1/5~5/5', 'KRW→THB', '⚠️ 통화 확인', 'KRW로 바꾸기', '지출 합산에 넣기',
                                      '음성 간편 입력', '구글 렌즈', '비자', 'IIFE']), str(len(cards)))
check('v305 카드가 각 언어 noticeBody 맨 위 · 순서 v305 < v304 < v303',
      all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v355 " % lg) in html for lg in LANGS)
      and html.find('✨ June bee v311 ') < html.find('✨ June bee v304 ') < html.find('✨ June bee v303 '))

print('\n[② 5개 메뉴 좌우 슬라이딩 — 순서·점 표시·양 끝 HARD STOP·무시 규칙]')
check('V305_SCREENS 순서 1 menuFullModal → 2 totalOrderModal → 3 receiptModal → 4 ledgerModal → 5 ripoffModal',
      all(("id:'%s'" % x) in V305_BLK for x in ['menuFullModal', 'totalOrderModal', 'receiptModal', 'ledgerModal', 'ripoffModal'])
      and V305_BLK.find("id:'menuFullModal'") < V305_BLK.find("id:'totalOrderModal'") < V305_BLK.find("id:'receiptModal'")
      < V305_BLK.find("id:'ledgerModal'") < V305_BLK.find("id:'ripoffModal'"))
check('단계 점 표시 — v305steps · v305dot · v305stepnum (n/5 · 메뉴 이름) · 탭으로 이동 data-v305-goto',
      'v305steps' in V305_BLK and 'v305dot' in V305_BLK and 'v305stepnum' in V305_BLK and 'data-v305-goto' in V305_BLK
      and "(active + 1) + '/' + V305_N" in V305_BLK)
check('HARD BOUNDARY STOP — 1(메뉴주문)에서 오른쪽 · 5(바가지)에서 왼쪽은 block(밖으로 안 나감)',
      "if(dx < 0 && idx >= V305_N - 1){ v305Bounce(idx, 'L'); return 'block'; }" in V305_BLK
      and "if(dx > 0 && idx <= 0){ v305Bounce(idx, 'R'); return 'block'; }" in V305_BLK)
check('스와이프 무시 — INPUT/TEXTAREA/SELECT/BUTTON/A/role=slider · 가로 스크롤러 · #v209Stage',
      all(x in V305_BLK for x in ["tag === 'INPUT'", "tag === 'TEXTAREA'", "tag === 'SELECT'", "tag === 'BUTTON'", "tag === 'A'",
                                  "role === 'slider'", 'scW > clW + 4', "id === 'v209Stage'"]))
check('임계값 — |dx| >= 56 && |dx| > |dy| * 1.4 · 한 손가락만', 'Math.abs(dx) < 56 || Math.abs(dx) <= Math.abs(dy) * 1.4' in V305_BLK
      and 'e.touches.length !== 1' in V305_BLK)
check('index v178SwipeBlocked — 5개 화면 안에서는 전역 스와이프 닫기 차단 (v305SwipeIgnore)',
      'window.v305SwipeIgnore(node)' in func_src(raw_html, 'v178SwipeBlocked'))
check('index v178SwipeEnd — v305SlideGate 를 먼저 보고 block 이면 창 유지 · handled 면 전환',
      'window.v305SlideGate(L.id, dx)' in func_src(raw_html, 'v178SwipeEnd')
      and "if(v305g === 'block') return '';" in func_src(raw_html, 'v178SwipeEnd'))
check('index v209MenuWire — 메뉴 사진 화면 왼쪽 밀기는 v305 가 맡고 v305MenuGuard 가 기존 페이지 열기를 멈춤',
      'window.v305MenuGuard && window.v305MenuGuard()) return;' in html)
check('v305SlideGate 연결 + window.v305SlideGate/v305SwipeIgnore/v305MenuGuard 노출',
      all(x in V305_BLK for x in ['window.v305SlideGate = v305SlideGate', 'window.v305SwipeIgnore = v305SwipeIgnore', 'window.v305MenuGuard = v305MenuGuard']))

print('\n[③ P1 — 숙소 통화 오인식(KRW→THB) 수정 · 통화 확인/바꾸기 · 항목 인라인 수정]')
FX = html[html.find('  var FX_FALLBACK = {'):html.find('  /* ---- 🍽️ 메뉴판 주문표 ---- */', html.find('  var FX_FALLBACK = {'))]
JS_FX = r'''
var out = {};
out.krwPrefix = fxParsePrice('KRW 128,893', 'THB');
out.krwWon = fxParsePrice('128,893원', 'THB');
out.krwSym = fxParsePrice('₩128,893', 'THB');
out.thbPrefix = fxParsePrice('THB 2,450', 'THB');
out.jpyPrefix = fxParsePrice('JPY 5,000', 'THB');
out.usdPrefix = fxParsePrice('USD 120.50', 'THB');
out.old200 = fxParsePrice('200.-', 'THB');
out.oldBaht = fxParsePrice('฿200.-', 'THB');
out.bare = fxParsePrice('2,450', 'THB');
JSON.stringify(out);
'''
try:
    fx = json.loads(quickjs.Context().eval(FX + JS_FX))
except Exception as e:  # noqa: BLE001
    fx = {}
    print('  quickjs(fx) 오류:', str(e)[:200])
check("fxParsePrice('KRW 128,893','THB') → KRW 128893 (THB 오인식 수정)",
      isinstance(fx.get('krwPrefix'), dict) and fx['krwPrefix'].get('cur') == 'KRW' and fx['krwPrefix'].get('amount') == 128893, str(fx.get('krwPrefix')))
check("fxParsePrice('128,893원'/'₩128,893','THB') → KRW 128893 · 'THB 2,450' → THB · 'JPY 5,000' → JPY · 'USD 120.50' → USD",
      (fx.get('krwWon') or {}).get('cur') == 'KRW' and (fx.get('krwSym') or {}).get('cur') == 'KRW'
      and (fx.get('thbPrefix') or {}).get('cur') == 'THB' and (fx.get('thbPrefix') or {}).get('amount') == 2450
      and (fx.get('jpyPrefix') or {}).get('cur') == 'JPY' and (fx.get('usdPrefix') or {}).get('cur') == 'USD'
      and abs((fx.get('usdPrefix') or {}).get('amount', 0) - 120.5) < 0.01, str([fx.get('krwWon'), fx.get('thbPrefix'), fx.get('jpyPrefix'), fx.get('usdPrefix')]))
check("기존 표기 유지 — '200.-' '฿200.-' → THB 200 · 맨 숫자 '2,450' → 현지 THB",
      (fx.get('old200') or {}).get('cur') == 'THB' and (fx.get('old200') or {}).get('amount') == 200
      and (fx.get('oldBaht') or {}).get('cur') == 'THB' and (fx.get('bare') or {}).get('amount') == 2450, str(fx.get('old200')))
HEX = func_src(raw_html, 'v193HotelExpense')
check('v193HotelExpense — 가격 표시(원/바트/엔/달러)·rec.currency 를 지켜 통화 보존',
      'v305m' in HEX and "cur = v305m[1] ? 'KRW'" in HEX and 'rec.currency' in HEX and 'J.fxParsePrice(price, local)' in HEX)
JS_HEX = r'''
var __fx = (function(){
''' + FX + r'''
return { fxParsePrice:fxParsePrice };
})();
var __list = [];
var window = {
  JB136: { fxParsePrice:__fx.fxParsePrice },
  jbFx: { local:function(){ return 'THB'; }, home:function(){ return 'KRW'; } },
  jbTripLedger: { load:function(){ return __list; }, save:function(l){ __list = l; return true; }, paint:function(){},
    home:function(a,c){ if(c==='THB') return a*39.3; if(c==='KRW') return a; if(c==='JPY') return a*9.3; return a; },
    add:function(e){ e.id='e'+(__list.length+1); e.home = this.home(e.amount, e.cur); __list.push(e); return true; } }
};
var toast = function(){};
''' + HEX + r'''
var out = {};
out.r1 = v193HotelExpense({ name:'Siam At Siam Design Hotel Pattaya', price:'KRW 128,893', date:'2026-12-21' });
out.h1 = __list[0] || null;
out.r2 = v193HotelExpense({ name:'Bare KRW hotel', price:'128,893', currency:'KRW', date:'2026-12-22' });
out.h2 = __list[1] || null;
out.r3 = v193HotelExpense({ name:'Thai hotel', price:'THB 2,450', date:'2026-12-23' });
out.h3 = __list[2] || null;
out.r4 = v193HotelExpense({ name:'Won hotel', price:'128,893원', date:'2026-12-24' });
out.h4 = __list[3] || null;
JSON.stringify(out);
'''
try:
    hx = json.loads(quickjs.Context().eval(JS_HEX))
except Exception as e:  # noqa: BLE001
    hx = {}
    print('  quickjs(hotel) 오류:', str(e)[:300])
check("숙소 'KRW 128,893' → cur KRW · amount 128893 · home 128893 (₩5,065,354 폭탄 방지)",
      (hx.get('h1') or {}).get('cur') == 'KRW' and (hx.get('h1') or {}).get('amount') == 128893 and (hx.get('h1') or {}).get('home') == 128893, str(hx.get('h1')))
check("숙소 '128,893' + currency KRW → KRW · '128,893원' → KRW · 'THB 2,450' → THB 2450 (home 2450×39.3)",
      (hx.get('h2') or {}).get('cur') == 'KRW' and (hx.get('h2') or {}).get('home') == 128893
      and (hx.get('h4') or {}).get('cur') == 'KRW' and (hx.get('h4') or {}).get('home') == 128893
      and (hx.get('h3') or {}).get('cur') == 'THB' and (hx.get('h3') or {}).get('amount') == 2450
      and abs((hx.get('h3') or {}).get('home', 0) - 2450 * 39.3) < 1, str([hx.get('h2'), hx.get('h3'), hx.get('h4')]))
check('v212LedgerRow — v305LedgerRow 훅 호출 · 직접 입력/총주문 from 라벨',
      'window.v305LedgerRow(row, am, e, vt)' in raw_html and 'window.v305Label(e.from)' in raw_html)
check('통화 경고 조건 — 외화 & (환산 3,000,000원 초과 또는 큰 숫자 30배 이상) · 인라인 수정 버튼 data-v305-edit · ⚠️ 통화 확인 + KRW로 바꾸기',
      'hv > 3000000' in V305_BLK and 'hv >= a * 30' in V305_BLK and "data-v305-edit" in V305_BLK
      and 'v305warn' in V305_BLK and 'v305fixkrw' in V305_BLK and "v305T('curWarn')" in V305_BLK and "v305T('toKrw')" in V305_BLK
      and 'data-v305-fixkrw' in V305_BLK and 'v305editbox' in V305_BLK)

# ======================================================================
# quickjs — hub v305 블록 전체 실행 (DOM 스텁)
# ======================================================================
MOCK_DOM = r'''
var __log = [];
var __els = {};
function __mkEl(id){
  return { id:id||'', nodeName:'DIV', className:'', style:{}, children:[], parentNode:null, hidden:false,
    textContent:'', innerHTML:'', attributes:{}, value:'', disabled:false, src:'', title:'', checked:false,
    classList:{ _s:{}, add:function(){}, remove:function(){}, contains:function(){ return false; }, toggle:function(){} },
    setAttribute:function(k,v){ this.attributes[k]=String(v); }, getAttribute:function(k){ return this.attributes[k]!=null?this.attributes[k]:null; },
    removeAttribute:function(k){ delete this.attributes[k]; },
    appendChild:function(c){ this.children.push(c); c.parentNode=this; return c; },
    insertBefore:function(c,r){ this.children.unshift(c); c.parentNode=this; return c; },
    removeChild:function(c){ var i=this.children.indexOf(c); if(i>=0) this.children.splice(i,1); return c; },
    addEventListener:function(){}, removeEventListener:function(){},
    querySelectorAll:function(){ return []; }, querySelector:function(){ return null; },
    closest:function(){ return null; }, focus:function(){}, click:function(){} };
}
var __SIDS = ['menuFullModal','menuFullHead','totalOrderModal','v205TotalHead','receiptModal','v205RcpHead','ledgerModal','jbLedgerHead','ripoffModal','ripoffHead'];
for(var __i=0; __i<__SIDS.length; __i++){ __els[__SIDS[__i]] = __mkEl(__SIDS[__i]); }
['menuFullHead','v205TotalHead','v205RcpHead','jbLedgerHead','ripoffHead'].forEach(function(h){ __els[h].parentNode = __els[h.replace('Head','Modal')]; });
['v305Empty','ripoffVerdict','ripoffAns','ripoffImg','ripoffRing','ripoffSpeakBtn','ripoffStopBtn','v305LensBtn'].forEach(function(id){ __els[id] = __mkEl(id); });
__els['ripoffVerdict'].hidden = true; __els['ripoffAns'].hidden = true; __els['ripoffImg'].hidden = true; __els['ripoffRing'].hidden = true;
var document = {
  body: __mkEl('body'), head: __mkEl('head'), documentElement: __mkEl('html'),
  getElementById:function(id){ return __els[id] || null; },
  createElement:function(t){ return __mkEl(''); },
  addEventListener:function(){},
  querySelectorAll:function(){ return []; }
};
var __store = {};
var localStorage = { getItem:function(k){ return __store[k]==null?null:__store[k]; }, setItem:function(k,v){ __store[k]=String(v); }, removeItem:function(k){ delete __store[k]; } };
var __toasts = [];
function toast(m){ __toasts.push(String(m)); }
var __confirmMsgs = [], __confirmRet = true;
var __list = [];
var window = {
  document: document, localStorage: localStorage, toast: toast,
  setTimeout: function(f){ return 0; }, clearTimeout: function(){},
  v234Toast: function(m){ __toasts.push(String(m)); },
  isFinite: isFinite, Number: Number, String: String, Math: Math, JSON: JSON, Date: Date, Object: Object, Array: Array, RegExp: RegExp,
  console: { log:function(){} },
  confirm: function(m){ __confirmMsgs.push(String(m)); return __confirmRet; },
  jbFx: { home:function(){ return 'KRW'; }, local:function(){ return 'THB'; }, rates:function(){ return {}; }, manual:function(){ return null; } },
  JB136: { fxAmtLabel:function(a,c){ return c + ' ' + a; }, fxConvert:function(a,f,t,rates,man){ var r={THB:39.3,KRW:1,JPY:9.3,USD:1400,THB2:1}; if(!r[f]||!r[t]) return null; return { amount:a*r[f]/r[t] }; }, FX_FALLBACK:{THB:39.3,KRW:1,JPY:9.3,USD:1400} },
  jbTripLedger: { load:function(){ return __list.slice(); }, save:function(l){ __list.length=0; for(var i=0;i<l.length;i++) __list.push(l[i]); return true; },
    add:function(e){ if(!e.id) e.id='e'+( __list.length + 1 + Math.floor(Math.random()*1000)); __list.push(e); return true; },
    paint:function(){}, home:function(a,c){ var r={THB:39.3,KRW:1,JPY:9.3,USD:1400}; return a*(r[c]||1); }, today:function(){ return '2026-12-21'; },
    open:function(){ __els['ledgerModal'].hidden=false; __log.push('open:ledger'); }, close:function(){ __els['ledgerModal'].hidden=true; __log.push('close:ledger'); } },
  jb197Menu: { open:function(){ __els['menuFullModal'].hidden=false; __log.push('open:menu'); }, close:function(){ __els['menuFullModal'].hidden=true; __log.push('close:menu'); } },
  v205TotalOpen: function(){ __els['totalOrderModal'].hidden=false; __log.push('open:total'); },
  v205TotalClose: function(){ __els['totalOrderModal'].hidden=true; __log.push('close:total'); },
  v205ReceiptOpen: function(){ __els['receiptModal'].hidden=false; __log.push('open:receipt'); },
  v205ReceiptClose: function(){ __els['receiptModal'].hidden=true; __log.push('close:receipt'); },
  jbRipoff: { open:function(){ __els['ripoffModal'].hidden=false; __log.push('open:ripoff'); }, close:function(){ __els['ripoffModal'].hidden=true; __log.push('close:ripoff'); }, run:function(){ __log.push('run'); return true; } },
  jbTripLedgerOpen: function(){}
};
window.window = window;
var __toastsRef = __toasts;
'''
ctx = quickjs.Context()
ctx.eval(MOCK_DOM)
try:
    ctx.eval(V305_BLK)
    block_ok = True
except Exception as exc:  # noqa: BLE001
    block_ok = False
    print('  quickjs(v305 block) 오류:', str(exc)[:300])
check('hub v281-v305 블록 quickjs 로드 (v305 객체 생성)', block_ok and ctx.eval('typeof window.v305 === "object" && typeof window.v305.slideGate === "function"') is True)

if block_ok:
    print('\n[②-quickjs] 5개 화면 슬라이딩 실동작 — 1→2→3→4→5 / 5→4→3→2→1 · 양 끝 정지')
    S1 = r'''
var out = {};
window.v305.slideTo(0, 'L'); __log.length = 0;
out.at0 = !__els['menuFullModal'].hidden;
out.b0 = window.v305.slideGate('menuFullModal', 150);          // 1에서 오른쪽 → 정지
out.afterB0 = { menu:!__els['menuFullModal'].hidden, log:__log.slice(0, 5) };
out.s1 = window.v305.slideGate('menuFullModal', -150);         // 1→2
out.at1 = { total:!__els['totalOrderModal'].hidden, menu:__els['menuFullModal'].hidden };
out.s2 = window.v305.slideGate('totalOrderModal', -150);       // 2→3
out.s3 = window.v305.slideGate('receiptModal', -150);          // 3→4
out.s4 = window.v305.slideGate('ledgerModal', -150);           // 4→5
out.at4 = { rip:!__els['ripoffModal'].hidden, ledger:__els['ledgerModal'].hidden };
__log.length = 0;
out.b4 = window.v305.slideGate('ripoffModal', -150);           // 5에서 왼쪽 → 정지
out.afterB4 = { rip:!__els['ripoffModal'].hidden, log:__log.slice(0, 5) };
out.back1 = window.v305.slideGate('ripoffModal', 150);         // 5→4
out.at3 = { ledger:!__els['ledgerModal'].hidden, rip:__els['ripoffModal'].hidden };
out.back2 = window.v305.slideGate('ledgerModal', 150);
out.back3 = window.v305.slideGate('receiptModal', 150);
out.back4 = window.v305.slideGate('totalOrderModal', 150);
out.at0b = { menu:!__els['menuFullModal'].hidden, total:__els['totalOrderModal'].hidden };
out.unknown = window.v305.slideGate('aiModal', -150);
out.ignBtn = window.v305.startIgnored({ nodeName:'BUTTON', parentNode:{ nodeName:'DIV', id:'ledgerModal' } });
out.ignInp = window.v305.startIgnored({ nodeName:'INPUT', parentNode:{ nodeName:'DIV', id:'ledgerModal' } });
out.ignDiv = window.v305.startIgnored({ nodeName:'DIV', parentNode:{ nodeName:'BODY' } });
JSON.stringify(out);
'''
    try:
        s1 = json.loads(ctx.eval(S1))
    except Exception as exc:  # noqa: BLE001
        s1 = {}
        print('  quickjs(slide) 오류:', str(exc)[:200])
    check("1(메뉴주문)에서 오른쪽 밀기 → 'block' · 그대로 메뉴주문(다른 화면 안 열림)",
          s1.get('b0') == 'block' and s1.get('afterB0', {}).get('menu') is True
          and not any(str(x).startswith('open:') for x in s1.get('afterB0', {}).get('log', [])), str(s1.get('afterB0')))
    check('1→2→3→4→5 슬라이드 handled · 각 단계 해당 화면만 열림',
          s1.get('s1') == 'handled' and s1.get('at1') == {'total': True, 'menu': True} if False else
          (s1.get('s1') == 'handled' and s1.get('at1', {}).get('total') is True and s1.get('at1', {}).get('menu') is True
           and s1.get('s2') == 'handled' and s1.get('s3') == 'handled' and s1.get('s4') == 'handled'
           and s1.get('at4', {}).get('rip') is True and s1.get('at4', {}).get('ledger') is True), str(s1.get('at4')))
    check("5(바가지 판독기)에서 왼쪽 밀기 → 'block' · 그대로 판독기(밖으로 안 나감)",
          s1.get('b4') == 'block' and s1.get('afterB4', {}).get('rip') is True
          and not any(str(x).startswith('open:') for x in s1.get('afterB4', {}).get('log', [])), str(s1.get('afterB4')))
    check('5→4→3→2→1 거꾸로 슬라이드 · 마지막에 메뉴주문 · 5개 외 modal 은 무시(unknown "")',
          s1.get('back1') == 'handled' and s1.get('at3', {}).get('ledger') is True and s1.get('back4') == 'handled'
          and s1.get('at0b', {}).get('menu') is True and s1.get('unknown') == '', str(s1.get('at0b')))
    check('입력칸·버튼에서 시작한 스와이프는 무시 · 일반 영역은 허용',
          s1.get('ignBtn') is True and s1.get('ignInp') is True and s1.get('ignDiv') is False)

    print('\n[③④-quickjs] 통화 경고·KRW 바꾸기·인라인 수정 · 음성 파서 · 총주문→지출 · 영수증 교체 확인')
    S2 = r'''
var out = {};
__list.length = 0;
var h1 = { id:'h1', from:'hotel', shop:'Siam At Siam Design Hotel Pattaya', cur:'THB', amount:128893, home:5065354, homeCur:'KRW', date:'2026-12-21', items:'' };
var ok1 = { id:'ok1', from:'receipt', shop:'세븐일레븐', cur:'THB', amount:129, home:5069.7, homeCur:'KRW', date:'2026-12-21', items:'' };
var big1 = { id:'b1', from:'manual', shop:'시장', cur:'THB', amount:50000, home:0, date:'2026-12-21', items:'' };
__list.push(h1, ok1, big1);
out.warnH1 = window.v305.curWarn(h1);
out.warnOk = window.v305.curWarn(ok1);
out.warnKrw = window.v305.curWarn({ cur:'KRW', amount:128893, home:128893 });
out.warn30x = window.v305.curWarn(big1);
out.fix = window.v305.fixKrw('h1');
out.h1after = { cur:__list[0].cur, amount:__list[0].amount, home:__list[0].home, homeCur:__list[0].homeCur };
out.edit = window.v305.saveEdit('ok1', 'JPY', 5000);
out.ok1after = { cur:__list[1].cur, amount:__list[1].amount, home:__list[1].home };
out.pv1 = window.v305.parseVoice('택시비 200바트');
out.pv2 = window.v305.parseVoice('편의점 4500원');
out.pv3 = window.v305.parseVoice('커피 120밧');
out.pv4 = window.v305.parseVoice('라면 500엔');
out.pv5 = window.v305.parseVoice('1만원 점심');
out.pv6 = window.v305.parseVoice('mango 120 baht');
// 총주문 → 지출 합산 (원 통화 보존 + 중복 방지)
__list.length = 0;
window.v205TotalLoad = function(){ return { cur:'THB', total:585, home:22347, homeCur:'KRW', items:[{ ko:'팟타이', qty:2 }, { ko:'쏨땀', qty:1 }] }; };
out.add1 = window.v305.addToSpend();
out.addedEntry = __list[0] || null;
out.add2 = window.v305.addToSpend();      // 두 번째 클릭 → 중복 거부
out.listLen = __list.length;
// 영수증 교체 확인 — 총주문 기록과 같은 날 ±20% 금액
__list.length = 0;
__list.push({ id:'t1', from:'total', shop:'📋 총주문', cur:'KRW', amount:100000, home:100000, date:'2026-12-21', items:'팟타이 ×2' });
__confirmMsgs.length = 0; __confirmRet = true;
out.rcptAdd = window.jbTripLedger.add({ from:'receipt', shop:'팟타이집', cur:'KRW', amount:105000, items:'팟타이', date:'2026-12-21' });
out.afterReplace = __list.map(function(e){ return e.from + ':' + e.amount; });
out.confMsgs = __confirmMsgs.slice();
// 둘 다 유지
__list.length = 0;
__list.push({ id:'t2', from:'total', shop:'📋 총주문', cur:'KRW', amount:100000, home:100000, date:'2026-12-21', items:'' });
__confirmMsgs.length = 0; __confirmRet = false;
window.jbTripLedger.add({ from:'receipt', shop:'다른집', cur:'KRW', amount:95000, items:'', date:'2026-12-21' });
out.afterKeep = __list.map(function(e){ return e.from + ':' + e.amount; });
// 다른 날/금액 차이 크면 질문 없음
__list.length = 0;
__list.push({ id:'t3', from:'total', shop:'📋 총주문', cur:'KRW', amount:100000, home:100000, date:'2026-12-20', items:'' });
__confirmMsgs.length = 0;
window.jbTripLedger.add({ from:'receipt', shop:'다른날', cur:'KRW', amount:100000, items:'', date:'2026-12-21' });
out.noAskOtherDay = __confirmMsgs.length;
// 바가지 판독기 빈 화면 ↔ 결과 표시
window.v305.ripoffPaint();
out.emptyShown = !__els['v305Empty'].hidden;
out.speakHidden0 = __els['ripoffSpeakBtn'].hidden === true && __els['ripoffStopBtn'].hidden === true && __els['ripoffSpeakBtn'].disabled === true;
__els['ripoffAns'].hidden = false; __els['ripoffAns'].textContent = '보통 60~100밧';
window.v305.ripoffPaint();
out.emptyHiddenAfter = __els['v305Empty'].hidden === true;
out.speakShown = __els['ripoffSpeakBtn'].hidden === false && __els['ripoffStopBtn'].hidden === false;
__els['ripoffRing'].hidden = false;   // 비교 중
window.v305.ripoffPaint();
out.speakBusyHidden = __els['ripoffSpeakBtn'].hidden === true;
JSON.stringify(out);
'''
    try:
        s2 = json.loads(ctx.eval(S2))
    except Exception as exc:  # noqa: BLE001
        s2 = {}
        print('  quickjs(spend) 오류:', str(exc)[:300])
    check('⚠️ 통화 확인 — THB 128,893(₩5,065,354) True · 정상 THB 129 False · KRW False · 30배 큰 숫자 True',
          s2.get('warnH1') is True and s2.get('warnOk') is False and s2.get('warnKrw') is False and s2.get('warn30x') is True, str([s2.get('warnH1'), s2.get('warnOk'), s2.get('warn30x')]))
    check('KRW로 바꾸기 — cur KRW · home=amount · homeCur KRW',
          s2.get('fix') is True and s2.get('h1after') == {'cur': 'KRW', 'amount': 128893, 'home': 128893, 'homeCur': 'KRW'}, str(s2.get('h1after')))
    check('항목 인라인 수정 saveEdit — 통화 JPY·금액 5000 → home 환산', s2.get('edit') is True and s2.get('ok1after') == {'cur': 'JPY', 'amount': 5000, 'home': 46500}, str(s2.get('ok1after')))
    check('음성 파서 — "택시비 200바트"→택시비/200/THB · "편의점 4500원"→편의점/4500/KRW · "커피 120밧"→커피/120/THB',
          s2.get('pv1') == {'title': '택시비', 'amount': 200, 'cur': 'THB', 'raw': '택시비 200바트'}
          and s2.get('pv2') == {'title': '편의점', 'amount': 4500, 'cur': 'KRW', 'raw': '편의점 4500원'}
          and s2.get('pv3') == {'title': '커피', 'amount': 120, 'cur': 'THB', 'raw': '커피 120밧'}, str(s2.get('pv1')))
    check('음성 파서 — "라면 500엔"→JPY 500 · "1만원 점심"→KRW 10000 · "mango 120 baht"→mango/THB 120',
          (s2.get('pv4') or {}).get('cur') == 'JPY' and (s2.get('pv4') or {}).get('amount') == 500
          and (s2.get('pv5') or {}).get('cur') == 'KRW' and (s2.get('pv5') or {}).get('amount') == 10000
          and (s2.get('pv6') or {}).get('cur') == 'THB' and (s2.get('pv6') or {}).get('amount') == 120, str([s2.get('pv4'), s2.get('pv5'), s2.get('pv6')]))
    check('+ 지출 합산에 넣기 — from total · 원 통화 THB 585 · home 22347 · 두 번째 클릭 중복 거부',
          s2.get('add1') is True and (s2.get('addedEntry') or {}).get('from') == 'total' and (s2.get('addedEntry') or {}).get('cur') == 'THB'
          and (s2.get('addedEntry') or {}).get('amount') == 585 and (s2.get('addedEntry') or {}).get('home') == 22347
          and s2.get('add2') is False and s2.get('listLen') == 1, str(s2.get('addedEntry')))
    check('영수증 비슷한 금액(±20%·같은 날) → confirm "기존 총주문 기록을 영수증 확정 금액으로 교체할까요?" · 교체 시 총주문 줄 삭제 후 영수증만',
          s2.get('rcptAdd') is True and s2.get('afterReplace') == ['receipt:105000']
          and s2.get('confMsgs') and '기존 총주문 기록을 영수증 확정 금액으로 교체할까요?' in s2['confMsgs'][0], str(s2.get('afterReplace')))
    check('취소(둘 다 유지) → 총주문 + 영수증 둘 다 · 다른 날은 질문 0',
          s2.get('afterKeep') == ['total:100000', 'receipt:95000'] and s2.get('noAskOtherDay') == 0, str(s2.get('afterKeep')))
    check('💸 빈 화면 — 결과 없을 때 v305Empty 표시 & 다시 듣기/멈추기 숨김+비활성 · 결과 나오면 빈 화면 숨김 & 버튼 표시 · 비교 중엔 숨김',
          s2.get('emptyShown') is True and s2.get('speakHidden0') is True and s2.get('emptyHiddenAfter') is True
          and s2.get('speakShown') is True and s2.get('speakBusyHidden') is True, str([s2.get('emptyShown'), s2.get('speakHidden0'), s2.get('speakShown')]))

print('\n[④ 소스 — 총주문 버튼 · 직접 입력/음성 · 💸 판독기 리뉴얼]')
check('📋 총주문 하단 [+ 지출 합산에 넣기] — #v305TotalToSpend 를 #v205TotalBar 맨 앞에 · from total 로 add · 중복 방지',
      'v305TotalToSpend' in V305_BLK and "b.textContent = v305T('addToSpend')" in V305_BLK and 'bar.insertBefore(b, bar.firstChild)' in V305_BLK
      and "from:'total'" in V305_BLK and "v305T('alreadySpend')" in V305_BLK)
check('🧾 지출 합산 + 직접 입력 — #v305ManualBtn · #v305ManualForm(이름·금액·통화·날짜) · 저장 → from manual',
      all(x in V305_BLK for x in ['v305ManualBtn', 'v305ManualForm', 'v305ManTitle', 'v305ManAmt', 'v305ManCur', 'v305ManDate', 'v305ManSave',
                                  "v305T('manualBtn')", "from:'manual'", 'v305ManualSave']))
print('\n[④-quickjs] 직접 입력 저장 · 음성 적용')
S3 = r'''
var out = {};
__list.length = 0;
__els['v305ManTitle'] = __mkEl('v305ManTitle'); __els['v305ManAmt'] = __mkEl('v305ManAmt');
__els['v305ManCur'] = __mkEl('v305ManCur'); __els['v305ManDate'] = __mkEl('v305ManDate'); __els['v305ManHint'] = __mkEl('v305ManHint');
__els['v305ManCur'].value = 'THB';
var p = window.v305.voiceApply('택시비 200바트');
out.applied = { t:__els['v305ManTitle'].value, a:__els['v305ManAmt'].value, c:__els['v305ManCur'].value, hint:__els['v305ManHint'].textContent };
__els['v305ManDate'].value = '2026-12-21';
out.save = window.v305.manualSave();
out.entry = __list[0] || null;
__els['v305ManTitle'].value = ''; __els['v305ManAmt'].value = '';
out.saveEmpty = window.v305.manualSave();
JSON.stringify(out);
'''
try:
    s3 = json.loads(ctx.eval(S3))
except Exception as exc:  # noqa: BLE001
    s3 = {}
    print('  quickjs(manual) 오류:', str(exc)[:200])
check('🎙️ 음성 간편 입력 → 이름·금액·통화 자동 채움(편집 가능) → 저장 시 from manual THB 200 택시비 · 빈 값 저장 거부',
      s3.get('applied', {}).get('t') == '택시비' and s3.get('applied', {}).get('a') == '200' and s3.get('applied', {}).get('c') == 'THB'
      and '택시비 200바트' in s3.get('applied', {}).get('hint', '') and s3.get('save') is True
      and (s3.get('entry') or {}).get('from') == 'manual' and (s3.get('entry') or {}).get('cur') == 'THB'
      and (s3.get('entry') or {}).get('amount') == 200 and s3.get('saveEmpty') is False, str(s3.get('entry')))
check('🎙️ 음성 간편 입력 버튼 — #v305ManVoice · SpeechRecognition/webkitSpeechRecognition 사용 · 음성 실패 안내',
      'v305ManVoice' in V305_BLK and 'window.SpeechRecognition || window.webkitSpeechRecognition' in V305_BLK
      and 'v305VoiceStart' in V305_BLK and "v305T('voiceFail')" in V305_BLK and 'v305VoiceApply' in V305_BLK)
check('💸 판독기 색 배지 — 🟢 적정가 / 🟡 약간 비쌈 / 🔴 바가지 주의 (v305ok/high/rip · .v186pr 색 · 합계 줄 색 · 주문 메뉴 줄 이름 매칭)',
      all(x in V305_BLK for x in ['okBadge', 'highBadge', 'ripBadge', 'v305ok', 'v305high', 'v305rip', 'v305RipoffColors', 'v305NormAllNames'])
      and all(x in V305_BLK for x in [".v186rows li.v305ok .v186pr{color:#15803d}", ".v186rows li.v305high .v186pr{color:#b45309}", ".v186rows li.v305rip .v186pr{color:#dc2626}"]))
check('💸 오렌지/크림 리디자인 — #ripoffHead 그라데이션 · #ripoffTabs 알약 · .v186card 카드 그림자/라운드 · 다크 모드',
      '#ripoffHead{background:linear-gradient(135deg,#FF7A1A,#FF9A3D)' in V305_BLK and '#ripoffTabs button.on{background:linear-gradient(135deg,#FF7A1A,#FF9A3D)' in V305_BLK
      and '.v186card{border:1px solid #F3E2C7;border-radius:18px;background:#fff;box-shadow' in V305_BLK
      and 'html[data-theme="dark"] #ripoffModal{background:linear-gradient' in V305_BLK)
check('💸 빈 화면 기본 상태 — 3색 안내 카드 · 예시 칩 4개(망고/툭툭/마사지/코끼리 바지) · 미리 보기 카드',
      all(x in V305_BLK for x in ['v305Empty', 'v305guide', 'v305GuideOk', 'v305GuideHigh', 'v305GuideRip', 'v305Chips', 'v305sample',
                                  "ex1:{ko:'망고 120밧'", "ex2:{ko:'툭툭 10분 300밧'", "ex3:{ko:'마사지 1시간 500밧'", "ex4:{ko:'코끼리 바지 250밧'"])
      and "if(n.getAttribute){ var ex := n.getAttribute('data-v305-ex');" not in V305_BLK
      and "var ex = n.getAttribute('data-v305-ex');" in V305_BLK and "window.jbRipoff.run(tx)" in V305_BLK)
check('💸 빈 화면일 때 다시 듣기/멈추기 숨김+비활성 · 예시 칩 누르면 #ripoffText 채우고 판정 실행',
      'v305SetHidden(sp, !hasAnswer); v305SetDisabled(sp, !hasAnswer);' in V305_BLK and 'v305SetHidden(st, !hasAnswer); v305SetDisabled(st, !hasAnswer);' in V305_BLK
      and "var tx = v305T('ex' + ex)" in V305_BLK)
check('🔎 구글 렌즈 기본 버튼 — #v305LensBtn (🔎 구글 렌즈로 같은 제품 찾기) · v299LensFind/openLensImage 연결 · 사진 없으면 안내',
      'v305LensBtn' in V305_BLK and "lensBtn:{ko:'🔎 구글 렌즈로 같은 제품 찾기'" in V305_BLK
      and 'window.v299LensFind' in V305_BLK and 'window.__jb299LastImg = u' in V305_BLK and 'openLensImage' in V305_BLK
      and "v305Toast(v305T('lensNeed'))" in V305_BLK and "var v305lcls = 'v305lens' + (imgOn ? ' on' : '')" in V305_BLK)
check('index v186PaintAll · v210NormPaint → window.v305RipoffPaint 훅', 'window.v305RipoffPaint === \'function\'' in func_src(raw_html, 'v186PaintAll')
      and 'window.v305RipoffPaint' in func_src(raw_html, 'v210NormPaint'))
check('V305_I18N 7개 국어 완비 · 비한국어 한글 0건',
      all(("%s:{ko:'" % lg) or True for lg in LANGS)
      and all(re.search(r'\b' + k + r":\{ko:'[^']*', en:'[^']*', ja:'[^']*', zh:'[^']*', th:'[^']*', vi:'[^']*', es:'[^']*'", V305_BLK) for k in ['stepMenu', 'curWarn', 'toKrw', 'addToSpend', 'replacePrompt', 'manualBtn', 'manualVoice', 'lensBtn', 'okBadge', 'highBadge', 'ripBadge'])
      and not [m for m in re.findall(r"en:'([^']*)'", V305_BLK[:V305_BLK.find('function v305Lang')]) if HANGUL.search(m)]
      and not [m for m in re.findall(r"ja:'([^']*)'", V305_BLK[:V305_BLK.find('function v305Lang')]) if HANGUL.search(m)])

print('\n[⑤ 📋 여행 전 필수 등록 — 불투명 카드 · 비자 자동 체크 차단 · 승인서 첨부 · 해제 자리 유지]')
check('✅ 등록됨 카드 불투명 — 라이트 #ECFDF5 · 다크 #14342a 표면 · 진한 글자',
      '.v238step.done{border-color:#2FA36B;background:#ECFDF5;color:#0f2a1e' in raw_html
      and 'html[data-theme="dark"] .v238step.done{background:#14342a;color:#e6f6ee' in raw_html
      and 'rgba(47,163,107,.08)' not in cut('.v238step.done{', '}', raw_html))
check('비자 자동 체크 차단 — markVisa(done, silent, explicit) explicit 없으면 done=true 거부',
      'if(done && !explicit && !v238VisaExplicit) return false;' in func_src(V238, 'markVisa'))
SWN = cut('  window.v290SwipeNext = function(id){', '  window.v290SyncVisaBar', V238) or cut('  window.v290SwipeNext = function(id){', 'window.v290PrepClose', V238)
check('v290SwipeNext — 5단계 비자 화면 스와이프는 창만 닫고 확인 완료를 자동 체크하지 않는다',
      "if(step >= 5){ try{ v290CloseModal('v215Tool'); }" in SWN and 'markVisa(true' not in SWN and 'window.v290PrepNext(step)' in SWN)
check('v290PrepDone — [✓ 완료] 클릭은 explicit true 로 저장 · v238OnAct visaDone 도 explicit true',
      'markVisa(true, true, true);' in V238 and "else if(act === 'visaDone') markVisa(true, false, true);" in V238)
check('🌐 비자 승인서 첨부 — 5단계 카드 안 v305VisaAttachHtml(📷 촬영·🖼️ 승인서/PDF/QR·🔲 QR) · 기기에만 저장',
      'v305VisaAttachHtml()' in func_src(V238, 'v238StepsHtml') and all(x in V238 for x in ['v305visabox', "data-v305-visa=\"cam\"", "data-v305-visa=\"file\"", "data-v305-visa=\"qr\"", 'v305VisaHandle', 'visaDocBlock'])
      and 'entryAdd' in V238 and "m.entryDocs[i].visa = true" in V238)
check('승인서 → 🪪 입국·출국심사 한꺼번에 보기 자동 연결 — entryDocs(visa:true·title) 저장 + viewerPaint 갱신 · PDF 는 카드+원본 저장',
      'window.v305VisaTag' in V238 and 'window.v171 && typeof window.jb171.entryAdd' in V238.replace('\n', ' ') or 'jb.entryAdd' in V238
      and 'v305VisaPdfCard' in V238 and "jb171.viewerPaint" in V238 and "idb.put('visadoc:' + idp" in V238)
check('승인서 첨부 클릭 위임 — data-v305-visa / data-v305-visa-del (숨은 input #v305VisaCamInput·File·Qr)',
      "n.getAttribute('data-v305-visa')" in V238 and "n.getAttribute('data-v305-visa-del')" in V238
      and 'v305VisaCamInput' in V238 and 'v305VisaFileInput' in V238 and 'v305VisaQrInput' in V238 and 'v305VisaWire()' in V238)
check('↺ 확인 완료 해제 — v238OnAct 가 v305VisaUndoInPlace 호출 · 모달/패널 유지(md.hidden=false · pp.classList.add(\'open\') · v238PreTripPaint · stopPropagation)',
      'v305VisaUndoInPlace()' in func_src(V238, 'v238OnAct') and 'stopPropagation' in func_src(V238, 'v238OnAct')
      and 'md.hidden = false; v238PreTripPaint();' in V238 and "pp.classList.add('open')" in V238 and 'v238PaintInline();' in func_src(V238, 'v305VisaUndoInPlace'))
check('비자 첨부 i18n 7개 국어 · 비한국어 한글 0건',
      all(re.search(r'\b' + k + r":\{ko:'[^']*', en:'[^']*', ja:'[^']*', zh:'[^']*', th:'[^']*', vi:'[^']*', es:'[^']*'", V238) for k in
          ['visaDocBlock', 'visaDocCam', 'visaDocFile', 'visaDocQr', 'visaDocNone', 'visaDocLinked', 'visaDocSaved', 'visaDocFail', 'visaDocTitle'])
      and not [m for m in re.findall(r"en:'([^']*)'", cut('visaDocBlock:{ko:', 'visaUndoStay:{ko:', V238)) if HANGUL.search(m)])

print('\n[⑥ 🛡️ v279 IIFE 스코프 P1 — 공식 사이트·대행 바가지 판독기 비자 화면 노출]')
visa = cut('  function v224HtmlVisa(){', '  /* ==== v227 ', html)
check('index v224HtmlVisa — window.jb279.visaBarHtml() 호출 + prep 모듈 없으면 jb290Ensure(\'prep\', 재렌더)',
      'window.jb279 && typeof window.jb279.visaBarHtml === \'function\'' in visa and "window.jb290Ensure('prep'" in visa
      and 'v215ToolHtml(\'visa\'' in visa)
oc = cut('  function v215OnToolClick(ev){', "    if(act === 'michSearch'){", html)
check('index v215OnToolClick — v279Inspect → window.jb279.visaInspectClipboard() (폴백 v279VisaInspectClipboard)',
      'window.jb279 && typeof window.jb279.visaInspectClipboard === \'function\'' in oc and 'window.jb279.visaInspectClipboard()' in oc)
check('modules/v238-v279.js — window.jb279.visaBarHtml/visaInspectClipboard + 전역 별칭(v279VisaBarHtml·v279QrGate·v279PaintAlert·v279SosPaint·v279ApplyLang) 노출',
      'visaBarHtml:v279VisaBarHtml' in V238 and 'visaInspectClipboard:v279VisaInspectClipboard' in V238
      and 'window.v279VisaBarHtml = v279VisaBarHtml' in V238 and 'window.v279VisaInspectClipboard = v279VisaInspectClipboard' in V238
      and 'window.v279QrGate = v279QrGate' in V238 and 'window.v279PaintAlert = v279PaintAlert' in V238
      and 'window.v279SosPaint = v279SosPaint' in V238 and 'window.v279ApplyLang = v279ApplyLang' in V238)
check('index 의 남은 v279 bare 호출(v279QrGate·v279PaintAlert·v279SosPaint·v279ApplyLang)이 전역 별칭으로 실제 동작',
      'typeof v279QrGate === \'function\'' in raw_html and 'typeof v279PaintAlert === \'function\'' in raw_html
      and 'typeof v279SosPaint === \'function\'' in raw_html and 'typeof v279ApplyLang === \'function\'' in raw_html
      and 'window.v279QrGate = v279QrGate' in V238 and 'window.v279PaintAlert = v279PaintAlert' in V238)
check('index v215ToolOpen — visa 열 때 prep 모듈 먼저 보장(기존 유지) · jb290Ensure(\'prep\')', "window.jb290Ensure('prep'" in func_src(raw_html, 'v215ToolOpen'))

print('\n' + '=' * 74)
if fails:
    print('v305 실패 %d / %d' % (len(fails), checks[0]))
    for x in fails:
        print('  -', x)
    sys.exit(1)
print('v305 %d개 검사 전부 통과 ✅' % checks[0])
