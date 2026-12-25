#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v346 검사 — June bee v347 (1.0.157 / versionCode 357) 카톡급 선명화 + BeeChat 단체방 탭

  python3 tests/v345_crisp_and_groups.py

  ① 버전 352 / 1.0.157 — index 푸터 2곳 · V265_VERSION 347 · gradle · v160-i18n 7개 국어 · v348 공지 7개 국어 맨 위
     · v318 진단 접두어 v355 route= · v318/v337/v339/v341-final-fixes/v340/v341-qr-share version 352
     · index 4,289,770 B 유지(≤ 4,290,000) · modules ↔ assets SHA-256 · esprima · google-services.json 0개
  ② 단체방 탭 정적 — 채팅 옆 단체방(4탭) · 1:1/단체방 분리 · v318 개방 스위치 존중(chatMeetOpen/chatMeetAllowed)
     · 👑 PRO 배지 · PRO 회원만 사용이 가능해요 7개 국어 토스트
  ③ 선명화 정적 — CRISP_CSS(#ch3App 스코프 · 다크 · 그림자/그라데이션 0 · antialiased) · SVG 선 아이콘 22종
     · 이모지 → SVG (탭바·헤더·주요 버튼) · 아바타 256×256 원본 확인 · 폰트 스택
  ④ Playwright 데모(390/360 · 라이트/다크 · ko/en) — 탭 4개 · SVG 아이콘 · 그룹 분리 · 게이트 3등급 + 7개 국어 토스트
     · 실브라우저 계산 스타일(단색·그림자 0·고대비·antialiased·아바타) · 겹침 0 · pageerror 0
  ⑤ Playwright 실 index — BeeChat 열기(v318 개방 스위치) · 360/390 × 라이트/다크 × ko/en 캡처(work/v345-shots/)
     · pageerror 0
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
SHOTS = os.environ.get('SHOT_DIR', '/workspace/work/v345-shots')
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


def func_src(src, name):
    i = src.find('function ' + name + '(')
    if i < 0:
        return ''
    j = src.find('\n  function ', i + 10)
    k = src.find('\n  /* ', i + 10)
    ends = [x for x in (j, k) if x > 0]
    e = min(ends) if ends else len(src)
    return src[i:e]


# ======================================================================
print('\n[① 버전 352 / 1.0.157 · v348 공지 7개 국어 맨 위 · 자산 SHA · esprima · 4.29MB]')
# ======================================================================
check('build.gradle.kts versionCode 357 · versionName "1.0.157"',
      re.search(r'versionCode\s*=\s*357\b', GRADLE_TXT) is not None and 'versionName = "1.0.157"' in GRADLE_TXT)
check('index.html 버전 표기 — 1.0.157 푸터 2곳 · V265_VERSION_CODE 350 · 폴백 1.0.157 · 1.0.144 잔존 0',
      html.count('June bee Version 1.0.157') == 2
      and "var V265_VERSION = '1.0.' + '157', V265_VERSION_CODE = 357;" in html
      and "ver = '1.0.' + '157'" in html
      and '1.0.144' not in html)
check('v160-i18n appVersion 7개 국어 1.0.157 · 1.0.144 잔존 0',
      V160.count('June bee Version 1.0.157') == 7 and '1.0.144' not in V160)
check('v318 version 352 · 진단 접두어 v355 route= · v337/v339/v341-final-fixes version 352 · v340/v341-qr-share VERSION 347',
      'version: 357,' in V318 and "var dgTxt = 'v355 route=' + route" in V318 and 'v344 route=' not in V318
      and 'version: 357,' in V337 and 'version: 357,' in V339 and 'version: 357,' in V341F
      and 'var VERSION = 357;' in V340 and 'var VERSION = 357;' in V341Q)


def notice_seg(lg, i):
    a = NOTICES.find(('noticeBody:{%s:' % lg) if i == 0 else (', %s:' % lg))
    b = NOTICES.find((', %s:' % LANGS[i + 1]), a + 1) if i + 1 < len(LANGS) else NOTICES.find('}\n', a + 1)
    return NOTICES[a:b] if a >= 0 and b > a else ''


seg_ok = all(("<div class=\"ncard\"><b class=\"nttl\">✨ June bee v355 업데이트" in notice_seg(lg, i)
              and 0 <= notice_seg(lg, i).find('✨ June bee v355 업데이트') < notice_seg(lg, i).find('✨ June bee v348 업데이트') < 0x7fffffff
              for i, lg in enumerate(LANGS)))
check('v348 공지 카드 7개 국어 noticeBody 맨 위 · 모든 언어에서 v347 보다 위',
      NOTICES.count('✨ June bee v355 업데이트') == 7 and seg_ok)
cards = re.findall(r'✨ June bee v355 업데이트</b><span class="ntx">([^<]*)</span>', NOTICES)
check('v355 공지 — 7장 추출 · 비한국어 6개 국어 한글 0건 · 한국어에 슬라이딩·쇼츠·세계 여행 지도·사진 GPS',
      len(cards) == 7 and not [c[:24] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)]
      and all(k in cards[0] for k in ['오늘 땡처리', 'SOS', '다크', '라이브', 'BeeChat']), str(len(cards)))
idx_size = os.path.getsize(os.path.join(ROOT, 'index.html'))
check('index.html 4,290,000 B 이하 유지 (4,289,995 B · 여유 5 B · 스크립트 추가 없이 ch3-messenger.js 안에서 구현)',
      idx_size <= 4290000, '%d B (여유 %d B)' % (idx_size, 4290000 - idx_size))
check('index.html ↔ assets/index.html 바이트 동일 SHA-256', sha(os.path.join(ROOT, 'index.html')) == sha(ASSETS))
all_mods = sorted(os.path.basename(x) for x in os.listdir(MOD_DIR) if x.endswith('.js'))
bad_m = []
for m in all_mods:
    a = os.path.join(MOD_DIR, m)
    b = os.path.join(ASSETS_DIR, 'modules', m)
    if not (os.path.exists(b) and sha(a) == sha(b)):
        bad_m.append(m)
check('modules %d개 ↔ assets/modules 바이트 동일 SHA-256' % len(all_mods), not bad_m, str(bad_m))
bad_av = []
for av in sorted(os.listdir(os.path.join(MOD_DIR, 'ch3-avatars'))):
    a = os.path.join(MOD_DIR, 'ch3-avatars', av)
    b = os.path.join(ASSETS_DIR, 'modules', 'ch3-avatars', av)
    if not (os.path.exists(b) and sha(a) == sha(b)):
        bad_av.append(av)
