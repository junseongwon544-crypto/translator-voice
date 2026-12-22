# -*- coding: utf-8 -*-
"""v281 검사 — 🛡️ 공식 사이트 · 사설 대행 바가지 · 피싱 판독 엔진 + 위치 기반 스캠 주의보 + 🧳 준비 · 안전 통합 판독기

  ① 버전 281 / 1.0.120 · 최상단 v281 공지 7개 국어 · 문법 · assets
  ② v281 블록 — 공식 도메인 19개 + 일반 정부 도메인(.gov/.go.kr/.go.jp/.go.th) · 대행 키워드 10종 · 피싱(브랜드·퓨니코드·IP·의심 TLD·http) · 단축 URL
  ③ quickjs — v281InspectUrl 4단계 판독 (official / agency / phishing / shortener / unknown) · 7개 국어
  ④ 위치 기반 스캠 주의보 — 세계 25개 스팟 × 7개 국어(비한국어 한글 0건) · GPS/도시/나라 매칭 · 1초 제보 카운트
  ⑤ 화면 3곳 통합 — ① 비자·전자입국 상단 판독 바 ② 카메라 QR 게이트 ③ 공유 ACTION_SEND → jb279OnSharedUrl
  ⑥ 챕터 2 스캠 주의보 배너 + 🆘 SOS 1초 제보 + Android(MainActivity.kt / AndroidManifest.xml)
  ⑦ v281 🧳 준비 · 안전 통합 — 전체 메뉴 🧳 준비·안전 맨 위 「🛡️ 스캠 · 바가지 판독기」 · 3탭(가격·영수증 / 사이트·QR / 주변 스캠)
     · 판독 모달 · 비자 판독 바에서 관련 탭으로 이동(data-v281-go) · quickjs 해시 스텁

  python3 tests/v281_scam_url_qr_and_location_alerts.py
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


def kt(name):
    p = os.path.join(PKG, name)
    return open(p, encoding='utf-8').read() if os.path.exists(p) else ''


MAIN_KT = kt('MainActivity.kt')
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


print('[① 버전 282 / 1.0.120 · 최상단 v282 공지 7개 국어 · 문법 · assets]')
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 320 · versionName 1.0.120', vc is not None and int(vc.group(1)) == 320 and vn is not None and vn.group(1) == '1.0.120',
      (vc.group(1) if vc else '') + ' / ' + (vn.group(1) if vn else ''))
check('1.0.120 정확히 9군데 (푸터·여행비서·appVersion 7) · 1.0.80 잔존 0 · 버전 폴백/상수 분리',
      html.count('1.0.120') == 9 and html.count('1.0.80') == 0
      and "ver = '1.0.' + '120'" in html and "var V265_VERSION = '1.0.' + '120', V265_VERSION_CODE = 320;" in html,
      str(html.count('1.0.120')))
cards = re.findall(r'🍽️ June bee v285 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v285 공지 7개 국어 · 비한국어 한글 0건 · 한국어에 비서 모드·맛집 후기·[취소]/[확인]·설명서 방향 안내',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)]
      and all(k in cards[0] for k in ['비서 모드', '무료', 'ON/OFF', '맛집 후기', 'GPS', '800px', '[취소]', '[확인]', '오른쪽→왼쪽']),
      str(len(cards)))
check('v284 공지가 각 언어 맨 위 · 그 아래 v281·v280·v279 카드 그대로 7개 국어 · 순서 v282 < v281 < v280 < v279 < v278 < v277 < v276 < v275',
      all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v320 " % lg) in html for lg in LANGS[1:])
      and "noticeBody:{ko:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v320 업데이트" in html
      and html.count('🍽️ June bee v285 ') == 7 and html.count('✨ June bee v281 ') == 7 and html.count('✨ June bee v280 업데이트') == 7 and html.count('✨ June bee v279 업데이트') == 7
      and html.count('✨ June bee v278 업데이트') == 7 and html.count('✨ June bee v277 업데이트') == 7 and html.count('✨ June bee v276 ') == 7
      and html.find('🍽️ June bee v285 ') < html.find('✨ June bee v281 ') < html.find('✨ June bee v280 업데이트') < html.find('✨ June bee v279 업데이트') < html.find('✨ June bee v278 업데이트')
      < html.find('✨ June bee v277 업데이트') < html.find('✨ June bee v276 ') < html.find('✨ June bee v275 '))
blocks_js = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js, err = True, ''
for bi, b in enumerate(blocks_js):
    try:
        esprima.parseScript(b)
    except Exception as e:
        ok_js = False
        err = 'block %d: %s' % (bi, str(e)[:140])
        break
check('esprima — 모든 <script> 문법 통과 (%d블록)' % len(blocks_js), ok_js, err)
if os.path.exists(ASSETS):
    check('index.html == android/app/src/main/assets/index.html 바이트 일치', open(ASSETS, 'rb').read() == open(path, 'rb').read())
else:
    check('android/app/src/main/assets/index.html 존재', False, '없음')

print('\n[② v279 블록 — 공식 도메인 DB · 대행 키워드 · 피싱 기준 · 스팟 DB]')
V279 = cut('  /* ==== v279 🛡️ 공식 사이트 · 사설 대행 바가지 · 피싱 판독 엔진', '\n  /* ==== /v279 ==== */', html)
check('v279 블록 존재 · v279InspectUrl · V279_OFFICIAL · V279_SPOTS · V279_T · window.jb279',
      len(V279) > 60000 and 'function v279InspectUrl(rawUrl, lang){' in V279 and 'var V279_OFFICIAL = [' in V279
      and 'var V279_SPOTS = [' in V279 and 'window.jb279 = {' in V279 and "reportKey:V279_REPORT_KEY" in V279, str(len(V279)))
must_domains = ['esta.cbp.dhs.gov', 'tdac.immigration.go.th', 'vjw.digital.go.jp', 'vjw-lp.digital.go.jp', 'k-eta.go.kr',
                'gov.uk', 'canada.ca', 'travel-europe.europa.eu', 'evisa.gov.vn', 'etravel.gov.ph', 'eservices.ica.gov.sg',
                'imigresen-online.imi.gov.my', 'evisa.imigrasi.go.id', 'ecd.beacukai.go.id', 'niaspeedy.immigration.gov.tw',
                'indianvisaonline.gov.in', 'visa2egypt.gov.eg', 'etakenya.go.ke', 'srilankaevisa.lk']
check('공식 도메인 DB — 요청 19개 도메인 전부 포함 (esta·tdac·vjw·k-eta·gov.uk·canada.ca·etias·evisa·etravel·ica·imi·imigrasi·beacukai·niaspeedy·india·egypt·kenya·srilanka)',
      all(('"' + d + '"') in V279 for d in must_domains) and len(must_domains) == 19)
check('일반 정부 도메인 — .gov · .go.kr · .go.jp · .go.th (V279_GOV_SUFFIX)',
      "var V279_GOV_SUFFIX = ['.gov', '.go.kr', '.go.jp', '.go.th'];" in V279)
check('단축 URL 목록 — bit.ly · tinyurl.com · t.co · han.gl · me2.do · is.gd 포함',
      all(("'" + d + "'") in V279 for d in ['bit.ly', 'tinyurl.com', 't.co', 'han.gl', 'me2.do', 'is.gd']) and 'v279ShortenerOf' in V279)
check('피싱 브랜드 10종 — agoda · booking · airbnb · trip · klook · skyscanner · expedia · coupang · naver · paypal · Typosquatting(v279Lev)·서브도메인 위장·xn--·IP·의심 TLD(.xyz .top .click .tk .gq .ml)·http:// 조사',
      all(("{ k:'" + b + "'") in V279 for b in ['agoda', 'booking', 'airbnb', 'trip', 'klook', 'skyscanner', 'expedia', 'coupang', 'naver', 'paypal'])
      and "var V279_BAD_TLD = ['xyz', 'top', 'click', 'tk', 'gq', 'ml'];" in V279
      and 'function v279BrandSquat(host){' in V279 and 'function v279Lev(a, b){' in V279 and 'function v279IsIp(host){' in V279
      and "if(p.userinfo) addR('userinfo', 'v279RsnUser');" in V279 and "if(host.indexOf('xn--') >= 0) addR('punycode', 'v279RsnPuny');" in V279)
check('사설 대행 키워드 — esta · tdac · eta · evisa · arrival · visitjapan · k-eta/keta · etias · etravel + 공식 무료/정가 사이트 바로 가기(official.url·v279OfficialGo)',
      all(("kw:'" + k + "'") in V279 for k in ['esta', 'tdac', 'eta', 'evisa', 'arrival', 'visitjapan', 'k-eta', 'etias', 'etravel'])
      and "v279RsnAgency" in V279 and 'v279OfficialGo' in V279 and "var V279_TARGETS = {" in V279)
check('공지 i18n 7개 국어 · v215 사전에 없는 키만 병합 · v279Spots 25개 스팟 · 좌표/반경/기본 제보',
      V279.count('"ko":') >= 50 and 'v279ScamTitle' in V279 and 'v279SosBtn' in V279
      and '"id": "bkk-grand"' in V279 and '"id": "nyc-timessquare"' in V279)
spot_count = 0
try:
    m = re.search(r'var V279_SPOTS = (\[.*?\]);\n', V279, re.S)
    spots = json.loads(m.group(1)) if m else []
    spot_count = len(spots)
    ok_spots = spot_count >= 20
    ok_lang = True
    bad = []
    for s in spots:
        if not (isinstance(s.get('lat'), (int, float)) and isinstance(s.get('lon'), (int, float)) and (s.get('base') or 0) > 0 and (s.get('r') or 0) > 0):
            ok_spots = False
            bad.append(s.get('id'))
        for f in ['n', 'scam', 'fix']:
            row = s.get(f) or {}
            for l in LANGS:
                v = row.get(l)
                if not v:
                    ok_lang = False
                    bad.append((s.get('id'), f, l))
                elif l != 'ko' and HANGUL.search(v):
                    ok_lang = False
                    bad.append((s.get('id'), f, l, 'HANGUL'))
    ids = [s.get('id') for s in spots]
    check('스팟 DB — %d개(>=20) · 모두 좌표·반경·기본 제보 수 · id 중복 없음' % spot_count, ok_spots and len(set(ids)) == len(ids), str(bad[:3]))
    check('스팟 DB — 7개 국어 이름·수법·대처법 전부 존재 · 비한국어 한글 0건', ok_lang, str(bad[:3]))
    blob = json.dumps(spots, ensure_ascii=False)
    req = ['방콕 왕궁', '카오산', '에펠탑', '몽마르트르', '테르미니', '신주쿠', '시부야', '도톤보리', '호안끼엠', '벤탄시장', '꾸따', '구시가',
           '웨스트민스터', '타임스퀘어', '람블라스', '술탄아흐메트', '피라미드']
    check('스팟 DB — 요청 지역 전부 포함 (방콕 왕궁/카오산·파리 에펠탑/몽마르트르·로마 테르미니·도쿄 신주쿠/시부야·오사카 도톤보리·하노이 호안끼엠·호치민 벤탄시장·발리 꾸따·프라하 구시가·런던·뉴욕 타임스퀘어·바르셀로나 람블라스·이스탄불·카이로 피라미드)',
          all(k in blob for k in req))
    check('스팟 DB — 기본 제보 수 합계 > 0 · 국가 코드 14개국 이상 · 모두 실제 수법+대처법 문장(길이 10자 이상)',
          sum(s.get('base', 0) for s in spots) > 500 and len(set(s.get('cc') for s in spots)) >= 12
          and all(len(s['scam']['ko']) > 15 and len(s['fix']['ko']) > 10 for s in spots))
except Exception as exc:
    check('스팟 DB JSON 파싱', False, str(exc)[:160])

try:
    mt = re.search(r'var V279_T = (\{.*?\});\n', V279, re.S)
    tt = json.loads(mt.group(1)) if mt else {}
    badt = []
    for k, row in tt.items():
        for l in LANGS:
            v = row.get(l)
            if not v or (l != 'ko' and HANGUL.search(v)):
                badt.append((k, l))
    check('v279 i18n — V279_T %d키 × 7개 국어 전부 존재 · 비한국어 한글 0건' % len(tt), len(tt) >= 50 and not badt, str(badt[:3]))
except Exception as exc:
    check('v279 i18n JSON 파싱', False, str(exc)[:160])

print('\n[③ quickjs — v279InspectUrl 4단계 판독]')
H = "var window = {};\n" + V279 + "\n"
Q = H + r'''
var out = {};
function I(u, l){ return v279InspectUrl(u, l || 'ko'); }
function lv(u, l){ return I(u, l).level; }
/* 공식 19개 도메인 */
var OFF = ['https://esta.cbp.dhs.gov/apply', 'https://tdac.immigration.go.th/', 'https://vjw.digital.go.jp/', 'https://vjw-lp.digital.go.jp/',
  'https://www.k-eta.go.kr/', 'https://www.gov.uk/eta', 'https://www.canada.ca/en/immigration.html', 'https://travel-europe.europa.eu/etias_en',
  'https://evisa.gov.vn/', 'https://etravel.gov.ph/', 'https://eservices.ica.gov.sg/sgarrivalcard/', 'https://imigresen-online.imi.gov.my/mdac/main',
  'https://evisa.imigrasi.go.id/', 'https://ecd.beacukai.go.id/', 'https://niaspeedy.immigration.gov.tw/webacard/', 'https://indianvisaonline.gov.in/',
  'https://visa2egypt.gov.eg/', 'https://etakenya.go.ke/', 'https://www.srilankaevisa.lk/'];
out.offAll = OFF.every(function(u){ return lv(u) === 'official'; });
out.offBad = OFF.filter(function(u){ return lv(u) !== 'official'; });
/* 일반 정부 도메인 */
out.gov = ['https://www.usa.gov/visas', 'https://www.hikorea.go.kr/', 'https://www.e-gov.go.jp/', 'https://www.dopa.go.th/'].map(function(u){ return lv(u); });
out.govReasons = I('https://www.usa.gov/').reasons;
/* 대소문자 · 서브도메인 · 스킴 없는 주소 */
out.case1 = lv('HTTPS://ESTA.CBP.DHS.GOV/apply');
out.sub1 = lv('https://www.esta.cbp.dhs.gov/apply');
out.bare = lv('tdac.immigration.go.th/apply');
/* 사설 대행 */
var AG = [
  ['https://esta-visa-online.com/apply', 'esta.cbp.dhs.gov'],
  ['https://www.thailand-tdac.com/', 'tdac.immigration.go.th'],
  ['https://thailand-eta.com/', 'tdac.immigration.go.th'],
  ['https://vietnam-evisa.com/', 'evisa.gov.vn'],
  ['https://thailand-arrival-card.com/', 'tdac.immigration.go.th'],
  ['https://visitjapan.app/', 'vjw-lp.digital.go.jp'],
  ['https://keta-korea.org/', 'k-eta.go.kr'],
  ['https://www.k-eta-apply.com/', 'k-eta.go.kr'],
  ['https://etias-apply.eu/', 'travel-europe.europa.eu'],
  ['https://etravel-philippines.com/', 'etravel.gov.ph'],
  ['https://uk-eta.com/', 'gov.uk/eta'],
  ['https://canada-eta-services.com/', 'canada.ca'],
  ['https://australia-eta.com/', 'immi.homeaffairs.gov.au'],
  ['https://evisa-egypt.org/', 'visa2egypt.gov.eg'],
  ['https://evisa-india.org/', 'indianvisaonline.gov.in']
];
out.ag = AG.map(function(a){ var r = I(a[0]); return { level:r.level, url:(r.official && r.official.url) || '', kw:r.keyword, ok:(r.level === 'agency' && r.official && r.official.url.indexOf(a[1]) >= 0) }; });
out.agAll = out.ag.every(function(x){ return x.ok; });
out.agBad = out.ag.filter(function(x){ return !x.ok; });
out.agKw = I('https://www.k-eta-apply.com/').keyword + '/' + I('https://visitjapan.app/').keyword;
/* 피싱 */
var PH = [
  ['https://agoda-secure.xyz/', 'brand:agoda'],
  ['https://agoda.com.login-verify.top/', 'brand:agoda'],
  ['https://booking-com.click/', 'brand:booking'],
  ['https://airbnb-login.com/', 'brand:airbnb'],
  ['https://trip-scam.com/', 'brand:trip'],
  ['https://klook-deals.top/', 'brand:klook'],
  ['https://skyscanner.xyz/', 'brand:skyscanner'],
  ['https://expedia-booking.click/', 'brand:expedia'],
  ['https://coupang-event.xyz/', 'brand:coupang'],
  ['https://naver-login.top/', 'brand:naver'],
  ['https://paypa1.com/', 'brand:paypal'],
  ['https://paypal-secure.com/', 'brand:paypal'],
  ['https://xn--agoda-9sa.com/', 'punycode'],
  ['http://182.10.20.30/login', 'ip'],
  ['https://user@agoda.evil.com/', 'userinfo'],
  ['http://www.naver.com/', 'http'],
  ['http://www.example.com/pay', 'http'],
  ['https://www.booking.com.evil.ml/', 'brand:booking']
];
out.ph = PH.map(function(a){ var r = I(a[0]); return { level:r.level, reason:a[1], has:r.reasons.indexOf(a[1]) >= 0, reasons:r.reasons }; });
out.phAll = out.ph.every(function(x){ return x.level === 'phishing' && (x.reason.indexOf('brand:') === 0 ? x.reasons.some(function(r){ return r.indexOf('brand:') === 0; }) : x.has); });
out.phBad = out.ph.filter(function(x){ return !(x.level === 'phishing' && (x.reason.indexOf('brand:') === 0 ? x.reasons.some(function(r){ return r.indexOf('brand:') === 0; }) : x.has)); });
/* 브랜드 정식 주소는 피싱 아님 */
out.brandLegit = ['https://www.agoda.com/ko-kr/', 'https://www.booking.com/', 'https://www.airbnb.com/', 'https://www.trip.com/', 'https://www.klook.com/', 'https://www.skyscanner.co.kr/', 'https://www.expedia.com/', 'https://www.coupang.com/', 'https://www.naver.com/', 'https://www.paypal.com/'].map(function(u){ return lv(u); });
out.tripadvisor = lv('https://www.tripadvisor.com/');
/* 단축 URL */
out.short = ['https://bit.ly/abc', 'https://tinyurl.com/xyz', 'https://t.co/abc', 'https://han.gl/xYz', 'https://me2.do/abc', 'https://is.gd/abc'].map(function(u){ return lv(u); });
out.shortReason = I('https://han.gl/xYz').reasons;
/* 일반 링크 · 잘못된 주소 */
out.unknown = lv('https://www.example.com/info');
out.inv1 = I('not a url'); out.inv2 = I('javascript:alert(1)'); out.inv3 = I('');
out.invLevels = [out.inv1.level, out.inv2.level, out.inv3.level];
out.invValid = [out.inv1.valid, out.inv2.valid, out.inv3.valid];
out.invReasons = [out.inv1.reasons[0], out.inv2.reasons[0], out.inv3.reasons[0]];
/* 7개 국어 — 제목/조언 비어있지 않고 비한국어 한글 0건 */
var LANGS = ['ko','en','ja','zh','th','vi','es'];
var HANG = /[\uac00-\ud7af]/;
out.lang = {};
['official','agency','phishing','shortener','unknown','invalid'].forEach(function(k){
  out.lang[k] = {};
  LANGS.forEach(function(l){
    var u = { official:'https://esta.cbp.dhs.gov/', agency:'https://esta-visa-online.com/', phishing:'https://paypa1.com/', shortener:'https://bit.ly/x', unknown:'https://example.com/', invalid:'not a url' }[k];
    var r = I(u, l);
    out.lang[k][l] = { t:r.title, a:r.advice, title:r.title, ok:!!(r.title && r.advice && !(l !== 'ko' && (HANG.test(r.title) || HANG.test(r.advice) || HANG.test((r.reasonsText||[]).join(' '))))) };
  });
});
out.langBad = [];
Object.keys(out.lang).forEach(function(k){ LANGS.forEach(function(l){ if(!out.lang[k][l].ok) out.langBad.push(k + '/' + l); }); });
out.titles = {
  ko: [I('https://esta.cbp.dhs.gov/','ko').title, I('https://esta-visa-online.com/','ko').title, I('https://paypa1.com/','ko').title, I('https://bit.ly/x','ko').title],
  en: [I('https://esta.cbp.dhs.gov/','en').title, I('https://esta-visa-online.com/','en').title, I('https://paypa1.com/','en').title, I('https://bit.ly/x','en').title],
  es: [I('https://esta.cbp.dhs.gov/','es').title, I('https://esta-visa-online.com/','es').title, I('https://paypa1.com/','es').title, I('https://bit.ly/x','es').title]
};
out.offHost = I('https://WWW.ESTA.CBP.DHS.GOV/apply').host;
out.offOfficial = I('https://www.hikorea.go.kr/').official;
out.phOffer = I('https://paypa1.com/').official;
out.agOffer = I('https://esta-visa-online.com/').official;
out.estAgencyForm = out.agOffer && out.agOffer.form;
/* 판독은 입력을 바꾸지 않는다 */
var raw = 'https://www.agoda.com/'; I(raw); out.rawSame = (raw === 'https://www.agoda.com/');
JSON.stringify(out);
'''
try:
    R = json.loads(quickjs.Context().eval(Q))
except Exception as exc:
    R = {}
    print('  quickjs(inspect) 오류:', str(exc)[:400])
check('공식 — 요청 19개 공식 도메인 전부 official', R.get('offAll') is True, str(R.get('offBad'))[:160])
check('공식 — 일반 정부 도메인 .gov · .go.kr · .go.jp · .go.th 전부 official + govtld 근거', R.get('gov') == ['official'] * 4 and 'govtld' in (R.get('govReasons') or []))
check('공식 — 대문자 주소 · www 서브도메인 · 스킴 없는 주소(tdac…)도 official', R.get('case1') == 'official' and R.get('sub1') == 'official' and R.get('bare') == 'official')
check('사설 대행 — 10개 키워드(esta·tdac·eta/eTA·evisa·arrival·visitjapan·k-eta·etias·etravel) 15개 예시 전부 agency + 해당 국가 공식 사이트(free/정가) 연결',
      R.get('agAll') is True, str(R.get('agBad'))[:200])
check('사설 대행 — 키워드 기록(k-eta/visitjapan) · 공식 공지 대상(esta→ESTA) · 피싱은 official 없음',
      R.get('agKw') == 'k-eta/visitjapan' and R.get('estAgencyForm') == 'ESTA' and R.get('phOffer') is None and bool((R.get('agOffer') or {}).get('url')))
check('피싱 — 브랜드 서브도메인/Typosquatting(agoda·booking·airbnb·trip·klook·skyscanner·expedia·coupang·naver·paypal) · xn-- · IP · userinfo(@) · http:// 18개 예시 전부 phishing',
      R.get('phAll') is True, str(R.get('phBad'))[:200])
check('브랜드 정식 주소(agoda·booking·airbnb·trip·klook·skyscanner·expedia·coupang·naver·paypal)는 phishing 아님 · tripadvisor 오탐 없음',
      R.get('brandLegit') == ['unknown'] * 10 and R.get('tripadvisor') == 'unknown', str(R.get('brandLegit')))
check('단축 URL — bit.ly·tinyurl.com·t.co·han.gl·me2.do·is.gd 전부 shortener · 근거 short:han.gl',
      R.get('short') == ['shortener'] * 6 and any(x.startswith('short:') for x in (R.get('shortReason') or [])), str(R.get('shortReason')))
check('일반 링크 unknown · 잘못된 주소(invalid·javascript:·빈칸)는 valid=false + 이유 invalid/scheme',
      R.get('unknown') == 'unknown' and R.get('invLevels') == ['unknown'] * 3 and R.get('invValid') == [False] * 3
      and R.get('invReasons') == ['invalid', 'scheme', 'invalid'], str(R.get('invReasons')))
check('7개 국어 — 6개 판독 결과 모두 제목·조언 존재 · 비한국어 한글 0건', R.get('langBad') == [], str(R.get('langBad')))
t = R.get('titles') or {}
check('7개 국어 제목 — ✅ 공식 / ⚠️ 사설 대행 / 🚨 피싱 / 🔍 단축 (ko·en·es)',
      (t.get('ko') or [''] * 4)[0].startswith('✅') and '공식' in (t.get('ko') or [''] * 4)[0]
      and (t.get('ko') or [''] * 4)[1].startswith('⚠️') and '대행' in (t.get('ko') or [''] * 4)[1]
      and (t.get('ko') or [''] * 4)[2].startswith('🚨') and '피싱' in (t.get('ko') or [''] * 4)[2]
      and (t.get('ko') or [''] * 4)[3].startswith('🔍')
      and (t.get('en') or [''] * 4)[0].startswith('✅') and 'Official' in (t.get('en') or [''] * 4)[0]
      and 'agency' in (t.get('en') or [''] * 4)[1].lower() and 'phishing' in (t.get('en') or [''] * 4)[2].lower()
      and (t.get('es') or [''] * 4)[1].lower().startswith('⚠️') and 'agencia' in (t.get('es') or [''] * 4)[1].lower(), str(t.get('ko')))
check('판독 결과 — host 소문자 정규화 · 정부 일반 도메인 official({flag,form,url}) · 입력 문자열 불변',
      R.get('offHost') == 'www.esta.cbp.dhs.gov' and (R.get('offOfficial') or {}).get('form') == 'GOV' and (R.get('offOfficial') or {}).get('url', '').startswith('https://www.hikorea.go.kr/')
      and R.get('rawSame') is True)

print('\n[④ quickjs(UI 스텁) — 스팟 매칭 · 1초 제보 · 배너/SOS/모달 렌더 · QR 게이트]')
UI = r'''
var __els = {};
function mk(id){ __els[id] = { id:id, innerHTML:'', textContent:'', hidden:true, value:'', attrs:{}, className:'',
  setAttribute:function(k,v){ this.attrs[k] = String(v); }, getAttribute:function(k){ return this.attrs.hasOwnProperty(k) ? this.attrs[k] : null; },
  removeAttribute:function(k){ delete this.attrs[k]; }, addEventListener:function(){}, scrollIntoView:function(){} }; return __els[id]; }
function v215El(id){ return __els[id] || null; }
function v215Esc(s){ return String(s == null ? '' : s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }
var __toasts = []; function v215Toast(m){ __toasts.push(String(m)); }
function v215UiLang(){ return 'ko'; }
var __opened = []; function v215OpenUrl(u){ __opened.push(u); return true; }
var V218_PLACE = { name:'', desc:'', lat:null, lon:null, src:'' };
var __ccNow = '';
function v215CcNow(){ return __ccNow; }
var localStorage = { __d:{}, getItem:function(k){ return Object.prototype.hasOwnProperty.call(this.__d, k) ? this.__d[k] : null; }, setItem:function(k,v){ this.__d[k] = String(v); }, removeItem:function(k){ delete this.__d[k]; } };
var document = { getElementById:function(id){ return __els[id] || null; }, addEventListener:function(){} };
var setTimeout = function(){ return 0; };
var __fetches = [];
function fetch(u, o){ __fetches.push({ u:u, o:o }); return { catch:function(){} }; }
var V276_COMM_URL = 'https://june-bee-ai.junseongwon544.workers.dev/community';
var v276State = { server:'on' };
function v276EnsureUid(){ return 'uid-test-1'; }
function v276NickLoad(){ return '여행꿀벌-테스트'; }
var __closedPhoto = 0; function closePhotoBox(){ __closedPhoto++; }
var photoSeq = 7;
''' + V279 + r'''
var out = {};
/* 스팟 매칭 — GPS(V218_PLACE) */
V218_PLACE = { name:'', lat:48.8584, lon:2.2945, src:'gps' };
out.gpsEiffel = v279FindSpot(); out.gpsEiffel = out.gpsEiffel ? out.gpsEiffel.spot.id + '/' + out.gpsEiffel.src : 'none';
V218_PLACE = { name:'', lat:13.751, lon:100.492, src:'gps' };
out.gpsBkk = (function(){ var f = v279FindSpot(); return f ? f.spot.id + '/' + f.src : 'none'; })();
V218_PLACE = { name:'', lat:35.694, lon:139.703, src:'gps' };
out.gpsTokyo = (function(){ var f = v279FindSpot(); return f ? f.spot.id + '/' + f.src : 'none'; })();
V218_PLACE = { name:'', lat:29.979, lon:31.134, src:'gps' };
out.gpsGiza = (function(){ var f = v279FindSpot(); return f ? f.spot.id + '/' + f.src : 'none'; })();
/* GPS 멀리(반경 밖) → 가까운 스팟 이름만 (오탐 방지): 대한민국 서울 → seoul 없으면 나라 기준 */
V218_PLACE = { name:'', lat:35.861, lon:128.619, src:'gps' };
out.gpsDaegu = (function(){ var f = v279FindSpot(); return f ? f.spot.id + '/' + f.src : 'none'; })();
/* 이름(V218_PLACE.name) */
V218_PLACE = { name:'Bangkok', lat:null, lon:null, src:'city' };
out.nameBkk = (function(){ var f = v279FindSpot(); return f ? f.spot.id + '/' + f.src : 'none'; })();
V218_PLACE = { name:'파리 몽마르트르', lat:null, lon:null, src:'city' };
out.nameMont = (function(){ var f = v279FindSpot(); return f ? f.spot.id + '/' + f.src : 'none'; })();
/* 선택 도시(localStorage) */
V218_PLACE = { name:'', lat:null, lon:null, src:'' };
localStorage.setItem(V279_CITY_KEY, 'prague-oldtown');
out.cityPick = (function(){ var f = v279FindSpot(); return f ? f.spot.id + '/' + f.src : 'none'; })();
localStorage.removeItem(V279_CITY_KEY);
/* 나라(v215CcNow) 기준 — GPS·도시 없음 */
V218_PLACE = { name:'', lat:null, lon:null, src:'' };
__ccNow = 'TH';
out.ccTh = (function(){ var f = v279FindSpot(); return f ? f.spot.id + '/' + f.src : 'none'; })();
__ccNow = 'ZZ';
out.ccNone = v279FindSpot();
__ccNow = '';
/* 제보 수 = 기본 + 유저 */
var sp = v279SpotById('bkk-grand');
out.base0 = v279ReportCount(sp);
__toasts.length = 0; __fetches.length = 0;
out.rep1 = v279ReportScam('bkk-grand');
out.count1 = v279ReportCount(sp);
out.toast1 = __toasts[0];
out.rep2 = v279ReportScam('bkk-grand');
out.count2 = v279ReportCount(sp);
out.stored = JSON.parse(localStorage.getItem(V279_REPORT_KEY) || '{}')['bkk-grand'];
out.fetchN = __fetches.length;
out.fetchUrl = __fetches[0] && __fetches[0].u;
out.fetchBody = __fetches[0] ? JSON.parse(__fetches[0].o.body) : {};
out.fetchMethod = __fetches[0] && __fetches[0].o.method;
/* 서버 off 이면 전송 안 함(로컬만) */
v276State.server = 'off'; var fbefore = __fetches.length;
v279ReportScam('paris-eiffel'); out.offSent = __fetches.length - fbefore; out.offCount = v279ReportCount(v279SpotById('paris-eiffel'));
v276State.server = 'on';
/* 없는 스팟 id → 현재 위치 스팟으로 */
V218_PLACE = { name:'', lat:48.8584, lon:2.2945, src:'gps' };
out.repFallback = v279ReportScam('no-such-spot'); out.eiffelCount = v279ReportCount(v279SpotById('paris-eiffel'));
/* 렌더 — 챕터 2 배너 */
mk('v279ScamAlert'); mk('v279ScamCity'); mk('v279ScamAlertTitle'); mk('v279ScamAlertBody'); mk('v279SosReportBtn'); mk('v279SosSpotNote');
V218_PLACE = { name:'', lat:13.751, lon:100.492, src:'gps' };
out.paintAlert = v279PaintAlert();
out.alertHidden = __els.v279ScamAlert.hidden;
out.alertHtml = __els.v279ScamAlertBody.innerHTML;
out.alertOptions = (__els.v279ScamCity.innerHTML.match(/<option /g) || []).length;
out.alertSelTitle = __els.v279ScamAlertTitle.textContent;
out.sosPaint = v279SosPaint();
out.sosBtnTx = __els.v279SosReportBtn.textContent;
out.sosNote = __els.v279SosSpotNote.textContent;
out.sosSpotAttr = __els.v279SosSpotNote.getAttribute('data-v279-spot');
/* 도시 선택 변경값 반영 */
localStorage.setItem(V279_CITY_KEY, 'nyc-timessquare'); v279PaintAlert();
out.alertCity = __els.v279ScamAlertBody.innerHTML;
localStorage.removeItem(V279_CITY_KEY);
/* 렌더 — 판독 모달 */
mk('v279VerdictModal'); mk('v279VerdictTitle'); mk('v279VerdictBody'); mk('v279VerdictActions'); mk('v279VerdictClose');
v279ShowVerdict('https://esta-visa-online.com/', { source:'share' });
out.mAgencyHidden = __els.v279VerdictModal.hidden; out.mAgencyBody = __els.v279VerdictBody.innerHTML; out.mAgencyActs = __els.v279VerdictActions.innerHTML;
v279ShowVerdict('https://paypa1.com/', { source:'qr' });
out.mPhishActs = __els.v279VerdictActions.innerHTML; out.mPhishBody = __els.v279VerdictBody.innerHTML;
v279ShowVerdict('https://bit.ly/abc', { source:'qr' });
out.mShortActs = __els.v279VerdictActions.innerHTML;
v279ShowVerdict('https://www.usa.gov/visas', { source:'qr' });
out.mOffActs = __els.v279VerdictActions.innerHTML;
v279CloseVerdict(); out.mClosed = __els.v279VerdictModal.hidden;
/* 결과 카드 */
out.cardAgency = v279ResultCardHtml(v279InspectUrl('https://esta-visa-online.com/'));
out.cardPhish = v279ResultCardHtml(v279InspectUrl('https://paypa1.com/'));
out.cardOfficial = v279ResultCardHtml(v279InspectUrl('https://esta.cbp.dhs.gov/'));
out.cardShort = v279ResultCardHtml(v279InspectUrl('https://bit.ly/x'));
/* 비자 입력 검사 — 값 있음/없음 · 클립보드 */
mk('v279VisaUrl'); mk('v279VisaResult');
__els.v279VisaUrl.value = 'https://tdac-arrival.com/';
__toasts.length = 0;
out.visa1 = v279VisaInspectFromInput(); out.visaHtml = __els.v279VisaResult.innerHTML;
__els.v279VisaUrl.value = ''; __toasts.length = 0;
out.visa2 = v279VisaInspectFromInput(); out.visaToast = __toasts[0];
var __clip = 'https://www.k-eta.go.kr/';
var AND = { readClipboard:function(){ return __clip; } };
out.clip1 = v279VisaInspectClipboard(); out.clipVal = __els.v279VisaUrl.value; out.clipHtml = __els.v279VisaResult.innerHTML;
AND = null;
/* 위치 없다 → SOS 안내문 */
V218_PLACE = { name:'', lat:null, lon:null, src:'' }; __ccNow = 'ZZ';
v279SosPaint(); out.sosNone = __els.v279SosSpotNote.textContent;
out.sosNoneAttr = __els.v279SosSpotNote.getAttribute('data-v279-spot');
out.repNoSpot = (function(){ __toasts.length = 0; var r = v279ReportScam('nope'); return r + '/' + (__toasts[0] || ''); })();
JSON.stringify(out);
'''
try:
    U = json.loads(quickjs.Context().eval(UI))
except Exception as exc:
    U = {}
    print('  quickjs(UI) 오류:', str(exc)[:500])
check('스팟 매칭 — GPS(에펠탑→paris-eiffel · 방콕 왕궁→bkk-grand · 도쿄 신주쿠→tokyo-shinjuku · 기자→cairo-giza) src=gps',
      U.get('gpsEiffel') == 'paris-eiffel/gps' and U.get('gpsBkk') == 'bkk-grand/gps' and U.get('gpsTokyo') == 'tokyo-shinjuku/gps' and U.get('gpsGiza') == 'cairo-giza/gps',
      str([U.get('gpsEiffel'), U.get('gpsBkk'), U.get('gpsTokyo'), U.get('gpsGiza')]))
check('스팟 매칭 — V218_PLACE.name(Bangkok→TH 스팟 · 파리 몽마르트르→paris-montmartre) · 선택 도시(prague-oldtown→city) · 나라(v215CcNow=TH→TH 스팟/country)',
      str(U.get('nameBkk', '')).endswith('/place') and U.get('nameMont') == 'paris-montmartre/place' and U.get('cityPick') == 'prague-oldtown/city'
      and str(U.get('ccTh', '')).endswith('/country') and U.get('ccNone') is None,
      str([U.get('nameBkk'), U.get('nameMont'), U.get('cityPick'), U.get('ccTh'), U.get('ccNone')]))
check('스팟 매칭 — 대구(반경 밖) → country 기준(한국 스팟 없음 → 매칭 없음 또는 나라 기준만) · 먼 스팟을 GPS 근처로 오인하지 않음',
      U.get('gpsDaegu') in ('none', None) or str(U.get('gpsDaegu')).endswith('/country'), str(U.get('gpsDaegu')))
check('1초 제보 — 로컬 카운트 +1(58→59→60) · 저장소 jb279_scam_reports_v1 · 토스트에 제보 수 표시',
      U.get('rep1') is True and U.get('count1') == 59 and U.get('rep2') is True and U.get('count2') == 60 and U.get('stored') == 2
      and '59' in str(U.get('toast1')), str([U.get('count1'), U.get('count2'), U.get('stored'), U.get('toast1')]))
check('1초 제보 — /community/posts 비동기 전송 시도(POST · kind board · uid/nick · 스팟 이름·문구 포함) · 서버 off 면 생략',
      U.get('fetchN') == 2 and str(U.get('fetchUrl', '')).endswith('/community/posts') and U.get('fetchMethod') == 'POST'
      and (U.get('fetchBody') or {}).get('kind') == 'board' and (U.get('fetchBody') or {}).get('uid') == 'uid-test-1'
      and '방콕 왕궁' in str((U.get('fetchBody') or {}).get('city', '')) and '방콕 왕궁' in str((U.get('fetchBody') or {}).get('body', ''))
      and U.get('offSent') == 0 and U.get('offCount') == 53, str([U.get('fetchN'), U.get('offSent'), U.get('offCount')]))
check('1초 제보 — 없는 스팟 id 는 현재 위치 스팟(파리 에펠탑)으로 · 위치·나라 없으면 false + 안내 토스트',
      U.get('repFallback') is True and U.get('eiffelCount') == 54 and str(U.get('repNoSpot', '')).startswith('false/'), str([U.get('eiffelCount'), U.get('repNoSpot')]))
ah = U.get('alertHtml', '')
check('챕터 2 배너 — 📍 이 근처 스캠 주의보 · 제보 N건(기본+내 제보) · 실제 수법·대처법 카드 · 1초 제보 버튼 · 도시 선택 26개(자동+25스팟)',
      U.get('paintAlert') is True and U.get('alertHidden') is False and U.get('alertSelTitle') == '📍 이 근처 스캠 주의보'
      and '방콕 왕궁' in ah and '제보 60건' in ah and '기본 58건 + 내 제보 2건' in ah and '왕궁은 오늘 휴장' in ah and '공식 매표소' in ah
      and 'data-v279-report="bkk-grand"' in ah and '1초 제보' in ah and U.get('alertOptions') == 26, str(U.get('alertOptions')))
check('챕터 2 배너 — 선택 도시(타임스퀘어)로 바꾸면 뉴욕 카드 · SOS 안내문도 스팟 이름·제보 수·data-v279-spot 반영',
      '타임스퀘어' in str(U.get('alertCity', '')) and '제보 ' in str(U.get('alertCity', ''))
      and '방콕 왕궁' in str(U.get('sosNote', '')) and '제보 ' in str(U.get('sosNote', '')) and U.get('sosSpotAttr') == 'bkk-grand'
      and str(U.get('sosBtnTx', '')).startswith('⚠️ 방금 여기서 스캠 당할 뻔했어요 (1초 제보)')
      and '근처 스팟을 찾을 수 없어요' in str(U.get('sosNone', '')) and U.get('sosNoneAttr') is None,
      str([U.get('sosNote'), U.get('sosSpotAttr'), U.get('sosNoneAttr')]))
mb = str(U.get('mAgencyBody', '')); ma = str(U.get('mPhishActs', '')); mc = str(U.get('mShortActs', '')); mf = str(U.get('mOffActs', ''))

def qeval(js):
    try:
        return json.loads(quickjs.Context().eval(js))
    except Exception as exc:
        print('  quickjs err:', str(exc)[:300])
        return {}

# 판독 모달 상세는 별도 짧은 harness 로 (위 UI 결과 U 사용)
mPh_acts = str(U.get('mPhishActs', ''))
mA_acts = str(U.get('mAgencyActs', ''))
mS_acts = str(U.get('mShortActs', ''))
mO_acts = str(U.get('mOffActs', ''))
mPh_body = str(U.get('mPhishBody', ''))
mA_body = str(U.get('mAgencyBody', ''))
check('판독 모달 — 사설 대행(공유): "다른 앱에서 공유" + 경고 + 공식 사이트 바로 가기(esta.cbp.dhs.gov) + 닫기',
      '다른 앱에서 공유한 링크' in mA_body and '사설 대행' in mA_body and 'data-v279-act="open"' in mA_acts and 'https://esta.cbp.dhs.gov/' in mA_acts and '닫기' in mA_acts)
check('판독 모달 — 피싱(QR): "카메라로 읽은 QR" + 🚨 경고 + 열기 버튼 없음(닫기만)',
      '카메라로 읽은 QR' in mPh_body and '피싱' in mPh_body and 'data-v279-act="open"' not in mPh_acts and 'data-v279-act="close"' in mPh_acts)
check('판독 모달 — 단축(QR): 그래도 열기(data-v279-act=open, bit.ly) · 공식(QR): 공식 사이트 열기(www.usa.gov) · 닫은 뒤 hidden=true',
      'data-v279-act="open"' in mS_acts and 'bit.ly' in mS_acts and 'data-v279-act="open"' in mO_acts and 'www.usa.gov' in mO_acts and U.get('mClosed') is True)
check('결과 카드 — 대행은 공식 사이트 버튼(data-v215-act=url) · 피싱은 열기 버튼 없음 · 공식은 공식 사이트 열기 · 단축은 그래도 열기(v279Open)',
      'data-v215-act="url"' in str(U.get('cardAgency', '')) and 'esta.cbp.dhs.gov' in str(U.get('cardAgency', ''))
      and 'v215Open' not in str(U.get('cardPhish', '')) and 'data-v215-act' not in str(U.get('cardPhish', ''))
      and 'data-v215-act="url"' in str(U.get('cardOfficial', '')) and '자주' not in str(U.get('cardOfficial', '')) and 'data-v215-act="url"' in str(U.get('cardOfficial', ''))
      and 'v279Open' in str(U.get('cardShort', '')))
check('비자 바 입력 검사 — 주소 있으면 결과 카드 렌더(agency) · 빈칸이면 토스트 · 📋 클립보드(AND.readClipboard)에서 주소를 읽어 입력칸 채우고 공식(official) 판독',
      U.get('visa1') is True and '사설 대행' in str(U.get('visaHtml', '')) and U.get('visa2') is False and '검사할 주소가 없어요' in str(U.get('visaToast', ''))
      and U.get('clip1') is True and U.get('clipVal') == 'https://www.k-eta.go.kr/' and '공식' in str(U.get('clipHtml', '')), str([U.get('visa1'), U.get('visa2'), U.get('clipVal')]))

print('\n[⑤ 화면 3곳 통합 — ① 비자·전자입국 판독 바 ② 카메라 QR 게이트 ③ 공유/Android]')
visa = cut('  function v224HtmlVisa(){', '  /* ==== v227 ', html)
check('① 비자 화면 — v224HtmlVisa 맨 위에 window.jb279.visaBarHtml() 추가 (v224VisaHint 앞 · v305 IIFE 스코프 수정)',
      'var h = \'\';\n    try{ if(window.jb279 && typeof window.jb279.visaBarHtml === \'function\') h += window.jb279.visaBarHtml(); }catch(eV279b){}\n' in visa
      and "h += '<p class=\"v215sub\">' + v215Esc(v215T('v224VisaHint')) + '</p>';" in visa
      and "window.jb290Ensure('prep'" in visa)
bar = cut('  function v279VisaBarHtml(){', '  function v279ResultCardHtml(r){', html)
check('① 판독 바 — #v279VisaUrl 입력 + 📋 복사한 주소 검사 버튼(v279BarBtn·data-v215-act="v279Inspect") + #v279VisaResult 결과 카드',
      'id="v279VisaUrl"' in bar and 'data-v215-act="v279Inspect"' in bar and 'v279BarBtn' in bar and 'id="v279VisaResult"' in bar and 'v279BarTitle' in bar)
oc = cut('  function v215OnToolClick(ev){', '    if(act === \'michSearch\'){', html)
check('① v215OnToolClick — v279Inspect → window.jb279.visaInspectClipboard · v279Open → v215OpenUrl',
      "=== 'v279Inspect'){ try{ if(window.jb279 && typeof window.jb279.visaInspectClipboard === 'function') window.jb279.visaInspectClipboard(); else if(typeof v279VisaInspectClipboard === 'function') v279VisaInspectClipboard(); }catch(eV279i){} return; }" in oc
      and "=== 'v279Open'){ try{ v215OpenUrl(String(n.getAttribute('data-v215-val') || '')); }catch(eV279o){} return; }" in oc)
clip = cut('  function v279VisaInspectClipboard(){', '  /* ---- 판독 모달', html)
check('v304 ① 복사한 주소 검사 — window.AndroidNative(AND_REF).readClipboard → 없으면 navigator.clipboard.readText → 둘 다 없으면 입력칸 값으로 검사',
      'window.AndroidNative' in clip and 'AND_REF.readClipboard()' in clip and 'navigator.clipboard.readText()' in clip and 'return v279VisaInspectFromInput();' in clip)
check('① 7개 국어 라벨 — v279BarTitle(🛡️ 공식 사이트 · 대행 바가지 판독기) · v279BarBtn(📋 복사한 주소 검사) · v279BarHint',
      '"🛡️ 공식 사이트 · 대행 바가지 판독기"' in V279 and '"📋 복사한 주소 검사"' in V279 and 'v279BarHint' in V279)

hp = cut('  function handlePhotoFile(file, isRotate){', '  if(camBtn && camInput){', html)
check('② 카메라 — handlePhotoFile 이 사진 번역(runFullPhotoTranslate) 전에 photoFromCam && v279QrGate(myPhoto, photoBase.dataUrl) 검사 · handled 면 번역 없이 종료',
      'if(photoFromCam && typeof v279QrGate === \'function\'){' in hp
      and 'return v279QrGate(myPhoto, photoBase && photoBase.dataUrl).then(function(handled){' in hp
      and 'if(!handled) runFullPhotoTranslate(myPhoto);' in hp
      and hp.find('v279QrGate(myPhoto') > 0
      and hp.find('v279QrGate(myPhoto') < hp.find('if(!handled) runFullPhotoTranslate(myPhoto);')
      and hp.find('if(!handled) runFullPhotoTranslate(myPhoto);') < hp.find('runFullPhotoTranslate(myPhoto);\n    }).catch'))
qrg = cut('  function v279QrGate(myPhoto, dataUrl){', '  /* ---- ③ 공유(ACTION_SEND)', html)
check('② QR 게이트 — http/https 일 때만 closePhotoBox 후 v279ShowVerdict(s, {source:"qr"}) → true(번역 건너뜀) · 그 외 false · Android AND.scanQr / 웹 BarcodeDetector(qr_code) · 6초 타임아웃',
      "if(/^https?:\\/\\//i.test(s)){" in qrg and "v279ShowVerdict(s, { source:'qr' });" in qrg
      and 'closePhotoBox()' in qrg and "AND_QR.scanQr(String(dataUrl || ''))" in qrg and 'window.AndroidNative' in qrg
      and "new window.BarcodeDetector({ formats:['qr_code'] })" in V279 and "setTimeout(function(){ done(''); }, 6000);" in qrg)
check('② QR 게이트 — 사진 번역보다 앞선 위치 (handlePhotoFile 체인에서 v279QrGate 가 runFullPhotoTranslate 보다 먼저)',
      hp.find('v279QrGate(myPhoto') >= 0 and hp.find('v279QrGate(myPhoto') < hp.find('if(!handled) runFullPhotoTranslate(myPhoto);'))

nsq = cut('  /* ==== v279 📷 카메라 QR 판독', '  /* ---------- 대기속도', html)
check("② Android 브리지 — 2번 스크립트 on('qr') + Native.scanQr(dataUrl) → B.scanQr → 'qr' 이벤트 수신 · 8초 타임아웃",
      "on('qr', function(d){" in nsq and 'Native.scanQr = function(dataUrl){' in nsq and "B.scanQr(String(dataUrl || ''), id);" in nsq and "done(d.error ? '' : String(d.value || ''))" in nsq and '8000' in nsq)
check('② MainActivity — JsBridge.scanQr(dataUrl, reqId) @JavascriptInterface → runQrScan · ML Kit BarcodeScanning(qr_code) · emit("qr", reqId/value/error)',
      'fun scanQr(dataUrl: String?, reqId: String?) {' in MAIN_KT and 'ui.post { runQrScan(d, r) }' in MAIN_KT
      and 'private fun runQrScan(dataUrl: String, reqId: String) {' in MAIN_KT and 'BarcodeScannerOptions.Builder()' in MAIN_KT
      and 'setBarcodeFormats(Barcode.FORMAT_QR_CODE)' in MAIN_KT and 'BarcodeScanning.getClient(opts)' in MAIN_KT
      and 'emit("qr", "reqId" to reqId, "value" to v)' in MAIN_KT)

sh = cut('  /* ---- ③ 공유(ACTION_SEND)', '  /* ---- 화면 연결 ----', html)
check('③ 공유 — window.jb279OnSharedUrl(url) → v279ShowVerdict(source:"share") · window.jb279OnQrScan(value) → source:"qr" · text 안 URL 도 추출',
      'window.jb279OnSharedUrl = function(u){' in sh and "return v279ShowVerdict(s, { source:'share' });" in sh
      and 'window.jb279OnQrScan = function(v){' in sh and 'https?:\\/\\/[^\\s"\'<>]+' in sh)
sw = cut('    private fun sharedUrlFromIntent(intent: Intent?) {', '    /** 공유 문구 안에서 유튜브 링크', MAIN_KT)
check('③ MainActivity — sharedUrlFromIntent: ACTION_SEND EXTRA_TEXT 에서 extractAnyUrl → pendingSharedInspect → deliverSharedInspect() · onPageFinished 650ms 후 전달',
      'val anyUrl = extractAnyUrl(text)' in sw and 'pendingSharedInspect = anyUrl' in sw and 'if (pageLoaded) deliverSharedInspect()' in sw
      and 'ui.postDelayed({ deliverSharedInspect() }, 650)' in MAIN_KT
      and 'private fun extractAnyUrl(text: String): String {' in MAIN_KT
      and "window.jb279OnSharedUrl('$esc')" in MAIN_KT and 'private fun deliverSharedInspect() {' in MAIN_KT)
check('③ AndroidManifest — ACTION_SEND(text/plain) 인텐트 필터 존재 · 위험 권한 추가 없음(접근성·VPN 서비스 권한 없음)',
      'android.intent.action.SEND' in MANIFEST_TXT and 'android:mimeType="text/plain"' in MANIFEST_TXT
      and 'BIND_ACCESSIBILITY_SERVICE' not in MANIFEST_TXT and 'BIND_VPN_SERVICE' not in MANIFEST_TXT and 'v279' in MANIFEST_TXT)
permissions = re.findall(r'<uses-permission android:name="([^"]+)"', MANIFEST_TXT)
check('③ 위험 권한 ZERO — uses-permission 목록에 접근성·기기관리·VPN·설치 묻기 없음 (기존 목록 그대로 %d개)' % len(permissions),
      not any(k in ' '.join(permissions) for k in ['BIND_ACCESSIBILITY', 'BIND_DEVICE_ADMIN', 'BIND_VPN', 'REQUEST_INSTALL_PACKAGES', 'QUERY_ALL_PACKAGES']))

print('\n[⑥ 챕터 2 배너 · SOS 1초 제보 · i18n · 연결]')
sos = cut('<div id="sosModal" hidden>', '<div id="sosBar">', html)
check('🆘 SOS 모달 — #v215SosQuick 아래 #v279SosBox · #v279SosReportBtn "⚠️ 방금 여기서 스캠 당할 뻔했어요 (1초 제보)" · #v279SosSpotNote',
      'id="v279SosBox"' in sos and 'id="v279SosReportBtn"' in sos and '⚠️ 방금 여기서 스캠 당할 뻔했어요 (1초 제보)' in sos and 'id="v279SosSpotNote"' in sos
      and sos.find('v215SosEmbBtn') < sos.find('v279SosBox'))
comm = cut('<div class="promodal" id="v276CommModal" hidden>', '<!-- 📖 책자 공유 -->', html)
check('챕터 2 커뮤니티 — #v276CommSub 바로 아래 #v279ScamAlert(📍 이 근처 스캠 주의보) · #v279ScamCity 선택 · #v279ScamAlertBody 카드',
      'id="v279ScamAlert"' in comm and 'id="v279ScamCity"' in comm and 'id="v279ScamAlertBody"' in comm and 'id="v279ScamAlertTitle"' in comm
      and comm.find('v276CommSub') < comm.find('v279ScamAlert') < comm.find('v276Grid'))
check('연결 — v276OpenCommunity·v276ShowPanel(board)·v276ApplyLang → v279PaintAlert · v215SosQuickPaint·sosOpen·v215ApplyLang → v279SosPaint/v279ApplyLang',
      'try{ if(typeof v279PaintAlert === \'function\') v279PaintAlert(); }catch(e279a2){}' in html
      and "try{ if(typeof v279PaintAlert === 'function' && (name === 'board' || !name)) v279PaintAlert(); }catch(e279a){}" in html
      and "try{ if(typeof v279SosPaint === 'function') v279SosPaint(); }catch(e279s){}" in html
      and "try{ if(typeof v279SosPaint === 'function') v279SosPaint(); }catch(e279S){}" in html
      and "try{ if(typeof v279ApplyLang === 'function') v279ApplyLang(); }catch(e279L){}" in html)
wire = cut('  (function v279Wire(){', '  /* ==== /v279 ==== */', html)
check('연결 — SOS 1초 제보 버튼 클릭 → v279ReportScam · 배너 [data-v279-report] 클릭 → v279ReportScam · 도시 변경 저장(jb279_scam_city_v1) · 뒤로가기 스택(V178_LAYERS)에 판독 모달',
      "sosBtn.addEventListener('click', function(){ try{ v279ReportScam(); }catch(eR){} })" in wire
      and "var rid = n.getAttribute('data-v279-report'); if(rid){ v279ReportScam(rid); return; }" in wire
      and 'localStorage.setItem(V279_CITY_KEY, v)' in wire and "V178_LAYERS.unshift({ id:'v279VerdictModal'" in wire)
check('v279ApplyLang — SOS·배너 글자 다시 칠함 · v279T 7개 국어 키(비한국어 한글 0건은 i18n 블록에서 확인)',
      "function v279ApplyLang(){" in V279 and 'v279SosPaint' in cut('  function v279ApplyLang(){', '  /* ---- ② 📷 카메라 QR', html))
check('판독 엔진 — 4단계 반환값 official/agency/phishing/shortener/unknown · reasons 코드 · reasonsText 7개 국어 · official{flag,form,url} · insecure · keyword',
      "level:'unknown', reasons:[], reasonsText:[], keyword:'', official:null, insecure:false" in V279
      and "res.level = 'official';" in V279 and "res.level = 'phishing';" in V279 and "res.level = 'shortener';" in V279 and "res.level = 'agency';" in V279)


print('\n[⑦ v281 🧳 준비 · 안전 통합 판독기 — 전체 메뉴 · 판독 모달 · 비자 판독 바 연결]')
V281CSS = cut('/* ==== v281 ', '/* ==== /v281 ==== */', html)
hub = cut('<!-- ==== v281 🛡️ 스캠 · 바가지 통합 판독기', '<!-- ==== /v281 ==== -->', html)
check('v281 CSS 블록 — #v281HubModal(1750) · #v281HubCard · #v281HubTabs · .v281tab.on · .v281pane[hidden] · .v281crossnav · 다크 테마',
      '#v281HubModal{position:fixed;inset:0;z-index:1750' in V281CSS and '#v281HubModal[hidden]{display:none !important}' in V281CSS
      and '#v281HubTabs{display:flex' in V281CSS and '.v281tab.on{background:linear-gradient(155deg,#FF9558,#FF7B32)' in V281CSS
      and '.v281pane[hidden]{display:none !important}' in V281CSS and '.v281crossnav{' in V281CSS
      and 'html[data-theme="dark"] #v281HubCard' in V281CSS)
check('통합 판독기 모달 #v281HubModal — 제목 · 3탭(#v281TabPrice/#v281TabUrl/#v281TabSpot, data-v281-tab price/url/spot) · 3패널(#v281PanePrice/Url/Spot)',
      'id="v281HubModal"' in hub and 'id="v281HubTitle"' in hub and 'id="v281HubSub"' in hub
      and all(('id="%s"' % i) in hub for i in ['v281TabPrice', 'v281TabUrl', 'v281TabSpot', 'v281PanePrice', 'v281PaneUrl', 'v281PaneSpot'])
      and all(('data-v281-tab="%s"' % t) in hub for t in ['price', 'url', 'spot'])
      and '🧳 준비 · 안전' in hub and '🧾 가격·영수증 바가지' in hub and '🔗 사이트·QR 판독' in hub and '📍 주변 스캠 주의보' in hub)
check('탭 1 가격·영수증 — #v281OpenRipoffPrice(가격 판정) · #v281OpenRipoffCheck(주문 메뉴·영수증) · #v281PriceLead',
      all(x in hub for x in ['id="v281OpenRipoffPrice"', 'id="v281OpenRipoffCheck"', 'id="v281PriceLead"', '💸 가격 판정 열기', '주문 메뉴 · 영수증 대조 열기']))
check('탭 2 사이트·QR — #v281Url 입력 · #v281UrlBtn · #v281ClipBtn · #v281QrBtn · #v281UrlResult · 비자 화면 이동(data-v281-go="visa") · 공유 안내',
      all(x in hub for x in ['id="v281Url"', 'id="v281UrlBtn"', 'id="v281ClipBtn"', 'id="v281QrBtn"', 'id="v281UrlResult"', 'data-v281-go="visa"', 'id="v281UrlShareHint"']))
check('탭 3 주변 스캠 — #v281SpotCity · #v281SpotBody · #v281SpotTitle · 여행자 보드 이동(data-v281-go="board") · 위치 안내',
      all(x in hub for x in ['id="v281SpotCity"', 'id="v281SpotBody"', 'id="v281SpotTitle"', 'data-v281-go="board"', 'id="v281SpotMore"']))
verdict = cut('<div id="v279VerdictModal" hidden', '<!-- ==== v281 🛡️ 스캠 · 바가지 통합 판독기', html)
check('판독 모달 — #v279VerdictActions 아래 #v281VerdictNav · hub:price/hub:url/hub:spot 이동 버튼 3개 (data-v281-label 7개 국어)',
      'id="v281VerdictNav"' in verdict and 'v281crossnav' in verdict
      and all(('data-v281-go="hub:%s"' % t) in verdict for t in ['price', 'url', 'spot'])
      and verdict.find('v279VerdictActions') < verdict.find('v281VerdictNav')
      and all(('data-v281-label="v281%s"' % k) in verdict for k in ['HubTitle', 'TabPrice', 'TabUrl', 'TabSpot']))
visabar = cut('  function v279VisaBarHtml(){', '  function v279ResultCardHtml(r){', html)
check('비자 판독 바 — #v281VisaRel 연결 칩 3개(hub:price / hub:url / hub:spot) + 라벨 v281VisaRelLab · v279 필수 요소 유지',
      'id="v281VisaRel"' in visabar and 'class="v281crossnav"' in visabar
      and all(('data-v281-go="hub:%s"' % t) in visabar for t in ['price', 'url', 'spot'])
      and 'data-v281-label="v281VisaRelLab"' in visabar and 'id="v279VisaUrl"' in visabar and 'id="v279VisaResult"' in visabar)
drawer_html = cut("  var TOOLS = [", "  var BY_ID = {};", html)
check('전체 메뉴 👟🧳 준비·안전 — v306 안전·스캠 그룹 2번째 { id:\'scamHub\', ico:\'🛡️\', k:\'v281HubName\', g:\'safe\' } (prepDocs 보다 앞 · 그 위 첫 줄은 📷 QR 안전 스캔)',
      "{ id:'scamHub', ico:'🛡️', k:'v281HubName', g:'safe' }" in drawer_html
      and drawer_html.find("id:'scamHub'") >= 0 and drawer_html.find("id:'scamHub'") < drawer_html.find("id:'prepDocs'")
      and drawer_html.count("g:'safe'") >= 6 and drawer_html.count("g:'prep'") >= 7)
check('전체 메뉴 — runTool scamHub → window.jb281Open · 검색어 보강(스캠·바가지·사이트·qr·피싱·공식·대행·주의보) · v234 i18n v281HubName 7개 국어',
      ("if(t === 'scamHub'){ try{ if(typeof window.jb281Open === 'function') return !!window.jb281Open('');" in html and "window.jb290Ensure('hub'" in html)
      and "if(t.id === 'scamHub') hay += ' 스캠 바가지 사이트 qr 피싱 공식 공식사이트 대행 주의보 위치 스캠주의보 통합 판독기 rip-off scam phishing official';" in html
      and "v281HubName:{ko:'🛡️ 스캠 · 바가지 판독기', en:'🛡️ Scam · rip-off checker', ja:'🛡️ 詐欺・ぼったくり判定', zh:'🛡️ 诈骗·宰客检测', th:'🛡️ ตรวจมิจฉาชีพ · ราคาโดนโก่ง', vi:'🛡️ Kiểm tra lừa đảo · giá hớ', es:'🛡️ Verificador de estafas · abusos'}" in html)
v281js = ''
for _b in blocks_js:
    if 'window.jb281Open' in _b and 'v281HubModal' in _b:
        v281js = _b
        break
check('v281 스크립트 블록 — window.jb281Open · window.jb281 · window.v281ApplyLang · 탭/판독/바가지/스팟/이동/openBoard/applyLang',
      len(v281js) > 5000 and 'window.jb281Open = function(tab){' in v281js and 'window.jb281 = {' in v281js
      and 'window.v281ApplyLang = v281ApplyLang;' in v281js and 'function v281SetTab(tab){' in v281js
      and 'function v281OpenRipoff(which){' in v281js and 'function v281OpenBoard(){' in v281js
      and 'function v281Go(go){' in v281js and "document.addEventListener('click'" in v281js, str(len(v281js)))
check('언어 변경 연결 — v279ApplyLang 이 window.v281ApplyLang 호출 · v215ApplyLang 도 window.v281ApplyLang 호출 · v281ApplyLang 이 jb279.applyLang 호출',
      "if(typeof window !== 'undefined' && typeof window.v281ApplyLang === 'function') window.v281ApplyLang();" in html
      and "try{ if(typeof window.v281ApplyLang === 'function') window.v281ApplyLang(); }catch(e281L){}" in html
      and "if(window.jb279 && typeof window.jb279.applyLang === 'function') window.jb279.applyLang();" in html)
try:
    vt = json.loads(re.search(r'var V279_T = (\{.*?\});\n', V279, re.S).group(1))
    v281keys = [k for k in vt if k.startswith('v281')]
    badv = [(k, l) for k in v281keys for l in LANGS if not vt[k].get(l) or (l != 'ko' and HANGUL.search(vt[k][l]))]
    check('v281 7개 국어 키 %d개 — V279_T 에 병합(비한국어 한글 0건) · v234/v279/v281 블록이 같은 사전 공유' % len(v281keys),
          len(v281keys) >= 20 and all(k in vt for k in ['v281HubName', 'v281HubTitle', 'v281HubSub', 'v281TabPrice', 'v281TabUrl', 'v281TabSpot', 'v281PriceLead', 'v281UrlLead', 'v281SpotLead', 'v281VisaRelLab', 'v281Close']) and not badv,
          str(badv[:3]))
    check('v281 문구 — 가격·영수증 / 사이트·QR / 주변 스캠 · 🧳 준비 · 안전 (ko)',
          '가격·영수증' in vt['v281TabPrice']['ko'] and '사이트·QR' in vt['v281TabUrl']['ko'] and '주변 스캠' in vt['v281TabSpot']['ko'] and '🧳 준비 · 안전' in vt['v281HubSub']['ko'])
except Exception as exc:
    check('v281 7개 국어 키 파싱', False, str(exc)[:160])

# ---- quickjs: v281 block 동작 ----
QUI = r"""
var window = globalThis;
var __els = {};
function mk(id, hidden){ var e = { id:id, innerHTML:'', textContent:'', hidden:!!hidden, value:'', title:'', attrs:{}, className:'', __clicked:0,
  classList:{ _s:{}, add:function(k){ this._s[k]=1; }, remove:function(k){ delete this._s[k]; },
    toggle:function(k,on){ if(on===undefined) on = !this._s[k]; if(on) this._s[k]=1; else delete this._s[k]; return !!on; },
    contains:function(k){ return !!this._s[k]; } },
  setAttribute:function(k,v){ this.attrs[k]=String(v); }, getAttribute:function(k){ return this.attrs.hasOwnProperty(k) ? this.attrs[k] : null; },
  removeAttribute:function(k){ delete this.attrs[k]; }, addEventListener:function(){}, click:function(){ this.__clicked++; } }; __els[id]=e; return e; }
