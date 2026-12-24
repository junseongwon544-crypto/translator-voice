#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v352 검사 — June bee v352 (1.0.152 / versionCode 352)
  🧳 여행 비서 퀵앱 바텀시트 — 본 기능 진입 복구 · 단독 전체 화면형 아이콘 바로 열기 · 날씨 라벨/겹침

  ① 단독 전체 화면형 4개(입국심사 한꺼번에 보기 · 라이브 · 여행 일기 · 날씨)
     - 홈 원형 아이콘 탭 → 바텀시트 거치지 않고 본 기능 전체 화면/모달이 바로 열린다
     - 열린 화면 안 [⚡ 퀵앱] 알약 버튼 1개 → 탭하면 그 그룹의 바텀시트
     - 홈 원형 아이콘 꾹 누르기(350ms) → 같은 바텀시트
  ② 그룹형 4개(레스토랑 · 출국준비서류 · 공항 혼잡도 · 대중교통)
     - 바텀시트 맨 위에 색상 강조(골드 그라데이션 + 메인 배지) topAction 이 있고, 누르면 실제 본 기능
       (메뉴주문 · 여행 전 필수 등록 · 공항 혼잡도 · 대중교통)이 열린다
  ③ 9번째 🌤️ 날씨 아이콘 — '날씨' 라벨 복구 · 왼쪽 번역기 엣지 탭과 겹치지 않음
  ④ 7개 국어 라벨 · 버전 1.0.152 / 352 · 공지 v352 7개 국어 · index ≤ 4,290,000 B · assets SHA · esprima

  LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v352_quick_sheet_main_access.py
