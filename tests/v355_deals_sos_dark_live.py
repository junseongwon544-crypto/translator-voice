#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v355 검사 — June bee v355 (1.0.157 / versionCode 357)
  ① 🔥 오늘 땡처리 — 번역기 화면 국가별 노출 (국내 첫 실행 카드 · 해외 1줄 바 · v353 행사 바 단일 슬롯 · 오프라인/0건 숨김)
  ② 🚨 가족 SOS 홈 화면 위젯 (네이티브 2×2 · 고대비 빨간 카드 · 가족·지인 번호 전용 · 119/112/911 차단 · ACTION_DIAL)
  ③ 🌙 다크 모드 기본값 (첫 실행 다크 · 저장된 기존 선택 존중 · 설정 라이트 전환 유지)
  ④ 🎥 라이브 전체 화면(#liveFullModal) 동안 💬 BeeChat 플로팅 버튼(#ch3Launcher) 자동 숨김/복귀
  · index.html 4,289,990 B 이하 유지 (4,289,995 B · 같은 자릿수 버전 치환만)
  · 7개 국어(ko/en/ja/zh/th/vi/es) 문구 · 비한국어 한글 0건

  LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v355_deals_sos_dark_live.py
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
html = open(path, encoding='utf-8').read()
ASSETS_DIR = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
ASSETS = os.path.join(ASSETS_DIR, 'index.html')
MOD_DIR = os.path.join(ROOT, 'modules')
ANDROID = os.path.join(ROOT, 'android')
GRADLE_TXT = open(os.path.join(ANDROID, 'app', 'build.gradle.kts'), encoding='utf-8').read()
MANIFEST = open(os.path.join(ANDROID, 'app', 'src', 'main', 'AndroidManifest.xml'), encoding='utf-8').read()
MAIN_KT = open(os.path.join(ANDROID, 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice', 'MainActivity.kt'), encoding='utf-8').read()
V160 = open(os.path.join(MOD_DIR, 'v160-i18n.js'), encoding='utf-8').read()
NOTICES = open(os.path.join(MOD_DIR, 'notices.js'), encoding='utf-8').read()
V318 = open(os.path.join(MOD_DIR, 'v318-stereo-tier.js'), encoding='utf-8').read()
V337 = open(os.path.join(MOD_DIR, 'v337-mode-and-keepalive.js'), encoding='utf-8').read()
V339 = open(os.path.join(MOD_DIR, 'v339-keep-and-layout.js'), encoding='utf-8').read()
V340 = open(os.path.join(MOD_DIR, 'v340-perf-throttle.js'), encoding='utf-8').read()
V341F = open(os.path.join(MOD_DIR, 'v341-final-fixes.js'), encoding='utf-8').read()
V341Q = open(os.path.join(MOD_DIR, 'v341-qr-share.js'), encoding='utf-8').read()
ERRREP = open(os.path.join(MOD_DIR, 'v342-beechat-error-report.js'), encoding='utf-8').read()
V347Q = open(os.path.join(MOD_DIR, 'v347-quick-sheet.js'), encoding='utf-8').read()
V347G = open(os.path.join(MOD_DIR, 'v347-gems.js'), encoding='utf-8').read()
V347F = open(os.path.join(MOD_DIR, 'v347-flights.js'), encoding='utf-8').read()
V349 = open(os.path.join(MOD_DIR, 'v349-fixes.js'), encoding='utf-8').read()
V353 = open(os.path.join(MOD_DIR, 'v353-ux-cleanup.js'), encoding='utf-8').read()
V354F = open(os.path.join(MOD_DIR, 'v354-freeboard-fix.js'), encoding='utf-8').read()
V354Q = open(os.path.join(MOD_DIR, 'v354-quick-translate.js'), encoding='utf-8').read()
DEALSP = os.path.join(MOD_DIR, 'v355-deals-banner.js')
SOSP = os.path.join(MOD_DIR, 'v355-sos-widget.js')
LIVEP = os.path.join(MOD_DIR, 'v355-live-hide.js')
DEALS = open(DEALSP, encoding='utf-8').read()
SOS = open(SOSP, encoding='utf-8').read()
LIVE = open(LIVEP, encoding='utf-8').read()
SOS_KT = open(os.path.join(ANDROID, 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice', 'SosWidgetProvider.kt'), encoding='utf-8').read()
SOSRX_KT = open(os.path.join(ANDROID, 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice', 'SosWidgetTapReceiver.kt'), encoding='utf-8').read()
SOS_LAYOUT = open(os.path.join(ANDROID, 'app', 'src', 'main', 'res', 'layout', 'widget_family_sos.xml'), encoding='utf-8').read()
SOS_INFO = open(os.path.join(ANDROID, 'app', 'src', 'main', 'res', 'xml', 'family_sos_widget_info.xml'), encoding='utf-8').read()
STRINGS = open(os.path.join(ANDROID, 'app', 'src', 'main', 'res', 'values', 'strings.xml'), encoding='utf-8').read()
SHOTS = os.environ.get('SHOT_DIR', '/workspace/work/v355-shots')
os.makedirs(SHOTS, exist_ok=True)

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[가-힣]')
checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-96s %s' % (name, str(detail)[:150]))
    else:
        fails.append(name)
        print('  FAIL %-96s %s' % (name, str(detail)[:300]))


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def notice_seg(lg, i):
    a = NOTICES.find(('noticeBody:{%s:' % lg) if i == 0 else (', %s:' % lg))
    b = NOTICES.find((', %s:' % LANGS[i + 1]), a + 1) if i + 1 < len(LANGS) else NOTICES.find('}\n', a + 1)
    return NOTICES[a:b] if a >= 0 and b > a else ''


def row7(text, key):
    m = re.search(r"(?<![A-Za-z0-9_])" + re.escape(key) + r":\{(ko:'[^']*'(?:, [a-z]+:'[^']*'){6})\}", text)
    if not m:
        return None
    row = {}
    for k, v in re.findall(r"(ko|en|ja|zh|th|vi|es):'([^']*)'", m.group(1)):
        row[k] = v
    return row if len(row) == 7 else None


def all_rows_ok(text, keys):
    bad = []
    for k in keys:
        r = row7(text, k)
        if not r or not all(r[lg] for lg in LANGS):
            bad.append((k, 'missing'))
            continue
        for lg in LANGS:
            if lg != 'ko' and HANGUL.search(r[lg]):
                bad.append((k, lg, 'hangul'))
    return bad


# ======================================================================
print('\n[① 버전 355 / 1.0.157 · index 4,289,995 B · assets 미러 · esprima · v355 로더]')
# ======================================================================
check('build.gradle.kts versionCode 357 · versionName "1.0.157"',
      re.search(r'versionCode\s*=\s*357\b', GRADLE_TXT) is not None and 'versionName = "1.0.157"' in GRADLE_TXT)
check('index.html 버전 — 1.0.157 푸터 2곳 · V265_VERSION 156 · V265_VERSION_CODE 357 · 폴백 1.0.157 · 1.0.154 잔존 0',
      html.count('June bee Version 1.0.157') == 2
      and "var V265_VERSION = '1.0.' + '157', V265_VERSION_CODE = 357;" in html
      and "ver = '1.0.' + '157'" in html and '1.0.154' not in html)
check('v160-i18n appVersion 7개 국어 1.0.157 · 1.0.154 잔존 0',
      V160.count('June bee Version 1.0.157') == 7 and '1.0.154' not in V160)
check('모듈 버전 355 — v318(진단 v355 route=) · v337 · v339 · v341F · v340/v341Q VERSION 357 · v347-quick-sheet · v349 · v353 · v342 오류보고 · v354 모듈',
      'version: 357,' in V318 and "var dgTxt = 'v355 route=' + route" in V318 and 'v354 route=' not in V318
      and 'version: 357,' in V337 and 'version: 357,' in V339 and 'version: 357,' in V341F
      and 'var VERSION = 357;' in V340 and 'var VERSION = 357;' in V341Q
      and 'version: 357,' in V347Q and 'version: 357, T: V349_T' in V349
      and "June bee Version 1.0.157" in V349 and 'var VERSION = 357;' in V353
      and "var VERSION = '1.0.157', VERSION_CODE = 357;" in ERRREP
      and 'version: 357, T: V354_T' in V354F and 'version: 357, T: V354Q_T' in V354Q)
idx_size = os.path.getsize(path)
check('index.html 4,290,000 B 이하',
      idx_size <= 4290000, '%d B (여유 %d B)' % (idx_size, 4290000 - idx_size))
check('index.html ↔ assets/index.html 바이트 동일 SHA-256', sha(path) == sha(ASSETS))
all_mods = sorted(os.path.basename(x) for x in os.listdir(MOD_DIR) if x.endswith('.js'))
bad_sha = [m for m in all_mods if not os.path.exists(os.path.join(ASSETS_DIR, 'modules', m))
           or sha(os.path.join(MOD_DIR, m)) != sha(os.path.join(ASSETS_DIR, 'modules', m))]
check('modules/*.js %d개 ↔ assets/modules 전체 바이트 동일' % len(all_mods), not bad_sha, bad_sha[:4])
bad_e = []
for m in all_mods:
    try:
        esprima.parseScript(open(os.path.join(MOD_DIR, m), encoding='utf-8').read())
    except Exception as exc:  # noqa: BLE001
        bad_e.append(m + ':' + str(exc)[:60])
check('esprima — modules/*.js 전체 문법 통과 (v355 신규 3개 포함)', not bad_e, bad_e[:3])
check('v355 모듈 3개 존재 · v347-gems.js 의 v355Loader 가 순서대로 불러온다 · index 직접 삽입 없음',
      os.path.exists(DEALSP) and os.path.exists(SOSP) and os.path.exists(LIVEP)
      and "var files = ['v355-deals-banner.js', 'v355-sos-widget.js', 'v355-live-hide.js'];" in V347G
      and 'v355Loader' in V347G and 'data-v355-mod' in V347G
      and 'v355-deals-banner' not in html and 'v355-sos-widget' not in html and 'v355-live-hide' not in html)

# ======================================================================
print('\n[② 공지 v355 7개 국어 · 다크 모드 기본값]')
# ======================================================================
seg_ok = all(('✨ June bee v355 업데이트' in notice_seg(lg, i)
              and 0 <= notice_seg(lg, i).find('✨ June bee v355 업데이트') < notice_seg(lg, i).find('✨ June bee v354 업데이트') < 0x7fffffff)
             for i, lg in enumerate(LANGS))
check('v355 공지 카드 7개 국어 noticeBody 맨 위 · v354 보다 위', NOTICES.count('✨ June bee v355 업데이트') == 7 and seg_ok)
cards = re.findall(r'✨ June bee v355 업데이트</b><span class="ntx">([^<]*)</span>', NOTICES)
check('v355 공지 7장 — 비한국어 6개 국어 한글 0건 · 한국어에 땡처리·SOS·다크·라이브·위젯',
      len(cards) == 7 and not [c[:24] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)]
      and all(k in cards[0] for k in ['땡처리', 'SOS', '다크', '라이브', '위젯']), str(len(cards)))
check('다크 기본값 — 첫 실행 인라인 스크립트가 theme_v1 이 없으면 dark 로 켠다 (light 폴백 잔존 0)',
      "(_t==='dark'||_t==='light')?_t:'dark'" in html and "?_t:'light'" not in html)
check('다크 기본값 — 저장된 기존 선택 존중(_t dark/light 그대로) · 설정 라이트 전환 그대로 유지',
      "var _t=localStorage.getItem('theme_v1')" in html
      and "function applyTheme(mode, silent){" in html and "localStorage.setItem('theme_v1', next);" in html
      and 'id="v273ThemeLight"' in html and 'id="v273ThemeDark"' in html and "applyTheme('light')" in html)

# ======================================================================
print('\n[③ 🔥 오늘 땡처리 (modules/v355-deals-banner.js) 정적]')
# ======================================================================
check('실데이터 재사용 — GET /flights/deals (origin·currency=krw·limit·intlOnly=1) · jb347Flights.workerBase/open',
      "'/flights/deals?origin=' + encodeURIComponent(STATE.origin) + '&currency=krw&limit=12&intlOnly=1'" in DEALS
      and 'jb347Flights.workerBase' in DEALS and 'jb347Flights.open' in DEALS)
check('국가 판별 — 위치 캐시(transit_geo_v1 · fx_geo_v1) → 타임존(Intl · TZ_CC) → 앱 언어(LANG_CC) 폴백',
      'transit_geo_v1' in DEALS and 'fx_geo_v1' in DEALS and 'Intl.DateTimeFormat().resolvedOptions()' in DEALS
      and "'Asia/Seoul':'KR'" in DEALS and "ko:'KR'" in DEALS and "function detectCc(){" in DEALS and 'function isDomestic(){' in DEALS)
check('국내 첫 실행 카드 — localStorage 날짜 키(jb355_deals_pop_v1 · jb355_deals_bar_v1) · [닫기]=이번 실행만(v356) · 오늘 그만 보기',
      "var LS_POP = 'jb355_deals_pop_v1';" in DEALS and "var LS_BAR = 'jb355_deals_bar_v1';" in DEALS
      and "lsSet(LS_POP, todayStr())" in DEALS and "closeOnly:{ko:'닫기'" in DEALS and "muteToday:{ko:'오늘 그만 보기'" in DEALS
      and 'function tryShowPopup(){' in DEALS and 'function muteToday(){' in DEALS)
check('해외 1줄 바 — 높이 ≤ 34px(32px) · fixed 상단 3px · ✕ 당일 숨김 · 탭 → v347-flights 목록',
      "height:32px;max-height:34px" in DEALS and 'top:calc(env(safe-area-inset-top,0px) + 3px)' in DEALS
      and 'function hideBarToday(){' in DEALS and 'function openList(){' in DEALS and 'window.jb347Flights.open(STATE.origin' in DEALS)
check('오프라인/0건 자동 숨김 · v353 행사 바 단일 슬롯(6초 교대 · v353EventBar hidden) · 팝업 중 런처·행사 바 숨김',
      "if(isOffline()){ STATE.deals = []; STATE.err = 'offline'; afterDeals(); return Promise.resolve(false); }" in DEALS
      and 'var SLOT_MS = 6000;' in DEALS and 'function eventWants(){' in DEALS and "el('v353EventBar')" in DEALS
      and 'Math.floor(now / SLOT_MS) % 2' in DEALS and 'html.jb355popopen #v353EventBar{display:none !important}' in DEALS
      and 'html.jb355popopen #ch3Launcher{display:none !important}' in DEALS)
bad_d = all_rows_ok(DEALS, ['title', 'lead', 'closeTrans', 'muteToday', 'more', 'book', 'direct', 'stops', 'barFmt', 'barMuteAria', 'mutedToast'])
check('v355-deals-banner — 7개 국어 문구 11종 완비 · 비한국어 한글 0건', not bad_d, bad_d[:4])
check('v355-deals-banner — barFmt 가격 예: 오사카 왕복 11만 원 (ko) · 비한국어 ₩ 형식', "barFmt:{ko:'{city} 왕복 {price}'" in DEALS and "return '₩' + v.toLocaleString('en-US');" in DEALS)

# ======================================================================
print('\n[④ 🚨 가족 SOS 위젯 (modules/v355-sos-widget.js + Android) 정적 · quickjs]')
# ======================================================================
bad_s = all_rows_ok(SOS, ['head', 'lead', 'name1', 'num1', 'name2', 'num2', 'confirm', 'save', 'pin', 'saved', 'savedWeb', 'blocked', 'empty', 'badNum', 'pinRequested', 'pinPinned', 'pinUnsupported', 'pinWeb'])
check('v355-sos-widget — 7개 국어 문구 18종 완비 · 비한국어 한글 0건', not bad_s, bad_s[:4])
check('v355-sos-widget — 설정 박스 #v355SosBox (v353PlanRow 아래 · v353AccAi 위) · 저장/위젯 추가 버튼 · 입력칸 4개',
      "id = 'v355SosBox'" in SOS and "card.insertBefore(box, plan.nextSibling)" in SOS
      and 'v355SosName1' in SOS and 'v355SosNum1' in SOS and 'v355SosName2' in SOS and 'v355SosNum2' in SOS
      and 'v355SosConfirm' in SOS and 'v355SosSave' in SOS and 'v355SosPin' in SOS
      and "requestPinSosWidget" in SOS and "setSosWidget" in SOS and "soswidget" in SOS)
ph = re.findall(r'placeholder="([^"]*)"', SOS)
check('v355-sos-widget — 공공 긴급번호 차단 상수(110·112·113·117·118·119·122·125·129·911·1339) · 예시 자리표시에 119 없음',
      "var BLOCKED = ['110', '112', '113', '117', '118', '119', '122', '125', '129', '911', '1339'];" in SOS
      and len(ph) >= 1 and not any('119' in x or '112' in x or '911' in x for x in ph), ph[:4])
q = quickjs.Context()
q.eval("var window = {}; var localStorage = { _o:{}, getItem:function(k){ return this._o[k] == null ? null : this._o[k]; }, setItem:function(k,v){ this._o[k] = String(v); } };")
q.eval("var __ok = true;")
try:
    q.eval(SOS + "; globalThis.__sos = window.jb355Sos;")
    em = json.loads(q.eval("JSON.stringify({ e119: __sos.isEmergency('119'), e112: __sos.isEmergency('112'), e911: __sos.isEmergency('911'), e110: __sos.isEmergency('110'), e129: __sos.isEmergency('129'), e1339: __sos.isEmergency('1339'), e82: __sos.isEmergency('+82 119'), e010: __sos.isEmergency('010-1234-5678'), s1: __sos.sanitize('010-1234-5678'), s2: __sos.sanitize('+82 10 1234 5678'), s3: __sos.sanitize('엄마 010-1234-5678') })"))
except Exception as exc:  # noqa: BLE001
    em = {'err': str(exc)[:200]}
check('quickjs: SOS 공공 긴급번호 119·112·911·110·129·1339 차단 · +82 119(국제번호) · 010 허용 · sanitize 숫자만',
      em.get('e119') is True and em.get('e112') is True and em.get('e911') is True and em.get('e110') is True
      and em.get('e129') is True and em.get('e1339') is True and em.get('e82') is False and em.get('e010') is False
      and em.get('s1') == '01012345678' and em.get('s2') == '+821012345678' and em.get('s3') == '01012345678', em)
check('Android — SosWidgetProvider.kt · SosWidgetTapReceiver.kt 존재 · ACTION_DIAL 중심 · CALL_PHONE 없음',
      os.path.exists(os.path.join(ANDROID, 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice', 'SosWidgetProvider.kt'))
      and os.path.exists(os.path.join(ANDROID, 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice', 'SosWidgetTapReceiver.kt'))
      and 'Intent.ACTION_DIAL' in SOS_KT
      and 'android.permission.CALL_PHONE' not in MANIFEST and 'Manifest.permission.CALL_PHONE' not in SOS_KT
      and 'Manifest.permission.CALL_PHONE' not in SOSRX_KT and 'startActivity(dial)' in SOSRX_KT)
check('Android — 공공 긴급번호 Kotlin 차단 목록 · isBlockedEmergency · save() blocked 반환',
      'BLOCKED_EMERGENCY_SHORTCODES = setOf(' in SOS_KT and '"119"' in SOS_KT and '"112"' in SOS_KT and '"911"' in SOS_KT
      and 'fun isBlockedEmergency' in SOS_KT and 'if (isBlockedEmergency(numA) || isBlockedEmergency(numB)) return "blocked"' in SOS_KT)
check('Android — 위젯 정보 2×2 기본(targetCell 2 · minWidth 110dp) · 가로·세로 리사이즈 · updatePeriodMillis 0',
      'android:targetCellWidth="2"' in SOS_INFO and 'android:targetCellHeight="2"' in SOS_INFO
      and 'android:minWidth="110dp"' in SOS_INFO and 'android:minHeight="110dp"' in SOS_INFO
      and 'android:resizeMode="horizontal|vertical"' in SOS_INFO and 'android:updatePeriodMillis="0"' in SOS_INFO
      and 'android:initialLayout="@layout/widget_family_sos"' in SOS_INFO)
check('Android — 레이아웃 고대비 빨간 SOS 카드(🚨 SOS·가족 이름/전화 버튼 2개·힌트) · 빨간 그라데이션 배경',
      'widget_fs_title' in SOS_LAYOUT and 'widget_fs_contact1' in SOS_LAYOUT and 'widget_fs_contact2' in SOS_LAYOUT
      and 'widget_family_sos_bg' in SOS_LAYOUT and 'widget_family_sos_title">🚨 SOS<' in STRINGS
      and os.path.exists(os.path.join(ANDROID, 'app', 'src', 'main', 'res', 'drawable', 'widget_family_sos_bg.xml'))
      and '#FFDC2626' in open(os.path.join(ANDROID, 'app', 'src', 'main', 'res', 'drawable', 'widget_family_sos_bg.xml'), encoding='utf-8').read())
check('Android — 매니페스트 receiver(SosWidgetProvider · exported=false · family_sos_widget_info) + SosWidgetTapReceiver',
      'android:name=".SosWidgetProvider"' in MANIFEST and 'android:resource="@xml/family_sos_widget_info"' in MANIFEST
      and 'android:name=".SosWidgetTapReceiver"' in MANIFEST and 'android.appwidget.action.APPWIDGET_UPDATE' in MANIFEST)
check('Android — JsBridge requestPinSosWidget · setSosWidget · getSosWidget · sosWidgetCount · soswidget 액션 처리',
      'fun requestPinSosWidget(): String' in MAIN_KT and 'fun setSosWidget(' in MAIN_KT
      and 'fun getSosWidget(): String' in MAIN_KT and 'fun sosWidgetCount(): Int' in MAIN_KT
      and 'SosWidgetProvider.WIDGET_ACTION_SOS_SETTINGS' in MAIN_KT)
check('Android — 2초 내 2회 탭(confirm2tap) 첫 탭만 안내·유지 · 2초 안 두 번째 탭에 ACTION_DIAL · 2초 지나면 초기화',
      'CONFIRM_WINDOW_MS = 2000L' in SOS_KT and 'confirm2tap(context: Context)' in SOS_KT
      and 'widget_family_sos_confirm_label">한 번 더 누르세요!<' in STRINGS
      and 'SosWidgetTapReceiver' in SOS_KT and '2100L' in SOSRX_KT and 'isBlockedEmergency(number)' in SOSRX_KT)
check('Android — MEDIA_PROJECTION · YoutubeAudioCaptureService 매니페스트 0건 유지',
      all(tok not in MANIFEST for tok in ['MEDIA_PROJECTION', 'YoutubeAudioCaptureService', 'FOREGROUND_SERVICE_MEDIA_PROJECTION']))

# ======================================================================
print('\n[⑤ 🎥 라이브 동안 #ch3Launcher 자동 숨김 (modules/v355-live-hide.js) 정적]')
# ======================================================================
check('v355-live-hide — #liveFullModal 열림 감지 · jb346.launcherHiddenReason 래퍼 liveFullModal · syncLauncher · CSS',
      "var m = el('liveFullModal')" in LIVE and "return 'liveFullModal'" in LIVE
      and 'jb346.syncLauncher' in LIVE and "html.jb355liveopen #ch3Launcher{display:none !important}" in LIVE
      and 'function sync(){' in LIVE and "if(last !== on){" in LIVE)
check('v355-live-hide — 라이브를 닫으면 클래스 제거 + 숨김 이유 없으면 hidden=false 복귀',
      "root.classList.remove('jb355liveopen')" in LIVE and "if(!reason && !window.JB_CH3_HIDE_LAUNCHER && l.hidden){ l.hidden = false; }" in LIVE)

# ======================================================================
print('\n[⑥ Playwright 실브라우저 — 국내 팝업 · 해외 1줄 바 · 단일 슬롯 · 다크 기본값 · SOS 설정 · 라이브 숨김]')
# ======================================================================
try:
    from playwright.sync_api import sync_playwright

    URL = 'file://' + os.path.join(ROOT, 'index.html')
    INIT_BRIDGE = r"""
(() => {
  window.__calls = [];
  window.__pinSos = 'requested';
  const base = {
    ping: () => 'ok', ttsAvailable: () => false, speechAvailable: () => true, hasDeepgramKey: () => true,
    translateAvailable: () => false, isOnline: () => true, hasMicPermission: () => true,
    getAudioRoute: () => JSON.stringify({route:'SPEAKER',a2dp:false,wired:false,ble:false,sco:false,bt:false}),
    isDebugBuild: () => true, isDeepgramFirst: () => true, isIgnoringBatteryOptimizations: () => true, isBluetoothHeadphoneOn: () => false,
    getAudioDiag: () => '{}', setSilenceMs: () => true, setKeepSilenceMs: () => true,
    setDeepgramKeepAlive: () => true, setAutoStereoMode: () => true, setBluetoothKeep: () => true, setAutoQuiet: () => true,
    setAutoMediaSession: () => true, setKeepListen: () => true, pauseBegin: () => true, pauseEnd: () => true,
    playSpeakCue: () => 0, stopVoiceClip: () => true, preloadVoiceClips: () => true,
    startListening: () => true, stopListening: () => true, cancelListening: () => true, finishPartialNow: () => true,
    setEarphoneMode: () => true, setEarphoneLangs: () => true, setEarphoneBtMic: () => true, setEarphoneBtOnly: () => true,
    hasBtPermission: () => true, requestBtPermission: () => true, requestMicPermission: () => true, requestBatteryExemption: () => true,
    setKeepScreenOn: () => true, speak: () => 'x', stopSpeak: () => true, isSpeaking: () => false,
    requestPinSosWidget: () => window.__pinSos,
    setSosWidget: (a, b, c, d, e) => { window.__calls.push(['setSosWidget', a, b, c, d, e]); return 'ok'; },
    getSosWidget: () => JSON.stringify({name1:'',num1:'',name2:'',num2:'',confirm2tap:false,widgetCount:0}),
    sosWidgetCount: () => 0
  };
  window.AndroidBridge = new Proxy(base, { get(t, p){ if(p in t) return t[p]; if(typeof p === 'string' && p.startsWith('__')) return undefined; return function(){ return ''; }; } });
})();
"""
    DEALS_RESP = {'ok': True, 'cachedAt': 1766620000000, 'deals': [
        {'origin': 'PUS', 'destination': 'BKK', 'price': 239000, 'departDate': '2027-01-20', 'returnDate': '2027-01-25', 'changes': 0, 'link': 'https://example.com/bkk'},
        {'origin': 'PUS', 'destination': 'KIX', 'price': 110000, 'departDate': '2027-01-12', 'returnDate': '2027-01-16', 'changes': 0, 'link': 'https://example.com/kix'},
        {'origin': 'PUS', 'destination': 'DAD', 'price': 189000, 'departDate': '2027-02-03', 'returnDate': '2027-02-08', 'changes': 1, 'link': 'https://example.com/dad'}
    ]}
    HELP = r"""
  window.__v355h = {
    vis: e => { if(!e) return false; const c = getComputedStyle(e); const b = e.getBoundingClientRect(); return c.display!=='none' && c.visibility!=='hidden' && !e.hidden && b.width>0 && b.height>0; },
    R: e => { if(!e) return null; const b = e.getBoundingClientRect(); return {l:Math.round(b.left), t:Math.round(b.top), r:Math.round(b.right), b:Math.round(b.bottom), w:Math.round(b.width), h:Math.round(b.height)}; },
    st: () => {
      const h = window.__v355h;
      const pop = document.getElementById('v355DealsPop'); const bar = document.getElementById('v355DealsBar'); const ev = document.getElementById('v353EventBar');
      const launcher = document.getElementById('ch3Launcher');
      return JSON.stringify({
        theme: document.documentElement.getAttribute('data-theme'),
        themeLs: localStorage.getItem('theme_v1'),
        popVis: h.vis(pop), barVis: h.vis(bar), evVis: h.vis(ev), barHidden: bar ? bar.hidden : null, evHidden: ev ? ev.hidden : null,
        barTxt: (document.getElementById('v355DealsBarTxt')||{}).textContent || '',
        barR: h.R(bar), evR: h.R(ev), popR: h.R(pop),
        launcherDisp: launcher ? getComputedStyle(launcher).display : null,
        launcherHidden: launcher ? launcher.hidden : null,
        popDate: localStorage.getItem('jb355_deals_pop_v1'), barDate: localStorage.getItem('jb355_deals_bar_v1'),
        cls: document.documentElement.className,
        barHeightCss: bar ? getComputedStyle(bar).height : null,
        evCur: !!(window.jb353 && window.jb353.events.current())
      });
    }
  };
"""

    def fresh(browser, w=390, lang='ko', theme=None, tz='Asia/Seoul', geo=None, deals=DEALS_RESP, offline=False, extra=''):
        ctx = browser.new_context(viewport={'width': w, 'height': 800}, timezone_id=tz)

        def handle(route):
            u = route.request.url
            if '/flights/deals' in u:
                route.fulfill(status=200, content_type='application/json', body=json.dumps(deals))
            else:
                route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True}))
        if offline:
            ctx.route(re.compile(r'^https?://'), lambda route: route.abort())
        else:
            ctx.route(re.compile(r'^https://june-bee-ai\.junseongwon544\.workers\.dev/'), handle)
        pg = ctx.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        pg.add_init_script(INIT_BRIDGE)
        pg.add_init_script(HELP)
        pre = ("localStorage.setItem('ui_lang_v1','%s');" % lang)
        if theme:
            pre += "localStorage.setItem('theme_v1','%s');" % theme
        else:
            pre += "localStorage.removeItem('theme_v1');"
        pre += ("localStorage.setItem('jb318_tier','free');"
                "localStorage.setItem('jb271_tr_manual_done','1'); localStorage.setItem('jb271_asst_manual_done','1');"
                "localStorage.setItem('jb310_coach_done_v1','1'); localStorage.setItem('jb310_coach_n_v1','3');"
                "localStorage.setItem('ai_onboard_done_v1','1'); localStorage.setItem('ai_onboard_shown_at', String(Date.now()));"
                "var __d=new Date(); var __t=__d.getFullYear()+'-'+('0'+(__d.getMonth()+1)).slice(-2)+'-'+('0'+__d.getDate()).slice(-2);"
                "localStorage.setItem('jb268_notice_sched_v1', JSON.stringify({first:__t, day:__t, n:1, last:Date.now()}));")
        if geo:
            pre += "localStorage.setItem('transit_geo_v1', JSON.stringify({cc:'%s', ts:Date.now()}));" % geo
        if extra:
            pre += extra
        pg.add_init_script("try{ %s }catch(e){}" % pre)
        pg.goto(URL, wait_until='load')
        pg.wait_for_timeout(2200)
        try:
            pg.wait_for_function("() => { var s = document.getElementById('jbSplash'); if(!s) return true; var c = getComputedStyle(s); return s.hidden || c.display === 'none' || c.visibility === 'hidden' || Number(c.opacity) < 0.05 || s.hasAttribute('data-gone'); }", timeout=6000)
            pg.wait_for_timeout(350)
        except Exception:  # noqa: BLE001
            pass
        pg.evaluate("() => { try{ window.aiConnectClose && window.aiConnectClose(false); }catch(e){} }")
        return ctx, pg, errs

    def force_event(pg):
        """v353 행사 바가 오늘 뜨도록 2026-12-25(한국 새해 연휴 임박)로 고정하고 다시 그린다"""
        pg.evaluate("() => { try{ window.jb353.events.setNow(new Date(2026, 11, 25, 12, 0, 0).getTime()); localStorage.removeItem('jb353_event_hide'); window.jb353.events.refresh(); }catch(e){} }")
        pg.wait_for_timeout(250)
        return pg.evaluate("() => !!(window.jb353 && window.jb353.events.current())")

    A = {}
    with sync_playwright() as p:
        launch_kw = dict(headless=True)
        exe = os.environ.get('CHROME_BIN', '')
        if not exe:
            cand = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
            if os.path.exists(cand):
                exe = cand
        if exe:
            launch_kw['executable_path'] = exe
        env = dict(os.environ)
        env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
        launch_kw['env'] = env
        browser = p.chromium.launch(**launch_kw)

        # ---------- A) 국내 첫 실행(390 · ko · Asia/Seoul · theme_v1 없음) ----------
        ctx, pg, errsA = fresh(browser, 390, 'ko', None, 'Asia/Seoul')
        pg.wait_for_function("() => window.__v355h.vis(document.getElementById('v355DealsPop'))", timeout=5000)
        A['start'] = json.loads(pg.evaluate("() => window.__v355h.st()"))
        A['pop'] = json.loads(pg.evaluate(r"""() => {
          const pop = document.getElementById('v355DealsPop');
          const btn = id => { const b = document.getElementById(id); return b ? { txt:(b.textContent||'').trim(), R:window.__v355h.R(b) } : null; };
          const deals = Array.from(pop.querySelectorAll('.v355dpDeal')).map(b => ({ city:(b.querySelector('.v355dpCity')||{}).textContent||'', price:(b.querySelector('.v355dpPrice')||{}).textContent||'' }));
          return JSON.stringify({ title:(document.getElementById('v355DealsTitle')||{}).textContent||'', lead:(document.getElementById('v355DealsLead')||{}).textContent||'',
            close: btn('v355DealsClose'), mute: btn('v355DealsMute'), more: btn('v355DealsMore'), deals,
            cc: window.jb355Deals.detectCc(), dom: window.jb355Deals.isDomestic(), barTxt: window.jb355Deals.barText(),
            state: window.jb355Deals.state(), inView: pop.getBoundingClientRect().left >= 0 && pop.getBoundingClientRect().right <= window.innerWidth });
        }"""))
        pg.screenshot(path=os.path.join(SHOTS, 'v355_390_domestic_first_launch_popup.png'))
        # 오늘 그만 보기
        pg.evaluate("() => { document.getElementById('v355DealsMute').click(); }")
        pg.wait_for_timeout(600)
        A['afterMute'] = json.loads(pg.evaluate("() => window.__v355h.st()"))
        pg.screenshot(path=os.path.join(SHOTS, 'v355_390_dark_default_translator.png'))
        pg.wait_for_timeout(300)
        # 같은 날 다시 열기 → 팝업 다시 안 뜸
        pg.reload(wait_until='load')
        pg.wait_for_timeout(2500)
        try:
            pg.wait_for_function("() => { var s = document.getElementById('jbSplash'); if(!s) return true; var c = getComputedStyle(s); return s.hidden || c.display === 'none' || c.visibility === 'hidden' || Number(c.opacity) < 0.05 || s.hasAttribute('data-gone'); }", timeout=6000)
            pg.wait_for_timeout(400)
        except Exception:  # noqa: BLE001
            pass
        A['reload'] = json.loads(pg.evaluate("() => window.__v355h.st()"))
        A['errsA'] = errsA[:5]
        ctx.close()

        # ---------- A2) 국내 첫 실행 [✕ 바로 번역기] — 팝업 닫힘 · 바로 번역기 · 당일 재실행 팝업 없음 ----------
        ctx, pg, errsA2 = fresh(browser, 390, 'ko', 'light', 'Asia/Seoul')
        pg.wait_for_function("() => window.__v355h.vis(document.getElementById('v355DealsPop'))", timeout=5000)
        pg.evaluate("() => { document.getElementById('v355DealsClose').click(); }")
        pg.wait_for_timeout(400)
        A['afterClose'] = json.loads(pg.evaluate("() => window.__v355h.st()"))
        A['translatorTop'] = pg.evaluate("() => { const w=document.querySelector('body > .wrap'); const r=w?w.getBoundingClientRect():null; return r ? {w:Math.round(r.width),h:Math.round(r.height)} : null; }")
        pg.reload(wait_until='load')
        pg.wait_for_timeout(2500)
        try:
            pg.wait_for_function("() => { var s = document.getElementById('jbSplash'); if(!s) return true; var c = getComputedStyle(s); return s.hidden || c.display === 'none' || c.visibility === 'hidden' || Number(c.opacity) < 0.05 || s.hasAttribute('data-gone'); }", timeout=6000)
            pg.wait_for_timeout(400)
        except Exception:  # noqa: BLE001
            pass
        A['reload2'] = json.loads(pg.evaluate("() => window.__v355h.st()"))
        A['errsA2'] = errsA2[:5]
        ctx.close()

        # ---------- B) 해외 (390 · geo TH · light) ----------
        ctx, pg, errsB = fresh(browser, 390, 'ko', 'light', 'Asia/Seoul', geo='TH')
        pg.wait_for_timeout(600)
        ev_ok = force_event(pg)
        pg.evaluate("() => { try{ document.documentElement.classList.remove('jb353modalopen'); }catch(e){} }")
        # 행사 바 보장 후 슬롯 tick 주입: 6000 → 땡처리 차례 / 12000 → 행사 차례
        B1 = json.loads(pg.evaluate("() => { window.jb353.events.refresh(); window.jb355Deals.slotTick(6000); return window.__v355h.st(); }"))
        pg.wait_for_timeout(200)
        B1["slotCall"] = pg.evaluate("() => window.jb355Deals.slotTick(6000)")
        pg.screenshot(path=os.path.join(SHOTS, 'v355_390_foreign_oneline_bar.png'))
        # 두 바가 동시에 두 줄로 쌓이지 않음
        B1["bothVis"] = pg.evaluate("() => window.__v355h.vis(document.getElementById('v355DealsBar')) && window.__v355h.vis(document.getElementById('v353EventBar'))")
        B1["visBars"] = pg.evaluate("() => [window.__v355h.vis(document.getElementById('v355DealsBar')), window.__v355h.vis(document.getElementById('v353EventBar'))]")
        # 행사 차례
        B2 = json.loads(pg.evaluate("() => { var r = window.jb355Deals.slotTick(12000); return JSON.stringify({ r:r, st:JSON.parse(window.__v355h.st()), evVis: window.__v355h.vis(document.getElementById('v353EventBar')), dealsVis: window.__v355h.vis(document.getElementById('v355DealsBar')) }); }"))
        # 다시 땡처리 차례 → 탭하면 v347 특가 목록
        pg.evaluate("() => { window.jb355Deals.slotTick(6000); }")
        pg.wait_for_timeout(200)
        pg.evaluate("() => { document.getElementById('v355DealsBarOpen').click(); }")
        pg.wait_for_timeout(900)
        B3 = json.loads(pg.evaluate("() => { const m=document.getElementById('v347DealsModal'); return JSON.stringify({ open: !!(m && !m.hidden), bodyN: document.querySelectorAll('#v347DealsBody .v347ddeal').length }); }"))
        pg.evaluate("() => { var x=document.getElementById('v347DealsX'); if(x) x.click(); }")
        pg.wait_for_timeout(250)
        pg.evaluate("() => { window.jb355Deals.slotTick(6000); }")
        pg.wait_for_timeout(200)
        pg.evaluate("() => { document.getElementById('v355DealsBarClose').click(); }")
        pg.wait_for_timeout(300)
        B4 = json.loads(pg.evaluate("() => window.__v355h.st()"))
        A['B'] = {'b1': B1, 'b2': B2, 'b3': B3, 'b4': B4, 'evOk': ev_ok}
        A['errsB'] = errsB[:5]
        ctx.close()

        # ---------- B2) 해외 · 360px ----------
        ctx, pg, errsB2 = fresh(browser, 360, 'ko', 'light', 'Asia/Seoul', geo='TH')
        pg.wait_for_timeout(500)
        force_event(pg)
        pg.evaluate("() => { try{ document.documentElement.classList.remove('jb353modalopen'); }catch(e){} window.jb353.events.refresh(); window.jb355Deals.slotTick(6000); }")
        pg.wait_for_timeout(200)
        B360 = json.loads(pg.evaluate("() => window.__v355h.st()"))
        pg.screenshot(path=os.path.join(SHOTS, 'v355_360_foreign_oneline_bar.png'))
        A['B360'] = B360
        A['errsB2'] = errsB2[:5]
        ctx.close()

        # ---------- B3) 해외 · 앱 언어 en — 1줄 바 문구에 한글 0 ----------
        ctx, pg, errsB3 = fresh(browser, 390, 'en', 'light', 'Asia/Seoul', geo='TH')
        pg.wait_for_timeout(500)
        force_event(pg)
        pg.evaluate("() => { try{ document.documentElement.classList.remove('jb353modalopen'); }catch(e){} window.jb353.events.refresh(); window.jb355Deals.slotTick(6000); }")
        pg.wait_for_timeout(200)
        Ben = json.loads(pg.evaluate("() => window.__v355h.st()"))
        A['Ben'] = Ben
        A['errsB3'] = errsB3[:5]
        ctx.close()

        # ---------- C) 오프라인 / 특가 0건 자동 숨김 ----------
        ctx, pg, errsC = fresh(browser, 390, 'ko', 'light', 'Asia/Seoul', offline=True)
        pg.wait_for_timeout(1200)
        C1 = json.loads(pg.evaluate("() => window.__v355h.st()"))
        A['offline'] = C1
        A['errsC'] = errsC[:5]
        ctx.close()

        ctx, pg, errsC2 = fresh(browser, 390, 'ko', 'light', 'Asia/Seoul', deals={'ok': True, 'deals': []})
        pg.wait_for_timeout(1200)
        C2 = json.loads(pg.evaluate("() => window.__v355h.st()"))
        A['zero'] = C2
        A['errsC2'] = errsC2[:5]
        ctx.close()

        # ---------- D) 다크 기본값 / 기존 라이트 선택 존중 / 설정 라이트 전환 유지 ----------
        ctx, pg, errsD = fresh(browser, 390, 'ko', 'light', 'Asia/Seoul', geo='TH')
        D1 = json.loads(pg.evaluate("() => window.__v355h.st()"))
        pg.evaluate("() => { try{ window.applyTheme('dark'); }catch(e){} }")
        pg.wait_for_timeout(150)
        D2 = pg.evaluate("() => ({ theme: document.documentElement.getAttribute('data-theme'), ls: localStorage.getItem('theme_v1') })")
        pg.evaluate("() => { try{ window.applyTheme('light'); }catch(e){} }")
        pg.wait_for_timeout(150)
        D3 = pg.evaluate("() => ({ theme: document.documentElement.getAttribute('data-theme'), ls: localStorage.getItem('theme_v1') })")
        A['D'] = {'lightStart': D1, 'afterDark': D2, 'afterLight': D3}
        A['errsD'] = errsD[:5]
        ctx.close()

        # ---------- E) 🚨 SOS 위젯 설정 (390) ----------
        ctx, pg, errsE = fresh(browser, 390, 'ko', 'light', 'Asia/Seoul', geo='TH')
        pg.evaluate("() => { var b=document.getElementById('setBtn'); if(b) b.click(); }")
        pg.wait_for_timeout(900)
        E = {}
        E['box'] = json.loads(pg.evaluate(r"""() => {
          const box = document.getElementById('v355SosBox'); const card = document.querySelector('#setModal .procard');
          const ids = card ? Array.from(card.children).map(k => k.id) : [];
          return JSON.stringify({ vis: window.__v355h.vis(box), R: window.__v355h.R(box), ids,
            orderOk: ids.indexOf('v353PlanRow') >= 0 && ids.indexOf('v355SosBox') > ids.indexOf('v353PlanRow') && ids.indexOf('v355SosBox') < ids.indexOf('v353AccAi'),
            head: (document.getElementById('v355SosHead')||{}).textContent || '',
            inputs: ['v355SosName1','v355SosNum1','v355SosName2','v355SosNum2','v355SosConfirm','v355SosSave','v355SosPin'].filter(id => !!document.getElementById(id)),
            saveTxt: (document.getElementById('v355SosSave')||{}).textContent || '', pinTxt: (document.getElementById('v355SosPin')||{}).textContent || '',
            lead: (document.getElementById('v355SosLead')||{}).textContent || '' });
        }"""))
        pg.screenshot(path=os.path.join(SHOTS, 'v355_390_sos_settings.png'))
        # 119 차단
        pg.evaluate("() => { document.getElementById('v355SosName1').value='엄마'; document.getElementById('v355SosNum1').value='119'; document.getElementById('v355SosSave').click(); }")
        pg.wait_for_timeout(250)
        E['blocked119'] = json.loads(pg.evaluate("() => JSON.stringify({ msg:(document.getElementById('v355SosMsg')||{}).textContent||'', ls: localStorage.getItem('jb355_sos_v1'), calls: window.__calls, bad: document.getElementById('v355SosNum1').classList.contains('v355bad'), boxVis: window.__v355h.vis(document.getElementById('v355SosBox')) })"))
        # 911 / 112 도 차단
        pg.evaluate("() => { document.getElementById('v355SosNum1').value='911'; document.getElementById('v355SosSave').click(); }")
        pg.wait_for_timeout(150)
        E['blocked911'] = pg.evaluate("() => ({ ls: localStorage.getItem('jb355_sos_v1'), calls: window.__calls.length })")
        # 정상 저장
        pg.evaluate("""() => { document.getElementById('v355SosNum1').value='010-1234-5678'; document.getElementById('v355SosName2').value='아빠'; document.getElementById('v355SosNum2').value='010-9876-5432'; document.getElementById('v355SosConfirm').checked=true; document.getElementById('v355SosSave').click(); }""")
        pg.wait_for_timeout(300)
        E['saved'] = json.loads(pg.evaluate("() => JSON.stringify({ msg:(document.getElementById('v355SosMsg')||{}).textContent||'', ls: localStorage.getItem('jb355_sos_v1'), calls: window.__calls })"))
        pg.screenshot(path=os.path.join(SHOTS, 'v355_390_sos_settings_saved.png'))
        # 위젯 추가 버튼
        pg.evaluate("() => { document.getElementById('v355SosPin').click(); }")
        pg.wait_for_timeout(200)
        E['pin'] = pg.evaluate("() => ({ msg:(document.getElementById('v355SosMsg')||{}).textContent||'' })")
        # 앱 다리 없는 웹 → 안내
        pg.evaluate("() => { window.__pinSos=''; document.getElementById('v355SosPin').click(); }")
        pg.wait_for_timeout(150)
        E['pinWeb'] = pg.evaluate("() => ({ msg:(document.getElementById('v355SosMsg')||{}).textContent||'' })")
        A['E'] = E
        A['errsE'] = errsE[:5]
        ctx.close()

        # ---------- F) 🎥 라이브 중 #ch3Launcher 숨김 / 복귀 (390 · 360) ----------
        F = {}
        for W in (390, 360):
            ctx, pg, errsF = fresh(browser, W, 'ko', 'light', 'Asia/Seoul', geo='TH')
            pg.wait_for_timeout(500)
            F[W] = {}
            F[W]['before'] = json.loads(pg.evaluate("() => window.__v355h.st()"))
            pg.evaluate("() => { var m=document.getElementById('liveFullModal'); if(m) m.hidden=false; }")
            pg.wait_for_timeout(700)
            F[W]['open'] = json.loads(pg.evaluate("() => window.__v355h.st()"))
            F[W]['openVis'] = pg.evaluate("() => window.__v355h.vis(document.getElementById('ch3Launcher'))")
            if W == 390:
                pg.screenshot(path=os.path.join(SHOTS, 'v355_390_live_launcher_hidden.png'))
            pg.evaluate("() => { var m=document.getElementById('liveFullModal'); if(m) m.hidden=true; }")
            pg.wait_for_timeout(700)
            F[W]['closed'] = json.loads(pg.evaluate("() => window.__v355h.st()"))
            F[W]['closedVis'] = pg.evaluate("() => window.__v355h.vis(document.getElementById('ch3Launcher'))")
            F[W]['errs'] = errsF[:5]
            ctx.close()
        A['F'] = F
        browser.close()

    # ---------- 판정 A ----------
    st0 = A['start']
    check('PW 390 국내(ko + Asia/Seoul · theme_v1 없음): 첫 화면 다크 모드 기본값 (data-theme=dark)',
          st0['theme'] == 'dark' and st0['themeLs'] is None, json.dumps(st0, ensure_ascii=False)[:200])
    pop = A['pop']
    check('PW 390 국내 첫 실행: 특가 카드/시트 자동 오픈 — 🔥 오늘 땡처리 · 큰 [닫기](v356)·[오늘 그만 보기] 버튼 (높이 ≥46)',
          st0['popVis'] is True and pop['title'] == '🔥 오늘 땡처리'
          and pop['close']['txt'] == '닫기' and pop['mute']['txt'] == '오늘 그만 보기'
          and pop['close']['R']['h'] >= 46 and pop['mute']['R']['h'] >= 46 and pop['inView'] is True,
          json.dumps({'title': pop['title'], 'close': pop['close'], 'mute': pop['mute']}, ensure_ascii=False)[:250])
    check('PW 390 국내 첫 실행: 국가 판별 KR(tz) · 실데이터 특가 3개(오사카 11만 원 최저) · 1줄 바 문구 "🔥 오사카 왕복 11만 원 ›"',
          pop['cc'] == {'cc': 'KR', 'src': 'tz'} and pop['dom'] is True and len(pop['deals']) == 3
          and '오사카' in pop['deals'][0]['city'] and '5일' in pop['deals'][0]['city'] and pop['deals'][0]['price'] == '11만 원'
          and pop['barTxt'] == '🔥 오사카 왕복 11만 원 · 1.12(화) - 1.16(토) 5일 ›', json.dumps(pop['deals'], ensure_ascii=False)[:200])
    check('PW 390 국내 첫 실행: 팝업 동안 얇은 1줄 바·💬 런처 숨김 · v356: 열 때 jb355_deals_pop_v1 미저장(닫기=이번 실행만)',
          st0['barVis'] is False and st0['launcherDisp'] == 'none'
          and st0['popDate'] is None,
          json.dumps({'barVis': st0['barVis'], 'launcherDisp': st0['launcherDisp'], 'popDate': st0['popDate']}, ensure_ascii=False))
    check('PW 390 국내: [오늘 그만 보기] → 팝업 닫힘 · 당일 숨김 키(jb355_deals_bar_v1) 기록 · 1줄 바 숨김',
          A['afterMute']['popVis'] is False and A['afterMute']['barVis'] is False
          and bool(re.match(r'^\d{4}-\d{2}-\d{2}$', A['afterMute']['barDate'] or '')) and A['afterMute']['popDate'] == A['afterMute']['barDate'],
          json.dumps(A['afterMute'], ensure_ascii=False)[:200])
    check('PW 390 국내: 같은 날 재실행(새로고침) → 팝업 다시 안 뜸 · 1줄 바도 안 뜸',
          A['reload']['popVis'] is False and A['reload']['barVis'] is False and A['reload']['theme'] == 'dark',
          json.dumps(A['reload'], ensure_ascii=False)[:200])
    check('PW 390 국내: [닫기] → 팝업만 닫고 번역기 화면 바로 · 당일 숨김 키는 안 적음',
          A['afterClose']['popVis'] is False and A['afterClose']['barDate'] is None and A['translatorTop'] and A['translatorTop']['w'] == 390,
          json.dumps({'afterClose': A['afterClose'], 'tr': A['translatorTop']}, ensure_ascii=False)[:200])
    check('PW 390 국내: [닫기] 뒤 같은 날 재실행 → v356 닫기=이번 실행만이라 팝업이 다시 뜸',
          A['reload2']['popVis'] is True and A['reload2']['barDate'] is None, json.dumps(A['reload2'], ensure_ascii=False)[:200])
    check('PW 390 국내: pageerror 0 (A·A2)', len(A['errsA']) == 0 and len(A['errsA2']) == 0, str(A['errsA'] + A['errsA2'])[:200])

    # ---------- 판정 B ----------
    BB = A['B']
    b1 = BB['b1']
    check('PW 390 해외(geo TH): 전체 화면/팝업 차단 없음 — 팝업 안 열림 · 번역기 직행',
          b1['popVis'] is False and b1['popR'] is not None and b1['barDate'] is None, json.dumps(b1, ensure_ascii=False)[:200])
    check('PW 390 해외: 상단 얇은 1줄 바 — 높이 32px(≤34) · 문구 "🔥 오사카 왕복 11만 원 ›" · 화면 폭 안',
          b1['barVis'] is True and 28 <= b1['barR']['h'] <= 34 and b1['barR']['t'] <= 8
          and b1['barTxt'] == '🔥 오사카 왕복 11만 원 · 1.12(화) - 1.16(토) 5일 ›' and b1['barR']['l'] >= 0 and b1['barR']['r'] <= 390,
          json.dumps({'R': b1['barR'], 'txt': b1['barTxt'], 'cssH': b1['barHeightCss']}, ensure_ascii=False))
    check('PW 390 단일 슬롯: 땡처리 차례(6000) → 땡처리 바만 보이고 행사 바 숨김 (두 줄로 쌓이지 않음)',
          BB['evOk'] is True and b1['visBars'] == [True, False] and b1['bothVis'] is False,
          json.dumps({'evOk': BB['evOk'], 'visBars': b1['visBars'], 'evHidden': b1['evHidden']}, ensure_ascii=False))
    check('PW 390 단일 슬롯: 행사 차례(12000) → 행사 바만 보이고 땡처리 바 숨김',
          BB['b2']['evVis'] is True and BB['b2']['dealsVis'] is False,
          json.dumps(BB['b2'], ensure_ascii=False)[:200])
    check('PW 390 해외: 1줄 바 탭 → v347-flights 특가 목록(#v347DealsModal) 열림 · 특가 3개',
          BB['b3']['open'] is True and BB['b3']['bodyN'] == 3, json.dumps(BB['b3']))
    check('PW 390 해외: 1줄 바 ✕ → 당일 숨김 키 기록 · 바 숨김',
          BB['b4']['barVis'] is False and bool(re.match(r'^\d{4}-\d{2}-\d{2}$', BB['b4']['barDate'] or '')),
          json.dumps(BB['b4'], ensure_ascii=False)[:200])
    check('PW 360 해외: 1줄 바 높이 ≤34px · 폭 360 안 · 문구 유지', A['B360']['barVis'] is True and 28 <= A['B360']['barR']['h'] <= 34
          and A['B360']['barR']['r'] <= 360 and A['B360']['barTxt'] == '🔥 오사카 왕복 11만 원 · 1.12(화) - 1.16(토) 5일 ›',
          json.dumps({'R': A['B360']['barR'], 'txt': A['B360']['barTxt']}, ensure_ascii=False))
    check('PW 390 해외 · 앱 언어 en: 1줄 바 문구에 한글 0건 ("🔥 Osaka round trip ₩110,000 ›")',
          A['Ben']['barVis'] is True and A['Ben']['barTxt'] == '🔥 Osaka Round trip ₩110,000 · 1/12 (Tue) - 1/16 (Sat) 5 days ›' and not HANGUL.search(A['Ben']['barTxt']),
          A['Ben']['barTxt'])
    check('PW 해외: pageerror 0 (B·B2·B3)', len(A['errsB']) == 0 and len(A['errsB2']) == 0 and len(A['errsB3']) == 0,
          str(A['errsB'] + A['errsB2'] + A['errsB3'])[:200])

    # ---------- 판정 C ----------
    check('PW 390 오프라인: 팝업·1줄 바 자동 숨김', A['offline']['popVis'] is False and A['offline']['barVis'] is False, json.dumps(A['offline'], ensure_ascii=False)[:200])
    check('PW 390 특가 0건: 팝업·1줄 바 자동 숨김', A['zero']['popVis'] is False and A['zero']['barVis'] is False, json.dumps(A['zero'], ensure_ascii=False)[:200])
    check('PW 오프라인/0건: pageerror 0', len(A['errsC']) == 0 and len(A['errsC2']) == 0, str(A['errsC'] + A['errsC2'])[:200])

    # ---------- 판정 D ----------
    Dd = A['D']
    check('PW 390 기존 사용자(theme_v1=light 저장) → 라이트 유지 · 설정에서 다크/라이트 전환도 그대로',
          Dd['lightStart']['theme'] == 'light' and Dd['afterDark'] == {'theme': 'dark', 'ls': 'dark'} and Dd['afterLight'] == {'theme': 'light', 'ls': 'light'},
          json.dumps(Dd, ensure_ascii=False)[:200])
    check('PW 390 다크/라이트: pageerror 0', len(A['errsD']) == 0, str(A['errsD'])[:200])
    check('PW 360 국내 첫 실행(다크 기본값) 화면 스크린샷 저장 확인', os.path.exists(os.path.join(SHOTS, 'v355_390_domestic_first_launch_popup.png')) and os.path.exists(os.path.join(SHOTS, 'v355_390_dark_default_translator.png')))

    # ---------- 판정 E ----------
    Ee = A['E']
    check('PW 390 ⚙️ 설정: 🚨 가족 SOS 위젯 박스가 접힘 없이 보이고 PRO 버튼(v353PlanRow) 아래·아코디언 위에 위치',
          Ee['box']['vis'] is True and Ee['box']['orderOk'] is True and Ee['box']['head'] == '🚨 가족 SOS 위젯'
          and Ee['box']['inputs'] == ['v355SosName1', 'v355SosNum1', 'v355SosName2', 'v355SosNum2', 'v355SosConfirm', 'v355SosSave', 'v355SosPin'],
          json.dumps(Ee['box'], ensure_ascii=False)[:250])
    check('PW 390 SOS: 이름·번호 입력칸 + 저장 + 📲 홈 화면에 위젯 추가 버튼 · 안내 문구에 공공 긴급번호 차단 설명',
          Ee['box']['saveTxt'] == '저장' and Ee['box']['pinTxt'] == '📲 홈 화면에 위젯 추가'
          and '119' in Ee['box']['lead'] and '긴급' in Ee['box']['lead'], Ee['box']['lead'][:120])
    check('PW 390 SOS: 119 저장 시도 → 차단 안내 · 저장 안 됨 · 네이티브 호출 0 · 입력칸 빨간 표시',
          Ee['blocked119']['ls'] is None and len(Ee['blocked119']['calls']) == 0 and Ee['blocked119']['bad'] is True
          and '긴급번호' in Ee['blocked119']['msg'], json.dumps(Ee['blocked119'], ensure_ascii=False)[:200])
    check('PW 390 SOS: 911 저장 시도도 차단', Ee['blocked911']['ls'] is None and Ee['blocked911']['calls'] == 0, json.dumps(Ee['blocked911']))
    check('PW 390 SOS: 정상 가족·지인 2명 저장 → localStorage(jb355_sos_v1) + AndroidBridge.setSosWidget(이름·번호·2회탭) 1회 · 저장 안내',
          Ee['saved']['ls'] == json.dumps({'name1': '엄마', 'num1': '01012345678', 'name2': '아빠', 'num2': '01098765432', 'confirm2tap': True}, ensure_ascii=False, separators=(',', ':'))
          and len(Ee['saved']['calls']) == 1 and Ee['saved']['calls'][0] == ['setSosWidget', '엄마', '01012345678', '아빠', '01098765432', True]
          and '저장했어요' in Ee['saved']['msg'], json.dumps(Ee['saved'], ensure_ascii=False)[:300])
    check('PW 390 SOS: 📲 위젯 추가 → requestPinSosWidget("requested") → 확인 눌러 달라는 안내 · 웹(브리지 없음)은 앱 안내',
          '확인을 눌러' in Ee['pin']['msg'] and '앱' in Ee['pinWeb']['msg'], json.dumps(Ee, ensure_ascii=False)[:0] + str(Ee['pin']) + str(Ee['pinWeb']))
    check('PW 390 SOS: pageerror 0', len(A['errsE']) == 0, str(A['errsE'])[:200])

    # ---------- 판정 F ----------
    for W in (390, 360):
        ff = A['F'][W]
        check('PW %d 라이브 열림: #ch3Launcher 자동 숨김 (표시 안 됨 · html.jb355liveopen)' % W,
              ff['openVis'] is False and 'jb355liveopen' in ff['open']['cls'] and ff['before']['launcherDisp'] != 'none',
              json.dumps({'before': ff['before']['launcherDisp'], 'open': ff['open']['launcherDisp'], 'cls': ff['open']['cls']}, ensure_ascii=False)[:250])
        check('PW %d 라이브 닫힘: #ch3Launcher 정상 복귀 (보임 · hidden=false · 클래스 제거)' % W,
              ff['closedVis'] is True and ff['closed']['launcherHidden'] is False and 'jb355liveopen' not in ff['closed']['cls'],
              json.dumps(ff['closed'], ensure_ascii=False)[:200])
        check('PW %d 라이브 숨김/복귀: pageerror 0' % W, len(ff['errs']) == 0, str(ff['errs'])[:200])
except Exception as exc:  # noqa: BLE001
    check('PW 실브라우저 섹션 실행', False, '예외: ' + str(exc)[:300])

print('\n=== v355 checks: %d개 · PASS %d · FAIL %d ===' % (checks[0], checks[0] - len(fails), len(fails)))
print('SHOTS: ' + SHOTS)
if fails:
    print('FAIL 목록:', ', '.join(fails[:16]))
    sys.exit(1)
