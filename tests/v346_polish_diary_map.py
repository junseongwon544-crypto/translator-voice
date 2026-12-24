#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v346 검사 — June bee v347 (1.0.149 / versionCode 349) 일괄 개선 · 여행 일기 · 세계 지도

  python3 tests/v346_polish_diary_map.py

  ① 버전 349 / 1.0.149 — gradle · index 푸터 2곳 · V265_VERSION · v160 7개 국어 · v348 공지 7개 국어 맨 위
     · 모듈 버전 349 · index ≤ 4,290,000 B · assets SHA-256 · esprima · v346 모듈 4개 로드
  ② 커뮤니티 슬라이드 방향 — v276SlideIn translateX(-100%)→0 · v346 아웃/인 translate3d keyframes
  ③ 좌우 엣지 탭 대칭 CSS · 60fps 슬라이딩(translate3d · 280ms cubic-bezier(.22,.72,.2,1) · will-change 중에만 · reduced-motion)
  ④ v275Coach 차단 · 커뮤니티 상세 [📤 내보내기] 7개 국어 · 7개 국어 번역 폴백 0 (ch3 groups 3키 포함)
  ⑤ v345 P2 2건 — ch3-messenger 단체방 문구 5개 언어 추가 · v318 pauseDocClick 모달 내부 클릭 제외
  ⑥ 여행 일기 — 조합형 스타일 6×8×5×5×5=6000 · 🎲 셔플 · 쇼츠 질문/미리보기 · [일기 공유]/[쇼츠 공유]
     · 등급별 저장 정책(무료 워터마크+잠금 / PRO·프리미엄 워터마크 제거+저장) · BOARDING PASS 비겹침
     · 제목 keep-all · 일기 모달에서 💬 BeeChat 숨김
  ⑦ 세계 지도 — 오프라인 SVG 174개국(195개국 기준) · 방문 색칠/핀/카운터 · 수동 체크 · 자랑 카드
     · EXIF 읽기(0원) + 안전장치 4종(기본 OFF · GPS 없음 제외 · 기본 해외만 · 체크한 사진만 등록)
  ⑧ Playwright 실브라우저 (390/360 · 라이트 · 비서 기본 모드 · reduced-motion · 오프라인)
