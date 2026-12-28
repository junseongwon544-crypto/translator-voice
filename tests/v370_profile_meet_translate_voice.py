#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v370 검사 — June bee v370 (1.0.173 / versionCode 370) — 🪪 프로필 편집 · 🤝 동행/번개 2섹션 · 🌐 BeeChat 자동번역 실연결 · 🎤 음성 타이핑 · 🐝 커뮤니티 Bearer
  A. 프로필 편집 창 — 사진(아바타 256px 업로드) · 이름 · 한 줄 상태 · 국가(기본 KR 🇰🇷) · 국가가 비면 KR 로 채워 저장·표시 · flagOf 전 세계 국기
  B. 커뮤니티 「동행·번개」 2섹션 — 🤝 동행 게시글 보드(언제부터·며칠·언제까지·어디·한 줄 내용 · /community kind:'meet') / ⚡ 번개 BeeChat 번개방
     · ⚡ 번개는 36시간 안에 만나는 모임만 (날짜만 고르면 오늘·내일만) · 먼 날짜는 동행 글로 안내
  C. BeeChat 자동 번역 — 번역기 앱 API(window.jbTranslateQ) + 구글 번역 웹(gtx) 경로 · 원문 유지 · 큰 번역/작은 원문 · 폴링 새 메시지도 번역
  D. BeeChat 음성 타이핑 — 입력줄 🎤 토글 · SpeechRecognition(앱은 AndroidBridge.startListening) · 받아쓴 글 입력창에 · 7개 국어
  E. 커뮤니티 선택 로그인 — BeeChat 세션(Bearer)이 있으면 /community 요청에 Authorization 자동 첨부 · 비로그인은 기존 uid 그대로
  F. v369 경미 2건 — ?check=1 reason:'reserved_prev' 예약 문구 · v361 주석 30일
  실행: LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v370_profile_meet_translate_voice.py
