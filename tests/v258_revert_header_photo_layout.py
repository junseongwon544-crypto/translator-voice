# -*- coding: utf-8 -*-
"""v258 검사 — ↩️ v256 첫 화면 배치 되돌리기 + 사진 아이콘 크게 + ⚙️ 꾹 누르기 부채꼴 · 설정 원클릭 · 왼→오른쪽 스와이프로 AI 대화

준 요청 (2026-12-20 06:0x~06:4x KST, v256 실기기 스크린샷)
  · 「차라리 이전이 더 나아」 → v256 F(헤더 정리) · H(사진 버튼 이름표·양옆 배치 · › AI 대화 오른쪽 가운데)를 v255 모습으로 되돌린다
  · 「그냥 이전으로 두자. 크기만 좀 키워줘, 아이콘 크기를.」 → 📷·🖼️ 는 이름표 없이 아이콘만, v255 32px 보다 크게 46px
  · 「프로마크만 밖으로 빼놓고」 → 첫 화면 둘째 줄 3버튼(📥 오프라인팩 · 🗺️ 지도 · 🌙 다크)은 감추고 헤더엔 🚕 택시 · 💎 Pro · 🐝 PRO · ⚙️ 설정만
  · 「설정 아이콘을 꾹 누르면 원형 부채 모양으로 펼쳐지게」 → ⚙️ 꾹 누르기 부채꼴(V215_SET_FAN)에 📥 오프라인팩 · 🗺️ 지도 · 🌙 다크
  · 「오프라인이랑 다크 모드는 설정 원클릭해도」 → ⚙️ 설정 더보기 그리드에 📥 오프라인팩 · 🗺️ 지도 · 🌙 다크 모드 (v258SetOffline · v258SetMap · v258SetTheme)
  · 「비서 슬라이더는 길게 빼고 AI 대화 슬라이더는 왼쪽으로」 → › AI 대화(#swipeHintLeft) 왼쪽 가장자리 세로 가운데 · ‹ 비서(#swipeHintRight) 오른쪽 110px~아래 84px 길게
  · 「왼쪽에서 오른쪽으로 화면을 넘기면 AI 대화가 열리고, 오른쪽에서 왼쪽으로 넘기면 닫히게」 → aiSwipeFire 메인 right = aiSwipeOpenVoice(→ #aiVoiceModal) · 닫기는 V178_LAYERS 의 aiVoiceModal

  python3 tests/v258_revert_header_photo_layout.py [index.html 경로]
"""
import os
import re
import sys

import json as _json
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
JAVA = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice')
MAIN_KT = open(os.path.join(JAVA, 'MainActivity.kt'), encoding='utf-8').read()
DG_KT = open(os.path.join(JAVA, 'DeepgramSpeech.kt'), encoding='utf-8').read()

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
NONKO = LANGS[1:]
HANGUL = re.compile(r'[\uac00-\ud7af]')
fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-92s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-92s %s' % (name, detail))


def cut(a, b, src=None, start=0):
    src = html if src is None else src
    i = src.find(a, start)
    if i < 0:
        return ''
    j = src.find(b, i + len(a))
    return src[i:j] if j >= 0 else src[i:]


def brace_from(src, i):
    if i < 0:
        return ''
    j = src.find('{', i)
    if j < 0:
        return ''
    depth, k, in_str, in_line, in_blk = 0, j, None, False, False
    while k < len(src):
        c = src[k]
        n = src[k + 1] if k + 1 < len(src) else ''
        if in_line:
            if c == '\n':
                in_line = False
        elif in_blk:
            if c == '*' and n == '/':
                in_blk = False
                k += 1
        elif in_str:
            if c == '\\':
                k += 1
            elif c == in_str:
                in_str = None
        else:
            if c == '/' and n == '/':
                in_line = True
                k += 1
            elif c == '/' and n == '*':
                in_blk = True
                k += 1
            elif c in ('"', "'", '`'):
                in_str = c
            elif c == '{':
                depth += 1
            elif c == '}':
                depth -= 1
                if depth == 0:
                    return src[j:k + 1]
        k += 1
    return src[j:k]


def func_src(src, name):
    m = re.search(r'function\s+' + re.escape(name) + r'\s*\(', src)
    if not m:
        return ''
    return brace_from(src, m.start())


