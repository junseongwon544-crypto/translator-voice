#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v437 QA — 170번 공항 지오펜스 정밀 개선 (티켓 기준 도착 공항 · 출발 공항 절대 차단 · 여객터미널 450m ·
   ENTER 도착 알림 [짐 찾았어 · 이동 수단 찾기] · 택시·픽업 / 공항버스·공항철도 두 갈래 시트 · 12Go 보험 경고)
  ⓪ 정적 — Kotlin(AirportGeofenceManager/Receiver/Notifier/MainActivity) · JS(v433-airport-taxi · v435-shared-mail)
            · ES5 · 미러 SHA · 버전 1.0.239 / 437 · notices v437 7개 국어 · 7개 국어 문구 완전성
  ① 단위 — shouldTriggerAirport (JS) ② 출발 공항 절대 차단 ③ 도착 창(-30분~+6h) 안/밖 ④ 홈 국가 폴백
  ⑤ UI — ENTER 알림 액션 · 두 갈래 시트 · 12Go 경고 · 링크 · 티켓 설정 UI · 공유 메일 자동 연결 · 7개 국어
  ⑥ 390px / 1280px 넘침 0 · 콘솔/pageerror 0 · 대표 캡처 2장(work/v437-shots/)
Run: LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v437_airport_ticket_qa.py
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
SHOTS = '/workspace/work/v437-shots'
os.makedirs(SHOTS, exist_ok=True)
sys.path.insert(0, HERE)

PASS = 0; FAIL = 0; FAILS = []
def check(name, cond, detail=''):
    global PASS, FAIL
    if cond: PASS += 1; print('  OK   ' + name)
    else:
        FAIL += 1; FAILS.append(name); print('  FAIL ' + name + ('  >> ' + str(detail)[:1400] if detail != '' else ''))
def rd(p): return open(p, encoding='utf-8').read()
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()
def J(pg, js):
    t = js.lstrip()
    if re.match(r'^(\([A-Za-z]*\)|[A-Za-z_]+)\s*=>', t):
        return json.loads(pg.evaluate("() => JSON.stringify((" + js + ")())"))
    return json.loads(pg.evaluate("() => JSON.stringify(" + js + ")"))

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
CODES = ['ICN', 'GMP', 'PUS', 'CJU', 'BKK', 'DMK', 'HKT', 'CNX', 'NRT', 'HND', 'KIX', 'SGN', 'HAN', 'DAD', 'PVG', 'SZX', 'HKG']

# ============================================================================
#  ⓪ 정적
# ============================================================================
print('\n[⓪ 정적 — Kotlin 공항 지오펜스 v437 · JS 모듈 · 버전 · 공지 · 미러 SHA]')
ma = rd(MA)
fam = rd(os.path.join(JAVA, 'AirportGeofenceManager.kt'))
frc = rd(os.path.join(JAVA, 'AirportGeofenceReceiver.kt'))
fnt = rd(os.path.join(JAVA, 'AirportExitNotifier.kt'))
gradle = rd(os.path.join(ROOT, 'android/app/build.gradle.kts'))
v433 = rd(os.path.join(ROOT, 'modules/v433-airport-taxi.js'))
v435 = rd(os.path.join(ROOT, 'modules/v435-shared-mail.js'))
html = rd(INDEX)
nt = rd(os.path.join(ROOT, 'modules/notices.js'))

kt_need = ['RADIUS_M = 450f', 'Geofence.GEOFENCE_TRANSITION_ENTER or Geofence.GEOFENCE_TRANSITION_EXIT', 'LocationServices.getGeofencingClient',
           'PendingIntent.FLAG_MUTABLE', '.setInitialTrigger(0)', 'Geofence.NEVER_EXPIRE', 'val ZONES: List<Zone>',
           'fun register(', 'fun unregister(', 'fun onEnabledChanged(', 'fun hasForegroundLocation(', 'fun hasBackgroundLocation(', 'EXTRA_TERMINALS']
check('⓪-1 Kotlin AirportGeofenceManager — RADIUS_M = 450f · 공항 17곳 여객터미널 좌표 · 추가 터미널 ZONES · register ENTER+EXIT · FLAG_MUTABLE · setInitialTrigger(0) · NEVER_EXPIRE',
      all(x in fam for x in kt_need) and '1500f' not in fam and all(('"' + c + '"') in fam for c in CODES), [x for x in kt_need if x not in fam])

# JS AIRPORTS 와 Kotlin AIRPORTS 대표 좌표 일치 · 반경 450m(모든 대표 터미널 좌표가 Kotlin 에 있음)
kt_pairs = {}
for m in re.finditer(r'Triple\("([A-Z]{3})",\s*([0-9.]+),\s*([0-9.]+)\)', fam):
    kt_pairs[m.group(1)] = (float(m.group(2)), float(m.group(3)))
js_pairs = {}
for m in re.finditer(r"code: '([A-Z]{3})', cc: '[A-Z]{2}', lat: ([0-9.]+), lng: ([0-9.]+), zones: \[((?:\[[0-9., ]+\](?:, )?)+)\]", v433):
    js_pairs[m.group(1)] = (float(m.group(2)), float(m.group(3)), m.group(4))
check('⓪-2 공항 17곳 여객터미널 좌표 — Kotlin AIRPORTS = JS AIRPORTS 대표 좌표 100% 일치 · JS zones 터미널 목록(추가 터미널 포함) 보유',
      len(kt_pairs) == 17 and len(js_pairs) == 17 and all(c in kt_pairs and c in js_pairs and kt_pairs[c] == js_pairs[c][:2] for c in CODES),
      {'kt': len(kt_pairs), 'js': len(js_pairs), 'diff': [c for c in CODES if c not in kt_pairs or c not in js_pairs or kt_pairs[c] != js_pairs[c][:2]]})
# 대표 좌표가 v435 공항 중심(옛 값)이 아니다 (예: PUS 35.1796 → 35.17239, ICN 37.4602 → 37.44964)
check('⓪-3 반경 축소 확인 — 옛 공항 중심 좌표(ICN 37.4602 · PUS 35.1796 · BKK 13.6900)가 아니라 여객터미널 중심(ICN 37.44964 · PUS 35.17239 · BKK 13.69153)',
      kt_pairs.get('ICN') == (37.44964, 126.45086) and kt_pairs.get('PUS') == (35.17239, 128.94682) and kt_pairs.get('BKK') == (13.69153, 100.75054)
      and '37.4602' not in v433 and '35.1796' not in v433 and '13.6900' not in v433 and '13.6900' not in fam)

check('⓪-4 Kotlin AirportTriggerJudge — shouldTriggerAirport(code, nowMs, tickets, homeCountry) · 창 상수 30분/6시간/24시간/24시간 · HOME_AIRPORTS KR 4공항',
      all(x in fam for x in ['object AirportTriggerJudge', 'fun shouldTriggerAirport(code: String, nowMs: Long, tickets: List<FlightTicket>, homeCountry: String): Boolean',
                             'ARRIVE_BEFORE_MS = 30L * 60L * 1000L', 'ARRIVE_AFTER_MS = 6L * 60L * 60L * 1000L', 'DEPART_BEFORE_MS = 24L * 60L * 60L * 1000L',
                             'TICKET_TTL_AFTER_MS = 24L * 60L * 60L * 1000L', '"KR" to listOf("ICN", "GMP", "PUS", "CJU")', '"TH" to listOf("BKK", "DMK", "HKT", "CNX")',
                             '"departure_block"', '"arrival_window"', '"home_airport_block"', '"fallback_overseas"', '"outside_window"'])
      and fam.index('t.dep == code && nowMs >= t.arrTime - DEPART_BEFORE_MS') < fam.index('t.arr == code && nowMs >= t.arrTime - ARRIVE_BEFORE_MS'),
      'order/const')

check('⓪-5 Kotlin 티켓 저장소 — syncFlightTicketsJson → saveTickets → SharedPreferences(flight_tickets_json, home_country) · PII 없이 dep/arr/arrTime 만 저장 · 최대 50건',
      all(x in fam for x in ['fun saveTickets(ctx: Context, json: String): Boolean', 'fun parseTickets(json: String): List<FlightTicket>', 'fun loadTickets(ctx: Context)',
                             'fun loadHomeCountry(ctx: Context)', 'KEY_TICKETS = "flight_tickets_json"', 'KEY_HOME = "home_country"',
                             'put("dep", t.dep).put("arr", t.arr).put("arrTime", t.arrTime)', 'if (out.size >= 50) break'])
      and 'fun syncFlightTicketsJson(json: String?): Boolean' in ma and 'AirportGeofenceManager.saveTickets(this@MainActivity' in ma
      and '@JavascriptInterface' in ma[ma.index('fun syncFlightTicketsJson'):ma.index('fun syncFlightTicketsJson') + 300])

check('⓪-6 Kotlin Receiver — ENTER + EXIT 처리 · requestId "코드#2" → substringBefore(\'#\') · AirportTriggerJudge.decide 후 !trigger 면 return (알림·시트 0) · ENTER → dispatchAirportEnter · EXIT → dispatchAirportExit · 없으면 Notifier',
      all(x in frc for x in ['Geofence.GEOFENCE_TRANSITION_ENTER && tr != Geofence.GEOFENCE_TRANSITION_EXIT', 'val transition = if (tr == Geofence.GEOFENCE_TRANSITION_ENTER) "ENTER" else "EXIT"',
                             "raw.substringBefore('#')", 'AirportTriggerJudge.decide(code, now, tickets, home, AirportGeofenceManager.countryOf(code))',
                             'if (!dec.trigger) return', 'dispatchAirportEnter(code, lat, lng)', 'MainActivity.instance?.dispatchAirportExit(code, lat, lng)',
                             'AirportExitNotifier.notify(context.applicationContext, code, transition)', 'AirportGeofenceManager.loadTickets(appCtx)', 'AirportGeofenceManager.loadHomeCountry(appCtx)'])
      and frc.index('if (!dec.trigger) return') < frc.index('dispatchAirportEnter(code, lat, lng)'))

check('⓪-7 Kotlin Notifier — 공항 도착 알림 문구 7개 국어(notifyTitle/notifyBody) · [짐 찾았어 · 이동 수단 찾기] 액션(addAction · ACTION_TRANSPORT) · EXTRA_TRANSITION/EXTRA_ACTION · 탭 → MainActivity',
      all(x in fnt for x in ['AirportGeofenceTexts.notifyTitle(lg)', 'AirportGeofenceTexts.notifyBody(lg)', 'AirportGeofenceTexts.actionBags(lg)',
                             '.addAction(android.R.drawable.ic_menu_directions, actionTx, actionPi)', 'ACTION_TRANSPORT = "transport"', 'EXTRA_TRANSITION = "jb_airport_transition"',
                             'EXTRA_ACTION = "jb_airport_action"', 'PendingIntent.getActivity(ctx, NOTIF_ID + 2, actionIntent, piFlags)', 'POST_NOTIFICATIONS'])
      and all(('"%s" to arrayOf(' % lg) in fam for lg in LANGS)
      and fam.index('"공항 나오셨네요!"') > 0 and '짐 찾았어 · 이동 수단 찾기' in fam)
miss_t = [lg for lg in LANGS if ('"%s" to arrayOf(' % lg) not in fam]
check('⓪-8 AirportGeofenceTexts 7개 국어 각 9문장 — 권한 안내 6 + 알림 제목·본문·액션 3 · notifyFull(ko) = "공항 나오셨네요! 숙소까지 택시나 공항버스 찾아 드릴까요?"',
      not miss_t and all(x in fam for x in ['fun notifyTitle(', 'fun notifyBody(', 'fun actionBags(', 'fun notifyFull(',
                                            'notifyTitle(lang) + " " + notifyBody(lang)',
                                            '숙소까지 택시나 공항버스 찾아 드릴까요?'])
      and '공항 나오셨네요!' in fam, miss_t)

