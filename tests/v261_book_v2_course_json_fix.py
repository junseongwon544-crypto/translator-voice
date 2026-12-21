# -*- coding: utf-8 -*-
"""v261 검사 — 📖 AI 여행 코스 책자 대개편 · 코스 입력 간소화 · JSON 잘림 수정 · 저장한 코스 · 손그림 동선 · 버퍼링 스피너

준 요청 (2026-12-20 06:58~07:18 KST)
 A) 🐛 AI 코스 JSON 잘림 수정 — 출력 한도 8192 · 짧고 간결한 JSON 지시 · 잘린 JSON 살려서 읽기 · 원문 덩어리 숨김
 B) 🤖 코스 입력 화면 정리 — 안내 문단 삭제 · 첫 화면은 입력 폼 + 코스 짜기만 · 성공하면 바로 책자로 · 📚 저장한 코스
 C) 📖 책자 대개편 — 다음 코스 배너 삭제 · 오른쪽 동그란 사진 썸네일(없으면 이모지) · 장소 누르면 전체 화면 상세(✏️는 수정)
    · 장소 사이 대표 교통 아이콘 하나 + 거리 → 누르면 도보·버스·지하철·택시 작은 선택 버튼과 시간 펼침
    · 💾 코스 저장 · 🗺️ 지도로 보기 · 🖍️ 손그림 동선 SVG · 7개 국어
 D) 🎯 내 직업·취향 맞춤 스팟 「AI가 찾고 있어요」 돌아가는 버퍼링 스피너 (steering)

  python3 tests/v261_book_v2_course_json_fix.py [index.html 경로]
"""
import json
import os
import re
import sys
import urllib.parse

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

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
NONKO = LANGS[1:]
HANGUL = re.compile(r'[\uac00-\ud7af]')
fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-94s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-94s %s' % (name, detail))


def cut(a, b, src=None, start=0):
    src = html if src is None else src
    i = src.find(a, start)
    if i < 0:
        return ''
    j = src.find(b, i + len(a))
    return src[i:j] if j >= 0 else src[i:]