def nocomment(s):
    s = re.sub(r'/\*.*?\*/', '', s, flags=re.S)
    s = re.sub(r'(?m)//.*$', '', s)
    return s


def i18n_has(key, ko_exact=None):
    m = re.search(r'\b' + re.escape(key) + r":\{([^\n]*)\},", html)
    if not m:
        return False, 'missing'
    row = m.group(1)
    for lg in LANGS:
        mm = re.search(r"(?:^|[,{ ])" + re.escape(lg) + r":'((?:[^'\\]|\\.)*)'", row)
        if not mm or not mm.group(1).strip():
            return False, lg + ' missing'
        if lg != 'ko' and HANGUL.search(mm.group(1)):
            return False, lg + ' hangul'
        if lg == 'ko' and ko_exact is not None and mm.group(1) != ko_exact:
            return False, 'ko=%s' % mm.group(1)[:30]
    return True, ''


# ======================================================================
print('\n[① 버전 · 1.0.151 9군데 · v258 공지 7개 국어 · esprima · assets]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 351', vc is not None and int(vc.group(1)) == 351, vc.group(1) if vc else '')
check('gradle versionName 1.0.151', vn is not None and vn.group(1) == '1.0.151', vn.group(1) if vn else '')
check('푸터 1.0.151', '<div class="footver">June bee Version 1.0.151</div>' in html)
check('여행비서 버전 표기 1.0.151', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.151<', html) is not None)
check('appVersion 7개 국어 = 1.0.151 · 1.0.151 정확히 9군데 (다른 하드코딩 없음)',
      re.search(r"appVersion:\{ko:'June bee Version 1\.0\.151'[^}]*es:'June bee Version 1\.0\.151'\}", html) is not None
      and html.count('1.0.151') == 9, str(html.count('1.0.151')))
check('v258 공지 카드 7개 국어 · 비한국어 6장 한글 0건 · v257·v256 카드보다 앞 (v262 카드가 그 위에 붙는다)',
      html.count('✨ June bee v258 ') == 7
      and all((("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v351 " % lg) in html) for lg in LANGS)
      and html.find('✨ June bee v260 ') < html.find('✨ June bee v259 ') < html.find('✨ June bee v258 ')
      and html.find('✨ June bee v258 ') < html.find('✨ June bee v257 ') and html.find('✨ June bee v257 ') < html.find('✨ June bee v256 '))
cards = re.findall(r'✨ June bee v258 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v258 공지 7장 추출 · 비한국어 6장 한글 0건', len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)], str(len(cards)))
check('v258 공지 한국어 — v256에서 바뀐 첫 화면 배치를 이전처럼 되돌림 · 사진 아이콘 더 크게 · ⚙️ 설정 꾹 누르기 부채꼴 · 왼→오른쪽 스와이프 AI 대화',
      len(cards) == 7 and all(k in cards[0] for k in ['v256에서 바뀐 첫 화면 배치를 이전처럼 되돌렸어요', '더 크게', '이름표 없음', '⚙️ 설정을 꾹 누르면 부채꼴', '왼쪽에서 오른쪽으로 밀면 AI 대화']),
      cards[0][:110] if cards else '')
blocks_js = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js, err = True, ''
for bi, b in enumerate(blocks_js):
    try:
        esprima.parseScript(b)
    except Exception as e:
        ok_js, err = False, 'block %d: %s' % (bi, str(e)[:140])
        break
check('esprima — 모든 <script>', ok_js, err or ('%d블록' % len(blocks_js)))
check('assets/index.html 과 바이트 동일', os.path.exists(ASSETS) and open(ASSETS, 'rb').read() == open(path, 'rb').read())

# ======================================================================
print('\n[② ↩️ v256 F·H 되돌리기 — 헤더 · 사진 줄 · 탭 · 레일]')
# ======================================================================
brand = cut('<div class="brandline">', '<div class="topacts">', html)
topacts = cut('<div class="topacts">', '<span id="uiLangProbe"', html)
check('v287 헤더 brandline — 💎 Pro · 🐝 PRO 옆 📥 오프라인팩(#proBtn · .v256hicon.v287packbtn · 글씨 포함) · ⚙️ 설정 · 🚕 택시 버튼 없음 · mapToggleBtn/themeBtn 없음',
      'class="v256hicon v287packbtn" id="proBtn"' in brand and '📥 오프라인팩</span></button>' in brand
      and 'id="topTaxiBtn"' not in brand and '>🚕 택시</button>' not in brand
      and 'id="v240TrProLink"' in brand and '>💎 Pro</button>' in brand
      and 'id="v178FloatBtn"' in brand and 'id="setBtn"' in brand
      and 'id="mapToggleBtn"' not in brand and 'id="themeBtn"' not in brand
      and brand.find('class="jblogo"') < brand.find('id="proBtn"') < brand.find('id="v240TrProLink"') < brand.find('id="setBtn"'))  # v329: 오프라인팩은 June bee 옆
