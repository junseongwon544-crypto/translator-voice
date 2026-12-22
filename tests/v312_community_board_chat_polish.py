# -*- coding: utf-8 -*-
"""v312 검사 — June bee v312 (1.0.123 / versionCode 323)

  C1  📔 일기·코스 공유 사진 1장 첨부(가로 800px 이하 자동 축소 · 미리보기 · 빼기) + 맛집 후기 사진 점검
  C2  🗺️ 여행자 보드 날짜 기본값 오늘(YYYY-MM-DD)
  C3  🗺️ 여행자 보드 나갔다 재진입 시 게시글 목록 초기화
  C4  🟢 커뮤니티 서버 연결됨 배지 중복(2회) → 1개
  C5  댓글 등록 버튼 2줄 줄바꿈 수정
  C6  본인 글 🗑️ 삭제 버튼 미노출 수정 (ah 정규화 + id/닉네임 보조기록 + 403 안내 + DELETE)
  C7  커뮤니티 내 글 모아보기 + 키워드 검색
  C8  chat.html 🌐 전체/전체 도시 제거 · 내 도시(50km GPS)만 · 도시 표시 정리
  C9  새 방 만들기 도시 칸 제거 · 영문 슬러그 자동 · 한글 도시 호환 · bad_fields field별 안내
  C10 방 제목·📍 장소·⏰ 시간·👥 인원·💸 비용 + 카드/상세 표시 · 성별 누구나/여성만 · 노란 버튼 대비
  C11 면책·주의 경고 + 첫 입장·생성 확인 체크
  C12 참여 중인 내 방(activeRoomId) 유지 · 1탭 재입장 · 나가기/404 해제
  C13 참여자 프로필 사진 + 대화명 함께 표시
  C14 카톡 스타일 말풍선 좌우 배치 (본인 오른쪽 / 상대 왼쪽)
  C15 📍 지금 보기: {도시} 도시 글씨 강조 + UI 언어별 친근한 도시명
  C16 📸 여행 사진 일기 — JSON 원문 제거 · 공유=커뮤니티 게시 · 저장 이미지 정리 · 빈 지도 제거 · 원터치 닫기

  python3 tests/v312_community_board_chat_polish.py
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
HTML_PATH = os.path.join(ROOT, 'index.html')
CHAT_PATH = os.path.join(ROOT, 'chat.html')
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
GRADLE_TXT = open(os.path.join(ROOT, 'android', 'app', 'build.gradle.kts'), encoding='utf-8').read()
html = open(HTML_PATH, encoding='utf-8').read()
chat = open(CHAT_PATH, encoding='utf-8').read()
mod = open(os.path.join(ROOT, 'modules', 'v312-polish.js'), encoding='utf-8').read()
notices = open(os.path.join(ROOT, 'modules', 'notices.js'), encoding='utf-8').read()
v160 = open(os.path.join(ROOT, 'modules', 'v160-i18n.js'), encoding='utf-8').read()
LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]')

checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-72s %s' % (name[:72], detail))
    else:
        fails.append(name)
        print('  FAIL %-72s %s' % (name[:72], detail))


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


# ======================================================================
print('\n[① 버전 312 / 1.0.123 · notice v312 7개 국어 · 자산 SHA · esprima · 4.29MB]')
# ======================================================================
check('build.gradle.kts versionCode 323 · versionName "1.0.123"',
      re.search(r'versionCode\s*=\s*323\b', GRADLE_TXT) is not None and 'versionName = "1.0.123"' in GRADLE_TXT)
check('index.html 버전 표기 — 1.0.123 푸터 2곳 + 상수 2곳 + V265_VERSION_CODE = 323',
      html.count('June bee Version 1.0.123') == 2 and html.count("'1.0.' + '123'") == 2
      and 'V265_VERSION_CODE = 323' in html and '1.0.111' not in html)
check('v160-i18n appVersion 7개 국어 1.0.123', v160.count('June bee Version 1.0.123') == 7 and '1.0.111' not in v160)
check('v312 공지 카드 7개 국어 noticeBody 맨 위 · v311 아래',
      notices.count('✨ June bee v312 업데이트') == 7
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v323 업데이트" % lg) in notices for lg in LANGS)
      and notices.find('✨ June bee v312 업데이트') < notices.find('✨ June bee v311 업데이트'))
cards = re.findall(r'✨ June bee v312 업데이트</b><span class="ntx">([^<]*)</span>', notices)
check('v312 공지 — 비한국어 6개 국어 한글 0건 · 한국어에 사진·보드·삭제·내 글·동행·도시·면책·프로필·말풍선',
      len(cards) == 7
      and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)]
      and all(k in cards[0] for k in ['사진', '여행자 보드', '배지', '삭제', '내 글', '동행', '도시', '면책', '프로필', '말풍선', '강조']),
      str(len(cards)))
size_b = os.path.getsize(HTML_PATH)
check('index.html 4,290,000 B 이하', size_b <= 4290000, '%d B (여유 %d B)' % (size_b, 4290000 - size_b))
check('index.html v312 스크립트 훅(v311 다음)',
      html.find('<script src="modules/v311-polish.js"></script>') < html.find('<script src="modules/v312-polish.js"></script>'))
mods = sorted(f for f in os.listdir(os.path.join(ROOT, 'modules')) if f.endswith('.js'))
missing = [f for f in mods if not os.path.exists(os.path.join(ASSETS, 'modules', f))]
diff = [f for f in mods if f not in missing and sha(os.path.join(ROOT, 'modules', f)) != sha(os.path.join(ASSETS, 'modules', f))]
check('modules/*.js 전부 assets 동일 SHA-256', not missing and not diff, str(missing + diff))
check('index.html ↔ assets/index.html 동일 · chat.html ↔ assets/chat.html 동일',
      sha(HTML_PATH) == sha(os.path.join(ASSETS, 'index.html'))
      and os.path.exists(os.path.join(ASSETS, 'chat.html'))
      and sha(CHAT_PATH) == sha(os.path.join(ASSETS, 'chat.html')))
bad_m = []
for f in mods:
    try:
        esprima.parseScript(open(os.path.join(ROOT, 'modules', f), encoding='utf-8').read())
    except Exception as exc:
        bad_m.append((f, str(exc)[:60]))
check('esprima — 모든 모듈 문법 통과 (%d개)' % len(mods), not bad_m, str(bad_m))
chat_js = re.search(r'<script>(.*?)</script>', chat, re.S).group(1)
try:
    esprima.parseScript(chat_js)
    chat_ok = True
except Exception as exc:
    chat_ok = False
check('esprima — chat.html 인라인 스크립트 문법 통과', chat_ok)
try:
    ctx = quickjs.Context()
    ctx.eval('var window=this;')
    ctx.eval(notices)
    nb = ctx.eval('Object.keys(window.JB290_NOTICES.noticeBody).length')
    check('quickjs: notices.js 실행 OK · noticeBody 7개 언어', nb == 7, str(nb))
except Exception as exc:
    check('quickjs: notices.js 실행 OK · noticeBody 7개 언어', False, str(exc)[:120])

# ======================================================================
print('\n[② v312 모듈 단독 실행 · V312_T 7개 국어 완전성 · 순수 함수]')
# ======================================================================
MOD_OK = False
MOD_ERR = ''
try:
    cm = quickjs.Context()
    cm.eval('var window=this;')
    cm.eval(mod)
    MOD_OK = True
except Exception as exc:
    MOD_ERR = str(exc)[:160]
check('quickjs: v312-polish.js document 없이 안전 실행 · window.v312 노출', MOD_OK, MOD_ERR)
try:
    i = mod.find('var V312_T = {')
    j = mod.find('\n  };', i)
    block = mod[i:j + 5]
    ct = quickjs.Context()
    ct.eval('var window=this; var uiLang="ko";')
    ct.eval(block + '; window.__T312 = V312_T;')
    keys = json.loads(ct.eval('JSON.stringify(Object.keys(window.__T312))'))
    missing_lang, hang = [], []
    for k in keys:
        v = json.loads(ct.eval('JSON.stringify(window.__T312[%s])' % json.dumps(k)))
        for lg in LANGS:
            if not v.get(lg):
                missing_lang.append((k, lg))
            elif lg != 'ko' and HANGUL.search(v[lg]):
                hang.append((k, lg))
    check('quickjs: V312_T UI 문구 %d개 키 × 7개 국어 완전 · 비한국어 한글 0건' % len(keys),
          len(keys) >= 18 and not missing_lang and not hang, str(missing_lang[:3] + hang[:3]))
    tr = json.loads(ct.eval('JSON.stringify({mine:window.__T312.mine.ko, all:window.__T312.all.ko, ph:window.__T312.searchPh.ko, delOther:window.__T312.delOther.ko, shared:window.__T312.diaryShared.ko})'))
    check('V312_T 문구 — 내 글 · 전체 · 검색 · 다른 기기 안내 · 일기 공유 게시 알림',
          tr['mine'] == '내 글' and tr['all'] == '전체' and '검색' in tr['ph']
          and '다른 기기에서 작성된 글이라 삭제할 수 없어요' in tr['delOther']
          and '일기 공유에 게시되었습니다' in tr['shared'], str(tr))
except Exception as exc:
    check('quickjs: V312_T 7개 국어 완전성', False, str(exc)[:160])

try:
    c1 = quickjs.Context()
    c1.eval('var window=this;')
    c1.eval("window.jb276={ah:function(){return 'ABCD1234'}, nickLoad:function(){return '여행꿀벌-2993'}, state:function(){return {items:{board:[],qa:[],diary:[]}}}, localLoad:function(){return {board:[],qa:[],diary:[]}}};")
    c1.eval(mod)
    today = c1.eval('window.v312TodayStr()')
    check('quickjs: v312TodayStr() → YYYY-MM-DD', bool(re.match(r'^\d{4}-\d{2}-\d{2}$', today)), today)
    check('quickjs: v312NormAh 대소문자/공백 정규화', c1.eval("window.v312NormAh(' AB cd1234 ')") == 'abcd1234')
    # 본인 글 판별 — ah 정규화 일치
    art_mine = r"""({
      getAttribute:function(k){ return k==='data-v276-post' ? 'p1' : ''; },
      querySelector:function(s){
        if(s==='[data-v276-block]') return {getAttribute:function(){return ' abcd1234 '}};
        if(s==='.v276postMe') return {textContent:'여행꿀벌-2993'};
        return null;
      }
    })"""
    check('quickjs: v312IsMine — data-v276-block ah 대소문자/공백 정규화 일치 → 본인 글',
          c1.eval('window.v312IsMine(%s) === true' % art_mine))
    art_other = r"""({
      getAttribute:function(k){ return k==='data-v276-post' ? 'p2' : ''; },
      querySelector:function(s){
        if(s==='[data-v276-block]') return {getAttribute:function(){return 'ffffffff'}};
        if(s==='.v276postMe') return {textContent:'다른사람-1111'};
        return null;
      }
    })"""
    check('quickjs: v312IsMine — 남의 글은 false', c1.eval('window.v312IsMine(%s) === false' % art_other))
    art_nick = r"""({
      getAttribute:function(k){ return k==='data-v276-post' ? 'p3' : ''; },
      querySelector:function(s){
        if(s==='[data-v276-block]') return {getAttribute:function(){return '99999999'}};
        if(s==='.v276postMe') return {textContent:'여행꿀벌-2993'};
        return null;
      }
    })"""
    check('quickjs: v312IsMine — ah 불일치여도 내 닉네임과 일치하면 후보(서버 403으로 최종 검증)',
          c1.eval('window.v312IsMine(%s) === true' % art_nick))
except Exception as exc:
    check('quickjs: v312 순수 함수', False, str(exc)[:160])

# ======================================================================
print('\n[③ C1~C7 커뮤니티 · 여행자 보드]')
# ======================================================================
check('C1 — 일기·코스 공유 사진 첨부 UI(v312DiaryPhotoInput·Btn·Prev·Del) + 사진은 v307-open 일 때만 표시',
      all(x in mod for x in ['v312DiaryPhotoInput', 'v312DiaryPhotoBtn', 'v312DiaryPhotoPrev', 'v312DiaryPhotoDel',
                             'v276SharePanel.v307-open .v312PhotoWrap', 'v312ZoomHint' if False else 'v312PhotoHint'])
      and 'v276SharePanel' in mod)
check('C1 — 자동 축소: 가로 800px 이하 · JPEG 품질 반복 · 본문 한도 안(22,000자 이하)',
      'v312CompressPhoto' in mod and 'widths = [800' in mod and "toDataURL('image/jpeg'" in mod
      and 'out.length <= 22000' in mod and 'v312DataUrlBytes' in mod)
check('C1 — 업로드/표시 연동: POST payload photo · 로컬 저장 item.photo · 표시 .v312CommPhoto',
      'payload.photo = photo' in mod and 'v312PhotoCacheSet' in mod and 'v312CommPhoto' in mod
      and 'v312PostPhoto' in mod and '댓글' not in mod[:0])
check('C1 점검 — 맛집 후기 기존 사진 첨부(가로 800px) 유지',
      'v285FoodPhotoInput' in html and 'v285FoodCompressFile' in html and 'V285_FOOD_PHOTO_MAX_W = 800' in html)
check('C2 — 여행자 보드 날짜 기본값 오늘(YYYY-MM-DD) 자동 입력 (빈칸일 때만)',
      'v312TodayStr' in mod and "getElementById" in mod and 'v276BoardRoom' in mod
      and "room.value = v312TodayStr()" in mod and 'v312BoardOnOpen' in mod and 'v307WriteBtn-board' in mod)
check('C3 — 보드 재진입/뒤로가기 시 글쓰기 폼 접고 게시글 목록으로 초기화',
      'v312BoardResetToFeed' in mod and "classList.contains('on')" in mod and 'btn.click()' in mod
      and "['v276BoardTitle', 'v276BoardBody', 'v276BoardRoom']" in mod
      and "v276BoardBack" in mod and "v276IcoBoard" in mod and 'v312BoardOnOpen' in mod)
check('C4 — 🟢 커뮤니티 서버 연결됨 배지 중복 제거 (패널 열리면 #v276HubMode 숨기고 패널 배지 1개만)',
      'v312DedupeBadges' in mod and "v312El('v276HubMode')" in mod and 'hub.hidden = true' in mod
      and 'activePanel' in mod and 'activeMode' in mod and 'v276SharePanel' in mod and 'v276BoardPanel' in mod)
try:
    cd = quickjs.Context()
    cd.eval("var window=this; var __els={v276BoardPanel:{hidden:false},v276SharePanel:{hidden:true},v276QaPanel:{hidden:true},v276BestPanel:{hidden:true},v276SoonPanel:{hidden:true},v276HubMode:{hidden:false,textContent:'srv'},v276BoardMode:{hidden:false,style:{display:'none'},textContent:'srv'},v276DiaryMode:{hidden:false,style:{display:''},textContent:'srv'},v276QaMode:{hidden:false,style:{display:''},textContent:'srv'}}; var document={readyState:'loading',getElementById:function(id){return __els[id]||null},addEventListener:function(){},createElement:function(){return {style:{},setAttribute:function(){}}},head:{appendChild:function(){}}};;")
    cd.eval(mod)
    cd.eval("window.v312DedupeBadges()")
    hub_hidden = cd.eval('__els.v276HubMode.hidden')
    board_shown = cd.eval('__els.v276BoardMode.hidden === false && __els.v276BoardMode.style.display === \'\'')
    others_hidden = cd.eval('__els.v276DiaryMode.hidden === true && __els.v276QaMode.hidden === true')
    cd.eval("__els.v276BoardPanel.hidden=true; __els.v276HubMode.hidden=true; window.v312DedupeBadges();")
    hub_back = cd.eval('__els.v276HubMode.hidden === false')
    check('quickjs: v312DedupeBadges — 패널 열림 → 허브 숨김 + 해당 패널 배지 1개 표시 / 허브 화면 → 허브 배지 복귀',
          hub_hidden is True and board_shown is True and others_hidden is True and hub_back is True)
except Exception as exc:
    check('quickjs: v312DedupeBadges', False, str(exc)[:140])
check('C5 — 댓글 등록 버튼 줄바꿈 수정 (white-space:nowrap · flex-shrink:0 · 입력창 min-width:0;flex:1)',
      '.v276replyBox .v276btn' in mod and 'white-space:nowrap' in mod and 'flex-shrink:0' in mod
      and '.v276replyBox .v276replyIn{flex:1 1 auto;min-width:0}' in mod and 'data-v276-reply-send' in mod)
check('C6 — 본인 글 판별 보강: ah 정규화 + 로컬 id/nick 보조 기록(jb312_my_posts_v1) + 닉네임 보조',
      'v312IsMine' in mod and 'jb312_my_posts_v1' in mod and 'v312RememberMyPost' in mod
      and 'v312NormAh' in mod and 'data-v276-block' in mod and 'data-v276-ah' in mod
      and '.v276postMe' in mod)
check('C6 — 목록 행(.v307rowMeta) + 상세(.v276postActs·#v307PostDetail) 모두 🗑️ 삭제 버튼(data-v307-del)',
      'v312EnsureDeleteButtons' in mod and "querySelector('.v307rowMeta')" in mod
      and "querySelector('.v276postActs')" in mod and 'v312RowDel' in mod
      and "v312El('v307PostDetail')" in mod and 'data-v307-delkind' in mod)
check('C6 — DELETE 200 즉시 제거 / 403 친절 안내 / 404·405 로컬 제거+안내',
      "method:'DELETE'" in mod and 'v312DoDelete' in mod and 'res.status === 403' in mod
      and 'delOther' in mod and '(res.status === 404 || res.status === 405)' in mod
      and 'dropAll()' in mod and 'v312DropState' in mod and 'v312RemoveLocal' in mod)
check('C7 — 내 글 필터 탭(data-v312-mine) + 키워드 검색(data-v312-q) + 빈 결과 안내',
      'v312Tools-' in mod and 'data-v312-mine' in mod and 'data-v312-q' in mod
      and 'v312ApplyFilter' in mod and 'v312Empty-' in mod and 'textContent' in mod
      and 'v312MineOnly' in mod and 'v312Q' in mod)

# ======================================================================
print('\n[④ C8~C15 chat.html — 도시 인증 · 방 만들기 · 경고 · 내 방 · 프로필/말풍선/도시명]')
# ======================================================================
check('C8 — 🌐 전체 도시 버튼/도시 검색 입력 제거 (#call·#ci·allCities·cityPh 없음)',
      'allCities' not in chat and 'id="call"' not in chat and 'id="ci"' not in chat
      and 'cityPh' not in chat and '__all__' not in chat)
check('C8 — 상단 도시 표시 #cityNow · 내 도시(50km GPS) 인증만 · 클라이언트 정규화 필터',
      'id="cityNow"' in chat and 'nearestCity' in chat and 'locateCity' in chat
      and 'getCurrentPosition' in chat and '50' in chat and 'filterRooms' in chat
      and '/meet/rooms?kind=' in chat and 'sameCity' in chat and 'cityUnknown' in chat)
check('C8 — 왼쪽 빈 칸 대신 현재 도시 표시/확인 중/모름 플레이스홀더',
      'paintCityNow' in chat and 'cityLocating' in chat and 'cityUnknown' in chat and 'cityViewingLab' in chat)
check('C8/C10 — 앱 🤝 동행·번개 모달: 🌐 전체 도시 버튼 DOM 제거 + 방 카드 👥·💸 칩 보강',
      'v312StripMeetCityAll' in mod and 'v306MeetModal' in mod and '[data-v306-act="meet-city"]' in mod
      and 'v312RoomInfo' in mod and "'👥 ' + inf.people" in mod and "'💸 ' + inf.cost" in mod)
check('C9 — 새 방 만들기 도시 입력 칸 제거 · 자동 영문 슬러그 · 도시 없으면 안내',
      'id="cc"' not in chat and 'id="cpl"' in chat and 'id="cat"' in chat and 'id="cpc"' in chat and 'id="ccost"' in chat
      and 'slugOf' in chat and 'var city=slugOf(' in chat and 'eFieldCity' in chat
      and '도시 정보를 확인할 수 없어요' in chat and '방 제목을 입력해 주세요' in chat)
check('C9 — bad_fields field별 안내 (fieldMsg · eField* · 에러 토스트에 field 전달)',
      'function fieldMsg' in chat and "city:'eFieldCity'" in chat and "title:'eFieldTitle'" in chat
      and "toast(fieldMsg(r.d&&r.d.field))" in chat and 'eTxt(d.error,d.genderFilter,d.field)' in chat)
check('C10 — 방 제목·📍 장소·⏰ 시간·👥 인원·💸 비용 입력 + 카드/상세(infoChips) 표시',
      all(x in chat for x in ['placePh', 'timePh', 'peoplePh', 'costPh', 'roomInfo', 'composerDesc', 'infoChips'])
      and "add('📍'" in chat and "add('⏰'" in chat and "add('👥'" in chat and "add('💸'" in chat
      and 'if(infoChips(ri,r))A(c,ri);' in chat and 'if(infoChips(ri,r))A(h,ri);' in chat)
check('C10 — 성별 필터 [누구나] [👩 여성만] 2가지만 (남성만 버튼 제거)',
      'data-gf="male"' not in chat and 'gfMale' not in chat and 'data-gf="all"' in chat and 'data-gf="female"' in chat
      and "gfAll:['누구나'" in chat and "gfFemale:['👩 여성만'" in chat)
check('C10 — 노란 버튼 글씨 진한 대비 (#111827) — .ch.on · .pr · #cmp button',
      '.ch.on{background:var(--ac);border-color:var(--ac);color:#111827' in chat
      and '.pr{background:var(--ac);border:0;border-radius:12px;padding:9px 14px;font-weight:800;color:#111827' in chat
      and '#cmp button{background:var(--ac);border:0;border-radius:12px;padding:0 14px;font-weight:800;color:#111827' in chat)
DISCLAIMER = '개인 간 만남·거래에서 발생하는 문제에 대해 June bee는 책임을 지지 않습니다. 금전 요구·선입금·개인정보·외부 링크에 주의하시고, 반드시 사람 많은 공공장소에서 만나세요.'
check('C11 — 면책·주의 경고 문구 정확히 + 방 만들기/입장 시트 양쪽 표시',
      DISCLAIMER in chat and chat.count('data-i18n="disclaimer"') == 2
      and 'id="csh"' in chat and 'id="ash"' in chat)
check('C11 — 첫 입장·생성 확인 체크 없으면 버튼 비활성 (#cack→#cok · #aack→#aok)',
      'id="cack"' in chat and 'id="aack"' in chat and 'id="cok" class="pr" data-i18n="createBtn" disabled' in chat
      and 'id="aok" class="pr" data-i18n="enterBtn" disabled' in chat
      and "$('cack').onchange=function(){$('cok').disabled=!this.checked}" in chat
      and "$('aack').onchange=function(){$('aok').disabled=!this.checked}" in chat
      and 'openAck' in chat and 'requestEnter' in chat)
check('C12 — 참여 중인 내 방: activeRoomId 저장 · 상단 배너 · 1탭 재입장',
      'activeRoomId' in chat and 'jb_meet_active_room_v1' in chat and 'id="activeBar"' in chat
      and 'activeGet' in chat and 'activeSet' in chat and 'activeClear' in chat and 'paintActive' in chat
      and "activeRoom:['🏠 참여 중인 내 방'" in chat and 'requestEnter(a)' in chat)
check('C12 — 나가기 버튼 · 404/만료 해제 · 로비 뒤로가기는 유지(배너로 재입장)',
      'function leaveRoom(){activeClear();lobby();}' in chat
      and "lb.id='lvbtn'" in chat and 'leaveBtn' in chat and 'function checkActive()' in chat
      and "e==='not_found'||e==='expired'||e==='closed'" in chat and 'activeClear();notice(' in chat
      and "['bk',lobby]" in chat and 'ackHas' in chat)
check('C13 — 메시지·참여자 목록에 프로필 사진 + 대화명 함께 표시 (미설정/로드 실패 🐝 폴백)',
      'm.avatarUrl||m.avatar||m.photo||m.photoUrl||m.av' in chat
      and 'm.nickname||m.nick||m.name' in chat
      and 'A(r,avEl(m.av));' in chat and "A(c,E('div','nk',m.nick||''));" in chat
      and 'avEl(S.me.av)' in chat and 'paintParts' in chat and 'id=\'parts\'' in chat or 'id="parts"' in chat
      and "el.textContent='🐝'" in chat and "avatar:S.me.av,photo:S.me.av,nickname:S.me.nick" in chat
      and "avatarUrl:S.me.av,avatar:S.me.av,photo:S.me.av" in chat)
check('C14 — 카톡식 좌우 말풍선 CSS (본인 오른쪽 · 구분 색 + 고대비 글씨 · 상대 왼쪽)',
      '.rw.me{flex-direction:row-reverse}' in chat and '.rw.me .cl{align-items:flex-end}' in chat
      and '.rw.me .bb{background:#ffe082;color:#1f2937' in chat
      and '.rw.me .mt{justify-content:flex-end}' in chat
      and '.bb{background:var(--ot);color:var(--tx);border:1px solid var(--ln)' in chat
      and 'data-mine' in chat)
check('C15 — 📍 지금 보기: {도시} 강조 (cityBig 크게·굵게·진한 색) + UI 언어별 친근한 도시명',
      "cityViewingLab:['📍 지금 보기: '" in chat and '.cityBig{font-size:19px;font-weight:900;color:#b45309' in chat
      and ('CITY=[' in chat or 'var CITY=[' in chat) and 'function cityName' in chat)

try:
    ck = quickjs.Context()
    ck.eval('var window=this;')
    ck.eval(chat_js)
    vals = json.loads(ck.eval('JSON.stringify({b:window.__jbChat.slugOf("방콕"),p:window.__jbChat.slugOf("파타야"),cm:window.__jbChat.slugOf("Chiang Mai"),dn:window.__jbChat.slugOf("Da Nang"),sc:window.__jbChat.slugOf("서울"),same1:window.__jbChat.sameCity("방콕","bangkok"),same2:window.__jbChat.sameCity("pattaya","bangkok"),n1:window.__jbChat.cityName("pattaya"),n2:window.__jbChat.cityName("bangkok"),n3:window.__jbChat.cityName("seoul"),desc:window.__jbChat.composerDesc("4명","300바트"),info:window.__jbChat.roomInfo({desc:"👥 4명 · 💸 300바트"}),info2:window.__jbChat.roomInfo({people:"2",cost:"100 THB"}),m1:window.__jbChat.isMineP({ah:"ABCD"},{ah:"abcd"}),m2:window.__jbChat.isMineP({ah:"zzzz"},{ah:"abcd"}),m3:window.__jbChat.isMineP({uid:"u1"},{uid:"u1"}),m4:window.__jbChat.isMineP({me:true},{ah:"abcd"}),m5:window.__jbChat.isMineP({uid:"u2"},{ah:"abcd"}),m6:window.__jbChat.isMineP({nick:"꽃길"},{ah:"abcd",nick:"꽃길"})})'))
    check('quickjs C9 — 한글·공백·대문자 도시 → 영문 슬러그 (방콕→bangkok · 파타야→pattaya · Chiang Mai→chiangmai · Da Nang→danang)',
          vals['b'] == 'bangkok' and vals['p'] == 'pattaya' and vals['cm'] == 'chiangmai' and vals['dn'] == 'danang')
    check('quickjs C9/C8 — 한글 도시 저장 방 호환 비교 (방콕==bangkok · pattaya!=bangkok)',
          vals['same1'] is True and vals['same2'] is False)
    check('quickjs C10 — 예상 인원·비용 desc 압축/복원 (👥 4명 · 💸 300바트)',
          '👥 4명' in vals['desc'] and '💸 300바트' in vals['desc']
          and vals['info']['people'] == '4명' and vals['info']['cost'] == '300바트'
          and vals['info2']['people'] == '2' and vals['info2']['cost'] == '100 THB')
    check('quickjs C14 — 본인 판별 (ah 대소문자 · uid · me · ah 불일치 시 다른 사람)',
          vals['m1'] is True and vals['m2'] is False and vals['m3'] is True and vals['m4'] is True
          and vals['m5'] is False and vals['m6'] is True)
    check('quickjs C15 — 도시 화면 표시 한국어 친근한 이름 (pattaya→파타야 · bangkok→방콕 · seoul→서울)',
          vals['n1'] == '파타야' and vals['n2'] == '방콕' and vals['n3'] == '서울', json.dumps([vals['n1'], vals['n2'], vals['n3']], ensure_ascii=False))
except Exception as exc:
    check('quickjs chat.html 순수 함수', False, str(exc)[:160])

try:
    cke = quickjs.Context()
    cke.eval('var window=this; var navigator={language:"en-US"};')
    cke.eval(chat_js)
    en_name = cke.eval('window.__jbChat.cityName("pattaya")')
    check('quickjs C15 — UI 언어 en 이면 pattaya → Pattaya', en_name == 'Pattaya', en_name)
except Exception as exc:
    check('quickjs C15 en 표시', False, str(exc)[:120])

# ======================================================================
print('\n[⑤ C16 📸 여행 사진 일기 — JSON 정리 · 공유 분리 · 저장 정리 · 지도 제거 · 원터치 닫기]')
# ======================================================================
check('C16-1 — JSON 펜스·잘린 JSON 안전 파싱(v312ExtractDiary · v312CleanDiaryDom · v312CleanDiaryText)',
      'v312ExtractDiary' in mod and 'v312CleanDiaryDom' in mod and 'v312CleanDiaryText' in mod
      and '```(?:json)?' in mod and '"diary"' in mod and 'v265DiaryBody' in mod and 'v265DiaryDayTitle' in mod)
try:
    cx = quickjs.Context()
    cx.eval('var window=this;')
    cx.eval(mod)
    raw1 = '```json\n{"title":"도톤보리 산책","route":[{"time":"10:00","name":"도톤보리"}],"diary":"오늘은 도톤보리를 걸었다.\\n재미있었다."}\n```'
    r1 = json.loads(cx.eval('JSON.stringify(window.v312ExtractDiary(%s))' % json.dumps(raw1)))
    raw2 = '```json\n{"title":"비 오는 날","diary":"아침부터 비가 와서 우산을 썼다. 그리고 골목을 걷다가'
    r2 = json.loads(cx.eval('JSON.stringify(window.v312ExtractDiary(%s))' % json.dumps(raw2)))
    raw3 = '평범한 일기 본문입니다.'
    r3 = json.loads(cx.eval('JSON.stringify(window.v312ExtractDiary(%s))' % json.dumps(raw3)))
    check('quickjs C16-1 — 완성 JSON 펜스 → 제목·본문만 (JSON/route 원문 없음, 줄바꿈 복원)',
          r1['title'] == '도톤보리 산책' and r1['diary'] == '오늘은 도톤보리를 걸었다.\n재미있었다.'
          and 'route' not in r1['diary'] and '{' not in r1['diary'])
    check('quickjs C16-1 — 잘린 JSON → title·diary 정규식 추출', r2['title'] == '비 오는 날' and '아침부터 비가 와서' in r2['diary']
          and '{' not in r2['diary'] and '"diary"' not in r2['diary'])
    check('quickjs C16-1 — 일반 일기 글은 그대로 유지', r3['diary'] == '평범한 일기 본문입니다.')
except Exception as exc:
    check('quickjs C16-1 JSON 정리', False, str(exc)[:160])
check('C16-2 — 공유 버튼은 커뮤니티 일기·코스 공유(kind:diary) 게시 + "일기 공유에 게시되었습니다" 알림',
      "pbtn.id === 'v307PcSave') v312SaveClean(); else v312ShareDiary();" in mod
      and 'function v312ShareDiary' in mod and "kind:'diary'" in mod and "URL" in mod
      and "diaryShared:{ko:'📔 일기 공유에 게시되었습니다'" in mod
      and "st.items.diary.unshift(it)" in mod and "v312RememberMyPost(it.id" in mod)
check('C16-2 — 이미지 저장은 기기 사진첩 저장(savePngToGallery) + 저장 알림 분리',
      'function v312SaveClean' in mod and 'v312DiaryCanvas' in mod and 'savePngToGallery' in mod
      and "saveDone:{ko:'📥 사진첩에 저장했어요'" in mod and 'v312SaveClean();' in mod)
block = mod[mod.find('function v312DiaryCanvas'):mod.find('function v312SaveClean')]
check('C16-3·4 — 저장 이미지는 폴라로이드 사진 + 제목 + 본문만 (버튼·안내문구·지도·동선 제외)',
      'v312DiaryDayData' in block and 'drawImage' in block and "ctx.fillText(titleLines" in block
      and "ctx.fillText(bodyLines" in block
      and 'v307PcSave' not in block and 'v307PcShare' not in block and 'v307pcHint' not in block
      and 'v265DiaryMapBox' not in block and 'route' not in block and '지도' not in block)
check('C16-4 — 하단 빈 파란 지도 제거 CSS + DOM 제거 (#v265DiaryMapBox · .v265dMapBox)',
      '#v265DiaryMapBox,.v265dMapBox{display:none !important}' in mod
      and "querySelectorAll('#v265DiaryMapBox, .v265dMapBox')" in mod and 'removeChild(mp)' in mod)
check('C16-5 — 전체 화면 일기 원터치 닫기 (버튼 제외, #v307Postcard 아무 곳이나 탭 → 닫힘 보장)',
      'v312ClosePostcard' in mod and "var pbtn = v312Closest(t, '#v307PcBar button');" in mod
      and "if(v312Closest(t, '#v307Postcard')){" in mod and 'v312ClosePostcard();\n            return;' in mod
      and "window.v307.postcardClose" in mod)

print('\n' + '=' * 70)
print('v312 검사 %d개 · 실패 %d개' % (checks[0], len(fails)))
if fails:
    print('FAILED:')
    for f in fails:
        print('  -', f)
    sys.exit(1)
print('PASS')
