#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v358 검사 — June bee v358 챕터 4 프론트 (1.0.165 / versionCode 358)
  ① 🔥 뚝 떨어진 항공권 UI 개편 — 기간 `3.2(화) - 3.9(화)` + `8일` · 편도 표기 · `-24%` 배지 ·
     20% 필터/null·미달 제외 · 0건 빈 상태 문구 · 정렬 토글(할인율순/가격순) · 안내문 교체 + 최근 업데이트 시각
  ② 🏞️ GPS 명소·지형 사진 카드 — 여행 비서 홈(3×3 아래 TRAVEL VOICE 위) + 커뮤니티 홈 · Wikipedia GeoSearch +
     Wikimedia · 한국어 우선 이름 · 탭 → Google Maps · 폴백 풍경 4종/그라데이션 · 좌표 해시 24h 캐시 · timeout 2.5s
  ③ ❄️ 눈·비 배경 애니메이션 — Canvas · pointer-events:none · 모달/번역기 시 정지 · prefers-reduced-motion ·
     설정 ON/OFF(기본 ON)
  ④ 🪪 BeeChat 디지털 명함 카드 + 자동 제작기 — 친구 탭 내 명함(다크 골드 벌집·금 테두리·벌·QR) · 에디터 ·
     실시간 미리 보기 · 사진으로 저장 · 공유 · airPayload
  ⑤ 📇 밀기·당기기 명함 건네기 카드 기본 접힘 · 펼침 상태 localStorage 기억
  ⑥ 버전 1.0.165 / 358 · 공지 7개 국어 v358 · index ≤ 4,290,000 B · assets 미러 · esprima · 금지 권한 0

  LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v358_chapter4_front.py
