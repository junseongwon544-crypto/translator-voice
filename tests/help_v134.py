# -*- coding: utf-8 -*-
"""v134 검사 — 📖 사용설명서(#helpModal) 세 가지 수정 + 블루투스 안내.

준 요청(2026-12-15)
  "사용설명란도 수정해야겠다. 유료버전에 ai 빼고 ai키 넣어서 보정하는거랑.
   손날이 아니라 손가락으로 오른쪽 왼쪽 밀어 ai 불러내는 기능이랑.
   설명서 맨위레도 × 아이콘만 보이게 닫기 기능 하나 만들어야 할것 같아"
  (+ 나중에) "블루투스 이어폰 연결 시 이어폰 마이크 우선 인식" 안내도 설명서에.

검사 항목
  ① #helpModal 맨 위 헤더에 아이콘만 있는 ✕ 닫기(#helpCloseTop) — aria-label="닫기",
     본문(#helpBody)보다 위에 있고, 맨 아래 '닫기'(#helpCloseBtn)도 그대로 동작한다
  ② 설명서 7번: '손날' 표현이 사라지고 '손가락으로 오른쪽·왼쪽 밀기'로 — 방향(오른쪽→왼쪽 🤖 AI
     도우미 · 왼쪽→오른쪽 🎙️ AI 음성 대화)과 양쪽 끝 동그라미 화살표까지
  ③ 설명서 1번(Pro): '무료 AI 제공' 같은 문구 없이 오프라인 팩(번역·음성인식·읽기) 전용으로
  ④ 설명서 8번(새 항목): ⚙️ 설정·안내 화면에서 무료 AI 키(Gemini 등)를 넣으면 내 키로
     말 보정 · AI 도우미 · AI 음성 대화를 쓴다 (무료는 키 전까지 잠김 · Pro 는 자동 연결 + 주 1회 안내)
  ⑤ 설명서 9번(새 항목): 🎧 블루투스 아이콘을 켜 두면 이어폰 연결 시 이어폰 마이크로 인식
  ⑥ #proModal 도 AI 혜택 대신 오프라인 팩 중심 (AI 도우미 · 말 보정은 무료 AI 키로)
  ⑦ 한국어 · 영어 팩 모두 반영 (다른 언어는 영어를 번역해 쓴다)
  ⑧ 버전 143 / 1.4.3 · index.html = assets/index.html 바이트 동일 · esprima 문법

  python3 tests/help_v134.py [index.html 경로]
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

# ----------------------------------------------------------------------
#  설명서 JS 블록 (HELP_PACKS + initHelpModal) 을 그대로 떼어 QuickJS 로 실행
# ----------------------------------------------------------------------
start = html.index('  var HELP_PACKS = {')
end = html.index('  // ---- 앱(안드로이드) 안에서만: 오프라인 팩 관리 + 기기 알림 ----')
block = html[start:end]
if '(function initHelpModal(){' not in block or '})();' not in block:
    print('FAIL 설명서 블록을 찾지 못했습니다')
    sys.exit(1)
esprima.parseScript(block)   # 문법 검사

HARNESS = r'''
/* ---------- 가짜 DOM ---------- */
var __els = {};
function mkEl(id){
  var e = {
    id: id, hidden: false, textContent: '', innerHTML: '', value: '', title: '', className: '',
    children: [], clicks: [], attrs: {},
    setAttribute: function(k, v){ this.attrs[k] = String(v); },
    getAttribute: function(k){ return this.attrs[k]; },
    appendChild: function(c){ this.children.push(c); return c; },
    addEventListener: function(t, fn){ if(t === 'click') this.clicks.push(fn); },
    click: function(){ for(var i = 0; i < this.clicks.length; i++) this.clicks[i]({ target: this }); }
  };
  __els[id] = e;
  return e;
}
function $(id){ return __els[id] || null; }
var document = {
  createElement: function(tag){
    return { tagName: String(tag).toUpperCase(), value: '', textContent: '', attrs: {},
             setAttribute: function(k, v){ this.attrs[k] = String(v); } };
  },
  getElementById: function(id){ return $(id); }
};

mkEl('helpBtn');
mkEl('helpModal');      __els['helpModal'].hidden = true;
mkEl('helpCloseBtn');
mkEl('helpCloseTop');   __els['helpCloseTop'].attrs['aria-label'] = '닫기';
mkEl('helpTitle');
mkEl('helpLangSel');
mkEl('helpBody');
mkEl('fbTitle'); mkEl('fbInput'); mkEl('fbSendBtn'); mkEl('fbCopyBtn');

/* ---------- 가짜 localStorage · toast · 바깥 변수 ---------- */
var localStorage = {
  store: {},
  getItem: function(k){ return Object.prototype.hasOwnProperty.call(this.store, k) ? this.store[k] : null; },
  setItem: function(k, v){ this.store[k] = String(v); },
  removeItem: function(k){ delete this.store[k]; }
};
var __toasts = [];
function toast(msg){ __toasts.push(String(msg)); return String(msg); }
function translateQ(text, from, to){
  return { then: (function(self){ return function(fn){ var t = { then: self, 'catch': function(){ return t; } };
    try{ var r = fn(String(text)); return r === undefined ? t : r; }catch(e){ return t; } }; })(null) };
}
function nativeLangName(code){ return String(code); }
var LANGS = [{ code: 'ko', name: '한국어' }, { code: 'en', name: 'English' }];
var ALL_LANGS = [{ code: 'ko', name: '한국어' }, { code: 'en', name: 'English' }, { code: 'th', name: 'ไทย' }];
var AND = false;
var location = { search: '' };
var uiLang = 'ko';

function t(name, val){ r[name] = val; }
var r = {};
'''

TESTS = r'''
/* ============ ① 맨 위 ✕ 배선 ============ */
t('closed_default', $('helpModal').hidden);
$('helpBtn').click();
t('opened', $('helpModal').hidden);
t('title', $('helpTitle').textContent);
t('body_len', $('helpBody').innerHTML.length);
t('body_has_btn7', $('helpBody').innerHTML.indexOf('손가락으로 밀어서 넘기기') !== -1);
t('body_has_ai8', $('helpBody').innerHTML.indexOf('🔑 AI 키 넣기') !== -1);
t('body_has_bt9', $('helpBody').innerHTML.indexOf('🎧 블루투스 이어폰 마이크') !== -1);
t('body_no_sonnal', $('helpBody').innerHTML.indexOf('손날') === -1);
t('top_label', $('helpCloseTop').getAttribute('aria-label'));
t('top_title', $('helpCloseTop').title);
t('bottom_label', $('helpCloseBtn').textContent);

/* 맨 위 ✕ 로 닫힌다 */
$('helpCloseTop').click();
t('closed_by_top', $('helpModal').hidden);

/* 다시 열어 맨 아래 닫기도 그대로 동작한다 */
$('helpBtn').click();
t('reopened', $('helpModal').hidden);
$('helpCloseBtn').click();
t('closed_by_bottom', $('helpModal').hidden);

/* ============ ② 설명서 내용 (한국어) ============ */
t('ko_s1t', HELP_PACKS.ko.s1t);
t('ko_s1b', HELP_PACKS.ko.s1b);
t('ko_s7t', HELP_PACKS.ko.s7t);
t('ko_s7b', HELP_PACKS.ko.s7b);
t('ko_s8t', HELP_PACKS.ko.s8t);
t('ko_s8b', HELP_PACKS.ko.s8b);
t('ko_s9t', HELP_PACKS.ko.s9t);
t('ko_s10t', HELP_PACKS.ko.s10t);
t('ko_s10b', HELP_PACKS.ko.s10b);
t('en_s10b', HELP_PACKS.en.s10b);
t('body_has_widget10', $('helpBody').innerHTML.indexOf('홈 화면 위젯') !== -1);
t('ko_s9b', HELP_PACKS.ko.s9b);
t('en_s1b', HELP_PACKS.en.s1b);
t('en_s7t', HELP_PACKS.en.s7t);
t('en_s7b', HELP_PACKS.en.s7b);
t('en_s8b', HELP_PACKS.en.s8b);
t('en_s9b', HELP_PACKS.en.s9b);
t('ko_keys', Object.keys(HELP_PACKS.ko).sort().join(','));
t('en_keys', Object.keys(HELP_PACKS.en).sort().join(','));

/* ============ ③ 영어 화면에서도 맨 위 ✕ 이름이 바뀐다 ============ */
uiLang = 'en';
$('helpBtn').click();
t('en_title', $('helpTitle').textContent);
t('en_top_label', $('helpCloseTop').getAttribute('aria-label'));
t('en_body_has_finger', $('helpBody').innerHTML.indexOf('Swipe with a Finger') !== -1);
t('en_body_no_hand', $('helpBody').innerHTML.indexOf('Side of Your Hand') === -1);
t('en_body_has_ai_key', $('helpBody').innerHTML.indexOf('Add an AI Key') !== -1);
t('en_body_has_bt', $('helpBody').innerHTML.indexOf('Bluetooth Headset Mic') !== -1);
t('en_bottom_label', $('helpCloseBtn').textContent);

/* ---------- 한 번 더: ko 로 되돌리기 ---------- */
uiLang = 'ko';
t('ko_numbering', [1, 2, 3, 4, 5, 6, 7, 8, 9].map(function(i){
  var v = HELP_PACKS.ko['s' + i + 't'] || '';
  var m = v.match(/^(\d+)\./);
  return m ? m[1] : '?';
}).join(','));
JSON.stringify(r);
'''

js = HARNESS + '\n' + block + '\n' + TESTS
ctx = quickjs.Context()
got = json.loads(ctx.eval(js))

fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-26s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-26s %s' % (name, detail))


print('사용설명서 v134 검사 —', path)

# ======================================================================
# ① #helpModal 맨 위 ✕
# ======================================================================
m_start = html.index('<div class="modal" id="helpModal"')
m_end = html.index('<script>', m_start)
modal = html[m_start:m_end]

check('html_help_modal', 'id="helpModal"' in modal, '#helpModal')
check('html_top_close', 'id="helpCloseTop"' in modal, '#helpCloseTop')
check('html_top_once', modal.count('id="helpCloseTop"') == 1, '한 번만')
top_at = modal.index('id="helpCloseTop"')
body_at = modal.index('id="helpBody"')
check('html_top_is_top', top_at < body_at, '본문(#helpBody)보다 위 = 맨 위 헤더')
head_at = modal.index('id="helpTitle"')
check('html_top_same_row', head_at < top_at < body_at, '제목 옆 오른쪽')
top_tag = modal[modal.rindex('<button', 0, top_at):modal.index('>', modal.index('id="helpCloseTop"', top_at)) + 1]
check('html_top_button', top_tag.startswith('<button'), '<button> (누를 수 있다)')
check('html_top_icon', '✕</button>' in modal[top_at:body_at], '아이콘만 ✕')
check('html_top_aria', 'aria-label="닫기"' in top_tag, 'aria-label="닫기"')
check('html_top_title', 'title="닫기"' in top_tag, 'title="닫기"')
check('html_bottom_kept', 'id="helpCloseBtn"' in modal and modal.index('id="helpCloseBtn"') > body_at, '맨 아래 닫기 유지')

check('js_open_closed_default', got.get('closed_default') is True, '처음엔 닫혀 있음')
check('js_open', got.get('opened') is False, '📖 를 누르면 열린다')
check('js_paint_body', isinstance(got.get('body_len'), int) and got.get('body_len') > 1500,
      '설명서 본문 칠하기 (%s자)' % got.get('body_len'))
check('js_close_top', got.get('closed_by_top') is True, '맨 위 ✕ 로 닫힌다')
check('js_reopen', got.get('reopened') is False, '다시 열린다')
check('js_close_bottom', got.get('closed_by_bottom') is True, '맨 아래 닫기도 그대로')
check('js_top_label_ko', got.get('top_label') == '닫기', got.get('top_label'))
check('js_top_label_en', got.get('en_top_label') == 'Close', got.get('en_top_label'))
check('js_bottom_label_ko', got.get('bottom_label') == '닫기', got.get('bottom_label'))
check('js_bottom_label_en', got.get('en_bottom_label') == 'Close', got.get('en_bottom_label'))

# ======================================================================
# ② '손날' → '손가락' (파일 전체 · 사용자에게 보이는 문구 전부)
# ======================================================================
check('no_sonnal_file', '손날' not in html, 'index.html 어디에도 "손날" 없음')
ko7t = got.get('ko_s7t') or ''
ko7b = got.get('ko_s7b') or ''
check('ko_s7t_finger', '손가락' in ko7t and '손날' not in ko7t, ko7t)
check('ko_s7b_finger', '손가락으로' in ko7b, '손가락으로 밀기')
# v184: 탭 구조가 바뀌어 설명도 고쳤다 — 왼쪽 대화·대중교통 / 오른쪽 ‹비서를 왼쪽으로 밀기 /
#       설정에서 비서 기본 화면 전환. (옛 '나라별 교통 · AI 음성 대화' 방향 설명은 사실과 달라졌다)
check('ko_s7b_left', '비서' in ko7b and '왼쪽으로 밀면' in ko7b,
      'v184: 오른쪽 ‹비서 손잡이를 왼쪽으로 밀면 여행 비서')
check('ko_s7b_right', '오른쪽으로 밀면' in ko7b and '번역기' in ko7b, 'v184: 비서를 오른쪽으로 밀면 번역기로')
check('ko_s7b_arrows', '대화' in ko7b and '대중교통' in ko7b, 'v184: 왼쪽 대화 · 대중교통 두 칸')
check('ko_s7b_start', '시작 화면 전환' in ko7b and '여행비서' in ko7b, 'v184: 설정에서 비서 기본 화면')
check('ko_s7b_map', '두 손가락' in ko7b and '지도' in ko7b, 'v184: 지도 확대 중에는 창이 닫히지 않아요')
check('js_body_finger', got.get('body_has_btn7') is True, '본문에 7번 항목')
check('js_body_no_sonnal', got.get('body_no_sonnal') is True, '본문에 "손날" 없음')
en7t = got.get('en_s7t') or ''
en7b = got.get('en_s7b') or ''
check('en_s7t_finger', 'Finger' in en7t, en7t)
check('en_s7b_no_hand', 'Side of Your Hand' not in en7b, '"side of your hand" 제거')
check('en_s7b_dirs', 'assistant' in en7b.lower() and 'drag it left' in en7b.lower()
      and 'right to come back' in en7b.lower() and 'Talk' in en7b and 'Transit' in en7b,
      'v184: 왼쪽 대화·교통 / ‹비서 왼쪽으로 밀기 / 오른쪽으로 밀면 번역기')
check('js_body_en_finger', got.get('en_body_has_finger') is True, '영어 본문도 손가락')
check('js_body_en_no_hand', got.get('en_body_no_hand') is True, '영어 본문에 손날 표현 없음')

# ======================================================================
# ③ Pro(유료) = 오프라인 팩 전용
# ======================================================================
ko1t = got.get('ko_s1t') or ''
ko1b = got.get('ko_s1b') or ''
check('ko_s1t_pack', 'Pro' in ko1t and '오프라인' in ko1t, ko1t)
check('ko_s1b_no_ai_gift', 'AI번역' not in ko1b and 'AI 사진 설명까지 함께 제공' not in ko1b,
      '"무료 AI 제공" 문구 없음')
check('ko_s1b_packs', '오프라인 팩' in ko1b and '번역팩' in ko1b and '음성인식 팩' in ko1b
      and '읽기 팩' in ko1b, '번역팩 · 음성인식 팩 · 읽기 팩')
check('ko_s1b_points_ai_key', '무료 AI 키' in ko1b, 'AI 는 무료 AI 키로 (8번 참고)')
en1b = got.get('en_s1b') or ''
check('en_s1b_packs', 'offline packs' in en1b.lower() and 'translation pack' in en1b
      and 'speech recognition pack' in en1b and 'read-aloud pack' in en1b, '영어: 팩 3종')
check('en_s1b_ai_key', 'free AI key' in en1b, '영어: AI 는 무료 키로')

# ======================================================================
# ④ 8번 — AI 키 안내
# ======================================================================
ko8t = got.get('ko_s8t') or ''
ko8b = got.get('ko_s8b') or ''
check('ko_s8t', 'AI 키' in ko8t, ko8t)
check('ko_s8t_targets', '말 보정' in ko8t and '여행 비서' in ko8t and 'AI 음성 대화' in ko8t,
      '말 보정 · 여행 비서 · AI 음성 대화')
check('ko_s8b_where', '⚙️ 설정' in ko8b and '🔗 AI 연결' in ko8b, '⚙️ 설정 → 🔗 AI 연결')
check('ko_s8b_key', 'Gemini' in ko8b and '무료 AI 키' in ko8b, '무료 AI 키(Gemini 등)')
check('ko_s8b_mine', '내 키' in ko8b, '내 키로')
check('ko_s8b_all', '말 보정' in ko8b and '여행 비서' in ko8b and 'AI 음성 대화' in ko8b, '세 기능 함께 적용')
check('ko_s8b_trial', '3일' in ko8b and '무료 AI 체험' in ko8b and '자동 연결' in ko8b,
      '처음 3일은 무료 AI 체험(자동 연결)')
check('ko_s8b_key_after', '3일 뒤' in ko8b and '무료 Gemini API 키' in ko8b and '내 키' in ko8b,
      '3일 뒤 본인 무료 Gemini API 키를 연결')
check('ko_s8b_privacy', '이 폰에만 저장' in ko8b, '키는 이 폰에만 저장')
check('js_body_has_ai8', got.get('body_has_ai8') is True, '본문에 8번 카드')
en8b = got.get('en_s8b') or ''
check('en_s8b', 'free AI key' in en8b and 'AI Connect' in en8b and '3 days' in en8b
      and 'free AI trial' in en8b, '영어: 무료 키 · 설정 · 3일 체험')
check('js_body_en_ai', got.get('en_body_has_ai_key') is True, '영어 본문에 AI 키 항목')

# ======================================================================
# ⑤ 9번 — 블루투스 이어폰 마이크
# ======================================================================
ko9t = got.get('ko_s9t') or ''
ko9b = got.get('ko_s9b') or ''
check('ko_s9t', '블루투스' in ko9t and '이어폰 마이크' in ko9t, ko9t)
check('ko_s9b_icon', '🎧' in ko9b and '아이콘' in ko9b and ('켜' in ko9b), '상단 🎧 아이콘을 켜 두면')
check('ko_s9b_mic', '이어폰 마이크' in ko9b and '폰 마이크' in ko9b, '이어폰 마이크 우선 (폰 마이크 대신)')
check('ko_s9b_settings', '블루투스 설정' in ko9b, '아이콘을 누르면 블루투스 설정')
check('js_body_has_bt9', got.get('body_has_bt9') is True, '본문에 9번 카드')
en9b = got.get('en_s9b') or ''
check('en_s9b', 'Bluetooth' in en9b and 'headset mic' in en9b, '영어: 이어폰 마이크')
check('js_body_en_bt', got.get('en_body_has_bt') is True, '영어 본문에 블루투스 항목')

# ⑥ ko · en 이 같은 항목을 모두 갖는다 (다른 언어는 en 을 번역해 쓴다)
ko_keys = got.get('ko_keys') or ''
en_keys = got.get('en_keys') or ''
need = ['close', 'fbCopy', 'fbPh', 'fbSend', 'fbTitle', 'packBtn', 'proBtn',
        's1b', 's1t', 's2b', 's2t', 's3b', 's3t', 's4b', 's4t', 's5b', 's5t',
        's6b', 's6t', 's7b', 's7t', 's8b', 's8t', 's9b', 's9t', 's10b', 's10t', 'title']
check('ko_keys', ko_keys.split(',') == sorted(need), ko_keys)
check('en_keys', en_keys.split(',') == sorted(need), en_keys)
# 제목 번호가 1~9 로 이어진다
check('ko_numbering', got.get('ko_numbering') == '1,2,3,4,5,6,7,8,9', got.get('ko_numbering'))
# v184: 10번 — 📱 홈 화면 위젯 · 🐝 플로팅 대기 아이콘
ko10t = got.get('ko_s10t') or ''
ko10b = got.get('ko_s10b') or ''
check('ko_s10t', '위젯' in ko10t and '플로팅' in ko10t, ko10t)
check('ko_s10b_widget', '📱 위젯' in ko10b and '미니 팝업' in ko10b, 'v184: 홈 화면 위젯 · 미니 팝업')
check('ko_s10b_float', '🐝 PRO' in ko10b and '0.55초' in ko10b and '다시 나타나' in ko10b,
      'v184: 꾹 눌러 끄면 이번만 · 다시 열면 다시 떠요')
en10b = got.get('en_s10b') or ''
check('en_s10b', 'Widget' in en10b and 'floating' in en10b.lower() and '0.55' in en10b, '영어 10번 카드')
check('js_body_has_widget10', got.get('body_has_widget10') is True, '본문에 10번 카드')

# ======================================================================
# ⑥ #proModal — AI 혜택 대신 오프라인 팩 중심
# ======================================================================
p_start = html.index('<div class="promodal" id="proModal"')
p_end = html.index('<div class="promodal" id="packModal"')
pro = html[p_start:p_end]
check('pro_no_ai_benefit', 'AI 여행 도우미 (메뉴 설명' not in pro and 'AI번역' not in pro,
      'Pro 목록에 AI 혜택 문구 없음')
check('pro_pack_list', '오프라인 팩 3종' in pro and '번역팩' in pro and '음성인식 팩' in pro
      and '읽기 팩' in pro, 'Pro = 오프라인 팩 3종')
check('pro_ai_by_key', '무료 AI 키' in pro and '내 키로' in pro, 'AI 는 무료 AI 키로 (Pro 아님)')
check('pro_preview_label', '👀 여행 비서 미리보기' in pro and 'Pro 기능(여행 비서)' not in pro,
      '미리보기 버튼도 Pro 혜택처럼 보이지 않게')

# ======================================================================
# ⑧ 버전 · 파일 동일 · 문법
# ======================================================================
root = os.path.dirname(path)
gradle_path = os.path.join(root, 'android', 'app', 'build.gradle.kts')
gradle = open(gradle_path, encoding='utf-8').read() if os.path.exists(gradle_path) else ''
check('ver_code', 'versionCode = 184' in gradle, 'versionCode 138')
check('ver_name', 'versionName = "1.8.4"' in gradle, 'versionName 1.3.8')

assets = os.path.join(root, 'android', 'app', 'src', 'main', 'assets', 'index.html')
if os.path.exists(assets):
    same = open(assets, 'rb').read() == open(path, 'rb').read()
    check('bytes_same', same, 'index.html = assets/index.html')
else:
    check('bytes_same', False, 'assets/index.html 없음')

check('esprima', True, '설명서 블록 문법 통과')

print()
if fails:
    print('FAILED %d/%d — %s' % (len(fails), checks[0], ', '.join(fails)))
    sys.exit(1)
print('ALL PASS (%d checks)' % checks[0])