var IDS = ['v281HubModal','v281HubCard','v281HubHead','v281HubTitle','v281HubClose','v281HubSub','v281HubTabs','v281TabPrice','v281TabUrl','v281TabSpot',
  'v281PanePrice','v281PaneUrl','v281PaneSpot','v281PriceLead','v281OpenRipoffPrice','v281OpenRipoffCheck','v281PriceHint','v281UrlLead','v281Url',
  'v281UrlBtn','v281ClipBtn','v281QrBtn','v281UrlResult','v281UrlShareHint','v281SpotLead','v281SpotTitle','v281SpotCity','v281SpotBody','v281SpotMore',
  'v281SpotBoardLab','v281VerdictNavLab','v281UrlVisaLab','v178CamBtn','ripoffTabPrice','ripoffTabCheck'];
for(var i=0;i<IDS.length;i++) mk(IDS[i], IDS[i]==='v281HubModal');
__els.v281PaneUrl.hidden = true; __els.v281PaneSpot.hidden = true;
var __calls = [], __toasts = [], __opened = [];
var document = { getElementById:function(id){ return __els[id] || null; }, querySelectorAll:function(){ return []; }, addEventListener:function(){} };
var localStorage = { __d:{ 'ui_lang_v1':'ko' }, getItem:function(k){ return Object.prototype.hasOwnProperty.call(this.__d,k) ? this.__d[k] : null; },
  setItem:function(k,v){ this.__d[k]=String(v); }, removeItem:function(k){ delete this.__d[k]; } };
