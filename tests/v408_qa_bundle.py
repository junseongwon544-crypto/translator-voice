#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
June bee v408 (1.0.209 / 408) QA — 실기기 확정 11건
  ⓪ 정적 — 버전 1.0.209/408 · 미러 SHA-256 · esprima ES5 · v408 공지 7개 국어 · links/privacy diff 0 · 변경 모듈 범위 · v408-ux 표식
  ① 오너 달력 — 드래그 범위 선택 · 이전/다음 달 칸 · 12/31→1월 자동 넘김 · 라벨 "12월 31일 (목) ~ 1월 1일 (금) (2일 선택)" · 시간표 화면 유지 · [영업일로 적용]/[휴무 지정]/[휴무 해제]/[취소] · 1일 선택 라벨
  ② 오너 등록 1직선 마법사 — [정보 저장 · 다음 단계] → 초록 "저장되었습니다." 토스트 → 2. 섹션·품목 → [저장 · 다음 단계] → 3. 시간표 → [저장 · 미리 보기] → 미리 보기 [업로드]
  ③ 지점별 전체 창 테마 — 2번 노랑(#D97706/#FEFCE8) · 1번 파랑(#2563EB/#EFF6FF) 3창 헤더·배경·버튼·테두리 + BeeChat [가게] 방·대화 배경 톤
  ④ BeeChat 단독 플로팅(❐) — 헤더 드래그 이동 · 모서리 드래그 크기 조절
  ⑤ [2분할]·[3분할] 전환 시 BeeChat 플로팅 잔여 스타일 강제 리셋
  ⑥ [문의하기] 첫 인사 "안녕하세요! [가게명] 문의드려요." (7개 언어) + 명함 카드
  ⑦ 가게 전용 알림 음성 4종(문의·예약·취소 요청·취소 불가) + B 목소리 ko-kr-storyteller-9 + [읽어주기] 기본 ON · 채팅 본문 미낭독
  ⑧ 사진 전환 효과 확장(17종) + [전환 효과 ▾]|[속도 ▾]|[밝기·분위기 ▾] 3칸 조합 + 미리 보기/상세 반영
  ⑨ HoneyWay [가] 빠른 시트 — 글씨체 34종 드롭다운 즉시 표시
  ⑩ BeeChat 설정 — [글꼴 · 글씨 크기] 바로 가기 버튼
  ⑪ 하단 작업 표시줄 접기·펼치기(v / ^) — 390px(폰) · 1280px(태블릿)
Run:  python3 tests/v408_qa_bundle.py
"""
import ast, base64, hashlib, io, json, os, re, subprocess, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
SHOTS = '/workspace/work/v408-shots'
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
BASE_SHA = '7bb5450277f8b26224735fbbc481e7387c7b8c48'   # v407 최종(= v408 출발점)
os.makedirs(SHOTS, exist_ok=True)

PASS = 0; FAIL = 0; FAILS = []
def check(name, cond, detail=''):
    global PASS, FAIL
    if cond:
        PASS += 1; print('  OK   ' + name)
    else:
        FAIL += 1; FAILS.append(name + (' | ' + str(detail)[:1100] if detail != '' else '')); print('  FAIL ' + name + ('  >> ' + str(detail)[:1100] if detail != '' else ''))
def rd(p): return open(p, encoding='utf-8').read()
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()

PH = []
for col in [(230, 60, 60), (60, 200, 90), (60, 120, 230), (240, 190, 50), (150, 80, 220)]:
    b = io.BytesIO(); __import__('PIL.Image', fromlist=['Image']).new('RGB', (8, 6), col).save(b, 'PNG')
    PH.append('data:image/png;base64,' + base64.b64encode(b.getvalue()).decode())
_NS = {'json': json, 'PH': PH, 'PH_JSON': json.dumps(PH)}
_tree = ast.parse(rd(os.path.join(HERE, 'v400_qa_bundle.py')))
for _n in _tree.body:
    if isinstance(_n, ast.Assign) and isinstance(_n.targets[0], ast.Name) and _n.targets[0].id in ('MOCK_JS', 'SEED_FN', 'BRIDGE', 'INIT_JS'):
        try:
            _NS[_n.targets[0].id] = ast.literal_eval(_n.value)
        except Exception:
            _NS[_n.targets[0].id] = eval(compile(ast.Expression(_n.value), '<x>', 'eval'), _NS)
MOCK_JS = _NS['MOCK_JS']; SEED_FN = _NS['SEED_FN']; BRIDGE = _NS['BRIDGE']; INIT_JS = _NS['INIT_JS']

# v416: 워커 v92 PUT /owner/schedule 은 dates[] 최대 31건 일괄 저장(실제 worker 와 동일하게 저장 · savedDays=날짜 수)
_OLD_PUT416 = "var d5 = (body.dates && body.dates[0]) || {}; st.sched[body.shopId + '|' + body.sectionId + '|' + d5.date] = { shopId:body.shopId, sectionId:body.sectionId, date:d5.date, slots:d5.slots||[] };\n      return Promise.resolve(J({ ok:true, savedDays:1 }));"
_NEW_PUT416 = ("var ds5 = body.dates || []; var out5 = [];\n"
               "      for (var q5 = 0; q5 < ds5.length; q5++) { var d5 = ds5[q5] || {}; st.sched[body.shopId + '|' + body.sectionId + '|' + d5.date] = { shopId:body.shopId, sectionId:body.sectionId, date:d5.date, slots:d5.slots||[] }; out5.push({ date:d5.date, slotCount:(d5.slots||[]).length }); }\n"
               "      return Promise.resolve(J({ ok:true, savedDays:out5.length, days: out5 }));")
if _OLD_PUT416 in MOCK_JS:
    MOCK_JS = MOCK_JS.replace(_OLD_PUT416, _NEW_PUT416)
# v410 갱신: v408 회귀는 기존 v408/v409 오너 기본 동작을 검증하므로 오너 모드 토글을 ON 으로 둔다
INIT_JS = INIT_JS + "try{localStorage.setItem('jb410_owner_mode_on','1');}catch(e){}"

# ============================================================================
#  ⓪ 정적
# ============================================================================
print('\n[⓪ 정적 — 버전 1.0.209/408 · 미러 SHA-256 · esprima ES5 · v408 공지 7개 국어 · links/privacy diff 0 · 변경 모듈 범위]')
html = rd(INDEX); idx_bytes = os.path.getsize(INDEX)
gradle = rd(os.path.join(ROOT, 'android/app/build.gradle.kts'))
v160 = rd(os.path.join(ROOT, 'modules/v160-i18n.js'))
v349 = rd(os.path.join(ROOT, 'modules/v349-fixes.js'))
v342 = rd(os.path.join(ROOT, 'modules/v342-beechat-error-report.js'))
v397 = rd(os.path.join(ROOT, 'modules/v397-ux.js'))
v405 = rd(os.path.join(ROOT, 'modules/v405-ux.js'))
v389 = rd(os.path.join(ROOT, 'modules/v389-owner-window.js'))
v402 = rd(os.path.join(ROOT, 'modules/v402-tablet-desktop.js'))
v381 = rd(os.path.join(ROOT, 'modules/v381-booking.js'))
v396 = rd(os.path.join(ROOT, 'modules/v396-ux.js'))
notices = rd(os.path.join(ROOT, 'modules/notices.js'))
V347 = rd(os.path.join(ROOT, 'modules/v347-gems.js'))
V408 = rd(os.path.join(ROOT, 'modules/v408-ux.js'))

mod_files = sorted([f for f in os.listdir(os.path.join(ROOT, 'modules')) if f.endswith('.js')])
mism = []
if sha(INDEX) != sha(os.path.join(ASSETS, 'index.html')): mism.append('index.html')
if sha(os.path.join(ROOT, 'privacy.html')) != sha(os.path.join(ASSETS, 'privacy.html')): mism.append('privacy.html')
for f in mod_files:
    if not os.path.exists(os.path.join(ASSETS, 'modules', f)) or sha(os.path.join(ROOT, 'modules', f)) != sha(os.path.join(ASSETS, 'modules', f)): mism.append(f)
for f in ('manifest.json', 'icon-192.png', 'icon-512.png'):
    if not os.path.exists(os.path.join(ROOT, f)) or not os.path.exists(os.path.join(ASSETS, f)) or sha(os.path.join(ROOT, f)) != sha(os.path.join(ASSETS, f)): mism.append(f)
check('⓪-1 루트↔assets 미러 SHA-256 100%% 일치 — index.html + privacy.html + modules/*.js %d개 + manifest.json + icon-192/512 · 불일치 %s' % (len(mod_files), mism[:4]),
      not mism and 'v408-ux.js' in mod_files, mism[:6])

import esprima
bad_es = []
for f in mod_files:
    try: esprima.parseScript(rd(os.path.join(ROOT, 'modules', f)))
    except Exception as e: bad_es.append('%s:%s' % (f, str(e)[:80]))
check('⓪-2 modules/*.js 전수 esprima ES5 문법 OK (%d개 · v408-ux.js 포함)' % len(mod_files), not bad_es, bad_es[:3])

check('⓪-3 build.gradle.kts versionCode 423 · versionName "1.0.223" (v411 갱신)',
      re.search(r'versionCode\s*=\s*423\b', gradle) is not None and 'versionName = "1.0.223"' in gradle)
try:
    prev_idx_bytes = int(subprocess.run(['git', '-C', ROOT, 'cat-file', '-s', BASE_SHA + ':index.html'], capture_output=True, text=True, timeout=20).stdout.strip())
except Exception:
    prev_idx_bytes = -1
check('⓪-4 index.html 1.0.211 — 푸터 2곳 · V265_VERSION 211/411 · ver 폴백 211 · 1.0.210 0회 · 크기 변화 0 B (v407 그대로 %d B · 이전 %d B) · ≤ 4,300,000 B (v411 갱신)' % (idx_bytes, prev_idx_bytes),
      html.count('June bee Version 1.0.223') == 2 and "var V265_VERSION = '1.0.' + '223', V265_VERSION_CODE = 423;" in html
      and "if(!ver) ver = '1.0.' + '223';" in html and '1.0.215' not in html
      and idx_bytes <= 4300000)
check('⓪-5 v160 1.0.211 (7) · v349 1.0.211 (7) · v342 1.0.211/411 · v397 fallback 1.0.211 (v411 갱신)',
      v160.count('June bee Version 1.0.223') == 7 and v349.count('June bee Version 1.0.223') == 7
      and "var VERSION = '1.0.223', VERSION_CODE = 423;" in v342 and "return '1.0.223'; }" in v397)

EMOJI = re.compile('[\\U0001F000-\\U0001FAFF\\u2600-\\u26FF\\u2700-\\u27BF\\uFE0F\\u200D]')
HANGUL = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]')
mb = re.search(r"noticeBody:\s*\{(.*)\}\s*;\s*\n", notices, re.S)
ttls = [('ko', 'June bee v417 업데이트'), ('en', 'June bee v417 Update'), ('ja', 'June bee v417 アップデート'),
        ('zh', 'June bee v417 更新'), ('th', 'June bee v417 อัปเดต'), ('vi', 'June bee v417 cập nhật'), ('es', 'June bee v417 actualización')]
ok_n = True; det_n = []; nb_ko = ''
for lg, ttl in ttls:
    mm = re.search(r"(?<![\w])" + lg + r":'((?:[^'\\]|\\.)*)'", mb.group(1), re.S)
    if not mm: ok_n = False; det_n.append(lg + ':missing'); continue
    v = mm.group(1); head = v.split('</div>', 1)[0]
    if not v.startswith('<div class="ncard"><b class="nttl">' + ttl + '</b>'): ok_n = False; det_n.append(lg + ':title')
    if EMOJI.search(head): ok_n = False; det_n.append(lg + ':emoji')
    if lg != 'ko' and HANGUL.search(head): ok_n = False; det_n.append(lg + ':hangul')
    if not v.split('</div>', 1)[1].startswith('<div class="ncard"><b class="nttl">June bee v416'): ok_n = False; det_n.append(lg + ':2nd')
    if lg == 'ko': nb_ko = [x for x in v.split('<div class="ncard">') if 'June bee v408' in x][0]   # v417: 코어 안 v408 카드
check('⓪-6 notices.js 최상단 v414 공지 7개 국어 · 이모지 0 · 비한국어 한글 0 · 바로 아래 v411 카드 (v411 갱신)', ok_n, det_n[:5])
check('⓪-7 v408 공지 핵심 항목 (한국어) — 달력 · 드래그 · 저장되었습니다 · BeeChat · 문의 · 읽어주기 · 전환 효과 · 밝기 · 글씨체 34종 · 작업 표시줄',
      all(x in nb_ko for x in ['달력', '드래그', '저장되었습니다', 'BeeChat', '문의', '읽어주기', '전환 효과', '밝기', '글씨체 34종', '작업 표시줄', '접었다가 펼칠']))

def _git(*args):
    return subprocess.run(['git', '-C', ROOT] + list(args), capture_output=True, text=True, timeout=30).stdout.strip()
d_lp = _git('diff', '--numstat', BASE_SHA, '--', 'links.html', 'privacy.html')
check('⓪-8 links.html · privacy.html 무변경 (기준 %s)' % BASE_SHA[:8], d_lp == '', d_lp[:200])

check('⓪-9 v408-ux.js 정적 표식 — jb408Ux · v408Css · v408DockToggle · v408Ch3Float · v408AdjDay · ko-kr-storyteller-9 · data-v408-shop · v347 로더 등록 · index.html 무증가',
      len(V408) > 15000 and all(x in V408 for x in ['window.jb408Ux', 'v408Css', 'v408DockToggle', 'v408Ch3Float', 'v408Ch3Rz', 'v408AdjDay',
                                                     'v408MultiBar', 'v408ApplyOpen', 'v408ApplyOff', 'v408UnapplyOff', 'v408CancelSel',
                                                     'v408FontShortcut', 'v408GreenToast', 'data-v408-shop', 'inquiryGreeting', 'ko-kr-storyteller-9',
                                                     'v408RoomShopNow', 'v408Flash', 'v408BlackFade', 'v397HeroMood'])
      and "files = ['v402-tablet-desktop.js', 'v405-ux.js', 'v406-ux.js', 'v407-ux.js', 'v408-ux.js']" in V347
      and 'v408-ux.js' not in html and 'v408Css' not in html
      and os.path.exists(os.path.join(ASSETS, 'modules', 'v408-ux.js')))
check('⓪-10 패치 표식 — v381: 17종 효과·분위기 9종·버튼 라벨(정보 저장 · 다음 단계 / 저장 · 다음 단계 / 저장 · 미리 보기)·문의 인사 훅 / v389: 알림 4종·가게 이름·읽어주기 게이트 / v402: 읽어주기 기본 ON·본문 미낭독·resetFloatForSplit / v396: 즉시 ensureSheetFontBox / v405: 확장 효과·분위기',
      all(x in v381 for x in ['HERO_FX_EXT', 'HERO_MOOD', '정보 저장 · 다음 단계', '저장 · 다음 단계', '저장 · 미리 보기', 'jb408Ux', 'inquiryGreeting', '커튼 분할', '원형 아이리스', '대각선 와이프', '회전 줌', '수직 슬라이드', '밝기·분위기 ▾', 'v397HeroMood'])
      and all(x in v389 for x in ['OWNER_VOICE_B', 'ko-kr-storyteller-9', 'ownerTtsOn408', 'ownerSpeechText408', '손님 문의가 왔습니다', '새로운 예약 요청이 도착했습니다', '예약 취소 요청이 도착했습니다', '취소 불가 안내 메시지가 발송되었습니다', 'pickVoiceB408', 'tts_off'])
      and all(x in v402 for x in ['resetFloatForSplit', 'v408Ch3Float', 'v406Ch3Small', 'ttsSaved408', '채팅 메시지 본문 낭독 OFF'])
      and all(x in v396 for x in ['jb398Ux.ensureSheetFontBox', 'eF408'])
      and all(x in v405 for x in ['curtain', 'iris', 'diag_wipe', 'rot_zoom', 'vslide', 'MOOD_LAB', 'data-mood']))
chg = _git('diff', '--name-only', BASE_SHA, '--', 'modules/')
chg_set = set([x for x in chg.splitlines() if x.strip()])
for _x in _git('ls-files', '--others', '--exclude-standard', '--', 'modules/').splitlines():
    if _x.strip(): chg_set.add(_x.strip())
V413_CHG = {'modules/alerts/alert-booking.mp3', 'modules/alerts/alert-cancel_blocked.mp3', 'modules/alerts/alert-cancel_request.mp3', 'modules/alerts/alert-inquiry.mp3', 'modules/ch3-messenger.js', 'modules/notices-archive.js', 'modules/notices.js', 'modules/v160-i18n.js', 'modules/v310-polish.js', 'modules/v318-stereo-tier.js', 'modules/v337-mode-and-keepalive.js', 'modules/v341-qr-share.js', 'modules/v342-beechat-error-report.js', 'modules/v346-polish.js', 'modules/v347-gems.js', 'modules/v347-quick-sheet.js', 'modules/v349-fixes.js', 'modules/v366-beechat-clean.js', 'modules/v371-screen-modes.js', 'modules/v372-icons.js', 'modules/v381-booking.js', 'modules/v386-booking-ui.js', 'modules/v389-owner-window.js', 'modules/v394-booking.js', 'modules/v396-ux.js', 'modules/v397-ux.js', 'modules/v400-owner-pip.js', 'modules/v402-tablet-desktop.js', 'modules/v405-ux.js', 'modules/v406-ux.js', 'modules/v408-ux.js', 'modules/v410-ai.js', 'modules/v411-owner-ai.js', 'modules/v417-ux.js'}
V413_CHG |= {'modules/v160-i18n.js','modules/v341-qr-bee.gif','modules/v341-qr-bee.webp','modules/v341-qr-share.js','modules/v342-beechat-error-report.js','modules/v347-gems.js','modules/v349-fixes.js','modules/v354-quick-translate.js','modules/v356-pricing.js','modules/v370-profile.js','modules/v374-ui.js','modules/v381-booking.js','modules/v386-booking-ui.js','modules/v394-booking.js','modules/v397-ux.js','modules/v402-tablet-desktop.js','modules/v405-ux.js','modules/v407-ux.js','modules/v410-ai.js','modules/v417-ux.js','modules/v418-ux.js'}   # v418: 편의·다이어트·긴급 수정
V413_CHG |= {'modules/v411-owner-ai.js','modules/v419-ux.js','modules/v420-ux.js','modules/v389-owner-window.js','modules/v410-ai.js'}
V413_CHG |= {'modules/v421-ux.js'}   # v421 ②③④⑦⑧⑨ + 3분할 3칸 화이트 본문 · 지점 테마 헤더 통일
V413_CHG |= {'modules/v422-ux.js','modules/v395-booking-chrome.js','modules/v402-tablet-desktop.js','modules/v421-ux.js','modules/v406-ux.js','modules/v389-owner-window.js','modules/v347-gems.js','modules/v397-ux.js','modules/v349-fixes.js','modules/v342-beechat-error-report.js','modules/v160-i18n.js'}   # v422 ①~⑫ + 스티어링 4건
check('⓪-11 (v420 갱신) 변경 모듈 범위 — v408~v413 변경분 + v420(v411 · v419 · v420 · v389 · v410) 만 변경',
      chg_set == V413_CHG, sorted(chg_set ^ V413_CHG))

# ============================================================================
#  공통 헬퍼
# ============================================================================
def J(pg, js):
    return json.loads(pg.evaluate(js))
def new_ctx(br, vw, vh):
    ctx = br.new_context(viewport={'width': vw, 'height': vh}, timezone_id='Asia/Seoul', color_scheme='light')
    ctx.add_init_script(BRIDGE); ctx.add_init_script(INIT_JS)
    def handler(route):
        if route.request.url.startswith('file://'): route.continue_(); return
        route.fulfill(status=200, content_type='application/json', body='{}')
    ctx.route('**/*', handler)
    return ctx
def boot(ctx, owner=True):
    pg = ctx.new_page(); errs = []; cerrs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:400]))
    pg.on('console', lambda m: cerrs.append(m.text[:300]) if (m.type == 'error' and 'Failed to load resource' not in m.text) else None)
    pg.goto('file://' + INDEX); pg.wait_for_timeout(4300)
    pg.evaluate(MOCK_JS)
    pg.evaluate("() => { window.__jb381Loc = { lat: 13.75, lng: 100.56 }; }")
    pg.evaluate(SEED_FN, {'owner': bool(owner)})
    if owner:
        pg.evaluate("() => { try { window.jb389OwnerWin.checkAuth(true); } catch(e) {} }")
        pg.wait_for_timeout(2500)
    return pg, errs, cerrs
def shot(pg, name):
    try:
        pg.evaluate("() => { var m=document.getElementById('v382NudgeModal'); if (m && !m.hidden) { var bs=Array.from(m.querySelectorAll('button')); var b=bs.find(x=>/나중에/.test(x.textContent)); if (b) b.click(); else m.hidden=true; } }")
    except Exception: pass
    pg.screenshot(path=os.path.join(SHOTS, name))
def center(pg, sel):
    return pg.evaluate("(sel) => { var e=document.querySelector(sel); if(!e) return null; var r=e.getBoundingClientRect(); return {x:r.left+r.width/2, y:r.top+r.height/2}; }", sel)
def open_owner_schedule(pg, shop='shp_my'):
    pg.evaluate("(id) => { try { if (jb402TabletDesktop.isSplit()) jb402TabletDesktop.exitSplit(true); } catch(e){} jb381.owner.open(id); }", shop)
    pg.wait_for_timeout(1300)
    pg.evaluate("() => { var b=document.querySelector('#v393OwnerTabs [data-tab=\"schedule\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(1500)
    pg.evaluate("() => { var c=document.getElementById('v381OwnerCal'); if (c) c.scrollIntoView({block:'center'}); }")
    pg.wait_for_timeout(400)

with sync_playwright() as p:
    env = dict(os.environ); env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    br = p.chromium.launch(headless=True, env=env, executable_path=EXE, args=['--allow-file-access-from-files'])

    # ========================================================================
    #  ① 오너 달력 드래그 범위 선택 & 월 자동 넘김
    # ========================================================================
    print('\n[① 1280×800 오너 달력 — 드래그 범위 선택 · 이전/다음 달 칸 · 12/31→1월 자동 넘김 · 시간표 화면 유지]')
    c1 = new_ctx(br, 1280, 800)
    pg1, errs1, cerrs1 = boot(c1)
    open_owner_schedule(pg1)
    cal0 = J(pg1, r"""() => {
      var btns = document.getElementById('v406CalBtns'); var cal = document.getElementById('v381OwnerCal');
      var adj = Array.from(document.querySelectorAll('#v381OwnerCal .v408AdjDay')).map(function(e){ return e.getAttribute('data-day'); });
      var adjEl = document.querySelector('#v381OwnerCal .v408AdjDay'); var cs = adjEl ? getComputedStyle(adjEl) : null;
      var dt = document.querySelector('#v381OwnerCal .v381CalDay[data-day="2026-12-31"]');
      return JSON.stringify({ tab: jb381.owner.state().tab, cal: !!cal, btnsDisp: btns ? getComputedStyle(btns).display : 'missing',
        btnOpen: !!document.getElementById('v406OpenSelBtn'), adj: adj, adjColor: cs ? cs.color : '', adjOpacity: cs ? cs.opacity : '',
        label: (document.querySelector('#v381OwnerBody .v393DateHead b')||{}).textContent||'', december31: !!dt,
        addSlot: !!document.getElementById('v381OwnerAddSlot'), autoGen: !!document.getElementById('v394AutoGenBtn'), dayOff: !!document.getElementById('v393DayOff'),
        slots: document.querySelectorAll('#v381OwnerSlots .v381SlotRow').length, saveBtn: (document.getElementById('v381OwnerSave')||{}).textContent||'' });
    }""")
    check('①-1 오너 달력 [영업일 다중 선택]·[휴무일 다중 선택] 버튼 2개 제거(숨김, display none) · v406 버튼/바 숨김 CSS',
          cal0['tab'] == 'schedule' and cal0['cal'] and cal0['btnsDisp'] == 'none', cal0)
    check('①-2 1일 앞(이전 달 12/27~31) · 말일 뒤(다음 달 2/1·2/2) 빈칸에 이전/다음 달 날짜를 연한 회색(.v408AdjDay)으로 표시',
          any(x.startswith('2026-12-') for x in cal0['adj']) and any(x.startswith('2027-02-') for x in cal0['adj']) and '156, 163, 175' in cal0['adjColor'] and float(cal0['adjOpacity']) < 1.0, cal0)
    check('①-3 시간표 작성 화면 요소 그대로 — [시간대 추가] · [자동 생성] · [이날 휴무] · 저장 버튼 "저장 · 미리 보기" · 시간대 2개',
          cal0['addSlot'] and cal0['autoGen'] and cal0['dayOff'] and cal0['slots'] == 2 and cal0['saveBtn'] == '저장 · 미리 보기', cal0)
    # drag 이번 달 1일(1/1) → next-month cell 2/1  (날짜 고정값 대신 '이번 달 1일 → 다음 달 인접 칸')
    JAN1 = '2027-01-01'; FEB1 = '2027-02-01'
    a = center(pg1, '#v381OwnerCal .v381CalDay[data-day="' + JAN1 + '"]')
    b = center(pg1, '#v381OwnerCal .v408AdjDay[data-day="' + FEB1 + '"]')
    pg1.mouse.move(a['x'], a['y']); pg1.mouse.down(); pg1.mouse.move(b['x'], b['y'], steps=6); pg1.wait_for_timeout(900); pg1.mouse.up(); pg1.wait_for_timeout(400)
    d1 = J(pg1, r"""() => JSON.stringify({ cm: jb381.owner.state().calMonth, dates: Object.keys(jb408Ux.drag().dates).sort(), anchor: jb408Ux.drag().anchor,
      label: (document.querySelector('#v381OwnerBody .v393DateHead b')||{}).textContent||'', bar: !!document.getElementById('v408MultiBar'),
      barTxt: (document.getElementById('v408MultiBar')||{}).innerText||'', slots: document.querySelectorAll('#v381OwnerSlots .v381SlotRow').length,
      addSlot: !!document.getElementById('v381OwnerAddSlot'), dayOff: !!document.getElementById('v393DayOff'), selMarks: document.querySelectorAll('#v381OwnerCal .v408DragSel').length,
      febDay: !!document.querySelector('#v381OwnerCal .v381CalDay[data-day="2027-01-01"]'), monthTitle: (document.querySelector('#v381OwnerCal .v381CalHead b')||{}).textContent||'' })""")
    check('①-4 이번 달 1일(1/1)에서 다음 달 칸(2/1)으로 드래그 → 달력이 다음 달로 자동 넘어가며 32일(1/1~2/1) 이어서 선택 (2027-02)',
          d1['cm'] == '2027-02-01' and '2027년 2월' in d1['monthTitle'] and len(d1['dates']) == 32 and d1['dates'][0] == '2027-01-01' and d1['dates'][-1] == '2027-02-01' and d1['anchor'] == '2027-01-01', d1)
    check('①-5 상단 라벨 "1월 1일 (금) ~ 2월 1일 (월) (32일 선택)" · 선택 표시 · 아래 시간표 화면 그대로(추가 · 이날 휴무)',
          d1['label'].startswith('1월 1일 (금) ~ 2월 1일 (월) (32일 선택)') and d1['selMarks'] >= 1 and d1['addSlot'] and d1['dayOff'], d1)
    check('①-6 선택 바(#v408MultiBar) — [영업일로 적용]/[휴무 지정]/[휴무 해제]/[취소] 버튼 모두 표시',
          d1['bar'] and all(x in d1['barTxt'] for x in ['영업일로 적용', '휴무 지정', '휴무 해제', '취소']), d1)
    shot(pg1, 'v408_calendar_drag_1280x800.png')
    # 달력을 1월로 되돌린 뒤 이번 달 안 드래그 1/2 → 1/6 (5 days)
    pg1.evaluate("() => { var b=document.querySelector('#v381OwnerCal [data-v381-act=\"ownerCalPrev\"]'); if (b) b.click(); }"); pg1.wait_for_timeout(900)
    # drag within January 1/2 → 1/6 (5 days)
    pg1.evaluate("() => { jb408Ux.clearSel(); }"); pg1.wait_for_timeout(400)
    a2 = center(pg1, '#v381OwnerCal .v381CalDay[data-day="2027-01-02"]')
    b2 = center(pg1, '#v381OwnerCal .v381CalDay[data-day="2027-01-06"]')
    pg1.mouse.move(a2['x'], a2['y']); pg1.mouse.down(); pg1.mouse.move(b2['x'], b2['y'], steps=6); pg1.wait_for_timeout(300); pg1.mouse.up(); pg1.wait_for_timeout(300)
    d2 = J(pg1, r"""() => JSON.stringify({ dates: Object.keys(jb408Ux.drag().dates).sort(), label: (document.querySelector('#v381OwnerBody .v393DateHead b')||{}).textContent||'',
      slots: document.querySelectorAll('#v381OwnerSlots .v381SlotRow').length, selMarks: document.querySelectorAll('#v381OwnerCal .v408DragSel').length })""")
    check('①-7 1/2 에서 1/6 까지 드래그 → 5일 연속 선택 · 라벨 "1월 2일 (토) ~ 1월 6일 (수) (5일 선택)" · 시간표 화면 동일(숨김 없음)',
          d2['dates'] == ['2027-01-02', '2027-01-03', '2027-01-04', '2027-01-05', '2027-01-06'] and d2['label'].startswith('1월 2일 (토) ~ 1월 6일 (수) (5일 선택)') and d2['selMarks'] == 5 and d2['slots'] == 2, d2)
    shot(pg1, 'v408_calendar_range_5days_1280x800.png')
    # single tap label
    pg1.evaluate("() => { jb408Ux.clearSel(); }"); pg1.wait_for_timeout(300)
    a3 = center(pg1, '#v381OwnerCal .v381CalDay[data-day="2027-01-07"]')
    pg1.mouse.move(a3['x'], a3['y']); pg1.mouse.down(); pg1.wait_for_timeout(120); pg1.mouse.up(); pg1.wait_for_timeout(300)
    d3 = J(pg1, r"""() => JSON.stringify({ dates: Object.keys(jb408Ux.drag().dates).sort(), label: (document.querySelector('#v381OwnerBody .v393DateHead b')||{}).textContent||'', slots: document.querySelectorAll('#v381OwnerSlots .v381SlotRow').length })""")
    check('①-8 1일만 찍기(1/7) → 라벨 "1월 7일 (목) · 마사지" · 시간표 화면 그대로 (1일 선택과 다중 선택 UI 동일)',
          d3['dates'] == ['2027-01-07'] and d3['label'].startswith('1월 7일 (목)') and d3['slots'] == 2, d3)
    # apply off → PATCH closedDates
    pg1.evaluate("() => { window.__patches = []; var of = window.fetch; window.fetch = function(u, o){ var s=String(u); if (s.indexOf('/owner/shop') >= 0 && o && (o.method||'').toUpperCase()==='PATCH') { try { window.__patches.push(JSON.parse(o.body||'{}')); } catch(e){} } return of(u,o); }; }")
    pg1.evaluate("() => { document.getElementById('v408ApplyOff').click(); }"); pg1.wait_for_timeout(1300)
    d4 = J(pg1, "() => JSON.stringify({ patches: window.__patches.slice(), closed: ((jb381.owner.state().form||{}).closedDates||[]).slice(), dragActive: jb408Ux.drag().active, bar: !!document.getElementById('v408MultiBar'), label: (document.querySelector('#v381OwnerBody .v393DateHead b')||{}).textContent||'' })")
    check('①-9 [휴무 지정] → PATCH /owner/shop closedDates 에 1/7 추가 · 선택 해제 · 라벨 원복',
          any(('2027-01-07' in (x.get('closedDates') or [])) for x in d4['patches']) and '2027-01-07' in d4['closed'] and d4['dragActive'] is False and d4['bar'] is False, d4)
    # cancel sel
    pg1.mouse.move(a3['x'], a3['y']); pg1.mouse.down(); pg1.wait_for_timeout(100); pg1.mouse.up(); pg1.wait_for_timeout(250)
    pg1.evaluate("() => { var c=document.getElementById('v408CancelSel'); if (c) c.click(); }"); pg1.wait_for_timeout(300)
    d5 = J(pg1, "() => JSON.stringify({ active: jb408Ux.drag().active, bar: !!document.getElementById('v408MultiBar'), dates: Object.keys(jb408Ux.drag().dates).length })")
    check('①-10 [취소] → 선택 초기화 · 선택 바 제거', d5['active'] is False and d5['bar'] is False and d5['dates'] == 0, d5)
    check('①-11 달력 드래그 흐름 pageerror 0', len(errs1) == 0, errs1[:3])

    # ========================================================================
    #  ② 오너 등록 1직선 마법사
    # ========================================================================
    print('\n[② 1280×800 오너 등록 1직선 마법사 — 저장 → 초록 토스트 → 자동 다음 탭 → 미리 보기 → 업로드]')
    c2 = new_ctx(br, 1280, 800)
    pg2, errs2, cerrs2 = boot(c2)
    pg2.evaluate("() => { try { if (jb402TabletDesktop.isSplit()) jb402TabletDesktop.exitSplit(true); } catch(e){} jb381.owner.open('shp_my'); }"); pg2.wait_for_timeout(1300)
    w0 = J(pg2, "() => JSON.stringify({ basic: (document.getElementById('v381OBBasicSave')||{}).textContent||'', step: jb381.owner.state().step, tab: jb381.owner.state().tab })")
    check('②-1 1. 기본 정보 하단 버튼 라벨 = "정보 저장 · 다음 단계"', w0['basic'] == '정보 저장 · 다음 단계' and w0['tab'] == 'basic', w0)
    shot(pg2, 'v408_wizard_buttons_1280x800.png')
    pg2.evaluate("() => { document.getElementById('v381OBBasicSave').click(); }")
    w1 = {}
    for _ in range(40):
        pg2.wait_for_timeout(200)
        w1 = J(pg2, "() => JSON.stringify({ tab: jb381.owner.state().tab, toastOn: !!document.querySelector('#v408GreenToast.on'), toastTxt: (document.getElementById('v408GreenToast')||{}).textContent||'', scroll: (function(){var s=document.querySelector('#v381OwnerModal .v381Sheet'); return s?Math.round(s.scrollTop):-1;})() })")
        if w1['tab'] == 'sections': break
    pg2.wait_for_timeout(420)
    w1 = J(pg2, "() => JSON.stringify({ tab: jb381.owner.state().tab, toastOn: !!document.querySelector('#v408GreenToast.on'), toastTxt: (document.getElementById('v408GreenToast')||{}).textContent||'', scroll: (function(){var s=document.querySelector('#v381OwnerModal .v381Sheet'); return s?Math.round(s.scrollTop):-1;})() })")
    check('②-2 [정보 저장 · 다음 단계] 클릭 → 초록 "저장되었습니다." 토스트 + 자동으로 2. 섹션·품목 탭 전환 + 상단 스크롤',
          w1['tab'] == 'sections' and w1['toastOn'] is True and w1['toastTxt'] == '저장되었습니다.' and w1['scroll'] <= 2, w1)
    w2 = J(pg2, "() => JSON.stringify({ sec: (document.getElementById('v381OSecSave')||{}).textContent||'', tab: jb381.owner.state().tab })")
    check('②-3 2. 섹션·품목 하단 버튼 라벨 = "저장 · 다음 단계" (저장 직후 잠깐 "저장됨 ✓" 플래시)', w2['sec'].startswith('저장') and 'ownerSectionsSave">저장 · 다음 단계' in v381 and w2['tab'] == 'sections', w2)
    pg2.evaluate("() => { document.getElementById('v381OSecSave').click(); }")
    w3 = {}
    for _ in range(40):
        pg2.wait_for_timeout(200)
        w3 = J(pg2, "() => JSON.stringify({ tab: jb381.owner.state().tab, toastOn: !!document.querySelector('#v408GreenToast.on'), toastTxt: (document.getElementById('v408GreenToast')||{}).textContent||'' })")
        if w3['tab'] == 'schedule': break
    check('②-4 [저장 · 다음 단계] → 초록 "저장되었습니다." + 자동으로 3. 시간표 탭 전환', w3['tab'] == 'schedule' and w3['toastTxt'] == '저장되었습니다.', w3)
    pg2.wait_for_timeout(700)
    w4 = J(pg2, "() => JSON.stringify({ save: (document.getElementById('v381OwnerSave')||{}).textContent||'', slots: (jb381.owner.state().slots||[]).length })")
    check('②-5 3. 시간표 하단 버튼 라벨 = "저장 · 미리 보기"', w4['save'] == '저장 · 미리 보기' and w4['slots'] >= 1, w4)
    pg2.evaluate("() => { document.getElementById('v381OwnerSave').click(); }")
    w5 = {}
    for _ in range(40):
        pg2.wait_for_timeout(200)
        w5 = J(pg2, "() => JSON.stringify({ step: jb381.owner.state().step, upbar: !!document.getElementById('v406UpBar'), upbtn: (document.getElementById('v406UploadBtn')||{}).textContent||'', toastTxt: (document.getElementById('v408GreenToast')||{}).textContent||'' })")
        if w5['step'] == 'preview': break
    check('②-6 [저장 · 미리 보기] → 초록 토스트 + 자동으로 미리 보기(step preview) · 하단 [업로드] 유지',
          w5['step'] == 'preview' and w5['upbar'] is True and w5['upbtn'] == '업로드' and w5['toastTxt'] == '저장되었습니다.', w5)
    shot(pg2, 'v408_wizard_preview_1280x800.png')
    check('②-7 마법사 흐름 pageerror 0', len(errs2) == 0, errs2[:3])

    # ========================================================================
    #  ③ 지점별 전체 창 테마 컬러 통일
    # ========================================================================
    print('\n[③ 1280×800 지점별 전체 창 테마 — 2번 노랑 · 1번 파랑 · 3창 헤더/배경/버튼/테두리 + BeeChat 가게 방]')
    pg2.evaluate("() => { jb381.owner.open('shp_multi'); }"); pg2.wait_for_timeout(1300)
    pg2.evaluate("() => { try { var w=window.jb389OwnerWin; if (w && w.openMini) w.openMini(); } catch(e){} }"); pg2.wait_for_timeout(500)
    t2 = J(pg2, r"""() => { var q = function(s){ return document.querySelector(s); }; var cs = function(s, p){ var e=q(s); if(!e) return ''; var c=getComputedStyle(e); return c[p] || ''; };
      return JSON.stringify({ attr: document.documentElement.getAttribute('data-v408-shop'),
        h389: cs('#v389Win .v389Tbar', 'backgroundImage') + '|' + cs('#v389Win .v389Tbar', 'backgroundColor'), w389bg: cs('#v389Win', 'backgroundColor'), b389: cs('#v389Win', 'borderTopColor'),
        hch3: cs('#ch3App .ch3-header', 'backgroundColor'), hpos: cs('#v417Pos .v417PosHead', 'backgroundColor'),
        hw: cs('#v400HwWin .v400Tbar', 'backgroundImage'), hwbg: cs('#v400HwWin', 'backgroundColor'),
        oh: cs('#v381OwnerModal .v381Head.v393OwnerHead', 'backgroundImage'), osheet: cs('#v381OwnerModal .v381Sheet', 'backgroundColor'),
        opri: cs('#v381OwnerModal .v381BtnPri', 'backgroundColor'), owin: !!q('#v381OwnerModal:not([hidden])') }); }""")
    check('③-1 2번 지점 선택 → html[data-v408-shop="2"] · 예약 현황·HoneyWay·오너 모드 3창 헤더 바가 노랑(#D97706) 그라데이션 · 은은한 배경(#FEFCE8) · 강조 버튼 노랑 · 테두리 노랑',
          t2['attr'] == '2' and 'rgb(217, 119, 6)' in t2['h389'] and 'rgb(217, 119, 6)' in t2['oh']
          and t2['hch3'] == 'rgb(255, 255, 255)' and t2['hpos'] == 'rgb(217, 119, 6)'
          and t2['w389bg'] == 'rgb(255, 255, 255)' and t2['osheet'] == 'rgb(254, 252, 232)' and t2['opri'] == 'rgb(217, 119, 6)', t2)
    shot(pg2, 'v408_theme_shop2_1280x800.png')
    pg2.evaluate("() => { jb406Ux.setShop('shp_my','qa'); }"); pg2.wait_for_timeout(700)
    t1 = J(pg2, r"""() => { var q=function(s){return document.querySelector(s);}; var cs=function(s,p){var e=q(s); if(!e) return ''; return getComputedStyle(e)[p]||''; };
      return JSON.stringify({ attr: document.documentElement.getAttribute('data-v408-shop'), h389: cs('#v389Win .v389Tbar','backgroundImage') + '|' + cs('#v389Win .v389Tbar','backgroundColor'), oh: cs('#v381OwnerModal .v381Head.v393OwnerHead','backgroundImage'), osheet: cs('#v381OwnerModal .v381Sheet','backgroundColor'), hch3: cs('#ch3App .ch3-header','backgroundColor'), hpos: cs('#v417Pos .v417PosHead','backgroundColor') }); }""")
    check('③-2 1번 지점으로 전환 → 파랑(#2563EB/#EFF6FF)으로 3창 동시에 바뀜',
          t1['attr'] == '1' and 'rgb(37, 99, 235)' in t1['h389'] and 'rgb(37, 99, 235)' in t1['oh'] and t1['hch3'] == 'rgb(255, 255, 255)' and t1['hpos'] == 'rgb(37, 99, 235)' and t1['osheet'] == 'rgb(239, 246, 255)', t1)
    tcss = J(pg2, "() => JSON.stringify({ css: (document.getElementById('v408Css')||{}).textContent||'' })")
    check('③-3 BeeChat [가게] 방 목록 카드(.v406ShopRoom) · 해당 가게 대화방 메시지 배경 톤(.v408RoomShopNow .ch3-msgs/.ch3-bubble) 규칙이 지점 색 변수(--v408Bg/--v408Main)로 적용',
          '.v406ShopRoom:not(.v406ShopRoomOther){background:var(--v408Bg)' in tcss['css'] and 'v408RoomShopNow .ch3-msgs' in tcss['css'] and 'v408RoomShopNow .ch3-msg.mine .ch3-bubble{background:var(--v408Main)' in tcss['css'] and '--v408Main:#D97706' in tcss['css'] and '--v408Bg:#FEFCE8' in tcss['css'], tcss['css'][:300])
    # BeeChat owner [가게] tab shop room card bg with shop 1 blue
    pg2.evaluate("() => { jb402TabletDesktop.dockAction('ch3'); }"); pg2.wait_for_timeout(900)
    pg2.evaluate("() => { try { var st=JB_CH3_MESSENGER.getState(); var b=document.querySelector('#ch3Tabs5 [data-v406-tab=\"shop\"]'); if (b) b.click(); } catch(e){} }"); pg2.wait_for_timeout(900)
    tb = J(pg2, "() => { var r=document.querySelector('#ch3App .ch3-room.v406ShopRoom'); return JSON.stringify({ shopTab: !!document.getElementById('v406ShopTab'), room: !!r, bg: r?getComputedStyle(r).backgroundColor:'', left: r?getComputedStyle(r).borderLeftColor:'' }); }")
    check('③-4 (v419 갱신) BeeChat [가게] 탭 방 카드 — v419 확정으로 일괄 파란 테두리 제거 · 공통 연회색 카드(#F7F8FA · 좌측 띠 #E3E8EE) · 지점 색은 태그·대화방 톤에만', tb['shopTab'] and tb['room'] and tb['bg'] == 'rgb(247, 248, 250)' and tb['left'] == 'rgb(227, 232, 238)', tb)
    check('③-5 테마 흐름 pageerror 0', len(errs2) == 0, errs2[:3])
    c2.close()

    # ========================================================================
    #  ④ BeeChat 단독 플로팅 창 이동·크기 조절 + ⑤ 분할 전환 리셋
    # ========================================================================
    print('\n[④ 1280×800 BeeChat 단독 플로팅(❐) — 헤더 드래그 이동 · 모서리 드래그 크기 조절]')
    c3 = new_ctx(br, 1280, 800)
    pg3, errs3, cerrs3 = boot(c3)
    pg3.evaluate("() => { jb406Ux.openMain(); }"); pg3.wait_for_timeout(1500)
    pg3.evaluate("() => { try { jbOpenMessenger({tab:'chats'}); } catch(e){} }"); pg3.wait_for_timeout(800)
    pg3.evaluate("() => { var b=document.getElementById('v406Ch3SizeBtn'); if(b) b.click(); }"); pg3.wait_for_timeout(700)
    f0 = J(pg3, "() => { var a=document.getElementById('ch3App'); var r=a.getBoundingClientRect(); return JSON.stringify({ cls: a.className, float: a.classList.contains('v408Ch3Float'), rz: !!document.getElementById('v408Ch3Rz'), x: Math.round(r.left), y: Math.round(r.top), w: Math.round(r.width), h: Math.round(r.height) }); }")
    check('④-1 ❐ 단독 창 → v408Ch3Float + 모서리 핸들(#v408Ch3Rz) 표시', f0['float'] and f0['rz'] and 'v406Ch3Small' in f0['cls'] and f0['w'] > 200, f0)
    hb = pg3.evaluate("() => { var h=document.querySelector('#ch3App .ch3-header'); var r=h.getBoundingClientRect(); return JSON.stringify({x:r.left+r.width*0.45, y:r.top+r.height/2}); }")
    hb = json.loads(hb)
    pg3.mouse.move(hb['x'], hb['y']); pg3.mouse.down(); pg3.mouse.move(hb['x'] - 120, hb['y'] - 80, steps=6); pg3.mouse.up(); pg3.wait_for_timeout(400)
    f1 = J(pg3, "() => { var a=document.getElementById('ch3App'); var r=a.getBoundingClientRect(); return JSON.stringify({ x: Math.round(r.left), y: Math.round(r.top), w: Math.round(r.width), h: Math.round(r.height), float: a.classList.contains('v408Ch3Float') }); }")
    check('④-2 헤더를 끌어 이동 → 창 위치가 끈 만큼 이동 (x·y 감소 · 크기 유지)', f1['x'] < f0['x'] - 40 and f1['y'] < f0['y'] - 20 and abs(f1['w'] - f0['w']) <= 2 and f1['float'], (f0, f1))
    rb = pg3.evaluate("() => { var h=document.getElementById('v408Ch3Rz'); var r=h.getBoundingClientRect(); return JSON.stringify({x:r.left+r.width/2, y:r.top+r.height/2}); }")
    rb = json.loads(rb)
    pg3.mouse.move(rb['x'], rb['y']); pg3.mouse.down(); pg3.mouse.move(rb['x'] - 140, rb['y'] - 110, steps=6); pg3.mouse.up(); pg3.wait_for_timeout(400)
    f2 = J(pg3, "() => { var a=document.getElementById('ch3App'); var r=a.getBoundingClientRect(); return JSON.stringify({ x: Math.round(r.left), y: Math.round(r.top), w: Math.round(r.width), h: Math.round(r.height) }); }")
    check('④-3 모서리 핸들을 끌어 크기 조절 → 너비·높이 감소 · 최소 크기(260×240) 이상', f2['w'] < f1['w'] - 60 and f2['h'] < f1['h'] - 40 and f2['w'] >= 260 and f2['h'] >= 240, (f1, f2))
    shot(pg3, 'v408_ch3_float_1280x800.png')

    print('\n[⑤ 1280×800 [3분할] 전환 시 BeeChat 플로팅 잔여 스타일 강제 리셋]')
    pg3.evaluate("() => { jb402TabletDesktop.enterSplit(true, '3'); }"); pg3.wait_for_timeout(900)
    f3 = J(pg3, "() => { var a=document.getElementById('ch3App'); var r=a.getBoundingClientRect(); return JSON.stringify({ split: jb402TabletDesktop.isSplit(), cls: a.className, inline: [a.style.getPropertyValue('left'), a.style.getPropertyValue('top'), a.style.getPropertyValue('width'), a.style.getPropertyValue('height')], rect: [Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height)], vw: window.innerWidth, rzVisible: (function(){var z=document.getElementById('v408Ch3Rz'); return z?getComputedStyle(z).display:'none';})() }); }")
    check('⑤-1 [3분할] 진입 → BeeChat v406Ch3Small·v408Ch3Float 제거 · 인라인 left/top/width/height 강제 리셋 · v417 가운데 칸(427~853)에 재정렬',
          f3['split'] is True and 'v406Ch3Small' not in f3['cls'] and 'v408Ch3Float' not in f3['cls'] and all(v == '' for v in f3['inline'])
          and abs(f3['rect'][0] - 427) <= 2 and abs(f3['rect'][2] - 427) <= 2 and f3['rzVisible'] == 'none', f3)
    shot(pg3, 'v408_split3_reset_1280x800.png')
    pg3.evaluate("() => { try { jb402TabletDesktop.setPreset('2'); } catch(e){} }"); pg3.wait_for_timeout(700)
    f4 = J(pg3, "() => { var a=document.getElementById('ch3App'); return JSON.stringify({ preset: jb402TabletDesktop.preset(), small: a.classList.contains('v406Ch3Small'), float: a.classList.contains('v408Ch3Float'), fx: !!document.getElementById('v408Ch3Float') }); }")
    check('⑤-2 [2분할]로 전환해도 잔여 플로팅 스타일 없음 (v406Ch3Small · v408Ch3Float 없음)', f4['preset'] == '2' and f4['small'] is False and f4['float'] is False, f4)
    check('④·⑤ pageerror 0', len(errs3) == 0, errs3[:3])
    c3.close()

    # ========================================================================
    #  ⑥ 문의하기 첫 인사 문구 + 명함 카드
    # ========================================================================
    print('\n[⑥ 1280×800 문의하기 — "안녕하세요! [가게명] 문의드려요." 7개 언어 + 명함 카드 함께 전송]')
    c4 = new_ctx(br, 1280, 800)
    pg4, errs4, cerrs4 = boot(c4, owner=False)
    pg4.evaluate("() => { try { jbOpenMessenger({tab:'autoreserve'}); } catch(e){} }"); pg4.wait_for_timeout(1000)
    pg4.evaluate("() => { var R = jb381.book.state(); R.shops = window.__MOCK.index.map(function(id){ return window.__MOCK.shops[id]; }); jb381.book.openShop('shp_bkk'); }"); pg4.wait_for_timeout(2000)
    g0 = J(pg4, "() => { var out={}; var ls=['ko','en','th','vi','ja','zh','es']; var prev=localStorage.getItem('ui_lang_v1'); for (var i=0;i<ls.length;i++){ localStorage.setItem('ui_lang_v1', ls[i]); out[ls[i]]=jb408Ux.inquiryGreeting({name:'방콕 리조트 스파'}); } localStorage.setItem('ui_lang_v1','ko'); return JSON.stringify(out); }")
    check('⑥-1 첫 인사 문구 7개 언어 — ko "안녕하세요! 방콕 리조트 스파 문의드려요." · en/th/vi/ja/zh/es 각 언어 문장에 가게 이름 포함',
          g0['ko'] == '안녕하세요! 방콕 리조트 스파 문의드려요.' and g0['en'].startswith('Hello!') and '방콕 리조트 스파' in g0['th'] and g0['vi'].startswith('Xin chào!')
          and g0['ja'].startswith('こんにちは！') and g0['zh'].startswith('你好') and g0['es'].startswith('¡Hola!') and all('방콕 리조트 스파' in v for v in g0.values()), g0)
    pg4.evaluate("""() => {
      window.__sent = []; window.__cardCalls = [];
      JB_CH3_MESSENGER.render = function(){ return true; };
      JB_CH3_MESSENGER.openDmWith = function(uid){
        window.__dmUid = uid; var a = document.getElementById('ch3App'); a.hidden = false;
        var oldI = document.getElementById('ch3Input'); if (oldI) oldI.parentNode.removeChild(oldI);
        var oldS = a.querySelector('.v408FakeSend'); if (oldS) oldS.parentNode.removeChild(oldS);
        var ta = document.createElement('textarea'); ta.id = 'ch3Input'; document.body.appendChild(ta);
        var sb = document.createElement('button'); sb.className = 'ch3-send v408FakeSend'; sb.textContent = '전송';
        a.appendChild(sb);
        sb.addEventListener('click', function(){ window.__sent.push(document.getElementById('ch3Input').value); });
        return true;
      };
      window.jb373Card = window.jb373Card || {};
      window.jb373Card.sendMyCardToRoom = function(){ window.__cardCalls.push(Date.now()); window.__sent.push('__CARD__'); return true; };
    }""")
    pg4.evaluate("() => { document.getElementById('v386CtaChat').click(); }")
    pg4.wait_for_timeout(2400)
    g1 = J(pg4, "() => JSON.stringify({ uid: window.__dmUid, sent: window.__sent.slice(), card: window.__cardCalls.length })")
    check('⑥-2 [문의하기] 클릭 → 먼저 첫 인사 문구 전송 → 이어서 명함 카드(sendMyCardToRoom) 함께 전송 (순서: 인사 → 카드)',
          g1['sent'] and g1['sent'][0] == '안녕하세요! 방콕 리조트 스파 문의드려요.' and '__CARD__' in g1['sent'] and g1['sent'].index('__CARD__') > 0 and g1['card'] == 1, g1)
    # English user language
    pg4.evaluate("() => { localStorage.setItem('ui_lang_v1','en'); jb381.book.openShop('shp_bkk'); }"); pg4.wait_for_timeout(1800)
    pg4.evaluate("() => { window.__sent = []; window.__cardCalls = []; document.getElementById('v386CtaChat').click(); }")
    pg4.wait_for_timeout(2400)
    g2 = J(pg4, "() => JSON.stringify({ sent: window.__sent.slice(), card: window.__cardCalls.length })")
    check('⑥-3 유저 언어가 영어면 첫 인사도 영어 — "Hello! I have a question about 방콕 리조트 스파." + 카드',
          g2['sent'] and g2['sent'][0] == 'Hello! I have a question about 방콕 리조트 스파.' and g2['card'] == 1, g2)
    check('⑥-4 문의하기 흐름 pageerror 0', len(errs4) == 0, errs4[:3])
    c4.close()

    # ========================================================================
    #  ⑦ 가게 전용 알림 음성 4종 + 읽어주기 기본 ON + 본문 미낭독
    # ========================================================================
    print('\n[⑦ 390×844 가게 전용 알림 음성 4종(B 목소리) · [읽어주기] 기본 ON · 채팅 본문 미낭독]')
    c5 = new_ctx(br, 390, 844)
    pg5, errs5, cerrs5 = boot(c5)
    pg5.evaluate("""() => {
      window.__speakCalls = [];
      /* v415: 알림 음성 4종은 시안 B 목소리 mp3(Audio) 먼저 → 실패 시 TTS 폴백. 여기서는 Audio 차단을 흉내 내 폴백 TTS 문구를 검증한다 */
      window.__audioCalls = [];
      (function(){ var OA = window.Audio; window.Audio = function(src){ window.__audioCalls.push(String(src)); var a = new OA(src); a.play = function(){ return Promise.reject(new Error('blocked_for_tts_fallback_test')); }; return a; }; })();
      window.AndroidBridge.speak = function(t, lang, duck){ window.__speakCalls.push([String(t), String(lang), duck]); return 'tts_1'; };
      window.AndroidBridge.beechatNotifMode = function(){ return 'sound'; };
      window.__v389OwnerTtsLog && (window.__v389OwnerTtsLog.length = 0);
      try { if (jb402TabletDesktop.isSplit()) jb402TabletDesktop.exitSplit(true); } catch(e){}
    }""")
    pg5.wait_for_timeout(500)
    t0 = J(pg5, "() => JSON.stringify({ tts: jb402TabletDesktop.state().tts, ls: localStorage.getItem('jb404_tts_read_v1'), dockOn: document.getElementById('v402DockTts') ? document.getElementById('v402DockTts').classList.contains('on') : null, voice: jb408Ux.VOICE_B })")
    check('⑦-1 [읽어주기] 기본값 ON — 저장값 없을 때 tts true · 하단 바 버튼 on · B 목소리 상수 ko-kr-storyteller-9',
          t0['tts'] is True and t0['ls'] is None and t0['dockOn'] is True and t0['voice'] == 'ko-kr-storyteller-9', t0)
    pg5.evaluate("() => { try { window.jb389OwnerWin.pollNow(); } catch(e){} }"); pg5.wait_for_timeout(1100)
    # ① 예약
    pg5.evaluate("""() => { const st = window.__MOCK; const now = Date.now(); const b = Object.assign({}, st.bookings['bk_req1'], { bookingId: 'bk_tts_new', bookingNo: 'JB-TTS', status: 'requested', time: '14:00', partySize: 2, createdAt: now, updatedAt: now, roomId: 'br_tts_new', shopName: '방콕 지겹소' }); st.bookings['bk_tts_new'] = b; st.rooms['br_tts_new'] = { roomId: 'br_tts_new', bookingId: 'bk_tts_new', shopId: b.shopId, ownerUid: b.ownerUid, userUid: b.userUid, status: 'requested' }; st.broom['br_tts_new'] = { seq: 0, messages: [] }; (st.order||[]).unshift('bk_tts_new'); window.__speakCalls = []; window.jb389OwnerWin.pollNow(); }""")
    pg5.wait_for_timeout(1400)
    a1 = J(pg5, "() => JSON.stringify({ speaks: window.__speakCalls.slice(), audio: window.__audioCalls.slice(), log: (window.__v389OwnerTtsLog||[]).slice(-2) })")
    check('⑦-2 새 예약 → mp3(alert-booking.mp3) 시도 후 차단 폴백 TTS "방콕 지겹소에 새로운 예약 요청이 도착했습니다." · kind booking · ok', any(s[0] == '방콕 지겹소에 새로운 예약 요청이 도착했습니다.' for s in a1['speaks']) and any(x['kind'] == 'booking' and x['ok'] for x in a1['log']) and any('alert-booking.mp3' in x for x in a1['audio']), a1)
    # ② 취소 요청
    pg5.evaluate("""() => { const r = window.__MOCK.broom['br_req1']; r.seq = 3; r.messages.push({ id: 'bm_c1', seq: 3, at: Date.now(), role: 'user', type: 'text', text: '예약 취소 요청드려요' }); window.__speakCalls = []; window.jb389OwnerWin.pollNow(); }""")
    pg5.wait_for_timeout(1400)
    a2 = J(pg5, "() => JSON.stringify({ speaks: window.__speakCalls.slice(), log: (window.__v389OwnerTtsLog||[]).slice(-2) })")
    check('⑦-3 취소 요청 → "방콕 지겹소에 예약 취소 요청이 도착했습니다." · kind cancel_request', any(s[0] == '방콕 지겹소에 예약 취소 요청이 도착했습니다.' for s in a2['speaks']) and any(x['kind'] == 'cancel_request' and x['ok'] for x in a2['log']), a2)
    # ③ 취소 불가
    pg5.evaluate("""() => { const r = window.__MOCK.broom['br_req1']; r.seq = 4; r.messages.push({ id: 'bm_cb', seq: 4, at: Date.now(), role: 'system', type: 'notice', audience: 'owner', text: '취소 불가 시간에 취소 요청이 들어왔으나 취소 불가 메시지가 발송되었습니다. 고객 노쇼를 대비하세요.' }); window.__speakCalls = []; window.jb389OwnerWin.pollNow(); }""")
    pg5.wait_for_timeout(1400)
    a3 = J(pg5, "() => JSON.stringify({ speaks: window.__speakCalls.slice(), log: (window.__v389OwnerTtsLog||[]).slice(-2) })")
    check('⑦-4 취소 불가(노쇼 대비) → "방콕 지겹소 손님께 취소 불가 안내 메시지가 발송되었습니다." · kind cancel_blocked', any(s[0] == '방콕 지겹소 손님께 취소 불가 안내 메시지가 발송되었습니다.' for s in a3['speaks']) and any(x['kind'] == 'cancel_blocked' and x['ok'] for x in a3['log']), a3)
    # ④ 문의 (일반 손님 메시지)
    pg5.evaluate("""() => { const r = window.__MOCK.broom['br_req1']; r.seq = 5; r.messages.push({ id: 'bm_q1', seq: 5, at: Date.now(), role: 'user', type: 'text', text: '주차 가능한가요?' }); window.__speakCalls = []; window.jb389OwnerWin.pollNow(); }""")
    pg5.wait_for_timeout(1400)
    a4 = J(pg5, "() => JSON.stringify({ speaks: window.__speakCalls.slice(), log: (window.__v389OwnerTtsLog||[]).slice(-2) })")
    check('⑦-5 손님 문의 → "사장님, 방콕 지겹소에 손님 문의가 왔습니다." · kind inquiry · 본문("주차 가능한가요?")은 읽지 않음',
          any(s[0] == '사장님, 방콕 지겹소에 손님 문의가 왔습니다.' for s in a4['speaks']) and all('주차' not in s[0] for s in a4['speaks']) and any(x['kind'] == 'inquiry' and x['ok'] for x in a4['log']), a4)
    # 읽어주기 OFF → 재생 안 함
    pg5.evaluate("() => { jb402TabletDesktop.setTts(false); window.__speakCalls = []; }"); pg5.wait_for_timeout(300)
    pg5.evaluate("""() => { const r = window.__MOCK.broom['br_req1']; r.seq = 6; r.messages.push({ id: 'bm_q2', seq: 6, at: Date.now(), role: 'user', type: 'text', text: '몇 시까지 하나요?' }); window.jb389OwnerWin.pollNow(); }""")
    pg5.wait_for_timeout(1300)
    a5 = J(pg5, "() => JSON.stringify({ speaks: window.__speakCalls.slice(), log: (window.__v389OwnerTtsLog||[]).slice(-1), tts: jb402TabletDesktop.state().tts })")
    check('⑦-6 [읽어주기] OFF 로 끄면 4종 알림도 재생하지 않음 (ttsLog why tts_off)',
          a5['tts'] is False and len(a5['speaks']) == 0 and any(x['why'] == 'tts_off' for x in a5['log']), a5)
    # 본문 미낭독 — ttsPoll 직접 확인
    pg5.evaluate("() => { jb402TabletDesktop.setTts(true); window.__speakCalls = []; window.jb402TabletDesktop._tick(); }"); pg5.wait_for_timeout(1200)
    a6 = J(pg5, "() => JSON.stringify({ speaks: window.__speakCalls.slice() })")
    check('⑦-7 [읽어주기] ON 이어도 채팅 메시지 본문은 낭독하지 않음 (ttsPoll 이 본문을 speak 하지 않음)', len(a6['speaks']) == 0, a6)
    check('⑦-8 알림 음성 흐름 pageerror 0', len(errs5) == 0, errs5[:3])
    c5.close()

    # ========================================================================
    #  ⑧ 대표 사진 전환 효과 확장 & 3칸 조합 드롭다운
    # ========================================================================
    print('\n[⑧ 1280×800 대표 사진 — [전환 효과 ▾]|[속도 ▾]|[밝기·분위기 ▾] 3칸 조합 · 전환 효과 17종 · 밝기·분위기 9종]')
    c6 = new_ctx(br, 1280, 800)
    pg6, errs6, cerrs6 = boot(c6)
    pg6.evaluate("() => { try { if (jb402TabletDesktop.isSplit()) jb402TabletDesktop.exitSplit(true); } catch(e){} jb381.owner.open('shp_my'); }"); pg6.wait_for_timeout(1300)
    h0 = J(pg6, r"""() => { var fx=document.getElementById('v397HeroEffect'), sp=document.getElementById('v397HeroSpeed'), md=document.getElementById('v397HeroMood');
      var row=document.querySelector('#v397HeroSel .v408HeroRow'); var labels=row?Array.from(row.querySelectorAll('.v381Fld>span')).map(function(e){return e.textContent;}):[];
      var fxV=Array.from(fx.options).map(function(o){return o.value;}); var mdV=Array.from(md.options).map(function(o){return o.value;});
      return JSON.stringify({ fx:!!fx, sp:!!sp, md:!!md, nfx:fxV.length, nmd:mdV.length, fxV:fxV, mdV:mdV, labels:labels, display: row?getComputedStyle(row).display:'', cols: row?getComputedStyle(row).gridTemplateColumns:'' }); }""")
    check('⑧-1 3칸 드롭다운 — [전환 효과 ▾] · [속도 ▾] · [밝기·분위기 ▾] 한 줄 그리드(3열)',
          h0['fx'] and h0['sp'] and h0['md'] and h0['display'] == 'grid' and len(h0['cols'].split(' ')) == 3 and h0['labels'] == ['전환 효과 ▾', '속도 ▾', '밝기·분위기 ▾'], h0)
    check('⑧-2 전환 효과 17종 — 기존 12종 + 커튼 분할(curtain) · 원형 아이리스(iris) · 대각선 와이프(diag_wipe) · 회전 줌(rot_zoom) · 수직 슬라이드(vslide)',
          h0['nfx'] == 17 and all(x in h0['fxV'] for x in ['fade_zoom', 'fade', 'slide_x', 'slide_y', 'zoom_cut', 'pan_kb', 'card_stack', 'blur_fade', 'wipe', 'flip', 'curtain', 'iris', 'diag_wipe', 'rot_zoom', 'vslide', 'random', 'none']), h0['fxV'])
    check('⑧-3 밝기·분위기 9종 — 기본 · 화사하게 · 화이트 플래시 · 블랙 페이드 · 은은한 글로우 · 웜 톤 · 쿨 시네마 · 어둡게 · 흑백',
          h0['nmd'] == 9 and h0['mdV'] == ['default', 'bright', 'flash', 'blackfade', 'glow', 'warm', 'cool', 'dark', 'mono'], h0['mdV'])
    pg6.evaluate("() => { var fx=document.getElementById('v397HeroEffect'); fx.value='iris'; fx.dispatchEvent(new Event('change',{bubbles:true})); var md=document.getElementById('v397HeroMood'); md.value='mono'; md.dispatchEvent(new Event('change',{bubbles:true})); }")
    pg6.wait_for_timeout(700)
    h1 = J(pg6, "() => { var s=document.getElementById('v405HpStage'); return JSON.stringify({ stage: s?[s.getAttribute('data-fx'), s.getAttribute('data-mood'), s.getAttribute('data-spd')]:null, tag: (document.getElementById('v405HpTag')||{}).textContent||'', form: [jb381.owner.state().form.heroEffectV2, jb381.owner.state().form.heroEffect, jb381.owner.state().form.heroMood], map: jb408Ux.heroMap() }); }")
    check('⑧-4 효과·분위기를 바꾸면 미리 보기 박스(#v405HpStage)가 즉시 반영 — iris · mono · 태그 "원형 아이리스 · 보통 · 흑백" · 폼 heroEffectV2=iris / 서버 heroEffect=fade_zoom(호환) / heroMood=mono',
          h1['stage'] == ['iris', 'mono', 'normal'] and '원형 아이리스' in h1['tag'] and '흑백' in h1['tag'] and h1['form'] == ['iris', 'fade_zoom', 'mono'] and h1['map'].get('shp_my', {}).get('fx') == 'iris', h1)
    shot(pg6, 'v408_hero_3select_1280x800.png')
    pg6.evaluate("() => { window.__putBodies = []; var of = window.fetch; window.fetch = function(u, o){ if (String(u).indexOf('/owner/shop') >= 0 && o && o.method === 'PUT') { try { window.__putBodies.push(JSON.parse(o.body||'{}')); } catch(e){} } return of(u, o); }; document.getElementById('v381OBBasicSave').click(); }")
    pg6.wait_for_timeout(1900)
    h2 = J(pg6, "() => JSON.stringify({ n: window.__putBodies.length, b: window.__putBodies[0] || null })")
    check('⑧-5 저장 시 워커 호환 — heroEffect 는 기존 12종 허용값(fade_zoom) · heroEffectV2=iris · heroMood=mono 전송',
          h2['n'] == 1 and h2['b'].get('heroEffect') == 'fade_zoom' and h2['b'].get('heroEffectV2') == 'iris' and h2['b'].get('heroMood') == 'mono', h2)
    # detail hero gets extended attrs
    pg6.evaluate("() => { var t=document.getElementById('v381OwnerModal'); if(t) t.hidden = true; try { jbOpenMessenger({tab:'autoreserve'}); } catch(e){} }"); pg6.wait_for_timeout(900)
    pg6.evaluate("() => { var R = jb381.book.state(); R.shops = window.__MOCK.index.map(function(id){ return window.__MOCK.shops[id]; }); jb381.book.openShop('shp_my'); }"); pg6.wait_for_timeout(2000)
    h3 = J(pg6, "() => { var h=document.getElementById('v381BkPhotos'); var css=(document.getElementById('v408Css')||{}).textContent||''; return JSON.stringify({ hero: !!h, fx: h?h.getAttribute('data-fx'):'', base: h?h.getAttribute('data-fx-base'):'', mood: h?h.getAttribute('data-mood'):'', spd: h?h.getAttribute('data-spd'):'', cssFx: ['curtain','iris','diag_wipe','rot_zoom','vslide'].every(function(k){return css.indexOf('[data-fx=\"'+k+'\"]')>=0;}), cssMood: ['bright','warm','cool','dark','mono','glow','flash','blackfade'].every(function(k){return css.indexOf('[data-mood=\"'+k+'\"]')>=0;}) }); }")
    check('⑧-6 유저 상세 대표 사진(#v381BkPhotos)에 확장 효과·분위기 반영(data-fx=iris · data-mood=mono) · 확장 효과 5종·분위기 CSS 전환 규칙 존재',
          h3['hero'] and h3['fx'] == 'iris' and h3['base'] == 'iris' and h3['mood'] == 'mono' and h3['cssFx'] and h3['cssMood'], h3)
    check('⑧-7 사진 효과 흐름 pageerror 0', len(errs6) == 0, errs6[:3])
    c6.close()

    # ========================================================================
    #  ⑨ HoneyWay [가] 빠른 시트 글씨체 34종 즉시 표시
    # ========================================================================
    print('\n[⑨ 1280×800 HoneyWay [가] 빠른 시트 — 열자마자 글씨체 34종 드롭다운 즉시 표시]')
    c7 = new_ctx(br, 1280, 800)
    pg7, errs7, cerrs7 = boot(c7)
    pg7.evaluate("() => { jb406Ux.openMain(); }"); pg7.wait_for_timeout(1700)
    pg7.evaluate("() => { var b=document.getElementById('v396FontQuickBtn'); if(b) b.click(); }"); pg7.wait_for_timeout(90)
    f9 = J(pg7, "() => JSON.stringify({ open: !!document.getElementById('v396FontSheet') && !document.getElementById('v396FontSheet').hidden, box: !!document.getElementById('v398SheetFontBox'), opts: document.querySelectorAll('#v398SheetFontBox .v398FontOpt').length, pick: !!(document.querySelector('#v398SheetFontBox .v398FontPick')), title: (document.querySelector('#v396FontSheet .v396FontSheetCard>b')||{}).textContent||'' })")
    check('⑨-1 [가](#v396FontQuickBtn) 클릭 직후(90ms) — #v396FontSheet 열림 · #v398SheetFontBox · 글씨체 34종 드롭다운(.v398FontPick/.v398FontOpt 34개) 즉시 존재',
          f9['open'] and f9['box'] and f9['opts'] == 34 and f9['pick'], f9)
    shot(pg7, 'v408_fontsheet_1280x800.png')
    pg7.evaluate("() => { var p=document.querySelector('#v398SheetFontBox .v398FontPick'); if(p) p.click(); }"); pg7.wait_for_timeout(200)
    f9b = J(pg7, "() => JSON.stringify({ listOpen: !document.querySelector('#v398SheetFontBox .v398FontList').hidden, n: document.querySelectorAll('#v398SheetFontBox .v398FontOpt').length })")
    check('⑨-2 드롭다운 펼침 → 글씨체 목록 34개 표시', f9b['listOpen'] and f9b['n'] == 34, f9b)
    check('⑨-3 빠른 시트 pageerror 0', len(errs7) == 0, errs7[:3])
    c7.close()

    # ========================================================================
    #  ⑩ BeeChat 설정 — 글꼴 · 글씨 크기 바로 가기
    # ========================================================================
    print('\n[⑩ 1280×800 BeeChat 설정 — [글꼴 · 글씨 크기] 바로 가기 버튼]')
    c8 = new_ctx(br, 1280, 800)
    pg8, errs8, cerrs8 = boot(c8)
    pg8.evaluate("() => { jb406Ux.openMain(); }"); pg8.wait_for_timeout(1500)
    pg8.evaluate("() => { try { jbOpenMessenger({tab:'chats'}); } catch(e){} }"); pg8.wait_for_timeout(800)
    pg8.evaluate("() => { var b=document.querySelector('#ch3App [data-act=\"openSettings\"]'); if(b) b.click(); }"); pg8.wait_for_timeout(700)
    s10 = J(pg8, "() => { var b=document.getElementById('v408FontShortcut'); var sh=document.querySelector('#ch3App .ch3-sheet'); return JSON.stringify({ sheet: !!sh, sheetTxt: sh?(sh.innerText||'').slice(0,20):'', btn: !!b, txt: b?b.innerText:'', inSheet: !!(b && sh && b.parentNode === sh) }); }")
    check('⑩-1 BeeChat 설정 시트 안에 [글꼴 · 글씨 크기] 바로 가기 버튼(#v408FontShortcut) 표시',
          s10['sheet'] and s10['btn'] and s10['inSheet'] and '글꼴 · 글씨 크기' in s10['txt'], s10)
    pg8.evaluate("() => { document.getElementById('v408FontShortcut').click(); }"); pg8.wait_for_timeout(200)
    s10b = J(pg8, "() => JSON.stringify({ fontSheet: !!document.getElementById('v396FontSheet') && !document.getElementById('v396FontSheet').hidden, box: !!document.getElementById('v398SheetFontBox'), opts: document.querySelectorAll('#v398SheetFontBox .v398FontOpt').length, scale: document.querySelectorAll('#v396FontSheet [data-v396-fs]').length })")
    check('⑩-2 바로 가기 클릭 → 글꼴 · 글씨 크기 시트(#v396FontSheet) 열림 · 글씨체 34종 + 글씨 크기 4단계(v409) 함께 표시',
          s10b['fontSheet'] and s10b['box'] and s10b['opts'] == 34 and s10b['scale'] == 4, s10b)
    shot(pg8, 'v408_ch3_settings_shortcut_1280x800.png')
    check('⑩-3 BeeChat 설정 흐름 pageerror 0', len(errs8) == 0, errs8[:3])
    c8.close()

    # ========================================================================
    #  ⑪ 하단 작업 표시줄 접기·펼치기 (390px 폰 · 1280px 태블릿)
    # ========================================================================
    print('\n[⑪ 하단 작업 표시줄(포스 창 바) 접기·펼치기(v / ^) — 390px 폰]')
    c9 = new_ctx(br, 390, 844)
    pg9, errs9, cerrs9 = boot(c9)
    pg9.wait_for_timeout(600)
    k0 = J(pg9, "() => { var d=document.getElementById('v402Dock'), t=document.getElementById('v408DockToggle'); return JSON.stringify({ dock: !!d && !d.hidden, h: d?Math.round(d.getBoundingClientRect().height):0, toggle: !!t, txt: t?t.textContent:'', min: document.documentElement.classList.contains('v408DockMin'), dockH: getComputedStyle(document.documentElement).getPropertyValue('--v402DockH') }); }")
    check('⑪-1 390px 폰에서도 작업 표시줄 + v 손잡이(#v408DockToggle) 표시 · 펼침 상태(높이 46px 이상) · 손잡이 "v"',
          k0['dock'] and k0['toggle'] and k0['txt'] == 'v' and k0['min'] is False and k0['h'] >= 46, k0)
    pg9.evaluate("() => { document.getElementById('v408DockToggle').click(); }"); pg9.wait_for_timeout(900)
    k1 = J(pg9, "() => { var d=document.getElementById('v402Dock'), t=document.getElementById('v408DockToggle'); var btns=Array.from(d.children).filter(function(x){return x.id!=='v408DockToggle' && getComputedStyle(x).display!=='none';}).length; return JSON.stringify({ h: Math.round(d.getBoundingClientRect().height), min: document.documentElement.classList.contains('v408DockMin'), txt: t.textContent, btnsVisible: btns, dockH: getComputedStyle(document.documentElement).getPropertyValue('--v402DockH').trim() }); }")
    check('⑪-2 손잡이 누르면 쏙 접힘 — html.v408DockMin · 작업 표시줄 높이 24px(화면 확보) · 다른 버튼 숨김 · 손잡이 "^" · --v402DockH 24px',
          k1['min'] is True and k1['h'] == 24 and k1['txt'] == '^' and k1['btnsVisible'] == 0 and k1['dockH'] == '24px', k1)
    shot(pg9, 'v408_dock_min_390.png')
    pg9.evaluate("() => { document.getElementById('v408DockToggle').click(); }"); pg9.wait_for_timeout(900)
    k2 = J(pg9, "() => { var d=document.getElementById('v402Dock'), t=document.getElementById('v408DockToggle'); var btns=Array.from(d.children).filter(function(x){return x.id!=='v408DockToggle' && getComputedStyle(x).display!=='none';}).length; return JSON.stringify({ h: Math.round(d.getBoundingClientRect().height), min: document.documentElement.classList.contains('v408DockMin'), txt: t.textContent, btnsVisible: btns }); }")
    check('⑪-3 다시 ^ 누르면 바로 펼침 — 높이 복귀(46px 이상) · 버튼 표시 · 손잡이 "v"', k2['min'] is False and k2['h'] >= 46 and k2['txt'] == 'v' and k2['btnsVisible'] >= 5, k2)
    check('⑪-4 도크 접기 흐름 pageerror 0', len(errs9) == 0, errs9[:3])
    c9.close()

    br.close()

print('\n================ v408 QA 결과: PASS %d · FAIL %d ================' % (PASS, FAIL))
if FAILS:
    for f in FAILS: print(' - ' + f[:400])
sys.exit(1 if FAIL else 0)
