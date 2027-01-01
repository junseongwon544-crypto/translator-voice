#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v435 QA — 170번 Kotlin 공항 지오펜스 네이티브 연동 + 172번 메일 [공유] 예약 확인서 우선 분기
  ⓪ 정적 — AirportGeofenceManager/Receiver/Notifier · AndroidManifest(ACCESS_BACKGROUND_LOCATION · receiver)
            MainActivity(dispatchAirportExit · setAirportGeofenceEnabled · enableAirportGeofenceWithPrompt · pollSharedMail ·
                         172번이 v279 보다 먼저 · isBookingConfirmationMail 패턴 · REQ_AIRPORT_FG/BG)
            build.gradle(play-services-location · 435 / 1.0.236) · v435-shared-mail.js ES5 · v435 로더 · 미러 SHA · v435 공지 7개 국어
  ① 런타임 — jbSharedMail.parse/onReceive (호텔·항공·투어·취소·무료취소 S01·PII 마스킹 · 시트 · 복사 · 7개 국어)
            jbAirportTaxi 토글 ↔ AndroidBridge 글루 · onAirportExit(JSON) · pollSharedMail · 권한 안내 한 줄 · 콘솔 오류 0
Run: LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v435_geofence_sharedmail_qa.py
"""
import hashlib, json, os, re, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
JAVA = os.path.join(ROOT, 'android/app/src/main/java/com/junseongwon/translatorvoice')
MA = os.path.join(JAVA, 'MainActivity.kt')
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
sys.path.insert(0, HERE)

PASS = 0; FAIL = 0; FAILS = []
def check(name, cond, detail=''):
    global PASS, FAIL
    if cond: PASS += 1; print('  OK   ' + name)
    else:
        FAIL += 1; FAILS.append(name); print('  FAIL ' + name + ('  >> ' + str(detail)[:1200] if detail != '' else ''))
def rd(p): return open(p, encoding='utf-8').read()
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()
def J(pg, js):
    t = js.lstrip()
    if re.match(r'^(\([A-Za-z]*\)|[A-Za-z_]+)\s*=>', t):
        return json.loads(pg.evaluate("() => JSON.stringify((" + js + ")())"))
    return json.loads(pg.evaluate("() => JSON.stringify(" + js + ")"))

# ============================================================================
#  ⓪ 정적
# ============================================================================
print('\n[⓪ 정적 — 170 Kotlin · 172 공유 메일 분기 · 매니페스트 · 로더 · 미러 SHA · v435 공지]')
ma = rd(MA)
fam = rd(os.path.join(JAVA, 'AirportGeofenceManager.kt'))
frc = rd(os.path.join(JAVA, 'AirportGeofenceReceiver.kt'))
fnt = rd(os.path.join(JAVA, 'AirportExitNotifier.kt'))
man = rd(os.path.join(ROOT, 'android/app/src/main/AndroidManifest.xml'))
gradle = rd(os.path.join(ROOT, 'android/app/build.gradle.kts'))
mod = rd(os.path.join(ROOT, 'modules/v435-shared-mail.js'))
v433 = rd(os.path.join(ROOT, 'modules/v433-airport-taxi.js'))
gems = rd(os.path.join(ROOT, 'modules/v347-gems.js'))
html = rd(INDEX)
nt = rd(os.path.join(ROOT, 'modules/notices.js'))
v431 = rd(os.path.join(ROOT, 'modules/v431-polish.js'))
v318 = rd(os.path.join(ROOT, 'modules/v318-stereo-tier.js'))
themes = rd(os.path.join(ROOT, 'android/app/src/main/res/values/themes.xml'))

check('⓪-1 AirportGeofenceManager.kt — GeofencingClient · GEOFENCE_TRANSITION_EXIT(v437 ENTER+EXIT) · setInitialTrigger(0) · NEVER_EXPIRE · 450m(v437) · FLAG_MUTABLE · 17개 공항 · register/unregister/onEnabledChanged',
      all(x in fam for x in ['LocationServices.getGeofencingClient', 'Geofence.GEOFENCE_TRANSITION_EXIT', '.setInitialTrigger(0)',
                             'Geofence.NEVER_EXPIRE', 'RADIUS_M = 450f', 'PendingIntent.FLAG_MUTABLE', 'fun register(', 'fun unregister(',
                             'fun onEnabledChanged(', 'fun hasForegroundLocation(', 'fun hasBackgroundLocation('])
      and all(('"' + c + '"') in fam for c in ['ICN', 'GMP', 'PUS', 'CJU', 'BKK', 'DMK', 'HKT', 'CNX', 'NRT', 'HND', 'KIX', 'SGN', 'HAN', 'DAD', 'PVG', 'SZX', 'HKG'])
      and 'ACCESS_FINE_LOCATION' in fam and 'ACCESS_BACKGROUND_LOCATION' in fam)
check('⓪-2 AirportGeofenceReceiver.kt — BroadcastReceiver · GeofencingEvent.fromIntent · EXIT 만 · [A-Z]{3} 검증 · dispatchAirportExit → 없으면 AirportExitNotifier.notify',
      all(x in frc for x in ['class AirportGeofenceReceiver : BroadcastReceiver()', 'GeofencingEvent.fromIntent', 'Geofence.GEOFENCE_TRANSITION_EXIT',
                             'Regex("^[A-Z]{3}$")', 'MainActivity.instance?.dispatchAirportExit', 'AirportExitNotifier.notify']))
check('⓪-3 AirportExitNotifier.kt — 채널 airport_taxi · EXTRA_CODE · MainActivity 열기 · POST_NOTIFICATIONS 가드',
      all(x in fnt for x in ['CHANNEL_ID = "airport_taxi"', 'EXTRA_CODE = "jb_airport_exit_code"', 'NotificationChannel', 'getActivity(', 'POST_NOTIFICATIONS']))
langs = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
miss_txt = []
for m in re.finditer(r'"(\w\w)" to arrayOf\(', fam):
    lg = m.group(1)
for lg in langs:
    if ('"%s" to arrayOf(' % lg) not in fam: miss_txt.append(lg)
check('⓪-4 AirportGeofenceTexts — 위치 권한 안내 7개 국어(ko/en/ja/zh/th/vi/es) 각 6문장 · 제목/전면/배경/허용/취소/거부',
      not miss_txt and all(x in fam for x in ['fun title(', 'fun foreground(', 'fun background(', 'fun ok(', 'fun cancel(', 'fun denied(']),
      miss_txt)
check('⓪-5 AndroidManifest — ACCESS_BACKGROUND_LOCATION · ACCESS_FINE_LOCATION · AirportGeofenceReceiver exported=false · ACTION_SEND text/plain 유지',
      'android.permission.ACCESS_BACKGROUND_LOCATION' in man and 'android.permission.ACCESS_FINE_LOCATION' in man
      and 'android:name=".AirportGeofenceReceiver"' in man and 'android:exported="false"' in man
      and 'android.intent.action.SEND' in man and 'android:mimeType="text/plain"' in man)
check('⓪-6 MainActivity 170 — instance · dispatchAirportExit · window.jbAirportTaxi.onAirportExit · pendingAirportExit(pendingAirportExit.isNotEmpty → onPageFinished) · onNewIntent extra',
      all(x in ma for x in ['@JvmStatic var instance: MainActivity? = null', 'fun dispatchAirportExit(code: String, lat: Double?, lng: Double?): Boolean',
                             'window.jbAirportTaxi && typeof window.jbAirportTaxi.onAirportExit', 'private var pendingAirportExit',
                             'if (pendingAirportExit.isNotEmpty()) ui.postDelayed({ deliverAirportExit() }, 650)', 'airportExitFromIntent(intent)',
                             'AirportExitNotifier.EXTRA_CODE'])
      and 'if (instance === this) instance = null' in ma)
check('⓪-7 MainActivity 170 권한 — 앱 시작 시 강제 안내 없음 · enableAirportGeofenceWithPrompt(7개 국어 AlertDialog) · ACCESS_FINE_LOCATION → ACCESS_BACKGROUND_LOCATION 순차 요청 · REQ_AIRPORT_FG/BG 처리',
      all(x in ma for x in ['REQ_AIRPORT_FG = 5301', 'REQ_AIRPORT_BG = 5302', 'fun setAirportGeofenceEnabled(on: Boolean): Boolean',
                             'fun enableAirportGeofenceWithPrompt(): Boolean', 'private fun askAirportGeofencePermission()',
                             'private fun afterAirportForegroundGranted()', 'AlertDialog.Builder(this)', 'AirportGeofenceTexts.title(lang)',
                             'AirportGeofenceTexts.foreground(lang)', 'AirportGeofenceTexts.background(lang)',
                             'Manifest.permission.ACCESS_BACKGROUND_LOCATION', 'REQ_AIRPORT_FG ->', 'REQ_AIRPORT_BG ->',
                             'private fun airportGeofenceBoot()', 'private fun airportLang435()'])
      and 'hasForegroundLocation(this)) AirportGeofenceManager.register(this)' in ma)
check('⓪-8 MainActivity 172 — isBookingConfirmationMail 이 v279 extractAnyUrl 보다 먼저 · window.jbSharedMail.onReceive(JSONObject.quote) · retry 700ms · pollSharedMail 큐',
      'if (isBookingConfirmationMail(mailText)) {' in ma
      and ma.index('if (isBookingConfirmationMail(mailText)) {') < ma.index('val anyUrl = extractAnyUrl(text)')
      and all(x in ma for x in ['window.jbSharedMail && typeof window.jbSharedMail.onReceive', 'JSONObject.quote(text)', 'ui.postDelayed({ deliverSharedMail() }, 700)',
                                 'fun pollSharedMail(): String', '@Volatile private var queuedSharedMail', 'intent.getStringExtra(Intent.EXTRA_SUBJECT)'])
      and all(x in ma for x in ['agoda', 'trip.com', 'booking.com', 'klook', '항공편', '호텔', '예약번호', '체크인', '무료취소', 'confirmation number', 'itinerary'])
      and 'if (pendingSharedMail.isNotEmpty()) ui.postDelayed({ deliverSharedMail() }, 650)' in ma)
check('⓪-9 build.gradle.kts — play-services-location:21.3.0 · versionCode 437 · versionName "1.0.236"',
      'com.google.android.gms:play-services-location:21.3.0' in gradle and re.search(r'versionCode\s*=\s*437\b', gradle) is not None
      and 'versionName = "1.0.237"' in gradle)
check('⓪-10 버전 1.0.237 / 436 — index 푸터 2곳 · V265_VERSION · index ≤ 4,290,000 B (%d B)' % os.path.getsize(INDEX),
      html.count('June bee Version 1.0.237') == 2 and "var V265_VERSION = '1.0.' + '237', V265_VERSION_CODE = 437;" in html
      and os.path.getsize(INDEX) < 4290000)

bad_es5 = []
try:
    import esprima
    for f in ['modules/v435-shared-mail.js', 'modules/v433-airport-taxi.js', 'modules/v347-gems.js', 'modules/notices.js']:
        try: esprima.parseScript(rd(os.path.join(ROOT, f)))
        except Exception as e: bad_es5.append(f + ':' + str(e)[:90])
except ImportError:
    bad_es5.append('esprima missing')
check('⓪-11 esprima ES5 — v435-shared-mail.js · v433-airport-taxi.js · v347-gems.js · notices.js 파싱 통과', not bad_es5, bad_es5[:3])

check('⓪-12 v347-gems 로더 — v433-loader(원문 유지) 뒤에 v435-loader · v435-shared-mail.js 불러옴 · index.html 에 v435 인라인 0',
      "var files = ['v433-airport-taxi.js', 'v433-anim.js'];" in gems and "(function v435Loader()" in gems
      and "var files = ['v435-shared-mail.js'];" in gems and gems.find('v433-loader') < gems.find('v435-loader')
      and 'v435-shared-mail.js' not in html and 'v435Loader' not in html)
check('⓪-13 v433-airport-taxi.js — setEnabled() 에서 window.jb435GeofenceToggle(!!on) 호출(네이티브 지오펜스 동기화)',
      'window.jb435GeofenceToggle' in v433 and 'if (typeof window.jb435GeofenceToggle === \'function\')' in v433)

# v435-shared-mail.js 마커 · 7개 국어 완전성
markers = ['window.jbSharedMail', 'onReceive', 'parse', 'maskPii', 'window.jb435GeofenceToggle', 'setAirportGeofenceEnabled', 'enableAirportGeofenceWithPrompt',
           'pollSharedMail', 'neutralForCancel', 'isCancelMail', '무료\\s*취소', 'free\\s+cancell?ation', 'v435PermNote']
check('⓪-14 v435-shared-mail.js 마커 — jbSharedMail API · PII 마스킹 · 무료취소 중화(neutralForCancel) · 브리지 글루 · 권한 안내 한 줄',
      all(x in mod for x in markers), [x for x in markers if x not in mod])
t_start = mod.find('var T = {'); t_end = mod.find('function tr(k, vars)')
miss = []
for m in re.finditer(r'(\w+):\s*\{([^{}]*)\}', mod[t_start:t_end]):
    key = m.group(1); body = m.group(2)
    if not re.search(r"ko:\s*'", body): continue
    for lg in langs:
        if not re.search(r'\b' + lg + r":\s*'", body): miss.append(key + '.' + lg)
check('⓪-15 7개 국어 — v435 T(신규 문구 전 항목) ko/en/ja/zh/th/vi/es 키 보유', not miss, miss[:8])

mat = os.path.join(ROOT, 'modules/notices.js')
n435 = [nt.count('June bee v435 업데이트'), nt.count('June bee v435 update'), nt.count('June bee v435 アップデート'),
        nt.count('June bee v435 更新'), nt.count('อัปเดต June bee v435'), nt.count('Cập nhật June bee v435'), nt.count('Actualización de June bee v435')]
check('⓪-16 notices.js v435 공지 7개 국어 각 1장 · v434(7)·v433(7) 보존 · 공항 이탈 감지·공유 예약 확인서 문구 포함',
      all(c == 1 for c in n435) and nt.count('June bee v434') == 7 and nt.count('June bee v433') == 7
      and '공항을 빠져나오면 이제 앱이 먼저 알아채요' in nt and 'booking confirmation card' in nt and '予約確認書カード' in nt, n435)

mir = []
for f in sorted(os.listdir(os.path.join(ROOT, 'modules'))):
    if not f.endswith('.js'): continue
    a = os.path.join(ROOT, 'modules', f); b = os.path.join(ASSETS, 'modules', f)
    if not (os.path.exists(b) and sha(a) == sha(b)): mir.append('modules/' + f)
for rel in ['index.html', 'privacy.html', 'manifest.json']:
    a = os.path.join(ROOT, rel); b = os.path.join(ASSETS, rel)
    if not (os.path.exists(a) and os.path.exists(b) and sha(a) == sha(b)): mir.append(rel)
check('⓪-17 루트 ↔ android assets 미러 SHA-256 일치 — v435 모듈 포함 0개 불일치', not mir, mir[:6])

check('⓪-18 v434 회귀 방지 — 169 몰입형 잔존 · setPowerSaveOverlay · themes windowFullscreen · 오너 1분(60000ms)·대기 멜로디 150000ms 그대로',
      'private fun scheduleImmersiveRehide(' in ma and 'fun setPowerSaveOverlay(on: Boolean): Boolean' in ma
      and 'android:windowFullscreen">true' in themes and 'notifyPowerNative434' in v431
      and 'var OWNER_PAUSE_SILENCE_MS = 60000;' in v318 and 'var STANDBY_MELODY_MS = 150000;' in v318)

# ============================================================================
#  하네스
# ============================================================================
import v413_diet_bench as B
H = B.load_v410_harness()
ALL_ERRS = []

def boot(br, lang='ko'):
    ctx = br.new_context(viewport={'width': 390, 'height': 844}, timezone_id='Asia/Seoul', color_scheme='light')
    ctx.add_init_script(H['BRIDGE']); ctx.add_init_script(H['INIT_JS'])
    ctx.add_init_script("try{ localStorage.setItem('ui_lang_v1','" + lang + "'); localStorage.setItem('jb310_coach_done_v1','1'); localStorage.setItem('jb420_first_closed_v1','2027-01-01'); localStorage.setItem('jb355_deals_pop_v1','2027-01-01'); localStorage.setItem('jb355_deals_bar_v1','2027-01-01'); }catch(e){}")
    ctx.route('**/*', lambda route: route.continue_() if route.request.url.startswith('file://') else route.fulfill(status=200, content_type='application/json', body='{}'))
    pg = ctx.new_page(); errs = []; cerrs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:400]))
    pg.on('console', lambda m: cerrs.append(m.text[:240]) if m.type == 'error' and 'Failed to load resource' not in m.text else None)
    ALL_ERRS.append(errs); ALL_ERRS.append(cerrs)
    pg.goto('file://' + INDEX); pg.wait_for_function("() => window.__bootDone === true", timeout=30000); pg.wait_for_timeout(4200)
    return ctx, pg, errs, cerrs

MAIL_HOTEL = """Agoda
Booking Confirmation
Hotel: Riverside Bangkok Hotel
Check-in: 1 Mar 2027
Check-out: 3 Mar 2027
Booking ID: 12345678
Guest name: 홍길동
Total: THB 4,500
Free cancellation until 2 days before check-in
Manage your booking: https://www.agoda.com/booking/12345678
Contact: guest@example.com, +66 81-234-5678
Card: 4111 1111 1111 1111
Passport: M12345678
"""
MAIL_HOTEL_KO_FREE = """Booking.com
예약이 확정되었습니다
호텔: 방콕 리버스 호텔
체크인: 2027년 3월 1일
체크아웃: 2027년 3월 3일
예약번호: 987654321
게스트: 홍길동
무료취소 가능: 체크인 2일 전까지
"""
MAIL_CANCEL = """Booking.com
Your booking has been cancelled
Booking number: 2345678901
Hotel: Riverside Bangkok Hotel
Check-in: 1 Mar 2027
We are sorry to see you go.
"""
MAIL_FLIGHT = """Korean Air
e-Ticket Itinerary Receipt
Passenger: KIM MINSOO
Flight KE651
Route: ICN → BKK
Departure: 1 Mar 2027 09:20
Booking number: ABC1234567
"""
MAIL_TOUR = """Klook
Booking Confirmed
Activity: Chao Phraya Dinner Cruise
Confirmation: KLK778899
Check-in: 2027-03-02
"""

with sync_playwright() as p:
    env = dict(os.environ); env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    br = p.chromium.launch(headless=True, env=env, executable_path=EXE, args=['--allow-file-access-from-files'])
    ctx, pg, errs, cerrs = boot(br)

    print('\n[① 런타임 — 172번 jbSharedMail 파싱 · S01 · PII 마스킹 · 시트]')
    api = J(pg, "(function(){ var m=window.jbSharedMail; return { has: !!m, ver: m?m.version:0, fns: m? ['onReceive','parse','maskPii','close','isOpen','isConfirmationMail'].filter(function(k){return typeof m[k]==='function';}):[] }; })()")
    check('①-1 window.jbSharedMail — 버전 435 · onReceive/parse/maskPii/close/isOpen/isConfirmationMail',
          api['has'] and api['ver'] == 435 and len(api['fns']) == 6, api)

    hot = J(pg, "() => jbSharedMail.parse(%s)" % json.dumps(MAIL_HOTEL))
    check('①-2 Agoda 호텔 확인서 — platform Agoda · kind hotel · 예약번호 12345678 · 호텔명 · 체크인/아웃 · 무료취소',
          hot['isMail'] and hot['platform'] == 'Agoda' and hot['kind'] == 'hotel' and hot['subject'] == 'hotel'
          and hot['confirmNo'] == '12345678' and 'Riverside Bangkok Hotel' in hot['title']
          and hot['checkIn'] == '1 Mar 2027' and hot['checkOut'] == '3 Mar 2027' and hot['freeCancel'] is True, hot)
    mk = hot['masked']
    check('①-3 PII 마스킹 — 이메일 · 전화(+66 81-234-5678) · 카드번호 · 여권번호 가림 · 게스트 이름 부분 가림(홍*동)',
          'guest@example.com' not in mk and '812345678' not in mk and '4111111111111111' not in mk and '4111 1111 1111 1111' not in mk
          and 'M12345678' not in mk and hot['guest'] == '홍*동', {'guest': hot['guest'], 'masked': mk[:400]})

    s01a = J(pg, "() => jbSharedMail.parse(%s)" % json.dumps(MAIL_HOTEL_KO_FREE))
    s01b = J(pg, "() => jbSharedMail.parse(%s)" % json.dumps(MAIL_HOTEL))
    check('①-4 S01 차단 — "무료취소 가능" 한국어 확인서 · "Free cancellation" 영어 확인서 모두 kind hotel · cancel false · freeCancel true (취소 확인서로 오라우팅 0)',
          s01a['kind'] == 'hotel' and s01a['cancel'] is False and s01a['freeCancel'] is True and s01a['confirmNo'] == '987654321'
          and s01b['kind'] == 'hotel' and s01b['cancel'] is False and s01b['freeCancel'] is True, {'ko': s01a['kind'], 'en': s01b['kind']})

    cn = J(pg, "() => jbSharedMail.parse(%s)" % json.dumps(MAIL_CANCEL))
    check('①-5 취소 확인서 — "Your booking has been cancelled" → kind cancel · cancel true · 예약번호 2345678901 · 호텔명 유지',
          cn['isMail'] and cn['kind'] == 'cancel' and cn['cancel'] is True and cn['confirmNo'] == '2345678901'
          and 'Riverside Bangkok Hotel' in cn['title'], cn)

    fl = J(pg, "() => jbSharedMail.parse(%s)" % json.dumps(MAIL_FLIGHT))
    check('①-6 항공권 확인서 — Korean Air · kind flight · 편명 KE651 · 노선 ICN → BKK · 출발일 1 Mar 2027 · 예약번호 ABC1234567 · 승객 가림(K*M M****O)',
          fl['isMail'] and fl['platform'] == 'Korean Air' and fl['kind'] == 'flight' and fl['flightNo'] == 'KE651'
          and fl['route'] == 'ICN → BKK' and fl['checkIn'] == '1 Mar 2027' and fl['confirmNo'] == 'ABC1234567'
          and fl['guest'] == 'K*M M****O' and 'KE651' in fl['title'], fl)

    tr1 = J(pg, "() => jbSharedMail.parse(%s)" % json.dumps(MAIL_TOUR))
    check('①-7 투어 확인서 — Klook · kind tour · 액티비티명 · 확인번호 KLK778899 · 이용일 2027-03-02',
          tr1['isMail'] and tr1['platform'] == 'Klook' and tr1['kind'] == 'tour' and tr1['confirmNo'] == 'KLK778899'
          and 'Chao Phraya Dinner Cruise' in tr1['title'] and tr1['checkIn'] == '2027-03-02', tr1)

    junk = J(pg, "() => jbSharedMail.onReceive('안녕하세요 오늘 날씨가 정말 좋네요. 산책하러 갈까요?')")
    check('①-8 일반 문장 — onReceive → ok false · reason not_confirmation · 시트 안 열림',
          junk['ok'] is False and junk.get('reason') == 'not_confirmation' and J(pg, "() => jbSharedMail.isOpen()") is False, junk)

    pg.evaluate("""() => { window.__clip = ''; try { Object.defineProperty(navigator, 'clipboard', { value: { writeText: function(t){ window.__clip = String(t); return Promise.resolve(); } }, configurable: true }); } catch(e) {} }""")
    r1 = J(pg, "() => jbSharedMail.onReceive(%s)" % json.dumps(MAIL_HOTEL)); pg.wait_for_timeout(250)
    sheet = J(pg, """(function(){ var w=document.getElementById('v435SmWrap'); var s=document.getElementById('v435SmSheet'); var b=document.getElementById('v435SmBody');
      return { open: !!(w && !w.hidden), title: (document.getElementById('v435SmTitle')||{}).textContent||'', sub: (document.getElementById('v435SmSub')||{}).textContent||'',
        no: (document.getElementById('v435SmNo')||{}).textContent||'', body: b? b.innerHTML: '', text: s? s.innerText: '', rows: b? b.querySelectorAll('.v435SmRow').length:0,
        chip: !!(b && b.querySelector('.v435SmChip')), copyBtn: !!document.getElementById('v435SmCopyBtn') }; })()""")
    check('①-9 onReceive 호텔 확인서 → ok true · 시트 열림 · 제목 숙소 예약 확인서 · Agoda 부제 · 예약번호 12345678 · 복사 버튼 · 무료취소 혜택 칩 · PII 미노출',
          r1['ok'] is True and r1['shown'] is True and r1['kind'] == 'hotel' and sheet['open'] and '숙소 예약 확인서' in sheet['title']
          and 'Agoda' in sheet['sub'] and sheet['no'] == '12345678' and sheet['copyBtn'] and sheet['chip'] and sheet['rows'] >= 4
          and 'guest@example.com' not in sheet['body'] and '812345678' not in sheet['body'] and '4111' not in sheet['body'])
    pg.click('#v435SmCopyBtn'); pg.wait_for_timeout(150)
    clip = J(pg, "() => window.__clip")
    check('①-10 예약번호 복사 버튼 → 클립보드에 12345678', clip == '12345678', clip)
    c1 = J(pg, "() => jbSharedMail.close()"); c2 = J(pg, "() => jbSharedMail.isOpen()"); c3 = J(pg, "() => jbSharedMail.close()")
    check('①-11 닫기 → close() true · isOpen false · 두 번째 close() false', c1 is True and c2 is False and c3 is False, [c1, c2, c3])

    print('\n[① 런타임 — 170번 공항 지오펜스 브리지 글루 · onAirportExit(JSON) · pollSharedMail · 권한 안내]')
    pg.evaluate("""() => { window.__gf=[];
      try { window.AndroidBridge.setAirportGeofenceEnabled = function(on){ window.__gf.push(['silent', !!on]); return true; };
            window.AndroidBridge.enableAirportGeofenceWithPrompt = function(){ window.__gf.push(['prompt', true]); return true; }; } catch(e) {} }""")
    t_off = J(pg, "(function(){ window.__gf=[]; jbAirportTaxi.setEnabled(false); return { en: jbAirportTaxi.isEnabled(), gf: window.__gf.slice() }; })()")
    t_on = J(pg, "(function(){ window.__gf=[]; jbAirportTaxi.setEnabled(true); return { en: jbAirportTaxi.isEnabled(), gf: window.__gf.slice() }; })()")
    check('①-12 설정 토글 연동 — 끄면 AndroidBridge.setAirportGeofenceEnabled(false) · 켜면 enableAirportGeofenceWithPrompt() (켤 때만 안내·권한 요청)',
          t_off['en'] is False and ['silent', False] in t_off['gf'] and t_on['en'] is True and ['prompt', True] in t_on['gf'], {'off': t_off, 'on': t_on})
    t_sync = J(pg, "(function(){ window.__gf=[]; window.AndroidBridge.pollSharedMail = function(){ return ''; }; jbSharedMail.refresh(); return window.__gf.slice(); })()")
    check('①-13 앱 시작 동기화 — refresh/init 에서 setAirportGeofenceEnabled(true) 를 조용히 호출 (권한 창 없음)',
          ['silent', True] in t_sync, t_sync)

    # Kotlin 이 만드는 것과 같은 evaluateJavascript 문자열: window.jbAirportTaxi.onAirportExit({...JSON...})
    pg.evaluate("() => { jbAirportTaxi.close(); jbAirportTaxi.resetCooldown(); }")
    payload = json.dumps({'airportCode': 'BKK', 'lat': 13.69, 'lng': 100.75})
    pg.evaluate("() => { try { window.jbAirportTaxi.onAirportExit(" + payload + "); } catch(e) {} }"); pg.wait_for_timeout(250)
    at_sheet = J(pg, "(function(){ var w=document.getElementById('v433AtWrap'); return { open: !!(w && !w.hidden), title: (document.getElementById('v433AtTitle')||{}).textContent||'', apps: document.getElementById('v433AtApps')? document.getElementById('v433AtApps').getAttribute('data-v433-apps'): '' }; })()")
    check('①-14 Kotlin dispatchAirportExit 와 같은 JS 호출 — onAirportExit({airportCode:BKK,lat,lng}) → v433 택시 시트 열림 · 수완나품 · Grab/Bolt',
          at_sheet['open'] and '공항 나오셨네요' in at_sheet['title'] and 'Grab' in at_sheet['apps'], at_sheet)
    pg.evaluate("() => { jbAirportTaxi.close(); }")

    # 공유 메일 본문에 http 링크가 있어도 jb279 URL 판독으로 빼앗기지 않는다 (앱 안에서 onReceive 가 열리고, jb279OnSharedUrl 은 호출되지 않음)
    pg.evaluate("""() => { window.__v279calls = 0; try { window.jb279OnSharedUrl = function(u){ window.__v279calls++; return true; }; } catch(e) {} }""")
    r3 = J(pg, "() => jbSharedMail.onReceive(%s)" % json.dumps(MAIL_HOTEL))
    v279c = J(pg, "() => window.__v279calls")
    check('①-15 메일 본문에 http(s) 링크 포함 — jbSharedMail.onReceive 로 예약 확인서 시트 · jb279OnSharedUrl URL 판독 0회',
          r3['ok'] is True and J(pg, "() => jbSharedMail.isOpen()") is True and v279c == 0, {'r3': r3, 'v279': v279c})
    pg.evaluate("() => { jbSharedMail.close(); }")

    # pollSharedMail — 앱이 없을 때 남겨 둔 공유 메일을 부팅 뒤 꺼낸다
    pg.evaluate("""() => { window.AndroidBridge.pollSharedMail = function(){ if (window.__polled) return ''; window.__polled = 1; return %s; }; }""" % json.dumps(MAIL_FLIGHT))
    pg.evaluate("() => { jbSharedMail.refresh(); }"); pg.wait_for_timeout(250)
    polled = J(pg, "(function(){ var w=document.getElementById('v435SmWrap'); return { open: !!(w && !w.hidden), title: (document.getElementById('v435SmTitle')||{}).textContent||'', no: (document.getElementById('v435SmNo')||{}).textContent||'' }; })()")
    check('①-16 pollSharedMail 큐 — 밀린 공유 항공권 메일을 꺼내 시트 열림 · 항공권 예약 확인서 · ABC1234567',
          polled['open'] and '항공권 예약 확인서' in polled['title'] and polled['no'] == 'ABC1234567', polled)
    pg.evaluate("() => { jbSharedMail.close(); }")

    # '필수 권한 한눈에 보기' 안내에 한 줄 추가
    pg.evaluate("""() => { var s=document.getElementById('v372PermSheet'); if(!s){ s=document.createElement('div'); s.id='v372PermSheet'; var c=document.createElement('div'); c.id='v372PermCard'; c.innerHTML='<div class="v372permFoot">x</div>'; s.appendChild(c); document.body.appendChild(s); } s.hidden=false; }""")
    pg.evaluate("() => { document.body.click(); }"); pg.wait_for_timeout(260)
    pn = J(pg, "(function(){ var n=document.getElementById('v435PermNote'); return { has: !!n, txt: n? n.textContent: '' }; })()")
    check('①-17 필수 권한 한눈에 보기 — 공항 도착 택시 도우미 위치 권한 안내 한 줄(#v435PermNote) · 설정에서 켤 때만 묻는다는 문구',
          pn['has'] and '공항 도착 택시 도우미' in pn['txt'] and '설정에서 켤 때만' in pn['txt'], pn)

    # 7개 국어 시트 제목
    print('\n[① 런타임 — 7개 국어 시트]')
    expect_titles = {'ko': '숙소 예약 확인서예요', 'en': 'Hotel booking confirmation', 'ja': 'ホテル予約確認書です', 'zh': '这是酒店预订确认单', 'th': 'นี่คือใบยืนยันการจองโรงแรม', 'vi': 'Đây là xác nhận đặt phòng khách sạn', 'es': 'Confirmación de reserva de hotel'}
    got_titles = {}
    for lg in langs:
        pg.evaluate("(l) => { try { localStorage.setItem('ui_lang_v1', l); } catch(e) {} }", lg)
        pg.evaluate("() => { jbSharedMail.close(); }")
        pg.evaluate("() => jbSharedMail.onReceive(%s)" % json.dumps(MAIL_HOTEL)); pg.wait_for_timeout(200)
        got_titles[lg] = J(pg, "(function(){ return (document.getElementById('v435SmTitle')||{}).textContent||''; })()")
        pg.evaluate("() => { jbSharedMail.close(); }")
    check('①-18 7개 국어 시트 제목 — ko/en/ja/zh/th/vi/es 각 언어 문구로 표시', all(got_titles.get(lg) == expect_titles[lg] for lg in langs), got_titles)
    ctx.close()

    print('\n[② 콘솔·페이지 오류]')
    allerr = [e for grp in ALL_ERRS for e in grp]
    check('②-1 콘솔 오류 · 페이지 오류 0', len(allerr) == 0, allerr[:5])

print('\n==============================')
print('RESULT  PASS=%d  FAIL=%d' % (PASS, FAIL))
if FAILS: print('FAILS:', FAILS)
sys.exit(1 if FAIL else 0)
