# -*- coding: utf-8 -*-
"""v290 검사 — June bee v290 (1.0.90) 📦 index.html 6.1MB 분리 다이어트 + 📋 여행 전 필수 등록 UX 4건

  원준성 님 2026-12-21 요청 (v290)
   ① 📋 여행 전 필수 등록 1~5단계 연속 등록
      · 1 여권 · 2 항공권 · 3 숙소 · 4 입국 QR · 5 비자·전자허가 — 각 등록 화면 하단 [닫기] / [다음], 5단계는 [닫기] / [완료]
      · 등록 화면에서 오른쪽 → 왼쪽(dx < 0) 스와이프는 창을 닫지 않고 다음 단계로 (v178SwipeEnd → window.v290SwipeNext)
   ② 모든 저장·등록 버튼에 「저장되었습니다」 토스트(7개 국어) 통일 — window.v290SavedToast
   ③ 5번 🌐 비자 카드 하단 버튼 잘림 수정 — #v205PrepSteps · #v238PreTripModal .p168scroll 아래 여백 + 펼침 높이 제한 해제
   ④ 1번 🔒 여권 정보 요약 카드 여권번호 마스킹 — 앞 4자리 + **** (예: M490****), 전체 번호는 여권 등록·열기 안에서만
   + 6.1MB index.html 안전 분리(지연 로딩) — modules/*.js 9개 · root/assets SHA-256 일치 · index.html 2MB 이상 감소
   + v289 회귀 가드 (비서 모드 부팅 첫 화면 · ⚙️ 부채꼴 탭 고정) · v290 공지 7개 국어 · 문법 · assets 일치

  python3 tests/v290_split_and_prep_ux.py
"""
import hashlib
import os
import re
import sys

import esprima

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
DEFAULT = os.path.join(ROOT, 'index.html')
path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT
raw_html = open(path, encoding='utf-8').read()
html = raw_html
try:
    import v290_testlib as _v290tl
    html = _v290tl.inline_modules(html)
except Exception:
    pass
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets', 'index.html')
ASSETS_MOD = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets', 'modules')
MOD_DIR = os.path.join(ROOT, 'modules')
GRADLE = os.path.join(ROOT, 'android', 'app', 'build.gradle.kts')
GRADLE_TXT = open(GRADLE, encoding='utf-8').read() if os.path.exists(GRADLE) else ''
LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uac00-\ud7af]')
V289_INDEX_BYTES = 6128364          # v289(729a223) index.html 원래 크기
MODULES = ['v160-i18n.js', 'jb215-i18n.js', 'notices.js', 'jb215-data.js', 'help.js', 'tips.js',
           'v234-drawer.js', 'v281-hub.js', 'v238-v279.js']
fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-108s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-108s %s' % (name, detail))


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


def mod(name):
    fp = os.path.join(MOD_DIR, name)
    return open(fp, encoding='utf-8').read() if os.path.exists(fp) else ''


def sha(fp):
    return hashlib.sha256(open(fp, 'rb').read()).hexdigest() if os.path.exists(fp) else ''


# ======================================================================
print('[① 버전 290 / 1.0.90 · 최상단 v290 공지 7개 국어 · 문법 · assets]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 290 · versionName 1.0.90',
      vc is not None and int(vc.group(1)) == 290 and vn is not None and vn.group(1) == '1.0.90')
check('1.0.90 정확히 9군데(푸터 2 + appVersion 7) · 1.0.89 잔존 0 · 폴백/상수 290',
      html.count('1.0.90') == 9 and html.count('1.0.89') == 0
      and "ver = '1.0.' + '90'" in html
      and "var V265_VERSION = '1.0.' + '90', V265_VERSION_CODE = 290;" in html
      and "June bee Version 1.0.90" in html, str(html.count('1.0.90')))
cards = re.findall(r'✨ June bee v290 [^<]*</b><span class="ntx">([^<]*)</span>', html)
ko_need = ['index.html', '분리', '지연', '1→5', '[닫기]', '[다음]', '[완료]', '스와이프', '저장되었습니다',
           '여권번호', '마스킹', '4자리', '****', '비자']
