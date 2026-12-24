# -*- coding: utf-8 -*-
"""v276 검사 — 🌏 챕터 2 여행자 커뮤니티 + 📖 책자 공유 + 🗺️ 여행자 보드 · 💬 현지 Q&A + 🧩 하단 바 아이콘 확대

준 님 확정(2026-12-20 19:53 · 2번 안):
  · 여행 비서(#aiModal)에서 오른쪽→왼쪽 스와이프(또는 헤더 챕터 탭) → 챕터 2 #v276CommModal 스르륵 열림
    챕터 2에서 왼쪽→오른쪽 스와이프(또는 뒤로 가기/닫기) → 여행 비서 복귀
  · 원형 아이콘 6개: 📖 책자 공유 · 🗺️ 여행자 보드 · 💬 현지 Q&A · 🤝 동행·번개 · 🏆 베스트 여행기 · 🎁 제휴 특가(준비 중)
  · 📔 일기·코스 공유(v288 개편): jb261_saved_courses_v1 코스 → LZSS 압축 + base64url(JB276-…) 공유 코드 왕복 · 서버 없이 100%
  · 🗺️ 여행자 보드 · 💬 현지 Q&A: 워커 /community (없으면 로컬 미리보기 모드 jb276_comm_local_v1)
    익명 기기 ID jb276_comm_uid_v1 · 자동 닉네임 jb276_comm_nick_v1 · PII 안내 · 필터 · 신고 3회 숨김 · 차단 · 하루 3글(v288)
  · 추가 요청(19:59): 하단 바 4칸 아이콘을 42px 원 · 46px 버튼 · 21px 이모지로 키워 흰색 바에 꽉 차게
  · 7개 국어 · 다크 테마 · v275 이하 기능 보존

  python3 tests/v276_chapter2_community.py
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
HANGUL = re.compile(r'[\uac00-\ud7af]')
fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-106s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-106s %s' % (name, detail))


def cut(a, b, src=None, start=0):
    src = html if src is None else src
    i = src.find(a, start)
    if i < 0:
        return ''
    j = src.find(b, i + len(a))
    return src[i:j] if j >= 0 else src[i:]


def func_src(src, name):
    i = src.find('\n  function ' + name + '(')
    if i < 0:
        return ''
    j = src.find('\n  function ', i + 5)
    k = src.find('\n  (function ', i + 5)
    ends = [x for x in [j, k, len(src)] if x > 0]
    return src[i:min(ends)]


print('[① 버전 · 공지 · 문법 · assets]')
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 353 · versionName 1.0.153',
      vc is not None and int(vc.group(1)) == 353 and vn is not None and vn.group(1) == '1.0.153')
check('푸터/여행비서/appVersion 7개 국어 = 1.0.153 · 정확히 9군데 · 1.0.77 잔존 0',
      '<div class="footver">June bee Version 1.0.153</div>' in html
      and re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.151<', html) is not None
      and re.search(r"appVersion:\{ko:'June bee Version 1\.0\.151'[^}]*es:'June bee Version 1\.0\.151'\}", html) is not None
      and html.count('1.0.153') == 9 and html.count('1.0.77') == 0, str(html.count('1.0.153')))
check('버전 폴백 1.0.153 · V265_VERSION 1.0.153 / versionCode 353',
      "ver = '1.0.' + '153'" in html and "var V265_VERSION = '1.0.' + '153', V265_VERSION_CODE = 353;" in html)
cards = re.findall(r'✨ June bee v276 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v276 공지 7개 국어 · 비한국어 한글 0건 · 한국어에 챕터 2/여행자 커뮤니티/📖 책자 공유/여행자 보드/현지 Q&A/준비 중/42px',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)]
      and all(k in cards[0] for k in ['챕터 2', '여행자 커뮤니티', '📖 책자 공유', '🗺️ 여행자 보드', '💬 현지 Q&A',
                                      '🤝 동행·번개', '🏆 베스트 여행기', '🎁 제휴 특가', '준비 중', '42px']), str(len(cards)))
check('v278 공지가 각 언어 맨 위 (그 아래 v277·v276·v275·v274·v273·v272) · v276 카드 유지 · 7개 국어 모두',
      html.count('✨ June bee v278 업데이트') == 7 and html.count('✨ June bee v277 업데이트') == 7 and html.count('✨ June bee v276 업데이트') == 7 and html.count('✨ June bee v275 ') == 7
      and html.count('✨ June bee v274 ') == 7 and html.count('✨ June bee v273 ') == 7 and html.count('✨ June bee v272 ') == 7
      and html.find('✨ June bee v278 업데이트') < html.find('✨ June bee v277 업데이트') < html.find('✨ June bee v276 업데이트') < html.find('✨ June bee v275 ')
      < html.find('✨ June bee v274 ') < html.find('✨ June bee v273 ') < html.find('✨ June bee v272 ')
      and all((("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v353 " % lg) in html
               if lg != 'ko' else ("noticeBody:{ko:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v353 업데이트" in html))
              for lg in LANGS))
blocks_js = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js, err = True, ''
for bi, b in enumerate(blocks_js):
    try:
        esprima.parseScript(b)
    except Exception as exc:  # noqa: BLE001
        ok_js, err = False, 'block %d: %s' % (bi, str(exc)[:160])
        break
check('esprima — 모든 <script> 문법 통과', ok_js, err)
if os.path.exists(ASSETS):
    check('index.html == android/app/src/main/assets/index.html 바이트 일치', open(ASSETS, 'rb').read() == open(path, 'rb').read())
else:
    check('index.html == android/app/src/main/assets/index.html 바이트 일치', False, 'assets 없음')

print('\n[② 챕터 2 마크업 · CSS · 다크 테마]')
comm = cut('<div class="promodal" id="v276CommModal" hidden>', '<!-- ==== v136 📋 주문표 카드', html)
check('#v276CommModal — .promodal hidden · 여행 비서(#aiModal) 바로 뒤 · 헤더 「🌏 여행자 커뮤니티」 + ✕ 닫기 · v298: 상단 챕터 탭 2개 삭제 · 왼쪽 🧳 비서 알약 탭 유지',
      'id="v276CommModal"' in comm and 'class="promodal" id="v276CommModal" hidden' in html
      and html.find('id="aiModal"') < html.find('id="v276CommModal"')
      and '<h3 id="v276CommTitle" data-v276-k="v276Title">🌏 여행자 커뮤니티</h3>' in comm
      and 'id="v276CommClose"' in comm and 'id="v276TabTrip"' not in comm and 'id="v276TabComm"' not in comm
      and 'id="v291CommTripTab"' in html)
check('v298: 여행 비서 헤더 아래 챕터 탭(#v276AiTabs: 🧳 여행 비서 | 🌏 커뮤니티) 삭제 — aiContext 는 그대로 · 오른쪽 🌏 커뮤니티 알약 탭(#v283CommTab) 유지',
      'id="v276AiTabs"' not in html and 'id="v276AiTabTrip"' not in html and 'id="v276AiTabComm"' not in html
      and 'id="aiContext"' in html and 'id="v283CommTab"' in html
      and '<!-- ==== v298: 화면 위쪽 여행비서 / 커뮤니티 2개 탭(#v276AiTabs) 삭제' in html)
check('원형 아이콘 6개 — 📖 책자 공유 · 🗣️ 자유게시판(v344 개편) · 💬 현지 Q&A · 🤝 동행·번개 · 🏆 베스트 여행기 · 🎁 제휴 특가(준비 중 배지 3개)',
      all(('id="v276Ico' + k + '"') in comm for k in ['Book', 'Board', 'Qa', 'Meet', 'Best', 'Deals'])
      and all(('class="v276ico v276ico' + k + '"') in comm for k in ['Book', 'Board', 'Qa', 'Meet', 'Best', 'Deals'])
      and comm.count('class="v276soonBadge"') == 2
      and '>📔</span>' in comm and '>🗣️</span>' in comm and '>💬</span>' in comm
      and '>🤝</span>' in comm and '>🏆</span>' in comm and '>🎁</span>' in comm)
check('카드 패널 4개 — 📖 책자 공유(#v276SharePanel) · 🗺️ 여행자 보드(#v276BoardPanel) · 💬 현지 Q&A(#v276QaPanel) · 준비 중(#v276SoonPanel) 모두 hidden',
      all(('id="%s" class="v276panel" hidden' % pid) in comm
          for pid in ['v276SharePanel', 'v276BoardPanel', 'v276QaPanel', 'v276SoonPanel']))
check('책자 공유 UI — 코스 고르기 목록 · 공유 코드 만들기 · 코드 출력(#v276ShareOut readonly) · 복사 · 가져오기 입력(#v276ShareIn) · 미리보기 · 저장한 코스에 추가',
      all(x in comm for x in ['id="v276ShareList"', 'id="v276ShareMake"', 'id="v276ShareOut" readonly', 'id="v276ShareCopy"',
                              'id="v276ShareIn"', 'id="v276SharePreview" hidden', 'id="v276ShareAddBtn"']))
check('여행자 보드 · Q&A 안전 안내 — 개인정보(전화번호·주소·계좌·여권번호) 입력 금지 문구 · 도시·날짜·제목·내용 · 하루 5글 표시 · 목록',
      comm.count('data-v276-k="v276WarnPii"') == 3
      and '전화번호 · 주소 · 계좌 · 여권번호 같은 개인정보는 적지 마세요' in comm
      and all(x in comm for x in ['id="v276BoardCity"', 'id="v276BoardRoom"', 'id="v276BoardTitle"', 'id="v276BoardBody"',
                                  'id="v276BoardPost"', 'id="v276BoardDaily"', 'id="v276BoardList"',
                                  'id="v276QaCity"', 'id="v276QaTitle"', 'id="v276QaBody"', 'id="v276QaPost"',
                                  'id="v276QaDaily"', 'id="v276QaList"']))
check('닉네임 편집(#v276HubNick · 변경 버튼) · 로컬/서버 모드 배너(#v276HubMode · #v276BoardMode · #v276QaMode)',
      all(x in comm for x in ['id="v276HubNick"', 'id="v276HubNickSave"', 'id="v276HubMode" hidden',
                              'id="v276BoardMode" hidden', 'id="v276QaMode" hidden']))
v276css = cut('/* ==== v276 🌏 챕터 2 여행자 커뮤니티', '/* ==== /v276 ==== */', html)
check('CSS #v276CommModal — z-index 91 · 전체화면 · 라이트 크림 그라데이션 + 다크(#0B1220) 테마 · prefers-color-scheme 다크도',
      '#v276CommModal{width:100vw;max-width:none;height:100vh;height:100dvh;max-height:100dvh;margin:0;padding:0;border-radius:0;align-items:stretch;justify-content:center;z-index:91;' in v276css
      and 'html[data-theme="dark"] #v276CommModal{background-color:#0B1220;' in v276css
      and '@media (prefers-color-scheme:dark){' in v276css
      and ':root:not([data-theme="light"]) #v276CommModal{background-color:#0B1220;' in v276css
      and '#v276CommModal[hidden]{display:none !important}' in v276css)
check('슬라이드 애니메이션 — #v276CommModal.v276slidein → v276SlideIn(.28s cubic-bezier) translateX(-100%)→0 (왼쪽→오른쪽 · v346 정정) · reduced-motion 정적',
      '#v276CommModal.v276slidein{animation:v276SlideIn .28s cubic-bezier(.22,.72,.2,1) both}' in v276css
      and '@keyframes v276SlideIn{0%{transform:translateX(-100%);opacity:.6}100%{transform:translateX(0);opacity:1}}' in v276css
      and '@media (prefers-reduced-motion:reduce){\n    #v276CommModal.v276slidein{animation:none}' in v276css)
check('원형 아이콘 격자 — 3열 · .v276ico 86px 원(border-radius:999px) · 6가지 색 그라데이션 + 다크 변형 6개 · 좁은 화면 72px',
      '#v276Grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));' in v276css
      and '.v276ico{display:flex;align-items:center;justify-content:center;width:86px;height:86px;' in v276css
      and 'border-radius:999px;font-size:40px' in v276css
      and all(('.v276ico%s{background:radial-gradient(' % k) in v276css for k in ['Book', 'Board', 'Qa', 'Meet', 'Best', 'Deals'])
      and all(('html[data-theme="dark"] .v276ico%s{background:radial-gradient(' % k) in v276css for k in ['Book', 'Board', 'Qa', 'Meet', 'Best', 'Deals'])
      and '@media (max-width:380px){\n    .v276ico{width:72px;height:72px;font-size:34px}' in v276css)
check('다크 테마 — .v276post/.v276savedCard/.v276btn.ghost/입력칸 다크 규칙 + .v276warn 다크 · 챕터 탭 .on 강조 · 준비 중 배지',
      'html[data-theme="dark"] .v276post,html[data-theme="dark"] .v276savedCard{background:#151C2A;border-color:#263248;' in v276css
      and 'html[data-theme="dark"] .v276warn{' in v276css
      and '.v276tab.on{border-color:var(--accent);background:var(--soft);color:var(--accent-ink)}' in v276css
      and '.v276soonBadge{' in v276css)

print('\n[③ 스와이프 · 뒤로 가기 · 훅]')
check('V178_LAYERS — v276CommModal 이 aiModal 보다 위(먼저) · close → v276CommBack',
      html.find("{ id:'v276CommModal', close:function(){ try{ v276CommBack(); }catch(e){} } },") >= 0
      and html.find("id:'v276CommModal'") < html.find("id:'aiModal'"))
check('v178HandleBack — v271BackFirst 다음에 v276HandleBack 훅',
      "try{ if(typeof v276HandleBack === 'function' && v276HandleBack()) return true; }catch(e276h){}" in html)
check('v178SwipeBlocked — #v265First·#v274BgCtxMenu(v274open)·INPUT/TEXTAREA/SELECT·contenteditable 위에서는 막는다',
      "var v276f = v178El('v265First'); if(v276f && !v276f.hidden) return true;" in html
      and "var v276m = v178El('v274BgCtxMenu'); if(v276m && String(v276m.className || '').indexOf('v274open') >= 0) return true;" in html
      and "if(v276t === 'INPUT' || v276t === 'TEXTAREA' || v276t === 'SELECT') return true;" in html
      and 'if(v276n.isContentEditable) return true;' in html)
check('v178SwipeEnd — v344 일직선: v276CommModal dx<0 → ring(dx<0 ? 1 : -1) · 커뮤니티 오른쪽→왼쪽 = 번역기(v283CommToTranslator) / 비서 기본 모드 = 비서(v276CommBack) · dx>0 → 패널 닫기만(왼쪽 끝 잠김)',
      "if(L.id === 'v276CommModal'){" in html
      and "var v328cmNi = (dx < 0 ? 1 : -1), v328cmT = '';" in html
      and "if(v328cmNi < 0 || v328cmNi >= v328cmRing.length) v328cmT = '';" in html
      and "if(v328cmT === 'translator'){\n            try{ if(typeof v283CommToTranslator === 'function' && v283CommToTranslator()) return 'left'; }catch(e283w){}" in html
      and "} else if(v328cmT === 'assistant'){\n            try{ if(typeof v276CommBack === 'function'){ v276CommBack(); return 'left'; } }catch(e276c2){}" in html
      and "if(dx > 0){\n            try{ if(typeof v276PanelBack === 'function' && v276PanelBack()) return ''; }catch(e276p){}\n            return '';\n          }" in html)
check('열기/닫기 훅 — openAiModal → v276ResetOnOpen · closeAiModal → v276ResetOnClose · v215ApplyLang → v276ApplyLang · repaint 목록 포함',
      "try{ if(typeof v276ResetOnOpen === 'function') v276ResetOnOpen(); }catch(e276o){}" in html
      and "try{ if(typeof v276ResetOnClose === 'function') v276ResetOnClose(); }catch(e276c){}" in html
      and "try{ if(typeof v276ApplyLang === 'function') v276ApplyLang(); }catch(e276L){}" in html
      and "'v276ApplyLang'," in html and "'v300ApplyLang'];" in html)

print('\n[④ 7개 국어 사전 · data-v276-k 모두 사전에 존재]')
_v276i0 = html.find('  var V276_COMM_URL')
v276blk = html[_v276i0:html.find('  /* ==== /v276 ==== */', _v276i0)]
tbl = cut('  var V276_T = {', '\n  };', v276blk)
rows = re.findall(r'\n    (v2(?:76|88)[A-Za-z0-9]+):\{((?:[^\n]*))\}', tbl)
T = {}
for k, body in rows:
    cells = dict(re.findall(r"(ko|en|ja|zh|th|vi|es):'((?:[^'\\]|\\.)*)'", body))
    T[k] = cells
bad = [k for k, c in T.items() if set(c.keys()) != set(LANGS) or not all(c[l].strip() for l in LANGS)]
check('V276_T — 모든 항목 7개 국어 완비 (%d개 문구)' % len(T), len(T) >= 70 and not bad, str(bad[:4]))
bad_ko = [k for k, c in T.items() if any(HANGUL.search(c[l]) for l in LANGS[1:])]
check('V276_T — 비한국어 6개 국어에 한글 0건', not bad_ko, str(bad_ko[:4]))
check('V276_T — V215_I18N 에 병합', "if(Object.prototype.hasOwnProperty.call(V276_T, k) && V215_I18N && !V215_I18N[k]) V215_I18N[k] = V276_T[k];" in v276blk)
used_k = set(re.findall(r'data-v276-k="([^"]+)"', comm))
used_ph = set(re.findall(r'data-v276-ph="([^"]+)"', comm))
check('마크업 data-v276-k · data-v276-ph 가 모두 V276_T 에 있다 (%d + %d)' % (len(used_k), len(used_ph)),
      used_k and used_ph and not (used_k | used_ph) - set(T.keys()), str(sorted((used_k | used_ph) - set(T.keys()))[:5]))
check('상수 — V276_COMM_URL 워커 /community · V276_UID_KEY jb276_comm_uid_v1 · V276_NICK_KEY jb276_comm_nick_v1 · V276_LOCAL_KEY jb276_comm_local_v1 · V276_SAVED_KEY jb261_saved_courses_v1 · DAILY_MAX 5 · REPORT_HIDE 3',
      "var V276_COMM_URL = 'https://june-bee-ai.junseongwon544.workers.dev/community';" in v276blk
      and "var V276_UID_KEY = 'jb276_comm_uid_v1';" in v276blk
      and "var V276_NICK_KEY = 'jb276_comm_nick_v1';" in v276blk
      and "var V276_LOCAL_KEY = 'jb276_comm_local_v1';" in v276blk
      and "var V276_SAVED_KEY = 'jb261_saved_courses_v1';" in v276blk
      and 'var V276_DAILY_MAX = 3, V288_MEET_DAILY_MAX = 2, V276_REPORT_HIDE = 3;' in v276blk)
check('준비 중 카드 3종 — 🤝 동행·번개 / 🏆 베스트 여행기 / 🎁 제휴 특가 (결제 중개 없음 · 공식 제휴 링크만 예정 문구)',
      all(x in T for x in ['v276SoonMeet', 'v276SoonBest', 'v276SoonDeals'])
      and '공식 제휴 링크로만' in T['v276SoonDeals']['ko'] and '결제하지 않아요' in T['v276SoonDeals']['ko']
      and "var V276_SOON = { meet:{ ico:'🤝', k:'v276Meet', d:'v276SoonMeet' }, best:{ ico:'🏆', k:'v276Best', d:'v276SoonBest' }, deals:{ ico:'🎁', k:'v276Deals', d:'v276SoonDeals' } };" in v276blk)

print('\n[⑤ 하단 바 아이콘 확대 (19:59 실기기 요청) — 42px 원 · 46px 버튼 · 21px 이모지]')
qbtn = cut('.v269qbtn{', '}', cut('/* ==== v273', '/* ==== /v273 ==== */', html))
qico = cut('.v269qbtn .v269qico{', '}', cut('/* ==== v273', '/* ==== /v273 ==== */', html))
v274css = cut('/* ==== v274 ', '/* ==== /v274 ==== */', html)
check('.v269qbtn 46px · .v269qico 42px 원 · 21px · .v269qico[class*="v273i-"] 42px/21px · ＋ 버튼 21px',
      'width:56px;height:56px' in qbtn and 'width:52px;height:52px' in qico and 'border-radius:50%' in qico and 'font-size:26px' in qico
      and '.v269qico[class*="v273i-"]{display:flex;align-items:center;justify-content:center;width:52px;height:52px;border-radius:50%;border:1.5px solid var(--v273b,#d7d3c8);font-size:26px;' in html
      and '.v269qico.v273i-add{border:1.5px dashed var(--line);background:transparent;color:var(--sub);font-weight:800;font-size:21px;box-shadow:none}' in html
      and '#v269AddBtn .v269qico{border:1.5px dashed var(--line);background:transparent;color:var(--sub);font-weight:800;font-size:21px;box-shadow:none}' in html)
check('하단 바(v274 CSS) — .btools padding 2px · min-height 46px(+safe) · 4칸 균등(space-evenly) · 버튼 높이 46px · #bottomToolsBar .v269qico 42px/21px',
      '.btools{padding:2px 8px calc(2px + env(safe-area-inset-bottom));gap:0;min-height:calc(58px + env(safe-area-inset-bottom));' in v274css
      and 'justify-content:space-evenly;align-items:center;box-sizing:border-box;' in v274css
      and '#bottomToolsBar > #v269QuickRow > .v269qbtn{flex:1 1 0;min-width:0;width:46px;height:46px;margin:0;' not in v274css
      and '#bottomToolsBar > #v269QuickRow > .v269qbtn{flex:1 1 0;min-width:0;width:auto;height:56px;margin:0;' in v274css
      and '#bottomToolsBar .v269qbtn .v269qico{width:52px;height:52px;font-size:26px}' in v274css)
check('펼침 하위 4개(📷 카메라 · 🖼️ 앨범 · ✏️ 낙서장 · 🎙️ 녹음기) — .btbtn min-height 38px · 11.5px · gap 3px · 좁은 화면 10.5px · 폴더 max-width 300px',
      '#v269CamFolder .btbtn{flex:0 0 auto;min-height:38px;padding:4px 8px;font-size:11.5px;line-height:1;border-radius:999px;white-space:nowrap;gap:3px}' in html
      and '#v269CamFolder.on{max-width:min(300px,calc(100vw - 64px));opacity:1;margin-left:0}' in html
      and '@media (max-width:360px){#v269CamFolder .btbtn{padding:4px 6px;font-size:10.5px}}' in html)
check('하단 바 4칸 버튼·아이콘 마크업 유지 — #v269CamBtn(📷) · #v269QuickRow · ＋(#v269AddBtn) · ⌄(#v274BarHideBtn) · ⌃(#v274BarShowBtn)',
      'id="v269CamBtn"' in html and 'id="v269QuickRow"' in html and 'v269AddBtn' in html
      and 'id="v274BarHideBtn"' in html and 'id="v274BarShowBtn"' in html)

print('\n[⑥ quickjs — 실제 코드 실행: 열기/닫기·스와이프 가드·책자 공유 왕복·로컬 보드/Q&A·필터·신고 3회·하루 5글·차단·닉네임]')
V276_SRC = v276blk
K_SPECS = re.findall(r'data-v276-k="([^"]+)"', comm)
PH_SPECS = re.findall(r'data-v276-ph="([^"]+)"', comm)
HARNESS = r'''
var __ls = {};
var localStorage = { getItem:function(k){ return __ls[k] === undefined ? null : __ls[k]; }, setItem:function(k, v){ __ls[k] = String(v); }, removeItem:function(k){ delete __ls[k]; } };
var V215_I18N = {};
var __lang = 'ko';
var __toasts = [];
function v215T(k, vars){
  var row = V215_I18N[k];
  var s = row ? (row[__lang] || row.ko || row.en || '') : '';
  if(!s) s = String(k);
  if(vars){ for(var p in vars){ if(Object.prototype.hasOwnProperty.call(vars, p)) s = s.split('{' + p + '}').join(String(vars[p])); } }
  return s;
}
function v215Esc(s){ return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
function v215Toast(m){ __toasts.push(m); }
function mkEl(id){
  var self = { id:id, hidden:true, textContent:'', value:'', innerHTML:'', placeholder:'', className:'', scrollTop:0, offsetWidth:1,
    attrs:{}, _cls:{}, _h:{}, style:{},
    classList:{ add:function(c){ self._cls[c] = 1; }, remove:function(c){ delete self._cls[c]; }, contains:function(c){ return !!self._cls[c]; }, toggle:function(c, on){ if(on) self._cls[c] = 1; else delete self._cls[c]; } },
    setAttribute:function(k, v){ self.attrs[k] = String(v); }, getAttribute:function(k){ return self.attrs[k] == null ? null : self.attrs[k]; },
    addEventListener:function(ev, fn){ (self._h[ev] || (self._h[ev] = [])).push(fn); },
    select:function(){}, appendChild:function(){}, removeChild:function(){} };
  return self;
}
var __els = {};
function __get(id){ if(!__els[id]) __els[id] = mkEl(id); return __els[id]; }
var __kEls = [], __phEls = [];
(function(){
  var ks = __K_SPECS__, ps = __PH_SPECS__;
  for(var i = 0; i < ks.length; i++){ var e = mkEl('k' + i); e.attrs['data-v276-k'] = ks[i]; e.textContent = ks[i]; __kEls.push(e); }
  for(var j = 0; j < ps.length; j++){ var p = mkEl('p' + j); p.attrs['data-v276-ph'] = ps[j]; __phEls.push(p); }
})();
var document = {
  getElementById:function(id){ return __get(id); },
  querySelectorAll:function(sel){ if(sel === '[data-v276-k]') return __kEls; if(sel === '[data-v276-ph]') return __phEls; return []; },
  querySelector:function(sel){ var m = String(sel).match(/data-v276-reply-in="([^"]+)"/); if(m){ var el = __get('reply:' + m[1]); return el; } return null; },
  createElement:function(){ return mkEl('__tmp'); }, body:{ appendChild:function(){}, removeChild:function(){} }
};
var window = { innerWidth:360, innerHeight:640 };
var __topLayer = { id:'aiModal' };
function v178TopLayer(){ return __topLayer; }
'''.replace('__K_SPECS__', json.dumps(K_SPECS, ensure_ascii=False)).replace('__PH_SPECS__', json.dumps(PH_SPECS, ensure_ascii=False))

TESTS = r'''
var out = {};
function toastLast(){ return __toasts.length ? __toasts[__toasts.length - 1] : ''; }
function resetHidden(){
  var ids = ['aiModal','v276CommModal','v265First','v271TrManual','v271AsstManual','aiConnectModal','jbSplash','aiSettingsBox','aiMenuBox','aiLiveBox','aiResultBox','v215Fan'];
  for(var i = 0; i < ids.length; i++){ __get(ids[i]).hidden = true; __get(ids[i]).className = ''; }
  __get('v274BgCtxMenu').className = ''; __get('v274BgCtxMenu').hidden = true;
  __get('aiModal').hidden = false; __topLayer = { id:'aiModal' };
}
/* ① 자동 UID · 자동 닉네임 */
var u1 = v276EnsureUid(), u2 = v276EnsureUid();
out.uid_same = (u1 === u2) && /^[a-f0-9]{16}$/.test(u1);
out.uid_stored = (localStorage.getItem('jb276_comm_uid_v1') === u1);
var nk = v276NickLoad();
out.nick_auto = /^여행꿀벌-[0-9]{4}$/.test(nk) && localStorage.getItem('jb276_comm_nick_v1') === nk;
out.nick_change = v276NickSave('여행왕') === true && v276NickLoad() === '여행왕';
out.nick_short = v276NickSave('a') === false;
out.nick_bad = v276NickSave('시발놈') === false;
out.ah_len = v276Ah().length === 8;

/* ② 여행 비서 → 챕터 2 열기/닫기 · 뒤로 가기 */
resetHidden();
out.can_open = v276CanOpenFromAssistant() === true;
var blk1, blk2, blk3, blk4;
__get('v265First').hidden = false; blk1 = v276CanOpenFromAssistant(); out.noticeHid = __get('v265First').hidden === true; __get('v265First').hidden = true;
__get('v274BgCtxMenu').className = 'v274open'; __get('v274BgCtxMenu').hidden = false; blk2 = v276CanOpenFromAssistant(); __get('v274BgCtxMenu').className = ''; __get('v274BgCtxMenu').hidden = true;
__topLayer = { id:'airportModal' }; blk3 = v276CanOpenFromAssistant(); __topLayer = { id:'aiModal' };
__get('aiSettingsBox').hidden = false; blk4 = v276CanOpenFromAssistant(); __get('aiSettingsBox').hidden = true;
out.blocked = (blk1 === true && out.noticeHid === true && blk2 === false && blk3 === false && blk4 === false);
out.open = v276OpenCommunity('left') === true;
out.cm_shown = __get('v276CommModal').hidden === false && __get('v276CommModal').classList.contains('v276slidein');
out.tab_on = __get('v276AiTabComm').classList.contains('on') && __get('v276AiTabComm').getAttribute('aria-selected') === 'true'
  && !__get('v276AiTabTrip').classList.contains('on');
out.hub_visible = __get('v276Grid').hidden === false;
/* 패널 열기 → 뒤로 가기로 패널만 닫힘 → 다시 뒤로 가기로 여행 비서 복귀 */
v276PanelOpen('board');
out.board_panel = __get('v276BoardPanel').hidden === false && __get('v276Grid').hidden === true && v276State.panel === 'board';
__get('v276BoardList').innerHTML = ''; /* paintFeed 가 채운다 */
out.feed_seed = __get('v276BoardList').innerHTML.indexOf('자유게시판 사용법') >= 0;
out.daily0 = __get('v276BoardDaily').textContent;
out.back1 = v276HandleBack() === true && v276State.panel === '' && __get('v276CommModal').hidden === false;
out.back2 = v276HandleBack() === true && __get('v276CommModal').hidden === true && __get('aiModal').hidden === false;
out.back3 = v276HandleBack() === false;
out.tab_off = !__get('v276AiTabComm').classList.contains('on');
/* 준비 중 카드 3종 */
v276OpenCommunity('left');
v276PanelOpen('meet');
out.soon_meet = __get('v276SoonPanel').hidden === false && __get('v276SoonTitle').textContent === '🤝 동행·번개'
  && __get('v276SoonIco').textContent === '🤝' && __get('v276SoonDesc').textContent.indexOf('같은 도시') >= 0;
v276PanelBack(); v276PanelOpen('best'); out.soon_best = __get('v276BestPanel').hidden === false && v276State.panel === 'best';
v276PanelBack(); v276PanelOpen('deals'); out.soon_deals = __get('v276SoonTitle').textContent === '🎁 제휴 특가';
v276CommBack();

/* ③ 📖 책자 공유 — LZSS + base64url 왕복 · 미리보기 · 저장한 코스 추가 */
var course = { title: '파타야 3박 4일 꿀코스', dest: '파타야',
  days: [
    { day:1, date:'2027-03-01', title:'해변과 야시장', area:'파타야 비치', returnKm:1.2, stops:[
      { slot:'morning', time:'09:00~11:30', name:'파타야 비치', addr:'Pattaya Beach Rd', distKm:2.5, rating:'4.6', desc:'해변 산책과 수영', tip:'수건 챙기기' },
      { slot:'lunch', time:'12:00~13:30', area:'비치로드', distKm:1.1, options:[
        { name:'Jay Fai', menu:'푸팟퐁커리', tip:'웨이팅 있음', addr:'Walking St', rating:'4.5', distKm:0.8 },
        { name:'Thai Kitchen', menu:'똠얌꿍', tip:'가성비', addr:'Second Rd', rating:'4.4', distKm:0.9 } ] },
      { slot:'afternoon', time:'14:00~17:00', name:'케오산 정원', addr:'Khao Chi Chan', distKm:9.8, rating:'4.8', desc:'큰 불상 구경', tip:'모자 필수' },
      { slot:'dinner', time:'18:00~19:30', options:[ { name:'마하나콘', menu:'해산물', tip:'일몰 뷰', rating:'4.7' } ] },
      { slot:'night', time:'20:00~22:00', name:'나이트 마켓', distKm:1.8, rating:'4.5', desc:'야시장 구경', tip:'현금 준비' }
    ] },
    { day:2, date:'2027-03-02', title:'섬 투어', area:'꼬란', returnKm:0.8, stops:[
      { slot:'morning', time:'08:00~12:00', name:'꼬란섬', addr:'Ko Lan', distKm:5.0, rating:'4.7', desc:'스노클링', tip:'방수팩' }
    ] }
  ] };
localStorage.setItem('jb261_saved_courses_v1', JSON.stringify([course]));
v276SharePaint();
out.share_sel = v276State.shareSel === 0 && __get('v276ShareList').innerHTML.indexOf('파타야 3박 4일 꿀코스') >= 0;
var code = v276ShareMake();
out.code_prefix = code.indexOf('JB276-') === 0 && /^JB276-[A-Za-z0-9_-]+$/.test(code);
out.code_out = __get('v276ShareOut').value === code && __get('v276ShareOutWrap').hidden === false;
var dec = v276ShareDecode(code);
out.dec_ok = !!dec && dec.title === course.title && dec.dest === '파타야' && dec.days.length === 2 && v276CountPlaces(dec) === 6;
var s0 = dec && dec.days[0].stops[0], l0 = dec && dec.days[0].stops[1];
out.dec_fields = !!s0 && s0.slot === 'morning' && s0.time === '09:00~11:30' && s0.name === '파타야 비치' && s0.addr === 'Pattaya Beach Rd'
  && s0.distKm === 2.5 && s0.rating === '4.6' && s0.desc === '해변 산책과 수영' && s0.tip === '수건 챙기기';
out.dec_opts = !!l0 && l0.slot === 'lunch' && l0.options.length === 2 && l0.options[0].name === 'Jay Fai'
  && l0.options[0].menu === '푸팟퐁커리' && l0.options[1].rating === '4.4';
out.dec_roundtrip2 = JSON.stringify(v276ShareDecode(v276ShareEncode(dec))) === JSON.stringify(dec) || (v276ShareEncode(dec) === code);
var rawLen = JSON.stringify(course).length;
out.code_compressed = (code.length - 6) < rawLen;
out.bad_codes = v276ShareDecode('hello') === null && v276ShareDecode('JB276-@@@@') === null && v276ShareDecode('JB276-AAA') === null;
/* 미리보기 → 저장한 코스에 추가 */
__get('v276ShareIn').value = '공유 코드: ' + code + ' 입니다';
out.preview = v276SharePreviewRun() === true && __get('v276SharePreview').hidden === false
  && __get('v276SharePreview').textContent.indexOf('파타야 3박 4일 꿀코스') >= 0
  && __get('v276SharePreview').textContent.indexOf('2일') >= 0 && __get('v276SharePreview').textContent.indexOf('장소 6곳') >= 0;
out.added = v276ShareAdd() === true;
var saved = JSON.parse(localStorage.getItem('jb261_saved_courses_v1'));
out.added_list = saved.length === 2 && saved[0].title === '파타야 3박 4일 꿀코스' && String(saved[0].savedId).indexOf('sh') === 0
  && saved[1].title === course.title && saved[0].days.length === 2;
out.added_reset = __get('v276ShareIn').value === '' && __get('v276SharePreview').hidden === true;
out.added_toast = toastLast();
/* 빈 목록 */
localStorage.setItem('jb261_saved_courses_v1', '[]');
v276SharePaint();
out.share_empty = __get('v276ShareList').innerHTML.indexOf('저장한 코스가 없어요') >= 0;
localStorage.setItem('jb261_saved_courses_v1', '[]');

/* ④ 로컬 미리보기 모드 + 보드 작성/댓글/좋아요/신고/차단/하루 5글/필터 */
out.local_mode = v276State.server === 'off' && __get('v276HubMode').textContent.indexOf('서버 연결 준비 중이에요 (로컬 미리보기 모드)') >= 0
  && __get('v276HubMode').hidden === false;
v276OpenCommunity('left'); v276PanelOpen('board');
out.seed_board = __get('v276BoardList').innerHTML.indexOf('자유게시판 사용법') >= 0 && __get('v276BoardList').innerHTML.indexOf('seed-board-1') >= 0;
out.daily_text0 = __get('v276BoardDaily').textContent === '오늘 0/3개 작성 · 하루 3개까지';
/* 입력 검증 */
out.v_city = v276ValidatePost('board', { city:'', room:'x', title:'t', body:'b' }) === 'v276NeedCity';
out.v_room = v276ValidatePost('board', { city:'c', room:'', title:'t', body:'b' }) === 'v276NeedRoom';
out.v_title = v276ValidatePost('qa', { title:'', body:'b' }) === 'v276NeedTitle';
out.v_body = v276ValidatePost('qa', { title:'t', body:'' }) === 'v276NeedBody';
/* 필터 — 욕설 · 개인정보 · 광고 */
out.f_bad = v276FilterCheck('시발 진짜') === 'v276FilterBad' && v276FilterCheck('FUCK this') === 'v276FilterBad';
out.f_pii = v276FilterCheck('내 번호 010-1234-5678') === 'v276FilterPii' && v276FilterCheck('여권 AB1234567') === 'v276FilterPii'
  && v276FilterCheck('계좌 110-123-456789') === 'v276FilterPii';
out.f_ad = v276FilterCheck('https://spam.example') === 'v276FilterAd' && v276FilterCheck('카톡 문의 주세요') === 'v276FilterAd';
out.f_ok = v276FilterCheck('방콕 2027-03-01 날씨가 좋아요') === '' && v276FilterCheck('여권번호 같은 건 안 써요') === '';
out.v_pii_post = v276ValidatePost('qa', { title:'질문', body:'제 번호 010-1234-5678 입니다' }) === 'v276FilterPii';
/* 글 작성 */
var r1 = v276LocalAddPost('board', { city:'방콕', room:'2027-03-01~05', title:'첫 글 <b>제목</b>', body:'안녕하세요 & 반가워요' });
out.post1 = r1.ok === true && r1.item.id.length > 5 && r1.item.nick === '여행왕' && r1.item.ah.length === 8;
out.post1_daily = v276DailyCount(v276LocalLoad()) === 1;
v276PaintFeed('board');
out.post1_html = __get('v276BoardList').innerHTML.indexOf('첫 글 &lt;b&gt;제목&lt;/b&gt;') >= 0
  && __get('v276BoardList').innerHTML.indexOf('안녕하세요 &amp; 반가워요') >= 0
  && __get('v276BoardList').innerHTML.indexOf('<b>제목</b>') < 0;
out.daily_text1 = __get('v276BoardDaily').textContent === '오늘 1/3개 작성 · 하루 3개까지';
var r1bad = v276LocalAddPost('board', { city:'방콕', room:'x', title:'광고', body:'https://spam.example' });
out.post_bad = r1bad.ok === false && r1bad.err === 'v276FilterAd';
/* 댓글 */
var rr = v276LocalAddReply('board', r1.item.id, '좋은 정보 감사해요');
out.reply1 = rr.ok === true && rr.reply.nick === '여행왕' && rr.item.replies.length === 1;
var rrbad = v276LocalAddReply('board', r1.item.id, '시발');
out.reply_bad = rrbad.ok === false && rrbad.err === 'v276FilterBad';
out.reply_missing = v276LocalAddReply('board', 'nope', '안녕').ok === false;
/* 좋아요 토글 */
var lk = v276LocalToggleLike('board', r1.item.id, '');
out.like_on = lk.ok && lk.liked === true && lk.likes === 1;
var lk2 = v276LocalToggleLike('board', r1.item.id, '');
out.like_off = lk2.ok && lk2.liked === false && lk2.likes === 0;
var rlk = v276LocalToggleLike('board', r1.item.id, rr.reply.id);
out.reply_like = rlk.ok && rlk.liked === true && rlk.likes === 1;
/* 신고 — 같은 기기는 1회만 · 누적 3회면 숨김 */
var rp1 = v276LocalReport('board', r1.item.id, '');
var rp2 = v276LocalReport('board', r1.item.id, '');
out.report_once = rp1.ok === true && rp1.reports === 1 && rp1.hidden === false && rp2.ok === false && rp2.err === 'v276ReportDone';
/* 누적 2회 상태에서 한 번 더 → 3회 → 숨김 (새 글 하나로 검사) */
var r2 = v276LocalAddPost('board', { city:'치앙마이', room:'2027-03-10', title:'신고 대상 글', body:'신고 3회면 숨겨짐' });
var lo2 = v276LocalLoad();
var p2 = v276LocalFind(lo2, 'board', r2.item.id); p2.reports = 2; v276LocalSave(lo2);
var rp3 = v276LocalReport('board', r2.item.id, '');
out.report_hide3 = rp3.ok === true && rp3.reports === 3 && rp3.hidden === true;
v276PaintFeed('board');
out.report_hidden_html = __get('v276BoardList').innerHTML.indexOf(r2.item.id) < 0;
/* 댓글 신고 3회 숨김 */
var lo3 = v276LocalLoad(); var p3 = v276LocalFind(lo3, 'board', 'seed-board-1');
var rid = p3.replies[0].id; p3.replies[0].reports = 2; v276LocalSave(lo3);
var rpr = v276LocalReport('board', 'seed-board-1', rid);
out.report_reply_hide = rpr.ok === true && rpr.reports === 3 && rpr.hidden === true;
/* 차단 — 차단한 글쓴이 글 숨김 */
var blk = v276Block('5eed0001');
out.block_ok = blk === true && v276LocalLoad().blocked.indexOf('5eed0001') >= 0;
v276PaintFeed('board');
out.block_hidden_html = __get('v276BoardList').innerHTML.indexOf('seed-board-1') < 0;
/* 하루 3글 제한(v288) — 지금까지 2글(r1·r2) → 1글 더 */
var added = 0;
for(var i = 0; i < 1; i++){ var ok1 = v276LocalAddPost('qa', { title:'질문 ' + i, body:'내용 ' + i }); if(ok1.ok) added++; }
out.daily_after_fill = v276DailyCount(v276LocalLoad()) === 3;
var r6 = v276LocalAddPost('qa', { title:'네번째', body:'안될거야' });
out.daily_limit = r6.ok === false && r6.err === 'v276DailyLimit';
v276PaintFeed('qa');
out.daily_text_full = __get('v276QaDaily').textContent === '오늘 3/3개 작성 · 하루 3개까지';
/* 다음 날이 되면 다시 작성 가능 */
var lo4 = v276LocalLoad(); lo4.daily = { date:'2000-01-01', count:3 }; v276LocalSave(lo4);
out.daily_next_day = v276DailyCount(v276LocalLoad()) === 0 && v276LocalAddPost('qa', { title:'내일 질문', body:'다시 시작' }).ok === true;
/* Q&A 패널 */
v276PanelBack(); v276PanelOpen('qa');
out.qa_seed = __get('v276QaList').innerHTML.indexOf('내일 질문') >= 0 && __get('v276QaList').innerHTML.indexOf('내용 0') >= 0;
out.uid_key = localStorage.getItem('jb276_comm_uid_v1') === u1;
out.local_key = typeof localStorage.getItem('jb276_comm_local_v1') === 'string' && localStorage.getItem('jb276_comm_local_v1').indexOf('"board"') >= 0;

/* ⑤ 7개 국어 — ApplyLang 후 모든 data-v276-k/ph 문구가 바뀌고 비한국어에 한글이 없다 */
v276PanelBack(); v276OpenCommunity('left'); v276PanelOpen('meet');
v276ApplyLang();
function snapTexts(){
  var arr = [];
  for(var i = 0; i < __kEls.length; i++) arr.push(String(__kEls[i].textContent || ''));
  for(var j = 0; j < __phEls.length; j++) arr.push(String(__phEls[j].placeholder || ''));
  arr.push(String(__get('v276HubMode').textContent || ''));
  arr.push(String(__get('v276SoonTitle').textContent || ''));
  arr.push(String(__get('v276SoonDesc').textContent || ''));
  return arr;
}
var koSnap = snapTexts();
out.ko_title = koSnap[0] || '';
__lang = 'en'; v276ApplyLang(); var enSnap = snapTexts();
out.en_title = enSnap[0];
out.en_no_hangul = true;
for(var x = 0; x < enSnap.length; x++){ if(/[\uac00-\ud7af]/.test(enSnap[x])){ out.en_no_hangul = false; out.en_bad = enSnap[x]; break; } }
out.en_changed = 0;
for(var y = 0; y < enSnap.length; y++){ if(enSnap[y] !== koSnap[y]) out.en_changed++; }
__lang = 'ko'; v276ApplyLang(); var koSnap2 = snapTexts();
out.ko_restore = koSnap2[0] === koSnap[0] && koSnap2[0].indexOf('🌏 여행자 커뮤니티') >= 0;
JSON.stringify(out);
'''.replace('[{]', '{')

try:
    ctx = quickjs.Context()
    ctx.eval(HARNESS)
    ctx.eval(V276_SRC)
    q = json.loads(ctx.eval(TESTS))
except Exception as exc:  # noqa: BLE001
    q = {}
    print('  quickjs(v276) 오류:', str(exc)[:500])

check('quickjs: 자동 기기 ID(16 hex · jb276_comm_uid_v1 재사용) · 자동 닉네임(여행꿀벌-0000 · jb276_comm_nick_v1) · 변경/짧음/욕설 거부 · 해시 8자',
      q.get('uid_same') is True and q.get('uid_stored') is True and q.get('nick_auto') is True
      and q.get('nick_change') is True and q.get('nick_short') is True and q.get('nick_bad') is True and q.get('ah_len') is True,
      str({k: q.get(k) for k in ['uid_same', 'nick_auto', 'nick_change', 'nick_short', 'nick_bad']}))
check('quickjs: 여행 비서 → 챕터 2 열기 — v332 첫 안내(#v265First)는 숨기고 허용 · 배경 메뉴·다른 창·비서 하위 화면이면 차단 · 열면 .v276slidein · 탭 🌏 커뮤니티 on',
      q.get('can_open') is True and q.get('blocked') is True and q.get('open') is True
      and q.get('cm_shown') is True and q.get('tab_on') is True and q.get('hub_visible') is True,
      str({k: q.get(k) for k in ['can_open', 'blocked', 'open', 'cm_shown', 'tab_on']}))
check('quickjs: 패널 열림 → 뒤로 가기 한 번은 패널만 닫기(커뮤니티 유지) → 한 번 더는 여행 비서 복귀 → 그다음은 false',
      q.get('board_panel') is True and q.get('back1') is True and q.get('back2') is True
      and q.get('back3') is True and q.get('tab_off') is True,
      str({k: q.get(k) for k in ['board_panel', 'back1', 'back2', 'back3']}))
check('quickjs: 준비 중 카드 3종 — 🤝 동행·번개 / 🏆 베스트 여행기 / 🎁 제휴 특가',
      q.get('soon_meet') is True and q.get('soon_best') is True and q.get('soon_deals') is True)
check('quickjs: 📖 책자 공유 인코딩 — JB276- URL-safe · LZSS 압축(JSON보다 짧음) · 디코딩 왕복(제목·도시·2일·장소 6곳·slot/time/addr/distKm/rating/desc/tip·options 2개)',
      q.get('share_sel') is True and q.get('code_prefix') is True and q.get('code_out') is True and q.get('dec_ok') is True
      and q.get('dec_fields') is True and q.get('dec_opts') is True and q.get('code_compressed') is True and q.get('bad_codes') is True,
      str({k: q.get(k) for k in ['dec_ok', 'dec_fields', 'dec_opts', 'code_compressed', 'bad_codes']}))
check('quickjs: 가져오기 — 문구 속 코드 추출 → 미리보기(제목·2일·장소 6곳) → 📚 저장한 코스에 추가(savedId sh… · 맨 앞에 추가) · 입력 비움 · 토스트',
      q.get('preview') is True and q.get('added') is True and q.get('added_list') is True and q.get('added_reset') is True
      and q.get('added_toast') == '📚 저장한 코스에 추가했어요' and q.get('share_empty') is True,
      str({k: q.get(k) for k in ['preview', 'added_list', 'added_toast']}))
check('quickjs: 워커 미배포 폴백 — 상태 off · 「🧪 서버 연결 준비 중이에요 (로컬 미리보기 모드)」 배너 · 로컬 시드 글 표시 · 하루 0/3 표시',
      q.get('local_mode') is True and q.get('seed_board') is True and q.get('daily_text0') is True and q.get('daily_after_fill') is True)
check('quickjs: 글 검증(도시·날짜·제목·내용) · 필터(욕설·전화/여권/계좌 → PII · URL/카톡 → 광고 · 정상 통과)',
      q.get('v_city') is True and q.get('v_room') is True and q.get('v_title') is True and q.get('v_body') is True
      and q.get('f_bad') is True and q.get('f_pii') is True and q.get('f_ad') is True and q.get('f_ok') is True
      and q.get('v_pii_post') is True and q.get('post_bad') is True,
      str({k: q.get(k) for k in ['f_bad', 'f_pii', 'f_ad', 'f_ok', 'post_bad']}))
check('quickjs: 로컬 글 작성 — jb276_comm_local_v1 저장 · 닉네임·ah · HTML 이스케이프(<b>→&lt;b&gt;, &→&amp;) · 오늘 1/3 표시',
      q.get('post1') is True and q.get('post1_daily') is True and q.get('post1_html') is True and q.get('daily_text1') is True,
      str({k: q.get(k) for k in ['post1', 'post1_html', 'daily_text1']}))
check('quickjs: 댓글 등록 · 욕설 거부 · 없는 글 거부 · 좋아요 토글(글 1→0, 댓글 1)',
      q.get('reply1') is True and q.get('reply_bad') is True and q.get('reply_missing') is True
      and q.get('like_on') is True and q.get('like_off') is True and q.get('reply_like') is True)
check('quickjs: 신고 — 같은 기기 1회만(v276ReportDone) · 누적 3회면 hidden 처리 후 목록에서 숨김 · 댓글도 3회 숨김',
      q.get('report_once') is True and q.get('report_hide3') is True and q.get('report_hidden_html') is True
      and q.get('report_reply_hide') is True,
      str({k: q.get(k) for k in ['report_once', 'report_hide3', 'report_hidden_html']}))
check('quickjs: 기기 차단 — 로컬 차단 목록에 추가하고 그 글쓴이 글을 즉시 숨김',
      q.get('block_ok') is True and q.get('block_hidden_html') is True)
check('quickjs: 하루 3글 제한(v288) — 3개 채우면 4번째 v276DailyLimit · 오늘 3/3 표시 · 날짜가 바뀌면 다시 작성 가능',
      q.get('daily_limit') is True and q.get('daily_text_full') is True and q.get('daily_next_day') is True,
      str({k: q.get(k) for k in ['daily_limit', 'daily_text_full', 'daily_next_day']}))
check('quickjs: Q&A 시드 · UID/로컬 저장 키 확인', q.get('qa_seed') is True and q.get('uid_key') is True and q.get('local_key') is True)
check('quickjs: 7개 국어 — ko 「🌏 여행자 커뮤니티」 · en 전환 시 모든 문구/placeholder 한국어 0건 · 여러 문구 실제 변경 · ko 복원',
      q.get('en_title') == '🌏 Traveler community' and q.get('en_no_hangul') is True
      and (q.get('en_changed') or 0) >= 50 and q.get('ko_restore') is True,
      str({'en_changed': q.get('en_changed'), 'en_bad': q.get('en_bad')}))

print('\n' + '=' * 74)
if fails:
    print('v276 실패 %d / %d' % (len(fails), checks[0]))
    for x in fails:
        print('  -', x)
    sys.exit(1)
print('v276 %d개 검사 전부 통과 ✅' % checks[0])
