# -*- coding: utf-8 -*-
"""v171 검사 — 🗂️ 서류 금고 4칸 · 일자별 호텔 AI 자동인식 · 전체화면 스와이프 뷰어 ·
⛈️ 비 예보 원형 아이콘 · 🫧 플로팅 대기 아이콘(Android)

원준성 님 요청(2026-12-16)
  "서류 금고를 여권 사진 · 항공권 · 입국심사 서류(QR/문서) · 일자별 호텔 4칸으로"
  "1일차 누르면 사진 등록(바우처·아고다 캡처) → AI 가 호텔 영문명·주소·전화·체크인·결제 가격을 읽어 저장"
  "입국서류 QR/문서는 AI 가 제목·메모를 자동 인식"
  "🪪 서류 한 번에 보기 — 전체화면 좌우 스와이프 1/4 · ✕ 닫기 · 🗑️ 삭제"
  "비 예보 배너 5초 뒤 왼쪽 위 투명 원형 아이콘 → 드래그 · 밖으로 빼면 사라짐 → '비 오는데 어디로 갈까요?'"
  "🫧 플로팅 대기 아이콘 설정 토글 + 안드로이드 네이티브 서비스"

검사하는 것
  ① 정적 — 금고 4칸 마크업 · 일자별 호텔 탭/사진 버튼 · 입국서류 칸 · 전체화면 스와이프 뷰어 · 비 원형 아이콘/시트 · 설정 토글
  ② 정적 — JS 블록(AI 비전 추출·자동 연동·지오코딩 캐싱·스와이프·드래그-아웃·플로팅 토글) · 7개 국어 사전
  ③ 정적 — AndroidManifest(SYSTEM_ALERT_WINDOW·FOREGROUND_SERVICE(_SPECIAL_USE)·서비스) · FloatingBubbleService.kt · MainActivity JsBridge
  ④ 실행 — 일자별 호텔 탭(추가·선택·삭제) · AI 사진 인식 채움/저장 · 체크인 없으면 빈 날짜 · 오늘 숙소/좌표 캐싱 연동
  ⑤ 실행 — 입국서류 AI 제목·메모 → IndexedDB · 전체화면 뷰어 순서/스와이프/카운트/삭제
  ⑥ 실행 — 비 원형 아이콘 표시·드래그·화면 밖 제거 · 어디로 갈까요 시트(호텔/식당/카페 → 택시/지도)
  ⑦ 실행 — 플로팅 토글: 웹 안내 토스트 · Android 다리 호출/권한 안내 · 켜짐/꺼짐 상태
  ⑧ 버전(171 / 1.7.1) · index.html == assets/index.html · 문법

  python3 tests/v171_vault_rain_bubble.py [index.html 경로]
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

fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-38s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-38s %s' % (name, detail))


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


LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']

print('\n[① 정적 — 금고 4칸 · 일자별 호텔 탭 · 입국서류 · 전체화면 뷰어]')
VAULT_MK = block('<!-- ==== v169 🔒 오프라인 서류 금고 (PRO)', '<!-- ==== /v169 🔒 오프라인 서류 금고 ==== -->')
VIEW_MK = block('<!-- ==== v171 🪪 전체화면 좌우 스와이프 서류 뷰어', '<!-- ==== /v171 🪪 전체화면 스와이프 서류 뷰어 ==== -->')
RAIN_MK = block('<!-- ==== v171 ⛈️ 비 원형 아이콘', '<!-- ==== /v171 ⛈️ 비 원형 아이콘 ==== -->')
# v173: 일자별 호텔·항공권·입국서류 칸은 입국신고서(#entryModal) 안으로 옮겼다
ENTRY_MK = block('<div id="entryModal" class="p168modal" hidden>', '<!-- ==== /v168 🛂 입국신고서 · 숙소복사 ==== -->')
JS_V171 = block('/* ==== v171 🗂️ 서류 금고 4칸', '/* ==== /v171 🗂️ 서류 금고 4칸')

check('js_v171_block', len(JS_V171) > 15000, 'v171 스크립트 블록 %d 바이트' % len(JS_V171))
# v173: 옛 4칸 머리줄은 없어졌다 (금고=여권 / 입국신고서=호텔·항공권·입국서류)
for label in ['① 🛂 여권 사진', '② 🎫 항공권(E-티켓)', '③ 🛂 입국심사 서류(QR/문서)', '④ 🗓️ 일자별 호텔']:
    check('mk_section_gone_' + label[0], label not in VAULT_MK, label + ' 옛 머리줄 없음')
# v173: 금고는 여권만 — 일자별 호텔·항공권·입국서류는 입국신고서(#entryModal) 안으로 옮겼다
check('mk_section_vault_pass', 'id="vaultCardPass"' in VAULT_MK and 'id="vaultPassportCamBtn"' in VAULT_MK
      and 'id="vaultPassSaveBtn"' in VAULT_MK and '📷 여권 사진 찍기' in VAULT_MK
      and '🖼️ 사진 불러오기' in VAULT_MK and 'id="vaultPassNo"' in VAULT_MK and 'id="vaultPassExp"' in VAULT_MK,
      '금고 = 여권 사진·정보 (찍기/불러오기 따로 · 여권번호·만료일 칸)')
check('mk_vault_only_passport', 'id="vaultDayTabs"' not in VAULT_MK and 'id="vaultEticketImg"' not in VAULT_MK
      and 'id="vaultEntryDocsList"' not in VAULT_MK and 'id="vaultToday"' not in VAULT_MK,
      '금고에는 호텔·항공권·입국서류 칸이 없다')
check('mk_vault_go_entry', 'id="vaultGoEntryBtn"' in VAULT_MK, '금고 → 입국신고서·서류 열기 버튼')
check('mk_day_tabs', 'id="vaultDayTabs"' in ENTRY_MK and 'id="vaultDayPhotoInput"' in ENTRY_MK
      and 'id="vaultDayPhotoBtn"' in ENTRY_MK and '📷 사진 등록' in ENTRY_MK,
      '입국신고서 안 일차 탭 + 사진 등록 버튼')
check('mk_price_field', 'id="vaultHPrice"' in ENTRY_MK and '결제 가격 (예: THB 2,450)' in ENTRY_MK,
      '결제 가격 입력칸 (입국신고서 안)')
check('mk_entry_docs', 'id="vaultEntryDocsList"' in ENTRY_MK and 'id="vaultEntryDocInput"' in ENTRY_MK
      and 'id="vaultEntryDocPickBtn"' in ENTRY_MK and '📷/🖼️ QR·문서 올리기' in ENTRY_MK,
      '입국심사 서류 QR/문서 칸 (v174: 📷/🖼️ 올리기)')
check('mk_entry_viewer_btn', 'id="entryViewerBtn"' in ENTRY_MK and '🪪 입국·체크인 서류 한 번에 보기' in ENTRY_MK,
      '입국신고서 안 한 번에 보기 버튼')
check('mk_ticket_cam', 'id="vaultEticketCam"' in ENTRY_MK and 'capture="environment"' in ENTRY_MK
      and 'id="vaultEticketCamBtn"' in ENTRY_MK and '📷 종이 항공권 사진 찍기' in ENTRY_MK
      and 'id="vaultEticketPickBtn"' in ENTRY_MK and '🖼️ E-티켓 불러오기' in ENTRY_MK,
      '항공권 — 종이 촬영 / E-티켓 불러오기 따로')
check('mk_ticket_fields', all(('id="%s"' % x) in ENTRY_MK for x in
      ['v173TicketNo', 'v173TicketDate', 'v173TicketFrom', 'v173TicketTo', 'v173TicketSaveBtn']),
      '편명·날짜·출발·도착 칸')
check('mk_vault_keep_v169', all(x in ENTRY_MK for x in ['id="vaultToday"',
      'id="vaultHotelAddBtn"', 'id="vaultHVoucherInput"']) and 'id="vaultAllBtn"' in VAULT_MK
      and 'id="vaultPassportImg"' in VAULT_MK,
      'v169 기능·id 유지 (자리만 이동)')
check('mk_viewer', 'id="v171Viewer"' in VIEW_MK and 'id="v171ViewClose"' in VIEW_MK and '✕ 닫기' in VIEW_MK
      and 'id="v171ViewDel"' in VIEW_MK and '🗑️ 삭제' in VIEW_MK and 'id="v171ViewCount"' in VIEW_MK
      and '1 / 4' in VIEW_MK and 'id="v171ViewPrev"' in VIEW_MK and 'id="v171ViewNext"' in VIEW_MK,
      '전체화면 뷰어 · 1 / 4 · 닫기/삭제 · 좌우 버튼')
sl_order = [VIEW_MK.find('id="v171SlidePassLabel"'), VIEW_MK.find('id="v171SlideEntryLabel"'),
            VIEW_MK.find('id="v171SlideTicketLabel"'), VIEW_MK.find('id="v171SlideHotelLabel"')]
check('mk_viewer_slides', all(x >= 0 for x in sl_order) and sl_order == sorted(sl_order)
      and 'id="v171Slide0"' in VIEW_MK and 'id="v171Slide1"' in VIEW_MK
      and 'id="v171Slide2"' in VIEW_MK and 'id="v171Slide3"' in VIEW_MK,
      'v173 순서: 여권 → 입국심사 서류 → 항공권 → 1일차 호텔')
check('mk_viewer_order_ids', VIEW_MK.find('id="v171SlideEntryImg"') < VIEW_MK.find('id="v171SlideTicketImg"'),
      '2번째 칸이 입국서류, 3번째 칸이 항공권')
check('mk_viewer_hotel_day1', '4 · 🏨 1일차 호텔 정보' in VIEW_MK, '4번째 = 1일차 호텔 한 장')
check('mk_viewer_pass_info', 'id="v171SlidePassInfo"' in VIEW_MK and 'id="v171SlideTicketInfo"' in VIEW_MK,
      '여권·항공권 정보 줄')
css_view = block('#v171Viewer{', '}', CSS.find('#v171Viewer{'))
check('css_viewer_fullscreen', 'width:100vw' in css_view and 'height:100dvh' in css_view and 'position:fixed' in css_view,
      '100vw × 100dvh 전체화면')
check('mk_rain_icon', 'id="rainFloatIcon"' in RAIN_MK and '⛈️' in RAIN_MK, '왼쪽 위 원형 비 아이콘')
css_rain = block('#rainFloatIcon{', '}', CSS.find('#rainFloatIcon{'))
check('css_rain_circle', 'border-radius:50%' in css_rain and 'position:fixed' in css_rain
      and 'opacity:' in css_rain and 'touch-action:none' in css_rain, '투명 원형 · 드래그 가능')
check('mk_rain_where', 'id="rainWhereModal"' in RAIN_MK and '비 오는데 어디로 갈까요?' in RAIN_MK
      and '🏨 호텔로 돌아가기' in RAIN_MK and '🍽️ 주변 식당·카페 가기' in RAIN_MK,
      '비 오는데 어디로 갈까요? 시트')
check('mk_rain_where_steps', 'id="rainWhereRestBtn"' in RAIN_MK and '🍽️ 식당' in RAIN_MK
      and 'id="rainWhereCafeBtn"' in RAIN_MK and '☕ 카페' in RAIN_MK
      and 'id="rainWhereTaxiBtn"' in RAIN_MK and '🚕 택시 호출' in RAIN_MK
      and 'id="rainWhereMapBtn"' in RAIN_MK and '🗺️ 지도 보기' in RAIN_MK,
      '식당/카페 → 택시 호출/지도 보기')
check('mk_bubble_toggle', 'id="floatingBubbleBtn"' in html
      and '🫧 플로팅 대기 아이콘 (다른 앱 위에서도 띄우기)' in html and 'id="floatingBubbleDesc"' in html,
      '설정 화면 토글')
check('mk_notice_v171', 'June bee v171 업데이트' in html and 'June bee v170 업데이트' in html, '공지 v171 + v170 유지')

print('\n[② 정적 — JS · AI 추출 · 자동 연동 · 7개 국어]')
check('js_extract_hotel', 'function v171ExtractHotel' in JS_V171 and 'callAiProvider(prompt, dataUrl' in JS_V171
      and 'checkin' in JS_V171 and 'price' in JS_V171 and 'THB 2,450' in JS_V171,
      'AI 비전 — 호텔명·주소·전화·체크인·결제 가격')
check('js_extract_entry', 'function v171ExtractEntry' in JS_V171 and '태국 TDAC QR' in JS_V171
      and 'Visit Japan Web QR' in JS_V171, '입국서류 제목·메모 AI 인식 (TDAC/VJW)')
check('js_day_photo_flow', 'function v171DayPhotoFile' in JS_V171 and 'function v171DayAutoSave' in JS_V171
      and 'function v171FillHotelForm' in JS_V171, '사진 → 채움 → 자동 저장')
check('js_checkin_rule', 'checkin' in func_src(JS_V171, 'v171FillHotelForm')
      and "setv('vaultHDate', (info && info.checkin) ? info.checkin : '')" in func_src(JS_V171, 'v171FillHotelForm'),
      '체크인 날짜 보일 때만 채우고 없으면 비움')
check('js_geocode_cache', 'function v171GeocodeHotel' in JS_V171 and 'jbTaxiGeocode' in JS_V171
      and 'v169HotelSave({ id:id, lat:Number(g.lat), lon:Number(g.lon) })' in JS_V171
      and 'v169ApplyLodging' in JS_V171, '온라인 지오코딩 좌표 캐싱 → 숙소 연동')
check('js_auto_link', 'v169ApplyToday' in func_src(JS_V171, 'v171AfterHotelSave')
      and 'v169ApplyLodging' in JS_V171, 'jb168_lodging_v1 · 막차·택시·지도 자동 연동')
check('js_viewer_gate', "jbRequirePro('vault')" in func_src(JS_V171, 'v171ViewerOpen'), 'PRO 게이트')
check('js_viewer_swipe', 'touchstart' in JS_V171 and 'touchend' in JS_V171 and 'Math.abs(dx) > 40' in JS_V171
      and 'v171ViewerGo(dx < 0 ? 1 : -1)' in JS_V171, '좌우 터치 스와이프')
check('js_viewer_del', 'function v171ViewerDelete' in JS_V171 and "v169ImgDelete('passport')" in JS_V171
      and "v169ImgDelete('eticket')" in JS_V171 and 'v171EntryDel' in JS_V171 and "v169ImgDel('voucher:'" in JS_V171,
      '현재 보는 서류 삭제 → IndexedDB/메타 반영')
check('js_rain_after_5s', "typeof v171RainIconShow === 'function') v171RainIconShow()" in html
      and 'rainBannerShow(5000)' in html, '배너 5초 뒤 원형 아이콘으로')
check('js_rain_drag_out', 'function v171RainOutOfBounds' in JS_V171 and 'function v171RainDragEnd' in JS_V171
      and "v171RainIconHide();" in func_src(JS_V171, 'v171RainDragEnd') and '? 8 : th' in func_src(JS_V171, 'v171RainOutOfBounds'),
      '드래그 이동 · 화면 밖 임계값(8px) 초과 시 제거')
check('js_rain_actions', 'function v171RainAct' in JS_V171 and 'v169TaxiHere()' in JS_V171 and 'v169MapHere()' in JS_V171
      and "'+near+me'" in JS_V171 and "'cafe' : 'restaurant'" in JS_V171, '호텔→택시/지도 · 주변 식당/카페→택시/지도')
check('js_bubble_web_toast', 'function v171BubbleToggle' in JS_V171
      and '안드로이드 APK 전용 기능이에요' in func_src(JS_V171, 'v171BubbleToggle')
      and 'setFloatingBubbleEnabled' in JS_V171, '웹 안내 토스트 · Android 다리 호출')
check('js_native_bridge', 'Native.setFloatingBubbleEnabled = function' in html
      and 'Native.isFloatingBubbleEnabled = function' in html, 'Native 래퍼에 플로팅 메서드')

dict_part = block('var V160_T = {', '  };\n  var V160_LANGS', html.find('var V160_T = {'))


def _langs(key):
    m = re.search(r'\n    %s:\{([^\n]*)\}' % key, dict_part)
    if not m:
        return {}
    return dict((L, (re.search(r'(?:^|, )%s:(.*?)(?=, (?:%s):|$)' % (L, '|'.join(LANGS)), m.group(1)) or [None, ''])[1].strip())
                for L in LANGS)


NEW_KEYS = ['vaultEntryDocsHead', 'v171PhotoRegBtn', 'v171EntryPickBtn', 'v171EntryNote', 'v171HPricePh',
            'v171DayPhotoNote', 'v171Reading', 'v171ReadDone', 'v171ReadFail', 'v171EntryEmpty', 'v171EntryDocTitle',
            'v171DayAdd', 'v171DayDelTip', 'v171EmptyDoc', 'v171ViewHint', 'v171SlidePass', 'v171SlideTicket',
            'v171SlideEntry', 'v171SlideHotel', 'v171RainWhereTitle', 'v171RainWhereHint', 'v171RainHotelBtn',
            'v171RainFoodBtn', 'v171RainRestBtn', 'v171RainCafeBtn', 'v171RainTaxiBtn', 'v171RainMapBtn',
            'v171RainBackBtn', 'v171RainHotelHint', 'v171RainNearHint', 'v171RainRestHint', 'v171RainCafeHint',
            'v171RainRestWord', 'v171RainCafeWord', 'v171RainPickKind', 'v171BubbleBtnOn', 'v171BubbleBtnOff',
            'v171BubbleDesc', 'v171BubbleWebOnly', 'v171BubbleNeedPerm', 'v171BubbleOn', 'v171BubbleOff']
bad_i18n = [k for k in NEW_KEYS if len(_langs(k)) != 7 or not all(_langs(k).get(L) for L in LANGS)]
check('i18n_new_keys_7', not bad_i18n, '%d개 새 문구 × 7개 국어' % len(NEW_KEYS))
bad_ko = [k for k in NEW_KEYS if any(re.search(r'[가-힣]', _langs(k).get(L, '')) for L in LANGS[1:])]
check('i18n_no_hangul_other', not bad_ko, '다른 6개 국어에 한글 없음')
for k in ['vaultEntryDocsHead', 'vaultAllNote']:
    v = _langs(k)
    check('i18n_' + k, len(v) == 7 and all(v.get(L) for L in LANGS), k)
check('applier_hook', "'v171ApplyLang'" in html and 'window.v171ApplyLang = v171ApplyLang' in html,
      '화면 언어를 바꾸면 v171ApplyLang 도 다시 칠한다')

print('\n[③ 정적 — AndroidManifest · FloatingBubbleService.kt · MainActivity]')
MAN = open(os.path.join(ROOT, 'android', 'app', 'src', 'main', 'AndroidManifest.xml'), encoding='utf-8').read()
KTS = open(os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice',
                        'MainActivity.kt'), encoding='utf-8').read()
FBS_PATH = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice',
                        'FloatingBubbleService.kt')
FBS = open(FBS_PATH, encoding='utf-8').read() if os.path.exists(FBS_PATH) else ''
check('man_overlay_perm', 'android.permission.SYSTEM_ALERT_WINDOW' in MAN, 'SYSTEM_ALERT_WINDOW')
check('man_fg_service', 'android.permission.FOREGROUND_SERVICE' in MAN
      and 'android.permission.FOREGROUND_SERVICE_SPECIAL_USE' in MAN, 'FOREGROUND_SERVICE · SPECIAL_USE')
check('man_service_decl', '.FloatingBubbleService' in MAN and 'foregroundServiceType="specialUse"' in MAN
      and 'PROPERTY_SPECIAL_USE_FGS_SUBTYPE' in MAN, '서비스 선언')
check('kts_bridge_methods', 'fun setFloatingBubbleEnabled(enabled: Boolean): Boolean' in KTS
      and 'fun isFloatingBubbleEnabled(): Boolean' in KTS and 'fun hasFloatingBubblePermission(): Boolean' in KTS
      and '@JavascriptInterface' in KTS, 'JsBridge set/isFloatingBubbleEnabled')
check('kts_overlay_request', 'Settings.ACTION_MANAGE_OVERLAY_PERMISSION' in KTS
      and 'FloatingBubbleService.canDraw' in KTS and 'FloatingBubbleService.start' in KTS
      and 'syncFloatingBubble' in KTS, '권한 요청 · onResume 동기화')
check('fbs_exists', len(FBS) > 2000, 'FloatingBubbleService.kt')
check('fbs_overlay_window', 'TYPE_APPLICATION_OVERLAY' in FBS and 'FLAG_NOT_FOCUSABLE' in FBS
      and 'addView(root, p)' in FBS and 'updateViewLayout' in FBS, '오버레이 창 · 드래그 이동 (v178: PRO 배지 담은 root)')
check('fbs_tap_open_main', 'MainActivity::class.java' in FBS and 'startActivity(i)' in FBS
      and 'FLAG_ACTIVITY_NEW_TASK' in FBS and 'onBubbleTouch' in FBS, '톡 누르면 MainActivity 전면')
check('fbs_drop_stop', 'stopSelf()' in FBS and 'dropInsideClose' in FBS and 'margin' in FBS
      and 'ACTION_UP' in FBS, '화면 밖/하단 닫기 영역 → 서비스 종료')
check('fbs_foreground', 'startForeground(NOTIF_ID, n, ServiceInfo.FOREGROUND_SERVICE_TYPE_SPECIAL_USE)' in FBS
      and 'NotificationChannel' in FBS, '포그라운드 서비스 알림')

print('\n[④ 실행 검사 (quickjs — 진짜 IndexedDB 흉내)]')
UI_SRC = block('  var V160_T = {', '  function v160ApplyExtraUi(){')[:-len('  function v160ApplyExtraUi(){')]
JS169 = block('/* ==== v169 🔒 오프라인 서류 금고 · ⭐ 평점 4.5+ 주변 (PRO) ====',
              '/* ==== /v169 🔒 서류 금고 · ⭐ 평점 4.5+ 주변 ==== */')

HARNESS = r'''
var __els = {}, __toasts = [], __copied = [], __opened = [], __maps = [], __taxiOpen = [], __trainOpen = [];
var __lastSet = null, __prefs = [], __proCalls = [], __timers = [], __tid = 1, __geoReqs = [];
function mkEl(id){
  var e = { id:id, textContent:'', innerHTML:'', hidden:false, value:'', src:'', placeholder:'', style:{}, files:null,
    _cls:{}, _listeners:{}, _attrs:{},
    classList:{ add:function(c){ e._cls[c]=1; }, remove:function(c){ delete e._cls[c]; }, contains:function(c){ return !!e._cls[c]; }, toggle:function(c,f){ if(f===undefined) f=!e._cls[c]; if(f) e._cls[c]=1; else delete e._cls[c]; return !!f; } },
    addEventListener:function(t, fn){ (e._listeners[t] = e._listeners[t] || []).push(fn); },
    removeEventListener:function(){},
    getAttribute:function(k){ return (e._attrs && e._attrs[k] != null) ? e._attrs[k] : null; },
    setAttribute:function(k, v){ e._attrs[k] = String(v); },
    getBoundingClientRect:function(){ var l = parseFloat(e.style.left), t = parseFloat(e.style.top);
      return { left:(isFinite(l)?l:0), top:(isFinite(t)?t:0), width:46, height:46 }; },
    click:function(){ var l = e._listeners['click'] || []; for(var i=0;i<l.length;i++) l[i]({ target:e }); return true; },
    parentNode:null };
  __els[id] = e; return e;
}
var IDS = ['hubVaultBtn','hubPlacesBtn','vaultModal','vaultTitle','vaultSafeNote','vaultSafeTx','vaultCloseTop','vaultCloseBtn',
 'vaultAllBtn','vaultAllNote','vaultToday','vaultTodayTag','vaultHotels','vaultPassportImg','vaultPassportNote','vaultPassportInput',
 'vaultPassportPickBtn','vaultPassportViewBtn','vaultPassportDelBtn','vaultEticketImg','vaultEticketNote','vaultEticketInput',
 'vaultEticketPickBtn','vaultEticketViewBtn','vaultEticketDelBtn','vaultHDay','vaultHDate','vaultHName','vaultHAddr','vaultHPhone',
 'vaultHPrice','vaultHVoucherInput','vaultHVoucherNote','vaultHVoucherPickBtn','vaultHotelAddBtn','vaultDayHint',
 'vaultDayTabs','vaultDayPhotoBtn','vaultDayPhotoNote','vaultDayPhotoInput','vaultEntryDocsList','vaultEntryDocInput',
 'vaultEntryDocPickBtn','vaultEntryDocNote','vaultEntryDocsHead','vaultPassportHead','vaultEticketHead','vaultHotelsHead',
 'vaultAllModal','vaultAllTitle','vaultAllCloseTop','vaultAllCloseBtn','allPassportImg','allPassportNote','allHotelHead',
 'allHotelDay','allHotelName','allHotelAddr','allHotelPhone','allHotelCopyBtn','allHotelPhoneCopyBtn','allHotelVoucher',
 'allHotelTaxiBtn','allHotelMapBtn','allHotelTrainBtn','allEticketImg','allEticketNote',
 'placesModal','placesTitle','placesHint','placesFoodBtn','placesHotelBtn','placesNote','placesCloseTop','placesCloseBtn','placesUrl',
 'rainFloatIcon','rainWhereModal','rainWhereTitle','rainWhereHint','rainWhereCloseTop','rainWhereStep1','rainWhereStep2',
 'rainWhereStep2Hint','rainWhereKindRow','rainWhereActRow','rainWhereHotelBtn','rainWhereFoodBtn','rainWhereRestBtn',
 'rainWhereCafeBtn','rainWhereTaxiBtn','rainWhereMapBtn','rainWhereBackBtn',
 'v171Viewer','v171ViewClose','v171ViewCount','v171ViewDel','v171ViewStage','v171ViewPrev','v171ViewNext','v171ViewHint',
 'v171ViewDots','v171Slide0','v171Slide1','v171Slide2','v171Slide3',
 'v171SlidePassLabel','v171SlideTicketLabel','v171SlideEntryLabel','v171SlideHotelLabel',
 'v171SlidePassImg','v171SlidePassNone','v171SlideTicketImg','v171SlideTicketNone',
 'v171SlideEntryImg','v171SlideEntryNone','v171SlideEntryTitle','v171SlideHotelImg','v171SlideHotelNone','v171SlideHotelName',
 'floatingBubbleBtn','floatingBubbleDesc'];
for(var i = 0; i < IDS.length; i++){ var _e = mkEl(IDS[i]); if(/Modal$/.test(IDS[i]) || /^v171Viewer$/.test(IDS[i]) || /^vault/.test(IDS[i]) && /Input$/.test(IDS[i])) _e.hidden = true; }
E('rainFloatIcon').hidden = true; E('rainWhereModal').hidden = true; E('v171Viewer').hidden = true;
function E(id){ return __els[id]; }
function $(id){ return __els[id] || null; }
var document = { getElementById:function(id){ return __els[id] || null; },
  body:{ classList:{ add:function(){}, remove:function(){} } },
  addEventListener:function(){}, createElement:function(){ return mkEl('tmp'); } };
function v168El(id){ return document.getElementById(id); }
var window = { innerWidth:360, innerHeight:640,
  jbTaxi:{ setLast:function(e){ __lastSet = e; return true; } } };
var uiLang = 'ko';

/* ---- 진짜 IndexedDB 흉내 (비동기 큐) ---- */
var __q = [], __stores = {};
function later(fn){ __q.push(fn); }
function flush(){ var g = 0; while(__q.length && g++ < 500){ var f = __q.shift(); try{ f(); }catch(e){} } return __q.length; }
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
var __ltTimer = null;
function aiOpenMap(q, z){ __maps.push(String(q)); return true; }
function v157MuteSpeech(){ return true; }
var __gate = { allow:true };
function jbRequirePro(f){ __proCalls.push(String(f)); return __gate.allow; }
function v168LodgingGet(){ try{ return JSON.parse(localStorage.getItem('jb168_lodging_v1') || '{}') || {}; }catch(e){ return {}; } }
function v168LodgingSave(o){ try{ localStorage.setItem('jb168_lodging_v1', JSON.stringify(o || {})); }catch(e){} return o; }
var __tripOrigin = null;
function jbTaxiOrigin(cb){ cb(__tripOrigin); }
var __geoPos = { lat:13.7563, lon:100.5018 };
var navigator = { geolocation:{ getCurrentPosition:function(ok, err){ if(__geoPos) ok({ coords:{ latitude:__geoPos.lat, longitude:__geoPos.lon } }); else if(err) err({ code:1 }); }, onLine:true } };
function setTimeout(fn, ms){ __timers.push({ id:__tid, fn:fn, ms:Number(ms) }); return __tid++; }
function clearTimeout(id){ for(var i=0;i<__timers.length;i++) if(__timers[i].id===id) __timers[i].done = true; }
function setInterval(fn, ms){ return __tid++; }
function clearInterval(){ }
function mkTarget(attrs){ return { getAttribute:function(k){ return (attrs && attrs[k] != null) ? String(attrs[k]) : null; }, parentNode:null }; }
function resizePhoto(file, x, o){ return { then:function(ok){ ok({ dataUrl: String(file && file.__dataUrl || 'data:image/jpeg;base64,FOTO') }); } }; }
/* AI 목 응답 — callAiProvider(prompt, dataUrl, opts) */
var __aiQueue = [], __aiCalls = [];
function callAiProvider(prompt, img, opts){
  __aiCalls.push({ prompt:String(prompt || ''), img:String(img || ''), opts:opts || {} });
  var raw = __aiQueue.length ? __aiQueue.shift() : '{}';
  return { then:function(ok, fail){
    if(raw === '__FAIL__'){ if(fail) fail(new Error('ai_fail')); }
    else if(ok) ok(raw);
    return { then:function(){} };
  } };
}
var out = {};
'''

TEST_JS = r'''
/* ---- ④ 일자별 호텔 탭 · AI 자동 인식 ---- */
__gate.allow = true;
out.vault_open = vaultOpen();
out.modal_open = E('vaultModal').hidden === false;
out.tab_html = E('vaultDayTabs').innerHTML;
out.day_count0 = v171DayCount();
out.day_add = v171DayAdd();
out.tab_html2 = E('vaultDayTabs').innerHTML;
out.selected_after_add = v171SelDay;
/* 사진 → AI 추출 → 입력칸 채움 → 자동 저장 */
__aiQueue = [JSON.stringify({ name:'Grande Centre Point Sukhumvit 55', addr:'300 Sukhumvit Rd, Khlong Tan, Bangkok',
  phone:'+66 2 123 4567', checkin:'2027-03-01', price:'THB 2,450', currency:'THB', amount:'2450' })];
var f1 = { name:'agoda.png', type:'image/png', __dataUrl:'data:image/png;base64,VOUCHER1' };
v171SelectDay(1);
out.photo_ret = v171DayPhotoFile(f1);
out.ai_prompt = __aiCalls[0].prompt;
out.ai_img = __aiCalls[0].img;
out.form_name = E('vaultHName').value;
out.form_addr = E('vaultHAddr').value;
out.form_phone = E('vaultHPhone').value;
out.form_date = E('vaultHDate').value;
out.form_price = E('vaultHPrice').value;
flush();
var hd1 = v171HotelOfDay(1);
out.h1_saved = hd1;
out.h1_voucher_idb = __stores['files'] && __stores['files']['voucher:' + (hd1 && hd1.id)] ? 'yes' : 'no';
out.meta_after_ai = JSON.parse(localStorage.getItem('jb169_vault_meta_v1'));
out.lodg_after_ai = JSON.parse(localStorage.getItem('jb168_lodging_v1') || '{}');
/* 채워진 값으로 v169HotelAdd 로 저장해도 price 가 남는다 */
out.h1_price = hd1 ? hd1.price : '';
out.h1_hasv = hd1 ? hd1.hasVoucher : false;

/* 체크인 날짜가 없는 사진 — 날짜는 비고 일차 순서 유지 */
__aiQueue = [JSON.stringify({ name:'Hotel Two', addr:'2 Silom Rd, Bangkok', phone:'', checkin:'', price:'' })];
var f2 = { name:'agoda2.png', type:'image/png', __dataUrl:'data:image/png;base64,VOUCHER2' };
v171SelectDay(2);
v171DayPhotoFile(f2);
flush();
var hd2 = v171HotelOfDay(2);
out.h2_name = hd2 ? hd2.name : '';
out.h2_date = hd2 ? (hd2.date || '') : 'x';
out.h2_day = hd2 ? hd2.day : 0;
out.form_date2 = E('vaultHDate').value;

/* AI 실패 → 사진은 저장 대기, 직접 입력 안내 */
__aiQueue = ['__FAIL__'];
v171SelectDay(2);
v171DayPhotoFile({ name:'fail.jpg', type:'image/jpeg', __dataUrl:'data:image/jpeg;base64,FAILPIC' });
flush();
out.fail_note = E('vaultDayPhotoNote').textContent;
out.fail_pending = !!(typeof jb169PendingVoucher !== 'undefined' && jb169PendingVoucher && jb169PendingVoucher.dataUrl);

/* 일차 삭제 — 2일차 숙소와 탭이 사라진다 */
out.day_del = v171DayDel(2);
out.day_count_after_del = v171DayCount();
out.h2_gone = v171HotelOfDay(2) === null;

/* 지오코딩 좌표 캐싱 — v171GeocodeHotel 이 jbTaxiGeocode 콜백을 받으면 숙소에 lat/lon */
var __geoQ = null;
function jbTaxiGeocode(q, cb){ __geoQ = { q:String(q || ''), cb:cb }; }
var hcur = v171HotelOfDay(1);
out.geo_call = v171GeocodeHotel(hcur);
out.geo_q = __geoQ ? __geoQ.q : '';
if(__geoQ) __geoQ.cb({ lat:13.7373, lon:100.5604, name:'Grande Centre Point' });
var hgeo = v171HotelOfDay(1);
out.geo_lat = hgeo ? hgeo.lat : null;
out.geo_lon = hgeo ? hgeo.lon : null;
out.geo_lodg = JSON.parse(localStorage.getItem('jb168_lodging_v1') || '{}');
out.geo_cached_skip = v171GeocodeHotel(hgeo);   /* 이미 좌표 있으면 다시 안 부른다 */

/* ---- ⑤ 입국심사 서류(QR/문서) ---- */
__aiQueue = [JSON.stringify({ title:'태국 TDAC QR', note:'공항 입국심사에서 보여 주세요' })];
var qid = v171EntryAdd('data:image/png;base64,QRIMG', 'tdac.png', 'image/png');
flush();
var elist = v171EntryList();
out.entry_id = qid;
out.entry_len = elist.length;
out.entry_title = elist[0] ? elist[0].title : '';
out.entry_note = elist[0] ? elist[0].note : '';
out.entry_idb = __stores['files'] && __stores['files']['entrydoc:' + qid] ? 'yes' : 'no';
out.entry_html = E('vaultEntryDocsList').innerHTML;
out.entry_ai_prompt = __aiCalls[__aiCalls.length - 1].prompt;

/* ---- ⑥ 전체화면 스와이프 뷰어 ---- */
v169ImgTaken('passport', 'data:image/jpeg;base64,PASS', 'passport.jpg', 'image/jpeg');
v169ImgTaken('eticket', 'data:image/jpeg;base64,TICKET', 'ticket.jpg', 'image/jpeg');
flush();
out.view_open = v171ViewerOpen(0);
out.view_modal = E('v171Viewer').hidden === false;
out.view_count0 = E('v171ViewCount').textContent;
out.slide0_hidden = E('v171Slide0').hidden;
out.slide1_hidden = E('v171Slide1').hidden;
out.view_pass_src = E('v171SlidePassImg').src;
/* 다음 버튼 */
E('v171ViewNext').click();
out.view_count1 = E('v171ViewCount').textContent;
out.slide1_shown = E('v171Slide1').hidden === false;
out.view_entry1_src = E('v171SlideEntryImg').src;
out.view_ticket_src = E('v171SlideTicketImg').src;
/* 터치 스와이프 왼쪽으로 → 3번째(항공권) */
var stls = E('v171ViewStage')._listeners;
stls['touchstart'][0]({ touches:[{ clientX:320, clientY:200 }] });
stls['touchend'][0]({ changedTouches:[{ clientX:120, clientY:205 }] });
out.view_idx2 = v171ViewIdx;
out.view_count2 = E('v171ViewCount').textContent;
out.slide2_hidden = E('v171Slide2').hidden;
out.ticket_slide_src = E('v171SlideTicketImg').src;
/* 다시 왼쪽 스와이프 → 4번째(오늘 숙소 바우처) */
stls['touchstart'][0]({ touches:[{ clientX:320, clientY:200 }] });
stls['touchend'][0]({ changedTouches:[{ clientX:120, clientY:205 }] });
out.view_count3 = E('v171ViewCount').textContent;
out.slide3_hidden = E('v171Slide3').hidden;
out.view_voucher_src = E('v171SlideHotelImg').src;
out.view_hotel_name = E('v171SlideHotelName').textContent;
/* 삭제 — 현재(4번째) 숙소 바우처 삭제 */
E('v171ViewDel').click();
flush();
out.voucher_after_del = v171HotelOfDay(1) ? !!v171HotelOfDay(1).hasVoucher : null;
out.voucher_idb_after = __stores['files'] && __stores['files']['voucher:' + (v171HotelOfDay(1) ? v171HotelOfDay(1).id : '')] ? 'yes' : 'no';
/* 3번째(항공권)로 가서 삭제 (v173 순서) */
v171ViewerGo(-1);
out.idx_before_ticket_del = v171ViewIdx;
E('v171ViewDel').click();
flush();
out.ticket_meta_after = v169MetaGet().eticket.has;
/* 입국서류 삭제 */
v171ViewerGo(-1);
out.idx_before_entry_del = v171ViewIdx;
out.entry_before_del = v171EntryList().length;
E('v171ViewDel').click();
flush();
out.entry_after_del = v171EntryList().length;
out.entry_idb_after = __stores['files'] && __stores['files']['entrydoc:' + qid] ? 'yes' : 'no';
/* 닫기 */
E('v171ViewClose').click();
out.viewer_closed = E('v171Viewer').hidden;
/* PRO 잠금 */
__gate.allow = false;
out.viewer_blocked = v171ViewerOpen(0);
out.viewer_blocked_feature = __proCalls[__proCalls.length - 1];
__gate.allow = true;

/* ---- ⑦ ⛈️ 비 원형 아이콘 · 드래그 · 화면 밖 제거 · 시트 ---- */
E('rainFloatIcon').style.left = '10px'; E('rainFloatIcon').style.top = '64px';
out.rain_show = v171RainIconShow();
out.rain_visible = E('rainFloatIcon').hidden === false;
out.rain_drag_start = v171RainDragStart(20, 80);
out.rain_drag_move = v171RainDragMove(90, 190);
out.rain_drag_end = v171RainDragEnd(90, 190);
out.rain_pos = E('rainFloatIcon').style.left + ',' + E('rainFloatIcon').style.top;
out.rain_visible_after_move = E('rainFloatIcon').hidden === false;
/* 화면 밖으로 끌어 빼면 사라진다 */
out.oob_true = v171RainOutOfBounds(350, 620, 360, 640);
out.oob_false = v171RainOutOfBounds(80, 140, 360, 640);
v171RainDragStart(90, 190);
v171RainDragMove(-40, 190);   /* center x = -17 → 밖 */
out.rain_drag_out = v171RainDragEnd(-40, 190);
out.rain_gone = E('rainFloatIcon').hidden === true;
/* 다시 띄우고 탭하면 시트 */
v171RainIconShow();
out.where_open = v171RainWhereOpen();
out.where_modal = E('rainWhereModal').hidden === false;
out.step1 = E('rainWhereStep1').hidden === false && E('rainWhereStep2').hidden === true;
/* 호텔로 돌아가기 → 택시 호출 */
v171RainChoose('hotel');
out.step2_hotel = E('rainWhereStep2').hidden === false;
out.hotel_actrow = E('rainWhereActRow').hidden === false;
out.hotel_kindrow = E('rainWhereKindRow').hidden === true;
__taxiOpen = []; __lastSet = null;
out.hotel_taxi = v171RainAct('taxi');
out.hotel_taxi_open = __taxiOpen.length;
out.hotel_taxi_set = __lastSet;
out.where_closed = E('rainWhereModal').hidden === true;
/* 주변 식당·카페 가기 → 식당/카페 → 지도 보기 (GPS) */
v171RainWhereOpen();
v171RainChoose('near');
out.near_kindrow = E('rainWhereKindRow').hidden === false;
out.near_actrow_hidden = E('rainWhereActRow').hidden === true;
out.no_kind_act = v171RainAct('map');
out.no_kind_toast = __toasts[__toasts.length - 1];
v171RainSetKind('cafe');
out.cafe_actrow = E('rainWhereActRow').hidden === false;
__opened = []; __geoPos = { lat:13.7563, lon:100.5018 };
out.near_map = v171RainAct('map');
out.near_map_url = __opened[0];
out.where_closed2 = E('rainWhereModal').hidden === true;
/* 식당 → 택시 호출 (GPS 좌표 목적지) */
v171RainWhereOpen();
v171RainChoose('near');
v171RainSetKind('rest');
__taxiOpen = []; __lastSet = null;
out.near_taxi = v171RainAct('taxi');
out.near_taxi_open = __taxiOpen.length;
out.near_taxi_place = __lastSet ? __lastSet.place : '';
out.near_taxi_addr = __lastSet ? __lastSet.addr : '';
/* 호텔로 돌아가기 → 지도 보기 */
v171RainWhereOpen(); v171RainChoose('hotel');
__maps = [];
out.hotel_map = v171RainAct('map');
out.hotel_map_q = __maps[0] || '';

/* ---- ⑧ 🫧 플로팅 대기 아이콘 토글 ---- */
out.web_avail = v171BubbleAvailable();
__toasts = [];
out.web_toggle = v171BubbleToggle();
out.web_toast = __toasts[__toasts.length - 1];
out.web_btn_txt = E('floatingBubbleBtn').textContent;
var __bub = { on:false, perm:true, calls:[] };
window.AndroidNative = { ok:true,
  setFloatingBubbleEnabled:function(v){ __bub.calls.push(!!v); __bub.on = !!v; return !!v; },
  isFloatingBubbleEnabled:function(){ return __bub.on && __bub.perm; },
  hasFloatingBubblePermission:function(){ return __bub.perm; } };
out.native_avail = v171BubbleAvailable();
__toasts = [];
out.toggle_on = v171BubbleToggle();
out.on_calls = __bub.calls.slice(0);
out.on_btn = E('floatingBubbleBtn').textContent;
out.on_state = v171BubbleOn();
__toasts = [];
out.toggle_off = v171BubbleToggle();
out.off_calls = __bub.calls.slice(0);
out.off_state = v171BubbleOn();
out.off_btn = E('floatingBubbleBtn').textContent;
/* 권한 없음 → 안내 토스트 */
__bub.on = false; __bub.perm = false; __toasts = [];
v171BubbleToggle();
out.perm_toast = __toasts[__toasts.length - 1];

/* ---- ⑨ 화면 언어(영어)로 갈아 끼우기 ---- */
window.AndroidNative = null;
uiLang = 'en';
v171ApplyLang();
out.en_where_title = E('rainWhereTitle').textContent;
out.en_day_tabs_have_eng = true;
uiLang = 'ko';
v171ApplyLang();
out.ko_where_title = E('rainWhereTitle').textContent;
out.ko_bubble_btn = E('floatingBubbleBtn').textContent;

JSON.stringify(out);
'''

JS = HARNESS + UI_SRC + JS169 + JS_V171 + TEST_JS
res = json.loads(quickjs.Context().eval(JS))

check('run_vault_open', res['vault_open'] is True and res['modal_open'] is True, '금고 열림')
check('run_day_tabs', '1일차' in res['tab_html'] and 'data-v171tabdel="1"' in res['tab_html']
      and 'vaultDayAddBtn' in res['tab_html'], '1일차 탭 + 삭제 + 추가 버튼')
check('run_day_default3', res['day_count0'] == 3 and '3일차' in res['tab_html'],
      '처음 열면 1일차·2일차·3일차 탭이 기본 (v173)')
check('run_day_add', res['day_add'] == 4 and '4일차' in res['tab_html2']
      and res['selected_after_add'] == 4, '+ 추가 → 4일차 탭 · 선택')
check('run_ai_photo', res['photo_ret'] is True
      and 'hotel booking voucher' in res['ai_prompt'] and 'checkin' in res['ai_prompt']
      and 'price' in res['ai_prompt'] and res['ai_img'].startswith('data:image/png'),
      'AI 비전 프롬프트 · 사진 전달')
check('run_ai_form', res['form_name'] == 'Grande Centre Point Sukhumvit 55'
      and res['form_addr'] == '300 Sukhumvit Rd, Khlong Tan, Bangkok' and res['form_phone'] == '+66 2 123 4567'
      and res['form_date'] == '2027-03-01' and res['form_price'] == 'THB 2,450', '입력칸 5개 자동 채움')
check('run_ai_saved', res['h1_saved'] and res['h1_saved'].get('name') == 'Grande Centre Point Sukhumvit 55'
      and res['h1_price'] == 'THB 2,450' and res['h1_hasv'] is True and res['h1_voucher_idb'] == 'yes'
      and res['h1_saved'].get('day') == 1, '자동 저장 · 바우처 IndexedDB')
check('run_ai_lodg', res['lodg_after_ai'].get('name') == 'Grande Centre Point Sukhumvit 55'
      and res['lodg_after_ai'].get('addr') == '300 Sukhumvit Rd, Khlong Tan, Bangkok'
      and res['lodg_after_ai'].get('checkin') == '2027-03-01', 'jb168_lodging_v1 자동 연동')
check('run_no_checkin', res['h2_name'] == 'Hotel Two' and res['h2_date'] == '' and res['h2_day'] == 2
      and res['form_date2'] == '', '체크인 없으면 빈 날짜 · 2일차 순서 유지')
check('run_ai_fail', '직접 입력' in res['fail_note'] and res['fail_pending'] is True,
      'AI 실패 시 사진은 대기 · 수동 입력 안내')
check('run_day_del', res['day_del'] is True and res['day_count_after_del'] == 3 and res['h2_gone'] is True,
      '일차 삭제 → 숙소·탭 정리 (기본 3일차 중 2일차 삭제)')
check('run_geo_cache', res['geo_call'] is True and '300 Sukhumvit Rd' in res['geo_q']
      and res['geo_lat'] == 13.7373 and res['geo_lon'] == 100.5604
      and res['geo_lodg'].get('lat') == 13.7373 and res['geo_lodg'].get('lon') == 100.5604
      and res['geo_cached_skip'] is False, '지오코딩 좌표 캐싱 → jb168_lodging_v1 · 캐시되면 재요청 안 함')

check('run_entry_ai', res['entry_len'] == 1 and res['entry_title'] == '태국 TDAC QR'
      and res['entry_note'] == '공항 입국심사에서 보여 주세요' and res['entry_idb'] == 'yes'
      and '태국 TDAC QR' in res['entry_html'] and 'data-v171entrydel' in res['entry_html']
      and 'TDAC' in res['entry_ai_prompt'], '입국서류 AI 제목·메모 · IndexedDB')
check('run_viewer_open', res['view_open'] is True and res['view_modal'] is True
      and res['view_count0'] == '1 / 4' and res['slide0_hidden'] is False and res['slide1_hidden'] is True
      and res['view_pass_src'] == 'data:image/jpeg;base64,PASS', '뷰어 열림 · 1 / 4 · 여권')
check('run_viewer_next', res['view_count1'] == '2 / 4' and res['slide1_shown'] is True
      and res['view_entry1_src'] == 'data:image/png;base64,QRIMG', '다음 → 2 / 4 입국심사 서류 (v173)')
check('run_viewer_swipe', res['view_idx2'] == 2 and res['view_count2'] == '3 / 4'
      and res['slide2_hidden'] is False
      and res['ticket_slide_src'] == 'data:image/jpeg;base64,TICKET', '왼쪽 스와이프 → 3 / 4 항공권 (v173)')
check('run_viewer_swipe2', res['view_count3'] == '4 / 4' and res['slide3_hidden'] is False
      and res['view_voucher_src'] == 'data:image/png;base64,VOUCHER1'
      and 'Grande Centre Point' in res['view_hotel_name'], '4 / 4 오늘 숙소 바우처')
check('run_viewer_del_voucher', res['voucher_after_del'] is False and res['voucher_idb_after'] == 'no',
      '현재 숙소 바우처 삭제 → IndexedDB/메타')
check('run_viewer_del_ticket', res['ticket_meta_after'] is False, '항공권 삭제')
check('run_viewer_del_entry', res['entry_before_del'] == 1 and res['entry_after_del'] == 0
      and res['entry_idb_after'] == 'no', '입국서류 삭제')
check('run_viewer_close', res['viewer_closed'] is True, '✕ 닫기')
check('run_viewer_blocked', res['viewer_blocked'] is False and res['viewer_blocked_feature'] == 'vault', 'PRO 잠금')

check('run_rain_show', res['rain_show'] is True and res['rain_visible'] is True, '비 아이콘 표시')
check('run_rain_drag', res['rain_drag_start'] is True and res['rain_drag_move'] is True
      and res['rain_drag_end'] == 'moved' and res['rain_pos'] == '80px,174px'
      and res['rain_visible_after_move'] is True, '드래그 이동 · 남아 있음')
check('run_rain_oob', res['oob_true'] is True and res['oob_false'] is False
      and res['rain_drag_out'] == 'out' and res['rain_gone'] is True, '화면 밖으로 빼면 사라짐')
check('run_rain_where', res['where_open'] is True and res['where_modal'] is True and res['step1'] is True,
      '탭 → 비 오는데 어디로 갈까요?')
check('run_rain_hotel', res['step2_hotel'] is True and res['hotel_actrow'] is True and res['hotel_kindrow'] is True
      and res['hotel_taxi'] is True and res['hotel_taxi_open'] == 1 and res['where_closed'] is True
      and res['hotel_taxi_set'] and res['hotel_taxi_set'].get('addr') == '300 Sukhumvit Rd, Khlong Tan, Bangkok',
      '호텔로 돌아가기 → 🚕 택시 호출 (오늘 숙소)')
check('run_rain_near_flow', res['near_kindrow'] is True and res['near_actrow_hidden'] is True
      and res['no_kind_act'] is False and '골라' in res['no_kind_toast'] and res['cafe_actrow'] is True,
      '주변 식당·카페 → 식당/카페 먼저 선택')
check('run_rain_cafe_map', res['near_map'] is True
      and res['near_map_url'] == 'https://www.google.com/maps/search/cafe+near+me/@13.75630,100.50180,15z'
      and res['where_closed2'] is True, '☕ 카페 → 🗺️ 지도 보기 (GPS)')
check('run_rain_rest_taxi', res['near_taxi'] is True and res['near_taxi_open'] == 1
      and '식당' in res['near_taxi_place'] and res['near_taxi_addr'] == '13.75630,100.50180',
      '🍽️ 식당 → 🚕 택시 호출 (GPS 목적지)')
check('run_rain_hotel_map', res['hotel_map'] is True and res['hotel_map_q'] == '300 Sukhumvit Rd, Khlong Tan, Bangkok',
      '호텔로 돌아가기 → 🗺️ 지도 보기')

check('run_bubble_web', res['web_avail'] is False and res['web_toggle'] is False
      and res['web_toast'] == '안드로이드 APK 전용 기능이에요'
      and '플로팅 대기 아이콘 (다른 앱 위에서도 띄우기)' in res['web_btn_txt'],
      '웹: 안드로이드 APK 전용 기능 안내 토스트')
check('run_bubble_native', res['native_avail'] is True and res['toggle_on'] is True
      and res['on_calls'] == [True] and '켜짐' in res['on_btn'] and res['on_state'] is True
      and res['toggle_off'] is False and res['off_calls'] == [True, False]
      and res['off_state'] is False and '꺼짐' in res['off_btn'],
      'Android 다리: 켜기/끄기 호출 · 상태 표시')
check('run_bubble_perm', '권한' in res['perm_toast'], '권한 없으면 허용 안내')

check('run_lang_en', res['en_where_title'] == 'It is raining — where shall we go?'
      and not re.search(r'[가-힣]', res['en_where_title']), res['en_where_title'])
check('run_lang_ko', res['ko_where_title'] == '비 오는데 어디로 갈까요?'
      and res['ko_bubble_btn'] == '🫧 플로팅 대기 아이콘 (다른 앱 위에서도 띄우기) · 꺼짐', '한국어 복원')

print('\n[⑧ 문법 · 동기화 · 버전]')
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
check('ver_code', 'versionCode = 184' in gradle, 'versionCode 171')
check('ver_name', 'versionName = "1.8.4"' in gradle, 'versionName 1.7.1')
check('ver_footer', 'June bee Version 1.8.4' in html and 'June bee Version 1.7.0' not in html, '하단 June bee Version 1.8.4')

print('\n%d개 검사 · 실패 %d%s' % (checks[0], len(fails), (' — ' + ', '.join(fails)) if fails else ''))
if fails:
    sys.exit(1)