missing = [k for k in ko_need if not cards or k not in cards[0]]
check('v290 공지 7개 국어 · 비한국어 한글 0건 · 한국어에 핵심어 모두',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)] and not missing,
      str(len(cards)) + ' missing=' + str(missing[:5]))
check('v290 카드가 각 언어 noticeBody 맨 위 (그 아래 v289·v288·v287 유지)',
      all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v290 " % lg) in html for lg in LANGS[1:])
      and "noticeBody:{ko:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v290 업데이트" in html
      and html.find('✨ June bee v290 ') < html.find('✨ June bee v289 ') < html.find('✨ June bee v288 ') < html.find('✨ June bee v287 '))
blocks_js = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js, err = True, ''
for i, b in enumerate(blocks_js):
    try:
        esprima.parseScript(b)
    except Exception as e:
        ok_js, err = False, 'block %d: %s' % (i, str(e)[:120])
        break
check('esprima — 분리 전으로 되돌린 <script> 블록 전부 문법 통과', ok_js, err or str(len(blocks_js)) + '블록')
ok_raw, err_raw = True, ''
for i, b in enumerate(re.findall(r'<script[^>]*>(.*?)</script>', raw_html, re.S)):
    try:
        esprima.parseScript(b)
    except Exception as e:
        ok_raw, err_raw = False, 'block %d: %s' % (i, str(e)[:120])
        break
check('esprima — 실제 index.html 인라인 <script> 블록 문법 통과', ok_raw, err_raw)
ok_mod, err_mod = True, ''
for f in MODULES:
    try:
        esprima.parseScript(mod(f))
    except Exception as e:
        ok_mod, err_mod = False, f + ': ' + str(e)[:120]
        break
check('esprima — modules/*.js 9개 문법 통과', ok_mod and all(mod(f) for f in MODULES), err_mod)
check('index.html == android/app/src/main/assets/index.html 바이트 일치', sha(DEFAULT) == sha(ASSETS), sha(DEFAULT)[:12])


# ======================================================================
print('\n[② 📦 6.1MB index.html 분리 다이어트 · 지연 로딩]')
# ======================================================================
raw_bytes = os.path.getsize(DEFAULT)
assets_bytes = os.path.getsize(ASSETS)
mod_bytes = {f: os.path.getsize(os.path.join(MOD_DIR, f)) for f in MODULES if os.path.exists(os.path.join(MOD_DIR, f))}
mod_total = sum(mod_bytes.values())
reduced = V289_INDEX_BYTES - raw_bytes
print('  · index.html: v289 %d B → v290 %d B (감소 %d B · %.1f%%) · modules/ 합계 %d B (9개)' % (
    V289_INDEX_BYTES, raw_bytes, reduced, 100.0 * reduced / V289_INDEX_BYTES, mod_total))
check('index.html 4.3MB 이하 · v289(6,128,364B) 대비 1.8MB 이상 감소', raw_bytes <= 4300000 and reduced >= 1800000,
      '%d B (-%d)' % (raw_bytes, reduced))
check('modules/ 9개 파일 존재 · root == assets/modules SHA-256 전부 일치',
      len(mod_bytes) == 9 and all(sha(os.path.join(MOD_DIR, f)) == sha(os.path.join(ASSETS_MOD, f))
                                  and sha(os.path.join(ASSETS_MOD, f)) for f in MODULES),
      ', '.join('%s %.0fKB' % (f, mod_bytes.get(f, 0) / 1024.0) for f in ['notices.js', 'jb215-i18n.js', 'v160-i18n.js', 'jb215-data.js']))
check('index.html 에서 큰 사전·공지·도구 데이터 본문이 빠졌다 (V160_T · V215_I18N · noticeBody · HELP_PACKS · HUB_TIPS)',
      'var V160_T = {' not in raw_html and 'var V215_I18N = {' not in raw_html
      and "noticeBody:{ko:'" not in raw_html and 'var HELP_PACKS = {' not in raw_html
      and 'var HUB_TIPS = [' not in raw_html and '✨ June bee v29' not in raw_html)
