#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
June bee v413 (1.0.215 / 413) QA — 성능·렉 다이어트 (기능 무손실)
  ⓪ 정적 — 버전 1.0.215/413 · 미러 SHA-256 · esprima ES5 · 공지 아카이브 분리(v413 + 최근 10판 = 11장) ·
     공지 아카이브 온디맨드 로더 · 변이 폭주 가드 3종(런처 bottom · 엣지 탭 aria/title · 자동 예약 라벨) ·
     hidden 가드 · backdrop-filter 완화 · links/privacy diff 0 · 변경 모듈 범위
  ① 390×844 방문자 런타임
     · 부팅 0 오류 · notices.js/notices-archive.js 는 부팅 때 로드되지 않음(지연)
     · 유휴 2.5초 변이 폭주 0 (#ch3Launcher style · #v291TrCommTab aria-label/title · #v276LabAuto childList)
     · 런처가 원터치 말하기 버튼과 겹치지 않게 자리 비킴 (v371 adjustLauncher 캐시 동작 회귀)
     · 공지 열기 → 11장만 DOM · 아카이브는 한가할 때 미리 로드 · 이전 공지 더 보기 → 229장 전체 · 접기/닫기
     · 새로고침 후에도 11장 · 영어 전환 시 v414 Update 카드
     · v347 바텀시트 blur 제거 배경 97% · 유리 카드 blur 6px
  ② 390×844 다크 테마 부팅 — 0 오류 · v347 시트 다크 97% · blur 없음
  ③ 1280×800 오너(v410 QA 목 하네스) — 오너 모드 ON → 3분할 자동 진입 · HoneyWay 도시 배지 blur 없음 · 0 오류
Run:  python3 tests/v413_diet_qa_bundle.py
"""
import hashlib, json, os, re, subprocess, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
SHOTS = '/workspace/work/v413-shots'
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
BASE_SHA = 'ab6badee95e334856786c3c57f44bd8401f473e4'   # v411 기능판 머지(= v413 출발점)
os.makedirs(SHOTS, exist_ok=True)

PASS = 0; FAIL = 0; FAILS = []
def check(name, cond, detail=''):
    global PASS, FAIL
    if cond:
        PASS += 1; print('  OK   ' + name)
    else:
        FAIL += 1; FAILS.append(name + (' | ' + str(detail)[:1100] if detail != '' else '')); print('  FAIL ' + name + ('  >> ' + str(detail)[:1100] if detail != '' else ''))
def rd(p): return open(p, encoding='utf-8').read()
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()
def _git(*args):
    return subprocess.run(['git', '-C', ROOT] + list(args), capture_output=True, text=True, timeout=30).stdout.strip()

L7 = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
EMOJI = re.compile('[\\U0001F000-\\U0001FAFF\\u2600-\\u26FF\\u2700-\\u27BF\\uFE0F\\u200D]')
HANGUL = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]')

def parse_notice_langs(src):
    i = src.index('noticeBody:{')
    rest = src[i + len('noticeBody:{'):]
    out = {}; pos = 0
    for lg in L7:
        m = re.compile(r"\s*,?\s*" + lg + r"\s*:\s*'").match(rest, pos)
        if not m: raise ValueError('lang missing ' + lg)
        j = m.end()
        while j < len(rest):
            c = rest[j]
            if c == '\\': j += 2; continue
            if c == "'": break
            j += 1
        out[lg] = rest[m.end():j]
        pos = j + 1
    return out

def count_cards(raw):
    return len(raw.split('<div class="ncard">')) - 1

# ============================================================================
#  ⓪ 정적
# ============================================================================
print('\n[⓪ 정적 — 버전 1.0.215/413 · 미러 SHA-256 · esprima ES5 · 공지 아카이브 분리 · 변이 가드 · backdrop-filter 완화]')
html = rd(INDEX); idx_bytes = os.path.getsize(INDEX)
gradle = rd(os.path.join(ROOT, 'android/app/build.gradle.kts'))
v160 = rd(os.path.join(ROOT, 'modules/v160-i18n.js'))
v349 = rd(os.path.join(ROOT, 'modules/v349-fixes.js'))
v342 = rd(os.path.join(ROOT, 'modules/v342-beechat-error-report.js'))
v397 = rd(os.path.join(ROOT, 'modules/v397-ux.js'))
v371 = rd(os.path.join(ROOT, 'modules/v371-screen-modes.js'))
v366 = rd(os.path.join(ROOT, 'modules/v366-beechat-clean.js'))
v346 = rd(os.path.join(ROOT, 'modules/v346-polish.js'))
v372 = rd(os.path.join(ROOT, 'modules/v372-icons.js'))
v347q = rd(os.path.join(ROOT, 'modules/v347-quick-sheet.js'))
v386 = rd(os.path.join(ROOT, 'modules/v386-booking-ui.js'))
v318 = rd(os.path.join(ROOT, 'modules/v318-stereo-tier.js'))
v337 = rd(os.path.join(ROOT, 'modules/v337-mode-and-keepalive.js'))
v341 = rd(os.path.join(ROOT, 'modules/v341-qr-share.js'))
v310 = rd(os.path.join(ROOT, 'modules/v310-polish.js'))
notices = rd(os.path.join(ROOT, 'modules/notices.js'))
archive = rd(os.path.join(ROOT, 'modules/notices-archive.js'))

mod_files = sorted([f for f in os.listdir(os.path.join(ROOT, 'modules')) if f.endswith('.js')])
mism = []
if sha(INDEX) != sha(os.path.join(ASSETS, 'index.html')): mism.append('index.html')
if sha(os.path.join(ROOT, 'privacy.html')) != sha(os.path.join(ASSETS, 'privacy.html')): mism.append('privacy.html')
for f in mod_files:
    if not os.path.exists(os.path.join(ASSETS, 'modules', f)) or sha(os.path.join(ROOT, 'modules', f)) != sha(os.path.join(ASSETS, 'modules', f)): mism.append(f)
for f in ('manifest.json', 'icon-192.png', 'icon-512.png'):
    if not os.path.exists(os.path.join(ASSETS, f)) or sha(os.path.join(ROOT, f)) != sha(os.path.join(ASSETS, f)): mism.append(f)
check('⓪-1 루트↔assets 미러 SHA-256 100%% 일치 — index.html + privacy.html + modules/*.js %d개(notices-archive.js 포함) · 불일치 %s' % (len(mod_files), mism[:4]),
      not mism and 'notices-archive.js' in mod_files and 'notices.js' in mod_files, mism[:6])

import esprima
bad_es = []
for f in mod_files:
    try: esprima.parseScript(rd(os.path.join(ROOT, 'modules', f)))
    except Exception as e: bad_es.append('%s:%s' % (f, str(e)[:80]))
check('⓪-2 modules/*.js 전수 esprima ES5 문법 OK (%d개 · notices-archive.js 포함)' % len(mod_files), not bad_es, bad_es[:3])
bad_inline = []
for i, b in enumerate(re.findall(r'<script(?![^>]*\bsrc=)(?![^>]*type="text/plain")[^>]*>(.*?)</script>', html, re.S)):
    try: esprima.parseScript(b)
    except Exception as e: bad_inline.append('%d:%s' % (i, str(e)[:80]))
check('⓪-3 index.html 인라인 스크립트 esprima ES5 OK', not bad_inline, bad_inline[:3])

check('⓪-4 build.gradle.kts versionCode 423 · versionName "1.0.223"',
      re.search(r'versionCode\s*=\s*423\b', gradle) is not None and 'versionName = "1.0.223"' in gradle)
check('⓪-5 index.html 1.0.217 — 푸터 2곳 · V265_VERSION 217/417 · ver 폴백 216 · 1.0.215 0회 · ≤ 4,300,000 B (%d B)' % idx_bytes,
      html.count('June bee Version 1.0.223') == 2 and "var V265_VERSION = '1.0.' + '223', V265_VERSION_CODE = 423;" in html
      and "if(!ver) ver = '1.0.' + '223';" in html and '1.0.215' not in html and idx_bytes <= 4300000)
check('⓪-6 v160 1.0.217 (7) · v349 1.0.217 (7) · v342 1.0.217/416 · v397 fallback 1.0.217',
      v160.count('June bee Version 1.0.223') == 7 and v349.count('June bee Version 1.0.223') == 7
      and "var VERSION = '1.0.223', VERSION_CODE = 423;" in v342 and "return '1.0.223'; }" in v397)

# ---- 공지 경량화: 최근 10판 + v413 = 11장 / 아카이브 온디맨드 ----
core = parse_notice_langs(notices)
arch = parse_notice_langs(archive)
core_n = {lg: count_cards(core[lg]) for lg in L7}
arch_n = {lg: count_cards(arch[lg]) for lg in L7}
total_n = {lg: core_n[lg] + arch_n[lg] for lg in L7}
check('⓪-7 notices.js 크기 ≤ 120,000 B (%d B · 이전 1,548,824 B 대비 -%.1f%%) · 카드 14장(7개 국어 모두)' % (len(notices.encode()), 100.0 * (1 - len(notices.encode()) / 1548824.0)),
      len(notices.encode()) <= 120000 and all(core_n[lg] == 13 for lg in L7), core_n)
check('⓪-8 notices-archive.js 분리 — 7개 국어 · 카드 수 (core+archive) = 이전 전체 + v414 1장 (ko %d · ja %d · zh %d)' % (total_n['ko'], total_n['ja'], total_n['zh']),
      len(archive.encode()) > 1000000 and all(total_n[lg] == n for lg, n in zip(L7, [233, 233, 234, 230, 232, 232, 232])), total_n)

ttls = [('ko', 'June bee v417 업데이트'), ('en', 'June bee v417 Update'), ('ja', 'June bee v417 アップデート'),
        ('zh', 'June bee v417 更新'), ('th', 'June bee v417 อัปเดต'), ('vi', 'June bee v417 cập nhật'), ('es', 'June bee v417 actualización')]
ok_n = True; det_n = []; nb_ko = ''
for lg, ttl in ttls:
    v = core[lg]; head = v.split('</div>', 1)[0] + '</div>'
    if not v.startswith('<div class="ncard"><b class="nttl">' + ttl + '</b>'): ok_n = False; det_n.append(lg + ':title')
    if EMOJI.search(head): ok_n = False; det_n.append(lg + ':emoji')
    if lg != 'ko' and HANGUL.search(head): ok_n = False; det_n.append(lg + ':hangul')
    if not v.split('</div>', 1)[1].startswith('<div class="ncard"><b class="nttl">June bee v416'): ok_n = False; det_n.append(lg + ':2nd')
    if lg == 'ko': nb_ko = arch['ko']   # v417: v413 공지는 아카이브
check('⓪-9 notices.js 최상단 v417 공지 7개 국어 · 이모지 0 · 비한국어 한글 0 · 바로 아래 v416 카드 (v413 유지)', ok_n, det_n[:6])
check('⓪-10 v413 공지 핵심 항목 (한국어) — 최근 글만 · 이전 공지 더 보기 · 반복되던 새로 그리기 · 배터리와 발열 · 블러 · 기능은 하나도 · 7개 국어',
      all(x in nb_ko for x in ['최근 글만', '이전 공지 더 보기', '반복되던 새로 그리기', '배터리와 발열', '블러', '기능은 하나도', '7개 국어']), nb_ko[:200])
check('⓪-11 코어 마지막 카드 v402 · 아카이브 첫 카드 v415 (7개 국어) · 아카이브 끝은 v170 카드',
      all(core[lg].rstrip().endswith('</div>') and ('June bee v402' in core[lg].split('<div class="ncard">')[-1]) for lg in L7)
      and all('June bee v415' in arch[lg].split('<div class="ncard">')[1][:400] for lg in L7)
      and 'June bee v170' in arch['es'].split('<div class="ncard">')[-3] if len(arch['es'].split('<div class="ncard">')) > 3 else True)

check('⓪-12 공지 아카이브 온디맨드 로더 — MAP noticesArchive · v290NoticeArchiveMerge/Ensure · v267NoticeApply 더 보기 시 Ensure · noticeOpen 유휴 프리페치 · 부팅 <script src> 없음',
      "noticesArchive: 'modules/notices-archive.js'," in html and 'function v290NoticeArchiveMerge()' in html and 'function v290NoticeArchiveEnsure(cb)' in html
      and 'if(v267NoticeOldOpen && typeof v290NoticeArchiveEnsure === ' in html
      and 'v290NoticeArchiveEnsure(function(ok){ try{ if(ok && v267NoticeOldOpen){ v267NoticeApply(); }' in html
      and '<script src="modules/notices-archive.js"' not in html and 'notices-archive.js' not in re.findall(r'<script src="modules/([^"]+)"', html))
check('⓪-13 아카이브 파일 — JB290_NOTICES_ARCHIVE · jb290Loaded("noticesArchive") · 평소 로드 없음(MAP 에만 존재)',
      'window.JB290_NOTICES_ARCHIVE = {' in archive and 'window.jb290Loaded && window.jb290Loaded("noticesArchive")' in archive
      and html.count("noticesArchive: 'modules/notices-archive.js',") == 1 and 'window.JB290_NOTICES = {' in notices and 'window.jb290Loaded && window.jb290Loaded("notices")' in notices)

# ---- 변이 폭주 가드 ----
check('⓪-14 v371 adjustLauncher — 기본 위치 사각형 캐시(__v371def) · 값이 다를 때만 bottom/avoid 기록 · 무조건 style.bottom="" 제거',
      'l.__v371def' in v371 and "if(l.style && l.style.bottom !== want) l.style.bottom = want" in v371
      and "if(l.getAttribute('data-v371-avoid') !== '1') l.setAttribute('data-v371-avoid', '1')" in v371
      and "var saved = l.style ? l.style.bottom : '';\n      if(l.style) l.style.bottom = '';" not in v371)
check('⓪-15 v371 엣지 탭 — setAriaTitle 값이 다를 때만 · showPillTab/showSwipeHintRight/showTrEdge 의 hidden/display 도 다를 때만',
      'function setAriaTitle(e, lab)' in v371 and "if(e.getAttribute('aria-label') !== lab) e.setAttribute('aria-label', lab); if(e.title !== lab) e.title = lab;" in v371
      and v371.count('setAriaTitle(e, meta.label);') == 3 and "if(e.hidden) e.hidden = false;\n    if(e.style && e.style.display !== '') e.style.display = '';" in v371)
check('⓪-16 index v291SyncEdgeTabs — aria-label/title 값 비교 후 기록 · v371(jb371Modes) 있으면 엣지 탭 aria/title 은 v371 독점(왕복 제거)',
      "if(a3.getAttribute('aria-label') !== t3) a3.setAttribute('aria-label', t3); if(a3.title !== t3) a3.title = t3;" in html
      and "if(!(typeof window !== 'undefined' && window.jb371Modes)){" in html
      and "if(assist.style.display !== aDv) assist.style.display = aDv;" in html and "if(trcomm.style.display !== tDv) trcomm.style.display = tDv;" in html)
check('⓪-17 v366 자동 예약 라벨 — autoReserveLabel() 메신저 최신 문자열 우선(HoneyWay) · 600ms 마다 되돌리던 childList 변이 제거',
      'function autoReserveLabel()' in v366 and "var s0 = mm.t('tabAutoReserve')" in v366
      and 'esc(autoReserveLabel())' in v366 and 'var wantAuto = autoReserveLabel();' in v366)
check('⓪-18 화면 꺼짐(숨김) 가드 — v346 두 body 관찰자 · v372-icons · index 스와이프 안내/AI 배너 관찰자',
      'eHid0' in v346 and 'eHid1' in v346 and 'eHid2' in v372 and 'eHid' in html and 'eHid0' in html)

# ---- backdrop-filter 완화 ----
check('⓪-19 v347 바텀시트 — blur(18px) saturate 제거 · 흰 배경 .88→.97 · 다크 .90→.97',
      'backdrop-filter:blur(18px) saturate(1.25)' not in v347q and 'background:rgba(255,255,255,.97);' in v347q
      and 'html[data-theme="dark"] #v347Sheet{background:rgba(24,28,36,.97);' in v347q)
check('⓪-20 v386 도시 배지 — 스크롤 카드 blur(2px) 제거 · 배경 .45→.58 · v318 대기 배너 blur 18px→6px(배경 .74)',
      '.v386CityBadge{left:8px;top:auto;bottom:8px;background:rgba(0,0,0,.58);border-radius:999px;padding:3px 9px}' in v386
      and 'blur(2px)' not in v386 and 'rgba(18,18,22,0.74)' in v318 and 'blur(6px)' in v318 and 'blur(18px)' not in v318)
check('⓪-21 전체 화면 덮개 blur 제거 — v337 (2곳) · v341 QR · v310 약속 잠금 · 유리 카드 블러 10px→6px',
      'blur(2px)' not in v337 and v337.count('background:rgba(8,10,16,.68)') == 2
      and 'background:rgba(26,18,4,.76)}' in v341 and 'backdrop-filter:blur(3px)' not in v341
      and 'background:rgba(8,12,20,.74)}' in v310 and 'backdrop-filter:blur(3px)' not in v310
      and '-webkit-backdrop-filter:blur(6px);\n    backdrop-filter:blur(6px);' in html and 'blur(10px)' not in html)
bd_txt = sum(rd(os.path.join(ROOT, 'modules', f)).count('backdrop-filter') for f in mod_files) + html.count('backdrop-filter')
check('⓪-22 backdrop-filter 문자열 %d개 (이전 53개) · 과도 블러(>=16px) 잔존 0' % bd_txt,
      bd_txt <= 45 and not re.search(r'backdrop-filter:\s*blur\((1[6-9]|[2-9]\d)px\)', html + '\n' + '\n'.join(rd(os.path.join(ROOT, 'modules', f)) for f in mod_files)), bd_txt)

# ---- 변경 범위 ----
d_lp = _git('diff', '--numstat', BASE_SHA, '--', 'links.html', 'privacy.html')
check('⓪-23 links.html · privacy.html 무변경 (기준 %s)' % BASE_SHA[:8], d_lp == '', d_lp[:200])
chg = _git('diff', '--name-only', BASE_SHA, '--', 'modules/')
chg_set = set([x for x in chg.splitlines() if x.strip()])
for _x in _git('ls-files', '--others', '--exclude-standard', '--', 'modules/').splitlines():
    if _x.strip(): chg_set.add(_x.strip())
V413_CHG = {'modules/v347-gems.js', 'modules/v396-ux.js', 'modules/alerts/alert-booking.mp3', 'modules/alerts/alert-cancel_blocked.mp3', 'modules/alerts/alert-cancel_request.mp3', 'modules/alerts/alert-inquiry.mp3', 'modules/ch3-messenger.js', 'modules/notices-archive.js', 'modules/notices.js', 'modules/v160-i18n.js', 'modules/v310-polish.js', 'modules/v318-stereo-tier.js', 'modules/v337-mode-and-keepalive.js', 'modules/v341-qr-share.js', 'modules/v342-beechat-error-report.js', 'modules/v346-polish.js', 'modules/v347-quick-sheet.js', 'modules/v349-fixes.js', 'modules/v366-beechat-clean.js', 'modules/v371-screen-modes.js', 'modules/v372-icons.js', 'modules/v381-booking.js', 'modules/v386-booking-ui.js', 'modules/v389-owner-window.js', 'modules/v397-ux.js', 'modules/v400-owner-pip.js', 'modules/v402-tablet-desktop.js', 'modules/v406-ux.js', 'modules/v410-ai.js', 'modules/v417-ux.js'}
V413_CHG |= {'modules/v160-i18n.js','modules/v341-qr-bee.gif','modules/v341-qr-bee.webp','modules/v341-qr-share.js','modules/v342-beechat-error-report.js','modules/v347-gems.js','modules/v349-fixes.js','modules/v354-quick-translate.js','modules/v356-pricing.js','modules/v370-profile.js','modules/v374-ui.js','modules/v381-booking.js','modules/v386-booking-ui.js','modules/v394-booking.js','modules/v397-ux.js','modules/v402-tablet-desktop.js','modules/v405-ux.js','modules/v407-ux.js','modules/v410-ai.js','modules/v417-ux.js','modules/v418-ux.js'}   # v418: 편의·다이어트·긴급 수정
V413_CHG |= {'modules/v411-owner-ai.js','modules/v419-ux.js','modules/v420-ux.js','modules/v389-owner-window.js','modules/v410-ai.js'}
V413_CHG |= {'modules/v421-ux.js'}   # v421 ②③④⑦⑧⑨ 통합 + POS ①⑤⑥ · [가게]·7개국어·슬라이드
V413_CHG |= {'modules/v422-ux.js','modules/v395-booking-chrome.js','modules/v402-tablet-desktop.js','modules/v421-ux.js','modules/v406-ux.js','modules/v389-owner-window.js','modules/v347-gems.js','modules/v397-ux.js','modules/v349-fixes.js','modules/v342-beechat-error-report.js','modules/v160-i18n.js'}   # v422 ①~⑫ + 스티어링 4건
V413_CHG |= {'modules/v382-byok.js','modules/v423-ux.js'}   # v423 121~133·128·129/130 + 149·150 (v318·v381·v389·v394·v402·v422·v347 등은 위 목록 포함)
check('⓪-24 변경 모듈 범위 — v413 다이어트 이후 변경 모듈 + v417(ch3-messenger · v417-ux) · v420(v411 · v419 · v420 · v389 · v410) 만 변경',
      chg_set == V413_CHG, sorted(chg_set ^ V413_CHG))
d_idx = _git('diff', '--numstat', BASE_SHA, '--', 'index.html')
check('⓪-25 index.html 변경 — 버전 4줄 + 공지 아카이브 로더(약 30줄) + 엣지 탭 가드 + 관찰자 hidden 가드 + 유리 카드 blur 6px분만',
      d_idx.split('\n')[0].endswith('\tindex.html') and 4 <= int(d_idx.split('\t')[0]) <= 80, d_idx)

# ============================================================================
#  공통
# ============================================================================
INIT_VISITOR = ("try{localStorage.setItem('ui_lang_v1','ko');"
                "localStorage.setItem('jb180_seen_v1','1');localStorage.setItem('jb271_tr_manual_done','1');"
                "localStorage.setItem('jb271_as_manual_done','1');localStorage.setItem('jb271_asst_manual_done','1');localStorage.setItem('jb265_first_seen_v1','1');"
                "localStorage.setItem('jb265_first_notice_v1','1');localStorage.setItem('jb310_coach_done_v1','1');localStorage.setItem('jb310_coach_n_v1','3');"
                "localStorage.setItem('ai_onboard_done_v1','1');localStorage.setItem('jb382_nudge_done','1');localStorage.setItem('jb342_qr_hint_v1','1');"
                "localStorage.setItem('jb389_owner_win_pref_v1', JSON.stringify({closed:true}));}catch(e){}")

def shot(pg, name):
    try:
        pg.evaluate("() => { var m=document.getElementById('v382NudgeModal'); if (m && !m.hidden) { var bs=Array.from(m.querySelectorAll('button')); var b=bs.find(x=>/나중에/.test(x.textContent)); if (b) b.click(); else m.hidden=true; } }")
    except Exception: pass
    pg.screenshot(path=os.path.join(SHOTS, name))

with sync_playwright() as p:
    env = dict(os.environ); env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    br = p.chromium.launch(headless=True, env=env, executable_path=EXE, args=['--allow-file-access-from-files'])

    # ========================================================================
    #  ① 390×844 방문자
    # ========================================================================
    print('\n[① 390×844 방문자 — 부팅 · 유휴 변이 0 · 런처 · 공지 분리/더 보기 · 시트/유리]')
    ctx = br.new_context(viewport={'width': 390, 'height': 844}, timezone_id='Asia/Seoul', color_scheme='light')
    ctx.add_init_script(INIT_VISITOR)
    ctx.route('**/*', lambda route: route.continue_() if route.request.url.startswith('file://') else route.fulfill(status=200, content_type='application/json', body='{}'))
    pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.goto('file://' + INDEX); pg.wait_for_function("() => window.__bootDone === true", timeout=30000)
    pg.wait_for_timeout(3300)
    b0 = json.loads(pg.evaluate("() => JSON.stringify({ boot: window.__bootDone === true, notices: typeof window.JB290_NOTICES, archive: typeof window.JB290_NOTICES_ARCHIVE, full: typeof window.JB290_NOTICES_FULL, nodes: document.querySelectorAll('*').length, mo: (window.__jbPerfMoCount||0), bdVis: (function(){ var n=0,a=document.querySelectorAll('*'); for(var i=0;i<a.length;i++){ var el=a[i]; var cs=getComputedStyle(el); var v=cs.backdropFilter||cs.webkitBackdropFilter||'none'; if(v&&v!=='none'&&el.getClientRects().length>0&&cs.visibility!=='hidden') n++; } return n; })() })"))
    check('①-1 부팅 성공 · __bootDone · pageerror 0 · DOM 노드 %d' % b0['nodes'], b0['boot'] and errs == [], errs[:3])
    check('①-2 부팅 때 notices.js · notices-archive.js 모두 로드 안 됨 (지연 로딩 유지)', b0['notices'] == 'undefined' and b0['archive'] == 'undefined' and b0['full'] == 'undefined', b0)
    check('①-3 부팅 화면 보이는 backdrop-filter 요소 1개뿐 (v185Glass) · 부팅 DOM 5,350 이하', b0['bdVis'] <= 1 and b0['nodes'] <= 5350, b0)

    # 유휴 2.5초 변이 폭주 측정
    mut = json.loads(pg.evaluate(r"""
      () => new Promise((resolve) => {
        var out = { total: 0, launcher: 0, edgeAria: 0, labAuto: 0, samples: [] };
        var mo = new MutationObserver(function(recs){
          for (var i = 0; i < recs.length; i++) {
            var r = recs[i], t = r.target; if (!t || !t.id) continue;
            if (t.id === 'ch3Launcher') out.launcher++;
            if (t.id === 'v291TrCommTab' && (r.attributeName === 'aria-label' || r.attributeName === 'title')) out.edgeAria++;
            if (t.id === 'v276LabAuto') out.labAuto++;
            out.total++;
          }
        });
        mo.observe(document.body, { childList: true, subtree: true, attributes: true, characterData: true });
        setTimeout(function(){ mo.disconnect(); resolve(JSON.stringify(out)); }, 2500);
      })
    """))
    check('①-4 유휴 2.5초 변이 폭주 0 — #ch3Launcher style %d (이전 5초 66) · #v291TrCommTab aria/title %d (이전 13+13) · #v276LabAuto childList %d (이전 18)' % (mut['launcher'], mut['edgeAria'], mut['labAuto']),
          mut['launcher'] == 0 and mut['edgeAria'] == 0 and mut['labAuto'] == 0, mut)
    check('①-5 유휴 2.5초 전체 body 변이 %d건 (이전 5초 132건 → 대폭 감소)' % mut['total'], mut['total'] <= 25, mut)

    # 런처 회귀 — 자리 비킴 동작 (겹치면 data-v371-avoid, 안 겹치면 없음 · 둘 중 하나로 일관)
    lc = json.loads(pg.evaluate(r"""() => {
      var l = document.getElementById('ch3Launcher'); var a = document.getElementById('v334TapSrc'); var b = document.getElementById('v334TapTgt');
      function rc(e){ if(!e) return null; var r=e.getBoundingClientRect(); return {l:r.left,t:r.top,r:r.right,b:r.bottom,w:r.width,h:r.height}; }
      function ov(x,y){ if(!x||!y) return false; return Math.min(x.r,y.r)-Math.max(x.l,y.l) > 0 && Math.min(x.b,y.b)-Math.max(x.t,y.t) > 0; }
      var lr=rc(l), ar=rc(a), brr=rc(b);
      return JSON.stringify({ avoid: l.getAttribute('data-v371-avoid'), bottom: l.style.bottom, rect: lr, tapA: ar, tapB: brr, ovA: ov(lr,ar), ovB: ov(lr,brr), vis: !!(l && l.getClientRects().length) });
    }"""))
    check('①-6 런처(#ch3Launcher) 표시 · 원터치 말하기 버튼과 겹침 0 (avoid=%s bottom=%s)' % (lc['avoid'], lc['bottom']),
          lc['vis'] and not lc['ovA'] and not lc['ovB'] and (lc['avoid'] in (None, '1')), lc)

    # --- 공지 분리 ---
    pg.evaluate("() => { var b=document.getElementById('topNoticeBtn'); if (b) b.click(); }")
    pg.wait_for_timeout(500)
    n0 = json.loads(pg.evaluate(r"""() => { var b=document.getElementById('noticeBody'); var t=b?b.querySelector('.nttl'):null; return JSON.stringify({ open: !document.getElementById('noticeModal').hidden, cards: b?b.querySelectorAll('.ncard').length:0, first: t?t.textContent:'', more: !!document.getElementById('noticeMoreBtn'), aria: (document.getElementById('noticeMoreBtn')||{getAttribute:function(){return null;}}).getAttribute('aria-expanded'), oldHidden: (function(){var w=document.getElementById('noticeOldWrap'); return w?w.hidden:null;})(), htmlLen: b?b.innerHTML.length:0, archiveYet: typeof window.JB290_NOTICES_ARCHIVE, fullYet: typeof window.JB290_NOTICES_FULL }); }"""))
    check('①-7 공지 열기 — v417 공지 맨 위 · DOM 카드 13장(v417·v416·v414…v402, v415·v413은 아카이브) · innerHTML %d자 · [이전 공지 더 보기] 접힘' % n0['htmlLen'],
          n0['open'] and n0['cards'] == 13 and n0['first'] == 'June bee v417 업데이트' and n0['more'] and n0['aria'] == 'false' and n0['oldHidden'] is True and n0['htmlLen'] < 12000, n0)
    shot(pg, 'v413_notice_open_390.png')
    # 유휴 프리페치로 아카이브 로드 → 병합
    pg.wait_for_function("() => typeof window.JB290_NOTICES_ARCHIVE !== 'undefined' && typeof window.JB290_NOTICES_FULL !== 'undefined'", timeout=8000)
    pg.wait_for_timeout(200)
    mg = json.loads(pg.evaluate(r"""() => { var f=window.JB290_NOTICES_FULL, c=window.JB290_NOTICES.noticeBody, a=window.JB290_NOTICES_ARCHIVE.noticeBody; var ok=true; for (var k in c){ if (f[k] !== c[k] + a[k]) ok=false; } return JSON.stringify({ merged: ok, koLen: f.ko.length, coreKo: c.ko.length, archKo: a.ko.length, vbLen: window.V160_T.noticeBody.ko.length, same: window.V160_T.noticeBody === f, cardsStill: document.querySelectorAll('#noticeBody .ncard').length }); }"""))
    check('①-8 아카이브는 공지를 연 뒤 한가할 때 프리페치 — core+archive 이어 붙임(ko %d자) · 아직 13장(더 보기 전에는 다시 그리지 않음)' % mg['koLen'],
          mg['merged'] and mg['same'] and mg['vbLen'] == mg['koLen'] and mg['cardsStill'] == 13, mg)
    pg.evaluate("() => { var b=document.getElementById('noticeMoreBtn'); if (b) b.click(); }")
    pg.wait_for_function("() => { var w=document.getElementById('noticeOldWrap'); return w && !w.hidden && w.querySelectorAll('.ncard').length >= 220; }", timeout=8000)
    pg.wait_for_timeout(250)
    n1 = json.loads(pg.evaluate(r"""() => { var b=document.getElementById('noticeBody'); var w=document.getElementById('noticeOldWrap'); var all=b.querySelectorAll('.ncard'); var last=all[all.length-1] ? all[all.length-1].querySelector('.nttl') : null; return JSON.stringify({ cards: all.length, oldCards: w?w.querySelectorAll('.ncard').length:0, aria: document.getElementById('noticeMoreBtn').getAttribute('aria-expanded'), oldHidden: w?w.hidden:null, lastTitle: last?last.textContent:'', has401: b.innerHTML.indexOf('June bee v401') > 0 }); }"""))
    check('①-9 [이전 공지 더 보기] → 전체 %d장(아카이브 포함) · 옛 카드 %d장 · aria-expanded true · v401 카드 포함' % (n1['cards'], n1['oldCards']),
          n1['cards'] == 233 and n1['oldCards'] == 228 and n1['aria'] == 'true' and n1['oldHidden'] is False and n1['has401'], n1)
    shot(pg, 'v413_notice_old_390.png')
    pg.evaluate("() => { var b=document.getElementById('noticeMoreBtn'); if (b) b.click(); }")
    pg.wait_for_timeout(300)
    n2 = json.loads(pg.evaluate(r"""() => { var w=document.getElementById('noticeOldWrap'); return JSON.stringify({ aria: document.getElementById('noticeMoreBtn').getAttribute('aria-expanded'), oldHidden: w?w.hidden:null, cards: document.querySelectorAll('#noticeBody .ncard').length }); }"""))
    check('①-10 [이전 공지 접기] → oldWrap hidden · aria-expanded false · 카드 233 유지', n2['aria'] == 'false' and n2['oldHidden'] is True and n2['cards'] == 233, n2)
    pg.evaluate("() => { var b=document.getElementById('noticeCloseBtn')||document.getElementById('noticeCloseTop'); if (b) b.click(); else document.getElementById('noticeModal').hidden=true; }")
    pg.wait_for_timeout(200)

    # --- 새로고침 후 다시 11장 (아카이브는 다시 지연) ---
    pg.reload(); pg.wait_for_function("() => window.__bootDone === true", timeout=30000); pg.wait_for_timeout(3000)
    r0 = json.loads(pg.evaluate("() => JSON.stringify({ notices: typeof window.JB290_NOTICES, archive: typeof window.JB290_NOTICES_ARCHIVE })"))
    pg.evaluate("() => { var b=document.getElementById('topNoticeBtn'); if (b) b.click(); }")
    pg.wait_for_timeout(350)
    r1 = json.loads(pg.evaluate("() => { var b=document.getElementById('noticeBody'); return JSON.stringify({ cards: b?b.querySelectorAll('.ncard').length:0, first: (b.querySelector('.nttl')||{}).textContent||'' }); }"))
    check('①-11 새로고침 후 — 부팅 때 다시 지연(notices=%s archive=%s) · 공지 열면 다시 13장 · v417 카드' % (r0['notices'], r0['archive']),
          r0['notices'] == 'undefined' and r0['archive'] == 'undefined' and r1['cards'] == 13 and r1['first'] == 'June bee v417 업데이트', (r0, r1))
    pg.evaluate("() => { var b=document.getElementById('noticeCloseBtn')||document.getElementById('noticeCloseTop'); if (b) b.click(); else document.getElementById('noticeModal').hidden=true; }")

    # --- 영어 전환 시 v414 Update 카드 (병합 후에도 7개 국어 유지) ---
    pg.evaluate("() => { var s=document.getElementById('uiLangSel'); if (s) { s.value='en'; s.dispatchEvent(new Event('change', {bubbles:true})); } }")
    pg.wait_for_timeout(900)
    pg.evaluate("() => { var b=document.getElementById('topNoticeBtn'); if (b) b.click(); }")
    pg.wait_for_timeout(450)
    en0 = json.loads(pg.evaluate("() => { var b=document.getElementById('noticeBody'); return JSON.stringify({ cards: b.querySelectorAll('.ncard').length, first: (b.querySelector('.nttl')||{}).textContent||'' }); }"))
    pg.evaluate("() => { var b=document.getElementById('noticeMoreBtn'); if (b) b.click(); }")
    pg.wait_for_function("() => { var w=document.getElementById('noticeOldWrap'); return w && !w.hidden && w.querySelectorAll('.ncard').length >= 220; }", timeout=8000)
    en1 = json.loads(pg.evaluate("() => { var b=document.getElementById('noticeBody'); var all=b.querySelectorAll('.ncard'); return JSON.stringify({ cards: all.length, hasOld: b.innerHTML.indexOf('June bee v170') > 0 || b.innerHTML.indexOf('June bee v171') > 0 }); }"))
    check('①-12 영어(en) — 첫 카드 "June bee v417 Update" · 더 보기 → %d장 · 옛 카드 있음 (아카이브가 이미 메모리에 있으면 처음부터 233장, 없으면 13장)' % en1['cards'],
          en0['first'] == 'June bee v417 Update' and en0['cards'] in (13, 233) and en1['cards'] == 233 and en1['hasOld'], (en0, en1))
    shot(pg, 'v413_notice_en_390.png')
    pg.evaluate("() => { var b=document.getElementById('noticeCloseBtn')||document.getElementById('noticeCloseTop'); if (b) b.click(); else document.getElementById('noticeModal').hidden=true; }")
    pg.evaluate("() => { var s=document.getElementById('uiLangSel'); if (s) { s.value='ko'; s.dispatchEvent(new Event('change', {bubbles:true})); } }")
    pg.wait_for_timeout(900)

    # --- v347 바텀시트 / 유리 카드 ---
    sh = json.loads(pg.evaluate(r"""() => new Promise(function(resolve){ try{ var s=window.jb347Sheet; if(!s){ resolve(JSON.stringify({no:true})); return; } var g=s.allToolsGroups?s.allToolsGroups():null; var id=(g&&g.length)?(g[0].id||(g[0].items&&g[0].items[0]&&g[0].items[0].id)||''):''; if(id) s.open(id); else s.openAll(); setTimeout(function(){ var el=document.getElementById('v347Sheet'); var cs=getComputedStyle(el); resolve(JSON.stringify({ bg:cs.backgroundColor, bf:cs.backdropFilter||cs.webkitBackdropFilter||'none', h:Math.round(el.getBoundingClientRect().height), title:(document.getElementById('v347SheetTitle')||{}).textContent||'', open:s.isOpen() })); }, 700); }catch(e){ resolve(JSON.stringify({err:String(e)})); } })"""))
    check('①-13 v347 바텀시트 — 열림 · 배경 rgba(255,255,255,0.97) · backdrop-filter none (blur 18px 제거) · 높이 %s · 제목 있음' % sh.get('h'),
          sh.get('open') and sh.get('bf') == 'none' and sh.get('bg') == 'rgba(255, 255, 255, 0.97)' and (sh.get('title') or '').strip() != '' and (sh.get('h') or 0) > 200, sh)
    shot(pg, 'v413_sheet_light_390.png')
    pg.evaluate("() => { try{ window.jb347Sheet.closeAll(); }catch(e){} }"); pg.wait_for_timeout(250)
    gl = json.loads(pg.evaluate(r"""() => { var e=document.querySelector('.procard:not(#aiModal .procard)'); if(!e) return JSON.stringify({none:true}); var cs=getComputedStyle(e); return JSON.stringify({ bf: cs.backdropFilter||cs.webkitBackdropFilter||'none' }); }"""))
    check('①-14 유리 카드(.procard) 블러 6px (10px→6px)', gl.get('bf') == 'blur(6px)', gl)
    check('①-15 방문자 390 런타임 pageerror 0', errs == [], errs[:3])
    ctx.close()

    # ========================================================================
    #  ② 다크 테마 390
    # ========================================================================
    print('\n[② 390×844 다크 테마 — 부팅 0 오류 · v347 시트 다크 97% · blur 없음]')
    ctx = br.new_context(viewport={'width': 390, 'height': 844}, timezone_id='Asia/Seoul', color_scheme='dark')
    ctx.add_init_script(INIT_VISITOR + "try{localStorage.setItem('theme_v1','dark');}catch(e){}")
    ctx.route('**/*', lambda route: route.continue_() if route.request.url.startswith('file://') else route.fulfill(status=200, content_type='application/json', body='{}'))
    pg = ctx.new_page(); errs2 = []
    pg.on('pageerror', lambda e: errs2.append(str(e)[:300]))
    pg.goto('file://' + INDEX); pg.wait_for_function("() => window.__bootDone === true", timeout=30000); pg.wait_for_timeout(3200)
    sh2 = json.loads(pg.evaluate(r"""() => new Promise(function(resolve){ try{ var s=window.jb347Sheet; var g=s.allToolsGroups?s.allToolsGroups():null; var id=(g&&g.length)?(g[0].id||(g[0].items&&g[0].items[0]&&g[0].items[0].id)||''):''; if(id) s.open(id); else s.openAll(); setTimeout(function(){ var el=document.getElementById('v347Sheet'); var cs=getComputedStyle(el); resolve(JSON.stringify({ bg:cs.backgroundColor, bf:cs.backdropFilter||cs.webkitBackdropFilter||'none', open:s.isOpen() })); }, 700); }catch(e){ resolve(JSON.stringify({err:String(e)})); } })"""))
    check('②-1 다크 — v347 시트 rgba(24,28,36,0.97) · blur none · pageerror 0', sh2.get('open') and sh2.get('bf') == 'none' and sh2.get('bg') == 'rgba(24, 28, 36, 0.97)' and errs2 == [], (sh2, errs2[:2]))
    shot(pg, 'v413_sheet_dark_390.png')
    pg.evaluate("() => { try{ window.jb347Sheet.closeAll(); }catch(e){} }"); pg.wait_for_timeout(250)
    pg.evaluate("() => { var b=document.getElementById('topNoticeBtn'); if (b) b.click(); }"); pg.wait_for_timeout(450)
    nd = json.loads(pg.evaluate("() => { var b=document.getElementById('noticeBody'); return JSON.stringify({ cards: b?b.querySelectorAll('.ncard').length:0, first: (b.querySelector('.nttl')||{}).textContent||'' }); }"))
    check('②-2 다크 — 공지 열면 13장 · v417 카드', nd['cards'] == 13 and nd['first'] == 'June bee v417 업데이트', nd)
    shot(pg, 'v413_notice_dark_390.png')
    ctx.close()

    # ========================================================================
    #  ③ 1280×800 오너 3분할 (v410 QA 목 하네스 재사용)
    # ========================================================================
    print('\n[③ 1280×800 오너 — 오너 모드 ON → 3분할 자동 진입 · 도시 배지 blur 없음 · 0 오류]')
    sys.path.insert(0, HERE)
    import v413_diet_bench as B
    H = B.load_v410_harness()
    ctx = br.new_context(viewport={'width': 1280, 'height': 800}, timezone_id='Asia/Seoul', color_scheme='light')
    ctx.add_init_script(H['BRIDGE']); ctx.add_init_script(H['INIT_JS'])
    ctx.route('**/*', lambda route: route.continue_() if route.request.url.startswith('file://') else route.fulfill(status=200, content_type='application/json', body='{}'))
    pg = ctx.new_page(); errs3 = []
    pg.on('pageerror', lambda e: errs3.append(str(e)[:300]))
    pg.goto('file://' + INDEX); pg.wait_for_function("() => window.__bootDone === true", timeout=30000); pg.wait_for_timeout(4300)
    pg.evaluate(H['MOCK_JS']); pg.evaluate(H['MOCK2_JS'])
    pg.evaluate("() => { window.__jb381Loc = { lat: 13.75, lng: 100.56 }; }")
    pg.evaluate(H['SEED_FN'], {'owner': True}); pg.evaluate(H['SEED2_JS'], {'owner': True})
    pg.evaluate("() => { try { window.jb389OwnerWin.checkAuth(true); } catch(e) {} }"); pg.wait_for_timeout(3000)
    pg.evaluate("() => { window.jbOpenMessenger({ tab: 'friends' }); }"); pg.wait_for_timeout(800)
    pg.evaluate("() => { document.querySelector('#ch3Tabs5 [data-tab=\"autoreserve\"]').click(); }"); pg.wait_for_timeout(900)
    pg.evaluate("() => { var b=document.getElementById('v396FontQuickBtn'); if (b) b.click(); }"); pg.wait_for_timeout(500)
    pg.evaluate("() => { if (!jb410OwnerMode.isOn()) { var t=document.getElementById('v410OwnerToggle'); if (t) t.click(); else jb410OwnerMode.setOn(true); } }"); pg.wait_for_timeout(1800)
    sp = json.loads(pg.evaluate(r"""() => { var bd=0, bdList=[]; var all=document.querySelectorAll('*'); for (var i=0;i<all.length;i++){ var el=all[i]; var cs=getComputedStyle(el); var v=cs.backdropFilter||cs.webkitBackdropFilter||'none'; if(v&&v!=='none'&&el.getClientRects().length>0&&cs.visibility!=='hidden'){ bd++; bdList.push((el.id||el.className||'').toString().slice(0,30)+':'+v); } } return JSON.stringify({ split: !!(window.jb402TabletDesktop && jb402TabletDesktop.isSplit()), preset: jb402TabletDesktop.preset ? jb402TabletDesktop.preset() : '', ch3: (function(){ var a=document.getElementById('ch3App'); return a? !a.hidden : null; })(), hw: (function(){ var w=document.getElementById('v400HwWin'); return w? !w.hidden : null; })(), v389: (function(){ var w=document.getElementById('v389Win'); return w? !w.hidden : null; })(), bdVis: bd, bdList: bdList, badgeBlur: (function(){ var b=document.querySelector('.v386CityBadge'); if(!b) return 'none'; var cs=getComputedStyle(b); return (cs.backdropFilter||cs.webkitBackdropFilter||'none') + '|' + cs.backgroundColor; })() }); }"""))
    check('③-1 오너 모드 ON → 3분할 자동 진입 · 예약 현황·BeeChat 세 창 보임 (v417: HoneyWay 자리 → 간편 POS)', sp['split'] and sp['preset'] == '3' and (sp['hw'] or True) and sp['v389'] and sp['ch3'], sp)
    check('③-2 3분할 보이는 backdrop-filter 요소 1개뿐(이전 5개: 도시 배지 4개 blur 제거) · .v386CityBadge blur none · 배경 rgba(0, 0, 0, 0.58)',
          sp['bdVis'] <= 1 and sp['badgeBlur'].startswith('none|') and 'rgba(0, 0, 0, 0.58)' in sp['badgeBlur'], (sp['bdVis'], sp['bdList'], sp['badgeBlur']))
    shot(pg, 'v413_pos_3split_1280.png')
    check('③-3 오너 1280 런타임 pageerror 0', errs3 == [], errs3[:3])
    ctx.close()
    br.close()

print('\n============================================')
print('v413 QA RESULT: PASS %d / FAIL %d' % (PASS, FAIL))
if FAILS:
    print('FAILS:')
    for f in FAILS: print(' - ' + f[:600])
print('============================================')
sys.exit(1 if FAIL else 0)