check('.topacts (숨긴 줄) — 🗺️ 지도(#mapToggleBtn) · 🌙 다크(#themeBtn) 를 품고 CSS 로 숨긴다(.topacts{display:none!important}) · 📥 오프라인팩(#proBtn)은 헤더로 나감 · 기능 배선(id) 유지',
      all(x in topacts for x in ['id="mapToggleBtn"', 'id="themeBtn"']) and 'id="proBtn"' not in topacts
      and 'class="mapbtn v234moved" id="uiLangSel"' in topacts and 'class="mapbtn v234moved" id="helpBtn"' in topacts
      and '.topacts{display:none!important}' in html)
check('v256 F①·F-추가 유지 — 「💎 Pro」(업그레이드 글씨 없음) · v240ProUp 7개 국어 모두 💎 Pro · 🚕 택시 PRO 배지(#topTaxiBtn::after) 없음 · #dialogBtn::after PRO 유지',
      'aria-label="💎 Pro" title="💎 Pro · 요금제와 혜택 보기">💎 Pro</button>' in brand
      and "v240ProUp:{ko:'💎 Pro', en:'💎 Pro', ja:'💎 Pro', zh:'💎 Pro', th:'💎 Pro', vi:'💎 Pro', es:'💎 Pro'}" in html
      and 'Pro 업그레이드</button>' not in html
      and '#topTaxiBtn::after' not in html and "#dialogBtn::after{content:'PRO';" in html)
dlg = cut('<div class="dlgrow">', '</div>', html)
check('자동 대화 모드 .dlgrow — v255 그대로(별도 첫 줄 · #dialogBtn 만) · v256dlgrow 철회',
      'id="dialogBtn"' in dlg and 'id="v178CamBtn"' not in dlg and 'id="v178AlbumBtn"' not in dlg
      and 'v256dlgrow' not in html)
check('#v178PhotoRow 복귀 — 자주 쓰는 말 위 · 📷 #v178CamBtn · 🖼️ #v178AlbumBtn (v255 마크업 · 이름표 없음 · aria-label/title 7개 국어)',
      '<section class="v178photorow" id="v178PhotoRow">' in html
      and html.find('id="v178PhotoRow"') < html.find('id="v178PhraseToggle"')
      and 'class="v178photobtn" id="v178CamBtn" aria-label="📷 카메라 번역" title="📷 카메라 번역">' in html
      and 'class="v178photobtn" id="v178AlbumBtn" aria-label="🖼️ 앨범 번역" title="🖼️ 앨범 번역">' in html
      and 'v256PhotoLab' not in html and 'v256photoSide' not in html
      and 'v178CamLab' not in html and 'v178AlbumLab' not in html
      and '사진 찍어 번역</span>' not in html and '앨범에서 번역</span>' not in html)
check('📷·🖼️ 아이콘 크게 — .v234pico 32px 위에 v258 이 46px 로 덮는다 (.v178photorow .v178photobtn .v234pico{width:46px!important;height:46px!important}) · 최소 높이 70px · 이름표 없음',
      '.v178photorow .v178photobtn .v234pico{width:46px!important;height:46px!important}' in html
      and '.v178photorow .v178photobtn{min-height:70px!important}' in html
      and '.v234pico{width:32px;height:32px;display:block}' in html
      and 'v178CamLab' not in html)
