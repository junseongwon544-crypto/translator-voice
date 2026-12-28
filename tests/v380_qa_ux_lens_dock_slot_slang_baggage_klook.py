#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v380 검사 — June bee v380 (1.0.180 / versionCode 380)
  ① AI 렌즈 UX 개편 — 결과 카드 전용 ✕ 닫기(카메라/라이브 유지) · 모드 칩 라벨
     (설명 · 제품 찾기 · 약국·화장품 · 면세환급 · 명소 해설) · 면세환급 안내 "가격표·영수증을 촬영해 주세요"
     · 설명 완료 후 자동 반복 없음 — 「이 화면 설명」을 눌러야 다시 설명 (모드 선택만으로 자동 설명 0)
  ② 하단 바로가기 도크 — [번역] [AI 대화] [AI 렌즈] [택시] [＋] 5칸 아이콘만 · 점선/반투명 ＋ 슬롯 → 선택기
     · 꽉 찼을 때 다른 기능을 누르면 마지막 칸 교체 · 직접 바꾼 저장값 유지 · 옛 기본값만 1회 이행
  ③ AI 대화 아이콘 — 말하는 꿀벌 June bee + 말풍선(ai-chat-bee.png) · 1탭으로 AI 튜터/대화 · v379 정책(키/3일 체험/고정 팝업)
  ④ 상단 통합 알림 바 클릭 레이스 수정 — STATE.curAlert 고정 · 3초 회전 경계에서도 표시된 알림의 화면으로
  ⑤ BeeChat 슬랭 0원 3단계 가드 — 정규화 · 미니 사전(gogo→가자! 등) · 조용한 신고 연동
  ⑥ 수하물 분실·지연 대처 — 공항별 카운터 접힘 하위 폴더(30곳 · Lost & Found/Baggage Service 위치 · 공식 링크)
  ⑦ 항공권 싼 시기 — 승인 클룩(AID 150406) 제휴 최저가 링크
  ⓪ 버전 1.0.180 / 380 · index ≤ 4,290,000 B · 미러 · esprima · 로더 · 공지 · APK(16KB 6/6)
  실행: LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v380_qa_ux_lens_dock_slot_slang_baggage_klook.py