check('⓪-9 MainActivity v437 — dispatchAirportEnter · dispatchAirportEvent(payload.transition/action/force) · airportExitFromIntent 가 EXTRA_TRANSITION/EXTRA_ACTION 읽고 ACTION_TRANSPORT 면 force · v435 리터럴 유지',
      all(x in ma for x in ['fun dispatchAirportEnter(code: String, lat: Double?, lng: Double?): Boolean',
                            'private fun dispatchAirportEvent(code: String, lat: Double?, lng: Double?, transition: String, action: String, force: Boolean): Boolean',
                            'fun dispatchAirportExit(code: String, lat: Double?, lng: Double?): Boolean',
                            'o.put("transition", tr)', 'o.put("action", action)', 'if (force) o.put("force", true)',
                            'intent.getStringExtra(AirportExitNotifier.EXTRA_TRANSITION)', 'intent.getStringExtra(AirportExitNotifier.EXTRA_ACTION)',
                            'val force = act == AirportExitNotifier.ACTION_TRANSPORT', 'window.jbAirportTaxi && typeof window.jbAirportTaxi.onAirportExit',
                            'private var pendingAirportExit', 'AirportExitNotifier.EXTRA_CODE']))

# JS 필터 상수 동일성
js_ok = all(x in v433 for x in ['var ARRIVE_BEFORE_MS = 30 * 60 * 1000;', 'var ARRIVE_AFTER_MS = 6 * 60 * 60 * 1000;', 'var DEPART_BEFORE_MS = 24 * 60 * 60 * 1000;',
                                'var TICKET_TTL_AFTER_MS = 24 * 60 * 60 * 1000;', "KR: ['ICN', 'GMP', 'PUS', 'CJU']", "TH: ['BKK', 'DMK', 'HKT', 'CNX']",
                                'function shouldTriggerAirport(code, nowArg, tickets, homeCountry)', 'function explainAirportTrigger(code, nowArg, tickets, homeArg, cc)',
                                "var LS_TICKETS = 'jb437_flights_v1';", "var LS_HOME = 'jb437_home_country_v1';", "'departure_block'", "'arrival_window'", "'home_airport_block'", "'fallback_overseas'",
                                'onAirportEnter: onAirportEnter', 'simulateEnter: simulateEnter', 'syncFlightTicketsJson', 'URL_GETTRANSFER = \'https://gettransfer.tpo.lv/2TL8D8Ka\'',
                                'URL_12GO = \'https://12go.asia/en\'', 'shift' if False else 'warn12go', 'v433AtTaxiBranch', 'v433AtTransitBranch', 'v433At12GoWarn', 'v433AtCopyDest', 'v433AbTicketSec', 'v433AbAddBtn', 'v433AbHome'])
check('⓪-10 JS v433-airport-taxi.js 마커 — 상수 동일 · shouldTriggerAirport/explainAirportTrigger · jb437_flights_v1 · ENTER/EXIT · 두 갈래 시트 · 12Go 경고 · 티켓 설정 UI · 링크',
      js_ok, [x for x in ['var ARRIVE_BEFORE_MS = 30 * 60 * 1000;', 'function shouldTriggerAirport(code, nowArg, tickets, homeCountry)', 'jb437_flights_v1', 'v433AtTaxiBranch', 'v433AtTransitBranch', 'v433At12GoWarn', 'v433AbTicketSec'] if x not in v433])
check('⓪-11 JS 필터 로직 순서 — 출발 공항 차단(dep) 검사가 도착 창(arr) 검사보다 먼저 · 홈 국가 폴백은 relevant 티켓이 없을 때만',
      v433.index("rel[k].dep === c && now >= rel[k].arrTime - DEPART_BEFORE_MS") < v433.index("rel[m].arr === c && now >= rel[m].arrTime - ARRIVE_BEFORE_MS")
      and v433.index('if (rel.length > 0) {') < v433.index('var hl = HOME_AIRPORTS[h] || [];'))

check('⓪-12 v435-shared-mail.js v437 — 항공권 parse 에 depCode/arrCode/arrTime · findArrivalMs · linkFlightTicket → jbAirportTaxi.addTicket(src mail) · 시트에 도착 예정·연결됨 표시',
      all(x in v435 for x in ['depCode: depCode, arrCode: arrCode, arrTime: arrTime', 'function findArrivalMs(raw, fallbackDateStr)', 'function linkFlightTicket(p)',
                              "window.jbAirportTaxi.addTicket({ dep: p.depCode, arr: p.arrCode, arrTime: p.arrTime, src: 'mail' })", 'v435SmLink',
                              'lblArrival', 'lblRoute', 'ticketLinked', 'try { linkFlightTicket(p); } catch (eL) { }']))

bad_es5 = []
try:
    import esprima
    for f in ['modules/v433-airport-taxi.js', 'modules/v435-shared-mail.js', 'modules/notices.js', 'modules/v347-gems.js']:
        try: esprima.parseScript(rd(os.path.join(ROOT, f)))
        except Exception as e: bad_es5.append(f + ':' + str(e)[:90])
except ImportError:
    bad_es5.append('esprima missing')
check('⓪-13 esprima ES5 — v433-airport-taxi.js · v435-shared-mail.js · notices.js · v347-gems.js 파싱 통과', not bad_es5, bad_es5[:3])

check('⓪-14 버전 1.0.239 / 437 — index 푸터 2곳 · V265_VERSION · build.gradle.kts · index ≤ 4,290,000 B (%d B)' % os.path.getsize(INDEX),
      html.count('June bee Version 1.0.239') == 2 and "var V265_VERSION = '1.0.' + '239', V265_VERSION_CODE = 439;" in html
      and re.search(r'versionCode\s*=\s*439\b', gradle) is not None and 'versionName = "1.0.239"' in gradle and os.path.getsize(INDEX) < 4290000)

n437 = [nt.count('June bee v437 업데이트'), nt.count('June bee v437 update'), nt.count('June bee v437 アップデート'),
        nt.count('June bee v437 更新'), nt.count('อัปเดต June bee v437'), nt.count('Cập nhật June bee v437'), nt.count('Actualización de June bee v437')]
check('⓪-15 notices.js v437 공지 7개 국어 각 1장 최상단 · v436(7)·v435(7) 보존 · 공항/티켓/공항버스 문구 포함',
      all(c == 1 for c in n437) and nt.count('June bee v436') == 7 and nt.count('June bee v435') == 7
      and '여객터미널 반경을 450m' in nt and 'airport bus and rail' in nt and '空港バス' in nt, n437)

mir = []
for f in sorted(os.listdir(os.path.join(ROOT, 'modules'))):
    if not f.endswith('.js'): continue
    a = os.path.join(ROOT, 'modules', f); b = os.path.join(ASSETS, 'modules', f)
    if not (os.path.exists(b) and sha(a) == sha(b)): mir.append('modules/' + f)
for rel in ['index.html', 'privacy.html', 'manifest.json']:
    a = os.path.join(ROOT, rel); b = os.path.join(ASSETS, rel)
    if not (os.path.exists(a) and os.path.exists(b) and sha(a) == sha(b)): mir.append(rel)
check('⓪-16 루트 ↔ android assets 미러 SHA-256 일치 — 0개 불일치', not mir, mir[:6])

# 7개 국어 완전성 (v433 T · v435 T)
miss = []
t_start = v433.find('var T = {'); t_end = v433.find('function tr(k, vars)')
for m in re.finditer(r'(\w+):\s*\{([^{}]*)\}', v433[t_start:t_end]):
    key = m.group(1); body = m.group(2)
    if not re.search(r"ko:\s*'", body): continue
    for lg in LANGS:
        if not re.search(r'\b' + lg + r":\s*'", body): miss.append('v433.' + key + '.' + lg)
t2s = v435.find('var T = {'); t2e = v435.find('function tr(k, vars)')
for m in re.finditer(r'(\w+):\s*\{([^{}]*)\}', v435[t2s:t2e]):
    key = m.group(1); body = m.group(2)
    if not re.search(r"ko:\s*'", body): continue
    for lg in LANGS:
        if not re.search(r'\b' + lg + r":\s*'", body): miss.append('v435.' + key + '.' + lg)
check('⓪-17 7개 국어 — v433 T(신규 항목 포함 전 항목) · v435 T ko/en/ja/zh/th/vi/es 키 보유', not miss, miss[:8])

# v436 회귀 방지 마커 + v434 보존
v412 = rd(os.path.join(ROOT, 'modules/v432-polish.js'))
v318 = rd(os.path.join(ROOT, 'modules/v318-stereo-tier.js'))
check('⓪-18 회귀 방지 — v436 2단 카테고리(applyCatAll436) · v434(169 몰입형 · 1분 대기 60000ms · 대기 멜로디 150000ms) · v435 공유 메일 마커 그대로',
      'applyCatAll436' in v412 and 'jb436_subcat_v1' in v412 and 'private fun scheduleImmersiveRehide(' in ma
      and 'var OWNER_PAUSE_SILENCE_MS = 60000;' in v318 and 'var STANDBY_MELODY_MS = 150000;' in v318
      and 'window.jbSharedMail' in v435 and 'window.jb435GeofenceToggle' in v433 and 'pollSharedMail' in v435)

# v437 추가 UI 수정 (원준성 님 실기기 사진 3장) — 정적 마커
v431p = rd(os.path.join(ROOT, 'modules/v431-polish.js'))
v381b = rd(os.path.join(ROOT, 'modules/v381-booking.js'))
check('⓪-19 v431 헤더 토글 표시 규칙 — v437OwnerAcct/v437ShopOn/v437Hide · isOwnerAcct431 · setToggleDisp431 · fixOwnerToggle431 가 오너 계정·매장 ON/OFF 로 [매장]·[절전] 표시 결정',
      all(x in v431p for x in ['v437OwnerAcct', 'v437ShopOn', 'v437Hide', 'function isOwnerAcct431()', 'function setToggleDisp431(b, show)',
                               'html:not(.v437ShopOn) #v431PowerToggle{display:none !important}', 'html.v437OwnerAcct #v427OwnerToggle{display:inline-flex !important',
                               'setToggleDisp431(ot, acct);', 'var showPw = acct && on;', 'setToggleDisp431(pw, showPw);'])
      and v431p.index('function fixOwnerToggle431()') < v431p.index('var showPw = acct && on;'))
check('⓪-20 가게 탭 중복 탭 줄 제거 — v431 이 따로 그리던 #v431ShopChips 생성 코드 삭제 · v420 의 5탭(#v420ShopChips) 필터로 통일(jb420Ux.shop.setFilter)',
      "box.id = 'v431ShopChips'" not in v431p and "createElement('div'); box.id = 'v431ShopChips'" not in v431p
      and "var dup = el('v431ShopChips');" in v431p and 'jb420Ux.shop.setFilter(ST.shopFilter)' in v431p and 'v420ShopChips' in v431p)
check('⓪-21 오너 창 [예약 현황 창 열기] → [새로 쓰기] — v381 에서 #v389OpenWinBtn 제거 · #v437OwnerFreshBtn(data-v381-act=ownerFreshStart · v381BtnSm 같은 크기/위치) · ownerFreshStart 확인 문구 · 초안만 비우기(서버 삭제 없음)',
      'id="v389OpenWinBtn"' not in v381b and 'data-v389="openwin"' not in v381b and '>예약 현황 창 열기' not in v381b and "data-v389='openwin'" not in v381b
      and 'id="v437OwnerFreshBtn" data-v381-act="ownerFreshStart"' in v381b and 'class="v381BtnSm v437FreshBtn"' in v381b
      and 'function ownerFreshStart()' in v381b and "if (act === 'ownerFreshStart') { ownerFreshStart(); return; }" in v381b
      and '입력된 가게 정보·사진·메뉴·시간표를 모두 비울까요? 저장 버튼을 누르기 전에는 기존 가게가 지워지지 않습니다.' in v381b
      and 'window.confirm(' in v381b and 'blank.sections = [];' in v381b and 'O.slots = [];' in v381b
      and 'jb385_shop_local_v1:' in v381b and "delete r436[sid]" in v381b
      and 'fetch(' not in v381b[v381b.index('function ownerFreshStart()'):v381b.index('function ownerFreshStart()')+2600])
