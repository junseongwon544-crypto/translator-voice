#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v360 검사 — June bee v361 (1.0.165 / versionCode 361)
  ① 🏞️ GPS 명소 사진 카드 소스 개선 (modules/v358-place-photo.js)
     · 1순위 Wikimedia Commons 파일 지오서치(generator=geosearch · ggscoord/ggsradius/ggsnamespace=6/ggslimit=30)
       → 학교·역·관공서·아파트·병원·교회·주유소·가게·도로표지… 제외 키워드 거르기 · 가장 가까운 1장(언어 이름 우선)
       → 960px 썸네일 · extmetadata ImageDescription/ObjectName 한 줄 이름 · 거리 + '탭하면 지도로'
     · 2순위 Wikipedia GeoSearch — pageimage 있는 문서 + 문서 설명 명소 키워드(공원·호수·산·사찰·박물관…) 통과분만
     · 3순위 기본 풍경 4종 · 그라데이션 · 캐시 키에 소스 버전 ':c1' (기존 v358 캐시 자동 무효화)
  ② 🔤 뚝 떨어진 항공권 도시명 — CITY_R 150+ 코드 × 7개 국어 · 모르는 코드는 코드 그대로 · 출발지(SEL→서울)도 도시명 · v355 팝업/1줄 바 공유
  ③ 버전 1.0.165 / 361 · 공지 v361 7개 국어 · index ≤ 4,290,000 B · assets 미러 · esprima · 금지 권한 0

  LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v359_place_photo_commons.py
