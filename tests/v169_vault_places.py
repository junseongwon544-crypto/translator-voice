# -*- coding: utf-8 -*-
"""v169 검사 — 🔒 오프라인 서류 금고 + 1일차·2일차 호텔 자동 연동 + ⭐ 내 주변 2km 평점 4.5+

준 요청(2026-12-16)
  "여권 사본이랑 이티켓, 호텔 바우처를 폰에만 저장하는 서류 금고"
  "1일차 2일차 호텔을 넣으면 오늘 날짜 숙소로 자동으로 (택시·지도·막차·입국신고서까지)"
  "원터치로 입국·체크인 서류 한 번에 보기"
  "내 주변 2km 평점 4.5 이상 맛집 · 호텔을 구글 지도로"

검사하는 것
  ① 마크업 — 여행 비서 PRO 버튼 2개 · 금고 모달 · 안심 문구(고정) · 한 번에 보기 · 주변 시트
  ② 저장 — IndexedDB(june_bee_vault_db) · localStorage + SharedPreferences(jb169_vault_meta_v1)
  ③ 실행 — 일차별 호텔 저장/자동 매칭/핀 · jb168_lodging_v1 연동 · 택시·지도·막차 · 복사
  ④ 실행 — 사진 저장/삭제(IndexedDB) · 한 번에 보기(여권+바우처+E-티켓) · 오프라인 즉시 열기
  ⑤ 실행 — 반경 2km·평점 4.5+ 구글 지도 URL(15z) · GPS/동선/기본 검색 폴백 · 나머지 언어
  ⑥ 30일 체험 뒤 잠금(jbRequirePro 'vault' · 'places') · 문법 · 동기화 · 버전

  python3 tests/v169_vault_places.py [index.html 경로]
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
gradle = open(os.path.join(ROOT, 'android', 'app', 'build.gradle.kts'), encoding='utf-8').read()
CSS = html[html.index('<style>'):html.index('</style>')]
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets', 'index.html')

SAFE_KO = '서버로 전송되지 않고 내 폰 안에만 저장되며, 직접 삭제하기 전까지 유지돼 유출 걱정이 없어요'
LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']

fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-36s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-36s %s' % (name, detail))


def block(a, b, start=0):
    i = html.find(a, start)
    if i < 0:
        return ''
    j = html.find(b, i)
    return html[i:j + len(b)] if j >= 0 else ''


def func_src(src, name):
    i = src.find('function ' + name + '(')
    if i < 0:
        raise SystemExit('function 없음: ' + name)
    k = src.find('{', i)
    depth, j, in_str = 0, k, None
    while j < len(src):
        c = src[j]
        if in_str:
            if c == '\\':
                j += 2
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
                return src[i:j + 1]
        j += 1
    raise SystemExit('unbalanced: ' + name)


print('\n[① 정적 — 여행 비서 버튼 · 금고 모달 · 안심 문구 · 주변 시트]')
AI_MK = block('<div class="promodal" id="aiModal"', '<!-- ==== v136 📋 주문표')
VAULT_MK = block('<!-- ==== v169 🔒 오프라인 서류 금고 (PRO)', '<!-- ==== /v169 🔒 오프라인 서류 금고 ==== -->')
# v173: 항공권·일자별 호텔·오늘의 숙소 칸은 입국신고서(#entryModal) 안으로 옮겼다
ENTRY_MK = block('<div id="entryModal" class="p168modal" hidden>', '<!-- ==== /v168 🛂 입국신고서 · 숙소복사 ==== -->')
ALL_MK = block('<!-- ==== v169 🪪 입국·체크인 서류 한 번에 보기', '<!-- ==== /v169 🪪 입국·체크인 서류 한 번에 보기 ==== -->')
PLACES_MK = block('<!-- ==== v169 ⭐ 평점 4.5+ 주변', '<!-- ==== /v169 ⭐ 평점 4.5+ 주변 ==== -->')
JS_BLK = block('/* ==== v169 🔒 오프라인 서류 금고 · ⭐ 평점 4.5+ 주변 (PRO) ====',
               '/* ==== /v169 🔒 서류 금고 · ⭐ 평점 4.5+ 주변 ==== */')

check('js_block', len(JS_BLK) > 20000, 'v169 스크립트 블록 %d 바이트' % len(JS_BLK))
check('mk_vault_btn', 'id="hubVaultBtn"' in AI_MK and '🔒 여권 정보' in AI_MK
      and 'class="p168pro">PRO' in AI_MK, '여행 비서 🔒 여권 정보 PRO (v180: 서류 금고 → 여권 정보)')
check('mk_places_btn', 'id="hubPlacesBtn"' in AI_MK and '🍽️ 주변 맛집' in AI_MK, '여행 비서 🍽️ 주변 맛집 PRO (v174)')
check('mk_row_v169', AI_MK.count('class="p168pro"') >= 4,
      'PRO 배지 4개 이상 (v180: 한 칸짜리 금고 줄은 2×2 격자로 합침)')
check('mk_vault_modal', 'id="vaultModal"' in VAULT_MK and 'class="p168modal" hidden' in VAULT_MK, '금고 모달')
check('mk_safe_note', SAFE_KO in VAULT_MK and 'id="vaultSafeTx"' in VAULT_MK, '안심 문구 그대로')
check('safe_note_fixed', VAULT_MK.index('class="p169safe"') < VAULT_MK.index('class="p168scroll"'),
      '안심 문구는 스크롤 밖(모달 맨 위 고정)')
check('css_safe_note', '.p169safe{' in CSS and 'flex:0 0 auto' in block('.p169safe{', '}', CSS.find('.p169safe{')),
      '고정 띠 css')
check('mk_passport', 'id="vaultPassportInput"' in VAULT_MK and 'id="vaultPassportImg"' in VAULT_MK
      and 'id="vaultPassportDelBtn"' in VAULT_MK, '여권 사본 넣기/보기/삭제')
check('mk_eticket', 'id="vaultEticketInput"' in ENTRY_MK and 'id="vaultEticketImg"' in ENTRY_MK, 'E-티켓 넣기/보기/삭제 (v173: 입국신고서 안)')
for fid, ph in [('vaultHDay', '1일차'), ('vaultHDate', '2027-03-01'), ('vaultHName', '호텔 영문명'),
                ('vaultHAddr', '영문 주소'), ('vaultHPhone', '전화번호')]:
    check('mk_field_' + fid, ('id="%s"' % fid) in ENTRY_MK, ph + ' (v173: 입국신고서 안)')
check('mk_hotel_save', 'id="vaultHotelAddBtn"' in ENTRY_MK and 'id="vaultHVoucherInput"' in ENTRY_MK,
      '일차별 호텔 저장 + 바우처 사진 (v173: 입국신고서 안)')
check('mk_today_box', 'id="vaultToday"' in ENTRY_MK, '오늘의 숙소 자리 (v173: 입국신고서 안)')
check('mk_one_touch', 'id="vaultAllBtn"' in VAULT_MK and '🪪 입국·체크인 서류 한 번에 보기' in VAULT_MK,
      '🪪 한 번에 보기 버튼')
check('mk_all_passport', 'id="allPassportImg"' in ALL_MK and 'class="p169big"' in ALL_MK, '① 여권 사본 크게')
check('mk_all_hotel', 'id="allHotelAddr"' in ALL_MK and 'id="allHotelCopyBtn"' in ALL_MK
      and 'id="allHotelTaxiBtn"' in ALL_MK and 'id="allHotelMapBtn"' in ALL_MK
      and 'id="allHotelVoucher"' in ALL_MK and 'id="allHotelTrainBtn"' in ALL_MK,
      '② 오늘 숙소 바우처·영문주소 복사·택시/지도')
check('mk_all_ticket', 'id="allEticketImg"' in ALL_MK, '③ E-티켓')
check('mk_places_sheet', 'id="placesModal"' in PLACES_MK and 'id="placesFoodBtn"' in PLACES_MK
      and 'id="placesHotelBtn"' in PLACES_MK and '🍽️ 2km 평점 4.5+ 맛집' in PLACES_MK
      and '🏨 2km 평점 4.5+ 호텔' in PLACES_MK, '맛집/호텔 두 버튼 시트')

print('\n[② 저장 — IndexedDB · localStorage · SharedPreferences]')
check('idb_db_name', "JB169_DB_NAME = 'june_bee_vault_db'" in JS_BLK and "JB169_STORE = 'files'" in JS_BLK,
      'june_bee_vault_db')
check('idb_create', "createObjectStore(JB169_STORE, { keyPath:'key' })" in JS_BLK, 'keyPath=key 스토어')
check('idb_api', all(x in JS_BLK for x in ['function v169IdbPut', 'function v169IdbGet', 'function v169IdbDel']),
      'put/get/delete')
check('ls_meta_key', "JB169_META_KEY = 'jb169_vault_meta_v1'" in JS_BLK, 'localStorage 메타 키')
check('pref_sync', "'jb169_vault_meta_v1']" in html, 'SharedPreferences 복원 목록에 금고 메타')
check('pref_write', 'aiPrefNative(k, s)' in func_src(JS_BLK, 'v169SSet'), '저장할 때 기기에도 같이 적는다')
check('no_upload', 'fetch(' not in JS_BLK and 'XMLHttpRequest' not in JS_BLK, '서버로 보내는 코드 없음')
check('pro_gate_vault', "jbRequirePro('vault')" in func_src(html, 'vaultOpen')
      and "jbRequirePro('vault')" in func_src(html, 'vaultAllOpen'), '금고·한 번에 보기 PRO 잠금')
# v184: 🍽️ 주변 맛집은 무료로 열었다 — Pro 잠금(jbRequirePro)을 걸지 않는다
check('pro_gate_places', "jbRequirePro('places')" not in func_src(html, 'v169PlacesOpen')
      and "jbRequirePro('places')" not in func_src(html, 'v169PlacesSheet'), 'v184: 주변 맛집 무료 (PRO 잠금 없음)')
# v184: 무료로 열린 🍽️ 주변 맛집은 Pro 목록에서 빼고, 🔄 비서 기본 화면을 넣었다
check('pro_modal_list', '🔒 여권 정보 : 여권 사진' in html and '🔄 비서 기본 화면' in html
      and '🍽️ 주변 맛집 : 내 주변 2km' not in html,
      'Pro 요금제 안내 목록 (v184)')

print('\n[③ 사전 — 7개 국어]')
dict_part = block('var V160_T = {', '  };\n  var V160_LANGS', html.find('var V160_T = {'))


def _langs(key):
    m = re.search(r'\n    %s:\{([^\n]*)\}' % key, dict_part)
    if not m:
        return {}
    return dict((L, (re.search(r'(?:^|, )%s:(.*?)(?=, (?:%s):|$)' % (L, '|'.join(LANGS)), m.group(1)) or [None, ''])[1].strip())
                for L in LANGS)


safe_langs = _langs('v169SafeNote')
check('i18n_safe_7', len(safe_langs) == 7 and safe_langs.get('ko', '').strip("'") == SAFE_KO,
      '안심 문구 7개 국어 · 한국어 원문 그대로')
check('i18n_safe_no_ko', all(('[가-힣]' not in safe_langs[L]) if False else not re.search(r'[가-힣]', safe_langs[L])
                            for L in LANGS[1:] if safe_langs.get(L)), '다른 6개 국어에 한글 없음')
for key in ['hubVaultBtn', 'hubPlacesBtn', 'vaultTitle', 'vaultAllBtn', 'vaultAllNote', 'vaultAllTitle',
            'placesTitle', 'placesHint', 'placesFoodBtn', 'placesHotelBtn', 'v169DayN']:
    v = _langs(key)
    check('i18n_' + key, len(v) == 7 and all(v.get(L) for L in LANGS), key)
check('i18n_day_fmt', '{n}일차' in (_langs('v169DayN').get('ko') or '')
      and 'Day {n}' in (_langs('v169DayN').get('en') or ''), '{n}일차 / Day {n}')
check('applier_vault', "sub('hubVaultBtn', '.p168lab', 'hubVaultBtn')" in html
      and "txt('vaultSafeTx', 'v169SafeNote')" in html, 'applier 가 금고 문구도 갈아 끼운다')

print('\n[④ 실행 검사 (quickjs — 진짜 IndexedDB 흉내)]')
UI_SRC = block('  var V160_T = {', '  function v160ApplyExtraUi(){')[:-len('  function v160ApplyExtraUi(){')]

HARNESS = r'''
var __els = {}, __toasts = [], __copied = [], __opened = [], __maps = [], __taxiOpen = [], __trainOpen = [];
var __lastSet = null, __lastCb = null, __prefs = [], __proCalls = [], __timers = [], __tid = 1;
function mkEl(id){
  var e = { id:id, textContent:'', innerHTML:'', hidden:false, value:'', src:'', style:{}, files:null,
    _cls:{}, _listeners:{}, _attrs:{},
    classList:{ add:function(c){ e._cls[c]=1; }, remove:function(c){ delete e._cls[c]; }, contains:function(c){ return !!e._cls[c]; } },
    addEventListener:function(t, fn){ (e._listeners[t] = e._listeners[t] || []).push(fn); },
    removeEventListener:function(){},
    getAttribute:function(k){ return (e._attrs && e._attrs[k] != null) ? e._attrs[k] : null; },
    setAttribute:function(k, v){ e._attrs[k] = String(v); },
    click:function(){ var l = e._listeners['click'] || []; for(var i=0;i<l.length;i++) l[i]({ target:e }); return true; },
    parentNode:null };
  __els[id] = e; return e;
}
var IDS = ['hubVaultBtn','hubPlacesBtn','vaultModal','vaultTitle','vaultSafeNote','vaultSafeTx','vaultCloseTop','vaultCloseBtn',
 'vaultAllBtn','vaultAllNote','vaultToday','vaultTodayTag','vaultHotels','vaultPassportImg','vaultPassportNote','vaultPassportInput',
 'vaultPassportPickBtn','vaultPassportViewBtn','vaultPassportDelBtn','vaultEticketImg','vaultEticketNote','vaultEticketInput',
 'vaultEticketPickBtn','vaultEticketViewBtn','vaultEticketDelBtn','vaultHDay','vaultHDate','vaultHName','vaultHAddr','vaultHPhone',
 'vaultHVoucherInput','vaultHVoucherNote','vaultHVoucherPickBtn','vaultHotelAddBtn','vaultDayHint',
 'vaultAllModal','vaultAllTitle','vaultAllCloseTop','vaultAllCloseBtn','allPassportImg','allPassportNote','allHotelHead',
 'allHotelDay','allHotelName','allHotelAddr','allHotelPhone','allHotelCopyBtn','allHotelPhoneCopyBtn','allHotelVoucher',
 'allHotelTaxiBtn','allHotelMapBtn','allHotelTrainBtn','allEticketImg','allEticketNote',
 'placesModal','placesTitle','placesHint','placesFoodBtn','placesHotelBtn','placesNote','placesCloseTop','placesCloseBtn','placesUrl'];
for(var i = 0; i < IDS.length; i++){ var _e = mkEl(IDS[i]); if(/Modal$/.test(IDS[i])) _e.hidden = true; }
function E(id){ return __els[id]; }
function $(id){ return __els[id] || null; }
var document = { getElementById:function(id){ return __els[id] || null; },
  body:{ classList:{ add:function(){}, remove:function(){} } },
  addEventListener:function(){}, createElement:function(){ return mkEl('tmp'); } };
function v168El(id){ return document.getElementById(id); }
var window = { jbTaxi:{ setLast:function(e){ __lastSet = e; return true; } } };
var uiLang = 'ko';

/* ---- 진짜 IndexedDB 흉내 (비동기 큐) ---- */
var __q = [], __stores = {};
function later(fn){ __q.push(fn); }
function flush(){ var g = 0; while(__q.length && g++ < 400){ var f = __q.shift(); try{ f(); }catch(e){} } return __q.length; }
var indexedDB = { open:function(name, ver){
  var req = { onupgradeneeded:null, onsuccess:null, onerror:null, onblocked:null, result:null };
  later(function(){
    var db = { name:name, version:ver,
      objectStoreNames:{ _n:{}, contains:function(n){ return !!this._n[n]; } },
      createObjectStore:function(n){ this.objectStoreNames._n[n] = 1; __stores[n] = __stores[n] || {}; return { name:n }; },
      transaction:function(store, mode){
        var tx = { oncomplete:null, onerror:null, onabort:null };
        var st = {
          put:function(o){ var r = {}; later(function(){ __stores[store] = __stores[store] || {};
              __stores[store][o.key] = JSON.parse(JSON.stringify(o));
              if(r.onsuccess) r.onsuccess({ target:{ result:o.key } }); if(tx.oncomplete) tx.oncomplete(); }); return r; },
          get:function(k){ var r = {}; later(function(){ var v = (__stores[store] || {})[k] || null;
              if(r.onsuccess) r.onsuccess({ target:{ result: v ? JSON.parse(JSON.stringify(v)) : null } }); if(tx.oncomplete) tx.oncomplete(); }); return r; },
          'delete':function(k){ var r = {}; later(function(){ if(__stores[store]) delete __stores[store][k];
              if(r.onsuccess) r.onsuccess({ target:{ result:true } }); if(tx.oncomplete) tx.oncomplete(); }); return r; }
        };
        tx.objectStore = function(){ return st; };
        return tx;
      } };
    req.result = db;
    if(!db.objectStoreNames.contains('files') && req.onupgradeneeded) req.onupgradeneeded({ target:{ result:db } });
    if(req.onsuccess) req.onsuccess({ target:{ result:db } });
  });
  return req;
} };

var __ls = {};
var localStorage = { getItem:function(k){ return Object.prototype.hasOwnProperty.call(__ls, k) ? __ls[k] : null; },
  setItem:function(k, v){ __ls[k] = String(v); }, removeItem:function(k){ delete __ls[k]; } };
function aiPrefNative(k, v){ __prefs.push([k, v]); return true; }
function toast(m){ __toasts.push(String(m)); return String(m); }
function copyToClipboard(v){ __copied.push(String(v)); return true; }
function v163Open(u){ __opened.push(String(u)); return true; }
function taxiWeb(u){ __opened.push(String(u)); return true; }
function taxiOpen(cc){ __taxiOpen.push(String(cc || '')); return true; }
function ltOpen(){ __trainOpen.push(1); return true; }
function aiOpenMap(q, z){ __maps.push(String(q)); return true; }
function v157MuteSpeech(){ return true; }
var __gate = { allow:true };
function jbRequirePro(f){ __proCalls.push(String(f)); return __gate.allow; }
function v168LodgingGet(){ try{ return JSON.parse(localStorage.getItem('jb168_lodging_v1') || '{}') || {}; }catch(e){ return {}; } }
function v168LodgingSave(o){ try{ localStorage.setItem('jb168_lodging_v1', JSON.stringify(o || {})); }catch(e){} return o; }
var __tripOrigin = null;
function jbTaxiOrigin(cb){ cb(__tripOrigin); }
var __geoPos = null;
var navigator = { geolocation:{ getCurrentPosition:function(ok, err){ if(__geoPos) ok({ coords:{ latitude:__geoPos.lat, longitude:__geoPos.lon } }); else if(err) err({ code:1 }); } } };
function setTimeout(fn, ms){ __timers.push({ id:__tid, fn:fn, ms:Number(ms) }); return __tid++; }
function clearTimeout(id){ for(var i=0;i<__timers.length;i++) if(__timers[i].id===id) __timers[i].done = true; }
function setInterval(fn, ms){ return __tid++; }
function clearInterval(){ }
function mkTarget(attrs){ return { getAttribute:function(k){ return (attrs && attrs[k] != null) ? String(attrs[k]) : null; }, parentNode:null }; }
var out = {};
'''

TEST_JS = r'''
/* ---- ① 금고 열기 · PRO 잠금 ---- */
out.open_ok = vaultOpen();
out.modal_open = E('vaultModal').hidden === false;
out.gate_vault = __proCalls[__proCalls.length - 1];
out.safe_ko = E('vaultSafeTx').textContent;
out.today_empty = E('vaultToday').innerHTML;

/* ---- ② 일차별 호텔 저장 · 오늘 날짜 자동 매칭 ---- */
var h1 = v169HotelSave({ day:1, date:'2027-03-01', name:'Hotel One', addr:'1 Sukhumvit Rd, Bangkok', phone:'+66 2 111 1111' });
var h2 = v169HotelSave({ day:2, date:'2027-03-02', name:'Hotel Two', addr:'2 Silom Rd, Bangkok', phone:'+66 2 222 2222' });
var h3 = v169HotelSave({ day:3, date:'2027-03-03', name:'Hotel Three', addr:'3 Sukhumvit Soi 11, Bangkok', phone:'+66 2 333 3333' });
out.hotel_count = v169Hotels().length;
out.meta_ls = JSON.parse(localStorage.getItem('jb169_vault_meta_v1'));
out.pref_saved = __prefs.length > 0 && __prefs[__prefs.length - 1][0] === 'jb169_vault_meta_v1';
out.today_d2 = v169TodayHotel(new Date(2027, 2, 2, 12, 0, 0).getTime());
out.today_other = v169TodayHotel(new Date(2027, 4, 1, 12, 0, 0).getTime());
out.lodg_after = v169ApplyToday(new Date(2027, 2, 2, 12, 0, 0).getTime());
out.lodg_ls = JSON.parse(localStorage.getItem('jb168_lodging_v1'));
out.pin = v169Pin(h3.id);
out.today_pin = v169TodayHotel();
out.hotel_list_html = v169HotelListHtml();
out.day_ko = v169DayLabel(h2);

/* 날짜가 없는 항목은 날짜 순서로 1일차·2일차 */
var hx = v169HotelSave({ date:'2027-04-10', name:'Later Hotel', addr:'Later Addr' });
out.day_auto = v169HotelById(hx.id).day;   /* 4번째 숙소 → 4일차 */
v169HotelDel(hx.id);

/* 숙소가 하나도 없고 기존 수동 입력만 있으면 그것을 그대로 (덮어쓰지 않는다) */
var keep = v169Hotels();
(function(){ var m = v169MetaGet(); m.hotels = []; m.pin = ''; v169MetaSave(m); })();
v168LodgingSave({ name:'Manual Hotel', addr:'Manual Addr 9', phone:'+1', checkin:'2027-01-01', resv:'R1' });
out.today_manual = v169TodayHotel();
out.manual_keep = v169ApplyLodging(null);
out.lodg_still = JSON.parse(localStorage.getItem('jb168_lodging_v1'));
(function(){ var m = v169MetaGet(); m.hotels = keep; m.pin = h3.id; v169MetaSave(m); })();

/* ---- ③ 사진 — IndexedDB 저장/읽기/삭제 ---- */
out.img_save = v169ImgTaken('passport', 'data:image/jpeg;base64,AAAA', 'passport.jpg', 'image/jpeg');
flush();
out.idb_passport = __stores['files']['passport'] ? __stores['files']['passport'].dataUrl : '';
out.meta_pass = v169MetaGet().passport.has;
jb169Cache = {}; jb169Mem = {};                       /* 캐시를 비워 IndexedDB 에서만 읽는다 (오프라인) */
var got = '';
v169ImgLoad('passport', function(d){ got = d; });
flush();
out.img_offpeak = got;
out.ticket_save = v169ImgTaken('eticket', 'data:image/jpeg;base64,BBBB', 'ticket.png', 'image/png');
flush();
jb169Cache = {}; jb169Mem = {};
var got2 = '';
v169ImgLoad('eticket', function(d){ got2 = d; });
flush();
out.img_ticket = got2;
/* 숙소 바우처 사진 */
var vid = v169TodayHotel().hotel.id;   /* 지금 '오늘의 숙소' (3일차) */
v169ImgSave('voucher:' + vid, { dataUrl:'data:image/jpeg;base64,VVVV', name:'voucher.jpg' }, function(){});
flush();
v169HotelSave({ id:vid, hasVoucher:true });

/* ---- ④ 🪪 한 번에 보기 ---- */
__geoPos = { lat:13.7563, lon:100.5018 };
out.all_open = vaultAllOpen();
out.all_modal = E('vaultAllModal').hidden === false;
flush();
out.all_passport_src = E('allPassportImg').src;
out.all_passport_hidden = E('allPassportImg').hidden;
out.all_ticket_src = E('allEticketImg').src;
out.all_hotel_name = E('allHotelName').textContent;
out.all_hotel_addr = E('allHotelAddr').value;
out.all_hotel_phone = E('allHotelPhone').value;
out.all_hotel_head = E('allHotelHead').textContent;
out.all_hotel_voucher = E('allHotelVoucher').src;
/* 주소 1탭 복사 */
__copied = [];
E('allHotelCopyBtn').click();
out.copied_addr = __copied[0];
/* 택시 · 지도 · 막차 */
__lastSet = null; __taxiOpen = []; __maps = []; __trainOpen = [];
E('allHotelTaxiBtn').click();
out.taxi_set = __lastSet;
out.taxi_open = __taxiOpen.length;
E('allHotelMapBtn').click();
out.map_query = __maps[0];
E('allHotelTrainBtn').click();
out.train_open = __trainOpen.length;

/* ---- ⑤ 오늘의 숙소 카드 — 영문주소 복사 (data-v169copy) ---- */
__copied = [];
E('vaultModal')._listeners['click'][0]({ target: mkTarget({ 'data-v169copy':'4 Sukhumvit Rd, Bangkok' }) });
out.vault_copy = __copied[0];

/* ---- ⑥ 일차별 호텔 카드 — 오늘 숙소로 적용 / 삭제 ---- */
out.list_on = v169HotelListHtml().indexOf('p169hcard on') >= 0;
E('vaultHotels')._listeners['click'][0]({ target: mkTarget({ 'data-v169h':'apply', 'data-v169id':h1.id }) });
out.pin_after_click = v169TodayHotel();
/* 폼에서 새 숙소 추가 */
E('vaultHDay').value = '4'; E('vaultHDate').value = '2027-03-04';
E('vaultHName').value = 'Hotel Four'; E('vaultHAddr').value = '4 Sukhumvit Rd, Bangkok'; E('vaultHPhone').value = '+66 2 444 4444';
out.hotel_add = v169HotelAdd();
out.hotel_added = v169HotelById(v169Hotels()[v169Hotels().length - 1].id);
out.add_form_cleared = E('vaultHDate').value === '';
/* 날짜·이름 없이 저장은 막힌다 */
E('vaultHDate').value = ''; E('vaultHDay').value = ''; E('vaultHName').value = ''; E('vaultHAddr').value = '';
out.hotel_add_empty = v169HotelAdd();

/* ---- ⑦ ⭐ 반경 2km · 평점 4.5+ 구글 지도 ---- */
uiLang = 'ko';
out.url_food = v169PlacesUrl('food', 13.7563, 100.5018);
out.url_hotel = v169PlacesUrl('hotel', 13.7563, 100.5018);
out.url_nogps = v169PlacesUrl('food', NaN, NaN);
uiLang = 'en';
out.url_food_en = v169PlacesUrl('food', 13.7563, 100.5018);
out.q_en = v169PlacesQuery('hotel');
uiLang = 'ko';
/* 시트 */
__proCalls.length = 0;
out.sheet = v169PlacesSheet();
out.sheet_open = E('placesModal').hidden === false;
out.gate_places = __proCalls.length ? __proCalls[__proCalls.length - 1] : '';
/* GPS 로 열기 */
__opened = [];
__geoPos = { lat:13.7563, lon:100.5018 };
out.places_open = v169PlacesOpen('food');
out.places_opened_url = __opened[0];
out.places_note = E('placesNote').textContent;
out.sheet_closed = E('placesModal').hidden;
/* GPS 실패 → 오늘 동선 마지막 지점 */
__opened = []; __geoPos = null; __tripOrigin = { lat:13.75, lon:100.5, src:'trip' };
out.places_trip = v169PlacesOpen('hotel');
out.places_trip_url = __opened[0];
out.places_trip_note = E('placesNote').textContent;
/* 둘 다 실패 → 기본 검색 */
__opened = []; __tripOrigin = null;
out.places_fallback = v169PlacesOpen('food');
out.places_fallback_url = __opened[0];
out.places_fallback_note = E('placesNote').textContent;

/* ---- ⑧ 다른 언어 — 안심 문구 · 일차 이름 ---- */
uiLang = 'en';
v169PaintSafeNote();
out.safe_en = E('vaultSafeTx').textContent;
out.day_en = v169DayLabel(h2);
v169VaultPaint();
out.list_en = E('vaultHotels').innerHTML;
uiLang = 'ko';
v169PaintSafeNote();
out.safe_back = E('vaultSafeTx').textContent;

/* ---- ⑨ 사진 삭제 — 폰에서도 사라진다 ---- */
v169ImgDelete('passport');
flush();
out.del_idb = __stores['files']['passport'] ? 'yes' : 'no';
out.del_meta = v169MetaGet().passport.has;
jb169Cache = {}; jb169Mem = {};
var gone = 'x';
v169ImgLoad('passport', function(d){ gone = d; });
flush();
out.del_load = gone;

/* ---- ⑩ 닫기 · PRO 잠금이면 안 열린다 ---- */
out.close_now = vaultClose();
out.closed = E('vaultModal').hidden;
out.all_close = vaultAllClose();
__gate.allow = false;
E('vaultModal').hidden = true;
out.blocked_open = vaultOpen();
out.blocked_hidden = E('vaultModal').hidden;
out.blocked_feature = __proCalls[__proCalls.length - 1];
__proCalls.length = 0;
__opened = [];
out.blocked_places = v169PlacesOpen('food');
out.blocked_places_feature = __proCalls.length ? __proCalls[__proCalls.length - 1] : '';
__gate.allow = true;

JSON.stringify(out);
'''

JS = HARNESS + UI_SRC + JS_BLK + TEST_JS
res = json.loads(quickjs.Context().eval(JS))

check('run_open', res['open_ok'] is True and res['modal_open'] is True and res['gate_vault'] == 'vault', '금고 열림 · PRO 게이트')
check('run_safe_note', res['safe_ko'].strip() == SAFE_KO, '한국어 안심 문구 그대로')
check('run_today_empty', 'vaultTodayEmpty' in res['today_empty'], '숙소 없을 때 안내')
check('run_hotel_save', res['hotel_count'] == 3 and res['meta_ls']['hotels'][0]['name'] == 'Hotel One'
      and res['meta_ls']['hotels'][1]['date'] == '2027-03-02' and res['pref_saved'] is True,
      '3개 숙소 · localStorage + SharedPreferences')
check('run_today_match', res['today_d2']['why'] == 'today' and res['today_d2']['hotel']['name'] == 'Hotel Two',
      '2일차 날짜 → Hotel Two')
check('run_today_other', res['today_other']['why'] == 'first' and res['today_other']['hotel']['name'] == 'Hotel One',
      '날짜가 안 맞으면 첫 번째 숙소')
check('run_apply_lodg', res['lodg_ls']['name'] == 'Hotel Two' and res['lodg_ls']['addr'] == '2 Silom Rd, Bangkok'
      and res['lodg_ls']['checkin'] == '2027-03-02', 'jb168_lodging_v1 로 자동 연동')
check('run_pin', res['today_pin']['why'] == 'pin' and res['today_pin']['hotel']['name'] == 'Hotel Three',
      '📌 오늘 숙소로 적용')
check('run_list_html', 'Hotel One' in res['hotel_list_html'] and 'Hotel Three' in res['hotel_list_html']
      and 'data-v169h="apply"' in res['hotel_list_html'] and 'data-v169h="del"' in res['hotel_list_html'],
      '일차별 호텔 카드')
check('run_day_label', res['day_ko'] == '2일차' and res['day_auto'] == 4, '일차 이름 · 날짜로 자동 채움')
check('run_manual_keep', res['today_manual']['why'] == 'manual' and res['manual_keep'] is False
      and res['lodg_still']['name'] == 'Manual Hotel', '수동 입력 숙소는 덮어쓰지 않음')

check('run_img_idb', res['img_save'] is True and res['idb_passport'] == 'data:image/jpeg;base64,AAAA'
      and res['meta_pass'] is True and res['img_offpeak'] == 'data:image/jpeg;base64,AAAA',
      'IndexedDB 저장 → 캐시 없이(오프라인) 읽기')
check('run_img_ticket', res['ticket_save'] is True and res['img_ticket'] == 'data:image/jpeg;base64,BBBB', 'E-티켓도 같은 금고')

check('run_all_open', res['all_open'] is True and res['all_modal'] is True, '🪪 한 번에 보기 열림')
check('run_all_passport', res['all_passport_src'] == 'data:image/jpeg;base64,AAAA' and res['all_passport_hidden'] is False,
      '① 여권 사본 크게')
check('run_all_ticket', res['all_ticket_src'] == 'data:image/jpeg;base64,BBBB', '③ E-티켓')
check('run_all_hotel', res['all_hotel_addr'] == '3 Sukhumvit Soi 11, Bangkok' and res['all_hotel_phone'] == '+66 2 333 3333'
      and '3일차' in res['all_hotel_head'], '② 오늘(3일차) 숙소 영문주소·전화')
check('run_all_voucher', res['all_hotel_voucher'] == 'data:image/jpeg;base64,VVVV', '숙소 바우처 사진')
check('run_all_copy', res['copied_addr'] == '3 Sukhumvit Soi 11, Bangkok', '영문주소 1탭 복사')
check('run_all_taxi', res['taxi_set'] and res['taxi_set']['addr'] == '3 Sukhumvit Soi 11, Bangkok'
      and res['taxi_open'] == 1, '🚕 택시 목적지로 연결')
check('run_all_map', res['map_query'] == '3 Sukhumvit Soi 11, Bangkok', '🗺️ 지도 바로가기')
check('run_all_train', res['train_open'] == 1, '🚇 숙소 막차로 연결')
check('run_vault_copy', res['vault_copy'] == '4 Sukhumvit Rd, Bangkok', '금고 카드에서도 복사')
check('run_card_apply', res['list_on'] is True and res['pin_after_click']['hotel']['name'] == 'Hotel One', '카드에서 오늘 숙소 적용')
check('run_hotel_add', res['hotel_add'] is True and res['hotel_added']['name'] == 'Hotel Four'
      and res['hotel_added']['day'] == 4 and res['add_form_cleared'] is True, '폼으로 4일차 숙소 저장')
check('run_hotel_add_empty', res['hotel_add_empty'] is False, '이름·날짜 없으면 저장 안 함')

check('run_url_food', res['url_food'].startswith('https://www.google.com/maps/search/')
      and '@13.75630,100.50180,15z' in res['url_food'] and '평점+4.5+이상+맛집' in res['url_food'],
      res['url_food'])
check('run_url_hotel', '평점+4.5+이상+호텔' in res['url_hotel'] and '15z' in res['url_hotel'], res['url_hotel'])
check('run_url_en', 'rating+4.5+restaurants' in res['url_food_en'] and 'rating 4.5+ hotels' in res['q_en'],
      res['url_food_en'])
check('run_url_nogps', '@' not in res['url_nogps'] and res['url_nogps'].endswith('맛집'), res['url_nogps'])
check('run_sheet', res['sheet'] is True and res['sheet_open'] is True and res['gate_places'] == '',
      'v184: ⭐ 시트가 PRO 게이트 없이 열린다')
check('run_places_gps', res['places_open'] is True and res['places_opened_url'] == res['url_food']
      and res['sheet_closed'] is True and '2km' in res['places_note'], res['places_opened_url'])
check('run_places_trip', '@13.75000,100.50000,15z' in res['places_trip_url'] and '동선' in res['places_trip_note'],
      res['places_trip_note'])
check('run_places_fallback', '@' not in res['places_fallback_url'] and '검색' in res['places_fallback_note'],
      res['places_fallback_note'])

check('run_safe_en', res['safe_en'] != SAFE_KO and not re.search(r'[가-힣]', res['safe_en']), res['safe_en'][:40])
check('run_day_en', res['day_en'] == 'Day 2' and 'Day 1' in res['list_en'] and 'Hotel One' in res['list_en'], res['day_en'])
check('run_safe_back', res['safe_back'].strip() == SAFE_KO, '한국어로 되돌아온다')
check('run_img_del', res['del_idb'] == 'no' and res['del_meta'] is False and res['del_load'] == '',
      '삭제하면 IndexedDB · 메타 모두 사라짐')
check('run_close', res['close_now'] is True and res['closed'] is True and res['all_close'] is True, '닫기')
check('run_blocked', res['blocked_open'] is False and res['blocked_hidden'] is True
      and res['blocked_feature'] == 'vault' and res['blocked_places'] is True
      and res['blocked_places_feature'] == '', 'v184: 30일 뒤에도 🔒 금고는 잠기고 🍽️ 주변 맛집은 열린다')

print('\n[⑤ 문법 · 동기화 · 버전]')
src_js = re.findall(r'<script>(.*?)</script>', html, re.S)
ok = True
for i, js in enumerate(src_js):
    try:
        esprima.parseScript(js)
    except Exception as e:
        ok = False
        print('   esprima block', i, e)
check('esprima', ok, '스크립트 문법 통과 (%d블록)' % len(src_js))
same = False
try:
    same = open(ASSETS, 'rb').read() == open(path, 'rb').read()
except Exception:
    same = False
check('same_asset', same, 'index.html == assets/index.html')
check('ver_code', 'versionCode = 184' in gradle, 'versionCode 169')
check('ver_name', 'versionName = "1.8.4"' in gradle, 'versionName 1.6.9')
check('ver_footer', 'June bee Version 1.8.4' in html and 'June bee Version 1.6.8' not in html, '하단 1.6.9')

print('\n%d개 검사 · 실패 %d%s' % (checks[0], len(fails), (' — ' + ', '.join(fails)) if fails else ''))
if fails:
    sys.exit(1)
