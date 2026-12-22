# -*- coding: utf-8 -*-
"""v220 검사 — 🆘 SOS 실시간 위치 추적 (허가 토글 + 실제 발송 때만 ON · 4자리 PIN으로만 OFF)

  · 워커(june-bee-ai v220): POST /sos-start · /sos-ping · /sos-stop · GET /sos-data · GET /sos-track
      - TTL 24시간 · 최근 100포인트 · active true/false
      - /sos-track: Leaflet 1.9.4 + OpenStreetMap 타일 · 15초(15000ms) 자동 갱신 · 이동 경로 폴리라인 · 현재 위치 마커
        · 상태 배지 📡 실시간 추적 중 / ⏹️ 추적 종료됨
      - worker/sos-track-worker.js 파일 저장 확인
  · 앱: #sosModal 상단(v220TrackBannerSos) + 여행 비서 상단(v220TrackBannerAi) 추적 중 배너 · ⏹️ 추적 중지
      - #v219SosEmerCard 안 📡 실시간 위치 추적 링크 포함 체크박스(#v220SosTrackAllow) → localStorage jb220_sos_track_allow
      - 평소(토글 OFF)에는 절대 연결하지 않는다 — 실제 발송(v215SosHold) 때만 /sos-start → SMS 끝에 📡 실시간 위치 추적 링크
      - 발송 즉시 30초(30000ms) 위치 전송 루프(/sos-ping · 포그라운드 · ACCESS_BACKGROUND_LOCATION 권한 없음)
      - 네트워크 실패·오프라인 시 기존 단발 GPS 좌표+구글 지도 링크로 막힘 없이 발송
      - ⏹️ 추적 중지 → 지문/생체인증(BiometricPrompt · passportUnlock · vaultOpen · v202LockGate) 0회 · 오직 4자리 PIN(#v220PinModal)
      - PIN 미설정 시 토글을 켤 때 4자리 PIN을 먼저 설정 · 여권 PIN(jb202_pass_pin_v1) 있으면 공유
      - /sos-stop + 루프 중지 + 배너 숨김 · 서버 409(stopped) 면 로컬 루프 종료
  · versionCode 248 / versionName 1.0.128 · v220 공지 7개 국어 맨 위 · 새 문구 7개 국어 한글 0건

  python3 tests/v220_sos_live_track.py
"""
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
try:
    import v290_testlib as _v290tl
    html = _v290tl.inline_modules(html)
except Exception:
    pass
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets', 'index.html')
GRADLE = os.path.join(ROOT, 'android', 'app', 'build.gradle.kts')
GRADLE_TXT = open(GRADLE, encoding='utf-8').read() if os.path.exists(GRADLE) else ''
MANIFEST_P = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'AndroidManifest.xml')
MANIFEST = open(MANIFEST_P, encoding='utf-8').read() if os.path.exists(MANIFEST_P) else ''
WORKER_CANDS = [os.path.join(ROOT, os.pardir, 'worker', 'sos-track-worker.js'),
                os.path.join(ROOT, 'worker', 'sos-track-worker.js'),
                '/workspace/work/worker/sos-track-worker.js']
WFILE = next((p for p in WORKER_CANDS if os.path.exists(p)), '')
WORKER_TXT = open(WFILE, encoding='utf-8').read() if WFILE else ''

NONKO = ['en', 'ja', 'zh', 'th', 'vi', 'es']
LANGS = ['ko'] + NONKO
HANGUL = re.compile(r'[\uac00-\ud7af]')
checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-90s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-90s %s' % (name, detail))


def cut(a, b, src):
    i = src.find(a)
    if i < 0:
        return ''
    j = src.find(b, i)
    return src[i:j] if j >= 0 else src[i:]


def brace_src(src, header):
    i = src.find(header)
    if i < 0:
        return ''
    j = src.find('{', i)
    if j < 0:
        return ''
    depth, k, in_str = 0, j, None
    in_line = in_block = False
    while k < len(src):
        c = src[k]
        n = src[k + 1] if k + 1 < len(src) else ''
        if in_line:
            if c == '\n':
                in_line = False
            k += 1
            continue
        if in_block:
            if c == '*' and n == '/':
                in_block = False
                k += 2
                continue
            k += 1
            continue
        if in_str:
            if c == '\\':
                k += 2
                continue
            if c == in_str:
                in_str = None
            k += 1
            continue
        if c == '/' and n == '/':
            in_line = True
            k += 2
            continue
        if c == '/' and n == '*':
            in_block = True
            k += 2
            continue
        if c in '\'"`':
            in_str = c
        elif c == '{':
            depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0:
                return src[i:k + 1]
        k += 1
    return ''


def func_src(src, name, kind='function '):
    return brace_src(src, kind + name + '(')


def nocomment(s):
    s = re.sub(r'/\*.*?\*/', '', s, flags=re.S)
    s = re.sub(r'(^|[^:])//[^\n]*', r'\1', s)
    return s


print('v220 검사 —', path)