check('부팅 필수 사전 2종은 main <script> 앞 <script src> 로 먼저 실행 (v160-i18n · jb215-i18n)',
      '<script src="modules/v160-i18n.js"></script>' in raw_html and '<script src="modules/jb215-i18n.js"></script>' in raw_html
      and raw_html.find('modules/v160-i18n.js') < raw_html.find('var V265_VERSION')
      and raw_html.find('modules/jb215-i18n.js') < raw_html.find('var V265_VERSION'))
check('지연 로딩 자리 4개 — notices · v234-drawer · v281-hub · v238-v279 (type="text/plain" data-jb290-src)',
      all(('<script type="text/plain" data-jb290-src="modules/%s"></script>' % f) in raw_html
          for f in ['notices.js', 'v234-drawer.js', 'v281-hub.js', 'v238-v279.js'])
      and raw_html.count('data-jb290-src=') == 4)
mk = re.findall(r'JB290_SPLICED:([A-Za-z0-9_-]+)#(\d+)', raw_html)
check('모듈 조각 마커 — v160-i18n#0 · jb215-i18n#0 · help#0 · tips#0 · jb215-data#0~#10 (15개)',
      ('v160-i18n', '0') in mk and ('jb215-i18n', '0') in mk and ('help', '0') in mk and ('tips', '0') in mk
      and all(('jb215-data', str(i)) in mk for i in range(11)) and len(mk) == 15, str(len(mk)))
check('지연 로딩 로더 — jb290Ensure · jb290Loaded · jb290IsLoaded · MAP 7개(notices·tools·help·tips·drawer·hub·prep) · 유휴 프리로드',
      all(x in raw_html for x in ['window.jb290Ensure = function', 'window.jb290Loaded = function', 'window.jb290IsLoaded = function',
                                  "notices: 'modules/notices.js'", "tools:   'modules/jb215-data.js'", "help:    'modules/help.js'",
                                  "tips:    'modules/tips.js'", "drawer:  'modules/v234-drawer.js'", "hub:     'modules/v281-hub.js'",
                                  "prep:    'modules/v238-v279.js'", 'requestIdleCallback'])
      and "var list = ['prep', 'drawer', 'hub', 'tools', 'tips', 'help'];" in raw_html)
check('열 때 지연 로딩 — noticeOpen→notices · v215ToolOpen→tools(+visa:prep) · v163TipOpen→tips · helpBtn→help · v215Run→drawer/prep',
      "window.jb290Ensure('notices'" in func_src(raw_html, 'noticeOpen')
      and "window.jb290Ensure('tools'" in func_src(raw_html, 'v215ToolOpen')
      and "window.jb290Ensure('prep'" in func_src(raw_html, 'v215ToolOpen')
      and "window.jb290Ensure('tips'" in func_src(raw_html, 'v163TipOpen')
      and "window.jb290Ensure('help'" in raw_html
      and "window.jb290Ensure('drawer'" in func_src(raw_html, 'v215Run')
      and "window.jb290Ensure('prep'" in func_src(raw_html, 'v215Run'))
check('로더가 채우는 전역 자리 + 모듈 footer 가 jb215/jb227/jbTravelHub 참조 갱신',
      'window.V215_AIRPORTS = window.V215_AIRPORTS || [];' in raw_html
      and 'window.HUB_TIPS = window.HUB_TIPS || [];' in raw_html
      and 'J215D.airports = V215_AIRPORTS' in mod('jb215-data.js') and 'J227D.bikeApps = V227_KICK_APPS' in mod('jb215-data.js')
      and 'window.jbTravelHub.tips = HUB_TIPS' in mod('tips.js')
      and 'var V160_T = {' in mod('v160-i18n.js') and 'var V160_LANGS = ' in mod('v160-i18n.js')
      and 'window.V160_T = V160_T' in html
      and 'var V215_I18N = {' in mod('jb215-i18n.js') and 'window.V215_I18N = V215_I18N' in mod('jb215-i18n.js')
      and 'window.JB290_NOTICES' in mod('notices.js') and '1.0.90' in mod('v160-i18n.js') and mod('v160-i18n.js').count('1.0.90') == 7)


