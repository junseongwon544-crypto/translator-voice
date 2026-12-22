# -*- coding: utf-8 -*-
"""v264 검사 — 🙈 June bee v264 (1.0.127) Google Play 출시용 🎓 유튜브 학습 화면 노출 숨김 (코드·화면은 그대로 유지)

합의 (2026-12-20):
  · 이번 Google Play 출시 버전에서는 🎓 유튜브 학습만 화면에서 잠시 숨긴다
  · 나중에 다시 다듬어 켤 수 있도록 기존 코드(#v223YtModal · v223Yt* JS 함수 · YoutubeAudioCaptureService.kt 등)는 삭제하지 않는다
  · 한 줄 플래그 window.JB_YT_STUDY_ENABLED = false 로 끄고, true 로 바꾸면 다시 켜진다

  숨기는 곳 (플래그가 false 일 때만):
    ① 여행 비서 부채꼴 퀵 메뉴 — V215_FANS 🎥 라이브 부채꼴의 ytStudy 항목 (정의는 유지, 렌더 목록 v245FanItems · v215FanBuild 에서 제외)
       + 격자로 꺼내 둔 경우(v245BuildCell · v245Extract · v245SheetShow)도 막는다
    ② 🧰 전체 여행 도구 앱 서랍(v234) — TOOLS 정의는 유지, favs · 편집 목록 · 폴더 · 검색 · runTool · v234DrawerTools 에서 제외
    ③ 🎥 라이브 꾹 누르기 등 v223YtOpen 진입점 — v223YtOpen 자체가 false 면 false 반환 (v215Run ytStudy 분기는 그대로 두고 안에서 막는다)
    ④ Android 공유 인텐트(ACTION_SEND) — MainActivity.kt sharedUrlFromIntent · deliverSharedUrl 가 조용히 무시,
       JS v223YtShareAsk 도 안내 창 없이 처리됨(true)으로 돌려 Kotlin 재시도를 멈춘다
    ⑤ PRO 기능 안내 · 사용설명서 · v264 공지에 유튜브 학습을 안내해 찾게 만드는 문구가 없다

  코드 보존:
    #v223YtModal 마크업 · v223Yt* 함수 · v262 Gemini 키 배너 · q_ytStudy i18n · V215_FANS/TOOLS 의 ytStudy 정의 ·
    YoutubeAudioCaptureService.kt · MainActivity 의 유튜브 학습 다리(startYtAudioCapture 등) 그대로

  v263 기능 유지:
    🎧 핸즈프리 설정 시트(v263EarDivider · v263EarMoreBtn · v263BattGoBtn · v263MicSetOpen · v263EarPermFlow) ·
    v263 공지 카드 7개 국어 · v263 테스트(tests/v263_ear_sheet_and_swipe.py) 별도 통과

  python3 tests/v264_hide_yt_study.py [index.html 경로]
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
JAVA = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice')
MAIN_KT = open(os.path.join(JAVA, 'MainActivity.kt'), encoding='utf-8').read()
CAP_KT_PATH = os.path.join(JAVA, 'YoutubeAudioCaptureService.kt')
CAP_KT = open(CAP_KT_PATH, encoding='utf-8').read() if os.path.exists(CAP_KT_PATH) else ''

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


def func_src(src, name):
    i = src.find('function ' + name + '(')
    return brace_from(src, i) if i >= 0 else ''


# ======================================================================
print('[① 버전 · 공지 · 문법 · assets]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 327', vc is not None and int(vc.group(1)) == 327, vc.group(1) if vc else '')
check('gradle versionName 1.0.127', vn is not None and vn.group(1) == '1.0.127', vn.group(1) if vn else '')
check('푸터 1.0.127', '<div class="footver">June bee Version 1.0.127</div>' in html)
check('여행비서 버전 표기 1.0.127', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.127<', html) is not None)
check('appVersion 7개 국어 = 1.0.127 · 1.0.127 정확히 9군데',
      re.search(r"appVersion:\{ko:'June bee Version 1\.0\.127'[^}]*es:'June bee Version 1\.0\.127'\}", html) is not None
      and html.count('1.0.127') == 9, str(html.count('1.0.127')))
check('1.0.63 잔존 0 · 버전 폴백 1.0.127', html.count('1.0.63') == 0 and "ver = '1.0.' + '127'" in html)

cards = re.findall(r'✨ June bee v264 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v264 공지 카드 7개 국어 · 비한국어 6장 한글 0건',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)], str(len(cards)))
check('v264 공지 한국어 — v269: 출시 준비 다듬기 · 일부 기능 정비 중 · 더 탄탄하게 다듬어서 추후 업데이트 (유튜브 학습 이름 노출 없음)',
      len(cards) == 7 and all(k in cards[0] for k in ['출시 준비 다듬기', '일부 기능 정비 중', '더 탄탄하게 다듬어서 추후 업데이트로 다시 찾아올게요'])
      and not any(('유튜브' in c or 'YouTube' in c) for c in cards))
check('v264 공지가 각 언어 맨 위 · v263 다음 v262 카드 순서 · 7개 국어 모두',
      html.count('✨ June bee v264 ') == 7 and html.count('✨ June bee v263 ') == 7 and html.count('✨ June bee v262 ') == 7
      and html.find('✨ June bee v264 ') < html.find('✨ June bee v263 ') < html.find('✨ June bee v262 ')
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v327 " % lg) in html for lg in LANGS))

blocks_js = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js, err = True, ''
for bi, b in enumerate(blocks_js):
    try:
        esprima.parseScript(b)
    except Exception as e:
        ok_js = False
        err = 'block %d: %s' % (bi, str(e)[:120])
        break
check('esprima — 모든 <script> 문법 통과 (%d블록)' % len(blocks_js), ok_js, err)
if os.path.exists(ASSETS):
    check('index.html == android/app/src/main/assets/index.html 바이트 일치',
          open(ASSETS, 'rb').read() == open(path, 'rb').read())
else:
    check('android/app/src/main/assets/index.html 존재', False, '없음')

# ======================================================================
print('\n[② 숨김 플래그 한 줄 · 코드 보존]')
# ======================================================================
head_flag = '<!-- v264: 🎓 유튜브 학습 화면 노출 잠금'
check('플래그 — head 에 window.JB_YT_STUDY_ENABLED = false + jbYtStudyEnabled/jbYtStudyHidden (메인 스크립트보다 앞)',
      head_flag in html and 'window.JB_YT_STUDY_ENABLED = false;' in html
      and 'window.jbYtStudyEnabled = function(){' in html and 'window.jbYtStudyHidden = function(id){' in html
      and html.find(head_flag) < html.find('<div class="promodal" id="aiModal"'))
check('플래그 이름 — 화면에서 한 줄로 다시 켤 수 있게 JB_YT_STUDY_ENABLED 하나로 제어', html.count('JB_YT_STUDY_ENABLED') >= 5)

yt_mk = cut('<div id="v223YtModal" hidden', '<div id="v223YtSharePrompt" hidden', html)
check('코드 보존 — #v223YtModal 마크업 그대로 (유튜브 검색 · URL · 불러오기 · 재생 · 문장 노트 · v262 배너)',
      all(x in yt_mk for x in ['id="v223YtModal"', 'id="v223YtUrl"', 'id="v223YtLoadBtn"', 'id="v223YtSearch"',
                               'id="v223YtFrame"', 'id="v223YtNotes"', 'id="v262YtGemBanner"', 'id="v262YtGemConnectBtn"']))
check('코드 보존 — v223YtOpen · v223YtClose · v223YtLoad · v223YtShareAsk · v223YtShareOk · v262YtGem* 함수 그대로',
      all(('function ' + n + '(') in html for n in ['v223YtOpen', 'v223YtClose', 'v223YtLoad', 'v223YtShareAsk', 'v223YtShareOk', 'v262YtGemBannerPaint', 'v223YtShareAsk'])
      and 'window.jb223OnSharedUrl = function(u){ return v223YtShareAsk(String(u || \'\')); };' in html)
check('코드 보존 — YoutubeAudioCaptureService.kt · MainActivity 유튜브 학습 다리(startYtAudioCapture · setYtAudioOptions · stopYtAudioCapture)',
      os.path.exists(CAP_KT_PATH) and 'class YoutubeAudioCaptureService' in CAP_KT
      and 'fun startYtAudioCapture(' in MAIN_KT and 'fun setYtAudioOptions(' in MAIN_KT and 'fun stopYtAudioCapture(' in MAIN_KT)
fans = cut('  var V215_FANS = [', '  var V215_WX_FAN', html)
live_def = cut("{ id:'aiLiveBtn', key:'live'", '] },', fans)
check('코드 보존 — V215_FANS 🎥 라이브 정의에 ytStudy 항목 그대로 (배열·프롭 정의는 삭제 안 함)',
      "{ id:'ytStudy', ico:'🎓', k:'q_ytStudy' }" in live_def
      and re.findall(r"id:'([^']+)'", live_def)[1:] == ['aiShop', 'aiPharm', 'aiPrice', 'ytStudy', 'allergyScan', 'webTr'])
tools_src = cut('  var TOOLS = [', '  var BY_ID = {};', html)
check('코드 보존 — v234 서랍 TOOLS 정의에 ytStudy 항목 그대로',
      "{ id:'ytStudy', ico:'🎓', k:'q_ytStudy', g:'weather' }" in tools_src
      and "{ id:'ytStudy', ico:'🎓', k:'q_ytStudy', g:'weather' }" in html)
check('코드 보존 — q_ytStudy i18n 7개 국어 그대로',
      re.search(r"q_ytStudy:\{ko:'유튜브 학습'[^\n]*es:'Aprender con YouTube'\}", html) is not None)
check('코드 보존 — v263 기능(핸즈프리 설정 시트 · 권한 순서 · 공지 카드) 유지',
      all(x in html for x in ['id="v263EarDivider"', 'id="v263EarMoreBtn"', 'id="v263BattGoBtn"', 'function v263MicSetOpen(', 'function v263EarPermFlow('])
      and html.count('✨ June bee v263 ') == 7)

# ======================================================================
print('\n[③ 진입점 숨김 — 정적 검사]')
# ======================================================================
yopen = func_src(html, 'v223YtOpen')
yask = func_src(html, 'v223YtShareAsk')
check('🎥 꾹 누르기 등 v223YtOpen — 맨 앞에서 JB_YT_STUDY_ENABLED === false 면 false (플래그 true 일 때만 기존대로)',
      'window.JB_YT_STUDY_ENABLED === false) return false;' in yopen
      and yopen.find('window.JB_YT_STUDY_ENABLED === false') < yopen.find("v215El('v223YtModal')")
      and 'if(typeof v255YtCapGuideHide === \'function\') v255YtCapGuideHide();' in yopen)
check('v223YtShareAsk — 숨김 중에는 안내 창 없이 true 반환 (Kotlin 재시도 멈춤) · true 일 때만 확인 창',
      'window.JB_YT_STUDY_ENABLED === false) return true;' in yask
      and yask.find('window.JB_YT_STUDY_ENABLED === false') < yask.find('v223YtParseId(url)'))
check('v215Run ytStudy 분기 — 호출 줄은 그대로 (가드는 v223YtOpen 안) · allergyScan 등 다른 항목 영향 없음',
      "if(a === 'ytStudy'){ try{ if(typeof v223YtOpen === 'function') return v223YtOpen(); }catch(eYt0){} return false; }" in html
      and "if(a === 'allergyScan'){ try{ if(typeof v223AllergyOpen === 'function') return v223AllergyOpen(); }catch(eAl0){} return false; }" in html)
fb = func_src(html, 'v215FanBuild')
check('부채꼴 렌더(v215FanBuild) — jbYtStudyHidden 으로 그리는 목록(items)에서만 제외 (정의·인덱스·레이아웃 안 깨짐)',
      'window.jbYtStudyHidden(it.id)' in fb and 'items = items.filter(' in fb
      and 'var eff = { id:def.id, key:def.key, icon:def.icon, color:def.color, items:items };' in fb)
check('v245FanItems — 꺼낸 항목과 함께 v245YtHidden(유튜브 학습)도 빠진다',
      'if(v245IsOut(def.items[i].id)) continue; if(v245YtHidden(def.items[i].id)) continue; out.push(def.items[i]);' in html
      and 'function v245YtHidden(id){' in html)
check('v245 격자 꺼내기 — v245BuildCell · v245Extract · v245SheetShow 모두 v245YtHidden 가드 (저장값은 유지)',
      'if(v245YtHidden(entry.id)) return null;' in func_src(html, 'v245BuildCell')
      and 'if(v245YtHidden(itemId)) return false;' in func_src(html, 'v245Extract')
      and 'if(v245YtHidden(itemId)) return false;' in func_src(html, 'v245SheetShow'))
check('v234 서랍 — ytStudyHidden 헬퍼 + favs · 편집 목록 · 폴더 · 검색 · runTool · v234DrawerTools 에서 제외',
      'function ytStudyHidden(id){' in html
      and 'if(BY_ID[a[i]] && !ytStudyHidden(a[i]) && out.indexOf(a[i]) < 0) out.push(a[i]);' in html
      and 'if(ytStudyHidden(TOOLS[i].id)) continue; h += tileHtml(TOOLS[i], f.indexOf(TOOLS[i].id) >= 0);' in html
      and 'return t.g === gk && !ytStudyHidden(t.id);' in html
      and 'if(ytStudyHidden(t.id)) continue;' in func_src(html, 'renderSearch')
      and 'if(ytStudyHidden(t)) return false;' in func_src(html, 'runTool')
      and 'TOOLS.filter(function(t){ return !ytStudyHidden(t.id); }).map(function(t){ return { id:t.id, ico:t.ico, g:t.g, k:t.k }; })' in html)
check('MainActivity.kt — const val JB_YT_STUDY_ENABLED = false · sharedUrlFromIntent/deliverSharedUrl 가 조용히 무시',
      'const val JB_YT_STUDY_ENABLED = false' in MAIN_KT
      and 'if (!JB_YT_STUDY_ENABLED) return   // v264: 유튜브 학습 숨김 중에는 공유 인텐트를 조용히 무시' in MAIN_KT
      and 'if (!JB_YT_STUDY_ENABLED) { pendingSharedUrl = ""; return }' in MAIN_KT
      and 'window.jb223OnSharedUrl' in MAIN_KT and 'ACTION_SEND' in MAIN_KT)
pro_lines = [l for l in html.splitlines() if 'v228ProB' in l]
help_pk = cut('  var HELP_PACKS = {', '  function ', html)
check('PRO 기능 안내(v228ProB*) · 사용설명서(HELP_PACKS)에 유튜브 학습을 권하는 문구 없음',
      not any(('유튜브 학습' in l or 'YouTube study' in l or 'YouTube Study' in l) for l in pro_lines)
      and not ('유튜브 학습' in help_pk or 'YouTube study' in help_pk or 'YouTube Study' in help_pk))
check('기타 화면에 유튜브 학습 진입 타일·버튼 없음 — data-v234-run="ytStudy" · data-v215-item="ytStudy" 정적 마크업 0건',
      'data-v234-run="ytStudy"' not in html and 'data-v215-item="ytStudy"' not in html
      and 'id="v223YtModal"' in html)

# ======================================================================
print('\n[④ quickjs — 플래그 · 부채꼴 필터 · v223YtOpen/ShareAsk 차단]')
# ======================================================================
i_fl = html.find('window.JB_YT_STUDY_ENABLED = false;')
HEAD_JS = html[i_fl: html.find('</script>', i_fl)] if i_fl >= 0 else ''
FANS_JS = cut('  var V215_FANS = [', '  /* ---- v215 데이터 ②', html)
V245_JS = (
    func_src(html, 'v245IsOut') + '\n' + func_src(html, 'v245YtHidden') + '\n' + func_src(html, 'v245FanItems')
)
Q_FAN = r'''
var window = {};
''' + HEAD_JS + FANS_JS + r'''
function findFan(id){ for(var i=0;i<V215_FANS.length;i++){ if(V215_FANS[i].id===id) return V215_FANS[i]; } return null; }
var v245Out = [];
''' + V245_JS + r'''
var out = {};
out.flag = window.JB_YT_STUDY_ENABLED;
out.hiddenYt = window.jbYtStudyHidden('ytStudy');
out.hiddenAllergy = window.jbYtStudyHidden('allergyScan');
out.enabledFn = window.jbYtStudyEnabled();
var liveOff = v245FanItems(findFan('aiLiveBtn'));
out.liveOff = liveOff.map(function(it){ return it.id; });
var allOff = [];
for(var f=0; f<V215_FANS.length; f++){ var its = v245FanItems(V215_FANS[f]); for(var j=0;j<its.length;j++) allOff.push(its[j].id); }
out.allOffHasYt = allOff.indexOf('ytStudy') >= 0;
out.allOffCount = allOff.length;
out.wxOff = v245FanItems(V215_WX_FAN).map(function(it){ return it.id; });
out.setOff = v245FanItems(V215_SET_FAN).map(function(it){ return it.id; });
window.JB_YT_STUDY_ENABLED = true;
out.enabledFnOn = window.jbYtStudyEnabled();
out.hiddenYtOn = window.jbYtStudyHidden('ytStudy');
out.liveOn = v245FanItems(findFan('aiLiveBtn')).map(function(it){ return it.id; });
JSON.stringify(out);
'''
try:
    o = json.loads(quickjs.Context().eval(Q_FAN))
except Exception as exc:  # noqa: BLE001
    o = {}
    print('  quickjs(부채꼴) 오류:', str(exc)[:400])
check('quickjs: 플래그 false — jbYtStudyEnabled() false · jbYtStudyHidden(ytStudy) true · allergyScan 은 false (영향 없음)',
      o.get('flag') is False and o.get('enabledFn') is False and o.get('hiddenYt') is True and o.get('hiddenAllergy') is False, str(o)[:160])
check('quickjs: 🎥 라이브 부채꼴(v245FanItems) — 숨김 false 면 ytStudy 빠지고 5개(aiShop·aiPharm·aiPrice·allergyScan·webTr) · 다른 부채꼴도 그대로',
      o.get('liveOff') == ['aiShop', 'aiPharm', 'aiPrice', 'allergyScan', 'webTr'] and o.get('allOffHasYt') is False
      and o.get('wxOff') == ['wxClothes', 'wxUv', 'wxRain'] and o.get('setOff') == ['taxi', 'modeToggle', 'themeToggle'], str(o.get('liveOff')))
check('quickjs: 플래그를 true 로 바꾸면 🎓 유튜브 학습이 원래 자리(index 3)에 그대로 다시 나타난다 (한 줄로 다시 켜기)',
      o.get('enabledFnOn') is True and o.get('hiddenYtOn') is False
      and o.get('liveOn') == ['aiShop', 'aiPharm', 'aiPrice', 'ytStudy', 'allergyScan', 'webTr'], str(o.get('liveOn')))

Q_OPEN = r'''
var window = {};
''' + HEAD_JS + r'''
var __els = {
  v223YtModal:{ hidden:true }, v223YtSharePrompt:{ hidden:true },
  v223YtShareTitle:{ textContent:'' }, v223YtShareUrl:{ textContent:'' }, v223YtShareNo:{ textContent:'' }, v223YtShareYes:{ textContent:'' },
  v223YtUrl:{ value:'' }
};
function v215El(id){ return __els[id] || null; }
function v215T(k){ return k; }
var document = { body:{ classList:{ add:function(){}, remove:function(){} } } };
function v223YtParseId(u){ return String(u || '').indexOf('youtu.be/') >= 0 ? 'AAAAAAAAAAA' : ''; }
var V223_YT = { open:false, trOn:true, videoId:'', sents:[] };
function v223YtTrOn(){ return true; }
function v223YtPaintTexts(){}
function v223YtSetStatus(){}
''' + yopen + '\n' + yask + r'''
var out = {};
out.openOff = v223YtOpen('https://youtu.be/AAAAAAAAAAA');
out.modalHiddenOff = __els.v223YtModal.hidden === true;
out.openStateOff = V223_YT.open === false;
out.askOff = v223YtShareAsk('https://youtu.be/AAAAAAAAAAA');
out.promptHiddenOff = __els.v223YtSharePrompt.hidden === true;
window.JB_YT_STUDY_ENABLED = true;
out.openOn = v223YtOpen('');
out.modalHiddenOn = __els.v223YtModal.hidden === false;
out.askOn = v223YtShareAsk('https://youtu.be/AAAAAAAAAAA');
out.promptHiddenOn = __els.v223YtSharePrompt.hidden === false;
JSON.stringify(out);
'''
try:
    o2 = json.loads(quickjs.Context().eval(Q_OPEN))
except Exception as exc:  # noqa: BLE001
    o2 = {}
    print('  quickjs(v223YtOpen) 오류:', str(exc)[:400])
check('quickjs: 숨김 false — v223YtOpen(...) 은 false · 모달 hidden 유지 · V223_YT.open false (어떤 경로로 불러도 안 열림)',
      o2.get('openOff') is False and o2.get('modalHiddenOff') is True and o2.get('openStateOff') is True, str(o2)[:160])
check('quickjs: 숨김 false — v223YtShareAsk(...) 은 안내 창 없이 true (Kotlin 공유 전달 조용히 무시 · 재시도 없음)',
      o2.get('askOff') is True and o2.get('promptHiddenOff') is True, str(o2)[:160])
check('quickjs: 플래그 true — v223YtOpen('' ) 모달 열림 · v223YtShareAsk 확인 창 표시 (기존 동작 그대로 보존)',
      o2.get('openOn') is True and o2.get('modalHiddenOn') is True and o2.get('askOn') is True and o2.get('promptHiddenOn') is True)

# ======================================================================
print('\n[⑤ quickjs — 🧰 전체 여행 도구 서랍(v234) 필터]')
# ======================================================================
G_JS = cut('  var G = {', '  var TOOLS = [', html)
TOOLS_JS = cut('  var TOOLS = [', '  var BY_ID = {};', html)
# v234 서랍 블록 안 함수만 (이름이 같은 lsGet/lsSet 이 다른 블록에도 있으니 그 사이를 통째로 자른다)
V234_FUNCS = cut('  function ytStudyHidden(id){', '  function renderAll(){', html) + '\n' + func_src(html, 'runTool')
Q_DRAWER = r'''
var window = {};
''' + HEAD_JS + r'''
var __store = __SAVED__;
var localStorage = { getItem:function(k){ return __store[k]==null ? null : __store[k]; }, setItem:function(k,v){ __store[k]=String(v); } };
function __mkEl(id){
  return { id:id, hidden:true, innerHTML:'', textContent:'', value:'', style:{}, _attrs:{},
    classList:{ add:function(){}, remove:function(){}, contains:function(){ return false; } },
    setAttribute:function(k,v){ this._attrs[k]=String(v); }, getAttribute:function(k){ return this._attrs[k]!=null ? this._attrs[k] : null; } };
}
var __els = {};
['v234FavBox','v234FavGrid','v234FavTitle','v234FavEdit','v234Folders','v234SearchBox','v234SearchGrid','v234SearchEmpty','v234SearchTitle','v234DrawerFoot'].forEach(function(id){ __els[id] = __mkEl(id); });
var document = { getElementById:function(id){ return __els[id] || null; } };
var __T = { q_ytStudy:'유튜브 학습' };
function v234T(k){ return __T[k] != null ? __T[k] : String(k); }
''' + G_JS + r'''
''' + TOOLS_JS + r'''
var BY_ID = {}; TOOLS.forEach(function(t){ BY_ID[t.id] = t; });
var DEFAULT_FAV = ['taxi', 'fx', 'visa', 'sos'];
var LS_KEY = 'v234_drawer_fav_v1';
var state = { open:false, editing:false, q:'', expanded:{ prep:true, air:true, food:true, move:true } };
''' + V234_FUNCS + r'''
state.expanded = { prep:true, air:true, food:true, move:true };
var out = {};
out.runOff = runTool('ytStudy');
state.q = '유튜브'; renderSearch();
out.searchOff = __els['v234SearchGrid'].innerHTML;
out.searchEmptyOff = __els['v234SearchEmpty'].hidden;
state.q = '';
renderFolders();
out.foldersOff = __els['v234Folders'].innerHTML;
out.favsOff = favs();
state.editing = false; renderFav();
out.favRenderOff = __els['v234FavGrid'].innerHTML;
state.editing = true; renderFav();
out.editRenderOff = __els['v234FavGrid'].innerHTML;
state.editing = false;
window.JB_YT_STUDY_ENABLED = true;
out.runOn = typeof runTool === 'function';
state.q = '유튜브'; renderSearch();
out.searchOn = __els['v234SearchGrid'].innerHTML;
out.searchEmptyOn = __els['v234SearchEmpty'].hidden;
state.q = '';
renderFolders();
out.foldersOn = __els['v234Folders'].innerHTML;
out.favsOn = favs();
state.editing = true; renderFav();
out.editRenderOn = __els['v234FavGrid'].innerHTML;
JSON.stringify(out);
'''
saved_fav = json.dumps({'v234_drawer_fav_v1': json.dumps(['ytStudy', 'taxi'])})
try:
    d = json.loads(quickjs.Context().eval(Q_DRAWER.replace('__SAVED__', saved_fav)))
except Exception as exc:  # noqa: BLE001
    d = {}
    print('  quickjs(서랍) 오류:', str(exc)[:400])
check('quickjs: 서랍 숨김 false — runTool(ytStudy) false · 검색 "유튜브" 결과 0 (빈 안내 표시)',
      d.get('runOff') is False and d.get('searchOff') == '' and d.get('searchEmptyOff') is False, str(d.get('searchOff'))[:80])
check('quickjs: 서랍 숨김 false — 폴더 4개 · 즐겨찾기(저장값에 ytStudy 가 있어도) · 편집 목록 모두에 data-v234-run="ytStudy" 없음',
      'data-v234-run="ytStudy"' not in (d.get('foldersOff') or '')
      and d.get('favsOff') == ['taxi'] and 'data-v234-run="ytStudy"' not in (d.get('favRenderOff') or '')
      and 'data-v234-run="ytStudy"' not in (d.get('editRenderOff') or ''), str(d.get('favsOff')))
check('quickjs: 서랍 다른 도구는 그대로 — 폴더에 taxi · fx · sos · live · docent · webTr 등 남아 있음',
      all(('data-v234-run="%s"' % x) in (d.get('foldersOff') or '') for x in ['taxi', 'fx', 'sos', 'live', 'docent', 'webTr', 'allergyScan']))
check('quickjs: 서랍 플래그 true — 검색 "유튜브" 결과 1(youtube) · 폴더 · 즐겨찾기 · 편집 목록에 그대로 복귀',
      'data-v234-run="ytStudy"' in (d.get('searchOn') or '') and d.get('searchEmptyOn') is True
      and 'data-v234-run="ytStudy"' in (d.get('foldersOn') or '')
      and d.get('favsOn') == ['ytStudy', 'taxi'] and 'data-v234-run="ytStudy"' in (d.get('editRenderOn') or ''), str(d.get('favsOn')))

# ======================================================================
print('\n' + '=' * 74)
if fails:
    print('v264 실패 %d / %d' % (len(fails), checks[0]))
    for x in fails:
        print('  -', x)
    sys.exit(1)
print('v264 %d개 검사 전부 통과 ✅' % checks[0])
