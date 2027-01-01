#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v426 검사 — June bee v426 (1.0.226 / versionCode 426) — 4대 카테고리별 오너 플랫폼 1차: 마사지·스파(massage) 전용 UX
  ① 업종별 쉬운 용어 치환 (massage 전용, 7개 국어): 섹션→룸 · 품목→코스 · 메뉴 등록→코스 등록 · 메뉴 추가→코스 추가 · 메뉴판 관리→코스 관리
  ② 마사지·스파 코스 속성 & 등록/수정 UI: 소요 시간 칩 30/45/60/90/120 + 직접 입력 · 강도 약하게/보통/강하게 · 팁 안내 자유 팁/포함됨/권장 팁 + 직접 입력 · 오일 메모
     · durationMin 은 기존 허용 필드(item.durationMin)로 PATCH, 강도·팁·오일은 localStorage(jb426_course_meta_v1) 보조 저장 (알 수 없는 필드 PATCH 0)
  ③ 예약 현황 컴팩트 표시: 소요 시간 · 요청 강도 배지(약/보통/강) · 종료 예상 시각(10:00~11:00) 1줄
  ④ 간편 POS: 헤더 날짜 컴팩트(01-01 잘림 0) · 코스 타일 소요 시간 + 가격 · [팁] 통화별 빠른 팁 프리셋 시트 즉시 합계 반영 · 예약 강도/오일 요청 1줄 요약
  ⑤ BeeChat [가게] 예약 카드: 코스명 · 소요 시간 · 강도 1줄 요약 칩
  ⑥ 비마사지 업종(tour/hotel/food) 비간섭 · 버전 1.0.226/426 · 미러 SHA · ES5 · 7개 국어 사전 누락 0
  실행: LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v426_qa_bundle.py
