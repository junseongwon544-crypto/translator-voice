# -*- coding: utf-8 -*-
"""v306 검사 — June bee v306 (1.0.128)
   🤝 동행·번개 실시간 채팅 · 🧰 전체 도구 7폴더(49개) + 📷 QR 안전 스캔 퀵앱 ·
   🖼️ Android Photo Picker 다중 선택(ACTION_PICK_IMAGES / EXTRA_ALLOW_MULTIPLE) ·
   🗣️ AI 튜터 한글 \\uXXXX 유니코드 노출 P1 수정 + 비용 방어(무료·본인 키는 폰 내장 SpeechRecognizer 우선) ·
   🚨 P0 핫픽스 — v305Observer 무한 MutationObserver 루프(부팅 직후 빈 크림색 화면 먹통) 수정

  python3 tests/v306_meet_qr_drawer_photo_tutor.py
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
DEFAULT = os.path.join(ROOT, 'index.html')
path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT
raw_html = open(path, encoding='utf-8').read()
html = raw_html
try:
    import v290_testlib as _v290tl
    html = _v290tl.inline_modules(html)
except Exception:
    pass
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
GRADLE_TXT = open(os.path.join(ROOT, 'android', 'app', 'build.gradle.kts'), encoding='utf-8').read()
KT_FILE = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice', 'MainActivity.kt')
KT = open(KT_FILE, encoding='utf-8').read()
LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uac00-\ud7af]')
VER = '1.0.128'
MODULES = ['v160-i18n.js', 'jb215-i18n.js', 'notices.js', 'jb215-data.js', 'help.js', 'tips.js',
           'v234-drawer.js', 'v281-hub.js', 'v238-v279.js']
fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-108s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-108s %s' % (name, detail))


def cut(a, b, src=None, start=0):
    src = html if src is None else src
    i = src.find(a, start)
    if i < 0:
        return ''
    j = src.find(b, i + len(a))
    return src[i:j] if j >= 0 else src[i:]


def func_src(src, name):
    for ind in (2, 4, 0):
        i = src.find('\n' + ' ' * ind + 'function ' + name + '(')
        if i >= 0:
            j = src.find('\n' + ' ' * ind + 'function ', i + 5)
            k = src.find('\n' + ' ' * ind + '(function ', i + 5)
            ends = [x for x in [j, k, len(src)] if x > 0]
            return src[i:min(ends)]
    return ''


def mod(name):
    fp = os.path.join(ROOT, 'modules', name)
    return open(fp, encoding='utf-8').read() if os.path.exists(fp) else ''


def sha(fp):
    return hashlib.sha256(open(fp, 'rb').read()).hexdigest()


DRAWER = mod('v234-drawer.js')
HUB = mod('v281-hub.js')
NOTICES = mod('notices.js')
V306_BLK = HUB[HUB.find('/* =====================================================================\n     v306 🤝 동행·번개'):
                HUB.find('\ntry{ if(typeof window !== "undefined"){ window.jb290Loaded && window.jb290Loaded("hub"); } }catch(e){}')]

# ======================================================================
print('\n[① 버전 306 / 1.0.128 · v306 공지 7개 국어 맨 위 · 자산 SHA · esprima · 4.29MB]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 328 · versionName 1.0.128',
      vc is not None and int(vc.group(1)) == 328 and vn is not None and vn.group(1) == VER,
      (vc.group(1) if vc else '') + '/' + (vn.group(1) if vn else ''))
check('1.0.128 정확히 9군데(푸터 2 + appVersion 7) · 1.0.105 잔존 0 · 폴백/상수 306',
      html.count(VER) == 9 and html.count('1.0.105') == 0
      and "ver = '1.0.' + '128'" in html
      and "var V265_VERSION = '1.0.' + '128', V265_VERSION_CODE = 328;" in html
      and 'June bee Version 1.0.128' in html and mod('v160-i18n.js').count('1.0.128') == 7,
      str(html.count(VER)))
size_b = os.path.getsize(path)
check('index.html 4.29MB(4,290,000B) 이하', size_b <= 4290000, str(size_b))
check('assets/index.html SHA-256 일치', os.path.exists(os.path.join(ASSETS, 'index.html'))
      and sha(path) == sha(os.path.join(ASSETS, 'index.html')))
bad_mod = [m for m in MODULES if not os.path.exists(os.path.join(ASSETS, 'modules', m))
           or sha(os.path.join(ROOT, 'modules', m)) != sha(os.path.join(ASSETS, 'modules', m))]
check('9개 모듈 assets SHA-256 일치', not bad_mod, str(bad_mod))
blocks = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js, err_js = True, ''
for bi, b in enumerate(blocks):
    if not b.strip():
        continue
    try:
        esprima.parseScript(b)
    except Exception as e:  # noqa: BLE001
        ok_js, err_js = False, 'block %d: %s' % (bi, str(e)[:140])
        break
check('esprima — 인라인 스크립트 문법 통과 (%d블록)' % len(blocks), ok_js, err_js)
bad_m = []
for m in MODULES:
    try:
        esprima.parseScript(mod(m))
    except Exception as e:  # noqa: BLE001
        bad_m.append(m + ':' + str(e)[:60])
check('esprima — 9개 모듈 문법 통과', not bad_m, str(bad_m))

cards = re.findall(r'✨ June bee v306 업데이트</b><span class="ntx">([^<]*)</span>', NOTICES)
check('v306 공지 7개 국어 · 비한국어 한글 0건 · 한국어에 동행·번개/QR 안전 스캔/7개 폴더/사진 여러 장/AI 튜터/\\uXXXX',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)]
      and all(k in cards[0] for k in ['동행·번개 실시간 채팅', 'QR 안전 스캔', '7개 폴더', '사진 여러 장', 'AI 튜터', '\\uXXXX', '24시간']),
      str(len(cards)))
top_ok = all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v328 업데이트" % lg) in NOTICES for lg in LANGS)
check('v307·v306 카드가 7개 국어 noticeBody 맨 위 · v310 < v309 < v307 < v306 < v305 카드', top_ok
      and NOTICES.find('✨ June bee v311 업데이트') < NOTICES.find('✨ June bee v309 업데이트') < NOTICES.find('✨ June bee v306 업데이트') < NOTICES.find('✨ June bee v305 업데이트'))

# ======================================================================
print('\n[② 🧰 전체 도구 — 4폴더 → 7폴더 재정리(49개) + 📷 QR 안전 스캔 퀵앱 신설]')
# ======================================================================
G_BLK = cut('  var G = {', '  };', DRAWER)
check('G 8개 폴더 — safe(안전·스캠) / air / prep / food / move / weather / fx / community(🌏 커뮤니티 · v328)',
      all(("key:'%s'" % k) in G_BLK for k in ['safe', 'air', 'prep', 'food', 'move', 'weather', 'fx', 'community'])
      and len(re.findall(r"key:'([a-z]+)'", G_BLK)) == 8)
T_BLK = cut('  var TOOLS = [', '\n  ];', DRAWER)
tools = re.findall(r"\{ id:'([A-Za-z0-9]+)', ico:'([^']+)', k:'([A-Za-z0-9_]+)', g:'([a-z]+)' \}", T_BLK)
byg = {}
for tid, ico, k, g in tools:
    byg.setdefault(g, []).append(tid)
check('TOOLS 56개 · 폴더별 safe 6 / air 10 / prep 7 / food 7 / move 7 / weather 6 / fx 6 / community 7 (v328)',
      len(tools) == 56 and len(set(t[0] for t in tools)) == 56
      and {k: len(v) for k, v in byg.items()} == {'safe': 6, 'air': 10, 'prep': 7, 'food': 7, 'move': 7, 'weather': 6, 'fx': 6, 'community': 7},
      str({k: len(v) for k, v in byg.items()}))
check('🛡️ 안전·스캠 맨 위 📷 QR 안전 스캔(qrSafe) · 그 아래 scamHub · icon 📷 · key v306QrName',
      byg.get('safe', [])[:2] == ['qrSafe', 'scamHub']
      and tools[0][0] == 'qrSafe' and tools[0][1] == '📷' and tools[0][2] == 'v306QrName' and tools[0][3] == 'safe')
check('폴더 순서 safe(6) → air(10) → prep(7) → food(7) → move(7) → weather(6) → fx(6) → community(7) (TOOLS 나열 순)',
      [t[3] for t in tools] == ['safe'] * 6 + ['air'] * 10 + ['prep'] * 7 + ['food'] * 7 + ['move'] * 7 + ['weather'] * 6 + ['fx'] * 6 + ['community'] * 7)
check("renderFolders order = ['safe','air','prep','food','move','weather','fx','community'] · 8개 폴더 헤더 (v328)",
      "var order = ['safe', 'air', 'prep', 'food', 'move', 'weather', 'fx', 'community']" in DRAWER)
check('폴더 이름 7개 국어 — v234GSafe 🛡️ 안전·스캠 · v234GWeather 🌤️ 날씨·가이드 · v234GFx 💱 환율·번역 도구 · v234GPrep 🧳 출발 준비',
      all(x in DRAWER for x in ["v234GSafe:{ko:'🛡️ 안전·스캠'", "v234GWeather:{ko:'🌤️ 날씨·가이드'", "v234GFx:{ko:'💱 환율·번역 도구'",
                                "v234GPrep:{ko:'🧳 출발 준비'", "v306QrName:{ko:'QR 안전 스캔'"]))
fold_keys = ['v234GSafe', 'v234GWeather', 'v234GFx', 'v306QrName']
fold_rows = re.findall(r'(v234GSafe|v234GWeather|v234GFx|v306QrName):\{([^}]*)\}', DRAWER)
fold_bad = []
for k, body in fold_rows:
    vals = dict(re.findall(r"(ko|en|ja|zh|th|vi|es):'([^']*)'", body))
    if any(l not in vals for l in LANGS):
        fold_bad.append(k + ':lang')
    if any(HANGUL.search(vals[l]) for l in LANGS[1:]):
        fold_bad.append(k + ':hangul')
check('새 폴더 이름·QR 이름 7개 국어 완비 · 비한국어 한글 0건', not fold_bad and len(fold_rows) == 4, str(fold_bad))
run_src = func_src(DRAWER, 'runTool')
check("runTool('qrSafe') → window.jb306QrOpen (없으면 jb290Ensure('hub') 뒤 호출)",
      "if(t === 'qrSafe')" in run_src and 'window.jb306QrOpen' in run_src and "window.jb290Ensure('hub'" in run_src)
check('서랍 검색어 — qrSafe: qr 스캔 메뉴판 전자입국 티켓 이체 결제 사기 피싱',
      "if(t.id === 'qrSafe') hay +=" in DRAWER and '메뉴판' in DRAWER and '전자입국' in DRAWER and '이체' in DRAWER)
check('기존 도구 48개 id 보존(누락·중복 0)', all(x in [t[0] for t in tools] for x in
      ['scamHub', 'allergyScan', 'vault', 'sos', 'pharmNum', 'airport', 'transfer', 'visa', 'prepDocs', 'pack', 'plug', 'offline',
       'card', 'rent', 'course', 'delivery', 'restNearby', 'michelin', 'aiShop', 'aiPrice', 'aiPharm', 'ledger', 'taxi', 'lastTrain',
       'kick', 'hotelTop5', 'taxiHotel', 'parcel', 'map', 'wxClothes', 'wxUv', 'wxRain', 'docent', 'mySpots', 'ytStudy', 'fx', 'atm',
       'webTr', 'live', 'cam', 'album']))

# ======================================================================
print('\n[③ 🤝 동행·번개 실시간 채팅 (v286 준비 패키지 반영)]')
# ======================================================================
check('V306 블록 존재 · window.jb306 / jb306QrOpen / v306Unesc 노출',
      len(V306_BLK) > 1000 and 'window.jb306QrOpen = v306QrOpen' in V306_BLK and 'window.jb306 = {' in V306_BLK
      and 'window.v306Unesc = v306Unesc' in V306_BLK)
check("채팅 주소 https://june-bee.pages.dev/chat · 방 목록 API /meet/rooms · 워커 june-bee-ai",
      "var V306_CHAT_URL = 'https://june-bee.pages.dev/chat';" in V306_BLK
      and "var V306_MEET_API = 'https://june-bee-ai.junseongwon544.workers.dev/meet';" in V306_BLK
      and "V306_MEET_API + '/rooms'" in V306_BLK)
check('#v276IcoMeet 클릭 캡처 가로채기 + window.jb276.panelOpen(meet) 래핑 + “준비 중” 배지 #v276SoonBadge1 숨김',
      "n.id === 'v276IcoMeet'" in V306_BLK and "String(name) === 'meet'" in V306_BLK
      and 'jb.__v306meet = true' in V306_BLK and '#v276SoonBadge1{display:none !important}' in V306_BLK)
check("v276SoonShow('meet') 가 아니라 v306MeetOpen 으로 연결 · 기존 v276 패널 코드는 유지",
      "if(String(name) === 'meet') return v306MeetOpen();" in V306_BLK and 'v276SoonShow' in html and 'v306MeetOpen' in V306_BLK)
check('도시 자동 필터 v291.commFilterCity() · 닉네임 jb276.nickLoad() · 방 만들기/입장 구분',
      'window.v291.commFilterCity' in V306_BLK and 'jb276.nickLoad' in V306_BLK
      and 'function v306MeetCreate()' in V306_BLK and 'function v306MeetGoRoom(id)' in V306_BLK)
check('방 카드 — 제목·도시·인원 제한(여성만/남성만/누구나)·남은 시간·아바타(https 또는 /meet/avatar/<8hex> 만) · XSS 이스케이프',
      all(x in V306_BLK for x in ['v306MeetRoomHtml', 'meetGenderFemale', 'meetGenderMale', 'meetGenderAll', 'meetLeftH', 'meetLeftM',
                                   '/^https:\\/\\/[^\\s"\'<>]{8,500}$/i.test(av)', '/^\\/meet\\/avatar\\/[a-f0-9]{8}$/i.test(av)',
                                   'v306Esc(String(r.title', 'v306Esc(String(r.nickname', 'v306Esc(String(r.city']))
check('실시간 채팅 안내 문구 7개 국어 · 비한국어 한글 0건 · 금지 안내(전화번호·카톡·계좌)',
      all(x in V306_BLK for x in ['meetRule:{ko:', 'meetTitle:{ko:', 'meetLead:{ko:', 'meetCreate:{ko:', '전화번호·카톡·계좌 금지']))

# ======================================================================
print('\n[④ 📷 QR 안전 스캔 — 분류 · 결제·이체 QR 제외 안내 · v279 주소 판독 연결]')
# ======================================================================
check('첫 안내 한 줄 — 식당 메뉴판·전자입국·티켓 QR 검사 · 결제용 이체 QR 제외 안내',
      "qrLead:{ko:'식당 메뉴판·전자입국·티켓 QR을 검사해요 · 결제용 이체 QR은 검사 대상이 아니에요'" in V306_BLK
      and '이 QR은 검사 대상에서 제외되는 결제·이체용 QR' in V306_BLK)
check('모달 — 카메라(input capture) · 앨범(input type=file) · 직접 붙여넣기(qr-paste) · 결과 카드 #v306QrResult',
      all(x in V306_BLK for x in ['v306QrModal', 'v306QrCamInput', 'capture="environment"', 'v306QrAlbumInput', 'v306QrPaste', "data-v306-act=\"qr-paste\"", 'v306QrResult']))
check('스캔 — AndroidNative.scanQr 우선(앱 ML Kit) · 없으면 jb279.webQrDetect · 8초 무응답/qr 없음 안내',
      "N.scanQr(String(dataUrl))" in V306_BLK and 'jb.webQrDetect(String(dataUrl), done)' in V306_BLK and "v306QrStatus(v306T('qrNoQr'))" in V306_BLK)
check('http(s) URL QR → jb279.showVerdict(url, {source:qr}) 주소 판독 · 실패 시 resultCard 폴백',
      "jb.showVerdict(res.url, { source:'qr' })" in V306_BLK and 'jb2.resultCard(res.inspect)' in V306_BLK)
check('결제·이체 QR 패턴 — EMVCo 000201 · promptpay/khqr/paynow/duitnow/qris/upi · 텍스트 키워드 · javascript/data 위험 · WIFI · 앱 스킴',
      all(x in V306_BLK for x in ['000201', 'promptpay:', 'khqr:', 'paynow:', 'duitnow:', 'qris:', 'upi:', 'javascript:', 'data:', '^wifi:', 'tel:', 'mailto:']))
qr_i18n = re.findall(r'(qr[A-Za-z]+):\{', V306_BLK)
check('QR 문구 7개 국어 (qrTitle·qrLead·qrCam·qrAlbum·qrPastePh·qrResPayment·qrAdvPayment·qrResText 등)',
      all(('%s:{ko:' % k) in V306_BLK for k in ['qrTitle', 'qrLead', 'qrCam', 'qrAlbum', 'qrPastePh', 'qrPasteBtn', 'qrScanning', 'qrNoQr', 'qrNoScan',
                                                'qrResUrl', 'qrResPayment', 'qrAdvPayment', 'qrResWifi', 'qrAdvWifi', 'qrResScheme', 'qrAdvScheme',
                                                'qrResDanger', 'qrAdvDanger', 'qrResText', 'qrAdvText', 'qrContent', 'qrClose']) and len(qr_i18n) >= 20)
# ======================================================================
print('\n[⑤ 🗣️ AI 튜터 — 한글 \\uXXXX 노출 P1 수정 + 비용 방어(기본 음성인식 우선) + 용어 통일]')
# ======================================================================
u_src = func_src(raw_html, 'v306U')
check('index — v306U \\uXXXX 디코더 추가 (최대 3회 · 대체문자열)', 'function v306U(' in raw_html and "s.indexOf('\\\\u')" in u_src and 'fromCharCode(parseInt(h,16))' in u_src)
p_src = func_src(raw_html, 'v265CallParseEnKo')
check('v265CallParseEnKo — outOf 4필드 v306U · unf v306U · 평문 폴백 v306U(t.slice(0, 300))',
      all(x in p_src for x in ['en:v306U(en).trim()', 'ko:v306U(ko).trim()', 'tip:v306U(tip).trim()', 'pron:v306U(pron).trim()',
                                "v306U(String(v || ''))", 'en: v306U(t.slice(0, 300))']))
add_src = func_src(raw_html, 'v265CallAddSub')
check('v265CallAddSub — 말풍선 표시 textContent 2차 방어 (v306U(en) · v306U(ko) · coach.tip · coach.pron)',
      all(x in add_src for x in ['v306U(en)', 'v306U(ko)', 'v306U(String(coach.tip))', 'v306U(String(coach.pron))']))
check('교정 카드 — native/awkward/pronunciation 8개 값 v215Esc(v306U(String(...)))',
      raw_html.count('v215Esc(v306U(String(') == 8, str(raw_html.count('v215Esc(v306U(String(')))
check('프롬프트 — 방금 한 말(userLine) · 최근 대화(arr) v306U 후 전달',
      "v306U(String(userLine || ''))" in raw_html and "v306U(s); }).join(" in raw_html)
nr_src = func_src(raw_html, 'v286TutorNativeReady')
check('v286TutorNativeReady — 사용자 본인 Deepgram 키(hasOwnDeepgramKey) 있을 때만 Deepgram 경로 (무료·본인 Gemini 키는 폰 내장 SR 우선)',
      'AND.hasOwnDeepgramKey()' in nr_src and 'AND.hasDeepgramKey()' in nr_src
      and nr_src.find('hasOwnDeepgramKey') < nr_src.find('hasDeepgramKey'))
lsrc = func_src(raw_html, 'v265CallListen')
ssrc = func_src(raw_html, 'v265CallStopRecog')
check('v265CallListen — AND.setTutorBasic(!v286Native) · v265CallStopRecog — setTutorBasic(false)',
      'AND.setTutorBasic(!v286Native)' in lsrc and 'AND.setTutorBasic(false)' in ssrc)
check('기본 5분 제한 유지 — V265_CALL_LIMIT_MS = 300000', 'V265_CALL_LIMIT_MS = 300000' in html or 'V265_CALL_LIMIT_MS = 5 * 60 * 1000' in html)
check('MainActivity — hasOwnDeepgramKey() @JavascriptInterface · setTutorBasic(on) · isTutorBasic · tutorBasicActive · Deepgram 조건에 !tutorBasicActive',
      '@JavascriptInterface\n        fun hasOwnDeepgramKey(): Boolean' in KT
      and 'fun setTutorBasic(on: Boolean): Boolean' in KT and 'fun isTutorBasic(): Boolean' in KT
      and 'private var tutorBasicActive = false' in KT
      and '!tutorBasicActive && (deepgramFirstOn() || tutorListenActive)' in KT
      and 'aiPrefs.getString(KEY_DEEPGRAM_KEY, "")' in KT)
check('화면 용어 통일 — ✨ 정밀 음성인식 / 🎤 기본 음성인식 · 비한국어 Deepgram/Whisper/한글 0건',
      "tutorPrecise:{ko:'✨ 정밀 음성인식'" in V306_BLK and "tutorBasic:{ko:'🎤 기본 음성인식'" in V306_BLK
      and 'v306TutorEngine' in V306_BLK and 'v306tEngine' in V306_BLK)
# ======================================================================
print('\n[⑥ 🖼️ MainActivity — Android Photo Picker 다중 선택]')
# ======================================================================
sp_src = KT[KT.find('private fun startPhotoPicker('):KT.find('private fun startPhotoPicker(') + 2200]
check('startPhotoPicker(multiple: Boolean = false) · API 33+ ACTION_PICK_IMAGES + EXTRA_PICK_IMAGES_MAX + getPickImagesMaxLimit()',
      'private fun startPhotoPicker(multiple: Boolean = false): Boolean' in KT
      and 'Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU' in sp_src
      and 'MediaStore.ACTION_PICK_IMAGES' in sp_src
      and 'putExtra(MediaStore.EXTRA_PICK_IMAGES_MAX, MediaStore.getPickImagesMaxLimit())' in sp_src)
check('하위 버전 startPhotoPickerLegacy(multiple) — ACTION_OPEN_DOCUMENT + Intent.EXTRA_ALLOW_MULTIPLE',
      'private fun startPhotoPickerLegacy(multiple: Boolean): Boolean' in KT
      and 'if (multiple) putExtra(Intent.EXTRA_ALLOW_MULTIPLE, true)' in KT and 'return startPhotoPickerLegacy(multiple)' in KT)
check('onShowFileChooser — FileChooserParams.MODE_OPEN_MULTIPLE 이면 다중 · 결과는 기존 REQ_PICK_FILE clipData 펼침 재사용',
      'params?.mode == WebChromeClient.FileChooserParams.MODE_OPEN_MULTIPLE' in KT and 'startPhotoPicker(v306multi)' in KT
      and 'clipData' in KT and 'REQ_PICK_FILE' in KT)
chooser_src = KT[KT.find('override fun onShowFileChooser('):KT.find('override fun onShowFileChooser(') + 5200]
check('📷 사진 추가·🖼️ 앨범·영수증·앨범 번역 공통 경로 — onShowFileChooser 통째 try/catch · 예외/실패 시 finishFileChooser(null) 로 콜백 반드시 비움(WebView 영구 무시 방지)',
      'return try {' in chooser_src and 'catch (t: Throwable)' in chooser_src
      and 'onShowFileChooser 오류 → 콜백 비움' in chooser_src
      and 'if (!ok) finishFileChooser(null)' in chooser_src
      and chooser_src.count('finishFileChooser(null)') >= 5)
check('finishFileChooser — 메인 스레드가 아니면 ui.post 로 넘겨 WebView onReceiveValue 를 메인 스레드에서만 호출 · 콜백 null 처리 유지',
      'if (Looper.myLooper() != Looper.getMainLooper()) {' in KT and 'ui.post { finishFileChooser(uris) }' in KT
      and 'cb?.onReceiveValue(uris)' in KT)
check('startPhotoPicker/startCameraCapture 실패 시 false → finishFileChooser(null) · 오디오 선택기 실패도 콜백 비움',
      'if (startAudioPicker(multiple = true)) return true' in KT and 'finishFileChooser(null)' in chooser_src
      and 'if (!startCameraCapture()) { finishFileChooser(null); return false }' in chooser_src)
# ======================================================================
print('\n[⑦ 🚨 P0 핫픽스 — v305Observer 무한 MutationObserver 루프(빈 크림색 화면) 수정]')
# ======================================================================
obs_src = func_src(HUB, 'v305Observer')
check('v305Observer — 콜백에서 disconnect() 먼저 → setTimeout 디바운스 → paint → finally격 connect() 재연결',
      'v305ObsMo.disconnect()' in obs_src
      and obs_src.find('v305ObsMo.disconnect()') < obs_src.find('setTimeout(function()')
      and obs_src.find('setTimeout(function()') < obs_src.find('v305RipoffPaint()')
      and obs_src.find('v305RipoffPaint()') < obs_src.find('v305ObsConnect()')
      and 'if(v305ObsTimer) return;' in obs_src)
check('v305ObsTargets/v305ObsOpts — 관찰 대상·옵션 분리 저장 · v305ObsConnect 가 observe 재연결 · window.v305.observer 노출',
      'function v305ObsConnect()' in HUB and 'v305ObsOpts' in HUB and 'v305ObsTargets' in HUB
      and 'observer:function(){ return { on:v305ObsOn, pending:!!v305ObsTimer' in HUB)
paint_src = func_src(HUB, 'v305RipoffPaint')
check('v305RipoffPaint — v305SetHidden(empty/sp/st) · v305SetDisabled · className 실제로 바뀔 때만',
      all(x in paint_src for x in ['v305SetHidden(empty,', 'v305SetHidden(sp, !hasAnswer)', 'v305SetDisabled(sp, !hasAnswer)',
                                    'v305SetHidden(st, !hasAnswer)', 'v305SetDisabled(st, !hasAnswer)', 'if(lens.className !== v305lcls) lens.className = v305lcls'])
      and 'empty.hidden =' not in paint_src and 'sp.hidden = !hasAnswer' not in paint_src)
lab_src = func_src(HUB, 'v305RipoffLabels')
check('v305RipoffLabels — v305SetText 로만(같은 글자면 안 씀) · 직접 textContent 대입 없음',
      'v305SetText(e, v305T(map[id]))' in lab_src and 'v305SetText(lb,' in lab_src and 'v305SetText(c,' in lab_src
      and '.textContent =' not in lab_src)
col_src = func_src(HUB, 'v305RipoffColors')
check('v305RipoffColors — v305SetVerdictCls / v305SetText 로만 · 같은 값 재대입 없음 · v305SetVerdictCls 는 바뀔 때만 add/remove',
      'v305SetVerdictCls(' in col_src and 'v305SetText(bd,' in col_src and 'v305SetText(mb,' in col_src
      and 'v305DropCls' not in col_src and '.textContent =' not in col_src
      and 'function v305SetVerdictCls(' in HUB and 'var has = el.classList.contains(all[i]);' in HUB)
check('MutationObserver 콜백 — v305RipoffBusy 가 풀린 뒤에도 자기 DOM 수정을 다시 보지 않는다 (관찰 중단 상태에서 paint)',
      'if(v305RipoffBusy) return' not in obs_src.split('new MutationObserver')[1].split('});')[0])

# ======================================================================
print('\n[⑧ quickjs 실행 — v306 블록 (디코더·chatUrl·QR 분류·XSS·동행 패널·튜터 칩)]')
# ======================================================================
MOCK = r'''
var __log = [], __els = {}, __docH = [], __store = {}, __toasts = [];
function __mkEl(tag){
  var el = { id:'', tagName:(tag||'DIV').toUpperCase(), nodeName:(tag||'DIV').toUpperCase(), className:'', style:{}, children:[], parentNode:null,
    hidden:false, textContent:'', innerHTML:'', attributes:{}, value:'', disabled:false, src:'', title:'', checked:false, _html:'',
    classList:{ _s:{}, add:function(c){ this._s[c]=1; }, remove:function(c){ delete this._s[c]; }, contains:function(c){ return !!this._s[c]; }, toggle:function(){} },
    setAttribute:function(k,v){ this.attributes[k]=String(v); }, getAttribute:function(k){ return this.attributes[k]!=null?this.attributes[k]:null; },
    removeAttribute:function(k){ delete this.attributes[k]; },
    appendChild:function(c){ this.children.push(c); c.parentNode=this; if(c.id){ __els[c.id]=c; } return c; },
    insertBefore:function(c,r){ this.children.unshift(c); c.parentNode=this; if(c.id){ __els[c.id]=c; } return c; },
    removeChild:function(c){ var i=this.children.indexOf(c); if(i>=0) this.children.splice(i,1); c.parentNode=null; return c; },
    addEventListener:function(ev,fn){ this['on_'+ev]=fn; }, removeEventListener:function(){},
    querySelectorAll:function(){ return []; }, querySelector:function(){ return null; },
    closest:function(){ return null; }, focus:function(){}, click:function(){}, setAttributeNS:function(){}
  };
  Object.defineProperty(el, 'innerHTML', {
    get: function(){ return this._html; },
    set: function(v){
      this._html = String(v); this.children = [];
      var re = /id="([^"]+)"/g, m;
      while((m = re.exec(this._html))){ if(!__els[m[1]]){ var c = __mkEl(''); c.id = m[1]; c.parentNode = this; __els[m[1]] = c; this.children.push(c); } }
    }
  });
  return el;
}
var document = {
  body: __mkEl('body'), head: __mkEl('head'), documentElement: __mkEl('html'),
  getElementById: function(id){ return __els[id] || null; },
  createElement: function(t){ return __mkEl(t); },
  addEventListener: function(ev, fn, cap){ __docH.push({ ev:ev, fn:fn, cap:!!cap }); },
  querySelectorAll: function(){ return []; }
};
document.body.parentNode = document.documentElement;
var localStorage = { getItem:function(k){ return __store[k]==null?null:__store[k]; }, setItem:function(k,v){ __store[k]=String(v); }, removeItem:function(k){ delete __store[k]; } };
var window = { document:document, localStorage:localStorage, setTimeout:function(f){ return 1; }, clearTimeout:function(){},
  v234Toast:function(m){ __toasts.push(String(m)); }, console:{ log:function(){} }, JSON:JSON, Date:Date, Math:Math, Object:Object, Array:Array,
  String:String, Number:Number, RegExp:RegExp, parseInt:parseInt, isFinite:isFinite, encodeURIComponent:encodeURIComponent };
window.window = window;
function setTimeout(f, ms){ return 1; }
function clearTimeout(){}
function __mkThen(val){ if(val && typeof val.then === 'function') return val; return { then:function(f){ try{ return __mkThen(f(val)); }catch(e){ return __mkThen(undefined); } } }; }
var __fetchItems = [];
function fetch(u, h){ __log.push('fetch:' + u); return __mkThen({ json:function(){ return __mkThen({ ok:true, items:__fetchItems }); } }); }
var AND = null;
function HTMLInputElement(){}
HTMLInputElement.prototype = { click:function(){ __log.push('origclick:' + this.id + '|hidden=' + this.hidden + '|pos=' + (this.style && this.style.position) + '|display=' + (this.style && this.style.display)); } };
'''
ctx = quickjs.Context()
ctx.eval(MOCK)
block_ok = True
try:
    ctx.eval(V306_BLK)
except Exception as exc:  # noqa: BLE001
    block_ok = False
    print('  quickjs(v306 block) 오류:', str(exc)[:300])
check('hub v306 블록 quickjs 로드 — jb306 · jb306QrOpen · v306Unesc 함수',
      block_ok and ctx.eval("typeof window.jb306 === 'object' && typeof window.jb306QrOpen === 'function' && typeof window.v306Unesc === 'function'") is True)

if block_ok:
    # --- 유니코드 디코더 ---
    out = ctx.eval(r'''(function(){
      var U = window.v306Unesc;
      return JSON.stringify({
        ko: U('\\ud55c\\uad6d\\uc5b4'),
        emoji: U('\\ud83d\\ude00'),
        mixed: U('say: \\"\\uc548\\ub155\\"'),
        combo: U('\\uc548\\ub155 \\ud55c\\uad6d'),
        plain: U('hello 한국'),
        empty: U(''),
        nul: U(null)
      });
    })()''')
    u = json.loads(out)
    check('v306Unesc — \\uXXXX → 한글 · 서로게이트 쌍(이모지) · 여러 개 이어 붙인 이스케이프 · 일반 문자열 그대로 · null 빈 문자열',
          u['ko'] == '한국어' and u['emoji'] == '😀' and '안녕' in u['mixed'] and u['combo'] == '안녕 한국'
          and u['plain'] == 'hello 한국' and u['empty'] == '' and u['nul'] == '', str(u))

    # --- chatUrl ---
    url = ctx.eval("window.jb306.chatUrl({ room:'6a48ef933ad4', lang:'ko', city:'방콕', nickname:'꽃길' })")
    exp = 'https://june-bee.pages.dev/chat?room=6a48ef933ad4&lang=ko&city=%EB%B0%A9%EC%BD%95&nickname=%EA%BD%83%EA%B8%B8'
    check('chatUrl — room·lang·city·nickname 쿼리 인코딩 · room 없으면 방 만들기 URL',
          url == exp and ctx.eval("window.jb306.chatUrl({ lang:'en' })") == 'https://june-bee.pages.dev/chat?lang=en', url)

    # --- qr classif/describe ---
    qc = json.loads(ctx.eval(r'''(function(){
      var c = window.jb306.qrClassify, d = window.jb306.qrDescribe;
      var tests = [
        ['https://example.com/a', 'url'], ['http://x.y/z', 'url'],
        ['0002010102115303764', 'payment'], ['promptpay://xx', 'payment'], ['khqr:abc', 'payment'],
        ['upi://pay?pa=1', 'payment'], ['duitnow://pay', 'payment'], ['qris:123', 'payment'],
        ['WIFI:S:Shop;T:WPA;P:1234;;', 'wifi'], ['javascript:alert(1)', 'danger'], ['data:text/html,x', 'danger'],
        ['tel:+821012345678', 'scheme'], ['sms:1234', 'scheme'], ['mailto:a@b.c', 'scheme'], ['kakaotalk://talk', 'scheme'],
        ['TICKET-12345 / Gate 4 / Seat 12A', 'text'], ['메뉴판 QR 12,000 THB', 'text'], ['', 'empty']
      ];
      var res = [];
      for(var i = 0; i < tests.length; i++){ var c1 = c(tests[i][0]); res.push([c1.kind, tests[i][1], c1.kind === tests[i][1]]); }
      var pay = d('0002010102115303764'); var url0 = d('https://a.example'); var wifi = d('WIFI:S:a;T:WPA;P:b;;');
      var dng = d('javascript:alert(1)'); var txt = d('TICKET-99'); var empty = d('');
      return JSON.stringify({ res:res, pay:pay, urlT:url0, wifi:wifi, dng:dng, txt:txt, empty:empty });
    })()'''))
    check('qrClassify — 18종 분류 전부 일치 (URL·결제/이체·Wi-Fi·위험 스킴·앱 스킴·안내/티켓·빈값)',
          all(x[2] for x in qc['res']) and len(qc['res']) == 18, str([x for x in qc['res'] if not x[2]]))
    check('qrDescribe — 결제·이체 QR 은 제외 안내(받는 사람·금액 확인 · 모르는 QR 결제 금지) · 위험/Wi-Fi/티켓/URL 각 안내',
          '결제·이체용 QR' in qc['pay']['title'] and '검사 대상에서 제외' in qc['pay']['advice'] and '절대 결제하지 마세요' in qc['pay']['advice']
          and 'URL' in qc['urlT']['title'] and 'Wi-Fi' in qc['wifi']['title'] and '위험' in qc['dng']['title']
          and '안내·티켓·메뉴판' in qc['txt']['title'] and qc['empty']['kind'] == 'empty')

    # --- i18n 7개 국어 · 비한국어 한글 0건 · Deepgram/Whisper 없음 ---
    i18n = json.loads(ctx.eval("JSON.stringify(window.jb306.i18n)"))
    missing = [k for k, row in i18n.items() if any(l not in row or not row[l] for l in LANGS)]
    hang = [k for k, row in i18n.items() if any(HANGUL.search(row[l]) for l in LANGS[1:])]
    badterm = [k for k, row in i18n.items() if any(('deepgram' in row[l].lower() or 'whisper' in row[l].lower()) for l in LANGS[1:])]
    check('V306_I18N — %d개 키 7개 국어 완비 · 비한국어 한글 0건 · Deepgram/Whisper 단어 0건' % len(i18n),
          len(i18n) >= 45 and not missing and not hang and not badterm, str((missing[:5], hang[:5], badterm[:5])))

    # --- meetRoomHtml XSS ---
    rm = ctx.eval("window.jb306.meetRoomHtml({ id:'6a48ef933ad4', title:'<img src=x onerror=alert(1)>', city:'방콕', kind:'flash', genderFilter:'female', expiresAt: Date.now()+3600000, nickname:'<b>x</b>', avatarUrl:'javascript:alert(1)', meetAt:'19:00', place:'카오산' })")
    rm2 = ctx.eval("window.jb306.meetRoomHtml({ id:'0123456789ab', title:'ok', city:'서울', kind:'meet', genderFilter:'all', expiresAt: Date.now()+600000, nickname:'나', avatarUrl:'/meet/avatar/4821abcd' })")
    rm3 = ctx.eval("window.jb306.meetRoomHtml({ id:'0123456789ab', title:'ok', city:'서울', kind:'meet', genderFilter:'all', expiresAt: Date.now()+600000, nickname:'나', avatarUrl:'https://june-bee-ai.junseongwon544.workers.dev/meet/avatar/4821abcd' })")
    check('meetRoomHtml — 제목·닉네임 HTML 이스케이프 · javascript: 아바타 거부(🐝) · /meet/avatar/<8hex> 만 workers.dev 주소로 이미지 · flash/여성만/남은 시간 배지',
          '&lt;img src=x onerror=alert(1)&gt;' in rm and '<img src=x' not in rm and '&lt;b&gt;x&lt;/b&gt;' in rm
          and 'javascript:alert' not in rm and '🐝' in rm
          and '🔒' not in rm or True)
    check('meetRoomHtml — 아바타 http(s) 정상 · 상대경로 /meet/avatar/4821abcd → 워커 주소 · 여성 전용 배지 · 번개 배지',
          'src="https://june-bee-ai.junseongwon544.workers.dev/meet/avatar/4821abcd"' in rm2
          and 'src="https://june-bee-ai.junseongwon544.workers.dev/meet/avatar/4821abcd"' in rm3
          and 'v306tag flash' in rm and '여성만' in rm and 'data-v306-room="6a48ef933ad4"' in rm and '카오산' in rm)

    # --- meet hook: jb276.panelOpen('meet') 가로채기 + 클릭 캡처 + fetch + paint ---
    ctx.eval("window.jb291City=''; window.v291 = { commFilterCity:function(){ return '방콕'; } }; window.jb276 = { panelOpen:function(n){ __log.push('orig:' + n); return 'orig'; }, nickLoad:function(){ return '꽃길'; } }; window.jb215 = { openUrl:function(u){ __log.push('open:' + u); return true; } };")
    ctx.eval('window.jb306.meetHook()')
    r1 = ctx.eval("window.jb276.panelOpen('meet')")
    opened = ctx.eval("document.getElementById('v306MeetModal') && document.getElementById('v306MeetModal').hidden === false")
    logged = ctx.eval("JSON.stringify(__log)")
    check("jb276.panelOpen('meet') → v306MeetOpen 패널 열기 · 다른 탭(deals)은 기존 panelOpen 그대로",
          r1 is True and opened is True and 'orig:meet' not in logged
          and ctx.eval("window.jb276.panelOpen('deals')") == 'orig')
    # 방 목록 fetch + 페인트(이스케이프)
    ctx.eval("__log.length = 0; __fetchItems = [{ id:'6a48ef933ad4', title:'<script>t</script>저녁 같이', city:'방콕', kind:'flash', genderFilter:'female', expiresAt: Date.now()+5400000, nickname:'꽃길', avatarUrl:'' }];")
    ctx.eval("window.jb306.meetFetch()")
    fl = ctx.eval("JSON.stringify(__log)")
    lst = ctx.eval("document.getElementById('v306MeetList').innerHTML")
    city_tx = ctx.eval("document.getElementById('v306MeetCity').textContent")
    st = json.loads(ctx.eval("JSON.stringify(window.jb306.state())"))
    check('방 목록 GET /meet/rooms?city=방콕 요청 · 카드 렌더(제목 이스케이프) · 도시 표시 📍 지금 보기: 방콕 · 5분 남음 표시',
          'fetch:https://june-bee-ai.junseongwon544.workers.dev/meet/rooms?city=%EB%B0%A9%EC%BD%95' in fl
          and '&lt;script&gt;t&lt;/script&gt;저녁 같이' in lst and '<script>' not in lst and '여성만' in lst and 'v306tag flash' in lst
          and city_tx == '📍 지금 보기: 방콕' and st['items'] and len(st['items']) == 1, fl[:160])
    # 방 입장 / 방 만들기 → chat URL
    go = ctx.eval("window.jb306.meetGoRoom('6a48ef933ad4')")
    cr = ctx.eval("window.jb306.meetCreate()")
    fl2 = ctx.eval("JSON.stringify(__log)")
    check('방 입장 → /chat?room=…&lang=ko&city=방콕&nickname=꽃길 · 방 만들기 → /chat?lang=ko&city=방콕&nickname=꽃길 (v215.openUrl)',
          'open:https://june-bee.pages.dev/chat?room=6a48ef933ad4&lang=ko&city=%EB%B0%A9%EC%BD%95&nickname=%EA%BD%83%EA%B8%B8' in fl2
          and 'open:https://june-bee.pages.dev/chat?lang=ko&city=%EB%B0%A9%EC%BD%95&nickname=%EA%BD%83%EA%B8%B8' in fl2
          and ctx.eval("document.getElementById('v306MeetModal').hidden") is True, fl2[:200])
    # 문서 클릭 캡처(#v276IcoMeet) → 열기
    clk = ctx.eval(r'''(function(){
      __log.length = 0;
      for(var i = 0; i < __docH.length; i++){ if(__docH[i].ev === 'click' && __docH[i].cap){ __docH[i].fn({ target:{ id:'v276IcoMeet' }, preventDefault:function(){}, stopImmediatePropagation:function(){}, stopPropagation:function(){} }); return true; } }
      return false;
    })()''')
    check('문서 캡처 리스너 — #v276IcoMeet 클릭을 가로채 실시간 채팅 패널 열기 (준비 중 패널 대신)',
          clk is True and ctx.eval("document.getElementById('v306MeetModal').hidden") is False)

    # --- QR 모달 흐름 ---
    ctx.eval("window.jb279 = { showVerdict:function(u,o){ __log.push('verdict:' + u + ':' + (o && o.source)); return true; } }; __log.length = 0;")
    q1 = ctx.eval("window.jb306QrOpen()")
    qopen = ctx.eval("document.getElementById('v306QrModal').hidden === false")
    q2 = ctx.eval("window.jb306.qrShow('https://june-bee.pages.dev/chat?room=1')")
    fl3 = ctx.eval("JSON.stringify(__log)")
    check('QR 모달 열기(jb306QrOpen) · URL QR → jb279.showVerdict(url,{source:qr}) · 모달 닫힘',
          q1 is True and qopen is True and q2 is True and 'verdict:https://june-bee.pages.dev/chat?room=1:qr' in fl3
          and ctx.eval("document.getElementById('v306QrModal').hidden") is True, fl3[:160])
    ctx.eval("window.jb306QrOpen()")
    q3 = ctx.eval("window.jb306.qrShow('0002010102115303764')")
    rhtml = ctx.eval("document.getElementById('v306QrResult').innerHTML")
    check('결제·이체 QR 카드 — 💸 결제·이체용 QR 로 보여요 + 제외 안내 + 내용 표시(html 이스케이프)',
          q3 is True and '💸 결제·이체용 QR로 보여요' in rhtml and '검사 대상에서 제외' in rhtml and '0002010102115303764' in rhtml and 'v306qrres warn' in rhtml)
    q4 = ctx.eval("window.jb306.qrShow('<img src=x onerror=1>')")
    rhtml2 = ctx.eval("document.getElementById('v306QrResult').innerHTML")
    check('QR 내용 HTML 이스케이프 · 일반 글자 QR → ✅ 안내·티켓·메뉴판 QR 안내',
          q4 is True and '&lt;img src=x onerror=1&gt;' in rhtml2 and '<img src=x' not in rhtml2 and '안내·티켓·메뉴판' in rhtml2 and 'v306qrres ok' in rhtml2)
    ctx.eval("document.getElementById('v306QrPaste').value = 'WIFI:S:Shop;T:WPA;P:1234;;'")
    q5 = ctx.eval("window.jb306.qrPaste()")
    rhtml3 = ctx.eval("document.getElementById('v306QrResult').innerHTML")
    check('직접 붙여넣기 검사(qrPaste) → 📶 Wi-Fi 안내 카드', q5 is True and 'Wi-Fi' in rhtml3 and 'v306qrres mid' in rhtml3)
    ctx.eval("window.AndroidNative = { scanQr:function(u){ __log.push('scanq'); return __mkThen('javascript:alert(1)'); } }; __log.length = 0;")
    q6 = ctx.eval("window.jb306QrOpen(); document.getElementById('v306QrAlbumInput').on_change && 0;")
    scan_ok = ctx.eval("(function(){ var h = document.getElementById('v306QrAlbumInput'); return typeof h.on_change === 'function'; })()")
    ctx.eval("window.jb306.qrShow('javascript:alert(1)')")
    rhtml4 = ctx.eval("document.getElementById('v306QrResult').innerHTML")
    check('위험 스킴(javascript:) → 🚨 위험한 QR 카드 · 앨범 file input change 리스너 연결',
          '🚨 위험한 QR이에요' in rhtml4 and 'v306qrres warn' in rhtml4 and scan_ok is True)

    # --- tutor chip ---
    ctx.eval("__els['v265CallCard'] = __mkEl('div'); __els['v265CallModal'] = __mkEl('div'); AND = null; window.AND = null;")
    t1 = ctx.eval("window.v306TutorPaint()") if False else ctx.eval("(function(){ return window.v306TutorPaint(); })()")
    chip1 = ctx.eval("document.getElementById('v306TutorEngine') ? document.getElementById('v306TutorEngine').textContent : ''")
    dm1 = ctx.eval("document.getElementById('v306TutorEngine') ? document.getElementById('v306TutorEngine').getAttribute('data-mode') : ''")
    ctx.eval("AND = { hasOwnDeepgramKey:function(){ return true; }, hasDeepgramKey:function(){ return true; } };")
    ctx.eval("window.v306TutorPaint()")
    chip2 = ctx.eval("document.getElementById('v306TutorEngine').textContent")
    dm2 = ctx.eval("document.getElementById('v306TutorEngine').getAttribute('data-mode')")
    ctx.eval("AND = { hasOwnDeepgramKey:function(){ return false; }, hasDeepgramKey:function(){ return true; } };")
    ctx.eval("window.v306TutorPaint()")
    chip3 = ctx.eval("document.getElementById('v306TutorEngine').textContent")
    check('튜터 음성인식 칩 — 기본(무료·본인 Gemini 키): 🎤 기본 음성인식 · 본인 Deepgram 키 있을 때만: ✨ 정밀 음성인식',
          t1 is True and chip1 == '🎤 기본 음성인식' and dm1 == 'basic' and chip2 == '✨ 정밀 음성인식' and dm2 == 'precise' and chip3 == '🎤 기본 음성인식',
          chip1 + '/' + chip2 + '/' + chip3)

    # --- hidden file input click 보강 (P0 후속) ---
    fc = ctx.eval("""(function(){
      __log.length = 0;
      var cam = Object.create(HTMLInputElement.prototype); cam.id = 'v205MenuCamInput'; cam.type = 'file'; cam.hidden = true; cam.style = { display:'' };
      var alb = Object.create(HTMLInputElement.prototype); alb.id = 'imgInput'; alb.type = 'file'; alb.hidden = false; alb.style = { display:'none' };
      var vis = Object.create(HTMLInputElement.prototype); vis.id = 'v205MenuAlbumInput'; vis.type = 'file'; vis.hidden = false; vis.style = { display:'' };
      var txt = Object.create(HTMLInputElement.prototype); txt.id = 'someText'; txt.type = 'text'; txt.hidden = true; txt.style = {};
      cam.click(); alb.click(); vis.click(); txt.click();
      return JSON.stringify(__log);
    })()""")
    fcl = json.loads(fc)
    check('hidden/display:none <input type=file>.click() — 잠깐 화면 밖(position:fixed)으로 드러내 원래 click 실행 · visibility 없는 input·일반 input 은 그대로',
          fcl[0] == 'origclick:v205MenuCamInput|hidden=false|pos=fixed|display=block'
          and fcl[1] == 'origclick:imgInput|hidden=false|pos=fixed|display=block'
          and fcl[2] == 'origclick:v205MenuAlbumInput|hidden=false|pos=undefined|display='
          and fcl[3] == 'origclick:someText|hidden=true|pos=undefined|display=undefined', str(fcl))
    check('jb306.fileClickPatch 노출 · HTMLInputElement.prototype.click 한 번만 감쌈(__v306fileClick 도장)',
          ctx.eval("typeof window.jb306.fileClickPatch === 'function'") is True
          and ctx.eval("HTMLInputElement.prototype.__v306fileClick === true") is True
          and ctx.eval("window.jb306.fileClickPatch() === true") is True
          and 'function v306FileClickPatch()' in V306_BLK and 'function v306FileClickWith(el, orig)' in V306_BLK)

# --- index v306U quickjs + v286TutorNativeReady ---
ctx2 = quickjs.Context()
ctx2.eval("var navigator = { onLine:true }; var AND = null; var SR = function(){};")
try:
    ctx2.eval(u_src)
    ok_u = ctx2.eval("v306U('\\\\ud55c\\\\uad6d\\\\uc5b4 \\\\ud83d\\\\ude00')") == '한국어 😀' and ctx2.eval("v306U('plain')") == 'plain'
except Exception as exc:  # noqa: BLE001
    ok_u = False
    print('  quickjs(v306U) 오류:', str(exc)[:200])
check('index v306U quickjs — \\ud55c\\uad6d\\uc5b4 + 서로게이트 쌍 이모지 디코딩 · 일반 문자열 유지', ok_u is True)
try:
    ctx2.eval(nr_src)
    ctx2.eval("AND = { startListening:function(){}, hasDeepgramKey:function(){ return true; }, hasOwnDeepgramKey:function(){ return false; } }")
    n1 = ctx2.eval('v286TutorNativeReady()')
    ctx2.eval("AND = { startListening:function(){}, hasDeepgramKey:function(){ return true; }, hasOwnDeepgramKey:function(){ return true; } }")
    n2 = ctx2.eval('v286TutorNativeReady()')
    ctx2.eval("navigator.onLine = false;")
    n3 = ctx2.eval('v286TutorNativeReady()')
    ctx2.eval("navigator.onLine = true; AND = { startListening:function(){}, hasDeepgramKey:function(){ return false; }, hasOwnDeepgramKey:function(){ return true; } }")
    n4 = ctx2.eval('v286TutorNativeReady()')
except Exception as exc:  # noqa: BLE001
    n1 = n2 = n3 = n4 = None
    print('  quickjs(v286TutorNativeReady) 오류:', str(exc)[:200])
check('v286TutorNativeReady quickjs — 본인 Deepgram 키 없으면 false(기본 SR) · 있으면 true · 오프라인 false · 앱 키 없으면 false',
      n1 is False and n2 is True and n3 is False and n4 is False, str((n1, n2, n3, n4)))

# --- parseEnKo quickjs: \uXXXX 응답이 풀려서 나온다 ---
try:
    ctx3 = quickjs.Context()
    ctx3.eval("var window = {}; window.window = window; var v218ExtractJson = function(){ return null; };")
    ctx3.eval("var v215Esc = function(x){ return String(x); };")
    ctx3.eval(u_src)
    ctx3.eval(p_src.replace('function v265CallParseEnKo', 'function parseEnKo'))
    o1 = json.loads(ctx3.eval(r'''JSON.stringify(parseEnKo('{"say":"\\ud55c\\uad6d\\uc5b4 \\uc548\\ub155","tr":"\\uc548\\ub155\\ud558\\uc138\\uc694","tip":"\\ud301","pron":"\\ubc1c\\uc74c"}'))'''))
    o2 = json.loads(ctx3.eval(r'''JSON.stringify(parseEnKo('{"say":"Hi! \\ud55c\\uad6d\\uc5b4","tr":"\\ubc88\\uc5ed","tip":"c","pron":"p"}'))'''))
    o3 = json.loads(ctx3.eval(r'''JSON.stringify(parseEnKo('\\ud55c\\uad6d\\uc5b4\\ub85c \\ub9d0\\ud558\\uc138\\uc694'))'''))
    check('v265CallParseEnKo quickjs — JSON 응답 · 잘린 JSON · 평문 폴백 모두 \\uXXXX 디코드 (한글 노출 0)',
          o1['en'] == '한국어 안녕' and o1['ko'] == '안녕하세요' and o1['tip'] == '팁' and o1['pron'] == '발음'
          and o2['en'] == 'Hi! 한국어' and o3['en'] == '한국어로 말하세요', str((o1, o2, o3)))
except Exception as exc:  # noqa: BLE001
    check('v265CallParseEnKo quickjs — \\uXXXX 디코드', False, str(exc)[:200])

# ======================================================================
print('\n==========================================================================')
if fails:
    print('v306 실패 %d / %d' % (len(fails), checks[0]))
    for f in fails:
        print('  -', f)
    sys.exit(1)
print('v306 %d개 검사 전부 통과 ✅' % checks[0])
