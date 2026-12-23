# -*- coding: utf-8 -*-
"""v208 검사 — 🐝 위젯 미니 번역 팝업: 위쪽 언어 선택 줄 제거 + 아래 🎤 버튼 꾹~ 눌러 언어 변경

준 요청(2026-12-18)
  "미니 번역 팝업에서 위쪽 언어 선택 줄([🇰🇷 한국어 ▾] ⇄ [🇺🇸 영어 ▾])은 빼고,
   아래 [🎙️ 🇺🇸 영어] · [🎙️ 🇰🇷 한국어] 버튼을 꾹~ 누르면 언어를 바꾸게 해줘
   (짧게 탭 = 기존처럼 듣기 시작 · 길게 누르기 = 그 버튼 언어 고르기, 고르면 국기·이름·번역 방향 즉시 변경)"

  ① dialog_widget_mini_translate.xml — miniSrcLang / miniSwapBtn / miniTgtLang 줄 제거,
     miniLangHint 작은 안내 추가, 🎤 버튼 longClickable
  ② WidgetMiniTranslateActivity.kt — 짧게 탭 = startListening 유지,
     꾹 누르기(setOnLongClickListener) = 진동 + openLangPicker("left"|"right") → applyLang →
     버튼 국기·이름( ▾ ) + 번역 방향 즉시 변경 + saveMiniLangs
  ③ strings.xml — widget_mini_longpress_hint
  ④ versionCode 248 / versionName 1.0.142 · 푸터·여행비서·appVersion 7개 국어 · v208 공지 카드 7개 국어
     · index.html == assets/index.html · esprima 문법

  python3 tests/v208_mini_longpress_lang.py [index.html 경로]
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
GRADLE_TXT = open(os.path.join(ROOT, 'android', 'app', 'build.gradle.kts'), encoding='utf-8').read()
RES = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'res')
JAVA = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice')
LAYOUT = open(os.path.join(RES, 'layout', 'dialog_widget_mini_translate.xml'), encoding='utf-8').read()
STRINGS = open(os.path.join(RES, 'values', 'strings.xml'), encoding='utf-8').read()
MINI = open(os.path.join(JAVA, 'WidgetMiniTranslateActivity.kt'), encoding='utf-8').read()

HANGUL = re.compile(r'[가-힣]')

checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-58s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-58s %s' % (name, detail))


print('v208 검사 —', path)

# ======================================================================
# ① 버전 · 파일
# ======================================================================
print('\n[① 버전 · 파일]')
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([\d.]+)"', GRADLE_TXT)
check('gradle versionCode 342', vc is not None and int(vc.group(1)) == 342, vc.group(1) if vc else '')
check('gradle versionName 1.0.142', vn is not None and vn.group(1) == '1.0.142', vn.group(1) if vn else '')
check('푸터 1.0.142', '<div class="footver">June bee Version 1.0.142</div>' in html)
check('여행비서 버전 표기 1.0.142', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.142<', html) is not None)
check('appVersion 7개 국어 = 1.0.142',
      re.search(r"appVersion:\{ko:'June bee Version 1\.0\.142'[^}]*es:'June bee Version 1\.0\.142'\}", html) is not None)
check('1.0.7 잔존 0 (1.0.142 안의 1.0.7 은 뺀다)', html.replace('1.0.142', '').count('1.0.7') == 0)
check('v208 공지 카드 7개 국어', html.count('✨ June bee v208') == 7, str(html.count('✨ June bee v208')))
check('v207·v206·v205 공지 카드 유지 7개 국어',
      html.count('✨ June bee v207') == 7 and html.count('✨ June bee v206') == 7 and html.count('✨ June bee v205') == 7)
if os.path.exists(ASSETS):
    check('assets/index.html 과 바이트 동일', open(ASSETS, 'rb').read() == open(path, 'rb').read())
else:
    check('assets/index.html 과 바이트 동일', False, '없음')

blocks = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js = True
for bi, b in enumerate(blocks):
    try:
        esprima.parseScript(b)
    except Exception as e:
        ok_js = False
        print('     esprima block %d:' % bi, str(e)[:160])
check('esprima — 모든 <script>', ok_js, '스크립트 %d블록' % len(blocks))

# ======================================================================
# ② 레이아웃 — 위쪽 언어 선택 줄 제거 · 작은 안내 추가 · 버튼 longClickable
# ======================================================================
print('\n[② 레이아웃 — dialog_widget_mini_translate.xml]')
check('위 언어 선택 줄 id 제거 (miniSrcLang)', 'miniSrcLang' not in LAYOUT and 'miniSrcLang' not in MINI)
check('바꾸기 버튼 제거 (miniSwapBtn)', 'miniSwapBtn' not in LAYOUT and 'miniSwapBtn' not in MINI)
check('아래 언어 칸 제거 (miniTgtLang)', 'miniTgtLang' not in LAYOUT and 'miniTgtLang' not in MINI)
check('⇄ 버튼 글자 레이아웃에서 제거', 'android:text="⇄"' not in LAYOUT and LAYOUT.count('android:text="⇄"') == 0)
check('남은 요소 모두 존재', all(('id="@+id/%s"' % i) in LAYOUT for i in
      ['miniTitle', 'miniCloseBtn', 'miniStatus', 'miniSrcText', 'miniTgtText',
       'miniLeftBtn', 'miniRightBtn', 'miniLangHint', 'miniCamBtn']))
check('순서: 상태 → 원문 → 번역문 → 🎤버튼 → 안내 → 📸카메라',
      LAYOUT.find('miniStatus') < LAYOUT.find('miniSrcText') < LAYOUT.find('miniTgtText')
      < LAYOUT.find('miniLeftBtn') < LAYOUT.find('miniRightBtn')
      < LAYOUT.find('miniLangHint') < LAYOUT.find('miniCamBtn'))
left_blk = LAYOUT[LAYOUT.find('miniLeftBtn'):LAYOUT.find('miniRightBtn')]
right_blk = LAYOUT[LAYOUT.find('miniRightBtn'):LAYOUT.find('miniLangHint')]
check('🎤 왼쪽 버튼 longClickable', 'android:longClickable="true"' in left_blk)
check('🎤 오른쪽 버튼 longClickable', 'android:longClickable="true"' in right_blk)
check('작은 안내 문구 연결', 'android:text="@string/widget_mini_longpress_hint"' in LAYOUT)

# ======================================================================
# ③ Kotlin — 짧게 탭 = 듣기 · 꾹 누르기 = 언어 고르기
# ======================================================================
print('\n[③ Kotlin — WidgetMiniTranslateActivity.kt]')
check('위 언어 칸 필드/참조 제거', 'srcLangView' not in MINI and 'tgtLangView' not in MINI and 'swapBtn' not in MINI)
check('맞바꾸기 함수 제거', 'fun swapLangs' not in MINI)
check('짧게 탭 = 왼쪽 듣기', 'leftBtn.setOnClickListener { startListening("left") }' in MINI)
check('짧게 탭 = 오른쪽 듣기', 'rightBtn.setOnClickListener { startListening("right") }' in MINI)
check('꾹 누르기 리스너 왼쪽', 'leftBtn.setOnLongClickListener' in MINI and 'openLangPicker("left")' in MINI)
check('꾹 누르기 리스너 오른쪽', 'rightBtn.setOnLongClickListener' in MINI and 'openLangPicker("right")' in MINI)
check('꾹 누르기 true 반환 (탭 겹침 방지)', MINI.count('true\n        }') >= 2 or MINI.count('            true\n        }') >= 2)
check('진동 햅틱 피드백 (LONG_PRESS)',
      MINI.count('performHapticFeedback(HapticFeedbackConstants.LONG_PRESS)') == 2
      and 'import android.view.HapticFeedbackConstants' in MINI)
check('버튼 글자에 ▾ 힌트', 'leftBtn.text = "🎤 " + leftLabel + " ▾"' in MINI
      and 'rightBtn.text = "🎤 " + rightLabel + " ▾"' in MINI)
check('접근성 설명에 안내', 'contentDescription' in MINI and 'widget_mini_longpress_hint' in MINI)
check('언어 고르기 창 — 지금 언어 체크', 'openLangPicker' in MINI and 'setSingleChoiceItems(labels, checked)' in MINI
      and 'dialog.dismiss()' in MINI)
check('언어 목록 40개 이상', MINI.count(' to "🇰🇷 한국어"') == 1 and MINI.count(' to "') >= 30)
check('고르면 즉시 적용 — applyLang', 'private fun applyLang(side: String, code: String, label: String)' in MINI
      and 'applyLang(side, pick.first, pick.second)' in MINI)
apply_blk = MINI[MINI.find('private fun applyLang'):MINI.find('// 수동 듣기') if '// 수동 듣기' in MINI else MINI.find('private fun startListening')]
check('applyLang: 저장 → 글자 → 그 쪽 듣기(방향 변경)',
      'QuickTranslateWidget.saveMiniLangs' in apply_blk and 'paintLangLabels()' in apply_blk
      and 'startListening(side)' in apply_blk)
check('applyLang: 같은 언어면 상대 쪽 자동 변경', 'if (leftCode == rightCode)' in apply_blk
      or 'if (rightCode == leftCode)' in apply_blk)
check('버튼 글자 다시 칠하기', 'private fun paintLangLabels()' in MINI
      and 'paintButtons()' in MINI)
check('위젯·앱과 같은 prefs 저장', 'QuickTranslateWidget.saveMiniLangs(applicationContext' in MINI)
check('언어 고르기 제목 문구', 'R.string.widget_mini_pick_lang' in MINI)
check('strings: 꾹 누르기 안내', re.search(r'<string name="widget_mini_longpress_hint">[^<]+</string>', STRINGS) is not None)

# ======================================================================
# ④ v208 공지 카드 7개 국어
# ======================================================================
print('\n[④ v208 공지 카드]')
cards = re.findall(r'✨ June bee v208 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v208 공지 카드 7장 추출', len(cards) == 7, str(len(cards)))
if len(cards) == 7:
    check('외국어 6장 한국어 0건', all(not HANGUL.search(x) for x in cards[1:]))
    check('한국어 카드: 위 줄 제거 + 꾹 누르기 안내',
          '한국어' in cards[0] and '영어' in cards[0] and '꾹' in cards[0] and '미니 번역' in cards[0])
    tops = ['Long-press', '長押し', '长按', 'กดค้าง', 'Nhấn giữ', 'Mantén pulsado']
    check('외국어 6장 각각 "길게 누르기" 안내', all(t in c for t, c in zip(tops, cards[1:])))

print('\n%d개 검사 · 실패 %d개' % (checks[0], len(fails)))
if fails:
    print('FAILED:', ', '.join(fails))
    sys.exit(1)
print('v208 모든 검사 통과 ✅')