# ======================================================================
print('\n[① 버전 · 파일 · 문법 · 공지]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([\d.]+)"', GRADLE_TXT)
check('gradle versionCode 328', vc is not None and int(vc.group(1)) == 328, vc.group(1) if vc else '')
check('gradle versionName 1.0.128', vn is not None and vn.group(1) == '1.0.128', vn.group(1) if vn else '')
check('푸터 1.0.128', '<div class="footver">June bee Version 1.0.128</div>' in html)
check('여행비서 버전 표기 1.0.128', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.128<', html) is not None)
check('appVersion 7개 국어 = 1.0.128',
      re.search(r"appVersion:\{ko:'June bee Version 1\.0\.128'[^}]*es:'June bee Version 1\.0\.128'\}", html) is not None)
check('1.0.128 는 9군데 (푸터·여행비서·appVersion 7개)', html.count('1.0.128') == 9, str(html.count('1.0.128')))
check('1.0.19 잔재 0', html.count('1.0.19') == 0, str(html.count('1.0.19')))
check('v220 공지 카드 7개 국어', html.count('✨ June bee v220 ') == 7, str(html.count('✨ June bee v220 ')))
cards = re.findall(r'✨ June bee v220 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v220 공지 카드 7장 추출', len(cards) == 7, str(len(cards)))
badc = [c[:24] for idx, c in enumerate(cards) if idx > 0 and HANGUL.search(c)]
check('v220 공지 비한국어 6장 한국어 0건', len(cards) == 7 and not badc, str(badc[:3]))
check('v226 공지가 각 언어 맨 위(v225 카드보다 앞) · v223·v222·v221·v220 공지 카드도 7개 국어 유지',
      html.find('✨ June bee v229 ') < html.find('✨ June bee v227 ')
      and html.count('✨ June bee v234 ') == 7
      and html.count('✨ June bee v223 ') == 7 and html.count('✨ June bee v222 ') == 7 and html.count('✨ June bee v221 ') == 7 and html.count('✨ June bee v220 ') == 7)
check('v220 공지 한국어 안내 — 실시간 위치 추적·30초·15초·4자리 PIN·백그라운드 위치 권한 없음',
      len(cards) == 7 and all(k in cards[0] for k in ['실시간 위치 추적', '30초마다', '15초마다', '4자리 PIN', '지문 없이', '백그라운드 위치 권한 없이']),
      (cards[0][:60] if cards else ''))
check('v220 공지 비한국어에 live location/tracking/PIN/30/15 문구',
      len(cards) == 7 and all(
          any(k in cards[i] for k in ks) for i, ks in [
              (1, ['Live SOS location tracking', 'one-time tracking link', '30 seconds', '15 seconds', '4-digit PIN', 'no background location permission']),
              (2, ['SOS リアルタイム位置追跡', '30 秒', '15 秒', '4 桁 PIN', 'バックグラウンド位置権限なし']),
              (3, ['SOS 实时位置追踪', '30 秒', '15 秒', '4 位 PIN', '后台位置权限']),
              (4, ['ติดตามตำแหน่ง SOS', '30 วินาที', '15 วินาที', 'PIN 4 หลัก', 'สิทธิ์ตำแหน่งเบื้องหลัง']),
              (5, ['Theo dõi vị trí SOS', '30 giây', '15 giây', 'PIN 4 số', 'quyền vị trí chạy nền']),
              (6, ['Seguimiento de ubicación SOS', '30 segundos', '15 segundos', 'PIN de 4 dígitos', 'permiso de ubicación en segundo plano'])]))
blocks_js = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js = True
for bi, b in enumerate(blocks_js):
    try:
        esprima.parseScript(b)
    except Exception as e:
        ok_js = False
        print('     esprima block %d:' % bi, str(e)[:160])
check('esprima — 모든 <script>', ok_js, '스크립트 %d블록' % len(blocks_js))
if os.path.exists(ASSETS):
    check('assets/index.html 과 바이트 동일', open(ASSETS, 'rb').read() == open(path, 'rb').read())
else:
    check('assets/index.html 과 바이트 동일', False, '없음')
check('AndroidManifest 에 ACCESS_BACKGROUND_LOCATION 없음 (Play 심사 보호)', 'ACCESS_BACKGROUND_LOCATION' not in MANIFEST)
check('AndroidManifest 기존 위치 권한 유지 (FINE/COARSE)', 'ACCESS_FINE_LOCATION' in MANIFEST and 'ACCESS_COARSE_LOCATION' in MANIFEST)

# ======================================================================
print('\n[② HTML 마크업 — SOS 배너·토글·여행 비서 배너·PIN 전용 창]')
# ======================================================================
sos_m = cut('<div id="sosModal" hidden>', '<!-- ==== /v158 🆘 긴급·대사관 ==== -->', html)
check('v220 수정: #sosModal 상단에 📡 실시간 위치 추적 중 배너(#v220TrackBannerSos) — #sosHead 와 #sosScroll 사이',
      'id="v220TrackBannerSos"' in sos_m and 'id="v220TrackBannerSosTx"' in sos_m and 'id="v220TrackStopBtnSos"' in sos_m
      and sos_m.find('id="sosHead"') < sos_m.find('id="v220TrackBannerSos"') < sos_m.find('id="sosScroll"'),
      '')
check('배너 문구 — 📡 실시간 위치 추적 중 · ⏹️ 추적 중지',
      'id="v220TrackBannerSosTx">📡 실시간 위치 추적 중<' in sos_m
      and 'id="v220TrackStopBtnSos">⏹️ 추적 중지<' in sos_m)
em = cut('<div class="p168card" id="v219SosEmerCard">', '    <p id="sosHint">', sos_m)
check('#v219SosEmerCard 안 📡 실시간 위치 추적 링크 포함 체크박스(#v220SosTrackAllow, label for) + 안내 + PIN 버튼',
      'id="v220SosTrackAllow"' in em and 'type="checkbox"' in em and 'for="v220SosTrackAllow"' in em
      and 'id="v220SosTrackAllowLab">📡 실시간 위치 추적 링크 포함<' in em
      and 'id="v220SosTrackHint"' in em and 'id="v220SosPinBtn"' in em and 'id="v220SosPinNote"' in em
      and em.find('id="v219SosEmerResetBtn"') < em.find('id="v220SosTrackBox"'), '')
ai_m = cut('<div class="promodal" id="aiModal" hidden>', '<div id="aiTrialBanner"', html)
check('여행 비서 상단(#aiModal · #aiContext 바로 뒤)에 같은 배너(#v220TrackBannerAi · #v220TrackStopBtnAi)',
      'id="v220TrackBannerAi"' in ai_m and 'id="v220TrackBannerAiTx"' in ai_m and 'id="v220TrackStopBtnAi"' in ai_m
      and ai_m.find('id="aiContext"') < ai_m.find('id="v220TrackBannerAi"'), '')
pin_m = cut('<div id="v220PinModal" hidden>', '<!-- ==== v163 🌤️ 지금 여기 날씨', html)
check('PIN 전용 창 #v220PinModal — 4자리 숫자 입력(maxlength=4 · inputmode=numeric · type=password) · 확인/닫기',
      'id="v220PinModal"' in pin_m and 'id="v220PinInput"' in pin_m and re.search(r'id="v220PinInput"[^>]*maxlength="4"', pin_m) is not None
      and 'inputmode="numeric"' in pin_m and 'type="password"' in pin_m
      and 'id="v220PinOkBtn"' in pin_m and 'id="v220PinCancelBtn"' in pin_m and 'id="v220PinMsg"' in pin_m)
check('PIN 창 · 배너 · 토글 CSS (v220 블록)', '/* ==== v220 📡 SOS 실시간 위치 추적' in html and '#v220PinModal{' in html
      and '.v220trackbar{' in html and '#v220SosTrackAllowRow{' in html and '/* ==== /v220 ==== */' in html)
check('PIN 창 #v220PinModal 이 v215/v220 스크립트보다 앞(HTML)에 있어 클릭·입력 리스너가 붙는다',
      html.find('id="v220PinModal"') < html.find('/* ==== v215 🪭 부드러운 부채꼴 퀵 메뉴 · 🌤️ 날씨/🆘 SOS'))
check('PIN 창에는 지문/생체인증 요소·안내 없음 (BiometricPrompt · 지문 다시 열기 없음)',
      'BiometricPrompt' not in pin_m and 'vaultLockBio' not in pin_m and 'passportUnlock' not in pin_m
      and 'v202Lock' not in pin_m and 'vaultOpen' not in pin_m)
check('sosOpen 이 SOS 창 배너·토글을 다시 칠함 (v220PaintCard · v220PaintBanners)',
      'v220PaintCard(); v220PaintBanners();' in func_src(html, 'sosOpen'))
check('openAiModal 이 여행 비서 배너를 다시 칠함 (v220PaintBanners)', 'v220PaintBanners();' in func_src(html, 'openAiModal'))
check('v215ApplyLang 이 v220 배너·토글을 다시 칠함 (언어 전환)', 'v220PaintCard(); v220PaintBanners();' in func_src(html, 'v215ApplyLang'))

# ======================================================================
print('\n[③ 워커(june-bee-ai v220) — 파일 · API 설계 · 지도 웹페이지]')
# ======================================================================
check('worker/sos-track-worker.js 파일 존재 (배포본과 같은 워커)', bool(WFILE) and len(WORKER_TXT) > 40000, (WFILE + ' ' + str(len(WORKER_TXT))))
check('워커 SOS 경로 5개 — /sos-start · /sos-ping · /sos-stop · /sos-data · /sos-track',
      all(("'/sos-%s'" % s) in WORKER_TXT or ('/sos-%s' % s) in WORKER_TXT for s in ['start', 'ping', 'stop', 'data', 'track'])
      and 'v220U.pathname.startsWith(\'/sos-\')' in WORKER_TXT and "startsWith('/sos-')" in WORKER_TXT)
check('워커 TTL 24시간 · 최근 100포인트 · active true/false · writeToken 검증',
      'V220_TTL_MS = 24 * 3600 * 1000' in WORKER_TXT and 'V220_MAX_POINTS = 100' in WORKER_TXT
      and 'slice(-V220_MAX_POINTS)' in WORKER_TXT and 'active: true' in WORKER_TXT
      and "rec.active = false" in WORKER_TXT and 'bad_token' in WORKER_TXT and 'writeToken' in WORKER_TXT)
check('워커 /sos-data 는 writeToken 을 내려주지 않는다 (응답 필드에 writeToken 없음)',
      "id: rec.id, active: !!rec.active, points: pts" in WORKER_TXT
      and 'writeToken: rec.writeToken' not in WORKER_TXT.split("if (p === '/sos-data')")[1].split("if (p === '/sos-track')")[0])
check('워커 /sos-track 웹페이지 — Leaflet 1.9.4 + OpenStreetMap 타일 · 15초(15000ms) 자동 갱신',
      'leaflet@1.9.4/dist/leaflet.css' in WORKER_TXT and 'leaflet@1.9.4/dist/leaflet.js' in WORKER_TXT
      and 'https://tile.openstreetmap.org/{z}/{x}/{y}.png' in WORKER_TXT and 'setInterval(refresh, 15000)' in WORKER_TXT)
check('워커 지도 페이지 — 현재 위치 마커(L.marker) · 이동 경로 폴리라인(L.polyline) · 마지막 수신 시각 · 상태 배지 2종',
      'L.polyline(' in WORKER_TXT and 'L.marker(' in WORKER_TXT
      and '마지막 수신:' in WORKER_TXT and "'📡 실시간 추적 중'" in WORKER_TXT and "'⏹️ 추적 종료됨'" in WORKER_TXT)
check('워커 저장소 — 기존 US_PROXY Durable Object(sos-store-v1) storage · 키 sos:<id>',
      "idFromName('sos-store-v1')" in WORKER_TXT and "st.put('sos:' + id, rec)" in WORKER_TXT and 'this.state.storage' in WORKER_TXT)
check('워커 지도 페이지 — Referrer-Policy strict-origin-when-cross-origin (OSM 타일 정책) · OSM 타일 오류 시 CARTO(OSM 데이터) 대체 레이어',
      "'Referrer-Policy': 'strict-origin-when-cross-origin'" in WORKER_TXT and 'no-referrer' not in WORKER_TXT
      and 'basemaps.cartocdn.com/rastertiles/voyager' in WORKER_TXT and "osmLayer.on('tileerror'" in WORKER_TXT and 'backupLayer.addTo(map)' in WORKER_TXT)
check('워커 실패 코드 — 404 not_found · 403 bad_token · 409 stopped · 400 bad_coords',
      "error: 'not_found' }, 404" in WORKER_TXT and "error: 'bad_token' }, 403" in WORKER_TXT
      and "error: 'stopped'" in WORKER_TXT and "error: 'bad_coords' }, 400" in WORKER_TXT)

# ======================================================================
print('\n[④ 앱 JS 정적 검사 — 허가 토글 · 발송 때만 ON · PIN 전용 중지]')
# ======================================================================
v220i_txt = cut('  var V215_I18N = {', '\n  };', html)
v220k = ['v220TrackOn', 'v220TrackStop', 'v220TrackAllow', 'v220TrackHint', 'v220PinSetBtn', 'v220PinNoteSet',
         'v220PinNotePassport', 'v220PinTitle', 'v220PinSetupTitle', 'v220PinDesc', 'v220PinSetupDesc', 'v220PinConfirmDesc',
         'v220PinPh', 'v220PinOk', 'v220PinSave', 'v220PinCancel', 'v220PinWrong', 'v220PinNeed4', 'v220PinMismatch',
         'v220PinSaved', 'v220AllowOn', 'v220AllowOff', 'v220PinFirst', 'v220TrackStarted', 'v220TrackStopped',
         'v220TrackLine', 'v220TrackFallback']
lines = v220i_txt.split('\n')
keys_all = {}
for ln in lines:
    m = re.match(r'\s{4}([A-Za-z0-9_]+):\{(.*)\},?\s*$', ln)
    if m:
        keys_all[m.group(1)] = m.group(2)
check('V215_I18N v220 키 27개 모두 존재', all(k in keys_all for k in v220k), str([k for k in v220k if k not in keys_all][:4]))
bad7, nohang = [], []
for k in v220k:
    body = keys_all.get(k, '')
    for lg in LANGS:
        mm = re.search(r'(?:^|, )%s:\'((?:[^\'\\]|\\.)*)\'' % lg, body)
        if not mm or not mm.group(1).strip():
            bad7.append(k + '.' + lg)
        elif lg != 'ko' and HANGUL.search(mm.group(1)):
            nohang.append(k + '.' + lg)
check('V215_I18N v220 키 — 7개 국어 값 완비 · 비한국어 한글 0건', not bad7 and not nohang, str((bad7[:3], nohang[:3])))
check('V215_I18N 배지 문구 — 📡 실시간 위치 추적 중 / ⏹️ 추적 중지 / 📡 실시간 위치 추적 링크 포함',
      "v220TrackOn:{ko:'📡 실시간 위치 추적 중'" in v220i_txt and "v220TrackStop:{ko:'⏹️ 추적 중지'" in v220i_txt
      and "v220TrackAllow:{ko:'📡 실시간 위치 추적 링크 포함'" in v220i_txt
      and "v220TrackLine:{ko:'📡 실시간 위치 추적: {url}'" in v220i_txt)

check('상수 — V220_WORKER · jb220_sos_track_allow · jb220_sos_pin_v1 · jb220_sos_track_state_v1 · 30000ms · 24시간',
      "var V220_WORKER = 'https://june-bee-ai.junseongwon544.workers.dev';" in html
      and "var V220_ALLOW_KEY = 'jb220_sos_track_allow';" in html
      and "var V220_PIN_KEY = 'jb220_sos_pin_v1';" in html
      and "var V220_STATE_KEY = 'jb220_sos_track_state_v1';" in html
      and 'var V220_PING_MS = 30000;' in html and 'var V220_TTL_MS = 24 * 3600 * 1000;' in html
      and "var V220_PASSPORT_PIN_KEY = 'jb202_pass_pin_v1';" in html)
hold_src = nocomment(func_src(html, 'v215SosHold'))
check('v215SosHold — 토글 OFF(v220AllowOn false)면 기존 단발 SMS 그대로(연결 0) · 켜져 있을 때만 v220BeginTrackAndSend',
      'if(!v220AllowOn()) return fallback();' in hold_src and 'v220BeginTrackAndSend({' in hold_src
      and 'v220Online()' in hold_src and 'v215Toast(v215T(\'v220TrackFallback\'))' in hold_src
      and 'vaultOpen' not in hold_src and 'passportUnlock' not in hold_src)
build_src = nocomment(func_src(html, 'v215BuildSosText'))
check('v215BuildSosText — 선택 인자 trackUrl 이 있으면 SMS 끝에 📡 실시간 위치 추적: {url} 줄을 붙인다',
      'function v215BuildSosText(msg, lat, lon, addr, trackUrl)' in build_src
      and "if(trackUrl) lines.push(v215T('v220TrackLine', { url: String(trackUrl) }));" in build_src
      and build_src.find('v215EmbText()') < build_src.find('v220TrackLine'))
begin_src = nocomment(func_src(html, 'v220BeginTrackAndSend'))
check('v220BeginTrackAndSend — /sos-start 로 1회용 세션 → 상태 저장 → SMS(추적 링크) → 루프 시작 → 바로 ping · 실패 시 fallback',
      "'/sos-start'" in begin_src and 'b.trackUrl' in begin_src and "v215BuildSosText(msg, lat, lon, addr, trackUrl)" in begin_src
      and 'v220WriteState(st)' in begin_src and 'v220LoopStart()' in begin_src and 'v220SendPing(' in begin_src
      and 'opt.fallback' in begin_src and "v215T('v220TrackFallback')" in begin_src)
loop_src = nocomment(func_src(html, 'v220LoopStart'))
check('v220LoopStart — setInterval 30초(V220_PING_MS)로 v220PingCycle · 포그라운드(앱 활성) 범위 · 백그라운드 권한 없음',
      'setInterval(' in loop_src and 'V220_PING_MS' in loop_src and 'v220PingCycle()' in loop_src
      and 'requestBackgroundLocation' not in html and 'android.permission.ACCESS_BACKGROUND_LOCATION' not in html)
stop_open_src = nocomment(func_src(html, 'v220StopOpen'))
check('v220StopOpen — 지문/생체인증·여권잠금 절대 없음(vaultOpen · v202LockGate · v202LockBio · passportUnlock · BiometricPrompt 0) · PIN 창만',
      'v220PinOpen(' in stop_open_src
      and all(x not in stop_open_src for x in ['vaultOpen', 'v202LockGate', 'v202LockBio', 'passportUnlock', 'BiometricPrompt', 'AndroidNative', 'vaultLock']))
pin_sub_src = nocomment(func_src(html, 'v220PinSubmit'))
check('v220PinSubmit — PIN 일치(v220PinMatch)해야만 v220StopTrack · 불일치면 그대로 유지 · 미설정이면 설정부터',
      'v220PinMatch(p)' in pin_sub_src and 'v220StopTrack(true)' in pin_sub_src and "v220PinFail('v220PinWrong')" in pin_sub_src
      and 'v220PinStore(v220PinSetupFirst)' in pin_sub_src and "v220PinMode = 'confirm'" in pin_sub_src
      and 'vaultOpen' not in pin_sub_src and 'passportUnlock' not in pin_sub_src)
stop_track_src = nocomment(func_src(html, 'v220StopTrack'))
check('v220StopTrack — /sos-stop 전송 + 루프 중지 + 상태 삭제 + 배너 숨김',
      "'/sos-stop'" in stop_track_src and 'v220LoopStop()' in stop_track_src and 'v220WriteState(null)' in stop_track_src
      and 'v220PaintBanners()' in stop_track_src)
allow_src = nocomment(func_src(html, 'v220OnAllowChange'))
check('v220OnAllowChange — PIN 이 없으면 먼저 4자리 PIN 설정(v220PinOpen setup) · 취소/미설정이면 허가 OFF 유지',
      "if(!v220SavedPin())" in allow_src and "v220PinOpen('setup'" in allow_src and 'v220SetAllow(true)' in allow_src
      and "v215T('v220PinFirst')" in allow_src and 'cb.checked = false' in allow_src)
check('PIN 저장은 해시(v220PinHash) — 평문 4자리 PIN 을 저장하지 않는다',
      'function v220PinHash(' in html and "localStorage.setItem(V220_PIN_KEY, v220PinHash(d))" in html
      and 'h = (h * 31 + p.charCodeAt(i)) | 0' in func_src(html, 'v220PinHash'))

# ======================================================================
print('\n[⑤ quickjs — 토글 OFF/ON · 발송 · 30초 루프 · PIN 전용 중지 · 실패 폴백]')
# ======================================================================
_s = html.find('/* ==== v215 🪭 부드러운 부채꼴 퀵 메뉴 · 🌤️ 날씨/🆘 SOS 퀵 메뉴 · 비상 연락처 · 라이브 HUD')
_e = html.find('/* ==== /v215 ==== */', _s)
V215_JS = html[_s:_e]
check('v215+v216+v217+v218+v219+v220 JS 블록 추출', len(V215_JS) > 130000
      and 'function v220BeginTrackAndSend' in V215_JS and 'function v220StopOpen' in V215_JS
      and 'function v219WxSearch' in V215_JS, str(len(V215_JS)))

# v219 테스트의 MOCK (같은 대역 문서) 을 그대로 쓰고 v220 요소·SOS fetch 모의만 얹는다
v219_test_path = os.path.join(HERE, 'v219_travel_weather_gear.py')
v219_src = open(v219_test_path, encoding='utf-8').read()
mi = v219_src.find("MOCK = r'''")
mj = v219_src.find("'''", mi + len("MOCK = r'''"))
MOCK = v219_src[mi + len("MOCK = r'''"):mj]

V220_ELS = r'''
['v220TrackBannerSos','v220TrackBannerSosTx','v220TrackStopBtnSos','v220TrackBannerAi','v220TrackBannerAiTx','v220TrackStopBtnAi',
 'v220SosTrackAllow','v220SosTrackAllowLab','v220SosTrackHint','v220SosPinBtn','v220SosPinNote',
 'v220PinModal','v220PinTitle','v220PinDesc','v220PinInput','v220PinMsg','v220PinOkBtn','v220PinCancelBtn'].forEach(__el2);
__els['v220PinModal'].hidden = true;
__els['v220TrackBannerSos'].hidden = true;
__els['v220TrackBannerAi'].hidden = true;
var __online = true, __lat = 35.8333, __lon = 128.6199, __acc = 12, __geoFail = false;
AND.isOnline = function(){ return __online; };
var __ivMs = [];
var __origSetInterval = setInterval;
setInterval = function(fn, ms){ __ivMs.push(ms); return __origSetInterval(fn, ms); };
navigator.geolocation.getCurrentPosition = function(ok, err, o){
  if(__geoFail){ if(err) err(new Error('no_fix')); return; }
  ok({ coords:{ latitude:__lat, longitude:__lon, accuracy:__acc } });
};
var __origFetch = fetch;
var __sosCalls = [], __sosMode = 'ok', __sosId = 'a1b2c3d4e5f60718293a4b5c', __sosTok = 'tok_abcdef0123456789abcdef0123456789';
function fetch(url, opts){
  url = String(url);
  if(url.indexOf('/sos-') >= 0){
    var b = null; try{ b = opts && opts.body ? JSON.parse(opts.body) : null; }catch(e){ b = null; }
    var path = url.replace(/^https?:\/\/[^/]+/, '');
    __sosCalls.push({ path:path, body:b });
    if(path.indexOf('/sos-start') === 0){
      if(__sosMode === 'startfail') return Promise.reject(new Error('net_down'));
      if(__sosMode === 'start500') return __resp(500, JSON.stringify({ ok:false, error:'boom' }));
      return __resp(200, JSON.stringify({ ok:true, id:__sosId, writeToken:__sosTok, ttlSec:86400,
        expiresAt: Date.now() + 86400000,
        trackUrl:'https://june-bee-ai.junseongwon544.workers.dev/sos-track?id=' + __sosId }));
    }
    if(path.indexOf('/sos-ping') === 0){
      if(__sosMode === 'pingstopped') return __resp(409, JSON.stringify({ ok:false, error:'stopped', active:false }));
      if(__sosMode === 'pingfail') return Promise.reject(new Error('net_down'));
      return __resp(200, JSON.stringify({ ok:true, active:true, count:1, points:1 }));
    }
    if(path.indexOf('/sos-stop') === 0){
      return __resp(200, JSON.stringify({ ok:true, active:false, stoppedAt: Date.now() }));
    }
  }
  return __origFetch(url, opts);
}
'''


def flush(ctx, n=400):
    for _ in range(n):
        try:
            if not ctx.execute_pending_job():
                break
        except Exception as e:
            print('   job err', str(e)[:160])
            break


def jeval(ctx, code):
    return ctx.eval(code)


ctx = quickjs.Context()
ctx.eval(MOCK)
ctx.eval(V220_ELS)
ctx.eval(V215_JS)
flush(ctx)

# ---- ⑤-1 초기 상태: 기본 OFF · 배너 숨김 · 배지 문구 ---- #
d0 = json.loads(jeval(ctx, r'''
__out = {};
var J = window.jb220;
__out.has = !!(J && window.jb215 && window.jb219);
__out.worker = J.WORKER; __out.pingMs = J.pingMs; __out.ttlMs = J.ttlMs;
__out.allow0 = J.allowOn();
__out.state0 = J.readState();
__out.banner0 = (__els['v220TrackBannerSos'].hidden === true && __els['v220TrackBannerAi'].hidden === true);
__out.pinModal0 = (__els['v220PinModal'].hidden === true);
__out.loop0 = J.isLooping();
__out.label0 = __els['v220SosTrackAllowLab'].textContent;
__out.hint0 = __els['v220SosTrackHint'].textContent;
__out.pinBtn0 = __els['v220SosPinBtn'].textContent;
__out.pinNoteHidden0 = (__els['v220SosPinNote'].hidden === true);
J.paintBanners();
__out.bannerTx = __els['v220TrackBannerSosTx'].textContent + ' | ' + __els['v220TrackBannerAiTx'].textContent;
__out.stopTx = __els['v220TrackStopBtnSos'].textContent + ' | ' + __els['v220TrackStopBtnAi'].textContent;
JSON.stringify(__out);
'''))
check('quickjs: jb220 초기화 · 워커 URL · 30초 ping · 24시간 TTL · 기본 허가 OFF · 배너 숨김 · 루프 없음',
      d0.get('has') is True and d0.get('worker') == 'https://june-bee-ai.junseongwon544.workers.dev'
      and d0.get('pingMs') == 30000 and d0.get('ttlMs') == 86400000
      and d0.get('allow0') is False and d0.get('state0') is None
      and d0.get('banner0') is True and d0.get('pinModal0') is True and d0.get('loop0') is False,
      str([d0.get('allow0'), d0.get('banner0'), d0.get('pinModal0')]))
check('quickjs: SOS 카드 문구 — 📡 실시간 위치 추적 링크 포함 · 꾹 누르면 링크 · PIN 버튼 · PIN 메모 숨김',
      d0.get('label0') == '📡 실시간 위치 추적 링크 포함' and '꾹 누르면' in (d0.get('hint0') or '')
      and d0.get('pinBtn0') == '🔑 추적 중지 PIN 설정/변경' and d0.get('pinNoteHidden0') is True)
check('quickjs: 배너 문구 📡 실시간 위치 추적 중 · ⏹️ 추적 중지 (SOS 창·여행 비서 둘 다)',
      d0.get('bannerTx') == '📡 실시간 위치 추적 중 | 📡 실시간 위치 추적 중'
      and d0.get('stopTx') == '⏹️ 추적 중지 | ⏹️ 추적 중지', str(d0.get('bannerTx')))

# ---- ⑤-2 평소(토글 OFF) — SOS 꾹 눌러도 /sos-start·루프 없음 (기존 단발 SMS 그대로) ---- #
d1 = json.loads(jeval(ctx, r'''
__out = {};
__sms.length = 0; __sosCalls.length = 0; __toasts.length = 0; __intervals.length = 0;
window.jb215.emergSave('+82 10-1111-2222', '도와주세요 SOS');
__out.allow = window.jb220.allowOn();
__out.hold = window.jb215.sosHold(false);
__out.smsN = __sms.length;
__out.smsBody = __sms.length ? __sms[__sms.length - 1].b : '';
__out.smsP = __sms.length ? __sms[__sms.length - 1].p : '';
__out.sosCalls = __sosCalls.length;
__out.loop = window.jb220.isLooping();
__out.state = window.jb220.readState();
__out.ivs = __intervals.length;
__out.bannerHidden = __els['v220TrackBannerSos'].hidden;
JSON.stringify(__out);
'''))
flush(ctx)
check('quickjs: 토글 OFF(기본) — SOS 꾹 눌러도 /sos-start 0회 · 루프 0 · 상태 없음 · 기존 단발 GPS+구글 지도 링크 SMS 그대로',
      d1.get('allow') is False and d1.get('hold') is True and d1.get('smsN') == 1
      and d1.get('smsP') == '+821011112222' and '도와주세요 SOS' in (d1.get('smsBody') or '')
      and 'https://www.google.com/maps?q=' in (d1.get('smsBody') or '')
      and '/sos-track' not in (d1.get('smsBody') or '')
      and d1.get('sosCalls') == 0 and d1.get('loop') is False and d1.get('state') is None
      and d1.get('ivs') == 0 and d1.get('bannerHidden') is True,
      str([d1.get('sosCalls'), d1.get('ivs'), d1.get('smsN')]))

# ---- ⑤-3 토글 ON → PIN 미설정이면 4자리 PIN 먼저 설정(2회 확인) ---- #
d2 = json.loads(jeval(ctx, r'''
__out = {};
__toasts.length = 0; __sms.length = 0; __sosCalls.length = 0;
__out.saved0 = window.jb220.savedPin();
__els['v220SosTrackAllow'].checked = true;
__els['v220SosTrackAllow']._l['change'][0]();
__out.allowAfterClick = window.jb220.allowOn();
__out.cbChecked = __els['v220SosTrackAllow'].checked;
__out.modalOpen = (__els['v220PinModal'].hidden === false);
__out.title = __els['v220PinTitle'].textContent;
__out.desc = __els['v220PinDesc'].textContent;
__out.toast1 = __toasts[__toasts.length - 1];
/* 4자리 미만 */
__els['v220PinInput'].value = '12';
__out.r1 = window.jb220.pinSubmit();
__out.msg1 = __els['v220PinMsg'].textContent;
/* 새 PIN 1234 → 확인 단계 */
__els['v220PinInput'].value = '1234';
__out.r2 = window.jb220.pinSubmit();
__out.desc2 = __els['v220PinDesc'].textContent;
/* 확인 불일치 */
__els['v220PinInput'].value = '5678';
__out.r3 = window.jb220.pinSubmit();
__out.msg3 = __els['v220PinMsg'].textContent;
__out.storedAfterMismatch = !!__store['jb220_sos_pin_v1'];
/* 같은 PIN 1234 → 저장 + 허가 ON */
__els['v220PinInput'].value = '1234';
__out.r4 = window.jb220.pinSubmit();
__out.modalClosed = (__els['v220PinModal'].hidden === true);
__out.allow1 = window.jb220.allowOn();
__out.checkNow = __els['v220SosTrackAllow'].checked;
__out.pinStored = String(__store['jb220_sos_pin_v1'] || '');
__out.match1234 = window.jb220.pinMatch('1234');
__out.match0000 = window.jb220.pinMatch('0000');
__out.noteHidden = __els['v220SosPinNote'].hidden;
__out.noteTx = __els['v220SosPinNote'].textContent;
__out.toast2 = __toasts[__toasts.length - 1];
__out.toastsJoined = __toasts.join(' | ');
__out.sosCalls = __sosCalls.length;
JSON.stringify(__out);
'''))
ph = d2.get('pinStored') or ''
check('quickjs: PIN 없는 첫 토글 ON → 허가 OFF 유지 · PIN 설정 창 안내(4자리 미만 오류 · 2회 확인 불일치 오류)',
      d2.get('saved0') is None and d2.get('allowAfterClick') is False and d2.get('cbChecked') is False
      and d2.get('modalOpen') is True and d2.get('title') == '🔑 추적 중지 PIN 설정'
      and '4자리' in (d2.get('desc') or '') and 'PIN' in (d2.get('toast1') or '')
      and d2.get('r1') is False and '4자리' in (d2.get('msg1') or '')
      and d2.get('r2') is True and '한 번 더' in (d2.get('desc2') or '')
      and d2.get('r3') is False and '서로 달라요' in (d2.get('msg3') or '')
      and d2.get('storedAfterMismatch') is False, str([d2.get('title'), d2.get('msg1')]))
check('quickjs: 같은 4자리 PIN 두 번 → 해시 저장(jb220_sos_pin_v1 · 평문 없음) · 허가 ON · 토글 체크 · PIN 메모 표시',
      d2.get('r4') is True and d2.get('modalClosed') is True and d2.get('allow1') is True
      and d2.get('checkNow') is True and ph.startswith('p') and '1234' not in ph and len(ph) <= 8
      and d2.get('match1234') is True and d2.get('match0000') is False
      and d2.get('noteHidden') is False and '4자리 PIN' in (d2.get('noteTx') or '')
      and '저장' in (d2.get('toastsJoined') or '') and '링크를 포함' in (d2.get('toast2') or '')
      and d2.get('sosCalls') == 0, ph[:12])

# ---- ⑤-4 실제 SOS 발송(허가 ON) — /sos-start → SMS 끝 추적 링크 → 30초 루프 → 첫 ping ---- #
d3a = json.loads(jeval(ctx, r'''
__out = {};
__sms.length = 0; __sosCalls.length = 0; __toasts.length = 0; __intervals.length = 0;
__online = true; __sosMode = 'ok'; __lat = 35.8333; __lon = 128.6199; __acc = 12;
__out.allow = window.jb220.allowOn();
__out.hold = window.jb215.sosHold(false);   /* async — flush 뒤 확인 */
__out.smsSync = __sms.length;
JSON.stringify(__out);
'''))
flush(ctx)
d3 = json.loads(jeval(ctx, r'''
__out = {};
var J = window.jb220;
__out.smsN = __sms.length;
__out.smsBody = __sms.length ? __sms[__sms.length - 1].b : '';
__out.smsP = __sms.length ? __sms[__sms.length - 1].p : '';
__out.calls = __sosCalls.map(function(c){ return c.path; });
__out.startBody = (__sosCalls.length && __sosCalls[0].path.indexOf('/sos-start') === 0) ? __sosCalls[0].body : null;
__out.pingBody = (__sosCalls.length > 1 && __sosCalls[1].path.indexOf('/sos-ping') === 0) ? __sosCalls[1].body : null;
__out.state = J.readState();
__out.stored = __store['jb220_sos_track_state_v1'] || '';
__out.loop = J.isLooping();
__out.iv = (function(){ for(var i=0;i<__intervals.length;i++) if(!__intervals[i].dead) return { fn:typeof __intervals[i].fn }; return null; })();
__out.ivMs = __ivMs[__ivMs.length - 1];
__out.bannerSos = (__els['v220TrackBannerSos'].hidden === false);
__out.bannerAi = (__els['v220TrackBannerAi'].hidden === false);
__out.toast = __toasts[__toasts.length - 1];
__out.bio = __bioCalls.length; __out.vault = __vaultCalls.length;
JSON.stringify(__out);
'''))
body3 = d3.get('smsBody') or ''
st3 = d3.get('state') or {}
tr3 = 'https://june-bee-ai.junseongwon544.workers.dev/sos-track?id=' + '__sosId__'
check('quickjs: 허가 ON 실제 SOS 발송 → /sos-start 호출 · 1회용 세션 저장(id·writeToken·trackUrl·active)',
      d3a.get('allow') is True and d3a.get('hold') is True and d3a.get('smsSync') == 0
      and d3.get('calls', [])[:2] == ['/sos-start', '/sos-ping']
      and st3.get('id') == 'a1b2c3d4e5f60718293a4b5c' and st3.get('writeToken') == 'tok_abcdef0123456789abcdef0123456789'
      and st3.get('active') is True and 'sos-track?id=a1b2c3d4e5f60718293a4b5c' in (st3.get('trackUrl') or '')
      and (d3.get('stored') or '').startswith('{') and '"active":true' in (d3.get('stored') or ''), str(d3.get('calls')))
check('quickjs: SMS 끝에 "📡 실시간 위치 추적: https://.../sos-track?id=..." 자동 첨부 · 기존 GPS 좌표·구글 지도 링크 유지',
      d3.get('smsN') == 1 and d3.get('smsP') == '+821011112222'
      and 'https://www.google.com/maps?q=35.833300,128.619900' in body3
      and body3.rstrip().endswith('📡 실시간 위치 추적: https://june-bee-ai.junseongwon544.workers.dev/sos-track?id=a1b2c3d4e5f60718293a4b5c')
      and body3.count('📡 실시간 위치 추적:') == 1, body3.split('\n')[-1][:70])
check('quickjs: 발송 즉시 첫 /sos-ping — id·writeToken·lat·lon·acc·ts · 30초 인터벌 등록 · 배너 표시 · 지문/여권 0회',
      (d3.get('pingBody') or {}).get('id') == 'a1b2c3d4e5f60718293a4b5c'
      and (d3.get('pingBody') or {}).get('writeToken') == 'tok_abcdef0123456789abcdef0123456789'
      and abs((d3.get('pingBody') or {}).get('lat', 0) - 35.8333) < 1e-6
      and abs((d3.get('pingBody') or {}).get('lon', 0) - 128.6199) < 1e-6
      and (d3.get('pingBody') or {}).get('acc') == 12
      and isinstance((d3.get('pingBody') or {}).get('ts'), int)
      and d3.get('loop') is True and d3.get('ivMs') == 30000 and (d3.get('iv') or {}).get('fn') == 'function'
      and d3.get('bannerSos') is True and d3.get('bannerAi') is True
      and '실시간 위치 추적을 시작' in (d3.get('toast') or '')
      and d3.get('bio') == 0 and d3.get('vault') == 0, str(d3.get('iv')))

# ---- ⑤-5 30초 루프 — 다음 tick 에 새 위치로 /sos-ping ---- #
_ = jeval(ctx, r'''
__sosCalls.length = 0; __lat = 35.8400; __lon = 128.6200; __acc = 8;
(function(){ for(var i=0;i<__intervals.length;i++) if(!__intervals[i].dead){ __intervals[i].fn(); return true; } return false; })();
JSON.stringify({});
''')
flush(ctx)
d4 = json.loads(jeval(ctx, r'''
__out = {};
__out.calls = __sosCalls.map(function(c){ return c.path; });
__out.ping = (__sosCalls.length && __sosCalls[0].path.indexOf('/sos-ping') === 0) ? __sosCalls[0].body : null;
__out.state = !!window.jb220.readState();
JSON.stringify(__out);
'''))
check('quickjs: 30초 인터벌 tick → 새 GPS 좌표로 /sos-ping(id·writeToken 포함) · 상태 유지',
      d4.get('calls') == ['/sos-ping'] and (d4.get('ping') or {}).get('id') == 'a1b2c3d4e5f60718293a4b5c'
      and abs((d4.get('ping') or {}).get('lat', 0) - 35.84) < 1e-6
      and abs((d4.get('ping') or {}).get('lon', 0) - 128.62) < 1e-6 and d4.get('state') is True, str(d4.get('calls')))

# ---- ⑤-6 ⏹️ 추적 중지 — PIN만 · 지문/여권 잠금 0회 · 틀린 PIN 유지 · 맞으면 /sos-stop + 종료 ---- #
d5 = json.loads(jeval(ctx, r'''
__out = {};
__bioCalls.length = 0; __vaultCalls.length = 0; __sosOpenCalls.length = 0; __sosCalls.length = 0; __toasts.length = 0;
__els['v220TrackStopBtnSos']._l['click'][0]();
__out.modalOpen = (__els['v220PinModal'].hidden === false);
__out.title = __els['v220PinTitle'].textContent;
__out.desc = __els['v220PinDesc'].textContent;
__out.okBtn = __els['v220PinOkBtn'].textContent;
__out.bio0 = __bioCalls.length; __out.vault0 = __vaultCalls.length; __out.sosOpen0 = __sosOpenCalls.length;
/* 틀린 PIN */
__els['v220PinInput'].value = '0000';
__out.rWrong = window.jb220.pinSubmit();
__out.msgWrong = __els['v220PinMsg'].textContent;
__out.modalStill = (__els['v220PinModal'].hidden === false);
__out.stateStill = !!window.jb220.readState();
__out.loopStill = window.jb220.isLooping();
__out.stopCallsAfterWrong = __sosCalls.length;
/* 맞는 PIN 1234 */
__els['v220PinInput'].value = '1234';
__out.rOk = window.jb220.pinSubmit();
__out.modalClosed = (__els['v220PinModal'].hidden === true);
__out.calls = __sosCalls.map(function(c){ return c.path; });
__out.stopBody = (__sosCalls.length && __sosCalls[0].path.indexOf('/sos-stop') === 0) ? __sosCalls[0].body : null;
__out.stateAfter = window.jb220.readState();
__out.storedAfter = __store['jb220_sos_track_state_v1'] == null;
__out.loopAfter = window.jb220.isLooping();
__out.liveIv = __intervals.filter(function(x){ return !x.dead; }).length;
__out.bannerAfter = (__els['v220TrackBannerSos'].hidden === true && __els['v220TrackBannerAi'].hidden === true);
__out.toast = __toasts[__toasts.length - 1];
__out.bio1 = __bioCalls.length; __out.vault1 = __vaultCalls.length; __out.sosOpen1 = __sosOpenCalls.length;
JSON.stringify(__out);
'''))
check('quickjs: ⏹️ 추적 중지 누름 → PIN 입력창만(지문/생체인증·여권잠금·vaultOpen 0회) · 제목/버튼 문구',
      d5.get('modalOpen') is True and d5.get('title') == '⏹️ 실시간 위치 추적 중지'
      and '4자리' in (d5.get('desc') or '') and d5.get('okBtn') == '⏹️ 추적 중지'
      and d5.get('bio0') == 0 and d5.get('vault0') == 0 and d5.get('sosOpen0') == 0, str(d5.get('title')))
check('quickjs: 틀린 PIN → "PIN이 달라요" · 추적 유지(상태·루프·창 열림) · /sos-stop 0회',
      d5.get('rWrong') is False and d5.get('msgWrong') == 'PIN이 달라요' and d5.get('modalStill') is True
      and d5.get('stateStill') is True and d5.get('loopStill') is True and d5.get('stopCallsAfterWrong') == 0)
check('quickjs: 맞는 PIN → /sos-stop(id·writeToken) · 상태 삭제 · 루프 중지 · 배너 숨김 · 종료 안내 · 지문/여권 0회',
      d5.get('rOk') is True and d5.get('modalClosed') is True and d5.get('calls') == ['/sos-stop']
      and (d5.get('stopBody') or {}).get('id') == 'a1b2c3d4e5f60718293a4b5c'
      and (d5.get('stopBody') or {}).get('writeToken') == 'tok_abcdef0123456789abcdef0123456789'
      and d5.get('stateAfter') is None and d5.get('storedAfter') is True and d5.get('loopAfter') is False
      and d5.get('liveIv') == 0 and d5.get('bannerAfter') is True
      and '중지' in (d5.get('toast') or '')
      and d5.get('bio1') == 0 and d5.get('vault1') == 0 and d5.get('sosOpen1') == 0,
      str([d5.get('calls'), d5.get('liveIv'), d5.get('bio1'), d5.get('vault1')]))

# ---- ⑤-7 오프라인 · /sos-start 실패 → 기존 단발 GPS+구글 지도 링크로 막힘 없이 발송 ---- #
d6 = json.loads(jeval(ctx, r'''
__out = {};
__sms.length = 0; __sosCalls.length = 0; __toasts.length = 0; __intervals.length = 0;
__online = false; __sosMode = 'ok';
__out.holdOff = window.jb215.sosHold(false);
__out.smsOffN = __sms.length;
__out.smsOff = __sms.length ? __sms[__sms.length - 1].b : '';
__out.callsOff = __sosCalls.length;
__out.toastOff = __toasts[__toasts.length - 1];
__out.loopOff = window.jb220.isLooping();
__online = true; __sms.length = 0; __sosCalls.length = 0; __sosMode = 'startfail';
__out.holdFail = window.jb215.sosHold(false);
JSON.stringify(__out);
'''))
flush(ctx)
d6b = json.loads(jeval(ctx, r'''
__out = {};
__out.smsN = __sms.length;
__out.sms = __sms.length ? __sms[__sms.length - 1].b : '';
__out.calls = __sosCalls.map(function(c){ return c.path; });
__out.state = window.jb220.readState();
__out.loop = window.jb220.isLooping();
__out.toast = __toasts[__toasts.length - 1];
__out.banner = __els['v220TrackBannerSos'].hidden;
__sosMode = 'ok';
JSON.stringify(__out);
'''))
check('quickjs: 오프라인(허가 ON) → 연결 시도 0회 · 기존 GPS·구글 지도 링크 SMS 바로 열림 · 루프 0 · 안내 토스트',
      d6.get('holdOff') is True and d6.get('smsOffN') == 1 and 'https://www.google.com/maps?q=' in (d6.get('smsOff') or '')
      and '/sos-track' not in (d6.get('smsOff') or '') and d6.get('callsOff') == 0
      and d6.get('loopOff') is False and '실시간 추적 연결에 실패' in (d6.get('toastOff') or ''))
check('quickjs: /sos-start 네트워크 실패 → 기존 단발 SMS 로 막힘 없이 발송 · 상태·루프 없음 · 배너 숨김 · 폴백 안내',
      d6b.get('smsN') == 1 and 'https://www.google.com/maps?q=' in (d6b.get('sms') or '')
      and '/sos-track' not in (d6b.get('sms') or '') and d6b.get('calls') == ['/sos-start']
      and d6b.get('state') is None and d6b.get('loop') is False and d6b.get('banner') is True
      and '실시간 추적 연결에 실패' in (d6b.get('toast') or ''), str(d6b.get('calls')))

# ---- ⑤-8 여권 4자리 PIN(jb202_pass_pin_v1) 공유 — 별도 PIN 없으면 여권 PIN 으로 토글 ON·중지 ---- #
d7 = json.loads(jeval(ctx, r'''
__out = {};
try{ localStorage.removeItem('jb220_sos_pin_v1'); }catch(e0){}
__store['jb202_pass_pin_v1'] = window.jb220.pinHash('4321');
__store['jb220_sos_track_allow'] = '0';
window.jb220.paintCard();
__out.saved = window.jb220.savedPin();
__out.noteTx = __els['v220SosPinNote'].textContent;
__out.noteHidden = __els['v220SosPinNote'].hidden;
__out.match4321 = window.jb220.pinMatch('4321');
__out.match1234 = window.jb220.pinMatch('1234');
__els['v220SosTrackAllow'].checked = true;
__els['v220SosTrackAllow']._l['change'][0]();
__out.allow = window.jb220.allowOn();
__out.modalOpen = (__els['v220PinModal'].hidden === false);
__sms.length = 0; __sosCalls.length = 0; __toasts.length = 0;
window.jb215.sosHold(false);
JSON.stringify(__out);
'''))
flush(ctx)
d7b = json.loads(jeval(ctx, r'''
__out = {};
__out.active = !!window.jb220.readState();
__els['v220TrackStopBtnAi']._l['click'][0]();
__out.title = __els['v220PinTitle'].textContent;
__out.modalOpen = (__els['v220PinModal'].hidden === false);
__els['v220PinInput'].value = '4321';
__out.r = window.jb220.pinSubmit();
__out.stopped = (window.jb220.readState() === null && window.jb220.isLooping() === false);
__out.calls = __sosCalls.map(function(c){ return c.path; });
JSON.stringify(__out);
'''))
check('quickjs: 여권 PIN(jb202_pass_pin_v1) 있으면 별도 PIN 없이도 토글 ON · 메모에 여권 PIN 공유 안내 · 4321 일치',
      (d7.get('saved') or {}).get('own') is False and d7.get('noteHidden') is False
      and '여권 4자리 PIN' in (d7.get('noteTx') or '')
      and d7.get('match4321') is True and d7.get('match1234') is False
      and d7.get('allow') is True and d7.get('modalOpen') is False, str(d7.get('saved')))
check('quickjs: 여권 PIN 4321 로 여행 비서 배너의 ⏹️ 추적 중지 → /sos-stop · 종료',
      d7b.get('active') is True and d7b.get('modalOpen') is True and d7b.get('title') == '⏹️ 실시간 위치 추적 중지'
      and d7b.get('r') is True and d7b.get('stopped') is True and d7b.get('calls') == ['/sos-start', '/sos-ping', '/sos-stop'],
      str(d7b.get('calls')))

# ---- ⑤-9 서버가 이미 종료됨(409 stopped) → 로컬 루프·상태 종료 ---- #
d8a = json.loads(jeval(ctx, r'''
__out = {};
__sms.length = 0; __sosCalls.length = 0; __intervals.length = 0; __toasts.length = 0;
__sosMode = 'ok'; __online = true;
window.jb215.sosHold(false);
JSON.stringify(__out);
'''))
flush(ctx)
d8 = json.loads(jeval(ctx, r'''
__out = {};
__out.active0 = !!window.jb220.readState();
__out.loop0 = window.jb220.isLooping();
__sosCalls.length = 0; __sosMode = 'pingstopped';
(function(){ for(var i=0;i<__intervals.length;i++) if(!__intervals[i].dead){ __intervals[i].fn(); return true; } return false; })();
JSON.stringify(__out);
'''))
flush(ctx)
d8b = json.loads(jeval(ctx, r'''
__out = {};
__out.calls = __sosCalls.map(function(c){ return c.path; });
__out.state = window.jb220.readState();
__out.loop = window.jb220.isLooping();
__out.liveIv = __intervals.filter(function(x){ return !x.dead; }).length;
__out.banner = __els['v220TrackBannerSos'].hidden;
__sosMode = 'ok';
JSON.stringify(__out);
'''))
check('quickjs: /sos-ping 응답 409 stopped → 로컬 상태·루프 종료 · 배너 숨김',
      d8.get('active0') is True and d8.get('loop0') is True and d8b.get('calls') == ['/sos-ping']
      and d8b.get('state') is None and d8b.get('loop') is False and d8b.get('liveIv') == 0 and d8b.get('banner') is True,
      str(d8b.get('calls')))

# ---- ⑤-10 영어 UI — v220 문구 한글 0건 ---- #
d9 = json.loads(jeval(ctx, r'''
__out = {};
uiLang = 'en';
__store['jb220_sos_pin_v1'] = window.jb220.pinHash('1234');
__store['jb220_sos_track_state_v1'] = JSON.stringify({ id:'a1b2c3d4e5f60718293a4b5c', writeToken:'t', trackUrl:'https://x', startedAt:Date.now(), active:true });
window.jb220.paintCard(); window.jb220.paintBanners();
__out.labels = [__els['v220SosTrackAllowLab'].textContent, __els['v220SosTrackHint'].textContent, __els['v220SosPinBtn'].textContent, __els['v220SosPinNote'].textContent];
__out.banners = [__els['v220TrackBannerSosTx'].textContent, __els['v220TrackBannerAiTx'].textContent, __els['v220TrackStopBtnSos'].textContent, __els['v220TrackStopBtnAi'].textContent];
window.jb220.pinOpen('stop', null);
__out.stop = [__els['v220PinTitle'].textContent, __els['v220PinDesc'].textContent, __els['v220PinOkBtn'].textContent];
__els['v220PinInput'].value = '0000'; window.jb220.pinSubmit();
__out.msg = __els['v220PinMsg'].textContent;
window.jb220.pinOpen('setup', null);
__out.setup = [__els['v220PinTitle'].textContent, __els['v220PinDesc'].textContent, __els['v220PinOkBtn'].textContent];
__els['v220PinInput'].value = '4321'; window.jb220.pinSubmit();
__out.msg2 = __els['v220PinDesc'].textContent;
__out.line = window.jb215.t('v220TrackLine', { url:'https://june-bee-ai.junseongwon544.workers.dev/sos-track?id=x' });
__out.fallback = window.jb215.t('v220TrackFallback');
window.jb220.pinClose();
window.jb220.loopStop(); window.jb220.writeState(null);
try{ delete __store['jb220_sos_track_state_v1']; }catch(e){}
uiLang = 'ko';
JSON.stringify(__out);
'''))
all9 = []
for k in ['labels', 'banners', 'stop', 'setup']:
    all9 += [x for x in (d9.get(k) or []) if isinstance(x, str)]
all9 += [d9.get('msg') or '', d9.get('msg2') or '', d9.get('line') or '', d9.get('fallback') or '']
check('quickjs: 영어 UI — v220 토글·배너·PIN 창·문자 줄·폴백 안내 모두 영어 · 한글 0건',
      all(x.strip() for x in all9) and not any(HANGUL.search(x) for x in all9)
      and 'PIN' in (d9.get('msg') or '') and 'PIN' in (d9.get('msg2') or '')
      and 'https://june-bee-ai.junseongwon544.workers.dev/sos-track?id=x' in (d9.get('line') or '')
      and all(x.strip() for x in all9), str([x[:24] for x in all9[:4]]))

# ======================================================================
print('\n' + '=' * 74)
print('%d개 검사 · 실패 %d개' % (checks[0], len(fails)))
if fails:
    print('실패 목록:')
    for f in fails:
        print('  -', f)
    sys.exit(1)
print('v220 모든 검사 통과 ✅')
