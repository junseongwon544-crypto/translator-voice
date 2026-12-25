# -*- coding: utf-8 -*-
"""v282 검사 — 🫧 쪽지·팝업·시트 카드 반투명 유리 배경 + 🐝 노란 꿀벌 PRO 배지 겹침 수정

  ① 버전 284 / 1.0.155 · 최상단 v283 공지 7개 국어 · esprima · assets 바이트 일치
  ② v282 CSS 블록 — 밝은/다크 유리 배경(rgba + backdrop-filter blur(16px)) · 밝은 테두리 · 그림자
     · 대상 쪽지·팝업·시트 카드 셀렉터 전수(procard·mbox·sheet-body·p169sheetcard·v223promptcard·
       v220PinCard·v221EarCard·v245SheetCard·v256BookCard·v256EditCard·v261DetailCard·v261SavedCard·
       v265FirstCard·v269PickerCard·v271Card·v274BgCtxMenu·v279VerdictCard·v281HubCard)
     · 전체화면 페이지(#aiModal .procard · #v276CommModal .procard · #v265CallModal .v265cCard)는 투명 유지
  ③ 스크린샷의 노란 꿀벌 PRO 배지는 WebView DOM 이 아니라 Android 파이썬 오버레이(FloatingBubbleService,
     54dp 노란 원 + 🐝 + PRO · TYPE_APPLICATION_OVERLAY)임을 확인
  ④ v282 수정 — 앱이 앞에 있으면(onResume) 배지 숨김 · 다른 앱으로 나가면(onPause) 다시 표시
     (appInForeground · notifyAppForeground · showBubbleView/hideBubbleView · applyVisibility)
  ⑤ DOM 헤더의 🐝 PRO 버튼(#v178FloatBtn)은 position:static!important 로 겹침 원인이 아님을 확인

  python3 tests/v282_translucent_cards_and_pro_badge.py
"""
import os
import re
import sys

import esprima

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
PKG = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice')


def kt(name):
    p = os.path.join(PKG, name)
    return open(p, encoding='utf-8').read() if os.path.exists(p) else ''


FLOAT_KT = kt('FloatingBubbleService.kt')
MAIN_KT = kt('MainActivity.kt')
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


print('[① 버전 284 / 1.0.155 · 최상단 v283 공지 7개 국어 · 문법 · assets]')
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 355 · versionName 1.0.155',
      vc is not None and int(vc.group(1)) == 355 and vn is not None and vn.group(1) == '1.0.155',
      (vc.group(1) if vc else '') + ' / ' + (vn.group(1) if vn else ''))
check('1.0.155 정확히 9군데 (푸터·여행비서·appVersion 7) · 1.0.82 잔존 0 · 버전 폴백/상수 분리',
      html.count('1.0.155') == 9 and html.count('1.0.82') == 0
      and "ver = '1.0.' + '155'" in html and "var V265_VERSION = '1.0.' + '155', V265_VERSION_CODE = 355;" in html,
      str(html.count('1.0.155')))
cards = re.findall(r'✨ June bee v282 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v282 공지 7개 국어 · 비한국어 한글 0건 · 한국어에 반투명·유리·쪽지·팝업·PRO 배지·다크 모드 안내',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)]
      and all(k in cards[0] for k in ['반투명', '유리', '쪽지', '팝업', 'PRO', '배지', '다크 모드']),
      str(len(cards)))
check('v283 공지가 각 언어 맨 위 · 그 아래 v282·v281·v280 카드 그대로 7개 국어 · 순서 v283 < v282 < v281 < v280',
      all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v355 " % lg) in html for lg in LANGS[1:])
      and "noticeBody:{ko:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v355 업데이트" in html
      and html.count('🍽️ June bee v285 ') == 7 and html.count('✨ June bee v282 ') == 7
      and html.count('✨ June bee v281 ') == 7 and html.count('✨ June bee v280 업데이트') == 7
      and html.find('🍽️ June bee v285 ') < html.find('✨ June bee v282 ') < html.find('✨ June bee v281 ')
      < html.find('✨ June bee v280 업데이트'))
blocks_js = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js, err = True, ''
for bi, b in enumerate(blocks_js):
    try:
        esprima.parseScript(b)
    except Exception as e:  # noqa: BLE001
        ok_js = False
        err = 'block %d: %s' % (bi, str(e)[:140])
        break
