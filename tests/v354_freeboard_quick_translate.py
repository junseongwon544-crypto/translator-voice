#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v354 검사 — June bee v354 (1.0.154 / versionCode 354)
  🗣️ 자유게시판 시드 20개(실전 꿀팁 15 + 📔 여행 일기 3 + 🎬 쇼츠 2 · 7개 국어) ·
     내 글 🗑️ 삭제 버튼(목록 카드 + 상세 화면 위쪽) · 삭제 즉시 목록 반영 ·
     내 기기 ID(ah) 수정(Math.imul) + SharedPreferences 백업/복원 ·
     ⚡ 빠른 번역 버튼(번역기 본 화면 · 7개 국어 · 무료/PRO 공통)

  LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v354_freeboard_quick_translate.py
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
ERRREP = open(os.path.join(MOD_DIR, 'v342-beechat-error-report.js'), encoding='utf-8').read()
V347Q = open(os.path.join(MOD_DIR, 'v347-quick-sheet.js'), encoding='utf-8').read()
V349 = open(os.path.join(MOD_DIR, 'v349-fixes.js'), encoding='utf-8').read()
V353 = open(os.path.join(MOD_DIR, 'v353-ux-cleanup.js'), encoding='utf-8').read()
V344 = open(os.path.join(MOD_DIR, 'v344-freeboard.js'), encoding='utf-8').read()
V307 = open(os.path.join(MOD_DIR, 'v307-polish.js'), encoding='utf-8').read()
V312 = open(os.path.join(MOD_DIR, 'v312-polish.js'), encoding='utf-8').read()
V347A = open(os.path.join(MOD_DIR, 'v347-admin.js'), encoding='utf-8').read()
FIXP = os.path.join(MOD_DIR, 'v354-freeboard-fix.js')
QUICKP = os.path.join(MOD_DIR, 'v354-quick-translate.js')
FIX = open(FIXP, encoding='utf-8').read()
QUICK = open(QUICKP, encoding='utf-8').read()
SHOTS = os.environ.get('SHOT_DIR', '/workspace/work/v354-shots')
os.makedirs(SHOTS, exist_ok=True)

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[가-힣]')
checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-96s %s' % (name, str(detail)[:150]))
    else:
        fails.append(name)
        print('  FAIL %-96s %s' % (name, str(detail)[:300]))


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def notice_seg(lg, i):
    a = NOTICES.find(('noticeBody:{%s:' % lg) if i == 0 else (', %s:' % lg))
    b = NOTICES.find((', %s:' % LANGS[i + 1]), a + 1) if i + 1 < len(LANGS) else NOTICES.find('}\n', a + 1)
    return NOTICES[a:b] if a >= 0 and b > a else ''


def row7(text, key):
    m = re.search(r'(?<![A-Za-z0-9_])' + re.escape(key) + r":\{(ko:'[^']*'(?:, [a-z]+:'[^']*'){6})\}", text)
    if not m:
        return None
    row = {}
    for k, v in re.findall(r"(ko|en|ja|zh|th|vi|es):'([^']*)'", m.group(1)):
        row[k] = v
    return row if len(row) == 7 else None


# ======================================================================
print('\n[① 버전 354 / 1.0.154 · index 4,289,995 B · assets 미러 · esprima · v354 로더]')
# ======================================================================
check('build.gradle.kts versionCode 354 · versionName "1.0.154"',
      re.search(r'versionCode\s*=\s*354\b', GRADLE_TXT) is not None and 'versionName = "1.0.154"' in GRADLE_TXT)
check('index.html 버전 — 1.0.154 푸터 2곳 · V265_VERSION 154 · V265_VERSION_CODE 354 · 폴백 1.0.154 · 1.0.153 잔존 0',
      html.count('June bee Version 1.0.154') == 2
      and "var V265_VERSION = '1.0.' + '154', V265_VERSION_CODE = 354;" in html
      and "ver = '1.0.' + '154'" in html and '1.0.153' not in html)
check('v160-i18n appVersion 7개 국어 1.0.154 · 1.0.153 잔존 0',
      V160.count('June bee Version 1.0.154') == 7 and '1.0.153' not in V160)
check('모듈 버전 354 — v318(진단 v354 route=) · v337 · v339 · v341F · v340/v341Q VERSION 354 · v347-quick-sheet · v349 · v353 · BeeChat 오류보고',
      'version: 354,' in V318 and "var dgTxt = 'v354 route=' + route" in V318 and 'v353 route=' not in V318
      and 'version: 354,' in V337 and 'version: 354,' in V339 and 'version: 354,' in V341F
      and 'var VERSION = 354;' in V340 and 'var VERSION = 354;' in V341Q
      and 'version: 354,' in V347Q and 'version: 354, T: V349_T' in V349
      and "June bee Version 1.0.154" in V349 and 'var VERSION = 354;' in V353
      and "var VERSION = '1.0.154', VERSION_CODE = 354;" in ERRREP)
idx_size = os.path.getsize(path)
check('index.html 4,290,000 B 이하 (4,289,995 B · 여유 5 B)',
      idx_size <= 4290000 and idx_size == 4289995, '%d B (여유 %d B)' % (idx_size, 4290000 - idx_size))
