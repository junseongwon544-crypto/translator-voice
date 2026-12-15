# -*- coding: utf-8 -*-
"""v126 검사 — AI 도우미를 v122(b994137) 동작으로 되돌렸는지.

준 요청(2026-12-15): "AI 도우미는 이전 버전으로 되돌려줘"
  ① "사진을 찍은 정보의 GPS 가 사용되는 게 아니고 현재 내 위치 GPS 가 잡혀서 설명되는 것 같다"
  ② "사진 변경할 때 오류 나면서 무료버전으로 화면이 바뀌는 것 같다"

v126 = v122 그대로 (v123·v124 의 앨범·EXIF·사진종류·좌표 경로를 JS 에서 완전히 걷어냄)
  · aiTravelPhotoPrompt(kind, place, placeFrom, langName) — 사진 종류 갈래 없음, "○○에서 찍은 사진이군요"
    첫 문장 강제 없음, 위도·경도 문장 없음, 지도는 모델의 [MAP: …] 하나 (v122 와 글자 단위 동일)
  · askAi 는 placeLat·placeLon 을 받지 않는다
  · aiPhotoPlace 는 v122 그대로 (사진 EXIF 지명 → 지금 위치)
  · 앨범은 v122 처럼 웹 파일 선택기(<input type=file>) — 네이티브 앨범 선택 경로는 호출도 정의도 없음
  · 지도는 v122 그대로 (좌표 우선 photoCoordsText/photoMapQuery 없음, mapOpenUrl 은 인자 없는 하나)
  · v123~v125 의 다른 개선(상단 한 줄 라벨·키 안내 7일·누르고 말하기 해제·자동모드 대기·앨범 번역 숨김)은 그대로

  python3 tests/aiv122_v126.py [index.html 경로]
"""
import json
import os
import sys

import quickjs

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT = os.path.join(HERE, os.pardir, 'index.html')
path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT
html = open(path, encoding='utf-8').read()

fails = []
checks = [0]


def check(name, ok, why=''):
    checks[0] += 1
    if not ok:
        fails.append(name + (' — ' + why if why else ''))


def func_src(src, name):
    i = src.index('function ' + name + '(')
    k = src.index('{', i)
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


# v122 의 aiTravelPhotoPrompt 가 내놓던 문장 그대로 (b994137 에서 뽑아 둔 것)
GOLDEN = json.loads(r'''["You are a friendly, expert local travel guide for a traveler. Look at the attached photo and explain it in Korean.\n\nCurrent location: 대구 중구 (this is where the photo was taken, from its GPS tag). The traveler is here now, so nearby suggestions should fit this area.\n\nWrite at least 8 sentences, in this order:\n1) What it is: its name and what kind of thing it is.\n2) Its history, background, or origin.\n3) Practical details for a traveler: price range, ingredients, how to eat, order or use it, opening hours if known, and cautions.\n4) What to see or eat nearby that goes well with it.\n\nType-specific guidance:\nBuilding or historic site: the architectural style, when it was built, who built it and why, and what it is used for today.\nDish or menu: the dish name, its ingredients, how it tastes, the typical price, how to eat it, and the kind of local restaurant that is famous for it.\nSign or notice: what it means and what the traveler should be careful about.\n\nIf the current location is known, suggest places to see or eat around it only within what you reasonably know. You are not doing a live search, so say it is an estimate when you are not sure.\nIf you are not sure about something, say clearly that it is a guess instead of stating it as fact.\n\nFormatting: never use markdown symbols such as asterisks, hash signs, bullet dashes or backticks, because this answer is read aloud. Separate sentences and items with plain line breaks only, and write plain sentences.\n\nAt the very end of your answer, add exactly one line in this exact format: [MAP: search words]. Example: [MAP: 대구 중구 국밥 맛집] or [MAP: 경복궁]. Include the neighbourhood or district name of the current location in the search words when possible. If a map is not needed, do not add the line.","You are a friendly, expert local travel guide for a traveler. Look at the attached photo and explain it in Korean.\n\nWrite at least 8 sentences, in this order:\n1) What it is: its name and what kind of thing it is.\n2) Its history, background, or origin.\n3) Practical details for a traveler: price range, ingredients, how to eat, order or use it, opening hours if known, and cautions.\n4) What to see or eat nearby that goes well with it.\n\nType-specific guidance:\nBuilding or historic site: the architectural style, when it was built, who built it and why, and what it is used for today.\nDish or menu: the dish name, its ingredients, how it tastes, the typical price, how to eat it, and the kind of local restaurant that is famous for it.\nSign or notice: what it means and what the traveler should be careful about.\n\nIf the current location is known, suggest places to see or eat around it only within what you reasonably know. You are not doing a live search, so say it is an estimate when you are not sure.\nIf you are not sure about something, say clearly that it is a guess instead of stating it as fact.\n\nFormatting: never use markdown symbols such as asterisks, hash signs, bullet dashes or backticks, because this answer is read aloud. Separate sentences and items with plain line breaks only, and write plain sentences.\n\nAt the very end of your answer, add exactly one line in this exact format: [MAP: search words]. Example: [MAP: 대구 중구 국밥 맛집] or [MAP: 경복궁]. Include the neighbourhood or district name of the current location in the search words when possible. If a map is not needed, do not add the line.","You are a friendly, expert local travel guide for a traveler. Look at the attached photo and explain it in English.\n\nCurrent location: 테국 방콕. The traveler is here now, so nearby suggestions should fit this area.\n\nWrite at least 8 sentences, in this order:\n1) What it is: its name and what kind of thing it is.\n2) Its history, background, or origin.\n3) Practical details for a traveler: price range, ingredients, how to eat, order or use it, opening hours if known, and cautions.\n4) What to see or eat nearby that goes well with it.\n\nType-specific guidance:\nBuilding or historic site: the architectural style, when it was built, who built it and why, and what it is used for today.\nDish or menu: the dish name, its ingredients, how it tastes, the typical price, how to eat it, and the kind of local restaurant that is famous for it.\nSign or notice: what it means and what the traveler should be careful about.\nLive camera view: describe the main subject in the middle of the frame first.\n\nIf the current location is known, suggest places to see or eat around it only within what you reasonably know. You are not doing a live search, so say it is an estimate when you are not sure.\nIf you are not sure about something, say clearly that it is a guess instead of stating it as fact.\n\nFormatting: never use markdown symbols such as asterisks, hash signs, bullet dashes or backticks, because this answer is read aloud. Separate sentences and items with plain line breaks only, and write plain sentences.\n\nAt the very end of your answer, add exactly one line in this exact format: [MAP: search words]. Example: [MAP: 대구 중구 국밥 맛집] or [MAP: 경복궁]. Include the neighbourhood or district name of the current location in the search words when possible. If a map is not needed, do not add the line."]''')

