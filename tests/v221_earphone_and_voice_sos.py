# -*- coding: utf-8 -*-
"""v221 검사 — 🎧 이어폰 모드 PRO · 🎙️ 음성 SOS 트리거 · 🚨 경보 사이렌 · PIN 전용 중지

  · 🎧 이어폰 모드 PRO (기존 자동 대화 모드와 별도)
      - #v221EarBtn(PRO) + 설정 시트 #v221EarSheet — 출력 방식(양쪽/좌우 분리) · 잡음 억제 · 내 번역 모니터 30%
      - Deepgram Nova-3 WebSocket 듀얼 스트림(v226: sl·tl 두 언어를 따로 듣고 스크립트/confidence 로 채택) · 내 말/상대 말 자동 판별 → 반대 언어로 번역·음성 출력
      - EarphoneForegroundService (foregroundServiceType="microphone" + PARTIAL_WAKE_LOCK) · 화면 꺼져도 계속
      - DeepgramSpeech: VOICE_COMMUNICATION · NoiseSuppressor · AcousticEchoCanceler · 소프트웨어 노이즈 게이트
      - MainActivity speakStereo: TextToSpeech.synthesizeToFile → WAV → AudioTrack.setStereoVolume (실패 시 일반 TTS 폴백)
  · 🎙️ 음성 SOS 트리거
      - #sosModal #v219SosEmerCard 안 #v221VoiceSosBox — 🎙️ 음성 SOS 감지(기본 OFF · 켤 때 4자리 PIN)
        · 🚨 경보 사이렌(기본 ON) · 감지 암호 문구 입력칸 + ↺ 기본값
      - 기본 7개 국어 암호: ko '살려주세요 살려주세요 Help me' (매칭은 '살려' 어근 2회 + help me/헬프미)
        en/ja/zh/th/vi/es 기본 암호 그대로 · 커스텀 암호는 사용자가 입력한 토큰 기준
      - 최근 8초 버퍼 매칭 · 자동 대화 모드·이어폰 모드에서만 · 일상 대화 오작동 0
      - 발동 → v220 /sos-start + 30초 /sos-ping(중복 시작 안 함) → 비상 연락처 있으면 추적 링크 sms: → 🚨 최대 볼륨 고음 사이렌
      - ⏹️ 중지: 지문 없이 오직 4자리 PIN(#v220PinModal)만 — 사이렌과 추적 동시 중지
  · versionCode 248 / versionName 1.0.125 · v221 공지 7개 국어 맨 위 · 새 문구 7개 국어 한글 0건

  python3 tests/v221_earphone_and_voice_sos.py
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
SRC = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice')
def kt(name):
    p = os.path.join(SRC, name)
    return open(p, encoding='utf-8').read() if os.path.exists(p) else ''
MAIN_KT = kt('MainActivity.kt')
DG_KT = kt('DeepgramSpeech.kt')
EAR_KT = kt('EarphoneForegroundService.kt')

NONKO = ['en', 'ja', 'zh', 'th', 'vi', 'es']
LANGS = ['ko'] + NONKO
HANGUL = re.compile(r'[\uac00-\ud7af]')
checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-92s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-92s %s' % (name, detail))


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


print('v221 검사 —', path)

# ======================================================================
print('\n[① 버전 · 파일 · 문법 · 공지]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([\d.]+)"', GRADLE_TXT)
check('gradle versionCode 325', vc is not None and int(vc.group(1)) == 325, vc.group(1) if vc else '')
check('gradle versionName 1.0.125', vn is not None and vn.group(1) == '1.0.125', vn.group(1) if vn else '')
check('푸터 1.0.125', '<div class="footver">June bee Version 1.0.125</div>' in html)
check('여행비서 버전 표기 1.0.125', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.125<', html) is not None)
check('appVersion 7개 국어 = 1.0.125',
      re.search(r"appVersion:\{ko:'June bee Version 1\.0\.125'[^}]*es:'June bee Version 1\.0\.125'\}", html) is not None)
check('1.0.125 는 9군데 (푸터·여행비서·appVersion 7개)', html.count('1.0.125') == 9, str(html.count('1.0.125')))
check('1.0.21 잔재 0', html.count('1.0.21') == 0, str(html.count('1.0.21')))
check('v221 공지 카드 7개 국어', html.count('✨ June bee v221 ') == 7, str(html.count('✨ June bee v221 ')))
cards = re.findall(r'✨ June bee v221 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v221 공지 카드 7장 추출', len(cards) == 7, str(len(cards)))
badc = [c[:24] for idx, c in enumerate(cards) if idx > 0 and HANGUL.search(c)]
check('v221 공지 비한국어 6장 한국어 0건', len(cards) == 7 and not badc, str(badc[:3]))
check('v226 공지가 각 언어 맨 위(v225 카드보다 앞) · v223·v222·v221 카드도 7개 국어 유지',
      html.find('✨ June bee v229 ') < html.find('✨ June bee v227 ')
      and html.count('✨ June bee v234 ') == 7
      and html.count('✨ June bee v223 ') == 7 and html.count('✨ June bee v222 ') == 7 and html.count('✨ June bee v221 ') == 7)
check('v221 공지 한국어 — 이어폰 모드·양방향 자동·화면을 꺼도·잡음 억제·L/R·모니터 30%·음성 SOS·살려주세요 살려주세요 Help me·사이렌·4자리 PIN',
      len(cards) == 7 and all(k in cards[0] for k in ['이어폰 모드 PRO', '양향', '화면을 꺼도', '잡음 억제', 'L=내 언어 · R=상대 언어', '모니터 30%', '음성 SOS 감지', '살려주세요 살려주세요 Help me', '살려', '헬프미', '경보 사이렌', '4자리 PIN', '지문 없이'] if k != '양향')
      and '양방향' in cards[0] and '실시간 위치 추적' in cards[0])
check('v221 공지 비한국어에 earphone/voice SOS/siren/PIN 문구',
      len(cards) == 7 and all(
          any(k in cards[i] for k in ks) for i, ks in [
              (1, ['Earphone Mode PRO', 'Voice SOS detection', 'Alarm siren', '4-digit PIN', 'screen off', '30% monitor']),
              (2, ['イヤホンモード PRO', '音声 SOS 検知', '警報サイレン', '4 桁 PIN', '画面を消しても', 'モニター 30%']),
              (3, ['耳机模式 PRO', '语音 SOS 检测', '警报警报器', '4 位 PIN', '关闭屏幕', '监听 30%']),
              (4, ['โหมดหูฟัง PRO', 'ตรวจจับ SOS ด้วยเสียง', 'ไซเรนเตือนภัย', 'PIN 4 หลัก', 'ปิดหน้าจอ', 'มอนิเตอร์ 30%']),
              (5, ['Chế độ tai nghe PRO', 'Nhận SOS bằng giọng nói', 'Còi báo động', 'PIN 4 số', 'Tắt màn hình', 'giám sát 30%']),
              (6, ['Modo auriculares PRO', 'Detección SOS por voz', 'Sirena de alarma', 'PIN de 4 dígitos', 'pantalla apagada', 'monitor 30%'])]))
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

# ======================================================================
print('\n[② Android — 매니페스트 · EarphoneForegroundService · DeepgramSpeech · MainActivity]')
# ======================================================================
check('Manifest: FOREGROUND_SERVICE_MICROPHONE · WAKE_LOCK 일반 권한 추가',
      'android.permission.FOREGROUND_SERVICE_MICROPHONE' in MANIFEST and 'android.permission.WAKE_LOCK' in MANIFEST)
check('Manifest: EarphoneForegroundService foregroundServiceType="microphone"',
      re.search(r'<service\s+android:name="\.EarphoneForegroundService"[^>]*android:foregroundServiceType="microphone"', MANIFEST) is not None)
check('Manifest: 민감 권한 추가 없음 (ACCESS_BACKGROUND_LOCATION 없음 · RECORD_AUDIO 1회)',
      'ACCESS_BACKGROUND_LOCATION' not in MANIFEST and MANIFEST.count('android.permission.RECORD_AUDIO') == 1
      and 'READ_SMS' not in MANIFEST and 'SEND_SMS' not in MANIFEST)
check('EarphoneForegroundService.kt — PARTIAL_WAKE_LOCK 획득/해제 · startForeground microphone · onDestroy 해제',
      'PARTIAL_WAKE_LOCK' in EAR_KT and 'newWakeLock' in EAR_KT and 'wl.acquire' in EAR_KT
      and 'wl.release()' in EAR_KT and 'FOREGROUND_SERVICE_TYPE_MICROPHONE' in EAR_KT
      and 'override fun onDestroy()' in EAR_KT and 'releaseWakeLock()' in EAR_KT
      and 'onStartCommand' in EAR_KT and 'START_NOT_STICKY' in EAR_KT)
check('DeepgramSpeech.kt — NoiseSuppressor·AcousticEchoCanceler·VOICE_COMMUNICATION·듀얼 스트림·소음 게이트',
      'NoiseSuppressor' in DG_KT and 'AcousticEchoCanceler' in DG_KT
      and 'MediaRecorder.AudioSource.VOICE_COMMUNICATION' in DG_KT
      and 'private fun earphoneStreamLangs(' in DG_KT and 'fun setEarphoneLangs(' in DG_KT
      and 'fun langMatchesScript(' in DG_KT and 'fun pickBetter(' in DG_KT
      and 'if (s.earphone) "multi" else langFor(s.langTag)' not in DG_KT
      # v232: 소프트웨어 0-무음 게이트 비활성화 — 실제 PCM 을 그대로 보낸다 (무반응·부분 인식 수정)
      and 'NOISE_GATE_ENABLED = true' in DG_KT and 'val softGateOn = if (s.earphone) earGateCfg else NOISE_GATE_ENABLED' in DG_KT and 'for (st in streams) sendAudio(s, st, bytes)' in DG_KT
      and 'setEarphoneMode(on: Boolean, noise: Boolean)' in DG_KT
      and 'ns.enabled = true' in DG_KT and 'aec.enabled = true' in DG_KT)
check('MainActivity.kt — setEarphoneMode · speakStereo(synthesizeToFile→WAV→AudioTrack PCM L/R gain) · 폴백 doSpeak',
      'fun setEarphoneMode(' in MAIN_KT and 'fun isEarphoneMode(' in MAIN_KT
      and 'fun speakStereo(text: String, langTag: String, leftVol: Double, rightVol: Double)' in MAIN_KT
      and 'synthesizeToFile(text, params, f, synId)' in MAIN_KT
      and 'CHANNEL_OUT_STEREO' in MAIN_KT and 's0 * gain * lv' in MAIN_KT and 's1 * gain * rv' in MAIN_KT
      and 'doSpeak(text, tag, id, false)' in MAIN_KT
      and 'EarphoneForegroundService.start(this@MainActivity)' in MAIN_KT
      and 'EarphoneForegroundService.stop(this@MainActivity)' in MAIN_KT)
check('MainActivity.kt — SOS 사이렌 startSosSiren/stopSosSiren · STREAM_ALARM 최대 볼륨 · 1900/2700Hz 반복',
      'fun startSosSiren()' in MAIN_KT and 'fun stopSosSiren()' in MAIN_KT and 'fun isSosSirenOn()' in MAIN_KT
      and 'AudioManager.STREAM_ALARM' in MAIN_KT and 'USAGE_ALARM' in MAIN_KT
      and '1900.0' in MAIN_KT and '2700.0' in MAIN_KT and 'setStreamVolume' in MAIN_KT)
check('MainActivity.onPause — 이어폰 모드 동안 Deepgram 취소·TTS 정지·라우팅 해제를 건너뛴다',
      'if (!earphoneMode)' in cut('override fun onPause()', 'override fun onDestroy()', MAIN_KT)
      and 'if (!earphoneMode) {\n            // v201' in MAIN_KT)

# ======================================================================
print('\n[③ HTML 마크업 — 이어폰 모드 버튼·설정 시트 · 음성 SOS 카드]')
# ======================================================================
dlg_m = cut('<div class="dlgrow">', 'id="v222BgmBar"', html)   # v222: 같은 줄(.v222mgmtrow) 배치이므로 컨트롤 바 앞까지 (v257: v255 dlgrow 로 되돌림)
check('이어폰 모드 PRO 버튼(#v221EarBtn) + 설정 버튼(#v221EarSetBtn) — v222 한 줄 배치 · PRO CSS',
      'id="v221EarBtn"' in dlg_m and 'id="v221EarSetBtn"' in dlg_m and 'id="dialogBtn"' in dlg_m
      and '#v221EarBtn::after{content:\'👑 PREMIUM\'' in html)
sheet = cut('<div id="v221EarSheet" hidden>', '<!-- ==== v163 🌤️ 지금 여기 날씨', html)
check('설정 시트 #v221EarSheet — 출력 방식 양쪽/좌우 분리 · 체크는 🔔 턴 알림음·🔒 언어 방향 고정만 (v263) · 닫기',
      all(x in sheet for x in ['id="v221EarOutBoth"', 'id="v221EarOutSplit"', 'id="v230EarCueChk"', 'id="v251DirLockChk"',
                               'type="checkbox"', 'L=내 언어 · R=상대 언어 (이어폰 나눠 끼기)',
                               '양쪽 모두 (기본)', 'id="v263EarMoreBtn"'])
      and 'id="v221EarCloseBtn"' not in sheet and 'id="v242MicLevel"' not in sheet
      and sheet.find('id="v221EarOutBoth"') < sheet.find('id="v221EarOutSplit"')
      and 'id="v221EarNoiseChk"' not in sheet and 'id="v221EarMonChk"' not in sheet
      and 'id="v222OneTouchChk"' not in sheet and 'id="v243BtOnlyChk"' not in sheet)
sos_m = cut('<div id="sosModal" hidden>', '<!-- ==== /v158 🆘 긴급·대사관 ==== -->', html)
em = cut('<div class="p168card" id="v219SosEmerCard">', '    <p id="sosHint">', sos_m)
v221box = cut('<div id="v221VoiceSosBox">', '    <p id="sosHint">', sos_m)
check('#v219SosEmerCard 안 #v221VoiceSosBox — 🎙️ 음성 SOS 감지 · 🚨 경보 사이렌(checked) · 암호 입력칸 + ↺ 기본값',
      'id="v221VoiceSosBox"' in em and em.find('id="v220SosTrackBox"') < em.find('id="v221VoiceSosBox"')
      and 'id="v221VoiceSosOn"' in v221box and 'type="checkbox"' in v221box
      and re.search(r'id="v221VoiceSosOn"', v221box) is not None and re.search(r'id="v221VoiceSosOn"[^>]*checked', v221box) is not None
      and 'id="v221SirenOn"' in v221box and re.search(r'id="v221SirenOn"[^>]*checked', v221box) is not None
      and 'id="v221VosPhrase"' in v221box and 'placeholder="살려주세요 살려주세요 Help me"' in v221box
      and 'id="v221VosResetBtn"' in v221box and '↺ 기본값' in v221box
      and 'id="v221VoiceSosLab">🎙️ 음성 SOS 감지<' in v221box
      and 'id="v221SirenLab">🚨 음성 SOS 시 경보 사이렌 울리기<' in v221box)
check('v221 CSS 블록', '/* ==== v221 🎧 이어폰 모드 PRO · 🎙️ 음성 SOS · 🚨 사이렌 CSS ==== */' in html
      and '#v221EarSheet{' in html and '#v221VoiceSosBox{' in html and '/* ==== /v221 ==== */' in html)

# ======================================================================
print('\n[④ i18n · 정적 JS 검사]')
# ======================================================================
i_txt = cut('  var V215_I18N = {', '\n  };', html)
v221k = ['v221EarOff', 'v221EarOn', 'v221EarTitle', 'v221EarDesc', 'v221EarOutLabel', 'v221EarOutBoth', 'v221EarOutSplit',
         'v221EarSetOpen', 'v221EarClose',
         'v221EarStarted', 'v221EarStopped', 'v221EarNoSupport', 'v221EarNoMic',
         'v221VoiceOn', 'v221VoiceHint', 'v221SirenOn', 'v221SirenHint', 'v221PhraseLab', 'v221PhraseHint',
         'v221PhraseReset', 'v221PhraseResetDone', 'v221VoiceOnToast', 'v221VoiceOffToast', 'v221SirenOnToast',
         'v221SirenOffToast', 'v221PinFirst', 'v221VoiceFired', 'v221NoContacts', 'v221SirenTracking', 'v221StopAll', 'v221StoppedAll']
lines = i_txt.split('\n')
keys_all = {}
for ln in lines:
    m = re.match(r'\s{4}([A-Za-z0-9_]+):\{(.*)\},?\s*$', ln)
    if m:
        keys_all[m.group(1)] = m.group(2)
check('V215_I18N v221 키 %d개 모두 존재' % len(v221k), all(k in keys_all for k in v221k), str([k for k in v221k if k not in keys_all][:4]))
bad7, nohang = [], []
for k in v221k:
    body = keys_all.get(k, '')
    for lg in LANGS:
        mm = re.search(r"(?:^|, )%s:'((?:[^'\\]|\\.)*)'" % lg, body)
        if not mm or not mm.group(1).strip():
            bad7.append(k + '.' + lg)
        elif lg != 'ko' and HANGUL.search(mm.group(1)):
            nohang.append(k + '.' + lg)
check('V215_I18N v221 키 — 7개 국어 값 완비 · 비한국어 한글 0건', not bad7 and not nohang, str((bad7[:3], nohang[:3])))
check('V215_I18N 핵심 문구 — 🎧 이어폰 모드 · 🎙️ 음성 SOS 감지 · 🚨 음성 SOS 시 경보 사이렌 울리기 · ⏹️ 중지',
      "v221EarOff:{ko:'🎧 핸즈프리 모드'" in i_txt and "v221VoiceOn:{ko:'🎙️ 음성 SOS 감지'" in i_txt
      and "v221SirenOn:{ko:'🚨 음성 SOS 시 경보 사이렌 울리기'" in i_txt and "v221StopAll:{ko:'⏹️ 중지'" in i_txt)
check('상수 — V221_DEFAULTS 7개 국어 (ko 살려주세요 살려주세요 Help me · en/ja/zh/th/vi/es)',
      "ko: '살려주세요 살려주세요 Help me'" in html and "en: 'Help me Help me SOS'" in html
      and "ja: '助けて 助けて Help me'" in html and "zh: '救命 救命 Help me'" in html
      and "th: 'ช่วยด้วย ช่วยด้วย Help me'" in html and "vi: 'Cứu tôi Cứu tôi Help me'" in html
      and "es: 'Ayuda Ayuda Help me'" in html and 'V221_SOS_WINDOW_MS = 15000' in html
      and "V221_LS_VOICE_ON = 'jb221_voice_sos_on'" in html and "V221_LS_SIREN_ON = 'jb221_sos_siren_on'" in html)
match_src = nocomment(func_src(html, 'v221MatchBuffer'))
check('v221MatchBuffer — 커스텀은 커스텀 토큰 기준 · 기본 ko 는 살려 어근 2회 + helpme',
      'if(custom) return v221PhraseMatches(custom, buf);' in match_src
      and 'if(v221DefaultKoMatches(buf)) return true;' in match_src)
kok_src = nocomment(func_src(html, 'v221DefaultKoMatches'))
check("v307 v221DefaultKoMatches — v221CountOcc(buf, '살려') >= 2 || v221CountOcc(buf, 'helpme') >= 2",
      "v221CountOcc(buf, '살려') >= 2 || v221CountOcc(buf, 'helpme') >= 2" in kok_src)
norm_i = html.find('function v221NormSpeech(')
norm_seg = html[norm_i:norm_i + 900] if norm_i >= 0 else ''
check('v221NormSpeech — 공백·문장부호 제거 · 소문자 · 헬프미→helpme',
      "split('헬프미').join('helpme')" in norm_seg and 'toLowerCase()' in norm_seg and 'replace(' in norm_seg
      and "normalize('NFC')" in norm_seg)
fire_src = nocomment(func_src(html, 'v221VoiceSosFire'))
check('v221VoiceSosFire — /sos-start + v220WriteState + v220LoopStart + v220SendPing · 기존 추적이면 중복 시작 금지 · 문자 · 사이렌',
      "'/sos-start'" in fire_src and 'v220WriteState(st)' in fire_src and 'v220LoopStart()' in fire_src
      and 'v220SendPing(' in fire_src and 'if(existing)' in fire_src and 'openSmsWith(existing.trackUrl' in fire_src
      and 'openSmsWith(trackUrl' in fire_src and 'v221SirenStart()' in fire_src and 'v221SirenSettingOn()' in fire_src)
paint_src = nocomment(func_src(html, 'v220PaintBanners'))
check('v220PaintBanners — 사이렌 중에도 배너 표시 · 🚨 사이렌 · 📡 추적 중 · ⏹️ 중지',
      'v221SirenOn()' in paint_src and 'v221SirenTracking' in paint_src and 'v221StopAll' in paint_src)
stop_src = nocomment(func_src(html, 'v220StopTrack'))
check('v220StopTrack — PIN 성공 시 v221SirenStop + v221SosReset (사이렌·추적 동시 중지)',
      'v221SirenStop()' in stop_src and 'v221SosReset()' in stop_src and "'/sos-stop'" in stop_src)
open_src = nocomment(func_src(html, 'v220StopOpen'))
check('v220StopOpen — 사이렌만 울리는 중에도 PIN 창을 거친다 (지문 0회)',
      'v221SirenOn()' in open_src and 'vaultOpen' not in open_src and 'passportUnlock' not in open_src
      and 'v220PinOpen(' in open_src)
ear_src = nocomment(func_src(html, 'v221EarStart'))
check('v221EarStart — 자동 대화 모드 끄기(stopDialog·dialogLabel) · v230: btOn/setBluetoothPreferred 강제 OFF 제거(듣기 SCO↔읽기 A2DP 자동) · AND.setEarphoneMode(true, opts) · setEarphoneLangs',
      'v221EarOn = true' in ear_src and "AND.setEarphoneMode(true, v221EarOpts())" in ear_src
      and 'stopDialog()' in ear_src and 'dialogLabel()' in ear_src
      and 'setBluetoothPreferred(false)' not in ear_src and 'btKeep(false)' in ear_src
      and 'AND.setEarphoneLangs(' in ear_src)
listen_src = nocomment(func_src(html, 'v221EarListen'))
check("v221EarListen — v226: 두 언어 setEarphoneLangs(sl·tl) · SR lang = 내 언어(ko-KR) · 중간/최종 텍스트 v221VoiceSosFeed + v221EarCommit",
      'AND.setEarphoneLangs(earpair[0], earpair[1])' in listen_src
      and "r.lang = v221LangSpeak(earpair[0])" in listen_src
      and "'multi'" not in listen_src
      and 'v221VoiceSosFeed(interim.trim(), false)' in listen_src and 'v221EarCommit(tx.trim())' in listen_src)
plan_src = nocomment(func_src(html, 'v221SpeakPlan'))
check('v221SpeakPlan — split: 내 말 → L 모니터 30%/R 1.0 · 상대 말 → L 1.0/R 0 · both: 1.0/1.0',
      "if(speaker === 'me') return { left: (v221MonitorOn() ? 0.3 : 0), right: 1.0 };" in plan_src
      and 'return { left: 1.0, right: 0 };' in plan_src and 'return { left: 1.0, right: 1.0 };' in plan_src)
check('Native.speakStereo · setEarphoneMode · startSosSiren · stopSosSiren 다리 (1번 스크립트)',
      'Native.speakStereo = function(text, langTag, leftVol, rightVol, onDone)' in html
      and 'Native.setEarphoneMode = function(on, opts)' in html
      and 'Native.startSosSiren = function()' in html and 'Native.stopSosSiren = function()' in html
      and 'B.speakStereo(s, String(langTag' in html and 'B.setEarphoneMode(!!on, JSON.stringify(opts || {}))' in html)
check('자동 대화 모드 연동 — dialogHandle/onresult 에서 v221VoiceSosFeed · onAppPause 이어폰 보호',
      'v221VoiceSosFeed(q, true)' in func_src(html, 'dialogHandle')
      and 'if(interim.trim()) v221VoiceSosFeed(interim.trim(), false)' in func_src(html, 'dialogStart')
      and 'v221EarActive()' in func_src(html, 'onAppPause')
      and "v221ApplyLang();" in func_src(html, 'v215ApplyLang'))

# ======================================================================
print('\n[⑤ quickjs — 이어폰 모드 · 음성 SOS 매칭 · 사이렌 · PIN 전용 중지]')
# ======================================================================
_s = html.find('/* ==== v215 🪭 부드러운 부채꼴 퀵 메뉴 · 🌤️ 날씨/🆘 SOS 퀵 메뉴 · 비상 연락처 · 라이브 HUD')
_e = html.find('/* ==== /v215 ==== */', _s)
V215_JS = html[_s:_e]
check('v215~v221 JS 블록 추출', len(V215_JS) > 150000 and 'function v221VoiceSosFire' in V215_JS
      and 'function v221EarListen' in V215_JS, str(len(V215_JS)))

v219_test_path = os.path.join(HERE, 'v219_travel_weather_gear.py')
v219_src = open(v219_test_path, encoding='utf-8').read()
mi = v219_src.find("MOCK = r'''")
mj = v219_src.find("'''", mi + len("MOCK = r'''"))
MOCK = v219_src[mi + len("MOCK = r'''"):mj]

HARNESS = r'''
['v220TrackBannerSos','v220TrackBannerSosTx','v220TrackStopBtnSos','v220TrackBannerAi','v220TrackBannerAiTx','v220TrackStopBtnAi',
 'v220SosTrackAllow','v220SosTrackAllowLab','v220SosTrackHint','v220SosPinBtn','v220SosPinNote',
 'v220PinModal','v220PinTitle','v220PinDesc','v220PinInput','v220PinMsg','v220PinOkBtn','v220PinCancelBtn',
 'v221EarBtn','v221EarSetBtn','v221EarSheet','v221EarCard','v221EarTitle','v221EarDesc','v221EarOutLabel',
 'v221EarOutBoth','v221EarOutSplit','v221EarNoiseChk','v221EarNoiseLab','v221EarNoiseHint',
 'v221EarMonChk','v221EarMonLab','v221EarMonHint','v221EarCloseBtn',
 'v221VoiceSosBox','v221VoiceSosOn','v221VoiceSosLab','v221VoiceSosHint','v221SirenOn','v221SirenLab','v221SirenHint',
 'v221VosPhraseLab','v221VosPhrase','v221VosPhraseHint','v221VosResetBtn'].forEach(__el2);
__els['v220PinModal'].hidden = true;
__els['v220TrackBannerSos'].hidden = true;
__els['v220TrackBannerAi'].hidden = true;
__els['v221EarSheet'].hidden = true;
__els['v221EarNoiseChk'].checked = true;
__els['v221EarMonChk'].checked = true;
__els['v221SirenOn'].checked = true;
Object.keys(__els).forEach(function(k){ var cl = __els[k].classList; if(cl && !cl.toggle) cl.toggle = function(c, f){ if(f === undefined) f = !cl.contains(c); if(f) cl.add(c); else cl.remove(c); return !!f; }; });
/* 비상 연락처 저장값 (SMS 열림 확인용) */
__store['jb215_sos_v1'] = JSON.stringify({ contacts:'+82 10-1234-5678', msg:'', custom:false });

var __now = 1700000000000;
Date.now = function(){ return __now; };

var __online = true, __lat = 35.8333, __lon = 128.6199, __acc = 12;
AND.isOnline = function(){ return __online; };
var __ivMs = [];
var __origSetInterval = setInterval;
setInterval = function(fn, ms){ __ivMs.push(ms); return __origSetInterval(fn, ms); };
navigator.geolocation.getCurrentPosition = function(ok, err, o){
  ok({ coords:{ latitude:__lat, longitude:__lon, accuracy:__acc } });
};
var __origFetch = fetch;
var __sosCalls = [], __sosId = 'a1b2c3d4e5f60718293a4b5c', __sosTok = 'tok_abcdef0123456789abcdef0123456789';
function fetch(url, opts){
  url = String(url);
  if(url.indexOf('/sos-') >= 0){
    var b = null; try{ b = opts && opts.body ? JSON.parse(opts.body) : null; }catch(e){ b = null; }
    var p = url.replace(/^https?:\/\/[^/]+/, '');
    __sosCalls.push({ path:p, body:b });
    if(p.indexOf('/sos-start') === 0){
      return __resp(200, JSON.stringify({ ok:true, id:__sosId, writeToken:__sosTok, ttlSec:86400,
        expiresAt: Date.now() + 86400000,
        trackUrl:'https://june-bee-ai.junseongwon544.workers.dev/sos-track?id=' + __sosId }));
    }
    if(p.indexOf('/sos-ping') === 0) return __resp(200, JSON.stringify({ ok:true, active:true, count:1, points:1 }));
    if(p.indexOf('/sos-stop') === 0) return __resp(200, JSON.stringify({ ok:true, active:false, stoppedAt: Date.now() }));
  }
  return __origFetch(url, opts);
}

/* v221: 네이티브 다리 모의 — 이어폰 모드 · 스테레오 · 사이렌 · 블루투스 유지 */
var __earCalls = [], __stereoCalls = [], __sirenCalls = [], __btKeepCalls = [], __spokenStop = 0;
var __earLangCalls = [], __btPrefCalls = [], __speakTextCalls = [];
window.__earLangCalls = __earLangCalls; window.__btPrefCalls = __btPrefCalls; window.__speakTextCalls = __speakTextCalls;
var btOn = true;
function paintBt(){ __btPrefCalls.push('paint'); }
function dialogLabel(){}
var dialogBtn = __el2('dialogBtn');
AND.sr = true;
AND.setEarphoneMode = function(on, opts){ __earCalls.push({ on: !!on, opts: opts }); return true; };
AND.setEarphoneLangs = function(sl, tl){ __earLangCalls.push([sl, tl]); return true; };
AND.setBluetoothPreferred = function(on){ __btPrefCalls.push(!!on); return true; };
AND.speakStereo = function(text, langTag, l, r, done){
  var rec = { text:text, lang:langTag, left:l, right:r, done:done, doneAt:null };
  __stereoCalls.push(rec); return 'st' + __stereoCalls.length;
};
/* v232: v221EarSpeak 는 ttsDone 콜백을 받는 window.AndroidNative.speakStereo 래퍼를 쓴다 */
window.AndroidNative = window.AndroidNative || {};
window.AndroidNative.speakStereo = function(text, langTag, l, r, done){ return AND.speakStereo(text, langTag, l, r, done); };
AND.startSosSiren = function(){ __sirenCalls.push('start'); return true; };
AND.stopSosSiren = function(){ __sirenCalls.push('stop'); return true; };
AND.setSilenceMs = function(ms){};
AND.setBluetoothKeep = function(on){ __btKeepCalls.push(!!on); };
AND.stopSpeaking = function(){ __spokenStop++; };

var speaking = false;
function paintStopBtns(){}
var dialogOn = false;
var sl = 'ko', tl = 'en';
var __trCalls = [];
window.__jb221Translate = function(t, from, to){ __trCalls.push({ t:t, from:from, to:to }); return Promise.resolve('[' + to + ']' + t); };
function langInfo(code){
  var n = { ko:'한국어', en:'English', ja:'日本語', zh:'中文', th:'ไทย', vi:'Tiếng Việt', es:'Español' };
  var s = { ko:'ko-KR', en:'en-US', ja:'ja-JP', zh:'zh-CN', th:'th-TH', vi:'vi-VN', es:'es-ES' };
  return { name:(n[code] || code), speak:(s[code] || 'ko-KR'), mm:code };
}
function getDialogPair(){
  var a = (sl === 'auto') ? 'ko' : sl;
  var b = (tl === 'auto') ? ((a === 'ko') ? 'en' : 'ko') : tl;
  if(a === b) b = (a === 'ko') ? 'en' : 'ko';
  return [a, b];
}
var input = __el2('input'), out = __el2('out'), outLang = __el2('outLang'), detectTag = __el2('detectTag'), errEl = __el2('errEl');
out.classList = __mkClass();
var enReq = 0, last = { q:'', text:'', to:'' };
function autoGrow(){}
function pushRecent(){}
function showEnglish(){}
function btKeep(on){ if(AND.setBluetoothKeep) AND.setBluetoothKeep(!!on); return !!on; }
function speakText(text, lang, done, opts){ __speakTextCalls.push({ text:text, lang:lang, opts:opts || null, done:done }); return 'spk' + __speakTextCalls.length; }
window.__speakTextCalls = __speakTextCalls;
function stopDialog(){ dialogOn = false; }
function stopRecog(){}

/* SR 모의 — 이어폰 모드가 new SR() 로 language=multi 스트림을 연다 */
var __srInsts = [];
function __MockSR(){
  this.lang = ''; this.continuous = false; this.interimResults = false; this.maxAlternatives = 1;
  this.onstart = null; this.onresult = null; this.onerror = null; this.onend = null;
  this.started = false; this.aborted = false; this.stopped = false;
  __srInsts.push(this);
}
__MockSR.prototype.start = function(){ this.started = true; if(this.onstart) this.onstart(); };
__MockSR.prototype.abort = function(){ this.aborted = true; };
__MockSR.prototype.stop = function(){ this.stopped = true; };
var SR = __MockSR;
var __lastSr = function(){ return __srInsts.length ? __srInsts[__srInsts.length - 1] : null; };
function __srEmit(text, isFinal){ var r = __lastSr(); if(!r || !r.onresult) return false; r.onresult({ resultIndex:0, results:[{ isFinal:!!isFinal, 0:{ transcript:text }, length:1 }] }); return true; }
function __srEnd(){ var r = __lastSr(); if(r && r.onend) r.onend(); }
var __out = {};
'''

def flush(ctx, n=600):
    for _ in range(n):
        try:
            if not ctx.execute_pending_job():
                break
        except Exception as e:
            print('   job err', str(e)[:200])
            break


def jeval(ctx, code):
    return ctx.eval(code)


ctx = quickjs.Context()
ctx.eval(MOCK)
ctx.eval(HARNESS)
ctx.eval(V215_JS)
flush(ctx)

def J(code):
    """JSON.stringify 한 줄 실행 헬퍼"""
    return json.loads(jeval(ctx, code))

# ---- ⑤-1 초기 상태 · 기본 암호 ---- #
d0 = J(r'''
__out = {};
var J21 = window.jb221;
__out.has = !!(J21 && window.jb220 && window.jb215);
__out.phrases = J21.PHRASES;
__out.defKo = J21.defaultPhrase('ko');
__out.defEn = J21.defaultPhrase('en');
__out.voice0 = J21.voiceOn();
__out.sirenSetting0 = J21.sirenSettingOn();
__out.siren0 = J21.sirenOn();
__out.ear0 = J21.earOn();
__out.out0 = J21.outMode(); __out.noise0 = J21.noiseOn(); __out.mon0 = J21.monitorOn();
__out.btnTx = __els['v221EarBtn'].textContent;
__out.voiceLab = __els['v221VoiceSosLab'].textContent;
__out.sirenLab = __els['v221SirenLab'].textContent;
__out.taVal = __els['v221VosPhrase'].value;
__out.taPh = __els['v221VosPhrase'].placeholder;
__out.voiceChk = __els['v221VoiceSosOn'].checked; __out.sirenChk = __els['v221SirenOn'].checked;
JSON.stringify(__out);
''')
check('quickjs: 초기 — 이어폰 OFF · v299: 음성 SOS 기본 ON · 사이렌 설정 ON · 출력 both · 잡음 억제 ON · 모니터 ON',
      d0.get('has') is True and d0.get('voice0') is True and d0.get('sirenSetting0') is True and d0.get('siren0') is False
      and d0.get('ear0') is False and d0.get('out0') == 'both' and d0.get('noise0') is True and d0.get('mon0') is True
      and d0.get('btnTx') == '🎧 핸즈프리 모드' and d0.get('voiceLab') == '🎙️ 음성 SOS 감지'
      and d0.get('sirenLab') == '🚨 음성 SOS 시 경보 사이렌 울리기'
      and d0.get('taVal') == '살려주세요 살려주세요 Help me' and d0.get('taPh') == '살려주세요 살려주세요 Help me'
      and d0.get('voiceChk') is True and d0.get('sirenChk') is True)
check('quickjs: 기본 암호 7개 국어 — ko 살려주세요 살려주세요 Help me 포함',
      d0.get('phrases', {}).get('ko') == '살려주세요 살려주세요 Help me'
      and d0.get('phrases', {}).get('en') == 'Help me Help me SOS'
      and d0.get('phrases', {}).get('ja') == '助けて 助けて Help me'
      and d0.get('phrases', {}).get('zh') == '救命 救命 Help me'
      and d0.get('phrases', {}).get('th') == 'ช่วยด้วย ช่วยด้วย Help me'
      and d0.get('phrases', {}).get('vi') == 'Cứu tôi Cứu tôi Help me'
      and d0.get('phrases', {}).get('es') == 'Ayuda Ayuda Help me')

# ---- ⑤-2 이어폰 모드 ON — Native 연동 · 듀얼 언어 sl·tl · SC0 OFF · 설정 변경 ---- #
d1 = J(r'''
__out = {};
var J21 = window.jb221;
__earCalls.length = 0; __btKeepCalls.length = 0; __srInsts.length = 0;
__earLangCalls.length = 0; __btPrefCalls.length = 0;
dialogOn = true; __els['dialogBtn'].classList.add('on');
btOn = true;
__out.start = J21.earStart();
__out.on = J21.earOn();
__runTimers(0, 100);
__out.earCalls = __earCalls.slice();
__out.earLangs = __earLangCalls.slice();
__out.btPref = __btPrefCalls.slice();
__out.btOnAfter = btOn;
__out.dialogOnAfter = dialogOn;
__out.dialogBtnOn = __els['dialogBtn'].classList.contains('on');
__out.btKeep = __btKeepCalls.slice();
__out.srN = __srInsts.length;
__out.srLang = __lastSr() ? __lastSr().lang : '';
__out.srCont = __lastSr() ? __lastSr().continuous : false;
__out.srInterim = __lastSr() ? __lastSr().interimResults : false;
__out.btnTx = __els['v221EarBtn'].textContent;
__out.btnOn = __els['v221EarBtn'].classList.contains('on');
JSON.stringify(__out);
''')
check('quickjs: 이어폰 모드 켜기 — AND.setEarphoneMode(true, {noise:true,out:both,monitor:true,sl:ko,tl:en}) · setEarphoneLangs(ko,en) · SCO OFF · 자동모드 꺼짐',
      d1.get('start') is True and d1.get('on') is True
      and len(d1.get('earCalls') or []) == 1 and d1.get('earCalls')[0].get('on') is True
      and d1['earCalls'][0].get('opts') == {'noise': True, 'out': 'both', 'monitor': True, 'sl': 'ko', 'tl': 'en'}
      and d1.get('earLangs') and d1.get('earLangs')[-1] == ['ko', 'en']
      and d1.get('btKeep') == [False] and d1.get('btOnAfter') is True
      and False not in (d1.get('btPref') or []) and d1.get('dialogOnAfter') is False and d1.get('dialogBtnOn') is False
      and d1.get('btnTx') == '🎧 핸즈프리 모드 · 켜짐' and d1.get('btnOn') is True, str(d1))   # v256: 켜짐 상태 글씨
check('quickjs: 이어폰 모드 SR — v226 lang=내 언어(ko-KR) · continuous=true · interimResults=true',
      d1.get('srN') == 1 and d1.get('srLang') == 'ko-KR' and d1.get('srCont') is True and d1.get('srInterim') is True)

# ---- ⑤-3 양방향 자동 언어 인식 — 내 말(ko→en) · 상대 말(en→ko) → 양쪽 모두(기본)는 일반 speakText ---- #
d2 = J(r'''
__out = {};
var J21 = window.jb221;
__trCalls.length = 0; __stereoCalls.length = 0; __speakTextCalls.length = 0; speaking = false;
__srEmit('안녕하세요 반갑습니다', true);
JSON.stringify(__out);
''')
flush(ctx)
d2b = J(r'''
__out = {};
__runTimers(200, 800);
JSON.stringify(__out);
''')
flush(ctx)
d2c = J(r'''
__out = {};
__out.tr = __trCalls.slice();
__out.st = __stereoCalls.map(function(c){ return { text:c.text, lang:c.lang, left:c.left, right:c.right }; });
__out.sp = __speakTextCalls.map(function(c){ return { text:c.text, lang:c.lang }; });
__out.speakFlag = speaking;
JSON.stringify(__out);
''')
check('quickjs: 내 말(한국어) → 반대 언어(en)로 번역 · 양쪽 모두(기본)는 v226 speakText 경로(최대 음량) · speakStereo 안 씀',
      len(d2c.get('tr') or []) == 1 and d2c['tr'][0] == {'t': '안녕하세요 반갑습니다', 'from': 'ko', 'to': 'en'}
      and len(d2c.get('st') or []) == 0
      and len(d2c.get('sp') or []) == 1 and d2c['sp'][0] == {'text': '[en]안녕하세요 반갑습니다', 'lang': 'en'}
      and d2c.get('speakFlag') is True)

d3 = J(r'''
__out = {};
__speakTextCalls[__speakTextCalls.length - 1].done();
__out.speakAfterDone = speaking;
__trCalls.length = 0; __stereoCalls.length = 0; __speakTextCalls.length = 0;
__runTimers(0, 300);   /* v256: 확정 때 인식기를 닫으므로 done() 뒤 80ms kick 으로 새 듣기(SR)가 시작된다 */
__out.srN = __srInsts.length;
__srEmit('Where is the station?', true);
__runTimers(200, 800);
JSON.stringify(__out);
''')
flush(ctx)
d3b = J(r'''
__out = {};
__out.tr = __trCalls.slice();
__out.st = __stereoCalls.map(function(c){ return { text:c.text, lang:c.lang, left:c.left, right:c.right }; });
__out.sp = __speakTextCalls.map(function(c){ return { text:c.text, lang:c.lang }; });
JSON.stringify(__out);
''')
check('quickjs: 상대 말(영어) → 반대 언어(ko)로 번역 · 양쪽 모두(기본) speakText(ko)',
      d3.get('speakAfterDone') is False
      and len(d3b.get('tr') or []) == 1 and d3b['tr'][0] == {'t': 'Where is the station?', 'from': 'en', 'to': 'ko'}
      and len(d3b.get('st') or []) == 0
      and len(d3b.get('sp') or []) == 1 and d3b['sp'][0] == {'text': '[ko]Where is the station?', 'lang': 'ko'})

# ---- ⑤-4 L/R 분리 + 모니터 30% ---- #
d4 = J(r'''
__out = {};
var J21 = window.jb221;
if(__speakTextCalls.length) __speakTextCalls[__speakTextCalls.length - 1].done();
__earCalls.length = 0;
__out.mode = J21.setOutMode('split');
__out.earCalls = __earCalls.slice();
__out.planMe = J21.speakPlan('me');
__out.planOther = J21.speakPlan('other');
J21.setMonitor(false);
__out.planMeNoMon = J21.speakPlan('me');
__out.planOtherNoMon = J21.speakPlan('other');
J21.setMonitor(true);
J21.setOutMode('both');
J21.setOutMode('split');
J21.setNoise(false);
__out.noiseOff = J21.noiseOn();
__out.noiseOffEar = __earCalls[__earCalls.length - 1];
J21.setNoise(true);
JSON.stringify(__out);
''')
check('quickjs: L/R 분리 — 내 말 → L 0.3(모니터)/R 1.0 · 상대 말 → L 1.0/R 0 · v263 모니터·잡음 억제는 저장값 무시하고 항상 켜짐',
      d4.get('mode') == 'split' and len(d4.get('earCalls') or []) >= 1
      and (d4['earCalls'][0].get('opts') or {}).get('out') == 'split'
      and d4.get('planMe') == {'left': 0.3, 'right': 1.0}
      and d4.get('planOther') == {'left': 1.0, 'right': 0}
      and d4.get('planMeNoMon') == {'left': 0.3, 'right': 1.0}
      and d4.get('planOtherNoMon') == {'left': 1.0, 'right': 0}
      and d4.get('noiseOff') is True
      and (d4['noiseOffEar'].get('opts') or {}).get('noise') is True)

# ---- ⑤-5 언어 판별 (스크립트) ---- #
d5 = J(r'''
__out = {};
var J21 = window.jb221;
sl = 'ko'; tl = 'en';
__out.ko = J21.detectLang('안녕하세요');
__out.en = J21.detectLang('Hello there');
__out.ja = J21.detectLang('こんにちは');
__out.zh = J21.detectLang('你好吗');
__out.th = J21.detectLang('สวัสดีครับ');
sl = 'ko'; tl = 'vi';
__out.vi = J21.detectLang('Xin chào bạn');
sl = 'ko'; tl = 'es';
__out.es = J21.detectLang('¿Dónde está la estación?');
sl = 'ko'; tl = 'en';
JSON.stringify(__out);
''')
check('quickjs: 자동 언어 판별 — 한글 ko · 라틴 en · 가나 ja · 한자 zh · 태국 th · 베트남 vi · 스페인 es',
      d5.get('ko') == 'ko' and d5.get('en') == 'en' and d5.get('ja') == 'ja' and d5.get('zh') == 'zh'
      and d5.get('th') == 'th' and d5.get('vi') == 'vi' and d5.get('es') == 'es', str(d5))

# ---- ⑤-6 이어폰 모드 끄기 — 즉시 Native·서비스 해제 ---- #
d6 = J(r'''
__out = {};
var J21 = window.jb221;
__earCalls.length = 0; __btKeepCalls.length = 0;
__out.stop = J21.earStop();
__out.on = J21.earOn();
__out.earCalls = __earCalls.slice();
__out.btKeep = __btKeepCalls.slice();
__out.aborted = __lastSr() ? __lastSr().aborted : null;
__out.btnTx = __els['v221EarBtn'].textContent;
J21.earSheetOpen(); __out.sheetOpen = __els['v221EarSheet'].hidden === false;
J21.earSheetClose(); __out.sheetClosed = __els['v221EarSheet'].hidden === true;
JSON.stringify(__out);
''')
check('quickjs: 이어폰 모드 끄기 — setEarphoneMode(false) · 블루투스 유지 해제 · 인식기 abort · 버튼 원복 · 설정 시트 열기/닫기',
      d6.get('stop') is True and d6.get('on') is False
      and len(d6.get('earCalls') or []) == 1 and d6['earCalls'][0].get('on') is False
      and d6.get('btKeep') == [False] and d6.get('aborted') is True
      and d6.get('btnTx') == '🎧 핸즈프리 모드' and d6.get('sheetOpen') is True and d6.get('sheetClosed') is True)

# ---- ⑤-7 음성 SOS 토글 — PIN 미설정이면 #v220PinModal 먼저 · PIN 저장 후 ON ---- #
d7 = J(r'''
__out = {};
var J21 = window.jb221;
try{ localStorage.removeItem('jb220_sos_pin_v1'); localStorage.removeItem('jb202_pass_pin_v1'); localStorage.removeItem('jb221_voice_sos_on'); }catch(e0){}
J21.setVoiceOn(false);
__els['v221VoiceSosOn'].checked = true;
__out.r = J21.onVoiceChange();
__out.voice = J21.voiceOn();
__out.modal = __els['v220PinModal'].hidden === false;
__out.title = __els['v220PinTitle'].textContent;
__out.chkReset = __els['v221VoiceSosOn'].checked;
__out.lastToast = __toasts[__toasts.length - 1];
JSON.stringify(__out);
''')
check('quickjs: 음성 SOS 켜기 — PIN 미설정이면 #v220PinModal(설정) 먼저 · 토글은 OFF 유지 · 안내',
      d7.get('r') is False and d7.get('voice') is False and d7.get('modal') is True
      and d7.get('title') == '🔑 추적 중지 PIN 설정' and d7.get('chkReset') is False
      and '4자리' in (d7.get('lastToast') or ''))
d7b = J(r'''
__out = {};
var J21 = window.jb221;
__els['v220PinInput'].value = '4321';
__out.r1 = window.jb220.pinSubmit();
__out.desc2 = __els['v220PinDesc'].textContent;
__els['v220PinInput'].value = '4321';
__out.r2 = window.jb220.pinSubmit();
__out.voice = J21.voiceOn();
__out.modalClosed = __els['v220PinModal'].hidden === true;
__out.pinSaved = !!window.jb220.savedPin();
JSON.stringify(__out);
''')
check('quickjs: PIN 4321 저장(2단계 확인) → 음성 SOS 자동 ON',
      d7b.get('r1') is True and '한 번 더' in (d7b.get('desc2') or '')
      and d7b.get('r2') is True and d7b.get('voice') is True and d7b.get('modalClosed') is True and d7b.get('pinSaved') is True)

# ---- ⑤-8 매칭 규칙 — 기본 한국어 '살려' 어근 2회 + help me/헬프미 · 오작동 0 ---- #
d8 = J(r'''
__out = {};
var J21 = window.jb221;
dialogOn = true;
__store['jb221_voice_sos_on'] = '0'; J21.setVoiceOn(false); J21.reset();
function m(txt){ J21.reset(); return J21.feed(txt, true); }
__out.offDefault = m('살려주세요 살려주세요 Help me');
J21.setVoiceOn(true);
__out.one = m('살려주세요');
__out.helpOnly = m('Help me');
__out.otherPhrase = m('안녕하세요 오늘 날씨 좋네요');
__out.firedSoFar = J21.sosFired();
JSON.stringify(__out);
''')
check('quickjs: 기본 OFF 발동 0 · 살려 1회/Help me만/일상 대화 0 (오작동 방지)',
      d8.get('offDefault') is False and d8.get('one') is False and d8.get('helpOnly') is False
      and d8.get('otherPhrase') is False and d8.get('firedSoFar') is False)

d8b = J(r'''
__out = {};
var J21 = window.jb221;
__sms.length = 0; __sosCalls.length = 0; __sirenCalls.length = 0; __intervals.length = 0; __toasts.length = 0;
__store['jb220_sos_track_state_v1'] = null; delete __store['jb220_sos_track_state_v1'];
J21.reset();
__out.fires = [];
__out.f1 = J21.feed('살려주세요 살려주세요 Help me', true);
__out.sms1 = __sms.length; __out.sos1 = __sosCalls.map(function(c){ return c.path; });
__out.siren1 = __sirenCalls.slice();
__out.banner1 = (__els['v220TrackBannerSos'].hidden === false && __els['v220TrackBannerAi'].hidden === false);
__out.bannerTx = __els['v220TrackBannerSosTx'].textContent;
__out.stopTx = __els['v220TrackStopBtnSos'].textContent;
__out.loopIv = __intervals.filter(function(x){ return !x.dead; }).map(function(x){ return x.ms; });
JSON.stringify(__out);
''')
flush(ctx)
d8c = J(r'''
__out = {};
var J21 = window.jb221;
__out.state = window.jb220.readState();
__out.sms = __sms.slice();
__out.sos = __sosCalls.slice();
__out.loopIv = __ivMs.slice();
__out.startCount = __sosCalls.filter(function(c){ return c.path === '/sos-start'; }).length;
__out.sosBeforeAgain = __sosCalls.length;
__out.again = J21.fire();
__out.sosAfterAgain = __sosCalls.length;
JSON.stringify(__out);
''')
check('quickjs: 기본 암호 "살려주세요 살려주세요 Help me" 발동 → /sos-start 1회 + 30초 /sos-ping 루프 + 추적 링크 sms: + 🚨 사이렌',
      d8b.get('f1') is True and d8b.get('sos1') == ['/sos-start']
      and d8b.get('siren1') == ['start'] and d8b.get('banner1') is True
      and d8b.get('bannerTx') == '🚨 사이렌 · 📡 추적 중' and d8b.get('stopTx') == '⏹️ 중지'
      and 30000 in (d8c.get('loopIv') or [])
      and (d8c.get('state') or {}).get('active') is True
      and len(d8c.get('sms') or []) == 1 and 'sos-track?id=' in d8c['sms'][0].get('b', '')
      and d8c.get('again') is False and d8c.get('startCount') == 1 and d8c.get('sosAfterAgain') == d8c.get('sosBeforeAgain'),
      str(d8b)+' || '+str(d8c))
check('quickjs: 발동 직후 SMS — 저장 연락처 + 추적 링크 포함 · /sos-start 는 중복 호출 안 함',
      len(d8c.get('sms') or []) == 1 and d8c['sms'][0].get('p') == '+821012345678'
      and 'https://june-bee-ai.junseongwon544.workers.dev/sos-track?id=' in d8c['sms'][0].get('b', ''), str(d8c))

d8x = J(r'''
__out = {};
var J21 = window.jb221;
dialogOn = true;
J21.setVoiceOn(true);
function m(t){ J21.reset(); return J21.feed(t, true); }
__out.salrye2 = m('살려주세요 살려주세요');
__out.helpme2 = m('Help me Help me');
JSON.stringify(__out);
''')
check('quickjs: v307 OR 규칙 — 살려 2회만(Help me 없이) 발동 · helpme 2회만(살려 없이) 발동',
      d8x.get('salrye2') is True and d8x.get('helpme2') is True, str(d8x))

# ---- ⑤-9 변형 매칭 — 살려줘· 살려 · 헬프미 · 문장부호 · 8초 버퍼 ---- #
d9 = J(r'''
__out = {};
var J21 = window.jb221;
function m2(t){ J21.reset(); return J21.feed(t, true); }
__out.salryeojwo = m2('살려줘 살려줘 헬프미');
__out.salryeo = m2('살려 살려 Help me');
__out.punct = m2('살려 주세요... 살려줘!! help, me');
__out.lower = m2('살려주세요! 살려주세요? HELP ME');
__out.enDefault = m2('Help me Help me SOS');
__out.jaDefault = m2('助けて助けて、Help me');
__out.zhDefault = m2('救命 救命 Help me');
__out.thDefault = m2('ช่วยด้วยช่วยด้วย help me');
__out.viDefault = m2('Cứu tôi, Cứu tôi! Help me');
__out.esDefault = m2('Ayuda Ayuda Help me');
JSON.stringify(__out);
''')
check('quickjs: 변형 인식 — 살려줘 x2+헬프미 · 살려 x2+Help me · 문장부호/대소문자 · 7개국 기본 암호 모두 발동',
      all(d9.get(k) is True for k in ['salryeojwo', 'salryeo', 'punct', 'lower', 'enDefault', 'jaDefault', 'zhDefault', 'thDefault', 'viDefault', 'esDefault']),
      str(d9))

d10 = J(r'''
__out = {};
var J21 = window.jb221;
J21.reset(); __now = 1700000000000;
__out.a = J21.feed('살려주세요', true);
__now += 16000;
__out.b = J21.feed('살려주세요 Help me', true);   /* v307 15초 지난 첫 조각은 버퍼에서 빠짐 → 살려 1회만 */
__out.buf = J21.bufferText();
J21.reset(); __now += 1000;
__out.c = J21.feed('살려주세요', true);
__now += 3000;
__out.d = J21.feed('Help me', true);
__now += 3000;
__out.e = J21.feed('살려줘', true);
JSON.stringify(__out);
''')
check('quickjs: v307 15초 버퍼 — 16초 지난 조각은 만료(발동 0) · 15초 안의 조각들을 합쳐 매칭(발동)',
      d10.get('a') is False and d10.get('b') is False and d10.get('c') is False
      and d10.get('d') is False and d10.get('e') is True, str(d10.get('buf')))

d10b = J(r'''
__out = {};
var J21 = window.jb221;
__out.dialogOff = false;
J21.reset(); dialogOn = false;
__out.earOff = J21.feed('살려주세요 살려주세요 Help me', true);
dialogOn = true;
JSON.stringify(__out);
''')
check('quickjs: 자동 대화 모드·이어폰 모드가 모두 꺼져 있으면 매칭 안 함', d10b.get('earOff') is False)

# ---- ⑤-10 커스텀 암호 — 사용자가 입력한 토큰 기준으로만 ---- #
d11 = J(r'''
__out = {};
var J21 = window.jb221;
J21.reset();
J21.setCustomPhrase('도와줘 도와줘 SOS');
__out.custom = J21.customPhrase();
__out.defaultNo = J21.feed('살려주세요 살려주세요 Help me', true);
J21.reset();
__out.customYes = J21.feed('도와줘! 도와줘~ sos', true);
J21.reset();
J21.setCustomPhrase('살려줘 살려줘 Help me');
__out.oldNo = J21.feed('살려주세요 살려주세요 Help me', true);
J21.reset();
__out.newYes = J21.feed('살려줘 살려줘 헬프미', true);
JSON.stringify(__out);
''')
check('quickjs: 커스텀 암호 — 기본값에서 바꾸면 커스텀 토큰 기준으로만 매칭 (기본 암호는 발동 안 함)',
      d11.get('custom') == '도와줘 도와줘 SOS' and d11.get('defaultNo') is False and d11.get('customYes') is True
      and d11.get('oldNo') is False and d11.get('newYes') is True, str(d11))

d11b = J(r'''
__out = {};
var J21 = window.jb221;
__out.builtinSavesNone = (function(){ J21.setCustomPhrase('Help me Help me SOS'); return J21.customPhrase(); })();
J21.setCustomPhrase('도와줘 도와줘 SOS');
__els['v221VosPhrase'].value = '도와줘 도와줘 SOS';
__out.inputSaved = J21.onPhraseInput();
__out.custom1 = J21.customPhrase();
__out.reset = J21.onPhraseReset();
__out.custom2 = J21.customPhrase();
__out.taAfterReset = __els['v221VosPhrase'].value;
JSON.stringify(__out);
''')
check('quickjs: 암호 입력칸 저장/↺ 기본값 — 기본값과 같으면 커스텀 해제 · ↺ 누르면 기본 문구로 복원',
      d11b.get('builtinSavesNone') == '' and d11b.get('inputSaved') == '도와줘 도와줘 SOS' and d11b.get('custom1') == '도와줘 도와줘 SOS'
      and d11b.get('reset') is True and d11b.get('custom2') == '' and d11b.get('taAfterReset') == '살려주세요 살려주세요 Help me')

# ---- ⑤-11 이미 추적 중이면 /sos-start 중복 안 함 · 연락처 없으면 추적만 ---- #
d12 = J(r'''
__out = {};
var J21 = window.jb221;
J21.reset(); J21.sirenStop(); __sms.length = 0; __sosCalls.length = 0; __sirenCalls.length = 0;
window.jb220.writeState({ id:'existingid1234', writeToken:'t', trackUrl:'https://x/sos-track?id=existingid1234', startedAt:Date.now(), active:true });
__out.f = J21.fire();
JSON.stringify(__out);
''')
flush(ctx)
d12b = J(r'''
__out = {};
__out.calls = __sosCalls.map(function(c){ return c.path; });
__out.sms = __sms.slice();
__out.siren = __sirenCalls.slice();
JSON.stringify(__out);
''')
check('quickjs: 이미 추적 중이면 /sos-start 를 다시 열지 않고 기존 추적 링크로 문자만 · 사이렌은 울림',
      d12b.get('calls') == [] and len(d12b.get('sms') or []) == 1
      and 'https://x/sos-track?id=existingid1234' in d12b['sms'][0].get('b', '')
      and d12b.get('siren') == ['start'], str(d12b))

# ---- ⑤-12 ⏹️ 중지 — 지문 없이 4자리 PIN만 · 틀린 PIN 유지 · 맞으면 사이렌+추적 동시 종료 ---- #
d13 = J(r'''
__out = {};
var J21 = window.jb221;
__sirenCalls.length = 0; __sosCalls.length = 0; __toasts.length = 0; __sms.length = 0;
window.jb220.stopOpen();
__out.modalOpen = __els['v220PinModal'].hidden === false;
__out.title = __els['v220PinTitle'].textContent;
__out.okBtn = __els['v220PinOkBtn'].textContent;
__els['v220PinInput'].value = '0000';
__out.wrong = window.jb220.pinSubmit();
__out.msg = __els['v220PinMsg'].textContent;
__out.sirenStill = J21.sirenOn();
__out.stateStill = !!window.jb220.readState();
__out.stopCallsWrong = __sosCalls.filter(function(c){ return c.path === '/sos-stop'; }).length;
JSON.stringify(__out);
''')
check('quickjs: 배너 ⏹️ 중지 → PIN 창만 (제목 ⏹️ 실시간 위치 추적 중지) · 틀린 PIN 이면 사이렌·추적 유지',
      d13.get('modalOpen') is True and d13.get('title') == '⏹️ 실시간 위치 추적 중지'
      and d13.get('okBtn') == '⏹️ 추적 중지' and d13.get('wrong') is False
      and d13.get('msg') == 'PIN이 달라요' and d13.get('sirenStill') is True
      and d13.get('stateStill') is True and d13.get('stopCallsWrong') == 0)

d13b = J(r'''
__out = {};
var J21 = window.jb221;
__els['v220PinInput'].value = '4321';
__out.ok = window.jb220.pinSubmit();
__out.modalClosed = __els['v220PinModal'].hidden === true;
__out.siren = J21.sirenOn();
__out.state = window.jb220.readState();
__out.loop = window.jb220.isLooping();
__out.banners = (__els['v220TrackBannerSos'].hidden === true && __els['v220TrackBannerAi'].hidden === true);
__out.calls = __sosCalls.map(function(c){ return c.path; });
__out.sirenCalls = __sirenCalls.slice();
__out.toast = __toasts[__toasts.length - 1];
__out.firedAfter = J21.sosFired(); __out.activeAfter = J21.sosActive();
JSON.stringify(__out);
''')
check('quickjs: 맞는 PIN 4321 → /sos-stop · stopSosSiren · 사이렌·추적 동시 종료 · 배너 숨김 · 중지 안내',
      d13b.get('ok') is True and d13b.get('modalClosed') is True and d13b.get('siren') is False
      and d13b.get('state') is None and d13b.get('loop') is False and d13b.get('banners') is True
      and d13b.get('calls') == ['/sos-stop'] and d13b.get('sirenCalls') == ['stop']
      and '중지' in (d13b.get('toast') or '')
      and d13b.get('firedAfter') is False and d13b.get('activeAfter') is False,
      str([d13b.get('calls'), d13b.get('sirenCalls')]))

# ---- ⑤-13 사이렌만 울리는 중(추적 상태 없음)에도 ⏹️ 중지 → PIN 필수 ---- #
d14 = J(r'''
__out = {};
var J21 = window.jb221;
window.jb220.writeState(null); window.jb220.loopStop();
__sirenCalls.length = 0; __sosCalls.length = 0;
J21.sirenStart();
__out.banners = (__els['v220TrackBannerSos'].hidden === false && __els['v220TrackBannerAiTx'].textContent === '🚨 사이렌 · 📡 추적 중');
__out.stopTx = __els['v220TrackStopBtnSos'].textContent;
window.jb220.stopOpen();
__out.modalOpen = __els['v220PinModal'].hidden === false;
__els['v220PinInput'].value = '4321';
__out.ok = window.jb220.pinSubmit();
__out.siren = J21.sirenOn();
__out.bannersAfter = (__els['v220TrackBannerSos'].hidden === true && __els['v220TrackBannerAi'].hidden === true);
__out.sirenCalls = __sirenCalls.slice();
JSON.stringify(__out);
''')
check('quickjs: 추적 없이 사이렌만 울려도 배너 표시 · ⏹️ 중지 → PIN 확인 후 사이렌만 종료 (지문 0회)',
      d14.get('banners') is True and d14.get('stopTx') == '⏹️ 중지'
      and d14.get('modalOpen') is True and d14.get('ok') is True and d14.get('siren') is False
      and d14.get('bannersAfter') is True and d14.get('sirenCalls') == ['start', 'stop'])

# ---- ⑤-14 사이렌 설정 OFF · 비상 연락처 없음 ---- #
d15 = J(r'''
__out = {};
var J21 = window.jb221;
J21.reset(); __sms.length = 0; __sosCalls.length = 0; __sirenCalls.length = 0; __toasts.length = 0; __intervals.length = 0;
window.jb220.writeState(null); window.jb220.loopStop();
__els['v221SirenOn'].checked = false; J21.onSirenChange();
__out.sirenSetting = J21.sirenSettingOn();
__store['jb215_sos_v1'] = JSON.stringify({ contacts:'', msg:'', custom:false });
J21.fire();
JSON.stringify(__out);
''')
flush(ctx)
d15b = J(r'''
__out = {};
__out.sirenCalls = __sirenCalls.slice();
__out.siren = window.jb221.sirenOn();
__out.smsN = __sms.length;
__out.sos = __sosCalls.map(function(c){ return c.path; });
__out.state = !!window.jb220.readState();
__out.toast = __toasts[__toasts.length - 1]; __out.toastsJoined = __toasts.join(' | ');
__els['v221SirenOn'].checked = true; window.jb221.onSirenChange();
JSON.stringify(__out);
''')
check('quickjs: 사이렌 설정 OFF 면 사이렌 없이 추적만 · 비상 연락처 없으면 추적 시작 + 연락처 저장 안내',
      d15.get('sirenSetting') is False and d15b.get('sirenCalls') == [] and d15b.get('siren') is False
      and d15b.get('smsN') == 0 and (d15b.get('sos') or [])[:1] == ['/sos-start']
      and all(x in ('/sos-start', '/sos-ping') for x in (d15b.get('sos') or [])) and d15b.get('state') is True
      and '비상 연락처' in (d15b.get('toastsJoined') or ''), str(d15)+' || '+str(d15b))

# ---- ⑤-15 이어폰 모드에서 음성 SOS — 자동으로 버퍼에 들어가 발동 ---- #
d16 = J(r'''
__out = {};
var J21 = window.jb221;
window.jb220.writeState(null); window.jb220.loopStop(); J21.sirenStop(); J21.reset();
__sms.length = 0; __sosCalls.length = 0; __sirenCalls.length = 0; __intervals.length = 0;
dialogOn = false; __srInsts.length = 0; __stereoCalls.length = 0;
__store['jb215_sos_v1'] = JSON.stringify({ contacts:'+82 10-1234-5678', msg:'', custom:false });
J21.earStart();
__runTimers(0, 100);
__out.ear = J21.earOn();
__srEmit('살려주세요', false);
__out.afterOne = J21.sosFired();
__srEmit('살려주세요 살려주세요 Help me', false);
__out.afterInterim = J21.sosFired();
JSON.stringify(__out);
''')
flush(ctx)
d16b = J(r'''
__out = {};
__out.sos = __sosCalls.map(function(c){ return c.path; });
__out.siren = __sirenCalls.slice();
__out.sms = __sms.length;
__out.banner = __els['v220TrackBannerSos'].hidden === false;
window.jb221.earStop();
JSON.stringify(__out);
''')
check('quickjs: 이어폰 모드 중간 인식 텍스트에서도 음성 SOS 발동 (살려 x2 + Help me) → 추적·문자·사이렌',
      d16.get('ear') is True and d16.get('afterOne') is False and d16.get('afterInterim') is True
      and (d16b.get('sos') or [])[:1] == ['/sos-start'] and all(x in ('/sos-start', '/sos-ping') for x in (d16b.get('sos') or [])) and d16b.get('siren') == ['start']
      and d16b.get('sms') == 1 and d16b.get('banner') is True, str(d16)+' || '+str(d16b))

# ---- ⑤-16 영어 UI — v221 문구 한글 0건 ---- #
d17 = J(r'''
__out = {};
uiLang = 'en';
window.jb221.applyLang(); window.jb221.paintEar(); window.jb221.paintVoice();
__out.labels = [__els['v221EarBtn'].textContent, __els['v221EarTitle'].textContent, __els['v221EarDesc'].textContent,
  __els['v221EarOutBoth'].textContent, __els['v221EarOutSplit'].textContent,
  __els['v221VoiceSosLab'].textContent, __els['v221VoiceSosHint'].textContent, __els['v221SirenLab'].textContent,
  __els['v221SirenHint'].textContent, __els['v221VosPhraseLab'].textContent, __els['v221VosPhraseHint'].textContent,
  __els['v221VosResetBtn'].textContent];
__out.ph = __els['v221VosPhrase'].placeholder;
__out.sheetT = window.jb215.t('v221EarSheetT');
__out.stopT = window.jb215.t('v221StopAll');
__out.firedT = window.jb215.t('v221VoiceFired');
__out.sirenTx = window.jb215.t('v221SirenTracking');
uiLang = 'ko'; window.jb221.applyLang(); window.jb221.paintVoice();
JSON.stringify(__out);
''')
all17 = [x for x in (d17.get('labels') or []) if isinstance(x, str)] + [d17.get('ph') or '', d17.get('stopT') or '', d17.get('firedT') or '', d17.get('sirenTx') or '']
check('quickjs: 영어 UI — v221 이어폰·설정 시트·음성 SOS·사이렌·중지 문구 모두 영어 · 한글 0건',
      all(x.strip() for x in all17) and not any(HANGUL.search(x) for x in all17)
      and d17['labels'][0] == '🎧 Hands-free mode' and d17['labels'][5] == '🎙️ Voice SOS detection'
      and d17.get('stopT') == '⏹️ Stop' and 'PIN' in (d17.get('firedT') or ''),
      str([x[:20] for x in all17[:4]]))

# ======================================================================
print('\n' + '=' * 74)
print('%d개 검사 · 실패 %d개' % (checks[0], len(fails)))
if fails:
    print('실패 목록:')
    for f in fails:
        print('  -', f)
    sys.exit(1)
print('v221 모든 검사 통과 ✅')