"""
import base64
import datetime
import hashlib
import json
import os
import re
import sys
import time
import urllib.parse

import esprima

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
DEFAULT = os.path.join(ROOT, 'index.html')
path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT
html = open(path, encoding='utf-8').read()
ASSETS_DIR = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
ASSETS = os.path.join(ASSETS_DIR, 'index.html')
MOD_DIR = os.path.join(ROOT, 'modules')
ANDROID = os.path.join(ROOT, 'android')
GRADLE_TXT = open(os.path.join(ANDROID, 'app', 'build.gradle.kts'), encoding='utf-8').read()
MANIFEST = open(os.path.join(ANDROID, 'app', 'src', 'main', 'AndroidManifest.xml'), encoding='utf-8').read()


def mod(f):
    return open(os.path.join(MOD_DIR, f), encoding='utf-8').read()


PLACE = mod('v358-place-photo.js')
FLIGHTS = mod('v347-flights.js')
DEALS = mod('v355-deals-banner.js')
V160 = mod('v160-i18n.js')
V349F = mod('v349-fixes.js')
V342B = mod('v342-beechat-error-report.js')
NOTICES = mod('notices.js')
GEMS = mod('v347-gems.js')
SHOTS = os.environ.get('SHOT_DIR', '/workspace/work/v361-shots/reg-v359')
os.makedirs(SHOTS, exist_ok=True)

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[가-힣]')
checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-100s %s' % (name, str(detail)[:150]))
    else:
        fails.append(name)
        print('  FAIL %-100s %s' % (name, str(detail)[:300]))


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def obj_body(text, key):
    m = re.search(r"(?:^|[{,\s])" + re.escape(key) + r"\s*:\s*\{", text)
    if not m:
        return None
    i = m.end() - 1
    depth = 0
    inq = False
    q = ''
    out = []
    n = len(text)
    while i < n:
        ch = text[i]
        if inq:
            out.append(ch)
            if ch == chr(92) and i + 1 < n:
                out.append(text[i + 1]); i += 2; continue
            if ch == q:
                inq = False
        else:
            if ch == "'" or ch == '"':
                inq = True; q = ch; out.append(ch)
            elif ch == '{':
                depth += 1
                if depth > 1:
                    out.append(ch)
            elif ch == '}':
                depth -= 1
                if depth == 0:
                    break
                out.append(ch)
            else:
                out.append(ch)
        i += 1
    return ''.join(out)


def row7(text, key):
    body = obj_body(text, key)
    if body is None:
        return None
    row = {}
    for k, v in re.findall(r"(ko|en|ja|zh|th|vi|es)\s*:\s*'((?:\\.|[^'\\])*)'", body):
        row[k] = v.replace(chr(92) + chr(39), chr(39))
    return row if len(row) == 7 else None


# ======================================================================
print('\n[① 버전 361 / 1.0.165 · index ≤ 4,290,000 B · assets 미러 · esprima · 금지 권한 0 · 공지 v361]')
# ======================================================================
check('build.gradle.kts versionCode 360 · versionName "1.0.165"',
      re.search(r'versionCode\s*=\s*371\b', GRADLE_TXT) is not None and 'versionName = "1.0.171"' in GRADLE_TXT)
check('index.html 버전 — 1.0.165 푸터 2곳 · V265_VERSION 161 · V265_VERSION_CODE 361 · 1.0.160 잔존 0',
      html.count('June bee Version 1.0.171') == 2
      and "var V265_VERSION = '1.0.' + '171', V265_VERSION_CODE = 371;" in html
      and "ver = '1.0.' + '171'" in html and '1.0.161' not in html)
idx_b = os.path.getsize(path)
check('index.html 크기 ≤ 4,290,000 B', idx_b <= 4290000, '%d B (여유 %d B)' % (idx_b, 4290000 - idx_b))
check('assets/index.html 미러 일치 · assets/modules 전체 동기화',
      os.path.exists(ASSETS) and sha(ASSETS) == sha(path)
      and all(sha(os.path.join(MOD_DIR, f)) == sha(os.path.join(ASSETS_DIR, 'modules', f)) for f in os.listdir(MOD_DIR) if f.endswith('.js')))
check('v160 appVersion 1.0.165 (7개) · v349 verFallback 1.0.165 · v342 오류보고 1.0.165/360',
      V160.count('June bee Version 1.0.171') == 7 and '1.0.161' not in V160
      and 'June bee Version 1.0.171' in V349F and "var VERSION = '1.0.171', VERSION_CODE = 371;" in V342B)
bad_syn = []
for f in sorted(os.listdir(MOD_DIR)):
    if not f.endswith('.js'):
        continue
    try:
        esprima.parseScript(mod(f))
    except Exception as exc:  # noqa: BLE001
        bad_syn.append((f, str(exc)[:60]))
check('esprima 구문 검사 — modules/*.js 전체 OK', bad_syn == [], str(bad_syn)[:200])
check('모듈 VERSION 361 — place-photo·flights·deals-banner·weather-fx·bizcard·v356-* · version: 360 · index 스크립트 태그 추가 0',
      'var VERSION = 371;' in PLACE and 'var VERSION = 371;' in DEALS and 'var VERSION = 371;' in mod('v358-weather-fx.js')
      and 'var VERSION = 371;' in mod('v358-bizcard.js') and 'var VERSION = 371;' in mod('v356-front.js')
      and 'version: 371, open: open,' in FLIGHTS and 'version: 371,' in mod('v318-stereo-tier.js')
      and "var files = ['v358-place-photo.js', 'v358-weather-fx.js', 'v358-bizcard.js'];" in GEMS
      and 'v358-place-photo.js' not in html)
check('금지 권한/API 0건 — MEDIA_PROJECTION · CALL_PHONE · YoutubeAudioCaptureService',
      re.search(r'uses-permission[^>]*CALL_PHONE', MANIFEST) is None and 'YoutubeAudioCaptureService' not in MANIFEST
      and 'MEDIA_PROJECTION' not in MANIFEST and all('MEDIA_PROJECTION' not in m and 'CALL_PHONE' not in m for m in (PLACE, FLIGHTS, DEALS)))
nb = None
m = re.search(r"noticeBody:\{ko:'(.*?)', en:'", NOTICES, flags=re.S)
if m:
    nb = m.group(1)
check('notices.js v363 공지 — 한국어 맨 위 ncard (v363 업데이트 · Bee 친구 추가 · QR 카드 · Bee ID · Commons 근처 사진 · 도시명 · v362 아래로)',
      nb is not None and nb.startswith('<div class="ncard"><b class="nttl">✨ June bee v371 업데이트</b>')
      and '위치 공유' in nb and '3시간 전' in nb and '비 챗!' in nb and '실시간' in nb
      and '위치 공유' in nb and '3시간 전' in nb and '비 챗!' in nb and '실시간' in nb and 'Bee 친구 추가' in nb and 'QR 카드' in nb and 'Bee ID' in nb
      and '화면 모드' in nb and '1회만 변경' in nb
      and 'Wikimedia Commons' in nb and '도시명' in nb and '옌지' in nb and 'v362 업데이트' in nb and 'v358 업데이트' in nb)
ok_notice = True
det_notice = []
for lg in LANGS:
    mm = re.search(r"(?:noticeBody:\{|, )" + lg + r":'(.*?)'(?=, (?:en|ja|zh|th|vi|es):'|\})", NOTICES, flags=re.S)
    if not mm or not mm.group(1).startswith('<div class="ncard"><b class="nttl">✨ June bee v371'):
        ok_notice = False; det_notice.append(lg)
        continue
    card = mm.group(1).split('</div>')[0]
    if lg != 'ko' and HANGUL.search(card):
        ok_notice = False; det_notice.append(lg + ':hangul')
check('공지 v364 7개 국어 모두 맨 위 · 비한국어 v363 공지 카드에 한글 0', ok_notice, str(det_notice))


# ======================================================================
print('\n[② 정적 — place-photo (Commons 1순위 · Wiki 명소 2순위 · 캐시 c1) · 항공권 도시명]')
# ======================================================================
check('place-photo ① — Commons generator=geosearch URL (commons.wikimedia.org/w/api.php · ggscoord · ggsradius 10000 · ggsnamespace=6 · ggslimit=30 · iiprop=url|extmetadata · iiurlwidth=960 · origin=*)',
      "'https://commons.wikimedia.org/w/api.php'" in PLACE and 'action=query&generator=geosearch' in PLACE
      and "'&ggscoord=' + encodeURIComponent(Number(lat).toFixed(5) + '|' + Number(lon).toFixed(5))" in PLACE
      and '&ggsradius=' in PLACE and 'ggsnamespace=6&ggslimit=' in PLACE
      and 'var COMMONS_RADIUS = 10000;' in PLACE and 'var COMMONS_LIMIT = 30;' in PLACE
      and 'prop=imageinfo|coordinates&iiprop=url|extmetadata' in PLACE and 'iiurlwidth=960' in PLACE
      and 'format=json&origin=*' in PLACE and 'ggscoord=' in PLACE and 'gscoord=' not in PLACE.replace('ggscoord=', ''))
check('place-photo ① — 제외 키워드 (school·station·office·apartment·hospital·church·gas·store·road sign + 한/일/중 학교·역명판·병원·교회·성당…)',
      all(w in PLACE for w in ['school', 'station', 'office', 'apartment', 'hospital', 'church', 'gas', 'store', 'road sign'])
      and all(w in PLACE for w in ['초등학교', '역명판', '병원', '교회', '성당', '아파트', '주유소', '편의점', '마트', '호텔', '표지판'])
      and 'function isExcluded(c)' in PLACE and 'function pickCommons(list, lg)' in PLACE)
check('place-photo ① — 이름: ImageDescription·ObjectName·파일명 → 한 줄(현재 언어 글자 우선 · panoramio 꼬리 제거 · HTML/엔티티 정리)',
      "metaVal(em, 'ImageDescription')" in PLACE and "metaVal(em, 'ObjectName')" in PLACE
      and 'function cleanMeta(s)' in PLACE and 'function nameOf(c, lg)' in PLACE
      and "x.replace(/<style[\\s\\S]*?<\\/style>/gi, ' ').replace(/<[^>]*>/g, ' ')" in PLACE
      and 'panoramio(\\s*\\(\\d+\\))?' in PLACE and 'SCRIPT = { ko:/[가-힣]/' in PLACE)
check('place-photo ① — 가까운 순(좌표 haversine · 없으면 index) · 960 썸네일 thumburl · 실패 시 다음/원본 아님 → 2순위 넘김',
      'function parseCommons(json, lat, lon)' in PLACE and 'ii.thumburl || ii.url' in PLACE
      and 'list.sort(function(a, b){' in PLACE and 'haversineM(lat, lon, gla, glo)' in PLACE
      and 'function tryCommons(lat, lon)' in PLACE and 'if(item) return item;' in PLACE and 'return findWiki(lat, lon);' in PLACE)
check('place-photo ② — 2순위 Wikipedia: pageimage 있는 문서 + 명소 키워드 문서만 (park·mountain·beach·lake·palace·temple·museum·landmark + 공원·호수·해변·산…)',
      'prop=pageimages|coordinates|description' in PLACE and 'pithumbsize=960' in PLACE
      and 'function isGoodDoc(p)' in PLACE and 'function pickWiki(list, radius)' in PLACE
      and all(w in PLACE for w in ['park', 'mountain', 'beach', 'lake', 'palace', 'temple', 'museum', 'landmark'])
      and all(w in PLACE for w in ['공원', '호수', '해변', '사찰', '박물관', '폭포'])
      and "var radiusList = [10000, 30000];" in PLACE and "if(first !== 'en') order.push('en');" in PLACE)
check('place-photo — 자리·외형 유지: 여행 비서 #v210AiFooter 앞 + 커뮤니티 #v276Grid 뒤 · 탭 → Google Maps · pointer-events / prefers-reduced-motion · touch-action',
      "ensureBanner('v358PlaceTrip', 'v210AiFooter', true);" in PLACE and "ensureBanner('v358PlaceComm', 'v276Grid', false);" in PLACE
      and 'https://www.google.com/maps/search/?api=1&query=' in PLACE
      and "(it.src === 'wiki' || it.src === 'commons') && it.name" in PLACE
      and 'pointer-events' in PLACE and 'prefers-reduced-motion' in PLACE and 'touch-action:manipulation' in PLACE)
check('place-photo — 폴백 4종(산악·바다·도시·들판) + 그라데이션 · 조용히 실패(no toast) · timeout 2500ms · AbortController',
      PLACE.count("k:'mountain'") == 1 and PLACE.count("k:'sea'") == 1 and PLACE.count("k:'city'") == 1 and PLACE.count("k:'field'") == 1
      and 'var FETCH_MS = 2500;' in PLACE and 'v358Place.noimg' in PLACE and 'toast(' not in PLACE
      and 'AbortController' in PLACE and 'function onImgError(box)' in PLACE)
check("place-photo — 캐시: LS jb358_place_cache_v1 유지 · 24h TTL · 소스 버전 ':c1' (coordKey + CACHE_VER → '35.87,128.60,ko:c2') · jb169.geolocate 유지",
      "var LS_CACHE = 'jb358_place_cache_v1';" in PLACE and "var CACHE_VER = ':c2';" in PLACE
      and 'var TTL = 24 * 3600 * 1000;' in PLACE
      and 'function coordKey(lat, lon){ return Number(lat).toFixed(2)' in PLACE
      and 'var key = coordKey(pos.lat, pos.lon) + CACHE_VER;' in PLACE
      and 'window.jb169' in PLACE and 'geolocate' in PLACE)
check('place-photo — 7개 국어 문구 5종(kick·tapMap·nearSub·fallbackName·aria)',
      all(row7(PLACE, k) is not None for k in ['kick', 'tapMap', 'nearSub', 'fallbackName', 'aria']))

# --- 항공권 도시명 ---
codes = re.findall(r"^    ([A-Z]{3}):\[", FLIGHTS, flags=re.M)
check('flights ① — CITY_R 도시·공항 코드 150개 내외(≥120) · 8칸 [ko,en,ja,zh,th,vi,es,국가] · IATA/EN_CITY/DEST_CC 파생',
      len(codes) >= 120 and len(set(codes)) == len(codes) and 'var CITY_R = {' in FLIGHTS
      and 'var LANG_I = { ko:0, en:1, ja:2, zh:3, th:4, vi:5, es:6 };' in FLIGHTS
      and 'IATA[c] = r[0]; EN_CITY[c] = r[1]; DEST_CC[c] = r[7];' in FLIGHTS, len(codes))
check('flights ① — 주요 코드 포함 (SEL·ICN·PUS·TAE·CJU·GMP · YNJ·HPH·TAO·TYO·OSA·FUK·DAD·SGN·HAN·BKK·CNX·HKT·CEB·MNL·SIN·KUL·HKG·TPE·PVG·SHA·PEK·BJS·CAN·SZX·NRT·HND·KIX·CTS·OKA·GUM·SAI·DPS·DEL·BOM·SYD·MEL·LAX·JFK)',
      all(("    %s:[" % c) in FLIGHTS for c in ['SEL', 'ICN', 'PUS', 'TAE', 'CJU', 'GMP', 'YNJ', 'HPH', 'TAO', 'TYO', 'OSA', 'FUK', 'DAD', 'SGN', 'HAN',
                                                'BKK', 'CNX', 'HKT', 'CEB', 'MNL', 'SIN', 'KUL', 'HKG', 'TPE', 'PVG', 'SHA', 'PEK', 'BJS', 'CAN', 'SZX',
                                                'NRT', 'HND', 'KIX', 'CTS', 'OKA', 'GUM', 'SAI', 'DPS', 'DEL', 'BOM', 'SYD', 'MEL', 'LAX', 'JFK']))
check('flights ① — 도시명 7개 국어 매핑 (YNJ 옌지·HPH 하이퐁·TAO 칭다오·TYO 도쿄 · SEL 서울 · 모르는 코드는 코드 그대로)',
      "YNJ:['옌지','Yanji','延吉','延吉','หยานจี๋','Diên Cát','Yanji','CN']" in FLIGHTS
      and "HPH:['하이퐁','Hai Phong','ハイフォン','海防','ไฮฟอง','Hải Phòng','Haiphong','VN']" in FLIGHTS
      and "TAO:['칭다오','Qingdao','青島','青岛','ชิงเต่า','Thanh Đảo','Qingdao','CN']" in FLIGHTS
      and "TYO:['도쿄','Tokyo','東京','东京','โตเกียว','Tokyo','Tokio','JP']" in FLIGHTS
      and "SEL:['서울','Seoul','ソウル','首尔','โซล','Seoul','Seúl','KR']" in FLIGHTS
      and 'if(!r) return c;   /* 모르는 코드는 기존처럼 코드 그대로 */' in FLIGHTS)
check('flights ① — cityName 이 7개 국어 인덱스(LANG_I) · originName 도 표에 없는 출발지 코드(SEL 등)를 도시명으로 · v355 도시명도 jb347Flights.cityName 공유',
      "var i = LANG_I[lang()];" in FLIGHTS and 'return cityName(c);   /* 표에 없던 출발지 코드(SEL 등)도 도시명으로 */' in FLIGHTS
      and "originName(d.origin || STATE.origin)) + ' ↔ ' + esc(nm)" in FLIGHTS
      and "if(f && typeof f.cityName === 'function'){ var v = f.cityName(c); if(v && v !== c) return String(v); }" in DEALS)
check('flights ② — 예약 링크 locale·currency 자동 매칭: ko→ko/krw · en→en/usd · ja→ja/jpy · zh→zh/cny · th→th/thb · vi→vi/vnd · es→es/eur · 기존 쿼리 ?& 와 기존 값 덮어쓰기',
      "var LOC_CUR = { ko:['ko','krw'], en:['en','usd'], ja:['ja','jpy'], zh:['zh','cny'], th:['th','thb'], vi:['vi','vnd'], es:['es','eur'] };" in FLIGHTS
      and 'function linkedUrl(u)' in FLIGHTS and "out.replace(/([?&])currency=[^&#]*/i, '$1currency=' + cur)" in FLIGHTS
      and "out.indexOf('?') >= 0 ? '&' : '?'" in FLIGHTS
      and "esc(linkedUrl(d.link))" in FLIGHTS and 'linkedUrl: linkedUrl,' in FLIGHTS
      and 'function linkOf(u)' in DEALS and "esc(linkOf(d.link))" in DEALS and 'u = fL.linkedUrl(u)' in DEALS)


MA_KT = open(os.path.join(ANDROID, 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice', 'MainActivity.kt'), encoding='utf-8').read()
i_pg = MA_KT.find('private fun v233ParseGtx(a: JSONArray): String {')
j_pg = MA_KT.find('\n    /** v233: 한 덩어리 글을 구글 번역으로', i_pg)
PGT = MA_KT[i_pg:j_pg] if i_pg >= 0 else ''
check('MainActivity ① — v233ParseGtx: 번역문 a[0] 만 (문장 배열이면 각 문장의 0번 · 문자열이면 문자열만) · a[1..] 언어코드·신뢰도 숫자 안 붙음',
      "val seg = a.optJSONArray(0)" in PGT and "for (k in 0 until a.length()) {" not in PGT
      and "val s = seg.optJSONArray(j) ?: continue" in PGT and 'val t = s.optString(0, "")' in PGT
      and "} else if (seg.opt(0) is String) {" in PGT)
i_gp = html.find('function gtxParse(d){')
JPG = html[i_gp:html.find('\n  }', i_gp)+4] if i_gp >= 0 else ''
check('index.html ① — gtxParse 도 d[0] 만 (for(k=0;k<d.length) 전체 순회 제거 → d[7] 언어코드·신뢰도 숫자 안 붙음)',
      'var seg = Array.isArray(d[0]) ? d[0] : [];' in JPG and 'for(var k=0;k<d.length;k++)' not in JPG)
check('MainActivity ② — v365 (#15): 예약·제휴 도메인 예외(v359IsBookingHost) 제거 · 인앱 브라우저 모든 웹 화면 자동 번역 기본 ON(trOn = true) · 사용자가 토글하면 그 뒤엔 자동 변경 안 함(trTouched)',
      'private fun v359IsBookingHost(raw: String): Boolean {' not in MA_KT and '= !v359IsBookingHost' not in MA_KT
      and 'var trOn = true' in MA_KT and 'var trTouched = false' in MA_KT
      and 'if (!trTouched && !trOn) { trOn = true; v233PaintTr() }' in MA_KT and 'trTouched = true' in MA_KT)

# ======================================================================
print('\n[③ Playwright 390·360 · 라이트/다크 실브라우저 검증]')
# ======================================================================
try:
    from playwright.sync_api import sync_playwright  # noqa: E402
    URL = 'file://' + os.path.join(ROOT, 'index.html')
    PNG_1PX = base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==')
    BRIDGE = r"""