"""
import hashlib
import json
import os
import re
import sys

import esprima

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
HTML_PATH = os.path.join(ROOT, 'index.html')
ASSETS_DIR = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
MOD_DIR = os.path.join(ROOT, 'modules')
GRADLE_TXT = open(os.path.join(ROOT, 'android', 'app', 'build.gradle.kts'), encoding='utf-8').read()
MANIFEST = open(os.path.join(ROOT, 'android', 'app', 'src', 'main', 'AndroidManifest.xml'), encoding='utf-8').read()
html = open(HTML_PATH, encoding='utf-8').read()
NOTICES = open(os.path.join(MOD_DIR, 'notices.js'), encoding='utf-8').read()
V160 = open(os.path.join(MOD_DIR, 'v160-i18n.js'), encoding='utf-8').read()
V318 = open(os.path.join(MOD_DIR, 'v318-stereo-tier.js'), encoding='utf-8').read()
V337 = open(os.path.join(MOD_DIR, 'v337-mode-and-keepalive.js'), encoding='utf-8').read()
V339 = open(os.path.join(MOD_DIR, 'v339-keep-and-layout.js'), encoding='utf-8').read()
V340 = open(os.path.join(MOD_DIR, 'v340-perf-throttle.js'), encoding='utf-8').read()
V341F = open(os.path.join(MOD_DIR, 'v341-final-fixes.js'), encoding='utf-8').read()
V341Q = open(os.path.join(MOD_DIR, 'v341-qr-share.js'), encoding='utf-8').read()
ERRREP = open(os.path.join(MOD_DIR, 'v342-beechat-error-report.js'), encoding='utf-8').read()
V349 = open(os.path.join(MOD_DIR, 'v349-fixes.js'), encoding='utf-8').read()
SHEET = open(os.path.join(MOD_DIR, 'v347-quick-sheet.js'), encoding='utf-8').read()
SHOTS = os.environ.get('SHOT_DIR', '/workspace/work/v352-shots')
os.makedirs(SHOTS, exist_ok=True)

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]')
checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-96s %s' % (name[:96], str(detail)[:150]))
    else:
        fails.append(name)
        print('  FAIL %-96s %s' % (name[:96], str(detail)[:320]))


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def row7(key):
    """T 딕셔너리의 7개 국어 행을 뽑는다: key:{ko:'..', en:'..', ...}"""
    m = re.search(r'(?<![A-Za-z0-9_])' + re.escape(key) + r":\{(ko:'[^']*'(?:, [a-z]+:'[^']*'){6})\}", SHEET)
    if not m:
        return None
    row = {}
    for k, v in re.findall(r"(ko|en|ja|zh|th|vi|es):'([^']*)'", m.group(1)):
        row[k] = v
    return row if len(row) == 7 else None


def notice_seg(lg, i):
    a = NOTICES.find(('noticeBody:{%s:' % lg) if i == 0 else (', %s:' % lg))
    b = NOTICES.find((', %s:' % LANGS[i + 1]), a + 1) if i + 1 < len(LANGS) else NOTICES.find('}\n', a + 1)
    return NOTICES[a:b] if a >= 0 and b > a else ''


# ======================================================================
print('\n[① 버전 352 / 1.0.152 · 공지 v352 7개 국어 · index ≤ 4.29MB · assets SHA · esprima]')
# ======================================================================
check('build.gradle.kts versionCode 352 · versionName "1.0.152"',
      re.search(r'versionCode\s*=\s*352\b', GRADLE_TXT) is not None and 'versionName = "1.0.152"' in GRADLE_TXT)
check('index.html 버전 표기 — 푸터 2곳 1.0.152 · V265_VERSION_CODE 352 · fallback 1.0.152',
      html.count('June bee Version 1.0.152') == 2
      and "var V265_VERSION = '1.0.' + '152', V265_VERSION_CODE = 352;" in html
      and "ver = '1.0.' + '152'" in html and '1.0.151' not in html and 'June bee Version 1.0.151' not in html)
check('v160-i18n appVersion 7개 국어 1.0.152', V160.count('June bee Version 1.0.152') == 7 and '1.0.151' not in V160)
check('v349-fixes verFallback 7개 국어 1.0.152 · version: 352',
      V349.count('June bee Version 1.0.152') == 7 and 'version: 352, T: V349_T' in V349)
check('모듈 버전 352 · 진단 접두어 v352 route=',
      'version: 352,' in V318 and "var dgTxt = 'v352 route=' + route" in V318 and 'v351 route=' not in V318
      and 'version: 352,' in V337 and 'version: 352,' in V339 and 'version: 352,' in V341F
      and 'var VERSION = 352;' in V340 and 'var VERSION = 352;' in V341Q
      and "var VERSION = '1.0.152', VERSION_CODE = 352;" in ERRREP)
size = os.path.getsize(HTML_PATH)
check('index.html 4,290,000 B 이하 (여유 ≥ 0)', size <= 4290000, '%d B (여유 %d B)' % (size, 4290000 - size))
check('index.html ↔ assets/index.html 바이트 동일', sha(HTML_PATH) == sha(os.path.join(ASSETS_DIR, 'index.html')))
all_mods = sorted(x for x in os.listdir(MOD_DIR) if x.endswith('.js'))
bad_m = [m for m in all_mods if not os.path.exists(os.path.join(ASSETS_DIR, 'modules', m))
         or sha(os.path.join(MOD_DIR, m)) != sha(os.path.join(ASSETS_DIR, 'modules', m))]
check('modules %d개 ↔ assets/modules 전체 바이트 동일' % len(all_mods), not bad_m, bad_m[:3])
bad_e = []
for nm in all_mods:
    try:
        esprima.parseScript(open(os.path.join(MOD_DIR, nm), encoding='utf-8').read())
    except Exception as exc:  # noqa: BLE001
        bad_e.append(nm + ':' + str(exc)[:60])
check('esprima — modules/*.js 전체 문법 통과', not bad_e, bad_e[:3])
check('v351 안전 유지 — AndroidManifest MEDIA_PROJECTION · YoutubeAudioCaptureService 0건',
      'FOREGROUND_SERVICE_MEDIA_PROJECTION' not in MANIFEST and 'YoutubeAudioCaptureService' not in MANIFEST
      and 'mediaProjection' not in MANIFEST)
gs = []
for base in [ROOT, ASSETS_DIR]:
    for dp, dn, fn in os.walk(base):
        if '.git' in dp:
            continue
        if 'google-services.json' in fn:
            gs.append(os.path.join(dp, 'google-services.json'))
check('google-services.json 저장소·assets 안에 0개', len(gs) == 0, str(gs))

seg_ok = all(('✨ June bee v352 업데이트' in notice_seg(lg, i)
              and 0 <= notice_seg(lg, i).find('✨ June bee v352 업데이트')
              < notice_seg(lg, i).find('✨ June bee v351 업데이트')
              < notice_seg(lg, i).find('✨ June bee v350 업데이트') < 0x7fffffff
              for i, lg in enumerate(LANGS)))
check('v352 공지 카드 7개 국어 noticeBody 맨 위 · v351 · v350 보다 위', NOTICES.count('✨ June bee v352 업데이트') == 7 and seg_ok)
cards = re.findall(r'✨ June bee v352 업데이트</b><span class="ntx">([^<]*)</span>', NOTICES)
check('v352 공지 7장 — 비한국어 6개 국어 한글 0건 · 한국어에 퀵앱·메인·날씨·겹침',
      len(cards) == 7 and not [c[:24] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)]
      and all(k in cards[0] for k in ['퀵앱', '메인', '날씨', '겹침']), str(len(cards)))

# ======================================================================
print('\n[② 정적 — 단독형 4개 · 그룹형 topAction 100% · 색상 강조 CSS · 7개 국어 · 날씨 라벨 CSS]')
# ======================================================================
check('SINGLE_IDS 4개 = 라이브 · 입국심사 · 여행 일기 · 날씨',
      "var SINGLE_IDS = ['aiLiveBtn','hubViewerBtn','v265DiaryBtn','v210HubBtn'];" in SHEET)
check('PILL_DEFS — 4개 모달(v171Viewer · liveFullModal · v265DiaryModal · weatherModal)에 [퀵앱] 알약',
      all(x in SHEET for x in ["modal:'v171Viewer'", "modal:'liveFullModal'", "modal:'v265DiaryModal'", "modal:'weatherModal'",
                               "group:'hubViewerBtn'", "group:'aiLiveBtn'", "group:'v265DiaryBtn'", "group:'v210HubBtn'",
                               "closeId:'v171ViewClose'", "closeId:'liveFullCloseBtn'", "closeId:'v265DiaryClose'"]))
check('단독형 탭 가로채기 — 바텀시트 대신 본 기능으로 (단독형이면 return · 날씨는 openWeatherMain)',
      'if(SINGLE_IDS.indexOf(id) >= 0){' in SHEET and 'openWeatherMain();' in SHEET
      and 'function openWeatherMain(){' in SHEET and "var hb = el('hubWeatherBtn'); if(hb && hb.click){ hb.click(); return true; }" in SHEET)
check('꾹 누르기 시트 열린 직후 click 은 시트 유지 (opened 체크)',
      'if(opened){' in SHEET and '꾹 누르기로 시트를 연 직후' in SHEET)
for key, label, nxt in [
    ('v205RestToggle', "topAction:{ id:'aiMenuOrderBtn', labelK:'openMenu' }", '레스토랑 → 메뉴주문'),
    ('v205PrepToggle', "topAction:{ act:'prep', labelK:'openPrep' }", '출국준비서류 → 여행 전 필수 등록'),
    ('v210AirToggle', "topAction:{ act:'airport', labelK:'openAirport' }", '공항 혼잡도 → 공항 혼잡도 창'),
    ('v210TransitBtn', "topAction:{ id:'v210TransitBtn', labelK:'openTransit' }", '대중교통 → 대중교통 창'),
]:
    check('그룹형 topAction — %s %s' % (key, nxt), key in SHEET and label in SHEET)
check('단독형 3개(입국심사 · 여행 일기 · 날씨) 시트에도 본 기능 topAction (라이브는 없음)',
      "topAction:{ id:'hubViewerBtn', labelK:'openViewer' }" in SHEET
      and "topAction:{ id:'v265DiaryBtn', labelK:'openDiary' }" in SHEET
      and "topAction:{ act:'weather', labelK:'openWeather' }" in SHEET)
check('hero topAction 실행기 — runTopAction 이 prep(v238PreTripOpen)·airport(jbTravelHub.apOpenModal)·weather·id click 처리',
      'function runTopAction(act, topId){' in SHEET and "window.jb215.run('pretrip')" in SHEET
      and 'window.v238PreTripOpen' in SHEET and 'window.jbTravelHub.apOpenModal' in SHEET
      and 'bypassClick = true;' in SHEET and "var b = el(act.id || topId); if(b) b.click();" in SHEET)
check('topAction HTML — 색상 강조 버튼 + 메인 배지 + › (data-v352-top-main)',
      'data-v352-top-main="1"' in SHEET and '<span class="v352topLab">' in SHEET
      and '<span class="v352mainbadge">' in SHEET and 'v352topGo' in SHEET)
check('CSS — topAction 골드 그라데이션·테두리·메인 배지·sticky + 다크 모드 대비',
      '#v347SheetTopAct{position:sticky;top:0;z-index:4;' in SHEET
      and 'background:linear-gradient(135deg,#fde68a 0%,#fbbf24 55%,#f59e0b 100%)' in SHEET
      and 'border:2px solid #b45309' in SHEET
      and '#v347SheetTopAct .v352mainbadge{' in SHEET and 'background:#7c2d12;color:#fff7e6' in SHEET
      and 'html[data-theme="dark"] #v347SheetTopAct{' in SHEET
      and 'html[data-theme="dark"] #v347SheetTopAct .v352mainbadge{background:#fff7e6;color:#7c2d12}' in SHEET)
check('CSS — [퀵앱] 알약(골드 그라데이션·알약 999px·liveFullModal 우상단 고정) + 다크 모드',
      '.v352qpill{' in SHEET and 'border-radius:999px' in SHEET and 'min-height:34px' in SHEET
      and '#liveFullModal > .v352qpill{position:absolute;top:calc(66px + env(safe-area-inset-top,0px));right:10px;z-index:60}' in SHEET
      and 'html[data-theme="dark"] .v352qpill{' in SHEET)
check('CSS — 날씨 라벨(.v352wxlab) 복구 · 그리드 좌우 여백(16px) · 9번째 원형 v352wxcell',
      '.v352wxlab{display:block;' in SHEET and '#v214IconGrid{padding-left:16px;padding-right:16px;box-sizing:border-box}' in SHEET
      and '#v214IconGrid #aiTripRow3.v210fork > #v210HubBtn.v352wxcell{' in SHEET
      and "hub.classList.add('v352wxcell')" in SHEET and "lab.className = 'v352wxlab'" in SHEET)
check('기존 v347 바텀시트 골격 유지 — translate3d · backdrop blur · 3열 grid · 닫기 제스처',
      'translate3d(0,100%,0)' in SHEET and 'translate3d(0,0,0)' in SHEET
      and 'backdrop-filter:blur(' in SHEET and 'grid-template-columns:repeat(3,minmax(0,1fr))' in SHEET
      and 'v347SheetBackdrop' in SHEET and 'dy > 70' in SHEET)
rc = 0
for key in ['quickPill', 'quickPillAria', 'mainBadge', 'openMenu', 'openPrep', 'openAirport', 'openTransit',
            'wxLab', 'wxAria', 'openViewer', 'openWeather', 'openDiary', 'cols3']:
    row = row7(key)
    if row is None or any(not row[lg] for lg in LANGS):
        rc += 1
        print('      missing row:', key)
    elif key != 'cols3' and any(HANGUL.search(row[lg]) for lg in LANGS if lg != 'ko'):
        rc += 1
        print('      hangul in non-ko:', key, row)
check('7개 국어 라벨 13종 (quickPill·메인 배지·본 기능 열기 7종·날씨 라벨 등) 완비 · 비한국어 한글 0', rc == 0)
check('quickPill 라벨 — 퀵앱 / Quick / クイック / 快捷 / แอปด่วน / App nhanh / Apps',
      row7('quickPill') == {'ko': '퀵앱', 'en': 'Quick', 'ja': 'クイック', 'zh': '快捷', 'th': 'แอปด่วน', 'vi': 'App nhanh', 'es': 'Apps'},
      row7('quickPill'))
check('mainBadge — 메인 / Main / メイン / 主要 / หลัก / Chính / Principal',
      row7('mainBadge') == {'ko': '메인', 'en': 'Main', 'ja': 'メイン', 'zh': '主要', 'th': 'หลัก', 'vi': 'Chính', 'es': 'Principal'})
check('wxLab — 날씨 / Weather / 天気 / 天气 / อากาศ / Thời tiết / Tiempo',
      row7('wxLab') == {'ko': '날씨', 'en': 'Weather', 'ja': '天気', 'zh': '天气', 'th': 'อากาศ', 'vi': 'Thời tiết', 'es': 'Tiempo'})
check('언어 변경 대응 — uiLangSel change 훅 + openFolderDef 에서 applyLang 재적용',
      "e.target.id === 'uiLangSel'" in SHEET and 'function applyLang(){' in SHEET
      and 'try{ applyLang(); }catch(eAL){}' in SHEET)
check('index.html 4,289,996 B 그대로 (버전 문자열 같은 자릿수 치환만 · 모듈에 코드 분리)', size == 4289996, size)

# ======================================================================
print('\n[③ Playwright — 390×844 · 실브라우저 동작]')
# ======================================================================
try:
    from playwright.sync_api import sync_playwright

    URL = 'file://' + HTML_PATH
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
    BASE_PRE = ("localStorage.setItem('ui_lang_v1','ko'); localStorage.setItem('theme_v1','light');"
                "localStorage.setItem('jb271_tr_manual_done','1'); localStorage.setItem('jb271_asst_manual_done','1');"
                "localStorage.setItem('jb310_coach_done_v1','1'); localStorage.setItem('jb310_coach_n_v1','3');"
                "localStorage.setItem('ai_onboard_done_v1','1'); localStorage.setItem('ai_onboard_shown_at', String(Date.now()));"
                "var __d=new Date(); var __t=__d.getFullYear()+'-'+('0'+(__d.getMonth()+1)).slice(-2)+'-'+('0'+__d.getDate()).slice(-2);"
                "localStorage.setItem('jb268_notice_sched_v1', JSON.stringify({first:__t, day:__t, n:1, last:Date.now()}));")
    env = dict(os.environ)
    if '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu' not in env.get('LD_LIBRARY_PATH', ''):
        env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    exe = os.environ.get('CHROME_BIN', '')
    if not exe:
        cand = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
        if os.path.exists(cand):
            exe = cand

    STATE_JS = r"""() => {
      const vis = id => { const e=document.getElementById(id); if(!e) return false; const b=e.getBoundingClientRect(); const c=getComputedStyle(e); return !e.hidden && c.display!=='none' && c.visibility!=='hidden' && b.width>0 && b.height>0; };
      const R = id => { const e=document.getElementById(id); if(!e) return null; const b=e.getBoundingClientRect(); return {x:Math.round(b.left),y:Math.round(b.top),w:Math.round(b.width),h:Math.round(b.height),r:Math.round(b.right),b:Math.round(b.bottom)}; };
      const t = document.getElementById('v347SheetTopAct');
      const cs = t ? getComputedStyle(t) : null;
      return JSON.stringify({
        sheet: (()=>{ const r=document.getElementById('v347SheetRoot'); return r ? r.classList.contains('show') : false; })(),
        sheetTitle: (document.getElementById('v347SheetTitle')||{}).textContent||'',
        sheetItems: Array.from(document.querySelectorAll('#v347Sheet [data-v347-item]')).map(x=>x.getAttribute('data-v347-item')),
        sheetTop: t ? t.textContent : '',
        topGrad: cs ? String(cs.backgroundImage||'') : '',
        topColor: cs ? String(cs.color||'') : '',
        topPos: cs ? String(cs.position||'') : '',
        badge: t && t.querySelector('.v352mainbadge') ? t.querySelector('.v352mainbadge').textContent : '',
        viewer: vis('v171Viewer'), diary: vis('v265DiaryModal'), weather: vis('weatherModal'), live: vis('liveFullModal'),
        menu: vis('menuFullModal'), pretrip: vis('v238PreTripModal'), airport: vis('airportModal'), transit: vis('transitModal'),
        forkOpen: (()=>{ const r=document.getElementById('aiTripRow3'); return !!(r && r.classList.contains('open')); })(),
        pill: Array.from(document.querySelectorAll('.v352qpill')).filter(b=>b.getBoundingClientRect().width>0).map(b=>({id:b.id, txt:b.textContent, r:(()=>{const q=b.getBoundingClientRect(); return {x:Math.round(q.left),y:Math.round(q.top),w:Math.round(q.width),h:Math.round(q.height)};})()})),
        wxLab: (document.getElementById('v352WxLab')||{}).textContent||'',
        wxLabR: R('v352WxLab'), hubR: R('v210HubBtn'), tabR: R('v344AiLeftTab'),
        wxMode: (window.jb215 && window.jb215.wxMode) ? window.jb215.wxMode() : '',
        iw: innerWidth, ih: innerHeight
      });
    }"""

    def rects_overlap(a, b):
        if not a or not b:
            return False
        return not (a['r'] <= b['x'] or b['r'] <= a['x'] or a['b'] <= b['y'] or b['b'] <= a['y'])

    with sync_playwright() as p:
        launch_kw = dict(headless=True, env=env, args=['--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream'])
        if exe:
            launch_kw['executable_path'] = exe
        browser = p.chromium.launch(**launch_kw)

        def fresh(w=390, h=844, lang='ko'):
            ctx = browser.new_context(viewport={'width': w, 'height': h})
            ctx.route(re.compile(r'^https?://'), lambda route: route.abort())
            pg = ctx.new_page()
            errs = []
            pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:200]))
            pg.on('console', lambda m: errs.append('console:' + m.text) if (m.type == 'error' and 'Failed to load resource' not in m.text) else None)
            pg.on('dialog', lambda d: d.accept())
            pg.add_init_script(INIT_BRIDGE)
            pre = BASE_PRE.replace("localStorage.setItem('ui_lang_v1','ko')", "localStorage.setItem('ui_lang_v1','%s')" % lang)
            pg.add_init_script("try{ %s }catch(e){}" % pre)
            pg.goto(URL, wait_until='load')
            pg.wait_for_timeout(1500)
            pg.evaluate("() => { try{ window.jb175.switchMode('assistant', true); }catch(e){} }")
            pg.wait_for_timeout(1400)
            pg.evaluate("() => { try{ window.aiConnectClose && window.aiConnectClose(false); }catch(e){} }")
            pg.wait_for_timeout(350)
            return ctx, pg, errs

        def st(pg):
            return json.loads(pg.evaluate(STATE_JS))

        def close_any(pg):
            pg.evaluate("""() => {
              try{ document.getElementById('v347SheetClose') && document.getElementById('v347SheetClose').click(); }catch(e){}
              try{ document.getElementById('v171ViewClose') && document.getElementById('v171ViewClose').click(); }catch(e){}
              try{ document.getElementById('v265DiaryClose') && document.getElementById('v265DiaryClose').click(); }catch(e){}
              try{ document.getElementById('liveFullCloseBtn') && document.getElementById('liveFullCloseBtn').click(); }catch(e){}
              try{ window.jbTravelHub && window.jbTravelHub.wxClose && window.jbTravelHub.wxClose(); }catch(e){}
              try{ document.getElementById('weatherCloseBtn') && document.getElementById('weatherCloseBtn').click(); }catch(e){}
              try{ document.getElementById('menuFullTopClose') && document.getElementById('menuFullTopClose').click(); }catch(e){}
              try{ window.v238PreTripClose && window.v238PreTripClose(); }catch(e){}
              try{ document.getElementById('airportCloseBtn') && document.getElementById('airportCloseBtn').click(); }catch(e){}
              try{ document.getElementById('transitCloseTop') && document.getElementById('transitCloseTop').click(); }catch(e){}
            }""")
            pg.wait_for_timeout(500)

        # ---------- A) 390×844 ----------
        ctx, pg, errs = fresh(390, 844)
        s0 = st(pg)
        check('PW 390: 여행 비서 열림 · 모듈 v352 · [퀵앱] 알약 4개 · 본 기능 topAction 없음(첫 화면)',
              s0['hubR'] is not None and pg.evaluate("() => window.jb347Sheet && window.jb347Sheet.version") == 352
              and len(s0['pill']) == 0 and not s0['sheet'], len(s0['pill']))
        check('PW 390: 9번째 🌤️ 아이콘 아래 "날씨" 라벨 표시 (비어 있지 않고 보임)',
              s0['wxLab'] == '날씨' and s0['wxLabR'] and s0['wxLabR']['w'] > 10 and s0['wxLabR']['h'] > 8, s0['wxLabR'])
        check('PW 390: 왼쪽 엣지 탭(번역기/커뮤니티) ↔ 🌤️ 날씨 버튼·라벨 겹침 0 (그리드 좌측 여백)',
              (not rects_overlap(s0['hubR'], s0['tabR'])) and (not rects_overlap(s0['wxLabR'], s0['tabR']))
              and s0['hubR']['x'] >= (s0['tabR']['r'] if s0['tabR'] else 0), (s0['hubR'], s0['tabR']))
        check('PW 390: 왼쪽 엣지 탭 ↔ 1열 원형(입국심사) 겹침 0',
              not rects_overlap(pg.evaluate("() => { const b=document.getElementById('hubViewerBtn').getBoundingClientRect(); return {x:Math.round(b.left),y:Math.round(b.top),r:Math.round(b.right),b:Math.round(b.bottom)}; }"), s0['tabR']))
        pg.screenshot(path=os.path.join(SHOTS, 'v352_390_assistant_grid_weather_label.png'))

        # ① 입국심사 한꺼번에 보기 — 탭 즉시 전체 화면
        pg.click('#hubViewerBtn')
        pg.wait_for_timeout(700)
        s1 = st(pg)
        check('PW 390 ①: 🪪 입국심사 한꺼번에 보기 탭 → 바텀시트 없이 #v171Viewer 전체 화면이 바로 열림',
              s1['viewer'] and not s1['sheet'], (s1['viewer'], s1['sheet']))
        pv = [x for x in s1['pill'] if x['id'] == 'v352Qpill_hubViewerBtn']
        check('PW 390 ①: 열린 전체 화면 위/오른쪽에 [⚡ 퀵앱] 알약 1개 보임 (문구 "퀵앱")',
              len(pv) == 1 and '퀵앱' in pv[0]['txt'] and pv[0]['r']['y'] < 100 and pv[0]['r']['x'] > 250, pv)
        pg.screenshot(path=os.path.join(SHOTS, 'v352_390_viewer_quick_pill.png'))
        pg.evaluate("() => { document.getElementById('v352Qpill_hubViewerBtn').click(); }")
        pg.wait_for_timeout(800)
        s1b = st(pg)
        check('PW 390 ①: [퀵앱] 알약 탭 → 전체 화면 닫히고 입국심사 그룹 바텀시트 (6개 · 맨 위 본 기능 버튼 + 메인 배지)',
              s1b['sheet'] and not s1b['viewer'] and s1b['sheetItems'] == ['immStrict', 'visa', 'taxRefund', 'customs', 'taxiHotel', 'vault']
              and '한꺼번에 보기' in s1b['sheetTop'] and s1b['badge'] == '메인', (s1b['sheetTitle'], s1b['sheetTop']))
        close_any(pg)

        # ① 여행 일기 — 탭 즉시 모달
        pg.click('#v265DiaryBtn')
        pg.wait_for_timeout(600)
        s2 = st(pg)
        pd_ = [x for x in s2['pill'] if x['id'] == 'v352Qpill_v265DiaryBtn']
        check('PW 390 ①: 📸 여행 일기 탭 → 바텀시트 없이 일기 모달 바로 열림 + [퀵앱] 알약',
              s2['diary'] and not s2['sheet'] and len(pd_) == 1 and '퀵앱' in pd_[0]['txt'], (s2['diary'], pd_))
        pg.screenshot(path=os.path.join(SHOTS, 'v352_390_diary_quick_pill.png'))
        pg.evaluate("() => { document.getElementById('v352Qpill_v265DiaryBtn').click(); }")
        pg.wait_for_timeout(800)
        s2b = st(pg)
        check('PW 390 ①: 일기 [퀵앱] 알약 → 일기 닫힘 + 여행 일기 시트 (일기·코스 공유 · 베스트 여행기)',
              s2b['sheet'] and not s2b['diary'] and s2b['sheetTitle'] == '📸 여행 일기'
              and s2b['sheetItems'] == ['v288DiaryShare', 'v288BestTrip'], (s2b['sheetTitle'], s2b['sheetItems']))
        close_any(pg)

        # ① 날씨 — 탭 즉시 날씨 모달 (가로 펼침 아님)
        pg.click('#v210HubBtn')
        pg.wait_for_timeout(700)
        s3 = st(pg)
        pw_ = [x for x in s3['pill'] if x['id'] == 'v352Qpill_v210HubBtn']
        check('PW 390 ①: 🌤️ 날씨 탭 → 바텀시트·가로 펼침 없이 #weatherModal 바로 열림 + [퀵앱] 알약',
              s3['weather'] and not s3['sheet'] and not s3['forkOpen'] and len(pw_) == 1 and '퀵앱' in pw_[0]['txt'],
              (s3['weather'], s3['sheet'], s3['forkOpen']))
        pg.screenshot(path=os.path.join(SHOTS, 'v352_390_weather_quick_pill.png'))
        pg.evaluate("() => { document.getElementById('v352Qpill_v210HubBtn').click(); }")
        pg.wait_for_timeout(800)
        s3b = st(pg)
        check('PW 390 ①: 날씨 [퀵앱] 알약 → 날씨 닫힘 + "🌤️ 날씨" 시트 (옷차림·자외선·비) · 맨 위 "오늘 날씨 열기"',
              s3b['sheet'] and not s3b['weather'] and s3b['sheetTitle'] == '🌤️ 날씨'
              and s3b['sheetItems'] == ['wxClothes', 'wxUv', 'wxRain'] and '오늘 날씨 열기' in s3b['sheetTop'],
              (s3b['sheetTitle'], s3b['sheetItems'], s3b['sheetTop']))
        pg.evaluate("() => { document.querySelector('#v347Sheet [data-v347-item=\"wxClothes\"]').click(); }")
        pg.wait_for_timeout(800)
        s3c = st(pg)
        check('PW 390 ①: 날씨 시트의 옷차림 항목 → 날씨 창이 옷차림 모드로 다시 열림',
              s3c['weather'] and not s3c['sheet'] and s3c['wxMode'] == 'clothes', (s3c['weather'], s3c['wxMode']))
        close_any(pg)

        # ① 라이브 — 탭 즉시 전체 화면 (가짜 카메라 스트림)
        pg.click('#aiLiveBtn')
        pg.wait_for_timeout(900)
        s4 = st(pg)
        pl = [x for x in s4['pill'] if x['id'] == 'v352Qpill_aiLiveBtn']
        check('PW 390 ①: 🎥 라이브 탭 → 바텀시트 없이 #liveFullModal 전체 화면 바로 열림 + [퀵앱] 알약(우상단)',
              s4['live'] and not s4['sheet'] and len(pl) == 1 and '퀵앱' in pl[0]['txt']
              and pl[0]['r']['x'] > 250 and 40 < pl[0]['r']['y'] < 120, (s4['live'], pl))
        pg.screenshot(path=os.path.join(SHOTS, 'v352_390_live_quick_pill.png'))
        pg.evaluate("() => { document.getElementById('v352Qpill_aiLiveBtn').click(); }")
        pg.wait_for_timeout(900)
        s4b = st(pg)
        check('PW 390 ①: 라이브 [퀵앱] 알약 → 라이브 닫힘 + 라이브 시트 (AI 쇼핑·약국·가격·알레르기·웹 번역)',
              s4b['sheet'] and not s4b['live'] and s4b['sheetTitle'] == '🎥 라이브'
              and s4b['sheetItems'] == ['aiShop', 'aiPharm', 'aiPrice', 'allergyScan', 'webTr'], (s4b['sheetTitle'], s4b['sheetItems']))
        close_any(pg)

        # ② 꾹 누르기 → 같은 바텀시트 (본 기능이 덮지 않는다)
        box = pg.evaluate("() => { const b=document.getElementById('hubViewerBtn').getBoundingClientRect(); return {x:Math.round(b.left+b.width/2), y:Math.round(b.top+30)}; }")
        pg.mouse.move(box['x'], box['y'])
        pg.mouse.down()
        pg.wait_for_timeout(520)
        pg.mouse.up()
        pg.wait_for_timeout(450)
        s5 = st(pg)
        check('PW 390 ①: 입국심사 아이콘 꾹 누르기(350ms) → 같은 바텀시트 열림 · 전체 화면은 안 열림',
              s5['sheet'] and not s5['viewer'] and s5['sheetItems'] == ['immStrict', 'visa', 'taxRefund', 'customs', 'taxiHotel', 'vault'],
              (s5['sheet'], s5['viewer'], s5['sheetItems']))
        close_any(pg)
        pg.wait_for_timeout(200)

        # ② 그룹형 — 시트 맨 위 색상 강조 topAction → 실제 본 기능
        pg.click('#v205RestToggle')
        pg.wait_for_timeout(600)
        g1 = st(pg)
        check('PW 390 ②: 🍽️ 레스토랑 탭 → 시트 (기존 5개) · 맨 위 골드 그라데이션 "메뉴주문 열기" + 메인 배지 (sticky)',
              g1['sheet'] and g1['sheetItems'] == ['delivery', 'restNearby', 'michelin', 'reviews', 'ledger']
              and '레스토랑 메뉴주문 열기' in g1['sheetTop'] and g1['badge'] == '메인'
              and 'linear-gradient' in g1['topGrad'] and g1['topPos'] == 'sticky', (g1['sheetTop'], g1['topGrad'][:60], g1['topPos']))
        pg.screenshot(path=os.path.join(SHOTS, 'v352_390_rest_sheet_main_button.png'))
        pg.click('#v347SheetTopAct')
        pg.wait_for_timeout(900)
        g1b = st(pg)
        check('PW 390 ②: 레스토랑 "메뉴주문 열기" → #menuFullModal 열림 · 시트 닫힘',
              g1b['menu'] and not g1b['sheet'], (g1b['menu'], g1b['sheet']))
        close_any(pg)

        pg.click('#v205PrepToggle')
        pg.wait_for_timeout(600)
        g2 = st(pg)
        check('PW 390 ②: 🧳 출국준비서류 시트 — 맨 위 "여행 전 필수 등록 열기" 색상 강조 버튼',
              g2['sheet'] and len(g2['sheetItems']) == 9 and '여행 전 필수 등록 열기' in g2['sheetTop']
              and g2['badge'] == '메인' and 'linear-gradient' in g2['topGrad'], g2['sheetTop'])
        pg.screenshot(path=os.path.join(SHOTS, 'v352_390_prep_sheet_main_button.png'))
        pg.click('#v347SheetTopAct')
        pg.wait_for_timeout(900)
        g2b = st(pg)
        check('PW 390 ②: 출국준비서류 "여행 전 필수 등록 열기" → #v238PreTripModal 열림',
              g2b['pretrip'] and not g2b['sheet'], (g2b['pretrip'], g2b['sheet']))
        close_any(pg)

        pg.click('#v210AirToggle')
        pg.wait_for_timeout(600)
        g3 = st(pg)
        check('PW 390 ②: 🛫 공항 혼잡도 시트 — 맨 위 "공항 혼잡도 열기" 색상 강조 버튼',
              g3['sheet'] and '공항 혼잡도 열기' in g3['sheetTop'] and g3['badge'] == '메인', g3['sheetTop'])
        pg.screenshot(path=os.path.join(SHOTS, 'v352_390_airitaly_sheet_main_button.png'))
        pg.click('#v347SheetTopAct')
        pg.wait_for_timeout(1000)
        g3b = st(pg)
        check('PW 390 ②: 공항 혼잡도 "열기" → #airportModal 열림 (요금제 잠금 아님 — 체험 중)',
              g3b['airport'] and not g3b['sheet'], (g3b['airport'], g3b['sheet']))
        close_any(pg)

        pg.click('#v210TransitBtn')
        pg.wait_for_timeout(600)
        g4 = st(pg)
        check('PW 390 ②: 🚇 대중교통 시트 — 맨 위 "대중교통 열기" 색상 강조 버튼',
              g4['sheet'] and '대중교통 열기' in g4['sheetTop'] and g4['badge'] == '메인', g4['sheetTop'])
        pg.screenshot(path=os.path.join(SHOTS, 'v352_390_transit_sheet_main_button.png'))
        pg.click('#v347SheetTopAct')
        pg.wait_for_timeout(900)
        g4b = st(pg)
        check('PW 390 ②: 대중교통 "열기" → #transitModal 열림',
              g4b['transit'] and not g4b['sheet'], (g4b['transit'], g4b['sheet']))
        close_any(pg)

        # 다크 모드 — 강조 버튼 여전히 그라데이션
        pg.evaluate("() => { try{ window.applyTheme && window.applyTheme('dark'); }catch(e){} document.documentElement.setAttribute('data-theme','dark'); }")
        pg.wait_for_timeout(300)
        pg.evaluate("() => { document.getElementById('v205PrepToggle').click(); }")
        pg.wait_for_timeout(550)
        d1 = st(pg)
        check('PW 390: 다크 모드에서도 본 기능 버튼 골드 그라데이션 유지', 'linear-gradient' in d1['topGrad'] and d1['sheet'], d1['topGrad'][:60])
        pg.screenshot(path=os.path.join(SHOTS, 'v352_390_prep_sheet_main_button_dark.png'))
        close_any(pg)
        check('PW 390 A 섹션 pageerror 0', len(errs) == 0, errs[:4])
        ctx.close()

        # ---------- B) 360×780 ----------
        ctx, pg, errs = fresh(360, 780)
        pg.click('#v205PrepToggle')
        pg.wait_for_timeout(600)
        b1 = st(pg)
        check('PW 360: 출국준비서류 시트 · 골드 본 기능 버튼 화면 안에 맞음 · 넘침 0',
              b1['sheet'] and '여행 전 필수 등록 열기' in b1['sheetTop'] and b1['iw'] == 360
              and pg.evaluate("() => { const t=document.getElementById('v347SheetTopAct'); const r=t.getBoundingClientRect(); return r.left>=0 && r.right<=innerWidth; }") is True)
        pg.screenshot(path=os.path.join(SHOTS, 'v352_360_prep_sheet_main_button.png'))
        close_any(pg)
        check('PW 360: pageerror 0', len(errs) == 0, errs[:4])
        ctx.close()

        # ---------- C) English UI — [퀵앱] → Quick · 메인 → Main · 날씨 → Weather ----------
        ctx, pg, errs = fresh(390, 844, lang='en')
        e0 = st(pg)
        check('PW EN: 날씨 라벨 "Weather" · [Quick] 알약 문구 적용 준비',
              e0['wxLab'] == 'Weather', e0['wxLab'])
        pg.click('#v265DiaryBtn')
        pg.wait_for_timeout(600)
        ep = [x for x in st(pg)['pill'] if x['id'] == 'v352Qpill_v265DiaryBtn']
        check('PW EN: 여행 일기 모달 안 알약 문구 "Quick" (7개 국어 라벨)',
              len(ep) == 1 and 'Quick' in ep[0]['txt'], ep)
        pg.screenshot(path=os.path.join(SHOTS, 'v352_390_diary_quick_pill_en.png'))
        pg.evaluate("() => { document.getElementById('v352Qpill_v265DiaryBtn').click(); }")
        pg.wait_for_timeout(800)
        e1 = st(pg)
        check('PW EN: 일기 시트 맨 위 본 기능 버튼 "Main" 배지 + 영어 라벨',
              e1['sheet'] and e1['badge'] == 'Main' and 'Open travel diary' in e1['sheetTop'], (e1['sheetTop'], e1['badge']))
        pg.screenshot(path=os.path.join(SHOTS, 'v352_390_diary_sheet_main_button_en.png'))
        close_any(pg)
        pg.evaluate("() => { document.getElementById('v205RestToggle').click(); }")
        pg.wait_for_timeout(600)
        e2 = st(pg)
        check('PW EN: 레스토랑 시트 — "Open restaurant menu order" + Main 배지',
              'Open restaurant menu order' in e2['sheetTop'] and e2['badge'] == 'Main', e2['sheetTop'])
        close_any(pg)
        check('PW EN: pageerror 0', len(errs) == 0, errs[:4])
        ctx.close()

        browser.close()
except Exception as exc:  # noqa: BLE001
    import traceback
    traceback.print_exc()
    check('Playwright 섹션 실행', False, str(exc)[:200])

# ======================================================================
print('\n=== v352 checks: %d개 · PASS %d · FAIL %d ===' % (checks[0], checks[0] - len(fails), len(fails)))
print('SHOTS:', SHOTS)
if fails:
    print('FAIL 목록:', ', '.join(fails))
    sys.exit(1)
print('ALL_PASS %d checks' % checks[0])