def between(a, b, src=None):
    src = html if src is None else src
    i = src.find(a)
    if i < 0:
        return ''
    j = src.find(b, i + len(a))
    return src[i:j] if j >= 0 else src[i:]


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
print('\n[① 버전 · 1.0.110 9군데 · v261 공지 7개 국어 · esprima · assets]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 310', vc is not None and int(vc.group(1)) == 310, vc.group(1) if vc else '')
check('gradle versionName 1.0.110', vn is not None and vn.group(1) == '1.0.110', vn.group(1) if vn else '')
check('푸터 1.0.110', '<div class="footver">June bee Version 1.0.110</div>' in html)
check('여행비서 버전 표기 1.0.110', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.110<', html) is not None)
check('appVersion 7개 국어 = 1.0.110 · 1.0.110 정확히 9군데 (다른 하드코딩 없음)',
      re.search(r"appVersion:\{ko:'June bee Version 1\.0\.110'[^}]*es:'June bee Version 1\.0\.110'\}", html) is not None
      and html.count('1.0.110') == 9, str(html.count('1.0.110')))
check('v260ErrMailSubject 폴백 1.0.110', "'1.0.' + '110'" in html)
check('v261 공지 카드 7개 국어 · 비한국어 6장 한글 0건 · 각 언어 맨 위 (v260 카드보다 앞)',
      html.count('✨ June bee v261 ') == 7
      and all((("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v310 " % lg) in html) for lg in LANGS)
      and html.find('✨ June bee v263 ') < html.find('✨ June bee v261 ') < html.find('✨ June bee v260 '))
cards = re.findall(r'✨ June bee v261 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v261 공지 7장 추출 · 비한국어 6장 한글 0건', len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)], str(len(cards)))
check('v261 한국어 공지 — 책자 대개편 · 사진 동그라미 썸네일 · 전체 화면 · 교통 아이콘 · 손그림 동선 · 지도로 보기 · 코스 저장 · 저장한 코스 · 다시 짜기 · 입력 화면 · JSON · 버퍼링',
      len(cards) == 7 and all(k in cards[0] for k in ['책자 대개편', '동그라미 썸네일', '전체 화면', '교통 아이콘', '손그림', '지도로 보기', '코스 저장', '저장한 코스', '다시 짜기', '입력 화면', 'JSON', '버퍼링']),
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
print('\n[② A) 🐛 AI 코스 JSON 잘림 수정 — 8192 · 짧은 JSON 지시 · 잘린 JSON 살리기 · 원문 덩어리 제거]')
# ======================================================================
i_go = html.find('function v229CourseGo(')
i_redo = html.find('function v229CourseRedoDay(', i_go)
i_conf = html.find('function v229CourseConfirm(', i_redo)
go_src = html[i_go:i_redo] if i_go >= 0 and i_redo > i_go else ''
redo_src = html[i_redo:i_conf] if i_redo >= 0 and i_conf > i_redo else ''
check('v307 v229CourseGo — callAiProvider maxTokens 4096 · models [gemini-2.5-flash] · v300WithTimeout(ground,45000) · 55000ms',
      "callAiProvider(prompt, null, { maxTokens: 4096, models: ['gemini-2.5-flash'] }), 55000)" in go_src
      and 'v300WithTimeout(v218GeminiGround(prompt, ownKey, 8192), 45000)' in go_src, len(go_src))
check('v229CourseRedoDay — callAiProvider(prompt, null, { maxTokens: 8192 }) · v218GeminiGround(prompt, ownKey, 8192) · 4096 없음',
      'callAiProvider(prompt, null, { maxTokens: 8192 })' in redo_src
      and 'v218GeminiGround(prompt, ownKey, 8192)' in redo_src and '4096' not in redo_src, len(redo_src))
check('프롬프트 — JSON 간결 지시 (desc max 14 words · tip max 10 words · no extra text · no code fence)',
      html.count('Keep the JSON compact: desc max 14 words, tip max 10 words. Return ONLY the JSON object') == 2
      and html.count('"desc":"what to do (max 14 words)"') == 2
      and 'desc max 14 words, tip max 10 words) for a phone screen, and keep the whole JSON compact' in html)
check('callAiProvider 중계(워커) 경로 — opts.maxTokens 가 있으면 maxTokens 필드를 워커에 전달 (없으면 종전 그대로)',
      "var proxyPayload = {provider: 'gemini', prompt: prompt, imageBase64: img};" in html
      and "if(opts && opts.maxTokens) proxyPayload.maxTokens = maxTok;" in html
      and 'var proxyBody = JSON.stringify(proxyPayload);' in html)
i_salv = html.find('function v229SalvageJson(')
i_parse0 = html.find('function v229ParseCourseFromJson(')
i_parse1 = html.find('function v229ParseCourse(', i_parse0)
i_parse_end = html.find('function v229StopAnchorName(', i_parse1)
salv_src = html[i_salv:i_parse1] if i_salv >= 0 and i_parse1 > i_salv else ''
parse_src = html[i_parse0:i_parse_end] if i_parse0 >= 0 and i_parse_end > i_parse0 else ''
check('v229SalvageJson — 끊긴 문자열 따옴표 앞까지 자르기 · 열린 [ { 닫기 · 마지막 완성 } ] 경계까지 재시도',
      'closeBrackets' in salv_src and "c === '\\\\'" in salv_src and "lastIndexOf(':')" in salv_src
      and "ch === '}' || ch === ']'" in salv_src and 'return parsed;' in salv_src)
check('v229ParseCourse — 정상 추출 실패 시 v229SalvageJson 으로 한 번 더 · v229ParseCourseFromJson 공용 · move/transit 필드 유지',
      'v229SalvageJson(ans)' in parse_src and 'v229ParseCourseFromJson(sal)' in parse_src
      and "move:String(o.move || o.transit || o.travel || o.access || '').trim()" in parse_src)
i_hc = html.find('function v215HtmlCourse(')
i_hcp = html.find('function v229CoursePaint(', i_hc)
hc_src = html[i_hc:i_hcp] if i_hc >= 0 and i_hcp > i_hc else ''
check('v215HtmlCourse — c229Intro 안내 문단 없음 · c229RawNote 원문 덩어리 없음 · 결과/추가 요청/지우기 스택 없음',
      'c229Intro' not in hc_src and 'c229RawNote' not in hc_src and 'v229CourseRaw' not in hc_src
      and 'v229CourseResultHtml(cur)' not in hc_src and 'v229CourseRevise' not in hc_src and 'v229CourseClear' not in hc_src)
check('v215HtmlCourse — 입력칸(#v229CourseIn) · 🎤 음성(v229CourseVoice) · 🗺️ 코스 짜기(v229CourseGo)만 · 첫 화면',
      'id="v229CourseIn"' in hc_src and 'data-v215-act="v229CourseVoice"' in hc_src and 'data-v215-act="v229CourseGo"' in hc_src
      and 'v229CourseBusyCard' in hc_src and 'v229CourseErr' in hc_src)
check('v229CourseGo 성공 — 바로 책자(v256BookOpen(0)) · v229CourseRaw 는 비워 둔다',
      'v229CourseData = parsed; v229CourseSave(parsed);' in go_src
      and "try{ if(typeof v256BookOpen === 'function') v256BookOpen(0); }catch(eB){}" in go_src
      and "v229CourseErr = 'c229Fail'; v229CourseRaw = '';" in go_src)

# ======================================================================
print('\n[③ B) 🤖 코스 입력 화면 — 📚 저장한 코스 (전체 화면 목록 · 다시 짜기 → 코스 입력) · 💾 코스 저장]')
# ======================================================================
check('v215HtmlCourse — 맨 위 📚 저장한 코스 버튼(#v261SavedBtn · data-v215-act="v261SavedOpen") — 저장 코스 있을 때만',
      "if(v261SavedNow.length) h += '<button type=\"button\" class=\"v215btn v261savedTopBtn\" id=\"v261SavedBtn\" data-v215-act=\"v261SavedOpen\">'" in hc_src
      and 'v261SavedLoad()' in hc_src and "h += '<div class=\"v229base\" id=\"v229CourseBaseBadge\">" in hc_src)
check('클릭 위임 — v261SavedOpen → v261SavedOpenOverlay', "if(act === 'v261SavedOpen'){ v261SavedOpenOverlay(); return; }" in html)
saved_ov = cut('<div id="v261SavedOverlay" hidden>', '<!-- ==== v221', html)
check('#v261SavedOverlay 마크업 — #v261SavedCard · #v261SavedTitle · 🔄 다시 짜기(#v261SavedRedo) · #v261SavedClose · #v261SavedList',
      all(x in saved_ov for x in ['id="v261SavedOverlay"', 'id="v261SavedCard"', 'id="v261SavedTitle"', 'id="v261SavedRedo"', 'id="v261SavedClose"', 'id="v261SavedList"'])
      and '🔄 다시 짜기' in saved_ov)
i_v261 = html.find('/* ==== v261 📖 AI 여행 코스 책자 대개편')
i_v261e = html.find('/* ==== /v261 ==== */', i_v261)
v261_src = html[i_v261:i_v261e] if i_v261 >= 0 and i_v261e > i_v261 else ''
check('v261 저장 로직 — jb261_saved_courses_v1 · v261SavedLoad/Store · v261CourseSave · v261SavedOpenCourse · v261SavedRedo · v261SavedCardHtml(제목·도시·일수·날짜)',
      all(x in v261_src for x in ["var V261_SAVED_KEY = 'jb261_saved_courses_v1';", 'function v261SavedLoad(', 'function v261SavedStore(',
                                  'function v261CourseSave(', 'function v261SavedOpenCourse(', 'function v261SavedRedo(',
                                  'function v261SavedCardHtml(', 'function v261SavedDatesText('])
      and '📍 ' in v261_src and '🗓️ ' in v261_src and '📅 ' in v261_src)
check('v261SavedRedo — 상세·목록 닫고 책자 닫고 코스 입력 화면(v229CoursePaint)으로', 'function v261SavedRedo(){' in v261_src
      and 'v261DetailClose(); v261SavedClose();' in v261_src and 'v256BookClose' in v261_src and 'v229CoursePaint(true)' in v261_src)
check('v261CourseSave — 토스트 「코스 저장했어요」 · 같은 savedId 는 갱신 · v261SavedPaint', 'v261SavedToast' in v261_src and 'v261SavedPaint();' in v261_src
      and "if(v256Str(list[i] && list[i].savedId) === sid)" in v261_src)
check('#v261BookSave 버튼 — 책자 위 막대(#v256BookTitle 과 #v256BookClose 사이) · 💾 코스 저장 · 클릭 → v261CourseSave',
      re.search(r'<div id="v256BookTitle">[^<]*</div>\s*<button type="button" id="v265BookDiaryBtn"[^>]*>[^<]*</button>\s*<button type="button" id="v261BookSave">💾 코스 저장</button>\s*<button type="button" id="v256BookClose">', html) is not None
      and "on('v261BookSave', 'click', function(){ return v261CourseSave(); });" in v261_src)
check('v256BookPaint — 💾 코스 저장 버튼 글씨/aria 갱신 · 페이지 스크롤 유지', 'var sv = v215El(\'v261BookSave\');' in html
      and 'pg.scrollTop = psc' in html and 'pg0.scrollTop = 0' in html)
check('v215ApplyLang — 책자·상세·저장 목록도 화면 언어로 다시', 'if(typeof v256BookPaint === \'function\') v256BookPaint();' in html
      and 'if(typeof v261DetailPaint === \'function\') v261DetailPaint();' in html and 'if(typeof v261SavedPaint === \'function\') v261SavedPaint();' in html)

# ======================================================================
print('\n[④ C) 📖 책자 대개편 — 배너 삭제 · 사진 썸네일 · 상세 · 교통 펼침 · 저장 · 지도 · 손그림 동선]')
# ======================================================================
book_markup = cut('<div id="v256BookOverlay" hidden>', '<div id="v256EditSheet" hidden>', html)
check('① 「다음 코스」 배너 줄 삭제 — #v256BookNext 마크업 없음 · v256BookPaint 가 v256NextBannerHtml 을 채우지 않음',
      'id="v256BookNext"' not in book_markup and 'id="v256BookNext"' not in html
      and "v215El('v256BookNext')" not in html and 'v256NextBannerHtml(cur)' not in html[html.find('function v256BookPaint('):html.find('function v256BookOpen(', html.find('function v256BookPaint('))])
i_bp = html.find('function v256BookPageHtml(')
i_bpe = html.find('function v256BookPaint(', i_bp)
page_src = html[i_bp:i_bpe] if i_bp >= 0 and i_bpe > i_bp else ''
check('② 장소 카드 오른쪽 .v261right — ✏️ 버튼(data-v256-act="edit") + 동그란 썸네일(.v261thumb · 사진 있으면 v261thumbImg · 없으면 v261thumbIco 슬롯 이모지)',
      'class="v261right"' in page_src and 'class="v261editBtn"' in page_src and 'data-v256-act="edit" data-v256-key=' in page_src
      and "class=\"v261thumb' + (ph ? ' hasImg' : '')" in page_src and 'class="v261thumbImg"' in page_src and 'class="v261thumbIco"' in page_src
      and page_src.find('class="v256body"') < page_src.find('class="v261right"'))
check('② v256StopPhoto — stops/options 의 photo·image·photoUrl·img (o0.img 포함) · CSS .v261thumb 50px 원형 · object-fit:cover',
      'o0.photo || o0.image || o0.photoUrl || o0.img' in html and '.v261thumb{display:flex;align-items:center;justify-content:center;width:50px;height:50px;border-radius:50%' in html
      and '.v261thumbImg{width:100%;height:100%;object-fit:cover' in html)
check('③ 장소 누르면(✏️ 말고) 상세 — data-v256-act="stop" → v261DetailOpen · bookClick edit → v256EditOpen',
      'data-v256-act="stop" data-v256-key=' in page_src and "if(act === 'stop') return v261DetailOpen(" in html
      and "if(act === 'edit') return v256EditOpen(" in html)
detail_ov = cut('<div id="v261DetailOverlay" hidden>', '<div id="v261SavedOverlay" hidden>', html)
check('③ 전체 화면 상세 마크업 — #v261DetailOverlay(1760) · #v261DetailCard · #v261DetailTitle · #v261DetailClose · #v261DetailBody',
      all(x in detail_ov for x in ['id="v261DetailOverlay"', 'id="v261DetailCard"', 'id="v261DetailTitle"', 'id="v261DetailClose"', 'id="v261DetailBody"'])
      and '#v261DetailOverlay{position:fixed;inset:0;z-index:1760' in html)
check('③ v261DetailHtml — 큰 사진(v261dHeroImg, 없으면 v261dHeroIco) · 이름 · 슬롯/시간/별점 · 설명 · 팁 · 주소 · 거리 · 맛집 후보(options name·menu·tip·addr·rating·distKm) · 지도 버튼',
      all(k in v261_src for k in ['function v261DetailHtml(', 'v261dHeroImg', 'v261dHeroIco', 'v261dName', 'v261dDesc', 'v261dTip', 'v261dRow',
                                  'v261DetailDist', 'v261dOptsH', 'v261dOptName', 'op.menu', 'op.tip', 'op.addr', 'v261dMapBtn'])
      and 'v261DetailPaint' in v261_src and 'v261DetailClose' in v261_src)
check('④ 장소 사이 「↪ km」 제거 — .v256move/↪ 없음 · 대표 교통 아이콘 하나 + 거리(v261SegHtml → v261segChip · v261segIco · v261segKm)',
      'v256move' not in page_src and '↪' not in page_src and 'v261SegHtml(cur, i, si)' in page_src
      and "'<button type=\"button\" class=\"v261segChip\" data-v256-act=\"seg\"" in v261_src
      and "class=\"v261segIco\"" in v261_src and "class=\"v261segKm\"" in v261_src)
check('④ 펼침 — V261_TRANSIT 4종(🚶 walk · 🚌 bus · 🚇 subway · 🚕 taxi) · 작은 선택 버튼(data-v256-act="segPick" · data-v261-mode) · 각 시간 표시(v261segBtnTm) · 현재 안내(v261segNow)',
      all(x in v261_src for x in ["{ id:'walk', ico:'🚶', k:'v261Walk' }", "{ id:'bus', ico:'🚌', k:'v261Bus' }",
                                  "{ id:'subway', ico:'🚇', k:'v261Subway' }", "{ id:'taxi', ico:'🚕', k:'v261Taxi' }",
                                  'data-v256-act="segPick"', 'data-v261-mode="', 'class="v261segBtnTm"', 'class="v261segNow"', 'v261segPanel'])
      and "if(act === 'seg') return v261SegToggle(" in html and "if(act === 'segPick') return v261SegPickMode(" in html)
check('④ 거리로 대표 아이콘 선택 — v261TransitRep (≤1.5km 🚶 · ≤6km 🚌 · 그 밖 🚕 · 이동 문구가 있으면 그 수단) · 도보 시속 4.5km · 택시 30km/h+2분 · 버스 18+5 · 지하철 25+5',
      'function v261TransitRep(' in v261_src and 'if(n <= 1.5) return \'walk\';' in v261_src and 'if(n <= 6) return \'bus\';' in v261_src
      and 'n / 4.5 * 60' in v261_src and 'n / 30 * 60) + 2' in v261_src and 'n / 18 * 60) + 5' in v261_src and 'n / 25 * 60) + 5' in v261_src)
check('⑥ 「🗺️ 지도로 보기」 — 책자 버튼(data-v256-act="maps" → v261OpenDayMaps) · v261MapsUrl: google maps dir · origin/destination/waypoints · travelmode=driving · 주소 우선 없으면 "이름, 도시"',
      'data-v256-act="maps"' in page_src and "if(act === 'maps') return v261OpenDayMaps();" in html
      and 'https://www.google.com/maps/dir/?api=1' in v261_src and 'travelmode=driving' in v261_src
      and 'waypoints=' in v261_src and 'function v261StopQuery(' in v261_src and "q = q + ', ' + d" in v261_src)
check('⑦ 🖍️ 손그림 동선 — v261SketchSvg (feTurbulence + feDisplacementMap 삐뚤 선 · V261_CIRC ①②③ · 거리 km · 숙소 🏨) · v261SketchCardHtml 「🖍️ 오늘 동선」 카드 (hero 아래)',
      'function v261SketchSvg(' in v261_src and 'feTurbulence' in v261_src and 'feDisplacementMap' in v261_src
      and "var V261_CIRC = ['①','②','③'" in v261_src and 'v261SketchCardHtml(cur, i)' in page_src
      and page_src.find('class="v256hero"') < page_src.find('v261SketchCardHtml(cur, i)')
      and 'function v261SketchCardHtml(' in v261_src and 'v261SketchHead' in v261_src)
check('v256BookPageHtml — .v261bookActs(v261MapsBtn) · v261SketchCardHtml · v261SegHtml · 장소 카드 순서', 'v261bookActs' in page_src and 'id="v261MapsBtn"' in page_src
      and page_src.find('v261bookActs') < page_src.find('v261SketchCardHtml(cur, i)') < page_src.find('v261SegHtml(cur, i, si)') < page_src.find('data-v256-act="stop"'))
check('CSS — 책자 저장 버튼 · 상세 · 저장 목록 · 교통 버튼 스타일', all(k in html for k in ['#v261BookSave{', '#v261DetailOverlay{', '#v261SavedOverlay{', '.v261segBtn{', '.v261segBtn.on{', '.v261sketchSvg{', '.v261savedCard{']))

v261_keys = ['v261SavedBtn', 'v261SavedTitle', 'v261SavedRedo', 'v261SavedEmpty', 'v261SaveBtn', 'v261SavedToast', 'v261Days',
             'v261DetailTitle', 'v261DetailOpts', 'v261DetailDist', 'v261OpenMaps', 'v261SketchHead', 'v261SketchAria', 'v261Stay',
             'v261Walk', 'v261Bus', 'v261Subway', 'v261Taxi', 'v261Min', 'v261HrMin', 'v261Hours']
badk = [k for k in v261_keys if not i18n_has(k)[0]]
check('i18n v261 키 %d개 × 7개 국어 (비한국어 한글 0)' % len(v261_keys), not badk, str(badk[:4]))
check('i18n 주요 한국어 값 — 저장한 코스 · 다시 짜기 · 코스 저장 · 코스 저장했어요 · 지도로 보기 · 오늘 동선 · 도보/버스/지하철/택시 · 약 {m}분',
      i18n_has('v261SavedBtn', '📚 저장한 코스')[0] and i18n_has('v261SavedRedo', '🔄 다시 짜기')[0]
      and i18n_has('v261SaveBtn', '💾 코스 저장')[0] and i18n_has('v261SavedToast', '코스 저장했어요')[0]
      and i18n_has('v261OpenMaps', '🗺️ 지도로 보기')[0] and i18n_has('v261SketchHead', '🖍️ 오늘 동선')[0]
      and i18n_has('v261Walk', '도보')[0] and i18n_has('v261Bus', '버스')[0] and i18n_has('v261Subway', '지하철')[0] and i18n_has('v261Taxi', '택시')[0]
      and i18n_has('v261Min', '약 {m}분')[0] and i18n_has('v261DetailDist', '이전 장소에서 약 {km}km')[0])

# ======================================================================
print('\n[⑤ D) 🎯 맞춤 스팟 「AI가 찾고 있어요」 버퍼링 스피너]')
# ======================================================================
check('CSS — .v261spin 원형 테두리 + @keyframes v261spin{to{transform:rotate(360deg)}} + animation:v261spin .8s linear infinite',
      '.v261spin{display:inline-block;width:14px;height:14px;' in html and 'border-top-color:var(--accent)' in html
      and '@keyframes v261spin{to{transform:rotate(360deg)}}' in html and 'animation:v261spin .8s linear infinite' in html)
check('v218SpotsRepaint — state === \'wait\' 이면 #v218SpotStatus 안에 v261spin + 문구, 아니면 textContent',
      "if(t && v218SpotRes && v218SpotRes.state === 'wait') st.innerHTML = '<span class=\"v261spin\" aria-hidden=\"true\"></span><span class=\"v261spinTx\">' + v215Esc(t) + '</span>';" in html
      and 'else st.textContent = t;' in html)

# ======================================================================
print('\n[⑥ quickjs 실동작 — 잘린 JSON 살리기 · 코스 짜기 8192 → 바로 책자 · 썸네일/상세/교통/저장/지도/손그림/스피너]')
# ======================================================================
_s = html.find('/* ==== v215 🪭 부드러운 부채꼴 퀵 메뉴 · 🌤️ 날씨/🆘 SOS 퀵 메뉴 · 비상 연락처 · 라이브 HUD')
_e = html.find('/* ==== /v215 ==== */', _s)
V215_JS = html[_s:_e]
check('v215~v261 JS 블록 추출', len(V215_JS) > 500000 and 'function v261SketchSvg' in V215_JS and 'function v229SalvageJson' in V215_JS, str(len(V215_JS)))

v219_src = open(os.path.join(HERE, 'v219_travel_weather_gear.py'), encoding='utf-8').read()
mi = v219_src.find("MOCK = r'''")
mj = v219_src.find("'''", mi + len("MOCK = r'''"))
MOCK = v219_src[mi + len("MOCK = r'''"):mj]
v221_src = open(os.path.join(HERE, 'v221_earphone_and_voice_sos.py'), encoding='utf-8').read()
hi = v221_src.find("HARNESS = r'''")
hj = v221_src.find("'''", hi + len("HARNESS = r'''"))
HARNESS = v221_src[hi + len("HARNESS = r'''"):hj]

EXTRA = r'''
['v256BookOverlay','v256BookCard','v256BookTop','v256BookTitle','v256BookClose','v256BookPage','v256BookHint',
 'v256BookNav','v256BookPrev','v256BookDayInd','v256BookNextDay',
 'v256EditSheet','v256EditCard','v256EdTitle','v256EdName','v256EdTime','v256EdDesc','v256EdUp','v256EdDown','v256EdDel','v256EdSave','v256EdCancel',
 'v256EdNameLab','v256EdTimeLab','v256EdDescLab',
 'v261BookSave','v261DetailOverlay','v261DetailCard','v261DetailTop','v261DetailTitle','v261DetailClose','v261DetailBody',
 'v261SavedOverlay','v261SavedCard','v261SavedTop','v261SavedTitle','v261SavedRedo','v261SavedClose','v261SavedList','v261SavedBtn',
 'v218SpotStatus','v218SpotList','v218IntChips','v218Tabs','v218AddRow','v218SpotPlace','v218SpotLocMsg','v218SpotKeyNoticeWrap',
 'v218HotelStatus','v218HotelList','v218HotelTabs','v218HotelPlace','v218HotelLocMsg','v218HotelKeyNoticeWrap',
 'v215Tool','v215ToolScroll','v215ToolTitle','v229CourseIn','v229CourseMod'
].forEach(__el2);
__els['v256BookOverlay'].hidden = true;
__els['v261DetailOverlay'].hidden = true;
__els['v261SavedOverlay'].hidden = true;
__els['v256EditSheet'].hidden = true;
/* 숙소 기준 (v229CourseBase) 모의 */
function v169MetaGet(){ return { hotels:[ { day:1, date:'2027-03-05', name:'시암 호텔', addr:'123 Sukhumvit Rd' }, { day:2, date:'2027-03-06', name:'시암 호텔', addr:'123 Sukhumvit Rd' } ] }; }
function v169TodayHotel(){ return { hotel:{ name:'시암 호텔', addr:'123 Sukhumvit Rd' } }; }
function v168LodgingGet(){ return null; }
function v218PlaceName(){ return '방콕'; }
function v179Tickets(){ return {}; }
function langDisplayName(){ return 'English'; }
var __course0 = {
  title:'방콕 힐링 여행', dest:'방콕', confirmed:true,
  days:[
    { day:1, date:'2027-03-05', title:'왕궁과 왓아룬', area:'짜오프라야', returnKm:2.4,
      stops:[
        { slot:'morning', time:'09:30', name:'왓 아룬', desc:'새벽 사원', tip:'이른 시간', addr:'158 Wang Doem Rd', rating:'4.7', distKm:1.2, visited:false, options:[{ name:'왓 아룬', photo:'https://img.example/arun.jpg' }] },
        { slot:'lunch', time:'12:00', name:'쩜보', desc:'카오산 길', tip:'분위기 좋아요', distKm:0.8, rating:'4.4', visited:false, options:[{ name:'쩜보', menu:'팟타이', addr:'Khao San Rd', rating:'4.4', distKm:0.8 }, { name:'Jay Fai', menu:'게살 오믈렛', tip:'미슐랭', addr:'327 Maha Chai Rd', rating:'4.5', distKm:0.9 }] },
        { slot:'afternoon', time:'14:00', name:'왓 포', desc:'대불', distKm:3.2, visited:false, options:[] },
        { slot:'night', time:'20:00', name:'아시아티크', desc:'야시장', distKm:9.8, visited:false, options:[] }
      ]
    },
    { day:2, date:'2027-03-06', title:'왓루앙', area:'라차담리', returnKm:1.1,
      stops:[ { slot:'morning', time:'09:30', name:'왓 루앙', desc:'금빛 스투파', distKm:1.1, visited:false, options:[] } ]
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


# ---- ⑥-1 잘린 JSON 살리기 · 프롬프트 ----
q1 = J(r'''
var __o = {};
var trunc = '{"title":"LA 미식과 나이트라이프 3박 4일 알차게 즐기기","days":[{"day":1,"date":"2027-03-02","title":"다운타운 LA의 힙한 미식과 야시장","area":"Downtown LA","returnKm":1.5,"stops":[{"slot":"morning","time":"09:30~11:30","name":"Grand Central Market","addr":"317 S Broadway, Los Angeles, CA 90013","distKm":1.2,"rating":"4.5","desc":"다양한 로컬 푸드 가게가 모여 있는 역사적인 실내 시장에서 가볍게 구경하며 아침을 시작하세요.","tip":"사람이 많기 때문에 인기 있는 가게는 오전 시간에 방문하는 것이 좋습니다."},{"slot":"lunch","time":"11:45~13:00","area":"Grand Central Market 인근","distKm":0.3,"options":[{"name":"Eggslut","menu":"Fairfax Sandwich","tip":"줄 서서 먹는 에그샌드위치 맛';
var t = window.jb215.v229.courseParse(trunc);
__o.tOk = !!t;
__o.tDays = t ? t.days.length : -1;
__o.tTitle = t ? t.title : '';
__o.tStops = (t && t.days[0]) ? t.days[0].stops.length : -1;
__o.tNames = (t && t.days[0]) ? t.days[0].stops.map(function(s){ return window.jb215.v256.stopName(s); }).join('|') : '';
__o.tOpt = (t && t.days[0] && t.days[0].stops[1] && t.days[0].stops[1].options[0]) ? (t.days[0].stops[1].options[0].name + '/' + t.days[0].stops[1].options[0].menu) : '';
/* 1일차 완성 + 2일차 중간 끊김 → 1일차는 온전히, 2일차도 완성 부분까지 */
var d2 = '{"title":"x","days":[{"day":1,"stops":[{"slot":"morning","name":"A"},{"slot":"lunch","name":"B"}]},{"day":2,"stops":[{"slot":"morning","name":"C"},{"slot":"lunch","options":[{"name":"D"';
var t2 = window.jb215.v229.courseParse(d2);
__o.d2Days = t2 ? t2.days.length : -1;
__o.d2Names = t2 ? t2.days.map(function(d){ return d.stops.map(function(s){ return window.jb215.v256.stopName(s); }).join(','); }).join(' / ') : '';
/* 완성된 객체 경계에서 끊김 (문자열 밖) */
var d3 = '{"title":"y","days":[{"day":1,"stops":[{"slot":"morning","name":"M1"},{"slot":"lunch","name":"L1"}';
__o.d3 = window.jb215.v229.courseParse(d3) ? window.jb215.v229.courseParse(d3).days[0].stops.map(function(s){ return window.jb215.v256.stopName(s); }).join(',') : '';
/* 문자열 아닌 값 중간 */
var d4 = '{"title":"z","days":[{"day":1,"stops":[{"slot":"morning","name":"N","distKm":2.';
__o.d4 = window.jb215.v229.courseParse(d4) ? window.jb215.v256.stopName(window.jb215.v229.courseParse(d4).days[0].stops[0]) : '';
__o.bad = window.jb215.v229.courseParse('not json at all');
__o.plain = window.jb215.v229.courseParse('{"title":"t","days":[{"day":1,"stops":[{"slot":"morning","name":"M"}]}]}');
__o.plainName = __o.plain ? window.jb215.v256.stopName(__o.plain.days[0].stops[0]) : '';
/* 프롬프트 — 간결 지시 */
var pr = window.jb215.v229.coursePrompt('English', 'Bangkok 2 nights', null, '');
__o.prCompact = pr.indexOf('Keep the JSON compact') >= 0 && pr.indexOf('desc max 14 words') >= 0 && pr.indexOf('no extra text') >= 0;
var pr2 = window.jb215.v229.coursePrompt('English', 'x', __course0, 'indoor');
__o.prPrev = pr2.indexOf('Previous itinerary JSON') >= 0 && pr2.indexOf('Keep the JSON compact') >= 0;
JSON.stringify(__o);
''')
check('quickjs: 잘린 JSON — 끊긴 문자열 제거 후 괄호 닫아 살림 (1일차 · Grand Central Market · lunch 옵션 Eggslut/Fairfax Sandwich)',
      q1.get('tOk') is True and q1.get('tDays') == 1 and 'Grand Central Market' in (q1.get('tNames') or '')
      and 'Eggslut' in (q1.get('tNames') or '') and q1.get('tOpt') == 'Eggslut/Fairfax Sandwich'
      and q1.get('tStops') == 2 and 'LA 미식' in (q1.get('tTitle') or ''), str(q1)[:260])
check('quickjs: 1일차 완성 + 2일차 중간 끊김 → 1일차는 온전히, 2일차도 완성된 장소(C, D)까지',
      q1.get('d2Days') == 2 and q1.get('d2Names') == 'A,B / C,D', str(q1.get('d2Names')))
check('quickjs: 문자열 밖에서 끊긴 JSON · 값 중간(distKm 2.) 도 살리고 · JSON 아님 null · 정상 JSON 그대로',
      q1.get('d3') == 'M1,L1' and q1.get('d4') == 'N' and q1.get('bad') is None and q1.get('plainName') == 'M', str((q1.get('d3'), q1.get('d4'))))
check('quickjs: 프롬프트에 JSON 간결 지시 (초안·이전 코스 수정 모두)',
      q1.get('prCompact') is True and q1.get('prPrev') is True)

# ---- ⑥-2 코스 짜기: maxTokens 8192 → 바로 책자 ----
r1 = J(r'''
var __o = {};
window.__aiCap = null;
callAiProvider = function(p, img, o){
  window.__aiCap = { prompt:p, opts:o || null };
  return Promise.resolve(JSON.stringify({
    title:'방콕 힐링 여행 2', days:[
      { day:1, title:'왕궁과 왓아룬', area:'짜오프라야', returnKm:2.4, stops:[
        { slot:'morning', time:'09:30', name:'왓 아룬', addr:'158 Wang Doem Rd', distKm:1.2, rating:'4.7', desc:'새벽 사원', tip:'이른 시간' },
        { slot:'lunch', time:'12:00', options:[ { name:'쩜보', menu:'팟타이', tip:'좋아요', addr:'Khao San Rd' } ] },
        { slot:'afternoon', time:'14:00', name:'왓 포', distKm:3.2, desc:'대불' }
      ] }
    ]
  }));
};
localStorage.removeItem('jb229_course_v1'); localStorage.removeItem('jb261_saved_courses_v1');
v229CourseLoaded = false; v229CourseData = null;
window.jb215.toolOpen('course');
__els['v229CourseIn'].value = '방콕 1박 2일 힐링';
__o.go = window.jb215.v229.courseGo(false);
JSON.stringify(__o);
''')
flush(ctx)
r2 = J(r'''
var __o = {};
__o.cap = window.__aiCap;
__o.busy = window.jb215.v229.courseBusy();
__o.overlayShown = __els['v256BookOverlay'].hidden === false;
__o.bookPage = __els['v256BookPage'].innerHTML || '';
__o.bookHasTitle = __o.bookPage.indexOf('왕궁과 왓아룬') >= 0 && __o.bookPage.indexOf('왓 아룬') >= 0;
var toolH = __els['v215ToolScroll'].innerHTML || '';
__o.toolInput = toolH.indexOf('id="v229CourseIn"') >= 0 && toolH.indexOf('v229CourseGo') >= 0;
__o.toolNoResult = toolH.indexOf('v256BookBtn') < 0 && toolH.indexOf('v229CourseConfirm') < 0 && toolH.indexOf('v229CourseResultHtml') < 0 && toolH.indexOf('v229CourseRevise') < 0;
__o.toolNoIntro = toolH.indexOf('여행 스타일과 일정을 고르면') < 0;
__o.lsTitle = (JSON.parse(localStorage.getItem('jb229_course_v1') || '{}').title) || '';
JSON.stringify(__o);
''')
check('quickjs: 코스 짜기 → callAiProvider maxTokens 4096 · models [gemini-2.5-flash] · 프롬프트 간결 지시 · 코스 저장',
      r1.get('go') is True and (r2.get('cap') or {}).get('opts', {}).get('maxTokens') == 4096
      and (r2.get('cap') or {}).get('opts', {}).get('models') == ['gemini-2.5-flash']
      and 'Keep the JSON compact' in ((r2.get('cap') or {}).get('prompt') or '') and r2.get('lsTitle') == '방콕 힐링 여행 2', str(r2.get('cap', {}).get('opts')))
check('quickjs: 코스 짜기 성공 → 결과 화면 없이 바로 책자(#v256BookOverlay) 열림 · 뒤 입력 화면엔 안내문단·결과·원문 없음',
      r2.get('busy') is False and r2.get('overlayShown') is True and r2.get('bookHasTitle') is True
      and r2.get('toolInput') is True and r2.get('toolNoResult') is True and r2.get('toolNoIntro') is True, str(r2)[:240])

# ---- ⑥-3 책자 페이지: 썸네일 · 손그림 · 교통 대표 아이콘 · 배너 없음 ----
q3 = J(r'''
var __o = {};
var J6 = window.jb215.v256, J9 = window.jb215.v261;
__els['v256EditSheet'].hidden = true; __els['v261DetailOverlay'].hidden = true; __els['v261SavedOverlay'].hidden = true;
/* 테스트용 원래 코스로 되돌리기 */
localStorage.setItem('jb229_course_v1', JSON.stringify(__course0));
v229CourseLoaded = false; v229CourseData = null;
var cur = v229CourseGet();
var p0 = J6.bookPageHtml(cur, 0);
__o.p0 = p0;
__o.thumbImg = p0.indexOf('v261thumbImg') >= 0 && p0.indexOf('https://img.example/arun.jpg') >= 0;
__o.thumbIco = p0.indexOf('v261thumbIco') >= 0;
__o.rightCol = p0.indexOf('class="v261right"') > p0.indexOf('class="v256body"');
__o.noBanner = p0.indexOf('v256NextBanner') < 0 && p0.indexOf('다음 코스 ▸') < 0 && p0.indexOf('다녔어요') < 0 && p0.indexOf('v256NextDoneBtn') < 0;
__o.noMoveOld = p0.indexOf('v256move') < 0 && p0.indexOf('↪') < 0;
__o.sketch = p0.indexOf('v261sketchCard') >= 0 && p0.indexOf('v261sketchSvg') >= 0 && p0.indexOf('feTurbulence') >= 0 && p0.indexOf('feDisplacementMap') >= 0 && p0.indexOf('①') >= 0;
__o.sketchHasNames = p0.indexOf('왓 아룬') >= 0 && p0.indexOf('9.8km') >= 0;
__o.mapsBtn = p0.indexOf('data-v256-act="maps"') >= 0 && p0.indexOf('🗺️ 지도로 보기') >= 0;
__o.editBtn = p0.indexOf('data-v256-act="edit" data-v256-key="0:0"') >= 0;
__o.stopBtn = p0.indexOf('data-v256-act="stop" data-v256-key="0:0"') >= 0;
__o.segCount = p0.split('v261segChip').length - 1;
var icons = p0.match(/class="v261segIco" aria-hidden="true">([^<]+)</g) || [];
__o.segIcons = icons.map(function(x){ return x.slice(x.indexOf('>') + 1, x.lastIndexOf('<')); }).join(',');
__o.segKms = (p0.match(/class="v261segKm">([^<]+)</g) || []).map(function(x){ return x.slice(x.indexOf('>') + 1, x.lastIndexOf('<')); }).join(',');
JSON.stringify(__o);
''')
check('quickjs: 책자 — 다음 코스 배너 없음 · old ↪ 이동 줄 없음 · 오른쪽 사진 썸네일(사진=img · 없으면 이모지)',
      q3.get('noBanner') is True and q3.get('noMoveOld') is True and q3.get('thumbImg') is True and q3.get('thumbIco') is True and q3.get('rightCol') is True)
check('quickjs: 책자 — 🖍️ 오늘 동선 손그림 SVG (feTurbulence·①·거리 9.8km) · 🗺️ 지도로 보기 버튼 · ✏️/장소 카드 구분',
      q3.get('sketch') is True and q3.get('sketchHasNames') is True and q3.get('mapsBtn') is True and q3.get('editBtn') is True and q3.get('stopBtn') is True)
check('quickjs: 장소 사이 대표 아이콘 하나씩 + 거리 (1.2km 🚶 · 0.8km 🚶 · 3.2km 🚌 · 9.8km 🚕) · 4개 구간',
      q3.get('segCount') == 4 and q3.get('segIcons') == '🚶,🚶,🚌,🚕' and q3.get('segKms') == '1.2km,0.8km,3.2km,9.8km', str((q3.get('segCount'), q3.get('segIcons'), q3.get('segKms'))))

# ---- ⑥-4 장소 상세(전체 화면) · ✏️ 수정 ----
q4 = J(r'''
var __o = {};
var J6 = window.jb215.v256, J9 = window.jb215.v261;
function __t(attrs){ return { getAttribute:function(k){ return attrs[k] != null ? attrs[k] : null; }, parentNode:null }; }
/* 장소 카드(오전) 누르기 → 상세 */
__o.stopClick = J6.bookClick({ target: __t({'data-v256-act':'stop','data-v256-key':'0:0'}) });
__o.detShown = __els['v261DetailOverlay'].hidden === false;
var dh = __els['v261DetailBody'].innerHTML;
__o.detHas = dh.indexOf('왓 아룬') >= 0 && dh.indexOf('새벽 사원') >= 0 && dh.indexOf('이른 시간') >= 0 && dh.indexOf('158 Wang Doem Rd') >= 0
  && dh.indexOf('⭐ 4.7') >= 0 && dh.indexOf('v261dHeroImg') >= 0 && dh.indexOf('https://img.example/arun.jpg') >= 0 && dh.indexOf('이전 장소에서 약 1.2km') >= 0;
__o.editClosed = __els['v256EditSheet'].hidden === true;
/* 닫기 */
__o.detClose = J9.detailClose();
__o.detHidden = __els['v261DetailOverlay'].hidden === true;
/* 점심(맛집 후보) 상세 — 옵션 2곳 · 대표 메뉴 */
J9.detailOpen('0:1');
var dl = __els['v261DetailBody'].innerHTML;
__o.lunchOpts = dl.indexOf('쩜보') >= 0 && dl.indexOf('Jay Fai') >= 0 && dl.indexOf('팟타이') >= 0 && dl.indexOf('게살 오믈렛') >= 0 && dl.indexOf('✏️') < 0;
J9.detailClose();
/* ✏️ 누르기 → 수정 시트 (상세 아님) */
__o.editClick = J6.bookClick({ target: __t({'data-v256-act':'edit','data-v256-key':'0:0'}) });
__o.editShown = __els['v256EditSheet'].hidden === false;
__o.detStillHidden = __els['v261DetailOverlay'].hidden === true;
__o.editVal = __els['v256EdName'].value;
J6.editClose();
JSON.stringify(__o);
''')
check('quickjs: 장소 누르면 전체 화면 상세 — 큰 사진 · 이름 · 시간/별점 · 설명 · 팁 · 주소 · 거리(이전 장소에서 약 1.2km)',
      q4.get('stopClick') is True and q4.get('detShown') is True and q4.get('detHas') is True and q4.get('editClosed') is True
      and q4.get('detClose') is True and q4.get('detHidden') is True, str(q4)[:260])
check('quickjs: 점심 장소 상세 — 맛집 후보 2곳(쩜보·Jay Fai)과 대표 메뉴(팟타이·게살 오믈렛) · ✏️ 버튼은 상세가 아니라 수정 시트',
      q4.get('lunchOpts') is True and q4.get('editClick') is True and q4.get('editShown') is True and q4.get('detStillHidden') is True and q4.get('editVal') == '왓 아룬')

# ---- ⑥-5 교통 아이콘 펼침 + 선택 ----
q5 = J(r'''
var __o = {};
var J6 = window.jb215.v256, J9 = window.jb215.v261;
J9.resetSeg();
__o.rep = [J9.transitRep(0.8), J9.transitRep(1.2), J9.transitRep(3.2), J9.transitRep(9.8), J9.transitRep(2, '지하철 2정거장'), J9.transitRep(3, 'walk 10 min')];
__o.times = [J9.transitInfo(9.8,'walk').timeText, J9.transitInfo(9.8,'taxi').timeText, J9.transitInfo(9.8,'subway').timeText, J9.transitInfo(9.8,'bus').timeText];
__o.tMin = J9.transitInfo(0.8,'walk').timeText;
function __t(attrs){ return { getAttribute:function(k){ return attrs[k] != null ? attrs[k] : null; }, parentNode:null }; }
/* 대표 아이콘(구간 0:3 ← 9.8km) 누르기 → 펼침 */
__o.tap = J6.bookClick({ target: __t({'data-v256-act':'seg','data-v261-key':'0:3'}) });
var p = __els['v256BookPage'].innerHTML || '';
__o.open = !!J9.segState().open['0:3'];
__o.panel = p.indexOf('v261segPanel') >= 0 && p.indexOf('data-v256-act="segPick"') >= 0;
__o.fourBtns = (p.match(/class="v261segBtn(?: on)?"/g) || []).length == 4
  && p.indexOf('data-v261-mode="walk"') >= 0 && p.indexOf('data-v261-mode="bus"') >= 0 && p.indexOf('data-v261-mode="subway"') >= 0 && p.indexOf('data-v261-mode="taxi"') >= 0;
__o.btnLabels = p.indexOf('도보') >= 0 && p.indexOf('버스') >= 0 && p.indexOf('지하철') >= 0 && p.indexOf('택시') >= 0;
__o.btnTimes = p.indexOf('약 2시간 11분') >= 0 && p.indexOf('약 22분') >= 0 && p.indexOf('약 29분') >= 0 && p.indexOf('약 38분') >= 0;
/* 지하철 고르기 */
__o.pick = J6.bookClick({ target: __t({'data-v256-act':'segPick','data-v261-key':'0:3','data-v261-mode':'subway'}) });
var p2 = __els['v256BookPage'].innerHTML || '';
__o.picked = J9.segState().pick['0:3'] == 'subway' && p2.indexOf('v261segIco" aria-hidden="true">🚇') >= 0;
__o.pickedOn = p2.indexOf('class="v261segBtn on" data-v256-act="segPick" data-v261-key="0:3" data-v261-mode="subway"') >= 0;
__o.nowLine = p2.indexOf('🚇 지하철 · 약 29분 · 9.8km') >= 0;
JSON.stringify(__o);
''')
check('quickjs: 대표 교통 아이콘 — 거리로 하나만 (≤1.5km 🚶 · ≤6km 🚌 · 그 밖 🚕) · curb 문구가 있으면 그 수단(지하철·도보)',
      q5.get('rep') == ['walk', 'walk', 'bus', 'taxi', 'subway', 'walk'], str(q5.get('rep')))
check('quickjs: 시간 계산 — 9.8km 도보 약 2시간 11분 · 택시 약 22분 · 지하철 약 29분 · 버스 약 38분 · 0.8km 도보 약 11분',
      q5.get('times') == ['약 2시간 11분', '약 22분', '약 29분', '약 38분'] and '11분' in (q5.get('tMin') or ''), str(q5.get('times')))
check('quickjs: 아이콘 누르면 펼침 — 도보·버스·지하철·택시 작은 버튼 4개 + 각 시간 + 패널 · 고르면 대표 아이콘이 🚇 로 바뀌고 선택 표시',
      q5.get('tap') is True and q5.get('open') is True and q5.get('panel') is True and q5.get('fourBtns') is True
      and q5.get('btnLabels') is True and q5.get('btnTimes') is True and q5.get('pick') is True and q5.get('picked') is True
      and q5.get('pickedOn') is True and q5.get('nowLine') is True, str(q5)[:300])

# ---- ⑥-6 🗺️ 지도로 보기 · 🖍️ 손그림 동선 ----
q6 = J(r'''
var __o = {};
var J9 = window.jb215.v261, J6 = window.jb215.v256;
var cur = v229CourseGet();
var day = cur.days[0];
__o.qAddr = J9.stopQuery(day.stops[0], '방콕');
__o.qName = J9.stopQuery(day.stops[2], '방콕');
__o.qLunch = J9.stopQuery(day.stops[1], '방콕');
var u = J9.mapsUrl(day, '방콕');
__o.url = u;
__o.urlDir = u.indexOf('https://www.google.com/maps/dir/?api=1') == 0 && u.indexOf('travelmode=driving') >= 0 && u.indexOf('waypoints=') >= 0;
__o.urlStay = u.indexOf('origin=123%20Sukhumvit%20Rd') >= 0 && u.indexOf('destination=123%20Sukhumvit%20Rd') >= 0;
__o.urlWp = u.indexOf(encodeURIComponent('158 Wang Doem Rd|Khao San Rd|왓 포, 방콕|아시아티크, 방콕')) >= 0;
/* 책자 버튼(지도로 보기) → 열기 */
window.jb215.toolOpen('course');
var opened = [];
AND.openExternalUrl = function(x){ opened.push(x); return true; };
__els['v256BookOverlay'].hidden = false; v256BookDay = 1; /* 2일차 */
__o.mapsClick = J6.bookClick({ target: (function(){ return { getAttribute:function(k){ return k === 'data-v256-act' ? 'maps' : null; }, parentNode:null }; })() });
__o.opened = opened;
__o.day2Url = opened.length ? opened[0] : '';
/* 손그림 SVG */
var svg0 = J9.sketchSvg(day, '방콕');
__o.svgLen = svg0.length;
__o.svg = svg0.indexOf('<svg') >= 0 && svg0.indexOf('feTurbulence') >= 0 && svg0.indexOf('feDisplacementMap') >= 0;
__o.svgMarks = svg0.indexOf('①') >= 0 && svg0.indexOf('②') >= 0 && svg0.indexOf('③') >= 0 && svg0.indexOf('④') >= 0;
__o.svgStay = svg0.indexOf('🏨') >= 0;
__o.svgKm = svg0.indexOf('1.2km') >= 0 && svg0.indexOf('9.8km') >= 0 && svg0.indexOf('2.4km') >= 0;
__o.svgNames = svg0.indexOf('왓 아룬') >= 0 && svg0.indexOf('아시아티크') >= 0;
__o.card = J9.sketchCardHtml(cur, 0);
__o.cardHead = __o.card.indexOf('🖍️ 오늘 동선') >= 0 && __o.card.indexOf('<svg') >= 0;
var svg1 = J9.sketchSvg({ stops:[{ slot:'morning', name:'혼자', distKm:null }] }, '방콕');
__o.svgOne = svg1.indexOf('①') >= 0 && svg1.indexOf('<svg') >= 0;
JSON.stringify(__o);
''')
check('quickjs: 🗺️ 지도 URL — 주소 우선(158 Wang Doem Rd · Khao San Rd) · 없으면 "이름, 도시"(왓 포, 방콕) · 숙소 origin/destination · waypoints 4곳 · travelmode=driving',
      q6.get('qAddr') == '158 Wang Doem Rd' and q6.get('qLunch') == 'Khao San Rd' and q6.get('qName') == '왓 포, 방콕'
      and q6.get('urlDir') is True and q6.get('urlStay') is True and q6.get('urlWp') is True, str(q6.get('url'))[:200])
check('quickjs: 책자 「🗺️ 지도로 보기」 → 그날(2일차) 장소로 구글 지도 열기 (AND.openExternalUrl)',
      q6.get('mapsClick') is True and len(q6.get('opened') or []) == 1 and 'travelmode=driving' in (q6.get('day2Url') or '')
      and urllib.parse.quote('왓 루앙', safe='') in (q6.get('day2Url') or ''), str(q6.get('day2Url'))[:160])
check('quickjs: 🖍️ 손그림 SVG — feTurbulence·①②③④·🏨 숙소·거리(1.2/9.8/2.4km)·장소 이름 · 「🖍️ 오늘 동선」 카드 · 장소 1곳이어도',
      (q6.get('svgLen') or 0) > 600 and q6.get('svg') is True and q6.get('svgMarks') is True and q6.get('svgStay') is True
      and q6.get('svgKm') is True and q6.get('svgNames') is True and q6.get('cardHead') is True and q6.get('svgOne') is True, str(q6.get('svgLen')))

# ---- ⑥-7 💾 코스 저장 · 📚 저장한 코스 목록 · 다시 짜기 ----
q7 = J(r'''
var __o = {};
var J9 = window.jb215.v261, J6 = window.jb215.v256;
localStorage.removeItem('jb261_saved_courses_v1');
localStorage.setItem('jb229_course_v1', JSON.stringify(__course0));
v229CourseLoaded = false; v229CourseData = null;
window.jb215.toolOpen('course');
var h0 = window.jb215.v229.courseHtml();
__o.noBtnBefore = h0.indexOf('id="v261SavedBtn"') < 0;
/* 저장 (버튼 클릭과 같은 함수) */
__toasts.length = 0;
__o.save = J9.courseSave();
__o.toast = __toasts[__toasts.length - 1];
__o.listN1 = J9.savedLoad().length;
var h1 = window.jb215.v229.courseHtml();
__els['v215ToolScroll'].innerHTML = h1;
__o.hasBtn = h1.indexOf('id="v261SavedBtn"') >= 0 && h1.indexOf('data-v215-act="v261SavedOpen"') >= 0 && h1.indexOf('📚 저장한 코스') >= 0;
/* 같은 코스 다시 저장 → 갱신 (1개 유지) */
__o.saveAgain = J9.courseSave();
__o.listN2 = J9.savedLoad().length;
/* 목록 열기 */
__o.ov = J9.savedOpenOverlay();
__o.shown = __els['v261SavedOverlay'].hidden === false;
var lh = __els['v261SavedList'].innerHTML;
__o.card = lh.indexOf('방콕 힐링 여행') >= 0 && lh.indexOf('📍 방콕') >= 0 && lh.indexOf('2일 코스') >= 0 && lh.indexOf('2027-03-05 ~ 2027-03-06') >= 0;
__o.title = __els['v261SavedTitle'].textContent;
__o.redoBtn = __els['v261SavedRedo'].textContent;
/* 카드 누르기 → 책자로 열기 */
__o.open0 = J9.savedOpenCourse(0);
__o.listClosed = __els['v261SavedOverlay'].hidden === true;
__o.bookOpen = __els['v256BookOverlay'].hidden === false;
__o.page = (__els['v256BookPage'].innerHTML || '').indexOf('왕궁과 왓아룬') >= 0;
/* 🔄 다시 짜기 → 목록·책자 닫고 코스 입력 화면 */
__o.redo = J9.savedRedo();
__o.allClosed = __els['v256BookOverlay'].hidden === true && __els['v261SavedOverlay'].hidden === true && __els['v261DetailOverlay'].hidden === true;
__o.inputShown = (__els['v215ToolScroll'].innerHTML || '').indexOf('id="v229CourseIn"') >= 0;
/* 다른 코스(다른 savedId) 저장 → 2개 */
var cur2 = v229CourseGet();
cur2.title = '오사카 후쿠오카 여행'; cur2.dest = '오사카'; delete cur2.savedId;
cur2.days = [ { day:1, date:'2027-04-01', title:'도톤보리', stops:[ { slot:'morning', name:'오사카성', options:[] } ] } ];
v229CourseData = cur2; v229CourseSave(cur2);
__o.save2 = J9.courseSave();
__o.listN3 = J9.savedLoad().length;
__o.card2 = J9.savedCardHtml(J9.savedLoad()[0], 0);
__o.card2Has = __o.card2.indexOf('오사카 후쿠오카 여행') >= 0 && __o.card2.indexOf('📍 오사카') >= 0 && __o.card2.indexOf('1일 코스') >= 0 && __o.card2.indexOf('2027-04-01') >= 0;
JSON.stringify(__o);
''')
check('quickjs: 💾 코스 저장 — 저장 전엔 📚 버튼 없음 · 저장하면 토스트 「코스 저장했어요」 · 목록 1개 · 같은 코스 다시 저장은 갱신(여전히 1개)',
      q7.get('noBtnBefore') is True and q7.get('save') is True and q7.get('toast') == '코스 저장했어요'
      and q7.get('listN1') == 1 and q7.get('hasBtn') is True and q7.get('saveAgain') is True and q7.get('listN2') == 1)
check('quickjs: 📚 저장한 코스 전체 화면 — 제목·도시·일수·날짜 카드(방콕 힐링 여행 · 📍 방콕 · 2일 코스 · 2027-03-05 ~ 2027-03-06)',
      q7.get('ov') is True and q7.get('shown') is True and q7.get('card') is True and q7.get('title') == '📚 저장한 코스' and q7.get('redoBtn') == '🔄 다시 짜기')
check('quickjs: 카드 누르기 → 그 코스 책자로 열림 · 🔄 다시 짜기 → 목록·책자 닫고 코스 입력 화면 · 다른 코스 저장하면 2개',
      q7.get('open0') is True and q7.get('listClosed') is True and q7.get('bookOpen') is True and q7.get('page') is True
      and q7.get('redo') is True and q7.get('allClosed') is True and q7.get('inputShown') is True
      and q7.get('save2') is True and q7.get('listN3') == 2 and q7.get('card2Has') is True, str(q7)[:260])

# ---- ⑥-8 🎯 스피너 ----
q8 = J(r'''
var __o = {};
v218SpotRes = { state:'wait' };
window.jb218.spotsRepaint();
__o.waitHtml = __els['v218SpotStatus'].innerHTML || '';
__o.waitHidden = __els['v218SpotStatus'].hidden;
__o.waitSpin = __o.waitHtml.indexOf('class="v261spin"') >= 0 && __o.waitHtml.indexOf('취향에 맞는 스팟을 찾고 있어요') >= 0;
v218SpotRes = { state:'nokey' };
window.jb218.spotsRepaint();
__o.nokeyText = __els['v218SpotStatus'].textContent;
__o.nokeyNoSpin = __o.nokeyText.indexOf('취향에 맞는 스팟') < 0 && __o.nokeyText.indexOf('Gemini') >= 0;
JSON.stringify(__o);
''')
check('quickjs: 🎯 맞춤 스팟 — AI가 찾는 동안 #v218SpotStatus 에 v261spin 스피너 + 문구 · 아닐 때는 스피너 없이 글씨만',
      q8.get('waitSpin') is True and q8.get('waitHidden') is False and q8.get('nokeyNoSpin') is True, str(q8)[:200])

print('\n결과: %d개 검사 중 %d개 실패' % (checks[0], len(fails)))
if fails:
    print('FAILED:', ', '.join(fails))
    sys.exit(1)
print('ALL PASS')