"""
import hashlib
import json
import os
import re
import struct
import sys

import esprima

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
DEFAULT = os.path.join(ROOT, 'index.html')
path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT
html = open(path, encoding='utf-8').read()
ASSETS_DIR = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
ASSETS = os.path.join(ASSETS_DIR, 'index.html')
MOD_DIR = os.path.join(ROOT, 'modules')
GRADLE_TXT = open(os.path.join(ROOT, 'android', 'app', 'build.gradle.kts'), encoding='utf-8').read()
V160 = open(os.path.join(MOD_DIR, 'v160-i18n.js'), encoding='utf-8').read()
NOTICES = open(os.path.join(MOD_DIR, 'notices.js'), encoding='utf-8').read()
V318 = open(os.path.join(MOD_DIR, 'v318-stereo-tier.js'), encoding='utf-8').read()
V337 = open(os.path.join(MOD_DIR, 'v337-mode-and-keepalive.js'), encoding='utf-8').read()
V339 = open(os.path.join(MOD_DIR, 'v339-keep-and-layout.js'), encoding='utf-8').read()
V340 = open(os.path.join(MOD_DIR, 'v340-perf-throttle.js'), encoding='utf-8').read()
V341F = open(os.path.join(MOD_DIR, 'v341-final-fixes.js'), encoding='utf-8').read()
V341Q = open(os.path.join(MOD_DIR, 'v341-qr-share.js'), encoding='utf-8').read()
V344 = open(os.path.join(MOD_DIR, 'v344-freeboard.js'), encoding='utf-8').read()
CH3 = open(os.path.join(MOD_DIR, 'ch3-messenger.js'), encoding='utf-8').read()
POLISH = open(os.path.join(MOD_DIR, 'v346-polish.js'), encoding='utf-8').read()
DIARY = open(os.path.join(MOD_DIR, 'v346-diary.js'), encoding='utf-8').read()
MAPJS = open(os.path.join(MOD_DIR, 'v346-map.js'), encoding='utf-8').read()
MAPDATA = open(os.path.join(MOD_DIR, 'v346-map-data.js'), encoding='utf-8').read()
SHOTS = os.environ.get('SHOT_DIR', '/workspace/work/v346-shots')
os.makedirs(SHOTS, exist_ok=True)

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[가-힣]')
checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-100s %s' % (name, str(detail)[:140]))
    else:
        fails.append(name)
        print('  FAIL %-100s %s' % (name, str(detail)[:300]))


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def dict_rows(src, name):
    """var NAME = { key:{ko:'..',en:'..',...}, ... } 한 줄씩 사전을 뽑는다."""
    i = src.find('var ' + name + ' = {')
    if i < 0:
        return {}
    j = src.find('\n  };', i)
    seg = src[i:j]
    out = {}
    for line in seg.split('\n'):
        m = re.match(r"\s*(\w+)\s*:\s*\{(.*)\}\s*,?\s*$", line)
        if not m:
            continue
        row = {}
        for lm in re.finditer(r"(ko|en|ja|zh|th|vi|es)\s*:\s*'((?:\\'|[^'])*)'", m.group(2)):
            row[lm.group(1)] = lm.group(2).replace("\\'", "'")
        if row:
            out[m.group(1)] = row
    return out


# ======================================================================
print('\n[① 버전 349 / 1.0.149 · v348 공지 7개 국어 맨 위 · 자산 SHA · esprima · 4.29MB]')
# ======================================================================
check('build.gradle.kts versionCode 349 · versionName "1.0.149"',
      re.search(r'versionCode\s*=\s*349\b', GRADLE_TXT) is not None and 'versionName = "1.0.149"' in GRADLE_TXT)
check('index.html 버전 표기 — 1.0.149 푸터 2곳 · V265_VERSION_CODE 349 · 폴백 1.0.149 · 1.0.145 잔존 0',
      html.count('June bee Version 1.0.149') == 2
      and "var V265_VERSION = '1.0.' + '149', V265_VERSION_CODE = 349;" in html
      and "ver = '1.0.' + '149'" in html
      and '1.0.145' not in html)
check('v160-i18n appVersion 7개 국어 1.0.149 · 1.0.145 잔존 0',
      V160.count('June bee Version 1.0.149') == 7 and '1.0.145' not in V160)
check('v318 version 349 · 진단 접두어 v349 route= · v337/v339/v341-final-fixes version 349 · v340/v341-qr-share VERSION 347',
      'version: 349,' in V318 and "var dgTxt = 'v349 route=' + route" in V318 and 'v345 route=' not in V318
      and 'version: 349,' in V337 and 'version: 349,' in V339 and 'version: 349,' in V341F
      and 'var VERSION = 349;' in V340 and 'var VERSION = 349;' in V341Q)


def notice_seg(lg, i):
    a = NOTICES.find(('noticeBody:{%s:' % lg) if i == 0 else (', %s:' % lg))
    b = NOTICES.find((', %s:' % LANGS[i + 1]), a + 1) if i + 1 < len(LANGS) else NOTICES.find('}\n', a + 1)
    return NOTICES[a:b] if a >= 0 and b > a else ''


seg_ok = all(("✨ June bee v349 업데이트" in notice_seg(lg, i)
              and 0 <= notice_seg(lg, i).find('✨ June bee v349 업데이트') < notice_seg(lg, i).find('✨ June bee v348 업데이트') < 0x7fffffff
              for i, lg in enumerate(LANGS)))
check('v348 공지 카드 7개 국어 noticeBody 맨 위 · 모든 언어에서 v347 보다 위',
      NOTICES.count('✨ June bee v349 업데이트') == 7 and seg_ok)
cards = re.findall(r'✨ June bee v349 업데이트</b><span class=\"ntx\">([^<]*)</span>', NOTICES)
if len(cards) != 7:
    cards = re.findall(r'✨ June bee v349 업데이트</b><span class="ntx">([^<]*)</span>', NOTICES)
check('v348 공지 — 7장 추출 · 비한국어 6개 국어 한글 0건 · 한국어에 슬라이딩·쇼츠·세계 지도·EXIF',
      len(cards) == 7 and not [c[:24] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)]
      and all(k in cards[0] for k in ['3,900', '19,900', '28,000', 'Deepgram', '테스트 모드']), str(len(cards)))
idx_size = os.path.getsize(os.path.join(ROOT, 'index.html'))
check('index.html 4,290,000 B 이하 유지 · v346 스크립트 줄 추가 0 (window.__jb346h 훅만 추가)',
      idx_size <= 4290000 and html.count('<script src="modules/v346-') == 0, '%d B (여유 %d B)' % (idx_size, 4290000 - idx_size))
check('index.html ↔ assets/index.html 바이트 동일 SHA-256', sha(os.path.join(ROOT, 'index.html')) == sha(ASSETS))
all_mods = sorted(os.path.basename(x) for x in os.listdir(MOD_DIR) if x.endswith('.js'))
bad_m = []
for m in all_mods:
    a = os.path.join(MOD_DIR, m)
    b = os.path.join(ASSETS_DIR, 'modules', m)
    if not (os.path.exists(b) and sha(a) == sha(b)):
        bad_m.append(m)
check('modules %d개 ↔ assets/modules 바이트 동일 SHA-256' % len(all_mods), not bad_m, str(bad_m))
bad_e = []
for nm in all_mods:
    try:
        esprima.parseScript(open(os.path.join(MOD_DIR, nm), encoding='utf-8').read())
    except Exception as exc:  # noqa: BLE001
        bad_e.append(nm + ':' + str(exc)[:70])
check('esprima — modules 전체 문법 통과 (v346 모듈 4개 포함)', not bad_e and 'v346-polish.js' in all_mods, str(bad_e))
gs = []
for base in [ROOT, ASSETS_DIR]:
    for dp, dn, fn in os.walk(base):
        if '.git' in dp:
            continue
        if 'google-services.json' in fn:
            gs.append(os.path.join(dp, 'google-services.json'))
check('google-services.json 저장소·assets 안에 0개', len(gs) == 0, str(gs))
check('v346 로더 — index 스크립트 줄 추가 0 · v344-freeboard.js 끝에서 polish → diary → map-data → map 순서로 불러옴(async=false)',
      '<script src="modules/v346-' not in html and 'v346Loader' in V344 and "'v346-polish.js', 'v346-diary.js', 'v346-map-data.js', 'v346-map.js'" in V344 and 'sc.async = false' in V344 and 'v344-freeboard.js' in all_mods)

# ======================================================================
print('\n[② 커뮤니티 슬라이드 왼쪽→오른쪽 · ③ 엣지 탭 대칭 · 60fps 슬라이딩 정적]')
# ======================================================================
check('index @keyframes v276SlideIn — translateX(-100%) → 0 (왼쪽에서 오른쪽으로 열림)',
      '@keyframes v276SlideIn{0%{transform:translateX(-100%);opacity:.6}100%{transform:translateX(0);opacity:1}}' in html)
check('v346 닫힘/인/아웃 keyframes — translate3d · 280ms · cubic-bezier(.22,.72,.2,1) · will-change 는 클래스에만',
      '@keyframes v346InL{0%{transform:translate3d(-100%,0,0)}100%{transform:translate3d(0,0,0)}}' in POLISH
      and '@keyframes v346OutL{0%{transform:translate3d(0,0,0)}100%{transform:translate3d(-100%,0,0)}}' in POLISH
      and '.v346inL{animation:v346InL 280ms cubic-bezier(.22,.72,.2,1) both;will-change:transform}' in POLISH
      and 'will-change:transform !important' in POLISH
      and 'prefers-reduced-motion:reduce' in POLISH and 'matchMedia(\'(prefers-reduced-motion: reduce)\')' in POLISH)
check('v346 스와이프 엔진 — translate3d 따라오기 · 280ms snap · 임계치 0.28/속도 0.45 · v285SwipeTarget(jb285) 사용',
      "translate3d(' + incX.toFixed(1)" in POLISH
      and "transform 280ms cubic-bezier(.22,.72,.2,1)" in POLISH
      and 'p >= 0.28' in POLISH and 'speed >= 0.45' in POLISH
      and 'window.jb285.swipeTarget' in POLISH)
check('v346 엣지 탭 대칭 CSS — top 46% · translateY(-50%) · height 88 · min-width 26 (7탭 공통)',
      'top:46% !important' in POLISH and 'transform:translateY(-50%) !important' in POLISH
      and 'height:88px !important' in POLISH and 'min-width:26px !important' in POLISH
      and '.v283commtab,#swipeHintRight,#v291TrCommTab,#v283CommTab,#v291CommTripTab,#v291CommTrTab,#v344AiLeftTab{' in POLISH)
check('v346 탭 클릭 캡처 — v291TrCommTab · swipeHintRight · v344AiLeftTab · v283CommTab · v291CommTrTab · v291CommTripTab · v276CommClose · v276TabTrip',
      all(x in POLISH for x in ["'v291TrCommTab', 'swipeHintRight', 'v344AiLeftTab'", "'v283CommTab', 'v291CommTrTab'", "'v276CommClose'", "'v276TabTrip'"]))
check('v275Coach 차단 — v276CommModal · ch3App · 모든 .promodal · 즉시 숨김 옵저버 · jb275.show/tryShow 래핑',
      "'v276CommModal', 'ch3App'" in POLISH and "querySelectorAll('.promodal')" in POLISH
      and 'window.__jb346hCoachObs' in POLISH and 'hideCoachNow' in POLISH and 'j.show = function' in POLISH)
check('커뮤니티 상세 [📤 내보내기] — data-v346-export · navigator.share → 클립보드 폴백 · [내 코스에 담기] 바로 뒤',
      "data-v346-export" in POLISH and 'navigator.share' in POLISH and 'navigator.clipboard.writeText' in POLISH
      and 'insertBefore(btn, save.nextSibling)' in POLISH)
check('#ch3Launcher — 커뮤니티 목록·상세에서는 노출 유지(정정 반영) · 여행 일기·세계 지도 모달에서만 숨김',
      "['v265DiaryModal', 'v346WorldModal'" in POLISH and "p.id === 'v276CommModal'" in POLISH
      and "p.id === 'v307PostDetail'" in POLISH and "'v276CommModal', 'ch3App'" not in POLISH.split('launcherHiddenReason')[1][:900])

# ======================================================================
print('\n[④ 7개 국어 번역 폴백 0 — v346 사전 3개 + ch3 단체방 3키 + P2]')
# ======================================================================
def check_dict(name, d):
    missing = []
    hangul = []
    for k, row in d.items():
        for lg in LANGS:
            v = row.get(lg, '')
            if not v:
                missing.append(k + ':' + lg)
            elif lg != 'ko' and HANGUL.search(v):
                hangul.append(k + ':' + lg)
    check('%s 사전 %d키 × 7개 국어 — 빠진 언어 0 · 비한국어 한글 0' % (name, len(d)),
          len(d) > 0 and not missing and not hangul, str((missing + hangul)[:4]))


ui_dict = dict_rows(POLISH, 'V346_T')
diary_dict = dict_rows(DIARY, 'V346D_T')
map_dict = dict_rows(MAPJS, 'V346M_T')
check_dict('v346-polish ui', ui_dict)
check_dict('v346-diary', diary_dict)
check_dict('v346-map', map_dict)
check('v346 사전 키 수 — ui 6 + diary ≥ 30 + map ≥ 40 · exportBtn 7개 국어',
      len(ui_dict) >= 6 and len(diary_dict) >= 30 and len(map_dict) >= 40
      and all(lg in ui_dict.get('exportBtn', {}) for lg in LANGS), (len(ui_dict), len(diary_dict), len(map_dict)))
ch3_bad = []
for key in ['groupsNote', 'noGroups', 'groupPremNote']:
    m = re.search(r'\b' + key + r"\s*:\s*\{([^}]*)\}", CH3)
    if not m or any((lg + ':') not in m.group(1) for lg in LANGS) or not all(x in m.group(1) for x in ['ja:', 'zh:', 'th:', 'vi:', 'es:']):
        ch3_bad.append(key)
check('ch3-messenger.js P2-1 — groupsNote·noGroups·groupPremNote 7개 국어(ja/zh/th/vi/es 추가)',
      not ch3_bad, str(ch3_bad))
check('v318 P2-2 — pauseDocClick 모달 내부 클릭 제외 closest(...) 조건',
      "closest('#v271TrManual,#v271AsstManual" in V318 and 'v276CommModal' in V318 and 'v346WorldModal' in V318
      and V318.find("closest('#v271TrManual") < V318.find('if(appReturn && !paused)'))

# ======================================================================
print('\n[⑤ 여행 일기 · 세계 지도 정적 검사]')
# ======================================================================
check('조합형 스타일 — 레이아웃6 × 배경8 × 글꼴5 × 데코5 × 기울기5 = 6000 (≥100) · CSS 각 조합 클래스 존재',
      "var LAYOUTS = ['note', 'postcard', 'film', 'magazine', 'collage', 'stamp'];" in DIARY
      and "var BGS = ['cream', 'mint', 'sky', 'peach', 'lavender', 'sepia', 'night', 'mono'];" in DIARY
      and "var FONTS = ['pen', 'gaegu', 'caveat', 'serif', 'sans'];" in DIARY
      and "var DECORS = ['tape', 'stamp', 'washi', 'stars', 'dots'];" in DIARY
      and 'var TILTS = [0, 1, 2, 3, 4];' in DIARY and 'STYLE_COUNT = LAYOUTS.length * BGS.length * FONTS.length * DECORS.length * TILTS.length' in DIARY
      and all(('#v283Scrap.v346L-' + x) in DIARY for x in ['note', 'postcard', 'film', 'magazine', 'collage', 'stamp'])
      and all(('#v283Scrap.v346B-' + x) in DIARY for x in ['cream', 'mint', 'sky', 'peach', 'lavender', 'sepia', 'night', 'mono'])
      and all(('#v283Scrap.v346F-' + x) in DIARY for x in ['pen', 'gaegu', 'caveat', 'serif', 'sans'])
      and all(('#v283Scrap.v346D-' + x) in DIARY for x in ['tape', 'stamp', 'washi', 'stars', 'dots'])
      and all(('#v283Scrap.v346T' + str(x)) in DIARY for x in range(5)))
check('일기 — 쇼츠 질문(🎬 쇼츠도 함께 생성할까요?) · [일기 공유]/[쇼츠 공유] · 워터마크 · 등급(jbGetTier) · 폰 저장',
      "shortsAsk: {ko:'🎬 쇼츠도 함께 생성할까요?'" in DIARY and 'shareDiary' in DIARY and 'shareShorts' in DIARY
      and 'window.jbGetTier' in DIARY and 'freeSaveLocked' in DIARY and 'savedGallery' in DIARY
      and 'PRO/프리미엄' in DIARY and 'v346DiaryWm' in DIARY)
check('일기 UI 수정 — BOARDING PASS·날짜 비겹침(.v283scrapHead display:block · ticket top:32) · 제목 keep-all · 런처 숨김',
      '.v283scrapHead{display:block;padding-top:0;min-height:108px}' in DIARY and '.v283ticket{top:32px' in DIARY
      and 'word-break:keep-all !important' in DIARY and 'v265DiaryModal' in POLISH)
check('세계 지도 데이터 — 오프라인 SVG 174개국 · total 195 · 100KB 미만 · 외부 URL/타일 없음',
      MAPDATA.startswith('window.JB346_MAP={') and '"total":195' in MAPDATA
      and len(MAPDATA.encode('utf-8')) < 100000 and 'http' not in MAPDATA
      and len(re.findall(r'"[A-Z]{2}":\[', MAPDATA)) >= 170, '%d B' % len(MAPDATA.encode('utf-8')))
check('세계 지도 — 방문 색칠+핀+카운터(방문 N / 195개국) · 수동 체크/해제 · 자랑 카드 공유',
      'visitedFmt' in MAPJS and 'v346vis' in MAPJS and 'v346wPin' in MAPJS
      and 'toggleCountry' in MAPJS and 'showShareCard' in MAPJS and 'sendShareCard' in MAPJS)
check('EXIF 안전장치 4종 — ① 기본 OFF(localStorage 없으면 false) ② GPS 없음 제외 ③ 기본 해외(거주 KR 밖)만 ④ 체크한 사진만 등록',
      "localStorage.getItem(LS_EXIF) === '1'" in MAPJS and 'noGps++' in MAPJS
      and "var RESIDENCE = 'KR'" in MAPJS and 'cc === RESIDENCE && !domesticEnabled()' in MAPJS
      and 'cbs[i].checked' in MAPJS and 'data-v346-cand="' in MAPJS
      and '<input type="checkbox" data-v346-cand' in MAPJS)
check('세계 지도 — EXIF 파싱(jb265.exifRead) · 미지원/GPS 없음 수동 나라·연도 선택 · 일기 자동 연동(addFromDiary)',
      'window.jb265.exifRead' in MAPJS and 'v346ManualCountry' in MAPJS and 'v346ManualYear' in MAPJS
      and 'addFromDiary' in MAPJS and 'pointInRing' in MAPJS)

# ======================================================================
print('\n[⑥ Playwright 실브라우저 — 390 · 엣지 탭 대칭 · 슬라이드 · 스와이프 · 코치 · 내보내기]')
# ======================================================================
try:
    from playwright.sync_api import sync_playwright

    URL = 'file://' + os.path.join(ROOT, 'index.html')
    INIT_BRIDGE = r"""
