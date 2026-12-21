# -*- coding: utf-8 -*-
"""v176 검사 — 🛂 입국심사 인앱 브라우저 + 자동 저장 · 🎫🏨 입력칸 접기 · 📋 숙소 복사 통합 · 🎨 여행비서 카드

준 요청(2026-12-16)
 ① "입국심사 사이트를 앱 안에서 열리게 하고, QR·화면은 자동 저장"
    · 앱(APK)에서는 window.open 대신 앱 안 전용 WebView — AND.openEntryWebView(url, 제목)
    · 상단 줄 = 제목 · 📸 이 화면 바로 저장 · ✕ 닫기 / DownloadListener · blob:/data: 가로채기
    · 앱이 넘긴 파일을 window.jb176EntryFileSaved(dataUrl, 파일명) 로 입국심사 서류 칸에 자동 저장
    · 웹 브라우저에는 다리가 없으니 그대로 window.open + 안내(#v176EntryAppTip)
 ② "항공권 · 숙소 입력칸은 화살표로 접었다 펴게"
    · 평소 = 사진 찍기/불러오기 + ▾ 직접 입력 / 수정 만 보이고 입력칸은 hidden
    · ▾ 를 누르면 펼침 · 사진을 올리거나 이미 저장된 항공권·숙소가 있으면 자동 펼침
 ③ "아래 중복 내 숙소 정보 · 복사 카드는 없애고 숙소 등록 안에 복사 버튼"
    · #vaultCardStayInfo 삭제 · #v176HotelCopyRow = 호텔명 · 영문주소 · 전화 · 전체 복사
 ④ 여행비서 첫 화면 = 🍽️ 메뉴판 사진찍기 · 💸 바가지 판독기가 맨 위, 입국심사 줄은 그 아래
    · ✈️ 공항 혼잡도 버튼 글자 앞 비행기 아이콘
    · 버튼을 라운드 카드(radius 16) · 둥근 컬러 아이콘 배지 · 그림자로 (라이트/다크 모두)

  python3 tests/v176_inapp_entry_stay_fold.py [index.html 경로]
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
GRADLE = open(os.path.join(ROOT, 'android', 'app', 'build.gradle.kts'), encoding='utf-8').read()
KT = open(os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon',
                       'translatorvoice', 'MainActivity.kt'), encoding='utf-8').read()

fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-36s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-36s %s' % (name, detail))


def block(a, b, src=None, start=0):
    src = html if src is None else src
    i = src.find(a, start)
    if i < 0:
        return ''
    j = src.find(b, i)
    if j < 0:
        return ''
    return src[i:j + len(b)]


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


ENTRY_MK = block('<div id="entryModal"', '<!-- ==== /v174 🛂 입국심사 ==== -->')
STAY_MK = block('<div id="stayModal"', '<!-- ==== /v174 🏨 숙소 · 항공권 ==== -->')
AI_MK = block('<div class="promodal" id="aiModal"', '<!-- ==== v136 📋 주문표')
TICKET_MK = block('<div class="p168card" id="vaultCardTicket">', '<div class="p168card" id="vaultCardHotel">', STAY_MK)
HOTEL_MK = block('<div class="p168card" id="vaultCardHotel">', 'id="vaultToday"', STAY_MK)
AIR_MK = block('<button type="button" class="aigridbtn v180air" id="hubAirportBtn"', '</button>')
CSS = block('/* ==== v176 🎨 여행비서 버튼 카드 디자인', '/* ==== /v176 css ==== */')

CORE = '/* ==== v176 🛂 입국심사 인앱 브라우저'
JS_START = html.rfind(CORE)
JS_END_MARK = '/* ==== /v176 🛂 입국심사 인앱 브라우저 · 🎫🏨 입력칸 접기 · 📋 복사 통합 · 🎨 여행비서 카드 ==== */'
JS_END = html.find(JS_END_MARK, JS_START)
V176_BLOCK = html[JS_START:JS_END + len(JS_END_MARK)] if JS_START >= 0 and JS_END > JS_START else ''

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
DICT_PART = block('var V160_T = {', '  };\n  var V160_LANGS', html, html.find('var V160_T = {'))
NEW_KEYS = ['v176TicketFold', 'v176EntryAppTip', 'v176CopyName', 'v176CopyAddr', 'v176CopyPhone',
            'v176CopyAll', 'v176CopyEmpty', 'v176CopyDone', 'v176CopyFail', 'v176EntrySaved',
            'v176EntrySavedFail', 'v176EntryTitle']


def langs_of(key):
    m = re.search(r'\n    %s:\{([^\n]*)\}' % key, DICT_PART)
    if not m:
        return {}
    out = {}
    for L in LANGS:
        mm = re.search(r'(?:^|, )%s:(.*?)(?=, (?:%s):|$)' % (L, '|'.join(LANGS)), m.group(1))
        out[L] = mm.group(1).strip().strip("'") if mm else ''
    return out


print('v176 검사 —', path)

# ======================================================================
# ① 입국심사 — 인앱 브라우저 · 자동 저장
# ======================================================================
print('\n[① 🛂 입국심사 인앱 브라우저 · 자동 저장]')
check('kt_iface', '@JavascriptInterface\n        fun openEntryWebView(url: String?, title: String?): Boolean' in KT,
      'openEntryWebView(url, title) 다리')
check('kt_returns', 'ui.post { showEntryWebView(u, t) }' in KT and 'private fun showEntryWebView(url: String, title: String)' in KT,
      '앱 안에서 열고 다이얼로그')
check('kt_http_only', 'if (!u.startsWith("http://") && !u.startsWith("https://")) return false' in KT,
      'http(s) 만 앱 안에서')
check('kt_settings', all(x in KT for x in ['st.javaScriptEnabled = true', 'st.domStorageEnabled = true',
                                          'CookieManager.getInstance().setAcceptCookie(true)',
                                          'setAcceptThirdPartyCookies']),
      '로그인·캡차용 WebView 설정 (JS · DOM storage · 쿠키)')
check('kt_bar_save', '📸 이 화면 바로 저장' in KT, '상단 📸 이 화면 바로 저장')
check('kt_bar_close', '✕ 닫기' in KT and 'closeBtn' in KT, '상단 ✕ 닫기')
check('kt_title', 'text = if (title.isNotEmpty()) "🛂 $title" else "🛂 전자입국신고"' in KT, 'v178: 툴바 제목')
check('kt_capture', 'wv.draw(Canvas(bmp))' in KT and 'Bitmap.CompressFormat.JPEG' in KT
      and 'entryCaptureScreen' in KT, '현재 화면을 그려 JPEG 으로')
check('kt_download_listener', 'wv.setDownloadListener(' in KT and 'DownloadListener {' in KT, 'DownloadListener')
check('kt_blob', 'u.startsWith("blob:")' in KT and 'readAsDataURL' in KT, 'blob: → data URL')
check('kt_data', 'u.startsWith("data:")' in KT, 'data: 그대로')
check('kt_http_dl', 'HttpURLConnection' in block('private fun entryHandleDownload', 'private fun entryFileName', KT)
      and 'getCookie' in block('private fun entryHandleDownload', 'private fun entryFileName', KT),
      'http(s) 내려받기 (쿠키 포함)')
check('kt_callback', '"window.jb176EntryFileSaved&&window.jb176EntryFileSaved("' in KT, 'JS 콜백 jb176EntryFileSaved')
check('kt_size_cap', 'MAX_ENTRY_FILE_BYTES = 12 * 1024 * 1024' in KT, '너무 큰 파일은 넘기지 않음')
check('kt_file_pick', 'REQ_ENTRY_PICK' in KT and 'onShowFileChooser' in KT, '사이트 파일 선택(여권 사진)')
check('kt_cleanup', 'closeEntryWebView()' in KT and 'dlg?.dismiss()' in KT and 'entryWebView?.destroy()' in KT,
      '닫기·종료 정리')
check('entry_tip_mk', 'id="v176EntryAppTip" hidden' in ENTRY_MK and '📱' in block('id="v176EntryAppTip"', '</p>', ENTRY_MK),
      '웹/앱 안내 문구')
check('bridge_wrap', "var jbEntryWebReady = !!(B && typeof B.openEntryWebView === 'function')" in html
      and 'Native.openEntryWebView = jbEntryWebReady ? jbOpenEntryWebView : null;' in html,
      'window.AND(AndroidNative).openEntryWebView')
check('open_link_inapp_first', 'v176OpenInApp(cur.url, cur.name, cur.form)' in func_src(html, 'entryOpenLink')
      and func_src(html, 'entryOpenLink').find('v176OpenInApp') < func_src(html, 'entryOpenLink').find('v163Open'),
      'entryOpenLink → 앱 안 WebView 먼저, 웹은 그대로')
check('js_entry_saved', 'window.jb176EntryFileSaved = v176EntryFileSaved' in V176_BLOCK, 'JS 콜백 노출')

# ======================================================================
# ② 🎫 항공권 · 🏨 숙소 입력칸 접기
# ======================================================================
print('\n[② 🎫🏨 입력칸 접기/펼치기]')
tt = TICKET_MK.find('id="vaultEticketCamBtn"')
tp = TICKET_MK.find('id="vaultEticketPickBtn"')
tf = TICKET_MK.find('id="v176TicketFold"')
tform = TICKET_MK.find('id="v176TicketForm"')
check('ticket_fold_btn', 'id="v176TicketFold"' in TICKET_MK and 'aria-expanded="false"' in block('id="v176TicketFold"', '</button>', TICKET_MK)
      and 'aria-controls="v176TicketForm"' in block('id="v176TicketFold"', '</button>', TICKET_MK), '▾ 직접 입력 / 수정 토글')
check('ticket_fold_arrow', 'class="v176foldArrow" aria-hidden="true">▾<' in TICKET_MK
      and '직접 입력 / 수정' in TICKET_MK, '▾ 화살표 + 문구')
check('ticket_fold_order', 0 <= tt < tp < tf < tform, '찍기 → 불러오기 → ▾ → 입력칸')
check('ticket_form_hidden', '<div id="v176TicketForm" class="v176foldbody" hidden>' in TICKET_MK, '입력칸은 접힌 채 시작')
check('ticket_form_fields', all(('id="%s"' % x) in block('id="v176TicketForm"', 'id="vaultEticketViewBtn"', TICKET_MK)
      for x in ['v173TicketNo', 'v173TicketDate', 'v173TicketFrom', 'v173TicketTo', 'v173TicketSaveBtn']),
      '편명·날짜·출발·도착·저장은 접힌 칸 안')
check('ticket_auto_photo', "v176FoldOpen('ticket')" in func_src(html, 'v173bTicketFromFile'),
      '사진을 올리면 자동으로 펼침')
h_tabs = HOTEL_MK.find('id="vaultDayTabs"')
h_copy = HOTEL_MK.find('id="v176HotelCopyRow"')
h_photo = HOTEL_MK.find('id="vaultDayPhotoBtn"')
h_fold = HOTEL_MK.find('id="v176HotelFold"')
h_form = HOTEL_MK.find('id="v176HotelForm"')
check('hotel_fold_btn', 'id="v176HotelFold"' in HOTEL_MK and 'aria-controls="v176HotelForm"' in HOTEL_MK, '숙소 ▾ 토글')
check('hotel_fold_order', 0 <= h_tabs < h_copy < h_photo < h_fold < h_form, '탭 → 📋복사 → 사진 → ▾ → 입력칸')
check('hotel_form_hidden', '<div id="v176HotelForm" class="v176foldbody" hidden>' in HOTEL_MK, '입력칸은 접힌 채 시작')
check('hotel_form_fields', all(('id="%s"' % x) in block('id="v176HotelForm"', 'id="vaultHotels"', HOTEL_MK)
      for x in ['vaultHDay', 'vaultHDate', 'vaultHName', 'vaultHAddr', 'vaultHPhone', 'vaultHPrice', 'vaultHotelAddBtn']),
      '일차·날짜·이름·주소·전화·가격·저장은 접힌 칸 안')
check('hotel_auto_photo', "v176FoldOpen('hotel')" in func_src(html, 'v171DayPhotoFile'),
      '사진 등록 → 자동 펼침')
check('hotel_auto_voucher', func_src(html, 'v169Wire').count("v176FoldOpen('hotel')") >= 1
      or "if(kind === 'voucher')" in html, '바우처 사진 → 자동 펼침')
check('auto_saved_open', 'v176StayPaint()' in func_src(html, 'v174StayOpen'), '이미 저장된 항공권·숙소면 열 때 펼침')
check('css_fold', '.v176fold{' in CSS and '.v176fold.on .v176foldArrow{transform:rotate(180deg)}' in CSS
      and '.v176foldbody[hidden]{display:none}' in CSS, '접기 css · ▼ 회전')

# ======================================================================
# ③ 📋 복사 통합 · 중복 카드 삭제
# ======================================================================
print('\n[③ 📋 숙소 복사 통합]')
check('dup_card_gone', 'id="vaultCardStayInfo"' not in STAY_MK and 'id="lodgName"' not in STAY_MK
      and 'id="entrySaveBtn"' not in STAY_MK, '내 숙소 정보 · 복사 카드 삭제')
check('copy_row_in_card', 'id="v176HotelCopyRow"' in HOTEL_MK, '복사 버튼은 숙소 등록 칸 안')
check('copy_labels', all(x in HOTEL_MK for x in ['📋 호텔명', '📋 주소', '📋 전화', '📋 전체']),
      'v178: 호텔명 · 주소 · 전화 · 전체 (한 줄에 네 개)')
check('copy_order', 0 <= h_copy < HOTEL_MK.find('id="vaultDayPhotoBtn"'), '사진 등록 위 = 복사 줄')
check('css_copy', 'grid-template-columns:repeat(4, minmax(0, 1fr))' in CSS
      and '.v176copyall{grid-column:auto' in CSS and 'white-space:nowrap' in CSS,
      'v178: 복사 버튼 네 개가 한 줄')
check('js_copy', 'function v176CopyHotel(' in V176_BLOCK and "parts.join('\\n')" in V176_BLOCK,
      '전체 복사 = 호텔명·주소·전화 줄바꿈')
check('js_copy_wired', all(("on('%s'" % x) in V176_BLOCK for x in
      ['v176CopyName', 'v176CopyAddr', 'v176CopyPhone', 'v176CopyAll']), '네 버튼 연결')
check('keep_lodging_save', "if(!v168El('lodgName')) return v168LodgingGet();" in func_src(html, 'entrySaveForm'),
      '입력 칸이 없으면 숙소 저장값을 덮어쓰지 않음')

# ======================================================================
# ④ 순서 · ✈️ · 카드 디자인
# ======================================================================
print('\n[④ 순서 · ✈️ · 카드 디자인]')
check('order_menu_first', 0 <= AI_MK.find('id="aiMenuOrderBtn"') < AI_MK.find('id="aiTripRowV174"'),
      '🍽️ 메뉴판이 입국심사 줄보다 위')
check('order_ripoff_top', 0 <= AI_MK.find('id="aiRipoffBtn"') < AI_MK.find('id="aiTripRowV174"'),
      '💸 바가지 판독기가 입국심사 줄보다 위')
check('order_btns_then_row2', AI_MK.find('id="aiTripBtns"') < AI_MK.find('id="aiTripRow2"')
      and AI_MK.find('id="aiTripRow2"') < AI_MK.find('id="aiTripRowV174"'), '메뉴판 → 바가지 → 입국심사 줄')
check('air_plane', '🛫' in AIR_MK and AIR_MK.find('🛫') < AIR_MK.find('hubline1'), '🛫 가 공항 텍스트 앞')
check('air_plane_badge', 'class="aigicon"' in AIR_MK, '비행기 아이콘 배지 (v180: 큰 칸)')
check('air_lines_keep', 'class="hubline1">공항<' in AIR_MK and 'class="hubline2">혼잡도<' in AIR_MK,
      '공항/혼잡도 두 줄 유지 (사전 배선 유지)')
check('css_card_radius', 'border-radius:16px' in block('#aiTripBtns button,', '}', CSS), '라운드 카드 radius 16')
check('css_badge', '#aiMainBox .v176ico{' in CSS and 'border-radius:999px' in block('#aiMainBox .v176ico{', '}', CSS),
      '둥근 컬러 아이콘 배지')
check('css_shadow', 'box-shadow:0 2px 9px rgba(15,23,42,.06)' in CSS, '은은한 그림자')
check('css_tint', all(('--v176badge:rgba(%s' % c) in CSS for c in ['22,163,74', '124,58,237', '8,145,178', '217,119,6',
                                                                   '79,70,229', '37,99,235', '202,138,4']),
      '버튼마다 파스텔 틴트 · 배지 색')
check('css_dark', 'html[data-theme="dark"] #aiTripBtns button' in CSS
      and 'html[data-theme="dark"] #aiTripRowV174 .v174btn' in CSS, '다크 모드 조정')
check('deco_fn', 'function v176Deco(' in V176_BLOCK and "querySelector('.p168lab')" in V176_BLOCK,
      '글자 앞 이모지를 배지로 옮긴다 (다국어 뒤 다시 그림)')
check('deco_repaint', "'v176ApplyLang'" in block('var repaint = [', '];', html), '언어 바꿀 때 배지 다시 그림')

# ======================================================================
# ⑤ 7개 국어 · 공지 · 버전
# ======================================================================
print('\n[⑤ i18n · 공지 · 버전 · 파일]')
for k in NEW_KEYS:
    d = langs_of(k)
    ok = all(d.get(L) for L in LANGS) and len(set(d.values())) >= 6
    check('i18n_' + k, ok, d.get('ko', '')[:34])
check('i18n_fold_ko', langs_of('v176TicketFold').get('ko') == '직접 입력 / 수정', langs_of('v176TicketFold').get('ko'))
check('i18n_copy_ko', langs_of('v176CopyName').get('ko') == '📋 호텔명'
      and langs_of('v176CopyAddr').get('ko') == '📋 주소'
      and langs_of('v176CopyPhone').get('ko') == '📋 전화'
      and langs_of('v176CopyAll').get('ko') == '📋 전체', 'v178: 짧은 복사 문구')
check('applier', all(("txt('%s', '%s')" % (k, k)) in html for k in
      ['v176EntryAppTip', 'v176CopyName', 'v176CopyAddr', 'v176CopyPhone', 'v176CopyAll'])
      and "txt('v176TicketFoldTx', 'v176TicketFold')" in html and "txt('v176HotelFoldTx', 'v176TicketFold')" in html,
      'v160ApplyExtraUi 에 v176 문구 배선')
check('notice_v176', html.count('June bee v176') == 7, '공지 v176 카드 7개 국어 (%d)' % html.count('June bee v176'))
NB = block('noticeBody:{', "'},", html)
check('notice_text', NB.count('입국심사') >= 1 and NB.count('바가지') >= 1, '공지에 인앱 입국심사 · 바가지 순서')
check('ver_code', 'versionCode = 184' in GRADLE and 'versionCode = 176' not in GRADLE, 'versionCode 176')
check('ver_name', 'versionName = "1.8.4"' in GRADLE, 'versionName 1.7.6')
check('ver_footer', 'June bee Version 1.8.4' in html and 'June bee Version 1.7.6' not in html, '하단 1.7.6')
check('ver_marker', "version: '1.7.7'" in html, 'window.jb172 version 1.7.6')
check('assets_same', os.path.exists(ASSETS) and open(ASSETS, 'rb').read() == open(path, 'rb').read(),
      'index.html == assets/index.html')
scripts = re.findall(r'<script(?:\s[^>]*)?>(.*?)</script>', html, re.S)
ok_js, bad = True, ''
for s in scripts:
    if not s.strip():
        continue
    try:
        esprima.parseScript(s)
    except Exception as ex:                       # noqa: BLE001
        ok_js = False
        bad = str(ex)
        break
check('esprima', ok_js, bad or '%d개 script 문법 통과' % len(scripts))

# ======================================================================
# ⑥ 실행 검사 (quickjs)
# ======================================================================
print('\n[⑥ 실행 검사 (quickjs)]')
HARNESS = r'''
var __ls = {}, __els = {}, __toasts = [], __adds = [], __copied = [], __appCalls = [];
var __inApp = false, __ticket = null, __hotels = {}, __meta = null;
function mkEl(id){
  var e = { id:id, textContent:'', innerHTML:'', value:'', hidden:false, title:'', style:{}, _l:{}, _c:{}, attrs:{},
    classList:{ add:function(c){ e._c[c]=1; }, remove:function(c){ delete e._c[c]; }, contains:function(c){ return !!e._c[c]; } },
    addEventListener:function(t,f){ e._l[t]=f; },
    setAttribute:function(k,v){ e.attrs[k]=String(v); }, getAttribute:function(k){ return e.attrs[k] == null ? null : e.attrs[k]; },
    querySelector:function(sel){
      if(sel === '.p168lab' && e._lab) return e._lab;
      return null;
    } };
  __els[id] = e; return e;
}
var document = { getElementById:function(id){ return __els[id] || null; } };
var window = {};
function setTimeout(fn, ms){ return 0; }
function v160T(k, d){
  var m = { v176CopyEmpty:'📋 복사할 숙소 정보가 없어요 · 먼저 숙소를 등록해 주세요',
            v176CopyDone:'📋 복사했어요', v176CopyFail:'📋 복사하지 못했어요',
            v176EntrySaved:'🛂 입국심사 서류에 저장했어요', v176EntrySavedFail:'🛂 파일을 가져오지 못했어요',
            v171EntryDocTitle:'입국심사 서류', v176EntryTitle:'입국심사', v176TicketFold:'직접 입력 / 수정' };
  return (m[k] != null) ? m[k] : ((d == null) ? k : d);
}
function v169Toast(m){ __toasts.push(String(m)); return true; }
function toast(m){ __toasts.push(String(m)); return true; }
function copyToClipboard(v){ __copied.push(String(v)); return true; }
function v171EntryAdd(dataUrl, name, mime){
  var id = 'd' + (__adds.length + 1);
  __adds.push({ dataUrl:dataUrl, name:name, mime:mime, id:id });
  __meta = { entryDocs:[ { id:id, title:'', note:'', name:name, mime:mime } ] };
  return id;
}
function v171EntryList(){ return (__meta && __meta.entryDocs) ? __meta.entryDocs : []; }
function v171EntrySaveList(l){ __meta = { entryDocs:l }; return l; }
function v171PaintEntryDocs(){ return true; }
function v173bTicketGet(){ return __ticket || {}; }
function v171HotelOfDay(day){ return __hotels[String(Number(day))] || null; }
function v169TodayHotel(){ return null; }
function v168LodgingGet(){ return {}; }
function v169ApplyToday(){ return null; }
function entryCountryFind(cc){ return { cc:'TH', name:'태국', form:'TDAC', url:'https://tdac.immigration.go.th/' }; }
var entryCc = 'TH';
var AND = null;
var __tick = { flight:'TG657', date:'2027-03-10', from:'ICN', to:'BKK' };
['v176TicketForm','v176TicketFold','v176HotelForm','v176HotelFold','v176EntryAppTip',
 'v176CopyName','v176CopyAddr','v176CopyPhone','v176CopyAll',
 'aiMenuOrderBtn','aiReceiptBtn','aiLedgerBtn','aiRipoffBtn','hubViewerBtn','hubEntryBtn','hubStayBtn',
 'hubLastTrainBtn','hubPlacesBtn','hubVaultBtn','hubWeatherBtn','hubTipBtn','hubChatBtn','aiSosBtn',
 'v173TicketNo','v173TicketDate','v173TicketFrom','v173TicketTo','vaultHDay','vaultHName','vaultHAddr','vaultHPhone'
].forEach(function(id){ mkEl(id); });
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

BODY = r'''
var r = {};
function t(k, v){ r[k] = v; }

/* 1) 앱 다리가 없으면(웹) 앱 안 WebView 를 쓰지 않는다 */
t('can_inapp_web', jb176.canInApp());
t('open_web', jb176.openInApp('https://tdac.immigration.go.th/', '태국', 'TDAC'));
t('tip_hidden_web', __els.v176EntryAppTip.hidden === true);

/* 2) 앱 다리가 있으면 앱 안 WebView + 제목 · 안내 보임 */
AND = { openEntryWebView:function(u, t2){ __appCalls.push([u, t2]); return true; } };
t('can_inapp_app', jb176.canInApp());
t('open_app', jb176.openInApp('https://tdac.immigration.go.th/', '태국', 'TDAC'));
t('open_app_args', __appCalls.length ? __appCalls[__appCalls.length-1].join('|') : '');
t('tip_shown_app', jb176.entryTipPaint());
t('tip_hidden_attr', __els.v176EntryAppTip.hidden);
t('open_bad_url', jb176.openInApp('javascript:alert(1)', 'x', 'y'));

/* 3) 앱이 넘긴 QR/화면 → 입국심사 서류 칸 자동 저장 (파일명 기반 제목) */
var okFile = window.jb176EntryFileSaved('data:image/png;base64,AAA', 'TDAC_QR_2027.png');
t('file_saved', okFile);
t('file_added', __adds.length);
t('file_mime', __adds.length ? __adds[0].mime : '');
t('file_title', __meta.entryDocs[0].title);
t('file_note', __meta.entryDocs[0].note);
t('file_toast', __toasts[__toasts.length-1]);
t('file_empty', jb176.entryFileSaved('', 'x.png'));
t('file_empty_toast', __toasts[__toasts.length-1]);
t('last_saved', jb176.lastSaved());

/* 4) 접기 · 펼치기 */
jb176.foldSet('ticket', false);
t('fold_closed', __els.v176TicketForm.hidden === true && __els.v176TicketFold.getAttribute('aria-expanded') === 'false');
t('fold_toggle_open', jb176.foldToggle('ticket'));
t('fold_open', __els.v176TicketForm.hidden === false && __els.v176TicketFold.classList.contains('on')
  && __els.v176TicketFold.getAttribute('aria-expanded') === 'true');
t('fold_toggle_close', jb176.foldToggle('ticket'));
t('fold_closed2', __els.v176TicketForm.hidden === true && !__els.v176TicketFold.classList.contains('on'));
jb176.foldOpen('hotel');
t('fold_hotel_open', __els.v176HotelForm.hidden === false);

/* 5) 이미 저장된 항공권·숙소면 창을 열 때 자동으로 펼침 */
__ticket = { flight:'TG657' };
__hotels = { '3': { id:'h1', name:'Grande Centre Point', addr:'300 Sukhumvit Rd', phone:'+66 2 123 4567' } };
jb176.foldSet('ticket', false); jb176.foldSet('hotel', false);
__els.vaultHDay.value = '3';
var sp = jb176.stayPaint();
t('stay_ticket', sp.ticket);
t('stay_hotel', sp.hotel);
t('stay_ticket_open', __els.v176TicketForm.hidden === false);
t('stay_hotel_open', __els.v176HotelForm.hidden === false);
__ticket = {}; __hotels = {};
__els.vaultHDay.value = '';
t('empty_ticket', jb176.ticketFilled());
t('empty_hotel', jb176.hotelFilled(1));

/* 6) 📋 숙소 복사 — 입력 칸에 적힌 값 우선, 없으면 저장된 숙소 */
__els.vaultHName.value = ''; __els.vaultHAddr.value = ''; __els.vaultHPhone.value = '';
__hotels = { '1': { id:'h1', name:'Grande Centre Point', addr:'300 Sukhumvit Rd', phone:'+66 2 123 4567' } };
t('copy_name', jb176.copyHotel('name'));
t('copy_name_val', __copied[__copied.length-1]);
t('copy_name_toast', __toasts[__toasts.length-1]);
t('copy_addr', jb176.copyHotel('addr'));
t('copy_addr_val', __copied[__copied.length-1]);
t('copy_phone', jb176.copyHotel('phone'));
t('copy_phone_val', __copied[__copied.length-1]);
t('copy_all', jb176.copyHotel('all'));
t('copy_all_val', __copied[__copied.length-1]);
__hotels = {}; __els.vaultHName.value = ''; __els.vaultHAddr.value = ''; __els.vaultHPhone.value = '';
t('copy_empty', jb176.copyHotel('name'));
t('copy_empty_toast', __toasts[__toasts.length-1]);
__els.vaultHName.value = 'Typed Hotel';
t('copy_typed', jb176.copyHotel('name'));
t('copy_typed_val', __copied[__copied.length-1]);

/* 7) 🎨 글자 앞 이모지 → 둥근 배지 (두 번 돌려도 같다) */
t('deco_count', jb176.deco());
t('deco_menu', __els.aiMenuOrderBtn.innerHTML);
t('deco_v174', __els.hubEntryBtn.innerHTML);
t('deco_twice', (function(){ var a = __els.aiMenuOrderBtn.innerHTML; jb176.deco(); return a === __els.aiMenuOrderBtn.innerHTML; })());
t('deco_icon', __els.aiMenuOrderBtn.innerHTML.indexOf('v176ico') > 0
  && __els.aiMenuOrderBtn.innerHTML.indexOf('🍽️') > 0
  && __els.aiMenuOrderBtn.innerHTML.indexOf('v176lab') > 0);
JSON.stringify(r);
'''

BODY = 'var jb176 = window.jb176;\n' + BODY
JS = HARNESS + '\n' + V176_BLOCK + '\n' + BODY
res = json.loads(quickjs.Context().eval(JS))

check('run_can_inapp_web', res['can_inapp_web'] is False, '웹 = 앱 안 WebView 없음')
check('run_open_web', res['open_web'] is False, '웹은 window.open 경로')
check('run_tip_hidden_web', res['tip_hidden_web'] is True, '웹에서는 안내 숨김')
check('run_can_inapp_app', res['can_inapp_app'] is True, '앱 = openEntryWebView 있음')
check('run_open_app', res['open_app'] is True, '앱 안에서 열기')
check('run_open_app_args', res['open_app_args'] == 'https://tdac.immigration.go.th/|태국 · TDAC', res['open_app_args'])
check('run_tip_shown_app', res['tip_shown_app'] is True and res['tip_hidden_attr'] is False, '앱에서는 안내 보임')
check('run_open_bad_url', res['open_bad_url'] is False, 'http(s) 아닌 주소는 거절')
check('run_file_saved', res['file_saved'] is True and res['file_added'] == 1, 'QR 자동 저장')
check('run_file_mime', res['file_mime'] == 'image/png', res['file_mime'])
check('run_file_title', res['file_title'] == 'TDAC QR 2027', 'AI 실패해도 파일명으로 제목 (%s)' % res['file_title'])
check('run_file_note', res['file_note'] == '태국 · TDAC', res['file_note'])
check('run_file_toast', '저장했어요' in res['file_toast'], res['file_toast'])
check('run_file_empty', res['file_empty'] is False and '가져오지 못했어요' in res['file_empty_toast'],
      res['file_empty_toast'])
check('run_last_saved', res['last_saved'] == 'd1', res['last_saved'])
check('run_fold_closed', res['fold_closed'] is True, '처음엔 접힘 + aria-expanded=false')
check('run_fold_toggle_open', res['fold_toggle_open'] is True and res['fold_open'] is True, '▾ → 펼침')
check('run_fold_toggle_close', res['fold_toggle_close'] is False and res['fold_closed2'] is True, '한 번 더 → 접힘')
check('run_fold_hotel_open', res['fold_hotel_open'] is True, '숙소 ▾ 도 펼침')
check('run_stay_paint', res['stay_ticket'] is True and res['stay_hotel'] is True, '저장된 항공권·숙소 감지')
check('run_stay_open', res['stay_ticket_open'] is True and res['stay_hotel_open'] is True, '창을 열면 자동 펼침')
check('run_empty_filled', res['empty_ticket'] is False and res['empty_hotel'] is False, '없으면 접힌 채')
check('run_copy_name', res['copy_name'] is True and res['copy_name_val'] == 'Grande Centre Point', res['copy_name_val'])
check('run_copy_toast', '복사했어요' in res['copy_name_toast'], res['copy_name_toast'])
check('run_copy_addr', res['copy_addr_val'] == '300 Sukhumvit Rd', res['copy_addr_val'])
check('run_copy_phone', res['copy_phone_val'] == '+66 2 123 4567', res['copy_phone_val'])
check('run_copy_all', res['copy_all_val'] == 'Grande Centre Point\n300 Sukhumvit Rd\n+66 2 123 4567',
      res['copy_all_val'].replace('\n', ' / '))
check('run_copy_empty', res['copy_empty'] is False and '없어요' in res['copy_empty_toast'], res['copy_empty_toast'])
check('run_copy_typed', res['copy_typed_val'] == 'Typed Hotel', '입력 칸 값 우선')
check('run_deco', res['deco_count'] == 13, '%d개 버튼 배지 (v180: 🪪 입국심사는 큰 칸이라 빠짐)' % res['deco_count'])
check('run_deco_icon', res['deco_icon'] is True and '🛂' in res['deco_v174'], '이모지는 배지로, 글자는 라벨로')
check('run_deco_twice', res['deco_twice'] is True, '두 번 돌려도 그대로')

print('\n%d개 검사 · 실패 %d개' % (checks[0], len(fails)))
if fails:
    print('FAILED:', ', '.join(fails))
    sys.exit(1)
print('v176 모든 검사 통과 ✅')
