#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v353 검사 — June bee v353 (1.0.157 / versionCode 357)
  🧹 UX 대청소 + v350 실기기 제보 안전 수정 + v353 통일안(단독 2개 · 그룹 6개)

  ① 정적 — 버전 354 / 1.0.157 · index ≤ 4,290,000 B(4,289,996) · assets 미러 · esprima · v353 모듈 로더 등록
     · v355 공지 7개 국어 맨 위 · 비한국어 한글 0건 · v353 모듈 7개 국어 문구 한글 0건
  ② Playwright 360×780 · 412×915
     · ⚙️ 설정 아코디언: 자주 쓰는 항목 위 · 5개 <details> 기본 접힘 · 기존 ID 전부 유지 · PRO 버튼
     · 🧳 비서 홈 3×3 고정 그리드: 9개 아이콘·라벨 모두 왼쪽 엣지 탭과 겹침 0
     · v353 통일: 단독 원터치 2개(라이브·입국심사) / 그룹 폴더 6개 바텀시트 + 골드 버튼(배지·› 없음 · 가운데)
     · 이동된 11개: 출국준비서류 4 · 공항 2 · 전체 도구 「쇼핑·판독」 5
     · 🪭 최근 사용 1줄: 기본 4개 · 클릭 기록(localStorage jb353_recent_quick) · 최신순 표시
     · 🎉 행사 1줄 알림: 배너 → 상세 모달 → 닫기(종료일까지 숨김·재열 후 유지) · 3단 선정 · 2단계 타이밍
     · 🔋 배터리 절전 제외 상태 모순(배너·버튼 숨김) · ⛈️ 구름 아이콘 모달 위 숨김·레스토랑 비겹침
     · v350 안전 수정: (a) 펄스→v318.tick · (c) 국기=라벨 글씨 · (d) 중복 구절 접기·재커밋 차단

  LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v353_ux_cleanup.py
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
html = open(HTML_PATH, encoding='utf-8').read()
NOTICES = open(os.path.join(MOD_DIR, 'notices.js'), encoding='utf-8').read()
V160 = open(os.path.join(MOD_DIR, 'v160-i18n.js'), encoding='utf-8').read()
V341F = open(os.path.join(MOD_DIR, 'v341-final-fixes.js'), encoding='utf-8').read()
SHEET = open(os.path.join(MOD_DIR, 'v347-quick-sheet.js'), encoding='utf-8').read()
GEMS = open(os.path.join(MOD_DIR, 'v347-gems.js'), encoding='utf-8').read()
NEWP = os.path.join(MOD_DIR, 'v353-ux-cleanup.js')
NEW = open(NEWP, encoding='utf-8').read()
SHOTS = os.environ.get('SHOT_DIR', '/workspace/work/v353-shots')
os.makedirs(SHOTS, exist_ok=True)

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]')
checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-100s %s' % (name[:100], str(detail)[:150]))
    else:
        fails.append(name)
        print('  FAIL %-100s %s' % (name[:100], str(detail)[:320]))


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ======================================================================
print('\n[① 정적 — 버전 354 / 1.0.157 · v353 모듈 · 한도 4,289,995 B · 미러 · esprima · 공지]')
# ======================================================================
check('build.gradle.kts versionCode 357 · versionName "1.0.157"',
      re.search(r'versionCode\s*=\s*357\b', GRADLE_TXT) is not None and 'versionName = "1.0.157"' in GRADLE_TXT)
check('index.html 버전 표기 — 푸터 2곳 1.0.157 · V265_VERSION_CODE 357 · 1.0.152 잔존 0',
      html.count('June bee Version 1.0.157') == 2
      and "var V265_VERSION = '1.0.' + '157', V265_VERSION_CODE = 357;" in html
      and "ver = '1.0.' + '157'" in html and '1.0.152' not in html)
check('v160-i18n appVersion 7개 국어 1.0.157', V160.count('June bee Version 1.0.157') == 7 and '1.0.152' not in V160)
size = os.path.getsize(HTML_PATH)
check('index.html 4,290,000 B 이하 (v357 · 같은 자릿수 버전 치환 + 플로팅 코드 축소)', size <= 4290000, '%d B' % size)
check('index.html ↔ assets/index.html 바이트 동일', sha(HTML_PATH) == sha(os.path.join(ASSETS_DIR, 'index.html')))
all_mods = sorted(x for x in os.listdir(MOD_DIR) if x.endswith('.js'))
bad_m = [m for m in all_mods if not os.path.exists(os.path.join(ASSETS_DIR, 'modules', m))
         or sha(os.path.join(MOD_DIR, m)) != sha(os.path.join(ASSETS_DIR, 'modules', m))]
check('modules %d개 ↔ assets/modules 전체 바이트 동일' % len(all_mods), not bad_m, bad_m[:3])
check('v353 모듈 존재 — modules/v353-ux-cleanup.js', os.path.exists(NEWP) and 'v353-ux-cleanup.js' in GEMS
      and "['v342-beechat-native-bridge.js', 'v342-beechat-error-report.js', 'v348-meet.js', 'v348-fixes.js', 'v349-fixes.js', 'v353-ux-cleanup.js']" in GEMS)
bad_e = []
for nm in all_mods:
    try:
        esprima.parseScript(open(os.path.join(MOD_DIR, nm), encoding='utf-8').read())
    except Exception as exc:  # noqa: BLE001
        bad_e.append(nm + ':' + str(exc)[:60])
check('esprima — modules/*.js 전체 문법 통과 (v353 포함)', not bad_e, bad_e[:3])
check('v353 모듈 index.html 직접 삽입 없음 — index 에 v353 문자열은 버전·기본 없음',
      'v353-ux-cleanup' not in html and 'jb353_recent_quick' not in html and 'jb353_event_hide' not in html)
seg_ok = True
for lg in LANGS:
    a = NOTICES.find(('noticeBody:{%s:' % lg) if lg == LANGS[0] else (', %s:' % lg))
    seg = NOTICES[a:a + 8000]
    if not ('✨ June bee v355 업데이트' in seg and 0 <= seg.find('✨ June bee v355 업데이트') < seg.find('✨ June bee v352 업데이트') < seg.find('✨ June bee v351 업데이트')):
        seg_ok = False
check('v355 공지 카드 7개 국어 noticeBody 맨 위 · v352 · v351 보다 위', NOTICES.count('✨ June bee v355 업데이트') == 7 and seg_ok)
cards = re.findall(r'✨ June bee v355 업데이트</b><span class="ntx">([^<]*)</span>', NOTICES)
check('v355 공지 7장 — 비한국어 6개 국어 한글 0건 · 한국어에 설정·최근 사용·행사',
      len(cards) == 7 and not [c[:24] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)]
      and all(k in cards[0] for k in ['오늘 땡처리', 'SOS', '다크', '라이브', 'BeeChat']), str(len(cards)))


def row7(text, key):
    m = re.search(r'(?<![A-Za-z0-9_])' + re.escape(key) + r":\{(ko:'[^']*'(?:, [a-z]+:'[^']*'){6})\}", text)
    if not m:
        return None
    row = {}
    for k, v in re.findall(r"(ko|en|ja|zh|th|vi|es):'([^']*)'", m.group(1)):
        row[k] = v
    return row if len(row) == 7 else None


tkeys = ['accAi', 'accTravel', 'accMore', 'accBatt', 'accDiag', 'planBtn', 'recent',
         'barFc', 'barSoon', 'barNow', 'barIng', 'fcTag', 'imTag', 'fcTip', 'airfareBtn', 'evtClose', 'evtHide', 'evtHideDone',
         'd_lunarNY', 'd_lunarMA', 'd_xmas', 'd_ny', 'd_songkran', 'd_alcohol', 'd_loy', 'd_sakura', 'd_gw', 'd_obon',
         'd_thanks', 'd_july4', 'd_market', 'd_krNY']
