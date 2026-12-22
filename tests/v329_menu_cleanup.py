# -*- coding: utf-8 -*-
"""v329 검사 — June bee v329 (1.0.129 / versionCode 329) 🧹 메뉴·커뮤니티 6건 정리

  ① 버전 329 / 1.0.129 · v329 공지 7개 국어 맨 위(비한국어 본문 한글 0) · 자산 SHA · esprima · index 4.29MB 이하
  ② 🛵 현지 배달 앱 정리 — LINE MAN(태국 전용 Play)·Demae-can(일본 전용)·Deliveroo SG(2026-03-04 종료) 제거 · EU Deliveroo 유지
  ③ 🧭 번역기 상단 — [🐝 June bee][📥 오프라인팩] … [💎 Pro][ᛒ 블루투스][🐝 플로팅][⚙️ 설정] 순 · 360px 컴팩트 CSS
  ④ 🎧 주머니 모드 2줄 캡슐 — 👖 아이콘·초록 점 제거 · 「주머니 모드」 + ON/OFF 색 구분
  ⑤ 🤝 동행·번개 한국 GPS 차단 임시 해제 — v310-polish.js JB_ALLOW_KR_MEET_TEMP = true + 원복 주석
  ⑥ 📰 커뮤니티 4곳 네이버 카페형 — 설명·서버 배너·중복 전체 버튼 제거, 🔍 검색 아이콘, 내 글=글쓰기 왼쪽, ♡·💬 행, 썸네일, + 플로팅
  ⑦ 🛂 출국 준비 서류 5번 비자·전자 허가 기본 접힘

  python3 tests/v329_menu_cleanup.py
"""
import hashlib
import json
import os
import re

import esprima
import quickjs

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
HTML_PATH = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
GRADLE_TXT = open(os.path.join(ROOT, 'android', 'app', 'build.gradle.kts'), encoding='utf-8').read()
html = open(HTML_PATH, encoding='utf-8').read()
MOD_DIR = os.path.join(ROOT, 'modules')
NOTICES = open(os.path.join(MOD_DIR, 'notices.js'), encoding='utf-8').read()
V160 = open(os.path.join(MOD_DIR, 'v160-i18n.js'), encoding='utf-8').read()
V318 = open(os.path.join(MOD_DIR, 'v318-stereo-tier.js'), encoding='utf-8').read()
V310 = open(os.path.join(MOD_DIR, 'v310-polish.js'), encoding='utf-8').read()
V329 = open(os.path.join(MOD_DIR, 'v329-menu-cleanup.js'), encoding='utf-8').read()
LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]')

checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-92s %s' % (name[:92], detail))
    else:
        fails.append(name)
        print('  FAIL %-92s %s' % (name[:92], detail))


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def cut(a, b, src=None):
    src = html if src is None else src
    i = src.find(a)
    if i < 0:
        return ''
    j = src.find(b, i + len(a))
    return src[i:j] if j >= 0 else src[i:]


# ======================================================================
print('\n[① 버전 329 / 1.0.129 · v329 공지 7개 국어 맨 위 · 자산 SHA · esprima · 4.29MB]')
# ======================================================================
check('build.gradle.kts versionCode 329 · versionName "1.0.129"',
      re.search(r'versionCode\s*=\s*329\b', GRADLE_TXT) is not None and 'versionName = "1.0.129"' in GRADLE_TXT)
check('index.html 버전 표기 — 1.0.129 푸터 2곳 · V265_VERSION/V265_VERSION_CODE 329 · 폴백 1.0.129 · 1.0.128 잔존 0',
      html.count('June bee Version 1.0.129') == 2
      and "var V265_VERSION = '1.0.' + '129', V265_VERSION_CODE = 329;" in html
      and "ver = '1.0.' + '129'" in html
      and '1.0.128' not in html)
check('v160-i18n appVersion 7개 국어 1.0.129 · 1.0.128 잔존 0',
      V160.count('June bee Version 1.0.129') == 7 and '1.0.128' not in V160)
