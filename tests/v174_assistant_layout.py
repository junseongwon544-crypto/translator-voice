# -*- coding: utf-8 -*-
"""v174 검사 — 🧭 여행비서 첫 줄~4번 아이콘 재배치 · 입국심사/숙소·항공권 모달 분리 ·
뷰어를 열면 빠진 서류를 반투명 유리 알림으로 약 3.5초 보여 주기.

준 요청(2026-12-16)
  · 첫 줄~4번: ① 🪪 입국심사 한꺼번에 보기 ② 🛂 입국심사 ③ 🏨 숙소 · 항공권
    ④ 한 칸 반반 = 🚇 숙소 막차 | 🍽️ 주변 맛집 (나머지 아이콘은 그 아래 유지 · PRO 배지)
  · 2번 입국심사(#entryModal): 위 = 각국 전자입국신고서 사이트, 바로 아래 = 📷/🖼️ QR·문서 올리기 + 저장 목록
  · 3번 숙소 · 항공권(#stayModal): 위 = 🎫 항공권 등록, 아래 = 🏨 일자별 숙소 등록 · 오늘의 숙소(연동)
  · 🪪 입국심사 한꺼번에 보기(#hubViewerBtn → #v171Viewer)를 누르면
    여권 · 입국심사서류 · 항공권 · 1일차 호텔 중 빠진 것이 있을 때만
    "입국심사서류, 항공권을 등록해 주세요" 처럼 유리 토스트를 약 3~4초 보여 준다 (7개 국어)

  python3 tests/v174_assistant_layout.py [index.html 경로]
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

fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-32s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-32s %s' % (name, detail))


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
    return ''


AI_MK = block('<div class="promodal" id="aiModal"', '<!-- ==== v136 📋 주문표')
ROW = block('<div id="aiTripRowV174">', '</div>')
# v180: 맨 위 큰 3칸 (🎥 라이브 · 🛫 공항 혼잡도 · 🪪 입국심사 한꺼번에 보기)
TOP = block('<div id="aiPhotoGrid" class="v178liveonly v180core">', '</div>')
ENTRY_B = block('<!-- ==== v174 🛂 입국심사 (PRO)', '<!-- ==== /v174 🛂 입국심사 ==== -->')
STAY_B = block('<!-- ==== v174 🏨 숙소 · 항공권 (PRO)', '<!-- ==== /v174 🏨 숙소 · 항공권 ==== -->')
VIEW_MK = block('<!-- ==== v171 🪪 전체화면 좌우 스와이프 서류 뷰어', '<!-- ==== /v171 🪪 전체화면 스와이프 서류 뷰어 ==== -->')
# block end marker is on the same closing line — take up to the closing marker text itself
DICT_PART = block('var V160_T = {', '  };\n  var V160_LANGS', html, html.find('var V160_T = {'))
LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']


def langs_of(key):
    m = re.search(r'\n    %s:\{([^\n]*)\}' % key, DICT_PART)
    if not m:
        return {}
    out = {}
    for L in LANGS:
        mm = re.search(r'(?:^|, )%s:(.*?)(?=, (?:%s):|$)' % (L, '|'.join(LANGS)), m.group(1))
        out[L] = mm.group(1).strip() if mm else ''
    return out


CORE = '/* ==== v174 🧭 여행비서 첫 줄~4번'
JS_START = html.rfind(CORE)
JS_END_MARK = '/* ==== /v174 🧭 여행비서 첫 줄~4번 아이콘 · 모달 분리 · 빠진 서류 알림 ==== */'
JS_END = html.find(JS_END_MARK, JS_START)
V174_BLOCK = html[JS_START:JS_END + len(JS_END_MARK)] if JS_START >= 0 and JS_END > JS_START else ''

print('v174 검사 —', path)

# ======================================================================
# ① 여행비서 첫 줄~4번 아이콘
# ======================================================================
print('\n[① 여행비서 첫 줄~4번 아이콘 — v180 Bento]')
i0 = ROW.find('id="hubEntryBtn"')
i1 = ROW.find('id="hubStayBtn"')
i2 = ROW.find('id="hubVaultBtn"')
i3 = ROW.find('id="hubLastTrainBtn"')
check('row_block', len(ROW) > 600 and 'id="aiTripRowV174"' in AI_MK, '%d 바이트' % len(ROW))
check('row_order', all(x >= 0 for x in [i0, i1, i2, i3]) and i0 < i1 < i2 < i3,
      'v180: 🛂 전자입국신고 → 🏨 숙소·항공권 → 🔒 여권 정보 → 🚇 숙소 막차 (2×2)')
check('top_core', len(TOP) > 400 and 'id="aiLiveBtn"' in TOP and 'id="hubAirportBtn"' in TOP
      and 'id="hubViewerBtn"' in TOP, 'v180: 맨 위 큰 3칸 = 🎥 라이브 · 🛫 공항 · 🪪 입국심사')
check('lab_viewer', 'id="hubViewerBtn"' in TOP and '입국심사 한꺼번에 보기' in TOP, '🪪 입국심사 한꺼번에 보기')
check('lab_entry', 'id="hubEntryBtn"' in ROW and '>🛂 전자입국신고<' in ROW, 'v178: 🛂 전자입국신고')
check('lab_stay', 'id="hubStayBtn"' in ROW and '🏨 숙소 · 항공권' in ROW, '🏨 숙소 · 항공권')
check('lab_train', 'id="hubLastTrainBtn"' in ROW and '🚇 숙소 막차' in ROW, '🚇 숙소 막차')
check('lab_places', 'id="hubPlacesBtn"' in AI_MK and '🍽️ 주변 맛집' in AI_MK, '🍽️ 주변 맛집 (v180: 맨 아래 2×2)')
check('split_half', 'id="v174Split"' not in ROW, 'v180: 반반 칸 없이 네 칸 2×2')
# v184: 소녀는 격자 맨 아래(긴급·대사관 줄 아래)로 내려왔다 — 맛집은 격자 안, 소녀보다 위
check('split_inside_cell', AI_MK.find('id="hubPlacesBtn"') < AI_MK.find('id="aiTravelWalker"')
      and AI_MK.find('id="aiTravelWalker"') < AI_MK.find('id="aiTripVer"'),
      'v184: 🍽️ 주변 맛집은 격자 안 · 소녀는 그 아래')
check('pro_badges', ROW.count('class="p168pro">PRO') == 4, 'PRO 배지 4개 (네 칸)')
check('row_below_top_tools', AI_MK.find('id="aiTripBtns"') < AI_MK.find('id="aiTripRowV174"')
      and AI_MK.find('id="aiTripRow2"') < AI_MK.find('id="aiTripRowV174"'),
      'v176: 메뉴판·바가지가 위, 이 격자는 그 아래')
for bid, lab in [('hubVaultBtn', '🔒 여권 정보'),
                 ('hubWeatherBtn', ''), ('hubTipBtn', ''), ('hubChatBtn', ''), ('aiSosBtn', '')]:
    check('keep_' + bid, ('id="%s"' % bid) in AI_MK and AI_MK.find('id="%s"' % bid) > AI_MK.find('id="aiTripRowV174"'),
          lab + ' 아래에 유지')
check('keep_vault_pro', 'id="hubVaultBtn"' in AI_MK and '🔒 여권 정보' in AI_MK and 'class="p168pro">PRO' in AI_MK,
      '🔒 여권 정보 PRO 유지 (v180 이름 변경)')
check('row_v169_single', 'id="aiTripRowV169"' not in AI_MK and AI_MK.count('id="hubVaultBtn"') == 1,
      '금고 버튼 한 번만 (한 칸짜리 줄은 2×2 로 합침)')
check('no_dup_btns', all(AI_MK.count('id="%s"' % x) == 1 for x in
      ['hubViewerBtn', 'hubEntryBtn', 'hubStayBtn', 'hubLastTrainBtn', 'hubPlacesBtn', 'hubVaultBtn']),
      '버튼 id 중복 없음')
check('css_row', '#aiTripRowV174{display:grid;grid-template-columns:repeat(2,minmax(0,1fr))' in html,
      '2열 격자 css')

# ======================================================================
# ② 2번 입국심사 모달
# ======================================================================
print('\n[② 2번 🛂 입국심사 모달]')
check('entry_modal', '<div id="entryModal" class="p168modal" hidden>' in ENTRY_B and 'id="entryTitle">🛂 전자입국신고<' in ENTRY_B,
      '#entryModal · 제목 🛂 입국심사')
check('entry_sites', 'id="entryCountries"' in ENTRY_B and 'id="entryLinkBtn"' in ENTRY_B and 'id="entryTip"' in ENTRY_B,
      '각국 전자입국신고서 사이트')
check('entry_countries_4', all(x in html for x in ["cc:'TH'", "cc:'JP'", "cc:'TW'", "cc:'VN'", 'tdac.immigration.go.th',
                                                    'vjw-lp.digital.go.jp', 'niaspeedy.immigration.gov.tw', 'evisa.gov.vn']),
      '태국 TDAC · 일본 VJW · 대만 · 베트남 등')
check('entry_sites_first', ENTRY_B.find('id="entryCountries"') < ENTRY_B.find('id="vaultCardEntry"'),
      '위 = 사이트 → 아래 = QR·문서 저장')
check('entry_upload_btn', 'id="vaultEntryDocPickBtn">📷/🖼️ QR·문서 올리기<' in ENTRY_B, '📷/🖼️ QR·문서 올리기')
check('entry_input', 'id="vaultEntryDocInput" accept="image/*"' in ENTRY_B
      and 'id="vaultEntryDocCam" accept="image/*" capture="environment"' in ENTRY_B, '올리기 · 바로 찍기 입력')
check('entry_cam_btn', 'id="vaultEntryDocCamBtn">📷 QR·문서 바로 찍기<' in ENTRY_B, '📷 QR·문서 바로 찍기')
check('entry_list', 'id="vaultEntryDocsList"' in ENTRY_B, '저장 목록')
check('entry_upload_before_list', ENTRY_B.find('id="vaultEntryDocPickBtn"') < ENTRY_B.find('id="vaultEntryDocsList"'),
      '올리기 버튼 아래에 저장 목록')
check('entry_viewer_btn', 'id="entryViewerBtn"' in ENTRY_B and '🪪 입국·체크인 서류 한 번에 보기' in ENTRY_B,
      '한꺼번에 보기 버튼 유지')
check('entry_no_stay', all(('id="%s"' % x) not in ENTRY_B for x in
      ['vaultDayTabs', 'vaultEticketImg', 'vaultHotelAddBtn', 'vaultToday', 'lodgName', 'vaultCardTicket']),
      '입국심사 모달에는 숙소·항공권 칸이 없다')
check('entry_hint', 'id="entryHint"' in ENTRY_B and '보안상 자동으로' in ENTRY_B, '외부 사이트 자동 스크래핑 불가 안내')

# ======================================================================
# ③ 3번 숙소 · 항공권 모달
# ======================================================================
print('\n[③ 3번 🏨 숙소 · 항공권 모달]')
check('stay_modal', '<div id="stayModal" class="p168modal" hidden>' in STAY_B and 'id="stayTitle">🏨 숙소 · 항공권<' in STAY_B,
      '#stayModal · 제목 🏨 숙소 · 항공권')
check('stay_hint_removed', 'id="stayHint"' not in STAY_B and '위쪽에서 항공권을' not in STAY_B,
      '옛 안내 문구는 v203 에서 지웠다 (그 자리 = 🔔 알림 배너)')
check('stay_notice_top', STAY_B.find('id="v202FlightNotice"') >= 0
      and STAY_B.find('id="v202FlightNotice"') < STAY_B.find('id="vaultCardTicket"'),
      '🔔 지연·결항 알림 배너는 모달 맨 위 (🎫 항공권 등록 위)')
ti = STAY_B.find('id="vaultCardTicket"')
hi = STAY_B.find('id="vaultCardHotel"')
check('stay_ticket_top', ti >= 0 and hi > ti and '항공권 등록' in STAY_B, '위 = 🎫 항공권 등록 → 아래 = 🏨 숙소 등록')
check('stay_ticket_btns', 'id="vaultEticketCamBtn">📷 종이 항공권 사진 찍기<' in STAY_B
      and 'id="vaultEticketPickBtn">🖼️ E-티켓 불러오기<' in STAY_B
      and 'id="vaultEticketCam" accept="image/*" capture="environment"' in STAY_B, '항공권 찍기/불러오기')
check('stay_ticket_fields', all(('id="%s"' % x) in STAY_B for x in
      ['v173TicketNo', 'v173TicketDate', 'v173TicketFrom', 'v173TicketTo', 'v173TicketSaveBtn']),
      '편명·날짜·출발·도착 + 저장')
check('stay_hotel_tabs', 'id="vaultDayTabs"' in STAY_B and 'id="vaultHotelAddBtn"' in STAY_B
      and 'id="vaultHPrice"' in STAY_B and 'id="vaultHotels"' in STAY_B, '일자별 숙소 탭 · 저장 · 목록')
check('stay_hotel_photo', 'id="vaultDayPhotoBtn">📷 사진 등록<' in STAY_B
      and 'id="vaultDayPhotoInput"' in STAY_B and 'id="vaultHVoucherInput"' in STAY_B, '숙소 사진 AI 등록')
check('stay_today', 'id="vaultToday"' in STAY_B and 'id="vaultTodayHead"' in STAY_B, '오늘의 숙소 (자동 연동)')
check('stay_copy_in_card', 'id="vaultCardStayInfo"' not in STAY_B and 'id="v176HotelCopyRow"' in STAY_B
      and all(('id="%s"' % x) in STAY_B for x in ['v176CopyName', 'v176CopyAddr', 'v176CopyPhone', 'v176CopyAll']),
      'v176: 중복 카드 삭제 · 복사는 숙소 등록 칸 안')
check('stay_wired_hotel_tabs', 'function v171DayAdd(' in html and 'function v171DayDel(' in html
      and 'c = 3' in func_src(html, 'v171DayCount'), '1·2·3일차 기본 + 추가 · 🗑️ 삭제')
check('stay_today_links', all(x in func_src(html, 'v169TodayHtml') for x in
      ['data-v169act="taxi"', 'data-v169act="map"', 'data-v169act="train"']),
      '오늘 숙소 → 🚕 택시 · 🗺️ 지도 · 🚇 숙소 막차')
check('stay_lodg_link', 'function v169ApplyLodging(' in html and 'v168LodgingSave(o)' in func_src(html, 'v169ApplyLodging')
      and "JB168_LODG_KEY = 'jb168_lodging_v1'" in html, 'jb168_lodging_v1 자동 연동')
stayfn = func_src(html, 'v174StayOpen')
check('stay_open_fn', 'jbRequirePro' in stayfn and 'stayModal' in stayfn and 'v169ApplyToday()' in stayfn
      and 'v173bEntryPaint()' in stayfn, '열 때 PRO 잠금 · 오늘 숙소 반영 · 항공권/숙소 칸 채움')

# ======================================================================
# ④ 1번 뷰어 · 빠진 서류 유리 알림
# ======================================================================
print('\n[④ 1번 뷰어 · 빠진 서류 알림]')
check('viewer_toast_dom', 'id="v174ViewerToast"' in VIEW_MK and 'role="status"' in VIEW_MK
      and 'aria-live="polite"' in VIEW_MK, '뷰어 안 유리 알림 요소')
frost = block('#v174ViewerToast{', '}', html, html.find('#v174ViewerToast{'))
check('toast_css_glass', 'position:absolute' in frost and 'backdrop-filter:blur(12px)' in frost
      and 'rgba(15,23,42,.46)' in frost and 'opacity:0' in frost and 'transition:opacity' in frost
      and 'pointer-events:none' in frost, '반투명 유리 · 페이드')
check('toast_css_on', '#v174ViewerToast.on{opacity:1;transform:none}' in html
      and '#v174ViewerToast[hidden]{display:none}' in html, '보임/숨김 css')
openfn = func_src(html, 'v171ViewerOpen')
closefn = func_src(html, 'v171ViewerClose')
check('open_calls_toast', 'v174ViewerMissingToast()' in openfn, '뷰어를 열면 빠진 서류 확인')
check('open_always_opens', 'v171El(\'v171Viewer\')' in openfn and 'm.hidden = false' in openfn
      and 'jbRequirePro' in openfn, '등록 여부와 상관없이 열림 (PRO 규칙 유지)')
check('close_clears_toast', 'v174ViewerToastClear()' in closefn, '닫으면 알림도 정리')
check('js_block', 5000 < len(V174_BLOCK) < 20000, 'v174 스크립트 블록 %d 바이트' % len(V174_BLOCK))
for fn in ['v174MissingDocs', 'v174MissingText', 'v174ViewerMissingToast', 'v174ViewerToastClear',
           'v174ViewerToastFade', 'v174HasPassport', 'v174HasEntry', 'v174HasTicket', 'v174HasHotel1',
           'v174JosaKo', 'v174StayOpen', 'v174StayClose']:
    check('js_fn_' + fn, ('function %s(' % fn) in V174_BLOCK, fn)
check('js_duration', 'v174ToastShowMs = 3500' in V174_BLOCK and 'v174ToastFadeMs = 350' in V174_BLOCK
      and 'v174ToastShowMs)' in V174_BLOCK, '약 3.5초 표시 + 0.35초 페이드')
check('js_wire_viewer', "on('hubViewerBtn', 'click'" in V174_BLOCK and 'v171ViewerOpen(0)' in V174_BLOCK,
      '1번 아이콘 → 전체화면 뷰어')
check('js_wire_stay', "on('hubStayBtn', 'click', v174StayOpen)" in V174_BLOCK
      and "on('stayCloseTop', 'click', v174StayClose)" in V174_BLOCK
      and "on('stayCloseBtn', 'click', v174StayClose)" in V174_BLOCK
      and "on('vaultGoStayBtn', 'click', v174StayOpen)" in V174_BLOCK, '3번 아이콘 · 닫기 · 금고에서 열기 배선')
check('js_wire_entry_cam', "on('vaultEntryDocCamBtn', 'click'" in V174_BLOCK
      and "on('vaultEntryDocCam', 'change'" in V174_BLOCK and 'v171EntryAdd(' in V174_BLOCK,
      '📷 QR·문서 바로 찍기 → AI 인식 저장')
check('js_stay_order', 'v169ApplyToday' in stayfn and 'entryFormSet' in stayfn
      and stayfn.find('v169ApplyToday') < stayfn.find('entryFormSet'), '오늘 숙소 반영 뒤 복사 칸 채움')

# ======================================================================
# ⑤ 7개 국어 · 공지
# ======================================================================
print('\n[⑤ 7개 국어 · 공지사항]')
NEW_KEYS = ['hubViewerBtn', 'hubViewerBtnTitle', 'hubStayBtn', 'hubStayBtnTitle', 'stayTitle', 'stayHint',
            'entryHint', 'v174EntryCamBtn', 'vaultGoStayBtn', 'v174DocPassport', 'v174DocEntry',
            'v174DocTicket', 'v174DocHotel1', 'v174NeedRegister',
            'hubEntryBtn', 'hubEntryBtnTitle', 'hubPlacesBtn', 'hubPlacesBtnTitle', 'entryTitle', 'placesTitle',
            'vaultEntryDocsHead', 'vaultEticketHead', 'vaultHotelsHead', 'v171EntryPickBtn']
bad7 = []
for k in NEW_KEYS:
    v = langs_of(k)
    if len(v) != 7 or not all(v.get(L) for L in LANGS):
        bad7.append(k)
check('i18n_7', not bad7, '%d개 문구 × 7개 국어 %s' % (len(NEW_KEYS), bad7[:3]))
badhan = [k for k in NEW_KEYS if any(re.search(r'[가-힣]', langs_of(k).get(L, '')) for L in LANGS[1:])]
check('i18n_no_hangul_other', not badhan, '다른 6개 국어에 한글 없음 %s' % badhan[:3])
KO_EXACT = {
    'hubViewerBtn': '🪪 입국심사 한꺼번에 보기',
    'hubEntryBtn': '🛂 전자입국신고',
    'hubStayBtn': '🏨 숙소 · 항공권',
    'hubPlacesBtn': '🍽️ 주변 맛집',
    'stayTitle': '🏨 숙소 · 항공권',
    'v174EntryCamBtn': '📷 QR·문서 바로 찍기',
    'v171EntryPickBtn': '📷/🖼️ QR·문서 올리기',
    'vaultEntryDocsHead': '🛂 입국신고서 QR · 문서 저장',
    'vaultEticketHead': '🎫 항공권 등록',
    'vaultHotelsHead': '🏨 숙소 등록',
    'v174DocPassport': '여권',
    'v174DocEntry': '입국심사서류',
    'v174DocTicket': '항공권',
    'v174DocHotel1': '1일차 호텔',
    'v174NeedRegister': '{list}{josa} 등록해 주세요',
}
for k, ko in KO_EXACT.items():
    check('i18n_ko_' + k, langs_of(k).get('ko', '').strip("'") == ko, ko)
check('applier_v174', "sub('hubViewerBtn', '.aiglab', 'v180ViewLab')" in html
      and "sub('hubStayBtn', '.p168lab', 'hubStayBtn')" in html
      and "txt('stayTitle', 'stayTitle')" in html
      and "txt('stayHint', 'stayHint')" not in html      # v203 에서 안내 문구·연결 문구 모두 삭제
      and "txt('entryHint', 'entryHint')" in html and "txt('vaultEntryDocCamBtn', 'v174EntryCamBtn')" in html,
      '화면 언어 갈아 끼우기')
NB = block('    noticeBody:{', '\n', html, html.find('    noticeBody:{'))
check('notice_v174', 'June bee v174' in html and len(re.findall(r'June bee v174', NB)) == 7,
      '공지사항 v174 카드 7개 국어 (%d)' % len(re.findall(r'June bee v174', NB)))
check('notice_keeps_173', 'June bee v173' in html, 'v173 카드도 유지')

# ======================================================================
# ⑥ 실행 검사 (quickjs)
# ======================================================================
print('\n[⑥ 실행 검사 (quickjs)]')
HARNESS = r'''
var __els = {}, __calls = [], __timers = [], __cleared = [], __tid = 1, __docL = {};
var __meta = {}, __entries = [], __hotel1 = null, __today = null, __lodg = {}, __lang = 'ko', __gate = true;
var __proCalls = [];
function mkEl(id){
  var e = { id:id, textContent:'', innerHTML:'', value:'', hidden:(id==='v174ViewerToast'||id==='stayModal'||id==='entryModal'),
    src:'', title:'', style:{}, files:null, _l:{}, _c:{}, _clicked:0,
    classList:{ add:function(c){ e._c[c]=1; }, remove:function(c){ delete e._c[c]; }, contains:function(c){ return !!e._c[c]; } },
    addEventListener:function(t,f){ e._l[t]=f; }, setAttribute:function(){}, removeAttribute:function(){},
    click:function(){ e._clicked++; __calls.push(['click', id]); }, getAttribute:function(){ return ''; } };
  __els[id]=e; return e;
}
function $(id){ return mkEl(id); }
function setTimeout(fn, ms){ var id=__tid++; __timers.push({ id:id, fn:fn, ms:ms }); return id; }
function clearTimeout(id){ __cleared.push(id); }
var document = {
  getElementById:function(id){ return __els[id] || mkEl(id); },
  body:{ classList:{ add:function(){}, remove:function(){} } },
  addEventListener:function(t,f){ (__docL[t] = __docL[t] || []).push(f); }
};
var window = {};
function v169El(id){ return __els[id] || mkEl(id); }
function v160UiLang(){ return __lang; }
var __I18N = {
  v174DocPassport:{ko:'여권', en:'Passport'},
  v174DocEntry:{ko:'입국심사서류', en:'Immigration documents'},
  v174DocTicket:{ko:'항공권', en:'Flight ticket'},
  v174DocHotel1:{ko:'1일차 호텔', en:'Day 1 hotel'},
  v174NeedRegister:{ko:'{list}{josa} 등록해 주세요', en:'Please register {list}'},
  stayTitle:{ko:'🏨 숙소 · 항공권'}, stayHint:{ko:'안내'}, entryHint:{ko:'안내'},
  v174EntryCamBtn:{ko:'📷 QR·문서 바로 찍기'}, vaultGoStayBtn:{ko:'🏨 숙소 · 항공권 열기'}
};
function v160T(k, d){ var v = __I18N[k] ? __I18N[k][__lang] : null; return (v != null) ? v : ((d == null) ? String(k) : d); }
function v169T(k, d){ return v160T(k, d); }
function v169MetaGet(){ return __meta; }
function v171EntryList(){ return __entries; }
function v171HotelOfDay(day){ return (Number(day) === 1) ? __hotel1 : null; }
function v169TodayHotel(){ return __today; }
function v168LodgingGet(){ return __lodg; }
function jbRequirePro(feat){ __proCalls.push(String(feat)); return __gate; }
function entryFormSet(){ __calls.push('entryFormSet'); }
function entrySaveForm(){ __calls.push('entrySaveForm'); }
function v169ApplyToday(){ __calls.push('v169ApplyToday'); }
function v173bEntryPaint(){ __calls.push('v173bEntryPaint'); }
function v157MuteSpeech(){}
function v171ViewerOpen(idx){ __calls.push(['viewerOpen', idx]); return true; }
function entryClose(){ __calls.push('entryClose'); }
function v169ReadFile(f, cb){ cb(f && f.__dataUrl ? f.__dataUrl : 'data:image/jpeg;base64,X'); }
function v171Toast(m){ __calls.push(['toast', String(m)]); }
function v171EntryAdd(d, n, m){ __entries.push({ id:'d1', title:'TDAC QR', name:n, mime:m, dataUrl:d }); __calls.push('entryAdd'); }
function v171T(k, d){ return d == null ? k : d; }
'''

BODY = r'''
var jb174 = window.jb174;
var r = {};
function t(k, v){ r[k] = v; }

/* 1) 모두 비어 있을 때 */
__meta = {}; __entries = []; __hotel1 = null; __today = null; __lodg = {};
t('miss0', jb174.missing().join(','));
t('text0', jb174.missingText(jb174.missing()));

/* 2) 브리프 예시 — 여권·1일차 호텔 있음, 입국심사서류·항공권 없음 */
__meta = { passport:{ name:'WON JUNSEONG', no:'M12345678' } };
__hotel1 = { id:'h1', day:1, name:'Bangkok Hotel' };
t('miss_ex', jb174.missing().join(','));
t('text_ex', jb174.missingText(jb174.missing()));

/* 3) 입국심사서류만 남음 → '를' 조사 */
__meta = { passport:{ name:'WON' }, ticket:{ flight:'TG657' } };
t('text_entry', jb174.missingText(jb174.missing()));

/* 4) 영어 */
__meta = {}; __hotel1 = null; __entries = []; __lang = 'en';
t('text_en', jb174.missingText(jb174.missing()));
__lang = 'ko';

/* 5) 4개 다 있으면 알림 없음 */
__meta = { passport:{ name:'WON', no:'M123' }, ticket:{ flight:'TG657' }, eticket:{ has:true } };
__entries = [{ id:'d1', title:'TDAC QR' }];
__hotel1 = { id:'h1', day:1, name:'Bangkok Hotel' };
t('miss_full', jb174.missing().join(','));
jb174.missingToast();
t('full_hidden', __els.v174ViewerToast.hidden === true && !__els.v174ViewerToast.classList.contains('on'));

/* 6) 빠진 항목 있으면 유리 토스트 표시 → 3.5초 뒤 페이드 → 0.35초 뒤 숨김 */
__meta = { passport:{ name:'WON' } }; __entries = []; __hotel1 = null;
var mm = jb174.missingToast();
t('miss_toast', mm.join(','));
t('toast_shown', __els.v174ViewerToast.hidden === false && __els.v174ViewerToast.classList.contains('on'));
t('toast_text', __els.v174ViewerToast.textContent);
var tShow = __timers.length ? __timers[__timers.length - 1] : null;
t('toast_ms', tShow ? tShow.ms : -1);
tShow.fn();   // 3.5초 뒤: 페이드아웃 시작
t('toast_faded', !__els.v174ViewerToast.classList.contains('on') && __els.v174ViewerToast.hidden === false);
var tFade = __timers[__timers.length - 1];
t('fade_ms', tFade.ms);
tFade.fn();   // 0.35초 뒤: 완전히 숨김
t('toast_hidden', __els.v174ViewerToast.hidden === true);

/* 7) 뷰어 닫기 → 알림 정리 */
jb174.missingToast();
jb174.toastClear();
t('toast_clear', __els.v174ViewerToast.hidden === true && !__els.v174ViewerToast.classList.contains('on'));

/* 8) 1번 아이콘 클릭 → 뷰어 열기 */
__els.hubViewerBtn._l['click']();
t('wire_viewer', JSON.stringify(__calls[__calls.length - 1]));

/* 9) 3번 아이콘 → 숙소·항공권 모달 (PRO 잠금 포함) */
__els.hubStayBtn._l['click']();
t('stay_open', __els.stayModal.hidden === false);
t('stay_calls', __calls.indexOf('v169ApplyToday') >= 0 && __calls.indexOf('entryFormSet') >= 0
   && __calls.indexOf('v173bEntryPaint') >= 0
   && __calls.indexOf('v169ApplyToday') < __calls.indexOf('entryFormSet'));
__els.stayCloseBtn._l['click']();
t('stay_close', __els.stayModal.hidden === true && __calls.indexOf('entrySaveForm') >= 0);
__els.vaultGoStayBtn._l['click']();
t('stay_from_vault', __els.stayModal.hidden === false);
__els.stayModal._l['click']({ target:__els.stayModal });
t('stay_outside', __els.stayModal.hidden === true);
__gate = false; __els.stayModal.hidden = true;
var blocked = jb174.stayOpen();
t('stay_blocked', blocked === false && __els.stayModal.hidden === true && __proCalls[__proCalls.length - 1] === 'stay');
__gate = true;

/* 10) 📷 QR·문서 바로 찍기 → 입력 click → 파일 들어오면 AI 인식 저장 */
__entries = [];
__els.vaultEntryDocCamBtn._l['click']();
t('cam_clicked', __els.vaultEntryDocCam._clicked === 1);
__els.vaultEntryDocCam.files = [{ name:'tdac.png', type:'image/png', __dataUrl:'data:image/png;base64,QR' }];
__els.vaultEntryDocCam._l['change']();
t('cam_entry_added', __entries.length === 1 && __entries[0].title === 'TDAC QR' && __entries[0].dataUrl.indexOf('data:image/png') === 0);

/* 11) 화면 언어 적용 */
t('lang_title', __els.stayTitle.textContent);

JSON.stringify(r);
'''

JS = HARNESS + '\n' + V174_BLOCK + '\n' + BODY
res = json.loads(quickjs.Context().eval(JS))

check('run_miss0', res['miss0'] == 'passport,entry,ticket,hotel1', res['miss0'])
check('run_text0', res['text0'] == '여권, 입국심사서류, 항공권, 1일차 호텔을 등록해 주세요', res['text0'])
check('run_miss_ex', res['miss_ex'] == 'entry,ticket', res['miss_ex'])
check('run_text_ex', res['text_ex'] == '입국심사서류, 항공권을 등록해 주세요', res['text_ex'])
check('run_text_entry', res['text_entry'] == '입국심사서류를 등록해 주세요', res['text_entry'])
check('run_text_en', res['text_en'] == 'Please register Passport, Immigration documents, Flight ticket, Day 1 hotel', res['text_en'])
check('run_miss_full', res['miss_full'] == '', '4개 다 있으면 빠진 항목 없음')
check('run_full_hidden', res['full_hidden'] is True, '4개 다 있으면 알림 안 띄움')
check('run_miss_toast', res['miss_toast'] == 'entry,ticket,hotel1', res['miss_toast'])
check('run_toast_shown', res['toast_shown'] is True, '유리 토스트 표시')
check('run_toast_text', res['toast_text'] == '입국심사서류, 항공권, 1일차 호텔을 등록해 주세요', res['toast_text'])
check('run_toast_ms', res['toast_ms'] == 3510, '3.5초 뒤 자동 페이드 (%s)' % res['toast_ms'])
check('run_toast_faded', res['toast_faded'] is True, '페이드아웃')
check('run_fade_ms', res['fade_ms'] == 352, '0.35초 페이드 (%s)' % res['fade_ms'])
check('run_toast_hidden', res['toast_hidden'] is True, '자동으로 사라짐')
check('run_toast_clear', res['toast_clear'] is True, '닫으면 정리')
check('run_wire_viewer', res['wire_viewer'] == '[&quot;viewerOpen&quot;,0]' or res['wire_viewer'] == '["viewerOpen",0]', res['wire_viewer'])
check('run_stay_open', res['stay_open'] is True, '숙소 · 항공권 모달 열림')
check('run_stay_calls', res['stay_calls'] is True, '오늘 숙소 반영 → 복사 칸 → 항공권/숙소 칸')
check('run_stay_close', res['stay_close'] is True, '닫기')
check('run_stay_from_vault', res['stay_from_vault'] is True, '금고에서 열기')
check('run_stay_outside', res['stay_outside'] is True, '바깥을 누르면 닫힘')
check('run_stay_blocked', res['stay_blocked'] is True, 'PRO 잠금 유지')
check('run_cam_clicked', res['cam_clicked'] is True, '카메라 입력 열기')
check('run_cam_added', res['cam_entry_added'] is True, '사진 → 입국심사 서류 저장')
check('run_lang_title', res['lang_title'] == '🏨 숙소 · 항공권', res['lang_title'])

# ======================================================================
# ⑦ 버전 · 문법 · 파일 동일
# ======================================================================
print('\n[⑦ 버전 · 문법 · 파일]')
check('ver_code', 'versionCode = 184' in GRADLE and 'versionCode = 173' not in GRADLE, 'versionCode 174')
check('ver_name', 'versionName = "1.8.4"' in GRADLE, 'versionName 1.7.6')
check('ver_footer', 'June bee Version 1.8.4' in html and 'June bee Version 1.7.3' not in html, '하단 1.7.6')
check('ver_trip', 'id="aiTripVer">June bee Version 1.8.4' in html, '여행 비서 하단 1.7.6')
scripts = re.findall(r'<script(?:\s[^>]*)?>(.*?)</script>', html, re.S)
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
same = (os.path.exists(ASSETS) and open(ASSETS, 'rb').read() == open(path, 'rb').read())
check('same_asset', same, 'index.html == assets/index.html')

print()
if fails:
    print('실패 %d / %d — %s' % (len(fails), checks[0], ', '.join(fails)))
    sys.exit(1)
print('모두 통과 (%d개)' % checks[0])
