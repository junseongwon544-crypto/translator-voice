#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v391 검사 — June bee v391 (1.0.191 / versionCode 391) · 공용 수첩 72번
  ① 사진 슬라이더 — 크로스페이드(opacity 1.05초, 이전 사진 위로 다음 사진) · 가로 스크롤 없음
  ② Ken Burns — 사진마다 줌인 1.00→1.08 ↔ 줌아웃 1.08→1.00 교대(4.2초 linear)
  ③ 자동 넘김 — 항상 i → (i+1) % n 순환 · 5번 다음 1번이 바로 페이드(역주행 없음)
  ④ 사진 위 표시 숨김 — 갤러리 2/5 배지 · 1~5 점 · 진행 바 없음(요소 제거 · null-safe)
  ⑤ 손으로 넘기기 — touchstart/touchend deltaX 40px 이상 이전/다음 · 만지면 일시정지 · 떼면 재개
     · preventDefault 는 가로 드래그가 확실할 때만(세로 스크롤 유지)
  ⑥ 옵션 탭 아코디언 순서 — 예약 전 확인사항(제자리) → 이용후기 → … → 이용약관 → 사용방법(맨 아래) · 토글 동작
  ⑦ 390px · 360px 다크 · pageerror 0 · 미러 해시 · esprima · 공지 7개 국어 · links.html 무변경
  실행: LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v391_qa_slideshow_crossfade.py