# ---------- ① 프롬프트 : v122 의 단순 판 ----------
check('prompt_signature', 'function aiTravelPhotoPrompt(kind, place, placeFrom, langName){' in html,
      'v122 처럼 인자 4개 (좌표 없음)')
prompt = func_src(html, 'aiTravelPhotoPrompt')
check('prompt_current_location', "'\\n\\nCurrent location: ' + place" in prompt,
      'v122: 지명은 Current location 한 줄로만')
check('prompt_no_branch', 'Food or dish photo' not in prompt and 'BRANCH' not in prompt
      and 'This photo is: ' not in prompt, 'v122: 사진 종류(food/building/scenery/text/menu) 갈래 없음')
check('prompt_no_first_sentence', '찍은 사진이군요' not in prompt and 'must begin with exactly this first sentence' not in prompt,
      'v122: "○○에서 찍은 사진이군요" 첫 문장 강제 없음')
check('prompt_no_coords', 'This photo was taken at latitude' not in prompt and 'hasCoords' not in prompt
      and 'latitude ' not in prompt, 'v122: 위도·경도 안내 문장 없음')
check('prompt_no_needs_checking', '확인 필요' not in prompt, 'v122: 확인 필요/needs checking 규칙 없음')
check('prompt_v122_order', 'Write at least 8 sentences, in this order:' in prompt
      and 'Type-specific guidance:' in prompt, 'v122: 8문장 순서·종류별 안내 그대로')

# 진짜 함수를 QuickJS 로 돌려 v122 출력과 글자 단위 비교
i = html.index('var AI_MAP_INSTRUCTION')
j = html.index("'If a map is not needed, do not add the line.';", i) + len("'If a map is not needed, do not add the line.';")
js = html[i:j] + '\n' + prompt + """
JSON.stringify([
  aiTravelPhotoPrompt('photo','대구 중구','exif','Korean'),
  aiTravelPhotoPrompt('photo','','','Korean'),
  aiTravelPhotoPrompt('live','테국 방콕','geo','English')
]);"""
got = json.loads(quickjs.Context().eval(js))
check('prompt_equals_v122_place', got[0] == GOLDEN[0], '지명(exif) 사진 — v122 와 같은 문장')
check('prompt_equals_v122_plain', got[1] == GOLDEN[1], '지명 없는 사진 — v122 와 같은 문장')
check('prompt_equals_v122_live', got[2] == GOLDEN[2], '라이브(지금 위치) — v122 와 같은 문장')