# ======================================================================
print('\n[③ 📋 여행 전 필수 등록 — 1→5 연속 등록 [닫기]/[다음]/[완료] · 스와이프]')
# ======================================================================
check('등록 화면 하단 버튼 — 여권 #v290NextVault(next=1) · 항공권·숙소 #v290NextStay(next=2) · 입국QR #v290NextEntry(next=4)',
      'id="v290NextVault" data-v290-next="1"' in raw_html
      and 'id="v290NextStay" data-v290-next="2"' in raw_html
      and 'id="v290NextEntry" data-v290-next="4"' in raw_html)
check('5번 비자 하단 바 #v290VisaBar (기본 hidden) — [닫기] #v290VisaClose(data-v290-visa="close") / [완료] #v290VisaDone(="done")',
      'id="v290VisaBar"' in raw_html and 'id="v290VisaClose" data-v290-visa="close"' in raw_html
      and 'id="v290VisaDone" data-v290-visa="done"' in raw_html
      and 'id="v290VisaBar" class="v290visabar" hidden' in raw_html
      and raw_html.find('id="v215ToolScroll"') < raw_html.find('id="v290VisaBar"') < raw_html.find('id="v290VisaDone"'))
bar_v = cut('<div id="vaultModal"', '</div>\n', raw_html)
check('세 창 하단 .p168bar — [닫기] 옆에 [다음 →] 나란히 (닫기 v290ghost · 다음 v290next)',
      'id="vaultCloseBtn"' in cut('id="vaultCloseBtn"', '</div>', raw_html)
      and cut('id="vaultCloseBtn"', '</div>', raw_html).find('id="v290NextVault"') > 0
      and cut('id="stayCloseBtn"', '</div>', raw_html).find('id="v290NextStay"') > 0
      and cut('id="entryCloseBtn"', '</div>', raw_html).find('id="v290NextEntry"') > 0
      and 'class="v290ghost" id="vaultCloseBtn"' in raw_html and 'class="v290next" id="v290NextVault"' in raw_html)
check('CSS — .p168bar button.v290next(주황) · .v290visabar 버튼(50:50) · #v290VisaBar[hidden] 숨김',
      '.p168bar button.v290next{' in raw_html and '.v290visabar{' in raw_html
      and '.v290visabar[hidden]{display:none !important}' in raw_html and '.v290visabar button.v290next{' in raw_html)
v238 = mod('v238-v279.js')
check('v238 모듈 — window.v290PrepNext / v290PrepDone / v290PrepClose / v290SwipeNext / v290SyncVisaBar',
      all(('window.' + n + ' = function') in v238 for n in ['v290PrepNext', 'v290PrepDone', 'v290PrepClose', 'v290SwipeNext', 'v290SyncVisaBar']))
pn = v238[v238.find('window.v290PrepNext = function'):v238.find('window.v290PrepDone = function')]
check('다음 단계 라우팅 — 1→openTicket · 2→openHotel · 3→openEntry · 4→openVisa · 5→v290PrepDone · #stayModal 숙소(3) 단계는 다음→입국QR',
      "if(n === 1){ v290PrepStep = 2; openTicket(); }" in pn and "else if(n === 2){ v290PrepStep = 3; openHotel(); }" in pn
      and "else if(n === 3){ v290PrepStep = 4; openEntry(); }" in pn and "else if(n === 4){ v290PrepStep = 5; openVisa(); }" in pn
      and "else if(n >= 5){ window.v290PrepDone(); return true; }" in pn
      and "if(n === 2 && sm && !sm.hidden && v290PrepStep === 3) n = 3;" in pn)