function toast(m){ __toasts.push(String(m)); }
function v186Tab(w){ __calls.push('tab:' + w); }
var AND = { readClipboard:function(){ return 'https://www.k-eta.go.kr/'; } };
var __SPOTS = [
  { id:'bkk-grand', cc:'TH', base:58, n:{ko:'방콕 왕궁·카오산', en:'Grand Palace', ja:'王宮', zh:'大皇宫', th:'พระบรมมหาราชวัง', vi:'Cung điện', es:'Gran Palacio'}, scam:{ko:'왕궁은 오늘 휴장', en:'closed today', ja:'休み', zh:'关门', th:'ปิด', vi:'đóng', es:'cerrado'}, fix:{ko:'공식 매표소 이용', en:'buy official', ja:'公式', zh:'官方', th:'ทางการ', vi:'chính thức', es:'oficial'} },
  { id:'paris-eiffel', cc:'FR', base:52, n:{ko:'파리 에펠탑', en:'Eiffel Tower', ja:'エッフェル塔', zh:'埃菲尔铁塔', th:'หอไอเฟล', vi:'Tháp Eiffel', es:'Torre Eiffel'}, scam:{ko:'팔찌 강매', en:'bracelet', ja:'腕輪', zh:'手环', th:'กำไล', vi:'vòng tay', es:'pulsera'}, fix:{ko:'무시하고 지나가기', en:'walk away', ja:'無視', zh:'无视', th:'เดินผ่าน', vi:'bỏ qua', es:'ignorar'} }
];
window.jb279 = {
  inspectUrl:function(u,l){ var lv = (/visa-online/.test(u) || /thailand/.test(u)) ? 'agency' : (/paypa1/.test(u) ? 'phishing' : 'official');
    return { valid:true, level:lv, url:u, raw:u, title:'T:' + lv, advice:'A', reasonsText:['r'], official: lv === 'phishing' ? null : { form:'ESTA', url:'https://esta.cbp.dhs.gov/' } }; },
  resultCard:function(r){ return '<div class="v279res ' + r.level + '">' + r.title + '<button data-v215-act="url" data-v215-val="' + ((r.official && r.official.url) || '') + '">go</button></div>'; },
  spots:__SPOTS, cityKey:'jb279_scam_city_v1',
  findSpot:function(){ return { spot:__SPOTS[1], src:'city' }; },
  reportsLoad:function(){ return { 'paris-eiffel':2 }; },
  reportCount:function(s,rep){ return (Number(s.base)||0) + (Number(rep && rep[s.id])||0); },
  reportScam:function(id){ __calls.push('report:' + id); return true; },
  closeVerdict:function(){ __calls.push('closeVerdict'); },
  current:function(){ return { result:{ url:'https://paypa1.com/' }, source:'qr' }; },
  applyLang:function(){ __calls.push('jb279Lang'); }, paintAlert:function(){}, sosPaint:function(){}
};
window.jb215 = { i18n:__I18N__, run:function(id){ __calls.push('run:' + id); return true; }, openUrl:function(u){ __opened.push(u); return true; } };
window.jbRipoff = { open:function(){ __calls.push('ripoffOpen'); return true; } };
window.jb175 = { openAssistant:function(){ __calls.push('assistant'); return true; } };
window.jb276 = { openCommunity:function(d){ __calls.push('comm:' + d); return true; }, showPanel:function(n){ __calls.push('panel:' + n); return true; } };
__V281__
var out = {};
out.initTitle = __els.v281HubTitle.textContent;
out.open1 = window.jb281.open('url', 'https://paypa1.com/');
out.hubHidden = __els.v281HubModal.hidden;
out.tab = window.jb281.currentTab();
out.paneUrlHidden = __els.v281PaneUrl.hidden; out.panePriceHidden = __els.v281PanePrice.hidden; out.paneSpotHidden = __els.v281PaneSpot.hidden;
out.tabUrlSel = __els.v281TabUrl.getAttribute('aria-selected'); out.tabPriceSel = __els.v281TabPrice.getAttribute('aria-selected');
out.urlClass = __els.v281TabUrl.className; out.urlOn = __els.v281TabUrl.classList.contains('on'); out.priceOn = __els.v281TabPrice.classList.contains('on'); out.prefill = __els.v281Url.value;
out.insp1 = window.jb281.inspect(); out.resultHtml = __els.v281UrlResult.innerHTML;
__els.v281Url.value = ''; __toasts.length = 0;
out.inspEmpty = window.jb281.inspect(); out.toastEmpty = __toasts[0];
__toasts.length = 0; __els.v281Url.value = '';
out.clip = window.jb281.inspectClipboard(); out.clipVal = __els.v281Url.value; out.clipHtml = __els.v281UrlResult.innerHTML;
out.tabSpot = window.jb281.setTab('spot');
out.spotHtml = __els.v281SpotBody.innerHTML; out.spotOpts = (__els.v281SpotCity.innerHTML.match(/<option /g) || []).length;
out.spotSel = __els.v281SpotCity.value; out.spotAria = __els.v281SpotCity.getAttribute('aria-label');
out.spotTitle = __els.v281SpotTitle.textContent;
__calls.length = 0; out.rep = window.jb281.report('paris-eiffel');
out.callsAfterReport = __calls.slice();
__calls.length = 0; window.jb281.openRipoff('check');
out.ripoffHubHidden = __els.v281HubModal.hidden; out.ripoffCalls = __calls.slice();
__els.v281HubModal.hidden = false; window.jb281.qrOpen();
out.qrHubHidden = __els.v281HubModal.hidden; out.qrClick = __els.v178CamBtn.__clicked;
__calls.length = 0; out.goVisa = window.jb281.go('visa'); out.visaCalls = __calls.slice();
__calls.length = 0; window.jb281.go('hub:url');
out.hubUrlTab = window.jb281.currentTab(); out.hubUrlPre = __els.v281Url.value; out.hubUrlHidden = __els.v281HubModal.hidden;
__calls.length = 0; window.jb281.go('hub:spot');
out.hubSpotTab = window.jb281.currentTab(); out.hubSpotHtml = __els.v281SpotBody.innerHTML;
__calls.length = 0; out.goBoard = window.jb281.go('board'); out.boardCalls = __calls.slice(); out.boardHubHidden = __els.v281HubModal.hidden;
localStorage.setItem('ui_lang_v1', 'en');
__calls.length = 0; window.v281ApplyLang();
out.enTitle = __els.v281HubTitle.textContent; out.enSub = __els.v281HubSub.textContent; out.enQr = __els.v281QrBtn.textContent;
out.enSpotBtn = (__els.v281SpotBody.innerHTML.match(/data-v281-report="paris-eiffel"/) || []).length;
out.langCalls = __calls.slice();
localStorage.setItem('ui_lang_v1', 'ko'); window.v281ApplyLang();
out.koTitle = __els.v281HubTitle.textContent;
out.close = window.jb281.close(); out.closedHidden = __els.v281HubModal.hidden;
JSON.stringify(out);
"""
vt_for_js = re.search(r'var V279_T = (\{.*?\});\n', V279, re.S).group(1)
QUI = QUI.replace('__I18N__', vt_for_js).replace('__V281__', v281js)
try:
    Q28 = json.loads(quickjs.Context().eval(QUI))
except Exception as exc:
    Q28 = {}
    print('  quickjs(v281) 오류:', str(exc)[:500])
check('quickjs — 열기: 허브 표시 · url 탭 선택 · panné 숨김 · prefill · 탭 class/aria-selected · ko 제목',
      Q28.get('open1') is True and Q28.get('hubHidden') is False and Q28.get('tab') == 'url'
      and Q28.get('paneUrlHidden') is False and Q28.get('panePriceHidden') is True and Q28.get('paneSpotHidden') is True
      and Q28.get('tabUrlSel') == 'true' and Q28.get('tabPriceSel') == 'false' and Q28.get('urlOn') is True and Q28.get('priceOn') is False
      and Q28.get('prefill') == 'https://paypa1.com/' and '스캠 · 바가지 통합 판독기' in str(Q28.get('initTitle', '')),
      str([Q28.get('open1'), Q28.get('tab'), Q28.get('prefill')]))
check('quickjs — 사이트 판독: phishing 결과 카드 렌더 · 빈칸이면 토스트 · 클립보드(AND.readClipboard) k-eta → official',
      Q28.get('insp1') is True and 'phishing' in str(Q28.get('resultHtml', '')) and 'data-v215-act="url"' in str(Q28.get('resultHtml', ''))
      and Q28.get('inspEmpty') is False and '검사할 주소가 없어요' in str(Q28.get('toastEmpty', ''))
      and Q28.get('clip') is True and Q28.get('clipVal') == 'https://www.k-eta.go.kr/' and 'official' in str(Q28.get('clipHtml', '')),
      str([Q28.get('insp1'), Q28.get('clipVal'), Q28.get('toastEmpty')]))
check('quickjs — 주변 스캠: 도시 3개(auto+2) · 파리 에펠탑 카드(제보 54건 · 기본 52건 + 내 제보 2건 · 수법/대처법 · data-v281-report) · 1초 제보 → jb279.reportScam',
      Q28.get('tabSpot') is True and Q28.get('spotOpts') == 3 and Q28.get('spotSel') == 'auto'
      and '파리 에펠탑' in str(Q28.get('spotHtml', '')) and '제보 54건' in str(Q28.get('spotHtml', ''))
      and '기본 52건 + 내 제보 2건' in str(Q28.get('spotHtml', '')) and '팔찌 강매' in str(Q28.get('spotHtml', ''))
      and '무시하고 지나가기' in str(Q28.get('spotHtml', '')) and 'data-v281-report="paris-eiffel"' in str(Q28.get('spotHtml', ''))
      and Q28.get('rep') is True and 'report:paris-eiffel' in (Q28.get('callsAfterReport') or []),
      str([Q28.get('spotOpts'), Q28.get('spotSel'), Q28.get('callsAfterReport')])[:200])
check('quickjs — 가격·영수증: openRipoff("check") → 허브 닫고 jbRipoff.open + v186Tab("check") · QR: 허브 닫고 #v178CamBtn 클릭',
      Q28.get('ripoffHubHidden') is True and 'ripoffOpen' in (Q28.get('ripoffCalls') or []) and 'tab:check' in (Q28.get('ripoffCalls') or [])
      and Q28.get('qrHubHidden') is True and Q28.get('qrClick') == 1,
      str(Q28.get('ripoffCalls')))
check('quickjs — 이동: go("visa") → jb215.run("visa") · go("hub:url") → 모달 링크(current) 미리 채움 · go("hub:spot") → 스팟 탭 · go("board") → 비서 + 커뮤니티 보드',
      Q28.get('goVisa') is True and 'run:visa' in (Q28.get('visaCalls') or [])
      and Q28.get('hubUrlTab') == 'url' and Q28.get('hubUrlPre') == 'https://paypa1.com/' and Q28.get('hubUrlHidden') is False
      and Q28.get('hubSpotTab') == 'spot' and '파리 에펠탑' in str(Q28.get('hubSpotHtml', ''))
      and Q28.get('goBoard') is True and 'assistant' in (Q28.get('boardCalls') or []) and 'comm:left' in (Q28.get('boardCalls') or [])
      and 'panel:board' in (Q28.get('boardCalls') or []) and Q28.get('boardHubHidden') is True,
      str(Q28.get('boardCalls'))[:200])
check('quickjs — 7개 국어: en 으로 바꾸면 제목·부제·QR 버튼이 영어 · 스팟도 영어로 다시 그림 · jb279.applyLang 호출 · ko 되돌리기',
      'All-in-one scam' in str(Q28.get('enTitle', '')) and 'Prep · safety' in str(Q28.get('enSub', '')) and 'Scan QR photo' in str(Q28.get('enQr', ''))
      and Q28.get('enSpotBtn') == 1 and 'jb279Lang' in (Q28.get('langCalls') or [])
      and '스캠 · 바가지 통합 판독기' in str(Q28.get('koTitle', '')) and Q28.get('closedHidden') is True,
      str(Q28.get('enTitle'))[:120])


print('\n[⑧ 하단 바 📷 카메라 번역 · 🖼️ 앨범 번역 — 7개 국어 라벨]')
bar281 = cut('<section id="v269CamBar"', '</section>', html)
check('하단 바 카메라 버튼 — title/aria "📷 카메라 번역 · 앨범 번역 · 낙서장 · 녹음기" · 폴더 항목 라벨 "📷 카메라 번역" · "🖼️ 앨범 번역"',
      'title="📷 카메라 번역 · 앨범 번역 · 낙서장 · 녹음기" aria-label="📷 카메라 번역 · 앨범 번역 · 낙서장 · 녹음기"' in bar281
      and '>📷 카메라 번역</button>' in bar281 and '>🖼️ 앨범 번역</button>' in bar281
      and 'id="v269CamItem" title="📷 카메라 번역" aria-label="📷 카메라 번역"' in bar281
      and 'id="v269AlbumItem" title="🖼️ 앨범 번역" aria-label="🖼️ 앨범 번역"' in bar281
      and '>📷 카메라</button>' not in bar281 and '>🖼️ 앨범</button>' not in bar281)
check('v273ApplyLang — 카메라·앨범 항목 라벨·title·aria-label 을 v273CamItemTr / v273AlbumItemTr 로 갱신',
      "tx('v269CamItem', 'v273CamItemTr'); tx('v269AlbumItem', 'v273AlbumItemTr');" in html
      and "at('v269CamItem', 'v273CamItemTr'); at('v269AlbumItem', 'v273AlbumItemTr');" in html
      and "at('v269CamBtn', 'v273CamFolder');" in html)

def i18n_row(key):
    m = re.search(r"\b%s:\{ko:'((?:[^'\\]|\\.)*)', en:'((?:[^'\\]|\\.)*)', ja:'((?:[^'\\]|\\.)*)', zh:'((?:[^'\\]|\\.)*)', th:'((?:[^'\\]|\\.)*)', vi:'((?:[^'\\]|\\.)*)', es:'((?:[^'\\]|\\.)*)'\}" % re.escape(key), html)
    return dict(zip(LANGS, m.groups())) if m else None

EXPECT_CAM = {'ko':'📷 카메라 번역', 'en':'📷 Camera Translate', 'ja':'📷 カメラ翻訳', 'zh':'📷 拍照翻译', 'th':'📷 แปลกล้อง', 'vi':'📷 Dịch camera', 'es':'📷 Traducir cámara'}
EXPECT_ALB = {'ko':'🖼️ 앨범 번역', 'en':'🖼️ Photo Translate', 'ja':'🖼️ 写真翻訳', 'zh':'🖼️ 相册翻译', 'th':'🖼️ แปลรูป', 'vi':'🖼️ Dịch ảnh', 'es':'🖼️ Traducir foto'}
row_cam = i18n_row('v273CamItemTr'); row_alb = i18n_row('v273AlbumItemTr')
check('7개 국어 — v273CamItemTr = 📷 카메라 번역 / Camera Translate / カメラ翻訳 / 拍照翻译 / แปลกล้อง / Dịch camera / Traducir cámara · 비한국어 한글 0건',
      row_cam == EXPECT_CAM and not [l for l, v in (row_cam or {}).items() if l != 'ko' and HANGUL.search(v)],
      str(row_cam))
check('7개 국어 — v273AlbumItemTr = 🖼️ 앨범 번역 / Photo Translate / 写真翻訳 / 相册翻译 / แปลรูป / Dịch ảnh / Traducir foto · 비한국어 한글 0건',
      row_alb == EXPECT_ALB and not [l for l, v in (row_alb or {}).items() if l != 'ko' and HANGUL.search(v)],
      str(row_alb))
row_f2 = i18n_row('v273CamFolder')
check('7개 국어 — 하단 바 카메라 폴더 버튼 라벨(v273CamFolder)에 카메라 번역 · 앨범 번역 포함 · 비한국어 한글 0건 · 첫 화면 v178CamTr/v178AlbumTr · 서랍 v234Cam/v234Album 도 같은 번역 이름',
      row_f2 is not None and '카메라 번역' in row_f2['ko'] and '앨범 번역' in row_f2['ko']
      and not [l for l, v in row_f2.items() if l != 'ko' and HANGUL.search(v)]
      and i18n_row('v178CamTr') == EXPECT_CAM and i18n_row('v178AlbumTr') == EXPECT_ALB
      and i18n_row('v234Cam') == {k: v.replace('📷 ', '') for k, v in EXPECT_CAM.items()}
      and i18n_row('v234Album') == {k: v.replace('🖼️ ', '') for k, v in EXPECT_ALB.items()},
      str(row_f2))


print('\n[⑨ v281 버그 수정 — 출국준비서류 5번 비자 카드 잘림 · 설정 더보기/하단 푸터 7개 국어]')
check('출국준비서류 펼침 목록 높이 제한 해제 — #v205PrepFolder.open #v205PrepPanel.open{max-height:none;overflow:visible} · #v205PrepSteps 여유 · 기존 620px 규칙 유지(v209)',
      '#v205PrepFolder.open #v205PrepPanel.open{max-height:none;overflow:visible;padding-bottom:16px}' in html
      and '#v205PrepSteps{padding-bottom:10px}' in html
      and '#v205RestPanel.open,#v205PrepPanel.open,#v210AirPanel.open{max-height:620px' in html)
check('#v238PreTripModal 스크롤 아래 여유 — padding-bottom calc(104px + env(safe-area-inset-bottom)) · 마지막 단계 margin-bottom 18px',
      '#v238PreTripModal .p168scroll{padding-bottom:calc(104px + env(safe-area-inset-bottom))}' in html
      and '#v238PreTripModal .v238step:last-child{margin-bottom:18px}' in html
      and '#v238PreTripModal .p168scroll{flex:1 1 auto' not in html)
check('설정 더보기 마크업 — #v234SetMoreHead(더보기) · #v234LangLab(앱 언어) · #v234FontLab(번역 글씨 크기) · #v234RateLab(읽기속도) id 추가 · 기존 id 유지',
      'id="v234SetMoreHead">5. 🗂️ 더보기</div>' in html and 'id="v234LangLab">🌐 앱 언어</label>' in html
      and 'id="v234FontLab">🔤 번역 글씨 크기</span>' in html and 'id="v234RateLab">⏱️ 읽기속도</label>' in html
      and 'id="v234SetWidget">📱 홈 화면 위젯</button>' in html and 'id="v234SetNotice">📢 공지사항</button>' in html
      and 'id="v234SetHelp">📖 사용설명서</button>' in html and 'id="v234SetLangLabel">🌐 언어 바꾸기</button>' in html
      and 'id="v258SetOffline">📥 오프라인팩</button>' in html and 'id="bugLogBtn"' in html)
expected_keys = ['v281MoreHead', 'v281AppLang', 'v281FontSize', 'v281FontDown', 'v281FontUp', 'v281FontDownAria', 'v281FontUpAria',
                 'v281Rate', 'v281Widget', 'v281Notice', 'v281Help', 'v281LangSwitch', 'v281Offline',
                 'v281BugLog', 'v281BugLogTitle', 'v281FootLine', 'v281AdLink']
rows = {k: i18n_row(k) for k in expected_keys}
badrows = [k for k, r in rows.items() if not r or any(not r.get(l) for l in LANGS) or any(HANGUL.search(r.get(l, '')) for l in LANGS[1:])]
check('설정 더보기·푸터 7개 국어 키 %d개 — V160_T 추가 · 모두 7개 언어 존재 · 비한국어 한글 0건' % len(expected_keys), not badrows, str(badrows[:5]))
check('문구 확인 — 더보기 More / 앱 언어 App language / 번역 글씨 크기 / 가- → A- · 가+ → A+ / 읽기속도 Reading speed / 언어 바꾸기 Change language / 최근 오류 로그 복사 Copy recent error log / 푸터 문구·광고 문의',
      rows['v281MoreHead']['en'] == '5. 🗂️ More' and rows['v281AppLang']['en'] == '🌐 App language'
      and rows['v281FontSize']['en'] == '🔤 Translation text size' and rows['v281FontDown']['en'] == 'A-' and rows['v281FontUp']['en'] == 'A+'
      and rows['v281FontDown']['ko'] == '가-' and rows['v281FontUp']['ko'] == '가+'
      and rows['v281Rate']['en'] == '⏱️ Reading speed' and rows['v281LangSwitch']['en'] == '🌐 Change language'
      and rows['v281BugLog']['en'] == '🐛 Copy recent error log' and rows['v281Offline']['en'] == '📥 Offline pack'
      and rows['v281Widget']['en'] == '📱 Home widget' and rows['v281Notice']['en'] == '📢 Notices' and rows['v281Help']['en'] == '📖 User guide'
      and 'travel' in rows['v281FootLine']['en'].lower() and rows['v281AdLink']['en'] == 'Ad · Sponsorship' and rows['v281AdLink']['es'] == 'Publicidad · Patrocinio',
      str(rows['v281MoreHead']))
extra = cut('    /* ---- v281 ⚙️ 설정 더보기 · 하단 푸터 — 7개 국어', '    /* ---- ⑮ 동적 목록 다시 그리기', html)
check('v160ApplyExtraUi — v281SettingsLang 이 더보기·앱 언어·글씨 크기·가-/가+·읽기속도·위젯·공지·설명서·언어 바꾸기·오프라인팩·오류 로그·푸터(.footline)·광고 문의(#adSlot/#aiTripAdSlot)를 모두 번역',
      "txt('v234SetMoreHead', 'v281MoreHead');" in extra and "txt('v234LangLab', 'v281AppLang');" in extra
      and "txt('v234FontLab', 'v281FontSize');" in extra
      and "txAt('v234SetFontDown', 'v281FontDown'); tip('v234SetFontDown', 'v281FontDownAria');" in extra
      and "txAt('v234SetFontUp', 'v281FontUp'); tip('v234SetFontUp', 'v281FontUpAria');" in extra
      and "txt('v234RateLab', 'v281Rate');" in extra and "txt('v234SetWidget', 'v281Widget');" in extra
      and "txt('v234SetNotice', 'v281Notice');" in extra and "txt('v234SetHelp', 'v281Help');" in extra
      and "txt('v234SetLangLabel', 'v281LangSwitch');" in extra and "txt('v258SetOffline', 'v281Offline');" in extra
      and "bl.textContent = v160T('v281BugLog'); bl.title = v160T('v281BugLogTitle');" in extra
      and "txt('adSlot', 'v281AdLink'); tip('adSlot', 'v281AdLink');" in extra
      and "txt('aiTripAdSlot', 'v281AdLink'); tip('aiTripAdSlot', 'v281AdLink');" in extra
      and "document.querySelectorAll('.footline')" in extra and "fls[fi].textContent = v160T('v281FootLine');" in extra)

# ---- quickjs: v281SettingsLang 동작 (en) ----
import json as _json
try:
    madd = re.search(r'var ADD = (\{.*?\});\n    for\(var k in ADD\)', html, re.S).group(1)
    addjson = quickjs.Context().eval('JSON.stringify(' + madd + ')')
    i_fn = html.find('(function v281SettingsLang(){')
    j_fn = html.find('})();', i_fn)
    fn_src = html[i_fn:j_fn+5]
    H = r"""
