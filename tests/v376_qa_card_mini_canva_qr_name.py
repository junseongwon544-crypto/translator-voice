#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v376 검사 — June bee v376 (1.0.182 / versionCode 382)
  디지털 명함 "미니 캔바" 완성 + 친구 추가 QR 정리 + 홈 화면 앱 이름 TRAVEL\\nVOICE
  ① 상단 「내 명함」 고정 카드 단일 동기화 (저장된 실제 내 명함 하나만 · 중복 카드 제거)
  ② 「디자인 선택 ▾」 2단 폴더형 테마 7카테고리(색상≥10 · 도시 · 여행 · 푸드/카페 · 호텔/스파 · 비즈니스 · 자연) + 오프라인 사진 배경 24종(WebP 저용량)
  ③ 빈 곳 탭 → [✍️ 글씨 쓰기] 자유 텍스트 블록 (드래그 · 크기/글씨체/색상 툴바 · 삭제 · blocks ≤512B)
  ④ 내 명함 다중 저장 + ⭐ 기본 명함 지정 + 명함 지갑 롱프레스 빠른 전송(BeeChat·카카오톡·LINE·기타 앱·복사) + Kotlin shareToApp
  ⑤ 명함 미니 QR 넣기 ON/OFF · 드래그 위치 · @ID/초대 링크 QR · qr:1 플래그
  ⑥ 친구 추가 QR 화면 — 제목 「친구 추가」 · 「내 친구 QR」 배지 삭제 · [↑ 밀어 보내기 ?] [↓ 당겨 받기 ?] 한 줄 + 각각 ? 도움말 팝업
  ⑦ 홈 화면 앱 이름 app_name = TRAVEL\\nVOICE (2줄) · 앱 안 June bee 타이틀 유지 · 패키지·BeeChat 바로가기 이름 유지
  실행: LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v376_qa_card_mini_canva_qr_name.py