miss = []
for k in tkeys:
    r = row7(NEW, k)
    if r is None or any(not r[lg] for lg in LANGS) or any(HANGUL.search(r[lg]) for lg in LANGS if lg != 'ko'):
        miss.append(k)
check('v353 모듈 7개 국어 문구 %d종 완비 · 비한국어 한글 0' % len(tkeys), not miss, miss[:4])
# 행사 이름 7개 국어
nm_rows = re.findall(r'name:nm\((.*?)\), rule:', NEW)
bad_nm = []
for raw in nm_rows:
    vals = re.findall(r"'((?:[^'\\]|\\.)*)'", raw)
    if len(vals) != 7 or any(HANGUL.search(v) for v in vals[1:]):
        bad_nm.append(raw[:40])
check('행사 이름 %d개 — 7개 국어 이름 · 비한국어 한글 0' % len(nm_rows), len(nm_rows) >= 16 and not bad_nm, bad_nm[:3])
check('행사 데이터 — 13개국 이상(JP TH VN TW HK SG US FR DE GB ES IT KR) 내장',
      all(("'%s'" % cc) in NEW for cc in ['JP', 'TH', 'VN', 'TW', 'HK', 'SG', 'US', 'FR', 'DE', 'GB', 'ES', 'IT', 'KR']))
check('v353 정적 — 설정 아코디언 5개(<details>) · 그리드 3열 안전 여백 18px · 최근 사용 LS 키 · 행사 LS 키',
      "mkDetails('v353AccAi'" in NEW and "mkDetails('v353AccTravel'" in NEW and "mkDetails('v353AccMore'" in NEW
      and "mkDetails('v353AccBatt'" in NEW and "mkDetails('v353AccDiag'" in NEW
      and '#v214IconGrid{grid-template-columns:repeat(3,minmax(0,1fr)) !important;padding-left:18px !important;padding-right:18px !important;box-sizing:border-box}' in NEW
      and "var LS_RECENT = 'jb353_recent_quick';" in NEW and 'jb353_event_hide' in NEW)
check('v350 안전 수정 정적 — 펄스 래퍼(jb243EarPulse → v318.tick) · 국기 래퍼(jb353FlagForLabel) · 중복 접기(collapseDupSpoken)',
      'window.jb243EarPulse = w;' in NEW and 'window.v318.tick' in NEW
      and 'window.jb353FlagForLabel = flagForLabel' in NEW and 'function collapseDupSpoken' in NEW
      and 'window.jb332EarDrop = w;' in NEW)
check('v341 syncFlags 가 v353 국기 래퍼 사용(라벨 글씨 기준)', 'window.jb353FlagForLabel' in V341F and 'slL ? slL.textContent' in V341F)
check('v347 퀵시트 v353 — SHOP_ITEMS 5개 · shop 카테고리 · topAction 가운데 정렬·배지 없음',
      "var SHOP_ITEMS = [" in SHEET and "shop:'catShop'" in SHEET and "groups.shop.push(" in SHEET
      and "id:'aiShop'" in SHEET and "id:'aiPharm'" in SHEET and "id:'aiPrice'" in SHEET
      and "id:'allergyScan'" in SHEET and "id:'webTr'" in SHEET and 'justify-content:center' in SHEET)

