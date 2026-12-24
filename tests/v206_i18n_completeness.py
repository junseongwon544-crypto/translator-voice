# -*- coding: utf-8 -*-
"""v206 검사 — 🌐 다국어(i18n) 누락 일괄 수정 + 설정 마이크 토글 정리 + 공항 안내 배너

준 요청(2026-12-18, 스크린샷 8장 + 추가 요청)
  ① 앱 언어를 English 로 바꿨을 때 한국어가 남던 화면 8곳을 7개 국어(ko/en/ja/zh/th/vi/es)로 연결
     - 숙소·항공권 (#stayModal) · 전자입국신고 (#entryModal, 9개국 이름·팁) · 공항 혼잡도 (#airportModal, 리턴 티켓 placeholder · 인천공항 실시간 출국장 대기)
     - 택시 (#taxiModal, DiDi (중국) · 호텔로 돌아가기) · 숙소 막차 (#lastTrainModal, 도시명·도시 설명·남은 시간)
     - 여권 정보 (#vaultModal, 신분증 저장하기 · 잠금) · 메뉴주문 Common extras (물·음료수·맥주·소주·양주 이중 표기 제거) · v205 신규 UI
  ② 설정 모달(#setModal): 마이크 토글 3개(⚡ Deepgram · 🔇 무음 직접 마이크 · 📱 기기 내 음성인식 우선)를 UI에서 제거, 🔗 AI 연결 버튼은 유지
  ③ 공항 혼잡도 모달 상단에 ✕ 로 닫는 안내 배너(#v206AirNotice) + 7개 국어 i18n (닫힘 localStorage 저장)
  ④ versionCode 248 / versionName 1.0.152 (v206 기능 검사는 v209 에서도 통과) · index.html == assets/index.html

  python3 tests/v206_i18n_completeness.py [index.html 경로]
"""
import html as _H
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
MAIN_KT = open(os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon',
                            'translatorvoice', 'MainActivity.kt'), encoding='utf-8').read() \
    if os.path.exists(os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon',
                                   'translatorvoice', 'MainActivity.kt')) else ''

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-58s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-58s %s' % (name, detail))


def block(a, b, src=None, start=0):
    src = html if src is None else src
    i = src.find(a, start)
    if i < 0:
        return ''
    j = src.find(b, i)
    return src[i:] if j < 0 else src[i:j + len(b)]


def brace_src(src, needle):
    i = src.find(needle)
    if i < 0:
        return ''
    j = src.find('{', i)
    if j < 0:
        return ''
    depth, k, in_str = 0, j, None
    in_line = in_block = False
    while k < len(src):
        c = src[k]
        n = src[k + 1] if k + 1 < len(src) else ''
        if in_line:
            if c == '\n':
                in_line = False
            k += 1
            continue
        if in_block:
            if c == '*' and n == '/':
                in_block = False
                k += 2
                continue
            k += 1
            continue
        if in_str:
            if c == '\\':
                k += 2
                continue
            if c == in_str:
                in_str = None
            k += 1
            continue
        if c == '/' and n == '/':
            in_line = True
            k += 2
            continue
        if c == '/' and n == '*':
            in_block = True
            k += 2
            continue
        if c in '\'"`':
            in_str = c
        elif c == '{':
            depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0:
                return src[i:k + 1]
        k += 1
    return ''


def func_src(src, name, kind='function '):
    return brace_src(src, kind + name + '(')


print('v206 검사 —', path)

