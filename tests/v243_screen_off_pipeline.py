# -*- coding: utf-8 -*-
"""v243 검사 — 📴 화면 꺼짐 이어폰 번역 파이프라인 · 🔋 배터리 절전 제외 버튼 · 📵 이어폰 마이크만 사용 · 🎧 SCO 자동 증폭(AGC)
                · 🧰 맨 아래 줄 4버튼 균일 · 💎 Pro 업그레이드 맨 위 줄 🚕 택시 옆 · 🌤️/🆘 위 격자 원과 같은 크기 · 부채꼴 퀵 메뉴 v234 이전 그대로

준 제보(2026-12-19 ~22:12, 이어폰 모드 + 화면 꺼짐): "아, 목소리 인식이 아니라 프로그램이 안 돌아가는 것 같아.
폰을 화면을 다시 켜면 얘기했던 목소리가 변한 번역이 돼."
  → 화면이 꺼지면 WebView 가 JS 타이머를 얼려 220ms 문장 마감 디바운스·다음 듣기 예약이 화면을 켤 때까지 멈춤.
  고침: v243Hidden() — 화면이 숨겨져 있으면 r.onresult 확정은 즉시 v221EarCommit, v221EarKick 은 타이머 대신 v243EarKickNow 로 바로 듣기,
        visibilitychange 때 pending·예약된 다음 듣기를 바로 당김 · Kotlin 이 1.5초마다 window.jb243EarPulse() (EARPHONE_PULSE_MS · v243EarPulse)
준 추가 요청:
  · 🔋 배터리 절전 제외 설정 열기 버튼 (#v243BattBtn → openBatteryOptimizationSettings · isIgnoringBatteryOptimizations)
  · 📵 이어폰 마이크만 사용 (#v243BtOnlyChk · jb243_ear_bt_only_v1) — SCO 3초 무음이어도 폰 마이크로 안 넘어감 (onScoSilentBlocked · 코드 S3)
  · 🎧 SCO 입력이 3.2배 증폭 뒤에도 -70~-50dB (녹화: -75~-88dB, 띄엄띄엄) 로 너무 작아 인식이 안 됨 → AGC(자동 증폭) + 소음 바닥 기준 scoHeard
     + 설정 창 dB 표시가 꺼졌다 켜졌다 하지 않게 5초까지 「연결 중」
  · 🧰 맨 아래 줄 카메라·낙서장·녹음기·전체 도구 4버튼 균일·컴팩트 (height 고정 · 같은 글씨 크기 · nowrap)
  · 💎 Pro 업그레이드 알약을 맨 위 줄 🚕 택시 옆으로 (.v240probar 줄 제거)
  · 🌤️ 여행 비서 맨 아래 🌤️·🆘 도 위 4열 격자 원과 같은 크기 (78px/36px · ≤380px 70px/34px)
  · 🪭 부채꼴 퀵 메뉴 = v234 이전(ebdafcc^) 그대로 · 순서(index)까지 동일

  python3 tests/v243_screen_off_pipeline.py [index.html 경로]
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
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets', 'index.html')
GRADLE = os.path.join(ROOT, 'android', 'app', 'build.gradle.kts')
GRADLE_TXT = open(GRADLE, encoding='utf-8').read() if os.path.exists(GRADLE) else ''
JAVA = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice')
MAIN_KT = open(os.path.join(JAVA, 'MainActivity.kt'), encoding='utf-8').read()
DG_KT = open(os.path.join(JAVA, 'DeepgramSpeech.kt'), encoding='utf-8').read()

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uac00-\ud7af]')
fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-98s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-98s %s' % (name, detail))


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
            k += 1
            continue
        if in_blk:
            if c == '*' and n == '/':
                in_blk = False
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
            in_blk = True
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


def func_src(src, name):
    i = src.find('function ' + name + '(')
    return brace_from(src, i) if i >= 0 else ''


def kt_fun(src, name):
    i = src.find('fun ' + name + '(')
    return brace_from(src, i) if i >= 0 else ''


def cut(a, b, src=None, start=0):
    src = html if src is None else src
    i = src.find(a, start)
    if i < 0:
        return ''
    j = src.find(b, i + len(a))
    return src[i:j] if j >= 0 else src[i:]


def nocomment(s):
    return re.sub(r'/\*.*?\*/', '', s, flags=re.S).replace('\n', ' ').replace('  ', ' ')


print('v243 화면 꺼짐 파이프라인 · 배터리 절전 제외 · SCO 자동 증폭 · UI 정리 검사 —', path)

# ======================================================================
print('\n[① 버전 · 공지 · i18n · esprima · assets]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 247', vc is not None and int(vc.group(1)) == 247, vc.group(1) if vc else '')
check('gradle versionName 1.0.47', vn is not None and vn.group(1) == '1.0.47', vn.group(1) if vn else '')
check('푸터 1.0.47', '<div class="footver">June bee Version 1.0.47</div>' in html)
check('여행비서 버전 표기 1.0.47', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.47<', html) is not None)
check('appVersion 7개 국어 = 1.0.47 · 1.0.47 정확히 9군데',
      re.search(r"appVersion:\{ko:'June bee Version 1\.0\.47'[^}]*es:'June bee Version 1\.0\.47'\}", html) is not None
      and html.count('1.0.47') == 9, str(html.count('1.0.47')))
cards = re.findall(r'✨ June bee v243 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v243 공지 카드 7개 국어 · 비한국어 6장 한글 0건',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)], str(len(cards)))
check("v243 공지가 각 언어 맨 위 (v242 카드보다 앞 · lang:'<div class=\"ncard\">…v243)",
      html.count('✨ June bee v243 ') == 7
      and html.find('✨ June bee v243 ') < html.find('✨ June bee v242 ')
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v247 " % lg) in html for lg in LANGS))
ko_card = cards[0] if cards else ''
check('v243 공지 한국어 — 화면 꺼짐 바로 번역 · 배터리 절전 제외 · 맨 아래 줄 4버튼 · Pro 업그레이드 택시 옆 · 🌤️·🆘 같은 크기 · 부채꼴 v234 이전 복원 · 이어폰 마이크만 사용 · SCO 자동 증폭 · dB 연결 중',
      all(k in ko_card for k in ['화면이 꺼져', '바로 번역', '배터리 절전 제외', '맨 아래 줄', 'Pro 업그레이드', '탑시 옆'.replace('탑', '택'), '🌤️', '같은 크기', '부채꼴 퀵 메뉴는 v234 이전', '이어폰 마이크만 사용', '자동 증폭', '연결 중']),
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
print('\n[② 📴 화면 꺼짐 이어폰 파이프라인 — JS · Kotlin 펄스]')
# ======================================================================
hid = func_src(html, 'v243Hidden')
check('v243Hidden — document.hidden === true 또는 visibilityState === \'hidden\' 이면 true (다른 때는 false)',
      "if(document.hidden === true) return true;" in hid
      and "if(typeof document.visibilityState === 'string' && document.visibilityState === 'hidden') return true;" in hid
      and 'return false;' in hid)
kick_src = func_src(html, 'v221EarKick')
check('v221EarKick — v237 통화 일시정지 가드 그대로 · 숨김이면 타이머 없이 v243EarKickNow · 보이면 setTimeout(v221EarListen) 유지',
      'if(v237EarPausedByCall) return false;' in kick_src
      and 'if(v243Hidden() && v243EarKickNow()) return true;' in kick_src
      and kick_src.find('v243Hidden() && v243EarKickNow()') < kick_src.find('v221EarRestartTimer = setTimeout(')
      and 'v221EarListen();' in kick_src)
kn = func_src(html, 'v243EarKickNow')
check('v243EarKickNow — 이어폰 ON·듣는 중·recog·통화중·speaking 이면 false · 재궤 상한 2 · 120ms 직접킥 새법 · v221EarListen 호출',
      'if(!v221EarOn || v221EarListening || v221EarRecog || v237EarPausedByCall) return false;' in kn
      and 'if(speakNow) return false;' in kn and 'if(v243EarKickDepth >= 2) return false;' in kn
      and 'now - v243LastDirectKickAt < 120' in kn and 'v221EarListen();' in kn)
listen_src = func_src(html, 'v221EarListen')
check('v221EarListen r.onresult 확정 — 화면 꺼짐이면 220ms 디바운스 없이 즉시 v221EarCommit(txH) · 보이면 setTimeout(220) 유지',
      'if(v243Hidden()){\n          var txH = v221EarPending.trim(); v221EarPending = \'\';\n          if(txH) v221EarCommit(txH);' in listen_src
      and '}, 220);' in listen_src
      and listen_src.find('if(v243Hidden()){') < listen_src.find('}, 220);'))
check('r.onresult 확정 — 타이머를 비우고(v221EarTimer = null) 숨김·보임 둘 다에서 pending 을 비운 뒤 commit',
      'v221EarTimer = null;\n        /* v243 📴 화면 꺼짐: 220ms 디바운스 타이머가 얼어' in listen_src)
vis = func_src(html, 'v243OnVisibility')
check('v243OnVisibility — 숨겨질 때 pending 있으면 타이머 비우고 바로 v221EarCommit · 예약된 v221EarRestartTimer 있으면 비우고 v243EarKickNow',
      'if(!v243Hidden()) return false;' in vis and 'if(!v221EarOn) return false;' in vis
      and 'v221EarCommit(tx);' in vis and 'v243EarKickNow();' in vis)
check("visibilitychange 리스너 등록 — document.addEventListener('visibilitychange', v243OnVisibility)",
      "document.addEventListener('visibilitychange', v243OnVisibility)" in html)
pulse = func_src(html, 'v243EarPulse')
check('v243EarPulse — OFF/통화중 false · pending 있으면 타이머 비우고 v221EarCommit · speaking 이면 V243_SPEAK_STUCK_MS(30초) 넘게 남았을 때만 풀어서 kick · 듣는 중이면 false · 보일 때 예약 타이머 있으면 기다림 · 아니면 v221EarListen',
      'if(!v221EarOn) return false;' in pulse and 'if(v237EarPausedByCall) return false;' in pulse
      and 'v221EarCommit(tx);' in pulse
      and 'V243_SPEAK_STUCK_MS' in pulse and 'v221SetSpeaking(false);' in pulse
      and 'if(!v243Hidden() && v221EarRestartTimer) return false;' in pulse
      and 'return !!v221EarListen();' in pulse)
check('v221SetSpeaking — speaking 시각(v243SpeakingAt) 기록 · V243_SPEAK_STUCK_MS = 30000',
      'v243SpeakingAt = v ? Date.now() : 0;' in func_src(html, 'v221SetSpeaking')
      and 'var V243_SPEAK_STUCK_MS = 30000;' in html)
check('공개 훅 — window.jb243EarPulse = v243EarPulse · window.jb243EarPulse / hidden / kickNow / onVisibility / battery / btOnly',
      'window.jb243EarPulse = v243EarPulse;' in html
      and 'earPulse: v243EarPulse, hidden: v243Hidden, kickNow: v243EarKickNow, onVisibility: v243OnVisibility,' in html
      and 'btOnlyKey: function(){ return V243_LS_EAR_BT_ONLY; }, btOnlyOn: v243BtOnlyOn, setBtOnly: v243SetBtOnly,' in html)
check('Kotlin — EARPHONE_PULSE_MS 1500L · earPulseRunnable 이 1.5초마다 evaluateJavascript(window.jb243EarPulse) · start/stopEarphonePulse',
      'const val EARPHONE_PULSE_MS = 1500L' in MAIN_KT
      and 'private val earPulseRunnable = object : Runnable {' in MAIN_KT
      and '"try{window.jb243EarPulse&&window.jb243EarPulse()}catch(e){}"' in MAIN_KT
      and 'if (earphoneMode && earPulseOn) ui.postDelayed(this, EARPHONE_PULSE_MS)' in MAIN_KT
      and 'private fun startEarphonePulse() {' in MAIN_KT and 'private fun stopEarphonePulse() {' in MAIN_KT)
setem = cut('fun setEarphoneMode(on: Boolean, optsJson: String)', 'fun setEarphoneLangs', MAIN_KT)
check('setEarphoneMode — 켜면 startEarphonePulse() · 끄면 stopEarphonePulse() · onDestroy 에서 stopEarphonePulse()',
      'if (on) startEarphonePulse() else stopEarphonePulse()' in setem
      and 'stopEarphonePulse()                                 // v243 📴 화면 꺼짐 펄스 정리' in MAIN_KT)

# ======================================================================
print('\n[③ 🔋 배터리 절전 제외 버튼]')
# ======================================================================
sheet = cut('<div id="v221EarSheet" hidden>', '<!-- ==== v163', html)
check('시트 HTML — #v243BattBox(#v243BattBtn · #v243BattState · #v243BattHint) 가 #v228EarSupportNote 바로 아래 · #v221EarOutLabel 보다 앞',
      'id="v243BattBox"' in sheet and 'id="v243BattBtn"' in sheet and 'id="v243BattState"' in sheet and 'id="v243BattHint"' in sheet
      and sheet.find('id="v228EarSupportNote"') < sheet.find('id="v243BattBox"') < sheet.find('id="v221EarOutLabel"')
      and '🔋 배터리 절전 제외 설정 열기' in sheet)
check('CSS — #v243BattBox · #v243BattBtn · #v243BattState(.v243on) · #v243BattHint',
      '#v243BattBox{' in html and '#v243BattBtn{' in html and '#v243BattState{' in html
      and '#v243BattState.v243on{' in html and '#v243BattHint{' in html)
ob = func_src(html, 'v243OpenBattery')
check('v243OpenBattery — AND.openBatteryOptimizationSettings() 호출 · 실패면 v243BattNoApp 토스트 · v243BatteryIgnoring 은 AND.isIgnoringBatteryOptimizations() 로 on/off/unknown',
      "typeof AND.openBatteryOptimizationSettings === 'function'" in ob and 'AND.openBatteryOptimizationSettings()' in ob
      and "v215T('v243BattNoApp')" in ob
      and "typeof AND.isIgnoringBatteryOptimizations === 'function'" in func_src(html, 'v243BatteryIgnoring')
      and "'on' : 'off'" in func_src(html, 'v243BatteryIgnoring'))
check('Native.openBatteryOptimizationSettings / Native.isIgnoringBatteryOptimizations 래퍼 (1번 스크립트)',
      'Native.openBatteryOptimizationSettings = function(){ try{ return !!B.openBatteryOptimizationSettings(); }' in html
      and 'Native.isIgnoringBatteryOptimizations = function(){ try{ return !!B.isIgnoringBatteryOptimizations(); }' in html)
check("배선 — on('v243BattBtn', 'click', v243OpenBattery) · 시트 열 때 v243PaintBattery · v221PaintEar · 반영 표시",
      "on('v243BattBtn', 'click', v243OpenBattery);" in html
      and 'try{ v243PaintBattery(); }catch(eB243){} try{ v243PaintBtOnly(); v243SyncNativeBtOnly(); }catch(eB243o){} v237SyncNativeTune(); return true; }' in cut('function v221EarSheetOpen(){', '\n', html)
      and 'try{ v243PaintBattery(); }catch(eB243){}   // v243 🔋' in html)
openbat = kt_fun(MAIN_KT, 'openBatteryOptimizationSettings')
check('MainActivity JsBridge openBatteryOptimizationSettings() — @JavascriptInterface · ACTION_IGNORE_BATTERY_OPTIMIZATION_SETTINGS · 실패 시 ACTION_APPLICATION_DETAILS_SETTINGS(package:…)',
      '@JavascriptInterface\n        fun openBatteryOptimizationSettings(): Boolean {' in MAIN_KT
      and 'Settings.ACTION_IGNORE_BATTERY_OPTIMIZATION_SETTINGS' in openbat
      and 'Settings.ACTION_APPLICATION_DETAILS_SETTINGS, Uri.parse("package:$packageName")' in openbat)
isig = kt_fun(MAIN_KT, 'isIgnoringBatteryOptimizations')
check('MainActivity JsBridge isIgnoringBatteryOptimizations() — PowerManager.isIgnoringBatteryOptimizations(packageName) · Android 6.0 미만은 true · import android.os.PowerManager',
      '@JavascriptInterface\n        fun isIgnoringBatteryOptimizations(): Boolean {' in MAIN_KT
      and 'pm?.isIgnoringBatteryOptimizations(packageName)' in isig and 'Build.VERSION_CODES.M' in isig
      and 'import android.os.PowerManager' in MAIN_KT)
check('onResume — window.jb243BattPaint (배터리 설정에서 돌아오면 지금 상태를 다시 그린다)',
      'window.jb243BattPaint&&window.jb243BattPaint()' in MAIN_KT and 'window.jb243BattPaint = v243PaintBattery;' in html)

I18N = html[html.find('  var V215_I18N = {'):]
I18N = I18N[:I18N.find('\n  };')]


def i18n_check(key, need_ph=None):
    m = re.search(r'\n    ' + key + r':\{([^\n]*)\},?[ \t]*(?=\n)', I18N)
    bad = []
    if not m:
        bad.append('missing')
    else:
        for lg in LANGS:
            mm = re.search(r"(?:^|[,{ ])%s:'((?:[^'\\]|\\.)*)'" % lg, m.group(1))
            if not mm or not mm.group(1).strip():
                bad.append(lg)
            elif lg != 'ko' and HANGUL.search(mm.group(1)):
                bad.append(lg + ':hangul')
        if need_ph and need_ph not in m.group(1):
            bad.append('no-' + need_ph)
    check('%s i18n 7개 국어%s' % (key, ' · %s 자리표시' % need_ph if need_ph else ''), not bad, str(bad))


for key in ['v243BattBtn', 'v243BattStateOn', 'v243BattStateOff', 'v243BattStateUnknown', 'v243BattHint', 'v243BattNoApp',
            'v243BtOnly', 'v243BtOnlyHint', 'v243BtOnlyOnToast', 'v243BtOnlyOffToast', 'v243BtOnlyToast']:
    i18n_check(key)
i18n_check('v243MicScoWait', '{db}')

# ======================================================================
print('\n[④ 📵 이어폰 마이크만 사용 · 🎧 SCO 자동 증폭(AGC) · dB 연결 중]')
# ======================================================================
check('시트 HTML — 「🎧 이어폰 마이크로 듣기」 #v239BtMicHint 바로 아래 #v243BtOnlyChk · 라벨/힌트 · 기본 미체크 (기본 OFF)',
      'id="v239BtMicHint"' in sheet and 'id="v243BtOnlyChk"' in sheet
      and sheet.find('id="v239BtMicHint"') < sheet.find('id="v243BtOnlyChk"') < sheet.find('id="v242MicLevel"')
      and '<input type="checkbox" id="v243BtOnlyChk">' in sheet
      and '📵 이어폰 마이크만 사용 (폰 마이크로 안 넘어감)' in sheet
      and 'id="v243BtOnlyLab"' in sheet and 'id="v243BtOnlyHint"' in sheet)
check("저장 키 — V243_LS_EAR_BT_ONLY 'jb243_ear_bt_only_v1' · v243BtOnlyOn 은 === '1' 만 true (기본 OFF)",
      "var V243_LS_EAR_BT_ONLY = 'jb243_ear_bt_only_v1';" in html
      and "try{ return v221LsGet(V243_LS_EAR_BT_ONLY) === '1'; }catch(e){ return false; }" in func_src(html, 'v243BtOnlyOn'))
check('v243SetBtOnly — 저장·AND.setEarphoneBtOnly 동기화·다시 그리기·토스트(On/Off) · Native.setEarphoneBtOnly 래퍼 · 배선·초기 반영·시트 열기 반영',
      "v221LsSet(V243_LS_EAR_BT_ONLY, on ? '1' : '0')" in func_src(html, 'v243SetBtOnly')
      and "AND.setEarphoneBtOnly(on)" in func_src(html, 'v243SyncNativeBtOnly')
      and "Native.setEarphoneBtOnly = function(on){\n    try { if(B && typeof B.setEarphoneBtOnly === 'function') return !!B.setEarphoneBtOnly(!!on); } catch(e){}\n    return false;\n  };" in html
      and "on('v243BtOnlyChk', 'change', v243OnBtOnlyChange);" in html
      and 'try{ v243PaintBtOnly(); v243SyncNativeBtOnly(); }catch(eB243w){}' in html
      and 'try{ v243PaintBtOnly(); v243SyncNativeBtOnly(); }catch(eB243o){}' in html)
check('scoBlocked 이벤트 배선 — window.__jbOn(\'scoBlocked\') / android:scoBlocked 폴백 → v243ScoBlockedNotice (1분에 한 번 토스트)',
      "window.__jbOn('scoBlocked', onBlk)" in html and "android:scoBlocked" in html
      and "now - v243ScoBlockedAt < 60000" in func_src(html, 'v243ScoBlockedNotice'))
check('MainActivity — earphoneBtOnly 필드 · @JavascriptInterface setEarphoneBtOnly(on) · startDeepgram 에서 ds.setEarphoneBtOnly(earphoneBtOnly) · onScoSilentBlocked → emit("scoBlocked", "S3")',
      '@Volatile private var earphoneBtOnly = false' in MAIN_KT
      and '@JavascriptInterface\n        fun setEarphoneBtOnly(on: Boolean): Boolean {' in MAIN_KT
      and 'try { ds.setEarphoneBtOnly(earphoneBtOnly) } catch (t: Throwable) { }' in MAIN_KT
      and 'override fun onScoSilentBlocked() {' in MAIN_KT and 'emit("scoBlocked", "code" to "S3")' in MAIN_KT)
check('DeepgramSpeech — setEarphoneBtOnly(on) · Callback.onScoSilentBlocked 기본 구현 · scoWallClockTick: 3초 무음이면 earBtOnlyOn 이면 onScoSilentBlocked() 만(폰 마이크 교체 없음) · 아니면 v242대로 scoFallbackToPhone()',
      'fun setEarphoneBtOnly(on: Boolean) {' in DG_KT and 'earBtOnlyOn = on' in DG_KT
      and 'fun onScoSilentBlocked() {}' in DG_KT)
tick = kt_fun(DG_KT, 'scoWallClockTick')
check('scoWallClockTick — earBtOnlyOn 이면 callback.onScoSilentBlocked() · scoFallbackToPhone() 는 else 가지만 · 1.2초 MIC 소스 재시도는 그대로',
      'if (earBtOnlyOn) {' in tick and 'callback.onScoSilentBlocked()' in tick
      and re.search(r'else \{\s*scoFallbackToPhone\(\)\s*\}', tick) is not None
      and 'wall >= SCO_SOURCE_RETRY_MS && !scoRetried' in tick)

check('AGC 상수 — SCO_AGC_TARGET_DB -20 · SCO_AGC_NOISE_CAP_DB -52 · SCO_AGC_SPEECH_MARGIN_DB 12 · SCO_AGC_MAX_GAIN 64.0f · ATTACK 0.25f · RELEASE 0.03f · NOISE_RISE 0.01',
      'private const val SCO_AGC_TARGET_DB = -20.0' in DG_KT
      and 'private const val SCO_AGC_NOISE_CAP_DB = -52.0' in DG_KT
      and 'private const val SCO_AGC_SPEECH_MARGIN_DB = 12.0' in DG_KT
      and 'private const val SCO_AGC_MAX_GAIN = 64.0f' in DG_KT
      and 'private const val SCO_AGC_ATTACK = 0.25f' in DG_KT
      and 'private const val SCO_AGC_RELEASE = 0.03f' in DG_KT
      and 'private const val SCO_AGC_NOISE_RISE = 0.01' in DG_KT
      and 'import kotlin.math.pow' in DG_KT)
run = kt_fun(DG_KT, 'runSession')
check('runSession — btInput 이면 기본 증폭 뒤 AGC: dbIn = frameDb(copy) · scoNoiseDb 추적 · scoHeardNow = dbIn > SCO_HEARD_DB && (dbIn - scoNoiseDb) >= SCO_AGC_SPEECH_MARGIN_DB · goalDb(말=-20 / 바닥=-52) · want = 10^((goal-db)/20).coerceIn(1, 64) · attack/release · applyBluetoothGain(copy, scoAgcGain)',
      'val dbIn = frameDb(copy)' in run
      and 'if (dbIn < scoNoiseDb) scoNoiseDb = dbIn else scoNoiseDb += (dbIn - scoNoiseDb) * SCO_AGC_NOISE_RISE' in run
      and 'scoHeardNow = (dbIn > SCO_HEARD_DB && (dbIn - scoNoiseDb) >= SCO_AGC_SPEECH_MARGIN_DB)' in run
      and 'val goalDb = if (scoHeardNow) SCO_AGC_TARGET_DB else SCO_AGC_NOISE_CAP_DB' in run
      and 'val want = 10.0.pow((goalDb - dbIn) / 20.0).toFloat().coerceIn(1.0f, SCO_AGC_MAX_GAIN)' in run
      and '(if (want > scoAgcGain) SCO_AGC_ATTACK else SCO_AGC_RELEASE)' in run
      and 'if (scoAgcGain > 1.0f) applyBluetoothGain(copy, scoAgcGain)' in run)
check('scoHeard 는 v243: 소음 바닥보다 확실히 큰 말소리만 (if (btInput && scoHeardNow) scoHeard = true) · 옛 if (btInput && db > SCO_HEARD_DB) 없음',
      'if (btInput && scoHeardNow) scoHeard = true' in run and 'if (btInput && db > SCO_HEARD_DB) scoHeard = true' not in run)
mtext = func_src(html, 'v242MicLevelText')
check('dB 표시 — 이어폰 마이크(SCO) 듣기 중에는 5초(V243_SCO_MIC_STALE_MS)까지 v243MicScoWait(마지막 dB) → 그 뒤에만 소리가 안 들어와요 · 보통 모드는 v242 그대로(1.5초 v242MicWait)',
      'var V243_SCO_MIC_STALE_MS = 5000;' in html
      and "if(v242MicLevelSco()){" in mtext and "v215T('v243MicScoWait'" in mtext
      and "if(since > 0 && (now - since) < V242_MIC_STALE_MS) return v244WithMicSrc(v215T('v242MicWait'));" in mtext
      and "return v244WithMicSrc(v215T('v242MicNoFrames'));" in mtext
      and "return !!(typeof v221EarOn !== 'undefined' && v221EarOn && typeof v239BtMicOn === 'function' && v239BtMicOn());" in func_src(html, 'v242MicLevelSco'))

# ======================================================================
print('\n[⑤ 🧰 맨 아래 줄 4버튼 균일 · 💎 Pro 업그레이드 맨 위 줄 · 🌤️/🆘 크기 · 🪭 부채꼴 순서]')
# ======================================================================
bt_css = cut('  .btbtn{border:0;background:var(--soft)', '  .btbtn:active', html)
check('맨 아래 줄 .btbtn — 높이 고정 height:26px · min-height:0 · padding:0 11px · nowrap · inline-flex center · overflow:hidden (글씨/이모지 상자로 커지지 않는다)',
      'height:26px;min-height:0;padding:0 11px;' in bt_css and 'white-space:nowrap' in bt_css
      and 'align-items:center;justify-content:center' in bt_css and 'overflow:hidden' in bt_css
      and 'box-sizing:border-box' in bt_css)
check('좁은 화면(≤400px · ≤380px) — 4버튼 같은 글씨 크기(10.5px → 10px) · 같은 높이(24px) · 전체 도구 버튼도 가로 여백만 다르고 높이/글씨 같다',
      '.btools .btbtn{padding:0 8px;font-size:10.5px}' in html
      and '.btools .btbtn{height:24px;padding:0 7px;font-size:10px}' in html
      and '.btools .v234drawerbtn{background:linear-gradient(135deg,var(--accent),#ff8f4d);color:#fff;font-weight:900;border-radius:999px;padding:0 12px;' in html
      and '.btools .v234drawerbtn{padding:0 9px}' in html
      and 'padding:6px 7px;font-size:10.5px' not in html)
bar_mk = cut('<div class="btools" id="bottomToolsBar">', '<div class="toolmodal" id="padModal"', html)
check('#bottomToolsBar — 카메라 · 낙서장 · 녹음기 · 전체 도구 모두 class="btbtn…" (같은 규칙을 받는다) · 순서 그대로',
      all(x in bar_mk for x in ['class="btbtn" id="camHandle"', 'class="btbtn" id="padHandle"', 'class="btbtn" id="recHandle"', 'class="btbtn v234drawerbtn" id="v234DrawerBtn"'])
      and bar_mk.find('id="camHandle"') < bar_mk.find('id="padHandle"') < bar_mk.find('id="recHandle"') < bar_mk.find('id="v234DrawerBtn"'))

brand = cut('<div class="brandline">', '<span id="uiLangProbe"', html)
check('💎 Pro 업그레이드 — 맨 위 줄 brandline 안 🚕 택시 바로 뒤 · 🐝 PRO(#v178FloatBtn) 앞 · .v240probar 줄은 없음 · aria-label / title 유지',
      brand.find('id="topTaxiBtn"') < brand.find('id="v240TrProLink"') < brand.find('id="v178FloatBtn"')
      and 'class="v240prolink" id="v240TrProLink"' in brand
      and 'aria-label="💎 Pro 업그레이드"' in brand
      and '<div class="v240probar">' not in html and '.v240probar{' not in html)
check('CSS — .brandline > #v240TrProLink 컴팩트 금밈 알약(height 22px · 9.5px · padding 0 7px) · ≤400px 9px · ≤360px 21px/8.5px · 클릭 proSubOpen(\'upgrade\') 그대로',
      '.brandline > #v240TrProLink{flex:0 0 auto;height:22px;min-height:0;padding:0 7px;font-size:9.5px' in html
      and '.brandline > #v240TrProLink{padding:0 6px;font-size:9px}' in html
      and '.brandline > #v240TrProLink{height:21px;padding:0 5px;font-size:8.5px}' in html
      and "if(v240TrProLink) v240TrProLink.addEventListener('click', function(){ if(proSubOpen('upgrade')) return; if(proModal) proModal.hidden = false; });" in html
      and "txt('v240TrProLink', 'v240ProUp'); tip('v240TrProLink', 'v240ProUpTitle');" in html)

v216css = cut('/* ==== v216 ⭐ 미슐랭 가이드 인앱 카드', '/* ==== /v216 ==== */', html)
check('🌤️ · 🆘 — 78px · 36px (v240 격자 원과 동일) · ≤380px 70px · 34px · 펌침 #v210HubMore 버튼도 78/36 · 70/34',
      '#aiTripRow3.v210fork > #v210HubBtn,\n  #aiTripRow3.v210fork > #aiSosBtn{width:78px !important;min-width:78px !important;height:78px !important;min-height:78px !important;' in v216css
      and '#aiTripRow3.v210fork > #aiSosBtn .v205bico{font-size:36px !important;line-height:1 !important}' in v216css
      and '#aiTripRow3.v210fork > #aiSosBtn{width:70px !important;min-width:70px !important;height:70px !important;min-height:70px !important}' in v216css
      and '#aiTripRow3.v210fork > #aiSosBtn .v205bico{font-size:34px !important}' in v216css
      and '#v210HubMore > button{flex:0 0 auto;width:78px;min-width:78px;height:78px;min-height:78px' in html
      and '#v210HubMore > button .v205bico{display:block;font-size:36px' in html
      and '#v210HubMore > button{width:70px;min-width:70px;height:70px;min-height:70px}' in html)
check('🌤️ 왼쪽(order 0) · 펌침(order 1) · 🆘 오른쪽 고정(order 2 · margin-left:auto) 유지 · 펌치면 #v210HubMore 가로 스크롤 허용(overflow-x:auto · max-width 100%-168px · ≤380px 100%-152px)',
      '#aiTripRow3.v210fork > #v210HubBtn{order:0 !important}' in v216css
      and '#aiTripRow3.v210fork > #v210HubMore{order:1 !important;flex:0 1 auto !important;min-width:0 !important}' in v216css
      and '#aiTripRow3.v210fork > #aiSosBtn{order:2 !important;margin-left:auto !important;flex:0 0 auto !important}' in v216css
      and '#aiTripRow3.v210fork.open #v210HubMore{max-width:calc(100% - 168px);overflow-x:auto;-webkit-overflow-scrolling:touch;scrollbar-width:none}' in v216css
      and '#aiTripRow3.v210fork.open #v210HubMore{max-width:calc(100% - 152px)}' in v216css)

# 🪭 부채꼴 퀵 메뉴 — v234 이전(ebdafcc^) 그대로 · 순서까지
fans_src = cut('var V215_FANS = [', 'var V215_WX_FAN = {', html)
fan_blocks = re.findall(r"key:'([a-z]+)'.*?items:\[(.*?)\] \}", fans_src, re.S)
fan_order = {k: re.findall(r"id:'([A-Za-z0-9_]+)'", body) for k, body in fan_blocks}
EXPECT_FANS = {
    'rest': ['delivery', 'restNearby', 'michelin', 'reviews', 'ledger'],
    'prep': ['plug', 'fx', 'pack', 'pharmNum', 'mySpots', 'hotelTop5', 'parcel', 'course'],
    'air': ['smoke', 'transfer', 'lostbag', 'atm', 'cheapFlight', 'lounge'],
    'live': ['aiShop', 'aiPharm', 'aiPrice', 'ytStudy', 'allergyScan'],
    'imm': ['immStrict', 'visa', 'immQA', 'customs', 'taxiHotel', 'vault'],
    'transit': ['taxi', 'kick', 'rent', 'card', 'lastTrain'],
}
check('🪭 V215_FANS 6개 부채꼴 — 항목 집합·순서(index)까지 v234 이전 그대로 (rest 5 · prep 8 · air 6 · live 5 · imm 6 · transit 5 = 35)',
      fan_order == EXPECT_FANS, str({k: len(v) for k, v in fan_order.items()}))
wx = cut('var V215_WX_FAN = {', '};', html)
check('🌤️ V215_WX_FAN — wxClothes → wxUv → wxRain 순서 그대로 · 6개 부채꼴 id 순서도 v234 이전 그대로',
      re.findall(r"id:'([A-Za-z0-9_]+)'", wx) == ['v210HubBtn', 'wxClothes', 'wxUv', 'wxRain']
      and re.findall(r"id:'([A-Za-z0-9_]+)', key:'", fans_src) == ['v205RestFolder', 'v205PrepFolder', 'v210AirFolder', 'aiLiveBtn', 'hubViewerBtn', 'v210TransitBtn'])

# ======================================================================
print('\n[⑥ quickjs — 화면 꺼짐 직킥·직커밋·visibilitychange·펌스·배터리·이어폰 마이크만 사용]')
# ======================================================================
_s = html.find('/* ==== v215 🪭 부드러운 부채꼴 퀵 메뉴 · 🌤️ 날씨/🆘 SOS 퀵 메뉴 · 비상 연락처 · 라이브 HUD')
_e = html.find('/* ==== /v215 ==== */', _s)
V215_JS = html[_s:_e]
check('v215~v243 JS 블록 추출', len(V215_JS) > 150000 and 'function v243EarPulse' in V215_JS and 'function v243Hidden' in V215_JS, str(len(V215_JS)))

v219_src = open(os.path.join(HERE, 'v219_travel_weather_gear.py'), encoding='utf-8').read()
mi = v219_src.find("MOCK = r'''")
mj = v219_src.find("'''", mi + len("MOCK = r'''"))
MOCK = v219_src[mi + len("MOCK = r'''"):mj]
v221_src = open(os.path.join(HERE, 'v221_earphone_and_voice_sos.py'), encoding='utf-8').read()
hi = v221_src.find("HARNESS = r'''")
hj = v221_src.find("'''", hi + len("HARNESS = r'''"))
HARNESS = v221_src[hi + len("HARNESS = r'''"):hj]

EXTRA = r'''
/* v243 추가 모의 — 새 요소 · 배터리/이어폰만 사용 다리 */
['v243BattBtn','v243BattState','v243BattHint','v243BtOnlyChk','v243BtOnlyLab','v243BtOnlyHint','v242MicLevel'].forEach(__el2);
var __btOnlyCalls = [], __battOpen = 0, __battIgnoring = false, __toasts = window.__toasts = (window.__toasts || []);
AND.setEarphoneBtOnly = function(on){ __btOnlyCalls.push(!!on); return true; };
AND.openBatteryOptimizationSettings = function(){ __battOpen++; return true; };
AND.isIgnoringBatteryOptimizations = function(){ return !!__battIgnoring; };
'''

ctx = quickjs.Context()
ctx.eval(MOCK)
ctx.eval(HARNESS)
ctx.eval(V215_JS)
ctx.eval(EXTRA)


def flush(c, n=600):
    for _ in range(n):
        try:
            if not c.execute_pending_job():
                break
        except Exception as e:
            print('   job err', str(e)[:200])
            break


flush(ctx)


def J(code):
    return json.loads(ctx.eval(code))


# 1) 화면 꺼짐 — 시작 직킥 · srFinal 즉시 커밋
q1 = J(r'''
document.hidden = true;
var J21 = window.jb221;
__srInsts.length = 0; __trCalls.length = 0; __speakTextCalls.length = 0;
__out = {};
__out.start = J21.earStart();
__out.srNow = __srInsts.length;                 /* 타이머 없이 바로 들기 시작 (v243EarKickNow) */
__out.tr0 = __trCalls.length;
__runTimers(0, 500);                            /* 타이머를 돌려도 추가 인스턴스 없음 */
__out.srAfterTimers = __srInsts.length;
__srEmit('안녕하세요', true);                   /* 최종 문장 → 숨김이면 220ms 없이 바로 commit */
__out.tr1 = __trCalls.length;
__out.trText = __trCalls.length ? __trCalls[0].t : '';
__out.pending = v221EarPending;
__out.timerSet = !!v221EarTimer;
JSON.stringify(__out);
''')
flush(ctx)
check('quickjs: 화면 꺼짐 — earStart 즉시 v221EarListen (타이머 없이 새 SR 1개) · srFinal → 220ms 안 기다리고 바로 번역 요청 · pending 비어 있음',
      q1.get('start') is True and q1.get('srNow') == 1 and q1.get('srAfterTimers') == 1
      and q1.get('tr0') == 0 and q1.get('tr1') == 1 and q1.get('trText') == '안녕하세요'
      and q1.get('pending') == '' and q1.get('timerSet') is False, str(q1)[:300])

q2 = J(r'''
__out = {};
__out.speaking = (typeof speaking !== 'undefined') ? !!speaking : null;
__out.speakCalls = __speakTextCalls.length;
__srEnd();                                       /* 인식 세션이 끝났다 — speaking 중이라 아직 다시 듣지 않는다 */
__out.srWhileSpeaking = __srInsts.length;
__out.timerDuringSpeak = !!v221EarRestartTimer;
__now += 5000;                                    /* 시간이 흘렀다 (할루가 고정 Date.now 라 직접 조절) */
if(__speakTextCalls.length) __speakTextCalls[0].done();   /* TTS 끝 → v221EarKick(80) → 숨김이면 바로 다음 듣기 */
__out.srAfterDone = __srInsts.length;
__out.speakingAfter = !!speaking;
__out.paused = !!v237EarPausedByCall;
JSON.stringify(__out);
''')
flush(ctx)
check('quickjs: 화면 꺼짐 — TTS 중엔 다음 듣기를 기다렸다가(v243EarKickNow 가 speaking 이면 false) TTS 끝(done) → 타이머 없이 바로 다음 듣기 시작',
      q2.get('speaking') is True and q2.get('speakCalls') == 1 and q2.get('srWhileSpeaking') == 1
      and q2.get('timerDuringSpeak') is True and q2.get('srAfterDone') == 2 and q2.get('speakingAfter') is False, str(q2)[:300])

# 2) 화면이 보일 때는 v242 그대로 — 220ms 디바운스
q3 = J(r'''
document.hidden = false;
var J21 = window.jb221;
J21.earStop();
__srInsts.length = 0; __trCalls.length = 0; __speakTextCalls.length = 0;
__out = {};
J21.earStart();
__out.srBeforeTimer = __srInsts.length;
__runTimers(0, 100);
__out.srAfterTimer = __srInsts.length;
__srEmit('고맙습니다', true);
__out.trBeforeTimer = __trCalls.length;
__out.pendingBeforeTimer = (v221EarPending || '').indexOf('고맙습니다') >= 0;
__runTimers(0, 300);
__out.trAfterTimer = __trCalls.length;
__out.pendingAfter = v221EarPending;
JSON.stringify(__out);
''')
flush(ctx)
check('quickjs: 화면이 보일 때 — 60ms 뒤 듣기 시작 · srFinal 은 220ms 타이머를 거쳐 commit (숨김일 때만 바로 커밋)',
      q3.get('srBeforeTimer') == 0 and q3.get('srAfterTimer') == 1
      and q3.get('trBeforeTimer') == 0 and q3.get('pendingBeforeTimer') is True
      and q3.get('trAfterTimer') == 1 and q3.get('pendingAfter') == '', str(q3)[:300])

# 3) visibilitychange — 숨겨지는 순간 pending 플러시 · 예약된 다음 듣기 당김
q4 = J(r'''
__out = {};
__speakTextCalls[__speakTextCalls.length - 1].done();   /* 이전 턴 정리 */
v221EarStopRecog();
v221EarStopTimers();
speaking = false;
v221EarPending = '남아 있던 문장';
v221EarTimer = setTimeout(function(){}, 220);
__trCalls.length = 0;
document.hidden = true;
__out.flushed = v243OnVisibility();
__out.trN = __trCalls.length;
__out.pending = v221EarPending;
__out.timerNull = (v221EarTimer === null);
JSON.stringify(__out);
''')
flush(ctx)
check('quickjs: visibilitychange(숨김) — 남아 있던 pending 문장을 타이머 취소하고 바로 commit · 타이머 null',
      q4.get('flushed') is True and q4.get('trN') == 1 and q4.get('pending') == '' and q4.get('timerNull') is True, str(q4)[:300])

q5 = J(r'''
__out = {};
__srInsts.length = 0;
v221EarStopRecog();
v221EarStopTimers();
speaking = false;
v221EarPending = '';
v221EarRestartTimer = setTimeout(function(){}, 250);
document.hidden = true;
__now += 5000;
__out.vis = v243OnVisibility();
__out.srAfterVis = __srInsts.length;
__out.timerNull = (v221EarRestartTimer === null);
JSON.stringify(__out);
''')
flush(ctx)
check('quickjs: visibilitychange(숨김, pending 없음) — 예약된 다음 듣기 타이머를 비우고 바로 v221EarListen',
      q5.get('srAfterVis') == 1 and q5.get('timerNull') is True, str(q5)[:200])

# 4) v243EarPulse — 펄스가 pending 커밋 · 놀고 있으면 다음 듣기 · 말하는 중/통화 중이면 안 함
q6 = J(r'''
__out = {};
v221EarStopRecog(); v221EarStopTimers(); speaking = false; v221EarPending = '';
document.hidden = true;
__srInsts.length = 0; __trCalls.length = 0;
v221EarPending = '펄스 확인 문장';
__out.p1 = window.jb243EarPulse();
__out.tr1 = __trCalls.length;
__out.pending1 = v221EarPending;
__speakTextCalls[__speakTextCalls.length - 1].done();
v221EarStopRecog(); v221EarStopTimers(); speaking = false; v221EarPending = '';
__out.p2 = window.jb243EarPulse();
__out.sr2 = __srInsts.length;
v221EarStopRecog(); speaking = true;
__out.p3 = window.jb243EarPulse();
speaking = false;
v237EarPausedByCall = true;
__out.p4 = window.jb243EarPulse();
v237EarPausedByCall = false;
v221EarStopRecog();
JSON.stringify(__out);
''')
flush(ctx)
check('quickjs: jb243EarPulse — pending 남으면 그 자리에서 commit(true) · 유휴면 바로 v221EarListen(true) · speaking 이면 false · 통화 일시정지면 false',
      q6.get('p1') is True and q6.get('tr1') == 1 and q6.get('pending1') == ''
      and q6.get('p2') is True and q6.get('sr2') == 1
      and q6.get('p3') is False and q6.get('p4') is False, str(q6)[:300])

# 5) 🔋 배터리 절전 제외
q7 = J(r'''
__out = {};
__battIgnoring = false;
window.jb221.earSheetOpen();
__out.txtOff = __els['v243BattState'].textContent;
__out.onClass0 = __els['v243BattState'].classList.contains('v243on');
__battIgnoring = true;
window.jb243BattPaint();
__out.txtOn = __els['v243BattState'].textContent;
__out.onClass1 = __els['v243BattState'].classList.contains('v243on');
__out.btnTx = __els['v243BattBtn'].textContent;
__battOpen = 0;
__out.open = window.jb243.openBattery();
__out.battOpen = __battOpen;
document.hidden = true;
JSON.stringify(__out);
''')
flush(ctx)
check('quickjs: 🔋 배터리 상태 — 최적화됨 문구 → 절전 제외됨 ✅ 문구·v243on 클래스 · 버튼 글씨 · 누르면 AND.openBatteryOptimizationSettings 호출',
      ('최적화됨' in (q7.get('txtOff') or '')) and q7.get('onClass0') is False
      and ('절전 제외됨' in (q7.get('txtOn') or '')) and q7.get('onClass1') is True
      and '배터리 절전 제외' in (q7.get('btnTx') or '') and q7.get('open') is True and q7.get('battOpen') == 1, str(q7)[:300])

# 6) 📵 이어폰 마이크만 사용
q8 = J(r'''
__out = {};
var J43 = window.jb243;
__out.def = J43.btOnlyOn();
__out.key = J43.btOnlyKey();
__out.chk0 = __els['v243BtOnlyChk'].checked;
__btOnlyCalls.length = 0;
__out.on = J43.setBtOnly(true);
__out.ls1 = __store['jb243_ear_bt_only_v1'];
__out.chk1 = __els['v243BtOnlyChk'].checked;
__els['v243BtOnlyChk'].checked = false;
__out.chg = J43.onBtOnlyChange();
__out.ls0 = __store['jb243_ear_bt_only_v1'];
__out.off = J43.btOnlyOn();
__out.calls = __btOnlyCalls.slice();
JSON.stringify(__out);
''')
check('quickjs: 📵 이어폰 마이크만 사용 — 기본 OFF · 키 jb243_ear_bt_only_v1 · setBtOnly(true) 저장(1)·체크·AND.setEarphoneBtOnly(true) · 체크 해제 → 0/false · 호출 [true,false]',
      q8.get('def') is False and q8.get('key') == 'jb243_ear_bt_only_v1' and q8.get('chk0') is False
      and q8.get('on') is True and q8.get('ls1') == '1' and q8.get('chk1') is True
      and q8.get('chg') is False and q8.get('ls0') == '0' and q8.get('off') is False
      and q8.get('calls') == [True, False], str(q8)[:300])

# 7) dB 표시 — SCO 는 5초까지 「연결 중」 · 보통 모드는 1.5초
q9 = J(r'''
__out = {};
document.hidden = false;
v221EarStopRecog(); v221EarStopTimers(); speaking = false;
var J21 = window.jb221;
J21.earStop();
J21.earStart();                                   /* 이어폰 모드 ON */
__runTimers(0, 100);
v239SetBtMic(true);                               /* 🎧 이어폰 마이크로 듣기 ON */
v242MicDb = null; v242MicDbAt = 0;
__now = 5000000; v242MicTurnAt = __now;
__out.plainWait = v242MicLevelText();             /* 방금 시작 — 연결 중 */
__now = 5003000;                                  /* 3초 지김 — SCO 는 아직 연결 중 (5초까지 기다린다) */
__out.scoWait3 = v242MicLevelText();
__now = 5006000;                                  /* 6초 — 그제야 소리가 안 들어와요 */
__out.scoAfter6 = v242MicLevelText();
v239SetBtMic(false);                              /* 이어폰 마이크로 듣기 OFF → 보통 모드 */
__now = 5010000; v242MicDb = null; v242MicDbAt = 0; v242MicTurnAt = __now;
__now = 5011000;                                  /* 1초 (1.5초 안) */
__out.plainAfter1 = v242MicLevelText();
__now = 5013000;                                  /* 3초 (1.5초 지남) */
__out.plainAfter3 = v242MicLevelText();
v221EarPending=''; document.hidden=true;
JSON.stringify(__out);
''')
flush(ctx)
check('quickjs: dB 표시 — 이어폰 마이크(SCO) 듣기 중에는 1초 「연결 중」 · 3초 지나도 「연결 중(마지막 — dB)」 · 6초 지나서야 「소리가 안 들어와요」',
      (q9.get('plainWait') or '').startswith('🎧 이어폰 마이크 연결 중') and (q9.get('scoWait3') or '').startswith('🎧 이어폰 마이크 연결 중')
      and q9.get('scoWait3') == '🎧 이어폰 마이크 연결 중… (마지막 — dB)'
      and q9.get('scoAfter6') == '🎚️ 지금 마이크 소리: — (소리가 안 들어와요)', str(q9)[:400])
check('quickjs: 보통 모드 — 1초엔 「…」 · 3초엔 소리가 안 들어와요 (v242 1.5초 그대로)',
      q9.get('plainAfter1') == '🎚️ 지금 마이크 소리: …' and q9.get('plainAfter3') == '🎚️ 지금 마이크 소리: — (소리가 안 들어와요)',
      str([q9.get('plainAfter1'), q9.get('plainAfter3')])[:200])

print('\n결과: %d개 검사 중 %d개 실패' % (checks[0], len(fails)))
if fails:
    print('FAILED:', ', '.join(fails))
    sys.exit(1)
print('ALL PASS')