check('modules/ch3-avatars webp 7장 ↔ assets SHA-256', len(bad_av) == 0 and len(os.listdir(os.path.join(MOD_DIR, 'ch3-avatars'))) == 7, str(bad_av))
bad_e = []
for nm in all_mods:
    try:
        esprima.parseScript(open(os.path.join(MOD_DIR, nm), encoding='utf-8').read())
    except Exception as exc:  # noqa: BLE001
        bad_e.append(nm + ':' + str(exc)[:70])
check('esprima — modules 전체 문법 통과 (ch3-messenger.js v346 패치 포함)', not bad_e and 'ch3-messenger.js' in all_mods, str(bad_e))
gs = []
for base in [ROOT, ASSETS_DIR, os.path.join('/workspace/work', 'cf-pages-dist')]:
    for dp, dn, fn in os.walk(base):
        if '.git' in dp:
            continue
        if 'google-services.json' in fn:
            gs.append(os.path.join(dp, 'google-services.json'))
check('google-services.json 저장소·assets·cf-pages-dist 안에 0개', len(gs) == 0, str(gs))

# ======================================================================
print('\n[② 단체방 탭 — 채팅 옆 단체방 · 1:1/단체방 분리 · v318 개방 스위치 존중 · 7개 국어]')
# ======================================================================
TAB = re.sub(r'/\*.*?\*/', '', func_src(CH3, 'tabbarHtml'), flags=re.S)
CHATS = func_src(CH3, 'chatsHtml')
GROUPS = func_src(CH3, 'groupsHtml')
ROW = func_src(CH3, 'roomRowHtml')
MAIN = func_src(CH3, 'mainHtml')
SWTAB = CHARGE = func_src(CH3, 'switchTab')
OPENAPP = func_src(CH3, 'openApp')
BETA = func_src(CH3, 'chatOpenBeta')
ALLOW = func_src(CH3, 'chatMeetAllowed')
check('tabbarHtml — 4탭 순서 친구 · 채팅 · 단체방 · 요청 (단체방이 채팅 바로 옆) · SVG 아이콘',
      TAB.find("tabBtn('friends'") < TAB.find("tabBtn('chats'") < TAB.find("tabBtn('groups'") < TAB.find("tabBtn('requests'")
      and "tabBtn('groups', svgIcon('groups'), t('tabGroups'), 0, false)" in TAB
      and all(('svgIcon(\'%s\')' % ic) in TAB for ic in ['users', 'chat', 'groups', 'inbox']))
check('채팅 탭 — type !== \'group\' 만 (단체방 분리) · 단체방 탭 — type === \'group\' 만',
      "if (state.rooms[n].type !== 'group') items.push(state.rooms[n]);" in CHATS
      and "if (state.rooms[n].type === 'group') items.push(state.rooms[n]);" in GROUPS
      and 'roomRowHtml(items[i])' in CHATS and 'roomRowHtml(items[i])' in GROUPS)
check('mainHtml — groups 탭 추가 · switchTab/openApp — 게이트 실패 시 toast(t(\'groupPremOnly\')) 후 차단',
      "if (state.tab === 'groups') return groupsHtml();" in MAIN
      and "if (tab === 'groups' && !chatMeetAllowed()) { toast(t('groupPremOnly')); return; }" in SWTAB
      and "if (opts.tab === 'groups' && !chatMeetAllowed())" in OPENAPP)
check('v318 개방 스위치 존중 — window.v318.chatMeetOpen()/chatMeetAllowed() 우선 · JB_CHAT_OPEN_BETA 폴백 · PRO·프리미엄 판정',
      'window.v318.chatMeetOpen' in BETA and 'window.JB_CHAT_OPEN_BETA === undefined' in BETA
      and 'window.v318.chatMeetAllowed' in ALLOW and "tr === 'pro' || tr === 'premium'" in ALLOW
      and 'window.jbGetTier' in ALLOW and "localStorage.getItem('jb318_tier')" in ALLOW)
check('v318-stereo-tier.js:142 원본 개방 스위치 유지 — 초기 true(전 등급 오픈 무료) · chatMeetOpen/chatMeetAllowed export',
      "if(typeof window !== 'undefined' && window.JB_CHAT_OPEN_BETA === undefined) window.JB_CHAT_OPEN_BETA = true;" in V318
      and 'function chatMeetOpen(){ try{ return window.JB_CHAT_OPEN_BETA === true; }catch(e){ return false; } }' in V318
      and 'function chatMeetAllowed(){ return chatMeetOpen() ? true : (jbGetTier() !== \'free\'); }' in V318
      and 'chatMeetOpen: chatMeetOpen,' in V318 and 'chatMeetAllowed: chatMeetAllowed,' in V318)
check('groupsHtml — 개방 배지 👑 PRO(v357) / 잠금 배지 👑 PRO #ch3GroupsBadge · 잠금 화면 #ch3GroupsLocked(자물쇠 SVG)',
      "var badge = open ? t('groupBadge') : t('groupPremBadge');" in GROUPS
      and 'id="ch3GroupsBadge"' in GROUPS and "data-open=" in GROUPS
      and "id=\"ch3GroupsLocked\">' + svgIcon('lock')" in GROUPS
      and "esc(t('groupPremOnly'))" in GROUPS)
check('i18n — tabGroups·groupBadge·groupPremOnly 7개 국어 키 완비 · 비한국어 한글 0건',
      all(("    tabGroups: { ko: '단체방', en: 'Groups', ja: 'グループ', zh: '群聊', th: 'กลุ่ม', vi: 'Nhóm', es: 'Grupos' },") == ln
          for ln in CH3.splitlines() if ln.strip().startswith('tabGroups:'))
      and "groupBadge: { ko: '👑 PRO', en: '👑 PRO', ja: '👑 PRO', zh: '👑 PRO', th: '👑 PRO', vi: '👑 PRO', es: '👑 PRO' }" in CH3
      and [ln for ln in CH3.splitlines() if ln.strip().startswith('groupBadge:')]
          and '오픈 무료' not in [ln for ln in CH3.splitlines() if ln.strip().startswith('groupBadge:')][0]
      and "groupPremOnly: { ko: 'PRO 회원만 사용이 가능해요', en: 'Available to PRO members only'" in CH3
      and not [lg for lg in LANGS[1:] if HANGUL.search(re.search(r", %s: '([^']*)'" % lg, CH3.split('groupPremOnly:')[1].split('},')[0]).group(1))],
      '7 keys')
check('roomRowHtml — 단체방 아바타 SVG(groups) · 알림 아이콘 bell/bellOff SVG · 나간 방 새 글/들어가기 유지',
      "svgIcon('groups')" in ROW and "svgIcon('bellOff') : svgIcon('bell')" in ROW
      and "t('newPosts'" in ROW and "t('rejoin')" in ROW and "ch3-leftnote" in ROW)

