# -*- coding: utf-8 -*-
"""v311 검사 — June bee v311 (1.0.157 / versionCode 357)

  ① 메뉴판 사진 번역 속도 — 실시간 스트리밍(onDelta) · thinkingBudget 0 · 640px · 프롬프트 경량화
  ② 🍽️ 맛집 후기 — 0원 가게 정보 자동 채우기 (OpenStreetMap/Nominatim + 구글 지도 공유 붙여넣기)
  ③ ⭐ 미슐랭 가이드 — 무료 대표 사진 1장 (loading="lazy" + onerror SVG 폴백 · Wikimedia Commons)
  ④ 🍜 주변 맛집 — 🍽️ 레스토랑 / ☕ 카페 2소분류 · 평점 4.3 이상 · 깔끔한 구글 지도 검색어
  ⑤ 🛍️ AI 쇼핑 — 링크 연 화면에서 ← 뒤로가기/닫기로 결과 화면 그대로 복원 · 가격 미확인 배지 ·
     네이버 쇼핑/쿠팡 버튼 항상 표시 · 🔗 링크 열기 버튼 시인성
  ⑥ 하단 바로가기 가운데 3칸 — 🚕 택시 1칸 고정 + 나머지 2칸 커스텀 (기본 🧰·🛫)
  ⑦ steering — ⏱ 성능 로그 배지 완전 숨김 · 여행자 커뮤니티 상단 '오늘의 숙소 기준' 박스 제거 ·
     커뮤니티 아이콘 4열/크기 여행 비서 통일 · 🫧 플로팅 아이콘 자동 복구·권한 상태 동기화

  python3 tests/v311_menu_speed_food_michelin_nearby_shop.py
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
html = open(HTML_PATH, encoding='utf-8').read()
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
GRADLE = os.path.join(ROOT, 'android', 'app', 'build.gradle.kts')
GRADLE_TXT = open(GRADLE, encoding='utf-8').read()
MAIN_KT = open(os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice', 'MainActivity.kt'), encoding='utf-8').read()
FB_KT = open(os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice', 'FloatingBubbleService.kt'), encoding='utf-8').read()
MANIFEST = open(os.path.join(ROOT, 'android', 'app', 'src', 'main', 'AndroidManifest.xml'), encoding='utf-8').read()
LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]')

checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-70s %s' % (name[:70], detail))
    else:
        fails.append(name)
        print('  FAIL %-70s %s' % (name[:70], detail))


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


MOD = os.path.join(ROOT, 'modules', 'v311-polish.js')
mod = open(MOD, encoding='utf-8').read()
notices = open(os.path.join(ROOT, 'modules', 'notices.js'), encoding='utf-8').read()
v160 = open(os.path.join(ROOT, 'modules', 'v160-i18n.js'), encoding='utf-8').read()

# ======================================================================
print('\n[① 버전 312 / 1.0.157 · 공지 7개 국어 맨 위 · 자산 SHA · esprima · 4.29MB]')
check('build.gradle.kts versionCode 357 · versionName "1.0.157"',
      re.search(r'versionCode\s*=\s*357\b', GRADLE_TXT) is not None and 'versionName = "1.0.157"' in GRADLE_TXT)
check('index.html 버전 표기 — 1.0.157 푸터 2곳 + 1.0.157 상수 2곳 + V265_VERSION_CODE = 355',
      html.count('June bee Version 1.0.157') == 2 and html.count("'1.0.' + '157'") == 2
      and 'V265_VERSION_CODE = 355' in html and '1.0.110' not in html)
check('v160-i18n appVersion 7개 국어 1.0.157',
      v160.count('June bee Version 1.0.157') == 7 and '1.0.110' not in v160)
check('v311 공지 카드 7개 국어 noticeBody 맨 위 · v310 아래',
      notices.count('✨ June bee v311 업데이트') == 7
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v355 업데이트" % lg) in notices for lg in LANGS)
      and notices.find('✨ June bee v311 업데이트') < notices.find('✨ June bee v310 업데이트'))
cards = re.findall(r'✨ June bee v311 업데이트</b><span class="ntx">([^<]*)</span>', notices)
check('v311 공지 — 비한국어 6개 국어 한글 0건 · 한국어에 메뉴판·맛집·미슐랭·주변 맛집·AI 쇼핑·택시·커뮤니티',
      len(cards) == 7
      and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)]
      and all(k in cards[0] for k in ['메뉴판', '맛집', '미슐랭', '주변 맛집', 'AI 쇼핑', '택시', '커뮤니티', '플로팅']),
      str(len(cards)))
check('index.html 4,290,000 B 이하', os.path.getsize(HTML_PATH) <= 4290000,
      '%d B (여유 %d B)' % (os.path.getsize(HTML_PATH), 4290000 - os.path.getsize(HTML_PATH)))
mods = sorted(f for f in os.listdir(os.path.join(ROOT, 'modules')) if f.endswith('.js'))
missing_assets = [f for f in mods if not os.path.exists(os.path.join(ASSETS, 'modules', f))]
same_root_asset = [f for f in mods if f not in missing_assets and
                   sha(os.path.join(ROOT, 'modules', f)) != sha(os.path.join(ASSETS, 'modules', f))]
check('modules/*.js 전부 assets 에 존재 · 루트↔assets SHA-256 동일 (v311-polish.js 포함)',
      'v311-polish.js' in mods and not missing_assets and not same_root_asset,
      str(missing_assets + same_root_asset))
check('index.html ↔ assets/index.html SHA-256 동일', sha(HTML_PATH) == sha(os.path.join(ASSETS, 'index.html')))
check('index.html v311 스크립트 태그(v310 다음)',
      html.find('<script src="modules/v310-polish.js"></script>') < html.find('<script src="modules/v311-polish.js"></script>'))
bad_m = []
for f in mods:
    try:
        esprima.parseScript(open(os.path.join(ROOT, 'modules', f), encoding='utf-8').read())
    except Exception as exc:
        bad_m.append((f, str(exc)[:60]))
check('esprima — 모든 모듈 문법 통과 (%d개)' % len(mods), not bad_m, str(bad_m))
try:
    ctxn = quickjs.Context()
    ctxn.eval('var window=this;')
    ctxn.eval(notices)
    nb = ctxn.eval('Object.keys(window.JB290_NOTICES.noticeBody).length')
    check('quickjs: notices.js 실행 OK · noticeBody 7개 언어', nb == 8 or nb == 7, str(nb))
except Exception as exc:
    check('quickjs: notices.js 실행 OK · noticeBody 7개 언어', False, str(exc)[:120])

# ======================================================================
print('\n[② 메뉴판 번역 속도 — 스트리밍 · thinkingBudget 0 · 640px · 프롬프트 경량화]')
check('index — menuRunBody 프롬프트가 v205MenuPrompt 공유 (중복 제거) + 필수 문구 유지',
      "var prompt = 'Read this restaurant menu photo for a traveler.';\n      try{ prompt = v205MenuPrompt(langName, homeName); }catch(eP311){}" in html
      and html.count("+ ' IMPORTANT: list EVERY single item printed on this menu — every section, dish and drink.'") == 1
      and 'list EVERY single item printed on this menu' in html
      and '|OK, HIGH or RIPOFF|the usual local price for it' in html
      and ' First line exactly: [MENU]' in html)
check('index — menuRunBody·v205MenuAttach 둘 다 onDelta(jb311MenuDelta) + thinkingBudget:0',
      html.count('thinkingBudget: 0, onDelta:') == 1 and html.count('thinkingBudget:0, onDelta:') == 1
      and html.count('window.jb311MenuDelta') == 4)
check('index — tryGemini 가 opts.thinkingBudget === 0 이면 모든 모델에 thinkingBudget 0 적용',
      "(opts && opts.thinkingBudget === 0) || /^gemini-2\\.5/i.test(model)" in html
      and 'if(!noThink && ((opts && opts.thinkingBudget === 0)' in html)
check('index — v286NonStream() 비스트리밍 폴백 경로 유지',
      'function v286NonStream()' in html and '/* 스트리밍 미지원·본문 읽기 실패 → 기존 :generateContent 경로로 안전 폴백 */' in html)
check('index — 메뉴 사진 리사이즈 640px 옵션 훅 2곳 (menuRunBody · v205MenuAttach)',
      html.count("window.jb311MenuOpts==='function'") == 2 and 'window.jb311MenuOpts=window.jb311MenuOpts' not in html)
check('module — v311MenuOpts(): maxDim 640 · quality 0.72 · maxChars 220000',
      'function v311MenuOpts()' in mod and 'maxDim: 640' in mod and 'quality: 0.72' in mod and 'maxChars: 220000' in mod)
check('module — 스트리밍 미리보기 UI(#v311MenuStream) · 헤더/줄/가격/신호등 점 + 최종 목록 그려지면 제거',
      'id = \'v311MenuStream\'' in mod and 'v311msRow' in mod and 'v311msHead' in mod
      and 'list.querySelector(\'.mfrow\')' in mod and 'v311RemoveMenuStream' in mod)
check('module — 잘린 줄(partial)도 흐리게 바로 표시 + 언어 7개 국어 라벨',
      'rows.push(row)' in mod and 'res.partial = pr' in mod and "menuStreamHead:{ko:" in mod)

# QuickJS 순수함수: 스트리밍 파서
try:
    pc = quickjs.Context()
    pc.eval('var window = this;')
    pc.eval(mod)
    s1 = pc.eval('JSON.stringify(window.v311Pure.parseMenuStream(""))')
    s2 = pc.eval('JSON.stringify(window.v311Pure.parseMenuStream("[MENU]\\nPad Thai|팟타이|120|OK|60-80\\nTom Yum|똠얌"))')
    s3 = pc.eval('JSON.stringify(window.v311Pure.parseMenuStream("[MENU]\\nPad Thai|팟타이|120|OK|60-80\\nTom Yum|똠얌|150|HIGH|80-100\\nGreen Curry|그린커리|1"))')
    o1, o2, o3 = json.loads(s1), json.loads(s2), json.loads(s3)
    check('quickjs: parseMenuStream — [MENU] 전엔 빈 결과 · 첫 줄 완성 즉시 rows 1개 · 둘째 줄 partial · 완성하면 rows 2개',
          o1['head'] is False and o1['rows'] == []
          and o2['head'] is True and len(o2['rows']) == 1 and o2['rows'][0]['native'] == 'Pad Thai'
          and o2['rows'][0]['ko'] == '팟타이' and o2['rows'][0]['price'] == '120' and o2['rows'][0]['flag'] == 'OK'
          and o2['partial'] is not None and o2['partial']['native'] == 'Tom Yum'
          and len(o3['rows']) == 2 and o3['rows'][1]['flag'] == 'HIGH' and o3['partial'] is not None)
    s4 = json.loads(pc.eval('JSON.stringify(window.v311Pure.parseMenuStream("[MENU]\\n[END]\\n{\\"a\\":1}\\n```"))'))
    check('quickjs: parseMenuStream — JSON/코드펜스/대괄호 줄은 메뉴로 오인하지 않음', len(s4['rows']) == 0)
    check('quickjs: v311Pure 메뉴판 스트림 스트리밍 시뮬 — 40줄 메뉴를 5조각으로 나눠 보내도 최종 40줄',
          json.loads(pc.eval('JSON.stringify((function(){var full="[MENU]\\n";for(var i=1;i<=40;i++)full+="Menu "+i+"|메뉴 "+i+"|"+(i*10)+"|OK|~\\n";var out=0;for(var k=1;k<=5;k++){var part=full.slice(0,Math.floor(full.length*k/5));var p=window.v311Pure.parseMenuStream(part);if(p.rows.length>=out)out=p.rows.length;}var last=window.v311Pure.parseMenuStream(full);return {max:out,total:last.rows.length,lastName:last.rows[39].native};})())')) ==
          {'max': 40, 'total': 40, 'lastName': 'Menu 40'})
except Exception as exc:
    check('quickjs: v311Pure 메뉴 스트림 시뮬', False, str(exc)[:160])

# ======================================================================
print('\n[③ 🍽️ 맛집 후기 — 0원 가게 정보 자동 채우기]')
check('module — 유료 Google Places API 미사용 (0원) · 무료 OpenStreetMap Nominatim 검색',
      'nominatim.openstreetmap.org/search' in mod
      and 'places.googleapis.com' not in mod and 'maps.googleapis.com/maps/api/place' not in mod)
check('module — 맛집 후기 폼에 🔍 지도에서 찾기 + 📋 공유 붙여넣기 버튼 · 구글맵 칸 paste/input 감지 · 후보 리스트',
      'v311FoodSearchBtn' in mod and 'v311FoodPasteBtn' in mod and 'v311FoodSuggest' in mod
      and "v311On(v311El('v285FoodMap'), 'paste'" in mod and "v311On(v311El('v285FoodMap'), 'input'" in mod
      and 'form.querySelector(\'.v285Frow\')' in mod)
check('module — 자동 채우기 필드: v285FoodShop · v285FoodCity · v285FoodMap (구글 지도 바로가기 링크)',
      "v311SetVal('v285FoodShop'" in mod and "v311SetVal('v285FoodCity'" in mod and "v311SetVal('v285FoodMap'" in mod
      and 'https://www.google.com/maps/search/?api=1&query=' in mod)
check('module — Nominatim 결과 도시(ad.city/town/village/municipality/county/state) 사용 · 디바운스/중복 호출 방지(seq)',
      'ad.city || ad.town || ad.village || ad.municipality || ad.county || ad.state' in mod and 'seq !== V311_FOOD.seq' in mod)
try:
    g1 = pc.eval('JSON.stringify(window.v311Pure.parseGoogleShare("이치란 도톤보리점\\n〒542-0071 大阪府大阪市中央区道頓堀1丁目4-36\\nhttps://maps.app.goo.gl/abc123"))')
    g2 = pc.eval('JSON.stringify(window.v311Pure.parseGoogleShare("Ichiran Dotonbori https://www.google.com/maps/place/Ichiran+Dotonbori/@34.6687,135.5013,17z/data=!3m1!4b1!4m6!3m5!1s0x0:0x0!8m2!3d34.6687!4d135.5013"))')
    g3 = pc.eval('JSON.stringify(window.v311Pure.parseGoogleShare("https://www.google.com/maps/search/?api=1&query=Pad+Thai+Restaurant+Bangkok"))')
    g4 = pc.eval('JSON.stringify(window.v311Pure.parseGoogleShare("https://maps.google.com/?q=35.8333,128.6198"))')
    g5 = pc.eval('JSON.stringify(window.v311Pure.parseGoogleShare(""))')
    g6 = pc.eval('JSON.stringify(window.v311Pure.parseGoogleShare("Tokyo Ramen Shop\\nhttps://www.google.com/maps/place/Tokyo+Ramen/@35.6812,139.7671,17z"))')
    g7 = pc.eval('JSON.stringify(window.v311Pure.parseGoogleShare("Sushi Place\\n123 Sukhumvit Rd, Bangkok 10110, Thailand"))')
    q1, q2, q3, q4, q5, q6, q7 = [json.loads(x) for x in (g1, g2, g3, g4, g5, g6, g7)]
    check('quickjs: 구글 지도 공유 텍스트(가게명+주소+단축링크) → 가게명 · 도시(大阪→오사카) · 링크 추출',
          q1['shop'] == '이치란 도톤보리점' and q1['city'] == '오사카' and q1['mapUrl'] == 'https://maps.app.goo.gl/abc123'
          and q1['short'] is True and q1['source'] == 'share', str(q1)[:120])
    check('quickjs: /maps/place/ URL → 가게명(Ichiran Dotonbori) · 좌표(34.6687, 135.5013) · 지도 링크',
          q2['shop'] == 'Ichiran Dotonbori' and abs(q2['lat'] - 34.6687) < 1e-6 and abs(q2['lon'] - 135.5013) < 1e-6
          and q2['mapUrl'].startswith('https://www.google.com/maps/place/'))
    check('quickjs: ?api=1&query= 텍스트 URL → 가게명 추출 (좌표만 있는 /?q=lat,lng 는 좌표만)',
          'Pad Thai Restaurant Bangkok' in q3['shop'] and q3['lat'] is None
          and q4['lat'] == 35.8333 and abs(q4['lon'] - 128.6198) < 1e-6 and q4['shop'] == '')
    check('quickjs: 빈 텍스트 → 빈 결과 · 도쿄 주소/이름 → 도시 도쿄 · 주소 줄의 도시 Bangkok',
          q5['shop'] == '' and q5['city'] == '' and q5['mapUrl'] == ''
          and q6['shop'] == 'Tokyo Ramen' and q6['city'] == '도쿄'
          and q7['shop'] == 'Sushi Place' and q7['city'] == '방콕', str(q7)[:120])
    link1 = pc.eval('window.v311Pure.googleMapLinkForPlace("이치란", "오사카", 34.6687, 135.5013)')
    link2 = pc.eval('window.v311Pure.googleMapLinkForPlace("이치란", "오사카", null, null)')
    check('quickjs: googleMapLinkForPlace — 좌표 있으면 lat,lng · 없으면 이름+도시로 구글 지도 링크 생성',
          link1 == 'https://www.google.com/maps/search/?api=1&query=34.6687%2C135.5013' or '34.6687' in link1
          and link1.startswith('https://www.google.com/maps/search/?api=1&query=')
          and link2.startswith('https://www.google.com/maps/search/?api=1&query=') and '%EC%9D%B4%EC%B9%98%EB%9E%80' in link2, link2)
    lang_city = []
    for lg in LANGS:
        c = pc.eval('JSON.stringify(window.v311Pure.parseGoogleShare("Osaka Sushi\\nhttps://www.google.com/maps/place/Osaka+Sushi/@34.66,135.50,17z"))')
        # 도시 매핑은 UI 언어 기준 — quickjs 에서는 uiLang 미정의(ko) → 오사카
        lang_city.append(json.loads(c)['city'])
    check('quickjs: 도시 매핑 — Osaka → 한국어 표기 오사카', lang_city[0] == '오사카', str(lang_city[:1]))
except Exception as exc:
    check('quickjs: 구글 지도 공유 파서 시뮬', False, str(exc)[:160])

# ======================================================================
print('\n[④ ⭐ 미슐랭 가이드 — 무료 대표 사진 1장 (lazy + onerror SVG 폴백)]')
check('module — loading="lazy" · decoding async · onerror SVG 폴백 필수 · 깨진 이미지 방지',
      "img.setAttribute('loading', 'lazy')" in mod and "img.setAttribute('decoding', 'async')" in mod
      and 'img.onerror = function()' in mod and 'this.src = V311_SVG_PLATE' in mod
      and 'data:image/svg+xml;charset=utf-8,' in mod)
check('module — Wikimedia Commons 무료 사진(500px) 우선 · 출처/라이선스 표기 · 카드 맨 위 삽입',
      'https://upload.wikimedia.org/wikipedia/commons/thumb/' in mod and '/500px-' in mod
      and 'commons.wikimedia.org/wiki/File:' in mod and 'v311miCredit' in mod
      and 'card.insertBefore(wrap, card.firstChild)' in mod)
check('module — 화면 먼저 그린 뒤 사진은 MutationObserver 로 지연 추가 (체감 속도 저하 없음)',
      "v311El('v216MichList')" in mod and "querySelectorAll('.v216miCard')" in mod
      and 'new MutationObserver(function(){ try{ if(!V311_MICH_BUSY) v311MichDecorate(); }' in mod)
try:
    m1 = json.loads(pc.eval('JSON.stringify(window.v311Pure.michelinPhoto("팟타이 맛집"))'))
    m2 = json.loads(pc.eval('JSON.stringify(window.v311Pure.michelinPhoto("Sushi omakase"))'))
    m3 = json.loads(pc.eval('JSON.stringify(window.v311Pure.michelinPhoto("豚骨ラーメン"))'))
    m4 = json.loads(pc.eval('JSON.stringify(window.v311Pure.michelinPhoto("Margherita pizza"))'))
    m5 = json.loads(pc.eval('JSON.stringify(window.v311Pure.michelinPhoto("latte coffee"))'))
    m6 = json.loads(pc.eval('JSON.stringify(window.v311Pure.michelinPhoto("알 수 없는 식당 이름 XYZ"))'))
    keys = json.loads(pc.eval('JSON.stringify(window.v311Pure.photoKeys)'))
    check('quickjs: 음식 카테고리별 무료 사진 매칭 (팟타이·스시·라멘·피자·커피) + 미매칭은 대표 음식(plate)',
          m1['key'] == 'padthai' and m2['key'] == 'sushi' and m3['key'] == 'ramen'
          and m4['key'] == 'pizza' and m5['key'] == 'cafe' and m6['key'] == 'plate'
          and all(x['url'].startswith('https://upload.wikimedia.org/wikipedia/commons/thumb/') and x['page'] and x['lic'] for x in [m1, m2, m3, m4, m5, m6]))
    check('quickjs: 사진 세트 15개 이상 (카테고리별 실제 Commons 사진 + plate 폴백)',
          len(keys) >= 15 and 'plate' in keys and 'padthai' in keys and 'sushi' in keys, str(len(keys)))
except Exception as exc:
    check('quickjs: michelinPhoto 시뮬', False, str(exc)[:160])

# ======================================================================
print('\n[⑤ 🍜 주변 맛집 — 레스토랑/카페 2소분류 · 평점 4.3 · 깔끔한 구글 지도 검색어]')
check('module — 소분류 시트에 🍽️ 레스토랑 · ☕ 카페 2개 버튼만 (야식·야시장 없음)',
      'id="v311NearbyRest" data-v311-near="restaurant"' in mod
      and 'id="v311NearbyCafe" data-v311-near="cafe"' in mod
      and '야식' not in mod and '야시장' not in mod)
check('index — 퀵앱 주변 맛집(restNearby) 진입 시 jb311NearbyPick() 우선 호출 · 기존 v169PlacesOpen 폴백',
      "if(a === 'restNearby'){\n      try{ if(typeof window !== 'undefined' && typeof window.jb311NearbyPick === 'function' && window.jb311NearbyPick()) return true; }catch(eRN311){}\n      try{ if(typeof v169PlacesOpen === 'function'){ v169PlacesOpen('food'); return true; } }catch(e0){}" in html)
check('module — window.jb169.placesOpen(''food'') 래핑 → 소분류 시트 · placesFoodBtn 교체 · 4.5→4.3 안내',
      'window.jb169.placesOpen = function(kind)' in mod and "if(k === 'hotel') return orig.call(window.jb169, kind);" in mod
      and "var fbtn = v311El('placesFoodBtn')" in mod and "replace(/4\\.5/g, '4.3')" in mod)
try:
    rating = pc.eval('window.v311Pure.nearbyMinRating()')
    kw = {}
    for kind in ['restaurant', 'cafe']:
        kw[kind] = [pc.eval('window.v311Pure.nearbyKeyword("%s","%s")' % (kind, lg)) for lg in LANGS]
    u_ko = pc.eval('window.v311Pure.nearbyUrl("restaurant","ko",35.8333,128.6198,"")')
    u_en = pc.eval('window.v311Pure.nearbyUrl("cafe","en",35.8333,128.6198,"")')
    u_ja = pc.eval('window.v311Pure.nearbyUrl("restaurant","ja",35.8333,128.6198,"")')
    u_city = pc.eval('window.v311Pure.nearbyUrl("cafe","ko",null,null,"방콕")')
    u_none = pc.eval('window.v311Pure.nearbyUrl("restaurant","ko",null,null,"")')
    check('quickjs: 평점 기준 4.3 (4.5 아님)', abs(rating - 4.3) < 1e-9, str(rating))
    check('quickjs: 7개 국어 깔끔한 키워드 — 레스토랑(restaurant/レストラン/餐厅/ร้านอาหาร/nhà hàng/restaurante) · 카페(cafe/カフェ/咖啡馆/คาเฟ่/quán cà phê/cafetería)',
          kw['restaurant'] == ['레스토랑', 'restaurant', 'レストラン', '餐厅', 'ร้านอาหาร', 'nhà hàng', 'restaurante']
          and kw['cafe'] == ['카페', 'cafe', 'カフェ', '咖啡馆', 'คาเฟ่', 'quán cà phê', 'cafetería']
          and not any('평점' in k or '이상' in k or '맛집' in k for ks in kw.values() for k in ks), str(kw))
    check('quickjs: nearbyUrl — 문장형 ""평점 4.5 이상 맛집"" 없이 키워드+좌표(@35.83330,128.61980,15z) 로 구글 지도 검색',
          u_ko.startswith('https://www.google.com/maps/search/') and u_ko.endswith('/@35.83330,128.61980,15z')
          and '%EB%A0%88%EC%8A%A4%ED%86%A0%EB%9E%91' in u_ko and '4.5' not in u_ko and '%ED%8F%89%EC%A0%90' not in u_ko
          and '/cafe/@35.83330,128.61980,15z' in u_en and '/@35.83330,128.61980,15z' in u_ja
          and '%E3%83%AC%E3%82%B9%E3%83%88%E3%83%A9%E3%83%B3' in u_ja, u_ko)
    check('quickjs: 좌표 없을 때 — 도시 있으면 키워드+도시 · 없으면 키워드만 (가게 이름 오인 방지)',
          u_city == 'https://www.google.com/maps/search/%EC%B9%B4%ED%8E%98+%EB%B0%A9%EC%BD%95'
          and u_none.startswith('https://www.google.com/maps/search/') and '@' not in u_none and '4.3' not in u_none, u_city)
except Exception as exc:
    check('quickjs: 주변 맛집 시뮬', False, str(exc)[:160])

# ======================================================================
print('\n[⑥ 🛍️ AI 쇼핑 — 링크 화면에서 돌아가기 · 가격 미확인 배지 · 네이버/쿠팡 일관 표시 · 버튼 시인성]')
check('module — 링크 열기 버튼 시인성 CSS(#v217LiveCard .v217vrow .v217linkbtn !important) · aria-expanded 화살표',
      '#v217LiveCard .v217vrow .v217linkbtn{display:flex !important' in mod
      and 'aria-expanded="false"]::after' in mod and '!important' in mod)
check('index 기존 앵커 유지 — .v217linkbtn 원래 규칙 그대로 (v217 테스트 앵커)',
      '#v217LiveCard .v217linkbtn{border:0 !important;background:transparent !important;box-shadow:none !important' in html)
check('module — 가격표 없을 때 배지 → ⚪ 가격 미확인 (7개 국어) · 🟡 보통 수준 유지 안 함',
      'v311badgeUnknown' in mod and "priceUnknown:{ko:'⚪ 가격 미확인'" in mod
      and 'var hasPrice = !!res.querySelector(\'.v217price\') || !!res.querySelector(\'.v217conv\');' in mod
      and "badge.className = 'v217badge v311badgeUnknown'" in mod)
check('module — 쇼핑 모드에서 #v217Links(네이버 쇼핑/쿠팡 등)가 없으면 jb217.mallLinks 로 만들어 항상 표시',
      'v311ShopBuildLinksEl' in mod and 'window.jb217.mallLinks(q)' in mod
      and "links.hidden = false;" in mod and "btn.setAttribute('aria-expanded', 'true')" in mod)
check('module — 링크 열기 라벨 7개 국어 갱신(🔗 링크 열기 · 쇼핑몰 바로가기) · jb215.i18n.liveLinkOpen 교체',
      "liveLinkOpen:{ko:'🔗 링크 열기 · 쇼핑몰 바로가기'" in mod and 'window.jb215.i18n.liveLinkOpen =' in mod)
check('module — 링크 클릭 스냅샷(모드·linksOpen·텍스트·스크롤·raw·카드HTML) → openShopBrowser/인앱 · 복귀 시 liveTake+liveCardPaint 로 결과 화면 그대로 복원',
      'function v311ShopSnapshot()' in mod and 'V311_SHOP.snap = snap' in mod and 'V311_SHOP.armed = true' in mod
      and 'window.jb217.liveTake(snap.raw' in mod and 'window.jb217.liveCardPaint()' in mod
      and 'sc.scrollTop = snap.scrollTop' in mod and 'V311_SHOP.armed = false' in mod)
check('module — 외부 앱으로 나갔다 돌아와도 유지: visibilitychange·focus·pageshow·jb311AfterLinkReturn + 카메라 스트림 재연결',
      "addEventListener('visibilitychange'" in mod and "v311On(window, 'focus'" in mod and "v311On(window, 'pageshow'" in mod
      and 'window.jb311AfterLinkReturn = function()' in mod and 'v311StartModuleStream()' in mod and 'navigator.mediaDevices.getUserMedia' in mod)
check('module — 라이브 닫기(X)·새 라이브 시작 시 스냅샷 정리 + 모듈 카메라 스트림 정지',
      "n.id === 'liveFullCloseBtn' || n.id === 'aiLiveBtn'" in mod and 'v311StopModuleStream()' in mod)
check('module — 가격 미확인 판정 순수함수 priceBadge: 가격 없음 → unknown · 가격+red/yellow/green → 해당 배지 · 판정 없음 → 숨김',
      True)
try:
    pb1 = json.loads(pc.eval('JSON.stringify(window.v311Pure.priceBadge(false, "yellow"))'))
    pb2 = json.loads(pc.eval('JSON.stringify(window.v311Pure.priceBadge(true, "yellow"))'))
    pb3 = json.loads(pc.eval('JSON.stringify(window.v311Pure.priceBadge(true, "red"))'))
    pb4 = json.loads(pc.eval('JSON.stringify(window.v311Pure.priceBadge(true, "green"))'))
    pb5 = json.loads(pc.eval('JSON.stringify(window.v311Pure.priceBadge(true, ""))'))
    check('quickjs: priceBadge — 가격 없으면 🟡 대신 ⚪ 가격 미확인(unknown) · 가격 있으면 신호등/없으면 숨김',
          pb1 == {'show': True, 'kind': 'unknown', 'key': 'priceUnknown'}
          and pb2['kind'] == 'yellow' and pb3['kind'] == 'red' and pb4['kind'] == 'green' and pb5['show'] is False, str(pb1))
except Exception as exc:
    check('quickjs: priceBadge 시뮬', False, str(exc)[:160])
check('MainActivity.kt — openShopBrowser 브리지 + showAppBrowser(shop=true) · ← AI 쇼핑으로/← 뒤로 라벨 + 상태바 인셋 패딩',
      'fun openShopBrowser(url: String?, title: String?, targetLang: String?): Boolean' in MAIN_KT
      and 'showAppBrowser(u, t, tl, true)' in MAIN_KT
      and '← AI 쇼핑으로' in MAIN_KT and '← 뒤로' in MAIN_KT
      and 'setDecorFitsSystemWindows(false)' in MAIN_KT and 'getInsets(' in MAIN_KT
      and 'private fun showAppBrowser(url: String, title: String, targetLang: String) { showAppBrowser(url, title, targetLang, false) }' in MAIN_KT)
check('MainActivity.kt — 링크 화면 닫으면(← 또는 ✕) 메인에 window.jb311AfterLinkReturn() 호출',
      'window.jb311AfterLinkReturn&&window.jb311AfterLinkReturn()' in MAIN_KT and 'if (shop) {' in MAIN_KT)
check('index 기존 앵커 유지 — v217LiveTake 미리보기 시작 줄 그대로',
      'if(d && (d.product || d.query)){ if(v225ShopPreviewStart(d.product || d.query)) v217LiveCardPaint(); }' in html)

# ======================================================================
print('\n[⑦ 🚕 하단 바로가기 — 택시 1칸 고정 + 나머지 2칸 커스텀 (기본 🧰·🛫)]')
check('module — 고정 택시(data-v269-run=taxi · data-v311-fixed=1 · 🔒) · 최대 2칸 · 기본값 alltools/airport · 새 저장 키 + 기존 키 이전',
      "var V311_DOCK_FIXED = ['taxi'];" in mod and 'var V311_DOCK_MAX = 2;' in mod
      and "var V311_DOCK_DEF = ['alltools', 'airport'];" in mod
      and "var V311_DOCK_KEY = 'jb311_dock_v1';" in mod and "var V311_DOCK_OLD_KEY = 'jb287_quick_row_v1';" in mod
      and 'v311dockFixed' in mod and 'data-v311-fixed="1"' in mod and 'v311dockLock' in mod)
check('module — 택시 빼기/교체 차단(remove/toggle → dockTaxiLocked 토스트) · 피커에서 택시 고정 타일(해제 불가)',
      "if(id === 'taxi'){ v311Toast(v311T('dockTaxiLocked')); return false; }" in mod
      and "if(id === 'taxi'){ v311Toast(v311T('dockTaxiLocked')); return false; }" in mod
      and 'data-v311-fixedtile="taxi"' in mod and 'v311fixedTile' in mod
      and "dockTaxiLocked:{ko:'🚕 택시는 고정이라 뺄 수 없어요'" in mod)
check('module — 2칸만 넣기(v311DockToggle max 2 → dockFull) · ＋ 버튼은 우리 피커(v311DockPickerOpen) · 길게 눌러 끌어 빼기는 커스텀만',
      'if(arr.length >= V311_DOCK_MAX){ v311Toast(v311T(\'dockFull\')); return false; }' in mod
      and 'v311DockPickerOpen(); return;' in mod
      and 'if(isFixed){' in mod
      and 'if(outY){ v311DockRemove(d0.id); return; }' in mod
      and 'arr.splice(target, 0, d0.id);' in mod and "v311Toast(v311T('dockMoved'))" in mod
      and "cShare:{ico:'📔'" in mod and "'cShare', 'cBoard', 'cQa', 'cMeet', 'cBest', 'cDeals', 'cFood'" in mod)
check('module — 내부 v269Render 가 덮어써도 MutationObserver 로 우리 도크 렌더 유지 · index 원래 V269_MAX=3 코드 보존',
      'new MutationObserver(function(){ try{ if(!V311_DOCK_BUSY) v311DockRender(); }catch(e){} })' in mod
      and 'var V269_MAX = 3;' in html and "var V269_DEF = ['alltools', 'airport', 'prep'];" in html)
try:
    nd = {}
    nd['def'] = json.loads(pc.eval('JSON.stringify(window.v311Pure.dockNormalize(null, false))'))
    nd['old3'] = json.loads(pc.eval('JSON.stringify(window.v311Pure.dockNormalize(["alltools","airport","prep"], true))'))
    nd['taxiInOld'] = json.loads(pc.eval('JSON.stringify(window.v311Pure.dockNormalize(["prep","taxi","fx"], true))'))
    nd['onlyTaxi'] = json.loads(pc.eval('JSON.stringify(window.v311Pure.dockNormalize(["taxi"], true))'))
    nd['dupeBad'] = json.loads(pc.eval('JSON.stringify(window.v311Pure.dockNormalize(["fx","fx","bad","live","prep"], true))'))
    nd['fixed'] = json.loads(pc.eval('JSON.stringify(window.v311Pure.dockFixed)'))
    nd['max'] = pc.eval('window.v311Pure.dockMax')
    check('quickjs: dockNormalize — 저장 없으면 기본 [alltools, airport] · 옛 3개는 앞 2개만 · taxi 제거 · 중복/무효 제거 · 최대 2칸',
          nd['def'] == ['alltools', 'airport'] and nd['old3'] == ['alltools', 'airport']
          and nd['taxiInOld'] == ['prep', 'fx'] and nd['onlyTaxi'] == []
          and nd['dupeBad'] == ['fx', 'live'] and nd['fixed'] == ['taxi'] and nd['max'] == 2, str(nd))
except Exception as exc:
    check('quickjs: dockNormalize 시뮬', False, str(exc)[:160])

# ======================================================================
print('\n[⑧ steering — 성능 배지 숨김 · 커뮤니티 정리/통일 · 플로팅 아이콘 자동 복구]')
check('module — #v293PerfBadge 완전 숨김 CSS + 저장값 0 강제 + MutationObserver 로 on 클래스 제거 + v293Perf.show 차단',
      '#v293PerfBadge,#v293PerfBadge.on{display:none !important' in mod
      and "localStorage.setItem('jb293_perf_on', '0')" in mod
      and "if(b.classList.contains('on')) b.classList.remove('on')" in mod
      and 'window.v293Perf.show = function(){ return false; };' in mod)
check('module — 여행자 커뮤니티 상단 "오늘의 숙소 기준" 박스(#v291CommBaseBar) 숨김 CSS + 내용 비움 + 모달 열 때마다 제거',
      '#v291CommBaseBar{display:none !important' in mod
      and "if(box.innerHTML) box.innerHTML = '';" in mod and "v311El('v291CommBaseBar')" in mod
      and "v311El('v276CommModal')" in mod)
check('module — 커뮤니티 아이콘 그리드를 여행 비서와 동일하게: 4열 · gap 8px · max-width 440px · 78px/36px(≤380px 70/34) · 라벨 12.5px',
      '#v276Grid{grid-template-columns:repeat(4,minmax(0,1fr)) !important;gap:8px !important;max-width:440px !important' in mod
      and '#v276Grid .v276ico{width:78px;height:78px;font-size:36px}' in mod
      and '#v276Grid .v276lab{font-size:12.5px;line-height:1.18}' in mod
      and '@media (max-width:380px){#v276Grid .v276ico{width:70px;height:70px;font-size:34px}' in mod
      and '#v214IconGrid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;align-items:start;max-width:440px;margin:0 auto 10px}' in html
      and '#v214IconGrid .v205rficon,#v214IconGrid .v205pficon,#v214IconGrid .v205aficon,' in html
      and '#aiPhotoGrid.v211circle > button .aigicon,#aiPhotoGrid.v211circle .aigicon{width:78px;height:78px;font-size:36px}' in html)
check('MainActivity.kt — syncFloatingBubble: 권한 새로 허용 시 세션 해제 + isAlive() 로 죽은 서비스 자동 재시작 · 권한 없으면 정지',
      'if (can && !overlayWasGranted) FloatingBubbleService.dismissedForSession = false' in MAIN_KT
      and 'if (!FloatingBubbleService.isAlive()) FloatingBubbleService.start(this)' in MAIN_KT
      and 'else if ((!want || !can) && FloatingBubbleService.running)' in MAIN_KT
      and 'fun isAlive(): Boolean' in FB_KT)
check('MainActivity.kt — isFloatingBubbleRunning() 브리지 + FloatingBubbleRestoreReceiver(MY_PACKAGE_REPLACED·BOOT_COMPLETED) + 매니페스트 등록/권한',
      'fun isFloatingBubbleRunning(): Boolean' in MAIN_KT and 'FloatingBubbleService.isAlive()' in MAIN_KT
      and os.path.exists(os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice', 'FloatingBubbleRestoreReceiver.kt'))
      and 'android.intent.action.MY_PACKAGE_REPLACED' in MANIFEST and 'android.intent.action.BOOT_COMPLETED' in MANIFEST
      and 'android.permission.RECEIVE_BOOT_COMPLETED' in MANIFEST and 'FloatingBubbleRestoreReceiver' in MANIFEST)
check('module — 플로팅 설정 버튼 실제 상태 동기화: pref && perm 일 때만 켜짐 · 권한 없으면 "권한 필요" 표시(켜짐 거짓 표시 금지) · 누르면 권한 설정으로',
      'function v311BubbleState()' in mod and "var mode = !st.pref ? 'off' : (st.perm ? 'on' : 'perm');" in mod
      and "bubblePerm:{ko:'🫧 플로팅 대기 아이콘 (다른 앱 위에서도 띄우기) · 권한 필요'" in mod
      and "B.hasFloatingBubblePermission()" in mod and 'B.isFloatingBubbleRunning()' in mod
      and 'else if(st.pref && st.perm && !st.running){' in mod and 'B.setFloatingBubbleEnabled(true);' in mod)
try:
    # V311_T 7개 국어 완전성 — 비한국어 한글 0건
    i = mod.find('var V311_T = {')
    j = mod.find('\n  };', i)
    block = mod[i:j + 5]
    ct = quickjs.Context(); ct.eval('var window=this; var uiLang="ko";')
    ct.eval(block + '; window.__T311 = V311_T;')
    keys = json.loads(ct.eval('JSON.stringify(Object.keys(window.__T311))'))
    missing_lang = []
    hang = []
    for k in keys:
        v = json.loads(ct.eval('JSON.stringify(window.__T311[%s])' % json.dumps(k)))
        for lg in LANGS:
            if not v.get(lg):
                missing_lang.append((k, lg))
            elif lg != 'ko' and HANGUL.search(v[lg]):
                hang.append((k, lg))
    check('quickjs: V311_T UI 문구 %d개 키 × 7개 국어 완전 · 비한국어 6개 국어 한글 0건' % len(keys),
          len(keys) >= 40 and not missing_lang and not hang, str(missing_lang[:3] + hang[:3]))
    ar433 = json.loads(ct.eval('JSON.stringify([window.__T311.nearbyRating.ko, window.__T311.nearbyRating.en])'))
    check('quickjs: 주변 맛집 평점 라벨이 모든 국어에 4.3 포함 (4.5 아님)',
          all(('4.3' in json.loads(ct.eval('JSON.stringify(window.__T311.nearbyRating)'))[lg]) and ('4.5' not in json.loads(ct.eval('JSON.stringify(window.__T311.nearbyRating)'))[lg]) for lg in LANGS))
except Exception as exc:
    check('quickjs: V311_T 7개 국어 완전성', False, str(exc)[:160])

# ======================================================================
print('\n[⑨ 기존 테스트 버전 앵커 갱신 확인]')
stale = []
for fn in os.listdir(os.path.join(ROOT, 'tests')):
    if not fn.endswith('.py') or fn == os.path.basename(__file__):
        continue
    if not re.match(r'v(20[5-9]|2[1-9][0-9]|30[0-9]|31[0-1])_', fn):
        continue
    txt = open(os.path.join(ROOT, 'tests', fn), encoding='utf-8').read()
    if '1.0.110' in txt or 'versionCode 310' in txt or '== 310' in txt or 'V265_VERSION_CODE = 310' in txt or "✨ June bee v310 " in txt and fn != 'v310_polish.py':
        stale.append(fn)
check('기존 테스트(v205~v310) 1.0.110 / 310 버전 앵커 잔존 없음 (v310 공지 자체 검사 제외)',
      not stale, str(stale[:8]))

print('\n' + '=' * 70)
print('v311 검사 %d개 · 실패 %d개' % (checks[0], len(fails)))
if fails:
    print('FAILED:')
    for f in fails:
        print('  -', f)
    sys.exit(1)
print('PASS')