check('⓪-22 9. 안내 취소 안내 입력칸 삭제 + 취소 규정 1줄 — #v381OBCancelPolicy input 제거 · 라벨 "예약 취소 규정 (유저 예약 전 재확인 모달 · 취소 마감)" 삭제 → <span>취소 규정</span> · 기존 cancelPolicy 데이터 보존(cancelPolicy: f.cancelPolicy)',
      'id="v381OBCancelPolicy"' not in v381b and '취소 안내</span>' not in v381b and '유저 예약 전 재확인 모달' not in v381b
      and "id=\"v394CancelRule\"><span>취소 규정</span>" in v381b.replace('class=\"v381Fld v394RuleFld\" ', '')
      and "cancelPolicy: f.cancelPolicy || ''" in v381b and 'var cp = val(\'v381OBCancelPolicy\'); if (cp !== null) f.cancelPolicy = cp;' in v381b)

mir2 = []
for f in ['modules/v431-polish.js', 'modules/v381-booking.js']:
    if sha(os.path.join(ROOT, f)) != sha(os.path.join(ASSETS, f)): mir2.append(f)
check('⓪-23 추가 수정 모듈 미러 SHA 일치 — v431-polish.js · v381-booking.js', not mir2, mir2)

# ============================================================================
#  하네스
# ============================================================================
import v413_diet_bench as B
H = B.load_v410_harness()
ALL_ERRS = []

HOTEL = {"v": 1, "pin": "h_bkk", "hotels": [{"id": "h_bkk", "name": "방콕 리버사이드 호텔", "addr": "123 Sukhumvit Rd, Khlong Toei, Bangkok", "city": "Bangkok", "country": "Thailand", "lat": 13.7308, "lon": 100.5697, "date": "2027-03-01"}]}
HOTEL_JS = json.dumps(json.dumps(HOTEL, ensure_ascii=False), ensure_ascii=False)

def boot(br, w=390, h=844, lang='ko'):
    ctx = br.new_context(viewport={'width': w, 'height': h}, timezone_id='Asia/Seoul', color_scheme='light')
    ctx.add_init_script(H['BRIDGE']); ctx.add_init_script(H['INIT_JS'])
    ctx.add_init_script("try{ localStorage.setItem('ui_lang_v1','" + lang + "'); localStorage.setItem('jb310_coach_done_v1','1'); localStorage.setItem('jb420_first_closed_v1','2027-01-01'); localStorage.setItem('jb355_deals_pop_v1','2027-01-01'); localStorage.setItem('jb355_deals_bar_v1','2027-01-01'); localStorage.setItem('jb175_home_mode_v1','assistant'); localStorage.setItem('jb169_vault_meta_v1', " + HOTEL_JS + "); }catch(e){}")
    ctx.route('**/*', lambda route: route.continue_() if route.request.url.startswith('file://') else route.fulfill(status=200, content_type='application/json', body='{}'))
    pg = ctx.new_page(); errs = []; cerrs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:400]))
    pg.on('console', lambda m: cerrs.append(m.text[:240]) if m.type == 'error' and 'Failed to load resource' not in m.text else None)
    ALL_ERRS.append(errs); ALL_ERRS.append(cerrs)
    pg.goto('file://' + INDEX); pg.wait_for_function("() => window.__bootDone === true", timeout=30000); pg.wait_for_timeout(4500)
    return ctx, pg, errs, cerrs

MAIL_FLIGHT = """Korean Air
e-Ticket Itinerary Receipt
Passenger: KIM MINSOO
Flight KE651
Route: ICN → BKK
Departure: 1 Mar 2027 09:20
Arrival: 1 Mar 2027 13:20
Booking number: ABC1234567
"""