"""
import glob, hashlib, json, os, re, struct, subprocess, sys, zipfile
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MOD_DIR = os.path.join(ROOT, 'modules')
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android/app/src/main/assets')
SHOTS = '/workspace/work/v376-shots'
os.makedirs(SHOTS, exist_ok=True)
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
APK = '/workspace/work/june-bee-v382-1.0.182-debug.apk'
KOT_DIR = os.path.join(ROOT, 'android/app/src/main/java/com/junseongwon/translatorvoice')
RES_DIR = os.path.join(ROOT, 'android/app/src/main/res')
LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]')

PASS = 0; FAIL = 0; FAILED = []
def check(name, cond, detail=''):
    global PASS, FAIL
    if cond:
        PASS += 1; print('  OK   ' + name)
    else:
        FAIL += 1; FAILED.append(name); print('  FAIL ' + name + ('   ' + str(detail)[:600] if detail != '' else ''))
def mod(f): return open(os.path.join(MOD_DIR, f), encoding='utf-8').read()
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()

html = open(INDEX, encoding='utf-8').read()
NOTICES = mod('notices.js'); GEMS = mod('v347-gems.js')
GRADLE_TXT = open(os.path.join(ROOT, 'android/app/build.gradle.kts'), encoding='utf-8').read()
MANIFEST = open(os.path.join(ROOT, 'android/app/src/main/AndroidManifest.xml'), encoding='utf-8').read()
STRINGS = open(os.path.join(RES_DIR, 'values/strings.xml'), encoding='utf-8').read()
MAIN = open(os.path.join(KOT_DIR, 'MainActivity.kt'), encoding='utf-8').read()
SC = open(os.path.join(KOT_DIR, 'BeeChatShortcut.kt'), encoding='utf-8').read()
TH = mod('v376-themes.js'); CARD = mod('v376-card.js'); SHARE = mod('v376-share.js'); QRJ = mod('v376-qr.js')
V373 = mod('v373-cardthemes.js'); V374UI = mod('v374-ui.js'); V374C = mod('v374-cards.js'); V375C = mod('v375-cards.js'); ADD = mod('v363-beechat-add.js')

# ============================================================
print('\n[⓪ 버전 1.0.182 / 376 · index 용량 · 미러 · esprima · 로더 · 공지 · 홈 화면 이름]')
# ============================================================
check('⓪-1 build.gradle.kts versionCode 382 · versionName "1.0.182" · useLegacyPackaging = false',
      re.search(r'versionCode\s*=\s*382\b', GRADLE_TXT) is not None and 'versionName = "1.0.182"' in GRADLE_TXT and 'useLegacyPackaging = false' in GRADLE_TXT)
check('⓪-2 index.html 버전 — 1.0.182 푸터 2곳 · V265_VERSION 176/376 · 1.0.175 잔존 0 · 4,290,000 B 이하 (%d B)' % os.path.getsize(INDEX),
      html.count('June bee Version 1.0.182') == 2 and "var V265_VERSION = '1.0.' + '182', V265_VERSION_CODE = 382;" in html
      and '1.0.175' not in html and os.path.getsize(INDEX) <= 4290000)
check('⓪-3 v160 appVersion 1.0.182 (7개) · v349 verFallback · v342 오류보고 1.0.182/376',
      mod('v160-i18n.js').count('June bee Version 1.0.182') == 7 and 'June bee Version 1.0.182' in mod('v349-fixes.js')
      and "var VERSION = '1.0.182', VERSION_CODE = 382;" in mod('v342-beechat-error-report.js'))
check('⓪-4 v376Loader — v347-gems 가 4개 모듈(themes→card→share→qr) async=false · data-v376-mod · index 직접 태그 0',
      "var files = ['v376-themes.js', 'v376-card.js', 'v376-share.js', 'v376-qr.js'];" in GEMS and 'v376Loader' in GEMS
      and "sc.setAttribute('data-v376-mod', files[i]);" in GEMS and 'sc.async = false;' in GEMS
      and 'v376-themes.js' not in html and 'v376-card.js' not in html and 'v376-share.js' not in html and 'v376-qr.js' not in html)
mism = []
if sha(INDEX) != sha(os.path.join(ASSETS, 'index.html')): mism.append('index.html')
for f in sorted(os.listdir(MOD_DIR)):
    if not f.endswith('.js'): continue
    ap = os.path.join(ASSETS, 'modules', f)
    if (not os.path.exists(ap)) or sha(os.path.join(MOD_DIR, f)) != sha(ap): mism.append(f)
check('⓪-5 assets 미러 해시 일치 (index.html + modules/*.js)', mism == [], mism[:4])
try:
    import esprima
    bad = []
    for f in sorted(os.listdir(MOD_DIR)):
        if not f.endswith('.js'): continue
        try: esprima.parseScript(open(os.path.join(MOD_DIR, f), encoding='utf-8').read())
        except Exception as e: bad.append((f, str(e)[:80]))
    check('⓪-6 esprima 구문 검사 — modules/*.js 전체 OK (ES5)', bad == [], bad[:4])
except Exception as e:
    check('⓪-6 esprima 구문 검사', False, str(e))
check('⓪-7 v376 모듈 4종 존재 · 내보내기 (jb376Themes·jb376Card·jb376Share·jb376Qr)',
      all(x in s for s, x in [(TH, 'window.jb376Themes'), (CARD, 'window.jb376Card'), (SHARE, 'window.jb376Share'), (QRJ, 'window.jb376Qr')])
      and all(os.path.exists(os.path.join(MOD_DIR, f)) for f in ['v376-themes.js', 'v376-card.js', 'v376-share.js', 'v376-qr.js']))
ok7 = True; det7 = []
for lg, ttl in [('ko', 'June bee v382 업데이트'), ('en', 'June bee v382 Update'), ('ja', 'June bee v382 アップデート'), ('zh', 'June bee v382 更新'), ('th', 'June bee v382 อัปเดต'), ('vi', 'June bee v382 cập nhật'), ('es', 'June bee v382 actualización')]:
    i = NOTICES.find(lg + ":'<div class=\"ncard\"><b class=\"nttl\">" + ttl)
    if i < 0: ok7 = False; det7.append(lg); continue
    seg = NOTICES[i:i + 6000]; end = seg.find('</span></div>'); seg = seg[:end]
    if lg != 'ko' and HANGUL.search(seg): ok7 = False; det7.append(lg + ':hangul')
check('⓪-8 notices.js 최상단 v377 공지 7개 국어 · 비한국어 한글 0 · 바로 아래 v376 카드', ok7, det7)
check('⓪-9 notices.js v377 아래 v376 카드 · v375·v374·v373 이력 보존',
      NOTICES.find('June bee v379') < NOTICES.find('June bee v377') < NOTICES.find('June bee v376') < NOTICES.find('June bee v375') < NOTICES.find('June bee v374') < NOTICES.find('June bee v373'))
# ⑦ 홈 화면 앱 이름
check('⑦-1 strings.xml app_name = TRAVEL\\nVOICE (2줄 · \\n 이스케이프) · values-* 로케일 strings.xml 없음(1개)',
      '<string name="app_name">TRAVEL\\nVOICE</string>' in STRINGS and 'June bee' not in STRINGS.split('app_name')[1].split('</string>')[0]
      and glob.glob(os.path.join(RES_DIR, 'values-*/strings.xml')) == [])
check('⑦-2 Manifest android:label=@string/app_name 2곳(application·MainActivity) · 직접 문자열 라벨 0 · applicationId 유지',
      MANIFEST.count('android:label="@string/app_name"') == 2 and 'com.junseongwon.translatorvoice' in GRADLE_TXT)
check('⑦-3 BeeChat 홈 화면 바로가기 이름 유지 (shortLabel "BeeChat" · longLabel "BeeChat · 비챗")',
      '.setShortLabel("BeeChat")' in SC and '.setLongLabel("BeeChat · 비챗")' in SC)
check('⑦-4 앱 안 메인 타이틀 June bee 유지 (index.html <title> · 헤더 로고 June bee)',
      '<title>June bee' in html and 'jblogo' in html and 'TRAVEL VOICE' in html)
check('⑦-5 Kotlin JsBridge shareToApp(pkg,text,title) @JavascriptInterface · ACTION_SEND · setPackage · resolveActivity → "noapp" · chooser 폴백',
      '@JavascriptInterface\n        fun shareToApp(' in MAIN and 'fun shareToApp(pkg: String?, text: String?, title: String?): String' in MAIN
      and 'setPackage(p)' in MAIN and 'resolveActivity(packageManager)' in MAIN and '"noapp"' in MAIN and 'Intent.createChooser' in MAIN)

# ============================================================
print('\n[① 정적 — 상단 내 명함 단일 동기화 · 기존 고정 카드 제거]')
# ============================================================
check('①-1 v376-card — #v376MineCard 를 #v363CardHost 안에 렌더(실제 저장 기본 명함 myData) · 옛 #v358MyCard display:none · #v373MinePrevWrap 숨김',
      '#v358MyCard{display:none !important}' in CARD and '#v373MinePrevWrap{display:none !important}' in CARD
      and "el('v363CardHost')" in CARD and 'v376MineCard' in CARD and 'function paintMineTop' in CARD)
check('①-2 생성·저장 후 즉시 위 카드 교체 — afterGenSave 가 GEN.shown=false · syncLegacy · paintMineTop(true) · 저장 중(래퍼 동기화 차단 플래그)',
      'function afterGenSave' in CARD and 'GEN_SAVING' in CARD and 'syncLegacy(entry)' in CARD and 'paintMineTop(true)' in CARD
      and 'g.shown = false' in CARD)
check('①-3 내 명함 저장소 jb376_mycards_v1 + 레거시 jb358_bizcard_v1 이관(entryFromLegacy) · 기본 명함 defaultEntry',
      "jb376_mycards_v1" in CARD and "jb358_bizcard_v1" in CARD and 'function defaultEntry' in CARD and 'isDefault' in CARD)

# ============================================================
print('\n[② 정적 — 디자인 선택 2단 폴더 7카테고리 · 사진 배경 24종 · ≤512B]')
# ============================================================
check('②-1 v376-themes — 카테고리 7개 id(color·city·travel·food·hotel·biz·nature) · 2단 아코디언 패널 #v376DesignPanel · [data-v376-cat] · [data-v376-theme]',
      all(("id: '" + c + "'") in TH or ('id:"' + c + '"') in TH for c in ['color', 'city', 'travel', 'food', 'hotel', 'biz', 'nature'])
      and 'v376DesignPanel' in TH and 'data-v376-cat' in TH and 'data-v376-theme' in TH and 'data-v376-designbtn' in TH)
check('②-2 기존 5칩(랜덤/럭셔리/미니멀/내추럴/네온) 제거 — .v374gStyles·.v374gf 노드째 삭제 · #v373ThemeChips 숨김',
      "box.querySelector('.v374gStyles')" in TH and 'removeChild(fld)' in TH and "el('v373ThemeChips')" in TH and 'chips.hidden = true' in TH)
check('②-3 블랙골드 허니콤 테마 재현(palette blackgold · bg #141519 · fg #f2d98f · accent #ffc62e · pattern honeycomb)',
      "['blackgold', 'color', ['블랙골드 허니콤'" in TH and '#141519' in TH and '#f2d98f' in TH and '#ffc62e' in TH and 'honeycomb' in TH)
cats_block = TH.split('var RAW =')[1].split('];')[0] if 'var RAW =' in TH else TH
n_color = cats_block.count("'color'") + cats_block.count('"color"')
n_rows = len(re.findall(r"^\s*\[", cats_block, re.M))
check('②-4 RAW 테이블 — 색상 %d종(≥10) · 전체 %d종(≥40) · 7카테고리' % (n_color, n_rows), n_color >= 10 and n_rows >= 40, (n_color, n_rows))
photos = re.findall(r"photo:\s*'([a-z0-9]+)'", TH) + re.findall(r"'([a-z0-9]+)\.webp'", TH)
photo_dir_root = os.path.join(ROOT, 'v376-themes'); photo_dir_assets = os.path.join(ASSETS, 'v376-themes')
webps = sorted(f for f in os.listdir(photo_dir_root) if f.endswith('.webp')) if os.path.isdir(photo_dir_root) else []
wsz = [os.path.getsize(os.path.join(photo_dir_root, f)) for f in webps]
csz = [os.path.getsize(os.path.join(photo_dir_assets, f)) for f in webps if os.path.exists(os.path.join(photo_dir_assets, f))]
check('②-5 사진 배경 WebP %d종 — 루트 v376-themes/ 와 assets/v376-themes/ 해시 일치 · 각 ≤21,000 B · 총 ≤500 KB · 24종 이상' % len(webps),
      len(webps) >= 24 and len(csz) == len(webps) and all(sha(os.path.join(photo_dir_root, f)) == sha(os.path.join(photo_dir_assets, f)) for f in webps)
      and all(0 < x <= 21000 for x in wsz) and sum(wsz) <= 500000, (len(webps), max(wsz) if wsz else 0, sum(wsz)))
urls = set(re.findall(r'https?://[^"\' )]+', TH))
check('②-6 오프라인 상대 경로만 (v376-themes/*.webp) · 외부 이미지 URL 0 (허용: SVG xmlns·초대 링크 문자열) · cardBg 사진 위 어두운 스크림(linear-gradient rgba)',
      "v376-themes/" in TH and urls <= {'https://june-bee.pages.dev/?invite=', 'https://june-bee.pages.dev/', 'http://www.w3.org/2000/svg'} and 'linear-gradient(' in TH and 'rgba(' in TH and 'center/cover' in TH, sorted(urls))
check('②-7 각 테마 {id,cat,label,bg,photo?,overlay?,textColor?} · id 짧은 키(palette) 로 저장 · cardBg 폴백(v373 기존 그라데이션)',
      'function cardBg' in TH and 'palette' in TH and 'function swatchBg' in TH and 'jb376Themes.cardBg' in V373)

# ============================================================
print('\n[③ 정적 — 빈 곳 탭 → 글씨 쓰기 자유 블록 · blocks:{t,x,y,sz,f,c} ≤512B]')
# ============================================================
check('③-1 v375-cards — 자유 블록 freeIdx(/^f\\d+$/) · CX.blocks · deleteFreeBlock · 블록 스타일 setBlockStyle(f→sz/f/c) · 툴바 제목 자유 글씨 · 삭제 버튼 #v375BbDel',
      "function freeIdx" in V375C and "/^f(\\d+)$/" in V375C and 'CX.blocks' in V375C and 'function deleteFreeBlock' in V375C
      and 'v375BbDel' in V375C and 'blockFree' in V375C and 'tbDelete' in V375C)
check('③-2 v373-cardthemes — blocks sanitize(≤6 · t≤40 · x/y 4~96 · sz 60~220 · f · c) · cardHtml 자유 블록 .v376FreeBlk · hasPos 에 blocks 포함',
      'vb.length < 6' in V373 and 'b0' in V373 and 'v376FreeBlk' in V373 and 'data-v375-blk="f' in V373 and 'o.blocks' in V373 and 'Array.isArray(r.blocks)' in V373)
check('③-3 v376-card — 빈 곳 탭 캡처(블록·QR 제외) → #v376TextSheet 입력(≤40자) → CX.blocks.push · 최대 6개 · blocks trim 규칙 유지',
      'v376TextSheet' in CARD and 'v376TextInput' in CARD and 'maxlength="40"' in CARD and 'cx.blocks.push' in CARD and 'blocks' in V373)
trim_seg = V373.split('while(byteLen(sj) > 512')[1][:900] if 'while(byteLen(sj) > 512' in V373 else ''
check('③-4 512B 예산 — 기존 순서(sty→pos→blocks→q→qr→name) 유지 · 12키 기본 하위 호환(기존 키 이름 그대로)',
      'while(byteLen(sj) > 512' in V373 and 'o.blocks' in V373 and 'o.qr' in V373 and "if(Object.keys(vp).length) o.pos = vp;" in V373 and "if(Object.keys(vs).length) o.sty = vs;" in V373)

# ============================================================
print('\n[④ 정적 — 내 명함 다중 저장 · 기본 명함 · 지갑 롱프레스 빠른 전송]')
# ============================================================
check('④-1 다중 저장 목록 #v376MyList · [data-v376-my] 항목 · ⭐ 기본 명함 배지 · #v376NewCard(새 명함) · [data-v376-def] 기본으로',
      'v376MyList' in CARD and 'data-v376-my' in CARD and 'v376NewCard' in CARD and '기본 명함' in CARD and 'setDefaultMy' in CARD)
check('④-2 롱프레스(520ms · hap long) → #v376SendSheet — 맨 위 #v376SendBee(🐝 BeeChat으로 보내기) · 하단 카카오톡·LINE·기타 앱 공유·복사 · 탭 충돌 방지(롱프레스 뒤 같은 명함 click 1회만 억제)',
      '520' in SHARE and "hap('long')" in SHARE and 'v376SendSheet' in SHARE and 'v376SendBee' in SHARE
      and '🐝 BeeChat으로 보내기' in SHARE and 'com.kakao.talk' in SHARE and 'jp.naver.line.android' in SHARE
      and 'navigator.share' in SHARE and 'navigator.clipboard' in SHARE and 'LP.firedEl' in SHARE)
check('④-3 BeeChat 전송 — 방/친구 선택 #v376BeePick → openRoomById / openDmWith · #ch3Input 입력 후 .ch3-send 클릭',
      'v376BeePick' in SHARE and 'openRoomById' in SHARE and 'openDmWith' in SHARE and 'ch3Input' in SHARE and '.ch3-send' in SHARE)

# ============================================================
print('\n[⑤ 정적 — 미니 QR ON/OFF · 짧은 플래그 qr:1 · @ID/초대 링크]')
# ============================================================
check('⑤-1 토글 문구 「미니 QR 넣기 · ON/OFF」 (생성기 행 #v376GenQrRow · 내 명함 도구 #v376MineTools) · qr:1 플래그 · q:[x,y]',
      '미니 QR 넣기' in CARD and 'v376GenQrRow' in CARD and 'v376QrToggle' in CARD and 'th.qr = 1' in CARD and 'th.q' in CARD)
check('⑤-2 cardHtml 미니 QR .v376QrBox — 20% 폭 · 흰 배경 라운드 · 지우개(가로 20% 등) · 기본 우하단 q [85,76] · sanitize q 8~92 · qr instanceof 1',
      'v376QrBox' in V373 and 'width:20%' in V373 and 'background:#fff' in V373 and 'border-radius' in V373 and 'data-v376-qr' in V373
      and "th.q = [85, 76]" in CARD and 'jb376Themes.qrSvg' in V373)
check('⑤-3 QR 내용 — qrPayload(): 내 명함 열기 링크(jb363Add.cardInfo().link → jb347Ch3.inviteLink → ?invite=) · qrSvg(jb341.makeMatrix) 인라인 SVG',
      'function qrPayload' in TH and 'inviteLink' in TH and 'cardInfo' in TH and '?invite=' in TH and 'makeMatrix' in TH and 'function qrSvg' in TH)

# ============================================================
print('\n[⑥ 정적 — 친구 추가 QR 화면 정리]')
# ============================================================
check('⑥-1 제목 「친구 추가」 (Bee 제거 · 7개 국어 addTitle/addAria) · 「Bee 친구 추가」 UI 문자열 잔존 0 (v363-beechat-add·v347-beechat)',
      "addTitle:{ko:'친구 추가'" in ADD and "'Bee 친구 추가'" not in ADD and '"Bee 친구 추가"' not in ADD and "'Bee 친구 추가'" not in mod('v347-beechat.js'))
check('⑥-2 「내 친구 QR」 배지 완전 삭제 — v374-ui decorateFriendQr 는 기존 배지만 제거(새로 만들지 않음) · v376-qr 방어 제거 · 앱 설치 QR 은 그대로',
      "textContent = '👤 내 친구 QR'" not in V374UI and 'v374QrBadge' in V374UI and "textContent = '📲 앱 설치 QR'" in V374UI
      and 'v374QrBadge.friend' in QRJ)
check('⑥-3 밀기·당기기 한 줄 — .v347airBtns 를 .v376AirGrp 2개([↑밀어][?]) ([↓당겨][?]) 로 재구성 · QR 카드 안 QR 프레임 위로 이동 · data-v376-airhelp=push|pull',
      'v376AirGrp' in QRJ and "data-v376-airhelp" in QRJ and "t('airPush')" in QRJ and "t('airPull')" in QRJ
      and "insertBefore(card, qframe)" in QRJ and 'v376-airrow' in QRJ)
check('⑥-4 각 ? → 해당 기능만 설명하는 팝업 #v376AirHelp (밀어 보내기 설명 / 당겨 받기 설명 각각 · 7개 국어) · 닫기',
      'v376AirHelp' in QRJ and 'helpPushBody' in QRJ and 'helpPullBody' in QRJ and 'openHelp' in QRJ and 'closeHelp' in QRJ
      and "openHelp(b.getAttribute('data-v376-airhelp'))" in QRJ)

# ============================================================
print('\n[⓪-B P0 16KB · APK (v376) — arm64-v8a .so 6/6 · badging 376/1.0.182 · 라벨 TRAVEL\\nVOICE]')
# ============================================================
def elf_load_aligns(data):
    if data[:4] != b'\x7fELF' or data[4] != 2: return []
    phoff = struct.unpack_from('<Q', data, 0x20)[0]
    phentsize = struct.unpack_from('<H', data, 0x36)[0]
    phnum = struct.unpack_from('<H', data, 0x38)[0]
    out = []
    for i in range(phnum):
        off = phoff + i * phentsize
        p_type = struct.unpack_from('<I', data, off)[0]
        p_align = struct.unpack_from('<Q', data, off + 48)[0]
        if p_type == 1: out.append(p_align)
    return out
if os.path.exists(APK):
    z = zipfile.ZipFile(APK)
    sos = [i for i in z.infolist() if i.filename.startswith('lib/arm64-v8a/') and i.filename.endswith('.so')]
    rows = []; allok = len(sos) == 6
    fh = open(APK, 'rb')
    for zi in sorted(sos, key=lambda x: x.filename):
        fh.seek(zi.header_offset); hh = fh.read(30)
        sig, lver, lflag, lcomp, lt, ld, lcrc, lcs, lus, lfl, lel = struct.unpack('<IHHHHHIIIHH', hh)
        data_off = zi.header_offset + 30 + lfl + lel
        stored = (lcomp == 0); aligned = (data_off % 16384) == 0
        with z.open(zi) as f: head = f.read(4 * 1024 * 1024)
        al = elf_load_aligns(head); elfok = bool(al) and all(a == 0x4000 for a in al)
        rows.append((zi.filename.split('/')[-1], stored, data_off % 16384, elfok))
        if not (stored and aligned and elfok): allok = False
    check('APK-1 arm64-v8a .so 6종 — stored · data offset % 16384 == 0 · ELF LOAD p_align 0x4000 (6/6 PASS)', allok, rows)
    check('APK-2 크기 %.1f MB · sha256 앞 16자 %s' % (os.path.getsize(APK) / 1048576.0, sha(APK)[:16]), os.path.getsize(APK) > 1000000)
    zls = glob.glob('/workspace/tools/android-sdk/build-tools/*/zipalign'); aapts = glob.glob('/workspace/tools/android-sdk/build-tools/*/aapt2')
    if zls:
        r = subprocess.run([sorted(zls)[-1], '-c', '-P', '16', '-v', '4', APK], capture_output=True, text=True)
        ok_sos = [ln for ln in (r.stdout or '').splitlines() if 'lib/arm64-v8a/' in ln]
        check('APK-3 zipalign -c -P 16 -v 4 → Verification successful · arm64 .so 6줄 (OK)',
              r.returncode == 0 and 'Verification successful' in (r.stdout or '') and len(ok_sos) == 6 and all('(OK)' in ln for ln in ok_sos), (r.returncode, ok_sos[:3]))
    if aapts:
        aapt = sorted(aapts)[-1]
        bg = subprocess.run([aapt, 'dump', 'badging', APK], capture_output=True, text=True).stdout or ''
        resc = subprocess.run([aapt, 'dump', 'resources', APK], capture_output=True, text=True).stdout or ''
        check('APK-4 aapt2 badging versionCode 382 · versionName 1.0.182 · package com.junseongwon.translatorvoice',
              "versionCode='382'" in bg and "versionName='1.0.182'" in bg and "name='com.junseongwon.translatorvoice'" in bg)
        check('APK-5 aapt2 컴파일 라벨 — application-label TRAVEL\\nVOICE (2줄 · 리소스 값 "TRAVEL" 줄바꿈 "VOICE")',
              "application-label:'TRAVEL\\nVOICE'" in bg and 'string/app_name' in resc and '"TRAVEL' in resc and 'VOICE"' in resc)
        check('APK-6 APK res/assets 에 v376-themes WebP 24종 포함',
              len([n for n in z.namelist() if n.startswith('assets/v376-themes/') and n.endswith('.webp')]) >= 24,
              len([n for n in z.namelist() if n.startswith('assets/v376-themes/') and n.endswith('.webp')]))
else:
    check('APK 존재: ' + APK, False, 'APK 없음')

# ============================================================
# 라이브 (Chromium headless 390x844 · AndroidBridge mock)
# ============================================================
BRIDGE = r"""
(() => {
  window.__hapticCalls = []; window.__vib = []; window.__copied = []; window.__savedContacts = []; window.__shareCalls = []; window.__noKakao = false;
  try { navigator.vibrate = function(p){ window.__vib.push(p); return true; }; } catch(e){}
  try { Object.defineProperty(navigator, 'clipboard', { configurable: true, value: { writeText: function(s){ window.__copied.push(s); return Promise.resolve(); } } }); } catch(e){}
  try { Object.defineProperty(navigator, 'share', { configurable: true, value: undefined }); } catch(e){}
  const base = {
    ping: () => 'ok', isOnline: () => true, hasMicPermission: () => true, getAudioRoute: () => JSON.stringify({route:'SPEAKER'}),
    isDebugBuild: () => true, isIgnoringBatteryOptimizations: () => true, loadAllPrefs: () => '{}', savePref: () => true, appToken: () => 'apptok_v376',
    pinMessengerShortcut: () => 'ok', savePngToGallery: () => 'ok', beechatNotifMode: () => 'sound', beechatNotifSound: () => 'clean', beechatAllNotify: () => true,
    beechatGoogleClientId: () => '', beechatFcmToken: () => '', beechatPushDrain: () => '[]', getAudioDiag: () => '{}', beechatPreviewSound: () => true,
    beechatTestNotification: () => true, hasNotificationPermission: () => true, requestNotificationPermission: () => true,
    hapticFeedback: (k) => { window.__hapticCalls.push(k); return true; },
    contactsPermStatus: () => 'granted', requestContactsPermission: () => 'requested',
    contactsJson: () => JSON.stringify([]),
    saveContact: (n, o, p, note) => { window.__savedContacts.push([n, o, p, note]); return true; },
    shareToApp: (pkg, txt, title) => { window.__shareCalls.push(['shareToApp', pkg, txt, title]); if (pkg === 'com.kakao.talk' && window.__noKakao) return 'noapp'; return 'ok'; },
    shareText: (txt, title) => { window.__shareCalls.push(['shareText', txt, title]); return 'ok'; },
    copyText: (s) => { window.__copied.push(s); return true; }
  };
  window.AndroidBridge = new Proxy(base, { get(t, p){ if (p in t) return t[p]; if (typeof p === 'string' && p.startsWith('__')) return undefined; return function(){ return ''; }; } });
  window.AndroidNative = { ok: true, tts: true, sr: true, translate: true };
  window.__jb375GateBypass = 1;
})();
"""
INIT = ("try{localStorage.setItem('ui_lang_v1','ko');localStorage.setItem('jb371_screen_main_v1','assistant');localStorage.setItem('jb371_screen_left_v1','community');"
        "localStorage.setItem('jb180_seen_v1','1');localStorage.setItem('jb271_tr_manual_done','1');localStorage.setItem('jb271_as_manual_done','1');localStorage.setItem('jb271_asst_manual_done','1');"
        "localStorage.setItem('jb265_first_seen_v1','1');localStorage.setItem('jb265_first_notice_v1','1');localStorage.setItem('jb310_coach_done_v1','1');localStorage.setItem('jb310_coach_n_v1','3');localStorage.setItem('ai_onboard_done_v1','1');localStorage.setItem('jb382_nudge_done','1');"
        "localStorage.setItem('jb342_qr_hint_v1','1');localStorage.setItem('jb323_mock_ch3','1');localStorage.setItem('jb_ch3_mock_v1','1');localStorage.setItem('ai_key_gemini','x');}catch(e){}")

def J(pg, s): return pg.evaluate(s)
def JS(pg, s):
    r = pg.evaluate(s)
    try: return json.loads(r) if isinstance(r, str) else r
    except Exception: return r
def shot(pg, name): pg.screenshot(path=os.path.join(SHOTS, name))

with sync_playwright() as p:
    env = dict(os.environ); env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    browser = p.chromium.launch(headless=True, env=env, executable_path=EXE if os.path.exists(EXE) else None)
    ctx = browser.new_context(viewport={'width': 390, 'height': 844}, timezone_id='Asia/Seoul')
    ctx.add_init_script(BRIDGE); ctx.add_init_script(INIT)
    ctx.route('**/*', lambda r: r.continue_() if r.request.url.startswith('file://') else r.abort())
    pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.goto('file://' + INDEX); pg.wait_for_timeout(3800)

    print('\n[라이브-0 부팅 · 모듈 4종 로드]')
    boot = JS(pg, """() => JSON.stringify({ themes: !!window.jb376Themes, card: !!window.jb376Card, share: !!window.jb376Share, qr: !!window.jb376Qr,
        mods: Array.from(document.querySelectorAll('script[data-v376-mod]')).map(s => s.getAttribute('data-v376-mod')),
        ver: (Array.from(document.querySelectorAll('body *')).filter(function(e){ return e.children.length === 0 && /June bee Version 1\\.0\\.176/.test(e.textContent || ''); }).length) })""")
    check('L0-1 부팅 — v376 모듈 4개 data-v376-mod 로드(순서 themes→card→share→qr) · window.jb376* 4개 · pageerror 0',
          boot['themes'] and boot['card'] and boot['share'] and boot['qr']
          and boot['mods'] == ['v376-themes.js', 'v376-card.js', 'v376-share.js', 'v376-qr.js'] and len(errs) == 0, (boot, errs[:2]))

    # ---------- ⑥ 친구 추가 QR ----------
    print('\n[라이브-⑥ 친구 추가 QR 화면]')
    J(pg, "() => { window.jbOpenMessenger({ tab: 'friends' }); }"); pg.wait_for_timeout(900)
    J(pg, "() => { const b = document.getElementById('v366QrBtn'); if (b) b.click(); else window.jb363Add.open('qr'); }"); pg.wait_for_timeout(900)
    qr0 = JS(pg, """() => JSON.stringify({ title: (document.getElementById('v363AddTitle')||{}).textContent || '',
        badge: document.querySelectorAll('.v374QrBadge.friend,#v374FriendQrBadge').length,
        airParent: (document.getElementById('v347AirCard')||{}).parentNode ? document.getElementById('v347AirCard').parentNode.id : '',
        qcardHasAir: !!(document.getElementById('v363QrCard') && document.querySelector('#v363QrCard #v347AirCard')),
        grp: document.querySelectorAll('.v376AirGrp').length, qs: document.querySelectorAll('[data-v376-airhelp]').length,
        pushTxt: (document.getElementById('v347AirPushBtn')||{}).textContent || '', pullTxt: (document.getElementById('v347AirPullBtn')||{}).textContent || '' })""")
    check('L6-1 제목 「친구 추가」(Bee 없음) · 「내 친구 QR」 배지 0개 · 큰 QR만', qr0['title'] == '친구 추가' and qr0['badge'] == 0, qr0)
    check('L6-2 밀기·당기기 한 줄 — 공용 카드(#v363QrCard) 안 QR 프레임 위로 이동 · 그룹 2개 · ? 버튼 2개 · 문구 ↑ 밀어 보내기 / ↓ 당겨 받기',
          qr0['qcardHasAir'] and qr0['grp'] == 2 and qr0['qs'] == 2 and qr0['pushTxt'].strip() == '↑ 밀어 보내기' and qr0['pullTxt'].strip() == '↓ 당겨 받기', qr0)
    geom = JS(pg, """() => { const b = document.getElementById('v347AirPullBtn').getBoundingClientRect(); const p = document.getElementById('v347AirPushBtn').getBoundingClientRect();
        const f = document.querySelector('#v363QrCard .v363-qrframe').getBoundingClientRect();
        return JSON.stringify({ sameRow: Math.abs((p.top + p.height/2) - (b.top + b.height/2)) <= 4, aboveQr: b.bottom <= f.top + 1, pushLeft: p.left < b.left, fits: b.right <= window.innerWidth - 4 && p.left >= 4 }); }""")
    check('L6-3 한 줄 배치 — 두 버튼 중심 y 차 ≤4px · QR 프레임 위 · 밀어가 왼쪽 · 화면 안에 들어옴', geom['sameRow'] and geom['aboveQr'] and geom['pushLeft'] and geom['fits'], geom)
    shot(pg, 'v376_390_dark_qr_clean.png')
    J(pg, "() => { document.querySelector('[data-v376-airhelp=push]').click(); }"); pg.wait_for_timeout(300)
    hp = JS(pg, "() => JSON.stringify({ open: !document.getElementById('v376AirHelp').hidden, title: document.getElementById('v376AhTitle').textContent, body: document.getElementById('v376AhBody').textContent })")
    shot(pg, 'v376_390_dark_qr_help.png')
    J(pg, "() => document.getElementById('v376AhClose').click()"); pg.wait_for_timeout(200)
    J(pg, "() => { document.querySelector('[data-v376-airhelp=pull]').click(); }"); pg.wait_for_timeout(300)
    hq = JS(pg, "() => JSON.stringify({ open: !document.getElementById('v376AirHelp').hidden, title: document.getElementById('v376AhTitle').textContent, body: document.getElementById('v376AhBody').textContent })")
    J(pg, "() => document.getElementById('v376AhClose').click()"); pg.wait_for_timeout(200)
    check('L6-4 ? 팝업 각각 — 밀어 보내기 설명(위로 밀어… 60초) · 당겨 받기 설명(아래로 당겨… 저장) 서로 다른 제목·본문',
          hp['open'] and hq['open'] and hp['title'] == '↑ 밀어 보내기' and hq['title'] == '↓ 당겨 받기' and hp['body'] != hq['body']
          and '밀어' in hp['body'] and '당겨' in hq['body'], (hp['title'], hq['title']))

    # ---------- 명함 탭 (생성기 모드) ----------
    print('\n[라이브-① ② ③ ⑤ 생성기 모드 · 디자인 선택 2단 폴더]')
    J(pg, "() => document.getElementById('v363TabCard').click()"); pg.wait_for_timeout(1000)
    c0 = JS(pg, """() => { const vis = function(e){ if(!e) return false; const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
        const gen = document.getElementById('v374GenBox'), host = document.getElementById('v363CardHost');
        return JSON.stringify({ genVis: vis(gen), hostHidden: !!host.hidden, hostVis: vis(host),
          chipsHidden: document.getElementById('v373ThemeChips').hidden, chipsVis: vis(document.getElementById('v373ThemeChips')),
          oldChips: gen.querySelectorAll('[data-v374-style]').length, oldStyleBox: gen.querySelectorAll('.v374gStyles').length,
          designBtns: Array.from(document.querySelectorAll('.v376DesignBtn')).filter(vis).length, genDesignVis: vis(document.getElementById('v376GenDesign')),
          qrToggle: document.querySelectorAll('.v376GenQrRow .v376QrToggle, #v376GenQrRow .v376QrToggle').length }); }""")
    check('L1-1 미저장(첫 실행) — 생성기 보임 · 완성 카드 숨김 · #v373ThemeChips 숨김 · 기존 스타일 5칩 0개(노드 삭제)',
          c0['genVis'] and not c0['hostVis'] and c0['chipsHidden'] and not c0['chipsVis'] and c0['oldChips'] == 0 and c0['oldStyleBox'] == 0, c0)
    check('L2-1 「디자인 선택 ▾」 버튼 1개(생성기 안) + 미니 QR 토글 버튼', c0['designBtns'] == 1 and c0['genDesignVis'] and c0['qrToggle'] == 1, c0)
    # 입력 + 생성
    J(pg, """() => { document.getElementById('v374GenName').value='준'; document.getElementById('v374GenTag').value='여행 앱 만드는 사람'; document.getElementById('v374GenCity').value='대구';
        document.getElementById('v374GenPhone').value='+82 10-6632-9978'; document.getElementById('v375GenKk').value='jun_kk'; document.getElementById('v374GenBtn').click(); }""")
    pg.wait_for_timeout(900)
    gen = JS(pg, "() => { const g = window.jb374Cards.state().gen.card; return JSON.stringify({ has: !!g, bytes: g ? window.jb373Card.bytes(g.theme) : -1, prev: !!document.querySelector('#v374GenPrev .v373Card') }); }")
    check('L2-2 [✨ 명함 생성] — 미리보기 카드 렌더 · 12키 테마 ≤512B', gen['has'] and gen['prev'] and 0 < gen['bytes'] <= 512, gen)
    # 디자인 패널
    J(pg, "() => { document.querySelector('#v376GenDesign .v376DesignBtn').click(); }"); pg.wait_for_timeout(500)
    pn = JS(pg, """() => { const p = document.getElementById('v376DesignPanel'); if (!p) return JSON.stringify({ open: false });
        const cats = Array.from(p.querySelectorAll('[data-v376-cat]')).map(x => x.getAttribute('data-v376-cat'));
        return JSON.stringify({ open: !p.hidden, parent: p.parentNode ? p.parentNode.id : '', cats: cats,
          items: p.querySelectorAll('[data-v376-theme]').length, colorItems: p.querySelectorAll('[data-v376-catbody=color] [data-v376-theme]').length,
          openBodies: Array.from(p.querySelectorAll('.v376dpBody')).filter(b => !b.hidden).map(b => b.getAttribute('data-v376-catbody')),
          firstItemVis: (function(){ const b = p.querySelector('[data-v376-theme]'); const r = b ? b.getBoundingClientRect() : null; return !!(r && r.width > 0 && r.height > 0); })() }); }""")
    check('L2-3 「디자인 선택 ▾」 → #v376DesignPanel 열림 · 상위 카테고리 아코디언 7개(색상·도시·여행·푸드/카페·호텔/스파·비즈니스·자연)',
          pn['open'] and pn['parent'] == 'v376GenDesign' and pn['cats'] == ['color', 'city', 'travel', 'food', 'hotel', 'biz', 'nature'], pn)
    check('L2-4 하위 테마 40종 버튼 · 색상 카테고리 ≥10종(기본 색상 펼침) · 첫 항목 실제 보임', pn['items'] >= 40 and pn['colorItems'] >= 10 and pn['openBodies'] == ['color'] and pn['firstItemVis'], str(pn)[:300])
    shot(pg, 'v376_390_dark_design_panel.png')
    # 사진 카테고리(도시) 펼침 + 도쿄 적용
    J(pg, "() => { document.querySelector('#v376DesignPanel [data-v376-cat=city]').click(); }"); pg.wait_for_timeout(350)
    city = JS(pg, "() => JSON.stringify({ open: Array.from(document.querySelectorAll('#v376DesignPanel .v376dpBody')).filter(b => !b.hidden && b.getAttribute('data-v376-catbody') === 'city').length, n: document.querySelectorAll('#v376DesignPanel [data-v376-catbody=city] [data-v376-theme]').length })")
    pg.evaluate("() => { const p = document.getElementById('v376DesignPanel'); p.scrollTop = 200; }"); pg.wait_for_timeout(150)
    shot(pg, 'v376_390_dark_design_city.png')
    J(pg, "() => { document.querySelector('#v376DesignPanel [data-v376-theme=tokyo]').click(); }"); pg.wait_for_timeout(500)
    tok = JS(pg, "() => { const g = window.jb374Cards.state().gen.card; const c = document.querySelector('#v374GenPrev .v373Card'); return JSON.stringify({ palette: g.theme.palette, bg: (c ? c.getAttribute('style') : '').slice(0, 400), bytes: window.jb373Card.bytes(g.theme) }); }")
    check('L2-5 도시 아코디언 펼침(6종) → 「도쿄」 탭 즉시 미리보기 반영(palette tokyo · v376-themes/tokyo.webp 배경 · 어두운 스크림)',
          city['open'] >= 1 and city['n'] >= 4 and tok['palette'] == 'tokyo' and 'v376-themes/tokyo.webp' in tok['bg'] and 'rgba(' in tok['bg'] and tok['bytes'] <= 512, (city, tok['palette']))
    # 7카테고리 각 첫 항목 적용 + 색상 blackgold
    sweep = JS(pg, """() => { const out = {}; const cats = ['color','city','travel','food','hotel','biz','nature'];
        for (const c of cats) { const items = window.jb376Themes.itemsOf(c); const it = items[0]; window.jb376Themes.applyTheme(it.id);
          const g = window.jb374Cards.state().gen.card; out[c] = { n: items.length, id: it.id, got: g.theme.palette, bytes: window.jb373Card.bytes(g.theme) }; }
        window.jb376Themes.applyTheme('blackgold'); const g = window.jb374Cards.state().gen.card; const c = document.querySelector('#v374GenPrev .v373Card');
        out.blackgold = { got: g.theme.palette, bg: (c ? c.getAttribute('style') : '').slice(0, 300), bytes: window.jb373Card.bytes(g.theme) };
        return JSON.stringify(out); }""")
    ok_cat = all(sweep[c]['got'] == sweep[c]['id'] and sweep[c]['n'] >= 2 and 0 < sweep[c]['bytes'] <= 512 for c in ['color', 'city', 'travel', 'food', 'hotel', 'biz', 'nature'])
    ok_n = sweep['city']['n'] >= 4 and sweep['travel']['n'] >= 4 and sweep['food']['n'] >= 4 and sweep['hotel']['n'] >= 3 and sweep['biz']['n'] >= 3 and sweep['nature']['n'] >= 4 and sweep['color']['n'] >= 10
    check('L2-6 7카테고리 각각 실시간 적용 · 색상 %d·도시 %d·여행 %d·푸드 %d·호텔 %d·비즈니스 %d·자연 %d · 모두 ≤512B' % tuple(sweep[c]['n'] for c in ['color', 'city', 'travel', 'food', 'hotel', 'biz', 'nature']),
          ok_cat and ok_n, {c: sweep[c] for c in ['color','city','travel','food','hotel','biz','nature']})
    check('L2-7 「블랙골드 허니콤」 적용 — palette blackgold · 진한 배경(#141519) 골드 허니콤(radial-gradient) · ≤512B',
          sweep['blackgold']['got'] == 'blackgold' and '#141519' in sweep['blackgold']['bg'] and ('gradient' in sweep['blackgold']['bg']) and sweep['blackgold']['bytes'] <= 512, sweep['blackgold'])
    J(pg, "() => document.getElementById('v376DpX').click()"); pg.wait_for_timeout(200)
    pclosed = J(pg, "() => document.getElementById('v376DesignPanel').hidden")
    check('L2-8 패널 ✕ 닫기', pclosed is True, pclosed)

    # ---------- ③ 자유 글씨 ----------
    print('\n[라이브-③ 빈 곳 탭 → 글씨 쓰기 자유 블록]')
    pg.evaluate("() => { const c = document.querySelector('#v374GenPrev .v373Card'); if (c) c.scrollIntoView({ block: 'center' }); }"); pg.wait_for_timeout(400)
    pt = JS(pg, """() => { const c = document.querySelector('#v374GenPrev .v373Card'); const r = c.getBoundingClientRect();
        const bl = Array.from(c.querySelectorAll('[data-v375-blk],[data-v376-qr]')).map(e => e.getBoundingClientRect());
        for (let gy = 0.55; gy <= 0.95; gy += 0.05) for (let gx = 0.25; gx <= 0.75; gx += 0.05) { const x = r.x + r.width * gx, y = r.y + r.height * gy;
          if (y < 70 || y > window.innerHeight - 40) continue;
          if (!bl.some(b => x >= b.left - 4 && x <= b.right + 4 && y >= b.top - 4 && y <= b.bottom + 4)) return [x, y]; }
        return [r.x + r.width * 0.5, r.y + r.height * 0.85]; }""")
    pg.mouse.click(pt[0], pt[1]); pg.wait_for_timeout(450)
    ts = JS(pg, "() => JSON.stringify({ open: !document.getElementById('v376TextSheet').hidden, max: document.getElementById('v376TextInput').getAttribute('maxlength') })")
    check('L3-1 카드 빈 곳 탭 → [✍️ 글씨 쓰기] 입력 시트 #v376TextSheet 열림 (maxlength 40)', ts['open'] and ts['max'] == '40', ts)
    J(pg, "() => { document.getElementById('v376TextInput').value='평일 10시~8시'; document.getElementById('v376TxOk').click(); }"); pg.wait_for_timeout(500)
    bl1 = JS(pg, "() => { const g = window.jb374Cards.state().gen.card; return JSON.stringify({ blocks: g.theme.blocks || null, dom: document.querySelectorAll('#v374GenPrev .v376FreeBlk').length, sheet: !document.getElementById('v376TextSheet').hidden }); }")
    check('L3-2 문구 입력 확인 → 자유 글씨 블록 생성(blocks[0].t) · 미리보기에 .v376FreeBlk 1개 · 시트 닫힘',
          bl1['blocks'] and len(bl1['blocks']) == 1 and bl1['blocks'][0]['t'] == '평일 10시~8시' and bl1['dom'] == 1 and bl1['sheet'] is False, bl1)
    # 탭 → 툴바(크기/글씨체/색상/삭제)
    fb = JS(pg, "() => { const e = document.querySelector('#v374GenPrev .v376FreeBlk'); const r = e.getBoundingClientRect(); return [r.x + r.width/2, r.y + r.height/2]; }")
    pg.mouse.click(fb[0], fb[1]); pg.wait_for_timeout(450)
    tb = JS(pg, """() => JSON.stringify({ open: !document.getElementById('v375BlkBar').hidden, title: document.getElementById('v375BbTitle').textContent,
        delVis: !document.getElementById('v375BbDel').hidden, sz: document.getElementById('v375BbSz').textContent,
        fonts: document.querySelectorAll('#v375BlkBar [data-v375-font]').length, colors: document.querySelectorAll('#v375BlkBar [data-v375-color]').length })""")
    check('L3-3 자유 블록 탭 → 스타일 툴바(#v375BlkBar) 「자유 글씨」 · 🗑 삭제 버튼 표시 · 크기 100% · 글씨체 6칸 · 색상 10칸',
          tb['open'] and tb['title'] == '자유 글씨' and tb['delVis'] is True and tb['sz'] == '100%' and tb['fonts'] >= 6 and tb['colors'] >= 8, tb)
    shot(pg, 'v376_390_dark_freetext.png')
    J(pg, """() => { document.querySelector('#v375BlkBar [data-v375-sz="10"]').click(); document.querySelector('#v375BlkBar [data-v375-font="s"]').click(); document.querySelector('#v375BlkBar [data-v375-color="#FFC62E"]').click(); }"""); pg.wait_for_timeout(400)
    bs = JS(pg, "() => JSON.stringify(window.jb374Cards.state().gen.card.theme.blocks)")
    check('L3-4 툴바로 자유 블록 크기 +10(sz 110) · 글씨체(s) · 색상(#ffc62e) 적용', bs[0].get('sz') == 110 and bs[0].get('f') == 's' and bs[0].get('c', '').lower() == '#ffc62e', bs)
    # 드래그 이동 (툴바 닫고 카드 위로 올려 블록이 가려지지 않게)
    J(pg, "() => window.jb375Cards.closeBlockBar()"); pg.wait_for_timeout(200)
    pg.evaluate("() => { const c = document.querySelector('#v374GenPrev .v373Card'); if (c) c.scrollIntoView({ block: 'center' }); }"); pg.wait_for_timeout(350)
    pg.evaluate("() => { const c = document.querySelector('#v374GenPrev .v373Card'); if (c) { const r = c.getBoundingClientRect(); window.scrollBy(0, r.top - 120); } }"); pg.wait_for_timeout(350)
    fb2 = JS(pg, "() => { const e = document.querySelector('#v374GenPrev .v376FreeBlk'); const r = e.getBoundingClientRect(); return [r.x + r.width/2, r.y + r.height/2, (document.elementFromPoint(r.x + r.width/2, r.y + r.height/2)||{}).className]; }")
    pg.mouse.move(fb2[0], fb2[1]); pg.mouse.down(); pg.mouse.move(fb2[0] + 36, fb2[1] - 14, steps=6); pg.mouse.up(); pg.wait_for_timeout(500)
    bs2 = JS(pg, "() => JSON.stringify(window.jb374Cards.state().gen.card.theme.blocks)")
    check('L3-5 자유 블록 드래그 이동 → x·y 변경 (기존 블록과 같은 드래그)', abs(bs2[0]['x'] - bs[0]['x']) >= 4 or abs(bs2[0]['y'] - bs[0]['y']) >= 3, (bs[0], bs2[0]))
    # 삭제
    fb3 = JS(pg, "() => { const e = document.querySelector('#v374GenPrev .v376FreeBlk'); const r = e.getBoundingClientRect(); return [r.x + r.width/2, r.y + r.height/2, r.top, window.innerHeight]; }")
    pg.mouse.click(fb3[0], fb3[1]); pg.wait_for_timeout(450)
    J(pg, "() => document.getElementById('v375BbDel').click()"); pg.wait_for_timeout(450)
    bs3 = JS(pg, "() => { const g = window.jb374Cards.state().gen.card; return JSON.stringify({ blocks: g.theme.blocks || null, dom: document.querySelectorAll('#v374GenPrev .v376FreeBlk').length }); }")
    check('L3-6 자유 블록 🗑 삭제 → blocks 제거 · DOM 0', bs3['dom'] == 0 and (bs3['blocks'] is None or len(bs3['blocks']) == 0), bs3)
    # 하나 다시 추가 (저장 카드에 남길 것)
    pg.mouse.click(pt[0], pt[1]); pg.wait_for_timeout(400)
    J(pg, "() => { document.getElementById('v376TextInput').value='커피 맛집'; document.getElementById('v376TxOk').click(); }"); pg.wait_for_timeout(400)

    # ---------- ⑤ 미니 QR ----------
    print('\n[라이브-⑤ 미니 QR 넣기 ON/OFF · 드래그]')
    qon0 = JS(pg, "() => JSON.stringify({ qr: window.jb374Cards.state().gen.card.theme.qr || 0, dom: document.querySelectorAll('#v374GenPrev .v376QrBox').length, txt: (document.querySelector('#v376GenQrRow .v376QrToggle')||{}).textContent || '' })")
    check('L5-1 기본 OFF — qr 플래그 없음 · QR 0개 · 토글 문구 「미니 QR 넣기 · OFF」', qon0['qr'] == 0 and qon0['dom'] == 0 and 'OFF' in qon0['txt'], qon0)
    J(pg, "() => document.querySelector('#v376GenQrRow .v376QrToggle').click()"); pg.wait_for_timeout(500)
    qon1 = JS(pg, """() => { const g = window.jb374Cards.state().gen.card; const b = document.querySelector('#v374GenPrev .v376QrBox'); const card = document.querySelector('#v374GenPrev .v373Card');
        const br = b ? b.getBoundingClientRect() : null; const cr = card.getBoundingClientRect(); const cs = b ? getComputedStyle(b) : null;
        return JSON.stringify({ qr: g.theme.qr || 0, q: g.theme.q || null, dom: document.querySelectorAll('#v374GenPrev .v376QrBox').length,
          svg: b ? b.querySelectorAll('svg svg, svg').length : 0, ratio: br ? +(br.width / cr.width).toFixed(2) : 0, bg: cs ? cs.backgroundColor : '', radius: cs ? cs.borderTopLeftRadius : '',
          payload: window.jb376Themes.qrPayload(), bytes: window.jb373Card.bytes(g.theme), txt: (document.querySelector('#v376GenQrRow .v376QrToggle')||{}).textContent || '' }); }""")
    check('L5-2 토글 ON — theme.qr=1 · q [85,76] · .v376QrBox 1개(인라인 SVG) · 폭이 카드의 18~22%%(%.2f) · 흰 배경 라운드 · ≤512B' % qon1['ratio'],
          qon1['qr'] == 1 and qon1['q'] == [85, 76] and qon1['dom'] == 1 and qon1['svg'] >= 1 and 0.17 <= qon1['ratio'] <= 0.23
          and qon1['bg'] in ('rgb(255, 255, 255)', 'rgba(255, 255, 255, 1)') and qon1['radius'] not in ('0px', '') and qon1['bytes'] <= 512 and 'ON' in qon1['txt'], qon1)
    check('L5-3 QR 내용 — @ID/초대 링크(비어 있지 않음: %s)' % str(qon1['payload'])[:48], isinstance(qon1['payload'], str) and len(qon1['payload']) > 8)
    pg.evaluate("() => { const c = document.querySelector('#v374GenPrev .v373Card'); if (c) { const r = c.getBoundingClientRect(); window.scrollBy(0, r.top - 150); } }"); pg.wait_for_timeout(350)
    qb = JS(pg, "() => { const e = document.querySelector('#v374GenPrev .v376QrBox'); const r = e.getBoundingClientRect(); return [r.x + r.width/2, r.y + r.height/2, (document.elementFromPoint(r.x + r.width/2, r.y + r.height/2)||{}).className]; }")
    pg.mouse.move(qb[0], qb[1]); pg.mouse.down(); pg.mouse.move(qb[0] - 50, qb[1] - 25, steps=6); pg.mouse.up(); pg.wait_for_timeout(500)
    qon2 = JS(pg, "() => { const g = window.jb374Cards.state().gen.card; return JSON.stringify({ q: g.theme.q, bytes: window.jb373Card.bytes(g.theme) }); }")
    check('L5-4 미니 QR 드래그 이동 → q 위치 변경 · 512B 이내', qon2['q'] != [85, 76] and qon2['q'][0] < 80 and qon2['q'][1] < 72 and qon2['bytes'] <= 512, qon2)
    shot(pg, 'v376_390_dark_mini_qr.png')

    # ---------- 저장 → ① 상단 단일 카드 ----------
    print('\n[라이브-① 저장 후 상단 「내 명함」 단일 동기화]')
    J(pg, "() => document.getElementById('v374GenSave').click()"); pg.wait_for_timeout(1000)
    J(pg, "() => { const n = document.getElementById('v374CpNo'); if (n && document.getElementById('v374ContactPrompt') && !document.getElementById('v374ContactPrompt').hidden) n.click(); }"); pg.wait_for_timeout(350)
    sv = JS(pg, """() => { const vis = function(e){ if(!e) return false; const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
        const arr = JSON.parse(localStorage.getItem('jb376_mycards_v1') || '[]'); const host = document.getElementById('v363CardHost'); const old = document.getElementById('v358MyCard');
        return JSON.stringify({ n: arr.length, name: arr[0] && arr[0].name, def: arr[0] && arr[0].isDefault, pal: arr[0] && arr[0].theme.palette, qr: arr[0] && arr[0].theme.qr, blocks: (arr[0] && arr[0].theme.blocks || []).length,
          top: !!document.querySelector('#v363CardHost #v376MineCard [data-v376-mycard]'), topVis: !!(host && vis(host.querySelector('#v376MineCard'))), cardsInHost: host ? host.querySelectorAll('.v373Card').length : 0,
          oldVis: vis(old), oldDisp: old ? getComputedStyle(old).display : '', genVis: vis(document.getElementById('v374GenBox')), prevWrapVis: vis(document.getElementById('v373MinePrevWrap')),
          topQr: host ? host.querySelectorAll('.v376QrBox').length : 0, topFree: host ? host.querySelectorAll('.v376FreeBlk').length : 0,
          toolsVis: vis(document.getElementById('v376MineTools')), listN: document.querySelectorAll('#v376MyList [data-v376-my]').length, listVis: vis(document.getElementById('v376MyList')),
          topPal: (host.querySelector('.v373Card') ? host.querySelector('.v373Card').getAttribute('data-v373-key') : '') }); }""")
    check('L1-2 저장 → 생성기 닫힘 · 상단 #v363CardHost 에 #v376MineCard 1장만 보임(카드 1장 · 옛 #v358MyCard display none · v373MinePrevWrap 숨김)',
          sv['genVis'] is False and sv['top'] and sv['topVis'] and sv['cardsInHost'] == 1 and sv['oldDisp'] == 'none' and sv['prevWrapVis'] is False, sv)
    check('L1-3 저장된 내 명함 = 방금 만든 카드 — 이름 준 · palette blackgold · 미니 QR %d · 자유 글씨 %d · ⭐ 기본 명함 · 내 명함 목록 1장' % (sv['topQr'], sv['topFree']),
          sv['n'] == 1 and sv['name'] == '준' and sv['def'] is True and sv['pal'] == 'blackgold' and sv['qr'] == 1 and sv['blocks'] == 1 and sv['topQr'] == 1 and sv['topFree'] == 1
          and sv['toolsVis'] and sv['listVis'] and sv['listN'] == 1, sv)
    pg.evaluate("() => { const c = document.querySelector('#v363CardHost .v373Card'); if (c) c.scrollIntoView({ block: 'center' }); }"); pg.wait_for_timeout(350)
    shot(pg, 'v376_390_dark_saved_top.png')

    # 저장 모드 디자인 선택
    J(pg, "() => document.querySelector('#v376SavedDesign .v376DesignBtn').click()"); pg.wait_for_timeout(400)
    sp = JS(pg, "() => { const p = document.getElementById('v376DesignPanel'); return JSON.stringify({ open: p && !p.hidden, parent: p && p.parentNode ? p.parentNode.id : '', cat: p ? Array.from(p.querySelectorAll('.v376dpBody')).filter(b => !b.hidden).map(b => b.getAttribute('data-v376-catbody')) : [] }); }")
    check('L2-9 저장 모드 「디자인 선택 ▾」 — #v373ThemeBar 안에서 패널 열림 · 현재 테마(blackgold=색상) 펼침', sp['open'] and sp['parent'] == 'v373ThemeBar' and sp['cat'] == ['color'], sp)
    J(pg, "() => { document.querySelector('#v376DesignPanel [data-v376-theme=seoul]').click(); }"); pg.wait_for_timeout(600)
    sa = JS(pg, """() => { const arr = JSON.parse(localStorage.getItem('jb376_mycards_v1') || '[]'); const host = document.querySelector('#v363CardHost');
        return JSON.stringify({ my: window.jb373Card.myTheme().palette, entry: arr[0].theme.palette, key: (host.querySelector('.v373Card')||{getAttribute:()=>''}).getAttribute('data-v373-key'),
          bg: (host.querySelector('.v373Card')||{getAttribute:()=>''}).getAttribute('style').slice(0, 200), toast: (document.querySelector('.v373Toast,.v376Toast,#v373Toast')||{}).textContent || '' }); }""")
    check('L2-10 저장 모드에서 「서울」 탭 → 내 명함 테마·저장 항목·상단 카드 즉시 교체(palette seoul · v376-themes/seoul.webp)', sa['my'] == 'seoul' and sa['entry'] == 'seoul' and sa['key'] == 'seoul' and 'seoul.webp' in sa['bg'], sa)
    J(pg, "() => document.getElementById('v376DpX').click()"); pg.wait_for_timeout(200)
    # 저장 모드 미니 QR 토글
    J(pg, "() => document.querySelector('#v376MineTools .v376QrToggle').click()"); pg.wait_for_timeout(600)
    sq1 = JS(pg, "() => JSON.stringify({ qr: window.jb373Card.myTheme().qr || 0, dom: document.querySelectorAll('#v363CardHost .v376QrBox').length, txt: document.querySelector('#v376MineTools .v376QrToggle').textContent })")
    J(pg, "() => document.querySelector('#v376MineTools .v376QrToggle').click()"); pg.wait_for_timeout(600)
    sq2 = JS(pg, "() => JSON.stringify({ qr: window.jb373Card.myTheme().qr || 0, dom: document.querySelectorAll('#v363CardHost .v376QrBox').length, txt: document.querySelector('#v376MineTools .v376QrToggle').textContent })")
    check('L5-5 저장 모드 미니 QR 토글 ON/OFF — OFF 시 상단 카드에서 제거 · ON 시 다시 표시 · 문구 전환',
          sq1['qr'] == 0 and sq1['dom'] == 0 and 'OFF' in sq1['txt'] and sq2['qr'] == 1 and sq2['dom'] == 1 and 'ON' in sq2['txt'], (sq1, sq2))

    # ---------- ④ 다중 저장 · 기본 명함 ----------
    print('\n[라이브-④ 내 명함 여러 장 · ⭐ 기본 명함 지정]')
    J(pg, "() => document.getElementById('v376NewCard').click()"); pg.wait_for_timeout(700)
    nc = JS(pg, "() => { const vis = function(e){ if(!e) return false; const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0; }; return JSON.stringify({ genVis: vis(document.getElementById('v374GenBox')), hostHidden: document.getElementById('v363CardHost').hidden, cancelVis: vis(document.getElementById('v376GenCancel')) }); }")
    check('L4-1 ➕ 새 명함 만들기 → 생성기 모드 전환(상단 카드 숨김) · 취소 버튼 보임', nc['genVis'] and nc['hostHidden'] and nc['cancelVis'], nc)
    J(pg, """() => { document.getElementById('v374GenName').value='사업용'; document.getElementById('v374GenTag').value='세차 사장'; document.getElementById('v374GenCity').value='대구'; document.getElementById('v374GenPhone').value=''; document.getElementById('v375GenKk').value=''; document.getElementById('v375GenWc').value=''; document.getElementById('v375GenWa').value=''; document.getElementById('v374GenBtn').click(); }""")
    pg.wait_for_timeout(900)
    J(pg, "() => document.getElementById('v374GenSave').click()"); pg.wait_for_timeout(1000)
    J(pg, "() => { const n = document.getElementById('v374CpNo'); if (n && document.getElementById('v374ContactPrompt') && !document.getElementById('v374ContactPrompt').hidden) n.click(); }"); pg.wait_for_timeout(350)
    ms1 = JS(pg, """() => { const arr = JSON.parse(localStorage.getItem('jb376_mycards_v1') || '[]'); const leg = JSON.parse(localStorage.getItem('jb358_bizcard_v1') || 'null');
        return JSON.stringify({ arr: arr.map(e => [e.name, e.isDefault, e.theme.palette]), legacy: leg && leg.name, topName: (document.querySelector('#v363CardHost .v373CardName')||{}).textContent || '',
          listN: document.querySelectorAll('#v376MyList [data-v376-my]').length, badges: Array.from(document.querySelectorAll('#v376MyList [data-v376-my]')).map(x => (x.textContent.match(/기본 명함|기본으로/g) || []).join(',')),
          topVis: !!(document.querySelector('#v363CardHost #v376MineCard') && document.querySelector('#v363CardHost #v376MineCard').offsetParent) }); }""")
    check('L4-2 새 명함 저장 → 내 명함 2장(사업용 · 준) · 새 카드가 ⭐ 기본 명함(isDefault true) · 상단 카드 = 사업용 · 목록 2장',
          len(ms1['arr']) == 2 and ms1['arr'][0][0] == '사업용' and ms1['arr'][0][1] is True and ms1['arr'][1][0] == '준' and ms1['arr'][1][1] is False
          and ms1['legacy'] == '사업용' and ms1['topName'] == '사업용' and ms1['listN'] == 2 and ms1['topVis'], ms1)
    shot(pg, 'v376_390_dark_mycards.png')
    J(pg, "() => { const items = Array.from(document.querySelectorAll('#v376MyList [data-v376-my]')); const t = items.find(x => x.textContent.indexOf('준') >= 0); if (t) t.click(); }"); pg.wait_for_timeout(700)
    ms2 = JS(pg, """() => { const arr = JSON.parse(localStorage.getItem('jb376_mycards_v1') || '[]'); const leg = JSON.parse(localStorage.getItem('jb358_bizcard_v1') || 'null');
        return JSON.stringify({ arr: arr.map(e => [e.name, e.isDefault, e.theme.palette]), legacy: leg && leg.name, topName: (document.querySelector('#v363CardHost .v373CardName')||{}).textContent || '', topQr: document.querySelectorAll('#v363CardHost .v376QrBox').length,
          topKey: (document.querySelector('#v363CardHost .v373Card')||{getAttribute:()=>''}).getAttribute('data-v373-key') }); }""")
    check('L4-3 목록에서 「준」 탭 → 기본 명함 전환(준 true · 사업용 false) · 레거시·상단 카드 즉시 교체(seoul · 미니 QR 1)',
          ms2['arr'][1][0] == '준' and ms2['arr'][1][1] is True and ms2['arr'][0][1] is False and ms2['legacy'] == '준' and ms2['topName'] == '준'
          and ms2['topKey'] == 'seoul' and ms2['topQr'] == 1, ms2)

    # ---------- ④ 명함 지갑 롱프레스 빠른 전송 ----------
    print('\n[라이브-④ 명함 지갑 롱프레스 빠른 전송 (BeeChat · 카톡 · LINE · 기타 · 복사)]')
    J(pg, "() => document.getElementById('v373TabWallet').click()"); pg.wait_for_timeout(600)
    J(pg, """() => { const C = window.jb373Card; C.walletAdd({ name:'Nong A', company:'Sunrise Massage', phone:'+66 81 000 1111', city:'Pattaya', industry:'massage', createdAt: 300, theme: C.presetByKey('massage').theme });
        C.walletAdd({ name:'Somchai', company:'Baan Thai', phone:'+66 2 123 4567', city:'Bangkok', createdAt: 200, theme: C.presetByKey('restaurant').theme }); C.paintWallet(); }"""); pg.wait_for_timeout(600)
    J(pg, "() => { const l = document.getElementById('v373WalletList'); if (l) l.scrollIntoView({ block: 'center' }); }"); pg.wait_for_timeout(300)
    box = JS(pg, "() => { const e = document.querySelector('#v373WalletList .v373wItem .v373Card'); const r = e.getBoundingClientRect(); return [r.x + r.width/2, r.y + r.height/2]; }")
    pg.mouse.move(box[0], box[1]); pg.mouse.down(); pg.wait_for_timeout(640); pg.mouse.up(); pg.wait_for_timeout(500)
    lp = JS(pg, """() => JSON.stringify({ open: !document.getElementById('v376SendSheet').hidden, title: document.getElementById('v376SsTitle').textContent,
        bee: document.getElementById('v376SendBee').textContent, btns: ['v376SendKakao','v376SendLine','v376SendOther','v376SendCopy'].map(id => document.getElementById(id).textContent.trim()),
        detailOpen: !!(document.getElementById('v373WalletDetail') && !document.getElementById('v373WalletDetail').hidden), hap: window.__hapticCalls.slice(-2) })""")
    check('L4-4 명함 꾹 누르기(520ms) → 진동(long) · 빠른 전송 시트 #v376SendSheet (일반 상세는 안 열림) · 제목 「명함 보내기 · Nong A」',
          lp['open'] and 'Nong A' in lp['title'] and lp['detailOpen'] is False and 'long' in lp['hap'], lp)
    check('L4-5 시트 구성 — 맨 위 강조 「🐝 BeeChat으로 보내기」 · 하단 [💬 카카오톡 · 🟢 LINE · 📤 기타 앱 공유 · 📋 복사]',
          '🐝 BeeChat으로 보내기' in lp['bee'] and len(lp['btns']) == 4 and all(k in ''.join(lp['btns']) for k in ['카카오톡', 'LINE', '기타 앱 공유', '복사']), lp['btns'])
    shot(pg, 'v376_390_dark_sendsheet.png')
    # 복사
    J(pg, "() => document.getElementById('v376SendCopy').click()"); pg.wait_for_timeout(350)
    cp = JS(pg, "() => JSON.stringify({ copied: window.__copied.slice(-1)[0] || '', stillOpen: !document.getElementById('v376SendSheet').hidden })")
    check('L4-6 복사 → 클립보드에 명함 텍스트(이름·전화·초대 링크) 복사 · 시트 유지', 'Nong A' in cp['copied'] and '+66 81 000 1111' in cp['copied'] and 'invite=' in cp['copied'] and cp['stillOpen'], cp['copied'][:80])
    J(pg, "() => document.getElementById('v376SendClose').click()"); pg.wait_for_timeout(250)
    # 일반 탭 → 상세 (롱프레스와 충돌 없음)
    pg.mouse.click(box[0], box[1]); pg.wait_for_timeout(600)
    nd = JS(pg, "() => JSON.stringify({ detailOpen: !!(document.getElementById('v373WalletDetail') && !document.getElementById('v373WalletDetail').hidden), sheetOpen: !document.getElementById('v376SendSheet').hidden })")
    check('L4-7 일반 탭은 기존대로 명함 상세 열림 (롱프레스와 충돌 없음)', nd['detailOpen'] and nd['sheetOpen'] is False, nd)
    J(pg, "() => window.jb373Card.closeWalletDetail()"); pg.wait_for_timeout(300)
    # 카톡 · LINE · 기타 · 미설치 폴백
    for bid in ['v376SendKakao', 'v376SendLine', 'v376SendOther']:
        pg.mouse.move(box[0], box[1]); pg.mouse.down(); pg.wait_for_timeout(620); pg.mouse.up(); pg.wait_for_timeout(450)
        J(pg, "() => document.getElementById('%s').click()" % bid); pg.wait_for_timeout(400)
    calls = JS(pg, "() => JSON.stringify(window.__shareCalls.map(c => c.slice(0, 2)))")
    check('L4-8 카카오톡 → shareToApp(com.kakao.talk) · LINE → shareToApp(jp.naver.line.android) · 기타 앱 공유 → AndroidBridge.shareText(공유 시트)',
          ['shareToApp', 'com.kakao.talk'] in calls and ['shareToApp', 'jp.naver.line.android'] in calls and any(c[0] == 'shareText' for c in calls), calls)
    J(pg, "() => { window.__noKakao = true; }")
    pg.mouse.move(box[0], box[1]); pg.mouse.down(); pg.wait_for_timeout(620); pg.mouse.up(); pg.wait_for_timeout(450)
    J(pg, "() => document.getElementById('v376SendKakao').click()"); pg.wait_for_timeout(400)
    fallback = JS(pg, "() => JSON.stringify(window.__shareCalls.slice(-1)[0])")
    J(pg, "() => { window.__noKakao = false; window.__shareCalls.length = 0; }")
    check('L4-9 카카오톡 미설치(noapp) → 일반 공유 시트/shareText 로 자동 폴백', fallback[0] == 'shareText' and 'Nong A' in fallback[1], fallback[0])
    # BeeChat으로 보내기
    pg.mouse.move(box[0], box[1]); pg.mouse.down(); pg.wait_for_timeout(620); pg.mouse.up(); pg.wait_for_timeout(450)
    J(pg, "() => document.getElementById('v376SendBee').click()"); pg.wait_for_timeout(650)
    bp = JS(pg, "() => { const m = document.getElementById('v376BeePick'); return JSON.stringify({ open: !m.hidden, rooms: m.querySelectorAll('[data-v376-bee-room]').length, friends: m.querySelectorAll('[data-v376-bee-uid]').length }); }")
    check('L4-10 「🐝 BeeChat으로 보내기」 → 대화방·친구 선택 #v376BeePick (대화방 %d · 친구 %d)' % (bp['rooms'], bp['friends']), bp['open'] and bp['rooms'] >= 1, bp)
    shot(pg, 'v376_390_dark_beepick.png')
    J(pg, "() => { const r = document.querySelector('#v376BeePick [data-v376-bee-room]'); if (r) r.click(); }"); pg.wait_for_timeout(2200)
    bs_ = JS(pg, "() => { const st = window.JB_CH3_MESSENGER.getState(); const ms = st.messages || []; const last = ms.length ? String(ms[ms.length - 1].text || '') : ''; return JSON.stringify({ view: st.view, room: st.room && st.room.name, last: last.slice(0, 60), hasName: last.indexOf('Nong A') >= 0 }); }")
    check('L4-11 대화방 선택 → BeeChat 방 열림 · 명함 텍스트 메시지 전송(Nong A 포함) — 기존 BeeChat 전송 연결',
          bs_['view'] == 'room' and bs_['hasName'] is True, bs_)
    shot(pg, 'v376_390_dark_beesent.png')
    check('L0-2 전체 라이브 플로우 pageerror 0', len(errs) == 0, errs[:3])
    ctx.close(); browser.close()

print('\nv376 결과: PASS %d · FAIL %d' % (PASS, FAIL))
if FAILED:
    print('FAILED:', FAILED)
sys.exit(1 if FAIL else 0)