"""
import json, os, re, sys, time, hashlib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MOD_DIR = os.path.join(ROOT, 'modules')
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android/app/src/main/assets')
SHOTS = os.path.join(os.path.dirname(ROOT), 'v370-shots')
os.makedirs(SHOTS, exist_ok=True)
URL = 'file://' + INDEX
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
if not os.path.exists(EXE):
    EXE = None

PASS = 0; FAIL = 0; FAILED = []
def check(name, cond, detail=''):
    global PASS, FAIL
    if cond:
        PASS += 1; print('  OK   ' + name)
    else:
        FAIL += 1; FAILED.append(name); print('  FAIL ' + name + ('   ' + str(detail)[:500] if detail != '' else ''))

def mod(f): return open(os.path.join(MOD_DIR, f), encoding='utf-8').read()
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()

html = open(INDEX, encoding='utf-8').read()
NOTICES = mod('notices.js')
GRADLE_TXT = open(os.path.join(ROOT, 'android/app/build.gradle.kts'), encoding='utf-8').read()
MANIFEST = open(os.path.join(ROOT, 'android/app/src/main/AndroidManifest.xml'), encoding='utf-8').read()
V160 = mod('v160-i18n.js'); V349F = mod('v349-fixes.js'); V342B = mod('v342-beechat-error-report.js')
CH3 = mod('ch3-messenger.js'); V347B = mod('v347-beechat.js'); MEET = mod('v370-meet.js'); VOICE = mod('v370-beechat.js')
PROF = mod('v370-profile.js'); V348 = mod('v348-meet.js'); V310 = mod('v310-polish.js'); HUB = mod('v281-hub.js')
IDJS = mod('v361-beechat-id.js'); GEMS = mod('v347-gems.js'); CLEAN = mod('v366-beechat-clean.js'); ADD = mod('v363-beechat-add.js')

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]')
def seven(row):
    if not row: return False
    for lg in LANGS:
        m = re.search(r"(?<![\w])" + lg + r":\s*(?:'(?:[^'\\]|\\.)*'|\"(?:[^\"\\]|\\.)*\")", row)
        if not m: return False
    return True
def row_of(src, key):
    m = re.search(r"^\s*" + key + r":\s*\{([^\n]*)\},?\s*$", src, re.M)
    return ('{' + m.group(1) + '}') if m else ''
def langs_of(row):
    return dict(re.findall(r"(?<![\w])(ko|en|ja|zh|th|vi|es):\s*'((?:[^'\\]|\\.)*)'", row or ''))
def seven_clean(row):
    if not seven(row): return False
    d = langs_of(row)
    for lg in LANGS[1:]:
        if HANGUL.search(d.get(lg, '')): return False
    return True

# ============================================================
print('\n[⓪ 버전 1.0.173 / 370 · index 용량 · 미러 · 권한 · esprima · 공지]')
# ============================================================
check('⓪-1 build.gradle.kts versionCode 382 · versionName "1.0.182"',
      re.search(r'versionCode\s*=\s*382\b', GRADLE_TXT) is not None and 'versionName = "1.0.182"' in GRADLE_TXT)
check('⓪-2 index.html 버전 — 1.0.173 푸터 2곳 · V265_VERSION 170 · V265_VERSION_CODE 370 · 1.0.169 잔존 0',
      html.count('June bee Version 1.0.182') == 2
      and "var V265_VERSION = '1.0.' + '182', V265_VERSION_CODE = 382;" in html
      and "if(!ver) ver = '1.0.' + '182';" in html and '1.0.175' not in html)
check('⓪-3 v160 appVersion 1.0.173 (7개) · v349 verFallback 1.0.173 · v342 오류보고 1.0.173/370',
      V160.count('June bee Version 1.0.182') == 7 and 'June bee Version 1.0.182' in V349F
      and "var VERSION = '1.0.182', VERSION_CODE = 382;" in V342B)
check('⓪-4 모듈 VERSION 370 — var VERSION = 370 · version: 373 · 잔존 369 없음 (v370 3모듈 포함)',
      'var VERSION = 373;' in MEET and 'var VERSION = 373;' in VOICE and 'var VERSION = 373;' in PROF
      and 'var VERSION = 373;' in ADD and 'var VERSION = 373;' in IDJS
      and all(('var VERSION = 369;' not in mod(f)) and ('version: 369,' not in mod(f)) and ('version: 369 ' not in mod(f))
              for f in os.listdir(MOD_DIR) if f.endswith('.js')))
size = len(html.encode('utf-8'))
check('⓪-5 index.html ≤ 4,290,000 B (%d B · 여유 %d B) · v370 script 태그 0 (v370-loader 로)' % (size, 4290000 - size),
      size <= 4290000 and '<script src="modules/v370' not in html and 'v370-profile.js' not in html)
mism = []
if sha(INDEX) != sha(os.path.join(ASSETS, 'index.html')): mism.append('index.html')
for f in sorted(os.listdir(MOD_DIR)):
    if not f.endswith('.js'): continue
    ap = os.path.join(ASSETS, 'modules', f)
    if (not os.path.exists(ap)) or sha(os.path.join(MOD_DIR, f)) != sha(ap): mism.append(f)
check('⓪-6 assets 미러 해시 일치 (index.html + modules/*.js)', mism == [], mism[:4])
try:
    import esprima
    bad_syn = []
    for f in sorted(os.listdir(MOD_DIR)):
        if f.endswith('.js'):
            try: esprima.parseScript(open(os.path.join(MOD_DIR, f), encoding='utf-8').read())
            except Exception as e:  # noqa: BLE001
                bad_syn.append(f + ': ' + str(e)[:60])
    check('⓪-7 esprima 구문 검사 — modules/*.js 전체 OK', bad_syn == [], bad_syn[:4])
except ImportError:
    print('  SKIP esprima 없음')
forbidden = [p for p in ['CALL_PHONE', 'MEDIA_PROJECTION', 'USE_EXACT_ALARM', 'SCHEDULE_EXACT_ALARM'] if re.search(r'<uses-permission[^>]*' + p, MANIFEST)]
check('⓪-8 금지 권한 0건 · 패키지명 유지', forbidden == [] and 'com.junseongwon.translatorvoice' in GRADLE_TXT, forbidden)
mb = re.search(r"noticeBody:\s*\{(.*)\}\s*;\n", NOTICES, re.S)
mko = re.search(r"ko:'(.*?)',\s*en:'", mb.group(1), re.S)
nb = mko.group(1) if mko else None
check('notices.js — 한국어 맨 위 ncard = v377 업데이트 (탭 진동 · 제휴 특가 · 밀어 넘기기 · 프로필 편집) · v376 카드는 그 아래',
      nb is not None and nb.startswith('<div class="ncard"><b class="nttl">June bee v382 업데이트</b>')
      and '개인 API 키' in nb and 'AI 튜터' in nb and '다시 번역' in nb and 'AI 일기' in nb and 'AI 코스' in nb
      and nb.split('</div>', 1)[1].startswith('<div class="ncard"><b class="nttl">June bee v381 업데이트</b>'))
ok_n = True; det_n = []
for lg in LANGS:
    mm = re.search(r"(?<![\w])" + lg + r":'((?:[^'\\]|\\.)*)'", mb.group(1), re.S)
    if not mm or not mm.group(1).startswith('<div class="ncard"><b class="nttl">June bee v382'):
        ok_n = False; det_n.append(lg + ':top'); continue
    if lg != 'ko' and HANGUL.search(mm.group(1).split('</div>', 1)[0]):
        ok_n = False; det_n.append(lg + ':hangul')
    if not mm.group(1).split('</div>', 1)[1].startswith('<div class="ncard"><b class="nttl">June bee v381'):
        ok_n = False; det_n.append(lg + ':v369not2nd')
check('⓪-10 notices v376 카드 7개 국어 맨 위 · v375 카드 바로 아래 · 비한국어 한글 0', ok_n, det_n)

# ============================================================
print('\n[① A. 프로필 편집 — 정적]')
# ============================================================
check('①-1 프로필 편집 창 — 사진 칸(#v370AvPick·data-act=pickAvatar · #v370AvFile · #v370AvPrev · #v370AvNote) · 국가 칸(#ch3CountryInput maxlength=2 · #v370CtyFlag · 기본 KR) · 이름·한줄 상태 유지',
      'class="ch3-field v370avfield"' in CH3 and 'id="v370AvPick" data-act="pickAvatar"' in CH3
      and 'id="v370AvFile" accept="image/*"' in CH3 and 'id="v370AvPrev"' in CH3 and 'id="v370AvNote"' in CH3
      and 'id="ch3CountryInput" maxlength="2"' in CH3 and 'id="v370CtyFlag"' in CH3
      and "var cty0 = normCountryCode(p.country) || 'KR';" in CH3
      and 'id="ch3NickInput"' in CH3 and 'id="ch3StatusInput"' in CH3 and 'id="ch3CityInput"' in CH3)
check('①-2 국가 기본값 — normCountryCode·meCountry · 친구 탭 내 줄(v366profsub)·내 카드(ch3-sub)가 meCountry(me) 로 🇰🇷 · loadAll 에서 비면 KR 저장(updateProfile({ country: \'KR\' }))',
      'function normCountryCode(v)' in CH3 and 'function meCountry(me)' in CH3
      and "esc(countryLabel(meCountry(me)) || '🇰🇷 KR')" in CH3 and CH3.count("esc(countryLabel(meCountry(me)) || '🇰🇷 KR')") >= 2
      and "if (state.profile && !normCountryCode(state.profile.country)) {" in CH3
      and "var pres = await a.updateProfile({ country: 'KR' });" in CH3)
check('①-3 flagOf 전 세계 국기 — 두 글자 국가 코드면 Regional Indicator (하드코딩 10개 목록 제거)',
      "String.fromCodePoint(0x1F1E6 + c.charCodeAt(0) - 65, 0x1F1E6 + c.charCodeAt(1) - 65)" in CH3
      and "var map = { KR: '🇰🇷'" not in CH3)
check('①-4 사진 — pickAvatarFile·handleAvatarPicked·avatarResize(256px JPEG) · /ch3/files 업로드 결과 photoFileId|fileId|file.id · 고른 사진 preview 저장 · 빼기(clearAvatar)',
      'function pickAvatarFile()' in CH3 and 'async function handleAvatarPicked(file)' in CH3 and 'function avatarResize(file, cb)' in CH3
      and "var S = 256, cv = document.createElement('canvas'); cv.width = S; cv.height = S;" in CH3
      and "up = await api().uploadFile({ name: 'avatar.jpg', mime: 'image/jpeg'" in CH3
      and "state.avatarDraft = { type: 'photo', fileId: fid };" in CH3 and "state.previews[fid] = dataUrl;" in CH3
      and "if (act === 'clearAvatar')" in CH3)
check('①-5 저장 — photoFileId · avatar{type:\'photo\',fileId} 함께 보냄 · 국가 비면 KR · 서버 응답에 사진 없어도 방금 고른 사진 유지 · avatarDraft 초기화',
      "patch.photoFileId = state.avatarDraft.fileId;" in CH3
      and "patch.avatar = { type: 'photo', fileId: state.avatarDraft.fileId };" in CH3
      and "var cty = normCountryCode(country ? country.value : '') || 'KR';" in CH3
      and "state.profile.avatar = { type: 'photo', fileId: state.avatarDraft.fileId };" in CH3
      and "state.avatarDraft = null;" in CH3)
check('①-6 목(mock) 어댑터 — updateProfile 이 photoFileId / avatar{type:photo} · country 는 normCountryCode||KR',
      "if (patch.photoFileId) s.me.avatar = { type: 'photo', fileId: String(patch.photoFileId) };" in CH3
      and "s.me.country = normCountryCode(patch.country) || 'KR';" in CH3)
check('①-7 새 문구 7개 국어 · 비한국어 한글 0 (profilePhoto·choosePhoto·photoUploading·photoPicked·photoReadFail·defaultCountryNote)',
      all(seven_clean(row_of(CH3, k)) for k in ['profilePhoto', 'choosePhoto', 'photoUploading', 'photoPicked', 'photoReadFail', 'defaultCountryNote']))
check('①-8 v370-profile.js — 프로필 사진 어댑터 jb370Avatar(usePersistent/upload/srcOf/setAvatarPath) · 영구 아바타 경로 변수 AVATAR_PATH(스펙 오면 여기만 바꿈) · jb370Profile',
      'window.jb370Avatar = {' in PROF and 'function upload(dataUrl, meta)' in PROF and 'var AVATAR_PATH' in PROF
      and 'function usePersistent()' in PROF and 'window.jb370Profile = {' in PROF and 'setAvatarPath' in PROF)
check('①-9 워커 v371 영구 아바타 — POST /ch3/profile/avatar Bearer · body {data:"data:image/…"} · 응답 avatar{fileId:"av_…",permanent:true} · 조회주소 GET /ch3/avatars/<avId> 를 srcOf(av_…) · DELETE /ch3/avatars/<avId>',
      "var AVATAR_PATH = '/profile/avatar';" in PROF and "var AVATAR_FETCH_PATH = '/avatars/';" in PROF
      and "var body = { data: d, mime: (meta && meta.mime) || 'image/jpeg' };" in PROF
      and "apiFetch(AVATAR_PATH, { method: 'POST', body: body })" in PROF
      and "if (fid && /^av_/i.test(fid)) return ch3Base() + AVATAR_FETCH_PATH + encodeURIComponent(fid) + '?raw=1';" in PROF
      and "apiFetch(AVATAR_FETCH_PATH + encodeURIComponent(fid), { method: 'DELETE' })" in PROF
      and "if (auth) { var tk = session(); if (tk) h['Authorization'] = 'Bearer ' + tk; }" in PROF
      and "function usePersistent() { return !!session() && !!AVATAR_PATH; }" in PROF)
check('①-10 ch3-messenger — 영구 아바타(av_…)는 <img src> 에 바로 공개 주소 · 로그인 세션 있을 때만 어댑터 업로드(목 모드는 기존 목 업로드) · 401 이면 uploadFail',
      "prev = String(window.jb370Avatar.srcOf(av) || '');" in CH3 and "directAv = String(window.jb370Avatar.srcOf({ type: 'photo', fileId: fid }) || '');" in CH3
      and "if (!isMock() && window.jb370Avatar && typeof window.jb370Avatar.upload === 'function') up = await window.jb370Avatar.upload(dataUrl" in CH3
      and "if (up && up.ok === false && up.status === 401) { toast(t('uploadFail')); return; }" in CH3
      and "if (up && up.permanent) state.avatarDraft.permanent = true;" in CH3)

# ============================================================
print('\n[② B. 동행·번개 2섹션 · 36시간 제한 — 정적]')
# ============================================================
check('②-1 타일(#v276IcoMeet) → 선택 창 jb370Meet.openChooser — v310-polish 캡처(먼저 가로채는 곳) · v281-hub 폴백 둘 다 연결',
      "if(window.jb370Meet && typeof window.jb370Meet.openChooser === 'function'){ window.jb370Meet.openChooser(); return; }" in V310
      and "if(window.jb370Meet && window.jb370Meet.openChooser) window.jb370Meet.openChooser(); else v306MeetOpen();" in HUB
      and "(window.jb370Meet && window.jb370Meet.openChooser) ? (window.jb370Meet.openChooser(), true) : v306MeetOpen()" in HUB)
check('②-2 선택 창 — #v370MeetChooser · 🤝 동행(#v370McMeet) / ⚡ 번개(#v370McFlash) 2섹션 · 닫기(#v370McClose) · 번개는 BeeChat 단체방(동행·번개방) 탭으로(jb348Meet.openGroups · jb366_groups_tab_v1=meet)',
      "c.id = 'v370MeetChooser'" in MEET and 'id="v370McMeet" data-v370="meet"' in MEET and 'id="v370McFlash" data-v370="flash"' in MEET
      and "if (kind === 'meet') { openBoard(); return; }" in MEET and "if (kind === 'flash') { goFlash(); return; }" in MEET
      and "localStorage.setItem('jb366_groups_tab_v1', 'meet');" in MEET and 'window.jb348Meet.openGroups(' in MEET)
check('②-3 🤝 동행 게시글 보드 — #v370MeetBoard · 언제부터(#v370MbFrom date) · 며칠(#v370MbDays number) · 언제까지(#v370MbTo readonly 자동) · 어디(#v370MbWhere) · 한 줄 내용(#v370MbText maxlength 80) · 올리기(#v370MbPost) · 목록(#v370MbList)',
      "b.id = 'v370MeetBoard'" in MEET and 'id="v370MbFrom" type="date"' in MEET and 'id="v370MbDays" type="number"' in MEET
      and 'id="v370MbTo" type="text" readonly' in MEET and 'id="v370MbWhere"' in MEET and 'id="v370MbText" type="text" maxlength="80"' in MEET
      and 'id="v370MbPost"' in MEET and 'id="v370MbList"' in MEET and 'function updateTo()' in MEET and 'addDaysStr(from.value, n - 1)' in MEET)
check('②-4 동행 글 저장소 — /community/posts kind=\'meet\' 재사용 · 응답 필드 from/to/days/city/title(+room·city·title 폴백) · 워커가 kind 를 모르면(bad_kind) 이 기기(jb370_meet_posts_v1)에 저장 · 날짜·지역 표시',
      "var MEET_KIND = 'meet';" in MEET and "var url = COMM + '/posts?kind=' + encodeURIComponent(MEET_KIND)" in MEET
      and "fetch(url, { method: 'POST', headers: hdr, body: JSON.stringify(payload) })" in MEET
      and "var LS_POSTS = 'jb370_meet_posts_v1';" in MEET and 'function normPost(it)' in MEET
      and "'<span class=\"v370mbdate\">📅 ' + esc(dateTxt)" in MEET and "'<span class=\"v370mbcity\">📍 ' + esc(p.city)" in MEET)
check('②-5 [v379] ⚡ 번개 48시간 제한 — v370-meet.flashWindow(date,time,text) · v348 submitCreate 가 제목 확인 뒤에 검사 · 날짜(date)+시각(time) 고르면 지금부터 48시간 · 날짜만 고르면 그 날 0시가 48시간 안 · 글(모레/날짜)도 읽어 판단',
      'function flashWindow(dateStr, timeStr, text)' in MEET and 'var lim = now.getTime() + 48 * 3600 * 1000;' in MEET
      and "if (target > lim) return { ok: false, msg: t('limitMsg') };" in MEET and "if (day0 > lim) return { ok: false, msg: t('limitMsg') };" in MEET
      and 'isAfterTmrw' in MEET
      and "window.jb370Meet.flashWindow(d.date, d.time, d.meetAt)" in V348
      and "if (fw && fw.ok === false) { if (err) err.textContent = fw.msg; toast(fw.msg); return; }" in V348)
check('②-6 [v379] v348 만들기 시트 — 번개는 날짜(#v348Cdate date min 오늘) · 시각(#v348Ctime time) · 안내(#v348FlashHint 48시간) · 동행은 출발일~종료일(#v348Cfrom~#v348Cto) · #v348Cat 은 숨긴 칸(hidden) · 내부 [동행|번개] 토글 없음 · #v348CreateBtn 중복 없음',
      'id="v348Cdate" type="date"' in V348 and 'id="v348Ctime" type="time"' in V348 and 'id="v348FlashHint"' in V348
      and 'id="v348Cfrom" type="date"' in V348 and 'id="v348Cto" type="date"' in V348
      and '<input type="hidden" id="v348Cat"' in V348 and 'data-v348="cKind"' not in V348
      and "date: g('v348Cdate'), time: g('v348Ctime'), from: g('v348Cfrom'), to: g('v348Cto')" in V348
      and 'id="v348CreateBtn"' not in V348)
check('②-7 36시간 안내 문구 7개 국어 (v370-meet limitMsg/pastMsg · v348 flashLimit/flashHint) · v348 새 문구 7개 국어',
      all(seven_clean(row_of(MEET, k)) for k in ['limitMsg', 'pastMsg', 'chooserTitle', 'secMeetTtl', 'secFlashTtl', 'boardTitle', 'postBtn', 'posted', 'postedLocal', 'needText', 'needWhere', 'needFrom', 'badDays'])
      and all(seven_clean(row_of(V348, k)) for k in ['flashDateLbl', 'flashTimeLbl', 'flashHint', 'flashLimit', 'flashPast']))
check('②-8 친구 찾기 「주변 친구 찾기」 자리 유지(v363 #v363SecNear · nearSoon) · jb370Profile.nearby 자리(스펙 오면 채움)',
      'id="v363SecNear"' in ADD and 'id="v363NearNote"' in ADD and "secFindNear:{ko:'주변 친구 찾기'" in ADD
      and 'nearby: N' in PROF and 'window.jb370Profile = {' in PROF)
check('②-9 📍 주변 친구 찾기 — /ch3/nearby/checkin POST{lat,lng} · GET /ch3/nearby(400 checkin_required → 다시 체크인) · DELETE /ch3/nearby/checkin · #v363SecNear 에 버튼(#v370NearBtn)·목록(#v370NearList)·숨기기(#v370NearOff) 주입 · 같은 동네/가까운 동네 문구 · 7개 국어',
      "apiFetch('/nearby/checkin', { method: 'POST', body: { lat: pos.lat, lng: pos.lng } })" in PROF
      and "var q = '/nearby?limit=30'" in PROF and "res.status === 400 && err === 'checkin_required'" in PROF
      and "apiFetch('/nearby/checkin', { method: 'DELETE' })" in PROF
      and "if (sec.getAttribute('data-v370near') === '1') { return true; }" in PROF
      and 'id="v370NearBtn"' in PROF and 'id="v370NearList"' in PROF and 'id="v370NearOff"' in PROF
      and "var dist = (p.cellDistance === 'same') ? nt('nearSame') : nt('nearNear');" in PROF
      and "np.cellDistance" not in PROF
      and all(seven_clean(row_of(PROF, k)) for k in ['nearIntro', 'nearBtn', 'nearBusy', 'nearEmpty', 'nearSame', 'nearNear', 'nearOff', 'nearHidden', 'nearNeedLogin', 'nearNeedLoc', 'nearFail', 'nearLoginExpired']))

# ============================================================
print('\n[③ C. BeeChat 자동 번역 — 정적]')
# ============================================================
check('③-1 translate() 가 번역기 앱 API(window.jbTranslateQ = translateQ) 를 먼저 쓰고, 없으면 구글 번역 웹(gtx) 직접 호출',
      "if(typeof window.jbTranslateQ === 'function'){" in V347B
      and 'var P = window.jbTranslateQ(src, from, to, false);' in V347B
      and "https://translate.googleapis.com/translate_a/single?client=gtx&dt=t&sl=" in V347B
      and "window.jbTranslateQ = translateQ" in html)
check('③-2 원문은 서버에 그대로(전송 text 원문 유지 · 번역은 화면 표시만) · autoTr 토글 jb347_auto_tr 유지 · 큰 번역(.v347tr-main)+작은 원문(.v347tr-orig) · paintRoomTranslations 가 새 메시지에도 재실행(paintRoomMessages)',
      "var LS_AUTO = 'jb347_auto_tr';" in V347B and 'function setAutoTr(on)' in V347B
      and "v347tr-main" in V347B and "v347tr-orig" in V347B
      and "if (window.jb347Ch3 && typeof window.jb347Ch3.paintRoomTranslations === 'function') window.jb347Ch3.paintRoomTranslations();" in CH3
      and 'jb347Ch3.paintRoomTranslations === \'function\'' in CH3)

# ============================================================
print('\n[④ D. BeeChat 음성 타이핑 — 정적]')
# ============================================================
check('④-1 입력줄(.ch3-composer)에 🎤 토글(#v370MicBtn · .ch3-mic) — .ch3-send 앞에 붙임 · 누르면 toggle() · aria-pressed/aria-label 7개 국어',
      "b.id = 'v370MicBtn'" in VOICE and 'ch3-mic' in VOICE and "var send = comp.querySelector('.ch3-send');" in VOICE
      and "comp.insertBefore(b, send)" in VOICE and 'function toggle()' in VOICE
      and 'aria-pressed' in VOICE)
check('④-2 앱 STT 재사용 — window.SpeechRecognition||webkitSpeechRecognition (앱은 AndroidBridge.startListening → Deepgram/기기 인식기) · interimResults=true · continuous=false · 7개 국어 langTag(ko-KR…es-ES)',
      'window.SpeechRecognition || window.webkitSpeechRecognition' in VOICE
      and 'r.interimResults = true' in VOICE and 'r.continuous = false' in VOICE
      and "var LANG_TAG = { ko: 'ko-KR', en: 'en-US', ja: 'ja-JP', zh: 'zh-CN', th: 'th-TH', vi: 'vi-VN', es: 'es-ES' };" in VOICE)
check('④-3 받아쓴 글 → 입력창(#ch3Input) value + input 이벤트 · onerror not-allowed → 마이크 권한 안내 · onend 리셋 · 다시 누르면 stop · 7개 국어 문구',
      "function setInput(txt)" in VOICE and "inp.dispatchEvent(new Event('input', { bubbles: true }));" in VOICE
      and "code === 'not-allowed'" in VOICE and 'r.onend = function ()' in VOICE
      and all(seven_clean(row_of(VOICE, k)) for k in ['mic', 'micOn', 'micStop', 'denied', 'unsupported', 'fail']))
check('④-4 afterRender 훅(hookAfterRender) + tick(450ms) 로 대화방 입력줄마다 보장 · v347-gems v370Loader 가 v370-profile·v370-meet·v370-beechat 순서로 로드',
      'function hookAfterRender()' in VOICE and 'function tick()' in VOICE and 'setInterval(tick, 450)' in VOICE
      and "var files = ['v370-profile.js', 'v370-meet.js', 'v370-beechat.js'];" in GEMS)

# ============================================================
print('\n[⑤ E. 커뮤니티 선택 로그인 — 정적]')
# ============================================================
check('⑤-1 jb283WorkerHeaders 래핑 — /community 이고 june-bee-ai 워커일 때만 Authorization: Bearer <BeeChat 세션> · 이미 있으면 덮어쓰지 않음 · 다른 경로엔 안 붙임',
      'function wrapWorkerHeaders()' in MEET and "u.indexOf('/community') >= 0 && u.indexOf('june-bee-ai.') >= 0" in MEET
      and "h['Authorization'] = 'Bearer ' + tok;" in MEET and 'function ch3Session()' in MEET
      and 'w.__v370wrap = true' in MEET and 'setTimeout(wrapWorkerHeaders, 900)' in MEET)
check('⑤-2 비로그인 하위 호환 — 세션 없으면 헤더 그대로(기기 uid·ah 로 작성) · 동행 글에 acctId 필드 보존(정규화)',
      'if (tok && !h[\'Authorization\']) h[\'Authorization\'] = \'Bearer \' + tok;' in MEET
      and 'acctId: String(it.acctId || \'\')' in MEET and "var uid = uid16(), nick = nickNow();" in MEET)

# ============================================================
print('\n[⑥ F. v369 경미 2건 — 정적]')
# ============================================================
check('⑥-1 ?check=1 reason reserved_prev → 예약 문구(tr(\'reservedPrev\')) · 일반 taken 은 stTaken 유지 · reason 전달(done(v, src, String(j.reason || \'\')))',
      "var failTxt = (reason === 'reserved_prev') ? tr('reservedPrev') : tr('stTaken');" in IDJS
      and "done(j.available !== false, 'server', String(j.reason || ''));" in IDJS
      and "function done(avail, src, reason){" in IDJS)
check('⑥-2 v361 주석 7일 → 30일 (30일 쿨다운) · 상수 30일 유지',
      "변경 후 30일 뒤 다시 가능" in IDJS and "변경 후 7일 뒤" not in IDJS
      and 'var CHANGE_COOLDOWN_MS = 30 * 24 * 3600 * 1000;' in IDJS)

# ============================================================
try:
    from playwright.sync_api import sync_playwright  # noqa: E402
    BRIDGE = r"""