# ---------- ② askAi : 좌표 인자·좌표 우선 지도 없음 ----------
check('askai_v122_call', "prompt = aiTravelPhotoPrompt(o.kind || 'photo', o.place || '', o.placeFrom || '', aiLangName);" in html,
      'v122: askAi 가 프롬프트에 좌표를 넘기지 않는다')
check('askai_no_placelat', 'placeLat' not in html and 'placeLon' not in html,
      'v122: askAi/attachAiPhoto 에 placeLat·placeLon 없음')
check('askai_map_from_model', 'paintAiMapBtn(parsed.query);' in html,
      'v122: 지도 버튼은 모델의 [MAP: …] 하나로')
check('askai_no_coord_map', 'photoMapQuery' not in html and 'photoCoordsText' not in html and 'aiMapLabel' not in html,
      'v122: 좌표 우선 지도 로직 없음')

# ---------- ③ aiPhotoPlace : v122 그대로 ----------
place = func_src(html, 'aiPhotoPlace')
check('photoplace_v122', 'aiReverseGeocode(gps.lat, gps.lon, false)' in place
      and 'aiEnsureLocation()' in place and 'if(gps){' in place,
      'v122: 사진 EXIF 지명 → 지금 위치 순서')
check('photoplace_no_gps_helper', 'aiPlaceAtGps' not in html, 'v123 의 aiPlaceAtGps 경로 없음')

# ---------- ④ 앨범 : 네이티브 경로 완전 제거, v122 웹 파일 선택기 ----------
for sym in ('aiAttachAlbumNative', 'aiAlbumPickNative', 'aiNativeAlbumReady', 'android:album',
            'pickAlbum', 'aiPlaceAtCurrent', 'AI_ALBUM_WAIT_MS'):
    check('no_' + sym, sym not in html, 'v123 네이티브 앨범 경로가 JS 에서 사라짐')
check('album_v122_wiring', "if($('aiAlbumBtn') && $('aiAlbumInput')){" in html
      and "$('aiAlbumInput').value=''; $('aiAlbumInput').click();" in html,
      'v122: 앨범 버튼 = 웹 파일 선택기')
check('album_button_present', '<span class="aigicon">🖼️</span><span class="aiglab">앨범</span>' in html, 'v152: 🖼️ 앨범 큰 정사각 버튼')
check('camera_button_present', '<span class="aigicon">📷</span><span class="aiglab">카메라</span>' in html, 'v152: 📷 카메라 큰 정사각 버튼')

# ---------- ⑤ 지도 : v122 의 loadMap·mapOpenUrl ----------
check('map_open_url_single', html.count('function mapOpenUrl') == 1 and 'function mapOpenUrl(q)' not in html,
      'v122: 길찾기용 mapOpenUrl() 하나 (v124 의 중복 정의가 있었다)')
check('map_no_embed_helper', 'mapEmbedUrl' not in html, 'v122: loadMap 안에서 주소를 만든다')
lm = func_src(html, 'loadMap')
check('loadmap_v122', "var query = (q || '').trim() || 'Seoul';" in lm and 'mapFrame.src = embedUrl;' in lm,
      'v122 의 loadMap 그대로')

# ---------- ⑥ v123~v125 의 다른 개선은 남아 있다 ----------
check('keep_topbar_labels', 'function packTopLabel()' in html and "'📥 ' + (word || '오프라인팩')" in html,
      'v124: 📥 오프라인팩 글자 라벨')
check('keep_topbar_fit', 'function fitAiChip(' in html and 'function topActsOverflow(' in html,
      'v124: 넘치면 짧은 라벨')
check('keep_topbar_v125', 'function fitLangSelect(' in html and 'id="uiLangProbe"' in html,
      'v125: 언어 선택 폭 맞춤')
check('keep_map_label', "uiT('map') || '🗺️ 지도'" in html, 'v123: 🗺️ 지도 라벨')
check('keep_key_guide_week', 'AI_ONBOARD_GAP_MS' in html and '7 * 24 * 60 * 60 * 1000' in html,
      'v123: 키 안내 7일 주기')
check('keep_key_guide_image', 'gemini-key-guide.png' in html, 'v121: 안내 이미지')
check('keep_hold_release', 'function holdEnd(' in html and 'function wireHoldRelease(' in html,
      'v124: 누르고 말하기 해제')
check('keep_dialog_wait', 'function dialogSilenceLeftMs(' in html, 'v124: 자동모드 남은 대기만')
check('keep_no_dialog_stop', 'dialogStopBtn' not in html, 'v123: 자동모드 정지 버튼 제거')

if fails:
    print('실패:', ', '.join(fails))
    sys.exit(1)
print('모두 통과 (%d개)' % checks[0])