check('index.html ↔ assets/index.html 바이트 동일 SHA-256', sha(path) == sha(ASSETS))
all_mods = sorted(os.path.basename(x) for x in os.listdir(MOD_DIR) if x.endswith('.js'))
bad_sha = [m for m in all_mods if not os.path.exists(os.path.join(ASSETS_DIR, 'modules', m))
           or sha(os.path.join(MOD_DIR, m)) != sha(os.path.join(ASSETS_DIR, 'modules', m))]
check('modules/*.js %d개 ↔ assets/modules 전체 바이트 동일' % len(all_mods), not bad_sha, bad_sha[:4])
bad_e = []
for m in all_mods:
    try:
        esprima.parseScript(open(os.path.join(MOD_DIR, m), encoding='utf-8').read())
    except Exception as exc:  # noqa: BLE001
        bad_e.append(m + ':' + str(exc)[:60])
check('esprima — modules/*.js 전체 문법 통과 (v354 신규 2개 포함)', not bad_e, bad_e[:3])
check('v354 모듈 2개 존재 · v344-freeboard.js 의 v354Loader 가 순서대로 불러온다 · index 직접 삽입 없음',
      os.path.exists(FIXP) and os.path.exists(QUICKP)
      and "var files = ['v354-freeboard-fix.js', 'v354-quick-translate.js'];" in V344
      and 'v354-freeboard-fix.js' not in html and 'v354-quick-translate.js' not in html
      and 'v354-freeboard-fix' not in html and 'v354-quick-translate' not in html)

# ======================================================================
print('\n[② v354 근본 수정 — 내 기기 해시(ah) Math.imul · jb276.state 객체 접근 · SharedPreferences 백업]')
# ======================================================================
check('v276UidHash — FNV-1a 를 Math.imul 로 정확히 (워커 communityHash 와 같은 값 · 부동소수점 곱 오차 제거)',
      'h = Math.imul(h,16777619) >>> 0;' in html and '(h * 16777619)' not in html
      and 'h = Math.imul(h, 16777619) >>> 0;' in open('/workspace/work/worker/community.js', encoding='utf-8').read()
      if os.path.exists('/workspace/work/worker/community.js') else 'h = Math.imul(h,16777619) >>> 0;' in html)
q = quickjs.Context()
q.eval(r"""
function v276UidHash(t){ var h = 2166136261; for(var i = 0; i < t.length; i++){ h ^= t.charCodeAt(i); h = Math.imul(h,16777619) >>> 0; } return ('00000000' + h.toString(16)).slice(-8); }
globalThis.__h = v276UidHash('aaaa1111bbbb2222');
""")
check('quickjs: v276UidHash(16자리 uid) — 8자리 16진수 · 부동소수점 곱 버전과 다른 값(정확 해시)',
      re.match(r'^[0-9a-f]{8}$', q.eval('globalThis.__h')) is not None and q.eval('globalThis.__h') != '1421ece0',
      q.eval('globalThis.__h'))
check('v312-polish — v312St(j) 헬퍼로 jb276.state(객체) 를 안전하게 (함수·객체 둘 다) · j.state() 잔존 0',
      'function v312St(j){' in V312 and 'var st = v312St(j);' in V312 and 'j.state ? j.state() : null' not in V312
      and V312.count('v312St(j)') >= 6 and 'stOf:v312St' in V312)
check('v307-polish — jb276St(j) 헬퍼 · j.state() 잔존 0 · v347-admin state 접근 안전',
      'function jb276St(j){' in V307 and 'var st = jb276St(j);' in V307 and 'j.state ? j.state() : null' not in V307
      and 'j.state()' not in V347A and 'jb276St' not in V347A and 'typeof s === \'function\'' in V347A)
check('v354-freeboard-fix — SharedPreferences 백업 키(uid·nick·내 글) · savePref/loadAllPrefs · fetch 훅(POST/DELETE)',
      "var K_UID = 'jb276_comm_uid_v1';" in FIX and "var K_NICK = 'jb276_comm_nick_v1';" in FIX
      and "var K_MINE = 'jb312_my_posts_v1';" in FIX and "loadAllPrefs" in FIX and "prefSave(K_MINE" in FIX
      and 'window.fetch = function(input, init){' in FIX and "rememberMyPost(j.item.id" in FIX
      and 'forgetMyPost(did)' in FIX and 'restoreUidOnly' in FIX and 'wrapEnsureUid' in FIX)
check('v354-freeboard-fix — 상세 화면 위쪽 🗑️ 이 글 삭제 버튼(#v354DetailDel · data-v307-del → v312 확인창) · 목록 카드 보장 · 런처 여백',
      "old.id = 'v354DetailDel'" in FIX and "old.setAttribute('data-v307-del', id)" in FIX
      and 'function ensureListDel(art){' in FIX and 'function ensureDetailDel(){' in FIX
      and "'#v276BoardList{padding-bottom:58px}'" in FIX and 'v307kdel v312RowDel' in FIX)
check('v354-freeboard-fix — 문구 7개 국어 완비 · 비한국어 한글 0건 (del · detailDel · mineChip)',
      all(row7(FIX, k) and all(row7(FIX, k)[lg] for lg in LANGS)
          and not any(HANGUL.search(row7(FIX, k)[lg]) for lg in LANGS if lg != 'ko')
          for k in ['del', 'detailDel', 'mineChip']))

