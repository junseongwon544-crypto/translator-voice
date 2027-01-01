#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v425 검사 — June bee v426 (1.0.226 / versionCode 426) · v425 회귀(버전 갱신) — 글씨 크기 원복 핫픽스
  v417 에서 기본 글씨(md)를 한 단계 올리며 생긴 레이아웃 붕괴를 v416 이전으로 되돌린다.
  ① v417-ux.js --v417fz: md 1.00 · lg 1.12 · xl 1.24 · xxl 1.36 (예전 1.12/1.25/1.40/1.55)
     · md 에서는 body > .wrap · #ch3App .ch3-main · #v417PosBody · #v215ToolScroll · #v281HubModal .v281Body zoom:1(확대 없음)
     · lg/xl/xxl 에서만 zoom + 폭 calc(100% / 배율) 보정
  ② v422-ux.js:69 body > .wrap{width:100% !important} 는 md 전용으로 한정(zoom × width:100% 충돌 제거)
  ③ v396-ux.js pair(): v417 이 올렸던 기본 글씨(md ← 기존 lg×1.12)를 v416 이전 단계로 원복
  ④ 언어 알약(#srcBtn/#tgtBtn) 「🇰🇷 한국어」 1줄 고정(white-space:nowrap)
  ⑤ 여행자 커뮤니티 홈 사진 배너(#v358PlaceComm) flex 압축 방지(flex:0 0 auto) — 납작해짐 0
  ⓪ 정적 — 버전 1.0.226/426 · 미러 SHA · esprima ES5 · index.html ≤ 4,290,000 B · 핵심 불변식 · 7개 국어 공지
  실행: LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v425_qa_bundle.py
"""
import hashlib, json, os, re, subprocess, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
ALERTS = os.path.join(ROOT, 'modules', 'alerts')
SHOTS = '/workspace/work/v425-shots'
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
os.makedirs(SHOTS, exist_ok=True)
sys.path.insert(0, HERE)

PASS = 0; FAIL = 0; FAILS = []
def check(name, cond, detail=''):
    global PASS, FAIL
    if cond:
        PASS += 1; print('  OK   ' + name)
    else:
        FAIL += 1; FAILS.append(name + (' | ' + str(detail)[:1100] if detail != '' else '')); print('  FAIL ' + name + ('  >> ' + str(detail)[:1100] if detail != '' else ''))
def rd(p): return open(p, encoding='utf-8').read()
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()
def J(pg, js): return json.loads(pg.evaluate("() => JSON.stringify(" + js + ")"))

# ============================================================================
#  ⓪ 정적
# ============================================================================
print('\n[⓪ 정적 — 버전 1.0.226/426 · 미러 SHA · esprima ES5 · index.html ≤ 4,290,000 B · v425 CSS 원복 · 7개 국어 공지]')
html = rd(INDEX); idx_bytes = os.path.getsize(INDEX)
gradle = rd(os.path.join(ROOT, 'android/app/build.gradle.kts'))
v160 = rd(os.path.join(ROOT, 'modules/v160-i18n.js'))
v349 = rd(os.path.join(ROOT, 'modules/v349-fixes.js'))
v342 = rd(os.path.join(ROOT, 'modules/v342-beechat-error-report.js'))
v397 = rd(os.path.join(ROOT, 'modules/v397-ux.js'))
v417 = rd(os.path.join(ROOT, 'modules/v417-ux.js'))
v422 = rd(os.path.join(ROOT, 'modules/v422-ux.js'))
v396 = rd(os.path.join(ROOT, 'modules/v396-ux.js'))
notices = rd(os.path.join(ROOT, 'modules/notices.js'))
v326 = rd(os.path.join(ROOT, 'modules/v326-tune-panel.js'))
v318 = rd(os.path.join(ROOT, 'modules/v318-stereo-tier.js'))

check('⓪-1 build.gradle.kts versionCode 426 · versionName "1.0.226"',
      re.search(r'versionCode\s*=\s*426\b', gradle) is not None and 'versionName = "1.0.226"' in gradle)
check('⓪-2 index.html 1.0.226 — 푸터 2곳 · V265_VERSION 226/426 · ver 폴백 226 · 1.0.225 0회 · %d B ≤ 4,290,000 B' % idx_bytes,
      html.count('June bee Version 1.0.226') == 2 and "var V265_VERSION = '1.0.' + '226', V265_VERSION_CODE = 426;" in html
      and "if(!ver) ver = '1.0.' + '226';" in html and '1.0.225' not in html and idx_bytes <= 4290000, idx_bytes)
check('⓪-3 v160 1.0.226 (7) · v349 1.0.226 (7) · v342 1.0.226/426 · v397 fallback 1.0.226',
      v160.count('June bee Version 1.0.226') == 7 and v349.count('June bee Version 1.0.226') == 7
      and "var VERSION = '1.0.226', VERSION_CODE = 426;" in v342 and "return '1.0.226'; }" in v397)
# 미러 SHA
mirror_bad = []
for rel in ['index.html', 'privacy.html', 'manifest.json', 'icon-192.png', 'icon-512.png']:
    a = os.path.join(ROOT, rel); b = os.path.join(ASSETS, rel)
    if not (os.path.exists(a) and os.path.exists(b) and sha(a) == sha(b)): mirror_bad.append(rel)
for f in sorted(os.listdir(os.path.join(ROOT, 'modules'))):
    if not f.endswith('.js'): continue
    a = os.path.join(ROOT, 'modules', f); b = os.path.join(ASSETS, 'modules', f)
    if not (os.path.exists(b) and sha(a) == sha(b)): mirror_bad.append('modules/' + f)
if os.path.isdir(ALERTS):
    for f in sorted(os.listdir(ALERTS)):
        a = os.path.join(ALERTS, f); b = os.path.join(ASSETS, 'modules', 'alerts', f)
        if not (os.path.exists(a) and os.path.exists(b) and sha(a) == sha(b)): mirror_bad.append('modules/alerts/' + f)
check('⓪-4 루트 ↔ android assets 미러 SHA-256 일치 — index · privacy · manifest · 아이콘 · modules/*.js · alerts (0개 불일치)', not mirror_bad, mirror_bad[:6])
# ES5
bad_es5 = []
try:
    import esprima
    for f in sorted(os.listdir(os.path.join(ROOT, 'modules'))):
        if not f.endswith('.js'): continue
        try: esprima.parseScript(rd(os.path.join(ROOT, 'modules', f)))
        except Exception as e: bad_es5.append(f + ':' + str(e)[:60])
    for i, b in enumerate(re.findall(r'<script(?![^>]*\bsrc=)(?![^>]*type="text/plain")[^>]*>(.*?)</script>', html, re.S)):
        try: esprima.parseScript(b)
        except Exception as e: bad_es5.append('index_inline_' + str(i) + ':' + str(e)[:60])
except ImportError:
    bad_es5.append('esprima missing')
check('⓪-5 esprima ES5 — modules/*.js 전체 + index.html 인라인 스크립트 파싱 통과', not bad_es5, bad_es5[:5])
check('⓪-6 v417 --v417fz 원복 — md 1.00 · lg 1.12 · xl 1.24 · xxl 1.36 (옛 1.12/1.25/1.40/1.55 없음)',
      'html[data-font-scale="md"]{--v417fz:1.00}' in v417 and 'html[data-font-scale="lg"]{--v417fz:1.12}' in v417
      and 'html[data-font-scale="xl"]{--v417fz:1.24}' in v417 and 'html[data-font-scale="xxl"]{--v417fz:1.36}' in v417
      and '--v417fz:1.55' not in v417 and '--v417fz:1.40' not in v417 and '--v417fz:1.25' not in v417)
check('⓪-7 v417 md 확대 없음 — md 일 때 body>.wrap · .ch3-main · #v417PosBody · #v215ToolScroll · #v281HubModal .v281Body zoom:1 · lg/xl/xxl 만 zoom + 폭 calc(100% / 배율)',
      'html[data-font-scale="md"] body > .wrap{zoom:1 !important' in v417
      and 'html[data-font-scale="md"] #ch3App .ch3-main{zoom:1 !important' in v417
      and 'html[data-font-scale="md"] #v417PosBody{zoom:1 !important}' in v417
      and 'html[data-font-scale="md"] #v215ToolScroll{zoom:1 !important' in v417
      and 'html[data-font-scale="md"] #v281HubModal .v281Body{zoom:1 !important' in v417
      and 'html[data-font-scale="lg"] body > .wrap,html[data-font-scale="xl"] body > .wrap,html[data-font-scale="xxl"] body > .wrap{zoom:var(--v417fz,1);width:calc(100% / var(--v417fz,1))' in v417
      and 'html[data-font-scale="lg"] #v215ToolScroll,html[data-font-scale="xl"] #v215ToolScroll,html[data-font-scale="xxl"] #v215ToolScroll{zoom:var(--v417fz,1);width:calc(100% / var(--v417fz,1))}' in v417
      and 'html[data-font-scale="lg"] #v281HubModal .v281Body,html[data-font-scale="xl"] #v281HubModal .v281Body,html[data-font-scale="xxl"] #v281HubModal .v281Body{zoom:var(--v417fz,1);width:calc(100% / var(--v417fz,1))}' in v417)
check('⓪-8 v425 CSS 최소 보강 — #srcBtn/#tgtBtn 1줄 고정(white-space:nowrap) · #v276CommCard > #v358PlaceComm/#v287CommFoot flex:0 0 auto(사진 배너 납작해짐 0)',
      '#srcBtn,#tgtBtn,#srcLabel,#tgtLabel{white-space:nowrap !important}' in v417
      and '#v276CommCard > #v358PlaceComm,#v276CommCard > #v287CommFoot{flex:0 0 auto !important}' in v417)
check('⓪-9 v422 body>.wrap width:100% !important — md 전용으로 한정(zoom 1.12 × width 100% 충돌 제거)',
      'html[data-font-scale] body > .wrap{width:100% !important' not in v422
      and 'html[data-font-scale="md"] body > .wrap{width:100% !important;max-width:560px !important;box-sizing:border-box}' in v422)
check('⓪-10 v396 pair() 원복 — md 기준값 그대로 · lg ×1.12 · xl ×1.25 · xxl ×1.40 (v417 의 md←lg 상향 m2 = r5(md * 1.12) 없음)',
      'if (lg == null) { lg = r5(md * 1.12); xl = r5(md * 1.25); xxl = r5(md * 1.4); }' in v396
      and 'm2 = r5(md * 1.12)' not in v396 and "html[data-font-scale=\"md\"] ' + sel + '{font-size:' + md + 'px!important}'" in v396)
n_ok = True
try:
    nbody_i = notices.find('noticeBody:{')
    ko_part = notices[nbody_i:nbody_i + 5200]
    n_ok = '<div class="ncard"><b class="nttl">June bee v425 업데이트</b>' in ko_part
    n_ok = n_ok and ko_part.find('June bee v425 업데이트') < ko_part.find('June bee v424 업데이트')
    for lang_mark in ['June bee v425 update', 'June bee v425 アップデート', 'June bee v425 更新', 'อัปเดต June bee v425', 'Cập nhật June bee v425', 'Actualización June bee v425']:
        if notices.count(lang_mark) != 1: n_ok = False
except Exception:
    n_ok = False
check('⓪-11 notices.js — 맨 위에 v425 공지 카드 1장(7개 국어) 추가 · 바로 아래 v424 카드 유지', n_ok and notices.count('June bee v425 업데이트') == 1 and notices.count('June bee v424 업데이트') == 1)
check('⓪-12 핵심 불변식 — 소음 문턱 -46dB · 증폭 3.2x · 일반 핸즈프리 무음 6초(6000ms) · 오너 5분(300000ms) 그대로',
      'gain: 3.2' in v326 and 'floorDb: -46' in v326 and 'var PAUSE_SILENCE_MS = 6000;' in v318
      and 'var OWNER_PAUSE_SILENCE_MS = 300000;' in v318)

# ============================================================================
#  공통 하네스
# ============================================================================
import v413_diet_bench as B
H = B.load_v410_harness()
MOCK_JS = H['MOCK_JS']
DATE_FIX = "(function(){ try { var OD=Date; var FIX=new OD('2027-01-01T15:30:00+09:00').getTime(); function D(){ if(!(this instanceof D)) return new OD(FIX).toString(); if(arguments.length===0) return new OD(FIX); return new (Function.prototype.bind.apply(OD,[null].concat(Array.prototype.slice.call(arguments))))(); } D.now=function(){ return FIX; }; D.parse=OD.parse; D.UTC=OD.UTC; D.prototype=OD.prototype; window.Date=D; } catch(e){} })();"

def close_popups(pg):
    try:
        pg.evaluate("() => { try{ localStorage.setItem('jb355_deals_pop_v1','2027-01-01'); localStorage.setItem('jb355_deals_bar_v1','2027-01-01'); var p=document.getElementById('v355DealsPop'); if(p) p.hidden=true; var n=document.getElementById('v382NudgeModal'); if(n) n.hidden=true; var q=document.getElementById('v341QrHint'); if(q) q.hidden=true; var hints=document.querySelectorAll('.v341qrHint,.v272logoHint'); for(var i=0;i<hints.length;i++) hints[i].style.display='none'; var sh=document.querySelectorAll('.v420Sheet'); for(var j=0;j<sh.length;j++) sh[j].hidden=true; var fd=document.querySelectorAll('.v420FirstDeal'); for(var k=0;k<fd.length;k++) fd[k].hidden=true; var v=document.getElementById('v265First'); if(v) v.hidden=true; try{ if(window.jb420Ux && jb420Ux.first && typeof jb420Ux.first.close === 'function') jb420Ux.first.close(); }catch(eF){} }catch(e){} }")
    except Exception: pass

def shot(pg, name):
    try:
        close_popups(pg); pg.wait_for_timeout(160)
        pg.screenshot(path=os.path.join(SHOTS, name))
    except Exception as e: print('   [shot err]', name, str(e)[:120])

def boot_ctx(br, w, h, owner=False):
    ctx = br.new_context(viewport={'width': w, 'height': h}, timezone_id='Asia/Seoul', color_scheme='light')
    ctx.add_init_script(DATE_FIX); ctx.add_init_script(H['BRIDGE']); ctx.add_init_script(H['INIT_JS'])
    ctx.add_init_script("try{ localStorage.setItem('jb420_first_closed_v1','2027-01-01'); localStorage.setItem('jb355_deals_pop_v1','2027-01-01'); localStorage.setItem('jb355_deals_bar_v1','2027-01-01'); localStorage.setItem('jb310_coach_done_v1','1'); localStorage.setItem('jb310_coach_n_v1','3'); localStorage.setItem('ai_onboard_done_v1','1'); localStorage.setItem('gemini_key_v1','AIzaTESTKEY_dummy_425'); localStorage.setItem('ai_key_gemini','AIzaTESTKEY_dummy_425'); }catch(e){}")
    def rt(route):
        u = route.request.url
        if u.startswith('file://') or 'fonts.googleapis.com' in u or 'fonts.gstatic.com' in u:
            return route.continue_()
        return route.fulfill(status=200, content_type='application/json', body='{}')
    ctx.route('**/*', rt)
    pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.goto('file://' + INDEX); pg.wait_for_function("() => window.__bootDone === true", timeout=30000); pg.wait_for_timeout(4300)
    pg.evaluate(MOCK_JS); pg.evaluate(H['MOCK2_JS'])
    pg.evaluate("() => { window.__jb381Loc = { lat: 13.75, lng: 100.56 }; }")
    pg.evaluate(H['SEED_FN'], {'owner': owner}); pg.evaluate(H['SEED2_JS'], {'owner': owner})
    pg.wait_for_timeout(600)
    close_popups(pg)
    return ctx, pg, errs

# 한 줄 판정에 쓰이는 헬퍼들 — 화면 밖(넘침)은 부모가 overflow 로 잘라 둔 요소는 제외
OVER_JS = """(function(root, vw){
  function clipped(e){ var p=e.parentElement; while(p && p!==document.body){ var cs=getComputedStyle(p); if(cs.overflowX!=='visible' || cs.overflowX==='clip') return true; p=p.parentElement; } return false; }
  var out=[]; document.querySelectorAll(root).forEach(function(e){ var r=e.getBoundingClientRect(); if(r.width>0 && r.height>0 && (r.right>vw+1 || r.left<-1)){ if(clipped(e)) return; var cs=getComputedStyle(e); if(cs.position==='fixed') return; if(e.tagName==='I' || e.id==='uiLangProbe') return; out.push((e.id|| (typeof e.className==='string'? e.className.split(' ')[0] : e.tagName) || e.tagName)+':'+Math.round(r.left)+'~'+Math.round(r.right)); } });
  return out.slice(0,8);
})(%s, window.innerWidth)"""

with sync_playwright() as p:
    env = dict(os.environ); env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    br = p.chromium.launch(headless=True, env=env, executable_path=EXE, args=['--allow-file-access-from-files'])

    # ========================================================================
    #  A. 모바일 390×844 — 일반 유저 · 기본 md
    # ========================================================================
    print('\n[A. 모바일 390×844 (일반 유저 · 기본 md) — 번역기 홈 · 여행 비서 · 여행자 커뮤니티]')
    ctx, pg, errs = boot_ctx(br, 390, 844, owner=False)
    pg.wait_for_timeout(1500); close_popups(pg)

    a0 = J(pg, """(function(){ var cs=getComputedStyle(document.documentElement); var b=getComputedStyle(document.body); var w=document.querySelector('body > .wrap');
      return { scale: document.documentElement.getAttribute('data-font-scale'), fz: cs.getPropertyValue('--v417fz').trim(), bodyFs: b.fontSize,
        wrapZoom: w? getComputedStyle(w).zoom : null, wrapW: w? Math.round(w.getBoundingClientRect().width):null, wrapL: w? Math.round(w.getBoundingClientRect().left):null,
        sw: document.documentElement.scrollWidth, vw: window.innerWidth }; })()""")
    check('A-1 기본 상태 = md · --v417fz 1.00 · body 16px · .wrap zoom 1 · 폭 390(좌 0) · 가로 넘침 0',
          a0['scale'] == 'md' and a0['fz'] == '1.00' and a0['bodyFs'] == '16px' and a0['wrapZoom'] == '1' and a0['wrapW'] == 390 and a0['wrapL'] == 0 and a0['sw'] <= 390, a0)

    a1 = J(pg, """(function(){ function R(e){ if(!e) return null; var r=e.getBoundingClientRect(); return {l:Math.round(r.left), r:Math.round(r.right), t:Math.round(r.top), b:Math.round(r.bottom)}; }
      var ids=['proBtn','v341QrBadge','v240TrProLink','btSetBtn','v178FloatBtn','setBtn','v273SetWrap']; var hdr={}; ids.forEach(function(id){ hdr[id]=R(document.getElementById(id)); });
      var bl=document.querySelector('.brandline'); var srcL=document.getElementById('srcLabel'), tgtL=document.getElementById('tgtLabel');
      var src=document.getElementById('srcBtn'), tgt=document.getElementById('tgtBtn');
      return { hdr: hdr, brand: R(bl), srcL: R(srcL), tgtL: R(tgtL), src: R(src), tgt: R(tgt), srcWS: getComputedStyle(srcL).whiteSpace,
        over: %s, sw: document.documentElement.scrollWidth, vw: window.innerWidth }; })()""" % (OVER_JS % "'body > .wrap'"))
    hdr_ok = all(v is not None and v['r'] <= 390 and v['l'] >= 0 for v in a1['hdr'].values()) and a1['brand'] and a1['brand']['r'] <= 390
    check('A-2 (원복) 메인 번역기 상단 헤더 안 잘림 — 로고·오프라인팩·QR·Pro·PRO·설정 ⚙️ 모두 화면 안(0≤l<r≤390) · .wrap 가로 넘침 0',
          hdr_ok and a1['over'] == [], a1)
    check('A-3 (원복) 언어 알약 1줄 — #srcLabel/#tgtLabel 높이 ≤ 26px · white-space nowrap · 「🇰🇷 한국어」 두 줄 접힘 0',
          a1['srcL'] and a1['tgtL'] and (a1['srcL']['b'] - a1['srcL']['t'] <= 26) and (a1['tgtL']['b'] - a1['tgtL']['t'] <= 26) and a1['srcWS'] == 'nowrap' and (a1['src']['b'] - a1['src']['t'] <= 50), a1)

    a2 = J(pg, """(function(){ function R(e){ var r=e.getBoundingClientRect(); return {l:r.left, r:r.right, t:r.top, b:r.bottom}; }
      function ov(a,b){ if(!a||!b) return null; return !(a.r<=b.l || b.r<=a.l || a.b<=b.t || b.b<=a.t); }
      var pill=document.getElementById('ch3Launcher'); var pts=['v334TapSrc','v334TapTgt','micBtn','micBtn2'].map(function(id){ return document.getElementById(id); });
      var res={ pill: pill? R(pill):null, pillIn: pill? (pill.getBoundingClientRect().right<=390 && pill.getBoundingClientRect().right>0):null, ov:{}, micH:{} };
      pts.forEach(function(e){ if(e){ res.ov[e.id]=ov(pill? R(pill):null, R(e)); var r=e.getBoundingClientRect(); res.micH[e.id]=Math.round(r.height); } });
      var lab=document.getElementById('micLabel'); res.labH = lab? Math.round(lab.getBoundingClientRect().height):null; res.labWS = lab? getComputedStyle(lab).whiteSpace:null;
      return res; })()""")
    check('A-4 (원복) BeeChat 알약과 원터치 말하기(#v334TapSrc/#v334TapTgt)·누르고 말하기(#micBtn/#micBtn2) 겹침 0 · 알약 화면 안',
          a2['pillIn'] is True and all(v is False for v in a2['ov'].values()) and a2['labH'] is not None and a2['labH'] <= 30 and a2['labWS'] == 'nowrap', a2)
    shot(pg, 'v425_01_translator_home_390.png')

    # ---- 여행 비서 ----
    pg.evaluate("() => { try{ window.__jb346h.oa(); }catch(e){} }"); pg.wait_for_timeout(1800); close_popups(pg); pg.wait_for_timeout(300); close_popups(pg)
    b1 = J(pg, """(function(){ var m=document.getElementById('aiModal'); var sub=document.getElementById('aiContext');
      var r=sub? sub.getBoundingClientRect():null; var cs=sub? getComputedStyle(sub):null;
      return { hidden: m.hidden, l: r? Math.round(r.left):null, r: r? Math.round(r.right):null, h: r? Math.round(r.height):null, fs: cs? cs.fontSize:null,
        txt: sub? sub.textContent.trim():'', over: %s, sw: document.documentElement.scrollWidth, vw: window.innerWidth }; })()""" % (OVER_JS % "'#aiModal'"))
    check('A-5 (원복) 여행 비서 부제 「필요한 여행 도구를 골라 바로 열어 보세요」 1줄(높이 ≤ 30px) · 폭 화면 안 · 가로 넘침 0',
          b1['hidden'] is False and b1['h'] is not None and b1['h'] <= 30 and b1['r'] <= 390 and b1['l'] >= 0 and b1['txt'].startswith('필요한 여행 도구를 골라') and b1['over'] == [] and b1['sw'] <= 390, b1)
    shot(pg, 'v425_02_travel_assistant_390.png')

    # ---- 여행자 커뮤니티 ----
    pg.evaluate("() => { try{ window.__jb346h.oc(); }catch(e){} }"); pg.wait_for_timeout(2000); close_popups(pg)
    c1 = J(pg, """(function(){ var m=document.getElementById('v276CommModal'), card=document.getElementById('v276CommCard');
      var sub=document.getElementById('v276CommSub'); var sr=sub? sub.getBoundingClientRect():null;
      var box=document.getElementById('v358PlaceComm'), btn=box? box.querySelector('.v358PlaceBtn'):null;
      var tiles=Array.prototype.map.call(document.querySelectorAll('#v276Grid .v276item'), function(t){ var r=t.getBoundingClientRect(); return Math.round(r.right); });
      var hdr=document.getElementById('v276CommTitle'); var cr=card? card.getBoundingClientRect():null;
      return { hidden: m.hidden, cardW: cr? Math.round(cr.width):null, cardL: cr? Math.round(cr.left):null,
        subH: sr? Math.round(sr.height):null, subScrollW: sub? sub.scrollWidth:null, subClientW: sub? sub.clientWidth:null,
        boxH: box? Math.round(box.getBoundingClientRect().height):null, btnH: btn? Math.round(btn.getBoundingClientRect().height):null,
        tiles: tiles, titleFs: hdr? getComputedStyle(hdr).fontSize:null,
        over: %s, sw: document.documentElement.scrollWidth, vw: window.innerWidth }; })()""" % (OVER_JS % "'#v276CommModal'"))
    check('A-6 (원복) 여행자 커뮤니티 — 카드 폭 390(좌 0) · 사진 배너 132px 유지(납작해짐 0) · 타일 4열 모두 화면 안 · 부제 잘림 0 · 가로 넘침 0',
          c1['hidden'] is False and c1['cardW'] == 390 and c1['cardL'] == 0 and c1['boxH'] == 132 and c1['btnH'] == 132
          and len(c1['tiles']) >= 8 and all(t <= 390 and t > 0 for t in c1['tiles'])
          and c1['subScrollW'] <= c1['subClientW'] + 1 and c1['over'] == [] and c1['sw'] <= 390, c1)
    shot(pg, 'v425_03_traveler_community_390.png')

    check('A-7 pageerror 0 (모바일 390 전체 흐름)', len(errs) == 0, errs[:3])

    # ---- lg / xl / xxl 배율 확인 (md 아닐 때만 zoom · 폭 보정으로 넘침 0) ----
    pg.evaluate("() => { try{ window.__jb346h.ca(); }catch(e){} }"); pg.wait_for_timeout(500)
    sc_res = {}
    for sc, exp in [('lg', '1.12'), ('xl', '1.24'), ('xxl', '1.36')]:
        pg.evaluate("(s) => { try{ jb396Ux.applyScale(s, false, true); }catch(e) { document.documentElement.setAttribute('data-font-scale', s); } }", sc)
        pg.wait_for_timeout(500); close_popups(pg)
        r = J(pg, """(function(){ var cs=getComputedStyle(document.documentElement); var w=document.querySelector('body > .wrap'); var b=w? w.getBoundingClientRect():null;
          return { fz: cs.getPropertyValue('--v417fz').trim(), zoom: w? getComputedStyle(w).zoom:null, w: b? Math.round(b.width):null, l: b? Math.round(b.left):null, r: b? Math.round(b.right):null, sw: document.documentElement.scrollWidth, vw: window.innerWidth,
            bodyFs: getComputedStyle(document.body).fontSize }; })()""")
        sc_res[sc] = r
    ok_sc = all(sc_res[s]['fz'] == e and sc_res[s]['zoom'] == e and sc_res[s]['r'] is not None and sc_res[s]['r'] <= 390 and sc_res[s]['sw'] <= 391 for s, e in [('lg', '1.12'), ('xl', '1.24'), ('xxl', '1.36')])
    check('A-8 lg 1.12 · xl 1.24 · xxl 1.36 — 그때만 zoom 적용 · .wrap 오른쪽 끝 ≤ 390(폭 보정 calc(100% / 배율)) · 가로 넘침 0', ok_sc, sc_res)
    pg.evaluate("() => { try{ jb396Ux.applyScale('md', false, true); }catch(e){} }"); pg.wait_for_timeout(300)

    # ========================================================================
    #  B. 데스크톱 1280×800 — 일반 유저 · 기본 md
    # ========================================================================
    print('\n[B. 1280×800 (일반 유저 · 기본 md) — 홈 · 여행 비서 · 여행자 커뮤니티 화면 확인]')
    ctxd, pgd, errsd = boot_ctx(br, 1280, 800, owner=False)
    pgd.wait_for_timeout(1500); close_popups(pgd)
    d0 = J(pgd, """(function(){ var w=document.querySelector('body > .wrap'); var b=w? w.getBoundingClientRect():null; var cs=getComputedStyle(document.documentElement);
      return { scale: document.documentElement.getAttribute('data-font-scale'), fz: cs.getPropertyValue('--v417fz').trim(), zoom: w? getComputedStyle(w).zoom:null, w: b? Math.round(b.width):null, sw: document.documentElement.scrollWidth, vw: window.innerWidth, bodyFs: getComputedStyle(document.body).fontSize }; })()""")
    check('B-1 1280×800 기본 md — --v417fz 1.00 · .wrap zoom 1 · 가로 넘침 0(sw ≤ 1280)', d0['scale'] == 'md' and d0['fz'] == '1.00' and d0['zoom'] == '1' and d0['sw'] <= 1280 and d0['bodyFs'] == '16px', d0)
    shot(pgd, 'v425_04_translator_home_1280.png')
    pgd.evaluate("() => { try{ window.__jb346h.oa(); }catch(e){} }"); pgd.wait_for_timeout(1800); close_popups(pgd)
    shot(pgd, 'v425_05_travel_assistant_1280.png')
    d1 = J(pgd, "(function(){ var s=document.getElementById('aiContext'); var r=s? s.getBoundingClientRect():null; return { h: r? Math.round(r.height):null, sw: document.documentElement.scrollWidth }; })()")
    check('B-2 여행 비서 (1280×800) 부제 1줄(≤ 30px) · 가로 넘침 0', d1['h'] is not None and d1['h'] <= 30 and d1['sw'] <= 1280, d1)
    pgd.evaluate("() => { try{ window.__jb346h.oc(); }catch(e){} }"); pgd.wait_for_timeout(2000); close_popups(pgd)
    shot(pgd, 'v425_06_traveler_community_1280.png')
    d2 = J(pgd, """(function(){ var box=document.getElementById('v358PlaceComm'); var m=document.getElementById('v276CommModal');
      return { hidden: m.hidden, boxH: box? Math.round(box.getBoundingClientRect().height):null, sw: document.documentElement.scrollWidth }; })()""")
    check('B-3 여행자 커뮤니티 (1280×800) 사진 배너 132px · 가로 넘침 0', d2['hidden'] is False and d2['boxH'] == 132 and d2['sw'] <= 1280, d2)
    check('B-4 pageerror 0 (1280 흐름)', len(errsd) == 0, errsd[:3])

    br.close()

print('\n==== v425 QA 결과: PASS %d · FAIL %d ====' % (PASS, FAIL))
if FAIL:
    print('\nFAILS:')
    for f in FAILS: print('  - ' + f)
sys.exit(1 if FAIL else 0)