check('i18n — v256CamLabel · v256AlbumLabel 제거 · shLeft = 「대화 / Talk / 会話 …」 (v255) · v178ApplyLang 은 카메라/앨범 aria-label 만 칠한다',
      'v256CamLabel' not in html and 'v256AlbumLabel' not in html
      and "shLeft:{ko:'대화', en:'Talk', ja:'会話', zh:'对话', th:'สนทนา', vi:'Trò chuyện', es:'Hablar'}" in html
      and "v178El('v178CamBtn')" in func_src(html, 'v178ApplyLang') and "v178T('v178CamTr'" in func_src(html, 'v178ApplyLang')
      and "v178El('v178AlbumBtn')" in func_src(html, 'v178ApplyLang') and "v178T('v178AlbumTr'" in func_src(html, 'v178ApplyLang')
      and 'v256CamLabel' not in func_src(html, 'v178ApplyLang') and 'CamLab' not in func_src(html, 'v178ApplyLang'))
check('› AI 대화(#swipeHintLeft) — 왼쪽 가장자리 세로 가운데 · 이름표 없음 · 화살표 › 안쪽(오른쪽) 향함 (.shlabel{display:none} · .sharrow{transform:none})',
      '<span class="shlabel">대화</span>' in html
      and '#swipeHintLeft{left:0;right:auto;top:50%;' in html and '#swipeHintLeft .sharrow{transform:none}' in html
      and '#swipeHintLeft .shlabel{display:none}' in html
      and '#swipeHintLeft .shlabel{display:block;writing-mode:vertical-rl;' in html
      and html.rfind('#swipeHintLeft .shlabel{display:block;writing-mode:vertical-rl;') > html.find('#swipeHintLeft .shlabel{display:none}')
      and html.find('border-radius:0 999px 999px 0') > 0 and html.find('#swipeHintLeft{left:0;right:auto;top:50%') > html.find('#swipeHintLeft{left:auto;right:0;width:14px'))
place_src = func_src(html, 'v178PlaceSideTabs')
check('v178PlaceSideTabs v258 — › AI 대화는 세로 가운데(h/2) · ‹ 비서는 위 110px ~ 화면 아래 84px(aBottom = h - V233_TAB_BOTTOM) 길게 · assist.style.height = aH',
      'var tCenter = Math.round(h / 2);' in place_src
      and 'var aTop = V233_ASSIST_TOP;' in place_src
      and 'var aBottom = h - V233_TAB_BOTTOM;' in place_src
      and 'assist.style.height = aH' in place_src
      and 'outBubble' not in place_src)
check('레일 #v224EdgeRail — v233 값(top:110px;bottom:84px) · v256 의 calc(50% + 58px) 덮어쓰기 없음 · 비서 슬라이더와 같은 구간',
      '#v224EdgeRail{top:110px;bottom:84px}' in html and '#v224EdgeRail{top:110px;bottom:calc(50% + 58px)}' not in html)

# ======================================================================
print('\n[③ 유지 — v256 기능 A·B·C·D·E·G (되돌리지 않는다)]')
# ======================================================================
check('A 📖 책자 보기 — #v256BookOverlay · v256BookOpen · v256NextBannerHtml · v256EditOpen (유지)',
      all(x in html for x in ['id="v256BookOverlay"', 'function v256BookOpen(', 'function v256NextBannerHtml(', 'function v256EditOpen(', 'id="v256BookBtn"']))
check('B 🔇 TTS 읽는 중 듣기 멈춤 — V256_EAR_BUSY_MAX_MS 20000 · v256EarBusyNow · v256EarSetBusy (유지)',
      'var V256_EAR_BUSY_MAX_MS = 20000;' in html and 'function v256EarBusyNow(' in html and 'function v256EarSetBusy(' in html
      and 'if(speakNow || v256EarBusyNow()){ v221EarKick(250); return false; }' in func_src(html, 'v221EarListen'))
check('C 🎚️ 이어폰 고정값 — V256_FIXED_TUNE {1.0, true, -26, 700} · v256MicModeBox · SCO_FIXED_GAIN 1.0f · v332 폰 마이크 3.2f',
      'var V256_FIXED_TUNE = { gain: 1.0, gateOn: true, floorDb: -26, endpointMs: 700 };' in html
      and all(x in html for x in ['id="v256MicModeBox"', 'id="v256MicPhone"', 'id="v256MicPocket"'])
      and 'private const val SCO_FIXED_GAIN = 1.0f' in DG_KT and 'private const val EAR_GAIN_DEFAULT = 3.2f' in DG_KT)