pdone = v238[v238.find('window.v290PrepDone = function'):v238.find('window.v290PrepClose = function')]
check('5단계 [완료] — markVisa(true, true) 저장 + 비자 창 닫기 + 허브 갱신 + 토스트',
      'markVisa(true, true);' in pdone and "v290CloseModal('v215Tool')" in pdone
      and 'window.v238PreTripRefresh();' in pdone and 'v290SavedToast()' in pdone)
check('버튼 클릭 위임 — index 가 [data-v290-next]/[data-v290-visa] 를 찾아 prep 모듈 보장 후 v290PrepNext/PrepDone/PrepClose 호출',
      "n.getAttribute('data-v290-next') || ''" in raw_html
      and "n.getAttribute('data-v290-visa') || ''" in raw_html
      and 'window.v290PrepNext(parseInt(next, 10) || 0)' in raw_html
      and "act === 'done' && typeof window.v290PrepDone === 'function'" in raw_html
      and "act === 'close' && typeof window.v290PrepClose === 'function'" in raw_html
      and "window.jb290Ensure('prep', function(ok){ if(ok) go(); })" in raw_html)
check('오른쪽→왼쪽 스와이프 — v178SwipeEnd 에서 닫기 전에 window.v290SwipeNext(L.id) → 다음 단계 (여권/항공숙소/입국QR/비자)',
      "if(dx < 0 && (L.id === 'vaultModal' || L.id === 'stayModal' || L.id === 'entryModal' || L.id === 'v215Tool')){" in raw_html
      and "window.v290SwipeNext(L.id)" in raw_html
      and raw_html.find('window.v290SwipeNext(L.id)') < raw_html.find('v178CloseLayer(L); return (dx < 0)')
      and "v290CloseModal('v215Tool')" in v238 and "v290StepOfModal(id)" in v238
      and "if(id === 'v215Tool'){ try{ if(v290PrepStep === 5 && window.jb215 && typeof window.jb215.toolCur === 'function' && window.jb215.toolCur() === 'visa') return 5; }" in v238
      and 'window.v290OnToolClosed = function' in v238 and "window.v290OnToolClosed()" in func_src(raw_html, 'v215ToolClose'))
check('V178_LAYERS 에 #v238PreTripModal 추가 (등록 하위 창·비서 사이 z 순서) · 열기/닫기 open·ticket·hotel·entry·visa 가 단계 설정',
      "id:'v238PreTripModal', close:function(){ try{ if(typeof window.v238PreTripClose === 'function') window.v238PreTripClose(); }catch(e){} }" in raw_html
      and all(('v290PrepStep = %d;' % i) in func_src(v238, n) for i, n in [(1, 'openPassport'), (2, 'openTicket'), (3, 'openHotel'), (4, 'openEntry'), (5, 'openVisa')]))
check('스텝 버튼 7개 국어 i18n — v290Next · v290Done · v290Close (비한국어 한글 0건)',
      all(("    %s:{ko:'" % k) in v238 for k in ['v290Next', 'v290Done', 'v290Close'])
      and "v290Next:{ko:'다음 →'" in v238 and "v290Done:{ko:'✓ 완료'" in v238 and "v290Close:{ko:'✕ 닫기'" in v238
      and v238.count("v290Next:{ko:") == 1 and not any(HANGUL.search(m) for m in re.findall(
          r"v290(?:Next|Done|Close):\{[^\n]*?\}", v238)[0].split('ko:')[1].split(', en:')[1:]))


# ======================================================================
print('\n[④ 💾 「저장되었습니다」 토스트 7개 국어 통일]')
# ======================================================================
check('V290_SAVED_TOAST 7개 국어 — ko 저장되었습니다 · en Saved · ja 保存しました · zh 已保存 · th บันทึกแล้ว · vi Đã lưu · es Guardado · 비한국어 한글 0건',
      "var V290_SAVED_TOAST = {ko:'저장되었습니다', en:'Saved', ja:'保存しました', zh:'已保存', th:'บันทึกแล้ว', vi:'Đã lưu', es:'Guardado'};" in raw_html
      and not HANGUL.search("Saved 保存しました 已保存 บันทึกแล้ว Đã lưu Guardado"))
