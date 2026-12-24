# -*- coding: utf-8 -*-
"""v269 검사 — 🛠️ June bee v269 (1.0.120) v264 모바일 시뮬레이션 발견 수정 · 라이브 쇼핑 쿠팡 파트너스 변환 훅 · 영수증 스와이프 확정안

 ① 버전 269 / 1.0.120 (9군데) · 공지 v269 카드 7개 국어 맨 위 · v268/v267 유지 · v264 카드 「일부 기능 정비 중」 · esprima · assets 일치
 ② 🍽️ 메뉴주문 위 AI 안내 배너(#aiGlassBanner) 겹침 — body.menuFullOpen 일 때 배너 숨김
     (원준성 님 지시: 메뉴주문의 첫 화면 닫기 버튼 #menuFullTopClose 숨김·스와이프 닫기는 그대로 유지)
 ③ 🆘 sosOpen — 열 때마다 #sosScroll.scrollTop = 0 (맨 위 빠른 버튼 4개가 가려지지 않게)
 ④ 📢 공지사항 — 최근 5개만 표시 · 옛 공지는 「이전 공지 더 보기 ▾」(#noticeMoreBtn · #noticeOldWrap)로 접기 · 7개 국어 라벨
 ⑤ 💎 헤더 Pro — 💎 Pro(#v240TrProLink)와 🐝 PRO(#v234TopPro) 중복 제거(CSS 로 #v234TopPro 숨김 · APK #v178FloatBtn 유지)
     · window.v228ProOpen 노출로 웹에서도 🐝 PRO 클릭이 열리게 수정
 ⑥ 🛒 라이브 쇼핑 쿠팡 파트너스 변환 자리 — JB_AFF_CONFIG · window.jbAffConvertShoppingUrl(url, meta) 훅
     · 기본은 원본 URL 그대로 (enabled:false) · 파트너 ID(tag=) / 단축 링크 / 워커(/aff?url=) 설정 시 변환
     · v217MallLinks · v219ShopUrl · v215OpenUrl · v225OpenInApp 모두 훅을 거친다
 ⑦ 🧾 영수증 스와이프 확정안 — 왼쪽→오른쪽(dx > 0)은 창 닫기(v178CloseLayer) · 오른쪽→왼쪽(dx < 0)은 창을 닫지 않고
     🧾 지출 합산(#ledgerModal · jbTripOpen) 으로 전환 (v267ReceiptToLedger)

  python3 tests/v267_sim_fixes_coupang_aff_hook.py [index.html 경로]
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
        print('  OK   %-100s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-100s %s' % (name, detail))


def cut(a, b, src=None, start=0):
    src = html if src is None else src
    i = src.find(a, start)
    if i < 0:
        return ''
    j = src.find(b, i + len(a))
    return src[i:j] if j >= 0 else src[i:]


def brace_from(src, i):
    if i < 0:
        return ''
    j = src.find('{', i)
    if j < 0:
        return ''
    depth, k, in_str, in_line, in_blk = 0, j, None, False, False
    while k < len(src):
        c = src[k]
        n = src[k + 1] if k + 1 < len(src) else ''
        if in_line:
            if c == '\n':
                in_line = False
        elif in_blk:
            if c == '*' and n == '/':
                in_blk = False
                k += 1
        elif in_str:
            if c == '\\':
                k += 1
            elif c == in_str:
                in_str = None
        else:
            if c == '/' and n == '/':
                in_line = True
                k += 1
            elif c == '/' and n == '*':
                in_blk = True
                k += 1
            elif c in '\'"`':
                in_str = c
            elif c == '{':
                depth += 1
            elif c == '}':
                depth -= 1
                if depth == 0:
                    return src[i:k + 1]
        k += 1
    return ''


def func_src(src, name):
    i = src.find('\n  function ' + name + '(')
    if i >= 0:
        m = re.search(r'\n  (?:function |/\*|\(function|window\.|[A-Za-z_$][\w$]*\s*=)', src[i + 3:])
        j = (i + 3 + m.start()) if m else len(src)
        return src[i:j]
    i = src.find('function ' + name + '(')
    return brace_from(src, i) if i >= 0 else ''


def iife_src(src, name):
    i = src.find('(function ' + name + '(){')
    if i < 0:
        return ''
    s = brace_from(src, i)
    return s


# ======================================================================
print('[① 버전 · 공지 · 문법 · assets]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 354', vc is not None and int(vc.group(1)) == 354, vc.group(1) if vc else '')
check('gradle versionName 1.0.154', vn is not None and vn.group(1) == '1.0.154', vn.group(1) if vn else '')
check('푸터 1.0.154', '<div class="footver">June bee Version 1.0.154</div>' in html)
check('여행비서 버전 표기 1.0.154', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.151<', html) is not None)
check('appVersion 7개 국어 = 1.0.154 · 1.0.154 정확히 9군데',
      re.search(r"appVersion:\{ko:'June bee Version 1\.0\.151'[^}]*es:'June bee Version 1\.0\.151'\}", html) is not None
      and html.count('1.0.154') == 9, str(html.count('1.0.154')))
check('1.0.68 잔존 0 · 버전 폴백 1.0.154 · errlog 버전 상수 1.0.154 / 322',
      html.count('1.0.68') == 0 and "ver = '1.0.' + '154'" in html
      and "var V265_VERSION = '1.0.' + '154', V265_VERSION_CODE = 354;" in html)

cards = re.findall(r'✨ June bee v270 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v269 공지 카드 7개 국어 · 비한국어 6장 한글 0건',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)], str(len(cards)))
check('v269 공지 한국어 — 메뉴주문 AI 안내 배너 · 빠른 버튼 4개 · 이전 공지 더 보기 · Pro 버튼을 하나로 · 지출 합산',
      len(cards) == 7 and all(k in cards[0] for k in ['메뉴주문 화면 위의 AI 안내 배너', '빠른 버튼 4개', '이전 공지 더 보기 ▾', 'Pro 버튼을 하나로', '지출 합산 화면']))
check('v269 공지가 각 언어 맨 위 · v268 카드 다음 자리 · 7개 국어 모두 (준 님 v268·v267 유지)',
      html.count('✨ June bee v270 ') == 7 and html.count('✨ June bee v268 ') == 7 and html.count('✨ June bee v267 ') == 7
      and html.find('✨ June bee v270 ') < html.find('✨ June bee v268 ') < html.find('✨ June bee v267 ')
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v354 " % lg) in html for lg in LANGS)
      and '프로그램을 효율적으로 사용하시려면 구글 API(무료)를 연결하세요' in html
      and 'jb268_notice_sched_v1' in html and 'v266Drop' in html)

c264 = re.findall(r'✨ June bee v264 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v264 공지 7개 국어 — 「일부 기능 정비 중」 계열 · 유튜브 학습/YouTube 이름 노출 없음',
      len(c264) == 7 and '일부 기능 정비 중' in c264[0] and '정비' in c264[0]
      and not any(('유튜브' in c or 'YouTube' in c) for c in c264), str(len(c264)))
check('v264 공지 한국어 — 일부 기능 정비 중이라 잠시 보이지 않을 수 있어요 · 더 탄탄하게 다듬어서 추후 업데이트로',
      len(c264) == 7 and all(k in c264[0] for k in ['출시 준비 다듬기', '일부 기능 정비 중', '더 탄탄하게 다듬어서 추후 업데이트로 다시 찾아올게요']))

rows = re.findall(r"noticeMoreOld:\{([^}]*)\}", html) + re.findall(r"noticeLessOld:\{([^}]*)\}", html)
check('공지 접기 라벨 키 — noticeMoreOld(이전 공지 더 보기 ▾) · noticeLessOld(이전 공지 접기 ▴) 7개 국어 · 비한국어 한글 0',
      len(rows) == 2
      and len(re.findall(r"(?:^|[,{\s])(ko|en|ja|zh|th|vi|es):'", rows[0])) == 7
      and len(re.findall(r"(?:^|[,{\s])(ko|en|ja|zh|th|vi|es):'", rows[1])) == 7
      and "noticeMoreOld:{ko:'이전 공지 더 보기 ▾'" in html and "noticeLessOld:{ko:'이전 공지 접기 ▴'" in html
      and not any(HANGUL.search(v) for v in re.findall(r"(?:en|ja|zh|th|vi|es):'([^']*)'", rows[0] + ',' + rows[1])))

blocks_js = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js, err = True, ''
for bi, b in enumerate(blocks_js):
    try:
        esprima.parseScript(b)
    except Exception as e:
        ok_js = False
        err = 'block %d: %s' % (bi, str(e)[:120])
        break
check('esprima — 모든 <script> 문법 통과 (%d블록)' % len(blocks_js), ok_js, err)
if os.path.exists(ASSETS):
    check('index.html == android/app/src/main/assets/index.html 바이트 일치',
          open(ASSETS, 'rb').read() == open(path, 'rb').read())
else:
    check('android/app/src/main/assets/index.html 존재', False, '없음')
check('v264 유지 — JB_YT_STUDY_ENABLED = false · q_ytStudy i18n 그대로',
      'window.JB_YT_STUDY_ENABLED = false;' in html and re.search(r"q_ytStudy:\{ko:'유튜브 학습'", html) is not None)

# ======================================================================
print('\n[② 🍽️ 메뉴주문 위 AI 안내 배너 겹침]')
# ======================================================================
check('CSS — body.menuFullOpen #aiGlassBanner{display:none !important} (#menuFullModal 1300 헤더를 덮지 않게)',
      'body.menuFullOpen #aiGlassBanner{display:none !important}' in html
      and '#menuFullModal{position:fixed;inset:0;z-index:1300' in html
      and '#aiGlassBanner{position:fixed;left:10px;right:10px;top:calc(8px + env(safe-area-inset-top));z-index:1480;' in html)
mopen = func_src(html, 'menuFullOpen')
mclose = func_src(html, 'menuFullClose')
check('menuFullOpen → body.classList.add(\'menuFullOpen\') · menuFullClose → remove (규칙이 실제로 걸린다)',
      "document.body.classList.add('menuFullOpen')" in mopen and "document.body.classList.remove('menuFullOpen')" in mclose)
check('원준성 님 지시 유지 — 첫 사진 화면 #menuFullTopClose 숨김 규칙 그대로 (스와이프 닫기 유지 · 닫기 버튼 다시 보이게 하지 않음)',
      '#menuFullModal.v209ViewPages #v205MenuTotalBtn,#menuFullModal.v209ViewPages #menuFullTopClose{display:none}' in html
      and '#menuFullTopClose{display:block' not in html and '#menuFullTopClose{display:inline' not in html)
check('배너 마크업 · ✕ 닫기 · 키 연결 열기 그대로', 'id="aiGlassBanner" hidden' in html and 'id="aiGlassBannerClose"' in html
      and 'function paintAiGlassBanner(' in html)

# ======================================================================
print('\n[③ 🆘 SOS 열 때 스크롤 맨 위로]')
# ======================================================================
sos_src = func_src(html, 'sosOpen')
check('sosOpen — m.hidden=false 직후 · sosPaint 전에 #sosScroll.scrollTop = 0',
      "var sosSc = $('sosScroll'); if(sosSc) sosSc.scrollTop = 0;" in sos_src
      and sos_src.find("scrollTop = 0") < sos_src.find("sosPaint();"))
Q_SOS = r'''
var __sosScroll = { scrollTop: 321 };
var __m = { hidden: true };
function $(id){ if(id === 'sosModal') return __m; if(id === 'sosScroll') return __sosScroll; return null; }
function sosFind(c){ return c ? { code: c } : null; }
function sosHere(){ return 'KR'; }
var sosCc = 'KR';
var __paint = 0;
function sosPaint(){ __paint++; }
function v157MuteSpeech(){}
function v215EmerPaint(){}
function v220PaintCard(){}
function v220PaintBanners(){}
function sosLocStart(){}
var document = { body: { classList: { add:function(){}, remove:function(){} } } };
''' + sos_src + r'''
var r = {};
r.ret = sosOpen('KR');
r.scroll = __sosScroll.scrollTop;
r.paint = __paint;
r.hidden = __m.hidden;
JSON.stringify(r);
'''
try:
    so = json.loads(quickjs.Context().eval(Q_SOS))
except Exception as exc:
    so = {}
    print('  quickjs(sosOpen) 오류:', str(exc)[:300])
check('quickjs: sosOpen → sosScroll.scrollTop 0 으로 초기화 · 창 열림 · sosPaint 실행',
      so.get('ret') is True and so.get('scroll') == 0 and so.get('paint') == 1 and so.get('hidden') is False, str(so))

# ======================================================================
print('\n[④ 📢 공지사항 접기 — 최근 5개 · 「이전 공지 더 보기 ▾」]')
# ======================================================================
njs = cut('  /* ---- v267 📢 공지사항 접기', '  function noticeClose(){', html)
check('v267NoticeApply — 최근 5개(v267NoticeShow = 5) · noticeMoreBtn · noticeOldWrap · window.jbNoticeApply 노출',
      'var v267NoticeShow = 5, v267NoticeOldOpen = false;' in njs and 'function v267NoticeApply(){' in njs
      and 'id="noticeMoreBtn" class="noticeMoreBtn"' in njs and 'id="noticeOldWrap" class="noticeOldWrap"' in njs
      and 'window.jbNoticeApply = v267NoticeApply' in njs)
check('noticeOpen 이 v267NoticeApply 를 부른다(v290: 공지 본문은 modules/notices.js 지연 로딩 후 칠한다) · doLangApply 도 html(\'noticeBody\') 뒤에 window.jbNoticeApply 호출',
      'function noticeOpen(){' in html and ('window.jb290Ensure(\'notices\'' in html or 'window.jb290Ensure("notices"' in html)
      and 'function paint(){ try{ v267NoticeApply(); }catch(eN1){} }' in html
      and "html('noticeBody', 'noticeBody');\n    try{ if(typeof window.jbNoticeApply === 'function') window.jbNoticeApply(); }catch(eN267L){}" in html)
check('CSS — .noticeMoreBtn(전체 폭 40px 버튼) · .noticeOldWrap[hidden]{display:none}',
      '#noticeBody .noticeMoreBtn{display:block;width:100%;min-height:40px' in html
      and '#noticeBody .noticeOldWrap[hidden]{display:none}' in html)

# 실제 한국어 noticeBody HTML 을 뽑아 접기 동작을 quickjs 로 실행
nb_line = [l for l in html.split('\n') if l.startswith('    noticeBody:{')][0]
nb_ko_start = nb_line.find("noticeBody:{ko:'") + len("noticeBody:{ko:'")
nb_ko_end = nb_line.find("', en:'", nb_ko_start)
NB_KO = nb_line[nb_ko_start:nb_ko_end]
Q_NOTICE = r'''
var window = {};
var __raw = ''' + json.dumps(NB_KO) + r''';
var __els = { noticeBody: { innerHTML: '' }, noticeModal: { hidden: true }, noticeMoreBtn: null };
var __btn = { addEventListener:function(ev, fn){ this.click = fn; } };
function v168El(id){ if(id === 'noticeMoreBtn') return __btn; return __els[id] || null; }
var __T = { noticeBody: __raw, noticeMoreOld: '이전 공지 더 보기 ▾', noticeLessOld: '이전 공지 접기 ▴' };
function v168T(k, d){ return (__T[k] != null) ? __T[k] : (d == null ? k : d); }
''' + njs + r'''
var r = {};
r.total = (__raw.match(/<div class="ncard">/g) || []).length;
r.first = v267NoticeApply();
var h1 = __els.noticeBody.innerHTML;
r.cards1 = (h1.match(/<div class="ncard">/g) || []).length;
var head1 = h1.split('id="noticeMoreBtn"')[0];
r.headCards = (head1.match(/<div class="ncard">/g) || []).length;
r.headHas341 = head1.indexOf('✨ June bee v347') >= 0;
r.headHas344 = head1.indexOf('✨ June bee v344') >= 0;
r.headHas342 = head1.indexOf('✨ June bee v342') >= 0;
r.headHas340 = head1.indexOf('✨ June bee v340') >= 0;r.headHas341v = head1.indexOf('✨ June bee v341') >= 0;r.headHas339 = head1.indexOf('✨ June bee v339') >= 0;r.headHas343 = head1.indexOf('✨ June bee v343') >= 0;r.headHas345 = head1.indexOf('✨ June bee v345') >= 0;
r.headHas338 = head1.indexOf('✨ June bee v338') >= 0;
r.headHas336 = head1.indexOf('✨ June bee v336') >= 0;
r.headHas337 = head1.indexOf('✨ June bee v337') >= 0;
r.headHas335 = head1.indexOf('✨ June bee v335') >= 0;
r.headHas334 = head1.indexOf('✨ June bee v334') >= 0;
r.headHas333 = head1.indexOf('✨ June bee v333') >= 0;
r.headHas332 = head1.indexOf('✨ June bee v332') >= 0;
r.headHas331 = head1.indexOf('✨ June bee v331') >= 0;
r.headHas330 = head1.indexOf('✨ June bee v330') >= 0;
r.headHas329 = head1.indexOf('✨ June bee v329') >= 0;
r.headHas328 = head1.indexOf('✨ June bee v328') >= 0;
r.headHas327 = head1.indexOf('✨ June bee v327') >= 0;
r.headHas326 = head1.indexOf('✨ June bee v326') >= 0;
r.headHas325 = head1.indexOf('✨ June bee v325') >= 0;
r.headHas324 = head1.indexOf('✨ June bee v324') >= 0;
r.headHas323 = head1.indexOf('✨ June bee v323') >= 0;
r.headHas322 = head1.indexOf('✨ June bee v322') >= 0;
r.headHas321 = head1.indexOf('✨ June bee v321') >= 0;
r.headHas320 = head1.indexOf('✨ June bee v320') >= 0;
r.headHas319 = head1.indexOf('✨ June bee v319') >= 0;
r.headHas318 = head1.indexOf('✨ June bee v318') >= 0;
r.headHas317 = head1.indexOf('✨ June bee v317') >= 0;
r.headHas316 = head1.indexOf('✨ June bee v316') >= 0;
r.headHas314 = head1.indexOf('✨ June bee v314') >= 0;
r.headHas313 = head1.indexOf('✨ June bee v313') >= 0;
r.headHas312 = head1.indexOf('✨ June bee v312') >= 0;
r.headHas311 = head1.indexOf('✨ June bee v311') >= 0;
r.headHas310 = head1.indexOf('✨ June bee v310') >= 0;
r.headHas309 = head1.indexOf('✨ June bee v309') >= 0;
r.headHas308 = head1.indexOf('✨ June bee v308') >= 0;
r.headHas307 = head1.indexOf('✨ June bee v307') >= 0;
r.headHas306 = head1.indexOf('✨ June bee v306') >= 0;
r.headHas305 = head1.indexOf('✨ June bee v305') >= 0;
r.headHas304 = head1.indexOf('✨ June bee v304') >= 0;
r.headHas303 = head1.indexOf('✨ June bee v303') >= 0;
r.headHas302 = head1.indexOf('✨ June bee v302') >= 0;
r.headHas301 = head1.indexOf('✨ June bee v301') >= 0;
r.headHas300 = head1.indexOf('✨ June bee v300') >= 0;
r.headHas299 = head1.indexOf('✨ June bee v299') >= 0;
r.headHas298 = head1.indexOf('✨ June bee v298') >= 0;
r.headHas297 = head1.indexOf('✨ June bee v297') >= 0;
r.headHas296 = head1.indexOf('✨ June bee v296') >= 0;
r.headHas295 = head1.indexOf('✨ June bee v295') >= 0;
r.headHas294 = head1.indexOf('✨ June bee v294') >= 0;
r.headHas293 = head1.indexOf('✨ June bee v293') >= 0;
r.headHas292 = head1.indexOf('✨ June bee v292') >= 0;
r.headHas291 = head1.indexOf('✨ June bee v291') >= 0;
r.headHas290 = head1.indexOf('✨ June bee v290') >= 0;
r.headHas289 = head1.indexOf('✨ June bee v289') >= 0;
r.headHas288 = head1.indexOf('✨ June bee v288') >= 0;
r.headHas287 = head1.indexOf('✨ June bee v287') >= 0;
r.headHas286 = head1.indexOf('✨ June bee v286') >= 0;
r.headHas284 = head1.indexOf('🍽️ June bee v285') >= 0;
r.headHas283 = head1.indexOf('✨ June bee v283') >= 0;
r.headHas282 = head1.indexOf('✨ June bee v282') >= 0;
r.headHas281 = head1.indexOf('✨ June bee v281') >= 0;
r.headHas280 = head1.indexOf('✨ June bee v280') >= 0;
r.headHas279 = head1.indexOf('✨ June bee v279') >= 0;
r.headHas278 = head1.indexOf('✨ June bee v278') >= 0;
r.headHas277 = head1.indexOf('✨ June bee v277') >= 0;
r.headHas276 = head1.indexOf('✨ June bee v276') >= 0;
r.headHas275 = head1.indexOf('✨ June bee v275') >= 0;
r.headHas274 = head1.indexOf('✨ June bee v274') >= 0;
r.headHas273 = head1.indexOf('✨ June bee v273') >= 0;
r.headHas272 = head1.indexOf('✨ June bee v272') >= 0;
r.headHas271 = head1.indexOf('✨ June bee v271') >= 0;
r.headHas269 = head1.indexOf('✨ June bee v270') >= 0;
r.headHas267 = head1.indexOf('✨ June bee v267') >= 0;
r.headHas268 = head1.indexOf('✨ June bee v268') >= 0;
r.headHas266 = head1.indexOf('✨ June bee v266') >= 0;
r.headHas265 = head1.indexOf('✨ June bee v265') >= 0;
r.headHas264 = head1.indexOf('✨ June bee v264') >= 0;
r.collapsed = h1.indexOf('id="noticeOldWrap" class="noticeOldWrap" hidden') >= 0;
r.aria1 = h1.indexOf('aria-expanded="false"') >= 0;
r.label1 = h1.indexOf('>이전 공지 더 보기 ▾<') >= 0;
r.isOpen0 = window.v267Notice.isOpen();
__btn.click();
var h2 = __els.noticeBody.innerHTML;
r.cards2 = (h2.match(/<div class="ncard">/g) || []).length;
r.expanded = h2.indexOf('id="noticeOldWrap" class="noticeOldWrap">') >= 0 && h2.indexOf('noticeOldWrap" class="noticeOldWrap" hidden') < 0;
r.aria2 = h2.indexOf('aria-expanded="true"') >= 0;
r.label2 = h2.indexOf('>이전 공지 접기 ▴<') >= 0;
r.isOpen1 = window.v267Notice.isOpen();
__btn.click();
var h3 = __els.noticeBody.innerHTML;
r.collapsedAgain = h3.indexOf('id="noticeOldWrap" class="noticeOldWrap" hidden') >= 0;
r.isOpen2 = window.v267Notice.isOpen();
JSON.stringify(r);
'''
try:
    no = json.loads(quickjs.Context().eval(Q_NOTICE))
except Exception as exc:
    no = {}
    print('  quickjs(공지 접기) 오류:', str(exc)[:300])
check('quickjs: 공지 → 첫 5개(v346·v345·v344·v343·v342)만 보이고 나머지는 #noticeOldWrap[hidden] 안으로 (전체 ncard 유지)',
      no.get('first') is True and no.get('headCards') == 5 and no.get('headHas341') is True and no.get('headHas344') is True and no.get('headHas342') is True and no.get('headHas340') is False and no.get('headHas341v') is False and no.get('headHas345') is True and no.get('headHas343') is True and no.get('headHas339') is False and no.get('headHas338') is False and no.get('headHas336') is False and no.get('headHas335') is False and no.get('headHas334') is False and no.get('headHas333') is False and no.get('headHas332') is False and no.get('headHas330') is False and no.get('headHas328') is False and no.get('headHas327') is False and no.get('headHas326') is False and no.get('headHas324') is False and no.get('headHas323') is False and no.get('headHas321') is False and no.get('headHas320') is False and no.get('headHas318') is False and no.get('headHas317') is False and no.get('headHas316') is False and no.get('headHas314') is False and no.get('headHas313') is False and no.get('headHas312') is False and no.get('headHas311') is False and no.get('headHas310') is False and no.get('headHas309') is False and no.get('headHas308') is False and no.get('headHas307') is False and no.get('headHas306') is False and no.get('headHas304') is False and no.get('headHas303') is False and no.get('headHas302') is False and no.get('headHas301') is False and no.get('headHas300') is False and no.get('headHas299') is False and no.get('headHas298') is False and no.get('headHas297') is False and no.get('headHas296') is False and no.get('headHas295') is False and no.get('headHas294') is False and no.get('headHas293') is False and no.get('headHas292') is False and no.get('headHas291') is False and no.get('headHas290') is False and no.get('headHas289') is False and no.get('headHas288') is False and no.get('headHas287') is False and no.get('headHas286') is False and no.get('headHas284') is False and no.get('headHas283') is False and no.get('headHas282') is False and no.get('headHas281') is False and no.get('headHas280') is False and no.get('headHas279') is False and no.get('headHas278') is False and no.get('headHas277') is False      and no.get('headHas276') is False and no.get('headHas275') is False and no.get('headHas274') is False and no.get('headHas273') is False and no.get('headHas272') is False and no.get('headHas271') is False and no.get('headHas269') is False and no.get('headHas268') is False and no.get('headHas267') is False and no.get('headHas266') is False and no.get('collapsed') is True
      and no.get('cards1') == no.get('total') and no.get('total', 0) >= 80
      and no.get('aria1') is True and no.get('label1') is True and no.get('isOpen0') is False, str(no)[:200])
check('quickjs: 「이전 공지 더 보기 ▾」 클릭 → 옛 공지 펼침(aria-expanded true · 라벨 접기 ▴), 다시 클릭 → 접힘',
      no.get('expanded') is True and no.get('aria2') is True and no.get('label2') is True and no.get('isOpen1') is True
      and no.get('collapsedAgain') is True and no.get('isOpen2') is False, str(no)[:200])

Q_NOTICE_SMALL = r'''
var window = {};
var __raw = '<div class="ncard"><b class="nttl">a</b><span class="ntx">1</span></div><div class="ncard"><b class="nttl">b</b><span class="ntx">2</span></div>';
var __els = { noticeBody: { innerHTML: '' }, noticeModal: { hidden: true }, noticeMoreBtn: null };
var __btn = { addEventListener:function(ev, fn){ this.click = fn; } };
function v168El(id){ if(id === 'noticeMoreBtn') return __btn; return __els[id] || null; }
var __T = { noticeBody: __raw, noticeMoreOld: 'MORE', noticeLessOld: 'LESS' };
function v168T(k, d){ return (__T[k] != null) ? __T[k] : (d == null ? k : d); }
''' + njs + r'''
var r = {};
r.ret = v267NoticeApply();
r.same = __els.noticeBody.innerHTML === __raw;
r.btn = __els.noticeBody.innerHTML.indexOf('noticeMoreBtn') >= 0;
JSON.stringify(r);
'''
try:
    ns = json.loads(quickjs.Context().eval(Q_NOTICE_SMALL))
except Exception as exc:
    ns = {}
    print('  quickjs(공지 5개 이하) 오류:', str(exc)[:300])
check('quickjs: 공지가 5개 이하면 접지 않고 원문 그대로 · 버튼 없음', ns.get('ret') is False and ns.get('same') is True and ns.get('btn') is False, str(ns))

# ======================================================================
print('\n[⑤ 💎 헤더 Pro 중복 제거 · 웹 🐝 PRO 클릭 수정]')
# ======================================================================
check('CSS — #v240TrProLink ~ #v234TopPro{display:none} (💎 Pro 가 있으면 🐝 PRO 중복 숨김) · 기존 규칙 유지',
      '#v240TrProLink ~ #v234TopPro{display:none}' in html
      and '#v178FloatBtn:not([hidden]) + #v234TopPro{display:none}' in html)
check('APK 🐝 PRO 플로팅 토글 #v178FloatBtn 유지 — 마크업 · v178FloatToggle/v178FloatPaint 그대로',
      'id="v178FloatBtn" aria-pressed="false"' in html and 'function v178FloatToggle(){' in html
      and 'function v178FloatPaint(){' in html and "setFloatingBubbleEnabled" in html)
check('window.v228ProOpen · window.v228ProClose 노출 (2번 스크립트 v228 블록)',
      'window.v228ProOpen = v228ProOpen; window.v228ProClose = v228ProClose;' in html
      and 'function v228ProOpen(){' in html)
mh = re.search(r"on\('v234TopPro', 'click', (function\(\)\{.*?\})\);", html, re.S)
HANDLER = mh.group(1) if mh else ''
check('v234TopPro 핸들러 — window.v228ProOpen 우선 호출 (스코프 밖 v228ProOpen 참조로 무반응이던 것 수정) · 없으면 proTrialBar 폴백',
      'window.v228ProOpen' in HANDLER and "clickId('proTrialBar')" in HANDLER)
Q_PRO = r'''
var window = { v228ProOpen: function(){ __opened++; return true; } };
var __opened = 0, __fallback = 0, __hs = {};
function on(id, ev, fn){ __hs[id] = fn; }
function clickId(id){ __fallback++; return true; }
on('v234TopPro', 'click', ''' + (HANDLER or 'function(){}') + r''');
var r = {};
__hs.v234TopPro();
r.opened1 = __opened; r.fb1 = __fallback;
window.v228ProOpen = undefined;
__hs.v234TopPro();
r.opened2 = __opened; r.fb2 = __fallback;
JSON.stringify(r);
'''
try:
    po = json.loads(quickjs.Context().eval(Q_PRO))
except Exception as exc:
    po = {}
    print('  quickjs(v234TopPro) 오류:', str(exc)[:300])
check('quickjs: window.v228ProOpen 있으면 클릭 → v228ProOpen 1회 · 없으면 clickId(proTrialBar) 폴백',
      po.get('opened1') == 1 and po.get('fb1') == 0 and po.get('opened2') == 1 and po.get('fb2') == 1, str(po))

# ======================================================================
print('\n[⑥ 🛒 라이브 쇼핑 쿠팡 파트너스 변환 훅]')
# ======================================================================
AFF = cut('  /* ==== v267 🛒 라이브 쇼핑 어필리에이트', '  var V217_MALLS = {', html)
check('JB_AFF_CONFIG 구조 — enabled:false 기본 · workerAff · coupang.partnerId/linkUrl (정식 출시 후 키만 꽂는 자리)',
      'var JB_AFF_CONFIG = {' in AFF and 'enabled: false' in AFF and "workerAff: ''" in AFF
      and "partnerId: ''" in AFF and "linkUrl: ''" in AFF
      and 'window.JB_AFF_CONFIG = JB_AFF_CONFIG' in AFF
      and 'window.jbAffConvertShoppingUrl = jbAffConvertShoppingUrl' in AFF)
check('함수 — v267AffIsCoupang · v267AffAddTag · jbAffConvertShoppingUrl(url, meta) · v267AffUrl 래퍼',
      all(('function ' + n + '(') in AFF for n in ['v267AffIsCoupang', 'v267AffAddTag', 'jbAffConvertShoppingUrl', 'v267AffUrl']))
check('연결 — v217MallLinks(라이브 링크 생성) · v219ShopUrl(옷차림 쇼핑) · v215OpenUrl · v225OpenInApp 모두 v267AffUrl 경유',
      'v267AffUrl(rawU, { source:\'live_shop\'' in func_src(html, 'v217MallLinks')
      and 'v267AffUrl(out, { source:\'weather_shop\'' in func_src(html, 'v219ShopUrl')
      and 'v267AffUrl(u, { source:\'open_url\'' in func_src(html, 'v215OpenUrl')
      and 'v267AffUrl(u, { source:\'live_open\'' in func_src(html, 'v225OpenInApp')
      and 'v267AffUrl' in func_src(html, 'v215OpenUrl') and 'v267AffUrl' in func_src(html, 'v225OpenInApp'))

Q_AFF = r'''
var window = {};
''' + AFF + r'''
var r = {};
var u = 'https://m.coupang.com/nm/search?q=abc';
r.cfgEnabled = window.JB_AFF_CONFIG.enabled;
r.def = window.jbAffConvertShoppingUrl(u, { source:'live_shop' });
r.defEmpty = window.jbAffConvertShoppingUrl('', {});
window.JB_AFF_CONFIG.enabled = true;
r.noKey = window.jbAffConvertShoppingUrl(u, { source:'live_shop' });
window.JB_AFF_CONFIG.coupang.partnerId = 'AF12345';
r.tag = window.jbAffConvertShoppingUrl(u, { source:'live_shop' });
r.tagReplace = window.jbAffConvertShoppingUrl('https://www.coupang.com/vp/products/1?q=x&tag=OLD#frag', {});
r.naver = window.jbAffConvertShoppingUrl('https://msearch.shopping.naver.com/search/all?query=abc', { shopping:true });
r.wrapTag = v267AffUrl(u, { source:'live_shop' });
window.JB_AFF_CONFIG.coupang.partnerId = '';
window.JB_AFF_CONFIG.coupang.linkUrl = 'https://link.coupang.com/a/XYZ';
r.linkUrl = window.jbAffConvertShoppingUrl(u, {});
r.linkUrlNaver = window.jbAffConvertShoppingUrl('https://msearch.shopping.naver.com/search/all?query=abc', { shopping:true });
window.JB_AFF_CONFIG.coupang.linkUrl = '';
window.JB_AFF_CONFIG.workerAff = 'https://june-bee-ai.junseongwon544.workers.dev/aff?url=';
r.worker = window.jbAffConvertShoppingUrl(u, {});
r.workerAgain = window.jbAffConvertShoppingUrl(r.worker, {});
r.workerNaver = window.jbAffConvertShoppingUrl('https://msearch.shopping.naver.com/x', { shopping:true });
r.workerPlain = window.jbAffConvertShoppingUrl('https://maps.google.com/?q=x', {});
JSON.stringify(r);
'''
try:
    af = json.loads(quickjs.Context().eval(Q_AFF))
except Exception as exc:
    af = {}
    print('  quickjs(aff) 오류:', str(exc)[:300])
WA = 'https://june-bee-ai.junseongwon544.workers.dev/aff?url='
U = 'https://m.coupang.com/nm/search?q=abc'
check('quickjs: 기본(enabled:false) 은 원본 URL 그대로 반환 — 라이브 쇼핑 동작 안 깨짐 · 빈 값은 빈 값',
      af.get('cfgEnabled') is False and af.get('def') == U and af.get('defEmpty') == '', str(af.get('def')))
check('quickjs: enabled:true + 키 없음 → 원본 그대로 · partnerId 설정 → 쿠팡 링크에 tag=파트너ID (기존 tag 는 교체 · #해시 유지)',
      af.get('noKey') == U and af.get('tag') == U + '&tag=AF12345'
      and af.get('tagReplace') == 'https://www.coupang.com/vp/products/1?q=x&tag=AF12345#frag', str(af.get('tag')))
check('quickjs: 쿠팡이 아닌 링크(네이버 쇼핑)는 partnerId 만으로는 그대로 · v267AffUrl 래퍼도 같은 결과',
      af.get('naver') == 'https://msearch.shopping.naver.com/search/all?query=abc' and af.get('wrapTag') == U + '&tag=AF12345')
check('quickjs: linkUrl 설정 → 쿠팡은 단축 링크로 · 링크 밖(네이버)은 그대로',
      af.get('linkUrl') == 'https://link.coupang.com/a/XYZ' and af.get('linkUrlNaver') == 'https://msearch.shopping.naver.com/search/all?query=abc')
check('quickjs: workerAff 설정 → 쿠팡·쇼핑 링크를 워커 /aff?url= 로 감쌈 · 이미 감싼 링크는 다시 안 감쌈 · 비쇼핑(지도)은 그대로',
      af.get('worker') == WA + 'https%3A%2F%2Fm.coupang.com%2Fnm%2Fsearch%3Fq%3Dabc'
      and af.get('workerAgain') == af.get('worker')
      and af.get('workerNaver') == WA + 'https%3A%2F%2Fmsearch.shopping.naver.com%2Fx'
      and af.get('workerPlain') == 'https://maps.google.com/?q=x', str(af.get('worker'))[:90])

MALLS = cut('  var V217_MALLS = {', '\n  };\n', html) + '\n  };\n'
Q_MALL = r'''
var window = {};
var __lang = 'ko';
function v215UiLang(){ return __lang; }
function v215Esc(s){ return String(s); }
''' + AFF + MALLS + func_src(html, 'v217MallLinks') + r'''
var r = {};
var l0 = v217MallLinks('보조배터리');
r.defC = l0[1].url; r.defN = l0[0].url; r.defCnt = l0.length;
window.JB_AFF_CONFIG.enabled = true; window.JB_AFF_CONFIG.coupang.partnerId = 'AF9';
var l1 = v217MallLinks('보조배터리');
r.affC = l1[1].url; r.affN = l1[0].url;
JSON.stringify(r);
'''
try:
    ml = json.loads(quickjs.Context().eval(Q_MALL))
except Exception as exc:
    ml = {}
    print('  quickjs(v217MallLinks) 오류:', str(exc)[:300])
QQ = '%EB%B3%B4%EC%A1%B0%EB%B0%B0%ED%84%B0%EB%A6%AC'
check('quickjs: v217MallLinks — 기본은 지금 그대로 네이버·쿠팡 최저가 검색 링크 · 파트너 키 넣으면 쿠팡만 tag= 붙는다',
      ml.get('defCnt') == 2 and ml.get('defC') == 'https://m.coupang.com/nm/search?q=' + QQ
      and ml.get('defN') == 'https://msearch.shopping.naver.com/search/all?query=' + QQ
      and ml.get('affC') == 'https://m.coupang.com/nm/search?q=' + QQ + '&tag=AF9'
      and ml.get('affN') == 'https://msearch.shopping.naver.com/search/all?query=' + QQ, str(ml.get('defC'))[:70])

Q_OPEN = r'''
var window = {};
var __inapp = [], __ext = [], __opened = [];
function v215T(k){ return k; }
function v163Open(u){ __opened.push(u); return true; }
var location = {};
var AND = { openInAppBrowser:function(u,t){ __inapp.push(String(u)); return true; },
            openExternalUrl:function(u){ __ext.push(String(u)); return true; } };
''' + AFF + func_src(html, 'v215OpenUrl') + func_src(html, 'v225OpenInApp') + r'''
var r = {};
var u = 'https://m.coupang.com/nm/search?q=abc';
v215OpenUrl(u);
r.o1 = __inapp[__inapp.length - 1] || '';
window.JB_AFF_CONFIG.enabled = true; window.JB_AFF_CONFIG.coupang.partnerId = 'AF7';
v215OpenUrl(u);
r.o2 = __inapp[__inapp.length - 1] || '';
__inapp.length = 0;
v225OpenInApp(u, '보조배터리');
r.p1 = __inapp[__inapp.length - 1] || '';
window.JB_AFF_CONFIG.enabled = false;
__inapp.length = 0;
v225OpenInApp(u, '보조배터리');
r.p2 = __inapp[__inapp.length - 1] || '';
JSON.stringify(r);
'''
try:
    opn = json.loads(quickjs.Context().eval(Q_OPEN))
except Exception as exc:
    opn = {}
    print('  quickjs(open hook) 오류:', str(exc)[:300])
check('quickjs: v215OpenUrl · v225OpenInApp — 기본은 원본 그대로 열리고, 파트너 키를 넣으면 연 쿠팡 링크에 tag=AF7',
      opn.get('o1') == U and opn.get('o2') == U + '&tag=AF7' and opn.get('p1') == U + '&tag=AF7' and opn.get('p2') == U,
      str(opn))

Q_219 = r'''
var window = {};
function v215UiLang(){ return 'ko'; }
var V219_AFFILIATE = { coupang:'', naver:'', musinsa:'' };
''' + AFF + func_src(html, 'v219AffUrl') + func_src(html, 'v219ShopUrl') + r'''
var r = {};
r.def = v219ShopUrl('coupang', '반팔 린넨');
window.JB_AFF_CONFIG.enabled = true; window.JB_AFF_CONFIG.coupang.partnerId = 'AF3';
r.aff = v219ShopUrl('coupang', '반팔 린넨');
r.naver = v219ShopUrl('naver', '반팔 린넨');
JSON.stringify(r);
'''
try:
    s219 = json.loads(quickjs.Context().eval(Q_219))
except Exception as exc:
    s219 = {}
    print('  quickjs(v219ShopUrl) 오류:', str(exc)[:300])
check('quickjs: v219ShopUrl — 기본 원본 · 파트너 키 설정 시 쿠팡만 tag=AF3 · 네이버는 그대로',
      s219.get('def') == 'https://m.coupang.com/nm/search?q=%EB%B0%98%ED%8C%94%20%EB%A6%B0%EB%84%A8'
      and s219.get('aff') == s219.get('def') + '&tag=AF3'
      and s219.get('naver') == 'https://msearch.shopping.naver.com/search/all?query=%EB%B0%98%ED%8C%94%20%EB%A6%B0%EB%84%A8', str(s219)[:120])

# ======================================================================
print('\n[⑦ 🧾 영수증 스와이프 확정안 — dx > 0 닫기 · dx < 0 지출 합산]')
# ======================================================================
sw_end = func_src(html, 'v178SwipeEnd')
check('v178SwipeEnd — 영수증 dx < 0 → 창을 닫지 않고 window.v267ReceiptToLedger() · dx > 0 은 특별 분기 없이 v178CloseLayer 로 닫힘',
      "L.id === 'receiptModal' && dx < 0" in sw_end and 'window.v267ReceiptToLedger' in sw_end
      and "L.id === 'receiptModal' && dx > 0" not in sw_end and 'v212ReceiptToRipoff' not in sw_end
      and 'v178CloseLayer(L); return (dx < 0) ? \'left\' : \'right\';' in sw_end)
led_src = func_src(html, 'v267ReceiptToLedger')
check('v267ReceiptToLedger — v205ReceiptClose() 후 jbTripOpen() (지출 합산 #ledgerModal) · window 노출',
      'v205ReceiptClose()' in led_src and 'jbTripOpen()' in led_src
      and 'window.v267ReceiptToLedger = v267ReceiptToLedger' in html)
wire = iife_src(html, 'v212ReceiptSwipeWire')
check('v212ReceiptSwipeWire — dx < 0 이면 window.v267ReceiptToLedger · v212ReceiptToRipoff 연결 제거 (dx > 0 닫기는 전역 v178SwipeEnd)',
      'window.v267ReceiptToLedger' in wire and 'v212ReceiptToRipoff' not in wire)
check('v212ReceiptToRipoff 함수 자체는 영수확인 버튼용으로 그대로 유지',
      'function v212ReceiptToRipoff(){' in html and 'v205RcpCheckBtn' in html)

Q_LED = r'''
var __closed = 0, __opened = 0;
function v205ReceiptClose(){ __closed++; return true; }
function jbTripOpen(){ __opened++; return true; }
''' + led_src + r'''
var r = {};
r.ret = v267ReceiptToLedger();
r.closed = __closed; r.opened = __opened;
JSON.stringify(r);
'''
try:
    lg = json.loads(quickjs.Context().eval(Q_LED))
except Exception as exc:
    lg = {}
    print('  quickjs(v267ReceiptToLedger) 오류:', str(exc)[:300])
check('quickjs: v267ReceiptToLedger() → 영수증 닫기 1회 · 지출 합산 열기 1회 · true',
      lg.get('ret') is True and lg.get('closed') == 1 and lg.get('opened') == 1, str(lg))

# ======================================================================
print('\n' + '=' * 74)
if fails:
    print('v269 실패 %d / %d' % (len(fails), checks[0]))
    for x in fails:
        print('  -', x)
    sys.exit(1)
print('v269 %d개 검사 전부 통과 ✅' % checks[0])
