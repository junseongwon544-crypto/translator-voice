# -*- coding: utf-8 -*-
"""v222 검사 — 🔊 읽어주기·🎧 이어폰 한 줄 배치 · 👆 이어폰 원터치 차례 바꾸기 · 🎵 여행 BGM + 자동 덕킹

  ① 버전: versionCode 248 / versionName 1.0.56 · 1.0.56 9군데 · v222 공지 7개 국어 맨 위 · esprima · assets 일치
  ② 한 줄 배치: .v222mgmtrow (🔊 읽어주기 · 🎧 이어폰 PRO · 🎵 BGM · ⚙️) — 컴팩트 패딩/폰트/nowrap · 짧은 라벨
       · 자동 대화 모드(.dlgrow)는 그대로 · #v221EarBtn::after PRO 배지 유지
  ③ 👆 이어폰 원터치: #v221EarCard 안 #v222OneTouchChk(기본 checked) · 7개 국어 i18n
       · Android EarphoneForegroundService: MediaSession(setActive true · STATE_PLAYING · 미디어 키 6종 가로채기 ·
         onDestroy → setActive(false)+release) · MainActivity.dispatchEarphoneOneTouch → window.jb222EarphoneSwapTurn
       · JS: 이어폰 모드 + 토글 ON 일 때만 swapLangs() 로 차례 반전 · 토스트(🔄 순서 바꿈: …) + 진동 + 짧은 비프
  ④ 🎵 내 음악 플레이어 (v226): 내장 BGM 3곡 제거 → 폰에 저장된 음악(audio/* · multiple) 불러오기 · <audio> 재생
       (📂 내 음악 열기 · ▶️/⏸️ · ⏮️/⏭️ · 🔁 반복 · 곡 이름 #v222BgmNow · 볼륨 range) · 7개 국어 i18n
       · 자동 덕킹: 음성 입력·번역·TTS → 원래 볼륨의 6%(5~8%) 로 즉시 낮춤 · 60,000ms 조용해야 부드럽게 회복
       · TTS(speakText · v221EarSpeak) · 음성인식 onresult · translateQ/translate · startListen/dialogStart 훅
  ⑤ quickjs: 한 줄 라벨 7개 국어 · 원터치 차례 반전/토글 OFF/이어폰 OFF · 내 음악 불러오기/다음 곡/반복/볼륨 · 덕킹 6% 유지 ·
       1분 타이머 리셋 · 60초 뒤 부드러운 회복 · 영어 UI 한글 0건

  python3 tests/v222_layout_bgm_onetouch.py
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
MANIFEST_P = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'AndroidManifest.xml')
MANIFEST = open(MANIFEST_P, encoding='utf-8').read() if os.path.exists(MANIFEST_P) else ''
SRC = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice')


def kt(name):
    p = os.path.join(SRC, name)
    return open(p, encoding='utf-8').read() if os.path.exists(p) else ''


MAIN_KT = kt('MainActivity.kt')
EAR_KT = kt('EarphoneForegroundService.kt')

NONKO = ['en', 'ja', 'zh', 'th', 'vi', 'es']
LANGS = ['ko'] + NONKO
HANGUL = re.compile(r'[\uac00-\ud7af]')
checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-96s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-96s %s' % (name, detail))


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


print('v222 검사 —', path)

# ======================================================================
print('\n[① 버전 · 파일 · 문법 · 공지 · BGM 파일]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([\d.]+)"', GRADLE_TXT)
check('gradle versionCode 256', vc is not None and int(vc.group(1)) == 256, vc.group(1) if vc else '')
check('gradle versionName 1.0.56', vn is not None and vn.group(1) == '1.0.56', vn.group(1) if vn else '')
check('푸터 1.0.56', '<div class="footver">June bee Version 1.0.56</div>' in html)
check('여행비서 버전 표기 1.0.56', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.56<', html) is not None)
check('appVersion 7개 국어 = 1.0.56',
      re.search(r"appVersion:\{ko:'June bee Version 1\.0\.56'[^}]*es:'June bee Version 1\.0\.56'\}", html) is not None)
check('1.0.56 는 9군데 (푸터·여행비서·appVersion 7개)', html.count('1.0.56') == 9, str(html.count('1.0.56')))
check('1.0.21 잔재 0', html.count('1.0.21') == 0, str(html.count('1.0.21')))
check('v222 공지 카드 7개 국어', html.count('✨ June bee v222 ') == 7, str(html.count('✨ June bee v222 ')))
cards = re.findall(r'✨ June bee v222 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v222 공지 카드 7장 추출', len(cards) == 7, str(len(cards)))
badc = [c[:24] for idx, c in enumerate(cards) if idx > 0 and HANGUL.search(c)]
check('v222 공지 비한국어 6장 한국어 0건', len(cards) == 7 and not badc, str(badc[:3]))
check('v226 공지가 각 언어 맨 위(v225 카드보다 앞) · v223·v222·v221 카드도 7개 국어 유지',
      html.find('✨ June bee v229 ') < html.find('✨ June bee v227 ')
      and html.count('✨ June bee v234 ') == 7
      and html.count('✨ June bee v223 ') == 7 and html.count('✨ June bee v222 ') == 7 and html.count('✨ June bee v221 ') == 7)
check('v222 공지 한국어 — 한 줄 배치·여행 BGM 3곡·6% 덕킹·1분 회복·이어폰 원터치',
      len(cards) == 7 and all(k in cards[0] for k in ['읽어주기', '이어폰 모드', '같은 줄', '여행 BGM', '카페 로파이', '해변 힐링', '밤 비행기', '재생', '볼륨', '6%', '1분', '원래 볼륨', '이어폰 원터치', '화면 꺼짐']),
      (cards[0][:80] if cards else ''))
check('v222 공지 비한국어에 one row / BGM / 6% / one-touch 문구', len(cards) == 7 and all(
    any(k in cards[i] for k in ks) for i, ks in [
        (1, ['one row', 'Travel BGM', 'Cafe Lo-fi', 'Beach Healing', 'Night Flight', '6%', 'one-touch']),
        (2, ['1行', '旅のBGM', 'カフェ ローファイ', '6%', 'ワンタッチ']),
        (3, ['一行', '旅行 BGM', '咖啡馆 Lo-fi', '6%', '一键']),
        (4, ['บรรทัดเดียวกัน', 'BGM', 'คาเฟ่โลไฟ', '6%', 'ครั้งเดียว']),
        (5, ['cùng một dòng', 'BGM', 'Cafe Lo-fi', '6%', 'một nút']),
        (6, ['una sola fila', 'BGM', 'Cafe Lo-fi', '6%', 'Un toque'])]))
blocks_js = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js = True
for bi, b in enumerate(blocks_js):
    try:
        esprima.parseScript(b)
    except Exception as e:
        ok_js = False
        print('     esprima block %d:' % bi, str(e)[:160])
check('esprima — 모든 <script>', ok_js, '스크립트 %d블록' % len(blocks_js))
check('assets/index.html 과 바이트 동일', os.path.exists(ASSETS) and open(ASSETS, 'rb').read() == open(path, 'rb').read())

# v226: 내장 BGM 3곡 제거 — 폰에 저장된 내 음악(audio/*)을 <audio> 로 재생
check('v226 내장 BGM 3곡 제거 — cafe/beach/flight-loop.mp3 · V222_BGM_TRACKS · 카페 로파이 참조 0',
      'bgm/cafe-loop.mp3' not in html and 'bgm/beach-loop.mp3' not in html and 'bgm/flight-loop.mp3' not in html
      and 'V222_BGM_TRACKS' not in html and '☕ 카페 로파이' not in html.split('noticeBody')[0]
      and 'id="v222BgmTrack"' not in html)

# ======================================================================
print('\n[② 한 줄 배치 — 마크업 · CSS · 라벨]')
# ======================================================================
row = cut('<div class="dlgrow v222mgmtrow" id="v222ModeRow">', '<div class="offpack" id="offpack"', html)
check('#v222ModeRow — 🔊 읽어주기 · 🎧 이어폰(PRO) · ⚙️ 가 같은 한 줄 안에 (v235: 🎵 BGM 버튼 제거)',
      all(x in row for x in ['id="autoReadBtn"', 'id="v221EarBtn"', 'id="v221EarSetBtn"'])
      and 'id="v222BgmBtn"' not in row
      and row.find('id="autoReadBtn"') < row.find('id="v221EarBtn"') < row.find('id="v221EarSetBtn"'))
check('v234 첫 화면 다이어트 — 📣 읽어주기 아이콘만 · 🎧 이어폰 모드 (긴 옛 문구 제거)',
      'id="autoReadBtn" aria-pressed="true" aria-label="읽어주기" title="읽어주기">📣</button>' in html
      and 'id="v221EarBtn" aria-pressed="false"><span class="v256EarIn"><span class="v256EarLab" id="v256EarLab">🎧 이어폰 모드</span>' in html
      and 'v256EarState' in html and 'v256EarLive' in html and 'v256EarSw' in html
      and '번역되면 자동으로 읽어 줌 · 켜짐</button>' not in html)
check('자동 대화 모드 .dlgrow (v256: 📷·🖼️ 양옆 버튼과 같은 줄 · v256dlgrow)', '<div class="dlgrow v256dlgrow">' in html
      and '<button class="dlg" id="dialogBtn">🔁 자동 대화 모드</button>' in html
      and html.find('id="v178CamBtn"') < html.find('id="dialogBtn"') < html.find('id="v178AlbumBtn"'))
check('CSS — .dlgrow.v222mgmtrow 한 줄 flex · 컴팩트 패딩/폰트(12px) · nowrap · PRO 배지 유지 · ⚙️ 34px',
      '.dlgrow.v222mgmtrow{display:flex' not in html
      and '.dlgrow.v222mgmtrow{' in html and '.dlgrow{' in html and 'display:flex' in cut('  .dlgrow{', '}', html)
      and '.v222mgmtrow .dlg{flex:1 1 0;min-width:0;padding:9px 5px;border-radius:12px;font-size:12px;font-weight:900;line-height:1.2;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' in html
      and '.v222mgmtrow #v221EarBtn::after{' in html
      and '#v221EarBtn::after{content:\'👑 PREMIUM\'' in html
      and '.v222mgmtrow #v221EarSetBtn{flex:0 0 34px' in html and '#v222BgmBtn' not in html
      and '/* ==== v222 ' in html and '/* ==== /v222 ==== */' in html)
check('paintAutoRead — v222ReadOn/Off 사용 · paintEar — v222Ear 사용',
      "v215T(autoRead ? 'v222ReadOn' : 'v222ReadOff')" in html and "var earLab256 = v215T('v222Ear');" in html
      and "btn.textContent = v221EarOn ? (earLab256 + earSt256) : earLab256;" in html)
check('v235 — 앱 안 음악 플레이어 UI 제거: #v222BgmBar · 재생/이전/다음/반복/열기/곡이름/볼륨/닫기 · <audio> · 파일 입력 모두 화면에서 빠졌다',
      all(x not in html for x in ['id="v222BgmBar"', 'id="v222BgmPlayBtn"', 'id="v222BgmPrevBtn"',
                                  'id="v222BgmNextBtn"', 'id="v222BgmRepeatBtn"', 'id="v222BgmOpenBtn"',
                                  'id="v222BgmFile"', 'id="v222BgmAudio"', 'id="v222BgmNow"',
                                  'id="v222BgmVol"', 'id="v222BgmClose"']))
check('v235 — 🎵 BGM 버튼도 화면에서 제거 (모드 줄은 📣 · 🎧 · ⚙️ 만)', 'id="v222BgmBtn"' not in html)

# ======================================================================
print('\n[③ i18n — v222 키 7개 국어 · 한글 0건]')
# ======================================================================
i_txt = cut('  var V215_I18N = {', '\n  };', html)
v222k = ['v222ReadOn', 'v222ReadOff', 'v222Ear', 'v222OneTouch', 'v222OneTouchHint', 'v222Swapped',
         'v222BgmTip', 'v222BgmPlay', 'v222BgmPause', 'v222BgmOpen', 'v222BgmEmpty', 'v222BgmRepeat',
         'v222BgmPrev', 'v222BgmNext', 'v222BgmVol', 'v222BgmClose']
lines = i_txt.split('\n')
keys_all = {}
for ln in lines:
    m = re.match(r'\s{4}([A-Za-z0-9_]+):\{(.*)\},?\s*$', ln)
    if m:
        keys_all[m.group(1)] = m.group(2)
check('V215_I18N v222 키 %d개 모두 존재' % len(v222k), all(k in keys_all for k in v222k), str([k for k in v222k if k not in keys_all][:4]))
bad7, nohang = [], []
for k in v222k:
    body = keys_all.get(k, '')
    for lg in LANGS:
        mm = re.search(r"(?:^|, )%s:'((?:[^'\\]|\\.)*)'" % lg, body)
        if not mm or not mm.group(1).strip():
            bad7.append(k + '.' + lg)
        elif lg != 'ko' and HANGUL.search(mm.group(1)):
            nohang.append(k + '.' + lg)
check('V215_I18N v222 키 — 7개 국어 값 완비 · 비한국어 한글 0건', not bad7 and not nohang, str((bad7[:3], nohang[:3])))
check('v222 라벨 문구 — 🔊 읽어주기 · 🎧 이어폰 · 👆 이어폰 원터치로 순서 바꾸기 · 🔄 순서 바꿈 · v226 📂 내 음악 열기/반복/이전/다음',
      "v222ReadOn:{ko:'🔊 읽어주기'" in i_txt and "v222Ear:{ko:'🎧 이어폰 모드'" in i_txt
      and "v222OneTouch:{ko:'👆 이어폰 원터치로 순서 바꾸기'" in i_txt
      and "v222Swapped:{ko:'🔄 순서 바꿈: {my} → {other}'" in i_txt
      and "v222BgmOpen:{ko:'📂 내 음악 열기'" in i_txt and "v222BgmEmpty:{ko:'📂 음악을 불러와 주세요'" in i_txt
      and "v222BgmRepeat:{ko:'🔁 반복'" in i_txt and "v222BgmPrev:{ko:'⏮️ 이전 곡'" in i_txt
      and "v222BgmNext:{ko:'⏭️ 다음 곡'" in i_txt)

# ======================================================================
print('\n[④ 👆 이어폰 원터치 — 시트 · JS · Android MediaSession]')
# ======================================================================
sheet = cut('<div id="v221EarSheet" hidden>', '<!-- ==== v163 🌤️ 지금 여기 날씨', html)
check('#v221EarCard 안 👆 이어폰 원터치 체크박스(기본 checked) + 안내',
      'id="v222OneTouchChk"' in sheet and re.search(r'id="v222OneTouchChk"[^>]*checked', sheet) is not None
      and 'id="v222OneTouchLab">👆 이어폰 원터치로 순서 바꾸기<' in sheet
      and 'id="v222OneTouchHint"' in sheet
      and sheet.find('id="v222OneTouchChk"') < sheet.find('id="v221EarCloseBtn"'))
check('저장 키 — V222_LS_EAR_ONE = jb222_ear_oneswap_v1 · 기본 ON(값 !== \'0\')',
      "V222_LS_EAR_ONE = 'jb222_ear_oneswap_v1'" in html
      and "function v222OneTouchOn(){ return v221LsGet(V222_LS_EAR_ONE) !== '0'; }" in html)
swap_src = nocomment(func_src(html, 'v222EarSwapTurn'))
check('v222EarSwapTurn — 이어폰 모드 + 토글 ON 일 때만 · swapLangs() · 토스트 {my}→{other} · 진동 45 · 짧은 비프',
      'if(!v221EarOn) return false;' in swap_src and 'if(!v222OneTouchOn()) return false;' in swap_src
      and 'swapLangs()' in swap_src and "v215T('v222Swapped', { my: nm(after[0]), other: nm(after[1]) })" in swap_src
      and 'navigator.vibrate(45)' in swap_src and 'v222SwapBeep()' in swap_src)
check('window.jb222EarphoneSwapTurn = v222EarSwapTurn 노출', 'window.jb222EarphoneSwapTurn = v222EarSwapTurn;' in html)
beep_src = nocomment(func_src(html, 'v222SwapBeep'))
check('v222SwapBeep — WebAudio 오실레이터 880Hz ~0.1초 조용한 확인음 (실패 시 무시)',
      'createOscillator' in beep_src and '880' in beep_src and '0.05' in beep_src and 'try{' in beep_src)
check('paintEar — 원터치 체크박스 상태·라벨·안내 7개 국어 갱신',
      "v221SetTx('v222OneTouchLab', v215T('v222OneTouch'))" in html
      and "v221SetTx('v222OneTouchHint', v215T('v222OneTouchHint'))" in html)
check('v222Wire — v222OneTouchChk change 연결', "on('v222OneTouchChk', 'change', v222OneTouchChange)" in html)

# Android — EarphoneForegroundService MediaSession
check('EarphoneForegroundService.kt — MediaSession + PlaybackState.STATE_PLAYING + setActive(true) · onDestroy → setActive(false)+release()',
      'import android.media.session.MediaSession' in EAR_KT and 'PlaybackState.STATE_PLAYING' in EAR_KT
      and 'ms.isActive = true' in EAR_KT and 'ms.isActive = false' in EAR_KT and 'ms.release()' in EAR_KT
      and 'startMediaSession()' in EAR_KT and 'stopMediaSession()' in EAR_KT
      and 'stopMediaSession()' in cut('override fun onDestroy()', 'override fun onBind', EAR_KT))
check('EarphoneForegroundService.kt — 미디어 버튼 6키 가로채기 (PLAY_PAUSE·PLAY·PAUSE·HEADSETHOOK·NEXT·PREVIOUS) → dispatchEarphoneOneTouch',
      all(k in EAR_KT for k in ['KEYCODE_MEDIA_PLAY_PAUSE', 'KEYCODE_MEDIA_PLAY', 'KEYCODE_MEDIA_PAUSE',
                                'KEYCODE_HEADSETHOOK', 'KEYCODE_MEDIA_NEXT', 'KEYCODE_MEDIA_PREVIOUS'])
      and 'override fun onMediaButtonEvent' in EAR_KT and 'MainActivity.dispatchEarphoneOneTouch(code)' in EAR_KT
      and 'onPlay()' in EAR_KT and 'onSkipToNext()' in EAR_KT)
check('MainActivity.kt — dispatchEarphoneOneTouch · earphoneHostRef 약한 참조 · onCreate 등록/onDestroy 해제 · jb222EarphoneSwapTurn 평가',
      'fun dispatchEarphoneOneTouch(keyCode: Int)' in MAIN_KT and 'earphoneHostRef' in MAIN_KT
      and 'window.jb222EarphoneSwapTurn' in MAIN_KT and 'WeakReference' in MAIN_KT
      and 'earphoneHostRef = java.lang.ref.WeakReference(this)' in MAIN_KT
      and 'earphoneHostRef?.get() === this' in MAIN_KT)
check('Manifest — VIBRATE 일반 권한 추가 (새 런타임/민감 권한 없음)',
      'android.permission.VIBRATE' in MANIFEST and 'ACCESS_BACKGROUND_LOCATION' not in MANIFEST
      and MANIFEST.count('android.permission.RECORD_AUDIO') == 1 and 'READ_SMS' not in MANIFEST and 'SEND_SMS' not in MANIFEST)

# ======================================================================
print('\n[⑤ 🎵 여행 BGM — 상수 · 덕킹 6% · 60초 유지 · 부드러운 회복 · 훅]')
# ======================================================================
check('상수 — V222_BGM_DUCK = 0.06 (5~8%) · V222_BGM_HOLD_MS = 60000 (1분)',
      'var V222_BGM_DUCK = 0.06;' in html and 'var V222_BGM_HOLD_MS = 60000;' in html)
check('v235 — 음악 플레이어 엔진(재생·다음 곡·반복·덕킹)은 코드에만 남고 화면 요소는 없다 (null-safe)',
      'id="v222BgmAudio"' not in html and 'id="v222BgmFile"' not in html
      and 'function v222BgmSetFiles(files)' in html and 'function v222BgmOnEnded()' in html
      and 'function v222BgmEnsure()' in html and 'if(v222BgmAudio) return v222BgmAudio;' in html
      and 'var el = v215El(\'v222BgmAudio\');' in html)
duck_src = nocomment(func_src(html, 'v222BgmDuckTouch'))
check('v222BgmDuckTouch — 즉시 6% 로 낮춤(v222BgmApply(40)) · 60초 타이머 리셋(setTimeout(..., V222_BGM_HOLD_MS)) · 만료 시 ducked=false + 500ms 부드러운 회복',
      'v222BgmDucked = true;' in duck_src and 'clearTimeout(v222BgmDuckTimer)' in duck_src
      and 'V222_BGM_HOLD_MS' in duck_src and 'v222BgmDucked = false; v222BgmApply(500);' in duck_src
      and 'if(v222BgmAudio){ v222BgmApply(40); }' in duck_src)
ramp_src = nocomment(func_src(html, 'v222BgmRamp'))
check('v222BgmRamp — 60ms 이하 즉시 · 그 외 setInterval 단계적(부드러운) 볼륨 변화',
      'if(!(dur > 60)){ try{ a.volume = target; }catch(e1){} v222BgmCurVol = target; return true; }' in ramp_src
      and 'setInterval(function(){' in ramp_src and 'steps = 12' in ramp_src)
target_src = nocomment(func_src(html, 'v222BgmTarget'))
check('v222BgmTarget — 덕킹 중 원래 볼륨 × 0.06 · 평소 원래 볼륨',
      'v222BgmVolBase * (v222BgmDucked ? V222_BGM_DUCK : 1)' in target_src)
# hooks
check('speakText — 시작·beatDone 에서 v222BgmDuckTouch 호출', nocomment(func_src(html, 'speakText')).count('v222BgmDuckTouch()') >= 2)
check('v221EarSpeak — 시작·done 에서 v222BgmDuckTouch 호출', nocomment(func_src(html, 'v221EarSpeak')).count('v222BgmDuckTouch()') >= 2)
check('stopSpeak · translateQ · translate · startListen · dialogStart · v221EarStart 에서 v222BgmDuckTouch 호출',
      all('v222BgmDuckTouch()' in nocomment(func_src(html, fn)) for fn in ['stopSpeak', 'translateQ', 'translate', 'startListen', 'dialogStart', 'v221EarStart']))
check('음성인식 onresult 3곳(수동 · 자동 대화 · 이어폰 모드) 에서 v222BgmDuckTouch 호출',
      html.count("try{ if(typeof v222BgmDuckTouch === 'function') v222BgmDuckTouch(); }catch(eBgm){}") >= 8)
wire_src = cut('(function v222Wire(){', '})();', html)
check('v222Wire — 🎵 BGM 버튼 · ▶️/⏸️ · ⏮️/⏭️ · 🔁 · 📂 열기 · 파일 change · ✕ 닫기 · 볼륨 range(input/change) 연결',
      all(x in wire_src for x in ["on('v222BgmBtn', 'click', v222BgmToggleBtn)", "on('v222BgmPlayBtn', 'click', v222BgmTogglePlay)",
                                  "on('v222BgmPrevBtn', 'click', v222BgmPrev)", "on('v222BgmNextBtn', 'click', v222BgmNext)",
                                  "on('v222BgmRepeatBtn', 'click', v222BgmToggleRepeat)", "on('v222BgmOpenBtn', 'click', v222BgmPickFiles)",
                                  "on('v222BgmFile', 'change'", "on('v222BgmClose', 'click', v222BgmCloseBar)",
                                  "on('v222BgmVol', 'input'", "on('v222BgmVol', 'change'"]))
check('v221ApplyLang — v222BgmPaint 로 BGM 라벨도 언어 전환', 'v222BgmPaint()' in func_src(html, 'v221ApplyLang'))

# ======================================================================
print('\n[⑥ quickjs — 라벨 · 원터치 · BGM · 덕킹]')
# ======================================================================
_s = html.find('/* ==== v215 🪭 부드러운 부채꼴 퀵 메뉴 · 🌤️ 날씨/🆘 SOS 퀵 메뉴 · 비상 연락처 · 라이브 HUD')
_e = html.find('/* ==== /v215 ==== */', _s)
V215_JS = html[_s:_e]
check('v215~v222 JS 블록 추출', len(V215_JS) > 150000 and 'function v222EarSwapTurn' in V215_JS
      and 'function v222BgmDuckTouch' in V215_JS, str(len(V215_JS)))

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
 'v221VosPhraseLab','v221VosPhrase','v221VosPhraseHint','v221VosResetBtn',
 'v222OneTouchChk','v222OneTouchLab','v222OneTouchHint','v222BgmBtn','v222BgmBar','v222BgmPlayBtn',
 'v222BgmPrevBtn','v222BgmNextBtn','v222BgmRepeatBtn','v222BgmOpenBtn','v222BgmFile','v222BgmNow','v222BgmAudio',
 'v222BgmVol','v222BgmVolIco','v222BgmClose','autoReadBtn'].forEach(__el2);
__els['v220PinModal'].hidden = true;
__els['v220TrackBannerSos'].hidden = true;
__els['v220TrackBannerAi'].hidden = true;
__els['v221EarSheet'].hidden = true;
__els['v221EarNoiseChk'].checked = true;
__els['v221EarMonChk'].checked = true;
__els['v221SirenOn'].checked = true;
__els['v222OneTouchChk'].checked = true;
__els['v222BgmBar'].hidden = true;
__els['v222BgmFile'].files = null;
__els['v222BgmFile'].clicked = 0;
__els['v222BgmFile'].click = function(){ this.clicked++; };
var __bgmAudioEl = __els['v222BgmAudio'];
__bgmAudioEl.src = ''; __bgmAudioEl.volume = 1; __bgmAudioEl.loop = false; __bgmAudioEl.paused = true; __bgmAudioEl.currentTime = 0;
__bgmAudioEl._p = 0; __bgmAudioEl._q = 0;
__bgmAudioEl.play = function(){ this.paused = false; this._p++; return Promise.resolve(); };
__bgmAudioEl.pause = function(){ this.paused = true; this._q++; };
__bgmAudioEl.load = function(){};
var URL = { createObjectURL:function(f){ return 'blob:jb/' + (f && f.name ? f.name : 'file'); }, revokeObjectURL:function(u){} };
__els['autoReadBtn'].textContent = '🔊 읽어주기';
Object.keys(__els).forEach(function(k){ var cl = __els[k].classList; if(cl && !cl.toggle) cl.toggle = function(c, f){ if(f === undefined) f = !cl.contains(c); if(f) cl.add(c); else cl.remove(c); return !!f; }; });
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

/* v221/v222 네이티브 다리 모의 */
var __earCalls = [], __stereoCalls = [], __sirenCalls = [], __btKeepCalls = [], __spokenStop = 0;
AND.sr = true;
AND.setEarphoneMode = function(on, opts){ __earCalls.push({ on: !!on, opts: opts }); return true; };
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

/* 🎵 BGM Audio · AudioContext 모의 */
var __audios = [], __beepStart = 0;
function Audio(){ this.src=''; this.loop=false; this.preload=''; this.volume=1; this.paused=true; this._p=0; this._q=0; __audios.push(this); }
Audio.prototype.play = function(){ this.paused=false; this._p++; return Promise.resolve(); };
Audio.prototype.pause = function(){ this.paused=true; this._q++; };
Audio.prototype.load = function(){};
function AudioContext(){
  this.state = 'running'; this.currentTime = 0; this.destination = {};
  var self = this;
  this.createOscillator = function(){ return { type:'', frequency:{ value:0 }, connect:function(){}, start:function(){ __beepStart++; }, stop:function(){} }; };
  this.createGain = function(){ return { gain:{ setValueAtTime:function(){}, exponentialRampToValueAtTime:function(){} }, connect:function(){} }; };
  this.resume = function(){ return Promise.resolve(); };
}
window.AudioContext = AudioContext;

var speaking = false;
function paintStopBtns(){}
var dialogOn = false;
var sl = 'ko', tl = 'en';
function swapLangs(){ var t = sl; sl = tl; tl = t; }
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
function stopDialog(){ dialogOn = false; }
function stopRecog(){}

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
function __aliveTimers(ms){ var n = 0; for(var i=0;i<__timers.length;i++){ if(!__timers[i].dead && __timers[i].ms === ms) n++; } return n; }
function __driveIntervals(times){ for(var n=0;n<times;n++){ var list = __intervals.slice(); for(var i=0;i<list.length;i++){ var it = list[i]; if(!it.dead) it.fn(); } } }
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


ctx = quickjs.Context()
ctx.eval(MOCK)
ctx.eval(HARNESS)
ctx.eval(V215_JS)
flush(ctx)


def J(code):
    return json.loads(ctx.eval(code))


# ---- ⑥-1 초기 · 라벨 · 시트 체크박스 ----
d0 = J(r'''
__out = {};
var J22 = window.jb222, J21 = window.jb221;
__out.has = !!(J22 && J22.bgm && window.jb222EarphoneSwapTurn);
__out.earTx = __els['v221EarBtn'].textContent;
__out.oneChk = __els['v222OneTouchChk'].checked;
__out.oneOn = J22.oneTouchOn();
__out.oneLab = __els['v222OneTouchLab'].textContent;
__out.oneHint = __els['v222OneTouchHint'].textContent;
__out.bgmIdx = J22.bgm.idx(); __out.bgmVol = J22.bgm.volumeBase();
__out.bgmPlaying = J22.bgm.playing(); __out.barHidden = __els['v222BgmBar'].hidden;
__out.duckPct = J22.bgm.duckPct(); __out.holdMs = J22.bgm.holdMs();
__out.list = J22.bgm.list(); __out.count = J22.bgm.count();
__out.now = __els['v222BgmNow'].textContent; __out.openTx = __els['v222BgmOpenBtn'].textContent;
__out.repeatOn = J22.bgm.repeatOn();
JSON.stringify(__out);
''')
check('quickjs: 초기 — 🎧 이어폰(짧은 라벨) · 원터치 기본 ON · 내 음악 0곡/바 숨김 · 📂 내 음악 열기 · 덕킹 0.06 · 60000ms',
      d0.get('has') is True and d0.get('earTx') == '🎧 이어폰 모드' and d0.get('oneChk') is True and d0.get('oneOn') is True
      and d0.get('oneLab') == '👆 이어폰 원터치로 순서 바꾸기' and d0.get('bgmIdx') == 0
      and abs(d0.get('bgmVol', 0) - 0.45) < 1e-9 and d0.get('bgmPlaying') is False and d0.get('barHidden') is True
      and abs(d0.get('duckPct', 0) - 0.06) < 1e-9 and d0.get('holdMs') == 60000
      and d0.get('count') == 0 and d0.get('list') == [] and d0.get('now') == '📂 음악을 불러와 주세요'
      and d0.get('openTx') == '📂 내 음악 열기' and d0.get('repeatOn') is False, str(d0))

# ---- ⑥-2 원터치 — 이어폰 OFF 시 무시 · ON 시 차례 반전 + 토스트 + 진동 + 비프 ----
d1 = J(r'''
__out = {};
var J22 = window.jb222, J21 = window.jb221;
sl = 'ko'; tl = 'en';
__out.off = window.jb222EarphoneSwapTurn();
__out.pairOff = [sl, tl];
J21.earStart();
v221SetOutMode('split');   /* v254 🔔 차례 알림음 — L/R 분리(split)일 때만 울린다 */
__toasts.length = 0; __vib.length = 0; __beepStart = 0;
sl = 'ko'; tl = 'en';
__out.on = window.jb222EarphoneSwapTurn();
__out.pair = [sl, tl];
__out.toast = __toasts[__toasts.length - 1];
__out.vib = __vib.slice();
__out.beep = __beepStart;
/* 두 번째 원터치 — 원래대로 */
__out.on2 = window.jb222EarphoneSwapTurn();
__out.pair2 = [sl, tl];
/* 토글 OFF 면 차례 안 바뀜 */
__out.setOff = J22.setOneTouch(false);
__out.oneOff = J22.oneTouchOn();
__out.swOff = window.jb222EarphoneSwapTurn();
__out.pair3 = [sl, tl];
J22.setOneTouch(true);
__out.oneBack = J22.oneTouchOn();
J21.earStop();
JSON.stringify(__out);
''')
check('quickjs: 원터치 — 이어폰 OFF 면 false · 이어폰 ON 이면 차례 반전(ko→en ⇄ en→ko) · 토스트 "🔄 순서 바꿈: …" · 진동 45 · 비프 1회',
      d1.get('off') is False and d1.get('pairOff') == ['ko', 'en']
      and d1.get('on') is True and d1.get('pair') == ['en', 'ko']
      and (d1.get('toast') or '').startswith('🔄 순서 바꿈: ') and 'English' in (d1.get('toast') or '') and '한국어' in (d1.get('toast') or '')
      and d1.get('vib') == [45] and d1.get('beep') == 2
      and d1.get('on2') is True and d1.get('pair2') == ['ko', 'en'], str(d1)[:400])
check('quickjs: 원터치 토글 OFF — 설정 저장(0) · swapTurn false · 차례 유지 · 다시 ON 복원',
      d1.get('setOff') is False and d1.get('oneOff') is False and d1.get('swOff') is False
      and d1.get('pair3') == ['ko', 'en'] and d1.get('oneBack') is True)

# ---- ⑥-3 내 음악 플레이어 (v226) — 📂 음악 불러오기 · 여러 곡 · ▶️/⏸️ · ⏮️/⏭️ · 🔁 · 볼륨 · 닫기 ----
d2 = J(r"""
__out = {};
var J22 = window.jb222;
J22.bgm.duckReset(); __driveIntervals(14);
/* 🎵 버튼 — 음악이 아직 없으면 바만 열고(재생 안 함) ▶️ 를 누르면 파일 선택기(📂)를 연다 */
__out.open1 = J22.bgm.toggleBtn();
__out.pickOnOpen = __els['v222BgmFile'].clicked;
__out.playing0 = J22.bgm.playing();
__out.barHidden = __els['v222BgmBar'].hidden;
__out.now0 = __els['v222BgmNow'].textContent;
__out.tp0 = J22.bgm.togglePlay();
__out.fileClicked = __els['v222BgmFile'].clicked;
/* 폰에서 음악 3곡을 고른 것처럼 파일 목록을 넘긴다 */
__out.setFiles = J22.bgm.setFiles([{ name:'song-a.mp3' }, { name:'song-b.mp3' }, { name:'song-c.mp3' }]);
__out.count = J22.bgm.count();
__out.idx0 = J22.bgm.idx();
__out.cur0 = J22.bgm.current();
__out.now1 = __els['v222BgmNow'].textContent;
__out.playing1 = J22.bgm.playing();
var a0 = J22.bgm.audio();
__out.src0 = a0 ? a0.src : '';
__out.loop0 = a0 ? a0.loop : null;
__out.played0 = a0 ? a0._p : 0;
__driveIntervals(14);
__out.volAfterPlay = a0 ? a0.volume : null;
__out.btnOn = __els['v222BgmBtn'].classList.contains('on');
/* 다음 곡 / 이전 곡 */
J22.bgm.next();
__out.idx1 = J22.bgm.idx(); __out.src1 = a0 ? a0.src : '';
__out.now2 = __els['v222BgmNow'].textContent;
J22.bgm.next(); J22.bgm.next();
__out.idxWrap = J22.bgm.idx();
J22.bgm.prev();
__out.idxPrev = J22.bgm.idx();
/* 반복 ON — loop=true · 저장 */
__out.rep = J22.bgm.toggleRepeat();
__out.repOn = J22.bgm.repeatOn(); __out.loopAfterRep = a0 ? a0.loop : null;
__out.storedRep = __store['jb222_bgm_repeat_v1'];
J22.bgm.toggleRepeat();
__out.repOff = J22.bgm.repeatOn();
/* 곡이 끝나면(ended) 다음 곡으로 — 반복 OFF */
var beforeEnd = J22.bgm.idx();
J22.bgm.onEnded();
__out.idxAfterEnd = J22.bgm.idx(); __out.movedOnEnd = J22.bgm.idx() !== beforeEnd;
/* 볼륨 */
J22.bgm.setVol(50);
__out.base = J22.bgm.volumeBase();
__driveIntervals(14);
__out.volAfterVol = a0 ? a0.volume : null;
__out.storedVol = __store['jb222_bgm_vol_v1'];
J22.bgm.togglePlay();
__out.paused = J22.bgm.playing() === false && a0 ? a0.paused : null;
J22.bgm.togglePlay();
__out.resumed = J22.bgm.playing() === true ? true : false;
__out.playBtnTx = __els['v222BgmPlayBtn'].textContent;
J22.bgm.toggleBtn();
__out.open2 = J22.bgm.open();
__out.playing2 = J22.bgm.playing();
__out.barHidden2 = __els['v222BgmBar'].hidden;
JSON.stringify(__out);
""")
check('quickjs: 📂 내 음악 — 🎵 로 바 열기(음악 없으면 재생 안 함 · ▶️ 누르면 파일 선택기) · 파일 3곡 불러오면 <audio> 즉시 재생(45% 로 램프) · 곡 이름 표시',
      d2.get('open1') is True and d2.get('pickOnOpen') == 1 and d2.get('playing0') is False and d2.get('barHidden') is False
      and d2.get('now0') == '📂 음악을 불러와 주세요' and d2.get('tp0') is False and d2.get('fileClicked') == 2
      and d2.get('setFiles') is True and d2.get('count') == 3 and d2.get('idx0') == 0
      and d2.get('cur0') == 'song-a.mp3' and d2.get('now1') == '1/3 · song-a.mp3'
      and d2.get('playing1') is True and d2.get('src0') == 'blob:jb/song-a.mp3' and d2.get('loop0') is False
      and d2.get('played0') == 1 and abs((d2.get('volAfterPlay') or 0) - 0.45) < 1e-6 and d2.get('btnOn') is True, str(d2)[:400])
check('quickjs: ⏭️ 다음 곡/⏮️ 이전 곡(끝에서 처음으로 감김) · 🔁 반복 ON→loop=true·저장 · 반복 OFF 면 곡이 끝날 때 다음 곡으로 · 볼륨 50% · ▶️/⏸️ · 닫고 정지',
      d2.get('idx1') == 1 and d2.get('src1') == 'blob:jb/song-b.mp3' and d2.get('now2') == '2/3 · song-b.mp3'
      and d2.get('idxWrap') == 0 and d2.get('idxPrev') == 2
      and d2.get('rep') is True and d2.get('repOn') is True and d2.get('loopAfterRep') is True and d2.get('storedRep') == '1'
      and d2.get('repOff') is False
      and d2.get('movedOnEnd') is True
      and abs((d2.get('base') or 0) - 0.5) < 1e-9 and abs((d2.get('volAfterVol') or 0) - 0.5) < 1e-6 and d2.get('storedVol') == '50'
      and d2.get('paused') is True and d2.get('resumed') is True and d2.get('playBtnTx') == '⏸️'
      and d2.get('open2') is False and d2.get('playing2') is False and d2.get('barHidden2') is True, str(d2)[:400])

# ---- ⑥-4 자동 덕킹 — 6% 즉시 · 1분 유지 · 타이머 리셋 · 60초 뒤 부드러운 회복 ----
d3 = J(r'''
__out = {};
var J22 = window.jb222;
J22.bgm.duckReset(); __driveIntervals(14);
J22.bgm.setVol(50); __driveIntervals(14);
var a = J22.bgm.audio();
if(!J22.bgm.playing()) J22.bgm.play();
__driveIntervals(14);
__out.normal = a.volume;
__out.duckedBefore = J22.bgm.ducked();
J22.bgm.duckTouch();
__out.duckedAfter = J22.bgm.ducked();
__out.immVol = a.volume;
__out.target = J22.bgm.targetVol();
__out.timers60 = __aliveTimers(60000);
J22.bgm.duckTouch();
__out.timers60b = __aliveTimers(60000);
__out.stillDucked = J22.bgm.ducked();
__runTimers(60000, 60000);
__out.duckedAfter60 = J22.bgm.ducked();
__out.midRamp = a.volume;
__driveIntervals(14);
__out.restored = a.volume;
J22.bgm.pause();
JSON.stringify(__out);
''')
check('quickjs: 덕킹 — 음성·번역·TTS 들어오면 원래 볼륨의 6%(0.5→0.03) 로 즉시 낮춤 · 60000ms 타이머 1개',
      abs((d3.get('normal') or 0) - 0.5) < 1e-6 and d3.get('duckedBefore') is False
      and d3.get('duckedAfter') is True and abs((d3.get('immVol') or 0) - 0.03) < 1e-6
      and abs((d3.get('target') or 0) - 0.03) < 1e-6 and d3.get('timers60') == 1)
check('quickjs: 덕킹 — 다시 들어오면 1분 타이머 리셋(여전히 1개) · 문장 끝나도 유지 · 60,000ms 지나야 부드럽게 원래 0.5 로 회복',
      d3.get('timers60b') == 1 and d3.get('stillDucked') is True and d3.get('duckedAfter60') is False
      and (d3.get('midRamp') or 0) < 0.5 and abs((d3.get('restored') or 0) - 0.5) < 1e-6, str(d3)[:400])

# ---- ⑥-5 영어 UI — v222/v226 라벨 한글 0건 ----
d4 = J(r"""
__out = {};
uiLang = 'en';
window.jb221.applyLang(); window.jb221.paintEar(); window.jb222.bgm.paint();
__out.labels = [__els['v221EarBtn'].textContent, __els['v222OneTouchLab'].textContent, __els['v222OneTouchHint'].textContent,
  __els['v222BgmBtn'].title, __els['v222BgmPlayBtn'].title,
  window.jb215.t('v222ReadOn'), window.jb215.t('v222ReadOff'), window.jb215.t('v222BgmOpen'),
  window.jb215.t('v222BgmEmpty'), window.jb215.t('v222BgmRepeat'), window.jb215.t('v222BgmPrev'), window.jb215.t('v222BgmNext'),
  window.jb215.t('v222Swapped', { my:'A', other:'B' })];
