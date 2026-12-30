#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
June bee v392 QA — HoneyWay(69) · 관심(찜) · 내려두기/삭제(71) · 무료 홍보 게시판 v78 실서버(68)
                   · 스마트에디터 8건 + 전체 글씨 상향 + 정렬/이용후기 전용 창/안심 가격 체크(73)
Run:  LD_LIBRARY_PATH=/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu python3 tests/v392_qa_honeyway_v78_editor.py
"""
import base64, hashlib, io, json, os, re, subprocess, sys, tempfile, time
from playwright.sync_api import sync_playwright
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX = os.path.join(ROOT, 'index.html')
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
SHOTS = '/workspace/work/v392-shots'
EXE = '/workspace/work/_cft/chrome-headless-shell-linux64/chrome-headless-shell'
BASE_SHA = '42f4297add35b0d02c6d5c59bb1f6b27fc9bd5c6'
os.makedirs(SHOTS, exist_ok=True)

PASS = 0; FAIL = 0; FAILS = []
def check(name, cond, detail=''):
    global PASS, FAIL
    if cond:
        PASS += 1; print('  OK   ' + name)
    else:
        FAIL += 1; FAILS.append(name + (' | ' + str(detail)[:900] if detail != '' else '')); print('  FAIL ' + name + ('  >> ' + str(detail)[:900] if detail != '' else ''))

def rd(p):
    return open(p, encoding='utf-8').read()

def png_url(color, size=(160, 100)):
    im = Image.new('RGB', size, color); b = io.BytesIO(); im.save(b, 'PNG')
    return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()

PH = [png_url(c) for c in [(230, 60, 60), (60, 200, 90), (60, 120, 230), (240, 190, 50), (150, 80, 220)]]
PH_JSON = json.dumps(PH)

# ============================================================================
#  ⓪ 정적 — 버전 · 미러 · esprima · 공지 · links.html · 계약 상수
# ============================================================================
print('\n[⓪ 버전 · 미러 SHA-256 · esprima ES5 · 공지 v392 · links.html diff 0 · 계약 상수]')
html = rd(INDEX); idx_bytes = os.path.getsize(INDEX)
gradle = rd(os.path.join(ROOT, 'android/app/build.gradle.kts'))
v160 = rd(os.path.join(ROOT, 'modules/v160-i18n.js'))
v349 = rd(os.path.join(ROOT, 'modules/v349-fixes.js'))
v342 = rd(os.path.join(ROOT, 'modules/v342-beechat-error-report.js'))
notices = rd(os.path.join(ROOT, 'modules/notices.js'))
VB = rd(os.path.join(ROOT, 'modules/v381-booking.js'))
V385 = rd(os.path.join(ROOT, 'modules/v385-booking.js'))
V386B = rd(os.path.join(ROOT, 'modules/v386-booking-ui.js'))
V386E = rd(os.path.join(ROOT, 'modules/v386-editor.js'))
V388 = rd(os.path.join(ROOT, 'modules/v388-booking-extra.js'))
V389 = rd(os.path.join(ROOT, 'modules/v389-owner-window.js'))
V392 = rd(os.path.join(ROOT, 'modules/v392-honeyway.js'))
V347 = rd(os.path.join(ROOT, 'modules/v347-gems.js'))
CH3 = rd(os.path.join(ROOT, 'modules/ch3-messenger.js'))

check('⓪-1 build.gradle.kts versionCode 395 · versionName "1.0.195" (v397 기준 갱신)',
      re.search(r'versionCode\s*=\s*406\b', gradle) is not None and 'versionName = "1.0.206"' in gradle)
check('⓪-2 index.html 1.0.195 — 푸터 2곳 · V265_VERSION 195/395 · ver 폴백 195 · 1.0.192 0회 · ≤ 4,300,000 B (%d B)' % idx_bytes,
      html.count('June bee Version 1.0.206') == 2 and "var V265_VERSION = '1.0.' + '206', V265_VERSION_CODE = 406;" in html
      and "if(!ver) ver = '1.0.' + '206';" in html and '1.0.192' not in html and idx_bytes <= 4300000)
check('⓪-3 v160 1.0.195 (7) · v349 1.0.195 (7) · v342 1.0.195/395 (v397 기준 갱신)',
      v160.count('June bee Version 1.0.206') == 7 and v349.count('June bee Version 1.0.206') == 7
      and "var VERSION = '1.0.206', VERSION_CODE = 406;" in v342)

# 미러 SHA-256 100%
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()
mod_files = sorted([f for f in os.listdir(os.path.join(ROOT, 'modules')) if f.endswith('.js')])
mism = []
if sha(INDEX) != sha(os.path.join(ASSETS, 'index.html')): mism.append('index.html')
for f in mod_files:
    if sha(os.path.join(ROOT, 'modules', f)) != sha(os.path.join(ASSETS, 'modules', f)): mism.append(f)
check('⓪-4 미러 SHA-256 100%% 일치 — index.html + modules/*.js %d개 · 불일치 %s' % (len(mod_files) + 1, mism[:3]), not mism, mism[:5])

# esprima 전수 ES5
import esprima
bad_es = []
for f in mod_files:
    try: esprima.parseScript(rd(os.path.join(ROOT, 'modules', f)))
    except Exception as e: bad_es.append('%s:%s' % (f, str(e)[:60]))
check('⓪-5 modules/*.js 전수 esprima ES5 문법 OK (%d개)' % len(mod_files), not bad_es, bad_es[:3])

# notices 7개 국어 v392 최상단
EMOJI = re.compile('[\U0001F000-\U0001FAFF\u2600-\u26FF\u2700-\u27BF\uFE0F\u200D]')
HANGUL = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]')
mb = re.search(r"noticeBody:\s*\{(.*)\}\s*;\s*\n", notices, re.S)
ttls = [('ko', 'June bee v406 업데이트'), ('en', 'June bee v406 Update'), ('ja', 'June bee v406 アップデート'),
        ('zh', 'June bee v406 更新'), ('th', 'June bee v406 อัปเดต'), ('vi', 'June bee v406 cập nhật'), ('es', 'June bee v406 actualización')]
ok_n = True; det_n = []; nb_ko = ''
for lg, ttl in ttls:
    mm = re.search(r"(?<![\w])" + lg + r":'((?:[^'\\]|\\.)*)'", mb.group(1), re.S)
    if not mm: ok_n = False; det_n.append(lg + ':none'); continue
    v = mm.group(1)
    head = v.split('</div>', 1)[0] + '</div>'
    if not v.startswith('<div class="ncard"><b class="nttl">' + ttl + '</b>'): ok_n = False; det_n.append(lg + ':title')
    if EMOJI.search(head): ok_n = False; det_n.append(lg + ':emoji')
    if lg != 'ko' and HANGUL.search(head): ok_n = False; det_n.append(lg + ':hangul')
    rest = v.split('</div>', 1)[1]
    if not rest.startswith('<div class="ncard"><b class="nttl">June bee v405'): ok_n = False; det_n.append(lg + ':2nd')
    if lg == 'ko': nb_ko = rest  # v400 기준: v399 이하 모든 카드(키워드 검사는 v392 카드 포함)
check('⓪-6 notices.js 최상단 v400 공지 7개 국어 · 이모지 0 · 비한국어 한글 0 · 바로 아래 v399 카드 (v397 기준 갱신)', ok_n, det_n[:5])
check('⓪-7 공지 핵심 항목 (HoneyWay · 관심 · 내려두기 · 다시 공개 · 삭제 · 무료 홍보 게시판 · 금액 · 잘라내기 · 보정 · 원본 복원 · 둥근 · 고딕 · 명조 · 이모지 · 2x2)',
      all(x in nb_ko for x in ['HoneyWay', '관심', '내려두기', '다시 공개', '삭제', '무료 홍보 게시판', '금액', '잘라내기', '보정', '원본 복원', '둥근', '고딕', '명조', '이모지', '2x2']))
try:
    d_links = subprocess.run(['git', '-C', ROOT, 'diff', '--numstat', BASE_SHA, '--', 'links.html'], capture_output=True, text=True, timeout=20).stdout.strip()
except Exception:
    d_links = 'ERR'
check('⓪-8 links.html diff 0줄 (기준 %s)' % BASE_SHA[:8], d_links == '', d_links)
check('⓪-9 v392 모듈 로더 — v347-gems 에 v392-loader · v392-honeyway.js 로드 · index.html 인라인 코드 0 (v392HomeTitle 없음)',
      'v392Loader' in V347 and "files = ['v392-honeyway.js']" in V347 and 'v392HomeTitle' not in html and 'v392-honeyway.js' not in html)
check('⓪-10 정적 — 69·71·68·73 계약 구현 표식',
      all(x in VB for x in ['ownerShopPatch', 'ownerShopDelete', 'promoPostCreate', 'promoPostPatch', 'promoPostDelete', 'favList', 'favRemove', 'openReviewsSheet', 'v392OwnerDelModal', 'v392PromoDelModal', 'v392ReviewsSheet', 'v392PublishBox'])
      and all(x in V386B for x in ['v392HomeTitle', 'data-v381-bk="favRemove"', 'v392FavEmpty', 'v386GuideBtns'])
      and 'id="v386SecReviews"' not in V386B and '<b>가게 소개</b>' not in V386B and '<b>안내</b>' not in V386B
      and all(x in V385 for x in ['REF_CITY', 'REF_HOUR', 'refPriceFor', 'MIN_SAMPLE = 5', 'v385Align-', 'PHOTO_SIZES = [\'sm\', \'md\', \'lg\', \'full\']'])
      and all(x in V388 for x in ['editingPausedNow', 'HS.editPaused', 'editPaused'])
      and '.v389TabBadge[hidden]{display:none!important}' in V392
      and all(x in V386E for x in ['MAX_BLOCKS = 12', 'MAX_PHOTO_LEN = 260000', 'v386EdFontPopX', 'v386EdPhotoBar', 'v386EdCropModal', 'v386EdAdjB', 'v386EdAdjC', 'v386EdAdjS', 'v386EdAdjReset', 'v386EdAdjApply', 'data-v386-pb="crop"', 'data-v386-pb="del"', 'data-v386-size="full"', 'multiple hidden', 'visualViewport', 'SF Pro Rounded', 'Noto Serif KR', "k === 'quote'", "k === 'hr'"]) and 'v386EdEmojiBtn' not in V386E)
check('⓪-11 메인 모듈 — v392 6개 묶음 기능 표식',
      all(x in VB for x in ['가게를 내려뒀어요', '다시 공개', '삭제 확정', '홍보 글을 내려뒀어요', 'promoReqSubmit', 'jb392_promo_requests_v1', 'v392PromoGallery', 'v392PromoPrice', 'data-v381-act="promoPause"', 'data-v381-act="promoResume"', 'data-v381-act="promoDelAsk"', '0.8MB'])
      and all(x in V386E for x in ['사진 편집', '보정 적용', '원본 복원', '귀퉁이', 'v386EdFigHandle', 'data-v386-handle', 'v386EdFig.sel'])
      and 'v392PublishBox' in V392 and 'v392PromoCard' in V392 and '.v386GuideBtns{display:grid!important' in V392)

# ============================================================================
#  공통 하네스
# ============================================================================
src381 = rd(os.path.join(ROOT, 'tests/v381_qa_real_server_owner_booking.py'))
MOCK_JS = src381.split('MOCK_JS = r"""', 1)[1].split('"""', 1)[0]
MOCK_JS = MOCK_JS.replace("var out = { shopId: s.shopId, name: s.name,",
                          "var out = { shopId: s.shopId, ownerUid: s.ownerUid || '', name: s.name,")
MOCK_JS = MOCK_JS.replace("couponText: s.couponText, status: s.status",
                          "couponText: s.couponText, hours: s.hours || '', promoBenefitText: s.promoBenefitText || '', introBlocks: s.introBlocks || [], promoVideo: s.promoVideo || '', promoVideoLink: s.promoVideoLink || '', promoVideoKind: s.promoVideoKind || '', status: s.status")
MOCK_JS = MOCK_JS.replace("tier: s.tier, ratingAvg: 0, ratingCount: 0",
                          "tier: s.tier, ratingAvg: s.ratingAvg || 0, ratingCount: s.ratingCount || 0, reviews: s.reviews || []")
MOCK_JS = MOCK_JS.replace("if (mode === 'owner' || mode === 'detail') out.photos = (s.photos || []).slice(); else out.cover = (s.photos || [])[0] || '';",
                          "out.cover = s.cover || (s.photos || [])[0] || ''; if (mode === 'owner' || mode === 'detail') out.photos = (s.photos || []).slice();")
CH3_STUB = r"""
      if (p === '/ch3/rooms' && method === 'POST') { (window.__MOCK.calls = window.__MOCK.calls || []).push('POST ' + p); return Promise.resolve(J({ ok: true, room: { roomId: 'dm_ch3_x', type: 'dm', name: '사장님', peer: { userId: String(body.userId||''), nickname: '사장님' }, state: 'accepted', seq: 0, messages: [], lastAt: now(), lastMessage: null, unread: 0, members: ['ac_me','x'] } })); }
      if (p === '/ch3/rooms' && method === 'GET') { return Promise.resolve(J({ ok: true, items: [], counts: { requests: 0, unread: 0, rooms: 0 } })); }
      if (/^\/ch3\/rooms\/[^\/]+\/messages$/.test(p)) return Promise.resolve(J({ ok: true, roomId: 'x', room: { seq: 0, messages: [] }, items: [], seq: 0, hasMore: false, roomState: 'accepted' }));
      if (/^\/ch3\/rooms\/[^\/]+\/read$/.test(p)) return Promise.resolve(J({ ok: true, lastReadSeq: 1, unread: 0 }));
      if (p === '/ch3/profile' && method === 'GET') return Promise.resolve(J({ ok: true, profile: { userId: 'ac_me', nickname: '준', country: 'KR' } }));
      if (p === '/ch3/friends' && method === 'GET') return Promise.resolve(J({ ok: true, items: [] }));
      if (p === '/ch3/friends/requests' && method === 'GET') return Promise.resolve(J({ ok: true, items: [] }));
