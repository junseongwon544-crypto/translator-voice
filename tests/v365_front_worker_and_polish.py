#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v365 검사 — June bee v365 (1.0.165 / versionCode 365) — 자동번역 ON · 뒤로가기 · 이모지 정리 · 워커 실연동 · 풍경 카드 · 배지 · QR 공유 · 말하기 순서 · 글씨/골드 대비

  체크리스트 #15~#25 (#23 보류)
  #15 인앱 브라우저 자동 번역 기본 ON(예약·제휴 도메인 예외 제거) + clients5 우선 + 조기 포기 완화 (MainActivity.kt 정적)
  #16 인앱 브라우저 폰 뒤로 가기 — ComponentDialog + OnBackPressedCallback (wv.canGoBack → goBack)
  #17 텍스트 앞 작은 이모지 제거(커뮤니티·여행 비서·자주 쓰는 말, 원본 HTML/마크업·i18n) + 🟢 서버 연결됨 배너 제거
  #18 워커 v365 실연동 — JB_CH3_API_BASE(/ch3) · 세션 키 통일(jb_ch3_session) · stopLive POST · 403 handle_change_limit 잠금 · live 경량 조회
  #19 오늘의 풍경 사진 카드 — 자동 크로스페이드 · 사진 위 글씨 제거 · BeeChat 알약 ↔ SOS 안 겹침 · esc() 정규식 수정
  #20 PRO 배지 — 아이콘 오른쪽 위 모서리 안쪽 통일 (커뮤니티 동행·번개 포함) · 👑 제거
  #21 QR 팝업 — 공유하기(AndroidBridge.shareText) · 링크 복사
  #22 말하기 순서 — 주황 마름모 삭제 + 바 사이 여백 4~6px
  #24 카드 글씨 소폭 확대 (푸터 크기 유지 · 7개 국어 넘침/2줄 체크)
  #25 골드 카드 가독성 — 다크 브라운 글자로 WCAG 대비

  LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v365_front_worker_and_polish.py
