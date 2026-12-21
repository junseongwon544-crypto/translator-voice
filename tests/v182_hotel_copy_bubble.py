# -*- coding: utf-8 -*-
"""v182 검사 — 📋 숙소 복사 버튼 바로 위 말풍선 알림 (호텔 이름 복사 완료! · 주소 복사 완료! …)

준 요청(2026-12-17)
  "숙소등록 호텔명 주소 전화번호 누르면 아이콘 바로 위에 호텔이름 복사완료. 주소 복사완료.
   이런식으로 알림떴다 없어지게."

  · #v176HotelCopyRow 의 복사 버튼 4개(호텔명·주소·전화번호·전체)를 누르면
    클릭한 버튼 바로 위에 말풍선(position:absolute, 아래 꼬리가 누른 버튼 가운데를 가리킴)이 뜬다
      - 호텔명 → '호텔 이름 복사 완료!'
      - 주소   → '주소 복사 완료!'
      - 전화번호 → '전화번호 복사 완료!'
      - 전체   → '전체 복사 완료!'   (7개 국어)
  · 1.6초(1600ms) 선명하게 떴다가 0.28초 페이드 아웃(320ms 뒤 hidden)
  · 내용이 비어 있으면 해당 안내(주황 warn 말풍선) · 복사 실패도 버튼 위에 표시
  · 기존 일반 토스트(v176Toast)는 그대로 함께 유지
  · versionCode 182 / versionName 1.8.4 · 3파일 동일 · 문법

  python3 tests/v182_hotel_copy_bubble.py [index.html 경로]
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
ASSETS = os.path.join(ROOT, 'android/app/src/main/assets/index.html')
GRADLE = open(os.path.join(ROOT, 'android/app/build.gradle.kts'), encoding='utf-8').read()

fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-38s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-38s %s' % (name, detail))


def block(a, b, src=None, start=0):
    src = html if src is None else src
    i = src.find(a, start)
    if i < 0:
        return ''
    j = src.find(b, i)
    if j < 0:
        return ''
    return src[i:j + len(b)]


LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
DICT_START = html.find('var V160_T = {')
DICT_PART = block('var V160_T = {', '  };\n  var V160_LANGS', html, DICT_START)
NEW_KEYS = ['v182CopyNameDone', 'v182CopyAddrDone', 'v182CopyPhoneDone', 'v182CopyAllDone',
            'v182CopyNameEmpty', 'v182CopyAddrEmpty', 'v182CopyPhoneEmpty', 'v182CopyAllEmpty']
OLD_KEYS = ['v176CopyName', 'v176CopyAddr', 'v176CopyPhone', 'v176CopyAll',
            'v176CopyEmpty', 'v176CopyDone', 'v176CopyFail']


def langs_of(key):
    m = re.search(r'\n    %s:\{([^\n]*)\}' % key, DICT_PART)
    if not m:
        return {}
    out = {}
    for L in LANGS:
        mm = re.search(r'(?:^|, )%s:(.*?)(?=, (?:%s):|$)' % (L, '|'.join(LANGS)), m.group(1))
        out[L] = mm.group(1).strip().strip("'") if mm else ''
    return out


DICT = {k: langs_of(k) for k in NEW_KEYS + OLD_KEYS}

STAY_MK = block('<div id="stayModal"', '<!-- ==== /v174 🏨 숙소 · 항공권 ==== -->')
HOTEL_MK = block('<div class="p168card" id="vaultCardHotel">', 'id="vaultToday"', STAY_MK)
COPYROW_MK = block('<div id="v176HotelCopyRow"', '</div>', HOTEL_MK)
CSS = block('/* ==== v182 📋 숙소 복사 버튼 바로 위 말풍선 알림 ====', '/* ==== /v182 css ==== */')

CORE = '/* ==== v176 🛂 입국심사 인앱 브라우저'
JS_START = html.rfind(CORE)
JS_END_MARK = '/* ==== /v176 🛂 입국심사 인앱 브라우저 · 🎫🏨 입력칸 접기 · 📋 복사 통합 · 🎨 여행비서 카드 ==== */'
JS_END = html.find(JS_END_MARK, JS_START)
V176_BLOCK = html[JS_START:JS_END + len(JS_END_MARK)] if JS_START >= 0 and JS_END > JS_START else ''

print('v182 검사 —', path)

# ======================================================================
# ① CSS — 클릭한 버튼 바로 위 말풍선
# ======================================================================
print('\n[① CSS — 버튼 바로 위 말풍선]')
check('css_block', len(CSS) > 500, '%d 바이트' % len(CSS))
check('row_relative', '#v176HotelCopyRow{position:relative' in html, '버튼 줄이 말풍선 기준(position:relative)')
check('row_grid_kept', 'grid-template-columns:repeat(4, minmax(0, 1fr))' in html, '4칸 한 줄 그대로')
check('bubble_absolute', '.v182copybubble{position:absolute' in CSS, 'position:absolute 말풍선')
check('bubble_above', 'bottom:calc(100% + 9px)' in CSS, '버튼 바로 위(bottom:100%+9px)')
check('bubble_pointer_off', 'pointer-events:none' in CSS, '말풍선이 터치를 막지 않는다')
check('bubble_z', 'z-index:45' in CSS, '버튼·탭 위에')
check('bubble_nowrap', 'white-space:nowrap' in CSS, '한 줄 말풍선')
check('bubble_fade_in', '.v182copybubble.on{opacity:1' in CSS and 'transform:translateY(0) scale(1)' in CSS,
      'on = 선명하게')
check('bubble_transition', 'transition:opacity .28s ease,transform .28s ease' in CSS, '부드러운 페이드(0.28초)')
check('bubble_tail', '.v182copybubble::after{' in CSS and 'border-top-color:#0f766e' in CSS,
      '아래 꼬리 → 누른 버튼을 가리킨다')
check('bubble_arrow_var', '--v182arrow' in CSS and 'left:var(--v182arrow,50%)' in CSS,
      '꼬리 위치 = 누른 버튼 가운데')
check('bubble_warn', '.v182copybubble.v182warn{background:#b45309' in CSS
      and '.v182copybubble.v182warn::after{border-top-color:#b45309}' in CSS, '빈 값·실패 = 주황 말풍선')
check('bubble_hidden', '.v182copybubble[hidden]{display:none}' in CSS, '[hidden] 숨김')
check('bubble_dark', 'html[data-theme="dark"] .v182copybubble{' in CSS
      and 'html[data-theme="dark"] .v182copybubble.v182warn{' in CSS, '다크 테마 색')
check('bubble_aria', "role', 'status'" in V176_BLOCK and "aria-live', 'polite'" in V176_BLOCK,
      '스크린리더 알림(role=status, aria-live=polite)')

# ======================================================================
# ② HTML — 복사 버튼 4개
# ======================================================================
print('\n[② HTML — 복사 버튼 4개]')
check('copyrow_exists', 'id="v176HotelCopyRow"' in HOTEL_MK, '#v176HotelCopyRow')
check('copy_btn_ids', all(('id="%s"' % i) in COPYROW_MK for i in
      ['v176CopyName', 'v176CopyAddr', 'v176CopyPhone', 'v176CopyAll']), '네 버튼 id')
check('copy_btn_order', 0 <= COPYROW_MK.find('v176CopyName') < COPYROW_MK.find('v176CopyAddr')
      < COPYROW_MK.find('v176CopyPhone') < COPYROW_MK.find('v176CopyAll'), '호텔명 → 주소 → 전화 → 전체')
check('no_static_bubble', 'id="v182CopyBubble"' not in html, '말풍선은 JS 가 버튼 줄 안에 만든다')

# ======================================================================
# ③ 7개 국어 문구
# ======================================================================
print('\n[③ 7개 국어 문구]')
DONE_KO = {'v182CopyNameDone': '호텔 이름 복사 완료!', 'v182CopyAddrDone': '주소 복사 완료!',
           'v182CopyPhoneDone': '전화번호 복사 완료!', 'v182CopyAllDone': '전체 복사 완료!'}
EMPTY_KO = {'v182CopyNameEmpty': '호텔 이름이 비어 있어요', 'v182CopyAddrEmpty': '주소가 비어 있어요',
            'v182CopyPhoneEmpty': '전화번호가 비어 있어요', 'v182CopyAllEmpty': '복사할 숙소 정보가 없어요'}
for k, ko in list(DONE_KO.items()) + list(EMPTY_KO.items()):
    d = DICT[k]
    check('dict_' + k.replace('v182Copy', ''), d.get('ko') == ko
          and all(d.get(L) for L in LANGS), ko)
check('dict_done_distinct', len(set(DICT[k]['ko'] for k in DONE_KO)) == 4, '네 완료 문구가 서로 다르다')
check('dict_old_kept', all(langs_of(k).get('ko') for k in OLD_KEYS), '기존 v176 복사 문구 유지')

# ======================================================================
# ④ JS — 말풍선 그리기 · 지우기 · 호출
# ======================================================================
print('\n[④ JS — 말풍선 동작]')
check('js_fn_bubble', 'function v182CopyBubble(which, msg, warn)' in V176_BLOCK, 'v182CopyBubble(which, msg, warn)')
check('js_fn_msg', 'function v182CopyMsg(which, empty)' in V176_BLOCK, 'v182CopyMsg(which, empty)')
check('js_fn_hide', 'function v182CopyBubbleHide(b)' in V176_BLOCK, 'v182CopyBubbleHide(b)')
check('js_timing', 'V182_VISIBLE_MS = 1600' in V176_BLOCK and 'V182_FADE_MS = 320' in V176_BLOCK,
      '1.6초 표시 + 0.32초 페이드 아웃')
check('js_btn_map', "V182_COPY_BTN = { name:'v176CopyName', addr:'v176CopyAddr', phone:'v176CopyPhone', all:'v176CopyAll' }"
      in V176_BLOCK, '버튼 id 연결표')
check('js_create_in_row', "b = document.createElement('div')" in V176_BLOCK
      and "b.id = 'v182CopyBubble'" in V176_BLOCK and 'row.appendChild(b)' in V176_BLOCK,
      '버튼 줄(#v176HotelCopyRow) 안에 말풍선 생성')
check('js_clamp', 'if(left < 2) left = 2;' in V176_BLOCK and 'if(left + bw > rw - 2) left = rw - bw - 2;' in V176_BLOCK,
      '말풍선이 줄 밖으로 나가지 않게 가둔다')
check('js_arrow', "b.style.setProperty('--v182arrow', arrow + 'px')" in V176_BLOCK,
      '누른 버튼 가운데로 꼬리 이동')
check('js_reflow', 'void b.offsetWidth;' in V176_BLOCK, '다시 누르면 페이드 인 재시작')
check('js_remove_on', "replace(/\\s*\\bon\\b/g, '')" in V176_BLOCK, '숨길 때 on 제거 → CSS 페이드 아웃')
check('js_call_done', 'v182CopyBubble(w0, v182CopyMsg(w0, false), false)' in V176_BLOCK,
      '복사 성공 → 완료 말풍선')
check('js_call_empty', 'v182CopyBubble(w0, v182CopyMsg(w0, true), true)' in V176_BLOCK,
      '빈 값 → 해당 안내 말풍선(warn)')
check('js_call_fail', "v182CopyBubble(w0, v176T('v176CopyFail'" in V176_BLOCK, '복사 실패 → 실패 말풍선(warn)')
check('js_toast_kept', "v176Toast(v176T('v176CopyDone'" in V176_BLOCK
      and "v176Toast(v176T('v176CopyEmpty'" in V176_BLOCK, '일반 토스트도 함께 유지')
check('js_window_jb182', 'window.jb182 = {' in V176_BLOCK and 'copyBubble:v182CopyBubble' in V176_BLOCK,
      'window.jb182 노출')

# ======================================================================
# ⑤ 실행 검사 (quickjs) — 가짜 DOM · 가짜 타이머
# ======================================================================
print('\n[⑤ 실행 검사 (quickjs)]')
HARNESS = r'''
var __ls = {}, __els = {}, __toasts = [], __adds = [], __copied = [], __appCalls = [];
var __inApp = false, __ticket = null, __hotels = {}, __meta = null;
var __copyOk = true, __uiLang = 'ko';
var __DICT = __DICT_JSON__;
var __timers = [], __seq = 0;
function setTimeout(fn, ms){ __seq++; __timers.push({ id:__seq, fn:fn, ms:ms, alive:true }); return __seq; }
function clearTimeout(id){ for(var i=0;i<__timers.length;i++){ if(__timers[i].id===id) __timers[i].alive=false; } }
function __runTimers(ms){
  var n = 0;
  for(var i=0;i<__timers.length;i++){
    var t = __timers[i];
    if(t.alive && t.ms===ms){ t.alive=false; n++; t.fn(); }
  }
  return n;
}
function __aliveTimers(ms){
  var n = 0;
  for(var i=0;i<__timers.length;i++){ if(__timers[i].alive && __timers[i].ms===ms) n++; }
  return n;
}
function mkEl(id){
  var e = { id:id||'', textContent:'', innerHTML:'', value:'', hidden:false, title:'', className:'',
    offsetLeft:0, offsetWidth:0, clientWidth:0,
    style:{ setProperty:function(k,v){ e.style[k]=v; } },
    attrs:{}, children:[], _l:{}, _c:{},
    classList:{ add:function(c){ e._c[c]=1; e.className=(e.className?e.className+' ':'')+c; },
      remove:function(c){ delete e._c[c]; }, contains:function(c){ return e._c[c]===1; } },
    addEventListener:function(t,f){ e._l[t]=f; },
    setAttribute:function(k,v){ e.attrs[k]=String(v); }, getAttribute:function(k){ return e.attrs[k]==null?null:e.attrs[k]; },
    appendChild:function(c){ e.children.push(c); if(c.id) __els[c.id]=c; return c; },
    querySelector:function(sel){ if(sel === '.p168lab' && e._lab) return e._lab; return null; } };
  if(id) __els[id] = e;
  return e;
}
var document = { getElementById:function(id){ return __els[id] || null; },
  createElement:function(tag){ return mkEl(''); } };
var window = {};
function v160T(k, d){
  var e = __DICT[k];
  if(!e) return (d == null) ? k : d;
  var v = e[__uiLang]; if(v == null || v === '') v = e.ko;
  return (v == null) ? ((d == null) ? k : d) : v;
}
function v169Toast(m){ __toasts.push(String(m)); return true; }
function toast(m){ __toasts.push(String(m)); return true; }
function copyToClipboard(v){ if(!__copyOk) return false; __copied.push(String(v)); return true; }
function v171EntryAdd(){ return 'd1'; }
function v171EntryList(){ return []; }
function v171EntrySaveList(l){ return l; }
function v171PaintEntryDocs(){ return true; }
function v173bTicketGet(){ return __ticket || {}; }
function v171HotelOfDay(day){ return __hotels[String(Number(day))] || null; }
function v169TodayHotel(){ return null; }
function v168LodgingGet(){ return {}; }
function v169ApplyToday(){ return null; }
function entryCountryFind(cc){ return { cc:'TH', name:'태국', form:'TDAC', url:'https://tdac.immigration.go.th/' }; }
var entryCc = 'TH';
var AND = null;
var __tick = {};
['v176TicketForm','v176TicketFold','v176HotelForm','v176HotelFold','v176EntryAppTip',
 'v176CopyName','v176CopyAddr','v176CopyPhone','v176CopyAll',
 'aiMenuOrderBtn','aiReceiptBtn','aiLedgerBtn','aiRipoffBtn','hubViewerBtn','hubEntryBtn','hubStayBtn',
 'hubLastTrainBtn','hubPlacesBtn','hubVaultBtn','hubWeatherBtn','hubTipBtn','hubChatBtn','aiSosBtn',
 'v173TicketNo','v173TicketDate','v173TicketFrom','v173TicketTo','vaultHDay','vaultHName','vaultHAddr','vaultHPhone'
].forEach(function(id){ mkEl(id); });
mkEl('v176HotelCopyRow');
__els.v176HotelCopyRow.clientWidth = 320;
__els.v176CopyName.offsetLeft = 0;    __els.v176CopyName.offsetWidth = 77;
__els.v176CopyAddr.offsetLeft = 81;   __els.v176CopyAddr.offsetWidth = 77;
__els.v176CopyPhone.offsetLeft = 162; __els.v176CopyPhone.offsetWidth = 77;
__els.v176CopyAll.offsetLeft = 243;   __els.v176CopyAll.offsetWidth = 77;
__els.v176TicketForm.hidden = true;
__els.v176HotelForm.hidden = true;
__els.v176EntryAppTip.hidden = true;
__els.aiMenuOrderBtn.textContent = '🍽️ 메뉴판 사진찍기';
__els.aiReceiptBtn.textContent = '🧾 영수증 사진찍기';
__els.aiLedgerBtn.textContent = '🧾 지출 합산 보기';
__els.aiRipoffBtn.textContent = '💸 바가지 판독기';
__els.hubEntryBtn.textContent = '🛂 입국심사';
__els.hubStayBtn.textContent = '🏨 숙소 · 항공권';
__els.hubLastTrainBtn.textContent = '🚇 숙소 막차';
__els.hubPlacesBtn.textContent = '🍽️ 주변 맛집';
__els.hubWeatherBtn.textContent = '🌤️ 지금 여기 날씨';
__els.hubTipBtn.textContent = '💵 팁';
__els.hubChatBtn.textContent = '💬 수다방';
__els.hubVaultBtn.textContent = '🔒 서류 금고';
__els.hubViewerBtn._lab = mkEl('lab_viewer');
__els.hubViewerBtn._lab.textContent = '🪪 입국심사 한꺼번에 보기';
__els.aiSosBtn.textContent = '🆘 긴급 · 대사관 연락처';
'''

HARNESS = HARNESS.replace('__DICT_JSON__', json.dumps(DICT, ensure_ascii=False))

BODY = r'''
var r = {}, jb = window.jb176, jb2 = window.jb182;
var row = __els.v176HotelCopyRow;
function clsOn(el){ return (' ' + String(el.className||'') + ' ').indexOf(' on ') >= 0; }
function clsWarn(el){ return String(el.className||'').indexOf('v182warn') >= 0; }
function testCopy(w){ return jb.copyHotel(w); }

r.jb182 = !!jb2 && typeof jb2.copyBubble === 'function' && jb2.visibleMs === 1600 && jb2.fadeMs === 320
  && jb2.btnId('addr') === 'v176CopyAddr';

__els.vaultHName.value = 'Grande Centre Point';
__els.vaultHAddr.value = '300 Sukhumvit Rd';
__els.vaultHPhone.value = '+66 2 123 4567';

/* 1) 호텔명 복사 → 말풍선이 생기고 버튼 줄 안에 붙는다 */
r.name_ret = testCopy('name');
var b = __els.v182CopyBubble;
r.created = !!b;
r.is_div = b ? b.id === 'v182CopyBubble' : false;
r.in_row = !!(b && row.children.indexOf(b) >= 0);
r.role = b ? b.attrs.role : '';
r.aria = b ? b.attrs['aria-live'] : '';
r.name_text = b ? b.textContent : '';
r.name_on = b ? clsOn(b) : false;
r.name_warn = b ? clsWarn(b) : true;
r.name_hidden = b ? b.hidden : true;
r.name_toast = __toasts[__toasts.length - 1];
r.name_copied = __copied[__copied.length - 1];
r.name_timer = __aliveTimers(1600);

/* 2) 말풍선 폭 130px 기준 위치 — 누른 버튼 가운데로 꼬리, 줄 밖으로 안 나간다 */
b.offsetWidth = 130;
testCopy('name');
r.p_name_left = b.style.left; r.p_name_arrow = b.style['--v182arrow'];
testCopy('addr');
r.addr_text = b.textContent; r.addr_on = clsOn(b); r.addr_warn = clsWarn(b);
r.p_addr_left = b.style.left; r.p_addr_arrow = b.style['--v182arrow'];
testCopy('phone');
r.phone_text = b.textContent;
r.p_phone_left = b.style.left; r.p_phone_arrow = b.style['--v182arrow'];
testCopy('all');
r.all_text = b.textContent; r.all_on = clsOn(b);
r.p_all_left = b.style.left; r.p_all_arrow = b.style['--v182arrow'];
r.copied_all = __copied[__copied.length - 1];

/* 3) 1.6초 뒤 페이드 아웃 → 0.32초 뒤 hidden */
testCopy('addr');
r.t_1600 = __aliveTimers(1600);
r.run_1600 = __runTimers(1600);
r.after_1600_on = clsOn(b);
r.after_1600_hidden = b.hidden;
r.t_320 = __aliveTimers(320);
r.run_320 = __runTimers(320);
r.after_320_hidden = b.hidden;

/* 다시 누르면 새로 1.6초 — 이전 타이머는 취소된다 */
testCopy('phone');
r.re_1600 = __aliveTimers(1600);
testCopy('all');
r.re_1600_again = __aliveTimers(1600);
r.re_text = b.textContent;
r.re_on = clsOn(b);
/* 페이드 중에 다시 누르면 사라지지 않고 남는다 */
__runTimers(1600);
testCopy('addr');
__runTimers(320);
r.reclick_kept = (b.hidden === false && clsOn(b) && b.textContent === __DICT.v182CopyAddrDone.ko);

/* 4) 빈 값 → 누른 버튼 위에 해당 안내(warn) */
__els.vaultHName.value = ''; __els.vaultHAddr.value = ''; __els.vaultHPhone.value = ''; __hotels = {};
r.empty_name_ret = testCopy('name');
r.empty_name = b.textContent; r.empty_name_warn = clsWarn(b) && clsOn(b);
testCopy('addr'); r.empty_addr = b.textContent; r.empty_addr_warn = clsWarn(b) && clsOn(b);
testCopy('phone'); r.empty_phone = b.textContent;
testCopy('all'); r.empty_all = b.textContent; r.empty_all_warn = clsWarn(b) && clsOn(b);
/* 호텔명만 있고 주소는 빈 경우 — 주소 버튼은 주소 안내 */
__els.vaultHName.value = 'Only Name';
testCopy('addr'); r.partial_addr = b.textContent; r.partial_addr_ret = testCopy('addr');
testCopy('name'); r.partial_name_ok = (b.textContent === __DICT.v182CopyNameDone.ko) && clsOn(b) && !clsWarn(b);

/* 5) 복사 실패 → 버튼 위에 실패 안내(warn) */
__copyOk = false;
r.fail_ret = testCopy('name');
r.fail_text = b.textContent; r.fail_warn = clsWarn(b) && clsOn(b);
__copyOk = true;

/* 6) 7개 국어 — 완료 문구가 말풍선에 그대로 나온다 */
var langs = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];
var langName = {}, langEmpty = {};
__els.vaultHName.value = 'H'; __els.vaultHAddr.value = 'A'; __els.vaultHPhone.value = 'P';
for(var i = 0; i < langs.length; i++){
  __uiLang = langs[i];
  testCopy('name'); langName[langs[i]] = b.textContent;
  __els.vaultHAddr.value = '';
  testCopy('addr'); langEmpty[langs[i]] = b.textContent;
  __els.vaultHAddr.value = 'A';
}
__uiLang = 'ko';
r.langName = langName; r.langEmpty = langEmpty;
JSON.stringify(r);
'''

JS = HARNESS + '\n' + V176_BLOCK + '\n' + BODY
res = json.loads(quickjs.Context().eval(JS))

check('run_jb182', res.get('jb182') is True, 'window.jb182 · 1600ms/320ms · 버튼 연결표')
check('run_name_ret', res.get('name_ret') is True, '복사 성공')
check('run_created', res.get('created') is True and res.get('is_div') is True, '말풍선 생성')
check('run_in_row', res.get('in_row') is True, '#v176HotelCopyRow 안에 붙는다')
check('run_aria', res.get('role') == 'status' and res.get('aria') == 'polite', 'role=status · aria-live=polite')
check('run_name_text', res.get('name_text') == '호텔 이름 복사 완료!', res.get('name_text'))
check('run_name_on', res.get('name_on') is True and res.get('name_warn') is False
      and res.get('name_hidden') is False, '초록 말풍선 · on · 보임')
check('run_name_toast', '복사했어요' in res.get('name_toast', ''), res.get('name_toast', ''))
check('run_name_copied', res.get('name_copied') == 'Grande Centre Point', res.get('name_copied'))
check('run_timer_1600', res.get('name_timer') == 1, '1.6초 타이머 하나')
check('run_addr_text', res.get('addr_text') == '주소 복사 완료!' and res.get('addr_on') is True
      and res.get('addr_warn') is False, res.get('addr_text'))
check('run_phone_text', res.get('phone_text') == '전화번호 복사 완료!', res.get('phone_text'))
check('run_all_text', res.get('all_text') == '전체 복사 완료!' and res.get('all_on') is True, res.get('all_text'))
check('run_copied_all', res.get('copied_all') == 'Grande Centre Point\n300 Sukhumvit Rd\n+66 2 123 4567',
      str(res.get('copied_all')).replace('\n', ' / '))

# 위치 — 꼬리가 누른 버튼 가운데를 가리키고, 말풍선은 줄 안에 머문다
check('pos_name_left', res.get('p_name_left') == '2px', res.get('p_name_left'))
check('pos_name_arrow', res.get('p_name_arrow') == '36.5px', res.get('p_name_arrow'))
check('pos_addr_left', res.get('p_addr_left') == '54.5px', res.get('p_addr_left'))
check('pos_addr_arrow', res.get('p_addr_arrow') == '65px', res.get('p_addr_arrow'))
check('pos_phone_left', res.get('p_phone_left') == '135.5px', res.get('p_phone_left'))
check('pos_phone_arrow', res.get('p_phone_arrow') == '65px', res.get('p_phone_arrow'))
check('pos_all_left', res.get('p_all_left') == '188px', res.get('p_all_left'))
check('pos_all_arrow', res.get('p_all_arrow') == '93.5px', res.get('p_all_arrow'))
check('pos_inside_row', all(
    float(str(res.get(k)).replace('px', '')) >= 2
    and float(str(res.get(k)).replace('px', '')) + 130 <= 318
    for k in ['p_name_left', 'p_addr_left', 'p_phone_left', 'p_all_left']), '말풍선(130px)이 줄(320px) 안에')

# 사라짐
check('time_1600_scheduled', res.get('t_1600') == 1 and res.get('run_1600') == 1, '1.6초 뒤 페이드 시작')
check('time_after_1600', res.get('after_1600_on') is False and res.get('after_1600_hidden') is False,
      'on 제거(페이드 아웃) · 아직 보임')
check('time_320', res.get('t_320') == 1 and res.get('run_320') == 1 and res.get('after_320_hidden') is True,
      '0.32초 뒤 hidden')
check('re_only_one_timer', res.get('re_1600') == 1 and res.get('re_1600_again') == 1, '다시 눌러도 타이머 하나')
check('re_text', res.get('re_text') == '전체 복사 완료!' and res.get('re_on') is True, res.get('re_text'))
check('reclick_kept', res.get('reclick_kept') is True, '페이드 중 재클릭 → 새 말풍선 유지')

# 빈 값 · 실패
check('empty_name', res.get('empty_name_ret') is False and res.get('empty_name') == '호텔 이름이 비어 있어요'
      and res.get('empty_name_warn') is True, res.get('empty_name'))
check('empty_addr', res.get('empty_addr') == '주소가 비어 있어요' and res.get('empty_addr_warn') is True,
      res.get('empty_addr'))
check('empty_phone', res.get('empty_phone') == '전화번호가 비어 있어요', res.get('empty_phone'))
check('empty_all', res.get('empty_all') == '복사할 숙소 정보가 없어요' and res.get('empty_all_warn') is True,
      res.get('empty_all'))
check('partial_addr', res.get('partial_addr') == '주소가 비어 있어요' and res.get('partial_addr_ret') is False,
      '호텔명만 있을 때 주소 클릭 → 주소 안내')
check('partial_name_ok', res.get('partial_name_ok') is True, '값 있는 호텔명은 완료 말풍선')
check('fail_bubble', res.get('fail_ret') is False and '복사하지 못했어요' in res.get('fail_text', '')
      and res.get('fail_warn') is True, res.get('fail_text', ''))

lang_name = res.get('langName', {})
lang_empty = res.get('langEmpty', {})
check('lang_name_all', all(lang_name.get(L) == DICT['v182CopyNameDone'][L] for L in LANGS),
      '호텔 이름 복사 완료! · 7개 국어')
check('lang_empty_all', all(lang_empty.get(L) == DICT['v182CopyAddrEmpty'][L] for L in LANGS),
      '주소가 비어 있어요 · 7개 국어')
check('lang_en_sample', lang_name.get('en') == 'Hotel name copied!'
      and lang_name.get('ja') == 'ホテル名をコピーしました！', '영어/일본어 문구')

# ======================================================================
# ⑥ 설정 — 🫧 플로팅 아이콘 설정을 🤖 AI 말 보정 바로 아래로 (2026-12-17 추가 요청)
# ======================================================================
print('\n[⑥ 설정 — 🫧 플로팅 아이콘 설정을 🤖 AI 말 보정 바로 아래로]')
SET_MK = block('<div class="promodal" id="setModal"', '<!-- v119: 🔗 무료 AI 연결', html)
check('set_modal_found', len(SET_MK) > 1000, '%d 바이트' % len(SET_MK))
i_ai_btn = SET_MK.find('id="aiCleanBtn"')
i_ai_desc = SET_MK.find('id="aiCleanDesc"')
i_fb_btn = SET_MK.find('id="floatingBubbleBtn"')
i_fb_desc = SET_MK.find('id="floatingBubbleDesc"')
i_ai_conn = SET_MK.find('id="aiConnectRow"')
i_fx = SET_MK.find('id="fxSection"')
i_home = SET_MK.find('id="v175HomeBox"')
check('fb_ids_once', html.count('id="floatingBubbleBtn"') == 1 and html.count('id="floatingBubbleDesc"') == 1,
      'id 한 번씩만(중복 없음)')
check('fb_after_ai_clean', 0 <= i_ai_btn < i_ai_desc < i_fb_btn < i_fb_desc,
      '🤖 AI 말 보정(버튼·설명) 바로 아래 = 🫧 플로팅 아이콘')
check('fb_before_ai_connect', 0 <= i_fb_desc < i_ai_conn, 'AI 연결 줄보다 위')
check('fb_before_fx', i_fb_desc < i_fx, '환율·통화 칸보다 위')
check('fb_before_home_box', i_fb_desc < i_home, '시작 화면 전환 칸보다 위')
check('fb_btn_text_kept', '🫧 플로팅 대기 아이콘 (다른 앱 위에서도 띄우기) · 꺼짐' in SET_MK, '버튼 글씨 그대로')
check('fb_desc_text_kept', 'id="floatingBubbleDesc"' in SET_MK and '작은 벌 아이콘이 떠 있어요' in SET_MK,
      '설명 그대로')
check('fb_after_clean_speech', 0 <= SET_MK.find('id="cleanSpeechBtn"') < i_ai_btn < i_fb_btn,
      '🩹 말 보정 → 🤖 AI 말 보정 → 🫧 플로팅 아이콘 순서')

# ======================================================================
# ⑦ 누르고 말하기 꾹 누르기 버그 수정 (2026-12-17 영상 — 준 "밑에 수동으로 테스트 하다 누르니 이런 현상")
# ======================================================================
print('\n[⑦ 누르고 말하기 꾹 누르기 방어]')

def func_src(src, name):
    i = src.find('function ' + name + '(')
    if i < 0:
        return ''
    j = src.find('{', i)
    depth, k = 0, j
    while k < len(src):
        c = src[k]
        if c == '{':
            depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0:
                return src[i:k + 1]
        k += 1
    return ''

MIC_STYLE = '#micBtn, #micBtn2, #mic2, #tgtMicBtn{touch-action:none;user-select:none;-webkit-user-select:none;-webkit-touch-callout:none}'
check('ptt_css_touch', MIC_STYLE in html, '#micBtn · #micBtn2 touch-action:none + user-select + touch-callout')
mic_block = block('.mic{width:100%', '.mic .ic{', html)
check('ptt_css_mic_callout', '-webkit-touch-callout:none' in mic_block and 'touch-action:none' in mic_block,
      '.mic 기본에도 콜아웃·스크롤 금지')

HOLDSTART = func_src(html, 'holdStart')
WIREMIC = func_src(html, 'wireMic')
WIREHOLD = func_src(html, 'wireHoldRelease')
check('ptt_delay_30', 'var V182_HOLD_START_MS = 30;' in html
      and '}, V182_HOLD_START_MS);' in HOLDSTART and '}, 120);' not in HOLDSTART,
      '시작 지연 120ms → 30ms (누르자마자 바로)')
check('ptt_cancel_guard_fn', 'function v182HoldCancelIgnored(reason, e)' in html
      and 'function v182TouchInside(btn)' in html and 'function v182TouchSync(e)' in html,
      '취소 방어 함수')
check('ptt_cancel_wired', "v182HoldCancelIgnored('pointercancel', e)" in WIREMIC
      and "v182HoldCancelIgnored('lostpointercapture', e)" in WIREMIC,
      '버튼 pointercancel · lostpointercapture 가드')
check('ptt_up_immediate', "btn.addEventListener('pointerup', function(e){ if(e && e.preventDefault) e.preventDefault(); holdEnd('pointerup'); });" in WIREMIC,
      '진짜 pointerup 은 v177처럼 즉시 종료')
check('ptt_touch_tracked', "btn.addEventListener('touchstart'" in WIREMIC
      and 'v182TouchSync(e)' in WIREMIC, '버튼 touch 이벤트로 살아 있는 손가락 추적')
check('ptt_doc_guard', 'v182HoldCancelIgnored(ty, e)' in WIREHOLD
      and "document.addEventListener('touchstart'" in WIREHOLD
      and "document.addEventListener('touchmove'" in WIREHOLD, 'document 레벨도 같은 가드')
check('ptt_guard_rules', "e.buttons !== 0) return true" in html
      and 'v182TouchInside(holdBtnEl)) return true' in html
      and "r !== 'pointercancel' && r !== 'lostpointercapture' && r !== 'touchcancel'" in html,
      '눌린 중(buttons)·버튼 안 터치면 무시')

GUARD_JS = (func_src(html, 'v182TouchSync') + '\n' + func_src(html, 'v182TouchInside') + '\n'
            + func_src(html, 'v182HoldCancelIgnored'))
GUARD_TEST = r'''
var holdActive = true, holdBtnEl = { getBoundingClientRect:function(){ return { left:100, top:200, right:300, bottom:260 }; } };
var v182TouchPts = [];
function R(x){ return x; }
var r = {};
var b0 = holdBtnEl;
/* 1) 아직 포인터가 눌려 있으면(buttons=1) pointercancel 무시 */
r.buttons_down = v182HoldCancelIgnored('pointercancel', { buttons:1 });
/* 2) 버튼 안에 살아 있는 터치가 있으면 무시 */
v182TouchSync({ touches:[ { clientX:150, clientY:230 } ] });
r.touch_inside = v182HoldCancelIgnored('pointercancel', { buttons:0 });
r.lost_inside = v182HoldCancelIgnored('lostpointercapture', {});
/* 3) 손가락이 버튼 밖으로 나갔으면 취소를 받아들인다 */
v182TouchSync({ touches:[ { clientX:10, clientY:10 } ] });
r.touch_outside = v182HoldCancelIgnored('pointercancel', { buttons:0 });
/* 4) 손을 떼었으면(touches 없음 · buttons 0) 취소를 받아들인다 */
v182TouchSync({ touches:[] });
r.touched_up = v182HoldCancelIgnored('pointercancel', { buttons:0 });
/* 5) 실제 up 신호는 가드 대상이 아니다 */
v182TouchSync({ touches:[ { clientX:150, clientY:230 } ] });
r.pointerup_not_guard = v182HoldCancelIgnored('pointerup', { buttons:1 });
/* 6) 누르고 있지 않으면 상관없다 */
holdActive = false;
r.inactive = v182HoldCancelIgnored('pointercancel', { buttons:1 });
holdActive = true;
/* 7) 버튼 위치를 모르는 환경이라도 살아 있는 터치가 있으면 무시 */
holdBtnEl = {};
v182TouchSync({ touches:[ { clientX:5, clientY:5 } ] });
r.no_rect = v182HoldCancelIgnored('lostpointercapture', {});
holdBtnEl = b0;
JSON.stringify(r);
'''
res_g = json.loads(quickjs.Context().eval(GUARD_JS + '\n' + GUARD_TEST))
check('guard_buttons', res_g.get('buttons_down') is True, 'buttons=1 → pointercancel 무시')
check('guard_touch_inside', res_g.get('touch_inside') is True and res_g.get('lost_inside') is True,
      '버튼 안 터치 → pointercancel · lostpointercapture 무시')
check('guard_touch_outside', res_g.get('touch_outside') is False, '버튼 밖 터치 → 취소 받아들임')
check('guard_touched_up', res_g.get('touched_up') is False, '손을 뗐으면 취소 받아들임')
check('guard_pointerup', res_g.get('pointerup_not_guard') is False, 'pointerup 은 가드 대상 아님(즉시 종료)')
check('guard_inactive', res_g.get('inactive') is False, '누르고 있지 않으면 무관')
check('guard_no_rect', res_g.get('no_rect') is True, '위치 불명이면 살아 있는 터치로 봐서 무시')

# ======================================================================
# ⑧ 버전 · 파일 · 문법
# ======================================================================
print('\n[⑧ 버전 · 파일]')
check('ver_code', 'versionCode = 184' in GRADLE, 'versionCode 182')
check('ver_name', 'versionName = "1.8.4"' in GRADLE, 'versionName 1.8.4')
check('ver_footer', '<div class="footver">June bee Version 1.8.4</div>' in html
      and 'June bee Version 1.8.1' not in html, '푸터 1.8.4')
check('ver_aitrip', 'id="aiTripVer">June bee Version 1.8.4' in html, '여행비서 버전 표기')
check('ver_dict', "appVersion:{ko:'June bee Version 1.8.4'" in html, 'appVersion 사전')

same = False
try:
    same = open(ASSETS, 'rb').read() == open(path, 'rb').read()
except Exception:
    same = False
check('assets_same', same, 'assets/index.html 과 바이트 동일')

blocks = re.findall(r'<script(?:\s[^>]*)?>(.*?)</script>', html, re.S)
ok_all = True
for bl in blocks:
    try:
        esprima.parseScript(bl)
    except Exception as e:
        ok_all = False
        print('    esprima:', e)
check('esprima', ok_all, 'script %d블록 문법 통과' % len(blocks))

print('\n%d개 검사 · 실패 %d' % (checks[0], len(fails)))
if fails:
    print('실패:', ', '.join(fails))
    sys.exit(1)
print('v182 모든 검사 통과 ✅')