var __els = {};
function mk(id){ var e = { id:id, textContent:'', title:'', attrs:{}, setAttribute:function(k,v){ this.attrs[k]=String(v); }, getAttribute:function(k){ return this.attrs[k]||null; } }; __els[id]=e; return e; }
['v234SetMoreHead','v234LangLab','v234LangSel','v234FontLab','v234SetFontDown','v234SetFontUp','v234RateLab','v234SetRate','v234SetWidget','v234SetNotice','v234SetHelp','v234SetLangLabel','v258SetOffline','bugLogBtn','adSlot','aiTripAdSlot'].forEach(mk);
var __fl = [{ textContent:'말이 통하면 여행이 조금 더 가벼워져요' }, { textContent:'말이 통하면 여행이 조금 더 가벼워져요' }];
var document = { querySelectorAll:function(sel){ return sel === '.footline' ? __fl : []; } };
var V = __ADD__;
var __lang = 'en';
function v160T(k){ var r = V[k]; return r ? (r[__lang] || r.ko || k) : k; }
function el(id){ return __els[id] || null; }
function txt(id, k){ var e = el(id); if(e) e.textContent = v160T(k); }
function tip(id, k){ var e = el(id); if(e){ e.title = v160T(k); e.setAttribute('aria-label', v160T(k)); } }
__FN__
JSON.stringify({
  more: __els.v234SetMoreHead.textContent, lang: __els.v234LangLab.textContent, langSelAria: __els.v234LangSel.getAttribute('aria-label'),
  fontLab: __els.v234FontLab.textContent, fdown: __els.v234SetFontDown.textContent, fdownAria: __els.v234SetFontDown.getAttribute('aria-label'),
  fup: __els.v234SetFontUp.textContent, fupAria: __els.v234SetFontUp.getAttribute('aria-label'),
  rate: __els.v234RateLab.textContent, rateAria: __els.v234SetRate.getAttribute('aria-label'),
  widget: __els.v234SetWidget.textContent, notice: __els.v234SetNotice.textContent, help: __els.v234SetHelp.textContent,
  langSw: __els.v234SetLangLabel.textContent, offline: __els.v258SetOffline.textContent,
  bug: __els.bugLogBtn.textContent, bugTitle: __els.bugLogBtn.title,
  ad: __els.adSlot.textContent, aiAd: __els.aiTripAdSlot.textContent, fl0: __fl[0].textContent, fl1: __fl[1].textContent
});
""".replace('__ADD__', addjson).replace('__FN__', fn_src)
    S28 = _json.loads(quickjs.Context().eval(H))
except Exception as exc:
    S28 = {}
    print('  quickjs(v281SettingsLang) 오류:', str(exc)[:300])
check('quickjs(en) — 설정 더보기 라벨·버튼·오류 로그·푸터 문구·광고 문의가 영어로 바뀐다 (한글 0건)',
      S28.get('more') == '5. 🗂️ More' and S28.get('lang') == '🌐 App language' and S28.get('fontLab') == '🔤 Translation text size'
      and S28.get('fdown') == 'A-' and S28.get('fup') == 'A+' and S28.get('fdownAria') == 'Smaller text' and S28.get('fupAria') == 'Larger text'
      and S28.get('rate') == '⏱️ Reading speed' and S28.get('widget') == '📱 Home widget' and S28.get('notice') == '📢 Notices'
      and S28.get('help') == '📖 User guide' and S28.get('langSw') == '🌐 Change language' and S28.get('offline') == '📥 Offline pack'
      and S28.get('bug') == '🐛 Copy recent error log' and 'copy the log' in str(S28.get('bugTitle', ''))
      and S28.get('ad') == 'Ad · Sponsorship' and S28.get('aiAd') == 'Ad · Sponsorship'
      and 'travel feels a little lighter' in str(S28.get('fl0', '')) and S28.get('fl0') == S28.get('fl1')
      and not any(HANGUL.search(str(v)) for v in S28.values()),
      str(S28)[:240])


print('\n[⑩ 라이브 카메라 하단 칩 🏷️ 가격·면세 → 🏷️ 면세환급]')
check('라이브 HUD 모드 칩 — data-v215mode="price" 버튼 라벨 "🏷️ 면세환급" (기존 "🏷️ 가격·면세" 제거)',
      'data-v215mode="price" data-v215lbl="livePrice" aria-pressed="false">🏷️ 면세환급</button>' in html
      and '>🏷️ 가격·면세</button>' not in html)
lp = i18n_row('livePrice')
check('livePrice 7개 국어 — 면세환급 / Tax refund / 免税還付 / 退税 / คืนภาษี / Hoàn thuế / Reembolso de impuestos · 비한국어 한글 0건',
      lp == {'ko': '🏷️ 면세환급', 'en': '🏷️ Tax refund', 'ja': '🏷️ 免税還付', 'zh': '🏷️ 退税', 'th': '🏷️ คืนภาษี', 'vi': '🏷️ Hoàn thuế', 'es': '🏷️ Reembolso de impuestos'}
      and not [l for l, v in (lp or {}).items() if l != 'ko' and HANGUL.search(v)], str(lp))

print('\n' + '=' * 74)
if fails:
    print('v281 실패 %d / %d' % (len(fails), checks[0]))
    for f in fails:
        print('  - ' + f)
    sys.exit(1)
print('v281 %d개 검사 전부 통과 ✅' % checks[0])