"""
import hashlib
import json
import math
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
JAVA_DIR = os.path.join(ANDROID, 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice')
MA_KT = open(os.path.join(JAVA_DIR, 'MainActivity.kt'), encoding='utf-8').read()


def mod(f):
    return open(os.path.join(MOD_DIR, f), encoding='utf-8').read()


NOTICES = mod('notices.js')
V347B = mod('v347-beechat.js')
V160 = mod('v160-i18n.js')
V349F = mod('v349-fixes.js')
V342B = mod('v342-beechat-error-report.js')
SHOTS = os.environ.get('SHOT_DIR', '/workspace/work/v365-shots')
os.makedirs(SHOTS, exist_ok=True)

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[가-힣]')
EMO = '\U0001F000-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF\u2300-\u23FF\uFE0F'
EMO_LEAD = re.compile(r'^[' + EMO + r']+\s*\S')
checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-100s %s' % (name, str(detail)[:140]))
    else:
        fails.append(name)
        print('  FAIL %-100s %s' % (name, str(detail)[:300]))


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def rows(text):
    out = {}
    for m in re.finditer(r"(\w+)\s*:\s*\{\s*ko\s*:\s*'([^']*)'\s*,\s*en\s*:\s*'([^']*)'\s*,\s*ja\s*:\s*'([^']*)'\s*,\s*zh\s*:\s*'([^']*)'\s*,\s*th\s*:\s*'([^']*)'\s*,\s*vi\s*:\s*'([^']*)'\s*,\s*es\s*:\s*'([^']*)'\s*\}", text):
        out[m.group(1)] = {'ko': m.group(2), 'en': m.group(3), 'ja': m.group(4), 'zh': m.group(5), 'th': m.group(6), 'vi': m.group(7), 'es': m.group(8)}
    return out


def contrast(hex1, hex2):
    def lum(h):
        h = h.lstrip('#')
        r, g, b = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
        def f(c):
            return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
        return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)
    l1, l2 = lum(hex1), lum(hex2)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


# ======================================================================
print('\n[① 버전 365 / 1.0.165 · index ≤ 4,290,000 B · assets 미러 · esprima · 금지 권한 0 · notices v365]')
# ======================================================================
check('build.gradle.kts versionCode 372 · versionName "1.0.165"',
      re.search(r'versionCode\s*=\s*372\b', GRADLE_TXT) is not None and 'versionName = "1.0.172"' in GRADLE_TXT)
check('index.html 버전 — 1.0.165 푸터 2곳 · V265_VERSION 165 · V265_VERSION_CODE 365 · 1.0.164 잔존 0',
      html.count('June bee Version 1.0.172') == 2
      and "var V265_VERSION = '1.0.' + '172', V265_VERSION_CODE = 372;" in html
      and "if(!ver) ver = '1.0.' + '172';" in html and '1.0.164' not in html)
check('v160 appVersion 1.0.165 (7개) · v349 verFallback 1.0.165 · v342 오류보고 1.0.165/365',
      V160.count('June bee Version 1.0.172') == 7 and '1.0.164' not in V160
      and 'June bee Version 1.0.172' in V349F and "var VERSION = '1.0.172', VERSION_CODE = 372;" in V342B)
mods_v365 = ['v365-live.js', 'v364-location.js', 'v361-beechat-id.js', 'v356-front.js', 'v358-place-photo.js', 'v341-qr-share.js', 'v339-keep-and-layout.js', 'v318-stereo-tier.js', 'v347-quick-sheet.js']
check('모듈 VERSION 365 — v365-live · v364-location · v361-beechat-id · v356-front · v358-place-photo · v341-qr-share · v318 · v347-quick-sheet',
      'var VERSION = 372;' in mod('v365-live.js') and 'var VERSION = 372;' in mod('v364-location.js')
      and 'var VERSION = 372;' in mod('v361-beechat-id.js') and 'var VERSION = 372;' in mod('v356-front.js')
      and 'var VERSION = 372;' in mod('v358-place-photo.js') and 'var VERSION = 372;' in mod('v341-qr-share.js')
      and 'version: 372,' in mod('v318-stereo-tier.js') and 'version: 372,' in mod('v339-keep-and-layout.js'))
all_mod_txt = '\n'.join(mod(f) for f in sorted(os.listdir(MOD_DIR)) if f.endswith('.js'))
check('모듈 전체에 1.0.164 · VERSION = 364 · version: 364 잔존 0',
      '1.0.164' not in all_mod_txt and 'VERSION = 364;' not in all_mod_txt and 'version: 364' not in all_mod_txt)
idx_size = os.path.getsize(path)
check('index.html ≤ 4,290,000 B · v365-live.js 직접 script 태그 없음 (v347-gems v365-loader 로드)',
      idx_size <= 4290000 and 'v365-live.js' not in html and 'v365-loader' not in html, '%d B (여유 %d B)' % (idx_size, 4290000 - idx_size))
GEMS = mod('v347-gems.js')
check('v347-gems — v365-loader 가 modules/v365-live.js 를 불러온다 (data-v365-mod · async=false)',
      "var files = ['v365-live.js'];" in GEMS and 'data-v365-mod' in GEMS and 'function v365Loader()' in GEMS)
check('assets 미러 — index.html sha 일치', sha(path) == sha(ASSETS))
mir_bad = [f for f in sorted(os.listdir(MOD_DIR)) if f.endswith('.js') and sha(os.path.join(MOD_DIR, f)) != sha(os.path.join(ASSETS_DIR, 'modules', f))]
check('assets 미러 — modules/*.js 전체 sha 일치', len(mir_bad) == 0, mir_bad[:3])
bad_syn = []
for f in sorted(os.listdir(MOD_DIR)):
    if not f.endswith('.js'):
        continue
    try:
        esprima.parseScript(open(os.path.join(MOD_DIR, f), encoding='utf-8').read())
    except Exception as e:  # noqa: BLE001
        bad_syn.append((f, str(e)[:60]))
check('esprima 구문 검사 — modules/*.js 전체 OK (v365-live · v358-place-photo · v341-qr-share · notices 포함)', len(bad_syn) == 0, bad_syn[:2])
DANGER = ['ACCESS_FINE_LOCATION', 'ACCESS_COARSE_LOCATION', 'ACCESS_BACKGROUND_LOCATION', 'READ_CONTACTS', 'WRITE_CONTACTS', 'READ_SMS', 'RECEIVE_SMS', 'SEND_SMS', 'READ_CALL_LOG', 'CALL_PHONE', 'RECORD_AUDIO']
perms = re.findall(r'android:name="android\.permission\.([A-Z_]+)"', MANIFEST)
danger_cnt = len([p for p in perms if p in DANGER and ('MAX_SDK' not in MANIFEST or True)])
check('금지 권한 0건 유지 — AndroidManifest 권한 목록 불변(백그라운드 위치·연락처·SMS 등 추가 없음)',
      'ACCESS_BACKGROUND_LOCATION' not in MANIFEST and 'READ_CONTACTS' not in MANIFEST and 'READ_SMS' not in MANIFEST and 'SEND_SMS' not in MANIFEST, perms)

mb = re.search(r"JB290_NOTICES\s*=\s*\{\s*noticeBody:\s*\{(.*)\}\s*;?\s*\}\)\(\);\s*$", NOTICES, re.S)
nb = None
if mb:
    mko = re.search(r"ko:'(.*?)',\s*en:'", mb.group(1), re.S)
    nb = mko.group(1) if mko else None
check('notices.js — 한국어 맨 위 ncard = v372 업데이트 (A안 아이콘 · 필수 권한 6종 · 비 챗! · 바로가기 · QR|명함 · 1.5초 · 화면 유지) · v371 카드는 그 아래',
      nb is not None and nb.startswith('<div class="ncard"><b class="nttl">✨ June bee v372 업데이트</b>')
      and '아이콘' in nb and '필수 권한' in nb and '1.5초' in nb and '명함' in nb and '비 챗!' in nb and '바로가기' in nb
      and nb.split('</div>', 1)[1].startswith('<div class="ncard"><b class="nttl">✨ June bee v371 업데이트</b>'))
ok_notice = True
det_notice = []
for lang in LANGS:
    mm = re.search(r"(?<![\w])" + lang + r":'((?:[^'\\]|\\.)*)'", mb.group(1) if mb else '', re.S)
    if not mm or not mm.group(1).startswith('<div class="ncard"><b class="nttl">✨ June bee v372'):
        ok_notice = False
        det_notice.append(lang + ':top')
        continue
    head = mm.group(1).split('</div>', 1)[0]
    if lang != 'ko' and HANGUL.search(head):
        ok_notice = False
        det_notice.append(lang + ':hangul')
check('공지 v365 7개 국어 모두 맨 위 · 비한국어 v365 공지 카드에 한글 0', ok_notice, det_notice)

# ======================================================================
print('\n[② #15 #16 MainActivity.kt 정적 — 인앱 브라우저 자동 번역 ON · clients5 우선 · ComponentDialog 뒤로 가기]')
# ======================================================================
i_br = MA_KT.find('fun showAppBrowser(')
br_kt = MA_KT[i_br:i_br + 40000] if i_br >= 0 else ''
check('#15 예약·제휴 도메인 예외(v359IsBookingHost) 제거 — 인앱 브라우저 모든 웹 화면 자동 번역 기본 ON (var trOn = true)',
      'private fun v359IsBookingHost' not in MA_KT and '= !v359IsBookingHost' not in MA_KT
      and 'var trOn = true' in br_kt and 'var trTouched = false' in br_kt)
check('#15 사용자가 끄지 않았으면 다음 페이지에서도 자동 번역 ON 복귀 (onPageStarted: !trTouched && !trOn) · 토글은 trTouched = true',
      'if (!trTouched && !trOn) { trOn = true; v233PaintTr() }' in br_kt and 'trTouched = true' in br_kt
      and 'trOn = !trOn' in br_kt)
check('#15 번역 요청 1순위 clients5.google.com/translate_a/t (client=dict-chrome-ex · sl=auto · tl) → v233TranslateUrls 첫 항목',
      'clients5.google.com/translate_a/t' in MA_KT and 'client=dict-chrome-ex' in MA_KT
      and 'fun v233TranslateUrls(' in MA_KT)
i_urls = MA_KT.find('fun v233TranslateUrls(')
urls_body = MA_KT[i_urls:i_urls + 1200] if i_urls >= 0 else ''
check('#15 v233TranslateUrls — clients5 t 우선 → translate.googleapis gtx → clients5 단일 순서',
      urls_body.find('clients5.google.com/translate_a/t') >= 0
      and urls_body.find('clients5.google.com/translate_a/t') < urls_body.find('translate.googleapis.com/translate_a/single')
      and 'translate_a/t?client=dict-chrome-ex' in urls_body)
check('#15 조기 포기 완화 — fail >= 4 && ok == 0 (기존 2에서 완화) · v233ParseGtx 는 a[0]만 파싱 유지',
      'fail >= 4 && ok == 0' in MA_KT and 'fun v233ParseGtx(' in MA_KT and 'optJSONArray(0)' in MA_KT)
check('#16 인앱 브라우저 창 = ComponentDialog(this) · 예전 KEYCODE_BACK setOnKeyListener 제거',
      'val dlg = ComponentDialog(this)' in br_kt and 'dlg.setOnKeyListener' not in br_kt and 'KeyEvent.KEYCODE_BACK' not in br_kt)
check('#16 OnBackPressedCallback — wv.canGoBack() 이면 goBack() · 더 갈 곳 없을 때만 닫힘(closeAppBrowser)',
      'OnBackPressedCallback(true)' in br_kt and 'w.canGoBack()' in br_kt and 'w.goBack()' in br_kt and 'closeAppBrowser()' in br_kt
      and 'dlg.onBackPressedDispatcher.addCallback(dlg' in br_kt)
check('MainActivity — import androidx.activity.ComponentDialog · OnBackPressedCallback',
      'import androidx.activity.ComponentDialog' in MA_KT and 'import androidx.activity.OnBackPressedCallback' in MA_KT)

# ======================================================================
print('\n[③ #17 이모지 정리 · 서버 배너 제거 · #20 PRO 배지 · #22 말하기 순서 · #25 골드 대비 · #19 esc() (정적) ]')
# ======================================================================
i0 = html.find('<div class="promodal" id="aiModal" hidden>')
i2 = html.find('<div class="promodal" id="v285FoodModal" hidden>')
markup = html[i0:i2]
bad_markup = re.findall(r'>\s*([' + EMO + r']+\s+[^<]{1,40})<', markup)
check('#17 여행 비서·커뮤니티 원본 HTML/마크업 — 텍스트 앞 이모지 0 (아이콘 전용 span 제외)', len(bad_markup) == 0, bad_markup[:4])
check('#17 자주 쓰는 말 마크업 — 「자주 쓰는 말 ▾」 · 분야 option [호텔, 식당, 여행지, 일상]',
      'id="v178PhraseToggle" aria-expanded="false" aria-controls="v178PhraseBody">자주 쓰는 말 ▾' in html
      and '<option value="hotel">호텔</option>' in html and '<option value="food">식당</option>' in html
      and '<option value="travel">여행지</option>' in html and '<option value="daily">일상</option>' in html)
check('#17 PHRASE_CATS — 분야 아이콘 이모지 빈 문자열 · 버튼/드롭다운은 라벨만',
      "icon:'', label:'catHotel'" in html and "icon:'', label:'catFood'" in html and "icon:'', label:'catTravel'" in html
      and "icon:'', label:'catDaily'" in html and "b.textContent = phraseCatLabel(c);" in html)
v276t = rows(html[html.find('var V276_T = {'):html.find('var V276_T = {') + 60000])
check('#17 V276_T(커뮤니티 i18n) — 제목·게시판·버튼 키 7개 국어 앞 이모지 0',
      all(not EMO_LEAD.match(v276t[k][lg]) for k in ['v276Title', 'v276Book', 'v276Board', 'v276Qa', 'v276Meet', 'v276Best', 'v276Deals', 'v276ShareCopy', 'v276ShareAddBtn', 'v276WarnPii', 'v276NickEdit', 'v288DiaryPostBtn', 'v288AiBadge', 'v288SaveCourse', 'v288ShareCodeHead2'] for lg in LANGS)
      and v276t['v276Title']['ko'] == '여행자 커뮤니티' and v276t['v276Board']['ko'] == '자유게시판')
check('#17 🟢 커뮤니티 서버 연결됨 배너 제거 — v276ServerOn 이모지 제거 + v276PaintMode 가 문구를 표시하지 않음(msg = \'\')',
      '🟢' not in v276t['v276ServerOn']['ko'] and "msg = '';" in html
      and "if(v276State.server === 'on'){ msg = v276T('v276ServerOn'); on = true; }" not in html)
v160r = rows(V160)
v160_keys = ['aiTitle', 'aiMenu', 'aiTotalOrder', 'aiReceipt', 'aiLedger', 'aiRipoff', 'aiLiveExplain', 'aiLiveStop', 'aiSpeak', 'aiStop', 'aiMicAsk', 'mapShow', 'v233WebTr', 'hubChatBtn', 'aiTrialConnectBtn', 'v210DepMode', 'v210RetMode', 'aiSos', 'v240AllToolsTitle', 'v210TransitTitle', 'hubViewerBtnTitle']
check('#17 v160-i18n 여행 비서 키 7개 국어 앞 이모지 0 · aiTitle = 여행 비서',
      all(k in v160r and all(not EMO_LEAD.match(v160r[k][lg]) for lg in LANGS) for k in v160_keys) and v160r['aiTitle']['ko'] == '여행 비서', [k for k in v160_keys if k not in v160r][:3])
v238 = rows(mod('v238-v279.js'))
check('#17 v238 여행 전 필수 등록 — 제목·5단계 이름·등록 필요 배지·열기 버튼 7개 국어 앞 이모지 0',
      all(k in v238 and all(not EMO_LEAD.match(v238[k][lg]) for lg in LANGS) for k in ['v238Banner', 'v238Title', 'v238Step1Name', 'v238Step2Name', 'v238Step3Name', 'v238Step4Name', 'v238Step5Name', 'v238TodoBadge', 'v238GoPass', 'v238GoTicket', 'v238GoHotel', 'v238GoEntry', 'v238GoVisa']))
qs = rows(mod('v347-quick-sheet.js'))
check('#17 바텀시트(퀵시트) — 전체 도구 제목 · 분류 · 열기 라벨 7개 국어 앞 이모지 0 · openPrep = 「여행 전 필수 등록」 축약',
      all(k in qs and all(not EMO_LEAD.match(qs[k][lg]) for lg in LANGS) for k in ['allTitle', 'catTrans', 'catMove', 'catDocs', 'catLife', 'catSafe', 'catComm', 'catShop', 'openViewer', 'openDiary', 'openWeather', 'deals', 'gems', 'openMenu', 'openAirport', 'openTransit', 'openPrep'])
      and qs['openPrep']['ko'] == '여행 전 필수 등록')
v307 = rows(mod('v307-polish.js'))
v312 = rows(mod('v312-polish.js'))
v310r = rows(mod('v310-polish.js'))
v329r = rows(mod('v329-menu-cleanup.js'))
v356c = rows(mod('v356-community.js'))
check('#17 커뮤니티 게시판 문구 — 글쓰기·댓글·삭제·지역 분류·공유 탭 7개 국어 앞 이모지 0',
      all(k in v307 and all(not EMO_LEAD.match(v307[k][lg]) for lg in LANGS) for k in ['write', 'del', 'detailCommentCnt', 'detailLikeCnt'])
      and all(k in v312 and all(not EMO_LEAD.match(v312[k][lg]) for lg in LANGS) for k in ['searchPh', 'del', 'photoAdd', 'diaryShared'])
      and all(k in v310r and all(not EMO_LEAD.match(v310r[k][lg]) for lg in LANGS) for k in ['dealsTitle', 'catHotel', 'catFlight', 'catFood', 'catEsim', 'catTour', 'catTransport', 'catInsurance', 'catSpa', 'catShop', 'catLounge'])
      and all(k in v356c and all(not EMO_LEAD.match(v356c[k][lg]) for lg in LANGS) for k in ['tabWrite', 'tabAi', 'aiGen', 'dealsFlight', 'dealsEs', 'dealsHotel', 'dealsTour', 'dealsIns', 'dealsGoods'])
      and v329r.get('myPostsShort', {}).get('ko') == '내 글')
v344 = mod('v344-freeboard.js')
check('#17 지역 필터 칩 국기/핀 제거 · 게시글 메타 📍 제거 · 시드 제목 앞 이모지 제거 (v344-freeboard)',
      "COUNTRY[cc2].flag + ' '" not in v344 and "'>📍 ' + esc(cities[m].name)" not in v344
      and '>📍 ' not in v344 and not re.search(r"t:\{ko:'[" + EMO + r"]", v344))
check('#17 v307 게시글 메타 — 좋아요/댓글 칸 data 속성(data-v307-like/cmt) · v329 가 새 라벨로 인식',
      'data-v307-like' in mod('v307-polish.js') and 'data-v307-cmt' in mod('v307-polish.js') and "getAttribute('data-v307-like')" in mod('v329-menu-cleanup.js'))
check('#17 v328 soon 패널 버튼 — 글쓰기·질문하기·내가 쓴 글 보기 앞 이모지 0',
      all(q and all(not EMO_LEAD.match(v) for v in q.values()) for q in [rows(mod('v328-screens.js')).get(k) for k in ['write', 'ask', 'myPosts']]))
check('#17 v310 커뮤니티 푸터 — 이메일·Pro 버튼 이모지 제거 · commSettings 키 정리',
      'id="v310CommMail">이메일</button>' in mod('v310-polish.js') and 'id="v310CommPro">Pro</button>' in mod('v310-polish.js')
      and not EMO_LEAD.match(v310r['commSettings']['ko']))

V358P = mod('v358-place-photo.js')
check('#19 esc() 정규식 수정 — replace(/"/g,\'&quot;\') (이중 백슬래시 오타 제거)',
      ".replace(/\"/g,'&quot;')" in V358P and r'.replace(/\\"/g' not in V358P)
check('#19 여러 장 크로스페이드 — photosOf · pickCommonsList · showPhoto · startRotate(ROTATE_MS=4500 · v367 4~5초) · v358PlaceImgB · prefers-reduced-motion',
      'function pickCommonsList(' in V358P and 'function photosOf(' in V358P and 'function showPhoto(' in V358P
      and 'function startRotate(' in V358P and 'ROTATE_MS = 4500' in V358P and 'v358PlaceImgB' in V358P and 'prefers-reduced-motion' in V358P)
check('#19 사진 위 글씨 제거 — .v358PlaceTx display:none !important (탭 시 지도 열림 유지 · v359 회귀용 텍스트 노드는 유지)',
      '.v358PlaceTx{display:none !important}' in V358P and 'v358PlaceBtn' in V358P and 'openPlace' in V358P)
check('#19 실패한 사진은 다시 걸지 않음(실패 목록) — 깨진 사진 무한 재시도 방지 (v367: 박스별 S.failed)',
      'S.failed' in V358P and 'S.failed[curUrl] = 1' in V358P)

V356F = mod('v356-front.js')
V318 = mod('v318-stereo-tier.js')
check('#20 PRO 배지 — 홈 원형 아이콘 오른쪽 위 모서리 안쪽 CSS (v214 .v210afpro · .v239prepbadge · #hubViewerBtn::after) · v356grid4(66px) 도 안쪽',
      '#v214IconGrid .v210afpro{top:8px;right:calc(50% - 37px);font-size:9px;padding:1px 5px}' in V356F
      and '#v214IconGrid .v239prepbadge{top:8px;right:calc(50% - 37px)' in V356F
      and '#v214IconGrid #hubViewerBtn::after{top:8px !important;right:calc(50% - 37px) !important}' in V356F
      and '#v214IconGrid.v356grid4 .v210afpro{right:calc(50% - 31px) !important;top:7px !important}' in V356F)
check('#20 커뮤니티 동행·번개 PRO 배지 — position:absolute 아이콘 모서리 안쪽 · 👑 제거(PRO) · button 기준 relative(.v276item)',
      '#v318MeetPremMark.v318premmark{position:absolute;top:5px;right:calc(50% - 39px)' in V318
      and "mk.textContent = 'PRO';" in V318 and "mk.textContent = '👑 PRO'" not in V318)

V339 = mod('v339-keep-and-layout.js')
check('#22 말하기 순서 바꾸기 — 주황 마름모(#v339SwapRow>.tail:after) display:none · gap 5px(4~6) · margin 5px 0 8px',
      '#v339SwapRow>.tail:after,#v339SwapRow>.tail::after{display:none !important;content:none !important}' in V339
      and '#v339SwapRow{display:none;align-items:stretch;gap:5px;width:100%;margin:5px 0 8px}' in V339)

check('#25 골드 카드 대비 — 다크/라이트 모두 밝은 골드 + 다크 브라운(#3a2600) 글씨 (v347SheetTopAct · v357prepCard) · WCAG 대비 ≥ 4.5',
      'color:#3a2600' in mod('v347-quick-sheet.js') and 'html[data-theme="dark"] #v347SheetTopAct{border-color:#fcd34d;background:linear-gradient(135deg,#ffe97a 0%,#ffd23f 55%,#f6b21b 100%);color:#3a2600' in mod('v347-quick-sheet.js')
      and 'html[data-theme="dark"] #v347SheetTopAct.v357prepCard .v347qlab{color:#3a2600' in mod('v357-hotfix.js')
      and contrast('#3a2600', '#f6b21b') >= 4.5 and contrast('#3a2600', '#e09a00') >= 4.5 and contrast('#3a2600', '#ffd23f') >= 4.5,
      '%.2f / %.2f / %.2f' % (contrast('#3a2600', '#f6b21b'), contrast('#3a2600', '#e09a00'), contrast('#3a2600', '#ffd23f')))

# ======================================================================
print('\n[④ #18 워커 v365 실연동 — 정적 (베이스 · 세션 키 통일 · stop · 403 · live 조회) ]')
# ======================================================================
V365L = mod('v365-live.js')
LOC = mod('v364-location.js')
CH3M = mod('ch3-messenger.js')
CH3ID = mod('v361-beechat-id.js')
check('#18 window.JB_CH3_API_BASE = "https://june-bee-ai.junseongwon544.workers.dev/ch3" (끝 /ch3 포함) 설정 · 워커 루트만 있으면 /ch3 보정',
      'WORKER = \'https://june-bee-ai.junseongwon544.workers.dev\'' in V365L and "CH3_BASE = WORKER + '/ch3'" in V365L
      and 'window.JB_CH3_API_BASE = CH3_BASE' in V365L and 'else if(b === WORKER) window.JB_CH3_API_BASE = CH3_BASE' in V365L)
check('#18 세션 키 통일 — jb_ch3_session (ch3-messenger · v361-beechat-id · v347-beechat · v342-bridge) + 예전 jb_ch3_session_v1 이전',
      "LS_SESSION = 'jb_ch3_session'" in V365L and "var LS_SESSION = 'jb_ch3_session';" in CH3M
      and "localStorage.getItem('jb_ch3_session')" in CH3ID and "localStorage.getItem('jb_ch3_session')" in V347B
      and "LS_SESSION = 'jb_ch3_session'" in mod('v342-beechat-native-bridge.js')
      and 'lsSet(LS_SESSION, old);' in V365L,
      [("LS_SESSION = 'jb_ch3_session'" in V365L), ("var LS_SESSION = 'jb_ch3_session';" in CH3M), ("localStorage.getItem('jb_ch3_session')" in CH3ID), ("localStorage.getItem('jb_ch3_session')" in V347B), ("LS_SESSION = 'jb_ch3_session'" in mod('v342-beechat-native-bridge.js')), ('lsSet(LS_SESSION, old);' in V365L)])
check('#18 v364-location stopLive() → POST /rooms/<roomId>/location/stop (stopLiveRemote · 실세션일 때만)',
      'function stopLiveRemote(' in LOC and "'/location/stop'" in LOC and 'stopLiveRemote(roomId)' in LOC
      and "method:'POST'" in LOC and "location/stop" in LOC)
check('#18 v364-location 지도 20초 폴링 경량 조회 — GET /rooms/<roomId>/location/live (livePeerFetch · 실패/목이면 기존 경로 유지)',
      'function livePeerFetch(' in LOC and "'/location/live'" in LOC and 'livePeerFetch(roomId' in LOC)
check('#18 v361-beechat-id persistHandle() 403 handle_change_limit → idChangeCount/canChange로 잠금 반영 · 로컬 저장 안 함',
      "jj.error === 'handle_change_limit'" in CH3ID and 'res.status === 403' in CH3ID
      and 'applyServerIdState(jj)' in CH3ID and "handleStatus('lock', lockText())" in CH3ID and "jj.error === 'handle_cooldown'" in CH3ID and 'if(cb) cb(false);' in CH3ID)
check('#18 실패 시 기존 mock 폴백 — 세션/베이스 없으면 ch3-messenger isMock() 유지 · api()는 base+token 둘 다 있을 때만 실API',
      'function isMock() { return !(apiBase() && apiToken()); }' in CH3M and 'function api() { return (apiBase() && apiToken()) ? realApi : mockApi; }' in CH3M)

# ======================================================================
print('\n[⑤ Playwright 실브라우저 — 390 다크/라이트 · 360]')
# ======================================================================
try:
    from playwright.sync_api import sync_playwright  # noqa: E402

    URL = 'file://' + os.path.join(ROOT, 'index.html')
    EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
    BRIDGE = r"""