# ======================================================================
print('\n[③ 선명화 정적 — CRISP_CSS · SVG 선 아이콘 · 이모지 → SVG · 폰트 · 아바타]')
# ======================================================================
check('CRISP_CSS — #ch3App 스코프 · 다크 모드 변수 · [hidden] display:none · ch3Style 뒤 별도 <style id=ch3CrispStyle>',
      'var CRISP_CSS = ' in CH3 and 'html[data-theme=\\"dark\\"] #ch3App{' in CH3
      and '#ch3App[hidden]{display:none !important}' in CH3
      and "el('style', 'ch3CrispStyle')" in CH3 and "el('style', 'ch3Style')" in CH3)
check('CRISP_CSS — 그라데이션 0 · 그림자 none 정리(카드·행·방·버튼·시트) · 이중 테두리(box-shadow 0 1.5px 0 …) 제거',
      'linear-gradient' not in CH3.split('var CRISP_CSS = ')[1].split(';')[0]
      and '#ch3App .ch3-room{background:var(--v-surface);border:1px solid var(--v-line);box-shadow:none;border-radius:16px}' in CH3
      and '#ch3App .ch3-row{background:var(--v-surface);border:1px solid var(--v-line);box-shadow:none;border-radius:16px}' in CH3
      and '#ch3App .ch3-btn.ch3-primary{background:var(--v-accent);border-color:var(--v-accent-ink);color:var(--v-accent-ink);box-shadow:none;font-weight:800}' in CH3
      and '#ch3App .ch3-sheet{background:var(--v-sheet);border:1px solid var(--v-line);border-bottom:0;box-shadow:none}' in CH3)
check('CRISP_CSS — 폰트 선명화: -webkit-font-smoothing:antialiased · text-rendering:optimizeLegibility · Android 폰트 폴백 stack',
      '-webkit-font-smoothing:antialiased' in CH3 and 'text-rendering:optimizeLegibility' in CH3
      and 'font-family:-apple-system,system-ui,BlinkMacSystemFont,\\"Roboto\\",\\"Noto Sans KR\\",\\"Noto Sans CJK KR\\",\\"Apple SD Gothic Neo\\",\\"Malgun Gothic\\",\\"Segoe UI\\",sans-serif' in CH3
      and 'font-synthesis:none' in CH3 and 'letter-spacing:-.15px' in CH3)
icons = re.findall(r"^    ([a-zA-Z]+): '<(?:path|circle|rect|ellipse)", CH3, re.M)
check('SVG 선 아이콘 세트 — 22종(users·chat·groups·inbox·x·tune·bee·pin·back·bell·bellOff·phone·plus·edit·image·file·contact·globe·vibrate·lock·flag·ban) · stroke=currentColor · fill=none · stroke-width=1.8',
      len(icons) == 22 and all(x in icons for x in ['users', 'chat', 'groups', 'inbox', 'x', 'tune', 'bee', 'pin', 'back', 'bell', 'bellOff', 'phone', 'plus', 'edit', 'image', 'file', 'contact', 'globe', 'vibrate', 'lock', 'flag', 'ban'])
      and 'fill="none" stroke="currentColor" stroke-width="1.8"' in CH3 and "viewBox=\"0 0 24 24\"" in CH3, len(icons))
def nocmt(x):
    return re.sub(r'/\*.*?\*/', '', x, flags=re.S)


HDR = nocmt(func_src(CH3, 'headerHtml'))
ROOMH = nocmt(func_src(CH3, 'roomHtml'))
MSG = nocmt(func_src(CH3, 'messageHtml'))
SHEET = nocmt(func_src(CH3, 'sheetHtml'))
emo = re.compile(r'[\U0001F300-\U0001FAFF\u2600-\u27BF\u2190-\u21FF\u2B00-\u2BFF]')
check('헤더 — ✕ 🐝 📲 ⚙️ 이모지 0 (모두 SVG 로 교체) · 상태문구는 stripLead',
      all(x in HDR for x in ["svgIcon('x')", "svgIcon('bee')", "labelIco('pinShortcut', 'pin')", "svgIcon('tune')"])
      and not emo.findall(HDR), emo.findall(HDR)[:5])
check('탭바 — 이모지 아이콘 0 (svgIcon 4개) · 라벨은 span.ch3-tablab',
      not emo.findall(TAB) and TAB.count('svgIcon(') == 4 and '<span class="ch3-tablab">' in TAB, emo.findall(TAB)[:5])
check('대화방 — ← 🔔 🔕 📞 ＋ 이모지 0 (back/bell/bellOff/phone/plus SVG)',
      not emo.findall(ROOMH) and all(x in ROOMH for x in ["svgIcon('back')", "svgIcon('bellOff') : svgIcon('bell')", "svgIcon('phone')", "svgIcon('plus')"]),
      emo.findall(ROOMH)[:5])
check('버튼·시트 — 🚨 🚫 ✏️ ⚙️ ＋ 📷 📎 📇 📞 🌐 이모지 0 (flag/ban/edit/tune/plus/image/file/contact/phone/globe SVG) · 남은 이모지는 내용 표시용 ✓·🌏·🖼 뿐',
      not [m for m in emo.findall(SHEET + MSG) if m not in ['✓', '🌏', '🖼']]
      and all(x in SHEET for x in ["svgIcon('flag')", "svgIcon('ban')", "svgIcon('edit')", "svgIcon('tune')", "svgIcon('plus')", "labelIco('attachPhoto', 'image')", "labelIco('attachFile', 'file')", "labelIco('attachContact', 'contact')", "labelIco('callNormal', 'phone')", "labelIco('callInterp', 'globe')"])
      and "labelIco('cardCall', 'phone')" in MSG,
      [m for m in emo.findall(SHEET + MSG)][:8])
check('아바타 원본 256×256 webp 7장(7~9 KB) · CSS image-rendering:auto · object-fit:cover · 최대 표시 84px(2x 168px ≤ 256px)',
      all((lambda b: b[12:16] == b'VP8 ' and (struct.unpack('<HH', b[26:30])[0] & 0x3fff) == 256 and (struct.unpack('<HH', b[26:30])[1] & 0x3fff) == 256)(
          open(os.path.join(MOD_DIR, 'ch3-avatars', 'avatar-%s.webp' % ch), 'rb').read()) for ch in ['baseball', 'coffee', 'surfing', 'camera', 'camping', 'cycling', 'music'])
      and '#ch3App .ch3-av img{width:100%;height:100%;object-fit:cover;display:block;image-rendering:auto}' in CH3
      and '#ch3App .ch3-av.ch3-av-lg{box-shadow:none;border-width:2px;border-color:var(--v-line2)}' in CH3)