(() => {
  window.__notifyCalls = []; window.__shareCalls = []; window.__nativeCalls = [];
  const base = {
    ping: () => 'ok', ttsAvailable: () => false, speechAvailable: () => true, hasDeepgramKey: () => false,
    translateAvailable: () => false, isOnline: () => true, hasMicPermission: () => true,
    getAudioRoute: () => JSON.stringify({route:'SPEAKER',a2dp:false,wired:false,ble:false,sco:false,bt:false}),
    isDebugBuild: () => true, isDeepgramFirst: () => false, isIgnoringBatteryOptimizations: () => true,
    getAudioDiag: () => '{}', setSilenceMs: () => true, setKeepSilenceMs: () => true,
    setDeepgramKeepAlive: () => true, setAutoStereoMode: () => true, setBluetoothKeep: () => true, setAutoQuiet: () => true,
    setAutoMediaSession: () => true, setKeepListen: () => true, pauseBegin: () => true, pauseEnd: () => true,
    playSpeakCue: () => 0, stopVoiceClip: () => true, preloadVoiceClips: () => true,
    startListening: (lang, cont, interim) => { window.__nativeCalls.push(['startListening', String(lang), !!cont, !!interim]); return true; },
    stopListening: () => { window.__nativeCalls.push(['stopListening']); return true; },
    cancelListening: () => { window.__nativeCalls.push(['cancelListening']); return true; }, finishPartialNow: () => true,
    setEarphoneMode: () => true, setEarphoneLangs: () => true, setEarphoneBtMic: () => true, setEarphoneBtOnly: () => true,
    hasBtPermission: () => true, requestBtPermission: () => true, requestMicPermission: () => true, requestBatteryExemption: () => true,
    setKeepScreenOn: () => true, speak: () => 'x', stopSpeak: () => true, isSpeaking: () => false,
    savePref: () => true, loadAllPrefs: () => '{}', removePref: () => true, pinMessengerShortcut: () => 'ok',
    savePngToGallery: () => 'ok', setFloatingBubbleEnabled: () => true,
    hasNotificationPermission: () => false, requestNotificationPermission: () => false,
    beechatNotifMode: () => (window.__notifMode || 'sound'),
    beechatSetNotifMode: (m) => String(m || 'sound'),
    beechatAllNotify: () => (window.__allNotify !== false),
    beechatSetAllNotify: (on) => !!on,
    beechatFcmToken: () => (window.__fcmTok || ''),
    beechatNotifyInApp: (mode, title, body, msgId) => { window.__notifyCalls.push({ mode:String(mode||''), title:String(title||''), body:String(body||''), msgId:String(msgId||'') }); return true; },
    shareImage: (dataUrl, text) => { return 'ok'; },
    appToken: () => 'apptok_v370'
  };
  window.AndroidBridge = new Proxy(base, { get(t, p){ if(p in t) return t[p]; if(typeof p === 'string' && p.startsWith('__')) return undefined; return function(){ return ''; }; } });
})();
"""
    API = 'https://june-bee-ai.junseongwon544.workers.dev/ch3'
    NOW = int(time.time() * 1000)
    PNG1 = 'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=='

    def msg(mid, rid, frm, text, seq, at, frm_name='유키', mtype='text', **kw):
        d = {'id': mid, 'roomId': rid, 'from': frm, 'type': mtype, 'text': text, 'seq': seq, 'at': at, 'fromName': frm_name}
        d.update(kw); return d

    def room_sum(rid, name='유키', unread=0, last=None, muted=False, notify=True, state='accepted', seq=0):
        return {'roomId': rid, 'type': 'dm', 'name': name, 'state': state, 'requestFor': None, 'outgoingRequest': False,
                'peer': {'userId': 'ac_yuki0001', 'nickname': name, 'country': 'JP', 'avatar': None}, 'avatar': None,
                'memberCount': 2, 'left': False, 'muted': muted, 'notify': notify, 'unread': unread, 'newCount': 0,
                'lastMessage': last, 'lastAt': (last or {}).get('at', NOW), 'seq': seq, 'createdAt': NOW - 100000}

    with sync_playwright() as p:
        env = dict(os.environ)
        env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
        browser = p.chromium.launch(headless=True, env=env, executable_path=EXE if os.path.exists(EXE) else None)

        def fresh(w=390, lang='ko', theme='dark', session=True, wait=2500, pre_extra='', mock=False):
            cfg = {
                'calls': [], 'profile_posts': [], 'file_posts': [], 'comm_posts': [], 'comm_gets': [],
                'meet_room_posts': [], 'send_calls': [], 'get_calls': [], 'read_calls': [], 'auth_headers': [],
                'profile_country': '', 'profile_extra': {}, 'handle_check': {'handle': 'jun_kr', 'available': True},
                'comm_kind_ok': True, 'comm_items': [], 'rooms': [], 'messages': {}, 'seq': {},
                'gtx_calls': [], 'gtx_reply': {'Where is the station?': '역이 어디예요?'},
                'send_delay': 0.05, 'send_fail': False,
                'avatar_posts': [], 'nearby_checkins': [], 'nearby_gets': [], 'nearby_deletes': [], 'nearby_items': [], 'nearby_first_required': False, 'nearby_unauthorized': False,
            }
            ctx = browser.new_context(viewport={'width': w, 'height': 800}, timezone_id='Asia/Seoul')

            def handler(route):
                u = route.request.url
                method = route.request.method
                try: post = route.request.post_data or ''
                except Exception: post = ''
                if u.startswith('file://'):
                    route.continue_(); return
                if 'translate.googleapis.com' in u:
                    import urllib.parse as _up
                    qs = _up.parse_qs(_up.urlparse(u).query)
                    q = (qs.get('q') or [''])[0]
                    cfg['gtx_calls'].append(q)
                    tr = cfg['gtx_reply'].get(q, '번역:' + q)
                    route.fulfill(status=200, content_type='application/json', body=json.dumps([[[tr, q, None, None, None]], None, 'en'])); return
                if 'june-bee-ai.junseongwon544.workers.dev' not in u:
                    route.fulfill(status=404, content_type='text/plain', body='blocked'); return
                auth = route.request.headers.get('authorization') or ''
                cfg['auth_headers'].append({'method': method, 'url': u, 'auth': auth})
                cfg['calls'].append(method + ' ' + u.replace('https://june-bee-ai.junseongwon544.workers.dev', '') + ' | ' + auth)
                def J(o, st=200): route.fulfill(status=st, content_type='application/json', body=json.dumps(o))
                if '/meet/rooms' in u:
                    if 'POST' == method:
                        try: bd = json.loads(post or '{}')
                        except Exception: bd = {}
                        cfg['meet_room_posts'].append(bd)
                        J({'ok': True, 'room': {'id': 'rm_meet1', 'title': bd.get('title', ''), 'city': bd.get('city', ''), 'kind': bd.get('kind', 'meet'), 'ah': 'aaaa1111', 'expiresAt': int(time.time() * 1000) + 86400000}}); return
                    J({'ok': True, 'items': []}); return
                if '/meet/status' in u:
                    J({'ok': True}); return
                pth = u.split('/ch3', 1)[1] if '/ch3' in u else u
                if '/push/register' in pth:
                    J({'ok': True}); return
                m = re.search(r'/rooms/([^/]+)/messages', pth)
                if m:
                    rid = m.group(1)
                    if method == 'POST':
                        try: bd = json.loads(post or '{}')
                        except Exception: bd = {}
                        cfg['send_calls'].append({'rid': rid, 'body': bd, 'auth': auth})
                        sq = (cfg['seq'].get(rid) or 0) + 1
                        cfg['seq'][rid] = sq
                        mm = {'id': 'm_me_' + str(sq), 'roomId': rid, 'from': 'ac_me', 'type': 'text', 'text': bd.get('text', ''), 'seq': sq, 'at': int(time.time() * 1000), 'fromName': '준'}
                        cfg['messages'].setdefault(rid, []).append(mm)
                        J({'ok': True, 'message': mm, 'notify': False, 'promoted': False, 'seq': sq}); return
                    import urllib.parse as _up
                    since = _up.parse_qs(_up.urlparse(u).query).get('since')
                    since_n = int(since[0]) if since is not None else None
                    cfg['get_calls'].append({'rid': rid, 'since': since_n, 'url': u})
                    arr = sorted(cfg['messages'].get(rid, []), key=lambda x: x.get('seq', 0))
                    if since_n is not None: arr = [x for x in arr if x.get('seq', 0) > since_n]
                    rr = None
                    for r in cfg['rooms']:
                        if r['roomId'] == rid: rr = r
                    if rr is None: rr = room_sum(rid, seq=cfg['seq'].get(rid, 0))
                    J({'ok': True, 'room': rr, 'items': arr, 'seq': cfg['seq'].get(rid, 0)}); return
                m = re.search(r'/rooms/([^/]+)/read', pth)
                if m:
                    cfg['read_calls'].append(m.group(1)); J({'ok': True, 'unread': 0}); return
                if '/friends/requests' in pth: J({'ok': True, 'items': []}); return
                if '/friends/recommended' in pth: J({'ok': True, 'items': []}); return
                if '/friends' in pth: J({'ok': True, 'items': []}); return
                if '/profile/handle' in pth:
                    if 'check=1' in u:
                        hc = cfg['handle_check']
                        J({'ok': True, 'handle': hc.get('handle', ''), 'valid': True, 'available': hc.get('available', True), 'mine': False,
                           'reason': hc.get('reason', ''), 'reserved': hc.get('reason', '') in ('reserved', 'reserved_prev'), 'reservedUntil': None,
                           'idChangeCount': 1, 'canChange': True, 'nextChangeAt': None, 'cooldownDays': 30}); return
                    J({'ok': True, 'handle': 'jun_kr', 'canChange': True, 'nextChangeAt': None, 'cooldownDays': 30, 'idChangeCount': 1}); return
                if '/profile/avatar' in pth:
                    try: bd = json.loads(post or '{}')
                    except Exception: bd = {}
                    cfg['avatar_posts'].append({'dataHead': str(bd.get('data', ''))[:22], 'len': len(post or ''), 'auth': auth, 'mime': bd.get('mime', '')})
                    av = {'type': 'photo', 'fileId': 'av_123', 'permanent': True}
                    J({'ok': True, 'avatar': av, 'profile': {'userId': 'ac_me', 'nickname': '준', 'country': 'KR', 'avatar': av}}); return
                if '/nearby' in pth:
                    if '/nearby/checkin' in pth and method == 'POST':
                        try: bd = json.loads(post or '{}')
                        except Exception: bd = {}
                        cfg['nearby_checkins'].append({'body': bd, 'auth': auth})
                        if cfg.get('nearby_unauthorized'):
                            J({'ok': False, 'error': 'unauthorized'}, 401); return
                        J({'ok': True, 'cell': 'x1y2', 'ttlSec': 600}); return
                    if '/nearby/checkin' in pth and method == 'DELETE':
                        cfg['nearby_deletes'].append(auth); J({'ok': True}); return
                    if method == 'GET':
                        cfg['nearby_gets'].append({'url': u, 'auth': auth})
                        if cfg['nearby_first_required'] and len(cfg['nearby_gets']) == 1:
                            J({'ok': False, 'error': 'checkin_required'}, 400); return
                        J({'ok': True, 'items': cfg['nearby_items']}); return
                if pth.rstrip('/').split('?')[0] == '/profile' or pth.startswith('/profile?'):
                    prof = {'userId': 'ac_me', 'nickname': '준', 'country': cfg['profile_country'], 'city': 'Daegu', 'lang': 'ko', 'discoverable': True,
                            'handle': 'jun_kr', 'avatar': {'type': 'character', 'character': 'coffee'}}
                    prof.update(cfg['profile_extra'])
                    if method == 'POST':
                        try: bd = json.loads(post or '{}')
                        except Exception: bd = {}
                        cfg['profile_posts'].append(bd)
                        for k in ('nickname', 'country', 'city'):
                            if k in bd:
                                prof[k] = bd[k]
                                if k == 'country': cfg['profile_country'] = bd[k]
                                else: cfg['profile_extra'][k] = bd[k]
                        if bd.get('photoFileId'):
                            prof['avatar'] = {'type': 'photo', 'fileId': bd['photoFileId'], 'permanent': True}
                            cfg['profile_extra']['avatar'] = prof['avatar']
                        elif bd.get('avatar'):
                            prof['avatar'] = bd.get('avatar'); cfg['profile_extra']['avatar'] = prof['avatar']
                    J({'ok': True, 'profile': prof, 'card': {'userId': 'ac_me', 'nickname': prof['nickname'], 'country': prof['country']}}); return
                if pth.rstrip('/').split('?')[0] == '/files' or pth.startswith('/files/'):
                    if method == 'POST':
                        try: bd = json.loads(post or '{}')
                        except Exception: bd = {}
                        cfg['file_posts'].append({'len': len(post), 'mime': bd.get('mime'), 'name': bd.get('name'), 'hasData': bool(bd.get('data')), 'kind': bd.get('kind')})
                        J({'ok': True, 'file': {'id': 'fl_new1', 'kind': 'image', 'mime': 'image/jpeg'}, 'photoFileId': 'fl_new1', 'fileId': 'fl_new1'}); return
                    J({'ok': True, 'file': {'mime': 'image/jpeg'}, 'data': PNG1}); return
                if '/rooms' in pth:
                    J({'ok': True, 'items': cfg['rooms'], 'counts': {'requests': 0, 'unread': 0}}); return
                if '/community' in u:
                    if '/posts' in u and method == 'GET':
                        cfg['comm_gets'].append({'url': u, 'auth': auth})
                        if not cfg['comm_kind_ok']:
                            J({'ok': False, 'error': 'bad_kind'}, 400); return
                        J({'ok': True, 'items': cfg['comm_items']}); return
                    if '/posts' in u and method == 'POST':
                        try: bd = json.loads(post or '{}')
                        except Exception: bd = {}
                        cfg['comm_posts'].append({'body': bd, 'auth': auth})
                        if not cfg['comm_kind_ok']:
                            J({'ok': False, 'error': 'bad_kind'}, 400); return
                        it = dict(bd); it['id'] = 'p_srv_370'; it['at'] = int(time.time() * 1000); it['ah'] = 'abab1212'
                        J({'ok': True, 'item': it}); return
                    J({'ok': True}); return
                J({'ok': True, 'items': []})

            ctx.route(re.compile(r'^https?://'), handler)
            pg = ctx.new_page()
            errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
            pg.add_init_script(BRIDGE + ";window.__jb375GateBypass=1;")
            pre = "localStorage.setItem('ui_lang_v1','%s');localStorage.setItem('theme_v1','%s');" % (lang, theme)
            pre += ("localStorage.setItem('jb318_tier','pro'); localStorage.setItem('jb318_pro_until', String(Date.now()+86400000*30));"
                    "localStorage.setItem('jb271_tr_manual_done','1'); localStorage.setItem('jb271_asst_manual_done','1');"
                    "localStorage.setItem('jb310_coach_done_v1','1'); localStorage.setItem('jb310_coach_n_v1','3');"
                    "localStorage.setItem('ai_onboard_done_v1','1');localStorage.setItem('jb382_nudge_done','1'); localStorage.setItem('ai_onboard_shown_at', String(Date.now()));"
                    "var __d=new Date(); var __t=__d.getFullYear()+'-'+('0'+(__d.getMonth()+1)).slice(-2)+'-'+('0'+__d.getDate()).slice(-2);"
                    "localStorage.setItem('jb268_notice_sched_v1', JSON.stringify({first:__t, day:__t, n:1, last:Date.now()}));"
                    "localStorage.setItem('jb355_deals_pop_v1',__t); localStorage.setItem('jb355_deals_bar_v1',__t);")
            if mock:
                pre += "localStorage.setItem('jb_ch3_mock_v1','1');"
            elif session:
                pre += "window.JB_CH3_API_BASE='%s'; window.JB_CH3_SESSION='sess_%s'; localStorage.setItem('jb_ch3_session','sess_%s'); localStorage.setItem('jb_ch3_session_at', String(Date.now()));" % (API, 'a' * 64, 'a' * 64)
            pre += pre_extra
            pg.add_init_script("try{ %s }catch(e){}" % pre)
            pg.goto(URL, wait_until='load')
            pg.wait_for_timeout(wait)
            try:
                pg.wait_for_function("() => { var s = document.getElementById('jbSplash'); if(!s) return true; var c = getComputedStyle(s); return s.hidden || c.display === 'none' || Number(c.opacity) < 0.05 || s.hasAttribute('data-gone'); }", timeout=6000)
                pg.wait_for_timeout(250)
            except Exception:  # noqa: BLE001
                pass
            pg.evaluate("() => { ['v265First','aiConnectModal'].forEach(function(id){ var e=document.getElementById(id); if(e) e.hidden=true; }); document.querySelectorAll('.promodal').forEach(function(m){ m.hidden=true; }); }")
            return ctx, pg, errs, cfg

        def toast_text(pg):
            return pg.evaluate("() => { var t=document.getElementById('ch3Toast'); return (t && t.classList.contains('show')) ? t.textContent : ''; }")

        # ------------------------------------------------------------
        # S1 — A. 프로필 편집 (국가 빈값 → KR · 사진 고르기 → 저장 · 예약 @ID 문구)
        # ------------------------------------------------------------
        print('\n[①-A 실행 — 프로필 편집 · 국가 KR 기본 · 사진 업로드]')
        ctx, pg, errs, cfg = fresh()
        pg.evaluate("() => { try{ window.jbOpenMessenger({tab:'friends'}); }catch(e){} }")
        pg.wait_for_timeout(1300)
        P0 = json.loads(pg.evaluate("() => JSON.stringify({ line: (document.getElementById('v366ProfileLine')||{}).textContent || '', card: (document.querySelector('.ch3-mycard')||{}).textContent || '', country: JB_CH3_MESSENGER.getState().profile.country })"))
        check('A-R1 서버 프로필 country 빈값 → KR 기본값으로 표시(내 줄 🇰🇷 KR · 내 카드) 하고 POST /ch3/profile {country:"KR"} 로 채워 저장',
              P0['country'] == 'KR' and '🇰🇷 KR' in P0['line'] and '🇰🇷 KR' in P0['card'] and '🌏' not in P0['line']
              and any(b.get('country') == 'KR' for b in cfg['profile_posts']), (P0, cfg['profile_posts'][:2]))
        pg.evaluate("() => { document.querySelector('.ch3-mycard').click(); }")
        pg.wait_for_timeout(500)
        S0 = json.loads(pg.evaluate("""() => JSON.stringify({
          sheet: !!document.querySelector('.ch3-sheet'), avPick: !!document.getElementById('v370AvPick'), avFile: !!document.getElementById('v370AvFile'),
          cty: (document.getElementById('ch3CountryInput')||{}).value, flag: (document.getElementById('v370CtyFlag')||{}).textContent,
          nick: (document.getElementById('ch3NickInput')||{}).value, status: !!document.getElementById('ch3StatusInput'), handle: !!document.getElementById('v361HandleInput'),
          note: (document.querySelector('.v370ctynote')||{}).textContent || ''
        })"""))
        check('A-R2 「내 프로필」 줄·카드를 누르면 편집 창 — 사진 고르기(#v370AvPick) · 국가 KR/🇰🇷 · 이름 · 한 줄 상태 · @ID 칸 유지',
              S0['sheet'] and S0['avPick'] and S0['avFile'] and S0['cty'] == 'KR' and S0['flag'] == '🇰🇷'
              and S0['nick'] == '준' and S0['status'] and S0['handle'] and 'KR' in S0['note'], S0)
        pg.screenshot(path=os.path.join(SHOTS, 'v370_390_dark_profile_edit.png'))
        # ?check=1 reserved_prev — 예약된 이전 @ID 문구 (F1)
        cfg['handle_check'] = {'handle': 'old_id', 'available': False, 'reason': 'reserved_prev'}
        pg.evaluate("() => { var i=document.getElementById('v361HandleInput'); i.value='old_id'; i.dispatchEvent(new Event('input',{bubbles:true})); document.getElementById('v361HandleCheck').click(); }")
        pg.wait_for_timeout(600)
        C0 = json.loads(pg.evaluate("() => JSON.stringify({ st: (document.getElementById('v361HandleStatus')||{}).textContent || '', cls: (document.getElementById('v361HandleStatus')||{}).className || '' })"))
        check('F-R1 ?check=1 reason reserved_prev → 「최근에 바꾼 ID라 예약 기간 중이에요」 (일반 「이미 사용 중인 ID예요」 아님)',
              C0['st'] == '최근에 바꾼 ID라 예약 기간 중이에요' and '이미 사용 중' not in C0['st'], C0)
        # 사진 고르기 — 1x1 PNG 파일을 넣으면 256px JPEG 로 줄여 POST /ch3/profile/avatar → avatar{fileId:'av_123',permanent:true} → 미리보기
        pg.evaluate("(b64) => { var bin=atob(b64); var arr=new Uint8Array(bin.length); for(var i=0;i<bin.length;i++) arr[i]=bin.charCodeAt(i); var f=new File([arr], 'avatar.png', {type:'image/png'}); var dt=new DataTransfer(); dt.items.add(f); var inp=document.getElementById('v370AvFile'); inp.files = dt.files; inp.dispatchEvent(new Event('change', {bubbles:true})); }", PNG1)
        pg.wait_for_timeout(1300)
        A1 = json.loads(pg.evaluate("""() => JSON.stringify({
          note: (document.getElementById('v370AvNote')||{}).textContent || '', clear: !!document.getElementById('v370AvClear'),
          prev: (document.getElementById('v370AvPrev')||{}).innerHTML || '', draft: JB_CH3_MESSENGER.getState().avatarDraft
        })"""))
        check('A-R3 사진 고르기 → 256px JPEG 로 줄여 POST /ch3/profile/avatar → avatar{fileId:"av_123",permanent:true} → avatarDraft{type:photo} · 미리보기 · 「저장을 눌러 주세요」 안내 · ✕ 빼기 버튼',
              A1['draft'] == {'type': 'photo', 'fileId': 'av_123', 'permanent': True} and '사진을 골랐어요' in A1['note'] and A1['clear']
              and ('data:image' in A1['prev'] or '<img' in A1['prev']) and len(cfg['avatar_posts']) >= 1 and len(cfg['file_posts']) == 0,
              (A1, cfg['avatar_posts'][:1], len(cfg['file_posts'])))
        check('A-R3b 영구 아바타 업로드 = POST /ch3/profile/avatar · Authorization: Bearer sess_… · body {data:"data:image/jpeg;base64,…"} · (14일 삭제 /ch3/files 는 호출 안 함)',
              len(cfg['avatar_posts']) >= 1 and cfg['avatar_posts'][-1]['dataHead'].startswith('data:image/jpeg;base64') and cfg['avatar_posts'][-1]['len'] > 100
              and cfg['avatar_posts'][-1]['auth'] == 'Bearer sess_' + 'a' * 64 and len(cfg['file_posts']) == 0, cfg['avatar_posts'][:1])
        # 국가를 지우고 이름도 바꿔 저장 → country KR · photoFileId · avatar{type:photo}
        pg.evaluate("() => { var hi=document.getElementById('v361HandleInput'); if(hi){ hi.value='jun_kr'; hi.dispatchEvent(new Event('input',{bubbles:true})); } document.getElementById('ch3CountryInput').value=''; document.getElementById('ch3NickInput').value='준b'; document.getElementById('ch3StatusInput').value='태국 여행 중'; document.querySelector('[data-act=\"profileSave\"]').click(); }")
        pg.wait_for_timeout(1400)
        last_pp = cfg['profile_posts'][-1] if cfg['profile_posts'] else {}
        A2 = json.loads(pg.evaluate("() => JSON.stringify({ sheet: !!document.querySelector('.ch3-sheet'), toast: (document.getElementById('ch3Toast')||{}).textContent || '', status: localStorage.getItem('jb366_status_v1'), prof: JB_CH3_MESSENGER.getState().profile, line: (document.getElementById('v366ProfileLine')||{}).textContent || '' })"))
        check('A-R4 저장 → POST /ch3/profile {nickname:"준b" · country:"KR"(빈칸이면 KR) · photoFileId:"av_123" · avatar:{type:"photo",fileId:"av_123"}} · 한 줄 상태 저장 · 「프로필을 저장했어요」',
              last_pp.get('nickname') == '준b' and last_pp.get('country') == 'KR' and last_pp.get('photoFileId') == 'av_123'
              and last_pp.get('avatar') == {'type': 'photo', 'fileId': 'av_123'}
              and A2['status'] == '태국 여행 중' and A2['sheet'] is False and '프로필을 저장했어요' in A2['toast'], (last_pp, A2))
        A2b = json.loads(pg.evaluate("() => JSON.stringify({ img: (document.querySelector('#v366ProfileLine .ch3-av img')||{}).src || '', myimg: (document.querySelector('.ch3-mycard .ch3-av img')||{}).src || '' })"))
        check('A-R5 저장 뒤 내 줄 — 🇰🇷 KR · 사진(photo av_123) 아바타 · 이름 준b · 공개 아바타 주소 GET /ch3/avatars/av_123?vraw=1(캐시 버스트) 를 <img src> 에 바로',
              '🇰🇷 KR' in A2['line'] and '준b' in A2['line'] and (A2['prof'].get('avatar') or {}).get('type') == 'photo'
              and A2b['img'].endswith('/ch3/avatars/av_123?raw=1') and A2b['myimg'].endswith('/ch3/avatars/av_123?raw=1'), (A2['line'], A2['prof'].get('avatar'), A2b))
        # 다시 열어 사진 빼기 → 저장 시 photoFileId 없음
        pg.evaluate("() => { document.querySelector('.ch3-mycard').click(); }")
        pg.wait_for_timeout(400)
        pg.evaluate("() => { var c=document.getElementById('v370AvClear'); return !!c; }")
        # avatarDraft 는 새로 열 때 초기화 → ✕ 버튼 없음, 기존 저장된 사진이 미리보기
        A3 = json.loads(pg.evaluate("() => JSON.stringify({ draft: JB_CH3_MESSENGER.getState().avatarDraft, clear: !!document.getElementById('v370AvClear'), prevImg: !!document.querySelector('#v370AvPrev img'), prevFile: (document.querySelector('#v370AvPrev [data-avfile]')||{}).getAttribute ? (document.querySelector('#v370AvPrev [data-avfile]')||{}).getAttribute('data-avfile') : '' })"))
        check('A-R6 편집 창을 다시 열면 새 드래프트 초기화 · 저장된 사진(photo av_123)을 그대로 미리보기',
              A3['draft'] is None and A3['clear'] is False and (A3['prevImg'] is True or A3['prevFile'] == 'av_123'), A3)
        check('A-R7 프로필 편집 흐름 pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        # ------------------------------------------------------------
        # S2 — B. 동행·번개 2섹션 + 36시간 제한 + E. 커뮤니티 Bearer
        # ------------------------------------------------------------
        print('\n[②-B · ⑤-E 실행 — 동행·번개 선택 창 · 동행 게시판 · 번개 36시간 · Bearer]')
        ctx, pg, errs, cfg = fresh()
        cfg['comm_items'] = [{'id': 'p_srv_old', 'kind': 'meet', 'city': '치앙마이', 'room': '2027-03-05~2027-03-07', 'title': '치앙마이 같이 가요', 'nick': '꽃길', 'at': NOW - 3600000, 'ah': 'aaaa1111'}]
        pg.evaluate("() => { var m=document.getElementById('v276CommModal'); if(m) m.hidden=false; try{ window.jb276.openCommunity(); }catch(e){} if(m) m.hidden=false; }")
        pg.wait_for_timeout(900)
        pg.evaluate("() => { var b=document.getElementById('v276IcoMeet'); if(b) b.click(); }")
        pg.wait_for_timeout(500)
        B0 = json.loads(pg.evaluate("() => JSON.stringify({ open: !!(document.getElementById('v370MeetChooser') && !document.getElementById('v370MeetChooser').hidden), meet: (document.getElementById('v370McMeet')||{}).textContent || '', flash: (document.getElementById('v370McFlash')||{}).textContent || '', title: (document.querySelector('#v370MeetChooser .v370mhead b')||{}).textContent || '' })"))
        check('B-R1 커뮤니티 🤝 「동행·번개」 타일 → 선택 창(동행 · 번개) — ① 🤝 동행(게시글 보드) ② ⚡ 번개(36시간 안에 만나는 BeeChat 번개방)',
              B0['open'] and B0['title'] == '동행 · 번개' and '🤝 동행' in B0['meet'] and '날짜·지역·한 줄 내용' in B0['meet'] and '⚡ 번개' in B0['flash'] and '48시간' in B0['flash'], B0)
        pg.screenshot(path=os.path.join(SHOTS, 'v370_390_dark_meet_chooser.png'))
        pg.evaluate("() => { document.getElementById('v370McMeet').click(); }")
        pg.wait_for_timeout(700)
        B1 = json.loads(pg.evaluate("""() => JSON.stringify({
          open: !!(document.getElementById('v370MeetBoard') && !document.getElementById('v370MeetBoard').hidden),
          from: (document.getElementById('v370MbFrom')||{}).value, to: (document.getElementById('v370MbTo')||{}).value,
          fields: ['v370MbDays','v370MbWhere','v370MbText','v370MbPost'].map(function(id){ return !!document.getElementById(id); }),
          list: (document.getElementById('v370MbList')||{}).textContent || ''
        })"""))
        today_s = pg.evaluate("() => window.jb370Meet.todayStr()")
        check('B-R2 🤝 동행 → 게시글 보드 — 언제부터(오늘 기본) · 며칠 · 언제까지(자동) · 어디 · 한 줄 내용 · 올리기 · 서버 글(kind meet)이 날짜·지역과 함께 보임',
              B1['open'] and B1['from'] == today_s and B1['to'] == today_s and all(B1['fields'])
              and '2027-03-05 ~ 03-07' in B1['list'] and '치앙마이' in B1['list'] and '치앙마이 같이 가요' in B1['list'], (B1, today_s))
        pg.fill('#v370MbWhere', '파타야')
        pg.fill('#v370MbDays', '3')
        pg.fill('#v370MbText', '같이 여행 가실 분 구해요')
        pg.wait_for_timeout(200)
        to_v = pg.evaluate("() => document.getElementById('v370MbTo').value")
        to_exp = pg.evaluate("() => window.jb370Meet.addDaysStr(window.jb370Meet.todayStr(), 2)")
        check('B-R3 며칠을 바꾸면 언제까지가 자동 계산 (오늘 + (3-1)일)', to_v == to_exp, (to_v, to_exp))
        pg.evaluate("() => document.getElementById('v370MbPost').click()")
        pg.wait_for_timeout(900)
        cp = cfg['comm_posts'][-1] if cfg['comm_posts'] else {}
        B2 = json.loads(pg.evaluate("() => JSON.stringify({ list: (document.getElementById('v370MbList')||{}).textContent || '', toast: (document.getElementById('ch3Toast')||{}).textContent || '', text: (document.getElementById('v370MbText')||{}).value })"))
        check('B-R4 올리기 → POST /community/posts {kind:"meet" · city:"파타야" · room:"<from>~<to>" · title:"같이 여행 가실 분 구해요" · uid·nick} · 목록에 바로 📅 날짜 · 📍 파타야 · 한 줄 내용 · 「동행 글을 올렸어요」',
              cp.get('body', {}).get('kind') == 'meet' and cp.get('body', {}).get('city') == '파타야' and cp.get('body', {}).get('title') == '같이 여행 가실 분 구해요'
              and cp.get('body', {}).get('room') == (today_s + '~' + to_exp) and cp.get('body', {}).get('nick') and ('uid' not in cp.get('body', {}))   # v374: 로그인(Bearer) 글은 워커가 계정에 연결하므로 uid 를 보내지 않는다
              and '같이 여행 가실 분 구해요' in B2['list'] and '파타야' in B2['list'] and '📅' in B2['list'] and '동행 글을 올렸어요' in B2['toast'] and B2['text'] == '',
              (cp, B2))
        pg.screenshot(path=os.path.join(SHOTS, 'v370_390_dark_meet_board.png'))
        # E. Bearer — 커뮤니티 GET/POST 모두 Authorization: Bearer sess_… (BeeChat 세션)
        check('E-R1 커뮤니티 요청에 BeeChat 세션 Bearer 자동 첨부 — GET /community/posts?kind=meet · POST /community/posts 모두 Authorization: Bearer sess_aaa…',
              len(cfg['comm_gets']) >= 1 and all(g['auth'] == 'Bearer sess_' + 'a' * 64 for g in cfg['comm_gets'])
              and len(cfg['comm_posts']) >= 1 and all(cp2['auth'] == 'Bearer sess_' + 'a' * 64 for cp2 in cfg['comm_posts']), (cfg['comm_gets'][:1], cfg['comm_posts'][:1]))
        E1 = json.loads(pg.evaluate("""() => JSON.stringify({
          comm: (window.jb283WorkerHeaders('https://june-bee-ai.junseongwon544.workers.dev/community/posts', {'Accept':'application/json'}))['Authorization'] || '',
          ch3: (window.jb283WorkerHeaders('https://june-bee-ai.junseongwon544.workers.dev/ch3/profile', {}))['Authorization'] || '',
          token: (window.jb283WorkerHeaders('https://june-bee-ai.junseongwon544.workers.dev/community/posts', {}))['X-JB-App-Token'] || ''
        })"""))
        check('E-R1b jb283WorkerHeaders — /community 만 Bearer · /ch3 에는 안 붙임(자체 Bearer 유지) · X-JB-App-Token 은 그대로',
              E1['comm'] == 'Bearer sess_' + 'a' * 64 and E1['ch3'] == '' and E1['token'] != '', E1)
        # 비로그인(세션 없음) — Authorization 없음 · 기존 uid 로 작성 가능
        E2 = json.loads(pg.evaluate("""() => { var keep = localStorage.getItem('jb_ch3_session'); var keepW = window.JB_CH3_SESSION; localStorage.removeItem('jb_ch3_session'); localStorage.removeItem('jb_ch3_session_v1'); window.JB_CH3_SESSION=''; var h = window.jb283WorkerHeaders('https://june-bee-ai.junseongwon544.workers.dev/community/posts', {}); window.JB_CH3_SESSION = keepW; if(keep) localStorage.setItem('jb_ch3_session', keep); return JSON.stringify({ auth: h['Authorization'] || '', app: h['X-JB-App-Token'] || '' }); }"""))
        check('E-R2 비로그인(세션 없음) → Authorization 헤더 없음 (기기 uid·ah 그대로 사용) · 앱 토큰은 유지', E2['auth'] == '' and E2['app'] != '', E2)
        pg.evaluate("() => { document.getElementById('v370MbClose').click(); }")
        pg.wait_for_timeout(200)
        # kind:'meet' 미지원(bad_kind) → 이 기기에 저장 + 안내
        cfg['comm_kind_ok'] = False
        pg.evaluate("() => { window.jb370Meet.openBoard(); }")
        pg.wait_for_timeout(600)
        pg.fill('#v370MbWhere', '방콕')
        pg.fill('#v370MbText', '방콕 야시장 같이 가요')
        pg.evaluate("() => document.getElementById('v370MbPost').click()")
        pg.wait_for_timeout(800)
        B3 = json.loads(pg.evaluate("() => JSON.stringify({ list: (document.getElementById('v370MbList')||{}).textContent || '', note: (document.getElementById('v370MbNote')||{}).textContent || '', ls: localStorage.getItem('jb370_meet_posts_v1') || '', toast: (document.getElementById('ch3Toast')||{}).textContent || '' })"))
        check('B-R5 워커가 kind meet 를 아직 모르면(bad_kind) → 이 기기(jb370_meet_posts_v1)에 저장 · 목록에 보임 · 「서버 연결 준비 중」 안내',
              '방콕 야시장 같이 가요' in B3['list'] and B3['ls'] != '' and '방콕' in B3['ls'] and '서버 연결 준비 중' in B3['note'], B3)
        pg.evaluate("() => { window.jb370Meet.closeBoard(); }")
        cfg['comm_kind_ok'] = True
        # ⚡ 번개 → BeeChat 단체방 탭(동행·번개방)
        pg.evaluate("() => { window.jb370Meet.openChooser(); }")
        pg.wait_for_timeout(250)
        pg.evaluate("() => { document.getElementById('v370McFlash').click(); }")
        pg.wait_for_timeout(800)
        B4 = json.loads(pg.evaluate("() => JSON.stringify({ tab: JB_CH3_MESSENGER.getState().tab, view: JB_CH3_MESSENGER.getState().view, open: JB_CH3_MESSENGER.getState().open, ls: localStorage.getItem('jb366_groups_tab_v1'), app: !document.getElementById('ch3App').hidden })"))
        check('B-R6 ⚡ 번개 → BeeChat 단체방 탭 「동행·번개방」으로 (jb366_groups_tab_v1=meet · Messenger tab=groups · ch3 열림)',
              B4['open'] is True and B4['tab'] == 'groups' and B4['view'] == 'tabs' and B4['ls'] == 'meet', B4)
        # 36시간 제한 — v348 만들기 시트
        pg.wait_for_timeout(600)
        pg.evaluate("() => { try{ window.jb348Meet.setCity('bangkok'); }catch(e){} try{ window.jb348Meet.openCreateForKind('flash'); }catch(e){} }")
        pg.wait_for_timeout(500)
        F0 = json.loads(pg.evaluate("() => JSON.stringify({ sheet: !!(document.getElementById('v348Sheet') && !document.getElementById('v348Sheet').hidden), date: !!document.getElementById('v348Cdate'), time: !!document.getElementById('v348Ctime'), hint: (document.getElementById('v348FlashHint')||{}).textContent || '', dmin: (document.getElementById('v348Cdate')||{}).min || '', dmax: (document.getElementById('v348Cdate')||{}).max || '', kinds: !!document.getElementById('v348CKinds'), catHidden: (function(){ var c=document.getElementById('v348Cat'); return !!(c && c.type==='hidden'); })() })"))
        check('B-R7 [v379] 번개 만들기 시트 — 날짜(#v348Cdate · min 오늘 · max 오늘+2일) · 시각(#v348Ctime) · 안내(48시간 안에 만나는 번개만 · 먼 날짜는 동행 글로) · 내부 [동행|번개] 토글 없음 · #v348Cat 숨김',
              F0['sheet'] and F0['date'] and F0['time'] and '48시간' in F0['hint'] and '동행 글' in F0['hint'] and F0['dmin'] == today_s
              and F0['dmax'] == pg.evaluate("() => window.jb370Meet.addDaysStr(window.jb370Meet.todayStr(), 2)") and not F0['kinds'] and F0['catHidden'], F0)
        # 날짜·시각을 골라도 숨긴 #v348Cat 에 글자로 다시 쓰지 않는다 (중복 날짜 글자칸 제거)
        day2 = pg.evaluate("() => window.jb370Meet.addDaysStr(window.jb370Meet.todayStr(), 2)")
        pg.evaluate("(d) => { var el=document.getElementById('v348Cdate'); el.value = d; el.dispatchEvent(new Event('change', {bubbles:true})); var tm=document.getElementById('v348Ctime'); tm.value='19:30'; tm.dispatchEvent(new Event('change', {bubbles:true})); }", day2)
        F1 = json.loads(pg.evaluate("() => JSON.stringify({ cat: (document.getElementById('v348Cat')||{}).value || '', catType: (document.getElementById('v348Cat')||{}).type || '', visibleInputs: Array.from(document.querySelectorAll('#v348Sheet input')).filter(function(i){ return i.type !== 'hidden' && i.offsetParent !== null; }).map(function(i){ return i.id; }) })"))
        check('B-R8 [v379] 날짜·시간은 달력 컨트롤 하나로만 — 날짜를 골라도 숨긴 #v348Cat 에 글자를 쓰지 않음 · 화면에 보이는 날짜 입력은 #v348Cdate 하나',
              F1['cat'] == '' and F1['catType'] == 'hidden' and F1['visibleInputs'].count('v348Cdate') == 1 and 'v348Cat' not in F1['visibleInputs'], F1)
        # 48시간 밖(오늘+4일) → 막고 안내 · POST /meet/rooms 호출 0
        n_meet0 = len(cfg['meet_room_posts'])
        day4 = pg.evaluate("() => window.jb370Meet.addDaysStr(window.jb370Meet.todayStr(), 4)")
        pg.evaluate("(d) => { var el=document.getElementById('v348Cdate'); el.value = d; el.dispatchEvent(new Event('change', {bubbles:true})); var tm=document.getElementById('v348Ctime'); tm.value='23:59'; tm.dispatchEvent(new Event('change', {bubbles:true})); }", day4)
        pg.fill('#v348Ct', '먼 번개방')
        pg.evaluate("() => { var a=document.getElementById('v348Cack'); if(a && !a.checked) a.click(); document.getElementById('v348Cok').click(); }")
        pg.wait_for_timeout(500)
        F2 = json.loads(pg.evaluate("() => JSON.stringify({ err: (document.getElementById('v348Cerr')||{}).textContent || '', sheetOpen: !!(document.getElementById('v348Sheet') && !document.getElementById('v348Sheet').hidden), toast: (document.getElementById('ch3Toast')||{}).textContent || '' })"))
        check('B-R9 [v379] 오늘+4일 23:59 고르고 방 만들기 → 막힘 · 「48시간 안에 만나는 번개만 열 수 있어요 · 먼 날짜는 동행 글로 올려 주세요」 · POST /meet/rooms 0건',
              '48시간 안에 만나는 번개만 열 수 있어요' in F2['err'] and '동행 글' in F2['err'] and F2['sheetOpen'] is True
              and len(cfg['meet_room_posts']) == n_meet0, (F2, len(cfg['meet_room_posts']) - n_meet0))
        # 48시간 안(오늘 23:59) → 만들어지고 meetAt 에 날짜+시각이 들어간다
        pg.evaluate("(d) => { var el=document.getElementById('v348Cdate'); el.value = d; el.dispatchEvent(new Event('change', {bubbles:true})); var tm=document.getElementById('v348Ctime'); tm.value='23:59'; tm.dispatchEvent(new Event('change', {bubbles:true})); }", today_s)
        pg.fill('#v348Ct', '오늘 번개방')
        pg.evaluate("() => { document.getElementById('v348Cok').click(); }")
        pg.wait_for_timeout(800)
        OKP = cfg['meet_room_posts'][-1] if len(cfg['meet_room_posts']) > n_meet0 else {}
        check('B-R9b [v379] 48시간 안(오늘 23:59) → POST /meet/rooms {kind:"flash" · date:오늘 · time:"23:59" · meetAt:"오늘 23:59"}',
              len(cfg['meet_room_posts']) == n_meet0 + 1 and OKP.get('kind') == 'flash' and OKP.get('date') == today_s and OKP.get('time') == '23:59' and OKP.get('meetAt') == today_s + ' 23:59', OKP)
        pg.evaluate("() => { try{ window.jb348Meet.closeSheet(); }catch(e){} }")
        pg.wait_for_timeout(200)
        # flashWindow 단일 함수 — 오늘/내일 허용 · 모레 X · 지난날짜 X · 시각으로 36시간
        FW = json.loads(pg.evaluate("""() => { var M=window.jb370Meet, T=M.todayStr(), n=new Date(), pad=function(x){ return (x<10?'0':'')+x; };
          var soon = new Date(n.getTime() + 2*3600*1000); var sy = soon.getFullYear()+'-'+pad(soon.getMonth()+1)+'-'+pad(soon.getDate()); var st2 = pad(soon.getHours())+':'+pad(soon.getMinutes());
          return JSON.stringify({
            today: M.flashWindow(T, '', ''), tmrw: M.flashWindow(M.addDaysStr(T, 1), '', ''), day4: M.flashWindow(M.addDaysStr(T, 4), '', ''),
            past: M.flashWindow(M.addDaysStr(T, -1), '', ''), soon: M.flashWindow(sy, st2, ''), day4time: M.flashWindow(M.addDaysStr(T, 4), '23:59', ''),
            farTxt: M.flashWindow('', '', '2027-03-01 10:00'), todayTxt: M.flashWindow('', '', '오늘 20:00')
          }); }"""))
        check('B-R10 [v379] flashWindow 48시간 — 오늘/내일 허용 · 오늘+4일 X · 지난 날짜 X · 지금부터 2시간 뒤 허용 · 오늘+4일 23:59 X · 먼 날짜 글 X · 안내 문구에 48시간',
              FW['today']['ok'] is True and FW['tmrw']['ok'] is True and FW['day4']['ok'] is False and FW['past']['ok'] is False
              and FW['soon']['ok'] is True and FW['day4time']['ok'] is False
              and FW['todayTxt']['ok'] is True and FW['farTxt']['ok'] is False
              and '48시간' in (FW['day4'].get('msg') or '') and '48시간' in (FW['farTxt'].get('msg') or ''), FW)
        check('B-R11 동행·번개 흐름 pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        # ------------------------------------------------------------
        # S2b — 📍 주변 친구 찾기 (/ch3/nearby/*) — 탭(동의) → 위치 → 체크인 → 목록 · 숨기기 · 401
        # ------------------------------------------------------------
        print('\n[②-B2 실행 — 주변 친구 찾기 (/ch3/nearby/*)]')
        ctx, pg, errs, cfg = fresh()
        ctx.grant_permissions(['geolocation'])
        ctx.set_geolocation({'latitude': 35.8714, 'longitude': 128.6014})
        cfg['nearby_first_required'] = True
        cfg['nearby_items'] = [
            {'userId': 'ac_mina0002', 'nickname': '미나', 'handle': 'mina_kr', 'country': 'KR', 'avatar': {'type': 'character', 'character': 'camera'}, 'sameArea': True, 'cellDistance': 'same', 'at': NOW},
            {'userId': 'ac_yuki0001', 'nickname': '유키', 'handle': 'yuki_jp', 'country': 'JP', 'avatar': {'type': 'photo', 'fileId': 'av_777'}, 'sameArea': True, 'cellDistance': 'near', 'at': NOW - 1000},
        ]
        pg.evaluate("() => { try{ window.jb363Add.open('id'); }catch(e){} }")
        pg.wait_for_timeout(1300)
        N0 = json.loads(pg.evaluate("""() => JSON.stringify({
          open: !!(document.getElementById('v363Add') && !document.getElementById('v363Add').hidden),
          sec: !!document.getElementById('v363SecNear'), btn: !!document.getElementById('v370NearBtn'), btnTxt: (document.getElementById('v370NearBtn')||{}).textContent || '',
          intro: (document.getElementById('v370NearIntro')||{}).textContent || '', old: (document.getElementById('v363NearNote')||{}).hidden,
          checkins: 0
        })"""))
        check('N-R1 친구 검색 탭 「주변 친구 찾기」 섹션(#v363SecNear)에 📍 버튼(#v370NearBtn) · 안내(같은 동네끼리만 · 1km 칸으로만 저장) — 아직 탭 전에는 위치/서버 호출 0',
              N0['open'] and N0['sec'] and N0['btn'] and '📍 주변 친구 찾기' in N0['btnTxt'] and '1km' in N0['intro'] and N0['old'] is True
              and len(cfg['nearby_checkins']) == 0 and len(cfg['nearby_gets']) == 0, N0)
        pg.screenshot(path=os.path.join(SHOTS, 'v370_390_dark_nearby_before.png'))
        pg.evaluate("() => { document.getElementById('v370NearBtn').click(); }")
        pg.wait_for_timeout(1600)
        N1 = json.loads(pg.evaluate("""() => JSON.stringify({
          list: (document.getElementById('v370NearList')||{}).textContent || '',
          cards: document.querySelectorAll('#v370NearList [data-v370-near]').length,
          off: !(document.getElementById('v370NearOff')||{}).hidden,
          note: (document.getElementById('v370NearNote')||{}).textContent || '',
          img: (document.querySelector('#v370NearList .v370nav img')||{}).src || '',
          imgs: Array.from(document.querySelectorAll('#v370NearList .v370nav img')).map(function(e){ return e.src; })
        })"""))
        check('N-R2 탭(동의) → 위치 권한 → POST /ch3/nearby/checkin {lat,lng} Bearer → GET /ch3/nearby (첫 응답 400 checkin_required → 다시 체크인 후 조회) → 목록 2명 · 「같은 동네 / 가까운 동네」 · @handle · 국기',
              len(cfg['nearby_checkins']) == 2 and abs(cfg['nearby_checkins'][0]['body'].get('lat', 0) - 35.8714) < 0.01
              and cfg['nearby_checkins'][0]['auth'] == 'Bearer sess_' + 'a' * 64 and len(cfg['nearby_gets']) == 2
              and N1['cards'] == 2 and '미나' in N1['list'] and '@mina_kr' in N1['list'] and '같은 동네' in N1['list'] and '가까운 동네' in N1['list']
              and '유키' in N1['list'] and N1['off'] is True, (N1, cfg['nearby_checkins'][:1], len(cfg['nearby_gets'])))
        check('N-R3 주변 친구 카드 — 캐릭터 아바타는 기본 아바타 웹p · 영구 사진 아바타(av_777)는 GET /ch3/avatars/av_777 주소 · 정확한 거리 숫자 없음',
              any(x.endswith('/ch3/avatars/av_777?raw=1') for x in N1.get('imgs', [])) and any('avatar-camera.webp' in x for x in N1.get('imgs', []))
              and re.search(r'\d+\s*(m|km)\b', N1['list']) is None, N1)
        pg.screenshot(path=os.path.join(SHOTS, 'v370_390_dark_nearby_list.png'))
        # 숨기기(체크인 끄기) → DELETE /ch3/nearby/checkin
        pg.evaluate("() => { document.getElementById('v370NearOff').click(); }")
        pg.wait_for_timeout(600)
        N2 = json.loads(pg.evaluate("() => JSON.stringify({ list: (document.getElementById('v370NearList')||{}).textContent || '', off: !(document.getElementById('v370NearOff')||{}).hidden, toast: (document.getElementById('ch3Toast')||{}).textContent || '' })"))
        check('N-R4 숨기기(체크인 끄기) → DELETE /ch3/nearby/checkin Bearer · 목록 비움 · 버튼 사라짐 · 「주변 친구 찾기를 껐어요」',
              len(cfg['nearby_deletes']) == 1 and cfg['nearby_deletes'][0] == 'Bearer sess_' + 'a' * 64
              and N2['list'] == '' and N2['off'] is False and '주변 친구 찾기를 껐어요' in N2['toast'], (N2, cfg['nearby_deletes']))
        # 401 — 로그인 만료 안내
        cfg['nearby_unauthorized'] = True
        pg.evaluate("() => { document.getElementById('v370NearBtn').click(); }")
        pg.wait_for_timeout(900)
        N3 = json.loads(pg.evaluate("() => JSON.stringify({ note: (document.getElementById('v370NearNote')||{}).textContent || '', list: (document.getElementById('v370NearList')||{}).textContent || '' })"))
        check('N-R5 체크인 401 → 「로그인이 만료됐어요 · 다시 로그인해 주세요」 안내 (목록·체크인 상태 아님)', '로그인이 만료됐어요' in N3['note'] and N3['list'] == '', N3)
        check('N-R6 주변 친구 흐름 pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        # ------------------------------------------------------------
        # S3 — C. BeeChat 자동 번역 실연결 + D. 음성 타이핑
        # ------------------------------------------------------------
        print('\n[③-C · ④-D 실행 — 자동 번역 실연결 · 새 메시지 번역 · 음성 타이핑]')
        ctx, pg, errs, cfg = fresh()
        rid = 'r_yuki'
        cfg['rooms'] = [room_sum(rid, '유키', 0, {'from': 'ac_yuki0001', 'type': 'text', 'preview': 'Where is the station?', 'at': NOW - 5000, 'seq': 3}, seq=3)]
        cfg['messages'][rid] = [
            msg('m_p1', rid, 'ac_yuki0001', '안녕하세요', 1, NOW - 9000),
            msg('m_p2', rid, 'ac_yuki0001', 'Where is the station?', 3, NOW - 5000),
        ]
        cfg['seq'][rid] = 3
        pg.evaluate("() => { try{ window.jbOpenMessenger({tab:'chats'}); }catch(e){} }")
        pg.wait_for_timeout(1000)
        pg.evaluate("(rid) => JB_CH3_MESSENGER.openRoomById(rid)", rid)
        pg.wait_for_timeout(1600)
        T0 = json.loads(pg.evaluate("""() => JSON.stringify({
          n: document.querySelectorAll('#ch3Msgs .ch3-msg').length,
          tr: Array.from(document.querySelectorAll('#ch3Msgs .v347tr-main')).map(function(e){ return e.textContent; }),
          orig: Array.from(document.querySelectorAll('#ch3Msgs .v347tr-orig')).map(function(e){ return e.textContent; }),
          tag: Array.from(document.querySelectorAll('#ch3Msgs .v347tr-tag')).map(function(e){ return e.textContent; }),
          koBubble: (document.querySelector('#ch3Msgs .ch3-msg[data-mid="m_p1"] .ch3-bubble')||{}).textContent || ''
        })"""))
        check('C-R1 번역기 앱 API(gtx 웹 경로)로 말풍선 번역 — 영어 "Where is the station?" → 「역이 어디예요?」 큰 번역(.v347tr-main) + 작은 원문(.v347tr-orig) · 같은 언어(한국어) 쪽지는 그대로',
              len(T0['tr']) >= 1 and '역이 어디예요?' in T0['tr'] and 'Where is the station?' in T0['orig'] and len(T0['tag']) >= 1
              and T0['koBubble'] == '안녕하세요' and 'Where is the station?' in cfg['gtx_calls'], (T0, cfg['gtx_calls'][:3]))
        msgs_state = json.loads(pg.evaluate("() => JSON.stringify(JB_CH3_MESSENGER.getState().messages)"))
        check('C-R1b 번역은 화면 표시만 — 서버에서 읽은 원문 메시지(state.messages)는 원문 그대로 저장돼 있음 (text=Where is the station?)',
              any(x.get('text') == 'Where is the station?' for x in msgs_state), [x.get('text') for x in msgs_state])
        pg.screenshot(path=os.path.join(SHOTS, 'v370_390_dark_room_translated_mic.png'))
        # D. 음성 타이핑 — 입력줄 🎤 버튼
        D0 = json.loads(pg.evaluate("""() => JSON.stringify({
          mic: !!document.getElementById('v370MicBtn'), inComp: !!(document.getElementById('v370MicBtn') && document.getElementById('v370MicBtn').closest('.ch3-composer')),
          beforeSend: (function(){ var m=document.getElementById('v370MicBtn'), s=document.querySelector('#ch3App .ch3-send'); if(!m||!s) return false; return !!(m.compareDocumentPosition(s) & Node.DOCUMENT_POSITION_FOLLOWING); })(),
          label: (document.getElementById('v370MicBtn')||{}).getAttribute ? document.getElementById('v370MicBtn').getAttribute('aria-label') : ''
        })"""))
        check('D-R1 대화방 입력줄(.ch3-composer)에 🎤 버튼(#v370MicBtn) — 보내기 버튼 앞 · aria-label 「음성 입력」',
              D0['mic'] and D0['inComp'] and D0['beforeSend'] and D0['label'] == '음성 입력', D0)
        # 🎤 누르면 앱 STT 시작(AndroidBridge.startListening ko-KR · continuous false · interim true)
        pg.evaluate("() => { window.__nativeCalls.length = 0; document.getElementById('v370MicBtn').click(); }")
        pg.wait_for_timeout(300)
        D1 = json.loads(pg.evaluate("() => JSON.stringify({ calls: window.__nativeCalls, on: document.getElementById('v370MicBtn') ? document.getElementById('v370MicBtn').className : '', pressed: (document.getElementById('v370MicBtn')||{}).getAttribute ? document.getElementById('v370MicBtn').getAttribute('aria-pressed') : '', toast: (document.getElementById('ch3Toast')||{}).textContent || '' })"))
        check('D-R2 🎤 누르면 앱 STT 시작 — AndroidBridge.startListening("ko-KR", continuous=false, interim=true) · 버튼 켜짐(on · aria-pressed=true) · 「듣고 있어요… 말해 주세요」',
              any(c[0] == 'startListening' and c[1] == 'ko-KR' and c[2] is False and c[3] is True for c in D1['calls'])
              and 'on' in D1['on'] and D1['pressed'] == 'true' and '듣고 있어요' in D1['toast'], D1)
        # 받아쓰기 중간 글(srPartial) → 입력창에 바로 / 최종 글(srFinal) → 입력창에 남음
        pg.evaluate("() => { window.__android._emit(JSON.stringify({event:'srPartial', text:'어디'})); }")
        pg.wait_for_timeout(200)
        D2 = pg.evaluate("() => document.getElementById('ch3Input').value")
        pg.evaluate("() => { window.__android._emit(JSON.stringify({event:'srFinal', text:'어디로 가면 돼요?'})); }")
        pg.wait_for_timeout(200)
        D3 = json.loads(pg.evaluate("() => JSON.stringify({ val: document.getElementById('ch3Input').value })"))
        pg.evaluate("() => { window.__android._emit(JSON.stringify({event:'srEnd'})); }")
        pg.wait_for_timeout(200)
        D4 = json.loads(pg.evaluate("() => JSON.stringify({ val: document.getElementById('ch3Input').value, cls: (document.getElementById('v370MicBtn')||{}).className || '', pressed: (document.getElementById('v370MicBtn')||{}).getAttribute ? document.getElementById('v370MicBtn').getAttribute('aria-pressed') : '' })"))
        check('D-R3 말하면 받아쓴 글이 입력창에 — srPartial 「어디」 → 입력창 · srFinal 「어디로 가면 돼요?」 → 입력창에 남음 · srEnd 뒤 버튼 꺼짐',
              D2 == '어디' and D3['val'] == '어디로 가면 돼요?' and D4['val'] == '어디로 가면 돼요?' and 'on' not in D4['cls'] and D4['pressed'] == 'false', (D2, D3, D4))
        # 받아쓴 글을 그대로 전송
        pg.evaluate("() => { document.querySelector('#ch3App .ch3-send').click(); }")
        pg.wait_for_timeout(700)
        sc = cfg['send_calls'][-1] if cfg['send_calls'] else {}
        check('D-R4 받아쓴 글을 전송하면 그 글이 그대로 POST /ch3/rooms/:id/messages {text:"어디로 가면 돼요?"}',
              sc.get('body', {}).get('text') == '어디로 가면 돼요?', sc)
        # 음성 인식 오류(not-allowed) → 마이크 권한 안내
        pg.wait_for_timeout(500)
        pg.evaluate("() => { window.__nativeCalls.length = 0; var b=document.getElementById('v370MicBtn'); if(b) b.click(); }")
        pg.wait_for_timeout(250)
        pg.evaluate("() => { window.__android._emit(JSON.stringify({event:'srError', code:'not-allowed', message:'permission'})); window.__android._emit(JSON.stringify({event:'srEnd'})); }")
        pg.wait_for_timeout(250)
        D5 = json.loads(pg.evaluate("() => JSON.stringify({ toast: (document.getElementById('ch3Toast')||{}).textContent || '', pressed: (document.getElementById('v370MicBtn')||{}).getAttribute ? document.getElementById('v370MicBtn').getAttribute('aria-pressed') : '' })"))
        check('D-R5 마이크 권한 거부(srError not-allowed) → 「마이크 권한을 허용해 주세요」 토스트 · 버튼 꺼짐', '마이크 권한을 허용해 주세요' in D5['toast'] and D5['pressed'] == 'false', D5)
        # 다시 눌러 듣는 중에 한 번 더 누르면 정지
        pg.evaluate("() => { window.__nativeCalls.length = 0; document.getElementById('v370MicBtn').click(); }")
        pg.wait_for_timeout(200)
        pg.evaluate("() => { document.getElementById('v370MicBtn').click(); }")
        pg.wait_for_timeout(250)
        D6 = json.loads(pg.evaluate("() => JSON.stringify({ calls: window.__nativeCalls })"))
        check('D-R6 듣는 중에 🎤 한 번 더 누르면 정지 — stopListening 호출', any(c[0] in ('stopListening', 'cancelListening') for c in D6['calls']), D6)
        pg.evaluate("() => { window.__android._emit(JSON.stringify({event:'srEnd'})); }")
        # 자동번역 토글 OFF → 원문만 · ON → 다시 번역
        pg.evaluate("() => { var b=document.getElementById('v347AutoTrToggle'); if(b) b.click(); }")
        pg.wait_for_timeout(500)
        T1 = json.loads(pg.evaluate("() => JSON.stringify({ n: document.querySelectorAll('#ch3Msgs .v347tr-main').length, txt: (document.querySelector('#ch3Msgs .ch3-msg[data-mid=\"m_p2\"] .ch3-bubble')||{}).textContent || '', ls: localStorage.getItem('jb347_auto_tr') })"))
        pg.evaluate("() => { var b=document.getElementById('v347AutoTrToggle'); if(b) b.click(); }")
        pg.wait_for_timeout(700)
        T2 = json.loads(pg.evaluate("() => JSON.stringify({ n: document.querySelectorAll('#ch3Msgs .v347tr-main').length, ls: localStorage.getItem('jb347_auto_tr') })"))
        check('C-R2 자동번역 토글(jb347_auto_tr) OFF → 말풍선 원문만(.v347tr-main 없음) · ON → 다시 번역 표시',
              T1['n'] == 0 and T1['txt'] == 'Where is the station?' and T1['ls'] == '0' and T2['n'] >= 1 and T2['ls'] == '1', (T1, T2))
        # 폴링으로 새로 들어온 메시지에도 번역이 붙는다
        cfg['messages'][rid].append(msg('m_p4', rid, 'ac_yuki0001', 'How much is this?', 5, int(time.time() * 1000)))
        cfg['seq'][rid] = 5
        pg.wait_for_timeout(4700)
        T3 = json.loads(pg.evaluate("""() => JSON.stringify({
          n: document.querySelectorAll('#ch3Msgs .ch3-msg').length,
          mid4: (document.querySelector('#ch3Msgs .ch3-msg[data-mid="m_p4"] .ch3-bubble')||{}).textContent || '',
          mid4tr: (document.querySelector('#ch3Msgs .ch3-msg[data-mid="m_p4"] .v347tr-main')||{}).textContent || ''
        })"""))
        check('C-R3 4초 폴링으로 새로 들어온 메시지(m_p4 "How much is this?")에도 번역이 붙음 (paintRoomTranslations 재실행 · 이거 얼마예요?)',
              T3['n'] >= 4 and T3['mid4tr'] != '' and T3['mid4tr'] != 'How much is this?' and 'How much is this?' in T3['mid4'], T3)
        check('C-R4 자동번역·음성 타이핑 흐름 pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        # ------------------------------------------------------------
        # S4 — 목(mock) 모드 — 세션 없음 · 프로필 편집 국가 기본 KR · 요청에 Authorization 없음
        # ------------------------------------------------------------
        print('\n[⑦ 목 모드 — 세션 없음 · 프로필 편집(사진) · Authorization 없음]')
        ctx, pg, errs, cfg = fresh(mock=True)
        pg.evaluate("() => { try{ window.jbOpenMessenger({tab:'friends'}); }catch(e){} }")
        pg.wait_for_timeout(1200)
        M0 = json.loads(pg.evaluate("() => JSON.stringify({ mock: JB_CH3_MESSENGER.isMock(), line: (document.getElementById('v366ProfileLine')||{}).textContent || '', hdr: (window.jb283WorkerHeaders('https://june-bee-ai.junseongwon544.workers.dev/community/posts', {}))['Authorization'] || '' })"))
        check('M-R1 목 모드(세션 없음) — 내 프로필 줄 🇰🇷 KR · 커뮤니티 헤더에 Authorization 없음',
              M0['mock'] is True and '🇰🇷 KR' in M0['line'] and M0['hdr'] == '', M0)
        pg.evaluate("() => { document.querySelector('.ch3-mycard').click(); }")
        pg.wait_for_timeout(400)
        pg.evaluate("(b64) => { var bin=atob(b64); var arr=new Uint8Array(bin.length); for(var i=0;i<bin.length;i++) arr[i]=bin.charCodeAt(i); var f=new File([arr], 'avatar.png', {type:'image/png'}); var dt=new DataTransfer(); dt.items.add(f); var inp=document.getElementById('v370AvFile'); inp.files = dt.files; inp.dispatchEvent(new Event('change', {bubbles:true})); }", PNG1)
        pg.wait_for_timeout(1000)
        pg.evaluate("() => { document.querySelector('[data-act=\"profileSave\"]').click(); }")
        pg.wait_for_timeout(900)
        M1 = json.loads(pg.evaluate("() => JSON.stringify({ av: (JB_CH3_MESSENGER.getState().profile.avatar || {}).type, cty: JB_CH3_MESSENGER.getState().profile.country, sheet: !!document.querySelector('.ch3-sheet') })"))
        check('M-R2 목 모드에서도 사진 고르기 → 저장 → state.profile.avatar type:photo · country KR',
              M1['av'] == 'photo' and M1['cty'] == 'KR' and M1['sheet'] is False, M1)
        # 목 모드 대화방 — 번역(gtx) · 🎤 버튼
        pg.evaluate("() => { try{ var st=JB_CH3_MESSENGER.getState(); var r=(st.rooms||[]).filter(function(x){ return x.type !== 'group'; })[0]; if(r) JB_CH3_MESSENGER.openRoomById(r.roomId); }catch(e){} }")
        pg.wait_for_timeout(800)
        M2 = json.loads(pg.evaluate("() => JSON.stringify({ room: !!JB_CH3_MESSENGER.getState().room, mic: !!document.getElementById('v370MicBtn'), hasTr: document.querySelectorAll('#ch3Msgs .v347tr-main').length })"))
        check('M-R3 목 모드 대화방에서도 입력줄 🎤 버튼이 붙는다', M2['room'] is True and M2['mic'] is True, M2)
        pg.evaluate("() => { try{ window.jb363Add.open('id'); }catch(e){} }")
        pg.wait_for_timeout(1200)
        pg.evaluate("() => { var b=document.getElementById('v370NearBtn'); if(b) b.click(); }")
        pg.wait_for_timeout(500)
        M2b = json.loads(pg.evaluate("() => JSON.stringify({ btn: !!document.getElementById('v370NearBtn'), note: (document.getElementById('v370NearNote')||{}).textContent || '' })"))
        check('M-R3b 목 모드(세션 없음) 주변 친구 버튼 → 「BeeChat 로그인 후에 주변 친구를 찾을 수 있어요」 (서버 호출 안 함)', M2b['btn'] and '로그인 후에 주변 친구' in M2b['note'], M2b)
        check('M-R4 목 모드 흐름 pageerror 0', len(errs) == 0, errs[:3])
        ctx.close()

        browser.close()
except ImportError:
    print('  SKIP playwright 없음')

print('\n============================================')
print('v370 총 %d개 · PASS %d · FAIL %d' % (PASS + FAIL, PASS, FAIL))
if FAILED:
    print('FAILED:', FAILED)
sys.exit(1 if FAIL else 0)