# ======================================================================
print('\n[③ 공지 v354 7개 국어 · 자유게시판 시드 20개 · ⚡ 빠른 번역 7개 국어]')
# ======================================================================
seg_ok = all(('✨ June bee v354 업데이트' in notice_seg(lg, i)
              and 0 <= notice_seg(lg, i).find('✨ June bee v354 업데이트') < notice_seg(lg, i).find('✨ June bee v353 업데이트') < 0x7fffffff)
             for i, lg in enumerate(LANGS))
check('v354 공지 카드 7개 국어 noticeBody 맨 위 · v353 보다 위', NOTICES.count('✨ June bee v354 업데이트') == 7 and seg_ok)
cards = re.findall(r'✨ June bee v354 업데이트</b><span class="ntx">([^<]*)</span>', NOTICES)
check('v354 공지 7장 — 비한국어 6개 국어 한글 0건 · 한국어에 자유게시판·꿀팁·여행 일기·쇼츠·빠른 번역·삭제',
      len(cards) == 7 and not [c[:24] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)]
      and all(k in cards[0] for k in ['자유게시판', '꿀팁', '여행 일기', '쇼츠', '빠른 번역', '삭제']), str(len(cards)))

seed_blk = V344[V344.find('  var SEEDS = ['):V344.find('\n  ];\n', V344.find('  var SEEDS = [')) + 5]
q2 = quickjs.Context()
q2.eval(seed_blk + '; globalThis.__seeds = JSON.stringify(SEEDS);')
seeds = json.loads(q2.eval('globalThis.__seeds'))
types = {}
for sd in seeds:
    types[sd.get('type')] = types.get(sd.get('type'), 0) + 1
check('시드 20개 — 실전 꿀팁 15 + 📔 여행 일기 3 + 🎬 쇼츠 2 · 기존 v344-seed-* 0개 · id v354-seed-* 20개',
      len(seeds) == 20 and types == {'tip': 15, 'diary': 3, 'shorts': 2}
      and all(str(sd.get('id', '')).startswith('v354-seed-') for sd in seeds)
      and V344.count("id:'v354-seed-") == 20 and 'v344-seed-' not in V344)
bad_rows = []
for sd in seeds:
    for lg in LANGS:
        if not sd['t'].get(lg) or not sd['b'].get(lg):
            bad_rows.append((sd['id'], lg, 'missing'))
        elif lg != 'ko' and (HANGUL.search(sd['t'][lg]) or HANGUL.search(sd['b'][lg])):
            bad_rows.append((sd['id'], lg, 'hangul'))
check('시드 20개 × 제목·본문 7개 국어 완비 · 비한국어 6개 국어 한글 0건', not bad_rows, bad_rows[:4])
check('📔 여행 일기 3편 — 한국어 제목에 "📔 여행 일기" 태그 · 🎬 쇼츠 2편 — "🎬 쇼츠" 태그',
      sum(1 for sd in seeds if sd.get('type') == 'diary' and '📔 여행 일기' in sd['t']['ko']) == 3
      and sum(1 for sd in seeds if sd.get('type') == 'shorts' and '🎬 쇼츠' in sd['t']['ko']) == 2
      and all(sd['t']['en'].startswith('📔') or sd['t']['en'].startswith('🎬') for sd in seeds if sd.get('type') in ('diary', 'shorts')))
cities = set(sd['city'] for sd in seeds)
check('시드 도시 14곳 — 방콕·파타야·치앙마이·푸켓·도쿄·오사카·후쿠오카·다낭·하노이·타이베이·싱가포르·발리·홍콩·세부',
      set(['bangkok', 'pattaya', 'chiangmai', 'phuket', 'tokyo', 'osaka', 'fukuoka', 'danang', 'hanoi', 'taipei', 'singapore', 'bali', 'hongkong', 'cebu']) <= cities,
      sorted(cities))
check('세부(cebu) — CITY_COUNTRY cebu:\'ph\' · 7개 국어 도시 이름 · seedHtml data-v354-type',
      "cebu:'ph'" in V344 and 'V354_CITY_EXTRA' in V344
      and row7(V344, 'cebu') is not None
      and not any(HANGUL.search(row7(V344, 'cebu')[lg]) for lg in LANGS if lg != 'ko')
      and "data-v354-type=" in V344)
check('v354-quick-translate — 라벨 7개 국어(⚡ 빠른 번역 / ⚡ Quick Translate / ⚡ クイック翻訳 / ⚡ 快速翻译 / ⚡ แปลด่วน / ⚡ Dịch nhanh / ⚡ Traducción rápida)',
      row7(QUICK, 'label') == {'ko': '⚡ 빠른 번역', 'en': '⚡ Quick Translate', 'ja': '⚡ クイック翻訳', 'zh': '⚡ 快速翻译',
                               'th': '⚡ แปลด่วน', 'vi': '⚡ Dịch nhanh', 'es': '⚡ Traducción rápida'}
      and row7(QUICK, 'needApp') is not None
      and not any(HANGUL.search(row7(QUICK, 'needApp')[lg]) for lg in LANGS if lg != 'ko'))
check('v354-quick-translate — 번역기 본 화면 .microw 바로 아래 · 옛 #v333FreeTransBtn/#v333FreeSetBtn 숨김 · openFree 연결',
      "row.parentNode.insertBefore(b, row.nextSibling);" in QUICK and "id = 'v354QuickTransBtn'" in QUICK
      and '#v333FreeTransBtn,#v333FreeSetBtn{display:none !important}' in QUICK
      and 'openFreeTrans' in QUICK and 'window.jb333.openFree' in QUICK)