# ======================================================================
print('\n[④ Playwright 데모 하네스 — 탭·아이콘·분리·게이트·실브라우저 계산 스타일]')
# ======================================================================
HELP = r"""
window.__v346 = {
  el: id => document.getElementById(id),
  vis: e => { if(!e) return false; const c = getComputedStyle(e); const b = e.getBoundingClientRect(); return c.display!=='none' && c.visibility!=='hidden' && !e.hidden && b.width>0 && b.height>0; },
  R: e => { if(!e) return null; const b = e.getBoundingClientRect(); return {l:Math.round(b.left), t:Math.round(b.top), r:Math.round(b.right), b:Math.round(b.bottom), w:Math.round(b.width), h:Math.round(b.height)}; },
  rgb: c => { const m = String(c).match(/[\d.]+/g) || [0,0,0,1]; return {r:+m[0], g:+m[1], b:+m[2], a:m.length>3?+m[3]:1}; },
  lum: c => { const x = window.__v346.rgb(c); const f = v => { v/=255; return v<=0.03928 ? v/12.92 : Math.pow((v+0.055)/1.055, 2.4); }; return 0.2126*f(x.r)+0.7152*f(x.g)+0.0722*f(x.b); },
  bgOf: e => { let n = e; while(n && n !== document.documentElement){ const c = getComputedStyle(n).backgroundColor; const x = window.__v346.rgb(c); if(x.a > 0.99) return c; n = n.parentElement; } return 'rgb(255,255,255)'; },
  contrast: (e) => { const cs = getComputedStyle(e); const a = window.__v346.lum(cs.color), b = window.__v346.lum(window.__v346.bgOf(e)); return +(((Math.max(a,b)+0.05)/(Math.min(a,b)+0.05)).toFixed(2)); },
  tabs: () => Array.from(document.querySelectorAll('.ch3-tab')).map(e => ({tab:e.getAttribute('data-tab'), txt:e.innerText.replace(/\s+/g,' ').trim(), svg:e.querySelectorAll('i svg').length, iTxt:(e.querySelector('i')||{}).textContent||'', on:e.classList.contains('on'), R:window.__v346.R(e)})),
  ov: (a,b) => { if(!a||!b) return -1; const x=Math.max(0, Math.min(a.r,b.r)-Math.max(a.l,b.l)); const y=Math.max(0, Math.min(a.b,b.b)-Math.max(a.t,b.t)); return x*y; }
};
"""

INIT = r"""
try{
  window.JB_LANG = localStorage.getItem('__v346_lang') || 'ko';
  window.JB_CHAT_OPEN_BETA = localStorage.getItem('__v346_beta') === '0' ? false : (localStorage.getItem('__v346_beta') === '1' ? true : undefined);
}catch(e){}
"""


def style_probe(pg, sel):
    return json.loads(pg.eval_on_selector(sel, """e => { const c = getComputedStyle(e); const h = window.__v346;
      return JSON.stringify({bg:c.backgroundColor, bgImg:c.backgroundImage, shadow:c.boxShadow, border:c.borderTopWidth + ' ' + c.borderTopStyle + ' ' + c.borderTopColor,
        color:c.color, contrast:h.contrast(e), radius:c.borderRadius, ff:c.fontFamily, fs:c.fontSize, fw:c.fontWeight, ls:c.letterSpacing}); }"""))


def _v345_launch(p):
    """v348: 다른 테스트와 같은 번들 chrome-headless-shell(_cft) + LD_LIBRARY_PATH 로 실행한다."""
    exe = os.environ.get('CHROME_BIN', '')
    if not exe:
        cand = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
        if os.path.exists(cand):
            exe = cand
    env = dict(os.environ)
    if '/workspace/work/_cft/root/usr/lib/x86_64-linux-gnu' not in env.get('LD_LIBRARY_PATH', ''):
        env['LD_LIBRARY_PATH'] = '/workspace/work/_cft/root/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    kw = dict(headless=True)
    if exe:
        kw['executable_path'] = exe
        kw['env'] = env
    return p.chromium.launch(**kw)