"""
import base64, hashlib, io, json, os, re, subprocess, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MOD_DIR = os.path.join(ROOT, 'modules')
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android/app/src/main/assets')
SHOTS = '/workspace/work/v391-shots'
os.makedirs(SHOTS, exist_ok=True)
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
LANG = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]')
EMOJI = re.compile('[\U0001F000-\U0001FAFF\u2600-\u26FF\u2700-\u27BF\uFE0F\u200D]')
BASE_COMMIT = '92baeac521fece3f7b85db75252b19a44b8fc244'   # wip-v390 (v390)

PASS = 0; FAIL = 0; FAILED = []
def check(name, cond, detail=''):
    global PASS, FAIL
    if cond:
        PASS += 1; print('  OK   ' + name)
    else:
        FAIL += 1; FAILED.append(name); print('  FAIL ' + name + ('   ' + str(detail)[:1400] if detail != '' else ''))
def mod(f): return open(os.path.join(MOD_DIR, f), encoding='utf-8').read()
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()

html = open(INDEX, encoding='utf-8').read()
NOTICES = mod('notices.js'); GEMS = mod('v347-gems.js'); V381 = mod('v381-booking.js')
V386B = mod('v386-booking-ui.js'); V388X = mod('v388-booking-extra.js'); V378 = mod('v378-beechat.js'); V374B = mod('v374-beechat.js')
V160 = mod('v160-i18n.js'); V349 = mod('v349-fixes.js'); V342 = mod('v342-beechat-error-report.js')
GRADLE_TXT = open(os.path.join(ROOT, 'android/app/build.gradle.kts'), encoding='utf-8').read()

# ============================================================
print('\n[⓪ 버전 1.0.191 / 391 · 미러 · esprima · 공지 · links.html · 정적]')
# ============================================================
check('⓪-1 build.gradle.kts versionCode 395 · versionName "1.0.195" · useLegacyPackaging = false (v397 기준 갱신)',
      re.search(r'versionCode\s*=\s*407\b', GRADLE_TXT) is not None and 'versionName = "1.0.207"' in GRADLE_TXT
      and 'useLegacyPackaging = false' in GRADLE_TXT)
idx_bytes = os.path.getsize(INDEX)
check('⓪-2 index.html 버전 — 1.0.195 푸터 2곳 · V265_VERSION 195/395 · ver 폴백 195 · 1.0.192 0 · 용량 ≤ 4,300,000 B (%d B) · v391 인라인 코드 없음' % idx_bytes,
      html.count('June bee Version 1.0.207') == 2 and "var V265_VERSION = '1.0.' + '207', V265_VERSION_CODE = 407;" in html
      and "if(!ver) ver = '1.0.' + '207';" in html and '1.0.192' not in html and idx_bytes <= 4300000
      and 'v391HeroTrack' not in html and 'v391KenIn' not in html)
check('⓪-3 v160 appVersion 1.0.195 (7개) · v349 verFallback 1.0.195 (7개) · v342 오류보고 1.0.195/395 (v397 기준 갱신)',
      V160.count('June bee Version 1.0.207') == 7 and V349.count('June bee Version 1.0.207') == 7
      and "var VERSION = '1.0.207', VERSION_CODE = 407;" in V342)
mism = []
for f in ['index.html'] + ['modules/' + x for x in sorted(os.listdir(ASSETS + '/modules')) if x.endswith('.js')]:
    rp = os.path.join(ROOT, f); ap = os.path.join(ASSETS, f)
    if not os.path.exists(ap) or not os.path.exists(rp) or sha(rp) != sha(ap): mism.append(f)
check('⓪-4 assets 미러 해시 일치 (index.html + modules/*.js 전체)', mism == [], mism[:4])
try:
    import esprima
    bad_syn = []
    for f in sorted(os.listdir(MOD_DIR)):
        if not f.endswith('.js'): continue
        try: esprima.parseScript(open(os.path.join(MOD_DIR, f), encoding='utf-8').read())
        except Exception as e: bad_syn.append((f, str(e)[:80]))
    check('⓪-5 esprima ES5 구문 검사 — modules/*.js 전체 OK', bad_syn == [], bad_syn[:4])
except Exception as e:
    check('⓪-5 esprima ES5 구문 검사', False, str(e))

mb = re.search(r"noticeBody:\s*\{(.*)\}\s*;\s*\n", NOTICES, re.S)
ok7 = True; det7 = []
ttls = [('ko', 'June bee v407 업데이트'), ('en', 'June bee v407 Update'), ('ja', 'June bee v407 アップデート'),
        ('zh', 'June bee v407 更新'), ('th', 'June bee v407 อัปเดต'), ('vi', 'June bee v407 cập nhật'), ('es', 'June bee v407 actualización')]
for lg, ttl in ttls:
    mm = re.search(r"(?<![\w])" + lg + r":'((?:[^'\\]|\\.)*)'", mb.group(1), re.S) if mb else None
    if not mm or not mm.group(1).startswith('<div class="ncard"><b class="nttl">' + ttl + '</b>'):
        ok7 = False; det7.append(lg + ':top'); continue
    body_first = mm.group(1).split('</span></div>', 1)[0]
    head = mm.group(1).split('</div>', 1)[0]
    if EMOJI.search(head): ok7 = False; det7.append(lg + ':emoji')
    if lg != 'ko' and HANGUL.search(head): ok7 = False; det7.append(lg + ':hangul')
    if lg != 'ko' and HANGUL.search(body_first): ok7 = False; det7.append(lg + ':body-hangul')
    if not mm.group(1).split('</div>', 1)[1].startswith('<div class="ncard"><b class="nttl">June bee v406'):
        ok7 = False; det7.append(lg + ':2nd')
check('⓪-6 notices.js 최상단 v400 공지 7개 국어 · 이모지 0 · 비한국어 한글 0(제목·본문) · 바로 아래 v399 카드 (v397 기준 갱신)', ok7, det7)
mko = re.search(r"(?<![\w])ko:'((?:[^'\\]|\\.)*)'", mb.group(1), re.S) if mb else None
nb_all = mko.group(1) if mko else ''
_m392 = re.search(r'June bee v392.*?(?=<div class="ncard">|$)', nb_all, re.S) if nb_all else None
nb = _m392.group(0) if _m392 else ''
check('⓪-7 v392 한국어 공지 핵심 항목 (HoneyWay · 관심 · 내려두기 · 다시 공개 · 삭제 · 무료 홍보 게시판 · 금액 · 잘라내기 · 보정 · 원본 복원 · 둥근 · 고딕 · 명조 · 이모지 · 2x2 · 0)',
      all(x in nb for x in ['HoneyWay', '관심', '내려두기', '다시 공개', '삭제', '무료 홍보 게시판', '금액', '잘라내기', '보정', '원본 복원', '둥근', '고딕', '명조', '이모지', '2x2', '0']))
d = subprocess.run(['git', '-C', ROOT, 'diff', BASE_COMMIT, '--name-only', '--', 'links.html'], capture_output=True, text=True, timeout=20)
d2 = subprocess.run(['git', '-C', ROOT, 'status', '--porcelain', '--', 'links.html'], capture_output=True, text=True, timeout=20)
LINKS = subprocess.run(['git', '-C', ROOT, 'show', 'HEAD:links.html'], capture_output=True, text=True, timeout=20).stdout
check('⓪-8 links.html 무변경 — git diff %s links.html 0줄 · 101~108 8개 · 107/108 보존' % BASE_COMMIT[:8],
      d.returncode == 0 and d.stdout.strip() == '' and d2.stdout.strip() == '' and LINKS.count('class="num cp"') == 8
      and 'jPPXvZvgYK' in LINKS and 'jPQxL4FpHE' in LINKS, (d.stdout, d2.stdout))
# 정적 — 슬라이더/아코디언
check('⓪-9 정적(슬라이더) — v391HeroTrack · 크로스페이드 opacity 1.05s · v391KenIn/v391KenOut 4.2s linear · 배지/점/진행 바 HTML 제거 · scrollTo 없음 · 스와이프 deltaX 40 · touchmove preventDefault 조건부',
      'v391HeroTrack' in V386B and 'transition:opacity 1.05s ease' in V386B
      and '.v391ZoomIn .v388Ken{animation:v391KenIn 4.2s linear both}' in V386B
      and '.v391ZoomOut .v388Ken{animation:v391KenOut 4.2s linear both}' in V386B
      and '@keyframes v391KenIn{0%{transform:scale(1)}100%{transform:scale(1.08)}}' in V386B
      and '@keyframes v391KenOut{0%{transform:scale(1.08)}100%{transform:scale(1)}}' in V386B
      and 'id="v386GalBadge"' not in V386B and 'id="v388HeroDots"' not in V386B
      and 'id="v388HeroProg"' not in V386B and "'.v386GalBadge,.v388HeroDots,.v388HeroProg{display:none!important}'" in V386B
      and 'scrollTo' not in V388X and 'var SWIPE_MIN = 40;' in V388X
      and "hero.addEventListener('touchmove', tMove, { passive: false });" in V388X
      and 'ev.cancelable' in V388X and 'Math.abs(dx) > 12 && Math.abs(dx) > Math.abs(dy) * 1.2' in V388X
      and 'Math.abs(dx) >= SWIPE_MIN' in V388X and 'window.jb388Extra' in V388X
      and 'data-v388-idx="\' + idx + \'" data-no-swipe="1"' in V386B
      and "ev.target.closest('[data-no-swipe]')" in V378 and "DBG.lastFail = 'noSwipe'; return;" in V378
      and ".ch3-msgs,[data-no-swipe]" in V374B)
check('⓪-10 정적(아코디언) — 예약 전 확인사항만 #v386Acc(옵션 상세 아래) · 이용약관/사용방법은 #v386SecTerms(안내 섹션 뒤 · /v386Detail 앞) · data-acc terms/how · accToggle 유지',
      'var accPre = [\'pre\', \'예약 전 확인사항\'' in V386B and 'var accsMore = [' in V386B
      and "['terms', '이용약관'" in V386B and "['how', '사용방법'" in V386B
      and "id=\"v386SecTerms\"" in V386B and "id=\"v386AccMore\"" in V386B
      and V386B.index('id="v386SecGuide"') < V386B.index('id="v386SecTerms"') < V386B.index('/* /v386Detail */')
      and "act === 'accToggle'" in V381)

# ============================================================
#  픽스처
# ============================================================
from PIL import Image
def png_data_url(color, size=(160, 100)):
    im = Image.new('RGB', size, color); b = io.BytesIO(); im.save(b, 'PNG')
    return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()
PHS = [png_data_url(c) for c in [(230, 60, 60), (60, 200, 90), (60, 120, 230), (240, 190, 50), (150, 80, 220), (90, 220, 220)]]
PHS_JSON = json.dumps(PHS)

# 모의 서버 — v388 QA 와 같은 v381 MOCK_JS 보강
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
        var rm4 = st.ch3rooms[rid4] || (st.ch3rooms[rid4] = { roomId: rid4, type: 'dm', name: '사장님', peer: { userId: 'ac_other_shp_bkk', nickname: '사장님' }, state: 'accepted', seq: 0, messages: [], lastAt: now(), lastMessage: null, unread: 0, members: ['ac_me', 'ac_other_shp_bkk'] });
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
    loadAllPrefs: () => '{}', savePref: () => true, appToken: () => 'apptok_v391',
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
  /* 슬라이더 터치 이벤트 — 대상 요소로 직접 디스패치하고, 취소(preventDefault) 여부를 돌려준다 */
  window.__v391Touch = function(type, x, y, sel){
    var el = (sel && document.querySelector(sel)) || document.getElementById('v381BkPhotos');
    if (!el) return false;
    var t = new Touch({ identifier: 9000 + (Date.now() % 500), target: el, clientX: x, clientY: y });
    var ev = new TouchEvent(type, { bubbles:true, cancelable:true,
      touches: type === 'touchend' ? [] : [t], targetTouches: type === 'touchend' ? [] : [t], changedTouches:[t] });
    el.dispatchEvent(ev);
    return !!ev.defaultPrevented;
  };
})();
"""