check('D 🐛 오류 코드 trace — jbTraceJs(\'yt:error\' …) · ear:error S1/S4 (유지)',
      "jbTraceJs('yt:error E1" not in html and "jbTraceJs('yt:' + kind" in func_src(html, 'v232YtAudioEvent')
      and "jbTraceJs('ear:error ' + String(code || 'other')" in func_src(html, 'v221EarListen'))
check('E ✉️ 오류 로그 보내기 — #v256ErrMailBtn · v256ErrMailSend · Native.sendErrorMail · MainActivity sendErrorMail (유지)',
      'id="v256ErrMailBtn"' in html and 'AND.sendErrorMail(subj, body)' in func_src(html, 'v256ErrMailSend')
      and 'Native.sendErrorMail = function(subject, body){' in html and 'fun sendErrorMail(subject: String?, body: String?)' in MAIN_KT)
check('G 🎧 핸즈프리 모드 버튼 켜짐/꺼짐 — v263 그레이 그라데이션 · 「듣는 중」 점 깜빡임 · ON/OFF 토글 스위치 · v221PaintEar 상태 글씨 (유지)',
      '.v222mgmtrow #v221EarBtn.on{background:linear-gradient(135deg,#9aa5b1 0%,#6b7684 48%,#4b5563 100%)!important;border-color:#e5e7eb!important;color:#fff!important;' in html
      and '@keyframes v256EarBlink{' in html and '.v256EarSw{' in html
      and "var earSt256 = ' · ' + v215T('v256EarOn');" in func_src(html, 'v221PaintEar')
      and all(i18n_has(k)[0] for k in ['v256EarOn', 'v256EarLive']))

# ======================================================================
print('\n[④ ⚙️ 꾹 누르기 부채꼴 + ⚙️ 설정 원클릭 (📥 오프라인팩 · 🗺️ 지도 · 🌙 다크) + 왼→오른쪽 스와이프로 AI 대화]')
# ======================================================================
setfan = cut("var V215_SET_FAN = {", "} ] };", html)
check('v287 V215_SET_FAN — id setBtn · ⚙️ · items taxi 🚕 / modeToggle 🧳 비서 모드 / themeToggle 🌙 (🗺️ 지도는 맨 아래 바 고정) · offlinePack 없음 · q_ 키 7개 국어 (비한국어 한글 0)',
      "var V215_SET_FAN = { id:'setBtn', key:'set', icon:'⚙️', color:'#475569', items:[" in html
      and "{ id:'taxi', ico:'🚕', k:'q_taxi' }" in setfan
      and "{ id:'modeToggle', ico:'🧳', k:'q_modeToggle' }" in setfan
      and "{ id:'themeToggle', ico:'🌙', k:'q_themeToggle' }" in html
      and 'mapToggle' not in setfan and 'offlinePack' not in setfan
      and all(i18n_has(k)[0] for k in ['q_taxi', 'q_modeToggle', 'q_modeToggleOn', 'q_themeToggle', 'q_mapToggle']))
run_src = func_src(html, 'v215Run')
check('v215FanDefById 가 V215_SET_FAN 을 돌려준다 · v215Run 이 🚕 택시 → taxiOpen() · 🧳 비서 모드 → v285ModeToggle() · 🌙 다크 → 숨긴 버튼(#themeBtn)을 눌러 준다',
      'if(V215_SET_FAN.id === id) return V215_SET_FAN;' in html
      and "if(a === 'taxi'){ try{ if(typeof taxiOpen === 'function'){ taxiOpen(''); return true; } }catch(e4){} return false; }" in run_src
      and "if(a === 'modeToggle')" in run_src and 'v285ModeToggle()' in run_src
      and "if(a === 'themeToggle')" in run_src and "var setFanId = 'themeBtn';" in run_src
      and 'setFanBtn.click()' in run_src)
check('v215HoldAttach — kind \'setfan\' → v215FanOpen(el, \'setBtn\') · v215Wire 에서 v215HoldAttach(v215El(\'setBtn\'), \'setfan\') (⚙️ 길게 누르면 부채꼴 · 짧게 누르면 설정 창)',
      "} else if(kind === 'setfan'){" in html and "v215FanOpen(el, 'setBtn');" in html
      and "v215HoldAttach(v215El('setBtn'), 'setfan');" in html)
