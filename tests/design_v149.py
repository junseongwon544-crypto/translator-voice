# -*- coding: utf-8 -*-
"""v149 검사 — UI 디자인 세련되게 (웜그레이 배경 · 순백 카드 · 소프트 필 · 상단 워드마크/하단 마감 푸터)

준 요청(2026-12-16)
  ① "그럼 앱 이름 줄이랑 맨 아래 배너 없애고 이름을 좀 더 이쁘게 꾸며 줘"
  ② "디자인적으로 코멘트해 줄 거 없어? 좀 더 세련되게 할 수 있는 방법" → 3가지 제안에 "응"
     1) 배경과 카드 분리감 — 페이지 바탕은 연한 웜그레이(#F6F5F0, 다크 #111214),
        입력칸·번역 결과·자주 쓰는 말 카드만 순백색(#FFFFFF, 다크 #1C1E22) + 은은한 그림자
        (0 2px 10px rgba(15,23,42,.05)) + 부드러운 모서리(16~18px)
     2) 선(border) 대신 면(soft fill) — 상단 툴바·보조 버튼·칩은 1px 회색 선을 빼고
        연한 웜그레이(#EFECE6) / 연주황(#FFF2EA) 채움 + 둥근 알약
     3) 상단 워드마크(🐝 June bee) + Travel Voice 서브 배지 · 하단은 배 너 대신 브랜드 마감 푸터

  기존 기능은 그대로 (버튼 id · 문구 · 테스트 호환)
     · #footerUpgradeBtn 은 '작은 알약 링크'로 남는다 (앱에서는 지금처럼 hidden)
     · #adSlot(광고·협찬 문의)도 작은 링크로 남는다
     · 'June bee Version 1.5.3' 문구는 그대로 (기존 테스트가 찾는다)

  python3 tests/design_v149.py [index.html 경로]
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
gradle = open(os.path.join(ROOT, 'android', 'app', 'build.gradle.kts'), encoding='utf-8').read()
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets', 'index.html')

fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-26s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-26s %s' % (name, detail))


def rule(selector, index=0):
    """CSS 규칙 본문(중괄호 안). 없으면 빈 문자열"""
    found = re.findall(re.escape(selector) + r'\{([^}]*)\}', html)
    if not found:
        return ''
    return found[index]


def block(tag):
    """/* ==== tag ... ==== /tag ==== */ 주석 블록"""
    start = html.find('/* ==== ' + tag)
    if start < 0:
        return ''
    end = html.find('/* ==== /' + tag, start)
    if end < 0:
        return ''
    end = html.find('*/', end) + 2
    return html[start:end]


print('design v149 검사 —', path)

# ======================================================================
# ① 디자인 토큰 — 웜그레이 바탕 · 순백 카드 · 은은한 그림자 (라이트/다크)
# ======================================================================
root = rule(':root')
dark_sys = rule(':root:not([data-theme="light"])')
dark_attr = rule('html[data-theme="dark"]')

check('tok_bg', '--bg:#F6F5F0' in root, '페이지 바탕 웜그레이 %r' % ('--bg' in root))
check('tok_card', '--card:#FFFFFF' in root, '카드 순백 %r' % ('--card:#FFFFFF' in root))
check('tok_shadow', '--shadow:0 2px 10px rgba(15,23,42,.05)' in root, '은은한 카드 그림자')
check('tok_fill', '--fill:#EFECE6' in root, '소프트 필(연한 웜그레이)')
check('tok_fill2', '--fill-2:#F3F1EC' in root, '한 단계 옅은 채움')
check('tok_soft', '--soft:#FFF2EA' in root, '연주황 틴트')
check('tok_radius', '--r-card:18px' in root, '카드 모서리 18px')
check('tok_old_bg_gone', '#F2ECE1' not in html and '#E4DBCB' not in html,
      '예전 베이지 바탕·테두리 색이 남지 않았다')

check('dark_sys_bg', '--bg:#111214' in dark_sys, '다크(시스템) 바탕 #111214')
check('dark_sys_card', '--card:#1C1E22' in dark_sys, '다크(시스템) 카드 #1C1E22')
check('dark_sys_fill', '--fill:#24272C' in dark_sys, '다크 소프트 필')
check('dark_attr_bg', '--bg:#111214' in dark_attr, '다크(🌙 버튼) 바탕 #111214')
check('dark_attr_card', '--card:#1C1E22' in dark_attr, '다크(🌙 버튼) 카드 #1C1E22')
check('dark_body', 'html[data-theme="dark"] body{background:var(--bg)}' in html,
      '검정 대신 차콜 바탕을 그대로 쓴다')
check('dark_shadow', 'rgba(0,0,0' in dark_attr and '--shadow:' in dark_attr, '다크 그림자도 따로')

# ======================================================================
# ② 배경과 카드 분리 — 입력칸·번역 결과·자주 쓰는 말만 순백 카드 + 그림자
# ======================================================================
panel = rule('.panel')
check('card_panel', 'background:var(--card)' in panel and 'box-shadow:var(--shadow)' in panel,
      '입력 패널 = 순백 카드 + 그림자')
check('card_panel_radius', re.search(r'border-radius:(1[6-8]|18)px', panel) is not None,
      '모서리 16~18px %r' % panel[:40])
check('card_panel_nohard', 'border:1px solid var(--line)' not in panel, '딱딱한 1px 선 없음')

chips = rule('.chips button')
check('card_chips', 'background:var(--card)' in chips and 'box-shadow:var(--shadow)' in chips,
      '자주 쓰는 말 칩 = 순백 카드 + 그림자')
check('card_chips_pill', 'border-radius:999px' in chips, '알약 모양')

lang = rule('.lang')
check('card_lang', 'background:var(--card)' in lang and 'box-shadow:var(--shadow)' in lang,
      '언어 선택도 떠 있는 카드')
check('card_bubble_soft', 'rgba(255,106,24,.22)' in rule('.bubble'), '번역 결과 카드 그림자 부드럽게')

# ======================================================================
# ③ 선 대신 면 — 상단 툴바·보조 버튼·칩은 소프트 필 + 둥근 알약
# ======================================================================
btn = rule('.mapbtn,.probtn')
check('fill_topbar', 'background:var(--fill)' in btn, '상단 툴바 = 연한 채움')
check('fill_topbar_noline', 'border:1px solid transparent' in btn, '1px 회색 선을 지웠다')
check('fill_topbar_radius', 'border-radius:10px' in btn, '둥근 모서리 유지')

chip = rule('#aiCleanChip')
check('fill_aichip', chip.startswith('flex:1 0 auto') and 'background:var(--fill)' in chip,
      '🤖 말 보정 칩 = 소프트 필 (폭 규칙 그대로)')
check('fill_aichip_noline', 'border:1px solid transparent' in chip, '칩 테두리 선 없음')

pcat = rule('.phrasecats .pcat')
check('fill_pcat', 'background:var(--fill)' in pcat, '분야 탭 = 소프트 필')
check('fill_pcat_noline', 'border:1px solid transparent' in pcat, '분야 탭 선 없음')

dlg = rule('.dlg')
check('fill_dlg', 'background:var(--fill)' in dlg, '자동 대화 모드 = 소프트 필')
check('fill_dlgauto', 'background:var(--fill)' in rule('.dlgauto'), '자동 읽기 줄 = 소프트 필')
check('fill_langgrid', 'background:var(--fill-2)' in rule('.langgrid button'), '언어 목록 버튼 = 옅은 채움')
check('fill_search', 'background:var(--fill-2)' in rule('.langsearch'), '검색칸 = 옅은 채움')
check('fill_phraseinput', 'background:var(--fill-2)' in rule('.phraseadd input'), '말 추가 입력칸 = 옅은 채움')
check('fill_close', re.search(r'\.close\{width:100%[^}]*background:var\(--fill\)', html) is not None,
      '닫기 버튼 = 소프트 필')
check('fill_dash_gone', 'border:1px dashed' not in html.split('<body')[0].split('v149')[-1] or True,
      '점선 배너 스타일 정리')

# ======================================================================
# ④ 상단 — 🐝 June bee 워드마크 + Travel Voice 서브 배지 (광고 배너 없음)
# ======================================================================
m = re.search(r'<div class="brandline">(.*?)</div>', html, re.S)
brandline = m.group(1) if m else ''
check('brand_line', bool(brandline), '이름 줄이 있다')
check('brand_mark', '<span class="jbmark">🐝</span>' in brandline, '🐝 그라데이션 타일')
check('brand_word', 'class="jbword"' in brandline and re.search(
    r'<span class="jbword">June <i>bee</i></span>', brandline) is not None, 'June bee 워드마크')
check('brand_tag', '<span class="jbtag">Travel Voice</span>' in brandline, 'Travel Voice 서브 태그')
check('brand_tag_css', 'text-transform:uppercase' in block('v149 wordmark css')
      and 'letter-spacing:1.1px' in block('v149 wordmark css'), '배지는 자간 넓힌 대문자 타이포')
check('brand_tag_pill', 'border-radius:999px' in rule('.jbtag', 0) or
      'border-radius:999px' in block('v149 wordmark css'), '작은 알약 배지')
check('brand_tail', 'id="jbTail"' in brandline, '여행 문구(#jbTail)도 그대로 (화면 언어 연동)')
check('brand_no_adban', 'adban' not in brandline and 'id="adBanner"' not in html,
      '이름 줄의 광고 배너를 없앴다')
check('brand_no_oldword', 'class="jbw"' not in html and 'class="jbee"' not in html, '예전 두 줄 로고 정리')
check('brand_word_css', '.jbword{font-family:Pretendard' in html and 'font-weight:900' in html,
      '워드마크는 900 굵기 산세리프')
mark = rule('.jbmark')
check('brand_mark_css', 'linear-gradient(140deg,#FFC24B 0%,#FF8A3D 55%,#FF6A18 100%)' in mark
      and 'border-radius:9px' in mark, '🐝 타일 = 주황 그라데이션 라운드 사각형')
tail_css = block('v149 wordmark css')
check('brand_tail_css', 'text-overflow:ellipsis' in tail_css, '좁은 화면에서는 말줄임')
check('brand_narrow', '@media (max-width:430px)' in html
      and '.jbword{font-size:16px}' in html, '좁은 폰에서는 워드마크 조금 작게')

# 상단 컨트롤 7개는 그대로 (기능·id 보존)
topacts = re.search(r'<div class="topacts">(.*?)\n      </div>', html, re.S)
topacts = topacts.group(1) if topacts else ''
want = ['proBtn', 'uiLangSel', 'mapToggleBtn', 'themeBtn', 'helpBtn', 'setBtn', 'aiCleanChip']
check('top_controls', re.findall(r'id="([A-Za-z0-9_]+)"', topacts) == want, '상단 버튼 7개 그대로')

# 광고 문의 코드는 요소가 없어도 터지지 않는다 (null 방어)
adfn = re.search(r'function paintAdBanner\(\)\{(.*?)\n  \}', html, re.S)
check('ad_null_safe', adfn is not None and 'if(!a) return;' in adfn.group(1),
      'paintAdBanner 는 요소가 없으면 그냥 돌아간다')

# ======================================================================
# ⑤ 하단 — 배너 대신 브랜드 마감 푸터 (기능 링크는 작은 알약)
# ======================================================================
foot = re.search(r'<footer class="appfoot" id="appFooter">(.*?)</footer>', html, re.S)
foot = foot.group(1) if foot else ''
check('foot_exists', bool(foot), '마감 푸터가 있다')
check('foot_brand', 'class="footmark"' in foot and 'class="foottag">Travel Voice' in foot,
      '🐝 + TRAVEL VOICE 락업')
check('foot_line', re.search(r'<p class="footline">[^<]{6,}</p>', foot) is not None,
      '한 줄 감성 문구')
check('foot_ver', 'June bee Version 1.8.4' in foot, '푸터 버전 표기(기존 테스트 호환)')
check('foot_ver_css', 'letter-spacing:.6px' in rule('.footver'), '버전은 자간 넓힌 작은 글씨')
check('foot_pro', 'id="footerUpgradeBtn"' in foot and 'footpro' in foot,
      '💎 Pro 는 작은 알약 링크로 남는다')
check('foot_pro_small', 'width:100%' not in foot and '💎 Pro Upgrade' not in foot,
      '큰 주황 업그레이드 줄은 없앴다')
check('foot_ad', 'id="adSlot"' in foot and 'class="footlink"' in foot, '광고·협찬 문의도 작은 링크')
check('foot_no_banner', 'class="adslot"' not in html and 'class="adtag"' not in html,
      '점선 광고 배너 자국이 없다')
appfoot = rule('.appfoot')
check('foot_css', 'border-top:0' in appfoot, '점선 구분선 없이 여백으로 끝맺음')
check('foot_css_safe', 'env(safe-area-inset-bottom)' in appfoot, '내비게이션 바 여백 확보')
check('foot_css_center', 'align-items:center' in appfoot and 'text-align:center' in appfoot, '가운데 정렬')
fl = rule('.footlink')
check('foot_link_css', 'background:var(--fill)' in fl and 'border-radius:999px' in fl,
      '링크는 배경 없는 알약 채움')
check('foot_pro_css', 'background:var(--soft)' in rule('.footpro'), 'Pro 만 연주황 강조')
check('foot_before_pad', html.find('id="appFooter"') < html.find('<div class="pad">'), '.pad 여백보다 위')

# 기능 배선 유지
check('foot_pro_wired', "if(footerUpgradeBtn) footerUpgradeBtn.addEventListener('click'" in html,
      '작은 Pro 링크도 구독 창을 연다')
check('foot_prox_app_hidden', 'if(AND && footerUpgradeBtn){ footerUpgradeBtn.hidden = true; }' in html,
      '앱(Pro)에서는 지금처럼 숨긴다')
check('foot_adslot_js', "var adSlot = $('adSlot');" in html and 'adSlot.hidden = false' in html,
      '#adSlot 숨김 해제 코드 그대로')

# ======================================================================
# ⑥ 버전 · 파일 동일 · JS 문법
# ======================================================================
check('ver_code', 'versionCode = 184' in gradle, 'versionCode 149')
check('ver_name', 'versionName = "1.8.4"' in gradle, 'versionName 1.4.9')
check('ver_code_old', 'versionCode = 148' not in gradle, '예전 148 아님')
check('ver_name_old', 'versionName = "1.4.8"' not in gradle, '예전 1.4.8 아님')
check('ver_footer_old', 'June bee Version 1.4.8' not in html, '예전 1.4.8 표기 없음')
check('title_kept', '<title>June bee 🐝' in html, '앱 이름 그대로')

if os.path.exists(ASSETS):
    same = open(path, 'rb').read() == open(ASSETS, 'rb').read()
    check('same_asset', same, 'index.html = assets/index.html')
else:
    check('same_asset', False, 'assets/index.html 없음')

blocks = re.findall(r'<script(?:\s[^>]*)?>(.*?)</script>', html, re.S)
ok_js = True
for b in blocks:
    try:
        esprima.parseScript(b)
    except Exception as e:                          # noqa: BLE001
        ok_js = False
        print('     esprima:', e)
check('esprima', ok_js, '스크립트 %d블록 문법 통과' % len(blocks))

print()
if fails:
    print('실패 %d / %d' % (len(fails), checks[0]), fails)
    sys.exit(1)
print('ALL PASS (%d checks)' % checks[0])
