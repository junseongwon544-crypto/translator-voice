# -*- coding: utf-8 -*-
"""v246 검사 — 🔗 AI 연결 화면을 v238 「어떻게 시작할까요?」 화면(#aiSettingsBox)으로 통일
               + 🎧 블루투스 "근처 기기"(BLUETOOTH_CONNECT) 권한 안내(S0) · S1 catch 보강

  ① 버전: versionCode 248 / versionName 1.0.124 · 1.0.124 9군데 · v246 공지 7개 국어 맨 위 (+ 비한국어 한글 0) · esprima · assets 일치
  ② 🔗 AI 연결 화면 통일 (index.html)
     · #aiConnectModal 안: 예전 화면 #aiConnectLegacy(hidden) + #aiConnectHost(hidden) — v238 #aiSettingsBox 가 열 때 여기로 옮겨 온다
     · #aiSettingsBox 는 #aiModal 안에 그대로 (v238 마크업·ID 그대로 — 중복 ID 없음)
     · CSS: #aiConnectModal{z-index:1600} (여행 비서 #aiModal · 90 위) · #aiConnectLegacy/#aiConnectHost [hidden] display:none ·
            #aiConnectHost #aiSettingsBox 테두리 제거 · 카드 배경 크림(#FFF8EC)/다크(#0B1220)
     · JS: aiConnectBoxInModal · aiConnectShow238(#aiSettingsBox → #aiConnectHost · ai238Init · syncAiProviderUi · aiSyncAutoStatus) ·
           aiConnectBack238(제자리 복귀 · hidden 복원) · aiConnectOpen → aiConnectShow238 · aiConnectClose → aiConnectBack238
     · ✓ 이 설정으로 시작하기: #aiConnectModal 안으로 옮겨져 있으면 aiConnectClose(false) 로 창을 닫는다
     · 뒤로 가기(v178AiInnerClose): 상자가 #aiConnectHost 안에 있으면 비서 안쪽 설정이 아니다 → aiConnectModal 이 닫히게 넘긴다
     · 🎟️ 무료 AI 체험 배너 「🔑 무료 Gemini 키 연결하기」: aiConnectOpen(false) 뒤 🔑 카드 모드(ai238SetMode('key'))
  ③ 🎧 블루투스 "근처 기기" 권한 (MainActivity.kt · JS)
     · acquireBluetoothMic: BLUETOOTH_CONNECT 없으면 askBtConnectPermission() — UI 스레드 requestPermissions(arrayOf(BLUETOOTH_CONNECT), REQ_BT)
       · btPermAskedAt · BT_PERM_ASK_GAP_MS 8000ms 간격 · emit("micStatus","code" to "S0")
     · REQ_BT 결과: 허용이면 micStatus "" / 거부면 "S0" · btPermAskedAt = 0
     · catch (e: Exception): earphoneBtOnly 면 micStatus "S1"
     · JS: onStatus 'S0' 저장 · dB 줄 v246BtPermNeed · 토스트 10초에 한 번 · v246BtPermNeed 7개 국어 (비한국어 한글 0)
  ④ quickjs — #aiSettingsBox 옮기기/돌려놓기 실동작 · S0/S1 문구·토스트·지움 실동작

  python3 tests/v246_ai_connect_screen.py [index.html 경로]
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
MAIN_KT = open(os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon',
                            'translatorvoice', 'MainActivity.kt'), encoding='utf-8').read()
DG_KT = open(os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon',
                          'translatorvoice', 'DeepgramSpeech.kt'), encoding='utf-8').read()

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[가-힣]')
checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-74s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-74s %s' % (name, detail))


def cut(a, b, src):
    i = src.find(a)
    if i < 0:
        return ''
    j = src.find(b, i + len(a))
    return src[i:j] if j >= 0 else src[i:]


def brace_block(src, start):
    """start 위치의 '{' 부터 짝이 맞는 '}' 까지"""
    j = src.find('{', start)
    if j < 0:
        return ''
    d, k = 0, j
    while k < len(src):
        if src[k] == '{':
            d += 1
        elif src[k] == '}':
            d -= 1
            if d == 0:
                return src[start:k + 1]
        k += 1
    return src[start:]


def func_src(src, name):
    i = src.find('function %s(' % name)
    if i < 0:
        return ''
    return brace_block(src, i)


print('v246 AI 연결 화면 통일 · 블루투스 권한 안내(S0) 검사 —', path)

# ======================================================================
print('\n[① 버전 · 공지 · esprima · assets]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 324', vc is not None and int(vc.group(1)) == 324, vc.group(1) if vc else '')
check('gradle versionName 1.0.124', vn is not None and vn.group(1) == '1.0.124', vn.group(1) if vn else '')
check('푸터 1.0.124', '<div class="footver">June bee Version 1.0.124</div>' in html)
check('여행비서 버전 표기 1.0.124', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.124<', html) is not None)
check('appVersion 7개 국어 = 1.0.124 · 1.0.124 정확히 9군데',
      re.search(r"appVersion:\{ko:'June bee Version 1\.0\.124'[^}]*es:'June bee Version 1\.0\.124'\}", html) is not None
      and html.count('1.0.124') == 9, str(html.count('1.0.124')))
cards = re.findall(r'✨ June bee v246 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v246 공지 카드 7개 국어 · 비한국어 6장 한글 0건',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)], str(len(cards)))
check('v246 공지가 v245 카드보다 앞 (v247 카드 아래)',
      html.count('✨ June bee v246 ') == 7
      and html.find('✨ June bee v246 ') < html.find('✨ June bee v245 ')
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v324 " % lg) in html for lg in LANGS))
ko_card = cards[0] if cards else ''
check('v246 공지 한국어 — 비서 설정 AI 연결 화면 · 어떻게 시작할까요? · 통일 · 블루투스 "근처 기기" 권한 안내 · 실제 입력 장치',
      all(k in ko_card for k in ['AI 연결', '어떻게 시작할까요?', '통일', '블루투스', '근처 기기', '권한', '입력', 'OPPO Enco Air2i']),
      ko_card[:70])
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
print('\n[② 🔗 AI 연결 화면 = v238 「어떻게 시작할까요?」 — HTML · CSS · JS]')
# ======================================================================
modal = cut('<div class="promodal" id="aiConnectModal" hidden>', '<!-- v121: 안내 이미지 크게 보기', html)
check('#aiConnectModal — #aiConnectCard 안에 #aiConnectLegacy(hidden) + #aiConnectHost(hidden)',
      'id="aiConnectCard"' in modal and '<div id="aiConnectLegacy" hidden>' in modal
      and '<div id="aiConnectHost" hidden></div>' in modal
      and modal.find('id="aiConnectLegacy"') < modal.find('id="aiConnectHost"'))
check('#aiConnectLegacy 안에 예전 화면 그대로 (aiConnectTitle · aiConnectGuideImg · aiConnectKeyInput · aiConnectPasteBtn · aiConnectCheckBtn · aiConnectClearBtn · aiConnectLaterBtn)',
      all(('id="%s"' % i) in modal for i in ['aiConnectTitle', 'aiConnectDesc', 'aiConnectGuideImg', 'aiConnectMakeBtn',
                                              'aiConnectKeyInput', 'aiConnectPasteBtn', 'aiConnectCheckBtn',
                                              'aiConnectStatus', 'aiConnectClearBtn', 'aiConnectLaterBtn']))
leg = cut('<div id="aiConnectLegacy" hidden>', '</div><!-- /#aiConnectLegacy', modal)
check('#aiConnectLegacy 는 aiConnectLaterBtn 뒤에 닫힌다 · #aiConnectHost 는 그 바깥',
      'id="aiConnectLaterBtn"' in leg and 'id="aiConnectHost"' not in leg)
check('예전 화면은 기본 hidden — v246 화면(#aiSettingsBox)이 열 때 #aiConnectHost 로 옮겨 온다',
      'v246: 안쪽 화면을 v238 「어떻게 시작할까요?」' in html)

aibox_i = html.find('<div id="aiSettingsBox" hidden')
aibox = cut('<div id="aiSettingsBox" hidden', '<!-- ==== v136 📋 주문표 카드', html)
check('#aiSettingsBox 는 #aiModal 안에 그대로 (v238 마크업 · ID 그대로) — ai238Head · ai238CardTrial · ai238CardKey · ai238KeyPane · ai238GetKeyBtn · ai238Steps · aiKeyInput · aiKeySave · aiKeyClearBtn · aiConnStatus · aiLangSel · aiSettingsDoneBtn · ai238AdvToggle · ai238AdvBox',
      aibox_i > 0 and html.rfind('id="aiModal"', 0, aibox_i) > 0
      and all(('id="%s"' % i) in aibox for i in ['aiSettingsBox', 'ai238Quick', 'ai238Head', 'ai238CardTrial', 'ai238CardKey',
                                                  'ai238KeyPane', 'ai238GetKeyBtn', 'ai238Steps', 'ai238Step1', 'ai238Step2',
                                                  'ai238Step3', 'aiKeyInput', 'aiKeySave', 'aiKeyMine', 'aiKeyClearBtn',
                                                  'aiConnStatus', 'aiLangSel', 'aiSettingsDoneBtn', 'ai238AdvToggle', 'ai238AdvBox']))
check('ID 중복 없음 — aiSettingsBox · ai238Head · aiConnectHost · aiConnectLegacy · aiConnectModal 각각 1개',
      all(html.count('id="%s"' % i) == 1 for i in ['aiSettingsBox', 'ai238Head', 'ai238CardTrial', 'aiConnectHost', 'aiConnectLegacy', 'aiConnectModal', 'aiConnectCard']))

css246 = cut('/* ==== v246 🔗 AI 연결 화면', '/* ==== /v246 ==== */', html)
check('CSS v246 블록 존재', len(css246) > 200, str(len(css246)))
check('CSS — #aiConnectModal{z-index:1600} (여행 비서 #aiModal · z 90 위 — 배너 버튼에서도 보인다)',
      '#aiConnectModal{z-index:1600}' in css246)
check('CSS — #aiConnectLegacy[hidden],#aiConnectHost[hidden]{display:none!important}',
      '#aiConnectLegacy[hidden],#aiConnectHost[hidden]{display:none!important}' in css246)
check('CSS — #aiConnectHost #aiSettingsBox 테두리·여백 제거 (모달 카드 안)',
      '#aiConnectHost #aiSettingsBox{border-top:0!important;padding-top:0!important;margin-top:0!important}' in css246)
check('CSS — 카드 배경 크림(#FFF8EC) / 다크(#0B1220) · prefers-color-scheme 다크',
      '#aiConnectModal #aiConnectCard{background:#FFF8EC' in css246
      and 'html[data-theme="dark"] #aiConnectModal #aiConnectCard{background:#0B1220}' in css246
      and ':root:not([data-theme="light"]) #aiConnectModal #aiConnectCard{background:#0B1220}' in css246)
check('기존 v238 ai238 CSS 그대로 (.ai238card · .ai238pick · #ai238KeyPane · #ai238GetKeyBtn · .ai238steps · #ai238AdvBox · #aiSettingsBox [hidden])',
      all(x in html for x in ['.ai238card{', '.ai238card.on{', '.ai238pick{', '#ai238KeyPane{', '#ai238GetKeyBtn{', '.ai238steps{', '#ai238AdvBox{', '#aiSettingsBox [hidden]{display:none!important}']))

# v119 ai-connect JS 블록
CONN_JS = cut('/* ==== v119 ai-connect', '/* ==== /v119 ai-connect ==== */', html)
check('JS — aiConnectBoxInModal · aiConnectShow238 · aiConnectBack238 함수 정의',
      all(('function %s(' % n) in CONN_JS for n in ['aiConnectBoxInModal', 'aiConnectShow238', 'aiConnectBack238'])
      and 'window.aiConnectBoxInModal = aiConnectBoxInModal' in CONN_JS)
show = func_src(CONN_JS, 'aiConnectShow238')
back = func_src(CONN_JS, 'aiConnectBack238')
check('aiConnectShow238 — #aiSettingsBox → #aiConnectHost (appendChild) · box.hidden=false · legacy.hidden=true · host.hidden=false',
      'host.appendChild(box)' in show and 'box.hidden = false;' in show
      and 'if(leg) leg.hidden = true;' in show and 'host.hidden = false;' in show)
check('aiConnectShow238 — 자리를 기억(aiConnectBoxHome: parent · nextSibling · hidden) · ai238Init → syncAiProviderUi → aiSyncAutoStatus',
      'aiConnectBoxHome = { parent: box.parentNode, next: box.nextSibling || null, hidden: !!box.hidden };' in show
      and "typeof window.ai238Init === 'function'" in show
      and "typeof syncAiProviderUi === 'function'" in show and "typeof aiSyncAutoStatus === 'function'" in show
      and show.find('ai238Init') < show.find('syncAiProviderUi') < show.find('aiSyncAutoStatus'))
check('aiConnectBack238 — insertBefore(box, aiConnectBoxHome.next) 로 제자리 복귀 · box.hidden 복원 · host/legacy 되돌림',
      'aiConnectBoxHome.parent.insertBefore(box, aiConnectBoxHome.next)' in back
      and 'box.hidden = !!aiConnectBoxHome.hidden;' in back
      and 'if(leg) leg.hidden = false;' in back and 'if(host) host.hidden = true;' in back)
op = func_src(CONN_JS, 'aiConnectOpen')
cl = func_src(CONN_JS, 'aiConnectClose')
check('aiConnectOpen → aiConnectShow238() · aiConnectClose → aiConnectBack238()',
      'aiConnectShow238();' in op and 'aiConnectBack238();' in cl
      and op.find('paintAiConnectText') < op.find('aiConnectShow238') < op.find('m.hidden = false'))
check('aiConnectOpen(false) — fromSettings 없이 열면 setModal 은 건드리지 않는다 (그대로)',
      'if(fromSettings){' in op and "var s = aiEl('setModal');" in op)
done = cut("$('aiSettingsDoneBtn').addEventListener('click'", '});', html)
check('✓ 이 설정으로 시작하기 — #aiConnectHost 안으로 옮겨져 있으면 aiConnectClose(false) 로 창을 닫는다 · 아니면 aiShowMain() 그대로',
      "typeof aiConnectBoxInModal === 'function' && aiConnectBoxInModal()" in done
      and 'aiConnectClose(false); return;' in done and 'aiShowMain();' in done
      and done.find('aiConnectClose(false)') < done.find('aiShowMain()'))
showmain = func_src(html, 'aiShowMain')
check('aiShowMain — 상자가 #aiConnectHost 안이면 aiConnectClose(false) 로 창을 닫는다 (키 저장 뒤 aiCheckConnection→aiShowMain 으로 빈 창이 남지 않게)',
      "typeof aiConnectBoxInModal === 'function' && aiConnectBoxInModal()" in showmain
      and 'aiConnectClose(false); return;' in showmain
      and showmain.find('aiConnectBoxInModal') < showmain.find("$('aiSettingsBox').hidden = true"))
inner = func_src(html, 'v178AiInnerClose')
check('뒤로 가기 v178AiInnerClose — 상자가 #aiConnectHost 안이면 false (맨 위 aiConnectModal 이 닫히게) · inner 목록 그대로',
      "if(typeof aiConnectBoxInModal === 'function' && aiConnectBoxInModal()) return false;" in inner
      and "var inner = ['aiSettingsBox', 'aiMenuBox', 'aiLiveBox', 'aiResultBox'];" in inner)
ban = cut("var ab = $('aiTrialBannerBtn');", "/* v178: 배너 글자를 눌러도", html)
check('🎟️ 체험 배너 「🔑 무료 Gemini 키 연결하기」 — aiConnectOpen(false) 뒤 aiConnectBoxInModal 이면 ai238SetMode(\'key\')',
      'aiConnectOpen(false)' in ban and "window.ai238SetMode('key')" in ban
      and "window.aiConnectBoxInModal()" in ban and ban.find('aiConnectOpen(false)') < ban.find("ai238SetMode('key')"))
check('v178TopLayer 순서 — aiConnectModal 이 aiModal 보다 먼저 (뒤로 가기·스와이프로 aiConnectModal 이 먼저 닫힌다)',
      html.find("{ id:'aiConnectModal'") < html.find("{ id:'aiModal'"))
check('ai238 JS 그대로 (window.ai238Init · ai238SetMode · ai238ApplyLang · openKeyPage238 · wire238)',
      all(x in html for x in ['window.ai238Init = function', 'window.ai238SetMode = ai238SetMode', 'window.ai238ApplyLang = function',
                              'function openKeyPage238(', "on('ai238GetKeyBtn', 'click'"]))

# ======================================================================
print('\n[③ 🎧 블루투스 "근처 기기" 권한 안내 — MainActivity.kt · JS]')
# ======================================================================
acq_i = MAIN_KT.find('private fun acquireBluetoothMic(): Boolean {')
acq = brace_block(MAIN_KT, acq_i) if acq_i >= 0 else ''
ask_i = MAIN_KT.find('private fun askBtConnectPermission() {')
ask = brace_block(MAIN_KT, ask_i) if ask_i >= 0 else ''
check('Kotlin — btPermAskedAt 필드 · BT_PERM_ASK_GAP_MS = 8000L',
      '@Volatile private var btPermAskedAt = 0L' in MAIN_KT and 'const val BT_PERM_ASK_GAP_MS = 8000L' in MAIN_KT)
check('Kotlin askBtConnectPermission — btPermAskedAt 간격(8초)으로 한 번만 · micStatus "S0" emit · ui.post requestPermissions(arrayOf(BLUETOOTH_CONNECT), REQ_BT)',
      len(ask) > 200 and 'if (btPermAskedAt > 0L && (now - btPermAskedAt) < BT_PERM_ASK_GAP_MS) return' in ask
      and 'btPermAskedAt = now' in ask and 'emit("micStatus", "code" to "S0")' in ask
      and 'ui.post {' in ask and 'requestPermissions(arrayOf(Manifest.permission.BLUETOOTH_CONNECT), REQ_BT)' in ask
      and 'checkSelfPermission(Manifest.permission.BLUETOOTH_CONNECT) != PackageManager.PERMISSION_GRANTED' in ask)
perm_branch = cut('if (checkSelfPermission(Manifest.permission.BLUETOOTH_CONNECT) != PackageManager.PERMISSION_GRANTED) {',
                  'return false', acq)
check('acquireBluetoothMic — 권한 없으면 조용히 return 하지 않고 askBtConnectPermission() 를 부른다',
      'askBtConnectPermission()' in perm_branch and acq.find('askBtConnectPermission()') < acq.find('if (btSessionActive && WhisperSpeech.bluetoothMic'))
catch_blk = cut('} catch (e: Exception) {\n                WhisperSpeech.bluetoothMic = false', 'return false', acq)
check('acquireBluetoothMic catch — earphoneBtOnly 면 micStatus "S1" emit',
      'Log.w(TAG, "이어폰 마이크 켜기 실패: ${e.message}")' in catch_blk
      and 'if (earphoneBtOnly) { try { emit("micStatus", "code" to "S1") } catch (t: Throwable) { } }' in catch_blk)
req_bt = cut('REQ_BT -> {', '\n            }', MAIN_KT)
check('REQ_BT 결과 — btGranted 면 micStatus "" · 거부면 "S0" · btPermAskedAt = 0',
      'val btGranted = grantResults.isNotEmpty() &&' in req_bt
      and 'btPermAskedAt = 0L' in req_bt
      and 'emit("micStatus", "code" to (if (btGranted) "" else "S0"))' in req_bt)
check('setBluetoothPreferred 의 기존 권한 요청 그대로 (REQ_BT · BLUETOOTH_CONNECT)',
      'requestPermissions(arrayOf(Manifest.permission.BLUETOOTH_CONNECT), REQ_BT)' in MAIN_KT)

# JS i18n
m_i18n = re.search(r'    v246BtPermNeed:\{([^}]*)\},', html)
i18n_line = m_i18n.group(0) if m_i18n else ''
check('JS i18n — v246BtPermNeed 7개 국어 · 한국어 「🎧 블루투스 "근처 기기" 권한을 허용해 주세요」',
      all(("%s:" % lg) in i18n_line for lg in LANGS)
      and "ko:'🎧 블루투스 \"근처 기기\" 권한을 허용해 주세요'" in i18n_line)
nonko = re.findall(r"(?:en|ja|zh|th|vi|es):'([^']*)'", i18n_line)
check('v246BtPermNeed 비한국어 6개 국어 한글 0건', len(nonko) == 6 and not [s for s in nonko if HANGUL.search(s)], str(len(nonko)))

s0 = html.find('  /* v242 🎚️ 지금 마이크 소리(dB) — 네이티브 emit')
s1 = html.find('(function v242WireMicLevel(){', s0)
e1 = html.find('  })();\n', s1) + len('  })();\n')
MIC_JS = html[s0:e1]
check('JS MIC 블록 — v246BtPermToastAt · v246BtPermNotice (10초에 한 번) · onStatus S1/S0',
      'var v246BtPermToastAt = 0;' in MIC_JS and 'function v246BtPermNotice(){' in MIC_JS
      and 'if(now - v246BtPermToastAt < 10000) return false;' in MIC_JS
      and "v245MicStatus = (c === 'S1' || c === 'S0') ? c : '';" in MIC_JS
      and "else if(v245MicStatus === 'S0'){ try{ v246BtPermNotice(); }catch(e0){} }" in MIC_JS)
check('v242MicLevelText — S0 이면 v246BtPermNeed · 그다음 S1 이면 v245EarScoFail (순서 유지)',
      "if(v245MicStatus === 'S0') return v215T('v246BtPermNeed');" in MIC_JS
      and "if(v245MicStatus === 'S1') return v215T('v245EarScoFail');" in MIC_JS
      and MIC_JS.find("v245MicStatus === 'S0') return v215T('v246BtPermNeed')") < MIC_JS.find("v245MicStatus === 'S1') return v215T('v245EarScoFail')"))
check('dB · micSource 가 들어오면 S0 도 지운다 (그대로 v245MicStatus = \'\')',
      "if(isFinite(n)){ v242MicDb = n; v242MicDbAt = Date.now(); v245MicStatus = ''; }" in MIC_JS
      and "if(v244MicSrc) v245MicStatus = '';" in MIC_JS)

# ---- v246 🎧 실제 입력 장치 (routedDevice) ----
run_s = DG_KT[DG_KT.find('private fun runSession(s: Session) {'):]
check('DeepgramSpeech Callback — onInputDevice(name: String, type: Int) 기본 구현',
      'fun onInputDevice(name: String, type: Int) {}' in DG_KT and 'private const val ROUTED_DEVICE_MS = 500L' in DG_KT)
rd_i = DG_KT.find('private fun routedDeviceOf(')
rd = brace_block(DG_KT, rd_i) if rd_i >= 0 else ''
em_i = DG_KT.find('private fun emitInputDevice(')
em = brace_block(DG_KT, em_i) if em_i >= 0 else ''
check('routedDeviceOf — rec.routedDevice 의 productName · type (없으면 null) · emitInputDevice — Log.i "v246 routedDevice=… name=… type=…" + callback.onInputDevice(name, type)',
      'rec.routedDevice' in rd and 'd.productName' in rd and 'd.type' in rd
      and 'Log.i(TAG, "v246 routedDevice=$tag name=$name type=$type")' in em
      and 'callback.onInputDevice(name, type)' in em and 'val type = p?.second ?: -1' in em)
check('runSession — startRecording 뒤 emitInputDevice("start") · 루프 0.5초마다 "tick" · 프레임 0 대기 중에도 "idle" · reopen/micsource/phone 때도 보냄',
      'emitInputDevice(callback, rec, "start")' in DG_KT
      and 'emitInputDevice(callback, rec, "tick")' in DG_KT and 'emitInputDevice(callback, rec, "idle")' in DG_KT
      and 'emitInputDevice(callback, rec, "reopen")' in DG_KT and 'emitInputDevice(callback, rec, "micsource")' in DG_KT
      and 'emitInputDevice(callback, rec, "phone")' in DG_KT)
check('runSession — start 는 onMicSource 직후 · tick 은 LEVEL_EMIT_INTERVAL_MS 다음 (nowWall - lastRouteWall >= ROUTED_DEVICE_MS)',
      run_s.find('callback.onMicSource(if (micOnSco)') < run_s.find('emitInputDevice(callback, rec, "start")')
      and run_s.find('callback.onLevelDb(db, if (micOnSco)') < run_s.find('emitInputDevice(callback, rec, "tick")')
      and 'if (nowWall - lastRouteWall >= ROUTED_DEVICE_MS) {' in DG_KT
      and 'var lastRouteWall = 0L' in DG_KT)
check('MainActivity — onInputDevice → emit("micInputDev", "name" to name, "type" to type) · gen 가드',
      'override fun onInputDevice(name: String, type: Int) {' in MAIN_KT
      and 'emit("micInputDev", "name" to name, "type" to type)' in MAIN_KT)
mi = re.search(r'^    v246InputDev:\{(.*)\},$', html, re.M)
mk = re.search(r'^    v246InputUnknown:\{(.*)\},$', html, re.M)
mi_l = mi.group(0) if mi else ''
mk_l = mk.group(0) if mk else ''
check('JS i18n — v246InputDev 「입력: {n}」 · v246InputUnknown 「알 수 없음」 7개 국어 · 비한국어 한글 0건',
      all(("%s:" % lg) in mi_l for lg in LANGS) and all(("%s:" % lg) in mk_l for lg in LANGS)
      and "ko:'입력: {n}'" in mi_l and "ko:'알 수 없음'" in mk_l
      and not [s for s in re.findall(r"(?:en|ja|zh|th|vi|es):'([^']*)'", mi_l + mk_l) if HANGUL.search(s)])
check('JS v244WithMicSrc — v247: 마이크를 알면 micInputDev 전에도 항상 「· 입력: 이름」(이름 없으면 v246InputUnknown) 붙임 · v242ResetMicLevel 이 새 듣기 턴에 비움',
      "var v246MicInputDev = '', v246MicInputType = -1, v246MicInputSeen = false;" in MIC_JS
      and "function v247MicDevText(){" in MIC_JS
      and "var dev = v246MicInputDev || v215T('v246InputUnknown');" in MIC_JS
      and "return v215T('v246InputDev', { n: dev });" in MIC_JS
      and "return base + ' · ' + src + ' · ' + v247MicDevText();" in MIC_JS
      and "v246MicInputDev = ''; v246MicInputType = -1; v246MicInputSeen = false;" in MIC_JS
      and "function onInputDev(d){" in MIC_JS
      and "__jbOn('micInputDev', onInputDev)" in MIC_JS and "addEventListener('android:micInputDev'" in MIC_JS)

# ======================================================================
print('\n[④ quickjs — #aiSettingsBox 옮기기/돌려놓기 · S0/S1 문구]')
# ======================================================================
CONN_HARNESS = r'''
var __store = {};
var localStorage = {
  getItem: function(k){ return Object.prototype.hasOwnProperty.call(__store, k) ? __store[k] : null; },
  setItem: function(k, v){ __store[k] = String(v); },
  removeItem: function(k){ delete __store[k]; }
};
function v164T(k, d){ return (d == null) ? String(k) : d; }
function v164F(k, v, d){ return (d == null) ? String(k) : d; }
function toast(m){ __toasts.push(String(m)); }
var __toasts = [];
var AND = null;
var AI_PROXY_URL = 'https://june-bee-ai.example.workers.dev';

/* ---- 가짜 DOM 노드 (appendChild · insertBefore · nextSibling · classList) ---- */
function Node(id){
  var self = this;
  this.id = id || '';
  this.hidden = false;
  this.children = [];
  this.parentNode = null;
  this.textContent = '';
  this.value = '';
  this.title = '';
  this.placeholder = '';
  this.style = {};
  this._ev = {};
  this._attrs = {};
  this.classList = {
    _s: {},
    add: function(c){ self.classList._s[c] = true; },
    remove: function(c){ delete self.classList._s[c]; },
    toggle: function(c, on){ if(on === undefined) on = !self.classList._s[c]; if(on) self.classList._s[c] = true; else delete self.classList._s[c]; return !!on; },
    contains: function(c){ return !!self.classList._s[c]; }
  };
}
Object.defineProperty(Node.prototype, 'nextSibling', {
  get: function(){
    if(!this.parentNode) return null;
    var a = this.parentNode.children, k = a.indexOf(this);
    return (k >= 0 && k + 1 < a.length) ? a[k + 1] : null;
  }
});
Node.prototype.appendChild = function(n){
  if(n.parentNode) n.parentNode.removeChild(n);
  n.parentNode = this; this.children.push(n); return n;
};
Node.prototype.insertBefore = function(n, ref){
  if(n.parentNode) n.parentNode.removeChild(n);
  n.parentNode = this;
  var i = ref ? this.children.indexOf(ref) : -1;
  if(i < 0) this.children.push(n); else this.children.splice(i, 0, n);
  return n;
};
Node.prototype.removeChild = function(n){
  var k = this.children.indexOf(n);
  if(k >= 0) this.children.splice(k, 1);
  n.parentNode = null; return n;
};
Node.prototype.addEventListener = function(ev, fn){ (this._ev[ev] = this._ev[ev] || []).push(fn); };
Node.prototype.setAttribute = function(k, v){ this._attrs[k] = String(v); };
Node.prototype.getAttribute = function(k){ return this._attrs[k] === undefined ? null : this._attrs[k]; };
Node.prototype.focus = function(){};

/* ---- 장면: #aiModal .procard 안의 #aiSettingsBox · #aiConnectModal(#aiConnectCard > #aiConnectLegacy + #aiConnectHost) · #setModal ---- */
var __nodes = {};
function mk(id, hidden){ var n = new Node(id); n.hidden = !!hidden; __nodes[id] = n; return n; }
var procard = new Node('aiModalProcard');
var aiModal = mk('aiModal', true);
aiModal.appendChild(procard);
var box = mk('aiSettingsBox', true);          /* 처음엔 숨김 (여행 비서 첫 화면) */
procard.appendChild(box);
var setModal = mk('setModal', true);
var modal = mk('aiConnectModal', true);
var card = mk('aiConnectCard', false);
var legacy = mk('aiConnectLegacy', true);
var host = mk('aiConnectHost', true);
modal.appendChild(card); card.appendChild(legacy); card.appendChild(host);
function $(id){
  if(!__nodes[id]){ __nodes[id] = new Node(id); if(/Modal$/.test(id)) __nodes[id].hidden = true; }
  return __nodes[id];
}
var timers = [];
function setTimeout(fn, ms){ var id = timers.length + 1; timers.push({ id:id, fn:fn, ms:(ms === undefined ? 0 : ms) }); return id; }
function clearTimeout(id){ }
function __runTimers(){ var n = 0; while(timers.length && n < 20){ var j = timers.shift(); try{ j.fn(); }catch(e){} n++; } return n; }

var window = {};
var __initCalls = 0, __syncUi = 0, __syncAuto = 0;
window.ai238Init = function(){ __initCalls++; };
function syncAiProviderUi(){ __syncUi++; }
function aiSyncAutoStatus(){ __syncAuto++; }
var __out = {};
'''

CONN_TESTS = r'''
/* --- 처음: 상자는 여행 비서(#aiModal .procard) 안 · 숨김 · aiConnectBoxInModal() false --- */
__out.initInModal = window.aiConnectBoxInModal();
__out.initParent = box.parentNode === procard;

/* --- ⚙️ 설정(번역기) → 🔗 AI 연결: aiConnectOpen(true) --- */
setModal.hidden = false;
var o1 = aiConnectOpen(true);
__out.openRet = o1;
__out.openModalShown = modal.hidden === false;
__out.openSetModalHidden = setModal.hidden === true;
__out.openInHost = box.parentNode === host;
__out.openHostHidden = host.hidden;
__out.openLegacyHidden = legacy.hidden;
__out.openBoxShown = box.hidden === false;
__out.openProcardEmpty = procard.children.length === 0;
__out.openInModal = window.aiConnectBoxInModal();
__out.openInitCalls = __initCalls;
__out.openSyncUi = __syncUi;
__out.openSyncAuto = __syncAuto;

/* --- 닫기(설정으로 돌아가기): aiConnectClose(true) --- */
aiConnectClose(true);
__out.closeModalHidden = modal.hidden;
__out.closeBackInProcard = box.parentNode === procard && procard.children[0] === box;
__out.closeBoxHidden = box.hidden;
__out.closeHostHidden = host.hidden;
__out.closeLegacyShown = legacy.hidden === false;
__out.closeInModal = window.aiConnectBoxInModal();
__out.closeSetModalBack = setModal.hidden === false;

/* --- 두 번째: 여행 비서 설정이 열려 있는 상태(상자 hidden=false)에서 배너 버튼 → aiConnectOpen(false) --- */
setModal.hidden = true;
box.hidden = false;
var o2 = aiConnectOpen(false);
__out.open2Modal = modal.hidden === false && box.parentNode === host && box.hidden === false && host.hidden === false;
__out.open2HiddenFlagNotTouched = legacy.hidden;
aiConnectClose(false);
__out.close2Back = box.parentNode === procard && procard.children.length === 1;
__out.close2BoxHiddenRestored = box.hidden;                 /* 열기 전 상태(false) 그대로 복원 */
__out.close2LegacyShown = legacy.hidden === false;
__out.close2HostHidden = host.hidden === true;
__out.close2InModal = window.aiConnectBoxInModal();
__out.close2InitCalls = __initCalls;

/* --- 세 번째: 숨김 상태에서 다시 열고 닫기 (기본) --- */
box.hidden = true;
aiConnectOpen(false);
__out.thirdOpen = box.parentNode === host && box.hidden === false;
aiConnectClose(false);
__out.thirdClosed = box.parentNode === procard && procard.children[0] === box && box.hidden === true;

/* --- aiConnectOpen 이 없거나 망가진 DOM 이어도 예외 없이 동작 (host.appendChild 없음) --- */
var savedAppend = host.appendChild;
host.appendChild = undefined;
box.hidden = true; aiConnectOpen(false);
__out.noDomOpen = modal.hidden === false && box.parentNode === procard;
aiConnectClose(false);
host.appendChild = savedAppend;
__out.noDomClosed = modal.hidden === true && box.parentNode === procard;
JSON.stringify(__out);
'''

try:
    ctx = quickjs.Context()
    ctx.eval(CONN_HARNESS)
    ctx.eval(CONN_JS)
    o = json.loads(ctx.eval(CONN_TESTS))
    check('quickjs: 처음엔 #aiSettingsBox 가 #aiModal .procard 안 · 숨김 · aiConnectBoxInModal() false',
          o.get('initInModal') is False and o.get('initParent') is True)
    check('quickjs: aiConnectOpen(true) → 모달 열림 · setModal 숨김 · 상자가 #aiConnectHost 로 이동 · box/host 보임 · legacy 숨김 · procard 비움',
          o.get('openRet') is True and o.get('openModalShown') is True and o.get('openSetModalHidden') is True
          and o.get('openInHost') is True and o.get('openHostHidden') is False and o.get('openLegacyHidden') is True
          and o.get('openBoxShown') is True and o.get('openProcardEmpty') is True and o.get('openInModal') is True)
    check('quickjs: 열 때 ai238Init → syncAiProviderUi → aiSyncAutoStatus 한 번씩',
          o.get('openInitCalls') == 1 and o.get('openSyncUi') == 1 and o.get('openSyncAuto') == 1,
          str([o.get('openInitCalls'), o.get('openSyncUi'), o.get('openSyncAuto')]))
    check('quickjs: aiConnectClose(true) → 모달 닫힘 · 상자 제자리(#aiModal .procard[0]) · hidden=true 복원 · host 숨김 · legacy 다시 보임 · setModal 표시',
          o.get('closeModalHidden') is True and o.get('closeBackInProcard') is True and o.get('closeBoxHidden') is True
          and o.get('closeHostHidden') is True and o.get('closeLegacyShown') is True
          and o.get('closeInModal') is False and o.get('closeSetModalBack') is True)
    check('quickjs: 배너 버튼(aiConnectOpen(false)) — 여행 비서가 뒤에 열려 있어도 상자 이동·표시 · 닫으면 열기 전 상태(hidden=false) 그대로 복원',
          o.get('open2Modal') is True and o.get('open2HiddenFlagNotTouched') is True and o.get('close2Back') is True
          and o.get('close2BoxHiddenRestored') is False and o.get('close2LegacyShown') is True
          and o.get('close2HostHidden') is True and o.get('close2InModal') is False)
    check('quickjs: 다시 숨김 상태로 한 번 더 열고 닫아도 제자리 복귀 · init 은 2번째 호출까지',
          o.get('thirdOpen') is True and o.get('thirdClosed') is True and o.get('close2InitCalls') == 2,
          str(o.get('close2InitCalls')))
    check('quickjs: host.appendChild 가 없는 환경(구형 목 DOM)이어도 예외 없이 모달만 열고 닫는다',
          o.get('noDomOpen') is True and o.get('noDomClosed') is True)
except Exception as e:
    check('quickjs: v246 AI 연결 화면 이동 실행', False, str(e)[:300])

# ---- S0 / S1 문구 quickjs ----
MIC_HARNESS = r'''
var __now = 100000;
var Date = { now: function(){ return __now; } };
var __T = {
  v242MicLevel:{ko:'🎚️ 지금 마이크 소리: {db} dB'},
  v242MicWait:{ko:'🎚️ 지금 마이크 소리: …'},
  v242MicNoFrames:{ko:'🎚️ 지금 마이크 소리: — (소리가 안 들어와요)'},
  v243MicScoWait:{ko:'🎧 이어폰 마이크 연결 중… (마지막 {db} dB)'},
  v244MicSrcSco:{ko:'🎧 이어폰 마이크(SCO)'},
  v244MicSrcPhone:{ko:'📱 폰 마이크'},
  v245EarScoFail:{ko:'🎧 이어폰 마이크를 열지 못했어요 · 라우팅 실패(S1) — 잠시 뒤 다시 시도할게요'},
  v245PhoneWhileBtOnly:{ko:'📱 폰 마이크 — 📵 이어폰 마이크만 사용 ON 인데 폰 마이크로 들려요'},
  v246BtPermNeed:{ko:'🎧 블루투스 "근처 기기" 권한을 허용해 주세요'},
  v246InputDev:{ko:'입력: {n}'},
  v246InputUnknown:{ko:'알 수 없음'}
};
function v215T(k, vars){ var s = (__T[k] && __T[k].ko) || k; if(vars){ for(var p in vars){ s = s.split('{'+p+'}').join(String(vars[p])); } } return s; }
var __mkCls = function(){ var set={}; return { add:function(c){ set[c]=1; }, remove:function(c){ delete set[c]; }, contains:function(c){ return !!set[c]; } }; };
var __els = { v242MicLevel:{ textContent:'', classList:__mkCls() }, v221EarSheet:{ hidden:false } };
function v215El(id){ return __els[id] || null; }
var __ons = {};
var window = { __jbOn: function(ev, fn){ __ons[ev] = fn; return true; }, addEventListener:function(){} };
var __tms = { seq:0 };
function setInterval(fn, ms){ var id = ++__tms.seq; __tms[id] = { fn:fn, ms:ms, dead:false }; return id; }
function clearInterval(id){ if(__tms[id]) __tms[id].dead = true; }
var v221EarOn = true;
var __btOnly = false;
function v243BtOnlyOn(){ return __btOnly; }
function v239BtMicOn(){ return true; }
var __toasts = [];
function v215Toast(m){ __toasts.push(String(m)); }
var __out = {};
'''
MIC_TESTS = r'''
__now = 2000000;
__ons['micSource']({ src:'sco' });
__ons['micStatus']({ code:'S0' });
__out.s0Text = __els['v242MicLevel'].textContent;
__out.s0ToastN = __toasts.length;
__out.s0ToastMsg = __toasts.length ? __toasts[0] : '';
__ons['micStatus']({ code:'S0' });
__out.s0ToastThrottled = __toasts.length;
__ons['micLevelDb']({ db:-50.2, src:'sco' });
__out.afterDbText = __els['v242MicLevel'].textContent;
__out.s0ClearedByDb = v245MicStatus;
__ons['micStatus']({ code:'S0' });
__ons['micSource']({ src:'phone' });
__out.s0ClearedBySrc = v245MicStatus;
__ons['micStatus']({ code:'S0' });
__ons['micStatus']({ code:'' });
__out.s0ClearedByEmpty = v245MicStatus;
__now = 2003000;
__ons['micStatus']({ code:'S1' });
__out.s1Text = __els['v242MicLevel'].textContent;
__now = 2003100;
__ons['micStatus']({ code:'S0' });
__out.s0AfterS1Text = __els['v242MicLevel'].textContent;
__out.toastNAfter = __toasts.length;
__now = 2020000;
__ons['micStatus']({ code:'S0' });
__out.s0ToastAgain = __toasts.length;
JSON.stringify(__out);
'''
try:
    ctx2 = quickjs.Context()
    ctx2.eval(MIC_HARNESS)
    ctx2.eval(MIC_JS)
    mo = json.loads(ctx2.eval(MIC_TESTS))
    check('quickjs: micStatus S0 → dB 줄 「🎧 블루투스 "근처 기기" 권한을 허용해 주세요」 · 토스트 1번',
          mo.get('s0Text') == '🎧 블루투스 "근처 기기" 권한을 허용해 주세요'
          and mo.get('s0ToastN') == 1 and mo.get('s0ToastMsg') == mo.get('s0Text'), str(mo.get('s0Text')))
    check('quickjs: S0 토스트도 10초에 한 번 (같은 S0 이 또 와도 토스트 안 늘어남)', mo.get('s0ToastThrottled') == 1)
    check('quickjs: dB 가 들어오면 S0 지우고 dB 문구 (v247: · 입력: 알 수 없음) · micSource·빈 코드로도 지워진다',
          mo.get('afterDbText') == '🎚️ 지금 마이크 소리: -50 dB · 🎧 이어폰 마이크(SCO) · 입력: 알 수 없음'
          and mo.get('s0ClearedByDb') == '' and mo.get('s0ClearedBySrc') == '' and mo.get('s0ClearedByEmpty') == '',
          str(mo.get('afterDbText')))
    check('quickjs: S1 문구는 그대로 「🎧 이어폰 마이크를 열지 못했어요 · 라우팅 실패(S1) — 잠시 뒤 다시 시도할게요」',
          mo.get('s1Text') == '🎧 이어폰 마이크를 열지 못했어요 · 라우팅 실패(S1) — 잠시 뒤 다시 시도할게요', str(mo.get('s1Text')))
    check('quickjs: S1 뒤 S0 이 오면 S0 문구로 바뀐다 · 10초 안의 새 S0 은 토스트 안 함 · 10초가 지나면 S0 토스트 다시',
          mo.get('s0AfterS1Text') == '🎧 블루투스 "근처 기기" 권한을 허용해 주세요'
          and mo.get('toastNAfter') == 2 and mo.get('s0ToastAgain') == 3,
          str([mo.get('s0AfterS1Text'), mo.get('toastNAfter'), mo.get('s0ToastAgain')]))
except Exception as e:
    check('quickjs: v246 S0 마이크 상태 실행', False, str(e)[:300])

# ---- v246 실제 입력 장치 quickjs ----
DEV_TESTS = r'''
__now = 3000000;
__ons['micSource']({ src:'sco' });
__ons['micLevelDb']({ db:-90, src:'sco' });
__out.beforeDev = __els['v242MicLevel'].textContent;
__ons['micInputDev']({ name:'OPPO Enco Air2i', type:7, src:'sco' });
__out.withDev = __els['v242MicLevel'].textContent;
__out.devStored = [v246MicInputDev, v246MicInputType, v246MicInputSeen];
__ons['micInputDev']({ name:'', type:-1 });
__out.unknownDev = __els['v242MicLevel'].textContent;
__now = 3001000;
var r = v242ResetMicLevel();
__out.afterReset = __els['v242MicLevel'].textContent;
__out.resetSeen = v246MicInputSeen;
__ons['micLevelDb']({ db:-45, src:'phone' });
__out.noDevNoSuffix = __els['v242MicLevel'].textContent;
__ons['micInputDev']({ name:'폰 마이크', type:15 });
__out.phoneWithDev = __els['v242MicLevel'].textContent;
JSON.stringify(__out);
'''
try:
    ctx3 = quickjs.Context()
    ctx3.eval(MIC_HARNESS)
    ctx3.eval(MIC_JS)
    do = json.loads(ctx3.eval(DEV_TESTS))
    check('quickjs: micInputDev 전에도 마이크를 알면 입력 줄이 보인다 (v247) — 「🎚️ 지금 마이크 소리: -90 dB · 🎧 이어폰 마이크(SCO) · 입력: 알 수 없음」',
          do.get('beforeDev') == '🎚️ 지금 마이크 소리: -90 dB · 🎧 이어폰 마이크(SCO) · 입력: 알 수 없음', str(do.get('beforeDev')))
    check('quickjs: micInputDev(OPPO Enco Air2i, 7) → 「🎚️ 지금 마이크 소리: -90 dB · 🎧 이어폰 마이크(SCO) · 입력: OPPO Enco Air2i」',
          do.get('withDev') == '🎚️ 지금 마이크 소리: -90 dB · 🎧 이어폰 마이크(SCO) · 입력: OPPO Enco Air2i'
          and do.get('devStored') == ['OPPO Enco Air2i', 7, True], str(do.get('withDev')))
    check('quickjs: 장치 이름이 없으면(null) 「· 입력: 알 수 없음」',
          do.get('unknownDev') == '🎚️ 지금 마이크 소리: -90 dB · 🎧 이어폰 마이크(SCO) · 입력: 알 수 없음', str(do.get('unknownDev')))
    check('quickjs: 새 듣기 턴(v242ResetMicLevel)은 장치 정보를 비운다 · 다음 턴에도 장치 이름 전에는 「입력: 알 수 없음」, 받으면 폰 마이크 줄에 붙는다',
          do.get('resetSeen') is False and do.get('noDevNoSuffix') == '🎚️ 지금 마이크 소리: -45 dB · 📱 폰 마이크 · 입력: 알 수 없음'
          and do.get('phoneWithDev') == '🎚️ 지금 마이크 소리: -45 dB · 📱 폰 마이크 · 입력: 폰 마이크',
          str([do.get('noDevNoSuffix'), do.get('phoneWithDev')]))
except Exception as e:
    check('quickjs: v246 입력 장치 표시 실행', False, str(e)[:300])


# ======================================================================
print('\n[⑤ v285 보충 — 「어떻게 시작할까요?」 [취소] / [확인] 두 버튼 · 취소는 모달 자체를 닫는다]')
# ======================================================================
kp = cut('<div id="ai238KeyPane" hidden>', '<div id="aiConnStatus"', aibox)
check('v285 — #ai238KeyPane 안에 [취소] #ai238GetKeyCancel · v299 [받기] #ai238GetKeyBtn 두 버튼이 나란히 (v283firstBtns · 옛 주황 단일 버튼 제거)',
      'class="ai238getBtns v283firstBtns"' in kp
      and 'id="ai238GetKeyCancel" class="v283firstCancel">취소</button>' in kp
      and 'id="ai238GetKeyBtn" class="v283firstOk">받기</button>' in kp
      and kp.find('id="ai238GetKeyCancel"') < kp.find('id="ai238GetKeyBtn"')
      and '🔗 구글 무료 키 받으러 가기 (1분)</button>' not in kp
      and 'class="ai238get"' not in kp)
check('v285 — CSS #ai238GetKeyBtn/#ai238GetKeyCancel 두 버튼(.ai238getBtns flex · v283firstOk/Cancel) · 주황 버튼 배경/최소높이 유지',
      '.ai238getBtns{display:flex;gap:10px;align-items:stretch;margin:0 0 8px}' in html
      and '#ai238GetKeyBtn{display:inline-flex' in html and '#ai238GetKeyCancel{display:inline-flex' in html
      and '#ai238GetKeyBtn:active,#ai238GetKeyCancel:active{filter:brightness(.95)}' in html)
for key, ko in [('ai238Cancel', '취소'), ('ai238Ok', '확인')]:
    m = re.search(r'\n    %s:\{([^\n]*)\},' % key, html)
    row = m.group(0) if m else ''
    vals = re.findall(r"(ko|en|ja|zh|th|vi|es):'([^']*)'", row)
    dvals = dict(vals)
    check('v285 — V238_I18N %s 7개 국어 · ko=%s · 비한국어 한글 0' % (key, ko),
          len(vals) == 7 and dvals.get('ko') == ko and not [v for k2, v in vals if k2 != 'ko' and HANGUL.search(v)], row[:120])
apply238 = cut('window.ai238ApplyLang = function(){', '};', html)
check('v285 — ai238ApplyLang: 취소 버튼은 ai238Cancel · v299 받기 버튼은 ai286Get(받기/Get/取得/获取/รับ/Nhận/Obtener) 로 갱신',
      "setText('ai238GetKeyCancel', tr('ai238Cancel'));" in apply238
      and "setText('ai238GetKeyBtn', tr('ai286Get'));" in apply238
      and "ai286Get:{ko:'받기', en:'Get', ja:'取得', zh:'获取', th:'รับ', vi:'Nhận', es:'Obtener'}" in html)
check('v285 — wire238: [취소] 클릭 → ai238Cancel() · [확인] 클릭 → openKeyPage238() (구글 AI Studio 무료 키 페이지)',
      "on('ai238GetKeyCancel', 'click', function(){ ai238Cancel(); });" in html
      and "on('ai238GetKeyBtn', 'click', function(){ openKeyPage238(); });" in html
      and "var url = 'https://aistudio.google.com/app/apikey';" in func_src(html, 'openKeyPage238'))
check('v285 — aiConnectClose · aiShowMain · aiConnectOpen 브리지를 window 에 노출(마지막 스크립트 v238 의 ai238Cancel 이 모달을 닫을 수 있게)',
      "window.aiConnectBoxInModal = aiConnectBoxInModal; window.aiConnectOpen = aiConnectOpen; window.aiConnectClose = aiConnectClose; window.aiShowMain = aiShowMain;" in html
      and 'window.aiConnectClose = aiConnectClose;' in html)
check('v285 — aiConnectBoxInModal 이면 window.aiConnectClose(true) 로 모달을 닫고, 없으면 DOM 으로 aiConnectModal.hidden=true · aiConnectHost.hidden=true · aiConnectLegacy.hidden=false',
      "if(typeof window.aiConnectClose === 'function'){ window.aiConnectClose(true); return true; }" in html
      and "aiConnectModal'); if(mc) mc.hidden = true;" in html
      and "aiConnectHost'); if(host) host.hidden = true;" in html
      and "aiConnectLegacy'); if(leg) leg.hidden = false;" in html
      and "window.aiShowMain" in html and 'function ai238Cancel()' in html)
try:
    C_H = r'''
var window = {};
var __els = {};
function El(id, hidden){ return { id:id, hidden:!!hidden }; }
function gid(id){ return __els[id] || null; }
var __calls = [];
function resetEls(modalHidden, hostHidden, legHidden, boxHidden){
  __els = { aiConnectModal:El('aiConnectModal', modalHidden), aiConnectHost:El('aiConnectHost', hostHidden),
    aiConnectLegacy:El('aiConnectLegacy', legHidden), aiSettingsBox:El('aiSettingsBox', boxHidden),
    aiMainBox:El('aiMainBox', true), aiSetupHint:El('aiSetupHint', true) };
}
var out = {};
/* A. #aiConnectModal 안 — 브리지 있음 → aiConnectClose(true) 호출 */
resetEls(false, false, true, false);
window.aiConnectBoxInModal = function(){ return true; };
window.aiConnectClose = function(restore){ __calls.push('close:' + restore); return true; };
out.a = ai238Cancel();
out.aCalls = __calls.join(',');
/* B. #aiConnectModal 안 — 브리지 없음 → DOM 으로 모달 자체를 닫는다 */
resetEls(false, false, true, false);
window.aiConnectBoxInModal = function(){ return true; };
delete window.aiConnectClose;
out.b = ai238Cancel();
out.bModal = __els.aiConnectModal.hidden; out.bHost = __els.aiConnectHost.hidden; out.bLeg = __els.aiConnectLegacy.hidden; out.bBox = __els.aiSettingsBox.hidden;
/* C. #aiModal 안 설정 화면 — aiShowMain() 호출 */
resetEls(false, true, false, false);
window.aiConnectBoxInModal = function(){ return false; };
window.aiShowMain = function(){ __calls.push('showmain'); __els.aiSettingsBox.hidden = true; __els.aiMainBox.hidden = false; return true; };
out.c = ai238Cancel(); out.cCalls = __calls.join(','); out.cBox = __els.aiSettingsBox.hidden; out.cMain = __els.aiMainBox.hidden;
JSON.stringify(out);
'''
    CANCEL_SRC = func_src(html, 'ai238Cancel')
    ctxc = quickjs.Context()
    ctxc.eval(C_H + '\n' + CANCEL_SRC)
    co = json.loads(ctxc.eval('JSON.stringify(out)'))
    check('quickjs: ai238Cancel — #aiConnectModal 안(브리지) → aiConnectClose(true)',
          co.get('a') is True and co.get('aCalls') == 'close:true', str(co.get('aCalls')))
    check('quickjs: ai238Cancel — 브리지 없어도 aiConnectModal/host/box 숨김 · legacy 복원 (모달 자체가 닫힌다)',
          co.get('b') is True and co.get('bModal') is True and co.get('bHost') is True and co.get('bLeg') is False and co.get('bBox') is True,
          str([co.get('bModal'), co.get('bHost'), co.get('bLeg'), co.get('bBox')]))
    check('quickjs: ai238Cancel — #aiModal 안 설정 화면이면 aiShowMain() 호출로 화면을 닫는다',
          co.get('c') is True and 'showmain' in str(co.get('cCalls')) and co.get('cBox') is True and co.get('cMain') is False,
          str([co.get('cCalls'), co.get('cBox'), co.get('cMain')]))
except Exception as e:
    check('quickjs: v285 ai238Cancel 실행', False, str(e)[:300])

# ======================================================================
print('\n결과: %d개 검사 중 %d개 실패' % (checks[0], len(fails)))
if fails:
    print('FAILED: ' + ', '.join(fails))
    sys.exit(1)
print('ALL PASS')