check('v304 ⚙️ 설정 더보기 — #v258SetOffline 📥 오프라인팩 유지 · 🌙 다크 중복 버튼(#v258SetTheme)은 제거(1. 화면 모드로 통일) · 숨긴 #v258SetMap · v258SetRun 이 설정 창을 닫고 대신 누른다',
      all(x in html for x in ['id="v258SetOffline">📥 오프라인팩</button>', 'id="v258SetMap">🗺️ 지도</button>'])
      and 'id="v258SetTheme">🌙 다크</button>' not in html
      and html.find('id="setModal"') < html.find('id="v273SetTaxi"') < html.find('id="v258SetMap"') < html.find('id="v234SetLangLabel"') < html.find('id="v258SetOffline"')
      and html.find('id="setModal"') < html.find('id="v258SetOffline"') < html.find('id="setCloseBtn"')
      and "function v258SetRun(id){" in html
      and "on('v258SetOffline', 'click', function(){ v258SetRun('proBtn'); });" in html
      and "on('v258SetMap', 'click', function(){ v258SetRun('mapToggleBtn'); });" in html
      and "on('v258SetTheme', 'click'" in html and "window.applyTheme('dark')" in html
      and "var sm = document.getElementById('setModal');\n      if(sm) sm.hidden = true;\n      clickId(id);" in html)
fire = nocomment(func_src(html, 'aiSwipeFire'))
check('v328: 메인 스와이프 — 왼쪽→오른쪽 = 커뮤니티(v285OpenCommunityFromTranslator) · 오른쪽→왼쪽 = 여행 비서(aiSwipeOpenAssistant) · AI 대화(aiSwipeOpenVoice)는 스와이프로 열지 않는다',
      'aiSwipeOpenVoice' not in fire and 'v285OpenCommunityFromTranslator()' in fire
      and 'aiSwipeOpenAssistant' in fire and 'openTransitModal' not in fire
      and "['community', 'translator', 'assistant']" in fire)
check('AI 대화 닫기 — #aiVoiceModal 은 V178_LAYERS 에 있어 v178 창 스와이프 스택이 오른쪽→왼쪽 스와이프로 닫는다 (closeAiVoiceModal · v178CloseLayer)',
      "{ id:'aiVoiceModal',  close:function(){ try{ closeAiVoiceModal(); }catch(e){} } }" in html
      and 'v178CloseLayer(L); return (dx < 0) ? \'left\' : \'right\';' in html)

# ======================================================================
print('\n[⑤ quickjs — 부채꼴 배치 3개(360×640 위쪽 ⚙️) · v215Run · aiSwipeFire · 설정 원클릭]')
# ======================================================================
sf_m = re.search(r"var V215_SET_FAN = \{.*?\} \] \};", html, re.S)
grid_src = func_src(html, 'v215FanGrid')
layout_src = func_src(html, 'v215FanLayout')
q1_js = ('var V215_SET_FAN = ' + (sf_m.group(0)[len('var V215_SET_FAN = '):] if sf_m else 'null;') + '\n'
         + 'function v215FanGrid(def, cx, cy, vw, vh, pad, gap)' + grid_src + '\n'
         + 'function v215FanLayout(def, cx, cy, vw, vh)' + layout_src + '\n' + """
var pts = v215FanLayout(V215_SET_FAN, 330, 60, 360, 640);
var ids = pts.map(function(p){ return p.id; });
var inside = pts.every(function(p){ return p.x >= 0 && p.x <= 360 && p.y >= 0 && p.y <= 640; });
var minD = 1e9;
for(var i = 0; i < pts.length; i++) for(var j = i + 1; j < pts.length; j++){
  var dx = pts[i].x - pts[j].x, dy = pts[i].y - pts[j].y, d = Math.sqrt(dx*dx + dy*dy);
  if(d < minD) minD = d;
}
JSON.stringify({ ids:ids, inside:inside, n:pts.length, minD:minD });
""")
try:
    esprima.parseScript(q1_js)
    q1 = quickjs.Context().eval(q1_js)
    q1 = _json.loads(q1)
except Exception as exc:
    q1 = {}
    print('  (fan layout eval 실패: %s)' % str(exc)[:200])
check('quickjs: ⚙️ 꾹 누르기 부채꼴 3개(taxi · modeToggle · themeToggle)가 화면 안에 겹치지 않게 배치된다 (간격 ≥ 68px)',
      q1.get('n') == 3 and q1.get('ids') == ['taxi', 'modeToggle', 'themeToggle'] and q1.get('inside') is True
      and (q1.get('minD') or 0) >= 68, str(q1)[:200])

