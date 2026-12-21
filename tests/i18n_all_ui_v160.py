# -*- coding: utf-8 -*-
"""v160 검사 — 앱 화면 언어(7개 국어)를 바꾸면 v152~v159 새 화면까지 전부 그 언어로.

준 요청(2026-12-16)
  "맨 위에 국가 지정해서 앱 언어를 바꿨는데 안 바뀌는 것들이 있어. 지도는 어쩔 수 없는 것 같기도 하고"
  → 구글 지도 타일 안의 지명은 구글 몫이라 그대로지만,
    우리 앱의 버튼 · 제목 · 안내 · placeholder 는 하나도 한국어로 남으면 안 된다.

검사하는 것
  ① 사전(V160_T) — 229개 문구가 ko·en·ja·zh·th·vi·es 7개 국어를 모두 갖는다
  ② applier 가 부르는 모든 키가 사전에 있다 (오타로 한국어가 새는 일 방지)
  ③ applyUiLang() 이 v160ApplyExtraUi() 를 부른다
  ④ QuickJS 실행 — 6개 국어(ja·en·zh·th·vi·es) 각각으로 갈아 끼운 뒤
     헤더·설정 창·지도 드로어·여행 비서·택시·긴급·지출·바가지·사진/라이브/메뉴 전체화면·
     낙서장·녹음기 요소에서 한글이 하나도 남지 않고, 7개 국어 값이 서로 다른지
  ⑤ ko 로 돌리면 원래 한국어 글자 그대로 복원되는지
  ⑥ 동적 목록(택시 칩·대사관·장부·녹음 목록)도 사전을 쓰는지

  python3 tests/i18n_all_ui_v160.py [index.html 경로]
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
gradle = open(os.path.join(ROOT, 'android', 'app', 'build.gradle.kts'), encoding='utf-8').read()
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets', 'index.html')

fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-34s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-34s %s' % (name, detail))


def block(a, b, start=0):
    i = html.find(a, start)
    if i < 0:
        return ''
    j = html.find(b, i)
    if j < 0:
        return ''
    return html[i:j + len(b)]


print('v160 검사 —', path)

V160 = block('/* ==== v160 all-ui i18n', '/* ==== /v160 all-ui i18n ==== */')
MARK = 'V160_T_start'
check('blk_v160', len(V160) > 8000, '%d 바이트' % len(V160))

# ================================================================
# ① 사전 — 229개 문구 × 7개 국어
# ================================================================
print('\n[① 사전 7개 국어]')
LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
dict_part = block('var V160_T = {', '  };\n  var V160_LANGS', html.find('var V160_T = {'))
check('dict_block', bool(dict_part), '사전 덩어리')

entries = re.findall(r'\n    ([A-Za-z0-9_]+):\{([^\n]*)\}', dict_part)
check('dict_entries', len(entries) >= 225, '%d 개 문구' % len(entries))

missing = []
hashed = 0
for key, body in entries:
    for L in LANGS:
        m = re.search(r'(?:^|, )%s:(.*?)(?=, (?:%s):|$)' % (L, '|'.join(LANGS)), body)
        if not m or not m.group(1).strip():
            missing.append('%s.%s' % (key, L))
        else:
            hashed += 1
check('dict_langs', not missing, '모자란 칸: %s' % (missing[:5] if missing else '없음'))
check('dict_cells', hashed == len(entries) * 7, '%d 칸' % hashed)

KO = {}
for key, body in entries:
    m = re.search(r'(?:^|, )ko:(.*?)(?=, en:)', body)
    if m:
        KO[key] = m.group(1).strip().strip("'")

# ================================================================
# ② applier 가 부르는 키가 사전에 있는가
# ================================================================
print('\n[② applier 키 점검]')
calls = set(re.findall(r"\b(?:txt|ph|tip|html|sub|alt|v160T|sp|v160F)\(\s*'[A-Za-z0-9_]+'\s*,\s*'([A-Za-z0-9_]+)'", V160))
calls |= set(re.findall(r"v160T\('([A-Za-z0-9_]+)'", V160))
calls |= set(re.findall(r"v160F\('([A-Za-z0-9_]+)'", V160))
dyn_keys = set(re.findall(r"'(cc[A-Z]{2}|sub[A-Za-z0-9]+|emb[A-Z]{2}|l(?:pol|tourist|amb|fire|911|eur|emrg|guide))'", html))
keys = set(k for k, _ in entries)
unknown = sorted(c for c in calls if c and c not in keys)
check('keys_known', not unknown, '사전에 없는 키: %s' % (unknown[:5] if unknown else '없음'))
check('keys_count', len(calls) >= 120, '%d 개 키를 applier 가 쓴다' % len(calls))
# 동적 목록이 만드는 키(ccTH·subBikeTaxi·embTH·lpol …)도 사전에 있어야 한다
nick = []
for k in sorted(dyn_keys):
    if k in keys:
        continue
    # 'sub' + 이름 형태는 taxiSubKey 표에 있다 (subKey 를 거쳐 쓴다)
    nick.append(k)
check('keys_dynamic', not nick, '동적 키 누락: %s' % (nick[:5] if nick else '없음'))

# ②-b applier 가 만지는 DOM id 가 마크업에 정말 있는가 (없으면 조용히 안 바뀐다)
applier = block('  function v160ApplyExtraUi(){', '  try{ if(typeof window !== \'undefined\'){ window.v160T')
ap_ids = set(re.findall(r"(?:txt|ph|tip|html|sub|alt)\(\s*'([A-Za-z0-9_]+)'", applier))
no_id = sorted(x for x in ap_ids if ('id="%s"' % x) not in html)
check('dom_ids', not no_id, '없는 id: %s' % (no_id[:5] if no_id else '%d개 모두 있음' % len(ap_ids)))
sub_sel = re.findall(r"sub\('[A-Za-z0-9_]+',\s*'([^']+)'", applier)
check('dom_subs', all(x in html for x in sub_sel) and len(sub_sel) >= 6,
      '하위 span 선택자 %d개' % len(sub_sel))
# ②-c ko 사전값 == 마크업 원래 글자 (한국어 화면이 한 글자도 바뀌지 않게)
import html as _H
def _inner(id_):
    m = re.search(r'<[a-z]+[^>]*id="%s"[^>]*>(.*?)</' % id_, html, re.S)
    if not m:
        return None
    return _H.unescape(re.sub(r'<[^>]+>', '', m.group(1))).strip()
_pairs = re.findall(r"(?:txt|html)\(\s*'([A-Za-z0-9_]+)',\s*'([A-Za-z0-9_]+)'", applier)
_dyn = {'tripCount', 'taxiHint', 'aiAns', 'recBigLabel', 'cleanSpeechBtn', 'aiCleanBtn',
        'photoFullRetakeBtn', 'sosCcHow', 'aiRingTx',
        'aiCfHint', 'noticeBody'}          # v164: <b>Account ID</b> 처럼 굵은 글씨 태그가 들어 있어 글자 비교에서 뺀다
_diff = [(i_, k, _inner(i_), KO.get(k)) for i_, k in _pairs
         if i_ not in _dyn and k in KO and _inner(i_) is not None and _inner(i_) != KO.get(k)]
check('ko_exact', not _diff, '한국어 사전값 = 마크업 글자 (%s)' % (_diff[:2] if _diff else '%d개 일치' % len(_pairs)))
check('dom_lang_es', "{code:'es', mm:'es', name:'스페인어'" in html, '언어 목록에 스페인어 있음')

# ================================================================
# ③ applyUiLang 연결
# ================================================================
print('\n[③ applyUiLang 연결]')
apply_fn = block('  function applyUiLang(code){', '\n  }\n', html.find('  function applyUiLang(code){'))
check('hook_call', 'v160ApplyExtraUi()' in apply_fn, 'applyUiLang 이 v160ApplyExtraUi 를 부른다')
check('hook_after_clean', apply_fn.index('paintAiConnectText') < apply_fn.index('v160ApplyExtraUi'),
      'AI 연결 글자 다음에 갈아 끼운다')
check('hook_guarded', 'typeof v160ApplyExtraUi' in apply_fn, '없으면 조용히 건너뛴다')

# ================================================================
# ④ 동적 목록 — 택시·대사관·장부·녹음이 사전을 쓰는가
# ================================================================
print('\n[④ 동적 목록]')
TAXI = block('  var TAXI_COUNTRIES = [', '  function taxiClose(){')
SOS = block('  var SOS_COUNTRIES = [', '  function sosClose(){')
LEDGER = block('  var JB_TRIP_KEY', '  /* ==== /v152 trip ledger ==== */')
REC = block('  function recStampLabel(ms){', '  function recOpen(){')
check('dyn_taxi_names', 'taxiCcName(' in TAXI and 'taxiVt(\'installed\'' in TAXI.replace('"', "'"),
      '택시 나라 이름·설치 배지도 화면 언어')
check('dyn_taxi_hint', 'taxiVt(\'taxiHintHere\'' in TAXI, '택시 안내 문구')
check('dyn_sos_names', 'sosCcName(' in SOS and 'sosEmbKey(' in SOS and 'sosLabKey(' in SOS,
      '대사관 이름·현지 번호 이름표')
check('dyn_sos_cards', "c[uiL] || c.en" in SOS, '긴급 카드 이름표도 화면 언어')
check('dyn_ledger', "vt('ldCount'" in LEDGER and "vt('ldEmpty'" in LEDGER and "vt('ldDelTitle'" in LEDGER,
      '지출 장부 합계·빈 안내·삭제 title')
check('dyn_receipt', "vtS('rcPicked'" in LEDGER and "vt('noFx'" in LEDGER, '영수증 합계·환율 안내')
check('dyn_rec', "'recPlaying' : 'recPlay'" in REC and "vt('recDel'" in REC and "v160T('recEmpty'" in REC and "v160T('recLabel'" in REC,
      '녹음 듣기·삭제·빈 목록')
check('dyn_pad', "vt('padMeaning'" in html and "vt('padNote'" in html, '낙서장 쓴글/뜻/메모 이름표')
check('dyn_verdict', "vt('rpRip'" in html and "vt('rpOk'" in html, '바가지 판정 배지')
check('dyn_mfu_es', "es:{ title:'🍽️ Menú'" in html, '메뉴 번역판 사전에 es 추가')
check('dyn_photo_label', "vt('pfReselect'" in html, '사진 다시 선택하기도 화면 언어')

# ================================================================
# ⑤ 실행 — QuickJS 로 6개 국어 갈아 끼우기
# ================================================================
print('\n[⑤ 실행 — 6개 국어]')
esprima.parseScript(V160)
check('js_syntax', True, 'esprima 통과')

HARNESS = r'''
/* ---------- 가짜 DOM ---------- */
var __els = {};
function mkEl(id){
  var e = {
    id: id, textContent: '', placeholder: '', title: '', alt: '', innerHTML: '',
    hidden: false, attrs: {}, subs: {}, options: [],
    setAttribute: function(k, v){ this.attrs[k] = String(v); },
    querySelector: function(sel){ return this.subs[sel] || null; }
  };
  __els[id] = e;
  return e;
}
function $(id){ return __els[id] || null; }
function pre(id, sub){
  var e = mkEl(id);
  if(sub) e.subs[sub] = { textContent: '' };
  return e;
}
/* 원래 마크업 글자 — 한국어에서 이 값으로 돌아와야 한다 */
var ORIG = {};
function orig(id, txt, sub){
  var e = pre(id, sub);
  if(sub){ e.subs[sub].textContent = txt; ORIG[id + sub] = txt; }
  else { e.textContent = txt; ORIG[id] = txt; }
  return e;
}
var IDS_TEXT = [
  ['topTaxiBtn', '🚕 택시'],
  ['mapSearchBtn', '검색'],
  ['mapLocBtn', '📍 내 위치'],
  ['mapExtLink', '🧭 길찾기'],
  ['mapCloseBtn', '지도 닫기'],
  ['todayRouteBtn', '🗺️ 오늘 동선 구글 지도로 보기'],
  ['tripClearBtn', '지우기'],
  ['setTitle', '⚙️ 설정'],
  ['setLead', '말한 그대로가 아니라, 알아들은 대로 다듬어서 번역해요.'],
  ['cleanDesc', '음…·어…·어…'],
  ['aiCleanDesc', '번역 전에 AI가 한 문장으로 고쳐 줘요.'],
  ['fxTitle', '💱 환율·통화'],
  ['fxHomeLab', '내 통화'],
  ['fxLocalLab', '현지 통화'],
  ['fxManualSave', '저장'],
  ['fxManualReset', '공식 환율'],
  ['setCloseBtn', '닫기'],
  ['cleanSpeechBtn', '🩹 말 보정 · 켜짐'],
  ['aiCleanBtn', '🤖 AI로 말 고쳐서 번역 · 꺼짐'],
  ['aiModalTitle', '🧳 여행 비서'],
  ['aiContext', '사진을 찍거나 앨범에서 고르면 여행에 필요한 설명을 음성으로 자세히 해드려요.'],
  ['aiSetupHint', 'AI는 자동 연결되어 있어요.'],
  ['aiMenuOrderBtn', '🍽️ 메뉴판 사진찍기'],
  ['aiReceiptBtn', '🧾 영수증 사진찍기'],
  ['aiLedgerBtn', '🧾 지출 합산 보기'],
  ['aiRipoffBtn', '💸 바가지 판독기'],
  ['aiClearBtn', '✕ 사진·메뉴 지우기'],
  ['aiSpeakBtn', '🔊 다시 듣기'],
  ['aiStopBtn', '🔇 멈추기'],
  ['aiMicBtn', '🎤 음성으로 추가 질문하기'],
  ['aiSendBtn', '질문'],
  ['aiMapBtn', '🗺️ 지도에서 보기'],
  ['aiLiveExplainBtn', '👀 지금 화면 설명'],
  ['aiLiveStopBtn', '✕ 끄기'],
  ['aiLangTitle', '설명 언어'],
  ['aiKeySave', '저장'],
  ['aiSettingsDoneBtn', '✓ 이 설정으로 시작하기'],
  ['aircHead', '🧾 영수증에서 읽은 지출 — 확인하고 고친 뒤 저장하세요'],
  ['aircShopLab', '가게 이름'],
  ['aircCurLab', '통화'],
  ['aircAmtLab', '금액'],
  ['aircItemsLab', '품목 요약'],
  ['aircDateLab', '날짜'],
  ['aircItemsHead', '✅ 품목을 체크하면 그 합계로 계산해요'],
  ['aircSaveBtn', '💾 지출 장부에 합산 저장'],
  ['aircCancelBtn', '✕ 취소'],
  ['jbLedgerTitle', '🧾 지출 합산'],
  ['jbLedgerCloseTop', '✕ 닫기'],
  ['jbLedgerSelDelBtn', '☑️ 선택 지우기'],
  ['jbLedgerAllDelBtn', '🗑️ 모두 지우기'],
  ['jbLedgerReceiptBtn', '🧾 영수증 사진찍기'],
  ['jbLedgerCloseBtn', '← 돌아가기'],
  ['gbDummy', ''],
  ['ripoffTitle', '💸 바가지 판독기'],
  ['ripoffHint', '물건·가격표를 찍거나, 가격을 적어 물어보세요 · 현지 보통 시세와 비교해 드려요'],
  ['ripoffCamBtn', '📷 사진 찍기'],
  ['ripoffAlbumBtn', '🖼️ 앨범에서 고르기'],
  ['ripoffAskBtn', '판정'],
  ['ripoffSpeakBtn', '🔊 다시 듣기'],
  ['ripoffStopBtn', '🔇 멈추기'],
  ['taxiTitle', '🚕 택시 부르기'],
  ['taxiHint', '📍 지금 있는 나라는 태국 이에요'],
  ['taxiShotBtn', '📸 예약 캡처 · 호텔 사진 불러오기'],
  ['taxiSpeakBtn', '🔊 읽어 주기'],
  ['taxiSayHint', '🔊 문장을 누르면 도착지 언어 목소리로 읽어 줘요'],
  ['topNoticeBtn', '📢'],
  ['noticeTitle', '📢 공지사항'],
  ['noticeCloseBtn', '닫기'],
  ['camHandle', '📷 카메라'],
  ['mapDistHead', '🚕 목적지까지 거리'],
  ['sosTitle', '🆘 긴급 · 대사관'],
  ['sosHint', '전화가 안 될 때는 아래 영사콜센터 · 카카오톡으로 연락하세요'],
  ['sosCcTitle', '🇰🇷 24시간 외교부 영사안전콜센터'],
  ['sosCardsTitle', '💬 보여 주면 바로 통하는 긴급 카드'],
  ['photoFullBackBtn', '← 되돌아가기'],
  ['photoFullHint', '사진을 읽는 동안 잠시만 기다려 주세요'],
  ['photoFullSpeakBtn', '🔊 다시 듣기'],
  ['photoFullStopBtn', '🔇 멈추기'],
  ['photoFullAskBtn', '🎤 추가 질문'],
  ['photoFullSendBtn', '질문'],
  ['photoFullRingTx', '📷 사진을 읽고 있어요 · 0%'],
  ['liveFullHint', '👀 이 화면 설명을 누르면 지금 비추는 것을 말로 설명해 드려요'],
  ['liveFullExplainBtn', '👀 이 화면 설명'],
  ['liveFullAskBtn', '🎤 음성 질문하기'],
  ['liveFullSpeakBtn', '🔊 다시 듣기'],
  ['liveFullStopBtn', '🔇 멈추기'],
  ['liveFullCloseBtn', '✕ 끄기'],
  ['liveFullSendBtn', '질문'],
  ['liveFullRingTx', '👀 이 화면을 보고 있어요 · 0%'],
  ['menuFullTitle', '🍽️ 메뉴 번역판'],
  ['menuFullSub', '체크하고 수량·옵션을 고르세요'],
  ['menuFullTopClose', '✕ 닫기'],
  ['mfcTaxLab', '세금'],
  ['mfcTipLab', '팁'],
  ['menuFullSaveBtn', '💾 이 내역 저장'],
  ['menuFullOrderBtn', '📋 주문표 크게 보기'],
  ['menuFullRetakeBtn', '📷 다시 찍기'],
  ['menuFullCloseBtn', '✕ 닫기'],
  ['padHandle', '✏️ 낙서장'],
  ['padCloseBtn', '✕ 닫기'],
  ['padW3', '가는 펜'],
  ['padW8', '굵은 펜'],
  ['padEraseBtn', '🧽 지우개'],
  ['padClearBtn', '🗑️ 전체 지우기'],
  ['padTrBtn', '🔍 쓴 글씨 번역'],
  ['padSaveBtn', '📸 사진첩 저장'],
  ['recHandle', '🎙️ 녹음기'],
  ['recCloseBtn', '✕ 닫기'],
  ['recHint', '녹음은 이 폰 안(앱 폴더)에만 저장돼요'],
  ['recSavedLab', '저장된 녹음'],
  ['recBigLabel', '🔴 녹음 시작'],
  ['transitSosBtn', '🆘 이 나라 대사관·긴급번호 보기'],
  ['bigShowHint', '닫기 버튼을 누르면 원래 화면으로 돌아가요'],
  ['bigShowCloseBtn', '✕ 닫기']
];
for(var q = 0; q < IDS_TEXT.length; q++) orig(IDS_TEXT[q][0], IDS_TEXT[q][1]);
/* 하위 span */
orig('swipeHintLeft', '대화', '.shlabel');
/* v178: 📷 카메라 번역 · 🖼️ 앨범 번역은 번역기 첫 화면(#v178CamBtn · #v178AlbumBtn) 버튼으로 옮겼다.
   그 두 버튼은 하위 span 없이 글자 하나라 이 사전 검사 대신 v178ApplyLang 이 화면 언어로 칠한다. */
orig('aiLiveBtn', '라이브', '.aiglab');
orig('padHead', '✏️ 낙서장', '.tooltitle');
orig('recHead', '🎙️ 녹음기', '.tooltitle');
/* placeholder */
var PH = [['mapQuery','장소 검색 (예: 방콕 역, 약국)'], ['fxManualInput','수동 환율'],
          ['aiInput','궁금한 점을 말하거나 적어 주세요'], ['aircShop','가게 이름'],
          ['aircItems','무엇을 샀는지'], ['ripoffText','예: 망고 한 봉지 120밧'],
          ['photoFullInput','이 사진에 대해 궁금한 점'], ['liveFullInput','이 화면에 대해 궁금한 점']];
for(var p = 0; p < PH.length; p++){ var e = pre(PH[p][0]); e.placeholder = PH[p][1]; }
/* 긴급 카드 안내(굵은 글씨 포함) · 사진 다시 찍기 */
pre('sosCcHow');
pre('photoFullRetakeBtn').textContent = '📷 다시 찍기';
/* 지도·택시 화면 언어 */
pre('mapVoiceLang'); pre('mapVoiceBtn'); pre('mapCloseBtn'); pre('aiSettingsBtn'); pre('aiCloseBtn');
pre('fxHomeSel'); pre('fxLocalSel'); pre('menuFullTax'); pre('menuFullTip'); pre('ripoffMicBtn');
pre('padInk0'); pre('padInk1'); pre('padInk2'); pre('taxiCloseTop'); pre('taxiCloseBtn');
pre('sosCloseTop'); pre('sosCloseBtn'); pre('ripoffCloseTop'); pre('ripoffCloseBtn');
pre('photoFullImg'); pre('taxiPic'); pre('aiThumb'); pre('aiMapBtn');
pre('aiProviderSel').options = [{textContent:''},{textContent:''}];
/* 동적 목록이 쓰는 그릇 (이 검사는 그리지 않는다) */
pre('tripCount'); pre('aiAns'); pre('aiMenuHead'); pre('aiMenuMakeBtn'); pre('aiRingTx');
pre('aiKeyInput'); pre('aiKeyMine'); pre('aiKeyClearBtn'); pre('aiCfLicenseBtn');
pre('bigRotateBtn'); pre('aig');
var window = {};
var localStorage = { getItem: function(){ return null; }, setItem: function(){}, removeItem: function(){} };
var uiLang = 'ko';
var cleanSpeechPref = true, aiCleanPref = false;
'''

TESTS = r'''
function t(name, val){ r[name] = val; }
var r = {};

function snap(){
  var out = {};
  for(var id in __els){
    var e = __els[id];
    out[id] = String(e.textContent || '');
    if(e.placeholder) out[id + '.ph'] = String(e.placeholder);
    if(e.title) out[id + '.title'] = String(e.title);
    if(e.innerHTML) out[id + '.html'] = String(e.innerHTML);
    for(var sel in e.subs) out[id + sel] = String(e.subs[sel].textContent || '');
  }
  return out;
}
var HANGUL = /[가-힣]/;
var KO_SKIP = { sosCcHow: 1 };      // 카카오톡 검색어는 한국어 그대로 (일부러 남긴 자리)

function runLang(code){
  uiLang = code;
  v160ApplyExtraUi();
  return snap();
}

/* ko — 원래 한국어 그대로 복원 */
var sKo = runLang('ko');
t('ko_restore_top', sKo['topTaxiBtn'] == '🚕 택시');
t('ko_restore_search', sKo['mapSearchBtn'] == '검색');
t('ko_restore_setting', sKo['setTitle'] == '⚙️ 설정');
t('ko_restore_hint', sKo['liveFullHint'] == '👀 이 화면 설명을 누르면 지금 비추는 것을 말로 설명해 드려요');
t('ko_restore_swipe', sKo['swipeHintLeft.shlabel'] == '대화');
t('ko_restore_ph', sKo['mapQuery.ph'] == '장소 검색 (예: 방콕 역, 약국)');
t('ko_restore_clean', sKo['cleanSpeechBtn'] == '🩹 말 보정 · 켜짐');
t('ko_restore_pad', sKo['padHead.tooltitle'] == '✏️ 낙서장');
t('ko_restore_local', sKo['fxHomeLab'] == '내 통화');
t('ko_restore_emb', sKo['sosCcTitle'] == '🇰🇷 24시간 외교부 영사안전콜센터');

/* 6개 국어 — 한글이 남지 않는다 */
var LANGS = ['en', 'ja', 'zh', 'th', 'vi', 'es'];
var left = {}, sample = {}, diff = {};
for(var i = 0; i < LANGS.length; i++){
  var L = LANGS[i];
  var s = runLang(L);
  var bad = [], same = 0, seen = 0;
  for(var k in s){
    var id = String(k).split('.')[0].split('.shlabel')[0];
    if(KO_SKIP[id]) continue;
    if(!s[k]) continue;
    seen++;
    if(HANGUL.test(s[k])) bad.push(k + '=' + s[k].slice(0, 24));
    if(s[k] === sKo[k]) same++;
  }
  left[L] = bad.slice(0, 6).join(' | ');
  diff[L] = seen - same;
  sample[L] = s['topTaxiBtn'] + ' / ' + s['mapSearchBtn'] + ' / ' + s['setTitle'] + ' / ' + s['padTrBtn'];
  t('no_korean_' + L, bad.length === 0);
  t('changed_' + L, (seen - same) >= 100);
  /* 그 언어의 대표 글자 — ko 와 다른가 */
  t('top_' + L, s['topTaxiBtn'] !== sKo['topTaxiBtn']);
  t('taxi_title_' + L, s['taxiTitle'] !== sKo['taxiTitle']);
  t('sos_title_' + L, s['sosTitle'] !== sKo['sosTitle']);
  t('pad_title_' + L, s['padHead.tooltitle'] !== sKo['padHead.tooltitle']);
}
t('left', JSON.stringify(left));
t('diff', JSON.stringify(diff));
t('sample', JSON.stringify(sample));

/* 사전 값이 7개 국어로 서로 다른가 (같은 값만 있으면 번역이 안 된 것) */
var keys7 = 0, allDiff = 0;
for(var kk in V160_T){
  keys7++;
  var vals = {}, uniq = 0;
  for(var j = 0; j < V160_LANGS.length; j++){ if(!vals[V160_T[kk][V160_LANGS[j]]]){ vals[V160_T[kk][V160_LANGS[j]]] = 1; uniq++; } }
  if(uniq >= 4) allDiff++;
}
t('keys7', keys7);
t('uniq4', allDiff);

/* v160T(키, 기본값) — 사전에 없는 키는 넘겨준 말 */
uiLang = 'ja';
t('fallback', v160T('없는키', '기본말') === '기본말');
t('fmt', v160F('tripCount', {n: 3}) === '今日 3 か所');
uiLang = 'ko';
t('fmt_ko', v160F('tripCount', {n: 3}) === '오늘 기록 3곳');

JSON.stringify(r);
'''

JS = HARNESS + V160 + TESTS
res = json.loads(quickjs.Context().eval(JS))

check('run_ko_top', res.get('ko_restore_top') is True, 'ko → 🚕 택시')
check('run_ko_search', res.get('ko_restore_search') is True, 'ko → 검색')
check('run_ko_setting', res.get('ko_restore_setting') is True, 'ko → ⚙️ 설정')
check('run_ko_hint', res.get('ko_restore_hint') is True, 'ko → 라이브 안내')
check('run_ko_swipe', res.get('ko_restore_swipe') is True, 'ko → 대화')
check('run_ko_ph', res.get('ko_restore_ph') is True, 'ko → 장소 검색 placeholder')
check('run_ko_clean', res.get('ko_restore_clean') is True, 'ko → 말 보정 · 켜짐')
check('run_ko_pad', res.get('ko_restore_pad') is True, 'ko → ✏️ 낙서장')
check('run_ko_local', res.get('ko_restore_local') is True, 'ko → 내 통화')
check('run_ko_emb', res.get('ko_restore_emb') is True, 'ko → 🇰🇷 24시간 …')

for L in ['en', 'ja', 'zh', 'th', 'vi', 'es']:
    check('run_no_korean_%s' % L, res.get('no_korean_' + L) is True, (res.get('left') or ''))
for L in ['en', 'ja', 'zh', 'th', 'vi', 'es']:
    check('run_changed_%s' % L, res.get('changed_' + L) is True, res.get('diff', ''))

samples = json.loads(res.get('sample') or '{}')
for L, val in samples.items():
    print('       %-3s %s' % (L, val))

check('run_keys7', res.get('keys7', 0) >= 225, '%d 개 문구' % res.get('keys7', 0))
check('run_uniq', res.get('uniq4', 0) >= 200, '4개 이상 서로 다른 말: %d' % res.get('uniq4', 0))
check('run_fallback', res.get('fallback') is True, '사전에 없으면 기본값')
check('run_fmt', res.get('fmt') is True, 'v160F {n} 치환 (ja)')
check('run_fmt_ko', res.get('fmt_ko') is True, 'v160F {n} 치환 (ko)')

# ================================================================
# ⑥ 버전 · 파일
# ================================================================
print('\n[⑥ 버전 · 파일]')
check('ver_code', 'versionCode = 184' in gradle, 'versionCode 160')
check('ver_name', 'versionName = "1.8.4"' in gradle, 'versionName 1.6.1')
check('ver_footer', 'June bee Version 1.8.4' in html, '하단 1.6.1')
check('ver_old_gone', 'versionCode = 159' not in gradle and 'June bee Version 1.5.9' not in html, '예전 159 없음')

same = False
try:
    same = open(ASSETS, 'rb').read() == open(path, 'rb').read()
except Exception:
    same = False
check('assets_same', same, 'assets/index.html 과 바이트 동일')

# ================================================================
print('\n%d개 검사 · 실패 %d' % (checks[0], len(fails)))
if fails:
    print('실패:', ', '.join(fails))
    sys.exit(1)
print('전부 통과 ✅')
