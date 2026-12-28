#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v388 검사 — June bee v388 (1.0.188 / versionCode 388) · 59~65번 메이슨리 · 광고 · 영상
  ① 65번 — 예약 홈 지그재그(메이슨리) 2열 + 제휴·광고 카드(가게 1개일 때도 1장 · 4~6개마다 · 좌우 번갈아 · 1/N 자동·수동 · [보러가기] · 제휴/광고 라벨)
  ② 63번 — 2열 카드 둥근 모서리(16px) · 좌하단 반투명 지역 배지(rgba(0,0,0,.45) · 999px)
  ③ 62번 — 예약 탭 상단 「말로 해 보세요」 바(#v383MicHint) 제거 · 진입/복귀 시 GET /shops 재조회 · ↻ 새로고침 버튼
  ④ 61번 — [일반 모드 | 오너 모드] 탭바 data-no-swipe · 좌우 스와이프 차단(v377-swipe · v374-ui)
  ⑤ 60번 — 상세 사진 슬라이더 자동 넘김(Ken Burns · 진행 바 · 점 · 터치 일시정지/재개) · 대표 사진(cover) 첫 장/썸네일
  ⑥ 59·64번 — 사진 최대 5장 다중 선택 · 대표 사진 선택 · GIF 원본 유지(3MB) · 짧은 MP4(5MB·15초) · 홍보 영상 링크(유튜브/쇼츠 공식 플레이어 · 릴스 보기 버튼) + 안내 문구 2종
  ⑦ 360px · 다크 모드 · pageerror 0 · links.html 무변경 · 미러 해시 · esprima · 공지 7개 국어
  실행: LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v388_qa_masonry_ad_media.py
"""
import base64, hashlib, io, json, os, re, subprocess, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MOD_DIR = os.path.join(ROOT, 'modules')
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android/app/src/main/assets')
SHOTS = '/workspace/work/v388-shots'
FX = os.path.join(SHOTS, '_fx')
os.makedirs(FX, exist_ok=True)
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]')
EMOJI = re.compile('[\U0001F000-\U0001FAFF\u2600-\u26FF\u2700-\u27BF\uFE0F\u200D]')
BASE_COMMIT = '1e5dd4462098f0ec0e3e5c8ed9dd1de656317149'   # origin/wip-v387
MAIN_SHAS = ['8816a9d273f3e31dc88e9f7811593aa7c8b7c9dd',   # v386 머지 기준
             'de922755807085f670104af4704b1180ff6306ef']   # v387 머지(1e5dd44) + v387 QA 갱신 기준

PASS = 0; FAIL = 0; FAILED = []
def check(name, cond, detail=''):
    global PASS, FAIL
    if cond:
        PASS += 1; print('  OK   ' + name)
    else:
        FAIL += 1; FAILED.append(name); print('  FAIL ' + name + ('   ' + str(detail)[:1200] if detail != '' else ''))
def mod(f): return open(os.path.join(MOD_DIR, f), encoding='utf-8').read()
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()

html = open(INDEX, encoding='utf-8').read()
NOTICES = mod('notices.js'); GEMS = mod('v347-gems.js'); V381 = mod('v381-booking.js')
V385B = mod('v385-booking.js'); V386B = mod('v386-booking-ui.js'); V386E = mod('v386-editor.js')
V383 = mod('v383-ai-chat.js'); V377S = mod('v377-swipe.js'); V374U = mod('v374-ui.js')
V388X = mod('v388-booking-extra.js')
V160 = mod('v160-i18n.js'); V349 = mod('v349-fixes.js'); V342 = mod('v342-beechat-error-report.js')
GRADLE_TXT = open(os.path.join(ROOT, 'android/app/build.gradle.kts'), encoding='utf-8').read()
MAIN_KT = open(os.path.join(ROOT, 'android/app/src/main/java/com/junseongwon/translatorvoice/MainActivity.kt'), encoding='utf-8').read()

NOTE_SHORT = '프레임 없이 앱 안에서 깔끔하게 자동 반복 재생돼요! 15초·5MB 이하 MP4(720p 권장) 또는 2~3MB 이하 GIF만 올릴 수 있어요.'
NOTE_LINK = '긴 홍보 영상은 유튜브·쇼츠·인스타 릴스 링크로 올려 주세요! 유튜브·쇼츠는 앱 안 공식 플레이어로 바로 재생되고, 릴스는 보기 버튼으로 열려요.'

# ============================================================
print('\n[⓪ 버전 1.0.188 / 388 · 미러 · esprima · 로더 · 공지 · links.html · 정적]')
# ============================================================
check('⓪-1 build.gradle.kts versionCode 388 · versionName "1.0.188" · useLegacyPackaging = false',
      re.search(r'versionCode\s*=\s*388\b', GRADLE_TXT) is not None and 'versionName = "1.0.188"' in GRADLE_TXT
      and 'useLegacyPackaging = false' in GRADLE_TXT)
idx_bytes = os.path.getsize(INDEX)
check('⓪-2 index.html 버전 — 1.0.188 푸터 2곳 · V265_VERSION 188/388 · ver 폴백 188 · 1.0.187 0 · 용량 ≤ 4,300,000 B (%d B) · v388 인라인 코드 없음' % idx_bytes,
      html.count('June bee Version 1.0.188') == 2 and "var V265_VERSION = '1.0.' + '188', V265_VERSION_CODE = 388;" in html
      and "if(!ver) ver = '1.0.' + '188';" in html and '1.0.187' not in html and idx_bytes <= 4300000
      and 'v388-booking-extra' not in html and 'v388Extra' not in html)
check('⓪-3 v160 appVersion 1.0.188 (7개) · v349 verFallback 1.0.188 (7개) · v342 오류보고 1.0.188/388',
      V160.count('June bee Version 1.0.188') == 7 and V349.count('June bee Version 1.0.188') == 7
      and "var VERSION = '1.0.188', VERSION_CODE = 388;" in V342)
check('⓪-4 v388 모듈 존재 · v388-loader(v347-gems · files [\'v388-booking-extra.js\'] · async=false · data-v388-mod · version 388 · jb388Extra)',
      os.path.exists(os.path.join(MOD_DIR, 'v388-booking-extra.js')) and 'v388Loader' in GEMS and "['v388-booking-extra.js']" in GEMS
      and "sc.setAttribute('data-v388-mod', files[i]);" in GEMS and 'var VERSION = 388;' in V388X and 'window.jb388Extra' in V388X)
mism = []
for f in ['index.html'] + ['modules/' + x for x in sorted(os.listdir(ASSETS + '/modules')) if x.endswith('.js')]:
    rp = os.path.join(ROOT, f); ap = os.path.join(ASSETS, f)
    if not os.path.exists(ap) or not os.path.exists(rp) or sha(rp) != sha(ap): mism.append(f)
check('⓪-5 assets 미러 해시 일치 (index.html + modules/*.js · v388-booking-extra.js 포함)', mism == [] and os.path.exists(ASSETS + '/modules/v388-booking-extra.js'), mism[:4])
try:
    import esprima
    bad_syn = []
    for f in sorted(os.listdir(MOD_DIR)):
        if not f.endswith('.js'): continue
        try: esprima.parseScript(open(os.path.join(MOD_DIR, f), encoding='utf-8').read())
        except Exception as e:
            bad_syn.append((f, str(e)[:80]))
    check('⓪-6 esprima ES5 구문 검사 — modules/*.js 전체 OK', bad_syn == [], bad_syn[:4])
except Exception as e:
    check('⓪-6 esprima ES5 구문 검사', False, str(e))
mb = re.search(r"noticeBody:\s*\{(.*)\}\s*;\s*\n", NOTICES, re.S)
ok7 = True; det7 = []
ttls = [('ko', 'June bee v388 업데이트'), ('en', 'June bee v388 Update'), ('ja', 'June bee v388 アップデート'),
        ('zh', 'June bee v388 更新'), ('th', 'June bee v388 อัปเดต'), ('vi', 'June bee v388 cập nhật'), ('es', 'June bee v388 actualización')]
for lg, ttl in ttls:
    mm = re.search(r"(?<![\w])" + lg + r":'((?:[^'\\]|\\.)*)'", mb.group(1), re.S) if mb else None
    if not mm or not mm.group(1).startswith('<div class="ncard"><b class="nttl">' + ttl + '</b>'):
        ok7 = False; det7.append(lg + ':top'); continue
    head = mm.group(1).split('</div>', 1)[0]
    first_card = mm.group(1).split('</div>', 1)[0]
    if EMOJI.search(first_card): ok7 = False; det7.append(lg + ':emoji')
    if lg != 'ko' and HANGUL.search(head): ok7 = False; det7.append(lg + ':hangul')
    body_first = mm.group(1).split('</span></div>', 1)[0]
    if lg != 'ko' and HANGUL.search(body_first): ok7 = False; det7.append(lg + ':body-hangul')
    if not mm.group(1).split('</div>', 1)[1].startswith('<div class="ncard"><b class="nttl">June bee v387'):
        ok7 = False; det7.append(lg + ':2nd')
check('⓪-7 notices.js 최상단 v388 공지 7개 국어 · 이모지 0 · 비한국어 한글 0(제목·본문) · 바로 아래 v387 카드', ok7, det7)
mko = re.search(r"(?<![\w])ko:'((?:[^'\\]|\\.)*)'", mb.group(1), re.S) if mb else None
nb = mko.group(1) if mko else ''
check('⓪-8 v388 한국어 공지 핵심 항목 (지그재그(메이슨리) · 제휴·광고 카드 · 보러가기 · 말로 해 보세요 · 새로고침 · 최대 5장 · 대표 사진 · 쇼츠처럼 자동 · GIF · MP4 · 쇼츠·인스타 릴스 · 탭바)',
      all(x in nb for x in ['지그재그(메이슨리)', '제휴·광고 카드', '보러가기', '말로 해 보세요', '새로고침', '최대 5장', '대표 사진', '쇼츠처럼 자동', 'GIF', 'MP4', '인스타 릴스', '탭바']))
LINKS = subprocess.run(['git', '-C', ROOT, 'show', 'HEAD:links.html'], capture_output=True, text=True, timeout=20).stdout
d = subprocess.run(['git', '-C', ROOT, 'diff', BASE_COMMIT, '--name-only', '--', 'links.html'], capture_output=True, text=True, timeout=20)
d2 = subprocess.run(['git', '-C', ROOT, 'status', '--porcelain', '--', 'links.html'], capture_output=True, text=True, timeout=20)
check('⓪-9 links.html 무변경 — git diff %s links.html 0줄 · 101~108 8개 · 107/108 보존' % BASE_COMMIT[:8],
      d.returncode == 0 and d.stdout.strip() == '' and d2.stdout.strip() == '' and LINKS.count('class="num cp"') == 8
      and 'jPPXvZvgYK' in LINKS and 'jPQxL4FpHE' in LINKS, (d.stdout, d2.stdout))
om = subprocess.run(['git', '-C', ROOT, 'rev-parse', 'origin/main'], capture_output=True, text=True, timeout=20).stdout.strip()
br = subprocess.run(['git', '-C', ROOT, 'rev-parse', '--abbrev-ref', 'HEAD'], capture_output=True, text=True, timeout=20).stdout.strip()
hd = subprocess.run(['git', '-C', ROOT, 'rev-parse', 'HEAD'], capture_output=True, text=True, timeout=20).stdout.strip()
mlines = subprocess.run(['git', '-C', ROOT, 'log', '--format=%P', '--merges', BASE_COMMIT + '..origin/main'], capture_output=True, text=True, timeout=20).stdout.strip().splitlines()
is_merge = any(set(l.split()) == {'de922755807085f670104af4704b1180ff6306ef', '63bdbbdc7cd0feb41d363b9769df127bcbd1fe40'} for l in mlines)
check('⓪-10 origin/main에 de922755·63bdbbdc(v388) --no-ff 머지 포함 · HEAD=origin/main · 현재 브랜치 main',
      is_merge and om == hd and br == 'main', (om, br, hd, mlines[:3]))
# 59 정적
check('⓪-11 59번 정적 — #v381PhotoInput multiple · handlePhotoFiles 최대 5장 토스트 · 순차 압축(next/idx) · MainActivity 다중(capture=clipData) + v388 startMediaPicker(image/gif·video/mp4 · EXTRA_ALLOW_MULTIPLE)',
      '<input type="file" id="v381PhotoInput" accept="image/*" multiple hidden>' in V381
      and "사진은 최대 5장까지예요" in V381 and 'function handlePhotoFiles(files)' in V381 and 'function next()' in V381
      and 'clipData' in MAIN_KT and 'private fun startMediaPicker(): Boolean' in MAIN_KT
      and 'putExtra(Intent.EXTRA_MIME_TYPES, arrayOf("image/gif", "video/mp4"))' in MAIN_KT
      and 'accepts.contains("video", ignoreCase = true)' in MAIN_KT and 'if (startMediaPicker()) return true' in MAIN_KT)
# 60 정적
check('⓪-12 60번 정적 — cover 첫 장 고정(photos.unshift(coverUrl)) · Ken Burns(.v388Ken · v388Slide.on) · 점(v388HeroDots · data-v388-dot) · 진행 바(v388HeroProgFill) · 자동 넘김(V388_ADVANCE_MS=3800 · advanceHero) · 터치 일시정지(heroPause · heroResumeSoon) · 대표 사진(ownerPhotoCover · 대표 사진) · thumbOf cover 우선',
      'photos.unshift(coverUrl)' in V386B and 'v388Ken' in V386B and '.v388Slide.on .v388Ken' in V386B
      and 'v388HeroDots' in V386B and 'data-v388-dot' in V386B and 'v388HeroProgFill' in V386B
      and 'var V388_ADVANCE_MS = 3800;' in V386B and 'advanceHero' in V388X and 'heroPause' in V388X and 'heroResumeSoon' in V388X
      and 'function ownerPhotoCover(i)' in V381 and 'data-v381-act="ownerPhotoCover"' in V381 and "isCov ? '대표' : '대표 사진'" in V381
      and 'if (shop && shop.cover && safeUrl(shop.cover)) return safeUrl(shop.cover);' in V385B
      and 'cover: String(f.cover || (f.photos && f.photos[0]) || \'\')' in V381)
# 61 정적
check('⓪-13 61번 정적 — v385SectorBar data-no-swipe="1" · v377-swipe data-no-swipe 제외 + v385SectorBar 제외 + blockedTarget/v374Handles · v374-ui swipeTabsHandler 제외',
      'id="v385SectorBar" role="tablist" aria-label="모드 전환" data-no-swipe="1"' in V381
      and "if (l.getAttribute && l.getAttribute('data-no-swipe') != null) continue;" in V377S
      and "if (l.id === 'v385SectorBar' || (l.classList && l.classList.contains('v385SectorBar'))) continue;" in V377S
      and "if (tg.closest('[data-no-swipe]')) return true;" in V377S and "if (tg && tg.closest && tg.closest('[data-no-swipe]')) return false;" in V374U
      and "if (list.getAttribute && list.getAttribute('data-no-swipe') != null) return false;" in V374U)
# 62 정적
check('⓪-14 62번 정적 — v383-ai-chat #v383MicHint 생성 제거(기존 노드 삭제만) · ensureBookData(forceShops) · afterRender381 ensureBookData(true) · refreshShops · v388RefreshBtn/빈 화면 ↻ · backShops 항상 uLoadShops · visibilitychange 재조회',
      "d.id = 'v383MicHint'" not in V383 and "if (oldMh && oldMh.parentNode) oldMh.parentNode.removeChild(oldMh);" in V383
      and 'function ensureBookData(forceShops)' in V381 and 'if (!el(\'v381BookRoot\')) { ensureBookData(true); paintBookTab(); }' in V381
      and "if (act === 'refreshShops') { syncUInputs(S); S.msg = ''; S.err = ''; uLoadShops(S, true); return; }" in V381
      and 'v388RefreshBtn' in V386B and 'v388RefreshEmptyBtn' in V386B and 'data-v381-bk="refreshShops"' in V386B
      and "if (act === 'backShops') { syncUInputs(S); S.view = 'shops'; S.msg = ''; S.err = ''; S.msgKind = 'ok'; uPaint(S); uLoadShops(S); return; }" in V381
      and "document.addEventListener('visibilitychange'" in V381 and 'toast(\'가게 목록을 새로고침했어요\')' in V381)
# 63 정적
check('⓪-15 63번 정적 — .v388Card border-radius 16px · .v388Card .v386CardImg 16px 16px 0 0 overflow hidden · .v386CityBadge left/bottom 8px · rgba(0,0,0,.45) · 999px',
      '.v388Card{border-radius:16px}' in V386B and '.v388Card .v386CardImg{border-radius:16px 16px 0 0;overflow:hidden}' in V386B
      and '.v386CityBadge{left:8px;top:auto;bottom:8px;background:rgba(0,0,0,.45);border-radius:999px' in V386B)
# 64 정적
check('⓪-16 64번 정적 — 버튼 2종(짧은 영상 · GIF 올리기 accept="image/gif,video/mp4" · 홍보 영상 링크 붙이기) · 안내 문구 2종 정확 · GIF 원본 유지(3MB · v386-editor + v381) · MP4 5MB·15초 검사 · <video autoplay loop muted playsinline> · 유튜브 공식 embed(rel=0&playsinline=1&mute=1&loop=1) · 릴스 [릴스 영상 보기]',
      NOTE_SHORT in V381 and NOTE_LINK in V381 and 'accept="image/gif,video/mp4"' in V381
      and 'id="v388ShortMediaBtn"' in V381 and 'id="v388PromoLinkBtn"' in V381
      and 'isGifFile' in V381 and "toast('GIF는 3MB 이하만 올릴 수 있어요')" in V381 and 'isGifFile' in V386E and 'GIF는 3MB 이하만 올릴 수 있어요' in V386E
      and '5 * 1024 * 1024' in V381 and 'MAXS = 15' in V381 and 'autoplay loop muted playsinline webkit-playsinline' in V381
      and 'rel=0&playsinline=1&mute=1&loop=1&playlist=' in V386B and '릴스 영상 보기' in V386B
      and 'function normalizePromoLink(url)' in V386B and 'v388PromoLinkSheet' in V381 and 'promoVideoLink' in V381 and 'promoVideo' in V386B)
# 65 정적
check('⓪-17 65번 정적 — v388Masonry(v388Col 2열 · 높이 균형 배치) · v388Ad(1/N · data-v388-ad-next · data-v388-ad-cta · data-v388-ad-dot) · 좌우 번갈아(첫 광고 오른쪽) · i===0/i%5===0 삽입 · 제휴/광고 라벨 · 클룩 AID 150406 · 초기 입점 파트너 모집',
      'v388Masonry' in V386B and 'v388Col' in V386B and 'v388Ad' in V386B and 'data-v388-ad-next="1"' in V386B
      and 'data-v388-ad-cta="1"' in V386B and 'data-v388-ad-dot' in V386B
      and "var col = (promoN % 2 === 0) ? 1 : 0;" in V386B and 'if (i === 0) pushAd();' in V386B and 'else if (i % 5 === 0) pushAd();' in V386B
      and "label: '제휴'" in V386B and "label: '광고'" in V386B and '초기 입점 파트너 모집' in V386B
      and 'aid=150406' in V386B and '보러가기' in V386B and 'jb380.klook.url' in V386B and 'window.jb388Extra' in V388X and 'adNext' in V388X and 'adOpenCta' in V388X)

# ============================================================
#  픽스처 (PNG·GIF·MP4)
# ============================================================
try:
    from PIL import Image
except Exception as e:
    print('PIL 필요:', e); sys.exit(1)

def png_data_url(color, size=(160, 100)):
    im = Image.new('RGB', size, color); b = io.BytesIO(); im.save(b, 'PNG')
    return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()
PHS = [png_data_url(c) for c in [(230, 60, 60), (60, 200, 90), (60, 120, 230), (240, 190, 50), (150, 80, 220), (90, 220, 220)]]
PNG_PATH = os.path.join(FX, 'px.png'); open(PNG_PATH, 'wb').write(base64.b64decode(PHS[0].split(',')[1]))
P_FILES = []
for i in range(7):
    p = os.path.join(FX, 'p%d.png' % (i + 1))
    Image.new('RGB', (160, 100), [(200, 40, 40), (40, 160, 60), (40, 90, 200), (210, 170, 40), (140, 70, 210), (70, 190, 190), (120, 120, 120)][i]).save(p)
    P_FILES.append(p)
GIF_PATH = os.path.join(FX, 'tiny.gif')
try:
    fr1 = Image.new('P', (40, 40), 10); fr2 = Image.new('P', (40, 40), 30)
    fr1.save(GIF_PATH, save_all=True, append_images=[fr2], duration=200, loop=0)
except Exception:
    open(GIF_PATH, 'wb').write(base64.b64decode('R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7'))
BIG_GIF = os.path.join(FX, 'big.gif'); open(BIG_GIF, 'wb').write(b'GIF89a' + b'\0' * (3 * 1024 * 1024 + 200 * 1024))
BIG_MP4 = os.path.join(FX, 'big.mp4'); open(BIG_MP4, 'wb').write(b'\0' * (5 * 1024 * 1024 + 200 * 1024))
SMALL_MP4 = os.path.join(FX, 'small.mp4'); LONG_MP4 = os.path.join(FX, 'long16.mp4')
if not os.path.exists(SMALL_MP4):
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-f', 'lavfi', '-i', 'color=c=black:s=160x90:d=1.5', '-pix_fmt', 'yuv420p', '-c:v', 'libx264', '-y', SMALL_MP4], check=True)
if not os.path.exists(LONG_MP4):
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-f', 'lavfi', '-i', 'color=c=black:s=160x90:d=16', '-pix_fmt', 'yuv420p', '-c:v', 'libx264', '-y', LONG_MP4], check=True)
VID_DATA = 'data:video/mp4;base64,' + base64.b64encode(open(SMALL_MP4, 'rb').read()).decode()

# ============================================================
#  모의 서버 (v381 QA MOCK_JS + v386 보강 + v388 cover/promoVideo)
# ============================================================
src381 = open(os.path.join(HERE, 'v381_qa_real_server_owner_booking.py'), encoding='utf-8').read()
MOCK_JS = src381.split('MOCK_JS = r"""', 1)[1].split('"""', 1)[0]
MOCK_JS = MOCK_JS.replace(
    "var out = { shopId: s.shopId, name: s.name,",
    "var out = { shopId: s.shopId, ownerUid: s.ownerUid, name: s.name,"
).replace(
    "couponText: s.couponText, status: s.status",
    "couponText: s.couponText, hours: s.hours || '', promoBenefitText: s.promoBenefitText || '', introBlocks: s.introBlocks || [], promoVideo: s.promoVideo || '', promoVideoLink: s.promoVideoLink || '', promoVideoKind: s.promoVideoKind || '', status: s.status"
).replace(
    "tier: s.tier, ratingAvg: 0, ratingCount: 0",
    "tier: s.tier, ratingAvg: s.ratingAvg || 0, ratingCount: s.ratingCount || 0"
).replace(
    "if (mode === 'owner' || mode === 'detail') out.photos = (s.photos || []).slice(); else out.cover = (s.photos || [])[0] || '';",
    "out.cover = s.cover || (s.photos || [])[0] || ''; if (mode === 'owner' || mode === 'detail') out.photos = (s.photos || []).slice();"
)
CH3_STUB = r"""
      if (p === '/ch3/rooms' && method === 'POST') {
        var peer3 = String(body.userId || ''); var rid3 = 'dm_ch3_' + peer3;
        st.ch3rooms = st.ch3rooms || {};
        if (!st.ch3rooms[rid3]) st.ch3rooms[rid3] = { roomId: rid3, type: 'dm', name: '사장님', peer: { userId: peer3, nickname: '사장님' }, state: 'accepted', seq: 0, messages: [], lastAt: now(), lastMessage: null, unread: 0, members: ['ac_me', peer3] };
        return Promise.resolve(J({ ok: true, room: st.ch3rooms[rid3] }));
      }
      if (p === '/ch3/rooms' && method === 'GET') { var it3 = []; st.ch3rooms = st.ch3rooms || {}; for (var k3 in st.ch3rooms) it3.push(st.ch3rooms[k3]); return Promise.resolve(J({ ok: true, items: it3, counts: { requests: 0, unread: 0, rooms: it3.length } })); }
      var mch3 = p.match(/^\/ch3\/rooms\/([^\/]+)\/messages$/);
      if (mch3) {
        var rid4 = decodeURIComponent(mch3[1]); st.ch3rooms = st.ch3rooms || {};
        var rm4 = st.ch3rooms[rid4] || (st.ch3rooms[rid4] = { roomId: rid4, type: 'dm', name: '사장님', peer: { userId: 'ac_other_shp_a', nickname: '사장님' }, state: 'accepted', seq: 0, messages: [], lastAt: now(), lastMessage: null, unread: 0, members: ['ac_me', 'ac_other_shp_a'] });
        if (method === 'POST') { var mm4 = { id: 'm3_' + rid(''), roomId: rid4, from: 'me', type: body.type || 'text', text: body.text || '', at: now(), seq: (rm4.seq || 0) + 1 }; rm4.seq = mm4.seq; rm4.messages.push(mm4); rm4.lastMessage = { from: 'me', type: mm4.type, preview: String(mm4.text || '').slice(0, 40), at: mm4.at, seq: mm4.seq }; return Promise.resolve(J({ ok: true, message: mm4, seq: mm4.seq, notify: false, push: 'skipped', roomState: 'accepted' })); }
        return Promise.resolve(J({ ok: true, roomId: rid4, room: rm4, items: rm4.messages, seq: rm4.seq, hasMore: false, roomState: 'accepted' }));
      }
      if (/^\/ch3\/rooms\/[^\/]+\/read$/.test(p)) return Promise.resolve(J({ ok: true, lastReadSeq: 1, unread: 0 }));
      if (p === '/ch3/profile' && method === 'GET') return Promise.resolve(J({ ok: true, profile: { userId: 'ac_me', nickname: '준', country: 'KR' } }));
      if (p === '/ch3/friends' && method === 'GET') return Promise.resolve(J({ ok: true, items: [] }));
      if (p === '/ch3/friends/requests' && method === 'GET') return Promise.resolve(J({ ok: true, items: [] }));
"""
MOCK_JS = MOCK_JS.replace("      return Promise.resolve(J({ ok: false, error: 'not_found' }, 404));\n    } catch (e)", CH3_STUB + "      return Promise.resolve(J({ ok: false, error: 'not_found' }, 404));\n    } catch (e)")

BRIDGE = r"""
(() => {
  window.__vib=[]; window.__opened=[];
  try{ navigator.vibrate=function(p){ window.__vib.push(p); return true; }; }catch(e){}
  const base = {
    ping: () => 'ok', isOnline: () => true, hasMicPermission: () => true,
    getAudioRoute: () => JSON.stringify({route:'SPEAKER',a2dp:false,wired:false,ble:false,sco:false,bt:false}),
    isDebugBuild: () => true, isIgnoringBatteryOptimizations: () => true,
    loadAllPrefs: () => '{}', savePref: () => true, appToken: () => 'apptok_v388',
    beechatNotifMode: () => 'sound', beechatNotifSound: () => 'clean', beechatAllNotify: () => true, beechatGoogleClientId: () => '',
    beechatFcmToken: () => '', beechatPushDrain: () => '[]', getAudioDiag: () => '{}',
    hasNotificationPermission: () => true, requestNotificationPermission: () => true,
    hapticFeedback: () => { window.__vib.push('native'); return true; },
    openExternal: (u) => { window.__opened.push(String(u)); return true; },
    openInAppBrowser: (u, t) => { window.__opened.push(String(u)); return true; },
    openInAppBrowserLang: (u, t, l) => { window.__opened.push(String(u)); return true; }
  };
  window.AndroidBridge = new Proxy(base, { get(t, p){ if(p in t) return t[p]; if(typeof p === 'string' && p.startsWith('__')) return undefined; return function(){ return ''; }; } });
  window.AndroidNative = { ok: true, tts: true, sr: true, translate: true,
    openInAppBrowser: (u) => { window.__opened.push(String(u)); return true; },
    openInAppBrowserLang: (u) => { window.__opened.push(String(u)); return true; },
    openExternalUrl: (u) => { window.__opened.push(String(u)); return true; } };
  window.__jb375GateBypass = 1;
  window.__v388Touch = function(type, x, y){
    var target = document.elementFromPoint(x, y) || document.body;
    var t = new Touch({ identifier: 7000 + (Date.now() % 1000), target: target, clientX: x, clientY: y });
    var ev = new TouchEvent(type, { bubbles:true, cancelable:true, touches: type==='touchend' ? [] : [t], targetTouches: type==='touchend' ? [] : [t], changedTouches:[t] });
    target.dispatchEvent(ev);
    return target;
  };
  window.__v388Swipe = function(x0, y0, x1, y1){
    window.__v388Touch('touchstart', x0, y0); window.__v388Touch('touchend', x1, y1);
  };
})();
"""

def INIT(mode='live'):
    return ("try{localStorage.setItem('ui_lang_v1','ko');"
            + ("localStorage.setItem('jb_ch3_session','sess_v388_0123456789abcdef');localStorage.setItem('jb318_tier','premium');" if mode == 'live' else "localStorage.setItem('jb318_tier','free');")
            + "localStorage.setItem('jb180_seen_v1','1');localStorage.setItem('jb271_tr_manual_done','1');localStorage.setItem('jb271_as_manual_done','1');localStorage.setItem('jb271_asst_manual_done','1');"
            + "localStorage.setItem('jb265_first_seen_v1','1');localStorage.setItem('jb265_first_notice_v1','1');localStorage.setItem('jb310_coach_done_v1','1');localStorage.setItem('jb310_coach_n_v1','3');localStorage.setItem('ai_onboard_done_v1','1');localStorage.setItem('jb382_nudge_done','1');"
            + "localStorage.setItem('jb342_qr_hint_v1','1');}catch(e){}")

PHS_JSON = json.dumps(PHS)
SEED_1 = r"""() => {
  const st = window.__MOCK; const now = Date.now(); const PH = __PHS__;
  function pd(n){ var d=new Date(); d.setDate(d.getDate()+n); return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0'); }
  st.shops['shp_bkk'] = { shopId:'shp_bkk', ownerUid:'ac_other_bkk', name:'방콕 지겹소', category:'etc', region:'방콕', city:'방콕', address:'방콕시 무슨동', localAddress:'', landmark:'방콕 아속', lat:null, lng:null, mapUrl:'', hours:'매일 10:00-22:00', description:'방콕 아속 가게', photos:[PH[0],PH[1],PH[2],PH[3],PH[4]], cover:PH[0], avgReplyMinutes:30, cancelPolicy:'취소 적음', noShowNotice:'노셔 죽음', couponText:'', promoBenefitText:'', introBlocks:[{type:'text',text:'방콕 아속역 근처의 가게입니다.',font:'gothic',size:'md'}], ratingAvg:0, ratingCount:0, sections:[{id:'sec_bkk',name:'마사지',enabled:true,items:[{id:'itm_bkk1',name:'타이 마사지 60분',durationMin:60,price:400,currency:'THB',quoteOnly:false,description:''}]}], status:'active', tier:'general', createdAt:now, updatedAt:now };
  st.index=['shp_bkk'];
  for (var k=0;k<8;k++) st.sched['shp_bkk|sec_bkk|'+pd(k)] = { shopId:'shp_bkk', sectionId:'sec_bkk', date:pd(k), slots:[{time:'10:00',capacity:5,reserved:0,open:true}], updatedAt:now };
}""".replace('__PHS__', PHS_JSON)

SEED_6 = r"""() => {
  const st = window.__MOCK; const now = Date.now(); const PH = __PHS__;
  function pd(n){ var d=new Date(); d.setDate(d.getDate()+n); return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0'); }
  function mk(id, name, cat, price, rating, reviews, photos, cover, extra){
    var o = { shopId:id, ownerUid:('ac_other_'+id), name:name, category:cat, region:'Bangkok', city:'Bangkok', address:id+' Sukhumvit Rd', localAddress:'ที่อยู่ '+id, landmark:'아속역 도보 5분', lat:13.76, lng:100.55, mapUrl:'', hours:'매일 10:00-22:00', description:'', photos:photos, cover:cover || photos[0], avgReplyMinutes:15, cancelPolicy:'2시간 전 무료 취소', noShowNotice:'15분 지연 시 취소', couponText:'10% 할인', promoBenefitText:'프리미엄 회원 10% 할인', introBlocks:[{type:'text',text:name+' 소개 글입니다.',font:'gothic',size:'md'}], ratingAvg:rating, ratingCount:reviews, sections:[{id:'sec_'+id, name:'마사지', enabled:true, items:[{id:'itm_'+id+'_1', name:'타이 마사지 60분', durationMin:60, price:price, currency:'THB', quoteOnly:false, description:''}]}], status:'active', tier:'general', createdAt:now, updatedAt:now };
    if (extra) for (var k in extra) o[k] = extra[k];
    return o;
  }
  st.shops['shp_a'] = mk('shp_a','릴렉스 마사지 A','massage',500,4.8,12,[PH[0],PH[1],PH[2],PH[3],PH[4]],[PH[2]]);
  st.shops['shp_b'] = mk('shp_b','릴렉스 마사지 B','massage',520,4.6,30,[PH[1],PH[3]],[PH[1]], { promoVideo: '__VID__', promoVideoKind:'mp4' });
  st.shops['shp_c'] = mk('shp_c','아로마 스파 C','massage',480,4.9,5,[PH[2],PH[4]],[PH[4]], { promoVideoLink:'https://www.youtube.com/shorts/dQw4w9WgXcQ', promoVideoKind:'shorts' });
  st.shops['shp_d'] = mk('shp_d','럭셔리 마사지 D','massage',900,4.1,2,[PH[3],PH[5]],[PH[3]], { promoVideoLink:'https://www.instagram.com/reel/CxAbCdEf123/', promoVideoKind:'reels' });
  st.shops['shp_e'] = mk('shp_e','방콕 디너 투어','tour',1200,4.7,8,[PH[4],PH[0]],[PH[4]]);
  st.shops['shp_f'] = mk('shp_f','전통 타이 마사지 F','massage',350,4.4,22,[PH[5],PH[1]],[PH[5]]);
  st.index=['shp_a','shp_b','shp_c','shp_d','shp_e','shp_f'];
  ['shp_a','shp_b','shp_c','shp_d','shp_e','shp_f'].forEach(function(id){
    for (var k=0;k<8;k++) st.sched[id+'|sec_'+id+'|'+pd(k)] = { shopId:id, sectionId:'sec_'+id, date:pd(k), slots:[{time:'10:00',capacity:5,reserved:0,open:true}], updatedAt:now };
  });
}""".replace('__PHS__', PHS_JSON).replace('__VID__', VID_DATA)

SEED_OWN = r"""() => {
  const st = window.__MOCK; const now = Date.now();
  st.claimed = true;
  st.shops['shp_own'] = { shopId:'shp_own', ownerUid:'ac_me', name:'내 가게', category:'beauty', region:'Bangkok', city:'Bangkok', address:'', localAddress:'', landmark:'', lat:null, lng:null, mapUrl:'', hours:'', description:'', photos:[], avgReplyMinutes:0, cancelPolicy:'', noShowNotice:'', couponText:'', promoBenefitText:'', introBlocks:[], ratingAvg:0, ratingCount:0, sections:[{id:'sec_own',name:'마사지',enabled:true,items:[{id:'itm_own1',name:'젤 네일 45분',durationMin:45,price:700,currency:'THB',quoteOnly:false,description:''}]}], status:'active', tier:'general', createdAt:now, updatedAt:now };
  st.index=['shp_own'];
}"""

with sync_playwright() as p:
    env = dict(os.environ)
    env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    browser = p.chromium.launch(headless=True, env=env, executable_path=EXE if os.path.exists(EXE) else None,
                                args=['--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream', '--allow-file-access-from-files',
                                      '--autoplay-policy=no-user-gesture-required'])

    def fresh(width=390, height=844, mode='live'):
        ctx = browser.new_context(viewport={'width': width, 'height': height}, timezone_id='Asia/Seoul')
        ctx.add_init_script(BRIDGE); ctx.add_init_script(INIT(mode))
        def handler(route):
            u = route.request.url
            if u.startswith('file://'): route.continue_(); return
            route.fulfill(status=200, content_type='application/json', body='{}')
        ctx.route('**/*', handler)
        pg = ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:400]))
        pg.goto('file://' + INDEX); pg.wait_for_timeout(4200)
        return ctx, pg, errs

    def J(pg, js, arg=None):
        r = pg.evaluate(js, arg) if arg is not None else pg.evaluate(js)
        try: return json.loads(r)
        except Exception: return r
    def ev(pg, js, arg=None): return pg.evaluate(js, arg) if arg is not None else pg.evaluate(js)
    def open_ch3(pg, tab='friends'):
        ev(pg, "() => { window.jbOpenMessenger({ tab: '%s' }); }" % tab); pg.wait_for_timeout(900)
        ev(pg, "() => { try{ localStorage.setItem('jb382_nudge_done','1'); const m=document.getElementById('v382NudgeModal'); if(m) m.hidden=true; }catch(e){} }"); pg.wait_for_timeout(100)
    def open_booking(pg):
        ev(pg, "() => { document.querySelector('#ch3Tabs5 [data-tab=\"autoreserve\"]').click(); }"); pg.wait_for_timeout(1500)
    def shot(pg, name):
        ev(pg, "() => { try{ const t=document.getElementById('ch3Toast'); if(t) t.textContent=''; }catch(e){} }"); pg.wait_for_timeout(120)
        pg.screenshot(path=os.path.join(SHOTS, name))

    # =====================================================================
    print('\n[① 예약 홈 — 가게 1개(방콕 지겹소 모의) + 제휴 카드 · 말로 해 보세요 바 제거 · 새로고침 (390px)]')
    # =====================================================================
    ctx, pg, errs = fresh(390, 844, 'live')
    ev(pg, MOCK_JS); ev(pg, "() => { window.__jb381Loc = { lat: 13.75, lng: 100.56 }; }"); ev(pg, SEED_1)
    open_ch3(pg, 'friends'); open_booking(pg)
    h1 = J(pg, r"""() => { const root=document.getElementById('v381BookRoot'); const mas=document.querySelector('.v388Masonry');
      const cols=Array.from(document.querySelectorAll('.v388Masonry .v388Col')); const cards=Array.from(document.querySelectorAll('#v381BkShops .v386Card'));
      const ads=Array.from(document.querySelectorAll('#v381BkShops .v388Ad'));
      const c0=cards[0]; const img=c0?c0.querySelector('.v386CardImg'):null; const cs=c0?getComputedStyle(c0):null; const ims=img?getComputedStyle(img):null;
      const badge=c0?c0.querySelector('.v386CityBadge'):null; const br=badge?badge.getBoundingClientRect():null; const ir=img?img.getBoundingClientRect():null; const bcs=badge?getComputedStyle(badge):null;
      const ad0=ads[0]; const adr=ad0?ad0.getBoundingClientRect():null;
      return JSON.stringify({ root:!!root, masonry:!!mas, cols:cols.length, colCards:cols.map(x=>x.children.length),
        cards:cards.length, cardName: c0?(c0.querySelector('.v386CardName')||{}).textContent:'', cardShop: c0?c0.getAttribute('data-shop'):'',
        ads:ads.length, adCol: ad0?ad0.getAttribute('data-ad-col'):'', adColParent: ad0&&ad0.parentNode?ad0.parentNode.getAttribute('data-col'):'',
        adLabel: ad0?(ad0.querySelector('[data-v388-ad-label]')||{}).textContent:'', adCount: ad0?(ad0.querySelector('[data-v388-ad-count]')||{}).textContent:'',
        adTitle: ad0?(ad0.querySelector('[data-v388-ad-title]')||{}).textContent:'', adCta: ad0?(ad0.querySelector('[data-v388-ad-cta]')||{}).textContent:'',
        adUrl: ad0?ad0.getAttribute('data-v388-url'):'', adW: adr?Math.round(adr.width):0, adH: adr?Math.round(adr.height):0, adRadius: ad0?getComputedStyle(ad0).borderRadius:'',
        radius: cs?cs.borderRadius:'', overflow: cs?cs.overflow:'', imgRadius: ims?ims.borderRadius:'',
        badgeTxt: badge?badge.textContent:'', badgeBg: bcs?bcs.backgroundColor:'', badgeRadius: bcs?bcs.borderRadius:'',
        badgeLeft: br&&ir?Math.round(br.left-ir.left):0, badgeBottom: br&&ir?Math.round(ir.bottom-br.bottom):0,
        micHint: !!document.getElementById('v383MicHint'), micTxt: (root?root.innerText:'').indexOf('말로 해보세요') >= 0 || (root?root.innerText:'').indexOf('말로 해 보세요') >= 0,
        refresh: !!document.getElementById('v388RefreshBtn'), refreshTxt: (document.getElementById('v388RefreshBtn')||{}).textContent,
        cardW: c0?Math.round(c0.getBoundingClientRect().width):0, cardH: c0?Math.round(c0.getBoundingClientRect().height):0, adH2: ad0?Math.round(ad0.getBoundingClientRect().height):0,
        docW: document.documentElement.scrollWidth, vw: window.innerWidth, fabHidden: (document.getElementById('v385AutoFab')||{}).hidden }); }""")
    check('①-1 예약 홈(가게 1개) — 메이슨리 2열(.v388Masonry · .v388Col×2) · 왼쪽 열 가게 카드 1개(방콕 지겹소) + 오른쪽 열 제휴 카드 1장',
          h1['root'] and h1['masonry'] and h1['cols'] == 2 and h1['colCards'] == [1, 1] and h1['cards'] == 1 and h1['cardName'] == '방콕 지겹소'
          and h1['cardShop'] == 'shp_bkk' and h1['ads'] == 1 and h1['adCol'] == '1' and h1['adColParent'] == '1', h1)
    check('①-2 제휴 카드 — 상단 「제휴」 라벨 · 1/5 카운터 · 제목 · [보러가기] 버튼 · 클룩 AID 150406 링크 · 둥근 카드(16px) · 세로형(높이 ≥ 260)',
          h1['adLabel'] == '제휴' and h1['adCount'] == '1/5' and '투어' in h1['adTitle'] and h1['adCta'] == '보러가기'
          and 'klook.com' in h1['adUrl'] and 'aid=150406' in h1['adUrl'] and h1['adRadius'] == '16px' and h1['adH'] >= 260, h1)
    check('①-3 2열 카드 둥근 모서리 — 카드 border-radius 16px · overflow hidden · 사진 프레임 16px 16px 0 0 · 좌하단 지역 배지(rgba(0,0,0,.45) · 999px · 왼쪽 8px · 아래 8px)',
          h1['radius'] == '16px' and h1['overflow'] == 'hidden' and h1['imgRadius'] == '16px 16px 0px 0px'
          and h1['badgeTxt'] == '방콕' and h1['badgeBg'] == 'rgba(0, 0, 0, 0.45)' and h1['badgeRadius'] == '999px'
          and abs(h1['badgeLeft'] - 8) <= 1 and abs(h1['badgeBottom'] - 8) <= 1, h1)
    check('①-4 예약 탭 상단 「말로 해 보세요」 바 없음(#v383MicHint 없음 · 본문에 말로 해보세요 0) · 상단 ↻ 새로고침 버튼 · FAB 표시',
          h1['micHint'] is False and h1['micTxt'] is False and h1['refresh'] and '↻' in h1['refreshTxt'] and h1['fabHidden'] is False, h1)
    shot(pg, 'v388_home_masonry_1shop_390.png')

    # 62번: GET /shops 재조회 — 탭 복귀 시 · 수동 새로고침 · 빈 목록 고착 방지
    c_before = ev(pg, "() => window.__MOCK.calls.filter(x=>x==='GET /shops').length")
    ev(pg, "() => { document.querySelector('#ch3Tabs5 [data-tab=\"friends\"]').click(); }"); pg.wait_for_timeout(600)
    ev(pg, "() => { document.querySelector('#ch3Tabs5 [data-tab=\"autoreserve\"]').click(); }"); pg.wait_for_timeout(1500)
    c_after = ev(pg, "() => window.__MOCK.calls.filter(x=>x==='GET /shops').length")
    check('①-5 예약 탭을 나갔다가 다시 들어오면 GET /shops 를 항상 다시 부른다 (이전 %d회 → %d회)' % (c_before, c_after), c_after > c_before, (c_before, c_after))
    ev(pg, "() => { window.__MOCK.calls.length = 0; document.getElementById('v388RefreshBtn').click(); }"); pg.wait_for_timeout(700)
    rf = J(pg, r"""() => JSON.stringify({ gets: window.__MOCK.calls.filter(x=>x==='GET /shops').length, toast: (document.getElementById('ch3Toast')||{}).textContent,
      cards: document.querySelectorAll('#v381BkShops .v386Card').length, ads: document.querySelectorAll('#v381BkShops .v388Ad').length })""")
    check('①-6 상단 ↻ 새로고침 버튼 → GET /shops 재조회 · 토스트 「가게 목록을 새로고침했어요」 · 목록 유지(가게 1 + 제휴 1)',
          rf['gets'] == 1 and rf['toast'] == '가게 목록을 새로고침했어요' and rf['cards'] == 1 and rf['ads'] == 1, rf)
    # 빈 목록([])을 받은 뒤 서버에 가게가 생기면 ↻ 로 바로 나오는지 (v381-booking:2118 고착 방지)
    ev(pg, "() => { window.__MOCK.index = []; document.getElementById('v388RefreshBtn').click(); }"); pg.wait_for_timeout(700)
    emp = J(pg, r"""() => JSON.stringify({ cards: document.querySelectorAll('#v381BkShops .v386Card').length, ads: document.querySelectorAll('#v381BkShops .v388Ad').length,
      empty: !!document.getElementById('v381BkEmpty'), emptyBtn: !!document.getElementById('v388RefreshEmptyBtn'), emptyTxt: (document.getElementById('v381BkEmpty')||{}).innerText||'' })""")
    check('①-7 빈 목록([])일 때 — 빈 안내 + [↻ 새로고침] 버튼 · 가게 0 · 제휴 카드 0(가게 1개 이상일 때만 노출)',
          emp['cards'] == 0 and emp['ads'] == 0 and emp['empty'] and emp['emptyBtn'] and '↻ 새로고침' in emp['emptyTxt'], emp)
    ev(pg, "() => { window.__MOCK.index = ['shp_bkk']; document.getElementById('v388RefreshEmptyBtn').click(); }"); pg.wait_for_timeout(800)
    emp2 = J(pg, r"""() => JSON.stringify({ cards: document.querySelectorAll('#v381BkShops .v386Card').length, ads: document.querySelectorAll('#v381BkShops .v388Ad').length, name: (document.querySelector('#v381BkShops .v386CardName')||{}).textContent })""")
    check('①-8 빈 캐시 [] 고착 없음 — 빈 화면 [↻ 새로고침] → 서버에 생긴 가게(방콕 지겹소)와 제휴 카드가 바로 다시 보임',
          emp2['cards'] == 1 and emp2['ads'] == 1 and emp2['name'] == '방콕 지겹소', emp2)
    check('①-9 390px pageerror 0', errs == [], errs[:3])
    pg.close(); ctx.close()

    # =====================================================================
    print('\n[② 예약 홈 — 가게 6개 지그재그 + 광고 2장(좌우 번갈아 · 자동/수동 · 보러가기) (390px)]')
    # =====================================================================
    ctx, pg, errs = fresh(390, 844, 'live')
    ev(pg, MOCK_JS); ev(pg, "() => { window.__jb381Loc = { lat: 13.75, lng: 100.56 }; }"); ev(pg, SEED_6)
    open_ch3(pg, 'friends'); open_booking(pg)
    h6 = J(pg, r"""() => { const cols=Array.from(document.querySelectorAll('.v388Masonry .v388Col'));
      const cards=Array.from(document.querySelectorAll('#v381BkShops .v386Card')); const ads=Array.from(document.querySelectorAll('#v381BkShops .v388Ad'));
      const colH=cols.map(c=>Math.round(c.getBoundingClientRect().height));
      const ars=cards.map(c=>c.getAttribute('data-v388-ar')); const imgHs=cards.map(c=>Math.round(c.querySelector('.v386CardImg').getBoundingClientRect().height));
      const adCols=ads.map(a=>a.getAttribute('data-ad-col')); const adParents=ads.map(a=>a.parentNode.getAttribute('data-col'));
      const adTitles=ads.map(a=>(a.querySelector('[data-v388-ad-title]')||{}).textContent);
      const adIdx=ads.map(a=>a.getAttribute('data-ad-idx'));
      const tops=cols.map(c=>Array.from(c.querySelectorAll('.v388Card,.v388Ad')).slice(0,2).map(x=>Math.round(x.getBoundingClientRect().top)));
      return JSON.stringify({ cards:cards.length, ads:ads.length, adCols, adParents, adTitles, adIdx, colH, ars, imgHs, tops,
        colChildren: cols.map(c=>c.children.length), docW: document.documentElement.scrollWidth, vw: window.innerWidth,
        mainSW: document.getElementById('ch3Main').scrollWidth, mainCW: document.getElementById('ch3Main').clientWidth, micHint: !!document.getElementById('v383MicHint') }); }""")
    check('②-1 가게 6개 → 카드 6 + 광고 2장 (첫 가게 뒤 1장 · 5개 뒤 1장) · 2열 메이슨리',
          h6['cards'] == 6 and h6['ads'] == 2 and h6['colH'][0] > 0 and h6['colH'][1] > 0 and h6['micHint'] is False, h6)
    check('②-2 광고 카드 좌우 번갈아 — 첫 광고(data-ad-idx=0)는 오른쪽(data-col=1) · 두 번째 광고(data-ad-idx=1)는 왼쪽(data-col=0) · 서로 다른 열에 1장씩',
          len(h6['adIdx']) == 2 and sorted(h6['adIdx']) == ['0', '1'] and h6['adCols'][h6['adIdx'].index('0')] == '1'
          and h6['adCols'][h6['adIdx'].index('1')] == '0' and h6['adParents'][h6['adIdx'].index('0')] == '1'
          and h6['adParents'][h6['adIdx'].index('1')] == '0', h6)
    check('②-3 지그재그(엇갈림) — 카드 사진 비율이 카드마다 달라 높이가 섞임(비율 %d종 · 높이 %d~%d) · 두 열 높이 차 > 0' % (len(set(h6['ars'])), min(h6['imgHs']), max(h6['imgHs'])),
          len(set(h6['ars'])) >= 3 and max(h6['imgHs']) - min(h6['imgHs']) >= 20 and h6['colH'][0] != h6['colH'][1], h6)
    check('②-4 390px 가로 넘침 0 (docW ≤ 390 · ch3Main scrollWidth ≤ clientWidth)', h6['docW'] <= 390 and h6['mainSW'] <= h6['mainCW'], h6)
    shot(pg, 'v388_home_masonry_6shops_390.png')

    # 광고 1/N 수동 넘김 · 점 · 자동 넘김 · [보러가기]
    ad0 = J(pg, r"""() => { const a=document.querySelector('.v388Ad[data-ad-idx="0"]'); return JSON.stringify({ count:(a.querySelector('[data-v388-ad-count]')||{}).textContent, title:(a.querySelector('[data-v388-ad-title]')||{}).textContent, slide:a.getAttribute('data-v388-slide'), label:(a.querySelector('[data-v388-ad-label]')||{}).textContent }); }""")
    ev(pg, "() => { document.querySelector('.v388Ad[data-ad-idx=\"0\"] [data-v388-ad-next]').click(); }"); pg.wait_for_timeout(250)
    ad1 = J(pg, r"""() => { const a=document.querySelector('.v388Ad[data-ad-idx="0"]'); return JSON.stringify({ count:(a.querySelector('[data-v388-ad-count]')||{}).textContent, title:(a.querySelector('[data-v388-ad-title]')||{}).textContent, slide:a.getAttribute('data-v388-slide'), dots:Array.from(a.querySelectorAll('[data-v388-ad-dot]')).map(d=>d.classList.contains('on')) }); }""")
    check('②-5 광고 카드 본문 탭 → 수동으로 다음 광고(1/5 → 2/5 · 제목 변경 · 점 표시 이동)',
          ad0['count'] == '1/5' and ad1['count'] == '2/5' and ad1['title'] != ad0['title'] and ad1['slide'] == '1' and ad1['dots'][1] is True, (ad0, ad1))
    ev(pg, "() => { document.querySelector('.v388Ad[data-ad-idx=\"0\"] [data-v388-ad-dot=\"0\"]').click(); }"); pg.wait_for_timeout(250)
    ad2 = J(pg, r"""() => { const a=document.querySelector('.v388Ad[data-ad-idx="0"]'); return JSON.stringify((a.querySelector('[data-v388-ad-count]')||{}).textContent); }""")
    check('②-6 광고 점(dot) 탭 → 해당 순번(1/5)으로 바로 이동', ad2 == '1/5', ad2)
    pg.wait_for_timeout(4600)
    ad3 = J(pg, r"""() => { const a=document.querySelector('.v388Ad[data-ad-idx="0"]'); return JSON.stringify({ count:(a.querySelector('[data-v388-ad-count]')||{}).textContent, slide:a.getAttribute('data-v388-slide') }); }""")
    check('②-7 가만히 두면 4초마다 자동으로 다음 광고(1/5 → 2/5)', ad3['count'] == '2/5' and ad3['slide'] == '1', ad3)
    # [보러가기] → 클룩 제휴 링크 (클룩 카드 슬라이드로 이동 후 탭)
    ev(pg, "() => { const a=document.querySelector('.v388Ad[data-ad-idx=\"0\"]'); window.__opened.length=0; document.querySelector('.v388Ad[data-ad-idx=\"0\"] [data-v388-ad-dot=\"0\"]').click(); }"); pg.wait_for_timeout(200)
    ev(pg, "() => { document.querySelector('.v388Ad[data-ad-idx=\"0\"] [data-v388-ad-cta]').click(); }"); pg.wait_for_timeout(400)
    op1 = J(pg, "() => JSON.stringify({ opened: window.__opened.slice(), kind: document.querySelector('.v388Ad[data-ad-idx=\"0\"]').getAttribute('data-v388-kind') })")
    check('②-8 제휴 카드 [보러가기] → 클룩 제휴 링크(AID 150406) 열림 (외부 열기 브리지)',
          op1['kind'] == 'klook' and len(op1['opened']) >= 1 and 'klook.com' in op1['opened'][-1] and 'aid=150406' in op1['opened'][-1], op1)
    # 파트너 모집 카드(5/5) [보러가기] → 오너 모드 안내
    ev(pg, "() => { const a=document.querySelector('.v388Ad[data-ad-idx=\"0\"]'); a.querySelector('[data-v388-ad-dot=\"4\"]').click(); }"); pg.wait_for_timeout(250)
    pa = J(pg, r"""() => { const a=document.querySelector('.v388Ad[data-ad-idx="0"]'); return JSON.stringify({ count:(a.querySelector('[data-v388-ad-count]')||{}).textContent, label:(a.querySelector('[data-v388-ad-label]')||{}).textContent, title:(a.querySelector('[data-v388-ad-title]')||{}).textContent, tone:a.getAttribute('data-v388-tone') }); }""")
    ev(pg, "() => { document.querySelector('.v388Ad[data-ad-idx=\"0\"] [data-v388-ad-cta]').click(); }"); pg.wait_for_timeout(700)
    pa2 = J(pg, "() => JSON.stringify({ ownerOpen: !!(document.getElementById('v381OwnerModal') && !document.getElementById('v381OwnerModal').hidden), toast: (document.getElementById('ch3Toast')||{}).textContent })")
    check('②-9 자체 「광고」 카드(초기 입점 파트너 모집 · 5/5) — 라벨 「광고」 · [보러가기] → 오너 모드 안내',
          pa['count'] == '5/5' and pa['label'] == '광고' and pa['title'] == '초기 입점 파트너 모집' and pa['tone'] == 'partner'
          and pa2['ownerOpen'] and '오너 모드' in (pa2['toast'] or ''), (pa, pa2))
    ev(pg, "() => { const b=document.querySelector('#v381OwnerModal [data-v381-act=\"closeOwner\"]'); if(b) b.click(); }"); pg.wait_for_timeout(400)

    # =====================================================================
    print('\n[③ 가게 상세 — 대표 사진 첫 장 · 자동 넘김 · Ken Burns · 진행 바 · 점 · 터치 일시정지 · 영상/링크]')
    # =====================================================================
    ev(pg, "() => { document.querySelector('#v381BkShops .v386Card[data-shop=\"shp_a\"]').click(); }"); pg.wait_for_timeout(1800)
    d0 = J(pg, r"""() => { const hero=document.getElementById('v381BkPhotos'); const track=document.getElementById('v386HeroTrack');
      const slides=Array.from(document.querySelectorAll('.v388Slide')); const img0=slides[0]?slides[0].querySelector('img'):null;
      const dots=Array.from(document.querySelectorAll('#v388HeroDots .v388HeroDot')); const fill=document.getElementById('v388HeroProgFill');
      const cs=hero?getComputedStyle(hero):null; const ken=slides[0]?slides[0].querySelector('.v388Ken'):null;
      return JSON.stringify({ view: jb381.book.state().view, n: slides.length, badge:(document.getElementById('v386GalBadge')||{}).textContent,
        firstSrc: img0?String(img0.src).slice(-30):'', coverSrc: String(jb381.book.state().shop.cover||'').slice(-30),
        slide0On: slides[0]?slides[0].classList.contains('on'):false, dots: dots.length, dot0On: dots[0]?dots[0].classList.contains('on'):false,
        fillW: fill?Math.round(fill.getBoundingClientRect().width):0, playing: hero?hero.classList.contains('playing'):false,
        kenAnim: ken?getComputedStyle(ken).animationName:'', heroCls: hero?hero.className:'' }); }""")
    check('③-1 상세 첫 장 = 대표 사진(cover: 3번째 사진) 고정 · 갤러리 1/5 · 점 5개(첫 점 on) · 진행 바 재생 중(playing)',
          d0['view'] == 'shop' and d0['n'] == 5 and d0['badge'] == '갤러리 1/5' and d0['firstSrc'] == d0['coverSrc'] and d0['firstSrc'] != ''
          and d0['slide0On'] and d0['dots'] == 5 and d0['dot0On'] and d0['playing'] and d0['fillW'] >= 0, d0)
    check('③-2 Ken Burns 확대 — 활성 슬라이드(.v388Slide.on)의 사진에 v388Ken 애니메이션 적용', d0['kenAnim'] == 'v388Ken', d0)
    shot(pg, 'v388_detail_slideshow_390.png')
    pg.wait_for_timeout(4300)
    d1 = J(pg, r"""() => { const slides=Array.from(document.querySelectorAll('.v388Slide')); const dots=Array.from(document.querySelectorAll('#v388HeroDots .v388HeroDot')); const hero=document.getElementById('v381BkPhotos');
      return JSON.stringify({ badge:(document.getElementById('v386GalBadge')||{}).textContent, idx: jb381.book.state().photoIdx, dot1: dots[1]?dots[1].classList.contains('on'):false, slide1On: slides[1]?slides[1].classList.contains('on'):false, playing: hero.classList.contains('playing'), dataIdx: hero.getAttribute('data-v388-idx') }); }""")
    check('③-3 가만히 두면 자동으로 다음 사진 — 갤러리 2/5 · 두 번째 점 on · photoIdx 1', d1['badge'] == '갤러리 2/5' and d1['idx'] == 1 and d1['dot1'] and d1['slide1On'] and d1['playing'], d1)
    # 터치 → 일시정지
    box = J(pg, "() => { const r=document.getElementById('v381BkPhotos').getBoundingClientRect(); return JSON.stringify([Math.round(r.left+r.width/2), Math.round(r.top+r.height/2)]); }")
    ev(pg, "([x,y]) => { window.__v388Touch('touchstart', x, y); }", box); pg.wait_for_timeout(300)
    pz = J(pg, "() => JSON.stringify({ paused: document.getElementById('v381BkPhotos').classList.contains('paused'), badge:(document.getElementById('v386GalBadge')||{}).textContent })")
    pg.wait_for_timeout(4500)
    pz2 = J(pg, "() => JSON.stringify({ badge:(document.getElementById('v386GalBadge')||{}).textContent, idx: jb381.book.state().photoIdx, paused: document.getElementById('v381BkPhotos').classList.contains('paused') })")
    check('③-4 슬라이더를 손으로 만지면(touchstart) 자동 넘김 일시정지 — 4.5초가 지나도 2/5 그대로',
          pz['paused'] and pz['badge'] == '갤러리 2/5' and pz2['badge'] == '갤러리 2/5' and pz2['idx'] == 1, (pz, pz2))
    ev(pg, "([x,y]) => { window.__v388Touch('touchend', x, y); }", box); pg.wait_for_timeout(2400)
    rs = J(pg, "() => JSON.stringify({ paused: document.getElementById('v381BkPhotos').classList.contains('paused'), playing: document.getElementById('v381BkPhotos').classList.contains('playing') })")
    pg.wait_for_timeout(4000)
    rs2 = J(pg, "() => JSON.stringify({ badge:(document.getElementById('v386GalBadge')||{}).textContent, idx: jb381.book.state().photoIdx })")
    check('③-5 손을 떼면 잠시 뒤 다시 재생 → 다음 사진(갤러리 3/5)으로 자동 넘어감', rs['paused'] is False and rs['playing'] is True and rs2['badge'] == '갤러리 3/5' and rs2['idx'] == 2, (rs, rs2))
    # 점 탭 → 5번째로
    ev(pg, "() => { document.querySelector('#v388HeroDots [data-v388-dot=\"4\"]').click(); }"); pg.wait_for_timeout(1100)
    d4 = J(pg, r"""() => { const dots=Array.from(document.querySelectorAll('#v388HeroDots .v388HeroDot')); const slides=Array.from(document.querySelectorAll('.v388Slide')); return JSON.stringify({ badge:(document.getElementById('v386GalBadge')||{}).textContent, idx: jb381.book.state().photoIdx, dot4On: dots[4]?dots[4].classList.contains('on'):false, slide4On: slides[4]?slides[4].classList.contains('on'):false }); }""")
    check('③-6 점(dot) 탭 → 그 사진으로 바로 이동(갤러리 5/5 · 5번 점 on)', d4['badge'] == '갤러리 5/5' and d4['idx'] == 4 and d4['dot4On'] and d4['slide4On'], d4)

    # 짧은 MP4 + 유튜브 쇼츠 링크 상세 (shp_b, shp_c, shp_d)
    ev(pg, "() => { document.querySelector('#v381BkPhotos [data-v381-bk=\"backShops\"]').click(); }"); pg.wait_for_timeout(1200)
    ev(pg, "() => { document.querySelector('#v381BkShops .v386Card[data-shop=\"shp_b\"]').click(); }"); pg.wait_for_timeout(1800)
    vb = J(pg, r"""() => { const vid=document.querySelector('.v388Slide video'); const track=document.getElementById('v386HeroTrack');
      return JSON.stringify({ view: jb381.book.state().view, n: document.querySelectorAll('.v388Slide').length, badge:(document.getElementById('v386GalBadge')||{}).textContent,
        vid: !!vid, vidAttrs: vid?{ autoplay:vid.autoplay, loop:vid.loop, muted:vid.muted, playsinline:vid.playsInline, src:String(vid.src).slice(0,20) }:{},
        vidIdx: Array.from(document.querySelectorAll('.v388Slide')).findIndex(s=>!!s.querySelector('video')) }); }""")
    check('③-7 짧은 MP4 상세 — 사진 2장 + 영상 1 = 갤러리 1/3 · 영상 슬라이드 <video autoplay loop muted playsinline> (프레임 없음)',
          vb['view'] == 'shop' and vb['n'] == 3 and vb['badge'] == '갤러리 1/3' and vb['vid'] and vb['vidAttrs']['autoplay'] and vb['vidAttrs']['loop']
          and vb['vidAttrs']['muted'] and vb['vidAttrs']['playsinline'] and str(vb['vidAttrs']['src']).startswith('data:video/') and vb['vidIdx'] == 1, vb)
    ev(pg, "() => { document.querySelector('#v381BkPhotos [data-v381-bk=\"backShops\"]').click(); }"); pg.wait_for_timeout(1200)
    ev(pg, "() => { document.querySelector('#v381BkShops .v386Card[data-shop=\"shp_c\"]').click(); }"); pg.wait_for_timeout(1800)
    yt = J(pg, r"""() => { const box=document.getElementById('v388PromoVid'); const ifr=document.getElementById('v388PromoIframe');
      return JSON.stringify({ box:!!box, kind: box?box.getAttribute('data-v388-promo-kind'):'', hasIframe: !!ifr, src: ifr?ifr.getAttribute('src'):'', head: box?box.innerText.replace(/\n/g,' | '):'',
        radius: ifr?getComputedStyle(ifr.parentNode).borderRadius:'', ratio: ifr?getComputedStyle(ifr.parentNode).aspectRatio:'' }); }""")
    check('③-8 유튜브 쇼츠 링크 — 공식 IFrame Embed(embed/dQw4w9WgXcQ · rel=0&playsinline=1&mute=1&loop=1&playlist=) · 둥근 16:9 박스 · 제목 「가게 홍보 영상」',
          yt['box'] and yt['kind'] == 'shorts' and yt['hasIframe'] and 'youtube.com/embed/dQw4w9WgXcQ' in yt['src']
          and 'rel=0&playsinline=1&mute=1&loop=1&playlist=dQw4w9WgXcQ' in yt['src'] and '가게 홍보 영상' in yt['head']
          and yt['radius'] == '14px' and '16 / 9' in (yt['ratio'] or ''), yt)
    ev(pg, "() => { document.querySelector('#v381BkPhotos [data-v381-bk=\"backShops\"]').click(); }"); pg.wait_for_timeout(1200)
    ev(pg, "() => { document.querySelector('#v381BkShops .v386Card[data-shop=\"shp_d\"]').click(); }"); pg.wait_for_timeout(1800)
    rl = J(pg, r"""() => { const b=document.getElementById('v388ReelsBtn'); return JSON.stringify({ has:!!b, txt:b?b.textContent:'', url:b?b.getAttribute('data-v388-reels'):'', iframe:!!document.getElementById('v388PromoIframe') }); }""")
    ev(pg, "() => { window.__opened.length=0; document.getElementById('v388ReelsBtn').click(); }"); pg.wait_for_timeout(400)
    rl2 = J(pg, "() => JSON.stringify({ opened: window.__opened.slice() })")
    check('③-9 인스타그램 릴스 링크 — [릴스 영상 보기] 버튼 카드(iframe 없음) · 탭하면 릴스 주소를 외부 앱으로 열기',
          rl['has'] and rl['txt'] == '릴스 영상 보기' and 'instagram.com/reel/CxAbCdEf123' in rl['url'] and rl['iframe'] is False
          and len(rl2['opened']) >= 1 and 'instagram.com/reel/CxAbCdEf123' in rl2['opened'][-1], (rl, rl2))
    check('③-10 상세·슬라이더 pageerror 0', errs == [], errs[:4])
    pg.close(); ctx.close()

    # =====================================================================
    print('\n[④ 오너 모드 — 사진 5장 다중 선택 · 대표 사진 · GIF 원본 · MP4 · 홍보 링크 · 안내 문구 (390px)]')
    # =====================================================================
    ctx, pg, errs = fresh(390, 844, 'live')
    ev(pg, MOCK_JS); ev(pg, "() => { window.__jb381Loc = { lat: 13.75, lng: 100.56 }; }"); ev(pg, SEED_OWN)
    open_ch3(pg, 'friends'); open_booking(pg)
    ev(pg, "() => { document.getElementById('v385SectorOwner').click(); }"); pg.wait_for_timeout(1400)
    ow0 = J(pg, r"""() => { const inp=document.getElementById('v381PhotoInput'); const add=document.getElementById('v381PhotoAddLabel');
      const mi=document.getElementById('v388PromoMediaInput'); const sBtn=document.getElementById('v388ShortMediaBtn'); const lBtn=document.getElementById('v388PromoLinkBtn');
      return JSON.stringify({ open: !document.getElementById('v381OwnerModal').hidden, tab: jb381.owner.state().tab,
        secBar: !!document.getElementById('v385SectorBar'), secNoSwipe: (document.getElementById('v385SectorBar')||{getAttribute:()=>null}).getAttribute('data-no-swipe'),
        hasInput: !!inp, multiple: inp?inp.hasAttribute('multiple'):false, accept: inp?inp.getAttribute('accept'):'', addTxt: add?add.textContent:'',
        mediaInput: !!mi, mediaAccept: mi?mi.getAttribute('accept'):'', mediaMultiple: mi?mi.hasAttribute('multiple'):false,
        shortBtnTxt: sBtn?sBtn.textContent:'', linkBtnTxt: lBtn?lBtn.textContent:'',
        shortNote: (document.getElementById('v388ShortMediaNote')||{}).textContent, linkNote: (document.getElementById('v388PromoLinkNote')||{}).textContent }); }""")
    check('④-1 오너 모드 기본 정보 — 사진 입력 multiple(다중 선택) · 「짧은 영상 · GIF 올리기」(accept="image/gif,video/mp4" multiple) · 「홍보 영상 링크 붙이기」 버튼 2종',
          ow0['open'] and ow0['tab'] == 'basic' and ow0['hasInput'] and ow0['multiple'] and ow0['accept'] == 'image/*'
          and ow0['mediaInput'] and ow0['mediaAccept'] == 'image/gif,video/mp4' and ow0['mediaMultiple']
          and '짧은 영상 · GIF 올리기' in ow0['shortBtnTxt'] and ow0['linkBtnTxt'] == '홍보 영상 링크 붙이기', ow0)
    check('④-2 안내 문구 2종 정확히 표시', ow0['shortNote'] == NOTE_SHORT and ow0['linkNote'] == NOTE_LINK, ow0)

    # 59번: 사진 7장 한 번에 → 최대 5장 제한
    ev(pg, "() => { window.__MOCK.calls.length = 0; }")
    pg.set_input_files('#v381PhotoInput', P_FILES); pg.wait_for_timeout(2200)
    ph1 = J(pg, r"""() => { const st=jb381.owner.state(); const wraps=Array.from(document.querySelectorAll('#v381PhotoGrid .v388PhotoWrap'));
      return JSON.stringify({ n: st.form.photos.length, wraps: wraps.length, coverIdx: st.form.photos.indexOf(st.form.cover),
        toast: (document.getElementById('ch3Toast')||{}).textContent, addGone: !document.getElementById('v381PhotoAddLabel'),
        coverBtn0: wraps[0]?(wraps[0].querySelector('.v388CoverBtn')||{}).textContent:'', coverCls0: wraps[0]?wraps[0].className:'',
        allImg: st.form.photos.every(u=>String(u).indexOf('data:image/')===0) }); }""")
    check('④-3 사진 7장을 한 번에 선택 → 최대 5장만 순차 압축 업로드(5장) · 초과 안내 토스트 · 추가 버튼 사라짐 · 기본 대표 사진 = 1번',
          ph1['n'] == 5 and ph1['wraps'] == 5 and ph1['allImg'] and '최대 5장' in (ph1['toast'] or '') and ph1['addGone']
          and ph1['coverIdx'] == 0 and ph1['coverBtn0'] == '대표' and 'is-cover' in ph1['coverCls0'], ph1)

    # 60번: 대표 사진 선택 (3번째 사진)
    ev(pg, "() => { const w=document.querySelectorAll('#v381PhotoGrid .v388PhotoWrap')[2]; w.querySelector('.v388CoverBtn').click(); }"); pg.wait_for_timeout(500)
    cov = J(pg, r"""() => { const st=jb381.owner.state(); const wraps=Array.from(document.querySelectorAll('#v381PhotoGrid .v388PhotoWrap'));
      return JSON.stringify({ coverIdx: st.form.photos.indexOf(st.form.cover), isCover: wraps.map(w=>w.classList.contains('is-cover')), btns: wraps.map(w=>(w.querySelector('.v388CoverBtn')||{}).textContent), toast:(document.getElementById('ch3Toast')||{}).textContent }); }""")
    check('④-4 사진 목록 [대표 사진] 버튼 → 3번째 사진이 대표(대표 배지 · is-cover) · 나머지는 「대표 사진」 버튼 · 토스트 안내',
          cov['coverIdx'] == 2 and cov['isCover'] == [False, False, True, False, False] and cov['btns'] == ['대표 사진', '대표 사진', '대표', '대표 사진', '대표 사진']
          and '대표 사진으로 정했어요' in (cov['toast'] or ''), cov)
    # 대표 사진 삭제 → 남은 첫 사진으로 대표 이동
    ev(pg, "() => { document.querySelectorAll('#v381PhotoGrid .v388PhotoWrap')[2].querySelector('[data-v381-act=\"ownerPhotoDel\"]').click(); }"); pg.wait_for_timeout(500)
    cov2 = J(pg, r"""() => { const st=jb381.owner.state(); const wraps=Array.from(document.querySelectorAll('#v381PhotoGrid .v388PhotoWrap')); return JSON.stringify({ n: st.form.photos.length, coverIdx: st.form.photos.indexOf(st.form.cover), isCover: wraps.map(w=>w.classList.contains('is-cover')) }); }""")
    check('④-5 대표 사진을 삭제하면 남은 사진 중 첫 장이 자동으로 대표가 됨(4장 · is-cover[0])', cov2['n'] == 4 and cov2['coverIdx'] == 0 and cov2['isCover'] == [True, False, False, False], cov2)

    # 64번: GIF 3MB 초과 거부 → 정상 GIF 는 원본 그대로(data:image/gif)
    ev(pg, "() => { window.__ch3ToastClear && window.__ch3ToastClear(); }")
    pg.set_input_files('#v388PromoMediaInput', [BIG_GIF]); pg.wait_for_timeout(900)
    bg = J(pg, "() => JSON.stringify({ n: jb381.owner.state().form.photos.length, toast: (document.getElementById('ch3Toast')||{}).textContent })")
    check('④-6 3MB 초과 GIF — 「GIF는 3MB 이하만 올릴 수 있어요」 안내 · 사진 수 변화 없음(4장)',
          bg['n'] == 4 and bg['toast'] == 'GIF는 3MB 이하만 올릴 수 있어요', bg)
    pg.set_input_files('#v388PromoMediaInput', [GIF_PATH]); pg.wait_for_timeout(1200)
    gf = J(pg, r"""() => { const st=jb381.owner.state(); const last=st.form.photos[st.form.photos.length-1]||''; return JSON.stringify({ n: st.form.photos.length, lastHead: String(last).slice(0,22), isGif: String(last).indexOf('data:image/gif')===0, wraps: document.querySelectorAll('#v381PhotoGrid .v388PhotoWrap').length }); }""")
    check('④-7 GIF(움짤) 올리기 — <canvas> 재인코딩 없이 원본 그대로(data:image/gif) · 가게 사진 5장에 포함',
          gf['n'] == 5 and gf['isGif'] and gf['lastHead'].startswith('data:image/gif') and gf['wraps'] == 5, gf)

    # 64번: MP4 5MB 초과 · 15초 초과 거부 → 1.5초 MP4 허용
    pg.set_input_files('#v388PromoMediaInput', [BIG_MP4]); pg.wait_for_timeout(600)
    bm = J(pg, "() => JSON.stringify({ toast: (document.getElementById('ch3Toast')||{}).textContent, pv: jb381.owner.state().form.promoVideo || '' })")
    check('④-8 5MB 초과 MP4 — 「영상은 5MB 이하만 올릴 수 있어요」 안내 · 등록 안 됨', bm['toast'] == '영상은 5MB 이하만 올릴 수 있어요 (720p 권장)' and bm['pv'] == '', bm)
    pg.set_input_files('#v388PromoMediaInput', [LONG_MP4]); pg.wait_for_timeout(1800)
    lm = J(pg, "() => JSON.stringify({ toast: (document.getElementById('ch3Toast')||{}).textContent, pv: jb381.owner.state().form.promoVideo || '' })")
    check('④-9 16초 MP4 — 「영상은 15초 이하만 올릴 수 있어요」 안내 · 등록 안 됨', lm['toast'] == '영상은 15초 이하만 올릴 수 있어요 (720p 권장)' and lm['pv'] == '', lm)
    pg.set_input_files('#v388PromoMediaInput', [SMALL_MP4]); pg.wait_for_timeout(2200)
    sm = J(pg, r"""() => { const st=jb381.owner.state(); const box=document.getElementById('v388OwnerPromoVid'); const v=box?box.querySelector('video'):null;
      return JSON.stringify({ pvHead: String(st.form.promoVideo||'').slice(0,22), kind: st.form.promoVideoKind, box:!!box,
        vid: v?{ autoplay:v.autoplay, loop:v.loop, muted:v.muted, playsinline:v.playsInline }:{}, toast:(document.getElementById('ch3Toast')||{}).textContent }); }""")
    check('④-10 1.5초·작은 MP4 — 등록(data:video/mp4) · 오너 화면 미리 보기 <video autoplay loop muted playsinline> · 토스트',
          sm['pvHead'].startswith('data:video/') and sm['kind'] == 'mp4' and sm['box'] and sm['vid']['autoplay'] and sm['vid']['loop']
          and sm['vid']['muted'] and sm['vid']['playsinline'] and '짧은 영상을 올렸어요' in (sm['toast'] or ''), sm)

    # 64번: 홍보 영상 링크 붙이기 (안내 · 잘못된 링크 거부 · 유튜브 → 쇼츠/릴스)
    ev(pg, "() => { document.getElementById('v388PromoLinkBtn').click(); }"); pg.wait_for_timeout(500)
    sh0 = J(pg, r"""() => { const sh=document.getElementById('v388PromoLinkSheet'); return JSON.stringify({ open: !!(sh && !sh.hidden), txt: sh?sh.innerText:'' }); }""")
    check('④-11 [홍보 영상 링크 붙이기] → 시트 열림 · 안내 문구(긴 홍보 영상은 유튜브·쇼츠·인스타 릴스 링크로…) · 입력칸 · [붙이기]',
          sh0['open'] and NOTE_LINK in sh0['txt'] and '유튜브 · 쇼츠 · 인스타 릴스 링크' in sh0['txt'] and '붙이기' in sh0['txt'], sh0)
    ev(pg, "() => { const i=document.getElementById('v388PromoLinkInput'); i.value='https://example.com/video'; i.dispatchEvent(new Event('input',{bubbles:true})); document.getElementById('v388PromoLinkSave').click(); }"); pg.wait_for_timeout(350)
    sh1 = J(pg, "() => JSON.stringify({ open: !document.getElementById('v388PromoLinkSheet').hidden, prev: (document.getElementById('v388LinkPrev')||{}).innerText, toast: (document.getElementById('ch3Toast')||{}).textContent, link: jb381.owner.state().form.promoVideoLink||'' })")
    check('④-12 유튜브·쇼츠·릴스가 아닌 주소 → 「유튜브·쇼츠·인스타 릴스 링크만 붙일 수 있어요」 · 시트 유지 · 저장 안 됨',
          sh1['open'] and '유튜브·쇼츠·인스타 릴스 링크만 붙일 수 있어요' in (sh1['prev'] or '') and sh1['toast'] == '유튜브·쇼츠·인스타 릴스 링크만 붙일 수 있어요' and sh1['link'] == '', sh1)
    ev(pg, "() => { const i=document.getElementById('v388PromoLinkInput'); i.value='https://youtu.be/dQw4w9WgXcQ?si=abc'; i.dispatchEvent(new Event('input',{bubbles:true})); }"); pg.wait_for_timeout(250)
    pv = J(pg, "() => JSON.stringify((document.getElementById('v388LinkPrev')||{}).innerText)")
    ev(pg, "() => { document.getElementById('v388PromoLinkSave').click(); }"); pg.wait_for_timeout(600)
    sh2 = J(pg, r"""() => { const st=jb381.owner.state(); return JSON.stringify({ open: !document.getElementById('v388PromoLinkSheet').hidden, link: st.form.promoVideoLink, kind: st.form.promoVideoKind,
      toast:(document.getElementById('ch3Toast')||{}).textContent, prevBox: (document.getElementById('v388OwnerPromoLink')||{}).innerText || '' }); }""")
    check('④-13 유튜브 링크 붙이기 — 미리보기 「유튜브 영상」 · 저장 https://www.youtube.com/watch?v=dQw4w9WgXcQ (kind youtube) · 시트 닫힘 · 토스트 · 오너 화면에 링크 박스',
          '유튜브 영상' in pv and sh2['open'] is False and sh2['link'] == 'https://www.youtube.com/watch?v=dQw4w9WgXcQ' and sh2['kind'] == 'youtube'
          and sh2['toast'] == '홍보 영상 링크를 붙였어요' and '유튜브 영상' in sh2['prevBox'], (pv, sh2))

    # 저장 → PUT /owner/shop · 로컬 캐시 · 미리 보기(iframe + 대표 사진 첫 장 + 영상)
    ev(pg, "() => { const w=document.querySelectorAll('#v381PhotoGrid .v388PhotoWrap')[1]; w.querySelector('.v388CoverBtn').click(); }"); pg.wait_for_timeout(450)
    ev(pg, "() => { window.__vib.length=0; window.__MOCK.calls.length=0; document.getElementById('v381OBBasicSave').click(); }"); pg.wait_for_timeout(1800)
    sv = J(pg, r"""() => { const st=window.__MOCK; const sh=st.shops['shp_own']; const loc=(function(){ try{ return JSON.parse(localStorage.getItem('jb385_shop_local_v1:shp_own')||'{}'); }catch(e){ return {}; } })();
      return JSON.stringify({ put: st.calls.filter(x=>x==='PUT /owner/shop').length, note:(document.getElementById('v381OwnerNote')||{}).textContent, toast:(document.getElementById('ch3Toast')||{}).textContent,
        coverIdx: (sh.photos||[]).indexOf(sh.cover), nPhotos: (sh.photos||[]).length, gifLast: String((sh.photos||[])[4]||'').indexOf('data:image/gif')===0,
        pv: String(sh.promoVideo||'').slice(0,16), link: sh.promoVideoLink||'', kind: sh.promoVideoKind||'',
        locCoverIdx: (loc.photos||[]).length, locPv: String(loc.promoVideo||'').slice(0,16), locLink: loc.promoVideoLink||'' }); }""")
    check('④-14 [가게 정보 저장] → PUT /owner/shop 1회 · 「저장되었습니다.」 · 대표 사진(2번째) · GIF 원본 · 짧은 영상 · 홍보 링크가 서버와 로컬 캐시에 모두 저장',
          sv['put'] == 1 and '저장되었습니다.' in (sv['note'] or '') and sv['toast'] == '저장되었습니다.'
          and sv['coverIdx'] == 1 and sv['nPhotos'] == 5 and sv['gifLast'] and sv['pv'].startswith('data:video/')
          and sv['link'] == 'https://www.youtube.com/watch?v=dQw4w9WgXcQ' and sv['kind'] == 'youtube'
          and sv['locPv'].startswith('data:video/') and sv['locLink'] == 'https://www.youtube.com/watch?v=dQw4w9WgXcQ', sv)

    shot(pg, 'v388_owner_media_buttons_390.png')

    ev(pg, "() => { document.getElementById('v381OwnerPreviewBtn').click(); }"); pg.wait_for_timeout(1600)
    pv2 = J(pg, r"""() => { const ifr=document.getElementById('v388PromoIframe'); const slides=Array.from(document.querySelectorAll('.v381BookRoot .v388Slide'));
      const vid=document.querySelector('#v381OwnerBody .v388Slide video'); const img0=slides[0]?slides[0].querySelector('img'):null;
      return JSON.stringify({ preview: !!document.querySelector('[data-v381-preview]'), iframe: !!ifr, src: ifr?ifr.getAttribute('src'):'',
        n: slides.length, badge:(document.getElementById('v386GalBadge')||{}).textContent, firstSrc: img0?String(img0.src).slice(-30):'',
        coverSrc: String(jb381.owner.state().form.cover||'').slice(-30), vid: !!vid, vidSrc: vid?String(vid.src).slice(0,16):'' }); }""")
    check('④-15 [유저 화면으로 미리 보기] — 대표 사진이 첫 장 · 사진 5+영상 1 = 갤러리 1/6 · 유튜브 공식 플레이어 iframe(embed/dQw4w9WgXcQ…loop=1&playlist=)',
          pv2['preview'] and pv2['iframe'] and 'youtube.com/embed/dQw4w9WgXcQ' in pv2['src'] and 'rel=0&playsinline=1&mute=1&loop=1' in pv2['src']
          and pv2['n'] == 6 and pv2['badge'] == '갤러리 1/6' and pv2['firstSrc'] == pv2['coverSrc'] and pv2['vid'] and pv2['vidSrc'].startswith('data:video/'), pv2)
    ev(pg, "() => { document.getElementById('v381OwnerBackBtn').click(); }"); pg.wait_for_timeout(500)

    # =====================================================================
    print('\n[⑤ 61번 — [일반 모드 | 오너 모드] 탭바 스와이프 잠금]')
    # =====================================================================
    ev(pg, "() => { const b=document.querySelector('#v381OwnerModal [data-v381-act=\"closeOwner\"]'); if(b) b.click(); }"); pg.wait_for_timeout(700)
    ev(pg, "() => { window.__MOCK.index = ['shp_own']; jb381.book.state().view = 'shops'; document.querySelector('#ch3Tabs5 [data-tab=\"autoreserve\"]').click(); }"); pg.wait_for_timeout(1500)
    sb = J(pg, r"""() => { const bar=document.getElementById('v385SectorBar'); if (!bar) return JSON.stringify({bar:false});
      const r=bar.getBoundingClientRect(); const cx=Math.round(r.left+r.width/2), cy=Math.round(r.top+r.height/2);
      const g = window.jb377Swipe.findGroups ? window.jb377Swipe.findGroups(cx, cy) : [];
      return JSON.stringify({ bar:true, noSwipe: bar.getAttribute('data-no-swipe'), id: bar.id, role: bar.getAttribute('role'), cx, cy,
        groups: g.map(x=>x.list.id||x.list.className), inGroups: g.some(x=>x.list.id==='v385SectorBar'||/v385SectorBar/.test(String(x.list.className||''))) }); }""")
    check('⑤-1 사장님 계정 예약 홈 상단 [일반 모드 | 오너 모드](#v385SectorBar) 에 data-no-swipe="1" · v377 스와이프 그룹에서 제외',
          sb.get('bar') and sb['noSwipe'] == '1' and sb['id'] == 'v385SectorBar' and sb['inGroups'] is False, sb)
    # 탭바 위에서 왼쪽으로 스와이프 → 오너 모드로 안 바뀜
    ev(pg, "([x,y]) => window.__v388Swipe(x+80, y, x-80, y)", [sb['cx'], sb['cy']]); pg.wait_for_timeout(700)
    sw1 = J(pg, "() => JSON.stringify({ ownerOpen: !!(document.getElementById('v381OwnerModal') && !document.getElementById('v381OwnerModal').hidden), view: jb381.book.state().view, userOn: document.getElementById('v385SectorUser').classList.contains('on') })")
    check('⑤-2 [일반 모드 | 오너 모드] 탭바에서 왼쪽으로 밀어도 오너 모드로 전환되지 않음(일반 모드 유지)', sw1['ownerOpen'] is False and sw1['view'] == 'shops' and sw1['userOn'], sw1)
    # 오너 모드 안의 같은 탭바에서 반대 방향 스와이프 → 일반 모드로 안 닫힘
    ev(pg, "() => { document.getElementById('v385SectorOwner').click(); }"); pg.wait_for_timeout(1100)
    rb = J(pg, "() => { const bar=document.querySelector('#v381OwnerModal #v385SectorBar'); const r=bar.getBoundingClientRect(); return JSON.stringify([Math.round(r.left+r.width/2), Math.round(r.top+r.height/2), bar.getAttribute('data-no-swipe')]); }")
    ev(pg, "([x,y]) => window.__v388Swipe(x-80, y, x+80, y)", rb); pg.wait_for_timeout(700)
    sw2 = J(pg, "() => JSON.stringify({ ownerOpen: !!(document.getElementById('v381OwnerModal') && !document.getElementById('v381OwnerModal').hidden), ownerOn: !!(document.querySelector('#v381OwnerModal #v385SectorOwner')||{classList:{contains:()=>false}}).classList.contains('on'), noSwipe: document.querySelector('#v381OwnerModal #v385SectorBar').getAttribute('data-no-swipe') })")
    check('⑤-3 오너 모드 탭바(data-no-swipe=%s)에서 오른쪽으로 밀어도 일반 모드로 닫히지 않음(오너 모드 유지)' % rb[2], sw2['ownerOpen'] is True and sw2['ownerOn'] is True and sw2['noSwipe'] == '1', sw2)
    ev(pg, "() => { document.getElementById('v385SectorUser').click(); }"); pg.wait_for_timeout(900)
    sw3 = J(pg, "() => JSON.stringify({ ownerOpen: !!(document.getElementById('v381OwnerModal') && !document.getElementById('v381OwnerModal').hidden), view: jb381.book.state().view, userOn: document.getElementById('v385SectorUser').classList.contains('on') })")
    check('⑤-4 탭바 버튼 탭은 그대로 동작 — [일반 모드] 클릭 → 오너 모드 닫히고 예약 홈 유지', sw3['ownerOpen'] is False and sw3['view'] == 'shops' and sw3['userOn'], sw3)
    check('⑤-5 오너 모드·스와이프 구간 pageerror 0', errs == [], errs[:4])
    pg.close(); ctx.close()

    # =====================================================================
    print('\n[⑥ 360px · 다크 모드]')
    # =====================================================================
    ctx, pg, errs = fresh(360, 800, 'live')
    ev(pg, MOCK_JS); ev(pg, "() => { window.__jb381Loc = { lat: 13.75, lng: 100.56 }; }"); ev(pg, SEED_6)
    ev(pg, "() => { window.applyTheme('dark', true); }"); pg.wait_for_timeout(500)
    open_ch3(pg, 'friends'); open_booking(pg)
    hd = J(pg, r"""() => { const cols=Array.from(document.querySelectorAll('.v388Masonry .v388Col')); const cards=Array.from(document.querySelectorAll('#v381BkShops .v386Card'));
      const ads=Array.from(document.querySelectorAll('#v381BkShops .v388Ad')); const c0=cards[0]; const cs=c0?getComputedStyle(c0):null;
      const ad0=ads[0]; const ar=ad0?ad0.getBoundingClientRect():null;
      return JSON.stringify({ theme: document.documentElement.getAttribute('data-theme'), cols: cols.length, cards: cards.length, ads: ads.length,
        cardBg: cs?cs.backgroundColor:'', radius: cs?cs.borderRadius:'', adW: ar?Math.round(ar.width):0, adRight: ar?Math.round(ar.right):0, vw: window.innerWidth,
        docW: document.documentElement.scrollWidth, mainSW: document.getElementById('ch3Main').scrollWidth, mainCW: document.getElementById('ch3Main').clientWidth,
        cardW: c0?Math.round(c0.getBoundingClientRect().width):0, micHint: !!document.getElementById('v383MicHint'), refresh: !!document.getElementById('v388RefreshBtn'),
        adBgImg: ad0?getComputedStyle(ad0).backgroundImage.slice(0,30):'' }); }""")
    check('⑥-1 360px 다크 모드 예약 홈 — 메이슨리 2열(카드 6 + 광고 2) · 가로 넘침 0 · 카드 어두운 토큰(#1C2028) · 둥근 16px · 새로고침 버튼 · 말로 해 보세요 없음',
          hd['theme'] == 'dark' and hd['cols'] == 2 and hd['cards'] == 6 and hd['ads'] == 2 and hd['docW'] <= 360 and hd['mainSW'] <= hd['mainCW']
          and hd['cardBg'] == 'rgb(28, 32, 40)' and hd['radius'] == '16px' and 140 <= hd['cardW'] <= 180 and hd['adRight'] <= 360
          and hd['micHint'] is False and hd['refresh'], hd)
    shot(pg, 'v388_home_dark_360.png')
    ev(pg, "() => { document.querySelector('#v381BkShops .v386Card[data-shop=\"shp_a\"]').click(); }"); pg.wait_for_timeout(1800)
    dd = J(pg, r"""() => { const hero=document.getElementById('v381BkPhotos').getBoundingClientRect(); const dots=document.querySelectorAll('#v388HeroDots .v388HeroDot').length;
      const fill=document.getElementById('v388HeroProgFill'); return JSON.stringify({ heroW: Math.round(hero.width), heroH: Math.round(hero.height), dots, fill: !!fill,
        docW: document.documentElement.scrollWidth, mainSW: document.getElementById('ch3Main').scrollWidth, mainCW: document.getElementById('ch3Main').clientWidth,
        badge:(document.getElementById('v386GalBadge')||{}).textContent }); }""")
    check('⑥-2 360px 상세 — 사진 슬라이더 360 폭 풀와이드 · 점 5개 · 진행 바 · 가로 넘침 0 · 갤러리 1/5',
          dd['heroW'] == 360 and dd['dots'] == 5 and dd['fill'] and dd['docW'] <= 360 and dd['mainSW'] <= dd['mainCW'] and dd['badge'] == '갤러리 1/5', dd)
    check('⑥-3 360px 다크 pageerror 0', errs == [], errs[:4])
    pg.close(); ctx.close()

    browser.close()

print('\n============================================')
print('v388 QA 결과: PASS %d · FAIL %d' % (PASS, FAIL))
if FAILED:
    print('실패 항목:')
    for x in FAILED: print('  - ' + x)
sys.exit(0 if FAIL == 0 else 1)