check('esprima — 모든 <script> 문법 통과 (%d블록)' % len(blocks_js), ok_js, err)
if os.path.exists(ASSETS):
    check('index.html == android/app/src/main/assets/index.html 바이트 일치',
          open(ASSETS, 'rb').read() == open(path, 'rb').read())
else:
    check('android/app/src/main/assets/index.html 존재', False, '없음')

print('\n[② v282 CSS — 쪽지·팝업·시트 카드 반투명 유리 배경]')
V282 = cut('  /* ==== v282 ', '  /* ==== /v282 ==== */', html)
check('v282 CSS 블록 존재 · 기존 #v281HubCard 정의 뒤에 붙어 순서로 덮는다',
      len(V282) > 1500 and html.find('  /* ==== v282 ') > html.find('#v281HubCard{'), str(len(V282)))
check('밝은 모드 유리 — --v282-glass-bg rgba(255,255,255,.62) (v327 반투명 복원) · 테두리 rgba(255,255,255,.55) · 그림자',
      '--v282-glass-bg:rgba(255,255,255,.62);' in V282
      and '--v282-glass-border:rgba(255,255,255,.55);' in V282
      and '--v282-glass-shadow:0 20px 50px rgba(15,23,42,.20)' in V282)
check('다크 모드 유리 — html[data-theme="dark"] 와 prefers-color-scheme:dark 둘 다 rgba(24,26,34,.66) · 테두리 rgba(255,255,255,.14)',
      V282.count('rgba(24,26,34,.66)') >= 2 and V282.count('rgba(255,255,255,.14)') >= 2
      and 'html[data-theme="dark"]{' in V282 and '@media (prefers-color-scheme:dark){' in V282
      and ':root:not([data-theme="light"]){' in V282)
check('유리 효과 — -webkit-backdrop-filter:blur(10px) · backdrop-filter:blur(10px) · background:var(--v282-glass-bg)',
      V282.count('-webkit-backdrop-filter:blur(10px)') >= 1 and V282.count('backdrop-filter:blur(10px)') >= 1
      and V282.count('background:var(--v282-glass-bg)') >= 3
      and 'border:1px solid var(--v282-glass-border)' in V282)
check('대상 쪽지·팝업·시트 카드 셀렉터 전수 (18종)',
      all(sel in V282 for sel in [
          '.procard,', '.mbox,', '.sheet-body,', '.p169sheetcard,', '.v223promptcard,',
          '#v220PinCard,', '#v221EarCard,', '#v245SheetCard,', '#v256BookCard,', '#v256EditCard,',
          '#v261DetailCard,', '#v261SavedCard,', '#v265FirstCard,', '#v269PickerCard,',
          '.v271Card,', '#v274BgCtxMenu,', '#v279VerdictCard,', '#v281HubCard{']))
check('다크 테마 고정 배경 3종(#v279VerdictCard · #v274BgCtxMenu · #v281HubCard)도 같은 세기로 유리 덮어쓰기',
      all(('html[data-theme="dark"] %s' % s) in V282 for s in ['#v279VerdictCard,', '#v274BgCtxMenu,', '#v281HubCard{'])
      and all((':root:not([data-theme="light"]) %s' % s) in V282 for s in ['#v279VerdictCard,', '#v274BgCtxMenu,', '#v281HubCard{']))
check('v282 블록에 background !important 없음 — 기존 전체화면 투명 배경을 덮지 않는다', '!important' not in V282)
check('전체화면 투명 배경 유지 — #aiModal .procard · #v276CommModal .procard · #v265CallModal .v265cCard',
      '#aiModal .procard{background:transparent;box-shadow:none}' in html
      and 'html[data-theme="dark"] #aiModal .procard{background:transparent}' in html
      and 'html[data-theme="dark"] #v276CommModal .procard{background:transparent}' in html
      and re.search(r'#v265CallModal \.v265cCard\{[^}]*background:transparent', html) is not None)
check('여행 사진 일기 카드(#v265DiaryCard)가 .procard 를 쓴다 — v282 유리 적용 대상',
      '<div class="procard v265dCard" id="v265DiaryCard"' in html
      and '<div class="procard v265bgCard" id="v265BgCard"' in html)
check('전체화면 뷰어/사진 무대(#photobox · #v171Viewer) 배경은 건드리지 않는다',
      '.photobox{position:fixed;inset:0;z-index:950;margin:0;border:0;border-radius:0;overflow:hidden;background:#000' in html
      and '#v171Viewer{position:fixed;inset:0;width:100vw;height:100vh;height:100dvh;z-index:1700;display:flex;flex-direction:column;background:#05070c' in html)

