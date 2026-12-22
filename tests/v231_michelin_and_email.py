# -*- coding: utf-8 -*-
"""v231 검사 — ⭐ 미슐랭 검색 수정 + 초록 원형 퍼센티지 진행 링 · 🗺️ AI 여행 코스 대개편 · 맨 아래 ✉️ 문의 이메일 · 🛵 배달 앱 첫 번째 · 📦 택배 앱 실제 패키지 ID

  ① ⭐ 미슐랭 검색 버그 수정
     · 검색 버튼(data-v215-act="michSearch")·Enter(#v216MichCity keydown) → v216MichLoad
     · callAiProvider maxTokens 4096 · v216MichParse 는 v218ExtractJson 복구 파서 + 잘린 배열 복구
     · 실패/JSON 깨짐 → v218GeminiGround(google_search 그라운딩) 또는 더 짧은 재시도(compact) → 실패 처리
     · aiHasKey() 체크는 3일 무료 체험(jbAiProxyAllowed·jbAiTrialActive) 중 true 를 돌려준다
     · 검색 중 초록 원형 퍼센티지 링(v231RingHtml) + "미슐랭 가이드 찾는 중..." (7개 국어) · 15→45→75→92→100%
  ② 맨 아래 💬 수다방 → ✉️ 문의 이메일
     · #hubChatBtn 라벨·아이콘 ✉️(7개 국어) · mailto:junseongwon544@gmail.com?subject=June%20bee%20문의
     · 주소 클립보드 복사 + "📧 이메일(junseongwon544@gmail.com)이 복사됐어요" 토스트
     · HUB_KAKAO_URL / open.kakao.com / 텔레그램 링크 완전 제거 · v215Run('reviews') 도 메일로 안전 연결
  ③ 🛵 현지 배달 앱을 🍽️ 레스토랑 부채꼴 맨 첫 번째(index 0)로 이동
  ④ 🗺️ AI 여행 코스
     · 생성 중 초록 원형 퍼센티지 진행 링 + "여행 코스를 짜고 있어요..."
     · GPS 대신 저장된 숙소(v169MetaGet·v169TodayHotel) 기준 동선 · 기준 배지(🏨 기준: 숙소명 / 숙소 미등록 시 도시 기준)
     · 🐢 여유롭게(기본) / ⚡ 알차게 · 숙소 출발(07:00~13:00, 기본 09:30) ~ 숙소 복귀(18:00~24:00, 기본 21:30)
     · 각 장소 사이 km(distKm) + ➡️ 다음 목적지까지 약 {km} km + 🚕 택시 부르기 / 🚇 대중교통
     · 카드 제목 옆 ⭐ 4.x 별점(있을 때만) + ⭐ 구글 리뷰 링크 · google_search 그라운딩(키 있으면)
     · 왼쪽 세로 일차 레일(1일차·2일차…) + 오른쪽 선택 일차 코스만 (2열 flex)
     · 각 일정 ✕ 삭제 · ➕ 이 날에 장소 추가(접이식) · 일차별 ✅ 저장(레일 ✓ 배지) · 🔄 이 날만 다시 짜기(저장된 일차는 보존)
     · 하루 끝 🏨 숙소 복귀 · 예상 도착 {시각} + returnKm + 🚕 택시로 숙소 가기 / 🚇 대중교통 / 🌙 막차
     · 맨 아래 📊 오늘 총 거리·활동 시간 + 🧳 전체 여행 총 이동 요약
  ⑤ 📦 V229_PARCEL_APPS 실제 Play 패키지 ID — 한국 3사·일본 야마토·태국 케리·플래시·베트남 비엣텔·GHTK·USPS·SF
  ⑥ versionCode 248 / versionName 1.0.124 · v231 공지 7개 국어 맨 위 · esprima · assets 일치

  python3 tests/v231_michelin_and_email.py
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

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
NONKO = ['en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uac00-\ud7af]')
fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-86s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-86s %s' % (name, detail))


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
    depth, k, q = 0, j, None
    while k < len(src):
        c = src[k]
        if q:
            if c == '\\':
                k += 2
                continue
            if c == q:
                q = None
        else:
            if c in ('"', "'", '`'):
                q = c
            elif c == '{':
                depth += 1
            elif c == '}':
                depth -= 1
                if depth == 0:
                    return src[i:k + 1]
        k += 1
    return src[i:]


def func_src(src, name):
    return brace_src(src, 'function ' + name + '(')


def flush(ctx, n=500):
    for _ in range(n):
        try:
            if not ctx.execute_pending_job():
                break
        except Exception as e:
            print('   job err', str(e)[:160])
            break


# ======================================================================
print('\n[① 버전 · 공지 · esprima · assets]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 324', vc is not None and int(vc.group(1)) == 324, vc.group(1) if vc else '')
check('gradle versionName 1.0.124', vn is not None and vn.group(1) == '1.0.124', vn.group(1) if vn else '')
check('푸터 1.0.124', '<div class="footver">June bee Version 1.0.124</div>' in html)
check('여행비서 버전 표기 1.0.124', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.124<', html) is not None)
check('appVersion 7개 국어 = 1.0.124 · 1.0.124 정확히 9군데',
      re.search(r"appVersion:\{ko:'June bee Version 1\.0\.124'[^}]*es:'June bee Version 1\.0\.124'\}", html) is not None
      and html.count('1.0.124') == 9, str(html.count('1.0.124')))
check('1.0.30 잔재 0', html.count('1.0.30') == 0)
check('v231 공지 카드 7개 국어', html.count('✨ June bee v231 ') == 7, str(html.count('✨ June bee v231 ')))
cards = re.findall(r'✨ June bee v231 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v231 공지 카드 7장 추출 · 비한국어 6장 한국어 0건',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)], str(len(cards)))
check('v231 공지가 각 언어 맨 위(v230 카드보다 앞) · 한국어 안내에 미슐랭·진행 링·AI 여행 코스·일차 레일·숙소 복귀·문의 이메일',
      html.find('✨ June bee v231 ') < html.find('✨ June bee v230 ')
      and all(("✨ June bee v231 %s" % t) in html for t in ['업데이트', 'Update', 'アップデート', '更新', 'อัปเดต', 'Cập nhật', 'Actualización'])
      and len(cards) == 7 and all(k in cards[0] for k in ['미슐랭', '진행 링', 'AI 여행 코스', '일차 레일', '숙소 복귀', '문의 이메일']),
      (cards[0][:50] if cards else ''))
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
print('\n[② ⭐ 미슐랭 검색 수정 + 초록 원형 퍼센티지 링]')
# ======================================================================
RUN = func_src(html, 'v216MichRun')
PARSE = func_src(html, 'v216MichParse')
REPAINT = func_src(html, 'v216MichRepaint')
check('v216MichRun — maxTokens 4096 (1,400 제거)', '{ maxTokens: 4096 }' in RUN and 'maxTokens: 1400' not in RUN)
check('v216MichRun — 실패/JSON 깨짐 시 v218GeminiGround 그라운딩 재시도 + 더 짧은 prompt(compact) 재시도',
      'v218GeminiGround' in RUN and 'v218OwnGeminiKey' in RUN and 'v216MichPrompt(placeDesc, langName, true)' in RUN)
check('v216MichRun — aiHasKey() 체크 유지 · 실패 nokey 처리(no_key/ai_trial_expired)',
      "if(typeof aiHasKey === 'function' && !aiHasKey())" in RUN
      and 'no_key|ai_trial_expired|no_ai' in RUN and "v216MichSetState('nokey')" in RUN)
check('v216MichParse — v218ExtractJson 복구 파서 사용 + 잘린 배열 복구 + objects inside array',
      'v218ExtractJson' in PARSE and 'restaurants || arr.items' in PARSE and "s.lastIndexOf('}')" in PARSE)
check('v216MichRepaint — wait 상태에서 v231RingHtml(초록 원형 링) + miSearching(7개 국어) 표시',
      "v216MichState === 'wait'" in REPAINT and "v231RingHtml('v216Ring', v215T('miSearching'))" in REPAINT
      and "v231RingStart('v216Ring')" in REPAINT)
check('검색 버튼 · Enter 키 바인딩 유지 — data-v215-act="michSearch" · #v216MichCity keydown → v216MichLoad',
      'data-v215-act="michSearch"' in html and "if(t.id === 'v216MichCity' && ent)" in html
      and 'v216MichLoad(city1)' in html and "var act = String(n.getAttribute('data-v215-act') || '');" in html)
check('미슐랭 도구 창 #v216MichList · #v216MichStatus · 공식 사이트 링크 유지', 'id="v216MichList"' in html and 'id="v216MichStatus"' in html)
RING = cut('  /* ==== v231 🟢 초록 원형 퍼센티지 진행 링', '  /* ==== /v231 ring ==== */', html)
check('v231 ring — SVG 원형 + 가운데 % 숫자(v231ringPct) · 15→45→75→92 스텝 · 완료 100%',
      'var V231_RING_STEPS = [15, 45, 75, 92];' in RING and 'class="v231ringPct"' in RING
      and 'function v231RingDone(id)' in RING and 'v231RingPaint(id, 100)' in RING
      and 'stroke-dasharray' in RING and 'stroke-dashoffset' in RING)
css = html[:html.find('</style>')]
check('v231 ring CSS — 초록(#16A34A) 원형 · 가운데 % 오버레이 · 다크 모드',
      '.v231ringFg{fill:none;stroke:#16A34A' in css and '.v231ringPct{position:absolute;inset:0' in css
      and 'html[data-theme="dark"] .v231ringPct' in css)
i18n = cut('  var V215_I18N = {', '\n  };', html)
mi_keys = ['miSearching']
bad7 = []
for k in mi_keys:
    m = re.search(r"\b" + k + r":\{[^\n]*", i18n)
    if not m:
        bad7.append(k)
        continue
    body = m.group(0)
    for lg in LANGS:
        mm = re.search(r"(?:^|[,{\s])%s:\s*'((?:[^'\\]|\\.)*)'" % lg, body)
        if not mm or not mm.group(1).strip():
            bad7.append(k + ':' + lg)
        elif lg != 'ko' and HANGUL.search(mm.group(1)):
            bad7.append(k + ':' + lg + ':hangul')
check('miSearching 7개 국어 완비(비한국어 한글 0건)', not bad7, str(bad7[:4]))
check('미슐랭 가이드 찾는 중... 문구', "miSearching:{ko:'미슐랭 가이드 찾는 중...'" in i18n)

# ======================================================================
print('\n[③ 맨 아래 💬 수다방 → ✉️ 문의 이메일]')
# ======================================================================
check('#hubChatBtn 라벨·아이콘 ✉️ 문의 이메일 (title/aria-label) · 💬 수다방 라벨 제거 — v299: TRAVEL VOICE 푸터 알약 버튼(앱에서도 보인다)',
      'id="hubChatBtn"' in html and 'title="✉️ 문의 이메일 · junseongwon544@gmail.com"' in html
      and 'aria-label="✉️ 문의 이메일 · junseongwon544@gmail.com"' in html
      and 'class="footlink footmail" id="hubChatBtn"' in html and '✉️ 문의 이메일</button>' in html
      and html.find('id="v210AiFooter"') < html.find('id="hubChatBtn"'))
hub_labels = {
    'ko': '✉️ 문의 이메일', 'en': '✉️ Contact', 'ja': '✉️ お問い合わせ', 'zh': '✉️ 联系邮箱',
    'th': '✉️ อีเมลติดต่อ', 'vi': '✉️ Email', 'es': '✉️ Correo'
}
hbtn_ok = True
for lg, lab in hub_labels.items():
    if ("hubChatBtn:{ko:'✉️ 문의 이메일'" in i18n and lg == 'ko'):
        continue
    pat = "%s:'%s'" % (lg, lab)
    if lg == 'ko':
        if pat not in i18n:
            hbtn_ok = False
    elif pat not in i18n:
        hbtn_ok = False
check('hubChatBtn 7개 국어 라벨 = brief 값 그대로', "hubChatBtn:{ko:'✉️ 문의 이메일', en:'✉️ Contact', ja:'✉️ お問い合わせ', zh:'✉️ 联系邮箱', th:'✉️ อีเมลติดต่อ', vi:'✉️ Email', es:'✉️ Correo'}" in html)
check('hubChatBtnTitle 7개 국어 = ✉️ 문의 이메일 · junseongwon544@gmail.com',
      html.count('hubChatBtnTitle:{') == 1 and '✉️ 문의 이메일 · junseongwon544@gmail.com' in html
      and all(('✉️ Contact · junseongwon544@gmail.com' in html, '✉️ お問い合わせ · junseongwon544@gmail.com' in html, '✉️ 联系邮箱 · junseongwon544@gmail.com' in html, '✉️ อีเมลติดต่อ · junseongwon544@gmail.com' in html, '✉️ Email · junseongwon544@gmail.com' in html, '✉️ Correo · junseongwon544@gmail.com' in html)))
check('open.kakao.com · HUB_KAKAO_URL · 텔레그램(t.me) 링크 완전 제거',
      'open.kakao.com' not in html and 'HUB_KAKAO_URL' not in html and 'HUB_TELEGRAM_URL' not in html and 't.me/+SN_dsHuWw19iYzg1' not in html)
MAIL = func_src(html, 'v231ContactMail') + func_src(html, 'v231MailCopy')
check('mailto:junseongwon544@gmail.com?subject=June%20bee%20문의 · V231_EMAIL · V231_MAILTO',
      "var V231_EMAIL = 'junseongwon544@gmail.com';" in html
      and "var V231_MAILTO = 'mailto:junseongwon544@gmail.com?subject=June%20bee%20문의';" in html
      and 'AND.openExternalUrl(V231_MAILTO)' in MAIL and 'location.href = V231_MAILTO' in MAIL)
check('v231ContactMail — 이메일 클립보드 복사 + 토스트(hubMailCopied) + mailto 열기',
      'v231MailCopy()' in MAIL and "v215Toast(v215T('hubMailCopied'))" in MAIL and 'openExternalUrl' in MAIL)
check('토스트 문구 = 📧 이메일(junseongwon544@gmail.com)이 복사됐어요 (7개 국어)',
      "hubMailCopied:{ko:'📧 이메일(junseongwon544@gmail.com)이 복사됐어요'" in i18n
      and all(('✉️' not in i18n.split('hubMailCopied:')[1].split('\n')[0]) for _ in [0])
      and 'junseongwon544@gmail.com' in i18n.split('hubMailCopied:')[1].split('\n')[0])
check('#hubChatBtn 클릭 → v231ContactMail() · v215Run(\'reviews\') → v285FoodOpen() (이메일 문의는 #hubChatBtn·모달 아래 링크로 유지)',
      "if($('hubChatBtn')) jbWireEl($('hubChatBtn'), 'click', function(){ v231ContactMail(); });" in html
      and "if(a === 'reviews'){ try{ if(typeof v285FoodOpen === 'function'){ return v285FoodOpen(); } }catch(e2){}" in html
      and "id=\"v285FoodMailBtn\"" in html)
check('v210HubBtn 펼치기 안내(v210ForkTitle) — v299: 문의 이메일은 부채꼴에서 빠져 날씨·맛집·팁만',
      "v210ForkTitle:{ko:'🌤️ 날씨 · 맛집 · 팁 펼치기'" in html
      and 'id="hubChatBtn"' not in html[html.find('<div id="v210HubMore">'):html.find('</div>', html.find('<div id="v210HubMore">'))])

# ======================================================================
print('\n[④ 🛵 현지 배달 앱 = 🍽️ 레스토랑 부채꼴 index 0]')
# ======================================================================
fans = cut('  var V215_FANS = [', '  var V215_WX_FAN', html)
rest_fan = cut("{ id:'v205RestFolder'", "{ id:'v205PrepFolder'", fans)
rest_ids = [x for x in re.findall(r"\{ id:'(\w+)'", rest_fan) if x != 'v205RestFolder']
check('rest 부채꼴 순서(v240 복원) = delivery · restNearby · michelin · reviews · ledger',
      rest_ids == ['delivery', 'restNearby', 'michelin', 'reviews', 'ledger'], str(rest_ids))

# ======================================================================
print('\n[⑤ 🗺️ AI 여행 코스 — 정적 구조 (링 · 숙소 기준 · 페이스/시간 · km/별점 · 레일 · 저장/삭제/추가 · 복귀 · 요약)')
# ======================================================================
CO = cut('  /* ---- 🗺️ AI 여행 코스 ---- */', '  /* ==== /v229 ==== */', html)
new_keys = ['miSearching', 'c229PaceH', 'c229PaceRelaxed', 'c229PacePacked', 'c229PaceRelaxedWord', 'c229PacePackedWord',
            'c229TimeH', 'c229StartLbl', 'c229EndLbl', 'c229TimePhrase', 'c229Planning',
            'c229BaseStay', 'c229BaseCity', 'c229BaseGps', 'c229ReturnTitle', 'c229ReturnTitleNo',
            'c229NextDist', 'c229StayDist', 'c229TaxiGo', 'c229TaxiStay', 'c229LastTrain',
            'c229DaySummary', 'c229Hours', 'c229HoursMin', 'c229TripTotal', 'c229ReviewBtn', 'hubMailCopied',
            'c229CtxBase', 'c229DayTimeOnly', 'c231Remove', 'c231RemoveToast', 'c231AddToggle', 'c231AddPh',
            'c231AddSlotLbl', 'c231AddBtn', 'c231AddEmpty', 'c231AddDone', 'c231DaySave', 'c231DaySavedOn',
            'c231DaySavedToast', 'c231DayUnsavedToast', 'c231RedoDay', 'c231DayLocked']
missk, badk = [], []
for k in new_keys:
    m = re.search(r"^\s{4}" + re.escape(k) + r":\{", i18n, re.M)
    if not m:
        missk.append(k)
        continue
    body = i18n[m.start():i18n.find('\n', m.start())]
    for lg in LANGS:
        mm = re.search(r"(?:^|[,{\s])%s:\s*'((?:[^'\\]|\\.)*)'" % lg, body)
        if not mm or not mm.group(1).strip():
            badk.append(k + ':' + lg)
        elif lg != 'ko' and HANGUL.search(mm.group(1)):
            badk.append(k + ':' + lg + ':hangul')
check('v231 새 키 %d개 — 7개 국어 완비 · 비한국어 한글 0건' % len(new_keys), not missk and not badk, str((missk[:4], badk[:4])))

check('v229CourseGo — 생성 중 초록 원형 퍼센티지 링(v229CourseRing) + c229Planning · 완료 시 100%',
      "v231RingHtml('v229CourseRing', v215T('c229Planning'))" in func_src(html, 'v215HtmlCourse')
      and "v231RingStart('v229CourseRing')" in func_src(html, 'v229CoursePaint')
      and "v231RingDone('v229CourseRing')" in CO and "c229Planning:{ko:'🗺️ 여행 코스를 짜고 있어요...'" in i18n)
check('기본값 — 🐢 relaxed · 출발 09:30 · 복귀 21:30 · 출발 07:00~13:00 · 복귀 18:00~24:00 (30분 칸)',
      "var v229CoursePace = 'relaxed', v229CourseStart = '09:30', v229CourseEnd = '21:30'" in CO
      and "var V229_START_TIMES = ['07:00','07:30','08:00','08:30','09:00','09:30','10:00','10:30','11:00','11:30','12:00','12:30','13:00'];" in CO
      and "var V229_END_TIMES = ['18:00','18:30','19:00','19:30','20:00','20:30','21:00','21:30','22:00','22:30','23:00','23:30','24:00'];" in CO)
check('페이스 칩 · 출발/복귀 select — data-v229-pace="relaxed|packed" · #v229CourseStart · #v229CourseEnd',
      'data-v229-pace="' in func_src(html, 'v215HtmlCourse') and 'id="v229CourseStart"' in func_src(html, 'v215HtmlCourse')
      and 'id="v229CourseEnd"' in func_src(html, 'v215HtmlCourse') and 'V229_PACE_OPTS' in func_src(html, 'v215HtmlCourse')
      and 'c229PaceRelaxed' in cut('  var V229_PACE_OPTS = [', '];', html) and 'c229PacePacked' in cut('  var V229_PACE_OPTS = [', '];', html))
check('저장된 숙소 기준 — v229StayList(v169MetaGet·v168LodgingGet) · v229StayToday(v169TodayHotel) · v229CourseDest 숙소 도시 최우선',
      'v169MetaGet()' in func_src(html, 'v229StayList') and 'v169TodayHotel()' in func_src(html, 'v229StayToday')
      and 'v229CourseBase()' in func_src(html, 'v229CourseDest') and 'base.city' in func_src(html, 'v229CourseDest'))
check('v229CourseCompose — 선택된 페이스·출발~숙소 복귀 시각 포함 (c229TimePhrase · pace)',
      'c229TimePhrase' in func_src(html, 'v229CourseCompose') and 'c229PacePackedWord' in func_src(html, 'v229CourseCompose')
      and 'pace:paceWord' in func_src(html, 'v229CourseCompose') and "{pace}" in i18n and "{start}" in i18n and "{end}" in i18n)
RULE = func_src(html, 'v229CourseRulesText')
check('프롬프트 규칙 — 저장된 숙소 기준(ALWAYS use this saved lodging) · NEVER use GPS · PACE · ACTIVE HOURS · distKm·returnKm · rating(never invent)',
      'ALWAYS use this saved lodging as the base' in RULE and 'NEVER use the traveler current GPS location' in RULE
      and 'PACE:' in RULE and 'ACTIVE HOURS:' in RULE and 'distKm' in RULE and 'returnKm' in RULE
      and 'rating' in RULE and 'Never invent a rating' in RULE)
check('프롬프트 — 선택된 출발·복귀 시각 + 페이스 단어가 그대로 들어간다',
      'v229CourseStart' in RULE and 'v229CourseEnd' in RULE and 'c229PacePackedWord' in RULE)
check('파서 — distKm · returnKm · rating 파싱 (장소·맛집 옵션) · saved (v261: v229ParseCourseFromJson)',
      'distKm:v229NumOrNull' in func_src(html, 'v229ParseCourseFromJson') and 'returnKm:v229NumOrNull' in func_src(html, 'v229ParseCourseFromJson')
      and 'rating:v229RatingText' in func_src(html, 'v229ParseCourseFromJson') and 'saved:!!d.saved' in func_src(html, 'v229ParseCourseFromJson'))
check('v230CourseGo — 내 Gemini 키 있으면 v218GeminiGround 그라운딩으로 실제 구글 평점 우선 반영',
      'v218GeminiGround' in func_src(html, 'v229CourseGo') and 'v218OwnGeminiKey' in func_src(html, 'v229CourseGo')
      and "callAiProvider(prompt, null, { maxTokens: 4096, models: ['gemini-2.5-flash'] })" in func_src(html, 'v229CourseGo'))
check('카드 제목 옆 ⭐ 4.x 배지(별점 있을 때만) + ⭐ 구글 리뷰 링크 (v229RatingHtml·v229GoogleReviewUrl·c229ReviewBtn)',
      'function v229RatingHtml(v)' in CO and 'if(!r) return' in func_src(html, 'v229RatingHtml')
      and "class=\"v229rate\">⭐ '" in func_src(html, 'v229RatingHtml') and 'function v229GoogleReviewUrl(' in CO
      and "c229ReviewBtn" in func_src(html, 'v229StopBtnsHtml') and 'Google reviews' in func_src(html, 'v229GoogleReviewUrl'))
check('이동 바 — ➡️ 다음 목적지까지 약 {km} km (c229NextDist) + 🚕 택시 부르기(v229Taxi) + 🚇 대중교통(travelmode=transit)',
      'function v229MoveBarHtml(' in CO and "c229NextDist" in func_src(html, 'v229MoveBarHtml')
      and "c229TaxiGo" in func_src(html, 'v229MoveBarHtml') and 'v229CourseTransitUrl' in func_src(html, 'v229MoveBarHtml')
      and 'v229MoveBarHtml(distKm, prevAnchor, anchor, anchorAddr, dest)' in func_src(html, 'v229CourseDayHtml'))
check('하루 전체 동선 — 저장된 숙소가 origin·destination, 장소들이 waypoints',
      "origin=' + encodeURIComponent(stayQ)" in func_src(html, 'v229CourseDayMapUrl')
      and "&destination=' + encodeURIComponent(stayQ)" in func_src(html, 'v229CourseDayMapUrl')
      and 'v229StayQuery(base.stay, dest)' in func_src(html, 'v229CourseDayMapUrl'))
check('왼쪽 세로 일차 레일(data-v229-day) + 오른쪽 선택 일차 패널만 — 2열 flex(.v229cols/.v229rail/.v229panel)',
      'class="v229cols"' in func_src(html, 'v229CourseResultHtml') and 'class="v229rail"' in func_src(html, 'v229CourseResultHtml')
      and 'data-v229-day="' in func_src(html, 'v229CourseResultHtml') and 'class="v229panel"' in func_src(html, 'v229CourseResultHtml')
      and 'v229CourseDayHtml(cur, days[sel], sel)' in func_src(html, 'v229CourseResultHtml')
      and '.v229cols{display:flex;gap:8px;align-items:stretch' in css and '.v229rail{flex:0 0 50px' in css
      and 'writing-mode:vertical-rl' in css)
check('각 일정 ✕ 삭제 버튼(data-v229-del) → v229CourseRemoveStop · ➕ 이 날에 장소 추가 접이식(v229CourseAddToggle→v229CourseAdd)',
      'data-v229-del="' in func_src(html, 'v229CourseDayHtml') and 'function v229CourseRemoveStop(key)' in CO
      and 'v229CourseRemoveStop(delAttr)' in html and 'data-v215-act="v229CourseAddToggle"' in func_src(html, 'v229AddPlaceHtml')
      and 'id="v229CourseAddName"' in func_src(html, 'v229AddPlaceHtml') and 'id="v229CourseAddSlot"' in func_src(html, 'v229AddPlaceHtml')
      and 'data-v215-act="v229CourseAddConfirm"' in func_src(html, 'v229AddPlaceHtml') and 'function v229CourseAdd(){' in CO)
check('일차별 ✅ 저장 — day.saved · 레일 ✓ 배지(v229railchk) · v229CourseSaveDayToggle · 저장 해제 토글',
      'day.saved = !day.saved;' in func_src(html, 'v229CourseSaveDayToggle')
      and 'class="v229railchk"' in func_src(html, 'v229CourseResultHtml') and 'dd.saved ?' in func_src(html, 'v229CourseResultHtml')
      and 'data-v215-act="v229CourseSaveDay"' in func_src(html, 'v229CourseDayHtml'))
check('🔄 이 날만 다시 짜기 — 저장된 일차 잠금(c231DayLocked) · 저장 안 된 일차만 교체 · 다른 일차 보존',
      'function v229CourseRedoDay(){' in CO and 'if(day && day.saved){ v215Toast(v215T(\'c231DayLocked\')); return false; }' in func_src(html, 'v229CourseRedoDay')
      and 'cur2.days[di] = nd;' in func_src(html, 'v229CourseRedoDay') and 'data-v215-act="v229CourseRedoDay"' in func_src(html, 'v229CourseDayHtml'))
check('다시 짜기(전체 수정)도 saved 일차는 그대로 보존',
      'if(cur.days[mi] && cur.days[mi].saved)' in func_src(html, 'v229CourseGo') and 'parsed.days[mi] = cur.days[mi]' in func_src(html, 'v229CourseGo'))
check('일차 맨 마지막 🏨 숙소 복귀 · 예상 도착 {time} 카드 + 숙소까지 km + 🚕 택시로 숙소 가기/🚇 대중교통/🌙 막차',
      "c229ReturnTitle" in func_src(html, 'v229CourseDayHtml') and "c229ReturnTitleNo" in func_src(html, 'v229CourseDayHtml')
      and "c229StayDist" in func_src(html, 'v229CourseDayHtml') and "c229TaxiStay" in func_src(html, 'v229CourseDayHtml')
      and "c229LastTrain" in func_src(html, 'v229CourseDayHtml') and 'data-v215-act="v229Lt"' in func_src(html, 'v229CourseDayHtml')
      and 'id="v229ReturnCard"' in func_src(html, 'v229CourseDayHtml') and 'v229CourseLt' in html)
check('요약 바 — 📊 오늘 약 {km} km · {start} ~ {end} · {hours} + 🧳 전체 여행 총 이동 약 {km} km (v229DayKm·v229TripTotalKm)',
      'v229DayKm(day)' in func_src(html, 'v229CourseDayHtml') and 'v229TripTotalKm(cur)' in func_src(html, 'v229CourseDayHtml')
      and 'c229DaySummary' in func_src(html, 'v229CourseDayHtml') and 'c229TripTotal' in func_src(html, 'v229CourseDayHtml')
      and 'function v229DayKm(day){' in CO and 'function v229TripTotalKm(cur){' in CO)
check('기준 배지 — 🏨 기준: {name} / 숙소 미등록 시 도시 기준 (v229CourseBaseBadgeText · #v229CourseBaseBadge)',
      'function v229CourseBaseBadgeText(){' in CO and "c229BaseStay" in func_src(html, 'v229CourseBaseBadgeText')
      and "c229BaseCity" in func_src(html, 'v229CourseBaseBadgeText') and 'id="v229CourseBaseBadge"' in func_src(html, 'v215HtmlCourse'))
check('last-train 🌙 막차 → ltOpen() (v229CourseLt)', 'function v229CourseLt(){' in CO and 'typeof ltOpen' in func_src(html, 'v229CourseLt'))
check('px 포인트 — ✕ 삭제 · 레일 선택(day) · 페이스 · select change 핸들러 모두 배선',
      "v229CourseSelectDay(dayAttr)" in html and 'v229CourseRemoveStop(delAttr)' in html
      and "v229CoursePace = (paceAttr === 'packed') ? 'packed' : 'relaxed'" in html
      and "t.id === 'v229CourseStart'" in html and "t.id === 'v229CourseEnd'" in html
      and 'v229CourseAddConfirm' in html and 'v229CourseSaveDay' in html and 'v229CourseRedoDay' in html and "act === 'v229Lt'" in html)

# ======================================================================
print('\n[⑥ 📦 V229_PARCEL_APPS 실제 Play 패키지 ID]')
# ======================================================================
PRC = cut('  var V229_PARCEL_APPS = {', '  function v215HtmlParcel()', html)
prc_need = ['com.cjkoreaexpress', 'kr.go.epost.app.findZip', 'com.hanjintransportation.oneclick',
            'com.usps.app', 'com.sf.iapp', 'com.kakao.taxi', 'com.grabtaxi.passenger',
            'hk.easyvan.app.client', 'com.ups.mobile.android', 'com.fedex.ida.android',
            'com.dhl.exp.dhlmobile', 'com.dpd.yourdpd', 'com.gojek.app']
miss_prc = [p for p in prc_need if ("pkg:'%s'" % p) not in PRC]
check('V229_PARCEL_APPS — 여행자가 쓸 수 있는 앱 13개 패키지 ID 반영 (v308 로컬 전용 9개 제거)', not miss_prc, str(miss_prc[:4]))
prc_removed = ['jp.co.kuronekoyamato.KuronekoyamatoOfficialApp', 'jp.co.sagawa.SagawaOfficialApp', 'jp.jppost.pfapp',
               'kerry.express.th.mobile.tracking', 'com.flashexpress.express', 'th.co.thailandpost.superapp',
               'com.viettel.ViettelPost', 'vn.giaohangtietkiem.ghtk_pro', 'com.lomrt.blackcat']
check('v308 — 현지 번호·신분증 필요한 로컬 전용 택배 앱 9개 V229_PARCEL_APPS 에서 제거', not [p for p in prc_removed if ("pkg:'%s'" % p) in PRC], str([p for p in prc_removed if ("pkg:'%s'" % p) in PRC][:4]))
V308P = open(os.path.join(ROOT, 'modules', 'v308-fix.js'), encoding='utf-8').read() if os.path.exists(os.path.join(ROOT, 'modules', 'v308-fix.js')) else ''
check('v308-fix.js — 일본 여행자용 4개 서비스 웹 주소', all(u in V308P for u in ['https://airporter.co.jp/', 'https://bounce.com/', 'https://luggagent.com/japan', 'https://www.global-yamato.com/en/hands-free-travel/']))
old_bad = [p for p in ['com.cjlogistics.mobile', 'kr.go.epost.app\'', 'com.hanjin.app', 'jp.co.kuronekoyamato.kuroneko_members',
                       'com.kerryexpress.th', 'com.flashexpress.th', 'com.viettel.viettelpost', 'vn.ghtk.app',
                       "com.usps'", 'com.sf.activity'] if p in PRC]
check('기존 오류 패키지 ID 잔재 0', not old_bad, str(old_bad[:4]))
check('모든 택배 앱에 track(공식 추적 웹) · Play 스토어 링크는 v224StoreUrl(A.pkg) 재사용', PRC.count('track:') >= 12 and 'v224StoreUrl(A.pkg)' in func_src(html, 'v215HtmlParcel'))

# ======================================================================
print('\n[⑦ quickjs — 링 · 미슐랭 · 이메일]')
# ======================================================================
_s = html.find('/* ==== v215 🪭 부드러운 부채꼴 퀵 메뉴 · 🌤️ 날씨/🆘 SOS 퀵 메뉴 · 비상 연락처 · 라이브 HUD')
_e = html.find('/* ==== /v215 ==== */', _s)
V215_JS = html[_s:_e]
check('v215 JS 블록 추출 (v231 링·미슐랭·코스 포함)', len(V215_JS) > 120000 and 'function v231RingHtml' in V215_JS
      and 'function v216MichRun' in V215_JS and 'function v229CourseRedoDay' in V215_JS, str(len(V215_JS)))

MK = r'''
var __mkClass = function(){ var set={}; return { add:function(c){ set[c]=1; }, remove:function(c){ delete set[c]; }, contains:function(c){ return !!set[c]; }, toggle:function(c,f){ if(f){ set[c]=1 } else { delete set[c]; } } }; };
function __mkEl(id){
  var e = { id:id, style:{ setProperty:function(k,v){ this[k]=v; } }, _l:{}, _attrs:{}, classList:__mkClass(), hidden:false, innerHTML:'', textContent:'', value:'', placeholder:'', title:'', scrollTop:0, offsetWidth:10,
    addEventListener:function(t,f){ (this._l[t] = this._l[t] || []).push(f); },
    setAttribute:function(k,v){ this._attrs[k]=String(v); }, getAttribute:function(k){ return this._attrs[k] != null ? this._attrs[k] : null; },
    querySelector:function(sel){ return null; }, querySelectorAll:function(sel){ return []; },
    getBoundingClientRect:function(){ return { left:10, top:10, width:96, height:96, right:106, bottom:106 }; }, scrollIntoView:function(){}, focus:function(){} };
  return e;
}
var __els = {};
function __el(id){ if(!__els[id]) __els[id]=__mkEl(id); return __els[id]; }
var __store = {};
var localStorage = { getItem:function(k){ return __store[k]==null ? null : __store[k]; }, setItem:function(k,v){ __store[k]=String(v); }, removeItem:function(k){ delete __store[k]; } };
var __timers = [], __seq = 0, __intervals = [];
function setTimeout(fn, ms){ var id=++__seq; __timers.push({id:id, fn:fn, ms:ms, dead:false}); return id; }
function clearTimeout(id){ for(var i=0;i<__timers.length;i++) if(__timers[i].id===id) __timers[i].dead=true; }
function setInterval(fn, ms){ var id=++__seq; __intervals.push({id:id, fn:fn, ms:ms, dead:false}); return id; }
function clearInterval(id){ for(var i=0;i<__intervals.length;i++) if(__intervals[i].id===id) __intervals[i].dead=true; }
function __tick(){ for(var i=0;i<__intervals.length;i++){ var t=__intervals[i]; if(!t.dead){ t.fn(); return true; } } return false; }
var document = { getElementById:function(id){ return __el(id); }, body:{ classList:__mkClass() }, documentElement:{ clientWidth:400, clientHeight:800 }, activeElement:null,
  addEventListener:function(){}, querySelectorAll:function(){ return []; }, createElement:function(){ return __mkEl('x'); } };
var __opened = [], __toasts = [], __copied = [], __taxiOpened = 0, __taxiApplied = null, __ltOpened = 0;
var window = { innerWidth:400, innerHeight:800, addEventListener:function(){}, open:function(u){ __opened.push(u); return true; } };
var navigator = { vibrate:function(){}, clipboard:{ writeText:function(t){ __copied.push(t); return {then:function(){}}; } },
  geolocation:{ getCurrentPosition:function(ok){ ok({coords:{latitude:35.8333, longitude:128.6199}}); } } };
var location = { href:'' };
function toast(m){ __toasts.push(m); }
var uiLang = 'ko';
function v160UiLang(){ return uiLang; }
function v160T(k, d){ return d == null ? k : d; }
var sosCc = 'TH', wxCc = 'TH', wxLast = null;
var AND = { openExternalUrl:function(u){ __opened.push(u); return true; } };
var SOS_CALL_CENTER = '+82-2-3210-0404';
var SOS_COUNTRIES = [{ code:'TH', flag:'🇹🇭', name:'태국', cards:[{ flag:'🇹🇭', title:'주태국 대한민국 대사관', tel:'+66-2-481-6000', urg:'+66-81-914-5803', local:[{lab:'경찰',tel:'191'},{lab:'구급',tel:'1669'}] }] },
  { code:'JP', flag:'🇯🇵', name:'일본', cards:[{ flag:'🇯🇵', title:'주일본 대한민국 대사관', tel:'+81-3-3455-2601', urg:'+81-70-2153-5454', local:[{lab:'경찰',tel:'110'},{lab:'구급·화재',tel:'119'}] }] }];
function sosFind(cc){ cc=String(cc||'').toUpperCase(); for(var i=0;i<SOS_COUNTRIES.length;i++) if(SOS_COUNTRIES[i].code===cc) return SOS_COUNTRIES[i]; return null; }
function sosCcName(code, ko){ return ko; }
function sosEmbKey(){ return 'sosTitle'; }
function sosLabKey(l){ return ''; }
function sosVt(k, d){ return d == null ? k : d; }
function sosHere(){ return 'TH'; }
function sosCardLang(){ return 'th'; }
function sosCall(n){ return true; }
function sosCopyLoc(){ return true; }
function v163WxOpen(cc){ return true; }
function v163WxDowName(d){ return ['일','월','화','수','목','금','토'][d]; }
function v163T(k, d){ return d; }
function v169PlacesOpen(k){ return true; }
function v169PlacesSheet(k){ return true; }
function v163Chat(l){ return true; }
function v231ContactMail(){ __toasts.push('mailcalled'); return true; }
function jbTripOpen(){ return true; }
function taxiOpen(cc){ __taxiOpened++; return true; }
function v193TaxiApply(h){ __taxiApplied = h; return true; }
function ltOpen(){ __ltOpened++; return true; }
function v163Open(u){ __opened.push(u); return true; }
function v169Geo(cb){ cb({lat:35.8, lon:128.6}); return true; }
function openBigShow(){}
function speakText(){}
function stopSpeak(){}
var __aiQueue = [], __aiPrompts = [], __aiKey = true;
function callAiProvider(p, img, o){ __aiPrompts.push({p:p, o:o}); if(__aiQueue.length) return Promise.resolve(__aiQueue.shift()); return Promise.resolve('AI answer'); }
function aiHasKey(){ return __aiKey; }
function plainForDisplay(t){ return t; }
function langDisplayName(){ return 'English'; }
function copyToClipboard(v){ __copied.push(String(v)); return true; }
function v179Tickets(){ return { outbound:{ date:'2027-03-05', flight:'LJ001', from:'PUS', to:'BKK' }, ret:{ date:'2027-03-08', flight:'LJ002', from:'BKK', to:'PUS' } }; }
function v169MetaGet(){ return { hotels:[ { id:'h1', day:1, date:'2027-03-05', name:'시암 호텔', addr:'123 Sukhumvit Rd, Bangkok' }, { id:'h2', day:2, date:'2027-03-06', name:'시암 호텔', addr:'123 Sukhumvit Rd, Bangkok' } ] }; }
function v169TodayHotel(){ return { hotel:{ id:'h1', day:1, name:'시암 호텔', addr:'123 Sukhumvit Rd, Bangkok' } }; }
function v168LodgingGet(){ return null; }
function v218PlaceName(){ return '다낭'; }
function taxiHere(){ return 'KR'; }
function v163WxGeoName(lat, lon, cb){ cb('Bangkok'); }
var HUB_PLUGS = { TH:{v:220,hz:50,types:'A/B/C/O',verdict:'ok'}, JP:{v:110,hz:50,types:'A/B',verdict:'need'}, KR:{v:220,hz:60,types:'C/F',verdict:'ok'} };
var JB136 = { fxConvert:function(v, from, to, rates, man){ return null; }, fxMoney:function(n){ return String(n); }, FX_FALLBACK:{} };
window.jbFx = { home:function(){ return 'KRW'; }, local:function(){ return 'THB'; }, rates:function(){ return {}; }, manual:function(){ return null; } };
'''

_Q1 = MK + V215_JS + r'''
var __out = {};
/* --- ① 링 헬퍼: 15 → 45 → 75 → 92 → 100 --- */
__els['tRingPct'] = __el('tRingPct'); __els['tRingFg'] = __el('tRingFg'); __els['tRingTx'] = __el('tRingTx');
__els['tRing'] = __el('tRing');
__out.ringHtml = (function(){ var h = window.jb215.michelin ? null : null; return h; })();
/* v231RingHtml 은 내부 함수지만 v216MichRepaint 가 innerHTML 에 넣는다 */
/* --- ② 미슐랭 검색: 대기 중 링 + 퍼센트 스텝 --- */
window.jb215.toolOpen('michelin');
var PAY = JSON.stringify([
  { name:'Sorn', nameKo:'쏜', nameEn:'Sorn', grade:'star1', menu:'메추리알 마살라 커리', price:'THB 1,500–2,000', tip:'2주 전 예약' },
  { name:'Le Du', nameKo:'르 두', nameEn:'Le Du', grade:'bib', menu:'타이 테이스팅 코스', price:'THB 1,200', tip:'오픈 시간에 방문' }
]);
/* 첫 GPS 자동 로드 응답은 비워 둔다(대기 상태 확인용) — queue 비어 있으면 'AI answer' 가 바로 간다 */
__aiQueue.push('```json\n' + PAY + '\n```');
window.jb215.michelin.reset();
window.jb215.onToolClick({ target:{ getAttribute:function(k){ return k === 'data-v215-act' ? 'michSearch' : null; } } });
__out.emptyClick = window.jb215.michelin.state();
__els['v216MichCity'].value = 'Bangkok';
__aiQueue.length = 0; __aiQueue.push('```json\n' + PAY + '\n```');
window.jb215.onToolClick({ target:{ getAttribute:function(k){ return k === 'data-v215-act' ? 'michSearch' : null; } } });
/* 아직 Promise 해결 전 = wait 상태 */
__out.miWaitState = window.jb215.michelin.state();
__out.miWaitHtml = __els['v216MichList'].innerHTML;
__out.ring15 = __els['v216RingPct'].textContent;
__tick(); __out.ring45 = __els['v216RingPct'].textContent;
__tick(); __out.ring75 = __els['v216RingPct'].textContent;
__tick(); __out.ring92 = __els['v216RingPct'].textContent;
__out.ringOff1 = __els['v216RingFg'].getAttribute('stroke-dashoffset');
__out.lastPromptOpts = __aiPrompts.length ? __aiPrompts[__aiPrompts.length-1].o : null;
JSON.stringify(__out);
'''
ctx = quickjs.Context()
try:
    o1 = json.loads(ctx.eval(_Q1))
except Exception as e:
    check('quickjs 링·미슐랭 1단계 실행', False, str(e)[:300])
    o1 = {}
flush(ctx)
_Q2 = r'''
var __out = {};
__out.miStateAfter = window.jb215.michelin.state();
__out.miCount = window.jb215.michelin.items().length;
__out.miListHtml = __els['v216MichList'].innerHTML;
__out.ring100 = __els['v216RingPct'].textContent;
/* --- ③ JSON 깨짐 → 재시도(compact) --- */
window.jb215.michelin.reset();
__els['v216MichCity'].value = 'Tokyo';
__aiQueue.length = 0; __aiQueue.push('not json at all'); __aiQueue.push('```json\n' + JSON.stringify([{name:'Den', grade:'2 stars', nameKo:'덴'}]) + '\n```');
window.jb215.onToolClick({ target:{ getAttribute:function(k){ return k === 'data-v215-act' ? 'michSearch' : null; } } });
JSON.stringify(__out);
'''
try:
    o2 = json.loads(ctx.eval(_Q2))
except Exception as e:
    check('quickjs 링·미슐랭 2단계 실행', False, str(e)[:300])
    o2 = {}
flush(ctx)
_Q3 = r'''
var __out = {};
__out.retryState = window.jb215.michelin.state();
__out.retryNames = window.jb215.michelin.items().map(function(x){ return x.name + ':' + x.grade; });
__out.retryPrompts = __aiPrompts.length;
__out.retryPromptLast = __aiPrompts[__aiPrompts.length-1].p;
/* --- ④ 개인 키 있음 + 1차 깨짐 → v218GeminiGround(google_search) 그라운딩으로 성공 --- */
__store['ai_key_gemini'] = 'TESTKEY';
function aiPostFetch(url, headers, body){
  var j = { candidates:[ { content:{ parts:[ { text:'```json\n[{"name":"Jay Fai","grade":"star1","nameKo":"란자이파이"}]\n```' } ] }, groundingMetadata:{} } ] };
  var raw = JSON.stringify(j);
  return Promise.resolve({ ok:true, status:200, text:function(){ return Promise.resolve(raw); } });
}
window.jb215.michelin.reset();
__els['v216MichCity'].value = 'Bangkok';
__aiQueue.length = 0; __aiQueue.push('broken {');
window.jb215.onToolClick({ target:{ getAttribute:function(k){ return k === 'data-v215-act' ? 'michSearch' : null; } } });
JSON.stringify(__out);
'''
try:
    o3 = json.loads(ctx.eval(_Q3))
except Exception as e:
    check('quickjs 그라운딩 재시도 실행', False, str(e)[:300])
    o3 = {}
flush(ctx)
_Q4 = r'''
var __out = {};
__out.groundState = window.jb215.michelin.state();
__out.groundNames = window.jb215.michelin.items().map(function(x){ return x.name; });
__out.groundOn = (typeof aiPostFetch === 'function');
JSON.stringify(__out);
'''
try:
    o4 = json.loads(ctx.eval(_Q4))
except Exception as e:
    check('quickjs 그라운딩 확인 실행', False, str(e)[:300])
    o4 = {}
o = {}
o.update(o1); o.update(o2); o.update(o3); o.update(o4)

check('quickjs: 빈 도시 검색 막힘 · 도시 검색 직후 wait 상태에서 초록 원형 링(15%) + "미슐랭 가이드 찾는 중..." 표시',
      o.get('emptyClick') == 'needcity' and o.get('miWaitState') == 'wait' and o.get('miWaitHtml') and 'v231ring' in (o.get('miWaitHtml') or '')
      and '미슐랭 가이드 찾는 중' in (o.get('miWaitHtml') or '') and o.get('ring15') == '15%',
      str(o.get('miWaitState')) + ' ' + str(o.get('ring15')))
check('quickjs: 퍼센트 링 15 → 45 → 75 → 92 (가운데 % 숫자·stroke-dashoffset 감소)', o.get('ring15') == '15%' and o.get('ring45') == '45%'
      and o.get('ring75') == '75%' and o.get('ring92') == '92%', str([o.get('ring15'), o.get('ring45'), o.get('ring75'), o.get('ring92')]))
check('quickjs: AI 호출 옵션 maxTokens 4096', isinstance(o.get('lastPromptOpts'), dict) and o['lastPromptOpts'].get('maxTokens') == 4096, str(o.get('lastPromptOpts')))
check('quickjs: 응답 도착 → state ok · 카드 2장(Sorn·Le Du) · 링 완료 100%',
      o.get('miStateAfter') == 'ok' and o.get('miCount') == 2 and o.get('ring100') == '100%'
      and 'Sorn' in (o.get('miListHtml') or '') and 'Le Du' in (o.get('miListHtml') or ''),
      str((o.get('miStateAfter'), o.get('miCount'), o.get('ring100'))))
check('quickjs: 1차 JSON 깨짐 → 더 짧은 compact 프롬프트로 재시도 → 2차 성공(Den · miGrade2)',
      o.get('retryState') == 'ok' and o.get('retryNames') == ['Den:miGrade2']
      and 'List up to 6' in (o.get('retryPromptLast') or '') and (o.get('retryPrompts') or 0) >= 2,
      str((o.get('retryState'), o.get('retryNames'))))
check('quickjs: 개인 Gemini 키 + 1차 깨짐 → v218GeminiGround(google_search 그라운딩) 으로 실제 목록 성공(Jay Fai)',
      o.get('groundState') == 'ok' and o.get('groundNames') == ['Jay Fai'], str((o.get('groundState'), o.get('groundNames'))))

# --- 이메일: v231ContactMail 동작 ---
MAILSRC = "var V231_EMAIL = 'junseongwon544@gmail.com';\nvar V231_MAILTO = 'mailto:junseongwon544@gmail.com?subject=June%20bee%20문의';\n" \
          + func_src(html, 'v231MailCopy') + "\n" + func_src(html, 'v231ContactMail') + "\n"
MAILCTX = r'''
var __copied = [], __toasts = [], __opened = [];
var AND = { openExternalUrl:function(u){ __opened.push(u); return true; } };
var navigator = { clipboard:{ writeText:function(t){ __copied.push(t); return {then:function(){}}; } } };
function copyToClipboard(v){ __copied.push(String(v)); return true; }
function v215Toast(m){ __toasts.push(m); }
function v215T(k, d){ return k === 'hubMailCopied' ? '📧 이메일(junseongwon544@gmail.com)이 복사됐어요' : (d == null ? k : d); }
var location = { href:'' };
''' + MAILSRC + r'''
var __out = {};
__out.ret = v231ContactMail();
__out.opened = __opened.slice();
__out.copied = __copied.slice();
__out.toasts = __toasts.slice();
/* 메일 앱 열기 실패(AND 없음) → location.href 로 폴백 */
var __out2 = {};
JSON.stringify(__out);
'''
try:
    mo = json.loads(quickjs.Context().eval(MAILCTX))
except Exception as e:
    mo = {}
    check('quickjs: v231ContactMail 실행', False, str(e)[:200])
check('quickjs: ✉️ 눌렀을 때 mailto 열기 + junseongwon544@gmail.com 복사 + "📧 이메일(...)이 복사됐어요" 토스트',
      mo.get('ret') is True and mo.get('opened') == ['mailto:junseongwon544@gmail.com?subject=June%20bee%20문의']
      and mo.get('copied') == ['junseongwon544@gmail.com']
      and mo.get('toasts') == ['📧 이메일(junseongwon544@gmail.com)이 복사됐어요'], str(mo)[:200])

# ======================================================================
print('\n[⑧ quickjs — AI 코스: 숙소 기준 · 페이스/시간 · km/별점 · 레일 · 저장/삭제/추가 · 복귀 · 요약]')
# ======================================================================
CS1 = r'''
var __out = {};
uiLang = 'ko';
/* --- 코스 도구 열기: 기준 배지 · 페이스 칩 · 시간 select --- */
window.jb215.toolOpen('course');
var c0 = __els['v215ToolScroll'].innerHTML;
__out.baseBadge = c0.indexOf('id="v229CourseBaseBadge"') >= 0 && c0.indexOf('🏨 기준: 시암 호텔') >= 0;
__out.opts = c0.indexOf('data-v229-pace="relaxed"') >= 0 && c0.indexOf('data-v229-pace="packed"') >= 0
  && c0.indexOf('id="v229CourseStart"') >= 0 && c0.indexOf('id="v229CourseEnd"') >= 0
  && c0.indexOf('class="v215chip on" data-v229-pace="relaxed"') >= 0
  && c0.indexOf('<option value="09:30" selected>09:30</option>') >= 0 && c0.indexOf('<option value="21:30" selected>21:30</option>') >= 0;
__out.ctxBase = c0.indexOf('🏨 기준 숙소(매일 출발·귀가): 시암 호텔 · 123 Sukhumvit Rd, Bangkok') >= 0;
/* --- 칩 선택 → 멘트에 저장 숙소 도시(방콕)·페이스·시간 포함 --- */
window.jb215.onToolClick({ target:{ getAttribute:function(k){ return k === 'data-v229-dur' ? '3n4d' : null; } } });
window.jb215.onToolClick({ target:{ getAttribute:function(k){ return k === 'data-v229-sty' ? 'food' : null; } } });
__out.comp1 = window.jb215.v229.courseText();
window.jb215.onToolClick({ target:{ getAttribute:function(k){ return k === 'data-v229-pace' ? 'packed' : null; } } });
__out.comp2 = window.jb215.v229.courseText();
__out.paceNow = window.jb215.v229.coursePace();
/* 시간 변경: change 이벤트 08:00 · 20:00 */
__els['v215ToolScroll']._l['change'][0]({ target:{ id:'v229CourseStart', value:'08:00' } });
__els['v215ToolScroll']._l['change'][0]({ target:{ id:'v229CourseEnd', value:'20:00' } });
__out.comp3 = window.jb215.v229.courseText();
__out.timeNow = [window.jb215.v229.courseStart(), window.jb215.v229.courseEnd()];
/* 다시 기본값으로 */
window.jb215.onToolClick({ target:{ getAttribute:function(k){ return k === 'data-v229-pace' ? 'relaxed' : null; } } });
__els['v215ToolScroll']._l['change'][0]({ target:{ id:'v229CourseStart', value:'09:30' } });
__els['v215ToolScroll']._l['change'][0]({ target:{ id:'v229CourseEnd', value:'21:30' } });
/* --- AI 코스 생성: 2일차 코스 JSON (distKm·returnKm·rating 포함) --- */
var COURSE = JSON.stringify({ title:'방콕 힐링 여행', days:[
  { day:1, title:'올드시티', area:'라차나다', returnKm:2.4, stops:[
    { slot:'morning', time:'09:30~11:30', name:'왓 아룬', addr:'158 Wang Doem Rd', distKm:4.5, rating:'4.8', desc:'아침 사원', tip:'이른 시간' },
    { slot:'lunch', time:'12:00~13:30', distKm:1.2, options:[ { name:'탐나하우스', menu:'똠얌꿍', tip:'강가', addr:'1 Maharat Rd', rating:'4.5', distKm:0.6 }, { name:'Jay Fai', menu:'게살 오믈렛', tip:'미슐랭', addr:'327 Maha Chai Rd', rating:'4.4', distKm:0.8 } ] },
    { slot:'afternoon', time:'14:00~17:00', name:'왓 포', distKm:2.1, rating:'4.7', desc:'대불', tip:'편한 신발' },
    { slot:'dinner', time:'18:00~19:30', distKm:1.5, options:[ { name:'Somtum Der', menu:'솜땀', tip:'현지인', addr:'5 Sala Daeng', rating:'4.6', distKm:0.7 } ] },
    { slot:'night', time:'20:00~21:30', name:'아시아티크', distKm:3.6, rating:'4.6', desc:'야시장', tip:'보트' } ] },
  { day:2, title:'시암', area:'시암', returnKm:1.1, stops:[
    { slot:'morning', time:'09:30~11:30', name:'왓 루앙', distKm:1.8, rating:'4.5', desc:'사원' },
    { slot:'lunch', time:'12:00~13:30', distKm:0.9, options:[ { name:'Sorn', menu:'커리', rating:'4.9', distKm:0.4 } ] },
    { slot:'afternoon', time:'14:00~17:00', name:'짐 톰슨 하우스', distKm:2.2, rating:'4.4', desc:'박물관' },
    { slot:'dinner', time:'18:00~19:30', distKm:1.3, options:[ { name:'Le Du', menu:'테이스팅', rating:'4.8', distKm:0.5 } ] },
    { slot:'night', time:'20:00~21:30', name:'짜오프라야 리버 크루즈', distKm:2.8, rating:'4.3', desc:'유람선' } ] }
]});
__aiQueue.length = 0; __aiQueue.push('```json\n' + COURSE + '\n```');
window.jb215.toolOpen('course');
__el('v229CourseIn').value = window.jb215.v229.courseText();
__out.goRet = window.jb215.v229.courseGo(false);
JSON.stringify(__out);
'''
ctx2 = quickjs.Context()
try:
    co1 = json.loads(ctx2.eval(MK + V215_JS + CS1))
except Exception as e:
    check('quickjs 코스 1단계 실행', False, str(e)[:300])
    co1 = {}
flush(ctx2)
CS2 = r'''
var __out = {};
__out.busy = window.jb215.v229.courseBusy();
__out.bookShown = __els['v256BookOverlay'].hidden === false;
var bp = __els['v256BookPage'].innerHTML || '';
__out.bookDay1 = bp.indexOf('왓 아룬') >= 0 && bp.indexOf('왓 루앙') < 0 && bp.indexOf('탐나하우스') >= 0 && bp.indexOf('v261sketchCard') >= 0;
var toolNow = __els['v215ToolScroll'].innerHTML || '';
__out.toolInputOnly = toolNow.indexOf('id="v229CourseIn"') >= 0 && toolNow.indexOf('v229CourseConfirm') < 0 && toolNow.indexOf('v229CourseResultHtml') < 0;
var c = v229CourseResultHtml(v229CourseGet());
__out.title = c.indexOf('방콕 힐링 여행') >= 0;
__out.rail = c.indexOf('class="v229cols"') >= 0 && c.indexOf('class="v229rail"') >= 0 && c.indexOf('data-v229-day="0"') >= 0 && c.indexOf('data-v229-day="1"') >= 0;
__out.railOn = c.indexOf('class="v229railtab on" role="tab" aria-selected="true" data-v229-day="0"') >= 0;
__out.onlyDay1 = c.indexOf('왓 아룬') >= 0 && c.indexOf('왓 루앙') < 0;
__out.moveBar = c.indexOf('➡️ 다음 목적지까지 약 4.5 km') >= 0 && c.indexOf('➡️ 다음 목적지까지 약 1.2 km') >= 0;
__out.taxiGo = c.indexOf('🚕 택시 부르기') >= 0 && c.indexOf('data-v215-act="v229Taxi"') >= 0;
__out.transit = c.indexOf('travelmode=transit') >= 0;
__out.rate = c.indexOf('class="v229rate">⭐ 4.8') >= 0 && c.indexOf('class="v229rate">⭐ 4.5') >= 0;
__out.review = c.indexOf('⭐ 구글 리뷰') >= 0 && c.indexOf('Google%20reviews') >= 0;
__out.retCard = c.indexOf('🏨 시암 호텔 복귀 · 예상 도착 21:30') >= 0 && c.indexOf('➡️ 숙소까지 약 2.4 km') >= 0
  && c.indexOf('🚕 택시로 숙소 가기') >= 0 && c.indexOf('🌙 막차') >= 0 && c.indexOf('data-v215-act="v229Lt"') >= 0;
__out.summary = c.indexOf('📊 오늘 약 15.3 km · 09:30 ~ 21:30 · 12시간') >= 0
  && c.indexOf('🧳 전체 여행 총 이동 약 25.4 km') >= 0;
__out.dayMap = c.indexOf('origin=123%20Sukhumvit%20Rd%2C%20Bangkok') >= 0 && c.indexOf('waypoints=') >= 0;
__out.delBtns = c.split('data-v229-del="').length - 1;
__out.addToggle = c.indexOf('data-v215-act="v229CourseAddToggle"') >= 0 && c.indexOf('➕ 이 날에 장소 추가') >= 0;
__out.saveBtn = c.indexOf('data-v215-act="v229CourseSaveDay"') >= 0 && c.indexOf('✅ 1일차 저장') >= 0;
__out.redoBtn = c.indexOf('data-v215-act="v229CourseRedoDay"') >= 0;
/* --- 일차 레일: 2일차 선택 --- */
window.jb215.onToolClick({ target:{ getAttribute:function(k){ return k === 'data-v229-day' ? '1' : null; } } });
var c2 = v229CourseResultHtml(v229CourseGet());
var c2d = c2.slice(c2.indexOf('id="v229DayCard"'));
__out.day2Only = c2d.indexOf('왓 루앙') >= 0 && c2d.indexOf('왓 아룬') < 0 && c2.indexOf('data-v229-day="1"') >= 0
  && c2.indexOf('v256BookBtn') >= 0 && c2.indexOf('v256NextBanner') >= 0;
__out.day2ret = c2.indexOf('🏨 시암 호텔 복귀 · 예상 도착 21:30') >= 0 && c2.indexOf('➡️ 숙소까지 약 1.1 km') >= 0;
__out.day2sum = c2.indexOf('📊 오늘 약 10.1 km · 09:30 ~ 21:30 · 12시간') >= 0 && c2.indexOf('🧳 전체 여행 총 이동 약 25.4 km') >= 0;
/* --- 2일차 저장 → 레일 ✓ · 버튼 문구 변경 · localStorage --- */
window.jb215.onToolClick({ target:{ getAttribute:function(k){ return k === 'data-v215-act' ? 'v229CourseSaveDay' : null; } } });
var c3 = v229CourseResultHtml(v229CourseGet());
__out.savedUI = c3.indexOf('class="v229railchk"') >= 0 && c3.indexOf('✓ 2일차 저장됨 · 해제') >= 0;
__out.lsSaved = JSON.parse(__store['jb229_course_v1'] || '{}').days[1].saved === true;
/* 저장된 2일차는 다시 짜기 잠금 */
window.jb215.onToolClick({ target:{ getAttribute:function(k){ return k === 'data-v215-act' ? 'v229CourseRedoDay' : null; } } });
__out.lockedToast = __toasts.indexOf('저장된 일차는 먼저 저장을 해제해 주세요') >= 0;
JSON.stringify(__out);
'''
try:
    co2 = json.loads(ctx2.eval(CS2))
except Exception as e:
    check('quickjs 코스 2단계 실행', False, str(e)[:300])
    co2 = {}
co = {}
co.update(co1); co.update(co2)

check('quickjs: 🏨 기준 배지 = 저장된 숙소명 · 저장 숙소 컨텍스트 포함(GPS 도시 다낭·KR 아님)',
      co.get('baseBadge') is True and co.get('ctxBase') is True)
check('quickjs: 페이스 칩(🐢 기본/⚡) · 출발/복귀 select(기본 09:30·21:30) 렌더', co.get('opts') is True)
check('quickjs: 자동 멘트 — 저장 숙소 도시 방콕 + 여유롭게 + 09:30 출발·21:30 복귀 · ⚡/시간 바꾸면 바로 반영',
      (co.get('comp1') or '').startswith('방콕 3박 4일, 맛집·야시장 위주로 여유롭게')
      and '09:30에 숙소에서 출발해 21:30까지 숙소로 돌아오는 일정으로 맞춰줘' in (co.get('comp1') or '')
      and '알차게' in (co.get('comp2') or '') and co.get('paceNow') == 'packed'
      and '08:00에 숙소에서 출발해 20:00까지' in (co.get('comp3') or '') and co.get('timeNow') == ['08:00', '20:00'],
      str((co.get('comp1') or '')[:60]))
check('quickjs: 코스 생성 → 결과 화면 없이 바로 📖 책자(1일차: 왓 아룬·탐나하우스·손그림) · 입력 화면은 입력칸만 (v261)',
      co.get('bookShown') is True and co.get('bookDay1') is True and co.get('toolInputOnly') is True, str(co.get('bookShown')) + '/' + str(co.get('bookDay1')))
check('quickjs: v229 결과 빌더(레일) — 왼쪽 세로 일차 레일(2탭·1일차 선택) + 오른쪽에 1일차만 · 2일차 장소 없음',
      co.get('title') is True and co.get('rail') is True and co.get('railOn') is True and co.get('onlyDay1') is True)
check('quickjs: 이동 바 km — 숙소→첫 장소 4.5 km · 오전→점심 1.2 km · 🚕 택시 부르기 · 🚇 대중교통',
      co.get('moveBar') is True and co.get('taxiGo') is True and co.get('transit') is True)
check('quickjs: ⭐ 4.8 / 4.5 별점 배지 + ⭐ 구글 리뷰 링크', co.get('rate') is True and co.get('review') is True)
check('quickjs: 하루 끝 🏨 시암 호텔 복귀 · 예상 도착 21:30 · 숙소까지 2.4 km · 🚕 택시로 숙소 가기 / 🚇 / 🌙 막차',
      co.get('retCard') is True, str(co.get('retCard')))
check('quickjs: 요약 — 📊 오늘 약 15.3 km · 09:30 ~ 21:30 · 12시간 + 🧳 전체 여행 총 이동 약 29.5 km',
      co.get('summary') is True, str(co.get('summary')))
check('quickjs: 하루 전체 동선 URL origin=숙소 주소(123 Sukhumvit Rd, Bangkok) · waypoints 포함',
      co.get('dayMap') is True)
check('quickjs: 각 일정 ✕ 삭제 버튼 5개 · ➕ 장소 추가 토글 · ✅ 1일차 저장 · 🔄 이 날만 다시 짜기',
      co.get('delBtns') == 5 and co.get('addToggle') is True and co.get('saveBtn') is True and co.get('redoBtn') is True,
      str(co.get('delBtns')))
check('quickjs: 2일차 탭 → 오른쪽에 2일차만(왓 루앙) · 복귀 1.1 km · 요약 10.1 km / 전체 25.4 km',
      co.get('day2Only') is True and co.get('day2ret') is True and co.get('day2sum') is True)
check('quickjs: ✅ 2일차 저장 → 레일 ✓ 배지 · "✓ 2일차 저장됨 · 해제" · localStorage saved=true', co.get('savedUI') is True and co.get('lsSaved') is True)
check('quickjs: 저장된 일차 다시 짜기 → 잠금 안내(c231DayLocked)', co.get('lockedToast') is True)

CS3 = r'''
var __out = {};
/* --- 2일차 저장 해제 → ✕ 삭제 · ➕ 추가 · 재계산 --- */
window.jb215.onToolClick({ target:{ getAttribute:function(k){ return k === 'data-v215-act' ? 'v229CourseSaveDay' : null; } } });
/* 2일차(index 1)의 3번째 일정(afternoon · index 2) 삭제 */
window.jb215.onToolClick({ target:{ getAttribute:function(k){ return k === 'data-v229-del' ? '1:2' : null; } } });
var d2 = JSON.parse(__store['jb229_course_v1'] || '{}').days[1];
__out.afterDel = d2.stops.length === 4 && d2.stops[2].name === '짐 톰슨 하우스' ? true : (d2.stops.length === 4 && d2.stops[2].slot === 'dinner');
var c4 = v229CourseResultHtml(v229CourseGet());
/* 삭제로 2일차 거리 1.8+0.9+1.3+2.8+1.1 = 7.9 km, 전체 = 15.3 + 7.9 = 23.2 km */
__out.sumAfterDel = c4.indexOf('📊 오늘 약 7.9 km') >= 0 && c4.indexOf('🧳 전체 여행 총 이동 약 23.2 km') >= 0;
/* ➕ 추가: 접이식 열기 → 이름 입력 + 오전 선택 → 추가 */
window.jb215.onToolClick({ target:{ getAttribute:function(k){ return k === 'data-v215-act' ? 'v229CourseAddToggle' : null; } } });
var c5 = v229CourseResultHtml(v229CourseGet());
__out.addOpen = c5.indexOf('id="v229CourseAddName"') >= 0 && c5.indexOf('id="v229CourseAddSlot"') >= 0 && c5.indexOf('data-v215-act="v229CourseAddConfirm"') >= 0;
__el('v229CourseAddName').value = '방콕 국립 박물관';
__el('v229CourseAddSlot').value = 'afternoon';
window.jb215.onToolClick({ target:{ getAttribute:function(k){ return k === 'data-v215-act' ? 'v229CourseAddConfirm' : null; } } });
var d2b = JSON.parse(__store['jb229_course_v1'] || '{}').days[1];
__out.added = d2b.stops.length === 5 && d2b.stops.some(function(s){ return s.name === '방콕 국립 박물관' && s.slot === 'afternoon'; });
__out.addToast = __toasts.indexOf('➕ 장소를 추가했어요 · 방콕 국립 박물관') >= 0;
var c6 = v229CourseResultHtml(v229CourseGet());
__out.addedUi = c6.indexOf('방콕 국립 박물관') >= 0;
__out.sumAfterAdd = c6.indexOf('📊 오늘 약 7.9 km') >= 0;
/* 저장 안 된 2일차만 다시 짜기 → AI 호출로 2일차만 교체, 1일차 보존 */
var REDO = JSON.stringify({ day:2, title:'새 2일차', area:'촌부리', returnKm:2.0, stops:[
  { slot:'morning', time:'09:30~11:30', name:'새 아침 장소', distKm:3.0, rating:'4.5', desc:'x', tip:'y' },
  { slot:'lunch', time:'12:00~13:30', distKm:1.0, options:[ { name:'새 점심집', menu:'m', rating:'4.4', distKm:0.5 } ] },
  { slot:'afternoon', time:'14:00~17:00', name:'새 오후 장소', distKm:2.0, rating:'4.6', desc:'x' },
  { slot:'dinner', time:'18:00~19:30', distKm:1.0, options:[ { name:'새 저녁집', menu:'d', rating:'4.7', distKm:0.6 } ] },
  { slot:'night', time:'20:00~21:30', name:'새 밤 장소', distKm:2.0, rating:'4.2', desc:'x' } ] });
__aiQueue.length = 0; __aiQueue.push('```json\n' + REDO + '\n```');
window.jb215.onToolClick({ target:{ getAttribute:function(k){ return k === 'data-v215-act' ? 'v229CourseRedoDay' : null; } } });
JSON.stringify(__out);
'''
try:
    co3 = json.loads(ctx2.eval(CS3))
except Exception as e:
    check('quickjs 코스 3단계 실행', False, str(e)[:300])
    co3 = {}
flush(ctx2)
CS4 = r'''
var __out = {};
var cur = JSON.parse(__store['jb229_course_v1'] || '{}');
__out.redoDay2 = cur.days && cur.days[1] && cur.days[1].title === '새 2일차' && cur.days[1].stops[0].name === '새 아침 장소';
__out.keepDay1 = cur.days && cur.days[0] && cur.days[0].stops[0].name === '왓 아룬' && cur.days[0].title === '올드시티';
__out.redoSum = v229CourseResultHtml(v229CourseGet()).indexOf('📊 오늘 약 11 km') >= 0;
/* 저장된 1일차 보존 확인: 1일차 저장 후 전체 다시 짜기 */
window.jb215.onToolClick({ target:{ getAttribute:function(k){ return k === 'data-v229-day' ? '0' : null; } } });
window.jb215.onToolClick({ target:{ getAttribute:function(k){ return k === 'data-v215-act' ? 'v229CourseSaveDay' : null; } } });
var NEWC = JSON.stringify({ title:'방콕 힐링 여행', days:[
  { day:1, title:'완전히 새 1일차', stops:[ { slot:'morning', time:'09:30~11:30', name:'새 1일차 장소', distKm:1, rating:'4.1' } ] },
  { day:2, title:'완전히 새 2일차', stops:[ { slot:'morning', time:'09:30~11:30', name:'새 2일차 장소', distKm:1, rating:'4.1' } ] } ] });
__aiQueue.length = 0; __aiQueue.push('```json\n' + NEWC + '\n```');
__el('v229CourseMod').value = '비 와서 실내 위주로';
__el('v229CourseIn').value = window.jb215.v229.courseText();
window.jb215.v229.courseGo(true);
JSON.stringify(__out);
'''
try:
    co4 = json.loads(ctx2.eval(CS4))
except Exception as e:
    check('quickjs 코스 4단계 실행', False, str(e)[:300])
    co4 = {}
flush(ctx2)
CS5 = r'''
var __out = {};
var cur = JSON.parse(__store['jb229_course_v1'] || '{}');
__out.savedDay1Kept = cur.days && cur.days[0] && cur.days[0].saved === true && cur.days[0].stops[0].name === '왓 아룬';
__out.unsavedDay2New = cur.days && cur.days[1] && cur.days[1].stops[0].name === '새 2일차 장소';
JSON.stringify(__out);
'''
try:
    co5 = json.loads(ctx2.eval(CS5))
except Exception as e:
    co5 = {}
    check('quickjs 코스 5단계 실행', False, str(e)[:200])
co.update(co3); co.update(co4); co.update(co5)

check('quickjs: ✕ 삭제 → 2일차 일정 4개 · 요약 7.9 km · 전체 23.2 km 즉시 재계산',
      co.get('afterDel') is True and co.get('sumAfterDel') is True)
check('quickjs: ➕ 이 날에 장소 추가 — 접이식 열림 · afternoon 에 추가 · 토스트 · 요약은 거리 없는 장소 추가라 그대로',
      co.get('addOpen') is True and co.get('added') is True and co.get('addToast') is True and co.get('addedUi') is True and co.get('sumAfterAdd') is True)
check('quickjs: 🔄 이 날만 다시 짜기 → 2일차만 교체(새 아침 장소) · 1일차(왓 아룬) 그대로 보존 · 요약 11 km',
      co.get('redoDay2') is True and co.get('keepDay1') is True and co.get('redoSum') is True)
check('quickjs: 전체 다시 짜기에서도 ✅ 저장한 1일차는 그대로 · 저장 안 된 2일차만 새로', co.get('savedDay1Kept') is True and co.get('unsavedDay2New') is True)

# ======================================================================
print('\n[⑨ 🎥 라이브 🛍️ AI 쇼핑 — 링크 카드가 사라지지 않게 폴백 + 기본 펼침]')
# ======================================================================
TAKE = func_src(html, 'v217LiveTake')
CARDH = func_src(html, 'v217LiveCardHtml')
check('v217LiveTake — JSON 아님/product·query 빈 값 → clean 첫 문장(v217LiveKeyword) 또는 직전 질문(window.__jb217LastQ)으로 폴백 객체',
      'function v217LiveKeyword(clean){' in html and 'v217LiveKeyword(clean)' in TAKE
      and 'window.__jb217LastQ' in TAKE and "if(!d.product) d.product = ex;" in TAKE and "if(!d.query) d.query = ex;" in TAKE)
check('v217LiveTake — 🛍️ shop 모드는 V217_LIVE.linksOpen = true 기본 펼침 (price 는 기존대로 접힘)',
      'V217_LIVE.linksOpen = (mode === \'shop\');' in TAKE and 'linksOpen = false' not in TAKE)
check('askAi — 라이브 질문을 window.__jb217LastQ 에 기억', "window.__jb217LastQ = String(q)" in html)
check('v217LiveCardHtml — 쇼핑 모드는 verdict 없어도 links(쿠팡·네이버·구글·현지몰) 렌더',
      'if(d.query && (mode === \'shop\' || d.hasVerdict)){' in CARDH and "v217LinksHtml(d.query)" in CARDH)

SH1 = r'''
var __out = {};
var __els = {};
function __mkEl(id){ return { id:id, style:{}, _l:{}, _attrs:{}, hidden:false, innerHTML:'', textContent:'', value:'', classList:{ add:function(){}, remove:function(){}, toggle:function(){}, contains:function(){ return false; } }, setAttribute:function(k,v){ this._attrs[k]=String(v); }, getAttribute:function(k){ return this._attrs[k]!=null?this._attrs[k]:null; }, addEventListener:function(){}, querySelector:function(){ return null; }, querySelectorAll:function(){ return []; }, getBoundingClientRect:function(){ return {left:0,top:0,width:300,height:300}; }, scrollIntoView:function(){} }; }
function __el(id){ if(!__els[id]) __els[id]=__mkEl(id); return __els[id]; }
var document = { getElementById:function(id){ return __el(id); }, body:{ classList:{ add:function(){}, remove:function(){}, toggle:function(){}, contains:function(){ return false; } } }, documentElement:{ clientWidth:400, clientHeight:800 }, addEventListener:function(){}, querySelectorAll:function(){ return []; } };
var window = { innerWidth:400, innerHeight:800, addEventListener:function(){}, open:function(){ return true; } };
var localStorage = { getItem:function(){ return null; }, setItem:function(){}, removeItem:function(){} };
var navigator = { vibrate:function(){}, clipboard:{ writeText:function(){ return {then:function(){}}; } }, geolocation:{ getCurrentPosition:function(){} } };
var location = { href:'' };
var __tm = 0;
function setTimeout(fn, ms){ return ++__tm; }
function clearTimeout(id){}
function setInterval(fn, ms){ return ++__tm; }
function clearInterval(id){}
function toast(){}
var uiLang = 'ko';
function v160UiLang(){ return uiLang; }
function v160T(k, d){ return d == null ? k : d; }
function sosHere(){ return 'TH'; }
function v163WxGeoName(l, o, cb){ cb('Bangkok'); }
function taxiHere(){ return 'TH'; }
var AND = { openExternalUrl:function(){ return true; } };
var JB136 = { fxConvert:function(){ return null; }, fxMoney:function(n){ return String(n); }, FX_FALLBACK:{} };
window.jbFx = { home:function(){ return 'KRW'; }, local:function(){ return 'THB'; }, rates:function(){ return { THB:38, KRW:1 }; }, manual:function(){ return null; } };
var HUB_PLUGS = { TH:{v:220,hz:50,types:'A/B/C/O',verdict:'ok'} };
''' + V215_JS + r'''
var __out = {};
window.jb215.liveMode('shop');
var clean1 = 'This looks like a great sunscreen for oily skin. It costs about 350 baht.';
var r1 = window.jb217.liveTake(clean1, clean1);
var h1 = __els['v217LiveCard'].innerHTML;
__out.plainCardShown = __els['v217LiveCard'].hidden === false;
__out.plainText = r1 && r1.text;
__out.plainProduct = h1.indexOf('sunscreen') >= 0;
__out.plainLinksOpen = h1.indexOf('aria-expanded="true"') >= 0 && h1.indexOf('v217mall') >= 0 && h1.indexOf('v217links') >= 0;
/* 직전 유저 질문 폴백: clean 이 비어 있을 때 */
window.__jb217LastQ = '선크림 SPF50';
window.jb217.liveTake('{"text":""}', '');
var h2 = __els['v217LiveCard'].innerHTML;
__out.qFallback = h2.indexOf('선크림 SPF50') >= 0 && h2.indexOf('v217mall') >= 0 && h2.indexOf(encodeURIComponent('선크림 SPF50')) >= 0;
/* JSON 에 product 가 있어도 verdict 가 없으면 이제 링크가 보인다 */
window.jb217.liveTake(JSON.stringify({ product:'보조배터리', text:'가성비 좋아요.' }), '가성비 좋아요.');
var h3 = __els['v217LiveCard'].innerHTML;
__out.noVerdictLinks = h3.indexOf('v217mall') >= 0 && h3.indexOf('v217badge') < 0;
JSON.stringify(__out);
'''
ctx3 = quickjs.Context()
try:
    so = json.loads(ctx3.eval(SH1))
except Exception as e:
    so = {}
    check('quickjs v231 쇼핑 폴백 실행', False, str(e)[:250])
check('quickjs: JSON 아닌 쇼핑 답도 첫 문장에서 상품명을 뽑아 카드+쇼핑몰 링크 표시 (기본 펼침)',
      so.get('plainCardShown') is True and so.get('plainProduct') is True and so.get('plainLinksOpen') is True
      and 'sunscreen' in (so.get('plainText') or ''), str(so.get('plainProduct')))
check('quickjs: clean 이 비면 직전 유저 질문(__jb217LastQ)을 검색어로 폴백 → 링크 카드 유지', so.get('qFallback') is True)
check('quickjs: verdict 없는 쇼핑 JSON 도 링크 카드 표시 (신호등 배지 없음)', so.get('noVerdictLinks') is True)

# ======================================================================
print('\n%d개 검사 · 실패 %d개' % (checks[0], len(fails)))
if fails:
    print('실패:', ', '.join(fails))
    sys.exit(1)
print('v231 모든 검사 통과 ✅')