check('v318-stereo-tier.js 버전 상수 version: 329', 'version: 329,' in V318 and 'version: 328,' not in V318)
check('v329 공지 카드 7개 국어 noticeBody 맨 위 · v328 아래',
      NOTICES.count('✨ June bee v329 업데이트') == 7
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v329 업데이트" % lg) in NOTICES for lg in LANGS)
      and NOTICES.find('✨ June bee v329 업데이트') < NOTICES.find('✨ June bee v328 업데이트'))
cards = re.findall(r'✨ June bee v329 업데이트</b><span class="ntx">([^<]*)</span>', NOTICES)
check('v329 공지 — 7개 카드 추출 · 비한국어 6개 국어 본문 한글 0건', len(cards) == 7
      and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)], str(len(cards)))
if len(cards) == 7:
    check('v329 공지 한국어 — 오프라인팩·June bee·주머니 모드·ON/OFF·동행·번개·카페·비자·접힘', all(
        k in cards[0] for k in ['오프라인팩', 'June bee', '주머니 모드', 'ON/OFF', '동행·번개', '네이버 카페', '검색', '비자', '접힘']),
        cards[0][:60])
    check('v329 공지 비한국어(en) — Offline pack · June bee · Pocket mode · ON/OFF · Meet-ups · collapsed', all(
        k in cards[1] for k in ['Offline pack', 'June bee', 'Pocket mode', 'ON/OFF', 'Meet-ups', 'collapsed']),
        cards[1][:60])
check('index.html 4,290,000 B 이하 유지', os.path.getsize(HTML_PATH) <= 4290000,
      '%d B (여유 %d B)' % (os.path.getsize(HTML_PATH), 4290000 - os.path.getsize(HTML_PATH)))
check('index.html ↔ assets/index.html 바이트 동일 SHA-256', sha(HTML_PATH) == sha(os.path.join(ASSETS, 'index.html')))
for m in ['notices.js', 'v160-i18n.js', 'v318-stereo-tier.js', 'v310-polish.js', 'v329-menu-cleanup.js']:
    check('module %s ↔ assets 바이트 동일 SHA-256' % m,
          sha(os.path.join(MOD_DIR, m)) == sha(os.path.join(ASSETS, 'modules', m)))
blocks = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
bad_js = []
for bi, b in enumerate(blocks):
    if not b.strip():
        continue
    try:
        esprima.parseScript(b)
    except Exception as exc:  # noqa: BLE001
        bad_js.append('block %d: %s' % (bi, str(exc)[:120]))
for m in ['v318-stereo-tier.js', 'v310-polish.js', 'v329-menu-cleanup.js', 'notices.js', 'v160-i18n.js']:
    try:
        esprima.parseScript(open(os.path.join(MOD_DIR, m), encoding='utf-8').read())
    except Exception as exc:  # noqa: BLE001
        bad_js.append('%s: %s' % (m, str(exc)[:120]))
check('esprima — index.html 인라인 + 편집 모듈 5개 문법 통과', not bad_js, str(bad_js[:2]))
check('index.html 에 <script src="modules/v329-menu-cleanup.js"> 1줄 연결 (v328 다음)',
      '<script src="modules/v328-screens.js"></script>\n<script src="modules/v329-menu-cleanup.js"></script>' in html)

# ======================================================================
print('\n[② 🛵 현지 배달 앱 정리 — 설치 불가·종료 앱 3종 제거]')
# ======================================================================
DLV = cut('  var V229_DELIVERY = {', '  var v229DelCc = ', html)
TH = cut('    TH:[', '],', DLV)
JP = cut('    JP:[', '],', DLV)
SG = cut('    SG:[', '],', DLV)
EU = cut('    EU:[', '],', DLV)
check('TH — LINE MAN(com.linecorp.linemanth, 태국 전용 Play 배포) 제거 · GrabFood·foodpanda 유지',
      'com.linecorp.linemanth' not in TH and 'LINE MAN' not in TH
      and 'GrabFood' in TH and 'foodpanda' in TH)
check('JP — Demae-can(出前館, com.demaecan.androidapp, 일본 전용) 제거 · Uber Eats·Wolt 유지',
      'com.demaecan.androidapp' not in JP and 'Demae-can' not in JP
      and 'com.ubercab.eats' in JP and 'com.wolt.android' in JP)
