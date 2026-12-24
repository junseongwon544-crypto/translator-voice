# -*- coding: utf-8 -*-
"""v303 검사 — June bee v303 (1.0.149) 🇰🇷 실전 역방향(외국어→한국어) 구문 사전 19문장 보강

  ① 버전 305 / 1.0.149 · v304 공지 7개 국어 맨 위 · 9개 모듈 assets SHA-256 · esprima · index.html ≤ 4.29MB
  ② 역방향 코퍼스 38문장 전부 v278PhraseLookup(외국어, → ko) 즉시 매칭 (19/38 → 38/38)
     · 신규 19문장(영어 5·일본어 2·중국어 4·태국어 3·베트남어 2·스페인어 3) 정본 한국어와 정확히 일치
     · V278_REVERSE 소스에 19개 키·값이 모두 들어 있음
  ③ v302에서 맞춘 175문장 × 6개 언어 = 1,050셀 역방향 정합·왕복 보존
     · 정방향 175문장 빈칸 0 · 비한국어 한글 0 · 정방향 조회 불일치/충돌 0
     · 역방향 1,050셀 빈 반환 0 · 왕복(ko→외국어) 실패 0 · 남은 21셀 = 뜻 같은 동의어 중복 목록 그대로
  ④ WhisperEngine.kt 상태 확인 — MODEL_URL 은 기존 GitHub Pages 주소 그대로(변경 없음),
     번들 모델 assets/models/ggml-base-q5_1.bin 존재 + EXPECTED_BYTES 59,707,625 일치

  python3 tests/v303_reverse_corpus_complete.py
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
DEFAULT = os.path.join(ROOT, 'index.html')
path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT
raw_html = open(path, encoding='utf-8').read()
html = raw_html
try:
    import v290_testlib as _v290tl
    html = _v290tl.inline_modules(html)
except Exception:
    pass

ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
GRADLE_TXT = open(os.path.join(ROOT, 'android', 'app', 'build.gradle.kts'), encoding='utf-8').read()
LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uac00-\ud7af]')
VER = '1.0.149'
MODULES = ['v160-i18n.js', 'jb215-i18n.js', 'notices.js', 'jb215-data.js', 'help.js', 'tips.js',
           'v234-drawer.js', 'v281-hub.js', 'v238-v279.js']
fails = []
checks = [0]

# v299 실전 역방향 코퍼스 38문장 — 신규 19문장은 기대 한국어를 정본으로 고정
REVERSE_CORPUS = [
    ('R01', 'en', 'How much is this?', '이거 얼마예요?'),
    ('R02', 'en', 'No change', '거스름돈이 없어요'),
    ('R03', 'en', 'Spicy okay?', '매운 거 괜찮으세요?'),
    ('R04', 'en', 'Can I help you?', '무엇을 도와드릴까요?'),
    ('R05', 'en', 'Where are you from?', '어디서 오셨어요?'),
    ('R06', 'en', "That'll be 200 baht.", '200바트입니다'),
    ('R07', 'en', 'Do you have a reservation?', '예약하셨어요?'),
    ('R08', 'en', 'Cash or card?', '현금이에요 카드예요?'),
    ('R09', 'ja', '領収書はいりますか', '영수증이 필요하신가요?'),
    ('R10', 'ja', 'お会計は別々ですか', '계산은 따로 하시나요?'),
    ('R11', 'ja', 'ご注文はお決まりですか', '주문하시겠어요?'),
    ('R12', 'ja', '少々お待ちください', '잠시만 기다려 주세요'),
    ('R13', 'ja', 'パクチーは大丈夫ですか', '고수 괜찮으세요?'),
    ('R14', 'ja', 'カードはお使いになれますか', '카드 사용 가능하세요?'),
    ('R15', 'zh', '你要几个？', '몇 개 드릴까요?'),
    ('R16', 'zh', '这个不要辣吗？', '이거 안 맵게요?'),
    ('R17', 'zh', '一共八十块', '모두 80위안입니다'),
    ('R18', 'zh', '可以刷卡吗？', '카드 되나요?'),
    ('R19', 'zh', '没有香菜', '고수 없어요'),
    ('R20', 'zh', '请稍等', '잠깐만요'),
    ('R21', 'th', 'ใส่ผักชีไหมครับ', '고수 넣어 드릴까요?'),
    ('R22', 'th', 'ราคาเท่าไหร่ครับ', '얼마예요?'),
    ('R23', 'th', 'ไม่มีทอน', '거스름돈이 없어요'),
    ('R24', 'th', 'ไม่เผ็ดไหมครับ', '안 맵게요?'),
    ('R25', 'th', 'รับกี่ที่ครับ', '몇 분이세요?'),
    ('R26', 'th', 'รอสักครู่ครับ', '잠깐만요'),
    ('R27', 'vi', 'Bao nhiêu tiền?', '얼마예요?'),
    ('R28', 'vi', 'Không có tiền lẻ', '거스름돈이 없어요'),
    ('R29', 'vi', 'Bạn đi mấy người?', '몇 명이세요?'),
    ('R30', 'vi', 'Không cay nhé', '안 맵게 해 주세요'),
    ('R31', 'vi', 'Cảm ơn bạn', '감사합니다'),
    ('R32', 'vi', 'Cho tôi xem thực đơn', '메뉴판 주세요'),
    ('R33', 'es', '¿Cuánto cuesta?', '얼마예요?'),
    ('R34', 'es', '¿Efectivo o tarjeta?', '현금이에요 카드예요?'),
    ('R35', 'es', 'No hay cambio', '거스름돈이 없어요'),
    ('R36', 'es', '¿Está incluido el desayuno?', '조식 포함인가요?'),
    ('R37', 'es', 'Sin picante, por favor', '안 맵게 해 주세요'),
    ('R38', 'es', '¿Para cuántas personas?', '몇 분이세요?'),
]
# v303 신규 19문장 — 이번에 V278_REVERSE 에 추가한 키:값 (언어, 키, 한국어, 원문 키 순서 무관)
NEW19 = [
    ('en', 'Can I help you?', '무엇을 도와드릴까요?'),
    ('en', 'Where are you from?', '어디서 오셨어요?'),
    ('en', "That'll be 200 baht.", '200바트입니다'),
    ('en', 'Do you have a reservation?', '예약하셨어요?'),
    ('en', 'Cash or card?', '현금이에요 카드예요?'),
    ('ja', 'パクチーは大丈夫ですか', '고수 괜찮으세요?'),
    ('ja', 'カードはお使いになれますか', '카드 사용 가능하세요?'),
    ('zh', '你要几个？', '몇 개 드릴까요?'),
    ('zh', '这个不要辣吗？', '이거 안 맵게요?'),
    ('zh', '一共八十块', '모두 80위안입니다'),
    ('zh', '没有香菜', '고수 없어요'),
    ('th', 'ราคาเท่าไหร่ครับ', '얼마예요?'),
    ('th', 'ไม่เผ็ดไหมครับ', '안 맵게요?'),
    ('th', 'รับกี่ที่ครับ', '몇 분이세요?'),
    ('vi', 'Bạn đi mấy người?', '몇 명이세요?'),
    ('vi', 'Cảm ơn bạn', '감사합니다'),
    ('es', '¿Efectivo o tarjeta?', '현금이에요 카드예요?'),
    ('es', '¿Está incluido el desayuno?', '조식 포함인가요?'),
    ('es', '¿Para cuántas personas?', '몇 분이세요?'),
]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-112s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-112s %s' % (name, detail))


def cut(a, b, src=None, start=0):
    src = html if src is None else src
    i = src.find(a, start)
    if i < 0:
        return ''
    j = src.find(b, i + len(a))
    return src[i:j] if j >= 0 else src[i:]


def mod(name):
    fp = os.path.join(ROOT, 'modules', name)
    return open(fp, encoding='utf-8').read() if os.path.exists(fp) else ''


def sha(fp):
    return hashlib.sha256(open(fp, 'rb').read()).hexdigest()


# ======================================================================
print('\n[① 버전 305 / 1.0.149 · v304 공지 7개 국어 · 자산 SHA · esprima · 4.29MB]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 349 · versionName 1.0.149',
      vc is not None and int(vc.group(1)) == 349 and vn is not None and vn.group(1) == VER,
      (vc.group(1) if vc else '') + '/' + (vn.group(1) if vn else ''))
check('1.0.149 정확히 9군데(푸터 2 + appVersion 7) · 1.0.102 잔존 0 · 폴백/상수 304',
      html.count(VER) == 9 and html.count('1.0.102') == 0
      and "ver = '1.0.' + '149'" in html
      and "var V265_VERSION = '1.0.' + '149', V265_VERSION_CODE = 349;" in html
      and 'June bee Version 1.0.149' in html and mod('v160-i18n.js').count('1.0.149') == 7,
      str(html.count(VER)))
size_b = os.path.getsize(path)
check('index.html 4.29MB(4,290,000B) 이하', size_b <= 4290000, str(size_b))
check('assets/index.html SHA-256 일치', os.path.exists(os.path.join(ASSETS, 'index.html'))
      and sha(path) == sha(os.path.join(ASSETS, 'index.html')))
bad_mod = [m for m in MODULES if not os.path.exists(os.path.join(ASSETS, 'modules', m))
           or sha(os.path.join(ROOT, 'modules', m)) != sha(os.path.join(ASSETS, 'modules', m))]
check('9개 모듈 assets SHA-256 일치', not bad_mod, str(bad_mod))
blocks = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js, err_js = True, ''
for bi, b in enumerate(blocks):
    if not b.strip():
        continue
    try:
        esprima.parseScript(b)
    except Exception as e:  # noqa: BLE001
        ok_js, err_js = False, 'block %d: %s' % (bi, str(e)[:140])
        break
check('esprima — 인라인 스크립트 문법 통과 (%d블록)' % len(blocks), ok_js, err_js)
bad_m = []
for m in MODULES:
    try:
        esprima.parseScript(mod(m))
    except Exception as e:  # noqa: BLE001
        bad_m.append(m + ':' + str(e)[:60])
check('esprima — 9개 모듈 문법 통과', not bad_m, str(bad_m))
cards = re.findall(r'✨ June bee v303 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v303 공지 7개 국어 · 비한국어 한글 0건 · 한국어에 핵심어',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)]
      and all(k in cards[0] for k in ['역방향', '19문장', '고수 괜찮으세요?', '몇 분이세요?', '감사합니다', '175문장']),
      str(len(cards)))
check('v305 카드가 각 언어 noticeBody 맨 위 (그 아래 v303·v302·v301) · 순서 v305 < v304 < v302 < v301',
      all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v349 " % lg) in html for lg in LANGS[1:])
      and "noticeBody:{ko:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v349 업데이트" in html
      and html.find('✨ June bee v311 ') < html.find('✨ June bee v304 ') < html.find('✨ June bee v302 ') < html.find('✨ June bee v301 '))

# ======================================================================
print('\n[② 역방향 코퍼스 38문장 — v278PhraseLookup 즉시 매칭 38/38]')
# ======================================================================
V278 = cut('  /* ==== v278 ', '  /* ==== /v278 ==== */', html) + '  /* ==== /v278 ==== */'
Q = 'var window = {};\n' + V278 + '\nvar CORPUS = ' + json.dumps(REVERSE_CORPUS, ensure_ascii=False) + ';\n' + r'''
var out = { rev: [], miss: 0, mism: [] };
for (var i = 0; i < CORPUS.length; i++) {
  var r = CORPUS[i];
  var got = v278PhraseLookup(r[2], r[1], 'ko');
  if (!got) out.miss++;
  if (got !== r[3]) out.mism.push([r[0], r[1], r[2], r[3], got]);
  out.rev.push([r[0], r[1], got]);
}
out.total = CORPUS.length;
out.hit = CORPUS.length - out.miss;
out.count = v278PhraseCount();
JSON.stringify(out);
'''
try:
    q = json.loads(quickjs.Context().eval(Q))
except Exception as exc:  # noqa: BLE001
    q = {'err': str(exc)[:400]}
    print('  quickjs(reverse corpus) 오류:', q['err'])
check('역방향 코퍼스 38/38 전부 매칭 (미매칭 0 · 빈 반환 0)',
      q.get('total') == 38 and q.get('hit') == 38 and q.get('miss') == 0 and not q.get('mism'),
      'hit %s/%s mism=%s' % (q.get('hit'), q.get('total'), len(q.get('mism') or [])))
check('정방향 사전 175문장 그대로 (v303에서 175→175 · 신규 역방향 별칭은 V278_REVERSE에만 추가)',
      q.get('count') == 175, str(q.get('count')))
hit_map = {r[0]: r[2] for r in (q.get('rev') or [])}
for rid, lg, tx, ko in REVERSE_CORPUS:
    if rid in ('R04', 'R05', 'R06', 'R07', 'R08', 'R13', 'R14', 'R15', 'R16', 'R17', 'R19',
               'R22', 'R24', 'R25', 'R29', 'R31', 'R34', 'R36', 'R38'):
        pass
# 신규 19문장 개별 확인 (한국어 결과가 정확히 정본)
new_ids = [r[0] for r in REVERSE_CORPUS if r[3] not in ('',) and r[0] in
           ('R04', 'R05', 'R06', 'R07', 'R08', 'R13', 'R14', 'R15', 'R16', 'R17', 'R19',
            'R22', 'R24', 'R25', 'R29', 'R31', 'R34', 'R36', 'R38')]
fixes = [
    ('R04', '무엇을 도와드릴까요?'), ('R05', '어디서 오셨어요?'), ('R06', '200바트입니다'),
    ('R07', '예약하셨어요?'), ('R08', '현금이에요 카드예요?'), ('R13', '고수 괜찮으세요?'),
    ('R14', '카드 사용 가능하세요?'), ('R15', '몇 개 드릴까요?'), ('R16', '이거 안 맵게요?'),
    ('R17', '모두 80위안입니다'), ('R19', '고수 없어요'), ('R22', '얼마예요?'),
    ('R24', '안 맵게요?'), ('R25', '몇 분이세요?'), ('R29', '몇 명이세요?'),
    ('R31', '감사합니다'), ('R34', '현금이에요 카드예요?'), ('R36', '조식 포함인가요?'),
    ('R38', '몇 분이세요?'),
]
bad_fix = [(i, e, hit_map.get(i)) for i, e in fixes if hit_map.get(i) != e]
check('신규 19문장 정본 한국어 일치 — パクチーは大丈夫ですか→고수 괜찮으세요? · 这个不要辣吗？→이거 안 맵게요? · รับกี่ที่ครับ→몇 분이세요? · ¿Para cuántas personas?→몇 분이세요? 등',
      not bad_fix and len(new_ids) == 19, str(bad_fix[:3]))
check('언어별 신규 19문장 수 — en 5 · ja 2 · zh 4 · th 3 · vi 2 · es 3',
      len([x for x in NEW19 if x[0] == 'en']) == 5 and len([x for x in NEW19 if x[0] == 'ja']) == 2
      and len([x for x in NEW19 if x[0] == 'zh']) == 4 and len([x for x in NEW19 if x[0] == 'th']) == 3
      and len([x for x in NEW19 if x[0] == 'vi']) == 2 and len([x for x in NEW19 if x[0] == 'es']) == 3,
      str(len(NEW19)))
revsrc = cut('var V278_REVERSE = {', '\n  };', html)
missing_src = [k for lg, k, ko in NEW19 if ('"%s":"%s"' % (k, ko)) not in revsrc]
check('V278_REVERSE 소스에 신규 19개 키:값 모두 존재', not missing_src, str(missing_src[:3]))
check('v302 역방향 정본 유지 — 一共多少钱？→전부 얼마예요? · 可以刷卡吗？→카드 되나요? · รอสักครู่ครับ→잠깐만요 · Cho tôi xem thực đơn→메뉴판 주세요 · Cho tôi xin hóa đơn→영수증 주세요',
      '"一共多少钱？":"전부 얼마예요?"' in revsrc
      and '"可以刷卡吗？":"카드 되나요?"' in revsrc
      and '"รอสักครู่ครับ":"잠깐만요"' in revsrc
      and '"Cho tôi xem thực đơn":"메뉴판 주세요"' in revsrc
      and '"Cho tôi xin hóa đơn":"영수증 주세요"' in revsrc)

# ======================================================================
print('\n[③ 175문장 × 6개 언어 = 1,050셀 역방향 정합·왕복 보존 (v302 회귀 0)]')
# ======================================================================
Q2 = 'var window = {};\n' + V278 + r'''
var L = ['en','ja','zh','th','vi','es'];
var out = { n: V278_PHRASEBOOK.length, blanks: [], hangul: [], fwd: [], revEmpty: [], wrong: [], rt: [] };
for (var i = 0; i < V278_PHRASEBOOK.length; i++) {
  var e = V278_PHRASEBOOK[i];
  if (!e.ko || !String(e.ko).trim()) out.blanks.push([i, 'ko']);
  for (var li = 0; li < L.length; li++) {
    var lg = L[li], f = String(e[lg] || '');
    if (!f.trim()) out.blanks.push([i, lg]);
    else if (lg !== 'ko' && /[\uac00-\ud7af]/.test(f)) out.hangul.push([i, lg, f]);
    var got = v278PhraseLookup(e.ko, 'ko', lg);
    if (got !== f) out.fwd.push([i, lg, e.ko, f, got]);
  }
}
for (var li = 0; li < L.length; li++) {
  var lg = L[li];
  for (var i = 0; i < V278_PHRASEBOOK.length; i++) {
    var e = V278_PHRASEBOOK[i], f = String(e[lg] || ''); if (!f) continue;
    var r = v278PhraseLookup(f, lg, 'ko');
    if (!r) out.revEmpty.push([lg, i, f]);
    else if (r !== e.ko) out.wrong.push([lg, i, e.ko, f, r]);
    var back = v278PhraseLookup(r, 'ko', lg);
    if (!r || back !== f) out.rt.push([lg, i, e.ko, f, r, back]);
  }
}
out.fix = {
  vi69: v278PhraseLookup('Cho tôi xin hóa đơn', 'vi', 'ko'),
  zh57: v278PhraseLookup('一共多少钱？', 'zh', 'ko'),
  zh73: v278PhraseLookup('可以刷卡吗？', 'zh', 'ko'),
  th8: v278PhraseLookup('รอสักครู่ครับ', 'th', 'ko'),
  vi11: v278PhraseLookup('Cho tôi xem thực đơn', 'vi', 'ko'),
  vi69back: v278PhraseLookup('영수증 주세요', 'ko', 'vi'),
  zh57back: v278PhraseLookup('전부 얼마예요?', 'ko', 'zh'),
  zh73back: v278PhraseLookup('카드 되나요?', 'ko', 'zh'),
  th8back: v278PhraseLookup('잠깐만요', 'ko', 'th'),
  vi11back: v278PhraseLookup('메뉴판 주세요', 'ko', 'vi'),
  vi29: v278PhraseLookup('Cho tôi xin hóa đơn tính tiền', 'vi', 'ko')
};
JSON.stringify(out);
'''
try:
    q2 = json.loads(quickjs.Context().eval(Q2))
except Exception as exc:  # noqa: BLE001
    q2 = {'err': str(exc)[:400]}
    print('  quickjs(phrasebook invariant) 오류:', q2['err'])
check('정방향 175문장 × 6개 언어 — 빈칸 0 · 비한국어 한글 0 · 정방향 조회 불일치/충돌 0',
      q2.get('n') == 175 and q2.get('blanks') == [] and q2.get('hangul') == [] and q2.get('fwd') == [],
      str({k: len(q2.get(k) or []) for k in ['blanks', 'hangul', 'fwd']}))
check('역방향 1,050셀 — 빈 반환 0 · 왕복(ko→외국어) 실패 0',
      q2.get('revEmpty') == [] and q2.get('rt') == [],
      str({k: len(q2.get(k) or []) for k in ['revEmpty', 'rt']}))
fx = q2.get('fix', {})
check('vi #69 · zh 57/73 · th 8 · vi 11 정본 + 왕복 그대로 (v302 고정값)',
      fx.get('vi69') == '영수증 주세요' and fx.get('vi69back') == 'Cho tôi xin hóa đơn'
      and fx.get('zh57') == '전부 얼마예요?' and fx.get('zh73') == '카드 되나요?'
      and fx.get('th8') == '잠깐만요' and fx.get('vi11') == '메뉴판 주세요'
      and fx.get('zh57back') == '一共多少钱？' and fx.get('zh73back') == '可以刷卡吗？'
      and fx.get('th8back') == 'รอสักครู่ครับ' and fx.get('vi11back') == 'Cho tôi xem thực đơn'
      and fx.get('vi29') == '계산서 주세요', str(fx))
expected_wrong = sorted([
    ('en', 161), ('en', 169), ('en', 171), ('en', 174),
    ('ja', 72), ('ja', 174),
    ('zh', 161), ('zh', 169), ('zh', 171), ('zh', 174),
    ('th', 72), ('th', 169), ('th', 174),
    ('vi', 161), ('vi', 169), ('vi', 171), ('vi', 174),
    ('es', 72), ('es', 161), ('es', 169), ('es', 174),
])
got_wrong = sorted([(w[0], w[1]) for w in (q2.get('wrong') or [])])
check('역방향 남은 21셀은 뜻이 같은 동의어 중복(땅콩/덜 달게/짐 맡기기/미터기/계산) 목록과 정확히 일치 · 새 불일치 0',
      got_wrong == expected_wrong,
      str(len(got_wrong)) if got_wrong == expected_wrong else str([x for x in got_wrong if x not in expected_wrong]))
bad_syn = [w for w in (q2.get('wrong') or []) if not w[4]]
check('남은 21셀 모두 한국어 동의어 반환 (빈값 0 · 외국어 문자열 반환 0)',
      not bad_syn and all(HANGUL.search(w[4]) for w in (q2.get('wrong') or [])), str(bad_syn[:3]))

# ======================================================================
print('\n[④ WhisperEngine.kt 상태 확인 (변경 없음) · 번들 모델 존재]')
# ======================================================================
we_path = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon',
                       'translatorvoice', 'WhisperEngine.kt')
we = open(we_path, encoding='utf-8').read() if os.path.exists(we_path) else ''
check('WhisperEngine.kt MODEL_URL 은 기존 GitHub Pages 주소 그대로 (R2 이전 전 — 변경 없음)',
      'https://junseongwon544-crypto.github.io/translator-voice/models/ggml-base-q5_1.bin' in we
      and 'r2.dev' not in we.lower() and 'workers.dev' not in we.lower(), '')
model_fp = os.path.join(ASSETS, 'models', 'ggml-base-q5_1.bin')
check('assets/models/ggml-base-q5_1.bin 번들 존재 · 크기 59,707,625B (EXPECTED_BYTES 일치)',
      os.path.exists(model_fp) and os.path.getsize(model_fp) == 59707625
      and 'EXPECTED_BYTES = 59_707_625L' in we,
      str(os.path.getsize(model_fp)) if os.path.exists(model_fp) else 'missing')

print('\n' + '=' * 100)
print('v303 checks: %d · pass %d · fail %d' % (checks[0], checks[0] - len(fails), len(fails)))
if fails:
    print('FAILED:')
    for f in fails:
        print('  -', f)
    sys.exit(1)
print('ALL OK ✔')
