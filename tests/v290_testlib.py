# -*- coding: utf-8 -*-
"""v290 테스트 헬퍼 — index.html 분리(v290) 이전 모습으로 되돌려 준다.

v290 에서 6.1MB index.html 을 줄이려고 일부 큰 데이터·비-첫화면 모듈을
modules/*.js 로 분리했다(부팅 필수 사전 2종은 <script src>, 나머지는
열 때 지연 로딩). 기존 테스트(v205~v289)는 분리 전 index.html 구조를
그대로 검사하므로, 이 헬퍼가 html 문자열 안에서

  ① <script src="modules/NAME.js"></script>
       → 실제 내용은 아래 ② 마커 자리로 옮기고 태그는 지운다
  ② /* ==== JB290_SPLICED:MODULE#N ==== */
       → modules/MODULE.js 를 '  /* ==== JB290_PART ==== */' 로 나눈 N번째 조각으로 치환
         (jb215-data 처럼 한 모듈이 원래 index 안 여러 군데에 흩어져 있던 경우)
  ③ <script type="text/plain" data-jb290-src="modules/NAME.js"></script>
       → <script>모듈 내용</script> (지연 로딩 모듈 자리)

를 해 준다. 그래서 테스트가 보는 html 은 v289 분리 전과 같은 위치·구조가 된다.
"""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
MOD_DIR = os.path.join(os.path.dirname(HERE), 'modules')
PART_SEP = '\n  /* ==== JB290_PART ==== */\n'


def _read(name):
    fp = os.path.join(MOD_DIR, name)
    return open(fp, encoding='utf-8').read()


def module_files():
    if not os.path.isdir(MOD_DIR):
        return []
    return sorted(os.path.join(MOD_DIR, f) for f in os.listdir(MOD_DIR) if f.endswith('.js'))


def inline_modules(html):
    if not os.path.isdir(MOD_DIR):
        return html

    # ① 부팅용 외부 <script src="modules/..."> 태그 — 내용은 ② 마커 자리로 들어간다
    html = re.sub(r'<script src="modules/[A-Za-z0-9_.-]+\.js"></script>\n?', '', html)

    # ② 지연 로딩 자리 (<script type="text/plain" data-jb290-src=...>) → 인라인 <script>
    def fill_ph(m):
        name = m.group(1)
        try:
            content = _read(name).rstrip('\n')
        except Exception:
            return m.group(0)
        return '<script>\n' + content + '\n</script>'

    html = re.sub(
        r'<script type="text/plain" data-jb290-src="modules/([A-Za-z0-9_.-]+\.js)"></script>',
        fill_ph, html)

    # ③ JB290_SPLICED 마커 → 모듈 조각
    cache = {}

    def fill_marker(m):
        mod, idx = m.group(1), int(m.group(2))
        if mod not in cache:
            try:
                cache[mod] = _read(mod + '.js').split(PART_SEP)
            except Exception:
                cache[mod] = []
        parts = cache[mod]
        if 0 <= idx < len(parts):
            return parts[idx].rstrip('\n')
        return ''

    html = re.sub(
        r'[ \t]*/\* ==== JB290_SPLICED:([A-Za-z0-9_-]+)#(\d+) ==== \*/',
        fill_marker, html)
    return html