"""
import base64
import datetime
import hashlib
import json
import os
import re
import sys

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
KT_DIR = os.path.join(ANDROID, 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice')
MA_KTS = open(os.path.join(KT_DIR, 'MainActivity.kt'), encoding='utf-8').read()


def mod(f):
    return open(os.path.join(MOD_DIR, f), encoding='utf-8').read()


FLIGHTS = mod('v347-flights.js')
DEALS = mod('v355-deals-banner.js')
PLACE = mod('v358-place-photo.js')
WX = mod('v358-weather-fx.js')
CARD = mod('v358-bizcard.js')
BEECHAT = mod('v347-beechat.js')
GEMS = mod('v347-gems.js')
NOTICES = mod('notices.js')
V160 = mod('v160-i18n.js')
V349F = mod('v349-fixes.js')
V342B = mod('v342-beechat-error-report.js')
V357 = mod('v357-hotfix.js')
SHOTS = os.environ.get('SHOT_DIR', '/workspace/work/v361-shots/reg-v358')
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
print('\n[① 버전 358 / 1.0.165 · index ≤ 4,290,000 B · assets 미러 · esprima · 금지 권한 0]')
# ======================================================================
check('build.gradle.kts versionCode 372 · versionName "1.0.165"',
      re.search(r'versionCode\s*=\s*372\b', GRADLE_TXT) is not None and 'versionName = "1.0.172"' in GRADLE_TXT)
check('index.html 버전 — 1.0.165 푸터 2곳 · V265_VERSION 158 · V265_VERSION_CODE 361 · 1.0.160 잔존 0',
      html.count('June bee Version 1.0.172') == 2
      and "var V265_VERSION = '1.0.' + '172', V265_VERSION_CODE = 372;" in html
      and "ver = '1.0.' + '172'" in html and '1.0.161' not in html)
idx_b = os.path.getsize(path)
check('index.html 크기 ≤ 4,290,000 B', idx_b <= 4290000, '%d B (여유 %d B)' % (idx_b, 4290000 - idx_b))
check('assets/index.html 미러 일치 · assets/modules 전체 동기화',
      os.path.exists(ASSETS) and sha(ASSETS) == sha(path)
      and all(sha(os.path.join(MOD_DIR, f)) == sha(os.path.join(ASSETS_DIR, 'modules', f)) for f in os.listdir(MOD_DIR) if f.endswith('.js')))
check('v160 appVersion 1.0.165 (7개) · v349 verFallback 1.0.165 · v342 오류보고 1.0.165/358',
      V160.count('June bee Version 1.0.172') == 7 and '1.0.161' not in V160
      and 'June bee Version 1.0.172' in V349F and "var VERSION = '1.0.172', VERSION_CODE = 372;" in V342B)
bad_syn = []
for f in sorted(os.listdir(MOD_DIR)):
    if not f.endswith('.js'):
        continue
    try:
        esprima.parseScript(mod(f))
    except Exception as exc:  # noqa: BLE001
        bad_syn.append((f, str(exc)[:60]))
check('esprima 구문 검사 — modules/*.js 전체 OK', bad_syn == [], str(bad_syn)[:200])
check('v358 로더 — v347-gems.js 의 v358-loader 목록에 신규 모듈 3개 · index 스크립트 태그 추가 0',
      "var files = ['v358-place-photo.js', 'v358-weather-fx.js', 'v358-bizcard.js'];" in GEMS
      and 'v358-place-photo.js' not in html and 'v358-weather-fx.js' not in html and 'v358-bizcard.js' not in html)
check('모듈 VERSION 358 — v356-* · v357-hotfix · v355-* · v353 · v340 · v318/v337/v339/v341 · v347-flights/v355-deals = 358',
      'var VERSION = 372;' in mod('v356-front.js') and 'var VERSION = 372;' in mod('v356-community.js')
      and 'var VERSION = 372;' in mod('v356-beechat.js') and 'var VERSION = 372;' in mod('v356-pricing.js')
      and 'var VERSION = 372;' in V357 and 'var VERSION = 372;' in mod('v355-deals-banner.js')
      and 'var VERSION = 372;' in mod('v355-sos-widget.js') and 'var VERSION = 372;' in mod('v355-live-hide.js')
      and 'var VERSION = 372;' in mod('v353-ux-cleanup.js') and 'var VERSION = 372;' in mod('v340-perf-throttle.js')
      and 'version: 372,' in mod('v318-stereo-tier.js') and 'version: 372,' in mod('v337-mode-and-keepalive.js')
      and 'version: 372,' in mod('v339-keep-and-layout.js') and 'version: 372,' in mod('v341-final-fixes.js')
      and 'version: 372,' in mod('v347-quick-sheet.js') and 'version: 372, T: V349_T' in V349F
      and 'version: 372, T: V354_T' in mod('v354-freeboard-fix.js') and 'version: 372, T: V354Q_T' in mod('v354-quick-translate.js')
      and 'version: 372,' in FLIGHTS and 'version: VERSION, T: T, t: t' in PLACE and 'version: VERSION, T: T, t: t' in WX and 'version: VERSION, T: T, t: t' in CARD)
check('금지 권한/API 0건 — MEDIA_PROJECTION · YoutubeAudioCaptureService · CALL_PHONE',
      re.search(r'uses-permission[^>]*CALL_PHONE', MANIFEST) is None and 'YoutubeAudioCaptureService' not in MANIFEST and 'MEDIA_PROJECTION' not in MANIFEST
      and all('MEDIA_PROJECTION' not in m and 'CALL_PHONE' not in m for m in (PLACE, WX, CARD, FLIGHTS, DEALS, BEECHAT)))


# ======================================================================
print('\n[② 정적 — ①~⑤ 코드 확인]')
# ======================================================================
# --- v358 ① 항공권 ---
check('① v347-flights — 7개 국어 요일 WEEK · fmtDay/periodText/daysOf(return-depart+1)/tripLabel/daysText',
      all((lg + ':[') in FLIGHTS for lg in LANGS[1:]) and "ko:['일','월','화','수','목','금','토']" in FLIGHTS
      and 'function fmtDay(s)' in FLIGHTS and 'function periodText(d)' in FLIGHTS
      and 'Math.round((b.t - a.t) / 86400000) + 1' in FLIGHTS and 'function tripLabel(d)' in FLIGHTS
      and "if(lg === 'ko') return p.m + '.' + p.d + '(' + w + ')'" in FLIGHTS)
check('① v347-flights — MIN_DROP 20 확정 · dropOf(null 처리) · fieldModeOf(dropPct/avgPrice) · filterDeals 20% 미만/null 제외 · 필드 없으면 기존대로',
      'var MIN_DROP = 20;' in FLIGHTS and 'function dropOf(d)' in FLIGHTS and 'function fieldModeOf(list)' in FLIGHTS
      and 'function filterDeals(list)' in FLIGHTS and 'if(!fm) return arr.slice(0);' in FLIGHTS
      and 'if(p !== null && p >= MIN_DROP) out.push(arr[i]);' in FLIGHTS)
check('① 필터가 응답 필드 있을 때만 — any deal hasOwn dropPct/avgPrice → fieldMode true (null 이어도 필드가 있으면 필터 모드)',
      "hasOwn(d, 'dropPct') || hasOwn(d, 'avgPrice')" in FLIGHTS and "if(hasOwn(d, 'dropPct'))" in FLIGHTS)
check('① 정렬 토글 — sortDeals(drop: 할인율 desc → price asc / price: 가격 asc) · STATE.sort 기본 drop · LS jb358_flight_sort_v1 · 버튼 ↑↓ 할인율순/가격순',
      "var LS_SORT = 'jb358_flight_sort_v1';" in FLIGHTS and "sort: 'drop'" in FLIGHTS
      and 'function sortDeals(list)' in FLIGHTS and 'if(STATE.sort === \'price\' || !fm)' in FLIGHTS
      and 'data-v347-sort="drop"' in FLIGHTS and 'data-v347-sort="price"' in FLIGHTS and 'function setSort(s)' in FLIGHTS)
check('① 빈 상태 문구 = "지금은 뚝 떨어진 특가가 없어요" (ko) · 7개 국어 · 할인율 배지 -{p}% · 최저가 배지는 최저가 카드 1장에만',
      (row7(FLIGHTS, 'empty') or {}).get('ko') == '지금은 뚝 떨어진 특가가 없어요' and row7(FLIGHTS, 'empty') is not None
      and "drop:{ko:'-{p}%'" in FLIGHTS and 'isLow ?' in FLIGHTS and 'cheapestPrice' in FLIGHTS)
check('① 하단 안내문 교체 (확정 문안 ko) · 수수료 문구 0건 · 최근 업데이트 형식 7개 국어 ("최근 업데이트: {m}월 {d}일 {h}시 {mi}분")',
      (row7(FLIGHTS, 'notice') or {}).get('ko') == '이 화면의 항공권 정보는 여러 예약처의 가격을 모아 비교해 보여 드리는 안내예요. 예약·결제·변경·환불은 각 항공사·예약처에서 진행해요. 가격은 수시로 변할 수 있어요.'
      and '수수료를 받지 않아요' not in FLIGHTS and '수수료를 받지 않아요' not in DEALS and '예약처 가격은 똑같아요' not in FLIGHTS and '예약처 가격은 똑같아요' not in DEALS
      and (row7(FLIGHTS, 'updatedFull') or {}).get('ko') == '최근 업데이트: {m}월 {d}일 {h}시 {mi}분'
      and 'id="v347DealsUpd"' in FLIGHTS and 'updatedFull(STATE.cachedAt)' in FLIGHTS)
check('① 카드 행 — 국기 flagOf · `김해 ↔ 세부 8일` (originName ↔ cityName + daysText) · 기간·왕복/편도·직항/경유 · 가격 · 할인율 배지',
      'function flagOf(code)' in FLIGHTS and 'DEST_CC' in FLIGHTS and 'function originName(code)' in FLIGHTS
      and "originName(d.origin || STATE.origin)) + ' ↔ ' + esc(nm)" in FLIGHTS and 'daysText(days)' in FLIGHTS
      and 'tripLabel(d)' in FLIGHTS and "t('stops', { n: stops }) : t('direct')" in FLIGHTS)
check('① v355-deals-banner — barText 가 tripLabel/periodText/daysText 사용 · 할인율순 정렬(fieldMode) · dropPct 20% 미만 제외 · 팝업 카드 flag/일수/기간/왕복/배지',
      'function barText()' in DEALS and 'tripLabel(d) + \' \' + fmtPrice(d.price) + \' · \' + per' in DEALS
      and 'if(fm){' in DEALS and 'function dropPctTxt(p)' in DEALS and 'v355dpDrop' in DEALS
      and 'daysText(days)' in DEALS and 'periodText(d)' in DEALS and 'tripLabel(d)' in DEALS
      and 'f3.filterDeals(arr)' in DEALS and 'updatedFull(STATE.fetchedAt)' in DEALS and 'id="v355DealsUpd"' in DEALS)
check('① v355 — 7개 국어 문구 11종 유지 (barFmt 포함) · v347 공통 표기 도우미 재사용',
      all(row7(DEALS, k) is not None for k in ['title', 'lead', 'closeTrans', 'muteToday', 'more', 'book', 'direct', 'stops', 'barFmt', 'barMuteAria', 'mutedToast'])
      and 'function fl(){ try{ return window.jb347Flights || null; }catch(e){ return null; } }' in DEALS)

# --- v358 ② GPS 사진 카드 ---
check('② place-photo — Wikipedia GeoSearch + pageimages URL (origin=* · ggsradius 10000/30000 · pithumbsize=960)',
      'generator=geosearch' in PLACE and 'ggscoord=' in PLACE and 'ggsradius=' in PLACE and 'prop=pageimages|coordinates|description' in PLACE
      and 'format=json&origin=*' in PLACE and 'var radiusList = [10000, 30000];' in PLACE and 'pithumbsize=960' in PLACE)
check('② place-photo — 자리: 여행 비서 #v210AiFooter 앞 + 커뮤니티 #v276Grid 뒤 (ensureBanner) · 같은 데이터 공유',
      "ensureBanner('v358PlaceTrip', 'v210AiFooter', true);" in PLACE and "ensureBanner('v358PlaceComm', 'v276Grid', false);" in PLACE)
check('② place-photo — 한국어 우선(앱 언어 위키 → en 폴백) · 이름/설명 · 탭 → Google Maps · pointer-events / prefers-reduced-motion',
      'WIKI_LANGS' in PLACE and "if(first !== 'en') order.push('en');" in PLACE
      and "https://www.google.com/maps/search/?api=1&query=" in PLACE
      and 'pointer-events' in PLACE and 'prefers-reduced-motion' in PLACE and 'touch-action:manipulation' in PLACE)
check('② place-photo — 폴백 4종(산악·바다·도시·들판 Wikimedia 고정 URL) + 그라데이션 · 실패 조용히(no toast) · timeout 2500ms',
      PLACE.count("k:'mountain'") == 1 and PLACE.count("k:'sea'") == 1 and PLACE.count("k:'city'") == 1 and PLACE.count("k:'field'") == 1
      and 'var FETCH_MS = 2500;' in PLACE and 'v358Place.noimg' in PLACE and 'toast(' not in PLACE
      and 'AbortController' in PLACE and 'function onImgError(box)' in PLACE)
check('② place-photo — 캐시 좌표 해시(소수 2자리)+언어+소스 버전(:c2 · v367) 키 · 24h TTL localStorage jb358_place_cache_v1 (v360)',
      "var LS_CACHE = 'jb358_place_cache_v1';" in PLACE and 'var TTL = 24 * 3600 * 1000;' in PLACE
      and 'function coordKey(lat, lon){ return Number(lat).toFixed(2) + \',\' + Number(lon).toFixed(2) + \',\' + lang(); }' in PLACE
      and "var CACHE_VER = ':c2';" in PLACE and 'var key = coordKey(pos.lat, pos.lon) + CACHE_VER;' in PLACE
      and 'window.jb169' in PLACE and "geolocate" in PLACE)

# --- v358 ③ 날씨 배경 ---
check('③ weather-fx — snow/rain 모드 · jb178.rainCheck 재사용 · 경량 Canvas #v358WxCanvas · pointer-events:none · z-index 96',
      "(m === 'snow' || m === 'rain') ? m : ''" in WX
      and 'window.jb178.rainCheck' in WX and "cv.id = 'v358WxCanvas'" in WX and 'pointer-events:none' in WX
      and 'requestAnimationFrame' in WX and 'function drawFrame(now)' in WX)
check('③ weather-fx — 모달/번역기 열리면 자동 정지 (BLOCK_IDS · screenNow trip/comm 만 · jb347Sheet) · 오프라인/날씨 없음 → 표시 안 함',
      'var BLOCK_IDS = [' in WX and "'setModal','proModal'" in WX and 'function screenNow()' in WX and 'function blockerOpen()' in WX
      and 'if(!screenNow()) return false;' in WX and 'if(blockerOpen()) return false;' in WX and 'if(isOffline()) return false;' in WX
      and 'jb347Sheet' in WX)
check('③ weather-fx — prefers-reduced-motion 시 끔(미디어쿼리 + matchMedia) · 설정 ON/OFF 토글(기본 ON · LS jb358_wxfx_on_v1)',
      'var LS_ON = \'jb358_wxfx_on_v1\';' in WX and "(prefers-reduced-motion: reduce)" in WX and 'function reducedMotion()' in WX
      and "return lsGet(LS_ON) !== '0';" in WX and "box.id = 'v358WxBox'" in WX and 'id="v358WxToggle"' in WX)
check('③ weather-fx — 7개 국어 문구 6종 완비 · 비한국어 한글 0건',
      all(row7(WX, k) is not None for k in ['head', 'desc', 'on', 'off', 'snow', 'rain']))

# --- v358 ④ 디지털 명함 ---
check('④ bizcard — LS jb358_bizcard_v1 · 이름/소개/도시/국가 + 연락처 4종 공개 ON/OFF (kakao·insta·email·phone)',
      "var LS_CARD = 'jb358_bizcard_v1';" in CARD and "var CONTACT_KEYS = ['kakao','insta','email','phone'];" in CARD
      and "c.name = String(raw.name || '').slice(0, 24);" in CARD and 'contacts:{ kakao:{ on:false, id:\'\' }' in CARD)
check('② place-photo — 다크 골드 벌집(honeycomb) · 금 테두리 선형 그라데이션 · 벌 아바타(drawBee) · 국기/도시 배지 · QR(jb341.makeMatrix + 벌 로고) · JUNE BEE TRAVEL',
      'function drawHoneycomb(ctx, W, H)' in CARD and 'function drawBee(ctx, cx, cy, R)' in CARD
      and 'createLinearGradient(0, 0, BW, BH)' in CARD and 'jb341.makeMatrix' in CARD
      and 'drawQrBlock(ctx, BW - 64 - QS, BH - 108 - QS, QS, inviteLink())' in CARD and "L(T.footer)" in CARD
      and 'drawContactIcon(ctx, pcs[pi].type' in CARD)
check('④ bizcard — 진입: 친구 탭 .ch3-mycard 숨김 + #v358MyCard 삽입 · 캔버스 #v358MyCardCanvas · 프로필 편집 버튼 → 에디터',
      "mc.classList.add('v358hidden')" in CARD and "w.id = 'v358MyCard'" in CARD and "id=\"v358MyCardCanvas\"" in CARD
      and "id=\"v358MyCardEdit\"" in CARD and 'function injectMyCard()' in CARD and 'function openEditor()' in CARD
      and '#ch3App .ch3-main .ch3-mycard.v358hidden{display:none !important}' in CARD)
check('④ bizcard — 에디터: 입력 4종 + 연락처 4행 공개 스위치 → 실시간 미리 보기(paintEditor → drawCard)',
      "id=\"v358cmName\"" in CARD and "id=\"v358cmTag\"" in CARD and "id=\"v358cmCity\"" in CARD and "id=\"v358cmCountry\"" in CARD
      and "'v358cm_' + k" in CARD and "class=\"v358cmOn\" id=\"v358cmOn_" in CARD and 'function onDraftInput(id)' in CARD
      and 'drawCard(pv.getContext(\'2d\'), 900, 1180, DRAFT)' in CARD)
check('④ bizcard — [🖼️ 사진으로 저장] Canvas 1080 고해상도 PNG → savePngToGallery/다운로드 · [📤 공유] navigator.share(File)',
      'function renderPng(w)' in CARD and 'var url = renderPng(1080);' in CARD and 'savePngToGallery' in CARD
      and "a.download = name" in CARD and 'function shareCard()' in CARD and 'navigator.share' in CARD and 'new File(' in CARD
      and "id=\"v358cmSavePng\"" in CARD and "id=\"v358cmShare\"" in CARD)
check('④ bizcard — airPayload(): 이름·닉네임·소개·도시·국가·아바타·연락처 공개분만·invite·link · v347-beechat airPush 가 이 데이터를 card 로 전송',
      'function airPayload()' in CARD and 'contacts: publicContacts(c)' in CARD and "avatar: c.avatar || 'bee'" in CARD
      and 'nickname: c.name' in CARD and 'link: inviteLink()' in CARD
      and 'window.jb358Card.airPayload()' in BEECHAT and 'airPayload: function(){' in BEECHAT)
check('④ bizcard — 7개 국어 문구 완비 · 비한국어 한글 0건 (핵심 키)',
      all(row7(CARD, k) is not None for k in ['myCard', 'cardTitle', 'edit', 'name', 'tagline', 'city', 'country', 'contacts', 'savePng', 'share', 'close', 'saved', 'shareCopy']))

# --- v358 ⑤ 밀기·당기기 카드 기본 접힘 ---
check('⑤ v347-beechat — (v363: 친구 탭 메인→Bee 친구 추가 QR·명함 탭으로 이동) LS jb358_aircard_open_v1 · 접힘 CSS 유지 · injectAirCard(container) 필수 · compact(data-v363-compact=1) 는 접지 않고 두 버튼 바로 표시',
      "var LS_AIR_OPEN = 'jb358_aircard_open_v1';" in BEECHAT and 'function airOpen()' in BEECHAT and 'function setAirOpen(v)' in BEECHAT
      and 'function paintAirCard()' in BEECHAT and 'function toggleAirCard(force)' in BEECHAT
      and '.v347air.collapsed p,.v347air.collapsed .v347airBtns,.v347air.collapsed .v347airHint{display:none !important}' in BEECHAT
      and "id=\"v347AirHead\"" in BEECHAT and 'toggleAirCard(true)' in BEECHAT and 'paintAirCard();' in BEECHAT
      and 'function injectAirCard(container){' in BEECHAT and 'var main = container || null; if(!main) return false;' in BEECHAT
      and "card.setAttribute('data-v363-compact', '1')" in BEECHAT and "if(card.getAttribute('data-v363-compact') === '1'){" in BEECHAT)

# --- ⑥ 공지 ---
nb = None
m = re.search(r"noticeBody:\{ko:'(.*?)', en:'", NOTICES, flags=re.S)
if m:
    nb = m.group(1)
check('notices.js — 한국어 맨 위 ncard = v372 업데이트 (A안 아이콘 · 필수 권한 6종 · 비 챗! · 바로가기 · QR|명함 · 1.5초 · 화면 유지) · v371 카드는 그 아래',
      nb is not None and nb.startswith('<div class="ncard"><b class="nttl">✨ June bee v372 업데이트</b>')
      and '아이콘' in nb and '필수 권한' in nb and '1.5초' in nb and '명함' in nb and '비 챗!' in nb and '바로가기' in nb
      and nb.split('</div>', 1)[1].startswith('<div class="ncard"><b class="nttl">✨ June bee v371 업데이트</b>'))
ok_notice = True
det_notice = []
for lg in LANGS:
    mm = re.search(r"(?:noticeBody:\{|, )" + lg + r":'(.*?)'(?=, (?:en|ja|zh|th|vi|es):'|\})", NOTICES, flags=re.S)
    if not mm or not mm.group(1).startswith('<div class="ncard"><b class="nttl">✨ June bee v372'):
        ok_notice = False; det_notice.append(lg)
        continue
    card = mm.group(1).split('</div>')[0]
    if lg != 'ko' and HANGUL.search(card):
        ok_notice = False; det_notice.append(lg + ':hangul')
check('⑥ 공지 v364 7개 국어 모두 맨 위 · 비한국어 v363 공지 카드에 한글 0', ok_notice, str(det_notice))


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

    WIKI_HIT = {'query': {'pages': {'101': {'pageid': 101, 'title': '수성못', 'description': '대구 수성구의 호수',
                                            'thumbnail': {'source': 'https://upload.wikimedia.org/wikipedia/commons/a/ab/Suseong.jpg', 'width': 960},
                                            'coordinates': [{'lat': 35.826, 'lon': 128.617}]}}}}
    WIKI_EMPTY = {'query': {'pages': {}}}
    DEALS_FIELD = {'ok': True, 'origin': 'PUS', 'currency': 'krw', 'cachedAt': CACHED_AT, 'notice': 'test', 'deals': [
        {'origin': 'PUS', 'destination': 'CEB', 'departDate': '2027-03-02', 'returnDate': '2027-03-09', 'price': 217500, 'changes': 0, 'link': 'https://www.aviasales.com/ceb', 'dropPct': 51.7, 'avgPrice': 450000},
        {'origin': 'PUS', 'destination': 'SIN', 'departDate': '2027-03-02', 'returnDate': '2027-03-09', 'price': 354300, 'changes': 1, 'link': 'https://www.aviasales.com/sin', 'dropPct': 48, 'avgPrice': 680000},
        {'origin': 'PUS', 'destination': 'HKT', 'departDate': '2027-03-02', 'returnDate': '2027-03-04', 'price': 150000, 'changes': 0, 'link': 'https://www.aviasales.com/hkt', 'dropPct': 21, 'avgPrice': 190000},
        {'origin': 'PUS', 'destination': 'OKA', 'departDate': '2027-03-02', 'returnDate': None, 'price': 120000, 'changes': 0, 'link': 'https://www.aviasales.com/oka', 'dropPct': 12, 'avgPrice': 136000},
        {'origin': 'PUS', 'destination': 'JMU', 'departDate': '2027-03-02', 'returnDate': '2027-03-05', 'price': 642086, 'changes': 0, 'link': 'https://www.aviasales.com/jmu', 'dropPct': None, 'avgPrice': None},
    ]}
    DEALS_LOW_ONLY = {'ok': True, 'origin': 'PUS', 'currency': 'krw', 'cachedAt': CACHED_AT, 'notice': 'test', 'deals': [
        {'origin': 'PUS', 'destination': 'OKA', 'departDate': '2027-03-02', 'returnDate': None, 'price': 120000, 'changes': 0, 'link': 'https://www.aviasales.com/oka', 'dropPct': 12, 'avgPrice': 136000},
        {'origin': 'PUS', 'destination': 'JMU', 'departDate': '2027-03-02', 'returnDate': '2027-03-05', 'price': 642086, 'changes': 0, 'link': 'https://www.aviasales.com/jmu', 'dropPct': None, 'avgPrice': None},
    ]}
    DEALS_LEGACY = {'ok': True, 'origin': 'PUS', 'currency': 'krw', 'cachedAt': 1798095000000, 'notice': 'test', 'deals': [
        {'origin': 'PUS', 'destination': 'BKK', 'departDate': '2027-03-01', 'returnDate': '2027-03-08', 'price': 129000, 'changes': 0, 'gate': '', 'foundAt': '', 'link': 'https://www.aviasales.com/x'},
        {'origin': 'PUS', 'destination': 'DAD', 'departDate': '2027-02-10', 'returnDate': None, 'price': 219000, 'changes': 1, 'gate': '', 'foundAt': '', 'link': 'https://www.aviasales.com/y'},
    ]}
    DEALS_V355 = {'ok': True, 'cachedAt': CACHED_AT, 'deals': [
        {'origin': 'PUS', 'destination': 'KIX', 'price': 110000, 'departDate': '2027-01-12', 'returnDate': '2027-01-16', 'changes': 0, 'link': 'https://example.com/kix', 'dropPct': 44},
        {'origin': 'PUS', 'destination': 'BKK', 'price': 239000, 'departDate': '2027-01-20', 'returnDate': '2027-01-25', 'changes': 0, 'link': 'https://example.com/bkk', 'dropPct': 31},
        {'origin': 'PUS', 'destination': 'DAD', 'price': 189000, 'departDate': '2027-02-03', 'returnDate': None, 'changes': 1, 'link': 'https://example.com/dad', 'dropPct': 26},
        {'origin': 'PUS', 'destination': 'OKA', 'price': 90000, 'departDate': '2027-02-03', 'returnDate': '2027-02-08', 'changes': 0, 'link': 'https://example.com/oka', 'dropPct': 8},
    ]}

    def api_handler(cfg, route):
        u = route.request.url
        if '/flights/deals' in u:
            route.fulfill(status=200, content_type='application/json', body=json.dumps(cfg['deals_resp']))
        elif u.startswith('https://june-bee-ai.junseongwon544.workers.dev/'):
            route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True}))
        elif re.match(r'^https://[a-z]+\.wikipedia\.org/', u):
            cfg['wiki_reqs'].append(u)
            route.fulfill(status=200, content_type='application/json', body=json.dumps(cfg['wiki']))
        elif re.match(r'^https://(upload|thumb)\.wikimedia\.org/', u):
            cfg['img_reqs'].append(u)
            if cfg['img_status'] == 200:
                route.fulfill(status=200, content_type='image/png', body=PNG_1PX)
            else:
                route.fulfill(status=404, content_type='text/plain', body='no')
        elif u.startswith('https://api.open-meteo.com/'):
            now_s = datetime.datetime.now(KST).strftime('%Y-%m-%dT%H:00')
            code = cfg['weather_code']
            cur = {'time': now_s, 'weather_code': code, 'precipitation': 0, 'rain': 0, 'showers': 0}
            if code in (61, 63, 65, 80, 81, 82):
                cur.update({'precipitation': 2.1, 'rain': 2.1})
            if code in (71, 73, 75, 77, 85, 86):
                cur.update({'precipitation': 1.2})
            body = {'current': cur,
                    'minutely_15': {'time': [now_s], 'precipitation': [cur['precipitation']], 'weather_code': [code]},
                    'hourly': {'time': [now_s], 'precipitation': [cur['precipitation']], 'precipitation_probability': [90 if code else 0], 'weather_code': [code]}}
            route.fulfill(status=200, content_type='application/json', body=json.dumps(body))
        else:
            route.fulfill(status=404, content_type='text/plain', body='blocked')

    with sync_playwright() as p:
        env = dict(os.environ)
        env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
        browser = p.chromium.launch(headless=True, env=env, executable_path=EXE if os.path.exists(EXE) else None)

        def fresh(w=390, lang='ko', theme='dark', tz='Asia/Seoul', geo=None, deals_resp=None, wiki=None,
                  img_status=200, weather_code=0, pre_extra='', reduced=None, offline=False, wait=3600):
            cfg = {
                'deals_resp': deals_resp if deals_resp is not None else DEALS_FIELD,
                'wiki': wiki if wiki is not None else WIKI_HIT,
                'img_status': img_status, 'weather_code': weather_code,
                'wiki_reqs': [], 'img_reqs': [],
            }
            kw = dict(viewport={'width': w, 'height': 800}, timezone_id=tz)
            if reduced:
                kw['reduced_motion'] = reduced
            ctx = browser.new_context(**kw)
            if offline:
                ctx.route(re.compile(r'^https?://'), lambda route: route.abort())
            else:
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
            if geo:
                pre += "localStorage.setItem('transit_geo_v1', JSON.stringify({cc:'%s', ts:Date.now()}));" % geo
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

        def set_lang(pg, lg):
            pg.evaluate("(l) => { try{ localStorage.setItem('ui_lang_v1', l); }catch(e){} }", lg)

        # ============ A. ② GPS 사진 카드 — 여행 비서(390 다크) + 커뮤니티 ============
        ctx, pg, errs, cfg = fresh(390, 'ko', 'dark')
        pg.evaluate("() => { var a = document.getElementById('aiModal'); if(a) a.hidden = false; }")
        pg.wait_for_timeout(800)
        A = json.loads(pg.evaluate(r"""() => {
          const box = document.getElementById('v358PlaceTrip'); const foot = document.getElementById('v210AiFooter');
          const gf = document.getElementById('v214IconGrid');
          const R = e => { if(!e) return null; const r = e.getBoundingClientRect(); return {l:Math.round(r.left), t:Math.round(r.top), r:Math.round(r.right), b:Math.round(r.bottom), w:Math.round(r.width), h:Math.round(r.height)}; };
          const img = box ? (box.querySelector('.v358PlaceImg.on, .v358PlaceImgB.on') || box.querySelector('.v358PlaceImg')) : null;
          return JSON.stringify({ trip: !!box, comm: !!document.getElementById('v358PlaceComm'),
            src: box ? box.getAttribute('data-v358-src') : '', name: box ? box.querySelector('.v358PlaceName').textContent : '',
            sub: box ? box.querySelector('.v358PlaceSub').textContent : '', kick: box ? box.querySelector('.v358PlaceKick').textContent : '',
            R: R(box), footR: R(foot), gridR: R(gf), cls: box ? box.className : '',
            imgSrc: img ? img.getAttribute('src') : '', photos: (window.jb358Place && window.jb358Place.stateOf) ? ((window.jb358Place.stateOf('v358PlaceTrip').photos) || []).map(x => x.thumb) : [], pe: box ? getComputedStyle(box.querySelector('.v358PlaceBtn')).getPropertyValue('touch-action') : '',
            overflow: document.documentElement.scrollWidth > window.innerWidth });
        }"""))
        check('PW 390 다크: 여행 비서 홈 — GPS 명소 사진 배너(와이키) · 이름 "수성못" · 거리/설명 · kicker',
              A['trip'] and A['src'] == 'wiki' and A['name'] == '수성못' and '5.2km' in A['sub'] and '호수' in A['sub']
              and '근처 명소' in A['kick'] and A['photos'] and A['photos'][0].startswith('https://upload.wikimedia.org/') and A['imgSrc'] in A['photos'], A)
        check('PW 390: 배너 자리 — 3×3 격자 아래 · TRAVEL VOICE(#v210AiFooter) 위 (겹침 0 · 화면 밖 없음 · 가로 넘침 0)',
              A['R'] and A['R']['w'] > 0 and A['R']['h'] > 0 and A['footR'] and A['R']['t'] > A['gridR']['b'] - 5 and A['R']['b'] <= A['footR']['t'] + 1
              and A['R']['l'] >= 0 and A['R']['r'] <= 390 and not A['overflow'], A['R'])
        check('PW 390: Wikipedia GeoSearch 요청 — 좌표/반경 10000/namespace 0/pageimages/pithumbsize 960/origin=*',
              len(cfg['wiki_reqs']) >= 1 and 'ggscoord=35.87140%7C128.60140' in cfg['wiki_reqs'][0] and 'ggsradius=10000' in cfg['wiki_reqs'][0]
              and 'ggsnamespace=0' in cfg['wiki_reqs'][0] and 'prop=pageimages' in cfg['wiki_reqs'][0] and 'pithumbsize=960' in cfg['wiki_reqs'][0], cfg['wiki_reqs'][:1])
        check('PW 390: 캐시 저장 — jb358_place_cache_v1 좌표 해시+소스 버전(35.87,128.60,ko:c2) · 24h TTL ts · item(수성못) · background-image 로드',
              json.loads(pg.evaluate("() => localStorage.getItem('jb358_place_cache_v1') || '{}'")).get('35.87,128.60,ko:c2', {}).get('item', {}).get('name') == '수성못'
              and len(cfg['img_reqs']) >= 1, cfg['img_reqs'][:2])
        pg.screenshot(path=os.path.join(SHOTS, 'v358_390_assist_gps_card.png'))
        # 탭 → Google Maps
        tap = json.loads(pg.evaluate(r"""() => {
          window.__opened = '';
          try{ window.jb215 = window.jb215 || {}; window.jb215.openUrl = function(u){ window.__opened = String(u); }; }catch(e){}
          const b = document.querySelector('#v358PlaceTrip .v358PlaceBtn'); b.click();
          return JSON.stringify({ opened: window.__opened });
        }"""))
        check('PW 390: 배너 탭 → Google Maps (장소명 + 좌표 검색 URL)',
              tap['opened'].startswith('https://www.google.com/maps/search/?api=1&query=') and '35.82600' in tap['opened'].replace('%2C', ',')
              and ('%EC%88%98%EC%84%B1%EB%AA%BB' in tap['opened'] or '수성못' in tap['opened']), tap['opened'][:140])
        # 커뮤니티 홈
        pg.evaluate("() => { var m = document.getElementById('v276CommModal'); if(m) m.hidden = false; }")
        pg.wait_for_timeout(700)
        C = json.loads(pg.evaluate(r"""() => {
          const box = document.getElementById('v358PlaceComm'); const grid = document.getElementById('v276Grid');
          const R = e => { if(!e) return null; const r = e.getBoundingClientRect(); return {l:Math.round(r.left), t:Math.round(r.top), r:Math.round(r.right), b:Math.round(r.bottom), w:Math.round(r.width), h:Math.round(r.height)}; };
          return JSON.stringify({ src: box.getAttribute('data-v358-src'), name: box.querySelector('.v358PlaceName').textContent,
            R: R(box), gridR: R(grid), gridB: Math.round(grid.getBoundingClientRect().bottom),
            overflow: document.documentElement.scrollWidth > window.innerWidth, hidden: box.hidden });
        }"""))
        check('PW 390: 커뮤니티 홈 배너 — #v276Grid 아래 · v367(#41) 현지 맛집 메뉴 사진(src food · 여행 비서 풍경과 다른 사진) · 겹침/넘침 0',
              C['src'] == 'food' and C['name'] and C['name'] != '수성못' and not C['hidden'] and C['R']['w'] > 0 and C['R']['t'] >= C['gridB'] - 2
              and C['R']['r'] <= 390 and not C['overflow'], C)
        pg.screenshot(path=os.path.join(SHOTS, 'v358_390_comm_gps_card.png'))
        check('PW 390 사진 카드 pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        # --- A2. 캐시 재사용 (재접속 시 위키 요청 0) + 폴백(빈 결과 → 풍경/그라데이션) + 360 라이트 ---
        ctx, pg, errs, cfg2 = fresh(360, 'ko', 'light', wiki=WIKI_EMPTY, img_status=404, pre_extra="localStorage.setItem('jb358_place_cache_v1', JSON.stringify({'35.87,128.60,ko:c2':{ts:Date.now(),item:{src:'wiki',name:'캐시된 명소',sub:'1.0km · 설명',thumb:'https://upload.wikimedia.org/x.jpg',lat:35.87,lon:128.60,cv:2,photos:[{thumb:'https://upload.wikimedia.org/x.jpg',name:'캐시된 명소'},{thumb:'https://upload.wikimedia.org/x2.jpg',name:'캐시된 명소'},{thumb:'https://upload.wikimedia.org/x3.jpg',name:'캐시된 명소'},{thumb:'https://upload.wikimedia.org/x4.jpg',name:'캐시된 명소'}]}}}));")
        B = json.loads(pg.evaluate(r"""() => {
          const box = document.getElementById('v358PlaceTrip'); const b = box.querySelector('.v358PlaceBtn'); const r = b.getBoundingClientRect();
          return JSON.stringify({ src: box.getAttribute('data-v358-src'), name: box.querySelector('.v358PlaceName').textContent,
            w: Math.round(r.width), r: Math.round(r.right), overflow: document.documentElement.scrollWidth > window.innerWidth });
        }"""))
        check('PW 360 라이트: 24h 캐시 재사용 — 위키 요청 0 · 캐시된 "캐시된 명소" 표시 · 배너 폭/넘침 정상',
              B['name'] == '캐시된 명소' and len(cfg2['wiki_reqs']) == 0 and B['r'] <= 360 and not B['overflow'], B)
        pg.evaluate("() => { try{ localStorage.removeItem('jb358_place_cache_v1'); }catch(e){} window.jb358Place && window.jb358Place.refresh(); }")
        pg.wait_for_timeout(900)
        F = json.loads(pg.evaluate(r"""() => {
          const box = document.getElementById('v358PlaceTrip');
          return JSON.stringify({ src: box.getAttribute('data-v358-src'), name: box.querySelector('.v358PlaceName').textContent,
            cls: box.className, ftype: box.getAttribute('data-ftype'), sub: box.querySelector('.v358PlaceSub').textContent });
        }"""))
        check('PW 360: 근처 명소 없음(빈 결과) → 폴백 풍경(오늘의 풍경 · 4종 중 1) — 이미지 실패 시 그라데이션(noimg)',
              F['src'] == 'fallback' and F['name'] == '오늘의 풍경' and 'noimg' in F['cls'] and F['ftype'] in ('mountain', 'sea', 'city', 'field'), F)
        pg.screenshot(path=os.path.join(SHOTS, 'v358_360_light_place_fallback.png'))
        check('PW 360 폴백 pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        # --- A3. 위치 없음 → 기본 풍경 폴백 / 오프라인 ---
        ctx, pg, errs, cfg3 = fresh(390, 'en', 'dark', pre_extra="""
          try{ Object.defineProperty(navigator, 'geolocation', { configurable: true, value: { getCurrentPosition: function(ok, err){ try{ err && err({ code: 1 }); }catch(e){} }, watchPosition: function(){ return 1; }, clearWatch: function(){} } }); }catch(e){}
        """)
        L = json.loads(pg.evaluate(r"""() => { const box = document.getElementById('v358PlaceTrip');
          return JSON.stringify({ src: box.getAttribute('data-v358-src'), name: box.querySelector('.v358PlaceName').textContent,
            kick: box.querySelector('.v358PlaceKick').textContent, sub: box.querySelector('.v358PlaceSub').textContent,
            lang: localStorage.getItem('ui_lang_v1') }); }"""))
        check('PW 390 EN: 위치 권한 없음 → 기본 풍경 폴백(영어 문구 · 한글 0)',
              L['src'] == 'fallback' and L['name'] == 'Scenery today' and 'Nearby spot' in L['kick']
              and not HANGUL.search(L['name'] + L['kick'] + L['sub']), L)
        ctx.close()

        # ============ B. ③ 눈·비 배경 애니메이션 ============
        # B1. 눈 (snow) — 여행 비서 → 켜짐 · 모달 열림 → 정지 · 닫힘 → 재개 · 번역기 → 정지
        ctx, pg, errs, cfg4 = fresh(390, 'ko', 'dark', weather_code=73)
        W0 = json.loads(pg.evaluate(r"""() => { try{ window.jb358Wx.setMode(''); window.jb358Wx.refreshWeather(true); }catch(e){}
          return JSON.stringify({ mode: window.jb358Wx.mode(), running: window.jb358Wx.state().running }); }"""))
        pg.wait_for_timeout(700)
        W1 = json.loads(pg.evaluate(r"""() => { window.jb358Wx.tick(); return JSON.stringify({ mode: window.jb358Wx.mode(), running: window.jb358Wx.state().running, screen: window.jb358Wx.state().screen }); }"""))
        pg.evaluate("() => { var a = document.getElementById('aiModal'); a.hidden = false; }")
        pg.wait_for_timeout(900)
        W2 = json.loads(pg.evaluate(r"""() => { const st = window.jb358Wx.state(); const cv = document.getElementById('v358WxCanvas');
          return JSON.stringify({ mode: st.mode, running: st.running, screen: st.screen, parts: st.parts.length,
            cvCls: cv ? cv.className : '', pe: cv ? getComputedStyle(cv).pointerEvents : '', z: cv ? getComputedStyle(cv).zIndex : '',
            w: cv ? cv.width : 0, h: cv ? cv.height : 0 }); }"""))
        check('PW 390: 눈(snow) 날씨 → 여행 비서 화면에서 눈송이 Canvas 켜짐 (#v358WxCanvas.on · particles ≥ 24 · pointer-events none)',
              W1['mode'] == 'snow' and W1['running'] is False and W2['mode'] == 'snow' and W2['running'] is True and W2['screen'] == 'trip'
              and W2['parts'] >= 24 and W2['cvCls'] == 'on' and W2['pe'] == 'none' and W2['w'] > 0 and W2['h'] > 0, W2)
        pg.screenshot(path=os.path.join(SHOTS, 'v358_390_assist_snow.png'))
        # 모달 열림 → 정지
        pg.evaluate("() => { var s = document.getElementById('setModal'); if(s) s.hidden = false; }")
        pg.wait_for_timeout(900)
        W3 = json.loads(pg.evaluate("() => JSON.stringify({ running: window.jb358Wx.state().running, blocker: window.jb358Wx.blockerOpen(), cvCls: (document.getElementById('v358WxCanvas')||{}).className || '' })"))
        check('PW 390: 모달(#setModal) 열리면 눈 애니메이션 자동 정지 (running false · canvas off)',
              W3['running'] is False and W3['blocker'] is True and W3['cvCls'] == '', W3)
        pg.evaluate("() => { var s = document.getElementById('setModal'); if(s) s.hidden = true; }")
        pg.wait_for_timeout(900)
        W4 = json.loads(pg.evaluate("() => JSON.stringify({ running: window.jb358Wx.state().running })"))
        check('PW 390: 모달 닫으면 다시 재생', W4['running'] is True, W4)
        # 커뮤니티 화면에서도
        pg.evaluate("() => { document.getElementById('aiModal').hidden = true; var c = document.getElementById('v276CommModal'); c.hidden = false; }")
        pg.wait_for_timeout(900)
        W5 = json.loads(pg.evaluate("() => JSON.stringify({ running: window.jb358Wx.state().running, screen: window.jb358Wx.state().screen })"))
        check('PW 390: 커뮤니티 화면에서도 눈 애니메이션 유지 (screen comm)',
              W5['running'] is True and W5['screen'] == 'comm', W5)
        pg.screenshot(path=os.path.join(SHOTS, 'v358_390_comm_snow.png'))
        # 번역기(모달 닫힘) → 정지
        pg.evaluate("() => { document.getElementById('v276CommModal').hidden = true; }")
        pg.wait_for_timeout(900)
        W6 = json.loads(pg.evaluate("() => JSON.stringify({ running: window.jb358Wx.state().running, screen: window.jb358Wx.state().screen })"))
        check('PW 390: 번역기 화면(모달 닫힘)으로 돌아오면 자동 정지', W6['running'] is False and W6['screen'] == '', W6)
        # 설정 토글
        pg.evaluate("() => { var s = document.getElementById('setModal'); s.hidden = false; }")
        pg.wait_for_timeout(800)
        S0 = json.loads(pg.evaluate(r"""() => JSON.stringify({ box: !!document.getElementById('v358WxBox'), txt: document.getElementById('v358WxToggle').textContent,
          on: window.jb358Wx.isOn(), head: document.getElementById('v358WxHead').textContent, desc: document.getElementById('v358WxDesc').textContent,
          inSet: !!(document.getElementById('v358WxBox') && document.getElementById('v358WxBox').closest('#setModal')) })"""))
        check('PW 390: ⚙️ 설정(#setModal)에 날씨 배경 애니메이션 토글 — 기본 켜짐 · 설명 문구 · 7개 국어 키',
              S0['box'] and S0['inSet'] and S0['on'] is True and S0['txt'] == '켜짐' and '날씨 배경 애니메이션' in S0['head']
              and '눈' in S0['desc'] and '비' in S0['desc'], S0)
        pg.evaluate("() => { document.getElementById('v358WxToggle').click(); }")
        pg.wait_for_timeout(300)
        S1 = json.loads(pg.evaluate("() => JSON.stringify({ on: window.jb358Wx.isOn(), txt: document.getElementById('v358WxToggle').textContent, ls: localStorage.getItem('jb358_wxfx_on_v1') })"))
        check('PW 390: 토글 OFF → 꺼짐 · localStorage 0', S1['on'] is False and S1['txt'] == '꺼짐' and S1['ls'] == '0', S1)
        pg.screenshot(path=os.path.join(SHOTS, 'v358_390_settings_wxfx.png'))
        pg.evaluate("() => { document.getElementById('setModal').hidden = true; document.getElementById('aiModal').hidden = false; }")
        pg.wait_for_timeout(900)
        S2 = json.loads(pg.evaluate("() => JSON.stringify({ running: window.jb358Wx.state().running })"))
        check('PW 390: 토글 OFF 상태에서는 여행 비서에서도 애니메이션 안 켜짐', S2['running'] is False, S2)
        pg.evaluate("() => { window.jb358Wx.setOn(true); }")
        pg.wait_for_timeout(300)
        pg.screenshot(path=os.path.join(SHOTS, 'v358_390_assist_snow.png'))
        check('PW 390 눈/설정 pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        # B2. 비 (rain) 360 라이트
        ctx, pg, errs, cfg5 = fresh(360, 'ko', 'light', weather_code=61)
        pg.evaluate("() => { document.getElementById('aiModal').hidden = false; }")
        pg.wait_for_timeout(900)
        R1 = json.loads(pg.evaluate("() => JSON.stringify({ mode: window.jb358Wx.mode(), running: window.jb358Wx.state().running, parts: window.jb358Wx.state().parts.length, len: (window.jb358Wx.state().parts[0]||{}).len || 0 })"))
        check('PW 360 라이트: 비(rain) 날씨 → 빗줄기 모드로 재생 (mode rain · parts ≥ 40 · 빗줄기 길이)',
              R1['mode'] == 'rain' and R1['running'] is True and R1['parts'] >= 40 and R1['len'] >= 9, R1)
        pg.screenshot(path=os.path.join(SHOTS, 'v358_360_light_rain.png'))
        ctx.close()

        # B3. prefers-reduced-motion → 끔 / 날씨 없음(맑음) → 표시 안 함 / 오프라인 → 표시 안 함
        ctx, pg, errs, cfg6 = fresh(390, 'ko', 'dark', weather_code=73, reduced='reduce')
        pg.evaluate("() => { document.getElementById('aiModal').hidden = false; }")
        pg.wait_for_timeout(900)
        M1 = json.loads(pg.evaluate("() => JSON.stringify({ reduced: window.jb358Wx.state().reduced, running: window.jb358Wx.state().running, runningFn: window.jb358Wx.activeWanted() })"))
        check('PW 390: prefers-reduced-motion: reduce → 눈 애니메이션 끔 · 모드가 있어도 activeWanted false',
              M1['reduced'] is True and M1['running'] is False and M1['runningFn'] is False, M1)
        ctx.close()

        ctx, pg, errs, cfg7 = fresh(390, 'ko', 'dark', weather_code=0)
        pg.evaluate("() => { document.getElementById('aiModal').hidden = false; }")
        pg.wait_for_timeout(900)
        M2 = json.loads(pg.evaluate("() => JSON.stringify({ mode: window.jb358Wx.mode(), running: window.jb358Wx.state().running })"))
        check('PW 390: 날씨 맑음(눈·비 아님) → 애니메이션 표시 안 함', M2['mode'] == '' and M2['running'] is False, M2)
        ctx.set_offline(True)
        pg.wait_for_timeout(300)
        pg.evaluate("() => { window.jb358Wx.setMode('snow'); }")
        pg.wait_for_timeout(700)
        M3 = json.loads(pg.evaluate("() => JSON.stringify({ online: navigator.onLine, running: window.jb358Wx.state().running, wanted: window.jb358Wx.activeWanted() })"))
        check('PW 390: 오프라인 → 날씨 애니메이션 표시 안 함', M3['online'] is False and M3['running'] is False, M3)
        ctx.close()

        # ============ C. ① 항공권 UI 개편 (필드 모드 / 방어 모드 / 빈 상태 / 정렬 / 언어) ============
        ctx, pg, errs, cfg8 = fresh(390, 'ko', 'dark', deals_resp=DEALS_FIELD)
        pg.evaluate("() => { window.jb347Flights.open('PUS'); }")
        pg.wait_for_timeout(1200)
        F = json.loads(pg.evaluate(r"""() => JSON.stringify({
          n: document.querySelectorAll('#v347DealsBody .v347ddeal').length,
          deal: Array.from(document.querySelectorAll('.v347ddeal')).map(x => x.getAttribute('data-v347-deal')),
          flag: Array.from(document.querySelectorAll('.v347dflag')).map(x => x.textContent),
          route: Array.from(document.querySelectorAll('.v347droute')).map(x => x.textContent),
          meta: Array.from(document.querySelectorAll('.v347dmeta')).map(x => x.textContent),
          drop: Array.from(document.querySelectorAll('.v347ddrop')).map(x => x.textContent),
          low: Array.from(document.querySelectorAll('.v347dlow')).map(x => x.textContent),
          price: Array.from(document.querySelectorAll('.v347dprice')).map(x => x.textContent),
          note: (document.getElementById('v347DealsNote')||{}).textContent || '',
          upd: (document.getElementById('v347DealsUpd')||{}).textContent || '',
          sort: Array.from(document.querySelectorAll('.v347dsort')).map(x => x.textContent + '|' + x.className),
          overflow: document.documentElement.scrollWidth > window.innerWidth
        })"""))
        check('PW 390: dropPct 필드 모드 — 20% 이상 3장만(OKA 12%·JMU null 제외) · 할인율순 기본(CEB 51.7 → SIN 48 → HKT 21)',
              F['n'] == 3 and F['deal'] == ['CEB', 'SIN', 'HKT'] and F['drop'] == ['-51.7%', '-48%', '-21%'], F['deal'])
        check('PW 390: 기간 표기 — `김해 ↔ 세부 8일` · `3.2(화) - 3.9(화) · 왕복 · 직항` (연도 없음 · 월.일+요일 · 8일 = 3.2~3.9 포함)',
              F['route'][0] == '김해 ↔ 세부 8일' and F['meta'][0] == '3.2(화) - 3.9(화) · 왕복 · 직항'
              and F['route'][2] == '김해 ↔ 푸켓 3일' and '3.2(화) - 3.4(목) · 왕복' in F['meta'][2], F['route'][:2])
        check('PW 390: 국기 이모지 · 할인율 배지 우측 · 최저가 배지는 기준 통과 최저가 1장(HKT)에만 · 가격 원 표기',
              len(F['flag']) == 3 and F['flag'][0] == '🇵🇭' and F['low'] == ['최저가'] and F['price'][2] == '150,000원', (F['flag'], F['low']))
        check('PW 390: 하단 안내문 확정 문안 · 수수료 문구 없음 · 최근 업데이트: 12월 25일 18시 53분',
              F['note'] == '이 화면의 항공권 정보는 여러 예약처의 가격을 모아 비교해 보여 드리는 안내예요. 예약·결제·변경·환불은 각 항공사·예약처에서 진행해요. 가격은 수시로 변할 수 있어요.'
              and '수수료' not in F['note'] and F['upd'] == '최근 업데이트: 12월 25일 18시 53분', F['upd'])
        check('PW 390: 정렬 토글 ↑↓ 할인율순(기본 on) / 가격순',
              F['sort'][0].startswith('↑↓ 할인율순|v347dsort on') and F['sort'][1].startswith('가격순|v347dsort'), F['sort'])
        pg.screenshot(path=os.path.join(SHOTS, 'v358_390_flights_drop_fields.png'))
        pg.evaluate("() => { document.querySelector('.v347dsort[data-v347-sort=\"price\"]').click(); }")
        pg.wait_for_timeout(350)
        F2 = json.loads(pg.evaluate("() => JSON.stringify({ deal: Array.from(document.querySelectorAll('.v347ddeal')).map(x => x.getAttribute('data-v347-deal')), sort: Array.from(document.querySelectorAll('.v347dsort')).map(x => x.className), low: Array.from(document.querySelectorAll('.v347dlow')).map(x => x.textContent) })"))
        check('PW 390: 가격순 정렬 → HKT(150,000) → CEB(217,500) → SIN(354,300) · 최저가 배지 HKT 유지 · 토글 상태',
              F2['deal'] == ['HKT', 'CEB', 'SIN'] and 'on' in F2['sort'][1] and 'on' not in F2['sort'][0] and F2['low'] == ['최저가'], F2)
        pg.evaluate("() => { document.querySelector('.v347dsort[data-v347-sort=\"drop\"]').click(); }")
        pg.wait_for_timeout(300)
        check('PW 390 항공권 pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        # C2. 0건 빈 상태 + 360 라이트
        ctx, pg, errs, cfg9 = fresh(360, 'ko', 'light', deals_resp=DEALS_LOW_ONLY)
        pg.evaluate("() => { window.jb347Flights.open('PUS'); }")
        pg.wait_for_timeout(1200)
        E = json.loads(pg.evaluate("() => { const s = document.getElementById('v347DealsStatus'); return JSON.stringify({ n: document.querySelectorAll('.v347ddeal').length, err: s ? s.getAttribute('data-v347-err') : '', txt: s ? s.textContent : '', overflow: document.documentElement.scrollWidth > window.innerWidth }); }"))
        check('PW 360 라이트: 20% 미만/null 뿐 → 카드 0장 · 빈 상태 "지금은 뚝 떨어진 특가가 없어요"',
              E['n'] == 0 and E['err'] == 'empty' and E['txt'] == '지금은 뚝 떨어진 특가가 없어요' and not E['overflow'], E)
        pg.screenshot(path=os.path.join(SHOTS, 'v358_360_light_flights_empty.png'))
        # 영어 빈 상태 문구
        set_lang(pg, 'en')
        pg.evaluate("() => { try{ localStorage.removeItem('jb358_flight_sort_v1'); }catch(e){} window.jb347Flights.paint(); }")
        pg.wait_for_timeout(200)
        E2 = json.loads(pg.evaluate("() => JSON.stringify({ txt: (document.getElementById('v347DealsStatus')||{}).textContent || '', sort: Array.from(document.querySelectorAll('.v347dsort')).map(x => x.textContent), upd: (document.getElementById('v347DealsUpd')||{}).textContent || '', title: (document.getElementById('v347DealsTtl')||{}).textContent || '' })"))
        check('PW 360 EN: 빈 상태/정렬/업데이트/제목 영어 표기 · 한글 0',
              E2['txt'] == 'No big flight drops right now' and E2['sort'][0] == '↑↓ Best discount' and E2['sort'][1] == 'Price'
              and 'Last updated:' in E2['upd'] and not HANGUL.search(E2['txt'] + E2['sort'][0] + E2['upd'] + E2['title']), E2)
        check('PW 360 빈 상태 pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        # C3. 방어 모드(필드 없음 → 기존처럼) — 390 다크, hist 하락률 배지
        ctx, pg, errs, cfg10 = fresh(390, 'ko', 'dark', deals_resp=DEALS_LEGACY, pre_extra="localStorage.setItem('jb347_flight_hist_v1', JSON.stringify({'PUS:BKK':{price:259000,at:Date.now()}}));")
        pg.evaluate("() => { window.jb347Flights.open('PUS'); }")
        pg.wait_for_timeout(1200)
        D = json.loads(pg.evaluate(r"""() => JSON.stringify({
          n: document.querySelectorAll('#v347DealsBody .v347ddeal').length,
          deal: Array.from(document.querySelectorAll('.v347ddeal')).map(x => x.getAttribute('data-v347-deal')),
          drop: Array.from(document.querySelectorAll('.v347ddrop')).map(x => x.textContent),
          meta: Array.from(document.querySelectorAll('.v347dmeta')).map(x => x.textContent),
          low: Array.from(document.querySelectorAll('.v347dlow')).map(x => x.textContent),
          fieldMode: window.jb347Flights.state().fieldMode
        })"""))
        check('PW 390: dropPct 필드 없는 응답(워커 v360 이전) → 기존처럼 2장 모두 표시(방어) · hist -50% 배지 · 편도 표기(DAD)',
              D['n'] == 2 and D['deal'] == ['BKK', 'DAD'] and D['fieldMode'] is False and '-50%' in D['drop']
              and '3.1(월) - 3.8(월) · 왕복 · 직항' == D['meta'][0]
              and D['meta'][1].startswith('2.10(수) · 편도 · 경유 1회') and '왕복' not in D['meta'][1], D)
        pg.screenshot(path=os.path.join(SHOTS, 'v358_390_flights_legacy_defensive.png'))
        # 7개 국어 표기 함수
        LANG_ROWS = {}
        for lg in LANGS:
            set_lang(pg, lg)
            LANG_ROWS[lg] = json.loads(pg.evaluate(r"""() => JSON.stringify({
              day: window.jb347Flights.fmtDay('2027-03-02'), period: window.jb347Flights.periodText({departDate:'2027-03-02', returnDate:'2027-03-09'}),
              days: window.jb347Flights.daysText(8), rt: window.jb347Flights.tripLabel({returnDate:'2027-03-09'}), ow: window.jb347Flights.tripLabel({returnDate:null}),
              upd: window.jb347Flights.updatedFull(""" + str(CACHED_AT) + r""")
            })"""))
        ok_lang = (LANG_ROWS['ko']['day'] == '3.2(화)' and LANG_ROWS['en']['day'] == '3/2 (Tue)' and LANG_ROWS['ja']['day'] == '3/2 (火)'
                   and LANG_ROWS['zh']['day'] == '3/2 (周二)' and LANG_ROWS['th']['day'].startswith('3/2 (') and LANG_ROWS['vi']['day'] == '3/2 (T3)'
                   and LANG_ROWS['es']['day'] == '3/2 (mar)' and LANG_ROWS['ko']['days'] == '8일' and LANG_ROWS['en']['days'] == '8 days'
                   and LANG_ROWS['ja']['days'] == '8日' and LANG_ROWS['zh']['days'] == '8天' and LANG_ROWS['ko']['period'] == '3.2(화) - 3.9(화)'
                   and LANG_ROWS['ko']['ow'] == '편도' and LANG_ROWS['ko']['rt'] == '왕복' and '최근 업데이트: 12월 25일 18시 53분' == LANG_ROWS['ko']['upd']
                   and all(not HANGUL.search(LANG_ROWS[l]['day'] + LANG_ROWS[l]['days'] + LANG_ROWS[l]['rt'] + LANG_ROWS[l]['ow'] + LANG_ROWS[l]['upd']) for l in LANGS if l != 'ko'))
        check('PW 390: 7개 국어 요일/일수/왕복·편도/최근 업데이트 표기 (3.2(화) · 3/2 (Tue) · 3/2 (火) · 3/2 (周二) · 3/2 (T2) · 3/2 (mar) · 8일/8 days/8日/8天)', ok_lang, LANG_ROWS)
        ctx.close()

        # ============ D. v355 팝업·1줄 바 (같은 표기 · 할인 필터) ============
        def v355_ctx(w=390, theme='dark', lang='ko', geo=None, tz='Asia/Seoul', deals=None):
            cfg = {'deals_resp': deals if deals is not None else DEALS_V355, 'wiki': WIKI_EMPTY, 'img_status': 404, 'weather_code': 0, 'wiki_reqs': [], 'img_reqs': []}
            ctx = browser.new_context(viewport={'width': w, 'height': 800}, timezone_id=tz)
            ctx.route(re.compile(r'^https?://'), lambda route: api_handler(cfg, route))
            pg = ctx.new_page(); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
            pg.add_init_script(BRIDGE)
            pre = ("localStorage.setItem('ui_lang_v1','%s'); localStorage.setItem('theme_v1','%s');" % (lang, theme))
            pre += ("localStorage.setItem('jb318_tier','free'); localStorage.setItem('jb271_tr_manual_done','1'); localStorage.setItem('jb271_asst_manual_done','1');"
                    "localStorage.setItem('jb310_coach_done_v1','1'); localStorage.setItem('jb310_coach_n_v1','3'); localStorage.setItem('ai_onboard_done_v1','1');"
                    "localStorage.setItem('ai_onboard_shown_at', String(Date.now()));"
                    "var __d=new Date(); var __t=__d.getFullYear()+'-'+('0'+(__d.getMonth()+1)).slice(-2)+'-'+('0'+__d.getDate()).slice(-2);"
                    "localStorage.setItem('jb268_notice_sched_v1', JSON.stringify({first:__t, day:__t, n:1, last:Date.now()}));")
            if geo:
                pre += "localStorage.setItem('transit_geo_v1', JSON.stringify({cc:'%s', ts:Date.now()}));" % geo
            pg.add_init_script("try{ %s }catch(e){}" % pre)
            pg.goto(URL, wait_until='load')
            pg.wait_for_timeout(2400)
            try:
                pg.wait_for_function("() => { var s = document.getElementById('jbSplash'); if(!s) return true; var c = getComputedStyle(s); return s.hidden || c.display === 'none' || Number(c.opacity) < 0.05 || s.hasAttribute('data-gone'); }", timeout=6000)
                pg.wait_for_timeout(300)
            except Exception:  # noqa: BLE001
                pass
            pg.evaluate("() => { try{ window.aiConnectClose && window.aiConnectClose(false); }catch(e){} }")
            return ctx, pg, errs

        # D1. 국내 첫 실행 팝업 — 필드 모드: 20% 미만 제외 3건 · 같은 표기
        ctx, pg, errs = v355_ctx(390, 'dark', 'ko', None, 'Asia/Seoul')
        try:
            pg.wait_for_function("() => { var p=document.getElementById('v355DealsPop'); if(!p || p.hidden) return false; var r=p.getBoundingClientRect(); return r.width>0 && r.height>0; }", timeout=6000)
        except Exception:  # noqa: BLE001
            pass
        P = json.loads(pg.evaluate(r"""() => { const pop = document.getElementById('v355DealsPop');
          const vis = !!(pop && !pop.hidden && pop.getBoundingClientRect().height > 0);
          const deals = Array.from(pop.querySelectorAll('.v355dpDeal')).map(b => ({ city: (b.querySelector('.v355dpCity')||{}).textContent||'',
            price: (b.querySelector('.v355dpPrice')||{}).textContent||'', meta: (b.querySelector('.v355dpMeta')||{}).textContent||'',
            drop: (b.querySelector('.v355dpDrop')||{}).textContent||'' }));
          return JSON.stringify({ vis, deals, upd: (document.getElementById('v355DealsUpd')||{}).textContent||'', barTxt: window.jb355Deals.barText(), n: window.jb355Deals.state().deals.length }); }"""))
        check('PW 390: v355 국내 첫 실행 팝업 — dropPct 20% 미만(OKA) 제외 3건 · 할인율순(KIX 44% → BKK 31% → DAD 26%) · 같은 기간/일수 표기',
              P['vis'] and P['n'] == 3 and '오사카' in P['deals'][0]['city']
              and '5일' in P['deals'][0]['city'] and '1.12(화) - 1.16(토) · 왕복 · 직항' == P['deals'][0]['meta']
              and P['deals'][0]['drop'] == '-44%' and '11만 원' in P['deals'][0]['price']
              and '1.20(수) - 1.25(월) · 왕복 · 직항' == P['deals'][1]['meta'] and '-31%' == P['deals'][1]['drop']
              and '2.3(수) · 편도 · 경유 1회' == P['deals'][2]['meta'] and '왕복' not in P['deals'][2]['meta'], P['deals'][:1])
        check('PW 390: v355 팝업 최근 업데이트 시각 · 1줄 바 문구에 기간+일수 포함',
              P['upd'] == '최근 업데이트: 12월 25일 18시 53분'
              and P['barTxt'] == '🔥 오사카 왕복 11만 원 · 1.12(화) - 1.16(토) 5일 ›', (P['upd'], P['barTxt']))
        pg.screenshot(path=os.path.join(SHOTS, 'v358_390_v355_popup_fields.png'))
        check('PW 390 v355 팝업 pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        # D2. 해외(비국내) → 1줄 바 (같은 표기)
        ctx, pg, errs = v355_ctx(390, 'light', 'ko', 'TH', 'Asia/Bangkok')
        pg.wait_for_timeout(1200)
        pg.evaluate("() => { try{ window.jb355Deals.slotTick(6000); }catch(e){} }")
        pg.wait_for_timeout(250)
        B2 = json.loads(pg.evaluate(r"""() => { const bar = document.getElementById('v361StatusSlot');
          const vis = !!(bar && !bar.hidden && bar.getBoundingClientRect().height > 0);
          const dl = (window.jb361Status ? window.jb361Status.alerts() : []).filter(function(a){ return a.type === 'deals'; })[0] || {};
          return JSON.stringify({ vis, txt: dl.text || '', hasDeals: !!dl.key, h: bar ? Math.round(bar.getBoundingClientRect().height) : 0, barTxt: window.jb355Deals.barText(), popVis: (function(){ var p=document.getElementById('v355DealsPop'); return !!(p && !p.hidden); })() }); }"""))
        check('PW 390 라이트(해외): v361 통합 슬롯 🔥 땡처리 — `오사카 왕복 11만 원 · 1.12(화) - 1.16(토) 5일` · 높이 ≤40px · 팝업 없음 (v355 1줄 바는 슬롯으로 통합)',
              B2['vis'] and B2['hasDeals'] and B2['txt'] == '오사카 왕복 11만 원 · 1.12(화) - 1.16(토) 5일' and B2['h'] <= 40 and not B2['popVis'], B2)
        pg.screenshot(path=os.path.join(SHOTS, 'v358_390_light_deals_bar.png'))
        check('PW 390 라이트(해외) pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        # D3. 0건(20% 미만만) → 팝업/1줄 바 자동 숨김
        ctx, pg, errs = v355_ctx(390, 'dark', 'ko', None, 'Asia/Seoul', deals={'ok': True, 'cachedAt': CACHED_AT, 'deals': [DEALS_V355['deals'][3]]})
        pg.wait_for_timeout(1500)
        Z = json.loads(pg.evaluate("() => JSON.stringify({ n: window.jb355Deals.state().deals.length, barVis: !!(document.getElementById('v355DealsBar') && !document.getElementById('v355DealsBar').hidden), popVis: !!(document.getElementById('v355DealsPop') && !document.getElementById('v355DealsPop').hidden) })"))
        check('PW 390: v355 20% 이상 0건 → 팝업·1줄 바 자동 숨김', Z['n'] == 0 and not Z['barVis'] and not Z['popVis'], Z)
        ctx.close()

        # ============ E. ④ 디지털 명함 · ⑤ 접힘 카드 ============
        ctx, pg, errs, cfgE = fresh(390, 'ko', 'dark', pre_extra="localStorage.setItem('jb_ch3_mock_v1','1');")
        pg.evaluate("() => { try{ window.jbOpenMessenger({tab:'friends'}); }catch(e){} }")
        pg.wait_for_timeout(1600)
        C1 = json.loads(pg.evaluate(r"""() => {
          const wrap = document.getElementById('v358MyCard'); const cv = document.getElementById('v358MyCardCanvas');
          const old = document.querySelector('#ch3App .ch3-mycard');
          const air = document.getElementById('v347AirCard');
          const pb = document.getElementById('v347AirPushBtn');
          const pr = pb ? pb.getBoundingClientRect() : null;
          let painted = false;
          if(cv){ const d = cv.getContext('2d').getImageData(0, 0, cv.width || 900, cv.height || 1180).data; let s = 0; for(let i = 0; i < d.length; i += 4000) s += d[i] + d[i+1] + d[i+2]; painted = s > 0; }
          return JSON.stringify({ ch3: !!(document.getElementById('ch3App') && !document.getElementById('ch3App').hidden),
            wrap: !!wrap, cv: !!cv, painted, oldCls: old ? old.className : '',
            air: !!air, airCls: air ? air.className + '|' + air.getAttribute('data-v358-air') : '', airHead: !!document.getElementById('v347AirHead'),
            pushVis: !!(pr && pr.width > 0 && pr.height > 0), editTxt: (document.getElementById('v358MyCardEdit')||{}).textContent || '',
            lab: (document.getElementById('v358MyCardLab')||{}).textContent || '' ,
            wrapR: wrap ? (function(){ const r = wrap.getBoundingClientRect(); return {w:Math.round(r.width), l:Math.round(r.left), r:Math.round(r.right)}; })() : null,
            wrapDisp: wrap ? getComputedStyle(wrap).display : '',
            overflow: document.documentElement.scrollWidth > window.innerWidth });
        }"""))
        check('PW 390: BeeChat 친구 탭 — v367(#26 후속) 내 명함 카드(#v358MyCard)는 친구 탭 메인에서 숨김(display none) · 기존 .ch3-mycard 숨김 · 캔버스 그림 있음',
              C1['ch3'] and C1['wrap'] and C1['cv'] and C1['painted'] and 'v358hidden' in C1['oldCls']
              and C1['wrapDisp'] == 'none'
              and '프로필 편집' in C1['editTxt'] and '내 명함' in C1['lab'] and C1['wrapR']['w'] <= 390 and not C1['overflow'], C1)
        check('PW 390 (v363): 친구 탭 메인에는 밀기·당기기 카드 없음 — 새 Bee 친구 추가(QR·명함) 안으로 이동', not C1['air'], C1['airCls'])
        pg.screenshot(path=os.path.join(SHOTS, 'v358_390_beechat_mycard_collapsed.png'))
        # v363: 밀기·당기기 카드는 헤더 👤+ → Bee 친구 추가(QR·명함) 안에, 접힘 없이 두 버튼이 바로 보인다
        # v369: 👤+ 친구 추가는 친구 검색(id) 탭으로 — QR·명함 탭은 헤더 ▦ 버튼(#v366QrBtn)
        pg.evaluate("() => { var b = document.getElementById('v366QrBtn') || document.getElementById('ch3AddFriendBtn'); if(b) b.click(); }")
        pg.wait_for_timeout(600)
        C2 = json.loads(pg.evaluate(r"""() => { const c = document.getElementById('v347AirCard'); const b = document.getElementById('v347AirPushBtn'); const r = b ? b.getBoundingClientRect() : null;
          return JSON.stringify({ inHost: !!(c && document.getElementById('v363AirHost') && document.getElementById('v363AirHost').contains(c)),
            cls: c ? c.className : '', state: c ? c.getAttribute('data-v358-air') : '', compact: c ? c.getAttribute('data-v363-compact') : '',
            pushVis: !!(r && r.width > 0 && r.height > 0),
            desc: c ? (c.querySelector('p') || {}).textContent || '' : '', btns: c ? c.querySelectorAll('.v347airBtns button').length : 0,
            cardInHost: !!(document.getElementById('v358MyCard') && document.getElementById('v363CardHost') && document.getElementById('v363CardHost').contains(document.getElementById('v358MyCard'))),
            cardVis: (function(){ const w = document.getElementById('v358MyCard'); if(!w) return false; const rr = w.getBoundingClientRect(); return rr.width > 0 && rr.height > 0; })(),
            cardDisp: (function(){ const w = document.getElementById('v358MyCard'); return w ? getComputedStyle(w).display : ''; })() }); }"""))
        check('PW 390 (v363+v367): Bee 친구 추가 → QR 탭 안에 밀기·당기기 카드 · 접힘 없음 · 안내문 60초 · 버튼 2개 (v372: 명함 카드는 [명함] 탭)',
              C2['inHost'] and 'collapsed' not in C2['cls'] and C2['state'] == 'open' and C2['compact'] == '1'
              and C2['pushVis'] and '60' in C2['desc'] and C2['btns'] == 2, C2)
        pg.evaluate("() => { try{ window.jb363Add.setTab('card'); }catch(e){} }")
        pg.wait_for_timeout(450)
        C2b = json.loads(pg.evaluate(r"""() => { const w = document.getElementById('v358MyCard'); const host = document.getElementById('v363CardHost'); const cv = document.getElementById('v358MyCardCanvas');
          const rr = w ? w.getBoundingClientRect() : null;
          return JSON.stringify({ cardInHost: !!(w && host && host.contains(w)), cardVis: !!(rr && rr.width > 0 && rr.height > 0), cardDisp: w ? getComputedStyle(w).display : 'none', drawn: !!(cv && cv.getAttribute('data-v372-drawn') === '1'), edit: (document.getElementById('v363CardEdit')||{}).textContent || '' }); }"""))
        check('PW 390 (v367+v372): [명함] 탭 안에서 내 명함 카드가 보임(display · 폭>0 · data-v372-drawn) · 디지털 명함 편집 버튼 — 빈 검은 카드 버그 수정',
              C2b['cardInHost'] and C2b['cardVis'] and C2b['cardDisp'] != 'none' and C2b['drawn'] and C2b['edit'] == '디지털 명함 편집', C2b)
        pg.evaluate("() => { const x = document.getElementById('v363AddClose'); if(x) x.click(); }")
        pg.wait_for_timeout(400)
        # 에디터 열기
        pg.evaluate("() => { document.getElementById('v358MyCardEdit').click(); }")
        pg.wait_for_timeout(500)
        E0 = json.loads(pg.evaluate(r"""() => JSON.stringify({ open: !document.getElementById('v358CardModal').hidden,
          title: (document.getElementById('v358cmTitle')||{}).textContent || '', name: document.getElementById('v358cmName').value,
          rows: document.querySelectorAll('#v358cmContacts .v358cmCrow').length,
          toggles: document.querySelectorAll('#v358cmContacts .v358cmOn').length,
          pv: !!document.getElementById('v358CardPreview'),
          btns: [document.getElementById('v358cmSavePng').textContent, document.getElementById('v358cmDownload').textContent, document.getElementById('v358cmShare').textContent, document.getElementById('v358cmClose').textContent],
          modalR: (function(){ const r = document.getElementById('v358CardModal').getBoundingClientRect(); return {w:Math.round(r.width), h:Math.round(r.height)}; })(),
          cardR: (function(){ const r = document.getElementById('v358cmCard').getBoundingClientRect(); return {w:Math.round(r.width), h:Math.round(r.height)}; })() })"""))
        check('PW 390: 프로필 편집 → 디지털 명함 에디터(이름·소개·도시·국가 + 연락처 4행 공개 스위치 + 미리 보기 캔버스 + 사진으로 저장/공유/닫기)',
              E0['open'] and '디지털 명함' in E0['title'] and E0['rows'] == 4 and E0['toggles'] == 4 and E0['pv']
              and E0['btns'][0] == '저장' and E0['btns'][1] == '⬇️ 내려받기' and E0['btns'][2] == '📤 공유' and E0['btns'][3] == '닫기'
              and E0['cardR']['w'] <= 390 and E0['cardR']['h'] <= 800, E0)
        before = pg.evaluate("() => document.getElementById('v358CardPreview').toDataURL('image/png').length")
        pg.fill('#v358cmName', 'JUN')
        pg.fill('#v358cmTag', '여행과 앱 만드는 사람')
        pg.fill('#v358cmCity', '대구 / 방콕')
        pg.fill('#v358cm_kakao', 'june_kakao')
        pg.click('#v358cmOn_kakao')
        pg.fill('#v358cm_insta', '@jun_bee')
        pg.fill('#v358cm_email', 'jun@example.com')
        pg.click('#v358cmOn_email')
        pg.fill('#v358cm_phone', '010-0000-0000')
        pg.wait_for_timeout(450)
        after = pg.evaluate("() => document.getElementById('v358CardPreview').toDataURL('image/png').length")
        E1 = json.loads(pg.evaluate(r"""() => { const d = window.jb358Card._draft() || {};
          return JSON.stringify({ name: d.name, tag: d.tagline, city: d.city, kakao: d.contacts.kakao, insta: d.contacts.insta, email: d.contacts.email, phone: d.contacts.phone,
            kOn: document.getElementById('v358cmOn_kakao').textContent, kAria: document.getElementById('v358cmOn_kakao').getAttribute('aria-checked'),
            iOn: document.getElementById('v358cmOn_insta').textContent, val: document.getElementById('v358cm_kakao').value }); }"""))
        check('PW 390: 에디터 입력 → 실시간 미리 보기 캔버스 갱신 · 연락처 공개 ON/OFF(카톡·이메일 ON / 인스타·전화 OFF) · 입력값 유지',
              'JUN' == E1['name'] and '여행과 앱 만드는 사람' == E1['tag'] and '대구 / 방콕' == E1['city']
              and E1['kakao'] == {'on': True, 'id': 'june_kakao'} and E1['email'] == {'on': True, 'id': 'jun@example.com'}
              and E1['insta'] == {'on': False, 'id': '@jun_bee'} and E1['phone'] == {'on': False, 'id': '010-0000-0000'}
              and E1['kOn'] == '공개' and E1['kAria'] == 'true' and E1['iOn'] == '비공개' and E1['val'] == 'june_kakao'
              and before != after, (before, after))
        pg.screenshot(path=os.path.join(SHOTS, 'v358_390_bizcard_editor.png'))
        # 사진으로 저장
        pg.evaluate("() => { document.getElementById('v358cmDownload').click(); }")
        pg.wait_for_timeout(400)
        G = json.loads(pg.evaluate("() => JSON.stringify({ calls: window.__galleryCalls, toast: (document.getElementById('ch3Toast')||{}).textContent || '' })"))
        check('PW 390: [🖼️ 사진으로 저장] → Canvas PNG data URL을 savePngToGallery 로 저장(파일명 june-bee-card-*.png · 1080 고해상도) · 완료 안내',
              len(G['calls']) >= 1 and G['calls'][-1]['len'] > 50000 and re.match(r'^june-bee-card-.*\.png$', G['calls'][-1]['name']) is not None
              and ('저장' in G['toast'] or '내려받' in G['toast']), G['calls'][-1] if G['calls'] else None)
        # 공유
        pg.evaluate("() => { try{ Object.defineProperty(navigator, 'share', { configurable: true, value: function(d){ window.__shared = d; return Promise.resolve(); } }); }catch(e){} try{ Object.defineProperty(navigator, 'canShare', { configurable: true, value: null }); }catch(e){} }")
        pg.evaluate("() => { document.getElementById('v358cmShare').click(); }")
        pg.wait_for_timeout(400)
        SH = json.loads(pg.evaluate("() => JSON.stringify({ shared: window.__shared || null })"))
        check('PW 390: [📤 공유] → navigator.share 호출 (제목/텍스트에 이름·소개·초대 링크)',
              SH['shared'] and 'JUN' in str(SH['shared'].get('text', '')) and 'june-bee.pages.dev/?invite=' in str(SH['shared'].get('text', '')), SH['shared'])
        pg.evaluate("() => { document.getElementById('v358cmClose').click(); }")
        pg.wait_for_timeout(450)
        C4 = json.loads(pg.evaluate(r"""() => { const d = window.jb358Card.load(); const a = window.jb358Card.airPayload();
          return JSON.stringify({ d, a, modalHidden: document.getElementById('v358CardModal').hidden,
            card: !!document.getElementById('v358MyCard'), ls: !!localStorage.getItem('jb358_bizcard_v1') }); }"""))
        check('PW 390: 저장/닫기 → jb358_bizcard_v1 저장 · airPayload = 이름·닉네임·소개·도시·국가·아바타 + 공개 연락처만(카톡·이메일) + invite/link',
              C4['modalHidden'] and C4['ls'] and C4['d']['name'] == 'JUN' and C4['d']['tagline'] == '여행과 앱 만드는 사람'
              and C4['d']['city'] == '대구 / 방콕' and C4['d']['country'] == 'KR'
              and C4['a']['name'] == 'JUN' and C4['a']['nickname'] == 'JUN' and C4['a']['tagline'] == '여행과 앱 만드는 사람'
              and C4['a']['city'] == '대구 / 방콕'
              and C4['a']['contacts'] == [{'type': 'kakao', 'value': 'june_kakao'}, {'type': 'email', 'value': 'jun@example.com'}]
              and len(C4['a']['invite']) == 6 and 'https://june-bee.pages.dev/?invite=' in C4['a']['link'], C4['a'])
        pg.wait_for_timeout(500)
        pg.screenshot(path=os.path.join(SHOTS, 'v358_390_beechat_mycard_filled.png'))
        check('PW 390 디지털 명함 pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        # E2. 360 라이트 — 접힘/펼침 상태 기억(새로 열어도 localStorage 유지) + 좁은 화면 넘침 0
        ctx, pg, errs, cfgE2 = fresh(360, 'ko', 'light', pre_extra="""
          localStorage.setItem('jb_ch3_mock_v1','1');
          localStorage.setItem('jb358_aircard_open_v1','1');
          localStorage.setItem('jb358_bizcard_v1', JSON.stringify({name:'JUN',tagline:'여행과 앱 만드는 사람',city:'대구 / 방콕',country:'KR',avatar:'bee',contacts:{kakao:{on:true,id:'june_kakao'},insta:{on:false,id:''},email:{on:true,id:'jun@example.com'},phone:{on:false,id:''}}}));
        """)
        pg.evaluate("() => { try{ window.jbOpenMessenger({tab:'friends'}); }catch(e){} }")
        pg.wait_for_timeout(1600)
        # v369: 👤+ 친구 추가는 친구 검색(id) 탭으로 — QR·명함 탭은 헤더 ▦ 버튼(#v366QrBtn)
        pg.evaluate("() => { var b = document.getElementById('v366QrBtn') || document.getElementById('ch3AddFriendBtn'); if(b) b.click(); }")
        pg.wait_for_timeout(600)
        C5 = json.loads(pg.evaluate(r"""() => { const c = document.getElementById('v347AirCard'); const b = document.getElementById('v347AirPushBtn'); const r = b ? b.getBoundingClientRect() : null;
          const w = document.getElementById('v358MyCard'); const wr = w ? w.getBoundingClientRect() : null;
          return JSON.stringify({ cls: c ? c.className : '', open: window.jb347Ch3.airOpen(), btnVis: !!(r && r.height > 0),
            inHost: !!(c && document.getElementById('v363AirHost') && document.getElementById('v363AirHost').contains(c)),
            cardW: wr ? Math.round(wr.width) : 0, cardR: wr ? Math.round(wr.right) : 0, overflow: document.documentElement.scrollWidth > window.innerWidth,
            edit: !!document.getElementById('v358MyCardEdit'), painted: (function(){ const cv=document.getElementById('v358MyCardCanvas'); if(!cv) return false; const d=cv.getContext('2d').getImageData(0,0,cv.width||900,cv.height||1180).data; let s=0; for(let i=0;i<d.length;i+=4000) s+=d[i]+d[i+1]+d[i+2]; return s>0; })() }); }"""))
        check('PW 360 라이트 (v363): Bee 친구 추가 안 밀기·당기기 카드 — 접힘 없음 · 두 버튼 보임 · 카드 폭/넘침 0 · 내 명함 그려짐',
              'collapsed' not in C5['cls'] and C5['btnVis'] and C5['inHost'] and C5['cardR'] <= 360 and not C5['overflow'] and C5['edit'] and C5['painted'], C5)
        pg.screenshot(path=os.path.join(SHOTS, 'v358_360_light_beechat_friends.png'))
        pg.evaluate("() => { const x = document.getElementById('v363AddClose'); if(x) x.click(); }")
        pg.wait_for_timeout(400)
        pg.evaluate("() => { document.getElementById('v358MyCardEdit').click(); }")
        pg.wait_for_timeout(500)
        C6 = json.loads(pg.evaluate("() => { const r = document.getElementById('v358cmCard').getBoundingClientRect(); return JSON.stringify({ w: Math.round(r.width), h: Math.round(r.height), open: !document.getElementById('v358CardModal').hidden, overflow: document.documentElement.scrollWidth > window.innerWidth, name: document.getElementById('v358cmName').value, kOn: document.getElementById('v358cmOn_kakao').textContent, iOn: document.getElementById('v358cmOn_insta').textContent }); }"))
        check('PW 360 라이트: 에디터 폭 360 이내 · 저장값 불러오기(JUN · 카톡 공개 · 인스타 비공개)',
              C6['open'] and C6['w'] <= 360 and C6['name'] == 'JUN' and C6['kOn'] == '공개' and C6['iOn'] == '비공개' and not C6['overflow'], C6)
        pg.screenshot(path=os.path.join(SHOTS, 'v358_360_light_bizcard_editor.png'))
        check('PW 360 라이트 pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        browser.close()
except Exception as exc:  # noqa: BLE001
    import traceback
    traceback.print_exc()
    check('Playwright 섹션 실행', False, str(exc)[:300])

# ======================================================================
print('\n=== v358 checks: %d개 · PASS %d · FAIL %d ===' % (checks[0], checks[0] - len(fails), len(fails)))
print('SHOTS:', SHOTS)
if fails:
    print('FAIL 목록:', ', '.join(fails))
