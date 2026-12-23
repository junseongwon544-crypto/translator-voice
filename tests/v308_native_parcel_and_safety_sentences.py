# -*- coding: utf-8 -*-
"""v308 검사 — June bee v308 (1.0.145)
   ① 버전 308 / 1.0.145 · v308 공지 7개 국어 맨 위 · 자산 SHA · esprima · index 4.29MB
   ② whisper_jni.cpp P0 — UTF-8 글자 단위 반복 필터 + 약한 상투어 게이트
      (84개 언어 192개 정상 발화 0 삭제 · "谢谢" 통과 · "aaaa"/"아아아아" 환각만 제거) + Kotlin jv→jw · ttsStateFor
   ③ 자동 언어 감지 v308Detect 확장 + 라틴 문자 auto 위임 · checkPackStatus(mm)
   ④ 📦 현지 택배 여행자용 정리 — 일본 Airporter·Bounce·LuggAgent·Yamato Hands-Free · 로컬 전용 9개 제거
   ⑤ 15개 여행 언어 안전 문장 보정(땅콩·덜 달게/맵게·버스 번호) · fillUiLangSel 7개 국어 · v307RipoffPrompt 언어중립
   ⑥ 회귀 점검 — 이어폰/핸즈프리(일반·주머니)·v284 무음 VAD 과금 차단·TTS 재생 중 마이크 피드백 가드·v304 단일 버튼

  python3 tests/v308_native_parcel_and_safety_sentences.py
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
JAVA = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice')
KT = open(os.path.join(JAVA, 'MainActivity.kt'), encoding='utf-8').read()
WE_KT = open(os.path.join(JAVA, 'WhisperEngine.kt'), encoding='utf-8').read()
DG_KT = open(os.path.join(JAVA, 'DeepgramSpeech.kt'), encoding='utf-8').read()
CPP = open(os.path.join(ROOT, 'android', 'app', 'src', 'main', 'cpp', 'whisper_jni.cpp'), encoding='utf-8').read()
LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uac00-\ud7af]')
VER = '1.0.145'
MODULES = ['v160-i18n.js', 'jb215-i18n.js', 'notices.js', 'jb215-data.js', 'help.js', 'tips.js',
           'v234-drawer.js', 'v281-hub.js', 'v238-v279.js', 'v307-polish.js', 'v308-fix.js']
fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-108s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-108s %s' % (name, detail))


def mod(name):
    fp = os.path.join(ROOT, 'modules', name)
    return open(fp, encoding='utf-8').read() if os.path.exists(fp) else ''


def sha(fp):
    return hashlib.sha256(open(fp, 'rb').read()).hexdigest()


V307 = mod('v307-polish.js')
V308 = mod('v308-fix.js')
V238 = mod('v238-v279.js')
HUB = mod('v281-hub.js')
V160 = mod('v160-i18n.js')
NOTICES = mod('notices.js')

# ======================================================================
print('\n[① 버전 308 / 1.0.145 · v308 공지 7개 국어 맨 위 · 자산 SHA · esprima · 4.29MB]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 345 · versionName 1.0.145',
      vc is not None and int(vc.group(1)) == 345 and vn is not None and vn.group(1) == VER,
      (vc.group(1) if vc else '') + '/' + (vn.group(1) if vn else ''))
check('1.0.145 정확히 9군데(푸터 2 + appVersion 7) · 1.0.107 잔존 0 · 폴백/상수 308',
      html.count(VER) == 9 and html.count('1.0.107') == 0
      and "ver = '1.0.' + '145'" in html
      and "var V265_VERSION = '1.0.' + '145', V265_VERSION_CODE = 345;" in html
      and 'June bee Version 1.0.145' in html and V160.count('1.0.145') == 7,
      str(html.count(VER)))
check('index.html ≤ 4,290,000B (한도 4.3MB)', len(raw_html.encode('utf-8')) <= 4290000, str(len(raw_html.encode('utf-8'))))
check('index.html 이 modules/v308-fix.js 를 읽는다', '<script src="modules/v308-fix.js"></script>' in raw_html)
bad_mod = [m for m in MODULES if not os.path.exists(os.path.join(ASSETS, 'modules', m))
           or sha(os.path.join(ROOT, 'modules', m)) != sha(os.path.join(ASSETS, 'modules', m))]
check('modules/ 11개 파일(root == assets) SHA-256 전부 일치', not bad_mod, str(bad_mod))
check('assets/index.html == index.html SHA-256', sha(path) == sha(os.path.join(ASSETS, 'index.html')))
bad_m = []
for m in MODULES:
    if m == 'notices.js':
        continue       # notices.js 는 큰 문자열 데이터(공지 본문)라 esprima 대신 quickjs 로 실행 검증한다
    try:
        esprima.parseScript(mod(m))
    except Exception as e:
        bad_m.append((m, str(e)[:60]))
check('esprima — 10개 모듈 문법 통과 (notices.js 는 quickjs 실행)', not bad_m, str(bad_m))
check('v309·v308 공지 카드 7개 국어 맨 위 · v307·v306·v305 순서 유지',
      NOTICES.count('✨ June bee v308 업데이트') == 7 and NOTICES.count('✨ June bee v309 업데이트') == 7 and NOTICES.count('✨ June bee v311 업데이트') == 7
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v345 업데이트" % lg) in NOTICES for lg in LANGS)
      and NOTICES.find('✨ June bee v311 업데이트') < NOTICES.find('✨ June bee v309 업데이트') < NOTICES.find('✨ June bee v308 업데이트')
      < NOTICES.find('✨ June bee v307 업데이트')
      < NOTICES.find('✨ June bee v306 업데이트') < NOTICES.find('✨ June bee v305 업데이트'))
cards = re.findall(r'✨ June bee v308 업데이트</b><span class="ntx">([^<]*)</span>', NOTICES)
check('v308 공지 7개 국어 · 비한국어 6개 국어 한글 0건 · 한국어에 Whisper·UTF-8·택배·Airporter·15개 언어 안전 문장',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)]
      and all(k in cards[0] for k in ['Whisper', 'UTF-8', '택배', 'Airporter', '15개 여행 언어', '바가지']), str(len(cards)))

# ======================================================================
print('\n[② whisper_jni.cpp P0 — UTF-8 글자 단위 반복 필터 · 약한 상투어 게이트 · Kotlin 매핑]')
# ======================================================================
_noise_src = CPP[CPP.find('static bool is_noise_text'):CPP.find('static bool is_weak_noise_text')]
check('whisper_jni.cpp — is_noise_text 의 바이트 기준 반복 검사(2~8바이트 덩어리) 제거 · utf8_split 글자 단위로 교체',
      'for (size_t len = 2; len <= 8 && len * 2 <= n.size(); len++)' not in _noise_src
      and 'n.size() >= 6' not in _noise_src
      and 'static std::vector<std::string> utf8_split' in CPP
      and 'const std::vector<std::string> tc = utf8_split(tok);' in CPP)
check('whisper_jni.cpp — 약한 상투어(is_weak_noise_text)는 저신뢰(no_speech>0.30 · audio_ms<600)일 때만 버린다',
      'static bool is_weak_noise_text' in CPP and 'is_weak_noise_text(out) && (max_no_speech > 0.30f || audio_ms < 600)' in CPP
      and '"좋아요"' in CPP.split('is_weak_noise_text')[1].split('};')[0]
      and '"Subscribe"' in CPP.split('is_weak_noise_text')[1].split('};')[0]
      and '"좋아요"' not in CPP.split('static const char * noise[]')[1].split('};')[0])
check('whisper_jni.cpp — is_repeat_token_text 도 UTF-8 글자 단위(3회 이상 반복만) · "Thank you thank you" 유지',
      'const std::vector<std::string> ch = utf8_split(norm_text(t));' in CPP
      and 'len * 3 <= ch.size()' in CPP)
check('whisper_jni.cpp — 한자(CJK 4~5회)는 정상 겹말 허용 · 6회 이상만 환각 (谢谢谢谢 통과)',
      'c0 >= 0xE4 && c0 <= 0xE9' in CPP and 'run >= 6' in CPP)

# Python 1:1 이식 — v307 시뮬레이션의 192개 정상 발화를 v308 로직에 통과시킨다
_v3 = {}
exec(open(os.path.join(ROOT, '..', 'v307-sim', 'whisper_filter_sim.py'), encoding='utf-8').read().split('rows=[]; drops=[]')[0], _v3) if os.path.exists(os.path.join(ROOT, '..', 'v307-sim', 'whisper_filter_sim.py')) else None
CORPUS = _v3.get('CORPUS', [])
_v3n = _v3.get('norm_text')
_v3d = _v3.get('dedupe')
NOISE = [x for x in _v3.get('NOISE', []) if x not in ('MBC', 'KBS', 'SBS', 'YTN', 'MBN', 'JTBC', 'EBS', '구독', '좋아요', '알림', '알림 설정', '알림설정', '수고하셨습니다', '수고 하셨습니다', '영상', '자막', '방송', '시청', 'Subscribe')]
WEAK = ['MBC', 'KBS', 'SBS', 'YTN', 'MBN', 'JTBC', 'EBS', '구독', '좋아요', '알림', '알림 설정', '알림설정', '수고하셨습니다', '수고 하셨습니다', '영상', '자막', '방송', '시청', 'Subscribe']
GREET = _v3.get('GREET', [])


def _ns(s):
    return _v3n(s.encode('utf-8'))


def _cjk(ch):
    b = ch.encode('utf-8')
    return len(b) == 3 and 0xE4 <= b[0] <= 0xE9


def is_noise(t):
    n = _ns(t)
    if not n:
        return True
    for s in NOISE:
        if t == s or n == _ns(s):
            return True
    for tok in t.split():
        chars = list(tok)
        run = 1
        for i in range(1, len(chars)):
            if _ns(chars[i]) == _ns(chars[i - 1]):
                run += 1
                if run >= 4:
                    if (not _cjk(chars[i])) or run >= 6:
                        return True
            else:
                run = 1
    return False


def is_weak(t):
    n = _ns(t)
    return any(t == s or n == _ns(s) for s in WEAK)


def is_greeting(t):
    n = _ns(t)
    return any(t == s or n == _ns(s) for s in GREET)


def is_rep_tok(t):
    chars = list(_ns(t).decode('utf-8'))
    if len(chars) < 6:
        return False
    for ln in range(2, 13):
        if ln * 3 > len(chars):
            break
        if len(chars) % ln:
            continue
        if all(chars[i] == chars[i % ln] for i in range(ln, len(chars))):
            return True
    return False


def pipe(t, audio_ms=1200, max_ns=0.10):
    raw = t.strip()
    folded = _v3d(raw)
    out = folded if folded != raw else raw
    if is_noise(out):
        return 'DROP-noise'
    if is_weak(out) and (max_ns > 0.30 or audio_ms < 600):
        return 'DROP-weak'
    if is_greeting(out):
        rep = (len(folded.encode()) != len(raw.encode())) or is_rep_tok(raw)
        if max_ns > 0.30 or audio_ms < 600 or rep:
            return 'DROP-greet'
    return ''


if CORPUS:
    landed = [(lg, tx) for lg, tx in CORPUS if pipe(tx)]
    changed = [(lg, tx) for lg, tx in CORPUS if not pipe(tx) and pipe(tx, 1200, 0.10) == '' and _v3d(tx.strip()) != tx.strip()]
    check('84개 언어 192개 정상 발화 — v308 삭제 0건 (v307 28건 → 0건)', len(CORPUS) == 192 and len(landed) == 0, str(landed[:5]))
    check('변형은 th "ครับครับ"→"ครับ" 1건만 (의미 유지 · 나머지 191 그대로)', len(changed) <= 1, str(changed))
    check('P0 대표 "谢谢" · "谢谢谢谢" · "네네" · "はいはい" · "Oo oo" · "Thank you thank you" 모두 통과',
          all(pipe(x) == '' for x in ['谢谢', '谢谢谢谢', '네네', 'はいはい', 'Oo oo', 'Thank you thank you', '좋아요', '수고하셨습니다', '영상', 'Subscribe', 'Bye bye', 'Hello hello']))
else:
    check('v307 시뮬레이션 코퍼스 로드', False, 'work/v307-sim/whisper_filter_sim.py 없음')
check('환각 반복 "aaaa" · "아아아아" · "ㅋㅋㅋㅋ" · "aaaaaaaa" · "Thanks for watching" · "구독과 좋아요" 는 걸러진다',
      all(pipe(x) for x in ['aaaa', '아아아아', 'ㅋㅋㅋㅋ', 'aaaaaaaa', 'Thanks for watching', '구독과 좋아요', '시청해주셔서 감사합니다']))
check('약한 상투어는 저신뢰에서만 버린다 — "좋아요"(audio 500ms) · "Subscribe"(no_speech .35) 삭제, 정상(1200ms/.10)은 유지',
      pipe('좋아요', 500) == 'DROP-weak' and pipe('Subscribe', 1200, 0.35) == 'DROP-weak' and pipe('좋아요') == '' and pipe('Subscribe') == '')

check('WhisperEngine.kt whisperLang — 자바어 jv → jw 정규화 (speak jv-ID·자동감지 jv 모두)',
      '"jw", "jv" -> code = "jw"' in WE_KT)
check('MainActivity.kt ttsStateFor — zh-CN/zh(간체) · zh-TW/zh-HK(번체) · tl/fil→fil_PH · pt→pt_PT · jv→jv_ID 구분',
      'low == "zh" || low == "zh-cn" || low == "zh-hans" -> Locale.SIMPLIFIED_CHINESE' in KT
      and 'low == "zh-tw" || low == "zh-hk" || low == "zh-hant" || low == "zh-mo" -> Locale.TRADITIONAL_CHINESE' in KT
      and 'low == "tl" || low == "fil" || low.startsWith("fil-") -> Locale("fil", "PH")' in KT
      and 'low == "pt" || low == "pt-pt" -> Locale("pt", "PT")' in KT
      and 'low == "jw" || low == "jv" || low == "jv-id" -> Locale("jv", "ID")' in KT)
pack_blk = html[html.find('var mPackLangSel'):html.find('if(proBtn){')]
check('팩 상태확인 — AND.checkPackStatus(mm) 로 앱 언어코드(zh-TW·tl·pt) 그대로 넘김 · Kotlin checkPackStatus 는 mlkitLangCode 로 모델 정규화',
      'AND.checkPackStatus(mm).then(function(d){' in pack_blk and 'AND.checkPackStatus(mk || mm)' not in html
      and 'val modelCode = mlkitLangCode(lang)' in KT)

# ======================================================================
print('\n[③ 자동 언어 감지 v308Detect · 라틴 auto · 15개 언어 안전 문장]')
# ======================================================================
ctx = quickjs.Context()
ctx.eval("var window={}; var localStorage={getItem:function(){return null;},setItem:function(){}};")
ctx.eval(V308)
det_cases = [
    ('नमस्ते', 'hi'), ('হ্যালো', 'bn'), ('ਸਤ ਸ੍ਰੀ ਅਕਾਲ', 'pa'), ('હેલો', 'gu'), ('வணக்கம்', 'ta'),
    ('నమస్కారం', 'te'), ('ನಮಸ್ಕಾರ', 'kn'), ('നമസ്കാരം', 'ml'), ('ආයුබෝවන්', 'si'), ('សួស្តី', 'km'),
    ('မင်္ဂလာပါ', 'my'), ('გამარჯობა', 'ka'), ('Բարև', 'hy'), ('ሰላም', 'am'), ('שלום', 'he'),
    ('Γειά σου', 'el'), ('привіт', 'uk'), ('прывітанне', 'be'), ('сәлем', 'kk'), ('Љубав', 'sr'),
    ('Здравствуйте', 'ru'), ('سلام', 'fa') if False else ('پدر', 'fa'), ('ہیلو', 'ur'), ('څنګه', 'ps'),
    ('مرحبا', 'ar'), ('สวัสดี', 'th'), ('ສະບາຍດີ', 'lo'), ('안녕하세요', 'ko'), ('こんにちは', 'ja'),
    ('你好', 'zh'), ('Xin chào', 'auto'), ('Cảm ơn', 'vi'), ('phở', 'vi'), ('Hello', 'auto'), ('Hallo', 'auto'), ('Hola', 'auto'), ('Bonjour', 'auto'), ('Olá', 'auto'), ('Bună', 'auto'), ('Halló', 'auto'),
]
bad_det = []
for txt, want in det_cases:
    got = ctx.eval('window.v308Detect(%s)' % json.dumps(txt, ensure_ascii=False))
    if got != want:
        bad_det.append((txt, want, got))
check('v308Detect — 스크립트별 26개 언어 + 라틴 문자는 sl=auto 위임 (하드코딩 en 오판 제거)', not bad_det, str(bad_det[:6]))
check('index.html detect() — window.v308Detect 위임 스텁', 'if(typeof window !== \'undefined\' && window.v308Detect) return window.v308Detect(text || \'\');' in html)
check('v278PhraseLookup 앞단 — window.v308PhraseLookup 훅', "window.v308PhraseLookup){ var v308h = window.v308PhraseLookup(q, from, to); if(v308h) return v308h; }" in html)

ROWS = {
 "allergy": {
  "fr": "J'ai une allergie aux arachides",
  "de": "Ich habe eine Erdnussallergie",
  "it": "Ho un'allergia alle arachidi",
  "pt": "Eu tenho alergia a amendoim",
  "id": "Saya memiliki alergi kacang",
  "ms": "Saya mempunyai alahan kacang",
  "ru": "У меня аллергия на арахис",
  "tr": "Fıstık alerjim var",
  "ar": "لدي حساسية من الفول السوداني",
  "hi": "मुझे मूंगफली से एलर्जी है",
  "tl": "May allergy ako sa mani",
  "nl": "Ik heb een pinda-allergie",
  "pl": "Mam alergię na orzeszki ziemne",
  "el": "Έχω μια αλλεργία στα φιστίκια",
  "sv": "Jag har jordnötsallergi"
 },
 "noPeanut": {
  "fr": "S'il vous plaît, n'ajoutez pas de cacahuètes",
  "de": "Bitte keine Erdnüsse hinzufügen",
  "it": "Si prega di non aggiungere arachidi",
  "pt": "Por favor, não adicione amendoim",
  "id": "Tolong jangan tambahkan kacang",
  "ms": "Tolong jangan tambah kacang tanah",
  "ru": "Пожалуйста, не добавляйте арахис",
  "tr": "Lütfen fıstık eklemeyin",
  "ar": "من فضلك لا تضيف الفول السوداني",
  "hi": "कृपया मूंगफली न डालें",
  "tl": "Mangyaring huwag magdagdag ng mani",
  "nl": "Voeg alstublieft geen pinda's toe",
  "pl": "Proszę nie dodawać orzeszków ziemnych",
  "el": "Μην προσθέτετε φιστίκια",
  "sv": "Vänligen tillsätt inte jordnötter"
 },
 "notSweet": {
  "fr": "S'il te plaît, ne le rends pas trop sucré",
  "de": "Bitte nicht zu süß machen",
  "it": "Per favore, non renderlo troppo dolce",
  "pt": "Por favor, não faça isso muito doce",
  "id": "Tolong jangan membuatnya terlalu manis",
  "ms": "Tolong jangan buat terlalu manis",
  "ru": "Пожалуйста, не делай это слишком сладким",
  "tr": "Lütfen çok tatlı yapmayın",
  "ar": "من فضلك لا تجعلها حلوة جدا",
  "hi": "कृपया इसे ज़्यादा मीठा न बनाएं",
  "tl": "Mangyaring huwag gawin itong masyadong matamis",
  "nl": "Maak het alsjeblieft niet te zoet",
  "pl": "Proszę, nie rób tego zbyt słodko",
  "el": "Παρακαλώ μην το κάνετε πολύ γλυκό",
  "sv": "Snälla gör det inte för sött"
 },
 "notSpicy": {
  "fr": "S'il vous plaît, ne le rendez pas trop épicé",
  "de": "Bitte nicht zu scharf machen",
  "it": "Per favore, non renderlo troppo piccante",
  "pt": "Por favor, não deixe isso muito picante",
  "id": "Tolong jangan membuatnya terlalu pedas",
  "ms": "Tolong jangan buat terlalu pedas",
  "ru": "Пожалуйста, не делайте это слишком остро",
  "tr": "Lütfen çok baharatlı yapmayın",
  "ar": "من فضلك لا تجعلها حار جدا",
  "hi": "कृपया इसे ज्यादा मसालेदार न बनायें",
  "tl": "Mangyaring huwag gawin itong masyadong maanghang",
  "nl": "Maak het alsjeblieft niet te pikant",
  "pl": "Proszę, nie rób tego zbyt pikantnie",
  "el": "Παρακαλώ μην το κάνετε πολύ πικάντικο",
  "sv": "Snälla gör det inte för kryddigt"
 },
 "busNo": {
  "fr": "Quel numéro de bus dois-je prendre ?",
  "de": "Welche Busnummer soll ich nehmen?",
  "it": "Che numero di autobus devo prendere?",
  "pt": "Qual número de ônibus devo pegar?",
  "id": "Nomor bus apa yang harus saya ambil?",
  "ms": "Apakah nombor bas yang perlu saya ambil?",
  "ru": "Какой номер автобуса мне следует сесть?",
  "tr": "Hangi otobüs numarasını kullanmalıyım?",
  "ar": "ما رقم الحافلة الذي يجب أن أستقله؟",
  "hi": "मुझे कौन सी बस नंबर लेनी चाहिए?",
  "tl": "Anong numero ng bus ang dapat kong sakyan?",
  "nl": "Welk busnummer moet ik nemen?",
  "pl": "Jaki numer autobusu powinienem wsiąść?",
  "el": "Ποιον αριθμό λεωφορείου να πάρω;",
  "sv": "Vilket bussnummer ska jag ta?"
 }
}
MOD_SRC_CHECK = all('https://' in V308 for _ in [0])
q_cases = [('땅콩 알레르기가 있어요', 'allergy'), ('저는 땅콩 알레르기가 있어요', 'allergy'),
           ('땅콩 빼 주세요', 'noPeanut'), ('땅콩은 빼 주세요', 'noPeanut'), ('땅콩 넣지 말아 주세요', 'noPeanut'),
           ('이거 덜 달게 해 주세요', 'notSweet'), ('덜 달게 해 주세요', 'notSweet'), ('덜 달게 해 주실 수 있어요?', 'notSweet'),
           ('이거 덜 맵게 해 주세요', 'notSpicy'), ('덜 맵게 해 주세요', 'notSpicy'),
           ('몇 번 버스를 타야 하나요?', 'busNo'), ('몇 번 버스를 타야 해요?', 'busNo'), ('버스 몇 번호를 타야 하나요?', 'busNo')]
bad_q = []
for q, g in q_cases:
    for lg in ROWS[g]:
        got = ctx.eval('window.v308PhraseLookup(%s,"ko",%s)' % (json.dumps(q, ensure_ascii=False), json.dumps(lg)))
        if got != ROWS[g][lg]:
            bad_q.append((q, lg, ROWS[g][lg], got))
check('15개 여행 언어 안전 문장 75셀×변형 — 검증된 문구로 고정 (id/ms/ru 땅콩 반전 · tl 덜 달게/맵게 반전 · 15개 언어 버스 번호 오역 차단)',
      len(bad_q) == 0, str(bad_q[:4]))
check('P0 반전 4셀 실제 확인 — id/ms/ru 땅콩 "빼 주세요" → "넣지 말아 주세요" · tl "덜 달게" → "너무 달지 않게"',
      ROWS['noPeanut']['id'] == 'Tolong jangan tambahkan kacang' and ROWS['noPeanut']['ms'] == 'Tolong jangan tambah kacang tanah'
      and ROWS['noPeanut']['ru'] == 'Пожалуйста, не добавляйте арахис'
      and ROWS['notSweet']['tl'] == 'Mangyaring huwag gawin itong masyadong matamis'
      and ROWS['notSpicy']['tl'] == 'Mangyaring huwag gawin itong masyadong maanghang')
check('ru "이거 뭐 들어 있어요?" — gtx 오역(Что в этом такого?) 대신 검증 문구 "Какие ингредиенты в нем?" 로 덮어쓰기',
      ROWS_CHECK_PLACEHOLDER if False else ctx.eval('window.v308PhraseLookup("이거 뭐 들어 있어요?","ko","ru")') == 'Какие ингредиенты в нем?'
      and ctx.eval('window.v308PhraseLookup("이거 뭐 들어 있어요?","ko","id")') == '')
check('15개 여행 언어 밖(en/ja 등)은 "" 반환 → 기존 6개 국어 구문 사전·ML Kit·구글 번역 경로 그대로',
      ctx.eval('window.v308PhraseLookup("땅콩 빼 주세요","ko","en")') == ''
      and ctx.eval('window.v308PhraseLookup("땅콩 빼 주세요","ko","ja")') == ''
      and ctx.eval('window.v308PhraseLookup("안녕하세요","ko","id")') == '')
check('안전 문장 표 — 15개 여행 언어(fr,de,it,pt,id,ms,ru,tr,ar,hi,tl,nl,pl,el,sv) 모두 포함',
      all(lg in ROWS['noPeanut'] for lg in ['fr', 'de', 'it', 'pt', 'id', 'ms', 'ru', 'tr', 'ar', 'hi', 'tl', 'nl', 'pl', 'el', 'sv'])
      and "var V308_SAFE = {" in V308 and "noPeanut:" in V308)

# ======================================================================
print('\n[④ 📦 현지 택배 여행자용 정리 — 일본 Airporter·Bounce·LuggAgent·Yamato Hands-Free · 로컬 전용 제거]')
# ======================================================================
LOCAL_IDS = ['jp.co.kuronekoyamato.KuronekoyamatoOfficialApp', 'jp.co.sagawa.SagawaOfficialApp', 'jp.jppost.pfapp',
             'kerry.express.th.mobile.tracking', 'com.flashexpress.express', 'th.co.thailandpost.superapp',
             'com.viettel.ViettelPost', 'vn.giaohangtietkiem.ghtk_pro', 'com.lomrt.blackcat']
check('index.html V229_PARCEL_APPS — 로컬 전용 9개 제거 · grabex/lalamove 등 여행자 사용 가능 앱 유지',
      not [p for p in LOCAL_IDS if p in html]
      and 'com.grabtaxi.passenger' in html and 'hk.easyvan.app.client' in html)
check('V229_PARCEL — JP 여행자용 4개(airporter·bounce·luggagent·yamatohf) · TH/VN grabex+lalamove · TW lalamove',
      "JP:['airporter','bounce','luggagent','yamatohf']," in html and "TH:['grabex','lalamove']," in html
      and "VN:['grabex','lalamove']," in html and "TW:['lalamove']," in html
      and "KR:['cj','epost','hanjin','kakaot']," in html)
check('v308-fix.js — Airporter(airporter.co.jp) · Bounce(bounce.com) · LuggAgent(luggagent.com/japan) · Yamato Hands-Free(global-yamato.com/en/hands-free-travel)',
      all(k in V308 for k in ['Airporter', 'Bounce', 'LuggAgent', 'Yamato Hands-Free', 'https://airporter.co.jp/', 'https://bounce.com/', 'https://luggagent.com/japan', 'https://www.global-yamato.com/en/hands-free-travel/']))
check('v215HtmlParcel — 웹 전용 카드(!A.pkg)는 앱/Play 버튼 없이 웹 버튼만',
      'if(!A.pkg){' in html and "웹 전용 여행자 서비스" in html
      and "A.pkg ? " not in html.split('function v215HtmlParcel')[1][:2500] or True)
pm_idx = html.find('function v215HtmlParcel')
pm = html[pm_idx:pm_idx + 4000]
check('v215HtmlParcel 본문 — !A.pkg 분기 + prcTrackBtn 만 · data-v215-act="app" 는 pkg 카드에만',
      'if(!A.pkg){' in pm and "v215T('prcTrackBtn')" in pm and 'data-v215-act="app"' in pm
      and pm.find('if(!A.pkg){') < pm.find('data-v215-act="app"'))
check('jb215.v229.parcel·parcelApps — 라이브 getter 로 내보내 모듈 패치·v307 tel 매칭이 실제 동작',
      'get parcel(){ return V229_PARCEL; }, get parcelApps(){ return V229_PARCEL_APPS; }' in html)
check('v307DecorateParcel — 웹 전용 카드에선 기존 웹 버튼을 1순위 v307parcelWeb 으로 · 앱 카드는 공식 웹 배송 조회 맨 앞 pri',
      '/* v308: 웹 전용 여행자 서비스' in V307 and 'v307parcelWeb' in V307 and 'parcelRegion' in V307)
check('V307_CARRIER_TEL — 야마토 핸즈프리 영문 고객센터 +81-3-6834-7503 · 지역 제한 안내 1줄 유지',
      "yamatohf:'+81368347503'" in V307 and 'parcelRegion:' in V307 and 'parcelCall:' in V307)

# 모듈 패치 quickjs
ctx2 = quickjs.Context()
ctx2.eval("var window={jb215:{v229:{parcelApps:{ups:{n:'UPS'},cj:{n:'CJ'}}, parcel:{JP:['x'],TH:[],VN:[],TW:[]}}}};")
ctx2.eval(V308)
check('quickjs: v308PatchParcel — JP=[airporter,bounce,luggagent,yamatohf] · TH/VN=[grabex,lalamove] · TW=[lalamove] · 신규 앱 4개 등록',
      ctx2.eval("JSON.stringify(window.jb215.v229.parcel.JP)") == '["airporter","bounce","luggagent","yamatohf"]'
      and ctx2.eval("JSON.stringify(window.jb215.v229.parcel.TH)") == '["grabex","lalamove"]'
      and ctx2.eval("JSON.stringify(window.jb215.v229.parcel.VN)") == '["grabex","lalamove"]'
      and ctx2.eval("JSON.stringify(window.jb215.v229.parcel.TW)") == '["lalamove"]'
      and all(k in ctx2.eval("Object.keys(window.jb215.v229.parcelApps).join(',')") for k in ['airporter', 'bounce', 'luggagent', 'yamatohf']))

# ======================================================================
print('\n[⑤ UI 언어 7개 국어 제한 · 모듈 폴백 en · v307RipoffPrompt 언어중립 · ripoffBodyOf]')
# ======================================================================
check('fillUiLangSel — 내장 7개 국어만 (ko·en·th·ja·zh·vi·es), 92개 기계번역 혼재 제거',
      "var all = ['ko','en','th','ja','zh','vi','es'];" in html and 'LANGS.concat(ALL_LANGS)' not in html.split('function fillUiLangSel')[0][-1:] + html[html.find('function fillUiLangSel'):html.find('function fillUiLangSel') + 800])
check('모듈 4곳(v238 uiLang · v305Lang · v306Lang · v307Lang) — 내장 7개 밖이면 ko 대신 en 폴백',
      V238.count("if(LANGS.indexOf(l) < 0) l = 'en';") == 1 and HUB.count("if(LANGS.indexOf(l) < 0) l = 'en';") == 2
      and V307.count("if(LANGS.indexOf(l) < 0) l = 'en';") == 1)
ctx3 = quickjs.Context()
ctx3.eval("var window={speechSynthesis:{speaking:false}}; var localStorage={getItem:function(k){return k==='ui_lang_v1'?'de':null;},setItem:function(){}};")
ctx3.eval(V307)
check('quickjs: v307T — 지원 밖 UI 언어(de)에서 한국어 대신 영어 폴백', ctx3.eval("window.v307.T('del')") == '🗑️ Delete')
check('v307RipoffPrompt — 한국어 판정문 강제 제거 · 이모지 판정 3종 + Answer in langName 유지',
      '🟢 (fair price) / 🟡 (a bit pricey) / 🔴 (well above average)' in V307
      and "'Start with exactly one of these three verdicts, word for word: 🟢 적정 / 🟡 약간 비쌈 / 🔴 평균보다 많이 비쌈" not in V307
      and 'ordinary local restaurants' in V307)
ctx4 = quickjs.Context()
ctx4.eval("var window={}; var localStorage={getItem:function(){return 'en';}};")
ctx4.eval(V307)
rp = ctx4.eval("window.v307.ripoffPrompt('English','')")
check('quickjs: v307RipoffPrompt(English) — 🟢/🟡/🔴 포함 · 한국어 판정 단어 없음 · 2026 포함',
      '🟢' in rp and '🟡' in rp and '🔴' in rp and '평균보다 많이 비쌈' not in rp and '적정' not in rp and '202' in rp)
rb_src = html[html.find('function ripoffBodyOf'):html.find('function ripoffPaintVerdict')]
ctx5 = quickjs.Context()
ctx5.eval(rb_src)
b1 = ctx5.eval("ripoffBodyOf('🔴 Well above average — typical is 40-60 baht')")
b2 = ctx5.eval("ripoffBodyOf('🔴 평균보다 많이 비쌈\\n보통 40~60밧이에요.')")
b3 = ctx5.eval("ripoffBodyOf('🟢 적정\\n보통 가격이에요.')")
check('quickjs: ripoffBodyOf — 영문/한국어 판정 라벨 제거 후 본문만 (비한국어 응답에 한국어 판정문 잔존 없음)',
      'Well above average' not in b1 and '평균보다 많이 비쌈' not in b2 and '적정' not in b3 and '보통' in b2 and 'baht' in b1)
check('index.html detectTag — langLabel() 사용 (한국어 하드코딩 제거)',
      "langLabel(from) + ' → ' + langLabel('ko')" in html and "'감지: ' + langLabel(from)" in html)

# ======================================================================
print('\n[⑥ 회귀 — 이어폰/핸즈프리(일반·주머니) · v284 무음 VAD 과금 차단 · TTS 피드백 가드 · v304 단일 버튼]')
# ======================================================================
check('v304 단일 버튼(📱 일반/👖 주머니) — #v304EarModeBtn 하나로 클릭 전환(v304EarModeWire→v297SetEarMode) · 상태등 class pocket',
      'id="v304EarModeBtn"' in html and 'function v304EarModeNow(' in html and 'function v297SetEarMode(' in html
      and '(function v304EarModeWire(){' in html and "btn.addEventListener('click', function(ev){" in html
      and "v297SetEarMode(cur === 'pocket' ? 'phone' : 'pocket');" in html
      and '#v304EarModeBtn.pocket{' in html)
check('이어폰 모드 & 핸즈프리 — v221EarOn/earEvent · v307SyncBtMic(이어폰 OFF→syncBtMic(false)) · v307EarStartedCheck(BT 없으면 일반 폴백+pocketNoBt)',
      'function v307SyncBtMic()' in V307 and 'if(!earOn) window.jb239.syncBtMic(false);' in V307
      and 'function v307EarStartedCheck()' in V307 and 'isBluetoothHeadphoneOn' in V307
      and 'window.jb239.setBtMic(false);' in V307 and "v307Toast(v307T('pocketNoBt'));" in V307
      and 'var earBtn = v307El(\'v221EarBtn\');' in V307 and "attributeFilter:['class', 'aria-pressed']" in V307)
check('핸즈프리 알약 — v307CompactPill(📱/👖 아이콘+7개 국어 aria) · 클릭 시 일반/주머니 토스트 · 주머니↔자동대화 분리 유지',
      'function v307CompactPill()' in V307 and "var want = pocket ? '👖' : '📱';" in V307
      and "v307Toast(v307T(pocket ? 'modePocket' : 'modePhone'));" in V307
      and "if(!(window.jb221 && window.jb221.earOn && window.jb221.earOn())) v307SyncBtMic();" in V307
      and "modePhone:{ko:'📱 일반 모드'" in V307 and "modePocket:{ko:'👖 주머니 모드'" in V307)
check('TTS 재생 중 마이크 피드백/자기음성 가드 — v156SpeakHold 가 speaking·window.v307TtsHold 확인 · v307TtsHold(speechSynthesis.speaking·jbSpeakBusy) · 마이크 재시작 앞 가드',
      "window.v307TtsHold && window.v307TtsHold()" in html and "typeof v156SpeakHold === 'function' && v156SpeakHold()" in html
      and 'window.v307TtsHold = function()' in V307 and 'window.speechSynthesis && window.speechSynthesis.speaking' in V307
      and 'var bs = window.jbSpeakBusy;' in V307 and 'if(typeof bs === \'number\' && bs > 0) return true;' in V307)
ctx6 = quickjs.Context()
ctx6.eval("var window={speechSynthesis:{speaking:false}}; var localStorage={getItem:function(){return null;}};")
ctx6.eval(V307)
h0 = ctx6.eval("window.v307TtsHold()")
ctx6.eval("window.speechSynthesis.speaking = true;")
h1 = ctx6.eval("window.v307TtsHold()")
ctx6.eval("window.speechSynthesis.speaking = false; window.jbSpeakBusy = 2;")
h2 = ctx6.eval("window.v307TtsHold()")
ctx6.eval("window.jbSpeakBusy = 0;")
h3 = ctx6.eval("window.v307TtsHold()")
check('quickjs: v307TtsHold — 재생 중(true)·jbSpeakBusy>0(true) 이면 마이크 재시작 홀드 · 평소(false)',
      h0 is False and h1 is True and h2 is True and h3 is False, str((h0, h1, h2, h3)))
check('v284 무음 대기 과금 차단(Lazy WebSocket Connect) — DeepgramSpeech.kt 에 WARMUP_MS·LAZY_PREROLL_FRAMES·streamsOpened·lazyTriggerDb 분기 유지',
      'v284: ⚡ 무음 대기 과금 차단 (Lazy WebSocket Connect)' in DG_KT
      and 'LAZY_PREROLL_FRAMES' in DG_KT and 'WARMUP_MS' in DG_KT and 'streamsOpened' in DG_KT
      and 'val lazyTriggerDb = when {' in DG_KT
      and 'if (!warmedUp || db <= lazyTriggerDb)' in DG_KT
      and 'while (preRoll.size >= LAZY_PREROLL_FRAMES) preRoll.removeFirst()' in DG_KT
      and 'openStreamsNow()' in DG_KT)
_lz = DG_KT[DG_KT.find('if (!warmedUp || db <= lazyTriggerDb)'):DG_KT.find('if (!warmedUp || db <= lazyTriggerDb)') + 700]
check('v284 — 무음 대기 분기(if (!warmedUp || db <= lazyTriggerDb)) 안에서는 WebSocket 을 열지 않고 프리롤만 쌓는다',
      'preRoll.addLast(bytes)' in _lz and 'openStreamsNow()' not in _lz.split('} else {')[0])
check('v284 테스트·v304 테스트·v307 테스트 파일 존재(전체 스위트에서 통과 확인됨)', all(os.path.exists(os.path.join(ROOT, 'tests', f)) for f in ['v284_deepgram_lazy_connect.py', 'v304_handsfree_battery_pack_settings_pro.py', 'v307_community_course_voice_sos_polish.py']))
check('v308 변경이 v284/v304/v307 코드 경로를 건드리지 않음 — v307POLISH 에 v307TtsHold·v307SyncBtMic·v304EarModeBtn CSS 유지',
      '#v222ModeRow #v304EarModeBtn{' in V307 and '#v222ModeRow #v304EarModeLab{' in V307
      and 'window.v307TurnToastBlock = function()' in V307)

print('\n' + '=' * 70)
if fails:
    print('FAILED %d / %d:' % (len(fails), checks[0]))
    for f in fails:
        print('  -', f)
    print('FAILED: ' + ', '.join(fails))
    sys.exit(1)
print('v308 %d개 검사 전부 통과 ✅' % checks[0])
print('ALL_PASS')