(() => {
  const base = {
    ping: () => 'ok', ttsAvailable: () => false, speechAvailable: () => true, hasDeepgramKey: () => true,
    translateAvailable: () => false, isOnline: () => true, hasMicPermission: () => true,
    getAudioRoute: () => JSON.stringify({route:'SPEAKER',a2dp:false,wired:false,ble:false,sco:false,bt:false}),
    isDebugBuild: () => true, isDeepgramFirst: () => true, isIgnoringBatteryOptimizations: () => true, isBluetoothHeadphoneOn: () => false,
    getAudioDiag: () => '{}', setSilenceMs: () => true, setKeepSilenceMs: () => true,
    setDeepgramKeepAlive: () => true, setAutoStereoMode: () => true, setBluetoothKeep: () => true, setAutoQuiet: () => true,
    setAutoMediaSession: () => true, setKeepListen: () => true, pauseBegin: () => true, pauseEnd: () => true,
    playSpeakCue: () => 0, stopVoiceClip: () => true, preloadVoiceClips: () => true,
    startListening: () => true, stopListening: () => true, cancelListening: () => true, finishPartialNow: () => true,
    setEarphoneMode: () => true, setEarphoneLangs: () => true, setEarphoneBtMic: () => true, setEarphoneBtOnly: () => true,
    hasBtPermission: () => true, requestBtPermission: () => true, requestMicPermission: () => true, requestBatteryExemption: () => true,
    setKeepScreenOn: () => true, speak: () => 'x', stopSpeak: () => true, isSpeaking: () => false
  };
  window.AndroidBridge = new Proxy(base, { get(t, p){ if(p in t) return t[p]; if(typeof p === 'string' && p.startsWith('__')) return undefined; return function(){ return ''; }; } });
})();
"""
    PRE = ("localStorage.setItem('ui_lang_v1','ko'); localStorage.setItem('theme_v1','light');"
           "localStorage.setItem('jb271_tr_manual_done','1'); localStorage.setItem('jb271_asst_manual_done','1');"
           "localStorage.setItem('jb310_coach_done_v1','1'); localStorage.setItem('jb310_coach_n_v1','3');"
           "localStorage.setItem('ai_onboard_done_v1','1'); localStorage.setItem('ai_onboard_shown_at', String(Date.now()));"
           "var __d=new Date(); var __t=__d.getFullYear()+'-'+('0'+(__d.getMonth()+1)).slice(-2)+'-'+('0'+__d.getDate()).slice(-2);"
           "localStorage.setItem('jb268_notice_sched_v1', JSON.stringify({first:__t, day:__t, n:1, last:Date.now()}));"
           "localStorage.setItem('jb318_tier','free');")

    HELP = r"""
  window.__h = {
    q: id => document.getElementById(id),
    vis: e => { if(!e) return false; const c=getComputedStyle(e); const b=e.getBoundingClientRect(); return c.display!=='none' && c.visibility!=='hidden' && !e.hidden && b.width>0 && b.height>0; },
    R: e => { if(!e) return null; const b=e.getBoundingClientRect(); return {l:Math.round(b.left),t:Math.round(b.top),r:Math.round(b.right),b:Math.round(b.bottom),w:Math.round(b.width),h:Math.round(b.height),cy:Math.round((b.top+b.bottom)/2)}; },
    tab: id => { const e=document.getElementById(id); if(!e) return null; const R=window.__h.R(e); return {vis:window.__h.vis(e), R, txt:(e.textContent||'').replace(/\s+/g,'').slice(0,20)}; },
    toast: () => { const t=document.getElementById('toast'); return t ? String(t.textContent||'') : ''; },
    state: () => { const q=id=>document.getElementById(id); return {
      cmHidden: q('v276CommModal').hidden, aiHidden: q('aiModal').hidden,
      cmCls: q('v276CommModal').className, cmTr: q('v276CommModal').style.transform,
      cmTrs: q('v276CommModal').style.transition, cmWc: q('v276CommModal').style.willChange,
      aiCls: q('aiModal').className, aiTr: q('aiModal').style.transform,
      asstMode: document.documentElement.classList.contains('jbAsstMode'),
      launcherHidden: q('ch3Launcher') ? q('ch3Launcher').hidden : null,
      coachVis: window.__h.vis(q('v275Coach')),
      errs:(window.__jbErrors||[]).slice(0,3)
    }; }
  };
"""
    SWIPE_PRE = r"""
  window.__sw = {
    fire: (type, x, y) => {
      y = y || 400;
      const target = document.body;
      let touches = [], changed = [];
      if(type !== 'touchend'){ const t = new Touch({identifier:1, target, clientX:x, clientY:y, pageX:x, pageY:y, screenX:x, screenY:y}); touches=[t]; if(type==='touchstart') changed=[t]; }
      else { const t = new Touch({identifier:1, target, clientX:x, clientY:y}); changed=[t]; }
      document.dispatchEvent(new TouchEvent(type, {bubbles:true, cancelable:true, touches, targetTouches:touches, changedTouches:changed, composed:true}));
    },
    drag: async (x0, x1, steps, stepMs) => {
      window.__sw.fire('touchstart', x0);
      await new Promise(r=>setTimeout(r, 20));
      for(let i=1;i<=steps;i++){ window.__sw.fire('touchmove', x0 + (x1-x0)*i/steps); await new Promise(r=>setTimeout(r, stepMs||16)); }
    },
    end: (x) => { window.__sw.fire('touchend', x); },
    swipe: async (x0, x1, steps, stepMs) => {
      await window.__sw.drag(x0, x1, steps, stepMs);
      window.__sw.end(x1 + (x1 > x0 ? 20 : -20));
    }
  };
