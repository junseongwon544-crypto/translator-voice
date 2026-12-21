# -*- coding: utf-8 -*-
"""v173 검사 (2) — 🔒 서류 금고는 여권만 · 🎫 항공권 촬영/불러오기 · 🛂 입국신고서 안 일자별 호텔.

준 요청(2026-12-16)
  · "서류 금고에는 여권 정보만 뜨게" — 📷 여권 사진 찍기 · 🖼️ 사진 불러오기 따로,
    사진 한 장이면 AI(callAiProvider)가 성명·여권번호·생년월일·국적·만료일을 읽어 칸을 채운다
  · "일자별 호텔은 입국신고서 안으로" — 1일차·2일차·3일차 탭이 기본 · + 추가 · 🗑️ 삭제 · 사진 등록 AI 인식
  · "항공권 영역" — 📷 종이 항공권 사진 찍기(capture=environment) · 🖼️ E-티켓 불러오기,
    AI 가 편명·날짜·출발·도착을 읽어 적어 둔다
  · 전체화면 뷰어 순서 — ① 여권 → ② 입국심사 서류 → ③ 항공권 → ④ 1일차 호텔 정보 한 장

  python3 tests/v173_vault_passport_ticket.py [index.html 경로]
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

fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-30s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-30s %s' % (name, detail))


def block(a, b, start=0):
    i = html.find(a, start)
    if i < 0:
        return ''
    j = html.find(b, i)
    if j < 0:
        return ''
    return html[i:j + len(b)]


def func_src(src, name):
    i = src.find('function ' + name + '(')
    if i < 0:
        return ''
    k = src.find('{', i)
    depth, j, in_str = 0, k, None
    while j < len(src):
        c = src[j]
        if in_str:
            if c == '\\':
                j += 2
                continue
            if c == in_str:
                in_str = None
        elif c in '\'"`':
            in_str = c
        elif c == '{':
            depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0:
                return src[i:j + 1]
        j += 1
    return ''


VAULT_MK = block('<div id="vaultModal" class="p168modal" hidden>', '<!-- ==== /v169 🔒 오프라인 서류 금고 ==== -->')
ENTRY_MK = block('<div id="entryModal" class="p168modal" hidden>', '<!-- ==== /v168 🛂 입국신고서 · 숙소복사 ==== -->')
VIEW_MK = block('<div id="v171Viewer" hidden>', '<!-- ==== /v171 🪪 전체화면 스와이프 서류 뷰어 ==== -->')
B = block('/* ==== v173 🔒 서류 금고는 여권만', '/* ==== /v173 🔒 여권 정보 · 항공권 · 입국신고서 서류 ==== */')
I18N = block('var V160_T = {', '  };\n  var V160_LANGS', html.find('var V160_T = {'))
APPLY = block('  function v160ApplyExtraUi(){', "  try{ if(typeof window !== 'undefined'){ window.v160T")
DAYCOUNT = func_src(html, 'v171DayCount')

print('v173(2) 검사 —', path)

# ======================================================================
# ① 금고는 여권만
# ======================================================================
print('\n[① 서류 금고 = 여권]')
check('blk', len(B) > 8000, '%d 바이트' % len(B))
check('mk_cam_btn', 'id="vaultPassportCamBtn">📷 여권 사진 찍기<' in VAULT_MK, '📷 여권 사진 찍기')
check('mk_pick_btn', 'id="vaultPassportPickBtn">🖼️ 사진 불러오기<' in VAULT_MK, '🖼️ 사진 불러오기')
check('mk_cam_input', 'id="vaultPassportCam" accept="image/*" capture="environment"' in VAULT_MK,
      '카메라 촬영 입력 (capture=environment)')
check('mk_album_input', 'id="vaultPassportInput" accept="image/*"' in VAULT_MK, '앨범 입력')
for fid in ('vaultPassName', 'vaultPassNo', 'vaultPassBirth', 'vaultPassNat', 'vaultPassExp'):
    check('mk_' + fid, ('id="%s"' % fid) in VAULT_MK, fid)
check('mk_pass_save', 'id="vaultPassSaveBtn"' in VAULT_MK, '💾 여권 정보 저장')
check('mk_pass_ai_note', 'id="vaultPassAiNote"' in VAULT_MK and 'AI' in VAULT_MK, 'AI 안내 줄')
check('mk_only_passport', all(('id="%s"' % x) not in VAULT_MK for x in
      ['vaultDayTabs', 'vaultEticketImg', 'vaultEntryDocsList', 'vaultToday', 'vaultHotelAddBtn']),
      '호텔·항공권·입국서류 칸은 금고에 없다')
# v202: 여권 정보 화면에서 전자입국·숙소 바로가기 버튼은 뺐다 — 그 자리에 🪪 신분증 저장하기
check('mk_go_entry', 'id="vaultGoEntryBtn"' not in VAULT_MK and 'id="vaultCardId"' in VAULT_MK,
      'v202: 입국신고/숙소 바로가기 뺌 · 신분증 카드')

# ======================================================================
# ② 입국신고서 안 — 일자별 호텔 · 항공권 · 입국서류
# ======================================================================
print('\n[② 입국신고서 안]')
check('mk_hotels_in_entry', 'id="vaultDayTabs"' in ENTRY_MK and 'id="vaultHotelAddBtn"' in ENTRY_MK
      and 'id="vaultHPrice"' in ENTRY_MK and 'id="vaultHotels"' in ENTRY_MK, '일자별 호텔')
check('mk_today_in_entry', 'id="vaultToday"' in ENTRY_MK, '오늘의 숙소')
check('mk_ticket_cam', 'id="vaultEticketCamBtn">📷 종이 항공권 사진 찍기<' in ENTRY_MK, '📷 종이 항공권 사진 찍기')
check('mk_ticket_pick', 'id="vaultEticketPickBtn">🖼️ E-티켓 불러오기<' in ENTRY_MK, '🖼️ E-티켓 불러오기')
check('mk_ticket_capture', 'id="vaultEticketCam" accept="image/*" capture="environment"' in ENTRY_MK,
      '항공권 카메라 촬영 (capture=environment)')
check('mk_ticket_fields', all(('id="%s"' % x) in ENTRY_MK for x in
      ['v173TicketNo', 'v173TicketDate', 'v173TicketFrom', 'v173TicketTo', 'v173TicketSaveBtn']),
      '편명·날짜·출발·도착 칸 + 저장')
check('mk_entry_docs', 'id="vaultEntryDocsList"' in ENTRY_MK and 'id="vaultEntryDocInput"' in ENTRY_MK,
      '입국심사 서류 칸')
check('mk_entry_viewer', 'id="entryViewerBtn"' in ENTRY_MK, '한 번에 보기 버튼')

# ======================================================================
# ③ 뷰어 순서 — 여권 → 입국심사 서류 → 항공권 → 1일차 호텔
# ======================================================================
print('\n[③ 전체화면 뷰어 순서]')
order = [VIEW_MK.find('id="v171SlidePassLabel"'), VIEW_MK.find('id="v171SlideEntryLabel"'),
         VIEW_MK.find('id="v171SlideTicketLabel"'), VIEW_MK.find('id="v171SlideHotelLabel"')]
check('view_order', all(x >= 0 for x in order) and order == sorted(order),
      '① 여권 → ② 입국서류 → ③ 항공권 → ④ 호텔')
check('view_dom_order', VIEW_MK.find('id="v171SlideEntryImg"') < VIEW_MK.find('id="v171SlideTicketImg"'),
      'DOM 슬라이드도 같은 순서')
check('view_hotel_day1_label', '4 · 🏨 1일차 호텔 정보' in VIEW_MK, '4번째 = 1일차 호텔')
DEL = func_src(html, 'v171ViewerDelete')
check('view_del_order', DEL.find("v169ImgDelete('passport')") < DEL.find('v171EntryDel')
      < DEL.find("v169ImgDelete('eticket')"), '삭제도 ① 여권 ② 서류 ③ 항공권 순서')
check('view_hotel_day1_js', 'v171HotelOfDay(1)' in func_src(html, 'v171ViewerPaint'),
      '뷰어 4번째는 1일차 숙소 한 장')
check('view_info_lines', 'id="v171SlidePassInfo"' in VIEW_MK and 'id="v171SlideTicketInfo"' in VIEW_MK,
      '여권·항공권 정보 줄')
check('view_label_dict', "v171SlideEntry:{ko:'2 ·" in I18N and "v171SlideTicket:{ko:'3 ·" in I18N,
      '사전 번호도 새 순서 (2=입국서류 · 3=항공권)')
check('view_label_hotel1', "v171SlideHotel:{ko:'4 · 🏨 1일차" in I18N, '4번째 사전 문구도 1일차')

# ======================================================================
# ④ JS — AI 추출 · 저장 · 그리기 · 기본 3일차
# ======================================================================
print('\n[④ JS]')
check('js_extract_pass', 'function v173bExtractPassport(' in B and 'passport number' in B
      and 'callAiProvider(prompt, dataUrl' in B, '여권 AI 프롬프트')
check('js_extract_ticket', 'function v173bExtractTicket(' in B and 'flight number like TG657' in B,
      '항공권 AI 프롬프트')
check('js_fields', all(k in B for k in ['vaultPassName', 'vaultPassNo', 'vaultPassBirth', 'vaultPassNat', 'vaultPassExp']),
      '여권 5칸')
check('js_ticket_fields', all(k in B for k in ['v173TicketNo', 'v173TicketDate', 'v173TicketFrom', 'v173TicketTo']),
      '항공권 4칸')
check('js_save', 'function v173bPassSave(' in B and 'function v173bTicketSave(' in B
      and 'm.passport' in B and 'm.ticket' in B, '폰 안 메타에 저장')
check('js_cam_wire', "cam('vaultPassportCam', 'passport')" in B and "cam('vaultEticketCam', 'ticket')" in B,
      '카메라 입력 배선')
check('js_album_ai', "albumAi('vaultPassportInput', 'passport')" in B
      and "albumAi('vaultEticketInput', 'ticket')" in B, '불러오기에서도 AI 인식')
check('js_img_kept', 'v169ImgTaken(kind' in B, '사진은 기존처럼 항공권/여권 이미지로 저장')
check('js_entry_paint', 'function v173bEntryPaint(' in B and 'v169VaultPaint' in B,
      '입국신고서를 열면 호텔·서류 칸을 그린다')
check('js_hook_vault', 'v173bVaultPaint()' in html, '금고를 열면 여권 칸 채움')
check('js_hook_entry', 'v173bEntryPaint()' in html, '입국신고서를 열면 호텔·서류 칸 채움')
check('js_viewer_info', 'function v173bViewerInfo(' in B and 'v171SlidePassInfo' in B, '뷰어 정보 줄')
check('js_day3', 'c = 3' in DAYCOUNT and 'v173' in DAYCOUNT, '일자별 호텔 기본 3일차 탭')
check('js_no_hangul_in_prompt', not re.search(r'[가-힣]', block("var prompt = 'Read this passport", "';", B.find("var prompt = 'Read this passport"))),
      'AI 프롬프트는 영어로')

# ======================================================================
# ⑤ 7개 국어
# ======================================================================
print('\n[⑤ 7개 국어]')
NEW = {
    'vaultPassCamBtn': '📷 여권 사진 찍기',
    'vaultPassportPickBtn': '🖼️ 사진 불러오기',
    'vaultPassSaveBtn': '💾 여권 정보 저장',
    'vaultPassAiNote': '📷 사진 한 장이면 AI가 여권 정보를 읽어 아래 칸을 채워요 · 못 읽으면 직접 적어도 돼요',
    'vaultTicketCamBtn': '📷 종이 항공권 사진 찍기',
    'vaultEticketPickBtn': '🖼️ E-티켓 불러오기',
    'vaultTicketSaveBtn': '💾 항공권 정보 저장',
    'vaultGoEntryBtn': '🛂 전자입국신고 · 서류 열기',
}
LANGS = ('ko', 'en', 'ja', 'zh', 'th', 'vi', 'es')
for key, ko in NEW.items():
    i = I18N.find('    %s:{' % key)
    seg = block('    %s:{' % key, '},', i) if i >= 0 else ''
    check('i18n_' + key, bool(seg) and all((L + ':') in seg for L in LANGS), key + ' 7개 국어')
    check('i18n_ko_' + key, ("%s:{ko:'%s'" % (key, ko)) in I18N, key + ' 한국어')
check('i18n_apply_cam', "txt('vaultPassportCamBtn', 'vaultPassCamBtn')" in APPLY, '금고 버튼 화면 언어')
check('i18n_apply_ticket', "txt('vaultEticketCamBtn', 'vaultTicketCamBtn')" in APPLY, '항공권 버튼 화면 언어')
check('i18n_apply_entry', "txt('entryViewerBtn', 'vaultAllBtn')" in APPLY, '입국신고서 버튼 화면 언어')

# ======================================================================
# ⑥ 실행 (quickjs)
# ======================================================================
print('\n[⑥ 실행 검사]')
HARNESS = r'''
var __els = {}, __meta = {}, __ai = [], __calls = [], __imgSaved = [], __aiQueue = [];
function noop(){}
function mkEl(id){
  var e = { id:id, textContent:'', innerHTML:'', value:'', hidden:false, src:'', title:'',
            style:{}, files:null,
            classList:{ _s:{}, add:function(c){ this._s[c]=1; }, remove:function(c){ delete this._s[c]; },
                        contains:function(c){ return !!this._s[c]; } },
            addEventListener:function(t,f){ (this._l = this._l || {})[t] = f; },
            setAttribute:noop, removeAttribute:noop, appendChild:noop, click:noop, getAttribute:function(){ return ''; } };
  __els[id] = e; return e;
}
['vaultPassName','vaultPassNo','vaultPassBirth','vaultPassNat','vaultPassExp',
 'v173TicketNo','v173TicketDate','v173TicketFrom','v173TicketTo',
 'vaultPassAiNote','v173TicketAiNote','v171SlidePassInfo','v171SlideTicketInfo',
 'vaultPassportCamBtn','vaultEticketCamBtn','vaultPassportInput','vaultEticketInput',
 'vaultPassportCam','vaultEticketCam','vaultPassSaveBtn','v173TicketSaveBtn',
 'vaultGoEntryBtn','entryViewerBtn','vaultAllBtn'].forEach(mkEl);
function v169El(id){ return __els[id] || null; }
function v169T(k, d){ return (d == null) ? k : d; }
function v169Toast(m){ __calls.push(['toast', String(m)]); }
function v169MetaGet(){ return __meta; }
function v169MetaSave(m){ __meta = m || {}; return __meta; }
function v169ReadFile(f, cb){ cb(f && f.__dataUrl ? f.__dataUrl : 'data:image/jpeg;base64,X'); }
function v169ImgTaken(kind, d){ __imgSaved.push([String(kind), String(d)]); }
function v169PickFile(id){ __calls.push(['pick', String(id)]); return true; }
function v169ImgSave(){ return true; }
function v169ImgLoad(){ return true; }
function v169ApplyToday(){ return true; }
function v169VaultPaint(){ return true; }
function v171PaintVault(){ return true; }
function aiErrorText(e){ return String(e || ''); }
function callAiProvider(prompt, img, opts){
  __ai.push({ prompt:String(prompt), img:String(img), opts:opts });
  return { then:function(ok, fail){ var v = __aiQueue.shift(); if(v === '__FAIL__'){ if(fail) fail('fail'); } else { if(ok) ok(v); } return { catch:function(){} }; } };
}
var v171ViewerIsOpen = false;
var JB169_PASS = 'passport', JB169_TICKET = 'eticket';
var r = {}; function t(k, v){ r[k] = v; }
'''

PURE = func_src(html, 'v171ParseJson') + '\n' + func_src(html, 'v171DateISO')

BODY = r'''
/* ---- 여권 저장/불러오기 ---- */
t('empty_name', v173bPassGet().name);
t('save_ret', JSON.stringify(v173bPassSave({ name:'WON JUNSEONG', no:'M12345678',
   birth:'1984-03-05', nat:'KOR', exp:'2031-03-04' })));
t('meta_pass', JSON.stringify(__meta.passport));
t('paint_name', v173bPassPaint().name + '|' + __els.vaultPassNo.value);

/* ---- 항공권 저장/불러오기 ---- */
v173bTicketSave({ flight:'TG657', date:'2027-03-01', from:'ICN Incheon', to:'BKK Bangkok' });
v173bTicketPaint();
t('ticket_form', __els.v173TicketNo.value + '|' + __els.v173TicketDate.value + '|'
   + __els.v173TicketFrom.value + '|' + __els.v173TicketTo.value);

/* ---- 여권 사진 → AI → 칸 채우기 ---- */
__meta = {};
__aiQueue = [JSON.stringify({ name:'KIM MINSU', no:'M 1234 5678', birth:'1990/07/09',
  nat:'KOR', exp:'2032-08-01' })];
t('pass_file', v173bPassFromFile({ name:'pass.jpg', type:'image/jpeg', __dataUrl:'data:image/jpeg;base64,PASSPIC' }));
t('pass_ai_prompt', __ai[__ai.length - 1].prompt.indexOf('passport') >= 0);
t('pass_ai_img', __ai[__ai.length - 1].img);
t('pass_filled', __els.vaultPassName.value + '|' + __els.vaultPassNo.value + '|'
   + __els.vaultPassBirth.value + '|' + __els.vaultPassNat.value + '|' + __els.vaultPassExp.value);
t('pass_saved_meta', JSON.stringify(__meta.passport));
t('pass_img', __imgSaved[__imgSaved.length - 1][0]);
t('pass_note', __els.vaultPassAiNote.textContent);

/* ---- 항공권 사진 → AI → 칸 채우기 ---- */
__aiQueue = [JSON.stringify({ flight:'tg657', date:'2027-03-01', from:'ICN Incheon', to:'BKK Bangkok' })];
t('ticket_file', v173bTicketFromFile({ name:'t.jpg', type:'image/png', __dataUrl:'data:image/png;base64,TICKETPIC' }));
t('ticket_filled', __els.v173TicketNo.value + '|' + __els.v173TicketDate.value + '|'
   + __els.v173TicketFrom.value + '|' + __els.v173TicketTo.value);
t('ticket_meta', JSON.stringify(__meta.ticket));
t('ticket_img', __imgSaved[__imgSaved.length - 1][0]);

/* ---- AI 실패 → 안내만, 직접 입력 ---- */
__aiQueue = ['__FAIL__'];
v173bPassFromFile({ name:'x.jpg', type:'image/jpeg', __dataUrl:'data:image/jpeg;base64,FAIL' });
t('fail_note', __els.vaultPassAiNote.textContent);

/* ---- 뷰어 정보 줄 ---- */
var vi = v173bViewerInfo();
t('view_pass_info', __els.v171SlidePassInfo.textContent);
t('view_ticket_info', __els.v171SlideTicketInfo.textContent);
t('vi', vi.pass + ' / ' + vi.ticket);

/* ---- 버튼 배선 ---- */
__els.vaultPassportCamBtn._l['click']();
t('cam_btn_pick', __calls[__calls.length - 1][1]);
__els.vaultPassSaveBtn._l['click']();
t('save_btn_toast', __calls[__calls.length - 1][1].indexOf('저장') >= 0 || __calls[__calls.length - 1][0] === 'toast');

/* ---- 기본 3일차 탭 ---- */
__meta = {};
t('day_default', v171DayCount());
__meta = { dayCount:5 };
t('day_meta', v171DayCount());

JSON.stringify(r);
'''

DAY = func_src(html, 'v171DayCount') + '\n' + func_src(html, 'v171DaySetCount')
HARNESS2 = r'''
function v169Hotels(m){ return (m && m.hotels) ? m.hotels : []; }
'''
JS = '\n'.join([HARNESS, PURE, HARNESS2, DAY, B, BODY])
res = json.loads(quickjs.Context().eval(JS))

check('run_empty', res['empty_name'] == '', '처음엔 빈 칸')
check('run_save', json.loads(res['meta_pass'])['no'] == 'M12345678'
      and json.loads(res['meta_pass'])['name'] == 'WON JUNSEONG', '폰 안 메타에 저장')
check('run_paint', res['paint_name'] == 'WON JUNSEONG|M12345678', res['paint_name'])
check('run_ticket_form', res['ticket_form'] == 'TG657|2027-03-01|ICN Incheon|BKK Bangkok', res['ticket_form'])
check('run_pass_file', res['pass_file'] is True and res['pass_ai_prompt'] is True
      and res['pass_ai_img'].startswith('data:image/jpeg'), '여권 사진 → AI 로 보낸다')
check('run_pass_filled', res['pass_filled'] == 'KIM MINSU|M12345678|1990-07-09|KOR|2032-08-01',
      '성명·여권번호·생년월일·국적·만료일 채움 (%s)' % res['pass_filled'])
check('run_pass_meta', json.loads(res['pass_saved_meta'])['exp'] == '2032-08-01', 'AI 결과도 저장')
check('run_pass_img', res['pass_img'] == 'passport', '여권 사진은 그대로 저장')
check('run_pass_note', '✨' in res['pass_note'], res['pass_note'])
check('run_ticket_file', res['ticket_file'] is True
      and res['ticket_filled'] == 'TG657|2027-03-01|ICN Incheon|BKK Bangkok',
      '항공권 사진 → 편명·날짜·출발·도착 (%s)' % res['ticket_filled'])
check('run_ticket_meta', json.loads(res['ticket_meta'])['flight'] == 'TG657', '항공권 정보 저장')
check('run_ticket_img', res['ticket_img'] == 'eticket', '항공권 이미지로 저장')
check('run_fail', 'AI' in res['fail_note'] and '직접' in res['fail_note'], res['fail_note'])
check('run_view_pass', 'KIM MINSU' in res['view_pass_info'] and '2032-08-01' in res['view_pass_info'],
      res['view_pass_info'])
check('run_view_ticket', 'TG657' in res['view_ticket_info'] and 'BKK' in res['view_ticket_info'],
      res['view_ticket_info'])
check('run_cam_btn', res['cam_btn_pick'] == 'vaultPassportCam', '카메라 버튼 → 카메라 입력')
check('run_save_btn', res['save_btn_toast'] is True, '저장 버튼 → 폰 저장 안내')
check('run_day_default', res['day_default'] == 3, '기본 1·2·3일차 (%s)' % res['day_default'])
check('run_day_meta', res['day_meta'] == 5, '저장된 개수가 있으면 그대로')

# ======================================================================
# ⑦ 문법 · 파일 동일
# ======================================================================
print('\n[⑦ 문법 · 파일]')
scripts = re.findall(r'<script(?:\s[^>]*)?>(.*?)</script>', html, re.S)
ok_js, bad = True, ''
for s in scripts:
    if not s.strip():
        continue
    try:
        esprima.parseScript(s)
    except Exception as e:
        ok_js = False
        bad = str(e)[:90]
        break
check('esprima', ok_js, bad or '%d개 script 문법 통과' % len(scripts))
same = (os.path.exists(ASSETS) and open(ASSETS, 'rb').read() == open(path, 'rb').read())
check('same_asset', same, 'index.html == assets/index.html')

print()
if fails:
    print('실패 %d / %d — %s' % (len(fails), checks[0], ', '.join(fails)))
    sys.exit(1)
print('모두 통과 (%d개)' % checks[0])