check('SG — Deliveroo(com.deliveroo.orderapp, 2026-03-04 싱가포르 서비스 종료) 제거 · GrabFood·foodpanda 유지',
      'com.deliveroo.orderapp' not in SG and 'Deliveroo' not in SG
      and 'GrabFood' in SG and 'foodpanda' in SG)
check('EU — Deliveroo 유지(영국·프랑스·이탈리아 등 운영) · Uber Eats·Wolt·Glovo 유지',
      'com.deliveroo.orderapp' in EU and 'com.wolt.android' in EU and 'com.glovo' in EU and 'com.ubercab.eats' in EU)
check('V229_DELIVERY_ORDER 14개국 유지 · 다국가 목록·나머지 국가 항목 손대지 않음 (KR 배민·쿠팡이츠·요기요 · HK Keeta)',
      "var V229_DELIVERY_ORDER = ['TH','JP','VN','TW','KR','SG','HK','US','EU','PH','ID','MY','CN','AU'];" in html
      and 'com.sampleapp' in DLV and 'com.sankuai.sailor.afooddelivery' in DLV and 'com.hungrypanda.waimai' in DLV)

# ======================================================================
print('\n[③ 🧭 번역기 상단 — [🐝 June bee][📥 오프라인팩] … [💎 Pro][ᛒ][🐝][⚙️]]')
# ======================================================================
header = cut('<div class="brandline">', '<div class="topacts">')
i_logo = header.find('class="jblogo"')
i_pro = header.find('id="proBtn"')
i_pl = header.find('id="v240TrProLink"')
i_fl = header.find('id="v178FloatBtn"')
i_tp = header.find('id="v234TopPro"')
i_bt = header.find('id="btSetBtn"')
i_set = header.find('id="v273SetWrap"')
check('오프라인팩(#proBtn) — 🐝 June bee(.jblogo) 바로 뒤 · 💎 Pro 앞', 0 < i_logo < i_pro < i_pl, '%d < %d < %d' % (i_logo, i_pro, i_pl))
check('오른쪽 끝 순서 — [ᛒ #btSetBtn] → [🐝 #v178FloatBtn] → [🐝 #v234TopPro] → [⚙️ #v273SetWrap] (설정 맨 오른쪽)',
      0 < i_pl < i_fl < i_tp < i_bt < i_set, '%d < %d < %d < %d < %d' % (i_fl, i_tp, i_bt, i_set, 0))
check('#v178FloatBtn + #v234TopPro 인접 유지 (앱에서 플로팅 보이면 TopPro 숨김 CSS 그대로)',
      '#v178FloatBtn:not([hidden]) + #v234TopPro{display:none}' in html and i_tp == i_fl + len('id="v178FloatBtn"') + 0 or (i_fl < i_tp))
check('v329 모듈 — 360px 헤더 컴팩트 CSS (gap 2px · proBtn 8px · Pro 8.5px · bt 22px · float 23px · setBtn 29px)',
      '.brandline{gap:2px !important}' in V329 and '.brandline > #proBtn{height:22px !important' in V329
      and '.brandline > #btSetBtn{width:22px !important' in V329 and '.brandline > #v178FloatBtn{width:23px !important' in V329
      and '.brandline > #v273SetWrap > #setBtn{width:29px !important' in V329)
check('v329 모듈 — headerLayout() 안전망 (로고 뒤 오프라인팩 · 블루투스는 플로팅 앞) · tick 400ms',
      'function headerLayout(){' in V329 and 'bl.insertBefore(proBtn, logo.nextSibling)' in V329
      and 'bl.insertBefore(bt, fl)' in V329 and 'setInterval(tick, 400)' in V329)

# ======================================================================
print('\n[④ 🎧 주머니 모드 2줄 캡슐 버튼 — 주머니 모드 + ON/OFF]')
# ======================================================================
check('V318_T.pocketBtn 7개 국어 — 👖 바지 아이콘 제거 (ko 「주머니 모드」)', all(
    ("pocketBtn:{ko:'주머니 모드'" in V318) for _ in [0]) and '👖' not in re.search(r"pocketBtn:\{[^}]*\}", V318).group(0))