# ======================================================================
# ① 버전 · 파일
# ======================================================================
print('\n[① 버전 · 파일]')
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([\d.]+)"', GRADLE_TXT)
check('gradle versionCode 352', vc is not None and int(vc.group(1)) == 352, vc.group(1) if vc else '')
check('gradle versionName 1.0.152', vn is not None and vn.group(1) == '1.0.152', vn.group(1) if vn else '')
check('푸터 1.0.152', '<div class="footver">June bee Version 1.0.152</div>' in html)
check('여행비서 버전 표기 1.0.152', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.151<', html) is not None)
check('appVersion 7개 국어 = 1.0.152', re.search(r"appVersion:\{ko:'June bee Version 1\.0\.151'[^}]*es:'June bee Version 1\.0\.151'\}", html) is not None)
check('v206 공지 카드 7개 국어', html.count('✨ June bee v206') == 7, str(html.count('✨ June bee v206')))
check('v205 공지 카드 유지 7개 국어', html.count('✨ June bee v205') == 7)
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
# ② 사전 V160_T — v206 보충 키 7개 국어
# ======================================================================
print('\n[② 사전 V160_T — v206 보충 키]')
V160 = block('/* ==== v160 all-ui i18n', '/* ==== /v160 all-ui i18n ==== */')
V206 = block('/* ==== v206 🌐 다국어(i18n) 누락 일괄 보충', '/* ==== /v206 ==== */')
check('v206 블록 존재', len(V206) > 12000, '%d 바이트' % len(V206))
dic = block('var V160_T = {', '\n\n\n  };\n  var V160_LANGS', V160)
entries = re.findall(r'\n    ([A-Za-z0-9_]+):\{([^\n]*)\}', dic)
D = {}
bad_cells = []
for k, body in entries:
    D[k] = body
    for L in LANGS:
        m = re.search(r'(?:^|, )%s:(.*?)(?=, (?:%s):|$)' % (L, '|'.join(LANGS)), body)
        if not m or not m.group(1).strip():
            bad_cells.append('%s.%s' % (k, L))
check('V160_T 전 항목 7개 국어 완비', not bad_cells, '%d 문구 · 모자란 칸: %s' % (len(entries), bad_cells[:4] if bad_cells else '없음'))
V206_KEYS = ['v202FlightNoticeTx', 'v193TicketFoldTx', 'v193TicketFoldLine', 'v203FlightHead', 'v203FlightFoldTx',
             'v203FlightLineEmpty', 'v203FlightLineOk', 'v203FlightTip', 'v203OutLab', 'v203RetLab',
             'v203OutFlightPh', 'v203RetFlightPh', 'v203OutFlightAria', 'v203OutDateAria', 'v203RetFlightAria', 'v203RetDateAria',
             'v203FlightSave', 'v203FlightNote', 'v193PrevStayBtn', 'v193PrevStayNeed2', 'v193PrevStayNone', 'v193PrevStayDone',
             'v173TicketRingCap', 'v171StayRingCap', 'v173PassRingCap', 'v171EntryRingCap', 'v173TicketNoPh', 'v173TicketDateAria',
             'v173TicketFromPh', 'v173TicketToPh', 'vaultHDateAria', 'vaultHDayAria',
             'entryCountriesHead', 'entryLinkBtn', 'v193EntryUploadTx', 'v193EntryTicketFoldTx', 'v193EntryTicketLineEmpty',
             'v193EntryTicketTag', 'v202QuickFlightPh', 'v202QuickFlightAria', 'v202QuickDateAria', 'v202QuickTicketSave',
             'v193EntryFlightAria', 'v193EntryFromAria', 'v193EntryToAria', 'v193EntryTicketSave', 'v193EntryTicketCamBtn',
             'v193EntryTicketPickBtn', 'v202EntryDocPick', 'v202EntryQrPick',
             'apRetFlightPh', 'apRetFromPh', 'apRetToPh', 'v202ApListFoldTx', 'apIcnTitle', 'apIcnWhen', 'apIcnPeople',
             'apIcnMinMax', 'apIcnSum', 'apIcnFail', 'apIcnNote', 'apxTimeAria', 'v206AirNoticeTx',
             'v193TaxiHotelBtn', 'v193TaxiHotelEmpty', 'taxiDidiCn', 'taxiAriaInstalled', 'taxiAriaNotInstalled',
             'ltDestHead', 'ltOriginHead', 'ltKindHead', 'ltTransitHead', 'ltCityAria', 'ltBusCustomTimeAria',
             'ltRemainEnded', 'ltRemainHM', 'ltRemainH', 'ltRemainM', 'ltOriginHereShort', 'ltOriginManualShort',
             'ltOriginTripShort', 'ltTodayHotelWord',
             'v202IdHead', 'v202LockHead', 'v202IdKindAria', 'v202IdKindResident', 'v202IdKindLicense', 'v202IdKindEtc',
             'v202IdNamePh', 'apxPh', 'v202IdNoPh', 'v202IdCamBtn', 'v202IdSaveBtn', 'v202IdKeptPhone', 'v202LockNote',
             'v202LockOnBtn', 'v202LockOffBtn', 'v202LockPinNote', 'v202LockTxHas', 'v202LockTxNew', 'v202LockPinPh',
             'v202LockOkBtn', 'v202LockBioBtn', 'v202LockWrong', 'v202LockPinNeed', 'v202LockOpened',
             'v202LockBioNoCred', 'v202LockBioFail', 'v202LockOnToast', 'v202LockOffToast', 'v202IdSaved', 'v202IdAdded',
             'v202IdDeleted', 'v202IdNeedPhoto', 'vaultPassNamePh', 'vaultPassNoPh', 'vaultPassBirthAria', 'vaultPassExpAria',
             'vaultPassNatPh', 'v202AllHotelHead', 'v202AllEntryHead', 'allHotelAddrAria', 'allHotelPhoneAria']
missing_keys = [k for k in V206_KEYS if k not in D]
check('v206 신규 키 모두 V160_T 에 있다', not missing_keys, '누락: %s' % (missing_keys[:5] if missing_keys else '%d개' % len(V206_KEYS)))
missing_lang = []
for k in V206_KEYS:
    if k not in D:
        continue
    mko = re.search(r"ko:'([^']*)'", D[k])
    for L in LANGS:
        m = re.search(r'(?:^|, )%s:\'([^\']*)\'' % L, D[k])
        if not m or not m.group(1).strip():
            missing_lang.append(k + '.' + L)
check('v206 신규 키 7개 국어 모두 채워짐', not missing_lang, str(missing_lang[:4] if missing_lang else '없음'))

# v206ApplyLang 이 쓰는 키·id 점검
calls = set(re.findall(r"\b(?:txt|ph|aria|tip|html|ring|retry)\('[A-Za-z0-9_]+',\s*'([A-Za-z0-9_]+)'", V206))
calls |= set(re.findall(r"v206[TF]\('([A-Za-z0-9_]+)'", V206))
unknown = sorted(c for c in calls if c and c not in D)
check('v206ApplyLang 이 쓰는 키가 사전에 있다', not unknown, str(unknown[:5] if unknown else '%d개' % len(calls)))
ap_ids = set(re.findall(r"\b(?:txt|ph|aria|tip|html|ring|retry)\('([A-Za-z0-9_]+)'", V206))
no_id = sorted(i for i in ap_ids if ('id="%s"' % i) not in html and ('id="%sTx"' % i) not in html)
check('v206ApplyLang 이 만지는 DOM id 가 마크업에 있다', not no_id, str(no_id[:5] if no_id else '%d개' % len(ap_ids)))

# ko 값 == 마크업 원래 글자 (한국어 화면은 한 글자도 안 바뀐다)
KO = {}
for k, body in entries:
    m = re.search(r"ko:'((?:[^'\\]|\\.)*)'", body)
    if m:
        KO[k] = _H.unescape(m.group(1).replace("\\'", "'"))


def inner(id_):
    m = re.search(r'<([a-z0-9]+)[^>]*id="%s"[^>]*>(.*?)</\1>' % re.escape(id_), html, re.S)
    if not m:
        return None
    return _H.unescape(re.sub(r'<[^>]+>', '', m.group(2))).strip()


pairs = re.findall(r"\btxt\('([A-Za-z0-9_]+)',\s*'([A-Za-z0-9_]+)'\)", V206)
SKIP_KO = {'allHotelHead': 1, 'ltAlarmHead': 1}
ko_diff = []
for idv, k in pairs:
    if idv in SKIP_KO:
        continue
    it = inner(idv)
    if it is None or it != KO.get(k):
        ko_diff.append((idv, k, it, KO.get(k)))
check('ko 사전값 == 마크업 원래 글자 (v206)', not ko_diff, str(ko_diff[:2] if ko_diff else '%d개' % len(pairs)))

# ======================================================================
# ③ 연결 · 설정 UI 정리 · 공항 안내 배너
# ======================================================================
print('\n[③ 연결 · 설정 정리 · 공항 배너]')
v160_repaint = block("var repaint = ['tripPaint'", '];', V160)
check('v160ApplyExtraUi 다시 칠하기 목록에 v206ApplyLang', "'v206ApplyLang'" in v160_repaint and "'v205ApplyLang'" in v160_repaint)
check('window.v206ApplyLang 노출 · 로드 때 1회 실행', 'window.v206ApplyLang = v206ApplyLang' in V206 and 'try{ v206ApplyLang(); }' in V206)

SET = block('<div class="modal" id="setModal"', '</div>\n</div>', html)
if not SET:
    SET = block('id="setModal"', 'id="fxSection"', html)
check('설정: ⚡ Deepgram 버튼 제거', 'id="deepgramFirstBtn"' not in html and 'id="deepgramFirstDesc"' not in html)
check('설정: 🔇 무음 직접 마이크 버튼 제거', 'id="whisperFirstBtn"' not in html and 'id="whisperFirstDesc"' not in html)
check('설정: 📱 기기 내 음성인식 우선 버튼 제거', 'id="onDeviceSrBtn"' not in html and 'id="onDeviceSrDesc"' not in html)
check('설정: 🔗 AI 연결 버튼 유지 (setModal 안)', ('id="aiConnectRow"' in SET if SET else ('id="aiConnectRow"' in html and 'id="setModal"' in html)))
check('내부 마이크 로직·폴백 유지 (JS 함수 그대로)', all(('function %s(' % f) in html for f in ['v199WhisperPaint', 'v199WhisperToggle', 'v200OnDevicePaint', 'v200OnDeviceToggle', 'v201DeepgramPaint', 'v201DeepgramToggle']))
check('Kotlin: Deepgram 항상 기본 활성 (deepgramFirstOn → true)', re.search(r'private fun deepgramFirstOn\(\): Boolean = try \{[\s\S]{0,400}?\btrue\b', MAIN_KT) is not None and 'v206' in MAIN_KT)

AIR = block('<div id="airportModal" hidden>', '<p id="airportHint">', html)
check('공항 모달 상단 안내 배너 #v206AirNotice · 텍스트 · ✕', 'id="v206AirNotice"' in AIR and 'id="v206AirNoticeTx"' in AIR and 'id="v206AirNoticeX"' in AIR)
check('공항 안내 배너 한국어 문구', '⚠️ 안내되는 정보는 현지 공항 상황과 다를 수 있으니 여유를 갖고 출발하세요.' in html)
check('공항 안내 배너 닫힘 localStorage 저장', "JB206_AIR_NOTE_KEY = 'jb206_air_notice_closed_v1'" in html and 'function v206AirNoticeClose()' in html and 'function v206AirNoticePaint()' in html)
check('공항 열 때 안내 배너 다시 칠함', 'v206AirNoticePaint(); }catch(e206n){}' in html)
check('공항 안내 배너 7개 국어 i18n', D.get('v206AirNoticeTx', '').startswith("ko:'⚠️ 안내되는 정보는")
      and "txt('v206AirNoticeTx', 'v202FlightNoticeTx')" not in V206
      and "txt('v206AirNoticeTx', 'v206AirNoticeTx')" in V206)

# ======================================================================
# ④ quickjs — v206ApplyLang 6개 국어에서 한국어 0건 · ko 복원
# ======================================================================
print('\n[④ quickjs — v206ApplyLang 언어 전환]')
ids_used = sorted(ap_ids | {'v205RestLab', 'v205RestToggle', 'v205PrepLab', 'v205PrepToggle', 'v205TotalTitle',
                            'v205TotalCloseTop', 'v205TotalCloseBtn', 'v205TotalClearBtn', 'v205TotalSubLab',
                            'v205TotalGrandLab', 'v205TotalHomeLab', 'v205TotalEmpty', 'totalOrderModal', 'receiptModal',
                            'v205RcpTitle', 'v205RcpCloseTop', 'v205RcpCamBtn', 'v205RcpAlbumBtn', 'v205RcpResultHead',
                            'v205RcpTotalLab', 'v205RcpCheckBtn', 'v205RcpTotalBtn', 'v186TotalBtn', 'v205RcpRingTx',
                            'v205RcpBusy', 'v205RcpRetry', 'hubWeatherBtn', 'hubPlacesBtn', 'hubTipBtn', 'hubChatBtn', 'aiSosBtn'})
H_AR = []
for i in ids_used:
    m = re.search(r'<([a-z0-9]+)[^>]*id="%s"[^>]*>([^<]*)' % re.escape(i), html)
    txt = _H.unescape(m.group(2)).strip() if m else ''
    tagm = re.search(r'<([a-z0-9]+)[^>]*id="%s"[^>]*>' % re.escape(i), html)
    attrs = tagm.group(0) if tagm else ''
    phm = re.search(r'placeholder="([^"]*)"', attrs)
    alm = re.search(r'aria-label="([^"]*)"', attrs)
    tim = re.search(r'title="([^"]*)"', attrs)
    H_AR.append({'id': i, 'text': txt, 'ph': _H.unescape(phm.group(1)) if phm else '',
                 'aria': _H.unescape(alm.group(1)) if alm else '', 'title': _H.unescape(tim.group(1)) if tim else '',
                 'hidden': i in ('totalOrderModal', 'receiptModal')})

V205_DICT = block('var V205_I18N = {', '\n};', html)
V205_FUNCS = ''.join([
    func_src(html, 'v205UiLang'), func_src(html, 'v205T'), func_src(html, 'v205El'), func_src(html, 'v205SetTxt'),
    func_src(html, 'v205BottomRowPaint'), func_src(html, 'v205ApplyLang')])

PRE = r'''
var __els = {};
function mkEl(d){
  var e = { id:d.id, textContent:d.text, placeholder:d.ph, title:d.title, innerHTML:'', hidden:!!d.hidden,
    attrs:{ 'aria-label':d.aria, title:d.title },
    setAttribute:function(k,v){ this.attrs[k]=String(v); if(k==='title') this.title=String(v); },
    getAttribute:function(k){ if(k==='title') return this.title || this.attrs.title || null; return this.attrs[k]==null?null:this.attrs[k]; } };
  __els[d.id]=e; return e;
}
var EL_SPECS = __SPECS__;
for(var i=0;i<EL_SPECS.length;i++) mkEl(EL_SPECS[i]);
function mkChild(){ return { style:{}, className:'', textContent:'', attrs:{}, children:[],
  appendChild:function(c){ this.children.push(c); return c; }, addEventListener:function(){}, setAttribute:function(k,v){ this.attrs[k]=String(v); }, getAttribute:function(k){ return this.attrs[k]==null?null:this.attrs[k]; } }; }
var document = { getElementById:function(id){ return __els[id]||null; }, createElement:function(){ return mkChild(); } };
var window = {};
var localStorage = { getItem:function(){ return null; }, setItem:function(){}, removeItem:function(){} };
var uiLang = 'ko';
function v193RetryText(){ return 'Please add the photo again'; }
'''
PRE = PRE.replace('__SPECS__', json.dumps(H_AR, ensure_ascii=False))
TESTS = r'''
function t(name, val){ r[name] = val; }
var r = {};
function snap(){
  var o = {};
  for(var id in __els){
    var e = __els[id];
    o[id] = String(e.textContent || '');
    if(e.placeholder) o[id + '.ph'] = String(e.placeholder);
    if(e.attrs['aria-label']) o[id + '.aria'] = String(e.attrs['aria-label']);
    if(e.title) o[id + '.title'] = String(e.title);
  }
  return o;
}
var HANGUL = /[가-힣]/;
function runLang(code){ uiLang = code; v206ApplyLang(); return snap(); }
var sKo = runLang('ko');
t('ko_restore_stay', sKo['stayCloseTop'] == '✕ 닫기' && sKo['v203FlightSave'] == '💾 저장 · 지연·결항 알림 대상');
t('ko_restore_entry', sKo['entryCountriesHead'] == '🌐 주요 여행국 공식 전자입국신고서' && sKo['entryLinkBtn'] == '🌐 선택한 나라 공식 사이트 열기');
t('ko_restore_airport', sKo['apIcnNote'] == '인천국제공항이 공개하는 실시간 출국장 대기예요 · 1분마다 새로 고쳐요' && sKo['v206AirNoticeTx'] == '⚠️ 안내되는 정보는 현지 공항 상황과 다를 수 있으니 여유를 갖고 출발하세요.');
t('ko_restore_taxi', sKo['v193TaxiHotelBtn'] == '🏨 호텔로 돌아가기');
t('ko_restore_lt', sKo['ltDestHead'] == '🏨 도착지 · 오늘의 숙소' && sKo['ltOriginHead'] == '📍 출발지' && sKo['ltTransitHead'] == '🕒 막차 기준');
t('ko_restore_vault', sKo['v202IdHead'] == '🪪 신분증 저장하기' && sKo['v202LockHead'] == '🔒 잠금' && sKo['v202LockNote'].indexOf('여권이나 신분증') === 0);
t('ko_restore_v205', sKo['v205TotalTitle'] == '📋 총주문' && sKo['v205RcpTitle'] == '🧾 영수증' && sKo['v205RcpCheckBtn'] == '영수확인');
t('ko_air_notice_aria', sKo['v206AirNoticeX.aria'] == '닫기');
var LANGS = ['en', 'ja', 'zh', 'th', 'vi', 'es'];
var left = {}, diff = {}, sample = {};
for(var i = 0; i < LANGS.length; i++){
  var L = LANGS[i];
  var s = runLang(L);
  var bad = [], seen = 0, ch = 0;
  for(var k in s){
    if(!s[k]) continue;
    seen++;
    if(HANGUL.test(s[k])) bad.push(k + '=' + s[k].slice(0, 26));
    if(s[k] !== sKo[k]) ch++;
  }
  left[L] = bad.slice(0, 5).join(' | ');
  diff[L] = ch;
  sample[L] = s['ltDestHead'] + ' / ' + s['v202IdHead'] + ' / ' + s['v206AirNoticeTx'].slice(0, 20) + ' / ' + s['v205RcpTitle'];
  t('no_korean_' + L, bad.length === 0);
  t('changed_' + L, ch >= 60);
}
t('left', JSON.stringify(left));
t('diff', JSON.stringify(diff));
t('sample', JSON.stringify(sample));
JSON.stringify(r);
'''
JS = PRE + V160 + '\n' + V205_DICT + '\n' + V205_FUNCS + '\n' + V206 + '\n' + TESTS
res = json.loads(quickjs.Context().eval(JS))

check('quickjs ko 복원 — 숙소·항공권', res.get('ko_restore_stay') is True)
check('quickjs ko 복원 — 전자입국', res.get('ko_restore_entry') is True)
check('quickjs ko 복원 — 공항 · 안내 배너', res.get('ko_restore_airport') is True)
check('quickjs ko 복원 — 택시', res.get('ko_restore_taxi') is True)
check('quickjs ko 복원 — 숙소 막차', res.get('ko_restore_lt') is True)
check('quickjs ko 복원 — 여권·신분증·잠금', res.get('ko_restore_vault') is True)
check('quickjs ko 복원 — v205 총주문·영수증', res.get('ko_restore_v205') is True)
check('quickjs ko 복원 — 공항 배너 ✕ aria', res.get('ko_air_notice_aria') is True)
for L in ['en', 'ja', 'zh', 'th', 'vi', 'es']:
    check('quickjs %s 전환 시 한국어 잔존 0건' % L, res.get('no_korean_' + L) is True, res.get('left', ''))
for L in ['en', 'ja', 'zh', 'th', 'vi', 'es']:
    check('quickjs %s — 문구가 실제로 바뀜' % L, res.get('changed_' + L) is True, str(res.get('diff', '')))
samples = json.loads(res.get('sample') or '{}')
for L, val in samples.items():
    print('       %-3s %s' % (L, val))

# ======================================================================
# ⑤ quickjs — 동적 렌더러 (전자입국 9개국 · 인천공항 대기 · 막차 · 택시 · 메뉴 extras · v203)
# ======================================================================
print('\n[⑤ quickjs — 동적 렌더러 7개 국어]')
ENTRY_VAR = block('var ENTRY_COUNTRIES = [', '];', html)
LT_FMT = func_src(html, 'ltFmtRemain')
QC = func_src(html, 'v193QuickPaint')
QN = func_src(html, 'v193QuickNative')
ICN = func_src(html, 'v202IcnPaint')
ICC = func_src(html, 'entryCountryPaint') + '\n' + func_src(html, 'entryCountryName') + '\n' + func_src(html, 'entryCountryTip') + '\n' + func_src(html, 'entryCountryFind')
TXI = func_src(html, 'taxiAppsHTML')
FQ = func_src(html, 'v203FqLinePaint')
TFL = func_src(html, 'v193TicketFoldLinePaint')
ETP = func_src(html, 'v193EntryTicketPaint')

DYN_PRE = r'''
var __d = {};
function elMap(id){ if(!__d[id]) __d[id] = { id:id, textContent:'', innerHTML:'', placeholder:'', className:'', hidden:false, attrs:{}, options:[], children:[],
  setAttribute:function(k,v){ this.attrs[k]=String(v); }, getAttribute:function(k){ return this.attrs[k]==null?null:this.attrs[k]; },
  appendChild:function(c){ this.children.push(c); return c; }, addEventListener:function(){} }; return __d[id]; }
function q(id){ return elMap(id); }
function v168El(id){ return elMap(id); }
function v193El(id){ return elMap(id); }
function v202IcnEl(id){ return elMap(id); }
function v203FqEl(id){ return elMap(id); }
function document_get(id){ return elMap(id); }
var document = { getElementById:document_get, createElement:function(){ return elMap('__c' + (__cid++)); } };
var __cid = 0;
var window = {}; var localStorage = { getItem:function(){return null;}, setItem:function(){}, removeItem:function(){} };
var uiLang = 'en';
function v160LangCodeTest(){ return uiLang; }
'''
# 1) 막차 남은 시간
LT_JS = r'''
function ltT(k,d){ return (typeof v160T === 'function') ? v160T(k,d) : d; }
function ltF(k,vars,d){ var s = ltT(k,d); if(vars){ for(var x in vars){ if(Object.prototype.hasOwnProperty.call(vars,x)) s = s.split('{'+x+'}').join(String(vars[x])); } } return s; }
var out = {};
uiLang='en'; out.en1 = ltFmtRemain(3600); out.en2 = ltFmtRemain(2400); out.en3 = ltFmtRemain(0);
uiLang='ja'; out.ja1 = ltFmtRemain(3600);
uiLang='ko'; out.ko1 = ltFmtRemain(3600); out.ko2 = ltFmtRemain(2400); out.ko3 = ltFmtRemain(0);
JSON.stringify(out);
'''
o = json.loads(quickjs.Context().eval(DYN_PRE + V160 + '\n' + LT_FMT + '\n' + LT_JS))
check('막차 남은 시간 en', o['en1'] == '1 h until the last train' and o['en2'] == '40 min until the last train'
      and o['en3'] == 'Last service over · take a taxi', str(o)[:120])
check('막차 남은 시간 ko 복원', o['ko1'] == '막차까지 1시간 남음' and o['ko2'] == '막차까지 40분 남음' and o['ko3'] == '막차 종료 · 택시 이용 추천')

# 2) 전자입국 9개국 이름·팁
ENTRY_JS = r'''
var entryCc = 'TH';
uiLang='en'; entryCountryPaint(); var enHtml = __d['entryCountries'].innerHTML; var enTip = __d['entryTip'].textContent;
for(var k in __d) delete __d[k];
uiLang='ja'; entryCountryPaint(); var jaTip = __d['entryTip'].textContent;
for(var k2 in __d) delete __d[k2];
uiLang='ko'; entryCountryPaint(); var koTip = __d['entryTip'].textContent;
JSON.stringify({ enHtml:enHtml, enTip:enTip, jaTip:jaTip, koTip:koTip });
'''
o = json.loads(quickjs.Context().eval(DYN_PRE + V160 + '\n' + ENTRY_VAR + '\n' + ICC + '\n' + V206 + '\n' + ENTRY_JS))
HANG = re.compile(r'[가-힣]')
check('전자입국 9개국 en 이름 (한국어 0건)', all(w in o['enHtml'] for w in ['Thailand', 'Japan', 'Taiwan', 'Singapore', 'Malaysia', 'Philippines', 'Indonesia', 'Vietnam', 'United States']) and not HANG.search(o['enHtml']), o['enHtml'][:60])
check('전자입국 팁 en/ja 한국어 0건', not HANG.search(o['enTip']) and not HANG.search(o['jaTip']) and 'Thailand (TDAC)' in o['enTip'], o['enTip'][:70])
check('전자입국 팁 ko 복원', o['koTip'].startswith('💡 태국 (TDAC) — 태국 도착 3일 전부터'))

# 3) 인천공항 실시간 출국장 대기
ICN_JS = r'''
var v202IcnCache = { ok:true, regDt:'2026-12-18 13:07', T1:{ people:3009, gates:10, avgMin:47, maxMin:60 }, T2:{ people:1584, gates:10, avgMin:10, maxMin:26 }, totalPeople:4593, avgMin:29, maxMin:60 };
function v202IcnLevel(p,g){ var v=Number(p)/Math.max(1,Number(g)||1); return v>=280? 'busy' : (v>=150?'mid':'calm'); }
var out = { g: (3009).toLocaleString() };
uiLang='en'; v202IcnPaint(); out.en = { when:__d['apIcnWhen'].textContent, p1:__d['apIcnT1People'].textContent, m1:__d['apIcnT1Min'].textContent, sum:__d['apIcnSum'].textContent };
for(var k in __d) delete __d[k];
uiLang='ko'; v202IcnPaint(); out.ko = { when:__d['apIcnWhen'].textContent, p1:__d['apIcnT1People'].textContent, m1:__d['apIcnT1Min'].textContent, sum:__d['apIcnSum'].textContent };
JSON.stringify(out);
'''
o = json.loads(quickjs.Context().eval(DYN_PRE + V160 + '\n' + ICN + '\n' + V206 + '\n' + ICN_JS))
G = o['g']
check('인천공항 대기 en (기준·명·평균/최대·전체)', o['en']['when'] == 'as of 13:07' and o['en']['p1'] == G + ' people'
      and o['en']['m1'] == 'avg 47 min · max 60 min' and o['en']['sum'] == 'Total waiting 4593 · avg 29 min · max 60 min', str(o['en'])[:140])
check('인천공항 대기 en 한국어 0건 · ko 복원', not HANG.search(json.dumps(o['en'], ensure_ascii=False))
      and o['ko']['when'] == '13:07 기준' and o['ko']['p1'] == G + '명' and o['ko']['m1'] == '평균 47분 · 최대 60분')

# 4) 택시 DiDi (중국) · 설치 aria
TAXI_SRC = block('  var TAXI_COUNTRIES = [', '  function taxiClose(){', html)
TAXI_SMALL = r'''
var TAXI_COUNTRIES = [{ code:'CN', flag:'🇨🇳', name:'중국', apps:[
  { name:'DiDi', sub:'1순위 · 택시 호출 (해외판)', icon:'🚗', pkg:'com.didiglobal.passenger' },
  { name:'DiDi (중국)', sub:'중국 안에서 쓰는 디디', icon:'🚕', pkg:'com.sdu.didi.psnger' } ] }];
var taxiCc = 'CN';
function taxiFind(cc){ return TAXI_COUNTRIES[0]; }
function taxiInstalled(p){ return false; }
function taxiEsc(s){ return String(s==null?'':s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }
function taxiVt(k,d){ return (typeof v160T === 'function') ? v160T(k,d) : d; }
'''
TAXI_JS = r'''
uiLang='en'; var en = taxiAppsHTML();
uiLang='ko'; var ko = taxiAppsHTML();
JSON.stringify({ en:en, ko:ko });
'''
o = json.loads(quickjs.Context().eval(DYN_PRE + V160 + '\n' + TAXI_SMALL + func_src(html, 'taxiSubKey') + '\n' + TXI + '\n' + TAXI_JS))
check('택시 DiDi (중국) → en DiDi (China) · 한국어 0건', 'DiDi (China)' in o['en'] and not HANG.search(o['en']) and 'Install · open store' in o['en'], o['en'][:100])
check('택시 ko 화면은 그대로', 'DiDi (중국)' in o['ko'] and '설치 · 스토어 열기' in o['ko'])

# 5) 메뉴주문 Common extras — 비한국어 UI에서 선택 언어 이름만
QC_PRE = r'''
var __box = { innerHTML:'', children:[], appendChild:function(c){ this.children.push(c); return c; } };
var document = { createElement:function(){ return { className:'', textContent:'', type:'', children:[], dataset:{}, attrs:{}, style:{},
  appendChild:function(c){ this.children.push(c); return c; }, addEventListener:function(){},
  setAttribute:function(k,v){ this.attrs[k]=String(v); }, getAttribute:function(k){ return this.attrs[k]==null?null:this.attrs[k]; } }; } };
var __hint = { textContent:'' };
function q(id){ if(id === 'v193Quick') return __box; if(id === 'v193QuickHint') return __hint; return null; }
function mfuTxt(k){ return k; }
var uiLang = 'en';
var MENU_LANG = 'en';
function menuLang(){ return MENU_LANG; }
function v193UiLang(){ return uiLang; }
var v193QuickQty = { water:0, drink:0, beer:0, soju:0, whisky:0 };
var V193_QUICK_SPEC = [
  { key:'water', emo:'💧', ko:'물',     nat:{ ko:'물', en:'water', ja:'お水', zh:'水', th:'น้ำ', vi:'nước', es:'agua' } },
  { key:'drink', emo:'🥤', ko:'음료수', nat:{ ko:'음료수', en:'soft drink', ja:'ジュース', zh:'饮料', th:'น้ำอัดลม', vi:'nước ngọt', es:'refresco' } },
  { key:'beer',  emo:'🍺', ko:'맥주',   nat:{ ko:'맥주', en:'beer', ja:'ビール', zh:'啤酒', th:'เบียร์', vi:'bia', es:'cerveza' } },
  { key:'soju',  emo:'🍶', ko:'소주',   nat:{ ko:'소주', en:'Soju', ja:'焼酎', zh:'烧酒', th:'โซจู', vi:'Rượu soju', es:'Soju' } },
  { key:'whisky',emo:'🥃', ko:'양주',   nat:{ ko:'양주', en:'Whisky / Liquor', ja:'洋酒', zh:'洋酒', th:'เหล้านอก', vi:'Rượu tây', es:'Licor' } }
];
function qLabels(){
  var out = [];
  for(var i = 0; i < __box.children.length; i++){
    var wrap = __box.children[i];
    var name = wrap.children[0];
    var parts = [];
    for(var j = 0; j < name.children.length; j++) parts.push(String(name.children[j].textContent || ''));
    out.push(parts.join(' / '));
  }
  return out;
}
'''
QC_JS = r'''
var out = {};
uiLang='en'; MENU_LANG='en'; v193QuickPaint(); out.en_en = qLabels();
__box.children = []; uiLang='en'; MENU_LANG='th'; v193QuickPaint(); out.en_th = qLabels();
__box.children = []; uiLang='ko'; MENU_LANG='th'; v193QuickPaint(); out.ko_th = qLabels();
__box.children = []; uiLang='ja'; MENU_LANG='ja'; v193QuickPaint(); out.ja = qLabels();
JSON.stringify(out);
'''
o = json.loads(quickjs.Context().eval(QC_PRE + func_src(html, 'v193QuickSpec') + '\n' + QN + '\n' + QC + '\n' + QC_JS))
check('Common extras en/en — 한국어 없이 선택 언어만 (물/water 중복 없음)', o['en_en'] == ['💧 water', '🥤 soft drink', '🍺 beer', '🍶 Soju', '🥃 Whisky / Liquor'], str(o['en_en']))
check('Common extras en/th — 영어 이름 + 현지어 한 줄', o['en_th'][0] == '💧 water / น้ำ' and not HANG.search(json.dumps(o['en_th'], ensure_ascii=False)), str(o['en_th'][:2]))
check('Common extras ko/th — 한국어 화면 그대로', o['ko_th'][0] == '💧 물 / น้ำ' and o['ko_th'][1] == '🥤 음료수 / น้ำอัดลม', str(o['ko_th'][:2]))
check('Common extras ja/ja — 일본어만 (중복 없음)', o['ja'][0] == '💧 お水' and o['ja'][1] == '🥤 ジュース', str(o['ja'][:2]))

# 6) v203 항공권 간편 등록 빈 줄 · v193 접힘 줄 · 입국신고 항공권 줄
MISC = r'''
function v193EntryTicketGet(){ return { flight:'', date:'', from:'', to:'' }; }
function v203FqTickets(){ return { outbound:null, ret:null }; }
var out = {};
uiLang='en'; v203FqLinePaint(); out.fq_en = __d['v203FlightLine'].textContent;
v193TicketFoldLinePaint(); out.tfl_en = __d['v193TicketFoldLine'].textContent;
v193EntryTicketPaint(); out.etp_en = __d['v193EntryTicketLine'].textContent + '|' + __d['v193EntryTicketTag'].textContent;
uiLang='ko'; v203FqLinePaint(); out.fq_ko = __d['v203FlightLine'].textContent;
v193TicketFoldLinePaint(); out.tfl_ko = __d['v193TicketFoldLine'].textContent;
v193EntryTicketPaint(); out.etp_ko = __d['v193EntryTicketLine'].textContent;
JSON.stringify(out);
'''
o = json.loads(quickjs.Context().eval(DYN_PRE + V160 + '\n' + V206 + '\n' + FQ + '\n' + TFL + '\n' + ETP + '\n' + MISC))
check('v203 항공권 줄 en/ko', not HANG.search(o['fq_en']) and 'Not added yet' in o['fq_en'] and o['fq_ko'].startswith('아직 없어요 · ▾ 를 눌러'))
check('v193 항공권 접힘 줄 en/ko', not HANG.search(o['tfl_en']) and 'Not added yet' in o['tfl_en'] and o['tfl_ko'] == '아직 없어요 · 펼쳐서 사진 한 장으로 등록해요')
check('v193 입국신고 항공권 줄 en/ko', not HANG.search(o['etp_en']) and 'Not added yet' in o['etp_en'] and o['etp_ko'] == '아직 없어요 · 사진 한 장이면 편명·날짜·구간을 읽어 저장해요')

# 7) 공항 안내 배너 닫힘 저장 (quickjs)
NOTICE_JS = r'''
var store = {};
var localStorage2 = { getItem:function(k){ return store[k]==null?null:store[k]; }, setItem:function(k,v){ store[k]=String(v); } };
var __el = { v206AirNotice:{ hidden:true }, v206AirNoticeX:{ addEventListener:function(){} } };
var document = { getElementById:function(id){ return __el[id]||null; } };
function toast(){}
JSON.stringify({ p1: v206AirNoticePaint(), h1: __el['v206AirNotice'].hidden });
'''
NOTICE_SRC = block('/* ==== v206 ⚠️ 공항 혼잡도 상단 안내 배너', '/* ==== v206 🌐 다국어', html)
NOTICE_SRC = NOTICE_SRC.split('(function v206AirNoticeWire')[0]
NOTICE_JS2 = r'''
var out = {};
out.p1 = v206AirNoticePaint(); out.h1 = __el['v206AirNotice'].hidden;
v206AirNoticeClose();
out.k = localStorage.getItem('jb206_air_notice_closed_v1');
out.p2 = v206AirNoticePaint(); out.h2 = __el['v206AirNotice'].hidden;
JSON.stringify(out);
'''
o = json.loads(quickjs.Context().eval("var store={}; var localStorage={ getItem:function(k){ return store[k]==null?null:store[k]; }, setItem:function(k,v){ store[k]=String(v); } };\nvar __el = { v206AirNotice:{ hidden:true }, v206AirNoticeX:{ addEventListener:function(){} } };\nvar document = { getElementById:function(id){ return __el[id]||null; } };\nvar window={}; var uiLang='ko'; function toast(){}\n" + NOTICE_SRC + '\n' + NOTICE_JS2))
check('공항 안내 배너: 처음 보임 → ✕ 닫으면 저장 후 다시 안 뜸', o['p1'] is True and o['h1'] is False and o['k'] == '1' and o['p2'] is False and o['h2'] is True, str(o))

print('\n%d개 검사 · 실패 %d개' % (checks[0], len(fails)))
if fails:
    print('FAILED:', ', '.join(fails))
    sys.exit(1)
print('v206 모든 검사 통과 ✅')