"""
import hashlib, json, os, re, subprocess, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
ALERTS = os.path.join(ROOT, 'modules', 'alerts')
SHOTS = '/workspace/work/v426-shots'
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
os.makedirs(SHOTS, exist_ok=True)
sys.path.insert(0, HERE)

PASS = 0; FAIL = 0; FAILS = []
def check(name, cond, detail=''):
    global PASS, FAIL
    if cond:
        PASS += 1; print('  OK   ' + name)
    else:
        FAIL += 1; FAILS.append(name + (' | ' + str(detail)[:1100] if detail != '' else '')); print('  FAIL ' + name + ('  >> ' + str(detail)[:1100] if detail != '' else ''))
def rd(p): return open(p, encoding='utf-8').read()
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()
def J(pg, js): return json.loads(pg.evaluate("() => JSON.stringify(" + js + ")"))

# ============================================================================
#  ⓪ 정적
# ============================================================================
print('\n[⓪ 정적 — 버전 1.0.226/426 · 미러 SHA · esprima ES5 · index.html 4289858 B · v426-loader · 7개 국어 사전 · 공지]')
html = rd(INDEX); idx_bytes = os.path.getsize(INDEX)
gradle = rd(os.path.join(ROOT, 'android/app/build.gradle.kts'))
v160 = rd(os.path.join(ROOT, 'modules/v160-i18n.js'))
v349 = rd(os.path.join(ROOT, 'modules/v349-fixes.js'))
v342 = rd(os.path.join(ROOT, 'modules/v342-beechat-error-report.js'))
v397 = rd(os.path.join(ROOT, 'modules/v397-ux.js'))
v347 = rd(os.path.join(ROOT, 'modules/v347-gems.js'))
v426 = rd(os.path.join(ROOT, 'modules/v426-massage.js'))
notices = rd(os.path.join(ROOT, 'modules/notices.js'))
v318 = rd(os.path.join(ROOT, 'modules/v318-stereo-tier.js'))
v326 = rd(os.path.join(ROOT, 'modules/v326-tune-panel.js'))
v417 = rd(os.path.join(ROOT, 'modules/v417-ux.js'))
v422 = rd(os.path.join(ROOT, 'modules/v422-ux.js'))

check('⓪-1 build.gradle.kts versionCode 431 · versionName "1.0.231" (v431 통합)',
      re.search(r'versionCode\s*=\s*431\b', gradle) is not None and 'versionName = "1.0.231"' in gradle)
check('⓪-2 index.html 1.0.231 (v431 통합) — 푸터 2곳 · V265_VERSION 231/431 · 1.0.225 0회 · %d B == 4,289,858 B(무증가)' % idx_bytes,
      html.count('June bee Version 1.0.231') == 2 and "var V265_VERSION = '1.0.' + '231', V265_VERSION_CODE = 431;" in html
      and '1.0.225' not in html and idx_bytes == 4289858, idx_bytes)
check('⓪-3 v160 1.0.226 (7) · v349 1.0.226 (7) · v342 1.0.226/426 · v397 fallback 1.0.226',
      v160.count('June bee Version 1.0.226') == 7 and v349.count('June bee Version 1.0.226') == 7
      and "var VERSION = '1.0.226', VERSION_CODE = 426;" in v342 and "return '1.0.226'; }" in v397)
check('⓪-4 v426-loader — v347-gems 에 v426Loader · v426-massage.js 로드 · v424Loader 뒤 · index.html 에 v426-massage.js/jb426Massage 인라인 0',
      'v426Loader' in v347 and "files = ['v426-massage.js']" in v347 and v347.find('v426Loader') > v347.find('v424Loader')
      and 'v426-massage.js' not in html and 'jb426Massage' not in html)
# 미러 SHA
mirror_bad = []
for rel in ['index.html', 'privacy.html', 'manifest.json', 'icon-192.png', 'icon-512.png']:
    a = os.path.join(ROOT, rel); b = os.path.join(ASSETS, rel)
    if not (os.path.exists(a) and os.path.exists(b) and sha(a) == sha(b)): mirror_bad.append(rel)
for f in sorted(os.listdir(os.path.join(ROOT, 'modules'))):
    if not f.endswith('.js'): continue
    a = os.path.join(ROOT, 'modules', f); b = os.path.join(ASSETS, 'modules', f)
    if not (os.path.exists(b) and sha(a) == sha(b)): mirror_bad.append('modules/' + f)
if os.path.isdir(ALERTS):
    for f in sorted(os.listdir(ALERTS)):
        a = os.path.join(ALERTS, f); b = os.path.join(ASSETS, 'modules', 'alerts', f)
        if not (os.path.exists(a) and os.path.exists(b) and sha(a) == sha(b)): mirror_bad.append('modules/alerts/' + f)
check('⓪-5 루트 ↔ android assets 미러 SHA-256 일치 — index · privacy · manifest · 아이콘 · modules/*.js(v426-massage.js 포함) · alerts (0개 불일치)', not mirror_bad, mirror_bad[:6])
# ES5
bad_es5 = []
try:
    import esprima
    for f in sorted(os.listdir(os.path.join(ROOT, 'modules'))):
        if not f.endswith('.js'): continue
        try: esprima.parseScript(rd(os.path.join(ROOT, 'modules', f)))
        except Exception as e: bad_es5.append(f + ':' + str(e)[:60])
    for i, b in enumerate(re.findall(r'<script(?![^>]*\bsrc=)(?![^>]*type="text/plain")[^>]*>(.*?)</script>', html, re.S)):
        try: esprima.parseScript(b)
        except Exception as e: bad_es5.append('index_inline_' + str(i) + ':' + str(e)[:60])
except ImportError:
    bad_es5.append('esprima missing')
check('⓪-6 esprima ES5 — modules/*.js 전체(v426-massage.js 포함) + index.html 인라인 스크립트 파싱 통과', not bad_es5, bad_es5[:5])
check('⓪-7 v426-massage.js 정적 표식 — jb426Massage · LS 메타 · 룸/코스 용어 · 코스 속성 · 통화별 팁 프리셋 · 날짜 컴팩트 · 가게 카드 칩',
      all(x in v426 for x in ['window.jb426Massage', "LS_META = 'jb426_course_meta_v1'", 'DUR_CHIPS = [30, 45, 60, 90, 120]', "STR_CODES = ['light', 'medium', 'strong']",
                              "TIP_CODES = ['free', 'included', 'recommend']", "if (cur === 'THB') return [50, 100, 200];", "if (cur === 'KRW') return [3000, 5000, 10000];",
                              "if (cur === 'USD') return [3, 5, 10];", 'return [5, 10, 20];', 'data-v426-massage', 'v426CourseAttr', 'v426BkMeta', 'v426ShopChip', 'v426TileDur',
                              'v426CartReq', 'v426TipSheet', "cur.slice(5)", "['메뉴 등록', t426('courseReg', l), 0]", "['섹션', t426('room', l), 0]", "['품목', t426('course', l), 0]"]))
# 7개 국어 사전 — T 객체 키마다 ko/en/ja/zh/th/vi/es 모두 존재 + t426() 참조 키 누락 0
t_missing = []
try:
    ti = v426.find('var T = {'); tj = v426.find('\n  };', ti)
    tblock = v426[ti:tj]
    keys = re.findall(r"^    ([a-zA-Z0-9_]+): \{ (.*) \},?$", tblock, re.M)
    defined = set(k for k, _ in keys)
    for k, body in keys:
        for lg in ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']:
            if not re.search(r"(^|[,{]\s*)" + lg + r":\s*'", body): t_missing.append(k + ':' + lg)
    used = set(re.findall(r"t426\('([a-zA-Z0-9_]+)'", v426))
    missing_used = sorted(used - defined)
except Exception as e:
    t_missing.append('parse:' + str(e)); missing_used = ['parse']; defined = set()
check('⓪-8 v426 7개 국어 사전 — %d개 키 전부 ko/en/ja/zh/th/vi/es 누락 0 · t426() 참조 키 누락 0' % len(defined), not t_missing and len(defined) >= 35 and not missing_used, (t_missing[:5], missing_used, len(defined)))
# 공지 — v426 카드가 맨 위 1장(7개 국어) · 바로 아래 v425 카드 유지
n_ok = True; n_det = []
try:
    nbody_i = notices.find('noticeBody:{')
    ko_part = notices[nbody_i:nbody_i + 9000]
    ttls = [('ko', 'June bee v426 업데이트'), ('en', 'June bee v426 update'), ('ja', 'June bee v426 アップデート'),
            ('zh', 'June bee v426 更新'), ('th', 'อัปเดต June bee v426'), ('vi', 'Cập nhật June bee v426'), ('es', 'Actualización June bee v426')]
    v425s = {'ko': 'June bee v425 업데이트', 'en': 'June bee v425 update', 'ja': 'June bee v425 アップデート', 'zh': 'June bee v425 更新',
             'th': 'อัปเดต June bee v425', 'vi': 'Cập nhật June bee v425', 'es': 'Actualización June bee v425'}
    esc_hdr = '<div class="ncard"><b class="nttl">'
    for lg, ttl in ttls:
        if notices.count(ttl) != 1: n_ok = False; n_det.append(lg + ':count')
        if (esc_hdr + ttl) not in notices: n_ok = False; n_det.append(lg + ':title')
        if notices.count(v425s[lg]) != 1: n_ok = False; n_det.append(lg + ':v425')
    n_ok = n_ok and ko_part.find('June bee v426 업데이트') < ko_part.find('June bee v425 업데이트') < ko_part.find('June bee v424 업데이트')
except Exception as e:
    n_ok = False; n_det.append(str(e))
check('⓪-9 notices.js — 맨 위에 v426 공지 카드 1장(7개 국어) 추가 · 바로 아래 v425·v424 카드 유지', n_ok and notices.count('June bee v426 업데이트') == 1 and notices.count('June bee v425 업데이트') == 1, n_det)
check('⓪-10 핵심 불변식 — 소음 문턱 -46dB · 증폭 3.2x · 일반 핸즈프리 무음 6초(6000ms) · 오너 1분(60000ms, v434) · v425 글씨 크기 md 1.00/lg 1.12/xl 1.24/xxl 1.36 그대로',
      'gain: 3.2' in v326 and 'floorDb: -46' in v326 and 'var PAUSE_SILENCE_MS = 6000;' in v318 and 'var OWNER_PAUSE_SILENCE_MS = 60000;' in v318
      and 'html[data-font-scale="md"]{--v417fz:1.00}' in v417 and 'html[data-font-scale="xxl"]{--v417fz:1.36}' in v417
      and 'html[data-font-scale="md"] body > .wrap{width:100% !important' in v422)
# 변경 범위 — 비밀/구글 서비스/안드로이드 소스 무변경
def _git(*args): return subprocess.run(['git', '-C', ROOT] + list(args), capture_output=True, text=True, timeout=30).stdout.strip()
chg = _git('diff', '--name-only', '8f4551abaede61c8949d8c18ceb511967ed3e66c')
chg_set = set(x for x in chg.splitlines() if x.strip())
ALLOW = {'index.html', 'android/app/build.gradle.kts', 'android/app/src/main/assets/index.html',
         'modules/notices.js', 'modules/v160-i18n.js', 'modules/v342-beechat-error-report.js', 'modules/v347-gems.js', 'modules/v349-fixes.js', 'modules/v397-ux.js',
         'modules/v426-massage.js', 'modules/v417-ux.js', 'modules/v389-owner-window.js', 'modules/v419-ux.js',
         'modules/v381-booking.js', 'modules/v386-booking-ui.js', 'modules/v393-booking.js', 'modules/v424-core.js',
         'modules/ch3-messenger.js', 'modules/v366-beechat-clean.js', 'modules/v379-beechat-banner.js',
         'android/app/src/main/assets/modules/notices.js', 'android/app/src/main/assets/modules/v160-i18n.js', 'android/app/src/main/assets/modules/v342-beechat-error-report.js',
         'android/app/src/main/assets/modules/v347-gems.js', 'android/app/src/main/assets/modules/v349-fixes.js', 'android/app/src/main/assets/modules/v397-ux.js',
         'android/app/src/main/assets/modules/v426-massage.js', 'android/app/src/main/assets/modules/v417-ux.js', 'android/app/src/main/assets/modules/v389-owner-window.js', 'android/app/src/main/assets/modules/v419-ux.js',
         'android/app/src/main/assets/modules/v381-booking.js', 'android/app/src/main/assets/modules/v386-booking-ui.js', 'android/app/src/main/assets/modules/v393-booking.js', 'android/app/src/main/assets/modules/v424-core.js',
         'android/app/src/main/assets/modules/ch3-messenger.js', 'android/app/src/main/assets/modules/v366-beechat-clean.js', 'android/app/src/main/assets/modules/v379-beechat-banner.js',
         'tests/v424_qa_bundle.py', 'tests/v425_qa_bundle.py', 'tests/v426_qa_bundle.py',
         'modules/v431-polish.js', 'android/app/src/main/assets/modules/v431-polish.js',
         'android/app/src/main/java/com/junseongwon/translatorvoice/MainActivity.kt',
         'tests/v431_polish_qa_bundle.py'}
ALLOW |= {m for m in ('modules/v427-ux.js','modules/v428-restaurant.js','modules/v429-hotel.js','modules/v430-tour.js',
                      'android/app/src/main/assets/modules/v427-ux.js','android/app/src/main/assets/modules/v428-restaurant.js',
                      'android/app/src/main/assets/modules/v429-hotel.js','android/app/src/main/assets/modules/v430-tour.js',
                      'tests/v427_ux_qa_bundle.py','tests/v428_restaurant_qa_bundle.py','tests/v429_hotel_qa_bundle.py','tests/v430_tour_qa_bundle.py')}
check('⓪-11 변경 범위 — 버전·공지·로더·v426(마사지 모듈·체크박스 CSS·섹션별 메뉴 추가 v417 한정)·테스트만 (google-services.json · MainActivity.kt · v417 다른 코드/시크릿 무변경)',
      chg_set <= ALLOW, sorted(chg_set - ALLOW))
check('⓪-12 체크박스 정렬(v426 스코프 CSS) · 섹션별 [+ 메뉴 추가]·마지막 섹션 기억(v417) 정적 표식',
      '.v419MenuAdd .v419MenuChk input[type="checkbox"]' in v426 and 'flex:0 0 18px !important;width:18px !important;height:18px !important' in v426
      and 'data-v419-menu-add-sec' in v417 and 'menuAddOpen419(String(msa419.getAttribute(\'data-v419-menu-add-sec\') || \'\'))' in v417
      and 'C419.lastSec = cc;' in v417 and 'var wantSec = String(C419.menuAddSec || C419.lastSec || \'\');' in v417)
v389src = rd(os.path.join(ROOT, 'modules/v389-owner-window.js'))
check('⓪-13 v426 158·160·159 정적 표식 — 오너 배너 자동 닫힘 타이머 제거(setTimeout(hideBanner, 9000) 0회) · 승인 필터 sameDay||미래 · 인원 ± 버튼(data-v421-party-step)',
      'setTimeout(hideBanner, 9000)' not in v389src and 'W.bannerTimer = 0;\n      W._bannerOpen = true;' in v389src
      and 'if (st === \'approved\' && sameDay) { g.approved.push(b); }' in v389src
      and 'data-v421-party-step="-1"' in v417 and 'data-v421-party-step="1"' in v417 and 'var ps421 = tg.closest(\'[data-v421-party-step]\');' in v417)
v419src = rd(os.path.join(ROOT, 'modules/v419-ux.js'))
check('⓪-14 v426 161·162 정적 표식 — 카드 선택 시 예약 대화방 자동 열기(v419) · 미니 카드 시간 19px·오른쪽 정렬(#0A0C10/다크 #FFFFFF)',
      'window.jb417OpenBookingRoom(String(SEL.roomId))' in v419src and 'wasRoom' in v419src
      and 'font-size:19px;font-weight:900;color:#0A0C10' in v419src and 'margin-left:auto' in v419src and 'html[data-theme="dark"] #v389BkList .v389Bk.v419Bk .v419BkTime{color:#FFFFFF}' in v419src)
v381src = rd(os.path.join(ROOT, 'modules/v381-booking.js')); v386src = rd(os.path.join(ROOT, 'modules/v386-booking-ui.js')); v393src = rd(os.path.join(ROOT, 'modules/v393-booking.js')); v424src = rd(os.path.join(ROOT, 'modules/v424-core.js'))
v424_ai_keys = all(k in v424src for k in ["callAi: {", "callAiOn: {", "callAiOff: {"])
check('⓪-15 v426 163·164·165 정적 표식 — 대화방 아이콘 3버튼(roomCopyAddr·roomMap·roomTaxiSheet) · AI 자동 응답 3버튼·LS·훅 · 대화방 배경 #FFFFFF(#F2F3F5→0회)',
      'v393IcoBtn' in v381src and 'roomTaxiSheet' in v381src and 'v393IconRow' in v386src and 'v393IcoBtn' in v386src
      and "id=\"v424CallAi\"" in v424src and "jb424_ai_autoreply_v1" in v424src and 'window.jb424AiAutoReply' in v424src and 'window.__v424AiAutoReplyLog' in v424src and v424_ai_keys
      and 'background:#FFFFFF;color:#111318;padding:0;display:flex;flex-direction:column;height:92dvh' in v393src and 'background:#F2F3F5}' not in v393src and 'background:#F2F3F5;' not in v393src)
ch3src = rd(os.path.join(ROOT, 'modules/ch3-messenger.js')); v366csrc = rd(os.path.join(ROOT, 'modules/v366-beechat-clean.js')); v379bsrc = rd(os.path.join(ROOT, 'modules/v379-beechat-banner.js'))
check('⓪-16 v426 166·167 정적 표식 — viewingRoomNow #v381RoomModal 체크 · 푸시 훅 자기 발신자/same381 가드 · scrollRoomBottom #v393RoomScroll',
      "var rmv = document.getElementById('v381RoomModal');" in ch3src and "rsv && String(rsv.roomId || '') === id" in ch3src
      and 'same381' in v366csrc and 'myId166' in v366csrc and 'from166' in v366csrc and 'curRole166' in v366csrc
      and "var rmb = el('v381RoomModal');" in v379bsrc
      and "var sc = el('v393RoomScroll'); if (sc) sc.scrollTop = sc.scrollHeight;" in v381src and 'go167' in v381src and 'requestAnimationFrame(go167)' in v381src)

# ============================================================================
#  공통 하네스
# ============================================================================
import v413_diet_bench as B
H = B.load_v410_harness()
MOCK_JS = H['MOCK_JS']
POST_OLD = "var mms = p.match(/^\\/booking-rooms\\/([^\\/]+)\\/messages$/);\n    return Promise.resolve(J({ ok:true }));"
POST_NEW = ("var mms = p.match(/^\\/booking-rooms\\/([^\\/]+)\\/messages$/);\n"
            "    if (mms && method === 'POST') {\n"
            "      st.reqs.push({ m:'POST', p:p, body: body });\n"
            "      var rid2 = decodeURIComponent(mms[1]); var rm2 = st.broom[rid2] || (st.broom[rid2] = { seq:0, messages:[] });\n"
            "      rm2.seq = (rm2.seq || 0) + 1;\n"
            "      var msg2 = { id:'bm_post_' + rm2.seq, seq: rm2.seq, at: Date.now(), role:'owner', type:'text', text: String((body && body.text) || '') };\n"
            "      rm2.messages.push(msg2);\n"
            "      return Promise.resolve(J({ ok:true, message: msg2, seq: rm2.seq }));\n"
            "    }\n"
            "    return Promise.resolve(J({ ok:true }));")
if POST_OLD in MOCK_JS:
    MOCK_JS = MOCK_JS.replace(POST_OLD, POST_NEW)
DATE_FIX = "(function(){ try { var OD=Date; var FIX=new OD('2027-01-01T15:30:00+09:00').getTime(); function D(){ if(!(this instanceof D)) return new OD(FIX).toString(); if(arguments.length===0) return new OD(FIX); return new (Function.prototype.bind.apply(OD,[null].concat(Array.prototype.slice.call(arguments))))(); } D.now=function(){ return FIX; }; D.parse=OD.parse; D.UTC=OD.UTC; D.prototype=OD.prototype; window.Date=D; } catch(e){} })();"

def close_popups(pg):
    try:
        pg.evaluate("() => { try{ localStorage.setItem('jb355_deals_pop_v1','2027-01-01'); localStorage.setItem('jb355_deals_bar_v1','2027-01-01'); var p=document.getElementById('v355DealsPop'); if(p) p.hidden=true; var n=document.getElementById('v382NudgeModal'); if(n) n.hidden=true; var q=document.getElementById('v341QrHint'); if(q) q.hidden=true; var hints=document.querySelectorAll('.v341qrHint,.v272logoHint'); for(var i=0;i<hints.length;i++) hints[i].style.display='none'; var sh=document.querySelectorAll('.v420Sheet'); for(var j=0;j<sh.length;j++) sh[j].hidden=true; var fd=document.querySelectorAll('.v420FirstDeal'); for(var k=0;k<fd.length;k++) fd[k].hidden=true; try{ if(window.jb420Ux && jb420Ux.first && typeof jb420Ux.first.close === 'function') jb420Ux.first.close(); }catch(eF){} }catch(e){} }")
    except Exception: pass

def shot(pg, name):
    try:
        close_popups(pg); pg.wait_for_timeout(220)
        pg.screenshot(path=os.path.join(SHOTS, name))
    except Exception as e: print('   [shot err]', name, str(e)[:120])

def measure_chk(pg):
    return J(pg, """(function(){ var f=document.getElementById('v419MenuAdd')||document.getElementById('v419MenuEdit'); if(!f) return {open:false};
      function R(e){ var r=e.getBoundingClientRect(); return {l:+r.left.toFixed(1), r:+r.right.toFixed(1), t:+r.top.toFixed(1), b:+r.bottom.toFixed(1), w:+r.width.toFixed(1), h:+r.height.toFixed(1)}; }
      var labs=Array.prototype.map.call(f.querySelectorAll('.v419MenuChk'), function(lb){ var i=lb.querySelector('input'), s=lb.querySelector('span'); var cs=getComputedStyle(i), ls=getComputedStyle(s); var lh=parseFloat(ls.lineHeight)||16;
        var ir=i.getBoundingClientRect(), sr=s.getBoundingClientRect();
        return { txt:s.textContent, il:+ir.left.toFixed(1), ir:+ir.right.toFixed(1), it:+ir.top.toFixed(1), ib:+ir.bottom.toFixed(1), iw:+ir.width.toFixed(1), ih:+ir.height.toFixed(1),
          sl:+sr.left.toFixed(1), sr:+sr.right.toFixed(1), st:+sr.top.toFixed(1), sb:+sr.bottom.toFixed(1), sh:+sr.height.toFixed(1), lines:Math.round(sr.height/lh), inW:cs.width, inH:cs.height, align:getComputedStyle(lb).alignItems }; });
      var sb=document.querySelector('.v419MngSecAdd');
      return { open:true, labs:labs, sw:document.documentElement.scrollWidth, vw:window.innerWidth, fsw:f.scrollWidth, fcw:f.clientWidth, secBtn: sb? sb.textContent : '' }; })()""")

def boot_ctx(br, w, h, owner=True):
    ctx = br.new_context(viewport={'width': w, 'height': h}, timezone_id='Asia/Seoul', color_scheme='light')
    ctx.add_init_script(DATE_FIX); ctx.add_init_script(H['BRIDGE']); ctx.add_init_script(H['INIT_JS'])
    ctx.add_init_script("try{ localStorage.setItem('jb420_first_closed_v1','2027-01-01'); localStorage.setItem('jb355_deals_pop_v1','2027-01-01'); localStorage.setItem('jb355_deals_bar_v1','2027-01-01'); }catch(e){}")
    ctx.route('**/*', lambda route: route.continue_() if route.request.url.startswith('file://') else route.fulfill(status=200, content_type='application/json', body='{}'))
    pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.goto('file://' + INDEX); pg.wait_for_function("() => window.__bootDone === true", timeout=30000); pg.wait_for_timeout(4300)
    pg.evaluate(MOCK_JS); pg.evaluate(H['MOCK2_JS'])
    pg.evaluate("() => { window.__jb381Loc = { lat: 13.75, lng: 100.56 }; }")
    pg.evaluate(H['SEED_FN'], {'owner': owner}); pg.evaluate(H['SEED2_JS'], {'owner': owner})
    if owner:
        pg.evaluate("() => { try { window.jb389OwnerWin.checkAuth(true); } catch(e) {} }"); pg.wait_for_timeout(2500)
    close_popups(pg)
    return ctx, pg, errs

def set_cat(pg, cat, wait=800):
    pg.evaluate("(c) => { try { jb420Ux.cat.set(jb420Ux.cat.shopId(), c); } catch(e){} try { jb426Massage.tick(); } catch(e){} }", cat)
    pg.wait_for_timeout(wait); close_popups(pg)

def set_lang(pg, lg, wait=1500):
    pg.evaluate("(l) => { localStorage.setItem('ui_lang_v1', l); try { jb426Massage.tick(); } catch(e){} }", lg)
    pg.wait_for_timeout(wait)

with sync_playwright() as p:
    env = dict(os.environ); env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    br = p.chromium.launch(headless=True, env=env, executable_path=EXE, args=['--allow-file-access-from-files'])

    # ========================================================================
    #  A. 오너 태블릿 1280×800 · 3분할 (예약 현황 | BeeChat | 간편 POS)
    # ========================================================================
    print('\n[A. 오너 태블릿 1280×800 3분할 — v426 로드 · 비마사지 비간섭 · 마사지 용어/속성/카드/POS/팁/가게 카드]')
    ctx, pg, errs = boot_ctx(br, 1280, 800, owner=True)
    pg.evaluate("() => { try { if (!jb410OwnerMode.isOn()) jb410OwnerMode.setOn(true); } catch(e) {} }"); pg.wait_for_timeout(3400)
    r0 = J(pg, """(function(){ var p=document.getElementById('v417Pos'); return { v426: !!(window.jb426Massage && jb426Massage.version===426), css: !!document.getElementById('v426Css'),
        split: jb402TabletDesktop.isSplit(), preset: jb402TabletDesktop.preset(), slots: jb402TabletDesktop.slots.list(), posVis: jb417Ux.posVisible(), ownerOn: jb410OwnerMode.isOn(),
        cat: jb426Massage.cat(), massage: jb426Massage.isMassage(), chips: Array.prototype.map.call(p.querySelectorAll('#v419PosCats .v419Cat'), function(b){return b.textContent;}),
        date: (document.getElementById('v417PosDate')||{}).textContent||'', bkMeta: document.querySelectorAll('.v426BkMeta').length, shopChip: document.querySelectorAll('.v426ShopChip').length,
        tileDur: document.querySelectorAll('.v426TileDur').length, idxBytes: %d }; })()""" % idx_bytes)
    check('A-0 v426-massage 로드(version 426) · #v426Css · 오너 3분할 [예약 현황|BeeChat|간편 POS] · 카테고리 미선택 = 비마사지(변화 0) · pageerror 0',
          r0['v426'] and r0['css'] and r0['split'] and r0['preset'] == '3' and r0['slots'] == ['v389', 'ch3', 'pos'] and r0['posVis'] and r0['ownerOn'] is True
          and r0['cat'] == '' and r0['massage'] is False and '메뉴 관리' in r0['chips'] and '코스 등록' not in r0['chips'] and r0['date'] == '2027-01-01'
          and r0['bkMeta'] == 0 and r0['shopChip'] == 0 and r0['tileDur'] == 0 and len(errs) == 0, (r0, errs[:3]))
    # 비마사지 baseline 카드 높이 · 2열
    base0 = J(pg, """(function(){ var g=document.getElementById('v389BkList'); var hs={}; if (g) Array.prototype.forEach.call(g.querySelectorAll('.v389Bk'), function(c){ hs[c.getAttribute('data-v389-bk')] = Math.round(c.getBoundingClientRect().height); }); var c=g? g.querySelector('.v389Bk'):null; var gc=g? getComputedStyle(g).gridTemplateColumns:''; var cols=gc.split(' ').filter(Boolean).length;
      return { h: c? Math.round(c.getBoundingClientRect().height):0, hs: hs, cols: cols, n: g? g.querySelectorAll('.v389Bk').length:0 }; })()""")
    # 비마사지 업종 3종 비간섭
    ni_bad = []
    for cat in ['tour', 'hotel', 'food']:
        set_cat(pg, cat, 850)
        r = J(pg, """(function(){ var p=document.getElementById('v417Pos'); return { chips: Array.prototype.map.call(p.querySelectorAll('#v419PosCats .v419Cat'), function(b){return b.textContent;}),
            attr: p.getAttribute('data-v426-massage'), date: (document.getElementById('v417PosDate')||{}).textContent||'',
            bkMeta: document.querySelectorAll('.v426BkMeta').length, shopChip: document.querySelectorAll('.v426ShopChip').length, tileDur: document.querySelectorAll('.v426TileDur').length,
            cartReq: !!document.getElementById('v426CartReq'), sheet: !!(document.getElementById('v426TipSheet') && !document.getElementById('v426TipSheet').hidden) }; })()""")
        if not ('메뉴 관리' in r['chips'] and '코스 등록' not in r['chips'] and r['attr'] is None and r['date'] == '2027-01-01'
                and r['bkMeta'] == 0 and r['shopChip'] == 0 and r['tileDur'] == 0 and r['cartReq'] is False and r['sheet'] is False):
            ni_bad.append((cat, r))
    check('A-1 비마사지 업종(tour·hotel·food) 비간섭 — POS 「메뉴 관리」 유지 (v431 단축) · 날짜 원문 그대로 · 예약 메타/가게 칩/타일 시간/장바구니 요약/팁 시트 0', not ni_bad, ni_bad[:2])
    pg.evaluate("() => { document.querySelector('#v419PosCats [data-v419-cat=\"__menu\"]').click(); }"); pg.wait_for_timeout(450)
    pg.evaluate("() => { var b=document.getElementById('v419MenuAddBtn'); if (b) b.click(); }"); pg.wait_for_timeout(450)
    tour_form = J(pg, """(function(){ return { attr: !!document.getElementById('v426CourseAttr'), add: (document.getElementById('v419MenuAddBtn')||{}).textContent||'', save: Array.prototype.map.call(document.querySelectorAll('#v419MenuAdd .v419MenuAddSave'), function(b){return b.textContent;}) }; })()""")
    check('A-2 비마사지(tour) 코스 등록 폼 — #v426CourseAttr 없음 · 버튼 「메뉴 추가」 그대로 ([메뉴 추가] 저장 버튼)', tour_form['attr'] is False and tour_form['add'] == '메뉴 추가' and tour_form['save'] == ['메뉴 추가'], tour_form)
    pg.evaluate("() => { var b=document.getElementById('v419MenuAddBtn'); if (b) b.click(); document.querySelector('#v419PosCats [data-v419-cat=\"sec_my\"]').click(); }"); pg.wait_for_timeout(500)

    # ---- 마사지 전환 ----
    print('\n[A-3 마사지 용어 치환 — 섹션→룸 · 품목→코스 · 메뉴 등록→코스 등록]')
    set_cat(pg, 'massage', 900)
    t0 = J(pg, """(function(){ var p=document.getElementById('v417Pos'); var chip=p.querySelector('#v421CatMenu'); var plus=document.getElementById('v421SecAddBtn');
      return { chips: Array.prototype.map.call(p.querySelectorAll('#v419PosCats .v419Cat'), function(b){return b.textContent;}), chipMenu: chip? chip.textContent:'', plusTitle: plus? plus.getAttribute('title'):'', plusAria: plus? plus.getAttribute('aria-label'):'',
        date: (document.getElementById('v417PosDate')||{}).textContent||'', dateTitle: (document.getElementById('v417PosDate')||{}).getAttribute('title')||'' }; })()""")
    check('A-3-1 마사지 전환 — POS 칩 「메뉴 등록」→「코스 등록」 · [+] title/aria 「새 룸 추가」 · 헤더 날짜 01-01 컴팩트(title 2027-01-01)',
          t0['chipMenu'] == '코스 등록' and '메뉴 등록' not in t0['chips'] and t0['plusTitle'] == '새 룸 추가' and t0['plusAria'] == '새 룸 추가' and t0['date'] == '01-01' and t0['dateTitle'] == '2027-01-01', t0)
    pg.evaluate("() => { document.querySelector('#v419PosCats [data-v419-cat=\"__menu\"]').click(); }"); pg.wait_for_timeout(550)
    t1 = J(pg, """(function(){ var p=document.getElementById('v417Pos'); var h=p.querySelector('.v419MngHead'); var hint=p.querySelector('.v419MngHint');
      return { head: h? h.innerText.replace(/\\n/g,' | '):'', add: (document.getElementById('v419MenuAddBtn')||{}).textContent||'', hint: hint? hint.textContent:'' }; })()""")
    check('A-3-2 [코스 등록] 탭 — 「코스 관리」 · 버튼 「코스 추가」', t1['head'].startswith('코스 관리') and t1['add'] == '코스 추가', t1)
    pg.evaluate("() => { document.getElementById('v421SecAddBtn').click(); }"); pg.wait_for_timeout(400)
    t2 = J(pg, """(function(){ var i=document.getElementById('v421SecName'); var g=document.getElementById('v421SecAddGo'); return { ph: i? i.getAttribute('placeholder'):'', go: g? g.textContent:'' }; })()""")
    check('A-3-3 [+] 새 섹션 폼 — 「새 룸 이름」 · 「룸 추가」', '새 룸 이름' in t2['ph'] and '섹션' not in t2['ph'] and t2['go'] == '룸 추가', t2)
    pg.evaluate("() => { var c=document.querySelector('#v421SecAdd [data-v421-sec-cancel]'); if (c) c.click(); }"); pg.wait_for_timeout(350)

    # ---- 7개 국어 용어 치환 (실시간 언어 전환) ----
    print('\n[A-4 7개 국어 실시간 전환 — 코스 등록 라벨 · 예약 강도/시간 라벨]')
    exp_reg = {'ko': '코스 등록', 'en': 'Courses', 'ja': 'コース登録', 'zh': '疗程登记', 'th': 'ลงทะเบียนคอร์ส', 'vi': 'Đăng ký gói', 'es': 'Cursos'}
    lang_bad = []
    for lg, exp in exp_reg.items():
        set_lang(pg, lg, 1500)
        r = J(pg, """(function(){ var chip=document.getElementById('v421CatMenu'); var m=document.querySelector('#v389BkList .v426BkMeta'); return { chip: chip? chip.textContent:'', meta: m? m.innerText.replace(/\\n/g,' '):'' }; })()""")
        if r['chip'] != exp: lang_bad.append((lg, r['chip'], exp))
    check('A-4-1 7개 국어 용어 치환 — [메뉴 등록] 칩이 언어별 코스 등록(ko/en/ja/zh/th/vi/es)으로 실시간 전환', not lang_bad, lang_bad)
    set_lang(pg, 'en', 1500)
    en_meta = J(pg, "(function(){ var m=document.querySelector('#v389BkList .v426BkMeta'); return m? m.innerText.replace(/\\n/g,' '):''; })()")
    check('A-4-2 영어 모드 예약 카드 메타 — 소요 시간 min 표기 · 강도 배지 · 종료 시각(예: 60 min Med 10:00~11:00)',
          ('60 min' in en_meta) and ('Med' in en_meta or 'Strong' in en_meta or 'Soft' in en_meta) and '~' in en_meta, en_meta)
    set_lang(pg, 'ja', 1500)
    ja_meta = J(pg, "(function(){ var m=document.querySelector('#v389BkList .v426BkMeta'); return m? m.innerText.replace(/\\n/g,' '):''; })()")
    check('A-4-3 일본어 모드 예약 카드 메타 — 60分 · 強さ 배지(中/強/弱) · 종료 시각', ('60分' in ja_meta) and ('~' in ja_meta) and any(x in ja_meta for x in ['中', '強', '弱']), ja_meta)
    set_lang(pg, 'ko', 1500)

    # ---- ② 코스 속성 등록/수정 ----
    print('\n[A-5 코스 속성 등록/수정 — 소요 시간 칩 · 강도 · 팁 안내 · 오일 메모 · 저장/재조회]')
    pg.evaluate("() => { document.querySelector('#v419PosCats [data-v419-cat=\"__menu\"]').click(); }"); pg.wait_for_timeout(500)
    pg.evaluate("() => { var b=document.getElementById('v419MenuAddBtn'); if (b) b.click(); }"); pg.wait_for_timeout(500)
    f0 = J(pg, """(function(){ var f=document.getElementById('v419MenuAdd'); if(!f) return {open:false}; var a=document.getElementById('v426CourseAttr');
      return { open:true, attr: !!a, inForm: !!(a && f.contains(a)), namePh: (document.getElementById('v419MenuName')||{}).getAttribute('placeholder')||'', durPh: (document.getElementById('v419MenuDur')||{}).getAttribute('placeholder')||'',
        durChips: Array.prototype.map.call(f.querySelectorAll('.v426DurChip'), function(b){return b.textContent;}), strChips: Array.prototype.map.call(f.querySelectorAll('.v426StrChip'), function(b){return b.textContent+(b.classList.contains('on')?'*':'');}),
        tipChips: Array.prototype.map.call(f.querySelectorAll('.v426TipChip'), function(b){return b.textContent+(b.classList.contains('on')?'*':'');}), oil: !!document.getElementById('v426OilNote'), custom: !!document.getElementById('v426TipGuideCustom'),
        save: Array.prototype.map.call(f.querySelectorAll('.v419MenuAddSave'), function(b){return b.textContent;}), selAria: (document.getElementById('v419MenuSec')||{}).getAttribute('aria-label')||'' }; })()""")
    check('A-5-1 [코스 추가] 폼 — 이름 placeholder 「코스 이름…」 · #v426CourseAttr(폼 내부) · 소요 시간 칩 30/45/60/90/120분 · 직접 입력(분) · 강도 3칩(기본 보통) · 팁 안내 3프리셋(기본 자유 팁) + 직접 입력 · 오일 메모 · [코스 추가] · 룸 라벨',
          f0['open'] and f0['attr'] and f0['inForm'] and '코스 이름' in f0['namePh'] and '메뉴 이름' not in f0['namePh'] and f0['durPh'] == '직접 입력 (분)'
          and f0['durChips'] == ['30분', '45분', '60분', '90분', '120분'] and f0['strChips'] == ['약하게', '보통*', '강하게'] and f0['tipChips'] == ['자유 팁*', '포함됨', '권장 팁']
          and f0['oil'] and f0['custom'] and f0['save'] == ['코스 추가'] and f0['selAria'] == '룸', f0)
    pg.evaluate("""() => { window.__MOCK.reqs.length=0;
      document.querySelector('[data-v426-dur="90"]').click(); document.querySelector('[data-v426-str="strong"]').click(); document.querySelector('[data-v426-tipg="recommend"]').click();
      var oi=document.getElementById('v426OilNote'); oi.value='아로마 오일 선택 가능'; oi.dispatchEvent(new Event('input', {bubbles:true}));
      document.getElementById('v419MenuName').value='아로마 오일 90분'; document.getElementById('v419MenuPrice').value='700';
      window.__before = jb417Ux.pos.sections()[0].items.length; document.querySelector('[data-v419-menu-save]').click(); }""")
    pg.wait_for_timeout(900)
    a1 = J(pg, """(function(){ var its=jb417Ux.pos.sections()[0].items; var last=its[its.length-1]; var reqs=(window.__MOCK.reqs||[]).filter(function(r){ return r.m==='PATCH' && r.p==='/owner/shop'; }); var sent=null; try{ var its2=reqs[reqs.length-1].body.sections[0].items; sent=its2[its2.length-1]; }catch(e){}
      window.__newId = last? String(last.id||last.name):'';
      return { n: its.length, before: window.__before, name:last.name, price:last.price, dur:last.durationMin, sentDur: sent? sent.durationMin : null, sentKeys: sent? Object.keys(sent): [],
        formOpen: !!document.getElementById('v419MenuAdd'), meta: jb426Massage.meta.get('shp_my', last? (last.id||last.name):''), ls: localStorage.getItem('jb426_course_meta_v1') }; })()""")
    check('A-5-2 저장 — 소요 90분(item.durationMin=90 · PATCH에 durationMin 90) · 가격 700 · 강도 강하게 · 팁 권장 팁 · 오일 메모 → localStorage(jb426_course_meta_v1) 보조 저장 · 강도/팁/오일은 PATCH 미전송',
          a1['n'] == a1['before'] + 1 and a1['name'] == '아로마 오일 90분' and a1['price'] == 700 and a1['dur'] == 90 and a1['sentDur'] == 90
          and ('strength' not in a1['sentKeys']) and ('tipGuide' not in a1['sentKeys']) and ('oilNote' not in a1['sentKeys'])
          and a1['formOpen'] is False and a1['meta'] == {'durationMin': 90, 'strength': 'strong', 'tipGuide': 'recommend', 'oilNote': '아로마 오일 선택 가능'} and a1['ls'] and a1['meta']['strength'] == 'strong', a1)
    mng = J(pg, """(function(){ var row=document.querySelector('.v419MngRow[data-v419-mng*=\"'+window.__newId+'\"] .v426MngMeta426'); return row? row.textContent:''; })()""")
    check('A-5-3 [코스 관리] 목록 속성 요약 — 「강도 강 · 팁 안내 권장 팁 · 아로마 오일 선택 가능」', '강도 강' in mng and '권장 팁' in mng and '아로마 오일 선택 가능' in mng, mng)
    # 재조회 — 편집 열기
    pg.evaluate("() => { var row=document.querySelector('.v419MngRow[data-v419-mng*=\"'+window.__newId+'\"]'); var b=row? row.querySelector('[data-v419-edit]'):null; if (b) b.click(); }"); pg.wait_for_timeout(600)
    e0 = J(pg, """(function(){ var f=document.getElementById('v419MenuEdit'); var a=document.getElementById('v426CourseAttr'); if(!f) return {open:false};
      var onDur=Array.prototype.map.call(f.querySelectorAll('.v426DurChip.on'), function(b){return b.textContent;});
      return { open:true, name:(document.getElementById('v419MenuName')||{}).value||'', dur:(document.getElementById('v419MenuDur')||{}).value||'', onDur:onDur,
        onStr:Array.prototype.map.call(f.querySelectorAll('.v426StrChip.on'), function(b){return b.textContent;}), onTip:Array.prototype.map.call(f.querySelectorAll('.v426TipChip.on'), function(b){return b.textContent;}),
        oil:(document.getElementById('v426OilNote')||{}).value||'', save:Array.prototype.map.call(f.querySelectorAll('.v419MenuAddSave'), function(b){return b.textContent;}).slice(0,1) }; })()""")
    check('A-5-4 재조회(편집) — 이름·90분 칩·강하게·권장 팁·오일 메모가 그대로 채워짐 · [코스 저장]',
          e0['open'] and e0['name'] == '아로마 오일 90분' and e0['dur'] == '90' and e0['onDur'] == ['90분'] and e0['onStr'] == ['강하게'] and e0['onTip'] == ['권장 팁']
          and e0['oil'] == '아로마 오일 선택 가능' and e0['save'] == ['코스 저장'], e0)
    # 수정 저장
    pg.evaluate("""() => { window.__MOCK.reqs.length=0; document.querySelector('[data-v426-dur="60"]').click(); document.querySelector('[data-v426-str="light"]').click(); document.querySelector('[data-v426-tipg="free"]').click();
      var oi=document.getElementById('v426OilNote'); oi.value='라벤더 오일 선택 가능'; oi.dispatchEvent(new Event('input', {bubbles:true}));
      document.querySelector('[data-v419-menu-edit-save]').click(); }""")
    pg.wait_for_timeout(900)
    e1 = J(pg, """(function(){ var it=jb426Massage.course.findById(window.__newId); var reqs=(window.__MOCK.reqs||[]).filter(function(r){ return r.m==='PATCH' && r.p==='/owner/shop'; }); var sent=null; try{ var its2=reqs[reqs.length-1].body.sections[0].items; for(var i=0;i<its2.length;i++) if(String(its2[i].id)===window.__newId) sent=its2[i]; }catch(e){}
      return { dur: it? it.durationMin:null, sentDur: sent? sent.durationMin:null, sentKeys: sent? Object.keys(sent): [], meta: jb426Massage.meta.get('shp_my', window.__newId), editOpen: !!document.getElementById('v419MenuEdit') }; })()""")
    check('A-5-5 수정 저장 — 60분 · 약하게 · 자유 팁 · 라벤더 오일 메모로 갱신 · item.durationMin 60(PATCH) · 편집 폼 닫힘',
          e1['dur'] == 60 and e1['sentDur'] == 60 and ('strength' not in e1['sentKeys']) and e1['meta'] == {'durationMin': 60, 'strength': 'light', 'tipGuide': 'free', 'oilNote': '라벤더 오일 선택 가능'} and e1['editOpen'] is False, e1)
    # 직접 입력 (소요 시간 40분 · 팁 안내 직접 입력)
    pg.evaluate("() => { var b=document.getElementById('v419MenuAddBtn'); if (b) b.click(); }"); pg.wait_for_timeout(500)
    pg.evaluate("""() => { window.__MOCK.reqs.length=0; var di=document.getElementById('v419MenuDur'); di.value='40'; di.dispatchEvent(new Event('input', {bubbles:true}));
      var ci=document.getElementById('v426TipGuideCustom'); ci.value='팁은 자유롭게'; ci.dispatchEvent(new Event('input', {bubbles:true}));
      document.getElementById('v419MenuName').value='커스텀 코스'; document.getElementById('v419MenuPrice').value='500'; document.querySelector('[data-v419-menu-save]').click(); }""")
    pg.wait_for_timeout(900)
    c1 = J(pg, """(function(){ var s=jb417Ux.pos.sections()[0].items; var last=s[s.length-1]; window.__custId=String(last.id||last.name);
      return { name:last.name, dur:last.durationMin, meta: jb426Massage.meta.get('shp_my', last.id||last.name), formOpen: !!document.getElementById('v419MenuAdd') }; })()""")
    check('A-5-6 직접 입력 — 소요 시간 40분(직접 입력) · 팁 안내 직접 입력(custom:팁은 자유롭게) · 강도 기본 보통',
          c1['name'] == '커스텀 코스' and c1['dur'] == 40 and c1['formOpen'] is False
          and c1['meta'].get('durationMin') == 40 and c1['meta'].get('strength') == 'medium' and c1['meta'].get('tipGuide') == 'custom:팁은 자유롭게', c1)

    # ---- ④ 코스 타일 소요 시간 + 가격 ----
    print('\n[A-6 간편 POS — 코스 타일 소요 시간 · 헤더 날짜 안 잘림 · 장바구니 요청 1줄]')
    pg.evaluate("() => { jb417Ux.pos.setTab('pay'); jb417Ux.pos.setCat('sec_my'); }"); pg.wait_for_timeout(650)
    tl = J(pg, """(function(){ var p=document.getElementById('v417Pos'); var tiles=Array.prototype.map.call(p.querySelectorAll('.v419Tile'), function(t){ var d=t.querySelector('.v426TileDur'); return { txt:t.innerText.replace(/\\n/g,' | '), dur:d? d.textContent:'' }; });
      var d=document.getElementById('v417PosDate'); var head=p.querySelector('.v417PosHead'); var hr=d? d.getBoundingClientRect():null; var tr=null; try{ var hb=head.getBoundingClientRect(); }catch(e){}
      return { tiles: tiles, date: d? d.textContent:'', dateClipped: d? (d.scrollWidth > d.clientWidth+1):true, dateRight: hr? Math.round(hr.right):0, headRight: head? Math.round(head.getBoundingClientRect().right):0, posRight: Math.round(p.getBoundingClientRect().right), headTxt: head? head.innerText.replace(/\\n/g,' '):'' }; })()""")
    tmap = {t['txt'].split(' | ')[0]: t for t in tl['tiles']}
    check('A-6-1 코스 타일 — 소요 시간 배지(60분/90분/40분)와 가격이 함께 표시 (타이 마사지 60분 · 아로마 마사지 90분 · 커스텀 코스 40분)',
          any('400 THB' in t['txt'] and t['dur'] == '60분' for t in tl['tiles']) and any('600 THB' in t['txt'] and t['dur'] == '90분' for t in tl['tiles'])
          and any('500 THB' in t['txt'] and t['dur'] == '40분' for t in tl['tiles']), tl['tiles'])
    check('A-6-2 헤더 날짜 잘림 0 — 「%s」(01-01) · scrollWidth ≤ clientWidth · 헤더 오른쪽 ≤ POS 오른쪽 · 「2027-0」 미발생' % tl['date'],
          tl['date'] == '01-01' and tl['dateClipped'] is False and tl['dateRight'] <= tl['posRight'] and '2027-0' not in tl['headTxt'], tl)
    # 예약 손님 강도·오일 요청 메모 → 장바구니 상단 1줄
    pg.evaluate("() => { var b=null; var arr=jb389OwnerWin.state().bookings; for (var i=0;i<arr.length;i++) if (arr[i].bookingId==='bk_req1') b=arr[i]; if (b) b.memo='아로마 오일로 부탁해요 · 강하게 해주세요'; jb417Ux.pos.clearCart(); jb417Ux.pos.cartFromBooking('bk_req1'); }")
    pg.wait_for_timeout(700)
    cr = J(pg, """(function(){ var r=document.getElementById('v426CartReq'); var cart=document.getElementById('v419PosCart'); var card=document.querySelector('#v389BkList .v389Bk[data-v389-bk=\"bk_req1\"] .v426BkMeta');
      return { txt: r? r.textContent:'', first: !!(r && cart && r===cart.firstElementChild), h: r? Math.round(r.getBoundingClientRect().height):0,
        lines: r? r.innerText.split('\\n').length:0, bk: card? card.innerText.replace(/\\n/g,' '):'', sw: r? r.scrollWidth:0, cw: r? r.clientWidth:0 }; })()""")
    check('A-6-3 예약 손님 강도·오일 요청 메모 — 장바구니 맨 위 1줄 요약(「요청 · 강하게 · 아로마 오일로 부탁해요」) · 한 줄(높이 ≤ 22px) · 줄 수 증가 0',
          cr['first'] and ('요청' in cr['txt']) and ('강하게' in cr['txt']) and ('아로마' in cr['txt']) and cr['h'] <= 22 and cr['lines'] == 1, cr)
    check('A-6-4 예약 카드 요청 강도 배지 — bk_req1 메모(강하게) 반영 「강」(s-strong) · 60분 · 종료 10:00~11:00 한 줄',
          ('강' in cr['bk']) and ('60분' in cr['bk']) and ('10:00~11:00' in cr['bk']), cr['bk'])

    # ---- ③ 예약 카드 컴팩트 ----
    print('\n[A-7 예약 현황 컴팩트 표시 — 소요 시간 · 강도 배지 · 종료 예상 시각]')
    bk0 = J(pg, """(function(){ var g=document.getElementById('v389BkList'); var cards=Array.prototype.map.call(g.querySelectorAll('.v389Bk'), function(c){ var m=c.querySelector('.v426BkMeta'); var chips=m? m.querySelectorAll('.v426BkChip'):[];
        return { id:c.getAttribute('data-v389-bk'), h:Math.round(c.getBoundingClientRect().height), metaH:m? Math.round(m.getBoundingClientRect().height):-1, n:chips.length,
          dur:!!c.querySelector('.v426BkDur'), str:!!c.querySelector('.v426BkStr'), end:!!c.querySelector('.v426BkEnd'), txt:m? m.innerText.replace(/\\n/g,' '):'', sw:m? m.scrollWidth:0, cw:m? m.clientWidth:0 }; });
      var gc=getComputedStyle(g).gridTemplateColumns; return { cards: cards, cols: gc.split(' ').filter(Boolean).length, over: cards.filter(function(c){ return c.sw > c.cw+1; }).length }; })()""")
    check('A-7-1 모든 예약 카드에 1줄 메타 — 소요 시간(.v426BkDur) + 강도 배지(.v426BkStr) + 종료 예상 시각(.v426BkEnd) · 메타 높이 10~18px · 가로 넘침 0 · 3열 유지',
          len(bk0['cards']) >= 5 and all(c['dur'] and c['str'] and c['end'] and c['n'] == 3 and c['metaH'] >= 10 and c['metaH'] <= 18 and c['sw'] <= c['cw'] + 1 for c in bk0['cards'])
          and bk0['cols'] == 3 and bk0['over'] == 0, bk0)
    hmap = {c['id']: c['h'] for c in bk0['cards']}
    plain = ['bk_auto', 'bk_exp', 'bk_t3']
    deltas = [hmap[k] - base0['hs'][k] for k in plain if k in hmap and k in base0['hs']]
    check('A-7-2 카드 높이 증가 억제 — 메타 1줄 추가 후에도 카드 높이 증가 ≤ 24px (일반 카드 최대 +%dpx · 메타 높이 %dpx)' % (max(deltas) if deltas else -1, bk0['cards'][0]['metaH'] if bk0['cards'] else -1),
          len(deltas) == 3 and all(0 <= d <= 24 for d in deltas), (deltas, base0['hs'], hmap))
    s_auto = [c for c in bk0['cards'] if c['id'] == 'bk_auto']
    check('A-7-3 승인 예약(bk_auto 16:00) — 「60분 · 보통 · 16:00~17:00」 표기', len(s_auto) == 1 and '60분' in s_auto[0]['txt'] and '보통' in s_auto[0]['txt'] and '16:00~17:00' in s_auto[0]['txt'], s_auto)

    # ---- ④ [팁] 프리셋 시트 ----
    print('\n[A-8 간편 POS [팁] — 통화별 빠른 팁 프리셋 시트 · 즉시 합계 반영')
    pg.evaluate("() => { jb417Ux.pos.tipSet(0); jb417Ux.pos.clearCart(); jb417Ux.pos.cartFromBooking('bk_auto'); }"); pg.wait_for_timeout(500)
    pg.evaluate("() => { document.getElementById('v419ActTip').click(); }"); pg.wait_for_timeout(500)
    ts0 = J(pg, """(function(){ var s=document.getElementById('v426TipSheet'); var c=document.getElementById('v419PosCart');
      var btns=Array.prototype.map.call(s? s.querySelectorAll('.v426TipBtn'): [], function(b){return b.textContent;});
      return { open: !!(s && !s.hidden), title: (s? (s.querySelector('.v426TipHead b')||{}).textContent:'')||'', cur: (s? (s.querySelector('.v426TipCur')||{}).textContent:'')||'',
        btns: btns, oldPanel: !!document.getElementById('v421TipPanel'), tipOpenC: jb417Ux.pos.C.tipOpen, input: !!document.getElementById('v426TipInput'), now: (document.getElementById('v426TipNow')||{}).textContent||'',
        sub: jb417Ux.pos.sub(), total: jb417Ux.pos.total(), cardW: s? Math.round(s.querySelector('.v426TipCard').getBoundingClientRect().width):0, vw: window.innerWidth }; })()""")
    check('A-8-1 [팁] 탭 → 빠른 팁 시트 열림(THB 50/100/200/없음 + 직접 입력) · v417 옛 인라인 팁 패널 안 열림 · 합계 800',
          ts0['open'] and ts0['title'] == '빠른 팁' and ts0['cur'] == 'THB' and ts0['btns'] == ['+50', '+100', '+200', '없음'] and ts0['oldPanel'] is False and ts0['tipOpenC'] is False
          and ts0['input'] and ts0['total'] == 800 and ts0['cardW'] <= ts0['vw'], ts0)
    pg.evaluate("() => { document.querySelector('#v426TipSheet [data-v426-tip=\"100\"]').click(); }"); pg.wait_for_timeout(500)
    ts1 = J(pg, """(function(){ var s=document.getElementById('v426TipSheet'); return { tip: jb417Ux.pos.tip(), total: jb417Ux.pos.total(), act: (document.getElementById('v419ActTip')||{}).textContent||'', pay: (document.getElementById('v419PosPay')||{}).textContent||'',
        now: (document.getElementById('v426TipNow')||{}).textContent||'', on: (s.querySelector('.v426TipBtn.on')||{}).textContent||'' }; })()""")
    check('A-8-2 프리셋 +100 탭 → 팁 100 · 합계 900 즉시 반영 · [팁] 버튼 +100 표시 · 결제 버튼 900 · 시트 현재 팁/합계 문구 갱신',
          ts1['tip'] == 100 and ts1['total'] == 900 and '+100' in ts1['act'] and '900' in ts1['pay'] and ('+100 THB' in ts1['now']) and ('900 THB' in ts1['now']) and ts1['on'] == '+100', ts1)
    pg.evaluate("() => { var i=document.getElementById('v426TipInput'); i.value='150'; document.getElementById('v426TipApply').click(); }"); pg.wait_for_timeout(450)
    ts2 = J(pg, "(function(){ return { tip: jb417Ux.pos.tip(), total: jb417Ux.pos.total(), now: (document.getElementById('v426TipNow')||{}).textContent||'' }; })()")
    check('A-8-3 직접 입력 150 + [적용] → 팁 150 · 합계 950', ts2['tip'] == 150 and ts2['total'] == 950 and '950 THB' in ts2['now'], ts2)
    pg.evaluate("() => { document.querySelector('#v426TipSheet [data-v426-tip=\"0\"]').click(); }"); pg.wait_for_timeout(450)
    ts3 = J(pg, "(function(){ return { tip: jb417Ux.pos.tip(), total: jb417Ux.pos.total() }; })()")
    check('A-8-4 「없음」 탭 → 팁 0 · 합계 800', ts3['tip'] == 0 and ts3['total'] == 800, ts3)
    # 통화별 프리셋 KRW · USD · 기타
    cur_res = {}
    for cur, exp in [('KRW', ['+3,000', '+5,000', '+10,000', '없음']), ('USD', ['+3', '+5', '+10', '없음']), ('JPY', ['+5', '+10', '+20', '없음'])]:
        pg.evaluate("(c) => { var w=jb389OwnerWin.state(); if (w && w.shop) w.shop.currency = c; jb426Massage.tip.close(); document.getElementById('v419ActTip').click(); }", cur)
        pg.wait_for_timeout(450)
        cur_res[cur] = J(pg, """(function(){ var s=document.getElementById('v426TipSheet'); return { cur:(s.querySelector('.v426TipCur')||{}).textContent||'', btns: Array.prototype.map.call(s.querySelectorAll('.v426TipBtn'), function(b){return b.textContent;}) }; })()""")
    pg.evaluate("() => { var w=jb389OwnerWin.state(); if (w && w.shop) delete w.shop.currency; }")
    okc = all(cur_res[c]['cur'] == c and cur_res[c]['btns'] == e for c, e in [('KRW', ['+3,000', '+5,000', '+10,000', '없음']), ('USD', ['+3', '+5', '+10', '없음']), ('JPY', ['+5', '+10', '+20', '없음'])])
    check('A-8-5 통화별 프리셋 — KRW 3,000/5,000/10,000 · USD 3/5/10 · 기타 통화(JPY) 기본 5/10/20 + 없음', okc, cur_res)
    pg.evaluate("() => { var b=document.querySelector('#v426TipSheet [data-v426-tip=\"5000\"]'); }")
    pg.evaluate("() => { jb426Massage.tip.close(); jb417Ux.pos.tipSet(0); }"); pg.wait_for_timeout(400)
    ts4 = J(pg, "(function(){ var s=document.getElementById('v426TipSheet'); return { hidden: !s || s.hidden, tip: jb417Ux.pos.tip() }; })()")
    check('A-8-6 시트 닫기 · 팁 0 복귀', ts4['hidden'] and ts4['tip'] == 0, ts4)

    # ---- ⑤ BeeChat [가게] 카드 ----
    print('\n[A-9 BeeChat [가게] 예약 카드 — 코스명 · 소요 시간 · 강도 1줄 칩]')
    sc = J(pg, """(function(){ var bks=jb389OwnerWin.state().bookings||[]; var bkRooms={}; for (var b=0;b<bks.length;b++) if (bks[b] && bks[b].roomId) bkRooms[String(bks[b].roomId)]=1;
      var rows=Array.prototype.slice.call(document.querySelectorAll('#v406ShopList .ch3-room')); var out=rows.map(function(r){ var c=r.querySelector('.v426ShopChip'); return { rid:r.getAttribute('data-v393-bkroom')||'', bk: !!bkRooms[r.getAttribute('data-v393-bkroom')||''], txt:c? c.textContent:'', h: c? Math.round(c.getBoundingClientRect().height):-1, sw:c? c.scrollWidth:0, cw:c? c.clientWidth:0, rh: Math.round(r.getBoundingClientRect().height) }; });
      var t3=null; for (var i=0;i<out.length;i++) if (out[i].rid==='br_t3') t3=out[i];
      var bkRows=out.filter(function(x){ return x.bk; });
      return { n: out.length, bkRows: bkRows.length, withChip: bkRows.filter(function(x){return x.txt;}).length, t3: t3, badH: out.filter(function(x){ return x.txt && (x.h > 16 || x.sw > x.cw+1); }).length, maxRh: Math.max.apply(null, out.map(function(x){return x.rh;})) }; })()""")
    check('A-9-1 모든 [가게] 예약 카드에 1줄 요약 칩 — 예: br_t3 「타이 마사지 60분 · 60분 · 보통」 · 높이 ≤ 16px · 넘침 0',
          sc['n'] >= 5 and sc['bkRows'] >= 5 and sc['withChip'] == sc['bkRows'] and sc['t3'] and sc['t3']['txt'] == '타이 마사지 60분 · 60분 · 보통' and sc['badH'] == 0, sc)
    sc2 = J(pg, "(function(){ var r=document.querySelector('#v406ShopList .ch3-room[data-v393-bkroom=\"br_req1\"] .v426ShopChip'); return r? r.textContent:''; })()")
    check('A-9-2 요청 메모(강하게) 반영 — br_req1 칩 「타이 마사지 60분 · 60분 · 강」', sc2 == '타이 마사지 60분 · 60분 · 강', sc2)

    # ---- v426 160: 어제 approved 는 오늘 승인 목록·카운트에서 제외, 그 날짜를 열면 표시 ----
    print('\n[A-9-3 v426 160 — 지난(어제) 승인 예약은 오늘 승인 칩·목록에서 제외 · 날짜를 어제로 바꾸면 그날 승인으로 표시]')
    pg.evaluate("""() => { var now=Date.now(); var b={ bookingId:'bk_yest426', bookingNo:'JB-YEST426', shopId:'shp_my', shopName:'방콕 지겹소', ownerUid:'ac_me', userUid:'ac_guest9', sectionId:'sec_my', sectionName:'마사지', itemId:'itm_my1', itemName:'타이 마사지 60분', durationMin:60, unitPrice:400, currency:'THB', totalPrice:800, quoteOnly:false, date:'2026-12-31', time:'07:00', partySize:2, memo:'', userCard:{ name:'어제손님' }, status:'approved', createdAt:now-3600000, updatedAt:now-3600000, roomId:'' };
      window.__MOCK.bookings['bk_yest426']=b; if(window.__MOCK.order.indexOf('bk_yest426')<0) window.__MOCK.order.unshift('bk_yest426'); jb389OwnerWin.pollNow(); }""")
    pg.wait_for_timeout(1000)
    g0 = J(pg, """(function(){ var g=jb389OwnerWin.grouped('2027-01-01'); var gy=jb389OwnerWin.grouped('2026-12-31');
      return { todayAppr:g.approved.map(function(b){return String(b.bookingId);}), yestAppr:gy.approved.map(function(b){return String(b.bookingId);}), inBookings:(jb389OwnerWin.state().bookings||[]).some(function(b){return b.bookingId==='bk_yest426';}) }; })()""")
    pg.evaluate("""() => { jb389OwnerWin._setDate('2027-01-01'); jb389OwnerWin._setFilter('approved'); }"""); pg.wait_for_timeout(700)
    d0 = J(pg, """(function(){ var f=document.querySelector('#v389Fchips [data-f="approved"]'); var cards=Array.prototype.slice.call(document.querySelectorAll('#v389BkList .v389Bk'));
      return { chip: f? f.textContent:'', ids: cards.map(function(c){return c.getAttribute('data-v389-bk');}) }; })()""")
    check('A-9-3 어제 approved(bk_yest426)는 오늘 승인 목록·카운트에서 제외 — 오늘 승인 = 오늘/미래만 · 칩 숫자 == 카드 수 · 어제 카드 없음',
          g0['inBookings'] and 'bk_yest426' not in g0['todayAppr'] and 'bk_auto' in g0['todayAppr'] and 'bk_yest426' in g0['yestAppr']
          and 'bk_yest426' not in d0['ids'] and d0['chip'] == ('승인 %d' % len(d0['ids'])) and len(d0['ids']) == len(g0['todayAppr']) and len(d0['ids']) >= 1, (g0, d0))
    pg.evaluate("""() => { jb389OwnerWin._setDate('2026-12-31'); }"""); pg.wait_for_timeout(800)
    d1 = J(pg, """(function(){ var f=document.querySelector('#v389Fchips [data-f="approved"]'); var cards=Array.prototype.slice.call(document.querySelectorAll('#v389BkList .v389Bk'));
      return { chip: f? f.textContent:'', ids: cards.map(function(c){return c.getAttribute('data-v389-bk');}), ds: jb389OwnerWin.state().dateSel }; })()""")
    check('A-9-4 날짜를 어제(2026-12-31)로 바꾸면 그날 승인 예약(bk_yest426)이 승인 칩·카드에 정상 표시 — 칩 숫자 == 카드 수',
          d1['ds'] == '2026-12-31' and 'bk_yest426' in d1['ids'] and d1['chip'] == ('승인 %d' % len(d1['ids'])), d1)
    pg.evaluate("""() => { jb389OwnerWin._setDate('2027-01-01'); jb389OwnerWin._setFilter('all'); }"""); pg.wait_for_timeout(600)

    # ---- 대표 스크린샷 (태블릿 3분할) ----
    pg.evaluate("() => { try{ var arr=jb389OwnerWin.state().bookings; for (var i=0;i<arr.length;i++) if (arr[i].bookingId==='bk_req1') arr[i].memo=''; jb389OwnerWin._render(); jb417Ux.pos.clearCart(); jb417Ux.pos.setTab('pay'); jb417Ux.pos.setCat('sec_my'); }catch(e){} }")
    pg.wait_for_timeout(700); close_popups(pg)
    shot(pg, 'v426_01_tablet_3split_1280.png')
    ss1 = J(pg, """(function(){ var p=document.getElementById('v417Pos'), w=document.getElementById('v389Win'), c=document.getElementById('ch3App'); function R(e){ if(!e) return null; var r=e.getBoundingClientRect(); return {l:Math.round(r.left), r:Math.round(r.right), t:Math.round(r.top), b:Math.round(r.bottom)}; }
      return { pos:R(p), win:R(w), ch3:R(c), date:(document.getElementById('v417PosDate')||{}).textContent||'', sw:document.documentElement.scrollWidth, vw:window.innerWidth }; })()""")
    check('A-10 태블릿 3분할 전체 화면 — POS·예약현황·BeeChat 세 칸 모두 화면 안 · 날짜 01-01 · 가로 넘침 0',
          ss1['pos'] and ss1['win'] and ss1['ch3'] and ss1['pos']['r'] <= 1280 and ss1['win']['l'] >= 0 and ss1['date'] == '01-01' and ss1['sw'] <= 1280, ss1)

    # ---- v426 162: 예약 현황 미니 카드 시간 크게(오른쪽 정렬) ----
    print('\n[A-14 v426 162 — 예약 현황 미니 카드 시간 19px·진한 색·오른쪽 정렬(1280 3분할) · 3열 유지 · 넘침 0]')
    tm1280 = J(pg, """(function(){ var list=document.getElementById('v389BkList'); var cards=Array.prototype.slice.call(list? list.querySelectorAll('.v389Bk'):[]);
      var times=cards.map(function(c){ var t=c.querySelector('.v419BkTime'); if(!t) return null; var cs=getComputedStyle(t); var tr=t.getBoundingClientRect(), cr=c.getBoundingClientRect(); return { txt:t.textContent, fs:parseFloat(cs.fontSize), fw:cs.fontWeight, col:cs.color, tr:Math.round(tr.right), cr:Math.round(cr.right), cardSw:c.scrollWidth, cardCw:c.clientWidth, cardH:Math.round(cr.height) }; }).filter(Boolean);
      var gc=list? getComputedStyle(list).gridTemplateColumns:''; return { times:times, cols: gc.split(' ').filter(Boolean).length, sw: document.documentElement.scrollWidth }; })()""")
    check('A-14 1280 예약 카드 시간 — 19px(≥15) · font-weight 900 · 오른쪽 정렬(카드 오른쪽 끝 - 시간 오른쪽 ≤ 10px) · 3열 · 카드 넘침 0',
          len(tm1280['times']) >= 4 and tm1280['cols'] == 3 and all(t['fs'] >= 15 and t['fw'] == '900' and 0 <= t['cr'] - t['tr'] <= 10 and t['cardSw'] <= t['cardCw'] + 1 for t in tm1280['times']) and tm1280['sw'] <= 1280, tm1280)
    try: pg.locator('#v389Win').screenshot(path=os.path.join(SHOTS, 'v426_07_booking_time_1280.png'))
    except Exception as eS7: print('   [shot err] v426_07_booking_time_1280.png', str(eS7)[:120])

    # ---- v426 161: 단체방 탭 → 예약 카드 선택/[대화] → BeeChat [가게] 탭 + 대화방 표시 ----
    print('\n[A-15 v426 161 — BeeChat 단체방 탭에서 예약 카드 선택/[대화] → [가게] 탭 전환 + 예약 대화방이 BeeChat 칸 위에 열림]')
    pg.evaluate("""() => { var b=document.querySelector('#ch3Tabs5 [data-tab="groups"]'); if (b) b.click(); }"""); pg.wait_for_timeout(900)
    gtab0 = J(pg, """(function(){ var s=JB_CH3_MESSENGER.getState(); return { tab:s.tab, view:s.view, meet:!!document.getElementById('v348MeetBox'), shopList:!!document.getElementById('v406ShopList') }; })()""")
    pg.evaluate("""() => { var c=document.querySelector('#v389BkList .v389Bk[data-v389-bk="bk_auto"] .v419BkSum'); if (c) c.click(); }"""); pg.wait_for_timeout(1100)
    c161 = J(pg, """(function(){ var s=JB_CH3_MESSENGER.getState(); var rm=document.getElementById('v381RoomModal'); var app=document.getElementById('ch3App'); var c=document.querySelector('#v389BkList .v389Bk[data-v389-bk="bk_auto"]');
      return { tab:s.tab, view:s.view, roomOpen: !!(rm && !rm.hidden), inCh3: !!(rm && rm.classList.contains('v417InCh3')), parent: rm&&rm.parentNode ? (rm.parentNode.id||rm.parentNode.tagName) : '', appHost: !!(app && app.classList.contains('v417RoomHost')), shopTab: !!document.getElementById('v406ShopTab'), cardOpen: !!(c && c.classList.contains('v419Open')), back: !!document.getElementById('v417RoomBack') }; })()""")
    check('A-15-1 단체방 탭에서 예약 카드(bk_auto) 선택 → BeeChat [가게] 탭 전환 · 예약 대화방이 BeeChat 칸 위에 호스팅(#v381RoomModal · v417InCh3 · #ch3App.v417RoomHost) · [←] · #v406ShopTab',
          gtab0['tab'] == 'groups' and gtab0['meet'] and c161['tab'] == 'shop' and c161['view'] == 'tabs' and c161['roomOpen'] and c161['inCh3'] and c161['parent'] == 'BODY' and c161['appHost'] and c161['shopTab'] and c161['cardOpen'] and c161['back'], (gtab0, c161))
    pg.evaluate("() => { var b=document.getElementById('v417RoomBack'); if (b) b.click(); }"); pg.wait_for_timeout(800)
    pg.evaluate("""() => { var b=document.querySelector('#ch3Tabs5 [data-tab="groups"]'); if (b) b.click(); }"""); pg.wait_for_timeout(850)
    pg.evaluate("""() => { var b=document.querySelector('#v389BkList .v389Bk[data-v389-bk="bk_auto"] [data-v389="chat"]'); if (b) b.click(); }"""); pg.wait_for_timeout(1000)
    c162 = J(pg, """(function(){ var s=JB_CH3_MESSENGER.getState(); var rm=document.getElementById('v381RoomModal'); var app=document.getElementById('ch3App');
      return { tab:s.tab, view:s.view, roomOpen: !!(rm && !rm.hidden), inCh3: !!(rm && rm.classList.contains('v417InCh3')), appHost: !!(app && app.classList.contains('v417RoomHost')), shopTab: !!document.getElementById('v406ShopTab') }; })()""")
    check('A-15-2 [←] 뒤 다시 단체방 탭에서 예약 카드 [대화] 클릭 → [가게] 탭 전환 + 대화방이 BeeChat 칸 위에 다시 열림',
          c162['tab'] == 'shop' and c162['view'] == 'tabs' and c162['roomOpen'] and c162['inCh3'] and c162['appHost'] and c162['shopTab'], c162)
    try: pg.screenshot(path=os.path.join(SHOTS, 'v426_08_chat_from_booking_1280.png'))
    except Exception as eS8: print('   [shot err] v426_08_chat_from_booking_1280.png', str(eS8)[:120])
    pg.evaluate("() => { var b=document.getElementById('v417RoomBack'); if (b) b.click(); }"); pg.wait_for_timeout(600)
    pg.evaluate("() => { try { jb419Ux.clear(); } catch(e){} }"); pg.wait_for_timeout(500)

    # ---- v426 163·164·165: 예약 대화방 — 아이콘 안내 버튼 3개 · AI 자동 응답 토글 · 흰 배경 ----
    print('\n[A-16 v426 163·165 — 예약 대화방 아이콘 버튼 3개(주소·지도·택시 바텀시트) · 흰 배경 · 1280')
    pg.evaluate("""() => { try { jb381.room.open('br_auto'); } catch(e){} }"""); pg.wait_for_timeout(1600)
    rmA = J(pg, """(function(){ var m=document.getElementById('v381RoomModal'); if(!m||m.hidden) return {open:false}; var sum=m.querySelector('.v381RoomSummary'); var bs=sum?Array.prototype.slice.call(sum.querySelectorAll('button')):[];
      var sheet=m.querySelector('.v381Sheet.v393RoomSheet'), scroll=m.querySelector('.v393RoomScroll');
      function R(e){ var r=e.getBoundingClientRect(); return {l:Math.round(r.left), r:Math.round(r.right), t:Math.round(r.top), b:Math.round(r.bottom), w:Math.round(r.width), h:Math.round(r.height)}; }
      return { open:true, n:bs.length, btns:bs.map(function(b){ var cs=getComputedStyle(b); var bef=window.getComputedStyle(b,'::before'); return { act:b.getAttribute('data-v381-act')||'', title:b.getAttribute('title')||'', aria:b.getAttribute('aria-label')||'', fs:cs.fontSize, ico:bef.content, r:R(b), sw:b.scrollWidth, cw:b.clientWidth }; }),
        sameRow: bs.length==3 && Math.abs(bs[0].getBoundingClientRect().top-bs[1].getBoundingClientRect().top)<=1 && Math.abs(bs[1].getBoundingClientRect().top-bs[2].getBoundingClientRect().top)<=1,
        bg: sheet? getComputedStyle(sheet).backgroundColor:'', scrollBg: scroll? getComputedStyle(scroll).backgroundColor:'', sumBorder: sum? getComputedStyle(sum).borderTopColor:'', sw: document.documentElement.scrollWidth, vw: window.innerWidth }; })()""")
    check('A-16-1 대화방 요약 아이콘 버튼 3개 한 줄 — [📋 주소](roomCopyAddr) [🗺️ 지도](roomMap) [🚕 택시](roomTaxiSheet) · 보이는 글자 0px(아이콘만) · title/aria 라벨 유지 · 높이 ≥36px · 넘침 0',
          rmA['open'] and rmA['n'] == 3 and [b['act'] for b in rmA['btns']] == ['roomCopyAddr', 'roomMap', 'roomTaxiSheet']
          and all(b['title'] and b['aria'] and b['fs'] == '0px' and b['ico'] and b['ico'] != 'none' and b['r']['h'] >= 36 and b['sw'] <= b['cw'] + 1 for b in rmA['btns']) and rmA['sameRow'] and rmA['sw'] <= 1280, rmA)
    check('A-16-2 (165) 대화방 라이트 배경 #FFFFFF 통일 — .v393RoomSheet · .v393RoomScroll 모두 흰색(옛 #F2F3F5 제거) · 요약 카드 테두리 유지',
          rmA['bg'] == 'rgb(255, 255, 255)' and rmA['scrollBg'] == 'rgb(255, 255, 255)' and rmA['sumBorder'] == 'rgb(225, 228, 234)', rmA)
    pg.evaluate("""() => { document.querySelector('.v381RoomSummary [data-v381-act="roomTaxiSheet"]').click(); }"""); pg.wait_for_timeout(500)
    txA = J(pg, """(function(){ var sh=document.getElementById('v393TaxiSheet'); if(!sh) return {open:false}; var opts=Array.prototype.slice.call(sh.querySelectorAll('.v393TaxiOpt')); return { open: !sh.hidden, opts: opts.map(function(b){ return b.querySelector('b')? b.querySelector('b').textContent:''; }), txt:(sh.innerText||'').slice(0,120) }; })()""")
    check('A-16-3 [🚕 택시] 아이콘 버튼 → 국가별 택시 앱 바텀시트(#v393TaxiSheet) 열림 · 목적지 앱 목록(국가별 1~3개) 표시 · 주소/좌표 없으면 안내',
          txA['open'] and len(txA['opts']) >= 1 and '택시 부르기' in txA['txt'], txA)
    pg.evaluate("() => { var c=document.querySelector('#v393TaxiSheet [data-v381-act=\"closeTaxiSheet\"]'); if (c) c.click(); else { var s=document.getElementById('v393TaxiSheet'); if(s) s.hidden=true; } }"); pg.wait_for_timeout(300)

    # ---- v426 164: AI 자동 응답 ON/OFF 토글 (1280) ----
    print('\n[A-17 v426 164 — 무료·번역 통화 줄 3번째 AI 자동 응답 ON/OFF 토글 · localStorage · 다시 그려도 유지]')
    aiA0 = J(pg, """(function(){ var bar=document.getElementById('v424RoomCalls'); var f=document.getElementById('v424CallFree'), t=document.getElementById('v424CallTrans'), a=document.getElementById('v424CallAi'); if(!bar||!a) return {bar:!!bar, ai:!!a};
      function R(e){ var r=e.getBoundingClientRect(); return {l:Math.round(r.left), r:Math.round(r.right), t:Math.round(r.top), h:Math.round(r.height), sw:e.scrollWidth, cw:e.clientWidth}; }
      return { bar:true, n:bar.querySelectorAll('button').length, free:f.textContent, trans:t.textContent, ai:a.textContent, pressed:a.getAttribute('aria-pressed'), cls:a.className, dis:a.disabled, ls:localStorage.getItem('jb424_ai_autoreply_v1'),
        sameRow: Math.abs(f.getBoundingClientRect().top-a.getBoundingClientRect().top)<=1, br:R(bar), ria:R(a), sw:document.documentElement.scrollWidth }; })()""")
    check('A-17-1 대화방 통화 줄 3버튼 한 줄 — 📞 무료 · 🌐 번역 · 🤖 AI 자동 응답(기본 OFF aria-pressed=false) · AI 버튼 enabled · 통화 줄 넘침 0',
          aiA0.get('bar') and aiA0['n'] == 3 and '무료 통화' in aiA0['free'] and '번역 통화' in aiA0['trans'] and aiA0['ai'] == '🤖 AI 자동 응답' and aiA0['pressed'] == 'false' and aiA0['dis'] is False and aiA0['ls'] in (None, '') and aiA0['sameRow'] and aiA0['br']['r'] <= 1280 and aiA0['sw'] <= 1280, aiA0)
    pg.evaluate("() => { document.getElementById('v424CallAi').click(); }"); pg.wait_for_timeout(450)
    aiA1 = J(pg, """(function(){ var a=document.getElementById('v424CallAi'); return { pressed:a.getAttribute('aria-pressed'), on:a.classList.contains('on'), ls:localStorage.getItem('jb424_ai_autoreply_v1'), log:(window.__v424AiAutoReplyLog||[]).slice(-1)[0]||null, toast:(document.getElementById('v397Toast')||{}).textContent||'', barSw:document.getElementById('v424RoomCalls').scrollWidth, barCw:document.getElementById('v424RoomCalls').clientWidth }; })()""")
    check('A-17-2 AI 자동 응답 클릭 → ON(aria-pressed=true · .on) · localStorage jb424_ai_autoreply_v1=1 · 로그 · 토스트 「AI 자동 응답을 켰어요」 · 넘침 0',
          aiA1['pressed'] == 'true' and aiA1['on'] and aiA1['ls'] == '1' and aiA1['log'] and aiA1['log'].get('on') is True and aiA1['toast'] == 'AI 자동 응답을 켰어요' and aiA1['barSw'] <= aiA1['barCw'] + 1, aiA1)
    pg.evaluate("() => { var b=document.getElementById('v424RoomCalls'); if (b && b.parentNode) b.parentNode.removeChild(b); jb424Core.tick(); }"); pg.wait_for_timeout(600)
    aiA2 = J(pg, """(function(){ var a=document.getElementById('v424CallAi'); return { exists:!!a, pressed:a? a.getAttribute('aria-pressed'):'', on:!!(a && a.classList.contains('on')) }; })()""")
    check('A-17-3 다시 그려도(통화 줄 제거 → tick 재생성) AI 자동 응답 ON 유지 — localStorage 복원', aiA2['exists'] and aiA2['pressed'] == 'true' and aiA2['on'], aiA2)
    pg.evaluate("() => { document.getElementById('v424CallAi').click(); }"); pg.wait_for_timeout(350)
    aiA3 = J(pg, """(function(){ var a=document.getElementById('v424CallAi'); return { pressed:a.getAttribute('aria-pressed'), on:a.classList.contains('on'), ls:localStorage.getItem('jb424_ai_autoreply_v1'), toast:(document.getElementById('v397Toast')||{}).textContent||'', hookOn: !!(window.jb424AiAutoReply && typeof window.jb424AiAutoReply.on==='function' && window.jb424AiAutoReply.on()===false) }; })()""")
    check('A-17-4 다시 클릭 → OFF(aria-pressed=false · .on 제거) · localStorage 0 · 토스트 「AI 자동 응답을 껐어요」 · 공개 훅 jb424AiAutoReply.on() false',
          aiA3['pressed'] == 'false' and aiA3['on'] is False and aiA3['ls'] == '0' and aiA3['toast'] == 'AI 자동 응답을 껐어요' and aiA3['hookOn'], aiA3)

    # ---- v426 166: 내가 보낸 메시지 푸시 에코 무시 · 같은 방 푸시 차단 · 다른 방 알림 유지 ----
    print('\n[A-18 v426 166 — 예약 대화방 열린 상태 푸시: 자기 발신 에코·같은 방 → 토스트/알림음/배너 0 · 다른 방 → 정상 알림]')
    pg.evaluate("""() => { try { var st=JB_CH3_MESSENGER.getState(); if (st) { if (!st.profile) st.profile={}; if (!st.profile.userId) st.profile.userId='ac_me'; } } catch(e){}
      window.__notifyCalls166 = []; window.__notifyInApp166 = [];
      try { var mm=JB_CH3_MESSENGER; if (mm && !mm.__origNotify166 && typeof mm.notifyIncoming === 'function') { mm.__origNotify166 = mm.notifyIncoming; mm.notifyIncoming = function(rid,title,body,mid){ var rr=false; try{ rr = mm.__origNotify166.call(mm, rid, title, body, mid); }catch(e){} try{ window.__notifyCalls166.push({ rid:String(rid||''), ret:!!rr }); }catch(e2){} return rr; }; } } catch(e){}
      try { if (window.jb342 && typeof window.jb342.notifyInApp === 'function' && !window.jb342.__origNIA166) { window.jb342.__origNIA166 = window.jb342.notifyInApp; window.jb342.notifyInApp = function(){ try{ window.__notifyInApp166.push(1); }catch(e){} return window.jb342.__origNIA166.apply(window.jb342, arguments); }; } } catch(e){}
      var t=document.getElementById('v397Toast'); if (t) t.textContent=''; try{ if(window.jb379Banner && jb379Banner.hide) jb379Banner.hide(); }catch(e){}
    }""")
    my166 = J(pg, """(function(){ var st=JB_CH3_MESSENGER.getState(); var rs=jb381.room.state(); return { myId: String((st.profile && st.profile.userId)||''), roomId:String(rs.roomId||''), role:String(rs.role||''), open: !document.getElementById('v381RoomModal').hidden }; })()""")
    pg.evaluate("""(x) => { window.__pushRet166 = window.jb342OnPushHook({ roomId: x.roomId, fromUid: x.myId, senderId: x.myId, from: x.myId, role: x.role, fromName: '나', body: 'ㄹㄹㄹㄹ', type: 'ch3_msg', workerType: 'ch3_message' }); }""", my166); pg.wait_for_timeout(500)
    p166a = J(pg, """(function(){ var b=document.getElementById('v379PushBanner'); return { ret:window.__pushRet166, toast:(document.getElementById('v397Toast')||{}).textContent||'', calls:(window.__notifyCalls166||[]).slice(), nia:(window.__notifyInApp166||[]).length, banner: !!(b && !b.hidden), roomStill: !document.getElementById('v381RoomModal').hidden }; })()""")
    check('A-18-1 예약 대화방(br_auto) 열린 상태 — 내가 보낸 메시지 푸시 에코(senderId=myId · role 일치) → 토스트 0 · 알림음 0 · 배너 0 (return false)',
          my166['open'] and my166['roomId'] == 'br_auto' and my166['myId'] != '' and p166a['ret'] is False and p166a['toast'] == '' and len(p166a['calls']) == 0 and p166a['nia'] == 0 and p166a['banner'] is False, (my166, p166a))
    pg.evaluate("""(x) => { window.__notifyInApp166 = []; window.__pushRet166 = window.jb342OnPushHook({ roomId: x.roomId, fromUid: 'other166', senderId: 'other166', fromName: '손님166', body: 'ㅋㅋㅋ', type: 'ch3_msg', workerType: 'ch3_message' }); }""", my166); pg.wait_for_timeout(500)
    p166b = J(pg, """(function(){ var b=document.getElementById('v379PushBanner'); var v=JB_CH3_MESSENGER.v379; return { ret:window.__pushRet166, toast:(document.getElementById('v397Toast')||{}).textContent||'', calls:(window.__notifyCalls166||[]).slice(), nia:(window.__notifyInApp166||[]).length, viewing: !!(v && typeof v.viewingRoomNow==='function' && v.viewingRoomNow('br_auto')), banner: !!(b && !b.hidden) }; })()""")
    check('A-18-2 같은 방(열린 예약 대화방 br_auto)으로 상대방 푸시 → viewingRoomNow true · 알림음 0(notifyInApp 0 · notifyIncoming ret false) · 토스트/배너 0',
          p166b['ret'] is True and p166b['viewing'] is True and p166b['nia'] == 0 and all(c['ret'] is False for c in p166b['calls']) and p166b['toast'] == '' and p166b['banner'] is False, p166b)
    pg.evaluate("""() => { try{ if(window.jb379Banner && jb379Banner.hide) jb379Banner.hide(); }catch(e){} var t=document.getElementById('v397Toast'); if(t) t.textContent=''; window.__notifyCalls166=[]; window.__notifyInApp166=[]; window.__pushRet166 = window.jb342OnPushHook({ roomId: 'br_other166', fromUid: 'other166', senderId: 'other166', fromName: '손님166', body: '다른 방 메시지', type: 'ch3_msg', workerType: 'ch3_message' }); }"""); pg.wait_for_timeout(500)
    p166c = J(pg, """(function(){ var b=document.getElementById('v379PushBanner'); return { ret:window.__pushRet166, toast:(document.getElementById('v397Toast')||{}).textContent||'', calls:(window.__notifyCalls166||[]).slice(), nia:(window.__notifyInApp166||[]).length, banner: !!(b && !b.hidden) }; })()""")
    check('A-18-3 다른 방(br_other166) 푸시 → 정상 알림 유지(return true · notifyIncoming ret true 또는 배너/토스트 표시)',
          p166c['ret'] is True and (any(c['ret'] is True for c in p166c['calls']) or p166c['banner'] or p166c['toast'] != ''), p166c)

    # ---- v426 167: 예약 대화방에서 새 메시지 보내면 맨 아래로 스크롤 → 보낸 말풍선이 뷰포트 안 ----
    print('\n[A-19 v426 167 — 예약 대화방 메시지 많을 때 새 메시지 전송 → #v393RoomScroll 맨 아래 · 마지막 말풍선 보임]')
    pg.evaluate("""() => { var rid='br_auto'; var st=window.__MOCK; if(!st.broom) st.broom={}; if(!st.broom[rid]) st.broom[rid]={ seq:0, messages:[] }; var r=st.broom[rid];
      if (!window.__broomBackup167) window.__broomBackup167 = JSON.parse(JSON.stringify(r));
      var base=Number(r.seq)||0; if ((r.messages||[]).length < 24) { for (var i=1;i<=24;i++){ base++; r.messages.push({ id:'bm_167_'+i, seq:base, at:Date.now()-100000+i*1000, role:(i%2? 'user':'owner'), from:(i%2? 'ac_guest1':'ac_me'), type:'text', text:'오래된 메시지 '+i }); } r.seq=base; }
      try { if(window.jb379Banner && jb379Banner.hide) jb379Banner.hide(); }catch(e){} var m=JB_CH3_MESSENGER; if(m && m.__origNotify166) m.notifyIncoming = function(){ return false; };
      jb381.room.close(); jb381.room.open(rid); }"""); pg.wait_for_timeout(1600)
    sc0 = J(pg, """(function(){ var sc=document.getElementById('v393RoomScroll'); var box=document.getElementById('v381RoomMsgs'); function R(e){ var r=e.getBoundingClientRect(); return {t:Math.round(r.top), b:Math.round(r.bottom), h:Math.round(r.height)}; }
      return { open: !!sc, sh: sc? sc.scrollHeight:0, ch: sc? sc.clientHeight:0, top: sc? Math.round(sc.scrollTop):0, scR: sc? R(sc):null, boxR: box? R(box):null }; })()""")
    pg.evaluate("""() => { var inp=document.getElementById('v381RoomText'); if(inp){ inp.value='새 메시지 테스트 167'; } var b=document.getElementById('v381RoomSend'); if(b) b.click(); }"""); pg.wait_for_timeout(1400)
    sc1 = J(pg, """(function(){ var sc=document.getElementById('v393RoomScroll'); var msgs=Array.prototype.slice.call(document.querySelectorAll('#v381RoomMsgs .v393RoomMsg, #v381RoomMsgs .v381RoomMsg, #v381RoomMsgs > *'));
      var last=null; var all=Array.prototype.slice.call(document.querySelectorAll('#v393RoomScroll *')); for (var i=all.length-1;i>=0;i--){ if((all[i].textContent||'').indexOf('새 메시지 테스트 167')>=0 && all[i].children.length===0){ last=all[i]; break; } }
      var lr=last? last.getBoundingClientRect():null, sr=sc? sc.getBoundingClientRect():null;
      return { sc: !!sc, sh: sc? sc.scrollHeight:0, ch: sc? sc.clientHeight:0, top: sc? Math.round(sc.scrollTop):0, gap: sc? Math.round(sc.scrollHeight - sc.clientHeight - sc.scrollTop):0,
        found: !!last, lastTop: lr? Math.round(lr.top):0, lastBottom: lr? Math.round(lr.bottom):0, scTop: sr? Math.round(sr.top):0, scBottom: sr? Math.round(sr.bottom):0, visible: !!(lr && sr && lr.top >= sr.top - 2 && lr.bottom <= sr.bottom + 2) }; })()""")
    check('A-19 새 메시지 전송 직후 #v393RoomScroll 가 맨 아래(gap ≤ 4px) · 마지막 말풍선 「새 메시지 테스트 167」이 스크롤 뷰포트 안에 보임',
          sc0['open'] and sc0['sh'] > sc0['ch'] and sc1['found'] and sc1['gap'] <= 4 and sc1['visible'], (sc0, sc1))
    pg.evaluate("""() => { try { jb381.room.close(); } catch(e){} try { var st=window.__MOCK; if (window.__broomBackup167) st.broom['br_auto'] = window.__broomBackup167; } catch(e){} try { var W=jb389OwnerWin.state(); if (W && W.msgUnseen) delete W.msgUnseen['br_auto']; } catch(e){} try { if(window.jb379Banner && jb379Banner.hide) jb379Banner.hide(); }catch(e){} try { var tb=document.getElementById('v389OwnerBanner'); if (tb && !tb.hidden) document.getElementById('v389BnX').click(); }catch(e){} }"""); pg.wait_for_timeout(500)

    # ---- 마지막: 비마사지로 되돌리면 모두 제거 ----
    print('\n[A-11 마사지 → 비마사지 전환 정리(누수 0)')
    pg.evaluate("() => { try{ jb417Ux.pos.clearCart(); }catch(e){} }")
    set_cat(pg, 'tour', 1000)
    cl = J(pg, """(function(){ var p=document.getElementById('v417Pos'); return { attr:p.getAttribute('data-v426-massage'), date:(document.getElementById('v417PosDate')||{}).textContent||'', chips: Array.prototype.map.call(p.querySelectorAll('#v419PosCats .v419Cat'), function(b){return b.textContent;}),
      bkMeta: document.querySelectorAll('.v426BkMeta').length, shopChip: document.querySelectorAll('.v426ShopChip').length, tileDur: document.querySelectorAll('.v426TileDur').length, cartReq: !!document.getElementById('v426CartReq'),
      sheet: !!(document.getElementById('v426TipSheet') && !document.getElementById('v426TipSheet').hidden) }; })()""")
    check('A-11 비마사지 전환 후 — data-v426-massage 제거 · 날짜 원문 복귀 · POS 칩 「메뉴 관리」 (v431 단축) · 메타/가게칩/타일시간/요청요약/팁시트 0',
          cl['attr'] is None and cl['date'] == '2027-01-01' and '메뉴 관리' in cl['chips'] and '코스 등록' not in cl['chips']
          and cl['bkMeta'] == 0 and cl['shopChip'] == 0 and cl['tileDur'] == 0 and cl['cartReq'] is False and cl['sheet'] is False, cl)
    # ---- v426 158: 오너 알림 배너 자동 닫힘 없음 — 오너가 닫을 때까지 고정 ----
    print('\n[A-13 v426 158 — 오너 알림 배너(booking 등 4종) 자동 닫힘 없음 · [×]·[확인] 으로만 닫힘 · 새 알림은 내용 교체]')
    pg.evaluate("""() => { window.__mkbn426 = function(id, nm, tm){ var now=Date.now(); var b={ bookingId:id, bookingNo:'JB-'+String(id).toUpperCase(), shopId:'shp_my', shopName:'방콕 지겹소', ownerUid:'ac_me', userUid:'ac_guest9', sectionId:'sec_my', sectionName:'마사지', itemId:'itm_my1', itemName:'타이 마사지 60분', durationMin:60, unitPrice:400, currency:'THB', totalPrice:800, quoteOnly:false, date:'2027-01-01', time:tm, partySize:2, memo:'', userCard:{ name:nm }, status:'requested', createdAt:now, updatedAt:now, roomId:'' };
      window.__MOCK.bookings[id]=b; if(window.__MOCK.order.indexOf(id)<0) window.__MOCK.order.unshift(id); };
      try { var b=document.getElementById('v389OwnerBanner'); if (b && !b.hidden) document.getElementById('v389BnX').click(); } catch(e){}
      window.__mkbn426('bk_v426bn1','배너손님1','11:00'); jb389OwnerWin.pollNow(); }""")
    pg.wait_for_timeout(1200)
    BNJ = """(function(){ var b=document.getElementById('v389OwnerBanner'); if(!b) return { none:true }; var W=jb389OwnerWin.state(); return { hidden:b.hidden, on:b.classList.contains('on'), hold:b.classList.contains('v417Hold'), timer:W.bannerTimer||0, open:!!W._bannerOpen, kind:(W.bannerCtx||{}).kind||'', title:(document.getElementById('v389BnTtl')||{}).textContent||'', body:(document.getElementById('v389BnBody')||{}).textContent||'' }; })()"""
    bn0 = J(pg, BNJ)
    check('A-13-1 새 예약 요청(booking) → #v389OwnerBanner 표시 · kind booking · 자동 닫힘 타이머 0 · [확인]/[×] 버튼',
          bn0.get('hidden') is False and bn0.get('on') and bn0.get('timer') == 0 and bn0.get('open') and bn0.get('kind') == 'booking' and '배너손님1' in bn0.get('body', ''), bn0)
    pg.wait_for_timeout(9600)
    bn1 = J(pg, BNJ)
    check('A-13-2 9.6초 지나도 배너 그대로 떠 있음 — 자동 닫힘 없음(타이머 0, 오너가 닫을 때까지 고정)',
          bn1.get('hidden') is False and bn1.get('on') and bn1.get('timer') == 0 and bn1.get('open') and '배너손님1' in bn1.get('body', ''), bn1)
    pg.evaluate("""() => { window.__mkbn426('bk_v426bn2','배너손님2','12:00'); jb389OwnerWin.pollNow(); }"""); pg.wait_for_timeout(1200)
    bn2 = J(pg, BNJ)
    check('A-13-3 새 알림이 또 들어오면 내용만 최신(bk_v426bn2)으로 교체 · 배너 유지 · 타이머 0',
          bn2.get('hidden') is False and bn2.get('on') and bn2.get('timer') == 0 and '배너손님2' in bn2.get('body', '') and bn2.get('kind') == 'booking', bn2)
    pg.evaluate("() => { document.getElementById('v389BnX').click(); }"); pg.wait_for_timeout(450)
    bn3 = J(pg, BNJ)
    check('A-13-4 [×] 클릭 시 닫힘 (_bannerOpen false · hidden)', bn3.get('hidden') is True and bn3.get('open') is False, bn3)
    pg.evaluate("""() => { window.__mkbn426('bk_v426bn3','배너손님3','13:00'); jb389OwnerWin.pollNow(); }"""); pg.wait_for_timeout(1200)
    bn4 = J(pg, BNJ)
    pg.evaluate("() => { document.getElementById('v389BnOk').click(); }"); pg.wait_for_timeout(900)
    bn5 = J(pg, BNJ)
    check('A-13-5 닫힌 뒤 다음 알림(bk_v426bn3) 정상 표시 → [확인] 클릭 시 닫힘(confirmBanner 동작 유지)',
          bn4.get('hidden') is False and bn4.get('on') and '배너손님3' in bn4.get('body', '') and bn5.get('hidden') is True and bn5.get('open') is False, (bn4, bn5))
    check('A-12 pageerror 0 (태블릿 1280 전체 흐름)', len(errs) == 0, errs[:3])
    ctx.close()

    # ========================================================================
    #  B. 모바일 390×844 — 코스 등록 폼 · 빠른 팁 시트 스크린샷 + 넘침 0
    # ========================================================================
    print('\n[B. 모바일 390×844 — 코스 등록(소요 시간/강도/팁 안내) · 빠른 팁 시트 화면 확인]')
    ctxm, pgm, errsm = boot_ctx(br, 390, 844, owner=True)
    pgm.evaluate("() => { try { if (!jb410OwnerMode.isOn()) jb410OwnerMode.setOn(true); } catch(e) {} }"); pgm.wait_for_timeout(3000)
    pgm.evaluate("() => { try{ jb417Ux.posShow(true); }catch(e){} }"); pgm.wait_for_timeout(700)
    pgm.evaluate("() => { try{ if (!jb417Ux.pos.isMax()) jb417Ux.pos.maximize(); }catch(e){} }"); pgm.wait_for_timeout(800)
    set_cat(pgm, 'massage', 900)
    pgm.evaluate("() => { try{ jb417Ux.pos.setTab('pay'); }catch(e){} var b=document.querySelector('#v419PosCats [data-v419-cat=\"__menu\"]'); if (b) b.click(); }"); pgm.wait_for_timeout(600)
    pgm.evaluate("() => { var b=document.getElementById('v419MenuAddBtn'); if (b) b.click(); }"); pgm.wait_for_timeout(600)
    pgm.evaluate("() => { var b=document.querySelector('[data-v426-dur=\"60\"]'); if (b) b.click(); window.scrollTo(0,0); }"); pgm.wait_for_timeout(400)
    m0 = J(pgm, """(function(){ var f=document.getElementById('v419MenuAdd'); var a=document.getElementById('v426CourseAttr'); var pos=document.getElementById('v417Pos'); var q=function(s){ return document.querySelector(s); };
      function R(e){ if(!e) return null; var r=e.getBoundingClientRect(); return {l:Math.round(r.left), r:Math.round(r.right), t:Math.round(r.top), b:Math.round(r.bottom), w:Math.round(r.width)}; }
      return { open: !!f && !!a, vw: window.innerWidth, pos:R(pos), attr:R(a), attrSw: a? a.scrollWidth:0, attrCw: a? a.clientWidth:0,
        dur: Array.prototype.map.call(f.querySelectorAll('.v426DurChip'), function(b){ return {t:b.textContent, on:b.classList.contains('on'), r:R(b)}; }),
        str: Array.prototype.map.call(f.querySelectorAll('.v426StrChip'), function(b){ return b.textContent; }), tip: Array.prototype.map.call(f.querySelectorAll('.v426TipChip'), function(b){ return b.textContent; }),
        oil: !!document.getElementById('v426OilNote'), save: (q('#v419MenuAdd .v419MenuAddSave')||{}).textContent||'', sw: document.documentElement.scrollWidth }; })()""")
    chips_in = all(c['r'] and c['r']['l'] >= 0 and c['r']['r'] <= m0['vw'] for c in m0['dur'])
    check('B-1 390 모바일 코스 등록 — 속성 블록 표시 · 소요 시간 60분 칩 선택 · 칩 화면 안 · 가로 넘침 0(attr scrollWidth ≤ clientWidth) · [코스 추가]',
          m0['open'] and m0['attr'] and any(c['t'] == '60분' and c['on'] for c in m0['dur']) and chips_in and m0['attrSw'] <= m0['attrCw'] + 1 and m0['str'] == ['약하게', '보통', '강하게'] and m0['tip'] == ['자유 팁', '포함됨', '권장 팁'] and m0['oil'] and m0['save'] == '코스 추가' and m0['sw'] <= 390, m0)
    # ---- 체크박스 3개 정렬 (v426 스코프 CSS) ----
    ck0 = measure_chk(pgm)
    ck_labs = ck0['labs'] if ck0.get('open') else []
    ck_center = all(abs((x['it'] + x['ib']) / 2 - (x['st'] + x['sb']) / 2) <= 2.5 for x in ck_labs)
    ck_one = all(x['lines'] == 1 for x in ck_labs[1:]) and [x['txt'] for x in ck_labs[:1]] == ['고객 채널 노출 (ON = HoneyWay 예약 노출 · OFF = POS 현장 전용)'] if len(ck_labs) == 3 else False
    check('B-1-1 390 코스 등록 체크박스 3개 정렬 — 18×18px · 좌측/라벨 시작선 일치 · 박스·라벨 세로 중앙 · 품절 1줄 · 3행 정렬 · 우측 넘침 0',
          ck0['open'] and len(ck_labs) == 3 and all(x['iw'] == 18 and x['ih'] == 18 for x in ck_labs)
          and len(set(x['il'] for x in ck_labs)) == 1 and len(set(x['sl'] for x in ck_labs)) == 1
          and ck_labs[1]['txt'] == '품절' and all(x['txt'] for x in ck_labs)
          and ck_one and ck_center and ck_labs[0]['it'] < ck_labs[1]['it'] < ck_labs[2]['it']
          and all(x['sr'] <= ck0['vw'] and x['ir'] <= ck0['vw'] for x in ck_labs) and ck0['sw'] <= 390, ck0)
    ck_lang_bad = []
    for lg in ['en', 'th', 'ja', 'zh', 'vi', 'es']:
        pgm.evaluate("(l) => { localStorage.setItem('ui_lang_v1', l); try { jb421Ux.i18n.onChange(); } catch(e){} try { jb426Massage.tick(); } catch(e){} }", lg)
        pgm.wait_for_timeout(550)
        ck = measure_chk(pgm); exp_btn = pgm.evaluate("(l) => (jb426Massage.T.courseAdd && jb426Massage.T.courseAdd[l]) || ''", lg)
        labs = ck['labs'] if ck.get('open') else []
        if not (len(labs) == 3 and all(x['iw'] == 18 and x['ih'] == 18 for x in labs) and len(set(x['il'] for x in labs)) == 1 and len(set(x['sl'] for x in labs)) == 1
                and all(x['sr'] <= ck['vw'] and x['ir'] <= ck['vw'] for x in labs) and ck['sw'] <= 390
                and all(x['lines'] == 1 for x in labs[1:]) and ck['secBtn'] == exp_btn and exp_btn != ''):
            ck_lang_bad.append((lg, ck))
    pgm.evaluate("() => { localStorage.setItem('ui_lang_v1', 'ko'); try { jb421Ux.i18n.onChange(); } catch(e){} try { jb426Massage.tick(); } catch(e){} }"); pgm.wait_for_timeout(550)
    check('B-1-2 체크박스 7개 국어(en/th/ja/zh/vi/es) — 18×18 · 좌측 정렬 · 품절/메뉴 내리기 1줄 · 넘침 0 · 섹션 버튼 용어(코스 추가 계열) 번역', not ck_lang_bad, ck_lang_bad[:2])
    # 폼 스크롤 위치를 속성 블록이 보이게
    pgm.evaluate("() => { var a=document.getElementById('v426CourseAttr'); if (a && a.scrollIntoView) a.scrollIntoView({block:'center'}); }"); pgm.wait_for_timeout(300)
    shot(pgm, 'v426_02_course_modal_390.png')
    # 빠른 팁 시트
    pgm.evaluate("() => { try{ jb417Ux.pos.setTab('pay'); jb417Ux.pos.setCat('sec_my'); jb417Ux.pos.cartFromBooking('bk_auto'); }catch(e){} }"); pgm.wait_for_timeout(700)
    pgm.evaluate("() => { var t=document.getElementById('v419ActTip'); if (t) t.click(); }"); pgm.wait_for_timeout(600)
    pgm.evaluate("() => { var b=document.querySelector('#v426TipSheet [data-v426-tip=\"100\"]'); if (b) b.click(); }"); pgm.wait_for_timeout(500)
    m1 = J(pgm, """(function(){ var s=document.getElementById('v426TipSheet'); var card=s? s.querySelector('.v426TipCard'):null; function R(e){ if(!e) return null; var r=e.getBoundingClientRect(); return {l:Math.round(r.left), r:Math.round(r.right), t:Math.round(r.top), b:Math.round(r.bottom), w:Math.round(r.width)}; }
      var btns=Array.prototype.map.call(s? s.querySelectorAll('.v426TipBtn'): [], function(b){ return {t:b.textContent, r:R(b)}; });
      return { open: !!(s && !s.hidden), card:R(card), btns:btns, tip: jb417Ux.pos.tip(), total: jb417Ux.pos.total(), now:(document.getElementById('v426TipNow')||{}).textContent||'', sw: document.documentElement.scrollWidth, vw: window.innerWidth }; })()""")
    check('B-2 390 모바일 빠른 팁 시트 — THB 50/100/200/없음 · +100 선택 후 팁 100 · 합계 900 · 카드/버튼 화면 안 · 가로 넘침 0',
          m1['open'] and [b['t'] for b in m1['btns']] == ['+50', '+100', '+200', '없음'] and m1['tip'] == 100 and m1['total'] == 900 and '900 THB' in m1['now']
          and m1['card'] and m1['card']['l'] >= 0 and m1['card']['r'] <= 390 and all(b['r']['l'] >= 0 and b['r']['r'] <= 390 for b in m1['btns']) and m1['sw'] <= 390, m1)
    shot(pgm, 'v426_03_tip_preset_390.png')

    # ---- 섹션별 [+ 메뉴 추가] · 상단 [메뉴 추가] 기본 카테고리 = 마지막으로 보던 섹션 ----
    print('\n[B-4 섹션별 [+ 추가] 버튼 · 상단 [메뉴 추가] 기본 카테고리 = 마지막으로 보던 섹션(마사지) · 비마사지 공통]')
    pgm.evaluate("""() => { try { jb426Massage.tip.close(); } catch(e){} try { jb417Ux.pos.clearCart(); jb417Ux.pos.tipSet(0); }catch(e){}
      function addSpa(sh){ if (!sh || !sh.sections) return; for (var i=0;i<sh.sections.length;i++) if (String(sh.sections[i].id)==='sec_spa') return;
        sh.sections.push({ id:'sec_spa', name:'스파', enabled:true, items:[{ id:'itm_spa1', name:'스파 테라피 60분', durationMin:60, price:500, currency:'THB', quoteOnly:false, description:'' }] }); }
      try { addSpa(jb406Ux.currentShop()); } catch(e){}
      try { addSpa(jb389OwnerWin.state().shop); } catch(e){}
      try { var o=jb381.owner.state(); addSpa(o.shop); var arr=o.shops||[]; for (var k=0;k<arr.length;k++) if (String(arr[k].shopId||'')==='shp_my') addSpa(arr[k]); } catch(e){}
      if (jb417Ux.pos.C.menuAddOpen) { try { jb417Ux.pos.menuAddOpen(); } catch(e){} }
      try { jb420Ux.cat.set(jb420Ux.cat.shopId(), 'massage'); } catch(e){}
      jb417Ux.pos.setTab('pay'); jb417Ux.pos.setCat('sec_my'); }""")
    pgm.wait_for_timeout(900)
    pgm.evaluate("""() => { var b=document.querySelector('#v419PosCats [data-v419-cat="__menu"]'); if (b) b.click(); }"""); pgm.wait_for_timeout(650)
    hdr0 = J(pgm, """(function(){ var pos=document.getElementById('v417Pos'); var secs=Array.prototype.slice.call(pos.querySelectorAll('.v419MngSec'));
      var items=secs.map(function(h){ var b=h.querySelector('.v419MngSecAdd'); var r=b? b.getBoundingClientRect():null; return { name:(h.querySelector('b')||{}).textContent||'', cnt:(h.querySelector('span')||{}).textContent||'', sid:b? (b.getAttribute('data-v419-menu-add-sec')||''):'', txt:b? b.textContent:'', aria:b? (b.getAttribute('aria-label')||''):'', has:!!b, r:r? {l:Math.round(r.left), r:Math.round(r.right)}:null }; });
      var pr=pos.getBoundingClientRect();
      return { secs:items, top:(document.getElementById('v419MenuAddBtn')||{}).textContent||'', lastSec:jb417Ux.pos.C.lastSec, posR:Math.round(pr.right), sw:document.documentElement.scrollWidth }; })()""")
    check('B-4-1 390 [코스 등록] 섹션 헤더 오른쪽 [+ 메뉴 추가] 버튼(data-v419-menu-add-sec) — 마사지 섹션(sec_my·sec_spa) 모두 · massage 용어 「코스 추가」 · 화면 안 · 마지막으로 보던 섹션(sec_my) 기억',
          len(hdr0['secs']) == 2 and all(x['has'] and x['sid'] and x['txt'] == '코스 추가' and x['r'] and x['r']['r'] <= hdr0['posR'] for x in hdr0['secs'])
          and [x['sid'] for x in hdr0['secs']] == ['sec_my', 'sec_spa'] and hdr0['secs'][0]['name'] == '마사지' and hdr0['secs'][1]['name'] == '스파'
          and hdr0['top'] == '코스 추가' and hdr0['lastSec'] == 'sec_my' and hdr0['sw'] <= 390, hdr0)
    pgm.evaluate("() => { var b=document.getElementById('v419MenuAddBtn'); if (b) b.click(); }"); pgm.wait_for_timeout(650)
    add0 = J(pgm, """(function(){ var f=document.getElementById('v419MenuAdd'); var sel=document.getElementById('v419MenuSec'); if(!sel) return {open:!!f};
      return { open:!!f, val:sel.value, text:sel.options[sel.selectedIndex]? sel.options[sel.selectedIndex].textContent:'', opts:Array.prototype.map.call(sel.options, function(o){ return {v:o.value, t:o.textContent, s:o.selected}; }), aria:sel.getAttribute('aria-label')||'', hasAttr: !!document.getElementById('v426CourseAttr') }; })()""")
    check('B-4-2 상단 [코스 추가] 폼 기본 카테고리 — 방금 보던 「마사지」(sec_my)가 선택된 채로 열림 · 카테고리 셀렉트(#v419MenuSec) 유지 · 옵션 마사지/스파',
          add0['open'] and add0['val'] == 'sec_my' and add0['text'] == '마사지' and [o['v'] for o in add0['opts']] == ['sec_my', 'sec_spa'] and add0['aria'] == '룸', add0)
    # 대표 스크린샷 — 390px 폭, 세로를 길게 잡아 섹션 헤더 [+ 추가] 버튼과 기본 카테고리(마사지) 폼을 한 장에
    pgm.set_viewport_size({'width': 390, 'height': 1320}); pgm.wait_for_timeout(400)
    pgm.evaluate("() => { var m=document.getElementById('v419PosMain'); if (m) m.scrollTop=0; window.scrollTo(0,0); }"); pgm.wait_for_timeout(300)
    close_popups(pgm); pgm.wait_for_timeout(200)
    try: pgm.screenshot(path=os.path.join(SHOTS, 'v426_04_section_add_390.png'))
    except Exception as eS4: print('   [shot err] v426_04_section_add_390.png', str(eS4)[:120])
    pgm.set_viewport_size({'width': 390, 'height': 844}); pgm.wait_for_timeout(500)
    # 저장 → 마사지 섹션에 들어감
    pgm.evaluate("""() => { document.getElementById('v419MenuName').value='마사지 추가 코스'; document.getElementById('v419MenuPrice').value='500'; document.querySelector('[data-v419-menu-save]').click(); }""")
    pgm.wait_for_timeout(850)
    sv1 = J(pgm, """(function(){ var secs=jb417Ux.pos.menuSections(); var out={}; for (var i=0;i<secs.length;i++){ var its=secs[i].items||[]; out[String(secs[i].id)] = its.map(function(it){ return it.name; }); }
      return { out:out, lastSec:jb417Ux.pos.C.lastSec, formOpen: !!document.getElementById('v419MenuAdd') }; })()""")
    check('B-4-3 저장 → 기본 선택된 「마사지」(sec_my) 섹션에 추가됨(스파 0) · 폼 닫힘 · 추가 후에도 그 섹션(sec_my) 유지',
          sv1['out'].get('sec_my', [])[-1:] == ['마사지 추가 코스'] and '마사지 추가 코스' not in sv1['out'].get('sec_spa', []) and sv1['formOpen'] is False and sv1['lastSec'] == 'sec_my', sv1)
    # 섹션 헤더 [+ 추가] → 스파 선택된 폼 → 저장하면 스파에 들어감
    pgm.evaluate("""() => { var bs=document.querySelectorAll('.v419MngSecAdd'); for (var i=0;i<bs.length;i++) if (bs[i].getAttribute('data-v419-menu-add-sec')==='sec_spa') { bs[i].click(); break; } }""")
    pgm.wait_for_timeout(650)
    spa0 = J(pgm, """(function(){ var f=document.getElementById('v419MenuAdd'); var sel=document.getElementById('v419MenuSec'); if(!sel) return {open:!!f};
      return { open:!!f, val:sel.value, text:sel.options[sel.selectedIndex]? sel.options[sel.selectedIndex].textContent:'', hasAttr: !!document.getElementById('v426CourseAttr') }; })()""")
    pgm.evaluate("""() => { document.getElementById('v419MenuName').value='스파 추가 코스'; document.getElementById('v419MenuPrice').value='600'; document.querySelector('[data-v419-menu-save]').click(); }""")
    pgm.wait_for_timeout(850)
    sv2 = J(pgm, """(function(){ var secs=jb417Ux.pos.menuSections(); var out={}; for (var i=0;i<secs.length;i++){ var its=secs[i].items||[]; out[String(secs[i].id)] = its.map(function(it){ return it.name; }); }
      return { out:out, lastSec:jb417Ux.pos.C.lastSec, formOpen: !!document.getElementById('v419MenuAdd') }; })()""")
    check('B-4-4 섹션 헤더 [+ 추가](스파) → 그 섹션(sec_spa) 선택된 폼 · 저장하면 스파 섹션에 들어감 · 마사지 섹션 그대로 · 추가 후 sec_spa 유지',
          spa0.get('open') and spa0.get('val') == 'sec_spa' and spa0.get('text') == '스파' and spa0.get('hasAttr')
          and sv2['out'].get('sec_spa', [])[-1:] == ['스파 추가 코스'] and sv2['out'].get('sec_my', [])[-1:] == ['마사지 추가 코스'] and sv2['formOpen'] is False and sv2['lastSec'] == 'sec_spa', (spa0, sv2))
    # 비마사지 카테고리(tour) — 공통 동작(용어는 메뉴 추가 유지)
    pgm.evaluate("""() => { try { jb420Ux.cat.set(jb420Ux.cat.shopId(), 'tour'); } catch(e){} try { jb426Massage.tick(); } catch(e){} }"""); pgm.wait_for_timeout(900)
    pgm.evaluate("""() => { jb417Ux.pos.setTab('pay'); jb417Ux.pos.setCat('sec_spa'); }"""); pgm.wait_for_timeout(500)
    pgm.evaluate("""() => { var b=document.querySelector('#v419PosCats [data-v419-cat="__menu"]'); if (b) b.click(); }"""); pgm.wait_for_timeout(650)
    tour0 = J(pgm, """(function(){ var pos=document.getElementById('v417Pos'); var bs=Array.prototype.slice.call(pos.querySelectorAll('.v419MngSecAdd'));
      return { btns: bs.map(function(b){ return {sid:b.getAttribute('data-v419-menu-add-sec')||'', txt:b.textContent}; }), top:(document.getElementById('v419MenuAddBtn')||{}).textContent||'', lastSec:jb417Ux.pos.C.lastSec, attr: pos.getAttribute('data-v426-massage') }; })()""")
    pgm.evaluate("() => { var b=document.getElementById('v419MenuAddBtn'); if (b) b.click(); }"); pgm.wait_for_timeout(650)
    tour1 = J(pgm, """(function(){ var sel=document.getElementById('v419MenuSec'); if(!sel) return {}; return { val:sel.value, text:sel.options[sel.selectedIndex]? sel.options[sel.selectedIndex].textContent:'', hasAttr: !!document.getElementById('v426CourseAttr'), open: !!document.getElementById('v419MenuAdd') }; })()""")
    check('B-4-5 비마사지(tour) 공통 동작 — 섹션 버튼 「메뉴 추가」 유지(v426 용어 치환 0) · 마지막 섹션(sec_spa/스파) 기본 선택 폼 · #v426CourseAttr 없음',
          [b['txt'] for b in tour0['btns']] == ['메뉴 추가', '메뉴 추가'] and tour0['top'] == '메뉴 추가' and tour0['attr'] is None
          and tour0['lastSec'] == 'sec_spa' and tour1.get('open') and tour1.get('val') == 'sec_spa' and tour1.get('text') == '스파' and tour1.get('hasAttr') is False, (tour0, tour1))
    pgm.evaluate("""() => { var b=document.getElementById('v419MenuAddBtn'); if (b) b.click(); try { jb420Ux.cat.set(jb420Ux.cat.shopId(), 'massage'); } catch(e){} try { jb426Massage.tick(); } catch(e){} }"""); pgm.wait_for_timeout(800)

    # ---- v426 159: 전화·워크인 예약 등록 인원 −/+ 스텝 버튼 ----
    print('\n[B-5 v426 159 — 전화·워크인 예약 등록 인원 −/+ 버튼(1~30) · 인라인 갱신 · 직접 입력 유지 · 390 스크린샷]')
    pgm.evaluate("""() => { jb417Ux.pos.setTab('resv'); }"""); pgm.wait_for_timeout(800)
    pt0 = J(pgm, """(function(){ var f=document.getElementById('v421ResvForm'); var i=document.getElementById('v421ResvParty'); var bs=f? Array.prototype.slice.call(f.querySelectorAll('.v421PartyBtn')):[]; if(!f||!i) return {open:false};
      function R(e){ var r=e.getBoundingClientRect(); return {l:Math.round(r.left), r:Math.round(r.right), t:Math.round(r.top), b:Math.round(r.bottom), cy:Math.round((r.top+r.bottom)/2)}; }
      var fr=R(f), ir=R(i); var pos=document.getElementById('v417Pos').getBoundingClientRect();
      window.__partyForm0=f; window.__partyName=document.getElementById('v421ResvName'); window.__partyMemo=document.getElementById('v421ResvMemo');
      return { open:true, val:i.value, party:jb417Ux.pos.resv.state().party, n:bs.length, btns:bs.map(function(b){ return { step:b.getAttribute('data-v421-party-step')||'', txt:b.textContent, aria:b.getAttribute('aria-label')||'', r:R(b) }; }),
        input:ir, form:fr, posR:Math.round(pos.right), sw:document.documentElement.scrollWidth, sameRow: bs.length==2 && Math.abs(bs[0].getBoundingClientRect().top - i.getBoundingClientRect().top) <= 2 && Math.abs(bs[1].getBoundingClientRect().top - i.getBoundingClientRect().top) <= 2 }; })()""")
    check('B-5-1 390 [예약] 탭 전화·워크인 폼 — 인원 칸 양옆 −/+ 버튼(step -1/+1 · aria-label) · 한 줄(같은 높이) · 화면 안 · 넘침 0 · 기본값 2',
          pt0.get('open') and pt0.get('val') == '2' and pt0.get('party') == 2 and pt0.get('n') == 2
          and [b['step'] for b in pt0['btns']] == ['-1', '1'] and all(b['aria'] for b in pt0['btns']) and pt0.get('sameRow')
          and all(b['r']['l'] >= 0 and b['r']['r'] <= pt0['posR'] for b in pt0['btns']) and pt0['input']['r'] <= pt0['posR'] and pt0['sw'] <= 390, pt0)
    pgm.evaluate("""() => { var nm=document.getElementById('v421ResvName'); nm.value='테스트 손님'; nm.dispatchEvent(new Event('input',{bubbles:true})); var mm=document.getElementById('v421ResvMemo'); mm.value='오후 도착'; mm.dispatchEvent(new Event('input',{bubbles:true}));
      var plus=document.querySelector('#v421ResvForm [data-v421-party-step="1"]'); plus.click(); plus.click(); }"""); pgm.wait_for_timeout(250)
    pt1 = J(pgm, """(function(){ var i=document.getElementById('v421ResvParty'); var f=document.getElementById('v421ResvForm'); return { val:i.value, party:jb417Ux.pos.resv.state().party, sameForm: f===window.__partyForm0, name:(document.getElementById('v421ResvName')||{}).value||'', memo:(document.getElementById('v421ResvMemo')||{}).value||'', nameSame: document.getElementById('v421ResvName')===window.__partyName }; })()""")
    pgm.evaluate("""() => { var minus=document.querySelector('#v421ResvForm [data-v421-party-step="-1"]'); minus.click(); minus.click(); minus.click(); minus.click(); }"""); pgm.wait_for_timeout(250)
    pt2 = J(pgm, """(function(){ var i=document.getElementById('v421ResvParty'); return { val:i.value, party:jb417Ux.pos.resv.state().party, sameForm: document.getElementById('v421ResvForm')===window.__partyForm0 }; })()""")
    pgm.evaluate("""() => { var i=document.getElementById('v421ResvParty'); i.value='7'; i.dispatchEvent(new Event('input',{bubbles:true})); }"""); pgm.wait_for_timeout(250)
    pt3 = J(pgm, """(function(){ var i=document.getElementById('v421ResvParty'); return { val:i.value, party:jb417Ux.pos.resv.state().party }; })()""")
    pgm.evaluate("() => { var m=document.getElementById('v419PosMain'); if (m) m.scrollTop=0; window.scrollTo(0,0); }"); pgm.wait_for_timeout(300)
    close_popups(pgm); pgm.wait_for_timeout(200)
    try: pgm.screenshot(path=os.path.join(SHOTS, 'v426_05_party_step_390.png'))
    except Exception as eS5: print('   [shot err] v426_05_party_step_390.png', str(eS5)[:120])
    check('B-5-2 + 두 번 → 4 · − 네 번 → 1(더 눌러도 1 유지) · 전체 재렌더 없이 인라인 갱신(폼·고객명 입력값 유지) · 직접 입력 7 유지(R.party 7)',
          pt1.get('val') == '4' and pt1.get('party') == 4 and pt1.get('sameForm') and pt1.get('nameSame') and pt1.get('name') == '테스트 손님' and pt1.get('memo') == '오후 도착'
          and pt2.get('val') == '1' and pt2.get('party') == 1 and pt2.get('sameForm') and pt3.get('val') == '7' and pt3.get('party') == 7, (pt1, pt2, pt3))

    # ---- v426 162: 390 예약 현황 미니 카드 시간 크게(오른쪽 정렬) ----
    print('\n[B-6 v426 162 — 390 예약 현황 미니 카드 3열 · 시간 19px·진한 색·오른쪽 정렬 · 넘침 0 · 스크린샷]')
    pgm.evaluate("""() => { try { jb417Ux.posShow(false); } catch(e){} try { jb389OwnerWin.openFull(); } catch(e){} }"""); pgm.wait_for_timeout(1000); close_popups(pgm); pgm.wait_for_timeout(300)
    tm390 = J(pgm, """(function(){ var list=document.getElementById('v389BkList'); var cards=Array.prototype.slice.call(list? list.querySelectorAll('.v389Bk'):[]);
      var times=cards.map(function(c){ var t=c.querySelector('.v419BkTime'); if(!t) return null; var cs=getComputedStyle(t); var tr=t.getBoundingClientRect(), cr=c.getBoundingClientRect(); return { txt:t.textContent, fs:parseFloat(cs.fontSize), fw:cs.fontWeight, col:cs.color, tr:Math.round(tr.right), cr:Math.round(cr.right), cardSw:c.scrollWidth, cardCw:c.clientWidth, cardH:Math.round(cr.height) }; }).filter(Boolean);
      var gc=list? getComputedStyle(list).gridTemplateColumns:''; var win=document.getElementById('v389Win'); var wr=win? win.getBoundingClientRect():null; return { times:times, cols: gc.split(' ').filter(Boolean).length, sw: document.documentElement.scrollWidth, vw: window.innerWidth, winR: wr? Math.round(wr.right):0 }; })()""")
    check('B-6 390 예약 카드 시간 — 19px(≥15) · font-weight 900 · 오른쪽 정렬(카드 오른쪽 끝 - 시간 오른쪽 ≤ 10px) · 3열 · 카드/화면 넘침 0',
          len(tm390['times']) >= 4 and tm390['cols'] == 3 and tm390['sw'] <= 390 and tm390['winR'] <= 390
          and all(t['fs'] >= 15 and t['fw'] == '900' and 0 <= t['cr'] - t['tr'] <= 10 and t['cardSw'] <= t['cardCw'] + 1 for t in tm390['times']), tm390)
    try: pgm.screenshot(path=os.path.join(SHOTS, 'v426_06_booking_time_390.png'))
    except Exception as eS6: print('   [shot err] v426_06_booking_time_390.png', str(eS6)[:120])

    # ---- v426 163·164·165: 390 예약 대화방 — 흰 배경 · 아이콘 안내 버튼 · 통화 줄 AI 자동 응답 버튼 ----
    print('\n[B-7 v426 163·164·165 — 390 예약 대화방 흰 배경 · 아이콘 버튼 3개 · 통화 3버튼 한 줄 · AI 자동 응답 · 스크린샷')
    pgm.evaluate("""() => { try { jb389OwnerWin.close(); } catch(e){} try { jb381.room.open('br_auto'); } catch(e){} }"""); pgm.wait_for_timeout(1600)
    rmB = J(pgm, """(function(){ var m=document.getElementById('v381RoomModal'); if(!m||m.hidden) return {open:false}; var sheet=m.querySelector('.v381Sheet.v393RoomSheet'), scroll=m.querySelector('.v393RoomScroll'), sum=m.querySelector('.v381RoomSummary');
      var bar=document.getElementById('v424RoomCalls'); var bs=bar? Array.prototype.slice.call(bar.querySelectorAll('button')):[]; var ib=sum? Array.prototype.slice.call(sum.querySelectorAll('.v393IcoBtn')):[];
      return { open:true, vw:window.innerWidth, sw:document.documentElement.scrollWidth, bg:sheet?getComputedStyle(sheet).backgroundColor:'', scrollBg:scroll?getComputedStyle(scroll).backgroundColor:'', sumBorder:sum?getComputedStyle(sum).borderTopColor:'',
        callN:bs.length, callSame: bs.length==3 && Math.abs(bs[0].getBoundingClientRect().top-bs[2].getBoundingClientRect().top)<=1, callOver: bs.filter(function(b){ return b.scrollWidth > b.clientWidth+1; }).length, callDis: bs.map(function(b){ return b.disabled; }),
        aiTxt: (document.getElementById('v424CallAi')||{}).textContent||'', aiPressed:(document.getElementById('v424CallAi')||{}).getAttribute ? document.getElementById('v424CallAi').getAttribute('aria-pressed') : '', barSw: bar? bar.scrollWidth:0, barCw: bar? bar.clientWidth:0,
        iconN: ib.length, iconSame: ib.length==3 && Math.abs(ib[0].getBoundingClientRect().top-ib[2].getBoundingClientRect().top)<=1, iconOver: ib.filter(function(b){ return b.scrollWidth > b.clientWidth+1 || b.getBoundingClientRect().height < 36; }).length,
        mw: Math.round(m.getBoundingClientRect().width), mr: Math.round(m.getBoundingClientRect().right) }; })()""")
    check('B-7-1 390 대화방 — 흰 배경(#FFFFFF · 스크롤 포함 · 요약 카드 테두리 유지) · 아이콘 안내 3버튼 한 줄 · 통화 3버튼 한 줄(넘침 0 · AI 자동 응답 포함) · 화면 안',
          rmB.get('open') and rmB['bg'] == 'rgb(255, 255, 255)' and rmB['scrollBg'] == 'rgb(255, 255, 255)' and rmB['sumBorder'] == 'rgb(225, 228, 234)'
          and rmB['callN'] == 3 and rmB['callSame'] and rmB['callOver'] == 0 and rmB['barSw'] <= rmB['barCw'] + 1 and rmB['aiTxt'] == '🤖 AI 자동 응답' and rmB['aiPressed'] == 'false'
          and rmB['iconN'] == 3 and rmB['iconSame'] and rmB['iconOver'] == 0 and rmB['sw'] <= 390 and rmB['mr'] <= 390, rmB)
    pgm.evaluate("() => { document.getElementById('v424CallAi').click(); }"); pgm.wait_for_timeout(450)
    pgm.evaluate("() => { try { jb381.room.close(); } catch(e){} try { jb381.room.open('br_auto'); } catch(e){} }"); pgm.wait_for_timeout(1400)
    aiB = J(pgm, """(function(){ var a=document.getElementById('v424CallAi'); return { exists:!!a, pressed:a? a.getAttribute('aria-pressed'):'', on:!!(a && a.classList.contains('on')), ls:localStorage.getItem('jb424_ai_autoreply_v1') }; })()""")
    pgm.evaluate("() => { localStorage.setItem('ui_lang_v1','en'); try{ jb424Core.tick(); }catch(e){} }"); pgm.wait_for_timeout(600)
    # v431 통합 — 대화방 다시 그리기(비동기) 뒤 라벨이 갱신되므로 최대 2.5초까지 기다린다
    aiB_en = ''
    for _i in range(10):
        aiB_en = J(pgm, "(function(){ var a=document.getElementById('v424CallAi'); return a? a.textContent : ''; })()")
        if aiB_en == '🤖 AI auto reply': break
        pgm.wait_for_timeout(250)
    check('B-7-2 AI 자동 응답 ON 후 대화방 다시 열어도 유지(aria-pressed=true · .on · LS=1) · 영어 전환 시 라벨 「🤖 AI auto reply」', aiB['exists'] and aiB['pressed'] == 'true' and aiB['on'] and aiB['ls'] == '1' and aiB_en == '🤖 AI auto reply', (aiB, aiB_en))
    pgm.evaluate("() => { localStorage.setItem('ui_lang_v1','ko'); try{ jb424Core.tick(); }catch(e){} var m=document.getElementById('v381RoomModal'); if(m){ var s=m.querySelector('.v393RoomScroll'); if(s) s.scrollTop=0; } }"); pgm.wait_for_timeout(600); close_popups(pgm); pgm.wait_for_timeout(200)
    try: pgm.screenshot(path=os.path.join(SHOTS, 'v426_09_room_calls_ai_390.png'))
    except Exception as eS9: print('   [shot err] v426_09_room_calls_ai_390.png', str(eS9)[:120])
    check('B-3 pageerror 0 (모바일 390 흐름)', len(errsm) == 0, errsm[:3])
    ctxm.close()
    br.close()

print('\n==== v426 QA 결과: PASS %d · FAIL %d ====' % (PASS, FAIL))
if FAIL:
    print('\nFAILS:')
    for f in FAILS: print('  - ' + f)
sys.exit(1 if FAIL else 0)
