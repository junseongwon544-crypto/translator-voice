# -*- coding: utf-8 -*-
"""v278 검사 — 🇰🇷 한국어 질문 억양(끝말 피치)·? 자동 보정 + 오프라인(ML Kit) 번역 전 구어체 다듬기 + 여행 필수 구어체 로컬 사전

원준성 님 실기기 피드백 (2026-12-20):
  ① 한국어 질문 억양(끝말 올림/내림) 피치 감지 + 의문문 '?' 자동 보정 (온라인 Deepgram + 오프라인 Whisper + 브라우저 STT 공통)
     · 텍스트 기반: 의문형 어미(~나요·~가요·~까요·~을까요·~ㄹ까요·~니·~냐·~는지·~는가·~던가요·~실래요·~볼까요·~할까요 …) 또는
       의문사(얼마·어디·언제·누구·뭐·무엇·왜·어떻게·몇·어느·무슨) → 끝에 '?' 부착. 이미 ?/! 또는 명백한 평서문(모르겠어요·알겠어요)은 제외
     · 오디오 끝말 피치: 발화 끝 유성음 마지막 ~0.35초 vs 앞 ~0.35초 자기상관(autocorrelation) 피치 추정
       12%↑ 상승 → rising · 11%↓ 하강 → falling · 상승이면 '.'/무부호 → '?' (밥 먹었어 + rising → 밥 먹었어?)
       웹 AudioContext PCM(v278WebPitchStart/Read) · 앱 PitchTail.kt(AudioRecord/Whisper/Deepgram → srPitch 이벤트)
  ② 오프라인(ML Kit) 번역 전 문장 자동 다듬기 — 얼마에여→얼마예요? · 화장실 어디→화장실이 어디예요? · 안맵게→안 맵게 해 주세요. …
  ③ 여행 필수 구어체 로컬 사전 — 한국어 152문장 × en/ja/zh/th/vi/es 즉시 매칭(0.01초) · 사전에 없으면 다듬기·? 보정 후 ML Kit/온라인
  ④ 버전 278 / 1.0.134 · 최상단 v278 공지 7개 국어 · esprima · assets 바이트 일치 · Android PitchTail/Whisper/Deepgram/MainActivity 연결

  python3 tests/v278_ko_intonation_and_offline_phrasebook.py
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
PKG = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice')


def kt(name):
    p = os.path.join(PKG, name)
    return open(p, encoding='utf-8').read() if os.path.exists(p) else ''


MAIN_KT = kt('MainActivity.kt')
WHISPER_KT = kt('WhisperSpeech.kt')
DEEPGRAM_KT = kt('DeepgramSpeech.kt')
PITCH_KT = kt('PitchTail.kt')
LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uac00-\ud7af]')
fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-100s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-100s %s' % (name, detail))


def cut(a, b, src=None, start=0):
    src = html if src is None else src
    i = src.find(a, start)
    if i < 0:
        return ''
    j = src.find(b, i + len(a))
    return src[i:j] if j >= 0 else src[i:]


def find_lt(html):
    return html.find('✨ June bee v278 업데이트')


print('[① 버전 278 / 1.0.134 · 최상단 v278 공지 7개 국어 · 문법 · assets]')
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 334 · versionName 1.0.134', vc is not None and int(vc.group(1)) == 334 and vn is not None and vn.group(1) == '1.0.134',
      (vc.group(1) if vc else '') + ' / ' + (vn.group(1) if vn else ''))
check('1.0.134 정확히 9군데 (푸터·여행비서·appVersion 7) · 1.0.77 잔존 0 · 버전 폴백/상수 분리',
      html.count('1.0.134') == 9 and html.count('1.0.77') == 0
      and "ver = '1.0.' + '134'" in html and "var V265_VERSION = '1.0.' + '134', V265_VERSION_CODE = 334;" in html,
      str(html.count('1.0.134')))
cards = re.findall(r'✨ June bee v278 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v278 공지 7개 국어 · 비한국어 한글 0건 · 한국어에 억양/12%/?/얼마에여/안 맵게 해 주세요/152/6개 언어/0.01초',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)]
      and all(k in cards[0] for k in ['억양', '12%', '?', '얼마에여', '안 맵게 해 주세요', '152', '6개 언어', '0.01초']), str(len(cards)))
check('v278 공지가 각 언어 맨 위 · 그 아래 v277 카드 그대로 7개 국어 · 순서 v278 < v277 < v276 < v275',
      all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v334 " % lg) in html for lg in LANGS[1:])
      and "noticeBody:{ko:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v334 업데이트" in html
      and html.count('✨ June bee v278 업데이트') == 7 and html.count('✨ June bee v277 업데이트') == 7 and html.count('✨ June bee v276 ') == 7
      and html.find('✨ June bee v278 업데이트') < html.find('✨ June bee v277 업데이트') < html.find('✨ June bee v276 ')
      < html.find('✨ June bee v275 '))
blocks_js = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js, err = True, ''
for bi, b in enumerate(blocks_js):
    try:
        esprima.parseScript(b)
    except Exception as e:
        ok_js = False
        err = 'block %d: %s' % (bi, str(e)[:140])
        break
check('esprima — 모든 <script> 문법 통과 (%d블록)' % len(blocks_js), ok_js, err)
if os.path.exists(ASSETS):
    check('index.html == android/app/src/main/assets/index.html 바이트 일치', open(ASSETS, 'rb').read() == open(path, 'rb').read())
else:
    check('android/app/src/main/assets/index.html 존재', False, '없음')

print('\n[② v278 블록 · 번역/STT 파이프라인 배선]')
V278 = cut('  /* ==== v278 ', '  /* ==== /v278 ==== */', html)
check('v278 블록 존재 · 피치 상수(TAIL/PREV 350ms · RISE 1.12 · FALL 0.89 · FMIN 70 · FMAX 450) · 자기상관(x[i] * x[i + lag]) · 국소 봉우리(기본 주기) 선택',
      len(V278) > 30000 and 'var V278_PITCH_TAIL_MS = 350;' in V278 and 'var V278_PITCH_PREV_MS = 350;' in V278
      and 'var V278_PITCH_RISE = 1.12;' in V278 and 'var V278_PITCH_FALL = 0.89;' in V278
      and 'var V278_PITCH_FMIN = 70;' in V278 and 'var V278_PITCH_FMAX = 450;' in V278
      and 's += x[i] * x[i + lag];' in V278 and 'corr[i] >= corr[i - 1] && corr[i] >= corr[i + 1]' in V278
      and 'window.jb278 = {' in V278, str(len(V278)))
psrc = cut('  function polishSpeech(text, lang, allowAi, done){', '  /* ==== /v118 speech-clean helpers ==== */', html)
check('polishSpeech — cleanSpeech 뒤 v278ConsumePitch() 결과로 v278FinalizeSpeech(base, lang, pitch) 적용 (Deepgram·Whisper·브라우저 STT 공통 진입점)',
      'cleanSpeech(raw, lang) || raw;' in psrc
      and "typeof v278ConsumePitch === 'function'" in psrc
      and 'base = v278FinalizeSpeech(base, lang, v278Pitch) || base;' in psrc
      and psrc.find('cleanSpeech(raw, lang)') < psrc.find('v278FinalizeSpeech('))
tq = cut('  function translateQ(q, from, to, allowAi, onUpgrade){', '  // 웹(크롬·사파리) 번역: 구글 → MyMemory 순서', html)
check('translateQ — 맨 앞 v278PhraseLookup(q, from, to) 즉시 반환(Promise.resolve) · Offline deviceTranslate 앞단에도 사전 매칭 + v278PrepareOfflineText(q…) → AND.translateText',
      'var v278Hit = v278PhraseLookup(q, from, to);\n        if(v278Hit) return Promise.resolve(v278Hit);' in tq
      and tq.find('v278Hit') < tq.find('var f = langInfo(from).mm')
      and 'var v278DevHit = v278PhraseLookup(q, from, to);' in tq
      and "v278q = v278PrepareOfflineText(q, from, to) || q;" in tq
      and tq.find('v278PrepareOfflineText(q, from, to)') < tq.find('AND.translateText(v278q, mf, mt)'))
B2 = cut('  /* ---------- 음성인식 (Web Speech API 흉내) ---------- */', '/* ==== v129 boot selfcheck', html)
check('2번 스크립트 — on(\'srPitch\') 로 네이티브 끝말 억양(window.__v278RawPitch) 기록 · 기존 srFinal 브리지 줄 그대로',
      "on('srPitch', function(d){ try{ window.__v278RawPitch = (d && d.dir) ? String(d.dir) : ''; }catch(e278p){} });" in B2
      and "on('srFinal', function(d){ var s = live(); if(s && s.onresult) s.onresult(result(true, d.text)); });" in B2
      and B2.find("on('srPitch'") < B2.find("on('srFinal'"))
sl = cut('  function startListen(w, isLocked, keepText){', '  function finishListenTranslation(w){', html)
check('startListen — 새 듣기 v278ResetPitch/웹 PCM 탭(v278WebPitchStart) · onresult 마무리(final) 때 v278CaptureFinalPitch()',
      "if(!keepText){ try{ v278ResetPitch(); }catch(e278r){} }" in sl
      and 'try{ v278WebPitchStart(); }catch(e278w){}' in sl
      and "if(finals.trim()){ try{ v278CaptureFinalPitch(); }catch(e278c){} }" in sl
      and sl.find('v278CaptureFinalPitch()') < sl.find("if(finals.trim()){ baseText"))
ds = cut('  function dialogStart(keepText){', '  function dialogHandle(q){', html)
check('dialogStart(자동 대화) — 새 문장일 때 v278ResetPitch · 웹 탭 · 마무리(finalTxt) 때 v278CaptureFinalPitch()',
      "if(!keepText){" in ds and 'try{ v278ResetPitch(); }catch(e278dr){}' in ds
      and 'try{ v278WebPitchStart(); }catch(e278dw){}' in ds
      and "if(finalTxt.trim()){\n          try{ v278CaptureFinalPitch(); }catch(e278dc){}" in ds)
sr = cut('  function stopRecog(){', '  /* ==== v116 mic-paint helpers', html)
check('stopRecog — 웹 AudioContext PCM 탭 정지(v278WebPitchStop)', "if(typeof v278WebPitchStop === 'function') v278WebPitchStop();" in sr)
el = cut('  function v221EarListen(){', '  function v221ShowInterim(t){', html)
ec = cut('  function v221EarCommit(text){', '  function v221SpeakPlan(speaker){', html)
check('이어폰 모드(v221EarListen·v221EarCommit) — 억양 초기화/캡처 + 번역 직전 v278FinalizeSpeech(t, \'ko\', v278pEar)',
      "try{ v278ResetPitch(); }catch(e278er){}" in el
      and "try{ v278CaptureFinalPitch(); }catch(e278ec){}" in el
      and "v278pEar = v278ConsumePitch();" in ec and "t = v278FinalizeSpeech(t, 'ko', v278pEar) || t;" in ec
      and ec.find('v278FinalizeSpeech(t') < ec.find('translateQ('))

print('\n[③ Android — PitchTail.kt · WhisperSpeech · DeepgramSpeech · MainActivity]')
check('PitchTail.kt — object PitchTail · TAIL_MS=350 · PREV_MS=350 · RISE=1.12 · FALL=0.89 · F_MIN=70 · F_MAX=450 · 자기상관 루프 · 국소 봉우리 · rising/falling/flat 반환',
      'object PitchTail {' in PITCH_KT and 'const val TAIL_MS = 350' in PITCH_KT and 'const val PREV_MS = 350' in PITCH_KT
      and 'const val RISE = 1.12' in PITCH_KT and 'const val FALL = 0.89' in PITCH_KT
      and 'const val F_MIN = 70.0' in PITCH_KT and 'const val F_MAX = 450.0' in PITCH_KT
      and 'fun pitchHz(' in PITCH_KT and 'fun segmentPitch(' in PITCH_KT and 'fun directionFloat(' in PITCH_KT
      and 'fun directionFrames(' in PITCH_KT and 's += x[i] * x[i + lag]' in PITCH_KT
      and 'corr[i] >= best * PEAK_RATIO && corr[i] >= corr[i - 1] && corr[i] >= corr[i + 1]' in PITCH_KT
      and 'ratio >= RISE -> "rising"' in PITCH_KT and 'ratio <= FALL -> "falling"' in PITCH_KT and 'else -> "flat"' in PITCH_KT)
check('WhisperSpeech — @Volatile lastPitchDir · 발화 pcm 으로 PitchTail.directionFloat(pcm, SAMPLE_RATE) 를 Whisper 인식 전에 계산',
      '@Volatile var lastPitchDir: String = "flat"' in WHISPER_KT
      and 'lastPitchDir = try { PitchTail.directionFloat(pcm, SAMPLE_RATE) } catch (t: Throwable) { "flat" }' in WHISPER_KT
      and WHISPER_KT.find('PitchTail.directionFloat(pcm, SAMPLE_RATE)') < WHISPER_KT.find('WhisperEngine.transcribe(pcm, langTag)'))
dg_end = '        if (text.isBlank()) {\n            callback.onNoSpeech()\n        } else {\n            callback.onResult(text)\n        }\n        callback.onEnd()'
check('DeepgramSpeech — @Volatile lastPitchDir · 최근 PCM 링버퍼(recentPcm ~1.4초) · 결과 직전 PitchTail.directionFrames(recentPcm, SAMPLE_RATE) · 기존 onResult 블록 그대로 · Callback.onPitch 기본 구현',
      '@Volatile var lastPitchDir: String = "flat"' in DEEPGRAM_KT
      and 'val recentPcm = ArrayDeque<ShortArray>()' in DEEPGRAM_KT and 'val recentMaxSamples = SAMPLE_RATE * 14 / 10' in DEEPGRAM_KT
      and 'recentPcm.addLast(copy)' in DEEPGRAM_KT
      and 'lastPitchDir = try { PitchTail.directionFrames(recentPcm, SAMPLE_RATE) } catch (t: Throwable) { "flat" }' in DEEPGRAM_KT
      and dg_end in DEEPGRAM_KT
      and DEEPGRAM_KT.find('PitchTail.directionFrames(recentPcm, SAMPLE_RATE)') < DEEPGRAM_KT.find(dg_end)
      and 'fun onPitch(dir: String) {}' in DEEPGRAM_KT)
sw = cut('    private fun startWhisper(gen: Int, langTag: String) {', '    /**\n     * v201→v204 ⚡ Deepgram Nova-3', MAIN_KT)
sd = cut('    private fun startDeepgram(gen: Int, langTag: String) {', '    /** 구글 인식기 — 인터넷이 될 때 1순위.', MAIN_KT)
check('MainActivity — Whisper onResult: srPitch(dir=ws.lastPitchDir) 를 srFinal 직전에 emit · srFinal("text" to text) 그대로',
      'try { emit("srPitch", "dir" to ws.lastPitchDir) } catch (t: Throwable) { }' in sw
      and 'emit("srFinal", "text" to text)' in sw and sw.find('emit("srPitch"') < sw.find('emit("srFinal", "text" to text)'))
check('MainActivity — Deepgram onResult: srConf 뒤 · srFinal 직전에 srPitch(dir=ds.lastPitchDir) emit',
      'try { emit("srPitch", "dir" to ds.lastPitchDir) } catch (t: Throwable) { }' in sd
      and 'emit("srFinal", "text" to text, "why" to ds.lastCutWhy, "info" to ds.lastCutInfo)' in sd
      and sd.find('emit("srConf"') < sd.find('emit("srPitch"') < sd.find('emit("srFinal", "text" to text, "why" to ds.lastCutWhy'))

print('\n[④ quickjs — 한국어 물음표 보정 · 구어체 정규화]')
HARNESS = "var window = {};\n" + V278 + "\n"
Q1 = HARNESS + r'''
var out = {};
function n(s){ return v278NormalizeKoSpeech(s); }
function f(s, p){ return v278FinalizeSpeech(s, 'ko', p); }
/* ② 오프라인 번역 전 문장 다듬기 — 필수 9예 */
out.n_얼마 = n('얼마에여');
out.n_어디 = n('어디에여');
out.n_화장실 = n('화장실 어디');
out.n_이거뭐 = n('이거 뭐에여');
out.n_안맵게 = n('안맵게');
out.n_계산 = n('계산이여');
out.n_카드 = n('카드 되여');
out.n_물좀 = n('물 좀');
out.n_깎아 = n('깎아줘요');
/* 문장 안 변형 */
out.n_b1 = n('이거 얼마에여');
out.n_b2 = n('화장실 어디에여');
out.n_b3 = n('이거 안맵게 해줘');
out.n_b4 = n('카드 결제 되여');
out.n_b5 = n('물 한 병 주세요');
out.n_b6 = n('밥 먹었어?');
out.n_b7 = n('있는 거 빼 주세요');
/* 텍스트 의문문 '?' */
out.q1 = f('얼마예요', '');
out.q2 = f('여기까지 어떻게 가요', '');
out.q3 = f('뭐 먹을까요', '');
out.q4 = f('갈 수 있어요', '');
out.q5 = f('먹었니', '');
out.q6 = f('갈 거냐', '');
out.q7 = f('무슨 일인지', '');
out.q8 = f('먹는가', '');
out.q9 = f('드실래요', '');
out.q10 = f('볼까요', '');
out.q11 = f('할까요', '');
out.q12 = f('어디 가요', '');
out.q13 = f('이거 뭐예요', '');
out.q14 = f('누구예요', '');
out.q15 = f('몇 시예요', '');
out.q16 = f('어느 쪽이에요', '');
/* 평서문 제외 */
out.e1 = f('모르겠어요', '');
out.e2 = f('모르겠어요', 'rising');
out.e3 = f('알겠어요', '');
out.e4 = f('알겠어요', 'rising');
out.e5 = f('감사합니다', '');
out.e6 = f('잘 가요', '');
out.e7 = f('언니', '');
out.e8 = f('배불러요', '');
/* 억양(피치) — rising 만 '?' · falling/flat 은 평서문 유지 */
out.p1 = f('밥 먹었어', 'rising');
out.p2 = f('밥 먹었어', 'falling');
out.p3 = f('밥 먹었어', 'flat');
out.p4 = f('밥 먹었어', '');
out.p5 = f('날씨 좋아', 'rising');
out.p6 = f('날씨 좋아', 'falling');
out.p7 = applyq('밥 먹었어', 'rising');
out.p8 = applyq('밥 먹었어.', 'rising');
out.p9 = applyq('밥 먹었어.', 'falling');
out.p10 = f('이거 주세요', 'rising');
out.p11 = f('감사합니다', 'rising');
/* 이미 ?/! · 한국어 아님 */
out.k1 = f('밥 먹었어!', 'rising');
out.k2 = f('밥 먹었어?', 'falling');
out.k3 = f('이거 얼마예요?', '');
out.k4 = f('Hello', 'rising');
out.k5 = f('Where is it', 'rising');
/* 준비 함수 (ML Kit 앞단) */
out.o1 = v278PrepareOfflineText('얼마에여', 'ko', 'en');
out.o2 = v278PrepareOfflineText('카드 되여', 'ko', 'th');
out.o3 = v278PrepareOfflineText('Hello', 'en', 'ko');
function applyq(s, p){ return v278ApplyQuestionMark(s, p); }
JSON.stringify(out);
'''
Q1 = Q1.replace('function applyq(s, p){ return v278ApplyQuestionMark(s, p); }\nJSON.stringify(out);',
                'JSON.stringify(out);')
# applyq 는 hoisting 으로 위에서 써도 된다 (함수 선언) — 맨 아래 선언을 위로 옮긴다
Q1 = Q1.replace("function applyq(s, p){ return v278ApplyQuestionMark(s, p); }\n", "")
Q1 = Q1.replace("var out = {};\n", "var out = {};\nfunction applyq(s, p){ return v278ApplyQuestionMark(s, p); }\n")
try:
    q1 = json.loads(quickjs.Context().eval(Q1))
except Exception as exc:  # noqa: BLE001
    q1 = {}
    print('  quickjs(v278 text) 오류:', str(exc)[:400])
check('구어체 정규화 9예 — 얼마에여→얼마예요? · 어디에여→어디예요? · 화장실 어디→화장실이 어디예요? · 이거 뭐에여→이거 뭐예요? · 안맵게→안 맵게 해 주세요. · 계산이여→계산해 주세요. · 카드 되여→카드 되나요? · 물 좀→물 좀 주세요. · 깎아줘요→조금 깎아 주세요.',
      q1.get('n_얼마') == '얼마예요?' and q1.get('n_어디') == '어디예요?' and q1.get('n_화장실') == '화장실이 어디예요?'
      and q1.get('n_이거뭐') == '이거 뭐예요?' and q1.get('n_안맵게') == '안 맵게 해 주세요.'
      and q1.get('n_계산') == '계산해 주세요.' and q1.get('n_카드') == '카드 되나요?'
      and q1.get('n_물좀') == '물 좀 주세요.' and q1.get('n_깎아') == '조금 깎아 주세요.',
      str([q1.get(k) for k in ['n_얼마', 'n_어디', 'n_화장실', 'n_이거뭐', 'n_안맵게', 'n_계산', 'n_카드', 'n_물좀', 'n_깎아']]))
check('문장 안 변형 — 이거 얼마에여→이거 얼마예요? · 화장실 어디에여→화장실이 어디예요? · 이거 안맵게 해줘→이거 안 맵게 해 주세요. · 카드 결제 되여→카드 되나요? · 물 한 병 주세요 유지 · 밥 먹었어? 유지',
      q1.get('n_b1') == '이거 얼마예요?' and q1.get('n_b2') == '화장실이 어디예요?'
      and q1.get('n_b3') == '이거 안 맵게 해 주세요.' and q1.get('n_b4') == '카드 되나요?'
      and q1.get('n_b5') == '물 한 병 주세요.' and q1.get('n_b6') == '밥 먹었어?' and q1.get('n_b7') == '있는 거 빼 주세요.',
      str([q1.get(k) for k in ['n_b1', 'n_b2', 'n_b3', 'n_b4', 'n_b5', 'n_b6', 'n_b7']]))
check('텍스트 의문문 — 의문형 어미(가요·까요·나요·실래요·는지·는가·니·냐) 또는 의문사(얼마·어떻게·뭐·무슨·어디·누구·몇·어느) → ? 부착',
      q1.get('q1') == '얼마예요?' and q1.get('q2') == '여기까지 어떻게 가요?' and q1.get('q3') == '뭐 먹을까요?'
      and q1.get('q5') == '먹었니?' and q1.get('q6') == '갈 거냐?' and q1.get('q7') == '무슨 일인지?'
      and q1.get('q8') == '먹는가?' and q1.get('q9') == '드실래요?' and q1.get('q10') == '볼까요?' and q1.get('q11') == '할까요?'
      and q1.get('q12') == '어디 가요?' and q1.get('q13') == '이거 뭐예요?' and q1.get('q14') == '누구예요?'
      and q1.get('q15') == '몇 시예요?' and q1.get('q16') == '어느 쪽이에요?',
      str([q1.get('q%d' % i) for i in range(1, 17)]))
check('명백한 평서문 제외 — 모르겠어요·알겠어요(상승 억양이어도) · 감사합니다 · 잘 가요 · 언니 · 배불러요',
      q1.get('e1') == '모르겠어요.' and q1.get('e2') == '모르겠어요.' and q1.get('e3') == '알겠어요.' and q1.get('e4') == '알겠어요.'
      and q1.get('e5') == '감사합니다.' and q1.get('e6') == '잘 가요.' and q1.get('e7') == '언니.' and q1.get('e8') == '배불러요.',
      str([q1.get('e%d' % i) for i in range(1, 9)]))
check('억양 보정 — 밥 먹었어+rising→밥 먹었어? · falling/flat/빈값→밥 먹었어. · 날씨 좋아+rising→? · 이거 주세요+rising→? · 감사합니다+rising→평서문 유지',
      q1.get('p1') == '밥 먹었어?' and q1.get('p2') == '밥 먹었어.' and q1.get('p3') == '밥 먹었어.' and q1.get('p4') == '밥 먹었어.'
      and q1.get('p5') == '날씨 좋아?' and q1.get('p6') == '날씨 좋아.' and q1.get('p10') == '이거 주세요?' and q1.get('p11') == '감사합니다.',
      str([q1.get(k) for k in ['p1', 'p2', 'p3', 'p4', 'p5', 'p6', 'p10', 'p11']]))
check('applyQuestionMark — 부호 없음/마침표 모두 rising 이면 ? · falling 이면 마침표 유지 · 이미 ?/! 그대로 · 비한국어 그대로',
      q1.get('p7') == '밥 먹었어?' and q1.get('p8') == '밥 먹었어?' and q1.get('p9') == '밥 먹었어.'
      and q1.get('k1') == '밥 먹었어!' and q1.get('k2') == '밥 먹었어?' and q1.get('k3') == '이거 얼마예요?'
      and q1.get('k4') == 'Hello' and q1.get('k5') == 'Where is it',
      str([q1.get(k) for k in ['p7', 'p8', 'p9', 'k1', 'k2', 'k3', 'k4', 'k5']]))
check('v278PrepareOfflineText — ML Kit 직전 한국어만 정규화(얼마에여→얼마예요? · 카드 되여→카드 되나요?) · 비한국어 그대로',
      q1.get('o1') == '얼마예요?' and q1.get('o2') == '카드 되나요?' and q1.get('o3') == 'Hello')

print('\n[⑤ quickjs — 합성 사인파 PCM 상승/하강 억양 감지 (자기상관)]')
Q2 = HARNESS + r'''
function tone(freq, ms, sr, amp){
  var n = Math.floor(sr * ms / 1000), a = new Array(n), i;
  for(i = 0; i < n; i++) a[i] = Math.sin(2 * Math.PI * freq * i / sr) * (amp || 0.3);
  return a;
}
function harm(freq, ms, sr){
  var n = Math.floor(sr * ms / 1000), a = new Array(n), i;
  for(i = 0; i < n; i++){
    var t = i / sr;
    a[i] = 0.24 * Math.sin(2 * Math.PI * freq * t) + 0.12 * Math.sin(2 * Math.PI * 2 * freq * t) + 0.06 * Math.sin(2 * Math.PI * 3 * freq * t);
  }
  return a;
}
var SR = 16000;
var out = {};
out.rise = v278PitchAnalyze(tone(150, 1000, SR).concat(tone(220, 350, SR)), SR);
out.fall = v278PitchAnalyze(tone(220, 1000, SR).concat(tone(150, 350, SR)), SR);
out.flat = v278PitchAnalyze(tone(180, 1350, SR), SR);
out.small = v278PitchAnalyze(tone(150, 1000, SR).concat(tone(160, 350, SR)), SR);
out.tailSil = v278PitchAnalyze(tone(150, 1000, SR).concat(tone(220, 350, SR)).concat(tone(0, 250, SR)), SR);
out.i16 = v278PitchAnalyze(tone(150, 1000, SR).concat(tone(220, 350, SR)).map(function(v){ return Math.round(v * 32767); }), SR);
out.sr48 = v278PitchAnalyze(tone(150, 1000, 48000).concat(tone(220, 350, 48000)), 48000);
out.hRise = v278PitchAnalyze(harm(150, 1000, SR).concat(harm(220, 350, SR)), SR);
out.hFall = v278PitchAnalyze(harm(220, 1000, SR).concat(harm(150, 350, SR)), SR);
out.hFlat = v278PitchAnalyze(harm(180, 1350, SR), SR);
out.short = v278PitchAnalyze(tone(150, 100, SR), SR);
out.silent = v278PitchAnalyze(tone(0, 1350, SR), SR);
out.lowRise = v278PitchAnalyze(tone(120, 1000, SR).concat(tone(180, 350, SR)), SR);
/* 최종 문장 보정까지 한 줄 연결 */
out.sentRise = v278FinalizeSpeech('밥 먹었어', 'ko', out.rise.dir);
out.sentFall = v278FinalizeSpeech('밥 먹었어', 'ko', out.fall.dir);
out.sentFlat = v278FinalizeSpeech('밥 먹었어', 'ko', out.flat.dir);
/* 캡처/소비 — 네이티브 srPitch 값(window.__v278RawPitch)이 이번 문장에만 적용 */
window.__v278RawPitch = '';
v278ResetPitch();
window.__v278RawPitch = 'rising';
out.cap1 = v278CaptureFinalPitch();
out.con1 = v278ConsumePitch();
out.con2 = v278ConsumePitch();
JSON.stringify(out);
'''
try:
    q2 = json.loads(quickjs.Context().eval(Q2))
except Exception as exc:  # noqa: BLE001
    q2 = {}
    print('  quickjs(v278 pitch) 오류:', str(exc)[:400])


def d(k):
    return q2.get(k) or {}


check('상승 150→220Hz — rising · ratio ≥ 1.12 · tail 200~240Hz · prev 135~165Hz',
      d('rise').get('dir') == 'rising' and d('rise').get('ratio', 0) >= 1.12
      and 200 <= d('rise').get('tail', 0) <= 240 and 135 <= d('rise').get('prev', 0) <= 165, str(d('rise')))
check('하강 220→150Hz — falling · ratio ≤ 0.89 · tail 135~165Hz · prev 200~240Hz',
      d('fall').get('dir') == 'falling' and d('fall').get('ratio', 9) <= 0.89
      and 135 <= d('fall').get('tail', 0) <= 165 and 200 <= d('fall').get('prev', 0) <= 240, str(d('fall')))
check('평탄 180Hz — flat · ratio ≈ 1 · 12% 미만 상승(150→160 = 1.07)은 flat',
      d('flat').get('dir') == 'flat' and abs(d('flat').get('ratio', 0) - 1) < 0.05
      and d('small').get('dir') == 'flat' and d('small').get('ratio', 9) < 1.12, str([d('flat'), d('small')]))
check('끝 0.25초 무음이 붙어도 마지막 유성음까지 잘라 rising · int16 PCM(-32768~32767) 도 rising · 48kHz 도 rising',
      d('tailSil').get('dir') == 'rising' and d('tailSil').get('end', 0) < 22000
      and d('i16').get('dir') == 'rising' and d('sr48').get('dir') == 'rising', str([d('tailSil').get('dir'), d('i16').get('dir'), d('sr48').get('dir')]))
check('기본파+배음(사람 목소리형) — 상승 rising · 하강 falling · 평탄 flat (옥타브 오류 없음) · 낮은 목소리 120→180 rising',
      d('hRise').get('dir') == 'rising' and d('hFall').get('dir') == 'falling' and d('hFlat').get('dir') == 'flat'
      and d('lowRise').get('dir') == 'rising', str([d('hRise'), d('hFall'), d('hFlat'), d('lowRise')]))
check('너무 짧거나(0.1초) 무음이면 flat · tail/prev 0',
      d('short').get('dir') == 'flat' and d('silent').get('dir') == 'flat' and d('silent').get('tail') == 0)
check('억양→문장 최종 보정 — rising: 밥 먹었어? · falling/flat: 밥 먹었어.',
      q2.get('sentRise') == '밥 먹었어?' and q2.get('sentFall') == '밥 먹었어.' and q2.get('sentFlat') == '밥 먹었어.',
      str([q2.get('sentRise'), q2.get('sentFall'), q2.get('sentFlat')]))
check('네이티브 억양 캡처/소비 — window.__v278RawPitch=rising → Capture=rising → Consume=rising → 다음은 빈값 (한 문장에 한 번만)',
      q2.get('cap1') == 'rising' and q2.get('con1') == 'rising' and q2.get('con2') == '',
      str([q2.get('cap1'), q2.get('con1'), q2.get('con2')]))

print('\n[⑥ quickjs — 여행 필수 구어체 로컬 사전 (152문장 × 6개 언어 즉시 매칭)]')
Q3 = HARNESS + r'''
var out = {};
out.cnt = v278PhraseCount();
var badLang = 0, badKey = 0, badKo = 0, hangulTarget = 0, i, j;
var T = ['en', 'ja', 'zh', 'th', 'vi', 'es'];
var HG = /[\uAC00-\uD7AF]/;
var cats = {};
for(i = 0; i < V278_PHRASEBOOK.length; i++){
  var e = V278_PHRASEBOOK[i];
  if(!e.ko || !e.category && !e.cat) badKo++;
  if(e.cat){ cats[e.cat] = (cats[e.cat] || 0) + 1; }
  for(j = 0; j < T.length; j++){
    var l = T[j];
    if(!e[l] || !String(e[l]).trim()) badLang++;
    if(l !== 'ja' && l !== 'zh' && HG.test(String(e[l] || ''))) hangulTarget++;
  }
  for(j = 0; j < T.length; j++){
    if(v278PhraseLookup(e.ko, 'ko', T[j]) !== e[T[j]]) badKey++;
  }
}
out.badLang = badLang; out.badKey = badKey; out.badKo = badKo; out.hangulTarget = hangulTarget;
out.cats = cats;
/* 필수 예 — 정규화된 말투로도 사전 즉시 매칭 */
out.a1 = v278PhraseLookup('얼마에여', 'ko', 'en');
out.a2 = v278PhraseLookup('이거 얼마예요?', 'ko', 'ja');
out.a3 = v278PhraseLookup('화장실 어디', 'ko', 'zh');
out.a4 = v278PhraseLookup('계산이여', 'ko', 'es');
out.a5 = v278PhraseLookup('카드 되여', 'ko', 'th');
out.a6 = v278PhraseLookup('안맵게', 'ko', 'vi');
out.a7 = v278PhraseLookup('깎아줘요', 'ko', 'en');
out.a8 = v278PhraseLookup('물 좀', 'ko', 'en');
out.a9 = v278PhraseLookup('이거 뭐에여', 'ko', 'en');
out.a10 = v278PhraseLookup('도와주세요', 'ko', 'ja');
/* 카테고리별 대표 */
out.c1 = v278PhraseLookup('물 좀 주세요', 'ko', 'th');
out.c2 = v278PhraseLookup('땅콩 빼 주세요', 'ko', 'vi');
out.c3 = v278PhraseLookup('조금 깎아 주세요', 'ko', 'es');
out.c4 = v278PhraseLookup('공항으로 가 주세요', 'ko', 'zh');
out.c5 = v278PhraseLookup('체크인하고 싶어요', 'ko', 'en');
out.c6 = v278PhraseLookup('여권을 잃어버렸어요', 'ko', 'ja');
/* 없는 문장 · 다른 방향 · 지원 밖 언어 */
out.miss = v278PhraseLookup('오늘 날씨가 정말 좋네요', 'ko', 'en');
out.notko = v278PhraseLookup('얼마예요', 'en', 'ko');
out.toko = v278PhraseLookup('얼마예요', 'ko', 'ko');
out.badtg = v278PhraseLookup('얼마예요', 'ko', 'de');
out.empty = v278PhraseLookup('', 'ko', 'en');
/* 즉시 매칭 속도 — 300번 조회 */
var t0 = (new Date()).getTime();
for(i = 0; i < 50; i++){
  v278PhraseLookup('이거 얼마예요?', 'ko', 'en');
  v278PhraseLookup('화장실 어디', 'ko', 'th');
  v278PhraseLookup('계산이여', 'ko', 'ja');
  v278PhraseLookup('물 좀 주세요', 'ko', 'es');
  v278PhraseLookup('깎아줘요', 'ko', 'vi');
  v278PhraseLookup('카드 되여', 'ko', 'zh');
}
out.ms = (new Date()).getTime() - t0;
/* 키 정규화 — 공백·문장부호·흔한 종결 변형을 합친다 */
out.k1 = v278PhraseKey('얼마예요?');
out.k2 = v278PhraseKey('얼마 에여');
out.k3 = v278PhraseKey(' 화장실 어디!! ');
out.k4 = v278PhraseKey('화장실이 어디예요');
JSON.stringify(out);
'''
try:
    q3 = json.loads(quickjs.Context().eval(Q3))
except Exception as exc:  # noqa: BLE001
    q3 = {}
    print('  quickjs(v278 phrasebook) 오류:', str(exc)[:400])
check('사전 120~200문장 (v300 보강 후 175문장) · 모든 문장 6개 언어 비어 있지 않음 · 비한국어 번역에 한글 0건 · 9개 분류(식당·알레르기·가격·결제·길·시설·숙소·긴급·기본)',
      q3.get('cnt') == 175 and q3.get('badLang') == 0 and q3.get('hangulTarget') == 0 and q3.get('badKo') == 0
      and len(q3.get('cats', {})) >= 9 and all(v >= 10 for v in (q3.get('cats') or {}).values()),
      str({k: q3.get(k) for k in ['cnt', 'badLang', 'hangulTarget', 'badKo']}) + ' ' + str(q3.get('cats')))
check('사전 등록 문장 전부 — v278PhraseLookup(e.ko, ko, 각 언어) == 사전 값 (키 중복·정규화 충돌 없음)',
      q3.get('badKey') == 0, str(q3.get('badKey')))
check('구어체 말투도 즉시 매칭 — 얼마에여→How much is it? · 이거 얼마예요?→これはいくらですか？ · 화장실 어디→중국어 · 계산이여→La cuenta, por favor · 카드 되여→태국어',
      q3.get('a1') == 'How much is it?' and q3.get('a2') == 'これはいくらですか？'
      and q3.get('a3') == '洗手间在哪里？' and q3.get('a4') == 'La cuenta, por favor'
      and q3.get('a5') == 'ใช้บัตรเครดิตได้ไหมครับ',
      str([q3.get(k) for k in ['a1', 'a2', 'a3', 'a4', 'a5']]))
check('안맵게→베트남어 · 깎아줘요→할인 · 물 좀→영어 · 이거 뭐에여→What is this? · 도와주세요→助けてください',
      q3.get('a6') == 'Không cay nhé' and q3.get('a7') == 'Can you give me a discount?'
      and q3.get('a8') == 'Some water, please' and q3.get('a9') == 'What is this?' and q3.get('a10') == '助けてください',
      str([q3.get(k) for k in ['a6', 'a7', 'a8', 'a9', 'a10']]))
check('분류별 대표 6개 언어 — 물 좀 주세요→태국어 · 땅콩 빼 주세요→베트남어 · 조금 깎아 주세요→스페인어 · 공항으로 가 주세요→중국어 · 체크인하고 싶어요→영어 · 여권을 잃어버렸어요→일본어',
      q3.get('c1') == 'ขอน้ำหน่อยครับ' and q3.get('c2') == 'Xin đừng cho đậu phộng' and q3.get('c3') == '¿Me lo puede dejar más barato?'
      and q3.get('c4') == '请去机场' and q3.get('c5') == "I'd like to check in" and q3.get('c6') == 'パスポートをなくしました',
      str([q3.get(k) for k in ['c1', 'c2', 'c3', 'c4', 'c5', 'c6']]))
check('사전에 없는 문장은 빈값(→ ML Kit/온라인으로) · 한국어→한국어·비한국어 출발·지원 밖 언어(de)·빈 문장 모두 빈값',
      q3.get('miss') == '' and q3.get('notko') == '' and q3.get('toko') == '' and q3.get('badtg') == '' and q3.get('empty') == '')
check('즉시 매칭 — 300번 조회 1초 미만 (0.01초 내 반환 기준 여유) · 키 정규화(공백·부호·에여/예요 합침)',
      isinstance(q3.get('ms'), int) and q3.get('ms') < 1000
      and q3.get('k1') == q3.get('k2') == '얼마예요' and q3.get('k3') == q3.get('k4') == '화장실이어디예요',
      'ms=%s keys=%s' % (q3.get('ms'), [q3.get('k1'), q3.get('k2'), q3.get('k3'), q3.get('k4')]))

print('\n[⑦ 보존 — v277·v276·v118 기능]')
check('v277 유지 — 설명서 스와이프 v271ManualSwipe/상수 28 · 코치마크 V275_COACH_MS = 5800 · v275 FanItem',
      'var V277_MANUAL_SW = 28;' in html and 'function v271ManualSwipe(' in html and 'V275_COACH_MS = 5800' in html)
check('v276 유지 — 챕터 2 커뮤니티(#v276CommModal) · v118 cleanSpeech/polishSpeech 경로 유지 · srFinal 브리지 유지',
      'id="v276CommModal"' in html and 'function v276OpenCommunity(' in html
      and 'function cleanSpeech(text, lang){' in html and psrc.find('cleanSpeech(raw, lang)') < psrc.find('v278FinalizeSpeech(')
      and "on('srFinal', function(d){ var s = live(); if(s && s.onresult) s.onresult(result(true, d.text)); });" in html)
check('v204·v251 유지 — DeepgramSpeech 결과 블록(if text.isBlank else callback.onResult) 그대로 · MainActivity srConf < srFinal',
      dg_end in DEEPGRAM_KT and 'if (low.isNotEmpty()) emit("srConf", "words" to org.json.JSONArray(low))' in MAIN_KT)

print('\n' + '=' * 74)
if fails:
    print('v278 실패 %d / %d' % (len(fails), checks[0]))
    for x in fails:
        print('  -', x)
    sys.exit(1)
print('v278 %d개 검사 전부 통과 ✅' % checks[0])