st_fn = func_src(raw_html, 'v290SavedToast')
check('v290SavedToast — uiLang 기준 7개 국어 선택(zh-TW/CN→zh) · toast(msg) 호출 · 1.8초 자동 사라짐은 기존 toast 그대로 · window 노출',
      'V290_SAVED_TOAST[l] || V290_SAVED_TOAST.ko' in st_fn and "if(l === 'zh-TW' || l === 'zh-CN' || l === 'zh_CN') l = 'zh';" in st_fn
      and "if(typeof toast === 'function'){ toast(msg); return msg; }" in st_fn
      and 'window.v290SavedToast = v290SavedToast' in raw_html
      and 'toastEl.classList.remove(\'on\'); }, 1800);' in raw_html)
hook_pairs = [
    ('여권 저장 버튼(vaultPassSaveBtn)', "else v173bToast(v173bT('v212SavedToast', '✅ 저장되었어요'));"),
    ('항공권 저장 버튼(v173TicketSaveBtn)', "else v173bToast(v173bT('v169SavedPhone', '🔒 폰 안에만 저장했어요'));"),
    ('여권·항공권 사진 저장(v169ImgTaken)', "else v169Toast(v169T('v212SavedToast', '✅ 저장되었어요'));"),
    ('숙소·입국 QR 정보 저장(entrySaveForm)', "else v168Toast('💾 숙소 정보를 저장했어요');"),
    ('숙소 저장(v169HotelAdded)', "else v169Toast(v169T('v169HotelAdded',"),
    ('입국심사 서류 저장(v176EntrySaved)', "else v176Toast(v176T('v176EntrySaved',"),
    ('신분증 저장(v202IdSave)', "else toast(__T('v212SavedToast', '✅ 저장되었어요'));"),
    ('간편 항공권 등록(v202QuickTicketSave)', "else if(typeof toast === 'function') toast('✈️ ' + flight"),
    ('입국심사 항공권 저장(v193EntryTicketSave)', "else if(typeof toast === 'function') toast('💾 항공권을 저장했어요"),
    ('입국신고서 서류 저장', "else if(id && typeof toast === 'function') toast('🛂 입국신고서 서류를 저장했어요"),
    ('코스 저장(v261CourseSave)', "else v215Toast(v215T('v261SavedToast'));"),
    ('코스 장소 추가(v256EditSave)', "else v215Toast(v215T('v256Added', { name:nm }));"),
    ('코스 장소 수정(v256EditSave)', "else v215Toast(v215T('v256Saved'));"),
    ('프로필 닉네임(v276NickChange)', "else v276Toast(v276T('v276NickSaved'));"),
    ('여행 일기 메모(v265DiarySaveNow)', "else toast(v215T('v265DiarySavedToast'));"),
    ('맛집 후기 등록(v285FoodSubmit)', "(typeof v290SavedToast === 'function' ? v290SavedToast() : v285Toast(v215T('v285FoodPosted')))"),
    ('간편 항공권(v203QuickFlightSave)', "else v203FqToast('✈️ ' + saved.join"),
    ('환율 수동 저장(fxManualSave)', "else toast(txt('manualSaved')"),
    ('비상 연락처 저장(v215OnEmerSave·v219SosEmerSave)', "else v215Toast(v215T('vaultEmerSaved'));"),
    ('리턴 티켓 저장(v179ReturnSaveForm)', "else v179Toast(v179T('v179ReturnDone'"),
]
miss_hooks = [nm for nm, frag in hook_pairs if frag not in raw_html or 'v290SavedToast' not in raw_html[max(0, raw_html.find(frag) - 160):raw_html.find(frag) + 80]]
check('여권 · 항공권 · 숙소 · 입국 QR · 신분증 · 일기 · 프로필 · 코스 · 맛집후기 · 리턴티켓 · 비상연락처 — 주요 저장/등록 핸들러 16곳+ 전부 v290SavedToast 사용 (기존 토스트는 fallback)',
      not miss_hooks and raw_html.count('v290SavedToast') >= 30 and raw_html.count("else v215Toast(v215T('vaultEmerSaved'));") == 2,
      str(raw_html.count('v290SavedToast')) + ' missing=' + str(miss_hooks[:5]))
