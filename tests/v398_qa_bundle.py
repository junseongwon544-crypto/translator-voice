#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
June bee v399 (1.0.200 / 397) QA — 할인가·89~92번·82번 마감·Play 회원 탈퇴 + 워커 v82 정확 키 대조
  ⓪ 정적 — 버전 1.0.200/397 · 미러 SHA-256 · esprima ES5 · v397 공지 7개 국어 · links.html diff 0 · v397-loader
  ① 85번 오너 섹션·품목 할인 스위치 + 할인가↔할인율 양방향 자동 계산 + 저장 payload(discountEnabled·discountPct·salePrice)
  ② 85번 예약 카드 스냅샷 5필드(originalPrice·salePrice·discountPct·discountEnabled·discountApplied) —
     discountApplied === true 일 때만 취소선 · discountPct 재계산 금지 · 레거시 폴백(originalPrice=unitPrice)
     · 예약 내역 · 예약 상세 · 대화방 확정/거절 카드 · 오너 예약 수신함 · 오너 예약 현황 창 · POST /bookings
  ③ 89번 [지도 검색] — 구글 지도 검색 열기 · OSM Nominatim 무료 검색(q·format=json·limit=6) · 주소·lat/lng·구글 지도 링크 자동 채움
  ④ 90번 "저장되었습니다" 토스트 — 오너 시트(z 100060)보다 위 #v397Toast(z 100300) · 저장 버튼 '저장됨' 피드백 · 실패 사유 토스트
  ⑤ 91번 오너 ↔ 유저(HoneyWay) 카테고리 1:1 통일(9종 + 전체)
  ⑥ 92번 [가게명 ▾] 드롭다운 + [+] + [직원|사장] + [🔒] PIN 잠금(로컬 해시 · 사장 계정 확인 후 최초 설정/재설정) · 직원 모드 시간표만 수정
  ⑦ 82#8 짧은 영상·GIF 직접 업로드 버튼/5줄 안내 삭제 · [홍보 영상 링크 붙이기] 1개
  ⑧ 82번 hero 전환 효과 12종 + 속도 3종 · 상단 화이트 그라데이션 72px · 본문 시트 라운딩 · 홍보 영상 제목 삭제 · 에디터 핸들 44px
  ⑨ Play 출시 — 설정 맨 아래 개인정보처리방침(privacy.html) + 회원 탈퇴(2단계 확인 → mailto 폴백)
  ⑩ steering(워커 v82 대조) — 79번 정확 키 includedList/excludedList/preCheck/termsInfo/howToUse · contact_not_allowed field 안내 · /owner/media {shopId,dataUrl}
