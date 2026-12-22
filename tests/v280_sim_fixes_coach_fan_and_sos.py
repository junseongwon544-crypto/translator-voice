# -*- coding: utf-8 -*-
"""v280 검사 — 번역교정(시뮬레이션 리포트) · 비서 코치마크 부채꼴 위쪽 · SOS 사용법 강조/홈화면 바로가기 · 긴급 카드 전체화면 · AI 튜터 말풍선/중복 수정

  ① 버전 280 / 1.0.80 · 최상단 v280 공지 7개 국어 · 문법 · assets 바이트 일치
  ② V278_PHRASEBOOK 교정·보강 (152 → 161문장 · 태국어 / 제거 · 부정의문문·어색한 표현 교정 · 신규 alias/문장)
  ③ 역방향(외국어 → 한국어) 로컬 사전 — No change / ไม่มีทอน / Không có tiền lẻ → 거스름돈이 없어요 등
  ④ v278NormalizeKoSpeech · v278ApplyQuestionMark 보강 — 돼여→돼요 · 아파여→아파요 · 이거 뭐 들었어요→들어 있어요?
     · ~도 돼요/~ㄹ 수 있어요/진짜요 ? · 얼마 안 남았어요 같은 평서문 ?, 화장실 규칙 경계
  ⑤ v259Prompt — 함정 규칙(깎다·빼다·공기·세우다·계산서·고수·들어 있다) + →ko 해요체·다의어 규칙
  ⑥ 비서 코치마크(#v275Coach) 부채꼴 위쪽(-π/2) 펼침 + 상단 26px clamp + z-index(부채꼴 > 말풍선)
  ⑦ SOS 사용법 시각 강조(「SOS를 꾹 누르면」「긴급 문자가 바로 열려요」 7개 국어 · 큰 글씨·굵게·고대비)
     + 📌 홈화면 SOS 바로가기 버튼 + 전원/측면 버튼 두 번 누르기·음성 SOS 안내 (비한국어 한글 0건)
  ⑧ Android — AndroidBridge.pinSosShortcut() (ShortcutManager.requestPinShortcut, Android 8.0+) + 딥링크(?sos=1 / junebee://sos / extra) 즉시 SOS 모달
  ⑨ SOS 긴급 카드 4장 → #bigShowModal 전체화면 큰 글씨 (전역 노출 · sosModal 위 z-index 2100 · 탭/✕ 닫기)
  ⑩ AI 튜터 — ```json/잘린 JSON 껍데기 제거 · maxTokens 상향 · 같은 내 말 2.5초 중복 차단 · 임시 말풍선 승격(2번 쌓임 방지)

  python3 tests/v280_sim_fixes_coach_fan_and_sos.py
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
PKG = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice')
MANIFEST = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'AndroidManifest.xml')
MANIFEST_TXT = open(MANIFEST, encoding='utf-8').read() if os.path.exists(MANIFEST) else ''
MAIN_KT = open(os.path.join(PKG, 'MainActivity.kt'), encoding='utf-8').read() if os.path.exists(os.path.join(PKG, 'MainActivity.kt')) else ''
LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uac00-\ud7af]')
fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-100s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-100s %s' % (name, detail))


def cut(a, b, src=None, start=0):
    src = html if src is None else src
    i = src.find(a, start)
    if i < 0:
        return ''
    j = src.find(b, i + len(a))
    return src[i:j] if j >= 0 else src[i:]


def brace_from(src, i):
    if i < 0:
        return ''
    j = src.find('{', i)
    if j < 0:
        return ''
    depth, k, in_str, in_line, in_blk = 0, j, None, False, False
    while k < len(src):
        c = src[k]
        n = src[k + 1] if k + 1 < len(src) else ''
        if in_line:
            if c == '\n':
                in_line = False
        elif in_blk:
            if c == '*' and n == '/':
                in_blk = False
                k += 1
        elif in_str:
            if c == '\\':
                k += 1
            elif c == in_str:
                in_str = None
        else:
            if c == '/' and n == '/':
                in_line = True
                k += 1
            elif c == '/' and n == '*':
                in_blk = True
                k += 1
            elif c in ('"', "'", '`'):
                in_str = c
            elif c == '{':
                depth += 1
            elif c == '}':
                depth -= 1
                if depth == 0:
                    return src[i:k + 1]
        k += 1
    return src[i:]


def func_src(name):
    i = html.find('\n  function ' + name + '(')
    if i < 0:
        return ''
    j = html.find('\n  function ', i + 5)
    k = html.find('\n  (function ', i + 5)
    ends = [x for x in [j, k, len(html)] if x > 0]
    return html[i:min(ends)]


print('[① 버전 282 / 1.0.127 · 최상단 v282 공지 7개 국어 · 문법 · assets]')
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 327 · versionName 1.0.127',
      vc is not None and int(vc.group(1)) == 327 and vn is not None and vn.group(1) == '1.0.127',
      (vc.group(1) if vc else '') + ' / ' + (vn.group(1) if vn else ''))
check('1.0.127 정확히 9군데 (푸터·여행비서·appVersion 7) · 1.0.80 잔존 0 · 버전 폴백/상수 분리',
      html.count('1.0.127') == 9 and html.count('1.0.80') == 0
      and "ver = '1.0.' + '127'" in html and "var V265_VERSION = '1.0.' + '127', V265_VERSION_CODE = 327;" in html,
      str(html.count('1.0.127')))
cards = re.findall(r'🍽️ June bee v285 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v285 공지 7개 국어 · 비한국어 한글 0건 · 한국어에 비서 모드·맛집 후기·[취소]/[확인]·설명서 방향 안내',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)]
      and all(k in cards[0] for k in ['비서 모드', '무료', 'ON/OFF', '맛집 후기', 'GPS', '800px', '[취소]', '[확인]', '오른쪽→왼쪽']), str(len(cards)))
check('v284 공지가 각 언어 맨 위 · 그 아래 v281·v280·v279 카드 그대로 7개 국어 · 순서 v282 < v281 < v280 < v279',
      all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v327 " % lg) in html for lg in LANGS)
      and html.count('🍽️ June bee v285 ') == 7 and html.count('✨ June bee v281 ') == 7 and html.count('✨ June bee v280 업데이트') == 7 and html.count('✨ June bee v279 업데이트') == 7
      and html.count('✨ June bee v278 업데이트') == 7
      and html.find('🍽️ June bee v285 ') < html.find('✨ June bee v281 ') < html.find('✨ June bee v280 업데이트') < html.find('✨ June bee v279 업데이트') < html.find('✨ June bee v278 업데이트'))
blocks_js = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js, err = True, ''
for bi, b in enumerate(blocks_js):
    try:
        esprima.parseScript(b)
    except Exception as e:  # noqa: BLE001
        ok_js = False
        err = 'block %d: %s' % (bi, str(e)[:140])
        break
check('esprima — 모든 <script> 문법 통과 (%d블록)' % len(blocks_js), ok_js, err)
if os.path.exists(ASSETS):
    check('index.html == android/app/src/main/assets/index.html 바이트 일치', open(ASSETS, 'rb').read() == open(path, 'rb').read())
else:
    check('android/app/src/main/assets/index.html 존재', False, '없음')

# =====================================================================
print('\n[② quickjs — V278_PHRASEBOOK 교정·보강 (161문장) · 태국어 슬래시 0]')
V278 = cut('  /* ==== v278 ', '  /* ==== /v278 ==== */', html)
H = 'var window = {};\n' + V278 + '\n'
Q1 = H + r'''
var out = {};
out.cnt = v278PhraseCount();
var badLang = 0, badKey = 0, thSlash = 0, hangul = 0, i, j;
var T = ['en','ja','zh','th','vi','es'], HG = /[\uAC00-\uD7AF]/;
for(i = 0; i < V278_PHRASEBOOK.length; i++){
  var e = V278_PHRASEBOOK[i];
  for(j = 0; j < T.length; j++){
    if(!e[T[j]] || !String(e[T[j]]).trim()) badLang++;
    if(T[j] !== 'ja' && T[j] !== 'zh' && HG.test(String(e[T[j]] || ''))) hangul++;
    if(v278PhraseLookup(e.ko, 'ko', T[j]) !== e[T[j]]) badKey++;
  }
  if(String(e.th || '').indexOf('/') >= 0) thSlash++;
}
out.badLang = badLang; out.badKey = badKey; out.thSlash = thSlash; out.hangul = hangul;
/* 교정된 표현 */
out.m1 = v278PhraseLookup('많이 맵지 않아요?', 'ko', 'en');
out.m2 = v278PhraseLookup('많이 맵지 않아요?', 'ko', 'ja');
out.m3 = v278PhraseLookup('많이 맵지 않아요?', 'ko', 'es');
out.g1 = v278PhraseLookup('여기까지 어떻게 가요?', 'ko', 'en');
out.g2 = v278PhraseLookup('여기까지 어떻게 가요?', 'ko', 'es');
out.b1 = v278PhraseLookup('이 버스 시내에 가요?', 'ko', 'en');
out.p1 = v278PhraseLookup('포장 돼요?', 'ko', 'es');
out.a1 = v278PhraseLookup('안 맵게 해 주세요', 'ko', 'vi');
out.c1 = v278PhraseLookup('여기서 가까워요?', 'ko', 'en');
out.c2 = v278PhraseLookup('거스름돈 주세요', 'ko', 'en');
out.c3 = v278PhraseLookup('몇 번 출구예요?', 'ko', 'en');
/* alias · 신규 문장 */
out.ali1 = v278PhraseLookup('조금만 깎아 주세요', 'ko', 'en');
out.ali2 = v278PhraseLookup('조금만 깎아 주실 수 있어요?', 'ko', 'ja');
out.ali3 = v278PhraseLookup('계산해요', 'ko', 'en');
out.ali4 = v278PhraseLookup('계산이요', 'ko', 'es');
out.ali5 = v278PhraseLookup('땅콩 알레르기가 있어요', 'ko', 'en');
out.ali6 = v278PhraseLookup('여권 잃어버렸어요', 'ko', 'ja');
out.ali7 = v278PhraseLookup('여기서 제일 가까운 약국이 어디예요?', 'ko', 'en');
out.ali8 = v278PhraseLookup('덜 달게 해 주실 수 있나요', 'ko', 'en');
out.new1 = v278PhraseLookup('배가 아파서 병원 가야 해요', 'ko', 'en');
out.new2 = v278PhraseLookup('이거 1인분만 되나요?', 'ko', 'en');
out.new3 = v278PhraseLookup('영수증에 중복 계산된 것 같아요', 'ko', 'en');
out.new4 = v278PhraseLookup('이거 뭐 들어 있어요?', 'ko', 'ja');
out.new5 = v278PhraseLookup('몇 번 버스를 타야 하나요?', 'ko', 'en');
out.new6 = v278PhraseLookup('수완나품 공항까지 미터기로 가 주세요', 'ko', 'zh');
out.new7 = v278PhraseLookup('카드 써도 돼요?', 'ko', 'en');
out.new8 = v278PhraseLookup('여기 앉아도 돼요?', 'ko', 'ja');
out.new9 = v278PhraseLookup('사진 찍어도 돼요?', 'ko', 'es');
/* 역방향 */
out.r1 = v278PhraseLookup('No change', 'en', 'ko');
out.r2 = v278PhraseLookup('ไม่มีทอน', 'th', 'ko');
out.r3 = v278PhraseLookup('Không có tiền lẻ', 'vi', 'ko');
out.r4 = v278PhraseLookup('Spicy okay?', 'en', 'ko');
out.r5 = v278PhraseLookup('Cash only, no card', 'en', 'ko');
out.r6 = v278PhraseLookup('領収書はいりますか', 'ja', 'ko');
out.r7 = v278PhraseLookup('お会計は別々ですか', 'ja', 'ko');
out.r8 = v278PhraseLookup('ご注文はお決まりですか', 'ja', 'ko');
out.r9 = v278PhraseLookup('Bao nhiêu tiền?', 'vi', 'ko');
out.r10 = v278PhraseLookup('No small change', 'en', 'ko');
out.r11 = v278PhraseLookup('Service charge 10% included', 'en', 'ko');
out.r12 = v278PhraseLookup('ใส่ผักชีไหมครับ', 'th', 'ko');
out.r13 = v278PhraseLookup("Isn't it very spicy?", 'en', 'ko');
out.r14 = v278PhraseLookup('얼마예요', 'en', 'ko');
out.r15 = v278PhraseLookup('No change', 'ko', 'en');
out.r16 = v278PhraseLookup('No change', 'en', 'ja');
JSON.stringify(out);
'''
try:
    q1 = json.loads(quickjs.Context().eval(Q1))
except Exception as exc:  # noqa: BLE001
    q1 = {}
    print('  quickjs(v280 phrasebook) 오류:', str(exc)[:400])
check('사전 175문장 (152 → 161 → 175) · 모든 문장 6개 언어 존재 · 비한국어 한글 0 · 키 중복/정규화 충돌 0 · 태국어 / 0건',
      q1.get('cnt') == 175 and q1.get('badLang') == 0 and q1.get('badKey') == 0 and q1.get('hangul') == 0 and q1.get('thSlash') == 0,
      str({k: q1.get(k) for k in ['cnt', 'badLang', 'badKey', 'hangul', 'thSlash']}))
check('많이 맵지 않아요? — 부정 의문문 교정 (en Isn\'t it very spicy? · ja 辛すぎませんか？ · es ¿No es muy picante?)',
      q1.get('m1') == "Isn't it very spicy?" and q1.get('m2') == '辛すぎませんか？' and q1.get('m3') == '¿No es muy picante?',
      str([q1.get('m1'), q1.get('m2'), q1.get('m3')]))
check('여기까지 어떻게 가요? → there 기준 · 이 버스 시내에 가요? → go downtown · 포장 돼요? es 비문 교정 · 안 맵게 vi 자연스럽게',
      q1.get('g1') == 'How do I get there?' and q1.get('g2') == '¿Cómo llego hasta allí?'
      and q1.get('b1') == 'Does this bus go downtown?' and q1.get('p1') == '¿Se puede pedir para llevar?'
      and q1.get('a1') == 'Không cay nhé',
      str([q1.get('g1'), q1.get('b1'), q1.get('p1'), q1.get('a1')]))
check('소소한 교정 — 여기서 가까워요? close to here · 거스름돈 Please give me my change · 몇 번 출구 Which exit number?',
      q1.get('c1') == 'Is it close to here?' and q1.get('c2') == 'Please give me my change' and q1.get('c3') == 'Which exit number?',
      str([q1.get('c1'), q1.get('c2'), q1.get('c3')]))
check('alias — 조금만 깎아 주세요(면도 오역 방지) · 계산해요/계산이요 · 땅콩 알레르기가 있어요 · 여권 잃어버렸어요 · 제일 가까운 약국 · 덜 달게 해 주실 수 있나요',
      q1.get('ali1') == 'Can you give me a discount?' and q1.get('ali2') == '少し安くしてください'
      and q1.get('ali3') == "I'd like to pay, please" and q1.get('ali4') == 'La cuenta, por favor'
      and q1.get('ali5') == "I'm allergic to peanuts" and q1.get('ali6') == 'パスポートをなくしました'
      and q1.get('ali7') == 'Where is the nearest pharmacy?' and q1.get('ali8') == 'Less sweet, please',
      str([q1.get(k) for k in ['ali1', 'ali3', 'ali5', 'ali6', 'ali7']]))
check('신규 문장 — 배가 아파서 병원 가야 해요 · 이거 1인분만 되나요? · 영수증에 중복 계산된 것 같아요 · 이거 뭐 들어 있어요? · 몇 번 버스를 타야 하나요? · 미터기 · 카드/앉아도/사진 찍어도 돼요?',
      q1.get('new1') == 'My stomach hurts, so I need to go to a hospital'
      and q1.get('new2') == 'Can I get just one portion of this?'
      and q1.get('new3') == 'I think this was charged twice on the receipt'
      and q1.get('new4') == 'これは何が入っていますか？'
      and q1.get('new5') == 'Which bus number do I need to take?'
      and q1.get('new6') == '请打表去素万那普机场'
      and q1.get('new7') == 'Can I use a card?' and q1.get('new8') == 'ここに座ってもいいですか？'
      and q1.get('new9') == '¿Puedo hacer una foto?',
      str([q1.get('new1'), q1.get('new2'), q1.get('new3'), q1.get('new4')]))

print('\n[③ quickjs — 역방향(외국어 → 한국어) 로컬 사전]')
check('역방향 상투문 — No change · ไม่มีทอน · Không có tiền lẻ → 거스름돈이 없어요 · No small change → 잔돈이 없어요',
      q1.get('r1') == '거스름돈이 없어요' and q1.get('r2') == '거스름돈이 없어요' and q1.get('r3') == '거스름돈이 없어요'
      and q1.get('r10') == '잔돈이 없어요', str([q1.get('r1'), q1.get('r2'), q1.get('r3')]))
check('역방향 — Spicy okay? → 매운 거 괜찮으세요? · Cash only, no card → 현금만 되고 카드는 안 돼요 · 領収書はいりますか → 영수증이 필요하신가요?',
      q1.get('r4') == '매운 거 괜찮으세요?' and q1.get('r5') == '현금만 되고 카드는 안 돼요'
      and q1.get('r6') == '영수증이 필요하신가요?', str([q1.get('r4'), q1.get('r5'), q1.get('r6')]))
check('역방향 — お会計は別々ですか → 계산은 따로 하시나요? · ご注文はお決まりですか → 주문하시겠어요? · Bao nhiêu tiền? → 얼마예요? · ใส่ผักชีไหมครับ → 고수 넣어 드릴까요?',
      q1.get('r7') == '계산은 따로 하시나요?' and q1.get('r8') == '주문하시겠어요?'
      and q1.get('r9') == '얼마예요?' and q1.get('r12') == '고수 넣어 드릴까요?',
      str([q1.get('r7'), q1.get('r8'), q1.get('r9'), q1.get('r12')]))
check('역방향 — Service charge 10% included → 서비스 요금이 포함돼 있어요 · 자동 역인덱스(영어 Isn\'t it very spicy? → 많이 맵지 않아요?)',
      q1.get('r11') == '서비스 요금 10%가 포함돼 있어요' and q1.get('r13') == '많이 맵지 않아요?',
      str([q1.get('r11'), q1.get('r13')]))
check('역방향 아닌 경우는 빈값 — 한국어→한국어 아님(얼마예요, en→ko) · 같은 방향(en→ja) · ko→en 의 외국어 문자열',
      q1.get('r14') == '' and q1.get('r15') == '' and q1.get('r16') == '')

print('\n[④ quickjs — 정규화·의문문 보강]')
Q2 = H + r'''
var out = {};
function f(s, p){ return v278FinalizeSpeech(s, 'ko', p || ''); }
function n(s){ return v278NormalizeKoSpeech(s); }
out.n1 = n('카드 돼여');
out.n2 = n('할인 돼여');
out.n3 = n('포장 돼여');
out.n4 = f('아파여');
out.n5 = f('배가 아파여');
out.n6 = n('이거 뭐 들었어요');
out.n7 = n('이게 뭐 들었어요?');
out.n8 = n('화장실 어디 있는지 알아요?');
out.n9 = n('화장실 어디');
out.n10 = n('화장실 어디 갔어요');
out.n11 = f('카드 써도 돼요');
out.n12 = f('여기 앉아도 돼요');
out.n13 = f('사진 찍어도 돼요');
out.n14 = f('화장실 가도 돼요');
out.n15 = f('도와줄 수 있어요');
out.n16 = f('택시 불러 줄 수 있어요');
out.n17 = f('진짜요');
out.n18 = f('정말요');
out.n19 = f('진짜');
out.fp1 = f('얼마 안 남았어요');
out.fp2 = f('뭐든지 다 있어요');
out.fp3 = f('어떻게든 해 볼게요');
out.fp4 = f('몇 가지 물어볼게요');
out.fp5 = f('그거 뭐든지 좋아요');
out.fp6 = f('얼마든지 괜찮아요');
out.rise = f('밥 먹었어', 'rising');
out.flat = f('밥 먹었어', 'flat');
JSON.stringify(out);
'''
try:
    q2 = json.loads(quickjs.Context().eval(Q2))
except Exception as exc:  # noqa: BLE001
    q2 = {}
    print('  quickjs(v280 normalize) 오류:', str(exc)[:400])
check('돼여→돼요 (카드 되나요? · 할인 돼요. · 포장 돼요.) · 아파여→아파요 (아파요. · 배가 아파요.)',
      q2.get('n1') == '카드 되나요?' and q2.get('n2') == '할인 돼요.' and q2.get('n3') == '포장 돼요.'
      and q2.get('n4') == '아파요.' and q2.get('n5') == '배가 아파요.',
      str([q2.get('n1'), q2.get('n2'), q2.get('n4')]))
check('이거 뭐 들었어요→이거 뭐 들어 있어요? (6개 언어 오역 방지) · 이게 뭐 들었어요? 도 그대로',
      q2.get('n6') == '이거 뭐 들어 있어요?' and q2.get('n7') == '이거 뭐 들어 있어요?', str([q2.get('n6'), q2.get('n7')]))
check('화장실 규칙 경계 — 「화장실 어디 있는지 알아요?」 중간 치환 없음(비문 방지) · 「화장실 어디」는 표준 문장 · 「화장실 어디 갔어요」는 건드리지 않음',
      q2.get('n8') == '화장실 어디 있는지 알아요?' and q2.get('n9') == '화장실이 어디예요?'
      and q2.get('n10') == '화장실 어디 갔어요?' , str([q2.get('n8'), q2.get('n9'), q2.get('n10')]))
check('의문문 — ~도 돼요(카드·여기 앉아도·사진 찍어도·화장실 가도) · ~ㄹ 수 있어요(도와줄·택시 불러 줄) · 진짜요/정말요 → ? 부착',
      q2.get('n11') == '카드 써도 돼요?' and q2.get('n12') == '여기 앉아도 돼요?' and q2.get('n13') == '사진 찍어도 돼요?'
      and q2.get('n14') == '화장실 가도 돼요?' and q2.get('n15') == '도와줄 수 있어요?' and q2.get('n16') == '택시 불러 줄 수 있어요?'
      and q2.get('n17') == '진짜예요?' and q2.get('n18') == '진짜예요?' and q2.get('n19') == '진짜예요?',
      str([q2.get('n11'), q2.get('n13'), q2.get('n15'), q2.get('n17')]))
check('의문사 거짓양성 예외 — 얼마 안 남았어요 · 뭐든지 다 있어요 · 어떻게든 해 볼게요 · 몇 가지 물어볼게요 · 그거 뭐든지 좋아요 · 얼마든지 괜찮아요 (모두 평서문)',
      all(q2.get('fp%d' % i) == s for i, s in enumerate([
          '얼마 안 남았어요.', '뭐든지 다 있어요.', '어떻게든 해 볼게요.', '몇 가지 물어볼게요.', '그거 뭐든지 좋아요.', '얼마든지 괜찮아요.'], 1)),
      str([q2.get('fp%d' % i) for i in range(1, 7)]))
check('억양 보정 유지 — rising 밥 먹었어? · flat 밥 먹었어.',
      q2.get('rise') == '밥 먹었어?' and q2.get('flat') == '밥 먹었어.')

print('\n[⑤ v259Prompt — 함정 규칙 · →ko 규칙]')
pr = func_src('v259Prompt')
check('v259Prompt — 깎다·빼다·공기·세우다·계산서·고수·들어 있다 함정 + 숫자/금액 보존 + 기존 몇 번 버스/지하철·타다 유지',
      '몇 번 버스/지하철' in pr and 'which bus/subway number' in pr and 'never "how many times"' in pr
      and '「타다」 for vehicles = take/ride' in pr and 'numbers and counters natural' in pr
      and '「깎다」 price = discount/lower, not shave' in pr and '「빼다」 food = leave out/without' in pr
      and '「공기」 = bowl of rice' in pr and '「세우다」 car = stop, not stand' in pr
      and '「계산서」 = bill/check' in pr and '「고수」 = cilantro' in pr and '「들어 있다」 = contain, not hear' in pr
      and 'Keep numbers, prices and names unchanged' in pr)
check('v259Prompt →ko — 해요체(반말 금지) · change=거스름돈/잔돈 · tiền=돈/값 · 会計=계산 · 領収書はいりますか · お決まりですか',
      "to === 'ko'" in pr and 'polite 해요체' in pr and 'no 반말' in pr and 'change = 거스름돈/잔돈' in pr
      and 'tiền = 돈/값' in pr and '会計 = 계산' in pr and '領収書はいりますか = 영수증이 필요하신가요?' in pr
      and 'お決まりですか' in pr)
Qp = "function v259LangName(c){ return ({ko:'Korean',en:'English',ja:'Japanese',zh:'Chinese',th:'Thai',vi:'Vietnamese',es:'Spanish'})[c] || c; }\n" + pr + r'''
var a = v259Prompt('여기에서 기차역으로 가려면 몇 번 A버스를 타야 하나요?', 'ko', 'en');
var b = v259Prompt('No change', 'en', 'ko');
JSON.stringify({ alen:a.length, a:a, blen:b.length, b:b });
'''
try:
    qp = json.loads(quickjs.Context().eval(Qp))
except Exception as exc:  # noqa: BLE001
    qp = {}
    print('  quickjs(v280 prompt) 오류:', str(exc)[:300])
check('quickjs — ko→en 프롬프트 900자 미만 · en→ko 에는 해요체·다의어 규칙 포함',
      isinstance(qp.get('alen'), int) and qp.get('alen', 9999) < 900
      and 'polite 해요체' in (qp.get('b') or '') and 'change = 거스름돈' in (qp.get('b') or ''),
      'len=%s' % qp.get('alen'))

# =====================================================================
print('\n[⑥ 코치마크 부채꼴 — 비서 화면 위쪽 펼침(-π/2) · 상단 26px clamp · z-index(부채꼴 > 말풍선)]')
v280css = cut('/* ==== v280 ', '/* ==== /v280 ==== */', html)
m_b = re.search(r'#v275Coach \.v275Bubble\{z-index:(\d+)\}', v280css)
m_f = re.search(r'#v275Coach \.v275Fan\{z-index:(\d+)\}', v280css)
m_i = re.search(r'#v275Coach \.v275FanItem\{z-index:(\d+)\}', v280css)
m_g = re.search(r'#v275Coach \.v275Finger\{z-index:(\d+)\}', v280css)
check('CSS z-index — .v275Fan·.v275FanItem·.v275Finger 가 .v275Bubble 보다 높다',
      bool(m_b and m_f and m_i and m_g) and int(m_f.group(1)) > int(m_b.group(1))
      and int(m_i.group(1)) > int(m_b.group(1)) and int(m_g.group(1)) > int(m_b.group(1)),
      str([m_b.group(1) if m_b else '', m_f.group(1) if m_f else '', m_i.group(1) if m_i else '', m_g.group(1) if m_g else '']))
show = func_src('v275CoachShow')
check('V280_COACH_FAN_TOP = 26 · 비서 화면(mode === as) fanBase = -Math.PI / 2 (위쪽) · 반지름 상단 clamp · fdy 상단 26px clamp · 말풍선 아래 여유(16px)',
      'var V280_COACH_FAN_TOP = 26;' in html
      and "if(mode === 'as') fanBase = -Math.PI / 2;" in show
      and 'if(mode === \'as\') fanR = Math.min(fanR, Math.max(34, ty - V280_COACH_FAN_TOP - 17));' in show
      and "fdy = Math.max((mode === 'as' ? V280_COACH_FAN_TOP : V277_COACH_FAN_PAD) - ty, Math.min(vh - V277_COACH_FAN_PAD - ty, fdy));" in show
      and 'var by = Math.min(vh - 64, ty + Math.max(r.height, 34) / 2 + 12);' in show
      and 'var fanBase = Math.atan2(vh / 2 - ty, vw / 2 - tx);' in show)

V275_SRC = html[html.find('  var V275_COACH_MS'):html.find("\n  try{ if(typeof window !== 'undefined') window.jb273")]
H275 = r'''
var __timers = []; function setTimeout(fn, ms){ __timers.push({ fn:fn, ms:ms }); return __timers.length; } function clearTimeout(id){}
var V215_I18N = {};
function v215T(k){ return 'T:' + k; }
var V273_SET_DAY_KEY = 'k_set', V273_AS_DAY_KEY = 'k_as', V273_SET_HINT_MAX = 4, V273_AS_HINT_MAX = 3;
var __days = {};
function v273InFirstDays(){ return true; }
function v273DayCount(k){ return { n: __days[k] || 0 }; }
function v273DayBump(k){ __days[k] = (__days[k] || 0) + 1; return __days[k]; }
function mk(id, rect){ var self = { id:id, hidden:true, offsetWidth:1, rect:rect || null, attrs:{}, handlers:{}, style:{ setProperty:function(k,v){ this[k]=v; } },
  classList:{ _s:{}, add:function(c){ this._s[c]=1; }, remove:function(c){ delete this._s[c]; }, contains:function(c){ return !!this._s[c]; } },
  addEventListener:function(ev, fn){ self.handlers[ev] = fn; }, getBoundingClientRect:function(){ return self.rect; } }; return self; }
var __aiRect = { left:20, top:200, width:96, height:96 };
var __els = {
  v275Coach: mk('v275Coach'), v275Finger: mk('v275Finger'), v275Bubble: mk('v275Bubble'),
  v275Ring: mk('v275Ring'), v275Ring2: mk('v275Ring2'),
  v275Fan0: mk('v275Fan0'), v275Fan1: mk('v275Fan1'), v275Fan2: mk('v275Fan2'),
  setBtn: mk('setBtn'), v205PrepToggle: mk('v205PrepToggle'),
  jbSplash: mk('jbSplash'), v271TrManual: mk('v271TrManual'), v271AsstManual: mk('v271AsstManual'),
  aiModal: mk('aiModal'), aiConnectModal: mk('aiConnectModal'), v265First: mk('v265First'), setModal: mk('setModal')
};
__els.jbSplash.hidden = true; __els.v271TrManual.hidden = true; __els.v271AsstManual.hidden = true;
__els.aiModal.hidden = false; __els.aiConnectModal.hidden = true; __els.v265First.hidden = true; __els.setModal.hidden = true;
function $(id){ return __els[id] || null; }
var __aiIco = mk('aiIco', __aiRect);
var document = { querySelector:function(sel){ return sel.indexOf('v205PrepToggle') >= 0 ? __aiIco : null; } };
var window = { innerWidth:360, innerHeight:640 };
'''
Q3 = H275 + V275_SRC + r'''
var out = {};
out.ok = v275CoachTry('as');
out.fan = [__els.v275Fan0.textContent, __els.v275Fan1.textContent, __els.v275Fan2.textContent];
out.fx = [__els.v275Fan0.style['--v275fx'], __els.v275Fan1.style['--v275fx'], __els.v275Fan2.style['--v275fx']];
out.fy = [__els.v275Fan0.style['--v275fy'], __els.v275Fan1.style['--v275fy'], __els.v275Fan2.style['--v275fy']];
out.bubTop = __els.v275Bubble.style.top;
out.bubLeft = __els.v275Bubble.style.left;
JSON.stringify(out);
'''
try:
    q3 = json.loads(quickjs.Context().eval(Q3))
except Exception as exc:  # noqa: BLE001
    q3 = {}
    print('  quickjs(v280 coach) 오류:', str(exc)[:300])


def px(v):
    try:
        return int(str(v).replace('px', ''))
    except Exception:  # noqa: BLE001
        return None


fxA = list(zip(q3.get('fx', []), q3.get('fy', [])))
check('quickjs: 비서 코치마크 — 🛂🏨🔒 부채꼴이 위쪽으로 펼쳐진다 (모든 fy < 0 · 화면 위 26px 안 · x 는 좌우로 퍼짐)',
      q3.get('ok') is True and q3.get('fan') == ['🛂', '🏨', '🔒'] and len(fxA) == 3
      and all(px(d[1]) is not None and px(d[1]) <= 0 for d in fxA)
      and all(26 <= 248 + px(d[1]) <= 640 - 24 for d in fxA)
      and all(24 <= 68 + px(d[0]) <= 360 - 24 for d in fxA)
      and min(px(d[0]) for d in fxA) < 0 < max(px(d[0]) for d in fxA),
      str(fxA))
check('quickjs: 말풍선은 아이콘 아래(248 + 48 + 12 = 308px)에 배치 — 부채꼴(위)과 겹치지 않고 z-index 도 낮다',
      q3.get('bubTop') == '308px' and q3.get('bubLeft') == '164px', str([q3.get('bubTop'), q3.get('bubLeft')]))

# =====================================================================
print('\n[⑦ SOS 사용 방법 강조 — 「SOS를 꾹 누르면」「긴급 문자가 바로 열려요」 7개 국어 · 홈화면 바로가기 버튼 · 음성 SOS 안내]')
sos = cut('<div id="sosModal" hidden>', '<!-- ==== /v158 🆘 긴급·대사관 ==== -->', html)
check('SOS 모달 안 #v280SosHow — #v280SosHowA·#v280SosHowB·#v280SosHowSub·#v280PinSosBtn·#v280PinSosMsg·#v280SosVoiceGuide·#v280SosVoiceNote',
      all(('id="%s"' % i) in sos for i in ['v280SosHow', 'v280SosHowA', 'v280SosHowB', 'v280SosHowSub', 'v280PinSosBtn', 'v280PinSosMsg', 'v280SosVoiceGuide', 'v280SosVoiceNote'])
      and '🆘 SOS를 꾹 누르면' in sos and '긴급 문자가 바로 열려요' in sos and '📌 홈화면에 SOS 바로가기 추가' in sos
      and sos.find('id="v280SosHow"') < sos.find('id="v215SosQuick"'))
check('큰 글씨·굵게·고대비 스타일 — .v280sosBig 22px / .v280sosBig2 25px · font-weight 950 · color #b91c1c / #991b1b · 다크 테마 색',
      '#v280SosHow .v280sosBig{margin:0;font-size:22px;font-weight:950;line-height:1.28;letter-spacing:-.4px;color:#b91c1c' in v280css
      and '#v280SosHow .v280sosBig2{font-size:25px;color:#991b1b' in v280css
      and 'html[data-theme="dark"] #v280SosHow .v280sosBig{color:#fecaca' in v280css
      and '#v280PinSosBtn{display:block;width:100%;min-height:46px' in v280css
      and '#v280SosVoiceGuide{margin:8px 0 0' in v280css)
for k, ko_sub in [('v280SosHowA', 'SOS를 꾹 누르면'), ('v280SosHowB', '긴급 문자가 바로 열려요'),
                  ('v280SosHowSub', '위치'), ('v280PinSosBtn', '홈화면에 SOS 바로가기 추가'),
                  ('v280PinSosOk', '홈 화면에 추가'), ('v280PinSosNo', '전원/측면 버튼 두 번 누르기'),
                  ('v280PinSosWeb', '앱에서만'), ('v280SosVoiceGuide', '전원/측면 버튼 두 번 누르기'),
                  ('v280SosVoiceNote', '음성 SOS'), ('v280BigTapClose', '화면을 누르거나')]:
    row = cut('    ' + k + ':{', '},', html)
    langs = re.findall(r"(?:^|[{,\s])(ko|en|ja|zh|th|vi|es):'((?:[^'\\]|\\.)*)'", row)
    d = dict(langs)
    ok = set(d.keys()) == set(LANGS) and all(d.get(l) for l in LANGS)
    check('i18n %s — 7개 국어 · 비한국어 한글 0 · 한국어에 「%s」' % (k, ko_sub),
          ok and not any(HANGUL.search(d[l]) for l in LANGS[1:]) and ko_sub in d.get('ko', ''),
          str(len(d)) + (' ' + str([d[l] for l in LANGS if d.get(l) and HANGUL.search(d[l])][:1]) if ok else ''))

# v280SosPaint · v280PinSosShortcut quickjs
v280js = cut('  /* ==== v280 ', '  /* ==== /v280 ==== */', html[html.find('  /* ==== /v278 ==== */'):] if False else html)
# v278 다음에 있는 v280 JS 블록 (첫 /* ==== v280 는 CSS 블록이므로 JS 쪽은 'function v280BigTapHint' 부터)
i_js = html.find('  function v280BigTapHint(')
j_js = html.find('  /* ==== /v280 ==== */', i_js)
v280js = html[i_js:j_js]
Q4 = r'''
var __els = {};
function el(id){ if(!__els[id]) __els[id] = { id:id, textContent:'', hidden:true, style:{}, addEventListener:function(ev, fn){ this['on_' + ev] = fn; } }; return __els[id]; }
var document = { getElementById:function(id){ return el(id); } };
var location = { search:'' };
var __toasts = []; function toast(m){ __toasts.push(String(m)); }
function v215T(k){ return 'T:' + k; }
var AND = null;
function sosOpen(cc){ el('sosModal').hidden = false; el('sosModal').opened = cc; return true; }
function jbSplashHide(){ el('jbSplash').hidden = true; }
''' + v280js + r'''
var out = {};
out.paint = v280SosPaint();
out.a = el('v280SosHowA').textContent; out.b = el('v280SosHowB').textContent; out.btn = el('v280PinSosBtn').textContent;
AND = { pinSosShortcut:function(){ return 'ok'; } };
out.p1 = v280PinSosShortcut(); out.m1 = el('v280PinSosMsg').textContent;
AND = { pinSosShortcut:function(){ return 'unsupported'; } };
out.p2 = v280PinSosShortcut(); out.m2 = el('v280PinSosMsg').textContent;
AND = null;
out.p3 = v280PinSosShortcut(); out.m3 = el('v280PinSosMsg').textContent;
el('v271TrManual').hidden = false; el('v265First').hidden = false; el('sosModal').hidden = true;
out.open1 = v280OpenSosFromShortcut();
out.modalHidden = el('sosModal').hidden; out.splashHidden = el('jbSplash').hidden;
out.manHidden = el('v271TrManual').hidden && el('v265First').hidden;
JSON.stringify(out);
'''
try:
    q4 = json.loads(quickjs.Context().eval(Q4))
except Exception as exc:  # noqa: BLE001
    q4 = {}
    print('  quickjs(v280 sos) 오류:', str(exc)[:400])
check('quickjs: v280SosPaint — 7개 국어 키(v215T)로 큰 문구·버튼을 칠한다',
      q4.get('paint') is True and q4.get('a') == 'T:v280SosHowA' and q4.get('b') == 'T:v280SosHowB' and q4.get('btn') == 'T:v280PinSosBtn',
      str([q4.get('a'), q4.get('b'), q4.get('btn')]))
check('quickjs: v280PinSosShortcut — ok → v280PinSosOk · unsupported → v280PinSosNo · 웹(AND 없음) → v280PinSosWeb (메시지·토스트)',
      q4.get('p1') == 'ok' and q4.get('m1') == 'T:v280PinSosOk'
      and q4.get('p2') == 'unsupported' and q4.get('m2') == 'T:v280PinSosNo'
      and q4.get('p3') == 'web' and q4.get('m3') == 'T:v280PinSosWeb',
      str([q4.get('p1'), q4.get('m1'), q4.get('p3'), q4.get('m3')]))
check('quickjs: v280OpenSosFromShortcut — 스플래시·설명서를 건너뛰고 SOS 모달을 바로 연다',
      q4.get('open1') is True and q4.get('modalHidden') is False and q4.get('splashHidden') is True and q4.get('manHidden') is True)
check('JS 배선 — v280SosPaint 호출(sosOpen·v223SosPaint) · 버튼 클릭 → v280PinSosShortcut · ?sos=1 부트 체크 · window.jb280OpenSosFromShortcut',
      'function v280SosPaint(' in html and 'function v280PinSosShortcut(' in html and 'function v280OpenSosFromShortcut(' in html
      and "try{ if(typeof v280SosPaint === 'function') v280SosPaint(); }catch(e280o){}" in html
      and "try{ if(typeof v280SosPaint === 'function') v280SosPaint(); }catch(e280s){}" in html
      and "window.jb280OpenSosFromShortcut = v280OpenSosFromShortcut;" in html
      and '/(?:^|[?&])sos=1(?:&|$)/.test(q)' in html
      and "btn.addEventListener('click', function(){ v280PinSosShortcut(); });" in html)

print('\n[⑧ Android — pinSosShortcut (Pinned Shortcut) + 딥링크(?sos=1 · junebee://sos · extra)]')
check('MainActivity — @JavascriptInterface pinSosShortcut(): ShortcutManager·isRequestPinShortcutSupported·ShortcutInfo.Builder·requestPinShortcut·Icon.createWithResource(R.mipmap.ic_launcher)',
      'fun pinSosShortcut(): String' in MAIN_KT and 'requestPinShortcut(info, null)' in MAIN_KT
      and 'mgr.isRequestPinShortcutSupported' in MAIN_KT and 'ShortcutInfo.Builder(this@MainActivity, SOS_SHORTCUT_ID)' in MAIN_KT
      and 'Icon.createWithResource(this@MainActivity, R.mipmap.ic_launcher)' in MAIN_KT
      and 'Build.VERSION_CODES.O' in MAIN_KT and 'ShortcutManager' in MAIN_KT)
check('MainActivity — 바로가기 인텐트는 junebee://sos?sos=1 · EXTRA_SOS_SHORTCUT · ACTION_VIEW · SINGLE_TOP/CLEAR_TOP',
      'const val SOS_SHORTCUT_URI = "junebee://sos?sos=1"' in MAIN_KT and 'const val EXTRA_SOS_SHORTCUT = "jb_sos_shortcut"' in MAIN_KT
      and 'data = Uri.parse(SOS_SHORTCUT_URI)' in MAIN_KT and 'putExtra(EXTRA_SOS_SHORTCUT, true)' in MAIN_KT
      and 'putExtra("sos", "1")' in MAIN_KT and 'Intent.FLAG_ACTIVITY_SINGLE_TOP or Intent.FLAG_ACTIVITY_CLEAR_TOP' in MAIN_KT)
check('MainActivity — onCreate·onNewIntent 에서 sosShortcutFromIntent · onPageFinished → deliverSosShortcut · ?sos=1 로 페이지 열기 · window.jb280OpenSosFromShortcut 호출',
      'sosShortcutFromIntent(intent)' in MAIN_KT and MAIN_KT.count('sosShortcutFromIntent(intent)') >= 2
      and 'ui.postDelayed({ deliverSosShortcut() }, 600)' in MAIN_KT
      and 'webView.loadUrl(if (pendingSosShortcut) PAGE_URL + "?sos=1" else PAGE_URL)' in MAIN_KT
      and 'window.jb280OpenSosFromShortcut' in MAIN_KT and 'getQueryParameter("sos") == "1"' in MAIN_KT
      and 'intent.getBooleanExtra(EXTRA_SOS_SHORTCUT, false)' in MAIN_KT)
check('AndroidManifest — junebee://sos VIEW/DEFAULT/BROWSABLE intent-filter',
      '<data android:scheme="junebee" android:host="sos" />' in MANIFEST_TXT
      and 'android.intent.action.VIEW' in MANIFEST_TXT and 'android.intent.category.BROWSABLE' in MANIFEST_TXT)
check('JS Native 래퍼 — window.AndroidBridge.pinSosShortcut → Native.pinSosShortcut (문자열 ok/unsupported/failed)',
      "Native.pinSosShortcut = function(){ try{ return String(B.pinSosShortcut() || ''); }catch(e){ return 'failed'; } };" in html)

print('\n[⑨ SOS 긴급 카드 4장 → sosModal 위 전체화면 큰 글씨 (#bigShowModal) · 탭/✕ 닫기]')
check('openBigShow / closeBigShow 를 IIFE 밖(window)으로 노출 — 예전에는 안쪽에만 있어 sosShowCard 가 못 찾았다',
      'window.openBigShow = openBigShow; window.closeBigShow = closeBigShow;' in html
      and 'window.jbBigShow = { open:openBigShow, close:closeBigShow };' in html)
sc = func_src('sosShowCard')
check('sosShowCard — 전역 openBigShow 를 찾아 전체화면(text, card.ko, lang, false, true) 호출 (탭 닫기 플래그 true)',
      'var _obs = (typeof openBigShow === \'function\') ? openBigShow : window.openBigShow;' in sc
      and '_obs(text, card.ko, lang, false, true);' in sc and 'if(typeof _obs !== \'function\') return false;' in sc)
check('CSS — #bigShowModal.v280soscard z-index 2100 !important (> #sosModal 1390 · > PIN 1700) · 큰 글씨 54px',
      '#bigShowModal.v280soscard{z-index:2100 !important}' in v280css and '#sosModal{position:fixed;inset:0;z-index:1390' in html
      and '#bigShowModal.v280soscard #bigShowText{font-size:var(--bs-size,54px)}' in v280css)
def inner_func(name):
    i = html.find('\n    function ' + name + '(')
    if i < 0:
        return ''
    j = html.find('\n    function ', i + 5)
    k = html.find('\n    /* ', i + 5)
    ends = [x for x in [j, k, len(html)] if x > 0]
    return html[i:min(ends)]


obs = inner_func('openBigShow')
cbs = inner_func('closeBigShow')
check('openBigShow/closeBigShow — tapClose 플래그 · .v280soscard 클래스 · #bigShowHint 를 v280BigTapClose 로 바꿨다가 닫을 때 복원',
      'function openBigShow(foreign, home, lang, live, tapClose){' in obs
      and 'bsTapClose = !!tapClose;' in obs and "bsModal.classList.add('v280soscard')" in obs
      and 'bsHintSaved = String(bsHint.textContent || \'\')' in obs and 'v280BigTapHint' in obs
      and "bsModal.classList.remove('v280soscard')" in cbs and 'bsHint.textContent = bsHintSaved' in cbs and 'bsTapClose = false;' in cbs)
check('탭으로 닫기 — #bigShowBar(버튼 줄) 제외 화면 클릭 시 closeBigShow (번역 큰 화면은 예전처럼 ✕ 로만)',
      "if(!bsTapClose) return;" in html and "t.closest && t.closest('#bigShowBar')" in html
      and "if(bsModal) bsModal.addEventListener('click', function(ev){" in html and 'closeBigShow();' in html)
check('v280BigTapHint — v280BigTapClose 7개 국어 반환 함수',
      'function v280BigTapHint()' in html and "return v215T('v280BigTapClose');" in html)

# quickjs sosShowCard 호출 확인
Q5 = r'''
var out = {};
function $(id){ if(id === 'bigShowModal') return { hidden:true }; if(id === 'out') return { textContent:'', classList:{ contains:function(){ return false; } } }; return null; }
var __calls = [];
function openBigShow(foreign, home, lang, live, tapClose){ __calls.push(['big', foreign, home, lang, live, tapClose]); }
function stopSpeak(){}
function speakText(t, l, cb, o){ __calls.push(['speak', t, l]); }
function openBigShowOrder(){}
var SOS_CARDS = [{ key:'hospital', ko:'병원', icon:'🏥' }];
function sosCardLang(){ return 'th'; }
function sosCardText(card, lang){ return 'โรงพยาบาล'; }
''' + sc + r'''
out.ret = sosShowCard('hospital');
out.calls = __calls;
out.miss = sosShowCard('nope');
JSON.stringify(out);
'''
try:
    q5 = json.loads(quickjs.Context().eval(Q5))
except Exception as exc:  # noqa: BLE001
    q5 = {}
    print('  quickjs(v280 sos card) 오류:', str(exc)[:300])
check('quickjs: sosShowCard(hospital) — openBigShow(태국어 문장, 병원, th, false, true) 호출 + 읽어 주기 · 없는 키는 false',
      q5.get('ret') is True and (q5.get('calls') or [[]])[0] == ['big', 'โรงพยาบาล', '병원', 'th', False, True]
      and ['speak', 'โรงพยาบาล', 'th'] in (q5.get('calls') or []) and q5.get('miss') is False,
      str(q5.get('calls'))[:200])

# =====================================================================
print('\n[⑩ AI 튜터 — ```json 껍데기 제거 · maxTokens 상향 · 내 말풍선 2번 중복 차단]')
pl = func_src('v265CallParseEnKo')
Q6 = pl + r'''
var out = {};
out.ok = v265CallParseEnKo('{"en":"Hi! How was your day?","ko":"안녕하세요! 오늘 하루는 어땠어요?"}');
out.plain = v265CallParseEnKo('  Just a plain reply  ');
out.fence = v265CallParseEnKo('```json\n{"en":"That sounds fun! What did you eat?","ko":"재미있겠다! 뭐 먹었어?"}');
out.trunc = v265CallParseEnKo('```json {"en":"What are you doing? I am just relaxing at home and thinking about');
out.shell = v265CallParseEnKo('```json {');
out.shell2 = v265CallParseEnKo('{"en":');
out.empty = v265CallParseEnKo('');
JSON.stringify(out);
'''
try:
    q6 = json.loads(quickjs.Context().eval(Q6))
except Exception as exc:  # noqa: BLE001
    q6 = {}
    print('  quickjs(v280 tutor parse) 오류:', str(exc)[:300])
check('v265CallParseEnKo — 정상 JSON · 평문 유지 · ```json 코드펜스 제거 후 en/ko 추출',
      (q6.get('ok') or {}).get('en') == 'Hi! How was your day?' and (q6.get('ok') or {}).get('ko') == '안녕하세요! 오늘 하루는 어땠어요?'
      and (q6.get('plain') or {}).get('en') == 'Just a plain reply'
      and (q6.get('fence') or {}).get('en') == 'That sounds fun! What did you eat?' and (q6.get('fence') or {}).get('ko') == '재미있겠다! 뭐 먹었어?',
      str(q6.get('ok')) + ' ' + str(q6.get('fence')))
check('v265CallParseEnKo — 잘린 JSON 이어도 "en" 값만 살리고 ```json { · "en": 같은 껍데기는 말풍선에 남기지 않는다 (빈 껍데기 → 빈 값)',
      (q6.get('trunc') or {}).get('en') == 'What are you doing? I am just relaxing at home and thinking about'
      and '```' not in (q6.get('trunc') or {}).get('en', '') and not (q6.get('trunc') or {}).get('en', '').startswith('{')
      and (q6.get('shell') or {}).get('en') == '' and (q6.get('shell2') or {}).get('en') == '' and (q6.get('empty') or {}).get('en') == '',
      str([q6.get('trunc'), q6.get('shell'), q6.get('shell2')]))
say = func_src('v265CallUserSay')
check('AI 튜터 maxTokens 상향 — 시작 600 · 답장 600 · 교정 카드 1600 (JSON+한글 번역이 잘리지 않게)',
      'callAiProvider(v265CallStartPrompt(), null, { maxTokens: 600 })' in html
      and 'callAiProvider(v265CallReplyPrompt(text), null, { maxTokens: 600 })' in say
      and 'callAiProvider(v265CallFinishPrompt(), null, { maxTokens: 1600 })' in func_src('v265CallFinish'))
check('v265CallUserSay — 같은 내 말 2.5초 안 중복 차단 (lastUserNorm · lastUserAt · 2500) · v265CallOpen 에서 초기화',
      'v265Call.lastUserNorm === v280Norm' in say and '(v280Now - (v265Call.lastUserAt || 0)) < 2500' in say
      and 'v265Call.lastUserNorm = v280Norm; v265Call.lastUserAt = v280Now;' in say
      and "v265Call.lastUserNorm = ''; v265Call.lastUserAt = 0;" in func_src('v265CallOpen'))
check('v265CallUserSay — 임시 말풍선이 같은 말이면 정식으로 승격(v280Promoted)해 보라색 말풍선이 2번 쌓이지 않는다',
      'var v280Pe = v265Call.partialEl, v280Promoted = false;' in say
      and "v280Pe.classList.remove('partial')" in say
      and "if(v280Pt && v280Pt.replace(/\\s+/g, ' ').toLowerCase() === text.replace(/\\s+/g, ' ').toLowerCase()) v280Promoted = true;" in say
      and "if(!v280Promoted){" in say and "v265CallAddSub('user', text, '', false, '');" in say)

print('\n' + '=' * 74)
if fails:
    print('v280 실패 %d / %d' % (len(fails), checks[0]))
    for x in fails:
        print('  -', x)
    sys.exit(1)
print('v280 %d개 검사 전부 통과 ✅' % checks[0])