try:
    from playwright.sync_api import sync_playwright

    URL = 'file://' + os.path.join(ROOT, 'index.html')
    DEMO = 'file://' + os.path.join(ROOT, 'tests', 'ch3_demo.html')
    with sync_playwright() as p:
        browser = _v345_launch(p)

        def demo(lang='ko', theme='light', w=390, beta=None, tier=None):
            ctx = browser.new_context(viewport={'width': w, 'height': 844})
            pg = ctx.new_page()
            errs = []
            pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:200]))
            pg.add_init_script(HELP)
            pg.add_init_script("try{ localStorage.setItem('__v346_lang','%s'); %s %s }catch(e){}" % (
                lang,
                ("localStorage.setItem('__v346_beta','%s');" % beta) if beta is not None else '',
                ("localStorage.setItem('jb318_tier','%s');" % tier) if tier is not None else ''))
            pg.add_init_script(INIT)
            pg.goto(DEMO + '?view=messenger')
            pg.wait_for_selector('#ch3App:not([hidden]) .ch3-tabs', timeout=8000)
            pg.wait_for_timeout(350)
            if theme == 'dark':
                pg.evaluate("document.documentElement.setAttribute('data-theme','dark')")
                pg.wait_for_timeout(120)
            return ctx, pg, errs

        # ---------- A. 390 라이트 ko — 4탭·아이콘·분리·게이트 ----------
        ctx, pg, errs = demo('ko', 'light', 390)
        tabs = pg.evaluate('window.__v346.tabs()')
        check('PW 데모 390: 탭 4개 [친구·채팅·단체방·요청] · 각 탭 i 안에 SVG 1개 · i 안에 이모지 텍스트 0',
              [t['tab'] for t in tabs] == ['friends', 'chats', 'groups', 'requests']
              and all(t['svg'] == 1 and t['iTxt'] == '' for t in tabs)
              and tabs[0]['txt'].startswith('친구') and tabs[1]['txt'].startswith('채팅') and tabs[2]['txt'] == '단체방' and tabs[3]['txt'].startswith('요청'),
              json.dumps(tabs, ensure_ascii=False)[:320])
        tab_icons = pg.eval_on_selector_all('.ch3-tab i svg', 'els=>els.map(e=>e.getAttribute("data-ch3-ico"))')
        check('PW 데모 390: 탭 SVG 아이콘 = users·chat·groups·inbox (단색 선 · stroke=currentColor)',
              tab_icons == ['users', 'chat', 'groups', 'inbox'], tab_icons)
        hdr = pg.inner_text('.ch3-header')
        check('PW 데모 390: 헤더 이모지 0 · SVG = x·bee·pin·tune · "홈 화면에 추가" 텍스트 유지',
              not any(ch in hdr for ch in ['🐝', '📲', '⚙️', '✕'])
              and pg.eval_on_selector_all('.ch3-header svg', 'els=>els.map(e=>e.getAttribute("data-ch3-ico"))') == ['x', 'bee', 'pin', 'tune'],
              repr(hdr[:60]))
        # 채팅 탭 — 1:1/요청만
        pg.click('.ch3-tab[data-tab="chats"]'); pg.wait_for_timeout(350)
        ct = pg.inner_text('#ch3Main')
        check('PW 데모 390: 채팅 탭 = 1:1·요청만 (Yuki·Nok·Alex) · 단체방(Bangkok Trip·Daegu Foodies) 0',
              all(x in ct for x in ['Yuki', 'Nok', 'Alex']) and 'Bangkok Trip' not in ct and 'Daegu Foodies' not in ct, ct.replace('\n', ' ')[:100])
        # 단체방 탭
        pg.click('.ch3-tab[data-tab="groups"]'); pg.wait_for_timeout(350)
        gt = pg.inner_text('#ch3Main')
        badge = pg.inner_text('#ch3GroupsBadge')
        check('PW 데모 390: 단체방 탭 = 동행·번개방만(Bangkok Trip·Daegu Foodies) · 배지 "👑 PRO" · data-open=1 · 1:1 0',
              all(x in gt for x in ['Bangkok Trip', 'Daegu Foodies', '동행·번개방']) and 'Yuki' not in gt and 'Nok' not in gt
              and badge == '👑 PRO' and pg.get_attribute('#ch3GroupsBadge', 'data-open') == '1', badge)
        check('PW 데모 390: 단체방 카드 — 단체 아바타 SVG(groups) · 벨 SVG(bell/bellOff) · 나간 방 새 글 3 + 들어가기',
              pg.query_selector('.ch3-room[data-rid="rm_bkk"] .ch3-av-group svg[data-ch3-ico="groups"]') is not None
              and pg.query_selector('.ch3-room[data-rid="rm_bkk"] .ch3-bell svg[data-ch3-ico="bell"]') is not None
              and '새 글 3' in gt and '들어가기' in gt)
        pg.screenshot(path=os.path.join(SHOTS, 'v345-demo-390-light-ko-groups.png'))

        # 계산 스타일 — 단색 고대비
        st_room = style_probe(pg, '.ch3-room[data-rid="rm_bkk"]')
        st_title = style_probe(pg, '.ch3-room[data-rid="rm_bkk"] .ch3-roomtop b')
        st_sub = style_probe(pg, '.ch3-room[data-rid="rm_bkk"] .ch3-roomsub')
        st_tabbar = style_probe(pg, '.ch3-tabs')
        st_tabon = style_probe(pg, '.ch3-tab.on')
        st_taboff = style_probe(pg, '.ch3-tab[data-tab="friends"]')
        check('PW 계산 스타일: 카드 단색(bg-image none) · 그림자 none · 테두리 1px solid · 둥근 16px',
              st_room['bgImg'] == 'none' and st_room['shadow'] == 'none' and st_room['border'].startswith('1px solid') and st_room['radius'] == '16px', str(st_room)[:220])
        check('PW 계산 스타일: 탭바 그림자 none · 활성 탭 단색 배경 · 고대비(제목 ≥ 7:1 · 보조 ≥ 4.5:1 · 탭 라벨 ≥ 4.5:1)',
              st_tabbar['shadow'] == 'none' and st_tabon['bgImg'] == 'none' and st_tabon['bg'] == 'rgb(255, 240, 174)'
              and st_title['contrast'] >= 7 and st_sub['contrast'] >= 4.5 and st_tabon['contrast'] >= 4.5 and st_taboff['contrast'] >= 4.5,
              'title %s sub %s on %s off %s' % (st_title['contrast'], st_sub['contrast'], st_tabon['contrast'], st_taboff['contrast']))
        app_css = json.loads(pg.eval_on_selector('#ch3App', """e => { const c = getComputedStyle(e); return JSON.stringify({sm:c.webkitFontSmoothing, ff:c.fontFamily, fs:c.fontSize, ls:c.letterSpacing, style:!!document.getElementById('ch3CrispStyle'), style2:document.getElementById('ch3CrispStyle')?document.getElementById('ch3CrispStyle').textContent.length:0}); }"""))
        check('PW 계산 스타일: -webkit-font-smoothing=antialiased · 폰트 스택(Roboto·Noto Sans KR·system-ui) · crisp style 주입',
              app_css['sm'] == 'antialiased' and 'Roboto' in app_css['ff'] and 'Noto Sans KR' in app_css['ff'] and 'system-ui' in app_css['ff']
              and app_css['style'] is True and app_css['style2'] > 8000, str(app_css)[:220])
        pg.click('.ch3-tab[data-tab="chats"]'); pg.wait_for_timeout(300)
        av = json.loads(pg.eval_on_selector('#ch3Main .ch3-av img', """e => { const c = getComputedStyle(e); const r = e.getBoundingClientRect(); return JSON.stringify({nw:e.naturalWidth, nh:e.naturalHeight, w:Math.round(r.width), h:Math.round(r.height), ir:c.imageRendering, fit:c.objectFit}); }"""))
        check('PW 계산 스타일: 아바타 원본 256×256 · 표시 46px(≤84) · image-rendering=auto · object-fit=cover',
              av['nw'] == 256 and av['nh'] == 256 and av['w'] <= 84 and av['ir'] == 'auto' and av['fit'] == 'cover', str(av))
        # 대화방 아이콘
        pg.click('.ch3-tab[data-tab="groups"]'); pg.wait_for_timeout(300)
        pg.click('.ch3-room[data-rid="rm_bkk"]'); pg.wait_for_timeout(450)
        rm_icons = pg.eval_on_selector_all('.ch3-roomhead svg, .ch3-composer svg', 'els=>els.map(e=>e.getAttribute("data-ch3-ico"))')
        check('PW 데모 390: 대화방 헤더 back·bell·phone SVG · 입력줄 plus SVG',
              'back' in rm_icons and 'bell' in rm_icons and 'phone' in rm_icons and 'plus' in rm_icons, rm_icons)
        pg.screenshot(path=os.path.join(SHOTS, 'v345-demo-390-light-ko-group-room.png'))
        pg.click('[data-act="roomBack"]'); pg.wait_for_timeout(350)

        # ---------- B. 게이트 — 무료 차단 + 토스트 · v348 PRO·프리미엄 허용 ----------
        pg.evaluate("window.JB_CHAT_OPEN_BETA = false; localStorage.setItem('jb318_tier','free');")
        pg.click('.ch3-tab[data-tab="chats"]'); pg.wait_for_timeout(250)
        pg.click('.ch3-tab[data-tab="groups"]'); pg.wait_for_timeout(350)
        toast_txt = pg.inner_text('#ch3Toast')
        check('PW 데모: 개방 스위치 false + 무료(free) — 단체방 진입 차단 · 토스트 "PRO 회원만 사용이 가능해요" · 채팅 탭 유지',
              toast_txt == 'PRO 회원만 사용이 가능해요' and 'on' in (pg.get_attribute('.ch3-tab[data-tab="chats"]', 'class') or '')
              and 'on' not in (pg.get_attribute('.ch3-tab[data-tab="groups"]', 'class') or ''), toast_txt)
        pg.wait_for_timeout(2700)
        pg.evaluate("localStorage.setItem('jb318_tier','pro');")
        pg.click('.ch3-tab[data-tab="groups"]'); pg.wait_for_timeout(350)
        check('PW 데모: 개방 스위치 false + PRO — v348 PRO부터 개방 정책으로 진입 허용 · 배지 "👑 PRO" · data-open=0',
              'Bangkok Trip' in pg.inner_text('#ch3Main') and pg.inner_text('#ch3GroupsBadge') == '👑 PRO'
              and pg.get_attribute('#ch3GroupsBadge', 'data-open') == '0', pg.inner_text('#ch3GroupsBadge'))
        pg.wait_for_timeout(2700)
        pg.evaluate("localStorage.setItem('jb318_tier','premium');")
        pg.click('.ch3-tab[data-tab="groups"]'); pg.wait_for_timeout(350)
        check('PW 데모: 개방 스위치 false + 프리미엄 — 진입 허용 · 목록 표시 · 배지 "👑 PRO" (오픈 무료 아님) · data-open=0',
              'Bangkok Trip' in pg.inner_text('#ch3Main') and pg.inner_text('#ch3GroupsBadge') == '👑 PRO'
              and pg.get_attribute('#ch3GroupsBadge', 'data-open') == '0', pg.inner_text('#ch3GroupsBadge'))
        # 직접 열기(jbOpenMessenger) 차단
        pg.evaluate("localStorage.setItem('jb318_tier','free'); window.jbCloseMessenger(); window.jbOpenMessenger({tab:'chats'});"); pg.wait_for_timeout(400)
        pg.evaluate("window.jbOpenMessenger({tab:'groups'});"); pg.wait_for_timeout(400)
        check('PW 데모: jbOpenMessenger({tab:"groups"}) 도 무료 차단 — 채팅 탭 유지 + 안내 토스트',
              'on' in (pg.get_attribute('.ch3-tab[data-tab="chats"]', 'class') or '') and pg.inner_text('#ch3Toast') == 'PRO 회원만 사용이 가능해요')
        pg.evaluate("window.jbCloseMessenger(); localStorage.setItem('jb318_tier','free'); window.jbOpenMessenger({tab:'groups'});"); pg.wait_for_timeout(400)
        pg.evaluate("void 0")
        pg.wait_for_timeout(2700)
        pg.evaluate("localStorage.removeItem('jb318_tier'); window.JB_CHAT_OPEN_BETA = true;")
        # 잠금 상태 화면(직접 state.tab='groups' 로 열린 경우)
        locked = pg.evaluate("() => { try{ var s = window.JB_CH3_MESSENGER.getState(); window.JB_CHAT_OPEN_BETA=false; s.tab='groups'; window.jbOpenMessenger({}); return 1; }catch(e){ return 0; } }")
        pg.wait_for_timeout(500)
        # openApp 은 opts.tab 없으면 상태 유지 → groupsHtml 잠금 패널
        lock_ok = pg.query_selector('#ch3GroupsLocked svg[data-ch3-ico="lock"]') is not None and 'PRO 회원만 사용이 가능해요' in pg.inner_text('#ch3GroupsLocked')
        check('PW 데모: 잠금 상태에서 단체방 화면 → 자물쇠 SVG + "PRO 회원만 사용이 가능해요" 패널 (목록 비노출)',
              locked == 1 and lock_ok and 'Bangkok Trip' not in pg.inner_text('#ch3Main'))
        pg.screenshot(path=os.path.join(SHOTS, 'v345-demo-390-light-ko-groups-locked.png'))
        check('PW 데모 390 라이트: pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        # ---------- C. 다크 390 + 영문 토스트 ----------
        ctx, pg, errs2 = demo('en', 'light', 390, beta='0', tier='free')
        pg.click('.ch3-tab[data-tab="groups"]'); pg.wait_for_timeout(350)
        en_toast = pg.inner_text('#ch3Toast')
        check('PW 데모 en: 개방 스위치 false + free → 영문 토스트 "Available to PRO members only" · 탭 라벨 Groups',
              en_toast == 'Available to PRO members only' and 'Groups' in pg.inner_text('.ch3-tabs'), en_toast)
        ctx.close()
        ctx, pg, errs3 = demo('en', 'light', 390)
        pg.click('.ch3-tab[data-tab="groups"]'); pg.wait_for_timeout(350)
        check('PW 데모 en: 기본 — 단체방 탭 라벨 Groups · 배지 "👑 PRO" · 목록 표시',
              'Groups' in pg.inner_text('.ch3-tabs') and pg.inner_text('#ch3GroupsBadge') == '👑 PRO' and 'Bangkok Trip' in pg.inner_text('#ch3Main'))
        ctx.close()

        ctx, pg, errs4 = demo('ko', 'dark', 390)
        pg.click('.ch3-tab[data-tab="groups"]'); pg.wait_for_timeout(350)
        d_room = style_probe(pg, '.ch3-room[data-rid="rm_bkk"]')
        d_title = style_probe(pg, '.ch3-room[data-rid="rm_bkk"] .ch3-roomtop b')
        d_sub = style_probe(pg, '.ch3-room[data-rid="rm_bkk"] .ch3-roomsub')
        d_app = json.loads(pg.eval_on_selector('#ch3App', "e => { const c = getComputedStyle(e); return JSON.stringify({bg:c.backgroundColor, color:c.color, lum:window.__v346.lum(c.backgroundColor)}); }"))
        d_taboff = style_probe(pg, '.ch3-tab[data-tab="friends"]')
        check('PW 데모 390 다크: 앱 배경 어두움(lum<0.05) · 카드 단색 #16191F · 그림자 none · 제목 ≥ 7:1 · 보조 ≥ 4.5:1 · 탭 라벨 ≥ 4.5:1',
              d_app['lum'] < 0.05 and d_room['bg'] == 'rgb(22, 25, 31)' and d_room['bgImg'] == 'none' and d_room['shadow'] == 'none'
              and d_title['contrast'] >= 7 and d_sub['contrast'] >= 4.5 and d_taboff['contrast'] >= 4.5,
              'bg %s lum %.3f title %s sub %s off %s' % (d_app['bg'], d_app['lum'], d_title['contrast'], d_sub['contrast'], d_taboff['contrast']))
        pg.screenshot(path=os.path.join(SHOTS, 'v345-demo-390-dark-ko-groups.png'))
        pg.click('.ch3-room[data-rid="rm_bkk"]'); pg.wait_for_timeout(450)
        d_msg = style_probe(pg, '.ch3-msg:not(.mine) .ch3-bubble')
        d_mine = style_probe(pg, '.ch3-msg.mine .ch3-bubble')
        check('PW 데모 390 다크: 말풍선 상대 단색 #212632 · 내 말풍선 #FFD43B · 그림자 none · 대비 ≥ 7:1',
              d_msg['bg'] == 'rgb(33, 38, 50)' and d_msg['bgImg'] == 'none' and d_msg['shadow'] == 'none'
              and d_mine['bg'] == 'rgb(255, 212, 59)' and d_mine['shadow'] == 'none'
              and d_msg['contrast'] >= 7 and d_mine['contrast'] >= 7, '%s %s | %s %s' % (d_msg['bg'], d_msg['contrast'], d_mine['bg'], d_mine['contrast']))
        pg.screenshot(path=os.path.join(SHOTS, 'v345-demo-390-dark-ko-group-room.png'))
        check('PW 데모 390 다크: pageerror 0', len(errs4) == 0, errs4[:3])
        ctx.close()

        # ---------- D. 360px — 4탭 화면 안 · 겹침 0 · 헤더 화면 안 ----------
        ctx, pg, errs5 = demo('ko', 'light', 360)
        tabs360 = pg.evaluate('window.__v346.tabs()')
        ovs = []
        for i in range(len(tabs360)):
            for j in range(i + 1, len(tabs360)):
                ovs.append(pg.evaluate('([a,b]) => window.__v346.ov(a,b)', [tabs360[i]['R'], tabs360[j]['R']]))
        hdr_r = json.loads(pg.eval_on_selector('.ch3-header', "e => { const h = window.__v346; return JSON.stringify({R:h.R(e), kids:Array.from(e.children).map(c=>({R:h.R(c), t:(c.innerText||'').trim().slice(0,12)}))}); }"))
        check('PW 데모 360: 탭 4개 모두 화면 안(0~360) · 서로 겹침 0 · 최소 폭 80px',
              all(t['R']['l'] >= 0 and t['R']['r'] <= 360 and t['R']['w'] >= 80 and t['R']['b'] <= 844 for t in tabs360) and all(v == 0 for v in ovs),
              str([(t['tab'], t['R']['l'], t['R']['r'], t['R']['w']) for t in tabs360])[:260])
        check('PW 데모 360: 헤더 — 닫기·브랜드·홈 화면 추가·설정 모두 화면 안 · 서로 겹침 0',
              all(k['R']['l'] >= 0 and k['R']['r'] <= 360 for k in hdr_r['kids'])
              and all(pg.evaluate('([a,b]) => window.__v346.ov(a,b)', [hdr_r['kids'][i]['R'], hdr_r['kids'][j]['R']]) == 0 for i in range(len(hdr_r['kids'])) for j in range(i + 1, len(hdr_r['kids']))),
              str([(k['t'], k['R']['l'], k['R']['r']) for k in hdr_r['kids']])[:260])
        pg.screenshot(path=os.path.join(SHOTS, 'v345-demo-360-light-ko-friends.png'))
        pg.click('.ch3-tab[data-tab="groups"]'); pg.wait_for_timeout(350)
        pg.screenshot(path=os.path.join(SHOTS, 'v345-demo-360-light-ko-groups.png'))
        check('PW 데모 360: pageerror 0', len(errs5) == 0, errs5[:3])
        ctx.close()
        browser.close()
except Exception as exc:  # noqa: BLE001
    check('PW 데모 섹션 실행', False, '예외: ' + str(exc)[:250])

# ======================================================================
print('\n[⑤ Playwright 실 index — BeeChat(v318 개방 스위치) · 360/390 × 라이트/다크 × ko/en 캡처]')
# ======================================================================
try:
    from playwright.sync_api import sync_playwright

    INIT_BRIDGE = r"""
(() => {
  const base = {
    ping: () => 'ok', ttsAvailable: () => false, speechAvailable: () => true, hasDeepgramKey: () => true,
    translateAvailable: () => false, isOnline: () => true, hasMicPermission: () => true,
    getAudioRoute: () => window.__route || JSON.stringify({route:'SPEAKER',a2dp:false,wired:false,ble:false,sco:false,bt:false}),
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

    def fresh(browser, w, theme='light', lang='ko'):
        ctx = browser.new_context(viewport={'width': w, 'height': 800})
        pg = ctx.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        pg.add_init_script(INIT_BRIDGE)
        pg.add_init_script(HELP)
        pre = ("localStorage.setItem('ui_lang_v1','%s'); localStorage.setItem('jb_lang','%s');"
               "localStorage.setItem('theme_v1','%s');"
               "localStorage.setItem('jb271_tr_manual_done','1'); localStorage.setItem('jb271_asst_manual_done','1');"
               "localStorage.setItem('jb310_coach_done_v1','1'); localStorage.setItem('jb310_coach_n_v1','3');"
               "localStorage.setItem('ai_onboard_done_v1','1'); localStorage.setItem('ai_onboard_shown_at', String(Date.now()));"
               "var __d=new Date(); var __t=__d.getFullYear()+'-'+('0'+(__d.getMonth()+1)).slice(-2)+'-'+('0'+__d.getDate()).slice(-2);"
               "localStorage.setItem('jb268_notice_sched_v1', JSON.stringify({first:__t, day:__t, n:1, last:Date.now()}));"
               "try{ localStorage.removeItem('jb_ch3_mock_v1'); }catch(e){}" % (lang, lang, theme))
        pg.add_init_script("try{ %s }catch(e){}" % pre)
        pg.goto(URL, wait_until='load')
        pg.evaluate("document.documentElement.setAttribute('data-theme','%s')" % theme)
        pg.wait_for_timeout(1400)
        try:
            pg.wait_for_function("() => { var s = document.getElementById('jbSplash'); if(!s) return true; var c = getComputedStyle(s); return s.hidden || c.display === 'none' || c.visibility === 'hidden' || Number(c.opacity) < 0.05 || s.hasAttribute('data-gone'); }", timeout=6000)
            pg.wait_for_timeout(300)
        except Exception:  # noqa: BLE001
            pass
        pg.evaluate("() => { try{ window.aiConnectClose && window.aiConnectClose(false); }catch(e){} }")
        return ctx, pg, errs

    with sync_playwright() as p:
        browser = _v345_launch(p)

        # ---------- 실 index 390 라이트 ko — v318 개방 스위치 연동 ----------
        ctx, pg, errs = fresh(browser, 390, 'light', 'ko')
        pg.evaluate("() => { window.jbOpenMessenger({}); }")
        pg.wait_for_selector('#ch3App:not([hidden]) .ch3-tabs', timeout=8000)
        pg.wait_for_timeout(500)
        v318_ok = pg.evaluate("() => ({open: (window.v318 && window.v318.chatMeetOpen) ? window.v318.chatMeetOpen() : null, beta: window.JB_CHAT_OPEN_BETA, allowed: (window.v318 && window.v318.chatMeetAllowed) ? window.v318.chatMeetAllowed() : null, tier: window.jbGetTier ? window.jbGetTier() : null})")
        tabs = pg.evaluate('window.__v346.tabs()')
        check('PW 실 index 390: BeeChat 열림 · 탭 4개(SVG) · v318 개방 스위치 초기 true(chatMeetOpen/Allowed) · 무료 등급도 허용',
              [t['tab'] for t in tabs] == ['friends', 'chats', 'groups', 'requests'] and all(t['svg'] == 1 for t in tabs)
              and v318_ok.get('open') is True and v318_ok.get('allowed') is True, json.dumps(v318_ok, ensure_ascii=False))
        pg.click('.ch3-tab[data-tab="groups"]'); pg.wait_for_timeout(450)
        check('PW 실 index 390: 단체방 탭 — 동행·번개방 · 배지 "👑 PRO" · 1:1 탭과 분리',
              pg.inner_text('#ch3GroupsBadge') == '👑 PRO' and 'Bangkok Trip' in pg.inner_text('#ch3Main') and 'Yuki' not in pg.inner_text('#ch3Main'))
        pg.screenshot(path=os.path.join(SHOTS, 'v345-index-390-light-ko-groups.png'))
        # v318 스위치 false + 무료 → 차단 토스트
        pg.evaluate("() => { window.JB_CHAT_OPEN_BETA = false; localStorage.setItem('jb318_tier','free'); }")
        pg.click('.ch3-tab[data-tab="chats"]'); pg.wait_for_timeout(300)
        if 'on' not in (pg.get_attribute('.ch3-tab[data-tab="chats"]', 'class') or ''):
            pg.evaluate("() => { var s=window.JB_CH3_MESSENGER.getState(); s.tab='chats'; }")
        pg.click('.ch3-tab[data-tab="groups"]'); pg.wait_for_timeout(400)
        check('PW 실 index: JB_CHAT_OPEN_BETA=false + free → v318 chatMeetAllowed false · 진입 차단 + 토스트 "PRO 회원만 사용이 가능해요"',
              pg.evaluate("() => window.v318.chatMeetAllowed()") is False
              and pg.inner_text('#ch3Toast') == 'PRO 회원만 사용이 가능해요'
              and 'on' not in (pg.get_attribute('.ch3-tab[data-tab="groups"]', 'class') or ''), pg.inner_text('#ch3Toast'))
        pg.wait_for_timeout(2700)
        pg.evaluate("() => { localStorage.setItem('jb318_tier','premium'); }")
        pg.click('.ch3-tab[data-tab="groups"]'); pg.wait_for_timeout(450)
        check('PW 실 index: JB_CHAT_OPEN_BETA=false + premium → v318 chatMeetAllowed true · 단체방 목록 · 배지 "👑 PRO"',
              pg.evaluate("() => window.v318.chatMeetAllowed()") is True
              and 'Bangkok Trip' in pg.inner_text('#ch3Main') and pg.inner_text('#ch3GroupsBadge') == '👑 PRO', pg.inner_text('#ch3GroupsBadge'))
        check('PW 실 index 390 라이트: pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        # ---------- 360/390 × light/dark × ko/en 캡처 ----------
        cap = {}
        for w in (360, 390):
            for theme in ('light', 'dark'):
                for lang in ('ko', 'en'):
                    ctx, pg, errs2 = fresh(browser, w, theme, lang)
                    pg.evaluate("() => { window.jbOpenMessenger({}); }")
                    pg.wait_for_selector('#ch3App:not([hidden]) .ch3-tabs', timeout=8000)
                    pg.wait_for_timeout(400)
                    pg.click('.ch3-tab[data-tab="groups"]'); pg.wait_for_timeout(400)
                    fn = 'v345-%d-%s-%s-groups.png' % (w, theme, lang)
                    pg.screenshot(path=os.path.join(SHOTS, fn))
                    info = json.loads(pg.eval_on_selector('#ch3App', """e => { const h = window.__v346; const r = h.R(e); const g = document.getElementById('ch3GroupsBadge'); const t = document.querySelector('.ch3-tab[data-tab="groups"]');
                        return JSON.stringify({bg:getComputedStyle(e).backgroundColor, badge:g?g.textContent:'', tab:(t?t.innerText:'').replace(/\\s+/g,' '), main:(document.getElementById('ch3Main')||{}).innerText||''}); }"""))
                    key = '%d-%s-%s' % (w, theme, lang)
                    cap[key] = {'errs': errs2[:3], 'info': info, 'file': fn}
                    ctx.close()
        ok_caps = 0
        for key, v in cap.items():
            w, theme, lang = key.split('-')
            info = v['info']
            want_badge = '👑 PRO'
            dark_bg = info['bg'] == 'rgb(12, 14, 18)'
            light_bg = info['bg'] == 'rgb(242, 243, 245)'
            ok = (len(v['errs']) == 0 and os.path.exists(os.path.join(SHOTS, v['file'])) and info['badge'] == want_badge
                  and (dark_bg if theme == 'dark' else light_bg)
                  and (('Bangkok Trip' in info['main']) if lang == 'ko' else ('Groups' in info['tab'] and 'Bangkok Trip' in info['main'])))
            if ok:
                ok_caps += 1
            else:
                print('     cap miss', key, json.dumps(v, ensure_ascii=False)[:240])
        check('PW 실 index 캡처 8장 — 360/390 × 라이트/다크 × ko/en · 테마 배경 일치 · 배지·목록·pageerror 0',
              ok_caps == 8, '%d/8' % ok_caps)
        browser.close()
except Exception as exc:  # noqa: BLE001
    check('PW 실 index 섹션 실행', False, '예외: ' + str(exc)[:250])

print('\n=== v347 checks: %d개 · PASS %d · FAIL %d ===' % (checks[0], checks[0] - len(fails), len(fails)))
print('SHOTS: ' + SHOTS)
if fails:
    print('FAIL 목록: ' + ', '.join(fails))
    sys.exit(1)
print('ALL_PASS %d checks' % checks[0])
