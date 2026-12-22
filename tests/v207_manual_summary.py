# -*- coding: utf-8 -*-
"""v207 검사 — 📖 사용설명서 6가지 일목요약 개편 + 7개 국어 · 이메일 버튼 라벨

준 요청(2026-12-18)
  "사용설명서 긴 설명 빼고 스크린샷 멘트처럼 6가지 일목요약으로 깔끔하게 개편"
  ① 6항목: 👑 PRO 혜택 · 🎙️ 자동모드·📥 오프라인 · 🍽️ 레스토랑 · 🧳 여행 준비 ·
           🐝 플로팅 아이콘 끄는 방법 · 📱 홈 화면 위젯 사용법
  ② 7개 국어(ko/en/ja/zh/th/vi/es) 모두 HELP_PACKS 에 내장 · 6개 외국어 전환 시 한국어 0건
  ③ 이메일 건의 버튼 라벨 → 📩 이메일 (7개 국어 현지화)
  ④ v207 공지 카드 7개 국어 · versionCode 248 / versionName 1.0.115 (v209 에서도 통과)
     · index.html == assets/index.html · esprima 문법

  python3 tests/v207_manual_summary.py [index.html 경로]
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

LANGS7 = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
FOREIGN = ['en', 'ja', 'zh', 'th', 'vi', 'es']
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


print('v207 검사 —', path)

# ======================================================================
# ① 버전 · 파일
# ======================================================================
print('\n[① 버전 · 파일]')
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([\d.]+)"', GRADLE_TXT)
check('gradle versionCode 315', vc is not None and int(vc.group(1)) == 315, vc.group(1) if vc else '')
check('gradle versionName 1.0.115', vn is not None and vn.group(1) == '1.0.115', vn.group(1) if vn else '')
check('푸터 1.0.115', '<div class="footver">June bee Version 1.0.115</div>' in html)
check('여행비서 버전 표기 1.0.115', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.115<', html) is not None)
check('appVersion 7개 국어 = 1.0.115', re.search(r"appVersion:\{ko:'June bee Version 1\.0\.115'[^}]*es:'June bee Version 1\.0\.115'\}", html) is not None)
check('v207 공지 카드 7개 국어', html.count('✨ June bee v207') == 7, str(html.count('✨ June bee v207')))
check('v206·v205 공지 카드 유지 7개 국어', html.count('✨ June bee v206') == 7 and html.count('✨ June bee v205') == 7)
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
# ② 설명서 블록 (HELP_PACKS + initHelpModal)
# ======================================================================
print('\n[② 설명서 블록]')
start = html.index('  var HELP_PACKS = {')
end = html.index('  // ---- 앱(안드로이드) 안에서만: 오프라인 팩 관리 + 기기 알림 ----')
help_block = html[start:end]
check('HELP_PACKS + initHelpModal 블록 존재', '(function initHelpModal(){' in help_block and help_block.rstrip().endswith('})();'))

# 정적 HTML 이메일 버튼 라벨
m_btn = re.search(r'id="fbSendBtn"[^>]*>([^<]*)</button>', html)
btn_static = m_btn.group(1).strip() if m_btn else ''
check('정적 #fbSendBtn 라벨 = 📩 이메일', btn_static == '📩 이메일', btn_static)
check('"이메일로 건의 보내기" 문구 제거', '이메일로 건의 보내기' not in html)

# ======================================================================
# ③ quickjs — HELP_PACKS 7개 국어 · 6항목 · 한국어 잔존 0건
# ======================================================================
print('\n[③ quickjs — 7개 국어 · 6항목 · 한국어 0건]')
HARNESS = r'''
/* ---------- 가짜 DOM ---------- */
var __els = {};
function mkEl(id){
  var e = {
    id: id, hidden: false, textContent: '', innerHTML: '', value: '', title: '', className: '',
    children: [], listeners: {}, attrs: {},
    setAttribute: function(k, v){ this.attrs[k] = String(v); },
    getAttribute: function(k){ return this.attrs[k]; },
    appendChild: function(c){ this.children.push(c); return c; },
    addEventListener: function(t, fn){ (this.listeners[t] = this.listeners[t] || []).push(fn); },
    click: function(){ var a = this.listeners['click'] || []; for(var i = 0; i < a.length; i++) a[i]({ target: this }); },
    change: function(){ var a = this.listeners['change'] || []; for(var i = 0; i < a.length; i++) a[i].call(this, { target: this }); }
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
mkEl('helpCloseTop');
mkEl('helpTitle');
mkEl('helpLangSel');
mkEl('helpBody');
mkEl('fbTitle'); mkEl('fbInput'); mkEl('fbSendBtn'); mkEl('fbCopyBtn');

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
var LANGS = [{ code: 'ko', name: '한국어' }, { code: 'en', name: 'English' }, { code: 'ja', name: '日本語' }, { code: 'zh', name: '中文' }];
var ALL_LANGS = [{ code: 'th', name: 'ไทย' }, { code: 'vi', name: 'Tiếng Việt' }, { code: 'es', name: 'Español' }, { code: 'de', name: 'Deutsch' }];
var AND = false;
var location = { search: '' };
var uiLang = 'ko';
var r = {};
function t(name, val){ r[name] = val; }
'''

TESTS = r'''
var LANGS7 = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];
var HANG = /[가-힣]/;

/* 1) HELP_PACKS 7개 국어 · 키 구성 동일 · 빈 값 없음 */
var keys0 = Object.keys(HELP_PACKS.ko).sort();
var keysStr = keys0.join(',');
var missing = [], emptyCells = [], diffKeys = [], hangInForeign = [];
for(var i = 0; i < LANGS7.length; i++){
  var L = LANGS7[i];
  if(!HELP_PACKS[L]){ missing.push(L); continue; }
  var ks = Object.keys(HELP_PACKS[L]).sort().join(',');
  if(ks !== keysStr) diffKeys.push(L);
  for(var k in HELP_PACKS[L]){
    var v = String(HELP_PACKS[L][k] || '');
    if(!v.trim()) emptyCells.push(L + '.' + k);
    if(L !== 'ko' && HANG.test(v)) hangInForeign.push(L + '.' + k);
  }
}
t('pack_langs', LANGS7.every(function(L){ return !!HELP_PACKS[L]; }) && missing.length === 0);
t('pack_keys', keysStr);
t('pack_keys_same', diffKeys.length === 0 && missing.length === 0);
t('pack_no_empty', emptyCells.length === 0);
t('pack_no_hangul_foreign', hangInForeign.length === 0);
t('foreign_hang', hangInForeign.slice(0, 6).join(' | '));

/* 2) 한국어 6항목 내용 */
var ko = HELP_PACKS.ko;
var koText = '';
for(var kk in ko) koText += ko[kk] + '\n';
var KO_MUST = [
  '1. 👑 PRO 혜택', '🎙️ 자동모드 실시간 양방향 통역', '🚕 사진 한 장으로 해외 택시 바로 호출',
  '🛫 공항 혼잡도 · 인천공항 대기 · 지연/결항 알림', '🧳 전자입국 · 숙소/항공권 · 여권 잠금 · 숙소 막차',
  '2. 🎙️ 자동모드 · 📥 오프라인 안내', '자동모드를 켜면 나와 상대방 말을 알아서 구분해 이어서 통역해요', '오프라인팩',
  '3. 🍽️ 레스토랑', '메뉴주문', '책자형 메뉴판 여러 장 찍고 체크 → 주문/추가주문 자동 누적',
  '총주문', '시킨 메뉴와 합계 금액을 한눈에 확인', '영수증', '영수증 번역 + 총주문과 자동 대조(다르면 알림)',
  '지출 합산 · 바가지 판독기', '지출 기록 및 수량·가격 이상 점검',
  '4. 🧳 여행 전 필수 등록', '전자입국신고', '주요국 공식 신고서 열기 및 QR·문서 저장',
  '숙소·항공권', '일차별 숙소 저장 + 항공편 등록 시 지연·결항 자동 알림',
  '여권 정보', '여권·신분증을 폰 안에만 안전 보관(지문/PIN 잠금 지원)', '숙소 막차', '현재 위치에서 오늘 숙소까지 막차·이동 안내',
  '5. 🐝 플로팅 아이콘 끄는 방법', '⚙️ 설정', '플로팅 대기 아이콘', '작은 벌 아이콘이 사라져요',
  '6. 📱 홈 화면 위젯 사용법', '폰 홈 화면 길게 누르기', '위젯', 'June bee 추가',
  '위젯에서 바로 통역 + 하단 3버튼', '🍽️ 메뉴주문', '🚕 택시', '🪪 출국심사(지문/비번)', '원탭 실행!'
];
var koMissing = [];
for(var a = 0; a < KO_MUST.length; a++){ if(koText.indexOf(KO_MUST[a]) === -1) koMissing.push(KO_MUST[a]); }
t('ko_must_missing', koMissing.join(' | '));
t('ko_must_ok', koMissing.length === 0);

/* 3) 옛 10항목 긴 설명을 쓰지 않는다 (새 6항목 키만) */
t('old_keys_gone', !('s7t' in ko) && !('s8t' in ko) && !('s9t' in ko) && !('s10t' in ko) && koText.indexOf('손가락으로 밀어서 넘기기') === -1 && koText.indexOf('AI 키 넣기') === -1);

/* 4) 각 언어 6항목 제목 들어 있음 · helpcard 6장 */
var secs = ['s1t', 's2t', 's3t', 's4t', 's5t', 's6t'];
var perLang = {};
function runLang(L){
  uiLang = L;
  __els['helpModal'].hidden = true;
  $('helpBtn').click();
  var body = $('helpBody').innerHTML;
  var cards = (body.match(/class="helpcard"/g) || []).length;
  var allSec = true;
  for(var j = 0; j < secs.length; j++){ if(body.indexOf(HELP_PACKS[L][secs[j]]) === -1) allSec = false; }
  perLang[L] = {
    hidden: __els['helpModal'].hidden, body: body, cards: cards, allSec: allSec,
    title: $('helpTitle').textContent, fbSend: $('fbSendBtn').textContent, fbCopy: $('fbCopyBtn').textContent,
    fbTitle: $('fbTitle').textContent, fbPh: $('fbInput').placeholder, close: $('helpCloseBtn').textContent,
    topAria: $('helpCloseTop').getAttribute('aria-label'), langSel: $('helpLangSel').value
  };
}
for(var q = 0; q < LANGS7.length; q++) runLang(LANGS7[q]);

t('ko_cards', perLang['ko'].cards);
t('ko_cards_ok', perLang['ko'].cards === 6 && perLang['ko'].allSec && perLang['ko'].hidden === false && perLang['ko'].langSel === 'ko');
var fbOk = true, fbGot = {};
var FB_WANT = { ko: '📩 이메일', en: '📩 Email', ja: '📩 メール', zh: '📩 邮件', th: '📩 อีเมล', vi: '📩 Email', es: '📩 Correo' };
for(var L2 in FB_WANT){
  fbGot[L2] = perLang[L2].fbSend;
  if(perLang[L2].fbSend !== FB_WANT[L2]) fbOk = false;
}
t('fb_send_ok', fbOk);
t('fb_send_got', JSON.stringify(fbGot));

var left = {}, cardsBad = [], secBad = [], diffCount = {};
for(var fi = 0; fi < 6; fi++){
  var FL = ['en', 'ja', 'zh', 'th', 'vi', 'es'][fi];
  var pl = perLang[FL];
  var hay = [pl.body, pl.title, pl.fbSend, pl.fbCopy, pl.fbTitle, pl.fbPh, pl.close, pl.topAria].join('\n');
  var mm = hay.match(/[가-힣][^\n]{0,18}/g);
  left[FL] = mm ? mm.slice(0, 4).join(' | ') : '';
  if(mm) { /* 기록 */ }
  t('no_korean_' + FL, !mm);
  if(pl.cards !== 6) cardsBad.push(FL);
  if(!pl.allSec) secBad.push(FL);
  if(pl.hidden !== false) secBad.push(FL + ':hidden');
  if(pl.langSel !== FL) secBad.push(FL + ':sel');
  diffCount[FL] = (pl.body !== perLang['ko'].body) ? 1 : 0;
}
t('cards_all_6', cardsBad.length === 0);
t('sec_all_ok', secBad.length === 0);
t('body_changed_all', !!(diffCount['en'] && diffCount['ja'] && diffCount['zh'] && diffCount['th'] && diffCount['vi'] && diffCount['es']));
t('left', JSON.stringify(left));

/* 5) 언어 선택 상자(change) 로 바꿔도 7개 국어 그대로 · 모달 닫기 동작 */
uiLang = 'ko'; $('helpBtn').click();
$('helpLangSel').value = 'th'; $('helpLangSel').change();
var thBody = $('helpBody').innerHTML;
var thOk = thBody.indexOf(HELP_PACKS.th.s1t) !== -1 && !HANG.test($('fbSendBtn').textContent) && $('helpLangSel').value === 'th';
var thTitle = $('helpTitle').textContent;
$('helpCloseTop').click();
var closedTop = $('helpModal').hidden;
$('helpBtn').click();
$('helpCloseBtn').click();
var closedBottom = $('helpModal').hidden;
t('change_th_ok', !!thOk);
t('th_title', thTitle);
t('close_ok', closedTop === true && closedBottom === true);

/* 6) 7개 국어 밖 언어(번역 팩)는 영어로 먼저 그리고 번역 요청 (기존 동작 유지) */
$('helpLangSel').value = 'de';
$('helpLangSel').change();
t('fallback_en_first', $('helpBody').innerHTML.indexOf(HELP_PACKS.en.s1t) !== -1);

JSON.stringify({ r: r, ko_keys: keysStr, perLangTitles: (function(){ var o = {}; for(var L3 in perLang) o[L3] = perLang[L3].title; return o; })() });
'''

js = HARNESS + '\n' + help_block + '\n' + TESTS
res = json.loads(quickjs.Context().eval(js))
r = res['r']

check('HELP_PACKS 7개 국어 모두 존재', r.get('pack_langs') is True)
check('HELP_PACKS 키 구성 7개 국어 동일', r.get('pack_keys_same') is True, str(len(r.get('pack_keys', '').split(','))) + '개 키')
check('HELP_PACKS 빈 값 없음', r.get('pack_no_empty') is True)
check('외국어 팩 6개에 한국어 0건', r.get('pack_no_hangul_foreign') is True, r.get('foreign_hang', ''))
check('한국어 6항목 필수 문구 모두 존재', r.get('ko_must_ok') is True, r.get('ko_must_missing', ''))
check('옛 10항목 긴 설명 제거', r.get('old_keys_gone') is True)
check('ko 렌더링: 6장 카드 + 6제목 + 열림', r.get('ko_cards_ok') is True, str(r.get('ko_cards')))
check('이메일 버튼 라벨 7개 국어', r.get('fb_send_ok') is True, str(r.get('fb_send_got'))[:120])
for L in FOREIGN:
    check('quickjs %s 전환 시 한국어 잔존 0건' % L, r.get('no_korean_' + L) is True, r.get('left', ''))
check('6개 외국어 모두 6장 카드', r.get('cards_all_6') is True)
check('6개 외국어 모두 6제목 · 열림 · 선택값', r.get('sec_all_ok') is True)
check('6개 외국어 본문이 한국어와 다름', r.get('body_changed_all') is True)
check('언어 선택 상자 th 전환', r.get('change_th_ok') is True, str(r.get('th_title')))
check('맨 위 ✕ · 맨 아래 닫기 동작', r.get('close_ok') is True)
check('7개 국어 밖 언어는 영어로 먼저 (기존 폴백)', r.get('fallback_en_first') is True)

# ======================================================================
# ④ 정적 마크업 — 설명서 모달에 6항목 카드가 렌더링된다
# ======================================================================
print('\n[④ 정적 마크업]')
m_start = html.index('<div class="modal" id="helpModal"')
m_end = html.index('<!-- ==== v141 transit modal', m_start)
modal = html[m_start:m_end]
check('helpModal: 맨 위 ✕ · 본문 · 닫기 유지', 'id="helpCloseTop"' in modal and 'id="helpBody"' in modal and 'id="helpCloseBtn"' in modal)
check('helpModal: 정적 이메일 버튼 라벨 📩 이메일', 'id="fbSendBtn"' in modal and '>📩 이메일</button>' in modal)
check('helpModal: 언어 선택 상자 유지', 'id="helpLangSel"' in modal)

# v207 공지 카드 각 언어 문구
print('\n[⑤ v207 공지 카드]')
note = re.search(r'noticeBody:\{(.*?)\},\n    taxiSayHint', html, re.S)
nb = note.group(1) if note else ''
v207_cards = re.findall(r'✨ June bee v207 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v207 공지 카드 7장 추출', len(v207_cards) == 7, str(len(v207_cards)))
if len(v207_cards) == 7:
    check('v207 공지 외국어 6장 한국어 0건', all(not HANGUL.search(x) for x in v207_cards[1:]))
    check('v207 공지 한국어에 6항목 안내', '사용설명서' in v207_cards[0] and 'PRO' in v207_cards[0] and '위젯' in v207_cards[0])
    check('v207 공지에 이메일 버튼 변경 안내', '이메일' in v207_cards[0])

print('\n%d개 검사 · 실패 %d개' % (checks[0], len(fails)))
if fails:
    print('FAILED:', ', '.join(fails))
    sys.exit(1)
print('v207 모든 검사 통과 ✅')