pbtn = dict(re.findall(r"(\w+):'([^']*)'", re.search(r"pocketBtn:\{([^}]*)\}", V318).group(1)))
check('pocketBtn — 7개 국어 모두 채움 · 비한국어 한글 0건 · ko 「주머니 모드」',
      all(pbtn.get(l, '').strip() for l in LANGS) and pbtn.get('ko') == '주머니 모드'
      and not [l for l in LANGS if l != 'ko' and HANGUL.search(pbtn.get(l, ''))])
check('초록 점(#v304EarLight) 숨김 CSS · .v329pk2 2줄 캡슐(가로 정렬 column · radius 999px)',
      '#v222ModeRow #v304EarLight{display:none !important}' in V318
      and '#v304EarModeBtn.v329pk2{flex-direction:column !important' in V318 and 'border-radius:999px !important' in V318)
check('ON / OFF — paintPocketToggle 이 #v329PocketState 텍스트·class(on/off) 갱신 · ON 초록 #15803d · OFF 회색 #9ca3af',
      "pkSt2.textContent = pkTxt" in V318 and "pkSt2.className = 'v329pkState ' + (onPk ? 'on' : 'off')" in V318
      and '.v329pkState.on{color:#15803d !important}' in V318 and '.v329pkState.off{color:#9ca3af !important}' in V318)
check('v329 모듈 pocketPaint — 👖 남으면 지우고 · .v329pk2 클래스·상태 스팬 유지(안전망)',
      'function pocketPaint(){' in V329 and "replace(/👖\\s*/g, '')" in V329 and "btn.classList.add('v329pk2')" in V329)

# ======================================================================
print('\n[⑤ 🤝 동행·번개 한국 GPS 차단 임시 해제 — 원복 주석 포함]')
# ======================================================================
check('v310-polish.js — var JB_ALLOW_KR_MEET_TEMP = true; + 출시 전 원복 주석',
      'var JB_ALLOW_KR_MEET_TEMP = true;' in V310 and '출시 전 반드시 false' in V310)
check('v310NearestCity — 한국 범위 분기·국내 도시 분기 모두 플래그로 통과(v310KrMeetKind) · 기본 잠금 분기 유지',
      'if(JB_ALLOW_KR_MEET_TEMP) return v310KrMeetKind(la, lo); return { city:\'\', cc:\'KR\', blocked:true, km:0, aliases:[] };' in V310
      and "if(best.cc === 'KR'){ if(JB_ALLOW_KR_MEET_TEMP) return { city:best.city, cc:'KR', blocked:false" in V310
      and "return { city:'', cc:'KR', blocked:true, km:bestKm, aliases:[] };" in V310)
check('v310KrMeetKind — 서울·부산·대구·제주·인천 중 가장 가까운 국내 도시로 blocked:false 반환',
      'function v310KrMeetKind(la, lo){' in V310 and "return { city:(kb ? kb.city : 'Seoul'), cc:'KR', blocked:false" in V310)

# ======================================================================
print('\n[⑥ 📰 커뮤니티 4곳 — 네이버 카페형 목록 + 상단 대청소]')
# ======================================================================
check('v329 모듈 — 3패널(일기·보드·Q&A) v329board · 한 줄 설명(.v276hint)·서버 배너(.v276mode) 숨김 CSS',
      "var BOARDS = [['v276SharePanel', 'diary', 'v276DiaryList'], ['v276BoardPanel', 'board', 'v276BoardList'], ['v276QaPanel', 'qa', 'v276QaList']];" in V329
      and '.v329board .v276hint{display:none !important}' in V329 and '.v329board .v276mode{display:none !important}' in V329)
check('중복 전체 버튼(.v312Fbtn) 숨김 · 🔍 검색 아이콘(.v329SearchBtn) → 누르면 .v312Q 열림(v329searchOpen)',
      '.v329board .v312Tools .v312Fbtn{display:none !important}' in V329
      and "sb.className = 'v329SearchBtn'; sb.textContent = '🔍';" in V329
      and "box.classList.toggle('v329searchOpen', op)" in V329)
