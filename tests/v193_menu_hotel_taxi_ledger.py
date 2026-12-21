# -*- coding: utf-8 -*-
"""v193 검사 — 메뉴판·영수증 원스톱 · 숙소 · 택시 · 지출 개편 (14가지)

준 요청(2026-12-18, 태국 메뉴판 사진 1000031945 · 화면 녹화 여러 건)
  ① 메뉴판 현지 통화 — 태국 메뉴판인데 GPS 때문에 원화로 계산되던 것 → 사진 글자(태국어)로 THB 를 먼저 알아낸다
  ② 메뉴판이 5~6개에서 잘리던 것 — 답 길이 550 → 2048 + '한 개도 빼지 말고 전부' 지시
  ③ 사진에 없어도 💧 물 · 🥤 음료수 · 🍺 맥주 · 🧊 얼음 빠른 담기 + ✅ 주문하기 = 현지 말 주문서 전체화면
  ④ 영수증 카메라 보호(jbCamArm) · 큰 사진 안전 축소 · 메뉴 → 영수증 → 지출 → 바가지 한 번에
  ⑤ 지출 장부 날짜별 묶음 (날짜 머리 + 일별 합계 + 합산 지출)
  ⑥ 사진 AI 마다 초록 링 + '다시 사진을 넣어 주세요'(7개 국어)
  ⑦ 사진 번역 저장 단추를 크게 (위 💾 저장 폭 수정 + 아래 💾 번역 사진 저장)
  ⑧ 숙소 저장하면 다음 일차 탭으로 · 📋 전날과 같은 숙소 · 숙소 가격도 지출로
  ⑨ 택시 창의 🏨 호텔로 돌아가기
  ⑩ 전자입국신고 안 ✈️ 항공권 등록·확인 (숙소·항공권 창과 같은 금고)
  ⑪ QR·문서가 저장되면 올리기 칸은 접고, 미리보기는 누르면 크게
  ⑫ 숙소·항공권 창의 항공권 칸은 기본으로 접힘
  ⑬ 저장 뒤 호텔 이름 크게 · '바우처 사진 저장됨' 글자 뺌 · 1일차/2일차 로 표시
  ⑭ 여권정보 창의 반반 단추 (서류 바로가기 · 숙소 바로가기)

  python3 tests/v193_menu_hotel_taxi_ledger.py [index.html 경로]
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

fails = []
checks = [0]

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-52s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-52s %s' % (name, detail))


def func_src(src, name):
    """function 이름(...){ ... } 를 중괄호 짝으로 잘라 온다"""
    i = src.find('function ' + name + '(')
    if i < 0:
        return ''
    j = src.find('{', i)
    depth, k, in_str = 0, j, None
    while k < len(src):
        c = src[k]
        if in_str:
            if c == '\\':
                k += 2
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
                return src[i:k + 1]
        k += 1
    return ''


def block(a, b, src=None, start=0):
    src = html if src is None else src
    i = src.find(a, start)
    if i < 0:
        return ''
    j = src.find(b, i)
    return src[i:] if j < 0 else src[i:j + len(b)]


_v193s = html.find('/* ==== v193 메뉴판·영수증 원스톱')
_v193e = html.find('/* ---- ⑧ 숙소 가격')
V193_PART1 = html[_v193s:_v193e] if (0 <= _v193s < _v193e) else ''
V186_TAIL = block('function v186RcpAttach(', 'function v186ReceiptPrompt(')
V171_AFTER = func_src(html, 'v171AfterHotelSave')
JBPAINT = func_src(html, 'jbTripPaint')
JBBYSUM = func_src(html, 'jbTripSumLine')
MENU_ORDER = func_src(html, 'menuFullOrder')
MENU_PAINT = func_src(html, 'menuFullPaint')
V171_PAINT_ENTRY = func_src(html, 'v171PaintEntryDocs')
V169_HOTEL_HTML = func_src(html, 'v169HotelListHtml')
V171_DAYTABS = func_src(html, 'v171PaintDayTabs')

print('v193 검사 —', path)

# ======================================================================
# ① 메뉴판 현지 통화 — 사진 글자로 먼저 알아낸다
# ======================================================================
print('\n[① 메뉴판 현지 통화]')
check('V193_SCRIPT_CUR 글자→통화 표', "var V193_SCRIPT_CUR = [" in html and "cur:'THB'" in html)
check('태국어 범위 \\u0E00-\\u0E7F', r"/[\u0E00-\u0E7F]/, cur:'THB'" in html)
check('v193ScriptCur()', 'function v193ScriptCur(text){' in html)
check('v193CurGuess()', 'function v193CurGuess(lines){' in html)
check('가격 표기 단어도 본다 (บาท/円/₫/元/원)', 'V193_CUR_WORDS' in html and 'บาท' in html and '₫' in html)
MFU_CUR = func_src(html, 'mfuLocalCur')
check('mfuLocalCur() 있음', MFU_CUR != '')
check('① 직접 고른 현지 통화가 먼저', 'var pref = fxLocalPref();' in MFU_CUR and 'if(pref) return String(pref).toUpperCase();' in MFU_CUR)
check('② 그다음 메뉴 글자 추정', 'v193CurGuess(buf)' in MFU_CUR)
check('③ 마지막에야 GPS·도착어 통화', 'return fxLocalCur();' in MFU_CUR
      and MFU_CUR.find('v193CurGuess(buf)') < MFU_CUR.find('return fxLocalCur();'))
check('mfuPrice 가 mfuLocalCur 를 쓴다', 'fxParsePrice(raw, mfuLocalCur())' in html)
check('계산(mcCal)도 mfuLocalCur', 'localCur: mfuLocalCur()' in html)
check('주문 저장(snapshot)도 mfuLocalCur',
      'fxParsePrice(it.price, mfuLocalCur())' in html
      and 'cur:(r && r.ok) ? r.cur : mfuLocalCur()' in html)
check('메뉴 합계도 mfuLocalCur', 'menuTotal(picked, mfuLocalCur()' in html)
check('위·아래 여백 정리 — head/scroll/bar', '#menuFullHead{padding:calc(8px + env(safe-area-inset-top)) 12px 7px}' in html
      and '#menuFullScroll{padding:10px 12px 14px}' in html
      and '#menuFullBar{padding:8px 12px calc(8px + env(safe-area-inset-bottom))}' in html)

# ======================================================================
# ② 메뉴판 답이 잘리지 않는다
# ======================================================================
print('\n[② 메뉴판 잘림]')
check('AI_MENU_MAX_TOKENS 2048', re.search(r'var AI_MENU_MAX_TOKENS = 2048;', html) is not None)
check('예전 550 은 없다', 'var AI_MENU_MAX_TOKENS = 550;' not in html)
check('프롬프트: 한 개도 빼지 말고 전부', 'list EVERY single item printed on this menu' in html)
check('프롬프트: 중간에 멈추지 않는다', 'Do not stop early, do not summarize' in html)
check('프롬프트: 40개면 40줄', 'A menu with 40 items must give 40 lines' in html)
check('프롬프트: 최대 60개 (예전 30개 아님)', 'At most 60 items' in html and 'At most 30 items' not in html)
check('큰 창 목록도 60줄까지 그린다', 'for(var i = 0; i < menuItems.length && i < 60; i++){' in MENU_PAINT)
check('영수증 답 길이 기본값도 2048', ': 2048;' in V186_TAIL)

# ======================================================================
# ③ 빠른 담기 + 현지 말 주문서 전체화면
# ======================================================================
print('\n[③ 빠른 담기 · 주문서]')
check('#v193Quick 칸', 'id="v193Quick"' in html and 'id="v193QuickWrap"' in html)
check('네 가지 — 물·음료수·맥주·얼음', "key:'water'" in html and "key:'drink'" in html
      and "key:'beer'" in html and "key:'ice'" in html)
check('현지 말 이름 (태국어 น้ำ)', "th:'น้ำ'" in html and "th:'เบียร์'" in html)
check('v193QuickMerge / Paint / Set', 'function v193QuickMerge(){' in html
      and 'function v193QuickPaint(){' in html and 'function v193QuickSet(key, qty){' in html)
check('담은 것은 menuItems 에 quick 으로', 'quick:s.key' in html and 'sel:true, quick:' in html)
check('큰 창 그리기에서 빠른 담기를 같이 그린다', 'try{ v193QuickPaint(); }' in MENU_PAINT)
check('다시 찍으면 빠른 담기도 비운다', 'v193QuickQty = { water:0, drink:0, beer:0, soju:0, whisky:0 }' in html)   # v196: 얼음 → 소주·양주
check('#v193OrderCard 전체화면', 'id="v193OrderCard"' in html and '#v193OrderCard{position:fixed;inset:0;' in html)
check('주문서 — 현지 말 큰 글씨 + ×수량', "bb.textContent = String(it.native || it.ko || '')" in MENU_ORDER
      and "qq.textContent = v193OT('qty')" in MENU_ORDER)
check('주문서 — 결제 예상 금액(현지+내 통화)', "v193OT('total') + ' ' + JB136.fxAmtLabel" in MENU_ORDER)
check('주문서 버튼 4개 (크게·읽기·영수증·돌아가기)',
      all(('id="%s"' % i) in html for i in ['v193OrderBigBtn', 'v193OrderSpeakBtn', 'v193OrderReceiptBtn', 'v193OrderBackBtn']))
check('✅ 주문하기 라벨 (7개 국어 사전)', "orderGo:'✅ 주문하기'" in html and "orderGo:'✅ Order this'" in html
      and "orderGo:'✅ สั่งเลย'" in html)
check('주문서를 열 때 주문을 남긴다 (jbOrderMenu)', 'v202OrderCommit()' in MENU_ORDER
      and 'v186MenuSnapshot()' in func_src(html, 'v202OrderCommit'))

# ======================================================================
# ④ 영수증 카메라 보호 · 원스톱
# ======================================================================
print('\n[④ 영수증 → 지출 → 바가지]')
RCP_CAM = block("on('v186RcpCamBtn'", '});')
check('영수증 찍기 전 jbCamArm', "jbCamArm('receipt')" in RCP_CAM)
RIP_CAM = block("if($('ripoffCamBtn'))", '});')
check('바가지 사진 찍기도 jbCamArm', "jbCamArm('photo')" in RIP_CAM)
check('앱이 밀어 넣은 사진도 바가지 창에서 읽는다', 'window.v193RipoffPending' in html
      and 'window.v193RipoffAttach(file)' in html and 'window.v193RipoffAttach = ripoffAttach' in html)
check('영수증 사진은 메뉴판 해상도(800px)로', 'aiPhotoResizeOpts(true)' in V186_TAIL)
check('더 작게 한 번 더 (OOM 방지)', 'maxDim:640' in V186_TAIL)
check('영수증 읽는 동안 초록 링', "aiRingShow('v186RcpRing')" in V186_TAIL and "aiRingDone('v186RcpRing')" in V186_TAIL)
check('못 읽으면 다시 사진 안내', "v193RetryShow('v186RcpRetry'" in V186_TAIL)
# v210: ①메뉴 ②영수증 ③지출 ④판정 알약 줄은 바가지 판독기 화면에서 없앴다 (배선 함수는 그대로)
check('v210 한 번에 흐름 알약 줄 제거', 'id="v193FlowBar"' not in html
      and 'function v193FlowPaint(' in html)
ORC = func_src(html, 'v193OpenReceiptCheck')
check('openReceiptCheck — 바가지 창 + 주문·영수증 탭 + 카메라', 'ripoffOpen' in ORC
      and "v186Tab('check')" in ORC
      and ("v186RcpCamBtn" in ORC or "jbCamArm('receipt')" in ORC))
check('카메라는 손누름 흐름 안에서 바로 (setTimeout 미룸 없음)', 'setTimeout(function' not in ORC)
check('지출 장부에 같은 영수증 중복 방지', 'v193LedgerDup(amount, cur' in html)
check('지출 보기 · 판정 탭 배선 유지', 'v193FlowExpense' in html and 'v193FlowRipoff' in html)

# ======================================================================
# ⑤ 지출 장부 날짜별 묶음
# ======================================================================
print('\n[⑤ 지출 날짜 묶음]')
check('jbTripPaint 가 날짜 묶음을 쓴다', 'v193DayGroups(list)' in JBPAINT)
check('날짜 머리(.jbledgerday) 를 그린다', "dh.className = 'jbledgerday'" in JBPAINT)
check('일별 합계', "vt('ldDaySum', '일별 합계')" in JBPAINT)
check('일별 건수', "ldDayCount" in JBPAINT)
check('합산 지출 라벨', "vt('ldTotalLab', '합산 지출')" in JBBYSUM)
check('날짜 CSS', '.jbledgerday{display:flex' in html and '.jbledgerdaysum' in html)

# ======================================================================
# ⑥ 초록 링 + '다시 사진을 넣어 주세요' (7개 국어)
# ======================================================================
print('\n[⑥ 진행 링 · 다시 사진]')
for rid in ['v186RcpRing', 'ripoffRing', 'v171StayRing', 'v173TicketRing', 'v173PassRing', 'v171EntryRing']:
    check('링 #%s (Fg/Tx 포함)' % rid,
          ('id="%s"' % rid) in html and ('id="%sFg"' % rid) in html and ('id="%sTx"' % rid) in html)
RETRY_BLOCK = block('var V193_RETRY_I18N', '};')
check('재시도 문구 7개 국어', all(("%s:'" % k) in RETRY_BLOCK for k in LANGS), '%d개 국어' % sum(("%s:'" % k) in RETRY_BLOCK for k in LANGS))
check('태국어 재시도 문구', 'กรุณาใส่รูปอีกครั้ง' in html)
check('v193RetryShow / v193RetryHide', 'function v193RetryShow(id, extra){' in html
      and 'function v193RetryHide(id){' in html)
check('메뉴 실패에도 다시 사진', 'window.v193RetryText' in html)
check('숙소·항공권·여권·QR 실패에도 다시 사진',
      all(("v193RetryShow('%s'" % i) in html for i in ['v193StayRetry', 'v173TicketRetry', 'v173PassRetry', 'v193EntryRetry', 'ripoffRetry']))
check('손으로 닫지 않는 한 안내는 계속 보인다 (숨김은 새 시도 때만)',
      html.count("v193RetryHide('v186RcpRetry')") >= 1)
check('택시도 못 읽으면 다시 사진 (7개 국어)', 'function taxiRetryHint(){' in html
      and html.count('window.v193RetryText') >= 3)

# ======================================================================
# ⑦ 사진 번역 저장 단추
# ======================================================================
print('\n[⑦ 사진 저장]')
check('#photoSaveBtn 폭 고침', '#photoSaveBtn{width:auto;min-width:44px' in html)
check('아래 큰 단추 #v193PhotoSaveBtn', 'id="v193PhotoSaveBtn"' in html and '💾 번역 사진 저장' in html)
check('번역이 끝나면 나타난다', 'v193PhotoSaveShow' in html
      and html.count('v193PhotoSaveShow(true)') >= 2)
check('새 사진이면 숨긴다', 'v193PhotoSaveShow(false)' in html)
check('v178PhotoSave 로 연결', 'window.jb178.photoSave' in html)

# ======================================================================
# ⑧ 숙소 — 다음 일차 · 전날과 같은 숙소 · 지출
# ======================================================================
print('\n[⑧ 숙소]')
# v196: 저장 뒤 '다음 일차 탭으로 자동 이동'(v193StayAdvance)은 없앴다 — 저장한 일차에 그대로 머문다
#   (준 제보 2026-12-18 영상 1000031968: "1일차 숙소 저장하기 전에 2일차로 넘어가서 1일차가 화면에 안 보여")
check('저장 뒤 후처리 3종 (v196: 자동 넘김 없음)', 'v193HotelExpense(rec)' in V171_AFTER
      and 'v193StayAdvance(rec)' not in V171_AFTER and 'v193PrevStayPaint()' in V171_AFTER)
ADV = func_src(html, 'v193StayAdvance')
check('다음 일차 탭으로', 'window.jb171.daySelect(next)' in ADV)
check('저장 중에는 넘어가지 않는다 (복사 저장)', 'v193StayAdvanceHold' in html)
PREV = func_src(html, 'v193PrevStay')
check('전날 숙소 이름·주소·전화 복사', "setv('vaultHName', prev.name || '')" in PREV
      and "setv('vaultHAddr', prev.addr || '')" in PREV and "setv('vaultHPhone', prev.phone || '')" in PREV)
check('전날 숙소를 카드로 저장', 'window.jb169.hotelAdd()' in PREV)
check('2일차부터 보이는 단추', "b.hidden = !(d >= 2);" in html and 'id="v193PrevStayBtn"' in html)
HEX = func_src(html, 'v193HotelExpense')
check('숙소 가격을 지출로 (from hotel)', "from:'hotel'" in HEX)
check('같은 날·같은 숙소는 한 번만', "if(String(e.from || '') !== 'hotel') continue;" in HEX)
check('가격을 고치면 그 줄을 고친다', 'L.save(list)' in HEX)
check('가격 파싱은 환율 도구 그대로', 'J.fxParsePrice(price, local)' in HEX)

# ======================================================================
# ⑨ 택시 — 호텔로 돌아가기
# ======================================================================
print('\n[⑨ 택시 호텔]')
check('단추가 #taxiShotRow 안', 'id="v193TaxiHotelBtn"' in html
      and html.find('id="v193TaxiHotelBtn"') < html.find('id="taxiRing"'))
check('숙소 목록 칸', 'id="v193TaxiHotelList"' in html)
TAXI_APPLY = func_src(html, 'v193TaxiApply')
check('고른 숙소를 목적지로 (taxiLast)', 'taxiLast = { place:String(h.name' in TAXI_APPLY)
check('카드·지도 다시 그리기', 'taxiPaintCard();' in TAXI_APPLY)
check('바깥에 창구 노출', 'window.v193TaxiApply = v193TaxiApply' in html)
check('목록은 저장한 숙소(1일차·2일차…)로', 'window.jb169.hotels' in html and 'v193DayLabelText(h)' in html)

# ======================================================================
# ⑩ 전자입국신고 안 항공권
# ======================================================================
print('\n[⑩ 입국신고 안 항공권]')
ENTRY = html[html.find('<div id="entryModal"'):html.find('<!-- ==== /v174 🛂 입국심사')]
check('입국신고 창 안에 항공권 칸', 'id="v193EntryTicketCard"' in ENTRY)
check('사진/앨범 올리기', 'id="v193EntryTicketCamBtn"' in ENTRY and 'id="v193EntryTicketPickBtn"' in ENTRY)
check('편명·날짜·출발·도착 직접 입력', all(('id="%s"' % i) in ENTRY for i in
      ['v193EntryFlight', 'v193EntryFlightDate', 'v193EntryFrom', 'v193EntryTo']))
check('저장 단추', 'id="v193EntryTicketSave"' in ENTRY)
check('같은 금고에 저장 (ticketSave)', 'window.jb173b.ticketSave(o)' in html)
check('사진은 금고와 같은 인식 경로 (ticketFile)', "window.jb173b.ticketFile(f)" in html)
check('입국신고를 열면 한 줄 요약도 다시', 'v193EntryTicketPaint()' in func_src(html, 'entryOpen') or
      'v193EntryTicketPaint' in block('function entryOpen()', 'return true;'))

# ======================================================================
# ⑪ QR 저장되면 올리기 칸 접기 · 미리보기는 누르면 크게
# ======================================================================
print('\n[⑪ QR 접기 · 미리보기]')
check('올리기 칸을 감싼 #v193EntryUpload', 'id="v193EntryUpload"' in ENTRY)
check('접기 단추 #v193EntryUploadToggle', 'id="v193EntryUploadToggle"' in ENTRY
      and 'aria-controls="v193EntryUpload"' in ENTRY)
# v202: 기본이 '접힘' 으로 바뀌었다 — 서류가 있든 없든 손으로 펴기 전에는 접혀 있다
check('올리기 칸은 기본 접힘 (v202)', 'function v193EntryUploadSync(count){' in html
      and '(v193EntryUploadManual === null) ? true :' in html)
check('서류 목록을 그릴 때 같이 맞춘다', 'v193EntryUploadSync(list.length)' in V171_PAINT_ENTRY)
check('미리보기는 단추 안의 그림 (누르면 뷰어)', 'class="v171entrythumbbtn"' in html
      and 'data-v171entryview="' in V171_PAINT_ENTRY)
check('미리보기 크기는 작게 (62px)', '.v171entrythumbbtn{flex:0 0 auto;width:62px;height:62px' in html)
check('큰 그림은 기존 전체화면 뷰어', "data-v171entryview=\"' + v171Esc(d.id)" in V171_PAINT_ENTRY)

# ======================================================================
# ⑫ 숙소·항공권 창의 항공권은 기본 접힘
# ======================================================================
print('\n[⑫ 항공권 접힘]')
check('접기 단추 #v193TicketFold', 'id="v193TicketFold"' in html and 'aria-controls="v193TicketBody"' in html)
check('본문은 hidden 으로 시작', 'id="v193TicketBody" hidden' in html)
check('열면 숙소가 먼저 보인다 (숙소 카드가 뒤)', html.find('id="v193TicketFold"') < html.find('id="vaultDayTabs"'))
TF = func_src(html, 'v193TicketFoldPaint')
check('창을 열 때마다 접힘', 'v193TicketFoldSet(false)' in TF)
check('접힌 줄에 저장된 편명', 'v193TicketFoldLinePaint' in html and 'id="v193TicketFoldLine"' in html)
check('사진을 올리면 펼친다', 'v193TicketFoldSet(true)' in html)

# ======================================================================
# ⑬ 호텔 이름 크게 · 바우처 문구 뺌 · 1일차 표시
# ======================================================================
print('\n[⑬ 호텔 이름 · 일차 표시]')
check('#v193StayNameBig 이 직접 입력 단추 바로 위',
      'id="v193StayNameBig"' in html and
      html.find('id="v193StayNameBig"') < html.find('id="v176HotelFold"'))
check('이름은 크게 (23px 900)', '#v193StayNameBig{font-size:23px;font-weight:900' in html)
check('이름 채우기 (입력·저장·일차 이동)', 'function v193StayNamePaint(){' in html
      and html.count('v193StayNamePaint()') >= 3)
check("'바우처 사진 저장됨' 글자를 쓰지 않는다", 'v169VoucherSaved' not in V169_HOTEL_HTML)
check('저장 목록의 앞 배지가 1일차', 'v193DayLabelText(h)' in V169_HOTEL_HTML)
check('오늘의 숙소도 1일차', 'v193DayLabelText(h)' in func_src(html, 'v169TodayHtml'))
check('일차 탭도 1일차', 'v193DayLabel(i)' in V171_DAYTABS)
check('일차 이름 7개 국어', "'Day ' + num" in html and 'วันที่ ' in html and 'Día ' in html)

# ======================================================================
# ⑭ 여권정보 창 — 반반 단추
# ======================================================================
print('\n[⑭ 반반 단추]')
VAULT = html[html.find('<div id="vaultModal"'):html.find('<!-- ==== /v169 🔒 오프라인 서류 금고')]
# v202: 이 네 단추는 여권 정보 화면에서 빠졌다 (그 자리에 신분증 저장 + 잠금)
check('v202: 전자입국·숙소 바로가기는 뺐다', all(x not in VAULT for x in
      ['vaultGoEntryBtn', 'vaultGoEntryDocsBtn', 'vaultGoTicketBtn', 'vaultGoStayBtn']))
check('v202: 신분증 저장 카드', 'id="vaultCardId"' in VAULT and 'id="v202IdSaveBtn"' in VAULT)
check('반반 CSS (flex 1)', '.v193halfrow button{flex:1 1 0' in html)
check('서류 바로가기 → 전자입국신고', "on('vaultGoEntryDocsBtn', 'click'" in html
      and 'entryOpen();' in block("on('vaultGoEntryDocsBtn', 'click'", "on('hubEntryBtn'"))
check('숙소 바로가기 → 숙소·항공권', "on('vaultGoStayBtn', 'click', v174StayOpen)" in html)
check('항공권 열기 → 숙소 창 + 항공권 펼침', 'v193TicketFoldSet(true)' in block("on('vaultGoTicketBtn', 'click'", "on('vaultGoEntryDocsBtn'"))

# ======================================================================
# ⑮ 문법 · 버전 · assets · 공지
# ======================================================================
print('\n[⑮ 문법 · 버전 · assets]')
bad = []
for k, b in enumerate(re.findall(r'<script>(.*?)</script>', html, re.S)):
    if not b.strip():
        continue
    try:
        esprima.parseScript(b)
    except Exception as e:          # noqa: BLE001
        bad.append('%d:%s' % (k, str(e)[:60]))
check('esprima — 모든 <script>', not bad, ', '.join(bad))
# v194 에서 versionCode 194 · 1.9.4 로 올렸다 — 이 검사는 'v193 기능이 들어간 이전 버전 이상'을 본다
#   (정확한 현재 버전은 tests/v194_insets_overlay_lasttrain_qr.py 가 194 / 1.9.4 로 확인한다)
_vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
check('versionCode ≥193', _vc is not None and int(_vc.group(1)) >= 193, _vc.group(1) if _vc else '')
_vn = re.search(r'versionName\s*=\s*"([\d.]+)"', GRADLE_TXT)
check('versionName ≥1.9.3', _vn is not None and tuple(int(x) for x in _vn.group(1).split('.')) >= (1, 9, 3),
      _vn.group(1) if _vn else '')
_fv = re.search(r'class="footver">June bee Version ([\d.]+)', html)
check('화면 버전 ≥1.9.3', _fv is not None and tuple(int(x) for x in _fv.group(1).split('.')) >= (1, 9, 3),
      _fv.group(1) if _fv else '')
check('공지 v193 카드 7개 국어', html.count('June bee v193') == len(LANGS),
      '%d개' % html.count('June bee v193'))
NB = block("noticeBody:{ko:'", "', en:'")
check('공지 본문 첫 카드가 v193', 0 <= NB.find('June bee v193') < NB.find('June bee v192'))
check('공지: 다시 사진을 넣어 주세요', '다시 사진을 넣어 주세요' in NB)
if os.path.exists(ASSETS):
    check('assets 동일', open(ASSETS, 'rb').read() == open(path, 'rb').read())
else:
    check('assets 동일', False, 'assets/index.html 없음')

# ======================================================================
# ⑯ 런타임 (quickjs) — 통화 추정 · 날짜 묶음 · 중복 방지 · 일차 이름
# ======================================================================
print('\n[⑯ 런타임]')
HARNESS = r'''
var __ledger = [];
var window = { jbTripLedger: { load: function(){ return __ledger; } } };
function toast(){ return true; }
'''
DAY_LABEL_SRC = func_src(html, 'v193DayLabel') + '\n' + func_src(html, 'v193DayLabelText')
JS = HARNESS + V193_PART1 + '\n' + DAY_LABEL_SRC + r'''
var r = {};
r.thai = v193CurGuess(['ผัดไทย', 'ต้มยำกุ้ง', '150', '180']);
r.jp = v193CurGuess(['ラーメン', 'お好み焼き']);
r.kanji = v193CurGuess(['炒饭']);
r.kr = v193CurGuess(['물', '맥주']);
r.vn = v193CurGuess(['Phở bò', 'Bún chả']);
r.empty = v193CurGuess([]);
r.english = v193CurGuess(['Fried rice', '150']);
r.word = v193CurGuess(['ข้าวผัด 150 บาท']);
r.mixed = v193CurGuess(['ผัดไทย', 'Fried rice', 'ต้มยำ', '']);
var L = [
  { id:'a', date:'2027-03-01', cur:'THB', amount:100, home:4000 },
  { id:'b', date:'2027-03-02', cur:'THB', amount:250, home:10000 },
  { id:'c', date:'2027-03-01', cur:'THB', amount:50, home:2000 }
];
var g = v193DayGroups(L);
r.gdates = g.length + ':' + g[0].date + ',' + g[1].date;
r.gcount = g[0].count + '/' + g[1].count;
r.gsum = g[1].byCur.THB + '/' + g[1].home;
r.gfirst = g[1].items[0].id;
__ledger = [ { id:'e1', from:'receipt', amount:1200, cur:'THB', shop:'Cafe', date:'2027-03-01', at: Date.now() } ];
r.dupSame = v193LedgerDup(1200, 'thb', 'Cafe', '2027-03-01');
r.dupOtherDay = v193LedgerDup(1200, 'THB', 'Cafe', '2027-03-05');
r.dupOtherShop = v193LedgerDup(1200, 'THB', 'Other', '2027-03-01');
r.dupOtherAmt = v193LedgerDup(999, 'THB', 'Cafe', '2027-03-01');
__ledger = [ { id:'h1', from:'hotel', amount:1200, cur:'THB', shop:'X', date:'2027-03-03', at: Date.now() } ];
r.dupHotelIgnored = v193LedgerDup(1200, 'THB', 'X', '2027-03-03');
r.day2 = v193DayLabel(2);
r.dayText = v193DayLabelText({ day:3 });
r.dayNumOnly = v193DayLabelText({ day:4 });
r.retryKo = v193RetryText();
JSON.stringify(r);
'''
res = json.loads(quickjs.Context().eval(JS))

check('run: 태국어 메뉴 → THB', res['thai'] == 'THB', res['thai'])
check('run: 일본어(가나) → JPY', res['jp'] == 'JPY', res['jp'])
check('run: 한자 → CNY', res['kanji'] == 'CNY', res['kanji'])
check('run: 한글 → KRW', res['kr'] == 'KRW', res['kr'])
check('run: 베트남어 → VND', res['vn'] == 'VND', res['vn'])
check('run: 모르면 빈 값 (GPS 로 넘긴다)', res['empty'] == '', repr(res['empty']))
check('run: 영어 메뉴는 억지로 정하지 않는다', res['english'] == '', repr(res['english']))
check('run: "บาท" 표기도 THB', res['word'] == 'THB', res['word'])
check('run: 섞여 있으면 많은 쪽', res['mixed'] == 'THB', res['mixed'])
check('run: 날짜 최근 것이 먼저', res['gdates'] == '2:2027-03-02,2027-03-01', res['gdates'])
check('run: 날짜별 건수', res['gcount'] == '1/2', res['gcount'])
check('run: 일별 합계 (현지·내 통화)', res['gsum'] == '150/6000', res['gsum'])
check('run: 그날 줄은 최근 것이 위', res['gfirst'] == 'c', res['gfirst'])
check('run: 같은 영수증이면 id 를 돌려준다', res['dupSame'] == 'e1', res['dupSame'])
check('run: 다른 날은 중복 아님', res['dupOtherDay'] == '', repr(res['dupOtherDay']))
check('run: 다른 가게는 중복 아님', res['dupOtherShop'] == '', repr(res['dupOtherShop']))
check('run: 다른 금액은 중복 아님', res['dupOtherAmt'] == '', repr(res['dupOtherAmt']))
check('run: 숙소 지출은 영수증 중복 판정에 안 걸린다', res['dupHotelIgnored'] == '', repr(res['dupHotelIgnored']))
check('run: 2일차', res['day2'] == '2일차', res['day2'])
check('run: 저장 줄의 3일차', res['dayText'] == '3일차', res['dayText'])
check('run: 숫자만 나오면 1일차 형식으로', res['dayNumOnly'] == '4일차', res['dayNumOnly'])
check('run: 재시도 문구(ko)', res['retryKo'] == '다시 사진을 넣어 주세요', res['retryKo'])


# ======================================================================
# ⑰ 런타임 — 숙소 가격 → 지출 (한 번만 · 고치면 그 줄)
# ======================================================================
print('\n[⑰ 런타임 · 숙소 지출]')
HEX_JS = r"""
var window = {};
var toast = function(){};
var __list = [];
window.JB136 = { fxAmtLabel:function(a,c){ return c+' '+a; },
                 fxParsePrice:function(t, local){ return { cur:(local||'THB'), amount:parseFloat(String(t).replace(/[^0-9.]/g,'')) }; } };