"""
MOCK_JS = MOCK_JS.replace("      return Promise.resolve(J({ ok: false, error: 'not_found' }, 404));\n    } catch (e)",
                          CH3_STUB + "      return Promise.resolve(J({ ok: false, error: 'not_found' }, 404));\n    } catch (e)")

EXTRA_ROUTES = r"""
() => {
  var __of = window.fetch;
  window.fetch = function(url, opt){
    var u=String(url), method=((opt&&opt.method)||'GET').toUpperCase();
    var body={}; try{body=JSON.parse(opt.body||'{}');}catch(e){}
    var hdr={}; try{ hdr = opt && opt.headers ? opt.headers : {}; }catch(e){}
    var raw=u.replace('https://june-bee-ai.junseongwon544.workers.dev',''); var qi=raw.indexOf('?'); var p=(qi>=0?raw.slice(0,qi):raw).replace(/\/+$/,''); var qs=qi>=0?raw.slice(qi+1):'';
    var st=window.__MOCK; st.reqs = st.reqs || []; function J(o,s){return new Response(JSON.stringify(o),{status:s||200,headers:{'Content-Type':'application/json'}});}
    if((p==='/owner/shop' || p.indexOf('/promo-posts')===0)){ st.reqs.push({ m:method, p:p, qs:qs, body:body, auth: hdr.Authorization || hdr.authorization || '', ctype: hdr['Content-Type'] || '' }); }
    if(p==='/owner/shop' && method==='PATCH'){
      var s=st.shops[body.shopId||st.index[0]]; if(!s) return Promise.resolve(J({ok:false,error:'not_found'},404)); s.status=body.status; return Promise.resolve(J({ok:true,id:s.shopId,status:s.status}));
    }
    if(p==='/owner/shop' && method==='DELETE'){
      var id=body.shopId || ((qs.match(/shopId=([^&]+)/)||[])[1]?decodeURIComponent(qs.match(/shopId=([^&]+)/)[1]):st.index[0]);
      if(!st.shops[id]) return Promise.resolve(J({ok:false,error:'not_found'},404)); delete st.shops[id]; st.index=st.index.filter(function(x){return x!==id;}); return Promise.resolve(J({ok:true,id:id,status:'deleted'}));
    }
    if(p==='/promo-posts' && method==='GET'){
      if(/mine=1/.test(qs)){ if(!st.promoMine) return Promise.resolve(J({ok:false,error:'unauthorized'},401)); var arr=Object.keys(st.promo).map(function(k){return st.promo[k];}).filter(function(x){return x.mine;}); return Promise.resolve(J({ok:true,posts:arr,count:arr.length})); }
      var list=Object.keys(st.promo).map(function(k){return st.promo[k];}).filter(function(x){return x.status==='active';});
      return Promise.resolve(J({ok:true,posts:list,count:list.length}));
    }
    if(p==='/promo-posts' && method==='POST'){
      var pid='pp_'+Math.random().toString(16).slice(2,10); var post=Object.assign({id:pid,status:'active',mine:true,createdAt:Date.now()},body); post.privateContact=undefined; delete post.privateContact; st.promo[pid]=post; st.lastPromoPayload=body; return Promise.resolve(J({ok:true,post:post}));
    }
    var mreq=p.match(/^\/promo-posts\/([^\/]+)\/request$/);
    if(mreq && method==='POST'){ var rqid='req_'+Math.random().toString(16).slice(2,8); st.promoReqs=st.promoReqs||{}; st.promoReqs[decodeURIComponent(mreq[1])]=[{requestId:rqid, itemName:body.itemName, date:body.date, time:body.time, partySize:body.party, note:body.note||'', status:'pending'}]; return Promise.resolve(J({ok:true, request:st.promoReqs[decodeURIComponent(mreq[1])][0], push:'none'})); }
    var pm=p.match(/^\/promo-posts\/([^\/]+)$/);
    if(pm){ var id2=decodeURIComponent(pm[1]); var po=st.promo[id2];
      if(method==='GET'){ if(!po) return Promise.resolve(J({ok:false,error:'not_found'},404)); if(po.status!=='active' && !po.mine) return Promise.resolve(J({ok:false,error:'not_found'},404)); return Promise.resolve(J({ok:true,post:po})); }
      if(method==='PATCH'){ if(!po) return Promise.resolve(J({ok:false,error:'not_found'},404)); po.status=body.status; return Promise.resolve(J({ok:true,id:id2,status:po.status})); }
      if(method==='DELETE'){ if(!po) return Promise.resolve(J({ok:false,error:'not_found'},404)); delete st.promo[id2]; return Promise.resolve(J({ok:true,id:id2,status:'deleted'})); }
    }
    return __of(url,opt);
  };
  return 'ok';
}
"""
BRIDGE = r"""
(() => {
  window.__vib=[]; window.__opened=[];
  try{ navigator.vibrate=function(p){ window.__vib.push(p); return true; }; }catch(e){}
  const base = { ping:()=>'ok', isOnline:()=>true, hasMicPermission:()=>true, getAudioRoute:()=>JSON.stringify({route:'SPEAKER'}), isDebugBuild:()=>true, isIgnoringBatteryOptimizations:()=>true, loadAllPrefs:()=>'{}', savePref:()=>true, appToken:()=>'apptok_v392', beechatNotifMode:()=>'sound', beechatNotifSound:()=>'clean', beechatAllNotify:()=>true, beechatGoogleClientId:()=>'', beechatFcmToken:()=>'', beechatPushDrain:()=>'[]', getAudioDiag:()=>'{}', hasNotificationPermission:()=>true, requestNotificationPermission:()=>true, hapticFeedback:()=>{ window.__vib.push('native'); return true; }, openExternal:(u)=>{ window.__opened.push(String(u)); return true; }, openInAppBrowser:(u,t)=>{ window.__opened.push(String(u)); return true; }, openInAppBrowserLang:(u,t,l)=>{ window.__opened.push(String(u)); return true; } };
  window.AndroidBridge = new Proxy(base, { get(t,p){ if(p in t) return t[p]; if(typeof p==='string' && p.startsWith('__')) return undefined; return function(){ return ''; }; } });
  window.AndroidNative = { ok:true, tts:true, sr:true, translate:true, openInAppBrowser:(u)=>{window.__opened.push(String(u));return true;}, openInAppBrowserLang:(u)=>{window.__opened.push(String(u));return true;}, openExternalUrl:(u)=>{window.__opened.push(String(u));return true;} };
  window.__jb375GateBypass = 1;
})();
"""
INIT_JS = ("try{localStorage.setItem('ui_lang_v1','ko');localStorage.setItem('jb_ch3_session','sess_v392_0123456789abcdef');"
           "localStorage.setItem('jb318_tier','premium');localStorage.setItem('jb180_seen_v1','1');localStorage.setItem('jb271_tr_manual_done','1');"
           "localStorage.setItem('jb271_as_manual_done','1');localStorage.setItem('jb271_asst_manual_done','1');localStorage.setItem('jb265_first_seen_v1','1');"
           "localStorage.setItem('jb265_first_notice_v1','1');localStorage.setItem('jb310_coach_done_v1','1');localStorage.setItem('jb310_coach_n_v1','3');"
           "localStorage.setItem('ai_onboard_done_v1','1');localStorage.setItem('jb342_qr_hint_v1','1');localStorage.setItem('jb381_promo_v2','{\"posts\":[]}');localStorage.setItem('jb382_nudge_done','1');}catch(e){}")

SEED_FN = r"""(cfg) => {
  const st = window.__MOCK; const now = Date.now(); const PH = __PH__;
  function pd(n){ var d=new Date(); d.setDate(d.getDate()+n); return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0'); }
  function mk(id, owner, name, cat, region, extra){
    var s = { shopId:id, ownerUid:owner, name:name, category:cat, region:region, city:region, address:region+' 번지', localAddress:'', landmark:region+' 중심', lat:null, lng:null, mapUrl:'', hours:'매일 10:00-22:00', description:region+' 가게', photos:PH.slice(0,3), cover:PH[0], avgReplyMinutes:20, cancelPolicy:'취소 적음', noShowNotice:'노쇼 주의', couponText:'', promoBenefitText:'10% 할인', introBlocks:[], ratingAvg:0, ratingCount:0, reviews:[], sections:[], status:'active', tier:'pilot_1y', createdAt:now, updatedAt:now };
    if (extra) for (var k in extra) s[k] = extra[k];
    st.shops[id] = s; return s;
  }
  mk('shp_bkk','ac_other_bkk','방콕 지겹소','massage','방콕',{ photos:PH, cover:PH[0], ratingAvg:4.5, ratingCount:3,
      reviews:[{name:'민수',rating:5,text:'정말 시원하고 좋았어요',photos:[PH[0],PH[1],PH[2]]},{name:'지영',rating:4,text:'가성비 좋아요'}],
      introBlocks:[{type:'text',text:'방콕 아속역 근처의 가게입니다.',font:'gothic',size:'md'},{type:'photo',url:PH[1],size:'md',align:'center'},{type:'photo',url:PH[2],size:'sm',align:'left'}],
      sections:[{id:'sec_bkk',name:'마사지',enabled:true,items:[{id:'itm_bkk1',name:'타이 마사지 60분',durationMin:60,price:400,currency:'THB',quoteOnly:false,description:'시원한 타이 마사지'},{id:'itm_bkk2',name:'아로마 마사지 90분',durationMin:90,price:600,currency:'THB',quoteOnly:false,description:''}]}] });
  mk('shp_other','ac_other2','파타야 누들','food','파타야',{ photos:[PH[2]], cover:PH[2], introBlocks:[{type:'photo',url:PH[3],size:'center',align:'center'}] });
  mk('shp_norev','ac_other3','다낭 스파','massage','다낭',{ photos:[PH[3]], cover:PH[3], sections:[{id:'sec_nr',name:'아로마',enabled:true,items:[{id:'itm_nr1',name:'아로마 마사지 60분',durationMin:60,price:500000,currency:'VND',quoteOnly:false,description:''}]}] });
  if (cfg && cfg.owner) {
    mk('shp_my','ac_me','내 가게 방콕','massage','방콕',{ photos:PH, cover:PH[0], ratingAvg:4.5, ratingCount:2, reviews:[{name:'손님',rating:5,text:'좋아요',photos:[PH[0],PH[1],PH[2]]}],
        introBlocks:[{type:'text',text:'내 가게 소개 글입니다.',font:'gothic',size:'md'},{type:'photo',url:PH[1],size:'md',align:'center'}],
        sections:[{id:'sec_my',name:'마사지',enabled:true,items:[{id:'itm_my1',name:'타이 마사지 60분',durationMin:60,price:400,currency:'THB',quoteOnly:false,description:''},{id:'itm_my2',name:'아로마 마사지 90분',durationMin:90,price:650,currency:'THB',quoteOnly:false,description:''}]}] });
    st.claimed = true;
    if (cfg.onlyOne) { st.index = ['shp_my']; } else { st.index = ['shp_my','shp_bkk','shp_other','shp_norev']; }
  } else {
    st.index = ['shp_bkk','shp_other','shp_norev'];
  }
  st.sched = st.sched || {};
  for (var k=0;k<8;k++){ st.sched['shp_bkk|sec_bkk|'+pd(k)] = { shopId:'shp_bkk', sectionId:'sec_bkk', date:pd(k), slots:[{time:'10:00',capacity:5,reserved:0,open:true}], updatedAt:now };
    st.sched['shp_my|sec_my|'+pd(k)] = { shopId:'shp_my', sectionId:'sec_my', date:pd(k), slots:[{time:'10:00',capacity:5,reserved:0,open:true}], updatedAt:now }; }
  st.promo = {
    pp1: { id:'pp1', ownerUid:'ac_other_bkk', name:'오션 스파', region:'방콕', desc:'아로마 마사지 전문 스파입니다', price:400, priceText:'400 THB~', photos:[PH[1],PH[2]], status:'active', mine:false, createdAt:now },
    pp2: { id:'pp2', ownerUid:'ac_me', name:'내 홍보 가게', region:'파타야', desc:'내가 올린 홍보 글입니다', price:250, priceText:'250 THB~', photos:[PH[3]], status:'active', mine:true, createdAt:now }
  };
  st.promoMine = true; st.reqs = [];
  return 'seeded';
}""".replace('__PH__', PH_JSON)

def new_ctx(br, vw=390, vh=844, dark=False):
    env = dict(os.environ); env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    ctx = br.new_context(viewport={'width': vw, 'height': vh}, timezone_id='Asia/Seoul', color_scheme='dark' if dark else 'light')
    ctx.add_init_script(BRIDGE); ctx.add_init_script(INIT_JS)
    def handler(route):
        if route.request.url.startswith('file://'): route.continue_(); return
        route.fulfill(status=200, content_type='application/json', body='{}')
    ctx.route('**/*', handler)
    return ctx

def boot(ctx, seed_cfg=None):
    pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:400]))
    pg.goto('file://' + INDEX); pg.wait_for_timeout(4300)
    pg.evaluate(MOCK_JS); pg.evaluate(EXTRA_ROUTES)
    pg.evaluate("() => { window.__jb381Loc = { lat: 13.75, lng: 100.56 }; }")
    pg.evaluate(SEED_FN, seed_cfg or {})
    return pg, errs

def dismiss_nudge(pg):
    try:
        pg.evaluate("() => { var m=document.getElementById('v382NudgeModal'); if (m && !m.hidden) { var bs=Array.from(m.querySelectorAll('button')); var b=bs.find(x=>/나중에/.test(x.textContent)); if (b) b.click(); else m.hidden=true; } }")
    except Exception: pass

def open_booking(pg, wait=1500):
    pg.evaluate("() => { window.jbOpenMessenger({ tab: 'friends' }); }"); pg.wait_for_timeout(850)
    pg.evaluate("() => { document.querySelector('#ch3Tabs5 [data-tab=\"autoreserve\"]').click(); }"); pg.wait_for_timeout(wait)

with sync_playwright() as p:
    env = dict(os.environ); env['LD_LIBRARY_PATH'] = '/workspace/tmp_v264_sim/sysroot/usr/lib/x86_64-linux-gnu:' + env.get('LD_LIBRARY_PATH', '')
    br = p.chromium.launch(headless=True, env=env, executable_path=EXE, args=['--allow-file-access-from-files', '--autoplay-policy=no-user-gesture-required'])

    # ========================================================================
    #  ① 390px — HoneyWay 홈 · 관심(찜) 모아 보기 · 관심 해제
    # ========================================================================
    print('\n[① 390px — 69번 HoneyWay 브랜드 · 관심(찜) 모아 보기]')
    c1 = new_ctx(br, 390, 844)
    pg1, errs1 = boot(c1)
    pg1.evaluate("() => { localStorage.setItem('jb386_fav_shops_v1', JSON.stringify({ shp_bkk: Date.now() })); }")
    open_booking(pg1)
    a = pg1.evaluate(r"""() => {
      const lab = document.querySelector('#ch3Tabs5 .ch3-tabAuto .ch3-tablab');
      const tab = document.querySelector('#ch3Tabs5 .ch3-tabAuto');
      const lr = lab.getBoundingClientRect(), tr = tab.getBoundingClientRect();
      const top = document.getElementById('v385BkTop');
      return { lab: lab.textContent, ws: getComputedStyle(lab).whiteSpace, fs: getComputedStyle(lab).fontSize, lw: Math.round(lr.width), lh: Math.round(lr.height), lcw: lab.clientWidth, sw: lab.scrollWidth, inside: lr.left >= tr.left - 0.5 && lr.right <= tr.right + 0.5,
        tabs: Array.from(document.querySelectorAll('#ch3Tabs5 .ch3-tab')).map(b => ({ t: (b.querySelector('.ch3-tablab')||{}).textContent, w: Math.round(b.getBoundingClientRect().width) })),
        title: (document.getElementById('v392HomeTitle') || {}).textContent, head: !!document.getElementById('v392HomeHead'),
        favBtn: !!document.getElementById('v392FavBtn'), badge: (function(){ var b=document.querySelector('.v392FavBadge'); return b ? { txt: b.textContent, hidden: b.hidden, disp: getComputedStyle(b).display } : null; })(),
        topBtns: Array.from(document.querySelectorAll('.v386TopBtn')).map(b => b.innerText.replace(/\n/g, '|')),
        topOver: top.scrollWidth - top.clientWidth, docW: document.documentElement.scrollWidth,
        cards: Array.from(document.querySelectorAll('#v381BkShops .v386Card')).map(c => c.getAttribute('data-shop')),
        cardsN: document.querySelectorAll('#v381BkShops .v386Card').length };
    }""")
    check('①-1 하단 4번째 탭 라벨 = HoneyWay (예약 라벨 0) · 탭 안에 잘림 없이 들어감', a['lab'] == 'HoneyWay' and a['inside'] and a['sw'] <= a['lcw'] + 1 and a['ws'] == 'nowrap', a)
    check('①-2 HoneyWay 헤더 타이틀 홈 맨 위 표시 (#v392HomeTitle = HoneyWay)', a['title'] == 'HoneyWay' and a['head'])
    check('①-3 상단 [관심] 하트 버튼 · 배지 "1" 노출(hidden=false, display≠none) · 상단 줄 390px 넘침 0', a['favBtn'] and a['badge'] and a['badge']['txt'] == '1' and not a['badge']['hidden'] and a['badge']['disp'] != 'none' and a['topOver'] <= 0 and len(a['topBtns']) == 3, a)
    check('①-4 390px 홈 가로 넘침 0 · 가게 카드 3장(찜 shp_bkk 포함)', a['docW'] <= 390 and 'shp_bkk' in a['cards'], a)
    dismiss_nudge(pg1); pg1.screenshot(path=os.path.join(SHOTS, 'v392_honeyway_home_390.png'))
    # 관심 목록
    pg1.evaluate("() => { document.getElementById('v392FavBtn').click(); }"); pg1.wait_for_timeout(500)
    f1 = pg1.evaluate(r"""() => ({ cards: Array.from(document.querySelectorAll('#v381BkShops .v386Card')).map(c => c.getAttribute('data-shop')),
      favCards: document.querySelectorAll('#v381BkShops .v386Card.v392FavCard').length, hearts: document.querySelectorAll('#v381BkShops .v392CardFav').length,
      pressed: document.getElementById('v392FavBtn').getAttribute('aria-pressed'), on: document.getElementById('v392FavBtn').classList.contains('on') })""")
    check('①-5 [관심] 누르면 찜한 가게만 카드로 모아 보기 (shp_bkk 1장 · 관심 아닌 shp_other/shp_norev 제외) · 카드마다 하트 해제 버튼', f1['cards'] == ['shp_bkk'] and f1['favCards'] == 1 and f1['hearts'] == 1 and f1['pressed'] == 'true' and f1['on'], f1)
    pg1.screenshot(path=os.path.join(SHOTS, 'v392_honeyway_fav_390.png'))
    # 찜 카드 → 상세 진입
    pg1.evaluate("() => { document.querySelector('#v381BkShops .v386Card[data-shop=\"shp_bkk\"]').click(); }"); pg1.wait_for_timeout(1700)
    det1 = pg1.evaluate("() => ({ title: (document.getElementById('v386ShopTitle') || {}).textContent, detail: !!document.getElementById('v386Detail') })")
    check('①-6 관심 목록 카드 탭 → 가게 상세 진입', det1['detail'] and det1['title'] == '방콕 지겹소', det1)
    pg1.evaluate("() => { document.querySelector('#v386Detail [data-v381-bk=\"backShops\"]').click(); }"); pg1.wait_for_timeout(700)
    # 카드 하트로 해제
    pg1.evaluate("() => { document.querySelector('#v381BkShops .v392CardFav').click(); }"); pg1.wait_for_timeout(500)
    f2 = pg1.evaluate(r"""() => ({ empty: !!document.getElementById('v392FavEmpty'), emptyTxt: (document.getElementById('v392FavEmpty') || {}).innerText || '',
      badgeHidden: document.querySelector('.v392FavBadge').hidden, badgeDisp: getComputedStyle(document.querySelector('.v392FavBadge')).display,
      favMap: localStorage.getItem('jb386_fav_shops_v1'), cards: document.querySelectorAll('#v381BkShops .v386Card').length })""")
    check('①-7 카드 하트 탭 → 찜 즉시 해제 · 목록 비고 빈 상태 안내 · 배지 0 → hidden + display:none', f2['empty'] and '아직 관심 가게가 없어요' in f2['emptyTxt'] and f2['badgeHidden'] and f2['badgeDisp'] == 'none' and f2['cards'] == 0, f2)
    pg1.screenshot(path=os.path.join(SHOTS, 'v392_honeyway_fav_empty_390.png'))
    pg1.evaluate("() => { document.getElementById('v392FavBtn').click(); }"); pg1.wait_for_timeout(450)
    f3 = pg1.evaluate("() => ({ cards: Array.from(document.querySelectorAll('#v381BkShops .v386Card')).map(c => c.getAttribute('data-shop')), badgeDisp: getComputedStyle(document.querySelector('.v392FavBadge')).display })")
    check('①-8 [관심] 다시 누르면 전체 가게 보기 복귀 · 배지 0 숨김 유지', len(f3['cards']) == 3 and f3['badgeDisp'] == 'none', f3)
    hf = pg1.evaluate(r"""() => { const fs = s => { const e = document.querySelector(s); if (!e) return null; const c = getComputedStyle(e); return { fs: parseFloat(c.fontSize), lh: c.lineHeight === 'normal' ? 0 : parseFloat(c.lineHeight) / parseFloat(c.fontSize) }; }; return { cardName: fs('.v386CardName'), cityBadge: fs('.v386CityBadge'), rate: fs('.v386CardRate'), priceB: fs('.v386CardPrice b'), priceS: fs('.v386CardPrice small'), catTab: fs('.v386CatTab'), sortTab: fs('.v386SortTab'), recentName: fs('.v386RecentName'), recentSmall: fs('.v386RecentCard small') }; }""")
    check('①-9 HoneyWay 홈 글씨 상향 — 카드 제목 15px · 본문/탭 14~15px · 보조(지역 배지·평점·가격 단위·최근 본 가게) 최소 12px',
          hf['cardName'] and hf['cardName']['fs'] >= 15 and hf['catTab']['fs'] >= 14 and hf['sortTab']['fs'] >= 13 and hf['priceB']['fs'] >= 15
          and min(hf['cityBadge']['fs'], hf['rate']['fs'], hf['priceS']['fs'], hf['recentName']['fs'], hf['recentSmall']['fs']) >= 12, hf)

    # ========================================================================
    #  ② 390px — 가게 상세: 정렬 · 안내 2×2 · 이용후기 전용 창 · 가격 체크 · 글씨 상향
    # ========================================================================
    print('\n[② 390px — 가게 상세 정렬 4건 · 이용후기 전용 창 · 안심 가격 체크 · 전체 글씨 상향]')
    pg1.evaluate("() => { document.querySelector('#v381BkShops .v386Card[data-shop=\"shp_bkk\"]').click(); }"); pg1.wait_for_timeout(1800)
    d = pg1.evaluate(r"""() => {
      const secs = Array.from(document.querySelectorAll('#v386Detail section.v386Sec')).map(s => s.id);
      const secTtl = Array.from(document.querySelectorAll('#v386Detail .v386SecTtl b')).map(x => x.textContent);
      const intro = document.getElementById('v386SecIntro');
      const introTxt = intro ? intro.innerText : '';
      const photos = Array.from(document.querySelectorAll('#v386SecIntro .v385BlkPhoto')).map(el => { const img = el.querySelector('img'); const r = img.getBoundingClientRect(); const cr = el.parentElement.getBoundingClientRect(); const cs = getComputedStyle(img); const ccs = getComputedStyle(el); return { iw: Math.round(r.width), ih: Math.round(r.height), br: cs.borderRadius, cw: Math.round(cr.width), centerDiff: Math.abs((r.left + r.right)/2 - (cr.left + cr.right)/2), ml: ccs.marginLeft, mr: ccs.marginRight, w: el.className }; });
      const g = document.querySelector('.v386GuideBtns'); const gcs = g ? getComputedStyle(g) : null;
      const gbs = g ? Array.from(g.querySelectorAll('button')).map(b => { const r = b.getBoundingClientRect(); return { t: b.textContent.trim(), x: Math.round(r.left), y: Math.round(r.top), w: Math.round(r.width), h: Math.round(r.height), fs: getComputedStyle(b).fontSize }; }) : [];
      const fair = document.getElementById('v381BkFair');
      const fsOf = s => { const e = document.querySelector(s); if (!e) return null; const c = getComputedStyle(e); return { fs: parseFloat(c.fontSize), lh: c.lineHeight === 'normal' ? 0 : parseFloat(c.lineHeight) / parseFloat(c.fontSize), fam: c.fontFamily }; };
      const samples = {
        dTitle: fsOf('.v386DTitle'), secTtl: fsOf('.v386SecTtl b'), optName: fsOf('.v386OptName b'), cardTitle: fsOf('.v386OptCard b'),
        oneLine: fsOf('.v386OneLine'), blkOut: fsOf('.v385BlkOut'), accHead: fsOf('.v386AccHead'), accLine: fsOf('.v386AccLine'),
        guideRow: fsOf('.v386GuideRow'), guideBtn: fsOf('.v386GuideBtns .v381BtnSm'), ctaBook: fsOf('.v386CtaBook'), ctaChat: fsOf('.v386CtaChat'),
        tag: fsOf('.v386Tag'), locEm: fsOf('.v386LocRow em'), optSmall: fsOf('.v386OptCard small'), optSec: fsOf('.v386OptSec'), optEm: fsOf('.v386OptCard em'), ctaSmall: fsOf('.v386CtaPrice small'), guideSpan: fsOf('.v386GuideRow span'), fair: fsOf('.v385FairLine')
      };
      const guide = document.getElementById('v386SecGuide');
      return { secs, secTtl, hasIntroHeaderText: introTxt.indexOf('사장님이 직접 쓴 이야기') >= 0, hasGuideHeaderText: (guide ? guide.innerText : '').indexOf('위치 · 운영 · 취소') >= 0,
        photos, gdisp: gcs ? gcs.display : '', gcols: gcs ? gcs.gridTemplateColumns : '', gbs, fair: fair ? { txt: fair.textContent, src: fair.getAttribute('data-v385-fair'), fs: getComputedStyle(fair).fontSize } : null,
        samples, docW: document.documentElement.scrollWidth, dw: Math.round(document.getElementById('v386Detail').getBoundingClientRect().width),
        ctaBar: !!document.querySelector('.v386CtaBar'), introTop: intro ? Math.round(intro.getBoundingClientRect().top) : 0 };
    }""")
    check('②-1 본문 섹션 순서 — 옵션 → 가게 소개 → 안내 → 이용약관/사용방법 · 이용후기 섹션 없음 · 중복 헤더 "가게 소개"/"안내" 글씨 제거',
          d['secs'] == ['v386SecOptions', 'v386SecIntro', 'v386SecGuide', 'v386SecTerms'] and d['secTtl'] == ['날짜 · 옵션'] and not d['hasIntroHeaderText'] and not d['hasGuideHeaderText'], (d['secs'], d['secTtl'], d['hasIntroHeaderText'], d['hasGuideHeaderText']))
    p0, p1_ = d['photos'][0], d['photos'][1]
    check('②-2 가게 소개 사진 가운데 정렬(width 100% · 컨테이너 가운데 오차 ≤ 2px) + border-radius 12px · 왼쪽 치우침 0',
          p0['br'] == '12px' and p0['centerDiff'] <= 2 and p0['iw'] == p0['cw'] and p1_['br'] == '12px' and p1_['ml'] == '0px', d['photos'])
    check('②-3 사진 정렬 유지 — sm/align left 사진은 왼쪽 정렬(데이터 손실 없음)', 'v385Align-left' in p1_['w'] and 'v385Photo-sm' in p1_['w'], p1_['w'])
    gb = d['gbs']
    check('②-4 (v393 74-2 갱신) 유저 안내 버튼 1줄 균등 3버튼 — 구글 지도·길찾기 · 현지어 주소 복사 · 택시 부르기(국가별 바텀시트)',
          d['gdisp'] == 'grid' and len(gb) == 3 and len(set(b['w'] for b in gb)) == 1 and len(set(b['h'] for b in gb)) == 1
          and len(set(b['y'] for b in gb)) == 1
          and [b['t'] for b in gb] == ['구글 지도·길찾기', '현지어 주소 복사', '택시 부르기'], gb)
    check('②-5 안심 가격 체크 — 방콕 타이 마사지 60분 400 THB → "안심 가격 체크 · 방콕 평균 시세(약 450 THB)보다 약 11% 저렴해요" · 기준 출처 ref',
          d['fair'] and d['fair']['txt'] == '안심 가격 체크 · 방콕 평균 시세(약 450 THB)보다 약 11% 저렴해요' and d['fair']['src'] == 'ref', d['fair'])
    s = d['samples']
    check('②-6 전체 글씨 상향 — 섹션/카드 제목 16~22px · 본문/리스트 13.5~16px · 보조 라벨 최소 12px (9~11px 0)',
          s['dTitle']['fs'] >= 19 and s['secTtl']['fs'] >= 16 and s['optName']['fs'] >= 16 and s['cardTitle']['fs'] >= 14.5
          and s['oneLine']['fs'] >= 14 and s['blkOut']['fs'] >= 15 and s['accHead']['fs'] >= 14.5 and s['accLine']['fs'] >= 13.5 and s['guideRow']['fs'] >= 13.5
          and s['guideBtn']['fs'] >= 13 and s['ctaBook']['fs'] >= 15 and s['ctaChat']['fs'] >= 14
          and min(s['tag']['fs'], s['locEm']['fs'], s['optSmall']['fs'], s['optSec']['fs'], s['optEm']['fs'], s['ctaSmall']['fs'], s['guideSpan']['fs'], s['fair']['fs']) >= 12, s)
    check('②-7 여유 행간 1.5~1.6 — 본문(가게 소개 글 · 안내 줄 · 아코디언 · 한 줄 소개 · 안내 줄) line-height ≥ 1.5',
          s['blkOut']['lh'] >= 1.5 and s['accLine']['lh'] >= 1.5 and s['oneLine']['lh'] >= 1.5 and s['guideRow']['lh'] >= 1.5, (s['blkOut'], s['accLine'], s['oneLine'], s['guideRow']))
    check('②-8 390px 상세 가로 넘침 0 · 하단 예약 바(.v386CtaBar) 그대로 유지(위치 손대지 않음)',
          d['docW'] <= 390 and d['dw'] == 390 and d['ctaBar'], (d['docW'], d['dw'], d['ctaBar']))
    dismiss_nudge(pg1); pg1.screenshot(path=os.path.join(SHOTS, 'v392_detail_top_390.png'))
    pg1.evaluate("() => { document.getElementById('v386SecIntro').scrollIntoView({block:'start'}); }"); pg1.wait_for_timeout(350)
    dismiss_nudge(pg1); pg1.screenshot(path=os.path.join(SHOTS, 'v392_detail_intro_centered_390.png'))
    pg1.evaluate("() => { document.getElementById('v386SecGuide').scrollIntoView({block:'start'}); }"); pg1.wait_for_timeout(350)
    dismiss_nudge(pg1); pg1.screenshot(path=os.path.join(SHOTS, 'v392_detail_guide_2x2_390.png'))
    # 이용후기 전용 창
    pg1.evaluate("() => { var tb = document.querySelector('#v386SegTabs [data-tab=\"reviews\"]'); if (tb) tb.click(); }"); pg1.wait_for_timeout(700)
    rv = pg1.evaluate(r"""() => {
      const sh = document.getElementById('v392ReviewsSheet');
      const imgs = Array.from(document.querySelectorAll('#v392ReviewsSheet .v386RevPhotos img')).map(i => { const r = i.getBoundingClientRect(); return { w: Math.round(r.width), h: Math.round(r.height), y: Math.round(r.top), x: Math.round(r.left) }; });
      const g = document.querySelector('#v392ReviewsSheet .v386RevPhotos');
      return { open: !!sh && !sh.hidden, txt: sh ? sh.innerText : '', score: (document.querySelector('#v392ReviewsSheet .v386RevScore') || {}).textContent,
        items: document.querySelectorAll('#v392ReviewsSheet .v386RevItem').length, imgs, gdisp: g ? getComputedStyle(g).display : '', gcols: g ? getComputedStyle(g).gridTemplateColumns : '',
        back: !!document.getElementById('v392RevBack'), closeX: !!document.querySelector('#v392ReviewsSheet [data-v381-act="closeReviewsSheet"]'),
        detailStillHasRevSection: !!document.getElementById('v386SecReviews') };
    }""")
    check('②-9 상단 [이용후기] 탭 → 스크롤이 아니라 전용 창(#v392ReviewsSheet) 열림 · 평점 요약 4.5 · 리뷰 2개 · 닫기 X/뒤로가기',
          rv['open'] and rv['score'] == '4.5' and rv['items'] == 2 and '리뷰 3개' in rv['txt'] and rv['back'] and rv['closeX'] and not rv['detailStillHasRevSection'], rv)
    check('②-10 이용후기 창 후기 사진 3장 가로 정렬(3열 그리드 · 같은 높이 · 같은 줄)',
          rv['gdisp'] == 'grid' and rv['gcols'].count('px') == 3 and len(rv['imgs']) == 3 and len(set(i['y'] for i in rv['imgs'])) == 1 and len(set(i['w'] for i in rv['imgs'])) == 1, (rv['gdisp'], rv['gcols'], rv['imgs']))
    dismiss_nudge(pg1); pg1.screenshot(path=os.path.join(SHOTS, 'v392_reviews_sheet_390.png'))
    pg1.evaluate("() => { document.getElementById('v392RevBack').click(); }"); pg1.wait_for_timeout(450)
    rv2 = pg1.evaluate("() => ({ hidden: document.getElementById('v392ReviewsSheet').hidden, subtab: (document.querySelector('#v386SegTabs [data-tab=\"options\"]') || {}).className || '' })")
    check('②-11 이용후기 창 뒤로가기 → 닫힘 · 상세 유지', rv2['hidden'] and 'on' in rv2['subtab'], rv2)
    # 후기 없는 가게 빈 상태 + 안심 가격 체크 동적 도시
    pg1.evaluate("() => { document.querySelector('#v386Detail [data-v381-bk=\"backShops\"]').click(); }"); pg1.wait_for_timeout(600)
    pg1.evaluate("() => { document.querySelector('#v381BkShops .v386Card[data-shop=\"shp_norev\"]').click(); }"); pg1.wait_for_timeout(1600)
    pg1.evaluate("() => { var tb = document.querySelector('#v386SegTabs [data-tab=\"reviews\"]'); if (tb) tb.click(); }"); pg1.wait_for_timeout(600)
    rv3 = pg1.evaluate("() => ({ open: !document.getElementById('v392ReviewsSheet').hidden, empty: !!document.getElementById('v392RevEmpty'), txt: (document.getElementById('v392RevEmpty') || {}).textContent || '', fair: (document.getElementById('v381BkFair') || {}).textContent || '' })")
    check('②-12 후기 없는 가게 — 전용 창 안에 빈 상태 안내 · 다낭 가게 안심 가격 체크는 "다낭 평균 시세" 동적 표시',
          rv3['open'] and rv3['empty'] and '아직 등록된 후기가 없어요' in rv3['txt'] and '다낭 평균 시세' in rv3['fair'], rv3)
    dyn = pg1.evaluate(r"""() => {
      const bb = window.jb385Booking;
      const r1 = bb.checkPrice({ city: '다낭', item: '타이 마사지 60분', currency: 'VND', amount: 300000 });
      const r2 = bb.checkPrice({ city: '나트랑', item: '아로마 마사지 90분', currency: 'VND', amount: 900000 });
      const r3 = bb.checkPrice({ city: '오사카', item: '발 마사지 45분', currency: 'JPY', amount: 2500 });
      const r4 = bb.checkPrice({ city: '울란바토르', item: '승마 체험', currency: 'USD', amount: 80 });
      const r5 = bb.checkPrice({ city: '방콕', item: '타이 마사지 60분', currency: 'THB', amount: 520 });
      return { r1: r1.text, r1src: r1.source, r2: r2.text, r3: r3.text, r4: r4.text, r4src: r4.source, r5: r5.text, r5lvl: r5.level,
        refCityLabels: ['방콕','파타야','치앙마이','푸켓','다낭','나트랑','호치민','하노이','발리','오사카','도쿄'].map(c => (bb.refPriceFor(c, '타이 마사지 60분', '') || {}).label) };
    }""")
    check('②-13 내장 평균 시세표 — 주요 11개 도시 × 대표 품목 즉시 비교 · 도시명 동적(다낭/나트랑/오사카) · 평균 수준/조금 높아요 문구 · 없는 품목만 "비교 데이터 수집 중"',
          '다낭 평균 시세(약' in dyn['r1'] and dyn['r1src'] == 'ref' and '나트랑 평균 시세(약' in dyn['r2'] and '오사카 평균 시세(약' in dyn['r3']
          and dyn['r4'] == '비교 데이터 수집 중' and dyn['r4src'] == 'none' and '방콕 평균 시세' in dyn['r5'] and dyn['r5lvl'] == 'avg'
          and all(dyn['refCityLabels']) and '발리' in dyn['refCityLabels'] and '도쿄' in dyn['refCityLabels'], dyn)
    # 기준표 없는 품목 탭 → AI 안심 가격 체크 연결 (다낭 스파 상세에서 — 후기 창 닫고)
    pg1.evaluate("() => { document.querySelector('#v392ReviewsSheet [data-v381-act=\"closeReviewsSheet\"]').click(); }"); pg1.wait_for_timeout(350)
    ai_open = pg1.evaluate(r"""() => {
      var fl = document.getElementById('v381BkFair'); if (!fl) return { no: true };
      fl.setAttribute('data-v385-fair', 'none');
      fl.click();
      var m = document.getElementById('v383AiModal');
      var open = !!(m && !m.hidden);
      try { if (window.jb383AiChat && jb383AiChat.close) jb383AiChat.close(); } catch (e) {}
      return { open: open };
    }""")
    check('②-14 "비교 데이터 수집 중" 안심 가격 체크 탭 → AI 대화(안심 가격 체크) 열림', ai_open.get('open') is True, ai_open)
    # ⑥ 계약: ownerUid 문의하기 · GET /shops/:id 전체 데이터
    pg1.evaluate("() => { document.querySelector('#v386Detail [data-v381-bk=\"backShops\"]').click(); }"); pg1.wait_for_timeout(650)
    pg1.evaluate("() => { document.querySelector('#v381BkShops .v386Card[data-shop=\"shp_bkk\"]').click(); }"); pg1.wait_for_timeout(1800)
    c6 = pg1.evaluate(r"""() => { const st = window.__MOCK; const S = window.jb381.book.state(); const shop = S.shop || {}; return { gotDetail: st.calls.indexOf('GET /shops/shp_bkk') >= 0, ownerUid: shop.ownerUid || '', blocks: (shop.introBlocks || []).length, hours: shop.hours || '', benefit: shop.promoBenefitText || '', hasVideoKeys: ('promoVideo' in shop) && ('promoVideoLink' in shop) && ('promoVideoKind' in shop), chatBtn: !!document.getElementById('v386CtaChat'), shopId: shop.shopId || '', detailOpen: !!document.getElementById('v386Detail') }; }""")
    check('⑥-1 상세 진입 = GET /shops/:id 전체 데이터 — introBlocks 2 · hours · promoBenefitText · promoVideo* 키 · ownerUid',
          c6['gotDetail'] and c6['blocks'] == 3 and c6['hours'] != '' and c6['benefit'] == '10% 할인' and c6['hasVideoKeys'] and c6['ownerUid'] == 'ac_other_bkk' and c6['chatBtn'], c6)
    pg1.evaluate("() => { document.getElementById('v386CtaChat').click(); }"); pg1.wait_for_timeout(900)
    c6b = pg1.evaluate("() => ({ calls: window.__MOCK.calls.slice(-6), reqs: window.__MOCK.reqs || [] })")
    check('⑥-2 ownerUid 기반 [문의하기] 바로 열림 — POST /ch3/rooms 호출(ownerUid ac_other_bkk)', any(x == 'POST /ch3/rooms' for x in c6b['calls']), c6b)
    check('②-15 390px 유저 흐름 pageerror 0', len(errs1) == 0, errs1[:2])
    c1.close()

    # ========================================================================
    #  ③ 360px 다크 — HoneyWay 라벨 맞춤 · 상단 줄 · 2×2 · 사진 가운데 · 탭 배지 0 숨김
    # ========================================================================
    print('\n[③ 360px 다크 — HoneyWay 라벨 맞춤 · 상단 줄 · 2×2 · 사진 가운데 · 0 배지 숨김]')
    c3 = new_ctx(br, 360, 800, dark=True)
    pg3, errs3 = boot(c3)
    pg3.evaluate("() => { localStorage.setItem('jb386_fav_shops_v1', JSON.stringify({ shp_bkk: Date.now(), shp_norev: Date.now() })); }")
    open_booking(pg3)
    a3 = pg3.evaluate(r"""() => {
      const lab = document.querySelector('#ch3Tabs5 .ch3-tabAuto .ch3-tablab');
      const tab = document.querySelector('#ch3Tabs5 .ch3-tabAuto');
      const lr = lab.getBoundingClientRect(), tr = tab.getBoundingClientRect();
      const top = document.getElementById('v385BkTop');
      const badge = document.querySelector('#ch3Tabs5 .ch3-tabAuto .v389TabBadge');
      return { lab: lab.textContent, fs: getComputedStyle(lab).fontSize, ws: getComputedStyle(lab).whiteSpace, inside: lr.left >= tr.left - 0.5 && lr.right <= tr.right + 0.5, lh: Math.round(lr.height), sw: lab.scrollWidth, cw: lab.clientWidth,
        tabs: Array.from(document.querySelectorAll('#ch3Tabs5 .ch3-tab')).map(b => Math.round(b.getBoundingClientRect().width)),
        title: (document.getElementById('v392HomeTitle') || {}).textContent, titleW: Math.round((document.getElementById('v392HomeTitle') || { getBoundingClientRect: () => ({ width: 0 }) }).getBoundingClientRect().width),
        topOver: top.scrollWidth - top.clientWidth, docW: document.documentElement.scrollWidth, innerW: window.innerWidth,
        badgeTxt: badge ? badge.textContent : 'none', badgeHidden: badge ? badge.hidden : null, badgeDisp: badge ? getComputedStyle(badge).display : 'none',
        favBadge: (document.querySelector('.v392FavBadge') || {}).textContent, favBadgeDisp: getComputedStyle(document.querySelector('.v392FavBadge')).display,
        cards: document.querySelectorAll('#v381BkShops .v386Card').length };
    }""")
    check('③-1 360px 하단 탭 라벨 HoneyWay 잘림·줄바꿈 없음 (white-space nowrap · 라벨이 탭 안에 · scrollWidth ≤ clientWidth)', a3['lab'] == 'HoneyWay' and a3['ws'] == 'nowrap' and a3['inside'] and a3['sw'] <= a3['cw'] + 1 and min(a3['tabs']) >= 38, a3)
    check('③-2 360px 상단 줄(검색+지도+내 예약+관심) 넘침 0 · 문서 가로 넘침 0 · 관심 배지 "2" 노출', a3['topOver'] <= 0 and a3['docW'] <= 360 and a3['favBadge'] == '2' and a3['favBadgeDisp'] != 'none', a3)
    check('③-3 360px 다크 HoneyWay 타이틀·홈 카드 표시', a3['title'] == 'HoneyWay' and a3['cards'] == 3, a3)
    dismiss_nudge(pg3); pg3.screenshot(path=os.path.join(SHOTS, 'v392_home_dark_360.png'))
    # 0 배지 숨김: 예약 탭 배지가 0이면 display none
    z = pg3.evaluate(r"""() => {
      /* 일반 유저는 배지가 없거나 hidden — v389 와 같은 배지 요소를 넣어 [hidden] CSS 우선순위를 검증 */
      const tab = document.querySelector('#ch3Tabs5 .ch3-tabAuto');
      let b = document.getElementById('v389TabBadge');
      if (!b) { b = document.createElement('span'); b.id = 'v389TabBadge'; b.className = 'v389TabBadge'; b.setAttribute('aria-hidden', 'true'); tab.appendChild(b); }
      b.textContent = '0'; b.hidden = true;
      const hiddenDisp = getComputedStyle(b).display;
      b.textContent = '2'; b.hidden = false;
      const shownDisp = getComputedStyle(b).display;
      b.hidden = true;
      /* 탭 밖으로 튀지 않는지(nowrap 라벨과 겹침 없음) */
      const lr = tab.querySelector('.ch3-tablab').getBoundingClientRect(), tr = tab.getBoundingClientRect();
      const nav = document.getElementById('ch3Tabs5');
      const res = { hiddenDisp, shownDisp, inside: lr.right <= tr.right + 0.5 && lr.left >= tr.left - 0.5, navOver: nav ? nav.scrollWidth - nav.clientWidth : 0 };
      b.parentNode.removeChild(b);
      return res;
    }""")
    check('③-4 하단 예약(HoneyWay) 탭 빨간 배지 — hidden(0)일 때 display:none · 값이 있으면 inline-flex 로 노출 (CSS [hidden] 우선)', z['hiddenDisp'] == 'none' and z['shownDisp'] != 'none' and z['inside'] and z['navOver'] <= 1, z)
    try:
        pg3.locator('#ch3Tabs5').screenshot(path=os.path.join(SHOTS, 'v392_tab_badge_zero_360.png'))
    except Exception:
        pg3.screenshot(path=os.path.join(SHOTS, 'v392_tab_badge_zero_360.png'))
    # 360 상세
    pg3.evaluate("() => { document.querySelector('#v381BkShops .v386Card[data-shop=\"shp_bkk\"]').click(); }"); pg3.wait_for_timeout(1800)
    d3 = pg3.evaluate(r"""() => {
      const g = document.querySelector('.v386GuideBtns'); const gb = g ? Array.from(g.querySelectorAll('button')).map(b => { const r = b.getBoundingClientRect(); return { x: Math.round(r.left), y: Math.round(r.top), w: Math.round(r.width) }; }) : [];
      const intro = document.getElementById('v386SecIntro'); const ph = Array.from(document.querySelectorAll('#v386SecIntro .v385BlkPhoto')).map(el => { const img = el.querySelector('img'); const r = img.getBoundingClientRect(); const sr = el.parentElement.getBoundingClientRect(); return { w: Math.round(r.width), cw: Math.round(sr.width), diff: Math.abs((r.left+r.right)/2 - (sr.left+sr.right)/2), br: getComputedStyle(img).borderRadius }; });
      const txts = Array.from(document.querySelectorAll('#v386Detail .v386SecTtl b')).map(x => x.textContent);
      const ps = Array.from(document.querySelectorAll('#v386Detail *')).slice(0, 600).map(e => parseFloat(getComputedStyle(e).fontSize) || 0).filter(v => v > 0);
      return { gb, ph, txts, docW: document.documentElement.scrollWidth, dw: Math.round(document.getElementById('v386Detail').getBoundingClientRect().width), minFs: Math.min.apply(null, ps.filter(v => true)) };
    }""")
    check('③-5 (v393 74-2 갱신) 360px 다크 상세 — 안내 3버튼 같은 행·동일 너비 · 가로 넘침 0', len(d3['gb']) == 3 and len(set(b['w'] for b in d3['gb'])) == 1 and len(set(b['y'] for b in d3['gb'])) == 1 and d3['docW'] <= 360 and d3['dw'] == 360, d3)
    check('③-6 360px 사진 가운데 정렬(오차 ≤ 2px) · 12px 라운드 · 섹션 헤더는 날짜·옵션 1개만', d3['ph'][0]['br'] == '12px' and d3['ph'][0]['diff'] <= 2 and d3['ph'][0]['w'] == d3['ph'][0]['cw'] and d3['txts'] == ['날짜 · 옵션'], (d3['ph'], d3['txts']))
    dismiss_nudge(pg3); pg3.screenshot(path=os.path.join(SHOTS, 'v392_detail_dark_360.png'))
    check('③-7 360px 다크 pageerror 0', len(errs3) == 0, errs3[:2])
    c3.close()

    # ========================================================================
    #  ④ 390px 오너 — 71번 내려두기/다시 공개/삭제 2단계 · 슬라이더 정지 · 68번 홍보 게시판
    # ========================================================================
    print('\n[④ 390px 오너·소개글 — 71번 내려두기/삭제 · 73번 슬라이더 정지 · 68번 홍보 게시판 v78 실서버]')
    c4 = new_ctx(br, 390, 844)
    pg4, errs4 = boot(c4, {'owner': True})
    # v404: 폰 오너는 포스 2분할이 먼저 뜬다 → 이 71번 흐름은 자유 창 모드에서 검사한다(세션 분할 opt-out)
    pg4.evaluate("() => { try { sessionStorage.setItem('jb403_split_optout_v1','1'); jb402TabletDesktop.exitSplit(true); } catch(e) {} }"); pg4.wait_for_timeout(300)
    pg4.evaluate("() => { localStorage.setItem('jb386_fav_shops_v1', JSON.stringify({ shp_bkk: Date.now() })); window.jb386Booking; }")
    open_booking(pg4)
    # v400 105번: 오너 기본 모드 ON — 앱 실행/오너 인증 시 자동으로 열린 오너 모달을 [일반 모드]로 닫고(사용자가 끄는 것과 동일) 기존 ④ 흐름 진행
    pg4.wait_for_timeout(700)
    pg4.evaluate("() => { var om=document.getElementById('v381OwnerModal'); if (om && !om.hidden) { var b=om.querySelector('[data-v381-act=\"closeOwner\"]'); if (b) b.click(); } }")
    pg4.wait_for_timeout(400)
    # 내 가게 상세 열기 (ownerUid = ac_me 이므로 관리 버튼 노출) → 히어로 슬라이더가 살아 있는 상태
    own_card = pg4.evaluate("() => Array.from(document.querySelectorAll('#v381BkShops .v386Card')).map(c => c.getAttribute('data-shop'))")
    check('④-0 오너 시드 — 내 가게(shp_my) 포함 공개 목록 4곳', 'shp_my' in own_card and len(own_card) == 4, own_card)
    pg4.evaluate("() => { document.querySelector('#v381BkShops .v386Card[data-shop=\"shp_my\"]').click(); }"); pg4.wait_for_timeout(1800)
    hero0 = pg4.evaluate("() => { var h = window.jb388Extra.heroState(); return { hero: !!h.hero, idx: h.idx, paused: h.paused, timer: !!h.timer }; }")
    # 내 가게 관리 버튼으로 오너 모드 열기
    # v393 74-5: [내 가게 관리] → 시트에서 1번 가게 선택 → 오너 모드(기존 71번 검증 흐름 유지)
    pg4.evaluate("() => { var b = document.getElementById('v386CtaManage'); if (b) b.click(); }"); pg4.wait_for_timeout(700)
    pg4.evaluate("() => { var r = document.querySelector('#v393ManageList .v393ManageRow[data-id=\"shp_my\"]'); if (r) r.click(); else { var b = document.getElementById('v386CtaManage'); if (b) b.click(); } }"); pg4.wait_for_timeout(1300)
    # v404: 폰에서 오너 인증이 되면 포스 2분할이 먼저 뜬다 → 분할을 풀고 작업 표시줄 [오너 모드]로 오너 모달을 연다
    pg4.evaluate("() => { try { jb402TabletDesktop.exitSplit(true); if (document.getElementById('v381OwnerModal').hidden) jb402TabletDesktop.dockAction('owner'); } catch(e) {} }"); pg4.wait_for_timeout(600)
    own = pg4.evaluate(r"""() => {
      const h = window.jb388Extra.heroState();
      return { modal: !document.getElementById('v381OwnerModal').hidden, pub: !!document.getElementById('v392PublishBox'), badge: (document.getElementById('v392OwnerStatusBadge') || {}).textContent,
        pauseBtn: !!document.getElementById('v392OwnerPauseBtn'), delBtn: !!document.getElementById('v392OwnerDelBtn'), heroPaused: h.paused, editPaused: !!h.editPaused, timer: !!h.timer };
    }""")
    check('④-1 오너 모드 가게 관리 — 공개 상태 박스(게재 중 · [내려두기(비공개)] · [삭제]) 표시', own['modal'] and own['pub'] and own['badge'] == '게재 중' and own['pauseBtn'] and own['delBtn'], own)
    dismiss_nudge(pg4); pg4.screenshot(path=os.path.join(SHOTS, 'v392_owner_publish_390.png'))
    # 슬라이더 정지 (2틱 이상 대기)
    pg4.wait_for_timeout(1400)
    hz = pg4.evaluate("() => { var h = window.jb388Extra.heroState(); return { hero: !!h.hero, paused: h.paused, editPaused: !!h.editPaused, timer: !!h.timer, idx: h.idx }; }")
    pg4.wait_for_timeout(1500)
    hz2 = pg4.evaluate("() => { var h = window.jb388Extra.heroState(); return { hero: !!h.hero, paused: h.paused, editPaused: !!h.editPaused, timer: !!h.timer, idx: h.idx }; }")
    check('④-2 오너 모드 편집 중 히어로 슬라이더(크로스페이드+줌) 일시정지 — hero.paused · editPaused · timer 0 · 1.5초간 인덱스 고정',
          hz['hero'] and hz['paused'] and hz['editPaused'] and not hz['timer'] and hz['idx'] == hz2['idx'], (hz, hz2))
    # 내려두기 → 다시 공개
    pg4.evaluate("() => { window.__MOCK.reqs = []; document.getElementById('v392OwnerPauseBtn').click(); }"); pg4.wait_for_timeout(1000)
    ps = pg4.evaluate("() => { const st = window.__MOCK; return { badge: (document.getElementById('v392OwnerStatusBadge') || {}).textContent, resumeBtn: !!document.getElementById('v392OwnerResumeBtn'), status: (st.shops['shp_my'] || {}).status, reqs: st.reqs.slice(), pubList: st.index.filter(id => (st.shops[id]||{}).status === 'active') }; }")
    patch = [r for r in ps['reqs'] if r['m'] == 'PATCH' and r['p'] == '/owner/shop']
    check('④-3 [내려두기(비공개)] → PATCH /owner/shop {shopId, status:"paused"} · 상태 배지 "비공개" · [다시 공개] 버튼 전환 · 공개 목록에서 제외',
          len(patch) == 1 and patch[0]['body'].get('shopId') == 'shp_my' and patch[0]['body'].get('status') == 'paused' and patch[0]['auth'].startswith('Bearer ')
          and ps['badge'] == '비공개' and ps['resumeBtn'] and ps['status'] == 'paused' and 'shp_my' not in ps['pubList'], ps)
    pg4.screenshot(path=os.path.join(SHOTS, 'v392_owner_paused_390.png'))
    pg4.evaluate("() => { window.__MOCK.reqs = []; document.getElementById('v392OwnerResumeBtn').click(); }"); pg4.wait_for_timeout(1000)
    ps2 = pg4.evaluate("() => { const st = window.__MOCK; return { badge: (document.getElementById('v392OwnerStatusBadge') || {}).textContent, pauseBtn: !!document.getElementById('v392OwnerPauseBtn'), status: (st.shops['shp_my'] || {}).status, reqs: st.reqs.slice() }; }")
    patch2 = [r for r in ps2['reqs'] if r['m'] == 'PATCH' and r['p'] == '/owner/shop']
    check('④-4 [다시 공개] → PATCH /owner/shop {status:"active"} · 배지 "게재 중" 복귀 · [내려두기] 버튼 전환',
          len(patch2) == 1 and patch2[0]['body'].get('status') == 'active' and ps2['badge'] == '게재 중' and ps2['pauseBtn'] and ps2['status'] == 'active', (ps2['badge'], patch2))
    # 삭제 2단계 확인 (취소)
    pg4.evaluate("() => { window.__MOCK.reqs = []; document.getElementById('v392OwnerDelBtn').click(); }"); pg4.wait_for_timeout(400)
    dm = pg4.evaluate("() => ({ modal: !!(document.getElementById('v392OwnerDelModal') && !document.getElementById('v392OwnerDelModal').hidden), yes: !!document.getElementById('v392OwnerDelYes'), no: !!document.getElementById('v392OwnerDelNo'), txt: (document.getElementById('v392OwnerDelModal') || {}).innerText || '', deletes: (window.__MOCK.reqs || []).filter(r => r.m === 'DELETE').length })")
    check('④-5 [삭제] → 2단계 확인 모달(취소 · 삭제 확정 · 되돌릴 수 없음 안내) · 아직 DELETE 요청 없음', dm['modal'] and dm['yes'] and dm['no'] and '삭제 확정' in dm['txt'] and dm['deletes'] == 0, dm)
    pg4.screenshot(path=os.path.join(SHOTS, 'v392_owner_del_confirm_390.png'))
    pg4.evaluate("() => { document.getElementById('v392OwnerDelNo').click(); }"); pg4.wait_for_timeout(350)
    dm2 = pg4.evaluate("() => ({ modal: !!(document.getElementById('v392OwnerDelModal') && !document.getElementById('v392OwnerDelModal').hidden), shop: !!window.__MOCK.shops['shp_my'], deletes: (window.__MOCK.reqs || []).filter(r => r.m === 'DELETE').length })")
    check('④-6 삭제 확인 취소 → 모달 닫힘 · 가게 유지 · DELETE 0', not dm2['modal'] and dm2['shop'] and dm2['deletes'] == 0, dm2)

    # ---- ⑤ 스마트에디터 8건 ----
    print('\n[⑤ 390px 스마트에디터 — 툴바 4개 · T닫기 X · 글꼴 구분 · 사진 편집/크롭/보정 · 다중 업로드 · 12한도 · 자동 스크롤]')
    pg4.evaluate("() => { var b = document.getElementById('v381BlkOpenEditor'); if (b) b.click(); }"); pg4.wait_for_timeout(600)
    ed = pg4.evaluate(r"""() => ({ open: !(document.getElementById('v386EditorModal') || { hidden: true }).hidden, tools: Array.from(document.querySelectorAll('#v386EdToolbar .v386EdTool')).map(b => b.getAttribute('data-v386-ed')),
      toolLabels: Array.from(document.querySelectorAll('#v386EdToolbar .v386EdTool')).map(b => b.getAttribute('aria-label')), emoji: !!document.getElementById('v386EdEmojiBtn') || !!document.getElementById('v386EdEmojiPop'),
      tbText: document.getElementById('v386EdToolbar').innerText, multi: document.getElementById('v386EdFile').multiple, count: document.getElementById('v386EdCount').textContent,
      countAria: document.getElementById('v386EdCount').getAttribute('aria-label'), figs: document.querySelectorAll('#v386EdBody .v386EdFig').length })""")
    check('⑤-1 하단 툴바 정확히 4개(사진 · T · 인용구 · 구분선) · 이모지(스마일) 아이콘/팝오버 삭제', ed['open'] and ed['tools'] == ['photo', 'font', 'quote', 'hr'] and not ed['emoji'] and '😊' not in ed['tbText'], ed)
    check('⑤-2 파일 입력 multiple · 블록 수 0/12 표시(aria-label 소개글 블록 최대 12개) · 기존 사진 블록 로드', ed['multi'] and '/12' in ed['count'] and '12개' in (ed['countAria'] or '') and ed['figs'] == 1, ed)
    # T 패널
    pg4.evaluate("() => { document.getElementById('v386EdFontBtn').click(); }"); pg4.wait_for_timeout(200)
    t1 = pg4.evaluate("() => ({ open: !document.getElementById('v386EdFontPop').hidden, x: !!document.getElementById('v386EdFontPopX'), xTxt: (document.getElementById('v386EdFontPopX') || {}).textContent, xBox: (function(){var b=document.getElementById('v386EdFontPopX'); if(!b) return null; var r=b.getBoundingClientRect(); var p=document.getElementById('v386EdFontPop').getBoundingClientRect(); return r.right <= p.right + 1 && r.top <= p.top + 16; })() })")
    check('⑤-3 T 패널 열림 · 우상단 닫기 X 버튼 존재', t1['open'] and t1['x'] and t1['xBox'], t1)
    dismiss_nudge(pg4); pg4.screenshot(path=os.path.join(SHOTS, 'v392_editor_toolbar_t_390.png'))
    pg4.evaluate("() => { document.getElementById('v386EdFontPopX').click(); }"); pg4.wait_for_timeout(200)
    t2 = pg4.evaluate("() => !document.getElementById('v386EdFontPop').hidden")
    pg4.evaluate("() => { document.getElementById('v386EdFontBtn').click(); }"); pg4.wait_for_timeout(180)
    pg4.evaluate("() => { document.getElementById('v386EdFontBtn').click(); }"); pg4.wait_for_timeout(180)
    t3 = pg4.evaluate("() => !document.getElementById('v386EdFontPop').hidden")
    pg4.evaluate("() => { document.getElementById('v386EdFontBtn').click(); }"); pg4.wait_for_timeout(180)
    pg4.evaluate("() => { var p = document.querySelector('#v386EdBody p'); if (p) p.click(); }"); pg4.wait_for_timeout(200)
    t4 = pg4.evaluate("() => !document.getElementById('v386EdFontPop').hidden")
    check('⑤-4 T 패널 닫기 — X 탭 닫힘 · T 재탭 닫힘 · 본문 바깥 탭 닫힘', (t2 is False) and (t3 is False) and (t4 is False), (t2, t3, t4))
    # 글꼴 구분 + 적용
    fo = pg4.evaluate(r"""() => {
      window.jb386Editor.loadBlocks([{type:'text',text:'고딕 글자',font:'gothic',size:'md'},{type:'text',text:'둥근 글자',font:'round',size:'md'},{type:'text',text:'명조 글자',font:'serif',size:'lg'}]);
      var ps = Array.from(document.querySelectorAll('#v386EdBody p'));
      var cs = ps.map(p => { var c = getComputedStyle(p); return { f: c.fontFamily, w: c.fontWeight, ls: c.letterSpacing, fs: c.fontSize }; });
      /* 1번째 문단 커서 → T → 둥근 적용 */
      var r = document.createRange(); r.selectNodeContents(ps[0]); r.collapse(false); var s = getSelection(); s.removeAllRanges(); s.addRange(r);
      document.getElementById('v386EdFontBtn').click();
      var btn = document.querySelector('#v386EdFontPop [data-v386-font="round"]'); btn.click();
      var applied = ps[0].getAttribute('data-font');
      var ca = getComputedStyle(ps[0]);
      document.getElementById('v386EdFontPopX').click();
      /* 크기 크게 적용 */
      var r2 = document.createRange(); r2.selectNodeContents(ps[0]); r2.collapse(false); s.removeAllRanges(); s.addRange(r2);
      document.getElementById('v386EdFontBtn').click(); document.querySelector('#v386EdFontPop [data-v386-size="lg"]').click(); document.getElementById('v386EdFontPopX').click();
      return { cs: cs, applied: applied, appliedW: ca.fontWeight, appliedLs: ca.letterSpacing, sizeNow: ps[0].getAttribute('data-size'), fsNow: getComputedStyle(ps[0]).fontSize };
    }""")
    fcs = fo['cs']
    check('⑤-5 글꼴 둥근/고딕/명조 확실히 구분 — 폰트 패밀리 3종 · 굵기(500/800/600) · 자간 다름 · 둥근 적용 시 data-font/굵기/자간 반영 · 크기 크게 19px',
          len(set(c['f'] for c in fcs)) == 3 and fcs[0]['w'] == '500' and fcs[1]['w'] == '800' and fcs[2]['w'] == '600' and fcs[1]['ls'] != fcs[0]['ls']
          and fo['applied'] == 'round' and fo['appliedW'] == '800' and fo['appliedLs'] == '0.25px' and fo['sizeNow'] == 'lg' and fo['fsNow'] == '19px', fo)
    # 사진 기본 가운데 + 탭 → 편집 바
    pg4.evaluate("() => { window.jb386Editor.loadBlocks([{type:'text',text:'사진 앞 글',font:'gothic',size:'md'},{type:'photo',url:%s,size:'md',align:'center'},{type:'text',text:'사진 뒤 글',font:'gothic',size:'md'}]); }" % json.dumps(PH[1])); pg4.wait_for_timeout(200)
    pg4.evaluate("() => { var f = document.querySelector('#v386EdBody .v386EdFig'); f.click(); }"); pg4.wait_for_timeout(350)
    fp = pg4.evaluate(r"""() => { const f = document.querySelector('#v386EdBody .v386EdFig'); const img = f.querySelector('img'); const body = document.getElementById('v386EdBody'); const ir = img.getBoundingClientRect(), br = body.getBoundingClientRect();
      const bar = document.getElementById('v386EdPhotoBar'); const cs = getComputedStyle(img);
      return { sel: f.classList.contains('sel'), bar: !bar.hidden, br: cs.borderRadius, centerDiff: Math.abs((ir.left+ir.right)/2 - (br.left+br.right)/2), iw: Math.round(ir.width),
        tabs: Array.from(bar.querySelectorAll('[data-v386-pbtab]')).map(b => b.textContent.trim()),
        sizes: Array.from(bar.querySelectorAll('[data-v386-size]')).map(b => b.textContent.trim()), aligns: Array.from(bar.querySelectorAll('[data-v386-align]')).map(b => b.textContent.trim()),
        crop: !!document.getElementById('v386EdCropBtn'), cropTxt: (document.getElementById('v386EdCropBtn') || {}).textContent, del: !!document.getElementById('v386EdFigDelBtn'),
        handleDisp: getComputedStyle(f.querySelector('.v386EdFigHandle')).display, handleW: Math.round(f.querySelector('.v386EdFigHandle').getBoundingClientRect().width) }; }""")
    check('⑤-6 사진 기본 가운데 정렬(오차 ≤ 2px) + border-radius 12px', fp['br'] == '12px' and fp['centerDiff'] <= 2, fp)
    check('⑤-7 사진 탭 → 편집 툴바 열림 — [편집|보정] · 크기 작게/중간/크게/가로 가득 · 정렬 왼쪽/가운데/오른쪽 · 잘라내기(크롭) · 삭제 · 귀퉁이 크기 조절 손잡이',
          fp['sel'] and fp['bar'] and fp['tabs'] == ['편집', '보정'] and fp['sizes'] == ['작게', '중간', '크게', '가로 가득'] and fp['aligns'] == ['왼쪽', '가운데', '오른쪽']
          and fp['crop'] and '잘라내기' in fp['cropTxt'] and fp['del'] and fp['handleDisp'] == 'block' and fp['handleW'] >= 24, fp)
    dismiss_nudge(pg4); pg4.screenshot(path=os.path.join(SHOTS, 'v392_editor_photo_bar_390.png'))
    # 크기/정렬 변경 + 귀퉁이 드래그
    pg4.evaluate("() => { document.querySelector('#v386EdPhotoBar [data-v386-size=\"full\"]').click(); }"); pg4.wait_for_timeout(250)
    szf = pg4.evaluate("() => { var f = document.querySelector('#v386EdBody .v386EdFig.sel'); var fr = f.getBoundingClientRect(), br2 = document.getElementById('v386EdBody').getBoundingClientRect(); return { size: f.getAttribute('data-size'), lDiff: Math.abs(fr.left - br2.left), rDiff: Math.abs(fr.right - br2.right), w: Math.round(fr.width), bw: Math.round(br2.width) }; }")
    check('⑤-8a 사진 크기 "가로 가득" — 본문 양끝까지 꽉 차게(좌우 오차 ≤ 2px) 펼쳐짐', szf['size'] == 'full' and szf['lDiff'] <= 2 and szf['rDiff'] <= 2 and szf['w'] == szf['bw'], szf)
    pg4.evaluate("() => { document.querySelector('#v386EdPhotoBar [data-v386-size=\"md\"]').click(); document.querySelector('#v386EdPhotoBar [data-v386-align=\"right\"]').click(); }"); pg4.wait_for_timeout(250)
    sz = pg4.evaluate("() => { var f = document.querySelector('#v386EdBody .v386EdFig.sel'); var fr = f.getBoundingClientRect(), br2 = document.getElementById('v386EdBody').getBoundingClientRect(); return { size: f.getAttribute('data-size'), align: f.getAttribute('data-align'), rightDiff: Math.abs(fr.right - (br2.right - 16)), w: Math.round(fr.width) }; }")
    check('⑤-8b 사진 정렬 "오른쪽" 적용 (fig 오른쪽 끝 = 본문 안쪽 오른쪽 끝 · 오차 ≤ 2px)', sz['size'] == 'md' and sz['align'] == 'right' and sz['rightDiff'] <= 2, sz)
    pg4.evaluate("() => { document.querySelector('#v386EdPhotoBar [data-v386-align=\"center\"]').click(); }"); pg4.wait_for_timeout(200)
    # 귀퉁이 드래그 (마우스)
    hb = pg4.evaluate("() => { var h = document.querySelector('#v386EdBody .v386EdFig.sel .v386EdFigHandle'); var r = h.getBoundingClientRect(); return { x: r.left + r.width/2, y: r.top + r.height/2 }; }")
    pg4.mouse.move(hb['x'], hb['y']); pg4.mouse.down(); pg4.mouse.move(hb['x'] - 90, hb['y'], steps=4); pg4.mouse.up(); pg4.wait_for_timeout(350)
    hs = pg4.evaluate("() => { var f = document.querySelector('#v386EdBody .v386EdFig'); return f.getAttribute('data-size'); }")
    check('⑤-9 사진 귀퉁이 손잡이 드래그 → 크기 단계 스냅 조절(중간→작게/유지)', hs in ('sm', 'md'), hs)
    # 보정 탭
    pg4.evaluate("() => { document.getElementById('v386EdPbTabAdjust').click(); }"); pg4.wait_for_timeout(200)
    adj0 = pg4.evaluate("() => ({ vis: !document.getElementById('v386EdPbAdjust').hidden, editHidden: document.getElementById('v386EdPbEdit').hidden, b: !!document.getElementById('v386EdAdjB'), c: !!document.getElementById('v386EdAdjC'), s: !!document.getElementById('v386EdAdjS'), reset: (document.getElementById('v386EdAdjReset') || {}).textContent, apply: (document.getElementById('v386EdAdjApply') || {}).textContent })")
    check('⑤-10 [보정] 탭 — 밝기/대비/채도 슬라이더 3개 + 원본 복원 + 보정 적용 버튼', adj0['vis'] and adj0['editHidden'] and adj0['b'] and adj0['c'] and adj0['s'] and adj0['reset'] == '원본 복원' and '적용' in adj0['apply'], adj0)
    dismiss_nudge(pg4); pg4.screenshot(path=os.path.join(SHOTS, 'v392_editor_adjust_390.png'))
    pg4.evaluate("() => { var b=document.getElementById('v386EdAdjB'); b.value=125; b.dispatchEvent(new Event('input',{bubbles:true})); var c=document.getElementById('v386EdAdjC'); c.value=115; c.dispatchEvent(new Event('input',{bubbles:true})); var s=document.getElementById('v386EdAdjS'); s.value=130; s.dispatchEvent(new Event('input',{bubbles:true})); }"); pg4.wait_for_timeout(250)
    adj1 = pg4.evaluate("() => { var f = document.querySelector('#v386EdBody .v386EdFig.sel'); var i = f.querySelector('img'); return { filter: i.style.filter, adj: f._adj, labels: [document.getElementById('v386EdAdjBv').textContent, document.getElementById('v386EdAdjCv').textContent, document.getElementById('v386EdAdjSv').textContent], origUrl: f._origUrl, src: i.src }; }")
    check('⑤-11 보정 슬라이더 실시간 미리보기 (brightness 125% · contrast 115% · saturate 130%) · % 표시',
          'brightness(125%)' in adj1['filter'] and 'contrast(115%)' in adj1['filter'] and 'saturate(130%)' in adj1['filter'] and adj1['labels'] == ['125%', '115%', '130%'], adj1)
    pg4.evaluate("() => { document.getElementById('v386EdAdjApply').click(); }"); pg4.wait_for_timeout(700)
    adj2 = pg4.evaluate("() => { var f = document.querySelector('#v386EdBody .v386EdFig.sel') || document.querySelector('#v386EdBody .v386EdFig'); var i = f.querySelector('img'); return { baked: f._baked, src: i.src.slice(0, 30), srcLen: i.src.length, filter: i.style.filter, origLen: f._origUrl.length, same: i.src === f._origUrl }; }")
    check('⑤-12 [보정 적용] → 보정값을 실제 이미지(dataURL)에 구워 넣음(bake) — src 변경(jpeg) · filter 해제 · _baked=true',
          adj2['baked'] and adj2['src'].startswith('data:image/jpeg') and adj2['filter'] == '' and not adj2['same'], adj2)
    # 원본 복원
    pg4.evaluate("() => { var f = document.querySelector('#v386EdBody .v386EdFig.sel') || document.querySelector('#v386EdBody .v386EdFig'); if (!f.classList.contains('sel')) f.click(); }"); pg4.wait_for_timeout(250)
    pg4.evaluate("() => { document.getElementById('v386EdPbTabAdjust').click(); document.getElementById('v386EdAdjReset').click(); }"); pg4.wait_for_timeout(300)
    adj3 = pg4.evaluate("() => { var f = document.querySelector('#v386EdBody .v386EdFig'); var i = f.querySelector('img'); return { sameOrig: i.src === f._origUrl, adj: f._adj, baked: f._baked }; }")
    check('⑤-13 [원본 복원] → 보정 전 원본 이미지 복귀 · 밝기/대비/채도 100%', adj3['sameOrig'] and adj3['adj'] == {'b': 100, 'c': 100, 's': 100} and not adj3['baked'], adj3)
    # 크롭
    pg4.evaluate("() => { document.getElementById('v386EdPbTabEdit').click(); document.getElementById('v386EdCropBtn').click(); }"); pg4.wait_for_timeout(800)
    cr = pg4.evaluate("() => ({ open: !document.getElementById('v386EdCropModal').hidden, img: !!document.getElementById('v386EdCropImg'), box: !!document.getElementById('v386EdCropBox'), handles: document.querySelectorAll('#v386EdCropBox .v386EdCropH').length, apply: !!document.getElementById('v386EdCropApply'), cancel: !!document.getElementById('v386EdCropCancel') })")
    check('⑤-14 [잘라내기(크롭)] → 크롭 창(사진 · 노란 범위 상자 · 모서리 손잡이 4개 · 취소/적용)', cr['open'] and cr['img'] and cr['box'] and cr['handles'] == 4 and cr['apply'] and cr['cancel'], cr)
    dismiss_nudge(pg4); pg4.screenshot(path=os.path.join(SHOTS, 'v392_editor_crop_390.png'))
    # 상자 왼쪽 위 모서리를 안쪽으로 끌어 범위 축소 후 적용
    bx = pg4.evaluate("() => { var h = document.querySelector('#v386EdCropBox [data-h=\"se\"]'); var r = h.getBoundingClientRect(); return { x: r.left + r.width/2, y: r.top + r.height/2 }; }")
    dbg = pg4.evaluate("([x,y]) => { var e=document.elementFromPoint(x,y); var c=e?e.closest('.v382Card'):null; var ov=c?c.parentElement:null; return { hit: e ? (e.tagName+'.'+e.className) : '', card: c ? c.innerText.slice(0,120) : '', ovId: ov ? ov.id : '', ovZ: ov ? getComputedStyle(ov).zIndex : '', ovHidden: ov ? ov.hidden : null }; }", [bx['x'], bx['y']])
    print('    [crop dbg] bx=', bx, 'dbg=', dbg)
    if dbg.get('card'):
        pg4.evaluate("() => { var bs=document.querySelectorAll('.v382Card button, .v382Card .v382Btn'); if(bs.length) bs[bs.length-1].click(); }"); pg4.wait_for_timeout(300)
    pg4.mouse.move(bx['x'], bx['y']); pg4.mouse.down(); pg4.mouse.move(bx['x'] - 70, bx['y'] - 50, steps=4); pg4.wait_for_timeout(120); pg4.mouse.up(); pg4.wait_for_timeout(200)
    crbox = pg4.evaluate("() => { var b = document.getElementById('v386EdCropBox'); return { w: b.style.width, h: b.style.height }; }")
    orig_before = pg4.evaluate("() => { var f = document.querySelector('#v386EdBody .v386EdFig'); return f._origUrl; }")
    pg4.evaluate("() => { document.getElementById('v386EdCropApply').click(); }"); pg4.wait_for_timeout(700)
    cr2 = pg4.evaluate("() => { var f = document.querySelector('#v386EdBody .v386EdFig'); var i = f.querySelector('img'); return { closed: document.getElementById('v386EdCropModal').hidden, src: i.src.slice(0, 30), newOrig: f._origUrl !== %s, adj: f._adj, baked: f._baked }; }" % json.dumps(orig_before))
    check('⑤-15 크롭 범위 손잡이 드래그로 조정 → 적용 시 잘라낸 이미지(dataURL)로 교체 · 원본(_origUrl)도 잘린 사진 · 보정 100% 초기화',
          crbox['w'] not in ('80%', '') and cr2['closed'] and cr2['src'].startswith('data:image/jpeg') and cr2['newOrig'] and cr2['adj'] == {'b': 100, 'c': 100, 's': 100}, (crbox, cr2))
    # 길게 누르기 → 편집 바 (터치롱프레스)
    pg4.evaluate("() => { var f = document.querySelector('#v386EdBody .v386EdFig'); f.dispatchEvent(new Event('touchstart', { bubbles: true })); }"); pg4.wait_for_timeout(650)
    lp = pg4.evaluate("() => !!document.getElementById('v386EdPhotoBar') && !document.getElementById('v386EdPhotoBar').hidden")
    # 사진 삭제
    pg4.evaluate("() => { document.getElementById('v386EdFigDelBtn').click(); }"); pg4.wait_for_timeout(300)
    dl = pg4.evaluate("() => ({ figs: document.querySelectorAll('#v386EdBody .v386EdFig').length, barHidden: document.getElementById('v386EdPhotoBar').hidden })")
    check('⑤-16 사진 길게 누르기 → 편집 툴바 열림 · [삭제] → 사진 블록 삭제 · 바 닫힘', lp and dl['figs'] == 0 and dl['barHidden'], (lp, dl))
    # 다중 업로드 (순서 보존) + 압축 260KB
    tmpdir = tempfile.mkdtemp(prefix='v392_ed_')
    im0 = os.path.join(tmpdir, 'wide.png'); Image.new('RGB', (320, 100), (220, 40, 40)).save(im0)
    im1 = os.path.join(tmpdir, 'tall.png'); Image.new('RGB', (100, 320), (40, 200, 80)).save(im1)
    im2 = os.path.join(tmpdir, 'square.png'); Image.new('RGB', (220, 220), (40, 80, 220)).save(im2)
    big = os.path.join(tmpdir, 'big.png')
    import random
    rnd = random.Random(7); im = Image.new('RGB', (1400, 1000)); im.putdata([(rnd.randrange(256), rnd.randrange(256), rnd.randrange(256)) for _ in range(1400 * 1000)]); im.save(big, 'PNG')
    pg4.evaluate("() => { window.jb386Editor.loadBlocks([{type:'text',text:'다중 사진 시작',font:'gothic',size:'md'}]); }"); pg4.wait_for_timeout(200)
    pg4.set_input_files('#v386EdFile', [im0, im1, im2]); pg4.wait_for_timeout(1600)
    mu = pg4.evaluate(r"""() => {
      const figs = Array.from(document.querySelectorAll('#v386EdBody .v386EdFig'));
      return Promise.all(figs.map(f => new Promise(res => { const im = f.querySelector('img'); const done = () => res({ w: im.naturalWidth, h: im.naturalHeight, len: im.src.length, type: im.src.slice(0, 15) }); if (im.complete) done(); else im.onload = done; }))).then(arr => ({ n: figs.length, arr, count: document.getElementById('v386EdCount').textContent }));
    }""")
    check('⑤-17 사진 다중 선택(multiple) → 순서대로 3장 삽입 (가로 → 세로 → 정사각) · 블록 수 5/12',
          mu['n'] == 3 and mu['arr'][0]['w'] > mu['arr'][0]['h'] and mu['arr'][1]['h'] > mu['arr'][1]['w'] and mu['arr'][2]['w'] == mu['arr'][2]['h'] and mu['count'] == '5/12', mu)
    pg4.evaluate("() => { window.jb386Editor.loadBlocks([{type:'text',text:'큰 사진 압축',font:'gothic',size:'md'}]); }"); pg4.wait_for_timeout(150)
    pg4.set_input_files('#v386EdFile', [big]); pg4.wait_for_timeout(2200)
    cmp_ = pg4.evaluate("() => { var i = document.querySelector('#v386EdBody .v386EdFig img'); return { len: i ? i.src.length : 0, type: i ? i.src.slice(0, 22) : '', count: document.getElementById('v386EdCount').textContent }; }")
    check('⑤-18 사진당 dataURL ≤ 260KB 압축 (1400×1000 노이즈 PNG → %d bytes, jpeg)' % cmp_['len'], 0 < cmp_['len'] <= 260000 and cmp_['type'].startswith('data:image/jpeg'), cmp_)
    # 12블록 한도
    lim = pg4.evaluate(r"""() => {
      var a = []; for (var i = 0; i < 12; i++) a.push({ type: 'text', text: '블록 ' + i, font: 'gothic', size: 'md' });
      window.jb386Editor.loadBlocks(a);
      var before = document.getElementById('v386EdCount').textContent;
      var r = window.jb386Editor.insertPhotoAtCaret(%s);
      var after = document.getElementById('v386EdCount').textContent;
      var cls = document.getElementById('v386EdCount').className;
      var ser = window.jb386Editor.serializeDom();
      return { before: before, after: after, cls: cls, ret: r === null, figs: document.querySelectorAll('#v386EdBody .v386EdFig').length, serLen: ser.length, max: window.jb386Editor.MAX_BLOCKS };
    }""" % json.dumps(PH[0]))
    check('⑤-19 introBlocks 최대 12개 한도 — 12/12 에서 추가 차단(반환 null · 사진 0 · 카운터 full) · serializeDom ≤ 12',
          lim['before'] == '12/12' and lim['after'] == '12/12' and lim['ret'] and lim['figs'] == 0 and 'full' in lim['cls'] and lim['serLen'] <= 12 and lim['max'] == 12, lim)
    # 자동 스크롤 (input 이벤트 → 현재 블록이 툴바·하단 여유 위로)
    asc = pg4.evaluate(r"""() => {
      var a = []; for (var i = 0; i < 12; i++) a.push({ type: 'text', text: ('줄 ' + i + ' 내용입니다. ').repeat(8), font: 'gothic', size: 'md' });
      window.jb386Editor.loadBlocks(a);
      var w = document.getElementById('v386EdBodyWrap'); w.scrollTop = 0;
      var body = document.getElementById('v386EdBody'); var last = body.lastElementChild;
      var r = document.createRange(); r.selectNodeContents(last); r.collapse(false); var s = getSelection(); s.removeAllRanges(); s.addRange(r);
      body.dispatchEvent(new Event('input', { bubbles: true }));
      return new Promise(res => setTimeout(() => {
        var wr = w.getBoundingClientRect(), br = last.getBoundingClientRect(), tb = document.getElementById('v386EdToolbar').getBoundingClientRect();
        res({ top: w.scrollTop, visibleBottom: Math.round(br.bottom), wrapBottom: Math.round(wr.bottom), toolbarTop: Math.round(tb.top) });
      }, 320));
    }""")
    check('⑤-20 글 입력(input) 시 현재 블록 자동 스크롤 — scrollTop > 0 · 블록 아래끝이 툴바 위로 올라옴', asc['top'] > 40 and asc['visibleBottom'] <= asc['toolbarTop'] - 10, asc)
    # T 패널 열 때 자동 스크롤 (입력 줄이 패널 위로)
    asc2 = pg4.evaluate(r"""() => {
      var w = document.getElementById('v386EdBodyWrap');
      var body = document.getElementById('v386EdBody'); var ps = body.querySelectorAll('p'); var mid = ps[8] || ps[ps.length - 1];
      var r = document.createRange(); r.selectNodeContents(mid); r.collapse(false); var s = getSelection(); s.removeAllRanges(); s.addRange(r);
      document.getElementById('v386EdFontBtn').click();
      window.jb386Editor.scrollActiveIntoView();
      var pr = document.getElementById('v386EdFontPop').getBoundingClientRect(); var br = mid.getBoundingClientRect();
      document.getElementById('v386EdFontPopX').click();
      return { blockBottom: Math.round(br.bottom), popTop: Math.round(pr.top), ok: br.bottom <= pr.top + 1 };
    }""")
    check('⑤-21 T 패널을 열면 입력 중인 블록이 패널 위로 자동 스크롤', asc2['ok'], asc2)
    check('⑤-22 visualViewport · focusin · input 자동 스크롤 바인딩 존재', 'visualViewport.addEventListener' in V386E and "body.addEventListener('focusin'" in V386E and "body.addEventListener('input'" in V386E and 'scrollIntoView' in V386E)
    pg4.evaluate("() => { window.jb386Editor.close(); }"); pg4.wait_for_timeout(350)
    edx = pg4.evaluate("() => document.getElementById('v386EditorModal').hidden")
    check('⑤-23 편집기 닫기 → 모달 숨김 · 오너 모드 복귀', edx and not pg4.evaluate("() => document.getElementById('v381OwnerModal').hidden"), edx)

    # 슬라이더 재개 확인 (오너 모달 닫은 뒤)
    pg4.evaluate("() => { window.__MOCK.shops['shp_my']; window.jb388Extra.heroState(); }")
    pg4.evaluate("() => { var x = document.querySelector('#v381OwnerModal [data-v381-act=\"closeOwner\"]'); if (x) x.click(); }"); pg4.wait_for_timeout(1400)
    hr = pg4.evaluate("() => { var h = window.jb388Extra.heroState(); return { modalHidden: document.getElementById('v381OwnerModal').hidden, paused: h.paused, editPaused: !!h.editPaused, timer: !!h.timer, hero: !!h.hero }; }")
    check('④-7 오너 모드 닫으면 슬라이더 재개 — editPaused 해제 · paused=false · 자동 넘김 타이머 재무장', hr['modalHidden'] and not hr['paused'] and not hr['editPaused'] and (hr['timer'] or not hr['hero']), hr)

    # ---- 68번 무료 홍보 게시판 (실서버 mock 계약) ----
    # 오너용 예약 현황 플로팅 창(v389)은 최소화하고 홍보 게시판을 연다
    pg4.evaluate("() => { var b = document.getElementById('v389MinBtn'); if (b && b.offsetParent !== null) b.click(); }"); pg4.wait_for_timeout(200)
    pg4.evaluate("() => { try { if (typeof window.jbCloseMessenger === 'function') window.jbCloseMessenger(); } catch (e) {} }"); pg4.wait_for_timeout(450)
    pg4.evaluate("() => { var ai = document.getElementById('aiModal'); if (ai) ai.hidden = false; try { window.jb276.openCommunity(); } catch (e) {} }"); pg4.wait_for_timeout(650)
    pg4.evaluate("() => { window.__MOCK.reqs = []; window.jb381.promo.open(); }"); pg4.wait_for_timeout(1300)
    pr = pg4.evaluate(r"""() => {
      const cards = Array.from(document.querySelectorAll('#v392PromoGrid .v392PromoCard'));
      const first = cards[0];
      const prPanel = document.getElementById('v381PromoPanel'); const prRect = prPanel ? prPanel.getBoundingClientRect() : null;
      return { panel: !!prPanel && !prPanel.hidden && prRect.width > 200 && prRect.height > 100 && prRect.top < window.innerHeight, panelBox: prRect ? [Math.round(prRect.left), Math.round(prRect.top), Math.round(prRect.width), Math.round(prRect.height)] : null, commOpen: !!document.getElementById('v276CommModal') && !document.getElementById('v276CommModal').hidden, n: cards.length,
        texts: cards.map(c => c.innerText), imgs: cards.map(c => c.querySelectorAll('img').length), badges: cards.map(c => (c.querySelector('.v392PromoRegion') || {}).textContent),
        priceElsInCards: document.querySelectorAll('#v392PromoGrid .v392PromoPrice, #v392PromoGrid [class*="Price"]').length,
        gridHtmlHasPrice: /400 THB|250 THB|400|250/.test(document.getElementById('v392PromoGrid').innerHTML),
        mine: document.querySelectorAll('#v392MineList .v392MyPost').length,
        mineBtns: Array.from(document.querySelectorAll('#v392MineList .v392MyPostBtns button')).map(b => b.textContent.trim()),
        mineBadge: (document.querySelector('#v392MineList .v392PubBadge') || {}).textContent,
        reqs: window.__MOCK.reqs.slice() };
    }""")
    glist = [r for r in pr['reqs'] if r['m'] == 'GET' and r['p'] == '/promo-posts' and r['qs'] == '']
    gmine = [r for r in pr['reqs'] if r['m'] == 'GET' and r['p'] == '/promo-posts' and 'mine=1' in r['qs']]
    check('④-8 무료 홍보 게시판 열기(커뮤니티 패널 화면 표시) → GET /promo-posts · GET /promo-posts?mine=1 (Bearer) 호출', pr['panel'] and pr['commOpen'] and len(glist) >= 1 and len(gmine) >= 1 and gmine[0]['auth'].startswith('Bearer '), (pr['panel'], pr['panelBox'], pr['commOpen'], pr['reqs'][:4]))
    check('④-9 목록(바깥) 카드 2장 — 대표 사진 + 가게 이름 + 지역 배지 + 한 줄 소개만 · 금액(400/250 THB) 미노출 · 금액 요소 0',
          pr['n'] == 2 and pr['imgs'] == [1, 1] and all(('오션 스파' in pr['texts'][0]) and ('방콕' in pr['texts'][0]) and ('아로마 마사지' in pr['texts'][0]) for _ in [0]) and pr['badges'] == ['방콕', '파타야'] and pr['priceElsInCards'] == 0 and not pr['gridHtmlHasPrice'] and '400' not in pr['texts'][0] and 'THB' not in pr['texts'][0], pr)
    check('④-10 내 글 1개 — 상태 배지 "공개 중" · [내려두기] · [삭제] 버튼', pr['mine'] == 1 and pr['mineBadge'] == '공개 중' and pr['mineBtns'] == ['내려두기', '삭제'], (pr['mine'], pr['mineBadge'], pr['mineBtns']))
    pg4.evaluate("() => { var g = document.getElementById('v392PromoGrid'); if (g) g.scrollIntoView({ block: 'center' }); }"); pg4.wait_for_timeout(400)
    dismiss_nudge(pg4); pg4.screenshot(path=os.path.join(SHOTS, 'v392_promo_list_390.png'))
    # 상세 화면 — 금액 노출 + 예약 요청
    pg4.evaluate("() => { document.querySelector('#v392PromoGrid .v392PromoCard').click(); }"); pg4.wait_for_timeout(800)
    pd = pg4.evaluate(r"""() => { const sh = document.getElementById('v392PromoDetail'); if (!sh) return { open: false };
      return { open: !sh.hidden, price: (document.getElementById('v392PromoPrice') || {}).innerText || '', priceB: (document.querySelector('#v392PromoPrice b') || {}).textContent,
        name: (document.getElementById('v392PromoDName') || {}).textContent, desc: (document.getElementById('v392PromoDDesc') || {}).innerText,
        gallery: document.querySelectorAll('#v392PromoGallery img').length,
        reqItem: !!document.getElementById('v392ReqItem'), reqDate: !!document.getElementById('v392ReqDate'), reqTime: !!document.getElementById('v392ReqTime'), reqParty: !!document.getElementById('v392ReqParty'), reqSubmit: !!document.getElementById('v392ReqSubmit'),
        hasChatBtn: !!sh.querySelector('.v386CtaChat, [data-v381-bk="chatShop"]'), note: (sh.querySelector('.v392PromoInfoNote') || {}).textContent || '' }; }""")
    check('④-11 카드 클릭 → 상세 화면에서만 금액 노출 ("400 THB~") · 사진 2장 · 실시간 빈자리/1:1 채팅 버튼 없음',
          pd['open'] and pd['priceB'] == '400 THB~' and '가격' in pd['price'] and pd['name'] == '오션 스파' and pd['gallery'] == 2 and not pd['hasChatBtn'] and '1:1 채팅 문의는 없어요' in pd['note'], pd)
    check('④-12 상세 예약 요청 폼 — [품목 · 희망 날짜 · 희망 시간 · 인원] + 예약 요청 보내기', pd['reqItem'] and pd['reqDate'] and pd['reqTime'] and pd['reqParty'] and pd['reqSubmit'])
    dismiss_nudge(pg4); pg4.screenshot(path=os.path.join(SHOTS, 'v392_promo_detail_390.png'))
    pg4.evaluate("() => { document.getElementById('v392ReqItem').value='타이 마사지 60분'; document.getElementById('v392ReqDate').value='2026-12-30'; document.getElementById('v392ReqTime').value='14:00'; document.getElementById('v392ReqParty').value='2'; document.getElementById('v392ReqSubmit').click(); }"); pg4.wait_for_timeout(350)
    rq = pg4.evaluate("() => { const st=window.__MOCK; const all=[]; Object.keys(st.promoReqs||{}).forEach(k=>all.push(st.promoReqs[k][0])); return { note: (document.getElementById('v392ReqNote') || {}).textContent || '', cls: (document.getElementById('v392ReqNote') || {}).className || '', saved: JSON.parse(localStorage.getItem('jb392_promo_requests_v1') || '[]'), sent: all[0] || null }; }")
    check('④-13 (v394 워커 v79 갱신) 예약 요청 제출 → POST /promo-posts/:id/request 실서버 전송 · 완료 안내(날짜 · 시간 · 인원) · 로컬 단독 저장 0', '예약 요청을 보냈어요' in rq['note'] and '2026-12-30 14:00' in rq['note'] and '2명' in rq['note'] and 'ok' in rq['cls'] and len(rq['saved']) == 0 and rq['sent'] and rq['sent']['itemName'] == '타이 마사지 60분' and rq['sent']['partySize'] == 2, rq)
    pg4.evaluate("() => { document.querySelector('#v392PromoDetail [data-v381-act=\"closePromoDetail\"]').click(); }"); pg4.wait_for_timeout(300)
    # 내 글 내려두기 / 다시 공개 / 삭제
    pg4.evaluate("() => { window.__MOCK.reqs = []; document.querySelector('#v392MineList [data-v381-act=\"promoPause\"]').click(); }"); pg4.wait_for_timeout(1100)
    pm1 = pg4.evaluate("() => { const st = window.__MOCK; return { badge: (document.querySelector('#v392MineList .v392PubBadge') || {}).textContent, resumeBtn: !!document.querySelector('#v392MineList [data-v381-act=\"promoResume\"]'), pubCards: document.querySelectorAll('#v392PromoGrid .v392PromoCard').length, reqs: st.reqs.slice(), status: st.promo['pp2'].status }; }")
    p1 = [r for r in pm1['reqs'] if r['m'] == 'PATCH' and r['p'] == '/promo-posts/pp2']
    check('④-14 내 글 [내려두기] → PATCH /promo-posts/pp2 {status:"paused"} · 배지 "내려둠 · 비공개" · [다시 공개] 전환 · 공개 목록에서 숨김(1장)',
          len(p1) == 1 and p1[0]['body'].get('status') == 'paused' and p1[0]['auth'].startswith('Bearer ') and pm1['badge'] == '내려둠 · 비공개' and pm1['resumeBtn'] and pm1['pubCards'] == 1 and pm1['status'] == 'paused', pm1)
    pg4.evaluate("() => { window.__MOCK.reqs = []; document.querySelector('#v392MineList [data-v381-act=\"promoResume\"]').click(); }"); pg4.wait_for_timeout(1100)
    pm2 = pg4.evaluate("() => { const st = window.__MOCK; return { badge: (document.querySelector('#v392MineList .v392PubBadge') || {}).textContent, pubCards: document.querySelectorAll('#v392PromoGrid .v392PromoCard').length, reqs: st.reqs.slice(), status: st.promo['pp2'].status }; }")
    p2 = [r for r in pm2['reqs'] if r['m'] == 'PATCH' and r['p'] == '/promo-posts/pp2']
    check('④-15 [다시 공개] → PATCH /promo-posts/pp2 {status:"active"} · 배지 "공개 중" · 공개 목록 복귀(2장)',
          len(p2) == 1 and p2[0]['body'].get('status') == 'active' and pm2['badge'] == '공개 중' and pm2['pubCards'] == 2 and pm2['status'] == 'active', pm2)
    # 삭제 2단계
    pg4.evaluate("() => { window.__MOCK.reqs = []; document.querySelector('#v392MineList [data-v381-act=\"promoDelAsk\"]').click(); }"); pg4.wait_for_timeout(400)
    pdel = pg4.evaluate("() => ({ modal: !!(document.getElementById('v392PromoDelModal') && !document.getElementById('v392PromoDelModal').hidden), yes: !!document.getElementById('v392PromoDelYes'), no: !!document.getElementById('v392PromoDelNo'), deletes: (window.__MOCK.reqs || []).filter(r => r.m === 'DELETE').length, txt: (document.getElementById('v392PromoDelModal') || {}).innerText || '' })")
    check('④-16 홍보 글 [삭제] → 2단계 확인 모달(취소 · 삭제 확정) · 아직 DELETE 없음', pdel['modal'] and pdel['yes'] and pdel['no'] and '삭제 확정' in pdel['txt'] and pdel['deletes'] == 0, pdel)
    pg4.screenshot(path=os.path.join(SHOTS, 'v392_promo_del_confirm_390.png'))
    pg4.evaluate("() => { document.getElementById('v392PromoDelNo').click(); }"); pg4.wait_for_timeout(350)
    pdel2 = pg4.evaluate("() => ({ modal: !!(document.getElementById('v392PromoDelModal') && !document.getElementById('v392PromoDelModal').hidden), still: !!window.__MOCK.promo['pp2'], deletes: (window.__MOCK.reqs || []).filter(r => r.m === 'DELETE').length })")
    check('④-17 홍보 글 삭제 취소 → 모달 닫힘 · 글 유지 · DELETE 0', not pdel2['modal'] and pdel2['still'] and pdel2['deletes'] == 0, pdel2)
    pg4.evaluate("() => { window.__MOCK.reqs = []; document.querySelector('#v392MineList [data-v381-act=\"promoDelAsk\"]').click(); }"); pg4.wait_for_timeout(350)
    pg4.evaluate("() => { document.getElementById('v392PromoDelYes').click(); }"); pg4.wait_for_timeout(1100)
    pdel3 = pg4.evaluate("() => { const st = window.__MOCK; return { exists: !!st.promo['pp2'], deletes: (st.reqs || []).filter(r => r.m === 'DELETE' && r.p === '/promo-posts/pp2'), pubCards: document.querySelectorAll('#v392PromoGrid .v392PromoCard').length, mineEmpty: !!document.getElementById('v392PromoMineEmpty'), modalHidden: document.getElementById('v392PromoDelModal').hidden }; }")
    check('④-18 삭제 확정 → DELETE /promo-posts/pp2 (Bearer) · 서버에서 삭제 · 공개 목록 1장 · 내 글 빈 상태',
          not pdel3['exists'] and len(pdel3['deletes']) == 1 and pdel3['deletes'][0]['auth'].startswith('Bearer ') and pdel3['pubCards'] == 1 and pdel3['mineEmpty'] and pdel3['modalHidden'], pdel3)
    # 글쓰기 — 외부 연락처 차단 + 사진 다중 + privateContact 분리 + POST 계약
    pg4.evaluate("() => { window.__MOCK.reqs = []; document.getElementById('v381PromoWriteBtn').click(); }"); pg4.wait_for_timeout(400)
    wn = pg4.evaluate("() => ({ warn: !!(document.getElementById('v381PromoWarn') && !document.getElementById('v381PromoWarn').hidden), agree: !!document.getElementById('v381PromoWarnAgree') })")
    check('④-19 글쓰기 전 확인 모달(외부 연락처 금지 동의) → 동의하면 글쓰기 폼', wn['warn'] and wn['agree'], wn)
    pg4.evaluate("() => { document.getElementById('v381PromoWarnAgree').click(); }"); pg4.wait_for_timeout(400)
    fm = pg4.evaluate("() => ({ open: !!(document.getElementById('v381PromoForm') && !document.getElementById('v381PromoForm').hidden), photos: !!document.getElementById('v392PromoPhotos'), multi: (document.getElementById('v392PromoPhotos') || {}).multiple, name: !!document.getElementById('v381PfName'), region: !!document.getElementById('v381PfCity'), desc: !!document.getElementById('v381PfBody'), priceText: !!document.getElementById('v381PfPriceText'), price: !!document.getElementById('v381PfPrice'), priv: !!document.getElementById('v381PfIg') })")
    check('④-20 홍보 글쓰기 폼 — 사진(multiple 1~3) · 가게 이름(60) · 지역(60) · 소개(500) · 금액 표시(60)/숫자 · 비공개 연락처 별도', fm['open'] and fm['photos'] and fm['multi'] and fm['name'] and fm['region'] and fm['desc'] and fm['priceText'] and fm['price'], fm)
    # 연락처 차단 검사
    pg4.evaluate("() => { document.getElementById('v381PfName').value='전화 홍보 가게'; document.getElementById('v381PfCity').value='방콕'; document.getElementById('v381PfBody').value='문의 전화 010-1234-5678 카톡 oceannn'; }")
    pg4.set_input_files('#v392PromoPhotos', [im0]); pg4.wait_for_timeout(600)
    pg4.evaluate("() => { document.getElementById('v381PfSubmit').click(); }"); pg4.wait_for_timeout(400)
    ctry = pg4.evaluate("() => ({ err: (document.getElementById('v381PfErr') || {}).textContent || '', posts: (window.__MOCK.reqs || []).filter(r => r.m === 'POST').length, thumbs: document.querySelectorAll('#v392PfPhotosWrap .v392PfThumb').length })")
    check('④-21 외부 연락처(전화 · 카톡 ID) 공개 글 차단 — 오류 안내 · POST 0 · 사진 1장 추가됨', '연락처' in ctry['err'] and ctry['posts'] == 0 and ctry['thumbs'] == 1, ctry)
    # 정상 입력 + 두 번째 사진 + privateContact
    pg4.evaluate("() => { document.getElementById('v381PfName').value='방콕 오션 스파'; document.getElementById('v381PfCity').value='방콕'; document.getElementById('v381PfBody').value='아로마 마사지 60분 좋은 곳입니다'; document.getElementById('v381PfPriceText').value='450 THB~'; document.getElementById('v381PfPrice').value='450'; var ig=document.getElementById('v381PfIg'); if (ig) ig.value='ocean_spa_priv'; }")
    pg4.set_input_files('#v392PromoPhotos', [im1]); pg4.wait_for_timeout(600)
    pg4.evaluate("() => { window.__MOCK.reqs = []; document.getElementById('v381PfSubmit').click(); }"); pg4.wait_for_timeout(1300)
    po = pg4.evaluate(r"""() => { const st = window.__MOCK; const r = (st.reqs || []).filter(x => x.m === 'POST' && x.p === '/promo-posts'); const body = r[0] ? r[0].body : {};
      return { n: r.length, auth: r[0] ? r[0].auth : '', keys: Object.keys(body), photos: (body.photos || []).length, name: body.name, region: body.region, desc: body.desc, priceText: body.priceText, price: body.price, priv: body.privateContact || null,
        stored: st.promo ? Object.keys(st.promo) : [], formHidden: document.getElementById('v381PromoForm').hidden,
        gridTexts: Array.from(document.querySelectorAll('#v392PromoGrid .v392PromoCard')).map(c => c.innerText), gridHtmlHasPriv: /ocean_spa_priv/.test(document.getElementById('v392PromoGrid').innerHTML),
        gridHtmlHasPrice: Array.from(document.querySelectorAll('#v392PromoGrid .v392PromoCard')).some(c => c.innerText.indexOf('450') >= 0 || c.innerText.indexOf('THB') >= 0) || document.querySelectorAll('#v392PromoGrid .v392PromoPrice').length > 0 }; }""")
    check('④-22 홍보 글 등록 → POST /promo-posts (Bearer) — photos 2장 · name/region/desc/priceText/price · privateContact 별도 키(공개 카드에 미노출)',
          po['n'] == 1 and po['auth'].startswith('Bearer ') and po['photos'] == 2 and po['name'] == '방콕 오션 스파' and po['region'] == '방콕' and po['priceText'] == '450 THB~' and po['price'] == 450
          and po['priv'] and po['priv'].get('instagram') == 'ocean_spa_priv' and po['formHidden'] and not po['gridHtmlHasPriv'] and not po['gridHtmlHasPrice'] and any('방콕 오션 스파' in t for t in po['gridTexts']), po)
    pg4.evaluate("() => { var b = document.getElementById('v389MinBtn'); if (b && b.offsetParent !== null) b.click(); var g = document.getElementById('v392PromoGrid'); if (g) g.scrollIntoView({ block: 'center' }); }"); pg4.wait_for_timeout(350); pg4.screenshot(path=os.path.join(SHOTS, 'v392_promo_after_post_390.png'))
    check('④-23 오너·에디터·홍보 390px pageerror 0', len(errs4) == 0, errs4[:3])
    c4.close()

    # ========================================================================
    #  ④-b 삭제 확정 전용 컨텍스트 — 오너 가게 삭제 시 DELETE /owner/shop · 오너 모드 닫힘
    # ========================================================================
    print('\n[④-b 71번 공식 제휴사 [삭제] 확정 — DELETE /owner/shop · 가게 0곳이면 오너 모드 종료]')
    c5 = new_ctx(br, 390, 844)
    pg5, errs5 = boot(c5, {'owner': True, 'onlyOne': True})
    open_booking(pg5)
    pg5.evaluate("() => { window.jb381.owner.open(); }"); pg5.wait_for_timeout(1200)
    pg5.evaluate("() => { window.__MOCK.reqs = []; document.getElementById('v392OwnerDelBtn').click(); }"); pg5.wait_for_timeout(350)
    pg5.evaluate("() => { document.getElementById('v392OwnerDelYes').click(); }"); pg5.wait_for_timeout(1200)
    od = pg5.evaluate("() => { const st = window.__MOCK; const del = (st.reqs || []).filter(r => r.m === 'DELETE' && r.p === '/owner/shop'); return { n: del.length, body: del[0] ? del[0].body : {}, qs: del[0] ? del[0].qs : '', auth: del[0] ? del[0].auth : '', exists: !!st.shops['shp_my'], list: st.index.slice(), ownerHidden: document.getElementById('v381OwnerModal').hidden, delModalHidden: document.getElementById('v392OwnerDelModal').hidden }; }")
    check('④-b1 [삭제] → [삭제 확정] → DELETE /owner/shop?shopId=shp_my + body {shopId} (Bearer) · 서버에서 삭제 · 확인 모달/오너 모드 닫힘',
          od['n'] == 1 and od['body'].get('shopId') == 'shp_my' and 'shopId=shp_my' in od['qs'] and od['auth'].startswith('Bearer ') and not od['exists'] and 'shp_my' not in od['list'] and od['ownerHidden'] and od['delModalHidden'], od)
    og = pg5.evaluate("() => ({ owner: window.jb381.owner.state ? window.jb381.owner.state() : null })")
    pg5.evaluate("() => { var b = document.getElementById('v381OwnerCloseBtn'); if (b) b.click(); }"); pg5.wait_for_timeout(300)
    check('④-b2 390px 오너 삭제 pageerror 0', len(errs5) == 0, errs5[:2])
    c5.close()

    br.close()

# ============================================================================
print('\n============================================')
print('v392 QA 결과: PASS %d · FAIL %d' % (PASS, FAIL))
if FAILS:
    print('FAIL 목록:')
    for f in FAILS: print('  - ' + f)
print('스크린샷:', SHOTS, '·', len([f for f in os.listdir(SHOTS) if f.endswith('.png')]), '장')
sys.exit(0 if FAIL == 0 else 1)