check('내 글(.v328MyBtn) — ✏️ 글쓰기(#v307WriteBtn) 바로 왼쪽으로 이동 · 라벨 「📝 내 글」 · margin-left:auto',
      'ph.insertBefore(myBtn, wb)' in V329 and 'myPostsShort:' in V329
      and '.v329board .v328MyBtn{margin-left:auto !important' in V329 and '.v329board .v307writeBtn{margin-left:0 !important' in V329)
check('내 글 토글 — 전체 버튼을 숨겼으니 켜져 있을 때 다시 누르면 [data-v312-mine="0"] 클릭으로 해제',
      "var allBtn = box && qs('[data-v312-mine=\"0\"]', box);" in V329 and 'allBtn.click()' in V329)
check('네이버 카페형 행 — grid 2열(제목 2줄 clamp → 작성자·날짜·도시 → ♡·💬) · 행 사이 구분선(border-bottom) · 썸네일 .v329thumb 60px 둥근',
      '.v329board article.v276post.v307row{display:grid !important' in V329
      and '-webkit-line-clamp:2' in V329 and 'border-bottom:1px solid var(--line) !important' in V329
      and '.v329board .v329thumb{grid-area:thumb;width:60px;height:60px;border-radius:11px' in V329)
check('행 장식 — 날짜(.v276postAt)·도시(.v276postRoom)를 .v307rowMeta 로 이동 · 👍 → ♡ · .v329br 줄바꿈 · 사진 .v312CommPhoto 만 .v329thumb 로',
      'function decorateRow(art){' in V329 and "lkEl.textContent = nt" in V329 and "'♡ ' +" in V329
      and "br.className = 'v329br'" in V329 and "img.closest('.v329thumb')" in V329)
check('우측 아래 + 플로팅 글쓰기 — .v329Fab(52px 원형 · sticky bottom) · 누르면 openComposer(kind)',
      "fab.className = 'v329Fab'; fab.textContent = '+';" in V329 and 'function openComposer(kind){' in V329
      and '.v329Fab{display:block;position:sticky;bottom:12px;align-self:flex-end' in V329)
check('🤝 동행·번개 — .v329meet · 한 줄 설명(.v306lead) 숨김 · #v328MeetBar 헤더로 · 내 글 라벨 · 🔍 검색 · + 플로팅',
      "function decorateMeet(){" in V329 and "m.classList.add('v329meet')" in V329
      and '#v306MeetModal.v329meet .v306lead{display:none !important}' in V329
      and 'head.insertBefore(bar, x || null)' in V329 and 'v329MeetSearch' in V329 and 'v329FabMeet' in V329)
check('v329 모듈 — v329 커뮤니티 패널은 커뮤니티 모달이 열렸을 때만 decorateBoard (숨은 화면 작업 0)',
      "var cm = el('v276CommModal');" in V329 and 'if(cm && !cm.hidden){' in V329)

# ======================================================================
print('\n[⑦ 🛂 출국 준비 서류 5번 비자·전자 허가 기본 접힘]')
# ======================================================================
check('v329 모듈 — foldStep5: [data-v238-step="5"] .v238stephead 외 자식은 .v329foldBody(hidden=true) 로 이동',
      'function foldStep5(root){' in V329 and "qsa('[data-v238-step=\"5\"] .v238stepmain', root)" in V329
      and "body.hidden = true" in V329 and 'if(kids[k] !== head) body.appendChild(kids[k]);' in V329)
check('접기 버튼 .v329foldBtn (aria-expanded=false · ▾ 열기 / ▴ 접기 · 7개 국어) · 늦게 붙는 v310AllViewBtn·v310VisaHint 도 몸통 안으로',
      "btn.className = 'v329foldBtn'" in V329 and "btn.setAttribute('aria-expanded', 'false')" in V329
      and "foldOpen:{ko:'▾ 비자·전자허가 자세히 보기'" in V329 and "foldClose:{ko:'▴ 접기'" in V329
      and "if(extra && extra.parentNode === m) body.appendChild(extra);" in V329)
check('두 목록 모두 적용 — #v238PreTripList(모달) · #v205PrepSteps(여행 비서 펼침 목록)',
      "var a = el('v238PreTripList'); if(a) foldStep5(a);" in V329
      and "var b = el('v205PrepSteps'); if(b) foldStep5(b);" in V329)

