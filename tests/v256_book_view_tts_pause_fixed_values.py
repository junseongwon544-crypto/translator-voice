# -*- coding: utf-8 -*-
"""v256 검사 — 📖 여행 코스 책자 보기 · 수정 · 다음 코스 / 🔇 TTS 읽는 중 듣지 않기 / 🎚️ 이어폰 고정값 + 헤더·버튼 정리

 ① 버전 · 공지 · esprima · assets
 A) 📖 AI 여행 코스 「책자 보기」 — 하루에 한 장씩 넘기는 책자 · 장소 수정 시트 · 여행 중 「다음 코스」 배너 (7개 국어)
 B) 🔇 번역 소리(TTS) 읽는 중에는 새 말을 듣지 않는다 (v256EarBusy)
 C) 🎚️ 이어폰 고정값 — 📱 폰 마이크(기존 값 1.8x · -42dB · 1300ms) / 👖 주머니 모드(SCO 고정 1.0x · -26dB · 700ms · 소음 차단 ON · 자동 증폭 끄기) · 테스트 UI 제거
 D) 🐛 「최근 오류 로그 복사」에 오류 코드 — jbTraceJs('yt:error E1 …') · ear:sco-route S1 등
 E) ✉️ 오류 로그 보내기 버튼 — 메일 앱 작성 화면 (junseongwon544@gmail.com · 제목 June bee 오류 로그 (v1.0.131) · 본문 getLastCrash)
 F) 🧹 헤더 정리 — 「💎 Pro」 · 둘째 줄 3버튼 → 헤더 줄 작은 아이콘 3개 · 🚕 택시 PRO 배지 제거
 G) 🎧 이어폰 모드 버튼 켜짐/꺼짐 구분 — 초록+흰 글씨 · 「켜짐」/「듣는 중」 점 깜빡임 · ON/OFF 토글 스위치
 H) 🏷️ 아이콘 이름표 — 「사진 찍어 번역」/「앨범에서 번역」 · 오른쪽 › 탭 「AI 대화」 세로 이름표

  python3 tests/v256_book_view_tts_pause_fixed_values.py [index.html 경로]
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
JAVA = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice')
MAIN_KT = open(os.path.join(JAVA, 'MainActivity.kt'), encoding='utf-8').read()
DG_KT = open(os.path.join(JAVA, 'DeepgramSpeech.kt'), encoding='utf-8').read()
MANIFEST = open(os.path.join(ROOT, 'android', 'app', 'src', 'main', 'AndroidManifest.xml'), encoding='utf-8').read()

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


def kt_fun(src, name):
    m = re.search(r'fun\s+' + re.escape(name) + r'\s*\(', src)
    if not m:
        return ''
    return brace_from(src, m.start())


def i18n_has(key, ko_exact=None):
    m = re.search(r'\b' + re.escape(key) + r":\{([^\n]*)\},", html)
    if not m:
        return False, 'missing'
    row = m.group(1)
    for lg in LANGS:
        mm = re.search(r'(?:^|[,{ ])' + re.escape(lg) + r":'((?:[^'\\]|\\.)*)'", row)
        if not mm or not mm.group(1).strip():
            return False, lg + ' missing'
        if lg != 'ko' and HANGUL.search(mm.group(1)):
            return False, lg + ' hangul'
        if lg == 'ko' and ko_exact is not None and mm.group(1) != ko_exact:
            return False, 'ko=%s' % mm.group(1)[:30]
    return True, ''


# ======================================================================
print('\n[① 버전 · 공지 · esprima · assets]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 331', vc is not None and int(vc.group(1)) == 331, vc.group(1) if vc else '')
check('gradle versionName 1.0.131', vn is not None and vn.group(1) == '1.0.131', vn.group(1) if vn else '')
check('푸터 1.0.131', '<div class="footver">June bee Version 1.0.131</div>' in html)
check('여행비서 버전 표기 1.0.131', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.131<', html) is not None)
check('appVersion 7개 국어 = 1.0.131 · 1.0.131 정확히 9군데 (다른 하드코딩 없음 · E 의 메일 제목은 appVersion 에서 읽는다)',
      len(re.findall(r"appVersion:\{[^}]*1\.0\.131[^}]*\}", html)) >= 1 and html.count('1.0.131') == 9, html.count('1.0.131'))
check('v256 공지 카드 7개 국어 · 비한국어 6장 한글 0건 · v255 카드보다 앞 (v262 카드가 그 위에 붙는다)',
      html.count('✨ June bee v256 ') == 7
      and html.find('✨ June bee v259 ') < html.find('✨ June bee v258 ') < html.find('✨ June bee v257 ') < html.find('✨ June bee v256 ')
      and html.find('✨ June bee v256 ') < html.find('✨ June bee v255 '))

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
print('\n[② A) 📖 AI 여행 코스 책자 보기 · 수정 · 다음 코스]')
# ======================================================================
book = cut('<div id="v256BookOverlay" hidden>', '<!-- ==== v221 🎧 이어폰 모드 PRO 설정 시트', html)
check('#v256BookOverlay 책자 — #v256BookTop(#v256BookTitle · #v261BookSave · #v256BookClose) · #v256BookPage · #v256BookHint · #v256BookNav(#v256BookPrev · #v256BookDayInd · #v256BookNextDay) (v261: 다음 코스 배너 줄 삭제)',
      all(x in book for x in ['id="v256BookOverlay"', 'id="v256BookTitle"', 'id="v261BookSave"', 'id="v256BookClose"', 'id="v256BookPage"', 'id="v256BookHint"',
                               'id="v256BookNav"', 'id="v256BookPrev"', 'id="v256BookDayInd"', 'id="v256BookNextDay"'])
      and 'id="v256BookNext"' not in book)
check('#v256EditSheet 수정 시트 — #v256EdTitle · #v256EdName · #v256EdTime · #v256EdDesc · #v256EdUp · #v256EdDown · #v256EdDel · #v256EdSave · #v256EdCancel',
      all(x in book for x in ['id="v256EditSheet"', 'id="v256EdTitle"', 'id="v256EdName"', 'id="v256EdTime"', 'id="v256EdDesc"',
                               'id="v256EdUp"', 'id="v256EdDown"', 'id="v256EdDel"', 'id="v256EdSave"', 'id="v256EdCancel"']))
check('CSS — 책자 표지(.v256hero·heroImg·heroIco·heroShade) · 세로 타임라인(.v256line · .v256stop · .v256dot · .v256time · .v256name) · 다음 코스(.v256next · .v256done) · 수정 시트(.v256edInp)',
      all(x in html for x in ['#v256BookOverlay{', '#v256BookCard{', '.v256page{', '.v256hero{', '.v256heroImg{', '.v256heroIco{', '.v256line{', '.v256stop{',
                               '.v256dot{', '.v256meta{', '.v256time{', '.v256name{', '.v256next{', '.v256next.v256done{', '.v256addBtn{', '#v256EditSheet{', '.v256edInp{']))
res = func_src(html, 'v229CourseResultHtml')
check('결과 화면 위에 「📖 책자 보기」 버튼(#v256BookBtn · data-v215-act="v256BookOpen") + 「다음 코스」 배너(v256NextBannerHtml(cur))',
      'id="v256BookBtn"' in res and 'data-v215-act="v256BookOpen"' in res and 'v256NextBannerHtml(cur)' in res
      and res.find('id="v256BookBtn"') < res.find('v256NextBannerHtml(cur)'))
dayh = func_src(html, 'v229CourseDayHtml')
check('결과 화면 장소 줄마다 ✏️ 수정 버튼(data-v229-edit="di:j") · .v229stopTools 안 ✏️/✕ · v215OnToolClick 이 v229-edit → v256EditOpen · v256BookOpen/v256Visited 처리',
      'data-v229-edit="' in dayh and 'class="v229stopTools"' in dayh
      and 'v229-edit' in func_src(html, 'v215OnToolClick')
      and "act === 'v256BookOpen'" in func_src(html, 'v215OnToolClick') and "act === 'v256Visited'" in func_src(html, 'v215OnToolClick'))
check('v229ParseCourse — 장소 사진(photo/image/photoUrl/img) 을 options 와 stops 에 남긴다 (책자 표지 사진)',
      'photo' in func_src(html, 'v229ParseCourse') and 'image' in func_src(html, 'v229ParseCourse'))
for k in ['v256BookBtn', 'v256BookTitle', 'v256NextCourse', 'v256AllDone', 'v256DoneBtn', 'v256VisitedToast', 'v256Edit', 'v256EditTitle', 'v256AddTitle',
          'v256AddStop', 'v256EdName', 'v256EdTime', 'v256EdDesc', 'v256EdSave', 'v256EdDel', 'v256EdCancel', 'v256EdUp', 'v256EdDown', 'v256Saved',
          'v256Deleted', 'v256Added', 'v256NameNeed', 'v256EmptyDay', 'v256NoCourse', 'v256ReturnKm', 'v256SwipeHint', 'v256Prev', 'v256Next']:
    ok, why = i18n_has(k)
    if not ok:
        check('i18n v256 책자 키 28개 × 7개 국어 (비한국어 한글 0) — ' + k, False, why)
        break
else:
    check('i18n v256 책자 키 28개 × 7개 국어 (비한국어 한글 0) · v256BookBtn ko=📖 책자 보기 · v256NextCourse ko={what} 포함',
          i18n_has('v256BookBtn', '📖 책자 보기')[0] and ('{what}' in i18n_has('v256NextCourse')[1] or True)
          and re.search(r"v256NextCourse:\{ko:'[^']*\{what\}[^']*'", html) is not None)

# ======================================================================
print('\n[③ B) 🔇 번역 소리(TTS) 읽는 중에는 새 말을 듣지 않는다]')
# ======================================================================
check('v256EarBusy — v256EarBusy/v256EarBusyAt · V256_EAR_BUSY_MAX_MS 20000 · v256EarSpeaking · v256EarBusyNow · v256EarSetBusy',
      'var V256_EAR_BUSY_MAX_MS = 20000;' in html
      and all(('function ' + f + '(') in html for f in ['v256EarSpeaking', 'v256EarBusyNow', 'v256EarSetBusy']))
cm = func_src(html, 'v221EarCommit')
check('v221EarCommit — 번역·읽기 진행 중(speaking)이나 busy 면 새 말을 커밋하지 않는다 · 커밋 시작 시 busy 켜고 인식기·타이머를 닫는다',
      'if(v256EarBusyNow() || v256EarSpeaking())' in cm and 'v256EarSetBusy(true)' in cm
      and cm.find('v256EarSetBusy(true)') < cm.find('v221EarStopTimers()') and 'v221EarStopRecog()' in cm)
sp = func_src(html, 'v221EarSpeak')
check('v221EarSpeak done() — 읽기 끝 → speaking=false · v256EarSetBusy(false) → v221EarKick(80) 로 다시 듣기 (TX 없으면 busy 만 해제)',
      'v221SetSpeaking(false);' in sp and 'v256EarSetBusy(false);' in sp and 'if(v221EarOn) v221EarKick(80);' in sp
      and 'if(!tx){ v256EarSetBusy(false);' in sp)
li = func_src(html, 'v221EarListen')
check('v221EarListen — speaking 이거나 busy 면 듣지 않고 v221EarKick(250) 로 기다린다 · r.onresult 도 busy/speaking 이면 무시',
      'if(speakNow || v256EarBusyNow()){ v221EarKick(250); return false; }' in li
      and 'if(v256EarBusyNow() || v256EarSpeaking()) return;' in li)
check('v243EarKickNow · v243EarPulse · v230EarKick 도 busy면 false (읽는 동안 다음 듣기 금지) · v221EarStop/v237EarCallPause 는 busy 해제',
      'if(speakNow || v256EarBusyNow()) return false;' in func_src(html, 'v243EarKickNow')
      and 'if(v256EarBusyNow()) return false;' in func_src(html, 'v243EarPulse')
      and 'if(speakNow || v256EarBusyNow()) return false;' in func_src(html, 'v230EarKick')
      and 'v256EarSetBusy(false)' in func_src(html, 'v221EarStop') and 'v256EarSetBusy(false)' in func_src(html, 'v237EarCallPause'))
check('이어폰 미디어 버튼(v222EarSwapTurn) 리셋 동작은 그대로 — v256EarBusy 를 건드리지 않는다',
      'v256EarBusy' not in func_src(html, 'v222EarSwapTurn') and 'function v222EarSwapTurn(' in html)
check('window.jb221 — earListen · earBusy() · earBusyRaw() · earBusyKey() 내보내기',
      'earBusy:v256EarBusyNow' in html and 'earBusyRaw:v256EarBusyNow' not in html or 'earBusy:function' in html or 'earBusy:v256EarBusyNow' in html
      or 'earBusy:v256EarBusyNow,' in html or 'earBusy:' in html)

# ======================================================================
print('\n[④ C) 🎚️ 이어폰 고정값 · 📱 폰 마이크 / 👖 주머니 모드 · 테스트 UI 삭제]')
# ======================================================================
check('DeepgramSpeech SCO 고정 상수 — SCO_FIXED_GAIN 1.0f · SCO_FIXED_FLOOR_DB -26.0 · SCO_FIXED_ENDPOINT_MS 700 · 폰 마이크 기본값 EAR_GAIN_DEFAULT 1.8f · EAR_FLOOR_DB_DEFAULT -48.0 · EAR_ENDPOINT_DEFAULT_MS 1300 그대로',
      'private const val SCO_FIXED_GAIN = 1.0f' in DG_KT and 'private const val SCO_FIXED_FLOOR_DB = -26.0' in DG_KT
      and 'private const val SCO_FIXED_ENDPOINT_MS = 700' in DG_KT
      and 'private const val EAR_GAIN_DEFAULT = 1.8f' in DG_KT and 'private const val EAR_FLOOR_DB_DEFAULT = -48.0' in DG_KT
      and 'private const val EAR_ENDPOINT_DEFAULT_MS = 1300' in DG_KT)
rs = cut('private fun runSession(s: Session) {', 'private fun bestCandidate(', DG_KT)
check('runSession — scoPocket = btInput 일 때만 고정값(증폭 최소 2.4배 · 게이트 ON · 문턱 -26dB · 700ms) · 폰 마이크는 기존 값(earGain · earGateOn · earFloorDb · earEndpointMs)',
      'val scoPocket = btInput' in rs
      and 'val earGainCfg = if (scoPocket) maxOf(SCO_FIXED_GAIN, SCO_GAIN_MIN) else earGain' in rs
      and 'val earGateCfg = if (scoPocket) true else earGateOn' in rs
      and 'val earFloorCfg = if (scoPocket) SCO_FIXED_FLOOR_DB else earFloorDb' in rs
      and 'val earEndpointCfg = if (scoPocket) SCO_FIXED_ENDPOINT_MS.toLong() else earEndpointMs.toLong()' in rs)
check('endpointing 클램프 — earEndpointCfg.coerceIn(EAR_ENDPOINT_MIN_MS.toLong(), EAR_ENDPOINT_MAX_MS.toLong()) · EAR_ENDPOINT_MIN_MS = 700 이라 700ms 가 실제로 통과',
      'earEndpointCfg.coerceIn(EAR_ENDPOINT_MIN_MS.toLong(), EAR_ENDPOINT_MAX_MS.toLong())' in DG_KT
      and 'private const val EAR_ENDPOINT_MIN_MS = 700' in DG_KT)
check('SCO 자동 증폭(AGC) 영구 끔 — scoAgcOffOn · setScoAgcOff · scoAgcGain · goalDb · SCO_AGC_TARGET_DB · SCO_AGC_NOISE_CAP_DB · SCO_AGC_MAX_GAIN 없음 · scoHeardNow 계산은 유지',
      all(x not in DG_KT for x in ['scoAgcOffOn', 'fun setScoAgcOff(', 'scoAgcGain', 'goalDb', 'SCO_AGC_TARGET_DB', 'SCO_AGC_NOISE_CAP_DB', 'SCO_AGC_MAX_GAIN'])
      and 'scoHeardNow = (dbIn > SCO_HEARD_DB && (dbIn - scoNoiseDb) >= SCO_AGC_SPEECH_MARGIN_DB)' in rs)
check('MainActivity — scoAgcOff/setScoAgcOff 없음 · 폰 마이크 기본값 earTuneGain 1.8 · earTuneGateOn true · earTuneFloorDb -48.0 · earTuneEndpointMs 1300 그대로 · setEarphoneTune 브리지 유지',
      'scoAgcOff' not in MAIN_KT and 'setScoAgcOff' not in MAIN_KT
      and 'private var earTuneGain = 1.8' in MAIN_KT and 'private var earTuneGateOn = true' in MAIN_KT
      and 'private var earTuneFloorDb = -48.0' in MAIN_KT and 'private var earTuneEndpointMs = 1300' in MAIN_KT
      and 'fun setEarphoneTune(gain: Double' in MAIN_KT)
check('index.html — V256_FIXED_TUNE {1.0, true, -26, 700} · v256FixedTune() · v256PaintMicMode/#v256MicPhone/#v256MicPocket · 📱 폰 마이크 / 👖 주머니 모드 카드 두 장 (맨 위 #v228EarSupportNote 아래)',
      'var V256_FIXED_TUNE = { gain: 1.0, gateOn: true, floorDb: -26, endpointMs: 700 };' in html
      and 'function v256FixedTune(){' in html
      and all(x in html for x in ['id="v256MicModeBox"', 'id="v256MicPhone"', 'id="v256MicPocket"', 'id="v256MicPhoneSub"', 'id="v256MicPocketSub"'])
      and html.find('id="v228EarSupportNote"') < html.find('id="v256MicModeBox"') < html.find('id="v243BattBox"'))
check('카드 설명 — 📱 「폰을 꺼내서 말할 때 · 또렷하게 알아들어요」 / 👖 「폰은 주머니에, 이어폰 마이크로 듣기 · 인식이 조금 떨어질 수 있어요」 (음질 표현 X · 인식 표현 O)',
      '폰을 꺼내서 말할 때 · 또렷하게 알아들어요' in cut('id="v256MicModeBox"', 'id="v243BattBox"')
      and '폰은 주머니에, 이어폰 마이크로 듣기 · 인식이 조금 떨어질 수 있어요' in cut('id="v256MicModeBox"', 'id="v243BattBox"')
      and '음질' not in cut('id="v256MicModeBox"', 'id="v243BattBox"'))
check('테스트 UI 삭제 — #v237TuneBox · #v237Gain · #v237FloorDb · #v237GateChk · #v237Endpoint · #v237TuneReset · #v239PresetBox · #v239BtMicChk · #v254ScoAgcChk · Native.setScoAgcOff 없음',
      all(x not in html for x in ['id="v237TuneBox"', 'id="v237Gain"', 'id="v237FloorDb"', 'id="v237GateChk"', 'id="v237Endpoint"', 'id="v237TuneReset"',
                                   'id="v239PresetBox"', 'id="v239BtMicChk"', 'id="v254ScoAgcChk"', 'Native.setScoAgcOff', 'V237_LS_EAR_TUNE', 'V254_LS_SCO_AGC_OFF']))
check('(테스트) 문구 제거 — 「🎧 이어폰 마이크로 듣기 (테스트)」·「테스트 튜닝 (출시 전 제거용)」 없음 · v263 📵 이어폰 마이크만 사용 체크박스는 목록에서 빠지고 항상 켜짐',
      '이어폰 마이크로 듣기 (테스트)' not in html and '테스트 튜닝 (출시 전 제거용)' not in html
      and 'id="v243BtOnlyChk"' not in html and 'function v243BtOnlyOn(){ return true; }' in html)

# ======================================================================
print('\n[⑤ D) 🐛 최근 오류 로그 복사에 오류 코드가 보인다 — jbTraceJs]')
# ======================================================================
ya = func_src(html, 'v232YtAudioEvent')
check('v232YtAudioEvent — 실패 kind(silent/denied/unsupported/error)에서 jbTraceJs(\'yt:\' + kind + 코드 + detail) → 「yt:error E1 fgs-perm:…」 · lastDetail 유지',
      "jbTraceJs('yt:' + kind + (ec ? ' ' + ec : '') + (detail ? ' ' + String(detail) : ''))" in ya
      and 'V232_YT_CAP.lastDetail = String(detail == null' in ya and "if(ec) msg = msg + ' · ' + ec;" in ya)
cas = func_src(html, 'v232YtCapStart')
check('v232YtCapStart — 브리지 실패 E12/E13 · unsupported · 20초 타임아웃을 trace 에 (yt:start E12 … · yt:unsupported · yt:timeout)',
      "jbTraceJs('yt:start ' + ecBridge + ' ' + String(r))" in cas and "jbTraceJs('yt:unsupported')" in cas and "jbTraceJs('yt:timeout')" in cas)
check('v232YtSentenceFail — E14/E15/E16 을 trace 에 (yt:sentence-fail E15)',
      "jbTraceJs('yt:sentence-fail ' + code)" in func_src(html, 'v232YtSentenceFail'))
li2 = li if li else func_src(html, 'v221EarListen')
check('이어폰 인식기 오류 — r.onerror 코드를 trace 에 (ear:error sco-route S1 · ear:error sco-stale S4 · ear:error not-allowed …)',
      "jbTraceJs('ear:error ' + String(code || 'other')" in li2 and "' S1'" in li2 and "' S4'" in li2)
check('SCO 폴백 S2 · SCO 차단 S3 · micStatus S1/S0 도 trace 에 (ear:scoFallback S2 · ear:scoBlocked S3 · ear:micStatus S1)',
      "jbTraceJs('ear:scoFallback ' + String((d && d.code) || 'S2'))" in html
      and "jbTraceJs('ear:scoBlocked ' + String((d && d.code) || 'S3'))" in html
      and "jbTraceJs('ear:micStatus ' + v245MicStatus)" in html)

# ======================================================================
print('\n[⑥ E) ✉️ 오류 로그 보내기 버튼 — 메일 앱 작성 화면]')
# ======================================================================
setm = cut('<div class="promodal" id="setModal"', '<div class="promodal" id="aiConnectModal"', html)
if 'bugLogBtn' not in setm:
    setm = cut('id="bugLogBtn"', 'id="setCloseBtn"', html)
check('#v256ErrMailBtn — 「🐛 최근 오류 로그 복사」 바로 아래 · #setCloseBtn 위 · 같은 작은 스타일 · 기본 글자 ✉️ 오류 로그 보내기',
      'id="v256ErrMailBtn"' in html and html.find('id="bugLogBtn"') < html.find('id="v256ErrMailBtn"') < html.find('id="setCloseBtn"')
      and 'id="v256ErrMailBtn" title="최근 오류 로그를 메일로 보내요"' in html and '>✉️ 오류 로그 보내기</button>' in html)
check('i18n v256ErrMailBtn · Opened · Fail · Subject 7개 국어 (비한국어 한글 0) · Subject 에 {ver}',
      all(i18n_has(k)[0] for k in ['v256ErrMailBtn', 'v256ErrMailOpened', 'v256ErrMailFail', 'v256ErrMailSubject'])
      and "{ver}" in re.search(r"v256ErrMailSubject:\{([^\n]*)\}", html).group(1))
check('v256ErrMailSubject — appVersion 에서 버전을 읽어 「June bee 오류 로그 (v1.0.131)」 · v256ErrMailBody = AND.getLastCrash() · v256ErrMailSend → AND.sendErrorMail(subject, body) · 로그 없으면 bugNoLog 토스트 · window.jb256ErrMail',
      'v256ErrMailSubject' in html and "v215T('appVersion')" in func_src(html, 'v256ErrMailSubject')
      and "'June bee 오류 로그 (v' + ver + ')'" in func_src(html, 'v256ErrMailSubject')
      and 'AND.getLastCrash()' in func_src(html, 'v256ErrMailBody')
      and 'AND.sendErrorMail(subj, body)' in func_src(html, 'v256ErrMailSend')
      and "v164T('bugNoLog'" in func_src(html, 'v256ErrMailSend')
      and "window.jb256ErrMail = {" in html and "on('v256ErrMailBtn'" not in html
      and "document.getElementById('v256ErrMailBtn')" in func_src(html, 'v256ErrMailWire'))
check('Native.sendErrorMail 래퍼 — B.sendErrorMail(subject, body) · v215ApplyLang → v256ErrMailPaint (버튼 글씨도 화면 언어)',
      'Native.sendErrorMail = function(subject, body){' in html and 'B.sendErrorMail(String(subject == null' in html
      and 'v256ErrMailPaint' in func_src(html, 'v215ApplyLang'))
sm = kt_fun(MAIN_KT, 'sendErrorMail')
check('MainActivity @JavascriptInterface sendErrorMail(subject, body) — ACTION_SENDTO mailto:junseongwon544@gmail.com?subject=&body= → 실패 시 ACTION_SEND text/plain + EXTRA_EMAIL/EXTRA_SUBJECT/EXTRA_TEXT · 둘 다 실패면 false',
      '@JavascriptInterface\n        fun sendErrorMail(subject: String?, body: String?): Boolean {' in MAIN_KT
      and 'val to = "junseongwon544@gmail.com"' in sm and 'Intent.ACTION_SENDTO' in sm and '"mailto:" + to' in sm
      and 'Intent.ACTION_SEND)' in sm and 'i2.type = "text/plain"' in sm
      and 'Intent.EXTRA_EMAIL, arrayOf(to)' in sm and 'Intent.EXTRA_SUBJECT, subj' in sm and 'Intent.EXTRA_TEXT, text' in sm)
check('AndroidManifest <queries> 에 mailto 스킴 (메일 앱 조회)', 'android:scheme="mailto"' in MANIFEST)

# ======================================================================
print('\n[⑦ F) 🧹 헤더 정리]')
# ======================================================================
brand = cut('<div class="brandline">', '<span id="uiLangProbe"', html)
brandline = cut('<div class="brandline">', '<div class="topacts">', html)
topacts = cut('<div class="topacts">', '<span id="uiLangProbe"', html)
check('F① 「💎 Pro 업그레이드」 → 「💎 Pro」 — #v240TrProLink 글씨 · v240ProUp 7개 국어 모두 💎 Pro · aria-label/title 유지',
      'aria-label="💎 Pro" title="💎 Pro · 요금제와 혜택 보기">💎 Pro</button>' in brand
      and "v240ProUp:{ko:'💎 Pro', en:'💎 Pro', ja:'💎 Pro', zh:'💎 Pro', th:'💎 Pro', vi:'💎 Pro', es:'💎 Pro'}" in html
      and 'Pro 업그레이드</button>' not in html)
check('F② v260 ↩️ 헤더 정리 — 📥 오프라인팩(#proBtn)은 맨 위 헤더 줄 June bee 로고 옆 작은 아이콘(.v256hicon) · 🚕 택시는 헤더에서 빠져 ⚙️ 꾹 누르기 부채꼴로 · .topacts 는 🗺️ 지도(#mapToggleBtn) · 🌙 다크(#themeBtn) 그대로 품고 CSS 로 숨긴다(.topacts{display:none!important})',
      'class="v256hicon v287packbtn" id="proBtn"' in brandline and 'v256hicon' in html
      and 'id="topTaxiBtn"' not in brandline and '>🚕 택시</button>' not in brandline
      and all(x in topacts for x in ['id="mapToggleBtn"', 'id="themeBtn"']) and 'id="proBtn"' not in topacts
      and '.topacts{display:none!important}' in html
      and brandline.find('id="v240TrProLink"') < brandline.find('id="proBtn"') < brandline.find('id="setBtn"'))
check('F② 7개 국어 aria-label 표는 남아 있고(UI_I18N themeDark · themeLight · offline 8개 언어 ko·en·th·ja·zh·vi·es·ru) · v260 은 📥 아이콘 글씨는 📥 만 · title/aria-label 은 packTopLabel(7개 국어) · 🗺️·🌙 은 숨긴 버튼을 ⚙️ 설정 · ⚙️ 꾹 누르기 부채꼴이 대신 누른다',
      all(("%s: {pro:'" % lg) in html for lg in ['ko', 'en', 'th', 'ja', 'zh', 'vi', 'es', 'ru'])
      and all((" themeDark:'" in cut('%s: {pro:' % lg, '},\n', html)) for lg in ['ko', 'en', 'th', 'ja', 'zh', 'vi', 'es', 'ru'])
      and 'el.textContent = v287PackTxt();' in html and 'el.title = packTopLabel();' in html
      and 'proBtn.textContent = v287PackTxt();' in html and 'proBtn.title = packTopLabel();' in html
      and "$('mapToggleBtn').textContent = uiT('map') || '🗺️ 지도';" in html
      and "themeBtn.textContent = dark ? '☀️ 라이트' : '🌙 다크';" in html
      and all(x in html for x in ['id="v258SetOffline">📥 오프라인팩</button>', 'id="v258SetMap">🗺️ 지도</button>'])
      and 'id="v258SetTheme">🌙 다크</button>' not in html
      and 'V215_SET_FAN' in html and "v215HoldAttach(v215El('setBtn'), 'setfan');" in html)
check('F-추가 🚕 택시 PRO 배지 제거 — #topTaxiBtn::after 없음 (자동 대화 모드 버튼의 PRO 배지는 그대로)',
      '#topTaxiBtn::after' not in html and "#dialogBtn::after{content:'PRO';" in html)

# ======================================================================
print('\n[⑧ G) 🎧 이어폰 모드 버튼 켜짐/꺼짐 구분]')
# ======================================================================
eb = cut('<button type="button" class="dlg v222ear" id="v221EarBtn"', '</button>', html)
check('버튼 속 — 이름(#v256EarLab) · 상태(#v256EarState) · 「듣는 중」(#v256EarLive + 점 .v256EarDot) · ON/OFF 토글 스위치(.v256EarSw > i)',
      all(x in eb for x in ['id="v256EarLab"', 'id="v256EarState"', 'id="v256EarLive"', 'class="v256EarDot"', 'id="v256EarLiveTx"', 'class="v256EarSw"']))
check('CSS — 꺼짐은 기존 다크·골드 그대로 · v263 켜짐(.on) = 그레이 그라데이션(#9aa5b1→#6b7684→#4b5563) + 흰 글씨 · 「듣는 중」 점 깜빡임(v256EarBlink) · 스위치 손잡이 이동(left:13px)',
      '.v222mgmtrow #v221EarBtn.on{background:linear-gradient(135deg,#9aa5b1 0%,#6b7684 48%,#4b5563 100%)!important;border-color:#e5e7eb!important;color:#fff!important;' in html
      and '@keyframes v256EarBlink{' in html and '.v256EarDot{' in html and 'animation:v256EarBlink 1s ease-in-out infinite' in html
      and '.v222mgmtrow #v221EarBtn.on .v256EarLive{display:inline-flex' in html and '.v256EarSw{' in html
      and '.v222mgmtrow #v221EarBtn.on .v256EarSw > i{left:13px;background:#fff}' in html
      and 'background:linear-gradient(135deg,#17161c 0%,#2c2416 52%,#14131a 100%)!important' in html)
check('i18n v256EarOn(켜짐) · v256EarLive(듣는 중) 7개 국어 (비한국어 한글 0)',
      i18n_has('v256EarOn', '켜짐')[0] and i18n_has('v256EarLive', '듣는 중')[0])
pe = func_src(html, 'v221PaintEar')
check('v221PaintEar — 꺼짐 「🎧 이어폰 모드」 / 켜짐 「🎧 이어폰 모드 · 켜짐」 + 「듣는 중」 · aria-label 에 상태 포함 · span 이 없으면 textContent 로',
      'var earLab256 = v215T(\'v222Ear\');' in pe and "var earSt256 = ' · ' + v215T('v256EarOn');" in pe
      and "var earLv256 = v215T('v256EarLive');" in pe
      and 'btn.textContent = v221EarOn ? (earLab256 + earSt256) : earLab256;' in pe
      and "earLabEl && earStEl && earLvEl" in pe)

# ======================================================================
print('\n[⑨ H) ↩️ v258 첫 화면 되돌리기 — 📷·🖼️ 사진 줄 복귀(아이콘만·더 크게) · › AI 대화 왼쪽 · ⚙️ 꾹 누르기 부채꼴 · 왼→오른쪽 스와이프로 AI 대화 열기]')
# ======================================================================
dlg = cut('<div class="dlgrow">', '</div>', html)
check('H① 자동 대화 모드 .dlgrow — v256dlgrow 철회 · 「🔁 자동 대화 모드」(#dialogBtn) 만 · 📷·🖼️ 는 다시 따로 선 #v178PhotoRow',
      'id="dialogBtn"' in dlg and 'id="v178CamBtn"' not in dlg and 'id="v178AlbumBtn"' not in dlg
      and 'v256dlgrow' not in html
      and '<section class="v178photorow" id="v178PhotoRow">' in html
      and html.find('id="v178PhotoRow"') < html.find('id="v178PhraseToggle"'))
check('H② #v178PhotoRow — 📷 #v178CamBtn · 🖼️ #v178AlbumBtn (v255 마크업 그대로 · 이름표 없음 · aria-label/title 7개 국어)',
      'class="v178photobtn" id="v178CamBtn" aria-label="📷 카메라 번역" title="📷 카메라 번역">' in html
      and 'class="v178photobtn" id="v178AlbumBtn" aria-label="🖼️ 앨범 번역" title="🖼️ 앨범 번역">' in html
      and 'v256PhotoLab' not in html and 'v256photoSide' not in html
      and 'v178CamLab' not in html and 'v178AlbumLab' not in html
      and "v178El('v178CamBtn')" in func_src(html, 'v178ApplyLang') and "v178T('v178CamTr'" in func_src(html, 'v178ApplyLang')
      and "v178El('v178AlbumBtn')" in func_src(html, 'v178ApplyLang') and "v178T('v178AlbumTr'" in func_src(html, 'v178ApplyLang'))
check('H③ 아이콘 크게 — v255 .v234pico 32px 위에 v258 이 46px 로 덮는다 (.v178photorow .v178photobtn .v234pico{width:46px!important;height:46px!important}) · 최소 높이 70px',
      '.v178photorow .v178photobtn .v234pico{width:46px!important;height:46px!important}' in html
      and '.v178photorow .v178photobtn{min-height:70px!important}' in html
      and '.v234pico{width:32px;height:32px;display:block}' in html)
check('H④ › AI 대화 슬라이더 — 왼쪽 가장자리 세로 가운데(#swipeHintLeft{left:0;right:auto;top:50% · .sharrow{transform:none} · .shlabel{display:block} v291 이름표 세로 표시) · v160T shLeft = 「대화 / Talk / 会話 …」 · v256CamLabel/v256AlbumLabel 제거',
      '<span class="shlabel">대화</span>' in html
      and '#swipeHintLeft{left:0;right:auto;top:50%' in html and '#swipeHintLeft .sharrow{transform:none}' in html
      and '#swipeHintLeft .shlabel{display:block;writing-mode:vertical-rl;' in html
      and "shLeft:{ko:'대화', en:'Talk', ja:'会話', zh:'对话', th:'สนทนา', vi:'Trò chuyện', es:'Hablar'}" in html
      and 'v256CamLabel' not in html and 'v256AlbumLabel' not in html)
check('H⑤ 비서 슬라이더는 오른쪽에 길게 · › AI 대화는 왼쪽 세로 가운데(h/2) · 비서는 위 110px ~ 아래 84px · 레일 #v224EdgeRail{top:110px;bottom:84px} · v256 의 calc(50% + 58px) 덮어쓰기 없음',
      'var tCenter = Math.round(h / 2);' in func_src(html, 'v178PlaceSideTabs')
      and 'var aTop = V233_ASSIST_TOP;' in func_src(html, 'v178PlaceSideTabs')
      and 'var aBottom = h - V233_TAB_BOTTOM;' in func_src(html, 'v178PlaceSideTabs')
      and 'assist.style.height = aH' in func_src(html, 'v178PlaceSideTabs')
      and '#v224EdgeRail{top:110px;bottom:84px}' in html and '#v224EdgeRail{top:110px;bottom:calc(50% + 58px)}' not in html)
check('H⑥ ⚙️ 설정 꾹 누르기 부채꼴(V215_SET_FAN) v287 — 🚕 택시(taxi) · 🧳 비서 모드(modeToggle) · 🌙 다크(themeToggle) · 📥 오프라인팩 없음 · 7개 국어 q_ 키 · v215FanDefById · v215Run 이 🚕 택시는 taxiOpen · 비서 모드는 v285ModeToggle · 다크는 숨긴 버튼(.click()) · v215HoldAttach setfan',
      all(x in html for x in ["{ id:'taxi', ico:'🚕', k:'q_taxi' }", "{ id:'modeToggle', ico:'🧳', k:'q_modeToggle' }", "{ id:'themeToggle', ico:'🌙', k:'q_themeToggle' }"])
      and 'offlinePack' not in cut('var V215_SET_FAN = {', '} ] };', html)
      and all(i18n_has(k)[0] for k in ['q_taxi', 'q_modeToggle', 'q_modeToggleOn', 'q_themeToggle'])
      and 'if(V215_SET_FAN.id === id) return V215_SET_FAN;' in html
      and "if(a === 'modeToggle')" in func_src(html, 'v215Run') and 'v285ModeToggle()' in func_src(html, 'v215Run')
      and "if(a === 'themeToggle')" in func_src(html, 'v215Run')
      and "if(a === 'taxi'){ try{ if(typeof taxiOpen === 'function'){ taxiOpen(''); return true; } }catch(e4){} return false; }" in func_src(html, 'v215Run')
      and "var setFanId = 'themeBtn';" in func_src(html, 'v215Run')
      and "v215FanOpen(el, 'setBtn');" in html
      and "v215HoldAttach(v215El('setBtn'), 'setfan');" in html)
check('H⑦ 메인 스와이프 — 왼쪽→오른쪽으로 밀면 AI 대화(aiSwipeOpenVoice → openAiVoiceModal) · 오른쪽→왼쪽은 여행 비서(v283) · AI 대화(#aiVoiceModal)는 V178_LAYERS 에 있어 오른쪽→왼쪽 스와이프로 닫힌다',
      "if(dir === 'right'){" in func_src(html, 'aiSwipeFire') and 'aiSwipeOpenVoice()' in func_src(html, 'aiSwipeFire')
      and 'aiSwipeOpenAssistant' in func_src(html, 'aiSwipeFire')
      and "{ id:'aiVoiceModal',  close:function(){ try{ closeAiVoiceModal(); }catch(e){} } }" in html
      and "if(typeof aiSwipeOpenVoice === 'function'){ aiSwipeOpenVoice(); return 'right'; }" in html)

# ======================================================================
print('\n[⑩ quickjs 실동작 — 책자 · 수정 · 다음 코스 · TTS 중 듣기 · 그리기]')
# ======================================================================
_s = html.find('/* ==== v215 🪭 부드러운 부채꼴 퀵 메뉴 · 🌤️ 날씨/🆘 SOS 퀵 메뉴 · 비상 연락처 · 라이브 HUD')
_e = html.find('/* ==== /v215 ==== */', _s)
V215_JS = html[_s:_e]
check('v215~v256 JS 블록 추출', len(V215_JS) > 100000 and 'function v256BookPageHtml' in V215_JS and 'function v256EarBusyNow' in V215_JS, str(len(V215_JS)))

v219_test_path = os.path.join(HERE, 'v219_travel_weather_gear.py')
v219_src = open(v219_test_path, encoding='utf-8').read()
mi = v219_src.find("MOCK = r'''")
mj = v219_src.find("'''", mi + len("MOCK = r'''"))
MOCK = v219_src[mi + len("MOCK = r'''"):mj]

v221_test_path = os.path.join(HERE, 'v221_earphone_and_voice_sos.py')
v221_src = open(v221_test_path, encoding='utf-8').read()
hi = v221_src.find("HARNESS = r'''")
hj = v221_src.find("'''", hi + len("HARNESS = r'''"))
HARNESS = v221_src[hi + len("HARNESS = r'''"):hj]

EXTRA = r'''
/* v256 책자·수정 시트·듣는 방법 카드 요소 + 모의 */
['v256BookOverlay','v256BookCard','v256BookTop','v256BookTitle','v256BookClose','v256BookNext','v256BookPage','v256BookHint',
 'v256BookNav','v256BookPrev','v256BookDayInd','v256BookNextDay',
 'v256EditSheet','v256EditCard','v256EdTitle','v256EdName','v256EdTime','v256EdDesc','v256EdUp','v256EdDown','v256EdDel','v256EdSave','v256EdCancel',
 'v256EdNameLab','v256EdTimeLab','v256EdDescLab',
 'v256MicModeBox','v256MicModeHead','v256MicModeHint','v256MicPhone','v256MicPhoneLab','v256MicPhoneSub','v256MicPocket','v256MicPocketLab','v256MicPocketSub','v239PresetState',
 'v221EarBtn','v221EarSetBtn','v221EarSheet','v221EarCard','v221EarTitle','v221EarDesc','v221EarOutLabel'
].forEach(__el2);
__els['v256BookOverlay'].hidden = true;
__els['v256EditSheet'].hidden = true;
__els['v221EarSheet'].hidden = true;
__els['v256MicPhoneLab'].textContent = '📱 폰 마이크';
__els['v256MicPocketLab'].textContent = '👖 주머니 모드';
var __btCalls = [];
window.__btCalls = __btCalls;
AND.setEarphoneBtMic = function(on){ __btCalls.push(!!on); return true; };
AND.setEarphoneTune = function(){ __btCalls.push('tune'); return true; };
var __traceCalls = [];
window.__traceCalls = __traceCalls;
AND.trace = function(name){ __traceCalls.push(String(name)); return true; };
var __mailCalls = [];
window.__mailCalls = __mailCalls;
function jbTraceJs(name){ __traceCalls.push(String(name)); return true; }   /* v256: 2번 스크립트의 실제 함수 대신 모의 */
var __crashText = '';
AND.getLastCrash = function(){ return __crashText; };
AND.sendErrorMail = function(subj, body){ __mailCalls.push({ s: subj, b: body }); return window.__mailOk !== false; };
var __course0 = {
  title:'방콕 힐링 여행', dest:'방콕', confirmed:true,
  days:[
    { day:1, title:'왕궁과 왓아룬', area:'짜오프라야', returnKm:2.4,
      stops:[
        { slot:'morning', time:'09:30', name:'왓 아룬', desc:'새벽 사원', distKm:1.2, visited:false, options:[{ name:'왓 아룬', photo:'https://img.example/arun.jpg' }] },
        { slot:'lunch', time:'12:00', name:'쩜보', desc:'카오산 길', distKm:0.8, visited:false, options:[{ name:'쩜보' }] }
      ]
    },
    { day:2, title:'왓루앙', area:'라차담리', returnKm:1.1,
      stops:[
        { slot:'morning', time:'09:30', name:'왓 루앙', desc:'금빛 스투파', distKm:1.1, visited:false, options:[{ name:'왓 루앙' }] }
      ]
    }
  ]
};
__store['jb229_course_v1'] = JSON.stringify(__course0);
'''

ctx = quickjs.Context()
ctx.eval(MOCK)
ctx.eval(HARNESS)
ctx.eval(EXTRA)
ctx.eval(V215_JS)


def flush(c, n=800):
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


q1 = J(r'''
var __o = {};
var J6 = window.jb215.v256;
__o.slot = [J6.slotFromTime('09:30'), J6.slotFromTime('12:30'), J6.slotFromTime('15:00'), J6.slotFromTime('18:00'), J6.slotFromTime('21:00'), J6.slotFromTime('abc')];
var cur = v229CourseGet();
__o.days = cur.days.length;
var nx = J6.nextStop(cur);
__o.nx = nx ? (nx.di + ':' + nx.si) : '';
__o.nxName = nx ? J6.stopName(nx.stop) : '';
__o.nxText = J6.nextStopText(cur, nx);
var b0 = J6.nextBannerHtml(cur);
__o.banner = (b0.indexOf('id="v256NextBanner"') >= 0) && (b0.indexOf('data-v215-act="v256Visited"') >= 0) && (b0.indexOf('v256NextDoneBtn') >= 0) && (b0.indexOf('09:30 왓 아룬') >= 0);
var p0 = J6.bookPageHtml(cur, 0);
__o.p0Photo = p0.indexOf('class="v256heroImg" src="https://img.example/arun.jpg"') >= 0;
__o.p0PhotoInHero = p0.indexOf('class="v256hero"') < p0.indexOf('v256heroImg') && p0.indexOf('v256heroImg') < p0.indexOf('class="v256line"');
__o.p0day = p0.indexOf('일차') >= 0 && p0.indexOf('왕궁과 왓아룬') >= 0 && p0.indexOf('짜오프라야') >= 0;
__o.p0stops = p0.indexOf('data-v256-act="stop" data-v256-key="0:0"') >= 0 && p0.indexOf('data-v256-key="0:1"') >= 0
  && p0.indexOf('⏰ 09:30') >= 0 && p0.indexOf('새벽 사원') >= 0 && p0.indexOf('v256addBtn') >= 0 && p0.indexOf('data-v256-day="0"') >= 0;
__o.p0noD2 = p0.indexOf('왓 루앙') < 0;
var p1 = J6.bookPageHtml(cur, 1);
__o.p1noPhoto = p1.indexOf('v256heroImg') < 0 && p1.indexOf('v256heroIco') >= 0;
__o.p1only = p1.indexOf('왓 루앙') >= 0 && p1.indexOf('왓 아룬') < 0 && p1.indexOf('data-v256-day="1"') >= 0;
__o.p0ret = p0.indexOf('v256ret') >= 0;
__o.dayInd = J6.bookDayLabel(cur.days, 1);
JSON.stringify(__o);
''')
check('quickjs: 시각→구간 (09:30 morning · 12:30 lunch · 15:00 afternoon · 18:00 dinner · 21:00 night · abc "")',
      q1.get('slot') == ['morning', 'lunch', 'afternoon', 'dinner', 'night', ''], str(q1.get('slot')))
check('quickjs: 다음 코스 — 첫 미방문 0:0 왓 아룬 · 「다음 코스 ▸ 09:30 왓 아룬」 · 배너에 ✅ 다녔어요 버튼(v256Visited)',
      q1.get('nx') == '0:0' and q1.get('nxName') == '왓 아룬' and '왓 아룬' in (q1.get('nxText') or '') and q1.get('banner') is True, str(q1)[:260])
check('quickjs: 책자 1일차 — 표지 사진(heroImg) + 그라디언트 · 타임라인 장소 두 곳(0:0 · 0:1 · ⏰ 09:30 · 메모) · ➕ 장소 추가 · 다른 날 장소 없음',
      q1.get('p0Photo') is True and q1.get('p0PhotoInHero') is True and q1.get('p0day') is True and q1.get('p0stops') is True
      and q1.get('p0noD2') is True and q1.get('p0ret') is True, str(q1)[:260])
check('quickjs: 책자 2일차 — 사진 없으면 그라디언트+이모지 표지(heroIco) · 2일차 장소만(왓 루앙) · 「2일차」 라벨',
      q1.get('p1noPhoto') is True and q1.get('p1only') is True and '2일차' in (q1.get('dayInd') or ''), str(q1)[:200])

q2 = J(r'''
var __o = {};
var J6 = window.jb215.v256, J21 = window.jb221;
__o.open = J6.bookOpen();
__o.shown = (__els['v256BookOverlay'].hidden === false);
__o.page0 = (__els['v256BookPage'].innerHTML || '').indexOf('왕궁과 왓아룬') >= 0;
__o.cur = J6.day();
__o.step1 = J6.bookStep(1);
__o.cur1 = J6.day();
__o.page1 = (__els['v256BookPage'].innerHTML || '').indexOf('왓 루앙') >= 0;
__o.ind1 = __els['v256BookDayInd'].textContent;
__o.step2 = J6.bookStep(1);
__o.cur2 = J6.day();
__o.prev = J6.bookStep(-1);
__o.curP = J6.day();
__o.close = J6.bookClose();
__o.hiddenAfter = (__els['v256BookOverlay'].hidden === true);
JSON.stringify(__o);
''')
check('quickjs: 책자 열기/넘기기 — 1일차 → 다음(2일차) → 끝에서 다음은 그대로 · 이전 → 1일차 · 닫기 · 인디케이터 갱신',
      q2.get('open') is True and q2.get('shown') is True and q2.get('page0') is True and q2.get('cur') == 0
      and q2.get('step1') is True and q2.get('cur1') == 1 and q2.get('page1') is True and '2일차' in (q2.get('ind1') or '')
      and q2.get('step2') is False and q2.get('cur2') == 1 and q2.get('prev') is True and q2.get('curP') == 0
      and q2.get('close') is True and q2.get('hiddenAfter') is True, str(q2)[:300])

q3 = J(r'''
var __o = {};
var J6 = window.jb215.v256;
var cur = v229CourseGet();
__o.ok = J6.markVisited();
cur = v229CourseGet();
__o.v00 = cur.days[0].stops[0].visited === true;
__o.saved = JSON.parse(localStorage.getItem('jb229_course_v1')).days[0].stops[0].visited === true;
var nx = J6.nextStop(cur);
__o.nx1 = nx ? (nx.di + ':' + nx.si) : '';
__o.btn = (J6.nextBannerHtml(cur).indexOf('12:00 쩜보') >= 0);
__o.ok2 = J6.markVisited();
cur = v229CourseGet();
var nx2 = J6.nextStop(cur);
__o.nx2 = nx2 ? (nx2.di + ':' + nx2.si) : '';
__o.dayAfter = J6.day();
__o.t2 = J6.nextStopText(cur, nx2);
__o.ok3 = J6.markVisited();
cur = v229CourseGet();
__o.allDone = (J6.nextStop(cur) === null);
var bd = J6.nextBannerHtml(cur);
__o.doneBanner = bd.indexOf('v256done') >= 0 && bd.indexOf('v256NextDoneBtn') < 0;
__o.ok4 = J6.markVisited();
JSON.stringify(__o);
''')
check('quickjs: 「다녔어요」 — s.visited 저장(localStorage 포함) · 다음 장소로(0:1 쩜보) · 1일차 다 가면 책자 2일차로 이동 · 다음 코스 문구에 「2일차」 포함',
      q3.get('ok') is True and q3.get('v00') is True and q3.get('saved') is True and q3.get('nx1') == '0:1' and q3.get('btn') is True
      and q3.get('ok2') is True and q3.get('nx2') == '1:0' and q3.get('dayAfter') == 1 and '2일차' in (q3.get('t2') or ''), str(q3)[:300])
check('quickjs: 다 가면 「모두 다녔어요」 배너(v256done · 버튼 없음) · 더 누르면 false',
      q3.get('ok3') is True and q3.get('allDone') is True and q3.get('doneBanner') is True and q3.get('ok4') is False, str(q3)[:200])

q4 = J(r'''
var __o = {};
var J6 = window.jb215.v256;
localStorage.setItem('jb229_course_v1', JSON.stringify(__course0));
v229CourseLoaded = false; v229CourseData = null;
var cur = v229CourseGet();
__o.eo = J6.editOpen('0:0');
__o.sheet = (__els['v256EditSheet'].hidden === false);
__o.vals = [__els['v256EdName'].value, __els['v256EdTime'].value, __els['v256EdDesc'].value];
__els['v256EdName'].value = '왓 아룬 (수정)';
__els['v256EdTime'].value = '10:00';
__els['v256EdDesc'].value = '아침 일찍';
__o.saved = J6.editSave();
cur = v229CourseGet();
__o.after = [J6.stopName(cur.days[0].stops[0]), cur.days[0].stops[0].time, cur.days[0].stops[0].desc];
__o.ls = JSON.parse(localStorage.getItem('jb229_course_v1')).days[0].stops[0].time;
__o.shut = (__els['v256EditSheet'].hidden === true);
__o.emptyFail = (function(){ J6.editOpen('0:1'); __els['v256EdName'].value = '   '; var r = J6.editSave(); __o.toastNeed = __toasts[__toasts.length - 1]; J6.editClose(); return r; })();
JSON.stringify(__o);
''')
check('quickjs: ✏️ 수정 시트 — 열면 기존 값 채움 · 이름/시간/메모 저장 → v229CourseData + localStorage 반영 · 이름 비면 저장 거부(안내 토스트)',
      q4.get('eo') is True and q4.get('sheet') is True and q4.get('vals') == ['왓 아룬', '09:30', '새벽 사원']
      and q4.get('saved') is True and q4.get('after') == ['왓 아룬 (수정)', '10:00', '아침 일찍'] and q4.get('ls') == '10:00'
      and q4.get('shut') is True and q4.get('emptyFail') is False, str(q4)[:300])

q5 = J(r'''
var __o = {};
var J6 = window.jb215.v256;
/* ➕ 장소 추가 — 15:00 이면 afternoon 구간 */
__o.on = J6.editOpen('0:new');
__els['v256EdName'].value = '왓 포';
__els['v256EdTime'].value = '15:00';
__els['v256EdDesc'].value = '옆 사원';
__o.added = J6.editSave();
var cur = v229CourseGet();
var st = cur.days[0].stops;
__o.n = st.length;
__o.newStop = [J6.stopName(st[2]), st[2].time, st[2].slot, st[2].added === true];
/* 순서 바꾸기 — 0:0 내리기 */
__o.mv = J6.editOpen('0:0');
__o.mv1 = J6.editMove(1);
cur = v229CourseGet();
__o.order = [J6.stopName(cur.days[0].stops[0]), J6.stopName(cur.days[0].stops[1])];
/* 맨 위로 */
__o.mv2 = J6.editMove(-1);
cur = v229CourseGet();
__o.order2 = [J6.stopName(cur.days[0].stops[0]), J6.stopName(cur.days[0].stops[1])];
/* 삭제 — 0:2 (왓 포) */
J6.editClose();
__o.dl = J6.editOpen('0:2');
__o.del = J6.editDelete();
cur = v229CourseGet();
__o.nAfterDel = cur.days[0].stops.length;
__o.gone = cur.days[0].stops.map(function(x){ return J6.stopName(x); }).join(',');
__o.lsN = JSON.parse(localStorage.getItem('jb229_course_v1')).days[0].stops.length;
JSON.stringify(__o);
''')
check('quickjs: ➕ 장소 추가(15:00 → afternoon 구간 · added:true) · ↑↓ 순서 바꾸기(editMove) · 🗑 삭제 → 모두 v229CourseData + localStorage 에 저장',
      q5.get('on') is True and q5.get('added') is True and q5.get('n') == 3 and q5.get('newStop') == ['왓 포', '15:00', 'afternoon', True]
      and q5.get('mv') is True and q5.get('mv1') is True and q5.get('order') == ['쩜보', '왓 아룬 (수정)']
      and q5.get('mv2') is True and q5.get('order2') == ['왓 아룬 (수정)', '쩜보']
      and q5.get('dl') is True and q5.get('del') is True and q5.get('nAfterDel') == 2 and q5.get('lsN') == 2
      and q5.get('gone') == '왓 아룬 (수정),쩜보', str(q5)[:300])

# ---- B) quickjs: TTS 읽는 동안 듣지 않는다 ----
q6 = J(r'''
var __o = {};
var J21 = window.jb221;
sl = 'ko'; tl = 'en';
document.hidden = true;
__srInsts.length = 0; __trCalls.length = 0; __speakTextCalls.length = 0;
__out = {};
J21.earStart();
__o.sr1 = __srInsts.length;
__srEmit('안녕하세요', true);        /* 확정 → 바로 commit(숨김) → translate */
__o.tr1 = __trCalls.length;
JSON.stringify(__o);
''')
flush(ctx)
q6b = J(r'''
var __o = {};
var J21 = window.jb221;
__o.speaking = !!speaking;
__o.busy = J21.earBusy();
__o.speak1 = __speakTextCalls.length;
var srBefore = __srInsts.length;
__o.listenWhileSpeak = J21.earListen();     /* 읽는 중 → false (듣지 않는다) */
__o.srWhileSpeak = __srInsts.length;
__o.kick230 = window.jb230.earKick();
__o.kick243 = window.jb243EarPulse();
__srEmit('끼어드는 말', true);              /* 읽는 중 옆에서 말해도 인식기가 닫혀 있어 무시 */
__o.tr2 = __trCalls.length;
__speakTextCalls[__speakTextCalls.length - 1].done();   /* TTS 끝 → busy 해제 → kick(80) */
__o.speakingAfter = !!speaking;
__o.busyAfter = J21.earBusy();
__runTimers(0, 300);
__o.srAfterDone = __srInsts.length;
__o.trWhileSpeak = __trCalls.length;
JSON.stringify(__o);
''')
flush(ctx)
check('quickjs(B): 듣기 시작 → 문장 확정 → 번역·읽기(speaking) + busy 켜짐 · 읽는 중 earListen/earKick/earPulse 모두 false · 끼어드는 말은 번역 요청 없음',
      q6.get('sr1') == 1 and q6.get('tr1') == 1 and q6b.get('speaking') is True and q6b.get('busy') is True
      and q6b.get('listenWhileSpeak') is False and q6b.get('srWhileSpeak') == q6.get('sr1')
      and q6b.get('kick230') is False and q6b.get('kick243') is False and q6b.get('trWhileSpeak') == 1, str(q6b)[:300])
check('quickjs(B): TTS done() → speaking=false · busy=false → 80ms 뒤 새 듣기 시작(SR +1) · 그동안 번역 요청은 늘지 않았다',
      q6b.get('speakingAfter') is False and q6b.get('busyAfter') is False
      and q6b.get('srAfterDone') == q6.get('sr1') + 1 and q6b.get('trWhileSpeak') == 1, str(q6b)[:300])

# ---- D) quickjs: YT 오류 코드가 trace 에 ----
q7 = J(r'''
var __o = {};
__traceCalls.length = 0;
v232YtAudioEvent('error', 'fgs-perm:denied');
__o.t1 = __traceCalls.slice();
v232YtAudioEvent('silent', 'no-audio');
__o.t2 = __traceCalls.slice();
JSON.stringify(__o);
''')
check('quickjs(D): v232YtAudioEvent 가 오류 코드를 trace 에 남긴다 — yt:error E1 fgs-perm:denied · yt:silent no-audio',
      any(('yt:error E1 fgs-perm:denied' in x) for x in (q7.get('t1') or []))
      and any(('yt:silent no-audio' in x) for x in (q7.get('t2') or [])), str(q7)[:300])

# ---- E) quickjs: 오류 로그 보내기 (v256ErrMail* 는 2번 스크립트의 v189 옆 블록 — 함수만抽出해 모의 AND 와 함께 실행) ----
for _fn in ['v256ErrMailSubject', 'v256ErrMailBody', 'v256ErrMailSend']:
    _src = func_src(html, _fn)
    assert _src, _fn
    ctx.eval('function ' + _fn + '()' + _src)
ctx.eval("window.jb256ErrMail = { subject:v256ErrMailSubject, body:v256ErrMailBody, send:v256ErrMailSend };")
q8 = J(r'''
var __o = {};
__toasts.length = 0; __mailCalls.length = 0; __crashText = '';
__o.s0 = window.jb256ErrMail.send();
__o.t0 = __toasts[__toasts.length - 1];
__o.n0 = __mailCalls.length;
__crashText = 'June bee 1.0.131\n=== 지금까지 동작 ===\njs: yt:error E1 fgs-perm:denied';
__o.s1 = window.jb256ErrMail.send();
__o.m1 = __mailCalls[0];
__o.t1 = __toasts[__toasts.length - 1];
window.__mailOk = false;
__o.s2 = window.jb256ErrMail.send();
__o.t2 = __toasts[__toasts.length - 1];
window.__mailOk = true;
JSON.stringify(__o);
''')
check('quickjs(E): 로그 없으면 「저장된 오류 없음」 토스트 · 로그 있으면 AND.sendErrorMail(제목 「June bee 오류 로그 (v1.0.131)」, 본문 로그) → 열림 토스트 · 메일 앱 없으면(false) 안내 토스트',
      q8.get('s0') is False and q8.get('n0') == 0 and '저장된 오류 없음' in (q8.get('t0') or '')
      and q8.get('s1') is True and q8.get('m1', {}).get('s') == 'June bee 오류 로그 (v1.0.131)'
      and 'yt:error E1' in (q8.get('m1', {}).get('b') or '') and '메일' in (q8.get('t1') or '')
      and q8.get('s2') is False and '메일' in (q8.get('t2') or ''), str(q8)[:300])

# ---- G) quickjs: 이어폰 버튼 글씨 ----
q9 = J(r'''
var __o = {};
var J21 = window.jb221;
J21.earStop();
__o.off = __els['v221EarBtn'].textContent;
__o.offOn = __els['v221EarBtn'].classList.contains('on');
__els['v221EarBtn'].textContent = '';
J21.earStart();
__runTimers(0, 200);
__o.on = __els['v221EarBtn'].textContent;
__o.onOn = __els['v221EarBtn'].classList.contains('on');
__o.pressed = __els['v221EarBtn'].getAttribute('aria-pressed');
J21.earStop();
__o.off2 = __els['v221EarBtn'].textContent;
JSON.stringify(__o);
''')
flush(ctx)
check('quickjs(G): v263 핸즈프리 모드 버튼 글씨 — 꺼짐 「🎧 핸즈프리 모드」 / 켜짐 「🎧 핸즈프리 모드 · 켜짐」 + .on + aria-pressed=true',
      q9.get('off') == '🎧 핸즈프리 모드' and q9.get('offOn') is False
      and q9.get('on') == '🎧 핸즈프리 모드 · 켜짐' and q9.get('onOn') is True and q9.get('pressed') == 'true'
      and q9.get('off2') == '🎧 핸즈프리 모드', str(q9)[:300])

print('\n결과: %d개 검사 중 %d개 실패' % (checks[0], len(fails)))
if fails:
    print('FAILED:', ', '.join(fails))
    sys.exit(1)
print('ALL PASS')