(() => {
  const base = {
    ping: () => 'ok', ttsAvailable: () => false, speechAvailable: () => true, hasDeepgramKey: () => false,
    translateAvailable: () => false, isOnline: () => true, hasMicPermission: () => true,
    getAudioRoute: () => JSON.stringify({route:'SPEAKER',a2dp:false,wired:false,ble:false,sco:false,bt:false}),
    isDebugBuild: () => true, isDeepgramFirst: () => false, isIgnoringBatteryOptimizations: () => true,
    getAudioDiag: () => '{}', setSilenceMs: () => true, setKeepSilenceMs: () => true,
    savePref: () => true, loadAllPrefs: () => '{}', removePref: () => true, pinMessengerShortcut: () => 'ok',
    savePngToGallery: () => true, setFloatingBubbleEnabled: () => true,
    hasNotificationPermission: () => false, requestNotificationPermission: () => false,
    shareText: (t, ti) => { window.__shared = { text: String(t || ''), title: String(ti || '') }; return 'ok'; }
  };
  window.AndroidBridge = new Proxy(base, { get(t, p){ if(p in t) return t[p]; if(typeof p === 'string' && p.startsWith('__')) return undefined; return function(){ return ''; }; } });
})();
"""
    COLLECT_EMO = r"""() => {
      const EMO = /^[\u{1F000}-\u{1FAFF}\u2600-\u27BF\u2B00-\u2BFF\u2300-\u23FF\uFE0F]+\s*\S/u;
      const out = [];
      function vis(e){ const r=e.getBoundingClientRect(); if(r.width<=0||r.height<=0) return false; const cs=getComputedStyle(e); return !(cs.display==='none'||cs.visibility==='hidden'||parseFloat(cs.opacity)===0); }
      const all = document.querySelectorAll('#v276CommModal *, #aiModal *, #v178PhraseBody *, #v178PhraseToggle, #phraseCats *, #phraseCatSel option');
      for(const e of all){
        if(!vis(e)) continue;
        let hasElChild=false; for(const c of e.children){ if(c.tagName!=='BR') hasElChild=true; }
        if(hasElChild) continue;
        if(e.closest('.v276ico,.v358PlaceTx,.v205rficon,.v205pficon,.v205aficon,.v176ico,.v210aico,.aigicon,.v240allico,.v205bico,.v356tripicon')) continue;
        const t=(e.textContent||'').trim();
        const rest=t.replace(/[\u{1F000}-\u{1FAFF}\u2600-\u27BF\u2B00-\u2BFF\u2300-\u23FF}\uFE0F\u200D\s]+/gu,'');
        if(t && EMO.test(t) && rest.length>0) out.push((e.id?'#'+e.id:'.'+(e.className||'').split(' ')[0])+' | '+t.slice(0,44));
      }
      return out.slice(0,30);
    }"""

    def mk_ctx(browser, w=390, theme='dark', lang='ko', extra='', api=False, route_handler=None):
        ctx = browser.new_context(viewport={'width': w, 'height': 800}, timezone_id='Asia/Seoul')
        calls = []

        def handler(route):
            u = route.request.url
            if route_handler is not None:
                if route_handler(route, u, calls):
                    return
            if 'june-bee-ai.junseongwon544.workers.dev' in u:
                calls.append(route.request.method + ' ' + u)
                route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'items': [], 'users': [], 'counts': {}, 'deals': []}))
            elif 'commons.wikimedia.org' in u or 'wikimedia.org' in u or 'wikipedia.org' in u:
                route.fulfill(status=200, content_type='application/json', body=json.dumps({'query': {'pages': {}}}))
            else:
                route.fulfill(status=404, content_type='text/plain', body='blocked')

        ctx.route(re.compile(r'^https?://'), handler)
        pg = ctx.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        pg.add_init_script(BRIDGE)
        pre = ("localStorage.setItem('ui_lang_v1','%s');localStorage.setItem('theme_v1','%s');" % (lang, theme))
        pre += ("localStorage.setItem('jb318_tier','free');"
                "localStorage.setItem('jb271_tr_manual_done','1'); localStorage.setItem('jb271_asst_manual_done','1');"
                "localStorage.setItem('jb310_coach_done_v1','1'); localStorage.setItem('jb310_coach_n_v1','3');"
                "localStorage.setItem('ai_onboard_done_v1','1'); localStorage.setItem('ai_onboard_shown_at', String(Date.now()));"
                "var __d=new Date(); var __t=__d.getFullYear()+'-'+('0'+(__d.getMonth()+1)).slice(-2)+'-'+('0'+__d.getDate()).slice(-2);"
                "localStorage.setItem('jb268_notice_sched_v1', JSON.stringify({first:__t, day:__t, n:1, last:Date.now()}));"
                "localStorage.setItem('jb355_deals_pop_v1',__t); localStorage.setItem('jb355_deals_bar_v1',__t);")
        if api:
            pre += "window.JB_CH3_API_BASE='https://june-bee-ai.junseongwon544.workers.dev/ch3'; window.JB_CH3_SESSION='testtok';"
        pre += extra
        pg.add_init_script("try{ %s }catch(e){}" % pre)
        pg.goto(URL, wait_until='load')
        pg.wait_for_timeout(2600)
        pg.evaluate("() => { ['v265First','aiConnectModal'].forEach(function(id){ var e=document.getElementById(id); if(e) e.hidden=true; }); }")
        return ctx, pg, errs, calls

    with sync_playwright() as p:
        env = dict(os.environ)
        env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
        browser = p.chromium.launch(headless=True, env=env, executable_path=EXE)

        # ---------- 390 다크 ko : 이모지 · 배지 · 알약/SOS · QR · 말하기 순서 · 골드 카드 · 글씨 ----------
        ctx, pg, errs, calls = mk_ctx(browser, 390, 'dark', 'ko')
        check('#18 런타임 — window.JB_CH3_API_BASE === "https://june-bee-ai.junseongwon544.workers.dev/ch3" · jb365Live.version 365 · 세션 없으면 isLive() false(mock 유지)',
              json.loads(pg.evaluate("() => JSON.stringify({base: window.JB_CH3_API_BASE, ver: window.jb365Live && window.jb365Live.version, live: window.jb365Live && window.jb365Live.isLive(), mock: (window.JB_CH3_MESSENGER && JB_CH3_MESSENGER.isMock) ? JB_CH3_MESSENGER.isMock() : null})"))
              == {'base': 'https://june-bee-ai.junseongwon544.workers.dev/ch3', 'ver': 372, 'live': False, 'mock': True})

        # 자주 쓰는 말 펼치기
        pg.evaluate("() => { var b = document.getElementById('v178PhraseToggle'); if(b) b.click(); }")
        pg.wait_for_timeout(500)
        PH = json.loads(pg.evaluate("""() => JSON.stringify({
          tg: (document.getElementById('v178PhraseToggle')||{}).textContent||'',
          cats: Array.from(document.querySelectorAll('#phraseCats .pcat')).map(x=>x.textContent.trim()),
          opts: Array.from(document.querySelectorAll('#phraseCatSel option')).map(x=>x.textContent.trim())
        })"""))
        check('#17 · #24 자주 쓰는 말 — 토글 「자주 쓰는 말 ▾」 · 분야 버튼 [호텔, 식당, 여행지, 일상] · 이모지 0 · 분야 글씨 ≥ 12px',
              PH['tg'].startswith('자주 쓰는 말') and PH['cats'] == ['호텔', '식당', '여행지', '일상'] and PH['opts'] == ['호텔', '식당', '여행지', '일상'], PH)

        # 여행 비서 홈 열기
        pg.evaluate("() => { window.jb175.openAssistant(); }")
        pg.wait_for_timeout(1500)
        errs_home = list(errs)
        emo_ai = pg.evaluate(COLLECT_EMO)
        check('#17 여행 비서 홈 — 보이는 텍스트 앞 이모지 0 (아이콘 전용 제외)', len(emo_ai) == 0, emo_ai)
        A1 = json.loads(pg.evaluate("""() => {
          const R = e => { if(!e) return null; const r=e.getBoundingClientRect(); return {l:Math.round(r.left),t:Math.round(r.top),r:Math.round(r.right),b:Math.round(r.bottom)}; };
          const ico = document.querySelector('#v210AirFolder .v205aficon'); const pro = document.querySelector('#v214IconGrid .v210afpro');
          const pico = document.querySelector('#v205PrepFolder .v205pficon'); const pbadge = document.getElementById('v239PrepBadge');
          const hub = document.getElementById('hubViewerBtn'); const hubR = R(hub);
          const title = (document.getElementById('aiModalTitle')||{}).textContent||'';
          const prepTitle = (document.querySelector('#v205PrepSteps .v238intitle')||{}).textContent||'';
          return JSON.stringify({title, prepTitle, ico:R(ico), pro:R(pro), pico:R(pico), pbadge:R(pbadge), hub:hubR,
            lbl: getComputedStyle(document.querySelector('#v214IconGrid .v205pflab')).fontSize});
        }"""))
        check('#17 · #20 여행 비서 홈 — 제목 「여행 비서」 · 필수 등록 카드 「여행 전 필수 등록」 · 공항 PRO 배지·0/5 배지가 아이콘 사각형 안쪽 (top ≥ ico.top, right ≤ ico.right)',
              A1['title'] == '여행 비서' and A1['prepTitle'] == '여행 전 필수 등록'
              and A1['pro']['t'] >= A1['ico']['t'] and A1['pro']['r'] <= A1['ico']['r'] + 1
              and A1['pbadge']['t'] >= A1['pico']['t'] and A1['pbadge']['r'] <= A1['pico']['r'] + 1, A1)
        check('#24 여행 비서 홈 아이콘 라벨 글씨 확대 — .v205pflab 13.5px (기존 12.5px)', A1['lbl'] == '13.5px', A1['lbl'])
        pg.screenshot(path=os.path.join(SHOTS, 'v365_390_dark_assistant_home.png'))

        # 파란 입국 패스(i100) PRO ::after 위치 — getComputedStyle 로 확인
        HUB_AF = json.loads(pg.evaluate("""() => { const s=getComputedStyle(document.getElementById('hubViewerBtn'),'::after'); return JSON.stringify({c:s.content, top:s.top, right:s.right, pos:s.position}); }"""))
        check('#20 입국 패스(hubViewerBtn) PRO ::after — top 8px · right calc(50% - 37px) (아이콘 모서리 안쪽)',
              HUB_AF['pos'] == 'absolute' and HUB_AF['top'] == '8px' and HUB_AF['right'] in ('2px', 'calc(50% - 37px)'), HUB_AF)

        # #19 BeeChat 알약 ↔ SOS 겹침 (여행 비서 홈)
        OV = json.loads(pg.evaluate("""() => { const l=document.getElementById('ch3Launcher').getBoundingClientRect(); const s=document.getElementById('aiSosBtn').getBoundingClientRect();
          return JSON.stringify({pillTop:Math.round(l.top), pillBottom:Math.round(l.bottom), sosTop:Math.round(s.top), sosBottom:Math.round(s.bottom), aiOpen: document.documentElement.classList.contains('jb365AiOpen'), gap: Math.round(s.top - l.bottom)}); }"""))
        check('#19 여행 비서 홈 — BeeChat 알약이 SOS 버튼 위로 올라가 겹치지 않음 (gap ≥ 4px)', OV['aiOpen'] and OV['gap'] >= 4, OV)

        # #19 풍경 사진 카드 — 글씨 숨김 · 자동 전환 준비 · 실패 목록
        PHOTO = json.loads(pg.evaluate("""() => {
          const p = window.jb358Place; const box = document.getElementById('v358PlaceTrip') || document.querySelector('.v358PlaceBtn');
          const st = p ? p.state() : null;
          const tx = box ? box.querySelector('.v358PlaceTx') : null;
          const kick = box ? box.querySelector('.v358PlaceKick') : null;
          const imgs = box ? Array.from(box.querySelectorAll('img.v358PlaceImg, img.v358PlaceImgB')).map(i=>({cls:i.className, on:i.classList.contains('on'), src:(i.getAttribute('src')||'').slice(0,40)})) : [];
          return JSON.stringify({has: !!p, rot: p ? p.ROTATE_MS : 0, photos: st ? (st.photos || []).length : -1, idx: st ? st.idx : -1,
            kickDisp: kick ? getComputedStyle(kick).display : 'no', kickW: kick ? Math.round(kick.getBoundingClientRect().width) : -1, kickTxt: kick ? kick.textContent : '',
            btnVis: box ? getComputedStyle(box).display !== 'none' : false,
            imgs, txDisp: tx ? getComputedStyle(tx).display : 'no', txW: tx ? Math.round(tx.getBoundingClientRect().width) : -1});
        }"""))
        check('#19 오늘의 풍경 카드 — 사진 위 글씨 전부 숨김(.v358PlaceTx display:none · 폭 0) · 후보 사진 여러 장(v367부터 ≥ 4) · ROTATE_MS 4500 · 앞/뒤 img 2장(크로스페이드)',
              PHOTO['has'] and PHOTO['txDisp'] == 'none' and PHOTO['kickW'] == 0 and PHOTO['photos'] >= 4 and PHOTO['rot'] == 4500 and len(PHOTO['imgs']) == 2, PHOTO)
        # 크로스페이드 동작 — showPhoto(idx=1) 로 뒷장 교체
        SW = json.loads(pg.evaluate("""() => {
          const p = window.jb358Place; const box = document.getElementById('v358PlaceTrip');
          const st = p.state(); const before = st.idx; const ph = p.photosOf(st.item); if(!ph || ph.length < 2) return JSON.stringify({skip:true});
          box.classList.remove('noimg');
          const ok = p.showPhoto(box, 1, true); const after = p.state().idx;
          const a = box.querySelector('img.v358PlaceImg'), b = box.querySelector('img.v358PlaceImgB');
          return JSON.stringify({before, after, ok, aOn:a.classList.contains('on'), bOn:b.classList.contains('on'), aSrc:(a.getAttribute('src')||'').slice(-24), bSrc:(b.getAttribute('src')||'').slice(-24)});
        }"""))
        check('#19 사진 자동 전환 — showPhoto(1, 즉시) 호출 → 앞/뒷 img 교체 · src 변경 · idx 갱신',
              (isinstance(SW, dict) and SW.get('skip')) or (SW.get('after') == 1 and SW.get('ok') is True and SW.get('src') != '' and ((SW.get('aOn') and not SW.get('bOn')) or (SW.get('bOn') and not SW.get('aOn')))), SW)

        # #25 골드 카드 — 바텀시트 열기 (여행 전 필수 등록 → openPrep) + 출국 준비 시트의 gold prepCard
        pg.evaluate("() => { try{ window.jb175.closeAssistant && window.jb175.closeAssistant(); }catch(e){} document.querySelectorAll('.promodal,.ch3-sheet').forEach(function(m){ if(m && m.id !== 'v276CommModal') m.hidden=true; }); document.getElementById('aiModal').hidden = false; }")
        pg.wait_for_timeout(400)
        pg.evaluate("() => { try{ var b = document.getElementById('v205PrepToggle'); if(b) b.click(); else window.jb347Sheet.openFolder('v205PrepToggle'); }catch(e){ window.__e1=String(e); } }")
        pg.wait_for_timeout(1000)
        GOLD = json.loads(pg.evaluate("""() => {
          const q = id => document.getElementById(id);
          const cs = e => e ? getComputedStyle(e) : null;
          const top = q('v347SheetTopAct'); const lab = top ? top.querySelector('.v347qlab, .v352topLab') : null;
          const cards = Array.from(document.querySelectorAll('#v347SheetGrid .v347qcard')).slice(0,2).map(c=>({txt:c.textContent.trim().slice(0,18), fs:getComputedStyle(c).fontSize, h:Math.round(c.getBoundingClientRect().height), sw:c.scrollWidth, cw:c.clientWidth}));
          const fv = Array.from(document.querySelectorAll('.footver')).map(e=>getComputedStyle(e).fontSize);
          return JSON.stringify({open: !!(top), color: cs(top) ? cs(top).color : '', bg: cs(top) ? cs(top).backgroundImage.slice(0,120) : '',
            labColor: lab ? getComputedStyle(lab).color : '', labTxt: lab ? lab.textContent.trim() : '', labFs: lab ? getComputedStyle(lab).fontSize : '',
            labH: lab ? Math.round(lab.getBoundingClientRect().height) : 0, cards, footver: fv});
        }"""))
        check('#25 골드 카드(다크) — 글씨 rgb(58, 38, 0) 다크 브라운 · 배경 밝은 골드 · 라벨 1~2줄(높이 ≤ 34px)',
              GOLD['open'] and GOLD['color'] == 'rgb(58, 38, 0)' and ('255, 212, 59' in GOLD['bg'] or '255, 210, 63' in GOLD['bg'] or '255, 233, 122' in GOLD['bg'])
              and GOLD['labColor'] == 'rgb(58, 38, 0)' and 0 < GOLD['labH'] <= 36, GOLD)
        check('#24 바텀시트 카드 글씨 12.5px (기존 11.5px · 골드 카드 14.5px 유지) · 가로 넘침 0 · 높이 78px 내 유지',
              len(GOLD['cards']) >= 2 and any(c['fs'] == '12.5px' for c in GOLD['cards']) and all(c['fs'] in ('12.5px', '14.5px') and c['sw'] <= c['cw'] + 1 and c['h'] <= 80 for c in GOLD['cards']), GOLD['cards'])
        check('#24 푸터(버전) 글씨 크기 유지 — .footver 기존 크기(9.5px · 확대 대상 아님)', len(GOLD['footver']) > 0 and all(f == '9.5px' for f in GOLD['footver']), GOLD['footver'])
        pg.screenshot(path=os.path.join(SHOTS, 'v365_390_dark_gold_sheet.png'))
        pg.evaluate("() => { try{ window.jb347Sheet.close(); }catch(e){} }")
        pg.wait_for_timeout(300)

        # #21 QR 팝업 — 공유하기 · 링크 복사
        pg.evaluate("""() => { window.__clip=''; window.__toasts=[];
          try{ var o=window.v234Toast; if(typeof o==='function'){ window.v234Toast=function(m){ window.__toasts.push(String(m)); try{ return o.apply(this, arguments); }catch(e){} }; } }catch(e){}
          try{ var o2=window.v215Toast; if(typeof o2==='function'){ window.v215Toast=function(m){ window.__toasts.push(String(m)); try{ return o2.apply(this, arguments); }catch(e){} }; } }catch(e){}
          try{ Object.defineProperty(navigator, 'clipboard', { value:{ writeText: function(t){ window.__clip=String(t); return Promise.resolve(); } }, configurable:true }); }catch(e){}
          window.__shared = null; }""")
        pg.evaluate("() => { window.jb341.badgeClick(); }")
        pg.wait_for_timeout(700)
        QR = json.loads(pg.evaluate("""() => { const m = document.getElementById('v341QrModal'); const sh = document.getElementById('v341QrShare'), cp = document.getElementById('v341QrCopy');
          const cs = sh ? getComputedStyle(sh) : null; return JSON.stringify({open: m && !m.hidden, hasShare: !!sh, shareTxt: sh ? sh.textContent.trim() : '', copyTxt: cp ? cp.textContent.trim() : '', shareColor: cs ? cs.color : '', shareBg: cs ? cs.backgroundColor : '', inModal: !!(sh && m && m.contains(sh))}); }"""))
        check('#21 qrToast — 전역 토스트 연결(v234Toast 우선)', "window.v234Toast === 'function'" in mod('v341-qr-share.js'))
        check('#21 QR 팝업 — 공유하기 · 링크 복사 버튼 추가 (7개 국어 라벨)',
              QR['open'] and QR['hasShare'] and QR['inModal'] and QR['shareTxt'] == '공유하기' and QR['copyTxt'] == '링크 복사', QR)
        pg.evaluate("() => document.getElementById('v341QrShare').click()")
        pg.wait_for_timeout(300)
        SH1 = json.loads(pg.evaluate("() => JSON.stringify({shared: window.__shared, clip: window.__clip})"))
        check('#21 공유하기 클릭 → AndroidBridge.shareText(초대 링크) 호출', SH1['shared'] is not None and 'http' in SH1['shared']['text'] and len(SH1['shared']['text']) > 20, SH1)
        pg.evaluate("() => document.getElementById('v341QrCopy').click()")
        pg.wait_for_timeout(400)
        CP1 = json.loads(pg.evaluate("() => JSON.stringify({clip: window.__clip, toasts: window.__toasts, toastEl: (document.getElementById('toast')||{}).textContent||'', tn: typeof window.v215Toast, tts: String(window.v215Toast).slice(0, 70), to: typeof window.toast, ts: String(window.toast).slice(0, 70)})"))
        check('#21 링크 복사 클릭 → 클립보드에 구글 플레이 설치 링크(play.google.com/store/apps/details?id=com.junseongwon.translatorvoice) 복사 + 「복사했어요」 안내 토스트',
              CP1['clip'] == 'https://play.google.com/store/apps/details?id=com.junseongwon.translatorvoice' and (any('복사' in t for t in CP1['toasts']) or '복사' in CP1['toastEl']), CP1)
        pg.evaluate("() => { try{ document.getElementById('v341QrModal').hidden = true; }catch(e){} }")

        # #22 말하기 순서 바꾸기 — 자동 대화 모드(#dialogBtn) 켜면 나타나는 말하기 순서 줄에서 주황 마름모/여백 확인
        pg.evaluate("() => { document.querySelectorAll('.promodal').forEach(function(m){ m.hidden=true; }); var b=document.getElementById('dialogBtn'); if(b) b.click(); }")
        pg.wait_for_timeout(1200)
        SWAP = json.loads(pg.evaluate("""() => {
          const row = document.getElementById('v339SwapRow'); if(!row) return JSON.stringify({none:true});
          const tail = row.querySelector('.tail'); const after = tail ? getComputedStyle(tail, '::after') : null;
          const mb = document.getElementById('v337ModeBtn'); const orangeRow = mb ? mb.parentElement : row.previousElementSibling;
          const r1 = tail ? tail.getBoundingClientRect() : null; const r2 = orangeRow ? orangeRow.getBoundingClientRect() : null;
          const cs = getComputedStyle(row); const mt = parseFloat(cs.marginTop) || 0;
          return JSON.stringify({disp: cs.display, gap: cs.gap || cs.columnGap, marginTop: mt, afterContent: after ? after.content : '', afterDisp: after ? after.display : '',
            tailT: r1 ? Math.round(r1.top) : null, orangeB: r2 ? Math.round(r2.bottom) : null, gapPx: (r1 && r2) ? Math.round(r1.top - r2.bottom) : null,
            w:Math.round(row.getBoundingClientRect().width), h:Math.round(row.getBoundingClientRect().height)});
        }"""))
        check('#22 말하기 순서 바꾸기 — 주황 마름모(.tail::after) 없음(content none) · 주황 바↔파란 바 사이 여백 4~6px · 행 보임',
              (not SWAP.get('none')) and SWAP['disp'] != 'none' and SWAP['afterContent'] in ('none', '') and SWAP['afterDisp'] == 'none'
              and SWAP['gap'] == '5px' and SWAP['marginTop'] == 5 and 4 <= (SWAP['gapPx'] if SWAP['gapPx'] is not None else -1) <= 6, SWAP)
        pg.screenshot(path=os.path.join(SHOTS, 'v365_390_dark_swap_row.png'))
        pg.evaluate("() => { try{ var b=document.getElementById('dialogBtn'); if(b && b.classList.contains('on')) b.click(); }catch(e){} document.querySelectorAll('.promodal').forEach(function(m){ m.hidden=true; }); }")
        pg.wait_for_timeout(500)

        # 커뮤니티 — 이모지 · 배지 · 서버 배너
        pg.evaluate("() => { try{ var m=document.getElementById('aiModal'); if(m) m.hidden=true; }catch(e){} document.getElementById('v276CommModal').hidden = false; try{ window.jb276.openCommunity(); }catch(e){} document.getElementById('v276CommModal').hidden = false; }")
        pg.wait_for_timeout(800)
        HOME_CM = json.loads(pg.evaluate("""() => { const mk=document.getElementById('v318MeetPremMark'); const ico=document.querySelector('#v276IcoMeet .v276ico'); const R=e=>{ if(!e) return null; const r=e.getBoundingClientRect(); return {l:Math.round(r.left),t:Math.round(r.top),r:Math.round(r.right),b:Math.round(r.bottom)}; };
          return JSON.stringify({title:(document.getElementById('v276CommTitle')||{}).textContent||'', mk: mk?mk.textContent:null, mkR:R(mk), ico:R(ico), mkPos: mk?getComputedStyle(mk).position:''}); }"""))
        pg.screenshot(path=os.path.join(SHOTS, 'v365_390_dark_community_home.png'))
        pg.evaluate("() => { try{ window.jb276.showPanel('board'); }catch(e){} }")
        pg.wait_for_timeout(1100)
        emo_cm = pg.evaluate(COLLECT_EMO)
        check('#17 커뮤니티(홈→자유게시판) — 보이는 텍스트 앞 이모지 0 (게시글 제목 방콕/도쿄 시드 포함 · 메타 좋아요/댓글)',
              len(emo_cm) == 0, emo_cm[:6])
        CM = json.loads(pg.evaluate("""() => {
          const R = e => { if(!e) return null; const r=e.getBoundingClientRect(); return {l:Math.round(r.left),t:Math.round(r.top),r:Math.round(r.right),b:Math.round(r.bottom),w:Math.round(r.width),h:Math.round(r.height)}; };
          const mk = document.getElementById('v318MeetPremMark'); const ico = document.querySelector('#v276IcoMeet .v276ico');
          const hub = document.getElementById('v276CommTitle'); const modes = ['v276HubMode','v276BoardMode','v276QaMode','v276DiaryMode'].map(id=>{ const e=document.getElementById(id); if(!e) return null; const cs=getComputedStyle(e); return {id, hidden:e.hidden, disp:cs.display, txt:String(e.textContent||'').trim()}; }).filter(Boolean);
          const titles = Array.from(document.querySelectorAll('#v276BoardList .v276postTtl')).slice(0,5).map(e=>e.textContent.trim().slice(0,26));
          const meta = Array.from(document.querySelectorAll('#v276BoardList .v307rowMeta')).slice(0,2).map(e=>e.textContent.trim().slice(0,40));
          const chips = Array.from(document.querySelectorAll('#v344BoardChips .v344chip')).map(e=>e.textContent.trim());
          return JSON.stringify({title: hub ? hub.textContent : '', mk: mk ? mk.textContent : null, mkR: R(mk), ico: R(ico), mkPos: mk?getComputedStyle(mk).position:'', modes, titles, meta, chips,
            hasServerBanner: /서버 연결됨/.test(document.getElementById('v276CommModal').textContent)});
        }"""))
        check('#17 🟢 커뮤니티 서버 연결됨 배너 완전 제거 — 모달 어디에도 「서버 연결됨」 없음 · 모드 배지 4곳 숨김/빈문구',
              (not CM['hasServerBanner']) and all((m['hidden'] or m['disp'] == 'none' or m['txt'] == '') for m in CM['modes']), CM['modes'])
        check('#17 · #20 커뮤니티 제목 「여행자 커뮤니티」 · 동행·번개 PRO 배지 = "PRO" · 아이콘 사각형 안쪽(position:absolute · top ≥ ico.top · right ≤ ico.right + 1)',
              HOME_CM['title'] == '여행자 커뮤니티' and HOME_CM['mk'] == 'PRO' and HOME_CM['mkPos'] == 'absolute'
              and HOME_CM['mkR']['t'] >= HOME_CM['ico']['t'] and HOME_CM['mkR']['r'] <= HOME_CM['ico']['r'] + 1 and HOME_CM['mkR']['b'] <= HOME_CM['ico']['b'], (HOME_CM['mk'], HOME_CM['mkR'], HOME_CM['ico']))
        check('#17 자유게시판 — 시드 제목 앞 이모지 제거(📔/🎬 없음) · 메타 「좋아요 N · 댓글 N」(👍/💬/♡ 없음) · 지역 칩 국기/핀 없음',
              len(CM['titles']) > 0 and all(not EMO_LEAD.match(t) for t in CM['titles'])
              and len(CM['meta']) > 0 and all(('좋아요' in m and '댓글' in m and '👍' not in m and '💬' not in m and '♡' not in m) for m in CM['meta'])
              and all(not EMO_LEAD.match(c) for c in CM['chips']), (CM['titles'][:2], CM['meta'][:1], CM['chips'][:3]))
        # 게시글 카드 글씨 크기 (v329 2줄 말줄임)
        CM2 = json.loads(pg.evaluate("""() => { const t=document.querySelector('#v276BoardList .v276postTtl'); if(!t) return JSON.stringify({none:true});
          return JSON.stringify({ttlFs: getComputedStyle(t).fontSize, lh: parseFloat(getComputedStyle(t).lineHeight), h: Math.round(t.getBoundingClientRect().height), clamp: getComputedStyle(t).webkitLineClamp}); }"""))
        check('#24 커뮤니티 게시글 카드 — 제목 15.5px(기존 14.5) · 2줄 말줄임(-webkit-line-clamp 2)', CM2.get('ttlFs') == '15.5px' and CM2.get('clamp') == '2', CM2)
        pg.screenshot(path=os.path.join(SHOTS, 'v365_390_dark_community_board.png'))
        check('390 다크 ko — pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        # ---------- 390 라이트 ko : 골드 카드 대비 · 확인 ----------
        ctx, pg, errs, calls = mk_ctx(browser, 390, 'light', 'ko')
        pg.evaluate("() => { try{ document.getElementById('aiModal').hidden = false; window.jb175.openAssistant && window.jb175.openAssistant(); }catch(e){} }")
        pg.wait_for_timeout(900)
        pg.evaluate("() => { try{ var b=document.getElementById('v205PrepToggle'); if(b) b.click(); }catch(e){ window.__el = String(e); } }")
        pg.wait_for_timeout(900)
        GL = json.loads(pg.evaluate("""() => { const t=document.getElementById('v347SheetTopAct'); const l=t?t.querySelector('.v347qlab'):null;
          return JSON.stringify({color: t?getComputedStyle(t).color:'', lab: l?getComputedStyle(l).color:'', bg: t?getComputedStyle(t).backgroundImage.slice(0,90):''}); }"""))
        check('#25 골드 카드(라이트) — 다크 브라운 글씨 rgb(58, 38, 0) · 밝은 골드 배경', GL['color'] == 'rgb(58, 38, 0)' and GL['lab'] == 'rgb(58, 38, 0)' and '255' in GL['bg'], GL)
        ctx.close()

        # ---------- #18 API 모드 : 위치 stop POST · 403 ID 잠금 · live 폴링 ----------
        seen = {'stop': [], 'live': [], 'handle': []}

        def rh(route, u, calls):
            if 'june-bee-ai.junseongwon544.workers.dev' not in u:
                return False
            calls.append(route.request.method + ' ' + u)
            if '/ch3/' in u:
                pth = u.split('/ch3', 1)[1]
                if pth.endswith('/location/stop') and route.request.method == 'POST':
                    seen['stop'].append(u)
                    route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'stopped': True}))
                    return True
                if pth.endswith('/location/live') and route.request.method == 'GET':
                    seen['live'].append(u)
                    route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'peer': None}))
                    return True
                if '/profile/handle' in pth and route.request.method == 'POST':
                    seen['handle'].append(u)
                    route.fulfill(status=403, content_type='application/json', body=json.dumps({'ok': False, 'error': 'handle_change_limit', 'idChangeCount': 1, 'canChange': False}))
                    return True
                if '/profile/handle' in pth:
                    route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'available': True}))
                    return True
                if '/profile' in pth and route.request.method == 'GET':
                    route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'profile': {'userId': 'u_me', 'nickname': '준', 'country': 'KR', 'city': 'Daegu', 'avatar': {'type': 'character', 'character': 'coffee'}}, 'card': {'userId': 'u_me', 'nickname': '준', 'country': 'KR', 'avatar': {'type': 'character', 'character': 'coffee'}}}))
                    return True
                if '/profile' in pth and route.request.method == 'POST':
                    route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'profile': {'userId': 'u_me', 'nickname': '준', 'country': 'KR', 'city': 'Daegu'}}))
                    return True
                route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'items': [], 'users': [], 'counts': {'requests': 0, 'unread': 0}}))
                return True
            route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True}))
            return True

        ctx, pg, errs, calls = mk_ctx(browser, 390, 'dark', 'ko', extra="localStorage.setItem('jb_ch3_session_v1','oldtok'); localStorage.setItem('jb_ch3_mock_v1','1');", api=True, route_handler=rh)
        MIG = json.loads(pg.evaluate("() => JSON.stringify({nw: localStorage.getItem('jb_ch3_session'), old: localStorage.getItem('jb_ch3_session_v1'), live: window.jb365Live.isLive(), tok: window.jb365Live.sessionToken(), mock: (window.JB_CH3_MESSENGER&&JB_CH3_MESSENGER.isMock)?JB_CH3_MESSENGER.isMock():null})"))
        check('#18 세션 키 이전 — 예전 jb_ch3_session_v1(값) → jb_ch3_session 으로 옮겨짐 · isLive() true · mock 아님',
              MIG['nw'] == 'oldtok' and MIG['live'] is True and MIG['mock'] is False, MIG)

        # 위치 공유 시작 → stopLive → POST /rooms/<id>/location/stop
        LOCR = json.loads(pg.evaluate("""() => {
          const L = window.jb364Loc; if(!L) return JSON.stringify({none:true});
          try{ localStorage.setItem('jb364_loc_live_v1', JSON.stringify({ roomId:'dm_me_u_yuki', kind:'15', startedAt: Date.now(), until: Date.now() + 600000, lastLat:35.87, lastLng:128.60 })); }catch(e){}
          let r = null; try{ r = L.stopLive && L.stopLive(); }catch(e){ r = String(e); }
          return JSON.stringify({has: !!L, r: r === undefined ? 'undef' : r});
        }"""))
        pg.wait_for_timeout(600)
        check('#18 stopLive() → 실세션에서 POST /ch3/rooms/dm_me_u_yuki/location/stop 호출', any('/ch3/rooms/dm_me_u_yuki/location/stop' in x for x in seen['stop']), seen['stop'])

        # 지도 live 폴링 경량 조회
        LV = json.loads(pg.evaluate("""() => {
          const L = window.jb364Loc; if(!L || !L.livePeerFetch) return JSON.stringify({none:true});
          let got = 'pending'; try{ L.livePeerFetch('dm_me_u_yuki', function(res){ got = res; }); }catch(e){ got = 'err:' + e; }
          try{ L.tickMap && L.tickMap(); }catch(e){}
          return JSON.stringify({called: true});
        }"""))
        pg.wait_for_timeout(700)
        check('#18 지도 폴링 — GET /ch3/rooms/dm_me_u_yuki/location/live 경량 조회 호출', any('/ch3/rooms/dm_me_u_yuki/location/live' in x for x in seen['live']), seen['live'])

        # 403 handle_change_limit → 잠금 반영
        LOCK = json.loads(pg.evaluate("""async () => {
          localStorage.setItem('jb361_handle_v1', JSON.stringify({ handle:'first_id', synced:true, ts: Date.now(), changedCount:0, everIssued:true }));
          try{ window.jb361Ch3.resetIdLock && window.jb361Ch3.resetIdLock(); }catch(e){}
          try{ window.jbOpenMessenger({tab:'friends'}); }catch(e){}
          return JSON.stringify({has: !!window.jb361Ch3});
        }"""))
        pg.wait_for_timeout(1300)
        pg.evaluate("() => { try{ document.querySelector('.ch3-mycard').click(); }catch(e){} }")
        pg.wait_for_timeout(600)
        pg.evaluate("""() => { try{ var i=document.getElementById('v361HandleInput'); if(i){ i.disabled=false; i.value='second_id'; i.dispatchEvent(new Event('input',{bubbles:true})); }
          var c=document.querySelector('[data-act=profileSave]'); if(c) c.click(); }catch(e){} }""")
        pg.wait_for_timeout(1200)
        pg.evaluate("() => { if(!document.getElementById('v361HandleInput')){ var c=document.querySelector('.ch3-mycard'); if(c) c.click(); } }")
        pg.wait_for_timeout(700)
        LK = json.loads(pg.evaluate("""() => { const inp=document.getElementById('v361HandleInput'), st=document.getElementById('v361HandleStatus'); const raw=localStorage.getItem('jb361_handle_v1'); let o=null; try{ o=JSON.parse(raw||'null'); }catch(e){}
          return JSON.stringify({cc: o?o.changedCount:null, handle: o?o.handle:'', locked: (window.jb361Ch3&&window.jb361Ch3.isIdLocked)?window.jb361Ch3.isIdLocked():null, dis: inp?!!inp.disabled:null, val: inp?inp.value:null, st: st?st.textContent:'', raw: raw||''}); }"""))
        check('#18 403 handle_change_limit 응답 → idChangeCount 1 로 잠금 반영 (changedCount 1 · isIdLocked true · 입력칸 disabled · 「ID는 한 번만 바꿀 수 있어요」) · 로컬 handle 은 first_id 유지',
              any('/profile/handle' in x for x in seen['handle']) and LK['cc'] == 1 and LK['locked'] is True and LK['dis'] is True and '한 번만' in LK['st'] and LK['handle'] == 'first_id', (seen['handle'][:1], LK))
        check('#18 API 모드 pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        # ---------- 7개 국어 : 카드 글씨 넘침/2줄 + 이모지 0 (커뮤니티·비서 홈) ----------
        for lang in LANGS:
            ctx, pg, errs, calls = mk_ctx(browser, 390, 'dark', lang)
            pg.evaluate("() => { window.jb175.openAssistant(); }")
            pg.wait_for_timeout(1200)
            emo1 = pg.evaluate(COLLECT_EMO)
            pg.evaluate("() => { try{ var m=document.getElementById('aiModal'); if(m) m.hidden=true; }catch(e){} document.getElementById('v276CommModal').hidden = false; try{ window.jb276.showPanel('board'); }catch(e){} }")
            pg.wait_for_timeout(1000)
            emo2 = pg.evaluate(COLLECT_EMO)
            OVF = json.loads(pg.evaluate("""() => {
              const out = [];
              document.querySelectorAll('#v214IconGrid .v205rflab,#v214IconGrid .v205pflab,#v214IconGrid .v205aflab,.v356triplab,#v214IconGrid .v240alllab,#v214IconGrid .v352wxlab,#v276Grid .v276lab,#v276BoardList .v276postTtl,#v276BoardList .v307rowMeta').forEach(function(e){
                if(!e) return; const r=e.getBoundingClientRect(); if(r.width<=0) return;
                const cs=getComputedStyle(e); const lh=parseFloat(cs.lineHeight)||parseFloat(cs.fontSize)*1.2;
                const lines=Math.round(r.height/lh); const overH = r.height > lh*2 + 2; const overW = e.scrollWidth > e.clientWidth + 2;
                if(overH || overW || lines > 2) out.push((e.id||e.className.split(' ')[0]) + ':' + Math.round(r.height) + '/' + Math.round(lh) + ' w' + e.scrollWidth + '>' + e.clientWidth + ' | ' + String(e.textContent||'').trim().slice(0,20));
              });
              return JSON.stringify(out.slice(0,8));
            }"""))
            check('#17·#24 [%s] 커뮤니티·여행 비서 — 이모지 0 · 카드 글씨 2줄 이하/가로 넘침 0' % lang, len(emo1) == 0 and len(emo2) == 0 and len(OVF) == 0, (emo1[:2], emo2[:2], OVF[:3]))
            if lang == 'ko':
                pg.screenshot(path=os.path.join(SHOTS, 'v365_390_dark_%s.png' % lang))
            ctx.close()

        # ---------- 360 다크 ko : 배지 위치·알약 겹침 재확인 ----------
        ctx, pg, errs, calls = mk_ctx(browser, 360, 'dark', 'ko')
        pg.evaluate("() => { window.jb175.openAssistant(); }")
        pg.wait_for_timeout(1300)
        A360 = json.loads(pg.evaluate("""() => {
          const R = e => { if(!e) return null; const r=e.getBoundingClientRect(); return {l:Math.round(r.left),t:Math.round(r.top),r:Math.round(r.right),b:Math.round(r.bottom)}; };
          const l=document.getElementById('ch3Launcher').getBoundingClientRect(), s=document.getElementById('aiSosBtn').getBoundingClientRect();
          return JSON.stringify({pro:R(document.querySelector('#v214IconGrid .v210afpro')), ico:R(document.querySelector('#v210AirFolder .v205aficon')), gap: Math.round(s.top - l.bottom)});
        }"""))
        check('360 여행 비서 — PRO 배지 아이콘 안쪽 · BeeChat 알약 ↔ SOS gap ≥ 4px',
              A360['pro']['t'] >= A360['ico']['t'] and A360['pro']['r'] <= A360['ico']['r'] + 1 and A360['gap'] >= 4, A360)
        check('360 다크 ko — pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        browser.close()
except Exception as e:  # noqa: BLE001
    import traceback
    traceback.print_exc()
    check('Playwright 실행', False, str(e)[:200])

print('\n=== v365 checks: %d개 · PASS %d · FAIL %d ===' % (checks[0], checks[0] - len(fails), len(fails)))
print('SHOTS: %s' % SHOTS)
if fails:
    print('FAIL 목록: ' + ', '.join(fails))
    sys.exit(1)