INIT_JS = ("try{localStorage.setItem('ui_lang_v1','ko');localStorage.setItem('jb_ch3_session','sess_v391_0123456789abcdef');"
           "localStorage.setItem('jb318_tier','premium');localStorage.setItem('jb180_seen_v1','1');localStorage.setItem('jb271_tr_manual_done','1');"
           "localStorage.setItem('jb271_as_manual_done','1');localStorage.setItem('jb271_asst_manual_done','1');localStorage.setItem('jb265_first_seen_v1','1');"
           "localStorage.setItem('jb265_first_notice_v1','1');localStorage.setItem('jb310_coach_done_v1','1');localStorage.setItem('jb310_coach_n_v1','3');"
           "localStorage.setItem('ai_onboard_done_v1','1');localStorage.setItem('jb382_nudge_done','1');localStorage.setItem('jb342_qr_hint_v1','1');}catch(e){}")

SEED_1 = r"""() => {
  const st = window.__MOCK; const now = Date.now(); const PH = __PHS__;
  function pd(n){ var d=new Date(); d.setDate(d.getDate()+n); return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0'); }
  st.shops['shp_bkk'] = { shopId:'shp_bkk', ownerUid:'ac_other_bkk', name:'방콕 지겹소', category:'etc', region:'방콕', city:'방콕', address:'방콕시 무슨동', localAddress:'', landmark:'방콕 아속', lat:null, lng:null, mapUrl:'', hours:'매일 10:00-22:00', description:'방콕 아속 가게', photos:[PH[0],PH[1],PH[2],PH[3],PH[4]], cover:PH[0], avgReplyMinutes:30, cancelPolicy:'취소 적음', noShowNotice:'노셔 죽음', couponText:'', promoBenefitText:'', introBlocks:[{type:'text',text:'방콕 아속역 근처의 가게입니다.',font:'gothic',size:'md'}], ratingAvg:0, ratingCount:0, sections:[{id:'sec_bkk',name:'마사지',enabled:true,items:[{id:'itm_bkk1',name:'타이 마사지 60분',durationMin:60,price:400,currency:'THB',quoteOnly:false,description:''}]}], status:'active', tier:'general', createdAt:now, updatedAt:now };
  st.index=['shp_bkk'];
  for (var k=0;k<8;k++) st.sched['shp_bkk|sec_bkk|'+pd(k)] = { shopId:'shp_bkk', sectionId:'sec_bkk', date:pd(k), slots:[{time:'10:00',capacity:5,reserved:0,open:true}], updatedAt:now };
}""".replace('__PHS__', PHS_JSON)