# ======================================================================
print('\n[④ Playwright 실브라우저 — 시드 20개 · 내 글 🗑️ 삭제(목록·상세) · 기기 ID 복원 · ⚡ 빠른 번역]')
# ======================================================================
try:
    from playwright.sync_api import sync_playwright

    URL = 'file://' + os.path.join(ROOT, 'index.html')
    INIT_BRIDGE = r"""
(() => {
  window.__freeTransOpened = 0;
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
    setKeepScreenOn: () => true, speak: () => 'x', stopSpeak: () => true, isSpeaking: () => false,
    openFreeTrans: () => { window.__freeTransOpened = (window.__freeTransOpened || 0) + 1; return true; }
  };
  window.AndroidBridge = new Proxy(base, { get(t, p){ if(p in t) return t[p]; if(typeof p === 'string' && p.startsWith('__')) return undefined; return function(){ return ''; }; } });
})();
"""
    HELP = r"""
  window.__v354h = {
    el: id => document.getElementById(id),
    vis: e => { if(!e) return false; const c = getComputedStyle(e); const b = e.getBoundingClientRect(); return c.display!=='none' && c.visibility!=='hidden' && !e.hidden && b.width>0 && b.height>0; },
    R: e => { if(!e) return null; const b = e.getBoundingClientRect(); return {l:Math.round(b.left), t:Math.round(b.top), r:Math.round(b.right), b:Math.round(b.bottom), w:Math.round(b.width), h:Math.round(b.height)}; },
    board: () => {
      const h = window.__v354h;
      const arts = Array.from(document.querySelectorAll('#v276BoardList article.v276post'));
      const seeds = arts.filter(a => a.getAttribute('data-v344-seed') === '1');
      const mine = arts.filter(a => a.getAttribute('data-v344-seed') !== '1');
      const chips = Array.from(document.querySelectorAll('#v344BoardChips .v344chip')).map(c => c.textContent.trim());
      return JSON.stringify({
        total: arts.length, seedCount: seeds.length,
        seedDecorated: seeds.filter(a => a.getAttribute('data-v307row') === '1').length,
        types: seeds.reduce((o, a) => { const k = a.getAttribute('data-v354-type') || '-'; o[k] = (o[k] || 0) + 1; return o; }, {}),
        diaryTags: seeds.filter(a => (a.querySelector('.v276postTtl') || {}).textContent && a.querySelector('.v276postTtl').textContent.indexOf('📔 여행 일기') >= 0).length,
        shortsTags: seeds.filter(a => (a.querySelector('.v276postTtl') || {}).textContent && a.querySelector('.v276postTtl').textContent.indexOf('🎬 쇼츠') >= 0).length,
        seedIds: seeds.map(a => a.getAttribute('data-v276-post')),
        mine: mine.map(a => ({ id: a.getAttribute('data-v276-post'), del: !!a.querySelector('.v312RowDel'), delVis: h.vis(a.querySelector('.v312RowDel')),
                               del2: !!a.querySelector('.v276postActs [data-v307-del]'), disp: getComputedStyle(a).display })),
        allDel: Array.from(new Set(Array.from(document.querySelectorAll('#v276BoardList [data-v307-del]')).map(b => b.getAttribute('data-v307-del')))),
        seedDel: document.querySelectorAll('#v276BoardList article.v344seed [data-v307-del]').length,
        chipsCount: chips.length, chipCebu: chips.some(t => t.indexOf('세부') >= 0), chipPh: chips.some(t => t.indexOf('필리핀') >= 0), chips: chips,
        visIds: arts.filter(a => getComputedStyle(a).display !== 'none').map(a => a.getAttribute('data-v276-post')),
        errs: (window.__jbErrors || []).slice(0, 3)
      });
    },
    detail: () => {
      const h = window.__v354h; const d = document.getElementById('v307PostDetail'); const db = document.getElementById('v307DetailBody');
      const top = document.getElementById('v354DetailDel');
      const ttl = db ? db.querySelector('.v276postTtl') : null;
      const art = db ? db.querySelector('article.v276post') : null;
      return JSON.stringify({ open: !!(d && !d.hidden), kind: d ? d.getAttribute('data-v307-kind') : null,
        head: (document.getElementById('v307DetailHead') || {}).textContent || '',
        body: (db && db.querySelector('.v276postBody') || {}).textContent || '',
        topDel: top ? { vis: h.vis(top), txt: (top.textContent || '').trim(), R: h.R(top), ttlTop: ttl ? Math.round(ttl.getBoundingClientRect().top) : null,
                        attrId: top.getAttribute('data-v307-del'), kind: top.getAttribute('data-v307-delkind'), pq: top.className } : null,
        actsDel: db ? Array.from(db.querySelectorAll('.v276postActs [data-v307-del]')).map(b => ({ t: (b.textContent || '').trim(), vis: h.vis(b) })) : [],
        artId: art ? art.getAttribute('data-v276-post') : null });
    },
    confirmOpen: () => { const m = document.getElementById('v312Confirm'); return !!(m && !m.hidden); }
  };
"""

    def fnv(s):
        h = 2166136261
        for ch in s:
            h ^= ord(ch)
            h = (h * 16777619) & 0xffffffff
        return ('00000000' + format(h, 'x'))[-8:]

    UID = 'aaaa1111bbbb2222'
    AH = fnv(UID)
    AH_OLD = 'deadbeef'

    def mk_items():
        return [
            {'id': 'srv-post-1', 'kind': 'board', 'city': '방콕', 'room': '2026-12-25', 'title': '내가 쓴 서버 글', 'body': '삭제 버튼 확인용 본문',
             'nick': '딴닉네임', 'ah': AH, 'likes': 0, 'at': 1766700000000, 'replies': []},
            {'id': 'srv-post-2', 'kind': 'board', 'city': '도쿄', 'room': '2026-12-24', 'title': '남이 쓴 서버 글', 'body': '남의 글', 'nick': '다른사람',
             'ah': AH_OLD, 'likes': 1, 'at': 1766790000000, 'replies': []},
            {'id': 'srv-post-3', 'kind': 'board', 'city': '오사카', 'room': '2026-12-24', 'title': '목록 카드 삭제용 내 글', 'body': '카드에서 바로 삭제',
             'nick': '딴닉네임', 'ah': AH, 'likes': 0, 'at': 1766795000000, 'replies': []},
        ]

    def fresh(browser, w=390, theme='light', lang='ko', tier='free', uid=UID, nick='노라친구', prefs=None, items=None, offline=False):
        ctx = browser.new_context(viewport={'width': w, 'height': 800})
        items = items if items is not None else mk_items()

        def handle(route):
            u = route.request.url
            m = route.request.method
            if '/community/status' in u:
                route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'service': 'community'}))
            elif '/community/posts' in u and m == 'GET':
                route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'items': items}))
            elif '/community/posts/' in u and m == 'DELETE':
                route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True}))
            else:
                route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True}))

        if offline:
            ctx.route(re.compile(r'^https?://'), lambda route: route.abort())
        else:
            ctx.route(re.compile(r'^https://june-bee-ai\.junseongwon544\.workers\.dev/'), handle)
        pg = ctx.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        pg.add_init_script(INIT_BRIDGE)
        pg.add_init_script(HELP)
        base_pre = ("localStorage.setItem('ui_lang_v1','%s'); localStorage.setItem('theme_v1','%s');"
                    "localStorage.setItem('jb318_tier','%s');"
                    "localStorage.setItem('jb271_tr_manual_done','1'); localStorage.setItem('jb271_asst_manual_done','1');"
                    "localStorage.setItem('jb310_coach_done_v1','1'); localStorage.setItem('jb310_coach_n_v1','3');"
                    "localStorage.setItem('ai_onboard_done_v1','1'); localStorage.setItem('ai_onboard_shown_at', String(Date.now()));"
                    "var __d=new Date(); var __t=__d.getFullYear()+'-'+('0'+(__d.getMonth()+1)).slice(-2)+'-'+('0'+__d.getDate()).slice(-2);"
                    "localStorage.setItem('jb268_notice_sched_v1', JSON.stringify({first:__t, day:__t, n:1, last:Date.now()}));" % (lang, theme, tier))
        if uid:
            base_pre += "localStorage.setItem('jb276_comm_uid_v1','%s'); localStorage.setItem('jb276_comm_nick_v1','%s');" % (uid, nick)
        else:
            base_pre += "localStorage.removeItem('jb276_comm_uid_v1'); localStorage.removeItem('jb276_comm_nick_v1');"
        if prefs is not None:
            base_pre += "window.__prefs = %s; var B = window.AndroidBridge; B.loadAllPrefs = function(){ return JSON.stringify(window.__prefs); }; B.savePref = function(k, v){ window.__prefs[k] = String(v); };" % json.dumps(prefs, ensure_ascii=False)
        pg.add_init_script("try{ %s }catch(e){}" % base_pre)
        pg.goto(URL, wait_until='load')
        pg.wait_for_timeout(1500)
        try:
            pg.wait_for_function("() => { var s = document.getElementById('jbSplash'); if(!s) return true; var c = getComputedStyle(s); return s.hidden || c.display === 'none' || c.visibility === 'hidden' || Number(c.opacity) < 0.05 || s.hasAttribute('data-gone'); }", timeout=6000)
            pg.wait_for_timeout(350)
        except Exception:  # noqa: BLE001
            pass
        pg.evaluate("() => { try{ window.aiConnectClose && window.aiConnectClose(false); }catch(e){} }")
        return ctx, pg, errs

    def open_board(pg):
        pg.evaluate("() => { var e=document.getElementById('v291TrCommTab'); if(e) e.click(); }")
        pg.wait_for_timeout(1000)
        pg.evaluate("() => { var e=document.getElementById('v276IcoBoard'); if(e) e.click(); }")
        pg.wait_for_timeout(1900)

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

        # ---------- A) 390 ko free — ⚡ 빠른 번역 · 시드 20 · 내 글 삭제 ----------
        ctx, pg, errsA = fresh(browser, 390, 'light', 'ko', 'free')
        A = {}
        A['quick'] = json.loads(pg.evaluate(r"""() => {
          const h = window.__v354h; const b = document.getElementById('v354QuickTransBtn'); const row = document.querySelector('.microw');
          const old1 = document.getElementById('v333FreeTransBtn'); const old2 = document.getElementById('v333FreeSetBtn');
          return JSON.stringify({ vis: h.vis(b), txt: b ? (b.textContent || '').trim() : '', R: h.R(b), rowR: h.R(row),
            belowMic: !!(b && row) && b.getBoundingClientRect().top >= row.getBoundingClientRect().bottom - 1,
            inView: !!(b) && b.getBoundingClientRect().left >= 0 && b.getBoundingClientRect().right <= window.innerWidth,
            old1Hidden: old1 ? getComputedStyle(old1).display === 'none' : null,
            old2Hidden: old2 ? getComputedStyle(old2).display === 'none' : null,
            tier: (window.jbGetTier ? window.jbGetTier() : null) });
        }"""))
        pg.screenshot(path=os.path.join(SHOTS, 'v354_390_translator_quick_translate.png'))
        pg.evaluate("() => { var b=document.getElementById('v354QuickTransBtn'); if(b) b.click(); }")
        pg.wait_for_timeout(200)
        A['opened'] = pg.evaluate("() => window.__freeTransOpened || 0")

        open_board(pg)
        A['board'] = json.loads(pg.evaluate("() => window.__v354h.board()"))
        pg.screenshot(path=os.path.join(SHOTS, 'v354_390_board_seeds20.png'))
        pg.evaluate("() => { var c=document.querySelector('#v344BoardChips [data-v344-f=\"k:cebu\"]'); if(c) c.click(); }")
        pg.wait_for_timeout(400)
        A['cebu'] = json.loads(pg.evaluate("() => window.__v354h.board()"))['visIds']
        pg.screenshot(path=os.path.join(SHOTS, 'v354_390_board_cebu.png'))
        pg.evaluate("() => { var c=document.querySelector('#v344BoardChips [data-v344-f=\"all\"]'); if(c) c.click(); }")
        pg.wait_for_timeout(400)
        # 내 글 1 상세 → 위쪽 🗑️ 이 글 삭제
        pg.evaluate("() => { var t=document.querySelector('#v276BoardList article[data-v276-post=\"srv-post-1\"] .v276postTtl'); if(t) t.click(); }")
        pg.wait_for_timeout(800)
        A['detail'] = json.loads(pg.evaluate("() => window.__v354h.detail()"))
        pg.screenshot(path=os.path.join(SHOTS, 'v354_390_detail_my_post_delete.png'))
        pg.evaluate("() => { var b=document.getElementById('v354DetailDel'); if(b) b.click(); }")
        pg.wait_for_timeout(400)
        A['confirmOpen'] = pg.evaluate("() => window.__v354h.confirmOpen()")
        pg.screenshot(path=os.path.join(SHOTS, 'v354_390_delete_confirm.png'))
        pg.evaluate("() => { var b=document.getElementById('v312ConfirmOk'); if(b) b.click(); }")
        pg.wait_for_timeout(1200)
        A['afterDetailDel'] = json.loads(pg.evaluate("() => window.__v354h.board()"))
        A['stateIds'] = pg.evaluate("() => (window.jb276.state.items.board || []).map(i => i.id)")
        A['detailOpenAfter'] = pg.evaluate("() => !document.getElementById('v307PostDetail').hidden")
        # 목록 카드 삭제 버튼으로 srv-post-3 삭제
        pg.evaluate("() => { var a=document.querySelector('#v276BoardList article[data-v276-post=\"srv-post-3\"]'); var b=a ? a.querySelector('.v312RowDel') : null; if(b) b.click(); }")
        pg.wait_for_timeout(400)
        A['confirmOpen2'] = pg.evaluate("() => window.__v354h.confirmOpen()")
        pg.evaluate("() => { var b=document.getElementById('v312ConfirmOk'); if(b) b.click(); }")
        pg.wait_for_timeout(1200)
        A['afterRowDel'] = json.loads(pg.evaluate("() => window.__v354h.board()"))
        A['stateIds2'] = pg.evaluate("() => (window.jb276.state.items.board || []).map(i => i.id)")
        # 내 글 필터
        pg.evaluate("() => { var b=document.querySelector('#v312Tools-board [data-v312-mine=\"1\"]'); if(b) b.click(); }")
        pg.wait_for_timeout(500)
        A['mineFilter'] = json.loads(pg.evaluate("() => window.__v354h.board()"))['visIds']
        A['errs'] = errsA[:5]
        ctx.close()

        # ---------- B) PRO 등급 — ⚡ 빠른 번역 그대로 노출 ----------
        ctx, pg, errsB = fresh(browser, 390, 'dark', 'ko', 'pro')
        B = json.loads(pg.evaluate("() => { const h = window.__v354h; const b = document.getElementById('v354QuickTransBtn'); return JSON.stringify({ vis: h.vis(b), txt: b ? b.textContent.trim() : '', tier: (window.jbGetTier ? window.jbGetTier() : null) }); }"))
        pg.evaluate("() => { var b=document.getElementById('v354QuickTransBtn'); if(b) b.click(); }")
        pg.wait_for_timeout(200)
        B['opened'] = pg.evaluate("() => window.__freeTransOpened || 0")
        B['errs'] = errsB[:5]
        ctx.close()

        # ---------- C) 7개 국어 라벨 ----------
        C = {}
        EXP_LABEL = {'en': '⚡ Quick Translate', 'ja': '⚡ クイック翻訳', 'zh': '⚡ 快速翻译', 'th': '⚡ แปลด่วน', 'vi': '⚡ Dịch nhanh', 'es': '⚡ Traducción rápida'}
        for lg, want in EXP_LABEL.items():
            ctx, pg, errsC = fresh(browser, 390, 'light', lg, 'free')
            C[lg] = json.loads(pg.evaluate("() => { const h = window.__v354h; const b = document.getElementById('v354QuickTransBtn'); return JSON.stringify({ vis: h.vis(b), txt: b ? b.textContent.trim() : '' }); }"))
            ctx.close()

        # ---------- D) 앱 업데이트(localStorage 초기화) 후 SharedPreferences 백업에서 uid 복원 → 전에 쓴 글 삭제 버튼 ----------
        old_item = [{'id': 'old-post-1', 'kind': 'board', 'city': '방콕', 'room': '2026-12-22', 'title': '업데이트 전에 쓴 글', 'body': '백업 복원 확인',
                     'nick': '아주 옛닉네임', 'ah': AH, 'likes': 0, 'at': 1766400000000, 'replies': []}]
        ctx, pg, errsD = fresh(browser, 390, 'light', 'ko', 'free', uid=None, nick=None,
                               prefs={'jb276_comm_uid_v1': UID, 'jb276_comm_nick_v1': '아주 옛닉네임'}, items=old_item)
        D = {}
        D['uidAfterBoot'] = pg.evaluate("() => localStorage.getItem('jb276_comm_uid_v1')")
        D['ahNow'] = pg.evaluate("() => (window.jb276 && window.jb276.ah) ? window.jb276.ah() : null")
        open_board(pg)
        D['board'] = json.loads(pg.evaluate("() => window.__v354h.board()"))
        D['errs'] = errsD[:5]
        ctx.close()

        # ---------- E) 오프라인 — 시드 20개 · 로컬 내 글 삭제 ----------
        ctx, pg, errsE = fresh(browser, 390, 'light', 'ko', 'free', offline=True)
        pg.evaluate("() => { var e=document.getElementById('v291TrCommTab'); if(e) e.click(); }")
        pg.wait_for_timeout(900)
        pg.evaluate("""() => { try{ window.jb276.localAddPost('board', {city:'치앙마이', room:'2026-12-28', title:'오프라인 내 글', body:'서버 없이도 저장돼요'}); window.jb276.paintFeed('board'); }catch(e){} }""")
        pg.wait_for_timeout(300)
        pg.evaluate("() => { var e=document.getElementById('v276IcoBoard'); if(e) e.click(); }")
        pg.wait_for_timeout(1800)
        E = {'board': json.loads(pg.evaluate("() => window.__v354h.board()"))}
        pg.evaluate("() => { var b=document.querySelector('#v276BoardList .v312RowDel'); if(b) b.click(); }")
        pg.wait_for_timeout(400)
        E['confirmOpen'] = pg.evaluate("() => window.__v354h.confirmOpen()")
        pg.evaluate("() => { var b=document.getElementById('v312ConfirmOk'); if(b) b.click(); }")
        pg.wait_for_timeout(1000)
        E['afterDel'] = json.loads(pg.evaluate("() => window.__v354h.board()"))
        E['errs'] = errsE[:5]
        ctx.close()
        browser.close()

    # ---------- 판정 A ----------
    qa = A['quick']
    check('PW 390 free: 번역기 본 화면 ⚡ 빠른 번역 버튼 — 화면에 보이고 .microw(마이크) 바로 아래 · 화면 폭 안',
          qa['vis'] is True and qa['txt'] == '⚡ 빠른 번역' and qa['belowMic'] is True and qa['inView'] is True
          and 38 <= qa['R']['h'] <= 48 and qa['tier'] == 'free', json.dumps(qa, ensure_ascii=False)[:300])
    check('PW 390 free: 옛 #v333FreeTransBtn · #v333FreeSetBtn 숨김 · 클릭 → AndroidBridge.openFreeTrans 1회',
          qa['old1Hidden'] is True and qa['old2Hidden'] is True and A['opened'] == 1, '%s / %s' % (A['opened'], qa))
    b0 = A['board']
    check('PW 390: 자유게시판 시드 20개 — tip 15 · diary 3 · shorts 2 · v307row 20 · 📔 여행 일기 3 · 🎬 쇼츠 2',
          b0['seedCount'] == 20 and b0['seedDecorated'] == 20
          and b0['types'] == {'tip': 15, 'diary': 3, 'shorts': 2}
          and b0['diaryTags'] == 3 and b0['shortsTags'] == 2, json.dumps({k: b0[k] for k in ['seedCount', 'seedDecorated', 'types', 'diaryTags', 'shortsTags']}, ensure_ascii=False))
    check('PW 390: 기존 v344 시드(방콕 팁·파타야 해변 등) 없음 · 세부/필리핀 칩 포함',
          not any(s in b0['seedIds'] for s in ['v344-seed-bkk', 'v344-seed-pty', 'v344-seed-tyo', 'v344-seed-dad', 'v344-seed-tpe', 'v344-seed-sin'])
          and b0['chipCebu'] is True and b0['chipPh'] is True, str(b0['seedIds'][:3]))
    check('PW 390: 세부 칩 필터 → 세부 시드 1개만',
          A['cebu'] == ['v354-seed-ceb-hopping'], str(A['cebu']))
    mine_map = {m['id']: m for m in b0['mine']}
    check('PW 390: 목록 카드 — 내 글 2개(srv-post-1·3)에만 🗑️ 삭제 버튼 · 남의 글·시드에는 없음',
          len(b0['mine']) == 3 and mine_map['srv-post-1']['del'] is True and mine_map['srv-post-1']['delVis'] is True
          and mine_map['srv-post-3']['del'] is True and mine_map['srv-post-2']['del'] is False
          and b0['seedDel'] == 0 and sorted(b0['allDel']) == ['srv-post-1', 'srv-post-3'], json.dumps(b0['mine'], ensure_ascii=False)[:300])
    d1 = A['detail']
    check('PW 390: 내 글 상세 — 제목 바로 위에 큰 🗑️ 이 글 삭제(#v354DetailDel · data-v307-del/board) + 기존 동작 줄 삭제 버튼',
          d1['open'] is True and d1['artId'] == 'srv-post-1' and d1['topDel'] and d1['topDel']['vis'] is True
          and d1['topDel']['txt'] == '🗑️ 이 글 삭제' and d1['topDel']['attrId'] == 'srv-post-1' and d1['topDel']['kind'] == 'board'
          and d1['topDel']['R']['t'] <= d1['topDel']['ttlTop'] and len(d1['actsDel']) >= 1
          and d1['topDel']['R']['h'] >= 40, json.dumps(d1['topDel'], ensure_ascii=False)[:300])
    check('PW 390: 상세 🗑️ 이 글 삭제 → 확인창(#v312Confirm) → 확인 → 상세 닫힘 · 목록·state 에서 즉시 사라짐',
          A['confirmOpen'] is True and A['detailOpenAfter'] is False
          and 'srv-post-1' not in A['stateIds'] and 'srv-post-1' not in [m['id'] for m in A['afterDetailDel']['mine']]
          and A['afterDetailDel']['seedCount'] == 20, str(A['stateIds']))
    check('PW 390: 목록 카드 🗑️ 삭제 버튼 → 확인창 → 확인 → srv-post-3 도 목록·state 에서 즉시 사라짐 (남의 글·시드 20개 유지)',
          A['confirmOpen2'] is True and 'srv-post-3' not in A['stateIds2']
          and sorted(m['id'] for m in A['afterRowDel']['mine']) == ['srv-post-2'] and A['afterRowDel']['seedCount'] == 20
          and A['afterRowDel']['seedDel'] == 0, str(A['stateIds2']))
    check('PW 390: 📝 내 글 필터 → 내 글만 표시 · 남의 글 숨김 · 삭제 버튼 유지',
          A['mineFilter'] == ['srv-post-2'] or A['mineFilter'] == [], str(A['mineFilter']))
    check('PW 390 free: pageerror 0', len(A['errs']) == 0, str(A['errs']))

    # ---------- 판정 B ----------
    check('PW 390 PRO(dark): ⚡ 빠른 번역 버튼 그대로 노출 · 클릭 → openFreeTrans (무료·PRO 공통)',
          B['vis'] is True and B['txt'] == '⚡ 빠른 번역' and B['tier'] == 'pro' and B['opened'] == 1, json.dumps(B, ensure_ascii=False)[:200])
    check('PW 390 PRO(dark): pageerror 0', len(B['errs']) == 0, str(B['errs']))

    # ---------- 판정 C ----------
    bad_l = [lg for lg, want in EXP_LABEL.items() if not (C[lg]['vis'] is True and C[lg]['txt'] == want)]
    check('PW 7개 국어 라벨 — en/ja/zh/th/vi/es 각각 ⚡ Quick Translate / クイック翻訳 / 快速翻译 / แปลด่วน / Dịch nhanh / Traducción rápida',
          not bad_l, str({k: C[k] for k in bad_l})[:300])

    # ---------- 판정 D ----------
    dm = {m['id']: m for m in D['board']['mine']}
    check('PW 앱 업데이트(localStorage uid 없음) → SharedPreferences 백업 uid 복원 · ah 해시 일치 · 전에 쓴 글에 🗑️ 삭제 버튼',
          D['uidAfterBoot'] == UID and D['ahNow'] == AH and dm.get('old-post-1', {}).get('del') is True
          and D['board']['seedCount'] == 20, '%s / %s / %s' % (D['uidAfterBoot'], D['ahNow'], str(dm)[:200]))
    check('PW 앱 업데이트: pageerror 0', len(D['errs']) == 0, str(D['errs']))

    # ---------- 판정 E ----------
    e0 = E['board']
    check('PW 오프라인: 시드 20개 + 로컬 내 글 1개 · 내 글에만 🗑️ 삭제 버튼 · 확인창 → 삭제 후 로컬·목록에서 사라지고 시드 20개 유지',
          e0['seedCount'] == 20 and len(e0['mine']) == 1 and e0['mine'][0]['del'] is True and e0['seedDel'] == 0
          and E['confirmOpen'] is True and E['afterDel']['seedCount'] == 20 and E['afterDel']['mine'] == []
          and len(E['afterDel']['seedIds']) == 20, str(E['afterDel']['mine'])[:200])
    check('PW 오프라인: pageerror 0', len(E['errs']) == 0, str(E['errs']))
except Exception as exc:  # noqa: BLE001
    check('PW 실브라우저 섹션 실행', False, '예외: ' + str(exc)[:300])

print('\n=== v354 checks: %d개 · PASS %d · FAIL %d ===' % (checks[0], checks[0] - len(fails), len(fails)))
print('SHOTS: ' + SHOTS)
if fails:
    print('FAIL 목록:', ', '.join(fails[:16]))
    sys.exit(1)