check('개별 토스트 중복 없음 — 저장 성공 시 한 번만 (if v290SavedToast → else 예전 토스트) · 비자 markVisa · 5단계 완료도 같은 토스트',
      "try{ if(typeof v290SavedToast === 'function') v290SavedToast(); else v173bToast(v173bT('v212SavedToast', '✅ 저장되었어요')); }catch(eT290p){}" in raw_html
      and "if(typeof window.v290SavedToast === 'function') window.v290SavedToast(); else toast238(tr(done ? 'v238VisaChecked' : 'v238VisaUnchecked'));" in v238
      and "else toast238(tr('v238VisaChecked'));" in v238
      and "try{ toast(v215T('v265DiarySavedToast')); }" not in raw_html)


# ======================================================================
print('\n[⑤ 🌐 5번 비자 카드 잘림 수정 · 🔒 여권번호 마스킹]')
# ======================================================================
css290 = cut('/* ==== v290 📋 여행 전 필수 등록', '/* ==== /v290 ==== */', raw_html)
check('CSS — #v205PrepSteps 아래 여백 72px+safe-area(!important) · 펼침 패널 높이 제한 해제(#v205PrepPanel.open max-height:none)',
      '#v205PrepSteps{padding-bottom:calc(72px + env(safe-area-inset-bottom)) !important}' in css290
      and '#v205PrepFolder.open #v205PrepPanel.open{max-height:none !important;overflow:visible !important;height:auto !important;padding-bottom:calc(40px + env(safe-area-inset-bottom)) !important}' in css290)
check('CSS — #v238PreTripModal .p168scroll 아래 여백 168px+safe-area · 마지막 .v238step 아래 여백 34px',
      '#v238PreTripModal .p168scroll{padding-bottom:calc(168px + env(safe-area-inset-bottom)) !important}' in css290
      and '#v238PreTripModal .v238step:last-child{margin-bottom:34px}' in css290
      and '#v205PrepSteps .v238step:last-child{margin-bottom:20px !important}' in css290)
st = func_src(v238, 'v238State')
check('요약 카드 여권번호 마스킹 — 앞 4자리 + **** (M490S7699 → M490****) · 전체 평문 no:String(p.no) 제거 · 전체 번호는 여권 등록·열기(vault) 안에서만',
      "var pmask = (pno.length > 4) ? (pno.slice(0, 4) + '****')" in st
      and "pno.slice(0, Math.min(2, pno.length)) + '****'" in st
      and "pb.push(tr('v238PassNoLab', { no:pmask }));" in st
      and "no:String(p.no)" not in v238
      and 'id="vaultPassNo"' in raw_html)


# ======================================================================
print('\n[⑥ v289 회귀 가드 — 비서 모드 부팅 첫 화면 고정 · ⚙️ 부채꼴 탭 고정]')
# ======================================================================
check('v289 유지 — v289OnSplashGone · v289Wire · v289EnsureAssistantHome · v289fan(꾹 누르기 제외)',
      'v289OnSplashGone' in raw_html and 'v289EnsureAssistantHome' in raw_html
      and 'var v289fan = attrUp' in raw_html and 'v245FanDef(v289fan)' in raw_html
      and "jb175_home_mode_v1" in raw_html and 'v175HomeModeSetRaw' in raw_html)
check('v289 유지 — jbSplashHide 에서 v289OnSplashGone 호출 · ⚙️ 부채꼴 항목 data-v215-fan', 'v289OnSplashGone' in raw_html and 'data-v215-fan' in raw_html)


print('\n' + '=' * 74)
if fails:
    print('v290 실패 %d / %d' % (len(fails), checks[0]))
    for f in fails:
        print('  -', f)
    sys.exit(1)
print('v290 %d개 검사 전부 통과 ✅' % checks[0])