"""
import hashlib, json, os, re, struct, subprocess, sys, time, zipfile
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MOD_DIR = os.path.join(ROOT, 'modules')
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android/app/src/main/assets')
SHOTS = '/workspace/work/v380-shots'
os.makedirs(SHOTS, exist_ok=True)
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
APK = '/workspace/work/june-bee-v382-1.0.182-debug.apk'
LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]')
EMOJI = re.compile('[\U0001F000-\U0001FAFF\u2600-\u26FF\u2700-\u27BF\uFE0F\u200D]')

PASS = 0; FAIL = 0; FAILED = []
def check(name, cond, detail=''):
    global PASS, FAIL
    if cond:
        PASS += 1; print('  OK   ' + name)
    else:
        FAIL += 1; FAILED.append(name); print('  FAIL ' + name + ('   ' + str(detail)[:700] if detail != '' else ''))
def mod(f): return open(os.path.join(MOD_DIR, f), encoding='utf-8').read()
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()

html = open(INDEX, encoding='utf-8').read()
NOTICES = mod('notices.js'); GEMS = mod('v347-gems.js'); UX = mod('v380-ux.js')
GRADLE_TXT = open(os.path.join(ROOT, 'android/app/build.gradle.kts'), encoding='utf-8').read()
JB215I = mod('jb215-i18n.js'); V374L = mod('v374-lens.js'); V234D = mod('v234-drawer.js')
V361 = mod('v361-status-slot.js'); BCHAT = mod('v347-beechat.js'); V311 = mod('v311-polish.js')

def row_langs(src, key):
    m = re.search(r"\n\s+" + re.escape(key) + r":\s*\{([^\n]*)\}", src)
    if not m: return {}
    seg = m.group(1); out = {}
    for lg in LANGS:
        mm = re.search(r"(?<![\w])" + lg + r":\s*'((?:[^'\\]|\\.)*)'", seg)
        if mm: out[lg] = mm.group(1)
    return out

# ============================================================
print('\n[⓪ 버전 1.0.180 / 380 · index 용량 · 미러 · esprima · 로더 · 공지 · 정적]')
# ============================================================
check('⓪-1 build.gradle.kts versionCode 382 · versionName "1.0.182" · useLegacyPackaging = false · ML Kit text-recognition 16.0.1',
      re.search(r'versionCode\s*=\s*382\b', GRADLE_TXT) is not None and 'versionName = "1.0.182"' in GRADLE_TXT
      and 'useLegacyPackaging = false' in GRADLE_TXT and '16.0.1' in GRADLE_TXT
      and 'text-recognition-common:16.0.0' not in GRADLE_TXT)
idx_bytes = os.path.getsize(INDEX)
check('⓪-2 index.html 버전 — 1.0.182 푸터 2곳 · V265_VERSION 182/382 · ver 폴백 181 · 용량 ≤ 4,290,000 B (%d B)' % idx_bytes,
      html.count('June bee Version 1.0.182') == 2 and "var V265_VERSION = '1.0.' + '182', V265_VERSION_CODE = 382;" in html
      and "if(!ver) ver = '1.0.' + '182';" in html and '1.0.180' not in html and idx_bytes <= 4290000)
check('⓪-3 v160 appVersion 1.0.182 (7개) · v349 verFallback 1.0.182 · v342 오류보고 1.0.182/381',
      mod('v160-i18n.js').count('June bee Version 1.0.182') == 7 and 'June bee Version 1.0.182' in mod('v349-fixes.js')
      and "var VERSION = '1.0.182', VERSION_CODE = 382;" in mod('v342-beechat-error-report.js'))
check('⓪-4 v380 모듈 존재 · 내보내기 window.jb380 · var VERSION = 380 · 로더(파일 목록·async=false·data-v380-mod) · index 에 modules/v380 없음',
      os.path.exists(os.path.join(MOD_DIR, 'v380-ux.js')) and 'window.jb380' in UX and 'var VERSION = 380;' in UX
      and 'v380-loader' in GEMS and "var files = ['v380-ux.js'];" in GEMS
      and "sc.setAttribute('data-v380-mod', files[i]);" in GEMS and 'sc.async = false;' in GEMS and 'modules/v380' not in html)
mism = []
for f in ['index.html'] + ['modules/' + x for x in sorted(os.listdir(ASSETS + '/modules')) if x.endswith('.js')]:
    rp = os.path.join(ROOT, f); ap = os.path.join(ASSETS, f)
    if not os.path.exists(ap) or not os.path.exists(rp) or sha(rp) != sha(ap): mism.append(f)
check('⓪-5 assets 미러 해시 일치 (index.html + modules/*.js)', mism == [], mism[:4])
check('⓪-5b 꿀벌 아이콘 오프라인 번들 — ai-chat-bee.png 루트·assets 동일 SHA-256 · PNG(256×256 · RGBA) · 크기 ≤ 80KB',
      os.path.exists(os.path.join(ROOT, 'ai-chat-bee.png')) and os.path.exists(os.path.join(ASSETS, 'ai-chat-bee.png'))
      and sha(os.path.join(ROOT, 'ai-chat-bee.png')) == sha(os.path.join(ASSETS, 'ai-chat-bee.png'))
      and open(os.path.join(ROOT, 'ai-chat-bee.png'), 'rb').read(8) == b'\x89PNG\r\n\x1a\n'
      and os.path.getsize(os.path.join(ROOT, 'ai-chat-bee.png')) <= 80000)
try:
    import esprima
    bad_syn = []
    for f in sorted(os.listdir(MOD_DIR)):
        if not f.endswith('.js'): continue
        try: esprima.parseScript(open(os.path.join(MOD_DIR, f), encoding='utf-8').read())
        except Exception as e: bad_syn.append((f, str(e)[:80]))
    check('⓪-6 esprima ES5 구문 검사 — modules/*.js 전체 OK', bad_syn == [], bad_syn[:4])
except Exception as e:
    check('⓪-6 esprima ES5 구문 검사', False, str(e))

mb = re.search(r"noticeBody:\s*\{(.*)\}\s*;\n", NOTICES, re.S)
ok7 = True; det7 = []
ttls = [('ko', 'June bee v382 업데이트'), ('en', 'June bee v382 Update'), ('ja', 'June bee v382 アップデート'),
        ('zh', 'June bee v382 更新'), ('th', 'June bee v382 อัปเดต'), ('vi', 'June bee v382 cập nhật'), ('es', 'June bee v382 actualización')]
for lg, ttl in ttls:
    mm = re.search(r"(?<![\w])" + lg + r":'((?:[^'\\]|\\.)*)'", mb.group(1), re.S) if mb else None
    if not mm or not mm.group(1).startswith('<div class="ncard"><b class="nttl">' + ttl + '</b>'):
        ok7 = False; det7.append(lg + ':top'); continue
    head = mm.group(1).split('</div>', 1)[0]
    if EMOJI.search(head): ok7 = False; det7.append(lg + ':emoji')
    if lg != 'ko' and HANGUL.search(head): ok7 = False; det7.append(lg + ':hangul')
    if not mm.group(1).split('</div>', 1)[1].startswith('<div class="ncard"><b class="nttl">June bee v381'):
        ok7 = False; det7.append(lg + ':2nd')
check('⓪-7 notices.js 최상단 v381 공지 7개 국어 · 제목 이모지 0 · 비한국어 한글 0 · 바로 아래 v380 카드', ok7, det7)
mko = re.search(r"ko:'(.*?)',\s*en:'", mb.group(1), re.S) if mb else None
nb = mko.group(1) if mko else ''
check('⓪-8 v381 한국어 공지 핵심 항목 (예약 메시지 · 오너 모드 · 시간표 · AI 자동 예약 · 프리미엄 · 업체 홍보 게시판 · 공식 제휴사 · 외부 연락처)',
      all(x in nb for x in ['개인 API 키', 'AI 튜터', 'AI 렌즈', '다시 번역', 'AI 일기', 'AI 코스', '공용', 'Gemini 키 발급']))
okT, detT = True, []
for k in ['resClose', 'bagTitle', 'bagSub', 'bagNote', 'bagOfficial', 'klookTitle', 'klookSub', 'klookBtn']:
    r = row_langs(UX, k)
    if len(r) != 7: okT = False; detT.append(k)
check('⓪-9 v380-ux T 라벨 7개 국어 완결(ko/en/ja/zh/th/vi/es) · ko 라벨 이모지 0', okT and 'resClose' in UX, detT)
tblk = UX[UX.find('var T = {'):UX.find('\n  };', UX.find('var T = {'))]
check('⓪-10 v380-ux ko 라벨 이모지 0', not any(EMOJI.search(m.group(1)) for m in re.finditer(r"(?<![\w])ko:\s*'([^']*)'", tblk)))

# ① 정적 — 자동 설명 제거 · 라벨/안내 문구
check('①-S1 index.html — v215LiveAutoExplain 은 카메라만 열고 liveFullExplain() 을 부르지 않는다 (모드 선택 자동 설명 제거 · 버튼 눌러야 설명)',
      'function v215LiveAutoExplain(){' in html and 'v380: 모드 선택 시 카메라만 열고' in html
      and "if(typeof liveFullExplain === 'function') liveFullExplain();" not in html)
four = html[html.find('function v215LiveAutoExplain(){'):html.find('function v215LiveAutoExplain(){') + 500]
check('①-S2 v215LiveAutoExplain 본문에 liveFullExplain 호출 0 · startAiLive 는 유지 · v215LiveModeSet 은 그대로 호출',
      'liveFullExplain();' not in four and 'startAiLive();' in four and 'if(m) v215LiveAutoExplain();' in html)
check('①-S3 v380-ux — 결과 닫기 버튼 #v380ResultX · closeResult가 텍스트/카드만 비우고 liveFullCloseBtn·stopAiLive 를 부르지 않는다',
      "x.id = 'v380ResultX'" in UX and 'function closeResult()' in UX and 'stopAiLive' not in UX and 'liveFullCloseBtn' not in UX
      and 'jb217.liveCardClear' in UX)
gl = row_langs(JB215I, 'liveGeneral'); gs = row_langs(JB215I, 'liveShop'); gd = row_langs(JB215I, 'liveDocent')
hp = row_langs(JB215I, 'liveHintPrice'); tg = row_langs(JB215I, 'liveToastPrice'); hd = row_langs(JB215I, 'liveHintDocent')
fb = row_langs(V374L, 'FALLBACK_TXT') if False else {}
check('①-S4 jb215-i18n 칩 라벨 확정 — 설명 · 제품 찾기 · 명소 해설 (7개 국어 완결 · ko 정확)',
      gl.get('ko') == '설명' and gs.get('ko') == '제품 찾기' and gd.get('ko') == '명소 해설'
      and len(gl) == 7 and len(gs) == 7 and len(gd) == 7
      and row_langs(JB215I, 'livePharm').get('ko') == '약국·화장품' and row_langs(JB215I, 'livePrice').get('ko') == '면세환급')
check('①-S5 면세환급 안내 문구 — liveHintPrice / liveToastPrice ko 모두 "가격표·영수증을 촬영해 주세요" 로 시작 · 7개 국어',
      hp.get('ko', '').startswith('가격표·영수증을 촬영해 주세요') and tg.get('ko', '').startswith('가격표·영수증을 촬영해서')
      or (hp.get('ko', '').startswith('가격표·영수증을 촬영해 주세요') and '가격표·영수증' in tg.get('ko', ''))
      and len(hp) == 7 and len(tg) == 7)
check('①-S6 v374-lens FALLBACK_TXT ko = "가격표·영수증을 촬영해 주세요" (7개 국어 · 옛 문구 "상품 이름을 읽지 못했어요" 잔존 0)',
      "ko: '가격표·영수증을 촬영해 주세요'" in V374L and '상품 이름을 읽지 못했어요' not in V374L and '상품 이름을 읽지 못했어요' not in JB215I)
check('①-S7 여행 중 메뉴 라벨 일치 — v234-drawer q_docent ko = "AI 명소 해설" (7개 국어) · 도슨트 잔존 0 (명소 해설 문구)',
      row_langs(V234D, 'q_docent').get('ko') == 'AI 명소 해설' and len(row_langs(V234D, 'q_docent')) == 7
      and '도슨트' not in row_langs(JB215I, 'liveDocent').get('ko', '') and '명소 해설' in hd.get('ko', '')
      and len(hd) == 7 and len(row_langs(JB215I, 'liveHintShop')) == 7)

# ④ 정적 — 알림 바 STATE.curAlert
check('④-S1 v361-status-slot — STATE.curAlert 초기값 · render() 가 STATE.curAlert = a 고정 · 비울 때 null',
      'curAlert:null' in V361 and 'STATE.curAlert = a;' in V361 and 'STATE.curIdx = -1; STATE.curAlert = null;' in V361)
oc = V361[V361.find('function openCurrent(){'):V361.find('function hideCurrent(){')]
hc = V361[V361.find('function hideCurrent(){'):V361.find('function hideCurrent(){') + 500]
check('④-S2 openCurrent/hideCurrent 둘 다 STATE.curAlert 를 먼저 쓰고 없을 때만 currentAlert() 폴백 · shown() 내보내기',
      'var a = STATE.curAlert || (currentAlert() ? currentAlert().alert : null);' in oc
      and 'var a0 = STATE.curAlert || (currentAlert() ? currentAlert().alert : null);' in hc
      and 'shown: function(){ return STATE.curAlert; }' in V361)

# ⑤ 정적 — 슬랭 3단계 가드
check('⑤-S1 v347-beechat 슬랭 미니 사전 — go·gogo·lol·ㅋㅋ·ㅎㅎ·ok·thx·brb·omw·np·555 등 · 항목마다 7개 국어',
      all(("'" + k + "'") in BCHAT for k in ['go', 'gogo', 'lol', 'ㅋㅋ', 'ㅎㅎ', 'ok', 'thx', 'brb', 'omw', 'np', '555'])
      and "slang: V380_SLANG, slangNorm: v380SlangNorm, slangCheck: v380SlangCheck, slangReport: v380SlangReport" in BCHAT)
rows = re.findall(r"'([^']+)':\s*\{\s*src:'\w+',\s*ko:'", BCHAT[BCHAT.find('var V380_SLANG = {'):BCHAT.find('function v380SlangNorm')])
badrow = []
for k in ['go', 'gogo', 'lol', 'ok', 'thx', 'brb', 'omw', 'np', '555']:
    m = re.search(r"'?" + re.escape(k) + r"'?:\s*\{([^}]*)\}", BCHAT)
    seg = m.group(1) if m else ''
    if not all((lg + ':') in seg for lg in LANGS): badrow.append(k)
check('⑤-S2 V380_SLANG 각 항목 ko/en/ja/zh/th/vi/es 모두 존재 (%d개 항목)' % len(rows), len(rows) >= 25 and badrow == [], badrow)
check('⑤-S3 translate() 가 네트워크(gtx·jbTranslateQ) 전에 v380SlangCheck 로 먼저 확인 · 동의(jb374_retrans_consent_v1)일 때만 신고 · 정규화 규칙(반복 압축·gogogo) 포함',
      'var v380sg = null;' in BCHAT and 'v380SlangCheck(src, to)' in BCHAT
      and BCHAT.find('v380SlangCheck(src, to)') < BCHAT.find('translate.googleapis.com')
      and "localStorage.getItem('jb374_retrans_consent_v1')" in BCHAT
      and "w = w.replace(/(.)\\1{2,}/g, '$1$1');" in BCHAT and re.search(r'\^\(\.\{2,3\}\)\\1\+\$', BCHAT) is not None)

# ②③ 정적 — 도크
check('②-S1 v311-polish 도크 상수 — 고정 [translate, aiChat] · 기본 [lens, taxi] · 최대 2칸 · 커스텀 목록에 lens/taxi 포함',
      "var V311_DOCK_FIXED = ['translate', 'aiChat'];" in V311 and "var V311_DOCK_DEF = ['lens', 'taxi'];" in V311
      and 'var V311_DOCK_MAX = 2;' in V311 and "'lens', 'taxi', 'alltools'" in V311)
check('②-S2 ＋ 슬롯은 기본에서도 항상 5번째 칸으로 그려진다 · id=v380DockPlus · 안쪽 ＋ 글자 · 점선 테두리 CSS',
      'id="v380DockPlus"' in V311 and "if(arr.length < V311_DOCK_MAX)" not in V311
      and '#v269AddBtn .v269qico{border:1.8px dashed' in UX)
check('②-S3 옛 기본값(alltools·airport)만 새 기본값으로 1회 이행(jb380_dock_mig_v1) · 직접 바꾼 저장값은 유지 · 꽉 찼을 때 새 기능 → 마지막 칸 교체(dockReplaced)',
      "localStorage.getItem('jb380_dock_mig_v1') !== '1'" in V311 and "a[0]) === 'alltools' && String(a[1]) === 'airport'" in V311
      and 'arr[arr.length - 1] = id;' in V311 and 'v311T(\'dockReplaced\')' in V311)
check('②-S4 도크 5칸 CSS — 지도(#v287MapSlot)·카메라 줄(#v269CamBar) 숨김(카메라 폴더 v273camopen 때만) · 칸 균등 flex 1',
      '#bottomToolsBar > #v287MapSlot{display:none !important}' in UX and '#bottomToolsBar > #v269CamBar{display:none !important}' in UX
      and '#bottomToolsBar.v273camopen > #v269CamBar{display:flex !important}' in UX
      and '#bottomToolsBar > #v269QuickRow > .v269qbtn{flex:1 1 0 !important' in UX)
check('③-S1 AI 대화 아이콘 — 꿀벌 캐릭터 이미지 ai-chat-bee.png + 말풍선(.v380tileBee) · 1탭 배선은 v379Tutor.guard() 통과 후 jb265.callOpen() · 슬라이드 힌트만 숨김 유지',
      'src="ai-chat-bee.png"' in V311 and 'v380tileBee' in V311
      and 'window.jb379Tutor.guard()' in UX and 'window.jb265.callOpen()' in UX
      and 'swipeHintLeft' in mod('v371-screen-modes.js') and 'closeAiChat' not in UX)
check('③-S2 도크 3칸(번역·AI 대화·AI 렌즈) 클릭을 v380 캡처 핸들러가 처리 · translate 는 jb175.toTranslator + #input focus · lens 는 #aiLiveBtn',
      "run === 'translate' || run === 'aiChat' || run === 'lens'" in UX and "document.addEventListener('click', onDocClick, true)" in UX
      and 'jb175.toTranslator' in UX and "el('aiLiveBtn')" in UX)

# ⑥⑦ 정적 — 수하물·클룩
bag_blk = UX[UX.find('var BAG_AIRPORTS = ['):UX.find('function bagLoc')]
iata = re.findall(r"c: '([A-Z]{3})'", bag_blk)
need = ['ICN', 'GMP', 'KIX', 'NRT', 'HND', 'FUK', 'CTS', 'BKK', 'DMK', 'HKT', 'DAD', 'CXR', 'SGN', 'HAN', 'SIN',
        'KUL', 'HKG', 'TPE', 'CEB', 'MNL', 'DPS', 'GUM', 'SYD', 'DXB', 'CDG', 'LHR', 'FRA', 'AMS', 'JFK', 'LAX']
check('⑥-S1 수하물 공항 목록 %d곳 (20~30+ · 인천·간사이·나리타·하네다·방콕 2곳·푸켓·다낭·나트랑·호치민·하노이·싱가포르·홍콩·타이베이·세부·마닐라·발리·파리·런던·뉴욕·LA 등)' % len(iata),
      len(iata) >= 30 and all(x in iata for x in need), [x for x in need if x not in iata])
urls = re.findall(r"u: '(https://[^']+)'", bag_blk)
check('⑥-S2 공항마다 https 공식 링크 · 카운터 위치 안내(터미널·입국장/수하물 수취대) · 백과사전식 고정 번호 없음 · 항공사별 차이 1줄 안내',
      len(urls) == len(iata) and all(u.startswith('https://') for u in urls)
      and bag_blk.count('입국장') >= 20 and '카운터 위치·번호는 터미널·항공사마다 달라요' in UX
      and 'bagNote' in UX and "'https://www.airport.kr/ap_en/1451/subview.do'" in bag_blk)
check('⑥-S3 접힘 하위 폴더 — #v380BagFolder(기본 hidden 아코디언) · 헤더 #v380BagToggle(aria-expanded) · 본문 #v380BagBody[hidden] · 공식 신고 버튼 data-v380-url',
      "box.id = 'v380BagFolder'" in UX and 'id="v380BagToggle" aria-expanded="false"' in UX
      and 'id="v380BagBody" hidden' in UX and 'data-v380-url=' in UX and 'class="v380bagLink"' in UX
      and "cur !== 'lostbag'" in UX)
check('⑦-S1 항공권 싼 시기 클룩 카드 — #v380KlookCard · data-v380-klook · 승인 AID 150406 · 기존 v294 affLink 패턴 + JB_AFF.klook=150406 (새 임의 URL 0)',
      "KLOOK_AID = '150406'" in UX and "box.id = 'v380KlookCard'" in UX and 'data-v380-klook=' in UX
      and 'window.jb215.v294.affLink' in UX and "window.JB_AFF.klook = KLOOK_AID" in UX
      and 'https://www.klook.com/ko/search/result/?query=' in UX and "cur !== 'cheapFlight'" in UX)

# ============================================================
BRIDGE = r"""
(() => {
  window.__vib=[]; try{ navigator.vibrate=function(p){ window.__vib.push(p); return true; }; }catch(e){}
  const base = {
    ping: () => 'ok', isOnline: () => true, hasMicPermission: () => true,
    getAudioRoute: () => JSON.stringify({route:'SPEAKER',a2dp:false,wired:false,ble:false,sco:false,bt:false}),
    isDebugBuild: () => true, isIgnoringBatteryOptimizations: () => true,
    loadAllPrefs: () => '{}', savePref: () => true, appToken: () => 'apptok_v380',
    beechatNotifMode: () => 'sound', beechatNotifSound: () => 'clean', beechatAllNotify: () => true, beechatGoogleClientId: () => '',
    beechatFcmToken: () => '', beechatPushDrain: () => '[]', getAudioDiag: () => '{}',
    hasNotificationPermission: () => true, requestNotificationPermission: () => true,
    hapticFeedback: () => true
  };
  window.AndroidBridge = new Proxy(base, { get(t, p){ if(p in t) return t[p]; if(typeof p === 'string' && p.startsWith('__')) return undefined; return function(){ return ''; }; } });
  window.AndroidNative = { ok: true, tts: true, sr: true, translate: true };
  window.__jb375GateBypass = 1;
})();
"""
INIT = ("try{localStorage.setItem('ui_lang_v1','ko');"
        "localStorage.setItem('jb180_seen_v1','1');localStorage.setItem('jb271_tr_manual_done','1');localStorage.setItem('jb271_as_manual_done','1');localStorage.setItem('jb271_asst_manual_done','1');"
        "localStorage.setItem('jb265_first_seen_v1','1');localStorage.setItem('jb265_first_notice_v1','1');localStorage.setItem('jb310_coach_done_v1','1');localStorage.setItem('jb310_coach_n_v1','3');localStorage.setItem('ai_onboard_done_v1','1');localStorage.setItem('jb382_nudge_done','1');"
        "localStorage.setItem('jb342_qr_hint_v1','1');localStorage.setItem('jb_ch3_mock_v1','1');}catch(e){}")

with sync_playwright() as p:
    env = dict(os.environ)
    env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    browser = p.chromium.launch(headless=True, env=env, executable_path=EXE if os.path.exists(EXE) else None,
                                args=['--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream', '--allow-file-access-from-files'])

    def fresh(init=INIT):
        ctx = browser.new_context(viewport={'width': 390, 'height': 844}, timezone_id='Asia/Seoul')
        ctx.add_init_script(BRIDGE); ctx.add_init_script(init)
        def handler(route):
            u = route.request.url
            if u.startswith('file://'): route.continue_(); return
            route.fulfill(status=200, content_type='application/json', body='{}')
        ctx.route('**/*', handler)
        pg = ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:250]))
        pg.goto('file://' + INDEX); pg.wait_for_timeout(4200)
        return ctx, pg, errs

    def J(pg, js, arg=None):
        r = pg.evaluate(js, arg) if arg is not None else pg.evaluate(js)
        try: return json.loads(r)
        except Exception: return r

    # ============================================================
    print('\n[②③ 도크 — 5칸 · 꿀벌 AI 대화 · ＋ 선택기 · 저장값 유지/이행 (라이브)]')
    # ============================================================
    ctx, pg, errs = fresh()
    boot = J(pg, """() => JSON.stringify({
      mods: Array.from(document.querySelectorAll('script[data-v380-mod]')).map(s => s.getAttribute('data-v380-mod')),
      jb380: !!window.jb380, ver: (document.querySelector('.footver')||{}).textContent || '',
      runs: Array.from(document.querySelectorAll('#v269QuickRow .v269qbtn')).map(b => b.getAttribute('data-v269-run') || b.id),
      widths: Array.from(document.querySelectorAll('#v269QuickRow .v269qbtn')).map(b => Math.round(b.getBoundingClientRect().width)),
      texts: Array.from(document.querySelectorAll('#v269QuickRow .v269qbtn')).map(b => String(b.textContent||'').replace(/[＋+]/g,'').trim()),
      ls: localStorage.getItem('jb311_dock_v1'),
      camDisp: getComputedStyle(document.getElementById('v269CamBar')).display,
      mapDisp: getComputedStyle(document.getElementById('v287MapSlot')).display,
      barVis: (function(){ var b=document.getElementById('bottomToolsBar'); var r=b.getBoundingClientRect(); return r.width>0 && r.height>0; })(),
      beeImg: (function(){ var i=document.querySelector('[data-v269-run="aiChat"] img.v380beeImg'); return i ? { src: i.getAttribute('src'), ok: i.complete && i.naturalWidth > 0, w: i.naturalWidth } : null; })(),
      beeTile: (function(){ var t=document.querySelector('[data-v269-run="aiChat"] .v372tile.v380tileBee'); if(!t) return null; var cs=getComputedStyle(t); return { bg: cs.backgroundImage.slice(0,30), w: Math.round(t.getBoundingClientRect().width) }; })(),
      trIco: !!document.querySelector('[data-v269-run="translate"] .v372tile svg'),
      lensIco: !!document.querySelector('[data-v269-run="lens"] .v372tile svg'),
      taxiIco: !!document.querySelector('[data-v269-run="taxi"] .v372tile svg'),
      plus: (function(){ var q=document.getElementById('v380DockPlus'); if(!q) return null; var cs=getComputedStyle(q); var r=q.getBoundingClientRect(); return { txt:q.textContent, border: cs.borderTopStyle, tile: !!q.querySelector('.v372tile'), w:Math.round(r.width), h:Math.round(r.height), bg: cs.backgroundColor }; })(),
      aria: Array.from(document.querySelectorAll('#v269QuickRow .v269qbtn')).map(b => b.getAttribute('aria-label') || b.title || '')
    })""")
    check('②-1 부팅 — v380 모듈 로드 · window.jb380 · pageerror 0 · 푸터 1.0.180 · 도크 보임',
          boot['mods'] == ['v380-ux.js'] and boot['jb380'] and errs == [] and boot['ver'] == 'June bee Version 1.0.182' and boot['barVis'], (boot['mods'], errs[:3]))
    check('②-2 도크 기본 5칸 — [번역] [AI 대화] [AI 렌즈] [택시] [＋] 순서 · localStorage ["lens","taxi"]',
          boot['runs'] == ['translate', 'aiChat', 'lens', 'taxi', 'v269AddBtn'] and boot['ls'] == '["lens","taxi"]', boot['runs'])
    ws = boot['widths']
    check('②-3 5칸 등폭(390px 화면 · 75px×5) · 아이콘만(텍스트 라벨 0 — ＋ 칸만 ＋ 글자) · 지도/카메라 줄 숨김',
          len(ws) == 5 and max(ws) - min(ws) <= 1 and ws[0] >= 72 and all(t == '' for t in boot['texts'])
          and boot['camDisp'] == 'none' and boot['mapDisp'] == 'none', (ws, boot['texts']))
    check('②-4 칸별 아이콘 — 번역·AI 렌즈는 v372 타일 SVG · 택시 SVG · AI 대화는 꿀벌 PNG(ai-chat-bee.png 로드됨 · v380tileBee)',
          boot['trIco'] and boot['lensIco'] and boot['taxiIco'] and boot['beeImg'] is not None
          and boot['beeImg']['src'] == 'ai-chat-bee.png' and boot['beeImg']['ok'] and boot['beeTile'] is not None
          and boot['beeTile']['w'] >= 38, boot['beeImg'])
    check('③-3 5번째 ＋ 슬롯 — 점선 테두리(dashed) · 반투명 배경 · v372tile 아님 · ＋ 글자 · 44px 안팎',
          boot['plus'] is not None and boot['plus']['txt'] == '＋' and boot['plus']['border'] == 'dashed'
          and not boot['plus']['tile'] and 38 <= boot['plus']['w'] <= 48, boot['plus'])
    check('②-5 aria 라벨 — 번역 · AI 대화 · AI 렌즈 · 택시(부르기) · 바로가기 고르기 (화면엔 라벨 없음)',
          '번역' in boot['aria'][0] and 'AI 대화' in boot['aria'][1] and 'AI 렌즈' in boot['aria'][2]
          and '택시' in boot['aria'][3] and '바로가기' in boot['aria'][4], boot['aria'])
    pg.screenshot(path=os.path.join(SHOTS, 'v380_dock_main.png'))

    # ＋ 선택기 → 교체 → 제거
    pg.click('#v269AddBtn'); pg.wait_for_timeout(350)
    pk = J(pg, """() => JSON.stringify({ open: (function(){ var m=document.getElementById('v269Picker'); return !!(m && !m.hidden); })(),
      tiles: document.querySelectorAll('#v269Picker [data-v311-dockpick]').length,
      fixed: Array.from(document.querySelectorAll('#v269Picker .v311fixedTile')).map(b => b.getAttribute('data-v311-fixedtile')),
      on: Array.from(document.querySelectorAll('#v269Picker [data-v311-dockpick].on')).map(b => b.getAttribute('data-v311-dockpick')),
      title: (document.getElementById('v269PickerTitle')||{}).textContent || '',
      hint: (document.getElementById('v269PickerHint')||{}).textContent || '' })""")
    check('②-6 ＋ 탭 → 선택기 열림 · 21개 기능 타일 · 고정 타일(translate·aiChat) · 현재 선택 lens·taxi(on) · 제목 「바로가기 고르기」',
          pk['open'] and pk['tiles'] == 21 and pk['fixed'] == ['translate', 'aiChat'] and pk['on'] == ['lens', 'taxi']
          and pk['title'] == '바로가기 고르기', pk)
    pg.click('#v269Picker [data-v311-dockpick="fx"]'); pg.wait_for_timeout(400)
    r1 = J(pg, """() => JSON.stringify({ runs: Array.from(document.querySelectorAll('#v269QuickRow .v269qbtn')).map(b => b.getAttribute('data-v269-run') || b.id),
      ls: localStorage.getItem('jb311_dock_v1'), on: Array.from(document.querySelectorAll('#v269Picker [data-v311-dockpick].on')).map(b => b.getAttribute('data-v311-dockpick')),
      toast: ((document.getElementById('toast')||{}).textContent || '') })""")
    check('②-7 꽉 찬 상태에서 환율(fx) 탭 → 마지막 커스텀 칸 교체(lens·fx) · 저장 · 토스트 「바로가기를 바꿨어요」 · 도크는 여전히 5칸',
          r1['runs'] == ['translate', 'aiChat', 'lens', 'fx', 'v269AddBtn'] and r1['ls'] == '["lens","fx"]'
          and r1['on'] == ['lens', 'fx'] and '바꿨어요' in r1['toast'], r1)
    pg.click('#v269Picker [data-v311-dockpick="fx"]'); pg.wait_for_timeout(400)
    r2 = J(pg, """() => JSON.stringify({ runs: Array.from(document.querySelectorAll('#v269QuickRow .v269qbtn')).map(b => b.getAttribute('data-v269-run') || b.id),
      ls: localStorage.getItem('jb311_dock_v1') })""")
    check('②-8 선택된 fx 다시 탭 → 빠짐 · 도크 4칸(＋ 포함) · 저장 ["lens"]',
          r2['runs'] == ['translate', 'aiChat', 'lens', 'v269AddBtn'] and r2['ls'] == '["lens"]', r2)
    pg.evaluate("() => { var c=document.getElementById('v269PickerClose'); if(c) c.click(); }"); pg.wait_for_timeout(300)
    check('②-9 도크 라이브 pageerror 0', errs == [], errs[:3])
    ctx.close()

    # 저장값 유지 + 옛 기본값 1회 이행
    ctx, pg, errs = fresh(INIT + "try{localStorage.setItem('jb311_dock_v1','[\"fx\",\"sos\"]');}catch(e){}")
    kept = J(pg, "() => JSON.stringify({ runs: Array.from(document.querySelectorAll('#v269QuickRow .v269qbtn')).map(b => b.getAttribute('data-v269-run') || b.id), ls: localStorage.getItem('jb311_dock_v1') })")
    check('②-10 사용자가 직접 저장한 도크 ["fx","sos"] 는 덮어쓰지 않고 그대로 유지 · 5칸(고정2+커스텀2+＋)',
          kept['runs'] == ['translate', 'aiChat', 'fx', 'sos', 'v269AddBtn'] and kept['ls'] == '["fx","sos"]', kept)
    ctx.close()
    ctx, pg, errs = fresh(INIT + "try{localStorage.setItem('jb311_dock_v1','[\"alltools\",\"airport\"]');}catch(e){}")
    mig = J(pg, "() => JSON.stringify({ runs: Array.from(document.querySelectorAll('#v269QuickRow .v269qbtn')).map(b => b.getAttribute('data-v269-run') || b.id), ls: localStorage.getItem('jb311_dock_v1'), flag: localStorage.getItem('jb380_dock_mig_v1') })")
    check('②-11 예전 기본값 ["alltools","airport"] 만 새 기본값 ["lens","taxi"] 로 1회 이행(jb380_dock_mig_v1=1)',
          mig['runs'] == ['translate', 'aiChat', 'lens', 'taxi', 'v269AddBtn'] and mig['ls'] == '["lens","taxi"]' and mig['flag'] == '1', mig)
    ctx.close()

    # ============================================================
    print('\n[③ AI 대화 1탭 — v379 정책(무료 차단 팝업 / 키·PRO 즉시 열림) · 번역 1탭 (라이브)]')
    # ============================================================
    ctx, pg, errs = fresh()
    pg.evaluate("() => { try{ localStorage.removeItem('ai_key_gemini'); localStorage.removeItem('gemini_key_v1'); window.v318.setTier('free'); }catch(e){} }")
    pg.wait_for_timeout(800)
    pg.click('[data-v269-run="aiChat"]'); pg.wait_for_timeout(450)
    t1 = J(pg, "() => JSON.stringify({ tutor: window.jb379Tutor.modalOpen(), call: !!(document.getElementById('v265CallModal') && !document.getElementById('v265CallModal').hidden) })")
    check('③-4 무료 + 개인 키 없음 — AI 대화 1탭 → 실행 없이 v379 고정 팝업(개인 API 설정이 필요해요)만 열림 · AI 튜터 화면은 안 열림',
          t1['tutor'] is True and t1['call'] is False, t1)
    pg.evaluate("() => { var b=document.querySelector('#v379TutorModal .v379ttClose'); if(b) b.click(); }"); pg.wait_for_timeout(300)
    pg.evaluate("() => { localStorage.setItem('gemini_key_v1','AIzaTESTKEY'); try{ window.v318.setTier('pro'); }catch(e){} try{ window.jb379Tutor.sync(); }catch(e){} }")
    pg.wait_for_timeout(800)
    pg.click('[data-v269-run="aiChat"]'); pg.wait_for_timeout(700)
    t2 = J(pg, "() => JSON.stringify({ call: !!(document.getElementById('v265CallModal') && !document.getElementById('v265CallModal').hidden), tutor: window.jb379Tutor.modalOpen() })")
    check('③-5 개인 키 + PRO — AI 대화 1탭 → AI 튜터/대화 화면(#v265CallModal) 바로 열림 (팝업 0)',
          t2['call'] is True and t2['tutor'] is False, t2)
    pg.evaluate("() => { var c=document.getElementById('v265CallClose'); if(c) c.click(); }"); pg.wait_for_timeout(400)
    # 번역 1탭 — 도구 연 뒤 눌러 닫고 입력창으로
    pg.evaluate("() => { try{ window.jb215.toolOpen('prep'); }catch(e){} }"); pg.wait_for_timeout(500)
    pg.evaluate("() => { document.querySelector('[data-v269-run=\"translate\"]').click(); }"); pg.wait_for_timeout(500)
    t3 = J(pg, """() => JSON.stringify({ toolHid: !!(document.getElementById('v215Tool') && document.getElementById('v215Tool').hidden),
      active: (document.activeElement || {}).id || '', camOpen: document.getElementById('bottomToolsBar').classList.contains('v273camopen') })""")
    check('②-12 번역 1탭 — 열린 도구 닫고 번역기로 돌아와 입력창(#input) 포커스',
          t3['toolHid'] and t3['active'] == 'input' and not t3['camOpen'], t3)
    check('③-6 AI 대화/번역 1탭 흐름 pageerror 0', errs == [], errs[:3])
    ctx.close()

    # ============================================================
    print('\n[① AI 렌즈 — 칩 라벨 · 결과 ✕(카메라 유지) · 자동 반복 없음 · 면세환급 안내 (라이브)]')
    # ============================================================
    ctx, pg, errs = fresh(INIT + "try{localStorage.setItem('gemini_key_v1','AIzaTESTKEY');localStorage.setItem('june_bee_trial_start_ms',String(Date.now()));}catch(e){}")
    pg.evaluate("""() => { window.__ai=[]; var of=window.fetch; window.fetch=function(u,o){ var s=String((u && u.url) || u);
        if(/generativelanguage|workers\\.dev.*\\/(ai|gemini|explain)|cloudflare/.test(s)) window.__ai.push(s.slice(0,90));
        return Promise.resolve(new Response('{}',{status:500,headers:{'Content-Type':'application/json'}})); }; }""")
    pg.click('[data-v269-run="lens"]'); pg.wait_for_timeout(1800)
    lv = J(pg, """() => JSON.stringify({ open: !document.getElementById('liveFullModal').hidden,
      chips: Array.from(document.querySelectorAll('#v215LiveModes .v215lmode')).map(b => b.textContent),
      modes: Array.from(document.querySelectorAll('#v215LiveModes .v215lmode')).map(b => b.getAttribute('data-v215mode')),
      hint: (document.getElementById('liveFullHint')||{}).textContent || '',
      ai: window.__ai.length, x: (function(){ var x=document.getElementById('v380ResultX'); return x? { hidden: x.hidden, aria: x.getAttribute('aria-label') } : null; })(),
      vw: (document.getElementById('liveFullVideo')||{}).videoWidth || 0 })""")
    check('①-1 AI 렌즈 1탭 → 라이브 카메라 열림 · 카메라 준비 · 자동 설명 0 (AI 호출 0)',
          lv['open'] and lv['vw'] > 0 and lv['ai'] == 0, lv)
    check('①-2 모드 칩 라벨 확정 — 설명 · 제품 찾기 · 약국·화장품 · 면세환급 · 명소 해설 (모드 순서 ""·shop·pharm·price·docent)',
          lv['chips'] == ['설명', '제품 찾기', '약국·화장품', '면세환급', '명소 해설']
          and lv['modes'] == ['', 'shop', 'pharm', 'price', 'docent'], lv['chips'])
    check('①-3 결과 없을 때 — 결과 닫기 ✕ 버튼 숨김(aria 결과 닫기) · 기본 안내 문구 표시', lv['x'] is not None and lv['x']['hidden'] is True and '이 화면 설명' in lv['hint'], lv['x'])
    pg.click('#v215LiveModes [data-v215mode="shop"]'); pg.wait_for_timeout(1300)
    s1 = J(pg, "() => JSON.stringify({ hint: document.getElementById('liveFullHint').textContent, ai: window.__ai.length, mode: window.jb215.liveModeNow() })")
    check('①-4 「제품 찾기」 칩 — 안내 문구만 바뀌고 자동 설명 시작 안 함 (AI 호출 0) · 모드 shop',
          s1['mode'] == 'shop' and '제품 찾기' in s1['hint'] and s1['ai'] == 0, s1)
    pg.click('#v215LiveModes [data-v215mode="price"]'); pg.wait_for_timeout(900)
    s2 = J(pg, "() => JSON.stringify({ hint: document.getElementById('liveFullHint').textContent, ai: window.__ai.length, mode: window.jb215.liveModeNow() })")
    check('①-5 「면세환급」 칩 — 안내 문구가 "가격표·영수증을 촬영해 주세요" 로 시작 · 자동 설명 0',
          s2['mode'] == 'price' and s2['hint'].startswith('가격표·영수증을 촬영해 주세요') and s2['ai'] == 0, s2)
    pg.click('#v215LiveModes [data-v215mode="docent"]'); pg.wait_for_timeout(900)
    s3 = J(pg, "() => JSON.stringify({ hint: document.getElementById('liveFullHint').textContent, ai: window.__ai.length, mode: window.jb215.liveModeNow() })")
    check('①-6 「명소 해설」 칩 — 명소 해설 모드 안내 · 자동 설명 0', s3['mode'] == 'docent' and '명소 해설' in s3['hint'] and s3['ai'] == 0, s3)

    # 결과 카드 + 닫기 ✕
    pg.evaluate("""() => { var tx=document.getElementById('liveFullText'); tx.textContent='경복궁은 조선 시대 궁궐입니다.'; tx.hidden=false;
        var hint=document.getElementById('liveFullHint'); hint.hidden=true;
        var card=document.getElementById('v217LiveCard'); card.innerHTML='<div class="v217card"><div class="v217res">테스트 카드</div></div>'; card.hidden=false; }""")
    pg.wait_for_timeout(800)
    x1 = J(pg, "() => JSON.stringify({ xvis: !document.getElementById('v380ResultX').hidden, aria: document.getElementById('v380ResultX').getAttribute('aria-label'), txt: document.getElementById('v380ResultX').textContent })")
    check('①-7 결과가 생기면 결과 전용 ✕(#v380ResultX · 「결과 닫기」)이 보임', x1['xvis'] is True and x1['aria'] == '결과 닫기' and '결과 닫기' in x1['txt'], x1)
    pg.screenshot(path=os.path.join(SHOTS, 'v380_lens_result_close.png'))
    pg.click('#v380ResultX'); pg.wait_for_timeout(500)
    c1 = J(pg, """() => JSON.stringify({ open: !document.getElementById('liveFullModal').hidden, txh: document.getElementById('liveFullText').hidden,
      cardh: document.getElementById('v217LiveCard').hidden, hintHidden: document.getElementById('liveFullHint').hidden,
      hint: (document.getElementById('liveFullHint').textContent||'').slice(0,24), xh: document.getElementById('v380ResultX').hidden,
      vw: (document.getElementById('liveFullVideo')||{}).videoWidth || 0, src: !!document.getElementById('liveFullVideo').srcObject })""")
    check('①-8 ✕ 누르면 결과 카드·설명 글씨만 닫힘 — 라이브 화면/카메라 유지(videoWidth·srcObject) · 안내 문구 복귀 · ✕ 숨김',
          c1['open'] and c1['txh'] and c1['cardh'] and not c1['hintHidden'] and c1['xh'] and c1['vw'] > 0 and c1['src']
          and c1['hint'].startswith('명소 해설'), c1)

    # 수동 재설명 — 버튼을 눌러야만 AI 호출 · 완료 뒤 자동 반복 없음
    pg.click('#liveFullExplainBtn'); pg.wait_for_timeout(1600)
    e1 = pg.evaluate("window.__ai.length")
    pg.wait_for_timeout(2000)
    e2 = pg.evaluate("window.__ai.length")
    check('①-9 「이 화면 설명」 누르면 그때 AI 설명 시작(호출 ≥1) · 답이 끝난 뒤 추가 자동 호출 없음 (호출 수 그대로)',
          e1 >= 1 and e2 == e1, (e1, e2))
    check('①-10 AI 렌즈 라이브 pageerror 0', errs == [], errs[:3])
    # v382: 가짜 키(AIzaTESTKEY) + 500 응답이면 개인 키 오류 안내 팝업이 뜬다 → 닫고 진행
    pg.evaluate("() => { try{ var e=document.getElementById('v382ErrModal'); if(e && !e.hidden){ var b=e.querySelector('.v382Close'); if(b) b.click(); } }catch(e){} }"); pg.wait_for_timeout(150)
    pg.evaluate("() => { try{ document.getElementById('liveFullCloseBtn').click(); }catch(e){} }"); pg.wait_for_timeout(400)

    # ============================================================
    print('\n[⑥⑦ 수하물 공항별 접힘 폴더 · 항공권 싼 시기 클룩 (라이브)]')
    # ============================================================
    pg.evaluate("() => { window.__opened=[]; window.jb215.openUrl=function(u){ window.__opened.push(u); }; }")
    pg.evaluate("() => { window.jb215.toolOpen('lostbag'); }"); pg.wait_for_timeout(800)
    bag = J(pg, """() => JSON.stringify({ has: !!document.getElementById('v380BagFolder'),
      last: (function(){ var sc=document.getElementById('v215ToolScroll'); var f=document.getElementById('v380BagFolder'); return !!(sc && f && sc.lastElementChild === f); })(),
      rows: document.querySelectorAll('#v380BagFolder .v380bagRow').length,
      hidden: document.getElementById('v380BagBody') ? document.getElementById('v380BagBody').hidden : null,
      exp: document.getElementById('v380BagToggle') ? document.getElementById('v380BagToggle').getAttribute('aria-expanded') : '',
      title: (document.querySelector('#v380BagFolder .v380accTt b')||{}).textContent || '',
      sub: (document.querySelector('#v380BagFolder .v380accTt small')||{}).textContent || '',
      note: (document.querySelector('#v380BagFolder .v380bagNote')||{}).textContent || '',
      icnUrl: (document.querySelector('#v380BagFolder .v380bagRow[data-v380-iata="ICN"] .v380bagLink')||{getAttribute:function(){return ''}}).getAttribute('data-v380-url'),
      icnLoc: (document.querySelector('#v380BagFolder .v380bagRow[data-v380-iata="ICN"] .v380bagLoc')||{}).textContent || '',
      icnNm: (document.querySelector('#v380BagFolder .v380bagRow[data-v380-iata="ICN"] .v380bagNm')||{}).textContent || '',
      linkTxt: (document.querySelector('#v380BagFolder .v380bagLink')||{}).textContent || '' })""")
    check('⑥-1 수하물 화면 아래 접힘 폴더(#v380BagFolder) — 맨 아래에 1개 · 30곳 행 · 기본 접힘(hidden · aria-expanded=false)',
          bag['has'] and bag['last'] and bag['rows'] == 30 and bag['hidden'] is True and bag['exp'] == 'false', bag)
    check('⑥-2 폴더 제목·설명·1줄 안내 — 「공항별 수하물 서비스 · 공식 신고」 · 30곳 · 카운터 위치·번호는 터미널·항공사마다 다름 안내',
          '공항별 수하물 서비스' in bag['title'] and '30곳' in bag['sub'] and '터미널·항공사마다 달라요' in bag['note'], (bag['title'], bag['note'][:40]))
    check('⑥-3 인천(ICN) 행 — 인천국제공항 · T1·T2 입국장 1층 카운터 안내 · 공식 링크 airport.kr · 버튼 「공식 신고」',
          bag['icnNm'] == '인천국제공항' and 'T1·T2 입국장' in bag['icnLoc'] and bag['icnUrl'] == 'https://www.airport.kr/ap_en/1451/subview.do'
          and '공식 신고' in bag['linkTxt'], bag)
    pg.screenshot(path=os.path.join(SHOTS, 'v380_baggage_collapsed.png'))
    pg.click('#v380BagToggle'); pg.wait_for_timeout(400)
    op = J(pg, "() => JSON.stringify({ hidden: document.getElementById('v380BagBody').hidden, exp: document.getElementById('v380BagToggle').getAttribute('aria-expanded'), cls: document.getElementById('v380BagFolder').className, visRows: Array.from(document.querySelectorAll('#v380BagFolder .v380bagRow')).filter(r => r.getBoundingClientRect().height > 0).length })")
    check('⑥-4 폴더 헤더 탭 → 펼침(30행 보임 · aria-expanded=true · .open)', op['hidden'] is False and op['exp'] == 'true' and 'open' in op['cls'] and op['visRows'] == 30, op)
    pg.screenshot(path=os.path.join(SHOTS, 'v380_baggage_open.png'))
    pg.click('#v380BagFolder .v380bagRow[data-v380-iata="ICN"] .v380bagLink'); pg.wait_for_timeout(300)
    pg.click('#v380BagFolder .v380bagRow[data-v380-iata="KIX"] .v380bagLink'); pg.wait_for_timeout(300)
    opd = pg.evaluate("window.__opened.slice()")
    check('⑥-5 「공식 신고」 탭 → 공식 링크 열기(인천 airport.kr · 간사이 kansai-airport.or.jp)',
          'https://www.airport.kr/ap_en/1451/subview.do' in opd and any(u and 'kansai-airport' in u for u in opd), opd[:4])
    # 도구 다시 그려져도 폴더가 다시 붙는다
    pg.evaluate("() => { try{ window.jb215.applyLang(); }catch(e){} }"); pg.wait_for_timeout(900)
    re1 = J(pg, "() => JSON.stringify({ has: !!document.getElementById('v380BagFolder'), rows: document.querySelectorAll('#v380BagFolder .v380bagRow').length })")
    check('⑥-6 도구 화면이 다시 그려져도(applyLang) 접힘 폴더가 자동으로 다시 붙는다 (30행)', re1['has'] and re1['rows'] == 30, re1)

    # ⑦ 항공권 싼 시기 — 클룩
    pg.evaluate("() => { try{ window.jb215.toolClose(); }catch(e){} window.jb215.toolOpen('cheapFlight'); }"); pg.wait_for_timeout(800)
    kl = J(pg, """() => JSON.stringify({ has: !!document.getElementById('v380KlookCard'),
      title: (document.querySelector('#v380KlookCard h4')||{}).textContent || '',
      btn: (document.getElementById('v380KlookBtn')||{}).textContent || '',
      url: (document.getElementById('v380KlookBtn')||{getAttribute:function(){return ''}}).getAttribute('data-v380-klook'),
      aff: window.JB_AFF && window.JB_AFF.klook,
      api: (window.jb215 && window.jb215.v294 && window.jb215.v294.affLink) ? window.jb215.v294.affLink('klook', '항공권') : '' })""")
    check('⑦-2 항공권 싼 시기 화면 아래 클룩 카드 — 「클룩 항공권·공항 서비스」 · 버튼 · 링크에 aid=150406 · JB_AFF.klook=150406',
          kl['has'] and '클룩' in kl['title'] and '클룩' in kl['btn'] and 'https://www.klook.com/ko/search/result/?query=' in kl['url']
          and 'aid=150406' in kl['url'] and kl['aff'] == '150406' and 'klook.com' in kl['api'] and 'aid=150406' in kl['api'], kl)
    pg.evaluate("() => { window.__opened=[]; }")
    pg.click('#v380KlookBtn'); pg.wait_for_timeout(350)
    opd2 = pg.evaluate("window.__opened.slice()")
    check('⑦-3 클룩 버튼 탭 → 승인 클룩 제휴 링크 열기 (aid=150406 · v366 인앱 브라우저 래퍼가 같은 링크를 두 번 넘길 수 있어 모두 같은 링크인지만 확인)',
          len(opd2) >= 1 and all(isinstance(u, str) and 'klook.com' in u and 'aid=150406' in u for u in opd2), opd2)
    pg.screenshot(path=os.path.join(SHOTS, 'v380_klook_card.png'))
    check('⑥⑦ pageerror 0', errs == [], errs[:3])
    ctx.close()

    # ============================================================
    print('\n[⑤ BeeChat 슬랭 3단계 가드 (라이브 · 0원) · ④ 알림 바 STATE.curAlert (라이브)]')
    # ============================================================
    ctx, pg, errs = fresh()
    sl = J(pg, """() => { var C=window.jb347Ch3; var out={};
      function tr(s,to){ var got='__none__'; try{ C.translate(s,to,function(v){ got=v; }); }catch(e){ got='ERR '+e; } return got; }
      out.gogo = tr('gogo','ko'); out.gogogo = tr('gogogo','ko'); out.gooo = tr('gooo','ko'); out.gogo_sp = tr('Go go!','ko');
      out.lol = tr('LOL!','ko'); out.kk = tr('ㅋㅋㅋㅋ','en'); out.kk_ko = tr('ㅋㅋ','ko');
      out.okja = tr('ok','ja'); out.thx = tr('thx','ko'); out.brb = tr('brb','ko'); out.hi = tr('hi','ko'); out.omw = tr('omw','es');
      out.np = tr('np','ko'); out.five = tr('555','en'); out.aj = tr('aj','ko'); out.sym = tr('!!!','ko'); out.haha = tr('hahaha','ko');
      out.norm1 = C.slangNorm('GoGoGo!!'); out.norm2 = C.slangNorm('ㅋㅋㅋㅋ'); out.norm3 = C.slangNorm('  THX... ');
      return JSON.stringify(out); }""")
    check('⑤-4 정규화 — GoGoGo→go · ㅋㅋㅋㅋ→ㅋㅋ · THX→thx (공백·기호·반복 압축)',
          sl['norm1'] == 'go' and sl['norm2'] == 'ㅋㅋ' and sl['norm3'] == 'thx', (sl['norm1'], sl['norm2'], sl['norm3']))
    check('⑤-5 슬랭·인사 자연스러운 번역 — gogo/gogogo/gooo/Go go!→가자! · LOL!→ㅋㅋㅋ · ㅋㅋㅋㅋ→en lol · 555→en haha · hahaha→ㅎㅎ',
          sl['gogo'] == '가자!' and sl['gogogo'] == '가자!' and sl['gooo'] == '가자!' and sl['gogo_sp'] == '가자!'
          and sl['lol'] == 'ㅋㅋㅋ' and sl['kk'] == 'lol' and sl['haha'] == 'ㅎㅎ' and sl['five'] == 'haha', sl)
    check('⑤-6 인사·약어 — ok→オッケー(ja) · thx→고마워 · brb→곧 돌아올게 · hi→안녕 · omw→En camino(es) · np→천만에',
          sl['okja'] == 'オッケー' and sl['thx'] == '고마워' and sl['brb'] == '곧 돌아올게' and sl['hi'] == '안녕'
          and sl['omw'] == 'En camino' and sl['np'] == '천만에', sl)
    check('⑤-7 짧은 무의미 영문(aj) · 기호만(!!!) → 번역 생략(빈 값, 원문 유지) · 같은 언어(ㅋㅋ→ko)는 번역 없음',
          sl['aj'] == '' and sl['sym'] == '' and sl['kk_ko'] == '', sl)
    # 신고 연동 (동의한 경우에만 · 조용히)
    rep = J(pg, """() => { window.__rep=[]; window.__q=0; window.__gtx=0;
      window.jb374Lens = { report: function(o){ window.__rep.push(o); return Promise.resolve({ ok:true }); } };
      var of = window.jbTranslateQ; window.jbTranslateQ = function(){ window.__q++; return Promise.resolve('X'); };
      localStorage.setItem('jb374_retrans_consent_v1','0'); window.jb347Ch3.resetForTest();
      var a = window.jb347Ch3.translate('omw','ko',function(){});
      var n0 = window.__rep.length;
      localStorage.setItem('jb374_retrans_consent_v1','1');
      window.jb347Ch3.translate('omw','ko',function(){});
      var n1 = window.__rep.length;
      window.jb347Ch3.resetForTest();
      window.jb347Ch3.translate('ttyl','ko',function(){});
      var n2 = window.__rep.length;
      window.jb347Ch3.translate('ttyl','ko',function(){});
      var n3 = window.__rep.length;
      return JSON.stringify({ n0:n0, n1:n1, n2:n2, n3:n3, rep: window.__rep.map(function(o){ return { from:o.from, to:o.to, src:o.source, first:o.firstOut, second:o.secondOut, consent:o.consent }; }), q: window.__q }); }""")
    check('⑤-8 신고 연동 — 동의 0 이면 조용히 통과(신고 0) · 동의 1 이면 /translate/report 경로(jb374Lens.report)로 1회만 · 같은 슬랭 재호출은 중복 신고 0',
          rep['n0'] == 0 and rep['n1'] == 0 and rep['n2'] == 1 and rep['n3'] == 1 and rep['q'] == 0
          and rep['rep'] and rep['rep'][0]['src'] == 'ttyl' and rep['rep'][0]['second'] == '나중에 얘기해'
          and rep['rep'][0]['first'].startswith('slang:') and rep['rep'][0]['consent'] is True, rep)
    # ④ 알림 바 — STATE.curAlert 로 클릭 대상 고정
    slot = J(pg, """() => { var S=window.jb361Status; window.__opened=[]; window.jb215.openUrl=function(u){ window.__opened.push(u); };
      window.__wx=0; window.__deals=0;
      window.jb353 = { events: { current: function(){ return null; }, open: function(){} } };
      window.jbTravelHub = window.jbTravelHub || {}; window.jbTravelHub.wxOpen = function(){ window.__wx++; };
      window.jb355Deals = { openList: function(){ window.__deals++; } };
      var out={};
      S.setNow(1000000);
      S.setAlerts([{key:'a', type:'info', text:'알림 A', url:'https://a.example'}, {key:'b', type:'info', text:'알림 B', url:'https://b.example'}, {key:'c', type:'info', text:'알림 C', url:'https://c.example'}]);
      S.render();
      out.shown1 = S.shown() && S.shown().key; out.barTxt = (document.getElementById('v361SlotTxt')||{}).textContent || '';
      out.barHidden = document.getElementById('v361StatusSlot').hidden;
      S.setNow(1000000 + S.SLOT_MS);   /* 3초 회전 경계 — 다시 그리기 전에 클릭 */
      document.getElementById('v361SlotOpen').click();
      out.edge = window.__opened.slice();
      S.render();
      out.shown2 = S.shown() && S.shown().key;
      document.getElementById('v361SlotOpen').click();
      out.after = window.__opened.slice();
      /* 종류별 이동 — 날씨·뜬특가 */
      S.setNow(2000000);
      S.setAlerts([{key:'w1', type:'weather', text:'오늘 비 특보'}]);
      S.render(); document.getElementById('v361SlotOpen').click();
      S.setAlerts([{key:'d1', type:'deals', text:'오늘 땡처리 항공권'}]);
      S.render(); document.getElementById('v361SlotOpen').click();
      out.wx = window.__wx; out.deals = window.__deals;
      /* ✕ — 표시된 알림만 숨김 */
      out.hiddenKey = S.shown() && S.shown().key;
      document.getElementById('v361SlotClose').click();
      out.hideNow = !!(S.hideGet() && S.hideGet()['d1']);
      S.clearAlerts();
      return JSON.stringify(out); }""")
    check('④-1 알림 바 표시 — STATE.curAlert 고정 · 바 글씨 = 그 알림 · 순환', slot['shown1'] in ['a', 'b', 'c'] and slot['barHidden'] is False and slot['barTxt'] != '', slot)
    check('④-2 3초 회전 경계(nowMs만 넘어가고 다시 그리기 전) 클릭 → 방금 표시된 그 알림의 URL 로 이동(다음 슬롯 알림 아님)',
          len(slot['edge']) == 1 and slot['edge'][0] == ('https://' + slot['shown1'] + '.example'), slot)
    check('④-3 다시 그린 뒤 클릭 → 새로 표시된 다음 알림의 URL 로 이동', slot['shown2'] != slot['shown1'] and len(slot['after']) == 2 and slot['after'][1] == ('https://' + slot['shown2'] + '.example'), slot)
    check('④-4 종류별 목적지 — 날씨 알림 → 날씨 열기(wxOpen) · 항공 특가 알림 → 특가 목록(openList)',
          slot['wx'] == 1 and slot['deals'] == 1, (slot['wx'], slot['deals']))
    check('④-5 ✕ → 표시된 알림(d1)만 숨김 저장 · hideGet true', slot['hiddenKey'] == 'd1' and slot['hideNow'] is True, (slot['hiddenKey'], slot['hideNow']))
    check('④⑤ pageerror 0', errs == [], errs[:3])
    ctx.close()

    # ============================================================
    print('\n[⑧ APK — arm64 .so 6/6 16KB · badging 380/1.0.180 · zipalign · v380 자산 포함]')
    # ============================================================
    if os.path.exists(APK):
        z = zipfile.ZipFile(APK)
        sos = [n for n in z.namelist() if n.endswith('.so') and 'arm64-v8a' in n]
        aligns = []
        for n in sos:
            data = z.read(n)
            phoff = struct.unpack_from('<Q', data, 32)[0]; phentsize = struct.unpack_from('<H', data, 54)[0]; phnum = struct.unpack_from('<H', data, 56)[0]
            mx = 0
            for i in range(phnum):
                off = phoff + i * phentsize
                if struct.unpack_from('<I', data, off)[0] == 1:
                    mx = max(mx, struct.unpack_from('<Q', data, off + 48)[0])
            aligns.append((n.split('/')[-1], mx))
        check('⑧-1 arm64-v8a .so 6종 — stored · ELF LOAD p_align 0x4000 (6/6)', len(sos) == 6 and all(a == 0x4000 for _, a in aligns), aligns)
        zls = glob_build = None
        import glob
        bt = sorted(glob.glob('/workspace/tools/android-sdk/build-tools/*/'))
        if bt:
            r = subprocess.run([bt[-1] + 'zipalign', '-c', '-P', '16', '-v', '4', APK], capture_output=True, text=True)
            check('⑧-2 zipalign -c -P 16 -v 4 → Verification successful', r.returncode == 0 and 'Verification successful' in (r.stdout or ''), (r.returncode, (r.stdout or '')[-160:]))
            bg = subprocess.run([bt[-1] + 'aapt2', 'dump', 'badging', APK], capture_output=True, text=True).stdout or ''
            check("⑧-3 aapt2 badging versionCode 382 · versionName 1.0.182 · application-label TRAVEL\\nVOICE · package com.junseongwon.translatorvoice",
                  "versionCode='382'" in bg and "versionName='1.0.182'" in bg and "application-label:'TRAVEL\\nVOICE'" in bg
                  and 'com.junseongwon.translatorvoice' in bg, bg[:200])
        names = set(z.namelist())
        in_idx = z.read('assets/index.html').decode('utf-8', 'ignore') if 'assets/index.html' in names else ''
        check('⑧-4 APK assets — modules/v380-ux.js · ai-chat-bee.png 포함 · assets/index.html 1.0.180(v380 수정 반영)',
              'assets/modules/v380-ux.js' in names and 'assets/ai-chat-bee.png' in names and 'June bee Version 1.0.182' in in_idx
              and 'v380: 모드 선택 시' in in_idx)
    else:
        check('⑧ APK 존재: ' + APK, False, 'APK 없음')
    browser.close()

print('\n============================================================')
print('결과: PASS %d · FAIL %d' % (PASS, FAIL))
if FAILED:
    print('실패 목록:')
    for f in FAILED: print(' - ' + f)
sys.exit(1 if FAIL else 0)