(() => {
  window.__galleryCalls = [];
  const base = {
    ping: () => 'ok', ttsAvailable: () => false, speechAvailable: () => true, hasDeepgramKey: () => false,
    translateAvailable: () => false, isOnline: () => true, hasMicPermission: () => true,
    getAudioRoute: () => JSON.stringify({route:'SPEAKER',a2dp:false,wired:false,ble:false,sco:false,bt:false}),
    isDebugBuild: () => true, isDeepgramFirst: () => false, isIgnoringBatteryOptimizations: () => true,
    getAudioDiag: () => '{}', setSilenceMs: () => true, setKeepSilenceMs: () => true,
    setDeepgramKeepAlive: () => true, setAutoStereoMode: () => true, setBluetoothKeep: () => true, setAutoQuiet: () => true,
    setAutoMediaSession: () => true, setKeepListen: () => true, pauseBegin: () => true, pauseEnd: () => true,
    playSpeakCue: () => 0, stopVoiceClip: () => true, preloadVoiceClips: () => true,
    startListening: () => true, stopListening: () => true, cancelListening: () => true, finishPartialNow: () => true,
    setEarphoneMode: () => true, setEarphoneLangs: () => true, setEarphoneBtMic: () => true, setEarphoneBtOnly: () => true,
    hasBtPermission: () => true, requestBtPermission: () => true, requestMicPermission: () => true, requestBatteryExemption: () => true,
    setKeepScreenOn: () => true, speak: () => 'x', stopSpeak: () => true, isSpeaking: () => false,
    savePref: () => true, loadAllPrefs: () => '{}', removePref: () => true, pinMessengerShortcut: () => 'ok',
    savePngToGallery: (dataUrl, filename) => { window.__galleryCalls.push({ len: String(dataUrl||'').length, name: String(filename||'') }); return 'ok'; },
    setFloatingBubbleEnabled: (v) => true
  };
  window.AndroidBridge = new Proxy(base, { get(t, p){ if(p in t) return t[p]; if(typeof p === 'string' && p.startsWith('__')) return undefined; return function(){ return ''; }; } });
  try{
    Object.defineProperty(navigator, 'geolocation', { configurable: true, value: {
      getCurrentPosition: function(ok){ try{ ok({ coords: { latitude: 35.8714, longitude: 128.6014, accuracy: 12 } }); }catch(e){ try{ ok({ coords: { latitude: 35.8714, longitude: 128.6014 } }); }catch(e2){} } },
      watchPosition: function(ok){ try{ if(ok) ok({ coords: { latitude: 35.8714, longitude: 128.6014 } }); }catch(e){} return 1; },
      clearWatch: function(){}
    } });
  }catch(eG){}
})();
"""
    EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
    KST = datetime.timezone(datetime.timedelta(hours=9))
    CACHED_AT = int(datetime.datetime(2026, 12, 25, 18, 53, tzinfo=KST).timestamp() * 1000)

    THUMB_PARK = 'https://upload.wikimedia.org/wikipedia/commons/thumb/2/28/National_Debt_Repayment_Movement_Park-1.jpg/960px-National_Debt_Repayment_Movement_Park-1.jpg'
    THUMB_PARK2 = 'https://upload.wikimedia.org/wikipedia/commons/thumb/2/20/2.28_Park.jpg/960px-2.28_Park.jpg'
    THUMB_SCHOOL = 'https://upload.wikimedia.org/wikipedia/commons/thumb/1/10/Daegu_Middle_School.jpg/960px-Daegu_Middle_School.jpg'

    # 실제 Commons 응답(대구 중심 35.8714,128.6014 · 2026-12-25 조회)과 같은 모양의 목:
    #  - 학교 파일(가장 가까움) → 제외 키워드로 무시
    #  - 국채보상운동기념공원(293m, 한글 이름) → 선택
    #  - 2.28 기념 중앙공원(약 436m) → 더 멀어서 밀림
    COMMONS_MIX = {'query': {'pages': {
        '1': {'pageid': 1, 'title': 'File:Daegu Middle School.jpg', 'index': 0, 'coordinates': [{'lat': 35.8700, 'lon': 128.6000}],
              'imageinfo': [{'thumburl': THUMB_SCHOOL, 'thumbwidth': 960, 'descriptionurl': 'https://commons.wikimedia.org/wiki/File:Daegu_Middle_School.jpg',
                             'extmetadata': {'ImageDescription': {'value': '대구중학교'}, 'ObjectName': {'value': 'Daegu Middle School'},
                                             'Categories': {'value': 'Schools in Daegu|Self-published work'},
                                             'GPSLatitude': {'value': '35.8700'}, 'GPSLongitude': {'value': '128.6000'}}}]},
        '2': {'pageid': 2, 'title': 'File:National Debt Repayment Movement Park-1.jpg', 'index': 1,
              'imageinfo': [{'thumburl': THUMB_PARK, 'thumbwidth': 960, 'descriptionurl': 'https://commons.wikimedia.org/wiki/File:National_Debt_Repayment_Movement_Park-1.jpg',
                             'extmetadata': {'ImageDescription': {'value': '국채보상운동기념공원 달구벌대종'}, 'ObjectName': {'value': 'National Debt Repayment Movement Park-1'},
                                             'Categories': {'value': 'Taken with Nexus One|Gukchae-bosang Memorial Park|Self-published work'},
                                             'GPSLatitude': {'value': '35.86883'}, 'GPSLongitude': {'value': '128.60211'}}}]},
        '3': {'pageid': 3, 'title': 'File:2.28 Park (2.28 기념 중앙공원) at Daegu Korea - panoramio.jpg', 'index': 2,
              'imageinfo': [{'thumburl': THUMB_PARK2, 'thumbwidth': 960, 'descriptionurl': 'https://commons.wikimedia.org/wiki/File:2.28_Park.jpg',
                             'extmetadata': {'ImageDescription': {'value': '2.28 Park (2.28 기념 중앙공원) at Daegu Korea'}, 'ObjectName': {'value': '2.28 Park at Daegu Korea - panoramio'},
                                             'Categories': {'value': 'Parks in Daegu|Panoramio files uploaded by Panoramio upload bot'},
                                             'GPSLatitude': {'value': '35.86988'}, 'GPSLongitude': {'value': '128.59740'}}}]},
    }}}
    COMMONS_EMPTY = {'query': {'pages': {}}}
    WIKI_EMPTY = {'query': {'pages': {}}}
    # 2순위 Wikipedia 목 — 가까운 덕화중학교(썸네일 있음·학교 설명)는 무시, 국채보상운동기념공원(공원 설명)만 통과
    WIKI_KEYWORD_MIX = {'query': {'pages': {
        '201': {'pageid': 201, 'title': '덕화중학교', 'description': '대구광역시 수성구에 있는 공립 중학교',
                'thumbnail': {'source': 'https://upload.wikimedia.org/wikipedia/commons/x/deokhwa.jpg', 'width': 960},
                'coordinates': [{'lat': 35.8700, 'lon': 128.6010}]},
        '202': {'pageid': 202, 'title': '대구동덕초등학교', 'description': '대구광역시 소재 초등학교',
                'thumbnail': {'source': 'https://upload.wikimedia.org/wikipedia/commons/x/dongdeok.jpg', 'width': 960},
                'coordinates': [{'lat': 35.8660, 'lon': 128.6047}]},
        '203': {'pageid': 203, 'title': '국채보상운동기념공원', 'description': '대구광역시 중구에 있는 공원',
                'thumbnail': {'source': 'https://upload.wikimedia.org/wikipedia/commons/x/gukchae.jpg', 'width': 960},
                'coordinates': [{'lat': 35.86883, 'lon': 128.60211}]},
    }}}
    WIKI_SCHOOL_ONLY = {'query': {'pages': {
        '211': {'pageid': 211, 'title': '덕화중학교', 'description': '대구광역시 수성구에 있는 공립 중학교',
                'thumbnail': {'source': 'https://upload.wikimedia.org/wikipedia/commons/x/deokhwa.jpg', 'width': 960},
                'coordinates': [{'lat': 35.8700, 'lon': 128.6010}]},
        '212': {'pageid': 212, 'title': '수성 SK 리더스 뷰', 'description': '대구광역시 수성구의 아파트',
                'thumbnail': {'source': 'https://upload.wikimedia.org/wikipedia/commons/x/leaders.jpg', 'width': 960},
                'coordinates': [{'lat': 35.8360, 'lon': 128.6240}]},
    }}}
    DEALS_FIELD = {'ok': True, 'origin': 'PUS', 'currency': 'krw', 'cachedAt': CACHED_AT, 'notice': 'test', 'deals': [
        {'origin': 'PUS', 'destination': 'CEB', 'departDate': '2027-03-02', 'returnDate': '2027-03-09', 'price': 217500, 'changes': 0, 'link': 'https://www.aviasales.com/ceb', 'dropPct': 51.7, 'avgPrice': 450000},
        {'origin': 'PUS', 'destination': 'HKT', 'departDate': '2027-03-02', 'returnDate': '2027-03-04', 'price': 150000, 'changes': 0, 'link': 'https://www.aviasales.com/hkt', 'dropPct': 21, 'avgPrice': 190000},
    ]}
    DEALS_CODES = {'ok': True, 'origin': 'SEL', 'currency': 'krw', 'cachedAt': CACHED_AT, 'notice': 'test', 'deals': [
        {'origin': 'SEL', 'destination': 'YNJ', 'departDate': '2027-03-02', 'returnDate': '2027-03-10', 'price': 217500, 'changes': 0, 'link': 'https://www.aviasales.com/ynj', 'dropPct': 51.7, 'avgPrice': 450000},
        {'origin': 'SEL', 'destination': 'HPH', 'departDate': '2027-03-02', 'returnDate': '2027-03-10', 'price': 254300, 'changes': 0, 'link': 'https://www.aviasales.com/hph', 'dropPct': 44, 'avgPrice': 450000},
        {'origin': 'SEL', 'destination': 'TAO', 'departDate': '2027-03-02', 'returnDate': '2027-03-10', 'price': 154300, 'changes': 1, 'link': 'https://www.aviasales.com/tao', 'dropPct': 35, 'avgPrice': 240000},
        {'origin': 'SEL', 'destination': 'TYO', 'departDate': '2027-03-02', 'returnDate': '2027-03-10', 'price': 194300, 'changes': 0, 'link': 'https://www.aviasales.com/tyo', 'dropPct': 30, 'avgPrice': 280000},
        {'origin': 'SEL', 'destination': 'ZZZ', 'departDate': '2027-03-02', 'returnDate': '2027-03-10', 'price': 204300, 'changes': 0, 'link': 'https://www.aviasales.com/zzz', 'dropPct': 25, 'avgPrice': 280000},
    ]}

    def api_handler(cfg, route):
        u = route.request.url
        if '/flights/deals' in u:
            route.fulfill(status=200, content_type='application/json', body=json.dumps(cfg['deals_resp']))
        elif u.startswith('https://commons.wikimedia.org/'):
            cfg['commons_reqs'].append(u)
            route.fulfill(status=200, content_type='application/json', body=json.dumps(cfg['commons']))
        elif re.match(r'^https://[a-z]+\.wikipedia\.org/', u):
            cfg['wiki_reqs'].append(u)
            route.fulfill(status=200, content_type='application/json', body=json.dumps(cfg['wiki']))
        elif u.startswith('https://june-bee-ai.junseongwon544.workers.dev/'):
            route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True}))
        elif re.match(r'^https://(upload|thumb)\.wikimedia\.org/', u):
            cfg['img_reqs'].append(u)
            if cfg['img_status'] == 200:
                route.fulfill(status=200, content_type='image/png', body=PNG_1PX)
            else:
                route.fulfill(status=404, content_type='text/plain', body='no')
        elif u.startswith('https://api.open-meteo.com/'):
            now_s = datetime.datetime.now(KST).strftime('%Y-%m-%dT%H:00')
            cur = {'time': now_s, 'weather_code': 0, 'precipitation': 0, 'rain': 0, 'showers': 0}
            body = {'current': cur, 'minutely_15': {'time': [now_s], 'precipitation': [0], 'weather_code': [0]},
                    'hourly': {'time': [now_s], 'precipitation': [0], 'precipitation_probability': [0], 'weather_code': [0]}}
            route.fulfill(status=200, content_type='application/json', body=json.dumps(body))
        else:
            route.fulfill(status=404, content_type='text/plain', body='blocked')

    with sync_playwright() as p:
        env = dict(os.environ)
        env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
        browser = p.chromium.launch(headless=True, env=env, executable_path=EXE if os.path.exists(EXE) else None)

        def fresh(w=390, lang='ko', theme='dark', tz='Asia/Seoul', deals_resp=None, commons=None, wiki=None,
                  img_status=200, pre_extra='', wait=3600):
            cfg = {
                'deals_resp': deals_resp if deals_resp is not None else DEALS_FIELD,
                'commons': commons if commons is not None else COMMONS_MIX,
                'wiki': wiki if wiki is not None else WIKI_EMPTY,
                'img_status': img_status,
                'commons_reqs': [], 'wiki_reqs': [], 'img_reqs': [],
            }
            ctx = browser.new_context(viewport={'width': w, 'height': 800}, timezone_id=tz)
            ctx.route(re.compile(r'^https?://'), lambda route: api_handler(cfg, route))
            pg = ctx.new_page()
            errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
            pg.add_init_script(BRIDGE)
            pre = ("localStorage.setItem('ui_lang_v1','%s');" % lang) + ("localStorage.setItem('theme_v1','%s');" % theme)
            pre += ("localStorage.setItem('jb318_tier','free');"
                    "localStorage.setItem('jb271_tr_manual_done','1'); localStorage.setItem('jb271_asst_manual_done','1');"
                    "localStorage.setItem('jb310_coach_done_v1','1'); localStorage.setItem('jb310_coach_n_v1','3');"
                    "localStorage.setItem('ai_onboard_done_v1','1'); localStorage.setItem('ai_onboard_shown_at', String(Date.now()));"
                    "var __d=new Date(); var __t=__d.getFullYear()+'-'+('0'+(__d.getMonth()+1)).slice(-2)+'-'+('0'+__d.getDate()).slice(-2);"
                    "localStorage.setItem('jb268_notice_sched_v1', JSON.stringify({first:__t, day:__t, n:1, last:Date.now()}));"
                    "localStorage.setItem('jb355_deals_pop_v1',__t); localStorage.setItem('jb355_deals_bar_v1',__t);")
            pre += pre_extra
            pg.add_init_script("try{ %s }catch(e){}" % pre)
            pg.goto(URL, wait_until='load')
            pg.wait_for_timeout(wait)
            try:
                pg.wait_for_function("() => { var s = document.getElementById('jbSplash'); if(!s) return true; var c = getComputedStyle(s); return s.hidden || c.display === 'none' || Number(c.opacity) < 0.05 || s.hasAttribute('data-gone'); }", timeout=6000)
                pg.wait_for_timeout(250)
            except Exception:  # noqa: BLE001
                pass
            pg.evaluate("() => { ['v265First','aiConnectModal'].forEach(function(id){ var e=document.getElementById(id); if(e) e.hidden=true; }); }")
            return ctx, pg, errs, cfg

        def norm(u):
            return urllib.parse.unquote(u).replace('%7C', '|').replace('%7c', '|')

        PLACE_JS = r"""() => {
          const box = document.getElementById('v358PlaceTrip'); const foot = document.getElementById('v210AiFooter');
          const gf = document.getElementById('v214IconGrid');
          const R = e => { if(!e) return null; const r = e.getBoundingClientRect(); return {l:Math.round(r.left), t:Math.round(r.top), r:Math.round(r.right), b:Math.round(r.bottom), w:Math.round(r.width), h:Math.round(r.height)}; };
          const img = box ? (box.querySelector('.v358PlaceImg.on, .v358PlaceImgB.on') || box.querySelector('.v358PlaceImg')) : null;
          const P = window.jb358Place;
          const exDist = P ? P.distText(P.haversineM(35.8714, 128.6014, 35.86883, 128.60211)) : '';
          let cache = {}; try{ cache = JSON.parse(localStorage.getItem('jb358_place_cache_v1') || '{}'); }catch(e){}
          return JSON.stringify({ trip: !!box, comm: !!document.getElementById('v358PlaceComm'),
            src: box ? box.getAttribute('data-v358-src') : '', name: box ? box.querySelector('.v358PlaceName').textContent : '',
            sub: box ? box.querySelector('.v358PlaceSub').textContent : '', kick: box ? box.querySelector('.v358PlaceKick').textContent : '',
            R: R(box), footR: R(foot), gridR: R(gf), cls: box ? box.className : '', ftype: box ? box.getAttribute('data-ftype') : '',
            imgSrc: img ? img.getAttribute('src') : '', photos: (P && P.stateOf) ? ((P.stateOf('v358PlaceTrip').photos) || []).map(x => x.thumb) : [], pe: box ? getComputedStyle(box.querySelector('.v358PlaceBtn')).getPropertyValue('touch-action') : '',
            exDist: exDist, cacheKeys: Object.keys(cache),
            cacheName: (cache['35.87,128.60,ko:c2'] || {}).item ? cache['35.87,128.60,ko:c2'].item.name : '',
            cacheSrc: (cache['35.87,128.60,ko:c2'] || {}).item ? cache['35.87,128.60,ko:c2'].item.src : '',
            overflow: document.documentElement.scrollWidth > window.innerWidth });
        }"""

        # ============ A. 390 다크 — Commons 1순위 (학교 무시 · 가장 가까운 한글 이름 공원 선택) ============
        ctx, pg, errs, cfg = fresh(390, 'ko', 'dark', commons=COMMONS_MIX, wiki=WIKI_EMPTY)
        pg.evaluate("() => { var a = document.getElementById('aiModal'); if(a) a.hidden = false; }")
        pg.wait_for_timeout(800)
        A = json.loads(pg.evaluate(PLACE_JS))
        check('PW 390 다크: Commons 1순위 — 이름 "국채보상운동기념공원 달구벌대종" (ImageDescription) · src=commons · kicker · 960 썸네일',
              A['trip'] and A['src'] == 'commons' and A['name'] == '국채보상운동기념공원 달구벌대종'
              and '근처 명소' in A['kick'] and A['photos'] and A['photos'][0] == THUMB_PARK and A['imgSrc'] in A['photos'], A)
        check('PW 390: 거리 문구 — haversine 293m + " · 탭하면 지도로" (7개 국어 문구 유지)', A['sub'] == A['exDist'] + ' · 탭하면 지도로', (A['sub'], A['exDist']))
        check('PW 390: 학교 파일 무시 — 가장 가까운 "대구중학교"(school 제외 키워드) 선택 안 함 · 2.28 공원보다 가까운 공원 선택',
              '학교' not in A['name'] and '대구중학교' not in A['name'] and A['name'].startswith('국채보상운동기념공원'), A['name'])
        cu = norm(cfg['commons_reqs'][0]) if cfg['commons_reqs'] else ''
        check('PW 390: Commons 요청 URL — generator=geosearch · ggscoord=35.87140|128.60140 · ggsradius=10000 · ggsnamespace=6 · ggslimit=30 · prop=imageinfo|coordinates · iiprop=url|extmetadata · iiurlwidth=960 · origin=*',
              len(cfg['commons_reqs']) == 1 and 'commons.wikimedia.org/w/api.php' in cu
              and 'action=query&generator=geosearch' in cu and 'ggscoord=35.87140|128.60140' in cu
              and 'ggsradius=10000' in cu and 'ggsnamespace=6' in cu and 'ggslimit=30' in cu
              and 'prop=imageinfo|coordinates' in cu and 'iiprop=url|extmetadata' in cu
              and 'iiurlwidth=960' in cu and 'format=json' in cu and 'origin=*' in cu, cu[:260])
        check('PW 390: Commons 성공 → Wikipedia 2순위 요청 0', len(cfg['wiki_reqs']) == 0, cfg['wiki_reqs'][:1])
        check('PW 390: 배너 자리 — 3×3 격자 아래 · TRAVEL VOICE(#v210AiFooter) 위 (겹침 0 · 화면 밖 없음 · 가로 넘침 0)',
              A['R'] and A['R']['w'] > 0 and A['R']['h'] > 0 and A['footR'] and A['R']['t'] > A['gridR']['b'] - 5 and A['R']['b'] <= A['footR']['t'] + 1
              and A['R']['l'] >= 0 and A['R']['r'] <= 390 and not A['overflow'], A['R'])
        check("PW 390: 캐시 — 키에 소스 버전 '35.87,128.60,ko:c2' · item(src commons) 저장 · 예전 키 '35.87,128.60,ko' 없음",
              '35.87,128.60,ko:c2' in A['cacheKeys'] and '35.87,128.60,ko' not in A['cacheKeys']
              and A['cacheName'] == '국채보상운동기념공원 달구벌대종' and A['cacheSrc'] == 'commons', A['cacheKeys'])
        pg.screenshot(path=os.path.join(SHOTS, 'v360_390_dark_place_commons.png'))
        tap = json.loads(pg.evaluate(r"""() => {
          window.__opened = '';
          try{ window.jb215 = window.jb215 || {}; window.jb215.openUrl = function(u){ window.__opened = String(u); }; }catch(e){}
          const b = document.querySelector('#v358PlaceTrip .v358PlaceBtn'); b.click();
          return JSON.stringify({ opened: window.__opened });
        }"""))
        check('PW 390: 배너 탭 → Google Maps (장소명 + 사진 좌표 35.86883,128.60211)',
              tap['opened'].startswith('https://www.google.com/maps/search/?api=1&query=') and '35.86883,128.60211' in tap['opened'].replace('%2C', ',')
              and ('%EC%88%98%EB%8F%84' not in tap['opened']) and (urllib.parse.quote('국채보상운동기념공원') in tap['opened'] or '국채보상운동기념공원' in tap['opened']),
              tap['opened'][:160])
        pg.evaluate("() => { var m = document.getElementById('v276CommModal'); if(m) m.hidden = false; }")
        pg.wait_for_timeout(700)
        C = json.loads(pg.evaluate(r"""() => {
          const box = document.getElementById('v358PlaceComm'); const grid = document.getElementById('v276Grid');
          const R = e => { if(!e) return null; const r = e.getBoundingClientRect(); return {l:Math.round(r.left), t:Math.round(r.top), r:Math.round(r.right), b:Math.round(r.bottom), w:Math.round(r.width), h:Math.round(r.height)}; };
          return JSON.stringify({ src: box.getAttribute('data-v358-src'), name: box.querySelector('.v358PlaceName').textContent,
            R: R(box), gridB: Math.round(grid.getBoundingClientRect().bottom),
            overflow: document.documentElement.scrollWidth > window.innerWidth, hidden: box.hidden });
        }"""))
        check('PW 390: 커뮤니티 홈 배너 — #v276Grid 아래 · v367(#41) 현지 맛집 메뉴 사진(src food · 여행 비서 풍경과 다른 사진) · 겹침/넘침 0',
              C['src'] == 'food' and C['name'] and C['name'] != A['name'] and not C['hidden'] and C['R']['w'] > 0
              and C['R']['t'] >= C['gridB'] - 2 and C['R']['r'] <= 390 and not C['overflow'], C)
        pg.screenshot(path=os.path.join(SHOTS, 'v360_390_dark_comm_commons.png'))
        check('PW 390 사진 카드 pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        # ============ B. 캐시 키 버전 — 예전 v358 캐시('덕화중학교')는 무시 · 새 캐시 키는 재사용 ============
        now_ms = int(time.time() * 1000)
        old_cache_obj = {'35.87,128.60,ko': {'ts': now_ms, 'item': {'src': 'wiki', 'name': '덕화중학교', 'sub': '421m · 대구광역시 수성구에 있는 공립 중학교',
                                                                  'thumb': 'https://upload.wikimedia.org/wikipedia/commons/x/deokhwa.jpg', 'lat': 35.8700, 'lon': 128.6010}},
                         '35.87,128.60,ko:c1': {'ts': now_ms, 'item': {'src': 'commons', 'name': '한 장 캐시(구버전)', 'sub': '1.0km · 탭하면 지도로', 'cv': 1,
                                                                     'thumb': 'https://upload.wikimedia.org/wikipedia/commons/x/old1.jpg', 'lat': 35.87, 'lon': 128.60,
                                                                     'photos': [{'thumb': 'https://upload.wikimedia.org/wikipedia/commons/x/old1.jpg'}]}}}
        ctx, pg, errs, cfgB = fresh(390, 'ko', 'dark', commons=COMMONS_MIX, wiki=WIKI_EMPTY,
                                    pre_extra="localStorage.setItem('jb358_place_cache_v1', JSON.stringify(" + json.dumps(old_cache_obj, ensure_ascii=False) + "));")
        B = json.loads(pg.evaluate(PLACE_JS))
        check("PW 390: 예전 키 '35.87,128.60,ko'(덕화중학교) 캐시는 자동 무효화 — Commons 다시 요청 · 새 사진 표시 · ':c1' 키 저장",
              B['name'] == '국채보상운동기념공원 달구벌대종' and B['src'] == 'commons' and len(cfgB['commons_reqs']) == 1
              and '35.87,128.60,ko:c2' in B['cacheKeys'], B['name'])
        check('PW 390: 캐시 무효화 pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        new_cache_obj = {'35.87,128.60,ko:c2': {'ts': now_ms, 'item': {'src': 'commons', 'name': '캐시된 명소', 'sub': '1.0km · 탭하면 지도로', 'cv': 2,
                                                                      'thumb': 'https://upload.wikimedia.org/wikipedia/commons/x/cached.jpg', 'lat': 35.87, 'lon': 128.60,
                                                                      'photos': [{'thumb': 'https://upload.wikimedia.org/wikipedia/commons/x/cached.jpg', 'name': '캐시된 명소'},
                                                                                 {'thumb': 'https://upload.wikimedia.org/wikipedia/commons/x/cached2.jpg', 'name': '캐시된 명소'},
                                                                                 {'thumb': 'https://upload.wikimedia.org/wikipedia/commons/x/cached3.jpg', 'name': '캐시된 명소'},
                                                                                 {'thumb': 'https://upload.wikimedia.org/wikipedia/commons/x/cached4.jpg', 'name': '캐시된 명소'}]}}}
        ctx, pg, errs, cfgB2 = fresh(360, 'ko', 'light', commons=COMMONS_MIX, wiki=WIKI_EMPTY,
                                     pre_extra="localStorage.setItem('jb358_place_cache_v1', JSON.stringify(" + json.dumps(new_cache_obj, ensure_ascii=False) + "));")
        pg.evaluate("() => { var a = document.getElementById('aiModal'); if(a) a.hidden = false; }")
        pg.wait_for_timeout(500)
        B2 = json.loads(pg.evaluate(PLACE_JS))
        check("PW 360 라이트: 새 캐시 키 ':c1' 24h 재사용 — Commons/Wikipedia 요청 0 · 캐시된 명소 표시 · 배너 폭/넘침 정상",
              B2['name'] == '캐시된 명소' and B2['src'] == 'commons' and len(cfgB2['commons_reqs']) == 0 and len(cfgB2['wiki_reqs']) == 0
              and B2['R']['w'] > 0 and B2['R']['r'] <= 360 and not B2['overflow'], B2)
        pg.screenshot(path=os.path.join(SHOTS, 'v360_360_light_place_cached.png'))
        ctx.close()

        # ============ C. Commons 비면 2순위 Wikipedia — pageimage + 명소 키워드 문서만 ============
        ctx, pg, errs, cfgC = fresh(390, 'ko', 'dark', commons=COMMONS_EMPTY, wiki=WIKI_KEYWORD_MIX)
        pg.evaluate("() => { var a = document.getElementById('aiModal'); if(a) a.hidden = false; }")
        pg.wait_for_timeout(600)
        Cc = json.loads(pg.evaluate(PLACE_JS))
        check('PW 390: Commons 결과 없음 → 2순위 Wikipedia — 덕화중학교(학교 설명) 건너뛰고 "국채보상운동기념공원"(공원 설명) 선택 · 293m · 공원 설명',
              Cc['src'] == 'wiki' and Cc['name'] == '국채보상운동기념공원' and '293m' in Cc['sub'] and '공원' in Cc['sub']
              and (Cc['imgSrc'].endswith('/gukchae.jpg') or Cc['imgSrc'] in Cc['photos']), Cc)
        check('PW 390: 2순위 요청 순서 — commons 1회 → ko.wikipedia(generator=geosearch · ggscoord 35.87140|128.60140 · ggsradius=10000 · ggsnamespace=0 · pithumbsize=960)',
              len(cfgC['commons_reqs']) == 1 and len(cfgC['wiki_reqs']) >= 1
              and 'ko.wikipedia.org' in cfgC['wiki_reqs'][0] and 'ggscoord=35.87140%7C128.60140' in cfgC['wiki_reqs'][0].replace('|', '%7C')
              and 'ggsradius=10000' in cfgC['wiki_reqs'][0] and 'ggsnamespace=0' in cfgC['wiki_reqs'][0] and 'pithumbsize=960' in cfgC['wiki_reqs'][0],
              [norm(u)[:160] for u in cfgC['wiki_reqs'][:1]])
        check('PW 390: 2순위 결과도 캐시 :c2 에 src wiki 로 저장', Cc['cacheSrc'] == 'wiki' and Cc['cacheName'] == '국채보상운동기념공원', Cc['cacheName'])
        check('PW 390: 2순위 pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        # ============ D. Commons 비고 Wikipedia 도 학교·아파트뿐 → 3순위 기본 풍경 4종 (360 라이트) ============
        ctx, pg, errs, cfgD = fresh(360, 'ko', 'light', commons=COMMONS_EMPTY, wiki=WIKI_SCHOOL_ONLY, img_status=200)
        pg.evaluate("() => { var a = document.getElementById('aiModal'); if(a) a.hidden = false; }")
        pg.wait_for_timeout(600)
        D = json.loads(pg.evaluate(PLACE_JS))
        check('PW 360 라이트: 명소 문서 없음 → 3순위 기본 풍경(오늘의 풍경 · 4종 중 1 · Wikimedia 고정 URL) · 이미지 로드 · 넘침 0',
              D['src'] == 'fallback' and D['name'] == '오늘의 풍경' and D['sub'] == '탭하면 지도로 열려요'
              and D['ftype'] in ('mountain', 'sea', 'city', 'field') and 'noimg' not in D['cls']
              and 'https://thumb.wikimedia.org/wikipedia/commons/thumb/' in D['imgSrc'] and D['R']['r'] <= 360 and not D['overflow'], D)
        pg.screenshot(path=os.path.join(SHOTS, 'v360_360_light_place_fallback.png'))
        check('PW 360: 3순위 폴백 pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        # ============ E. 기본 풍경 이미지마저 실패(404) → 그라데이션(noimg) ============
        ctx, pg, errs, cfgE = fresh(390, 'ko', 'dark', commons=COMMONS_EMPTY, wiki=WIKI_EMPTY, img_status=404)
        E = json.loads(pg.evaluate(PLACE_JS))
        check('PW 390 다크: 기본 풍경 이미지 실패 → 그라데이션(noimg · data-ftype 4종 중 1) · pageerror 0',
              E['src'] == 'fallback' and E['name'] == '오늘의 풍경' and 'noimg' in E['cls'] and E['ftype'] in ('mountain', 'sea', 'city', 'field')
              and len(errs) == 0, (E['cls'], E['ftype']))
        pg.screenshot(path=os.path.join(SHOTS, 'v360_390_dark_place_fallback_noimg.png'))
        ctx.close()

        # ============ F. 🔤 항공권 도시명 — 코드 → 7개 국어 도시명 · 모르는 코드 폴백 ============
        ctx, pg, errs, cfgF = fresh(390, 'ko', 'dark', deals_resp=DEALS_CODES)
        F = json.loads(pg.evaluate(r"""() => {
          const f = window.jb347Flights; const m = f.cityMap; const keys = Object.keys(m);
          const bad = keys.filter(k => !Array.isArray(m[k]) || m[k].length !== 8 || m[k].slice(0,7).some(x => !x)).slice(0, 6);
          return JSON.stringify({ n: keys.length, bad: bad,
            ynj: f.cityName('YNJ'), hph: f.cityName('HPH'), tao: f.cityName('TAO'), tyo: f.cityName('TYO'),
            sel: f.cityName('SEL'), dad: f.cityName('DAD'), kix: f.cityName('KIX'), icn: f.cityName('ICN'), ceb: f.cityName('CEB'),
            zzz: f.cityName('ZZZ'), qqq: f.cityName('QQQ'),
            oSEL: f.originName('SEL'), oICN: f.originName('ICN'), oPUS: f.originName('PUS'), oTAE: f.originName('TAE'),
            flagYNJ: f.flagOf('YNJ'), flagHPH: f.flagOf('HPH'), flagZZZ: f.flagOf('ZZZ') });
        }"""))
        check('PW 390 KO: 도시명 표 — 150여 코드(YNJ·HPH·TAO·TYO·SEL·DAD·KIX·ICN·CEB) 모두 8칸 완전 · 한국어 도시명',
              F['n'] >= 120 and F['bad'] == [] and F['ynj'] == '옌지' and F['hph'] == '하이퐁' and F['tao'] == '칭다오'
              and F['tyo'] == '도쿄' and F['sel'] == '서울' and F['dad'] == '다낭' and F['kix'] == '오사카' and F['icn'] == '인천'
              and F['ceb'] == '세부', (F['n'], F['bad']))
        check('PW 390 KO: 모르는 코드는 코드 그대로(ZZZ→ZZZ · QQQ→QQQ) · 국기 없으면 🌏 · 국기 YNJ=🇨🇳 HPH=🇻🇳',
              F['zzz'] == 'ZZZ' and F['qqq'] == 'QQQ' and F['flagYNJ'] == '\U0001F1E8\U0001F1F3' and F['flagHPH'] == '\U0001F1FB\U0001F1F3' and F['flagZZZ'] == '🌏', F)
        check('PW 390 KO: 출발지 이름 — ORIGINS(부산→김해·인천·대구) 그대로 · 표에 없던 출발지 코드 SEL→서울',
              F['oPUS'] == '김해' and F['oICN'] == '인천' and F['oTAE'] == '대구' and F['oSEL'] == '서울', F)

        LANGS_EXPECT = {
            'en': {'YNJ': 'Yanji', 'HPH': 'Hai Phong', 'TAO': 'Qingdao', 'TYO': 'Tokyo', 'SEL': 'Seoul', 'DAD': 'Da Nang', 'ICN': 'Incheon', 'ZZZ': 'ZZZ'},
            'ja': {'YNJ': '延吉', 'HPH': 'ハイフォン', 'TAO': '青島', 'TYO': '東京', 'SEL': 'ソウル', 'DAD': 'ダナン', 'ICN': '仁川', 'ZZZ': 'ZZZ'},
            'zh': {'YNJ': '延吉', 'HPH': '海防', 'TAO': '青岛', 'TYO': '东京', 'SEL': '首尔', 'DAD': '岘港', 'ICN': '仁川', 'ZZZ': 'ZZZ'},
            'th': {'YNJ': 'หยานจี๋', 'HPH': 'ไฮฟอง', 'TAO': 'ชิงเต่า', 'TYO': 'โตเกียว', 'SEL': 'โซล', 'DAD': 'ดานัง', 'ICN': 'อินชอน', 'ZZZ': 'ZZZ'},
            'vi': {'YNJ': 'Diên Cát', 'HPH': 'Hải Phòng', 'TAO': 'Thanh Đảo', 'TYO': 'Tokyo', 'SEL': 'Seoul', 'DAD': 'Đà Nẵng', 'ICN': 'Incheon', 'ZZZ': 'ZZZ'},
            'es': {'YNJ': 'Yanji', 'HPH': 'Haiphong', 'TAO': 'Qingdao', 'TYO': 'Tokio', 'SEL': 'Seúl', 'DAD': 'Da Nang', 'ICN': 'Incheon', 'ZZZ': 'ZZZ'},
        }
        for lg, exp in LANGS_EXPECT.items():
            got = json.loads(pg.evaluate(r"""(lg) => {
              try{ localStorage.setItem('ui_lang_v1', lg); }catch(e){}
              const f = window.jb347Flights; const out = {};
              ['YNJ','HPH','TAO','TYO','SEL','DAD','ICN','ZZZ'].forEach(c => { out[c] = f.cityName(c); });
              return JSON.stringify(out);
            }""", lg))
            check('PW 390 %s: 도시명 7개 국어 — %s' % (lg.upper(), ' · '.join('%s→%s' % (k, v) for k, v in exp.items())),
                  all(got[k] == exp[k] for k in exp) and (lg == 'en' or not HANGUL.search(''.join(v for k, v in got.items() if k != 'ZZZ'))),
                  got)
        pg.evaluate("() => { try{ localStorage.setItem('ui_lang_v1', 'ko'); }catch(e){} }")

        # 카드 제목 — SEL ↔ YNJ 9일 / SEL ↔ HPH 9일 / SEL ↔ TAO 9일 / SEL ↔ TYO 9일 / 모르는 코드 SEL ↔ ZZZ
        pg.evaluate("() => { window.jb347Flights.open('SEL'); }")
        pg.wait_for_timeout(1200)
        FC = json.loads(pg.evaluate(r"""() => JSON.stringify({
          route: Array.from(document.querySelectorAll('.v347droute')).map(x => x.textContent),
          deal: Array.from(document.querySelectorAll('.v347ddeal')).map(x => x.getAttribute('data-v347-deal')),
          flag: Array.from(document.querySelectorAll('.v347dflag')).map(x => x.textContent),
          overflow: document.documentElement.scrollWidth > window.innerWidth })"""))
        check('PW 390: 특가 카드 제목이 코드가 아닌 한글 도시명 — "서울 ↔ 옌지 9일" · "서울 ↔ 하이퐁 9일" · "서울 ↔ 칭다오 9일" · "서울 ↔ 도쿄 9일" · 모르는 코드는 "서울 ↔ ZZZ 9일"',
              FC['route'] == ['서울 ↔ 옌지 9일', '서울 ↔ 하이퐁 9일', '서울 ↔ 칭다오 9일', '서울 ↔ 도쿄 9일', '서울 ↔ ZZZ 9일']
              and FC['flag'][0] == '\U0001F1E8\U0001F1F3' and not FC['overflow'], FC['route'])
        pg.screenshot(path=os.path.join(SHOTS, 'v360_390_dark_flights_citynames.png'))
        # v355 1줄 바·팝업 도시명도 같은 표 사용
        VB = json.loads(pg.evaluate(r"""() => {
          try{ window.jb355Deals._setDeals([{origin:'SEL', destination:'YNJ', price:150000, departDate:'2027-03-02', returnDate:'2027-03-06', changes:0, dropPct:30, avgPrice:200000, link:'https://x'}]); }catch(e){}
          const d = window.jb355Deals;
          return JSON.stringify({ city: d.cityName('YNJ'), hph: d.cityName('HPH'), bar: d.barText ? d.barText() : '' });
        }"""))
        check('PW 390: v355 땡처리 1줄 바·팝업 도시명도 한글 — cityName(YNJ)=옌지 · barText "🔥 옌지 왕복 15만 원 · …" (코드 0)',
              VB['city'] == '옌지' and VB['hph'] == '하이퐁' and VB['bar'].startswith('🔥 옌지 왕복 15만 원 · 3.2(화) - 3.6(토) 5일 ›'), VB)
        LK = json.loads(pg.evaluate(r"""() => {
          const f = window.jb347Flights;
          const a = (document.querySelector('.v347ddeal[data-v347-deal="YNJ"]') || {}).getAttribute ? document.querySelector('.v347ddeal[data-v347-deal="YNJ"]').getAttribute('data-v347-link') : '';
          const q1 = f.linkedUrl('https://www.aviasales.com/x?foo=1&currency=usd');
          const q2 = f.linkedUrl('https://www.aviasales.com/x?locale=en#top');
          const q3 = f.linkedUrl('');
          try{ localStorage.setItem('ui_lang_v1','ja'); }catch(e){}
          const j1 = f.linkedUrl('https://www.aviasales.com/ynj');
          try{ localStorage.setItem('ui_lang_v1','ko'); }catch(e){}
          return JSON.stringify({ a: a, q1: q1, q2: q2, q3: q3, j1: j1 });
        }"""))
        check('PW 390 예약 링크: 카드 링크가 앱 언어에 맞춰 locale=ko&currency=krw · 기존 쿼리 있으면 & 로 이어 붙이고 기존 currency=usd·locale=en 덮어쓰기 · 해시 유지 · ja→locale=ja&currency=jpy · 빈 링크 안전',
              LK['a'] == 'https://www.aviasales.com/ynj?locale=ko&currency=krw'
              and LK['q1'] == 'https://www.aviasales.com/x?foo=1&currency=krw&locale=ko'
              and LK['q2'] == 'https://www.aviasales.com/x?locale=ko&currency=krw#top'
              and LK['q3'] == '' and LK['j1'] == 'https://www.aviasales.com/ynj?locale=ja&currency=jpy', LK)
        mg = re.search(r"function gtxParse\(d\)\{.*?\n  \}", html, flags=re.S)
        gsrc = mg.group(0) if mg else ''
        G = json.loads(pg.evaluate("""(src) => { try{
          const f = eval('(' + src + ')');
          return JSON.stringify({ fn: true,
            r1: f([[["부산","Busan",null,null,10]],null,"en",null,null,null,0.94626474,null,[["en"],null,[0.94626474],["en"]]]),
            r2: f([[["안녕","hello",null,null,10],["세계","world",null,null,10]],null,"ko"]),
            r3: f(["a","b"]) });
        }catch(e){ return JSON.stringify({ fn: false, err: String(e) }); } }""", gsrc))
        check('PW 390 gtxParse(index.html) — 번역문 d[0] 만: "부산" (en·0.94626474 안 붙음) · 문장 여러 개 이어 붙임 · 평평한 배열은 공백 연결',
              G.get('fn') is True and G['r1'] == '부산' and G['r2'] == '안녕세계' and G['r3'] == 'a b', G)
        check('PW 390 항공권 도시명 pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        browser.close()
except Exception as exc:  # noqa: BLE001
    import traceback
    traceback.print_exc()
    check('Playwright 섹션 실행', False, str(exc)[:300])

# ======================================================================
print('\n=== v360 checks: %d개 · PASS %d · FAIL %d ===' % (checks[0], checks[0] - len(fails), len(fails)))
print('SHOTS:', SHOTS)
if fails:
    print('FAIL 목록:', ', '.join(fails))
