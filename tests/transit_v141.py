# -*- coding: utf-8 -*-
"""v141 검사 — 🚆 오른쪽 힌트·오른쪽→왼쪽 스와이프 = 나라별 교통·예약(#transitModal).

준 요청(2026-12-15, v140 앱을 써 본 뒤)
  · "AI 불러내는 오른쪽 버튼 다른 좋은 기능 넣을 거 없을까? 아래 AI 비서랑 겹쳐서 그닥 없어도
     괜찮을 것 같은데"
  · "주요 관광 나라 아이콘 띄워 두고 들어가면 교통수단 예약할 수 있는 사이트 링크 걸어 두면 어떨까?"
  · "응 변경해 보자. 저기 나라 클릭해서 들어가고 다시 아이콘으로 12Go 아고다 등등 클릭할 수 있게"

검사 항목
  ① 힌트·스와이프 연결 — 오른쪽 힌트(#swipeHintRight) 탭과 오른쪽→왼쪽 스와이프가
     openTransitModal 을 연다 (왼쪽 힌트·왼쪽→오른쪽 = 🎙️ AI 음성 대화 그대로,
     메인 🧳 여행 비서 버튼 = openAiModal 그대로)
  ② 1단계 — 나라 카드 10개(🇹🇭 TH · 🇯🇵 JP · 🇻🇳 VN · 🇹🇼 TW · 🇨🇳 CN · 🇵🇭 PH ·
     🇸🇬 SG · 🇺🇸 US · 🇪🇺 EU · 🇰🇷 KR)가 그려진다
  ③ 2단계 — 나라를 누르면 그 나라 링크 아이콘으로 바뀌고 ← 나라 목록으로 돌아온다
  ④ 링크 — 모두 https 이고 12Go · 아고다 · 그랩 · klOOK 등 실제 사이트 주소
  ⑤ GPS — 이미 잡아 둔 지금 나라(fx_geo_v1 / transit_geo_v1)가 맨 앞 + "📍 지금 여기"
  ⑥ 열기 — 앱에서는 AND.openExternalUrl, 아니면 window.open, http·javascript: 주소는 거부
  ⑦ 사용설명서 7번 · 버전 144 / 1.4.3 · 하단 표기 · index.html == assets/index.html · esprima

  python3 tests/transit_v141.py [index.html 경로]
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
try:
    import v290_testlib as _v290tl
    html = _v290tl.inline_modules(html)
except Exception:
    pass

ASSETS = os.path.join(ROOT, 'android/app/src/main/assets/index.html')
GRADLE = os.path.join(ROOT, 'android/app/build.gradle.kts')

fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-26s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-26s %s' % (name, detail))


def grab(tag):
    start = html.index('/* ==== ' + tag)
    end = html.index('/* ==== /' + tag)
    end = html.index('*/', end) + 2
    return html[start:end]


print('v141 검사 —', path)

SWIPE = grab('v130 swipe gesture')
HINTS = grab('v132 swipe hints js')
# CSS 블록(/* ==== v141 transit css ====)과 겹치지 않게 JS 블록만 정확히 집는다
_t0 = html.index('/* ==== v141 transit —')
_t1 = html.index('/* ==== /v141 transit ====')
TRANSIT = html[_t0:html.index('*/', _t1) + 2]

# =====================================================================
# ⓪ 공통 JS 발판 — 브라우저 없이 그대로 돌린다
# =====================================================================
PRE = r'''
var __store = {};
var localStorage = {
  getItem: function(k){ return (__store[k] === undefined) ? null : __store[k]; },
  setItem: function(k, v){ __store[k] = String(v); },
  removeItem: function(k){ delete __store[k]; }
};
var __els = {}, __opened = [];
function __mk(id){
  return { id:id, hidden:true, innerHTML:'', textContent:'', className:'', nodeName:'DIV',
           parentNode:null, attrs:null, _h:{},
           addEventListener: function(ev, fn){ (this._h[ev] = this._h[ev] || []).push(fn); },
           fire: function(ev, arg){ (this._h[ev] || []).forEach(function(f){ f(arg); }); },
           getAttribute: function(k){ return (this.attrs && this.attrs[k] !== undefined) ? this.attrs[k] : null; },
           setAttribute: function(k, v){ (this.attrs = this.attrs || {})[k] = String(v); } };
}
function __el(id){ if(!__els[id]) __els[id] = __mk(id); return __els[id]; }
function $(id){ return __el(id); }
function jbWireEl(el, ev, fn){
  if(!el || !el.addEventListener) return null;
  el.addEventListener(ev, fn); return el;
}
var document = { getElementById: function(id){ return __els[id] || null; },
                 createElement: function(t){ return __mk(t); },
                 addEventListener: function(){} };
var window = { open: function(u){ __opened.push(u); return { focus: function(){} }; },
               innerWidth: 360 };
var R = {};
var __out = {};
'''

# =====================================================================
# ① 마크업 — 창·단계·힌트
# =====================================================================
check('mk_modal', '<div class="modal" id="transitModal" hidden>' in html, '#transitModal (modal · 숨김)')
modal_head = html[html.index('id="transitModal"'):html.index('<!-- ==== /v141 transit modal')]
check('mk_grid', 'id="transitGrid"' in modal_head, '1단계 #transitGrid')
check('mk_links', 'id="transitLinks"' in modal_head, '2단계 #transitLinks')
check('mk_steps', 'id="transitCountryStep"' in modal_head
      and 'id="transitLinkStep" hidden' in modal_head, '1단계 보임 · 2단계 숨김으로 시작')
check('mk_back', 'id="transitBackBtn"' in modal_head and 'hidden>' in modal_head[
    modal_head.index('id="transitBackBtn"'):modal_head.index('id="transitBackBtn"') + 120],
      '← 나라 목록 (1단계에서는 숨김)')
check('mk_back_label', '← 나라 목록' in modal_head, '뒤로가기 글자 ← 나라 목록')
check('mk_close', 'id="transitCloseTop"' in modal_head and 'aria-label="닫기"' in modal_head, '✕ 닫기')
check('mk_title', 'id="transitTitle"' in modal_head and '🚆' in modal_head, '제목 🚆')

# v168: 화면 오른쪽 슬라이드 비서 손잡이(#swipeHintRight)는 없앴다 — 왼쪽 힌트만 남는다
check('mk_no_right_hint', 'class="v178assist" id="swipeHintRight"' in html, 'v178: 오른쪽 비서 책갈피 = 얇은 드래그 탭')
hint_l = html[html.index('id="swipeHintLeft"') - 200:html.index('<!-- ==== /v132 swipe hints markup')]
check('mk_hint_left_kept', '>대화<' in hint_l and 'AI 음성 대화' in hint_l, '왼쪽 힌트 = 🎙️ AI 음성 대화 그대로')

# =====================================================================
# ② 나라 카드 10개 — 데이터 · 렌더링
# =====================================================================
data = json.loads(quickjs.Context().eval(
    PRE + TRANSIT + r'''
    JSON.stringify(TRANSIT_COUNTRIES.map(function(c){
      return { code:c.code, flag:c.flag, name:c.name, en:c.en,
               links:c.links.map(function(l){ return [l.icon, l.label, l.url]; }) };
    }));
    '''))

codes = [c['code'] for c in data]
check('data_count', len(data) == 10, '10개국 (%d)' % len(data))
check('data_codes', codes == ['TH', 'JP', 'VN', 'TW', 'CN', 'PH', 'SG', 'US', 'EU', 'KR'], str(codes))
flags = {'TH': '🇹🇭', 'JP': '🇯🇵', 'VN': '🇻🇳', 'TW': '🇹🇼', 'CN': '🇨🇳',
         'PH': '🇵🇭', 'SG': '🇸🇬', 'US': '🇺🇸', 'EU': '🇪🇺', 'KR': '🇰🇷'}
check('data_flags', all(c['flag'] == flags[c['code']] for c in data), '나라별 국기 이모지')
check('data_names', [c['name'] for c in data] == ['태국', '일본', '베트남', '대만', '중국',
                                                  '필리핀', '싱가포르', '미국', '유럽', '한국'],
      '나라 이름 (한국어)')

all_urls = [u for c in data for (_, _, u) in c['links']]
check('urls_https', all(u.startswith('https://') for u in all_urls) and len(all_urls) >= 40,
      '모든 링크 https · %d개' % len(all_urls))
check('urls_wellformed', all(re.match(r'^https://[A-Za-z0-9.\-]+\.[A-Za-z]{2,}(/[^\s]*)?$', u) for u in all_urls),
      '주소 형식 정상')

WANT = [
    'https://12go.asia', 'https://www.grab.com/th/en/', 'https://bolt.eu',
    'https://www.agoda.com', 'https://www.klook.com',
    'https://smart-ex.jp', 'https://go.mo-t.com', 'https://japantravel.navitime.com/en/',
    'https://www.grab.com/vn/en/', 'https://vexere.com',
    'https://en.thsrc.com.tw', 'https://www.uber.com',
    'https://www.trip.com/trains/', 'https://www.didiglobal.com', 'https://www.trip.com',
    'https://uri.amap.com', 'https://www.grab.com/ph/en/', 'https://www.grab.com/sg/',
    'https://www.lta.gov.sg', 'https://www.lyft.com', 'https://www.amtrak.com',
    'https://www.omio.com', 'https://www.eurail.com', 'https://www.letskorail.com',
    'https://www.kobus.co.kr',
]
missing = [u for u in WANT if u not in all_urls]
check('urls_brief', not missing, '브리프의 사이트 주소 그대로' + ('' if not missing else ' — 빠짐: %s' % missing))
check('urls_kakaot', any(u.startswith('https://www.kakaocorp.com/page/service/service/KakaoT') for u in all_urls),
      '카카오 T 주소')

TH_URLS = dict((l[1], l[2]) for l in [c for c in data if c['code'] == 'TH'][0]['links'])
check('th_links', len(TH_URLS) == 5 and '12Go Asia' in TH_URLS and 'Grab' in TH_URLS
      and 'Bolt' in TH_URLS and '아고다' in TH_URLS and '클룩' in TH_URLS, '태국 5개 (12Go · Grab · Bolt · 아고다 · 클룩)')
KR_URLS = dict((l[1], l[2]) for l in [c for c in data if c['code'] == 'KR'][0]['links'])
check('kr_links', '카카오 T' in KR_URLS and '코레일 KTX' in KR_URLS and '티머니GO · 고속버스' in KR_URLS,
      '한국 = 카카오 T · 코레일 · 고속버스 · 아고다')

render = json.loads(quickjs.Context().eval(
    PRE + TRANSIT + r'''
    __store = {};
    R.cards = transitCountryCardsHTML();
    R.count = (R.cards.match(/class="trcard/g) || []).length;
    R.has = {};
    TRANSIT_COUNTRIES.forEach(function(c){ R.has[c.code] = R.cards.indexOf('data-cc="' + c.code + '"') >= 0; });
    R.flags = {};
    TRANSIT_COUNTRIES.forEach(function(c){ R.flags[c.code] = R.cards.indexOf(c.flag) >= 0; });
    R.badge_none = R.cards.indexOf('지금 여기') < 0;
    R.th_links = transitLinksHTML('TH');
    R.th_count = (R.th_links.match(/class="trlink"/g) || []).length;
    R.th_12go = R.th_links.indexOf('https://12go.asia') >= 0;
    R.th_target = R.th_links.indexOf('target="_blank"') >= 0 && R.th_links.indexOf('rel="noopener noreferrer"') >= 0;
    R.bad_code = transitFind('ZZ') === null && transitLinksHTML('ZZ') === '';
    JSON.stringify(R);
    '''))
check('render_count', render.get('count') == 10, '카드 10장 (%s)' % render.get('count'))
check('render_all_codes', all(render.get('has', {}).values()), '10개국 카드 모두')
check('render_flags', all(render.get('flags', {}).values()), '국기 이모지 모두')
check('render_no_badge', render.get('badge_none') is True, 'GPS 나라가 없으면 📍 배지 없음')
check('render_links', render.get('th_count') == 5 and render.get('th_12go') is True,
      '태국 링크 5개 · 12Go Asia')
check('render_link_attrs', render.get('th_target') is True, 'target=_blank · rel=noopener noreferrer')
check('render_bad_code', render.get('bad_code') is True, '없는 나라 코드는 안전하게 빈 값')

# =====================================================================
# ③ 2단계 이동 · ← 나라 목록
# =====================================================================
step = json.loads(quickjs.Context().eval(
    PRE + TRANSIT + r'''
    __store = {};
    R.open = openTransitModal() === true && __el('transitModal').hidden === false;
    R.step1_first = __el('transitCountryStep').hidden === false && __el('transitLinkStep').hidden === true;
    R.grid_filled = __el('transitGrid').innerHTML.indexOf('data-cc="JP"') >= 0;
    R.back_hidden_first = __el('transitBackBtn').hidden === true;
    R.into = transitOpenCountry('JP') === true;
    R.step1_after = __el('transitCountryStep').hidden === true && __el('transitLinkStep').hidden === false;
    R.links = __el('transitLinks').innerHTML;
    R.title = __el('transitTitle').textContent;
    R.back_shown = __el('transitBackBtn').hidden === false;
    R.bad = transitOpenCountry('ZZ') === false && __el('transitLinkStep').hidden === false;
    R.back = transitBack() === true;
    R.step1_back = __el('transitCountryStep').hidden === false && __el('transitLinkStep').hidden === true;
    R.back_hidden_again = __el('transitBackBtn').hidden === true;
    R.title_back = __el('transitTitle').textContent;
    R.close = closeTransitModal() === true && __el('transitModal').hidden === true;
    JSON.stringify(R);
    '''))
check('open_modal', step.get('open') is True, 'openTransitModal → 창이 열린다')
check('open_step1', step.get('step1_first') is True, '처음엔 1단계(나라 목록)')
check('open_grid', step.get('grid_filled') is True, '1단계 카드가 그려진다')
check('open_back_hidden', step.get('back_hidden_first') is True, '1단계에서 ← 나라 목록은 숨김')
check('enter_country', step.get('into') is True and step.get('step1_after') is True,
      '나라를 누르면 2단계로 (1단계 숨김 · 2단계 보임)')
check('enter_links', 'japantravel.navitime.com' in (step.get('links') or '')
      and 'smart-ex.jp' in (step.get('links') or ''), '일본 링크가 나온다')
check('enter_title', '🇯🇵' in (step.get('title') or '') and '일본' in (step.get('title') or ''),
      step.get('title'))
check('enter_back', step.get('back_shown') is True, '2단계에서 ← 나라 목록이 보인다')
check('enter_bad', step.get('bad') is True, '없는 나라는 무시 (지금 화면 그대로)')
check('back_to_list', step.get('back') is True and step.get('step1_back') is True, '← 나라 목록 → 1단계')
check('back_hidden_again', step.get('back_hidden_again') is True and '나라별 교통' in (step.get('title_back') or ''),
      '돌아오면 제목·뒤로가기 원래대로')
check('close_modal', step.get('close') is True, '✕ 닫기')

# 실제 누름 경로 — #transitGrid 위임
click = json.loads(quickjs.Context().eval(
    PRE + TRANSIT + r'''
    __store = {};
    openTransitModal();
    function tap(node){ return { target: node, preventDefault: function(){} }; }
    var card = { nodeName:'BUTTON', parentNode:null,
                 getAttribute: function(k){ return k === 'data-cc' ? 'TH' : null; } };
    __el('transitGrid').fire('click', tap(card));
    R.card_click = __el('transitLinkStep').hidden === false
                   && __el('transitLinks').innerHTML.indexOf('https://12go.asia') >= 0;
    var inner = { nodeName:'B', parentNode: card, getAttribute: function(){ return null; } };
    R.child_click = transitClosestData(inner, 'data-cc') === 'TH';
    var a = { nodeName:'B', parentNode:null,
              getAttribute: function(k){ return k === 'data-url' ? 'https://www.grab.com/th/en/' : null; } };
    var prevented = 0;
    __el('transitLinks').fire('click', { target: a, preventDefault: function(){ prevented++; } });
    R.web_native = __opened.length === 0 && prevented === 0;   // 웹: <a target=_blank> 기본 동작
    var back = __el('transitBackBtn').fire('click');
    R.back_click = __el('transitCountryStep').hidden === false;
    JSON.stringify(R);
    '''))
check('click_card', click.get('card_click') is True, '#transitGrid 카드 누름 → 2단계')
check('click_child', click.get('child_click') is True, '카드 안 글자를 눌러도 카드로 찾는다')
check('click_link_web', click.get('web_native') is True, '웹에서는 링크 기본 동작(새 탭)을 막지 않는다')
check('click_back', click.get('back_click') is True, '← 나라 목록 버튼도 배선됨')

# 앱(APK)에서는 링크 누름을 가로채 AND.openExternalUrl 로 넘긴다
app_click = json.loads(quickjs.Context().eval(
    PRE + r'''
    var AND = { openExternalUrl: function(u){ __opened.push('APP:' + u); return true; } };
    ''' + TRANSIT + r'''
    __store = {};
    openTransitModal();
    transitOpenCountry('TH');
    var a = { nodeName:'B', parentNode:null,
              getAttribute: function(k){ return k === 'data-url' ? 'https://www.grab.com/th/en/' : null; } };
    var prevented = 0;
    __el('transitLinks').fire('click', { target: a, preventDefault: function(){ prevented++; } });
    R.app_link = __opened.length === 1 && __opened[0] === 'APP:https://www.grab.com/th/en/'
                 && prevented === 1;
    JSON.stringify(R);
    '''))
check('click_link_app', app_click.get('app_link') is True,
      '앱에서는 AND.openExternalUrl 로 열고 기본 이동은 막는다')

# =====================================================================
# ④ GPS — 지금 나라를 맨 앞 + 📍 지금 여기
# =====================================================================
geo_fx = json.loads(quickjs.Context().eval(
    PRE + r'''
    __store['fx_geo_v1'] = JSON.stringify({ cc:'TH', cur:'THB', ts: Date.now() });
    ''' + TRANSIT + r'''
    R.read = transitGeoRead();
    R.order = transitOrdered().map(function(c){ return c.code; });
    R.cards = transitCountryCardsHTML();
    R.first = R.cards.slice(0, R.cards.indexOf('</button>') + 9);
    R.badge_count = (R.cards.match(/지금 여기/g) || []).length;
    R.here_class = R.first.indexOf('trcard here') >= 0;
    R.no_dup = R.order.length === 10 && R.order[0] === 'TH';
    JSON.stringify(R);
    '''))
check('geo_fx_read', geo_fx.get('read') == 'TH', '앱이 잡아 둔 fx_geo_v1 을 읽는다')
check('geo_fx_order', geo_fx.get('order', [None])[0] == 'TH' and geo_fx.get('no_dup') is True,
      '태국 카드가 맨 앞 (%s)' % (geo_fx.get('order') or [])[:3])
check('geo_fx_badge', geo_fx.get('badge_count') == 1 and geo_fx.get('here_class') is True,
      '"📍 지금 여기" 배지 하나 + 테두리 강조')
check('geo_fx_count', len(geo_fx.get('order') or []) == 10, '나라 10개는 그대로')

geo_own = json.loads(quickjs.Context().eval(
    PRE + r'''
    __store['transit_geo_v1'] = JSON.stringify({ cc:'JP', ts: Date.now() });
    __store['fx_geo_v1'] = JSON.stringify({ cc:'TH', cur:'THB', ts: Date.now() });
    ''' + TRANSIT + r'''
    R.read = transitGeoRead();
    R.order = transitOrdered().map(function(c){ return c.code; });
    R.saved = transitGeoSave('vn');
    R.saved_val = transitGeoRead();
    R.bad_save = transitGeoSave('') === '' && transitGeoSave('x') === '';
    JSON.stringify(R);
    '''))
check('geo_own_first', geo_own.get('read') == 'JP' and geo_own.get('order', [None])[0] == 'JP',
      '이 창이 잡아 둔 나라가 우선')
check('geo_save', geo_own.get('saved') == 'VN' and geo_own.get('saved_val') == 'VN', '잡은 나라는 저장 (대문자)')
check('geo_save_bad', geo_own.get('bad_save') is True, '빈 값·한 글자는 저장하지 않는다')

geo_none = json.loads(quickjs.Context().eval(
    PRE + TRANSIT + r'''
    R.read = transitGeoRead();
    R.first = transitOrdered()[0].code;
    JSON.stringify(R);
    '''))
check('geo_none', geo_none.get('read') == '' and geo_none.get('first') == 'TH',
      'GPS 나라가 없으면 브리프 순서(태국 먼저)')

# =====================================================================
# ⑤ 열기 — https 만
# =====================================================================
opening = json.loads(quickjs.Context().eval(
    PRE + r'''
    var AND = { openExternalUrl: function(u){ __opened.push('APP:' + u); return true; } };
    ''' + TRANSIT + r'''
    R.app = transitGo('https://12go.asia') === true && __opened[0] === 'APP:https://12go.asia';
    R.http = transitGo('http://12go.asia') === false;
    R.js = transitGo('javascript:alert(1)') === false;
    R.empty = transitGo('') === false && transitGo(null) === false;
    R.sp = transitSafeUrl(' javascript:alert(1) ') === '';
    R.upper = transitSafeUrl('HTTPS://WWW.AGODA.COM') !== '';
    R.escaped = transitEsc('<b>"x"</b>');
    JSON.stringify(R);
    '''))
check('go_app', opening.get('app') is True, '앱에서는 AND.openExternalUrl 로 연다')
check('go_https_only', opening.get('http') is True and opening.get('js') is True
      and opening.get('empty') is True and opening.get('sp') is True, 'http · javascript: · 빈 값 거부')
check('go_upper', opening.get('upper') is True, '대문자 HTTPS 도 허용')
check('go_esc', opening.get('escaped') == '&lt;b&gt;&quot;x&quot;&lt;/b&gt;', 'innerHTML 에 넣을 글자는 이스케이프')

# =====================================================================
# ⑥ 스와이프 · 힌트 연결 (실제 블록끼리 이어서 실행)
# =====================================================================
WIRED = PRE + SWIPE + HINTS + TRANSIT + r'''
    __store = {};
    R.modal_ids = aiSwipeModalIds();
    R.has_transit = R.modal_ids.indexOf('transitModal') >= 0;
    __el('transitModal').hidden = true;
    /* v165: 오른쪽→왼쪽 스와이프는 🧳 여행 비서 — 대중교통은 왼쪽 › 대중교통 탭이 연다 */
    R.fire_left = aiSwipeFire('left');
    R.left_not_transit = R.fire_left === 'left' && __el('transitModal').hidden === true;
    aiSwipeFired = false; aiSwipeArmed = false;
    R.tap_transit = swipeHintTap('transit');
    R.left_opens_transit = R.tap_transit === 'transit' && __el('transitModal').hidden === false;
    R.grid_after_swipe = __el('transitGrid').innerHTML.indexOf('data-cc="TH"') >= 0;
    R.transit_blocks_swipe = aiSwipeModalOpen() === true;
    __el('transitModal').hidden = true;
    R.tap_right = swipeHintTap('right');
    R.tap_right_opens = R.tap_right === '';        // v178: 오른쪽 책갈피는 눌러도 안 열린다
    __el('transitModal').hidden = true;
    aiSwipeFired = false; aiSwipeArmed = false;
    R.fire_right = aiSwipeFire('right');
    R.right_still_voice = R.fire_right === 'right';
    R.fns = (typeof openTransitModal === 'function') && (typeof aiSwipeOpenTransit === 'function');
    JSON.stringify(R);
'''
wired = json.loads(quickjs.Context().eval(WIRED))
check('wire_modal_ids', wired.get('has_transit') is True, '스와이프 모달 목록에 transitModal')
check('wire_swipe_left', wired.get('left_opens_transit') is True, '왼쪽 › 대중교통 탭 → 나라별 교통 (v165: 스와이프는 여행 비서)')
check('wire_swipe_left_ai', wired.get('left_not_transit') is True, '오른쪽→왼쪽 스와이프는 대중교통을 열지 않는다')
check('wire_swipe_grid', wired.get('grid_after_swipe') is True, '스와이프로 열면 나라 카드가 바로 그려진다')
check('wire_blocks', wired.get('transit_blocks_swipe') is True, '창이 열려 있으면 본문 스와이프는 무시')
check('wire_tap_right', wired.get('tap_right_opens') is True, 'v178: 오른쪽 책갈피는 눌러도 열리지 않는다 (밀어야 열림)')
check('wire_swipe_right', wired.get('right_still_voice') is False, 'v178: 왼쪽→오른쪽 스와이프로 대화가 열리지 않는다')
check('wire_fns', wired.get('fns') is True and 'function aiSwipeOpenAssistant(' in html,
      'openTransitModal · aiSwipeOpenTransit · aiSwipeOpenAssistant (v165)')

check('src_open_fn', 'function openTransitModal(' in TRANSIT and 'function closeTransitModal(' in TRANSIT,
      'openTransitModal / closeTransitModal')
check('src_geolocation', 'navigator.geolocation' in TRANSIT and 'reverse-geocode-client' in TRANSIT,
      'GPS 역지오코딩으로 지금 나라')
check('src_geo_keys', "TRANSIT_GEO_KEY = 'transit_geo_v1'" in TRANSIT and "'fx_geo_v1'" in TRANSIT,
      'transit_geo_v1 · fx_geo_v1')
check('src_external', 'AND.openExternalUrl' in TRANSIT and "window.open(u, '_blank')" in TRANSIT,
      '앱 다리 → window.open 순서')
check('src_link_native', 'target="_blank"' in TRANSIT and 'rel="noopener noreferrer"' in TRANSIT
      and 'if(e && e.preventDefault) e.preventDefault();' in TRANSIT,
      '웹은 <a target=_blank rel=noopener> · 앱만 가로챈다')
check('src_no_http_literal', not re.search(r"url:\s*'http://", TRANSIT), '데이터에 http:// 주소 없음')

# =====================================================================
# ⑦ 사용설명서 · 버전 · 파일
# =====================================================================
# v184: 탭 구조가 바뀌어 설명서 7번도 새 구조(왼쪽 대화·대중교통 / 오른쪽 ‹비서 왼쪽으로 밀기)로 고쳤다
check('help_ko', '나라별 교통·예약' in html and '대중교통' in html and '왼쪽으로 밀면' in html,
      '설명서 7번 = 왼쪽 대중교통 · 오른쪽 ‹비서 왼쪽으로 밀기')
check('help_ko_how', '12Go' in html and '그랩' in html, '설명서에 12Go · 그랩 안내')
check('help_en', 'transport and booking sites' in html and '12Go' in html, '영어 설명서도 나라별 교통')

blocks = re.findall(r'<script(?:\s[^>]*)?>(.*?)</script>', html, re.S)
bad = []
for i, b in enumerate(blocks):
    try:
        esprima.parseScript(b)
    except Exception as ex:                       # noqa: BLE001
        bad.append('block%d: %s' % (i, ex))
check('esprima', not bad, ('%d 블록 통과' % len(blocks)) if not bad else '; '.join(bad))

sha_root = hashlib.sha256(open(path, 'rb').read()).hexdigest()
sha_asset = hashlib.sha256(open(ASSETS, 'rb').read()).hexdigest()
check('assets_same', sha_root == sha_asset,
      '%s / %s (%d bytes)' % (sha_root[:16], sha_asset[:16], len(open(path, 'rb').read())))

gradle = open(GRADLE, encoding='utf-8').read()
check('ver_code', 'versionCode = 184' in gradle, 'versionCode 141')
check('ver_name', 'versionName = "1.8.4"' in gradle, 'versionName 1.4.3')
check('ver_footer', 'June bee Version 1.8.4' in html, '하단 June bee Version 1.4.3')

print()
print('index.html sha256 :', sha_root)
if fails:
    print('실패 %d / %d' % (len(fails), checks[0]))
    for f in fails:
        print('  -', f)
    sys.exit(1)
print('모두 통과 (%d개)' % checks[0])