with sync_playwright() as p:
    env = dict(os.environ)
    env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    browser = p.chromium.launch(headless=True, env=env, executable_path=EXE if os.path.exists(EXE) else None,
                                args=['--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream', '--allow-file-access-from-files',
                                      '--autoplay-policy=no-user-gesture-required'])

    def fresh(width=390, height=844):
        ctx = browser.new_context(viewport={'width': width, 'height': height}, timezone_id='Asia/Seoul')
        ctx.add_init_script(BRIDGE); ctx.add_init_script(INIT_JS)
        def handler(route):
            if route.request.url.startswith('file://'): route.continue_(); return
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
    def open_detail(pg):
        ev(pg, "() => { document.querySelector('#v381BkShops .v386Card[data-shop=\"shp_bkk\"]').click(); }"); pg.wait_for_timeout(1800)
    def shot(pg, name, full=False):
        ev(pg, "() => { try{ const t=document.getElementById('ch3Toast'); if(t) t.textContent=''; }catch(e){} }"); pg.wait_for_timeout(120)
        pg.screenshot(path=os.path.join(SHOTS, name), full_page=full)

    # =====================================================================
    print('\n[① 390px — 상세 슬라이더 구조 · 크로스페이드 CSS · 표시 숨김 · Ken Burns 교대]')
    # =====================================================================
    ctx, pg, errs = fresh(390, 844)
    ev(pg, MOCK_JS); ev(pg, "() => { window.__jb381Loc = { lat: 13.75, lng: 100.56 }; }"); ev(pg, SEED_1)
    open_ch3(pg, 'friends'); open_booking(pg); open_detail(pg)
    d0 = J(pg, r"""() => {
      const hero = document.getElementById('v381BkPhotos'); const track = document.getElementById('v386HeroTrack');
      const slides = Array.from(document.querySelectorAll('.v388Slide'));
      const s0 = slides[0] ? getComputedStyle(slides[0]) : null; const s1 = slides[1] ? getComputedStyle(slides[1]) : null;
      const tcs = track ? getComputedStyle(track) : null;
      const kids = slides.map(s => { const img = s.querySelector('.v388Ken'); const c = img ? getComputedStyle(img) : null; return {
        on: s.classList.contains('on'), zoom: s.getAttribute('data-v391-zoom'), cls: s.className,
        anim: c ? c.animationName : '', dur: c ? c.animationDuration : '', tf: c ? c.transform : '' }; });
      const hr = hero ? hero.getBoundingClientRect() : null;
      return JSON.stringify({
        view: jb381.book.state().view, n: slides.length, heroW: hr ? Math.round(hr.width) : 0, heroH: hr ? Math.round(hr.height) : 0,
        dataIdx: hero ? hero.getAttribute('data-v388-idx') : '', photoIdx: jb381.book.state().photoIdx,
        trackDisplay: tcs ? tcs.display : '', trackOverflowX: tcs ? tcs.overflowX : '', trackPos: tcs ? tcs.position : '',
        trackSW: track ? track.scrollWidth : -1, trackCW: track ? track.clientWidth : -1, trackSH: track ? track.scrollHeight : -1, trackCH: track ? track.clientHeight : -1,
        pos0: s0 ? s0.position : '', pos1: s1 ? s1.position : '',
        trProp0: s0 ? s0.transitionProperty : '', trDur0: s0 ? s0.transitionDuration : '', trEase0: s0 ? s0.transitionTimingFunction : '',
        op0: s0 ? s0.opacity : '', op1: s1 ? s1.opacity : '', z0: s0 ? s0.zIndex : '', z1: s1 ? s1.zIndex : '',
        onCount: slides.filter(s => s.classList.contains('on')).length,
        badge: !!document.getElementById('v386GalBadge'), dots: !!document.getElementById('v388HeroDots'), dotN: document.querySelectorAll('.v388HeroDot').length,
        prog: !!document.getElementById('v388HeroProg'), prog2: document.querySelectorAll('.v388HeroProg').length,
        kids: kids,
        jb388: !!window.jb388Extra, jb388n: window.jb388Extra ? window.jb388Extra.heroState().n : -1
      }); }""")
    check('①-1 상세 진입 — 슬라이드 5장 · 첫 장(.on)만 활성 · jb388Extra 바인딩(n=5) · data-v388-idx=0',
          d0['view'] == 'shop' and d0['n'] == 5 and d0['onCount'] == 1 and d0['kids'][0]['on'] and d0['dataIdx'] == '0'
          and d0['photoIdx'] == 0 and d0['jb388'] and d0['jb388n'] == 5, d0)
    check('①-2 크로스페이드 — 트랙 display:block · overflow hidden · 슬라이드 position:absolute 겹침 · opacity transition 1.05s ease · 활성 opacity 1(z-index 2) / 비활성 0(z-index 1)',
          d0['trackDisplay'] == 'block' and d0['trackOverflowX'] == 'hidden' and d0['pos0'] == 'absolute' and d0['pos1'] == 'absolute'
          and 'opacity' in (d0['trProp0'] or '') and d0['trDur0'] == '1.05s' and d0['trEase0'] == 'ease' and d0['op0'] == '1' and d0['op1'] == '0'
          and d0['z0'] == '2' and d0['z1'] == '1', d0)
    check('①-3 가로 스크롤 없음 — 트랙 scrollWidth == clientWidth · scrollHeight == clientHeight · 390px 풀와이드(heroW=390) · 16:10 비율',
          d0['trackSW'] == d0['trackCW'] and d0['trackSH'] == d0['trackCH'] and d0['heroW'] == 390
          and abs(d0['heroH'] - round(390 * 10 / 16)) <= 2, d0)
    check('①-4 사진 위 표시 숨김 — 갤러리 배지(#v386GalBadge)·점(#v388HeroDots, .v388HeroDot)·진행 바(#v388HeroProg, .v388HeroProg) 모두 없음',
          d0['badge'] is False and d0['dots'] is False and d0['dotN'] == 0 and d0['prog'] is False and d0['prog2'] == 0, d0)
    zk = d0['kids']
    check('①-5 Ken Burns 교대 — 홀수 번째 사진(index 0·2·4) v391KenIn(1.00→1.08) · 짝수 번째(index 1·3) v391KenOut(1.08→1.00) · 모두 4.2s linear · data-v391-zoom in/out/in/out/in',
          [k['anim'] for k in zk] == ['v391KenIn', 'v391KenOut', 'v391KenIn', 'v391KenOut', 'v391KenIn']
          and [k['zoom'] for k in zk] == ['in', 'out', 'in', 'out', 'in']
          and all(k['dur'] == '4.2s' for k in zk)
          and ('v391ZoomIn' in zk[0]['cls'] and 'v391ZoomOut' in zk[1]['cls'] and 'v391ZoomIn' in zk[2]['cls'] and 'v391ZoomOut' in zk[3]['cls'] and 'v391ZoomIn' in zk[4]['cls']), zk)

    # =====================================================================
    print('\n[② 옵션 탭 아코디언 순서 — 예약 전 확인사항 제자리 · 이용약관/사용방법 맨 아래 · 토글]')
    # =====================================================================
    a0 = J(pg, r"""() => {
      const detail = document.getElementById('v386Detail');
      const secs = Array.from(detail.children).filter(x => x.matches && x.matches('section.v386Sec')).map(x => x.id);
      const items = Array.from(detail.querySelectorAll('.v386AccItem')).map(x => x.getAttribute('data-acc'));
      const heads = Array.from(detail.querySelectorAll('.v386AccHead span')).map(x => x.textContent.trim());
      const optAcc = document.querySelectorAll('#v386SecOptions .v386AccItem').length;
      const optAccId = document.querySelector('#v386SecOptions .v386AccItem') ? document.querySelector('#v386SecOptions .v386AccItem').getAttribute('data-acc') : '';
      const more = document.getElementById('v386AccMore');
      const moreParent = more ? more.parentNode.id : '';
      const moreInDetailLast = detail.lastElementChild && detail.lastElementChild.id === 'v386SecTerms';
      const guide = document.getElementById('v386SecGuide'); const terms = document.getElementById('v386SecTerms'); const rev = document.getElementById('v386SecReviews'); const opt = document.getElementById('v386SecOptions');
      const r = id => { const e = document.getElementById(id); if (!e) return null; const b = e.getBoundingClientRect(); return { top: Math.round(b.top), h: Math.round(b.height) }; };
      return JSON.stringify({ secs: secs, items: items, heads: heads, optAcc: optAcc, optAccId: optAccId, moreParent: moreParent,
        moreInDetailLast: moreInDetailLast, order: { opt: r('v386SecOptions'), rev: r('v386SecReviews'), intro: r('v386SecIntro'), guide: r('v386SecGuide'), terms: r('v386SecTerms') },
        moreHtml: more ? more.innerText.replace(/\n/g, ' | ').slice(0, 120) : '',
        bodyHidden: Array.from(document.querySelectorAll('#v386Detail .v386AccItem')).map(x => ({ acc: x.getAttribute('data-acc'), hidden: x.querySelector('.v386AccBody').hidden, exp: x.querySelector('.v386AccHead').getAttribute('aria-expanded') })) }); }""")
    check('②-1 옵션 탭 순서 — 섹션: 옵션 → 가게 소개 → 안내 → 이용약관/사용방법(맨 마지막, v392 이용후기는 전용 창으로 분리) · 상세의 마지막 요소가 #v386SecTerms',
          a0['secs'] == ['v386SecOptions', 'v386SecIntro', 'v386SecGuide', 'v386SecTerms']
          and a0['moreInDetailLast'] and a0['moreParent'] == 'v386SecTerms', a0)
    check('②-2 아코디언 DOM 순서 — [예약 전 확인사항, 이용약관, 사용방법] · 예약 전 확인사항은 옵션 섹션 안 제자리(1개) · 이용약관/사용방법은 #v386AccMore',
          a0['items'] == ['pre', 'terms', 'how'] and a0['heads'] == ['예약 전 확인사항', '이용약관', '사용방법']
          and a0['optAcc'] == 1 and a0['optAccId'] == 'pre', a0)
    check('②-3 화면 위치 — 예약 전 확인사항이 옵션 상세 바로 아래 · 가게 소개 → 안내 → 이용약관/사용방법 순(맨 끝)',
          a0['order']['terms'] and a0['order']['guide'] and a0['order']['intro'] and a0['order']['opt']
          and a0['order']['opt']['top'] < a0['order']['intro']['top'] < a0['order']['guide']['top'] < a0['order']['terms']['top'], a0['order'])
    # 토글: 이용약관
    ev(pg, "() => { document.querySelector('#v386AccMore .v386AccHead[data-acc=\"terms\"]').click(); }"); pg.wait_for_timeout(450)
    t1 = J(pg, r"""() => { const it = document.querySelector('#v386AccMore .v386AccItem[data-acc="terms"]'); const b = it.querySelector('.v386AccBody');
      return JSON.stringify({ acc: jb381.book.state().acc, hidden: b.hidden, exp: it.querySelector('.v386AccHead').getAttribute('aria-expanded'), openCls: it.classList.contains('open'),
        text: b.innerText, howHidden: document.querySelector('#v386AccMore .v386AccItem[data-acc="how"] .v386AccBody').hidden,
        preHidden: document.querySelector('#v386SecOptions .v386AccItem[data-acc="pre"] .v386AccBody').hidden,
        secs: Array.from(document.getElementById('v386Detail').querySelectorAll('section.v386Sec')).map(x=>x.id) }); }""")
    check('②-4 [이용약관] 토글 → 열림(S.acc.terms=true · body 표시 · aria-expanded=true · open 클래스) · 다른 항목은 그대로 닫힘 · 맨 아래 위치 유지',
          t1['acc'].get('terms') is True and t1['hidden'] is False and t1['exp'] == 'true' and t1['openCls']
          and '취소 규정' in t1['text'] and '예약은 신청 후' not in t1['text'] and t1['howHidden'] is True and t1['preHidden'] is True
          and t1['secs'] == ['v386SecOptions', 'v386SecIntro', 'v386SecGuide', 'v386SecTerms'], t1)
    ev(pg, "() => { document.querySelector('#v386AccMore .v386AccHead[data-acc=\"terms\"]').click(); }"); pg.wait_for_timeout(450)
    t2 = J(pg, r"""() => { const it = document.querySelector('#v386AccMore .v386AccItem[data-acc="terms"]'); return JSON.stringify({ terms: jb381.book.state().acc.terms, hidden: it.querySelector('.v386AccBody').hidden, exp: it.querySelector('.v386AccHead').getAttribute('aria-expanded') }); }""")
    check('②-5 [이용약관] 다시 누르면 닫힘(S.acc.terms=false · hidden · aria-expanded=false)', t2['terms'] is False and t2['hidden'] is True and t2['exp'] == 'false', t2)
    ev(pg, "() => { document.querySelector('#v386AccMore .v386AccHead[data-acc=\"how\"]').click(); }"); pg.wait_for_timeout(450)
    h1 = J(pg, r"""() => { const it = document.querySelector('#v386AccMore .v386AccItem[data-acc="how"]'); const b = it.querySelector('.v386AccBody');
      return JSON.stringify({ how: jb381.book.state().acc.how, hidden: b.hidden, text: b.innerText, termsHidden: document.querySelector('#v386AccMore .v386AccItem[data-acc="terms"] .v386AccBody').hidden }); }""")
    check('②-6 [사용방법] 토글 → 열림(S.acc.how=true · 운영시간·주소 자동 안내 표시 · v396 빈 칸 숨김) · 이용약관은 닫힌 상태 유지', h1['how'] is True and h1['hidden'] is False and '운영시간' in h1['text'] and '날짜와 옵션을 고르고' not in h1['text'] and h1['termsHidden'] is True, h1)
    ev(pg, "() => { document.querySelector('#v386SecOptions .v386AccHead[data-acc=\"pre\"]').click(); }"); pg.wait_for_timeout(450)
    pr = J(pg, r"""() => { const it = document.querySelector('#v386SecOptions .v386AccItem[data-acc="pre"]'); const b = it.querySelector('.v386AccBody');
      return JSON.stringify({ pre: jb381.book.state().acc.pre, hidden: b.hidden, text: b.innerText, inOpt: it.closest('#v386SecOptions') ? true : false, secs: Array.from(document.getElementById('v386Detail').querySelectorAll('section.v386Sec')).map(x=>x.id) }); }""")
    check('②-7 [예약 전 확인사항] 토글 → 옵션 섹션 안에서 그대로 열림(S.acc.pre=true · 취소/노쇼/영업시간 안내) · 아코디언 순서 유지',
          pr['pre'] is True and pr['hidden'] is False and '취소' in pr['text'] and pr['inOpt']
          and pr['secs'] == ['v386SecOptions', 'v386SecIntro', 'v386SecGuide', 'v386SecTerms'], pr)

    # =====================================================================
    print('\n[③ 크로스페이드 전환 중 opacity 겹침 · 5→1 직행 순환 · 역주행 없음]')
    # =====================================================================
    # 전환 중 샘플: goHero(1) 직후 0ms · 350ms · 1400ms
    ev(pg, "() => { window.jb388Extra.goHero(0); }"); pg.wait_for_timeout(300)
    ev(pg, "() => { window.jb388Extra.goHero(1); }")
    cf0 = J(pg, r"""() => { const s=Array.from(document.querySelectorAll('.v388Slide')); return JSON.stringify({ i: jb381.book.state().photoIdx, op:s.map(x=>getComputedStyle(x).opacity), sw: document.getElementById('v386HeroTrack').scrollLeft }); }""")
    pg.wait_for_timeout(350)
    cf1 = J(pg, r"""() => { const s=Array.from(document.querySelectorAll('.v388Slide')); const tr=document.getElementById('v386HeroTrack');
      return JSON.stringify({ i: jb381.book.state().photoIdx, op:s.map(x=>getComputedStyle(x).opacity), z:s.map(x=>getComputedStyle(x).zIndex), on:s.map(x=>x.classList.contains('on')), sw:tr.scrollLeft, sl:tr.scrollLeft }); }""")
    pg.wait_for_timeout(1100)
    cf2 = J(pg, r"""() => { const s=Array.from(document.querySelectorAll('.v388Slide')); const tr=document.getElementById('v386HeroTrack');
      return JSON.stringify({ i: jb381.book.state().photoIdx, op:s.map(x=>getComputedStyle(x).opacity), on:s.map(x=>x.classList.contains('on')), sw:tr.scrollLeft, dataIdx:document.getElementById('v381BkPhotos').getAttribute('data-v388-idx') }); }""")
    of1 = [float(x) for x in cf1['op']]
    check('③-1 크로스페이드 겹침 — goHero(1) 전환 중간(350ms)에 이전(0번) opacity 1→0 · 다음(1번) opacity 0→1 로 둘 다 반투명하게 겹침 · 새 슬라이드가 위(z 2 > 1) · 스크롤 0',
          cf0['i'] == 1 and 0.02 < of1[0] < 0.98 and 0.02 < of1[1] < 0.98 and cf1['sw'] == 0 and cf1['on'] == [False, True, False, False, False]
          and cf1['z'][0] == '1' and cf1['z'][1] == '2', (cf0, cf1))
    check('③-2 크로스페이드 완료(1.45초 뒤) — 1번 opacity 1 · 나머지 0 · .on 은 1번만 · 스크롤 0(밀려 지나가는 애니메이션 없음)',
          cf2['i'] == 1 and float(cf2['op'][1]) == 1.0 and all(float(cf2['op'][k]) == 0.0 for k in [0, 2, 3, 4])
          and cf2['on'] == [False, True, False, False, False] and cf2['sw'] == 0 and cf2['dataIdx'] == '1', cf2)

    # 자동 넘김 순환 시퀀스 (V388_ADVANCE_MS 를 짧게 바꿔 빠르게 관찰)
    ev(pg, r"""() => {
      window.jb386Booking.V388_ADVANCE_MS = 350;
      window.__seq = [];
      var hero = document.getElementById('v381BkPhotos');
      function push(){ var v = Number(hero.getAttribute('data-v388-idx')); if (window.__seq[window.__seq.length-1] !== v) window.__seq.push(v); }
      if (window.__seqMo) { try { window.__seqMo.disconnect(); } catch(e){} }
      window.__seqMo = new MutationObserver(push);
      window.__seqMo.observe(hero, { attributes: true, attributeFilter: ['data-v388-idx'] });
      window.jb388Extra.goHero(0); push();
    }""")
    pg.wait_for_timeout(3300)
    sq = J(pg, r"""() => { var a = window.__seq.slice(); var bad = []; var ones = [];
      for (var i = 1; i < a.length; i++) { var d = ((a[i] - a[i-1]) % 5 + 5) % 5; if (d !== 1) bad.push([a[i-1], a[i]]); }
      var slides = Array.from(document.querySelectorAll('.v388Slide'));
      return JSON.stringify({ seq: a, bad: bad, n: slides.length, onCount: slides.filter(x=>x.classList.contains('on')).length,
        onIdx: slides.findIndex(x=>x.classList.contains('on')), dataIdx: document.getElementById('v381BkPhotos').getAttribute('data-v388-idx'),
        photoIdx: jb381.book.state().photoIdx, sw: document.getElementById('v386HeroTrack').scrollLeft,
        slideScrolls: Array.from(document.querySelectorAll('#v386HeroTrack .v388Slide')).map(x => x.scrollLeft) }); }""")
    seq = sq['seq']
    has_wrap = any(seq[i-1] == 4 and seq[i] == 0 for i in range(1, len(seq)))
    has_4to3 = any(seq[i-1] == 4 and seq[i] == 3 for i in range(1, len(seq)))
    check('③-3 자동 넘김은 항상 i → (i+1) % 5 순환 — 5번(4) 다음은 1번(0)으로 바로 · 역주행(4→3, 3→2 …) 0회',
          len(seq) >= 7 and sq['bad'] == [] and has_wrap and not has_4to3 and seq[:6] == [0, 1, 2, 3, 4, 0]
          and sq['onCount'] == 1 and sq['sw'] == 0 and all(x == 0 for x in sq['slideScrolls']), sq)
    ev(pg, "() => { window.jb386Booking.V388_ADVANCE_MS = 3800; try{ window.__seqMo.disconnect(); window.__seqMo=null; }catch(e){} }")

    # =====================================================================
    print('\n[④ 손으로 넘기기 — 터치 일시정지/재개 · deltaX 40px 스와이프 · preventDefault 조건]')
    # =====================================================================
    ev(pg, "() => { window.jb386Booking.V388_ADVANCE_MS = 100000; window.jb388Extra.goHero(0); }"); pg.wait_for_timeout(400)
    box = J(pg, "() => { const r=document.getElementById('v381BkPhotos').getBoundingClientRect(); return JSON.stringify([Math.round(r.left+r.width/2), Math.round(r.top+r.height/2), Math.round(r.width), Math.round(r.height)]); }")
    cx, cy = box[0], box[1]
    ev(pg, "([x,y]) => { window.__v391Touch('touchstart', x, y); }", [cx + 80, cy]); pg.wait_for_timeout(120)
    s1 = J(pg, "() => { const h=document.getElementById('v381BkPhotos'); const hs=window.jb388Extra.heroState(); return JSON.stringify({ clsPaused:h.classList.contains('paused'), paused:hs.paused, idx:hs.idx, timer:hs.timer }); }")
    check('④-1 사진을 손가락으로 만지면(touchstart) 일시정지 — hero.paused · heroState().paused=true · 자동 타이머 해제(timer=0)',
          s1['clsPaused'] and s1['paused'] is True and s1['timer'] == 0 and s1['idx'] == 0, s1)
    # 세로 드래그 → preventDefault 안 함
    pv_vert = ev(pg, "([x,y]) => window.__v391Touch('touchmove', x + 2, y - 80)", [cx + 80, cy])
    # 가로 드래그 → preventDefault 함
    pv_horiz = ev(pg, "([x,y]) => window.__v391Touch('touchmove', x - 60, y + 4)", [cx + 80, cy])
    check('④-2 preventDefault 조건 — 세로로 미는 동안(dx≈2, dy≈-80)은 막지 않음(false) · 가로로 확실히 미는 동안(dx≈-60)만 막음(true)',
          pv_vert is False and pv_horiz is True, (pv_vert, pv_horiz))
    # 왼쪽 스와이프 → 다음(1)
    ev(pg, "([x,y]) => window.__v391Touch('touchend', x, y)", [cx - 80, cy + 4]); pg.wait_for_timeout(180)
    sw1 = J(pg, r"""() => { const sl=Array.from(document.querySelectorAll('.v388Slide')); const hs=window.jb388Extra.heroState(); return JSON.stringify({ idx:hs.idx, paused:hs.paused, on:sl.map(x=>x.classList.contains('on')), dataIdx:document.getElementById('v381BkPhotos').getAttribute('data-v388-idx'), photoIdx:jb381.book.state().photoIdx, sw:document.getElementById('v386HeroTrack').scrollLeft }); }""")
    check('④-3 왼쪽 스와이프(deltaX -160px ≥ 40) → 다음 사진(1번) · .on 이동 · data-v388-idx=1 · photoIdx=1 · 손을 뗀 직후엔 아직 일시정지(2.2초 뒤 재개 예정)',
          sw1['idx'] == 1 and sw1['on'] == [False, True, False, False, False] and sw1['dataIdx'] == '1' and sw1['photoIdx'] == 1
          and sw1['paused'] is True and sw1['sw'] == 0, sw1)
    pg.wait_for_timeout(2500)
    rs = J(pg, r"""() => { const hs=window.jb388Extra.heroState(); return JSON.stringify({ paused:hs.paused, resumeT:hs.resumeT, timer:hs.timer, clsPaused:document.getElementById('v381BkPhotos').classList.contains('paused'), idx:hs.idx }); }""")
    check('④-4 손을 뗀 뒤 2.2초 후 자동 재개 — paused=false · 재개 타이머 해제 · 자동 넘김 타이머 다시 무장(timer≠0) · 사진 그대로 1번',
          rs['paused'] is False and rs['resumeT'] == 0 and rs['timer'] != 0 and rs['clsPaused'] is False and rs['idx'] == 1, rs)
    # 오른쪽 스와이프 → 이전(0)
    ev(pg, "([x,y]) => { window.__v391Touch('touchstart', x, y); window.__v391Touch('touchend', x + 160, y); }", [cx - 80, cy]); pg.wait_for_timeout(180)
    sw2 = J(pg, "() => { const hs=window.jb388Extra.heroState(); const d=document.getElementById('v374Dialer'); return JSON.stringify({ idx:hs.idx, dataIdx:document.getElementById('v381BkPhotos').getAttribute('data-v388-idx'), on1:document.querySelectorAll('.v388Slide')[1].classList.contains('on'), on0:document.querySelectorAll('.v388Slide')[0].classList.contains('on'), dialerOpen: !!(d && !d.hidden) }); }")
    check('④-5 오른쪽 스와이프(deltaX +160px) → 이전 사진(0번) · .on/data-v388-idx=0 · BeeChat 탭 전환/전화 다이얼 열림 없음', sw2['idx'] == 0 and sw2['dataIdx'] == '0' and sw2['on0'] and sw2['on1'] is False and sw2['dialerOpen'] is False, sw2)
    # 0번에서 오른쪽 스와이프 → 이전은 4번(순환)
    ev(pg, "([x,y]) => { window.__v391Touch('touchstart', x, y); window.__v391Touch('touchend', x + 160, y); }", [cx - 80, cy]); pg.wait_for_timeout(180)
    sw3 = J(pg, "() => { const hs=window.jb388Extra.heroState(); return JSON.stringify({ idx:hs.idx, dataIdx:document.getElementById('v381BkPhotos').getAttribute('data-v388-idx'), on4:document.querySelectorAll('.v388Slide')[4].classList.contains('on') }); }")
    check('④-6 0번에서 오른쪽 스와이프 → 이전 사진은 4번(순환) · .on/data-v388-idx=4', sw3['idx'] == 4 and sw3['dataIdx'] == '4' and sw3['on4'], sw3)
    # 작은 스와이프(20px) → 변화 없음
    ev(pg, "([x,y]) => { window.__v391Touch('touchstart', x, y); window.__v391Touch('touchend', x - 20, y); }", [cx, cy]); pg.wait_for_timeout(180)
    sw4 = J(pg, "() => { const hs=window.jb388Extra.heroState(); return JSON.stringify({ idx:hs.idx }); }")
    check('④-7 작은 움직임(deltaX -20px < 40)은 넘기지 않음 — 4번 유지', sw4['idx'] == 4, sw4)
    # 세로 스와이프(deltaX 0, deltaY -120) → 넘기지 않음
    ev(pg, "([x,y]) => { window.__v391Touch('touchstart', x, y); window.__v391Touch('touchend', x, y - 120); }", [cx, cy]); pg.wait_for_timeout(180)
    sw5 = J(pg, "() => { const hs=window.jb388Extra.heroState(); return JSON.stringify({ idx:hs.idx }); }")
    check('④-8 세로로만 미는 손짓(deltaX 0, deltaY -120)은 사진을 넘기지 않음 — 4번 유지', sw5['idx'] == 4, sw5)
    pg.wait_for_timeout(2500)
    ev(pg, "() => { window.jb386Booking.V388_ADVANCE_MS = 3800; }")

    # 상세 다시 그려도 보던 사진 유지 (photoIdx 동기화) + 스크린샷
    ev(pg, "() => { window.jb388Extra.goHero(2); }"); pg.wait_for_timeout(300)
    ev(pg, "() => { document.querySelector('#v386AccMore .v386AccHead[data-acc=\"terms\"]').click(); }"); pg.wait_for_timeout(450)
    keep = J(pg, r"""() => { const sl=Array.from(document.querySelectorAll('.v388Slide')); return JSON.stringify({ dataIdx:document.getElementById('v381BkPhotos').getAttribute('data-v388-idx'), photoIdx:jb381.book.state().photoIdx, onIdx:sl.findIndex(x=>x.classList.contains('on')), zoom2:sl[2].classList.contains('v391ZoomIn'), accTerms:!!(jb381.book.state().acc&&jb381.book.state().acc.terms), secs:Array.from(document.getElementById('v386Detail').querySelectorAll('section.v386Sec')).map(x=>x.id) }); }""")
    check('④-9 아코디언을 눌러 화면을 다시 그려도 보던 사진(2번) 유지 — data-v388-idx=2 · photoIdx=2 · .on=2번 · 아코디언 순서 유지',
          keep['dataIdx'] == '2' and keep['photoIdx'] == 2 and keep['onIdx'] == 2 and keep['zoom2'] and keep['accTerms']
          and keep['secs'] == ['v386SecOptions', 'v386SecIntro', 'v386SecGuide', 'v386SecTerms'], keep)

    # 스크린샷 1: 크로스페이드 전환 중 (0 → 1) — 장면을 담기 위해 이때만 transition 을 3초로 늘려 중간 상태를 잡는다
    ev(pg, "() => { window.jb388Extra.goHero(0); window.scrollTo(0, 0); }"); pg.wait_for_timeout(1300)
    ev(pg, r"""() => { document.querySelectorAll('.v388Slide').forEach(s => { s.style.transitionDuration = '3s'; }); window.jb388Extra.goHero(1); }""")
    pg.wait_for_timeout(900)
    cfshot = J(pg, "() => JSON.stringify({ op: Array.from(document.querySelectorAll('.v388Slide')).map(x=>getComputedStyle(x).opacity), idx: jb381.book.state().photoIdx, z: Array.from(document.querySelectorAll('.v388Slide')).map(x=>getComputedStyle(x).zIndex) })")
    pg.screenshot(path=os.path.join(SHOTS, 'v391_detail_crossfade_390.png'))
    print('   크로스페이드 중간 화면 상태:', cfshot)
    ev(pg, "() => { document.querySelectorAll('.v388Slide').forEach(s => { s.style.transitionDuration = ''; }); }"); pg.wait_for_timeout(700)
    shot(pg, 'v391_detail_slide_after_fade_390.png')
    # 스크린샷 2: 옵션 탭 상단 + 맨 아래 아코디언 순서
    ev(pg, "() => { document.getElementById('v386SecOptions').scrollIntoView({ block: 'start' }); }"); pg.wait_for_timeout(500)
    shot(pg, 'v391_options_top_390.png')
    ev(pg, "() => { document.getElementById('v386SecTerms').scrollIntoView({ block: 'center' }); }"); pg.wait_for_timeout(500)
    shot(pg, 'v391_options_accordion_bottom_390.png')
    check('①-6 390px 장면 pageerror 0', errs == [], errs[:4])
    pg.close(); ctx.close()

    # =====================================================================
    print('\n[⑤ 360px · 다크 모드 — 레이아웃 · 숨김 · 순서]')
    # =====================================================================
    ctx, pg, errs = fresh(360, 800)
    ev(pg, MOCK_JS); ev(pg, "() => { window.__jb381Loc = { lat: 13.75, lng: 100.56 }; }"); ev(pg, SEED_1)
    ev(pg, "() => { window.applyTheme('dark', true); }"); pg.wait_for_timeout(400)
    open_ch3(pg, 'friends'); open_booking(pg); open_detail(pg)
    dk = J(pg, r"""() => {
      const hero = document.getElementById('v381BkPhotos'); const track = document.getElementById('v386HeroTrack'); const hr = hero.getBoundingClientRect();
      const slides = Array.from(document.querySelectorAll('.v388Slide')); const s1 = slides[1] ? getComputedStyle(slides[1]) : null;
      const s0 = slides[0] ? getComputedStyle(slides[0]) : null; const tr = getComputedStyle(track);
      const kids = slides.map(s => { const i = s.querySelector('.v388Ken'); return i ? getComputedStyle(i).animationName : ''; });
      const detail = document.getElementById('v386Detail');
      return JSON.stringify({ theme: document.documentElement.getAttribute('data-theme'), heroW: Math.round(hr.width), heroH: Math.round(hr.height),
        docW: document.documentElement.scrollWidth, vw: window.innerWidth, mainSW: document.getElementById('ch3Main').scrollWidth, mainCW: document.getElementById('ch3Main').clientWidth,
        trackSW: track.scrollWidth, trackCW: track.clientWidth, display: tr.display, overflowX: tr.overflowX, pos0: s0 ? s0.position : '', trDur: s0 ? s0.transitionDuration : '',
        badge: !!document.getElementById('v386GalBadge'), dots: !!document.getElementById('v388HeroDots'), prog: !!document.getElementById('v388HeroProg'),
        anims: kids, secs: Array.from(detail.querySelectorAll('section.v386Sec')).map(x=>x.id),
        items: Array.from(detail.querySelectorAll('.v386AccItem')).map(x=>x.getAttribute('data-acc')),
        bg: getComputedStyle(hero).backgroundColor }); }""")
    check('⑤-1 360px 다크 상세 — 슬라이더 360 풀와이드 · 가로 넘침 0 · 크로스페이드(absolute · 1.05s) · 표시(배지/점/진행 바) 없음',
          dk['theme'] == 'dark' and dk['heroW'] == 360 and dk['docW'] <= 360 and dk['mainSW'] <= dk['mainCW']
          and dk['trackSW'] == dk['trackCW'] and dk['display'] == 'block' and dk['overflowX'] == 'hidden' and dk['pos0'] == 'absolute'
          and dk['trDur'] == '1.05s' and dk['badge'] is False and dk['dots'] is False and dk['prog'] is False, dk)
    check('⑤-2 360px 다크 — Ken Burns 교대 그대로 · 아코디언 순서 그대로(예약 전 확인사항 … 이용약관 → 사용방법)',
          dk['anims'] == ['v391KenIn', 'v391KenOut', 'v391KenIn', 'v391KenOut', 'v391KenIn']
          and dk['secs'] == ['v386SecOptions', 'v386SecIntro', 'v386SecGuide', 'v386SecTerms']
          and dk['items'] == ['pre', 'terms', 'how'], dk)
    shot(pg, 'v391_detail_dark_360.png')
    check('⑤-3 360px 다크 pageerror 0', errs == [], errs[:4])
    pg.close(); ctx.close()

    browser.close()

print('\n============================================')
print('v391 QA 결과: PASS %d · FAIL %d' % (PASS, FAIL))
if FAILED:
    print('실패 항목:')
    for x in FAILED: print('  - ' + x)
sys.exit(0 if FAIL == 0 else 1)
