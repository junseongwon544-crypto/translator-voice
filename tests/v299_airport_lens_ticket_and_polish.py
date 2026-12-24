# -*- coding: utf-8 -*-
"""v299 검사 — June bee v299 (1.0.153) 📐 하단 여백 균일화 · 📷 미니 퀵메뉴 배지 · 🛫 공항 개선 · 🛍️ 구글 렌즈 · 🪪 항공권 페이지 분리 · ✉️ 푸터 이동

  v299 요구사항 10가지 (모두 7개 국어 ko/en/ja/zh/th/vi/es):
   ① 두 기기(갤럭시/샤오미) 하단 여백 균일화 — --jb-sab / html.jb-native-insets / --jb-barh 60px
      · MainActivity pushNativeInsetCss → html.jb-native-insets + --jb-nav-b(dp) · rootFrame padding 이 내비게이션 바를 맡으므로 CSS 이중 가산 제거
   ② 하단 📷 버튼 옆·모서리에 미니 퀵메뉴 아이콘 배지(🖼️ · ✏️ · 🎙️)가 살짝 삐꼼 · 꾹 누르면(420ms) 퀵메뉴 열림
   ③ 「1. 무료 키 받기」 [확인] → [받기] (ko 받기, en Get, ja 取得, zh 获取, th รับ, vi Nhận, es Obtener) · ai286Get
   ④ 🆘 음성 SOS 감지 기본 ON — localStorage jb221_voice_sos_on 이 '0' 이 아니면 ON · 체크박스 checked · 안내 문구 「기본 켜짐」
   ⑤ 숙소 「직접 입력 / 수정」 위 칸 기본 접힘 — v238 openHotel → jb176.foldSet('hotel', false)
   ⑥ 공항 혼잡도(#airportModal) 4가지 — ① 💾 편명 저장 가운데 정렬 ② 편명+날짜만 저장해도 출발·도착 공항·예정 시각 자동 조회(v299FlightEnrich →
      워커 ?flight= v168FlightFetch → v168FlightRender → v299OnFlightData 로 항공권 from/to/time 저장 → v185 동시간대 혼잡도) ③ 아래 [출발 모드]/[귀국 모드]
      (v185SetMode(kind, fromClick))만 눌러도 위 모드(v179SetReturnMode) 동기화 + 즉시 v185Paint ④ 🔍 다른 공항 · 시간 직접 조회(#apxDirectBox · apxDirectTitle)를
      인천공항 실시간 대기 아래(맨 바닥)로 이동
   ⑦ 공항 서비스 — 트립닷컴(Trip.com) · KKday · Airalo(eSIM) 추가 + 클룩·마이리얼트립·트립닷컴·KKday·Airalo 둥근 앱 아이콘 SVG(V219_APP_ICON · v219appsvg)
   ⑧ 🛍️ AI 쇼핑 결과 아래 📷 사진 모양으로 똑같은 제품 찾기 (구글 렌즈) — v217LensBtn(data-v217-act="lens") → v299LensFind →
      AndroidNative.openLensImage → MainActivity openLensImage(com.google.ar.lens / com.google.android.googlequicksearchbox / ACTION_SEND image/jpeg) · 웹 폴백
   ⑨ 🪪 항공권 OCR 보강(qrBox · seat · pnr · gate · terminal · time) + #v171Viewer 항공권 페이지 분리(위 QR 크롭+좌석 SEAT / 아래 핵심 정보 · 원본 사진 토글)
   ⑩ 🌤️ 부채꼴 #v210HubMore 에서 #hubChatBtn 제거 → TRAVEL VOICE 푸터(💎 Pro 마크 옆) ✉️ 문의 이메일 알약 버튼(앱에서도 보인다)
  + 버전 299 / 1.0.153 · v299 공지 7개 국어 맨 위 · esprima · assets SHA-256

  python3 tests/v299_airport_lens_ticket_and_polish.py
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
raw_html = open(path, encoding='utf-8').read()
html = raw_html
try:
    import v290_testlib as _v290tl
    html = _v290tl.inline_modules(html)
except Exception:
    pass

ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
GRADLE_TXT = open(os.path.join(ROOT, 'android', 'app', 'build.gradle.kts'), encoding='utf-8').read()
KT = open(os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice', 'MainActivity.kt'), encoding='utf-8').read()
MF = open(os.path.join(ROOT, 'android', 'app', 'src', 'main', 'AndroidManifest.xml'), encoding='utf-8').read()
LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uac00-\ud7af]')
MODULES = ['v160-i18n.js', 'jb215-i18n.js', 'notices.js', 'jb215-data.js', 'help.js', 'tips.js',
           'v234-drawer.js', 'v281-hub.js', 'v238-v279.js']
fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-112s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-112s %s' % (name, detail))


def cut(a, b, src=None, start=0):
    src = html if src is None else src
    i = src.find(a, start)
    if i < 0:
        return ''
    j = src.find(b, i + len(a))
    return src[i:j] if j >= 0 else src[i:]


def cut_inc(a, b, src=None, start=0):
    """a 부터 b 끝까지 포함해서 잘라 낸다"""
    src = html if src is None else src
    i = src.find(a, start)
    if i < 0:
        return ''
    j = src.find(b, i + len(a))
    return src[i:j + len(b)] if j >= 0 else src[i:]


def brace_src(src, at):
    i = src.find(at)
    if i < 0:
        return ''
    j = src.find('{', i)
    if j < 0:
        return ''
    depth = 0
    k = j
    while k < len(src):
        c = src[k]
        if c == '{':
            depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0:
                return src[i:k + 1]
        k += 1
    return src[i:]


def func_src(src, name, kind='function '):
    i = src.find(kind + name + '(')
    return brace_src(src, kind + name + '(') if i >= 0 else ''


def mod(name):
    fp = os.path.join(ROOT, 'modules', name)
    return open(fp, encoding='utf-8').read() if os.path.exists(fp) else ''


def sha(fp):
    return hashlib.sha256(open(fp, 'rb').read()).hexdigest()


def all7(block_txt, key):
    """V160_T / V215_I18N / V185_I18N 등에서 key:{...} 한 줄에 7개 국어가 다 있는지"""
    m = re.search(r'\b' + re.escape(key) + r":\{([^\n]*?)\}", block_txt)
    if not m:
        return False, ''
    row = m.group(1)
    ok = all((lg + ':') in row for lg in LANGS)
    return ok, row[:80]


# ======================================================================
print('[① 버전 299 / 1.0.153 · v299 공지 7개 국어 · esprima · assets SHA-256]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 353 · versionName 1.0.153',
      vc is not None and int(vc.group(1)) == 353 and vn is not None and vn.group(1) == '1.0.153',
      (vc.group(1) if vc else '') + '/' + (vn.group(1) if vn else ''))
check('1.0.153 정확히 9군데(푸터 2 + appVersion 7) · 1.0.98 잔존 0 · 폴백/상수 300',
      html.count('1.0.153') == 9 and html.count('1.0.98') == 0
      and "ver = '1.0.' + '153'" in html
      and "var V265_VERSION = '1.0.' + '153', V265_VERSION_CODE = 353;" in html
      and "June bee Version 1.0.153" in html, str(html.count('1.0.153')))
cards = re.findall(r'✨ June bee v299 [^<]*</b><span class="ntx">([^<]*)</span>', html)
ko_need = ['여백', '미니', '받기', '음성 SOS', '접힘', '공항', '트립닷컴', 'KKday', 'Airalo', '구글 렌즈', 'SEAT', 'TRAVEL VOICE']
missing = [k for k in ko_need if not cards or k not in cards[0]]
check('v299 공지 7개 국어 · 비한국어 한글 0건 · 한국어에 핵심어 모두',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)] and not missing,
      str(len(cards)) + ' missing=' + str(missing[:4]))
check('v299 카드가 각 언어 noticeBody 맨 위 (그 아래 v298·v297·v296 유지)',
      all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v353 " % lg) in html for lg in LANGS[1:])
      and "noticeBody:{ko:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v353 업데이트" in html
      and html.find('✨ June bee v311 ') < html.find('✨ June bee v298 ') < html.find('✨ June bee v297 ') < html.find('✨ June bee v296 '))
blocks = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js, err_js = True, ''
for b in blocks:
    if not b.strip():
        continue
    try:
        esprima.parseScript(b)
    except Exception as exc:  # noqa: BLE001
        ok_js = False
        err_js = str(exc)[:140]
        break
mods_ok = True
for mf in MODULES:
    try:
        esprima.parseScript(mod(mf))
    except Exception as exc:  # noqa: BLE001
        mods_ok = False
        err_js = mf + ': ' + str(exc)[:100]
check('esprima — index.html 인라인 스크립트 + modules/*.js 9개 문법 통과', ok_js and mods_ok, err_js)
same = (sha(os.path.join(ROOT, 'index.html')) == sha(os.path.join(ASSETS, 'index.html')))
for mf in MODULES:
    same = same and os.path.exists(os.path.join(ASSETS, 'modules', mf)) and sha(os.path.join(ROOT, 'modules', mf)) == sha(os.path.join(ASSETS, 'modules', mf))
check('index.html · modules/*.js 9개 root == android assets SHA-256 일치', same, sha(os.path.join(ROOT, 'index.html'))[:12])
check('index.html 4.3MB 이하', os.path.getsize(DEFAULT) <= 4300000, str(os.path.getsize(DEFAULT)))

# ======================================================================
print('\n[② ① 하단 여백 균일화 — --jb-sab · html.jb-native-insets · --jb-barh · MainActivity 인셋]')
# ======================================================================
check('CSS — :root{--jb-sab:env(safe-area-inset-bottom, 0px);--jb-barh:60px} · html.jb-native-insets{--jb-sab:0px}',
      ':root{--jb-sab:env(safe-area-inset-bottom, 0px);--jb-barh:60px}' in raw_html
      and 'html.jb-native-insets{--jb-sab:0px}' in raw_html)
check('CSS — #bottomToolsBar.btools padding/min-height · body .pad 60px+var(--jb-sab) · body.v274barhidden .pad · #v210AiFooter · #v274BarShowBtn 모두 var(--jb-sab)',
      '#bottomToolsBar.btools{padding:2px 8px calc(2px + var(--jb-sab)) !important;min-height:calc(58px + var(--jb-sab)) !important}' in raw_html
      and 'body .pad{height:calc(var(--jb-barh) + var(--jb-sab))}' in raw_html
      and 'body.v274barhidden .pad{height:calc(10px + var(--jb-sab))}' in raw_html
      and '#v210AiFooter{padding-bottom:max(10px, var(--jb-sab))}' in raw_html
      and 'body #v274BarShowBtn{padding-bottom:var(--jb-sab)}' in raw_html)
check('기존 v273/v274 규칙은 그대로 유지 (덮어쓰기만 v299 블록에서)',
      '.btools{padding:1px 8px calc(1px + env(safe-area-inset-bottom));gap:4px;min-height:calc(30px + env(safe-area-inset-bottom));justify-content:flex-start}' in raw_html
      and '.btools{padding:2px 8px calc(2px + env(safe-area-inset-bottom));gap:0;min-height:calc(58px + env(safe-area-inset-bottom));' in raw_html
      and '.pad{height:calc(34px + env(safe-area-inset-bottom))}' in raw_html)
check('MainActivity.kt — pushNativeInsetCss · html.jb-native-insets · --jb-nav-b(dp) · applyEdgeToEdgeInsets 에서 호출 · onPageFinished 에서 pushInsetCssFromHost',
      'private fun pushNativeInsetCss(' in KT and "r.classList.add('jb-native-insets')" in KT
      and "'--jb-nav-b'" in KT and 'pushNativeInsetCss(left, top, right, bottom)' in KT
      and 'pushInsetCssFromHost()' in KT and 'private fun pushInsetCssFromHost()' in KT)

# ======================================================================
print('\n[③ ② 📷 버튼 미니 퀵메뉴 아이콘 배지 + 꾹 누르기]')
# ======================================================================
check('마크업 — #v269CamBtn 안 .v269mini (🖼️ · ✏️ · 🎙️)',
      '<span class="v269qico v273i-cam" aria-hidden="true">📷</span><span class="v269mini" aria-hidden="true"><i>🖼️</i><i>✏️</i><i>🎙️</i></span></button>' in raw_html
      and raw_html.count('class="v269mini"') == 1)
check('CSS — .v269mini i 살짝 삐꼼(음수 right/left) · 17px 원 · 펼침 상태에서 숨김',
      '.v269mini{position:absolute;inset:0;pointer-events:none;z-index:2}' in raw_html
      and '.v269mini i:nth-child(1){right:-3px;top:-1px}' in raw_html
      and '.v269mini i:nth-child(3){left:-4px;bottom:-1px}' in raw_html
      and '#v269CamBtn[aria-expanded="true"] .v269mini{opacity:0}' in raw_html)
cam_wire = cut("(function v269CamWire(){", "})();", raw_html)
check('v269CamWire — 꾹 누르기 420ms → v269LpOpen + haptic · 손을 뗀 click 은 v269LpFired 로 삼킴',
      'v269LpTimer = setTimeout(' in cam_wire and '}, 420);' in cam_wire
      and 'v269LpOpen()' in cam_wire and 'window.v234Haptic' in cam_wire
      and 'if(v269LpFired){ v269LpFired = false; return; }' in cam_wire)

# ======================================================================
print('\n[④ ③ 「1. 무료 키 받기」 [확인] → [받기] 7개 국어]')
# ======================================================================
check('index.html — #ai238GetKeyBtn 받기 · module V238_I18N ai286Get 7개 국어 (받기/Get/取得/获取/รับ/Nhận/Obtener) · setText(ai238GetKeyBtn, tr(\'ai286Get\'))',
      'id="ai238GetKeyBtn" class="v283firstOk">받기</button>' in raw_html
      and "ai286Get:{ko:'받기', en:'Get', ja:'取得', zh:'获取', th:'รับ', vi:'Nhận', es:'Obtener'}," in html
      and "setText('ai238GetKeyBtn', tr('ai286Get'));" in html)
ok7, row7 = all7(html, 'ai286Get')
check('ai286Get 7개 국어 모두', ok7, row7)

# ======================================================================
print('\n[⑤ ④ 🆘 음성 SOS 감지 기본 ON]')
# ======================================================================
check('v221VoiceOn — localStorage 값이 \'0\' 이 아니면 ON · 체크박스 checked · 안내 「기본 켜짐」 · i18n v221VoiceHint 7개 국어',
      "function v221VoiceOn(){ return v221LsGet(V221_LS_VOICE_ON) !== '0'; }" in raw_html
      and '<input type="checkbox" id="v221VoiceSosOn" checked>' in raw_html
      and '기본 켜짐' in raw_html
      and "v221VoiceHint:{ko:'자동 대화 모드·핸즈프리 모드에서 암호를 말하면 SOS를 보내요 · 기본 켜짐 · 끄려면 체크를 해제하세요'" in html)
ok7, row7 = all7(html, 'v221VoiceHint')
check('v221VoiceHint 7개 국어 · non-ko 에서 既定 꺼짐/off by default 문구 제거', ok7 and 'off by default' not in row7 and '既定オフ' not in row7, row7)
Q_VOICE = r'''
var __store = {};
var localStorage = { getItem:function(k){ return (k in __store) ? __store[k] : null; } };
var V221_LS_VOICE_ON = 'jb221_voice_sos_on';
''' + "function v221LsGet(k){ try{ return localStorage.getItem(k); }catch(e){ return null; } }\n" + func_src(raw_html, 'v221VoiceOn') + "\n" + r'''
var out = {};
out.def = v221VoiceOn();
__store['jb221_voice_sos_on'] = '0'; out.off = v221VoiceOn();
__store['jb221_voice_sos_on'] = '1'; out.on = v221VoiceOn();
JSON.stringify(out);
'''
try:
    qv = json.loads(quickjs.Context().eval(Q_VOICE))
except Exception as exc:  # noqa: BLE001
    qv = {}
    print('  quickjs(v221VoiceOn) 오류:', str(exc)[:300])
check('quickjs: 값 없음(기본) → ON(true) · \'0\' → OFF(false) · \'1\' → ON(true)', qv.get('def') is True and qv.get('off') is False and qv.get('on') is True, str(qv))

# ======================================================================
print('\n[⑥ ⑤ 숙소 「직접 입력 / 수정」 위 칸 기본 접힘]')
# ======================================================================
v238mod = mod('v238-v279.js')
oh = brace_src(v238mod, 'function openHotel(')
check('module v238-v279 openHotel — jb176.foldSet(\'hotel\', false) (기본 접힘) · true 없음',
      "foldSet('hotel', false)" in oh and "foldSet('hotel', true)" not in oh)
check('#stayModal — #v176HotelForm hidden · #v176HotelFold aria-expanded=false · v176StayPaint 도 false 유지',
      '<div id="v176HotelForm" class="v176foldbody" hidden>' in raw_html
      and 'id="v176HotelFold" aria-expanded="false"' in raw_html
      and "v176FoldSet('hotel', false)" in func_src(raw_html, 'v176StayPaint'))

# ======================================================================
print('\n[⑦ ⑥ 공항 혼잡도(#airportModal) 4가지 개선]')
# ======================================================================
check('① 💾 편명 저장 가운데 정렬 — .apRetSaveRow justify-content:center · #apRetSaveBtn margin:0 auto (v210 오른쪽 50% 규칙 유지)',
      '.apRetSaveRow{justify-content:center}' in raw_html
      and '.apRetSaveRow > #apRetSaveBtn{width:60%;min-width:50%;max-width:280px;margin:0 auto}' in raw_html
      and '.apRetSaveRow{display:flex;justify-content:flex-end;margin-top:8px}' in raw_html)
apxwrap = cut('<div id="apxWrap" hidden>', '<!-- ==== /v185 🛫 동시간대 도착·출발 혼잡도 ==== -->', raw_html)
airport_scroll = cut('<div id="airportScroll">', '<div id="airportBar">', raw_html)
direct = cut('<div id="apxDirectBox">', '<!-- ==== /v299 🔍 다른 공항 · 시간 직접 조회 ==== -->', raw_html)
check('④ 직접 조회 블록 — #apxWrap 안에 #apxDirectRow/#apxOne 없음 · #apxDirectBox 안에 #apxDirectTitle + #apxDirectRow(#apxCode/#apxTime/#apxGo) + #apxOne',
      'id="apxDirectRow"' not in apxwrap and 'id="apxOne"' not in apxwrap
      and 'id="apxDirectTitle"' in direct and 'id="apxDirectRow"' in direct
      and 'id="apxCode"' in direct and 'id="apxTime"' in direct and 'id="apxGo"' in direct and 'id="apxOne"' in direct
      and direct.find('id="apxDirectTitle"') < direct.find('id="apxDirectRow"')
      and '🔍 다른 공항 · 시간 직접 조회</b>' in direct)
check('④ 위치 — 인천공항 실시간 대기(#apIcnLive) · 공항 목록 · #v219AirSvc 아래(맨 바닥) · #airportScroll 의 마지막 블록',
      airport_scroll.find('id="apIcnLive"') < airport_scroll.find('id="v219AirSvc"') < airport_scroll.find('id="apxDirectBox"')
      and airport_scroll.rstrip().endswith('<!-- ==== /v299 🔍 다른 공항 · 시간 직접 조회 ==== -->\n  </div>')
      or (airport_scroll.find('id="apxDirectBox"') > airport_scroll.find('id="v219AirSvc"')
          and airport_scroll[airport_scroll.find('id="apxDirectBox"'):].count('<div') >= 3
          and airport_scroll.find('id="apxDirectBox"') > airport_scroll.find('id="v202ApLists"')))
i185 = raw_html.find('var V185_I18N = {')
v185i = raw_html[i185:raw_html.find('};', i185)]
ok7, row7 = all7(v185i, 'apxDirectTitle')
check('④ 제목 7개 국어 apxDirectTitle (ko 🔍 다른 공항 · 시간 직접 조회) · v185Paint 가 #apxDirectTitle 채움',
      ok7 and "apxDirectTitle:{ ko:'🔍 다른 공항 · 시간 직접 조회'" in v185i
      and "var gob = v185El('apxGo'), cin = v185El('apxCode'), dtt = v185El('apxDirectTitle');" in func_src(raw_html, 'v185Paint')
      and "if(dtt) dtt.textContent = v185T('apxDirectTitle');" in func_src(raw_html, 'v185Paint'), row7)
check('③ v185SetMode(kind, fromClick) — fromClick 이면 v179SetReturnMode(arrOn, true) + v179AirportSync(false) + v185Paint() · wire 가 true 전달 · v185Paint 가 위 모드(출발/리턴)로 버튼 동기화',
      'function v185SetMode(kind, fromClick){' in raw_html
      and "if(typeof v179SetReturnMode === 'function') v179SetReturnMode(arrOn, true);" in func_src(raw_html, 'v185SetMode')
      and "if(typeof v185Paint === 'function') v185Paint();" in func_src(raw_html, 'v185SetMode')
      and "on('apxModeDep', 'click', function(){ v185SetMode('departure', true); });" in raw_html
      and "on('apxModeArr', 'click', function(){ v185SetMode('arrival', true); });" in raw_html
      and "v185SetMode(v185ret ? 'arrival' : 'departure');" in func_src(raw_html, 'v185Paint'))
check('② 자동 조회 — v179ReturnSaveForm 편명 저장 뒤 v299FlightEnrich(flight) · v168FlightRender → v299OnFlightData · v185Specs 가 항공권 time 우선 · v179AirportSync apLast.time',
      "if(flight && (!from || !to) && typeof v299FlightEnrich === 'function') v299FlightEnrich(flight);" in func_src(raw_html, 'v179ReturnSaveForm')
      and "if(typeof v299OnFlightData === 'function') v299OnFlightData(data, n);" in func_src(raw_html, 'v168FlightRender')
      and "var dep = v185Time(t.time || '') || v185Time(t.date) || (apLast && apLast.time ? v185Time(apLast.time) : '');" in func_src(raw_html, 'v185Specs')
      and "time:String(act.time || '')" in func_src(raw_html, 'v179AirportSync')
      and 'function v299FlightEnrich(flight){' in raw_html and 'function v299OnFlightData(data, n){' in raw_html
      and 'function v299Hm(v, tz){' in raw_html and 'function v299ApLine(part){' in raw_html)
A299 = cut('/* ==== v299 🛫 편명만 저장해도 공항·예정 시각 자동 채움', '/* ==== /v299 🛫 편명 자동 채움 ==== */', raw_html)
Q_FL = r'''
var __meta = { returnTicket:{ flight:'KE651', date:'2027-03-01', from:'', to:'' }, returnMode:true };
var __calls = [], __fetched = '';
function v168FlightFetch(n){ __fetched = n; return true; }
function v166FlightNorm(v){ return String(v == null ? '' : v).toUpperCase().replace(/[^A-Z0-9]/g, ''); }
function v179MetaGet(){ return __meta; }
function v179MetaSave(m){ __meta = m; }
function v179MirrorFlights(){ __calls.push('mirror'); return true; }
function v179SyncReturnForm(){ __calls.push('syncform'); return true; }
function v179AirportSync(u){ __calls.push('apsync'); return true; }
function v173bTicketPaint(){ __calls.push('ticketpaint'); return true; }
function v179AirportPaintExtra(){ __calls.push('extra'); return true; }
function v185PaintSoon(){ __calls.push('v185'); return true; }
function v179IsReturnMode(){ return true; }
var window = {};
''' + A299 + r'''
var out = {};
out.hasIntl = (typeof Intl !== 'undefined' && Intl.DateTimeFormat) ? true : false;
if(out.hasIntl){ out.hm1 = v299Hm('2027-03-01T00:30:00+09:00', 'Asia/Seoul'); }
out.hm2 = v299Hm('', 'Asia/Seoul');
out.line1 = v299ApLine({ iata:'ICN', friendlyName:'Incheon' });
out.line2 = v299ApLine({ iata:'bkk' });
out.line3 = v299ApLine({});
out.enr = v299FlightEnrich('KE651');
out.norm = __fetched;
__calls.length = 0;
out.on = v299OnFlightData({ iata:'KE651', origin:{ iata:'ICN', friendlyName:'Incheon', TZ:'Asia/Seoul' }, destination:{ iata:'BKK', friendlyName:'Bangkok' },
  gateDepartureTimes:{ scheduled:'2027-03-01T00:30:00+09:00' } }, 'KE651');
out.ref = __meta.returnTicket;
out.calls = __calls.slice();
/* 다른 편명이면 무시 */
out.other = v299OnFlightData({ iata:'OZ102', origin:{ iata:'ICN' }, destination:{ iata:'BKK' }, gateDepartureTimes:{} }, 'OZ102');
JSON.stringify(out);
'''
try:
    qf = json.loads(quickjs.Context().eval(Q_FL))
except Exception as exc:  # noqa: BLE001
    qf = {}
    print('  quickjs(v299OnFlightData) 오류:', str(exc)[:300])
rt = qf.get('ref') or {}
ok_time = (not qf.get('hasIntl')) or (qf.get('hm1') == '00:30' and rt.get('time') == '00:30')
check('quickjs: v299FlightEnrich→v168FlightFetch(KE651)→v299OnFlightData — 리턴 항공권에 from(ICN Incheon)·to(BKK Bangkok)·time 저장 · mirror/apsync/v185 호출 · 다른 편명은 무시(false)',
      qf.get('enr') is True and qf.get('norm') == 'KE651' and qf.get('hm2') == ''
      and qf.get('line1') == 'ICN Incheon' and qf.get('line2') == 'BKK' and qf.get('line3') == ''
      and qf.get('on') is True and rt.get('from') == 'ICN Incheon' and rt.get('to') == 'BKK Bangkok' and ok_time
      and 'mirror' in qf.get('calls', []) and 'v185' in qf.get('calls', []) and qf.get('other') is False,
      str({k: rt.get(k) for k in ['from', 'to', 'time']}) + ' hm=' + str(qf.get('hm1')))

# ======================================================================
print('\n[⑧ ⑦ 공항 서비스 — 트립닷컴 · KKday · Airalo + 둥근 앱 아이콘 SVG]')
# ======================================================================
check('V219_SERVICES — tripcom(https://www.trip.com/) · kkday(https://www.kkday.com/ko/) 추가 · klook/myrealtrip/airalo 에 app 표시',
      "tripcom:{ grp:'tour', ico:'🌐', k:'v219Tripcom', u:'https://www.trip.com/', app:'tripcom' }" in raw_html
      and "kkday:{ grp:'tour', ico:'🎟️', k:'v219Kkday', u:'https://www.kkday.com/ko/', app:'kkday' }" in raw_html
      and "klook:{ grp:'tour', ico:'🎫', k:'v219Klook', u:'https://www.klook.com/ko/', app:'klook' }" in raw_html
      and "myrealtrip:{ grp:'tour', ico:'🎫', k:'v219Myrealtrip', u:'https://www.myrealtrip.com/', app:'myrealtrip' }" in raw_html
      and "airalo:{ grp:'esim', ico:'📶', k:'v219Airalo', u:'https://www.airalo.com/ko', app:'airalo' }" in raw_html)
check('공항 서비스 카드(air) 그룹 — klook · myrealtrip · tripcom · kkday · airalo 5개',
      "{ headKey:'v219TourHead', ids:['klook', 'myrealtrip', 'tripcom', 'kkday', 'airalo'] } ] }" in raw_html)
check('V219_APP_ICON — 5개 서비스 둥근 앱 아이콘 인라인 SVG(v219appsvg · rect rx=7) · v219SvcCardHtml 이 appSvg 를 v219appic 로 그림',
      "var V219_APP_ICON = {" in raw_html
      and all(("  %s: '<svg class=\"v219appsvg\" viewBox=\"0 0 24 24\" aria-hidden=\"true\"><rect width=\"24\" height=\"24\" rx=\"7\" fill=\"" % sid) in raw_html
              for sid in ['klook', 'myrealtrip', 'tripcom', 'kkday', 'airalo'])
      and "var appSvg = V219_APP_ICON[String(s.app || '')] || '';" in raw_html
      and '<span class="v219svcico v219appic" aria-hidden="true">' in raw_html
      and '.v219appsvg{display:block;width:20px;height:20px;border-radius:7px;overflow:hidden;flex:0 0 auto}' in raw_html)
ok1, r1 = all7(html, 'v219Tripcom')
ok2, r2 = all7(html, 'v219Kkday')
check('jb215-i18n — v219Tripcom(트립닷컴(Trip.com)) · v219Kkday 7개 국어', ok1 and ok2 and "v219Tripcom:{ko:'트립닷컴(Trip.com)'" in html, r1)

# ======================================================================
print('\n[⑨ ⑧ 🛍️ AI 쇼핑 — 📷 사진 모양으로 똑같은 제품 찾기 (구글 렌즈)]')
# ======================================================================
ok1, r1 = all7(html, 'liveLensBtn')
ok2, r2 = all7(html, 'liveLensNoImg')
ok3, r3 = all7(html, 'liveLensWeb')
ok4, r4 = all7(html, 'liveLensFail')
check('i18n liveLensBtn (ko 📷 사진 모양으로 똑같은 제품 찾기 (구글 렌즈)) · liveLensNoImg · liveLensWeb · liveLensFail 7개 국어',
      ok1 and ok2 and ok3 and ok4 and "liveLensBtn:{ko:'📷 사진 모양으로 똑같은 제품 찾기 (구글 렌즈)'" in html, r1)
check('v217LiveCardHtml — 🛍️ shop 모드 결과 카드 아래 #v217LensBtn (data-v217-act="lens") 버튼',
      '''      if(mode === 'shop'){
        h += '<button type="button" class="v217lens" id="v217LensBtn" data-v217-act="lens" aria-label="' + v215Esc(v215T('liveLensBtn')) + '"><span aria-hidden="true">📷</span><span>' + v215Esc(v215T('liveLensBtn')) + '</span></button>';
      }''' in func_src(raw_html, 'v217LiveCardHtml')
      and "if(act === 'lens'){ try{ v299LensFind(); }catch(eL){ } return; }" in func_src(raw_html, 'v217LiveCardClick')
      and '#v217LiveCard .v217lens{' in raw_html)
check('이미지 기억 — captureAiLiveFrame → window.__jb299LastImg · askAi 사진 · handlePhotoFile(photoBase) · 알레르기 사진도 v299RememberImage',
      "window.__jb299LastImg = v299Shot;" in func_src(raw_html, 'captureAiLiveFrame')
      and "v299RememberImage(r.dataUrl);" in raw_html
      and "if(typeof v299RememberImage === 'function' && r && r.dataUrl) v299RememberImage(r.dataUrl);" in raw_html
      and 'function v299LensImage(){' in raw_html and 'function v299RememberImage(dataUrl){' in raw_html)
check('앱 브리지 — index.html Native.openLensImage(B.openLensImage) · MainActivity openLensImage: com.google.ar.lens(Intent action/setPackage) · com.google.android.googlequicksearchbox · ACTION_SEND image/jpeg · FileProvider(cam/lens_shot.jpg)',
      "Native.openLensImage = function(dataUrl){ try{ return String(B.openLensImage(String(dataUrl || '')) || ''); }catch(e){ return 'err'; } };" in raw_html
      and 'fun openLensImage(dataUrl: String?): String' in KT
      and 'Intent("com.google.ar.lens")' in KT and 'com.google.android.googlequicksearchbox' in KT
      and 'Intent.ACTION_SEND' in KT and 'type = "image/jpeg"' in KT
      and 'lens_shot.jpg' in KT and 'FileProvider.getUriForFile' in KT
      and 'return "lens"' in KT and 'return "google"' in KT and 'return "send"' in KT)
check('AndroidManifest queries — com.google.ar.lens · com.google.android.googlequicksearchbox 패키지 가시성',
      '<package android:name="com.google.ar.lens" />' in MF and '<package android:name="com.google.android.googlequicksearchbox" />' in MF)
LENS_JS = cut_inc('  /* ==== v299 📷 사진 모양으로 똑같은 제품 찾기 (구글 렌즈)', 'window.v299RememberImage = v299RememberImage; } }catch(eW299l){}', raw_html)
Q_LENS = r'''
var __toasts = [], __opened = [], __lensArgs = [];
var AND = null;
var window = { __jb299LastImg: 'data:image/jpeg;base64,SHOPPIC' };
function v215T(k){ return ({ liveLensBtn:'LENS', liveLensNoImg:'NOIMG', liveLensWeb:'WEB', liveLensFail:'FAIL' })[k] || k; }
function v215Toast(m){ __toasts.push(String(m)); }
''' + LENS_JS + r'''
var out = {};
/* 1) 앱 + 렌즈 앱 있음 */
AND = { openLensImage:function(u){ __lensArgs.push(u); return 'lens'; } };
out.r1 = v299LensFind();
out.arg1 = __lensArgs[0];
/* 2) 앱 + 실패 */
AND = { openLensImage:function(u){ return 'failed'; } };
__toasts.length = 0; out.r2 = v299LensFind(); out.t2 = __toasts.slice();
/* 3) 웹 — 브리지 없음 → images.google.com 안내 */
AND = null;
__opened.length = 0; __toasts.length = 0;
window.open = function(u){ __opened.push(u); return {}; };
out.r3 = v299LensFind(); out.web = __opened.slice(); out.t3 = __toasts.slice();
/* 4) 사진 없음 */
window.__jb299LastImg = '';
out.img4 = v299LensImage();
out.r4 = v299LensFind();
JSON.stringify(out);
'''
try:
    ql = json.loads(quickjs.Context().eval(Q_LENS))
except Exception as exc:  # noqa: BLE001
    ql = {}
    print('  quickjs(v299LensFind) 오류:', str(exc)[:300])
check('quickjs: 앱 → AND.openLensImage(dataUrl) 호출 후 true · 실패 → liveLensFail 토스트 · 웹 → images.google.com 열고 liveLensWeb 안내 · 사진 없으면 false + liveLensNoImg',
      ql.get('r1') is True and str(ql.get('arg1', '')).startswith('data:image/jpeg;base64,SHOPPIC')
      and ql.get('r2') is False and 'FAIL' in (ql.get('t2') or [])
      and ql.get('r3') is True and (ql.get('web') or []) == ['https://images.google.com/'] and 'WEB' in (ql.get('t3') or [])
      and ql.get('img4') == '' and ql.get('r4') is False, str(ql.get('web')) + ' ' + str(ql.get('t2')))

# ======================================================================
print('\n[⑩ ⑨ 항공권 OCR 보강 + 🪪 #v171Viewer 항공권 페이지 분리]')
# ======================================================================
ext = func_src(raw_html, 'v173bExtractTicket')
check('OCR 프롬프트 — seat · pnr · gate · terminal · time · qrBox(0~100%) 추가 (기존 flight number like TG657 유지)',
      'flight number like TG657' in ext and '"seat":"seat number' in ext and '"pnr":"booking reference' in ext
      and '"gate":"gate number or empty"' in ext and '"terminal":"terminal name or number or empty"' in ext
      and '"time":"departure time as HH:MM' in ext and '"qrBox":[x,y,w,h]' in ext)
check('OCR 파싱 — time(v173bHm) · seat · pnr · gate · terminal · qrBox [0..100 clamp] · v173bTicketGet/v179TicketNorm 이 time·seat·pnr·gate·terminal·qrBox·qrImg 보관',
      'time:v173bHm(o.time || o.departureTime || o.dep || \'\')' in ext
      and 'seat:String(o.seat || o.seatNo || o.seatNumber || \'\').trim().toUpperCase()' in ext
      and 'pnr:String(o.pnr || o.bookingRef || o.bookingReference || o.reference || \'\').trim().toUpperCase()' in ext
      and 'gate:String(o.gate || o.gateNo || \'\').trim().toUpperCase()' in ext
      and 'terminal:String(o.terminal || \'\').trim()' in ext and 'qrBox:qrBox' in ext
      and 'function v173bHm(v){' in raw_html and 'function v299CropTicketQr(dataUrl, box, cb){' in raw_html
      and 'time:String(t.time || \'\'), seat:String(t.seat || \'\'), pnr:String(t.pnr || \'\')' in raw_html
      and raw_html.count("qrBox:(t.qrBox || null), qrImg:String(t.qrImg || '')") >= 2)
check('QR 크롭 저장 — v173bTicketFromFile · v179FinishReturn 이 v299CropTicketQr 로 qrImg 저장 · v179FinishReturn 이 time/seat/pnr/gate/terminal/qrBox 저장',
      "if(info.qrBox && typeof v299CropTicketQr === 'function'){" in func_src(raw_html, 'v173bTicketFromFile')
      and "v173bTicketSave({ qrImg: qrImg });" in func_src(raw_html, 'v173bTicketFromFile')
      and "if(info.time) v299o.time = String(info.time);" in func_src(raw_html, 'v179FinishReturn')
      and "if(info.seat) v299o.seat = String(info.seat);" in func_src(raw_html, 'v179FinishReturn')
      and "if(info.pnr) v299o.pnr = String(info.pnr);" in func_src(raw_html, 'v179FinishReturn')
      and "v179ReturnSave({ qrImg: qrImg });" in func_src(raw_html, 'v179FinishReturn')
      and "cx.drawImage(im, x, y, w, h, (out - dw) / 2, (out - dh) / 2, dw, dh);" in func_src(raw_html, 'v299CropTicketQr'))
slide2 = cut('<div class="v171vslide v299tslide" id="v171Slide2"', '</div>\n    <div class="v171vslide" id="v171Slide3"', raw_html)
check('#v171Slide2 항공권 페이지 분리 — 위 #v171TicketQrBox(#v171TicketQrImg) + #v171TicketSeatBox(#v171TicketSeat · SEAT) / 아래 #v171TicketCore(편명·경로·시간·PNR·게이트) / #v171TicketOrigToggle + #v171TicketOrigWrap(#v171SlideTicketImg) / #v171SlideTicketInfo 유지',
      all(('id="%s"' % x) in slide2 for x in ['v171SlideTicketLabel', 'v171TicketBoard', 'v171TicketQrBox', 'v171TicketQrImg', 'v171TicketSeatBox',
                                                'v171TicketSeat', 'v171TicketCore', 'v171TicketFlight', 'v171TicketRoute', 'v171TicketTime',
                                                'v171TicketPnr', 'v171TicketGateTerm', 'v171TicketOrigToggle', 'v171TicketOrigWrap',
                                                'v171SlideTicketImg', 'v171SlideTicketNone', 'v171SlideTicketInfo'])
      and '>SEAT<' in slide2 and '🖼️ 원본 티켓 사진 보기 ▾' in slide2
      and slide2.find('id="v171TicketQrBox"') < slide2.find('id="v171TicketCore"') < slide2.find('id="v171TicketOrigToggle"')
      and slide2.find('id="v171TicketOrigWrap"') < slide2.find('id="v171SlideTicketImg"')
      and 'id="v171TicketOrigWrap" hidden' in slide2
      and 'aria-expanded="false" aria-controls="v171TicketOrigWrap"' in slide2)
check('뷰어 배선 — v171ViewerOpen 토글 초기화 · v171ViewerPaint → v299TicketBoardPaint · on(\'v171TicketOrigToggle\') → v299TicketOrigToggle · CSS .v299ticket/.v299tQr/.v299tSeat',
      "v299TicketOrigOn = false;" in func_src(raw_html, 'v171ViewerOpen')
      and "if(typeof v299TicketBoardPaint === 'function') v299TicketBoardPaint(ret);" in func_src(raw_html, 'v171ViewerPaint')
      and "on('v171TicketOrigToggle', 'click', function(){ try{ return v299TicketOrigToggle(); }catch(e){ return false; } });" in raw_html
      and '.v299ticket{' in raw_html and '.v299tQr{' in raw_html and '.v299tSeat{' in raw_html
      and 'function v299TicketBoardPaint(ret){' in raw_html and 'function v299TicketOrigToggle(){' in raw_html)
ok1, r1 = all7(html, 'v299OrgShow')
ok2, r2 = all7(html, 'v299OrgHide')
check('i18n v299OrgShow/v299OrgHide 7개 국어 (원본 티켓 사진 보기/숨기기 토글)',
      ok1 and ok2 and "v299OrgShow:{ko:'🖼️ 원본 티켓 사진 보기 ▾'" in html, r1)
BOARD_JS = cut_inc('  /* ==== v299 🪪 항공권 페이지 분리 — 위: QR·바코드 크롭', 'window.v299TicketOrigToggle = v299TicketOrigToggle; } }catch(eW299t){}', raw_html)
Q_BOARD = r'''
var __els = {};
function mk(id){ return { id:id, hidden:false, textContent:'', src:'', _a:{}, setAttribute:function(k,v){ this._a[k]=v; }, removeAttribute:function(k){ this['r_'+k]=true; } }; }
function v171El(id){ if(!__els[id]) __els[id]=mk(id); return __els[id]; }
function v171T(k, d){ return d; }
function v173bTicketGet(){ return { flight:'KE651', date:'2027-03-01', from:'ICN Incheon', to:'BKK Bangkok', time:'09:30', seat:'34K', pnr:'ABC123', gate:'12', terminal:'2', qrImg:'data:image/jpeg;base64,QR', qrBox:[10,10,30,30] }; }
var window = {};
''' + BOARD_JS + r'''
var out = {};
out.paint = v299TicketBoardPaint(false);
out.qr = [__els.v171TicketQrImg.src, __els.v171TicketQrImg.hidden, __els.v171TicketQrBox.hidden];
out.seat = [__els.v171TicketSeat.textContent, __els.v171TicketSeatBox.hidden];
out.core = [__els.v171TicketFlight.textContent, __els.v171TicketRoute.textContent, __els.v171TicketTime.textContent, __els.v171TicketPnr.textContent, __els.v171TicketGateTerm.textContent];
out.none = __els.v171TicketBoardNone.hidden;
out.wrap0 = __els.v171TicketOrigWrap.hidden; out.tg0 = __els.v171TicketOrigToggle.textContent;
out.t1 = v299TicketOrigToggle(); out.wrap1 = __els.v171TicketOrigWrap.hidden; out.tg1 = __els.v171TicketOrigToggle.textContent;
out.t2 = v299TicketOrigToggle(); out.wrap2 = __els.v171TicketOrigWrap.hidden;
JSON.stringify(out);
'''
try:
    qb = json.loads(quickjs.Context().eval(Q_BOARD))
except Exception as exc:  # noqa: BLE001
    qb = {}
    print('  quickjs(v299TicketBoardPaint) 오류:', str(exc)[:300])
check('quickjs: 게시판 — QR 이미지 src · 좌석 34K · 편명 KE651 · 경로 ICN Incheon → BKK Bangkok · 09:30 · PNR ABC123 · 게이트 2 · 12 · 원본 사진 기본 접힘 · 토글 보기/숨기기',
      qb.get('paint') is True and qb.get('qr') == ['data:image/jpeg;base64,QR', False, False]
      and qb.get('seat') == ['34K', False]
      and qb.get('core') == ['KE651', 'ICN Incheon → BKK Bangkok', '09:30', 'ABC123', '2 · 12']
      and qb.get('none') is True and qb.get('wrap0') is True and qb.get('wrap1') is False and qb.get('wrap2') is True
      and '보기' in qb.get('tg0', '') and '숨기기' in qb.get('tg1', ''), str(qb.get('core')) + ' seat=' + str(qb.get('seat')))

# ======================================================================
print('\n[⑪ ⑩ ✉️ 문의 이메일 — 🌤️ 부채꼴에서 TRAVEL VOICE 푸터(💎 Pro 옆)로 이동 · 앱에서도 보인다]')
# ======================================================================
fan = cut('<div id="v210HubMore">', '</div>', raw_html)
check('#v210HubMore 에서 #hubChatBtn 제거 (🌤️ 날씨 · 💵 팁만) · #v210HubBtn 제목/aria 「날씨 · 맛집 · 팁 펼치기」',
      'id="hubWeatherBtn"' in fan and 'id="hubTipBtn"' in fan and 'id="hubChatBtn"' not in fan
      and 'title="🌤️ 날씨 · 맛집 · 팁 펼치기"' in raw_html and '문의 이메일 펼치기' not in raw_html)
footer = cut('<div id="v210AiFooter">', '</div><!-- /#v210AiFooter -->', raw_html)
check('TRAVEL VOICE 푸터 .footlinks — ✉️ 문의 이메일 알약 버튼 #hubChatBtn (footlink footmail) · 💎 Pro 마크(#aiTripProBtn) 옆 · hidden 아님',
      '<button type="button" class="footlink footmail" id="hubChatBtn" title="✉️ 문의 이메일 · junseongwon544@gmail.com" aria-label="✉️ 문의 이메일 · junseongwon544@gmail.com">✉️ 문의 이메일</button>' in footer
      and footer.find('id="hubChatBtn"') < footer.find('id="aiTripProBtn"')
      and 'id="hubChatBtn" hidden' not in raw_html and 'hubChatBtn.hidden' not in raw_html)
check('앱에서도 보인다 — APK 숨김 규칙(if(AND && ...))은 aiTripProBtn/footerUpgradeBtn 만 · v176Deco · v205BottomRowPaint 목록에서 hubChatBtn 제외 · 클릭 v231ContactMail 유지 · 글씨 7개 국어(txt hubChatBtn)',
      'if(AND && aiTripProBtn){ aiTripProBtn.hidden = true; }' in raw_html
      and 'if(AND && hubChatBtn)' not in raw_html
      and "['hubChatBtn', '✉️'], ['aiSosBtn', '🆘']" not in raw_html
      and "['hubWeatherBtn', '🌤️'], ['hubTipBtn', '💵'], ['aiSosBtn', '🆘']" in raw_html
      and "if($('hubChatBtn')) jbWireEl($('hubChatBtn'), 'click', function(){ v231ContactMail(); });" in raw_html
      and "txt('hubChatBtn', 'hubChatBtn')" in raw_html
      and '.footlink.footmail{' in raw_html)
ok7, row7 = all7(html, 'v210ForkTitle')
check('v210ForkTitle 7개 국어 — 문의 이메일 빼고 날씨·맛집·팁 · hubChatBtn 7개 국어 유지', ok7 and "v210ForkTitle:{ko:'🌤️ 날씨 · 맛집 · 팁 펼치기'" in html and "hubChatBtn:{ko:'✉️ 문의 이메일'" in html, row7)

print('\n==========================================================================')
if fails:
    print('v299 FAIL %d / %d' % (len(fails), checks[0]))
    for f in fails:
        print('  -', f)
    sys.exit(1)
print('ALL PASS — %d checks' % checks[0])