with sync_playwright() as p:
    env = dict(os.environ); env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    br = p.chromium.launch(headless=True, env=env, executable_path=EXE, args=['--allow-file-access-from-files'])
    ctx, pg, errs, cerrs = boot(br)

    # ------------------------------------------------------------------
    print('\n[① 단위 QA — shouldTriggerAirport (JS) · Kotlin 과 같은 로직]')
    api = J(pg, """(function(){ var a=window.jbAirportTaxi; if(!a) return {has:false};
      return { has:true, version:a.version, rev:a.rev, keys:Object.keys(a), n:a.getAirports().length,
        fns:['shouldTriggerAirport','explainAirportTrigger','onAirportEnter','simulateEnter','getTickets','addTicket','removeTicket','clearTickets','getHomeCountry','setHomeCountry','syncTicketsNative'].filter(function(k){ return typeof a[k]==='function'; }),
        zones: a.getAirports().map(function(x){ return [x.code, x.zones]; }), cd:a.getCooldownMs() }; })()""")
    check('①-1 window.jbAirportTaxi v437 API — version 433 · rev 437 · 17공항(터미널 zones) · 티켓/판단 함수 전체 노출 · 쿨다운 30분',
          api.get('has') and api['version'] == 433 and api['rev'] == 437 and api['n'] == 17 and len(api['fns']) == 11 and api['cd'] == 1800000
          and dict(api['zones']).get('ICN') == 2 and dict(api['zones']).get('HND') == 3, api)

    unit = J(pg, """(function(){
      var T = 1800000000000;   // 기준 도착 시각(ms)
      var MN = 60000, H = 3600000;
      var pusBkk = [{ dep:'PUS', arr:'BKK', arrTime:T }];
      var bkkCnx = [{ dep:'BKK', arr:'CNX', arrTime:T }];
      var both = [{ dep:'PUS', arr:'BKK', arrTime:T }, { dep:'BKK', arr:'CNX', arrTime:T + 4*H }];
      var f = function(c, now, tks, home){ return jbAirportTaxi.shouldTriggerAirport(c, now, tks, home); };
      var e = function(c, now, tks, home){ return jbAirportTaxi.explainAirportTrigger(c, now, tks, home, '').reason; };
      return {
        /* ② 출발 공항 절대 차단 */
        dep_pus_before: f('PUS', T - 3*H, pusBkk, 'KR'), dep_pus_before_r: e('PUS', T - 3*H, pusBkk, 'KR'),
        dep_pus_at: f('PUS', T, pusBkk, 'KR'), dep_pus_after: f('PUS', T + 1*H, pusBkk, 'KR'),
        dep_pus_early: f('PUS', T - 30*H, pusBkk, 'KR'),
        dep_bkk_cnx: f('BKK', T - 1*H, bkkCnx, 'KR'), dep_bkk_cnx_r: e('BKK', T - 1*H, bkkCnx, 'KR'),
        /* 국내선 BKK→CNX 의 BKK 는 다른 티켓(ICN→BKK) 도착 창 안이어도 절대 차단 */
        transit_bkk_blocked: f('BKK', T + 1*H, both, 'KR'), transit_bkk_reason: e('BKK', T + 1*H, both, 'KR'),
        transit_cnx_ok: f('CNX', T + 4*H, both, 'KR'),
        /* ③ 도착 공항 도착 창 (-30분 ~ +6시간) */
        arr_minus30: f('BKK', T - 30*60000, pusBkk, 'KR'),
        arr_on: f('BKK', T, pusBkk, 'KR'), arr_plus6h: f('BKK', T + 6*H, pusBkk, 'KR'),
        arr_plus6h_r: e('BKK', T + 6*H, pusBkk, 'KR'),
        arr_minus31: f('BKK', T - 31*60000, pusBkk, 'KR'), arr_minus31_r: e('BKK', T - 31*60000, pusBkk, 'KR'),
        arr_plus6h1: f('BKK', T + 6*H + 60000, pusBkk, 'KR'), arr_plus6h1_r: e('BKK', T + 6*H + 60000, pusBkk, 'KR'),
        arr_plus10h: f('BKK', T + 10*H, pusBkk, 'KR'),
        arr_cnx: f('CNX', T + 4*H, bkkCnx, 'KR'),
        other_airport_ticket: f('HKT', T, pusBkk, 'KR'), other_airport_r: e('HKT', T, pusBkk, 'KR'),
        /* ④ 티켓 없을 때 홈 국가 폴백 */
        none_icn: f('ICN', T, [], 'KR'), none_gmp: f('GMP', T, [], 'KR'), none_pus: f('PUS', T, [], 'KR'), none_cju: f('CJU', T, [], 'KR'),
        none_icn_r: e('ICN', T, [], 'KR'),
        none_bkk: f('BKK', T, [], 'KR'), none_bkk_r: e('BKK', T, [], 'KR'),
        none_th_home: f('BKK', T, [], 'TH'), none_kr_from_th: f('ICN', T, [], 'TH'),
        none_other_home: f('ICN', T, [], 'OTHER'),
        /* 티켓이 도착 +24h 뒤 만료되면 폴백으로 내려간다 */
        expired_bkk_fallback: f('BKK', T + 25*H, pusBkk, 'KR'),
        expired_pus_fallback_home: f('PUS', T + 25*H, pusBkk, 'KR'),
        /* 잘못된 티켓은 무시 */
        bad_ticket: f('ICN', T, [{ dep:'XX', arr:'BKK', arrTime:T }, { dep:'PUS', arr:'PUS', arrTime:T }], 'KR')
      }; })()""")
    check('② 출발 공항 절대 차단 — PUS(도착 3h 전·정시·1h 후·30h 전 모두) · 국내선 BKK→CNX 의 BKK 도 차단 · 다른 티켓 도착 창 안이어도 BKK 절대 차단(departure_block)',
          unit['dep_pus_before'] is False and unit['dep_pus_before_r'] == 'departure_block' and unit['dep_pus_at'] is False and unit['dep_pus_after'] is False
          and unit['dep_pus_early'] is False and unit['dep_bkk_cnx'] is False and unit['dep_bkk_cnx_r'] == 'departure_block'
          and unit['transit_bkk_blocked'] is False and unit['transit_bkk_reason'] == 'departure_block' and unit['transit_cnx_ok'] is True, unit)
    check('③ 도착 공항 도착 창(-30분~+6h) — BKK: -30분·정시·+6h 발동(arrival_window) / -31분·+6h+1분·+10h 미발동 · 국내선 CNX 도착 창 발동',
          unit['arr_minus30'] is True and unit['arr_on'] is True and unit['arr_plus6h'] is True and unit['arr_plus6h_r'] == 'arrival_window'
          and unit['arr_minus31'] is False and unit['arr_minus31_r'] == 'outside_window' and unit['arr_plus6h1'] is False and unit['arr_plus6h1_r'] == 'outside_window'
          and unit['arr_plus10h'] is False and unit['arr_cnx'] is True and unit['other_airport_ticket'] is False and unit['other_airport_r'] == 'not_ticket_airport', unit)
    check('④ 티켓 미등록 폴백 — 홈 국가 KR: ICN/GMP/PUS/CJU 차단(home_airport_block) · 해외 BKK 발동(fallback_overseas) · 홈 TH: BKK 차단·ICN 허용 · OTHER: ICN 허용',
          unit['none_icn'] is False and unit['none_gmp'] is False and unit['none_pus'] is False and unit['none_cju'] is False and unit['none_icn_r'] == 'home_airport_block'
          and unit['none_bkk'] is True and unit['none_bkk_r'] == 'fallback_overseas' and unit['none_th_home'] is False and unit['none_kr_from_th'] is True
          and unit['none_other_home'] is True, unit)
    check('④-2 티켓 만료(도착 +24h) 뒤 폴백 · 잘못된 티켓(2자 코드·같은 공항)은 무시하고 홈 국가 폴백',
          unit['expired_bkk_fallback'] is True and unit['expired_pus_fallback_home'] is False and unit['bad_ticket'] is False, unit)

    # ------------------------------------------------------------------
    print('\n[⑤ 런타임 — ENTER/EXIT 필터 · 두 갈래 시트 · 링크 · 12Go 경고]')
    pg.evaluate("""() => { window.__opened=''; window.__copied=''; window.__launch=null; window.__sync=[]; window.__spoken=null;
      try{ Object.defineProperty(navigator,'clipboard',{value:{writeText:function(t){window.__copied=String(t); return Promise.resolve();}}, configurable:true}); }catch(e){}
      try{ window.open = function(u){ window.__opened=String(u); return {closed:false}; }; }catch(e){}
      try{ if(window.AndroidBridge){ window.AndroidBridge.openExternalUrl = function(u){ window.__opened=String(u); return true; };
            window.AndroidBridge.syncFlightTicketsJson = function(json){ window.__sync.push(String(json)); return true; }; } }catch(e){}
      try{ if(window.jbTaxi){ window.jbTaxi.launch = function(pkg, deep, web){ window.__launch={pkg:pkg, deep:deep, web:web}; return true; }; } }catch(e){}
      try{ if(window.jb318){ window.jb318.speakText = function(t, c, cb){ window.__spoken={t:t, c:c}; }; } }catch(e){}
      jbAirportTaxi.clearTickets(); jbAirportTaxi.setHomeCountry('KR'); jbAirportTaxi.resetCooldown(); window.__sync = [];
    }""")

    # 티켓 없음 · 홈 국가 폴백
    pg.evaluate("() => { jbAirportTaxi.close(); jbAirportTaxi.resetCooldown(); }")
    r_icn = J(pg, "() => jbAirportTaxi.simulateEnter('ICN')")
    pg.wait_for_timeout(120)
    open_icn = J(pg, "() => jbAirportTaxi.isOpen()")
    blocked = J(pg, "() => window.__v437LastBlocked")
    check('⑤-1 티켓 없음 · 홈 국가 KR — simulateEnter(\'ICN\') 차단(home_airport_block) · 시트 안 열림',
          r_icn.get('shown') is False and r_icn.get('reason') == 'home_airport_block' and open_icn is False and (blocked or {}).get('code') == 'ICN', {'r': r_icn, 'blocked': blocked})
    r_bkk = J(pg, "() => jbAirportTaxi.simulateEnter('BKK')")
    pg.wait_for_timeout(200)
    s_enter = J(pg, """(function(){ function q(s){return document.querySelector(s);} var sh=q('#v433AtSheet');
      return { open: jbAirportTaxi.isOpen(), title:(q('#v433AtTitle')||{}).textContent||'', msg:(q('#v433AtMsg')||{}).textContent||'', sub:(q('#v433AtSub')||{}).textContent||'',
        tr: sh? sh.getAttribute('data-v433-transition'):'', last: window.__v433LastShown,
        taxiBranch: !!q('#v433AtTaxiBranch'), transitBranch: !!q('#v433AtTransitBranch'),
        taxiHead:(q('#v433AtTaxiHead')||{}).textContent||'', transitHead:(q('#v433AtTransitHead')||{}).textContent||'',
        gt:(q('#v433AtGetTransferName')||{}).textContent||'', gtSub:(q('#v433AtGetTransferSub')||{}).textContent||'',
        kp:(q('#v433AtKlookPickupName')||{}).textContent||'', kpSub:(q('#v433AtKlookPickupSub')||{}).textContent||'',
        copyDest:(q('#v433AtCopyDest')||{}).textContent||'',
        apps: Array.prototype.map.call(document.querySelectorAll('#v433AtApps .v433AtApp .v433AtAppName'), function(n){ return n.textContent; }),
        appsHead:(q('#v433AtAppsHead')||{}).textContent||'',
        tg:(q('#v433AtTransitGuideName')||{}).textContent||'', tgSub:(q('#v433AtTransitGuideSub')||{}).textContent||'',
        kt:(q('#v433AtKlookTransitName')||{}).textContent||'', g12:(q('#v433At12GoName')||{}).textContent||'', g12Sub:(q('#v433At12GoSub')||{}).textContent||'',
        warn12:(q('#v433At12GoWarn')||{}).textContent||'', warnVisible:(function(){ var w=q('#v433At12GoWarn'); if(!w) return false; var r=w.getBoundingClientRect(); return r.width>0 && r.height>0; })(),
        bothBranchesVisible: (function(){ var a=q('#v433AtTaxiBranch'), b=q('#v433AtTransitBranch'); if(!a||!b) return false; var ra=a.getBoundingClientRect(), rb=b.getBoundingClientRect(); return ra.width>0 && ra.height>0 && rb.width>0 && rb.height>0; })(),
        hotel:(q('#v433AtHotel')||{}).textContent||'' }; })()""")
    check('⑤-2 ENTER 도착 시트 — simulateEnter(\'BKK\') 발동(fallback_overseas) · 제목 "공항 나오셨네요!" · 문구 "숙소까지 택시나 공항버스 찾아 드릴까요?" · 부제 "공항 도착 감지 · 수완나품 국제공항 · 태국" · data-v433-transition=ENTER',
          r_bkk.get('shown') is True and r_bkk.get('transition') == 'ENTER' and r_bkk.get('reason') == 'fallback_overseas' and s_enter['open'] and s_enter['tr'] == 'ENTER'
          and s_enter['title'] == '공항 나오셨네요!' and s_enter['msg'] == '숙소까지 택시나 공항버스 찾아 드릴까요?'
          and '수완나품 국제공항' in s_enter['sub'] and '태국' in s_enter['sub'] and '공항 도착 감지' in s_enter['sub']
          and (s_enter['last'] or {}).get('transition') == 'ENTER', {'r': r_bkk, 's': s_enter})
    check('⑤-3 두 갈래 시트 동시 표시 — [택시·픽업](GetTransfer · Klook 픽업 · 현지 호출 앱 Grab/Bolt · 목적지 복사) + [공항버스·공항철도](대중교통 길찾기 · Klook 교통권 · 12Go) 모두 보임',
          s_enter['taxiBranch'] and s_enter['transitBranch'] and s_enter['bothBranchesVisible'] and s_enter['taxiHead'] == '택시·픽업' and s_enter['transitHead'] == '공항버스·공항철도'
          and s_enter['gt'] == 'GetTransfer' and '공항 픽업' in s_enter['gtSub'] and s_enter['kp'] == 'Klook 픽업' and s_enter['kpSub'] != ''
          and s_enter['copyDest'] == '목적지 복사' and s_enter['apps'] == ['Grab', 'Bolt'] and '현지 호출 앱' in s_enter['appsHead']
          and '대중교통 길찾기' in s_enter['tg'] and s_enter['tgSub'] != '' and s_enter['kt'] == 'Klook 교통권' and s_enter['g12'] == '12Go' and s_enter['g12Sub'] != '', s_enter)
    check('⑤-4 12Go 여행자 보험 경고 — 경고 문구 보이고 "여행자 보험" + "기본" + "해제" 포함 · 7개 국어 문구',
          s_enter['warnVisible'] and '여행자 보험' in s_enter['warn12'] and '기본' in s_enter['warn12'] and '해제' in s_enter['warn12'], s_enter['warn12'])
    try:
        pg.screenshot(path=os.path.join(SHOTS, 'v437_01_sheet_bkk_enter_390.png'))
    except Exception as e:
        print('   [shot1]', str(e)[:120])

    # 링크 동작
    pg.evaluate("() => { document.getElementById('v433AtGetTransfer').click(); }")
    o_gt = J(pg, "() => window.__opened")
    pg.evaluate("() => { document.getElementById('v433AtKlookPickup').click(); }")
    o_kp = J(pg, "() => window.__opened")
    pg.evaluate("() => { document.getElementById('v433AtTransitGuide').click(); }")
    o_tg = J(pg, "() => window.__opened")
    pg.evaluate("() => { document.getElementById('v433AtKlookTransit').click(); }")
    o_kt = J(pg, "() => window.__opened")
    pg.evaluate("""() => { window.__toastMsgs = []; try { var __o = window.jb397Toast; window.jb397Toast = function(m){ window.__toastMsgs.push(String(m)); try { if (__o) __o(m); } catch(e){} }; } catch(e){}
      document.getElementById('v433At12GoWarn').className='v433AtWarn'; document.getElementById('v433At12Go').click(); }""")
    o_12 = J(pg, "() => ({ url: window.__opened, svc: window.__v437LastService, warnCls: document.getElementById('v433At12GoWarn').className, toasts: window.__toastMsgs.slice() })")
    check('⑤-5 택시·픽업 링크 — GetTransfer 제휴 링크 · Klook 픽업(kloook.com … aid=150406 · airport transfer 검색)',
          o_gt == 'https://gettransfer.tpo.lv/2TL8D8Ka' and 'klook.com' in o_kp and 'aid=150406' in o_kp and 'airport%20transfer' in o_kp, {'gt': o_gt, 'kp': o_kp})
    check('⑤-6 공항버스·공항철도 링크 — 대중교통 길찾기(구글 지도 travelmode=transit · 숙소 목적지) · Klook 교통권(aid=150406) · 12Go(https://12go.asia/en) + 경고 강조·토스트',
          o_tg.startswith('https://www.google.com/maps/dir/?api=1&travelmode=transit') and ('Sukhumvit' in o_tg or '13.7308' in o_tg)
          and 'klook.com' in o_kt and 'aid=150406' in o_kt and o_12['url'] == 'https://12go.asia/en' and (o_12['svc'] or {}).get('svc') == '12go'
          and 'flash' in (o_12['warnCls'] or '') and any('여행자 보험' in t for t in (o_12.get('toasts') or [])), {'tg': o_tg, 'kt': o_kt, '12': o_12})

    pg.evaluate("() => { window.__copied=''; document.getElementById('v433AtCopyDest').click(); }")
    cp = J(pg, "() => ({ text: window.__copied, toast: (document.getElementById('toast')||{}).textContent||'', body: document.body.innerText.indexOf('목적지를 복사했어요')>=0 })")
    check('⑤-7 [목적지 복사] 1탭 — 숙소 이름·주소가 클립보드로 · "목적지를 복사했어요" 안내', '방콕 리버사이드 호텔' in cp['text'] and 'Sukhumvit' in cp['text'] and (cp['body'] or '목적지를 복사했어요' in cp['toast']), cp)
    pg.evaluate("() => { document.querySelector('#v433AtApps .v433AtApp[data-v433-app=\"0\"]').click(); }")
    pg.wait_for_timeout(150)
    l1 = J(pg, "() => ({ launch: window.__launch, open: jbAirportTaxi.isOpen() })")
    check('⑤-8 현지 호출 앱 Grab 1탭 → jbTaxi.launch(com.grabtaxi.passenger) · 시트 닫힘',
          l1['launch'] and l1['launch']['pkg'] == 'com.grabtaxi.passenger' and l1['open'] is False, l1)

    # 티켓 등록 후 필터 실동작 ------------------------------------------------
    add = J(pg, """() => { var now = Date.now(); jbAirportTaxi.clearTickets(); jbAirportTaxi.resetCooldown(); window.__sync = [];
      var t1 = jbAirportTaxi.addTicket({ dep:'PUS', arr:'BKK', arrTime: now + 20*60000, src:'manual' });
      return { t1: t1, tickets: jbAirportTaxi.getTickets(), sync: window.__sync.slice(-1) }; }""")
    sync_obj = json.loads(add['sync'][0]) if add.get('sync') else {}
    check('⑤-9 티켓 등록 — addTicket 로 PUS→BKK 저장(jb437_flights_v1) · AndroidBridge.syncFlightTicketsJson 으로 {home, tickets:[{dep,arr,arrTime}]} 동기화 (PII 없음 · dep/arr/arrTime 외 키 0)',
          add['t1']['ok'] and len(add['tickets']) == 1 and sync_obj.get('home') == 'KR' and len(sync_obj.get('tickets', [])) == 1
          and set(sync_obj['tickets'][0].keys()) == {'dep', 'arr', 'arrTime'} and sync_obj['tickets'][0]['dep'] == 'PUS' and sync_obj['tickets'][0]['arr'] == 'BKK', {'add': add, 'sync': sync_obj})

    pg.evaluate("() => { jbAirportTaxi.close(); jbAirportTaxi.resetCooldown(); }")
    r_pus = J(pg, "() => jbAirportTaxi.simulateEnter('PUS')")
    pg.wait_for_timeout(120)
    pus_open = J(pg, "() => jbAirportTaxi.isOpen()")
    pg.evaluate("() => { jbAirportTaxi.resetCooldown(); }")
    r_bk_enter = J(pg, "() => jbAirportTaxi.simulateEnter('BKK')")
    pg.wait_for_timeout(180)
    bk_ui = J(pg, "() => ({ open: jbAirportTaxi.isOpen(), tr: document.getElementById('v433AtSheet').getAttribute('data-v433-transition'), title: (document.getElementById('v433AtTitle')||{}).textContent||'', last: window.__v433LastShown })")
    pg.evaluate("() => { jbAirportTaxi.close(); }")
    check('⑤-10 티켓 기준 실동작 — simulateEnter(\'PUS\') 는 출발 공항이라 차단(departure_block · 시트 안 열림) · simulateEnter(\'BKK\') 는 도착 창(현재 → 도착 20분 후 = -30분~+6h 안) 이라 발동(arrival_window)',
          r_pus.get('shown') is False and r_pus.get('reason') == 'departure_block' and pus_open is False
          and r_bk_enter.get('shown') is True and r_bk_enter.get('reason') == 'arrival_window' and bk_ui['open'] and bk_ui['tr'] == 'ENTER', {'pus': r_pus, 'bkk': r_bk_enter, 'ui': bk_ui})

    # 국내선 BKK→CNX 티켓을 추가하면 같은 BKK 가 출발 공항이라 도착 창이어도 절대 차단 · CNX 는 아직 창 밖
    add2 = J(pg, """() => { var now = Date.now(); jbAirportTaxi.close(); jbAirportTaxi.resetCooldown();
      var t2 = jbAirportTaxi.addTicket({ dep:'BKK', arr:'CNX', arrTime: now + 600*60000, src:'manual' });
      var rB = jbAirportTaxi.simulateEnter('BKK'); jbAirportTaxi.close(); jbAirportTaxi.resetCooldown();
      var rC = jbAirportTaxi.simulateEnter('CNX'); jbAirportTaxi.close();
      return { t2: t2, n: jbAirportTaxi.getTickets().length, rB: rB, rC: rC }; }""")
    check('⑤-10b 국내선 BKK→CNX 추가 — BKK 는 다른 티켓(PUS→BKK) 도착 창 안이어도 출발 공항이라 절대 차단(departure_block) · CNX 는 도착까지 10시간 남아 창 밖(outside_window)',
          add2['t2']['ok'] and add2['n'] == 2 and add2['rB'].get('shown') is False and add2['rB'].get('reason') == 'departure_block'
          and add2['rC'].get('shown') is False and add2['rC'].get('reason') == 'outside_window', add2)

    # ENTER 알림 액션(force) — 알림의 [짐 찾았어 · 이동 수단 찾기] 탭 → 필터와 무관하게 시트 바로 오픈
    pg.evaluate("() => { jbAirportTaxi.close(); jbAirportTaxi.resetCooldown(); }")
    r_force = J(pg, "() => jbAirportTaxi.onAirportExit({ airportCode:'PUS', transition:'ENTER', action:'transport', force:true, fromNotification:true })")
    pg.wait_for_timeout(150)
    f_ui = J(pg, "() => ({ open: jbAirportTaxi.isOpen(), last: window.__v433LastShown })")
    pg.evaluate("() => { jbAirportTaxi.close(); jbAirportTaxi.resetCooldown(); }")
    check('⑤-11 ENTER 알림 [짐 찾았어 · 이동 수단 찾기] 액션 탭 — onAirportExit({transition:ENTER, action:transport, force:true}) → 출발 공항이어도 이동 수단 시트 바로 열림 · __v433LastShown.action=transport',
          r_force.get('shown') is True and f_ui['open'] and (f_ui['last'] or {}).get('transition') == 'ENTER' and (f_ui['last'] or {}).get('action') == 'transport'
          and (f_ui['last'] or {}).get('fromNotification') is True, {'r': r_force, 'ui': f_ui})

    # EXIT: BKK→CNX 티켓을 빼고 PUS→BKK 만 남긴 뒤 도착 공항 창에서 EXIT 발동
    pg.evaluate("""() => { var tk = jbAirportTaxi.getTickets(); for (var i=0;i<tk.length;i++){ if (tk[i].dep === 'BKK') jbAirportTaxi.removeTicket(tk[i].id); }
      jbAirportTaxi.close(); jbAirportTaxi.resetCooldown(); }""")
    r_exit = J(pg, "() => jbAirportTaxi.simulateExit('BKK')")
    pg.wait_for_timeout(150)
    ex_ui = J(pg, "() => ({ open: jbAirportTaxi.isOpen(), tr: document.getElementById('v433AtSheet').getAttribute('data-v433-transition'), sub: (document.getElementById('v433AtSub')||{}).textContent||'' })")
    pg.evaluate("() => { jbAirportTaxi.close(); jbAirportTaxi.resetCooldown(); }")
    check('⑤-12 EXIT 도착 공항 창 발동 — simulateExit(\'BKK\') shown · transition EXIT · 부제 "공항 이탈 감지"',
          r_exit.get('shown') is True and r_exit.get('transition') == 'EXIT' and r_exit.get('reason') == 'arrival_window' and ex_ui['open'] and ex_ui['tr'] == 'EXIT' and '공항 이탈 감지' in ex_ui['sub'], {'r': r_exit, 'ui': ex_ui})

    # 쿨다운 유지
    pg.evaluate("() => { jbAirportTaxi.close(); jbAirportTaxi.resetCooldown(); }")
    c1 = J(pg, "() => jbAirportTaxi.simulateEnter('BKK')"); pg.evaluate("() => { jbAirportTaxi.close(); }")
    c2 = J(pg, "() => jbAirportTaxi.simulateEnter('BKK')")
    pg.evaluate("() => { jbAirportTaxi.close(); jbAirportTaxi.resetCooldown(); }")
    check('⑤-13 쿨다운 30분 유지 — 같은 공항(BKK) 두 번째 ENTER 는 cooldown 으로 억제', c1.get('shown') is True and c2.get('shown') is False and c2.get('reason') == 'cooldown', {'c1': c1, 'c2': c2})

    # 7개 국어 시트 — 티켓 비우고 해외 공항(BKK) 폴백으로 표시 ----------------------------
    pg.evaluate("() => { jbAirportTaxi.clearTickets(); jbAirportTaxi.setHomeCountry('KR'); jbAirportTaxi.close(); jbAirportTaxi.resetCooldown(); }")
    print('\n[⑥ 7개 국어 — 알림 문구 · 두 갈래 시트 · 12Go 경고]')
    EXP = {
        'ko': ('공항 나오셨네요!', '숙소까지 택시나 공항버스 찾아 드릴까요?', '택시·픽업', '공항버스·공항철도', '목적지 복사', '대중교통 길찾기', 'Klook 교통권', '여행자 보험', '닫기', '짐 찾았어 · 이동 수단 찾기'),
        'en': ('You’re out of the airport!', 'Shall I find a taxi or airport bus to your hotel?', 'Taxi & pickup', 'Airport bus & rail', 'Copy destination', 'Public transit directions', 'Klook transit tickets', 'traveler insurance', 'Close', 'Got my bags · Find transport'),
        'ja': ('空港を出ましたね！', 'ホテルまでのタクシーか空港バスを探しましょうか？', 'タクシー・送迎', '空港バス・空港鉄道', '目的地をコピー', '公共交通の経路', 'Klook 交通チケット', '旅行保険', '閉じる', '荷物を受け取った · 交通手段を探す'),
        'zh': ('您已走出机场！', '要帮您找去酒店的出租车或机场巴士吗？', '出租车·接送', '机场巴士·机场铁路', '复制目的地', '公共交通路线', 'Klook 交通票', '旅行保险', '关闭', '拿到行李了 · 找交通方式'),
        'th': ('ออกจากสนามบินแล้วนะ!', 'ให้หาแท็กซี่หรือรถบัสสนามบินไปโรงแรมไหม?', 'แท็กซี่·รับส่ง', 'รถบัสสนามบิน·รถไฟฟ้าสนามบิน', 'คัดลอกปลายทาง', 'เส้นทางขนส่งสาธารณะ', 'ตั๋วเดินทาง Klook', 'ประกันการเดินทาง', 'ปิด', 'รับกระเป๋าแล้ว · หาวิธีเดินทาง'),
        'vi': ('Bạn đã ra khỏi sân bay!', 'Tìm taxi hay xe buýt sân bay đến khách sạn nhé?', 'Taxi & đón tiễn', 'Xe buýt & tàu sân bay', 'Sao chép điểm đến', 'Chỉ đường phương tiện công cộng', 'Vé di chuyển Klook', 'bảo hiểm du lịch', 'Đóng', 'Đã lấy hành lý · Tìm phương tiện'),
        'es': ('¡Ya saliste del aeropuerto!', '¿Te busco un taxi o un autobús del aeropuerto hasta el hotel?', 'Taxi y recogida', 'Autobús y tren del aeropuerto', 'Copiar destino', 'Ruta en transporte público', 'Billetes de transporte Klook', 'seguro de viaje', 'Cerrar', 'Ya tengo las maletas · Buscar transporte'),
    }
    lang_bad = []
    for lg in LANGS:
        pg.evaluate("(l) => { try{ localStorage.setItem('ui_lang_v1', l); }catch(e){} jbAirportTaxi.close(); jbAirportTaxi.resetCooldown(); jbAirportTaxi.refresh(); }", lg)
        rr = J(pg, "() => jbAirportTaxi.simulateEnter('BKK')")
        pg.wait_for_timeout(120)
        v = J(pg, """(function(){ function q(s){return document.querySelector(s);}
          return { title:(q('#v433AtTitle')||{}).textContent||'', msg:(q('#v433AtMsg')||{}).textContent||'', taxi:(q('#v433AtTaxiHead')||{}).textContent||'',
            transit:(q('#v433AtTransitHead')||{}).textContent||'', copy:(q('#v433AtCopyDest')||{}).textContent||'', tg:(q('#v433AtTransitGuideName')||{}).textContent||'',
            kt:(q('#v433AtKlookTransitName')||{}).textContent||'', warn:(q('#v433At12GoWarn')||{}).textContent||'', close:(q('#v433AtClose')||{}).textContent||'',
            bags:(window.jbAirportTaxi && typeof jbAirportTaxi.constants === 'function') ? '' : '' }; })()""")
        e = EXP[lg]
        ok = (rr.get('shown') is True and v['title'] == e[0] and v['msg'] == e[1] and v['taxi'] == e[2] and v['transit'] == e[3] and v['copy'] == e[4]
              and v['tg'] == e[5] and v['kt'] == e[6] and e[7] in v['warn'] and v['close'] == e[8])
        if not ok: lang_bad.append({'lang': lg, 'got': v})
        pg.evaluate("() => { jbAirportTaxi.close(); }")
    check('⑥-1 7개 국어 시트 — 제목·문구·택시·픽업 / 공항버스·공항철도 · 목적지 복사 · 대중교통 길찾기 · Klook 교통권 · 12Go 경고 · 닫기 각 언어로 표시', not lang_bad, lang_bad[:2])
    # 알림 문구(통합) + 액션 라벨 7개 국어 — JS T 테이블과 Kotlin AirportGeofenceTexts 양쪽
    tab = J(pg, """(function(){ var out={};
      ['ko','en','ja','zh','th','vi','es'].forEach(function(l){ try{ localStorage.setItem('ui_lang_v1', l); }catch(e){}
        out[l] = { line: '', bags: '' }; });
      return out; })()""")
    # JS T 는 내부 함수라 lang 을 바꿔 speak 로 얻을 수 있다 — tap 읽어주기로 notifLine 확인
    spoken_bad = []
    for lg in LANGS:
        pg.evaluate("(l) => { try{ localStorage.setItem('ui_lang_v1', l); }catch(e){} jbAirportTaxi.resetCooldown(); jbAirportTaxi.close(); }", lg)
        J(pg, "() => jbAirportTaxi.simulateEnter('BKK')"); pg.wait_for_timeout(80)
        pg.evaluate("() => { document.getElementById('v433AtSpeak').click(); }"); pg.wait_for_timeout(120)
        sp = J(pg, "() => window.__spoken")
        line = (sp or {}).get('t', '')
        e = EXP[lg]
        # 말할 때 숙소 이름이 뒤에 붙는다
        if not (line.startswith(e[0]) and e[1] in line): spoken_bad.append({'lang': lg, 'spoken': line})
        pg.evaluate("() => { jbAirportTaxi.close(); }")
    check('⑥-2 알림 문구 7개 국어(notifLine) — [♪] 읽어 주기가 "공항 나오셨네요! 숙소까지 택시나 공항버스 찾아 드릴까요?" 통합 문구를 각 언어로 읽음',
          not spoken_bad, spoken_bad[:2])
    kt_bags = {'ko': '짐 찾았어 · 이동 수단 찾기', 'en': 'Got my bags · Find transport', 'ja': '荷物を受け取った · 交通手段を探す', 'zh': '拿到行李了 · 找交通方式',
               'th': 'รับกระเป๋าแล้ว · หาวิธีเดินทาง', 'vi': 'Đã lấy hành lý · Tìm phương tiện', 'es': 'Ya tengo las maletas · Buscar transporte'}
    check('⑥-3 Kotlin 알림 액션 라벨 7개 국어 — [짐 찾았어 · 이동 수단 찾기] 각 언어 문구가 AirportGeofenceTexts 에 그대로 존재',
          all(v in fam for v in kt_bags.values()), [k for k, v in kt_bags.items() if v not in fam])
    pg.evaluate("() => { try{ localStorage.setItem('ui_lang_v1','ko'); }catch(e){} jbAirportTaxi.close(); jbAirportTaxi.resetCooldown(); jbAirportTaxi.refresh(); }")

    # ------------------------------------------------------------------
    print('\n[⑦ 설정 UI — 항공권 직접 추가·확인·삭제 · 홈 국가 · v435 공유 메일 자동 연결]')
    pg.evaluate("""() => { var now = Date.now(); jbAirportTaxi.clearTickets();
      jbAirportTaxi.addTicket({ dep:'PUS', arr:'BKK', arrTime: now + 20*60000, src:'manual' });
      jbAirportTaxi.addTicket({ dep:'HKT', arr:'BKK', arrTime: now + 600*60000, src:'manual' }); }""")
    pg.evaluate("() => { try{ window.__jb346h.ca(); }catch(e){} }"); pg.wait_for_timeout(300)
    pg.evaluate("() => { try{ document.getElementById('setBtn').click(); }catch(e0){} }"); pg.wait_for_timeout(700)
    pg.evaluate("() => { jbAirportTaxi.refresh(); var b=document.getElementById('v433AirportBox'); if(b && b.scrollIntoView) try{ b.scrollIntoView({block:'center'}); }catch(e1){} }"); pg.wait_for_timeout(350)
    box = J(pg, """(function(){ var b=document.getElementById('v433AirportBox'); if(!b) return {has:false};
      function tx(id){ return (document.getElementById(id)||{}).textContent||''; }
      return { has:true, inSet: !!b.closest('#setModal'), ticketSec: !!document.getElementById('v433AbTicketSec'),
        head: tx('v433AbTicketHead'), desc: tx('v433AbTicketDesc'), addTx: tx('v433AbAddBtn'), homeLbl: tx('v433AbHomeLbl'), homeNote: tx('v433AbHomeNote'),
        homeVal: (document.getElementById('v433AbHome')||{}).value, homeOpts: Array.prototype.map.call((document.getElementById('v433AbHome')||{options:[]}).options, function(o){ return o.value; }),
        rows: document.querySelectorAll('#v433AbTickets .v433AbTk').length, depPh: (document.getElementById('v433AbDep')||{}).placeholder||'', arrPh: (document.getElementById('v433AbArr')||{}).placeholder||'',
        tmType: (document.getElementById('v433AbArrTime')||{}).type||'' }; })()""")
    check('⑦-1 설정 안 항공권 기준 공항 알림 UI — #v433AirportBox 안 #v433AbTicketSec · 제목/설명 · 직접 추가 입력(출발·도착·도착시각 datetime-local) · 홈 국가 선택(기본 KR)',
          box.get('has') and box['inSet'] and box['ticketSec'] and box['head'] == '항공권 기준 공항 알림' and '도착 공항에서만' in box['desc'] and '항공권 직접 추가' in box['addTx']
          and box['homeLbl'] == '홈 국가' and box['homeVal'] == 'KR' and 'KR' in box['homeOpts'] and 'OTHER' in box['homeOpts'] and box['rows'] == 2
          and box['depPh'] != '' and box['arrPh'] != '' and box['tmType'] == 'datetime-local', box)

    # UI 로 새 항공권 추가 (CNX 도착) — 도착 시각은 미래
    add_ui = J(pg, """() => { var f = new Date(Date.now() + 36*3600*1000);
      function p2(n){ return (n<10?'0':'')+n; }
      var val = f.getFullYear()+'-'+p2(f.getMonth()+1)+'-'+p2(f.getDate())+'T'+p2(f.getHours())+':'+p2(f.getMinutes());
      window.__sync = [];
      document.getElementById('v433AbDep').value = 'bkk'; document.getElementById('v433AbDep').dispatchEvent(new Event('input', {bubbles:true}));
      document.getElementById('v433AbArr').value = 'cnx'; document.getElementById('v433AbArr').dispatchEvent(new Event('input', {bubbles:true}));
      document.getElementById('v433AbArrTime').value = val;
      document.getElementById('v433AbAddBtn').click();
      var rows = Array.prototype.map.call(document.querySelectorAll('#v433AbTickets .v433AbTk'), function(r){ return r.textContent; });
      return { tickets: jbAirportTaxi.getTickets(), rows: rows, sync: window.__sync.slice(-1), ls: localStorage.getItem('jb437_flights_v1') }; }""")
    tks = add_ui['tickets']
    cnx = [t for t in tks if t['dep'] == 'BKK' and t['arr'] == 'CNX']
    check('⑦-2 [항공권 직접 추가] UI — 소문자 입력 bkk/cnx → 대문자 저장 · 도착 시각과 함께 jb437_flights_v1 에 추가 · 목록에 "BKK → CNX" 표시 · 네이티브 동기화',
          len(tks) == 3 and len(cnx) == 1 and any('BKK → CNX' in r for r in add_ui['rows']) and len(add_ui['sync']) == 1
          and '"arr":"CNX"' in (add_ui['ls'] or '').replace(' ', ''), {'n': len(tks), 'rows': add_ui['rows']})

    # 과거 시각 거부
    past_try = J(pg, """() => { document.getElementById('v433AbDep').value='ICN'; document.getElementById('v433AbArr').value='BKK';
      document.getElementById('v433AbArrTime').value='2020-01-01T10:00';
      var before = jbAirportTaxi.getTickets().length; document.getElementById('v433AbAddBtn').click();
      return { before: before, after: jbAirportTaxi.getTickets().length }; }""")
    check('⑦-3 도착 시각이 지난 항공권은 거부 — 추가되지 않음(개수 그대로)', past_try['before'] == past_try['after'] == 3, past_try)

    # UI 삭제
    del_ui = J(pg, """() => { var btns = document.querySelectorAll('#v433AbTickets .v433AbTkDel'); window.__sync = [];
      var b = null; for (var i=0;i<btns.length;i++){ var row = btns[i].closest('.v433AbTk'); if (row && row.getAttribute('data-v433-arr') === 'CNX') b = btns[i]; }
      if (b) b.click(); return { n: jbAirportTaxi.getTickets().length, sync: window.__sync.length, rows: document.querySelectorAll('#v433AbTickets .v433AbTk').length }; }""")
    check('⑦-4 목록 [삭제] 버튼 — BKK → CNX 항공권 삭제 · 목록 2줄로 갱신 · 네이티브 동기화', del_ui['n'] == 2 and del_ui['rows'] == 2 and del_ui['sync'] >= 1, del_ui)

    # 홈 국가 변경
    home_chg = J(pg, """() => { var s = document.getElementById('v433AbHome'); window.__sync = [];
      s.value = 'TH'; s.dispatchEvent(new Event('change', {bubbles:true}));
      var a = { ls: localStorage.getItem('jb437_home_country_v1'), sync: window.__sync.slice(-1), cur: jbAirportTaxi.getHomeCountry() };
      s.value = 'KR'; s.dispatchEvent(new Event('change', {bubbles:true}));
      a.after = jbAirportTaxi.getHomeCountry(); return a; }""")
    check('⑦-5 홈 국가 선택 — TH 로 바꾸면 jb437_home_country_v1=TH · 동기화 payload home=TH · 다시 KR',
          home_chg['ls'] == 'TH' and home_chg['cur'] == 'TH' and ('"home":"TH"' in (home_chg['sync'][0] if home_chg['sync'] else '').replace(' ', '')) and home_chg['after'] == 'KR', home_chg)

    # v435 공유 메일 항공권 → 자동 연결
    pg.evaluate("() => { try{ var m=document.getElementById('setModal'); if(m) m.hidden=true; }catch(e){} jbSharedMail.close(); jbAirportTaxi.clearTickets(); window.__sync = []; }")
    fl = J(pg, "() => jbSharedMail.parse(%s)" % json.dumps(MAIL_FLIGHT))
    check('⑦-6 공유 항공권 파싱 v437 — depCode ICN · arrCode BKK · arrTime = 2027-03-01 13:20 KST(ms) · 기존 필드(KE651 · 노선 · 예약번호) 유지',
          fl['depCode'] == 'ICN' and fl['arrCode'] == 'BKK' and fl['arrTime'] > 0 and fl['flightNo'] == 'KE651' and fl['route'] == 'ICN → BKK' and fl['confirmNo'] == 'ABC1234567', fl)
    import datetime
    exp_ms = int(datetime.datetime(2027, 3, 1, 13, 20, tzinfo=datetime.timezone(datetime.timedelta(hours=9))).timestamp() * 1000)
    onrec = J(pg, "() => jbSharedMail.onReceive(%s)" % json.dumps(MAIL_FLIGHT))
    pg.wait_for_timeout(200)
    mail_ui = J(pg, """(function(){ var b=document.getElementById('v435SmBody'); return { open: jbSharedMail.isOpen(), title:(document.getElementById('v435SmTitle')||{}).textContent||'',
      body: b? b.innerText: '', link: !!document.getElementById('v435SmTicketLink'), tickets: jbAirportTaxi.getTickets(), ls: localStorage.getItem('jb437_flights_v1'), sync: window.__sync.slice(-1) }; })()""")
    check('⑦-7 메일 [공유] 항공권 → 자동 연결 — arrTime 13:20 정확히 파싱 · onReceive 가 jb437_flights_v1 에 ICN→BKK 티켓 저장 · 시트에 "도착 예정 2027-03-01 13:20" 행 + "공항 도착 알림에 연결됨" 안내 · 네이티브 동기화 · PII(승객 이름) 저장 0',
          abs(fl['arrTime'] - exp_ms) < 60000 and onrec.get('ticketLinked') is True and len(mail_ui['tickets']) == 1 and mail_ui['tickets'][0]['dep'] == 'ICN' and mail_ui['tickets'][0]['arr'] == 'BKK'
          and abs(mail_ui['tickets'][0]['arrTime'] - exp_ms) < 60000 and mail_ui['link'] and '2027-03-01 13:20' in mail_ui['body'] and '도착 예정' in mail_ui['body']
          and 'KIM' not in (mail_ui['ls'] or '') and 'MINSOO' not in (mail_ui['ls'] or '') and len(mail_ui['sync']) == 1,
          {'fl': fl, 'onrec': onrec, 'ui': {k: mail_ui[k] for k in ['open', 'title', 'link', 'tickets', 'ls']}, 'exp': exp_ms})
    pg.evaluate("() => { jbSharedMail.close(); jbAirportTaxi.close(); jbAirportTaxi.clearTickets(); jbAirportTaxi.resetCooldown(); }")
    try:
        pg.evaluate("""() => { try{ document.getElementById('setBtn').click(); }catch(e0){}
          ['aiModal','v265First','v355DealsPop','v355DealsBar','v420FirstDeal','v382NudgeModal','v382ErrModal','v341QrHint','v435SmWrap'].forEach(function(id){ var e=document.getElementById(id); if(e) e.hidden=true; });
          document.querySelectorAll('.promodal,.modal').forEach(function(m){ try{ if(m.id && m.id!=='setModal' && m.id!=='aiModal' && m.querySelector('.procard,.modalcard,.sheet')) m.hidden=true; }catch(e){} });
          var d=document.getElementById('v433AbDep'); if(d) d.value='';
          var a=document.getElementById('v433AbArr'); if(a) a.value='';
          var t=document.getElementById('v433AbArrTime'); if(t) t.value='';
          jbAirportTaxi.refresh(); }"""); pg.wait_for_timeout(500)
        pg.evaluate("() => { var b=document.getElementById('v433AirportBox'); if(b && b.scrollIntoView) try{ b.scrollIntoView({block:'center'}); }catch(e1){} }"); pg.wait_for_timeout(350)
        pg.screenshot(path=os.path.join(SHOTS, 'v437_02_settings_ticket_390.png'))
    except Exception as e:
        print('   [shot2]', str(e)[:120])

    # ------------------------------------------------------------------
    print('\n[⑧ 넘침 0 — 390px / 1280px · 콘솔/pageerror 0]')
    def overflow_check(pg_, label):
        return J(pg_, """(function(){ var out = { docW: document.documentElement.scrollWidth, win: window.innerWidth, bad: [] };
          var sel = ['#v433AtSheet', '#v433AtTaxiBranch', '#v433AtTransitBranch', '#v433At12GoWarn', '#v433AtGetTransfer', '#v433AtTransitGuide', '#v433AtHotel', '#v433AtApps'];
          sel.forEach(function(s){ var e = document.querySelector(s); if(!e) return; var r = e.getBoundingClientRect();
            if (r.width > 0 && (r.right > window.innerWidth + 1 || r.left < -1)) out.bad.push([s, Math.round(r.left), Math.round(r.right)]);
            if (e.scrollWidth > e.clientWidth + 1) out.bad.push([s + ':scroll', e.scrollWidth, e.clientWidth]); });
          var sh = document.querySelector('#v433AtSheet'); if (sh) { var sr = sh.getBoundingClientRect(); if (sr.right > window.innerWidth + 1) out.bad.push(['sheet', Math.round(sr.right)]); }
          return out; })()""")
    pg.evaluate("""() => { ['setModal','aiModal','v265First','v355DealsPop','v355DealsBar','v420FirstDeal','v382NudgeModal','v382ErrModal','v341QrHint','v435SmWrap'].forEach(function(id){ var e=document.getElementById(id); if(e) e.hidden=true; });
      jbAirportTaxi.clearTickets(); jbAirportTaxi.resetCooldown(); jbAirportTaxi.close(); }""")
    J(pg, "() => jbAirportTaxi.simulateEnter('BKK')"); pg.wait_for_timeout(250)
    ov390 = overflow_check(pg, '390')
    try: pg.screenshot(path=os.path.join(SHOTS, 'v437_01_sheet_bkk_enter_390.png'))
    except Exception as e: print('   [shot1b]', str(e)[:100])
    pg.evaluate("() => { jbAirportTaxi.close(); }")
    # 1280 뷰포트
    pg.set_viewport_size({'width': 1280, 'height': 900}); pg.wait_for_timeout(300)
    pg.evaluate("() => { jbAirportTaxi.resetCooldown(); }")
    J(pg, "() => jbAirportTaxi.simulateEnter('BKK')"); pg.wait_for_timeout(250)
    ov1280 = overflow_check(pg, '1280')
    try: pg.screenshot(path=os.path.join(SHOTS, 'v437_02_sheet_bkk_enter_1280.png'))
    except Exception as e: print('   [shot1280]', str(e)[:100])
    check('⑧-1 390px 시트 넘침 0 — 문서 폭 ≤ 화면 · 시트·두 갈래 카드·버튼·경고·숙소 카드가 화면 안 (scrollWidth 초과 0)',
          ov390['docW'] <= ov390['win'] + 1 and not ov390['bad'], ov390)
    check('⑧-2 1280px 시트 넘침 0 — 문서 폭 ≤ 화면 · 시트·카드 화면 안', ov1280['docW'] <= ov1280['win'] + 1 and not ov1280['bad'], ov1280)
    ctx.close()

    # ------------------------------------------------------------------
    print('\n[⑪ 추가 UI 수정 — 헤더 [매장]/[절전] 표시 규칙 · 가게 탭 1줄 · [새로 쓰기] · 취소 규정]')
    ctxo = br.new_context(viewport={'width': 1280, 'height': 900}, timezone_id='Asia/Seoul', color_scheme='light')
    ctxo.add_init_script("(function(){ try { var OD=Date; var FIX=new OD('2027-01-02T10:30:00+09:00').getTime(); function D(){ if(!(this instanceof D)) return new OD(FIX).toString(); if(arguments.length===0) return new OD(FIX); return new (Function.prototype.bind.apply(OD,[null].concat(Array.prototype.slice.call(arguments))))(); } D.now=function(){ return FIX; }; D.parse=OD.parse; D.UTC=OD.UTC; D.prototype=OD.prototype; window.Date=D; } catch(e){} })();")
    ctxo.add_init_script(H['BRIDGE']); ctxo.add_init_script(H['INIT_JS'])
    ctxo.add_init_script("try{ localStorage.setItem('jb420_first_closed_v1','2027-01-02'); localStorage.setItem('jb355_deals_pop_v1','2027-01-02'); localStorage.setItem('jb355_deals_bar_v1','2027-01-02'); localStorage.setItem('jb310_coach_done_v1','1'); localStorage.setItem('jb310_coach_n_v1','3'); localStorage.setItem('ai_onboard_done_v1','1'); }catch(e){}")
    ctxo.route('**/*', lambda route: route.continue_() if route.request.url.startswith('file://') else route.fulfill(status=200, content_type='application/json', body='{}'))
    pgo = ctxo.new_page(); oerrs = []; ocerrs = []; odlgs = []
    pgo.on('pageerror', lambda e: oerrs.append(str(e)[:400]))
    pgo.on('console', lambda m: ocerrs.append(m.text[:240]) if m.type == 'error' and 'Failed to load resource' not in m.text else None)
    pgo.on('dialog', lambda d: (odlgs.append(d.message), d.accept()))
    ALL_ERRS.append(oerrs); ALL_ERRS.append(ocerrs)
    pgo.goto('file://' + INDEX); pgo.wait_for_function("() => window.__bootDone === true", timeout=30000); pgo.wait_for_timeout(4300)
    pgo.evaluate(H['MOCK_JS']); pgo.evaluate(H['MOCK2_JS'])
    pgo.evaluate("() => { window.__jb381Loc = { lat: 13.75, lng: 100.56 }; }")
    pgo.evaluate(H['SEED_FN'], {'owner': True}); pgo.evaluate(H['SEED2_JS'], {'owner': True})
    pgo.evaluate("() => { try { window.jb389OwnerWin.checkAuth(true); } catch(e) {} }"); pgo.wait_for_timeout(2500)
    pgo.evaluate("() => { try { if (!jb410OwnerMode.isOn()) jb410OwnerMode.setOn(true); } catch(e) {} }"); pgo.wait_for_timeout(2500)
    hdr = pgo.evaluate("""() => {
      function d(id){ var e=document.getElementById(id); if(!e) return null; var cs=getComputedStyle(e); var r=e.getBoundingClientRect(); return { txt:e.textContent, disp:cs.display, w:Math.round(r.width), h:Math.round(r.height), cls:e.className }; }
      var root=document.documentElement;
      return { acct:root.classList.contains('v437OwnerAcct'), shopOn:root.classList.contains('v437ShopOn'), isOn:jb410OwnerMode.isOn(), ot:d('v427OwnerToggle'), pw:d('v431PowerToggle'),
        chips420: document.querySelectorAll('#v420ShopChips').length, chips431: document.querySelectorAll('#v431ShopChips').length,
        chips420Txt: Array.prototype.map.call(document.querySelectorAll('#v420ShopChips .v420ShopChip'), function(b){ return b.textContent; }),
        chips420Filters: Array.prototype.map.call(document.querySelectorAll('#v420ShopChips .v420ShopChip'), function(b){ return b.getAttribute('data-f'); }),
        fchips: document.querySelectorAll('#v389Fchips').length, fchipsTxt: Array.prototype.map.call(document.querySelectorAll('#v389Fchips .v419Chip'), function(b){ return b.textContent; }),
        fchipRows: document.querySelectorAll('#v389Win .v419SumBar').length, shopTabRows: document.querySelectorAll('#ch3App #v406ShopTab .v420ShopChips, #ch3App #v406ShopTab .v431ShopChips').length }; }""")
    check('⑪-1 오너 계정 + 매장 ON — [매장 ON] 과 [절전 ON/OFF] 둘 다 표시 (v437OwnerAcct · v437ShopOn 클래스)',
          hdr['isOn'] is True and hdr['acct'] and hdr['shopOn'] and hdr['ot'] and hdr['ot']['txt'] == '매장 ON' and hdr['ot']['disp'] not in ('none', '')
          and hdr['pw'] and hdr['pw']['txt'] == '절전 OFF' and hdr['pw']['disp'] not in ('none', '') and hdr['pw']['w'] > 0, hdr)
    check('⑪-2 가게 탭 상태 탭 줄 1줄만 — #v420ShopChips 1개(5탭: 전체·새 요청·승인·방문 대기·종료) · 중복 #v431ShopChips 0개 · 예약 현황 #v389Fchips 도 1줄 5탭',
          hdr['chips420'] == 1 and hdr['chips431'] == 0 and len(hdr['chips420Txt']) == 5 and hdr['chips420Filters'] == ['all', 'new', 'approved', 'pending', 'closed']
          and all(hdr['chips420Txt'][i].startswith(p) for i, p in enumerate(['전체', '새 요청', '승인', '방문 대기', '종료']))
          and hdr['fchips'] == 1 and len(hdr['fchipsTxt']) == 5 and hdr['fchipRows'] == 1 and hdr['shopTabRows'] == 1, hdr)

    # 매장 OFF(유저 모드) → [매장 OFF] 보임 + [절전] 숨김
    pgo.evaluate("() => { jb410OwnerMode.setOn(false); }"); pgo.wait_for_timeout(1600)
    off = pgo.evaluate("""() => {
      function d(id){ var e=document.getElementById(id); if(!e) return null; var cs=getComputedStyle(e); return { txt:e.textContent, disp:cs.display, cls:e.className, hiddenAttr:e.getAttribute('aria-hidden') }; }
      var root=document.documentElement;
      return { acct:root.classList.contains('v437OwnerAcct'), shopOn:root.classList.contains('v437ShopOn'), isOn:jb410OwnerMode.isOn(), ot:d('v427OwnerToggle'), pw:d('v431PowerToggle') }; }""")
    check('⑪-3 오너 계정 + 매장 OFF(유저 모드) — [매장 OFF] 는 그대로 보임(display≠none · 누르면 다시 매장 ON) · [절전] 은 숨김(display none · v437Hide) · v437ShopOn 해제',
          off['isOn'] is False and off['acct'] is True and off['shopOn'] is False and off['ot'] and off['ot']['txt'] == '매장 OFF' and off['ot']['disp'] != 'none'
          and off['pw'] and off['pw']['disp'] == 'none' and 'v437Hide' in (off['pw']['cls'] or ''), off)
    pgo.evaluate("() => { try { document.getElementById('v427OwnerToggle').click(); } catch(e) {} }"); pgo.wait_for_timeout(1600)
    back = pgo.evaluate("""() => { function d(id){ var e=document.getElementById(id); if(!e) return null; var cs=getComputedStyle(e); return { txt:e.textContent, disp:cs.display, cls:e.className }; }
      var root=document.documentElement; return { isOn:jb410OwnerMode.isOn(), shopOn:root.classList.contains('v437ShopOn'), ot:d('v427OwnerToggle'), pw:d('v431PowerToggle') }; }""")
    check('⑪-4 [매장 OFF] 를 누르면 다시 매장 ON — [매장 ON] + [절전 OFF] 둘 다 표시로 복귀',
          back['isOn'] is True and back['shopOn'] is True and back['ot'] and back['ot']['txt'] == '매장 ON' and back['ot']['disp'] != 'none'
          and back['pw'] and back['pw']['txt'] == '절전 OFF' and back['pw']['disp'] != 'none', back)

    # 일반(비오너) 계정 → 둘 다 숨김
    pgo.evaluate("() => { Object.defineProperty(window.jb410OwnerMode, 'isOwnerAccount', { value: function(){ return false; }, configurable: true }); try { jb431Polish.tick(); } catch(e) {} }"); pgo.wait_for_timeout(1300)
    non = pgo.evaluate("""() => { function d(id){ var e=document.getElementById(id); if(!e) return null; var cs=getComputedStyle(e); return { txt:e.textContent, disp:cs.display, cls:e.className }; }
      var root=document.documentElement; return { acct:root.classList.contains('v437OwnerAcct'), shopOn:root.classList.contains('v437ShopOn'), ot:d('v427OwnerToggle'), pw:d('v431PowerToggle') }; }""")
    check('⑪-5 일반(비오너) 계정 — [매장] · [절전] 토글 둘 다 숨김 (v437OwnerAcct 없음 · display none)',
          non['acct'] is False and non['shopOn'] is False and non['ot'] and non['ot']['disp'] == 'none' and non['pw'] and non['pw']['disp'] == 'none', non)
    pgo.evaluate("() => { Object.defineProperty(window.jb410OwnerMode, 'isOwnerAccount', { value: window.__origAcctFn || (window.__origAcctFn = null) || null, configurable: true }); }")
    pgo.close()
    # 새 페이지에서 오너 모달(새로 쓰기 · 취소 규정) 검증 — 비오너 mock 잔재 없이 새로 부팅
    ctxo.close()
    ctxo = br.new_context(viewport={'width': 1280, 'height': 900}, timezone_id='Asia/Seoul', color_scheme='light')
    ctxo.add_init_script("(function(){ try { var OD=Date; var FIX=new OD('2027-01-02T10:30:00+09:00').getTime(); function D(){ if(!(this instanceof D)) return new OD(FIX).toString(); if(arguments.length===0) return new OD(FIX); return new (Function.prototype.bind.apply(OD,[null].concat(Array.prototype.slice.call(arguments))))(); } D.now=function(){ return FIX; }; D.parse=OD.parse; D.UTC=OD.UTC; D.prototype=OD.prototype; window.Date=D; } catch(e){} })();")
    ctxo.add_init_script(H['BRIDGE']); ctxo.add_init_script(H['INIT_JS'])
    ctxo.add_init_script("try{ localStorage.setItem('jb420_first_closed_v1','2027-01-02'); localStorage.setItem('jb355_deals_pop_v1','2027-01-02'); localStorage.setItem('jb355_deals_bar_v1','2027-01-02'); localStorage.setItem('jb310_coach_done_v1','1'); localStorage.setItem('jb310_coach_n_v1','3'); localStorage.setItem('ai_onboard_done_v1','1'); }catch(e){}")
    ctxo.route('**/*', lambda route: route.continue_() if route.request.url.startswith('file://') else route.fulfill(status=200, content_type='application/json', body='{}'))
    pgo = ctxo.new_page(); oerrs2 = []; ocerrs2 = []
    pgo.on('pageerror', lambda e: oerrs2.append(str(e)[:400]))
    pgo.on('console', lambda m: ocerrs2.append(m.text[:240]) if m.type == 'error' and 'Failed to load resource' not in m.text else None)
    pgo.on('dialog', lambda d: (odlgs.append(d.message), d.accept()))
    ALL_ERRS.append(oerrs2); ALL_ERRS.append(ocerrs2)
    pgo.goto('file://' + INDEX); pgo.wait_for_function("() => window.__bootDone === true", timeout=30000); pgo.wait_for_timeout(4300)
    pgo.evaluate(H['MOCK_JS']); pgo.evaluate(H['MOCK2_JS'])
    pgo.evaluate("() => { window.__jb381Loc = { lat: 13.75, lng: 100.56 }; }")
    pgo.evaluate(H['SEED_FN'], {'owner': True}); pgo.evaluate(H['SEED2_JS'], {'owner': True})
    pgo.evaluate("() => { try { window.jb389OwnerWin.checkAuth(true); } catch(e) {} }"); pgo.wait_for_timeout(2500)
    pgo.evaluate("() => { try { if (!jb410OwnerMode.isOn()) jb410OwnerMode.setOn(true); } catch(e) {} }"); pgo.wait_for_timeout(2000)
    pgo.evaluate("() => { try { if (jb402TabletDesktop.isSplit()) jb402TabletDesktop.exitSplit(true); } catch(e){} jb381.owner.open('shp_my'); }")
    pgo.wait_for_timeout(1800)
    mo = pgo.evaluate("""() => {
      var om=document.getElementById('v381OwnerModal'); var f=jb381.owner.state().form;
      var fb=document.getElementById('v437OwnerFreshBtn'); var r=fb? fb.getBoundingClientRect() : null;
      var rule=document.getElementById('v394CancelRule'); var sp=rule? rule.querySelector(':scope > span') : null; var sr=sp? sp.getBoundingClientRect():null;
      var lineH = sp? parseFloat(getComputedStyle(sp).lineHeight)||20 : 0;
      return { modalOpen: !!(om && !om.hidden), openWin: !!document.getElementById('v389OpenWinBtn'), openWinTxt: om? (om.innerText.indexOf('예약 현황 창 열기')>=0):false,
        fresh: fb? { txt:fb.textContent, cls:fb.className, act:fb.getAttribute('data-v381-act'), w:Math.round(r.width), h:Math.round(r.height) } : null,
        cancelPolicyInput: !!document.getElementById('v381OBCancelPolicy'), cancelAnyo: om? (om.innerText.indexOf('취소 안내')>=0):false,
        ruleSpan: sp? sp.textContent : null, ruleSpanH: sr? Math.round(sr.height):0, ruleSpanLineH: Math.round(lineH),
        ruleChips: Array.prototype.map.call(document.querySelectorAll('#v394CancelRuleSeg .v394SegBtn'), function(b){ return b.textContent; }),
        ruleTxtAll: rule? rule.innerText : '',
        name: f.name, photos: (f.photos||[]).length, sections: (f.sections||[]).length, sub: f.subCategory, catLabel: f.categoryLabel, cat: f.category,
        shopName: jb381.owner.state().shop? jb381.owner.state().shop.name : null, shopId: jb381.owner.state().shop? jb381.owner.state().shop.shopId : null }; }""")
    check('⑪-6 오너 창 상단 — [예약 현황 창 열기] 제거(#v389OpenWinBtn 없음 · 문구 없음) · [새로 쓰기] 버튼(#v437OwnerFreshBtn · text 새로 쓰기 · v381BtnSm 같은 크기/위치 · data-v381-act=ownerFreshStart)',
          mo['modalOpen'] and mo['openWin'] is False and mo['openWinTxt'] is False and mo['fresh'] and mo['fresh']['txt'] == '새로 쓰기' and 'v381BtnSm' in mo['fresh']['cls']
          and mo['fresh']['act'] == 'ownerFreshStart' and mo['fresh']['w'] > 40 and mo['fresh']['h'] >= 28, mo)
    check('⑪-7 9. 안내 — 자유 텍스트 [취소 안내] 입력칸 없음(#v381OBCancelPolicy 없음 · "취소 안내" 문구 없음) · 라벨 "취소 규정" 1줄 · 버튼식 [제한 없음 · N시간 전까지 · N일 전까지 · 취소 불가]',
          mo['cancelPolicyInput'] is False and mo['cancelAnyo'] is False and mo['ruleSpan'] == '취소 규정' and mo['ruleSpanH'] <= mo['ruleSpanLineH'] + 4
          and len(mo['ruleChips']) == 4 and mo['ruleChips'][0] == '제한 없음' and '취소 불가' in mo['ruleChips'] and 'N일 전까지' in mo['ruleChips']
          and '유저 예약 전 재확인' not in mo['ruleTxtAll'], mo)
    pgo.screenshot(path=os.path.join(SHOTS, 'v437_03_owner_fresh_1280.png'))

    pgo.evaluate("""() => { window.__net=[]; try{ var of=window.fetch; window.fetch=function(u,o){ window.__net.push([String(u), (o&&o.method)||'GET']); return of.apply(this, arguments); }; }catch(e){}
      try{ var oo=XMLHttpRequest.prototype.open; XMLHttpRequest.prototype.open=function(m,u){ window.__net.push([String(u), String(m)]); return oo.apply(this, arguments); }; }catch(e){} }""")
    odlgs[:] = []
    pgo.evaluate("() => { document.getElementById('v437OwnerFreshBtn').click(); }"); pgo.wait_for_timeout(1300)
    af = pgo.evaluate("""() => { var f=jb381.owner.state().form; var W=jb381.owner.state(); var shop=W.shop;
      var writes=(window.__net||[]).filter(function(x){ var m=String(x[1]||'GET').toUpperCase(); return m!=='GET' && m!=='HEAD' && m!=='OPTIONS'; });
      return { formName: f.name, photos:(f.photos||[]).length, sections:(f.sections||[]).length, hours: f.hours, sub:f.subCategory, catLabel:f.categoryLabel,
        nameInput: (document.getElementById('v381OBName')||{}).value, addrInput: (document.getElementById('v381OBAddress')||{}).value,
        photoDom: document.querySelectorAll('#v381PhotoGrid .v381Photo, #v381PhotoGrid img').length,
        date: W.date, slots: (W.slots||[]).length, calDays: W.calDays, schedSectionId: W.schedSectionId,
        shopName: shop? shop.name : null, shopId: shop? shop.shopId : null, shopCount: (W.shops||[]).length, tab: W.tab,
        writes: writes.slice(), fresh: window.__v437Fresh||null, note: (document.getElementById('v381OwnerNote')||{}).textContent||'' }; }""")
    check('⑪-8 [새로 쓰기] 클릭 — 확인창 1회("입력된 가게 정보·사진·메뉴·시간표를 모두 비울까요? 저장 버튼을 누르기 전에는 기존 가게가 지워지지 않습니다.") → 이름·주소·사진·섹션/품목·시간표·세부 카테고리 전부 빈 값 · 저장된 가게(방콕 지겹소 · shp_my)는 그대로 · 서버 쓰기 요청 0건',
          len(odlgs) == 1 and odlgs[0] == '입력된 가게 정보·사진·메뉴·시간표를 모두 비울까요? 저장 버튼을 누르기 전에는 기존 가게가 지워지지 않습니다.'
          and af['formName'] == '' and af['nameInput'] == '' and af['addrInput'] == '' and af['photos'] == 0 and af['photoDom'] == 0 and af['sections'] == 0
          and af['sub'] == '' and af['catLabel'] == '' and af['date'] == '' and af['slots'] == 0 and af['calDays'] is None
          and af['shopName'] == '방콕 지겹소' and af['shopId'] == 'shp_my' and af['shopCount'] >= 1 and af['writes'] == [] and af['tab'] == 'basic', {'dlgs': odlgs, 'af': af})
    ctxo.close()
    br.close()

    print('\n[⑨ 콘솔·페이지 오류]')
    allerr = [e for grp in ALL_ERRS for e in grp]
    check('⑨-1 콘솔 오류 · 페이지 오류 0', len(allerr) == 0, allerr[:5])

print('\n[⑩ 대표 캡처]')
shots = sorted(os.listdir(SHOTS)) if os.path.isdir(SHOTS) else []
check('⑩-1 대표 캡처 2장 이상 work/v437-shots/ 저장', len(shots) >= 2, shots)

print('\n==============================')
print('RESULT  PASS=%d  FAIL=%d' % (PASS, FAIL))
if FAILS: print('FAILS:', FAILS)
sys.exit(1 if FAIL else 0)