run_js = """
var __clicks = [];
var __taxi = 0, __mode = 0;
var __els = { proBtn:{ click:function(){ __clicks.push('proBtn'); } },
              mapToggleBtn:{ click:function(){ __clicks.push('mapToggleBtn'); } },
              themeBtn:{ click:function(){ __clicks.push('themeBtn'); } } };
var V215_TOOL_ACTIONS = {};
function v215ToolOpen(){ return 'tool'; }
function v215El(id){ return __els[id] || null; }
function taxiOpen(u){ __taxi++; return true; }
function v285ModeToggle(){ __mode++; return true; }
function v287SyncFanMode(){ return true; }
""" + 'function v215Run(id)' + run_src + """
var o = {};
o.a = v215Run('taxi');
o.b = v215Run('modeToggle');
o.c = v215Run('themeToggle');
o.d = v215Run('noSuchThing');
o.e = v215Run('offlinePack');
o.f = v215Run('mapToggle');
o.clicks = __clicks;
o.taxi = __taxi;
o.mode = __mode;
JSON.stringify(o);
"""
try:
    esprima.parseScript(run_js)
    q2 = _json.loads(quickjs.Context().eval(run_js))
except Exception as exc:
    q2 = {}
    print('  (v215Run eval 실패: %s)' % str(exc)[:200])
check('quickjs: v215Run(taxi) → taxiOpen() · modeToggle → v285ModeToggle() · themeToggle → 숨긴 버튼 클릭하고 true · offlinePack/mapToggle(고정 버튼으로 이동)/모르는 항목은 false',
      q2.get('a') is True and q2.get('taxi') == 1 and q2.get('b') is True and q2.get('mode') == 1 and q2.get('c') is True
      and q2.get('d') is False and q2.get('e') is False and q2.get('f') is False
      and q2.get('clicks') == ['themeBtn'], str(q2)[:200])

fire_js = """
var aiSwipeMode = 'open', aiSwipeFired = false, aiSwipeArmed = true;
var __c = { voice:0, ai:0, close:0, comm:0 };
function aiSwipeOpenVoice(){ __c.voice++; return true; }
function aiSwipeOpenAssistant(){ __c.ai++; return true; }
function closeAiModal(){ __c.close++; }
function v285OpenCommunityFromTranslator(){ __c.comm++; return true; }
function v276CanOpenFromAssistant(){ return true; }
function v276OpenCommunity(dir){ __c.comm++; return true; }
""" + 'function aiSwipeFire(dir)' + func_src(html, 'aiSwipeFire') + """
var o = {};
o.r1 = aiSwipeFire('right');
o.v1 = __c.voice; o.a1 = __c.ai; o.c1 = __c.comm;
aiSwipeFired = false; aiSwipeArmed = true;
o.r2 = aiSwipeFire('left');
o.a2 = __c.ai; o.v2 = __c.voice;
aiSwipeMode = 'close'; aiSwipeFired = false; aiSwipeArmed = true;
o.r3 = aiSwipeFire('left');
o.c3 = __c.comm; o.cl3 = __c.close;
JSON.stringify(o);
"""
try:
    esprima.parseScript(fire_js)
    q3 = _json.loads(quickjs.Context().eval(fire_js))
except Exception as exc:
    q3 = {}
    print('  (aiSwipeFire eval 실패: %s)' % str(exc)[:200])
check('quickjs v344: 번역기 기본 모드 일직선 — 메인 왼쪽→오른쪽 = 커뮤니티(comm +1 · voice 0) · 오른쪽→왼쪽 = 여행 비서(ai +1) · 비서(오른쪽 끝)만 열렸을 때 왼쪽 = 잠김(아무 일 없음)',
      q3.get('r1') == 'community' and q3.get('v1') == 0 and q3.get('c1') == 1
      and q3.get('r2') == 'assistant' and q3.get('a2') == 1 and q3.get('v2') == 0
      and q3.get('r3') == '' and q3.get('c3') == 1 and q3.get('cl3') == 0, str(q3)[:220])

print('\n결과: %d개 검사 중 %d개 실패' % (checks[0], len(fails)))
if fails:
    print('FAILED:', ', '.join(fails))
    sys.exit(1)
print('ALL PASS')