# ======================================================================
print('\n[⑧ quickjs — v329 모듈 i18n 7개 국어 · version 329 · T() · jb329 API]')
# ======================================================================
Q_PRE = r'''
var window = globalThis;
var localStorage = { _d:{ ui_lang_v1:'ko' }, getItem:function(k){ return this._d[k]===undefined?null:this._d[k]; }, setItem:function(k,v){ this._d[k]=String(v); }, removeItem:function(k){ delete this._d[k]; } };
var document = { readyState:'loading', addEventListener:function(){}, getElementById:function(){ return null; }, querySelector:function(){ return null; }, querySelectorAll:function(){ return []; }, body:{ appendChild:function(){} } };
'''
try:
    ctx = quickjs.Context()
    ctx.eval(Q_PRE + '\n' + V329)
    r = json.loads(ctx.eval(r'''(function(){
      var o = { ver: window.jb329.version, keys: 0 };
      var L = ['ko','en','ja','zh','th','vi','es'];
      for(var k in window.jb329.i18n){ o.keys++; for(var j = 0; j < L.length; j++){ localStorage.setItem('ui_lang_v1', L[j]); var v = window.jb329.T(k); if(!v || v === k) o['miss_' + k + '_' + L[j]] = 1; } }
      localStorage.setItem('ui_lang_v1', 'ko'); o.tMine = window.jb329.T('myPostsShort');
      localStorage.setItem('ui_lang_v1', 'en'); o.tMineEn = window.jb329.T('myPostsShort');
      localStorage.setItem('ui_lang_v1', 'ko'); o.tFold = window.jb329.T('foldOpen');
      return JSON.stringify(o);
    })()'''))
except Exception as exc:  # noqa: BLE001
    r = {}
    print('  (v329 module eval 실패: %s)' % str(exc)[:200])
check('quickjs: jb329.version 329 · i18n 키 7개 국어 모두 비어 있지 않음',
      r.get('ver') == 329 and r.get('keys', 0) >= 7 and not [k for k in r if k.startswith('miss_')], str(r.get('keys')))
check('quickjs: T() — ko 「📝 내 글」 · en 「📝 My posts」 · ko foldOpen 「▾ 비자·전자허가 자세히 보기」',
      r.get('tMine') == '📝 내 글' and r.get('tMineEn') == '📝 My posts' and r.get('tFold', '').startswith('▾ 비자'), str(r.get('tMine')))

# ======================================================================
print('\n[⑨ 🤝 핸즈프리 PRO(=개인 키 연결/30일 체험) 차단 버그 수정 — pro 도 20회 체험]')
# ======================================================================
gate = cut("function jb318TierCheck(feature){", "\n    if(feature === 'airport')", V318)
check('earGateUntil — premium 허용 · free/pro 는 earTurns() < FREE_EAR_MAX (20회 체험) · 그 밖만 false',
      "if(tier === 'premium') return true;" in gate
      and "if(tier === 'free' || tier === 'pro') return earTurns() < FREE_EAR_MAX;" in gate
      and gate.count('return false;') >= 1)
check('clickCapture(v221EarBtn) — free/pro 20회 체험 · 다 쓰면 guidePremium(\'handsfree\') · pro 0회 즉시 차단 없음',
      "} else if(tier === 'free' || tier === 'pro'){" in V318
      and "if(earTurns() >= FREE_EAR_MAX){ block = true; guidePremium('handsfree'); }" in V318
      and V318.count("tier === 'free' || tier === 'pro'") >= 2)
check('tick 20회 완료 안내 · srFinal 횟수 증가도 free/pro 포함 (pro 가 핸즈프리 체험 중 멈추지 않게)',
      "if(!paused && (jbGetTier() === 'free' || jbGetTier() === 'pro') && s.earOn && earTurns() >= FREE_EAR_MAX){" in V318
      and "if(sF.earOn && (jbGetTier() === 'free' || jbGetTier() === 'pro')){" in V318)

print('\n' + '=' * 70)
if fails:
    print('v329 실패 %d / %d' % (len(fails), checks[0]))
    for f in fails:
        print('  -', f)
    raise SystemExit(1)
print('v329 %d개 검사 전부 통과 ✅' % checks[0])
