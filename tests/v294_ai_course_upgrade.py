# -*- coding: utf-8 -*-
"""v294 검사 — June bee v294 (1.0.115) 🎡 AI 여행 코스 대업그레이드 + ⚡ 전환 dom 최적화

  ① 하루 7~8곳 + 점심·저녁 식후 ☕ 카페/디저트 슬롯(lunchcafe/dinnercafe) + ✏️ 스타일 직접 입력
  ② 🖍️ 오늘 동선 두 줄(tspan) 라벨
  ③ 무료 Wikimedia 스팟 사진 + 전체 화면 뷰어
  ④ 날씨 자동 실내/야외 배치 (프롬프트 규칙 · indoor 파싱 · 배지 · 원탭 실내로 바꾸기)
  ⑤ 코스 2안 비교 선택 (alt 요약 · 스케치 나란히 · 2안은 두 번째 호출로 펼침)
  ⑥ 제휴/예약 링크 (Klook·KKday·MyRealTrip·아고다 · 제휴 ID 훅 · 확정 문구)
  ⑦ 제휴 반영 재코스 (🎟️ 이거 넣을래 → 시간대 고정 + 거리순 재배치 · LLM 없음)
  ⚡ v256BookPaint 등 숨은 오버레이 페인트 스킵 · dom 세부 sub-mark · 책자 스크롤 잠금/복원
  · 버전 294 / 1.0.115 · v294 공지 7개 국어 · 7개 국어 i18n · assets SHA-256

  python3 tests/v294_ai_course_upgrade.py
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
LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uac00-\ud7af]')
MODULES = ['v160-i18n.js', 'jb215-i18n.js', 'notices.js', 'jb215-data.js', 'help.js', 'tips.js',
           'v234-drawer.js', 'v281-hub.js', 'v238-v279.js']
fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-104s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-104s %s' % (name, detail))


def cut(a, b, src=None):
    src = html if src is None else src
    i = src.find(a)
    if i < 0:
        return ''
    j = src.find(b, i + len(a))
    return src[i:j] if j >= 0 else src[i:]


def func_src(src, name):
    i = src.find('\n  function ' + name + '(')
    indent = 2
    if i < 0:
        i = src.find('\n    function ' + name + '(')
        indent = 4
    if i < 0:
        return ''
    j = src.find('\n' + ' ' * indent + 'function ', i + 5)
    k = src.find('\n' + ' ' * indent + '(function ', i + 5)
    ends = [x for x in [j, k, len(src)] if x > 0]
    return src[i:min(ends)]


def mod(name):
    fp = os.path.join(ROOT, 'modules', name)
    return open(fp, encoding='utf-8').read() if os.path.exists(fp) else ''


def sha(fp):
    return hashlib.sha256(open(fp, 'rb').read()).hexdigest()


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
            return False, 'ko=' + mm.group(1)[:30]
    return True, ''


# ======================================================================
print('[① 버전 294 / 1.0.115 · v294 공지 7개 국어 · esprima · assets SHA-256]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 315 · versionName 1.0.115', vc and int(vc.group(1)) == 315 and vn and vn.group(1) == '1.0.115')
check('1.0.115 정확히 9군데 · 폴백/상수 294', html.count('1.0.115') == 9 and "ver = '1.0.' + '115'" in html
      and "var V265_VERSION = '1.0.' + '115', V265_VERSION_CODE = 315;" in html, str(html.count('1.0.115')))
cards = re.findall(r'✨ June bee v294 [^<]*</b><span class="ntx">([^<]*)</span>', html)
ko_need = ['7~8', '카페', '스타일 직접 입력', '두 줄', 'Wikimedia', '실내', '2안', '제휴', '이거 넣을래', 'dom']
check('v294 공지 7개 국어 · 비한국어 한글 0 · 한국어 핵심어 + 속도 개선 내용',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)]
      and all(k in cards[0] for k in ko_need), str(len(cards)))
check('v296 카드가 각 언어 noticeBody 맨 위 (그 아래 v295·v293 유지)',
      all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v315 " % lg) in html for lg in LANGS[1:])
      and "noticeBody:{ko:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v315 업데이트" in html
      and html.find('✨ June bee v297 ') < html.find('✨ June bee v296 ') < html.find('✨ June bee v295 ') < html.find('✨ June bee v293 '))
ok_js, err_js = True, ''
for b in re.findall(r'<script[^>]*>(.*?)</script>', html, re.S):
    if not b.strip():
        continue
    try:
        esprima.parseScript(b)
    except Exception as exc:
        ok_js, err_js = False, str(exc)[:140]
        break
mods_ok = True
for mf in MODULES:
    try:
        esprima.parseScript(mod(mf))
    except Exception as exc:
        mods_ok = False
        err_js = mf + ': ' + str(exc)[:100]
check('esprima — index 인라인 스크립트 + modules/*.js 9개', ok_js and mods_ok, err_js)
same = sha(os.path.join(ROOT, 'index.html')) == sha(os.path.join(ASSETS, 'index.html'))
for mf in MODULES:
    same = same and os.path.exists(os.path.join(ASSETS, 'modules', mf)) and sha(os.path.join(ROOT, 'modules', mf)) == sha(os.path.join(ASSETS, 'modules', mf))
check('index.html · modules/*.js root == android assets SHA-256 일치', same, sha(os.path.join(ROOT, 'index.html'))[:12])

# ======================================================================
print('\n[⚡ 전환 dom 최적화 — 숨은 오버레이 페인트 스킵 · dom sub-mark · 책자 스크롤 잠금]')
# ======================================================================
bp = func_src(raw_html, 'v256BookPaint')
check('숨은 책자 스킵 — v256BookPaint: ov.hidden 이면 즉시 return false (innerHTML 전)',
      "if(ov.hidden) return false;" in bp and bp.find("if(ov.hidden) return false;") < bp.find('pg.innerHTML'))
dp = func_src(raw_html, 'v261DetailPaint')
check('숨은 상세 스킵 — v261DetailPaint: ov.hidden 이면 return false · v261DetailOpen 은 표시 후 페인트',
      "if(ov && ov.hidden) return false;" in dp
      and func_src(raw_html, 'v261DetailOpen').find("ov.hidden = false") < func_src(raw_html, 'v261DetailOpen').find('v261DetailPaint();'))
sp = func_src(raw_html, 'v261SavedPaint')
so = func_src(raw_html, 'v261SavedOpenOverlay')
check('숨은 저장 목록 스킵 — v261SavedPaint: ovS.hidden 이면 return false · 열기는 hidden=false 뒤 paint',
      "if(ovS && ovS.hidden) return false;" in sp and so.find('hidden = false') < so.find('v261SavedPaint();'))
al = func_src(raw_html, 'v276ApplyLang')
check('커뮤니티 숨김 가드 — v276ApplyLang: v276CommModal hidden 이면 무거운 목록/공유 페인트 건너뜀 (탭 라벨은 갱신)',
      'v294commVis' in al and 'if(v294commVis)' in al and 'v283CommTabLabel' in al)
dl = func_src(raw_html, 'v265ApplyLang')
check('여행 일기 숨김 가드 — v265ApplyLang: v265DiaryModal hidden 이면 v265DiaryRender/RenderSaved 건너뜀',
      "v294dm" in dl and "if(v294dm && !v294dm.hidden)" in dl)
oam = func_src(raw_html, 'openAiModal')
subs = ['hidden', 'reset', 'showmain', 'mapbtn', 'langui', 'first', 'manual', 'coach']
check('openAiModal dom sub-mark — hidden·reset·showmain·mapbtn·langui·first·manual·coach (stop 와 dom 사이)',
      all(("v293Perf.mark('%s')" % sname) in oam for sname in subs)
      and oam.find("v293Perf.mark('stop')") < oam.find("v293Perf.mark('hidden')") < oam.find("v293Perf.mark('coach')") < oam.find("v293Perf.mark('dom')"))
p293 = cut('  (function v293PerfInit(){', '  /* ==== /v293 ==== */', raw_html)
check('v293Perf sub 기록 — SUBK 약어 · rec.subs/subMax/subMaxKey · 배지 detail 「dom 7181·lang 7150」식 · 복사 로그에 sub 전체',
      "var SUBK = { hidden:'hid', reset:'rst', showmain:'main', mapbtn:'map', langui:'lang', first:'first', manual:'manual', coach:'coach' };" in p293
      and 'rec.subMax' in p293 and "domTx += '·'" in p293 and 'subPart(rec)' in p293 and 'rec.subs.push' in p293)
css294 = cut('  /* ==== v294 🎡', '  /* ==== /v294 ==== */', raw_html)
check('책자 스크롤 잠금 CSS — body.v256BookOpen #aiModal .procard overflow-y:hidden !important · overscroll-behavior:contain',
      'body.v256BookOpen #aiModal .procard{overflow-y:hidden !important' in raw_html
      and '#v256BookOverlay{overscroll-behavior:contain}' in raw_html
      and '#v256BookPage{overscroll-behavior:contain' in raw_html)
lockf = func_src(raw_html, 'v294BookLockScroll')
unlockf = func_src(raw_html, 'v294BookUnlockScroll')
check('책자 열기/닫기 훅 — scrollTop 저장 → overflowY hidden → 닫을 때 복원 (v256BookOpen/Close 에서 호출)',
      'v294BookScrollTop = pc.scrollTop' in lockf and "pc.style.overflowY = 'hidden'" in lockf
      and "pc.style.overflowY = ''" in unlockf and 'pc.scrollTop = v294BookScrollTop' in unlockf
      and 'v294BookLockScroll();' in func_src(raw_html, 'v256BookOpen')
      and 'v294BookUnlockScroll();' in func_src(raw_html, 'v256BookClose'))

# ======================================================================
print('\n[① 일정 밀도 7~8곳 · 식후 카페 슬롯 · 스타일 직접 입력]')
# ======================================================================
rules = func_src(raw_html, 'v229CourseRulesText')
check('프롬프트 규칙 — 하루 7 to 8 stops · lunchcafe/dinnercafe ☕ 카페/디저트 · indoor true/false · 더운 나라 30°C 12~16 실내 · 추운 나라 5°C 11~15 야외 16시~ 실내 · alt 요약',
      '7 to 8 stops' in rules and 'lunchcafe' in rules and 'dinnercafe' in rules and 'cafe' in rules.lower()
      and 'indoor' in rules and '30°C' in rules and '12:00 to 16:00 = INDOOR' in rules
      and '5°C' in rules and '11:00 to 15:00 = OUTDOOR' in rules and 'from 16:00 to night = INDOOR' in rules
      and '"alt"' in rules and '5 to 6 stops' in rules)
pr = func_src(raw_html, 'v229CoursePrompt')
check('v229CoursePrompt — 새 스키마(lunchcafe/dinnercafe/indoor/alt) + 기존 필수 문구 유지 (morning·lunch·afternoon·dinner·night·options·2 to 3·12:00~13:30·18:00~19:30)',
      all(k in pr for k in ['"lunchcafe"', '"dinnercafe"', '"indoor":true', '"alt":{', '"morning"', '"lunch"', '"afternoon"', '"dinner"', '"night"',
                            'options', '2 to 3', '12:00~13:30', '18:00~19:30', 'Keep the JSON compact: desc max 14 words, tip max 10 words. Return ONLY the JSON object',
                            'Revision request', 'Previous itinerary JSON']))
rp = func_src(raw_html, 'v229CourseRedoPrompt')
check('v229CourseRedoPrompt — 7~8곳·lunchcafe/dinnercafe·indoor 스키마 + 8192 유지',
      '"lunchcafe"' in rp and '"dinnercafe"' in rp and '"indoor"' in rp and 'callAiProvider(prompt, null, { maxTokens: 8192 })' in func_src(raw_html, 'v229CourseRedoDay'))
ap = func_src(raw_html, 'v294AltPrompt')
check('v294AltPrompt — 2안 요약 힌트를 두 번째 호출로 펼침 · 7~8곳 상세 · plan-2 theme 유지',
      'Plan 2 summary (hint' in ap and 'indoor friendly, relaxed' in ap and '7 to 8 stops' in ap and 'lunchcafe' in ap)
check('v294 slots — V229_SLOTS 확장(시간 순: lunch→lunchcafe→afternoon→dinner→dinnercafe→night) · V276_SLOTS 기존 5개 앞 그대로 + 뒤 추가',
      "var V229_SLOTS = ['morning', 'lunch', 'lunchcafe', 'afternoon', 'dinner', 'dinnercafe', 'night'];" in raw_html
      and "var V276_SLOTS = ['morning', 'lunch', 'afternoon', 'dinner', 'night', 'lunchcafe', 'dinnercafe'];" in raw_html)
sk = func_src(raw_html, 'v229SlotKey')
check('v229SlotKey — lunchcafe/dinnercafe · cafe/카페/디저트/coffee → 슬롯 · 기존 5슬롯 그대로', 'return \'dinnercafe\'' in sk and 'return \'lunchcafe\'' in sk and 'return \'lunch\'' in sk and 'return \'night\'' in sk)
hc = func_src(raw_html, 'v215HtmlCourse')
check('✏️ 스타일 직접 입력 칸 — #v294StyleCustom · input 이벤트 v229CourseStyleCustom · v229CourseGo 요청에 Style: 추가 · Compose 반영',
      'id="v294StyleCustom"' in hc and "v294StyleCustom" in raw_html and "t.id === 'v294StyleCustom'" in raw_html
      and 'Style: ' in func_src(raw_html, 'v229CourseGo') and 'Style: ' in func_src(raw_html, 'v229CourseCompose'))
i18n_k = ['c229SlotLunchcafe', 'c229SlotDinnercafe', 'v294StyleCustomH', 'v294StyleCustomPh']
bad = [k for k in i18n_k if not i18n_has(k)[0]]
check('i18n v294 ① 키 7개 국어 (카페 슬롯 · 스타일 직접 입력)', not bad, str(bad))

# ======================================================================
print('\n[② 오늘 동선 두 줄 라벨]')
# ======================================================================
sketch = func_src(raw_html, 'v261SketchSvg')
splitf = func_src(raw_html, 'v294SplitLabel')
check('v261SketchSvg — 라벨 <tspan> 두 줄 · slice(0,10)+… 잘림 제거 · 7~8곳 3줄 배치 · 겹침 방지 maxChars',
      '<tspan x="' in sketch and 'dy="10"' in sketch and 'v294SplitLabel(' in sketch and "lab.slice(0, 10) + '…'" not in sketch
      and 'var rows = (n <= 4) ? 1 : (n <= 8 ? 2 : 3);' in sketch and 'feTurbulence' in sketch and 'feDisplacementMap' in sketch)
check('v294SplitLabel — 단어 경계 두 줄 · 두 줄 초과 … · 한 단어 길면 글자 분할', 'words.length > 1' in splitf and 'l1' in splitf and 'l2' in splitf)

# ======================================================================
print('\n[③ Wikimedia 무료 스팟 사진 + 전체 화면 뷰어]')
# ======================================================================
wiki = func_src(raw_html, 'v294WikiApiUrl')
wf = func_src(raw_html, 'v294WikiFetch')
check('v294WikiApiUrl — en.wikipedia.org/w/api.php · generator=search · prop=pageimages · piprop=thumbnail · pithumbsize=480 · origin=* (키 불필요)',
      all(k in wiki for k in ['en.wikipedia.org/w/api.php', 'action=query', 'generator=search', 'prop=pageimages', 'piprop=thumbnail', 'pithumbsize=480', 'format=json', 'origin=*']))
check('v294WikiFetch — localStorage 캐시(jb294_wiki_photo_v1) · 5000ms 타임아웃 · AbortController · 실패/없음 시 기존 아이콘 유지(빈 문자열)',
      "var V294_PHOTO_KEY = 'jb294_wiki_photo_v1';" in raw_html and '5000' in wf and 'AbortController' in wf
      and 'v294PhotoCacheGet' in wf and 'v294PhotoCacheSet' in wf and "finish('')" in wf)
check('책자 썸네일 — 사진 없으면 data-v294-ph 지연 로드 → v294PhotoHydrate → img · 실패 시 아이콘 유지',
      'data-v294-ph="' in func_src(raw_html, 'v256BookPageHtml') and 'v294PhotoHydrate(pg)' in func_src(raw_html, 'v256BookPaint')
      and 'v261thumb hasImg' in func_src(raw_html, 'v294PhotoHydrate'))
det = func_src(raw_html, 'v261DetailHtml')
check('장소 상세 — 사진 없으면 data-v294-hero Wikimedia 로드 · 명시적 사진은 data-v261-photo-view 탭 라이트박스',
      'data-v294-hero="' in det and 'data-v261-photo-view="' in det and 'v294DetailPhotos(bd)' in func_src(raw_html, 'v261DetailPaint'))
check('#v294Lightbox 마크업 + 탭 닫기(v294LightOpen/Close) · #v294AltOverlay · #v294AffSheet 마크업',
      all(x in raw_html for x in ['id="v294Lightbox"', 'id="v294LightImg"', 'id="v294LightCap"', 'id="v294AltOverlay"', 'id="v294AffSheet"'])
      and 'v294LightOpen' in raw_html and "on('v294Lightbox', 'click', v294LightClose)" in raw_html)

# ======================================================================
print('\n[④ 날씨 자동 실내/야외 배치]')
# ======================================================================
pj = func_src(raw_html, 'v229ParseCourseFromJson')
check('파서 — indoor:v229IndoorVal(o) + options indoor · v229IndoorVal(true/false/1/0/env/실내/야외)',
      'indoor:v229IndoorVal(o)' in pj and 'indoor:v229IndoorVal(q)' in pj and 'function v229IndoorVal(' in raw_html
      and 'return true;' in func_src(raw_html, 'v229IndoorVal') and 'return false;' in func_src(raw_html, 'v229IndoorVal'))
check('배지 + 원탭 실내로 바꾸기 — v294IndoorBadgeHtml(❄️ 실내 / ☀️ 야외) · v294SwapBtnHtml(data-v215-act/v256-act/v261-act) · v294IndoorSwap → v229CourseGo(true) 재사용',
      'v294Indoor' in raw_html and 'v294Outdoor' in raw_html and 'v294IndoorSwap' in raw_html
      and 'v229CourseGo(true)' in func_src(raw_html, 'v294IndoorSwap') and 'v294AfterGo' in func_src(raw_html, 'v229CourseGo'))
check('결과 카드·책자·상세에 v294 extra/badge/foot 연결',
      'v294ResultExtraHtml(s, di + ' in raw_html and 'v294IndoorBadgeHtml(s)' in func_src(raw_html, 'v256BookPageHtml')
      and 'v294BookStopExtraHtml(s, key)' in func_src(raw_html, 'v256BookPageHtml') and 'v294SwapBtnHtml(s, dKey' in det)
bad = [k for k in ['v294Indoor', 'v294Outdoor', 'v294IndoorSwap', 'v294IndoorSwapWait', 'v294IndoorSwapFail', 'v294IndoorSwapped'] if not i18n_has(k)[0]]
check('i18n v294 ④ 키 7개 국어 (실내/야외 배지 · 실내로 바꾸기 · 안내)', not bad, str(bad))

# ======================================================================
print('\n[⑤ 코스 2안 비교 선택]')
# ======================================================================
check('파서 alt — v229ParseAltFromJson: top-level alt(또는 planB) days/stops 요약(name·slot·time·indoor) · 5~12개 · V229_SLOTS 정렬',
      'function v229ParseAltFromJson(' in raw_html and 'j.alt || j.planB' in func_src(raw_html, 'v229ParseAltFromJson')
      and "so.push({ slot:sk, time:" in func_src(raw_html, 'v229ParseAltFromJson') and 'alt:v229ParseAltFromJson(j)' in pj)
go = func_src(raw_html, 'v229CourseGo')
check('첫 호출 후 alt 있으면 비교 화면(v294AltOpen) · 없으면 바로 책자(v256BookOpen(0)) · revise 는 책자',
      'v294AltHas(parsed.alt)' in go and 'v294AltOpen()' in go and 'v256BookOpen(0)' in go and '!revise' in go)
alt_code = cut('  /* ---- ⑤ 🎡 코스 2안 비교 선택 ---- */', '  /* ---- ③ 무료 Wikimedia', raw_html)
check('비교 화면 — 두 안 v261SketchSvg 나란히(.v294altRow 스와이프) · 탭 선택(data-v294-alt) · 2안은 v294AltPrompt 두 번째 호출(8192) · 1안은 즉시 책자',
      'v261SketchSvg' in alt_code and 'v294AltSketchFor(aDay' in alt_code and 'v294AltSketchFor(bDay' in alt_code
      and 'data-v294-alt="a"' in alt_code and 'data-v294-alt="b"' in alt_code and 'v294AltPrompt(cur, langName)' in alt_code
      and 'callAiProvider(prompt, null, { maxTokens: 8192 })' in alt_code and 'v218GeminiGround(prompt, ownKey, 8192)' in alt_code)
bad = [k for k in ['v294AltTitle', 'v294AltTap', 'v294AltA', 'v294AltB', 'v294AltPickA', 'v294AltPickB', 'v294AltBusy', 'v294AltFail', 'v294AltOpened'] if not i18n_has(k)[0]]
check('i18n v294 ⑤ 키 7개 국어 (2안 비교 · 1안/2안 · 선택 · 오류)', not bad, str(bad))

# ======================================================================
print('\n[⑥ 제휴/예약 링크]')
# ======================================================================
aff = cut('  /* ---- 제휴/예약 링크', '  /* ---- v294 책자 스크롤', raw_html)
check('v294AffLink — Klook·KKday·MyRealTrip·아고다 검색 URL · 제휴 ID 훅(window.JB_AFF / jb294_aff_v1 · aid/aff/cid) 한 줄 교체',
      all(k in aff for k in ['klook.com/ko/search/result/?query=', 'kkday.com/ko/product/search?keyword=', 'myrealtrip.com/offers?keyword=', 'agoda.com/ko-kr/search?textSearch='])
      and 'window.JB_AFF' in aff and "V294_AFF_KEY = 'jb294_aff_v1'" in aff and "id ? '&aid='" in aff and "id ? '&aff='" in aff and "id ? '&cid='" in aff)
check('확정 문구 — "제휴 이용 시 더 저렴하게 이용하실 수 있어요." + 작게 "제휴 링크 · 수수료 발생 가능" (ko i18n)',
      i18n_has('v294AffNotice', '제휴 이용 시 더 저렴하게 이용하실 수 있어요.')[0] and i18n_has('v294AffSmall', '제휴 링크 · 수수료 발생 가능')[0]
      and 'v294AffNoticeHtml' in raw_html and 'v294affNote' in raw_html and 'v294affSmall' in raw_html)
check('스팟 카드 하단 보조 버튼 — 🎟️ 티켓·투어 / 🍽️ 예약·식사권 / 💆 마사지 / 🏨 호텔 (v294AffKind · 버튼 HTML · v215OpenUrl 사용)',
      all(i18n_has(k)[0] for k in ['v294AffTicket', 'v294AffFood', 'v294AffMassage', 'v294AffHotel'])
      and "'massage'" in func_src(raw_html, 'v294AffKind') and "'hotel'" in func_src(raw_html, 'v294AffKind') and "'food'" in func_src(raw_html, 'v294AffKind')
      and 'data-v215-act="v294AffOpen"' in raw_html and 'data-v261-act="aff"' in raw_html and 'data-v256-act="aff"' in raw_html
      and 'v215OpenUrl(url)' in raw_html and 'v294AffOpen' in func_src(raw_html, 'v215OnToolClick'))
bad = [k for k in ['v294AffTicket', 'v294AffFood', 'v294AffMassage', 'v294AffHotel', 'v294AffNotice', 'v294AffSmall', 'v294AffPick', 'v294AffPickHint', 'v294AffPicked', 'v294AffPartnerKlook', 'v294AffPartnerKkday', 'v294AffPartnerMrt', 'v294AffPartnerAgoda'] if not i18n_has(k)[0]]
check('i18n v294 ⑥⑦ 키 7개 국어', not bad, str(bad))

# ======================================================================
print('\n[⑦ 제휴 반영 재코스 — 고르기 = 다시 짜기 (LLM 없음)]')
# ======================================================================
rs = func_src(raw_html, 'v294RecourseSort')
rpick = func_src(raw_html, 'v294RecoursePick')
check('v294RecourseSort — 핀 고정 스팟은 그 slot 그룹에 유지 · 나머지는 slot 순 → distKm 오름차순(옵션 첫 distKm 포함) · 동거리 원래 순서(결정적)',
      'slotOrd' in rs and 'distKm' in rs and 'slotOrd(out[k]) >= ps' in rs and 'return a.i - b.i;' in rs and 'if(pin)' in rs)
check('v294RecoursePick — 옵션 선택 시 그 옵션을 options[0]로 · affPick/pinned · 저장 · 책자/결과 다시 그리기 · 완료 토스트 · 별도 LLM 호출 없음',
      'pin.options.unshift(ch)' in rpick and 'pin.affPick = true; pin.pinned = true;' in rpick and 'v229CourseSave(cur)' in rpick
      and 'v256BookPaint()' in rpick and 'v294AffPicked' in rpick and 'callAiProvider' not in rpick)
sheet = cut('  /* ---- ⑥ 제휴 예약 시트 ---- */', '  /* ---- ⑤ 🎡 코스 2안 비교 선택 ---- */', raw_html)
check('예약 시트 — 「🎟️ 이거 넣을래」(data-v294-pick) 누르면 v294RecoursePick 한 흐름 · 버튼 링크는 v215OpenUrl · 카테고리 전환',
      'data-v294-pick="1"' in sheet and 'v294RecoursePick(st.di, st.si' in raw_html
      and 'data-v294-url=' in sheet and 'v294AffKindSwitch(kk)' in raw_html and "on('v294AffSheet', 'click'" in raw_html)

# ======================================================================
print('\n[quickjs — 슬롯·파서(alt/indoor)·분할·제휴 링크/ID 훅·재코스 정렬·사진 캐시/URL]')
# ======================================================================
QSRC = []
for nm in ['v229IndoorVal', 'v229SlotKey', 'v229ParseAltFromJson', 'v294StopIndoor', 'v294IndoorBadgeHtml', 'v294SwapBtnHtml',
           'v294AffCfg', 'v294AffLink', 'v294AffQuery', 'v294AffKind', 'v294AffLabelKey', 'v294AffBtnHtml', 'v294AffNoticeHtml',
           'v294RecourseSort', 'v294SplitLabel', 'v294WikiApiUrl', 'v294PhotoKey', 'v294PhotoStoreLoad', 'v294PhotoCacheGet', 'v294PhotoCacheSet', 'v294WikiFetch']:
    QSRC.append(func_src(raw_html, nm))
H = r'''
var __ls = {};
var localStorage = { getItem:function(k){ return __ls[k]===undefined?null:__ls[k]; }, setItem:function(k,v){ __ls[k]=String(v); }, removeItem:function(k){ delete __ls[k]; } };
var window = this;
var V229_SLOTS = ['morning','lunch','lunchcafe','afternoon','dinner','dinnercafe','night'];
var V294_PHOTO_KEY = 'jb294_wiki_photo_v1', V294_PHOTO_TTL = 30*24*3600*1000, v294PhotoMem = null;
var __T = {"v294Indoor":"❄️ 실내","v294Outdoor":"☀️ 야외","v294IndoorSwap":"❄️ 실내로 바꾸기","v294AffTicket":"🎟️ 티켓·투어 보기","v294AffFood":"🍽️ 예약·식사권 보기","v294AffMassage":"💆 마사지 예약","v294AffHotel":"🏨 호텔 보기","v294AffNotice":"제휴 이용 시 더 저렴하게 이용하실 수 있어요.","v294AffSmall":"제휴 링크 · 수수료 발생 가능"};
function v215T(k){ return __T[k] || k; }
function v215Esc(s){ return String(s==null?'':s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }
function v256Str(v){ return (v==null)?'':String(v); }
function v229NumOrNull(v){ if(v==null||v==='') return null; if(typeof v==='number') return isFinite(v)?v:null; var m=String(v).replace(/,/g,'').match(/-?\d+(?:\.\d+)?/); if(!m) return null; var n=parseFloat(m[0]); return isFinite(n)?n:null; }
function v229StopAnchorName(s){ if(!s) return ''; if(s.options && s.options.length) return String(s.options[0].name||'').trim(); return String(s.name||'').trim(); }
function v256StopName(s){ if(!s) return ''; if(s.options && s.options.length) return String(s.options[0].name||'').trim(); return String(s.name||'').trim(); }
var __cb = {};
function setTimeout(fn, ms){ __cb['t'+(++__tid)] = fn; return __tid; }
var __tid = 0, __cleared = {};
function clearTimeout(id){ __cleared[id] = 1; }
'''
qjs = r'''
var out = {};
out.slot = ['lunchcafe','dinnercafe','cafe','dessert','카페','coffee','afternoon','night','morning','lunch','dinner','abc'].map(function(x){ return v229SlotKey(x); }).join('|');
out.indoor = [v229IndoorVal({indoor:true}), v229IndoorVal({indoor:'0'}), v229IndoorVal({env:'outdoor'}), v229IndoorVal({}), v294StopIndoor({indoor:false}), v294StopIndoor({slot:'lunchcafe'}), v294StopIndoor({})].join('|');
var altJson = { title:'t', alt:{ title:'B', theme:'indoor & relaxed', days:[ {day:1, title:'day1', stops:[ {slot:'dinnercafe', time:'20:00', name:'Cafe B', indoor:true}, {slot:'morning', time:'09:00', name:'Temple A', indoor:false} ]} ] } };
var alt = v229ParseAltFromJson(altJson);
out.alt = alt ? (alt.theme + ':' + alt.days.length + ':' + alt.stops.map(function(s){ return s.slot+':'+s.name+':'+s.indoor; }).join(',')) : 'null';
out.altHas = (typeof v294AltHas === 'function') ? v294AltHas(alt) : null;
out.split = v294SplitLabel('Pattaya Floating Market', 11).join('|');
out.splitKo = v294SplitLabel('방콕 왕궁', 6).join('|');
out.wiki = v294WikiApiUrl('Wat Arun', 'Bangkok');
out.wikiNo = v294WikiApiUrl('', 'Bangkok');
out.wikiEnc = v294WikiApiUrl('왓 아룬', '방콕').indexOf('%EC%99%93') >= 0;
/* 제휴 링크 — ID 없음(일반 URL) → window.JB_AFF 주입 시 aid/aff/cid 붙음 */
out.aff0 = v294AffLink('klook', 'Wat Arun Bangkok') + '|' + v294AffLink('agoda', '호텔 방콕');
window.JB_AFF = { klook:'k123', kkday:'kk9', myrealtrip:'m7', agoda:'c55' };
out.aff1 = v294AffLink('klook', 'Wat Arun') + '|' + v294AffLink('kkday', 'Tour') + '|' + v294AffLink('myrealtrip', 'Dinner') + '|' + v294AffLink('agoda', 'Hotel');
out.affQ = v294AffQuery('Wat Arun', 'Bangkok') + '|' + v294AffQuery('Wat Arun Bangkok', 'Bangkok');
out.kind = [v294AffKind({slot:'lunch', options:[{name:'A'}]}), v294AffKind({slot:'afternoon', name:'Thai Massage Spa'}), v294AffKind({slot:'night', name:'Riverside Hotel'}), v294AffKind({slot:'morning', name:'Grand Palace'})].join('|');
/* 재코스: 핀 고정 + 나머지 slot→거리순 */
var stops = [
 { slot:'morning', name:'M2', distKm:5 }, { slot:'morning', name:'M1', distKm:1 },
 { slot:'afternoon', name:'A2', distKm:6 }, { slot:'afternoon', name:'A1', distKm:2 },
 { slot:'night', name:'N1', distKm:3 }
];
var sorted = v294RecourseSort(stops, 1);
out.sort = sorted.map(function(s){ return s.name; }).join('>');
var sorted2 = v294RecourseSort(stops, 4);
out.sortPinLast = sorted2.map(function(s){ return s.name; }).join('>');
/* 사진 캐시 — 없으면 undefined · 저장 후 즉시 반환 */
out.cacheMiss = (v294PhotoCacheGet(v294PhotoKey('Wat Arun','Bangkok')) === undefined);
v294PhotoCacheSet(v294PhotoKey('Wat Arun','Bangkok'), 'https://img.example/arun.jpg');
var hit = null; v294WikiFetch('Wat Arun', 'Bangkok', function(u, c){ hit = u + ':' + c; });
out.cacheHit = hit;
var miss = null; v294WikiFetch('Unknown Place', 'Nowhere', function(u, c){ miss = (u === '' ? 'empty' : u) + ':' + c; });
out.noFetch = miss;
out.badge = v294IndoorBadgeHtml({indoor:true}) + '|' + v294IndoorBadgeHtml({indoor:false}) + '|' + v294IndoorBadgeHtml({});
out.swapBtn = v294SwapBtnHtml({indoor:false}, '0:1', 'v256');
out.affBtn = v294AffBtnHtml({slot:'lunch', options:[{name:'A'}]}, '0:0', 'food', 'v261', '');
JSON.stringify(out);
'''
ctx = quickjs.Context()
ctx.eval(H)
try:
    ctx.eval('\n'.join(QSRC))
    ctx.eval(func_src(raw_html, 'v294AltHas'))
    q = json.loads(ctx.eval(qjs))
except Exception as exc:
    q = {}
    print('  quickjs error:', str(exc)[:400])

check('quickjs: v229SlotKey — lunchcafe/dinnercafe/cafe/dessert/카페/coffee → 새 슬롯 · 기존 5슬롯 유지 · abc ""',
      q.get('slot') == 'lunchcafe|dinnercafe|lunchcafe|lunchcafe|lunchcafe|lunchcafe|afternoon|night|morning|lunch|dinner|', str(q.get('slot')))
check('quickjs: indoor 해석 true/false/null · v294StopIndoor(cafe 슬롯 true · 미지정 null)',
      q.get('indoor') == 'true|false|false||false|true|', str(q.get('indoor')))
check('quickjs: alt 요약 파싱 — theme · days · stops(정렬 dinnercafe 뒤 morning) · indoor 유지',
      q.get('alt') == 'indoor & relaxed:1:morning:Temple A:false,dinnercafe:Cafe B:true' and q.get('altHas') is True, str(q.get('alt')))
check('quickjs: v294SplitLabel — "Pattaya Floating Market" 두 줄(11자) · 한글 이름 한 줄',
      q.get('split') == 'Pattaya|Floating M…' and q.get('splitKo') == '방콕 왕궁', str((q.get('split'), q.get('splitKo'))))
check('quickjs: Wikimedia URL — en.wikipedia api · query 인코딩 · 도시 포함 · 빈 이름 ""',
      (q.get('wiki') or '').startswith('https://en.wikipedia.org/w/api.php?action=query&generator=search&gsrsearch=Wat%20Arun%20Bangkok') and 'pithumbsize=480' in (q.get('wiki') or '') and 'origin=*' in (q.get('wiki') or '') and q.get('wikiNo') == '' and q.get('wikiEnc') is True, (q.get('wiki') or '')[:90])
check('quickjs: 제휴 링크 — ID 없으면 일반 검색 URL · window.JB_AFF 주입 시 aid/aff/cid 자동 붙음 · 이름+도시 쿼리 중복 방지',
      'aid=' not in (q.get('aff0') or '').split('|')[0] and 'klook.com/ko/search/result/?query=Wat%20Arun%20Bangkok' in (q.get('aff0') or '')
      and 'aid=k123' in (q.get('aff1') or '') and 'aff=kk9' in (q.get('aff1') or '') and 'aff=m7' in (q.get('aff1') or '') and 'cid=c55' in (q.get('aff1') or '')
      and q.get('affQ') == 'Wat Arun Bangkok|Wat Arun Bangkok', str(q.get('affQ')))
check('quickjs: v294AffKind — 식당 food · 마사지 massage · 호텔 hotel · 관광지 ticket',
      q.get('kind') == 'food|massage|hotel|ticket', str(q.get('kind')))
check('quickjs: v294RecourseSort — 열: morning 거리순(M1>M2) · afternoon 거리순(A1>A2) · night N1 / 핀 고정: night 그대로 마지막',
      q.get('sort') == 'M1>M2>A1>A2>N1' and q.get('sortPinLast') == 'M1>M2>A1>A2>N1', str((q.get('sort'), q.get('sortPinLast'))))
check('quickjs: 사진 캐시 — miss → hit 즉시 반환(캐시 · true) · fetch 없이 빈 결과 → 기존 아이콘 유지(empty)',
      q.get('cacheMiss') is True and q.get('cacheHit') == 'https://img.example/arun.jpg:true' and q.get('noFetch') == 'empty:false', str((q.get('cacheHit'), q.get('noFetch'))))
check('quickjs: 배지/버튼 HTML — 실내/야외 배지 · 야외만 실내로 바꾸기 버튼 · 제휴 버튼 라벨/속성',
      'v294badge in' in (q.get('badge') or '') and 'v294badge out' in (q.get('badge') or '')
      and 'data-v256-act="indoor"' in (q.get('swapBtn') or '') and 'data-v261-act="aff"' in (q.get('affBtn') or '')
      and '예약·식사권 보기' in (q.get('affBtn') or ''), str(q.get('swapBtn'))[:120])


# ======================================================================
print('\n[⚡ 공통 스크롤 잠금 jbBgLock — 모든 모달/오버레이에서 뒤 비서 화면 스크롤 잠금 · scrollTop 복원]')
# ======================================================================
check('CSS body.jbBgLock #aiModal .procard{overflow-y:hidden !important ...} · 책자(v256BookOpen) 규칙 유지',
      'body.jbBgLock #aiModal .procard{overflow-y:hidden !important' in raw_html
      and 'body.v256BookOpen #aiModal .procard{overflow-y:hidden !important' in raw_html)
needf = func_src(raw_html, 'v294BgLockNeeded')
applyf = func_src(raw_html, 'v294BgLockApply')
initf = func_src(raw_html, 'v294BgLockInit')
check('v300 v294BgLockNeeded — #aiModal 숨김과 무관하게 번역기 화면 모달(proModal 등)도 잠금 · 고정 id 목록(v215Tool·v276CommModal·v238PreTripModal·v256BookOverlay·v261DetailOverlay·v294* 등) · V178_LAYERS(aiModal·aiVoiceModal 제외) · .promodal/.p168modal · #v215Fan.on',
      "if(!ai || ai.hidden) return false;" not in needf and 'proModal' in needf and 'v215Tool' in needf and 'v276CommModal' in needf and 'v238PreTripModal' in needf
      and 'v256BookOverlay' in needf and 'v261DetailOverlay' in needf and 'V178_LAYERS' in needf and "id === 'aiModal' || id === 'aiVoiceModal'" in needf
      and "querySelectorAll('.promodal, .p168modal')" in needf and "classList.contains('on')" in needf)
check('v294BgLockApply — 잠글 때 .procard.scrollTop 저장 + body.jbBgLock · 풀 때 제거 + scrollTop 복원 · 최상위 aiModal 일 때는 잠금 없음',
      'v294BgLockTop = v294BgLockEl.scrollTop' in applyf and "classList.add('jbBgLock')" in applyf
      and "classList.remove('jbBgLock')" in applyf and 'pc.scrollTop = v294BgLockTop' in applyf)
check('v294BgLockInit — MutationObserver(document.body, attributes hidden/class, subtree) → rAF 마이크로 배치 · v294 블록 끝에서 초기화',
      'new MutationObserver' in initf and "attributeFilter:['hidden','class'], subtree:true" in initf
      and 'requestAnimationFrame' in func_src(raw_html, 'v294BgLockSchedule') and 'v294BgLockInit();' in raw_html)

Q2 = r"""
var __vis = { aiModal: true, v215Tool: false };
var __mods = [];
var V178_LAYERS = [ {id:'v215Tool'}, {id:'v276CommModal'}, {id:'aiModal'}, {id:'aiVoiceModal'} ];
var document = {
  getElementById:function(id){ if(id === 'aiModal') return { hidden: !__vis.aiModal }; if(id === 'v215Fan') return { classList:{ contains:function(){ return false; } } }; if(__vis[id] !== undefined) return { hidden: !__vis[id] }; return null; },
  querySelectorAll:function(sel){ return __mods; }
};
""" + needf + r"""
var r = {};
r.none = v294BgLockNeeded();
__vis.v215Tool = true; r.tool = v294BgLockNeeded(); __vis.v215Tool = false;
__vis.v256BookOverlay = true; r.book = v294BgLockNeeded(); __vis.v256BookOverlay = false;
__mods = [{ id:'v285FoodModal', hidden:false }]; r.promodal = v294BgLockNeeded(); __mods = [];
__vis.aiModal = false; __vis.v215Tool = true; r.aiHidden = v294BgLockNeeded();
JSON.stringify(r);
"""
try:
    q2 = json.loads(quickjs.Context().eval(Q2))
except Exception as exc:
    q2 = {}
    print('  quickjs(jbBgLock) error:', str(exc)[:300])
check('quickjs: v300 jbBgLock 판정 — 오버레이 없음(aiModal만) false · v215Tool true · v256BookOverlay true · .promodal(v285FoodModal) true · aiModal 숨김+번역기 모달도 true',
      q2.get('none') is False and q2.get('tool') is True and q2.get('book') is True and q2.get('promodal') is True and q2.get('aiHidden') is True, str(q2))

print('\n' + '=' * 70)
if fails:
    print('FAIL %d / %d checks:' % (len(fails), checks[0]))
    for f in fails:
        print('  -', f)
    sys.exit(1)
print('ALL PASS — %d checks' % checks[0])