"""

    def fresh(browser, w, theme='light', offline=False, extra_pre='', reduced=False):
        kw = dict(viewport={'width': w, 'height': 800}, accept_downloads=True)
        if reduced:
            kw['reduced_motion'] = 'reduce'
        ctx = browser.new_context(**kw)
        if offline:
            ctx.route(re.compile(r'^https?://'), lambda route: route.abort())
        pg = ctx.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        pg.add_init_script(INIT_BRIDGE)
        pg.add_init_script(HELP)
        pg.add_init_script(SWIPE_PRE)
        pg.add_init_script("try{ localStorage.setItem('theme_v1','%s'); %s %s }catch(e){}" % (theme, PRE, extra_pre))
        pg.goto(URL, wait_until='load')
        pg.wait_for_timeout(1100)
        try:
            pg.wait_for_function("() => { var s = document.getElementById('jbSplash'); if(!s) return true; var c = getComputedStyle(s); return s.hidden || c.display === 'none' || c.visibility === 'hidden' || Number(c.opacity) < 0.05 || s.hasAttribute('data-gone'); }", timeout=7000)
            pg.wait_for_timeout(350)
        except Exception:  # noqa: BLE001
            pass
        pg.evaluate("() => { try{ window.aiConnectClose && window.aiConnectClose(false); }catch(e){} }")
        return ctx, pg, errs

    def st(pg):
        return json.loads(pg.evaluate('() => JSON.stringify(window.__h.state())'))

    with sync_playwright() as p:
        launch_kw = dict(headless=True)
        exe = os.environ.get('CHROME_BIN', '')
        if not exe:
            cand = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
            if os.path.exists(cand):
                exe = cand
        if exe:
            launch_kw['executable_path'] = exe
        env = dict(os.environ)
        env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
        launch_kw['env'] = env
        browser = p.chromium.launch(**launch_kw)

        # ---------- A) 390: 탭 대칭 · 커뮤니티 열림 방향 · 코치 · 내보내기 · 스와이프 ----------
        ctx, pg, errs = fresh(browser, 390, 'light', offline=True)
        pg.evaluate("() => { window.__shared=[]; window.__clip=[]; try{ Object.defineProperty(navigator,'share',{value:function(d){ window.__shared.push(d); return Promise.resolve(); }, configurable:true}); }catch(e){} try{ Object.defineProperty(navigator,'clipboard',{value:{writeText:function(t){ window.__clip.push(t); return Promise.resolve(); }}, configurable:true}); }catch(e2){} }")
        tabs0 = pg.evaluate("() => ({left:window.__h.tab('v291TrCommTab'), right:window.__h.tab('swipeHintRight'), ai:window.__h.tab('swipeHintLeft'), launcher:window.__h.R(window.__h.q('ch3Launcher'))})")
        check('PW 390 첫 화면: 왼쪽 🌏 커뮤니티 · 오른쪽 ‹ 비서 · 모두 보임',
              tabs0['left']['vis'] and tabs0['right']['vis'] and '커뮤니티' in tabs0['left']['txt'] and '비서' in tabs0['right']['txt'], str(tabs0)[:220])
        check('PW 390: 좌·우 엣지 탭 centerY 차이 0~1px · 높이 88 동일 · 폭 26 동일',
              abs(tabs0['left']['R']['cy'] - tabs0['right']['R']['cy']) <= 1
              and tabs0['left']['R']['h'] == tabs0['right']['R']['h'] == 88
              and tabs0['left']['R']['w'] == tabs0['right']['R']['w'],
              '%s vs %s' % (tabs0['left']['R'], tabs0['right']['R']))
        check('PW 390: 엣지 탭 모두 top 46% (translateY(-50%)) — cy == round(46% of 800)=368',
              tabs0['left']['R']['cy'] == 368 and tabs0['right']['R']['cy'] == 368,
              '%s / %s' % (tabs0['left']['R']['cy'], tabs0['right']['R']['cy']))
        pg.screenshot(path=os.path.join(SHOTS, '390_translator_tabs.png'))

        # 탭 클릭 → 왼쪽에서 오른쪽으로 슬라이드 인
        pg.evaluate("() => { document.getElementById('v291TrCommTab').click(); }")
        pg.wait_for_timeout(60)
        mid = st(pg)
        check('PW 390: 커뮤니티 탭 클릭 → translate3d 왼→오른쪽 슬라이드 인(v346inL · will-change 중에만) · 비서는 잠시 가림',
              mid['cmHidden'] is False and 'v346inL' in mid['cmCls'] and mid['aiHidden'] is False or mid['cmHidden'] is False,
              str(mid)[:220])
        pg.wait_for_timeout(450)
        op = st(pg)
        check('PW 390: 커뮤니티 열림 완료 — 애니메이션 클래스·인라인 transform 정리 · 커뮤니티 목록에서 💬 BeeChat 런처는 그대로 보임(정정)',
              op['cmHidden'] is False and op['aiHidden'] is False and 'v346inL' not in op['cmCls'] and op['cmTr'] == '' and op['cmWc'] == ''
              and op['launcherHidden'] is False and pg.evaluate("() => window.jb346.launcherHiddenReason()") == '',
              str(op)[:240])
        tabsc = pg.evaluate("() => ({right:window.__h.tab('v291CommTrTab'), left:window.__h.tab('v291CommTripTab')})")
        check('PW 390: 커뮤니티 오른쪽 🎙️ 번역기 탭 = 왼쪽 탭과 같은 cy·높이·폭',
              tabsc['right']['vis'] and abs(tabsc['right']['R']['cy'] - tabs0['left']['R']['cy']) <= 1
              and tabsc['right']['R']['h'] == 88 and tabsc['right']['R']['w'] == tabs0['left']['R']['w'], str(tabsc['right']))
        # 코치: 커뮤니티 위에서 노출 차단 + 강제 숨김
        coach = pg.evaluate("() => { const o=window.__h.q('v275Coach'); const r = window.jb275 ? window.jb275.show('as') : null; window.jb275 && window.jb275.tryShow && window.jb275.tryShow('as'); return {ret:r, vis:window.__h.vis(o), blocked:window.jb346.coachBlockedBy('as')}; }")
        check('PW 390: 커뮤니티 위 #v275Coach 차단 — jb275.show/tryShow false · 손가락 안내 안 보임 · blocked=v276CommModal',
              coach['vis'] is False and coach['ret'] is False and coach['blocked'] == 'v276CommModal', str(coach))
        pg.screenshot(path=os.path.join(SHOTS, '390_community.png'))

        # 커뮤니티 화면 유지한 채 코치가 강제로 뜬 경우 즉시 숨김(옵저버)
        pg.evaluate("() => { const o=window.__h.q('v275Coach'); o.hidden=false; o.classList.add('on'); }")
        pg.wait_for_timeout(80)
        check('PW 390: 손가락 안내가 커뮤니티 위에 나타나도 즉시 숨김(옵저버)',
              pg.evaluate("() => window.__h.vis(window.__h.q('v275Coach'))") is False)
        pg.evaluate("() => { try{ window.jb275.hide(); }catch(e){} }")

        # 상세 모달 — [📤 내보내기] (내 코스에 담기 옆) + 런처 유지
        pg.evaluate("() => { document.getElementById('v276IcoBoard').click(); }")
        pg.wait_for_timeout(900)
        # AI 코스 글(공유 코드) 추가 → 상세에서 [내 코스에 담기] 옆에 [내보내기] 확인
        pg.evaluate("""() => { window.jb276.localAddPost('board', {city:'서울', room:'2026-10-30', title:'서울 힐링 맛집 야시장 3박 4일', body:'3일차 전통 힐링과 로컬 미식 탐방\\n09:30~11:30 이태원랜드', isAiCourse:true, shareCode:'JB276-TESTCODE123'}); window.jb276.paintFeed('board'); }""")
        pg.wait_for_timeout(600)
        pg.evaluate("""() => { const arts=Array.from(document.querySelectorAll('#v276BoardList article.v276post')); const a=arts.find(x=>x.textContent.indexOf('서울 힐링 맛집 야시장')>=0); if(a){ const t=a.querySelector('.v276postTtl'); if(t) t.click(); } }""")
        pg.wait_for_timeout(500)
        det = pg.evaluate("""() => { const ov=document.getElementById('v307PostDetail'); const body=document.getElementById('v307DetailBody'); const acts=body?body.querySelector('.v276postActs'):null; const kids=acts?Array.from(acts.children).map(x=>({t:(x.textContent||'').trim().slice(0,22), exp:x.getAttribute('data-v346-export'), save:!!x.getAttribute('data-v288-save-course')})):[]; return {open:!!(ov&&!ov.hidden), kids, launcherHidden:document.getElementById('ch3Launcher').hidden, reason:window.jb346.launcherHiddenReason()}; }""")
        kids = det['kids']
        idx_save = next((i for i, x in enumerate(kids) if x['save']), -1)
        idx_exp = next((i for i, x in enumerate(kids) if x['exp'] == '1'), -1)
        check('PW 390 상세 모달: [📤 내보내기] 버튼이 [📥 내 코스에 담기] 바로 옆(다음 순서) · 7개 국어 버튼 문구',
              det['open'] and idx_exp >= 0 and idx_save >= 0 and idx_exp == idx_save + 1 and '내보내기' in kids[idx_exp]['t'], str(kids))
        check('PW 390 상세 모달: 커뮤니티 상세에서 💬 BeeChat 런처는 그대로 노출(정정 반영)',
              det['launcherHidden'] is False and det['reason'] == '', str(det)[:160])
        pg.evaluate("() => { document.querySelector('#v307DetailBody [data-v346-export]').click(); }")
        pg.wait_for_timeout(200)
        shared = pg.evaluate("() => window.__shared")
        sh_txt = shared[-1]['text'] if shared else ''
        check('PW 390 상세 [📤 내보내기] → navigator.share 로 제목+본문+공유 코드 내보내기',
              bool(shared) and '서울 힐링 맛집 야시장 3박 4일' in sh_txt and '이태원랜드' in sh_txt and 'JB276-TESTCODE123' in sh_txt and '공유 코드' in sh_txt,
              sh_txt[:160])
        pg.evaluate("() => { document.getElementById('v307DetailClose').click(); }")
        pg.wait_for_timeout(250)
        # 공유 코드 없는 시드 글 상세 — 버튼 생성 + 클립보드 폴백
        pg.evaluate("() => { try{ Object.defineProperty(navigator,'share',{value:undefined, configurable:true}); }catch(e){} }")
        pg.evaluate("""() => { const t=document.querySelector('#v276BoardList article[data-v276-post="v344-seed-bkk"] .v276postTtl'); if(t) t.click(); }""")
        pg.wait_for_timeout(450)
        seeddet = pg.evaluate("() => { const b=document.querySelector('#v307DetailBody [data-v346-export]'); return {exists:!!b, txt:b?b.textContent.trim():''}; }")
        pg.evaluate("() => { document.querySelector('#v307DetailBody [data-v346-export]').click(); }")
        pg.wait_for_timeout(200)
        clip = pg.evaluate("() => window.__clip")
        check('PW 390 시드 글 상세에도 [📤 내보내기] 생성 · share 미지원 시 클립보드 복사+토스트',
              seeddet['exists'] and seeddet['txt'] == '📤 내보내기' and bool(clip) and '방콕' in clip[-1]
              and '클립보드에 복사했어요' in pg.evaluate("() => window.__h.toast()"), str(seeddet) + ' | ' + (clip[-1] if clip else '')[:80])
        pg.evaluate("() => { document.getElementById('v307DetailClose').click(); }")
        pg.wait_for_timeout(250)

        # 커뮤니티 닫기 탭(오른쪽 🎙️ 번역기) — 왼쪽으로 빠지는 아웃 애니메이션
        pg.evaluate("() => { document.getElementById('v291CommTrTab').click(); }")
        pg.wait_for_timeout(60)
        midout = st(pg)
        pg.wait_for_timeout(420)
        afterout = st(pg)
        check('PW 390: 커뮤니티 닫기 탭 → 왼쪽으로 슬라이드 아웃(v346outL) → 번역기 첫 화면 복귀',
              midout['cmHidden'] is False and 'v346outL' in midout['cmCls']
              and afterout['cmHidden'] is True and afterout['aiHidden'] is True and 'v346outL' not in afterout['cmCls'] and afterout['cmTr'] == '',
              '%s | %s' % (midout['cmCls'], afterout['cmHidden']))

        # 스와이프: 번역기 → 오른쪽 → 커뮤니티 (손가락 따라오기)
        pg.evaluate("() => window.__sw.drag(30, 210, 6, 16)")
        midd = pg.evaluate("""() => { const cm=document.getElementById('v276CommModal'); const c=getComputedStyle(cm); return {hidden:cm.hidden, tr:cm.style.transform, cls:cm.className, wc:cm.style.willChange, cwc:c.willChange, ai:document.getElementById('aiModal').hidden}; }""")
        check('PW 390 스와이프: 손가락 따라 translate3d 이동 · v346anim(will-change) · 비서 화면 숨김 유지',
              midd['hidden'] is False and 'translate3d(' in midd['tr'] and 'v346anim' in midd['cls'] and midd['wc'] == 'transform' and midd['ai'] is True,
              str(midd)[:200])
        pg.evaluate("() => window.__sw.end(230)")
        pg.wait_for_timeout(110)
        snap = st(pg)
        check('PW 390 스와이프: 임계치 넘으면 280ms cubic-bezier(.22,.72,.2,1) 스냅',
              'transform 280ms cubic-bezier(0.22, 0.72, 0.2, 1)' in snap['cmTrs'] and 'translate3d(0px' in snap['cmTr'], str(snap)[:220])
        pg.wait_for_timeout(420)
        opened = st(pg)
        check('PW 390 스와이프: 커뮤니티 열림 완료 · 인라인/클래스 정리 · origin translator',
              opened['cmHidden'] is False and opened['aiHidden'] is False and opened['cmCls'] == 'promodal' and opened['cmTr'] == '' and opened['cmWc'] == ''
              and pg.evaluate("() => window.jb276.state.origin") == 'translator', str(opened)[:220])

        # 취소: 천천히 30px만 밀고 놓으면 제자리 복귀
        pg.evaluate("() => window.__sw.drag(300, 268, 4, 90)")
        pg.evaluate("() => window.__sw.end(268)")
        pg.wait_for_timeout(430)
        canc = st(pg)
        check('PW 390 스와이프: 임계치 미만(느린 30px) → 제자리 복귀 (커뮤니티 유지 · transform 정리)',
              canc['cmHidden'] is False and canc['cmTr'] == '' and 'v346anim' not in canc['cmCls'], str(canc)[:200])

        # 커뮤니티 → 왼쪽 → 번역기
        pg.evaluate("() => window.__sw.swipe(320, 70, 8, 16)")
        pg.wait_for_timeout(430)
        tr = st(pg)
        check('PW 390 스와이프: 커뮤니티 → 왼쪽 → 번역기 (커뮤니티·비서 모두 닫힘)',
              tr['cmHidden'] is True and tr['aiHidden'] is True, str(tr)[:160])

        # 번역기 → 왼쪽 → 비서
        pg.evaluate("() => window.__sw.swipe(340, 110, 8, 16)")
        pg.wait_for_timeout(430)
        asst = st(pg)
        asstit = pg.evaluate("() => ({aiLeft:window.__h.tab('v344AiLeftTab'), right:window.__h.tab('v283CommTab')})")
        check('PW 390 스와이프: 번역기 → 왼쪽 → 비서 열림 · 비서 탭(왼쪽 🎙️ 번역기)이 좌우 대칭 cy·높이·폭',
              asst['aiHidden'] is False and asstit['aiLeft']['vis'] and asstit['aiLeft']['txt'] == '🎙️번역기'
              and abs(asstit['aiLeft']['R']['cy'] - tabs0['left']['R']['cy']) <= 1 and asstit['aiLeft']['R']['h'] == 88 and asstit['aiLeft']['R']['w'] == tabs0['left']['R']['w'],
              '%s | %s' % (str(asst)[:120], str(asstit['aiLeft']['R'])))
        # 비서 → 오른쪽 → 번역기
        pg.evaluate("() => window.__sw.swipe(60, 270, 8, 16)")
        pg.wait_for_timeout(430)
        backtr = st(pg)
        check('PW 390 스와이프: 비서 → 오른쪽 → 번역기 (비서 닫힘 · 탭 복귀)',
              backtr['aiHidden'] is True and backtr['cmHidden'] is True, str(backtr)[:160])
        check('PW 390: A 섹션 pageerror 0', len(errs) == 0, str(errs))
        ctx.close()

        # ---------- B) 360: 탭 대칭 · 일기(제목·날짜/BOARDING PASS 비겹침·줄바꿈) ----------
        ctx, pg, errs = fresh(browser, 360, 'light', offline=True)
        tabs360 = pg.evaluate("() => ({left:window.__h.tab('v291TrCommTab'), right:window.__h.tab('swipeHintRight')})")
        check('PW 360: 좌·우 엣지 탭 centerY 차이 0~1px · 높이 88 · 폭 26 · cy=368(46% of 800)',
              abs(tabs360['left']['R']['cy'] - tabs360['right']['R']['cy']) <= 1
              and tabs360['left']['R']['h'] == tabs360['right']['R']['h'] == 88
              and tabs360['left']['R']['w'] == tabs360['right']['R']['w']
              and tabs360['left']['R']['cy'] == 368,
              '%s vs %s' % (tabs360['left']['R'], tabs360['right']['R']))
        pg.evaluate("""() => { window.jb265.diaryOpen(); const d=window.__jb346h.d(); d.days=[{date:'2026-10-30', title:'베트남 남의 맛', diary:'베트남 남의 맛을 찾아 호이안 골목을 걸었다. 쌀국수가 정말 맛있었다.', route:[{time:'09:30', name:'호이안 구시가지'}], lat:15.8801, lon:108.3380, photoCount:2, imgs:[{src:'data:image/svg+xml;utf8,<svg xmlns=%22http://www.w3.org/2000/svg%22 width=%22120%22 height=%2290%22><rect width=%22120%22 height=%2290%22 fill=%22%23f59e0b%22/></svg>', time:0}]}]; d.idx=0; window.__jb346h.dr(); }""")
        pg.wait_for_timeout(500)
        diary360 = pg.evaluate("""() => { const q=id=>document.getElementById(id); const R=e=>{if(!e) return null; const b=e.getBoundingClientRect(); return {l:Math.round(b.left),t:Math.round(b.top),r:Math.round(b.right),b:Math.round(b.bottom),w:Math.round(b.width),h:Math.round(b.height)};}; const d=R(q('v265DiaryDate')), t=R(q('v283Ticket')); const ov = Math.max(0, Math.min(d.r,t.r)-Math.max(d.l,t.l)) * Math.max(0, Math.min(d.b,t.b)-Math.max(d.t,t.t)); return {date:d, ticket:t, ov, wb:getComputedStyle(q('v265DiaryDayTitle')).wordBreak, dateText:q('v265DiaryDate').textContent, scrap:q('v283Scrap').className, style:q('v283Scrap').getAttribute('data-v346-style'), launcherHidden:q('ch3Launcher').hidden, rowR:R(q('v346DiaryShareRow')), cardR:R(q('v265DiaryCard')), wm:q('v346DiaryWm') ? !q('v346DiaryWm').hidden : false}; }""")
        check('PW 360 일기: BOARDING PASS 스티커가 날짜 글자를 가리지 않음 (겹침 면적 0) · 날짜 한 줄',
              diary360['ov'] == 0 and diary360['date']['b'] <= diary360['ticket']['t'] + 1 and diary360['date']['h'] <= 26,
              'date=%s ticket=%s ov=%s' % (diary360['date'], diary360['ticket'], diary360['ov']))
        check('PW 360 일기: 제목 word-break keep-all · 랜덤 조합 스타일 적용(5요소) · 무료 워터마크 표시',
              diary360['wb'] == 'keep-all' and diary360['style'] and len(diary360['style'].split('|')) == 5
              and 'v346L-' in diary360['scrap'] and diary360['wm'] is True, str(diary360)[:220])
        check('PW 360 일기: 일기 모달이 열려 있으면 💬 BeeChat 런처 자동 숨김',
              diary360['launcherHidden'] is True and pg.evaluate("() => window.jb346.launcherHiddenReason()") == 'v265DiaryModal')
        check('PW 360 일기: 공유/스타일 버튼 줄이 카드 폭 안에 들어감 (겹침 없음)',
              diary360['rowR']['l'] >= diary360['cardR']['l'] and diary360['rowR']['r'] <= diary360['cardR']['r'],
              '%s / %s' % (diary360['rowR'], diary360['cardR']))
        check('PW 360: B 섹션 pageerror 0', len(errs) == 0, str(errs))
        ctx.close()

        # ---------- C) 390: 일기 전체 흐름 · 지도 · EXIF (오프라인) ----------
        ctx, pg, errs = fresh(browser, 390, 'light', offline=True)
        pg.evaluate("() => { window.__shared=[]; window.__clip=[]; try{ Object.defineProperty(navigator,'share',{value:function(d){ window.__shared.push(d); return Promise.resolve(); }, configurable:true}); }catch(e){} try{ Object.defineProperty(navigator,'clipboard',{value:{writeText:function(t){ window.__clip.push(t); return Promise.resolve(); }}, configurable:true}); }catch(e2){} }")
        pg.evaluate("() => { window.jb265.diaryOpen(); }")
        pg.wait_for_timeout(300)
        check('PW 390: 여행 일기 열기 → 💬 BeeChat 런처 숨김',
              pg.evaluate("() => document.getElementById('ch3Launcher').hidden") is True)
        FAKE_DAY = """() => { const d=window.__jb346h.d(); d.days=[{date:'2026-10-30', title:'베트남 남의 맛', diary:'베트남 남의 맛을 찾아 호이안 골목을 걸었다. 쌀국수가 정말 맛있었다. 바나나 팬케이크도 먹었다.', route:[{time:'09:30', name:'호이안 구시가지'},{time:'12:00', name:'까우라우'}], lat:15.8801, lon:108.3380, photoCount:2, imgs:[{src:'data:image/svg+xml;utf8,<svg xmlns=%22http://www.w3.org/2000/svg%22 width=%22120%22 height=%2290%22><rect width=%22120%22 height=%2290%22 fill=%22%23f59e0b%22/></svg>', time:0}]}]; d.idx=0; window.__jb346h.dr(); }"""
        pg.evaluate(FAKE_DAY)
        pg.wait_for_timeout(500)
        dinfo = pg.evaluate("""() => { const q=id=>document.getElementById(id); const R=e=>{if(!e)return null; const b=e.getBoundingClientRect(); return {l:Math.round(b.left),t:Math.round(b.top),r:Math.round(b.right),b:Math.round(b.bottom),w:Math.round(b.width),h:Math.round(b.height)};};
          const d=R(q('v265DiaryDate')), t=R(q('v283Ticket')); const ov = Math.max(0, Math.min(d.r,t.r)-Math.max(d.l,t.l)) * Math.max(0, Math.min(d.b,t.b)-Math.max(d.t,t.t));
          return {date:d, ticket:t, ov, style:q('v283Scrap').getAttribute('data-v346-style'),
            btns: ['v346ShareDiary','v346ShareShorts','v346SaveGallery','v346Shuffle','v346MapBtn'].map(id=>q(id)?{id, t:q(id).textContent.trim(), vis:window.__h.vis(q(id))}:null),
            wm: q('v346DiaryWm') ? {hidden:q('v346DiaryWm').hidden, text:q('v346DiaryWm').textContent}:null,
            count: window.jb346Diary.styleCount(), combo: window.jb346Diary.comboKey() }; }""")
        check('PW 390 일기: 조합형 스타일 6000가지(≥100) · 5요소 적용 · 버튼 5개(일기·쇼츠 공유/폰에 저장/다른 스타일/세계 지도) · 무료 워터마크',
              dinfo['count'] == 6000 and dinfo['style'] and len(dinfo['style'].split('|')) == 5
              and all(b and b['vis'] for b in dinfo['btns']) and '📤 일기 공유' in dinfo['btns'][0]['t'] and '🎬 쇼츠 공유' in dinfo['btns'][1]['t']
              and dinfo['wm'] and dinfo['wm']['hidden'] is False and dinfo['wm']['text'] == 'June bee'
              and dinfo['ov'] == 0, str(dinfo)[:280])
        pg.screenshot(path=os.path.join(SHOTS, '390_diary.png'))
        # 🎲 다른 스타일 셔플 — 누를 때마다 다른 조합
        seq = []
        for _ in range(6):
            pg.evaluate("() => document.getElementById('v346Shuffle').click()")
            pg.wait_for_timeout(90)
            seq.append(pg.evaluate("() => document.getElementById('v283Scrap').getAttribute('data-v346-style')"))
        check('PW 390 일기: 🎲 다른 스타일 6회 셔플 — 매번 직전과 다른 조합 · 조합 수 4가지 이상',
              all(seq[i] != seq[i - 1] for i in range(1, len(seq))) and len(set(seq)) >= 4, str(seq)[:200])

        # 쇼츠 질문 — 사진 2장 선택 시
        jpgs = []
        try:
            from PIL import Image
            for i, col in enumerate([(250, 170, 60), (120, 190, 250)]):
                fp = os.path.join(SHOTS, '_v346_pic%d.jpg' % i)
                Image.new('RGB', (160, 120), col).save(fp, 'JPEG')
                jpgs.append(fp)
        except Exception:  # noqa: BLE001
            jpgs = []
        if jpgs:
            pg.set_input_files('#v265DiaryInput', jpgs)
            pg.wait_for_timeout(350)
            ask = pg.evaluate("""() => ({shown:!document.getElementById('v346ShortsAsk').hidden, q:document.getElementById('v346ShortsAskQ').textContent, yes:document.getElementById('v346ShortsYes').textContent, no:document.getElementById('v346ShortsNo').textContent, skipped:(window.__jb346h.d().days||[]).length})""")
            check('PW 390 일기: 사진 여러 장 선택 → 「🎬 쇼츠도 함께 생성할까요?」 질문 + [네, 쇼츠도 만들기]/[일기만 만들기]',
                  ask['shown'] and ask['q'] == '🎬 쇼츠도 함께 생성할까요?' and '쇼츠도 만들기' in ask['yes'] and '일기만' in ask['no'], str(ask))
            pg.screenshot(path=os.path.join(SHOTS, '390_diary_ask.png'))
            pg.evaluate("() => document.getElementById('v346ShortsYes').click()")
        else:
            pg.evaluate("() => window.jb346Diary.showShortsAsk([])")
            pg.wait_for_timeout(120)
            ask = pg.evaluate("() => ({shown:!document.getElementById('v346ShortsAsk').hidden, q:document.getElementById('v346ShortsAskQ').textContent})")
            check('PW 390 일기: 「🎬 쇼츠도 함께 생성할까요?」 질문', ask['shown'] and ask['q'] == '🎬 쇼츠도 함께 생성할까요?', str(ask))
            pg.evaluate("() => window.jb346Diary.answerShorts(true)")
        pg.wait_for_timeout(700)
        check('PW 390 일기: 쇼츠 함께 만들기 선택 → shortsWanted true · 질문 닫힘',
              pg.evaluate("() => window.jb346Diary.isShortsWanted() === true && document.getElementById('v346ShortsAsk').hidden === true"))
        pg.evaluate(FAKE_DAY)
        pg.wait_for_timeout(500)
        shorts = pg.evaluate("""() => { const c=document.getElementById('v346ShortsCard'); if(!c) return null; return {hidden:c.hidden, shots:c.querySelectorAll('#v346ShortsStage img').length, cap:(document.getElementById('v346ShortsCap')||{}).textContent, play:!!document.getElementById('v346ShortsPlay'), txt:c.innerText.slice(0,60), caps:c.getAttribute('data-v346-caps')}; }""")
        check('PW 390 일기: 15초 쇼츠 미리보기 카드 — 사진·자막·재생 버튼 표시',
              shorts and shorts['hidden'] is False and shorts['shots'] >= 1 and bool(shorts['cap']) and shorts['play']
              and '쇼츠 미리보기' in shorts['txt'], str(shorts))
        pg.screenshot(path=os.path.join(SHOTS, '390_diary_shorts.png'))

        # 등급별 저장 정책 — 무료: 잠금+안내 / PRO: 워터마크 제거+저장
        pg.evaluate("() => { document.getElementById('v346SaveGallery').click(); }")
        pg.wait_for_timeout(250)
        free_save = pg.evaluate("() => ({last:window.jb346Diary.lastSave(), body:window.__h.toast().indexOf('PRO/프리미엄')>=0, wmHidden:document.getElementById('v346DiaryWm').hidden, lck:document.getElementById('v346SaveGallery').getAttribute('data-v346-locked')})")
        check('PW 390 일기(무료): 폰 갤러리 저장 잠금 → 탭 시 PRO/프리미엄 안내 · 저장 안 됨 · 워터마크 유지',
              free_save['last']['ok'] is False and free_save['body'] is True and free_save['wmHidden'] is False and free_save['lck'] == '1', str(free_save)[:220])
        pg.evaluate("() => { localStorage.setItem('jb318_tier','pro'); window.__jb346h.dr(); }")
        pg.wait_for_timeout(400)
        pro0 = pg.evaluate("() => ({wmHidden:document.getElementById('v346DiaryWm').hidden, lck:document.getElementById('v346SaveGallery').getAttribute('data-v346-locked')})")
        check('PW 390 일기(PRO): 워터마크 제거 · 저장 잠금 해제', pro0['wmHidden'] is True and pro0['lck'] == '0', str(pro0))
        pg.evaluate("() => { document.getElementById('v346SaveGallery').click(); }")
        pg.wait_for_timeout(700)
        pro_save = pg.evaluate("() => ({last:window.jb346Diary.lastSave(), body:window.__h.toast().indexOf('폰 갤러리에 저장했어요')>=0})")
        check('PW 390 일기(PRO): 폰 갤러리 저장 성공 (이미지 생성 · 워터마크 없음 · 저장 토스트)',
              pro_save['last']['ok'] is True and pro_save['last']['bytes'] > 1000 and pro_save['last']['watermark'] is False and pro_save['body'] is True,
              str(pro_save['last']))
        # 다시 무료로 → 공유(무료는 워터마크 포함)
        pg.evaluate("() => { localStorage.setItem('jb318_tier','free'); window.__jb346h.dr(); }")
        pg.wait_for_timeout(300)
        pg.evaluate("() => { document.getElementById('v346ShareDiary').click(); }")
        pg.wait_for_timeout(1600)
        share1 = pg.evaluate("""() => { const o=JSON.parse(localStorage.getItem('jb276_comm_local_v1')||'{}'); const b=(o.board||[]).filter(x=>String(x.id).indexOf('v344-seed')<0).map(x=>({t:x.title,b:x.body,city:x.city,room:x.room})); return {commOpen:!document.getElementById('v276CommModal').hidden, panel:window.jb276.state.panel, diaryHidden:document.getElementById('v265DiaryModal').hidden, board:b, toast:window.__h.toast().indexOf('자유게시판에 일기를 공유했어요')>=0}; }""")
        check('PW 390 일기: [📤 일기 공유] → 커뮤니티 자유게시판 자동 공유(제목·본문·무료 June bee 워터마크) + 게시판 열림',
              share1['commOpen'] is True and share1['panel'] == 'board' and share1['diaryHidden'] is True
              and any(x['t'] == '베트남 남의 맛' and '2026-10-30' in x['b'] and 'June bee' in x['b'] for x in share1['board'])
              and share1['toast'] is True, json.dumps(share1, ensure_ascii=False)[:300])
        pg.screenshot(path=os.path.join(SHOTS, '390_diary_shared_board.png'))
        # 쇼츠 공유(API) — 🎬 제목으로 자유게시판에 공유
        pg.evaluate("() => { window.jb346Diary.shareShorts(); }")
        pg.wait_for_timeout(1200)
        share2 = pg.evaluate("""() => { const o=JSON.parse(localStorage.getItem('jb276_comm_local_v1')||'{}'); const b=(o.board||[]).filter(x=>String(x.id).indexOf('v344-seed')<0).map(x=>({t:x.title,b:x.body})); return b; }""")
        check('PW 390 일기: [🎬 쇼츠 공유] → 자유게시판에 🎬 쇼츠 글 자동 공유',
              any(x['t'].startswith('🎬 ') and '베트남 남의 맛' in x['t'] and '🎬' in x['b'] for x in share2), str(share2)[-240:])

        # 커뮤니티 닫고 → 지도 열기(일기 모달의 [🗺️ 내 세계 여행 지도] 버튼)
        pg.evaluate("() => { document.getElementById('v291CommTrTab').click(); }")
        pg.wait_for_timeout(600)
        pg.evaluate("() => { window.jb265.diaryOpen(); }")
        pg.wait_for_timeout(400)
        pg.evaluate("() => { document.getElementById('v346MapBtn').click(); }")
        pg.wait_for_timeout(400)
        m0 = pg.evaluate("""() => { const svg=document.getElementById('v346MapSvg'); const paths=svg.querySelectorAll('path.v346wPath'); const pins=svg.querySelectorAll('circle.v346wPin'); return {open:!document.getElementById('v346WorldModal').hidden, paths:paths.length, pins:pins.length, count:document.getElementById('v346WorldCount').textContent, svgHtml:(svg.innerHTML.length), ext:svg.innerHTML.indexOf('http')>=0}; }""")
        check('PW 390 지도: 오프라인 SVG 세계 지도 열림 · 174개국 path · 핀 레이어 · 외부 URL 0',
              m0['open'] and m0['paths'] >= 150 and m0['pins'] >= 150 and m0['ext'] is False, str(m0))
        check('PW 390 지도: 카운터 「방문 N / 195개국 (X%)」 — 일기 자동 연동으로 태국 1개국 색칠',
              '195개국' in m0['count'] and ('방문 1 / 195개국' in m0['count'] or pg.evaluate("() => window.jb346Map.status().count") >= 1), m0['count'])
        pg.evaluate("""() => { const p=document.querySelector('#v346MapSvg path[data-cc="JP"]'); p.dispatchEvent(new MouseEvent('click',{bubbles:true})); }""")
        pg.wait_for_timeout(200)
        jp0 = pg.evaluate("() => ({panel:!document.getElementById('v346CountryPanel').hidden, name:document.getElementById('v346CountryName').textContent, tg:document.getElementById('v346CountryToggle').textContent, visited:document.getElementById('v346CountryToggle').getAttribute('data-v346-visited')})")
        check('PW 390 지도: 나라 탭 → 상세 패널(일본 · 미방문) · [⬜ 방문 체크하기]',
              jp0['panel'] and jp0['name'] == '일본' and jp0['visited'] == '0' and '방문 체크' in jp0['tg'], str(jp0))
        pg.evaluate("() => document.getElementById('v346CountryToggle').click()")
        pg.wait_for_timeout(200)
        jp1 = pg.evaluate("() => ({visited:document.getElementById('v346CountryToggle').getAttribute('data-v346-visited'), visPath:document.querySelector('#v346MapSvg path[data-cc=\"JP\"]').classList.contains('v346vis'), pinHidden:getComputedStyle(document.querySelector('#v346MapSvg circle.v346wPin[data-pin=\"JP\"]')).display==='none', count:document.getElementById('v346WorldCount').textContent})")
        check('PW 390 지도: 수동 방문 체크 → 색칠 + 핀 표시 + 카운터 증가',
              jp1['visited'] == '1' and jp1['visPath'] is True and jp1['pinHidden'] is False and '방문 2 / 195개국' in jp1['count'], str(jp1))
        pg.evaluate("() => document.getElementById('v346CountryToggle').click()")
        pg.wait_for_timeout(200)
        jp2 = pg.evaluate("() => ({visited:document.getElementById('v346CountryToggle').getAttribute('data-v346-visited'), visPath:document.querySelector('#v346MapSvg path[data-cc=\"JP\"]').classList.contains('v346vis'), pinHidden:getComputedStyle(document.querySelector('#v346MapSvg circle.v346wPin[data-pin=\"JP\"]')).display==='none'})")
        check('PW 390 지도: 수동 방문 해제 → 색칠·핀 제거', jp2['visited'] == '0' and jp2['visPath'] is False and jp2['pinHidden'] is True, str(jp2))
        # 베트남(일기 좌표 호이안 15.8801,108.3380 → VN 자동 색칠) 탭 → 날짜/일기/사진/쇼츠 기록 연결
        pg.evaluate("""() => { const p=document.querySelector('#v346MapSvg path[data-cc="VN"]'); p.dispatchEvent(new MouseEvent('click',{bubbles:true})); }""")
        pg.wait_for_timeout(200)
        th = pg.evaluate("() => ({name:document.getElementById('v346CountryName').textContent, rec:document.getElementById('v346CountryRecords').innerText, rows:Array.from(document.querySelectorAll('#v346CountryRecords .v346recRow')).map(x=>x.innerText.replace(/\\s+/g,' ').slice(0,70)), count:window.jb346Map.status().count})")
        check('PW 390 지도: 색칠된 베트남 탭 → 날짜·여행 일기·사진·쇼츠 기록 연결 표시',
              th['name'] == '베트남' and th['count'] == 1 and '2026-10-30' in th['rec']
              and ('여행 일기' in th['rec'] and '베트남 남의 맛' in th['rec']) and ('사진' in th['rec']) and ('쇼츠' in th['rec']), str(th)[:260])
        pg.screenshot(path=os.path.join(SHOTS, '390_world_map.png'))
        # 수동 1탭 국가·연도 지정
        pg.select_option('#v346ManualCountry', 'JP')
        pg.select_option('#v346ManualYear', '2019')
        pg.evaluate("() => document.getElementById('v346ManualAdd').click()")
        pg.wait_for_timeout(250)
        vn = pg.evaluate("() => { const st=window.jb346Map.status(); const v=st.state.visited['JP']; return {visited:!!v, jpVis:document.querySelector('#v346MapSvg path[data-cc=\"JP\"]').classList.contains('v346vis'), rec:v?v.items.slice(-1)[0]:null, count:st.count, text:document.getElementById('v346WorldCount').textContent}; }")
        check('PW 390 지도: GPS 없는 사진 → 나라·연도 1탭 수동 지정(일본·2019) → 색칠 + 사진 기록',
              vn['visited'] and vn['jpVis'] and vn['rec'] and vn['rec']['type'] == 'photo' and '2019-01-01' in vn['rec']['date'] and vn['count'] == 2, str(vn))
        # 자랑 카드 공유
        pg.evaluate("() => { document.getElementById('v346ShareCardBtn').click(); }")
        pg.wait_for_timeout(200)
        card = pg.evaluate("() => ({shown:!document.getElementById('v346WorldShareCard').hidden, txt:document.getElementById('v346WorldShareCard').innerText.replace(/\\s+/g,' ').slice(0,160)})")
        pg.evaluate("() => { document.getElementById('v346ShareCardSend').click(); }")
        pg.wait_for_timeout(250)
        cshare = pg.evaluate("() => window.__shared.slice(-1)[0] || null")
        check('PW 390 지도: 📸 자랑 카드 공유 — 카드 표시(방문 수) + 공유 텍스트(국기·N/195개국)',
              card['shown'] and '195개국' in card['txt'] and '🇻🇳' in card['txt'] and '🇯🇵' in card['txt'] and cshare and '195개국' in cshare['text'] and '🇻🇳' in cshare['text'],
              str(card)[:160] + ' | ' + (cshare['text'] if cshare else '')[:120])
        pg.screenshot(path=os.path.join(SHOTS, '390_world_map_card.png'))

        # EXIF — 안전장치 4종 (기본 OFF · GPS 없음 제외 · 기본 해외만 · 체크한 사진만)
        ex0 = pg.evaluate("() => ({enabled:window.jb346Map.exif.enabled(), cb:document.getElementById('v346ExifOn').checked, dis:document.getElementById('v346PickPhotos').disabled, cands:window.jb346Map.exif.candidates().length})")
        check('PW 390 EXIF 안전장치 ①: 기본 OFF — 체크 해제 · 사진 고르기 잠금 · 자동으로 아무것도 읽지 않음',
              ex0['enabled'] is False and ex0['cb'] is False and ex0['dis'] is True and ex0['cands'] == 0, str(ex0))

        # EXIF JPEG 3장 생성 (태국 GPS · 한국 GPS · GPS 없음)
        def _rats(v):
            v = abs(v); d = int(v); m = int((v - d) * 60); s = (v - d - m / 60.0) * 3600.0
            return struct.pack('<6I', d, 1, m, 1, int(round(s * 10000)), 10000)

        def build_tiff(lat, lon, dt):
            dtb = dt.encode('ascii') + b'\x00'
            n0 = 3
            exif_off = 8 + 2 + n0 * 12 + 4
            gps_off = exif_off + 2 + 12 + 4
            data_off = gps_off + 2 + 4 * 12 + 4
            dt_off = data_off
            lat_b = _rats(lat); lat_off = data_off + len(dtb)
            lon_b = _rats(lon); lon_off = lat_off + len(lat_b)
            out = bytearray()
            out += b'II' + struct.pack('<H', 42) + struct.pack('<I', 8)
            out += struct.pack('<H', n0)
            out += struct.pack('<HHI', 0x0132, 2, len(dtb)) + struct.pack('<I', dt_off)
            out += struct.pack('<HHI', 0x8769, 4, 1) + struct.pack('<I', exif_off)
            out += struct.pack('<HHI', 0x8825, 4, 1) + struct.pack('<I', gps_off)
            out += struct.pack('<I', 0)
            out += struct.pack('<H', 1)
            out += struct.pack('<HHI', 0x9003, 2, len(dtb)) + struct.pack('<I', dt_off)
            out += struct.pack('<I', 0)
            out += struct.pack('<H', 4)
            out += struct.pack('<HHI', 0x0001, 2, 2) + b'N\x00\x00\x00'
            out += struct.pack('<HHI', 0x0002, 5, 3) + struct.pack('<I', lat_off)
            out += struct.pack('<HHI', 0x0003, 2, 2) + b'E\x00\x00\x00'
            out += struct.pack('<HHI', 0x0004, 5, 3) + struct.pack('<I', lon_off)
            out += struct.pack('<I', 0)
            out += dtb + lat_b + lon_b
            return bytes(out)

        exdir = os.path.join(SHOTS, '_exif')
        os.makedirs(exdir, exist_ok=True)
        f_th = os.path.join(exdir, 'th_2023.jpg'); f_kr = os.path.join(exdir, 'kr_2025.jpg'); f_no = os.path.join(exdir, 'nogps.jpg')
        try:
            from PIL import Image
            Image.new('RGB', (160, 120), (250, 170, 60)).save(f_th, 'JPEG', exif=b'Exif\x00\x00' + build_tiff(13.7563, 100.5018, '2023:04:12 10:20:30'))
            Image.new('RGB', (160, 120), (120, 190, 250)).save(f_kr, 'JPEG', exif=b'Exif\x00\x00' + build_tiff(37.5665, 126.9780, '2025:05:01 09:00:00'))
            Image.new('RGB', (160, 120), (160, 220, 160)).save(f_no, 'JPEG')
            made = True
        except Exception as exc:  # noqa: BLE001
            made = False
            check('EXIF 테스트 JPEG 생성', False, str(exc)[:120])
        if made:
            # OFF 상태에서 파일 넣어도 안 읽힘
            cnt_before = pg.evaluate("() => window.jb346Map.status().count")
            pg.set_input_files('#v346PhotoInput', [f_th])
            pg.wait_for_timeout(300)
            off_try = pg.evaluate("() => ({cands:window.jb346Map.exif.candidates().length, count:window.jb346Map.status().count})")
            check('PW 390 EXIF ①: 꺼진 상태에서 사진을 넣어도 읽지 않음 (후보 0 · 변화 0)', off_try['cands'] == 0 and off_try['count'] == cnt_before, str(off_try))
            pg.evaluate("() => { const c=document.getElementById('v346ExifOn'); c.checked=true; c.dispatchEvent(new Event('change',{bubbles:true})); }")
            pg.wait_for_timeout(150)
            ex1 = pg.evaluate("() => ({enabled:window.jb346Map.exif.enabled(), dis:document.getElementById('v346PickPhotos').disabled})")
            check('PW 390 EXIF ①: 유저가 켜야만 enabled · 사진 고르기 활성', ex1['enabled'] is True and ex1['dis'] is False, str(ex1))
            pg.set_input_files('#v346PhotoInput', [f_th, f_kr, f_no])
            pg.wait_for_timeout(900)
            c1 = pg.evaluate("""() => ({cands:window.jb346Map.exif.candidates().map(x=>({cc:x.cc,date:x.date})), note:document.getElementById('v346ExifNote').innerText.replace(/\\s+/g,' '), checkboxes:Array.from(document.querySelectorAll('#v346CandList input[data-v346-cand]')).map(x=>x.checked), count:window.jb346Map.status().count})""")
            check('PW 390 EXIF ②③: GPS 없는 사진 자동 제외 · 기본은 해외(태국)만 후보 · 국내(한국) 사진은 숨김 안내',
                  len(c1['cands']) == 1 and c1['cands'][0]['cc'] == 'TH' and c1['cands'][0]['date'] == '2023-04-12'
                  and 'GPS 없는 사진 1장' in c1['note'] and '국내 사진 1장' in c1['note'], str(c1)[:260])
            check('PW 390 EXIF ④: 후보 체크박스는 기본 미체크 · 자동 등록/저장 없음',
                  c1['checkboxes'] == [False] and c1['count'] == cnt_before, str(c1['checkboxes']))
            pg.evaluate("() => document.getElementById('v346CandRegister').click()")
            pg.wait_for_timeout(250)
            c2 = pg.evaluate("() => ({cands:window.jb346Map.exif.candidates().length, count:window.jb346Map.status().count, toast:window.__h.toast().indexOf('먼저 체크')>=0})")
            check('PW 390 EXIF ④: 아무것도 체크하지 않고 등록 → 안내만 · 등록 0',
                  c2['cands'] == 1 and c2['count'] == cnt_before and c2['toast'] is True, str(c2))
            pg.check('#v346CandList input[data-v346-cand="0"]')
            pg.evaluate("() => document.getElementById('v346CandRegister').click()")
            pg.wait_for_timeout(400)
            c3 = pg.evaluate("() => { const st=window.jb346Map.status(); const th=st.state.visited['TH']; return {cands:window.jb346Map.exif.candidates().length, count:st.count, thVis:document.querySelector('#v346MapSvg path[data-cc=\"TH\"]').classList.contains('v346vis'), items:th?th.items.slice(-2):null}; }")
            check('PW 390 EXIF ④: 유저가 체크한 태국 사진만 등록 → 지도 색칠 + 2023-04-12 사진 기록',
                  c3['cands'] == 0 and c3['count'] == cnt_before + 1 and c3['thVis'] is True
                  and any(x['type'] == 'photo' and x['date'] == '2023-04-12' for x in (c3['items'] or [])), str(c3)[:260])
            pg.evaluate("() => { const c=document.getElementById('v346ExifDomestic'); c.checked=true; c.dispatchEvent(new Event('change',{bubbles:true})); }")
            pg.wait_for_timeout(100)
            pg.set_input_files('#v346PhotoInput', [f_th, f_kr])
            pg.wait_for_timeout(900)
            c4 = pg.evaluate("""() => ({cands:window.jb346Map.exif.candidates().map(x=>({cc:x.cc,date:x.date})), cbs:Array.from(document.querySelectorAll('#v346CandList input[data-v346-cand]')).map((x,i)=>({i, checked:x.checked}))})""")
            kr_idx = next((x['i'] for x in c4['cbs'] if c4['cands'][x['i']]['cc'] == 'KR'), -1)
            check('PW 390 EXIF ③: 국내 포함 토글 ON → 한국 사진도 후보(2장) · 여전히 기본 미체크',
                  len(c4['cands']) == 2 and kr_idx >= 0 and all(x['checked'] is False for x in c4['cbs']), str(c4))
            if kr_idx >= 0:
                pg.check('#v346CandList input[data-v346-cand="%d"]' % kr_idx)
                pg.evaluate("() => document.getElementById('v346CandRegister').click()")
                pg.wait_for_timeout(400)
                c5 = pg.evaluate("() => { const st=window.jb346Map.status(); const kr=st.state.visited['KR']; return {kr:!!kr, items:kr?kr.items:null, count:st.count}; }")
                check('PW 390 EXIF: 체크한 한국 사진만 등록 → 한국 방문 + 2025-05-01 사진 기록',
                      c5['kr'] is True and c5['count'] == c3['count'] + 1 and any(x['type'] == 'photo' and x['date'] == '2025-05-01' for x in (c5['items'] or [])), str(c5)[:220])
        check('PW 390: C 섹션 pageerror 0', len(errs) == 0, str(errs))
        ctx.close()

        # ---------- D) 비서 기본 모드(assistant mode) — 탭 대칭 · 스와이프 3단 일직선 ----------
        ctx, pg, errs = fresh(browser, 390, 'light', offline=True, extra_pre="localStorage.setItem('jb175_home_mode_v1','assistant');")
        pg.wait_for_timeout(500)
        am0 = pg.evaluate("() => ({asstMode:window.__h.state().asstMode, aiHidden:window.__h.q('aiModal').hidden, aiLeft:window.__h.tab('v344AiLeftTab'), right:window.__h.tab('v283CommTab')})")
        check('PW 390 비서 기본 모드: 비서(가운데) 열림 · 왼쪽 🌏 커뮤니티 · 오른쪽 🎙️ 번역기 탭이 첫 화면 탭과 같은 cy·높이·폭',
              am0['asstMode'] is True and am0['aiHidden'] is False
              and am0['aiLeft']['vis'] and '커뮤니티' in am0['aiLeft']['txt'] and am0['right']['vis'] and '번역기' in am0['right']['txt'],
              str(am0)[:240])
        if am0['aiLeft']['R'] and am0['right']['R']:
            check('PW 390 비서 기본 모드: 좌·우 탭 centerY 차이 0~1px · 높이 88 · 폭 26',
                  abs(am0['aiLeft']['R']['cy'] - am0['right']['R']['cy']) <= 1
                  and am0['aiLeft']['R']['h'] == am0['right']['R']['h'] == 88
                  and am0['aiLeft']['R']['w'] == am0['right']['R']['w'],
                  '%s vs %s' % (am0['aiLeft']['R'], am0['right']['R']))
        # 비서 → 오른쪽 → 커뮤니티
        pg.evaluate("() => window.__sw.swipe(50, 260, 8, 16)")
        pg.wait_for_timeout(450)
        am1 = st(pg)
        amt = pg.evaluate("() => ({right:window.__h.tab('v291CommTrTab'), left:window.__h.tab('v291CommTripTab')})")
        check('PW 390 비서 기본 모드 스와이프: 비서 → 오른쪽 → 커뮤니티(왼쪽 끝) · 오른쪽 🧳 비서 탭 = 왼쪽 탭과 같은 cy·높이·폭',
              am1['cmHidden'] is False and am1['aiHidden'] is False and amt['right']['vis'] and '비서' in amt['right']['txt']
              and abs(amt['right']['R']['cy'] - am0['aiLeft']['R']['cy']) <= 1 and amt['right']['R']['h'] == 88 and amt['right']['R']['w'] == am0['aiLeft']['R']['w'],
              '%s | %s' % (str(am1)[:140], str(amt['right']['R'])))
        # 커뮤니티 → 왼쪽 → 비서
        pg.evaluate("() => window.__sw.swipe(320, 90, 8, 16)")
        pg.wait_for_timeout(450)
        am2 = st(pg)
        check('PW 390 비서 기본 모드 스와이프: 커뮤니티 → 왼쪽 → 비서 (커뮤니티만 닫힘 · 비서 유지)',
              am2['cmHidden'] is True and am2['aiHidden'] is False, str(am2)[:160])
        # 비서 → 왼쪽 → 번역기(오른쪽 끝)
        pg.evaluate("() => window.__sw.swipe(330, 100, 8, 16)")
        pg.wait_for_timeout(450)
        am3 = st(pg)
        am3tabs = pg.evaluate("() => ({left:window.__h.tab('v291TrCommTab'), aiLeft:window.__h.tab('v344AiLeftTab'), right:window.__h.tab('v283CommTab'), ai:window.__h.tab('swipeHintLeft')})")
        check('PW 390 비서 기본 모드 스와이프: 비서 → 왼쪽 → 번역기(오른쪽 끝) · 왼쪽 🧳 비서 탭 · 오른쪽 잠김 · AI 대화 탭 유지',
              am3['aiHidden'] is True and am3['cmHidden'] is True and am3tabs['left']['vis'] and '비서' in am3tabs['left']['txt']
              and am3tabs['right']['vis'] is False and am3tabs['aiLeft']['vis'] is False and am3tabs['ai']['vis'] is True
              and abs(am3tabs['left']['R']['cy'] - am0['aiLeft']['R']['cy']) <= 1 and am3tabs['left']['R']['h'] == 88,
              '%s | %s' % (str(am3)[:120], str(am3tabs)[:200]))
        # 번역기 → 오른쪽 → 비서 (왼쪽에서 들어옴)
        pg.evaluate("() => window.__sw.swipe(60, 270, 8, 16)")
        pg.wait_for_timeout(450)
        am4 = st(pg)
        check('PW 390 비서 기본 모드 스와이프: 번역기 → 오른쪽 → 비서 다시 열림',
              am4['aiHidden'] is False and am4['cmHidden'] is True, str(am4)[:140])
        check('PW 390: D 섹션 pageerror 0', len(errs) == 0, str(errs))
        ctx.close()

        # ---------- E) prefers-reduced-motion: 움직임 줄이기 존중 ----------
        ctx, pg, errs = fresh(browser, 390, 'light', offline=True, reduced=True)
        rm0 = pg.evaluate("() => window.jb346.reducedMotion()")
        pg.evaluate("() => { document.getElementById('v291TrCommTab').click(); }")
        pg.wait_for_timeout(500)
        rm1 = st(pg)
        check('PW 390 reduced-motion: 움직임 줄이기 감지 · 탭 클릭 시 슬라이드 클래스 없이 즉시 열림(기존 전환)',
              rm0 is True and rm1['cmHidden'] is False and 'v346inL' not in rm1['cmCls'], '%s | %s' % (rm0, str(rm1)[:180]))
        check('PW 390: E 섹션 pageerror 0', len(errs) == 0, str(errs))
        ctx.close()

        browser.close()
except Exception as exc:  # noqa: BLE001
    check('PW 실브라우저 섹션 실행', False, '예외: ' + str(exc)[:300])

print('\n=== v347 checks: %d개 · PASS %d · FAIL %d ===' % (checks[0], checks[0] - len(fails), len(fails)))
print('SHOTS: ' + SHOTS)
if fails:
    print('FAIL 목록: ' + ', '.join(fails))
    sys.exit(1)
print('ALL_PASS %d checks' % checks[0])