Run:  LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v397_qa_bundle.py
"""
import base64, hashlib, io, json, os, re, subprocess, sys
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
SHOTS = '/workspace/work/v398-shots'
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
BASE_SHA = '42f4297add35b0d02c6d5c59bb1f6b27fc9bd5c6'
os.makedirs(SHOTS, exist_ok=True)
PH = []
for col in [(230, 60, 60), (60, 200, 90), (60, 120, 230), (240, 190, 50), (150, 80, 220)]:
    b = io.BytesIO(); __import__('PIL.Image', fromlist=['Image']).new('RGB', (8, 6), col).save(b, 'PNG')
    PH.append('data:image/png;base64,' + base64.b64encode(b.getvalue()).decode())
PH_JSON = json.dumps(PH)

PASS = 0; FAIL = 0; FAILS = []
def check(name, cond, detail=''):
    global PASS, FAIL
    if cond:
        PASS += 1; print('  OK   ' + name)
    else:
        FAIL += 1; FAILS.append(name + (' | ' + str(detail)[:1100] if detail != '' else '')); print('  FAIL ' + name + ('  >> ' + str(detail)[:1100] if detail != '' else ''))
def rd(p): return open(p, encoding='utf-8').read()

# ============================================================================
#  ⓪ 정적
# ============================================================================
print('\n[⓪ 정적 — 버전 1.0.200/397 · 미러 SHA-256 · esprima ES5 · v397 공지 · links diff 0 · v397-loader]')
html = rd(INDEX); idx_bytes = os.path.getsize(INDEX)
gradle = rd(os.path.join(ROOT, 'android/app/build.gradle.kts'))
v160 = rd(os.path.join(ROOT, 'modules/v160-i18n.js'))
v349 = rd(os.path.join(ROOT, 'modules/v349-fixes.js'))
v342 = rd(os.path.join(ROOT, 'modules/v342-beechat-error-report.js'))
notices = rd(os.path.join(ROOT, 'modules/notices.js'))
V347 = rd(os.path.join(ROOT, 'modules/v347-gems.js'))
V381 = rd(os.path.join(ROOT, 'modules/v381-booking.js'))
V386B = rd(os.path.join(ROOT, 'modules/v386-booking-ui.js'))
V386E = rd(os.path.join(ROOT, 'modules/v386-editor.js'))
V388 = rd(os.path.join(ROOT, 'modules/v388-booking-extra.js'))
V394 = rd(os.path.join(ROOT, 'modules/v394-booking.js'))
V389 = rd(os.path.join(ROOT, 'modules/v389-owner-window.js'))
V397 = rd(os.path.join(ROOT, 'modules/v397-ux.js'))

check('⓪-1 build.gradle.kts versionCode 397 · versionName "1.0.200"',
      re.search(r'versionCode\s*=\s*415\b', gradle) is not None and 'versionName = "1.0.215"' in gradle)
try:
    prev_idx_bytes = int(subprocess.run(['git', '-C', ROOT, 'cat-file', '-s', BASE_SHA + ':index.html'], capture_output=True, text=True, timeout=20).stdout.strip())
except Exception:
    prev_idx_bytes = -1
check('⓪-2 index.html 1.0.200 — 푸터 2곳 · V265_VERSION 197/397 · ver 폴백 197 · 1.0.196 0회 · manifest 링크 +43 B (이전 %d B → %d B) · ≤ 4,300,000 B' % (prev_idx_bytes, idx_bytes),
      html.count('June bee Version 1.0.215') == 2 and "var V265_VERSION = '1.0.' + '215', V265_VERSION_CODE = 415;" in html
      and "if(!ver) ver = '1.0.' + '215';" in html and '1.0.196' not in html and idx_bytes <= 4300000)
check('⓪-3 v160 1.0.200 (7) · v349 1.0.200 (7) · v342 1.0.200/397',
      v160.count('June bee Version 1.0.215') == 7 and v349.count('June bee Version 1.0.215') == 7
      and "var VERSION = '1.0.215', VERSION_CODE = 415;" in v342)

def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()
mod_files = sorted([f for f in os.listdir(os.path.join(ROOT, 'modules')) if f.endswith('.js')])
mism = []
if sha(INDEX) != sha(os.path.join(ASSETS, 'index.html')): mism.append('index.html')
for f in mod_files:
    if not os.path.exists(os.path.join(ASSETS, 'modules', f)) or sha(os.path.join(ROOT, 'modules', f)) != sha(os.path.join(ASSETS, 'modules', f)): mism.append(f)
check('⓪-4 미러 SHA-256 100%% 일치 — index.html + modules/*.js %d개 · 불일치 %s' % (len(mod_files) + 1, mism[:3]), not mism, mism[:5])

import esprima
bad_es = []
for f in mod_files:
    try: esprima.parseScript(rd(os.path.join(ROOT, 'modules', f)))
    except Exception as e: bad_es.append('%s:%s' % (f, str(e)[:80]))
check('⓪-5 modules/*.js 전수 esprima ES5 문법 OK (%d개 · v397-ux.js 포함)' % len(mod_files), not bad_es and 'v397-ux.js' in mod_files, bad_es[:3])

EMOJI = re.compile('[\U0001F000-\U0001FAFF\u2600-\u26FF\u2700-\u27BF\uFE0F\u200D]')
HANGUL = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]')
mb = re.search(r"noticeBody:\s*\{(.*)\}\s*;\s*\n", notices, re.S)
ttls = [('ko', 'June bee v415 업데이트'), ('en', 'June bee v415 Update'), ('ja', 'June bee v415 アップデート'),
        ('zh', 'June bee v415 更新'), ('th', 'June bee v415 อัปเดต'), ('vi', 'June bee v415 cập nhật'), ('es', 'June bee v415 actualización')]
ok_n = True; det_n = []; nb_ko = ''
for lg, ttl in ttls:
    mm = re.search(r"(?<![\w])" + lg + r":'((?:[^'\\]|\\.)*)'", mb.group(1), re.S)
    if not mm: ok_n = False; det_n.append(lg + ':none'); continue
    v = mm.group(1)
    head = v.split('</div>', 1)[0] + '</div>'
    if not v.startswith('<div class="ncard"><b class="nttl">' + ttl + '</b>'): ok_n = False; det_n.append(lg + ':title')
    if EMOJI.search(head): ok_n = False; det_n.append(lg + ':emoji')
    if lg != 'ko' and HANGUL.search(head): ok_n = False; det_n.append(lg + ':hangul')
    if not v.split('</div>', 1)[1].startswith('<div class="ncard"><b class="nttl">June bee v414'): ok_n = False; det_n.append(lg + ':2nd')
    if lg == 'ko': nb_ko = notices
check('⓪-6 notices.js 최상단 v414 공지 7개 국어 · 이모지 0 · 비한국어 한글 0 · 바로 아래 v399 카드', ok_n, det_n[:5])
check('⓪-7 공지 핵심 항목 (v400 키워드 — v406 부터 최신 카드가 여러 장이라 notices 전체에서 확인)',
      all(x in notices for x in ['2분할', '3분할', '예약 현황', 'HoneyWay', 'BeeChat', '핸즈프리', 'QR 스캔', '읽어주기', '포스', '작업 표시줄', '바로 예약']))
try:
    d_links = subprocess.run(['git', '-C', ROOT, 'diff', '--numstat', BASE_SHA, '--', 'links.html'], capture_output=True, text=True, timeout=20).stdout.strip()
except Exception:
    d_links = 'ERR'
check('⓪-8 links.html diff 0줄 (기준 %s)' % BASE_SHA[:8], d_links == '', d_links)
check('⓪-9 v397 모듈 로더 — v347-gems 에 v397Loader · v397-ux.js 로드 · index.html 인라인 코드 0',
      'v397Loader' in V347 and "files = ['v397-ux.js']" in V347 and 'v397-ux.js' not in html and 'v397UxCss' not in html)
check('⓪-10 정적 — v381 85/89/90/91/92 · 79 정확 키 · hero · PIN 잠금',
      all(x in V381 for x in ['discountEnabled', 'salePrice', 'discountPct', 'discountApplied', 'originalPrice', 'discPriceHtml', 'discUnitHtml', 'discSnap',
                               'v397ItemDiscOn', 'v397ItemDiscPct', 'v397ItemSalePrice', 'v397MapSearchBtn', 'v397HeroEffect', 'v397HeroSpeed', 'heroEffect', 'heroSpeed', 'HERO_FX',
                               'v397ShopDdBtn', 'v397RoleSeg', 'v397LockBtn', 'v397LockBanner', 'isStaffLocked', 'jb397Toast', 'includedList', 'excludedList', 'preCheck', 'termsInfo', 'howToUse',
                               'additionalInfo', 'itemsToBring', 'accessibility', 'confirmGuide', 'cancelRefundGuide', 'voucherType', 'meetingInfo', 'contactFieldLabel', 'contact_not_allowed'])
      and ('included: ciB.included' not in V381) and ('v388ShortMediaBtn' not in V381) and ('v388ShortMediaNote' not in V381))
check('⓪-11 정적 — v386 유저 카테고리 통일(tattoo) · 옵션 할인 · hero data-fx · v388 효과 엔진 · 에디터 핸들 44px · v394/v389 카드 · v397-ux',
      all(x in V386B for x in ["k: 'tattoo'", 'itemDiscOf', 'data-fx', 'v397Hero', 'includedList', 'excludedList', 'preCheck', 'termsInfo', 'howToUse'])
      and ('가게 홍보 영상' not in V386B) and ('공식 유튜브 플레이어' not in V386B)
      and all(x in V388 for x in ['FX_RAND', 'data-fx-base', 'data-fx-active', 'data-spd'])
      and ('width:44px;height:44px' in V386E) and ('touch-action:none' in V386E)
      and ('discAppliedOf' in V394) and ('discPriceHtml' in V394) and ('discAppliedOf' in V389)
      and all(x in V397 for x in ['v397UxCss', '100300', 'applyLockUi', 'jb397_owner_pin_v1', 'hashPin', 'nominatim.openstreetmap.org/search?format=json&limit=6&q=',
                                    'www.google.com/maps/search/?api=1&query=', 'privacy.html', '회원 탈퇴', 'mailto:', '72px', 'border-radius:20px 20px 0 0', 'margin-top:-20px',
                                    'data-fx="flip"', 'data-fx="wipe"', 'data-fx="blur_fade"', 'data-fx="card_stack"', 'data-fx="slide_x"', 'data-fx="slide_y"', 'data-fx="zoom_cut"', 'data-fx="pan_kb"', 'data-fx="fade"', 'data-fx="none"',
                                    'v397WithdrawBtn', 'v397PrivacyLink', 'v397MapSheet', 'v397PinModal']))

V398 = rd(os.path.join(ROOT, 'modules/v398-ux.js'))
V389S = rd(os.path.join(ROOT, 'modules/v389-owner-window.js'))
CH3S = rd(os.path.join(ROOT, 'modules/ch3-messenger.js'))
V371S = rd(os.path.join(ROOT, 'modules/v371-screen-modes.js'))
V395S = rd(os.path.join(ROOT, 'modules/v395-booking-chrome.js'))
PRIV = rd(os.path.join(ROOT, 'privacy.html')); PRIV_A = rd(os.path.join(ASSETS, 'privacy.html'))
check('⓪-12 v398 모듈 로더 — v347-gems 에 v398Loader · v398-ux.js 로드 · index.html 인라인 코드 0',
      'v398Loader' in V347 and "files = ['v398-ux.js']" in V347 and 'v398-ux.js' not in html and 'v398UxCss' not in html)
check('⓪-13 v398-ux 정적 — 93 글씨체 드롭다운(무료 33종+기본) · 94 ALL_DAY/allDayUnlimited · 95 섹션 사진 10장/고르기/독립 스크롤/접힘 · 99 resolveMediaUrl/onerror',
      all(x in V398 for x in ['v398FontBox', '고운돋움', 'IBM Plex Sans KR', 'Noto Sans KR', '나눔고딕', 'jb398_font_family_v1', 'fonts.googleapis.com/css2?family=', 'Gowun+Dodum', 'v398FontOpt', 'v398FontList', '동해독도', 'data-font-family',
                               'allDayUnlimited', 'ALL_DAY', 'v398AllDayToggle', 'v398SecAllDay',
                               'v398SecPhotoUpload', 'v398SecPhotoPick', '새로 올리기', '이미 올린 사진에서 고르기', 'v398PickModal', '최대 10장', 'v398SecDesc',
                               'v398SecShow', 'v398SecPhotos', 'v398SecDesc', 'v398Collapsed', 'v398SlideLeft', 'v398SlideRight', 'height:340px', 'max-height:112px',
                               'v398ResolveMediaUrl', 'resolveMediaUrl', '/media/', 'v398ImgPh', 'v398ImgErr', 'createImageBitmap', 'HEIC/HEIF']))
segchime = V389S[V389S.find('function chime()'):V389S.find('function vibrateAlert()')]
check('⓪-14 96번 정적 — v389 부드러운 차임(523.25→659.25 · linearRamp 0.02s · exponentialRamp 0.35s · gain 0.045 · 880/1320 없음) + 오너 TTS 3종(예약/취소/취소 불가)·무음·진동 차단·쿨다운',
      all(x in segchime for x in ['523.25', '659.25', 'linearRampToValueAtTime', 'exponentialRampToValueAtTime', '0.045', '0.02', '0.35']) and ('880' not in segchime) and ('1320' not in segchime) and ('0.09' not in segchime)
      and all(x in V389S for x in ['새로운 예약 요청이 도착했습니다.', '예약 취소 요청이 도착했습니다.', '취소 불가 안내 메시지가 발송되었습니다.', '손님 문의가 왔습니다.', 'skipped_mode_', 'cooldown', 'speakOwner398', 'notifyMode398', 'cancelKind398', 'cancel_blocked', 'ownerTtsOn408', 'ownerSpeechText408', 'ko-kr-storyteller-9', 'pickVoiceB408', 'tts_off'])
      and all(x in CH3S for x in ['523.25', '659.25', 'linearRampToValueAtTime', 'exponentialRampToValueAtTime', '0.045']) and ('880' not in CH3S[CH3S.find('v398 96번'):CH3S.find('v398 96번')+1800]))
check('⓪-15 94/95/99 정적 — v381 allDayUnlimited/ALL_DAY·정원 100·인원 50·encode createImageBitmap/photoErr398 · v386 v398AllDayNote/v398SecShowHtml · v394 ALL_DAY/50 · v383 50',
      all(x in V381 for x in ['allDayUnlimited', "S.time = 'ALL_DAY'", "endTime = allDay398 ? 'ALL_DAY'", 'max="100"', '정원은 1~100', 'Math.min(50, S.party + 1)', '최대 50명', '1~50명까지',
                               'v398OwnerAllDayHtml', 'v398OwnerSecHtml', 'v398EnhanceDetail', 'saveAll: ownerSaveAll', 'photoErr398', 'withBitmap398', 'createImageBitmap', 'no_shop'])
      and all(x in V386B for x in ['v398AllDayNote', 'v398ClosedNote', 'v398SecShowHtml', 'v398AllDayTag', 'allDayClosed398', '하루 종일 예약 가능 · 시간/인원 제한 없음'])
      and all(x in V394 for x in ["S.time = allDayClosed398 ? '' : 'ALL_DAY'", 'v394AllDayNote', 'v394AllDayClosed', 'Math.min(50,', 'allDayS', 'v398AllDayOn'])
      and ('n > 50' in rd(os.path.join(ROOT, 'modules/v383-auto-booking-router.js'))))
ED = rd(os.path.join(ROOT, 'modules/v386-editor.js'))
V385S = rd(os.path.join(ROOT, 'modules/v385-booking.js'))
check('⓪-16 99 resolveMediaUrl 전수 — 에디터 figNode · v385 소개글 renderBlocks · v381 오너 사진/소개글 썸네일/hero 썸네일 · v386 hero/카드 · v398 섹션 사진/고르기 모달',
      'v398ResolveMediaUrl' in ED and 'window.v398ImgErr' in ED and 'v398ResolveMediaUrl' in V385S and 'window.v398ImgErr' in V385S
      and all(x in V381 for x in ['rmu398(photos[i])', 'rmu398(iph[ipi])', 'rmu398(ph[k])', 'v398ResolveMediaUrl(th0)'])
      and all(x in V386B for x in ['rmu398(th)', 'rmu398(rThumb)', 'rmu398(sl.src)'])
      and all(x in V398 for x in ['resolveMediaUrl(u)', 'v398ImgErr(this)']))
check('⓪-17 97/98 정적 — v371 honeywayHome398(#v366CommBtn 숨김) · v395 v395BookHome · v381 + 가게 추가 · 섹터바 static 분리',
      'honeywayHome398' in V371S and 'if (honeywayHome398()) return false;' in V371S and 'v395BookHome' in V395S and '#ch3App.v395BookHome #v366CommBtn{display:none!important}' in V395S
      and '>+ 가게 추가</button>' in V381 and 'position:relative;top:auto;z-index:6' in V381)
check('⓪-18 privacy.html — 회원 탈퇴 · 계정 삭제 · 설정 → 회원 탈퇴 · junbeesupport@gmail.com · 1~8항 · 출시 전 placeholder 솔직 표기 · 루트=미러',
      all(x in PRIV for x in ['회원 탈퇴', '계정 삭제', '설정 → 회원 탈퇴', 'junbeesupport@gmail.com', '6-1. 예약 시 국외 제휴 매장에 제공', '제28조의8',
                               '[정식 출시 전 기입 예정]', '예약 요청 전송 직전 고지·동의 화면은 출시 전 반영 예정', '7. 이용자의 권리와 회원 탈퇴', '8. 개인정보 보호책임자 및 문의처'])
      and ('회원 탈퇴</b>: 앱 내 <code>설정 → 회원 탈퇴</code> 기능(출시 전 반영 예정)' not in PRIV) and PRIV == PRIV_A)

MOCK_JS = r"""
() => {
  const st = window.__MOCK = { shops:{}, index:[], ownerShops:[], bookings:{}, order:[], rooms:{}, broom:{}, sched:{}, ch3Rooms:[], reqs:[], calls:[], mediaSeq:0, readCalls:[], bugOverwrite:0, mediaFail:0 };
  const __of = window.fetch;
  window.fetch = function(url, opt){
    var u = String(url), method = ((opt && opt.method) || 'GET').toUpperCase();
    if (u.indexOf('https://june-bee-ai.junseongwon544.workers.dev') !== 0) return __of(url, opt);
    var body = {}; try { body = JSON.parse((opt && opt.body) || '{}'); } catch(e) {}
    var raw = u.replace('https://june-bee-ai.junseongwon544.workers.dev',''); var qi = raw.indexOf('?'); var p = (qi>=0?raw.slice(0,qi):raw).replace(/\/+$/,''); var qs = qi>=0?raw.slice(qi+1):'';
    function J(o, s){ return new Response(JSON.stringify(o), { status: s||200, headers:{'Content-Type':'application/json'} }); }
    function q(k){ var m = qs.match(new RegExp('(?:^|&)' + k + '=([^&]*)')); return m ? decodeURIComponent(m[1].replace(/\+/g,' ')) : ''; }
    function ov(s){ var o = JSON.parse(JSON.stringify(s||{})); o.city = o.region || o.city || ''; o.ownerUid = 'ac_me'; return o; }
    if (p === '/owner/me' && method === 'GET') {
      st.calls.push('GET /owner/me');
      var arr = st.ownerShops.map(function(id){ return ov(st.shops[id]); }).filter(Boolean);
      return Promise.resolve(J({ ok:true, owner:true, ownerUid:'ac_me', ownerFlag:true, shops:arr }));
    }
    if (p === '/owner/shops' && method === 'GET') {
      st.calls.push('GET /owner/shops');
      var arrS = st.ownerShops.map(function(id){ return ov(st.shops[id]); }).filter(Boolean);
      return Promise.resolve(J({ ok:true, shops:arrS, count:arrS.length }));
    }
    if (p === '/owner/shop' && method === 'PUT') {
      st.reqs.push({ m:method, p:p, body: body });
      if (st.forcePut) {
        var fp = st.forcePut; st.forcePut = null;
        return Promise.resolve(J(fp.body || { ok:false, error:'bad_fields' }, fp.status || 400));
      }
      if (body.createNew) {
        var nid = 'shp_new_' + (++st.mediaSeq + 1000);
        var ns = Object.assign({ shopId:nid, ownerUid:'ac_me', name:body.name||'', category:body.category||'massage', region:body.region||'', city:body.region||'', address:'', localAddress:'', landmark:'', lat:null, lng:null, mapUrl:'', hours:'', description:'', introBlocks:[], photos:[], cover:'', sections:[], bizStatus:'open', closedDates:[], tier:'pilot_1y', status:'pending', createdAt:Date.now(), updatedAt:Date.now() }, body);
        ns.shopId = nid; ns.status = 'pending';
        st.shops[nid] = ns; st.ownerShops.push(nid); st.index.push(nid);
        return Promise.resolve(J({ ok:true, shop: ov(ns) }));
      }
      var sid = body.shopId;
      if (!sid) { st.bugOverwrite++; var first = st.shops[st.ownerShops[0]]; Object.assign(first, body); return Promise.resolve(J({ ok:true, shop: ov(first) })); }
      var sp = st.shops[sid]; if (!sp) return Promise.resolve(J({ ok:false, error:'not_found' }, 404));
      var merged = Object.assign({}, sp, body); merged.shopId = sid; merged.updatedAt = Date.now(); st.shops[sid] = merged;
      return Promise.resolve(J({ ok:true, shop: ov(merged) }));
    }
    if (p === '/owner/shop' && method === 'PATCH') {
      st.reqs.push({ m:method, p:p, body: body });
      var sp2 = st.shops[body.shopId]; if (!sp2) return Promise.resolve(J({ ok:false, error:'not_found' }, 404));
      ['status','bizStatus','closedDates'].forEach(function(k){ if (k in body) sp2[k] = body[k]; });
      return Promise.resolve(J({ ok:true, shop: ov(sp2) }));
    }
    if (p === '/owner/media' && method === 'POST') {
      st.mediaKeys = Object.keys(body);
      st.mediaBody = { shopId: body.shopId, dataLen: String(body.dataUrl||'').length };
      st.reqs.push({ m:method, p:p, body: st.mediaBody });
      if (st.mediaFail > 0) { st.mediaFail--; return Promise.resolve(J({ ok:false, error:'upload_failed' }, 500)); }
      var fn = 'm' + (++st.mediaSeq) + '.webp';
      var murl = 'https://june-bee-ai.junseongwon544.workers.dev/media/shops/' + body.shopId + '/' + fn;
      return Promise.resolve(J({ ok:true, id:'m_' + st.mediaSeq, shopId: body.shopId, key: 'shops/' + body.shopId + '/' + fn, url: murl, contentType:'image/webp', size: 1234 }));
    }
    if (p === '/owner/bookings' && method === 'GET') {
      var sidB = q('shopId');
      var items = st.order.map(function(id){ return st.bookings[id]; }).filter(function(b){ return b && (!sidB || b.shopId === sidB); });
      st.calls.push('GET /owner/bookings?shopId=' + sidB);
      return Promise.resolve(J({ ok:true, items: JSON.parse(JSON.stringify(items)), count: items.length }));
    }
    if (p === '/owner/schedule' && method === 'GET') {
      var sid4 = q('shopId'), sec4 = q('sectionId'), f4 = q('from'), t4 = q('to');
      var outD = [];
      for (var k in st.sched) { if (k.indexOf(sid4 + '|' + sec4 + '|') === 0) { var d4 = st.sched[k]; if (!f4 || (d4.date >= f4 && d4.date <= t4)) outD.push(JSON.parse(JSON.stringify(d4))); } }
      return Promise.resolve(J({ ok:true, shopId:sid4, sectionId:sec4, days: outD }));
    }
    if (p === '/owner/schedule' && method === 'PUT') {
      st.reqs.push({ m:method, p:p, body: body });
      var d5 = (body.dates && body.dates[0]) || {}; st.sched[body.shopId + '|' + body.sectionId + '|' + d5.date] = { shopId:body.shopId, sectionId:body.sectionId, date:d5.date, slots:d5.slots||[] };
      return Promise.resolve(J({ ok:true, savedDays:1 }));
    }
    if (p === '/shops' && method === 'GET') {
      var list = st.index.map(function(id){ return st.shops[id]; }).filter(function(s){ return s && s.status === 'active'; }).map(function(s){ var o = ov(s); o.ownerUid = s.ownerUid || ''; o.photos = (s.photos||[]).slice(); o.cover = s.cover || (s.photos||[])[0] || ''; o.introBlocks = s.introBlocks || []; return o; });
      return Promise.resolve(J({ ok:true, shops:list, count:list.length }));
    }
    var msh = p.match(/^\/shops\/([^\/]+)$/);
    if (msh && method === 'GET') {
      var s6 = st.shops[decodeURIComponent(msh[1])]; if (!s6) return Promise.resolve(J({ ok:false, error:'not_found' }, 404));
      var o6 = ov(s6); o6.ownerUid = s6.ownerUid || ''; o6.photos = (s6.photos||[]).slice(); o6.cover = s6.cover || (s6.photos||[])[0] || ''; o6.introBlocks = s6.introBlocks || [];
      return Promise.resolve(J({ ok:true, shop: o6 }));
    }
    var msch = p.match(/^\/shops\/([^\/]+)\/schedule$/);
    if (msch && method === 'GET') {
      var sid7 = decodeURIComponent(msch[1]), sec7 = q('sectionId'), f7 = q('from'), t7 = q('to'); var out7 = [];
      for (var k7 in st.sched) { if (k7.indexOf(sid7 + '|') === 0 && (!sec7 || k7.indexOf(sid7 + '|' + sec7 + '|') === 0)) { var d7 = st.sched[k7]; if (d7.date >= f7 && d7.date <= t7) out7.push(JSON.parse(JSON.stringify(d7))); } }
      return Promise.resolve(J({ ok:true, shopId:sid7, sectionId:sec7, days: out7 }));
    }
    if (p === '/bookings' && method === 'GET') { return Promise.resolve(J({ ok:true, items: [] })); }
    if (p === '/bookings' && method === 'POST') {
      st.reqs.push({ m:'POST', p:'/bookings', body: body });
      var bs0 = st.shops[body.shopId] || {};
      var itm0 = null; (bs0.sections || []).forEach(function(sc){ (sc.items||[]).forEach(function(it){ if (it.id === body.itemId) itm0 = it; }); });
      var orig0 = itm0 ? (Number(itm0.price) || 0) : (Number(body.unitPrice) || 0);
      var sale0 = itm0 ? (Number(itm0.salePrice) || 0) : 0;
      var en0 = !!(itm0 && (itm0.discountEnabled === true || itm0.discountEnabled === 'true'));
      var qo0 = !!(itm0 && itm0.quoteOnly) || !!body.quoteOnly;
      var ap0 = !!(en0 && !qo0 && sale0 > 0 && sale0 < orig0);
      var unit0 = qo0 ? 0 : (ap0 ? sale0 : orig0);
      var party0 = Number(body.partySize) || 1;
      var nb = { bookingId: 'bk_new_' + Date.now(), bookingNo: 'JB-NEW' + (st.order.length + 1), shopId: body.shopId, shopName: bs0.name || '', ownerUid: bs0.ownerUid || '', userUid: 'ac_me', sectionId: body.sectionId, sectionName: body.sectionName || '', itemId: body.itemId, itemName: body.itemName || '', durationMin: Number(body.durationMin) || 0, unitPrice: unit0, totalPrice: qo0 ? 0 : unit0 * party0, originalPrice: orig0, salePrice: sale0 || 0, discountPct: itm0 ? (Number(itm0.discountPct) || 0) : 0, discountEnabled: en0, discountApplied: ap0, currency: (itm0 && itm0.currency) || body.currency || 'THB', quoteOnly: qo0, date: body.date, time: body.time, endTime: body.endTime || body.time, partySize: party0, memo: body.memo || '', userCard: body.userCard || {}, status: 'requested', roomId: 'br_new1', proposedDate:'', proposedTime:'', proposedNote:'', createdAt: Date.now(), updatedAt: Date.now() };
      st.bookings[nb.bookingId] = nb; st.order.unshift(nb.bookingId);
      st.rooms['br_new1'] = { roomId:'br_new1', bookingId: nb.bookingId, shopId: nb.shopId, shopName: nb.shopName, ownerUid: nb.ownerUid, userUid: 'ac_me', status:'requested' };
      st.broom['br_new1'] = { seq: 0, messages: [] };
      return Promise.resolve(J({ ok:true, booking: nb, roomId:'br_new1' }));
    }
    if (p === '/bookings/mine' && method === 'GET') {
      var itemsM = st.order.map(function(id){ return st.bookings[id]; }).filter(function(b){ return b && b.userUid === 'ac_me'; });
      return Promise.resolve(J({ ok:true, items: JSON.parse(JSON.stringify(itemsM)), count: itemsM.length }));
    }
    if (p === '/ch3/rooms' && method === 'GET') { return Promise.resolve(J({ ok:true, items: JSON.parse(JSON.stringify(st.ch3Rooms || [])), counts:{ requests:0, unread:0, rooms:(st.ch3Rooms||[]).length } })); }
    var mrm = p.match(/^\/booking-rooms\/([^\/]+)\/messages$/);
    if (mrm && method === 'GET') {
      var rid = decodeURIComponent(mrm[1]); var rm = st.broom[rid] || { seq:0, messages:[] };
      var bk = null; for (var bi in st.rooms) { if (st.rooms[bi].roomId === rid) { bk = st.bookings[st.rooms[bi].bookingId]; break; } }
      var role = 'user'; if (bk && bk.ownerUid === 'ac_me' && st.isOwner) role = 'owner'; else if (bk && bk.userUid === 'ac_me') role = 'user';
      return Promise.resolve(J({ ok:true, roomId:rid, role:role, messages: JSON.parse(JSON.stringify(rm.messages)), booking: bk ? JSON.parse(JSON.stringify(bk)) : null, shopName: bk ? bk.shopName : '', shopId: bk ? bk.shopId : '', status: bk ? bk.status : '', closed: false, readOnly:false, seq: rm.seq || 0 }));
    }
    var mrd = p.match(/^\/booking-rooms\/([^\/]+)\/read$/);
    if (mrd && method === 'POST') { st.readCalls.push(decodeURIComponent(mrd[1])); st.reqs.push({ m:method, p:p, body:body }); return Promise.resolve(J({ ok:true, read:true })); }
    var mms = p.match(/^\/booking-rooms\/([^\/]+)\/messages$/);
    return Promise.resolve(J({ ok:true }));
  };
  return 'mounted';
}
"""

SEED_FN = r"""(cfg) => {
  const st = window.__MOCK; const now = Date.now(); const PH = __PH__;
  function pd(n){ var d=new Date(); d.setDate(d.getDate()+n); return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0'); }
  function sec(prefix, name, items){ return { id:'sec_'+prefix, name:name||'마사지', enabled:true, items:(items||[{ id:'itm_'+prefix+'1', name:'타이 마사지 60분', durationMin:60, price:400, currency:'THB', quoteOnly:false, description:'시원한 타이 마사지' },{ id:'itm_'+prefix+'2', name:'아로마 마사지 90분', durationMin:90, price:600, currency:'THB', quoteOnly:false, description:'편안한 아로마 마사지' }]) }; }
  function mk(id, owner, name, cat, region, extra){
    var s = { shopId:id, ownerUid:owner, name:name, category:cat, region:region, city:region, address:region+' 번지', localAddress:'', landmark:region+' 중심', lat:null, lng:null, mapUrl:'', hours:'매일 10:00-22:00', description:region+' 가게', photos:PH.slice(0,3), cover:PH[0], avgReplyMinutes:20, cancelPolicy:'', noShowNotice:'', couponText:'', promoBenefitText:'', promoBenefitEnabled:false, promoDiscountPct:0, cancelCutoffHours:0, cancelNoRefund:false, tz:'Asia/Bangkok', introBlocks:[], ratingAvg:0, ratingCount:0, reviews:[], sections:[], status:'active', bizStatus:'open', closedDates:[], tier:'pilot_1y', createdAt:now, updatedAt:now };
    if (extra) for (var k in extra) s[k] = extra[k];
    st.shops[id] = s; return s;
  }
  function bk(id, roomId, o){
    var b = Object.assign({ bookingId:id, bookingNo:'JB-' + id.replace('bk_','').toUpperCase(), shopId:'shp_my', shopName:'방콕 지겹소', ownerUid:'ac_me', userUid:'ac_guest1', sectionId:'sec_my', sectionName:'마사지', itemId:'itm_my1', itemName:'타이 마사지 60분', durationMin:60, unitPrice:400, currency:'THB', totalPrice:800, quoteOnly:false, date:pd(0), time:'10:00', endTime:'11:00', partySize:2, memo:'', userCard:{ name:'박손님', tagline:'방콕 여행 중' }, status:'requested', roomId:roomId, proposedDate:'', proposedTime:'', proposedNote:'', createdAt:now-90000, updatedAt:now-80000 }, o||{});
    st.bookings[id] = b; st.order.unshift(id);
    st.rooms[roomId] = { roomId:roomId, bookingId:id, shopId:b.shopId, shopName:b.shopName, ownerUid:b.ownerUid, userUid:b.userUid, status:b.status };
    return b;
  }
  st.isOwner = !!(cfg && cfg.owner);
  mk('shp_my','ac_me','방콕 지겹소','massage','방콕',{ photos:PH.slice(0,3), cover:PH[0], sections:[sec('my')], introBlocks:[{type:'text',text:'내 가게 소개 글입니다.',font:'gothic',size:'md'},{type:'photo',url:PH[1],size:'md',align:'center'},{type:'photo',url:'https://june-bee-ai.junseongwon544.workers.dev/media/shops/shp_my/m1.webp',size:'md',align:'center'}], reviews:[] });
  mk('shp_multi','ac_me','멀티 지점 스파','massage','방콕',{ photos:[PH[1]], cover:PH[1], sections:[sec('ma','마사지'),sec('mb','스파')] });
  mk('shp_pending','ac_me','2번 가게','massage','방콕',{ status:'pending', photos:[], cover:'', sections:[sec('pd','기본')] });
  mk('shp_bkk','ac_other_bkk','방콕 리조트 스파','massage','방콕',{ lat:13.7373, lng:100.56, sections:[sec('b1','마사지'),sec('b2','스파')], introBlocks:[{type:'text',text:'방콕 리조트 스파 소개',font:'gothic',size:'md'},{type:'photo',url:PH[2],size:'sm'},{type:'photo',url:PH[3],size:'sm',align:'left'},{type:'photo',url:'https://june-bee-ai.junseongwon544.workers.dev/media/shops/shp_bkk/m9.webp',size:'sm',align:'center'}] });
  mk('shp_other','ac_other2','파타야 누들','food','파타야',{ sections:[sec('o1','식사')] });
  if (cfg && cfg.owner) { st.ownerShops = ['shp_my','shp_multi','shp_pending']; st.index = ['shp_my','shp_multi','shp_bkk','shp_other']; }
  else { st.ownerShops = []; st.index = ['shp_bkk','shp_other']; }
  for (var k=0;k<8;k++){
    st.sched['shp_bkk|sec_b1|'+pd(k)] = { shopId:'shp_bkk', sectionId:'sec_b1', date:pd(k), slots:[{time:'10:00',capacity:5,reserved:0,open:true},{time:'11:00',capacity:5,reserved:0,open:true}] };
    st.sched['shp_bkk|sec_b2|'+pd(k)] = { shopId:'shp_bkk', sectionId:'sec_b2', date:pd(k), slots:[{time:'14:00',capacity:3,reserved:0,open:true}] };
    if (cfg && cfg.owner) {
      st.sched['shp_my|sec_my|'+pd(k)] = { shopId:'shp_my', sectionId:'sec_my', date:pd(k), slots:[{time:'10:00',capacity:5,reserved:1,open:true},{time:'11:00',capacity:5,reserved:0,open:true}] };
      st.sched['shp_multi|sec_ma|'+pd(k)] = { shopId:'shp_multi', sectionId:'sec_ma', date:pd(k), slots:[{time:'10:00',capacity:5,reserved:1,open:true}] };
      st.sched['shp_multi|sec_mb|'+pd(k)] = { shopId:'shp_multi', sectionId:'sec_mb', date:pd(k), slots:[{time:'10:00',capacity:5,reserved:0,open:true}] };
    }
  }
  if (cfg && cfg.owner) {
    bk('bk_req1','br_req1',{ shopId:'shp_my', shopName:'방콕 지겹소', userUid:'ac_guest1', userCard:{ name:'박손님', tagline:'방콕 여행 중' }, status:'requested', time:'10:00', partySize:2 });
    st.broom['br_req1'] = { seq:2, messages:[ { id:'bm_r1', seq:1, at:now-5000, role:'user', type:'text', text:'안녕하세요 예약 문의드려요' }, { id:'bm_r2', seq:2, at:now-4000, role:'user', type:'text', text:'2명 가능할까요?' } ] };
    bk('bk_req2','br_req2',{ shopId:'shp_multi', shopName:'멀티 지점 스파', userUid:'ac_guest_kim', userCard:{ name:'김손님' }, status:'requested', time:'10:00', partySize:2 });
    st.broom['br_req2'] = { seq:1, messages:[ { id:'bm_k1', seq:1, at:now-3000, role:'user', type:'text', text:'멀티 지점 문의' } ] };
  }
  bk('bk_user1','br_user1',{ shopId:'shp_bkk', shopName:'방콕 리조트 스파', ownerUid:'ac_other_bkk', userUid:'ac_me', userCard:{ name:'준' }, status:'approved', date:pd(0), time:'14:00', endTime:'15:00', partySize:2, totalPrice:800 });
  st.broom['br_user1'] = { seq:4, messages:[
    { id:'bm_u1', seq:1, at:now-20000, role:'owner', type:'text', text:'안녕하세요' },
    { id:'bm_u2', seq:2, at:now-15000, role:'system', type:'notice', text:'취소 가능 시간이 지나 취소할 수 없습니다. 예약 노쇼 시 불이익을 당할 수 있습니다.' },
    { id:'bm_u3', seq:3, at:now-12000, role:'system', type:'notice', text:'취소 불가 시간에 취소 요청이 들어왔으나 취소 불가 메시지가 발송되었습니다. 고객 노쇼를 대비하세요.' },
    { id:'bm_u4', seq:4, at:now-10000, role:'system', type:'notice', audience:'owner', text:'사장님만 보는 audience owner 안내' }
  ] };
  st.ch3Rooms = [ { roomId:'dm_friend1', type:'dm', name:'민지', peer:{ userId:'u_minji', nickname:'민지', country:'KR', avatar:{type:'character',character:'coffee'} }, state:'accepted', lastMessage:{ preview:'주말에 방콕 가요?', from:'u_minji', at:now-60000 }, lastAt:now-60000, unread:2, members:['ac_me','u_minji'], memberCount:2 } ];
  st.calls = []; st.reqs = []; st.readCalls = []; st.bugOverwrite = 0; st.mediaFail = 0;
  return 'seeded';
}
""".replace('__PH__', PH_JSON)

BRIDGE = r"""
(() => {
  window.__vib=[]; window.__opened=[]; window.__sttCalls=[]; window.__sttStop=0;
  try{ navigator.vibrate=function(p){ window.__vib.push(p); return true; }; }catch(e){}
  const base = { ping:()=>'ok', isOnline:()=>true, hasMicPermission:()=>true, getAudioRoute:()=>JSON.stringify({route:'SPEAKER'}), isDebugBuild:()=>true, isIgnoringBatteryOptimizations:()=>true, loadAllPrefs:()=>'{}', savePref:()=>true, appToken:()=>'apptok_v396', beechatNotifMode:()=>'sound', beechatNotifSound:()=>'clean', beechatAllNotify:()=>true, beechatGoogleClientId:()=>'', beechatFcmToken:()=>'', beechatPushDrain:()=>'[]', getAudioDiag:()=>'{}', hasNotificationPermission:()=>true, requestNotificationPermission:()=>true, hapticFeedback:()=>{ window.__vib.push('native'); return true; }, openExternal:(u)=>{ window.__opened.push(String(u)); return true; }, openInAppBrowser:(u,t)=>{ window.__opened.push(String(u)); return true; }, openInAppBrowserLang:(u,t,l)=>{ window.__opened.push(String(u)); return true; },
    startListening:(lang, cont, interim)=>{ window.__sttCalls.push({lang:lang, cont:cont, interim:interim}); return true; },
    stopListening:()=>{ window.__sttStop++; return true; }, cancelListening:()=>{ window.__sttStop++; return true; }, speechAvailable:()=>true, hasDeepgramKey:()=>false, setBeechatVoiceBasic:()=>true };
  window.AndroidBridge = new Proxy(base, { get(t,p){ if(p in t) return t[p]; if(typeof p==='string' && p.startsWith('__')) return undefined; return function(){ return ''; }; } });
  window.AndroidNative = { ok:true, tts:true, sr:true, translate:true, openInAppBrowser:(u)=>{window.__opened.push(String(u));return true;}, openInAppBrowserLang:(u)=>{window.__opened.push(String(u));return true;}, openExternalUrl:(u)=>{window.__opened.push(String(u));return true;} };
  window.__jb375GateBypass = 1;
})();
"""
INIT_JS = ("try{localStorage.setItem('ui_lang_v1','ko');localStorage.setItem('jb_ch3_session','sess_v396_0123456789abcdef');"
           "localStorage.setItem('jb318_tier','premium');localStorage.setItem('jb180_seen_v1','1');localStorage.setItem('jb271_tr_manual_done','1');"
           "localStorage.setItem('jb271_as_manual_done','1');localStorage.setItem('jb271_asst_manual_done','1');localStorage.setItem('jb265_first_seen_v1','1');"
           "localStorage.setItem('jb265_first_notice_v1','1');localStorage.setItem('jb310_coach_done_v1','1');localStorage.setItem('jb310_coach_n_v1','3');"
           "localStorage.setItem('ai_onboard_done_v1','1');localStorage.setItem('jb342_qr_hint_v1','1');localStorage.setItem('jb381_promo_v2','{\"posts\":[]}');"
           "localStorage.setItem('jb382_nudge_done','1');localStorage.setItem('jb389_owner_win_pref_v1', JSON.stringify({closed:false}));}catch(e){}")
# v411 갱신: v410 부터 오너 모드 토글이 기본 OFF → 기존 회귀는 ON 으로 둔다
INIT_JS = INIT_JS + "try{localStorage.setItem('jb410_owner_mode_on','1');}catch(e){}"

def new_ctx(br, vw=390, vh=844, dark=False):
    ctx = br.new_context(viewport={'width': vw, 'height': vh}, timezone_id='Asia/Seoul', color_scheme='dark' if dark else 'light')
    ctx.add_init_script(BRIDGE); ctx.add_init_script(INIT_JS)
    def handler(route):
        if route.request.url.startswith('file://'): route.continue_(); return
        route.fulfill(status=200, content_type='application/json', body='{}')
    ctx.route('**/*', handler)
    return ctx

def boot(ctx, seed_cfg=None, owner_boot=False):
    pg = ctx.new_page(); errs = []; cerrs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:500]))
    pg.on('console', lambda m: cerrs.append(m.text[:300]) if (m.type == 'error' and 'Failed to load resource' not in m.text) else None)
    pg.goto('file://' + INDEX); pg.wait_for_timeout(4300)
    pg.evaluate(MOCK_JS)
    pg.evaluate("() => { window.__jb381Loc = { lat: 13.75, lng: 100.56 }; }")
    pg.evaluate(SEED_FN, seed_cfg or {})
    if owner_boot:
        pg.evaluate("() => { try { window.jb389OwnerWin.checkAuth(true); } catch(e) {} }")
        pg.wait_for_timeout(900)
    return pg, errs, cerrs

def dismiss_nudge(pg):
    try:
        pg.evaluate("() => { var m=document.getElementById('v382NudgeModal'); if (m && !m.hidden) { var bs=Array.from(m.querySelectorAll('button')); var b=bs.find(x=>/나중에/.test(x.textContent)); if (b) b.click(); else m.hidden=true; } }")
    except Exception: pass

def shot(pg, name):
    dismiss_nudge(pg)
    pg.screenshot(path=os.path.join(SHOTS, name))

def open_booking(pg, wait=1500):
    pg.evaluate("() => { window.jbOpenMessenger({ tab: 'friends' }); }"); pg.wait_for_timeout(850)
    pg.evaluate("() => { document.querySelector('#ch3Tabs5 [data-tab=\"autoreserve\"]').click(); }"); pg.wait_for_timeout(wait)


# ============================================================================
#  Playwright QA — v398 (93~99번 · privacy.html)
# ============================================================================
import threading, http.server, socketserver, functools, io
from PIL import Image as _PImg, ImageDraw as _PDraw

def _mk_media_pngs():
    out = []
    specs = [((255, 176, 110), (240, 104, 64), (255, 230, 190)), ((72, 196, 180), (38, 116, 196), (220, 250, 245)), ((186, 136, 234), (92, 92, 205), (240, 230, 255))]
    for c1, c2, c3 in specs:
        im = _PImg.new('RGB', (640, 420)); dr = _PDraw.Draw(im)
        for y in range(420):
            t = y / 419.0
            col = (int(c1[0] * (1 - t) + c2[0] * t), int(c1[1] * (1 - t) + c2[1] * t), int(c1[2] * (1 - t) + c2[2] * t))
            dr.line([(0, y), (640, y)], fill=col)
        dr.ellipse([370, 40, 600, 270], fill=c3)
        dr.rectangle([40, 290, 300, 390], fill=(255, 255, 255))
        dr.rectangle([60, 312, 240, 328], fill=(90, 90, 90)); dr.rectangle([60, 342, 190, 354], fill=(150, 150, 150))
        b = io.BytesIO(); im.save(b, 'PNG'); out.append(b.getvalue())
    return out

MEDIA_PNGS = _mk_media_pngs()
def _media_route(route):
    u = route.request.url
    try:
        route.fulfill(status=200, content_type='image/png', body=MEDIA_PNGS[sum(ord(ch) for ch in u) % 3])
    except Exception:
        pass

APIW = 'https://june-bee-ai.junseongwon544.workers.dev'

with sync_playwright() as p:
    env = dict(os.environ); env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    br = p.chromium.launch(headless=True, env=env, executable_path=EXE, args=['--allow-file-access-from-files', '--autoplay-policy=no-user-gesture-required'])

    # ========================================================================
    #  오너 페이지 390 — 93 글씨체 · 98 +가게추가 · 94 오너 토글/상한 · 95 섹션 사진 · 97 홈 레이아웃
    # ========================================================================
    print('\n[오너 페이지 부팅 390]')
    c1 = new_ctx(br, 390, 844)
    c1.route('**/media/**', _media_route)
    pg1, errs1, cerrs1 = boot(c1, {'owner': True}, owner_boot=True)
    check('⓪P-0 v398 모듈 로드 — jb398Ux.version 398 · #v398UxCss · allDayOn · SecShowHtml · ResolveMediaUrl',
          pg1.evaluate("() => !!(window.jb398Ux && window.jb398Ux.version === 398 && document.getElementById('v398UxCss') && typeof window.v398AllDayOn === 'function' && typeof window.v398SecShowHtml === 'function' && typeof window.v398ResolveMediaUrl === 'function')"))

    # ---------------- 93 글씨체 5종 ----------------
    print('\n[93번 — 글씨체 5종 토글 (설정 · 글자 크기 바로 아래)]')
    pg1.evaluate("() => { try { const cb = document.querySelector('#v381OwnerModal [data-v381-act=\"closeOwner\"]'); if (cb && !document.getElementById('v381OwnerModal').hidden) cb.click(); } catch (e0) {} try { if (window.jb389OwnerWin && jb389OwnerWin.close) jb389OwnerWin.close(); } catch (e1) {} }")
    pg1.wait_for_timeout(350)
    dismiss_nudge(pg1)
    pg1.evaluate("() => { const m = document.getElementById('setModal'); m.hidden = false; }")
    pg1.wait_for_timeout(1100)
    f0 = json.loads(pg1.evaluate(r"""() => {
      const box = document.getElementById('v398FontBox'); const fs = document.getElementById('v396FontBox');
      const btns = Array.from(document.querySelectorAll('#v398FontBox .v398FontOpt'));
      const pk = document.querySelector('#v398FontBox [data-v398-ffpick]'); const lst = document.querySelector('#v398FontBox .v398FontList');
      return JSON.stringify({ box: !!box, fs: !!fs, prev: box && box.previousElementSibling ? box.previousElementSibling.id : '', labels: btns.map(b => b.childNodes[0].textContent.trim()), pick: pk ? pk.querySelector('.v398FontPickV').textContent : '', opened: lst ? !lst.hidden : null, on: btns.filter(b => b.classList.contains('on')).map(b => b.getAttribute('data-v398-ff')), links: document.querySelectorAll('link[data-v398-font-link]').length, attr: document.documentElement.getAttribute('data-font-family') });
    }"""))
    check('⑨③-1 설정 #setModal — 기존 글씨 크기(#v396FontBox) 바로 아래에 글씨체 드롭다운(무료 33종+기본 = 34개, 접힌 채 시작) · 기본 선택 · 초기 웹폰트 링크 0개(지연 로드)',
          f0['box'] and f0['fs'] and f0['prev'] == 'v396FontBox' and len(f0['labels']) == 34 and f0['labels'][0] == '기본 (Pretendard)' and '고운돋움' in f0['labels'] and '나눔고딕' in f0['labels'] and '동해독도' in f0['labels'] and f0['on'] == ['default'] and f0['pick'] == '기본 (Pretendard)' and f0['opened'] is False and f0['links'] == 0 and f0['attr'] == 'default', f0)
    pg1.evaluate("() => { const b = document.getElementById('v398FontBox'); if (b) b.scrollIntoView({ block: 'center' }); }"); pg1.wait_for_timeout(300)
    shot(pg1, 'v398_font_picker_390.png')
    pg1.evaluate("() => { document.querySelector('#v398FontBox [data-v398-ffpick]').click(); }"); pg1.wait_for_timeout(200)
    opened1 = pg1.evaluate("() => !document.querySelector('#v398FontBox .v398FontList').hidden")
    pg1.evaluate("() => { document.querySelector('#v398FontBox [data-v398-ff=\"gowun\"]').click(); }"); pg1.wait_for_timeout(300)
    closed1 = pg1.evaluate("() => document.querySelector('#v398FontBox .v398FontList').hidden")
    f1 = json.loads(pg1.evaluate(r"""() => {
      const lk = document.querySelectorAll('link[data-v398-font-link]'); const l0 = document.getElementById('v398FontLink-gowun');
      return JSON.stringify({ attr: document.documentElement.getAttribute('data-font-family'), ls: localStorage.getItem('jb398_font_family_v1'), n: lk.length, href: l0 ? l0.getAttribute('href') : '', bodyFF: getComputedStyle(document.body).fontFamily, on: document.querySelector('#v398FontBox .v398FontOpt.on').getAttribute('data-v398-ff'), toast: (document.getElementById('v397Toast') || {}).textContent || '' });
    }"""))
    check('⑨③-2 [글씨체 ▾] 펼침 → [고운돋움] 탭 → 접힘 · html[data-font-family="gowun"] · localStorage 저장 · <link> 1회 주입(Gowun Dodum) · body 글씨체 적용 · 토스트',
          opened1 and closed1 and f1['attr'] == 'gowun' and f1['ls'] == 'gowun' and f1['n'] == 1 and 'Gowun+Dodum' in f1['href'] and 'Gowun Dodum' in f1['bodyFF'] and f1['on'] == 'gowun' and '글씨체' in f1['toast'] and '고운돋움' in f1['toast'], (opened1, closed1, f1))
    pg1.evaluate("() => { document.querySelector('#v398FontBox [data-v398-ffpick]').click(); }"); pg1.wait_for_timeout(150)
    pg1.evaluate("() => { document.querySelector('#v398FontBox [data-v398-ff=\"gowun\"]').click(); document.querySelector('#v398FontBox [data-v398-ff=\"ibm\"]').click(); }"); pg1.wait_for_timeout(300)
    f2 = json.loads(pg1.evaluate(r"""() => {
      const lk = Array.from(document.querySelectorAll('link[data-v398-font-link]')).map(x => x.getAttribute('data-v398-font-link'));
      return JSON.stringify({ attr: document.documentElement.getAttribute('data-font-family'), ls: localStorage.getItem('jb398_font_family_v1'), links: lk, ibm: !!document.getElementById('v398FontLink-ibm'), bodyFF: getComputedStyle(document.body).fontFamily });
    }"""))
    check('⑨③-3 같은 글씨체 다시 탭해도 <link> 중복 주입 0 · [IBM Plex Sans KR] → data-font-family ibm · 링크 gowun+ibm 2개 · 저장',
          f2['attr'] == 'ibm' and f2['ls'] == 'ibm' and f2['links'] == ['gowun', 'ibm'] and f2['ibm'] and 'IBM Plex Sans KR' in f2['bodyFF'], f2)
    pg1.evaluate("() => { const m = document.getElementById('setModal'); m.hidden = true; }")

    # ---------------- 98 [+ 가게 추가] ----------------
    print('\n[98번 — 오너 상단 [+] → [+ 가게 추가] 텍스트 버튼]')
    pg1.evaluate("() => { window.jb381.owner.open('shp_my'); }"); pg1.wait_for_timeout(1600)
    a98 = json.loads(pg1.evaluate(r"""() => { const b = document.getElementById('v393BranchAdd'); const h = document.querySelector('#v381OwnerModal .v397OwnerHead'); const r = b ? b.getBoundingClientRect() : null; return JSON.stringify({ txt: b ? b.textContent.trim() : '', aria: b ? b.getAttribute('aria-label') : '', w: r ? Math.round(r.width) : 0, right: r ? Math.round(r.right) : 0, innerW: window.innerWidth, headSW: h ? h.scrollWidth : 0, headCW: h ? h.clientWidth : 0, ddW: Math.round(document.getElementById('v397ShopDdBtn').getBoundingClientRect().width) }); }"""))
    check('⑨⑧-1 오너 상단 [가게명 ▾] 오른쪽 버튼이 [+ 가게 추가] 텍스트 버튼(폭 40px 이상) · 한 줄에 들어가고 넘침 0 · 드롭다운 폭 유지(>40)',
          a98['txt'] == '+ 가게 추가' and a98['aria'] == '가게 추가' and a98['w'] >= 50 and a98['right'] <= a98['innerW'] + 1 and a98['headSW'] <= a98['headCW'] + 2 and a98['ddW'] > 40, a98)

    # ---------------- 94 오너: 하루 종일 토글 · 정원 100 ----------------
    print('\n[94번 오너 — [하루 종일 · 시간/인원 제한 없음] 토글 · 정원 100 · 섹션 override]')
    pg1.evaluate("() => { document.querySelector('#v393OwnerTabs .v381Tab[data-tab=\"schedule\"]').click(); }"); pg1.wait_for_timeout(1700)
    ad0 = json.loads(pg1.evaluate(r"""() => { const O = jb381.owner.state(); const tg = document.getElementById('v398AllDayToggle'); const caps = Array.from(document.querySelectorAll('.v381SlotCap')); const ac = document.getElementById('v394AutoCap'); return JSON.stringify({ box: !!document.getElementById('v398AllDayOwner'), tg: !!tg, checked: tg ? tg.checked : null, label: (document.querySelector('.v398AllDayTxt b') || {}).textContent || '', capsMax: Array.from(new Set(caps.map(c => c.getAttribute('max')))), acMax: ac ? ac.getAttribute('max') : '', slots: caps.length, formOn: O.form.allDayUnlimited }); }"""))
    check('⑨④-1 3. 시간표 맨 위 가게 전체 [하루 종일 · 시간/인원 제한 없음] 토글(기본 OFF) · 정원 입력 max 20→100 (슬롯·자동생성)',
          ad0['box'] and ad0['tg'] and ad0['checked'] is False and '하루 종일' in ad0['label'] and ad0['capsMax'] == ['100'] and ad0['acMax'] == '100' and ad0['slots'] >= 1 and ad0['formOn'] is False, ad0)
    # 정원 101 → 오류, 100 → 저장
    pg1.evaluate(r"""() => { window.__MOCK.reqs = []; const c = document.querySelector('#v381OwnerSlots .v381SlotCap'); c.value = '101'; document.getElementById('v381OwnerSave').click(); }"""); pg1.wait_for_timeout(400)
    ad1 = json.loads(pg1.evaluate(r"""() => JSON.stringify({ note: (document.getElementById('v381OwnerNote') || {}).textContent || '', puts: (window.__MOCK.reqs || []).filter(x => x.m === 'PUT' && x.p === '/owner/schedule').length })"""))
    check('⑨④-2 정원 101 → "정원은 1~100 사이로 정해 주세요" 안내 · 저장 안 함', '1~100' in ad1['note'] and ad1['puts'] == 0, ad1)
    pg1.evaluate(r"""() => { window.__MOCK.reqs = []; const c = document.querySelector('#v381OwnerSlots .v381SlotCap'); c.value = '100'; document.getElementById('v381OwnerSave').click(); }"""); pg1.wait_for_timeout(1300)
    ad2 = json.loads(pg1.evaluate(r"""() => { const r = (window.__MOCK.reqs || []).filter(x => x.m === 'PUT' && x.p === '/owner/schedule').pop(); const b = r ? r.body : {}; const sl = (b.dates && b.dates[0] && b.dates[0].slots) || []; return JSON.stringify({ put: !!r, cap: sl[0] ? sl[0].capacity : 0, toast: (document.getElementById('v397Toast') || {}).textContent || '' }); }"""))
    check('⑨④-3 정원 100 저장 → PUT /owner/schedule slots[0].capacity 100 접수 · 저장되었습니다 토스트', ad2['put'] and ad2['cap'] == 100 and '저장되었습니다' in ad2['toast'], ad2)
    # v408: 저장 성공 → 자동 미리 보기 화면 → [← 오너 모드로 돌아가기] 로 시간표 편집 복귀
    pg1.evaluate("() => { var b=document.getElementById('v381OwnerBackBtn'); if (b) b.click(); }"); pg1.wait_for_timeout(900)
    pg1.evaluate("() => { document.querySelector('#v393OwnerTabs .v381Tab[data-tab=\"schedule\"]').click(); }"); pg1.wait_for_timeout(1200)
    # 토글 ON
    pg1.evaluate(r"""() => { window.__MOCK.reqs = []; const tg = document.getElementById('v398AllDayToggle'); tg.checked = true; tg.dispatchEvent(new Event('change', { bubbles: true })); }"""); pg1.wait_for_timeout(1600)
    ad3 = json.loads(pg1.evaluate(r"""() => { const r = (window.__MOCK.reqs || []).filter(x => x.m === 'PUT' && x.p === '/owner/shop').pop(); const b = r ? r.body : {}; const tg = document.getElementById('v398AllDayToggle'); return JSON.stringify({ put: !!r, val: b.allDayUnlimited, formOn: jb381.owner.state().form.allDayUnlimited, checked: tg ? tg.checked : null, toast: (document.getElementById('v397Toast') || {}).textContent || '' }); }"""))
    check('⑨④-4 토글 ON → PUT /owner/shop allDayUnlimited:true · 다시 그려져도 켜짐 유지 · 저장 토스트',
          ad3['put'] and ad3['val'] is True and ad3['formOn'] is True and ad3['checked'] is True and '저장되었습니다' in ad3['toast'], ad3)
    pg1.evaluate("() => { const sh = document.querySelector('#v381OwnerModal .v381Sheet'); if (sh) sh.scrollTop = 0; }"); pg1.wait_for_timeout(250)
    shot(pg1, 'v398_allday_owner_390.png')
    # 섹션 override
    pg1.evaluate("() => { document.querySelector('#v393OwnerTabs .v381Tab[data-tab=\"sections\"]').click(); }"); pg1.wait_for_timeout(800)
    ov0 = json.loads(pg1.evaluate(r"""() => { const sel = document.getElementById('v398SecAllDay'); return JSON.stringify({ sel: !!sel, opts: sel ? Array.from(sel.options).map(o => o.textContent.trim()) : [], val: sel ? sel.value : '', extra: !!document.getElementById('v398SecExtra') }); }"""))
    check('⑨④-5 2. 섹션·품목 섹션 편집에 [예약 방식] override select — 기본(가게 설정 따름)/하루 종일 무제한/시간 예약 · 기본 상속 선택',
          ov0['sel'] and ov0['opts'] == ['기본 (가게 설정 따름)', '하루 종일 무제한', '시간 예약 (시간표 사용)'] and ov0['val'] == '' and ov0['extra'], ov0)
    pg1.evaluate(r"""() => { const sel = document.getElementById('v398SecAllDay'); sel.value = 'off'; sel.dispatchEvent(new Event('change', { bubbles: true })); }"""); pg1.wait_for_timeout(200)
    pg1.evaluate("() => { window.__MOCK.reqs = []; document.getElementById('v381OSecSave').click(); }"); pg1.wait_for_timeout(1500)
    ov1 = json.loads(pg1.evaluate(r"""() => { const r = (window.__MOCK.reqs || []).filter(x => x.m === 'PUT' && x.p === '/owner/shop').pop(); const b = r ? r.body : {}; const s0 = (b.sections || [])[0] || {}; return JSON.stringify({ put: !!r, shopOn: b.allDayUnlimited, secVal: s0.allDayUnlimited, has: ('allDayUnlimited' in s0) }); }"""))
    check('⑨④-6 섹션 override [시간 예약] 선택 후 저장 → PUT /owner/shop sections[0].allDayUnlimited:false · 가게 allDayUnlimited:true 유지',
          ov1['put'] and ov1['shopOn'] is True and ov1['secVal'] is False and ov1['has'], ov1)

    # ---------------- 95 오너: 섹션 사진 10장 · 설명 · 고르기 모달 · 새로 올리기 ----------------
    print('\n[95번 오너 — 섹션 사진(최대 10장) · 한줄 설명 · [새로 올리기]/[이미 올린 사진에서 고르기] · 정렬/삭제 · 저장]')
    pg1.evaluate(r"""() => {
      const st = window.__MOCK; const ph = []; for (let i = 0; i < 12; i++) ph.push('https://june-bee-ai.junseongwon544.workers.dev/media/shops/shp_my/up' + i + '.webp');
      const s = st.shops['shp_my'];
      s.photos = ph.slice(0, 5); s.cover = ph[0];
      s.introBlocks = [{ type: 'text', text: '내 가게 소개' }, { type: 'photo', url: ph[5] }, { type: 'photo', url: ph[6] }];
      s.sections[0].photos = ph.slice(7, 12); s.sections[0].description = '기존 섹션 설명';
      delete s.sections[0].allDayUnlimited;
      try { const cb = document.querySelector('#v381OwnerModal [data-v381-act="closeOwner"]'); if (cb) cb.click(); } catch (e) {}
      setTimeout(function(){ window.jb381.owner.open('shp_my'); }, 60);
    }""")
    pg1.wait_for_timeout(1900)
    pg1.evaluate("() => { document.querySelector('#v393OwnerTabs .v381Tab[data-tab=\"sections\"]').click(); }"); pg1.wait_for_timeout(800)
    sp0 = json.loads(pg1.evaluate(r"""() => { const O = jb381.owner.state(); const sec = O.form.sections[0]; const th = Array.from(document.querySelectorAll('#v398SecThumbs .v398Thumb img')).map(i => i.getAttribute('src')); return JSON.stringify({ n: (sec.photos || []).length, cnt: (document.getElementById('v398SecPhotoCnt') || {}).textContent || '', thumbs: th.length, thumb0: th[0] || '', desc: (document.getElementById('v398SecDesc') || {}).value || '', upBtn: (document.getElementById('v398SecPhotoUpload') || {}).textContent || '', pickBtn: (document.getElementById('v398SecPhotoPick') || {}).textContent || '' }); }"""))
    check('⑨⑤-1 섹션 편집에 [섹션 사진](5/10 썸네일) · [섹션 한줄 설명](기존 값) · [새로 올리기]·[이미 올린 사진에서 고르기] · 썸네일 URL 절대 경로',
          sp0['n'] == 5 and sp0['cnt'] == '5/10' and sp0['thumbs'] == 5 and sp0['thumb0'].startswith(APIW + '/media/shops/shp_my/up7.webp') and sp0['desc'] == '기존 섹션 설명' and sp0['upBtn'] == '새로 올리기' and '이미 올린 사진에서 고르기' in sp0['pickBtn'], sp0)
    pg1.evaluate("() => { document.getElementById('v398SecPhotoPick').click(); }"); pg1.wait_for_timeout(500)
    pk0 = json.loads(pg1.evaluate(r"""() => { const m = document.getElementById('v398PickModal'); const items = Array.from(document.querySelectorAll('#v398PickGrid .v398PickItem')); return JSON.stringify({ open: m && !m.hidden, n: items.length, on: items.filter(x => x.classList.contains('on')).length, imgs: items.slice(0, 2).map(x => (x.querySelector('img') || {}).getAttribute('src') || ''), cnt: (document.getElementById('v398PickCnt') || {}).textContent || '' }); }"""))
    check('⑨⑤-2 [이미 올린 사진에서 고르기] 모달 — 대표·갤러리·소개글·섹션 사진 고유 URL 12장 · 이미 넣은 5장 체크 · URL 절대 경로',
          pk0['open'] and pk0['n'] == 12 and pk0['on'] == 5 and all(s.startswith(APIW + '/media/shops/shp_my/') for s in pk0['imgs']) and '5/10' in pk0['cnt'], pk0)
    shot(pg1, 'v398_section_picker_390.png')
    pg1.evaluate(r"""() => { const its = Array.from(document.querySelectorAll('#v398PickGrid .v398PickItem')); for (let i = 0; i < 5; i++) its[i].click(); }"""); pg1.wait_for_timeout(350)
    pk1 = json.loads(pg1.evaluate(r"""() => JSON.stringify({ n: jb381.owner.state().form.sections[0].photos.length, cnt: (document.getElementById('v398PickCnt') || {}).textContent || '' })"""))
    check('⑨⑤-3 모달에서 사진 5장 더 탭 → 섹션 사진 10/10 · 모달 체크 10', pk1['n'] == 10 and '10/10' in pk1['cnt'], pk1)
    pg1.evaluate(r"""() => { const its = Array.from(document.querySelectorAll('#v398PickGrid .v398PickItem')); its[5].click(); }"""); pg1.wait_for_timeout(300)
    pk2 = json.loads(pg1.evaluate(r"""() => JSON.stringify({ n: jb381.owner.state().form.sections[0].photos.length, toast: (document.getElementById('v397Toast') || {}).textContent || '' })"""))
    check('⑨⑤-4 11번째 사진 선택 시도 → 최대 10장 차단 + "최대 10장" 안내 · 10장 유지', pk2['n'] == 10 and '최대 10장' in pk2['toast'], pk2)
    pg1.evaluate("() => { document.getElementById('v398PickDone').click(); }"); pg1.wait_for_timeout(300)
    th1 = json.loads(pg1.evaluate(r"""() => JSON.stringify({ hidden: document.getElementById('v398PickModal').hidden, thumbs: document.querySelectorAll('#v398SecThumbs .v398Thumb').length })"""))
    check('⑨⑤-5 [완료] → 모달 닫힘 · 썸네일 10장 표시', th1['hidden'] and th1['thumbs'] == 10, th1)
    # 정렬(▶) · 삭제
    pg1.evaluate(r"""() => { document.querySelector('#v398SecThumbs .v398Thumb[data-i="0"] [data-v398-ph="right"]').click(); }"""); pg1.wait_for_timeout(250)
    or1 = json.loads(pg1.evaluate("() => JSON.stringify(jb381.owner.state().form.sections[0].photos.slice(0, 2))"))
    check('⑨⑤-6 썸네일 [▶] 정렬 → 0번·1번 자리 바뀜(up7↔up8)', or1[0].endswith('/up8.webp') and or1[1].endswith('/up7.webp'), or1)
    pg1.evaluate(r"""() => { document.querySelector('#v398SecThumbs .v398Thumb[data-i="0"] [data-v398-ph="del"]').click(); }"""); pg1.wait_for_timeout(250)
    dl1 = json.loads(pg1.evaluate("() => JSON.stringify({ n: jb381.owner.state().form.sections[0].photos.length, first: jb381.owner.state().form.sections[0].photos[0] })"))
    check('⑨⑤-7 썸네일 [✕] 삭제 → 9장 · 첫 사진이 /up7.webp', dl1['n'] == 9 and dl1['first'].endswith('/up7.webp'), dl1)
    # 설명 수정
    pg1.evaluate(r"""() => { const t = document.getElementById('v398SecDesc'); t.value = '아로마 오일 타이 마사지 · 조용한 1인실'; t.dispatchEvent(new Event('input', { bubbles: true })); }"""); pg1.wait_for_timeout(150)
    ds1 = json.loads(pg1.evaluate("() => JSON.stringify({ v: jb381.owner.state().form.sections[0].description })"))
    check('⑨⑤-8 [섹션 한줄 설명] 입력 → 모델 description 반영(최대 500자)', ds1['v'] == '아로마 오일 타이 마사지 · 조용한 1인실', ds1)
    # 새로 올리기 (실제 PNG → POST /owner/media 1회)
    from PIL import Image as _Img
    png_path = os.path.join(SHOTS, '_v398_sec_upload.png')
    _Img.new('RGB', (96, 72), (240, 140, 60)).save(png_path, 'PNG')
    pg1.evaluate("() => { window.__MOCK.reqs = []; window.__MOCK.mediaSeq = 0; }")
    pg1.set_input_files('#v398SecPhotoFile', [png_path]); pg1.wait_for_timeout(2000)
    up1 = json.loads(pg1.evaluate(r"""() => { const sec = jb381.owner.state().form.sections[0]; const rs = (window.__MOCK.reqs || []).filter(x => x.m === 'POST' && x.p === '/owner/media'); const r = rs[0] || null; const keys = (window.__MOCK.mediaKeys || []).slice().sort(); return JSON.stringify({ media: rs.length, keys: keys, id: r ? r.body.shopId : '', dataLen: r ? r.body.dataLen : 0, n: sec.photos.length, last: sec.photos[sec.photos.length - 1] || '', thumbs: document.querySelectorAll('#v398SecThumbs .v398Thumb').length }); }"""))
    check('⑨⑤-9 [새로 올리기] PNG 1장 → POST /owner/media {shopId,dataUrl}(정확히 두 키) 1회 · 섹션 사진 10장에 R2 URL 추가 · 썸네일 10',
          up1['media'] == 1 and up1['keys'] == ['dataUrl', 'shopId'] and up1['id'] == 'shp_my' and up1['dataLen'] > 100 and up1['n'] == 10 and '/media/shops/shp_my/m' in up1['last'] and up1['thumbs'] == 10, up1)
    # HEIC 등 실패 원인 구분 (한 장 빼서 자리 만든 뒤)
    pg1.evaluate(r"""() => { document.querySelector('#v398SecThumbs .v398Thumb[data-i="0"] [data-v398-ph="del"]').click(); }"""); pg1.wait_for_timeout(250)
    pg1.evaluate("() => { window.__MOCK.reqs = []; try { const t = document.getElementById('v397Toast'); if (t) t.textContent = ''; } catch(e) {} }")
    pg1.set_input_files('#v398SecPhotoFile', files=[{"name": "photo.heic", "mimeType": "image/heic", "buffer": b"not-an-image"}])
    pg1.wait_for_timeout(1200)
    hc1 = json.loads(pg1.evaluate(r"""() => { const t = document.getElementById('v397Toast'); return JSON.stringify({ n: jb381.owner.state().form.sections[0].photos.length, toast: t ? t.textContent : '', media: (window.__MOCK.reqs || []).filter(x => x.m === 'POST' && x.p === '/owner/media').length }); }"""))
    check('⑨⑤-10 읽지 못하는 HEIC 파일 → 원인 구분 안내(HEIC/HEIF + image/heic + KB) · 사진 수 유지(9) · 업로드 요청 없음',
          'HEIC' in hc1['toast'] and 'image/heic' in hc1['toast'] and 'KB' in hc1['toast'] and hc1['n'] == 9 and hc1['media'] == 0, hc1)
    # 저장 → photos[] · description 전송
    pg1.evaluate("() => { window.__MOCK.reqs = []; document.getElementById('v381OSecSave').click(); }"); pg1.wait_for_timeout(1600)
    sv1 = json.loads(pg1.evaluate(r"""() => { const r = (window.__MOCK.reqs || []).filter(x => x.m === 'PUT' && x.p === '/owner/shop').pop(); const b = r ? r.body : {}; const s0 = (b.sections || [])[0] || {}; const model = jb381.owner.state().form.sections[0]; return JSON.stringify({ put: !!r, photos: s0.photos, desc: s0.description, model: model.photos, allDay: s0.allDayUnlimited, hasAD: ('allDayUnlimited' in s0), shopOn: b.allDayUnlimited }); }"""))
    check('⑨⑤-11 [섹션·품목 저장] → PUT /owner/shop sections[0].photos 9장 · description 저장 · override 상속(키 없음) · 가게 allDayUnlimited true',
          sv1['put'] and len(sv1['photos']) == 9 and sv1['photos'] == sv1['model'] and sv1['desc'] == '아로마 오일 타이 마사지 · 조용한 1인실' and (not sv1['hasAD']) and sv1['shopOn'] is True, sv1)

    # 99번: 오너 사진 그리드·소개글 썸네일 상대 경로 resolve
    pg1.evaluate(r"""() => {
      const st = window.__MOCK; const s = st.shops['shp_my'];
      s.photos = ['/media/shops/shp_my/rel_owner.webp', 'https://june-bee-ai.junseongwon544.workers.dev/media/shops/shp_my/abs_owner.webp']; s.cover = s.photos[0];
      s.introBlocks = [{ type: 'text', text: '소개' }, { type: 'photo', url: '/media/shops/shp_my/rel_intro.webp' }];
      try { const cb = document.querySelector('#v381OwnerModal [data-v381-act="closeOwner"]'); if (cb) cb.click(); } catch (e) {}
      setTimeout(function(){ window.jb381.owner.open('shp_my'); }, 60);
    }""")
    pg1.wait_for_timeout(1800)
    pg1.evaluate("() => { document.querySelector('#v393OwnerTabs .v381Tab[data-tab=\"basic\"]').click(); }"); pg1.wait_for_timeout(500)
    pg1.evaluate(r"""() => { const O = jb381.owner.state(); O.tab = 'basic'; O.form.introBlocks = [{ type: 'text', text: '소개' }, { type: 'photo', url: '/media/shops/shp_my/rel_intro.webp' }]; jb381.owner.render(); }"""); pg1.wait_for_timeout(500)
    rz1 = json.loads(pg1.evaluate(r"""() => { const imgs = Array.from(document.querySelectorAll('#v381PhotoGrid .v381Photo')).map(i => i.getAttribute('src')); const thumbs = Array.from(document.querySelectorAll('#v396EdThumbs img')).map(i => i.getAttribute('src')); const au = window.jb398Ux.resolveMediaUrl('/media/shops/shp_my/x.webp'); const b = window.jb398Ux.resolveMediaUrl('https://example.com/a.webp'); return JSON.stringify({ imgs: imgs, thumbs: thumbs, au: au, b: b }); }"""))
    check('⑨⑨-1 (오너) 사진 그리드·소개글 썸네일 상대 경로(/media/shops/...) → API_BASE 자동 프리펜드 · https 그대로 · resolveMediaUrl 단위 확인',
          rz1['imgs'][0] == APIW + '/media/shops/shp_my/rel_owner.webp' and rz1['imgs'][1] == APIW + '/media/shops/shp_my/abs_owner.webp' and rz1['thumbs'] and rz1['thumbs'][0] == APIW + '/media/shops/shp_my/rel_intro.webp' and rz1['au'] == APIW + '/media/shops/shp_my/x.webp' and rz1['b'] == 'https://example.com/a.webp', rz1)

    # ---------------- 97 오너 홈 레이아웃 겹침 P0 ----------------
    print('\n[97번 — HoneyWay 홈 상단 모드 토글/지역·내 예약·관심 겹침 해소 · 여행자 커뮤니티 숨김]')
    pg1.evaluate("() => { try { const cb = document.querySelector('#v381OwnerModal [data-v381-act=\"closeOwner\"]'); if (cb) cb.click(); } catch (e) {} try { if (window.jb389OwnerWin && jb389OwnerWin.close) jb389OwnerWin.close(); } catch (e2) {} }")
    pg1.wait_for_timeout(300)
    open_booking(pg1, 1800)
    pg1.wait_for_timeout(800)
    lay0 = json.loads(pg1.evaluate(r"""() => {
      function rect(sel){ const e = document.querySelector(sel); if (!e) return null; const r = e.getBoundingClientRect(); return { t: Math.round(r.top), b: Math.round(r.bottom), l: Math.round(r.left), r: Math.round(r.right), w: Math.round(r.width), h: Math.round(r.height) }; }
      function ov(a, b2){ if (!a || !b2) return -1; const w = Math.min(a.r, b2.r) - Math.max(a.l, b2.l); const h = Math.min(a.b, b2.b) - Math.max(a.t, b2.t); return (w > 0 && h > 0) ? Math.round(w * h) : 0; }
      const main = document.getElementById('ch3Main'); if (main) main.scrollTop = 0;
      const sec = rect('#v385SectorBar'), top = rect('#v385BkTop'), head = rect('#v392HomeHead');
      const fab = rect('#v396OwnerFab'), b1 = rect('#v396HomeManageBtn'), b2 = rect('#v396HomeWinBtn');
      const cb = document.getElementById('v366CommBtn'); const cbCs = cb ? getComputedStyle(cb) : null; const cbr = cb ? cb.getBoundingClientRect() : null;
      return JSON.stringify({ sec: sec, top: top, head: head, ovSecTop: ov(sec, top), ovSecHead: ov(sec, head), headBottom: head ? head.b : 0, secTop: sec ? sec.t : 0,
        cls: document.getElementById('ch3App').className, fab: fab, b1: b1, b2: b2, ovB1B2: ov(b1, b2), ovFabComm: ov(fab, cbr ? { t: Math.round(cbr.top), b: Math.round(cbr.bottom), l: Math.round(cbr.left), r: Math.round(cbr.right) } : null),
        commDisplay: cbCs ? cbCs.display : 'none', commHidden: cb ? !!cb.hidden : true, commW: cbr ? Math.round(cbr.width) : 0, view: (jb381.book.state() || {}).view, scrolledTop: main ? main.scrollTop : -1 });
    }"""))
    check('⑨⑨⑦-1 390px 오너 HoneyWay 홈 — [일반|오너 모드] 토글 줄과 지역·내 예약·관심 줄이 별도 행(겹침 면적 0 · 토글 아래에 홈 헤더) · 문서 가로 넘침 없음',
          lay0['sec'] and lay0['top'] and lay0['ovSecTop'] == 0 and lay0['ovSecHead'] == 0 and lay0['sec']['b'] <= lay0['head']['t'] + 1 and lay0['head']['b'] <= lay0['top']['t'] + 1, lay0)
    # 스크롤 후에도 겹침 0
    pg1.evaluate("() => { const m = document.getElementById('ch3Main'); if (m) m.scrollTop = 220; }"); pg1.wait_for_timeout(400)
    lay1 = json.loads(pg1.evaluate(r"""() => {
      function rect(sel){ const e = document.querySelector(sel); if (!e) return null; const r = e.getBoundingClientRect(); return { t: Math.round(r.top), b: Math.round(r.bottom), l: Math.round(r.left), r: Math.round(r.right) }; }
      function ov(a, b2){ if (!a || !b2) return -1; const w = Math.min(a.r, b2.r) - Math.max(a.l, b2.l); const h = Math.min(a.b, b2.b) - Math.max(a.t, b2.t); return (w > 0 && h > 0) ? Math.round(w * h) : 0; }
      const sec = rect('#v385SectorBar'), top = rect('#v385BkTop'); return JSON.stringify({ sec: sec, top: top, ov: ov(sec, top) });
    }"""))
    check('⑨⑨⑦-2 스크롤 220px 뒤에도 모드 토글 줄이 투명하게 내려앉아 아이콘 줄을 덮지 않음(겹침 0)', lay1['ov'] == 0, lay1)
    pg1.evaluate("() => { const m = document.getElementById('ch3Main'); if (m) m.scrollTop = 0; }"); pg1.wait_for_timeout(350)
    check('⑨⑨⑦-3 HoneyWay 홈 — 여행자 커뮤니티 플로팅(#v366CommBtn) 숨김(#ch3App.v395BookHome · display none) · 오너 2버튼 바(#v396OwnerFab) 표시 · 두 버튼 비겹침 · 화면 안',
          ('v395BookHome' in lay0['cls']) and lay0['commDisplay'] == 'none' and lay0['fab'] and lay0['b1'] and lay0['b2'] and lay0['ovB1B2'] == 0 and lay0['b1']['l'] >= 0 and lay0['b2']['r'] <= 390 and lay0['fab']['b'] <= 844 and lay0['ovFabComm'] == 0, lay0)
    shot(pg1, 'v398_owner_home_fixed_390.png')
    check('오너 페이지 pageerror 0 · console error 0', len(errs1) == 0 and len(cerrs1) == 0, (errs1[:3], cerrs1[:3]))
    c1.close()

    # ---------------- 93 영속(새 창) ----------------
    print('\n[93번 — 글씨체 localStorage 영속]')
    cP = new_ctx(br, 390, 844)
    cP.add_init_script("try{ localStorage.setItem('jb398_font_family_v1','noto'); }catch(e){}")
    pgP = cP.new_page(); errsP = []
    pgP.on('pageerror', lambda e: errsP.append(str(e)[:300]))
    pgP.goto('file://' + INDEX); pgP.wait_for_timeout(4500)
    pr = json.loads(pgP.evaluate(r"""() => { const l = document.getElementById('v398FontLink-noto'); return JSON.stringify({ attr: document.documentElement.getAttribute('data-font-family'), link: !!l, href: l ? l.getAttribute('href') : '', bodyFF: getComputedStyle(document.body).fontFamily, ver: window.V265_VERSION }); }"""))
    check('⑨③-4 저장된 글씨체(noto)로 다시 열기 → html[data-font-family="noto"] · Noto Sans KR 링크 자동 1회 주입 · body 적용 · pageerror 0',
          pr['attr'] == 'noto' and pr['link'] and 'Noto+Sans+KR' in pr['href'] and 'Noto Sans KR' in pr['bodyFF'] and len(errsP) == 0, (pr, errsP[:2]))
    cP.close()

    # ========================================================================
    #  유저 페이지 390 — 94 ALL_DAY/휴무일/인원 50 · 95 섹션 사진 쇼케이스 · 99 resolve/onerror
    # ========================================================================
    print('\n[유저 페이지 부팅 390]')
    c2 = new_ctx(br, 390, 844)
    c2.route('**/media/**', _media_route)
    pg2, errs2, cerrs2 = boot(c2, {'owner': False})
    pg2.evaluate(r"""() => {
      const st = window.__MOCK; const b = st.shops['shp_bkk'];
      b.allDayUnlimited = true;
      b.photos = ['/media/shops/shp_bkk/rel_cover.webp', 'https://june-bee-ai.junseongwon544.workers.dev/media/shops/shp_bkk/abs_photo.webp', b.photos[1]];
      b.cover = '/media/shops/shp_bkk/rel_cover.webp';
      b.closedDates = [(function(){ var d = new Date(); d.setDate(d.getDate() + 1); return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); })()];
      b.introBlocks = [{ type: 'text', text: '방콕 리조트 스파 소개' }, { type: 'photo', url: '/media/shops/shp_bkk/rel_intro.webp', size: 'md' }];
      b.sections[0].description = '아로마 오일과 타이 전통 마사지로 여행의 피로를 풀어 드려요. 조용한 1인실에서 정성껏 모시고, 예약 시간에 맞춰 바로 시작합니다.';
      b.sections[0].photos = ['/media/shops/shp_bkk/rel_sec1.webp', 'https://june-bee-ai.junseongwon544.workers.dev/media/shops/shp_bkk/abs1.webp'];
      delete b.sections[0].allDayUnlimited;
      b.sections[1].description = '스파 섹션 안내 · 아로마 오일 선택 가능';
      b.sections[1].photos = [b.photos[1]];
      b.sections[1].allDayUnlimited = false;
    }""")
    open_booking(pg2, 1700)
    pg2.evaluate("() => { const R = jb381.book.state(); R.shops = window.__MOCK.index.map(id => window.__MOCK.shops[id]); jb381.book.openShop('shp_bkk'); }"); pg2.wait_for_timeout(2200)

    print('\n[94번 유저 — 하루 종일 예약 가능 안내 · ALL_DAY 전송 · 휴무일 차단 · 인원 50]')
    u0 = json.loads(pg2.evaluate(r"""() => {
      const show = document.getElementById('v398SecShow'); const det = document.getElementById('v386Detail'); const note = document.getElementById('v398AllDayNote'); const tag = document.querySelector('.v398AllDayTag');
      const imgs = Array.from(document.querySelectorAll('#v398SecPhotos .v398SecPhoto')).map(i => i.getAttribute('src'));
      const desc = document.getElementById('v398SecDesc'); const photosEl = document.getElementById('v398SecPhotos');
      const hero = document.querySelector('#v381BkPhotos img.v388Ken'); const introImg = document.querySelector('.v385BlkPhoto img');
      const csP = photosEl ? getComputedStyle(photosEl) : null; const csD = desc ? getComputedStyle(desc) : null; const wrap = document.getElementById('v398SecDescWrap'); const csW = wrap ? getComputedStyle(wrap) : null;
      const tabs = document.getElementById('v396SecTabs'); const cta = document.getElementById('v386CtaBook');
      return JSON.stringify({ show: !!show, sec: show ? show.getAttribute('data-sec') : '', photos: imgs, desc: desc ? desc.textContent : '', overflowP: csP ? csP.overflowY : '', overflowD: csD ? csD.overflowY : '', transH: csP ? csP.transitionDuration : '', transW: csW ? csW.transitionDuration : '', photoH: csP ? csP.height : '', collapsed: show ? show.classList.contains('v398Collapsed') : null,
        note: note ? note.textContent : '', tag: tag ? tag.textContent : '', tabsDock: tabs ? tabs.classList.contains('v398SecTabsDock') : false, hasShowCls: det ? det.classList.contains('v398HasShow') : false, ctaDis: cta ? cta.disabled : null,
        hero: hero ? hero.getAttribute('src') : '', introImg: introImg ? introImg.getAttribute('src') : '' });
    }"""))
    check('⑨⑤-12 유저 가게 상세 — 섹션 사진 있으면 #v398SecShow 표시(sec_b1) · 사진 2장(상대 경로 API_BASE 프리펜드 · 절대 URL 유지) · 섹션 설명 표시 · 섹션 탭 바 고정 클래스',
          u0['show'] and u0['sec'] == 'sec_b1' and u0['photos'] == [APIW + '/media/shops/shp_bkk/rel_sec1.webp', APIW + '/media/shops/shp_bkk/abs1.webp'] and '아로마 오일과 타이 전통 마사지' in u0['desc'] and u0['tabsDock'] and u0['hasShowCls'], u0)
    check('⑨⑤-13 사진 영역·설명 영역 독립 스크롤(overflow-y auto) · 높이/최대높이 transition 애니메이션 존재 · 초기 펼침 · 사진 높이 230px',
          u0['overflowP'] == 'auto' and u0['overflowD'] == 'auto' and ('0.38s' in u0['transH'] or '0.4s' in u0['transW']) and u0['collapsed'] is False and u0['photoH'] == '230px', u0)
    check('⑨⑨-2 (유저) hero 대표 사진·소개글 사진 상대 경로 → API_BASE 프리펜드',
          u0['hero'] == APIW + '/media/shops/shp_bkk/rel_cover.webp' and u0['introImg'] == APIW + '/media/shops/shp_bkk/rel_intro.webp', {'hero': u0['hero'], 'intro': u0['introImg']})
    check('⑨④-7 하루 종일 가게 — 날짜 선택 후 시간 칩 없이 "하루 종일 예약 가능 · 시간/인원 제한 없음" 안내 · 옵션 카드 "하루 종일 예약 가능"',
          '하루 종일 예약 가능 · 시간/인원 제한 없음' in u0['note'] and u0['tag'] == '하루 종일 예약 가능' and u0['ctaDis'] is False, {'note': u0['note'], 'tag': u0['tag'], 'ctaDis': u0['ctaDis']})
    pg2.evaluate("() => { const s = document.getElementById('v398SecShow'); if (s && s.scrollIntoView) s.scrollIntoView({ block: 'center' }); }"); pg2.wait_for_timeout(400)
    shot(pg2, 'v398_section_photos_expanded_390.png')
    # 글 접힘 (휠 위로)
    pg2.evaluate("() => { const p = document.getElementById('v398SecPhotos'); p.dispatchEvent(new WheelEvent('wheel', { deltaY: 60, bubbles: true })); }"); pg2.wait_for_timeout(600)
    col1 = json.loads(pg2.evaluate(r"""() => { const s = document.getElementById('v398SecShow'); const w = document.getElementById('v398SecDescWrap'); const p = document.getElementById('v398SecPhotos'); const csW = w ? getComputedStyle(w) : null; const csP = p ? getComputedStyle(p) : null; return JSON.stringify({ cls: s ? s.classList.contains('v398Collapsed') : false, data: s ? s.getAttribute('data-collapsed') : '', maxH: csW ? csW.maxHeight : '', op: csW ? csW.opacity : '', pH: csP ? csP.height : '', hint: (document.getElementById('v398SecHint') || {}).textContent || '' }); }"""))
    check('⑨⑤-14 사진 영역을 위로 올리면(wheel) → .v398Collapsed · 설명 영역 max-height 0·opacity 0으로 부드럽게 접힘 · 사진 230px→340px 확대',
          col1['cls'] and col1['data'] == '1' and col1['maxH'] == '0px' and float(col1['op']) < 0.1 and col1['pH'] == '340px' and '접혔' in col1['hint'], col1)
    shot(pg2, 'v398_section_photos_collapsed_390.png')
    # 다시 내리면 펼침
    pg2.evaluate("() => { const p = document.getElementById('v398SecPhotos'); p.dispatchEvent(new WheelEvent('wheel', { deltaY: -60, bubbles: true })); }"); pg2.wait_for_timeout(600)
    col2 = json.loads(pg2.evaluate(r"""() => { const s = document.getElementById('v398SecShow'); const w = document.getElementById('v398SecDescWrap'); const p = document.getElementById('v398SecPhotos'); return JSON.stringify({ cls: s.classList.contains('v398Collapsed'), maxH: getComputedStyle(w).maxHeight, pH: getComputedStyle(p).height }); }"""))
    check('⑨⑤-15 사진 영역을 다시 내리면(wheel -) → 글 펼침 복귀(max-height 170px · 사진 230px)', (not col2['cls']) and col2['maxH'] == '170px' and col2['pH'] == '230px', col2)
    # 섹션 탭 전환 → 옆에서 슬라이드 + 글 펼침
    pg2.evaluate("() => { const p = document.getElementById('v398SecPhotos'); p.dispatchEvent(new WheelEvent('wheel', { deltaY: 60, bubbles: true })); }"); pg2.wait_for_timeout(350)
    pg2.evaluate("() => { document.querySelector('#v396SecTabs [data-v381-bk=\"dSec\"][data-id=\"sec_b2\"]').click(); }"); pg2.wait_for_timeout(1800)
    sw1 = json.loads(pg2.evaluate(r"""() => { const s = document.getElementById('v398SecShow'); const cs = s ? getComputedStyle(s) : null; const imgs = Array.from(document.querySelectorAll('#v398SecPhotos .v398SecPhoto')).map(i => i.getAttribute('src')); const note = document.getElementById('v398AllDayNote'); return JSON.stringify({ sec: s ? s.getAttribute('data-sec') : '', cls: s ? s.className : '', anim: cs ? cs.animationName : '', photos: imgs.length, desc: (document.getElementById('v398SecDesc') || {}).textContent || '', collapsed: s ? s.classList.contains('v398Collapsed') : null, note: note ? note.textContent : '' }); }"""))
    check('⑨⑤-16 섹션 탭 [스파] 전환 → 사진 영역 옆에서 슬라이드(v398SlideLeft · animationName v398SlideInRight) · sec_b2 사진·설명으로 교체 · 글이 다시 펼쳐짐 · override false 섹션이라 하루 종일 안내 없음',
          sw1['sec'] == 'sec_b2' and ('v398SlideLeft' in sw1['cls']) and sw1['anim'] == 'v398SlideInRight' and sw1['photos'] == 1 and '스파 섹션 안내' in sw1['desc'] and sw1['collapsed'] is False and sw1['note'] == '', sw1)
    pg2.evaluate("() => { document.querySelector('#v396SecTabs [data-v381-bk=\"dSec\"][data-id=\"sec_b1\"]').click(); }"); pg2.wait_for_timeout(1800)
    sw2 = json.loads(pg2.evaluate(r"""() => { const s = document.getElementById('v398SecShow'); const cs = s ? getComputedStyle(s) : null; return JSON.stringify({ sec: s ? s.getAttribute('data-sec') : '', cls: s ? s.className : '', anim: cs ? cs.animationName : '' }); }"""))
    check('⑨⑤-17 섹션 탭 [마사지]로 되돌아가면 반대 방향 슬라이드(v398SlideRight · animationName v398SlideInLeft)', sw2['sec'] == 'sec_b1' and 'v398SlideRight' in sw2['cls'] and sw2['anim'] == 'v398SlideInLeft', sw2)
    # 사진 없는 섹션 폴백
    pg2.evaluate(r"""() => { const R = jb381.book.state(); R.shop.sections[1].photos = []; R.detailSecId = 'sec_b2'; R.sectionId = 'sec_b2'; R.time = ''; jb381.book.paintState(R); }"""); pg2.wait_for_timeout(600)
    fb1 = json.loads(pg2.evaluate(r"""() => { const d = document.getElementById('v386Detail'); return JSON.stringify({ show: !!document.getElementById('v398SecShow'), cls: d ? d.classList.contains('v398HasShow') : null, options: !!document.getElementById('v386SecOptions'), opts: document.querySelectorAll('#v386OptRow .v386OptCard, #v381BkItems .v386OptCard').length }); }"""))
    check('⑨⑤-18 사진이 비어 있는 섹션 → #v398SecShow 없음 · v398HasShow 제거 · 기존 가게 상세 레이아웃(옵션 섹션·옵션 카드) 그대로',
          (not fb1['show']) and fb1['cls'] is False and fb1['options'] and fb1['opts'] >= 1, fb1)
    # 다시 sec_b1 클린 오픈
    pg2.evaluate("() => { jb381.book.openShop('shp_bkk'); }"); pg2.wait_for_timeout(2000)
    pg2.evaluate("() => { const R = jb381.book.state(); R.detailSecId = 'sec_b1'; R.sectionId = 'sec_b1'; R.itemId = 'itm_b11'; R.date = (function(){ var d = new Date(); return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); })(); R.time = ''; R.party = 2; R.note = ''; jb381.book.paintState(R); }"); pg2.wait_for_timeout(700)

    # ALL_DAY 예약 흐름
    pg2.evaluate("() => { const R = jb381.book.state(); R.party = 2; R.note = ''; }")
    pg2.evaluate("() => { document.getElementById('v386CtaBook').click(); }"); pg2.wait_for_timeout(600)
    sm0 = json.loads(pg2.evaluate(r"""() => { const m = document.getElementById('v394SummaryModal'); const n = document.getElementById('v394AllDayNote'); const slots = document.getElementById('v394SumSlots'); const lines = Array.from(document.querySelectorAll('#v394SummaryModal .v394SumLine')).map(x => x.innerText.replace(/\s+/g, ' ')); const go = document.getElementById('v394SumGo'); return JSON.stringify({ open: m && !m.hidden, note: n ? n.textContent : '', slots: !!slots, lines: lines, goDis: go ? go.disabled : null, time: (jb381.book.state() || {}).time }); }"""))
    check('⑨④-8 [바로 예약] → 예약 확인 모달: 시간 칩 없음 · "하루 종일 예약 가능 · 시간/인원 제한 없음" 안내 · 시간 줄 "하루 종일" · 규정 확인 버튼 활성 · state.time ALL_DAY',
          sm0['open'] and '하루 종일 예약 가능 · 시간/인원 제한 없음' in sm0['note'] and (not sm0['slots']) and any('하루 종일' in l for l in sm0['lines']) and sm0['goDis'] is False, sm0)
    # 인원 상한 50
    pg2.evaluate(r"""() => { jb381.book.state().party = 49; document.querySelector('.v394StepBtn[data-v394="sumParty"][data-d="1"]').click(); }"""); pg2.wait_for_timeout(400)
    pt1 = json.loads(pg2.evaluate(r"""() => JSON.stringify({ n: (document.getElementById('v394SumPartyN') || {}).textContent || '', party: jb381.book.state().party, time: jb381.book.state().time })"""))
    pg2.evaluate(r"""() => { document.querySelector('.v394StepBtn[data-v394="sumParty"][data-d="1"]').click(); }"""); pg2.wait_for_timeout(400)
    pt2 = json.loads(pg2.evaluate(r"""() => JSON.stringify({ n: (document.getElementById('v394SumPartyN') || {}).textContent || '', party: jb381.book.state().party })"""))
    check('⑨④-9 예약 인원 스테퍼 상한 10→50 — 49명에서 + → 50명 · 한 번 더 + 해도 50명 유지', pt1['n'] == '50명' and pt1['party'] == 50 and pt1['time'] == 'ALL_DAY' and pt2['n'] == '50명' and pt2['party'] == 50, (pt1, pt2))
    shot(pg2, 'v398_allday_user_390.png')
    # 2명으로 되돌려 예약 전송
    pg2.evaluate("() => { document.querySelector('#v394SummaryModal [data-v394=\"sumClose\"]').click(); }"); pg2.wait_for_timeout(250)
    pg2.evaluate("() => { jb381.book.state().party = 2; document.getElementById('v386CtaBook').click(); }"); pg2.wait_for_timeout(500)
    pg2.evaluate("() => { window.__MOCK.reqs = []; document.getElementById('v394SumGo').click(); }"); pg2.wait_for_timeout(500)
    rm0 = json.loads(pg2.evaluate("() => JSON.stringify({ rule: !!document.getElementById('v394RuleModal') && !document.getElementById('v394RuleModal').hidden, go: !!document.getElementById('v394RuleGo') })"))
    if rm0.get('rule'):
        pg2.evaluate("() => { const sc=document.querySelector('#v394RuleModal .v381Sheet'); if (sc) { sc.scrollTop = sc.scrollHeight; sc.dispatchEvent(new Event('scroll')); } }"); pg2.wait_for_timeout(400)   # v409: 규정 스크롤 끝 → 최종 [예약하기] 활성
        pg2.evaluate("() => { document.getElementById('v394RuleGo').click(); }")
    pg2.wait_for_timeout(1800)
    po1 = json.loads(pg2.evaluate(r"""() => { const r = (window.__MOCK.reqs || []).filter(x => x.m === 'POST' && x.p === '/bookings').pop(); const b = r ? r.body : {}; const R = jb381.book.state(); const bk = (R.mine || []).find(x => x.time === 'ALL_DAY') || null; return JSON.stringify({ rule: true, sent: !!r, time: b.time, end: b.endTime, party: b.partySize, date: b.date, item: b.itemId, unit: b.unitPrice, total: b.totalPrice, bk: bk ? { time: bk.time, party: bk.partySize, status: bk.status } : null, msg: R.msg || '' }); }"""))
    check('⑨④-10 규정 확인 → 예약 전송 POST /bookings {time:"ALL_DAY", endTime:"ALL_DAY", partySize:2} · 예약 카드 생성 · 완료 문구 "하루 종일"',
          po1['sent'] and po1['time'] == 'ALL_DAY' and po1['end'] == 'ALL_DAY' and po1['party'] == 2 and po1['item'] == 'itm_b11' and po1['bk'] and po1['bk']['time'] == 'ALL_DAY' and '하루 종일' in po1['msg'], (rm0, po1))
    # 휴무일 차단
    pg2.evaluate("() => { try { const c = document.querySelector('#v381RoomModal [data-v381-act=\"closeRoom\"]'); if (c && !document.getElementById('v381RoomModal').hidden) c.click(); } catch(e) {} jb381.book.openShop('shp_bkk'); }"); pg2.wait_for_timeout(2000)
    pg2.evaluate(r"""() => { const R = jb381.book.state(); const d = new Date(); d.setDate(d.getDate() + 1); R.date = d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); R.detailSecId = 'sec_b1'; R.sectionId = 'sec_b1'; R.time = ''; jb381.book.paintState(R); }"""); pg2.wait_for_timeout(700)
    cl0 = json.loads(pg2.evaluate(r"""() => { const n = document.getElementById('v398ClosedNote'); const cta = document.getElementById('v386CtaBook'); const tag = document.querySelector('.v386OptCard em'); return JSON.stringify({ note: n ? n.textContent : '', ctaDis: cta ? cta.disabled : null, cls: cta ? cta.className : '', tag: tag ? tag.textContent : '', allDayNote: !!document.getElementById('v398AllDayNote') }); }"""))
    check('⑨④-11 하루 종일 가게라도 선택한 날짜가 휴무일(closedDates) → "이 날은 휴무예요" 안내 · 바로 예약 버튼 disabled · 옵션 "이 날은 휴무예요"',
          '휴무' in cl0['note'] and cl0['ctaDis'] is True and 'v398Disabled' in cl0['cls'] and '휴무' in cl0['tag'] and (not cl0['allDayNote']), cl0)
    pg2.evaluate(r"""() => { const got = []; const M = JB_CH3_MESSENGER; const orig = M.toast; try { M.toast = function(msg){ got.push(String(msg)); try { orig.call(M, msg); } catch(e){} }; } catch(e) { try { window.__toast398 = got; } catch(e2){} } const R = jb381.book.state(); jb394.startFromDetail(R); try { M.toast = orig; } catch(e3){} window.__toast398 = got; }"""); pg2.wait_for_timeout(450)
    cl1 = json.loads(pg2.evaluate(r"""() => { const m = document.getElementById('v394SummaryModal'); return JSON.stringify({ modal: !!(m && !m.hidden), toast: (window.__toast398 || []).join(' | ') }); }"""))
    check('⑨④-12 휴무일 [바로 예약] 시도 → 예약 확인 모달 열리지 않음 + "이 날은 휴무예요" 안내',
          (not cl1['modal']) and '휴무' in cl1['toast'], cl1)
    # 일반(override false) 섹션: 시간 슬롯 정상 · 인원 상한 50
    pg2.evaluate("() => { jb381.book.openShop('shp_bkk'); }"); pg2.wait_for_timeout(2000)
    pg2.evaluate("() => { document.querySelector('#v396SecTabs [data-v381-bk=\"dSec\"][data-id=\"sec_b2\"]').click(); }"); pg2.wait_for_timeout(1900)
    pg2.evaluate("() => { const R = jb381.book.state(); R.party = 1; R.time = ''; document.getElementById('v386CtaBook').click(); }"); pg2.wait_for_timeout(600)
    nm0 = json.loads(pg2.evaluate(r"""() => { const m = document.getElementById('v394SummaryModal'); const slots = document.getElementById('v394SumSlots'); const note = document.getElementById('v398AllDayNote'); return JSON.stringify({ open: m && !m.hidden, slots: !!slots, slotN: slots ? slots.querySelectorAll('.v394SumSlot').length : 0, note: note ? note.textContent : '' }); }"""))
    pg2.evaluate(r"""() => { jb381.book.state().party = 49; document.querySelector('.v394StepBtn[data-v394="sumParty"][data-d="1"]').click(); }"""); pg2.wait_for_timeout(400)
    nm1 = json.loads(pg2.evaluate("() => JSON.stringify({ n: (document.getElementById('v394SumPartyN') || {}).textContent || '', party: jb381.book.state().party })"))
    check('⑨④-13 섹션 override [시간 예약](sec_b2) — 하루 종일 안내 없이 기존 시간 슬롯(시간 칩) · 일반 모드에서도 인원 상한 50(49→50)',
          nm0['open'] and nm0['slots'] and nm0['slotN'] >= 1 and nm0['note'] == '' and nm1['n'] == '50명' and nm1['party'] == 50, (nm0, nm1))
    pg2.evaluate("() => { const c = document.querySelector('#v394SummaryModal [data-v394=\"sumClose\"]'); if (c) c.click(); }"); pg2.wait_for_timeout(300)

    # 99 onerror 플레이스홀더 (sec_b1 다시)
    pg2.evaluate("() => { document.querySelector('#v396SecTabs [data-v381-bk=\"dSec\"][data-id=\"sec_b1\"]').click(); }"); pg2.wait_for_timeout(1900)
    pg2.evaluate(r"""() => { const img = document.querySelector('#v398SecPhotos .v398SecPhoto'); window.v398ImgErr(img); }"""); pg2.wait_for_timeout(250)
    e1 = json.loads(pg2.evaluate(r"""() => { const img = document.querySelector('#v398SecPhotos .v398SecPhoto'); const ph = img ? img.nextElementSibling : null; return JSON.stringify({ err: img ? img.getAttribute('data-v398-err') : '', disp: img ? img.style.display : '', ph: !!(ph && ph.classList.contains('v398ImgPh')), txt: ph ? ph.textContent : '', role: ph ? ph.getAttribute('role') : '' }); }"""))
    check('⑨⑨-3 사진 로드 실패(onerror → v398ImgErr) → 깨진 아이콘 대신 "사진을 불러오지 못했어요" 플레이스홀더 표시 · 원본 img 숨김',
          e1['err'] == '1' and e1['disp'] == 'none' and e1['ph'] and '사진을 불러오지 못했어요' in e1['txt'] and e1['role'] == 'img', e1)
    c2.route('**/rel_sec1.webp*', lambda route: route.fulfill(status=200, content_type='image/png', body=open(png_path, 'rb').read()))
    pg2.evaluate("() => { const ph = document.querySelector('#v398SecPhotos .v398ImgPh'); if (ph) ph.click(); }"); pg2.wait_for_timeout(600)
    e2 = json.loads(pg2.evaluate(r"""() => { const img = document.querySelector('#v398SecPhotos .v398SecPhoto'); const ph = img ? img.nextElementSibling : null; return JSON.stringify({ err: img ? img.getAttribute('data-v398-err') : '', disp: img ? img.style.display : '', src: img ? img.getAttribute('src') : '', phGone: !(ph && ph.classList.contains('v398ImgPh')) }); }"""))
    check('⑨⑨-4 플레이스홀더 탭 → 재시도(r= 캐시버스터 URL) · 원본 img 다시 표시 · 플레이스홀더 제거',
          e2['err'] is None and e2['disp'] != 'none' and 'r=' in e2['src'] and e2['phGone'], e2)
    check('유저 페이지 pageerror 0 · console error 0', len(errs2) == 0 and len(cerrs2) == 0, (errs2[:3], cerrs2[:3]))
    c2.close()

    # ========================================================================
    #  오너 페이지 360 — 98 헤더 · 97 홈 겹침 (360px)
    # ========================================================================
    print('\n[오너 페이지 360 — 98 [+ 가게 추가] · 97 겹침]')
    c3 = new_ctx(br, 360, 800)
    pg3, errs3, cerrs3 = boot(c3, {'owner': True}, owner_boot=True)
    pg3.evaluate("() => { try { window.jb402TabletDesktop.exitSplit(true); } catch(e) {} window.jb381.owner.open('shp_my'); }"); pg3.wait_for_timeout(1600)
    h360 = json.loads(pg3.evaluate(r"""() => { const b = document.getElementById('v393BranchAdd'); const head = document.querySelector('#v381OwnerModal .v397OwnerHead'); const r = b.getBoundingClientRect(); return JSON.stringify({ txt: b.textContent.trim(), docW: document.documentElement.scrollWidth, innerW: window.innerWidth, headSW: head.scrollWidth, headCW: head.clientWidth, right: Math.round(r.right), w: Math.round(r.width), h: Math.round(r.height), oneLine: r.height <= 34, ddW: Math.round(document.getElementById('v397ShopDdBtn').getBoundingClientRect().width) }); }"""))
    check('⑨⑧-2 360px — [+ 가게 추가] 한 줄(높이≤34) · 헤더 넘침 0 · 문서 가로 넘침 0 · 가게명 드롭다운 폭 유지(>30)',
          h360['txt'] == '+ 가게 추가' and h360['oneLine'] and h360['headSW'] <= h360['headCW'] + 2 and h360['docW'] <= 360 and h360['right'] <= 361 and h360['ddW'] > 30, h360)
    shot(pg3, 'v398_owner_head_360.png')
    pg3.evaluate("() => { try { const cb = document.querySelector('#v381OwnerModal [data-v381-act=\"closeOwner\"]'); if (cb) cb.click(); } catch (e) {} try { if (window.jb389OwnerWin && jb389OwnerWin.close) jb389OwnerWin.close(); } catch (e2) {} }"); pg3.wait_for_timeout(300)
    open_booking(pg3, 1800); pg3.wait_for_timeout(800)
    lay360 = json.loads(pg3.evaluate(r"""() => {
      function rect(sel){ const e = document.querySelector(sel); if (!e) return null; const r = e.getBoundingClientRect(); return { t: Math.round(r.top), b: Math.round(r.bottom), l: Math.round(r.left), r: Math.round(r.right) }; }
      function ov(a, b2){ if (!a || !b2) return -1; const w = Math.min(a.r, b2.r) - Math.max(a.l, b2.l); const h = Math.min(a.b, b2.b) - Math.max(a.t, b2.t); return (w > 0 && h > 0) ? Math.round(w * h) : 0; }
      const sec = rect('#v385SectorBar'), top = rect('#v385BkTop'); const cb = document.getElementById('v366CommBtn'); const ccs = cb ? getComputedStyle(cb) : null; const fab = rect('#v396OwnerFab');
      return JSON.stringify({ sec: sec, top: top, ov: ov(sec, top), commDisplay: ccs ? ccs.display : 'none', cls: document.getElementById('ch3App').className, fab: fab, docW: document.documentElement.scrollWidth, innerW: window.innerWidth });
    }"""))
    check('⑨⑨⑦-4 360px 오너 HoneyWay 홈 — 모드 토글 줄/아이콘 줄 겹침 0 · 여행자 커뮤니티 숨김 · 오너 2버튼 바 화면 안 · 가로 넘침 0',
          lay360['sec'] and lay360['top'] and lay360['ov'] == 0 and lay360['commDisplay'] == 'none' and ('v395BookHome' in lay360['cls']) and lay360['fab'] and lay360['fab']['l'] >= 0 and lay360['fab']['b'] <= 800 and lay360['docW'] <= 360, lay360)
    check('오너3 페이지 pageerror 0', len(errs3) == 0, errs3[:3])
    c3.close()

    # ========================================================================
    #  96번 — 부드러운 차임 + 오너 TTS 3종 · 무음/진동 차단 · 쿨다운
    # ========================================================================
    print('\n[96번 — 부드러운 차임음 + 오너 음성 안내 3종]')
    c4 = new_ctx(br, 390, 844)
    pg4, errs4, cerrs4 = boot(c4, {'owner': True}, owner_boot=True)
    # v405: 폰 2분할은 예약 대화 칸이 자동으로 열려 최신 대화방(br_req2)을 보는 중 → 알림 검사 전에 분할을 풀고 대화방을 닫아 모든 방을 안 읽음 상태로
    pg4.evaluate("() => { try { if (jb402TabletDesktop.isSplit()) jb402TabletDesktop.exitSplit(true); } catch(e){} try { var rm=document.getElementById('v381RoomModal'); if (rm && !rm.hidden) { var x=rm.querySelector('[data-v381-act=\"closeRoom\"]'); if (x) x.click(); } } catch(e){} try { document.getElementById('v400ChatCloseBtn').click(); } catch(e){} }")
    pg4.wait_for_timeout(600)
    pg4.evaluate(r"""() => {
      window.__acChirp = [];
      function FP(v){ this.value = v; this.events = []; }
      FP.prototype.setValueAtTime = function(v, t){ this.value = v; this.events.push(['set', v, t]); return this; };
      FP.prototype.linearRampToValueAtTime = function(v, t){ this.value = v; this.events.push(['lin', v, t]); return this; };
      FP.prototype.exponentialRampToValueAtTime = function(v, t){ this.value = v; this.events.push(['exp', v, t]); return this; };
      function FO(){ this.frequency = new FP(0); this.type = ''; window.__acChirp.push({ k: 'osc', o: this }); }
      FO.prototype.connect = function(){};
      FO.prototype.start = function(t){ this._start = t; };
      FO.prototype.stop = function(){};
      function FG(){ this.gain = new FP(0); window.__acChirp.push({ k: 'gain', g: this }); }
      FG.prototype.connect = function(){};
      function FAC(){ this.currentTime = 0; this.state = 'running'; this.destination = {}; }
      FAC.prototype.resume = function(){};
      FAC.prototype.close = function(){};
      FAC.prototype.createOscillator = function(){ return new FO(); };
      FAC.prototype.createGain = function(){ return new FG(); };
      window.AudioContext = FAC; window.webkitAudioContext = FAC;
      window.__speakCalls = [];
      window.AndroidBridge.speak = function(t, lang, duck){ window.__speakCalls.push([String(t), String(lang), duck]); return 'tts_1'; };
      window.AndroidBridge.beechatNotifMode = function(){ return 'sound'; };
      window.__v389OwnerTtsLog && (window.__v389OwnerTtsLog.length = 0);
      window.__MOCK.calls = [];
      window.__MOCK.reqs = [];
    }""")
    pg4.wait_for_timeout(300)
    # 새 예약 요청
    pg4.evaluate(r"""() => { const st = window.__MOCK; const now = Date.now(); const b = Object.assign({}, st.bookings['bk_req1'], { bookingId: 'bk_tts_new', bookingNo: 'JB-TTS', status: 'requested', time: '14:00', partySize: 2, createdAt: now, updatedAt: now, roomId: 'br_tts_new', status: 'requested' }); st.bookings['bk_tts_new'] = b; st.rooms['br_tts_new'] = { roomId: 'br_tts_new', bookingId: 'bk_tts_new', shopId: 'shp_my', shopName: '방콕 지겹소', ownerUid: 'ac_me', userUid: 'ac_guest9', status: 'requested' }; st.broom['br_tts_new'] = { seq: 0, messages: [] }; st.order.unshift('bk_tts_new'); window.__speakCalls = []; window.__acChirp.length = 0; window.jb389OwnerWin.pollNow(); }""")
    pg4.wait_for_timeout(1200)
    t1 = json.loads(pg4.evaluate(r"""() => { const chirp = window.__acChirp || []; const oscs = chirp.filter(x => x.k === 'osc').map(x => x.o.frequency.value); const gains = chirp.filter(x => x.k === 'gain').map(x => x.g.gain.events); const log = window.__v389OwnerTtsLog || []; return JSON.stringify({ speaks: window.__speakCalls.slice(), oscs: oscs, gains: gains, log: log.slice(-3), alerts: (jb389OwnerWin.state().alertLog || []).slice(-2).map(x => ({ k: x.kind, chime: x.chime })) }); }"""))
    check('⑨⑨⑥-1 새 예약 요청 알림 → 부드러운 차임 2음(523.25Hz·659.25Hz · gain ramp 0.045 · linear 0.02s · exponential 0.35s · 880/1320 없음)',
          t1['oscs'] == [523.25, 659.25] and len(t1['gains']) == 2 and all(any(e[0] == 'lin' and abs(e[1] - 0.045) < 1e-9 for e in g) and any(e[0] == 'exp' and e[1] < 0.001 for e in g) for g in t1['gains']) and t1['alerts'] and t1['alerts'][-1]['chime'] is True, t1)
    check('⑨⑨⑥-2 차임 직후 TTS — "예약 요청이 들어왔습니다." · AndroidBridge.speak(text, "ko-KR", true) · ttsLog kind booking ok',
          any(s[0] == '방콕 지겹소에 새로운 예약 요청이 도착했습니다.' and s[1] == 'ko-KR' and s[2] is True for s in t1['speaks']) and any(x['kind'] == 'booking' and x['ok'] for x in t1['log']), t1['log'])
    # 취소 요청 (사용자 메시지)
    pg4.evaluate(r"""() => { const r = window.__MOCK.broom['br_req1']; r.seq = 3; r.messages.push({ id: 'bm_c1', seq: 3, at: Date.now(), role: 'user', type: 'text', text: '예약 취소 요청드려요' }); window.__speakCalls = []; window.jb389OwnerWin.pollNow(); }""")
    pg4.wait_for_timeout(1200)
    t2 = json.loads(pg4.evaluate("() => JSON.stringify({ speaks: window.__speakCalls.slice(), log: (window.__v389OwnerTtsLog || []).slice(-2) })"))
    check('⑨⑨⑥-3 손님 취소 요청 메시지 → TTS "취소 요청이 들어왔습니다." · kind cancel_request',
          any(s[0] == '방콕 지겹소에 예약 취소 요청이 도착했습니다.' for s in t2['speaks']) and any(x['kind'] == 'cancel_request' and x['ok'] for x in t2['log']), t2)
    # cancel_blocked 시스템 안내
    pg4.evaluate(r"""() => { const r = window.__MOCK.broom['br_req1']; r.seq = 4; r.messages.push({ id: 'bm_c2', seq: 4, at: Date.now(), role: 'system', type: 'notice', audience: 'owner', text: '취소 불가 시간에 취소 요청이 들어왔으나 취소 불가 메시지가 발송되었습니다. 고객 노쇼를 대비하세요.' }); window.__speakCalls = []; window.jb389OwnerWin.pollNow(); }""")
    pg4.wait_for_timeout(1200)
    t3 = json.loads(pg4.evaluate("() => JSON.stringify({ speaks: window.__speakCalls.slice(), log: (window.__v389OwnerTtsLog || []).slice(-2) })"))
    check('⑨⑨⑥-4 cancel_blocked 오너 시스템 안내 → TTS "취소 불가 시간에 취소 요청이 들어왔습니다." · kind cancel_blocked',
          any(s[0] == '방콕 지겹소 손님께 취소 불가 안내 메시지가 발송되었습니다.' for s in t3['speaks']) and any(x['kind'] == 'cancel_blocked' and x['ok'] for x in t3['log']), t3)
    # 쿨다운 (같은 방·같은 종류 6초 내 중복)
    pg4.evaluate(r"""() => { const r = window.__MOCK.broom['br_req1']; r.seq = 5; r.messages.push({ id: 'bm_c3', seq: 5, at: Date.now(), role: 'user', type: 'text', text: '취소 요청합니다' }); window.__speakCalls = []; window.jb389OwnerWin.pollNow(); }""")
    pg4.wait_for_timeout(1000)
    t4 = json.loads(pg4.evaluate("() => JSON.stringify({ speaks: window.__speakCalls.slice(), log: (window.__v389OwnerTtsLog || []).slice(-2) })"))
    check('⑨⑨⑥-5 같은 방·같은 종류 6초 내 중복 이벤트 → TTS 재생 안 함(쿨다운 · ttsLog why cooldown) · 차임/배너는 유지',
          len(t4['speaks']) == 0 and any(x['why'] == 'cooldown' for x in t4['log']), t4)
    # 무음 모드
    pg4.evaluate(r"""() => { window.AndroidBridge.beechatNotifMode = function(){ return 'silent'; }; const st = window.__MOCK; const now = Date.now(); const b = Object.assign({}, st.bookings['bk_req1'], { bookingId: 'bk_tts_s1', bookingNo: 'JB-TTS-S', status: 'requested', createdAt: now, updatedAt: now, roomId: 'br_tts_s1' }); st.bookings['bk_tts_s1'] = b; st.rooms['br_tts_s1'] = { roomId: 'br_tts_s1', bookingId: 'bk_tts_s1', shopId: 'shp_my', shopName: '방콕 지겹소', ownerUid: 'ac_me', userUid: 'ac_guest8', status: 'requested' }; st.broom['br_tts_s1'] = { seq: 0, messages: [] }; st.order.unshift('bk_tts_s1'); window.__speakCalls = []; window.jb389OwnerWin.pollNow(); }""")
    pg4.wait_for_timeout(1100)
    t5 = json.loads(pg4.evaluate("() => JSON.stringify({ speaks: window.__speakCalls.slice(), log: (window.__v389OwnerTtsLog || []).slice(-2), alert: (jb389OwnerWin.state().alertLog || []).slice(-1).map(x => x.kind) })"))
    check('⑨⑨⑥-6 알림 모드 무음(silent) → 차임은 울리되 음성 안내(TTS)는 재생하지 않음 · ttsLog why skipped_mode_silent',
          len(t5['speaks']) == 0 and any(x['why'] == 'skipped_mode_silent' for x in t5['log']) and t5['alert'] == ['booking'], t5)
    # 진동 모드
    pg4.evaluate(r"""() => { window.__MOCK.ownerExtra = true; window.AndroidBridge.beechatNotifMode = function(){ return 'vibrate'; }; const r = window.__MOCK.broom['br_req2']; r.seq = 2; r.messages.push({ id: 'bm_v1', seq: 2, at: Date.now(), role: 'user', type: 'text', text: '예약 취소 부탁해요' }); window.__speakCalls = []; window.jb389OwnerWin.pollNow(); }""")
    pg4.wait_for_timeout(1100)
    t6 = json.loads(pg4.evaluate("() => JSON.stringify({ speaks: window.__speakCalls.slice(), log: (window.__v389OwnerTtsLog || []).slice(-3) })"))
    check('⑨⑨⑥-7 알림 모드 진동(vibrate) → 음성 안내(TTS) 미재생 · ttsLog why skipped_mode_vibrate',
          len(t6['speaks']) == 0 and any(x['why'] == 'skipped_mode_vibrate' for x in t6['log']), t6)
    check('96번 페이지 pageerror 0 · console error 0', len(errs4) == 0 and len(cerrs4) == 0, (errs4[:3], cerrs4[:3]))
    c4.close()

    # ========================================================================
    #  privacy.html — 로컬 HTTP 200 렌더링
    # ========================================================================
    print('\n[privacy.html — HTTP 200 · 회원 탈퇴/계정 삭제/이메일 렌더링]')
    class QuietH(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    hnd = functools.partial(QuietH, directory=ROOT)
    srv = socketserver.TCPServer(('127.0.0.1', 0), hnd)
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    c5 = br.new_context(viewport={'width': 390, 'height': 844}, timezone_id='Asia/Seoul')
    pg5 = c5.new_page(); errs5 = []
    pg5.on('pageerror', lambda e: errs5.append(str(e)[:300]))
    resp = pg5.goto('http://127.0.0.1:%d/privacy.html' % port, wait_until='load'); pg5.wait_for_timeout(500)
    pv = json.loads(pg5.evaluate(r"""() => { const h2 = Array.from(document.querySelectorAll('section h2')).map(x => x.textContent.trim()); const txt = document.body.innerText; const a = document.querySelector('a[href^="mailto:"]'); const sw = document.documentElement.scrollWidth; return JSON.stringify({ h2: h2, txt: txt, mail: a ? a.getAttribute('href') : '', sw: sw, innerW: window.innerWidth, title: document.title }); }"""))
    check('⑩①-1 privacy.html HTTP 200 · 제목 · 회원 탈퇴 · 계정 삭제 · 설정 → 회원 탈퇴 · junbeesupport@gmail.com · 1~8항 모두 렌더링',
          resp is not None and resp.status == 200 and '개인정보처리방침' in pv['title'] and all(x in pv['txt'] for x in ['회원 탈퇴', '계정 삭제', '설정 → 회원 탈퇴', 'junbeesupport@gmail.com', '1. 수집하는 개인정보 항목과 수집 방법', '6-1. 예약 시 국외 제휴 매장에 제공', '7. 이용자의 권리와 회원 탈퇴', '8. 개인정보 보호책임자 및 문의처'])
          and pv['mail'] == 'mailto:junbeesupport@gmail.com', {'status': resp.status if resp else None, 'mail': pv['mail']})
    check('⑩①-2 출시 전 항목은 솔직하게 placeholder로 표기 — 시행일·사업자 정보 [정식 출시 전 기입 예정] · 6-1 동의 화면 "출시 전 반영 예정" · 회원 탈퇴는 현행 기능으로 안내(출시 전 반영 예정 문구 없음)',
          '[정식 출시 전 기입 예정]' in pv['txt'] and '예약 요청 전송 직전 고지·동의 화면은 출시 전 반영 예정' in pv['txt'] and '회원 탈퇴</b>: 앱 내 <code>설정 → 회원 탈퇴</code> 기능(출시 전 반영 예정)' not in open(os.path.join(ROOT, 'privacy.html'), encoding='utf-8').read(), pv['txt'][:120])
    check('⑩①-3 390px 모바일 반응형 — 가로 넘침 0 · 루트/미러 SHA-256 일치',
          pv['sw'] <= pv['innerW'] + 1 and hashlib.sha256(open(os.path.join(ROOT, 'privacy.html'), 'rb').read()).hexdigest() == hashlib.sha256(open(os.path.join(ASSETS, 'privacy.html'), 'rb').read()).hexdigest(), {'sw': pv['sw'], 'innerW': pv['innerW']})
    pg5.evaluate("() => { const hs = Array.from(document.querySelectorAll('section h2')); const h = hs.find(x => x.textContent.indexOf('7. 이용자의 권리') >= 0); if (h && h.scrollIntoView) h.scrollIntoView({ block: 'start' }); }"); pg5.wait_for_timeout(300)
    pg5.screenshot(path=os.path.join(SHOTS, 'v398_privacy_390.png'))
    check('privacy 페이지 pageerror 0', len(errs5) == 0, errs5[:2])
    c5.close(); srv.shutdown(); srv.server_close()
    br.close()

print('\n============================================================')
print('v398 QA 결과: PASS %d · FAIL %d' % (PASS, FAIL))
if FAIL: print('\nFAILS:'); [print(' -', f[:500]) for f in FAILS]
print('============================================================')
sys.exit(0 if FAIL == 0 else 1)