__out.openTx = __els['v222BgmOpenBtn'].textContent;
__out.nowTx = __els['v222BgmNow'].textContent;
uiLang = 'ko'; window.jb221.applyLang(); window.jb222.bgm.paint();
__out.koEar = __els['v221EarBtn'].textContent;
__out.koOpenTx = __els['v222BgmOpenBtn'].textContent;
JSON.stringify(__out);
""")
all4 = [x for x in (d4.get('labels') or []) if isinstance(x, str)] + [d4.get('openTx') or '', d4.get('nowTx') or '']
check('quickjs: 영어 UI — 🎧 Earphone · one-touch · 내 음악 라벨 모두 영어(한글 0건) · 한국어 복원',
      all(x.strip() for x in all4) and not any(HANGUL.search(x) for x in all4)
      and (d4.get('labels') or [''])[0] == '🎧 Earphone mode' and d4.get('labels', ['', '', '', '', '', '', '', '', '', '', '', '', ''])[5] == '🔊 Read aloud'
      and d4.get('openTx') == '📂 Open my music' and d4.get('koEar') == '🎧 이어폰 모드'
      and d4.get('koOpenTx') == '📂 내 음악 열기', str([x[:18] for x in all4[:5]]))

# ======================================================================
print('\n' + '=' * 74)
print('%d개 검사 · 실패 %d개' % (checks[0], len(fails)))
if fails:
    print('실패 목록:')
    for f in fails:
        print('  -', f)
    sys.exit(1)
print('v222 모든 검사 통과 ✅')