window.jbFx = { local:function(){ return 'THB'; } };
window.jbTripLedger = { load:function(){ return __list; }, save:function(l){ __list=l; return true; },
                        paint:function(){}, home:function(a,c){ return a*40; },
                        add:function(o){ o.id='h'+__list.length; __list.push(o); return true; } };
""" + func_src(html, 'v193HotelExpense') + func_src(html, 'v193LedgerNum') + r"""
var r = {};
r.first = v193HotelExpense({ name:'Grande', price:'THB 2,450', date:'2027-03-01' });
r.n1 = __list.length;
r.same = v193HotelExpense({ name:'Grande', price:'THB 2,450', date:'2027-03-01' });
r.n2 = __list.length;
r.changed = v193HotelExpense({ name:'Grande', price:'THB 2,900', date:'2027-03-01' });
r.n3 = __list.length;
r.amount = __list[0].amount;
r.from = __list[0].from;
r.noPrice = v193HotelExpense({ name:'Zero', price:'', date:'2027-03-02' });
JSON.stringify(r);
"""
hexr = json.loads(quickjs.Context().eval(HEX_JS))
check('run: 숙소 가격을 지출에 넣는다', hexr['first'] is True and hexr['n1'] == 1, str(hexr['n1']))
check('run: 같은 숙소·같은 날은 두 번 넣지 않는다', hexr['same'] is False and hexr['n2'] == 1)
check('run: 가격을 고치면 새 줄이 아니라 그 줄', hexr['changed'] is True and hexr['n3'] == 1 and hexr['amount'] == 2900,
      '금액 %s' % hexr['amount'])
check('run: 숙소 지출은 from=hotel', hexr['from'] == 'hotel')
check('run: 가격이 비면 넣지 않는다', hexr['noPrice'] is False)

print('\n%d개 검사 · 실패 %d개' % (checks[0], len(fails)))
if fails:
    print('FAILED:', ', '.join(fails))
    sys.exit(1)
print('v193 모든 검사 통과 ✅')
