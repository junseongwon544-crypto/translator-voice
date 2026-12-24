#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BeeChat(ch3-messenger.js) 테스트 — 정적 서버 + Playwright(headless Chrome)
  · 문법(esprima) · index.html 크기/태그 · 아바타 7종 · 딥링크 · 홈 화면 추가(브리지/토스트)
  · 친구/채팅/요청함/대화방/설정/알림 방식 3단계 · 신고/차단 · 첨부 · 7개 국어 폴백
  · 실 API 모드(fetch 경로) 전환 · 360/390px 스크린샷
실행: python3 tests/ch3_messenger_test.py
  CHROME_BIN 환경변수로 chrome-headless-shell 경로를 넘길 수 있음(없으면 Playwright 기본 chromium).
"""
import base64
import json
import os
import socket
import sys
import tempfile
import threading
import time
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
SHOTS = Path(os.environ.get('SHOT_DIR', '/workspace/work/ch3-ui-shots'))
SHOTS.mkdir(parents=True, exist_ok=True)

import esprima
from playwright.sync_api import sync_playwright

RESULTS = []
def check(name, cond, detail=''):
    RESULTS.append((name, bool(cond), detail))
    print(('PASS ' if cond else 'FAIL ') + name + ((' :: ' + str(detail)) if detail and not cond else ''))

# ---------- 정적 파일 검사 ----------
src = (REPO / 'modules' / 'ch3-messenger.js').read_text(encoding='utf-8')
esprima.parseScript(src)
check('syntax: ch3-messenger.js esprima parseScript OK', True, '%d lines' % (src.count('\n') + 1))
idx = (REPO / 'index.html').read_text(encoding='utf-8')
check('index.html <= 4,290,000 B', len(idx.encode('utf-8')) <= 4290000, len(idx.encode('utf-8')))
check('index.html has ch3-messenger script tag once', idx.count('<script src="modules/ch3-messenger.js"></script>') == 1)
avs = sorted((REPO / 'modules' / 'ch3-avatars').glob('avatar-*.webp'))
check('7 default avatar assets exist', len(avs) == 7 and sum(1 for _ in avs) == 7, len(avs))
check('avatar asset name mapping', set(p.stem.replace('avatar-', '') for p in avs) ==
      {'baseball', 'coffee', 'surfing', 'camera', 'camping', 'cycling', 'music'})
check('module has 7 language list', "['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']" in src)
_i_boot = src.index('function boot() {')
_j_boot = src.index('window.jbOpenMessenger =', _i_boot)
_boot_src = src[_i_boot:_j_boot]
check('v344 boot() calls injectStyle() before ensureLauncher() (launcher styled at app open)',
      'injectStyle();' in _boot_src and 0 <= _boot_src.find('injectStyle();') < _boot_src.find('ensureLauncher();'))

class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

srv = ThreadingHTTPServer(('127.0.0.1', 0), partial(QuietHandler, directory=str(REPO)))
PORT = srv.server_address[1]
th = threading.Thread(target=srv.serve_forever, daemon=True)
th.start()
BASE = 'http://127.0.0.1:%d' % PORT
DEMO = BASE + '/tests/ch3_demo.html'

exe = os.environ.get('CHROME_BIN', '')
if not exe:
    for cand in ['/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell']:
        if os.path.exists(cand):
            exe = cand
            break
env = dict(os.environ)
if '/workspace/work/_cft/root/usr/lib/x86_64-linux-gnu' not in env.get('LD_LIBRARY_PATH', ''):
    env['LD_LIBRARY_PATH'] = '/workspace/work/_cft/root/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')

PNG = base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAusB9WlLw0sAAAAASUVORK5CYII=')
TMP_PNG = Path(tempfile.gettempdir()) / 'beechat_test_photo.png'
TMP_PNG.write_bytes(PNG)

def make_ctx(browser, w=390, h=844, init=None):
    return browser.new_context(viewport={'width': w, 'height': h})

def new_page(ctx, init=None):
    pg = ctx.new_page()
    errs = attach_errs(pg)
    if init:
        pg.add_init_script(init)
    return pg, errs

def attach_errs(pg):
    errs = []
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)))
    pg.on('console', lambda m: errs.append('console:' + m.text) if m.type == 'error' else None)
    return errs

def wait_open(pg):
    pg.wait_for_selector('#ch3App:not([hidden]) .ch3-tabs, #ch3App:not([hidden]) .ch3-roomhead', timeout=8000)
    pg.wait_for_timeout(350)

with sync_playwright() as p:
    launch_kw = dict(headless=True)
    if exe:
        launch_kw['executable_path'] = exe
        launch_kw['env'] = env
    browser = p.chromium.launch(**launch_kw)

    # ================= 0. 부팅 직후 런처 스타일 (v344: boot injectStyle) =================
    ctx = make_ctx(browser, 390, 844)
    pg, errs0 = new_page(ctx)
    pg.goto(DEMO)
    pg.wait_for_timeout(400)
    lst = json.loads(pg.eval_on_selector('#ch3Launcher', "e=>{var c=getComputedStyle(e),r=e.getBoundingClientRect();return JSON.stringify({pos:c.position,bg:c.backgroundColor,z:c.zIndex,right:Math.round(innerWidth-r.right),bottom:Math.round(innerHeight-r.bottom),h:Math.round(r.height),radius:c.borderRadius,style:!!document.getElementById('ch3Style')});}"))
    check('v344 boot(): launcher styled as fixed yellow pill before opening (injectStyle)',
          lst['style'] is True and lst['pos'] == 'fixed' and lst['bg'] == 'rgb(255, 212, 59)' and lst['z'] == '99980'
          and lst['right'] == 12 and lst['bottom'] == 86 and lst['h'] == 42 and lst['radius'] == '999px', str(lst))
    check('v344 boot(): launcher visible without opening BeeChat', pg.eval_on_selector('#ch3Launcher', 'e=>!e.hidden'))
    check('v344 boot(): no page/console errors', len(errs0) == 0, errs0[:3])
    ctx.close()

    # ================= 1. 딥링크 ?view=messenger · 기본 화면 =================
    ctx = make_ctx(browser, 390, 844)
    pg, errs = new_page(ctx)
    pg.goto(DEMO + '?view=messenger'); wait_open(pg)
    check('deeplink ?view=messenger opens immediately', pg.eval_on_selector('#ch3App', 'e=>!e.hidden'))
    head = pg.inner_text('#ch3App header')
    check('header brand BeeChat + 비챗', 'BeeChat' in head and '비챗' in head, head)
    pin_txt = pg.inner_text('#ch3PinShortcutBtn')
    check('v346 #ch3PinShortcutBtn shows pin SVG icon + 홈 화면에 추가', '홈 화면에 추가' in pin_txt and pg.query_selector('#ch3PinShortcutBtn svg[data-ch3-ico="pin"]') is not None, pin_txt)
    tabs = pg.inner_text('.ch3-tabs')
    check('bottom tabs 친구/채팅/단체방/요청 with badges (v346 4 tabs)', all(x in tabs for x in ['친구', '채팅', '단체방', '요청']) and '2' in tabs and pg.eval_on_selector_all('.ch3-tab', 'e=>e.length') == 4)
    check('requests badge = 2', pg.inner_text('.ch3-tab[data-tab="requests"] .ch3-badge').strip() == '2')
    check('chats badge = 3 unread', pg.inner_text('.ch3-tab[data-tab="chats"] .ch3-badge').strip() == '3')
    # 아바타 7종 에셋 로드 (기본 아바타)
    imgs = pg.eval_on_selector_all('.ch3-av img', 'els=>els.map(e=>[e.getAttribute("src"), e.naturalWidth])')
    check('default avatar images loaded from ch3-avatars/*.webp', len(imgs) > 0 and all('/modules/ch3-avatars/avatar-' in s and w > 0 for s, w in imgs), imgs[:3])
    # 추천 친구 카드: "추천 친구" 라벨만, 거리/기준 없음
    rectxt = pg.inner_text('.ch3-rec-row')
    check('recommended cards show 추천 친구 label only (no distance)', '추천 친구' in rectxt and 'km' not in rectxt.lower() and '거리' not in rectxt)
    check('recommended card buttons 친구 신청 / 쪽지 보내기', '친구 신청' in rectxt and '쪽지 보내기' in rectxt)
    pg.screenshot(path=str(SHOTS / '390_friends.png'))
    pg.screenshot(path=str(SHOTS / '360_friends.png')) if False else None

    # 친구 신청 → 버튼/카드 변화 + 토스트
    pg.click('.ch3-reccard[data-uid="u_sora"] [data-act="recAdd"]'); pg.wait_for_timeout(500)
    check('friend request toast', '친구 요청을 보냈어요' in pg.inner_text('#ch3Toast'))
    rec_after = pg.inner_text('.ch3-rec-row')
    check('requested friend removed/labeled after request', 'Sora' not in rec_after or '요청 보냄' in rec_after)

    # 친구 요청 수락
    pg.click('.ch3-row [data-act="acceptFriend"]'); pg.wait_for_timeout(500)
    check('accept friend adds to friend list', 'Carlos' in pg.inner_text('.ch3-list') and '친구가 됐어요' in pg.inner_text('#ch3Toast'))

    # 프로필 카드: 사진·닉네임·출신국만 + 4개 동작
    pg.click('.ch3-row[data-act="openProfileCard"]'); pg.wait_for_timeout(350)
    card = pg.inner_text('.ch3-sheet')
    check('friend profile card shows photo/nickname/country only', ('Yuki' in card) and ('JP' in card) and ('+' not in card) and ('@' not in card) and ('ac_1' not in card), card)
    check('friend card has 4 actions', all(x in card for x in ['1:1 채팅', '일반 통화(무료)', '통역 통화(티켓)', '내 연락처 보내기']))
    pg.screenshot(path=str(SHOTS / '390_profilecard.png'))
    # 통역 통화 버튼 클릭 → 통화 시트
    pg.click('.ch3-sheet [data-act="cardCallSheet"][data-mode="interp"]'); pg.wait_for_timeout(300)
    calltxt = pg.inner_text('.ch3-sheet')
    check('1:1 call sheet has free + ticketed options', '일반 통화(무료)' in calltxt and '통역 통화(티켓)' in calltxt and '발신자 부담' in calltxt)
    pg.screenshot(path=str(SHOTS / '390_call_sheet.png'))
    pg.click('.ch3-sheet-x'); pg.wait_for_timeout(200)

    # ================= 2. 채팅 탭 =================
    pg.click('.ch3-tab[data-tab="chats"]'); pg.wait_for_timeout(450)
    chats = pg.inner_text('#ch3App')
    check('v346 chat list: 1:1 + request rooms only (groups separated)', all(x in chats for x in ['Yuki', 'Nok', 'Alex']) and 'Bangkok Trip' not in chats and 'Daegu Foodies' not in chats, chats[:120])
    pg.screenshot(path=str(SHOTS / '390_chats.png'))
    # 방별 알림 토글 (v346: 단색 SVG 아이콘 bell ↔ bellOff)
    bell_before = pg.get_attribute('.ch3-room[data-rid="dm_me_u_yuki"] .ch3-bell svg', 'data-ch3-ico')
    pg.click('.ch3-room[data-rid="dm_me_u_yuki"] .ch3-bell'); pg.wait_for_timeout(450)
    bell_after = pg.get_attribute('.ch3-room[data-rid="dm_me_u_yuki"] .ch3-bell svg', 'data-ch3-ico')
    check('per-room bell toggles bell→bellOff (v346 SVG)', bell_before == 'bell' and bell_after == 'bellOff', (bell_before, bell_after))
    check('mute toast', '방 알림 꺼짐' in pg.inner_text('#ch3Toast'))
    pg.click('.ch3-room[data-rid="dm_me_u_yuki"] .ch3-bell'); pg.wait_for_timeout(400)
    check('bell back on', pg.get_attribute('.ch3-room[data-rid="dm_me_u_yuki"] .ch3-bell svg', 'data-ch3-ico') == 'bell')
    # v346: 단체방 탭 — 동행·번개방만 · 👑 프리미엄 (오픈 무료) 배지 · 나간 방 새 글 3 + 들어가기
    pg.click('.ch3-tab[data-tab="groups"]'); pg.wait_for_timeout(450)
    grp = pg.inner_text('#ch3App')
    check('v346 groups tab: meetup rooms only + 오픈 무료 premium badge', all(x in grp for x in ['Bangkok Trip', 'Daegu Foodies', '동행·번개방', '👑 프리미엄 (오픈 무료)']) and 'Yuki' not in grp and 'Nok' not in grp, grp[:160])
    check('left room shows 새 글 3 + 들어가기', '새 글 3' in grp and '들어가기' in grp)
    pg.screenshot(path=str(SHOTS / '390_groups.png'))
    # 나간 방 들어가기 (단체방 탭)
    pg.click('.ch3-room[data-rid="rm_daegu"] .ch3-joinbtn'); pg.wait_for_timeout(550)
    chats2 = pg.inner_text('#ch3App')
    check('join left room clears 새 글 badge', '들어가기' not in chats2 and '새 글 3' not in chats2 and '방에 들어왔어요' in pg.inner_text('#ch3Toast'))
    # 대화방 (Yuki) — 명함·신고·차단 고정·통화 (채팅 탭)
    pg.click('.ch3-tab[data-tab="chats"]'); pg.wait_for_timeout(350)
    pg.click('.ch3-room[data-rid="dm_me_u_yuki"]'); pg.wait_for_timeout(600)
    roomtxt = pg.inner_text('#ch3App')
    check('room top has 신고/차단 fixed', '신고' in pg.inner_text('.ch3-roomhead') and '차단' in pg.inner_text('.ch3-roomhead'))
    check('contact card shows phone + 전화 걸기(SVG) + 기본 전화앱', '+819012345678' in roomtxt and '전화 걸기' in roomtxt and pg.query_selector('.ch3-callbtn svg[data-ch3-ico="phone"]') is not None and '기본 전화앱' in roomtxt)
    pg.screenshot(path=str(SHOTS / '390_room.png'))
    pg.click('[data-act="roomCall"]'); pg.wait_for_timeout(250)
    check('room call sheet 1:1 two options', '통역 통화(티켓)' in pg.inner_text('.ch3-sheet') and '일반 통화(무료)' in pg.inner_text('.ch3-sheet'))
    pg.click('[data-act="callPick"][data-kind="normal"]'); pg.wait_for_timeout(300)
    check('call pick shows toast', '전화 거는 중' in pg.inner_text('#ch3Toast'))
    # 첨부 시트 + KV 폴백 안내 + 사진 업로드
    pg.click('[data-act="openAttach"]'); pg.wait_for_timeout(250)
    att = pg.inner_text('.ch3-sheet')
    check('attach sheet has photo/file/contact + KV fallback note', all(x in att for x in ['사진 보내기', '파일 보내기', '내 연락처 보내기', 'KV']))
    pg.screenshot(path=str(SHOTS / '390_attach_sheet.png'))
    with pg.expect_file_chooser() as fc:
        pg.click('[data-act="attachPick"][data-kind="image"]')
    fc.value.set_files(str(TMP_PNG))
    pg.wait_for_timeout(900)
    check('photo attachment uploaded & shown in room', pg.query_selector('.ch3-imgbubble img') is not None)
    # 텍스트 전송
    pg.fill('#ch3Input', 'BeeChat 테스트 메시지'); pg.click('.ch3-send'); pg.wait_for_timeout(600)
    check('text message sent appears', 'BeeChat 테스트 메시지' in pg.inner_text('#ch3Msgs'))
    # 명함 저장
    pg.click('[data-act="cardSave"]'); pg.wait_for_timeout(450)
    check('contact card save works', '저장됨' in pg.inner_text('#ch3Msgs'))
    # 신고 시트
    pg.click('[data-act="roomReport"]'); pg.wait_for_timeout(250)
    check('report sheet has 4 reasons', all(x in pg.inner_text('.ch3-sheet') for x in ['스팸·광고', '욕설·괴롭힘', '사기·사칭', '기타']))
    pg.click('[data-act="pickReason"][data-reason="spam"]')
    pg.click('[data-act="submitReport"]'); pg.wait_for_timeout(450)
    check('report submitted toast', '신고가 접수됐어요' in pg.inner_text('#ch3Toast'))
    # 차단 시트 (취소)
    pg.click('[data-act="roomBlock"]'); pg.wait_for_timeout(250)
    check('block confirm sheet text', '차단할까요?' in pg.inner_text('.ch3-sheet') and '쪽지·명함·통화' in pg.inner_text('.ch3-sheet'))
    pg.click('.ch3-sheet [data-act="sheetClose"]'); pg.wait_for_timeout(200)
    # 단체방 통화 시트: 일반 무료만 (v346: 단체방 탭에서)
    pg.click('[data-act="roomBack"]'); pg.wait_for_timeout(450)
    pg.click('.ch3-tab[data-tab="groups"]'); pg.wait_for_timeout(400)
    pg.click('.ch3-room[data-rid="rm_bkk"]'); pg.wait_for_timeout(550)
    pg.click('[data-act="roomCall"]'); pg.wait_for_timeout(250)
    gcall = pg.inner_text('.ch3-sheet')
    check('group call sheet: free voice only (no ticket)', '단체 일반 무료 음성' in gcall and '단체방은 일반 무료 음성만' in gcall and '통역 통화' not in gcall)
    pg.click('.ch3-sheet-x'); pg.wait_for_timeout(200)
    # group message sender name shown
    check('group room shows sender name', 'Somchai' in pg.inner_text('#ch3Msgs'))
    pg.click('[data-act="roomBack"]'); pg.wait_for_timeout(400)

    # ================= 3. 쪽지 요청함 =================
    pg.click('.ch3-tab[data-tab="requests"]'); pg.wait_for_timeout(450)
    reqtxt = pg.inner_text('#ch3App')
    check('request box shows note + first-message cards', '쪽지 요청함' in reqtxt and '알림이 울리지 않아요' in reqtxt and 'Nok' in reqtxt and 'Alex' in reqtxt)
    check('request cards have 신고/차단', pg.query_selector('.ch3-reqcard [data-act="reqReport"]') is not None and pg.query_selector('.ch3-reqcard [data-act="reqBlock"]') is not None)
    pg.screenshot(path=str(SHOTS / '390_requests.png'))
    # 요청함 대화방 → 상단 신고/차단 고정 + 배너
    pg.click('.ch3-reqcard[data-rid="dm_me_u_nok"] .ch3-reqwho'); pg.wait_for_timeout(550)
    reqroom = pg.inner_text('#ch3App')
    check('request room banner + fixed report/block', '쪽지 요청함' in reqroom and '신고' in pg.inner_text('.ch3-roomhead') and '차단' in pg.inner_text('.ch3-roomhead'))
    pg.screenshot(path=str(SHOTS / '390_request_room.png'))
    # 답장 → 채팅 탭으로 이동 + 요청 배지 감소
    pg.fill('#ch3Input', '네, 안녕하세요!'); pg.click('.ch3-send'); pg.wait_for_timeout(800)
    active = pg.inner_text('.ch3-tab.on').replace('\n', ' ')
    check('reply in request room moves to 채팅 tab', '채팅' in active, active)
    check('requests badge decreased to 1', pg.inner_text('.ch3-tab[data-tab="requests"] .ch3-badge').strip() == '1')
    # 남은 Alex 요청 수락 → 채팅 탭 이동
    pg.click('.ch3-tab[data-tab="requests"]'); pg.wait_for_timeout(400)
    pg.click('.ch3-reqcard[data-rid="dm_me_u_alex"] [data-act="acceptRequest"]'); pg.wait_for_timeout(800)
    check('accept request moves to chats and empties request badge', '채팅' in pg.inner_text('.ch3-tab.on') and pg.query_selector('.ch3-tab[data-tab="requests"] .ch3-badge') is None)
    # 차단 흐름: Alex 방에서 차단
    pg.click('.ch3-room[data-rid="dm_me_u_alex"]'); pg.wait_for_timeout(500)
    pg.click('[data-act="roomBlock"]'); pg.wait_for_timeout(200)
    pg.click('[data-act="confirmBlock"]'); pg.wait_for_timeout(600)
    check('block returns to list, room hidden, toast', '차단했어요' in pg.inner_text('#ch3Toast') and pg.query_selector('.ch3-room[data-rid="dm_me_u_alex"]') is None)

    # ================= 4. 설정: 추천 노출 · 알림 방식 3단계 · 홈 화면 추가 =================
    pg.click('[data-act="openSettings"]'); pg.wait_for_timeout(300)
    stxt = pg.inner_text('.ch3-sheet')
    check('settings has recommendation visibility switch', '추천 친구 노출' in stxt and pg.query_selector('[data-act="toggleDiscoverable"]') is not None)
    check('settings has notification style 3 options', all(x in stxt for x in ['알림 방식', '소리', '진동', '무음']))
    pg.screenshot(path=str(SHOTS / '390_settings.png'))
    # 토글 OFF
    pg.click('[data-act="toggleDiscoverable"]'); pg.wait_for_timeout(400)
    check('recommend visibility toggles OFF', '숨겼어요' in pg.inner_text('#ch3Toast') and 'OFF' in pg.inner_text('.ch3-sheet [data-act="toggleDiscoverable"]') or pg.get_attribute('[data-act="toggleDiscoverable"]', 'aria-checked') == 'false')
    check('discoverable persisted in mock state', pg.evaluate("JSON.parse(localStorage.getItem('jb_ch3_mock_v1')).me.discoverable") is False)
    # 알림 방식: 진동 선택
    pg.click('[data-act="setNotifyMode"][data-mode="vibrate"]'); pg.wait_for_timeout(350)
    check('notify mode vibrate stored in localStorage', pg.evaluate("localStorage.getItem('jb_ch3_notify_mode')") == 'vibrate')
    check('notify mode vibrate aria-pressed', pg.get_attribute('[data-act="setNotifyMode"][data-mode="vibrate"]', 'aria-pressed') == 'true')
    pg.click('[data-act="previewNotify"]'); pg.wait_for_timeout(300)
    check('preview notification reflects vibrate mode', '진동' in pg.inner_text('#ch3Toast') and '새 쪽지가 도착했어요' in pg.inner_text('#ch3Toast'))
    pg.screenshot(path=str(SHOTS / '390_settings_notify.png'))
    # 무음 → 미리보기
    pg.click('[data-act="setNotifyMode"][data-mode="silent"]'); pg.wait_for_timeout(300)
    pg.click('[data-act="previewNotify"]'); pg.wait_for_timeout(250)
    check('preview notification reflects silent mode', '무음' in pg.inner_text('#ch3Toast'))
    pg.click('[data-act="setNotifyMode"][data-mode="sound"]'); pg.wait_for_timeout(300)
    # 홈 화면에 추가: 웹/미연결 → 안내 토스트
    pg.click('.ch3-sheet [data-act="pinShortcut"]'); pg.wait_for_timeout(300)
    pin_toast = pg.inner_text('#ch3Toast')
    check('pin shortcut without bridge shows install hint toast', '앱 설치 후' in pin_toast and 'BeeChat 바로가기' in pin_toast, pin_toast)
    # AndroidNative 브리지 있으면 호출
    pg.evaluate("window.__pinCalled=0; window.AndroidNative={ pinMessengerShortcut: function(){ window.__pinCalled++; } };")
    pg.click('.ch3-sheet [data-act="pinShortcut"]'); pg.wait_for_timeout(300)
    check('pin shortcut calls AndroidNative.pinMessengerShortcut', pg.evaluate('window.__pinCalled') == 1)
    check('pin shortcut with bridge shows requested toast', '추가하고 있어요' in pg.inner_text('#ch3Toast'))
    pg.click('.ch3-sheet-x'); pg.wait_for_timeout(250)

    # ================= 5. 360px 레이아웃 (헤더·방·요청함) =================
    pg.set_viewport_size({'width': 360, 'height': 780})
    pg.click('.ch3-tab[data-tab="friends"]'); pg.wait_for_timeout(400)
    pg.screenshot(path=str(SHOTS / '360_friends.png'))
    pg.click('.ch3-tab[data-tab="chats"]'); pg.wait_for_timeout(400)
    pg.screenshot(path=str(SHOTS / '360_chats.png'))
    pg.click('.ch3-room[data-rid="dm_me_u_yuki"]'); pg.wait_for_timeout(550)
    pg.screenshot(path=str(SHOTS / '360_room.png'))
    head_btn = pg.eval_on_selector('#ch3PinShortcutBtn', 'e=>{var r=e.getBoundingClientRect();return [r.left,r.right,r.top,r.bottom]}')
    vw = pg.evaluate('window.innerWidth')
    check('360px: pin button inside viewport', head_btn[0] >= 0 and head_btn[1] <= vw and head_btn[2] >= 0, (head_btn, vw))
    rh = pg.eval_on_selector('.ch3-roomhead', 'e=>{var r=e.getBoundingClientRect();return [r.left,r.right]}')
    check('360px: room head fits viewport', rh[1] <= vw + 1, (rh, vw))
    pg.click('[data-act="roomBack"]'); pg.wait_for_timeout(350)
    pg.click('.ch3-tab[data-tab="requests"]'); pg.wait_for_timeout(350)
    pg.screenshot(path=str(SHOTS / '360_requests_empty.png'))
    check('no page/console errors during flows', len(errs) == 0, errs[:5])
    ctx.close()

    # ================= 6. 딥링크 #messenger · window.jbOpenMessenger · 영문/폴백 =================
    ctx = make_ctx(browser, 390, 844)
    pg, errs2 = new_page(ctx, "try{localStorage.removeItem('jb_ch3_mock_v1');}catch(e){}")
    pg.goto(DEMO + '#messenger'); wait_open(pg)
    check('deeplink #messenger opens', pg.eval_on_selector('#ch3App', 'e=>!e.hidden'))
    pg.click('[data-act="close"]'); pg.wait_for_timeout(250)
    check('close hides messenger and shows launcher', pg.eval_on_selector('#ch3App', 'e=>e.hidden') and pg.eval_on_selector('#ch3Launcher', 'e=>!e.hidden'))
    pg.click('#ch3Launcher'); wait_open(pg)
    check('launcher button reopens BeeChat', pg.eval_on_selector('#ch3App', 'e=>!e.hidden'))
    pg.click('[data-act="close"]'); pg.wait_for_timeout(200)
    pg.evaluate('window.jbOpenMessenger({tab:"chats"})'); pg.wait_for_timeout(500)
    check('window.jbOpenMessenger({tab:"chats"}) opens chats tab', pg.eval_on_selector('#ch3App', 'e=>!e.hidden') and '채팅' in pg.inner_text('.ch3-tab.on'))
    ctx.close()

    # 영문(en) + 일본어(ja) 폴백
    ctx = make_ctx(browser, 390, 844)
    pg, errs3 = new_page(ctx, "window.JB_LANG='en';")
    pg.goto(DEMO + '?view=messenger'); wait_open(pg)
    etxt = pg.inner_text('#ch3App')
    check('English locale: brand stays BeeChat, labels English', 'BeeChat' in etxt and 'Friends' in etxt and 'Chats' in etxt and 'Requests' in etxt and 'Add to home screen' in etxt)
    check('English locale: no raw i18n keys', 'tabFriends' not in etxt and 'pinShortcut' not in etxt)
    ctx.close()
    ctx = make_ctx(browser, 390, 844)
    pg, errs4 = new_page(ctx, "window.JB_LANG='ja';")
    pg.goto(DEMO + '?view=messenger'); wait_open(pg)
    jtxt = pg.inner_text('#ch3App')
    check('Japanese locale: brand BeeChat, ja labels + safe fallback', 'BeeChat' in jtxt and '友だち' in jtxt and 'チャット' in jtxt and 'tabFriends' not in jtxt)
    ctx.close()

    # 알림 방식 localStorage 지속 — 재로딩 후에도 진동 선택 유지
    ctx = make_ctx(browser, 390, 844)
    pg, _errs5 = new_page(ctx)
    pg.goto(DEMO + '?view=messenger'); wait_open(pg)
    pg.click('[data-act="openSettings"]'); pg.wait_for_timeout(250)
    pg.click('[data-act="setNotifyMode"][data-mode="vibrate"]'); pg.wait_for_timeout(250)
    pg.reload(); wait_open(pg)
    pg.click('[data-act="openSettings"]'); pg.wait_for_timeout(300)
    check('notify mode persisted after reload (vibrate)', pg.get_attribute('[data-act="setNotifyMode"][data-mode="vibrate"]', 'aria-pressed') == 'true')
    ctx.close()

    # ================= 7. 실 API 모드 전환 (JB_CH3_API_BASE + fetch 경로 확인) =================
    calls = []
    ctx = make_ctx(browser, 390, 844)
    pg, _errs6 = new_page(ctx, "window.JB_CH3_API_BASE='http://127.0.0.1:%d/ch3'; window.JB_CH3_SESSION='sess_test';" % PORT)
    def route_ch3(route, request):
        calls.append((request.method, request.url.replace(BASE, '')))
        path = request.url.split('/ch3', 1)[1].split('?')[0]
        hdr = {'Access-Control-Allow-Origin': '*', 'Content-Type': 'application/json'}
        if path == '/profile':
            body = {'ok': True, 'profile': {'userId': 'ac_me', 'nickname': 'RealJun', 'country': 'KR', 'city': 'Daegu', 'lang': 'ko', 'discoverable': True, 'avatar': {'type': 'character', 'character': 'camping', 'bg': 'sage', 'bgHex': '#D3E8CF'}}, 'card': {'userId': 'ac_me', 'nickname': 'RealJun', 'country': 'KR', 'avatar': {'type': 'character', 'character': 'camping', 'bg': 'sage'}}}
        elif path == '/friends':
            body = {'ok': True, 'items': [{'userId': 'ac_f1', 'nickname': 'Mina', 'country': 'JP', 'avatar': {'type': 'character', 'character': 'music', 'bg': 'lemon'}}]}
        elif path == '/friends/requests':
            body = {'ok': True, 'items': []}
        elif path == '/friends/recommended':
            body = {'ok': True, 'items': [{'userId': 'ac_r1', 'nickname': 'Somchai', 'country': 'TH', 'avatar': {'type': 'character', 'character': 'surfing', 'bg': 'mint'}}]}
        elif path == '/rooms':
            body = {'ok': True, 'items': [
                {'roomId': 'dm_ac_me_ac_f1', 'type': 'dm', 'name': 'Mina', 'roomName': 'Mina', 'peer': {'userId': 'ac_f1', 'nickname': 'Mina', 'country': 'JP', 'avatar': {'type': 'character', 'character': 'music', 'bg': 'lemon'}}, 'avatar': {'type': 'character', 'character': 'music', 'bg': 'lemon'}, 'state': 'accepted', 'requestFor': None, 'outgoingRequest': False, 'memberCount': 2, 'left': False, 'muted': False, 'notify': True, 'unread': 1, 'newCount': 0, 'lastMessage': {'from': 'ac_f1', 'type': 'text', 'preview': 'こんにちは!', 'at': 1766490000000, 'seq': 1}, 'lastAt': 1766490000000, 'seq': 1, 'createdAt': 1766490000000},
                {'roomId': 'dm_ac_me_ac_r1', 'type': 'dm', 'name': 'Somchai', 'peer': {'userId': 'ac_r1', 'nickname': 'Somchai', 'country': 'TH', 'avatar': {'type': 'character', 'character': 'surfing', 'bg': 'mint'}}, 'avatar': {'type': 'character', 'character': 'surfing', 'bg': 'mint'}, 'state': 'request', 'requestFor': 'ac_me', 'outgoingRequest': False, 'memberCount': 2, 'left': False, 'muted': False, 'notify': False, 'unread': 1, 'newCount': 0, 'lastMessage': {'from': 'ac_r1', 'type': 'text', 'preview': 'Hello!', 'at': 1766489000000, 'seq': 1}, 'lastAt': 1766489000000, 'seq': 1, 'createdAt': 1766489000000}
            ], 'counts': {'requests': 1, 'unread': 1, 'rooms': 2}}
        elif path.endswith('/messages'):
            body = {'ok': True, 'room': {'roomId': 'dm_ac_me_ac_f1', 'type': 'dm', 'name': 'Mina', 'peer': {'userId': 'ac_f1', 'nickname': 'Mina', 'country': 'JP', 'avatar': {'type': 'character', 'character': 'music', 'bg': 'lemon'}}, 'avatar': {'type': 'character', 'character': 'music', 'bg': 'lemon'}, 'state': 'accepted', 'requestFor': None, 'memberCount': 2, 'left': False, 'muted': False, 'notify': True, 'unread': 1, 'newCount': 0, 'lastMessage': None, 'lastAt': 1766490000000, 'seq': 1, 'createdAt': 1766490000000}, 'items': [{'id': 'm1', 'from': 'ac_f1', 'type': 'text', 'text': 'こんにちは!', 'at': 1766490000000, 'seq': 1, 'fromName': 'Mina', 'fromAvatar': {'type': 'character', 'character': 'music', 'bg': 'lemon'}}], 'seq': 1}
        else:
            body = {'ok': True}
        route.fulfill(status=200, headers=hdr, body=json.dumps(body, ensure_ascii=False))
    pg.route('**/ch3/**', route_ch3)
    pg.goto(DEMO + '?view=messenger'); wait_open(pg)
    realtxt = pg.inner_text('#ch3App')
    check('real API mode: renders profile from /ch3/profile', 'RealJun' in realtxt)
    check('real API mode: friends from /ch3/friends?kind=app', 'Mina' in realtxt)
    check('real API mode: recommended from /ch3/friends/recommended', 'Somchai' in realtxt)
    paths = [c[1] for c in calls]
    check('real API mode: requested expected endpoints', any('/ch3/profile' in x for x in paths) and any('/ch3/friends?kind=app' in x for x in paths) and any('/ch3/friends/recommended' in x for x in paths) and any('/ch3/rooms' in x for x in paths), paths)
    # 실 API 모드에서 채팅 탭 → 요청 배지 1 → 방 열기(messages fetch)
    pg.click('.ch3-tab[data-tab="chats"]'); pg.wait_for_timeout(400)
    pg.click('.ch3-room[data-rid="dm_ac_me_ac_f1"]'); pg.wait_for_timeout(600)
    check('real API mode: opens room and fetches /rooms/:id/messages + read', 'こんにちは!' in pg.inner_text('#ch3Msgs') and any('/ch3/rooms/dm_ac_me_ac_f1/messages' in c[1] for c in calls) and any('/ch3/rooms/dm_ac_me_ac_f1/read' in c[1] for c in calls), calls[-6:])
    ctx.close()

    browser.close()

srv.shutdown()

fails = [r for r in RESULTS if not r[1]]
print('\nTOTAL %d  PASS %d  FAIL %d' % (len(RESULTS), len(RESULTS) - len(fails), len(fails)))
for n, ok, d in fails:
    print('  FAIL:', n, d)
print('screenshots:', sorted(p.name for p in SHOTS.glob('*.png')))
sys.exit(1 if fails else 0)
