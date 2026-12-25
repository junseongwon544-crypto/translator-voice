# -*- coding: utf-8 -*-
"""v178 검사 — ① 📷 카메라·🖼️ 앨범 번역을 번역기 첫 화면으로 (원문 자리에 번역을 얹기)
                  ② 책갈피(왼쪽 내리기 · 오른쪽 얇은 드래그 탭) · 좌우 스와이프 닫기
                  ③ 폰 뒤로 가기 — 열린 페이지만 닫기
                  ④ ⛈️ 비 아이콘 — 30분 전에 뜨고 비가 오면 사라진다 · 누르면 호텔로/식당 카페로
                  ⑤ 🫧 플로팅 대기 아이콘 — 기본 켜짐 · PRO · 꾹 눌러 끄기 · 첫 화면 토글
                  ⑥ 자동 대화 모드 — 지금 차례 언어 버튼 두근두근
                  ⑦ 지도 닫기 · 오늘 동선(tripCount) · 외부 링크 Boolean
                  ⑧ 자주 쓰는 말 접기 · 방금 한 말 2개 · 체험 배너 키 연결 버튼

  python3 tests/v178_photo_tabs_back.py [index.html 경로]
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
SRC = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice')
KTS = open(os.path.join(SRC, 'MainActivity.kt'), encoding='utf-8').read()
FBS = open(os.path.join(SRC, 'FloatingBubbleService.kt'), encoding='utf-8').read()

fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-40s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-40s %s' % (name, detail))


def block(a, b, src=None, start=0):
    src = html if src is None else src
    i = src.find(a, start)
    if i < 0:
        return ''
    j = src.find(b, i)
    if j < 0:
        return src[i:]
    return src[i:j + len(b)]


def func_src(src, name):
    i = src.find('function ' + name + '(')
    if i < 0:
        return ''
    j = src.find('{', i)
    depth, k, in_str = 0, j, None
    while k < len(src):
        c = src[k]
        if in_str:
            if c == '\\':
                k += 2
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
                return src[i:k + 1]
        k += 1
    return ''


JS178 = block('/* ==== v178 BIG UPDATE', '/* ==== /v178 BIG UPDATE ==== */')
CSS178 = block('/* ==== v178 css', '/* ==== /v178 css ==== */')

print('v178 검사 —', path)

# =====================================================================
# ① 문법 · 블록 경계
# =====================================================================
print('\n[① 블록 · 문법]')
check('blk_js', len(JS178) > 12000, 'v178 스크립트 %d 바이트' % len(JS178))
check('blk_css', len(CSS178) > 1500, 'v178 CSS %d 바이트' % len(CSS178))
blocks_js = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
bad = 0
for b in blocks_js:
    try:
        esprima.parseScript(b)
    except Exception:
        bad += 1
check('js_syntax', bad == 0, 'script %d개 문법 통과' % len(blocks_js))

# =====================================================================
# ② 📷 카메라 번역 · 🖼️ 앨범 번역 — 자주 쓰는 말 버튼 바로 위
# =====================================================================
print('\n[② 카메라 · 앨범 번역 이동]')
check('mk_cam_btn', 'id="v178CamBtn"' in html and '📷 카메라 번역' in html, '#v178CamBtn')
check('mk_album_btn', 'id="v178AlbumBtn"' in html and '🖼️ 앨범 번역' in html, '#v178AlbumBtn')
i_cam = html.find('id="v178CamBtn"')
i_phrase = html.find('id="v178PhraseToggle"')
i_heading = html.find('id="phraseHeading"')
check('mk_order', 0 <= i_cam < i_phrase < i_heading, '카메라·앨범 버튼 → 자주 쓰는 말 버튼 → 목록')
AI_MK = block('<div id="aiMainBox">', '<!-- v178: v168 버튼 2개')
check('mk_ai_live_only', 'id="aiLiveBtn"' in AI_MK and 'id="aiCamBtn"' not in AI_MK
      and 'id="aiAlbumBtn"' not in AI_MK, '여행비서 격자에는 🎥 라이브만')
check('js_photo_pick', 'function v178PhotoPick(' in JS178 and "v178El(album ? 'imgInput' : 'camInput')" in JS178,
      '앨범/카메라 파일 선택 → 사진 번역(#photoBox)')
check('js_photo_wire', "v178El('v178CamBtn')" in JS178 and "v178El('v178AlbumBtn')" in JS178,
      '두 버튼 배선')
check('mk_photo_save', 'id="photoSaveBtn"' in html, '사진 번역 화면 💾 저장')
check('js_photo_save', 'function v178PhotoSave(' in JS178 and 'savePngToGallery' in JS178,
      '번역 사진을 사진첩에 저장 (MediaStore)')
# 1초대: 첫 덩어리가 먼저 칠해지도록 나눠 번역
TPB = func_src(html, 'translatePhotoBlocks')
check('photo_progressive', 'V178_PHOTO_CHUNKS' in html and 'groups.forEach(function(g){' in TPB,
      '문단을 몇 덩어리로 나눠 먼저 끝난 것부터 칠한다')

# =====================================================================
# ③ 책갈피 · 스와이프
# =====================================================================
print('\n[③ 책갈피 · 스와이프]')
check('css_left_down', 'top:31%' not in CSS178 and '.swipehint.left{top:58%}' in CSS178,
      '왼쪽 책갈피를 31% → 58%(번역 결과 카드 옆)로 내렸다')
check('js_tab_place', 'function v178PlaceSideTabs(' in JS178 and 'window.innerHeight' in JS178,
      'v224: 화면 높이 비율로 오른쪽 엣지 자리(비서 위 12~40% · 대화 가운데 50%)를 잡는다')
check('mk_assist_tab', 'class="v178assist" id="swipeHintRight"' in html, '#swipeHintRight = 얇은 책갈피')
check('css_assist_thin', 'width:18px' in CSS178 and 'height:144px' in CSS178,
      '번역칸 여백(18px) 만큼 얇게 · 왼쪽 두 칸 높이 합 144px')
check('js_assist_drag', 'function v178AssistBegin(' in JS178 and 'function v178AssistMove(' in JS178
      and 'dx <= -26' in JS178, '잡아서 왼쪽으로 밀면 열린다 (탭으로는 안 열림)')
check('js_assist_no_click', "if(which === 'right')" in html and "return '';" in block("if(which === 'right'){", '}'),
      'swipeHintTap(right) 는 아무 것도 열지 않는다')
check('ho_no_click_wiring', "jbWireEl(h.el, 'click'" in html and "{ el: r, which: 'right' }" not in html,
      '오른쪽 책갈피에는 click 배선을 걸지 않는다')
SW = func_src(html, 'aiSwipeFire')
check('sw_right_removed', "aiSwipeOpenVoice();" not in SW and "aiSwipeOpenAssistant();" in SW
      and "if(aiSwipeMode === 'close')" in SW and "dir === 'left' || dir === 'right'" in SW,
      'v252: 번역 화면 왼쪽→오른쪽 스와이프 → 여행 비서 열기 · 비서만 열려 있으면 좌우 어느 쪽이든 닫기 (대화 열기 없음)')
check('js_modal_swipe', 'function v178SwipeEnd(' in JS178 and 'adx >= 50' in JS178
      and "L.id === 'aiModal' && dx < 0" not in JS178 and 'dy >= 60' not in JS178
      and 'v178AiInnerClose()' in JS178 and "touchcancel', v178SwipeEnd" in JS178,
      'v252: 모든 창 좌우 스와이프 닫기 · 비서도 좌우 어느 쪽이든 (안쪽 화면은 안쪽만) · touchcancel 도 받는다')
check('js_canvas_guard', 'function v178SwipeBlocked(' in JS178 and "'CANVAS'" in JS178
      and 'padCanvas' in JS178, '낙서장 캔버스 · 가로 스크롤은 건드리지 않는다')
check('js_layer_list', 'var V178_LAYERS = [' in JS178 and "'transitModal'" in JS178
      and "'setModal'" in JS178 and "'photoBox'" in JS178 and "'taxiModal'" in JS178,
      '닫을 창 목록 (대중교통·설정·사진·택시 …)')

# =====================================================================
# ④ 뒤로 가기
# =====================================================================
print('\n[④ 폰 뒤로 가기]')
check('js_back', 'function v178HandleBack(' in JS178 and 'window.jbHandleBack = v178HandleBack' in JS178,
      'window.jbHandleBack')
check('kt_back_override', 'override fun onBackPressed()' in KTS and 'window.jbHandleBack' in KTS,
      'MainActivity 가 페이지에 먼저 묻는다')
check('kt_back_not_finish_first', 'exitAfterBackConfirm()' in KTS and 'fun onBackPressed' in KTS
      and KTS.find('fun onBackPressed') < KTS.find('private fun exitAfterBackConfirm'),
      '열린 창을 못 닫았을 때만 종료 확인')
check('kt_back_double', 'lastBackAt' in KTS and '뒤로 한 번 더 누르면 종료해요' in KTS,
      '뒤로 한 번 더 → 종료')

# =====================================================================
# ⑤ ⛈️ 비 아이콘 — 30분 창 · 비 오면 사라짐 · 원클릭 팝업
# =====================================================================
print('\n[⑤ 비 아이콘 · 원클릭 팝업]')
check('mk_quickpop', 'id="rainQuickPop"' in html and 'id="rainQuickHotel"' in html
      and 'id="rainQuickFood"' in html, '호텔로 · 식당 카페로 두 버튼만')
check('mk_quickpop_text', '🏨 호텔로' in html and '🍽️ 식당 카페로' in html, '두 버튼 글자')
check('js_quick_open', 'function v178RainQuickOpen(' in JS178 and "v178El('rainQuickPop')" in JS178,
      '아이콘 옆에 작게 띄운다')
check('js_tap_quick', "v178RainQuickOpen();" in html, '아이콘 탭 → 팝업 (v171 where 시트 대신)')
check('js_rain_window', 'function v178RainWindow(' in JS178 and 'minutely_15' in JS178,
      '15분 단위 예보로 비 시작 시각 계산')
check('js_rain_30min', 'm >= 0 && m <= 30' in JS178, '0~30분 남았을 때만 아이콘')
check('js_rain_hide', 'if(r.raining){' in JS178 and 'v171RainIconHide()' in JS178,
      '비가 오면 아이콘을 숨긴다')
check('js_banner_gate', 'v178RainCheck(function(r){' in html and 'm <= 30' in html,
      '5초 비 배너도 30분 창에서만')

# =====================================================================
# ⑥ 🫧 플로팅 아이콘
# =====================================================================
print('\n[⑥ 플로팅 대기 아이콘]')
check('kt_bubble_default_on', 'aiPrefs.getBoolean(KEY_FLOATING_BUBBLE, false)' in KTS,
      'v357: 기본값 = 꺼짐')
check('kt_bubble_pref_only', 'aiPrefs.getBoolean(KEY_FLOATING_BUBBLE, false)\n            } catch' in KTS
      or 'return try {\n                aiPrefs.getBoolean(KEY_FLOATING_BUBBLE, false)' in KTS,
      'isFloatingBubbleEnabled = 켜 두겠다는 뜻 (v357 기본 false)')
check('fbs_pro', '"PRO"' in FBS and 'textSize = 7.5f' in FBS, '아이콘 안 PRO 배지')
check('fbs_longpress', 'scheduleLongPress' in FBS and 'showOffConfirm' in FBS
      and 'postDelayed(r, 550)' in FBS, '꾹 누르면 끄기 확인 (0.55초)')
# v184: 꾹 눌러 끄기는 '이번만' — 설정 값을 false 로 저장하지 않고 이번 서비스만 끝낸다(stopSelf)
check('fbs_off_pref', 'putBoolean("floating_bubble_enabled", false)' not in FBS
      and 'turnOffFromBubble' in FBS and FBS.count('stopSelf()') >= 2
      and '이번만 껐어요' in FBS,
      'v184: 꾹 눌러 끄면 이번 세션만 종료 (설정 값 그대로)')
check('mk_float_btn', 'id="v178FloatBtn"' in html and 'class="v178fpro">PRO' in html,
      '번역기 첫 화면 🫧 PRO 버튼')
check('js_float_toggle', 'function v178FloatToggle(' in JS178 and 'setFloatingBubbleEnabled' in JS178,
      '눌러서 바로 켜고 끄기')
check('js_float_perm_hint', 'v178_float_perm_hint' not in JS178 and 'v178FloatPermHint' not in JS178,
      'v357: 앱을 열자마자 자동 권한 안내 없음 — 버튼을 눌렀을 때만')

# =====================================================================
# ⑦ 자동 대화 모드 — 언어 버튼 두근두근
# =====================================================================
print('\n[⑦ 언어 버튼 두근두근]')
check('css_langbeat', '.lang.jb-langbeat{' in CSS178 and '@keyframes v178LangGlow' in CSS178,
      'jbHeartbeat + 주황 숨쉬기')
check('js_langbeat', 'function v178LangHeartbeat(' in JS178 and "v178El('srcBtn')" in JS178
      and "v178El('tgtBtn')" in JS178, '지금 차례 쪽 버튼만 뛴다')
check('js_langbeat_hook', 'paintHeartbeat = function()' in JS178, 'paintHeartbeat 에 연결 (모드 꺼지면 멈춤)')

# =====================================================================
# ⑧ 지도 — 닫기 · 오늘 동선 · 외부 링크
# =====================================================================
print('\n[⑧ 지도 닫기 · 오늘 동선]')
check('mk_mapbar', 'id="v178MapCloseBtn"' in html and '✕ 닫기' in html, '지도 맨 위 ✕ 닫기')
check('js_mapbar', "v178El('v178MapCloseBtn')" in JS178 and 'closeMap()' in JS178,
      '맨 위 닫기 → closeMap')
check('mk_tripcount_btn', re.search(r'<button[^>]*class="tripcount" id="tripCount"', html) is not None,
      '#tripCount 를 버튼으로')
check('js_trip_draw', 'function v178TripMapDraw(' in html and "jb173Map('mapRouteMain')" in html,
      '오늘 동선을 앱 안 지도(#mapRouteMain)에 그린다')
check('js_tripcount_click', "tripCountEl.addEventListener('click'" in html, '오늘 기록 n곳 → 지도')
check('js_trip_go_bool', "AND.openExternalUrl(url) === true" in html, '열렸는지 Boolean 으로 확인')
check('kt_open_external_bool', 'fun openExternalUrl(url: String): Boolean' in KTS,
      'openExternalUrl 이 Boolean 을 돌려준다')

# =====================================================================
# ⑨ 자주 쓰는 말 접기 · 방금 한 말 2개 · 체험 배너
# =====================================================================
print('\n[⑨ 접기 · 방금 한 말 · 체험 배너]')
check('mk_phrase_toggle', 'id="v178PhraseToggle"' in html and '💬 자주 쓰는 말 ▾' in html,
      '💬 자주 쓰는 말 ▾ 버튼')
check('mk_phrase_hidden', re.search(r'id="v178PhraseBody" hidden', html) is not None,
      '기본은 접힘 (hidden)')
check('js_phrase_toggle', 'function v178PhraseToggle(' in JS178 and "v178_phrase_open_v1" in JS178,
      '눌러서 펼치고 접기 (선택 기억)')
check('js_recent_two', 'V178_RECENT_SHOW = 2' in html and 'readRecent().slice(0, V178_RECENT_SHOW)' in html,
      '방금 한 말은 2개만')
BANNER = func_src(html, 'paintAiTrialBanner')
check('trial_btn_always', 'btn.hidden = false;' in BANNER, '체험 중에도 무료 Gemini 키 연결 버튼')
_i = html.find("var abx = $('aiTrialBanner');")
_btn_click = html[_i:_i + 420] if _i >= 0 else ''
check('trial_banner_click', 'addEventListener' in _btn_click and 'aiConnectOpen(false)' in _btn_click,
      '배너 글자를 눌러도 키 연결 창')

# =====================================================================
# ⑨' 전자입국신고 이름 · QR 자동 저장 · 숙소 복사 한 줄
# =====================================================================
print("\n[⑨' 전자입국신고 · 숙소 복사]")
check('mk_entry_name', '🛂 전자입국신고' in html and '>🛂 입국심사<' not in html,
      '여행비서 버튼 = 🛂 전자입국신고')
check('mk_entry_modal_title', 'id="entryTitle">🛂 전자입국신고<' in html, '입국신고 창 제목')
check('i18n_entry_name', "hubEntryBtn:{ko:'🛂 전자입국신고'" in html
      and "entryTitle:{ko:'🛂 전자입국신고'" in html, '7개 국어 라벨')
check('mk_viewer_still', '🪪 입국심사 한꺼번에 보기' in html, '🪪 입국심사 한꺼번에 보기는 그대로')
check('kt_qr_autosave', 'maybeAutoSaveEntryQr' in KTS and 'onPageFinished' in KTS
      and 'entryQrCaptured' in KTS, 'QR 화면이 뜨면 자동으로 한 장 저장')
check('kt_qr_capture_name', '전자입국신고 QR' in KTS, '저장 이름 = 전자입국신고 QR')
check('kt_entry_title', 'else "🛂 전자입국신고"' in KTS, '인앱 브라우저 제목 기본값')
check('css_copy_row3', 'grid-template-columns:repeat(4, minmax(0, 1fr))' in html
      and 'white-space:nowrap' in html, '📋 호텔명 · 주소 · 전화 · 전체 네 개가 한 줄')
check('mk_copy_short', '📋 호텔명' in html and '📋 주소' in html and '📋 전화' in html and '📋 전체' in html,
      '짧은 복사 버튼 글자')
check('mk_photo_half', 'id="v178StayPhotoRow"' in html and 'class="p168btnrow v178halfrow"' in html
      and 'id="vaultDayPhotoBtn">📷 사진 등록<' in html
      and 'id="vaultHVoucherPickBtn">🖼️ 바우처 사진<' in html, '📷 사진 등록 · 🖼️ 바우처 사진 반반 한 줄')
check('css_photo_half', '.v178halfrow > button{flex:1 1 0;width:50%' in html, '반반 너비')
check('mk_hotel_save_short', 'id="vaultHotelAddBtn">💾 숙소 저장<' in html
      and '💾 이 일차 숙소 저장' not in html, '💾 숙소 저장 (짧게)')
check('i18n_hotel_save', "vaultHotelAddBtn:{ko:'💾 숙소 저장'" in html, '7개 국어 라벨')
check('js_hotel_fold_after_save', "v176FoldSet('hotel', false)" in func_src(html, 'v169HotelAdd'),
      '저장하면 직접 입력 칸은 접힌다')

# =====================================================================
# ⑩ 버전 · 자산 동기화
# =====================================================================
print('\n[⑩ 버전]')
check('ver_code', 'versionCode = 184' in GRADLE, 'versionCode 178')
check('ver_name', 'versionName = "1.8.4"' in GRADLE, 'versionName 1.8.1')
check('ver_footer', 'June bee Version 1.8.4' in html, '하단 1.8.1')
check('ver_notice', 'June bee v178 업데이트' in html, '공지 v178')
if os.path.exists(ASSETS):
    a = open(ASSETS, encoding='utf-8').read()
    check('asset_bytes', html == a, '%s' % '같음' if html == a else '%d vs %d' % (len(html), len(a)))
else:
    check('asset_bytes', False, 'assets/index.html 없음')

# =====================================================================
# ⑪ 7개 국어 — v178 새 문구 · 한글 새지 않음
# =====================================================================
print('\n[⑪ 7개 국어]')
LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
NEW_KEYS = ['v178CamTr', 'v178AlbumTr', 'v178AssistLabel', 'v178AssistAria', 'v178AssistTapHint',
            'v178RainHotel', 'v178RainFood', 'v178RainSoonTitle', 'v178FloatOn', 'v178FloatOff',
            'v178FloatOnToast', 'v178FloatOffToast', 'v178FloatPerm', 'v178FloatPermHint',
            'v178FloatWebOnly', 'v178PhotoSave', 'v178PhotoSaved', 'v178PhotoSaveFail', 'v178PhotoNoApp',
            'v178BackExitHint', 'v178MapTitle', 'v178PhraseToggle', 'tripMapPoints', 'tripMapOne',
            'tripMapNote', 'tripMapShown', 'tripMapOnly', 'tripNoTrack', 'tripNoGeo', 'tripOnePoint']
missing = []
bad_ko = []
for k in NEW_KEYS:
    m = re.search(r'\b' + k + r':\{(.*?)\},', html, re.S)
    if not m:
        missing.append(k)
        continue
    body = m.group(1)
    for L in LANGS:
        mm = re.search(r'\b' + L + r":'((?:[^'\\\n]|\\.)*)'", body)
        if not mm:
            missing.append('%s[%s]' % (k, L))
            continue
        if L != 'ko' and re.search(r'[가-힣]', mm.group(1)):
            bad_ko.append('%s[%s]' % (k, L))
check('i18n_keys', not missing, '새 문구 %d개 × 7개 국어 (%s)' % (len(NEW_KEYS), missing[:4]))
check('i18n_no_hangul', not bad_ko, '다른 6개 국어에 한글 없음 (%s)' % (bad_ko[:4],))
check('i18n_apply', "'v178ApplyLang'" in html and 'window.v178ApplyLang = v178ApplyLang' in html,
      'v160ApplyExtraUi 목록에 v178ApplyLang')

# =====================================================================
# ⑫ 실행 — quickjs
# =====================================================================
print('\n[⑫ 실행]')
PRE = r'''
var __els = {}, __calls = { ai: 0, voice: 0, transit: 0 };
function __mk(id){
  var e = { id: id, hidden: true, textContent: '', className: '', style: {}, _h: {}, children: [],
    classList: {
      add: function(c){ e.className = (e.className ? e.className + ' ' : '') + c; },
      remove: function(c){ e.className = e.className.replace(new RegExp('(^| )' + c + '( |$)'), ' ').trim(); },
      contains: function(c){ return (' ' + e.className + ' ').indexOf(' ' + c + ' ') >= 0; }
    },
    setAttribute: function(k, v){ this['__' + k] = v; },
    getAttribute: function(k){ return this['__' + k]; },
    getBoundingClientRect: function(){ return { left: 10, top: 64, width: 46, height: 46, right: 56, bottom: 110, height2: 0 }; },
    querySelector: function(sel){ return null; },
    appendChild: function(c){ this.children.push(c); return c; },
    addEventListener: function(ev, fn){ (this._h[ev] = this._h[ev] || []).push(fn); },
    removeEventListener: function(){},
    fire: function(ev, arg){ (this._h[ev] || []).forEach(function(f){ f(arg || {}); }); }
  };
  __els[id] = e;
  return e;
}
function $(id){ return __els[id] || null; }
var document = {
  body: { classList: { add: function(){}, remove: function(){}, contains: function(){ return false; } } },
  getElementById: function(id){ return __els[id] || null; },
  addEventListener: function(ev, fn){ (this._h = this._h || {})[ev] = fn; },
  createElement: function(){ return __mk('__tmp'); }
};
var window = {
  innerWidth: 393, innerHeight: 852,
  AndroidNative: null,
  addEventListener: function(){},
  getComputedStyle: function(){ return { overflowX: 'visible' }; }
};
var __store = {};
var localStorage = {
  getItem: function(k){ return (k in __store) ? __store[k] : null; },
  setItem: function(k, v){ __store[k] = String(v); },
  removeItem: function(k){ delete __store[k]; }
};
var __timers = [];
function setTimeout(fn, ms){ __timers.push({ fn: fn, ms: ms }); return __timers.length; }
function clearTimeout(){}
function toast(msg){ __calls.toast = msg; }
function v160T(k, d){ return d == null ? String(k) : d; }
function v160F(k, vars, d){
  var s = (d == null) ? String(k) : d;
  if(vars){ for(var q in vars){ s = s.split('{' + q + '}').join(String(vars[q])); } }
  return s;
}
/* 바깥 상태 — 자동 대화 모드 / 지금 듣는 언어 */
var dialogOn = false, listenLang = 'ko';
function getDialogPair(){ return ['ko', 'en']; }
var photoBase = { w: 100, h: 200 };
function photoFromLang(){ return 'ko'; }
function photoToLang(f){ return 'en'; }
function photoWarmModel(){ __calls.warm = (__calls.warm || 0) + 1; }
function aiSwipeOpenAssistant(){ __calls.ai++; return true; }
function openAiModal(){ __calls.ai++; }
function closeAiModal(){ __calls.aiClose = true; }
function aiShowMain(){ __calls.aiMain = true; }
function v171RainIconShow(){ var e = $('rainFloatIcon'); if(e) e.hidden = false; return true; }
function v171RainIconHide(){ var e = $('rainFloatIcon'); if(e) e.hidden = true; return true; }
function v171RainWhereClose(){ $('rainWhereModal').hidden = true; }
function v169MapHere(){ __calls.mapHere = true; return true; }
function v171OpenUrl(u){ __calls.url = u; return true; }
function v163Open(u){ __calls.url2 = u; return true; }
function closeMap(){ __calls.mapClosed = true; }
function v171BubblePaint(){ }
function v168RainCode(code){ var n = Number(code); return isFinite(n) && n >= 51 && n <= 82; }
function jbTaxiOrigin(cb){ cb && cb({ lat: 13.7, lon: 100.5 }); }
var fetch = function(){ return { then: function(){ return { then: function(){}, catch: function(){} }; }, catch: function(){} }; };
function AND(){ return null; }
var ANDx = null;
var paintHeartbeat = function(){ __calls.paintHeartbeat = (__calls.paintHeartbeat || 0) + 1; };
var R = {};
'''
TEST = r'''
/* ---------- ① 비 예보 30분 창 ---------- */
function iso(minFromNow){
  var d = new Date(NOW + minFromNow * 60000);
  function z(v){ return ('0' + v).slice(-2); }
  return d.getFullYear() + '-' + z(d.getMonth() + 1) + '-' + z(d.getDate()) + 'T' + z(d.getHours()) + ':' + z(d.getMinutes());
}
var NOW = (new Date(2026, 11, 17, 5, 0, 0)).getTime();
__mk('rainFloatIcon'); __mk('rainQuickPop'); __mk('rainQuickHotel'); __mk('rainQuickFood');
var base = { current: { weather_code: 1, precipitation: 0 } };
var far = { current: base.current, minutely_15: { time: [iso(90)], precipitation: [0.6], weather_code: [61] } };
var soon = { current: base.current, minutely_15: { time: [iso(15), iso(30)], precipitation: [0.5, 0], weather_code: [61, 1] } };
var raining = { current: { weather_code: 61, precipitation: 0.8 } };
var none = { current: base.current, minutely_15: { time: [iso(15), iso(30)], precipitation: [0, 0], weather_code: [0, 0] },
             hourly: { time: [iso(60)], precipitation: [0], precipitation_probability: [5], weather_code: [0] } };
var wFar = v178RainWindow(far, NOW), wSoon = v178RainWindow(soon, NOW);
var wRain = v178RainWindow(raining, NOW), wNone = v178RainWindow(none, NOW);
R.far = wFar.minutes; R.soon = wSoon.minutes; R.rain = wRain.raining; R.none = wNone.minutes;

/* 아이콘 표시/숨김 */
$('rainFloatIcon').hidden = true;
R.sync_soon = v178RainIconSync({ raining: false, minutes: 12 }) === 'soon' && $('rainFloatIcon').hidden === false;
R.sync_far = v178RainIconSync({ raining: false, minutes: 45 }) === 'off' && $('rainFloatIcon').hidden === true;
$('rainFloatIcon').hidden = false;
R.sync_rain = v178RainIconSync({ raining: true, minutes: 0 }) === 'rain' && $('rainFloatIcon').hidden === true;

/* 원클릭 팝업 */
$('rainFloatIcon').hidden = false;
R.pop_open = v178RainQuickOpen() === true && $('rainQuickPop').hidden === false;
R.pop_close = v178RainQuickClose() === true && $('rainQuickPop').hidden === true;
R.pop_hotel = v178RainQuickHotel() === 'hotel' && __calls.mapHere === true;

/* ---------- ② 뒤로 가기 · 닫기 ---------- */
var layers = V178_LAYERS.length;
__mk('aiModal'); __mk('setModal'); __mk('photoBox'); __mk('langPanel'); __mk('transitModal');
$('aiModal').hidden = true; $('setModal').hidden = true; $('photoBox').hidden = true;
$('langPanel').hidden = true; $('transitModal').hidden = true;
R.back_none = v178HandleBack() === false;
$('setModal').hidden = false;
R.back_close = v178HandleBack() === true && $('setModal').hidden === true;
$('photoBox').hidden = false;
R.back_photo = v178HandleBack() === true && $('photoBox').hidden === true;
R.layers = layers;

/* 좌우 스와이프 닫기 */
$('transitModal').hidden = false;
v178SwipeBegin({ touches: [{ clientX: 300, clientY: 400 }], target: { nodeName: 'DIV', parentNode: null } });
R.swipe_left = v178SwipeEnd({ changedTouches: [{ clientX: 210, clientY: 402 }] }) === 'left'
               && $('transitModal').hidden === true;
$('aiModal').hidden = false;
v178SwipeBegin({ touches: [{ clientX: 200, clientY: 300 }], target: { nodeName: 'DIV', parentNode: null } });
R.swipe_down = v178SwipeEnd({ changedTouches: [{ clientX: 204, clientY: 420 }] }) === ''
               && $('aiModal').hidden === false;
$('transitModal').hidden = false;
var cv = { nodeName: 'CANVAS', parentNode: null };
R.swipe_canvas = v178SwipeBlocked(cv) === true;
v178SwipeBegin({ touches: [{ clientX: 300, clientY: 400 }], target: cv });
R.swipe_canvas_kept = v178SwipeEnd({ changedTouches: [{ clientX: 200, clientY: 400 }] }) === ''
                      && $('transitModal').hidden === false;
$('transitModal').hidden = true;

/* 오른쪽 책갈피 — 탭은 안 열리고, 왼쪽으로 밀면 열린다 */
__mk('swipeHintRight');
v178AssistBegin({ touches: [{ clientX: 380, clientY: 400 }] });
R.assist_tap = v178AssistEnd() === 'tap' && __calls.ai === 0;
v178AssistBegin({ touches: [{ clientX: 380, clientY: 400 }] });
R.assist_drag = v178AssistMove({ touches: [{ clientX: 340, clientY: 402 }] }) === true && __calls.ai === 1;

/* 왼쪽 책갈피 자리 — 번역 결과 카드에 맞춘다 */
__mk('outBubble'); __mk('swipeHintLeft'); __mk('swipeHintTransit');
$('outBubble').getBoundingClientRect = function(){ return { left: 16, top: 400, width: 360, height: 120, right: 376, bottom: 520 }; };
var topPx = v178PlaceSideTabs();
R.tab_place = typeof topPx === 'number' && topPx > 200 && topPx < 852;

/* ---------- ③ 언어 버튼 두근두근 ---------- */
__mk('srcBtn'); __mk('tgtBtn');
dialogOn = true; listenLang = 'en';
R.beat_tgt = v178LangHeartbeat() === 'tgt' && $('tgtBtn').classList.contains('jb-langbeat')
             && !$('srcBtn').classList.contains('jb-langbeat');
listenLang = 'ko';
R.beat_src = v178LangHeartbeat() === 'src' && $('srcBtn').classList.contains('jb-langbeat')
             && !$('tgtBtn').classList.contains('jb-langbeat');
dialogOn = false;
R.beat_off = v178LangHeartbeat() === '' && !$('srcBtn').classList.contains('jb-langbeat')
             && !$('tgtBtn').classList.contains('jb-langbeat');

/* ---------- ④ 자주 쓰는 말 접기 ---------- */
__mk('v178PhraseBody'); __mk('v178PhraseToggle');
$('v178PhraseBody').hidden = true;
R.phrase_default = v178PhraseLabel() === false;
R.phrase_open = v178PhraseToggle() === true && $('v178PhraseBody').hidden === false
                && $('v178PhraseToggle').textContent.indexOf('▴') >= 0;
R.phrase_close = v178PhraseToggle() === false && $('v178PhraseBody').hidden === true;

/* ---------- ⑤ 플로팅 아이콘 토글 ---------- */
__mk('v178FloatBtn');
R.float_web = v178FloatToggle() === false;          // 다리가 없으면(웹) 안내만
window.AndroidNative = { ok: true,
  setFloatingBubbleEnabled: function(v){ __calls.floatSet = v; return true; },
  isFloatingBubbleEnabled: function(){ return true; },
  hasFloatingBubblePermission: function(){ return true; } };
R.float_paint = v178FloatPaint() === true && $('v178FloatBtn').classList.contains('on');
R.float_off = v178FloatToggle() === false && __calls.floatSet === false;
JSON.stringify(R);
'''

ctx = quickjs.Context()
ctx.eval(PRE + JS178 + TEST)
res = json.loads(ctx.eval('JSON.stringify(R)'))

check('run_far', res.get('far') == 90, '90분 뒤 비 → minutes 90 (%s)' % res.get('far'))
check('run_soon', res.get('soon') == 15, '15분 뒤 비 → minutes 15 (%s)' % res.get('soon'))
check('run_rain', res.get('rain') is True, '지금 비 → raining')
check('run_none', res.get('none') == -1, '비 예보 없음 → -1 (%s)' % res.get('none'))
check('run_sync_soon', res.get('sync_soon') is True, '30분 안 → 아이콘 표시')
check('run_sync_far', res.get('sync_far') is True, '30분 밖 → 아이콘 숨김')
check('run_sync_rain', res.get('sync_rain') is True, '비 시작 → 아이콘 사라짐')
check('run_pop_open', res.get('pop_open') is True, '아이콘 탭 → 두 버튼 팝업')
check('run_pop_close', res.get('pop_close') is True, '팝업 닫기')
check('run_pop_hotel', res.get('pop_hotel') is True, '🏨 호텔로 → 오늘 숙소 지도')
check('run_back_none', res.get('back_none') is True, '메인 화면 → false (앱이 기본 뒤로 가기)')
check('run_back_close', res.get('back_close') is True, '설정 창 → 그 창만 닫힘')
check('run_back_photo', res.get('back_photo') is True, '사진 번역 창 → 그 창만 닫힘')
check('run_layers', res.get('layers', 0) >= 30, '닫을 창 %s개' % res.get('layers'))
check('run_swipe_left', res.get('swipe_left') is True, '왼쪽으로 밀면 창이 닫힌다')
check('run_swipe_down', res.get('swipe_down') is True, 'v180: 비서는 아래로 밀어도 안 닫힌다')
check('run_swipe_canvas', res.get('swipe_canvas') is True, '캔버스 위는 건드리지 않는다')
check('run_swipe_canvas_kept', res.get('swipe_canvas_kept') is True, '캔버스 스와이프로 창이 닫히지 않음')
check('run_assist_tap', res.get('assist_tap') is True, '비서 책갈피는 탭으로 안 열린다')
check('run_assist_drag', res.get('assist_drag') is True, '잡아서 왼쪽으로 밀면 열린다')
check('run_tab_place', res.get('tab_place') is True, '책갈피를 카드 옆으로 배치 (%s)' % res.get('tab_place'))
check('run_beat_tgt', res.get('beat_tgt') is True, 'listenLang=en → 오른쪽 버튼 두근두근')
check('run_beat_src', res.get('beat_src') is True, 'listenLang=ko → 왼쪽 버튼 두근두근')
check('run_beat_off', res.get('beat_off') is True, '모드 꺼지면 둘 다 멈춘다')
check('run_phrase_default', res.get('phrase_default') is True, '자주 쓰는 말은 기본 접힘')
check('run_phrase_open', res.get('phrase_open') is True, '눌러서 펼침 (▴)')
check('run_phrase_close', res.get('phrase_close') is True, '다시 접힘')
check('run_float_web', res.get('float_web') is True, '웹에서는 안내만')
check('run_float_paint', res.get('float_paint') is True, '켜짐 표시')
check('run_float_off', res.get('float_off') is True, '눌러서 끄기 → 서비스 끔')

print('\n%d개 검사 · 실패 %d' % (checks[0], len(fails)))
if fails:
    print('실패:', fails)
    sys.exit(1)
print('전부 통과 ✅')