print('\n[③ 스크린샷의 노란 꿀벌 PRO 배지 — 실제 원인은 Android 오버레이(FloatingBubbleService)]')
check('FloatingBubbleService — 54dp 노란 원 + 🐝 + PRO 배지 · TYPE_APPLICATION_OVERLAY (DOM 셀렉터/z-index 아님)',
      'val size = dp(54)' in FLOAT_KT and 'text = "🐝"' in FLOAT_KT and 'text = "PRO"' in FLOAT_KT
      and 'Color.parseColor("#FFD43B")' in FLOAT_KT and 'Color.parseColor("#E8622A")' in FLOAT_KT
      and 'WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY' in FLOAT_KT)
check('DOM 헤더의 🐝 PRO 토글(#v178FloatBtn)은 position:static!important · z-index:auto!important 라 겹침 원인이 아니다',
      '#v178FloatBtn{flex:0 0 auto;position:static!important;top:auto!important;left:auto!important;' in html
      and 'z-index:auto!important' in html)

print('\n[④ v282 수정 — 앱 앞에 있을 때 숨김 · 다른 앱으로 나가면 다시 표시]')
check('FloatingBubbleService — appInForeground · serviceRef · notifyAppForeground(ctx, foreground)',
      'var appInForeground: Boolean = false' in FLOAT_KT
      and 'private var serviceRef: FloatingBubbleService? = null' in FLOAT_KT
      and 'fun notifyAppForeground(ctx: Context, foreground: Boolean)' in FLOAT_KT
      and 'svc.mainHandler.post { svc.applyVisibility() }' in FLOAT_KT)
check('FloatingBubbleService — applyVisibility · showBubbleView · hideBubbleView · bubbleVisible',
      all(x in FLOAT_KT for x in [
          'private fun applyVisibility()', 'if (appInForeground) hideBubbleView() else showBubbleView()',
          'private fun showBubbleView()', 'private fun hideBubbleView()', 'private var bubbleVisible = false',
          'if (bubbleVisible) return', 'wm?.addView(root, p)', 'wm?.removeView(root)']))
check('createBubble 는 wm!!.addView 를 직접 부르지 않고 applyVisibility() 로 표시 여부를 정한다',
      'wm!!.addView(root, p)' not in FLOAT_KT and 'bubble = root' in FLOAT_KT
      and FLOAT_KT.find('root.setOnTouchListener { _, ev -> onBubbleTouch(ev) }')
      < FLOAT_KT.find('applyVisibility()', FLOAT_KT.find('private fun createBubble()'))
      < FLOAT_KT.find('private fun showBubbleView()'))
check('onDestroy 는 serviceRef 를 비우고 · removeViews 는 bubbleVisible 일 때만 removeView(중복 제거 예외 방지)',
      'if (serviceRef === this) serviceRef = null' in FLOAT_KT
      and 'if (bubbleVisible && bubble != null) wm?.removeView(bubble)' in FLOAT_KT)
resume_body = MAIN_KT[MAIN_KT.find('override fun onResume() {'):MAIN_KT.find('override fun onPause() {')]
pause_body = MAIN_KT[MAIN_KT.find('override fun onPause() {'):MAIN_KT.find('override fun onDestroy() {')]
check('MainActivity.onResume — notifyAppForeground(this, true) 를 syncFloatingBubble() 보다 먼저 호출',
      'FloatingBubbleService.notifyAppForeground(this, true)' in resume_body
      and resume_body.find('FloatingBubbleService.notifyAppForeground(this, true)')
      < resume_body.find('syncFloatingBubble()'))
check('MainActivity.onPause — notifyAppForeground(this, false) 로 다른 앱 위에서 다시 보여 준다',
      'FloatingBubbleService.notifyAppForeground(this, false)' in pause_body)
check('MainActivity — setFloatingBubbleEnabled(true) 가 앱 앞에서 서비스를 새로 켜도 appInForeground 로 숨은 채 시작',
      'FloatingBubbleService.start(this@MainActivity)' in MAIN_KT
      and 'appInForeground = foreground' in FLOAT_KT)

print('\n' + ('=' * 70))
if fails:
    print('v282 실패 %d / %d:' % (len(fails), checks[0]))
    for f in fails:
        print('  -', f)
    sys.exit(1)
print('v282 %d개 검사 전부 통과 ✅' % checks[0])
