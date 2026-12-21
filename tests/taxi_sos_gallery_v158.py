# -*- coding: utf-8 -*-
"""v158 검사 — 🚕 헤더 택시(GPS + 앱 연동 + 아고다 캡처) · 🆘 긴급·대사관 · 🖼️ 사진첩 저장 · ✈️ 생존 회화 10선.

준 요청(2026-12-16)
  ① "맨 위에 준비된 해외여행 앞에 뭐 하나 넣을 수 있을 거 같은데. 완전 필요한 걸로 직관적이게 ·
      제일 필요한 게 택시겠지? 도착하자마자"
     → 헤더 #topTaxiBtn(🚕 택시 알약) · 전용 창 #taxiModal
  ② "택시 호출을 할 수 있게 어플 연동을 하는 게 나을 거 같애 · 주요 나라에서 많이 쓰는 어플로
      GPS 기반으로 자동으로 우선 표시되게 · 누르면 깔려 있는 어플이 뜨도록 · 선택할 수도 있게는 해야 할 거 같아"
     → 나라 칩 10개(지금 나라 자동) · 나라별 1~3순위 앱 · ✅ 설치됨 · AND.isAppInstalled / launchAppOrStore
  ③ "아고다 예약해서 캡처본 사진첩에 넣어 둔 거 번역기 화면에 사진 불러오기 해서 여기로 가 주세요 얼마예요
      나타나게 · 사진에서 주소를 AI가 인식하고 지도 열기 버튼을 만들 수 있어?"
     → [TAXI: 목적지 | 주소 | 현지어 문장 | 현지어 문장] 파싱 · 📺 크게 보기 · 🔊 읽어 주기 · 🗺️ 지도 열기
  ④ "아참 영수증이나 메뉴 저장하기 누르면 사진첩에 저장되게 할 수 있지?"
     → MainActivity.savePngToGallery (MediaStore Pictures/JuneBee) · 메뉴/영수증 저장 때 Canvas PNG
  ⑤ "각국 대사관 연락처랑 전화가 안 될 시 연락할 수 있는 방법. 대사관 아이콘 하나 만들어 놓을까?"
     → #sosModal 10개국 공식 번호 + 영사콜센터 + 카톡 안내 + 긴급 카드 4종 + #transitModal 연결
  ⑥ "자주 쓰는 말에 여행 필수 생존 회화 10개 기본으로 넣어 줘"
     → V158_SURVIVAL 10문장 (비어 있을 때만 채운다)

  python3 tests/taxi_sos_gallery_v158.py [index.html 경로]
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
kt = open(os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon',
                       'translatorvoice', 'MainActivity.kt'), encoding='utf-8').read()
mani = open(os.path.join(ROOT, 'android', 'app', 'src', 'main', 'AndroidManifest.xml'), encoding='utf-8').read()
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets', 'index.html')

fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-28s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-28s %s' % (name, detail))


def block(a, b, start=0):
    i = html.find(a, start)
    if i < 0:
        return ''
    j = html.find(b, i)
    if j < 0:
        return ''
    return html[i:j + len(b)]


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


CSS = block('<style>', '</style>')
HEADER = block('<div class="brandline">', '</div>')
TRANSIT_MK = block('<div class="modal" id="transitModal" hidden>', '<!-- ==== /v141 transit modal ==== -->')
TAXI_MK = block('<div id="taxiModal" hidden>', '<!-- ==== /v158 🚕 택시 ==== -->')
SOS_MK = block('<div id="sosModal" hidden>', '<!-- ==== /v158 🆘 긴급·대사관 ==== -->')
AI_MK = block('<div class="promodal" id="aiModal" hidden>', '<!-- ==== v136 📋 주문표')
TAXI_BLK = block('var TAXI_COUNTRIES = [', '/* ==== /v158 🚕 택시 ==== */')
SOS_BLK = block('var SOS_CALL_CENTER = ', '/* ==== /v158 🆘 긴급·대사관 ==== */')
GAL_BLK = block('var V158_GALLERY_W = 800;', '/* ==== /v158 🖼️ 사진첩 저장 ==== */')
PHR_BLK = block("var V158_SEED_KEY = 'v158_phrases_seeded';", '/* ==== /v158 ✈️ 생존 회화 ==== */')
MENU_SAVE = func_src(html, 'v152MenuSave')
RECEIPT_SAVE = func_src(html, 'v152ReceiptSave')

print('v158 검사 —', path)

# ======================================================================
# ① 🚕 맨 위 헤더 택시 버튼
# ======================================================================
print('\n[① 헤더 🚕 택시]')
check('mk_header_btn', 'id="topTaxiBtn"' in HEADER, '맨 위 줄에 #topTaxiBtn')
check('mk_btn_label', '>🚕 택시</button>' in HEADER, '알약 버튼 글자 = 🚕 택시')
check('mk_btn_before_tail', HEADER.index('id="topTaxiBtn"') < HEADER.index('id="jbTail"'),
      '준비된 해외여행(#jbTail) 바로 앞')
check('mk_btn_type', 'type="button" class="jbtaxi" id="topTaxiBtn"' in HEADER, 'button + .jbtaxi')
check('css_btn_pill', '.jbtaxi{' in CSS and 'border-radius:999px' in block('.jbtaxi{', '}'),
      '작은 알약 모양')
check('css_btn_small', 'font-size:9.5px' in block('.jbtaxi{', '}') and 'height:22px' in block('.jbtaxi{', '}'),
      '360dp 한 줄에 들어가게 9.5px · 22px')
check('css_btn_nowrap', 'white-space:nowrap' in block('.jbtaxi{', '}'), '줄바꿈 없음')
check('css_btn_flex', 'flex:0 0 auto' in block('.jbtaxi{', '}'), '로고·배지가 밀지 않게')

# ======================================================================
# ② 🚕 택시 창 — 나라 칩 10개 · GPS 자동 · 앱 1~3순위 · 설치됨 · 실행
# ======================================================================
print('\n[② 택시 창]')
for el in ('id="taxiChips"', 'id="taxiApps"', 'id="taxiShotBtn"', 'id="taxiShotInput"',
           'id="taxiCard"', 'id="taxiSpeakBtn"', 'id="taxiSayHint"', 'id="taxiMapFullBtn"'):
    check('mk_' + el.split('"')[1], el in TAXI_MK, el)
check('mk_no_taxiBigBtn', 'id="taxiBigBtn"' not in TAXI_MK, 'v168: 주황색 크게보기 버튼 제거')
check('mk_no_taxiMapBtn', 'id="taxiMapBtn"' not in TAXI_MK, 'v168: 녹색 지도열기 버튼 제거')
check('mk_shot_label', '📸 예약 캡처 · 호텔 사진 불러오기' in TAXI_MK, '아고다 캡처 불러오기 버튼')
check('mk_map_label', 'id="taxiMapFullBtn">지도열기<' in TAXI_MK, 'v168: 지도열기 버튼')
check('css_taxi_full', '#taxiModal,#sosModal{position:fixed;inset:0;z-index:1390' in CSS, '전체화면 창')
check('js_ten_countries', TAXI_BLK.count("{ code:'") == 10, '10개국 (%d)' % TAXI_BLK.count("{ code:'"))
for cc in ('TH', 'JP', 'VN', 'TW', 'CN', 'PH', 'SG', 'US', 'EU', 'KR'):
    check('js_cc_' + cc, "code:'%s'" % cc in TAXI_BLK, cc)
for pkg in ('com.grabtaxi.passenger', 'ee.mtakso.client', 'com.ubercab', 'com.dena.automotive.taxibell',
            'tw.com.mtaxi.passenger', 'com.didiglobal.passenger', 'com.sdu.didi.psnger', 'com.kakao.taxi'):
    check('js_pkg_' + pkg.split('.')[-1], pkg in TAXI_BLK, pkg)
check('js_gps_read', 'function taxiGeoRead(){' in TAXI_BLK and 'transitGeoRead' in TAXI_BLK
      and "localStorage.getItem('fx_geo_v1')" in TAXI_BLK, 'GPS 는 transit_geo_v1 · fx_geo_v1 을 그대로 쓴다')
check('js_gps_normalize', 'function taxiNormalizeCc(' in TAXI_BLK and "'EU'" in TAXI_BLK,
      '유럽 나라는 EU 로 묶는다')
check('js_gps_watch', 'function taxiWatchGeo(' in TAXI_BLK and 'transitDetectGeo(0)' in TAXI_BLK,
      'GPS 가 늦게 잡혀도 다시 칠한다')
check('js_manual_chip', 'taxiSetCountry(cc, true)' in TAXI_BLK, '칩을 누르면 손으로 고정')
check('js_installed_badge', "'✅ 설치됨'" in TAXI_BLK and "'⬇ 설치'" in TAXI_BLK, '설치됨 / 설치 배지')
check('js_installed_call', 'AND.isAppInstalled' in TAXI_BLK, 'AND.isAppInstalled 로 확인')
check('js_launch_call', 'AND.launchAppOrStore' in TAXI_BLK, 'AND.launchAppOrStore 로 실행')
check('js_launch_fallback', 'function taxiWeb(' in TAXI_BLK and 'openExternalUrl' in TAXI_BLK,
      '앱·스토어가 안 되면 공식 웹')
check('js_parse_fn', 'function taxiParse(' in TAXI_BLK and 'TAXI' in TAXI_BLK, '[TAXI: …] 파서')
check('js_prompt_fmt', '[TAXI: place name | exact local address | request sentence | price sentence]' in TAXI_BLK,
      'AI 에게 같은 형식으로 묻는다')
check('js_map_top', 'aiOpenMap(q, 1500)' in TAXI_BLK, '지도는 택시 창 위로 (1500)')
check('js_bigshow', 'openBigShow(foreign, home, taxiSayLang(), false)' in TAXI_BLK, '📺 크게 보기')
check('js_speak', 'speakText(txt, lang' in TAXI_BLK and 'function taxiSpeakPart' in TAXI_BLK,
      'v168: 문장 버튼·읽어 주기 모두 도착지 언어로')
check('js_resize', 'resizePhoto(file, 0, opts)' in TAXI_BLK and 'aiB64Of(' in TAXI_BLK,
      '사진은 줄여서 AI 로')
check('js_key_guard', 'aiHasKey' in TAXI_BLK and 'aiConnectOpen' in TAXI_BLK, '키가 없으면 연결 안내')
check('css_modal_above', 'body.taxiOpen #bigShowModal,body.sosOpen #bigShowModal{z-index:1500}' in CSS,
      '큰 화면이 택시·긴급 창 위로')
# v164: 여행 비서(#aiModal)는 하위 창을 덮지 않는다 — 키 연결 창만 전체화면 창 위로 올린다
check('css_ai_above', 'body.taxiOpen #aiConnectModal' in CSS and 'z-index:1600' in CSS,
      'AI 키 연결 창은 전체화면 창 위로')
check('css_aimodal_stays_below', 'body.taxiOpen #aiModal' not in CSS,
      'v164: 여행 비서는 택시·바가지·긴급 창 아래에 그대로')

# ---- 앱 다리(Kotlin) ----
print('\n[②-1 앱 다리]')
check('kt_is_installed', 'fun isAppInstalled(pkg: String?): Boolean' in kt, 'isAppInstalled')
check('kt_launch_intent', 'getLaunchIntentForPackage(p)' in kt, '설치 여부·실행 인텐트')
check('kt_launch_store', 'fun launchAppOrStore(pkg: String?, deepLink: String?): String' in kt, 'launchAppOrStore')
check('kt_market', 'market://details?id=' in kt, '없으면 Play 스토어')
check('kt_web_store', 'https://play.google.com/store/apps/details?id=' in kt, '스토어도 없으면 웹')
check('js_bridge_installed', "Native.isAppInstalled = jbTaxiReady ? jbIsAppInstalled : null;" in html,
      'AND.isAppInstalled 노출')
check('js_bridge_launch', 'Native.launchAppOrStore = jbTaxiReady ? jbLaunchAppOrStore : null;' in html,
      'AND.launchAppOrStore 노출')
_qi = mani.find('<queries>')
queries = mani[_qi:mani.find('</queries>', _qi) + 10] if _qi >= 0 else ''
check('mani_queries', '<package android:name="com.grabtaxi.passenger" />' in queries
      and '<package android:name="com.kakao.taxi" />' in queries,
      'Android 11+ 패키지 가시성에 택시 앱 등록')

# ======================================================================
# ③ 🆘 긴급·대사관
# ======================================================================
print('\n[③ 긴급·대사관]')
check('mk_sos_modal', 'id="sosModal"' in html and 'id="sosChips"' in SOS_MK and 'id="sosNums"' in SOS_MK,
      '#sosModal · 나라 칩 · 번호 목록')
check('mk_ai_sos_btn', 'id="aiSosBtn">🆘 긴급 · 대사관 연락처</button>' in html, '여행 비서 안 🆘 버튼')
check('mk_ai_sos_in_ai', 'id="aiSosBtn"' in AI_MK, '#aiModal 안에 있다')
check('mk_transit_sos', 'id="transitSosBtn">🆘 이 나라 대사관·긴급번호 보기</button>' in TRANSIT_MK,
      '🚆 교통 나라 화면 맨 아래 🆘')
check('js_transit_sos', "if($('transitSosBtn')) $('transitSosBtn').addEventListener" in SOS_BLK,
      '그 버튼이 그 나라로 #sosModal 을 연다')
check('js_transit_cc', 'sosOpen(cc)' in SOS_BLK and 'transitCurCode' in SOS_BLK, '지금 보던 나라 코드')
check('js_call_center', "var SOS_CALL_CENTER = '+82-2-3210-0404';" in SOS_BLK, '24시간 영사안전콜센터')
check('mk_call_center', '📞 +82-2-3210-0404' in SOS_MK, '창에도 번호 그대로')
check('js_kakao', '카카오톡' in SOS_MK and '영사콜센터' in SOS_MK, '전화가 안 될 때 — 카카오톡 안내')
check('js_free_app', '영사안전콜센터' in SOS_MK and '영사민원24' in SOS_MK, '무료전화 앱 · 영사민원24')
check('js_tel', "var url = 'tel:' + tel;" in SOS_BLK and "replace(/[^+0-9]/g, '')" in SOS_BLK,
      '번호를 누르면 tel: 로 전화')
check('js_ten_sos', SOS_BLK.count("{ code:'") == 10, '10개국 (%d)' % SOS_BLK.count("{ code:'"))
NUMS = [
    ('태국', '+66-2-481-6000'), ('태국', '+66-81-914-5803'), ('태국', '191'), ('태국', '1155'), ('태국', '1669'),
    ('일본', '+81-3-3455-2601'), ('일본', '+81-70-2153-5454'), ('일본', '110'), ('일본', '119'),
    ('베트남', '+84-24-3771-0404'), ('베트남', '+84-90-402-6126'), ('베트남', '113'), ('베트남', '115'),
    ('대만', '+886-2-2758-8320'), ('대만', '+886-912-069-230'),
    ('중국', '+86-10-8531-0700'), ('중국', '+86-186-1173-0089'), ('중국', '120'),
    ('필리핀', '+63-2-8856-9210'), ('필리핀', '+63-917-817-5703'),
    ('싱가포르', '+65-6256-1188'), ('싱가포르', '+65-9654-3528'), ('싱가포르', '999'), ('싱가포르', '995'),
    ('미국', '+1-202-939-5600'), ('미국', '+1-202-641-8761'),
    ('프랑스', '+33-1-4753-0101'), ('프랑스', '+33-6-8028-5396'),
    ('영국', '+44-20-7227-5500'), ('영국', '+44-78-7650-6895'),
    ('한국', '112'), ('한국', '119'), ('한국', '1330'),
]
for nm, num in NUMS:
    check('sos_num_' + num.strip('+').replace('-', '_'), num in SOS_BLK, '%s %s' % (nm, num))
for key in ('hospital', 'police', 'allergy', 'passport'):
    check('sos_card_' + key, "key:'%s'" % key in SOS_BLK, key)
check('sos_card_4', SOS_BLK.count("key:'") >= 4, '긴급 카드 4종 (%d)' % SOS_BLK.count("key:'"))
check('sos_card_langs', "th:'" in SOS_BLK and "ja:'" in SOS_BLK and "vi:'" in SOS_BLK
      and "zh:'" in SOS_BLK and "fil:'" in SOS_BLK and "en:'" in SOS_BLK, '현지어 문장 내장')
check('sos_card_bigshow', 'openBigShow(text, card.ko, lang, false)' in SOS_BLK, '큰 화면으로 띄운다')
check('sos_card_speak', 'speakText(text, lang, null, { duck:true })' in SOS_BLK, '읽어 주기')
check('mk_sos_cards', 'id="sosCards"' in SOS_MK, '카드 자리')
check('css_sos_red', '.sosnum.urgent{border-color:#dc2626' in CSS, '긴급 번호는 빨간 테두리')

# ======================================================================
# ④ 🖼️ 사진첩(Pictures/JuneBee) PNG 저장
# ======================================================================
print('\n[④ 사진첩 저장]')
check('kt_save_fn', 'fun savePngToGallery(dataUrl: String?, filename: String?): String' in kt,
      'savePngToGallery')
check('kt_media_store', 'MediaStore.Images.Media.EXTERNAL_CONTENT_URI' in kt, 'MediaStore')
check('kt_relative', 'Environment.DIRECTORY_PICTURES + "/JuneBee"' in kt, 'Pictures/JuneBee')
check('kt_pending', 'MediaStore.Images.Media.IS_PENDING' in kt and 'Build.VERSION_CODES.Q' in kt,
      'API 29+ 는 IS_PENDING')
check('kt_legacy', 'getExternalStoragePublicDirectory(Environment.DIRECTORY_PICTURES)' in kt
      and 'MediaScannerConnection.scanFile' in kt, 'API 24~28 은 폴더 + MediaScanner')
check('kt_png', 'Bitmap.CompressFormat.PNG' in kt, 'PNG 로 쓴다')
check('mani_legacy_perm', 'android.permission.WRITE_EXTERNAL_STORAGE' in mani and 'maxSdkVersion="28"' in mani,
      'API 28 이하만 저장 권한')
check('js_bridge_gallery', 'Native.savePngToGallery = jbGalleryReady ? jbSavePngToGallery : null;' in html,
      'AND.savePngToGallery 노출')
check('js_canvas', 'var V158_GALLERY_W = 800;' in GAL_BLK and 'createElement(\'canvas\')' in GAL_BLK,
      '800px 캔버스')
check('js_canvas_png', "cv.toDataURL('image/png')" in GAL_BLK, 'PNG 데이터 URL')
check('js_canvas_fields', 'data.total' in GAL_BLK and 'data.homeLine' in GAL_BLK and 'lines[i]' in GAL_BLK,
      '총액 · 원화 환산 · 품목')
check('js_canvas_download', 'a.download = name' in GAL_BLK, '웹은 <a download>')
check('js_menu_hook', 'v158GallerySave' in MENU_SAVE and "kind:'menu'" in MENU_SAVE,
      '메뉴 💾 이 내역 저장 → 사진첩')
check('js_receipt_hook', 'v158GallerySave' in RECEIPT_SAVE and "kind:'receipt'" in RECEIPT_SAVE,
      '영수증 💾 합산 저장 → 사진첩')
check('js_saved_toast', '사진첩(JuneBee)에 저장했어요' in html, '저장 안내 문구')

# ======================================================================
# ⑤ ✈️ 생존 회화 10선
# ======================================================================
print('\n[⑤ 생존 회화 10선]')
check('js_survival_list', 'var V158_SURVIVAL = [' in PHR_BLK, '기본 10문장 목록')
check('js_survival_10', PHR_BLK.count("{ t:'") == 10, '10문장 (%d)' % PHR_BLK.count("{ t:'"))
for word in ('택시 미터기 켜 주세요', '카드 결제 되나요?', '덜 맵게 해 주세요', '조금 깎아 주실 수 있나요?',
             '여기까지 얼마나 걸려요?', '물 좀 주세요'):
    check('js_phrase_' + word[:4], word in PHR_BLK, word)
check('js_seed_guard', "if(localStorage.getItem(V158_SEED_KEY) === '1') return 0;" in PHR_BLK,
      '한 번 넣은 뒤에는 다시 채우지 않는다')
check('js_seed_no_overwrite', 'if(!custom.length){' in PHR_BLK, '이미 저장한 말이 있으면 덮어쓰지 않는다')

# ======================================================================
# ⑥ 실행 검사 (quickjs)
# ======================================================================
print('\n[⑥ 실행 검사]')
HARNESS = r'''
var __els = {}, __calls = [], __toasts = [];
function noop(){}
function mkEl(id){
  var e = { id:id, innerHTML:'', textContent:'', hidden:false, className:'', style:{},
            addEventListener:noop, setAttribute:noop,
            appendChild:function(n){ this.innerHTML += String((n && n.textContent) || ''); },
            getAttribute:function(){ return ''; }, click:noop, parentNode:null };
  __els[id] = e; return e;
}
['topTaxiBtn','taxiModal','taxiChips','taxiApps','taxiHint','taxiCard','taxiDest','taxiSay1','taxiSay2',
 'taxiPic','taxiShotInput','sosModal','sosChips','sosNums','sosCards','sosCountryName','aiSosBtn',
 'transitSosBtn','sosCcCall'].forEach(mkEl);
function $(id){ return __els[id] || null; }
function ctxStub(){
  var o = { fillStyle:'', strokeStyle:'', lineWidth:0, font:'', textAlign:'' };
  ['fillRect','fillText','beginPath','moveTo','lineTo','stroke','measureText','clearRect'].forEach(function(k){ o[k] = noop; });
  return o;
}
var document = {
  body: { classList:{ add:noop, remove:noop }, appendChild:noop, removeChild:noop },
  createElement: function(tag){
    if(tag === 'canvas'){
      return { width:0, height:0, getContext:function(){ return ctxStub(); },
               toDataURL:function(){ return 'data:image/png;base64,AAAA'; } };
    }
    return { style:{}, setAttribute:noop, appendChild:noop, addEventListener:noop,
             click:function(){ __calls.push(['download']); }, parentNode:null };
  }
};
var AND = {
  isAppInstalled: function(p){ return p === 'com.grabtaxi.passenger' || p === 'com.ubercab'; },
  launchAppOrStore: function(p, d){ __calls.push(['launch', String(p), String(d || '')]); return 'app'; },
  openExternalUrl: function(u){ __calls.push(['web', String(u)]); return true; },
  savePngToGallery: function(u, n){ __calls.push(['savePngToGallery', String(u), String(n)]); return 'ok:content://media/1'; }
};
function setTimeout(fn, ms){ return 1; }
function toast(m){ __toasts.push(String(m)); }
var localStorage = { _d:{},
  getItem:function(k){ return (k in this._d) ? this._d[k] : null; },
  setItem:function(k,v){ this._d[k] = String(v); },
  removeItem:function(k){ delete this._d[k]; } };
function transitGeoRead(){ return localStorage._geo || ''; }
function transitDetectGeo(){ return localStorage._geo || ''; }
function setInterval(){ return 1; }
function clearInterval(){}
var window = { open:function(){ return true; } };
var location = { href:'' };
var tl = 'th';
function effectiveForeign(){ return 'th'; }
function langDisplayName(c){ return String(c || 'en'); }
function aiHasKey(){ return true; }
function aiLocked(){ return false; }
function aiConnectOpen(){}
function aiShowSettings(){}
function aiErrorText(e){ return String(e || ''); }
function resizePhoto(){ return { then:function(){ return this; }, catch:function(){ return this; } }; }
function aiB64Of(u){ return String(u || '').replace(/^data:[^,]*,/, ''); }
function aiPhotoResizeOpts(){ return { maxDim:800, quality:.72, maxChars:200000 }; }
function callAiProvider(){ return { then:function(){ return this; }, catch:function(){ return this; } }; }
function speakText(){ __calls.push(['speak']); }
function stopSpeak(){}
function openBigShow(f, h, l, live){ __calls.push(['big', String(f), String(h), String(l), !!live]); }
function aiOpenMap(q, z){ __calls.push(['map', String(q), Number(z)]); return true; }
function v157MuteSpeech(){}
function v157NowGen(){ return 0; }
function v157SpeakAllowed(){ return true; }
var AI_ASK_MAX_TOKENS = 360;
function renderPhrases(){ __calls.push(['renderPhrases']); }
var r = {}; function t(k, v){ r[k] = v; }
'''

JS = '\n'.join([HARNESS, TAXI_BLK, SOS_BLK, GAL_BLK, PHR_BLK, r'''
/* ---- 나라 코드 정리 ---- */
t('norm_th', taxiNormalizeCc('TH'));
t('norm_fr', taxiNormalizeCc('FR'));
t('norm_gb', taxiNormalizeCc('GB'));
t('norm_zz', taxiNormalizeCc('ZZ'));

/* ---- GPS 나라가 맨 앞 규칙: 지금 나라는 칩에 📍, 자동 선택 ---- */
localStorage._geo = 'TH';
taxiSetCountry('TH', false);
taxiPaint();
t('chips_html', __els.taxiChips.innerHTML);
t('chips_on', (__els.taxiChips.innerHTML.match(/taxichip on/g) || []).length);
t('chips_here', (__els.taxiChips.innerHTML.match(/tchere/g) || []).length);

/* ---- 앱 목록: 깔린 앱은 ✅ 설치됨, 안 깔린 앱은 ⬇ 설치 ---- */
var appsTh = taxiAppsHTML();
t('apps_th', appsTh);
t('apps_installed', (appsTh.match(/✅ 설치됨/g) || []).length);
t('apps_not', (appsTh.match(/⬇ 설치/g) || []).length);

/* ---- 나라를 손으로 고르면 그 나라 앱으로 바뀐다 ---- */
taxiSetCountry('KR', true);
var appsKr = taxiAppsHTML();
t('kr_kakao', appsKr.indexOf('카카오 T') >= 0);
t('kr_on', __els.taxiChips.innerHTML.indexOf('data-cc="KR"') >= 0);

/* ---- 앱 실행 / 없으면 웹 ---- */
__calls = [];
t('launch_ret', taxiLaunch('ee.mtakso.client', '', 'https://bolt.eu'));
taxiLaunch('', '', 'https://bolt.eu');
t('launch_calls', JSON.stringify(__calls));

/* ---- [TAXI: …] 파싱 ---- */
var p1 = taxiParse('[TAXI: ABC Hotel | 123 Sukhumvit Rd, Bangkok | ไปที่นี่: 123 Sukhumvit Rd | เท่าไหร่ครับ');
t('parse_null', taxiParse('그냥 설명입니다'));
var p2 = taxiParse('[TAXI: ABC Hotel | 123 Sukhumvit Rd | ไปที่นี่: 123 Sukhumvit Rd | เท่าไหร่ครับ]');
t('p2_place', p2 && p2.place);
t('p2_addr', p2 && p2.addr);
t('p2_say1', p2 && p2.say1);
t('p2_say2', p2 && p2.say2);
t('parse_empty', taxiParse('[TAXI: | | | ]'));

/* ---- 카드 → 큰 화면 · 읽어 주기 · 지도 ---- */
taxiLast = p2;
t('card_paint', taxiPaintCard());
t('card_hidden', __els.taxiCard.hidden);
t('card_dest', __els.taxiDest.textContent);
t('card_say1', __els.taxiSay1.innerHTML.indexOf('ไปที่นี่') >= 0);
__calls = [];
t('big_ret', taxiBigShow());
t('speak_ret', taxiSpeech());
t('map_ret', taxiMap());
t('card_calls', JSON.stringify(__calls));

/* ---- 긴급·대사관 ---- */
t('call_center', SOS_CALL_CENTER);
sosSetCountry('TH');
t('sos_th', __els.sosNums.innerHTML);
sosSetCountry('EU');
t('sos_eu', __els.sosNums.innerHTML);
sosSetCountry('KR');
t('sos_kr', __els.sosNums.innerHTML);
sosSetCountry('TH');
t('sos_cards_html', __els.sosCards.innerHTML);
t('sos_lang_th', sosCardLang());
t('sos_txt_hosp', sosCardText(SOS_CARDS[0], sosCardLang()));
t('sos_txt_en', sosCardText(SOS_CARDS[2], 'en'));
__calls = [];
t('sos_call_ret', sosCall('+66-81-914-5803'));
t('sos_call_url', location.href);
t('sos_show', sosShowCard('hospital'));
t('sos_calls', JSON.stringify(__calls));

/* ---- 사진첩 저장 ---- */
__calls = [];
var galRet = v158GallerySave({ kind:'receipt', title:'🧾 영수증', date:'2026-12-16',
  lines:[{ name:'망고 스무디', price:'฿80' }], total:'฿80', homeLine:'내 통화 3,200원' });
t('gal_ret', galRet);
t('gal_calls', JSON.stringify(__calls));
t('gal_name', v158GalleryName({ kind:'receipt', stamp:'20261216-0510' }));
var galNoBridge = (function(){ var keep = AND.savePngToGallery; delete AND.savePngToGallery;
  var r2 = v158GallerySave({ kind:'menu', lines:[], total:'฿0' }); AND.savePngToGallery = keep; return r2; })();
t('gal_web', galNoBridge);

/* ---- 생존 회화 10선 ---- */
localStorage._d = {};
t('seed_first', v158SeedPhrases());
var seeded = JSON.parse(localStorage.getItem('custom_phrases_v1') || '[]');
t('seed_len', seeded.length);
t('seed_first_text', seeded.length ? seeded[0].t : '');
t('seed_again', v158SeedPhrases());
t('seed_keep_len', JSON.parse(localStorage.getItem('custom_phrases_v1') || '[]').length);

localStorage._d = {};
localStorage.setItem('custom_phrases_v1', JSON.stringify([{ t:'내가 쓴 말', c:'food' }]));
t('seed_has_custom', v158SeedPhrases());
t('seed_kept', JSON.parse(localStorage.getItem('custom_phrases_v1') || '[]')[0].t);

localStorage._d = {};
localStorage.setItem('v158_phrases_seeded', '1');
t('seed_flag', v158SeedPhrases());
t('seed_flag_empty', localStorage.getItem('custom_phrases_v1'));

JSON.stringify(r);
'''])
res = json.loads(quickjs.Context().eval(JS))

check('run_norm', res['norm_th'] == 'TH' and res['norm_fr'] == 'EU' and res['norm_gb'] == 'EU'
      and res['norm_zz'] == '', 'TH · FR/EU · GB/EU · 모르는 코드는 빈 값')
check('run_chips', res['chips_on'] == 1 and res['chips_here'] == 1 and 'data-cc="JP"' in res['chips_html'],
      '칩 10개 · 지금 나라 하나만 .on + 📍')
check('run_apps_th', res['apps_installed'] == 2 and res['apps_not'] == 1 and 'Grab' in res['apps_th'],
      '태국: 깔린 앱 2(✅) · 안 깔린 앱 1(⬇)')
check('run_apps_kr', res['kr_kakao'] is True and res['kr_on'] is True, '한국 칩 → 카카오 T')
launch_calls = json.loads(res['launch_calls'])
check('run_launch', res['launch_ret'] is True
      and launch_calls[0][:2] == ['launch', 'ee.mtakso.client']
      and launch_calls[1][:2] == ['web', 'https://bolt.eu'],
      '깔린 앱은 실행 · 앱이 없으면 공식 웹 (%r)' % (launch_calls,))
check('run_parse', res['parse_null'] is None and res['parse_empty'] is None,
      '형식이 없거나 빈 답은 버린다')
check('run_parse2', res['p2_place'] == 'ABC Hotel' and res['p2_addr'] == '123 Sukhumvit Rd'
      and res['p2_say1'].startswith('ไปที่นี่') and 'เท่าไหร่' in res['p2_say2'],
      '목적지 · 주소 · 현지어 두 문장')
check('run_card', res['card_paint'] is True and res['card_hidden'] is False
      and 'ABC Hotel' in res['card_dest'] and res['card_say1'] is True,
      '카드에 목적지 + 현지어 문장')
calls = json.loads(res['card_calls'])
kinds = [c[0] for c in calls]
check('run_big_speak_map', kinds == ['big', 'speak', 'map'], '큰 화면 → 읽기 → 지도 (%r)' % kinds)
check('run_map_arg', calls[2][1] == '123 Sukhumvit Rd' and calls[2][2] == 1500,
      '지도는 주소로 · z 1500 (택시 창 위)')
check('run_sos_center', res['call_center'] == '+82-2-3210-0404', '+82-2-3210-0404')
check('run_sos_th', '+66-2-481-6000' in res['sos_th'] and '+66-81-914-5803' in res['sos_th']
      and '191' in res['sos_th'] and '1155' in res['sos_th'] and '1669' in res['sos_th'],
      '태국 대표·긴급·경찰·관광경찰·구급')
check('run_sos_eu', '+33-1-4753-0101' in res['sos_eu'] and '+44-20-7227-5500' in res['sos_eu']
      and '+33-6-8028-5396' in res['sos_eu'] and '+44-78-7650-6895' in res['sos_eu'],
      '유럽 = 프랑스 + 영국 대사관')
check('run_sos_kr', '112' in res['sos_kr'] and '119' in res['sos_kr'] and '1330' in res['sos_kr'],
      '한국 경찰·구급·관광안내')
check('run_sos_cards', res['sos_cards_html'].count('soscard') == 4, '긴급 카드 4개')
check('run_sos_lang', res['sos_lang_th'] == 'th' and 'โรงพยาบาล' in res['sos_txt_hosp']
      and 'allergic' in res['sos_txt_en'], '지금 외국어(태국어)로 카드 문장')
sos_calls = json.loads(res['sos_calls'])
check('run_sos_call', res['sos_call_ret'] is True and sos_calls
      and sos_calls[0][0] == 'web' and sos_calls[0][1] == 'tel:+66819145803',
      '번호를 누르면 tel: 로 전화 (%r)' % (sos_calls[:1],))
check('run_sos_show', res['sos_show'] is True
      and sos_calls[1][0] == 'big' and sos_calls[2][0] == 'speak',
      '긴급 카드 → 큰 화면 + 읽어 주기')
gal_calls = json.loads(res['gal_calls'])
check('run_gallery', res['gal_ret'] is True and gal_calls
      and gal_calls[0][0] == 'savePngToGallery', '사진첩 저장을 부른다 (%r)' % (gal_calls[:1],))
check('run_gallery_name', res['gal_name'] == 'JuneBee-receipt-202612160510.png', res['gal_name'])
check('run_gallery_web', res['gal_web'] is True, '앱 다리가 없으면 내려받기')
check('run_seed', res['seed_first'] == 10 and res['seed_len'] == 10
      and res['seed_first_text'] == '택시 미터기 켜 주세요', '빈 저장소 → 10문장')
check('run_seed_once', res['seed_again'] == 0 and res['seed_keep_len'] == 10, '두 번째부터는 그대로')
check('run_seed_keep', res['seed_has_custom'] == 0 and res['seed_kept'] == '내가 쓴 말',
      '이미 저장한 말은 덮어쓰지 않는다')
check('run_seed_flag', res['seed_flag'] == 0 and res['seed_flag_empty'] in (None, ''),
      '전체 삭제 뒤에는 다시 채우지 않는다')

# ======================================================================
# ⑦ 버전 · 문법 · 같은 파일
# ======================================================================
print('\n[⑦ 버전 · 문법]')
check('ver_code', 'versionCode = 184' in gradle, 'versionCode 158')
check('ver_name', 'versionName = "1.8.4"' in gradle, 'versionName 1.5.8')
check('ver_footer', 'June bee Version 1.8.4' in html, '하단 June bee Version 1.8.4')
same = (os.path.exists(ASSETS)
        and open(ASSETS, 'rb').read() == open(path, 'rb').read())
check('same_asset', same, 'index.html == assets/index.html')

scripts = re.findall(r'<script>(.*?)</script>', html, re.S)
ok_js, bad = True, ''
for s in scripts:
    if not s.strip():
        continue
    try:
        esprima.parseScript(s)
    except Exception as e:
        ok_js = False
        bad = str(e)[:90]
        break
check('esprima', ok_js, bad or '%d개 script 문법 통과' % len(scripts))

print()
if fails:
    print('실패 %d / %d — %s' % (len(fails), checks[0], ', '.join(fails)))
    sys.exit(1)
print('모두 통과 (%d개)' % checks[0])