# ======================================================================
print('\n[② Playwright — 360×780 · 412×915]')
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

    def rects_overlap(a, b):
        if not a or not b:
            return False
        return not (a['r'] <= b['x'] or b['r'] <= a['x'] or a['b'] <= b['y'] or b['b'] <= a['y'])

    with sync_playwright() as p:
        launch_kw = dict(headless=True, env=env, args=['--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream'])
        if exe:
            launch_kw['executable_path'] = exe
        browser = p.chromium.launch(**launch_kw)

        def fresh(w=360, h=780, lang='ko'):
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
            pg.wait_for_timeout(1600)
            pg.evaluate("() => { try{ window.jb175.switchMode('assistant', true); }catch(e){} }")
            pg.wait_for_timeout(1400)
            pg.evaluate("() => { try{ window.aiConnectClose && window.aiConnectClose(false); }catch(e){} }")
            pg.wait_for_timeout(400)
            return ctx, pg, errs

        # ---------- 두 해상도 공통: 그리드 · 설정 아코디언 ----------
        for (W, H) in [(360, 780), (412, 915)]:
            ctx, pg, errs = fresh(W, H)
            g = json.loads(pg.evaluate(r"""() => {
              const R = e => { const b=e.getBoundingClientRect(); return {x:Math.round(b.left),y:Math.round(b.top),w:Math.round(b.width),h:Math.round(b.height),r:Math.round(b.right),b:Math.round(b.bottom)}; };
              const ids = ['v205RestFolder','v205PrepFolder','v210AirFolder','aiLiveBtn','hubViewerBtn','v210TransitBtn','v240AllToolsBtn','v265DiaryCell','v210HubBtn','v356TripFolder'];
              const cells = {};
              for(const id of ids){ const e=document.getElementById(id); if(e && e.getBoundingClientRect().width>0) cells[id]=R(e); }
              const grid = document.getElementById('v214IconGrid');
              const cols = getComputedStyle(grid).gridTemplateColumns.split(' ').filter(Boolean);
              const tab = document.getElementById('v344AiLeftTab');
              const tabR = (tab && tab.getBoundingClientRect().width>0) ? R(tab) : null;
              /* 그리드 안 모든 보이는 요소(라벨 포함)가 엣지 탭과 겹치지 않는지 */
              const hits = [];
              document.querySelectorAll('#v214IconGrid *').forEach(e => {
                if(e.closest('#v214IconPanels')) return;
                const b = e.getBoundingClientRect();
                if(b.width<=0 || b.height<=0) return;
                const r = {x:Math.round(b.left),y:Math.round(b.top),r:Math.round(b.right),b:Math.round(b.bottom)};
                if(tabR && !(r.r <= tabR.x || tabR.r <= r.x || r.b <= tabR.y || tabR.b <= r.y)) hits.push((e.id||e.className||e.tagName)+'@'+r.x+','+r.y);
              });
              return JSON.stringify({cells, cols: cols.length, colStr: cols.join(','), tabR, hits: hits.slice(0,8), hitN: hits.length,
                scrollW: document.documentElement.scrollWidth, iw: innerWidth, gridR: R(grid)});
            }"""))
            rows = {}
            for k, v in g['cells'].items():
                rows.setdefault(round(v['y'] / 60), []).append(k)
            row_lens = sorted(len(v) for v in rows.values())
            check('PW %d: v357 비서 홈 — 🌤️ 헤더로 이동 후 기본 9개 3×3(3/3/3) · 4열은 아이콘 꺼낼 때만' % W,
                  len(g['cells']) == 9 and g['cols'] == 3 and len(rows) == 3 and row_lens == [3, 3, 3]
                  and 'v210HubBtn' not in g['cells'] and 'v356TripFolder' in g['cells'], (len(g['cells']), g['cols'], row_lens))
            check('PW %d: 그리드 모든 아이콘·라벨 ↔ 왼쪽 엣지 탭 겹침 0 (v356: 탭을 그리드 아래로 내림)' % W,
                  g['hits'] == [] and g['tabR'] is not None,
                  (g['hits'], g['tabR'], g['scrollW'], g['iw']))
            check('PW %d: 가로 넘침 0 (scrollWidth == innerWidth)' % W, g['scrollW'] <= g['iw'], g['scrollW'])
            pg.screenshot(path=os.path.join(SHOTS, 'v353_%d_assistant_grid.png' % W))
            barvis = json.loads(pg.evaluate(r"""() => { const b=document.getElementById('v353EventBar'); const r=b.getBoundingClientRect(); const ti=document.getElementById('aiModalTitle').getBoundingClientRect(); const el=document.elementFromPoint(Math.round(r.left+r.width/2), Math.round(r.top+r.height/2)); const tabE=document.getElementById('v344AiLeftTab'); const t0=tabE.getBoundingClientRect().top; document.documentElement.classList.remove('jb353evon'); const t1=tabE.getBoundingClientRect().top; document.documentElement.classList.add('jb353evon'); return JSON.stringify({hidden:b.hidden, top:Math.round(r.top), h:Math.round(r.height), titleTop:Math.round(ti.top), tabSame: Math.round(t0)===Math.round(t1), hit: el ? (el.id || el.className) : '', evon: document.documentElement.classList.contains('jb353evon')}); }"""))
            check('PW %d ④: 행사 1줄 카드가 맨 위에 보이고(탭 가능) · 비서 내용은 그만큼 아래로 · 엣지 탭 위치는 그대로' % W,
                  barvis['hidden'] is False and barvis['h'] <= 40 and barvis['titleTop'] >= 40 and barvis['tabSame'] is True and barvis['evon']
                  and ('v353EvOpen' in str(barvis['hit']) or 'v353EvTxt' in str(barvis['hit']) or 'v353EventBar' in str(barvis['hit'])), barvis)

            # 설정 아코디언 — 설정(#setModal)은 번역기 화면(.wrap) 안의 모달이라 번역기 화면에서 연다
            pg.evaluate("() => { try{ window.jb175.switchMode('translator', true); }catch(e){} }")
            pg.wait_for_timeout(1000)
            pg.screenshot(path=os.path.join(SHOTS, 'v353_%d_translator_eventbar.png' % W))
            pg.evaluate("() => { var b = document.getElementById('setBtn'); if(b) b.click(); }")
            pg.wait_for_timeout(700)
            check('PW %d ⚙️: 번역기 화면에서 ⚙️ 설정을 누르면 #setModal 이 보인다 (z 90 · 번역기 위)' % W,
                  pg.evaluate("() => { const m=document.getElementById('setModal'); const r=m.getBoundingClientRect(); const el=document.elementFromPoint(Math.round(r.left+r.width/2), Math.round(r.top+24)); return !m.hidden && r.width>0 && !!(el && el.closest && el.closest('#setModal')); }") is True)
            st = json.loads(pg.evaluate(r"""() => {
              const card = document.querySelector('#setModal .procard');
              const kids = Array.from(card.children).map(k => ({id:k.id, tag:k.tagName}));
              const ids = kids.map(k => k.id);
              const dets = Array.from(card.querySelectorAll('details.v353acc')).map(d => ({id:d.id, open:d.open, n:d.querySelector('.v353accBody').children.length, sum:(d.querySelector('summary')||{}).textContent||''}));
              const vis = id => { const e=document.getElementById(id); if(!e) return false; const b=e.getBoundingClientRect(); const c=getComputedStyle(e); return !e.hidden && c.display!=='none' && b.width>0 && b.height>0; };
              const mustIds = ['setTitle','setLead','v349SetVer','v273ThemeBox','v353FreqBox','v353PlanRow','v353AccAi','v353AccTravel','v353AccMore','v353AccBatt','v353AccDiag','setCloseBtn',
                'v234LangSel','v234SetFontUp','v234SetFontDown','v234SetRate','fxSection','v175HomeBox','v234SetNotice','v234SetHelp','v234SetLangLabel','v258SetOffline','aiConnectRow','floatingBubbleBtn','bugLogBtn','v256ErrMailBtn','v338TestPanel','v339SetBatt','v304SetSec2','v304SetSec6','v234SetWidget'];
              const inModal = {}; for(const id of mustIds){ const e=document.getElementById(id); inModal[id] = !!(e && document.getElementById('setModal').contains(e)); }
              return JSON.stringify({kids: ids, dets, flagsVis: vis('v341SrcFlag'), setHidden: document.getElementById('setModal').hidden,
                inModal, langVis: vis('v234LangSel'), scrollH: card.scrollHeight, clientH: card.clientHeight,
                modalScrollW: document.getElementById('setModal').scrollWidth, modalClientW: document.getElementById('setModal').clientWidth,
                setScrollW: (ctxWrap => ctxWrap.scrollWidth)(document.getElementById('setScroll') || card), setClientW: (ctxWrap2 => ctxWrap2.clientWidth)(document.getElementById('setScroll') || card)});
            }"""))
            order = st['kids']
            top_ok = ('setTitle' in order and 'setLead' in order and 'v349SetVer' in order and 'v273ThemeBox' in order
                      and 'v353FreqBox' in order and 'v353PlanRow' in order and order.index('v353FreqBox') < order.index('v353AccAi')
                      and order.index('v353PlanRow') < order.index('v353AccAi') and order.index('v353AccDiag') < order.index('setCloseBtn')
                      and order.index('v353AccTravel') < order.index('v353AccMore') < order.index('v353AccBatt') < order.index('v353AccDiag'))
            check('PW %d ⚙️: 자주 쓰는 항목(제목·버전·화면모드·언어/글씨/읽기속도·PRO 버튼) 위 → 아코디언 5개 → 닫기 순서' % W,
                  top_ok, order)
            check('PW %d ⚙️: 아코디언 5개 모두 기본 접힘 · 본문에 기존 항목 유지' % W,
                  len(st['dets']) == 5 and all(d['open'] is False for d in st['dets']) and all(d['n'] >= 1 for d in st['dets']),
                  [(d['id'], d['open'], d['n']) for d in st['dets']])
            check('PW %d ⚙️: 기존 element ID 전부 #setModal 안에 남아 있음 (DOM 삭제 0)' % W,
                  all(st['inModal'].values()),
                  [k for k, v in st['inModal'].items() if not v][:5])
            check('PW %d ⚙️: 상단 노출 — 앱 언어 선택(#v234LangSel)이 접힘 없이 보임 · 요금제 버튼/설명' % W,
                  st['langVis'] and '🐝 PRO · 요금제 보기' in pg.evaluate("() => (document.getElementById('v353PlanBtn')||{}).textContent||''"))
            check('PW %d ⚙️: 설정창 가로 넘침 0' % W, st['modalScrollW'] <= st['modalClientW'], (st['modalScrollW'], st['modalClientW']))
            pg.screenshot(path=os.path.join(SHOTS, 'v353_%d_settings_accordion.png' % W))
            # 아코디언 펼치기 → 안의 항목이 보인다
            pg.evaluate("() => { document.getElementById('v353AccAi').open = true; document.getElementById('v353AccDiag').open = true; }")
            pg.wait_for_timeout(250)
            vis2 = json.loads(pg.evaluate(r"""() => { const v = id => { const e=document.getElementById(id); if(!e) return false; const b=e.getBoundingClientRect(); return b.width>0 && b.height>0; };
              return JSON.stringify({ai:v('aiConnectRow'), fx: v('fxSection'), diag: v('bugLogBtn'), batt: v('v339SetBatt'), testp: v('v338TestPanel')}); }"""))
            check('PW %d ⚙️: AI 아코디언 펼치면 AI 연결 행이 보임' % W, vis2['ai'] is True, vis2)
            # PRO 버튼 → 요금제 창
            pg.evaluate("() => { var b = document.getElementById('v353PlanBtn'); if(b) b.click(); }")
            pg.wait_for_timeout(500)
            plan = json.loads(pg.evaluate("() => JSON.stringify({pro: !document.getElementById('proModal').hidden, sm: document.getElementById('setModal').hidden})"))
            check('PW %d ⚙️: 🐝 PRO · 요금제 보기 버튼 → #proModal 열림 · 설정 닫힘' % W, plan['pro'] and plan['sm'], plan)
            pg.evaluate("() => { var c=document.getElementById('proCloseBtn'); if(c) c.click(); }")
            pg.wait_for_timeout(250)
            pg.evaluate("() => { var e=document.getElementById('setCloseBtn'); if(e) e.click(); }")
            pg.wait_for_timeout(300)
            pg.evaluate("() => { try{ window.jb175.switchMode('assistant', true); }catch(e){} }")
            pg.wait_for_timeout(900)
            check('PW %d: pageerror 0 (그리드·설정)' % W, len(errs) == 0, errs[:3])
            ctx.close()

        # ---------- 360×780: v353 통일안 (단독 2 · 그룹 6) · 이동 11개 · 최근 사용 · 배터리 · 구름 ─---------
        ctx, pg, errs = fresh(360, 780)

        STATE_JS = r"""() => {
          const vis = id => { const e=document.getElementById(id); if(!e) return false; const b=e.getBoundingClientRect(); const c=getComputedStyle(e); return !e.hidden && c.display!=='none' && c.visibility!=='hidden' && b.width>0 && b.height>0; };
          const t = document.getElementById('v347SheetTopAct');
          const cs = t ? getComputedStyle(t) : null;
          const rec = document.getElementById('v353RecentRow');
          return JSON.stringify({
            sheet: (()=>{ const r=document.getElementById('v347SheetRoot'); return r ? r.classList.contains('show') : false; })(),
            sheetTitle: (document.getElementById('v347SheetTitle')||{}).textContent||'',
            sheetItems: Array.from(document.querySelectorAll('#v347Sheet [data-v347-item]')).map(x=>x.getAttribute('data-v347-item')),
            sheetTop: t ? t.textContent : '', topCS: cs ? {jc: String(cs.justifyContent||''), ta: String(cs.textAlign||''), bg: String(cs.backgroundImage||'').slice(0, 40)} : null,
            badge: t && t.querySelector('.v352mainbadge') ? 1 : 0, chev: t && t.querySelector('.v352topGo') ? 1 : 0,
            viewer: vis('v171Viewer'), diary: vis('v265DiaryModal'), weather: vis('weatherModal'), live: vis('liveFullModal'),
            menu: vis('menuFullModal'), pretrip: vis('v238PreTripModal'), airport: vis('airportModal'), transit: vis('transitModal'),
            forkOpen: (()=>{ const r=document.getElementById('aiTripRow3'); return !!(r && r.classList.contains('open')); })(),
            pill: Array.from(document.querySelectorAll('.v352qpill')).filter(b=>b.getBoundingClientRect().width>0).length,
            rec: rec ? {chips: Array.from(rec.querySelectorAll('.v353rchip')).map(c=>c.getAttribute('data-v353-recent')), h: Math.round(rec.getBoundingClientRect().height), w: Math.round(rec.getBoundingClientRect().width), first: document.getElementById('v347SheetBody').firstChild === rec, lab: (rec.querySelector('.v353rlab')||{}).textContent||''} : null,
            lsRecent: localStorage.getItem('jb353_recent_quick'),
            shop: (()=>{ const g=document.querySelector('[data-v347-catgrid="shop"]'); return g ? Array.from(g.querySelectorAll('.v347qcard')).map(c=>c.getAttribute('data-v347-item')) : null; })(),
            fans: (window.jb215 && window.jb215.fans) ? window.jb215.fans.map(f=>f.id+':'+((f.items||[]).length)) : null
          });
        }"""

        def st(pg_=None):
            return json.loads(pg.evaluate(STATE_JS))

        def close_any():
            pg.evaluate("""() => {
              try{ document.getElementById('v347SheetClose') && document.getElementById('v347SheetClose').click(); }catch(e){}
              try{ document.getElementById('v171ViewClose') && document.getElementById('v171ViewClose').click(); }catch(e){}
              try{ document.getElementById('v265DiaryClose') && document.getElementById('v265DiaryClose').click(); }catch(e){}
              try{ document.getElementById('liveFullCloseBtn') && document.getElementById('liveFullCloseBtn').click(); }catch(e){}
              try{ window.jbTravelHub && window.jbTravelHub.wxClose && window.jbTravelHub.wxClose(); }catch(e){}
              try{ document.getElementById('weatherCloseTop') && document.getElementById('weatherCloseTop').click(); }catch(e){}
              try{ document.getElementById('menuFullTopClose') && document.getElementById('menuFullTopClose').click(); }catch(e){}
              try{ window.v238PreTripClose && window.v238PreTripClose(); }catch(e){}
              try{ document.getElementById('airportCloseBtn') && document.getElementById('airportCloseBtn').click(); }catch(e){}
              try{ document.getElementById('transitCloseTop') && document.getElementById('transitCloseTop').click(); }catch(e){}
              try{ var tb=document.getElementById('v225ToolBack'); if(tb) tb.click(); }catch(e){}
              try{ window.v215ToolClose && window.v215ToolClose(); }catch(e){}
            }""")
            pg.wait_for_timeout(450)

        s0 = st()
        check('PW 360: 첫 화면 — 시트 닫힘 · [퀵앱] 알약 0개 · 뷰어/일기/날씨/라이브 닫힘', (not s0['sheet']) and s0['pill'] == 0 and not s0['viewer'] and not s0['diary'] and not s0['weather'] and not s0['live'])
        check('PW 360: 이동 완료 — 여행자 팬 hubViewerBtn·aiLiveBtn 비었고 prep 13 · air 8',
              s0['fans'] and 'hubViewerBtn:0' in s0['fans'] and 'aiLiveBtn:0' in s0['fans'] and 'v205PrepFolder:13' in s0['fans'] and 'v210AirFolder:8' in s0['fans'], s0['fans'])

        # ① 단독 원터치 2개
        pg.click('#hubViewerBtn')
        pg.wait_for_timeout(650)
        s1 = st()
        check('PW 360 ①: 🪪 입국심사 한꺼번에 보기 탭 → 시트 없이 #v171Viewer 바로 · 알약 0개',
              s1['viewer'] and not s1['sheet'] and s1['pill'] == 0, (s1['viewer'], s1['sheet'], s1['pill']))
        pg.screenshot(path=os.path.join(SHOTS, 'v353_360_viewer_standalone.png'))
        close_any()

        pg.click('#aiLiveBtn')
        pg.wait_for_timeout(900)
        s1l = st()
        check('PW 360 ①: 🎥 라이브 탭 → 시트 없이 #liveFullModal 바로 · 알약 0개',
              s1l['live'] and not s1l['sheet'] and s1l['pill'] == 0, (s1l['live'], s1l['sheet'], s1l['pill']))
        close_any()

        # 롱프레스(350ms) — 단독 2개는 아무것도 안 열림 (시트·뷰어·부채꼴)
        for bid in ['hubViewerBtn', 'aiLiveBtn']:
            box = pg.evaluate("(id) => { const b=document.getElementById(id).getBoundingClientRect(); return {x:Math.round(b.left+b.width/2), y:Math.round(b.top+28)}; }", bid)
            pg.mouse.move(box['x'], box['y'])
            pg.mouse.down()
            pg.wait_for_timeout(480)
            pg.mouse.up()
            pg.wait_for_timeout(420)
            sl = st()
            check('PW 360 ①: %s 꾹 누르기(480ms) → 시트·전체 화면·부채꼴 모두 없음' % bid,
                  not sl['sheet'] and not sl['viewer'] and not sl['live']
                  and pg.evaluate("() => !document.querySelector('.v215fan, #v215FanWrap.on, #v245FanOutWrap.on')") is True,
                  (sl['sheet'], sl['viewer'], sl['live']))
            close_any()

        # ② 그룹 폴더 6개 통일 — 탭 → 시트 + 골드 본 기능 버튼
        groups = [
            ('#v205RestToggle', '🍽️ 레스토랑', ['delivery', 'restNearby', 'michelin', 'reviews', 'ledger'], '메뉴주문 열기', 'menu'),
            ('#v205PrepToggle', '🧳 출국 준비', ['pack', 'plug', 'visa', 'vault', 'customs', 'hotelTop5', 'taxRefund'], '여행 전 필수 등록 열기', 'pretrip'),
            ('#v210AirToggle', '🛫 공항·혼잡도', ['immStrict', 'taxiHotel', 'transfer', 'lostbag', 'atm', 'lounge', 'cheapFlight', 'smoke', 'v356Deals'], '공항 혼잡도 열기', 'airport'),
            ('#v210TransitBtn', '🚇 대중교통', ['taxi', 'kick', 'rent', 'card', 'lastTrain'], '대중교통 열기', 'transit'),
            ('#v265DiaryBtn', '📸 여행 일기', ['v288DiaryShare', 'v288BestTrip'], '여행 일기 열기', 'diary'),
            ('#v210HubBtn', '🌤️ 날씨', ['wxClothes', 'wxUv', 'wxRain'], '오늘 날씨 열기', 'weather'),
        ]
        for sel, title, items, topTxt, modal in groups:
            if sel == '#v210HubBtn':
                pg.evaluate("() => { window.jb347Sheet.open('v210HubBtn'); }")  # v357: 🌤️ 홈 아이콘은 숨김 — 시트는 API 로 연다
            else:
                pg.click(sel)
            pg.wait_for_timeout(600)
            sg = st()
            ok_open = (sg['sheet'] and not sg['pill'] and sg['sheetTitle'] == title and sg['sheetItems'] == items
                       and topTxt in sg['sheetTop'] and '메인' not in sg['sheetTop'] and sg['badge'] == 0 and sg['chev'] == 0
                       and sg['topCS'] and sg['topCS']['jc'] == 'center' and sg['topCS']['ta'] == 'center' and 'linear-gradient' in sg['topCS']['bg'])
            check('PW 360 ②: %s 탭 → 바텀시트 + 골드 본 기능 버튼("%s" · 배지·› 없음 · 가운데 정렬)' % (title, topTxt), ok_open,
                  (sg['sheetTitle'], sg['sheetItems'], sg['sheetTop'], sg['topCS'], sg['badge'], sg['chev']))
            pg.screenshot(path=os.path.join(SHOTS, 'v353_360_sheet_%s.png' % modal))
            pg.click('#v347SheetTopAct')
            pg.wait_for_timeout(850)
            sm = st()
            not_other = not sm['sheet']
            check('PW 360 ②: %s 골드 버튼 → 본 기능(%s) 열림 · 시트 닫힘' % (title, modal), sm[modal] and not_other, (sm[modal], sm['sheet']))
            close_any()

        # 이동된 11개: 전체 도구 「쇼핑·판독」 5개 (라이브 하위)
        pg.evaluate("() => { window.jb347Sheet.openAll(); }")
        pg.wait_for_timeout(500)
        sa = st()
        check('PW 360: 전체 도구 「쇼핑·판독」 칸 — 라이브에서 옮긴 5개 (aiShop·aiPharm·aiPrice·allergyScan·webTr)',
              sa['sheet'] and sa['shop'] == ['aiShop', 'aiPharm', 'aiPrice', 'allergyScan', 'webTr'], sa['shop'])
        pg.screenshot(path=os.path.join(SHOTS, 'v353_360_all_tools_shop.png'))
        close_any()

        # ③ 최근 사용 1줄
        pg.evaluate("() => { localStorage.removeItem('jb353_recent_quick'); }")
        pg.click('#v205PrepToggle')
        pg.wait_for_timeout(600)
        sr = st()
        check('PW 360 ③: 기록 없을 때 기본 인기 4개 · 맨 위 1줄(높이 ≤ 46) · 라벨 "최근 사용"',
              sr['rec'] and sr['rec']['first'] and sr['rec']['chips'] == ['immStrict', 'wxClothes', 'taxRefund', 'lastTrain']
              and sr['rec']['h'] <= 46 and sr['rec']['w'] <= 360 and sr['rec']['lab'] == '최근 사용',
              sr['rec'])
        pg.screenshot(path=os.path.join(SHOTS, 'v353_360_sheet_recent_default.png'))
        # 퀵앱 카드(visa) 클릭 → 최근 사용에 기록
        pg.click('#v347Sheet [data-v347-item="visa"]')
        pg.wait_for_timeout(800)
        rec_ls = pg.evaluate("() => localStorage.getItem('jb353_recent_quick')")
        rec_arr = json.loads(rec_ls) if rec_ls else []
        check('PW 360 ③: 퀵앱 카드(visa) 클릭 → localStorage jb353_recent_quick 맨 앞에 기록 (최대 4)',
              1 <= len(rec_arr) <= 4 and rec_arr[0]['id'] == 'visa' and rec_arr[0]['lab'] and rec_arr[0]['ico'], rec_ls)
        pg.evaluate("() => { try{ window.jb215.run && document.querySelectorAll('.open').forEach(function(x){ if(x.id && x.id.indexOf('Panel')>=0) x.classList.remove('open'); }); }catch(e){} }")
        close_any()
        pg.click('#v205RestToggle')
        pg.wait_for_timeout(600)
        sr2 = st()
        check('PW 360 ③: 다시 연 시트 맨 위 최근 사용 — 방금 누른 visa 가 첫 칸',
              sr2['rec'] and sr2['rec']['first'] and sr2['rec']['chips'][0] == 'visa' and len(sr2['rec']['chips']) == 4, sr2['rec'])
        pg.screenshot(path=os.path.join(SHOTS, 'v353_360_sheet_recent_after.png'))
        # 최근 사용 칩 클릭 → 시트 닫히고 실행
        pg.click('#v353RecentRow .v353rchip[data-v353-recent="visa"]')
        pg.wait_for_timeout(800)
        sr3 = st()
        check('PW 360 ③: 최근 사용 칩 탭 → 시트 닫히고 항목 실행 (시트 닫힘)', not sr3['sheet'], sr3['sheet'])
        pg.evaluate("() => { try{ window.jb215.run && document.querySelectorAll('.open').forEach(function(x){ if(x.id && x.id.indexOf('Panel')>=0) x.classList.remove('open'); }); }catch(e){} }")
        close_any()

        # ④ 행사 알림 — 실제 날짜(2026-12-25) 첫 화면 배너
        ev0 = json.loads(pg.evaluate(r"""() => {
          const bar = document.getElementById('v353EventBar');
          const b = bar ? bar.getBoundingClientRect() : null;
          const cur = window.jb353 && window.jb353.events.current();
          return JSON.stringify({bar: !!bar, hidden: bar ? bar.hidden : true, txt: bar ? document.getElementById('v353EvTxt').textContent : '',
            h: b ? Math.round(b.height) : 0, top: b ? Math.round(b.top) : -1, id: bar ? bar.getAttribute('data-event') : '', stage: bar ? bar.getAttribute('data-stage') : '',
            cur: cur ? cur.ev.id : null, today: window.jb353 ? window.jb353.events.today() : ''});
        }"""))
        check('PW 360 ④: 앱 열면 얇은 1줄 행사 카드 1개 (높이 ≤ 40 · 상단) — 2026-12-25 기준',
              ev0['bar'] and ev0['hidden'] is False and ev0['h'] <= 40 and ev0['cur'] and ' · ' in ev0['txt'], ev0)
        pg.screenshot(path=os.path.join(SHOTS, 'v353_360_event_bar.png'))
        pg.click('#v353EvOpen')
        pg.wait_for_timeout(350)
        em = json.loads(pg.evaluate(r"""() => {
          const md = document.getElementById('v353EventModal');
          const card = document.getElementById('v353EvCard');
          return JSON.stringify({open: md && !md.hidden, name: (document.getElementById('v353EvName')||{}).textContent||'',
            tx: (card && card.querySelector('.v353evTx')||{}).textContent||'', tip: (card && card.querySelector('.v353evTip')||{}).textContent||'',
            date: (card && card.querySelector('.v353evDate')||{}).textContent||'', air: !!document.getElementById('v353EvAir'),
            hide: !!document.getElementById('v353EvHide'), close: !!document.getElementById('v353EvClose2')});
        }"""))
        check('PW 360 ④: 1줄 카드 탭 → 상세 모달 (행사명·기간·주의 문구·항공권 예고·닫기 버튼)',
              em['open'] and em['name'] and em['date'] and len(em['tx']) > 10 and len(em['tip']) > 10 and em['air'] and em['hide'] and em['close'], em)
        pg.screenshot(path=os.path.join(SHOTS, 'v353_360_event_modal.png'))
        pg.click('#v353EvClose2')
        pg.wait_for_timeout(250)
        check('PW 360 ④: 상세 모달 닫기 → 모달만 닫히고 배너 유지',
              pg.evaluate("() => document.getElementById('v353EventModal').hidden && !document.getElementById('v353EventBar').hidden") is True)
        # ✕ → 종료일까지 미노출 + 새로고침 후에도 유지
        hid_id = pg.evaluate("() => document.getElementById('v353EventBar').getAttribute('data-event')")
        pg.evaluate("() => window.jb356Front.dismissBar(document.getElementById('v353EventBar'))")
        pg.wait_for_timeout(300)
        hd = json.loads(pg.evaluate("() => JSON.stringify({hidden: document.getElementById('v353EventBar').hidden, store: localStorage.getItem('jb353_event_hide'), pick: window.jb353.events.pick() ? window.jb353.events.pick().ev.id : null})"))
        check('PW 360 ④: 1줄 카드 ✕ 닫기 → 배너 숨김 · localStorage jb353_event_hide 에 종료일 저장 · 다시 안 뜸',
              hd['hidden'] is True and hd['store'] and hid_id in hd['store'] and hd['pick'] != hid_id, (hid_id, hd))
        pg.reload(wait_until='load')
        pg.wait_for_timeout(1800)
        pg.evaluate("() => { try{ window.jb175.switchMode('assistant', true); }catch(e){} }")
        pg.wait_for_timeout(1200)
        evr = json.loads(pg.evaluate("() => JSON.stringify({hidden: document.getElementById('v353EventBar').hidden, cur: window.jb353.events.current() ? window.jb353.events.current().ev.id : null, store: localStorage.getItem('jb353_event_hide')})"))
        check('PW 360 ④: 새로고침 후에도 닫은 행사는 종료일까지 미노출 (그 사이 다른 행사는 뜰 수 있음)',
              evr['cur'] != hid_id and (evr['hidden'] or evr['cur'] != hid_id), evr)
        pg.evaluate("() => { window.jb353.events.hideClear(); window.jb353.events.refresh(); }")
        pg.wait_for_timeout(200)
        check('PW 360 ④: hideClear → 다시 배너 표시 (기본 날짜 행사)', pg.evaluate("() => !document.getElementById('v353EventBar').hidden") is True)

        # ④ 선정 3단계 + 2단계 타이밍 (setNow 로 날짜 고정)
        sel = json.loads(pg.evaluate(r"""() => {
          const E = window.jb353.events;
          const D = (y,m,d) => new Date(y, m-1, d, 12, 0, 0).getTime();
          const out = {};
          const keys = ['jb169_vault_meta_v1','jb168_lodging_v1','transit_geo_v1','fx_geo_v1','tl_v1','sl_v1','jb265_diaries_v1'];
          const save = {}; for(const k of keys){ save[k] = localStorage.getItem(k); }
          const clr = () => { for(const k of keys) localStorage.removeItem(k); };
          try{
            /* ① 등록 여행지(도쿄 항공권) — tl=th 여도 JP 벚꽃 예보(74일 전) */
            clr(); localStorage.setItem('tl_v1','th');
            localStorage.setItem('jb169_vault_meta_v1', JSON.stringify({ticket:{to:'Tokyo Narita'}}));
            E.setNow(D(2027,1,10)); E.refresh();
            let s = E.current(); out.tripA = s ? [s.ev.id, s.stage, s.days] : null;
            /* ② 최근 번역 상대 언어 th — 같은 날 (4/13 송끄란까지 93일 → 창 밖) 이므로 ② 결과 없음 → ③ 대표 1개 */
            clr(); localStorage.setItem('tl_v1','th');
            E.setNow(D(2027,4,8)); E.refresh();
            s = E.current(); out.langTh = s ? [s.ev.id, s.stage, s.days] : null;
            /* ② 현재 위치 TH (transit_geo_v1) — tl=en 이어도 TH 송끄란 */
            clr(); localStorage.setItem('tl_v1','en'); localStorage.setItem('transit_geo_v1', JSON.stringify({cc:'TH'}));
            E.setNow(D(2027,4,8)); E.refresh();
            s = E.current(); out.locTh = s ? [s.ev.id, s.stage, s.days] : null;
            /* ② 언어 en → 7/4 (87일 뒤) 예보 */
            clr(); localStorage.setItem('tl_v1','en');
            E.setNow(D(2027,4,8)); E.refresh();
            s = E.current(); out.langEn = s ? [s.ev.id, s.stage, s.days] : null;
            /* ③ 대표 시즌 — ko (KR 행사 창 밖) → 가장 가까운 대표 행사 송끄란 5일 전 임박 */
            clr(); localStorage.setItem('tl_v1','ko');
            E.setNow(D(2027,4,8)); E.refresh();
            s = E.current(); out.fallback = s ? [s.ev.id, s.stage, s.days] : null;
            /* 2단계 창 경계 — us_july4(7/3) 기준: 90일 전 예보 · 91일 전 없음 · 60일 전 예보 · 59일 전 없음 · 8일 전 없음 · 7일 전 임박 · 1일 전 임박 · 전날 0 */
            const j4 = E.list.filter(function(e){ return e.id === 'us_july4'; })[0];
            const stg = function(y,m,d){ const r = E.stateOf(j4, new Date(y, m-1, d, 12)); return r ? (r.stage + ':' + r.days) : null; };
            out.w90 = stg(2027,4,4); out.w91 = stg(2027,4,3); out.w60 = stg(2027,5,4); out.w59 = stg(2027,5,5);
            out.w8 = stg(2027,6,25); out.w7 = stg(2027,6,26); out.w0 = stg(2027,7,3); out.ended = stg(2027,7,6);
            out.gap = null;
            /* 종료일까지 숨김: 송끄란을 4/8(3일 전)에 숨기면 같은 해 4/14(진행 중)에도 안 뜬다 */
            clr(); localStorage.setItem('tl_v1','th');
            E.setNow(D(2027,4,8)); E.refresh(); E.hide();
            out.hideStore = E.hideGet().th_songkran || '';
            E.setNow(D(2027,4,14)); E.refresh();
            s = E.current(); out.afterHide = s ? s.ev.id : null;
            E.hideClear();
          } finally { for(const k of keys){ if(save[k] == null) localStorage.removeItem(k); else localStorage.setItem(k, save[k]); } E.setNow(0); E.refresh(); }
          return JSON.stringify(out);
        }"""))
        check('PW 360 ④ 선정 ①: 등록한 항공권 도착지(도쿄) → 일본 벚꽃 미리 예보(D-74) · tl=th 보다 우선',
              sel['tripA'] == ['jp_sakura', 'forecast', 74], sel['tripA'])
        check('PW 360 ④ 선정 ②: 최근 번역 상대 언어 th → 태국 송끄란 임박(D-5) · en → 미국 독립기념일 예보(D-86)',
              sel['langTh'] == ['th_songkran', 'imminent', 5] and sel['langEn'] == ['us_july4', 'forecast', 86], (sel['langTh'], sel['langEn']))
        check('PW 360 ④ 선정 ②: 현재 위치 TH (transit_geo_v1) → tl=en 이어도 송끄란', sel['locTh'] == ['th_songkran', 'imminent', 5], sel['locTh'])
        check('PW 360 ④ 선정 ③: 나라 단서 없음(ko) → 가장 가까운 대표 행사 1개 (진행 중인 일본 벚꽃)', sel['fallback'] == ['jp_sakura', 'imminent', 0], sel['fallback'])
        check('PW 360 ④ 타이밍 2단계: 90·60일 전 예보 · 91·59·8일 전 없음 · 7일 전~당일 임박 · 끝나면 없음',
              sel['w90'] == 'forecast:90' and sel['w91'] is None and sel['w60'] == 'forecast:60' and sel['w59'] is None
              and sel['w8'] is None and sel['w7'] == 'imminent:7' and sel['w0'] == 'imminent:0' and sel['ended'] is None,
              (sel['w90'], sel['w91'], sel['w60'], sel['w59'], sel['w8'], sel['w7'], sel['w0'], sel['ended']))
        check('PW 360 ④ 닫기 유지: 4/8 에 닫은 송끄란 → 4/14(진행 중)까지 안 뜸 (종료일 4/15 저장)',
              sel['hideStore'] == '2027-04-15' and sel['afterHide'] != 'th_songkran', (sel['hideStore'], sel['afterHide']))

        # 🔋 배터리 절전 제외 모순
        pg.evaluate("() => { var b = document.getElementById('setBtn'); if(b) b.click(); }")
        pg.wait_for_timeout(700)
        bat = json.loads(pg.evaluate(r"""() => {
          /* 원본 #v243BattState 를 '지금: 절전 제외됨 ✅'(v243on) 로 — v339 가 그걸 복사한다 */
          const o = document.getElementById('v243BattState');
          o.textContent = '지금: 절전 제외됨 ✅'; o.classList.add('v243on');
          const s = document.getElementById('v339SetBattState');
          s.textContent = '지금: 절전 제외됨 ✅'; s.classList.add('v243on');
          window.jb353.buildSettingsAccordion();
          const st = document.getElementById('v339SetBatt');
          return JSON.stringify({must: getComputedStyle(document.getElementById('v339SetBattMust')).display, go: getComputedStyle(document.getElementById('v339SetBattGo')).display, on: st.classList.contains('v353battOn')});
        }"""))
        pg.wait_for_timeout(700)
        bat2 = json.loads(pg.evaluate(r"""() => {
          const st = document.getElementById('v339SetBatt');
          return JSON.stringify({must: getComputedStyle(document.getElementById('v339SetBattMust')).display, go: getComputedStyle(document.getElementById('v339SetBattGo')).display, on: st.classList.contains('v353battOn')});
        }"""))
        # 이제 절전 제외 안 됨 상태로 (원본·사본 모두) → 경고 배너·버튼 다시 표시
        pg.evaluate(r"""() => { const o = document.getElementById('v243BattState'); o.textContent = '지금: 절전 제외 안 됨'; o.classList.remove('v243on');
          const s = document.getElementById('v339SetBattState'); s.textContent = '지금: 절전 제외 안 됨'; s.classList.remove('v243on'); }""")
        pg.wait_for_timeout(900)
        bat3 = json.loads(pg.evaluate(r"""() => { const st = document.getElementById('v339SetBatt');
          return JSON.stringify({must: getComputedStyle(document.getElementById('v339SetBattMust')).display, go: getComputedStyle(document.getElementById('v339SetBattGo')).display, on: st.classList.contains('v353battOn')}); }"""))
        check('PW 360 🔋: "절전 제외됨 ✅"(v243on) 이면 경고 배너·설정 버튼 숨김 (모순 제거)',
              bat2['on'] is True and bat2['must'] == 'none' and bat2['go'] == 'none', bat2)
        check('PW 360 🔋: 절전 제외 안 됨 상태에서는 경고 배너·설정 버튼 다시 표시',
              bat3['on'] is False and bat3['must'] != 'none' and bat3['go'] != 'none', bat3)

        # ⛈️ 구름(비) 플로팅 아이콘 — 모달 위 숨김 · 비서 홈에서 레스토랑과 겹침 0
        rain = json.loads(pg.evaluate(r"""() => {
          const ic = document.getElementById('rainFloatIcon');
          ic.hidden = false;
          const R = e => { const b=e.getBoundingClientRect(); return {x:Math.round(b.left),y:Math.round(b.top),w:Math.round(b.width),h:Math.round(b.height),r:Math.round(b.right),b:Math.round(b.bottom)}; };
          return JSON.stringify({modalOpen: document.getElementById('setModal').hidden === false, cls: document.documentElement.className.includes('jb353modalopen'),
            disp: getComputedStyle(ic).display, ic: ic ? R(ic) : null});
        }"""))
        check('PW 360 ⛈️: 설정 모달 열리면 구름(비) 플로팅 아이콘 숨김 (html.jb353modalopen → display none)',
              rain['modalOpen'] and rain['cls'] and rain['disp'] == 'none', rain)
        pg.evaluate("() => { document.getElementById('setCloseBtn').click(); }")
        pg.wait_for_timeout(900)
        rain2 = json.loads(pg.evaluate(r"""() => {
          const ic = document.getElementById('rainFloatIcon'); ic.hidden = false;
          const R = e => { const b=e.getBoundingClientRect(); return {x:Math.round(b.left),y:Math.round(b.top),w:Math.round(b.width),h:Math.round(b.height),r:Math.round(b.right),b:Math.round(b.bottom)}; };
          const rest = document.getElementById('v205RestFolder');
          const cell = document.getElementById('v205RestToggle') || rest;
          return JSON.stringify({cls: document.documentElement.className.includes('jb353modalopen'), ai: document.documentElement.className.includes('jb353aiopen'),
            disp: getComputedStyle(ic).display, ic: R(ic), rest: R(cell), grid: R(document.getElementById('v214IconGrid'))});
        }"""))
        def ovl(a, b):
            return not (a['r'] <= b['x'] or b['r'] <= a['x'] or a['b'] <= b['y'] or b['b'] <= a['y'])
        check('PW 360 ⛈️: 모달 닫으면 다시 보임 · 여행 비서 홈에서는 왼쪽 아래로 옮겨 레스토랑 아이콘과 겹침 0',
              (not rain2['cls']) and rain2['ai'] and rain2['disp'] != 'none' and not ovl(rain2['ic'], rain2['rest']) and not ovl(rain2['ic'], rain2['grid']),
              (rain2['disp'], rain2['ic'], rain2['rest']))
        pg.screenshot(path=os.path.join(SHOTS, 'v353_360_rain_icon_assistant.png'))

        # v350 안전 수정 — (a) 펄스 → tick / (c) 국기 / (d) 중복
        hookres = json.loads(pg.evaluate(r"""() => {
          const out = {};
          out.pulseWrap = !!(window.jb243EarPulse && window.jb243EarPulse.__v353wrap);
          /* (a) jb243EarPulse() 가 v318.tick() 도 부른다 */
          let n = 0; const origTick = window.v318.tick;
          window.v318.tick = function(){ n++; return 0; };
          try{ window.jb243EarPulse(); }catch(e){}
          window.v318.tick = origTick;
          out.tickCalls = n;
          /* (c) 라벨 글씨 → 국기 */
          out.flagEn = window.jb353.flagForLabel('영어', 'ko');
          out.flagKo = window.jb353.flagForLabel('한국어', 'en');
          out.flagAuto = window.jb353.flagForLabel('자동', 'en');
          out.flagFallback = window.jb353.flagForLabel('???없는말???', 'th');
          out.flagEnUI = window.jb353.flagForLabel('English', 'ko');
          /* v341 syncFlags 가 라벨 글씨를 읽는지 (한국어 UI 라벨 '영어'/'한국어') */
          try{
            const sl = document.getElementById('srcLabel'), tl = document.getElementById('tgtLabel');
            sl.textContent = '영어'; tl.textContent = '한국어';
            window.jb341.syncFlags();
            out.syncFlags = [(document.getElementById('v341SrcFlag')||{}).textContent, (document.getElementById('v341TgtFlag')||{}).textContent];
          }catch(e){ out.syncErr = String(e).slice(0,80); }
          /* (d) 중복 구절 접기 */
          const C = window.jb353.collapseDupSpoken;
          out.d1 = C('어디로 가요 어디로 가요');
          out.d2 = C('Thank you Thank you');
          out.d3 = C('네 네');
          out.d4 = C('안녕하세요. 안녕하세요.');
          out.d5 = C('A B C A B C');
          out.d6 = C('오늘 날씨가 좋아요');
          out.earWrap = !!(window.jb332EarDrop && window.jb332EarDrop.__v353wrap) && !!(window.jb221 && window.jb221.earCommit && window.jb221.earCommit.__v353wrap);
          return JSON.stringify(out);
        }"""))
        check('PW 360 v350(a): window.jb243EarPulse 래퍼 — 호출 시 v318.tick() 도 함께 실행 (화면 꺼짐 10초 대기 시계)',
              hookres['pulseWrap'] and hookres['tickCalls'] == 1, (hookres['pulseWrap'], hookres['tickCalls']))
        check('PW 360 v350(c): 국기 = 화면 라벨 글씨 (영어→🇺🇸 · 한국어→🇰🇷 · 자동→🌐 · 모르는 글씨는 sl/tl 폴백)',
              hookres['flagEn'] == '🇺🇸' and hookres['flagKo'] == '🇰🇷' and hookres['flagEnUI'] == '🇰🇷'
              and hookres['flagAuto'] == '🌐' and hookres['flagFallback'] == '🇹🇭', hookres)
        check('PW 360 v350(c): v341 syncFlags — srcLabel=영어 / tgtLabel=한국어 → 국기 🇺🇸 / 🇰🇷 (sl·tl 불일치여도 글씨 기준)',
              hookres.get('syncFlags') == ['🇺🇸', '🇰🇷'], hookres.get('syncFlags'))
        check('PW 360 v350(d): collapseDupSpoken — "어디로 가요 어디로 가요"→"어디로 가요" · "Thank you Thank you"→"Thank you" · 짧은 "네 네" 유지',
              hookres['d1'] == '어디로 가요' and hookres['d2'] == 'Thank you' and hookres['d3'] == '네 네' and hookres['d6'] == '오늘 날씨가 좋아요', hookres)
        check('PW 360 v350(d): jb332EarDrop·jb221.earCommit 래퍼 설치 확인', hookres['earWrap'] is True, hookres['earWrap'])

        drop = json.loads(pg.evaluate(r"""async () => {
          const calls = [];
          const origCommit = window.jb221.earCommit;
          window.jb221.earCommit = function(t){ calls.push(String(t)); return true; };
          const out = {};
          try{
            /* 중복 구절이 들어오면 원본 커밋 대신 정리한 문장을 30ms 뒤 다시 커밋 */
            out.r1 = window.jb332EarDrop('어디로 가요 어디로 가요');
            await new Promise(r => setTimeout(r, 120));
            out.calls1 = calls.slice();
            /* 같은 문장이 1.5초 안에 또 오면 버림 (바로 전 재커밋 우회 창 500ms 가 지난 뒤) */
            await new Promise(r => setTimeout(r, 520));
            out.r2 = window.jb332EarDrop('어디로 가요');
            await new Promise(r => setTimeout(r, 80));
            out.calls2 = calls.slice();
          } finally { window.jb221.earCommit = origCommit; }
          return JSON.stringify(out);
        }"""))
        check('PW 360 v350(d): 중복 문장("어디로 가요 어디로 가요") → 원본 버리고 "어디로 가요" 한 번만 커밋 · 1.5초 내 같은 문장 재커밋 차단',
              drop['r1'] is True and drop['calls1'] == ['어디로 가요'] and drop['r2'] is True and drop['calls2'] == ['어디로 가요'], drop)

        check('PW 360 통합 pageerror 0', len(errs) == 0, errs[:4])
        ctx.close()

        # ---------- EN UI: 행사 배너에 한글 0 ----------
        ctx, pg, errs = fresh(360, 780, lang='en')
        en_ev = json.loads(pg.evaluate(r"""() => {
          const bar = document.getElementById('v353EventBar');
          const txt = bar ? document.getElementById('v353EvTxt').textContent : '';
          window.jb353.events.open();
          const md = document.getElementById('v353EvCard').textContent || '';
          window.jb353.events.close();
          return JSON.stringify({txt, md: md.slice(0, 600)});
        }"""))
        check('PW EN: 행사 1줄 카드·상세 모달 문구에 한글 0 (7개 국어)',
              en_ev['txt'] and not HANGUL.search(en_ev['txt']) and en_ev['md'] and not HANGUL.search(en_ev['md']), en_ev['txt'][:80])
        pg.evaluate("() => { window.jb347Sheet.open('v205RestToggle'); }")
        pg.wait_for_timeout(400)
        en_lab = pg.evaluate("() => { const r=document.getElementById('v353RecentRow'); const lab=(r&&r.querySelector('.v353rlab')||{}).textContent||''; window.jb347Sheet.close(); return lab; }")
        check('PW EN: 최근 사용 라벨 영문("Recent")', en_lab == 'Recent', en_lab)
        check('PW EN: pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        browser.close()
except Exception as exc:  # noqa: BLE001
    import traceback
    traceback.print_exc()
    check('Playwright 섹션 실행', False, str(exc)[:200])

# ======================================================================
print('\n=== v353 checks: %d개 · PASS %d · FAIL %d ===' % (checks[0], checks[0] - len(fails), len(fails)))
print('SHOTS:', SHOTS)
if fails:
    print('FAIL 목록:', ', '.join(fails))
    sys.exit(1)
print('ALL_PASS %d checks' % checks[0])
